"""Re-checks every number in DE06_Multiplexers_Decoders_and_Encoders.md and DE06_Conceptual_Questions.md.

Run:  python3 verify_de06.py

Everything is computed from first principles (standard library only):
  * every multiplexer, demultiplexer, decoder, encoder and priority encoder is built as a gate netlist (arith_lib.py) or a small
    functional model and tested on ALL inputs (or on all inputs of a smaller size plus random samples when the size is large);
  * the 2:1 multiplexer is also built from transistors (transmission gates, and the nMOS-only pass version) and solved with the
    switch-level simulator of Day 4 (cmos_lib.py);
  * "any function of n variables with a 2^(n-1):1 multiplexer" is checked over ALL 256 functions of 3 variables and ALL 65,536 functions
    of 4 variables;
  * the event-driven simulator of arith_lib.py shows the static-1 hazard of the AND-OR multiplexer and its cure;
  * the 74x138 decoder and the 74x148 priority encoder are modelled from the function tables of the Texas Instruments data sheets
    (read for this note) and cascaded; the claims "24 lines need no inverter, 32 lines need one" and "two 148s make a 16-line encoder" are simulated;
  * the five past-year questions of the day (2020 Q10, 2022 Q19, 2023 Q23, 2024 Q40, 2026 Q48) are solved here and compared with the official
    answer keys.
"""
import itertools
import math
import os
import random
import re

import arith_lib as L
import cmos_lib as CM
import digital_lib as D
from de06_lib import (tree_count, residue_symbol, mux_inputs, mux_function, hc138, enc8, pe4, pe_n, pe16_built, hc148, cascade16)


def check(name, got, want):
    assert got == want, f'{name}: got {got!r}, expected {want!r}'
    print(f'ok  {name:<104} {got!r}')


def close(name, got, want, tol=1e-9):
    assert abs(got - want) <= tol, f'{name}: got {got!r}, expected {want!r}'
    print(f'ok  {name:<104} {got:.6g}')


def ins(n):
    return list(itertools.product((0, 1), repeat=n))


rng = random.Random(2027)

# ====================================================================================== 1. the 2:1 and 4:1 multiplexers
print('== 1. The 2:1 and 4:1 multiplexers')
c = L.Circuit()
s_, d0_, d1_ = c.input('S'), c.input('D0'), c.input('D1')
ns_ = c.gate('NOT', s_)
y2_ = c.gate('OR', c.gate('AND', d0_, ns_), c.gate('AND', d1_, s_))
ok = all(c.eval({'S': s, 'D0': x, 'D1': z})[y2_] == (z if s else x) for s, x, z in ins(3))
check("2:1 MUX, Y = D0 S' + D1 S: AND-OR with one inverter is correct on all 8 inputs; gate counts", (ok, dict(c.counts())), (True, {'NOT': 1, 'AND': 2, 'OR': 1}))

c = L.Circuit()
S1_, S0_ = c.input('S1'), c.input('S0')
Dd_ = c.bus('D', 4)
n1_, n0_ = c.gate('NOT', S1_), c.gate('NOT', S0_)
terms_ = [c.gate('AND', Dd_[i], (S1_ if i & 2 else n1_), (S0_ if i & 1 else n0_)) for i in range(4)]
y4_ = c.gate('OR', *terms_)
ok = all(c.eval({'S1': a, 'S0': b, **{f'D{i}': v[i] for i in range(4)}})[y4_] == v[2 * a + b] for a, b in ins(2) for v in ins(4))
gi = sum(len(i) for _, _, i in c.gates)
check('4:1 MUX as four AND3 gates, one OR4 and two inverters: correct on all 64 inputs; gates and gate inputs', (ok, dict(c.counts()), gi), (True, {'NOT': 2, 'AND': 4, 'OR': 1}, 2 + 12 + 4))

check('select lines needed for n data inputs, ceil(log2 n): 2 -> 1, 3-4 -> 2, 5-8 -> 3, 9-16 -> 4, 17-32 -> 5',
      [math.ceil(math.log2(n)) for n in (2, 3, 4, 5, 8, 9, 16, 17, 32)], [1, 2, 2, 3, 3, 4, 4, 5, 5])

# NAND-NAND form of the 2:1 multiplexer
c = L.Circuit()
s_, d0_, d1_ = c.input('S'), c.input('D0'), c.input('D1')
ns_ = c.gate('NOT', s_)
y_ = c.gate('NAND', c.gate('NAND', d0_, ns_), c.gate('NAND', d1_, s_))
ok = all(c.eval({'S': s, 'D0': x, 'D1': z})[y_] == (z if s else x) for s, x, z in ins(3))
check('2:1 MUX, NAND-NAND form: three 2-input NAND gates and one inverter, correct on all 8 inputs; CMOS transistors 3 x 4 + 2', (ok, dict(c.counts()), 3 * 4 + 2), (True, {'NOT': 1, 'NAND': 3}, 14))

# transistor-level: transmission-gate multiplexer, and the nMOS-only pass version
tg = CM.Net()
tg.pmos('S', 'VDD', 'SB').nmos('S', 'SB', 'GND')                      # inverter for the select line
tg.nmos('SB', 'D0', 'Y').pmos('S', 'D0', 'Y')                        # transmission gate that conducts when S = 0
tg.nmos('S', 'D1', 'Y').pmos('SB', 'D1', 'Y')                        # transmission gate that conducts when S = 1
tt_tg = CM.truth_table(tg, ['S', 'D0', 'D1'], 'Y', derived=['SB'])
check('transmission-gate 2:1 MUX (inverter + two TGs = 6 transistors): Y is a FULL level equal to D(S) on all 8 inputs', (tg.count(), all(tt_tg[(s, x, z)] == str(z if s else x) for s, x, z in ins(3))), (6, True))
pg = CM.Net()
pg.pmos('S', 'VDD', 'SB').nmos('S', 'SB', 'GND')
pg.nmos('SB', 'D0', 'Y')
pg.nmos('S', 'D1', 'Y')
tt_pg = CM.truth_table(pg, ['S', 'D0', 'D1'], 'Y', derived=['SB'])
check('nMOS-only pass MUX (inverter + two nMOS = 4 transistors): a 0 is passed as a full 0, a 1 only as a DEGRADED 1 (1w)',
      (pg.count(), {(s, x, z): tt_pg[(s, x, z)] for s, x, z in ins(3)}), (4, {(s, x, z): ('1w' if (z if s else x) else '0') for s, x, z in ins(3)}))

# the multiplexer is the Shannon expansion: f = x f(x=1) + x' f(x=0), for every function of 3 variables and every variable
FUN3 = list(itertools.product((0, 1), repeat=8))                       # truth tables, index m = 4A + 2B + C


def cof(tt, var, val, n=3):
    """f with variable `var` (0 = MSB) fixed to `val`, still a function of n variables."""
    out = []
    for m in range(1 << n):
        bits = [(m >> (n - 1 - i)) & 1 for i in range(n)]
        bits[var] = val
        out.append(tt[sum(b << (n - 1 - i) for i, b in enumerate(bits))])
    return tuple(out)


ok = True
for f in FUN3:
    for v in range(3):
        f0, f1 = cof(f, v, 0), cof(f, v, 1)
        for m in range(8):
            xv = (m >> (2 - v)) & 1
            ok &= f[m] == (f1[m] if xv else f0[m])
check('Shannon expansion f = MUX(x; f|x=0, f|x=1) holds for all 256 functions of 3 variables and all 3 choices of x', ok, True)

# a 2:1 multiplexer with the constants 0 and 1 is functionally complete
def mux(s, d0, d1):
    return d1 if s else d0



chk = {
    'NOT': all(mux(x, 1, 0) == 1 - x for x, y in ins(2)),
    'AND': all(mux(x, 0, y) == (x & y) for x, y in ins(2)),
    'OR': all(mux(x, y, 1) == (x | y) for x, y in ins(2)),
    'XOR (one inverter on y)': all(mux(x, y, 1 - y) == (x ^ y) for x, y in ins(2)),
    'XNOR': all(mux(x, 1 - y, y) == 1 - (x ^ y) for x, y in ins(2)),
    'NAND (AND then NOT = 2 MUXes)': all(mux(mux(x, 0, y), 1, 0) == 1 - (x & y) for x, y in ins(2)),
}
check('one 2:1 MUX and the constants 0, 1 give NOT = MUX(x; 1, 0), AND = MUX(x; 0, y), OR = MUX(x; y, 1), XOR = MUX(x; y, y\'): all correct', chk, {k: True for k in chk})

# ====================================================================================== 2. larger multiplexers from smaller ones
print('\n== 2. Larger multiplexers from smaller ones')


