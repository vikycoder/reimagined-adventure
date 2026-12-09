"""Re-checks every number in DE08_Timing_Analysis.md and DE08_Conceptual_Questions.md.

Run:  python3 verify_de08.py

Everything is computed from first principles (standard library only):
  * gate delays with unequal rise and fall times, and the shortest and longest delay of a block, are measured on an event-driven transport-delay
    simulator (de08_lib.TSim, and arith_lib.Circuit.simulate) and compared with the sum along the shortest and the longest path;
  * the critical path is found by static timing analysis (arrival times), and the false path of 2021 Q31 is exposed by simulating ALL 32 x 32 pairs
    of input vectors; the cross-coupled NAND pair of 2023 Q34 and the multiplexer loop of 2024 Q41 are simulated with the gate-level simulator of Day 7;
  * the setup time, hold time and clock-to-Q delay of a real gate-level flip-flop (the six-NAND flip-flop of Day 7) are MEASURED, then the setup and hold
    constraints are tested on that flip-flop: the smallest working clock period against the logic depth, and the largest tolerable clock skew;
  * the setup and hold formulas are compared with a flip-flop simulation that reports violations the way a data sheet defines them, on the circuits of
    2025 Q62 and 2020 Q50, on a (period, skew) grid, and on random circuits (static analysis must never be optimistic);
  * throughput and latency of shift registers and pipelines (2023 Q24) are measured by simulation;
  * the answer key of DE08_Conceptual_Questions.md is parsed from that file and compared with the 20 answers computed here.
"""
import itertools
import math
import os
import random
import re

import de07_lib as S
from de07_lib import Sim, changes
from arith_lib import Circuit, OPS
from de08_lib import TSim, sta, at, change_times, paths, path_delay


def check(name, got, want):
    assert got == want, f'{name}: got {got!r}, expected {want!r}'
    print(f'ok  {name:<108} {got!r}')


def close(name, got, want, tol=1e-9):
    assert abs(got - want) <= tol, f'{name}: got {got!r}, expected {want!r}'
    print(f'ok  {name:<108} {got:.6g}')


def letters(d):
    return ''.join(sorted(k for k, v in d.items() if v))


def mhz(period_ns):
    return 1000.0 / period_ns


rng = random.Random(2027)
computed = {}                                           # question number -> answer, filled in below

# ====================================================================================== 1. gate delays
print('== 1. Gate delays: tpLH and tpHL, the delay of a path, contamination and propagation delay of a block')


def inverter_chain(n, d_rise, d_fall):
    s = TSim()
    s.input('IN')
    prev = 'IN'
    for i in range(1, n + 1):
        s.gate(f'n{i}', 'NOT', prev, d=d_rise, d_fall=d_fall)
        prev = f'n{i}'
    return s, prev


def chain_delay(n, d_rise, d_fall):
    """(delay when the input rises, delay when the input falls) of a chain of n inverters, measured"""
    s, out = inverter_chain(n, d_rise, d_fall)
    res = []
    for new in (1, 0):
        st = s.relax({'IN': 1 - new}, {})
        w = s.run(st, [(10, 'IN', new)], 1, 0, t_end=400)
        ts = change_times(w['waves'], out)
        assert len(ts) == 1
        res.append(ts[0] - 10)
    return tuple(res)


