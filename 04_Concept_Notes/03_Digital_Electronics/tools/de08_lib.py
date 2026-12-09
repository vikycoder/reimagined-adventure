"""Timing-analysis tools for Day 8 (standard library only).

    TSim          an event-driven simulator with TRANSPORT delays, direction-dependent gate delays (rise and fall) and rising-edge D flip-flops that have a
                  clock-to-Q delay, a setup time, a hold time and a clock arrival time (skew).  It records every waveform and REPORTS setup and hold violations
                  the way a data sheet defines them (a change of D inside the OPEN window  edge - tsu < t < edge + th  is a violation; a change exactly at either end is
                  allowed, which is what the equalities of the setup and hold formulas mean).
    sta(sim)      static timing analysis of the same netlist: earliest and latest arrival time at every net, the smallest clock period and the hold slack of
                  every flip-flop.  "Static" means: input-independent, every path is assumed to be used.
    min_period    the smallest period at which a chosen set of input sequences causes no SETUP violation, found by simulation, for comparing with sta().

Time is an INTEGER number of ticks.  The caller chooses what a tick is (1 ns for most past-year questions, 0.5 ns or 0.1 ns where needed).

Everything here is feed-forward between flip-flops: a gate may read primary inputs, flip-flop outputs and other gates, but there are no combinational loops
(the loops of Day 7 and the MUX oscillator of 2024 Q41 are simulated with de07_lib.Sim instead).
"""
import heapq
import itertools
from collections import defaultdict

from arith_lib import OPS

NEVER = -10 ** 9


class TSim:
    def __init__(self):
        self.inputs = []
        self.gates = {}                      # out -> (op, ins, d_rise, d_fall)
        self.ffs = {}                        # q   -> dict(d, tcq_r, tcq_f, tsu, th, skew)
        self.fan = defaultdict(list)         # net -> gates that read it
        self.dof = defaultdict(list)         # net -> flip-flops whose D input it is

    # ------------------------------------------------------------------------------------------------ building
    def input(self, *names):
        self.inputs += list(names)
        return names[0] if len(names) == 1 else names

    def gate(self, out, op, *ins, d=1, d_fall=None):
        """a gate with transport delay `d` when its output rises and `d_fall` (default: the same) when it falls"""
        assert out not in self.gates and out not in self.ffs, f'net {out} is already driven'
        self.gates[out] = (op, tuple(ins), d, d if d_fall is None else d_fall)
        for i in set(ins):
            self.fan[i].append(out)
        return out

    def ff(self, q, d, tcq, tcq_fall=None, tsu=0, th=0, skew=0):
        """rising-edge D flip-flop: output net `q`, data net `d`; Q rises tcq and falls tcq_fall after ITS clock edge, which arrives `skew` ticks after
        the nominal edge.  Data must not change in the open window (edge - tsu, edge + th)."""
        assert q not in self.gates and q not in self.ffs, f'net {q} is already driven'
        assert tcq >= 1 and (tcq_fall is None or tcq_fall >= 1), 'clock-to-Q must be at least one tick'
        self.ffs[q] = dict(d=d, tcq_r=tcq, tcq_f=tcq if tcq_fall is None else tcq_fall, tsu=tsu, th=th, skew=skew)
        self.dof[d].append(q)
        return q

    def nets(self):
        return list(self.inputs) + list(self.ffs) + list(self.gates)

    # ------------------------------------------------------------------------------------------------ starting state
    def relax(self, inputs, qs):
        """a consistent state: inputs and flip-flop outputs as given, every gate computed from them"""
        v = {'0': 0, '1': 1}
        for n in self.inputs:
            v[n] = inputs[n]
        for q in self.ffs:
            v[q] = qs[q]
        for out in self.gates:
            v[out] = 0
        for _ in range(len(self.gates) + 2):
            changed = False
            for out, (op, ins, _, _) in self.gates.items():
                nv = OPS[op]([v[i] for i in ins])
                if nv != v[out]:
                    v[out] = nv
                    changed = True
            if not changed:
                return v
        raise AssertionError('relax: the netlist has a combinational loop')

    # ------------------------------------------------------------------------------------------------ simulation
    def run(self, state, stim, period, n_edges, t0=0, t_end=None):
        """Clock edges are nominally at t0, t0 + period, ...; the flip-flop with skew s sees them s ticks later.  `stim` = [(time, input net, value)].
        Returns dict(waves={net: [(0, initial), (t, v), ...]}, setup=[...], hold=[...], samples={q: [(edge time, captured value), ...]}) where each
        violation is (flip-flop, edge time, D net, change time)."""
        v = dict(state)
        waves = {n: [(0, v[n])] for n in self.nets()}
        last_change = {n: NEVER for n in self.nets()}
        tgt = dict(v)                                   # the value each gate / flip-flop output will have once everything scheduled has happened
        sched = defaultdict(lambda: NEVER)              # time of the last event scheduled on a net (transport delays must not reorder)
        last_edge = {q: None for q in self.ffs}
        setup, hold = [], []
        samples = {q: [] for q in self.ffs}
        heap, order = [], itertools.count()

        def push(t, kind, a, b=None):
            heapq.heappush(heap, (t, kind, next(order), a, b))

        for (t, net, val) in stim:
            assert net in self.inputs, f'{net} is not an input'
            push(t, 0, net, val)
        for q, f in self.ffs.items():
            for k in range(n_edges):
                push(t0 + k * period + f['skew'], 1, q)
        if t_end is None:
            t_end = t0 + n_edges * period + 4 * period
        while heap and heap[0][0] <= t_end:
            t = heap[0][0]
            while True:                                                   # every data change that happens at time t (zero-delay gates add more)
                changed = []
                while heap and heap[0][0] == t and heap[0][1] == 0:
                    _, _, _, net, val = heapq.heappop(heap)
                    if v[net] == val:
                        continue
                    v[net] = val
                    waves[net].append((t, val))
                    last_change[net] = t
                    changed.append(net)
                    for q in self.dof[net]:
                        le = last_edge[q]
                        if le is not None and 0 <= t - le < self.ffs[q]['th']:
                            hold.append((q, le, net, t))
                if not changed:
                    break
                touched = []
                for net in changed:
                    for g in self.fan[net]:
                        if g not in touched:
                            touched.append(g)
                for g in touched:
                    op, ins, d_r, d_f = self.gates[g]
                    nv = OPS[op]([v[i] for i in ins])
                    if nv != tgt[g]:
                        te = t + (d_r if nv else d_f)
                        assert te >= sched[g], f'pulse reordering at {g}: use inertial/unequal-delay care'
                        sched[g] = te
                        tgt[g] = nv
                        push(te, 0, g, nv)
            while heap and heap[0][0] == t and heap[0][1] == 1:           # the clock edges at time t, after all data changes at t
                _, _, _, q, _ = heapq.heappop(heap)
                f = self.ffs[q]
                dn = f['d']
                lc = last_change[dn]
                if t - lc < f['tsu']:                                          # a change in the OPEN window (edge - tsu, edge): the ends are allowed
                    setup.append((q, t, dn, lc))
                last_edge[q] = t
                nv = v[dn]
                samples[q].append((t, nv))
                if nv != tgt[q]:
                    te = t + (f['tcq_r'] if nv else f['tcq_f'])
                    assert te >= sched[q], f'pulse reordering at {q}'
                    sched[q] = te
                    tgt[q] = nv
                    push(te, 0, q, nv)
        return dict(waves=waves, setup=setup, hold=hold, samples=samples)


