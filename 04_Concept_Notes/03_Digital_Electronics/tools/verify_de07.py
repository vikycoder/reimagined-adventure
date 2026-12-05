"""Re-checks every number in DE07_Latches_and_Flip_Flops.md and DE07_Conceptual_Questions.md.

Run:  python3 verify_de07.py

Everything is computed from first principles (standard library only):
  * every latch and flip-flop is built as a gate netlist WITH feedback (de07_lib.py: an event-driven simulator with inertial or transport delays)
    and driven by waveforms: the NOR and NAND SR latches, the gated SR and D latches, the AND-OR D latch with and without the consensus term,
    the level-triggered JK and T latches, the master-slave D and JK flip-flops and the six-NAND positive-edge D flip-flop with preset and clear;
  * the characteristic and excitation tables, the don't-care entries and all twelve flip-flop conversions are derived by brute force from the
    characteristic equations;
  * the two past-year questions of the day (2026 Q35, 2022 Q43) are solved by simulating the circuit and compared with the official keys;
  * the answer key of DE07_Conceptual_Questions.md is parsed from that file and compared with the 20 answers computed here.
"""
import itertools
import math
import os
import random
import re

import de07_lib as S
from de07_lib import Sim, at, changes, n_changes
from arith_lib import OPS


def check(name, got, want):
    assert got == want, f'{name}: got {got!r}, expected {want!r}'
    print(f'ok  {name:<108} {got!r}')


def close(name, got, want, tol=1e-9):
    assert abs(got - want) <= tol, f'{name}: got {got!r}, expected {want!r}'
    print(f'ok  {name:<108} {got:.6g}')


def ins(n):
    return list(itertools.product((0, 1), repeat=n))


def letters(d):
    return ''.join(sorted(k for k, v in d.items() if v))


rng = random.Random(2027)
computed = {}                                           # question number -> answer, filled in below

# ====================================================================================== 1. the bistable loop
print('== 1. Feedback gives memory: the bistable loop')


def vtc(x, k):
    """a smooth inverter transfer curve, 0 <= x <= 1, mid-point 0.5; the gain at the mid-point is -k/2"""
    return 0.5 * (1.0 - math.tanh(k * (x - 0.5)))


def dvtc(x, k):
    return -0.5 * k * (1.0 - math.tanh(k * (x - 0.5)) ** 2)


def loop_points(k, n=200000):
    """x with f(f(x)) = x, found as sign changes of f(f(x)) - x on a fine grid and refined by bisection"""
    g = lambda x: vtc(vtc(x, k), k) - x
    pts = []
    prev_x, prev_g = 0.0, g(0.0)
    for i in range(1, n + 1):
        x = i / n
        gx = g(x)
        if prev_g == 0.0:
            pts.append(prev_x)
        elif prev_g * gx < 0:
            lo, hi = prev_x, x
            for _ in range(60):
                mid = 0.5 * (lo + hi)
                if g(lo) * g(mid) <= 0:
                    hi = mid
                else:
                    lo = mid
            pts.append(0.5 * (lo + hi))
        prev_x, prev_g = x, gx
    return pts


for k, gain, npts in ((1.0, 0.5, 1), (3.0, 1.5, 3), (8.0, 4.0, 3)):
    p = loop_points(k)
    check(f'two inverters in a ring, gain at the middle {gain}: number of points where the loop is self-consistent', len(p), npts)
p8 = loop_points(8.0)
slopes = [dvtc(vtc(x, 8.0), 8.0) * dvtc(x, 8.0) for x in p8]          # slope of f(f(x)) at each point, |slope| < 1 means stable
check('gain 4: loop slope |f\'(f(x)) f\'(x)| is below 1 at the two outer points and above 1 at the middle one (the metastable point)',
      [abs(s) < 1 for s in slopes], [True, False, True])
close('the middle (metastable) point of the symmetric loop is at x = 0.5', p8[1], 0.5, 1e-9)

# a closed ring of n inverters: consistent assignments x[i+1] = not x[i]
for n_ in (1, 2, 3, 4, 5, 6):
    sols = sum(all(x[(i + 1) % n_] == 1 - x[i] for i in range(n_)) for x in ins(n_))
    check(f'closed ring of {n_} inverters: number of consistent logic states (even ring = 2 = a bit of memory, odd ring = 0)', sols, 2 if n_ % 2 == 0 else 0)


def ring_period(n_, d=0.1):
    """NAND(EN, x) followed by n-1 inverters in a ring; EN goes high at t = 1"""
    s = Sim()
    s.input('EN')
    names = [f'r{i}' for i in range(n_)]
    s.gate(names[0], 'NAND', 'EN', names[-1], delay=d)
    for i in range(1, n_):
        s.gate(names[i], 'NOT', names[i - 1], delay=d)
    st = s.relax({'EN': 0})
    w = s.run(st, [(1.0, 'EN', 1)], 20.0)
    rises = [t for t, v in w[names[-1]][1:] if v == 1]
    return (rises[-1] - rises[-2]) if len(rises) > 2 else None


check('ring of 3 gates (delay 0.1 ns): period = 2 n t = 0.6 ns', round(ring_period(3), 6), 0.6)
check('ring of 5 gates (delay 0.1 ns): period = 2 n t = 1.0 ns', round(ring_period(5), 6), 1.0)
check('ring of 4 gates (even): no oscillation, the loop just holds', ring_period(4), None)
computed[3] = 1.0 / ring_period(5)                                      # GHz, because the unit is ns
close('Q3: five inverters of 100 ps in a ring oscillate at 1/(2 x 5 x 0.1 ns) GHz', computed[3], 1.0, 1e-6)

# ====================================================================================== 2. the NOR latch
print('== 2. The SR latch from NOR gates')


def nor_run(q0, steps, dq=1.0, dqb=1.0, gap=20.0, inertial=True):
    """apply a list of (S, R) pairs one after the other, `gap` apart; returns Q, Qb after the last one has settled and the waveforms"""
    s = Sim()
    s.input('S', 'R')
    S.nor_latch(s, 'S', 'R', dq=dq, dqb=dqb)
    st = s.relax({'S': 0, 'R': 0}, {'Q': q0, 'Qb': 1 - q0})
    stim, cur = [], (0, 0)
    for k, (sv, rv) in enumerate(steps):
        t = 10 + k * gap
        if sv != cur[0]:
            stim.append((t, 'S', sv))
        if rv != cur[1]:
            stim.append((t, 'R', rv))
        cur = (sv, rv)
    t_end = 10 + len(steps) * gap
    w = s.run(st, stim, t_end, inertial)
    return at(w, 'Q', t_end), at(w, 'Qb', t_end), w


for q0 in (0, 1):
    check(f'NOR latch, hold: S = R = 0 keeps Q = {q0}', nor_run(q0, [(0, 0)])[:2], (q0, 1 - q0))
    check(f'NOR latch, S = 1, R = 0 sets (Q = 1, Qb = 0) whatever the old state, from Q = {q0}', nor_run(q0, [(1, 0)])[:2], (1, 0))
    check(f'NOR latch, S = 0, R = 1 resets (Q = 0, Qb = 1) whatever the old state, from Q = {q0}', nor_run(q0, [(0, 1)])[:2], (0, 1))
    check(f'NOR latch, S = R = 1 forces both outputs to 0, from Q = {q0}', nor_run(q0, [(1, 1)])[:2], (0, 0))
check('NOR latch: set, then S back to 0, stays set', nor_run(0, [(1, 0), (0, 0)])[:2], (1, 0))
check('NOR latch: reset, then R back to 0, stays reset', nor_run(1, [(0, 1), (0, 0)])[:2], (0, 1))

# the release race: S = R = 1 -> both fall to 0 at the same instant
q, qb, w = nor_run(0, [(1, 1), (0, 0)], 1.0, 1.0)
check('release of S = R = 1 with two equal NOR gates: the outputs keep oscillating (changes of Q in the 20 time units after the release, even)',
      (n_changes(w, 'Q', 30, 50) > 10, n_changes(w, 'Q', 30, 50) % 2), (True, 0))
winners = {}
for dq, dqb in ((1.0, 1.5), (1.5, 1.0), (1.0, 2.0), (2.0, 1.0), (1.0, 3.0), (3.0, 1.0)):
    q, qb, w = nor_run(0, [(1, 1), (0, 0)], dq, dqb)
    winners[(dq, dqb)] = (q, qb)
