"""Gate-level netlists for the Day 5 arithmetic circuits (standard library only).

A `Circuit` is a list of gates in topological order.  Bit buses are lists with the LEAST significant bit first: A[0] is the LSB.  The module gives

    * evaluation of every net for a set of input values,
    * longest-path ("topological") arrival times under any delay model  delay(op, number_of_inputs) -> time,
    * an event-driven simulation with transport delays: the real settling time for one change of the inputs, glitches included,
    * builders for half and full adders (three structures), ripple-carry, carry-lookahead (one and two levels), carry-select, carry-skip,
      adder-subtractor with flags, BCD and excess-3 digit adders, comparators, array multipliers, Gray-code converters and parity trees.
"""
import itertools
import math
from collections import Counter

OPS = {
    'AND':  lambda v: int(all(v)),
    'OR':   lambda v: int(any(v)),
    'XOR':  lambda v: sum(v) & 1,
    'NAND': lambda v: 1 - int(all(v)),
    'NOR':  lambda v: 1 - int(any(v)),
    'XNOR': lambda v: 1 - (sum(v) & 1),
    'NOT':  lambda v: 1 - v[0],
    'BUF':  lambda v: v[0],
    'MUX':  lambda v: v[2] if v[0] else v[1],        # inputs (select, data0, data1)
}


# ---------------------------------------------------------------------------------------------------------- delay models
def unit(op, n):
    """every gate (any fan-in, XOR included) takes one unit; a BUF is a wire."""
    return 0.0 if op == 'BUF' else 1.0


def unit_mux2(op, n):
    """one unit per gate and two units for a 2:1 multiplexer (an AND-OR pair)."""
    return 0.0 if op == 'BUF' else (2.0 if op == 'MUX' else 1.0)


def lsu_unrealistic(op, n):
    """the 'unrealistic' model of the LSU EE 3755 notes: an XOR takes two units, every other gate one unit whatever its fan-in."""
    return 0.0 if op == 'BUF' else (2.0 if op in ('XOR', 'XNOR') else 1.0)


def notes_ns(op, n):
    """the example of Gate-O-Pedia p. 5.26: XOR 2 ns, AND 1.5 ns, OR 1 ns."""
    return {'XOR': 2.0, 'AND': 1.5, 'OR': 1.0}[op]


class Circuit:
    def __init__(self):
        self.inputs, self.gates, self._k = [], [], 0

    def input(self, name):
        self.inputs.append(name)
        return name

    def bus(self, prefix, n):
        return [self.input(f'{prefix}{i}') for i in range(n)]

    def gate(self, op, *ins, out=None):
        if out is None:
            self._k += 1
            out = f'n{self._k}'
        self.gates.append((out, op, tuple(ins)))
        return out

    # ---- evaluation
    def eval(self, values):
        v = {'0': 0, '1': 1}
        v.update(values)
        for out, op, ins in self.gates:
            v[out] = OPS[op]([v[i] for i in ins])
        return v

    def counts(self):
        return Counter(op for _, op, _ in self.gates if op != 'BUF')

    def max_fanin(self, op):
        return max((len(ins) for _, o, ins in self.gates if o == op), default=0)

    # ---- timing
    def arrival(self, delay, t_in=None):
        """Longest-path arrival time of every net (all inputs at time 0 unless t_in says otherwise)."""
        t = {'0': 0.0, '1': 0.0}
        for n in self.inputs:
            t[n] = (t_in or {}).get(n, 0.0)
        for out, op, ins in self.gates:
            t[out] = max(t[i] for i in ins) + delay(op, len(ins))
        return t

    def simulate(self, old, new, delay):
        """Event-driven simulation with transport delay: every input that differs between `old` and `new` changes at time 0.
        Returns {net: (initial value, [(time, new value), ...])}."""
        vo, vn = self.eval(old), self.eval(new)
        wf = {'0': (0, []), '1': (1, [])}
        for n in self.inputs:
            wf[n] = (vo[n], [(0.0, vn[n])] if vo[n] != vn[n] else [])
        for out, op, ins in self.gates:
            d = delay(op, len(ins))
            cur = {i: wf[i][0] for i in ins}
            init = OPS[op]([cur[i] for i in ins])
            val, trans = init, []
            events = sorted((t, i, v) for i in set(ins) for (t, v) in wf[i][1])
            k = 0
            while k < len(events):
                t = events[k][0]
                while k < len(events) and events[k][0] == t:
                    cur[events[k][1]] = events[k][2]
                    k += 1
                nv = OPS[op]([cur[i] for i in ins])
                if nv != val:
                    trans.append((t + d, nv))
                    val = nv
            wf[out] = (init, trans)
        return wf

    @staticmethod
    def settle(wf, outs):
        """Time of the last transition among the nets `outs` (0 if none of them changes)."""
        return max((wf[o][1][-1][0] for o in outs if wf[o][1]), default=0.0)