def at(waves, net, t):
    """value of `net` just after every event with time <= t"""
    val = waves[net][0][1]
    for (tt, vv) in waves[net]:
        if tt <= t:
            val = vv
        else:
            break
    return val


def change_times(waves, net):
    return [t for (t, _) in waves[net][1:]]


# ====================================================================================================== static timing analysis
def sta(sim, input_arrival=None):
    """Topological timing analysis of a TSim netlist.  Sources: primary inputs arrive at time 0 (as if launched by an ideal flip-flop at the nominal edge) unless
    `input_arrival` = {net: time or (earliest, latest)} says otherwise;
    a flip-flop output changes between skew + tcq_min and skew + tcq_max.  Gates add their smallest delay to the earliest and their largest to the latest
    arrival.  Returns dict(arr={net: (earliest, latest)}, t_min=smallest clock period, ff={q: dict(setup_T=..., hold_slack=...)}), where for the
    flip-flop q with data net d:   setup_T = latest(d) + tsu - skew        hold_slack = earliest(d) - skew - th."""
    arr = {'0': (0, 0), '1': (0, 0)}
    for n in sim.inputs:
        a = (input_arrival or {}).get(n, 0)
        arr[n] = a if isinstance(a, tuple) else (a, a)
    for q, f in sim.ffs.items():
        arr[q] = (f['skew'] + min(f['tcq_r'], f['tcq_f']), f['skew'] + max(f['tcq_r'], f['tcq_f']))
    pending = dict(sim.gates)
    while pending:
        progressed = False
        for out, (op, ins, d_r, d_f) in list(pending.items()):
            if all(i in arr for i in ins):
                lo = min(arr[i][0] for i in ins) + min(d_r, d_f)
                hi = max(arr[i][1] for i in ins) + max(d_r, d_f)
                arr[out] = (lo, hi)
                del pending[out]
                progressed = True
        assert progressed, 'combinational loop'
    ffs, t_min = {}, 0
    for q, f in sim.ffs.items():
        lo, hi = arr[f['d']]
        ffs[q] = dict(setup_T=hi + f['tsu'] - f['skew'], hold_slack=lo - f['skew'] - f['th'])
        t_min = max(t_min, ffs[q]['setup_T'])
    return dict(arr=arr, t_min=t_min, ff=ffs)


def paths(sim, target):
    """every path (list of nets, source first) that ends at net `target`, going back through gates to inputs and flip-flop outputs"""
    if target in sim.gates:
        res = []
        for i in sim.gates[target][1]:
            for p in paths(sim, i):
                res.append(p + [target])
        return res
    return [[target]]


def path_delay(sim, p, which='max'):
    """sum of the gate delays along a path (list of nets) for 'max' (largest of rise and fall) or 'min'"""
    pick = max if which == 'max' else min
    return sum(pick(sim.gates[n][2], sim.gates[n][3]) for n in p if n in sim.gates)


# ====================================================================================================== finding the smallest period by simulation
def min_period(make_sim, sequences, t_lo, t_hi, n_edges, setup_off=0):
    """make_sim(T) -> (sim, init_state, stim) for a clock period T; `sequences` is any iterable of 'cases' passed to make_sim.
    Returns the smallest T in [t_lo, t_hi] such that EVERY T' in [T, t_hi] gives no setup violation for any case (so that a lucky
    period below the true limit cannot be mistaken for it), or None if even t_hi fails."""
    seqs = list(sequences)
    ok = {}
    for T in range(t_lo, t_hi + 1):
        good = True
        for case in seqs:
            sim, state, stim = make_sim(T, case)
            res = sim.run(state, stim, T, n_edges)
            if res['setup']:
                good = False
                break
        ok[T] = good
    best = None
    for T in range(t_hi, t_lo - 1, -1):
        if ok[T]:
            best = T
        else:
            break
    return best
