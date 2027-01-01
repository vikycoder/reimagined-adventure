"""Re-checks every number in DE04_Static_CMOS_Logic.md and DE04_Conceptual_Questions.md.

Run:  python3 verify_de04.py

Everything is computed from first principles with cmos_lib.py (standard library only):
  * a square-law MOSFET model (no channel-length modulation) and an inverter solver: the transfer curve, the switching threshold,
    the regions of both devices along the curve, the unity-gain points and the noise margins;
  * a switch-level simulator for transistor networks (logic 0, 1, high-impedance Z, contention X and degraded levels 1w, 0w);
  * a series/parallel gate generator, used to test the pull-up / pull-down duality on every read-once network of up to 4 variables;
  * numerical integration (RK4) for the pass-transistor levels, the energy drawn from the supply and the propagation delay.
The nine past-year questions (2019 Q13-Q15, Q40 and Q53, 2022 Q18, Q20 and Q28, 2026 Q20) are solved here and compared with the official keys.
"""
import itertools
import math
import os
import re

import cmos_lib as C


def check(name, got, want):
    assert got == want, f'{name}: got {got!r}, expected {want!r}'
    print(f'ok  {name:<100} {got!r}')


def close(name, got, want, tol=1e-6):
    assert abs(got - want) <= tol, f'{name}: got {got!r}, expected {want!r}'
    print(f'ok  {name:<100} {got:.6g}')


# ====================================================================================== 1. a MOSFET as a switch
print('== 1. A MOSFET as a switch: which level does each device pass?  (switch-level simulation)')
n_pass = C.Net().nmos('G', 'IN', 'OUT')
p_pass = C.Net().pmos('G', 'IN', 'OUT')
tgate = C.Net().nmos('G', 'IN', 'OUT').pmos('GB', 'IN', 'OUT')

check('nMOS pass: gate 0 -> OUT floats whatever IN is', {x: C.solve(n_pass, {'G': 0, 'IN': x}, 'OUT') for x in (0, 1)}, {0: 'Z', 1: 'Z'})
check('nMOS pass: gate 1 -> a strong 0 and a WEAK 1', {x: C.solve(n_pass, {'G': 1, 'IN': x}, 'OUT') for x in (0, 1)}, {0: '0', 1: '1w'})
check('pMOS pass: gate 1 -> OUT floats whatever IN is', {x: C.solve(p_pass, {'G': 1, 'IN': x}, 'OUT') for x in (0, 1)}, {0: 'Z', 1: 'Z'})
check('pMOS pass: gate 0 -> a WEAK 0 and a strong 1', {x: C.solve(p_pass, {'G': 0, 'IN': x}, 'OUT') for x in (0, 1)}, {0: '0w', 1: '1'})
check('transmission gate on (G = 1, GB = 0): strong 0 and strong 1', {x: C.solve(tgate, {'G': 1, 'GB': 0, 'IN': x}, 'OUT') for x in (0, 1)}, {0: '0', 1: '1'})
check('transmission gate off (G = 0, GB = 1): OUT floats', {x: C.solve(tgate, {'G': 0, 'GB': 1, 'IN': x}, 'OUT') for x in (0, 1)}, {0: 'Z', 1: 'Z'})

# the analogue behind '1w' and '0w': a square-law pass device charging or discharging a capacitor (k/C = 1, VDD = 5 V, |VT| = 1 V)
VDD, VT = 5.0, 1.0
k_over_c = 1.0
a = k_over_c / 2.0
traj = C.rk4(lambda t, v: C.i_n(VDD - v, VDD - v, k_over_c, VT), 0.0, 200.0, 40000)
t_e, v_e = traj[-1]
close('nMOS passing a 1 (gate and input at 5 V): V(t) = 4 - 1/(1/4 + (k/2C) t) at t = 200 s', v_e, 4.0 - 1.0 / (0.25 + a * t_e), 1e-6)
check('   ... and the output stays BELOW VDD - VTn = 4 V (it only approaches it)', v_e < 4.0 and 4.0 - v_e < 0.011, True)
traj = C.rk4(lambda t, v: -C.i_p(v, v, k_over_c, VT), VDD, 200.0, 40000)
t_e, v_e = traj[-1]
close('pMOS passing a 0 (gate and input at 0 V): V(t) = 1 + 1/(1/4 + (k/2C) t)', v_e, 1.0 + 1.0 / (0.25 + a * t_e), 1e-6)
check('   ... and the output stays ABOVE |VTp| = 1 V', v_e > 1.0 and v_e - 1.0 < 0.011, True)
traj = C.rk4(lambda t, v: -C.i_n(VDD, v, k_over_c, VT), VDD, 40.0, 40000)
check('nMOS passing a 0 (gate at 5 V, input at 0 V): the output reaches 0 V (exponentially, in the triode region)', traj[-1][1] < 1e-6, True)

# ====================================================================================== 2. static complementary gates
print('\n== 2. Static complementary gates: pull-down network = expression, pull-up network = its dual')
GATES = {
    'INV':        ('A',                                       lambda v: 1 - v['A'], 2),
    'NAND2':      (('S', 'A', 'B'),                           lambda v: 1 - (v['A'] & v['B']), 4),
    'NAND3':      (('S', 'A', 'B', 'C'),                      lambda v: 1 - (v['A'] & v['B'] & v['C']), 6),
    'NAND4':      (('S', 'A', 'B', 'C', 'D'),                 lambda v: 1 - (v['A'] & v['B'] & v['C'] & v['D']), 8),
    'NOR2':       (('P', 'A', 'B'),                           lambda v: 1 - (v['A'] | v['B']), 4),
    'NOR3':       (('P', 'A', 'B', 'C'),                      lambda v: 1 - (v['A'] | v['B'] | v['C']), 6),
    'AOI21':      (('P', ('S', 'A', 'B'), 'C'),               lambda v: 1 - ((v['A'] & v['B']) | v['C']), 6),
    'OAI21':      (('S', ('P', 'A', 'B'), 'C'),               lambda v: 1 - ((v['A'] | v['B']) & v['C']), 6),
    'AOI22':      (('P', ('S', 'A', 'B'), ('S', 'C', 'D')),   lambda v: 1 - ((v['A'] & v['B']) | (v['C'] & v['D'])), 8),
    'OAI22':      (('S', ('P', 'A', 'B'), ('P', 'C', 'D')),   lambda v: 1 - ((v['A'] | v['B']) & (v['C'] | v['D'])), 8),
    'D+A(B+C)':   (('P', 'D', ('S', 'A', ('P', 'B', 'C'))),   lambda v: 1 - (v['D'] | (v['A'] & (v['B'] | v['C']))), 8),
    'A+BC+DE':    (('P', 'A', ('S', 'B', 'C'), ('S', 'D', 'E')), lambda v: 1 - (v['A'] | (v['B'] & v['C']) | (v['D'] & v['E'])), 10),
}


def all_inputs(names):
    for bits in itertools.product((0, 1), repeat=len(names)):
        yield dict(zip(names, bits))


for gname, (pdn, fn, count) in GATES.items():
    names = sorted(set(C.leaves(pdn)))
    net = C.build_static_gate(pdn)
    exactly_one, strong, matches = True, True, True
    for v in all_inputs(names):
        f_pdn = C.conduction(pdn, v)                                              # nMOS network: conducts when the inputs are 1
        f_pun = C.conduction(C.dual(pdn), {x: 1 - b for x, b in v.items()})       # pMOS network: conducts when the inputs are 0
        exactly_one &= (f_pdn + f_pun == 1)
        state = C.solve(net, v, 'OUT')
        strong &= state in ('0', '1')
        matches &= (state == str(fn(v)))
    check(f'{gname:<9} transistors = 2 x literals = {count}; exactly one network conducts; output always a strong 0/1; function matches',
          (net.count(), exactly_one, strong, matches, net.count() == 2 * len(C.leaves(pdn))), (count, True, True, True, True))

# the duality theorem, exhaustively: every read-once series/parallel pull-down network on 2, 3 and 4 variables


def set_partitions(items):
    items = list(items)
    if not items:
        yield []
        return
    first, rest = items[0], items[1:]
    for part in set_partitions(rest):
        for i in range(len(part)):
            yield part[:i] + [[first] + part[i]] + part[i + 1:]
        yield [[first]] + part


def formulas(vs):
    vs = tuple(vs)
    if len(vs) == 1:
        return [vs[0]]
    out = set()
    for part in set_partitions(vs):
        if len(part) < 2:
            continue
        options = [formulas(b) for b in part]
        for op in ('S', 'P'):
            for kids in itertools.product(*options):
                if any((not isinstance(kk, str)) and kk[0] == op for kk in kids):
                    continue                                # a series node inside a series node is just a longer series
                out.add((op,) + tuple(sorted(kids, key=repr)))
    return sorted(out, key=repr)


def negative_unate(fn, names):
    """True when raising any single input from 0 to 1 never raises the output."""
    for v in all_inputs(names):
        for x in names:
            if v[x] == 0:
                w = dict(v)
                w[x] = 1
                if fn(w) > fn(v):
                    return False
    return True


counts, ok_all = {}, True
for n in (2, 3, 4):
    names = 'ABCD'[:n]
    fs = formulas(names)
    counts[n] = len(fs)
    for pdn in fs:
        net = C.build_static_gate(pdn)
        assert net.count() == 2 * n
        fn_cache = {}
        for v in all_inputs(names):
            f_pdn = C.conduction(pdn, v)
            f_pun = C.conduction(C.dual(pdn), {x: 1 - b for x, b in v.items()})
            state = C.solve(net, v, 'OUT')
            ok_all &= (f_pdn + f_pun == 1) and state == str(1 - f_pdn)
            fn_cache[tuple(v[x] for x in names)] = 1 - f_pdn
        ok_all &= negative_unate(lambda w: fn_cache[tuple(w[x] for x in names)], list(names))
check('read-once series/parallel networks on 2, 3, 4 variables (all of them)', counts, {2: 2, 3: 8, 4: 52})
check('   each: exactly one network conducts, output a strong level, 2n transistors, output negative unate', ok_all, True)

# a single stage can only invert: truth tables of candidate functions
cands = {
    'A.B':       lambda v: v['A'] & v['B'],
    '(A.B)\'':   lambda v: 1 - (v['A'] & v['B']),
    '(A+BC)\'':  lambda v: 1 - (v['A'] | (v['B'] & v['C'])),
    'A xor B':   lambda v: v['A'] ^ v['B'],
    '(ABC)\'':   lambda v: 1 - (v['A'] & v['B'] & v['C']),
    'A+B':       lambda v: v['A'] | v['B'],
    'A\'':       lambda v: 1 - v['A'],
}
single = {nm: negative_unate(f, sorted({'A', 'B', 'C'} if 'C' in nm else {'A', 'B'})) for nm, f in cands.items()}
check('which functions are negative unate (the only ones a single static stage with true inputs can realise)', single,
      {'A.B': False, '(A.B)\'': True, '(A+BC)\'': True, 'A xor B': False, '(ABC)\'': True, 'A+B': False, 'A\'': True})