TP_LH, TP_HL = 2, 3
check('five inverters, tpLH = 2 ns, tpHL = 3 ns: delay for a RISING input and for a FALLING input', chain_delay(5, TP_LH, TP_HL), (13, 12))
ok = True
for n in range(1, 9):
    rise_first = math.ceil(n / 2) * TP_HL + (n // 2) * TP_LH         # the first inverter output FALLS when the input rises
    fall_first = math.ceil(n / 2) * TP_LH + (n // 2) * TP_HL
    ok &= chain_delay(n, TP_LH, TP_HL) == (rise_first, fall_first)
check('n = 1..8 inverters: measured delays equal ceil(n/2)*tpHL + floor(n/2)*tpLH (input rises) and the mirror (input falls)', ok, True)
check('the shortcuts that are WRONG for the five-inverter chain: 5 x tpHL and 5 x (tpLH + tpHL)/2', (5 * TP_HL, 5 * (TP_LH + TP_HL) / 2), (15, 12.5))
# Q2: nine inverters, tpLH = 0.8 ns and tpHL = 1.2 ns (ticks of 0.1 ns): the larger of the two directions (the note's example has five inverters with 2 ns and 3 ns)
q2 = chain_delay(9, 8, 12)
check('Q2: nine inverters, tpLH = 0.8 ns, tpHL = 1.2 ns: delay for a RISING input and for a FALLING input (ns)', (q2[0] / 10, q2[1] / 10), (9.2, 8.8))
check('Q2: the wrong answers: 9 x tpHL, and 9 x the average delay (ns)', (round(9 * 1.2, 1), round(9 * (0.8 + 1.2) / 2, 1)), (10.8, 9.0))
computed[2] = max(q2) / 10.0

# a block with two paths: y = (a xor b) . c  (XOR 4 ns, AND 2 ns)
c1 = Circuit()
for n_ in 'abc':
    c1.input(n_)
c1.gate('XOR', 'a', 'b', out='x')
c1.gate('AND', 'x', 'c', out='y')
dly1 = lambda op, n: {'XOR': 4.0, 'AND': 2.0}[op]


def earliest(c, delay):
    t = {'0': 0.0, '1': 0.0}
    for n in c.inputs:
        t[n] = 0.0
    for out, op, ins in c.gates:
        t[out] = min(t[i] for i in ins) + delay(op, len(ins))
    return t


def all_pairs(c):
    vs = [dict(zip(c.inputs, b)) for b in itertools.product((0, 1), repeat=len(c.inputs))]
    return [(o, n) for o in vs for n in vs]


def settle_stats(c, delay, out, pairs=None):
    """over all pairs of input vectors (all changing at time 0): the set of first-change times, last-change times and a histogram of the last-change time"""
    firsts, lasts, hist = set(), set(), {}
    for o, n in (pairs or all_pairs(c)):
        wf = c.simulate(o, n, delay)
        tr = wf[out][1]
        last = tr[-1][0] if tr else 0.0
        hist[last] = hist.get(last, 0) + 1
        lasts.add(last)
        if tr:
            firsts.add(tr[0][0])
    return firsts, lasts, hist


tpd1, tcd1 = c1.arrival(dly1)['y'], earliest(c1, dly1)['y']
f1, l1, h1 = settle_stats(c1, dly1, 'y')
check('y = (a xor b).c with XOR 4 ns and AND 2 ns: contamination delay (shortest path c -> AND) and propagation delay (longest path a -> XOR -> AND)', (tcd1, tpd1), (2.0, 6.0))
check('   over all 8 x 8 input changes: the first output change is at 2 or 6 ns, the last at 2 or 6 ns (0 = no change at all)', (sorted(f1), sorted(l1 - {0.0})), ([2.0, 6.0], [2.0, 6.0]))
check('   number of the 64 input changes in which y does not change at all', h1[0.0], 64 - sum(v for k, v in h1.items() if k > 0))
check('   input changes in which y changes: the last change is at 2 ns in 12 of them and at 6 ns in 16 (the other 36 leave y alone)', (h1[2.0], h1[6.0], h1[0.0]), (12, 16, 36))


def random_circuit(rg, n_in=4, n_gates=9):
    c = Circuit()
    nets = [c.input(f'i{k}') for k in range(n_in)]
    for _ in range(n_gates):
        op = rg.choice(['AND', 'OR', 'NAND', 'NOR', 'XOR', 'NOT', 'MUX'])
        k = {'NOT': 1, 'MUX': 3}.get(op, 2)
        nets.append(c.gate(op, *[rg.choice(nets[-6:]) for _ in range(k)]))
    return c, nets[-1]


n_circ, n_inside, n_longest, n_shortest, n_false = 150, 0, 0, 0, 0
for _ in range(n_circ):
    c, out = random_circuit(rng)
    dtab = {op: rng.choice([1.0, 2.0, 3.0, 4.0, 5.0]) for op in OPS}
    dl = lambda op, n, dtab=dtab: dtab[op]
    lo, hi = earliest(c, dl)[out], c.arrival(dl)[out]
    firsts, lasts, _ = settle_stats(c, dl, out)
    ts = [t for t in firsts | lasts if t > 0]
    n_inside += all(lo - 1e-9 <= t <= hi + 1e-9 for t in ts)
    if ts:
        n_longest += max(ts) == hi
        n_shortest += min(ts) == lo
        n_false += max(ts) < hi
check('150 random circuits (9 gates, random delays): EVERY output change falls between the shortest-path sum and the longest-path sum', n_inside, n_circ)
print(f'      (the longest path is really reached in {n_longest} of them, the shortest in {n_shortest}; in {n_false} the longest path is never used)')
assert n_false > 0, 'expected some circuits whose longest path is false'

# ====================================================================================== 2. critical path and false paths
print('\n== 2. The critical path (arrival times) and the false path of 2021 Q31')


def q31_circuit():
    c = Circuit()
    for n_ in 'PQRST':
        c.input(n_)
    c.gate('AND', 'P', 'Q', out='g1')
    c.gate('XOR', 'Q', 'R', out='x')
    c.gate('AND', 'R', 'S', out='g2')
    c.gate('MUX', 'T', 'x', 'g2', out='m1')          # S0 = T: T = 0 passes the XOR, T = 1 passes the AND
    c.gate('AND', 'g1', 'm1', out='a3')
    c.gate('MUX', 'T', 'g1', 'a3', out='Y')
    return c


def d31(d_xor=4.0, d_and=2.0, d_mux=1.0):
    return lambda op, n: {'XOR': d_xor, 'AND': d_and, 'MUX': d_mux}[op]


c31 = q31_circuit()
arr31 = c31.arrival(d31())
check('2021 Q31: arrival times g1 (AND), x (XOR), g2 (AND), m1 (MUX), a3 (AND), Y (MUX)', tuple(arr31[k] for k in ('g1', 'x', 'g2', 'm1', 'a3', 'Y')), (2.0, 4.0, 2.0, 5.0, 7.0, 8.0))
f31, l31, h31 = settle_stats(c31, d31(), 'Y')
check('2021 Q31: longest topological path = XOR -> MUX -> AND -> MUX', arr31['Y'], 8.0)
check('2021 Q31: over all 32 x 32 = 1024 input changes the LAST change of Y happens at (histogram)', dict(sorted(h31.items())), {0.0: 696, 1.0: 27, 3.0: 192, 4.0: 31, 5.0: 30, 6.0: 48})
check('2021 Q31: the true maximum delay (key C = 6 ns) and the shortest first response', (max(l31), min(f31)), (6.0, 1.0))
check('2021 Q31: 7 ns and 8 ns never occur', (7.0 in l31, 8.0 in l31), (False, False))
key_2021_q31 = {'A': 3, 'B': 5, 'C': 6, 'D': 7}
check('2021 Q31: the option whose value is the true maximum delay', [k for k, v in key_2021_q31.items() if v == max(l31)], ['C'])
worst_pair = [(o, n) for o, n in all_pairs(c31) if Circuit.settle(c31.simulate(o, n, d31()), ['Y']) == 6.0]
check('2021 Q31: number of input changes that take the full 6 ns', len(worst_pair), 48)
print('      one of them:', worst_pair[0])


def circuit_paths(c, target):
    """every path from a primary input to `target`, as a list of nets"""
    gates = {out: (op, ins) for out, op, ins in c.gates}
    if target in gates:
        res = []
        for i in gates[target][1]:
            for p in circuit_paths(c, i):
                res.append(p + [target])
        return res
    return [[target]]


def sensitisable(c, p):
    """STATIC sensitisation: is there an input vector for which every gate on the path passes a change of its on-path input to its output?"""
    gates = {out: (op, ins) for out, op, ins in c.gates}
    for bits in itertools.product((0, 1), repeat=len(c.inputs)):
        vals = c.eval(dict(zip(c.inputs, bits)))
        good = True
        for a, b in zip(p, p[1:]):
            op, ins = gates[b]
            args = [vals[i] for i in ins]
            k = [j for j, i in enumerate(ins) if i == a][0]
            lo_, hi_ = list(args), list(args)
            lo_[k], hi_[k] = 0, 1
            if OPS[op](lo_) == OPS[op](hi_):
                good = False
                break
        if good:
            return True
    return False


plist = circuit_paths(c31, 'Y')
dly = d31()
gate_op = {out: op for out, op, ins in c31.gates}
rows = []
for p in plist:
    delay_ = sum(dly(gate_op[n_], 0) for n_ in p[1:])
    rows.append((delay_, ' -> '.join(p), sensitisable(c31, p)))
rows.sort(reverse=True)
check('2021 Q31: number of input-to-Y paths (T has two)', len(rows), 10)
for r in rows:
    print(f'      {r[0]:>4.0f} ns  {r[1]:<28} {"can be used" if r[2] else "FALSE PATH"}')
true_paths = [r for r in rows if r[2]]
check('2021 Q31: the longest path that CAN be used has the same delay as the simulation found', max(r[0] for r in true_paths), max(l31))
check('2021 Q31: the false paths (both through the XOR: Q -> XOR and R -> XOR) need T = 0 at the first MUX and T = 1 at the second',
      sorted(r[1] for r in rows if not r[2]), ['Q -> x -> m1 -> a3 -> Y', 'R -> x -> m1 -> a3 -> Y'])

# single-input changes: the delay each input really has
single = {}
vecs31 = [dict(zip(c31.inputs, b)) for b in itertools.product((0, 1), repeat=5)]
for i in c31.inputs:
    best = 0.0
    for o in vecs31:
        n_ = dict(o)
        n_[i] ^= 1
        best = max(best, Circuit.settle(c31.simulate(o, n_, d31()), ['Y']))
    single[i] = best
topo = {}
for i in c31.inputs:
    t_in = {j: -1e9 for j in c31.inputs}
    t_in[i] = 0.0
    topo[i] = c31.arrival(d31(), t_in)['Y']
check('2021 Q31: delay from each input TO Y when only that input changes: topological / real', {i: (topo[i], single[i]) for i in 'PQRST'},
      {'P': (5.0, 5.0), 'Q': (8.0, 5.0), 'R': (8.0, 6.0), 'S': (6.0, 6.0), 'T': (4.0, 4.0)})

# the variant of Q19: the AND delay is 3 ns instead of 2 ns
arr_v = c31.arrival(d31(d_and=3.0))
f_v, l_v, h_v = settle_stats(c31, d31(d_and=3.0), 'Y')
check('variant (Q19): AND = 3 ns: topological longest path / true maximum delay', (arr_v['Y'], max(l_v)), (9.0, 8.0))
computed[19] = max(l_v)


# a second false-path example (Q4): y = S . MUX(S, A xor B, A and B)    XOR 6 ns, AND 2 ns, MUX 3 ns
def q4_circuit():
    c = Circuit()
    for n_ in ('A', 'B', 'S'):
        c.input(n_)
    c.gate('XOR', 'A', 'B', out='p')
    c.gate('AND', 'A', 'B', out='q')
    c.gate('MUX', 'S', 'p', 'q', out='m')
    c.gate('AND', 'S', 'm', out='y')
    return c


c4 = q4_circuit()
d4 = lambda op, n: {'XOR': 6.0, 'AND': 2.0, 'MUX': 3.0}[op]
f4, l4, h4 = settle_stats(c4, d4, 'y')
check('Q4: y = S . MUX(S, A xor B, A and B): topological longest path / true maximum delay (XOR 6, AND 2, MUX 3)', (c4.arrival(d4)['y'], max(l4)), (11.0, 7.0))
check('Q4: the function simplifies to y = S . A . B', all(c4.eval(dict(zip(c4.inputs, b)))['y'] == (b[0] & b[1] & b[2]) for b in itertools.product((0, 1), repeat=3)), True)
computed[4] = max(l4)

# arrival times of a small netlist (the worked example of the note: c arrives at 3 ns; Q5 asks the same for d arriving at 7 ns)
c5 = Circuit()
for n_ in 'abcd':
    c5.input(n_)
c5.gate('NAND', 'a', 'b', out='g1')
c5.gate('NOR', 'g1', 'c', out='g2')
c5.gate('XOR', 'g2', 'd', out='g3')
c5.gate('AND', 'g1', 'g3', out='g4')
c5.gate('OR', 'g4', 'g2', out='o')
d5 = lambda op, n: {'NAND': 1.0, 'NOR': 2.0, 'XOR': 3.0, 'AND': 2.0, 'OR': 1.0}[op]
a5w = c5.arrival(d5, {'c': 3.0})
check('worked example of section 4: arrival times g1, g2, g3, g4, o (c arrives at 3 ns)', tuple(a5w[k] for k in ('g1', 'g2', 'g3', 'g4', 'o')), (1.0, 5.0, 8.0, 10.0, 11.0))
a5 = c5.arrival(d5, {'d': 7.0})
check('Q5: the same netlist with d arriving at 7 ns: arrival times g1, g2, g3, g4, o', tuple(a5[k] for k in ('g1', 'g2', 'g3', 'g4', 'o')), (1.0, 3.0, 10.0, 12.0, 13.0))
check('Q5: with all inputs at 0 the output would arrive at (the shortcut that ignores the late input)', c5.arrival(d5)['o'], 9.0)
computed[5] = a5['o']

# ====================================================================================== 3. loops: 2023 Q34 and 2024 Q41
print('\n== 3. Loops: the cross-coupled NAND pair (2023 Q34) and the multiplexer loop (2024 Q41)')
sl = Sim()
sl.input('A', 'B')
sl.gate('Q', 'NAND', 'A', 'Qb', delay=1.0)
sl.gate('Qb', 'NAND', 'B', 'Q', delay=1.0)
worst, osc, n_runs = 0.0, [], 0
for A0, B0, A1, B1 in itertools.product((0, 1), repeat=4):
    if (A0, B0) == (A1, B1):
        continue
    starts = []
    for force in ({'Q': 0, 'Qb': 1}, {'Q': 1, 'Qb': 0}, None):                  # the two stored bits, and the state with Q = Qb = 1 (A = B = 0)
        try:
            starts.append(sl.relax({'A': A0, 'B': B0}, force))
        except AssertionError:
            pass
    seen = set()
    for st in starts:
        key_ = (st['Q'], st['Qb'])
        if key_ in seen:
            continue
        seen.add(key_)
        stim = [(0.0, 'A', A1)] if A1 != A0 else []
        stim += [(0.0, 'B', B1)] if B1 != B0 else []
        w = sl.run(st, stim, 60.0, inertial=False)
        ch = changes(w, 'Q') + changes(w, 'Qb')
        n_runs += 1
        if len(ch) > 20:
            osc.append(((A0, B0), (A1, B1)))
        else:
            worst = max(worst, max(ch) if ch else 0.0)
check('2023 Q34: the largest settling time over every change of A or B from every stable state (NAND delay 1 ns) = key 2 ns', worst, 2.0)
check('2023 Q34: the one change that does NOT settle: both inputs go from 0 to 1 together (equal delays: the release race of Day 7)', osc, [((0, 0), (1, 1))])
print(f'      ({n_runs} runs)')
computed[6] = None


def mux_osc(d_mux, d_inv):
    s = Sim()
    s.input('S')
    s.gate('Yb', 'NOT', 'Y', delay=float(d_inv))
    s.gate('Y', 'MUX', 'S', 'Y', 'Yb', delay=float(d_mux))
    res = []
    for y0 in (0, 1):
        st = s.relax({'S': 0}, {'Y': y0, 'Yb': 1 - y0})
        w0 = s.run(st, [], 400.0, inertial=False)                   # S = 0 all the time: the loop must hold
        assert changes(w0, 'Y') == []
        w = s.run(st, [(5.0, 'S', 1)], 400.0, inertial=False)
        wi = s.run(st, [(5.0, 'S', 1)], 400.0, inertial=True)
        ch = changes(w, 'Y')
        assert ch == changes(wi, 'Y')
        gaps = {round(b - a, 9) for a, b in zip(ch, ch[1:])}
        assert len(gaps) == 1
        res.append((ch[0] - 5.0, gaps.pop()))
    return res


r41 = mux_osc(10, 0)
check('2024 Q41: MUX 10 ns, inverter 0 ns, S = 1: (first change after S rises, time between changes) for both starting values of Y', r41, [(10.0, 10.0)] * 2)
check('2024 Q41: period = 2 x 10 ns = 20 ns, frequency (MHz): key B = 50 MHz square wave (not 100 MHz)', (2 * r41[0][1], mhz(2 * r41[0][1])), (20.0, 50.0))
r6 = mux_osc(4, 1)
check('Q6: MUX 4 ns, inverter 1 ns: the loop delay is 5 ns, the period 10 ns, the frequency (MHz)', (r6[0][1], 2 * r6[0][1], mhz(2 * r6[0][1])), (5.0, 10.0, 100.0))
computed[6] = mhz(2 * r6[0][1])
s_ring = Sim()
s_ring.input('EN')
s_ring.gate('r1', 'NAND', 'EN', 'r7', delay=0.15)
for i in range(2, 8):
    s_ring.gate(f'r{i}', 'NOT', f'r{i - 1}', delay=0.15)
st_ring = s_ring.relax({'EN': 0})
w_ring = s_ring.run(st_ring, [(1.0, 'EN', 1)], 30.0, inertial=False)
rise_ring = [t for t, v in w_ring['r7'][1:] if v == 1]
per_ring = round(rise_ring[-1] - rise_ring[-2], 9)
close('P6: ring of 7 inverting gates of 0.15 ns: period = 2 x 7 x 0.15 ns (verified on the ring)', per_ring, 2.1, 1e-9)
check('P6: its frequency in MHz (to two decimals)', round(mhz(per_ring), 2), 476.19)

# ====================================================================================== 4. measuring tcq, tsu and th on a gate-level flip-flop
print('\n== 4. Measuring tcq, tsu and th on a gate-level flip-flop: the six-NAND flip-flop of Day 7 (transport delays, one gate delay d = 20 ticks)')
U = 20.0                      # one gate delay in ticks, so that a scan can move in steps of d/20 with exact arithmetic


def dff_trial(d0, lead):
    """a D change from d0 to 1 - d0 happens `lead` ticks BEFORE the rising clock edge (lead < 0: after it); what ends up in Q?"""
    s = Sim()
    s.input('D', 'CLK')
    S.dff_edge(s, 'D', 'CLK', d=U)
    st = s.relax({'D': d0, 'CLK': 0}, {'Q': d0, 'Qb': 1 - d0})
    t_c = 20 * U
    w = s.run(st, sorted([(t_c, 'CLK', 1), (t_c - lead, 'D', 1 - d0)]), 90 * U, inertial=False)
    n_q, q_end = len(w['Q']) - 1, w['Q'][-1][1]
    if n_q == 0 and q_end == d0:
        return 'old'
    if n_q == 1 and q_end == 1 - d0:
        return 'new'
    return 'unresolved'


def aperture(d0):
    res = {x: dff_trial(d0, x) for x in range(-3 * 20, 3 * 20 + 1)}
    old = [x for x, v in res.items() if v == 'old']
    new = [x for x, v in res.items() if v == 'new']
    unres = [x for x, v in res.items() if v == 'unresolved']
    # the three zones must be contiguous: old ... unresolved ... new
    assert max(old) < min(unres) and max(unres) < min(new)
    assert sorted(old + unres + new) == sorted(res)
    return -max(old) / U, min(new) / U, (min(unres) / U, max(unres) / U)         # (hold, setup, open interval of the unresolved zone) in gate delays


hold_r, setup_r, zone_r = aperture(0)          # D rises
hold_f, setup_f, zone_f = aperture(1)          # D falls
check('six-NAND flip-flop, D RISES: hold time, setup time (in gate delays); D must stay put from `setup` before to `hold` after the edge', (hold_r, setup_r), (1.0, 1.0))
check('six-NAND flip-flop, D FALLS: hold time, setup time (in gate delays)', (hold_f, setup_f), (0.0, 2.0))
check('   the unresolved zone (D changes inside it: the output oscillates, runt pulses): rising D, falling D (gate delays, open intervals)', (zone_r, zone_f), (((-0.95, 0.95)), ((0.05, 1.95))))
TSU, TH = max(setup_r, setup_f), max(hold_r, hold_f)
check('   worst-case setup time and hold time of this flip-flop (gate delays)', (TSU, TH), (2.0, 1.0))


def dff_cq():
    out = {}
    for d in (1, 0):
        s = Sim()
        s.input('D', 'CLK')
        S.dff_edge(s, 'D', 'CLK', d=1.0)
        st = s.relax({'D': d, 'CLK': 0}, {'Q': 1 - d, 'Qb': d})
        w = s.run(st, [(20.0, 'CLK', 1)], 60.0, inertial=False)
        out['Q rises' if d else 'Q falls'] = (changes(w, 'Q')[0] - 20.0, changes(w, 'Qb')[0] - 20.0)
    return out


cq = dff_cq()
check('six-NAND flip-flop: clock-to-Q delay (gate delays) when Q rises and when Q falls (and Q-bar in the same event)', cq, {'Q rises': (2.0, 3.0), 'Q falls': (3.0, 2.0)})
TCQ_MIN, TCQ_MAX = 2.0, 3.0


def shift2(d1, skew):
    """two six-NAND flip-flops in series, the second one clocked `skew` ticks later; data d1 is waiting at D1 and Q1 = Q2 = 1 - d1; one clock pulse"""
    s = Sim()
    s.input('D1', 'CLK')
    s.gate('CLK2', 'BUF', 'CLK', delay=float(skew))
    S.dff_edge(s, 'D1', 'CLK', 'Q1', 'Q1b', d=U, pre='a_')
    S.dff_edge(s, 'Q1', 'CLK2', 'Q2', 'Q2b', d=U, pre='b_')
    old = 1 - d1
    st = s.relax({'D1': d1, 'CLK': 0}, {'Q1': old, 'Q1b': d1, 'Q2': old, 'Q2b': d1})
    w = s.run(st, [(20 * U, 'CLK', 1)], 90 * U, inertial=False)
    assert w['Q1'][-1][1] == d1
    n2, q2 = len(w['Q2']) - 1, w['Q2'][-1][1]
    if n2 == 0 and q2 == old:
        return 'correct'
    if n2 == 1 and q2 == d1:
        return 'race-through'
    return 'unresolved'


def skew_zones(d1):
    res = {k: shift2(d1, k) for k in range(0, 121)}
    ok = [k for k, v in res.items() if v == 'correct']
    race = [k for k, v in res.items() if v == 'race-through']
    unres = [k for k, v in res.items() if v == 'unresolved']
    assert max(ok) < min(unres) and max(unres) < min(race) and sorted(ok + unres + race) == sorted(res)
    return max(ok) / U, min(race) / U


check('two six-NAND flip-flops, data RISING: largest skew with correct shifting, smallest skew with race-through (gate delays)', skew_zones(1), (1.0, 3.0))
check('two six-NAND flip-flops, data FALLING: the same two numbers', skew_zones(0), (3.0, 5.0))
check('   hold formula: skew <= tcq(min) - th gives 2 - 1 = 1 for rising data and 3 - 0 = 3 for falling data (per direction); worst case', (cq['Q rises'][0] - hold_r, cq['Q falls'][0] - hold_f, TCQ_MIN - TH), (1.0, 3.0, 1.0))


def pipe_ok(k, T, duty=0.5, n_cyc=14):
    """FF1 toggles (D = Q1b); its output goes through k unit-delay buffers to FF2, which must hold Q1 delayed by one cycle"""
    s = Sim()
    s.input('CLK')
    S.dff_edge(s, 'Q1b', 'CLK', 'Q1', 'Q1b', d=1.0, pre='a_')
    prev = 'Q1'
    for i in range(k):
        s.gate(f'c{i}', 'BUF', prev, delay=1.0)
        prev = f'c{i}'
    S.dff_edge(s, prev, 'CLK', 'Q2', 'Q2b', d=1.0, pre='b_')
    st = s.relax({'CLK': 0}, {'Q1': 0, 'Q1b': 1, 'Q2': 0, 'Q2b': 1})
    t0, stim = 40.0, []
    for j in range(n_cyc):
        stim += [(t0 + j * T, 'CLK', 1), (t0 + j * T + duty * T, 'CLK', 0)]
    w = s.run(st, stim, t0 + n_cyc * T + 40, inertial=False)
    for j in range(1, n_cyc + 1):
        tt = t0 + j * T - 1e-6 if j < n_cyc else t0 + n_cyc * T + 30
        if at_(w, 'Q1', tt) != j % 2 or at_(w, 'Q2', tt) != (j - 1) % 2:
            return False
    return len(w['Q2']) - 1 == n_cyc - 1


def at_(w, net, t):
    val = w[net][0][1]
    for (tt, vv) in w[net]:
        if tt <= t:
            val = vv
        else:
            break
    return val


def min_T(k):
    grid = [3.0 + 0.25 * i for i in range(0, 53)]
    ok = [pipe_ok(k, T) for T in grid]
    best = None
    for i in range(len(grid) - 1, -1, -1):
        if ok[i]:
            best = grid[i]
        else:
            break
    return best


tmin_k = {k: min_T(k) for k in (1, 2, 3, 4, 6, 8)}
pred_k = {k: TCQ_MAX + k + TSU for k in tmin_k}
check('six-NAND pipeline, k unit-delay gates between two flip-flops: smallest working period (gate delays), measured', tmin_k, {1: 6.0, 2: 7.0, 3: 8.0, 4: 9.0, 6: 11.0, 8: 13.0})
check('   the setup formula T = tcq(max) + logic + tsu(max) = 3 + k + 2 predicts exactly these', pred_k, tmin_k)
check('   with D wired straight to Q-bar (k = 0) this model needs more than 5: the period depends on the duty cycle too (not covered by tcq, tsu, th)', min_T(0), 5.5)

# ====================================================================================== 5. the setup constraint and f_max, on the circuits of the questions
print('\n== 5. The setup constraint and the maximum clock frequency: formula and simulation (ticks of 1 ns unless stated)')


def find_min_period(build, input_names, input_offset, t_lo, t_hi, n_bits=6, n_edges=8):
    """smallest T such that no T' >= T (up to t_hi) gives a SETUP violation for ANY initial state of the flip-flops and ANY input sequence of n_bits bits"""
    sim0 = build()
    qs = list(sim0.ffs)
    cases = [(dict(zip(qs, qv)), bits) for qv in itertools.product((0, 1), repeat=len(qs)) for bits in itertools.product((0, 1), repeat=n_bits)]
    ok = {}
    for T in range(t_lo, t_hi + 1):
        good = True
        for q0, bits in cases:
            s = build()
            st = s.relax({n: bits[0] for n in input_names}, q0)
            stim = [(k * T + input_offset, n, b) for k, b in enumerate(bits) for n in input_names]
            if s.run(st, stim, T, n_edges)['setup']:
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


def build_2025():
    s = TSim()
    s.input('X')
    s.ff('Q1', 'D1', tcq=2, tsu=2, th=0)             # flip-flop 1: D1 = X . Q2
    s.ff('Q2', 'Q1', tcq=2, tsu=2, th=0)             # flip-flop 2: D = Q1
    s.gate('D1', 'AND', 'Q2', 'X', d=1)
    return s


def build_2020():
    s = TSim()
    s.input('IN')
    s.ff('Q1', 'Q2', tcq=3, tsu=5, th=1)             # flip-flop 1: D = Q2
    s.ff('Q2', 'N', tcq=8, tsu=4, th=3)              # flip-flop 2: D = NAND(XOR(Q1, IN), IN)
    s.gate('Xo', 'XOR', 'Q1', 'IN', d=2)
    s.gate('N', 'NAND', 'Xo', 'IN', d=2)
    return s


s25, s20 = build_2025(), build_2020()
r25, r20 = sta(s25, {'X': 2}), sta(s20, {'IN': 3})
check('2025 Q62: static analysis: setup period needed by each flip-flop (FF1 via Q2 -> AND, FF2 via Q1) and the smallest period (ns)',
      (r25['ff']['Q1']['setup_T'], r25['ff']['Q2']['setup_T'], r25['t_min']), (5, 4, 5))
check('2025 Q62: paths ending at D1: delays through the gates', sorted(path_delay(s25, p) for p in paths(s25, 'D1')), [1, 1])
check('2025 Q62: simulation (all 4 initial states x 64 input sequences): the smallest period with no setup violation', find_min_period(build_2025, ['X'], 2, 1, 12), 5)
check('2025 Q62: hold slacks of the two flip-flops with th = 0 (ns)', (r25['ff']['Q1']['hold_slack'], r25['ff']['Q2']['hold_slack']), (3, 2))
check('2025 Q62: f_max = 1000 / 5 ns (MHz), key 200', mhz(r25['t_min']), 200.0)
check('2020 Q50: static analysis: FF1 (D = Q2: tcq2 + tsu1), FF2 (D = NAND(XOR(Q1, IN), IN): tcq1 + 2 + 2 + tsu2) and the smallest period (ns)',
      (r20['ff']['Q1']['setup_T'], r20['ff']['Q2']['setup_T'], r20['t_min']), (13, 11, 13))
check('2020 Q50: simulation (all 4 initial states x 64 input sequences): the smallest period with no setup violation', find_min_period(build_2020, ['IN'], 3, 1, 20), 13)
check('2020 Q50: hold slacks (FF1 via Q2: 8 - 1; FF2 via Q1 and IN: 5 - 3) in ns', (r20['ff']['Q1']['hold_slack'], r20['ff']['Q2']['hold_slack']), (7, 2))
close('2020 Q50: f_max = 1000 / 13 ns (MHz), key 76 to 77', mhz(r20['t_min']), 76.923077, 1e-6)
check('2020 Q50: the wrong answers: same flip-flop for both terms of the sum (FF1: 3 + 5 + logic 4; FF2: 8 + 4 + 0) and ignoring tcq of the launching flip-flop', (3 + 4 + 5, 8 + 4, 8 + 5 - 8), (12, 12, 5))
check('2020 Q50: round(f_max) = 77 lies inside the official range 76 to 77', 76 <= round(mhz(13)) <= 77, True)

# the input IN: any arrival 1 to 5 ns after the edge leaves the answer unchanged (the question gives no timing for IN)
arrivals_ok = [a for a in range(0, 10) if sta(s20, {'IN': a})['t_min'] == 13 and min(v['hold_slack'] for v in sta(s20, {'IN': a})['ff'].values()) >= 0]
check('2020 Q50: arrival times of IN (ns after the edge) for which T = 13 ns works and hold is met', arrivals_ok, [1, 2, 3, 4, 5])

# the formula with skew on a single path, against the simulation on a (period, skew) grid (ticks of 0.5 ns)
TCQ_, TL_, TSU_, TH_ = 4, 6, 2, 2                                                  # 2 ns, 3 ns, 1 ns, 1 ns


def r2r_pass(T, skew):
    s = TSim()
    s.input('IN')
    s.ff('QA', 'IN', tcq=TCQ_, tsu=TSU_, th=TH_)
    s.gate('L', 'BUF', 'QA', d=TL_)
    s.ff('QB', 'L', tcq=TCQ_, tsu=TSU_, th=TH_, skew=skew)
    bits = [1, 0, 1, 1, 0, 0, 1, 0, 1, 0]
    st = s.relax({'IN': 0}, {'QA': 0, 'QB': 0})
    res = s.run(st, [(k * T + 4, 'IN', b) for k, b in enumerate(bits)], T, len(bits))
    bad = [v for v in res['setup'] + res['hold'] if v[0] == 'QB']
    sa, sb = [v for _, v in res['samples']['QA']], [v for _, v in res['samples']['QB']]
    functional = all(sb[k] == sa[k - 1] for k in range(2, len(bits)))
    return (not bad) and functional


def formula_pass(T, skew):
    return T >= TCQ_ + TL_ + TSU_ - skew and skew <= TCQ_ + TL_ - TH_


grid, mism, n_pass = [], 0, 0
for T in range(6, 25):
    for skew in range(-6, 13):                         # up to 6 ns of skew, so that BOTH constraints (setup: T >= 12 - skew, hold: skew <= 8) are crossed
        if skew >= T:
            continue
        a, b = r2r_pass(T, skew), formula_pass(T, skew)
        mism += a != b
        n_pass += a
        grid.append((T, skew, a))
check('(period, skew) grid: points where the simulation (violation windows AND the captured data) disagrees with the two formulas', mism, 0)
print(f'      ({len(grid)} grid points, {n_pass} of them work; T >= 6 ns - skew and skew <= 4 ns, in units of 0.5 ns: T >= 12 - skew, skew <= 8)')
check('   size of the grid and the number of working points (skew from -3 to +6 ns, period from 3 to 12 ns, in steps of 0.5 ns; points with skew >= period are left out)', (len(grid), n_pass), (333, 201))
check('   the working points are exactly those inside both limits: the setup line T = 6 - skew and the hold limit skew = 4 ns', sorted((T, k) for (T, k, a) in grid if a) == sorted((T, k) for (T, k, a) in grid if T >= 12 - k and k <= 8), True)
check('skew example of the note: 2 ns + 3 ns + 1 ns = 6 ns at zero skew; with the capture clock 1 ns late the period drops to 5 ns; hold limit 2 + 3 - 1 = 4 ns',
      (TCQ_ + TL_ + TSU_) / 2, 6.0)

# random circuits: static analysis must never be optimistic
n_c, n_setup_ok, n_tight, n_hold_ok_runs, n_hold_cases, n_zero_skew = 0, 0, 0, 0, 0, 0


def random_sync(rg):
    # th >= 1 tick on purpose: with th = 0 a data change exactly AT the clock edge is the one boundary case the simulator and the zero-slack convention treat differently
    s = TSim()
    s.input('x0', 'x1')
    n_q = rg.choice([2, 3])
    qs = [f'q{i}' for i in range(n_q)]
    nets = ['x0', 'x1'] + qs
    for g in range(rg.randint(2, 5)):
        op = rg.choice(['AND', 'OR', 'NAND', 'NOR', 'XOR', 'NOT'])
        k = 1 if op == 'NOT' else 2
        out = f'g{g}'
        s.gate(out, op, *[rg.choice(nets) for _ in range(k)], d=rg.randint(1, 5))
        nets.append(out)
    for q in qs:
        s.ff(q, rg.choice(nets[2:]), tcq=rg.randint(1, 4), tsu=rg.randint(0, 3), th=rg.randint(1, 2), skew=rg.randint(-2, 2) * rg.choice([0, 1]))
    return s


def dyn_violations(s, T, n_cases=24, n_edges=10):
    r_ = random.Random(T)
    qs = list(s.ffs)
    setup_v = hold_v = 0
    for _ in range(n_cases):
        q0 = {q: r_.randint(0, 1) for q in qs}
        bits = {n: [r_.randint(0, 1) for _ in range(n_edges)] for n in ('x0', 'x1')}
        st = s.relax({n: bits[n][0] for n in bits}, q0)
        stim = [(k * T, n, bits[n][k]) for k in range(n_edges) for n in bits]
        res = s.run(st, stim, T, n_edges)
        setup_v += len(res['setup'])
        hold_v += len(res['hold'])
    return setup_v, hold_v


n_hold_met = 0
for _ in range(160):
    s = random_sync(rng)
    r = sta(s)
    n_c += 1
    if not all(v['hold_slack'] >= 0 for v in r['ff'].values()):
        continue                                       # a hold problem can also show up as a window violation at the same edge: judge setup only where hold is met
    n_hold_met += 1
    t_min = max(1, math.ceil(r['t_min']))
    sv, hv = dyn_violations(s, t_min)
    n_setup_ok += sv == 0
    n_hold_ok_runs += hv == 0
    if all(f['skew'] == 0 for f in s.ffs.values()):
        n_zero_skew += 1
        assert r['t_min'] >= max(f['tsu'] + f['th'] for f in s.ffs.values()), 'T >= tsu + th must follow from the two constraints'
    if t_min > 1:
        sv2, _ = dyn_violations(s, t_min - 1)
        n_tight += sv2 > 0
check('random synchronous circuits whose static hold slack is non-negative everywhere: simulations with NO hold violation (any input, any state)', (n_hold_ok_runs, n_hold_met), (n_hold_met, n_hold_met))
check('   the same circuits simulated at the period given by static analysis: runs with NO setup violation', (n_setup_ok, n_hold_met), (n_hold_met, n_hold_met))
print(f'      ({n_hold_met} of {n_c} random circuits met hold; one tick shorter than the static period a setup violation appears in {n_tight} of them: in the rest the longest path is never used or the sequences did not excite it)')
print(f'      ({n_zero_skew} circuits had zero skew; in each, T_min >= tsu + th as the two inequalities require)')

# ====================================================================================== 6. pipelines, shift registers, throughput and latency
print('\n== 6. Shift registers and pipelines: throughput and latency (2023 Q24)')


def chain_ffs(n_ff, T, tcq, tsu, th, offset, bits, n_extra=6):
    """n_ff flip-flops in series (D0 = IN) plus one 'receiver' flip-flop that reads the last output; bit k is applied `offset` ticks after edge k"""
    s = TSim()
    s.input('IN')
    prev = 'IN'
    for i in range(n_ff + 1):
        s.ff(f'Q{i}', prev, tcq=tcq, tsu=tsu, th=th)
        prev = f'Q{i}'
    st = s.relax({'IN': bits[0]}, {f'Q{i}': 0 for i in range(n_ff + 1)})
    res = s.run(st, [(k * T + offset, 'IN', b) for k, b in enumerate(bits)], T, len(bits) + n_extra)
    return s, res


T_ = 10                                                      # 1 tick = 0.1 ns, so the clock period of 2023 Q24 (1 GHz) is 10 ticks
bits24 = [rng.randint(0, 1) for _ in range(48)]
s24, r24 = chain_ffs(3, T_, tcq=3, tsu=2, th=1, offset=4, bits=bits24)
check('2023 Q24: three D flip-flops in series at 1 GHz (clock-to-Q 0.3 ns, setup 0.2 ns, hold 0.1 ns): any setup or hold violation', (r24['setup'], r24['hold']), ([], []))
cap0 = [v for _, v in r24['samples']['Q0']]                  # what the first flip-flop captured at edges 0, 1, 2, ...
cap2 = [v for _, v in r24['samples']['Q2']]                  # what the third flip-flop captured
rec = [v for _, v in r24['samples']['Q3']]                   # what the circuit that READS the output captures
check('2023 Q24: bit k reaches the first flip-flop at edge k + 1 (the clock edge that follows its arrival), all 48 bits', cap0[1:1 + len(bits24)] == bits24, True)
check('2023 Q24: the receiver captures the bit that the first flip-flop captured 3 edges earlier, for every bit (no bit lost, none repeated)',
      [rec[m] for m in range(4, 4 + len(bits24) - 3)] == bits24[:len(bits24) - 3], True)
check('   the third flip-flop holds that bit after the edge before, i.e. 2 edges after the first one captured it', [cap2[m] for m in range(3, 3 + len(bits24) - 2)] == bits24[:len(bits24) - 2], True)
# throughput: the number of output bits per second = the number of clock edges per second
period_ns = T_ / 10
check('2023 Q24: throughput = 1 bit per clock period = 1000 / 1 ns (Mbit/s), latency = 3 periods = 3 ns', (1000.0 / period_ns, 3 * period_ns), (1000.0, 3.0))
check('2023 Q24: the other options: (B) 333.33 Mbit/s and 1 ns is the answer if the three flip-flops are read as ONE 3-ns block; (C) 2000 would need both clock edges',
      (round(1000.0 / (3 * period_ns), 2), 1000.0 / period_ns), (333.33, 1000.0))
computed['q24'] = (1000.0 / period_ns, 3 * period_ns)

# a pipeline of k stages: the smallest period by simulation, against tcq + L/k + tsu
TICK = 0.5                                                   # ns per tick in this section


def pipeline_sim(seg, tcq, tsu, th, T, bits, offset=2):
    """registers R0 .. Rk, segment i (a buffer of seg[i] ticks) between R(i) and R(i+1); input applied `offset` ticks after each edge"""
    s = TSim()
    s.input('IN')
    s.ff('R0', 'IN', tcq=tcq, tsu=tsu, th=th)
    prev = 'R0'
    for i, d_ in enumerate(seg):
        s.gate(f'L{i}', 'BUF', prev, d=d_)
        s.ff(f'R{i + 1}', f'L{i}', tcq=tcq, tsu=tsu, th=th)
        prev = f'R{i + 1}'
    st = s.relax({'IN': bits[0]}, {f'R{i}': 0 for i in range(len(seg) + 1)})
    return s, s.run(st, [(k * T + offset, 'IN', b) for k, b in enumerate(bits)], T, len(bits) + len(seg) + 2)


def pipeline_min_T(seg, tcq, tsu, th=1, t_hi=80):
    streams = [[k % 2 for k in range(30)]] + [[rng.randint(0, 1) for _ in range(30)] for _ in range(3)]
    ok = {}
    for T in range(1, t_hi + 1):
        good = True
        for bits in streams:
            _, r = pipeline_sim(seg, tcq, tsu, th, T, bits)
            if r['setup'] or r['hold']:
                good = False
                break
        ok[T] = good
    best = None
    for T in range(t_hi, 0, -1):
        if ok[T]:
            best = T
        else:
            break
    return best


L_, TCQ_P, TSU_P = 24, 2, 1                                  # 12 ns of logic, tcq 1 ns, tsu 0.5 ns, in ticks of 0.5 ns
table = {}
for k in (1, 2, 3, 4, 6, 12):
    t_sim = pipeline_min_T([L_ // k] * k, TCQ_P, TSU_P)
    t_form = TCQ_P + L_ // k + TSU_P
    assert t_sim == t_form, (k, t_sim, t_form)
    T_ns = t_sim * TICK
    table[k] = (T_ns, round(1000.0 / T_ns, 2), k * T_ns)
check('pipeline of 12 ns of logic in k equal stages (tcq 1 ns, tsu 0.5 ns): smallest working period by simulation = tcq + 12/k + tsu, for k = 1, 2, 3, 4, 6, 12',
      {k: v[0] for k, v in table.items()}, {1: 13.5, 2: 7.5, 3: 5.5, 4: 4.5, 6: 3.5, 12: 2.5})
check('   throughput (MHz) 1000 / T', {k: v[1] for k, v in table.items()}, {1: 74.07, 2: 133.33, 3: 181.82, 4: 222.22, 6: 285.71, 12: 400.0})
check('   latency = k x T (ns)', {k: v[2] for k, v in table.items()}, {1: 13.5, 2: 15.0, 3: 16.5, 4: 18.0, 6: 21.0, 12: 30.0})
speedup = {k: round(table[1][0] / table[k][0], 3) for k in table}
check('   speed-up of the clock frequency relative to k = 1 (always below k, and below (L + overhead)/overhead = 9)', speedup, {1: 1.0, 2: 1.8, 3: 2.455, 4: 3.0, 6: 3.857, 12: 5.4})
assert all(speedup[k] < k for k in speedup if k > 1) and all(v < 9 for v in speedup.values())
assert all(table[k][2] > table[1][2] for k in table if k > 1)
computed['table'] = table

# Q17 / P5 numbers
for (L0, k0, o0, want) in ((18, 3, 2, (8.0, 20.0, 2.5)), (24, 4, 2, (8.0, 26.0, 3.25))):
    seg0 = [int(L0 / TICK) // k0] * k0
    t_pipe = pipeline_min_T(seg0, int(o0 / 2 / TICK), int(o0 / 2 / TICK)) * TICK
    t_one = pipeline_min_T([int(L0 / TICK)], int(o0 / 2 / TICK), int(o0 / 2 / TICK), t_hi=120) * TICK
    check(f'pipeline: {L0} ns of logic, {k0} equal stages, tcq + tsu = {o0} ns: (period with the stages, period without, speed-up)', (t_pipe, t_one, t_one / t_pipe), want)
computed[17] = 20.0 / 8.0

# Q20: unequal stages 3, 5, 4 ns and tcq + tsu = 1 ns (ticks of 0.5 ns: tcq = tsu = 1)
seg20 = [6, 10, 8]
t20 = pipeline_min_T(seg20, 1, 1)
check('Q20: stages of 3, 5 and 4 ns, tcq + tsu = 1 ns: the smallest period (ns) is set by the 5 ns stage', t20 * TICK, 6.0)
bits20 = [rng.randint(0, 1) for _ in range(40)]
_, r20p = pipeline_sim(seg20, 1, 1, 1, t20, bits20)
cap = {n: [v for _, v in r20p['samples'][n]] for n in ('R0', 'R3')}
check('Q20: at that period R3 captures, at edge m + 3, the bit that R0 captured at edge m: latency = 3 periods', [cap['R3'][m + 3] for m in range(0, 30)] == [cap['R0'][m] for m in range(0, 30)], True)
check('Q20: latency = 3 x 6 ns = 18 ns (not 3 + 5 + 4 = 12 ns, not 12 + 3 = 15 ns)', (3 * t20 * TICK, 3 + 5 + 4, 3 + 5 + 4 + 3), (18.0, 12, 15))
computed[20] = 3 * t20 * TICK

# ====================================================================================== 7. a real data sheet
print('\n== 7. A real data sheet: SN74HC74 (Texas Instruments SCLS094F), numbers copied from the PDF')
HC = {  # (VCC, temperature range): (tw of CLK, listed fclock, tsu of data, tpd CLK to Q max)
    ('2 V', '25 C'): (80, 6, 100, 175), ('4.5 V', '25 C'): (16, 31, 20, 35), ('6 V', '25 C'): (14, 36, 17, 30),
    ('2 V', '-40 to 85 C'): (100, 5, 125, 220), ('4.5 V', '-40 to 85 C'): (20, 25, 25, 44), ('6 V', '-40 to 85 C'): (17, 29, 21, 39)}
check('HC74: the listed fclock equals round(1000 / (2 x tw)) in all six columns (so it is a clock pulse-width limit)',
      all(round(1000.0 / (2 * v[0])) == v[1] for v in HC.values()), True)
chain_limit = {k: round(1000.0 / (v[3] + v[2]), 2) for k, v in HC.items()}
check('HC74: the limit of a circuit that feeds Q back to a D input (T >= tpd + tsu, no hold problem because th = 0): MHz, six columns', chain_limit,
      {('2 V', '25 C'): 3.64, ('4.5 V', '25 C'): 18.18, ('6 V', '25 C'): 21.28, ('2 V', '-40 to 85 C'): 2.9, ('4.5 V', '-40 to 85 C'): 14.49, ('6 V', '-40 to 85 C'): 16.67})
check('HC74: that limit is below the listed fclock in every column', all(chain_limit[k] < HC[k][1] for k in HC), True)
check('HC74: toggle circuit at 4.5 V and 25 C: period 1000 / 31 = 32.3 ns is shorter than tpd + tsu = 35 + 20 = 55 ns', (round(1000.0 / 31, 1), 35 + 20), (32.3, 55))

# ====================================================================================== 8. flip-flop timing windows, skew, hold and setup on a pair of flip-flops (Q9 to Q16, P4)
print('\n== 8. Setup, hold and skew on a pair of flip-flops (ticks of 0.1 ns)')


def two_ff(tcq_r, tcq_f, d_r, d_f, tsu, th, skew):
    """IN -> Q1 -> BUF(rise d_r, fall d_f) -> Q2; Q2's clock arrives `skew` ticks after Q1's.  Q1 has no setup or hold time of its own."""
    s = TSim()
    s.input('IN')
    s.ff('Q1', 'IN', tcq=tcq_r, tcq_fall=tcq_f)
    s.gate('L', 'BUF', 'Q1', d=d_r, d_fall=d_f)
    s.ff('Q2', 'L', tcq=tcq_r, tcq_fall=tcq_f, tsu=tsu, th=th, skew=skew)
    return s


STREAMS = [[k % 2 for k in range(24)], [0, 0, 1, 1] * 6, [1, 0, 0, 1, 0, 1, 1, 0, 1, 1, 0, 0, 0, 1, 0, 1, 1, 0, 0, 1, 1, 1, 0, 1]]


def two_ff_ok(params, T, with_reasons=False):
    """True when no setup or hold violation is reported for Q2 AND Q2 captures, at every edge, what Q1 captured one edge earlier"""
    bad = []
    for bits in STREAMS:
        s = two_ff(*params)
        st = s.relax({'IN': bits[0]}, {'Q1': 0, 'Q2': 0})
        res = s.run(st, [(k * T + 2, 'IN', b) for k, b in enumerate(bits)], T, len(bits))
        v = res['setup'] + res['hold']
        q1 = [x for _, x in res['samples']['Q1']]
        q2 = [x for _, x in res['samples']['Q2']]
        func = all(q2[m] == q1[m - 1] for m in range(2, len(bits)))
        if any(x[0] == 'Q2' for x in v):
            bad.append('window')
        if not func:
            bad.append('data')
    return (not bad, sorted(set(bad))) if with_reasons else not bad


def last_good(params, t_lo, t_hi):
    """smallest T such that every T' in [T, t_hi] works"""
    best = None
    for T in range(t_hi, t_lo - 1, -1):
        if two_ff_ok(params, T):
            best = T
        else:
            break
    return best


# Q9: the window of a flip-flop with tsu = 2 ns and th = 0.5 ns (ticks of 0.1 ns: 20 and 5), edge at t = 100 ticks (the note's figure 7 has 3 ns and 1 ns)
def offset_test(off):
    s = TSim()
    s.input('D')
    s.ff('Q', 'D', tcq=20, tsu=20, th=5)
    st = s.relax({'D': 0}, {'Q': 0})
    res = s.run(st, [(100 + off, 'D', 1)], 100, 3)
    legal = not (res['setup'] or res['hold'])
    captured_new = [v for t, v in res['samples']['Q'] if t == 100][0] == 1
    return legal, captured_new


win = {off: offset_test(off) for off in range(-30, 11)}
check('Q9: tsu = 2 ns, th = 0.5 ns: D rises at an offset (ns) from the edge: (legal, new value captured)',
      {k / 10: win[k] for k in (-30, -20, -19, -10, 0, 2, 5, 6)},
      {-3.0: (True, True), -2.0: (True, True), -1.9: (False, True), -1.0: (False, True), 0.0: (False, True), 0.2: (False, False), 0.5: (True, False), 0.6: (True, False)})
check('   the forbidden offsets are exactly those strictly between -2 ns and +0.5 ns (the aperture, 2.5 ns wide)', sorted(k for k, v in win.items() if not v[0]), list(range(-19, 5)))
computed[9] = letters({'A': win[-20][0] and win[-20][1], 'B': win[-10][0], 'C': win[5][0] and not win[5][1], 'D': win[2][0]})

# Q10: static timing analysis
t_loop = TSim()
t_loop.input('X')
t_loop.gate('a', 'AND', 'X', 'b', d=1)
t_loop.gate('b', 'NOT', 'a', d=1)
try:
    sta(t_loop)
    loop_rejected = False
except AssertionError:
    loop_rejected = True
check('Q10: a combinational loop makes the static analysis stop (there is no longest path to report)', loop_rejected, True)
# statements about static timing analysis
sta_random_sound = n_inside == n_circ                                    # section 1: every simulated output change lay between the shortest-path and longest-path sums
sta_overestimates = arr31['Y'] > max(l31)                                # section 2: 8 ns (static) against 6 ns (the real maximum over all 1024 input changes)
real_delays_vary = len(h31) > 2                                          # the real delay depends on the input change (histogram of 6 different values); the static answer is one number
check('Q10: the static answer (8 ns) is one number, the real delay of the same circuit takes several values depending on the input change (no input vectors are needed)',
      (arr31['Y'], sorted(h31)), (8.0, [0.0, 1.0, 3.0, 4.0, 5.0, 6.0]))
computed[10] = letters({'A': False, 'B': sta_random_sound, 'C': sta_overestimates, 'D': loop_rejected})

# Q7 and Q8: the cross-coupled NAND pair with other gate delays
def nand_pair_stats(delay):
    sl_ = Sim()
    sl_.input('A', 'B')
    sl_.gate('Q', 'NAND', 'A', 'Qb', delay=delay)
    sl_.gate('Qb', 'NAND', 'B', 'Q', delay=delay)
    worst_, osc_ = 0.0, set()
    for A0, B0, A1, B1 in itertools.product((0, 1), repeat=4):
        if (A0, B0) == (A1, B1):
            continue
        seen_ = set()
        for force in ({'Q': 0, 'Qb': 1}, {'Q': 1, 'Qb': 0}, None):
            try:
                st_ = sl_.relax({'A': A0, 'B': B0}, force)
            except AssertionError:
                continue
            if (st_['Q'], st_['Qb']) in seen_:
                continue
            seen_.add((st_['Q'], st_['Qb']))
            stim_ = ([(0.0, 'A', A1)] if A1 != A0 else []) + ([(0.0, 'B', B1)] if B1 != B0 else [])
            w_ = sl_.run(st_, stim_, 60.0 * delay, inertial=False)
            ch_ = changes(w_, 'Q') + changes(w_, 'Qb')
            if len(ch_) > 20:
                osc_.add(((A0, B0), (A1, B1)))
            else:
                worst_ = max(worst_, max(ch_) if ch_ else 0.0)
    return worst_, osc_


check('NAND pair, delay 1 ns: (largest settling time, the changes that never settle)', nand_pair_stats(1.0), (2.0, {((0, 0), (1, 1))}))
w25, osc25 = nand_pair_stats(2.5)
check('NAND pair, delay 2.5 ns (Q8): largest settling time = 2 gate delays; the same single change still fails to settle', (w25, osc25), (5.0, {((0, 0), (1, 1))}))
computed[8] = w25
opt7 = {'A': ((1, 1), (0, 0)), 'B': ((0, 0), (1, 1)), 'C': ((0, 1), (1, 1))}
computed[7] = ''.join(k for k, v in opt7.items() if v in osc25) or 'D'
check('Q7: of the three changes only both inputs rising together from 0 0 gives an oscillation', {k: v in osc25 for k, v in opt7.items()}, {'A': False, 'B': True, 'C': False})

# Q11: two different flip-flops, two paths
def build_q11():
    s = TSim()
    s.ff('QA', 'DA', tcq=2, tsu=1, th=0)                 # flip-flop A: tcq 2 ns, tsu 1 ns
    s.ff('QB', 'DB', tcq=3, tsu=2, th=0)                 # flip-flop B: tcq 3 ns, tsu 2 ns
    s.gate('DA', 'BUF', 'QB', d=2)                       # B -> A through 2 ns of logic
    s.gate('DB', 'BUF', 'QA', d=4)                       # A -> B through 4 ns of logic
    return s


s11 = build_q11()
r11 = sta(s11)
check('Q11: static analysis: period needed by A (tcq_B + 2 + tsu_A) and by B (tcq_A + 4 + tsu_B), ns', (r11['ff']['QA']['setup_T'], r11['ff']['QB']['setup_T']), (6, 8))
check('Q11: simulation (all 4 initial states): smallest period with no setup violation', find_min_period(build_q11, [], 0, 1, 14), 8)
check('Q11: the wrong answers: worst tcq + worst logic + worst tsu = 3 + 4 + 2 (MHz), and the same flip-flop for both terms: tcq_B + 4 + tsu_B', (round(1000.0 / 9, 2), 3 + 4 + 2, 3 + 4 + 2), (111.11, 9, 9))
computed[11] = mhz(r11['t_min'])

# Q12: the largest skew that hold allows: tcq(min) 1.2 ns, shortest logic 0.4 ns, th 0.6 ns  (ticks of 0.1 ns)
Q12 = (12, 15, 4, 9, 5, 6)                               # tcq rise, tcq fall, logic rise, logic fall, tsu, th


def widest_skew(params6, T):
    ok_ = [k for k in range(0, 40) if two_ff_ok(params6 + (k,), T)]
    assert ok_ == list(range(0, max(ok_) + 1)), 'working skews are not one contiguous range'
    return max(ok_)


skew_max = {T: widest_skew(Q12, T) for T in (30, 60, 150, 400)}
check('Q12: largest skew (ticks of 0.1 ns) at which the pair still works, for four very different clock periods', skew_max, {30: 10, 60: 10, 150: 10, 400: 10})
check('Q12: formula tcq(min) + logic(min) - th = 1.2 + 0.4 - 0.6 ns, and the wrong answers (without the hold time, without the logic)', (12 + 4 - 6, 12 + 4, 12 - 6), (10, 16, 6))
computed[12] = skew_max[150] / 10.0

# Q13: which way does a capture clock that arrives EARLY push the two limits
P13 = (12, 15, 4, 22, 6, 3)
tmin_skew = {k: last_good(P13 + (k,), 1, 120) for k in (0, -4)}
hold_room = {k: widest_skew(P13, 150) - k for k in (0, -4)}
check('Q13: capture clock 0.4 ns EARLIER than the launch clock (skew -4 ticks): smallest period at skew 0 and at -4 (ticks: 15 + 22 + 6 - skew), and the room left before a hold violation (12 + 4 - 3 - skew)',
      (tmin_skew, hold_room), ({0: 43, -4: 47}, {0: 13, -4: 17}))
computed[13] = {(False, False): 'C', (True, True): 'A', (True, False): 'B', (False, True): 'D'}[(tmin_skew[-4] < tmin_skew[0], hold_room[-4] > hold_room[0])]
# the pair is (setup helped, hold helped); letters of the question: A helps both, B helps setup and hurts hold, C hurts both, D hurts setup and helps hold

# Q14: fixing violations
HOLD_BAD = Q12 + (11,)                                   # skew 1.1 ns: hold violated
fails_at = {T: not two_ff_ok(HOLD_BAD, T) for T in (20, 40, 100, 400, 1000)}
check('Q14 (A): a hold violation (skew 1.1 ns) at slower and slower clocks: still failing?', fails_at, {20: True, 40: True, 100: True, 400: True, 1000: True})
P14 = (15, 15, 12, 20, 5, 3)                             # a setup-limited pair
tm = last_good(P14 + (0,), 1, 150)
check('Q14 (B): setup-limited pair: fails at T = T_min - 1 and works at T_min and at every larger T up to 150 ticks (T_min = tcq + logic + tsu = 15 + 20 + 5)', (tm, two_ff_ok(P14 + (0,), tm - 1), two_ff_ok(P14 + (0,), tm)), (40, False, True))
FIXED = Q12[:2] + (Q12[2] + 3, Q12[3] + 3) + Q12[4:] + (11,)          # 0.3 ns of delay added to both directions of the data path
check('Q14 (C): adding 0.3 ns to the data path removes the hold violation of skew 1.1 ns', (two_ff_ok(HOLD_BAD, 150), two_ff_ok(FIXED, 150)), (False, True))
t_old, t_new = last_good(Q12 + (0,), 1, 120), last_good(FIXED[:-1] + (0,), 1, 120)
check('Q14 (D): the same 0.3 ns of delay raises the smallest period (zero skew, ticks of 0.1 ns): so it can create a setup violation at a period that worked before', (t_old, t_new, two_ff_ok(Q12 + (0,), t_old), two_ff_ok(FIXED[:-1] + (0,), t_old)), (29, 32, True, False))
computed[14] = letters({'A': not all(fails_at.values()), 'B': two_ff_ok(P14 + (0,), tm) and not two_ff_ok(P14 + (0,), tm - 1), 'C': two_ff_ok(FIXED, 150) and not two_ff_ok(HOLD_BAD, 150), 'D': not (t_new > t_old)})

# Q15: setup with a late capture clock
P15 = (12, 12, 31, 31, 7, 3)
t15 = last_good(P15 + (6,), 1, 120)
check('Q15: tcq 1.2 ns, logic 3.1 ns, tsu 0.7 ns, capture clock 0.6 ns late: smallest period by simulation (ticks of 0.1 ns)', t15, 44)
check('Q15: formula 1.2 + 3.1 + 0.7 - 0.6 ns, and the answers that forget the skew or subtract it twice (ns)', (12 + 31 + 7 - 6, 12 + 31 + 7, 12 + 31 + 7 - 12), (44, 50, 38))
computed[15] = t15 / 10.0

# Q16: which violation survives every clock frequency
setup_fails_fast = {T: two_ff_ok(P14 + (0,), T) for T in (20, 30, 39, 40, 100, 400)}
check('Q16: a setup-limited pair works from T_min upward: (T = 20, 30, 39 fail; 40, 100, 400 work)', setup_fails_fast, {20: False, 30: False, 39: False, 40: True, 100: True, 400: True})
hold_never = all(not two_ff_ok(HOLD_BAD, T) for T in range(20, 1001, 20))
check('Q16: the hold-violating pair (skew 1.1 ns) fails at EVERY clock period from 2 ns to 100 ns', hold_never, True)
computed[16] = 'A' if hold_never else '?'

# ====================================================================================== 9. the other questions and the practice problems
print('\n== 9. The remaining questions (Q1, Q3, Q18, Q20) and the practice problems P1 to P6')
# Q1: statements about chains and blocks
ch5, ch4 = chain_delay(5, 1, 4), chain_delay(4, 1, 4)                       # tpLH = 1 ns, tpHL = 4 ns (the note's example has 2 ns and 3 ns)
computed[1] = letters({'A': ch5[0] == ch5[1], 'B': ch4[0] == ch4[1] == 10, 'C': min(f1) >= tcd1 and max(l1) <= tpd1 and min(f1) == tcd1 and max(l1) == tpd1, 'D': arr31['Y'] == max(l31)})
check('Q1: inverters with tpLH = 1 ns and tpHL = 4 ns: five of them (14, 11) differ, four of them (10, 10) do not; the output changes of y = (a xor b).c lie between tcd = 2 and tpd = 6 and reach both ends; 2021 Q31: 8 ns is not the real maximum',
      (ch5, ch4, (min(f1), max(l1)), (arr31['Y'], max(l31))), ((14, 11), (10, 10), (2.0, 6.0), (8.0, 6.0)))
# Q3: the four claims about y = (a xor b).c with XOR 5 ns and AND 3 ns (the worked example of the note has 4 ns and 2 ns)
dly3 = lambda op, n: {'XOR': 5.0, 'AND': 3.0}[op]
tpd3, tcd3 = c1.arrival(dly3)['y'], earliest(c1, dly3)['y']
f3, l3, h3 = settle_stats(c1, dly3, 'y')
check('Q3: y = (a xor b).c with XOR 5 ns and AND 3 ns: contamination delay and propagation delay', (tcd3, tpd3), (3.0, 8.0))
claims3 = {'A': max(l3) <= 5.0, 'B': min(f3) >= 5.0, 'C': min(f3) >= 3.0 and max(l3) <= 8.0 and tcd3 == 3.0 and tpd3 == 8.0, 'D': h3[8.0] == 64}
check('Q3: XOR 5 ns, AND 3 ns: the last change of y is at 3 ns in 12 of the 64 changes, at 8 ns in 16 of them, and y does not change in 36', (h3.get(3.0), h3.get(8.0), h3.get(0.0)), (12, 16, 36))
computed[3] = letters(claims3)
check('Q3: (A) settled for good after 5 ns, (B) no change in the first 5 ns, (C) no change in the first 3 ns and settled after 8 ns, (D) y changes 8 ns after EVERY input change',
      claims3, {'A': False, 'B': False, 'C': True, 'D': False})
# Q18: pipelines
lat = {k: v[2] for k, v in table.items()}
computed[18] = letters({'A': all(speedup[k] < k for k in speedup if k > 1),
                        'B': all(lat[k] > lat[1] for k in lat if k > 1),
                        'C': all(lat[k] < lat[1] for k in lat if k > 1),
                        'D': (1000.0 / period_ns, 3 * period_ns) == (1000.0, 3.0)})
# Q20 is a multiple-choice question: options 12, 18, 15, 6 ns for the latency
opts20 = {'A': 12.0, 'B': 18.0, 'C': 15.0, 'D': 6.0}
computed[20] = [k for k, v in opts20.items() if v == 3 * t20 * TICK][0]

# P1: seven inverters with tpLH = 1.5 ns and tpHL = 2.5 ns (ticks of 0.5 ns: 3 and 5)
p1 = chain_delay(7, 3, 5)
check('P1: seven inverters, tpLH = 1.5 ns, tpHL = 2.5 ns: delay (input rising, input falling) in ns; the shortcut 7 x average = 14 ns is wrong for both', (p1[0] * 0.5, p1[1] * 0.5, 7 * 2.0), (14.5, 13.5, 14.0))
# P2: y = a.b + (c xor d): AND 1.5 ns, XOR 3 ns, OR 1 ns
c_p2 = Circuit()
for n_ in 'abcd':
    c_p2.input(n_)
c_p2.gate('AND', 'a', 'b', out='u')
c_p2.gate('XOR', 'c', 'd', out='v')
c_p2.gate('OR', 'u', 'v', out='y')
dp2 = lambda op, n: {'AND': 1.5, 'XOR': 3.0, 'OR': 1.0}[op]
fp2, lp2, _ = settle_stats(c_p2, dp2, 'y')
check('P2: y = a.b + (c xor d), AND 1.5 ns, XOR 3 ns, OR 1 ns: contamination delay, propagation delay, and where the real output changes happen', (earliest(c_p2, dp2)['y'], c_p2.arrival(dp2)['y'], sorted((fp2 | lp2) - {0.0})), (2.5, 4.0, [2.5, 4.0]))
# P3: arrival times and slack, required time 7 ns
c_p3 = Circuit()
for n_ in 'abcd':
    c_p3.input(n_)
c_p3.gate('AND', 'a', 'b', out='g1')
c_p3.gate('XOR', 'c', 'd', out='g2')
c_p3.gate('OR', 'g1', 'g2', out='g3')
c_p3.gate('NAND', 'g3', 'b', out='g4')
dp3 = lambda op, n: {'AND': 2.0, 'XOR': 3.0, 'OR': 1.0, 'NAND': 1.0}[op]
a_p3 = c_p3.arrival(dp3)
from_input = {}
for i in c_p3.inputs:
    t_in = {j: -1e9 for j in c_p3.inputs}
    t_in[i] = 0.0
    from_input[i] = c_p3.arrival(dp3, t_in)['g4']
check('P3: arrival times g1, g2, g3, g4 (all inputs at 0), and the longest path from each input to g4', (tuple(a_p3[k] for k in ('g1', 'g2', 'g3', 'g4')), from_input),
      ((2.0, 3.0, 4.0, 5.0), {'a': 4.0, 'b': 4.0, 'c': 5.0, 'd': 5.0}))
check('P3: slack against a required time of 7 ns for each input path (required - arrival)', {i: 7.0 - v for i, v in from_input.items()}, {'a': 3.0, 'b': 3.0, 'c': 2.0, 'd': 2.0})
# P4: tcq 0.8 to 1.2 ns, logic 0.4 to 2.2 ns, tsu 0.6 ns, th 0.3 ns, capture clock 0.5 ns late
P4 = (8, 12, 4, 22, 6, 3)
t_p4 = last_good(P4 + (5,), 1, 100)
sp4 = sta(two_ff(*P4, 5))
check('P4: smallest period by simulation (ticks of 0.1 ns) = 1.2 + 2.2 + 0.6 - 0.5 ns, and the same number from the static analysis', (t_p4, sp4['ff']['Q2']['setup_T']), (35, 35))
check('P4: hold slack at skew 0.5 ns (0.8 + 0.4 - 0.3 - 0.5) and the largest tolerable skew (0.8 + 0.4 - 0.3), ticks of 0.1 ns', (sp4['ff']['Q2']['hold_slack'], widest_skew(P4, 100)), (4, 9))
check('P4: f_max = 1000 / 3.5 ns (MHz); at 3.4 ns the pair fails and at 0.9 ns of skew it still works, at 1.0 ns it does not', (round(1000.0 / 3.5, 2), two_ff_ok(P4 + (5,), 34), two_ff_ok(P4 + (9,), 100), two_ff_ok(P4 + (10,), 100)), (285.71, False, True, False))
# P5: 24 ns of logic, 4 stages, tcq + tsu = 2 ns
check('P5: 24 ns of logic in 4 stages, tcq + tsu = 2 ns: period, f (MHz), latency (ns), period without pipelining, f (MHz), speed-up',
      (8.0, round(1000.0 / 8.0, 2), 4 * 8.0, 26.0, round(1000.0 / 26.0, 2), 26.0 / 8.0), (8.0, 125.0, 32.0, 26.0, 38.46, 3.25))
# P6: the ring oscillator of section 3
check('P6: ring of 7 inverting gates of 0.15 ns: period (ns) and frequency (MHz), simulated in section 3', (per_ring, round(mhz(per_ring), 2)), (2.1, 476.19))

# ====================================================================================== the markdown file
here = os.path.dirname(os.path.abspath(__file__))
qpath = os.path.join(here, '..', 'DE08_Conceptual_Questions.md')
print('\n== the 20 computed answers')
for q_ in range(1, 21):
    assert q_ in computed and computed[q_] is not None, f'Q{q_} has no computed answer'
    print(f'      Q{q_:<2} computed {computed[q_]!r}')
if not os.path.exists(qpath):
    print('(DE08_Conceptual_Questions.md does not exist yet: the answer key is not compared)')
    raise SystemExit(0)
qtext = open(qpath, encoding='utf-8').read()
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
check('the answer key of DE08_Conceptual_Questions.md has 20 rows', sorted(key), list(range(1, 21)))
bad = [q for q in range(1, 21) if not agrees(key_norm[q], computed[q])]
assert not bad, f'key rows that disagree with the computed answers: {[(q, key[q], computed[q]) for q in bad]}'
print('ok  every answer in the key agrees with the answer computed above (NAT: the computed value lies inside the stated range)')
solution_answers = [normalise(a_.rstrip('.')) for a_ in re.findall(r'\*\*Answer: ([^*]+?)\*\*', qtext)]
check('the document has 20 "Answer:" lines', len(solution_answers), 20)
bad = [q for q in range(1, 21) if (solution_answers[q - 1][0] if isinstance(solution_answers[q - 1], tuple) else solution_answers[q - 1]) !=
       (key_norm[q][0] if isinstance(key_norm[q], tuple) else key_norm[q])]
assert not bad, f'solutions whose Answer line differs from the key: {bad}'
print('ok  the "Answer:" line of each of the 20 solutions equals the answer key')

print('\nall DE8 checks passed')
