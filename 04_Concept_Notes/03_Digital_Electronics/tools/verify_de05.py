"""Re-checks every number in DE05_Arithmetic_Circuits_and_Code_Converters.md and DE05_Conceptual_Questions.md.

Run:  python3 verify_de05.py

Everything is computed from first principles with arith_lib.py (gate-level netlists, standard library only):
  * every adder, subtractor, comparator, multiplier and converter is built from gates and tested on ALL inputs (or on all inputs of a
    smaller width, plus random samples, when the width is large);
  * delays come from a longest-path analysis under an explicit delay model, and are cross-checked with an event-driven simulation
    (transport delays, glitches included) over all input changes of a small adder;
  * the 28-transistor 'mirror' full adder is checked with the switch-level simulator of Day 4 (cmos_lib.py);
  * the minimum number of NAND gates of a half adder is found by exhaustive search.
The only past-year question of the day (2025 Q24) is solved here and compared with the official answer key.
"""
import itertools
import math
import os
import random
import re

import arith_lib as L
import cmos_lib as CM
import digital_lib as D


def check(name, got, want):
    assert got == want, f'{name}: got {got!r}, expected {want!r}'
    print(f'ok  {name:<104} {got!r}')


def close(name, got, want, tol=1e-9):
    assert abs(got - want) <= tol, f'{name}: got {got!r}, expected {want!r}'
    print(f'ok  {name:<104} {got:.6g}')


def ins(n):
    return list(itertools.product((0, 1), repeat=n))


rng = random.Random(2027)

# ====================================================================================== 1. half adder, full adder
print('== 1. Half adder and full adder')
c = L.Circuit()
a, b = c.input('A'), c.input('B')
hs, hc = L.half_adder(c, a, b)
res = {(x, y): (lambda v: (v[hs], v[hc]))(c.eval({'A': x, 'B': y})) for x, y in ins(2)}
check('half adder: (sum, carry) = (A xor B, AB) and 2C + S = A + B on all 4 inputs', all(res[(x, y)] == (x ^ y, x & y) and 2 * res[(x, y)][1] + res[(x, y)][0] == x + y for x, y in ins(2)), True)

STRUCT = {'two half adders + OR': L.full_adder_2ha, 'two half adders + XOR': L.full_adder_2ha_xor, 'SOP (XOR, XOR, 3 AND, OR)': L.full_adder_sop, 'nine NAND gates': L.full_adder_nand9}
fa_circuits = {}
for name, builder in STRUCT.items():
    c = L.Circuit()
    a, b, ci = c.input('A'), c.input('B'), c.input('CIN')
    s, co = builder(c, a, b, ci)
    fa_circuits[name] = (c, s, co)
    ok = True
    for x, y, z in ins(3):
        v = c.eval({'A': x, 'B': y, 'CIN': z})
        ok &= (2 * v[co] + v[s] == x + y + z)
    check(f'full adder, {name}: 2*Cout + S = A + B + Cin on all 8 inputs', ok, True)
check('gate counts: two half adders + OR = 5 gates (2 XOR, 2 AND, 1 OR);  nine NAND gates = 9', (dict(fa_circuits['two half adders + OR'][0].counts()), len(fa_circuits['nine NAND gates'][0].gates)), ({'XOR': 2, 'AND': 2, 'OR': 1}, 9))

# the Boolean forms of the full adder
tt = {(x, y, z): ((x + y + z) % 2, int(x + y + z >= 2)) for x, y, z in ins(3)}
check('S = A xor B xor Cin = 1 exactly when an ODD number of inputs is 1', all(tt[t][0] == (sum(t) % 2) for t in tt), True)
check('Cout = majority = AB + A Cin + B Cin = G + P Cin = G xor (P Cin)',
      all(tt[(x, y, z)][1] == ((x & y) | (x & z) | (y & z)) == ((x & y) | ((x ^ y) & z)) == ((x & y) ^ ((x ^ y) & z)) for x, y, z in ins(3)), True)
check('the full adder counts the ones: (Cout, S) = the binary number of ones in (A, B, Cin)', all(2 * tt[t][1] + tt[t][0] == sum(t) for t in tt), True)
check('inverting all three inputs inverts both outputs (self-dual): FA(A\', B\', Cin\') = (S\', Cout\')', all(tt[(1 - x, 1 - y, 1 - z)] == (1 - tt[(x, y, z)][0], 1 - tt[(x, y, z)][1]) for x, y, z in ins(3)), True)
# the carry is a multiplexer: Cout = (A xor B) ? Cin : A
check('Cout = MUX(select = A xor B; 0 -> A, 1 -> Cin)  (the carry as a multiplexer)', all(tt[(x, y, z)][1] == (z if (x ^ y) else x) for x, y, z in ins(3)), True)

# --- the half adder in NAND gates: exhaustive search for the smallest circuit of two-input NAND gates
TT_A, TT_B = 0b1100, 0b1010                       # truth tables over (A, B), bit index m = 2A + B
XOR_T, AND_T, XNOR_T = 0b0110, 0b1000, 0b1001


def min_nand_gates(targets, k_max):
    """Smallest number of 2-input NAND gates (inputs A, B; a gate may use the same signal twice) whose signals include every target table."""
    targets = set(targets)

    def dfs(sigs, left):
        if targets <= set(sigs):
            return True
        if left == 0:
            return False
        n = len(sigs)
        for i in range(n):
            for j in range(i, n):
                t = (~(sigs[i] & sigs[j])) & 0xF
                if t in sigs:
                    continue
                if dfs(sigs + [t], left - 1):
                    return True
        return False
    for k in range(0, k_max + 1):
        if dfs([TT_A, TT_B], k):
            return k
    return None


check('exhaustive search: the XOR needs 4 two-input NAND gates', min_nand_gates([XOR_T], 5), 4)
check('exhaustive search: the AND needs 2 two-input NAND gates', min_nand_gates([AND_T], 5), 2)
check('exhaustive search: the XNOR needs 5 two-input NAND gates', min_nand_gates([XNOR_T], 6), 5)
check('exhaustive search: sum AND carry of a half adder together need 5 two-input NAND gates (4 are not enough)', min_nand_gates([XOR_T, AND_T], 5), 5)
c = L.Circuit()
a, b = c.input('A'), c.input('B')
hs, hc = L.half_adder_nand5(c, a, b)
check('the five-NAND half adder built here is correct and uses 5 gates', (all((lambda v: (v[hs], v[hc]))(c.eval({'A': x, 'B': y})) == (x ^ y, x & y) for x, y in ins(2)), len(c.gates)), (True, 5))

# --- the 28-transistor mirror adder (switch-level simulation, Day 4)
net, derived, outs = L.mirror_adder_cmos()
mirror_ok = True
for x, y, z in ins(3):
    sig = {'A': x, 'B': y, 'CIN': z}
    s_, c_ = CM.evaluate(net, sig, derived, 'SUM'), CM.evaluate(net, sig, derived, 'COUT')
    mirror_ok &= (s_ == str((x + y + z) % 2) and c_ == str(int(x + y + z >= 2)))
check('mirror adder at switch level: S and Cout are full levels, correct on all 8 inputs; transistors = 10 + 14 + 2 + 2', (mirror_ok, net.count()), (True, 28))

# --- delays of the full adder made of two half adders and an OR
cc, s_net, co_net = fa_circuits['two half adders + OR']
t_ns = cc.arrival(L.notes_ns)
check('Gate-O-Pedia p. 5.26 example (XOR 2 ns, AND 1.5 ns, OR 1 ns): S at 4 ns, Cout at 4.5 ns, so the full adder takes 4.5 ns', (t_ns[s_net], t_ns[co_net]), (4.0, 4.5))
t_u = cc.arrival(L.unit)
check('unit gate delays, inputs A, B, Cin together: S at 2, Cout at 3', (t_u[s_net], t_u[co_net]), (2.0, 3.0))
LATE = 100.0
t_c = cc.arrival(L.unit, {'CIN': LATE})
check('unit gate delays, from Cin only: Cin -> S is 1 gate, Cin -> Cout is 2 gates (AND, OR)', (t_c[s_net] - LATE, t_c[co_net] - LATE), (1.0, 2.0))
t_c = cc.arrival(L.notes_ns, {'CIN': LATE})
check('in the ns model of the notes: Cin -> S = 2 ns, Cin -> Cout = 2.5 ns (AND 1.5 + OR 1)', (t_c[s_net] - LATE, t_c[co_net] - LATE), (2.0, 2.5))

# ====================================================================================== 2. subtractors
print('\n== 2. Half subtractor and full subtractor')
hs_tt = {(x, y): (x ^ y, (1 - x) & y) for x, y in ins(2)}
check('half subtractor A - B: D = A xor B, Bout = A\'B  (Bout = 1 only for A = 0, B = 1)', all(x - y == hs_tt[(x, y)][0] - 2 * hs_tt[(x, y)][1] for x, y in ins(2)), True)
fs_tt = {}
for x, y, z in ins(3):
    d_ = (x ^ y ^ z)
    bo = int(x - y - z < 0)
    fs_tt[(x, y, z)] = (d_, bo)
check('full subtractor A - B - Bin = D - 2 Bout with D = A xor B xor Bin', all(x - y - z == fs_tt[(x, y, z)][0] - 2 * fs_tt[(x, y, z)][1] for x, y, z in ins(3)), True)
check('Bout = A\'B + (A xor B)\' Bin = A\'B + A\'Bin + B Bin  (borrow); NOT the adder carry AB + A Bin + B Bin',
      (all(fs_tt[(x, y, z)][1] == (((1 - x) & y) | ((1 - (x ^ y)) & z)) == (((1 - x) & y) | ((1 - x) & z) | (y & z)) for x, y, z in ins(3)),
       all(fs_tt[(x, y, z)][1] == ((x & y) | (x & z) | (y & z)) for x, y, z in ins(3))), (True, False))
check('Bout is the majority of (A\', B, Bin): the carry output of a full adder fed with A complemented', all(fs_tt[(x, y, z)][1] == tt[(1 - x, y, z)][1] for x, y, z in ins(3)), True)
check('the sum output of that adder is D\' (not D): S(A\', B, Bin) = NOT D', all(tt[(1 - x, y, z)][0] == 1 - fs_tt[(x, y, z)][0] for x, y, z in ins(3)), True)
c = L.Circuit()
a, b, bi = c.input('A'), c.input('B'), c.input('BIN')
d1 = c.gate('XOR', a, b)
b1 = c.gate('AND', c.gate('NOT', a), b)
d_out = c.gate('XOR', d1, bi)
b2 = c.gate('AND', c.gate('NOT', d1), bi)
bout = c.gate('OR', b1, b2)
ok = all((lambda v: (v[d_out], v[bout]) == fs_tt[(x, y, z)])(c.eval({'A': x, 'B': y, 'BIN': z})) for x, y, z in ins(3))
check('full subtractor from two half subtractors and an OR: correct on all 8 inputs; 7 gates (2 XOR, 2 NOT, 2 AND, 1 OR) against 5 for the full adder: the two extra gates are the inverters', (ok, dict(c.counts())), (True, {'XOR': 2, 'NOT': 2, 'AND': 2, 'OR': 1}))
sub_ok = all(((a_ + ((~b_) & 15) + 1) & 15) == (a_ - b_) % 16 and ((a_ + ((~b_) & 15) + 1) >> 4) == int(a_ >= b_) for a_ in range(16) for b_ in range(16))
check('A - B = A + B\' + 1 in 4 bits, and the carry out is 1 exactly when A >= B (no borrow), on all 256 pairs', sub_ok, True)

# ====================================================================================== 3. ripple-carry adders
print('\n== 3. Ripple-carry adders: correctness and delay')


def build_ripple(n, fa=L.full_adder_2ha, half_first=False):
    c = L.Circuit()
    A, B = c.bus('A', n), c.bus('B', n)
    cin = c.input('CIN')
    S, cs = L.ripple_adder(c, A, B, cin, fa=fa, half_first=half_first)
    return c, A, B, cin, S, cs


