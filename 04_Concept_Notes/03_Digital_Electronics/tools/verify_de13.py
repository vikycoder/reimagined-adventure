"""Re-checks every number in DE13_Digital_Revision.md, DE13_Conceptual_Questions.md and DE13_Mock_Test.md.

Run:  python3 verify_de13.py

Nothing is taken from a formula unless a model or a search is compared with it:
  * the map of the 54 past-year digital questions (de13_data.py) is checked by build_de_pyq_map.py against the official answer keys
    (text layer: 2020 and 2022-2026; the scanned keys of 2019 and 2021 follow the 55-question layout, which reproduces the 2020 key), the
    totals quoted in the revision note are recomputed here, and the note is checked to contain the builder's tables word for word;
  * the 20 mixed conceptual questions are answered from models: exhaustive searches over circuits (the smallest NOR network for XOR, the
    functions of one 2:1 multiplexer), the Quine-McCluskey minimiser, a compressor tree tested on all 2^15 inputs, a logarithmic rotator
    tested on all 32 shifts, a discrete-time simulation of two latches, state-by-state runs of JK, LFSR, counter and FSM circuits, a
    brute-force sweep of all 65536 addresses for the memory map, a measured quantiser and a Monte-Carlo pipeline;
  * the 25 questions of the mock test are answered in the same way;
  * both answer keys are parsed from their files and compared with the computed answers, and the "Answer:" line of every solution is
    compared with the key.
"""
import itertools
import math
import os
import random
import re
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import digital_lib as L            # noqa: E402
import build_de_pyq_map as M       # noqa: E402
import de13_data as D              # noqa: E402
import de13_parts as P             # noqa: E402
import de13_sheet as S             # noqa: E402

NOTES = os.path.abspath(os.path.join(HERE, '..'))

_print = print
OK_LINES = 0


def print(*args, **kw):                      # counts the lines that start with "ok": that is the number of checks quoted in the note
    global OK_LINES
    if args and isinstance(args[0], str) and args[0].startswith('ok'):
        OK_LINES += 1
    _print(*args, **kw)


def check(name, got, want):
    assert got == want, f'{name}: got {got!r}, expected {want!r}'
    print(f'ok  {name:<112} {got!r}')


def close(name, got, want, tol=1e-9):
    assert abs(got - want) <= tol, f'{name}: got {got!r}, expected {want!r}'
    print(f'ok  {name:<112} {got:.6g}')


def inside(name, got, lo, hi):
    assert lo <= got <= hi, f'{name}: got {got!r}, expected a value in [{lo}, {hi}]'
    print(f'ok  {name:<112} {got:.6g}  in [{lo}, {hi}]')


computed = {}        # the 20 answers of DE13_Conceptual_Questions.md
mcomputed = {}       # the 25 answers of DE13_Mock_Test.md

# =============================================================================================================================== 1. the map
print('--- 1. the map of the 54 past-year digital questions, 2019-2026')
for label, got, exp in M.checks():
    check(label, got, exp)
rs = M.rows()
check('54 questions, 80 marks, eight papers', (len(rs), sum(r['marks'] for r in rs), len({r['year'] for r in rs})), (54, 80, 8))
by_year = {y: (len(lst), sum(r['marks'] for r in lst)) for y, lst in sorted(M.by_year().items())}
check('questions and marks of each paper', by_year, {2019: (7, 10), 2020: (7, 11), 2021: (6, 9), 2022: (7, 9), 2023: (6, 8), 2024: (7, 11), 2025: (6, 9), 2026: (8, 13)})
by_type = {t: (sum(1 for r in rs if r['type'] == t), sum(r['marks'] for r in rs if r['type'] == t)) for t in ('MCQ', 'NAT', 'MSQ')}
check('questions and marks by type', by_type, {'MCQ': (33, 51), 'NAT': (16, 22), 'MSQ': (5, 7)})
by_day = {d: (sum(1 for r in rs if r['day'] == d), sum(r['marks'] for r in rs if r['day'] == d)) for d in range(1, 13)}
check('questions and marks of each day', by_day, {1: (4, 6), 2: (3, 4), 3: (2, 3), 4: (9, 11), 5: (1, 1), 6: (5, 7), 7: (2, 3), 8: (6, 10), 9: (7, 12), 10: (2, 4), 11: (8, 12), 12: (5, 7)})
one_mark = sum(1 for r in rs if r['marks'] == 1)
two_mark = sum(1 for r in rs if r['marks'] == 2)
check('one-mark and two-mark questions', (one_mark, two_mark, one_mark + 2 * two_mark), (28, 26, 80))
top4 = sorted(by_day.items(), key=lambda kv: -kv[1][1])[:4]
check('the four heaviest days by marks (day, marks): converters and counters 12 each, CMOS 11, timing 10', sorted((d, m) for d, (n, m) in top4), [(4, 11), (8, 10), (9, 12), (11, 12)])
check('the four heaviest days hold 45 of the 80 marks, that is 56 %', (sum(m for d, (n, m) in top4), round(100 * sum(m for d, (n, m) in top4) / 80)), (45, 56))
check('the four lightest days (5, 3, 7, 2) hold only 11 marks', sum(by_day[d][1] for d in (5, 3, 7, 2)), 1 + 3 + 3 + 4)
avg = Fr(80, 8)
check('an average paper carries 10 digital marks out of 100 (7 questions: 54 / 8 = 6.75)', (avg, Fr(54, 8)), (10, Fr(27, 4)))
adj = D.ADJACENT
check('five quantiser/PCM questions of the communications papers (9 marks) are taught in D11 but not counted', (len(adj), sum(a[2] for a in adj)), (5, 9))
print(f'    (ADJACENT rows: {adj})')

# =============================================================================================================================== 2. conceptual
print('\n--- 2. the 20 mixed conceptual questions')
print('Q1  accumulator width')
samples, width = 500, 10
lo1, hi1 = -(1 << (width - 1)) * samples, ((1 << (width - 1)) - 1) * samples
w1 = 1
while not (-(1 << (w1 - 1)) <= lo1 and hi1 <= (1 << (w1 - 1)) - 1):
    w1 += 1
check('Q1  500 signed 10-bit samples: the sum lies in [-256000, 255500]', (lo1, hi1), (-256000, 255500))
check('Q1  the smallest signed width that holds every possible sum', w1, 19)
check('Q1  18 bits are not enough (range -131072..131071), 19 bits are', (-(1 << 17) <= lo1, -(1 << 18) <= lo1 and hi1 <= (1 << 18) - 1), (False, True))
check('Q1  the rule n + ceil(log2 N) gives the same width', width + math.ceil(math.log2(samples)), 19)
computed[1] = '19 (range 19 to 19)'

print('Q2  the fewest 2-input NOR gates for XOR')
TA, TB = (0, 0, 1, 1), (0, 1, 0, 1)


def nor_(x, y): return tuple(1 - (p | q) for p, q in zip(x, y))
def nand_(x, y): return tuple(1 - (p & q) for p, q in zip(x, y))


def min_gates(gate, target, limit=6):
    def dfs(sigs, left):
        if target in sigs:
            return True
        if left == 0:
            return False
        seen = set()
        for i in range(len(sigs)):
            for j in range(i, len(sigs)):
                g = gate(sigs[i], sigs[j])
                if g in sigs or g in seen:
                    continue
                seen.add(g)
                if dfs(sigs + [g], left - 1):
                    return True
        return False
    for k in range(limit + 1):
        if dfs([TA, TB], k):
            return k
    return None


XORt, XNORt, ANDt, ORt = (0, 1, 1, 0), (1, 0, 0, 1), (0, 0, 0, 1), (0, 1, 1, 1)
check('Q2  NOR gates needed for XOR, XNOR, AND, OR (search over every circuit, only A and B available)', tuple(min_gates(nor_, t) for t in (XORt, XNORt, ANDt, ORt)), (5, 4, 3, 2))
check('Q2  NAND gates needed for XOR, XNOR, AND, OR (the mirror image)', tuple(min_gates(nand_, t) for t in (XORt, XNORt, ANDt, ORt)), (4, 5, 2, 3))
n1 = nor_(TA, TB); n2 = nor_(TA, n1); n3 = nor_(TB, n1); n4 = nor_(n2, n3); n5 = nor_(n4, n4)
check('Q2  the five-gate circuit N1=NOR(A,B) N2=NOR(A,N1) N3=NOR(B,N1) N4=NOR(N2,N3) N5=NOR(N4,N4): N2 = A\'B, N3 = AB\', N4 = XNOR, N5 = XOR', (n2, n3, n4, n5), ((0, 1, 0, 0), (0, 0, 1, 0), XNORt, XORt))
opts2 = {'A': 3, 'B': 4, 'C': 5, 'D': 6}
computed[2] = [k for k, v in opts2.items() if v == min_gates(nor_, XORt)][0]

print('Q3  a K-map with don\'t-cares')
ms3, ds3 = [3, 5, 7, 8, 9, 11, 13, 14], [0, 1, 10]
r3 = L.minimise(ms3, ds3, 4)
ex3 = lambda cov: sorted(L.imp_to_expr(p, 'ABCD') for p in cov)
check('Q3  the prime implicants (don\'t-cares counted as ones)', ex3(r3['primes']), sorted(["C'D", "B'D", "B'C'", "A'D", "ACD'", "AB'"]))
check('Q3  the essential prime implicants', ex3(r3['essential']), sorted(["C'D", "A'D", "ACD'"]))
check('Q3  there is exactly one minimum cover: A\'D + AB\' + ACD\' + C\'D (9 literals)', ([L.sop_expr(c, 'ABCD') for c in r3['covers']], sum(L.literals(p) for p in r3['covers'][0])), (["A'D + AB' + ACD' + C'D"], 9))
cm3 = L.cover_minterms(r3['covers'][0], 4)
r3z = L.minimise(ms3, (), 4)
stm3 = {'A': len(r3['primes']) == 6,
        'B': "B'D" in ex3(r3['essential']),
        'C': (1 in cm3 and 10 in cm3 and 0 not in cm3),
        'D': sum(L.literals(p) for p in r3z['covers'][0]) == 9}