# AND, OR and a multiplexer need extra stages: transistor counts
inv = lambda src, dst, tag='': C.Net().pmos(src, 'VDD', dst).nmos(src, dst, 'GND')
nand2 = C.build_static_gate(('S', 'A', 'B'), out='X')
and2 = nand2.merge(inv('X', 'OUT'))
check('AND2 = NAND2 + inverter = 6 transistors, function AND', (and2.count(), [C.evaluate(and2, v, ['X'], 'OUT') for v in all_inputs('AB')]), (6, ['0', '0', '0', '1']))
nor2 = C.build_static_gate(('P', 'A', 'B'), out='X')
or2 = nor2.merge(inv('X', 'OUT'))
check('OR2 = NOR2 + inverter = 6 transistors, function OR', (or2.count(), [C.evaluate(or2, v, ['X'], 'OUT') for v in all_inputs('AB')]), (6, ['0', '1', '1', '1']))
aoi22 = C.build_static_gate(('P', ('S', 'A', 'B'), ('S', 'C', 'D')), out='X')
andor = aoi22.merge(inv('X', 'OUT'))
check('AB + CD = AOI22 + inverter = 10 transistors, function AB + CD', (andor.count(), all(C.evaluate(andor, v, ['X'], 'OUT') == str((v['A'] & v['B']) | (v['C'] & v['D'])) for v in all_inputs('ABCD'))), (10, True))
# static CMOS 2:1 multiplexer Y = S'A + SB: AOI22(A, S', B, S) + output inverter + inverter for S'
mux_static = C.Net()
mux_static.merge(inv('S', 'Sn'))
mux_static.merge(C.build_static_gate(('P', ('S', 'A', 'Sn'), ('S', 'B', 'S')), out='M', tag='g'))
mux_static.merge(inv('M', 'Y'))
check('static CMOS 2:1 MUX = AOI22 + 2 inverters = 12 transistors, Y = S\'A + SB',
      (mux_static.count(), all(C.evaluate(mux_static, v, ['Sn', 'M'], 'Y') == str(v['B'] if v['S'] else v['A']) for v in all_inputs('ABS'))), (12, True))

# ====================================================================================== 3. equal-drive sizing and delay
print('\n== 3. Sizing a gate so that its worst-case drive equals the reference inverter')
RN, RP = 1.0, 2.0          # resistance of a W/L = 1 device: pMOS twice the nMOS (mu_n = 2 mu_p)
ref_n, ref_p = 1, 2        # reference inverter: nMOS W/L = 1, pMOS W/L = 2, so R = 1 on both sides
check('reference inverter: pull-down R = pull-up R = 1', (RN / ref_n, RP / ref_p), (1.0, 1.0))

pdn = ('P', 'D', ('S', 'A', ('P', 'B', 'C')))                      # F = (D + A(B + C))'
wn = {'D': 1, 'A': 2, 'B': 2, 'C': 2}
wp = {'D': 4, 'A': 4, 'B': 8, 'C': 8}
check('F = (D + A(B+C))\': minimal conducting paths of the PDN', sorted(tuple(sorted(x)) for x in C.min_paths(pdn)), [('A', 'B'), ('A', 'C'), ('D',)])
check('   minimal conducting paths of the PUN (dual)', sorted(tuple(sorted(x)) for x in C.min_paths(C.dual(pdn))), [('A', 'D'), ('B', 'C', 'D')])
check('   worst-case pull-down R with widths D=1, A=2, B=2, C=2 (recursion and path enumeration)', (C.worst_resistance(pdn, wn, RN), C.worst_resistance_by_paths(pdn, wn, RN)), (1.0, 1.0))
check('   worst-case pull-up R with widths D=4, A=4, B=8, C=8 (recursion and path enumeration)', (C.worst_resistance(C.dual(pdn), wp, RP), C.worst_resistance_by_paths(C.dual(pdn), wp, RP)), (1.0, 1.0))
check('   total W/L of the 8 transistors (nMOS 7 + pMOS 24)', (sum(wn.values()), sum(wp.values()), sum(wn.values()) + sum(wp.values())), (7, 24, 31))
unit = {'D': 1, 'A': 1, 'B': 1, 'C': 1}
check('   with every device W/L = 1 the worst pull-down R would be 2 and the worst pull-up R 6',
      (C.worst_resistance(pdn, unit, RN), C.worst_resistance(C.dual(pdn), unit, RP)), (2.0, 6.0))

print('\n   NAND and NOR of n inputs with equal drive (nMOS W/L, pMOS W/L, total W/L):')
for n in (2, 3, 4):
    names = 'ABCD'[:n]
    nand = ('S',) + tuple(names)
    nor = ('P',) + tuple(names)
    # NAND: nMOS in series -> W/L = n each; pMOS in parallel -> worst case one device on -> W/L = 2
    wn_nand, wp_nand = {x: n for x in names}, {x: 2 for x in names}
    # NOR: nMOS in parallel -> W/L = 1; pMOS in series -> W/L = 2n
    wn_nor, wp_nor = {x: 1 for x in names}, {x: 2 * n for x in names}
    assert C.worst_resistance(nand, wn_nand, RN) == 1.0 and C.worst_resistance(C.dual(nand), wp_nand, RP) == 1.0
    assert C.worst_resistance(nor, wn_nor, RN) == 1.0 and C.worst_resistance(C.dual(nor), wp_nor, RP) == 1.0
    tot_nand = sum(wn_nand.values()) + sum(wp_nand.values())
    tot_nor = sum(wn_nor.values()) + sum(wp_nor.values())
    print(f'   n = {n}:  NAND  n-MOS {n}, p-MOS 2, total {tot_nand:>2}      NOR  n-MOS 1, p-MOS {2 * n}, total {tot_nor:>2}')
    if n == 3:
        check('NAND3 total W/L for equal drive', tot_nand, 15)
        check('NOR3 total W/L for equal drive', tot_nor, 21)
        check('NOR3 needs this much more total W/L than NAND3', tot_nor - tot_nand, 6)
n3 = ('S', 'A', 'B', 'C')
o3 = ('P', 'A', 'B', 'C')
ones = {'A': 1, 'B': 1, 'C': 1}
d_nand3 = max(C.worst_resistance(n3, ones, RN), C.worst_resistance(C.dual(n3), ones, RP))
d_nor3 = max(C.worst_resistance(o3, ones, RN), C.worst_resistance(C.dual(o3), ones, RP))
check('all devices W/L = 1: worst pull-down / pull-up R of NAND3 (3 series nMOS, 1 pMOS) and NOR3 (1 nMOS, 3 series pMOS)',
      ((C.worst_resistance(n3, ones, RN), C.worst_resistance(C.dual(n3), ones, RP)), (C.worst_resistance(o3, ones, RN), C.worst_resistance(C.dual(o3), ones, RP))), ((3.0, 2.0), (1.0, 6.0)))
check('   worst-case delay ratio NOR3 / NAND3 (delay ~ 0.69 R C, same load)', d_nor3 / d_nand3, 2.0)

print('\n   NAND2 and NOR2 delay depends on the input pattern (all devices W/L = 1, R = 1 for nMOS, 2 for pMOS):')
two = {'A': 1, 'B': 1}
nand2n, nor2n = ('S', 'A', 'B'), ('P', 'A', 'B')
check('NAND2 pull-up R: both pMOS on / one pMOS on', (C.best_resistance(C.dual(nand2n), two, RP), C.worst_resistance(C.dual(nand2n), two, RP)), (1.0, 2.0))
check('NOR2  pull-down R: both nMOS on / one nMOS on', (C.best_resistance(nor2n, two, RN), C.worst_resistance(nor2n, two, RN)), (0.5, 1.0))
check('NAND2 pull-down R (always both nMOS in series)', (C.best_resistance(nand2n, two, RN), C.worst_resistance(nand2n, two, RN)), (2.0, 2.0))
check('NOR2  pull-up R (always both pMOS in series)', (C.best_resistance(C.dual(nor2n), two, RP), C.worst_resistance(C.dual(nor2n), two, RP)), (4.0, 4.0))

# ====================================================================================== 4. the inverter transfer curve
print('\n== 4. The CMOS inverter: transfer curve, regions, switching threshold, unity-gain points, noise margins (square law)')
P5 = dict(vdd=5.0, kn=1.0, kp=1.0, vtn=1.0, vtp_abs=1.0)
vm5 = C.v_m(**P5)
close('V_M of the symmetric inverter (VDD = 5, VT = +-1, kn = kp) = VDD / 2', vm5, 2.5, 1e-12)
close('   ... from the transfer curve itself (vout = vin)', C.v_m_numeric(**P5), 2.5, 1e-9)

print('\n   V_M: closed form  (VTn + r (VDD - |VTp|)) / (1 + r), r = sqrt(kp/kn)   against the transfer curve')
for vdd, kn, kp, vtn, vtp in [(5, 1, 1, 1, 1), (5, 1, 4, 1, 1), (5, 1, 0.25, 1, 1), (5, 4, 1, 1, 1), (5, 9, 1, 1, 1), (3.3, 1, 4, 0.6, 0.9), (3.3, 1, 1, 0.6, 0.9), (1.8, 1, 2, 0.4, 0.5), (4, 300, 200, 1, 1)]:
    p = dict(vdd=vdd, kn=kn, kp=kp, vtn=vtn, vtp_abs=vtp)
    closed, num = C.v_m(**p), C.v_m_numeric(**p)
    assert abs(closed - num) < 1e-9, (p, closed, num)
    print(f'   VDD={vdd:<4} kn={kn:<4} kp={kp:<5} VTn={vtn:<4} |VTp|={vtp:<4}  V_M = {closed:.6f} V   (curve: {num:.6f})')
close('Q4: VDD = 3.3, VTn = 0.6, VTp = -0.9, kp = 4 kn  ->  V_M', C.v_m(3.3, 1, 4, 0.6, 0.9), 1.8, 1e-12)
close('Q9: VDD = 5, VT = +-1, kn = 9 kp, input tied to output  ->  V_O = V_M', C.v_m(5, 9, 1, 1, 1), 1.75, 1e-12)

# the regions along the curve (symmetric inverter)


def regions_at(vin, **p):
    vo = C.vout_of(vin, **p)
    return (C.region_n(vin, vo, p['vtn']), C.region_p(p['vdd'] - vin, p['vdd'] - vo, p['vtp_abs']))


runs, last = [], None
for j in range(500):
    vin = 0.005 + 0.01 * j
    rg = regions_at(vin, **P5)
    if rg != last:
        runs.append([rg, vin, vin])
        last = rg
    else:
        runs[-1][2] = vin
print('   regions along the sweep Vin = 0 ... 5 V (symmetric inverter):')
for rg, v0, v1 in runs:
    print(f'      Vin {v0:5.3f} .. {v1:5.3f}   nMOS {rg[0]:<10} pMOS {rg[1]}')
check('the sequence of (nMOS, pMOS) regions', [r[0] for r in runs], [('cutoff', 'triode'), ('saturation', 'triode'), ('triode', 'saturation'), ('triode', 'cutoff')])
check('   boundaries of the four visible regions: Vin = 1, V_M = 2.5, VDD - |VTp| = 4',
      [round(runs[i][2] + 0.005, 3) for i in range(3)], [1.0, 2.5, 4.0])
# at Vin = V_M the curve is vertical (lambda = 0): every output from V_M - VTn to V_M + |VTp| satisfies In = Ip with both devices saturated
seg = [vm5 - 1.0 + 2.0 * t / 20 for t in range(21)]
ok_seg = all(abs(C.i_n(vm5, vo, 1, 1) - C.i_p(5 - vm5, 5 - vo, 1, 1)) < 1e-12 and C.region_n(vm5, vo, 1) == 'saturation' and C.region_p(5 - vm5, 5 - vo, 1).startswith('sat') for vo in seg[1:-1])
check('at Vin = V_M both devices are saturated for every Vout from 1.5 V to 3.5 V (the vertical segment)', ok_seg, True)
just_below, just_above = C.vout_of(vm5 - 1e-11, **P5), C.vout_of(vm5 + 1e-11, **P5)   # the curve is vertical at V_M, so the offset must be tiny
close('   output just below V_M (top of the vertical segment)', just_below, 3.5, 1e-4)
close('   output just above V_M (bottom of the vertical segment)', just_above, 1.5, 1e-4)
check('rail levels: Vout(0) = VDD and Vout(VDD) = 0', (C.vout_of(0.0, **P5), round(C.vout_of(5.0, **P5), 9)), (5.0, 0.0))
check('region at Vin = 0 (steady state): nMOS cutoff, pMOS triode with VSD = 0', regions_at(0.0, **P5), ('cutoff', 'triode'))
check('region at Vin = VDD (steady state): pMOS cutoff, nMOS triode with VDS = 0', regions_at(5.0, **P5), ('triode', 'cutoff'))