# ---------------------------------------------------------------------------------------------------------- small helpers
def and_(c, *xs):
    return xs[0] if len(xs) == 1 else c.gate('AND', *xs)


def or_(c, *xs):
    return xs[0] if len(xs) == 1 else c.gate('OR', *xs)


def tree2(c, op, xs):
    """Balanced tree of 2-input gates over the nets xs (len(xs) - 1 gates, ceil(log2 n) levels)."""
    xs = list(xs)
    while len(xs) > 1:
        nxt = [c.gate(op, xs[i], xs[i + 1]) for i in range(0, len(xs) - 1, 2)]
        if len(xs) % 2:
            nxt.append(xs[-1])
        xs = nxt
    return xs[0]


def to_bits(x, n):
    return [(x >> i) & 1 for i in range(n)]


def from_bits(bits):
    return sum(b << i for i, b in enumerate(bits))


def assign(names, value):
    """{name: bit} for a bus of nets `names` (LSB first) holding the integer `value`."""
    return {nm: (value >> i) & 1 for i, nm in enumerate(names)}


# ---------------------------------------------------------------------------------------------------------- adders
def half_adder(c, a, b):
    return c.gate('XOR', a, b), c.gate('AND', a, b)                       # (sum, carry)


def full_adder_2ha(c, a, b, cin):
    """two half adders and an OR gate: S = (a xor b) xor cin,  Cout = ab + (a xor b) cin."""
    p = c.gate('XOR', a, b)
    g = c.gate('AND', a, b)
    s = c.gate('XOR', p, cin)
    t = c.gate('AND', p, cin)
    return s, c.gate('OR', g, t)


def full_adder_2ha_xor(c, a, b, cin):
    """the same, with the final OR replaced by an XOR (the two carries are never 1 together)."""
    p = c.gate('XOR', a, b)
    g = c.gate('AND', a, b)
    s = c.gate('XOR', p, cin)
    t = c.gate('AND', p, cin)
    return s, c.gate('XOR', g, t)


def full_adder_sop(c, a, b, cin):
    """S = a xor b xor cin (two XOR gates),  Cout = ab + a cin + b cin (three AND gates and an OR gate)."""
    s = c.gate('XOR', c.gate('XOR', a, b), cin)
    return s, c.gate('OR', c.gate('AND', a, b), c.gate('AND', a, cin), c.gate('AND', b, cin))


def nand(c, x, y):
    return c.gate('NAND', x, y)


def full_adder_nand9(c, a, b, cin):
    """nine two-input NAND gates (the standard construction): the XOR of a and b is shared by the sum and the carry."""
    n1 = nand(c, a, b)
    p = nand(c, nand(c, a, n1), nand(c, b, n1))           # a xor b: four gates in all
    n5 = nand(c, p, cin)
    s = nand(c, nand(c, p, n5), nand(c, cin, n5))         # p xor cin
    return s, nand(c, n1, n5)                              # Cout = ab + p cin


def half_adder_nand5(c, a, b):
    """five two-input NAND gates: the XOR (four gates) gives the sum; its first gate, inverted, is the carry."""
    n1 = nand(c, a, b)
    s = nand(c, nand(c, a, n1), nand(c, b, n1))
    return s, nand(c, n1, n1)


def ripple_adder(c, A, B, cin, fa=full_adder_2ha, half_first=False):
    """Returns (sum bits, [c1 .. cn]).  With half_first the first stage is a half adder and `cin` is ignored (taken as 0)."""
    S, carries, carry = [], [], cin
    for i in range(len(A)):
        if i == 0 and half_first:
            s, carry = half_adder(c, A[0], B[0])
        else:
            s, carry = fa(c, A[i], B[i], carry)
        S.append(s)
        carries.append(carry)
    return S, carries


def pg(c, A, B, p_op='XOR'):
    """Bit generate G = AB and bit propagate P = A xor B (or A + B)."""
    return [c.gate(p_op, a, b) for a, b in zip(A, B)], [c.gate('AND', a, b) for a, b in zip(A, B)]