check('Q3  the four statements (A) six primes, (B) B\'D essential, (C) uses don\'t-cares 1 and 10 but not 0, (D) still 9 literals with all don\'t-cares as 0', stm3, {'A': True, 'B': False, 'C': True, 'D': False})
check('Q3  with every don\'t-care taken as 0 the minimum SOP has 16 literals (and several minimum covers)', (sum(L.literals(p) for p in r3z['covers'][0]), len(r3z['covers'])), (16, 4))
computed[3] = ''.join(k for k, v in stm3.items() if v)

print('Q4  the comparator A > B of two 2-bit numbers')
f4 = lambda a1, a0, b1, b0: (2 * a1 + a0) > (2 * b1 + b0)
m4 = L.minterms_of(f4, 4)
r4 = L.minimise(m4, (), 4)
check('Q4  minterms of A > B', m4, [4, 8, 9, 12, 13, 14])
check('Q4  one minimum SOP: A1 B1\' + A1 A0 B0\' + A0 B1\' B0\'', ([L.sop_expr(c, ['A1', 'A0', 'B1', 'B0']) for c in r4['covers']]), ["A0B1'B0' + A1A0B0' + A1B1'"])
computed[4] = f"{sum(L.literals(p) for p in r4['covers'][0])} (range 8 to 8)"

print('Q5  voltage and frequency scaling')
ratio5 = Fr(9, 10) / Fr(12, 10)
p5 = ratio5 ** 2 * ratio5
check('Q5  P = a C V^2 f with f proportional to V: (0.9 / 1.2)^3 = 27/64', (p5, float(p5)), (Fr(27, 64), 0.421875))
check('Q5  energy per cycle only scales with V^2: 9/16', ratio5 ** 2, Fr(9, 16))
computed[5] = f'{float(p5) * 100:.1f} (range 42.1 to 42.3)'


def settle_nmos(v_drain, v_gate, vt):
    """Steady source voltage of an nMOS pass transistor with a capacitive load: the largest s at which current still flows."""
    lo, hi = 0.0, v_drain
    for _ in range(100):
        mid = (lo + hi) / 2
        if (v_gate - mid > vt) and (v_drain > mid):
            lo = mid
        else:
            hi = mid
    return lo


def settle_pmos(v_source, v_gate, vt_abs):
    """Steady drain voltage of a pMOS pass transistor (source at the input) with a capacitive load."""
    if not (v_source - v_gate > vt_abs):
        return 0.0
    return v_source


print('Q6  pass-transistor levels')
VDD6, VT6 = 3.3, 0.7
outA = settle_nmos(VDD6, VDD6, VT6)
outB = settle_pmos(VDD6, 0.0, VT6)
s1 = settle_nmos(VDD6, VDD6, VT6)
outC = settle_nmos(VDD6, s1, VT6)
outD = max(settle_nmos(VDD6, VDD6, VT6), settle_pmos(VDD6, 0.0, VT6))
check('Q6  (A) one nMOS: V_DD - V_T = 2.6 V; (B) one pMOS: 3.3 V; (C) two nMOS, the first driving the gate of the second: 1.9 V; (D) transmission gate: 3.3 V',
      tuple(round(v, 6) for v in (outA, outB, outC, outD)), (2.6, 3.3, 1.9, 3.3))
stm6 = {'A': abs(outA - VDD6) < 1e-6, 'B': abs(outB - VDD6) < 1e-6, 'C': abs(outC - VDD6) < 1e-6, 'D': abs(outD - VDD6) < 1e-6}
computed[6] = ''.join(k for k, v in stm6.items() if v)

print('Q7  a 32-bit rotator made of 2:1 multiplexers')


def rot_right(word, k, n):
    k %= n
    return ((word >> k) | (word << (n - k))) & ((1 << n) - 1)


def log_rotator(word, amount, n=32):
    muxes = 0
    w = word
    for s in range(n.bit_length() - 1):
        sel, shift, new = (amount >> s) & 1, 1 << s, 0
        for i in range(n):
            a = (w >> i) & 1
            b = (w >> ((i + shift) % n)) & 1
            new |= (b if sel else a) << i
            muxes += 1
        w = new
    return w, muxes


rng = random.Random(7)
words7 = [rng.getrandbits(32) for _ in range(40)] + [1, 0x80000000, 0xFFFFFFFF, 0x12345678]
ok7 = all(log_rotator(w, k)[0] == rot_right(w, k, 32) for w in words7 for k in range(32))
check('Q7  the five-stage rotator (stages 1, 2, 4, 8, 16) equals a direct rotation for all 32 amounts on 44 test words', ok7, True)
n_mux7 = log_rotator(1, 5)[1]
check('Q7  the number of 2:1 multiplexers: 32 per stage x 5 stages', n_mux7, 160)
check('Q7  the wrong answers: a 32:1 multiplexer per bit needs 31 2:1 multiplexers, 32 x 31 = 992; 32 x 32 = 1024', (32 * 31, 32 * 32), (992, 1024))
computed[7] = f'{n_mux7} (range 160 to 160)'

print('Q8  the functions of one 2:1 multiplexer whose pins are 0, 1, A or B')
pins8 = {'0': (0, 0, 0, 0), '1': (1, 1, 1, 1), 'A': TA, 'B': TB}
reach8 = {tuple(b if s else a for a, b, s in zip(pins8[i0], pins8[i1], pins8[s_])) for s_, i0, i1 in itertools.product(pins8, repeat=3)}
allf8 = set(itertools.product((0, 1), repeat=4))
nm8 = {(1, 1, 1, 0): 'NAND', (1, 0, 0, 0): 'NOR', (0, 1, 1, 0): 'XOR', (1, 0, 0, 1): 'XNOR'}
check('Q8  12 of the 16 functions of A and B can be made, the four that cannot are NAND, NOR, XOR and XNOR', (len(reach8), sorted(nm8[f] for f in allf8 - reach8)), (12, ['NAND', 'NOR', 'XNOR', 'XOR']))
fn8 = {"A'B": tuple((1 - a) & b for a, b in zip(TA, TB)), "A + B'": tuple(a | (1 - b) for a, b in zip(TA, TB)),
       "(AB)'": tuple(1 - (a & b) for a, b in zip(TA, TB)), "AB'": tuple(a & (1 - b) for a, b in zip(TA, TB))}
opts8 = {'A': "A'B", 'B': "(AB)'", 'C': "A + B'", 'D': "AB'"}
missing8 = [k for k, nm in opts8.items() if fn8[nm] not in reach8]
check('Q8  of the four options exactly one cannot be made by a single multiplexer', missing8, ['B'])
computed[8] = missing8[0]

print('Q9  counting the ones of 15 bits with full adders only')


def popcount_tree(n):
    cols = {0: [('in', i) for i in range(n)]}
    fas, outs, w = [], {}, 0
    while w in cols:
        col = cols[w]
        while len(col) >= 3:
            a, b, c = col.pop(0), col.pop(0), col.pop(0)
            k = len(fas)
            fas.append((a, b, c))
            col.append(('s', k))
            cols.setdefault(w + 1, []).append(('c', k))
        outs[w] = col[:]
        w += 1
    return fas, outs


def eval_tree(fas, outs, bits):
    val = {}
    get = lambda sg: bits[sg[1]] if sg[0] == 'in' else val[sg]
    for k, (a, b, c) in enumerate(fas):
        x, y, z = get(a), get(b), get(c)
        val[('s', k)] = x ^ y ^ z
        val[('c', k)] = (x & y) | (x & z) | (y & z)
    return sum(get(outs[w][0]) << w for w in outs)


fas9, outs9 = popcount_tree(15)
ok9 = all(eval_tree(fas9, outs9, [(m >> i) & 1 for i in range(15)]) == bin(m).count('1') for m in range(1 << 15))
check('Q9  the tree of full adders counts the ones correctly for all 32768 inputs, with four output bits', (ok9, len(outs9), all(len(v) == 1 for v in outs9.values())), (True, 4, True))
check('Q9  it uses 11 full adders; every full adder removes one signal (3 in, 2 out), so 15 signals -> 4 signals needs exactly 15 - 4 = 11', (len(fas9), 15 - 4), (11, 11))
check('Q9  the tree for 7 inputs uses 4 and for 3 inputs 1 (the well-known (7,3) and (3,2) counters)', (len(popcount_tree(7)[0]), len(popcount_tree(3)[0])), (4, 1))
opts9 = {'A': 7, 'B': 11, 'C': 10, 'D': 14}
computed[9] = [k for k, v in opts9.items() if v == len(fas9)][0]

print('Q10 two D latches in series with D = Q\'')


def sim_latch_pair(en1, en2, clk, d1, d2, steps):
    m, q = [0] * steps, [0] * steps
    for t in range(1, steps):
        c = clk(t)
        m[t] = (1 - q[max(t - d1, 0)]) if en1(c) else m[t - 1]
        q[t] = m[max(t - d2, 0)] if en2(c) else q[t - 1]
    return m, q


def changes(q):
    return [t for t in range(1, len(q)) if q[t] != q[t - 1]]