for n in range(1, 6):
    c, A, B, cin, S, cs = build_ripple(n)
    bad = 0
    for x in range(1 << n):
        for y in range(1 << n):
            for z in (0, 1):
                v = c.eval({**L.assign(A, x), **L.assign(B, y), 'CIN': z})
                if L.from_bits([v[s] for s in S]) + (v[cs[-1]] << n) != x + y + z:
                    bad += 1
    assert bad == 0
print(f'ok  ripple-carry adder (two half adders + OR per stage): correct on ALL inputs for n = 1..5 (up to {1 << 11} input combinations)')
for n in range(1, 4):
    c, A, B, cin, S, cs = build_ripple(n, fa=L.full_adder_nand9)
    assert all(L.from_bits([c.eval({**L.assign(A, x), **L.assign(B, y), 'CIN': z})[s] for s in S]) + (c.eval({**L.assign(A, x), **L.assign(B, y), 'CIN': z})[cs[-1]] << n) == x + y + z
               for x in range(1 << n) for y in range(1 << n) for z in (0, 1))
print('ok  the same with nine-NAND full adders, n = 1..3')

times = {}
for n in range(1, 17):
    c, A, B, cin, S, cs = build_ripple(n)
    t = c.arrival(L.unit)
    times[n] = (t[S[-1]], t[cs[-1]], max(t[x] for x in S + cs))
check('unit gate delays: the last sum bit is valid at 2n and the final carry at 2n + 1 (n = 1..16)', all(times[n][:2] == (2.0 * n, 2.0 * n + 1) for n in times), True)
check('   n = 4, 8, 16: all outputs valid after 9, 17, 33 gate delays', (times[4][2], times[8][2], times[16][2]), (9.0, 17.0, 33.0))
c32 = build_ripple(32)
check('   n = 32: 65 gate delays (the figure on Wikipedia\'s Adder page)', c32[0].arrival(L.unit)[c32[5][-1]], 65.0)
half_times = {}
for n in range(2, 17):
    c, A, B, cin, S, cs = build_ripple(n, half_first=True)
    t = c.arrival(L.unit)
    half_times[n] = (t[S[-1]], t[cs[-1]])
check('first stage a half adder (carry-in 0): last sum at 2n - 2, carry out at 2n - 1 (n = 16: 31 gate delays, Wikipedia\'s figure)', all(half_times[n] == (2.0 * n - 2, 2.0 * n - 1) for n in half_times), True)

for n, (want_co, want_s) in {4: (12.0, 11.5), 8: (22.0, 21.5)}.items():
    c, A, B, cin, S, cs = build_ripple(n)
    t = c.arrival(L.notes_ns)
    check(f'ns model of p. 5.26 (XOR 2, AND 1.5, OR 1), {n}-bit ripple adder: carry out at {want_co} ns, last sum at {want_s} ns, all outputs at {want_co} ns', (t[cs[-1]], t[S[-1]], max(t[x] for x in S + cs)), (want_co, want_s, want_co))
check('   (the common mistake: 4 x 4.5 = 18 ns is NOT the answer for n = 4: the carry needs the full 4.5 ns only in the first stage, then 2.5 ns per stage)', (4 * 4.5, 4 * 4.5 != 12.0), (18.0, True))

# event-driven check: the real settling time never exceeds the longest-path value and reaches it
for n in (2, 3):
    c, A, B, cin, S, cs = build_ripple(n)
    vecs = [dict(**L.assign(A, x), **L.assign(B, y), CIN=z) for x in range(1 << n) for y in range(1 << n) for z in (0, 1)]
    worst = 0.0
    for old in vecs:
        for new in vecs:
            worst = max(worst, c.settle(c.simulate(old, new, L.unit), S + [cs[-1]]))
    check(f'event simulation, n = {n}: over ALL {len(vecs) ** 2} input changes the slowest settling time equals the longest path, {2 * n + 1}', worst, 2.0 * n + 1)
n = 4
c, A, B, cin, S, cs = build_ripple(n)
old = {**L.assign(A, 0b1110), **L.assign(B, 0), 'CIN': 1}
new = {**L.assign(A, 0b1111), **L.assign(B, 0), 'CIN': 1}
wf = c.simulate(old, new, L.unit)
check('n = 4: A = 1110, B = 0000, Cin = 1 and then A0 goes 0 -> 1: a carry ripples through every stage, settling at 9 = 2n + 1', c.settle(wf, S + [cs[-1]]), 9.0)
vecs = [dict(**L.assign(A, x), **L.assign(B, y), CIN=z) for x in range(16) for y in range(16) for z in (0, 1)]
samples = [(rng.choice(vecs), rng.choice(vecs)) for _ in range(6000)]
settles = [c.settle(c.simulate(o, nw, L.unit), S + [cs[-1]]) for o, nw in samples]
check('n = 4: 6000 random input changes never settle later than 9; the average is far smaller (the worst case is rare)', (max(settles) <= 9.0, sum(settles) / len(settles) < 6.0), (True, True))
print(f'      average settling time of the random changes: {sum(settles) / len(settles):.2f} gate delays (worst case 9)')

# the waveform scenario drawn in de05_ripple_waves.png: A = 1111, B = 0000, Cin 0 -> 1
c, A, B, cin, S, cs = build_ripple(4)
old = {**L.assign(A, 0b1111), **L.assign(B, 0), 'CIN': 0}
wf = c.simulate(old, {**old, 'CIN': 1}, L.unit)
check('n = 4, A = 1111, B = 0000, Cin 0 -> 1: C1..C4 rise at 2, 4, 6, 8 and S0..S3 fall at 1, 3, 5, 7, each net with a single clean transition (Cin -> Cout is 2 gate delays per stage)',
      ([wf[x][1][-1][0] for x in cs], [wf[x][1][-1][0] for x in S], all(len(wf[x][1]) == 1 for x in cs + S)), ([2.0, 4.0, 6.0, 8.0], [1.0, 3.0, 5.0, 7.0], True))
# which single input changes make the carry out of a 4-bit ripple adder (A = 1111, B = 0000, Cin = 0) travel through all four stages
base = {**L.assign(A, 0b1111), **L.assign(B, 0), 'CIN': 0}
settle_c4 = {}
for name_, new_ in (('Cin 0->1', {**base, 'CIN': 1}), ('B0 0->1', {**base, 'B0': 1}), ('B1 0->1', {**base, 'B1': 1}), ('B2 0->1', {**base, 'B2': 1}), ('B3 0->1', {**base, 'B3': 1}),
                    ('A3 1->0', {**base, 'A3': 0}), ('A0 1->0', {**base, 'A0': 0})):
    settle_c4[name_] = c.settle(c.simulate(base, new_, L.unit), [cs[-1]])
check('from A = 1111, B = 0000, Cin = 0: C4 settles at 8 for Cin 0->1 and B0 0->1 (the carry passes all four stages), 6 for B1, 4 for B2, 2 for B3, and never changes for A3 1->0 or A0 1->0', settle_c4,
      {'Cin 0->1': 8.0, 'B0 0->1': 8.0, 'B1 0->1': 6.0, 'B2 0->1': 4.0, 'B3 0->1': 2.0, 'A3 1->0': 0.0, 'A0 1->0': 0.0})

# ====================================================================================== 4. carry-lookahead
print('\n== 4. Carry-lookahead adders')
# (a) the equations
ok_xor = ok_or = True
bad_sum_or = None
for x, y, z in itertools.product(range(16), range(16), (0, 1)):
    A_, B_ = [(x >> i) & 1 for i in range(4)], [(y >> i) & 1 for i in range(4)]
    Gs = [A_[i] & B_[i] for i in range(4)]
    for pname, Ps in (('xor', [A_[i] ^ B_[i] for i in range(4)]), ('or', [A_[i] | B_[i] for i in range(4)])):
        # true carries by ripple
        cs_true, cr = [z], z
        for i in range(4):
            cr = (A_[i] & B_[i]) | (cr & (A_[i] ^ B_[i]))
            cs_true.append(cr)
        c1 = Gs[0] | (Ps[0] & z)
        c2 = Gs[1] | (Ps[1] & Gs[0]) | (Ps[1] & Ps[0] & z)
        c3 = Gs[2] | (Ps[2] & Gs[1]) | (Ps[2] & Ps[1] & Gs[0]) | (Ps[2] & Ps[1] & Ps[0] & z)
        c4 = Gs[3] | (Ps[3] & Gs[2]) | (Ps[3] & Ps[2] & Gs[1]) | (Ps[3] & Ps[2] & Ps[1] & Gs[0]) | (Ps[3] & Ps[2] & Ps[1] & Ps[0] & z)
        good = [c1, c2, c3, c4] == cs_true[1:]
        if pname == 'xor':
            ok_xor &= good
        else:
            ok_or &= good
            if bad_sum_or is None and any((Ps[i] ^ cs_true[i]) != ((A_[i] ^ B_[i] ^ cs_true[i])) for i in range(4)):
                bad_sum_or = (x, y, z)
check('C1..C4 from G and P are right on all 512 inputs of a 4-bit adder, with P = A xor B', ok_xor, True)
check('... and also with P = A + B (OR): the carries do not care which propagate is used', ok_or, True)
check('but S = P xor C is only right with the XOR propagate: with the OR propagate it fails (example found)', bad_sum_or is not None, True)
print(f'      first failing case with OR-propagate: A = {bad_sum_or[0]:04b}, B = {bad_sum_or[1]:04b}, Cin = {bad_sum_or[2]}')
check('with the XOR propagate G and P are never 1 together (P G = 0), so a bit either generates, propagates or kills the carry', all(((a_ ^ b_) & (a_ & b_)) == 0 for a_, b_ in ins(2)), True)

# (b) the netlists
c = L.Circuit()
A, B = c.bus('A', 4), c.bus('B', 4)
cin = c.input('CIN')
S4, cs4, P4, G4 = L.cla_adder(c, A, B, cin)
ok = all(L.from_bits([c.eval({**L.assign(A, x), **L.assign(B, y), 'CIN': z})[s] for s in S4]) + (c.eval({**L.assign(A, x), **L.assign(B, y), 'CIN': z})[cs4[-1]] << 4) == x + y + z
         for x in range(16) for y in range(16) for z in (0, 1))
check('4-bit carry-lookahead netlist: correct on all 512 inputs', ok, True)
t = c.arrival(L.unit)
check('unit gate delays: all P and G at 1, the carries C1..C4 at 3, the sums S1..S3 at 4 (S0 needs only C0, so it is ready at 2); all done at 4 (a 4-bit ripple adder needs 9)', (set(t[x] for x in P4 + G4), [t[x] for x in cs4], [t[x] for x in S4], max(t[x] for x in S4 + cs4)), ({1.0}, [3.0] * 4, [2.0, 4.0, 4.0, 4.0], 4.0))
check('the widest AND gate of the 4-bit CLA (the term P3 P2 P1 P0 C0 of C4) has 5 inputs, and so has the widest OR gate', (c.max_fanin('AND'), c.max_fanin('OR')), (5, 5))
cla4_gates = sum(c.counts().values())
rip4 = build_ripple(4)[0]
print(f'      gate counts: 4-bit CLA {dict(c.counts())} = {cla4_gates} gates;  4-bit ripple {dict(rip4.counts())} = {sum(rip4.counts().values())} gates')
check('the 4-bit CLA uses more gates than the 4-bit ripple adder (speed costs hardware)', cla4_gates > sum(rip4.counts().values()), True)
lit_c4 = sum(range(1, 6))
check('C4 as a sum of products has 5 terms with 1 + 2 + 3 + 4 + 5 = 15 literals', lit_c4, 15)
c8 = L.Circuit()
A8, B8 = c8.bus('A', 8), c8.bus('B', 8)
cin8 = c8.input('CIN')
S8, cs8, P8, G8 = L.cla_adder(c8, A8, B8, cin8)
t8 = c8.arrival(L.unit)
check('a one-level 8-bit CLA: still 4 gate delays in this model, but the widest gate now has 9 inputs', (max(t8[x] for x in S8), c8.max_fanin('AND'), c8.max_fanin('OR')), (4.0, 9, 9))

