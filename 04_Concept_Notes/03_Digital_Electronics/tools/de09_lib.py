"""Day 9 helpers: counters, shift registers and LFSRs.

ESim        an event-driven simulator with transport-delay gates, edge-triggered D flip-flops that may use ANY net as their clock (so a ripple
            counter works), an optional asynchronous clear, and driven input waveforms.  Zero delays are allowed: a flip-flop always samples
            D as it was just BEFORE the time step of the clock edge, which is the usual "hold time = 0" behaviour of a shift register.
graph_info  the functional graph of a next-state function: its cycles, the states that lead into them and the lock-ups
Fibonacci / Galois LFSR step functions, the ring and Johnson next-state functions, and small bit helpers.

Conventions: a state is an integer whose bit i is the output Q_i of flip-flop i (Q0 is the least significant bit).  Times are integers (ticks); a
figure or a question that talks about ns uses 1 tick = 1 ns or 0.1 ns and says so.
"""
import heapq
import itertools
import math


# ======================================================================================================= event-driven simulator
class ESim:
    def __init__(self):
        self.gates = []          # (out, fn, ins, delay)
        self.ffs = []            # dicts
        self.drives = {}         # net -> (initial level, [(t, v), ...])

    def gate(self, out, fn, ins, delay=0):
        self.gates.append((out, fn, tuple(ins), delay))

    def ff(self, q, d, clk, edge='rise', tcq=0, qbar=None, clr=None, clr_level=1, tclr=0):
        """edge-triggered D flip-flop; `edge` is 'rise' or 'fall' (the active edge of net `clk`); `qbar` names a net that follows NOT q;
        `clr` is an asynchronous clear net (active when it equals `clr_level`), the output goes to 0 `tclr` ticks later"""
        self.ffs.append(dict(q=q, d=d, clk=clk, edge=edge, tcq=tcq, qbar=qbar, clr=clr, clr_level=clr_level, tclr=tclr))

    def drive(self, net, changes, init=0):
        self.drives[net] = (init, sorted(changes))

    def run(self, t_end, init=None):
        """simulate from t = 0 to t_end; returns {net: [(0, v0), (t1, v1), ...]} with only real changes"""
        init = dict(init or {})
        nets = {}
        for g in self.gates:
            nets.setdefault(g[0], 0)
            for i in g[2]:
                nets.setdefault(i, 0)
        for f in self.ffs:
            for k in ('q', 'd', 'clk', 'qbar', 'clr'):
                if f[k] is not None:
                    nets.setdefault(f[k], 0)
        for net, (v0, _) in self.drives.items():
            nets[net] = v0
        for net, v in init.items():
            nets[net] = v
        for f in self.ffs:                                     # qbar follows q unless the caller said otherwise
            if f['qbar'] is not None and f['qbar'] not in init:
                nets[f['qbar']] = 1 - nets[f['q']]
        hist = {n: [(0, v)] for n, v in nets.items()}
        heap = []
        seq = itertools.count()

        def push(t, net, v):
            heapq.heappush(heap, (t, next(seq), net, v))

        for net, (v0, ch) in self.drives.items():
            for t, v in ch:
                push(t, net, v)
        readers = {}
        for g in self.gates:
            for i in set(g[2]):
                readers.setdefault(i, []).append(g)
        for g in self.gates:                                   # every gate looks at its inputs at t = 0
            push(g[3], g[0], g[1](*[nets[i] for i in g[2]]))
        clk_of, clr_of = {}, {}
        for f in self.ffs:
            clk_of.setdefault(f['clk'], []).append(f)
            if f['clr'] is not None:
                clr_of.setdefault(f['clr'], []).append(f)
        for f in self.ffs:                                     # a clear that is already active at t = 0
            if f['clr'] is not None and nets[f['clr']] == f['clr_level'] and nets[f['q']] != 0:
                push(f['tclr'], f['q'], 0)
                if f['qbar']:
                    push(f['tclr'], f['qbar'], 1)
        while heap and heap[0][0] <= t_end:
            t = heap[0][0]
            snap = dict(nets)                                  # the values just before this time step
            while heap and heap[0][0] == t:
                _, _, net, v = heapq.heappop(heap)
                old = nets[net]
                if old == v:
                    continue
                nets[net] = v
                hist[net].append((t, v))
                for g in readers.get(net, ()):
                    push(t + g[3], g[0], g[1](*[nets[i] for i in g[2]]))
                for f in clk_of.get(net, ()):
                    if (f['edge'] == 'rise' and (old, v) == (0, 1)) or (f['edge'] == 'fall' and (old, v) == (1, 0)):
                        if f['clr'] is not None and nets[f['clr']] == f['clr_level']:
                            continue
                        dv = snap[f['d']]
                        push(t + f['tcq'], f['q'], dv)
                        if f['qbar']:
                            push(t + f['tcq'], f['qbar'], 1 - dv)
                for f in clr_of.get(net, ()):
                    if v == f['clr_level']:
                        push(t + f['tclr'], f['q'], 0)
                        if f['qbar']:
                            push(t + f['tclr'], f['qbar'], 1)
        return {n: _compress(h) for n, h in hist.items()}


