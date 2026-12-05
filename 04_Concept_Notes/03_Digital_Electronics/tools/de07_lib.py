"""Gate-level simulator WITH feedback loops, and netlists of the latches and flip-flops of Day 7 (standard library only).

The `Circuit` of arith_lib.py is feed-forward: a gate may only use nets that are defined above it, so it cannot hold a state.  A latch needs the
output of a gate to come back to its own input, so Day 7 uses the small simulator below.

    Sim.gate(out, op, *ins, delay)        one gate; `ins` may contain nets that are defined later (feedback)
    Sim.relax(inputs, forced)             a consistent starting state: inputs given, some outputs forced, the rest computed by iteration
    Sim.run(state, stimulus, t_end)       event-driven simulation; the result is {net: [(time, value), ...]} starting with (0.0, initial value)

Two delay models are offered:

    transport  every change at a gate input appears at its output exactly `delay` later, however short the pulse (the pessimistic model that
               is used to look for hazards: nothing is filtered out);
    inertial   a pulse shorter than the gate delay is swallowed (what a real gate does to a runt pulse).  Only a pulse that stays at its
               value for at least the delay gets through.

Events that happen at the same instant are applied together before any gate is evaluated, so a gate never sees half of a simultaneous change.
"""
import heapq
import itertools
from collections import defaultdict

from arith_lib import OPS


class Sim:
    def __init__(self):
        self.gates = {}                      # out -> (op, ins, delay)
        self.inputs = []
        self.fan = defaultdict(list)         # net -> gates that read it

    # ------------------------------------------------------------------------------------------------ building
    def input(self, *names):
        for n in names:
            self.inputs.append(n)
        return names[0] if len(names) == 1 else names

    def gate(self, out, op, *ins, delay=1.0):
        assert out not in self.gates, f'net {out} already driven'
        assert op in OPS, op
        self.gates[out] = (op, tuple(ins), float(delay))
        for i in set(ins):
            self.fan[i].append(out)
        return out

    def set_delay(self, out, delay):
        op, ins, _ = self.gates[out]
        self.gates[out] = (op, ins, float(delay))

    def nets(self):
        return list(self.inputs) + list(self.gates)

    # ------------------------------------------------------------------------------------------------ starting state
    def relax(self, inputs, forced=None, passes=200):
        """A consistent state: the inputs as given, the gates in `forced` held at the given values while the others are iterated
        until nothing changes; the result is checked, so a state that is not stable raises an AssertionError."""
        forced = forced or {}
        v = {'0': 0, '1': 1}
        for n in self.inputs:
            v[n] = inputs[n]
        for out in self.gates:
            v[out] = forced.get(out, 0)
        for _ in range(passes):
            changed = False
            for out, (op, ins, _) in self.gates.items():
                if out in forced:
                    continue
                nv = OPS[op]([v[i] for i in ins])
                if nv != v[out]:
                    v[out] = nv
                    changed = True
            if not changed:
                break
        else:
            raise AssertionError('relax: no consistent state found')
        for out, (op, ins, _) in self.gates.items():
            assert OPS[op]([v[i] for i in ins]) == v[out], f'state is not stable at {out}'
        return v

    # ------------------------------------------------------------------------------------------------ simulation
    def run(self, state, stimulus, t_end, inertial=True):
        """stimulus: list of (time, input net, value).  Returns {net: [(0.0, initial), (t1, v1), ...]}."""
        v = dict(state)
        wave = {n: [(0.0, v[n])] for n in v if n not in ('0', '1')}
        order = itertools.count()
        queue = []
        pend = {}                                     # inertial: gate -> (time, value, token) of its one pending change
        for (t, net, val) in stimulus:
            assert net in self.inputs, f'{net} is not an input'
            heapq.heappush(queue, (float(t), next(order), net, val, None))
        while queue and queue[0][0] <= t_end:
            t = queue[0][0]
            changed = []
            while queue and queue[0][0] == t:
                _, _, net, val, token = heapq.heappop(queue)
                if token is not None and inertial:
                    p = pend.get(net)
                    if p is None or p[2] != token:
                        continue                      # cancelled (pulse rejected) or superseded
                    pend[net] = None
                if v[net] != val:
                    v[net] = val
                    wave[net].append((t, val))
                    changed.append(net)
            touched = []
            for net in changed:
                for g in self.fan[net]:
                    if g not in touched:
                        touched.append(g)
            for g in touched:
                op, ins, d = self.gates[g]
                nv = OPS[op]([v[i] for i in ins])
                if inertial:
                    p = pend.get(g)
                    if nv == v[g]:
                        pend[g] = None                # the output would not change: any pending change is a runt pulse, drop it
                    elif p is None or p[1] != nv:
                        tok = next(order)
                        pend[g] = (t + d, nv, tok)
                        heapq.heappush(queue, (t + d, tok, g, nv, tok))
                else:
                    heapq.heappush(queue, (t + d, next(order), g, nv, None))
        return wave


