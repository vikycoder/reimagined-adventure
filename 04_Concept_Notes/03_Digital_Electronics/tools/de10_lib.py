"""Day 10 helpers: finite state machines.

Machine          a completely specified, deterministic Mealy or Moore machine kept as tables (delta, out); run it, find its reachable states
detector_*       the sequence detectors built by the "longest matched prefix" rule (Mealy: n states, Moore: n + 1 states), overlapping or not
minimise_machine state minimisation by partition refinement (Moore's method), and distinguishable_pairs, an independent implication-table method
equivalent       exact equivalence of two machines by a search of the product machine (reachable pairs of states)
moore_to_mealy / mealy_to_moore    the two conversions, with the one-cycle shift they imply
encodings        every injective state assignment, and the number of really different ones (up to renaming and complementing bits)
design_d         D flip-flop excitation equations of a machine for a given assignment, minimised with the Quine-McCluskey routine of digital_lib

Time convention, used in the note and in every check: in clock cycle t the machine is in state s_t and the input is x_t.  The output SEEN IN cycle t is
out(s_t, x_t) for a Mealy machine and out(s_t) for a Moore machine; at the clock edge that ends the cycle the state becomes delta(s_t, x_t).
Standard library only (plus digital_lib for the minimiser).
"""
import itertools
from collections import deque

from digital_lib import minimise, sop_expr, literals, eval_cover


# ======================================================================================================= machines
class Machine:
    def __init__(self, kind, states, n_in, delta, out, init, name=''):
        assert kind in ('mealy', 'moore')
        self.kind = kind
        self.states = list(states)
        self.n_in = n_in
        self.delta = dict(delta)
        self.out = dict(out)
        self.init = init
        self.name = name
        for s in self.states:
            for x in range(n_in):
                assert (s, x) in self.delta, f'{name}: no transition for state {s!r} on input {x}'
                assert self.delta[(s, x)] in self.states, f'{name}: transition to unknown state {self.delta[(s, x)]!r}'
                if kind == 'mealy':
                    assert (s, x) in self.out, f'{name}: no output for state {s!r} on input {x}'
            if kind == 'moore':
                assert s in self.out, f'{name}: no output for state {s!r}'
        assert init in self.states

    def z(self, s, x):
        """the output seen in a cycle in which the machine is in state s and the input is x"""
        return self.out[(s, x)] if self.kind == 'mealy' else self.out[s]

    def run(self, xs, s0=None):
        """(outputs seen in cycles 0 .. len(xs)-1, states s_0 .. s_len)"""
        s = self.init if s0 is None else s0
        zs, ss = [], [s]
        for x in xs:
            zs.append(self.z(s, x))
            s = self.delta[(s, x)]
            ss.append(s)
        return zs, ss

    def outputs_with_final(self, xs):
        """like run, but a Moore machine also reports the output of the final state (the cycle after the last input)"""
        zs, ss = self.run(xs)
        if self.kind == 'moore':
            zs = zs + [self.out[ss[-1]]]
        return zs, ss

    def reachable(self, s0=None):
        s0 = self.init if s0 is None else s0
        seen, q = [s0], deque([s0])
        while q:
            s = q.popleft()
            for x in range(self.n_in):
                t = self.delta[(s, x)]
                if t not in seen:
                    seen.append(t)
                    q.append(t)
        return seen

    def n_reachable(self):
        return len(self.reachable())

    def table(self):
        """rows (state, [(next, out) for each input])"""
        return [(s, [(self.delta[(s, x)], self.z(s, x)) for x in range(self.n_in)]) for s in self.states]


def machine_from_functions(kind, k_state_bits, k_in_bits, nxt, outf, init=0, name=''):
    """a machine whose states are the integers 0 .. 2^k-1 (bit i = flip-flop i) and whose inputs are 0 .. 2^m-1;
    nxt(s, x) -> next state; outf(s, x) (Mealy) or outf(s) (Moore) -> output"""
    states = list(range(1 << k_state_bits))
    n_in = 1 << k_in_bits
    delta = {(s, x): nxt(s, x) for s in states for x in range(n_in)}
    if kind == 'mealy':
        out = {(s, x): outf(s, x) for s in states for x in range(n_in)}
    else:
        out = {s: outf(s) for s in states}
    return Machine(kind, states, n_in, delta, out, init, name)


def all_strings(n_in, length):
    return itertools.product(range(n_in), repeat=length)