# supply current is largest at V_M
sweep = [(j / 1000.0, C.supply_current(j / 1000.0, **P5)) for j in range(5001)]
imax = max(c for _, c in sweep)
v_at_imax = [v for v, c in sweep if abs(c - imax) < 1e-9]
check('supply current: zero at Vin = 0 and Vin = VDD, maximum (kn/2)(V_M - VTn)^2 = 1.125 at V_M',
      (round(sweep[0][1], 12), round(sweep[-1][1], 12), round(imax, 9), min(v_at_imax) <= vm5 + 1e-3 and max(v_at_imax) >= vm5 - 1e-3), (0.0, 0.0, 1.125, True))

print('\n   unity-gain points and noise margins (VOH = VDD, VOL = 0):')
vil5, vih5 = C.unity_gain_points(**P5)
close('V_IL of the symmetric inverter (VDD = 5, VT = 1)', vil5, 2.125, 1e-6)
close('V_IH of the symmetric inverter', vih5, 2.875, 1e-6)
close('   closed form V_IL = (3 VDD + 2 VT)/8', vil5, (3 * 5 + 2 * 1) / 8, 1e-6)
close('   closed form V_IH = (5 VDD - 2 VT)/8', vih5, (5 * 5 - 2 * 1) / 8, 1e-6)
close('   NM_L = V_IL - V_OL', vil5 - 0.0, 2.125, 1e-6)
close('   NM_H = V_OH - V_IH', 5.0 - vih5, 2.125, 1e-6)
close('   the output at V_IL is V_IL + VDD/2', C.vout_of(vil5, **P5), vil5 + 2.5, 1e-6)
close('   the gain dVout/dVin at V_IL', C.gain(vil5, **P5), -1.0, 1e-5)
close('   the gain dVout/dVin at V_IH', C.gain(vih5, **P5), -1.0, 1e-5)
check('   the gain magnitude just beside V_M is huge (the curve is vertical there when lambda = 0): |gain| > 1000 at V_M + 1e-8', abs(C.gain(vm5 + 1e-8, h=1e-10, **P5)) > 1000, True)
for vdd, vt in [(5, 1), (3.3, 0.7), (1.8, 0.4), (3, 0.5)]:
    p = dict(vdd=vdd, kn=2.0, kp=2.0, vtn=vt, vtp_abs=vt)
    vil, vih = C.unity_gain_points(**p)
    assert abs(vil - (3 * vdd + 2 * vt) / 8) < 1e-6 and abs(vih - (5 * vdd - 2 * vt) / 8) < 1e-6 and abs((vdd - vih) - vil) < 1e-6, p
check('symmetric closed forms V_IL = (3VDD + 2VT)/8 = NM_L = NM_H hold for four (VDD, VT) pairs', True, True)
# general low-input unity-gain formula  V_IL = (2 Vout + r' VTn - VDD - |VTp|) / (1 + r'),  r' = kn/kp
ok_gen = True
for kn, kp, vtn, vtp in [(1, 1, 1, 1), (1, 4, 1, 1), (4, 1, 1, 1), (1, 2, 0.6, 0.9), (3, 1, 0.5, 0.7)]:
    p = dict(vdd=5.0, kn=kn, kp=kp, vtn=vtn, vtp_abs=vtp)
    vil, vih = C.unity_gain_points(**p)
    vo = C.vout_of(vil, **p)
    rr = kn / kp
    ok_gen &= abs(vil - (2 * vo + rr * vtn - 5.0 - vtp) / (1 + rr)) < 1e-6
check('general formula V_IL = (2 Vout + (kn/kp) VTn - VDD - |VTp|)/(1 + kn/kp) matches the numerical unity-gain point (5 cases)', ok_gen, True)

print('\n   noise margins against the strength ratio kp/kn (VDD = 5, VT = +-1, kn = 1):')
rows = []
for ratio in (0.25, 0.5, 1.0, 2.0, 4.0):
    p = dict(vdd=5.0, kn=1.0, kp=ratio, vtn=1.0, vtp_abs=1.0)
    nm = C.noise_margins(**p)
    rows.append((ratio, nm))
    print(f'   kp/kn = {ratio:<5}  V_M = {nm["VM"]:.3f}   V_IL = {nm["VIL"]:.3f}   V_IH = {nm["VIH"]:.3f}   NM_L = {nm["NML"]:.3f}   NM_H = {nm["NMH"]:.3f}')
check('as kp/kn rises: V_M, V_IL, V_IH and NM_L all rise, NM_H falls (strictly)',
      (all(rows[i][1]['VM'] < rows[i + 1][1]['VM'] for i in range(4)), all(rows[i][1]['VIL'] < rows[i + 1][1]['VIL'] for i in range(4)),
       all(rows[i][1]['VIH'] < rows[i + 1][1]['VIH'] for i in range(4)), all(rows[i][1]['NML'] < rows[i + 1][1]['NML'] for i in range(4)),
       all(rows[i][1]['NMH'] > rows[i + 1][1]['NMH'] for i in range(4))), (True,) * 5)
check('NM_L = NM_H only at kp/kn = 1 among these five ratios', [abs(nm['NML'] - nm['NMH']) < 1e-6 for _, nm in rows], [False, False, True, False, False])
check('the NM table is mirror symmetric: kp/kn = r and 1/r swap NM_L and NM_H', all(abs(rows[i][1]['NML'] - rows[4 - i][1]['NMH']) < 1e-6 for i in range(5)), True)

# ---- 2019 Q13 and the other changes of the inverter
print('\n   2019 Q13: a symmetric inverter whose pMOS is widened (kp = 2 kn), and other single changes:')
base = C.noise_margins(**P5)
wide_p = C.noise_margins(vdd=5.0, kn=1.0, kp=2.0, vtn=1.0, vtp_abs=1.0)
wide_n = C.noise_margins(vdd=5.0, kn=2.0, kp=1.0, vtn=1.0, vtp_abs=1.0)
check('2019 Q13: widen the pMOS -> NM_L increases and NM_H decreases (option A)', (wide_p['NML'] > base['NML'], wide_p['NMH'] < base['NMH']), (True, True))
check('   widen the nMOS instead -> NM_L decreases and NM_H increases', (wide_n['NML'] < base['NML'], wide_n['NMH'] > base['NMH']), (True, True))
both = C.noise_margins(vdd=5.0, kn=2.0, kp=2.0, vtn=1.0, vtp_abs=1.0)
check('   widen both transistors by the same factor -> V_M, NM_L, NM_H unchanged', all(abs(both[x] - base[x]) < 1e-6 for x in ('VM', 'VIL', 'VIH', 'NML', 'NMH')), True)
print(f'   (base: V_M {base["VM"]:.3f}, NM_L {base["NML"]:.3f}, NM_H {base["NMH"]:.3f};  kp=2kn: {wide_p["VM"]:.3f}, {wide_p["NML"]:.3f}, {wide_p["NMH"]:.3f};  kn=2kp: {wide_n["VM"]:.3f}, {wide_n["NML"]:.3f}, {wide_n["NMH"]:.3f})')

# ---- 2022 Q18
print('\n   2022 Q18: VDD = 4 V, pMOS (W/L)=5, mu_p=40, VTp=-1; nMOS (W/L)=1, mu_n=300, VTn=1; gates tied to the output (same Cox)')
kn18, kp18 = 300.0 * 1.0, 40.0 * 5.0
f18 = lambda vo: C.i_n(vo, vo, kn18, 1.0) - C.i_p(4.0 - vo, 4.0 - vo, kp18, 1.0)      # gate = drain = vo for both devices
lo, hi = 1.0, 3.0
for _ in range(200):
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if f18(mid) < 0 else (lo, mid)
vo18 = (lo + hi) / 2
close('V_O from 300 (V_O - 1)^2 = 200 (3 - V_O)^2 (bisection)', vo18, 1.898979, 1e-5)
close('   closed form (3 + sqrt(1.5)) / (1 + sqrt(1.5))', vo18, (3 + math.sqrt(1.5)) / (1 + math.sqrt(1.5)), 1e-9)
close('   the switching threshold V_M of the same inverter (kp/kn = 2/3)', C.v_m(4.0, kn18, kp18, 1.0, 1.0), vo18, 1e-9)
check('   both devices are saturated at this point (gate-drain connected)', (C.region_n(vo18, vo18, 1.0), C.region_p(4 - vo18, 4 - vo18, 1.0)), ('saturation', 'saturation'))
check('   V_O < 2 V: option C of the paper (official key: C)', vo18 < 2.0, True)
check('   a symmetric inverter (kn = kp) with the same VDD and VT would give exactly 2 V (the trap: option D)', C.v_m(4.0, 1.0, 1.0, 1.0, 1.0), 2.0)

# ---- 2022 Q28
print('\n   2022 Q28 (MSQ): CMOS NOT gate statements')
asym = C.noise_margins(vdd=5.0, kn=1.0, kp=3.0, vtn=1.0, vtp_abs=1.0)
sym = C.noise_margins(**P5)
check('(A) NM_H is always equal to NM_L whatever the sizing: FALSE (kp = 3 kn gives a different pair)', (abs(asym['NML'] - asym['NMH']) > 0.1, abs(sym['NML'] - sym['NMH']) < 1e-6), (True, True))
e_cycle = 1.0 * 5.0 ** 2           # C V^2 per full charge, C = 1
check('(B) dynamic power during switching is zero: FALSE (the supply delivers C VDD^2 per 0 -> 1 transition)', e_cycle > 0, True)
check('(C) steady state with input high: the nMOS is in the linear (triode) region: TRUE', regions_at(5.0, **P5)[0], 'triode')
t_hl_1 = C.t_phl_exact(1.0, 5.0, 1.0, 1.0)
t_hl_2 = C.t_phl_exact(1.0, 5.0, 2.0, 1.0)
check('(D) the electron mobility never affects the switching speed: FALSE (kn is proportional to mu_n; doubling kn halves t_pHL)', abs(t_hl_1 / t_hl_2 - 2.0) < 1e-12, True)
check('   answer set of 2022 Q28 = {C}  (official key: C)', ''.join(sorted(x for x, t in {'A': False, 'B': False, 'C': True, 'D': False}.items() if t)), 'C')

# ====================================================================================== 5. the past-year circuits (switch level)
print('\n== 5. Past-year circuits, solved by the switch-level simulator')
# 2019 Q14: tri-state buffer. pMOS gate = NAND(EN, D); nMOS gate = NOR(NOT EN, D)
tri = C.Net().pmos('PG', 'VDD', 'F').nmos('NG', 'F', 'GND')
res14 = {}
for en in (0, 1):
    for d in (0, 1):
        pg = 1 - (en & d)
        ng = 1 - ((1 - en) | d)
        res14[(en, d)] = C.solve(tri, {'PG': pg, 'NG': ng}, 'F')