# ====================================================================================================== waveform helpers
def at(w, net, t):
    """value of `net` just after every event with time <= t"""
    val = w[net][0][1]
    for (tt, vv) in w[net]:
        if tt <= t:
            val = vv
        else:
            break
    return val


def changes(w, net, t0=0.0, t1=float('inf')):
    """times at which `net` changes in the window (t0, t1]"""
    return [tt for (tt, _) in w[net][1:] if t0 < tt <= t1]


def n_changes(w, net, t0=0.0, t1=float('inf')):
    return len(changes(w, net, t0, t1))


def sample(w, net, times):
    return [at(w, net, t) for t in times]


def clock(net, period, duty, n, t0=0.0, start=0):
    """stimulus for a clock: starts at `start`, first rising edge at t0 + (1-duty)*period... keeps it simple:
    rising edges at t0 + k*period, falling edges `duty*period` later; returns (stimulus, rising edge times, falling edge times)."""
    st, rise, fall = [], [], []
    for k in range(n):
        tr = t0 + k * period
        tf = tr + duty * period
        st += [(tr, net, 1), (tf, net, 0)]
        rise.append(tr)
        fall.append(tf)
    return st, rise, fall


def final_state(w):
    """the value of every net at the end of a run, as a state dictionary that can start the next run"""
    st = {n: tr[-1][1] for n, tr in w.items()}
    st['0'], st['1'] = 0, 1
    return st


def reach(sim, state, stimulus, t_settle=60.0, inertial=True):
    """a stable state that is reached from `state` by applying `stimulus` and waiting: used to start a circuit in a state such as
    'CLK = 1, Q = 0' that cannot be written down directly"""
    return final_state(sim.run(state, stimulus, t_settle, inertial))


# ====================================================================================================== latch builders
def nor_latch(s, S, R, Q='Q', Qb='Qb', dq=1.0, dqb=1.0):
    """SR latch from two NOR gates:  Q = (R + Qb)',  Qb = (S + Q)'."""
    s.gate(Q, 'NOR', R, Qb, delay=dq)
    s.gate(Qb, 'NOR', S, Q, delay=dqb)


def nand_latch(s, Sn, Rn, Q='Q', Qb='Qb', dq=1.0, dqb=1.0):
    """S'R' latch from two NAND gates:  Q = (S' . Qb)',  Qb = (R' . Q)'."""
    s.gate(Q, 'NAND', Sn, Qb, delay=dq)
    s.gate(Qb, 'NAND', Rn, Q, delay=dqb)


def gated_sr_nor(s, S, R, C, Q='Q', Qb='Qb', d=1.0):
    """gated SR latch: two AND gates in front of a NOR latch (Fig. 4.6 of the Gate-O-Pedia notes)."""
    s.gate('gs_a', 'AND', S, C, delay=d)
    s.gate('gs_b', 'AND', R, C, delay=d)
    nor_latch(s, 'gs_a', 'gs_b', Q, Qb, d, d)


def d_latch_nand(s, D, E, Q='Q', Qb='Qb', d=1.0, pre=''):
    """gated D latch from four NAND gates:  a = (D E)',  b = (a E)',  Q = (a Qb)',  Qb = (b Q)'.  Note: b = (E D')' so no inverter is needed."""
    s.gate(pre + 'a', 'NAND', D, E, delay=d)
    s.gate(pre + 'b', 'NAND', pre + 'a', E, delay=d)
    s.gate(Q, 'NAND', pre + 'a', Qb, delay=d)
    s.gate(Qb, 'NAND', pre + 'b', Q, delay=d)


def d_latch_mux(s, D, E, Q='Q', consensus=False, d_not=1.0, d_and=1.0, d_or=1.0):
    """gated D latch as a 2:1 multiplexer fed back:  Q = E D + E' Q   (+ D Q when `consensus` is True, the hazard-free Earle form)."""
    s.gate('mx_n', 'NOT', E, delay=d_not)
    s.gate('mx_a1', 'AND', E, D, delay=d_and)
    s.gate('mx_a2', 'AND', 'mx_n', Q, delay=d_and)
    if consensus:
        s.gate('mx_a3', 'AND', D, Q, delay=d_and)
        s.gate(Q, 'OR', 'mx_a1', 'mx_a2', 'mx_a3', delay=d_or)
    else:
        s.gate(Q, 'OR', 'mx_a1', 'mx_a2', delay=d_or)