# ======================================================================================================= sequence detectors
def longest_prefix_suffix(p, w):
    """the largest k <= len(p) such that the first k symbols of p are the last k symbols of w (k = 0 always works)"""
    for k in range(min(len(p), len(w)), 0, -1):
        if w.endswith(p[:k]):
            return k
    return 0


def border(p, k=None):
    """the length of the longest PROPER prefix of p[:k] that is also a suffix of p[:k] (the 'failure function')"""
    k = len(p) if k is None else k
    for L in range(k - 1, 0, -1):
        if p[:L] == p[k - L:k]:
            return L
    return 0


def detector_mealy(p, overlap=True):
    """Mealy detector of the bit string p: state i (0 .. n-1) = the length of the longest suffix of the input so far that is a prefix of p;
    the output is 1 in the cycle in which the last bit of p arrives.  After a match an overlapping detector goes on from the longest
    prefix-that-is-also-a-suffix; a non-overlapping one starts again from state 0."""
    n = len(p)
    delta, out = {}, {}
    for i in range(n):
        for b in '01':
            k = longest_prefix_suffix(p, p[:i] + b)
            if k == n:
                out[(i, int(b))] = 1
                delta[(i, int(b))] = border(p, n) if overlap else 0
            else:
                out[(i, int(b))] = 0
                delta[(i, int(b))] = k
    return Machine('mealy', range(n), 2, delta, out, 0, f'Mealy detector of {p} ({"overlapping" if overlap else "non-overlapping"})')


def detector_moore(p, overlap=True):
    """Moore detector: states 0 .. n, state n (the 'found' state) has output 1; the output appears one cycle after the last bit of p."""
    n = len(p)
    delta, out = {}, {}
    for i in range(n + 1):
        out[i] = 1 if i == n else 0
        for b in '01':
            w = b if (i == n and not overlap) else p[:i] + b
            delta[(i, int(b))] = longest_prefix_suffix(p, w)
    return Machine('moore', range(n + 1), 2, delta, out, 0, f'Moore detector of {p} ({"overlapping" if overlap else "non-overlapping"})')


def detector_reference(p, xs, overlap=True):
    """what a detector must output, computed directly from the definition (no automaton): out_t = 1 iff the last n inputs up to and including x_t
    spell p (overlapping), or spell p without using a bit that belongs to an earlier match (non-overlapping)"""
    n = len(p)
    s = ''.join(str(x) for x in xs)
    z, last_end = [], -1
    for t in range(len(s)):
        hit = t + 1 >= n and s[t + 1 - n:t + 1] == p and (overlap or t - n + 1 > last_end)
        z.append(1 if hit else 0)
        if hit:
            last_end = t
    return z


# ======================================================================================================= equivalence and minimisation
def equivalent(m1, m2):
    """exact test: no input string makes the two machines differ (same-cycle outputs).  Search of the product machine."""
    assert m1.n_in == m2.n_in
    start = (m1.init, m2.init)
    seen, q = {start}, deque([start])
    while q:
        a, b = q.popleft()
        for x in range(m1.n_in):
            if m1.z(a, x) != m2.z(b, x):
                return False
            nxt = (m1.delta[(a, x)], m2.delta[(b, x)])
            if nxt not in seen:
                seen.add(nxt)
                q.append(nxt)
    return True


def first_difference(m1, m2):
    """a shortest input string on which the two machines' outputs differ, or None"""
    start = (m1.init, m2.init)
    seen = {start: ()}
    q = deque([start])
    while q:
        a, b = q.popleft()
        for x in range(m1.n_in):
            if m1.z(a, x) != m2.z(b, x):
                return seen[(a, b)] + (x,)
            nxt = (m1.delta[(a, x)], m2.delta[(b, x)])
            if nxt not in seen:
                seen[nxt] = seen[(a, b)] + (x,)
                q.append(nxt)
    return None


def _signature0(m, s):
    return (m.out[s],) if m.kind == 'moore' else tuple(m.out[(s, x)] for x in range(m.n_in))