check('2019 Q14: F for (EN, D) = 00, 01, 10, 11', res14, {(0, 0): 'Z', (0, 1): 'Z', (1, 0): '0', (1, 1): '1'})
check('   so F = Hi-Z for EN = 0 and F = D for EN = 1: option B (official key: B)', ([res14[(0, 0)], res14[(0, 1)]], [res14[(1, 0)], res14[(1, 1)]]), (['Z', 'Z'], ['0', '1']))
# 2019 Q15: pMOS(B) in series with pMOS(A) from VDD to F; nMOS(gate B) between F and A; nMOS(gate A) between F and B
q15 = C.Net().pmos('B', 'VDD', 'mid').pmos('A', 'mid', 'F').nmos('B', 'F', 'A').nmos('A', 'F', 'B')
res15 = {(a_, b_): C.solve(q15, {'A': a_, 'B': b_}, 'F') for a_ in (0, 1) for b_ in (0, 1)}
check('2019 Q15: F for (A, B) = 00, 01, 10, 11 (1w = a weak 1, VDD - VTn)', res15, {(0, 0): '1', (0, 1): '0', (1, 0): '0', (1, 1): '1w'})
check('   the logic function is XNOR: option B (official key: B)', {k: int(v[0]) for k, v in res15.items()}, {(0, 0): 1, (0, 1): 0, (1, 0): 0, (1, 1): 1})
# 2026 Q20: pMOS(A) in series with pMOS(B) from VDD to Y; nMOS(A) and nMOS(B) in parallel from Y to GND (the arrow on the source points INTO the channel for the top two: p-channel)
q20 = C.build_static_gate(('P', 'A', 'B'), out='Y')
res20 = {(a_, b_): C.solve(q20, {'A': a_, 'B': b_}, 'Y') for a_ in (0, 1) for b_ in (0, 1)}
check('2026 Q20: Y for (A, B) = 00, 01, 10, 11', res20, {(0, 0): '1', (0, 1): '0', (1, 0): '0', (1, 1): '0'})
check('   the function is NOR: option A (official key: A)', {k: int(v) for k, v in res20.items()}, {(0, 0): 1, (0, 1): 0, (1, 0): 0, (1, 1): 0})
q20_wrong = C.Net().nmos('A', 'VDD', 'mid').nmos('B', 'mid', 'Y').nmos('A', 'Y', 'GND').nmos('B', 'Y', 'GND')
res20w = {(a_, b_): C.solve(q20_wrong, {'A': a_, 'B': b_}, 'Y') for a_ in (0, 1) for b_ in (0, 1)}
check('   (if the top two devices were nMOS, the circuit would fight at 11 and float at 00: the arrows matter)', res20w, {(0, 0): 'Z', (0, 1): '0', (1, 0): '0', (1, 1): 'X'})

# ====================================================================================== 5b. three more past-year questions (found by the sweep of all eight papers made for D13)
print('\n== 5b. 2019 Q40, 2019 Q53 and 2022 Q20 (square-law model; the capacitors are integrated with RK4)')


def rk4_vec(f, y0, t_end, steps):
    """Fixed-step RK4 for a vector state y (a list of floats); returns the final state."""
    h = t_end / steps
    t, y = 0.0, list(y0)
    for _ in range(steps):
        k1 = f(t, y)
        k2 = f(t + h / 2, [a + h * b / 2 for a, b in zip(y, k1)])
        k3 = f(t + h / 2, [a + h * b / 2 for a, b in zip(y, k2)])
        k4 = f(t + h, [a + h * b for a, b in zip(y, k3)])
        y = [a + h * (b1 + 2 * b2 + 2 * b3 + b4) / 6 for a, b1, b2, b3, b4 in zip(y, k1, k2, k3, k4)]
        t += h
    return y


def n_current(gate, va, vb, k, vt):
    """Current of an nMOS between the terminals at va and vb (positive from a to b): the source is the LOWER terminal."""
    if va >= vb:
        return C.i_n(gate - vb, va - vb, k, vt)
    return -C.i_n(gate - va, vb - va, k, vt)


# ---- 2019 Q40: every nMOS has VT = 0.6 V; all gates and sources are 3 V (k/C = 1 per second, a normalised time)
VT40, K40, V40 = 0.6, 1.0, 3.0


def circuit1(t, y):                        # y = [X, Vout1]: M1 (gate 3, in 3) charges X; M2 (gate X, drain 3) charges Vout1
    x, vo = y
    return [n_current(V40, V40, x, K40, VT40) * 8.0, n_current(x, V40, vo, K40, VT40)]       # X is a small parasitic node (C_X = C/8)


x1, vo1 = rk4_vec(circuit1, [0.0, 0.0], 1000.0, 100000)
close('2019 Q40 circuit 1: node X between the two devices settles at 3 - 0.6 = 2.4 V (from below)', x1, 2.4, 0.015)
close('   Vout1 settles at 2.4 - 0.6 = 1.8 V (two threshold drops)', vo1, 1.8, 0.015)


def circuit2(t, y):                        # y = [N1, N2, Vout2]: three devices in series, all gates at 3 V
    n1, n2, vo = y
    i1, i2, i3 = n_current(V40, V40, n1, K40, VT40), n_current(V40, n1, n2, K40, VT40), n_current(V40, n2, vo, K40, VT40)
    return [(i1 - i2) * 8.0, (i2 - i3) * 8.0, i3]


n1_, n2_, vo2 = rk4_vec(circuit2, [0.0, 0.0, 0.0], 1000.0, 100000)
close('2019 Q40 circuit 2: the three-device chain ends at 3 - 0.6 = 2.4 V (ONE drop, not three)', vo2, 2.4, 0.015)
check('   the rule "output = min(input, V_G - V_T), stage by stage" gives the same values', (round(min(3.0, min(3.0, 3.0 - 0.6) - 0.6), 6), round(min(3.0, 3.0 - 0.6), 6)), (1.8, 2.4))
q40 = {'A': (1.8, 1.2), 'B': (2.4, 2.4), 'C': (1.8, 2.4), 'D': (2.4, 1.2)}
check('2019 Q40: the option equal to (Vout1, Vout2) = (1.8, 2.4) is C (official key: C)',
      [k for k, v in q40.items() if abs(v[0] - vo1) < 0.02 and abs(v[1] - vo2) < 0.02], ['C'])

# ---- 2022 Q20: nMOS (gate 5 V, drain 5 V) and pMOS (gate -5 V, 5 V on its input side), VT = +1 V and -1 V, 1 uF each (k/C = 1)
traj = C.rk4(lambda t, v: C.i_n(5.0 - v, 5.0 - v, 1.0, 1.0), 0.0, 400.0, 80000)
t_e, v1 = traj[-1]
close('2022 Q20 nMOS: V1(t) = 4 - 1/(1/4 + (k/2C) t), tending to VDD - VTn = 4 V from below', v1, 4.0 - 1.0 / (0.25 + 0.5 * t_e), 1e-6)
check('   at t = 400 (k/C = 1 per second) it is within 6 mV of 4 V and below it', 4.0 - 0.006 < v1 < 4.0, True)
traj = C.rk4(lambda t, v: C.i_p(5.0 - (-5.0), 5.0 - v, 1.0, 1.0), 0.0, 5.0, 5000)
v2 = traj[-1][1]
close('2022 Q20 pMOS: with V_SG = 10 V the device stays in the triode region and V2 -> 5 V exponentially (tau = C/(9k))', v2, 5.0 - 5.0 * math.exp(-9.0 * traj[-1][0]), 1e-4)
check('   V2 has reached 5 V (within 1 mV) after 5 s: a STRONG 1', v2 > 4.999, True)
q22 = {'A': (5, 5), 'B': (5, 4), 'C': (4, 5), 'D': (4, -5)}
check('2022 Q20: the option equal to (V1, V2) = (4, 5) is C (official key: C)',
      [k for k, v in q22.items() if abs(v[0] - 4.0) < 0.01 and abs(v[1] - 5.0) < 0.01], ['C'])

# ---- 2019 Q53: V_M = VDD/2 = 1.5 V, VDD = 3 V, mu_n Cox = 100, VTn = 0.7 V, mu_p Cox = 40 (uA/V^2), abs(VTp) = 0.9 V: (W/L)n / (W/L)p = ?
VDD53, VTN53, VTP53, VM53, UN, UP = 3.0, 0.7, 0.9, 1.5, 100.0, 40.0
r53 = (VM53 - VTN53) / (VDD53 - VTP53 - VM53)
close('2019 Q53: sqrt(kp/kn) = (VM - VTn) / (VDD - abs(VTp) - VM) = 0.8 / 0.6', r53, 4.0 / 3.0, 1e-12)
ratio53 = (UP / UN) / (r53 * r53)
close('   (W/L)n / (W/L)p = (mu_p Cox / mu_n Cox) / (kp/kn) = 0.4 x 9/16', ratio53, 0.225, 1e-12)


def vm_for(ratio):                                   # V_M of an inverter with (W/L)n/(W/L)p = ratio, (W/L)p = 1
    return C.v_m_numeric(VDD53, UN * ratio, UP, VTN53, VTP53)


close('   a numerical solution of In = Ip confirms V_M = 1.500 V at that ratio', vm_for(ratio53), 1.5, 1e-6)
check('   the ratio is inside the official range 0.210 to 0.230 (key: 0.210 to 0.230)', 0.210 <= round(ratio53, 3) <= 0.230, True)
wrong53 = {'no square root (kp/kn = 4/3)': (UP / UN) / (4.0 / 3.0), 'equal thresholds (kp/kn = 1)': UP / UN, 'inverse ratio (W/L)p/(W/L)n': 1.0 / ratio53}
check('   the three usual slips give 0.300, 0.400 and 4.444', {k: round(v, 3) for k, v in wrong53.items()},
      {'no square root (kp/kn = 4/3)': 0.3, 'equal thresholds (kp/kn = 1)': 0.4, 'inverse ratio (W/L)p/(W/L)n': 4.444})
check('   ... and none of them lies inside the key range 0.210 to 0.230', [0.210 <= v <= 0.230 for v in wrong53.values()], [False, False, False])
check('   ... because V_M would then be 1.450 V, 1.400 V and 1.023 V instead of 1.5 V',
      tuple(round(vm_for(v), 3) for v in (0.3, 0.4, 1.0 / ratio53)), (1.450, 1.400, 1.023))

# ====================================================================================== 6. tri-state outputs and a shared bus
print('\n== 6. Tri-state outputs')
# a tri-state inverter (clocked inverter): pMOS(A) - pMOS(ENb) in series above the output, nMOS(EN) - nMOS(A) below
tri_inv = C.Net().pmos('A', 'VDD', 'p1').pmos('ENb', 'p1', 'OUT').nmos('EN', 'OUT', 'n1').nmos('A', 'n1', 'GND')
res_ti = {(en, a_): C.solve(tri_inv, {'A': a_, 'EN': en, 'ENb': 1 - en}, 'OUT') for en in (0, 1) for a_ in (0, 1)}
check('tri-state inverter (4 transistors + the EN inverter): OUT for (EN, A)', res_ti, {(0, 0): 'Z', (0, 1): 'Z', (1, 0): '1', (1, 1): '0'})


def bus(n):
    net = C.Net()
    for i in range(n):
        net.pmos(f'P{i}', 'VDD', 'BUS').nmos(f'N{i}', 'BUS', 'GND')
    return net


def bus_state(n, en, d):
    sig = {}
    for i in range(n):
        sig[f'P{i}'] = 1 - (en[i] & d[i])
        sig[f'N{i}'] = 1 - ((1 - en[i]) | d[i])
    return C.solve(bus(n), sig, 'BUS')


tally = {'Z': 0, '0': 0, '1': 0, 'X': 0}
for en in itertools.product((0, 1), repeat=3):
    for d in itertools.product((0, 1), repeat=3):
        tally[bus_state(3, en, d)] += 1