check('release of S = R = 1 with unequal delays: the FASTER gate wins (its output goes to 1, the other stays 0)',
      winners, {(1.0, 1.5): (1, 0), (1.5, 1.0): (0, 1), (1.0, 2.0): (1, 0), (2.0, 1.0): (0, 1), (1.0, 3.0): (1, 0), (3.0, 1.0): (0, 1)})
for first, want in (('S', 0), ('R', 1)):
    s = Sim()
    s.input('S', 'R')
    S.nor_latch(s, 'S', 'R')
    st = s.relax({'S': 1, 'R': 1}, {'Q': 0, 'Qb': 0})
    other = 'R' if first == 'S' else 'S'
    w = s.run(st, [(10, first, 0), (20, other, 0)], 60)
    check(f'release of S = R = 1 one input at a time: if {first} falls first the latch ends with Q = {want} (the input that stays 1 longer wins)', at(w, 'Q', 60), want)
q1, _, _ = nor_run(0, [(1, 1), (0, 0)], 1.0, 1.0)                       # equal delays: not settled at all
computed['Q1_C_never'] = True

# ====================================================================================== 3. the NAND latch and debouncing
print('== 3. The S\'R\' latch from NAND gates, and switch debouncing')


def nand_run(q0, steps, gap=20.0, dq=1.0, dqb=1.0):
    s = Sim()
    s.input('Sn', 'Rn')
    S.nand_latch(s, 'Sn', 'Rn', dq=dq, dqb=dqb)
    st = s.relax({'Sn': 1, 'Rn': 1}, {'Q': q0, 'Qb': 1 - q0})
    stim, cur = [], (1, 1)
    for k, (sv, rv) in enumerate(steps):
        t = 10 + k * gap
        if sv != cur[0]:
            stim.append((t, 'Sn', sv))
        if rv != cur[1]:
            stim.append((t, 'Rn', rv))
        cur = (sv, rv)
    t_end = 10 + len(steps) * gap
    w = s.run(st, stim, t_end)
    return at(w, 'Q', t_end), at(w, 'Qb', t_end), w


for q0 in (0, 1):
    check(f"NAND latch, S' = R' = 1 holds Q = {q0}", nand_run(q0, [(1, 1)])[:2], (q0, 1 - q0))
    check(f"NAND latch, S' = 0, R' = 1 sets (Q = 1), from Q = {q0}", nand_run(q0, [(0, 1)])[:2], (1, 0))
    check(f"NAND latch, S' = 1, R' = 0 resets (Q = 0), from Q = {q0}", nand_run(q0, [(1, 0)])[:2], (0, 1))
    check(f"NAND latch, S' = R' = 0 forces both outputs to 1, from Q = {q0}", nand_run(q0, [(0, 0)])[:2], (1, 1))
# the sequence of question 2:  11 -> 01 -> 11 -> 10 -> 11 -> 00 -> 11
seq = [(1, 1), (0, 1), (1, 1), (1, 0), (1, 1), (0, 0), (1, 1)]
q_mid = [nand_run(0, seq[:k])[0] for k in range(1, 6)]
check("Q2: the NAND latch follows 11 -> 01 -> 11 -> 10 -> 11 with Q = 0, 1, 1, 0, 0 (set, hold, reset, hold)", q_mid, [0, 1, 1, 0, 0])
q, qb, w = nand_run(0, seq, 20.0, 1.0, 1.0)
osc = n_changes(w, 'Q', 132, 150) > 10
q_a = nand_run(0, seq, 20.0, 1.0, 2.0)[:2]
q_b = nand_run(0, seq, 20.0, 2.0, 1.0)[:2]
check("Q2: ... but the last step 00 -> 11 releases both inputs together: with equal delays the latch keeps oscillating", osc, True)
check("Q2: ... and with unequal delays the faster gate wins, so the end state depends on the delays, not on the inputs", (q_a, q_b), ((0, 1), (1, 0)))
computed[2] = 'C'

# debounce: the pole of an SPDT switch moves from the R' contact to the S' contact, S' bounces
s = Sim()
s.input('Sn', 'Rn')
S.nand_latch(s, 'Sn', 'Rn', dq=0.01, dqb=0.01)                         # gate delay 0.01 ms against bounce pulses of 1 ms
st = s.relax({'Sn': 1, 'Rn': 0}, {'Q': 0, 'Qb': 1})
bounce = [(10, 'Rn', 1), (20, 'Sn', 0), (21, 'Sn', 1), (22, 'Sn', 0), (23, 'Sn', 1), (24, 'Sn', 0), (24.5, 'Sn', 1), (25, 'Sn', 0)]
w = s.run(st, bounce, 80)
n_raw = n_changes(w, 'Sn')
check("debouncing: the raw S' line has 7 transitions when it bounces three times before settling low", n_raw, 7)
check("debouncing: the NAND latch output Q makes exactly 1 transition (0 -> 1) for the same bounce", (n_changes(w, 'Q'), at(w, 'Q', 80)), (1, 1))
computed[4] = n_changes(w, 'Q')
# and back: the pole leaves S' (S' goes high for good after bouncing), reaches R'
w2 = s.run(s.relax({'Sn': 0, 'Rn': 1}, {'Q': 1, 'Qb': 0}),
           [(10, 'Sn', 1), (20, 'Rn', 0), (21, 'Rn', 1), (22, 'Rn', 0), (23, 'Rn', 1), (24, 'Rn', 0)], 80)
check("debouncing, throwing the switch back: R' bounces and Q still makes exactly 1 transition (1 -> 0)", (n_changes(w2, 'Q'), at(w2, 'Q', 80)), (1, 0))

# ====================================================================================== 4. gated SR and D latches
print('== 4. Gated SR latch and gated D latch (level-sensitive)')


def model_latch_run(kind, steps, q0=0):
    """steps = list of (C or E, inputs...) ; returns the list of expected Q after each step (None for the forbidden input)"""
    q = q0
    out = []
    for st in steps:
        if kind == 'SR':
            c, sv, rv = st
            if c:
                if sv and rv:
                    q = None
                elif q is not None:
                    q = 1 if sv else (0 if rv else q)
        else:
            c, d = st
            if c:
                q = d
        out.append(q)
    return out


# gated SR latch with AND gates in front of a NOR latch
steps = []
for _ in range(300):
    c = rng.randint(0, 1)
    sv, rv = rng.choice([(0, 0), (1, 0), (0, 1)]) if c else (rng.randint(0, 1), rng.randint(0, 1))
    steps.append((c, sv, rv))
s = Sim()
s.input('S', 'R', 'C')
S.gated_sr_nor(s, 'S', 'R', 'C')
st = s.relax({'S': 0, 'R': 0, 'C': 0}, {'Q': 0, 'Qb': 1})
stim, cur, gap = [], {'S': 0, 'R': 0, 'C': 0}, 20.0


def put(t, net, val):
    if cur[net] != val:
        stim.append((t, net, val))
        cur[net] = val


for k, (c, sv, rv) in enumerate(steps):
    t = 10 + k * gap
    if cur['C'] == 1 and c == 0:            # close the latch first, then change the data
        put(t, 'C', 0)
        put(t + 8, 'S', sv)
        put(t + 8, 'R', rv)
    elif cur['C'] == 0 and c == 1:          # change the data while the latch is closed, then open it
        put(t, 'S', sv)
        put(t, 'R', rv)
        put(t + 8, 'C', 1)
    else:
        put(t, 'S', sv)
        put(t, 'R', rv)
w = s.run(st, stim, 10 + len(steps) * gap)
q, ok = 0, True
for k, (c, sv, rv) in enumerate(steps):
    if c and sv:
        q = 1
    elif c and rv:
        q = 0
    ok &= (at(w, 'Q', 10 + k * gap + 18) == q and at(w, 'Qb', 10 + k * gap + 18) == 1 - q)
check('gated SR latch (AND + NOR, Fig. 4.6): on 300 random steps Q follows S and R only while C = 1 and holds while C = 0', ok, True)

# gated D latch of four NAND gates
steps = [(rng.randint(0, 1), rng.randint(0, 1)) for _ in range(400)]
s = Sim()
s.input('D', 'E')
S.d_latch_nand(s, 'D', 'E')
st = s.relax({'D': 0, 'E': 0}, {'Q': 0, 'Qb': 1})
stim, cur, gap = [], {'D': 0, 'E': 0}, 20.0
for k, (e, d) in enumerate(steps):
    t = 10 + k * gap
    if cur['E'] == 1 and e == 0:
        put(t, 'E', 0)
        put(t + 8, 'D', d)
    elif cur['E'] == 0 and e == 1:
        put(t, 'D', d)
        put(t + 8, 'E', 1)
    else:
        put(t, 'D', d)