# the LSU "unrealistic" model: XOR = 2 units, wide gates 1 unit, p = a + b
c = L.Circuit()
A, B = c.bus('A', 4), c.bus('B', 4)
cin = c.input('CIN')
Po, Go = L.pg(c, A, B, p_op='OR')
cso = L.lookahead_carries(c, Po, Go, cin)
So = [c.gate('XOR', A[i], B[i], cin if i == 0 else cso[i - 1]) for i in range(4)]
ok = all(L.from_bits([c.eval({**L.assign(A, x), **L.assign(B, y), 'CIN': z})[s] for s in So]) == (x + y + z) & 15 for x in range(16) for y in range(16) for z in (0, 1))
check('LSU model (p = a + b, three-input XOR for the sum): the netlist is correct', ok, True)
check('   and its delay is 5 units (1 for p and g, 2 for the carries, 2 for the XOR): the "5" of the LSU notes; the same circuit is 4 in the model of the other sources',
      (max(c.arrival(L.lsu_unrealistic)[x] for x in So), max(c.arrival(L.unit)[x] for x in So)), (5.0, 4.0))

# (c) two levels: four 4-bit blocks and a lookahead-carry unit
c = L.Circuit()
A, B = c.bus('A', 16), c.bus('B', 16)
cin = c.input('CIN')
S16, c16, blk_cin = L.cla_adder_2level(c, A, B, cin)
good = True
for _ in range(4000):
    x, y, z = rng.randrange(1 << 16), rng.randrange(1 << 16), rng.randrange(2)
    v = c.eval({**L.assign(A, x), **L.assign(B, y), 'CIN': z})
    good &= (L.from_bits([v[s] for s in S16]) + (v[c16] << 16) == x + y + z)
for x, y, z in ((0xFFFF, 0, 1), (0xFFFF, 1, 0), (0xFFFF, 0xFFFF, 1), (0, 0, 0), (0x7FFF, 1, 0), (0x0FFF, 1, 0)):
    v = c.eval({**L.assign(A, x), **L.assign(B, y), 'CIN': z})
    good &= (L.from_bits([v[s] for s in S16]) + (v[c16] << 16) == x + y + z)
check('16-bit adder (four 4-bit CLA blocks and a lookahead-carry unit): correct on 4000 random and 6 corner inputs', good, True)
t = c.arrival(L.unit)
sum_t = [t[s] for s in S16]
check('unit gate delays: C16 at 5; the sums of the four blocks are ready by 4, 7, 8, 8: the 16-bit adder is ready after 8 gate delays (Wikipedia: 8)', (t[c16], [max(sum_t[k:k + 4]) for k in (0, 4, 8, 12)], max(sum_t)), (5.0, [4.0, 7.0, 8.0, 8.0], 8.0))
check('   against 33 gate delays for the 16-bit ripple-carry adder (31 if the first stage is a half adder)', (times[16][2], half_times[16][1]), (33.0, 31.0))
check('   (carry into block 0 at 0, into block 1 at 4, into blocks 2 and 3 at 5: block 1 needs only two terms, so Wikipedia\'s "5" is a safe upper bound)', [t[x] for x in blk_cin], [0.0, 4.0, 5.0, 5.0])

# ====================================================================================== 5. carry-select and carry-skip adders
print('\n== 5. Carry-select and carry-skip adders (the two block-based speed-ups)')
for name, builder, n, blk in (('carry-select', L.carry_select_adder, 6, 3), ('carry-skip', L.carry_skip_adder, 6, 3), ('carry-select', L.carry_select_adder, 8, 4), ('carry-skip', L.carry_skip_adder, 8, 4)):
    c = L.Circuit()
    A, B = c.bus('A', n), c.bus('B', n)
    cin = c.input('CIN')
    S, cout = builder(c, A, B, cin, block=blk)
    if n == 6:
        trials = [(x, y, z) for x in range(1 << n) for y in range(1 << n) for z in (0, 1)]
    else:
        trials = [(rng.randrange(256), rng.randrange(256), rng.randrange(2)) for _ in range(4000)] + [(0xFF, 0x01, 0), (0xFF, 0, 1), (0x0F, 0x01, 0), (0xF0, 0x10, 0), (0xFF, 0xFF, 1)]
    ok = all(L.from_bits([c.eval({**L.assign(A, x), **L.assign(B, y), 'CIN': z})[s_] for s_ in S]) + (c.eval({**L.assign(A, x), **L.assign(B, y), 'CIN': z})[cout] << n) == x + y + z for x, y, z in trials)
    check(f'{name} adder, n = {n}, blocks of {blk}: correct on {"ALL" if n == 6 else len(trials)} inputs', ok, True)

c = L.Circuit()
A, B = c.bus('A', 16), c.bus('B', 16)
cin = c.input('CIN')
S, cout = L.carry_select_adder(c, A, B, cin, block=4)
t = c.arrival(L.unit_mux2)
sel_all, sel_c = max(t[s_] for s_ in S), t[cout]
check('16-bit carry-select adder, 4-bit blocks, gate = 1 unit and 2:1 multiplexer = 2 units: carry out and all sums ready at 15 (ripple: 33, CLA: 8)', (sel_c, sel_all), (15.0, 15.0))
sel_counts = dict(c.counts())
print(f'      gate count of the 16-bit carry-select adder: {sel_counts} (ripple 16-bit: {dict(build_ripple(16)[0].counts())})')
c = L.Circuit()
A, B = c.bus('A', 16), c.bus('B', 16)
cin = c.input('CIN')
S, cout = L.carry_skip_adder(c, A, B, cin, block=4)
t = c.arrival(L.unit_mux2)
skip_topological = max(max(t[s_] for s_ in S), t[cout])
vec_old = {**L.assign(A, 0), **L.assign(B, 0), 'CIN': 0}
vec_new = {**L.assign(A, 0xFFFF), **L.assign(B, 0x0001), 'CIN': 0}
wf = c.simulate(vec_old, vec_new, L.unit_mux2)
skip_real = c.settle(wf, S + [cout])
print(f'      16-bit carry-skip adder (4-bit blocks, MUX = 2 units): longest topological path {skip_topological}, but that path is FALSE (it needs the carry to ripple through a block that is being skipped);')
print(f'      the all-propagate input (A = 0xFFFF, B = 0x0001): the carry is generated in bit 0 and skips the middle blocks, settling at {skip_real}')
check('carry-skip: the real settling time for the all-propagate input is far below the topological longest path (static analysis is pessimistic)', skip_real < skip_topological, True)

# --- speed against hardware for the 16-bit netlists of arith_lib.py (the numbers of the comparison table in the note)
def adder_stats(builder, delay, **kw):
    c = L.Circuit()
    A, B = c.bus('A', 16), c.bus('B', 16)
    cin = c.input('CIN')
    r = builder(c, A, B, cin, **kw)
    S, cout = r[0], (r[1][-1] if isinstance(r[1], list) else r[1])
    t = c.arrival(delay)
    return len(c.gates), max(max(t[x] for x in S), t[cout]), max(c.max_fanin('AND'), c.max_fanin('OR'))


st_rip = adder_stats(L.ripple_adder, L.unit)
st_sel = adder_stats(L.carry_select_adder, L.unit_mux2, block=4)
st_cla2 = adder_stats(L.cla_adder_2level, L.unit, block=4)
st_cla1 = adder_stats(L.cla_adder, L.unit)
check('16-bit adders (gates, longest path in gate delays, widest AND/OR gate): ripple (80, 33, 2); carry-select with 4-bit blocks and MUX = 2 (155, 15, 2); two-level CLA (154, 8, 5); one-level CLA (200, 4, 17)',
      (st_rip, st_sel, st_cla2, st_cla1), ((80, 33.0, 2), (155, 15.0, 2), (154, 8.0, 5), (200, 4.0, 17)))
fan = []
for n_ in (4, 8, 16):
    c_ = L.Circuit()
    A_, B_ = c_.bus('A', n_), c_.bus('B', n_)
    _ = L.cla_adder(c_, A_, B_, c_.input('CIN'))
    fan.append(max(c_.max_fanin('AND'), c_.max_fanin('OR')))
check('   a one-level n-bit carry-lookahead adder needs gates with n + 1 inputs (n = 4, 8, 16: 5, 9, 17): this is what limits it', fan, [5, 9, 17])

# ====================================================================================== 6. adder-subtractor, flags, the 2025 Q24 circuit
print('\n== 6. Adder-subtractor, the flags C, V, N, Z and 2025 Q24')
c = L.Circuit()
A, B = c.bus('A', 4), c.bus('B', 4)
M = c.input('M')
S, cout, V, cin_msb = L.adder_subtractor(c, A, B, M)
ok = True
for x, y, m in itertools.product(range(16), range(16), (0, 1)):
    v = c.eval({**L.assign(A, x), **L.assign(B, y), 'M': m})
    res = L.from_bits([v[s_] for s_ in S])
    want = (x - y) % 16 if m else (x + y) % 16
    xs, ys = x - 16 * (x >> 3), y - 16 * (y >> 3)
    true = xs - ys if m else xs + ys
    ok &= (res == want and v[cout] == ((int(x >= y)) if m else int(x + y >= 16)) and v[V] == int(not -8 <= true <= 7))
check('4-bit adder-subtractor (XOR on B, Cin = M): S, carry out and V correct on all 512 inputs (carry out = 1 - borrow when M = 1)', ok, True)
check('gate count of the 4-bit adder-subtractor: 4 XOR + 4 full adders (5 gates each) + 1 XOR for V', dict(c.counts()), {'XOR': 4 + 8 + 1, 'AND': 8, 'OR': 4})


def flags(a, b, sub, n=8):
    """(S, C, V, N, Z) of a + b (sub = 0) or a - b computed as a + b' + 1 (sub = 1) in n bits."""
    mask = (1 << n) - 1
    y = (~b & mask) if sub else b
    cin = sub
    total = a + y + cin
    s = total & mask
    c_out = total >> n
    c_in_msb = ((a & (mask >> 1)) + (y & (mask >> 1)) + cin) >> (n - 1)
    return s, c_out, c_in_msb ^ c_out, s >> (n - 1), int(s == 0)


def signed(x, n=8):
    return x - (1 << n) * (x >> (n - 1))


rel = dict.fromkeys(['V_is_overflow_add', 'V_is_overflow_sub', 'C_unsigned_add', 'C_noborrow', 'Z_equal', 'NxV_signed_lt', 'N_alone_lt', 'V_same_sign_rule_add', 'V_sign_rule_sub'], True)
n_counter = 0
for a_ in range(256):
    for b_ in range(256):
        sa, sb = signed(a_), signed(b_)
        s, cc, vv, nn, zz = flags(a_, b_, 0)
        rel['V_is_overflow_add'] &= (vv == int(not -128 <= sa + sb <= 127))
        rel['C_unsigned_add'] &= (cc == int(a_ + b_ >= 256))
        rel['V_same_sign_rule_add'] &= (vv == int((a_ >> 7) == (b_ >> 7) and (s >> 7) != (a_ >> 7)))
        s, cc, vv, nn, zz = flags(a_, b_, 1)
        rel['V_is_overflow_sub'] &= (vv == int(not -128 <= sa - sb <= 127))
        rel['C_noborrow'] &= (cc == int(a_ >= b_))
        rel['Z_equal'] &= (zz == int(a_ == b_))
        rel['NxV_signed_lt'] &= ((nn ^ vv) == int(sa < sb))
        rel['V_sign_rule_sub'] &= (vv == int((a_ >> 7) != (b_ >> 7) and (s >> 7) != (a_ >> 7)))
        if nn != int(sa < sb):
            n_counter += 1