check('three tri-state drivers on one wire: all 64 (enable, data) cases -> floating / driven low / driven high / contention', tally, {'Z': 8, '0': 19, '1': 19, 'X': 18})
by_enabled = {m: {'Z': 0, 'ok': 0, 'X': 0} for m in range(4)}
for en in itertools.product((0, 1), repeat=3):
    for d in itertools.product((0, 1), repeat=3):
        st = bus_state(3, en, d)
        by_enabled[sum(en)]['Z' if st == 'Z' else 'X' if st == 'X' else 'ok'] += 1
check('   by the number of enabled drivers (0, 1, 2, 3): floating / driven / contention', by_enabled,
      {0: {'Z': 8, 'ok': 0, 'X': 0}, 1: {'Z': 0, 'ok': 24, 'X': 0}, 2: {'Z': 0, 'ok': 12, 'X': 12}, 3: {'Z': 0, 'ok': 2, 'X': 6}})
check('   two enabled drivers that agree (both 1): no contention, bus = 1', bus_state(2, (1, 1), (1, 1)), '1')
check('   two enabled drivers that disagree: contention X', bus_state(2, (1, 1), (0, 1)), 'X')
check('   no driver enabled: the bus floats (Z), it is NOT a logic 0', bus_state(2, (0, 0), (1, 0)), 'Z')

# ====================================================================================== 7. pass-transistor logic and transmission gates
print('\n== 7. Pass-transistor logic and transmission-gate logic')
inv_s = lambda: C.Net().pmos('S', 'VDD', 'Sn').nmos('S', 'Sn', 'GND')
# 2:1 multiplexer of two transmission gates: Y = A when S = 0, B when S = 1
tg_mux = inv_s().nmos('Sn', 'A', 'Y').pmos('S', 'A', 'Y').nmos('S', 'B', 'Y').pmos('Sn', 'B', 'Y')
res_m = {v_: C.evaluate(tg_mux, dict(zip('ABS', v_)), ['Sn'], 'Y') for v_ in itertools.product((0, 1), repeat=3)}
check('TG multiplexer: 4 transistors + 2 for the inverter of S = 6; Y = S\'A + SB with strong levels', (tg_mux.count(), all(res_m[v_] == str(v_[1] if v_[2] else v_[0]) for v_ in res_m)), (6, True))
# nMOS-only multiplexer: weak 1s
n_mux = inv_s().nmos('Sn', 'A', 'Y').nmos('S', 'B', 'Y')
res_nm = {v_: C.evaluate(n_mux, dict(zip('ABS', v_)), ['Sn'], 'Y') for v_ in itertools.product((0, 1), repeat=3)}
check('nMOS-only multiplexer: 2 + 2 = 4 transistors, correct logic, but every logic 1 is degraded (1w)',
      (n_mux.count(), all(res_nm[v_][0] == str(v_[1] if v_[2] else v_[0]) for v_ in res_nm), {res_nm[v_] for v_ in res_nm if res_nm[v_][0] == '1'}), (4, True, {'1w'}))
# XOR from a TG multiplexer: select = A, data inputs B (when A = 0) and B' (when A = 1)
tg_xor = C.Net().pmos('A', 'VDD', 'An').nmos('A', 'An', 'GND').pmos('B', 'VDD', 'Bn').nmos('B', 'Bn', 'GND')
tg_xor.nmos('An', 'B', 'Y').pmos('A', 'B', 'Y').nmos('A', 'Bn', 'Y').pmos('An', 'Bn', 'Y')
res_x = {v_: C.evaluate(tg_xor, dict(zip('AB', v_)), ['An', 'Bn'], 'Y') for v_ in itertools.product((0, 1), repeat=2)}
check('Q17: XOR from two transmission gates + two inverters (A\' and B\'): transistor count, outputs for AB = 00, 01, 10, 11', (tg_xor.count(), list(res_x.values())), (8, ['0', '1', '1', '0']))
# pass-transistor AND: Y = A when B = 1, Y = 0 when B = 0
ptl_and = C.Net().pmos('B', 'VDD', 'Bn').nmos('B', 'Bn', 'GND').nmos('B', 'A', 'Y').nmos('Bn', 'GND', 'Y')
res_a = {v_: C.evaluate(ptl_and, dict(zip('AB', v_)), ['Bn'], 'Y') for v_ in itertools.product((0, 1), repeat=2)}
check('pass-transistor AND (2 nMOS + the inverter of B = 4 transistors): outputs for AB = 00, 01, 10, 11', (ptl_and.count(), list(res_a.values())), (4, ['0', '0', '0', '1w']))

# ====================================================================================== 8. energy, power and delay
print('\n== 8. Energy, power and delay')
# charging C through a square-law pMOS (gate at 0): the supply gives C VDD^2, half is stored, half is dissipated
for kpc in (0.5, 1.0, 4.0):
    cap, vdd = 1.0, 1.0
    traj = C.rk4(lambda t, v: C.i_p(vdd, vdd - v, kpc, 0.2) / cap, 0.0, 60.0 / kpc, 60000)
    dt = traj[1][0]
    vs = [v for _, v in traj]
    i_s = [C.i_p(vdd, vdd - v, kpc, 0.2) for v in vs]
    e_supply = sum(vdd * 0.5 * (i_s[j] + i_s[j + 1]) * dt for j in range(len(vs) - 1))
    e_stored = 0.5 * cap * vs[-1] ** 2
    e_diss = sum((vdd - 0.5 * (vs[j] + vs[j + 1])) * 0.5 * (i_s[j] + i_s[j + 1]) * dt for j in range(len(vs) - 1))
    assert abs(e_supply - cap * vdd ** 2) < 2e-3 and abs(e_stored - 0.5 * cap * vdd ** 2) < 2e-3 and abs(e_diss - 0.5 * cap * vdd ** 2) < 2e-3, (kpc, e_supply, e_stored, e_diss)
    print(f'   pMOS strength k = {kpc:<4}:  E_supply = {e_supply:.4f} C VDD^2   E_stored = {e_stored:.4f}   E_dissipated = {e_diss:.4f}')
check('one full 0 -> 1 charge of C: E_supply = C VDD^2, E_stored = C VDD^2 / 2, E_dissipated = C VDD^2 / 2, for any pMOS strength', True, True)
check('Q19: C = 100 fF, VDD = 1.8 V -> energy dissipated in the pull-up per 0 -> 1 transition (fJ)', round(0.5 * 100e-15 * 1.8 ** 2 / 1e-15, 6), 162.0)
check('   (the energy taken from the supply is twice that: 324 fJ)', round(100e-15 * 1.8 ** 2 / 1e-15, 6), 324.0)

# switching activity: 0 -> 1 probability of the output for independent uniform inputs that are redrawn each cycle
def p01(fn, n):
    cnt = 0
    for prev in itertools.product((0, 1), repeat=n):
        for nxt in itertools.product((0, 1), repeat=n):
            cnt += (fn(prev) == 0 and fn(nxt) == 1)
    return cnt, 4 ** n


check('NAND2 output 0 -> 1 transitions in the 16 (previous, next) input pairs', p01(lambda x: 1 - (x[0] & x[1]), 2), (3, 16))
check('NOR2  output 0 -> 1 transitions in the 16 pairs', p01(lambda x: 1 - (x[0] | x[1]), 2), (3, 16))
check('XOR2  output 0 -> 1 transitions in the 16 pairs', p01(lambda x: x[0] ^ x[1], 2), (4, 16))
check('inverter output 0 -> 1 transitions in the 4 pairs', p01(lambda x: 1 - x[0], 1), (1, 4))
check('NAND3 output 0 -> 1 transitions in the 64 pairs (1 previous input gives 0, 7 next inputs give 1: 1/8 x 7/8)', p01(lambda x: 1 - (x[0] & x[1] & x[2]), 3), (7, 64))
alpha = 3 / 16
check('Q20: NAND2, C = 100 fF, VDD = 1 V, f = 1 GHz, alpha = 3/16: P = alpha C VDD^2 f (microwatts)', round(alpha * 100e-15 * 1.0 ** 2 * 1e9 / 1e-6, 6), 18.75)

# delay: the exact square-law t_pHL against a numerical integration, and the 0.69 RC rule
for vdd, vt, kn in [(5.0, 1.0, 1.0), (3.3, 0.6, 2.0), (1.8, 0.4, 1.0)]:
    cl = 1.0
    traj = C.rk4(lambda t, v: -C.i_n(vdd, v, kn, vt) / cl, vdd, 6.0 * cl / (kn * vdd), 120000)
    t50 = None
    for (t0, v0), (t1, v1) in zip(traj, traj[1:]):
        if v0 >= vdd / 2 > v1:
            t50 = t0 + (t1 - t0) * (v0 - vdd / 2) / (v0 - v1)
            break
    exact = C.t_phl_exact(cl, vdd, kn, vt)
    assert t50 is not None and abs(t50 - exact) / exact < 1e-4, (vdd, vt, kn, t50, exact)
    print(f'   VDD={vdd}, VTn={vt}, kn={kn}:  t_pHL numerical {t50:.5f}   closed form {exact:.5f}  (units of C_L / k_n / V)')
check('t_pHL = C_L/(kn (VDD-VT)) [2 VT/(VDD-VT) + ln(4 (VDD-VT)/VDD - 1)] agrees with the numerical integration (3 cases)', True, True)
vt_small = 1e-6
close('   in the limit VT -> 0 the product t_pHL * kn VDD / C_L tends to ln 3 = 1.0986', C.t_phl_exact(1.0, 5.0, 1.0, vt_small) * 1.0 * 5.0, math.log(3), 1e-5)
close('   the delay is inversely proportional to kn (hence to the electron mobility)', C.t_phl_exact(1.0, 5.0, 3.0, 1.0) * 3.0, C.t_phl_exact(1.0, 5.0, 1.0, 1.0), 1e-12)
rc = C.rk4(lambda t, v: (1.0 - v), 0.0, 3.0, 30000)
t50rc = next(t0 + (t1 - t0) * (0.5 - v0) / (v1 - v0) for (t0, v0), (t1, v1) in zip(rc, rc[1:]) if v0 < 0.5 <= v1)
close('first-order RC step response reaches 50 % at ln 2 RC = 0.693 RC', t50rc, math.log(2), 1e-6)

# ====================================================================================== 8b. the worked examples and practice problems of the note
def size_by_rule(expr, ref):
    paths = C.min_paths(expr)
    return {leaf: ref * max(len(p_) for p_ in paths if leaf in p_) for leaf in set(C.leaves(expr))}

print('\n== 8b. Worked examples and practice problems P1-P6 of DE04_Static_CMOS_Logic.md')


def ins(n):
    return itertools.product((0, 1), repeat=n)


# Ex 1: PDN = A in series with (B parallel C)
ex1 = C.build_static_gate(('S', 'A', ('P', 'B', 'C')), out='F')
check('Ex 1: PDN A series (B parallel C): F = (A(B + C))\', 6 transistors, PUN = A parallel (B series C)',
      (ex1.count(), all(int(C.evaluate(ex1, dict(zip('ABC', b_)), [], 'F')) == 1 - (b_[0] & (b_[1] | b_[2])) for b_ in ins(3)), C.dual(('S', 'A', ('P', 'B', 'C')))),
      (6, True, ('P', 'A', ('S', 'B', 'C'))))
# Ex 3a: a pull-up network that is NOT the dual (three series pMOS under the PDN A(B + C)): neither network conducts for four inputs
ex3 = C.Net().nmos('A', 'F', 'm').nmos('B', 'm', 'GND').nmos('C', 'm', 'GND').pmos('A', 'VDD', 'p1').pmos('B', 'p1', 'p2').pmos('C', 'p2', 'F')
res_ex3 = {b_: C.solve(ex3, dict(zip('ABC', b_)), 'F') for b_ in ins(3)}
check('Ex 3: PDN A(B + C) with a series pMOS chain: output 1 only at 000, 0 at 101, 110, 111, floating (Z) at 001, 010, 011, 100',
      res_ex3, {(0, 0, 0): '1', (0, 0, 1): 'Z', (0, 1, 0): 'Z', (0, 1, 1): 'Z', (1, 0, 0): 'Z', (1, 0, 1): '0', (1, 1, 0): '0', (1, 1, 1): '0'})