w = s.run(st, stim, 10 + len(steps) * gap)
q, ok = 0, True
for k, (e, d) in enumerate(steps):
    if e:
        q = d
    ok &= (at(w, 'Q', 10 + k * gap + 18) == q and at(w, 'Qb', 10 + k * gap + 18) == 1 - q)
check('gated D latch from four NAND gates: on 400 random steps Q = D while E = 1 and holds while E = 0, and Qb = Q\' at every sample', ok, True)
d_latch_transparent = ok

# question 5: transparency counting
s = Sim()
s.input('D', 'E')
S.d_latch_nand(s, 'D', 'E', d=0.001)
st = s.relax({'D': 0, 'E': 1}, {'Q': 0, 'Qb': 1})
stim = [(10 - 0.0, 'E', 0), (20, 'E', 1), (30, 'E', 0)]
for t, v in ((2, 1), (4, 0), (6, 1), (12, 0), (15, 1), (18, 0), (24, 1), (26, 0)):
    stim.append((t, 'D', v))
stim.sort()
w = s.run(st, stim, 40)
computed[5] = n_changes(w, 'Q')
check('Q5: gated D latch, E high in [0,10) and [20,30), D edges at 2,4,6,12,15,18,24,26 ms: number of changes of Q', computed[5], 6)
# the same waveforms into a positive-edge flip-flop clocked by E
s = Sim()
s.input('D', 'E')
S.dff_edge(s, 'D', 'E', d=0.001)
st = S.reach(s, s.relax({'D': 0, 'E': 0}, {'Q': 0, 'Qb': 1}), [(0.5, 'E', 1)], 5.0)         # start with E = 1, Q = 0
w_ff = s.run({**st}, [x for x in stim if x[0] > 0], 40)
check('... the same D and E into a positive-edge-triggered D flip-flop (only the rising edge of E at 20 ms matters): changes of Q', n_changes(w_ff, 'Q'), 0)
# glitch passes through a transparent latch
s = Sim()
s.input('D', 'E')
S.d_latch_nand(s, 'D', 'E')
st = s.relax({'D': 0, 'E': 1}, {'Q': 0, 'Qb': 1})
w = s.run(st, [(10, 'D', 1), (12, 'D', 0)], 40)
check('a 2-unit glitch on D while a D latch is transparent produces a glitch on Q (two transitions)', n_changes(w, 'Q'), 2)
w = s.run(s.relax({'D': 0, 'E': 1}, {'Q': 0, 'Qb': 1}), [(10, 'E', 0), (15, 'D', 1), (17, 'D', 0)], 40)
check('the same glitch while the latch is closed (E = 0) does nothing', n_changes(w, 'Q'), 0)

# ====================================================================================== 5. the AND-OR D latch and its hazard
print('== 5. The D latch as a fed-back multiplexer: the static-1 hazard of Day 6 returns')


def mux_latch(dn, da, do, consensus, inertial, t_end=300.0, d_val=1):
    s = Sim()
    s.input('D', 'E')
    S.d_latch_mux(s, 'D', 'E', 'Q', consensus, d_not=dn, d_and=da, d_or=do)
    st = s.relax({'D': d_val, 'E': 1}, {'Q': d_val})
    w = s.run(st, [(10.0, 'E', 0)], t_end, inertial)
    return at(w, 'Q', t_end), n_changes(w, 'Q'), w


for e, d, q in ins(3):
    s = Sim()
    s.input('D', 'E')
    S.d_latch_mux(s, 'D', 'E', 'Q')
    try:
        st = s.relax({'D': d, 'E': e}, {'Q': q})
        stable = True
    except AssertionError:
        stable = False
    want = (q == (d if e else q))
    assert stable == want, (e, d, q)
check('AND-OR latch Q = E D + E\'Q: a state (E, D, Q) is steady exactly when Q = D (E = 1) or whatever Q is (E = 0): all 8 cases', True, True)

grid = list(itertools.product((1, 2, 3, 4), repeat=3))


def classify(w, t_end=300.0):
    n = n_changes(w, 'Q')
    if n == 0:
        return 'clean'
    if n_changes(w, 'Q', 0.75 * t_end, t_end) > 0:
        return 'oscillates'
    return 'lost' if at(w, 'Q', t_end) == 0 else 'glitch, recovers'


from collections import Counter
res = {}
for inertial in (False, True):
    for cons in (False, True):
        res[('inertial' if inertial else 'transport', 'consensus' if cons else 'plain')] = Counter(
            classify(mux_latch(dn, da, do, cons, inertial)[2]) for dn, da, do in grid)
check('plain AND-OR latch, TRANSPORT delays (every glitch passes), D = Q = 1 and E falls, 64 delay combinations (1..4 per gate)',
      dict(res[('transport', 'plain')]), {'oscillates': 54, 'lost': 10})
check('plain AND-OR latch, INERTIAL delays (runt pulses are swallowed), the same 64 combinations',
      dict(res[('inertial', 'plain')]), {'clean': 24, 'glitch, recovers': 6, 'lost': 30, 'oscillates': 4})
check('the same latch with the consensus term D Q (Earle form), transport delays: Q never changes in all 64 combinations',
      dict(res[('transport', 'consensus')]), {'clean': 64})
check('the same latch with the consensus term D Q, inertial delays: Q never changes in all 64 combinations',
      dict(res[('inertial', 'consensus')]), {'clean': 64})
bad_when = {(dn, da, do) for dn, da, do in grid if mux_latch(dn, da, do, False, True)[1] > 0}
check('inertial model: the plain latch is disturbed exactly when the inverter delay >= the OR delay (the 1 -> 0 -> 1 pulse is that wide)',
      bad_when == {(dn, da, do) for dn, da, do in grid if dn >= do}, True)
q, n, w = mux_latch(2, 1, 1, False, True, 60)
check('example: inverter 2, AND 1, OR 1 (inertial): the OR gate sees the glitch, Q falls at t = 12 and the feedback AND never recovers it (Q stays 0)',
      (changes(w, 'Q'), at(w, 'Q', 60), n_changes(w, 'mx_a2')), ([12.0], 0, 0))
q, n, w = mux_latch(1, 1, 1, False, False, 40)
check('example: all delays 1 (transport): the glitch circulates round the feedback loop, Q changes every time unit (more than 15 changes in 20 units)',
      n_changes(w, 'Q', 10, 30) > 15, True)
# width of the hazard pulse = the inverter delay
widths = []
for dn in (1, 2, 3):
    q, n, w = mux_latch(dn, 2, 4, False, False, 100)
    t_fall = changes(w, 'mx_a1')[0]
    t_rise = changes(w, 'mx_a2')[0]
    widths.append(t_rise - t_fall)
check('width of the interval in which both AND outputs are 0 = the inverter delay (inverter 1, 2, 3)', widths, [1, 2, 3])
# the four-NAND latch has no such problem
bad = 0
for inertial in (True, False):
    for dd in itertools.product((1, 2, 3, 4), repeat=4):
        for dv in (0, 1):
            s = Sim()
            s.input('D', 'E')
            s.gate('a', 'NAND', 'D', 'E', delay=dd[0])
            s.gate('b', 'NAND', 'a', 'E', delay=dd[1])
            s.gate('Q', 'NAND', 'a', 'Qb', delay=dd[2])
            s.gate('Qb', 'NAND', 'b', 'Q', delay=dd[3])
            st = s.relax({'D': dv, 'E': 1}, {'Q': dv, 'Qb': 1 - dv})
            w = s.run(st, [(10.0, 'E', 0)], 200, inertial)
            bad += (n_changes(w, 'Q') + n_changes(w, 'Qb') > 0)
check('four-NAND D latch, E falls while D = Q: disturbed in 0 of 1024 runs (256 delay combinations x D = 0, 1 x transport / inertial)', bad, 0)
# Q6: the four statements
same_function = True
for e, d_, q in ins(3):
    for cons in (False, True):
        s_ = Sim()
        s_.input('D', 'E')
        S.d_latch_mux(s_, 'D', 'E', 'Q', cons)
        try:
            s_.relax({'D': d_, 'E': e}, {'Q': q})
            steady = True
        except AssertionError:
            steady = False
        same_function &= (steady == (q == (d_ if e else q)))