check('all 65,536 pairs of 8-bit operands, A + B: V = (carry into MSB) xor (carry out) equals the true signed overflow, and the "same sign in, other sign out" rule', (rel['V_is_overflow_add'], rel['V_same_sign_rule_add']), (True, True))
check('   and the carry out C is the unsigned overflow of A + B', rel['C_unsigned_add'], True)
check('A - B = A + B\' + 1:  V = true signed overflow, and V = "operand signs differ and the result sign differs from A"', (rel['V_is_overflow_sub'], rel['V_sign_rule_sub']), (True, True))
check('A - B: C = 1 exactly when A >= B (unsigned, no borrow); Z = 1 exactly when A = B; N xor V = 1 exactly when A < B (signed)', (rel['C_noborrow'], rel['Z_equal'], rel['NxV_signed_lt']), (True, True, True))
print(f'      N alone is NOT the signed "less than" flag: it is wrong for {n_counter} of the 65,536 pairs, exactly the pairs for which A - B overflows (V = 1)')
n_wrong_is_v = all((flags(x, y, 1)[3] != int(signed(x) < signed(y))) == bool(flags(x, y, 1)[2]) for x in range(256) for y in range(256))
check('N alone is wrong exactly when V = 1 (all 65,536 pairs); examples: 0x80 - 0x01 gives (N, V) = (0, 1) although -128 < 1, and 0x7F - 0xFF gives (N, V) = (1, 1) although 127 > -1', (n_wrong_is_v, flags(0x80, 0x01, 1)[3], flags(0x80, 0x01, 1)[2], flags(0x7F, 0xFF, 1)[3], flags(0x7F, 0xFF, 1)[2]), (True, 0, 1, 1, 1))
# worked values for the note and the questions
check('4-bit  6 - 7: 0110 + 1000 + 1 = 1111 with carry out 0 (a borrow); signed result -1 correct (V = 0)', (format((6 + ((~7) & 15) + 1) & 15, '04b'), (6 + ((~7) & 15) + 1) >> 4), ('1111', 0))
# the number of overflowing pairs in 4 bits
ov4 = sum(1 for x in range(16) for y in range(16) if not -8 <= (x - 16 * (x >> 3)) + (y - 16 * (y >> 3)) <= 7)
cy4 = sum(1 for x in range(16) for y in range(16) if x + y >= 16)
check('4-bit signed addition: 64 of the 256 ordered pairs overflow (28 positive + positive, 36 negative + negative); unsigned: 120 pairs carry out', (ov4, cy4), (64, 120))
check('   split: positive + positive = 28, negative + negative = 36', (sum(1 for x in range(8) for y in range(8) if x + y > 7), sum(1 for x in range(8, 16) for y in range(8, 16) if (x - 16) + (y - 16) < -8)), (28, 36))
ov8 = sum(1 for x in range(256) for y in range(256) if not -128 <= signed(x) + signed(y) <= 127)
print(f'      8-bit signed addition: {ov8} of 65,536 ordered pairs overflow ({100 * ov8 / 65536:.2f} %)')

# --- 2025 Q24: a full adder, an XOR gate on Y and Z, Z also drives the carry-in, F is the 2-bit output {Cout, S}
c = L.Circuit()
X, Y, Z = c.input('X'), c.input('Y'), c.input('Z')
w = c.gate('XOR', Y, Z)
s_q, co_q = L.full_adder_2ha(c, X, w, Z)
F = {}
for z in (0, 1):
    for x, y in ins(2):
        v = c.eval({'X': x, 'Y': y, 'Z': z})
        F[(z, x, y)] = 2 * v[co_q] + v[s_q]
print('      2025 Q24 circuit, F = 2*Cout + S:   Z = 0:', [F[(0, x, y)] for x, y in ins(2)], '  Z = 1:', [F[(1, x, y)] for x, y in ins(2)], '   (rows XY = 00, 01, 10, 11)')
cand = {'A adder (F = X + Y)':               lambda x, y: x + y,
        'B subtractor (F = X - Y + 2, i.e. D = X xor Y and Cout = NOT borrow)': lambda x, y: (x - y) + 2,
        'C multiplier (F = X Y)':             lambda x, y: x & y,
        'D binary-to-Gray (F = 2X + (X xor Y))': lambda x, y: 2 * x + (x ^ y)}
match1 = {k_[0]: all(F[(1, x, y)] == f(x, y) for x, y in ins(2)) for k_, f in cand.items()}
match0 = {k_[0]: all(F[(0, x, y)] == f(x, y) for x, y in ins(2)) for k_, f in cand.items()}
check('2025 Q24: with Z = 1 only option (B), the subtractor, matches the circuit', match1, {'A': False, 'B': True, 'C': False, 'D': False})
check('   with Z = 0 the same circuit is an ADDER (half adder: S = X xor Y, Cout = XY)', match0, {'A': True, 'B': False, 'C': False, 'D': False})
check('   with Z = 1: F = X + Y\' + 1 (the XOR inverts Y and the carry-in adds the 1): S = X xor Y, Cout = X + Y\' = NOT (X\'Y)', all(F[(1, x, y)] == x + (1 - y) + 1 for x, y in ins(2)), True)
OFFICIAL_2025_Q24 = 'B'          # 02_Previous_Year_Papers/2025/GATE2025_EC_AnswerKey.pdf, Q.24 (session 6, MCQ): B
check('2025 Q24 official answer key: B (a subtractor)', [k_ for k_, v in match1.items() if v][0], OFFICIAL_2025_Q24)
# the same circuit with the XOR on X instead of Y (practice variant, Q14)
c = L.Circuit()
X, Y, Z = c.input('X'), c.input('Y'), c.input('Z')
w = c.gate('XOR', X, Z)
s_v, co_v = L.full_adder_2ha(c, w, Y, Z)
Fv = {(z, x, y): 2 * c.eval({'X': x, 'Y': y, 'Z': z})[co_v] + c.eval({'X': x, 'Y': y, 'Z': z})[s_v] for z in (0, 1) for x, y in ins(2)}
check('variant with the XOR on X: for Z = 1, F = Y - X + 2 (it subtracts the other way round); for Z = 0, F = X + Y', (all(Fv[(1, x, y)] == y - x + 2 for x, y in ins(2)), all(Fv[(0, x, y)] == x + y for x, y in ins(2))), (True, True))

# ====================================================================================== 7. BCD and excess-3 adders
print('\n== 7. BCD adder and excess-3 adder')
c = L.Circuit()
A4, B4 = c.bus('A', 4), c.bus('B', 4)
cin = c.input('CIN')
Sd, kd, Zd, c2 = L.bcd_digit_adder(c, A4, B4, cin)
ok, c2_rule, exclusive, corrections, z_ok = True, True, True, [0, 0], True
for x, y, z in itertools.product(range(10), range(10), (0, 1)):
    v = c.eval({**L.assign(A4, x), **L.assign(B4, y), 'CIN': z})
    tot = x + y + z
    co_first = tot >> 4                                           # carry out of the FIRST (binary) adder, from the arithmetic
    ok &= (L.from_bits([v[s_] for s_ in Sd]) == tot % 10 and v[kd] == int(tot >= 10))
    z_ok &= (L.from_bits([v[s_] for s_ in Zd]) == tot % 16)       # Z is the binary sum, low four bits
    c2_rule &= (v[c2] == int(10 <= tot <= 15))                    # the SECOND adder carries exactly when the binary sum is 10..15
    exclusive &= not (co_first and v[c2])                         # and never together with the first adder's carry
    ok &= (v[kd] == (co_first | v[c2]))                           # so K = (first carry) OR (second carry)
    corrections[z] += v[kd]
check('BCD digit adder (4-bit adder + K = CO + Z3Z2 + Z3Z1 + a second adder adding 0110): correct for all 200 digit pairs with carry in', (ok, z_ok), (True, True))
check('the carry out of the CORRECTING adder is 1 exactly when the binary sum is 10..15, and never together with the first adder\'s carry (sums 16..19); K = the first carry OR the second carry', (c2_rule, exclusive), (True, True))
check('the correction (add 0110) is needed in 45 of the 100 digit pairs with Cin = 0 and 55 of the 100 with Cin = 1 (a + b + cin >= 10): 100 of the 200 cases', (corrections[0], corrections[1], sum(corrections)), (45, 55, 100))
K_ok = all((int(z >= 16) | ((z >> 3) & (z >> 2) & 1) | ((z >> 3) & (z >> 1) & 1)) == int(z >= 10) for z in range(20))
check('K = CO + Z3 Z2 + Z3 Z1 is 1 exactly for the binary sums 10..19 (5-bit sum CO Z3 Z2 Z1 Z0 = 0..19)', K_ok, True)
# the largest binary sum a legal BCD digit pair can make is 9 + 9 + 1 = 19, so the 'sums above 19' never have to be recognised
check('   the largest possible binary sum of two BCD digits and a carry is 9 + 9 + 1 = 19 (so K never has to handle sums of 20 or more)', max(x + y + z for x, y, z in itertools.product(range(10), range(10), (0, 1))), 19)
# two-digit chain
c = L.Circuit()
A8, B8 = c.bus('A', 8), c.bus('B', 8)
cin = c.input('CIN')
lo, k_lo, z_lo, _ = L.bcd_digit_adder(c, A8[:4], B8[:4], cin)
hi, k_hi, z_hi, _ = L.bcd_digit_adder(c, A8[4:], B8[4:], k_lo)
ok = True
for x in range(100):
    for y in range(100):
        v = c.eval({**L.assign(A8, int(f'{x // 10:04b}{x % 10:04b}', 2)), **L.assign(B8, int(f'{y // 10:04b}{y % 10:04b}', 2)), 'CIN': 0})
        digits = L.from_bits([v[s_] for s_ in lo]), L.from_bits([v[s_] for s_ in hi])
        ok &= (100 * v[k_hi] + 10 * digits[1] + digits[0] == x + y)
check('two BCD digits + two BCD digits (two digit adders in a chain): correct for all 10,000 pairs, with the carry out as the hundreds digit', ok, True)
v = c.eval({**L.assign(A8, 0x75), **L.assign(B8, 0x58), 'CIN': 0})
check('75 + 58: both digit stages need the correction (K = 1 twice); the result is 133 = 1 0011 0011 in BCD', (v[k_lo], v[k_hi], 100 * v[k_hi] + 10 * L.from_bits([v[s_] for s_ in hi]) + L.from_bits([v[s_] for s_ in lo])), (1, 1, 133))
check('   the binary sums before the correction: 5 + 8 = 1101 (13: no carry out of the 4-bit adder, but Z3 Z2 = 1) and 7 + 5 + 1 = 1101 (13); adding 0110 gives 1 0011 each time', (format(L.from_bits([v[s_] for s_ in z_lo]), '04b'), format(L.from_bits([v[s_] for s_ in z_hi]), '04b'), format(0b1101 + 0b0110, '05b')), ('1101', '1101', '10011'))
# excess-3
c = L.Circuit()
A4, B4 = c.bus('A', 4), c.bus('B', 4)
cin = c.input('CIN')
Se, coe = L.excess3_digit_adder(c, A4, B4, cin)
ok, rule = True, True
for x, y, z in itertools.product(range(10), range(10), (0, 1)):
    v = c.eval({**L.assign(A4, x + 3), **L.assign(B4, y + 3), 'CIN': z})
    tot = x + y + z
    ok &= (L.from_bits([v[s_] for s_ in Se]) == tot % 10 + 3 and v[coe] == int(tot >= 10))
    bin_sum = (x + 3) + (y + 3) + z                      # the plain binary sum of the two excess-3 digits = tot + 6
    rule &= ((bin_sum >= 16) == (tot >= 10)) and bin_sum == tot + 6
check('excess-3 digit adder (binary add; carry out -> add 0011, no carry -> add 1101 = subtract 0011): correct for all 200 cases', (ok, rule), (True, True))