# Ex 3b: the PDN topology copied into the PUN (NOR2 pull-down A parallel B, pull-up also A parallel B): contention at 01 and 10
ex3b = C.Net().nmos('A', 'F', 'GND').nmos('B', 'F', 'GND').pmos('A', 'VDD', 'F').pmos('B', 'VDD', 'F')
check('Ex 3: copying the PDN topology into the PUN (both parallel): 1, X, X, 0 for AB = 00, 01, 10, 11',
      tuple(C.solve(ex3b, {'A': a_, 'B': b_}, 'F') for a_, b_ in ((0, 0), (0, 1), (1, 0), (1, 1))), ('1', 'X', 'X', '0'))

# P1: PDN (A parallel B) series (C parallel D)
p1 = C.build_static_gate(('S', ('P', 'A', 'B'), ('P', 'C', 'D')), out='F')
check('P1: PDN (A + B)(C + D): F = ((A + B)(C + D))\' (OAI22), 8 transistors; PUN = (A series B) parallel (C series D)',
      (p1.count(), all(int(C.evaluate(p1, dict(zip('ABCD', b_)), [], 'F')) == 1 - ((b_[0] | b_[1]) & (b_[2] | b_[3])) for b_ in ins(4)), C.dual(('S', ('P', 'A', 'B'), ('P', 'C', 'D')))),
      (8, True, ('P', ('S', 'A', 'B'), ('S', 'C', 'D'))))

# P2: VDD = 3.3 V, VT = +-0.7 V
n_sym = C.noise_margins(3.3, 1.0, 1.0, 0.7, 0.7)
n_p4 = C.noise_margins(3.3, 1.0, 4.0, 0.7, 0.7)
check('P2(a): symmetric: V_M, V_IL, NM_L, NM_H = 1.65, 1.4125, 1.4125, 1.4125 V (closed form (3 VDD + 2 VT)/8 = 11.3/8)',
      tuple(round(n_sym[k_], 4) for k_ in ('VM', 'VIL', 'NML', 'NMH')), (1.65, 1.4125, 1.4125, 1.4125))
check('P2(b): kp = 4 kn: V_M = 1.9667, NM_L = 1.8281, NM_H = 1.0242 (NM_L rises, NM_H falls)',
      tuple(round(n_p4[k_], 4) for k_ in ('VM', 'NML', 'NMH')), (1.9667, 1.8281, 1.0242))

# P3: NAND4 / NOR4 totals (section 3) and the rule-based sizing of F = (D + A(B + C))'
check('P3(a): NAND4 total W/L = 4 x 4 + 4 x 2 = 24; NOR4 total = 4 x 1 + 4 x 8 = 36', (4 * 4 + 4 * 2, 4 * 1 + 4 * 8), (24, 36))
wn_r, wp_r = size_by_rule(pdn, 1), size_by_rule(C.dual(pdn), 2)
check('P3(b): the longest-series-path rule for F = (D + A(B + C))\': nMOS and pMOS widths', (wn_r, wp_r), ({'D': 1, 'A': 2, 'B': 2, 'C': 2}, {'D': 6, 'A': 4, 'B': 6, 'C': 6}))
check('   worst-case pull-down and pull-up resistances are 1 (the reference); totals 7 + 22 = 29 (the slide\'s assignment gives 31)',
      (C.worst_resistance(pdn, wn_r, RN), C.worst_resistance(C.dual(pdn), wp_r, RP), sum(wn_r.values()), sum(wp_r.values()), sum(wn_r.values()) + sum(wp_r.values())), (1.0, 1.0, 7, 22, 29))

# P4: the 2:1 multiplexer Y = S'A + SB in three styles
mux_s = C.build_static_gate(('P', ('S', 'Sn', 'A'), ('S', 'S', 'B')), out='M').merge(C.Net().pmos('S', 'VDD', 'Sn').nmos('S', 'Sn', 'GND')).merge(C.Net().pmos('M', 'VDD', 'Y').nmos('M', 'Y', 'GND'))
res_ms = {b_: C.evaluate(mux_s, dict(zip('ABS', b_)), ['Sn', 'M'], 'Y') for b_ in ins(3)}
check('P4: static CMOS 2:1 MUX (AOI22 + 2 inverters) = 12 transistors with correct full levels; TG version 6; nMOS-only version 4 (weak 1s)',
      (mux_s.count(), all(res_ms[b_] == str(b_[1] if b_[2] else b_[0]) for b_ in res_ms), tg_mux.count(), n_mux.count()), (12, True, 6, 4))

# P5: NOR2 driving 50 fF at 1.2 V, 500 MHz, random inputs
check('P5: alpha(NOR2) = 3/16; P = alpha C V^2 f (microwatts); energy dissipated per 0 -> 1 (fJ)',
      (p01(lambda x: 1 - (x[0] | x[1]), 2), round(3 / 16 * 50e-15 * 1.2 ** 2 * 500e6 / 1e-6, 6), round(0.5 * 50e-15 * 1.2 ** 2 / 1e-15, 6)), ((3, 16), 6.75, 36.0))

# P6: PDN A(B + C) with three parallel pMOS
p6 = C.Net().nmos('A', 'F', 'm').nmos('B', 'm', 'GND').nmos('C', 'm', 'GND').pmos('A', 'VDD', 'F').pmos('B', 'VDD', 'F').pmos('C', 'VDD', 'F')
res_p6 = {b_: C.solve(p6, dict(zip('ABC', b_)), 'F') for b_ in ins(3)}
check('P6: contention (X) only at ABC = 101 and 110; elsewhere F = (A(B + C))\'', {b_: v_ for b_, v_ in res_p6.items() if v_ == 'X'}.keys() == {(1, 0, 1), (1, 1, 0)} and
      all(res_p6[b_] == str(1 - (b_[0] & (b_[1] | b_[2]))) for b_ in res_p6 if res_p6[b_] != 'X'), True)

# ====================================================================================== 9. the 20 conceptual questions
print('\n== 9. The 20 conceptual questions (DE04_Conceptual_Questions.md): every answer is computed here, then compared with the file')
computed = {}


def letters(truth):
    return ''.join(sorted(k for k, v in truth.items() if v))


# ---- Q1: the complementary property (the pull-up conducts when its inputs are 0, so the PUN gets the complemented values)
def pun_pdn_states(pdn_expr):
    names = sorted(set(C.leaves(pdn_expr)))
    return {bits: (C.conduction(pdn_expr, dict(zip(names, bits))), C.conduction(C.dual(pdn_expr), {n_: 1 - b_ for n_, b_ in zip(names, bits)}))
            for bits in ins(len(names))}


q1_gates = {'INV': 'A', 'NAND2': ('S', 'A', 'B'), 'NOR2': ('P', 'A', 'B'), 'NAND3': ('S', 'A', 'B', 'C'), 'NOR3': ('P', 'A', 'B', 'C'),
            'AOI21': ('P', ('S', 'A', 'B'), 'C'), 'OAI21': ('S', ('P', 'A', 'B'), 'C'), 'AOI22': ('P', ('S', 'A', 'B'), ('S', 'C', 'D')),
            'OAI22': ('S', ('P', 'A', 'B'), ('P', 'C', 'D')), 'D+A(B+C)': ('P', 'D', ('S', 'A', ('P', 'B', 'C'))),
            'A(B+CD)': ('S', 'A', ('P', 'B', ('S', 'C', 'D'))), 'AB+A\'C (4 inputs)': ('P', ('S', 'A', 'B'), ('S', 'An', 'C'))}
states = [s for e in q1_gates.values() for s in pun_pdn_states(e).values()]
q1_true = {'A': all(pd + pu == 1 for pd, pu in states),                                   # exactly one network conducts
           'B': any(pd == 1 and pu == 1 for pd, pu in states),                            # both conduct somewhere
           'C': any(pd == 0 and pu == 0 for pd, pu in states),                            # neither conducts somewhere
           'D': all((not pd) or pu for pd, pu in states) and any(pd for pd, _ in states)}  # the pull-up conducts whenever the pull-down does
check('Q1: 12 named gates, every input: exactly one of PUN and PDN conducts (A true; B, C, D false)', q1_true, {'A': True, 'B': False, 'C': False, 'D': False})
computed[1] = letters(q1_true)

# ---- Q2: Y = (AB + A'C)' as one gate, plus an inverter for A'
q2_pdn = ('P', ('S', 'A', 'B'), ('S', 'An', 'C'))
q2_net = C.build_static_gate(q2_pdn, out='Y').merge(C.Net().pmos('A', 'VDD', 'An').nmos('A', 'An', 'GND'))
q2_tt = {bits: C.evaluate(q2_net, dict(zip('ABC', bits)), ['An'], 'Y') for bits in ins(3)}
check('Q2: the gate plus its inverter computes (AB + A\'C)\' on all 8 inputs (full levels)', all(q2_tt[b_] == str(1 - ((b_[0] & b_[1]) | ((1 - b_[0]) & b_[2]))) for b_ in q2_tt), True)
check('   transistors: 4 literals x 2 = 8 for the stage, 2 for the inverter', (C.build_static_gate(q2_pdn, out='Y').count(), q2_net.count()), (8, 10))
computed[2] = q2_net.count()

# ---- Q3: the regions of the symmetric inverter (VDD = 5, VT = 1, k equal)
VDD3, VT3, K3 = 5.0, 1.0, 1.0
vm3 = C.v_m(VDD3, K3, K3, VT3, VT3)
vout3 = lambda vin: C.vout_of(vin, VDD3, K3, K3, VT3, VT3)
region_pairs = lambda vin: (C.region_n(vin, vout3(vin), VT3), C.region_p(VDD3 - vin, VDD3 - vout3(vin), VT3))
q3_a = all(region_pairs(v_)[0] == 'cutoff' and abs(vout3(v_) - VDD3) < 1e-9 for v_ in (0.0, 0.25, 0.5, 0.75, 0.999))
eps = 1e-11
q3_b = (abs(vout3(vm3 - eps) - 3.5) < 1e-3 and abs(vout3(vm3 + eps) - 1.5) < 1e-3
        and all(C.region_n(vm3, vo_, VT3) == 'saturation' and C.region_p(VDD3 - vm3, VDD3 - vo_, VT3) == 'saturation'
                and abs(C.i_n(vm3, vo_, K3, VT3) - C.i_p(VDD3 - vm3, VDD3 - vo_, K3, VT3)) < 1e-12 for vo_ in (1.5, 2.0, 2.5, 3.0, 3.5)))
q3_regions_b = {region_pairs(v_) for v_ in (1.1, 1.5, 2.0, 2.4)}
q3_c = q3_regions_b == {('triode', 'saturation')}                                    # the statement of option C (swapped devices)
check('Q3: region B (1 V < Vin < VM): (nMOS, pMOS) = (saturation, triode); so option C (nMOS triode, pMOS saturation) is false', q3_regions_b, {('saturation', 'triode')})
q3_regions_d = {region_pairs(v_) for v_ in (2.6, 3.0, 3.5, 3.9)}
check('   region D (VM < Vin < 4 V): (triode, saturation); region E: pMOS cutoff; region A: nMOS cutoff', (q3_regions_d, {region_pairs(v_)[1] for v_ in (4.1, 4.5, 4.9)}), ({('triode', 'saturation')}, {'cutoff'}))
grid = [i / 1000 * VDD3 for i in range(1001)]
currents = [C.supply_current(v_, VDD3, K3, K3, VT3, VT3) for v_ in grid]
imax = max(currents)
q3_d = (all(c_ < 1e-12 for v_, c_ in zip(grid, currents) if v_ <= 1.0 or v_ >= 4.0) and abs(grid[currents.index(imax)] - vm3) < 0.01 and abs(imax - 1.125) < 1e-9)
check('Q3: supply current is zero for Vin <= 1 and >= 4 V and peaks at VM with 1.125 k', (q3_a, q3_b, q3_c, q3_d), (True, True, False, True))
computed[3] = letters({'A': q3_a, 'B': q3_b, 'C': q3_c, 'D': q3_d})