def lookahead_carries(c, P, G, cin):
    """c_1 .. c_n, each as a two-level sum of products:  c_i = G_{i-1} + P_{i-1} G_{i-2} + ... + P_{i-1} ... P_0 cin."""
    out = []
    for i in range(1, len(P) + 1):
        terms = [and_(c, G[j], *P[j + 1:i]) for j in range(i - 1, -1, -1)]
        terms.append(and_(c, cin, *P[:i]))
        out.append(or_(c, *terms))
    return out


def group_pg(c, P, G):
    """Block propagate P* = P_{n-1} ... P_0 and block generate G* = G_{n-1} + P_{n-1} G_{n-2} + ... + P_{n-1} ... P_1 G_0."""
    terms = [and_(c, G[j], *P[j + 1:]) for j in range(len(P) - 1, -1, -1)]
    return and_(c, *P), or_(c, *terms)


def cla_adder(c, A, B, cin):
    """One-level carry-lookahead adder (wide gates): returns (sum bits, [c1 .. cn], P, G)."""
    P, G = pg(c, A, B)
    cs = lookahead_carries(c, P, G, cin)
    S = [c.gate('XOR', P[i], cin if i == 0 else cs[i - 1]) for i in range(len(A))]
    return S, cs, P, G


def cla_adder_2level(c, A, B, cin, block=4):
    """Blocks of `block` bits, each with its own lookahead; a lookahead-carry unit (LCU) uses the block P*, G* to give the carry into every block.
    Returns (sum bits, carry out C_n, [carry into each block])."""
    n = len(A)
    assert n % block == 0
    P, G = pg(c, A, B)
    blocks = [(P[k:k + block], G[k:k + block]) for k in range(0, n, block)]
    ps, gs = zip(*[group_pg(c, p, g) for p, g in blocks])
    cin_blk = [cin]
    for k in range(1, len(blocks) + 1):                      # carry into block k (and, for the last one, the carry out of the adder)
        cin_blk.append(lookahead_carries(c, list(ps[:k]), list(gs[:k]), cin)[-1])
    S = []
    for k, (p, g) in enumerate(blocks):
        cs = lookahead_carries(c, p, g, cin_blk[k])
        S += [c.gate('XOR', p[i], cin_blk[k] if i == 0 else cs[i - 1]) for i in range(block)]
    return S, cin_blk[-1], cin_blk[:-1]


def mux2(c, sel, d0, d1):
    return c.gate('MUX', sel, d0, d1)


def carry_select_adder(c, A, B, cin, block=4):
    """The first block is a ripple adder with the real carry-in; every other block is built twice (carry-in 0 and 1) and a multiplexer chooses."""
    n = len(A)
    S, carries = ripple_adder(c, A[:block], B[:block], cin)
    carry = carries[-1]
    S = list(S)
    for k in range(block, n, block):
        s0, c0 = ripple_adder(c, A[k:k + block], B[k:k + block], '0')
        s1, c1 = ripple_adder(c, A[k:k + block], B[k:k + block], '1')
        S += [mux2(c, carry, x, y) for x, y in zip(s0, s1)]
        carry = mux2(c, carry, c0[-1], c1[-1])
    return S, carry


def carry_skip_adder(c, A, B, cin, block=4):
    """Ripple blocks; the carry of a block can bypass it (a multiplexer) when every bit of the block propagates."""
    n = len(A)
    S, carry = [], cin
    for k in range(0, n, block):
        a, b = A[k:k + block], B[k:k + block]
        p = [c.gate('XOR', x, y) for x, y in zip(a, b)]
        blk_p = and_(c, *p)
        s, cs = ripple_adder(c, a, b, carry)
        S += s
        carry = mux2(c, blk_p, cs[-1], carry)
    return S, carry


def adder_subtractor(c, A, B, M):
    """Y = B xor M and carry-in = M: A + B for M = 0 and A + B' + 1 = A - B for M = 1.  Returns (S, C_out, V, C_into_MSB)."""
    Y = [c.gate('XOR', b, M) for b in B]
    S, carries = ripple_adder(c, A, Y, M)
    cin_msb = carries[-2] if len(A) > 1 else M
    V = c.gate('XOR', cin_msb, carries[-1])
    return S, carries[-1], V, cin_msb