# ====================================================================================== 8. comparators
print('\n== 8. Comparators')
c = L.Circuit()
a, b = c.input('A'), c.input('B')
gt, eq, lt = L.comparator(c, [a], [b])
res = {(x, y): (c.eval({'A': x, 'B': y})[gt], c.eval({'A': x, 'B': y})[eq], c.eval({'A': x, 'B': y})[lt]) for x, y in ins(2)}
check('1-bit comparator: (A>B, A=B, A<B) = (AB\', A xnor B, A\'B), exactly one of them is 1', all(res[(x, y)] == (x & (1 - y), 1 - (x ^ y), (1 - x) & y) and sum(res[(x, y)]) == 1 for x, y in ins(2)), True)
check('   A >= B is A + B\' (= NOT A\'B)', all(int(x >= y) == (x | (1 - y)) for x, y in ins(2)), True)
c = L.Circuit()
A, B = c.bus('A', 4), c.bus('B', 4)
gt, eq, lt = L.comparator(c, A, B)
ok = all((lambda v: (v[gt], v[eq], v[lt]) == (int(x > y), int(x == y), int(x < y)))(c.eval({**L.assign(A, x), **L.assign(B, y)})) for x in range(16) for y in range(16))
check('4-bit comparator (XNOR per bit, MSB-first priority): correct on all 256 pairs', ok, True)
c2_ = L.Circuit()
A2, B2 = c2_.bus('A', 4), c2_.bus('B', 4)
xs_ = [c2_.gate('XNOR', A2[i], B2[i]) for i in range(4)]
eq2 = L.tree2(c2_, 'AND', xs_)
ok = all(c2_.eval({**L.assign(A2, x), **L.assign(B2, y)})[eq2] == int(x == y) for x in range(16) for y in range(16))
check('4-bit EQUALITY from 4 XNOR gates and a tree of 2-input AND gates: correct; gates = 4 + 3 = 7 (two levels of AND after the XNOR)', (ok, len(c2_.gates), dict(c2_.counts())), (True, 7, {'XNOR': 4, 'AND': 3}))
x3 = lambda x, y, i: int(((x >> i) & 1) == ((y >> i) & 1))
wiki_ok = all(((((x >> 3) & 1) & (1 - ((y >> 3) & 1))) | (x3(x, y, 3) & ((x >> 2) & 1) & (1 - ((y >> 2) & 1))) | (x3(x, y, 3) & x3(x, y, 2) & ((x >> 1) & 1) & (1 - ((y >> 1) & 1)))
               | (x3(x, y, 3) & x3(x, y, 2) & x3(x, y, 1) & (x & 1) & (1 - (y & 1)))) == int(x > y) for x in range(16) for y in range(16))
check('Wikipedia\'s expression (A>B) = A3B3\' + x3 A2B2\' + x3x2 A1B1\' + x3x2x1 A0B0\' is right on all 256 pairs', wiki_ok, True)


def comp_stage(a4, b4, i_gt, i_eq, i_lt):
    """a 7485-style 4-bit stage: the cascade inputs decide only when the four bits are equal."""
    if a4 > b4:
        return 1, 0, 0
    if a4 < b4:
        return 0, 0, 1
    return i_gt, i_eq, i_lt


good = wrong = 0
for x in range(256):
    for y in range(256):
        lo = comp_stage(x & 15, y & 15, 0, 1, 0)
        hi = comp_stage(x >> 4, y >> 4, *lo)
        good += (hi == (int(x > y), int(x == y), int(x < y)))
        lo_bad = comp_stage(x & 15, y & 15, 0, 0, 0)                       # lowest stage with all cascade inputs 0
        wrong += (comp_stage(x >> 4, y >> 4, *lo_bad) != (int(x > y), int(x == y), int(x < y)))
check('two 4-bit stages cascaded (low stage fed with I(A=B) = 1) compare 8-bit numbers correctly on all 65,536 pairs', good, 65536)
check('if the lowest stage is fed with all cascade inputs 0, the 256 equal pairs report "none of the three" (no output is 1)', wrong, 256)
ok = True
for x in range(256):
    for y in range(256):
        s, cc, vv, nn, zz = flags(x, y, 1)
        ok &= ((cc == 1 and zz == 0) == (x > y)) and (zz == 1) == (x == y) and (cc == 0) == (x < y)
check('comparison with a subtractor: A > B iff C = 1 and Z = 0; A = B iff Z = 1; A < B iff C = 0 (all 65,536 unsigned 8-bit pairs)', ok, True)

# ====================================================================================== 9. array multipliers
print('\n== 9. Array multipliers')


def build_mult(M, N):
    c = L.Circuit()
    A, B = c.bus('A', M), c.bus('B', N)
    st = {'HA': 0, 'FA': 0}
    P = L.array_multiplier(c, A, B, st)
    return c, A, B, P, st


def mult_eval(c, A, B, P, x, y):
    v = c.eval({**L.assign(A, x), **L.assign(B, y)})
    return L.from_bits([v[p] for p in P])


for M, N in ((2, 2), (3, 3), (4, 4), (3, 5), (5, 3), (4, 3), (3, 4)):
    c, A, B, P, st = build_mult(M, N)
    ok = all(mult_eval(c, A, B, P, x, y) == x * y for x in range(1 << M) for y in range(1 << N))
    check(f'{M}-bit x {N}-bit array multiplier (multiplicand x multiplier): correct on ALL {1 << (M + N)} inputs, {M + N} product bits', (ok, len(P)), (True, M + N))
c, A, B, P, st = build_mult(8, 8)
ok = all(mult_eval(c, A, B, P, x, y) == x * y for x, y in [(rng.randrange(256), rng.randrange(256)) for _ in range(3000)] + [(255, 255), (255, 0), (0, 255), (1, 255), (128, 128)])
check('8 x 8 array multiplier: correct on 3000 random and 5 corner inputs', ok, True)

ok_cnt = ok_bits = True
for M in range(2, 9):
    for N in range(2, 9):
        c, A, B, P, st = build_mult(M, N)
        ok_cnt &= (st == {'HA': N, 'FA': N * M - N - M}) and (c.counts()['AND'] == N * M + st['HA'] + 2 * st['FA'])
        ok_bits &= (N * M - st['FA'] == N + M)                   # every full adder removes exactly one bit; a half adder removes none
check('for all M, N = 2..8: AND gates for the partial products = N*M, half adders = N, full adders = N*M - N - M (this arrangement)', ok_cnt, True)
check('   and N*M partial-product bits - (number of full adders) = N + M product bits: each FA takes 3 bits and returns 2, each HA takes 2 and returns 2', ok_bits, True)
c, A, B, P, st = build_mult(4, 4)
check('4 x 4: 16 partial-product ANDs, 8 full adders, 4 half adders; the whole netlist is 64 gates (36 AND, 20 XOR, 8 OR)', (st, len(c.gates), dict(c.counts())), ({'HA': 4, 'FA': 8}, 64, {'AND': 36, 'XOR': 20, 'OR': 8}))
check('   the same count by formula: 16 + 4 x (1 AND + 1 XOR) + 8 x (2 AND + 2 XOR + 1 OR) = 64 gates', 16 + 4 * 2 + 8 * 5, 64)
longest = {}
for n in range(2, 13):
    c, A, B, P, st = build_mult(n, n)
    t = c.arrival(L.unit)
    longest[n] = max(t[p] for p in P)
check('longest path (unit gate delays) of the n x n array of this note: 6n - 8 for n = 3..12 (linear in n; 4 x 4: 16)', all(longest[n] == 6 * n - 8 for n in range(3, 13)), True)
print('      longest paths for n = 2..12:', [longest[n] for n in range(2, 13)])
# the product width
check('unsigned n x n product needs 2n bits: (2^n - 1)^2 >= 2^(2n-1) for n >= 2 (the top bit is really used)', all((2 ** n - 1) ** 2 >= 2 ** (2 * n - 1) for n in range(2, 17)), True)
def signed_width(v):
    w = 1
    while not -(1 << (w - 1)) <= v <= (1 << (w - 1)) - 1:
        w += 1
    return w


check('two\'s-complement n x n product needs exactly 2n bits (brute force over all pairs, n = 2..8): the extreme (-2^(n-1))^2 = 2^(2n-2) does not fit in 2n - 1 signed bits', [max(signed_width(x * y) for x in range(-(1 << (n - 1)), 1 << (n - 1)) for y in range(-(1 << (n - 1)), 1 << (n - 1))) for n in range(2, 9)], [2 * n for n in range(2, 9)])
ex = [(13 >> i) & 1 for i in range(4)], [(11 >> i) & 1 for i in range(4)]
rows = [(13 << i) if (11 >> i) & 1 else 0 for i in range(4)]
check('13 x 11: the four partial-product rows are 13, 26, 0, 104 (11 = 1011 has B2 = 0) and they add up to 143 = 1000 1111', (rows, sum(rows), format(sum(rows), '08b')), ([13, 26, 0, 104], 143, '10001111'))

# ====================================================================================== 10. code converters and parity
print('\n== 10. Gray, BCD and excess-3 converters, parity')
for n in (4, 8):
    c = L.Circuit()
    b = c.bus('B', n)
    g = L.bin_to_gray(c, b)
    ok = all(L.from_bits([c.eval(L.assign(b, x))[s_] for s_ in g]) == D.gray_encode(x) for x in range(1 << n))
    t = c.arrival(L.unit)
    check(f'binary -> Gray, n = {n}: g_i = b_i xor b_(i+1), g_(n-1) = b_(n-1); correct on all {1 << n}; {n - 1} XOR gates, one gate delay', (ok, dict(c.counts()), max(t[s_] for s_ in g)), (True, {'XOR': n - 1}, 1.0))
    c = L.Circuit()
    g_in = c.bus('G', n)
    bb = L.gray_to_bin_chain(c, g_in)
    ok = all(L.from_bits([c.eval(L.assign(g_in, x))[s_] for s_ in bb]) == D.gray_decode(x) for x in range(1 << n))
    t = c.arrival(L.unit)
    check(f'Gray -> binary (chain), n = {n}: b_(n-1) = g_(n-1), b_i = b_(i+1) xor g_i; correct on all {1 << n}; {n - 1} XOR gates, {n - 1} gate delays', (ok, dict(c.counts()), max(t[s_] for s_ in bb)), (True, {'XOR': n - 1}, float(n - 1)))