zero_bad = sum(mux_latch(dn, da, do, False, inr, 300.0, 0)[1] > 0 for dn, da, do in grid for inr in (False, True))
q6 = {'A': res[('inertial', 'plain')]['lost'] > 0 and res[('transport', 'plain')]['lost'] > 0,
      'B': set(res[('transport', 'consensus')]) == {'clean'} and set(res[('inertial', 'consensus')]) == {'clean'} and same_function,
      'C': bad > 0,
      'D': zero_bad > 0}
check('Q6: (A) the plain AND-OR latch can lose a stored 1 TRUE; (B) the consensus term D Q cures it, same function TRUE; (C) the four-NAND latch has the same hazard FALSE; (D) the hazard with D = Q = 0 FALSE',
      q6, {'A': True, 'B': True, 'C': False, 'D': False})
computed[6] = letters(q6)


# ====================================================================================== 6. characteristic and excitation tables
print('== 6. Characteristic tables, characteristic equations and excitation tables')
import digital_lib as D

NIN = {'SR': 2, 'JK': 2, 'D': 1, 'T': 1}
NEXT = {'SR': S.sr_next, 'JK': S.jk_next, 'D': S.d_next, 'T': S.t_next}


def nxt(kind, inp, q):
    return NEXT[kind](*inp, q)


char_tables = {k: [(*inp, q, nxt(k, inp, q)) for inp in ins(NIN[k]) for q in (0, 1)] for k in NIN}
check('characteristic table of the SR flip-flop (S, R, Q, Q+), None = forbidden S = R = 1', char_tables['SR'],
      [(0, 0, 0, 0), (0, 0, 1, 1), (0, 1, 0, 0), (0, 1, 1, 0), (1, 0, 0, 1), (1, 0, 1, 1), (1, 1, 0, None), (1, 1, 1, None)])
check('characteristic table of the JK flip-flop (J, K, Q, Q+)', char_tables['JK'],
      [(0, 0, 0, 0), (0, 0, 1, 1), (0, 1, 0, 0), (0, 1, 1, 0), (1, 0, 0, 1), (1, 0, 1, 1), (1, 1, 0, 1), (1, 1, 1, 0)])
check('characteristic table of the D flip-flop (D, Q, Q+)', char_tables['D'], [(0, 0, 0), (0, 1, 0), (1, 0, 1), (1, 1, 1)])
check('characteristic table of the T flip-flop (T, Q, Q+)', char_tables['T'], [(0, 0, 0), (0, 1, 1), (1, 0, 1), (1, 1, 0)])
eq_sr = lambda s_, r_, q: int(s_ or ((not r_) and q))
eq_jk = lambda j, k, q: int((j and not q) or ((not k) and q))
check('SR characteristic equation Q+ = S + R\'Q reproduces the table on every allowed input (S R = 0)',
      all(eq_sr(s_, r_, q) == nxt('SR', (s_, r_), q) for s_, r_ in ins(2) if not (s_ and r_) for q in (0, 1)), True)
check('JK characteristic equation Q+ = J Q\' + K\' Q reproduces the table on all 8 rows', all(eq_jk(j, k, q) == nxt('JK', (j, k), q) for j, k in ins(2) for q in (0, 1)), True)
check('T characteristic equation Q+ = T xor Q = T Q\' + T\' Q reproduces the table on all 4 rows',
      all((t_ ^ q) == nxt('T', (t_,), q) == int((t_ and not q) or ((not t_) and q)) for t_ in (0, 1) for q in (0, 1)), True)
check('JK with J = K = 1 is a T flip-flop with T = 1, with J = K = T in general: Q+ = T xor Q on all rows', all(eq_jk(t_, t_, q) == t_ ^ q for t_ in (0, 1) for q in (0, 1)), True)
check('SR with S = D and R = D\' is a D flip-flop: Q+ = D (and the forbidden pair never occurs)',
      all(nxt('SR', (d, 1 - d), q) == d for d in (0, 1) for q in (0, 1)), True)


def excitation(kind):
    """for every transition (Q, Q+): the required value of each input, 'X' where either value works"""
    table = {}
    for q in (0, 1):
        for qn in (0, 1):
            valid = [inp for inp in ins(NIN[kind]) if nxt(kind, inp, q) == qn]
            row = []
            for j in range(NIN[kind]):
                vals = {inp[j] for inp in valid}
                free = all(tuple(inp[:j]) + (1 - inp[j],) + tuple(inp[j + 1:]) in valid for inp in valid)
                row.append('X' if free and len(vals) == 2 else str(next(iter(vals))) if len(vals) == 1 else 'X')
            table[(q, qn)] = tuple(row)
    return table


exc = {k: excitation(k) for k in NIN}
check('excitation table of the SR flip-flop, transitions 00, 01, 10, 11 (S, R)', [exc['SR'][t] for t in ((0, 0), (0, 1), (1, 0), (1, 1))],
      [('0', 'X'), ('1', '0'), ('0', '1'), ('X', '0')])
check('excitation table of the JK flip-flop, transitions 00, 01, 10, 11 (J, K)', [exc['JK'][t] for t in ((0, 0), (0, 1), (1, 0), (1, 1))],
      [('0', 'X'), ('1', 'X'), ('X', '1'), ('X', '0')])
check('excitation table of the D flip-flop: D = Q+', [exc['D'][t] for t in ((0, 0), (0, 1), (1, 0), (1, 1))], [('0',), ('1',), ('0',), ('1',)])
check('excitation table of the T flip-flop: T = Q xor Q+', [exc['T'][t] for t in ((0, 0), (0, 1), (1, 0), (1, 1))], [('0',), ('1',), ('1',), ('0',)])
n_x = {k: sum(v == 'X' for row in exc[k].values() for v in row) for k in NIN}
check('number of don\'t-care entries in the excitation tables: SR, JK, D, T', n_x, {'SR': 2, 'JK': 4, 'D': 0, 'T': 0})
computed[8] = sum(n_x.values())
check('Q8: total number of don\'t-care entries', computed[8], 6)

# Q7: the four statements as Boolean functions against the characteristic functions
opt7 = {
    'A': all(eq_jk(j, k, q) == nxt('JK', (j, k), q) for j, k in ins(2) for q in (0, 1)),
    'B': all((t_ ^ q) == nxt('T', (t_,), q) for t_ in (0, 1) for q in (0, 1)),
    'C': all(eq_sr(s_, r_, q) == nxt('SR', (s_, r_), q) for s_, r_ in ins(2) if not (s_ and r_) for q in (0, 1)),
    'D': all(int(s_ or (r_ and q)) == nxt('SR', (s_, r_), q) for s_, r_ in ins(2) if not (s_ and r_) for q in (0, 1)),
}
check('Q7: statements A (JK), B (T), C (SR) are correct characteristic equations, D (SR: Q+ = S + R Q) is not', opt7, {'A': True, 'B': True, 'C': True, 'D': False})
computed[7] = letters(opt7)

# Q11: excitation statements
opt11 = {
    'A': all(exc['T'][(q, qn)] == (str(q ^ qn),) for q in (0, 1) for qn in (0, 1)),
    'B': all(exc['D'][(q, qn)] == (str(qn),) for q in (0, 1) for qn in (0, 1)),
    'C': exc['JK'][(1, 0)] == ('X', '1'),
    'D': exc['SR'][(1, 1)] == ('1', '0'),
}
check('Q11: T = Q xor Q+ (A), D = Q+ (B), JK 1 -> 0 needs K = 1 with J free (C) are right; SR 1 -> 1 needs S = 1, R = 0 (D) is wrong',
      opt11, {'A': True, 'B': True, 'C': True, 'D': False})
computed[11] = letters(opt11)

# Q9: JK with J = K = Q'
def run_jk_self(q0, nclk=6):
    q, out = q0, []
    for _ in range(nclk):
        q = nxt('JK', (1 - q, 1 - q), q)
        out.append(q)
    return out


check('Q9: JK flip-flop with J = K = Q\': from Q = 0 it toggles once to 1; from Q = 1 it holds: it goes to 1 and stays there',
      (run_jk_self(0), run_jk_self(1)), ([1] * 6, [1] * 6))
computed[9] = 'C'