# ---- Q4: VM with VDD = 3.3, VTn = 0.6, VTp = -0.9, kp = 4 kn
vm4 = C.v_m(3.3, 1.0, 4.0, 0.6, 0.9)
close('Q4: VM (closed form, r = 2)', vm4, 1.8, 1e-12)
close('   VM from the transfer curve itself (bisection on Vout = Vin)', C.v_m_numeric(3.3, 1.0, 4.0, 0.6, 0.9), 1.8, 1e-6)
close('   wrong answer 1: the symmetric value VDD/2', 3.3 / 2, 1.65, 1e-12)
close('   wrong answer 2: r = 4 (no square root)', (0.6 + 4 * 2.4) / 5, 2.04, 1e-12)
computed[4] = round(vm4, 6)

# ---- Q5: which single change lowers VM (base VDD = 5, VTn = 1, VTp = -1, kn = kp)
vm_base = C.v_m_numeric(5.0, 1.0, 1.0, 1.0, 1.0)
variants = {'A': (5.0, 4.0, 1.0, 1.0, 1.0), 'B': (5.0, 1.0, 4.0, 1.0, 1.0), 'C': (5.0, 1.0, 1.0, 1.0, 1.5), 'D': (5.0, 1.0, 1.0, 1.5, 1.0)}
vm_var = {k_: C.v_m_numeric(*v_) for k_, v_ in variants.items()}
print('   VM base', round(vm_base, 4), ' variants', {k_: round(v_, 4) for k_, v_ in vm_var.items()})
check('Q5: dVM/dr has the sign of VDD - |VTp| - VTn (> 0), so VM rises with r = sqrt(kp/kn)', 5.0 - 1.0 - 1.0 > 0, True)
computed[5] = letters({k_: v_ < vm_base - 1e-9 for k_, v_ in vm_var.items()})
check('   Q5 answer set: nMOS 4x wider (2.0 V) and |VTp| = 1.5 (2.25 V) lower VM; pMOS 4x wider (3.0 V) and VTn = 1.5 (2.75 V) raise it',
      ({k_: round(v_, 3) for k_, v_ in vm_var.items()}, computed[5]), ({'A': 2.0, 'B': 3.0, 'C': 2.25, 'D': 2.75}, 'AC'))

# ---- Q6: which changes leave the DC curve unchanged


def curve(vdd, kn, kp, vtn, vtp):
    return [C.vout_of(i * vdd / 50, vdd, kn, kp, vtn, vtp) for i in range(51)]


base_curve = curve(5.0, 1.0, 1.0, 1.0, 1.0)
q6_a = max(abs(x - y) for x, y in zip(curve(5.0, 2.0, 2.0, 1.0, 1.0), base_curve)) < 1e-9
q6_c = max(abs(x - y) for x, y in zip(curve(5.0, 1.0, 2.0, 1.0, 1.0), base_curve)) > 0.01
nm_half = C.noise_margins(2.5, 1.0, 1.0, 1.0, 1.0)
q6_d = abs(nm_half['VM'] - 2.5) < 1e-9 and abs(nm_half['NML'] - 2.125) < 1e-3          # False: VM = 1.25 and NML = 1.1875
close('Q6: with VDD = 2.5 V the symmetric inverter has VM = 1.25 V', nm_half['VM'], 1.25, 1e-9)
close('   and NM_L = (3 VDD + 2 VT)/8 = 1.1875 V', nm_half['NML'], 1.1875, 1e-3)


def settle(vin, cl, vdd=5.0, kn=1.0, kp=1.0, vt=1.0):
    traj = C.rk4(lambda t, v: (C.i_p(vdd - vin, vdd - v, kp, vt) - C.i_n(vin, v, kn, vt)) / cl, vdd, 400.0 * cl, 40000)
    return traj[-1][1]


s1, s2 = settle(2.4, 1.0), settle(2.4, 2.0)
close('   a transient with C_L = 1 settles to the DC solution of the current equation', s1, vout3(2.4), 1e-4)
close('   a transient with C_L = 2 settles to the same voltage: the load capacitance is not in the DC curve', s2, vout3(2.4), 1e-4)
q6_b = abs(s1 - s2) < 1e-4
check('Q6: doubling both widths (A) and doubling C_L (B) leave the curve unchanged; doubling the pMOS only (C) and halving VDD (D) change it', (q6_a, q6_b, not q6_c, q6_d), (True, True, False, False))
computed[6] = letters({'A': q6_a, 'B': q6_b, 'C': not q6_c, 'D': q6_d})

# ---- Q7: NM_L of the symmetric inverter from the unity-gain point
vil, vih = C.unity_gain_points(5.0, 1.0, 1.0, 1.0, 1.0)
close('Q7: V_IL from the slope = -1 condition (V)', vil, 2.125, 1e-5)
close('   closed form (3 VDD + 2 VT)/8 (V)', (3 * 5.0 + 2 * 1.0) / 8, 2.125, 1e-12)
close('   the output at V_IL is V_IL + VDD/2 (V)', C.vout_of(vil, 5.0, 1.0, 1.0, 1.0, 1.0), vil + 2.5, 1e-4)
close('   V_IH and the symmetric margin: NM_H = VDD - V_IH (V)', 5.0 - vih, 2.125, 1e-5)
check('   wrong answers: V_IL = VTn gives 1000 mV, V_IL = VM gives 2500 mV', (round(1.0 * 1000), round(C.v_m(5.0, 1.0, 1.0, 1.0, 1.0) * 1000)), (1000, 2500))
computed[7] = round((vil - 0.0) * 1000)

# ---- Q8: logic levels and static power of the inverter
ratios = [0.01, 0.1, 1.0, 10.0, 100.0]
q8_a = all(abs(C.vout_of(0.0, 5.0, 1.0, r_, 1.0, 1.0) - 5.0) < 1e-9 and abs(C.vout_of(5.0, 5.0, 1.0, r_, 1.0, 1.0)) < 1e-9 for r_ in ratios)
q8_b = C.region_p(5.0, 5.0 - C.vout_of(0.0, 5.0, 1.0, 1.0, 1.0, 1.0), 1.0) == 'saturation'
check('Q8: with Vin = 0 the output is VDD, so the pMOS has VSD = 0: region of the pMOS (option B says saturation)', C.region_p(5.0, 0.0, 1.0), 'triode')
q8_c = all(C.supply_current(v_, 5.0, 1.0, r_, 1.0, 1.0) < 1e-12 for v_ in (0.0, 5.0) for r_ in ratios)


def e_diss_charge(cap, vdd, k, vt):
    """Energy dissipated in a square-law pMOS (gate at 0) while it charges `cap` from 0 to vdd; returns (E_dissipated, E_from_supply)."""
    tau = cap / (k * (vdd - vt))
    traj = C.rk4(lambda t, v: C.i_p(vdd, vdd - v, k, vt) / cap, 0.0, 120.0 * tau, 120000)
    dt = traj[1][0]
    vs = [v for _, v in traj]
    cur = [C.i_p(vdd, vdd - v, k, vt) for v in vs]
    e_d = sum((vdd - 0.5 * (vs[j] + vs[j + 1])) * 0.5 * (cur[j] + cur[j + 1]) * dt for j in range(len(vs) - 1))
    e_s = sum(vdd * 0.5 * (cur[j] + cur[j + 1]) * dt for j in range(len(vs) - 1))
    return e_d, e_s


ed1, _ = e_diss_charge(1.0, 1.0, 1.0, 0.2)
ed2, _ = e_diss_charge(2.0, 1.0, 1.0, 0.2)
check('Q8: V_OL = 0 and V_OH = VDD for kp/kn from 0.01 to 100 (A); no static current in either state for any ratio (C)', (q8_a, q8_c), (True, True))
check('   the static current has no C_L in it, so "static power proportional to C_L" (D) is false; it is the dynamic energy that scales with C_L (doubling C doubles it)',
      (C.supply_current(0.0, 5.0, 1.0, 1.0, 1.0, 1.0), round(ed2 / ed1, 3)), (0.0, 2.0))
computed[8] = letters({'A': q8_a, 'B': q8_b, 'C': q8_c, 'D': False})

# ---- Q9: input tied to output, kn = 9 kp, VDD = 5, VT = +-1 (both devices saturated)
lo_, hi_ = 1.0, 4.0
f9 = lambda v_: C.i_n(v_, v_, 9.0, 1.0) - C.i_p(5.0 - v_, 5.0 - v_, 1.0, 1.0)
for _ in range(200):
    mid_ = (lo_ + hi_) / 2
    if f9(mid_) < 0:
        lo_ = mid_
    else:
        hi_ = mid_
v9 = (lo_ + hi_) / 2
close('Q9: Vout from I_n = I_p with the gates tied to the output', v9, 1.75, 1e-9)
check('   both devices are saturated there (VDS = VGS > VGS - VT)', (C.region_n(v9, v9, 1.0), C.region_p(5.0 - v9, 5.0 - v9, 1.0)), ('saturation', 'saturation'))
close('   same circuit with kn = kp gives VDD/2 = 2.5 V', C.v_m(5.0, 1.0, 1.0, 1.0, 1.0), 2.5, 1e-12)
computed[9] = round(v9, 6)

# ---- Q10: reading the function from a pull-down network
q10_net = C.build_static_gate(('P', ('S', 'A', 'B'), 'C'), out='F')
q10_tt = {bits: int(C.evaluate(q10_net, dict(zip('ABC', bits)), [], 'F')) for bits in ins(3)}
q10_opts = {'A': lambda a_, b_, c_: (a_ & b_) | c_, 'B': lambda a_, b_, c_: 1 - ((a_ & b_) | c_), 'C': lambda a_, b_, c_: 1 - (a_ | (b_ & c_)),
            'D': lambda a_, b_, c_: ((1 - a_) & (1 - b_)) | (1 - c_)}
computed[10] = letters({k_: all(q10_tt[b_] == f_(*b_) for b_ in q10_tt) for k_, f_ in q10_opts.items()})
check('Q10: the gate with PDN (A series B) parallel C equals (AB + C)\' only', computed[10], 'B')
check('   option D differs from the gate at A = B = 1, C = 0 (gate 0, option 1)', (q10_tt[(1, 1, 0)], q10_opts['D'](1, 1, 0)), (0, 1))

# ---- Q11: single-stage realisability = negative unate in every variable


def neg_unate(fn):
    for i in range(3):
        for bits in ins(3):
            if bits[i] == 0 and fn(*(bits[:i] + (1,) + bits[i + 1:])) > fn(*bits):
                return False
    return True


q11_fns = {'A': lambda a_, b_, c_: a_ & b_, 'B': lambda a_, b_, c_: 1 - (a_ | (b_ & c_)), 'C': lambda a_, b_, c_: a_ ^ b_, 'D': lambda a_, b_, c_: 1 - (a_ & b_ & c_)}
q11_unate = {k_: neg_unate(f_) for k_, f_ in q11_fns.items()}
for k_, pdn_ in (('B', ('P', 'A', ('S', 'B', 'C'))), ('D', ('S', 'A', 'B', 'C'))):
    net_ = C.build_static_gate(pdn_, out='F')
    assert all(int(C.evaluate(net_, dict(zip('ABC', b_)), [], 'F')) == q11_fns[k_](*b_) for b_ in ins(3)), k_