def _compress(h):
    """drop zero-width glitches that start and end at the same instant"""
    out = []
    for t, v in h:
        if out and out[-1][0] == t:
            out.pop()
        if out and out[-1][1] == v:
            continue
        out.append((t, v))
    return out


def val(w, net, t):
    """value of `net` at time t (a change at exactly t is already visible)"""
    v = w[net][0][1]
    for tt, vv in w[net]:
        if tt <= t:
            v = vv
        else:
            break
    return v


def word(w, nets, t):
    """the integer formed by `nets` (least significant first) at time t"""
    return sum(val(w, n, t) << i for i, n in enumerate(nets))


def state_changes(w, nets, t0, t1):
    """[(t, state), ...] for every instant in (t0, t1] at which the word formed by `nets` changes, plus the state at t0 first"""
    times = sorted({t for n in nets for t, _ in w[n][1:] if t0 < t <= t1})
    out = [(t0, word(w, nets, t0))]
    for t in times:
        s = word(w, nets, t)
        if s != out[-1][1]:
            out.append((t, s))
    return out


def clock_wave(half, n_edges, first_edge, start_level=0):
    """[(t, v), ...]: `n_edges` transitions, one every `half` ticks, the first at `first_edge`; the clock is `start_level` before it"""
    out, lvl = [], start_level
    for k in range(n_edges):
        lvl = 1 - lvl
        out.append((first_edge + k * half, lvl))
    return out


# ======================================================================================================= counters
def ripple_counter(n, tpd, clk_changes, src='Q', edge='fall', init_clk=1, tcq_list=None, clear=None, t_dec=0, t_clr=0):
    """n toggle stages (D = NOT Q).  Stage 0 is clocked by CLK, stage i by the output of stage i-1: its Q (src='Q') or its Q-bar (src='QN').
    `clear` = a list of stage numbers whose outputs are ANDed (a decode of the count to clear at); the decode drives CLR after t_dec ticks and the
    flip-flops clear t_clr ticks after that."""
    s = ESim()
    s.drive('CLK', clk_changes, init=init_clk)
    for i in range(n):
        clk = 'CLK' if i == 0 else (f'Q{i - 1}' if src == 'Q' else f'QN{i - 1}')
        tcq = tpd if tcq_list is None else tcq_list[i]
        s.ff(f'Q{i}', f'QN{i}', clk, edge, tcq=tcq, qbar=f'QN{i}', clr='CLR' if clear else None, clr_level=1, tclr=t_clr)
    if clear:
        s.gate('CLR', lambda *q: int(all(q)), [f'Q{i}' for i in clear], t_dec)
    return s


def count_sequence_after_edges(next_fn, s0, n_edges):
    out = [s0]
    for _ in range(n_edges):
        out.append(next_fn(out[-1]))
    return out