def minimise_machine(m):
    """Moore's partition refinement.  Round 0 groups the reachable states by their outputs; each later round splits a block when two of its
    states go to different blocks on some input; stop when nothing changes.
    Returns (rounds, minimal) where rounds is the list of partitions (each a list of sorted blocks) and `minimal` is the quotient machine
    whose states are 0 .. k-1 numbered in the order of the first reachable state of each block."""
    reach = m.reachable()
    key = {s: _signature0(m, s) for s in reach}
    ids = {k: i for i, k in enumerate(sorted(set(key.values())))}
    block = {s: ids[key[s]] for s in reach}
    rounds = [_blocks(block)]
    while True:
        sig = {s: (block[s],) + tuple(block[m.delta[(s, x)]] for x in range(m.n_in)) for s in reach}
        ids = {k: i for i, k in enumerate(sorted(set(sig.values())))}
        new = {s: ids[sig[s]] for s in reach}
        if len(set(new.values())) == len(set(block.values())):
            break
        block = new
        rounds.append(_blocks(block))
    order = []
    for s in reach:
        if block[s] not in order:
            order.append(block[s])
    num = {b: i for i, b in enumerate(order)}
    rep = {b: next(s for s in reach if block[s] == b) for b in order}
    delta, out = {}, {}
    for b in order:
        s = rep[b]
        for x in range(m.n_in):
            delta[(num[b], x)] = num[block[m.delta[(s, x)]]]
            if m.kind == 'mealy':
                out[(num[b], x)] = m.out[(s, x)]
        if m.kind == 'moore':
            out[num[b]] = m.out[s]
    minimal = Machine(m.kind, range(len(order)), m.n_in, delta, out, num[block[m.init]], m.name + ' (minimised)')
    return rounds, minimal


def _blocks(block):
    d = {}
    for s, b in block.items():
        d.setdefault(b, []).append(s)
    return sorted(sorted(v) for v in d.values())


def distinguishable_pairs(m):
    """independent method (the implication table): {(s, t): length of a shortest input string that tells s from t}, for reachable states"""
    reach = sorted(m.reachable())
    dist = {}
    for a, b in itertools.combinations(reach, 2):
        if _signature0(m, a) != _signature0(m, b):
            dist[(a, b)] = 1
    length = 1
    while True:
        length += 1
        new = {}
        for a, b in itertools.combinations(reach, 2):
            if (a, b) in dist:
                continue
            for x in range(m.n_in):
                u, v = m.delta[(a, x)], m.delta[(b, x)]
                if u != v and (min(u, v), max(u, v)) in dist:
                    new[(a, b)] = length
                    break
        if not new:
            break
        dist.update(new)
    return dist


def classes_from_pairs(m, dist):
    reach = sorted(m.reachable())
    parent = {s: s for s in reach}

    def find(s):
        while parent[s] != s:
            s = parent[s]
        return s
    for a, b in itertools.combinations(reach, 2):
        if (a, b) not in dist:
            parent[find(b)] = find(a)
    d = {}
    for s in reach:
        d.setdefault(find(s), []).append(s)
    return sorted(sorted(v) for v in d.values())


# ======================================================================================================= conversions
def moore_to_mealy(m):
    """Mealy machine with the same states and arcs whose output on an arc is the Moore output of the state the arc enters (Wikipedia's rule).
    Its output in cycle t equals the Moore output in cycle t + 1: it comes one cycle EARLIER."""
    assert m.kind == 'moore'
    out = {(s, x): m.out[m.delta[(s, x)]] for s in m.states for x in range(m.n_in)}
    return Machine('mealy', m.states, m.n_in, m.delta, out, m.init, m.name + ' -> Mealy')


def moore_to_mealy_same_cycle(m):
    """Mealy machine whose output on an arc is the Moore output of the state the arc LEAVES: output stream identical to the Moore machine's"""
    assert m.kind == 'moore'
    out = {(s, x): m.out[s] for s in m.states for x in range(m.n_in)}
    return Machine('mealy', m.states, m.n_in, m.delta, out, m.init, m.name + ' -> Mealy (same cycle)')


def mealy_to_moore(m, init_out=0):
    """Moore machine whose states are the pairs (state entered, output on the arc that entered it); start = (init, init_out).
    Its output in cycle t + 1 equals the Mealy output in cycle t: it comes one cycle LATER."""
    assert m.kind == 'mealy'
    start = (m.init, init_out)
    seen, q = [start], deque([start])
    delta = {}
    while q:
        s, z = q.popleft()
        for x in range(m.n_in):
            nxt = (m.delta[(s, x)], m.out[(s, x)])
            delta[((s, z), x)] = nxt
            if nxt not in seen:
                seen.append(nxt)
                q.append(nxt)
    out = {st: st[1] for st in seen}
    return Machine('moore', seen, m.n_in, delta, out, start, m.name + ' -> Moore')


def compare_shifted(mealy, moore, length):
    """every input string of exactly `length` symbols: the Moore outputs of cycles 1 .. length equal the Mealy outputs of cycles 0 .. length-1"""
    bad = 0
    for xs in all_strings(mealy.n_in, length):
        zm, _ = mealy.run(xs)
        zo, _ = moore.outputs_with_final(xs)
        if zo[1:] != zm:
            bad += 1
    return bad