# the parallel version: every b_i as its own XOR tree
for n in (4, 8, 16):
    c = L.Circuit()
    g_in = c.bus('G', n)
    outs = [L.tree2(c, 'XOR', g_in[i:]) for i in range(n)]
    ok = True
    for x in range(1 << min(n, 8)):
        v = c.eval({**L.assign(g_in, x), **{f'G{i}': 0 for i in range(min(n, 8), n)}})
        ok &= (L.from_bits([v[s_] for s_ in outs]) == D.gray_decode(x))
    t = c.arrival(L.unit)
    check(f'Gray -> binary with an independent XOR tree for every bit, n = {n}: n(n-1)/2 = {n * (n - 1) // 2} XOR gates, depth ceil(log2 n) = {math.ceil(math.log2(n))}', (ok, len(c.gates), max(t[s_] for s_ in outs)), (True, n * (n - 1) // 2, float(math.ceil(math.log2(n)))))
check('first Gray codes of 0..7: 000 001 011 010 110 111 101 100 (successive codes differ in one bit; the unit-distance property)', ([format(D.gray_encode(i), '03b') for i in range(8)], all(bin(D.gray_encode(i) ^ D.gray_encode((i + 1) % 8)).count('1') == 1 for i in range(8))), (['000', '001', '011', '010', '110', '111', '101', '100'], True))

# binary -> BCD, 4 bits (Gate-O-Pedia pp. 5.40-5.41)
tt_b2bcd = {n_: format(n_ // 10, '01b') + format(n_ % 10, '04b') for n_ in range(16)}
notes_eq = {
    'B4': lambda a, b, c_, d: (a & b) | (a & c_),
    'B3': lambda a, b, c_, d: a & (1 - b) & (1 - c_),
    'B2': lambda a, b, c_, d: ((1 - a) & b) | (b & c_),
    'B1': lambda a, b, c_, d: ((1 - a) & c_) | (a & b & (1 - c_)),
    'B0': lambda a, b, c_, d: d}
ok = True
for n_ in range(16):
    a, b, c_, d = [(n_ >> k) & 1 for k in (3, 2, 1, 0)]
    got = ''.join(str(notes_eq[k](a, b, c_, d)) for k in ('B4', 'B3', 'B2', 'B1', 'B0'))
    ok &= (got == tt_b2bcd[n_])
check('4-bit binary -> BCD: the minimised equations of p. 5.41 (B4 = AB + AC, B3 = AB\'C\', B2 = A\'B + BC, B1 = A\'C + ABC\', B0 = D) reproduce the table of p. 5.40 for all 16 inputs', ok, True)
mins = {}
for k, bit in zip(('B4', 'B3', 'B2', 'B1'), range(4, 0, -1)):
    on = [n_ for n_ in range(16) if tt_b2bcd[n_][4 - bit] == '1']
    mins[k] = D.minimise(on, [], 4)
    check(f'   {k}: Quine-McCluskey gives the same single minimal cover as the notes', [D.sop_expr(cv, 'ABCD') for cv in mins[k]['covers']], [{'B4': 'AB + AC', 'B3': "AB'C'", 'B2': "A'B + BC", 'B1': "A'C + ABC'"}[k]] if k != 'B3' else ["AB'C'"])
check('   B0 = D because n and n - 10 have the same parity (the decimal value of a BCD number ends in the same bit)', all((n_ % 10) % 2 == n_ % 2 for n_ in range(16)), True)

# BCD -> excess-3 and back
bcd_ex = {'W': lambda a, b, c_, d: a | (b & c_) | (b & d), 'X': lambda a, b, c_, d: ((1 - b) & c_) | ((1 - b) & d) | (b & (1 - c_) & (1 - d)),
          'Y': lambda a, b, c_, d: (c_ & d) | ((1 - c_) & (1 - d)), 'Z': lambda a, b, c_, d: 1 - d}
ok = True
for n_ in range(10):
    a, b, c_, d = [(n_ >> k) & 1 for k in (3, 2, 1, 0)]
    ok &= (''.join(str(bcd_ex[k](a, b, c_, d)) for k in 'WXYZ') == format(n_ + 3, '04b'))
check('BCD -> excess-3: W = A + BC + BD, X = B\'C + B\'D + BC\'D\', Y = CD + C\'D\', Z = D\' reproduce n + 3 for n = 0..9', ok, True)
exp_min = {'W': 'A + BC + BD', 'X': "B'C + B'D + BC'D'", 'Y': "C'D' + CD", 'Z': "D'"}
for k, bitpos in zip('WXYZ', range(4)):
    on = [n_ for n_ in range(10) if format(n_ + 3, '04b')[bitpos] == '1']
    r = D.minimise(on, list(range(10, 16)), 4)
    check(f'   {k}: the minimiser (don\'t-cares 10..15) gives exactly this single minimal cover', [D.sop_expr(cv, 'ABCD') for cv in r['covers']], [exp_min[k]])
ex3_bcd = {'A': lambda w, x, y, z: (w & x) | (w & y & z), 'B': lambda w, x, y, z: ((1 - x) & (1 - y)) | ((1 - x) & (1 - z)) | (x & y & z),
           'C': lambda w, x, y, z: (y & (1 - z)) | ((1 - y) & z), 'D': lambda w, x, y, z: 1 - z}
ok = True
for n_ in range(10):
    w, x, y, z = [((n_ + 3) >> k) & 1 for k in (3, 2, 1, 0)]
    ok &= (''.join(str(ex3_bcd[k](w, x, y, z)) for k in 'ABCD') == format(n_, '04b'))
check('excess-3 -> BCD: A = WX + WYZ, B = X\'Y\' + X\'Z\' + XYZ, C = YZ\' + Y\'Z, D = Z\' reproduce n for the ten valid codes 0011..1100', ok, True)
exp_min2 = {'A': 'WX + WYZ', 'B': "X'Y' + X'Z' + XYZ", 'C': "Y'Z + YZ'", 'D': "Z'"}
for k, bitpos in zip('ABCD', range(4)):
    on = [n_ + 3 for n_ in range(10) if format(n_, '04b')[bitpos] == '1']
    r = D.minimise(on, [0, 1, 2, 13, 14, 15], 4)
    check(f'   {k}: the minimiser (don\'t-cares 0, 1, 2, 13, 14, 15) gives exactly this single minimal cover', [D.sop_expr(cv, 'WXYZ') for cv in r['covers']], [exp_min2[k]])
check('excess-3 is self-complementing: the bitwise complement of the code of d is the code of 9 - d (d = 0..9); BCD is not', (all(format(15 - (d + 3), '04b') == format((9 - d) + 3, '04b') for d in range(10)), all(format(15 - d, '04b') == format(9 - d, '04b') for d in range(10))), (True, False))
check('BCD -> excess-3 with a 4-bit adder: add 0011 (n + 3, no carry for n <= 9); excess-3 -> BCD: add 1101 (= subtract 3, discard the carry)', all((n_ + 0b0011) & 15 == n_ + 3 and ((n_ + 3 + 0b1101) & 15) == n_ for n_ in range(10)), True)

# parity
print('      parity generators')
for n in range(2, 17):
    c = L.Circuit()
    x = c.bus('D', n)
    tree = L.tree2(c, 'XOR', x)
    g_tree, d_tree = len(c.gates), c.arrival(L.unit)[tree]
    c2 = L.Circuit()
    x2 = c2.bus('D', n)
    acc = x2[0]
    for i in range(1, n):
        acc = c2.gate('XOR', acc, x2[i])
    assert (g_tree, len(c2.gates)) == (n - 1, n - 1) and d_tree == math.ceil(math.log2(n)) and c2.arrival(L.unit)[acc] == n - 1, n
check('parity of n bits (n = 2..16): n - 1 two-input XOR gates either way; a balanced tree has depth ceil(log2 n), a chain has depth n - 1 (n = 8: 3 against 7)', True, True)
c = L.Circuit()
x = c.bus('D', 8)
pt = L.tree2(c, 'XOR', x)
check('8-bit XOR tree computes the parity of all 256 inputs (1 when an odd number of inputs is 1: the even-parity bit)', all(c.eval(L.assign(x, v))[pt] == bin(v).count('1') % 2 for v in range(256)), True)
# error detection with one even-parity bit on 4 data bits
words = []
for d in range(16):
    p = bin(d).count('1') % 2
    words.append((d << 1) | p)
check('4 data bits + even parity bit: every code word has an even number of ones (16 code words of the 32 five-bit words)', all(bin(w).count('1') % 2 == 0 for w in words), True)
det = {k: 0 for k in range(1, 6)}
ok = True
for e in range(1, 32):
    wt = bin(e).count('1')
    flagged = all(bin(w ^ e).count('1') % 2 == 1 for w in words)       # the parity checker output (1 = error)
    undetected = any(bin(w ^ e).count('1') % 2 == 0 for w in words)
    ok &= (flagged != undetected) and (flagged == (wt % 2 == 1))
    det[wt] += int(flagged)
check('error patterns: the checker (XOR of all five bits) flags a pattern exactly when it flips an odd number of bits; detected by weight 1..5 = 5, 0, 10, 0, 1', (ok, [det[k] for k in range(1, 6)]), (True, [5, 0, 10, 0, 1]))
check('   16 of the 31 nonzero patterns are detected; the 15 patterns with 2 or 4 flipped bits go unnoticed; a single parity bit cannot say WHICH bit flipped', (sum(det.values()), 31 - sum(det.values())), (16, 15))

# ====================================================================================== 11. worked examples and the practice problems of the note
print('\n== 11. Worked examples and practice problems (the numbers quoted in the note)')
fa_ = lambda x, y, z: ((x + y + z) % 2, int(x + y + z >= 2))
tie = {
    'A = B = X, Cin = Y   ->  S = Y,  Cout = X':                 all(fa_(x, x, y) == (y, x) for x, y in ins(2)),
    'A = X, B = X\', Cin = Y  ->  S = Y\', Cout = Y':             all(fa_(x, 1 - x, y) == (1 - y, y) for x, y in ins(2)),
    'Cin = 0  ->  half adder: S = A xor B, Cout = AB':           all(fa_(x, y, 0) == (x ^ y, x & y) for x, y in ins(2)),
    'Cin = 1  ->  S = (A xor B)\', Cout = A + B':                 all(fa_(x, y, 1) == (1 - (x ^ y), x | y) for x, y in ins(2)),
    'B = 0, Cin = 1  ->  S = A\', Cout = A':                      all(fa_(x, 0, 1) == (1 - x, x) for x in (0, 1)),
    'A = B = Cin = X  ->  S = X, Cout = X':                       all(fa_(x, x, x) == (x, x) for x in (0, 1))}
check('tying the inputs of a full adder (the table of the note, section 1.3): all six identities hold', tie, {k: True for k in tie})

# --- carry-lookahead, a numeric example: 7 + 1 in 4 bits
a_, b_, cin_ = 0b0111, 0b0001, 0
P_ = [((a_ ^ b_) >> i) & 1 for i in range(4)]
G_ = [((a_ & b_) >> i) & 1 for i in range(4)]
C_ = [cin_]
for i in range(4):
    C_.append(G_[i] | (P_[i] & C_[i]))
S_ = [P_[i] ^ C_[i] for i in range(4)]
check('CLA example 7 + 1, Cin = 0: P3..P0 = 0110, G3..G0 = 0001, C1..C4 = 1 1 1 0, S = 1000', (format(a_ ^ b_, '04b'), format(a_ & b_, '04b'), C_[1:], ''.join(str(x) for x in S_[::-1])), ('0110', '0001', [1, 1, 1, 0], '1000'))
check('   signed overflow V = C3 xor C4 = 1 xor 0 = 1 (7 + 1 = 8 does not fit in 4 signed bits); unsigned there is no carry out', (C_[3] ^ C_[4], C_[4]), (1, 0))
a_, b_, cin_ = 0b1011, 0b0110, 1
P_ = [((a_ ^ b_) >> i) & 1 for i in range(4)]
G_ = [((a_ & b_) >> i) & 1 for i in range(4)]
C_ = [cin_]
for i in range(4):
    C_.append(G_[i] | (P_[i] & C_[i]))
S_ = [P_[i] ^ C_[i] for i in range(4)]
check('CLA example 11 + 6 + 1 = 18: P = 1101, G = 0010, C1..C4 = 1 1 1 1, S = 0010 with C4 = 1', (format(a_ ^ b_, '04b'), format(a_ & b_, '04b'), C_[1:], ''.join(str(x) for x in S_[::-1]), a_ + b_ + cin_), ('1101', '0010', [1, 1, 1, 1], '0010', 18))
# the closed form C4 from the expansion
c4_expansion = G_[3] | (P_[3] & G_[2]) | (P_[3] & P_[2] & G_[1]) | (P_[3] & P_[2] & P_[1] & G_[0]) | (P_[3] & P_[2] & P_[1] & P_[0] & cin_)
check('   and C4 from the expanded sum of products gives the same 1', c4_expansion, C_[4])

# --- P1: 16-bit ripple adder in the ns model of p. 5.26
c, A, B, cin, S, cs = build_ripple(16)
t = c.arrival(L.notes_ns)
check('P1: 16-bit ripple adder, XOR 2 ns, AND 1.5 ns, OR 1 ns: carry out at 4.5 + 15 x 2.5 = 42 ns, last sum bit at 41.5 ns', (t[cs[-1]], t[S[-1]]), (42.0, 41.5))
check('   (the per-stage carry increment is Cin -> Cout = AND 1.5 + OR 1 = 2.5 ns, and 16 x 4.5 = 72 ns would be the wrong answer)', (4.5 + 15 * 2.5, 16 * 4.5), (42.0, 72.0))

# --- P2: flags
f1 = flags(0x7A, 0x3C, 0)
f2 = flags(0x50, 0xB0, 1)
f3 = flags(0x80, 0x01, 1)
check('P2(a): 0x7A + 0x3C = 0xB6 with C = 0, V = 1, N = 1, Z = 0 (122 + 60 = 182 does not fit in 8 signed bits: two positives gave a "negative")', f1, (0xB6, 0, 1, 1, 0))
check('P2(b): 0x50 - 0xB0 as 0x50 + 0x4F + 1 = 0xA0 with C = 0, V = 1, N = 1, Z = 0 (unsigned 80 < 176: borrow; signed 80 - (-80) = 160 overflows)', f2, (0xA0, 0, 1, 1, 0))
check('   so unsigned A < B (C = 0) while signed A >= B (N xor V = 0): the two readings of the same bits disagree', (f2[1] == 0, (f2[3] ^ f2[2]) == 0), (True, True))
check('P2(c): 0x80 - 0x01 = 0x7F with C = 1, V = 1, N = 0, Z = 0 (signed -128 - 1 = -129 overflows; unsigned 128 - 1 = 127 is right)', f3, (0x7F, 1, 1, 0, 0))

# --- P3: BCD 487 + 659
c = L.Circuit()
A12, B12 = c.bus('A', 12), c.bus('B', 12)
cin = c.input('CIN')
digs, ks, zs, carry = [], [], [], cin
for k in range(3):
    s_k, kk, zz, _ = L.bcd_digit_adder(c, A12[4 * k:4 * k + 4], B12[4 * k:4 * k + 4], carry)
    digs.append(s_k)
    ks.append(kk)
    zs.append(zz)
    carry = kk
v = c.eval({**L.assign(A12, 0x487), **L.assign(B12, 0x659), 'CIN': 0})
check('P3: 487 + 659 in BCD: binary digit sums 10000, 01110, 01011 (16, 14, 11), K = 1, 1, 1, corrected digits 6, 4, 1, carry out 1: 1146', ([format(L.from_bits([v[x] for x in zs[k]]) + 16 * (7 + 9 >= 16 if k == 0 else (8 + 5 + 1 >= 16 if k == 1 else 4 + 6 + 1 >= 16)), '05b') for k in range(3)], [v[k_] for k_ in ks], [L.from_bits([v[x] for x in d]) for d in digs], v[ks[-1]]),
      (['10000', '01110', '01011'], [1, 1, 1], [6, 4, 1], 1))

# --- P5: 4 x 4 multiplier numbers
c, A, B, P, st = build_mult(4, 4)
check('P5: 13 x 11 = 143 on the 4 x 4 array netlist, and 15 x 15 = 225 (all product bits used)', (mult_eval(c, A, B, P, 13, 11), mult_eval(c, A, B, P, 15, 15)), (143, 225))

# --- P6: Gray and parity
c = L.Circuit()
b = c.bus('B', 8)
g = L.bin_to_gray(c, b)
v = c.eval(L.assign(b, 0b10110101))
check('P6(a): 10110101 -> Gray 11101111', format(L.from_bits([v[x] for x in g]), '08b'), '11101111')
c = L.Circuit()
g_in = c.bus('G', 8)
bb = L.gray_to_bin_chain(c, g_in)
v = c.eval(L.assign(g_in, 0b11011010))
check('P6(b): Gray 11011010 -> binary 10010011 (= 147)', (format(L.from_bits([v[x] for x in bb]), '08b'), L.from_bits([v[x] for x in bb])), ('10010011', 147))
check('P6(c): even parity bit of 1011001 is 0 (four ones) and of 1011101 is 1 (five ones); of the received 8-bit words 10110100 (four ones) and 10110110 (five ones) the checker flags only the second', (bin(0b1011001).count('1') % 2, bin(0b1011101).count('1') % 2, bin(0b10110100).count('1') % 2, bin(0b10110110).count('1') % 2), (0, 1, 0, 1))

# ====================================================================================== 12. the 20 conceptual questions
print('\n== 12. The 20 conceptual questions: every answer recomputed, then compared with the key of DE05_Conceptual_Questions.md')
computed = {}


def letters(d):
    return ''.join(sorted(k for k, v in d.items() if v))


fa_tt = {(x, y, z): ((x + y + z) % 2, int(x + y + z >= 2)) for x, y, z in ins(3)}          # (S, Cout)

# ---- closed forms used by several answers (checked on every n)
ok = True
for n_ in range(1, 33):
    c, A, B, cin, S, cs = build_ripple(n_)
    t = c.arrival(L.notes_ns)
    ok &= (t[cs[-1]] == 2 + 2.5 * n_ and t[S[-1]] == 1.5 + 2.5 * n_)
check('ns model of p. 5.26, every n = 1..32: carry out at 2 + 2.5 n (= 4.5 + 2.5 (n - 1)), last sum bit at 1.5 + 2.5 n (n = 32: 82 ns)', ok, True)
c32h = build_ripple(32, half_first=True)
check('unit model, half adder first, n = 32: carry out at 2n - 1 = 63, last sum at 2n - 2 = 62', (c32h[0].arrival(L.unit)[c32h[5][-1]], c32h[0].arrival(L.unit)[c32h[4][-1]]), (63.0, 62.0))

# ---- Q1: the full adder
q1 = {'A': all(fa_tt[t_][0] == sum(t_) % 2 for t_ in fa_tt),
      'B': all(fa_tt[t_][1] == int(sum(t_) >= 2) for t_ in fa_tt),
      'C': all(fa_tt[t_][1] == (t_[0] ^ t_[1] ^ t_[2]) for t_ in fa_tt),
      'D': all(fa_tt[(1 - x, 1 - y, 1 - z)] == (1 - fa_tt[(x, y, z)][0], 1 - fa_tt[(x, y, z)][1]) for x, y, z in ins(3))}
check('Q1: (A) S = odd parity true, (B) Cout = majority true, (C) Cout = A xor B xor Cin false (that is S), (D) self-dual true', q1, {'A': True, 'B': True, 'C': False, 'D': True})
computed[1] = letters(q1)

# ---- Q2: half adder from NAND gates only
q2 = min_nand_gates([XOR_T, AND_T], 5)
check('Q2: a half adder needs 5 two-input NAND gates (4 are not enough: exhaustive search)', (q2, min_nand_gates([XOR_T, AND_T], 4)), (5, None))
c = L.Circuit()
a, b = c.input('A'), c.input('B')
hs, hc = L.half_adder_nand5(c, a, b)
check('   the construction of the solution (n1 = NAND(A,B); S from three more NANDs; C = NAND(n1, n1)) is correct with 5 gates', (all((lambda v: (v[hs], v[hc]))(c.eval({'A': x, 'B': y})) == (x ^ y, x & y) for x, y in ins(2)), len(c.gates)), (True, 5))
computed[2] = q2

# ---- Q3: tying A = B = X, Cin = Y
opts3 = {'A': lambda x, y: (x ^ y, x & y), 'B': lambda x, y: (y, x), 'C': lambda x, y: (x, y), 'D': lambda x, y: (0, x | y)}
q3 = {k: all(fa_tt[(x, x, y)] == f(x, y) for x, y in ins(2)) for k, f in opts3.items()}
check('Q3: with A = B = X and Cin = Y, (S, Cout) = (Y, X): only (B)', q3, {'A': False, 'B': True, 'C': False, 'D': False})
computed[3] = letters(q3)

# ---- Q4: the full subtractor
q4 = {'A': all(fs_tt[(x, y, z)][0] == (x ^ y ^ z) for x, y, z in ins(3)),
      'B': all(fs_tt[(x, y, z)][1] == ((x & y) | (x & z) | (y & z)) for x, y, z in ins(3)),
      'C': all(fs_tt[(x, y, z)][1] == (((1 - x) & y) | ((1 - x) & z) | (y & z)) for x, y, z in ins(3)),
      'D': all(fs_tt[(x, y, z)][1] == fa_tt[(1 - x, y, z)][1] for x, y, z in ins(3))}
check('Q4: (A) D = A xor B xor Bin true, (B) Bout = adder carry FALSE, (C) Bout = A\'B + A\'Bin + B Bin true, (D) Bout = carry of FA(A\', B, Bin) true', q4, {'A': True, 'B': False, 'C': True, 'D': True})
check('   the row A = 0, B = 1, Bin = 0: a borrow is needed (Bout = 1) but the adder carry AB + A Bin + B Bin is 0', (fs_tt[(0, 1, 0)][1], (0 & 1) | (0 & 0) | (1 & 0)), (1, 0))
computed[4] = letters(q4)

# ---- Q5: 5 - 9 as 5 + 9' + 1 in four bits
a5, b5 = 5, 9
q5 = (a5 + ((~b5) & 15) + 1) & 15
check('Q5: 5 - 9 as 5 + 9\' + 1 in 4 bits = 12 with carry out 0; without the +1 it would be 11; |5 - 9| = 4', (q5, (a5 + ((~b5) & 15) + 1) >> 4, (a5 + ((~b5) & 15)) & 15, abs(a5 - b5)), (12, 0, 11, 4))
computed[5] = q5

# ---- Q6: 6-bit ripple adder in the ns model
c, A, B, cin, S, cs = build_ripple(6)
q6 = c.arrival(L.notes_ns)[cs[-1]]
check('Q6: 6-bit ripple adder, XOR 2 ns, AND 1.5 ns, OR 1 ns: carry out at 4.5 + 5 x 2.5 = 17 ns (the wrong answer 6 x 4.5 = 27)', (q6, 4.5 + 5 * 2.5, 6 * 4.5), (17.0, 17.0, 27.0))
computed[6] = q6

# ---- Q7: unit delays of an n-bit ripple adder with a full adder in stage 0
opts7 = {'A': lambda n: (2 * n + 1, 2 * n), 'B': lambda n: (3 * n, 3 * n - 1), 'C': lambda n: (2 * n - 1, 2 * n - 2), 'D': lambda n: (2 * n, 2 * n + 1)}
q7 = {k: all(times[n][1] == f(n)[0] and times[n][0] == f(n)[1] for n in range(1, 17)) for k, f in opts7.items()}
check('Q7: (carry out, last sum) = (2n + 1, 2n) for n = 1..16: only (A); (C) holds when stage 0 is a half adder', (q7, all(half_times[n][1] == opts7['C'](n)[0] and half_times[n][0] == opts7['C'](n)[1] for n in range(2, 17))), ({'A': True, 'B': False, 'C': False, 'D': False}, True))
check('   n = 4: (9, 8); n = 16: (33, 32)', ((times[4][1], times[4][0]), (times[16][1], times[16][0])), ((9.0, 8.0), (33.0, 32.0)))
computed[7] = letters(q7)

# ---- Q8: statements about the ripple adder
settles8 = list(settles)                         # the 6000 random input changes of the 4-bit adder drawn in section 3 (the 4.67 quoted in the note)
q8 = {'A': all(times[n][1] - times[n - 1][1] == 2 for n in range(2, 17)) and times[1][1] == 3,        # two gate delays per extra stage, three for the first
      'B': all(s_ == 9.0 for s_ in settles8),                                                          # "2n + 1 is reached for every input change"
      'C': settle_c4['Cin 0->1'] == 8.0,
      'D': all(times[n][1] - times[n][0] == 1 for n in range(1, 17))}
check('Q8: (A) 2 gates per stage true, (B) 2n + 1 for every change FALSE (random changes average far less), (C) C4 settles at 8 true, (D) last sum one gate before the carry out true', q8, {'A': True, 'B': False, 'C': True, 'D': True})
print(f'      6000 random input changes of the 4-bit adder: average settling {sum(settles8) / len(settles8):.2f}, maximum {max(settles8)}')
computed[8] = letters(q8)

# ---- Q9: literals of the expanded C4
c = L.Circuit()
A, B = c.bus('A', 4), c.bus('B', 4)
cin = c.input('CIN')
S4_, cs4_, P4_, G4_ = L.cla_adder(c, A, B, cin)
gate_of = {out: (op, ins_) for out, op, ins_ in c.gates}
top = gate_of[cs4_[-1]]
lits = 0
for term in top[1]:
    if term in G4_ or term in P4_ or term == cin:
        lits += 1
    else:
        op_, ins_ = gate_of[term]
        assert op_ == 'AND'
        lits += len(ins_)
check('Q9: C4 of the netlist is an OR of 5 products with 1 + 2 + 3 + 4 + 5 = 15 literals', (top[0], len(top[1]), lits), ('OR', 5, 15))
computed[9] = lits

# ---- Q10: statements about carry-lookahead adders
q10 = {'A': ok_or, 'B': bad_sum_or is None, 'C': fan[2] == 17, 'D': cla4_gates < sum(rip4.counts().values())}
check('Q10: (A) carries right with the OR propagate true, (B) the sum right with it FALSE, (C) 17-input gates at 16 bits true, (D) fewer gates than ripple FALSE (26 against 20)', q10, {'A': True, 'B': False, 'C': True, 'D': False})
check('   the numbers behind it: the failing input with the OR propagate and the gate counts', (bad_sum_or, cla4_gates, sum(rip4.counts().values())), ((1, 1, 0), 26, 20))
computed[10] = letters(q10)

# ---- Q11: 16-bit adder, four 4-bit lookahead blocks and a lookahead-carry unit
c = L.Circuit()
A, B = c.bus('A', 16), c.bus('B', 16)
cin = c.input('CIN')
S16_, c16_, blk_ = L.cla_adder_2level(c, A, B, cin)
t = c.arrival(L.unit)
q11 = max(max(t[s_] for s_ in S16_), t[c16_])
check('Q11: the 16-bit adder with four lookahead blocks and an LCU is ready after 8 gate delays (C16 at 5, block carries at 0, 4, 5, 5)', (q11, t[c16_], [t[x] for x in blk_]), (8.0, 5.0, [0.0, 4.0, 5.0, 5.0]))
computed[11] = q11

# ---- Q12: flags of 0x60 - 0xA0
s12, c12, v12, n12, z12 = flags(0x60, 0xA0, 1)
check('Q12: 0x60 - 0xA0 as 0x60 + 0x5F + 1 = 0xC0 with C = 0, V = 1, N = 1, Z = 0 (96 - (-96) = 192 overflows)', (s12, c12, v12, n12, z12, signed(0x60), signed(0xA0)), (0xC0, 0, 1, 1, 0, 96, -96))
q12 = {'A': c12 == 0 and 0x60 < 0xA0,
       'B': v12 == 1 and not -128 <= signed(0x60) - signed(0xA0) <= 127,
       'C': n12 == 1 and signed(0x60) < signed(0xA0),
       'D': (n12 ^ v12) == 0 and signed(0x60) >= signed(0xA0)}
check('Q12: (A) unsigned A < B true, (B) the signed subtraction overflowed true, (C) "N = 1 so signed A < B" FALSE, (D) signed A >= B (N xor V = 0) true', q12, {'A': True, 'B': True, 'C': False, 'D': True})
computed[12] = letters(q12)

# ---- Q13: the variant of 2025 Q24 with the XOR on X
def q24_circuit(xor_on):
    c = L.Circuit()
    X, Y, Z = c.input('X'), c.input('Y'), c.input('Z')
    if xor_on == 'Y':
        s_, co_ = L.full_adder_2ha(c, X, c.gate('XOR', Y, Z), Z)
    else:
        s_, co_ = L.full_adder_2ha(c, c.gate('XOR', X, Z), Y, Z)
    out = {}
    for z in (0, 1):
        for x, y in ins(2):
            v = c.eval({'X': x, 'Y': y, 'Z': z})
            out[(z, x, y)] = 2 * v[co_] + v[s_]
    return out


F_y, F_x = q24_circuit('Y'), q24_circuit('X')
opts13 = {'A': lambda x, y: x + y, 'B': lambda x, y: x - y + 2, 'C': lambda x, y: y - x + 2, 'D': lambda x, y: x & y}
q13 = {k: all(F_x[(1, x, y)] == f(x, y) for x, y in ins(2)) for k, f in opts13.items()}
check('Q13: XOR on X, Z = 1: F = Y - X + 2 (only (C)); the same circuit with Z = 0 is X + Y; the ORIGINAL circuit (XOR on Y) gives X - Y + 2', (q13, all(F_x[(0, x, y)] == x + y for x, y in ins(2)), all(F_y[(1, x, y)] == x - y + 2 for x, y in ins(2))),
      ({'A': False, 'B': False, 'C': True, 'D': False}, True, True))
check('   F for XY = 00, 01, 10, 11 with Z = 1 (XOR on X): 10, 11, 01, 10 (= 2, 3, 1, 2)', [format(F_x[(1, x, y)], '02b') for x, y in ins(2)], ['10', '11', '01', '10'])
computed[13] = letters(q13)

# ---- Q14: signed overflows of 4-bit addition
q14 = sum(1 for x in range(-8, 8) for y in range(-8, 8) if not -8 <= x + y <= 7)
v_count = sum(flags(x & 15, y & 15, 0, n=4)[2] for x in range(-8, 8) for y in range(-8, 8))
check('Q14: 64 of the 256 ordered pairs overflow (28 positive + positive, 36 negative + negative); the V flag of the 4-bit adder counts the same 64; unsigned carries: 120', (q14, v_count, ov4, cy4), (64, 64, 64, 120))
computed[14] = q14

# ---- Q15: what C = 1 after A - B allows one to conclude (8-bit, all 65,536 pairs)
pairs_c1 = [(x, y) for x in range(256) for y in range(256) if flags(x, y, 1)[1] == 1]
q15 = {'A': all(x >= y for x, y in pairs_c1), 'B': all(x < y for x, y in pairs_c1), 'C': all(flags(x, y, 1)[2] == 1 for x, y in pairs_c1), 'D': all(x == y for x, y in pairs_c1)}
check('Q15: C = 1 after A - B implies A >= B (unsigned) and nothing else: not A < B, not "V = 1", not A = B', q15, {'A': True, 'B': False, 'C': False, 'D': False})
check('   witnesses: 5 - 3 has (C, V) = (1, 0); 0x80 - 0x01 has (C, V) = (1, 1)', (flags(5, 3, 1)[1:3], flags(0x80, 0x01, 1)[1:3]), ((1, 0), (1, 1)))
computed[15] = letters(q15)

# ---- Q16: how often the BCD correction is needed
c = L.Circuit()
A4, B4 = c.bus('A', 4), c.bus('B', 4)
cin = c.input('CIN')
Sd, kd, Zd, c2 = L.bcd_digit_adder(c, A4, B4, cin)
needs = {0: 0, 1: 0}
for x, y, z in itertools.product(range(10), range(10), (0, 1)):
    needs[z] += c.eval({**L.assign(A4, x), **L.assign(B4, y), 'CIN': z})[kd]
q16 = needs[0] + needs[1]
check('Q16: K = 1 in 45 of the 100 cases with Cin = 0 and 55 of the 100 with Cin = 1: 100 of the 200; by counting a + b + c >= 10 as well', (needs[0], needs[1], q16, sum(1 for x, y, z in itertools.product(range(10), range(10), (0, 1)) if x + y + z >= 10)), (45, 55, 100, 100))
computed[16] = q16

# ---- Q17: comparator cascade with the cascade inputs of the low stage tied to 0
none_out = 0
for x in range(256):
    for y in range(256):
        lo = comp_stage(x & 15, y & 15, 0, 0, 0)
        hi = comp_stage(x >> 4, y >> 4, *lo)
        none_out += (hi == (0, 0, 0))
check('Q17: with the low-stage cascade inputs (0, 0, 0), exactly the 256 pairs with A = B give no output; all other pairs are decided correctly', (none_out, all((lambda lo: (lambda hi: hi == (int(x > y), int(x == y), int(x < y)))(comp_stage(x >> 4, y >> 4, *lo)))(comp_stage(x & 15, y & 15, 0, 0, 0)) for x in range(256) for y in range(256) if x != y)), (256, True))
computed[17] = none_out

# ---- Q18: full adders of a 6 x 5 array multiplier
c, A, B, P, st65 = build_mult(6, 5)
ok = all(mult_eval(c, A, B, P, x, y) == x * y for x in range(64) for y in range(32))
c, A, B, P, st56 = build_mult(5, 6)
check('Q18: the 6 x 5 array (all 2048 inputs correct) has 30 AND gates for the partial products, 5 half adders and 30 - 5 - 6 = 19 full adders; the 5 x 6 array also has 19', (ok, st65, st56['FA'], 6 * 5 - 6 - 5), (True, {'HA': 5, 'FA': 19}, 19, 19))
computed[18] = st65['FA']

# ---- Q19: converters
c4g, c8g = L.Circuit(), L.Circuit()
res19 = {}
for n_, cg in ((4, c4g), (8, c8g)):
    b_ = cg.bus('B', n_)
    g_ = L.bin_to_gray(cg, b_)
    tg = cg.arrival(L.unit)
    res19[n_] = (dict(cg.counts()) == {'XOR': n_ - 1}, max(tg[s_] for s_ in g_))
chain_depth = {}
for n_ in (4, 8):
    cg = L.Circuit()
    g_in = cg.bus('G', n_)
    bb = L.gray_to_bin_chain(cg, g_in)
    chain_depth[n_] = max(cg.arrival(L.unit)[s_] for s_ in bb)
q19 = {'A': all(res19[n_] == (True, 1.0) for n_ in (4, 8)),
       'B': all(chain_depth[n_] == 1.0 for n_ in (4, 8)),
       'C': all(tt_b2bcd[n_][-1] == str(n_ & 1) for n_ in range(16)),
       'D': all(format(15 - d, '04b') == format(9 - d, '04b') for d in range(10))}
check('Q19: (A) binary -> Gray: n - 1 XOR, depth 1 true; (B) Gray -> binary chain depth 1 FALSE (depth n - 1 = 3, 7); (C) B0 = D true; (D) BCD self-complementing FALSE', (q19, chain_depth), ({'A': True, 'B': False, 'C': True, 'D': False}, {4: 3.0, 8: 7.0}))
computed[19] = letters(q19)

# ---- Q20: what a single even-parity bit detects
words20 = [(d << 1) | (bin(d).count('1') % 2) for d in range(16)]
q20 = sum(1 for e in range(1, 32) if all(bin(w ^ e).count('1') % 2 == 1 for w in words20))
check('Q20: of the 31 non-zero error patterns on a 5-bit word, 16 flip an odd number of bits and are detected; 15 are not (10 + 5 flips of 2 and 4 bits)', (q20, 31 - q20, sum(1 for e in range(1, 32) if bin(e).count('1') % 2 == 1)), (16, 15, 16))
computed[20] = q20

# ---- the markdown file: the answer key and the "Answer:" lines of the solutions must equal the answers computed above
here = os.path.dirname(os.path.abspath(__file__))
qtext = open(os.path.join(here, '..', 'DE05_Conceptual_Questions.md'), encoding='utf-8').read()
key, in_key = {}, False
for line in qtext.splitlines():
    if 'Answer key (open after' in line:
        in_key = True
        continue
    if in_key:
        mm = re.match(r'^\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|\s*$', line)
        if mm:
            key[int(mm.group(1))] = mm.group(2)
            key[int(mm.group(3))] = mm.group(4)
        elif line.startswith('**How to read'):
            break

NUM = r'-?\d+(?:\.\d+)?'


def normalise(a):
    """MSQ/MCQ -> sorted letters; NAT -> (principal value, low, high) with low = high = value when there is no range."""
    a = a.strip()
    if a[0].isdigit() or a[0] == '-':
        nat = re.fullmatch(rf'({NUM})(?: \(range ({NUM}) to ({NUM})\))?', a)
        assert nat, f'cannot read the numerical answer {a!r}'
        val = float(nat.group(1))
        lo_v, hi_v = (float(nat.group(2)), float(nat.group(3))) if nat.group(2) is not None else (val, val)
        assert lo_v <= val <= hi_v, f'the principal value must lie inside its range: {a!r}'
        return (val, lo_v, hi_v)
    return ''.join(sorted(ch for ch in a if ch in 'ABCD'))


def agrees(norm, want):
    if isinstance(norm, tuple):
        val, lo_v, hi_v = norm
        return lo_v - 1e-9 <= want <= hi_v + 1e-9 and abs(val - want) <= 0.005 + 1e-9
    return norm == want


key_norm = {q: normalise(key[q]) for q in range(1, 21)}
check('the answer key of DE05_Conceptual_Questions.md has 20 rows', sorted(key), list(range(1, 21)))
bad = [q for q in range(1, 21) if not agrees(key_norm[q], computed[q])]
assert not bad, f'key rows that disagree with the computed answers: {[(q, key[q], computed[q]) for q in bad]}'
print('ok  every answer in the key agrees with the answer computed above (NAT: the computed value lies inside the stated range)')
for q in range(1, 21):
    print(f'      Q{q:<2} computed {computed[q]!r:<10} key {key[q]}')
solution_answers = [normalise(a_.rstrip('.')) for a_ in re.findall(r'\*\*Answer: ([^*]+?)\*\*', qtext)]
check('the document has 20 "Answer:" lines', len(solution_answers), 20)
bad = [q for q in range(1, 21) if (solution_answers[q - 1][0] if isinstance(solution_answers[q - 1], tuple) else solution_answers[q - 1]) !=
       (key_norm[q][0] if isinstance(key_norm[q], tuple) else key_norm[q])]
assert not bad, f'solutions whose Answer line differs from the key: {bad}'
print('ok  the "Answer:" line of each of the 20 solutions equals the answer key')

print('\nall DE5 checks passed')