def jk_latch(s, J, K, C, Q='Q', Qb='Qb', d=1.0):
    """level-triggered JK latch: S' = (J Qb C)', R' = (K Q C)', NAND latch behind them."""
    s.gate('jl_s', 'NAND', J, Qb, C, delay=d)
    s.gate('jl_r', 'NAND', K, Q, C, delay=d)
    nand_latch(s, 'jl_s', 'jl_r', Q, Qb, d, d)


def ms_d_flipflop(s, D, CLK, Q='Q', Qb='Qb', d=1.0, rising=True):
    """master-slave D flip-flop made of two gated D latches; with rising=True the master is transparent while CLK = 0 and the slave while CLK = 1,
    so the output changes at the rising edge."""
    s.gate('ms_ckn', 'NOT', CLK, delay=d)
    em, es = ('ms_ckn', CLK) if rising else (CLK, 'ms_ckn')
    d_latch_nand(s, D, em, 'ms_m', 'ms_mb', d, pre='m_')
    d_latch_nand(s, 'ms_m', es, Q, Qb, d, pre='s_')


def ms_jk_flipflop(s, J, K, CLK, Q='Q', Qb='Qb', d=1.0):
    """pulse-triggered (master-slave) JK flip-flop of Fig. 4.22: a gated SR master (S = J Qb, R = K Q taken from the SLAVE outputs) enabled while
    CLK = 1, and a gated SR slave enabled while CLK = 0.  The output changes at the falling edge."""
    s.gate('mj_sm', 'NAND', J, Qb, CLK, delay=d)
    s.gate('mj_rm', 'NAND', K, Q, CLK, delay=d)
    nand_latch(s, 'mj_sm', 'mj_rm', 'mj_q', 'mj_qb', d, d)
    s.gate('mj_ckn', 'NOT', CLK, delay=d)
    s.gate('mj_ss', 'NAND', 'mj_q', 'mj_ckn', delay=d)
    s.gate('mj_rs', 'NAND', 'mj_qb', 'mj_ckn', delay=d)
    nand_latch(s, 'mj_ss', 'mj_rs', Q, Qb, d, d)


def dff_6nand(s, D, CLK, PRE, CLR, Q='Q', Qb='Qb', d=1.0, pre='f_'):
    """positive-edge-triggered D flip-flop with active-low asynchronous preset and clear: six NAND gates, three cross-coupled pairs
    (the structure of the TI logic diagram of the 74'74)."""
    a, b, c, e = pre + 'n1', pre + 'n2', pre + 'n3', pre + 'n4'
    s.gate(a, 'NAND', PRE, e, b, delay=d)
    s.gate(b, 'NAND', CLR, a, CLK, delay=d)
    s.gate(c, 'NAND', b, CLK, e, delay=d)
    s.gate(e, 'NAND', CLR, c, D, delay=d)
    s.gate(Q, 'NAND', PRE, b, Qb, delay=d)
    s.gate(Qb, 'NAND', CLR, Q, c, delay=d)


def dff_edge(s, D, CLK, Q='Q', Qb='Qb', d=1.0, pre='f_'):
    """the same flip-flop with PRE and CLR tied high (no asynchronous inputs)"""
    dff_6nand(s, D, CLK, '1', '1', Q, Qb, d, pre)


def jk_edge_flipflop(s, J, K, CLK, Q='Q', Qb='Qb', d=1.0, falling=False, pre='jk_'):
    """edge-triggered JK flip-flop = D flip-flop with D = J Q' + K' Q.  falling=True puts an inverter on the clock (the bubble of the symbol)."""
    clk = CLK
    if falling:
        s.gate(pre + 'ckn', 'NOT', CLK, delay=d)
        clk = pre + 'ckn'
    s.gate(pre + 'nk', 'NOT', K, delay=d)
    s.gate(pre + 'a', 'AND', J, Qb, delay=d)
    s.gate(pre + 'b', 'AND', pre + 'nk', Q, delay=d)
    s.gate(pre + 'D', 'OR', pre + 'a', pre + 'b', delay=d)
    dff_edge(s, pre + 'D', clk, Q, Qb, d, pre + 'f_')


def t_latch(s, T, E, Q='Q', Qb='Qb', d=1.0):
    """level-triggered T latch: a gated D latch whose data input is T xor Q (so it races around while E = 1 and T = 1)"""
    s.gate('tl_x', 'XOR', T, Q, delay=d)
    d_latch_nand(s, 'tl_x', E, Q, Qb, d, pre='tl_')


# ====================================================================================================== behavioural models (clocked, one step per active edge)
def sr_next(S, R, Q):
    return None if (S and R) else int(S or (Q and not R))


def jk_next(J, K, Q):
    return int((J and not Q) or ((not K) and Q))


def d_next(D, Q):
    return D


def t_next(T, Q):
    return T ^ Q