# ======================================================================================================= state assignment
def encodings(n_states, k):
    """every injective assignment of codes 0 .. 2^k-1 to states 0 .. n_states-1 (a tuple whose element i is the code of state i)"""
    return list(itertools.permutations(range(1 << k), n_states))


def canonical(assign, k):
    """the smallest assignment obtainable by permuting the k code bits and complementing some of them (the same hardware up to renaming)"""
    best = None
    for perm in itertools.permutations(range(k)):
        for flip in range(1 << k):
            new = []
            for c in assign:
                r = 0
                for newpos, oldpos in enumerate(perm):
                    r |= ((c >> oldpos) & 1) << newpos
                new.append(r ^ flip)
            new = tuple(new)
            if best is None or new < best:
                best = new
    return best


def distinct_encodings(n_states, k):
    return sorted({canonical(a, k) for a in encodings(n_states, k)})


def _pack(code, x, kb, ki):
    """minterm number with the state code in the high bits and the input in the low bits (variable 0 = MSB, as digital_lib wants)"""
    return (code << ki) | x


def design_d(m, assign, k, unused='dc'):
    """D flip-flop equations of machine m for the state assignment `assign` (assign[s] = code of state s, bit i = flip-flop i).
    Variables, MSB first: Q(k-1) ... Q0 then the input bits.  `unused` = 'dc' makes every unused code a don't care.
    Returns dict(D=[cover per flip-flop (bit 0 first)], Z=cover or [covers], nvars, cost=(terms, literals))."""
    ki = (m.n_in - 1).bit_length()
    nv = k + ki
    codes = {assign[s]: s for s in m.states}
    unused_codes = [c for c in range(1 << k) if c not in codes]
    dc = []
    for c in unused_codes:
        for x in range(m.n_in):
            dc.append(_pack(c, x, k, ki))
    dcs = dc if unused == 'dc' else []
    D = []
    for i in range(k):
        ones = [_pack(assign[s], x, k, ki) for s in m.states for x in range(m.n_in) if (assign[m.delta[(s, x)]] >> i) & 1]
        D.append(sorted(minimise(ones, dcs, nv)['covers'][0], key=str))
    if m.kind == 'mealy':
        ones = [_pack(assign[s], x, k, ki) for s in m.states for x in range(m.n_in) if m.out[(s, x)]]
        Z = sorted(minimise(ones, dcs, nv)['covers'][0], key=str)
    else:
        ones = [_pack(assign[s], x, k, ki) for s in m.states if m.out[s] for x in range(m.n_in)]
        Z = sorted(minimise(ones, dcs, nv)['covers'][0], key=str)
    covers = D + [Z]
    cost = (sum(len(c) for c in covers), sum(literals(p) for c in covers for p in c))
    return dict(D=D, Z=Z, nvars=nv, k=k, ki=ki, cost=cost, assign=assign)


def design_jk(m, assign, k, unused='dc'):
    """JK flip-flop equations of machine m for the state assignment `assign`, by the excitation-table rule: for a bit that goes 0 -> 0: J = 0, K = X;
    0 -> 1: J = 1, K = X;  1 -> 0: J = X, K = 1;  1 -> 1: J = X, K = 0  (X = don't care).  Unused codes are don't cares (unused='dc').
    Returns (J covers, K covers), one cover per flip-flop (bit 0 first); the variables are those of design_d."""
    ki = (m.n_in - 1).bit_length()
    nv = k + ki
    used = set(assign)
    dcu = [(c << ki) | x for c in range(1 << k) if c not in used for x in range(m.n_in)] if unused == 'dc' else []
    J, K = [], []
    for i in range(k):
        jon, jdc, kon, kdc = [], list(dcu), [], list(dcu)
        for s_ in m.states:
            for x in range(m.n_in):
                mt = (assign[s_] << ki) | x
                q0_, q1_ = (assign[s_] >> i) & 1, (assign[m.delta[(s_, x)]] >> i) & 1
                if q0_ == 0:
                    kdc.append(mt)
                    if q1_ == 1:
                        jon.append(mt)
                else:
                    jdc.append(mt)
                    if q1_ == 0:
                        kon.append(mt)
        J.append(sorted(minimise(jon, jdc, nv)['covers'][0], key=str))
        K.append(sorted(minimise(kon, kdc, nv)['covers'][0], key=str))
    return J, K