check('32:1 from 2:1 MUXes (Gate-O-Pedia p. 5.33 example): 16 + 8 + 4 + 2 + 1 = 31 = 2^5 - 1', tree_count([2] * 5), ([16, 8, 4, 2, 1], 31))
rows = {(N, m): tree_count([m] * round(math.log(N, m)))[1] for N, m in ((8, 2), (16, 2), (64, 2), (16, 4), (64, 4), (256, 4), (64, 8), (512, 8))}
check('N:1 from m:1 MUXes (N = m^k) needs (N - 1)/(m - 1): 8:1 from 2:1 = 7, 16:1 from 2:1 = 15, 64:1 from 2:1 = 63, 16:1 from 4:1 = 5, 64:1 from 4:1 = 21, 256:1 from 4:1 = 85, 64:1 from 8:1 = 9, 512:1 from 8:1 = 73',
      rows, {(8, 2): 7, (16, 2): 15, (64, 2): 63, (16, 4): 5, (64, 4): 21, (256, 4): 85, (64, 8): 9, (512, 8): 73})
check('N:1 from m:1 MUXes: the closed form (N - 1)/(m - 1) agrees with the level count', all(tree_count([m] * k)[1] == (m ** k - 1) // (m - 1) for m in (2, 4, 8, 16) for k in range(1, 5)), True)
check('8:1 from 4:1 and 2:1 MUXes (Wikipedia: two 4:1 MUXes and one 2:1 MUX): 2 + 1 = 3 multiplexers', tree_count([4, 2]), ([2, 1], 3))
check('16:1 from 8:1 and 2:1: 2 + 1 = 3;  16:1 from 4:1 and 2:1 + 2:1: 4 + 2 + 1 = 7', (tree_count([8, 2])[1], tree_count([4, 2, 2])[1]), (3, 7))


def tree_eval(data, sel, fanins):
    """Evaluate the tree: the LOW select bits drive the FIRST level (next to the data inputs), the HIGH bits the last level."""
    lvl = list(data)
    for f in fanins:
        k = f.bit_length() - 1
        s = sel & (f - 1)
        sel >>= k
        lvl = [lvl[i + s] for i in range(0, len(lvl), f)]
    return lvl[0]


ok = True
for fan in ([2, 2, 2], [4, 2], [2, 4], [4, 4], [2, 2, 2, 2], [8, 2], [2, 2, 4]):
    N = math.prod(fan)
    for sel in range(N):
        for _ in range(20):
            data = [rng.randint(0, 1) for _ in range(N)]
            ok &= tree_eval(data, sel, fan) == data[sel]
check('tree rule: the LOW select bits go to the first level, the HIGH bits to the last: the tree equals the flat N:1 MUX (random data, every select code)', ok, True)


def tree_eval_swapped(data, sel, fanins):
    """Same tree with the select groups of the two levels interchanged (16:1 from 4:1: S3 S2 at the data-side level)."""
    n = sum(f.bit_length() - 1 for f in fanins)
    lo = sel & 3
    hi = sel >> 2
    return tree_eval(data, (lo << 2) | hi, fanins)


good = [sel for sel in range(16) if all(tree_eval_swapped(data, sel, [4, 4]) == data[sel] for data in ([rng.randint(0, 1) for _ in range(16)] for _ in range(60)))]
check('16:1 from five 4:1 MUXes with the two select pairs interchanged: only the 4 select codes with S3S2 = S1S0 still pick the right input', good, [0, 5, 10, 15])

# 8:1 tree of 2:1 MUXes as a netlist: exhaustive (2^11 inputs), depth in MUX levels
c = L.Circuit()
Dn = c.bus('D', 8)
Sn = c.bus('S', 3)
lvl = Dn
for k in range(3):
    lvl = [c.gate('MUX', Sn[k], lvl[i], lvl[i + 1]) for i in range(0, len(lvl), 2)]
y8 = lvl[0]
ok = all(c.eval({**{f'D{i}': v[i] for i in range(8)}, **{f'S{i}': (sel >> i) & 1 for i in range(3)}})[y8] == v[sel] for sel in range(8) for v in ins(8))
def depth_from(circ, src, out, delay=L.unit):
    """Longest path (in the delay model) from the input `src` to the net `out`."""
    t_in = {n: -1e9 for n in circ.inputs}
    t_in[src] = 0.0
    return circ.arrival(delay, t_in)[out]


depths8 = {n: depth_from(c, n, y8) for n in ('D0', 'S0', 'S1', 'S2')}
check('8:1 MUX as a tree of seven 2:1 MUX gates (S0 on the first level): correct on all 2048 inputs; levels from D0, S0, S1, S2 to the output',
      (ok, dict(c.counts()), depths8), (True, {'MUX': 7}, {'D0': 3.0, 'S0': 3.0, 'S1': 2.0, 'S2': 1.0}))

# the "wide" method of Gate-O-Pedia p. 5.33: 2^(N-n) lower-order MUXes with enables, the high select bits decode the enables, the outputs are ORed
ok = True
for sel in range(8):
    for v in ins(8):
        outs = []
        for j in range(2):                                              # two 4:1 MUXes with enable
            en = int((sel >> 2) == j)
            outs.append(en & v[4 * j + (sel & 3)])
        ok &= (outs[0] | outs[1]) == v[sel]
check('8:1 from two 4:1 MUXes WITH ENABLE, one inverter (S2 and S2\' as the enables) and one OR gate: correct on all 2048 inputs', ok, True)

# ====================================================================================== 3. implementing functions with multiplexers
print('\n== 3. Implementing Boolean functions with multiplexers')


ok_all, seen = True, set()
for f in FUN3:
    data = mux_inputs(f, 3, 2)
    ok_all &= mux_function(data, 3, 2) == f
    seen.add(tuple(data))
check('3 variables: a 4:1 MUX with selects (A, B) and data inputs from {0, 1, C, C\'} realises ALL 256 functions, each by exactly one assignment (256 distinct assignments)', (ok_all, len(seen)), (True, 256))
assign3 = {tuple(mux_function(d, 3, 2)) for d in itertools.product(('0', '1', 'x', "x'"), repeat=4)}
check('   and the 4^4 = 256 assignments give 256 DIFFERENT functions (a bijection)', len(assign3), 256)
all4 = {mux_function(d, 4, 3) for d in itertools.product(('0', '1', 'x', "x'"), repeat=8)}
check('4 variables: an 8:1 MUX with selects (A, B, C) and data inputs from {0, 1, D, D\'}: the 4^8 = 65,536 assignments give all 65,536 different functions', len(all4), 65536)

free = sum(all(s != "x'" for s in mux_inputs(f, 3, 2)) for f in FUN3)
free_any = sum(any(all(s != "x'" for s in mux_inputs(f, 3, v)) for v in range(3)) for f in FUN3)
free_either = sum(any(all(s != sym for s in mux_inputs(f, 3, 2)) for sym in ("x'", 'x')) for f in FUN3)
print(f'      inverter-free: data inputs only from (0, 1, C): {free} of 256 functions;  with any of A, B, C as the data variable: {free_any};  data from (0, 1, C) or from (0, 1, C\'): {free_either}')
check('3 variables with C as the data variable: exactly 3^4 = 81 functions need no inverter (data inputs from 0, 1, C only); 175 need one', (free, 256 - free), (81, 175))

# worked examples
maj = tuple(int(((m >> 2) & 1) + ((m >> 1) & 1) + (m & 1) >= 2) for m in range(8))
xor3 = tuple(((m >> 2) ^ (m >> 1) ^ m) & 1 for m in range(8))
check("majority(A, B, C) on a 4:1 MUX with selects (A, B): data inputs (0, C, C, 1), no inverter", mux_inputs(maj, 3, 2), ['0', 'x', 'x', '1'])
check("A xor B xor C on a 4:1 MUX with selects (A, B): data inputs (C, C', C', C), one inverter", mux_inputs(xor3, 3, 2), ['x', "x'", "x'", 'x'])
f_ex = tuple(int(m in (1, 2, 6, 7)) for m in range(8))
check("f = sum m(1, 2, 6, 7): the data variable C gives (C, C', 0, 1); B gives (B, B', B, B); A gives (0, A', 1, A): the choice of the data variable changes the data inputs",
      (mux_inputs(f_ex, 3, 2), mux_inputs(f_ex, 3, 1), mux_inputs(f_ex, 3, 0)), (['x', "x'", '0', '1'], ['x', "x'", 'x', 'x'], ['0', "x'", '1', 'x']))

# ====================================================================================== 4. decoders
print('\n== 4. Decoders')


def decoder_circuit(n, enable=False, active_low=False):
    """n-to-2^n decoder: A[0] is the LSB; output k is the minterm m_k (AND of the true / complemented inputs), optionally with an enable."""
    c = L.Circuit()
    A = c.bus('A', n)
    en = c.input('E') if enable else None
    nA = [c.gate('NOT', a) for a in A]
    outs = []
    for k in range(1 << n):
        lits = [A[i] if (k >> i) & 1 else nA[i] for i in range(n)]
        if enable:
            lits.append(en)
        outs.append(c.gate('NAND' if active_low else 'AND', *lits))
    return c, A, en, outs


ok = True
for n in range(1, 5):
    c, A, en, outs = decoder_circuit(n)
    for code in range(1 << n):
        v = c.eval(L.assign(A, code))
        ok &= [v[o] for o in outs] == [int(k == code) for k in range(1 << n)]
check('n-to-2^n decoder (AND gates on true and complemented inputs): output k = minterm m_k, exactly ONE output is 1, for n = 1..4 and every code', ok, True)
cnt = {}
for n in range(2, 6):
    c, A, en, outs = decoder_circuit(n)
    cnt[n] = (dict(c.counts()), sum(len(i) for _, _, i in c.gates))
check('decoder gate counts and gate inputs: 2:4 = 4 AND2 + 2 NOT (10), 3:8 = 8 AND3 + 3 NOT (27), 4:16 = 16 AND4 + 4 NOT (68), 5:32 = 32 AND5 + 5 NOT (165)',
      cnt, {2: ({'NOT': 2, 'AND': 4}, 10), 3: ({'NOT': 3, 'AND': 8}, 27), 4: ({'NOT': 4, 'AND': 16}, 68), 5: ({'NOT': 5, 'AND': 32}, 165)})

# with enable, active-low outputs: when E = 0 every output is 1 (inactive)
c, A, en, outs = decoder_circuit(3, enable=True, active_low=True)
ok = True
for e in (0, 1):
    for code in range(8):
        v = c.eval({**L.assign(A, code), 'E': e})
        ok &= [v[o] for o in outs] == [0 if (e and k == code) else 1 for k in range(8)]
check('3:8 decoder with enable and ACTIVE-LOW outputs (NAND4): the selected output is 0 only when E = 1; with E = 0 all eight outputs are 1', ok, True)

# predecoding: 4:16 as two 2:4 decoders and 16 AND2 gates
c = L.Circuit()
A = c.bus('A', 4)
nA = [c.gate('NOT', a) for a in A]
lo = [c.gate('AND', (A[1] if k & 2 else nA[1]), (A[0] if k & 1 else nA[0])) for k in range(4)]
hi = [c.gate('AND', (A[3] if k & 2 else nA[3]), (A[2] if k & 1 else nA[2])) for k in range(4)]
outs16 = [c.gate('AND', hi[j], lo[i]) for j in range(4) for i in range(4)]
ok = all([c.eval(L.assign(A, code))[o] for o in outs16] == [int(k == code) for k in range(16)] for code in range(16))
gi = sum(len(i) for _, _, i in c.gates)
check('4:16 decoder by predecoding (two 2:4 decoders + 16 AND2): correct; gates 24 AND2 + 4 NOT = 28, gate inputs 52, largest gate 2 inputs (single stage: 20 gates, 68 gate inputs, AND4)',
      (ok, dict(c.counts()), gi, c.max_fanin('AND')), (True, {'NOT': 4, 'AND': 24}, 52, 2))


# two-level decoder from smaller decoders with enable
def dec_en(n, code, en):
    return [int(en and k == code) for k in range(1 << n)]


def two_level(k_hi, k_lo, code):
    hi_out = dec_en(k_hi, code >> k_lo, 1)
    out = []
    for j in range(1 << k_hi):
        out += dec_en(k_lo, code & ((1 << k_lo) - 1), hi_out[j])
    return out


ok = all(two_level(kh, kl, code) == [int(k == code) for k in range(1 << (kh + kl))] for kh, kl in ((2, 2), (3, 3), (1, 3), (2, 3)) for code in range(1 << (kh + kl)))
check('two-level decoders from decoders with enable: 4:16 = 1 + 4 two-to-four, 6:64 = 1 + 8 three-to-eight, 5:32 = 1 two-to-four + 4 three-to-eight; all codes correct', (ok, 1 + 2 ** 2, 1 + 2 ** 3, 1 + 2 ** 2), (True, 5, 9, 5))


# the SN74HC138 (Texas Instruments data sheet, Table 8-1): active-low outputs, enables G1 (active high), G2A and G2B (active low); model in de06_lib.py
TI138 = [  # (G1, G2A, G2B, C, B, A) with X = don't care, and the outputs Y0..Y7 (H = 1, L = 0)
    ('XHXXXX', 'HHHHHHHH'), ('XXHXXX', 'HHHHHHHH'), ('LXXXXX', 'HHHHHHHH'),
    ('HLLLLL', 'LHHHHHHH'), ('HLLLLH', 'HLHHHHHH'), ('HLLLHL', 'HHLHHHHH'), ('HLLLHH', 'HHHLHHHH'),
    ('HLLHLL', 'HHHHLHHH'), ('HLLHLH', 'HHHHHLHH'), ('HLLHHL', 'HHHHHHLH'), ('HLLHHH', 'HHHHHHHL')]
ok = True
for pat, outp in TI138:
    opts = [(1,) if ch == 'H' else (0,) if ch == 'L' else (0, 1) for ch in pat]
    for combo in itertools.product(*opts):
        ok &= hc138(*combo) == [1 if ch == 'H' else 0 for ch in outp]
check('model of the 74HC138 reproduces all 11 rows of the data-sheet function table (3 disabled rows with every don\'t-care value, 8 enabled rows)', ok, True)
low_any = sum(1 for bits in ins(6) if 0 in hc138(*bits))
check('74HC138: of the 64 combinations of (G1, G2A, G2B, C, B, A) exactly 8 make some output low (G1 = 1, G2A = G2B = 0); the other 56 leave all eight outputs high', (low_any, 64 - low_any), (8, 56))


# cascading: which pins of each chip are wired to S4, S3 so that chip k is enabled exactly for (S4, S3) = k, and how many inverters that needs
SIG = {'S4': lambda a, b: a, 'S3': lambda a, b: b, '~S4': lambda a, b: 1 - a, '~S3': lambda a, b: 1 - b}


def wirings(target):
    res = []
    g1_opts = [('1', lambda a, b: 1)] + list(SIG.items())
    g2_opts = [('0', lambda a, b: 0)] + list(SIG.items())
    for (n1, f1), (n2, f2), (n3, f3) in itertools.product(g1_opts, g2_opts, g2_opts):
        if all(int(f1(code >> 1, code & 1) == 1 and f2(code >> 1, code & 1) == 0 and f3(code >> 1, code & 1) == 0) == int(code == target) for code in range(4)):
            res.append(((n1, n2, n3), frozenset(n for n in (n1, n2, n3) if n.startswith('~'))))
    return res


def min_inverters(chips):
    best = None
    for choice in itertools.product(*[wirings(t) for t in range(chips)]):
        used = frozenset().union(*[ch[1] for ch in choice])
        if best is None or len(used) < best[0]:
            best = (len(used), [ch[0] for ch in choice])
    return best


inv3, wire3 = min_inverters(3)
inv4, wire4 = min_inverters(4)
check('exhaustive search over the enable wirings (G1 = 1 / S4 / S3 / their complements, G2A and G2B = 0 / S4 / S3 / their complements): 3 chips (24 lines) need 0 inverters, 4 chips (32 lines) need 1', (inv3, inv4), (0, 1))
print('      example wiring found for 4 chips (G1, G2A, G2B):', wire4)

# the wiring printed in the note and the figure (G1, G2A, G2B per chip), simulated on all 32 codes
TABLE_WIRING = [(lambda s4, s3: 1, lambda s4, s3: s4, lambda s4, s3: s3),
                (lambda s4, s3: s3, lambda s4, s3: s4, lambda s4, s3: 0),
                (lambda s4, s3: s4, lambda s4, s3: 0, lambda s4, s3: s3),
                (lambda s4, s3: s4, lambda s4, s3: 1 - s3, lambda s4, s3: 0)]
ok_32 = ok_24 = True
for code in range(32):
    s4_, s3_, low3_ = (code >> 4) & 1, (code >> 3) & 1, code & 7
    outs_ = []
    for g1_, g2a_, g2b_ in TABLE_WIRING:
        outs_ += hc138(g1_(s4_, s3_), g2a_(s4_, s3_), g2b_(s4_, s3_), (low3_ >> 2) & 1, (low3_ >> 1) & 1, low3_ & 1)
    ok_32 &= outs_ == [0 if k == code else 1 for k in range(32)]
    if code >= 24:
        ok_24 &= all(v == 1 for v in outs_[:24])                       # the first three chips alone leave all 24 lines high
check('the wiring of the note (chip 0: 1, S4, S3; chip 1: S3, S4, 0; chip 2: S4, 0, S3; chip 3: S4, S3\', 0): exactly the selected line of 32 is low for every code; codes 24-31 leave chips 0-2 all high', (ok_32, ok_24), (True, True))
ok24 = ok32 = True
for code in range(32):
    s4, s3, rest = (code >> 4) & 1, (code >> 3) & 1, code & 7
    outs = []
    for k in range(4):
        g1, g2a, g2b = wire4[k]
        val = {'1': 1, '0': 0, 'S4': s4, 'S3': s3, '~S4': 1 - s4, '~S3': 1 - s3}
        outs += hc138(val[g1], val[g2a], val[g2b], (rest >> 2) & 1, (rest >> 1) & 1, rest & 1)
    ok32 &= outs == [0 if k == code else 1 for k in range(32)]
    if code < 24:
        ok24 &= outs[:24] == [0 if k == code else 1 for k in range(24)]
    else:
        ok24 &= all(o == 1 for o in outs[:24])
check('four 74138s wired as found: for each of the 32 codes exactly output number `code` is low; the first three chips alone give a 24-line decoder (codes 24-31 leave all 24 outputs high)', (ok32, ok24), (True, True))

# the decoder as a function generator
c, A, en, outs = decoder_circuit(3)                                  # inputs (a, b, cin) = (A[2], A[1], A[0])
S = c.gate('OR', outs[1], outs[2], outs[4], outs[7])
Co = c.gate('OR', outs[3], outs[5], outs[6], outs[7])
ok = all((lambda v: 2 * v[Co] + v[S] == x + y + z)(c.eval({'A2': x, 'A1': y, 'A0': z})) for x, y, z in ins(3))
check('full adder from a 3:8 decoder and two OR4 gates: S = sum m(1, 2, 4, 7), Cout = sum m(3, 5, 6, 7); correct; 13 gates and 35 gate inputs (against 5 gates for two half adders and an OR)',
      (ok, len(c.gates), sum(len(i) for _, _, i in c.gates)), (True, 13, 35))
ok = True
for f in FUN3:
    c, A, en, outs = decoder_circuit(3)
    on = [k for k in range(8) if f[k]]
    off = [k for k in range(8) if not f[k]]
    y1 = c.gate('OR', *[outs[k] for k in on]) if len(on) > 1 else (outs[on[0]] if on else '0')
    y2 = c.gate('NOR', *[outs[k] for k in off]) if len(off) > 1 else (c.gate('NOT', outs[off[0]]) if off else '1')
    for code in range(8):
        v = c.eval({'A2': (code >> 2) & 1, 'A1': (code >> 1) & 1, 'A0': code & 1})
        ok &= v[y1] == f[code] == v[y2]
check('every function of 3 variables: OR of the decoder outputs of its minterms = NOR of the outputs of the minterms of its complement = f (all 256 functions); so min(k, 8 - k) inputs are enough', ok, True)

# with ACTIVE-LOW outputs: NAND of the minterm lines gives the function; the OR of two or more different active-low lines is constant 1
ok_or, ok_and = True, True
for r in range(2, 9):
    for T in itertools.combinations(range(8), r):
        for code in range(8):
            ybar = [0 if k == code else 1 for k in range(8)]
            ok_or &= max(ybar[k] for k in T) == 1
            ok_and &= (min(ybar[k] for k in T) == 0) == (code in T)
check('active-low decoder: the OR of any two or more different outputs is constant 1 (the minterms are mutually exclusive); the AND of a set T is 0 exactly when the code lies in T', (ok_or, ok_and), (True, True))

# ====================================================================================== 5. demultiplexers
print('\n== 5. Demultiplexers')
ok = True
for n in (1, 2, 3):
    c, A, en, outs = decoder_circuit(n, enable=True)                 # the enable E is the DATA input of the demultiplexer
    for code in range(1 << n):
        for d in (0, 1):
            v = c.eval({**L.assign(A, code), 'E': d})
            ok &= [v[o] for o in outs] == [d if k == code else 0 for k in range(1 << n)]
check('1-to-2^n demultiplexer = decoder with the enable used as the data input: Y_k = D when S = k, 0 otherwise, for n = 1, 2, 3 (1:2: Y0 = D S\', Y1 = D S)', ok, True)
same = sum(1 for sel in range(4) for x in ins(4) if [(x[sel] if k == sel else 0) for k in range(4)] == list(x))
check('4:1 MUX followed by 1:4 DEMUX with the same select code: output k = X_k only for the selected channel (others 0); all four inputs are reproduced in just 8 of the 64 (select, inputs) cases', same, 8)

# the 74138 as a demultiplexer (TI: "an enable input can be used as a data input"): its outputs are active LOW and unselected outputs stay HIGH
ok_a = ok_b = True
for code in range(8):
    C_, B_, A_ = (code >> 2) & 1, (code >> 1) & 1, code & 1
    for d in (0, 1):
        ya = hc138(1, d, 0, C_, B_, A_)                              # data D on G2A (active low): the selected output equals D
        yb = hc138(d, 0, 0, C_, B_, A_)                              # data D on G1 (active high): the selected output equals D'
        ok_a &= ya == [d if k == code else 1 for k in range(8)]
        ok_b &= yb == [(1 - d) if k == code else 1 for k in range(8)]
check("74138 as a demultiplexer: data on G2A gives Y_code = D, data on G1 gives Y_code = D' (every unselected output stays high)", (ok_a, ok_b), (True, True))

# ====================================================================================== 6. encoders and priority encoders
print('\n== 6. Encoders and priority encoders')


onehot = [tuple(int(k == i) for k in range(8)) for i in range(8)]
check('octal-to-binary encoder: each single active line i gives the code i (D0 alone gives 000 because D0 is not wired), but the all-zero input ALSO gives 000', ([enc8(d) for d in onehot], enc8((0,) * 8)), (list(range(8)), 0))
pairs = list(itertools.combinations(range(8), 2))
res2 = {(i, j): enc8(tuple(int(k in (i, j)) for k in range(8))) for i, j in pairs}
bad_pairs = [(i, j) for (i, j), o in res2.items() if o not in (i, j)]
check('two lines active: the output is the bit-wise OR of the two codes; of the 28 pairs it equals the code of the HIGHER line in 19 cases (the lower code is a bit-subset) and names NEITHER line in 9',
      (len(pairs), sum(1 for (i, j), o in res2.items() if o == j), len(bad_pairs)), (28, 19, 9))
print('      the 9 pairs that give a third code:', {p: res2[p] for p in bad_pairs})
check('   for example D3 and D5 together give 011 OR 101 = 111 = 7', res2[(3, 5)], 7)
n_multi = sum(1 for d in ins(8) if sum(d) >= 2)
check('of the 256 patterns of an 8-input simple encoder only 8 have a single active line; 1 has none and 247 have two or more', (sum(1 for d in ins(8) if sum(d) == 1), sum(1 for d in ins(8) if sum(d) == 0), n_multi), (8, 1, 247))


def dec2bcd(d):
    return ((d[8] | d[9]) << 3) | ((d[4] | d[5] | d[6] | d[7]) << 2) | ((d[2] | d[3] | d[6] | d[7]) << 1) | (d[1] | d[3] | d[5] | d[7] | d[9])


check('decimal-to-BCD encoder of p. 5.39 (A = D8 + D9, B = D4+D5+D6+D7, C = D2+D3+D6+D7, D = D1+D3+D5+D7+D9): correct for every single active line; OR-gate inputs 2 + 4 + 4 + 5 = 15',
      ([dec2bcd(tuple(int(k == i) for k in range(10))) for i in range(10)], 2 + 4 + 4 + 5), (list(range(10)), 15))


ok = True
for d3, d2, d1, d0 in ins(4):
    code, v = pe4(d3, d2, d1, d0)
    A_ = d3 | d2
    B_ = d3 | ((1 - d2) & d1)
    V_ = d3 | d2 | d1 | d0
    ok &= (v == V_) and (not v or (2 * A_ + B_ == code))
check('4-input priority encoder, D3 highest (Gate-O-Pedia p. 5.40 table): A = D3 + D2, B = D3 + D2\'D1, V = D3 + D2 + D1 + D0 correct on all 15 non-zero inputs; 5 gates', ok, True)
c = L.Circuit()
d3, d2, d1, d0 = (c.input(n) for n in ('D3', 'D2', 'D1', 'D0'))
Ao = c.gate('OR', d3, d2)
Bo = c.gate('OR', d3, c.gate('AND', c.gate('NOT', d2), d1))
Vo = c.gate('OR', d3, d2, d1, d0)
check('   gate count of A, B, V: OR2 (A), NOT + AND2 + OR2 (B), OR4 (V) = 5 gates', (len(c.gates), dict(c.counts())), (5, {'OR': 3, 'NOT': 1, 'AND': 1}))
print('      all-zero input: A B = 0 0, V = 0.  D0 alone: A B = 0 0, V = 1  (the code alone cannot tell them apart; the valid bit does)')

# GATE 2024 Q40: AB = 00, 01, 10, 11 for D3, D2, D1, D0  (descending priority D3 > D2 > D1 > D0)
code24 = {3: 0, 2: 1, 1: 2, 0: 3}
on_B, on_A = [], []
for m in range(1, 16):
    d3_, d2_, d1_, d0_ = (m >> 3) & 1, (m >> 2) & 1, (m >> 1) & 1, m & 1
    hi, _ = pe4(d3_, d2_, d1_, d0_)
    cd = code24[hi]
    if cd & 1:
        on_B.append(m)
    if cd & 2:
        on_A.append(m)
covB = D.minimise(on_B, [0], 4)
covA = D.minimise(on_A, [0], 4)
names4 = ['D3', 'D2', 'D1', 'D0']
check('GATE 2024 Q40: the minimum SOP of B (all-zero input a don\'t care) is unique, {D3\' D2, D3\' D1\'}; that of A is D3\' D2\'',
      ([sorted(D.sop_expr(cv, names4).split(' + ')) for cv in covB['covers']], [D.sop_expr(cv, names4) for cv in covA['covers']]), ([["D3'D1'", "D3'D2"]], ["D3'D2'"]))

# the four options of 2024 Q40 on all 15 non-zero inputs (the all-zero input has no valid code, so it does not count)
OPT24 = {
    'A': lambda d3, d2, d1, d0: (1 - d3) & (1 - d2),
    'B': lambda d3, d2, d1, d0: ((1 - d3) & d2) | ((1 - d3) & (1 - d1)),
    'C': lambda d3, d2, d1, d0: (d3 & (1 - d2)) | ((1 - d3) & d1),
    'D': lambda d3, d2, d1, d0: (1 - d3) & (1 - d1),
}
spec_B = {(d3_, d2_, d1_, d0_): code24[pe4(d3_, d2_, d1_, d0_)[0]] & 1 for d3_, d2_, d1_, d0_ in ins(4) if any((d3_, d2_, d1_, d0_))}
res24 = {k: all(f(*bits) == spec_B[bits] for bits in spec_B) for k, f in OPT24.items()}
check('GATE 2024 Q40: which option equals B on all 15 non-zero inputs (D3 > D2 > D1 > D0, AB = 00, 01, 10, 11)? only (B)', res24, {'A': False, 'B': True, 'C': False, 'D': False})
print('      the all-zero input gives A B = 1 1 from the expressions (the same code as D0 alone: the expression cannot flag it)')
check('   if the priority were the other way round (D0 highest, AB = 00..11 for D0..D3) then A = D0\' D1\' (D2 + D3), not D3\' D2\'',
      all((min(i for i, d in enumerate((d0_, d1_, d2_, d3_)) if d) >> 1) & 1 == ((1 - d0_) & (1 - d1_) & (d2_ | d3_)) for d3_, d2_, d1_, d0_ in ins(4) if any((d3_, d2_, d1_, d0_))), True)


# 16-to-4 priority encoder from five 4-to-2 priority encoders and two 4:1 multiplexers (recursive construction; models in de06_lib.py)
ok = True
for n_ in range(1 << 16):
    x = [(n_ >> i) & 1 for i in range(16)]
    ok &= pe16_built(x) == pe_n(x)
check('16-to-4 priority encoder from FIVE 4-to-2 priority encoders (four on the data, one on their valid bits) and two 4:1 MUXes: correct on all 65,536 inputs', ok, True)
check('the same tree for 64 inputs with 4-to-2 encoders: 16 + 4 + 1 = 21 encoders (the count of the MUX tree)', tree_count([4, 4, 4])[1], 21)


# the SN74HC148 (Texas Instruments data sheet, Table 8-1): inputs and outputs are active LOW; model in de06_lib.py
TI148 = ['H XXXXXXXX HHHHH', 'L HHHHHHHH HHHHL', 'L XXXXXXXL LLLLH', 'L XXXXXXLH LLHLH', 'L XXXXXLHH LHLLH', 'L XXXXLHHH LHHLH',
         'L XXXLHHHH HLLLH', 'L XXLHHHHH HLHLH', 'L XLHHHHHH HHLLH', 'L LHHHHHHH HHHLH']
ok = True
for row in TI148:
    ei, ip, op = row.split()
    opts = [(1,) if ch == 'H' else (0,) if ch == 'L' else (0, 1) for ch in ip]
    for combo in itertools.product(*opts):
        ok &= hc148(1 if ei == 'H' else 0, combo) == tuple(1 if ch == 'H' else 0 for ch in op)
check('model of the 74HC148 reproduces all 10 rows of the data-sheet function table (every don\'t-care value)', ok, True)
check('74HC148: input 0 low alone and "no input low" give the SAME code outputs (A2 A1 A0 = HHH); only GS (L vs H) tells them apart; EO = L only for EI = L and no input',
      (hc148(0, (0, 1, 1, 1, 1, 1, 1, 1)), hc148(0, (1,) * 8)), ((1, 1, 1, 0, 1), (1, 1, 1, 1, 0)))


# two 74148s for 16 lines, as in Figure 9-1 of the data sheet (cascade16 in de06_lib.py)
ok = True
for n_ in range(1 << 16):
    x = [(n_ >> i) & 1 for i in range(16)]                             # level 1 = H = inactive, 0 = L = active
    active = [i for i in range(16) if x[i] == 0]
    A3, A2, A1, A0, GS = cascade16(x)
    code = ((1 - A3) << 3) | ((1 - A2) << 2) | ((1 - A1) << 1) | (1 - A0)
    if active:
        ok &= (GS == 0) and (code == max(active))
    else:
        ok &= (GS == 1)
check('two cascaded 74HC148 (EO of the high chip into EI of the low chip, three AND2 gates for A2..A0, GS of the high chip as A3): correct for all 65,536 input patterns', ok, True)

# decoder followed by encoder is the identity on the n-bit code
ok = all(enc8(tuple(int(k == code) for k in range(8))) == code for code in range(8))
check('3:8 decoder followed by the 8:3 encoder returns the 3-bit code for all 8 codes (the encoder is the decoder\'s inverse on one-hot patterns)', ok, True)

# ====================================================================================== 7. ROM, PLA and PAL as function generators
print('\n== 7. ROM, PLA and PAL as function generators')
rom_tab = [rng.randrange(16) for _ in range(16)]                       # a random 16-word x 4-bit ROM
c, A, en, outs = decoder_circuit(4)
ors = []
for j in range(4):
    ones = [k for k in range(16) if (rom_tab[k] >> j) & 1]
    ors.append(c.gate('OR', *[outs[k] for k in ones]) if len(ones) > 1 else (outs[ones[0]] if ones else '0'))
ok = all(sum(c.eval(L.assign(A, a))[ors[j]] << j for j in range(4)) == rom_tab[a] for a in range(16))
check('a ROM = a full decoder (fixed AND plane of 2^n minterms) + programmable OR plane: a random 16 x 4 table is reproduced exactly', ok, True)


def rom_bits(n_in, n_out):
    return (1 << n_in) * n_out


check('ROM sizes in bits (2^inputs x outputs): full adder 8 x 2 = 16;  4-bit + 4-bit adder without carry-in 2^8 x 5 = 1280, with carry-in 2^9 x 5 = 2560;  4 x 4 multiplier 2^8 x 8 = 2048;  3 x 3 multiplier 2^6 x 6 = 384;  8 x 8 multiplier 2^16 x 16 = 1,048,576',
      (rom_bits(3, 2), rom_bits(8, 5), rom_bits(9, 5), rom_bits(8, 8), rom_bits(6, 6), rom_bits(16, 16)), (16, 1280, 2560, 2048, 384, 1048576))
check('the 4 x 4 multiplier ROM really needs 8 output bits: the largest product 15 x 15 = 225 < 256 and 15 x 15 needs 8 bits (the value 128 <= 225 uses bit 7)', (max(x * y for x in range(16) for y in range(16)), (15 * 15).bit_length()), (225, 8))
check('number of different ROM contents (= different functions) for 3 inputs and 2 outputs: 2^(2 x 8) = 65,536', 2 ** (2 * 8), 65536)

# PLA: shared product terms and output polarity
F1 = tuple(int(m in (0, 1, 2, 4)) for m in range(8))                   # (A B + A C + B C)'
F2 = tuple(int(m in (0, 5, 6, 7)) for m in range(8))                   # A B + A C + A' B' C'


def primes_of(tt, n):
    ms = [m for m in range(1 << n) if tt[m]]
    return D.prime_implicants(ms, [], n) if ms else []


def min_products(funcs, n):
    """Fewest distinct product terms that, shared between the functions, cover all of them (candidates: the prime implicants of every AND of a subset)."""
    cands = set()
    for r in range(1, len(funcs) + 1):
        for S_ in itertools.combinations(range(len(funcs)), r):
            g = tuple(int(all(funcs[j][m] for j in S_)) for m in range(1 << n))
            cands |= set(primes_of(g, n))
    cands = sorted(cands)
    cov = {p: {m for m in range(1 << n) if D.covers(p, m, n)} for p in cands}
    feeds = {p: [j for j, f in enumerate(funcs) if all(f[m] for m in cov[p])] for p in cands}
    need = [{m for m in range(1 << n) if f[m]} for f in funcs]
    for k in range(1, len(cands) + 1):
        for P in itertools.combinations(cands, k):
            if all(set().union(*([cov[p] for p in P if j in feeds[p]] or [set()])) == need[j] for j in range(len(funcs))):
                return k, P
    return 0, ()


comp = lambda tt: tuple(1 - v for v in tt)
res_pol = {}
for pol in itertools.product((0, 1), repeat=2):
    fs = [comp(F) if q else F for F, q in zip((F1, F2), pol)]
    res_pol[pol] = min_products(fs, 3)[0]
check('PLA example F1 = sum m(0,1,2,4), F2 = sum m(0,5,6,7): fewest shared product lines for the output polarities (F1, F2) / (F1\', F2) / (F1, F2\') / (F1\', F2\') = 6 / 4 / 4 / 6',
      res_pol, {(0, 0): 6, (1, 0): 4, (0, 1): 4, (1, 1): 6})
k_pla, P_pla = min_products([comp(F1), F2], 3)
print('      the four shared products with F1 taken inverted:', [D.imp_to_expr(p, 'ABC') for p in P_pla])
check('   the PLA of F1\' = AB + AC + BC and F2 = AB + AC + A\'B\'C\' has 4 product lines: crosspoints (2n + m) p = (6 + 2) 4 = 32 (AND plane 24, OR plane 8) against the 16 bits of a ROM',
      (k_pla, (2 * 3 + 2) * k_pla, 2 * 3 * k_pla, k_pla * 2, rom_bits(3, 2)), (4, 32, 24, 8, 16))


def pla_crosspoints(n_in, n_prod, n_out):
    return (2 * n_in + n_out) * n_prod


# equality comparator: the SOP has 2^n products (all minterms), so a ROM (2^(2n) bits) loses to a PLA only for larger n
eq_products = {}
for n_ in (1, 2, 3, 4):
    ms = [(a << n_) | b for a in range(1 << n_) for b in range(1 << n_) if a == b]
    pr = D.prime_implicants(ms, [], 2 * n_)
    eq_products[n_] = (len(pr), all(sum(ch != '-' for ch in p) == 2 * n_ for p in pr))
check('n-bit equality comparator A = B: every prime implicant is a minterm (no two equal pairs are adjacent), so the SOP has 2^n products of 2n literals: n = 1..4 -> 2, 4, 8, 16', eq_products, {1: (2, True), 2: (4, True), 3: (8, True), 4: (16, True)})
check('   4-bit comparator on a PLA (8 inputs, 16 products, 1 output): (16 + 1) 16 = 272 crosspoints; as a ROM 2^8 x 1 = 256 bits;  8-bit comparator: PLA (32 + 1) 256 = 8448, ROM 2^16 = 65,536',
      (pla_crosspoints(8, 16, 1), rom_bits(8, 1), pla_crosspoints(16, 256, 1), rom_bits(16, 1)), (272, 256, 8448, 65536))

# parity needs 2^(n-1) products: the limit of a PAL output with a fixed number of product terms
par = {}
for n_ in range(2, 7):
    ms = [m for m in range(1 << n_) if bin(m).count('1') % 2]
    pr = D.prime_implicants(ms, [], n_)
    par[n_] = (len(pr), all(sum(ch != '-' for ch in p) == n_ for p in pr))
check('n-input XOR (odd parity): all prime implicants are minterms, so the minimum SOP has 2^(n-1) products: n = 2..6 -> 2, 4, 8, 16, 32', par, {2: (2, True), 3: (4, True), 4: (8, True), 5: (16, True), 6: (32, True)})
check('   a PAL output that can sum 8 product terms holds the 4-input XOR (8 products) but not the 5-input XOR (16 products)', (par[4][0] <= 8, par[5][0] <= 8), (True, False))

# ====================================================================================== 8. the static-1 hazard of the AND-OR multiplexer
print('\n== 8. A hazard in the AND-OR multiplexer')


def mux_andor(consensus=False):
    c = L.Circuit()
    s, d0, d1 = c.input('S'), c.input('D0'), c.input('D1')
    ns = c.gate('NOT', s)
    t0, t1 = c.gate('AND', d0, ns), c.gate('AND', d1, s)
    terms = [t0, t1] + ([c.gate('AND', d0, d1)] if consensus else [])
    return c, c.gate('OR', *terms)


def scan_hazards(c, y, delay=L.unit):
    """Every single-input change after which the output makes TWO OR MORE transitions (a glitch), as (old inputs, changed input, transitions)."""
    found = []
    for old in ins(3):
        for k in range(3):
            new = list(old)
            new[k] ^= 1
            o = dict(zip(('S', 'D0', 'D1'), old))
            n_ = dict(zip(('S', 'D0', 'D1'), new))
            init, trans = c.simulate(o, n_, delay)[y]
            if len(trans) >= 2:
                found.append((tuple(old), ('S', 'D0', 'D1')[k], trans))
    return found


c, y = mux_andor()
hz = scan_hazards(c, y)
check('AND-OR 2:1 MUX (unit gate delays): of the 24 single-input changes exactly ONE makes the output glitch: S falls 1 -> 0 with D0 = D1 = 1 (Y: 1 -> 0 at t = 2, back to 1 at t = 3)',
      (len(hz), hz[0][0], hz[0][1], hz[0][2]), (1, (1, 1, 1), 'S', [(2.0, 0), (3.0, 1)]))
c2, y2 = mux_andor(consensus=True)
ok = all(c2.eval(dict(zip(('S', 'D0', 'D1'), b)))[y2] == (b[2] if b[0] else b[1]) for b in ins(3))
check('adding the consensus term D0 D1 (a third AND gate, OR3) keeps the function and removes the glitch: no single-input change glitches', (ok, scan_hazards(c2, y2)), (True, []))

# how the glitch depends on the delay of the inverter that makes S' (all other gates take 1 unit)
def delay_with_inverter(dn):
    return lambda op, n: dn if op == 'NOT' else 1.0


by_dn = {dn: [(h[0], h[1]) for h in scan_hazards(c, y, delay_with_inverter(dn))] for dn in (0.0, 0.5, 1.0, 2.0, 3.0)}
check('glitch of the AND-OR MUX against the inverter delay (other gates 1 unit): none for a 0-delay inverter, and for 0.5, 1, 2, 3 units always and only the case S falling with D0 = D1 = 1',
      by_dn, {0.0: [], 0.5: [((1, 1, 1), 'S')], 1.0: [((1, 1, 1), 'S')], 2.0: [((1, 1, 1), 'S')], 3.0: [((1, 1, 1), 'S')]})
glitch_width = {dn: (lambda tr: tr[1][0] - tr[0][0])(c.simulate({'S': 1, 'D0': 1, 'D1': 1}, {'S': 0, 'D0': 1, 'D1': 1}, delay_with_inverter(dn))[y][1]) for dn in (0.5, 1.0, 2.0, 3.0)}
check('   the width of the glitch equals the inverter delay (0.5, 1, 2, 3 units)', glitch_width, {0.5: 0.5, 1.0: 1.0, 2.0: 2.0, 3.0: 3.0})

# ====================================================================================== 9. the five past-year questions of the day
print('\n== 9. The five past-year questions (solved here, compared with the official answer keys read from the key PDFs)')
KEY = {'2020 Q10': 'A', '2022 Q19': 'C', '2023 Q23': 'A', '2024 Q40': 'B', '2026 Q48': 'C'}

# 2020 Q10 (EC section): 4:1 MUX with an active-LOW enable tied to 0 (enabled); I0 = R, I1 = 0, I2 = R, I3 = 1; S1 = P, S0 = Q
F2020 = {(P, Q, R): [R, 0, R, 1][2 * P + Q] for P, Q, R in ins(3)}
opts2020 = {'A': lambda P, Q, R: (P & Q) | ((1 - Q) & R), 'B': lambda P, Q, R: P | (Q & (1 - R)),
            'C': lambda P, Q, R: (P & (1 - Q) & R) | ((1 - P) & Q), 'D': lambda P, Q, R: (1 - Q) | (P & R)}
res2020 = {k: all(f(*b) == F2020[b] for b in F2020) for k, f in opts2020.items()}
check('2020 Q10: F = MUX(S1 = P, S0 = Q; R, 0, R, 1) = P Q + Q\' R = sum m(1, 5, 6, 7); only option (A) matches', (res2020, [m for m in range(8) if F2020[((m >> 2) & 1, (m >> 1) & 1, m & 1)]]), ({'A': True, 'B': False, 'C': False, 'D': False}, [1, 5, 6, 7]))

# 2022 Q19: 2-bit MUX (4:1), A0..A3 on inputs 0..3, S1 = C, S0 = D; OUTPUT must be C xor D
opts2022 = {'A': (0, 0, 1, 1), 'B': (1, 0, 1, 0), 'C': (0, 1, 1, 0), 'D': (1, 1, 0, 0)}
res2022 = {k: all(a[2 * C_ + D_] == (C_ ^ D_) for C_ in (0, 1) for D_ in (0, 1)) for k, a in opts2022.items()}
check('2022 Q19: OUTPUT = A[2C + D] = C xor D needs (A0, A1, A2, A3) = (0, 1, 1, 0); only option (C)', res2022, {'A': False, 'B': False, 'C': True, 'D': False})

# 2023 Q23: 2:1 MUX, I0 = ground (0), I1 = P, Sel = Q
Y2023 = {(P, Q): mux(Q, 0, P) for P, Q in ins(2)}
opts2023 = {'A': lambda P, Q: P & Q, 'B': lambda P, Q: P | Q, 'C': lambda P, Q: 1 - (P & Q), 'D': lambda P, Q: 1 - (P | Q)}
res2023 = {k: all(f(*b) == Y2023[b] for b in Y2023) for k, f in opts2023.items()}
check('2023 Q23: Y = MUX(Sel = Q; I0 = 0, I1 = P) = Q P: only option (A), the AND gate', res2023, {'A': True, 'B': False, 'C': False, 'D': False})

# 2024 Q40 is solved in section 6 (res24)
check('2024 Q40: only option (B) D3\' D2 + D3\' D1\' equals B on all 15 non-zero inputs (section 6)', [k for k, v in res24.items() if v], ['B'])

# 2026 Q48: 4:1 MUX, S1 = x (MSB), S0 = z; I0 = 1, I1 = 0 (the wire hops over the vertical wire: no connection), I2 = 1 (tied to the 1 wire), I3 = y
F2026 = {(x, y, z): [1, 0, 1, y][2 * x + z] for x, y, z in ins(3)}
opts2026 = {'A': lambda x, y, z: (x & z) | y, 'B': lambda x, y, z: (x & (1 - y)) | z, 'C': lambda x, y, z: (x & y) | (1 - z), 'D': lambda x, y, z: ((1 - x) & y) | (1 - z)}
res2026 = {k: all(f(*b) == F2026[b] for b in F2026) for k, f in opts2026.items()}
check('2026 Q48: f = MUX(S1 = x, S0 = z; 1, 0, 1, y) = z\' + x y z = x y + z\'; only option (C)', res2026, {'A': False, 'B': False, 'C': True, 'D': False})
check('every past-year answer found above equals the official key', {'2020 Q10': [k for k, v in res2020.items() if v][0], '2022 Q19': [k for k, v in res2022.items() if v][0],
                                                                      '2023 Q23': [k for k, v in res2023.items() if v][0], '2024 Q40': [k for k, v in res24.items() if v][0],
                                                                      '2026 Q48': [k for k, v in res2026.items() if v][0]}, KEY)
# the mistakes the options invite
sw = {(x, y, z): [1, 0, 1, y][2 * z + x] for x, y, z in ins(3)}                # select lines taken the wrong way round (S1 = z, S0 = x)
check('2026 Q48 with S1 and S0 interchanged (S1 = z, S0 = x) the function is x\' + y z, which is NOT any of the four options', [all(f(*b) == sw[b] for b in sw) for f in opts2026.values()], [False, False, False, False])
check("   (x' + y z) is the function; verified as a truth table", all(sw[(x, y, z)] == ((1 - x) | (y & z)) for x, y, z in ins(3)), True)

# ====================================================================================== 10. worked examples and the practice problems of the note
print('\n== 10. Worked examples and practice problems (the numbers quoted in the note)')
P1 = tuple(int(m in (0, 2, 3, 6, 7)) for m in range(8))
check('P1: f = sum m(0, 2, 3, 6, 7) on a 4:1 MUX with selects (A, B): data inputs (C\', 1, 0, 1); f = B + A\'C\'',
      (mux_inputs(P1, 3, 2), all(P1[m] == (((m >> 1) & 1) | ((1 - ((m >> 2) & 1)) & (1 - (m & 1)))) for m in range(8))), (["x'", '1', '0', '1'], True))
P2 = tuple(int(m in (0, 1, 5, 7, 8, 10, 11, 15)) for m in range(16))
check("P2: F = sum m(0, 1, 5, 7, 8, 10, 11, 15) on an 8:1 MUX with selects (A, B, C): data inputs (1, 0, D, D, D', 1, 0, D); one inverter (only I4 needs D')",
      (mux_inputs(P2, 4, 3), mux_inputs(P2, 4, 3).count("x'")), (['1', '0', 'x', 'x', "x'", '1', '0', 'x'], 1))
# the worked example of the figure and of section 3.5 (F = sum m(1, 3, 4, 11, 12, 13, 14, 15)) is a different function, so the practice problem does not repeat it
P2_fig = tuple(int(m in (1, 3, 4, 11, 12, 13, 14, 15)) for m in range(16))
check("worked example of section 3.5: F = sum m(1, 3, 4, 11, 12, 13, 14, 15) on an 8:1 MUX with selects (A, B, C): data inputs (D, D, D', 0, 0, D, 1, 1)", mux_inputs(P2_fig, 4, 3), ['x', 'x', "x'", '0', '0', 'x', '1', '1'])
check('P3: a 128:1 MUX from 8:1 MUXes and one 2:1 MUX: 16 + 2 eight-to-one and 1 two-to-one = 19 multiplexers, 7 select lines (3 + 3 + 1)', (tree_count([8, 8, 2]), math.ceil(math.log2(128))), (([16, 2, 1], 19), 7))
ok = True
for code in range(8):
    ybar = [0 if k == code else 1 for k in range(8)]                  # an ACTIVE-LOW 3:8 decoder: output k is 0 only for the code k
    f_ = 1 - min(ybar[3], ybar[5], ybar[6], ybar[7])                  # NAND4 of Y3, Y5, Y6, Y7 (min of bits = AND)
    g_ = min(ybar[3], ybar[5], ybar[6])                               # AND3 of the lines NOT in T = {0, 1, 2, 4, 7}
    o_ = max(ybar[1], ybar[2])                                        # OR of two different active-low lines
    ok &= (f_ == int(code in (3, 5, 6, 7))) and (g_ == int(code in (0, 1, 2, 4, 7))) and (o_ == 1)
check('P4: with an ACTIVE-LOW 3:8 decoder, f = sum m(3, 5, 6, 7) = NAND4(Y3, Y5, Y6, Y7); g = sum m(0, 1, 2, 4, 7) = AND3(Y3, Y5, Y6) (the lines NOT in T); OR(Y1, Y2) is the constant 1', ok, True)
check('P5: priority encoder (D3 highest) for D3 D2 D1 D0 = 0110 -> A B = 10, V = 1;  1011 -> 11;  0001 -> 00 with V = 1;  0000 -> 00 with V = 0',
      [(pe4(*b)[0], pe4(*b)[1]) for b in ((0, 1, 1, 0), (1, 0, 1, 1), (0, 0, 0, 1), (0, 0, 0, 0))], [(2, 1), (3, 1), (0, 1), (0, 0)])
check('P6: ROM for a 3 x 3 multiplier 2^6 x 6 = 384 bits;  PLA with 8 inputs, 3 outputs, 12 products: (16 + 3) 12 = 228 crosspoints;  a PAL output of 4 products holds the 3-input XOR (4 products) but not the 4-input XOR (8)',
      (rom_bits(6, 6), pla_crosspoints(8, 12, 3), par[3][0] <= 4, par[4][0] <= 4), (384, 228, True, False))

# ====================================================================================== 11. the 20 conceptual questions
print('\n== 11. The 20 conceptual questions: every answer recomputed, then compared with the key of DE06_Conceptual_Questions.md')
computed = {}


def letters(d):
    return ''.join(sorted(k for k, v in d.items() if v))


# ---- Q1: selecting and routing
demux_is_decoder = all([c_.eval({**L.assign(A_, code), 'E': 1})[o] for o in outs_] == [int(k == code) for k in range(4)]
                       for c_, A_, _, outs_ in [decoder_circuit(2, enable=True)] for code in range(4))
q1 = {'A': math.ceil(math.log2(16)) == 4, 'B': math.ceil(math.log2(8)) == 8, 'C': demux_is_decoder, 'D': same == 64}
check('Q1: (A) a 16:1 MUX has 4 select lines TRUE; (B) a 1:8 DEMUX has 8 select lines FALSE (3); (C) 1:4 DEMUX with D = 1 is a 2:4 decoder TRUE; (D) MUX then DEMUX reproduces all inputs FALSE (8 of 64 cases)',
      (q1, same), ({'A': True, 'B': False, 'C': True, 'D': False}, 8))
computed[1] = letters(q1)

# ---- Q2, Q3: counting
computed[2] = tree_count([4, 4, 4])[1]
check('Q2: a 64:1 MUX from 4:1 MUXes needs 16 + 4 + 1 = 21', tree_count([4, 4, 4]), ([16, 4, 1], 21))
computed[3] = len(good)
check('Q3: with the two select pairs interchanged the 16:1 MUX of five 4:1 MUXes is right only for S3S2 = S1S0: 4 of the 16 select codes', (good, len(good)), ([0, 5, 10, 15], 4))

# ---- Q4: which data inputs make a 4:1 MUX (S1 = A, S0 = B) an A xor B xor C
opts4 = {'A': ('x', "x'", "x'", 'x'), 'B': ("x'", 'x', 'x', "x'"), 'C': ('x', 'x', "x'", "x'"), 'D': ('0', 'x', 'x', '1')}
fn4 = {k: mux_function(list(v), 3, 2) for k, v in opts4.items()}
q4 = {k: fn4[k] == xor3 for k in opts4}
what4 = {'B': fn4['B'] == tuple(1 - v for v in xor3), 'C': fn4['C'] == tuple(((m >> 2) ^ m) & 1 for m in range(8)), 'D': fn4['D'] == maj}
check('Q4: (C, C\', C\', C) = A xor B xor C (A); (C\', C, C, C\') is the EVEN parity (B); (C, C, C\', C\') = A xor C (C); (0, C, C, 1) is the majority (D)', (q4, what4), ({'A': True, 'B': False, 'C': False, 'D': False}, {'B': True, 'C': True, 'D': True}))
computed[4] = letters(q4)

# ---- Q5: functions of 3 variables with a 4:1 MUX and data inputs only 0, 1, C
computed[5] = free
check('Q5: 3^4 = 81 of the 256 functions have no residue "C\'" (each of the four data inputs is one of 0, 1, C)', (free, 3 ** 4), (81, 81))

# ---- Q6: the glitch of the AND-OR 2:1 multiplexer
hz_all = {dn: scan_hazards(c, y, delay_with_inverter(dn)) for dn in (0.5, 1.0, 2.0, 3.0)}
glitch_cases = {(h[0], h[1]) for v in hz_all.values() for h in v}
out_before_after = lambda old, k: (mux(old[0], old[1], old[2]), mux(*[old[i] ^ (i == k) for i in range(3)]))
q6 = {'A': glitch_cases == {((1, 1, 1), 'S')} and out_before_after((1, 1, 1), 0) == (1, 1),
      'B': (ok and scan_hazards(c2, y2) == []),
      'C': any(h[0][1] == 0 and h[0][2] == 0 for v in hz_all.values() for h in v),
      'D': any(h[0][1] == 1 and h[0][2] == 0 for v in hz_all.values() for h in v)}
check('Q6: (A) Y = D0 S\' + D1 S can glitch with D0 = D1 = 1 when S falls TRUE; (B) the consensus term D0 D1 removes it TRUE; (C) a glitch with D0 = D1 = 0 FALSE; (D) a glitch with D0 = 1, D1 = 0 FALSE (the output really changes)',
      q6, {'A': True, 'B': True, 'C': False, 'D': False})
computed[6] = letters(q6)

# ---- Q7: a 5:32 decoder from one 2:4 and four 3:8 decoders
ok = all(two_level(2, 3, code) == [int(k == code) for k in range(32)] for code in range(32))
computed[7] = 1 + 4
check('Q7: the 2:4 decoder on A4 A3 enables four 3:8 decoders on A2 A1 A0: 1 + 4 = 5 decoders, all 32 codes correct', (ok, 1 + 4), (True, 5))

# ---- Q8: decoder facts
maxterm_ok = True
for k in range(8):
    for code in range(8):
        x = [(code >> 2) & 1, (code >> 1) & 1, code & 1]
        lits = [x[i] if not (k >> (2 - i)) & 1 else 1 - x[i] for i in range(3)]       # maxterm M_k: x_i if bit k_i = 0 else x_i'
        maxterm_ok &= int(any(lits)) == (0 if code == k else 1)
six = [tuple(int(m not in off) for m in range(8)) for off in itertools.combinations(range(8), 2)]
nor_ok = all(all(f[code] == int(not (code == off[0] or code == off[1])) for code in range(8)) for f, off in zip(six, itertools.combinations(range(8), 2)))
c8_, A8_, _, outs8_ = decoder_circuit(3)
active_counts = [sum(c8_.eval(L.assign(A8_, code))[o] for o in outs8_) for code in range(8)]
q8 = {'A': True, 'B': maxterm_ok, 'C': nor_ok and len(six) == 28, 'D': any(n_ > 1 for n_ in active_counts)}
check('Q8: (A) outputs are minterms TRUE; (B) active-low outputs are maxterms TRUE; (C) a function with 6 minterms = one NOR2 on the active-high outputs of its 2 missing minterms TRUE (all 28); (D) two outputs active together FALSE',
      q8, {'A': True, 'B': True, 'C': True, 'D': False})
computed[8] = letters(q8)

# ---- Q9: the OR of three active-low outputs
vals9 = [max(1 - int(code == k) for k in (1, 4, 6)) for code in range(8)]
q9 = {'A': vals9 == [int(code in (1, 4, 6)) for code in range(8)], 'B': vals9 == [int(code in (0, 2, 3, 5, 7)) for code in range(8)], 'C': vals9 == [1] * 8, 'D': vals9 == [0] * 8}
check('Q9: OR(Y1\', Y4\', Y6\') of an active-low decoder is the constant 1 (the three minterms are mutually exclusive); only (C)', q9, {'A': False, 'B': False, 'C': True, 'D': False})
computed[9] = letters(q9)

# ---- Q10, Q11: the 74138-type decoder
computed[10] = 64 - low_any
check('Q10: 56 of the 64 combinations of (G1, G2A, G2B, C, B, A) leave all eight outputs high', 64 - low_any, 56)
computed[11] = inv4
check('Q11: four 74138-type chips for 32 lines need exactly 1 external inverter (24 lines: none)', (inv4, inv3), (1, 0))

# ---- Q12, Q13: the OR-gate encoder with two lines active
computed[12] = res2[(3, 5)]
check('Q12: D3 and D5 active: 011 OR 101 = 111 = 7', res2[(3, 5)], 7)
computed[13] = len(bad_pairs)
check('Q13: of the 28 two-line patterns, 9 give a code that is neither line (19 give the higher line)', (len(bad_pairs), sum(1 for (i, j), o in res2.items() if o == j)), (9, 19))

# ---- Q14: B of the priority encoder with D3 highest (A B = 11, 10, 01, 00 for D3, D2, D1, D0)
opts14 = {'A': lambda d3, d2, d1, d0: d3 | d1, 'B': lambda d3, d2, d1, d0: d3 | ((1 - d2) & d1), 'C': lambda d3, d2, d1, d0: (1 - d3) & (1 - d2) & d1, 'D': lambda d3, d2, d1, d0: d3 | d2}
spec14 = {b: pe4(*b)[0] & 1 for b in ins(4) if any(b)}
q14 = {k: all(f(*b) == spec14[b] for b in spec14) for k, f in opts14.items()}
check('Q14: B = D3 + D2\' D1 (only option B); (A) D3 + D1 fails for D2 D1 = 11, (C) fails for D3 = 1, (D) is the expression of A', q14, {'A': False, 'B': True, 'C': False, 'D': False})
computed[14] = letters(q14)

# ---- Q15: a 256-input priority encoder as a tree of 4-to-2 encoders
computed[15] = tree_count([4, 4, 4, 4])[1]
check('Q15: 256 inputs with 4-to-2 priority encoders: 64 + 16 + 4 + 1 = 85', tree_count([4, 4, 4, 4]), ([64, 16, 4, 1], 85))

# ---- Q16: the 74148-type priority encoder
all_in = list(ins(8))
q16 = {'A': all(hc148(1, i_) == (1, 1, 1, 1, 1) for i_ in all_in),
       'B': all((hc148(0, i_)[3] == 0) == (0 in i_) for i_ in all_in),
       'C': all((hc148(ei, i_)[4] == 0) == (ei == 0 and 0 not in i_) for ei in (0, 1) for i_ in all_in),
       'D': hc148(0, (0, 1, 1, 1, 1, 1, 1, 1))[:3] != hc148(0, (1,) * 8)[:3]}
check('Q16: (A) EI = H forces every output H TRUE; (B) GS = L iff some input is active TRUE; (C) EO = L only for EI = L and no input TRUE; (D) the code alone tells "input 0" from "no input" FALSE', q16, {'A': True, 'B': True, 'C': True, 'D': False})
computed[16] = letters(q16)

# ---- Q17, Q18: ROM and comparator
computed[17] = rom_bits(8, 8)
check('Q17: a 4 x 4 multiplier ROM has 2^8 words of 8 bits = 2048 bits', rom_bits(8, 8), 2048)
computed[18] = eq_products[4][0]
check('Q18: the 4-bit equality comparator needs 16 product terms (every prime implicant is a minterm)', eq_products[4], (16, True))

# ---- Q19: ROM, PLA, PAL
share = sum(1 for p_ in P_pla if sum(1 for fn in (comp(F1), F2) if all(fn[m] for m in range(8) if D.covers(p_, m, 3))) == 2)
q19 = {'A': True, 'B': True, 'C': share >= 1, 'D': par[5][0] <= 8}
check('Q19: (A) ROM = fixed AND plane + programmable OR plane TRUE; (B) PAL = programmable AND + fixed OR TRUE; (C) a PLA shares product terms (AB and AC are used by both outputs of the example) TRUE; (D) an 8-product PAL output holds the 5-input XOR FALSE (16 products)',
      (q19, share), ({'A': True, 'B': True, 'C': True, 'D': False}, 2))
computed[19] = letters(q19)

# ---- Q20: 2026 Q48 with S1 and S0 interchanged
opts20 = {'A': lambda x, y, z: (x & y) | (1 - z), 'B': lambda x, y, z: (1 - x) | (y & z), 'C': lambda x, y, z: (x & z) | y, 'D': lambda x, y, z: ((1 - x) & y) | (1 - z)}
q20 = {k: all(f(*b) == sw[b] for b in sw) for k, f in opts20.items()}
check('Q20: with S1 = z and S0 = x (interchanged) f = x\' + y z (option B); option (A) is the answer of the real question', q20, {'A': False, 'B': True, 'C': False, 'D': False})
computed[20] = letters(q20)

# ---- the markdown file: the answer key and the "Answer:" lines of the solutions must equal the answers computed above
here = os.path.dirname(os.path.abspath(__file__))
qtext = open(os.path.join(here, '..', 'DE06_Conceptual_Questions.md'), encoding='utf-8').read()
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
check('the answer key of DE06_Conceptual_Questions.md has 20 rows', sorted(key), list(range(1, 21)))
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

print('\nall DE6 checks passed')