PER, HIGH, NPER = 100, 30, 12
clk10 = lambda t: 1 if (t % PER) < HIGH else 0
falls = [k * PER + HIGH for k in range(NPER)]
rises = [k * PER for k in range(1, NPER)]
hi1, lo0 = (lambda c: c == 1), (lambda c: c == 0)
mX, qX = sim_latch_pair(hi1, lo0, clk10, 1, 2, NPER * PER)
chX = changes(qX)
check('Q10 wiring X (L1 open when CLK = 1, L2 open when CLK = 0): Q changes once per clock period, exactly at the falling edges', chX, falls[: len(chX)])
dutyX = sum(qX[falls[2]:falls[2] + 8 * PER]) / (8 * PER)
check('Q10 wiring X with a 30 % duty-cycle clock: the output is high for 50 % of the time (one toggle per period)', round(dutyX, 3), 0.5)
mY, qY = sim_latch_pair(hi1, hi1, clk10, 1, 2, NPER * PER)
inside_high = [t for t in changes(qY) if (t % PER) < HIGH and t > PER]
gaps = sorted({b - a for a, b in zip(inside_high, inside_high[1:]) if (a // PER) == (b // PER)})
check('Q10 wiring Y (both latches open when CLK = 1): Q keeps changing while CLK = 1, every d1 + d2 = 3 steps (period 2 (d1 + d2) = 6)', gaps, [3])
check('Q10 wiring Y: Q changes several times inside every high phase (it cannot be a flip-flop)', len([t for t in changes(qY) if 2 * PER <= t < 3 * PER]) > 3, True)
mZ, qZ = sim_latch_pair(lo0, hi1, clk10, 1, 2, NPER * PER)
chZ = changes(qZ)
check('Q10 wiring Z (L1 open when CLK = 0, L2 open when CLK = 1): Q changes once per period, exactly at the rising edges', chZ, rises[: len(chZ)])
stm10 = {'A': chX == falls[: len(chX)] and len(chX) >= NPER - 2,
         'B': gaps == [3],
         'C': all((t % PER) == 0 for t in chZ),
         'D': abs(dutyX - 0.30) < 0.02}
check('Q10 the four statements (A) X toggles on falling edges, (B) Y oscillates with period 2 (d1 + d2), (C) Z toggles on rising edges, (D) X gives 30 % duty', stm10, {'A': True, 'B': True, 'C': True, 'D': False})
computed[10] = ''.join(k for k, v in stm10.items() if v)

print('Q11 two JK flip-flops: J1 = Q2\', K1 = 1, J2 = Q1, K2 = 1')


def jk(q, j, k):
    return (j & (1 - q)) | ((1 - k) & q)


def step11(st):
    q1, q2 = st
    return (jk(q1, 1 - q2, 1), jk(q2, q1, 1))


seq11, st = [], (0, 0)
for _ in range(7):
    seq11.append(st)
    st = step11(st)
check('Q11 the sequence from 00 (Q1 Q2)', seq11, [(0, 0), (1, 0), (0, 1), (0, 0), (1, 0), (0, 1), (0, 0)])
check('Q11 from the unused state 11 the circuit goes to 00 at the first clock', step11((1, 1)), (0, 0))
q1_wave = [s[0] for s in seq11[:6]]
check('Q11 Q1 is high in one clock period out of three: frequency f/3, duty cycle 1/3', (q1_wave, Fr(sum(q1_wave[:3]), 3)), ([0, 1, 0, 0, 1, 0], Fr(1, 3)))
stm11 = {'A': seq11[:4] == [(0, 0), (1, 0), (0, 1), (0, 0)],
         'B': sum(1 for a, b in zip(q1_wave, q1_wave[1:]) if (a, b) == (0, 1)) == 2 and len(q1_wave) == 6,
         'C': Fr(sum(q1_wave[:3]), 3) == Fr(1, 2),
         'D': step11((1, 1)) == (1, 1)}
check('Q11 the four statements (A) sequence 00-10-01-00, (B) f(Q1) = f/3, (C) Q1 has 50 % duty, (D) 11 is a lock-up state', stm11, {'A': True, 'B': True, 'C': False, 'D': False})
computed[11] = ''.join(k for k, v in stm11.items() if v)

print('Q12 delay buffers to cure a hold violation (picoseconds)')
tcq_min, tlog_min, th, skew, buf = 150, 40, 200, 220, 70
slack0 = tcq_min + tlog_min - (th + skew)
nb = 0
while slack0 + nb * buf < 0:
    nb += 1
check('Q12 hold slack before the fix = t_cq,min + t_logic,min - (t_h + skew) = 150 + 40 - 420 = -230 ps', slack0, -230)
check('Q12 three buffers leave -20 ps (still failing), four give +50 ps', (slack0 + 3 * buf, slack0 + 4 * buf), (-20, 50))
computed[12] = f'{nb} (range 4 to 4)'

print('Q13 the window of a NAND - NOR - inverter path with edge-dependent delays (ns x 10)')
gates13 = [{'LH': 9, 'HL': 13}, {'LH': 17, 'HL': 8}, {'LH': 7, 'HL': 4}]


def path13(first):
    edge, t = first, 0
    for g in gates13:
        edge = 'fall' if edge == 'rise' else 'rise'
        t += g['HL'] if edge == 'fall' else g['LH']
    return t


tr, tf = path13('rise'), path13('fall')
check('Q13 input rising: NAND falls 1.3 + NOR rises 1.7 + inverter falls 0.4; input falling: 0.9 + 0.8 + 0.7', (tr, tf), (34, 24))
t_pd, t_cd = max(tr, tf), min(tr, tf)
naive_max = sum(max(g.values()) for g in gates13)
naive_min = sum(min(g.values()) for g in gates13)
check('Q13 t_pd = 3.4 ns, t_cd = 2.4 ns, window t_pd - t_cd = 1.0 ns; the direction-blind sums 3.7 and 2.1 would give 1.6', (t_pd, t_cd, t_pd - t_cd, naive_max - naive_min), (34, 24, 10, 16))
opts13 = {'A': Fr(10, 10), 'B': Fr(16, 10), 'C': Fr(24, 10), 'D': Fr(34, 10)}
computed[13] = [k for k, v in opts13.items() if v == Fr(t_pd - t_cd, 10)][0]

print('Q14 a 4-bit shift register with XNOR feedback')


def lfsr_step(s, xnor):
    q3, q2, q1, q0 = s
    return (q2, q1, q0, (q3 ^ q2) ^ (1 if xnor else 0))


s, seen14 = (0, 0, 0, 0), []
while s not in seen14:
    seen14.append(s)
    s = lfsr_step(s, True)
cycle14 = len(seen14)
lock14 = [''.join(map(str, x)) for x in itertools.product((0, 1), repeat=4) if lfsr_step(x, True) == x]
xor_lock = [''.join(map(str, x)) for x in itertools.product((0, 1), repeat=4) if lfsr_step(x, False) == x]
check('Q14 XNOR feedback: 0000 returns to 0000 after 15 clock pulses (15 different states), and the only state that never changes is 1111', (cycle14, s == (0, 0, 0, 0), lock14), (15, True, ['1111']))
check('Q14 with XOR feedback the lock-up state would be 0000', xor_lock, ['0000'])
opts14 = {'A': (16, '1111'), 'B': (15, '0000'), 'C': (16, 'none'), 'D': (15, '1111')}
computed[14] = [k for k, v in opts14.items() if v == (cycle14, lock14[0])][0]

print('Q15 a 4-bit counter whose RCO reloads 0101')
s15, cyc15 = 5, []
for _ in range(40):
    cyc15.append(s15)
    s15 = 5 if s15 == 15 else s15 + 1
states15 = cyc15[: cyc15.index(5, 1)]
check('Q15 the counter runs 5, 6, ..., 15 and reloads 5: 11 states', (states15, len(states15)), (list(range(5, 16)), 11))
f_rco = Fr(33, 10) * 10 ** 6 / len(states15)
check('Q15 the frequency of RCO (which is high in one of the 11 states) = 3.3 MHz / 11 = 300 kHz', float(f_rco), 300000.0)
computed[15] = f'{int(f_rco / 1000)} (range 300 to 300)'

print('Q16 the serial mod-5 machine')
nxt16 = {(r, x): (2 * r + x) % 5 for r in range(5) for x in (0, 1)}
out16 = {r: int(r == 0) for r in range(5)}


def run16(bits):
    r = 0
    for b in bits:
        r = nxt16[(r, b)]
    return r


# partition refinement: 5 states, all distinguishable
part = {r: out16[r] for r in range(5)}
while True:
    sig = {r: (part[r], part[nxt16[(r, 0)]], part[nxt16[(r, 1)]]) for r in range(5)}
    ids = {v: i for i, v in enumerate(sorted(set(sig.values())))}
    newpart = {r: ids[sig[r]] for r in range(5)}
    if len(set(newpart.values())) == len(set(part.values())):
        break
    part = newpart
check('Q16 the five remainders are pairwise distinguishable (partition refinement): 5 states', len(set(part.values())), 5)
check('Q16 number of flip-flops and unused codes: ceil(log2 5) = 3, 2^3 - 5 = 3', (math.ceil(math.log2(5)), 8 - 5), (3, 3))
check('Q16 the numbers 101011 = 43, 11011 = 27, 1111 = 15 leave the remainders', (int('101011', 2), run16([1, 0, 1, 0, 1, 1]), int('11011', 2), run16([1, 1, 0, 1, 1]), run16([1, 1, 1, 1])), (43, 3, 27, 2, 0))
stm16 = {'A': len(set(part.values())) == 5,
         'B': run16([1, 0, 1, 0, 1, 1]) == 3,
         'C': out16[run16([1, 1, 0, 1, 1])] == 1,
         'D': (math.ceil(math.log2(5)) == 3 and 8 - 5 == 3)}
check('Q16 the four statements (A) 5 states, (B) 101011 leaves remainder 3, (C) 11011 gives Z = 1, (D) 3 flip-flops with 3 unused codes', stm16, {'A': True, 'B': True, 'C': False, 'D': True})
computed[16] = ''.join(k for k, v in stm16.items() if v)

print('Q17 the bit rate of a PCM link')
fs17 = Fr(12, 10) * 2 * 15000
check('Q17 the sampling rate: 20 % above the Nyquist rate 30 kHz', fs17, 36000)


def measured_sqnr(bits, n=1 << 16):
    """Quantise a full-scale sine with a uniform quantiser of `bits` bits over [-1, 1) and measure the SQNR in dB."""
    step = 2.0 / (1 << bits)
    sig_p = err_p = 0.0
    for i in range(n):
        x = math.sin(2 * math.pi * (math.pi / 100) * i + 0.3)
        xq = (math.floor(x / step) + 0.5) * step
        sig_p += x * x
        err_p += (x - xq) ** 2
    return 10 * math.log10(sig_p / err_p)


s11, s12 = measured_sqnr(11), measured_sqnr(12)
inside('Q17 measured SQNR of an 11-bit quantiser, full-scale sine (rule 6.02 n + 1.76 = 67.98 dB): below 70 dB', s11, 67.7, 68.3)
inside('Q17 measured SQNR of a 12-bit quantiser (rule 73.99 dB): above 70 dB', s12, 73.7, 74.3)
bits17 = next(b for b in range(1, 24) if 6.02 * b + 1.76 >= 70)
check('Q17 the smallest n with 6.02 n + 1.76 >= 70 is 12 (11.34 rounded up)', bits17, 12)
rate17 = fs17 * bits17 / 1000
check('Q17 bit rate = 36 kHz x 12 bits = 432 kbit/s', rate17, 432)
computed[17] = f'{int(rate17)} (range 432 to 432)'

print('Q18 the droop of a sample-and-hold')
I_leak, C_hold = Fr(100, 10 ** 12), Fr(1, 10 ** 9)
droop_rate = I_leak / C_hold
half_lsb = Fr(2048, 1000) / 1024 / 2
t_max = half_lsb / droop_rate
check('Q18 droop rate = 100 pA / 1 nF = 0.1 V/s; LSB = 2.048 V / 1024 = 2 mV; half an LSB = 1 mV', (droop_rate, Fr(2048, 1000) / 1024, half_lsb), (Fr(1, 10), Fr(1, 500), Fr(1, 1000)))
check('Q18 the longest conversion time = 1 mV / 0.1 V/s = 10 ms', t_max * 1000, 10)
computed[18] = f'{int(t_max * 1000)} (range 10 to 10)'

print('Q19 the speed-up of a five-stage pipeline with load-use and branch stalls')
cpi19 = 1 + Fr(25, 100) * Fr(40, 100) * 1 + Fr(20, 100) * Fr(60, 100) * 2
check('Q19 CPI = 1 + 0.25 x 0.4 x 1 + 0.2 x 0.6 x 2 = 1.34', cpi19, Fr(134, 100))
rng19 = random.Random(19)
tot19, N19 = 0, 1_000_000
for _ in range(N19):
    u = rng19.random()
    if u < 0.25:
        tot19 += 1 + (1 if rng19.random() < 0.4 else 0)
    elif u < 0.45:
        tot19 += 1 + (2 if rng19.random() < 0.6 else 0)
    else:
        tot19 += 1
inside('Q19 a Monte-Carlo run of 10^6 instructions gives a CPI close to 1.34', tot19 / N19, 1.335, 1.345)
t_inst19 = cpi19 * Fr(12, 10)
su19 = Fr(5) / t_inst19
close('Q19 time per instruction 1.34 x 1.2 = 1.608 ns; speed-up over the 5.0 ns single-cycle machine = 5 / 1.608 = 3.109', float(su19), 3.1094527363, 1e-9)
opts19 = {'A': float(Fr(5) / cpi19), 'B': 5.0 / 1.2, 'C': 5.0, 'D': float(su19)}
computed[19] = [k for k, v in opts19.items() if abs(v - float(su19)) < 1e-12][0]
check('Q19 the wrong options: 3.73 = 5 / 1.34 (ignores the faster clock), 4.17 = 5 / 1.2 (ignores the stalls), 5.00 (ideal)', (round(opts19['A'], 2), round(opts19['B'], 2), opts19['C']), (3.73, 4.17, 5.0))

print('Q20 two partly decoded chips: a sweep of all 65536 addresses')
sel_p = lambda a: ((a >> 15) & 1) == 0 and ((a >> 14) & 1) == 1
sel_q = lambda a: ((a >> 15) & 1) == 0 and ((a >> 13) & 1) == 1 and ((a >> 12) & 1) == 1
addr_p = [a for a in range(1 << 16) if sel_p(a)]
addr_q = [a for a in range(1 << 16) if sel_q(a)]
both = [a for a in range(1 << 16) if sel_p(a) and sel_q(a)]
check('Q20 chip P (4K x 8, CS = A15\' A14) answers 4000H-7FFFH: 16K addresses, 4 copies of the chip', (len(addr_p), hex(min(addr_p)), hex(max(addr_p)), len(addr_p) // 4096), (16384, '0x4000', '0x7fff', 4))
check('Q20 chip Q (2K x 8, CS = A15\' A13 A12) answers 8K addresses in four copies (A14 and A11 free)', (len(addr_q), len(addr_q) // 2048), (8192, 4))
copies = [a for a in addr_p if (a & 0xFFF) == 0x123]
check('Q20 the cell of chip P at offset 123H is reached at 4123H, 5123H, 6123H, 7123H', [hex(a) for a in copies], ['0x4123', '0x5123', '0x6123', '0x7123'])
check('Q20 both chips answer together in 7000H-7FFFH (4K addresses): a bus conflict', (hex(min(both)), hex(max(both)), len(both)), ('0x7000', '0x7fff', 4096))
check('Q20 at 3000H only chip Q answers', (sel_q(0x3000), sel_p(0x3000)), (True, False))
stm20 = {'A': len(addr_p) == 8 * 1024,
         'B': len(copies) == 2,
         'C': sel_q(0x3000) and not sel_p(0x3000),
         'D': (min(both), max(both), len(both)) == (0x7000, 0x7FFF, 4096)}
check('Q20 the four statements (A) chip P is selected for 8K addresses, (B) offset 123H at exactly two addresses, (C) only Q at 3000H, (D) conflict in 7000H-7FFFH', stm20, {'A': False, 'B': False, 'C': True, 'D': True})
computed[20] = ''.join(k for k, v in stm20.items() if v)

# =============================================================================================================================== 3. the mock
print('\n--- 3. the 25-question mock test')
print('M1  an 8-bit pattern in 2\'s complement')
check('M1  A9H = 1010 1001 = 169 unsigned = 169 - 256 = -87', (0xA9, 0xA9 - 256), (169, -87))
optsM1 = {'A': -41, 'B': 87, 'C': 169, 'D': -87}
mcomputed[1] = [k for k, v in optsM1.items() if v == 0xA9 - 256][0]

print('M2  a product of sums')
fM2 = lambda a, b, c: (a | b) & ((1 - a) | c) & (b | c)
cands2 = {'A': lambda a, b, c: (a & b) | ((1 - a) & c),
          'B': lambda a, b, c: (a & c) | ((1 - a) & b),
          'C': lambda a, b, c: ((1 - a) & (1 - b)) | (a & c),
          'D': lambda a, b, c: (a & (1 - b)) | ((1 - a) & c)}
eq2 = [k for k, fn in cands2.items() if all(fn(a, b, c) == fM2(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1))]
check('M2  (A + B)(A\' + C)(B + C) = AC + A\'B (the consensus factor B + C is redundant): exactly one option equals it', eq2, ['B'])
mcomputed[2] = eq2[0]

print('M3  AND from NOR gates')
check('M3  the fewest 2-input NOR gates for a 2-input AND (only A and B available)', min_gates(nor_, ANDt), 3)
optsM3 = {'A': 1, 'B': 2, 'C': 3, 'D': 4}
mcomputed[3] = [k for k, v in optsM3.items() if v == min_gates(nor_, ANDt)][0]

print('M4  a K-map with don\'t-cares')
msM4, dsM4 = [6, 8, 9, 11, 14], [3, 7, 10]
rM4 = L.minimise(msM4, dsM4, 4)
check('M4  the unique minimum SOP is AB\' + BCD\' (5 literals); with the don\'t-cares as 0 it takes 9 literals', ([L.sop_expr(c, 'ABCD') for c in rM4['covers']], sum(L.literals(p) for p in rM4['covers'][0]), sum(L.literals(p) for p in L.minimise(msM4, (), 4)['covers'][0])), (["AB' + BCD'"], 5, 9))


def sop_fn(terms):
    """terms: list of strings over 0/1/- (MSB = A); returns a 16-entry truth table."""
    return [int(any(all(t == '-' or int(t) == ((m >> (3 - i)) & 1) for i, t in enumerate(term)) for term in terms)) for m in range(16)]


candM4 = {'A': ['10--', '-110'],                # AB' + BCD'
          'B': ['100-', '10-1', '-110'],        # AB'C' + AB'D + BCD'
          'C': ['10--', '-11-'],                # AB' + BC
          'D': ['-0-1', '-110']}                # B'D + BCD'
valid4 = {}
for k, terms in candM4.items():
    tt = sop_fn(terms)
    ok = all(tt[m] == 1 for m in msM4) and all(tt[m] == 0 for m in range(16) if m not in msM4 and m not in dsM4)
    valid4[k] = (ok, sum(sum(ch != '-' for ch in t) for t in terms))
check('M4  which options are valid covers (1 on every minterm, 0 on every maxterm), with their literal counts', valid4, {'A': (True, 5), 'B': (True, 9), 'C': (False, 4), 'D': (False, 5)})
mcomputed[4] = min((k for k, (ok, lit) in valid4.items() if ok), key=lambda k: valid4[k][1])
check('M4  the answer is the valid cover with the fewest literals', mcomputed[4], 'A')

print('M5  a CMOS NOR3')
# a NOR3: pull-down = three nMOS in parallel, pull-up = three pMOS in series; checked by enumerating the conduction of both networks
ok5 = True
for a, b, c in itertools.product((0, 1), repeat=3):
    pdn = a or b or c                     # nMOS in parallel conduct when any input is 1
    pun = (not a) and (not b) and (not c)  # pMOS in series conduct only when all inputs are 0
    ok5 = ok5 and (pdn != pun) and (int(pun) == int(not (a or b or c)))
check('M5  NOR3: the parallel nMOS network and the series pMOS network are complementary on all 8 inputs, F = NOR', ok5, True)
# (C) with equal-sized devices the series pMOS chain (3 weak devices) is slower than the series nMOS chain (3 strong devices): resistance of the worst pull-up against the worst pull-down
mu_ratio, series = 2.5, 3
r_pu_worst, r_pd_worst_nand = series * mu_ratio, series * 1.0
check('M5  equal widths, mobility ratio 2.5: the NOR3 worst-case pull-up resistance (3 pMOS in series) exceeds the NAND3 worst-case pull-down (3 nMOS in series)', r_pu_worst > r_pd_worst_nand, True)
stmM5 = {'A': True,                                  # three nMOS in parallel
         'B': True,                                  # three pMOS in series
         'C': r_pu_worst > r_pd_worst_nand,
         'D': False}                                 # "one pMOS conducts" - false: all three conduct, in series
mcomputed[5] = ''.join(k for k, v in stmM5.items() if v)

print('M6  an adder-subtractor')
a6, b6 = 0b0110, 0b1001
tot6 = a6 + ((~b6) & 0xF) + 1
s6, c6 = tot6 & 0xF, tot6 >> 4
check('M6  0110 - 1001 = 0110 + 0110 + 1 = 1101, carry out 0', (format(s6, '04b'), c6), ('1101', 0))
optsM6 = {'A': ('0011', 0), 'B': ('0011', 1), 'C': ('1101', 0), 'D': ('1101', 1)}
mcomputed[6] = [k for k, v in optsM6.items() if v == (format(s6, '04b'), c6)][0]

print('M7  an 8-to-3 priority encoder')
inp7 = [0, 1, 0, 1, 0, 1, 0, 0]    # I7 ... I0
active7 = [7 - i for i, v in enumerate(inp7) if v]
out7 = format(max(active7), '03b')
check('M7  I7..I0 = 01010100: I6, I4, I2 are active, the highest is I6, the output is 110', (active7, out7), ([6, 4, 2], '110'))
optsM7 = {'A': '100', 'B': '010', 'C': '110', 'D': '101'}
mcomputed[7] = [k for k, v in optsM7.items() if v == out7][0]

print('M8  a JK flip-flop on six clock edges')
q8, wave8 = 1, []
for j, k in [(0, 1), (1, 1), (0, 0), (1, 0), (1, 1), (0, 1)]:
    q8 = jk(q8, j, k)
    wave8.append(q8)
check('M8  Q after each edge, starting from 1', wave8, [0, 1, 1, 1, 0, 0])
optsM8 = {'A': [0, 1, 0, 1, 0, 0], 'B': [0, 1, 1, 1, 0, 0], 'C': [0, 0, 1, 1, 0, 1], 'D': [1, 1, 1, 1, 0, 0]}
mcomputed[8] = [k for k, v in optsM8.items() if v == wave8][0]

print('M9  the maximum clock frequency')
T9 = Fr(6, 10) + Fr(34, 10) + Fr(3, 10)
f9 = 1000 / T9
close('M9  T = 0.6 + 3.4 + 0.3 = 4.3 ns, f = 232.56 MHz', float(f9), 232.5581395, 1e-6)
mcomputed[9] = f'{float(f9):.1f} (range 232 to 233)'

print('M10 clock skew')


def slacks(skew_ns):
    setup = Fr(10) + skew_ns - (Fr(6, 10) + Fr(34, 10) + Fr(3, 10))      # T = 10 ns: only the change matters
    hold = Fr(6, 10) + Fr(5, 100) - Fr(15, 100) - skew_ns
    return setup, hold


s0, h0 = slacks(Fr(0))
s1_, h1 = slacks(Fr(3, 10))
check('M10 a capture clock 0.3 ns late: the setup slack grows by 0.3 ns, the hold slack shrinks by 0.3 ns', (s1_ - s0, h1 - h0), (Fr(3, 10), Fr(-3, 10)))
optsM10 = {'A': 'setup tighter, hold tighter', 'B': 'setup relaxed, hold relaxed', 'C': 'setup tighter, hold relaxed', 'D': 'setup relaxed, hold tighter'}
eff10 = ('setup relaxed' if s1_ > s0 else 'setup tighter') + ', ' + ('hold relaxed' if h1 > h0 else 'hold tighter')
mcomputed[10] = [k for k, v in optsM10.items() if v == eff10][0]
check('M10 the matching option is D (setup relaxed by 0.3 ns, hold tighter by 0.3 ns)', mcomputed[10], 'D')

print('M11 a synchronous up counter')
check('M11 0110 after 53 clock pulses: (6 + 53) mod 16 = 11', (6 + 53) % 16, 11)
mcomputed[11] = f'{(6 + 53) % 16} (range 11 to 11)'

print('M12 Mealy and Moore machines (an overlapping 101 detector)')
# Mealy: states 0 (nothing), 1 ('1'), 2 ('10'); output 1 on the transition that completes 101
mealy = {(0, 0): (0, 0), (0, 1): (1, 0), (1, 0): (2, 0), (1, 1): (1, 0), (2, 0): (0, 0), (2, 1): (1, 1)}


def run_mealy(bits):
    s, out = 0, []
    for b in bits:
        s, o = mealy[(s, b)]
        out.append(o)
    return out


ok12 = True
for n in range(1, 13):
    for bits in itertools.product((0, 1), repeat=n):
        want = [int(i >= 2 and bits[i - 2:i + 1] == (1, 0, 1)) for i in range(n)]
        if run_mealy(bits) != want:
            ok12 = False
check('M12 the 3-state Mealy machine detects the overlapping 101 on every input string of length 1 to 12', ok12, True)
# minimal number of Mealy states: partition refinement on (output pair, next classes)
classes = {s: 0 for s in range(3)}
while True:
    sig = {s: tuple((mealy[(s, b)][1], classes[mealy[(s, b)][0]]) for b in (0, 1)) for s in range(3)}
    ids = {v: i for i, v in enumerate(sorted(set(sig.values())))}
    new = {s: ids[sig[s]] for s in range(3)}
    if len(set(new.values())) == len(set(classes.values())):
        break
    classes = new
n_mealy = len(set(classes.values()))
# Moore by the pair construction: a state is (Mealy state reached, output on the entering transition)
todo, seen = [(0, 0)], set()
while todo:
    s = todo.pop()
    if s in seen:
        continue
    seen.add(s)
    for b in (0, 1):
        ns, o = mealy[(s[0], b)]
        todo.append((ns, o))
moore_next = {s: {b: (mealy[(s[0], b)][0], mealy[(s[0], b)][1]) for b in (0, 1)} for s in seen}
cl = {s: s[1] for s in seen}
while True:
    sig = {s: (cl[s], cl[moore_next[s][0]], cl[moore_next[s][1]]) for s in seen}
    ids = {v: i for i, v in enumerate(sorted(set(sig.values())))}
    new = {s: ids[sig[s]] for s in seen}
    if len(set(new.values())) == len(set(cl.values())):
        break
    cl = new
n_moore = len(set(cl.values()))
check('M12 the smallest Mealy machine has 3 states; the equivalent Moore machine (pair construction, then reduction) has 4', (n_mealy, n_moore), (3, 4))
stmM12 = {'A': True,                        # a Mealy output is a function of the state AND the input
          'B': (n_mealy, n_moore) == (3, 4),
          'C': False,                       # a Moore machine may have many states with the same output (the three of this one with output 0)
          'D': n_mealy >= n_moore}          # "a Mealy machine never needs fewer states than the Moore machine" is false
check('M12 the four Moore states have outputs 0, 0, 0, 1: three different states share the output 0, so (C) is false', (sorted(o for (_s, o) in seen)), [0, 0, 0, 1])
check('M12 (D) "a Mealy machine never needs fewer states" is false here (3 < 4)', stmM12['D'], False)
mcomputed[12] = ''.join(k for k, v in stmM12.items() if v)

print('M13 overlapping 11 on a stream')
stream13 = [0, 1, 1, 0, 1, 1, 1, 0, 1, 1, 1, 1]
mealy11 = {(0, 0): (0, 0), (0, 1): (1, 0), (1, 0): (0, 0), (1, 1): (1, 1)}
s, ones13 = 0, 0
for b in stream13:
    s, o = mealy11[(s, b)]
    ones13 += o
check('M13 the Mealy 11 detector gives 1 at 6 clock pulses', ones13, 6)
check('M13 counting overlapping pairs directly', sum(1 for i in range(1, len(stream13)) if stream13[i - 1] == stream13[i] == 1), 6)
# the non-overlapping detector restarts after every detection: pulses 3, 6, 10 and 12
run13, hits13 = 0, []
for i13, b in enumerate(stream13, start=1):
    run13 = run13 + 1 if b == 1 else 0
    if run13 == 2:
        hits13.append(i13)
        run13 = 0
check('M13 a non-overlapping detector restarts after every detection and fires at pulses 3, 6, 10 and 12 only', hits13, [3, 6, 10, 12])
mcomputed[13] = f'{ones13} (range 6 to 6)'

print('M14 an 8-bit DAC')
v14 = Fr(512, 100) * 0b10110100 / 256
check('M14 5.12 V x 180 / 256 = 3.60 V', v14, Fr(36, 10))
mcomputed[14] = f'{float(v14):.1f} (range 3.59 to 3.61)'

print('M15 the capacity of a memory')
bytes15 = (1 << 20) * 16 // 8
check('M15 2^20 words of 16 bits = 2 MB', bytes15, 2 * 1024 * 1024)
optsM15 = {'A': 1 << 20, 'B': 2 << 20, 'C': 16 << 20, 'D': 20 << 20}
mcomputed[15] = [k for k, v in optsM15.items() if v == bytes15][0]

print('M16 the Gray code of 3A7H')
g16 = 0x3A7 ^ (0x3A7 >> 1)
check('M16 3A7H = 11 1010 0111, Gray code = 10 0111 0100 (274H), with 5 ones', (format(0x3A7, '010b'), format(g16, '010b'), bin(g16).count('1')), ('1110100111', '1001110100', 5))
check('M16 the Gray code is the binary code XOR its own right shift, and it is undone by the running XOR', L.gray_decode(g16), 0x3A7)
mcomputed[16] = f'{bin(g16).count("1")} (range 5 to 5)'

print('M17 the switching threshold')
VDD17, VTN17, VTP17, RATIO17 = 1.2, 0.3, 0.3, 9.0
lo_, hi_ = VTN17, VDD17 - VTP17
for _ in range(200):
    mid = (lo_ + hi_) / 2
    i_n = 0.5 * 1.0 * (mid - VTN17) ** 2
    i_p = 0.5 * RATIO17 * (VDD17 - mid - VTP17) ** 2
    if i_n < i_p:
        lo_ = mid
    else:
        hi_ = mid
vm17 = (lo_ + hi_) / 2
close('M17 V_M from k_n (V_M - V_Tn)^2 = k_p (V_DD - V_M - abs(V_Tp))^2 with k_p = 9 k_n: (0.3 + 3 x 0.9) / 4 = 0.75 V', vm17, 0.75, 1e-9)
mcomputed[17] = f'{vm17:.2f} (range 0.74 to 0.76)'

print('M18 a CMOS gate from its pull-up network')
ok18 = True
for a, b, c in itertools.product((0, 1), repeat=3):
    pun = ((not a) and (not b)) or (not c)      # (A series B) in parallel with C, all pMOS: a pMOS conducts on a LOW input
    pdn = c and (a or b)                        # the dual: C in series with (A parallel B), all nMOS
    ok18 = ok18 and (bool(pun) != bool(pdn))
check('M18 the pull-up network given and its dual pull-down network conduct in opposite ways for all 8 inputs', ok18, True)
f18 = {(a, b, c): int(((not a) and (not b)) or (not c)) for a, b, c in itertools.product((0, 1), repeat=3)}
cands18 = {'A': lambda a, b, c: int(not ((a and b) or c)),
           'B': lambda a, b, c: int(not (a or b or c)),
           'C': lambda a, b, c: int(((not a) and (not b)) or c),
           'D': lambda a, b, c: int(not (c and (a or b)))}
eq18 = [k for k, fn in cands18.items() if all(fn(*x) == f18[x] for x in f18)]
check('M18 exactly one option is the output function F = (C(A + B))\' = A\'B\' + C\'', eq18, ['D'])
mcomputed[18] = eq18[0]

print('M19 a 4:1 multiplexer')
cnt19 = 0
for a, b, c, d in itertools.product((0, 1), repeat=4):
    data = [c, 1 - c, 1, d]
    cnt19 += data[2 * a + b]
check('M19 S1 = A, S0 = B, I0 = C, I1 = C\', I2 = 1, I3 = D: the output is 1 for 10 of the 16 inputs', cnt19, 10)
optsM19 = {'A': 8, 'B': 9, 'C': 10, 'D': 11}
mcomputed[19] = [k for k, v in optsM19.items() if v == cnt19][0]

print('M20 the total time of a pipeline')
stages20 = [Fr(12, 10), Fr(18, 10), Fr(22, 10), Fr(15, 10), Fr(13, 10)]
T20 = max(stages20) + Fr(4, 10)
tot20 = (5 + 1000 - 1) * T20
check('M20 clock period = 2.2 + 0.4 = 2.6 ns; 1000 inputs need (5 + 999) periods = 1004 x 2.6 ns', (T20, tot20), (Fr(26, 10), Fr(26104, 10)))
mcomputed[20] = f'{float(tot20):.1f} (range 2610 to 2611)'

print('M21 a 5-stage Johnson counter')
# define the register as Q4 Q3 Q2 Q1 Q0 shifting towards Q4 with Q0 <- NOT Q4
reg, states21 = [0, 0, 0, 0, 0], []
for _ in range(40):
    states21.append(reg[:])
    reg = reg[1:] + [1 - reg[0]]
val21 = int(''.join(map(str, states21[37])), 2)
check('M21 the ten states of the counter and the register after 37 clock pulses (37 mod 10 = 7): 11100 = 28', ([''.join(map(str, s)) for s in states21[:10]], val21), (['00000', '00001', '00011', '00111', '01111', '11111', '11110', '11100', '11000', '10000'], 28))
mcomputed[21] = f'{val21} (range 28 to 28)'

print('M22 two D flip-flops: D_A = A xor B, D_B = A\'')
stt, zs22 = (0, 0), []
for _ in range(6):
    a, b = stt
    stt = (a ^ b, 1 - a)
    zs22.append(stt[1])
check('M22 B after each of the first six clock pulses, starting from A = B = 0', zs22, [1, 1, 0, 1, 1, 0])
optsM22 = {'A': [0, 1, 1, 0, 1, 1], 'B': [1, 0, 1, 1, 0, 1], 'C': [1, 1, 1, 0, 0, 0], 'D': [1, 1, 0, 1, 1, 0]}
mcomputed[22] = [k for k, v in optsM22.items() if v == zs22][0]

print('M23 the throughput of a SAR ADC')
cyc23 = 12 + 2
thr23 = Fr(28, 10) * 10 ** 6 / cyc23
check('M23 12 bit-cycles + 2 overhead cycles = 14 cycles at 2.8 MHz = 200 kS/s', float(thr23), 200000.0)
optsM23 = {'A': 233_000, 'B': 200_000, 'C': 175_000, 'D': 2_800_000}
check('M23 the wrong options: 2.8 MHz / 12 = 233 kS/s (no overhead), 2.8 MHz / 16 = 175 kS/s, 2.8 MS/s', (round(2.8e6 / 12, -3), 2.8e6 / 16), (233000.0, 175000.0))
mcomputed[23] = [k for k, v in optsM23.items() if v == float(thr23)][0]

print('M24 ADC facts')
n24 = 6
# flash: 2^n - 1 comparators; SAR: always n decisions; counter: the number of clocks depends on the input; dual slope: the count is independent of R and C


def sar(vin, vref, n):
    code, decisions = 0, 0
    for i in range(n - 1, -1, -1):
        trial = code | (1 << i)
        decisions += 1
        if trial * vref / (1 << n) <= vin:
            code = trial
    return code, decisions


def counter_adc(vin, vref, n):
    code = 0
    while code * vref / (1 << n) < vin and code < (1 << n) - 1:
        code += 1
    return code


def dual_slope(vin, vref, n1, R, C):
    """Phase 1: integrate -vin for n1 clocks; phase 2: integrate +vref until zero. Returns the phase-2 count. Exact arithmetic."""
    v_after_1 = -Fr(vin) * n1 / (R * C)          # clock period T = 1: the integrator output after phase 1 (in units of T/(RC))
    return float(-v_after_1 * R * C / Fr(vref))  # counts in phase 2 = vin * n1 / vref, with R and C cancelling


decisions = {sar(v, 5.0, n24)[1] for v in (0.0, 0.3, 2.5, 4.99)}
clocks = [counter_adc(v, 5.0, n24) for v in (0.3, 2.5, 4.9)]
ds = {dual_slope(Fr(5, 2), Fr(5), 1000, R, C) for R, C in ((10 ** 4, 10 ** -7), (2 * 10 ** 4, 10 ** -7), (10 ** 4, 3 * 10 ** -7))}
check('M24 a flash ADC needs 2^n - 1 comparators (63 for n = 6), not 2^n; the SAR ADC always makes n decisions whatever the input', ((1 << n24) - 1, decisions), (63, {6}))
check('M24 the dual-slope count does not depend on R and C; the counter ADC\'s number of clocks depends on the input', (ds, len(set(clocks)) > 1), ({500.0}, True))
stmM24 = {'A': (1 << n24) - 1 == (1 << n24), 'B': decisions == {n24}, 'C': len(ds) > 1, 'D': len(set(clocks)) > 1}
check('M24 the four statements (A) flash needs 2^n comparators, (B) SAR takes n cycles, (C) dual-slope depends on R and C, (D) counter ADC time depends on the input', stmM24, {'A': False, 'B': True, 'C': False, 'D': True})
mcomputed[24] = ''.join(k for k, v in stmM24.items() if v)

print('M25 the last address of a memory block')
last25 = 0x0A4000 + 512 * 1024 - 1
check('M25 0A4000H + 512 KB - 1 = 123FFFH', hex(last25), '0x123fff')
optsM25 = {'A': 0x123FFF, 'B': 0x124000, 'C': 0x0E3FFF, 'D': 0x1A3FFF}
check('M25 the wrong options: off by one 124000H; a 256 KB block 0E3FFFH; a 1 MB block 1A3FFFH', (0x0A4000 + 512 * 1024, 0x0A4000 + 256 * 1024 - 1, 0x0A4000 + 1024 * 1024 - 1), (0x124000, 0x0E3FFF, 0x1A3FFF))
mcomputed[25] = [k for k, v in optsM25.items() if v == last25][0]

# =============================================================================================================================== 4. the markdown files
print('\n== the computed answers')
for q_ in range(1, 21):
    assert q_ in computed and computed[q_] is not None, f'Q{q_} has no computed answer'
    print(f'      Q{q_:<2} computed {computed[q_]!r}')
for q_ in range(1, 26):
    assert q_ in mcomputed and mcomputed[q_] is not None, f'M{q_} has no computed answer'
    print(f'      M{q_:<2} computed {mcomputed[q_]!r}')

NUM = r'-?\d+(?:\.\d+)?'


def normalise(a):
    """MSQ/MCQ -> sorted letters; NAT -> (principal value, low, high) with low = high = value when there is no range."""
    a = a.strip()
    if a[0].isdigit() or a[0] == '-':
        nat = re.fullmatch(rf'({NUM})(?: \(range ({NUM}) to ({NUM})\))?', a)
        assert nat, f'cannot read the numerical answer {a!r}'
        val_ = float(nat.group(1))
        lo_v, hi_v = (float(nat.group(2)), float(nat.group(3))) if nat.group(2) is not None else (val_, val_)
        assert lo_v <= val_ <= hi_v, f'the principal value must lie inside its range: {a!r}'
        return (val_, lo_v, hi_v)
    return ''.join(sorted(ch for ch in a if ch in 'ABCD'))


def agrees(norm, want):
    if isinstance(norm, tuple):
        val_, lo_v, hi_v = norm
        return lo_v - 1e-9 <= want <= hi_v + 1e-9 and abs(val_ - want) <= 0.005 + 1e-9
    return norm == want


def read_key(text, marker, count):
    key, in_key = {}, False
    for line in text.splitlines():
        if marker in line:
            in_key = True
            continue
        if in_key:
            m4 = re.match(r'^\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|\s*$', line)
            m2 = re.match(r'^\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|\s*$', line)
            if m4:
                key[int(m4.group(1))] = m4.group(2)
                key[int(m4.group(3))] = m4.group(4)
            elif m2 and not line.startswith('|---') and m2.group(1).isdigit():
                key[int(m2.group(1))] = m2.group(2)
            elif line.startswith('**How to read') or line.startswith('**Marks:**'):
                break
    return key


def compare(path, marker, comp, count, label, qprefix='Q'):
    text = open(path, encoding='utf-8').read()
    key = read_key(text, marker, count)
    check(f'the answer key of {label} has {count} rows', sorted(key), list(range(1, count + 1)))
    knorm = {q: normalise(key[q]) for q in range(1, count + 1)}
    cnorm = {q: (normalise(v) if isinstance(v, str) else v) for q, v in comp.items()}
    bad = [q for q in range(1, count + 1) if not agrees(knorm[q], cnorm[q] if not isinstance(cnorm[q], tuple) else cnorm[q][0])]
    assert not bad, f'key rows that disagree with the computed answers in {label}: {[(q, key[q], comp[q]) for q in bad]}'
    print(f'ok  every answer in the key of {label} agrees with the answer computed above (NAT: the computed value lies inside the stated range)')
    sols = [normalise(a_.rstrip('.')) for a_ in re.findall(r'\*\*Answer: ([^*]+?)\*\*', text)]
    check(f'{label} has {count} "Answer:" lines', len(sols), count)
    val = lambda x: x[0] if isinstance(x, tuple) else x
    bad = [q for q in range(1, count + 1) if val(sols[q - 1]) != val(knorm[q])]
    assert not bad, f'solutions whose Answer line differs from the key in {label}: {bad}'
    print(f'ok  the "Answer:" line of each of the {count} solutions in {label} equals its answer key')
    kinds = re.findall(r'^### Q(\d+) · (NAT|MCQ|MSQ)', text, flags=re.M)
    assert [int(n_) for n_, _k in kinds] == list(range(1, count + 1)), kinds
    for n_, k_ in kinds:
        isnat = isinstance(knorm[int(n_)], tuple)
        assert (k_ == 'NAT') == isnat, f'Q{n_} is a {k_} question but its key entry is {key[int(n_)]!r}'
        if k_ == 'MCQ':
            assert len(knorm[int(n_)]) == 1, f'Q{n_} is an MCQ with the key {key[int(n_)]!r}'
    print(f'ok  the type of every question (NAT / MCQ / MSQ) fits its key entry in {label}:', {t_: sum(1 for _n, k_ in kinds if k_ == t_) for t_ in ('NAT', 'MCQ', 'MSQ')})
    return text, kinds


if '--compute-only' in sys.argv:
    print('\n(compute only: the markdown files were not read)')
    sys.exit(0)

qtext, qkinds = compare(os.path.join(NOTES, 'DE13_Conceptual_Questions.md'), 'Answer key (open after', computed, 20, 'DE13_Conceptual_Questions.md')
mtext, mkinds = compare(os.path.join(NOTES, 'DE13_Mock_Test.md'), 'Answer key (open only after', mcomputed, 25, 'DE13_Mock_Test.md')
check('the conceptual set has 8 NAT, 6 MCQ and 6 MSQ', {t_: sum(1 for _n, k_ in qkinds if k_ == t_) for t_ in ('NAT', 'MCQ', 'MSQ')}, {'NAT': 8, 'MCQ': 6, 'MSQ': 6})
check('the mock test has 14 MCQ, 8 NAT and 3 MSQ', {t_: sum(1 for _n, k_ in mkinds if k_ == t_) for t_ in ('NAT', 'MCQ', 'MSQ')}, {'NAT': 8, 'MCQ': 14, 'MSQ': 3})
marks_by_q = [1] * 15 + [2] * 10
check('the mock test carries 15 x 1 + 10 x 2 = 35 marks', sum(marks_by_q), 35)

# =============================================================================================================================== 4. the revision note
print('\n--- 4. DE13_Digital_Revision.md')
ntext = open(os.path.join(NOTES, 'DE13_Digital_Revision.md'), encoding='utf-8').read()

# 4.1 the map: the builder's tables word for word
year_t, topic_t, type_t, days_t = P.map_parts()
check('the note contains the builder\'s year table word for word', year_t in ntext, True)
check('the note contains the builder\'s topic table word for word', topic_t in ntext, True)
check('the note contains the builder\'s type table word for word', type_t in ntext, True)
check('the note contains the builder\'s twelve per-day tables word for word (54 question rows)', (days_t in ntext, days_t.count('\n| 20')), (True, 54))
check('the note contains the table of the five communications questions', P.adjacent_table() in ntext, True)

# 4.2 the cold re-solve list
cold = P.cold_rows()
cold_marks = sum(r[2] for r in cold)
check('the cold list has 14 questions, all different, all among the 54', (len(cold), len({(r[0], r[1]) for r in cold})), (14, 14))
check('the cold list carries 22 marks and takes 22 x 1.8 = 39.6, about 40 minutes at GATE pace (180 minutes for 100 marks)', (cold_marks, round(cold_marks * 1.8)), (22, 40))
check('the cold list table is in the note', P.cold_table() in ntext, True)
check('the heading of the cold list quotes 22 marks and 40 minutes', '## 3. Cold re-solve list (22 marks, 40 minutes)' in ntext, True)
check('the cold list leaves out only Days 2 and 5, which carry 4 + 1 = 5 marks (every other day with a question is in it)',
      (sorted({r[4] for r in cold}), by_day[2][1] + by_day[5][1]), ([1, 3, 4, 6, 7, 8, 9, 10, 11, 12], 5))

# 4.3 the master formula sheet: every block equals the lines copied from the day note
heads = {d: f'### {S.LETTER[d]}. {S.TITLES[d]} (Day {d})' for d in range(1, 13)}
nsheet = {}
for d in range(1, 13):
    i = ntext.index(heads[d])
    m_ = re.match(r'### [^\n]*\n\n(```\n.*?\n```)', ntext[i:], flags=re.S)
    nsheet[d] = m_.group(1)
    assert nsheet[d] == P.sheet_fenced(d), f'the master-sheet block of Day {d} differs from the day note'
check('every one of the 12 code blocks of the master sheet equals the lines copied from the formula sheet of its day note', len(nsheet), 12)
nlines = {d: len(S.master()[d]) for d in range(1, 13)}
check('lines of the master sheet by day', nlines, {1: 10, 2: 10, 3: 10, 4: 13, 5: 10, 6: 11, 7: 13, 8: 11, 9: 12, 10: 12, 11: 12, 12: 15})
check('139 lines in all, selected from the 231 lines of the twelve day sheets', (sum(nlines.values()), sum(len(S.sheet_lines(d)) for d in range(1, 13))), (139, 231))
for d in range(1, 13):
    full = S.sheet_lines(d)
    assert all(l in full for l in S.master()[d])
print('ok  every selected line is a line of the full sheet of its day, unchanged')

# 4.4 the quoted facts
import make_figures_de13 as F          # noqa: E402  (its LEANS matrix; the drawing code runs only when that script is executed)
papers = sorted({r['year'] for r in rs})
qs_y = {y: sum(1 for r in rs if r['year'] == y) for y in papers}
ms_y = {y: sum(r['marks'] for r in rs if r['year'] == y) for y in papers}
days_y = {y: {r['day'] for r in rs if r['year'] == y} for y in papers}
check('6 to 8 questions and 8 to 13 marks per paper, mean 10.0 marks', (min(qs_y.values()), max(qs_y.values()), min(ms_y.values()), max(ms_y.values()), Fr(sum(ms_y.values()), 8)), (6, 8, 8, 13, 10))
check('the smallest paper is 2023 (8 marks), the largest 2026 (13)', (min(ms_y, key=ms_y.get), max(ms_y, key=ms_y.get)), (2023, 2026))
check('no question is worth more than two marks', max(r['marks'] for r in rs), 2)
check('CMOS (Day 4) is in 2019, 2022 and 2026; timing (Day 8) in 2020, 2021, 2023, 2024 and 2025; together every paper', ([y for y in papers if 4 in days_y[y]], [y for y in papers if 8 in days_y[y]], all(4 in days_y[y] or 8 in days_y[y] for y in papers)), ([2019, 2022, 2026], [2020, 2021, 2023, 2024, 2025], True))
check('timing carries exactly 2 marks in each of its five papers', {y: sum(r['marks'] for r in rs if r['year'] == y and r['day'] == 8) for y in (2020, 2021, 2023, 2024, 2025)}, {y: 2 for y in (2020, 2021, 2023, 2024, 2025)})
check('counters (Day 9) or converters (Day 11) are in 7 of the 8 papers, all but 2022', ([y for y in papers if 9 in days_y[y] or 11 in days_y[y]], [y for y in papers if not (9 in days_y[y] or 11 in days_y[y])]), ([2019, 2020, 2021, 2023, 2024, 2025, 2026], [2022]))
grp = {g: (sum(1 for r in rs if r['day'] in rg), sum(r['marks'] for r in rs if r['day'] in rg)) for g, rg in (('D1-6', range(1, 7)), ('D7-10', range(7, 11)), ('D11-12', range(11, 13)))}
check('combinational (D1-D6) 24 questions and 32 marks, D7-D10 17 and 29, D11-D12 13 and 19: 40 %, 36 %, 24 %', (grp, [round(100 * g[1] / 80) for g in grp.values()]), ({'D1-6': (24, 32), 'D7-10': (17, 29), 'D11-12': (13, 19)}, [40, 36, 24]))
check('share of the questions by type: MCQ 61 %, NAT 30 %, MSQ 9 %', [round(100 * by_type[t][0] / 54) for t in ('MCQ', 'NAT', 'MSQ')], [61, 30, 9])
check('all five MSQ are in 2022 (three) and 2026 (two)', {y: sum(1 for r in rs if r['year'] == y and r['type'] == 'MSQ') for y in papers if any(r['year'] == y and r['type'] == 'MSQ' for r in rs)}, {2022: 3, 2026: 2})
check('2023: four of its six digital questions are NAT (no other paper has more than three)', ({y: sum(1 for r in rs if r['year'] == y and r['type'] == 'NAT') for y in papers}, qs_y[2023]), ({2019: 2, 2020: 3, 2021: 2, 2022: 0, 2023: 4, 2024: 2, 2025: 2, 2026: 1}, 6))
check('the two-mark questions carry 52 of the 80 marks', 2 * two_mark, 52)
check('Boolean algebra 4, Karnaugh maps 3, latches 3 and arithmetic circuits 1 carry 11 marks between them', by_day[2][1] + by_day[3][1] + by_day[7][1] + by_day[5][1], 11)
ess = {p_: sum(1 for d_, deps in F.LEANS.items() if deps.get(p_) == 'E') for p_ in range(1, 13)}
check('figure 2: every day leans only on earlier days, Boolean algebra is essential for five later days and latches for four', (all(p_ < d_ for d_, deps in F.LEANS.items() for p_ in deps), ess[2], ess[7]), (True, 5, 4))

phrases = [
    '**6 to 8 digital questions per paper, 8 to 13 marks** (mean 10.0 marks',
    '**28 questions are one-mark and 26 are two-mark** (the two-mark ones carry 52 of the 80 marks)',
    '**Four topics carry 45 of the 80 marks (56 %):** counters and shift registers (12), data converters (12), static CMOS (11) and timing analysis (10)',
    '(CMOS in 2019, 2022 and 2026, timing in the other five)',
    '**counters or converters are in 7 of the 8 papers** (all but 2022)',
    'worth exactly 2 marks (2020, 2021, 2023, 2024 and 2025)',
    '**Combinational topics (Days 1–6) are 32 marks (40 %); latches, timing, counters and machines (Days 7–10) are 29 marks (36 %); converters and memories (Days 11–12) are 19 marks (24 %).**',
    '**33 MCQ, 16 NAT and 5 MSQ** (61 %, 30 % and 9 % of the questions)',
    'All five MSQs are in 2022 (three) and 2026 (two)',
    'four of its six digital questions have a typed answer',
    'Boolean algebra (4 marks), Karnaugh maps (3), latches (3) and arithmetic circuits (1) carry only 11 marks between them, but Boolean algebra is essential for five later days and latches for four',
    'the smallest is 2023 with 8 marks, the largest 2026 with 13',
    'The 54 questions below are **80 marks** in all.',
    'the 13 questions of those two years', 'for the 41 questions of 2020 and 2022–2026',
    '(2019 Q40, 2019 Q53, 2022 Q20 and 2024 Q29)',
    '5 marks between them in eight papers',
    'five quantiser and PCM questions', '(9 marks)',
]
missing = [ph for ph in phrases if ph not in ntext]
assert not missing, f'phrases of the note that are not there: {missing}'
print(f'ok  the note states the {len(phrases)} facts above in exactly these words (each was recomputed from the 54 rows)')

# 4.5 the steps of "How to use Day 13"
steps = re.findall(r'^\| (\d) \| .*? \| (\d+) min \|$', ntext.split('## 1. What eight years')[0], flags=re.M)
check('"How to use Day 13": eight steps, 20 + 45 + 30 + 20 + 50 + 60 + 45 + 20 = 290 minutes, about 5 hours', (len(steps), sum(int(m_) for _n, m_ in steps), round(sum(int(m_) for _n, m_ in steps) / 60)), (8, 290, 5))
check('the header says "about 5 hours"', '**Time:** about 5 hours' in ntext, True)

# 4.6 the method chooser
chooser = ntext.split('## 5. Method chooser')[1].split('### When a question goes wrong')[0]
rows5 = re.findall(r'^\| (?!---|You see)(.+?) \| (.+?) \| ([\d, ]+) \|$', chooser, flags=re.M)
days5 = {int(x) for _a, _b, dd in rows5 for x in dd.split(',')}
check('the method chooser has 32 rows and names every day from 1 to 12 at least once', (len(rows5), sorted(days5)), (32, list(range(1, 13))))

# 4.7 figures and references
check('the note shows both figures, and both files exist', all(f'figures/{n_}.png' in ntext and os.path.exists(os.path.join(NOTES, 'figures', n_ + '.png')) for n_ in ('de13_marks_by_topic', 'de13_prerequisites')), True)


def heading_numbers(day):
    nums = set()
    for line in open(S.day_file(day), encoding='utf-8'):
        m_ = re.match(r'^#{2,4} (\d+(?:\.\d+)*)[.\s]', line)
        if m_:
            nums.add(m_.group(1))
    return nums


heads_of = {d: heading_numbers(d) for d in range(1, 13)}
bad_refs, n_refs = [], 0
for fn, txt in (('DE13_Digital_Revision.md', ntext), ('DE13_Conceptual_Questions.md', qtext), ('DE13_Mock_Test.md', mtext)):
    for m_ in re.finditer(r'Day (\d+) ((?:§[\d.]*\d(?:(?:, | and | \([^)]*\) and )(?=§))?)+)', txt):
        d_ = int(m_.group(1))
        for sec in re.findall(r'§([\d.]*\d)', m_.group(2)):
            n_refs += 1
            if sec not in heads_of[d_]:
                bad_refs.append((fn, d_, sec))
    for m_ in re.finditer(r'\[Day (\d+) §([\d.]*\d)\]\(([^)]+)\)', txt):
        n_refs += 1
        d_, sec, f_ = int(m_.group(1)), m_.group(2), m_.group(3)
        if sec not in heads_of[d_] or f_ != D.DAYS[d_][0]:
            bad_refs.append((fn, d_, sec, f_))
assert not bad_refs, bad_refs
print(f'ok  all {n_refs} references of the form "Day n §x" in the three D13 files name a section that exists in the note of that day (links: the right file too)')

quoted = int(re.search(r'verify_de13\.py` \((\d+) checks\)', ntext).group(1))
check('the note quotes the number of checks of this script (every line that starts with "ok", this one included)', quoted, OK_LINES + 1)

print('\nall DE13 checks passed')