def eval_design(des, s_code, x):
    """(next code, output) of a design for a present code and input, evaluating the covers"""
    k, ki = des['k'], des['ki']
    bits_ = [(s_code >> (k - 1 - j)) & 1 for j in range(k)] + [(x >> (ki - 1 - j)) & 1 for j in range(ki)]
    nxt = 0
    for i in range(k):
        nxt |= eval_cover(des['D'][i], bits_) << i
    return nxt, eval_cover(des['Z'], bits_)


def design_names(k, ki, state='Q', inp='X'):
    names = [f'{state}{k - 1 - j}' for j in range(k)]
    names += [inp] if ki == 1 else [f'{inp}{ki - 1 - j}' for j in range(ki)]
    return names


def design_text(des, state='Q', inp='X'):
    names = ''.join(n if len(n) == 1 else n for n in design_names(des['k'], des['ki'], state, inp))
    return names


def one_hot(m):
    """assignment with one flip-flop per state: state i -> code 1 << i"""
    return tuple(1 << i for i in range(len(m.states))), len(m.states)


def min_bits(n_states):
    return max(1, (n_states - 1).bit_length())


def bits(s, n):
    return format(s, f'0{n}b')


# ======================================================================================================= gate-level detectors on the event simulator
def detector_circuits(bits_, glitch=None, tcq_m=(2, 2), tcq_o=(2, 2), gd=1, T=20, first=10, tail=4, xd=4):
    """The overlapping 101 detector built from gates, as a Mealy circuit and as a Moore circuit, driven by the same input and clock (all times in ns).

    Mealy (states A = 00, B = 01, C = 10):  D0 = X, D1 = Q0 X', Z = Q1 X;  the same Mealy output passed through one more flip-flop is `Zreg`.
    Moore (S0 = 00, S1 = 01, S2 = 10, S3 = 11): D0 = X, D1 = Q0 X' + Q1 Q0' X, Z = Q1 Q0.
    Rising clock edges at first + T*k.  The input bit b_k is the one sampled at edge k: X changes xd (default 4) ns after the previous edge, so it is
    stable for T - xd ns before the edge it is meant for and changes xd ns after the edge (hold satisfied).  `glitch` = (t_up, t_down) adds an extra pulse on X.
    tcq_m / tcq_o = (clock-to-Q of the high bit, of the low bit) for the Mealy and the Moore state flip-flops; gd = delay of every gate.
    Returns (waveforms, t_end)."""
    from de09_lib import ESim
    s = ESim()
    n = len(bits_)
    ch, cur = [], bits_[0]
    for k in range(1, n + 1):
        b = bits_[k] if k < n else 0
        t = first + T * (k - 1) + xd
        if b != cur:
            ch.append((t, b))
            cur = b
    if glitch:
        ch += [(glitch[0], 1), (glitch[1], 0)]
    s.drive('X', ch, init=bits_[0])
    nedges = n + tail
    clk = []
    for k in range(nedges):
        clk += [(first + T * k, 1), (first + T * k + T // 2, 0)]
    s.drive('CLK', clk, init=0)
    s.gate('Xn', lambda x: 1 - x, ['X'], gd)
    # Mealy circuit
    s.ff('M0', 'X', 'CLK', tcq=tcq_m[1])
    s.gate('D1m', lambda a, b: a & b, ['M0', 'Xn'], gd)
    s.ff('M1', 'D1m', 'CLK', tcq=tcq_m[0])
    s.gate('Zm', lambda a, b: a & b, ['M1', 'X'], gd)
    s.ff('Zreg', 'Zm', 'CLK', tcq=2)
    # Moore circuit
    s.ff('N0', 'X', 'CLK', tcq=tcq_o[1])
    s.gate('N0n', lambda a: 1 - a, ['N0'], gd)
    s.gate('t1', lambda a, b: a & b, ['N0', 'Xn'], gd)
    s.gate('t2', lambda a, b, c: a & b & c, ['N1', 'N0n', 'X'], gd)
    s.gate('D1o', lambda a, b: a | b, ['t1', 't2'], gd)
    s.ff('N1', 'D1o', 'CLK', tcq=tcq_o[0])
    s.gate('Zo', lambda a, b: a & b, ['N1', 'N0'], gd)
    return s.run(first + T * nedges), first + T * nedges


def pulses(wave):
    """[(t_rise, t_fall), ...] of a waveform [(t, v), ...] (a pulse still high at the end gets t_fall = None)"""
    out, t_up = [], None
    for t, v in wave:
        if v == 1 and t_up is None:
            t_up = t
        elif v == 0 and t_up is not None:
            out.append((t_up, t))
            t_up = None
    if t_up is not None:
        out.append((t_up, None))
    return out