def bcd_digit_adder(c, A4, B4, cin):
    """Two BCD digits and a carry in: a 4-bit binary adder, the correction detector K = CO + Z3 Z2 + Z3 Z1 and a second adder that adds 0110
    when K = 1.  Returns (digit S3..S0, carry out = K, binary sum Z before the correction, carry out of the second adder).
    The second adder's carry is 1 exactly when the binary sum is 10..15 (no first carry, Z >= 10); it is not used, because K already carries that
    information (K = CO + that carry, and the two are never 1 together)."""
    Z, cs = ripple_adder(c, A4, B4, cin)
    k = or_(c, cs[-1], c.gate('AND', Z[3], Z[2]), c.gate('AND', Z[3], Z[1]))
    S, cs2 = ripple_adder(c, Z, ['0', k, k, '0'], '0')
    return S, k, Z, cs2[-1]


def excess3_digit_adder(c, A4, B4, cin):
    """Two excess-3 digits and a carry in: add the digits in binary; if a carry came out add 0011, otherwise add 1101 (= subtract 0011)."""
    Z, cs = ripple_adder(c, A4, B4, cin)
    co = cs[-1]
    S, _ = ripple_adder(c, Z, ['1', co, c.gate('NOT', co), c.gate('NOT', co)], '0')
    return S, co


# ---------------------------------------------------------------------------------------------------------- comparators and multipliers
def comparator(c, A, B):
    """Magnitude comparator: returns (gt, eq, lt) for A against B.  x_i = A_i xnor B_i; the most significant unequal bit decides."""
    n = len(A)
    x = [c.gate('XNOR', A[i], B[i]) for i in range(n)]
    nA = [c.gate('NOT', a) for a in A]
    nB = [c.gate('NOT', b) for b in B]
    eq = tree2(c, 'AND', x)
    gt = or_(c, *[and_(c, *[x[j] for j in range(n - 1, i, -1)], A[i], nB[i]) for i in range(n - 1, -1, -1)])
    lt = or_(c, *[and_(c, *[x[j] for j in range(n - 1, i, -1)], nA[i], B[i]) for i in range(n - 1, -1, -1)])
    return gt, eq, lt


def array_multiplier(c, A, B, stats):
    """Unsigned ripple-row array multiplier of the multiplicand A (M bits) by the multiplier B (N bits); returns N + M product bits.
    Rows of partial products are added one at a time.  A cell with only two non-constant inputs is a half adder, otherwise a full adder.
    `stats` collects the number of 'HA' and 'FA' cells."""
    M, N = len(A), len(B)
    pp = [[c.gate('AND', A[j], B[i]) for j in range(M)] for i in range(N)]
    P = [pp[0][0]]
    acc = pp[0][1:] + ['0']
    for i in range(1, N):
        carry, new = None, []
        for j in range(M):
            x, y = pp[i][j], acc[j]
            if carry is None:
                s, carry = half_adder(c, x, y)
                stats['HA'] += 1
            elif y == '0':
                s, carry = half_adder(c, x, carry)
                stats['HA'] += 1
            else:
                s, carry = full_adder_2ha(c, x, y, carry)
                stats['FA'] += 1
            new.append(s)
        P.append(new[0])
        acc = new[1:] + [carry]
    return P + acc


# ---------------------------------------------------------------------------------------------------------- code converters
def bin_to_gray(c, b):
    n = len(b)
    return [c.gate('XOR', b[i], b[i + 1]) for i in range(n - 1)] + [b[n - 1]]


def gray_to_bin_chain(c, g):
    n = len(g)
    out = [None] * n
    out[n - 1] = g[n - 1]
    for i in range(n - 2, -1, -1):
        out[i] = c.gate('XOR', out[i + 1], g[i])
    return out


def mirror_adder_cmos():
    """The 28-transistor 'mirror' full adder as a switch-level network; returns (net, derived-node order, output names)."""
    import cmos_lib as C
    carry_bar = ('P', ('S', 'A', 'B'), ('S', 'CIN', ('P', 'A', 'B')))
    sum_bar = ('P', ('S', 'A', 'B', 'CIN'), ('S', 'COB', ('P', 'A', 'B', 'CIN')))
    net = C.build_static_gate(carry_bar, out='COB', tag='c')
    net.merge(C.build_static_gate(sum_bar, out='SB', tag='s'))
    net.merge(C.build_static_gate('COB', out='COUT', tag='i1'))
    net.merge(C.build_static_gate('SB', out='SUM', tag='i2'))
    return net, ['COB', 'SB'], ('SUM', 'COUT')