def graph_info(next_fn, n_states):
    """analyse the functional graph s -> next_fn(s) over the states 0 .. n_states-1.
    Returns dict(cycles=[[s, ...], ...] (each starting at its smallest state), cycle_of={s: index of the cycle s ends up in},
    depth={s: number of clocks until s is on a cycle (0 for a state that is on one)})"""
    state = {}                                    # 0 = unseen, 1 = on the current path, 2 = finished
    cycles, on_cycle = [], {}
    for s0 in range(n_states):
        if state.get(s0):
            continue
        path, s = [], s0
        while not state.get(s):
            state[s] = 1
            path.append(s)
            s = next_fn(s)
        if state[s] == 1:                         # closed a new cycle
            cyc = path[path.index(s):]
            lo = cyc.index(min(cyc))
            cyc = cyc[lo:] + cyc[:lo]
            for x in cyc:
                on_cycle[x] = len(cycles)
            cycles.append(cyc)
        for x in path:
            state[x] = 2
    cycle_of, depth = {}, {}
    for s in range(n_states):
        d, x = 0, s
        while x not in on_cycle:
            x = next_fn(x)
            d += 1
        cycle_of[s], depth[s] = on_cycle[x], d
    return dict(cycles=cycles, cycle_of=cycle_of, depth=depth)


def bits(s, n):
    """'Q(n-1) ... Q0' as a string"""
    return format(s, f'0{n}b')


def parse(b):
    return int(b, 2)


# ----------------------------------------------------------------------------- ring and Johnson counters (Q_i <- Q_{i-1}; D0 from the last stage)
def ring_next(s, n, selfstart=False):
    top = (s >> (n - 1)) & 1
    new0 = top
    if selfstart:                                      # D0 = NOR of Q0 ... Q_{n-2}  (Wikipedia: AND of the complements of all but the last)
        new0 = int(((s & ((1 << (n - 1)) - 1)) == 0))
    return ((s << 1) & ((1 << n) - 1)) | new0


def johnson_next(s, n):
    top = (s >> (n - 1)) & 1
    return ((s << 1) & ((1 << n) - 1)) | (1 - top)


# ----------------------------------------------------------------------------- LFSRs
def fib_lfsr_next(s, n, taps, xnor=False):
    """Fibonacci LFSR in the form of 2021 Q46: Q_(n-1) <- XOR of Q_t for t in taps, Q_i <- Q_(i+1); the output is Q0.
    Its characteristic polynomial is x^n + sum of x^t (t in taps); for a maximal sequence the polynomial must be primitive."""
    fb = 0
    for t in taps:
        fb ^= (s >> t) & 1
    if xnor:
        fb ^= 1
    return (s >> 1) | (fb << (n - 1))


def galois_lfsr_next(s, n, mask):
    """Galois LFSR, shifting right: if the bit shifted out (Q0) is 1, the register is XORed with `mask` after the shift.  `mask` has bit (e-1) set for
    every term x^e of the polynomial with e >= 1 (so bit n-1 is always set and the constant term 1 is implicit)."""
    out = s & 1
    s >>= 1
    if out:
        s ^= mask
    return s


def mask_of(n, taps):
    """the Galois mask of the polynomial x^n + sum of x^t (t in taps, t >= 1) + 1"""
    m = 1 << (n - 1)
    for t in taps:
        if t >= 1:
            m |= 1 << (t - 1)
    return m


def lfsr_period(next_fn, s0, limit=1 << 20):
    seen = {s0: 0}
    s, k = s0, 0
    while True:
        s = next_fn(s)
        k += 1
        if s in seen:
            return k - seen[s]
        seen[s] = k
        if k > limit:
            raise RuntimeError('no cycle')


def is_primitive_taps(n, taps):
    """True when the Fibonacci LFSR with these taps has period 2^n - 1 from the seed 1"""
    if 0 not in taps:
        return False
    return lfsr_period(lambda s: fib_lfsr_next(s, n, taps), 1) == (1 << n) - 1


def poly_str(n, taps):
    terms = [f'x^{n}'] + [('x' if t == 1 else f'x^{t}') if t > 0 else '1' for t in sorted(taps, reverse=True)]
    return ' + '.join(terms)


def run_lengths(seq):
    """lengths of the runs of equal bits in a cyclic sequence (the last run is merged with the first when they are equal)"""
    seq = list(seq)
    k = 0
    while k < len(seq) and seq[k] == seq[-1]:
        k += 1
    if k == len(seq):
        return [len(seq)]
    seq = seq[k:] + seq[:k]
    runs, cur = [], 1
    for a, b in zip(seq, seq[1:]):
        if a == b:
            cur += 1
        else:
            runs.append(cur)
            cur = 1
    runs.append(cur)
    return runs


def min_flipflops(n_states):
    return max(1, math.ceil(math.log2(n_states)))