check('Q11: negative unate in every variable (and, for B and D, a one-stage gate built and simulated): A no, B yes, C no (binate), D yes', q11_unate, {'A': False, 'B': True, 'C': False, 'D': True})
x_net = C.build_static_gate(('P', ('S', 'A', 'B'), ('S', 'An', 'Bn')), out='X')
check('   XOR needs A\' and B\': one 8-transistor stage plus two inverters = 12', x_net.count() + 4, 12)
computed[11] = letters(q11_unate)

# ---- Q12: the dual pull-up network of A(B + CD)
q12_pdn = ('S', 'A', ('P', 'B', ('S', 'C', 'D')))
q12_opts = {'A': ('P', 'A', ('S', 'B', ('P', 'C', 'D'))), 'B': ('S', 'A', ('P', 'B', ('S', 'C', 'D'))), 'C': ('P', 'A', ('P', 'B', ('S', 'C', 'D'))), 'D': ('S', 'A', ('S', 'B', ('P', 'C', 'D')))}
q12_rel = {}
for k_, e_ in q12_opts.items():
    pairs_ = [(C.conduction(q12_pdn, dict(zip('ABCD', b_))), C.conduction(e_, {n_: 1 - x_ for n_, x_ in zip('ABCD', b_)})) for b_ in ins(4)]
    q12_rel[k_] = (all(pd + pu == 1 for pd, pu in pairs_), any(pd and pu for pd, pu in pairs_), any((not pd) and (not pu) for pd, pu in pairs_))
check('Q12: (complementary, some input with both on, some input with both off): only option A is exactly the complement of the pull-down',
      q12_rel, {'A': (True, False, False), 'B': (False, False, True), 'C': (False, True, False), 'D': (False, False, True)})
check('   option B at A=1, B=0, C=0, D=0: pull-down off and pull-up off (floating)', (C.conduction(q12_pdn, dict(A=1, B=0, C=0, D=0)), C.conduction(q12_opts['B'], dict(A=0, B=1, C=1, D=1))), (0, 0))
check('   option C at A=1, B=0, C=1, D=1: pull-down on and pull-up on (a direct path from VDD to ground)',
      (C.conduction(q12_pdn, dict(A=1, B=0, C=1, D=1)), C.conduction(q12_opts['C'], dict(A=0, B=1, C=0, D=0))), (1, 1))
check('   dual(PDN) is option A', C.dual(q12_pdn) == q12_opts['A'], True)
computed[12] = letters({k_: v_[0] for k_, v_ in q12_rel.items()})

# ---- Q13: equal-drive sizing of F = (A + BC)' by "reference width x longest series path through the device"


q13_pdn = ('P', 'A', ('S', 'B', 'C'))
wn13, wp13 = size_by_rule(q13_pdn, 1), size_by_rule(C.dual(q13_pdn), 2)
check('Q13: widths by the rule: nMOS A, B, C and pMOS A, B, C', (wn13, wp13), ({'A': 1, 'B': 2, 'C': 2}, {'A': 4, 'B': 4, 'C': 4}))
check('   worst-case pull-down and pull-up resistances equal the reference inverter (R = 1)', (C.worst_resistance(q13_pdn, wn13, RN), C.worst_resistance(C.dual(q13_pdn), wp13, RP)), (1.0, 1.0))
computed[13] = sum(wn13.values()) + sum(wp13.values())
check('   total W/L = 5 + 12', (sum(wn13.values()), sum(wp13.values()), computed[13]), (5, 12, 17))

# ---- Q14: two pMOS in series, two nMOS in series
q14_net = C.Net().pmos('A', 'VDD', 'p1').pmos('B', 'p1', 'F').nmos('A', 'F', 'n1').nmos('B', 'n1', 'GND')
q14_res = tuple(C.solve(q14_net, {'A': a_, 'B': b_}, 'F') for a_, b_ in ((0, 0), (0, 1), (1, 0), (1, 1)))
q14_opts = {'A': ('1', '0', '0', '0'), 'B': ('1', '1', '1', '0'), 'C': ('1', 'Z', 'Z', '0'), 'D': ('1', 'Z', 'Z', '1')}
check('Q14: F for AB = 00, 01, 10, 11 (switch-level simulation)', q14_res, ('1', 'Z', 'Z', '0'))
computed[14] = letters({k_: v_ == q14_res for k_, v_ in q14_opts.items()})

# ---- Q15: NOR3 / NAND3, all W/L = 1, R_p = 2 R_n
q15_nand = max(C.worst_resistance(n3, ones, RN), C.worst_resistance(C.dual(n3), ones, RP))
q15_nor = max(C.worst_resistance(o3, ones, RN), C.worst_resistance(C.dual(o3), ones, RP))
check('Q15: slowest path of NAND3 = 3 R_n (pull-down) and of NOR3 = 6 R_n (pull-up)', (q15_nand, q15_nor), (3.0, 6.0))
computed[15] = q15_nor / q15_nand

# ---- Q16: levels passed by a single device and by a transmission gate (square law, VDD = 5, |VT| = 1)
check('Q16: switch-level levels: nMOS passes (0, 1) as (strong 0, weak 1); pMOS as (weak 0, strong 1); the transmission gate as (0, 1) strong',
      ({x: C.solve(n_pass, {'G': 1, 'IN': x}, 'OUT') for x in (0, 1)}, {x: C.solve(p_pass, {'G': 0, 'IN': x}, 'OUT') for x in (0, 1)},
       {x: C.solve(C.Net().nmos('G', 'IN', 'OUT').pmos('GB', 'IN', 'OUT'), {'G': 1, 'GB': 0, 'IN': x}, 'OUT') for x in (0, 1)}),
      ({0: '0', 1: '1w'}, {0: '0w', 1: '1'}, {0: '0', 1: '1'}))
kk, cc = 1.0, 1.0
v_n1 = C.rk4(lambda t, v: C.i_n(5.0 - v, 5.0 - v, kk, 1.0) / cc, 0.0, 4000.0, 400000)[-1][1]                      # nMOS charges the capacitor from 0 with the gate at 5 V
v_p0 = C.rk4(lambda t, v: -C.i_p(v, v, kk, 1.0) / cc, 5.0, 4000.0, 400000)[-1][1]                                # pMOS (gate at 0 V) discharges it from 5 V
v_n0 = C.rk4(lambda t, v: -C.i_n(5.0, v, kk, 1.0) / cc, 5.0, 60.0, 60000)[-1][1]                                 # nMOS passes a 0
v_t1 = C.rk4(lambda t, v: (C.i_n(5.0 - v, 5.0 - v, kk, 1.0) + C.i_p(5.0, 5.0 - v, kk, 1.0)) / cc, 0.0, 60.0, 60000)[-1][1]   # transmission gate passes a 1
v_t0 = C.rk4(lambda t, v: -(C.i_n(5.0, v, kk, 1.0) + C.i_p(v, v, kk, 1.0)) / cc, 5.0, 60.0, 60000)[-1][1]           # transmission gate passes a 0
print(f'   numerical final voltages: nMOS passing 1 -> {v_n1:.4f} V, pMOS passing 0 -> {v_p0:.4f} V, nMOS passing 0 -> {v_n0:.2e} V, TG passing 1 -> {v_t1:.5f} V, TG passing 0 -> {v_t0:.2e} V')
close('   nMOS charging with the gate at VDD: V(t) = 4 - 1/(1/4 + (k/2C) t); at t = 4000 the closed form and the integration agree', v_n1, 4.0 - 1.0 / (0.25 + 0.5 * 4000.0), 1e-6)
close('   pMOS passing a 0: V(t) = 1 + 1/(1/4 + (k/2C) t)', v_p0, 1.0 + 1.0 / (0.25 + 0.5 * 4000.0), 1e-6)
q16 = {'A': 3.99 < v_n1 < 4.0, 'B': v_n0 < 1e-6, 'C': v_p0 < 1e-3, 'D': v_t1 > 5.0 - 1e-6 and v_t0 < 1e-6}
check('Q16: A (nMOS 1 -> 4 V), B (nMOS 0 -> 0 V), C (pMOS 0 -> 0 V: false, it stops at 1 V), D (TG both full)', q16, {'A': True, 'B': True, 'C': False, 'D': True})
computed[16] = letters(q16)

# ---- Q17: XOR from two transmission gates and two inverters
check('Q17: the TG XOR has 8 transistors and full levels (0, 1, 1, 0)', (tg_xor.count(), [res_x[b_] for b_ in sorted(res_x)]), (8, ['0', '1', '1', '0']))
check('   breakdown: 2 transmission gates x 2 + inverter for A\' (2) + inverter for B\' (2)', 2 * 2 + 2 + 2, 8)
computed[17] = tg_xor.count()

# ---- Q18: tri-state statements and the 64-case bus count
q18_a = all(C.solve(tri, {'PG': 1 - (0 & d_), 'NG': 1 - ((1 - 0) | d_)}, 'F') == 'Z' for d_ in (0, 1))
q18_b = bus_state(2, (1, 1), (0, 1)) == 'X' and bus_state(2, (1, 1), (1, 0)) == 'X'
q18_c = all(bus_state(2, (0, 0), d_) == '0' for d_ in ins(2))
q18_d = all(bus_state(3, en_, d_) in ('0', '1') for en_ in ins(3) if sum(en_) <= 1 for d_ in ins(3))
check('Q18: A (disabled = Hi-Z) true, B (opposite values = contention) true, C (disabled = 0) false, D (at most one enabled is always valid) false', (q18_a, q18_b, q18_c, q18_d), (True, True, False, False))
check('   64-case enumeration of three drivers: floating / contention / driven cleanly', (tally['Z'], tally['X'], tally['0'] + tally['1']), (8, 18, 38))
computed[18] = letters({'A': q18_a, 'B': q18_b, 'C': q18_c, 'D': q18_d})

# ---- Q19: energy dissipated in the pull-up per 0 -> 1 transition (SI units, square-law pMOS)
cap19, vdd19, k19, vt19 = 100e-15, 1.8, 1e-3, 0.4
e_diss19, e_sup19 = e_diss_charge(cap19, vdd19, k19, vt19)
close('Q19: energy dissipated in the pMOS during one 0 -> 1 transition, by numerical integration (fJ)', e_diss19 / 1e-15, 162.0, 0.05)
close('   energy drawn from the supply (fJ)', e_sup19 / 1e-15, 324.0, 0.1)
computed[19] = round(e_diss19 / 1e-15)

# ---- Q20: activity factor and power of a NAND2 with independent random inputs
cnt20, tot20 = p01(lambda x: 1 - (x[0] & x[1]), 2)
alpha20 = cnt20 / tot20
check('Q20: alpha = P(out was 0) x P(out is 1) = 1/4 x 3/4 = 3/16 (3 of the 16 input pairs)', (cnt20, tot20, alpha20 == 0.25 * 0.75), (3, 16, True))
computed[20] = round(alpha20 * 100e-15 * 1.0 ** 2 * 1e9 / 1e-6, 6)
close('   P = alpha C VDD^2 f (microwatts)', computed[20], 18.75, 1e-9)

# ---- the markdown file: the answer key and the "Answer:" lines of the solutions must equal the answers computed above
here = os.path.dirname(os.path.abspath(__file__))
qtext = open(os.path.join(here, '..', 'DE04_Conceptual_Questions.md'), encoding='utf-8').read()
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
check('the answer key of DE04_Conceptual_Questions.md has 20 rows', sorted(key), list(range(1, 21)))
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

print('\nall DE4 checks passed')