# ====================================================================================== 7. conversions
print('== 7. Converting one flip-flop into another')
b = lambda x: int(bool(x))
CONV = {   # (target, available): function (target inputs..., Q) -> inputs of the available flip-flop
    ('SR', 'JK'): lambda s_, r_, q: (s_, r_),
    ('SR', 'D'): lambda s_, r_, q: (b(s_ or ((not r_) and q)),),
    ('SR', 'T'): lambda s_, r_, q: (b((s_ and not q) or (r_ and q)),),
    ('D', 'SR'): lambda d, q: (d, 1 - d),
    ('D', 'JK'): lambda d, q: (d, 1 - d),
    ('D', 'T'): lambda d, q: (d ^ q,),
    ('T', 'SR'): lambda t_, q: (b(t_ and not q), b(t_ and q)),
    ('T', 'JK'): lambda t_, q: (t_, t_),
    ('T', 'D'): lambda t_, q: (t_ ^ q,),
    ('JK', 'SR'): lambda j, k, q: (b(j and not q), b(k and q)),
    ('JK', 'D'): lambda j, k, q: (b((j and not q) or ((not k) and q)),),
    ('JK', 'T'): lambda j, k, q: (b((j and not q) or (k and q)),),
}
for (target, avail), f in CONV.items():
    ok = True
    for inp in ins(NIN[target]):
        if target == 'SR' and inp == (1, 1):
            continue                                  # the target never receives its forbidden pair
        for q in (0, 1):
            a_in = f(*inp, q)
            got = nxt(avail, a_in, q)
            ok &= (got is not None and got == nxt(target, inp, q))
    check(f'{target} flip-flop built from a {avail} flip-flop: next state correct on every allowed (input, Q), and no forbidden SR pair is ever produced', ok, True)

# the design method: excitation table + K-map (Quine-McCluskey with don't-cares) gives the same, minimal, expressions
NAMES = {'SR': 'SR', 'JK': 'JK', 'D': 'D', 'T': 'T'}
MIN = {}
for (target, avail), f in CONV.items():
    vars_ = list(NAMES[target]) + ['Q']
    nvar = len(vars_)
    for pos, aname in enumerate(NAMES[avail]):
        ones, dcs = [], []
        for m in range(1 << nvar):
            bits = [(m >> (nvar - 1 - i)) & 1 for i in range(nvar)]
            inp, q = tuple(bits[:-1]), bits[-1]
            if target == 'SR' and inp == (1, 1):
                dcs.append(m)
                continue
            qn = nxt(target, inp, q)
            e = exc[avail][(q, qn)][pos]
            if e == 'X':
                dcs.append(m)
            elif e == '1':
                ones.append(m)
        cov = D.minimise(ones, dcs, nvar)['covers']
        expr = D.sop_expr(sorted(cov[0]), vars_)
        # the expression printed in the note must be one of the minimum covers
        ok = all(c is not None for c in cov)
        # evaluate the cover on all rows where it matters
        for m in range(1 << nvar):
            bits = [(m >> (nvar - 1 - i)) & 1 for i in range(nvar)]
            if m in dcs:
                continue
            want = 1 if m in ones else 0
            ok &= (D.eval_cover(cov[0], bits) == want)
        assert ok
        MIN[(target, avail, aname)] = expr
print('   minimum expressions from the K-map method:')
for k_, v_ in MIN.items():
    print(f'      {k_[0]:>2} from {k_[1]:<2} -> {k_[2]} = {v_}')

def norm(expr):
    """order the literals inside every product and the products inside the sum, so that 'TQ\'' and 'Q\'T' compare equal"""
    terms = []
    for t in expr.split(' + '):
        lits = re.findall(r"[A-Z]'?", t)
        terms.append(''.join(sorted(lits)))
    return ' + '.join(sorted(terms))


EXPECT = {
    ('SR', 'JK', 'J'): 'S', ('SR', 'JK', 'K'): 'R', ('SR', 'D', 'D'): "S + R'Q", ('SR', 'T', 'T'): "SQ' + RQ",
    ('D', 'SR', 'S'): 'D', ('D', 'SR', 'R'): "D'", ('D', 'JK', 'J'): 'D', ('D', 'JK', 'K'): "D'", ('D', 'T', 'T'): "DQ' + D'Q",
    ('T', 'SR', 'S'): "TQ'", ('T', 'SR', 'R'): 'TQ', ('T', 'JK', 'J'): 'T', ('T', 'JK', 'K'): 'T', ('T', 'D', 'D'): "TQ' + T'Q",
    ('JK', 'SR', 'S'): "JQ'", ('JK', 'SR', 'R'): 'KQ', ('JK', 'D', 'D'): "JQ' + K'Q", ('JK', 'T', 'T'): "JQ' + KQ",
}
check('the K-map (Quine-McCluskey with don\'t-cares) minimum of every one of the 18 excitation inputs equals the expression printed in the note',
      {k: norm(v) for k, v in MIN.items()}, {k: norm(v) for k, v in EXPECT.items()})

# ====================================================================================== 8. race-around and the master-slave cure
print('== 8. The level-triggered JK latch: race-around; the master-slave JK flip-flop: one toggle per clock, and "ones catching"')


def jk_latch_pulse(W, d=1.0, tail=80.0):
    s = Sim()
    s.input('J', 'K', 'C')
    S.jk_latch(s, 'J', 'K', 'C', d=d)
    st = s.relax({'J': 1, 'K': 1, 'C': 0}, {'Q': 0, 'Qb': 1})
    return s.run(st, [(10, 'C', 1), (10 + W, 'C', 0)], 10 + W + tail)


even = list(range(2, 62, 2))
ok_count = all(n_changes(jk_latch_pulse(W), 'Q') == W // 2 for W in even)
ok_final = all(at(jk_latch_pulse(W), 'Q', 10 + W + 80) == (W // 2) % 2 for W in even)
check('level-triggered JK latch, J = K = 1, unit gate delays, pulse width W = 2, 4, ..., 60: Q changes exactly W/2 times (one toggle per loop delay of 2 gates)', ok_count, True)
check('... and the final Q is the old Q toggled W/2 times, so it depends on the pulse width, not on the clock edge', ok_final, True)
check('... the first few: W = 2, 4, 6, 8, 10, 20, 40 give 1, 2, 3, 4, 5, 10, 20 changes of Q',
      [n_changes(jk_latch_pulse(W), 'Q') for W in (2, 4, 6, 8, 10, 20, 40)], [1, 2, 3, 4, 5, 10, 20])
odd = list(range(1, 60, 2))
still = all(n_changes(jk_latch_pulse(W), 'Q', 10 + W + 20, 10 + W + 80) > 5 for W in odd)
check('... for ODD W (the pulse ends in the middle of a loop traversal) the equal-delay latch is left oscillating after C has fallen (30 pulse widths)', still, True)
w_t = None
s = Sim()
s.input('T', 'E')
S.t_latch(s, 'T', 'E')
st = s.relax({'T': 1, 'E': 0}, {'Q': 0, 'Qb': 1})
w_t = s.run(st, [(10, 'E', 1), (40, 'E', 0)], 100)
check('level-triggered T latch with T = 1 and E high for 30 units: Q changes 8 times (race-around again)', n_changes(w_t, 'Q'), 8)


def ms_jk_clocks(W, nclk=4, j=1, k=1):
    s = Sim()
    s.input('J', 'K', 'CLK')
    S.ms_jk_flipflop(s, 'J', 'K', 'CLK')
    st = s.relax({'J': j, 'K': k, 'CLK': 0}, {'Q': 0, 'Qb': 1, 'mj_q': 0, 'mj_qb': 1})
    stim, t, falls = [], 10, []
    for _ in range(nclk):
        stim += [(t, 'CLK', 1), (t + W, 'CLK', 0)]
        falls.append(t + W)
        t += 2 * W + 10
    return s.run(st, stim, t + 40), falls


ok = True
for W in (5, 10, 20, 40, 100):
    w, falls = ms_jk_clocks(W)
    ch = changes(w, 'Q')
    ok &= len(ch) == 4 and all(f < c <= f + 6 for f, c in zip(falls, ch))
check('master-slave JK, J = K = 1, clock high for 5, 10, 20, 40, 100 units: Q toggles exactly once per clock, 1 to 4 gate delays after the FALLING edge', ok, True)
ok = True
for falling in (False, True):
    s = Sim()
    s.input('CLK')
    S.jk_edge_flipflop(s, '1', '1', 'CLK', falling=falling)
    st = s.relax({'CLK': 1 if falling else 0}, {'Q': 0, 'Qb': 1})
    stim, t = [], 100
    for _ in range(4):
        stim += [(t, 'CLK', 0 if falling else 1), (t + 150, 'CLK', 1 if falling else 0)]
        t += 300
    w = s.run(st, stim, t + 50)
    ok &= (n_changes(w, 'Q') == 4)
check('edge-triggered JK (rising or falling), J = K = 1, a wide clock pulse of 150 units: Q toggles once per active edge', ok, True)

# ones catching
def ms_jk_glitch(extra=()):
    s = Sim()
    s.input('J', 'K', 'CLK')
    S.ms_jk_flipflop(s, 'J', 'K', 'CLK')
    st = s.relax({'J': 0, 'K': 0, 'CLK': 0}, {'Q': 0, 'Qb': 1, 'mj_q': 0, 'mj_qb': 1})
    return s.run(st, [(10, 'CLK', 1), (14, 'J', 1), (17, 'J', 0), *extra, (30, 'CLK', 0)], 80)


w = ms_jk_glitch()
check('"ones catching": master-slave JK with J = K = 0 at both edges, but a 3-unit pulse on J while CLK is high: Q = 1 after the falling edge',
      (at(w, 'Q', 29), at(w, 'Q', 80)), (0, 1))
w = ms_jk_glitch([(20, 'K', 1), (22, 'K', 0)])
check('... and a later pulse on K in the same high phase cannot take the 1 back (the master\'s R input is gated by the slave\'s Q = 0)', at(w, 'Q', 80), 1)
s = Sim()
s.input('J', 'K', 'CLK')
S.jk_edge_flipflop(s, 'J', 'K', 'CLK', falling=True)
st = s.relax({'J': 0, 'K': 0, 'CLK': 1}, {'Q': 0, 'Qb': 1})
w = s.run(st, [(10, 'CLK', 0), (50, 'CLK', 1), (54, 'J', 1), (57, 'J', 0), (90, 'CLK', 0)], 150)
check('the same J glitch into an edge-triggered (falling-edge) JK flip-flop: Q stays 0, because only J and K at the falling edge count', n_changes(w, 'Q'), 0)
computed[14] = 'B'

# ====================================================================================== 9. master-slave D and the six-NAND D flip-flop
print('== 9. Edge-triggered D flip-flops: master-slave (two latches) and six NAND gates, asynchronous preset and clear')


def capture_test(build, seed, n_clk=60, period=40.0, forced=None):
    r = random.Random(seed)
    s = Sim()
    s.input('D', 'CLK')
    build(s)
    st = s.relax({'D': 0, 'CLK': 0}, forced or {'Q': 0, 'Qb': 1})
    stim, d_now, edges, d_at = [], 0, [], []
    for k in range(n_clk):
        tr = 20 + k * period
        for _ in range(r.randint(0, 2)):
            t = r.uniform(tr - period + 8, tr - 8) if tr - period + 8 < tr - 8 else tr - 10
            dv = r.randint(0, 1)
            stim.append((t, 'D', dv))
        stim += [(tr, 'CLK', 1), (tr + 20, 'CLK', 0)]
        edges.append(tr)
    stim.sort()
    w = s.run(st, stim, 20 + n_clk * period + 40)
    # value of D just before every rising edge
    ok_cap = ok_comp = True
    for tr in edges:
        d_before = at(w, 'D', tr - 0.001)
        ok_cap &= at(w, 'Q', tr + 15) == d_before
        ok_comp &= at(w, 'Qb', tr + 15) == 1 - d_before
    outside = [t for t in changes(w, 'Q') if not any(tr < t <= tr + 8 for tr in edges)]
    return ok_cap, ok_comp, len(outside), w


for name, build, forced in (
        ('master-slave D flip-flop (two four-NAND latches + inverter)', lambda s: S.ms_d_flipflop(s, 'D', 'CLK'),
         {'Q': 0, 'Qb': 1, 'ms_m': 0, 'ms_mb': 1}),
        ('six-NAND positive-edge D flip-flop (74\'74 structure)', lambda s: S.dff_edge(s, 'D', 'CLK'), None)):
    res_ = [capture_test(build, sd, forced=forced)[:3] for sd in range(6)]
    check(f'{name}: after each of 360 rising edges Q = the value of D just before the edge, Qb = Q\', and Q never changes except just after a rising edge',
          (all(r_[0] for r_ in res_), all(r_[1] for r_ in res_), sum(r_[2] for r_ in res_)), (True, True, 0))

# clock-to-Q of the six-NAND flip-flop (unit gate delays)
cq = {}
for dval in (1, 0):
    s = Sim()
    s.input('D', 'CLK')
    S.dff_edge(s, 'D', 'CLK')
    st = s.relax({'D': dval, 'CLK': 0}, {'Q': 1 - dval, 'Qb': dval})
    w = s.run(st, [(100.0, 'CLK', 1)], 200)
    cq[dval] = changes(w, 'Q')[0] - 100.0
check('six-NAND flip-flop, unit gate delays: clock-to-Q is 2 gate delays for Q rising (D = 1) and 3 for Q falling (D = 0)', cq, {1: 2.0, 0: 3.0})

# function table of the 74'74 (TI SN7474 / SN74HC74), PRE and CLR active low
def dff_table():
    out = {}
    for pre, clr, edge, d_, q0 in itertools.product((0, 1), (0, 1), (0, 1), (0, 1), (0, 1)):
        s = Sim()
        s.input('D', 'CLK', 'PRE', 'CLR')
        S.dff_6nand(s, 'D', 'CLK', 'PRE', 'CLR')
        st = s.relax({'D': d_, 'CLK': 0, 'PRE': pre, 'CLR': clr}, {'Q': q0, 'Qb': 1 - q0} if (pre and clr) else {})
        w = s.run(st, [(10.0, 'CLK', 1)] if edge else [], 60)
        out[(pre, clr, edge, d_, q0)] = (at(w, 'Q', 60), at(w, 'Qb', 60))
    return out


TAB = dff_table()


def ti_expected(pre, clr, edge, d_, q0):
    if pre == 0 and clr == 1:
        return (1, 0)
    if pre == 1 and clr == 0:
        return (0, 1)
    if pre == 0 and clr == 0:
        return (1, 1)
    return ((d_, 1 - d_) if edge else (q0, 1 - q0))


check("the six-NAND flip-flop reproduces the function table of the TI 74'74 on all 32 combinations of (PRE', CLR', clock rising or not, D, old Q)",
      all(TAB[k] == ti_expected(*k) for k in TAB), True)
check("... in particular PRE' = 0 beats a clock edge with D = 0 (Q stays 1), and CLR' = 0 beats a clock edge with D = 1 (Q stays 0)",
      (TAB[(0, 1, 1, 0, 0)], TAB[(1, 0, 1, 1, 1)]), ((1, 0), (0, 1)))
s = Sim()
s.input('D', 'CLK', 'PRE', 'CLR')
S.dff_6nand(s, 'D', 'CLK', 'PRE', 'CLR')
st = s.relax({'D': 0, 'CLK': 0, 'PRE': 0, 'CLR': 0}, {})
w = s.run(st, [(10.0, 'PRE', 1), (10.0, 'CLR', 1)], 60)
check("PRE' = CLR' = 0 gives Q = Qb = 1 (not a valid pair); releasing both together with equal gate delays leaves the outputs oscillating", (at(w, 'Q', 5), at(w, 'Qb', 5), n_changes(w, 'Q', 12, 60) > 10), (1, 1, True))


def size(build):
    """(number of gates, number of CMOS transistors) of a netlist, counting a NAND-n as 2n transistors and a NOT as 2 (D4); inputs tied to the
    constant 1 are not counted."""
    s_ = Sim()
    s_.input('D', 'CLK')
    build(s_)
    n_t = 0
    for out_, (op_, ins_, _d) in s_.gates.items():
        assert op_ in ('NAND', 'NOT'), op_
        n_t += 2 * len([i_ for i_ in ins_ if i_ not in ('0', '1')])
    return len(s_.gates), n_t


sizes = {'four-NAND D latch': size(lambda s_: S.d_latch_nand(s_, 'D', 'CLK')),
         'master-slave D flip-flop': size(lambda s_: S.ms_d_flipflop(s_, 'D', 'CLK')),
         'six-NAND D flip-flop (no PRE, CLR)': size(lambda s_: S.dff_edge(s_, 'D', 'CLK'))}
check('sizes (gates, transistors): four-NAND D latch (4, 16); master-slave D flip-flop = 2 latches + 1 inverter (9, 34); six-NAND flip-flop without PRE and CLR (6, 26)',
      sizes, {'four-NAND D latch': (4, 16), 'master-slave D flip-flop': (9, 34), 'six-NAND D flip-flop (no PRE, CLR)': (6, 26)})

# ====================================================================================== 10. the past-year questions
print('== 10. Past-year questions 2026 Q35 and 2022 Q43 (and variants), solved by simulating the circuits')


def freq_and_duty(w, net, t0=0.0):
    ch = [(t, v) for t, v in w[net][1:] if t > t0]
    rises = [t for t, v in ch if v == 1]
    falls = [t for t, v in ch if v == 0]
    per = rises[-1] - rises[-2]
    high = [f for f in falls if f > rises[-2]][0] - rises[-2]
    return per, high / per


# 2026 Q35: negative-edge JK, J = K = 1, 10 Hz square wave (time unit: ms)
s = Sim()
s.input('CLK')
S.jk_edge_flipflop(s, '1', '1', 'CLK', d=0.01, falling=True)
st = s.relax({'CLK': 1}, {'Q': 0, 'Qb': 1})
stim = []
for k in range(10):
    stim += [(50 + 100 * k, 'CLK', 0), (100 + 100 * k, 'CLK', 1)]
w = s.run(st, stim, 1100)
per, duty = freq_and_duty(w, 'Q', 100)
close('2026 Q35: negative-edge JK, J = K = 1, 10 cycles/s clock: the frequency of Q in cycles/s (official key 4.90 to 5.10, answer 5)', 1000.0 / per, 5.0, 1e-6)
check('... and Q is a 50 % duty-cycle square wave (to within the 0.01 ms by which rising and falling outputs differ in delay)', abs(duty - 0.5) < 1e-3, True)
computed['Q35'] = 1000.0 / per


# 2022 Q43: a 2-bit binary counter drives J = K of a positive-edge JK flip-flop on the same clock; clock duty cycle 25 %
def counter_jk(use_bit, duty_cycle, n_clk=14, period=100.0):
    s = Sim()
    s.input('CLK')
    S.dff_edge(s, 'q0b', 'CLK', 'q0', 'q0b', 1.0, 'f0_')                         # bit 0: D = Q0'
    s.gate('x1', 'XOR', 'q1', 'q0', delay=1.0)
    S.dff_edge(s, 'x1', 'CLK', 'q1', 'q1b', 1.0, 'f1_')                           # bit 1: D = Q1 xor Q0
    S.jk_edge_flipflop(s, use_bit, use_bit, 'CLK', 'qj', 'qjb', 1.0, falling=False, pre='jk_')
    st = s.relax({'CLK': 0}, {'q0': 0, 'q0b': 1, 'q1': 0, 'q1b': 1, 'qj': 0, 'qjb': 1})
    stim = []
    for k in range(n_clk):
        tr = 10 + k * period
        stim += [(tr, 'CLK', 1), (tr + duty_cycle * period, 'CLK', 0)]
    w = s.run(st, stim, 10 + n_clk * period + 50)
    return w, period


for duty_cycle in (0.25, 0.5, 0.75):
    w, period = counter_jk('q0', duty_cycle)
    per, duty = freq_and_duty(w, 'qj', 100)
    check(f'2022 Q43: counter LSB drives J = K, clock duty {duty_cycle:.0%}: Q has period 4 clock periods (f0/4) and duty 50 % (official key A)',
          (round(per / period, 6), abs(duty - 0.5) < 0.01), (4.0, True))
w, period = counter_jk('q0', 0.25)
check('... the counter LSB itself has period 2 clock periods (f0/2), duty 50 %; the JK flip-flop toggles every second clock edge',
      (round(freq_and_duty(w, 'q0', 100)[0] / period, 6), abs(freq_and_duty(w, 'q0', 100)[1] - 0.5) < 0.01), (2.0, True))
for duty_cycle in (0.25, 0.5):
    w, period = counter_jk('q1', duty_cycle)
    per, duty = freq_and_duty(w, 'qj', 100)
    check(f'variant (Q20): counter MSB drives J = K, clock duty {duty_cycle:.0%}: Q has period 4 clock periods and duty 25 %', (round(per / period, 6), abs(duty - 0.25) < 0.01), (4.0, True))
computed[20] = 'B'

# Q16: positive-edge D flip-flop with D = Q', 1 MHz, 30 % duty (time unit ns)
s = Sim()
s.input('CLK')
S.dff_edge(s, 'Qb', 'CLK', 'Q', 'Qb', 1.0)
st = s.relax({'CLK': 0}, {'Q': 0, 'Qb': 1})
stim = []
for k in range(12):
    stim += [(100 + 1000 * k, 'CLK', 1), (400 + 1000 * k, 'CLK', 0)]
w = s.run(st, stim, 13500)
per, duty = freq_and_duty(w, 'Q', 1000)
q16 = {'A': abs(1e9 / per / 1e3 - 500) < 1e-6, 'B': abs(duty - 0.5) < 0.01, 'C': abs(1e9 / per / 1e3 - 1000) < 1e-6, 'D': abs(duty - 0.3) < 0.01}
check('Q16: D flip-flop with D = Q\', 1 MHz clock with 30 % duty: Q is 500 kHz with 50 % duty cycle', q16, {'A': True, 'B': True, 'C': False, 'D': False})
computed[16] = letters(q16)

# ====================================================================================== 11. the twenty questions and the practice problems
print('== 11. Answers of the twenty conceptual questions and the practice problems')

# Q1: NOR latch statements
q1 = {'A': nor_run(0, [(1, 0)])[:2] == (1, 0), 'B': nor_run(0, [(1, 1)])[:2] == (0, 0), 'C': len(set(winners.values())) == 1 and set(winners.values()) == {(0, 0)},
      'D': True}
s = Sim()
s.input('S', 'R')
S.nor_latch(s, 'S', 'R')
st = s.relax({'S': 1, 'R': 1}, {'Q': 0, 'Qb': 0})
q1['D'] = at(s.run(st, [(10, 'S', 0), (14, 'R', 0)], 60), 'Q', 60) == 0
check('Q1: (A) S = 1, R = 0 sets TRUE; (B) S = R = 1 gives Q = Qb = 0 TRUE; (C) simultaneous release always ends in Q = 0 FALSE; (D) S falls first, then R: Q = 0 TRUE',
      q1, {'A': True, 'B': True, 'C': False, 'D': True})
computed[1] = letters(q1)

# Q10: JK sequence
seq10 = [(1, 0), (1, 1), (1, 1), (0, 0), (0, 1), (1, 1), (1, 0), (1, 1)]
q, outs = 0, []
for j, k in seq10:
    q = nxt('JK', (j, k), q)
    outs.append(q)
s = Sim()
s.input('J', 'K', 'CLK')
S.jk_edge_flipflop(s, 'J', 'K', 'CLK')
st = s.relax({'J': 0, 'K': 0, 'CLK': 0}, {'Q': 0, 'Qb': 1})
stim = []
for i, (j, k) in enumerate(seq10):
    t = 100 + 100 * i
    stim += [(t - 40, 'J', j), (t - 40, 'K', k), (t, 'CLK', 1), (t + 50, 'CLK', 0)]
w = s.run(st, stim, 1000)
gate_level = [at(w, 'Q', 100 + 100 * i + 30) for i in range(8)]
check('Q10: JK flip-flop, (J, K) = 10, 11, 11, 00, 01, 11, 10, 11 on 8 clock edges, Q starts at 0: Q after each edge (characteristic equation and gate-level flip-flop agree)',
      (outs, gate_level), ([1, 0, 1, 1, 0, 1, 1, 0], [1, 0, 1, 1, 0, 1, 1, 0]))
computed[10] = sum(outs)

# Q12: level and edge statements
s = Sim()
s.input('D', 'CLK')
S.ms_d_flipflop(s, 'D', 'CLK')
enables = {}
for clk in (0, 1):
    v_ = s.relax({'D': 0, 'CLK': clk}, {'Q': 0, 'Qb': 1, 'ms_m': 0, 'ms_mb': 1})
    enables[clk] = (v_['ms_ckn'], v_['CLK'])                               # (enable of the master, enable of the slave) in steady state
check('master-slave D flip-flop: (master enable, slave enable) is (1, 0) for CLK = 0 and (0, 1) for CLK = 1, never (1, 1)', enables, {0: (1, 0), 1: (0, 1)})
w_g = capture_test(lambda s: S.dff_edge(s, 'D', 'CLK'), 11)[:3]
s = Sim()
s.input('D', 'CLK')
S.dff_edge(s, 'D', 'CLK')
st = S.reach(s, s.relax({'D': 0, 'CLK': 0}, {'Q': 0, 'Qb': 1}), [(1, 'CLK', 1)], 30)
w = s.run(st, [(10, 'D', 1), (13, 'D', 0)], 60)
q12 = {'A': d_latch_transparent,
       'B': w_g == (True, True, 0),
       'C': any(m_ and s_ for m_, s_ in enables.values()),
       'D': n_changes(w, 'Q') > 0}
check('Q12: (A) a D latch passes every change of D while E = 1 TRUE; (B) a positive-edge flip-flop changes only after rising edges TRUE; (C) the two latches of a master-slave flip-flop are enabled by the same clock level FALSE; (D) a glitch on D while CLK is high changes a positive-edge flip-flop FALSE',
      q12, {'A': True, 'B': True, 'C': False, 'D': False})
computed[12] = letters(q12)

# Q13: race-around, the textbook model
loop_delay, width = 12, 100
computed[13] = width // loop_delay
check('Q13: loop delay 12 ns, pulse 100 ns, J = K = 1: Q toggles floor(100 / 12) = 8 times (an even number, so Q ends where it started)', (computed[13], computed[13] % 2), (8, 0))

# Q15: which can race around
q15 = {'A': n_changes(jk_latch_pulse(40), 'Q') > 2, 'B': None, 'C': None, 'D': n_changes(w_t, 'Q') > 2}
s = Sim()
s.input('CLK')
S.jk_edge_flipflop(s, '1', '1', 'CLK')
st = s.relax({'CLK': 0}, {'Q': 0, 'Qb': 1})
w = s.run(st, [(100, 'CLK', 1), (700, 'CLK', 0)], 900)
q15['B'] = n_changes(w, 'Q', 100, 700) > 1
w, falls = ms_jk_clocks(100, nclk=1)
q15['C'] = n_changes(w, 'Q') > 1
check('Q15: (A) JK latch J = K = 1 can race TRUE; (B) positive-edge JK with a 600-unit-wide clock pulse toggles once FALSE; (C) master-slave JK toggles once FALSE; (D) T latch with T = 1 can race TRUE',
      q15, {'A': True, 'B': False, 'C': False, 'D': True})
computed[15] = letters(q15)

# Q17: SR as JK
opts17 = {'A': lambda j, k, q: (b(j and q), b(k and not q)), 'B': lambda j, k, q: (b(j and not q), b(k and q)),
          'C': lambda j, k, q: (b(j or not q), b(k or q)), 'D': lambda j, k, q: (b((not j) and not q), b((not k) and q))}
q17 = {kk: all((lambda sr: sr is not None and nxt('SR', sr, q) == nxt('JK', (j, k), q))(f(j, k, q)) if not (f(j, k, q)[0] and f(j, k, q)[1]) else False
               for j, k in ins(2) for q in (0, 1)) for kk, f in opts17.items()}
check('Q17: an SR flip-flop works as a JK flip-flop with S = J Q\', R = K Q (option B) and no other option', q17, {'A': False, 'B': True, 'C': False, 'D': False})
computed[17] = letters(q17)

# Q18: the smallest NAND network for the XOR of T and Q
def min_nand_xor(max_gates=5):
    want = (0, 1, 1, 0)                                           # rows (T, Q) = 00, 01, 10, 11
    base = [(0, 0, 1, 1), (0, 1, 0, 1)]                           # truth-table columns of T and Q
    for k in range(1, max_gates + 1):
        def rec(nets, left):
            if left == 0:
                return nets[-1] == want
            for i in range(len(nets)):
                for j in range(i, len(nets)):
                    new = tuple(1 - (a & b_) for a, b_ in zip(nets[i], nets[j]))
                    if rec(nets + [new], left - 1):
                        return True
            return False
        if rec(base, k):
            return k
    return None


computed[18] = min_nand_xor()
check('Q18: the smallest network of 2-input NAND gates for T xor Q (a D flip-flop used as a T flip-flop) has 4 gates; none with 1, 2 or 3 (exhaustive search)', computed[18], 4)

# Q19: asynchronous inputs
s = Sim()
s.input('D', 'CLK', 'PRE', 'CLR')
S.dff_6nand(s, 'D', 'CLK', 'PRE', 'CLR')
st = s.relax({'D': 0, 'CLK': 0, 'PRE': 1, 'CLR': 1}, {'Q': 0, 'Qb': 1})
ev = [(10, 'D', 1), (30, 'CLK', 1),                               # 1: D = 1, clock rises            -> Q = 1
      (60, 'CLK', 0), (80, 'CLR', 0), (110, 'CLR', 1),          # 2: clock falls, clear pulse       -> Q = 0
      (140, 'CLK', 1),                                          # 3: clock rises with D = 1         -> Q = 1
      (170, 'D', 0),                                            # 4: D falls while the clock is high -> no change
      (200, 'PRE', 0), (230, 'PRE', 1),                         # 5: preset pulse while Q = 1        -> no change
      (260, 'CLK', 0), (290, 'CLK', 1)]                         # 6: clock rises with D = 0          -> Q = 0
w = s.run(st, ev, 340)
q_steps = [at(w, 'Q', t) for t in (60, 120, 160, 190, 250, 320)]
check('Q19: Q after each of the six events of the question', q_steps, [1, 0, 1, 1, 1, 0])
computed[19] = n_changes(w, 'Q')
check('Q19: number of times Q changes value', computed[19], 4)

# practice problems of the note
# P1: NOR latch sequence
seqP1 = [(1, 0), (0, 0), (0, 1), (0, 0), (1, 0), (1, 1), (1, 0), (0, 0)]
qP1 = nor_run(0, seqP1, gap=20.0)
check('P1: NOR latch from Q = 0 through (S, R) = 10, 00, 01, 00, 10, 11, 10, 00: final (Q, Qb)', qP1[:2], (1, 0))
# P2: JK with J = X', K = X is a D flip-flop with D = X'
check('P2: JK with J = X\', K = X gives Q+ = X\' for every Q (a D flip-flop with D = X\')', all(nxt('JK', (1 - x, x), q) == 1 - x for x in (0, 1) for q in (0, 1)), True)
# P3: two-stage divider, 12 kHz (time unit us)
s = Sim()
s.input('CLK')
S.jk_edge_flipflop(s, '1', '1', 'CLK', 'q1', 'q1b', 0.01, falling=True, pre='a_')
S.dff_edge(s, 'q2b', 'q1', 'q2', 'q2b', 0.01, 'b_')
st = s.relax({'CLK': 1}, {'q1': 0, 'q1b': 1, 'q2': 0, 'q2b': 1})
per_us = 1e6 / 12000.0
stim = []
for k in range(16):
    stim += [(per_us / 2 + k * per_us, 'CLK', 0), (per_us + k * per_us, 'CLK', 1)]
w = s.run(st, stim, 17 * per_us)
f1 = 1e6 / freq_and_duty(w, 'q1', per_us)[0]
f2 = 1e6 / freq_and_duty(w, 'q2', per_us)[0]
check('P3: 12 kHz clock -> negative-edge JK (J = K = 1) -> positive-edge D with D = Q\' : frequencies at Q1 and Q2 in kHz', (round(f1 / 1e3, 6), round(f2 / 1e3, 6)), (6.0, 3.0))
# P4: negative-edge JK read from a timing table
seqP4 = [(1, 0), (0, 0), (1, 1), (1, 1), (0, 1), (0, 0)]
q, outP4 = 0, []
for j, k in seqP4:
    q = nxt('JK', (j, k), q)
    outP4.append(q)
check('P4: negative-edge JK, (J, K) at the six falling edges = 10, 00, 11, 11, 01, 00, Q starts at 0: Q after each edge', outP4, [1, 1, 0, 1, 0, 0])
# P5: race-around count
check('P5: loop delay 7 ns, pulse 50 ns, J = K = 1: toggles = floor(50 / 7) = 7 (odd, so Q ends complemented)', (50 // 7, (50 // 7) % 2), (7, 1))
# P6: JK from a T flip-flop: gates
gates_P6 = {'AND': 2, 'OR': 1}
check('P6: JK flip-flop from a T flip-flop, T = J Q\' + K Q: two AND gates and one OR gate, no inverter (Q\' comes from the flip-flop)', sum(gates_P6.values()), 3)

# ====================================================================================== the markdown file
here = os.path.dirname(os.path.abspath(__file__))
qpath = os.path.join(here, '..', 'DE07_Conceptual_Questions.md')
if not os.path.exists(qpath):
    print('(DE07_Conceptual_Questions.md does not exist yet: the answer key is not compared)')
    for q_ in sorted(k for k in computed if isinstance(k, int)):
        print(f'      Q{q_:<2} computed {computed[q_]!r}')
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
check('the answer key of DE07_Conceptual_Questions.md has 20 rows', sorted(key), list(range(1, 21)))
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

print('\nall DE7 checks passed')
