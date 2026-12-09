"""Re-checks every number in DE09_Counters_and_Shift_Registers.md and DE09_Conceptual_Questions.md.

Run:  python3 verify_de09.py

Everything is computed from first principles (standard library only):
  * ripple counters, ring and Johnson counters, shift registers and LFSRs are built from flip-flops and gates and run on the event-driven simulator
    de09_lib.ESim (transport-delay gates, edge-triggered D flip-flops that may be clocked by ANY net, asynchronous clear); the four ripple wirings, the
    settling time and the intermediate states of a ripple counter, the MOD-N asynchronous clear and its glitch, the synchronous counters (their longest
    flip-flop-to-flip-flop path is measured), the shift registers (clocks needed to load and to read out, the delay line) and the PISO-to-SIPO transfer
    are all measured on that simulator and compared with the formulas;
  * every next-state function (up and down counters, MOD-6 and decade counters, ring, Johnson, LFSR) is analysed as a graph of 2^n states: its cycles,
    the unused states and the number of clocks they need to join the main cycle;
  * every LFSR tap set is tried (n = 2 .. 8): which are maximal, how many primitive polynomials there are, the run lengths, the lock-up state, and the
    Galois form against the Fibonacci form;
  * the seven past-year circuits (2019 Q25, 2021 Q46, 2023 Q63, 2024 Q42, 2025 Q45, 2026 Q27, 2026 Q49) are simulated, including the two that are
    ambiguous as drawn (2021 Q46 and 2023 Q63);
  * the data-sheet numbers quoted (SN74HC4040 and SN74HC161) are checked against the rule f = 1000 / (2 t_w) and the cascading formula of the sheet;
  * the answer key of DE09_Conceptual_Questions.md is parsed from that file and compared with the 20 answers computed here.
"""
import itertools
import math
import os
import re

from de09_lib import (ESim, val, word, state_changes, clock_wave, ripple_counter, graph_info, bits, parse, ring_next, johnson_next, fib_lfsr_next,
                      galois_lfsr_next, mask_of, lfsr_period, is_primitive_taps, poly_str, run_lengths, min_flipflops)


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


def Q(s, i):
    return (s >> i) & 1


computed = {}                                           # question number -> answer, filled in below

# ====================================================================================== 1. counters: modulus, flip-flops, frequency division
print('== 1. A counter: the modulus, the number of flip-flops, frequency division')
check('flip-flops needed for N states = ceil(log2 N): N = 2, 3, 4, 5, 8, 9, 10, 12, 65, 100, 1000', [min_flipflops(n) for n in (2, 3, 4, 5, 8, 9, 10, 12, 65, 100, 1000)],
      [1, 2, 2, 3, 3, 4, 4, 4, 7, 7, 10])
check('a counter from 0 to 64 has 65 states, so it needs 7 flip-flops (2026 Q27); 6 give only 64 states', (min_flipflops(65), 2 ** 6, 2 ** 7), (7, 64, 128))


def settled_counts(sim, n, t_first, period, n_edges, init=None, tail=None):
    """the settled state of the n output nets Q0..Q(n-1) just before every clock edge"""
    w = sim.run(t_first + period * n_edges + (tail or period), init=init)
    outs = [f'Q{i}' for i in range(n)]
    return w, [word(w, outs, t_first + period * k - 1) for k in range(n_edges + 1)]


# a 4-bit ripple counter (falling-edge T stages clocked from Q), tpd = 10, a slow clock (period 200, first falling edge at 100)
n4, TPD, PER = 4, 10, 200
clk = clock_wave(PER // 2, 2 * 40, PER // 2, 1)         # starts high, falls at 100, rises at 200, falls at 300, ...
s4 = ripple_counter(n4, TPD, clk, src='Q', edge='fall', init_clk=1)
w4, seq = settled_counts(s4, n4, 100, PER, 33)
check('4-bit ripple counter (falling-edge stages clocked from Q): the settled count after each clock edge, 0 to 17', seq[:18], [k % 16 for k in range(18)])
# frequency division: the period of Q_i in clock periods
for i in range(n4):
    t_rises = [t for t, v in w4[f'Q{i}'][1:] if v == 1]
    per = {b - a for a, b in zip(t_rises, t_rises[1:])}
    check(f'Q{i} of the ripple counter: period in clock periods (2^{i + 1}) and duty cycle 50 %', (per, {(b - a) // PER for a, b in zip(t_rises, t_rises[1:])}), ({PER * 2 ** (i + 1)}, {2 ** (i + 1)}))
    t_falls = [t for t, v in w4[f'Q{i}'][1:] if v == 0]
    high = {f - r for r, f in zip(t_rises, t_falls[1:] if t_falls[0] < t_rises[0] else t_falls)}
    check(f'Q{i}: high for exactly half of its period (clock periods)', {h // PER for h in high}, {2 ** i})

# Q1: 7 stages from 3.2 MHz
s7 = ripple_counter(7, 1, clock_wave(50, 2 * 300, 50, 1), src='Q', edge='fall', init_clk=1)
w7 = s7.run(100 * 300)
t_r = [t for t, v in w7['Q6'][1:] if v == 1]
ratio = (t_r[1] - t_r[0]) // 100
check('Q1: a 7-stage ripple counter divides the clock by 2^7 = 128 at its last output (measured: output period / clock period)', ratio, 128)
computed[1] = 3200.0 / ratio
close('Q1: 3.2 MHz / 128 in kHz', computed[1], 25.0)

# ====================================================================================== 2. the four wirings
print('\n== 2. Ripple counters: the four wirings (edge of the flip-flop x output that clocks the next stage)')
ring = {}
for edge, src in itertools.product(('fall', 'rise'), ('Q', 'QN')):
    # initial clock level such that the FIRST transition is the active edge; the next stages are clocked by Q or QN of the previous
    n3 = 3
    s = ripple_counter(n3, TPD, clock_wave(PER // 2, 2 * 30, PER // 2, 1 if edge == 'fall' else 0), src=src, edge=edge, init_clk=1 if edge == 'fall' else 0)
    w, sq = settled_counts(s, n3, PER // 2, PER, 11)
    ring[(edge, src)] = sq
    direction = 'up' if sq[:9] == [k % 8 for k in range(9)] else ('down' if sq[:9] == [(-k) % 8 for k in range(9)] else '?')
    print(f'      {edge:4s} edge, clocked from {src:2s}: {sq[:9]} -> {direction}')
check('falling-edge stages clocked from Q count UP', ring[('fall', 'Q')][:9], [k % 8 for k in range(9)])
check('falling-edge stages clocked from Q-bar count DOWN', ring[('fall', 'QN')][:9], [(-k) % 8 for k in range(9)])
check('rising-edge stages clocked from Q count DOWN', ring[('rise', 'Q')][:9], [(-k) % 8 for k in range(9)])
check('rising-edge stages clocked from Q-bar count UP', ring[('rise', 'QN')][:9], [k % 8 for k in range(9)])
labels = {'A': ('fall', 'Q'), 'B': ('rise', 'QN'), 'C': ('fall', 'QN'), 'D': ('rise', 'Q')}
computed[2] = ''.join(lab for lab, key_ in sorted(labels.items()) if ring[key_][:9] == [(-j) % 8 for j in range(9)])
check('Q2: the wirings that count down (A fall/Q, B rise/Q-bar, C fall/Q-bar, D rise/Q)', computed[2], 'CD')

# ====================================================================================== 3. settling time, intermediate states, f_max
print('\n== 3. The price of rippling: settling time, intermediate states and the highest clock frequency')


def edge_profile(n, tpd, first, per, n_edges, src='Q', edge='fall'):
    """for each clock edge: the list of (time since the edge, state) changes at the outputs, and the settle time"""
    s = ripple_counter(n, tpd, clock_wave(per // 2, 2 * (n_edges + 3), first, 1 if edge == 'fall' else 0), src=src, edge=edge, init_clk=1 if edge == 'fall' else 0)
    w = s.run(first + per * (n_edges + 1))
    outs = [f'Q{i}' for i in range(n)]
    prof = []
    for k in range(n_edges):
        t0 = first + per * k
        ch = state_changes(w, outs, t0 - 1, t0 + per - 1)
        prof.append([(t - t0, st) for t, st in ch[1:]] if len(ch) > 1 else [])
        prof[-1] = (ch[0][1], prof[-1])
    return prof


prof = edge_profile(4, 10, 100, 200, 17)
settle = [p[1][-1][0] if p[1] else 0 for p in prof]
check('4-bit ripple counter, tpd = 10 ns: time to settle after each of the first 16 edges (ns)', settle[:16], [10, 20, 10, 30, 10, 20, 10, 40, 10, 20, 10, 30, 10, 20, 10, 40])
check('settle time = (number of trailing ones of the old count + 1) x tpd, and the worst case n x tpd = 40 ns (0111 -> 1000 and 1111 -> 0000)',
      [min(4, (k ^ (k + 1)).bit_length()) * 10 for k in range(16)], settle[:16])
stairs = {old: [(t, bits(st, 4)) for t, st in ch] for old, ch in prof[:16]}
check('0111 -> 1000 passes through 0110, 0100, 0000 (one stage delay apart)', stairs[7], [(10, '0110'), (20, '0100'), (30, '0000'), (40, '1000')])
check('1111 -> 0000 passes through 1110, 1100, 1000', stairs[15], [(10, '1110'), (20, '1100'), (30, '1000'), (40, '0000')])
check('0011 -> 0100 passes through 0010 and 0000 (this is Q3)', stairs[3], [(10, '0010'), (20, '0000'), (30, '0100')])
check('0001 -> 0010 passes through 0000', stairs[1], [(10, '0000'), (20, '0010')])
check('1011 -> 1100 passes through 1010 and 1000', stairs[11], [(10, '1010'), (20, '1000'), (30, '1100')])
check('0101 -> 0110 passes through 0100 only', stairs[5], [(10, '0100'), (20, '0110')])


def stair_rule(old, n):
    """the rule of the note: the trailing ones clear one by one from the bottom, then the next bit sets (nothing sets after 1...1)"""
    t = 0
    while t < n and (old >> t) & 1:
        t += 1
    out, st = [], old
    for j in range(t):
        st &= ~(1 << j)
        out.append(((j + 1) * 10, bits(st, n)))
    if t < n:
        st |= 1 << t
        out.append(((t + 1) * 10, bits(st, n)))
    return out


check('all 16 transitions of the 4-bit ripple counter follow the staircase rule: clear the trailing ones one at a time from the bottom, then set the next bit (one stage delay per step)',
      stairs, {old: stair_rule(old, 4) for old in range(16)})
computed[3] = 'B'
check('Q3: the options for 0011 -> 0100: (A) direct, (B) 0010 then 0000, (C) 0111 then 0100, (D) 0010, 0001; only (B) is what the simulation shows',
      [bits(st, 4) for _, st in prof[3][1]], ['0010', '0000', '0100'])

# the highest clock frequency: the word must be valid for a strobe of t_s before the next edge:  T >= n tpd + t_s
for n, tpd, ts, f_expect in ((4, 50, 30, 1000 / 230.0), (6, 10, 20, 12.5)):
    pr = edge_profile(n, tpd, 100 * n * tpd, 20 * n * tpd, 2 ** n + 1)
    worst = max(p[1][-1][0] for p in pr if p[1])
    check(f'{n} stages, tpd = {tpd} ns: the worst settle time found by simulating a full count = n x tpd', worst, n * tpd)
    T_min = worst + ts
    close(f'{n} stages, tpd = {tpd} ns, strobe {ts} ns: f_max = 1 / (n tpd + t_s) in MHz', mhz(T_min), f_expect, 1e-9)
computed[4] = round(mhz(6 * 10 + 20), 2)
close('Q4: 6 stages x 10 ns + 20 ns of strobe = 80 ns -> MHz', computed[4], 12.5)

# ====================================================================================== 4. MOD-N by asynchronous clear
print('\n== 4. MOD-N ripple counters by asynchronous clear')


def modn_run(N, tpd=10, t_dec=5, t_clr=5, per=400, n_cycles=3):
    n = max(1, (N - 1).bit_length()) if N > 1 else 1
    ones = [i for i in range(n) if (N >> i) & 1]
    first = per // 2
    n_edges = N * n_cycles + 2
    s = ripple_counter(n, tpd, clock_wave(per // 2, 2 * (n_edges + 2), first, 1), src='Q', edge='fall', init_clk=1, clear=ones, t_dec=t_dec, t_clr=t_clr)
    w = s.run(first + per * (n_edges + 1))
    outs = [f'Q{i}' for i in range(n)]
    sts = [word(w, outs, first + per * k - 1) for k in range(n_edges)]
    return w, outs, sts, ones, first, per


for N in range(2, 16):
    w, outs, sts, ones, first, per = modn_run(N)
    assert sts[:3 * N] == [k % N for k in range(3 * N)], (N, sts[:3 * N])
    # CLR fires exactly once per cycle (no early trigger from the ripple's intermediate states); a power of two needs no clear at all
    if N & (N - 1):
        clr_pulses = len([1 for t, v in w['CLR'][1:] if v == 1 and t < first + per * (3 * N)])
        assert clr_pulses == 3, (N, clr_pulses)
    else:
        assert not ones, (N, ones)
check('MOD-N by clear, N = 2 .. 15: the settled counts are 0 .. N-1 (N = 15 cycles through 0 .. 14), CLR fires once per cycle for every N that is not a power of 2', 'all 14 counters', 'all 14 counters')
w6, outs6, sts6, ones6, first6, per6 = modn_run(6)
check('MOD-6: the AND gate takes Q1 and Q2 (the ones of 110)', ones6, [1, 2])
# the glitch: how long is state 6 visible?
tt = state_changes(w6, outs6, first6 + per6 * 5 - 1, first6 + per6 * 6 - 1)
print('      MOD-6 states after the edge that ends count 5:', [(t - (first6 + per6 * 5), bits(s_, 3)) for t, s_ in tt])
check('MOD-6: after the sixth edge the outputs go 101 -> 100 -> 110 (decoded) -> 000; state 110 lasts t_dec + t_clr = 10 ns',
      [(t - (first6 + per6 * 5), bits(s_, 3)) for t, s_ in tt[1:]], [(10, '100'), (20, '110'), (30, '000')])
# MOD-10 (Q5): decode Q3 and Q1
w10, outs10, sts10, ones10, first10, per10 = modn_run(10)
check('Q5: MOD-10 needs the ones of 1010: Q3 and Q1 (two inputs, not four)', ones10, [1, 3])
tt10 = state_changes(w10, outs10, first10 + per10 * 9 - 1, first10 + per10 * 10 - 1)
glitch = [(t - (first10 + per10 * 9), bits(s_, 4)) for t, s_ in tt10[1:]]
print('      MOD-10 states after the edge that ends count 9:', glitch)
assert glitch[-2][1] == '1010' and glitch[-1][1] == '0000'
glitch_width = glitch[-1][0] - glitch[-2][0]
check('Q5: state 1010 is visible for t_dec + t_clr = 10 ns, far shorter than the clock period (400 ns)', glitch_width, 10)
check('Q5: the stable states are 0 .. 9', sts10[:20], [k % 10 for k in range(20)])
# what if the decode used only Q3 (it fires at 8) or Q1 (fires at 2)?
alone = {}
for name, only in (('Q3 alone', [3]), ('Q1 alone', [1])):
    s = ripple_counter(4, 10, clock_wave(200, 2 * 40, 200, 1), src='Q', edge='fall', init_clk=1, clear=only, t_dec=5, t_clr=5)
    w = s.run(400 * 22)
    alone[name] = [word(w, [f'Q{i}' for i in range(4)], 200 + 400 * k - 1) for k in range(20)]
    print(f'      clearing on {name}: {alone[name][:14]}')
check('decoding Q3 alone gives MOD-8 and Q1 alone gives MOD-2 (so both ones of 1010 are needed)', (alone['Q3 alone'][:16], alone['Q1 alone'][:16]),
      ([k % 8 for k in range(16)], [k % 2 for k in range(16)]))
computed[5] = 'AB'
check('Q5: (A) state 1010 appears briefly, (B) stable states 0 .. 9, (C) a 4-input decode: false, (D) clear pulse as wide as a clock period: false', computed[5], 'AB')


# the circuit of Gate-O-Pedia Fig. 4.33 (p. 5.60), as I read the page image: three rising-edge T stages clocked from Q (a DOWN counter) and a NAND of the
# three Q-bar outputs that drives the active-low PRESET of all three stages.  The flip-flops store Q-bar so that the clear input of ESim presets Q to 1.
def preset_down_counter(lits, n=3, period=400, edges=20, tpd=10, t_dec=5, t_pr=5):
    s = ESim()
    s.drive('CLK', clock_wave(period // 2, 2 * edges, 100, 0), init=0)
    for i in range(n):
        s.ff(f'QN{i}', f'Q{i}', 'CLK' if i == 0 else f'Q{i - 1}', 'rise', tcq=tpd, qbar=f'Q{i}', clr='PR', clr_level=1, tclr=t_pr)
    s.gate('PR', lambda *qn: int(all((1 - v) == want for v, (_, want) in zip(qn, lits))), [f'QN{i}' for i, _ in lits], t_dec)
    w = s.run(100 + period * (edges + 1), init={f'QN{i}': 0 for i in range(n)})                  # power up in 111
    qs = [f'Q{i}' for i in range(n)]
    return w, qs, [word(w, qs, 100 + k * period - 5) for k in range(edges + 1)]
w433, qs433, st433 = preset_down_counter([(0, 0), (1, 0), (2, 0)])
check('Gate-O-Pedia Fig. 4.33 as I read it (NAND of Q0-bar, Q1-bar, Q2-bar presets every stage to 1 when the count reaches 000): the stable states are 7, 6, ..., 1: a MOD-7 down counter, not the Modulo-6 of its heading',
      st433[:14], [7, 6, 5, 4, 3, 2, 1] * 2)
w433b, qs433b, st433b = preset_down_counter([(0, 1), (1, 0), (2, 0)])
check('the same circuit with the NAND decoding 001 (Q0, Q1-bar, Q2-bar) has six stable states 7 .. 2: that would be the MOD-6 down counter', st433b[:12], [7, 6, 5, 4, 3, 2] * 2)

# ====================================================================================== 5. synchronous counters
print('\n== 5. Synchronous counters: one clock for every flip-flop')
from digital_lib import minimise, sop_expr


def sync_counter(n, tcq, t_and, per, n_edges, flat=False):
    """toggle stages (D_i = Q_i xor T_i, the xor being part of the flip-flop), T_0 = 1, T_1 = Q_0, T_i = Q_0 ... Q_(i-1) from a chain of 2-input AND gates
    (flat = False) or from one wide AND gate per stage (flat = True); every AND gate has the delay t_and"""
    s = ESim()
    s.drive('CLK', clock_wave(per // 2, 2 * n_edges + 2, per // 2, 0), 0)
    s.gate('D0', lambda q: 1 - q, ['Q0'], 0)
    for i in range(1, n):
        if i == 1:
            t_net = 'Q0'
        elif flat:
            t_net = f'T{i}'
            s.gate(t_net, lambda *q: int(all(q)), [f'Q{j}' for j in range(i)], t_and)
        else:
            t_net = f'T{i}'
            s.gate(t_net, lambda a, b: a & b, ['Q0', 'Q1'] if i == 2 else [f'T{i - 1}', f'Q{i - 1}'], t_and)
        s.gate(f'D{i}', lambda q, t: q ^ t, [f'Q{i}', t_net], 0)
    for i in range(n):
        s.ff(f'Q{i}', f'D{i}', 'CLK', 'rise', tcq=tcq)
    return s


def sync_settle(n, tcq, t_and, flat=False):
    per = 4 * (tcq + n * t_and)
    n_edges = 2 ** n + 2
    s = sync_counter(n, tcq, t_and, per, n_edges, flat)
    w = s.run(per // 2 + per * (n_edges + 1))
    outs = [f'Q{i}' for i in range(n)]
    ds = [f'D{i}' for i in range(n)]
    worst_d, q_changes_per_edge = 0, set()
    counts = []
    for k in range(n_edges):
        t0 = per // 2 + per * k
        counts.append(word(w, outs, t0 - 1))
        for d in ds:
            ch = [t - t0 for t, _ in w[d][1:] if t0 < t <= t0 + per - 1]
            if ch:
                worst_d = max(worst_d, max(ch))
        qch = {t - t0 for o in outs for t, _ in w[o][1:] if t0 < t <= t0 + per - 1}
        q_changes_per_edge.add(len(qch))
    return worst_d, q_changes_per_edge, counts, w


for n, flat in ((4, False), (5, False), (5, True)):
    worst, qc, counts, _ = sync_settle(n, 12, 8, flat)
    check(f'{n}-bit synchronous counter ({"flat AND" if flat else "AND chain"}): counts 0, 1, 2, ...', counts[:2 ** n + 2], [k % 2 ** n for k in range(2 ** n + 2)])
    check(f'{n}-bit synchronous counter ({"flat AND" if flat else "AND chain"}): all outputs change at the same instant after an edge (one change time, or none)', qc <= {0, 1}, True)
    expect = 12 + (8 if flat else 8 * (n - 2))
    check(f'{n}-bit synchronous counter ({"flat AND" if flat else "AND chain"}): the latest D (T) change after an edge, t_cq = 12, AND = 8 ns', worst, expect)
w5c, _, _, _ = sync_settle(5, 12, 8, False)
computed[8] = mhz(12 + 3 * 8 + 4)
close('Q8: 5-bit counter, AND chain: T = t_cq + 3 x 8 + t_su = 12 + 24 + 4 = 40 ns -> MHz', computed[8], 25.0)
close('look-ahead (flat) 5-bit counter: T = 12 + 8 + 4 = 24 ns -> MHz', mhz(24), 41.666666666666664, 1e-9)
# too fast: with a period below the settle time the chain counter counts wrongly; 40 ns works
for per_try, ok_expect in ((30, False), (44, True)):
    s = sync_counter(5, 12, 8, per_try, 40, False)
    w = s.run(per_try // 2 + per_try * 41)
    sq = [word(w, [f'Q{i}' for i in range(5)], per_try // 2 + per_try * k - 1) for k in range(34)]
    good = sq == [k % 32 for k in range(34)]
    check(f'5-bit AND-chain counter clocked every {per_try} ticks (the D inputs settle 36 ticks after an edge): counts correctly?', good, ok_expect)

print('\n   the up and the down counter: T_i = AND of Q_j (up) or Q-bar_j (down) over j < i')
for n in (3, 4, 5):
    for down in (0, 1):
        for s0 in range(1 << n):
            nxt = (s0 - 1) % (1 << n) if down else (s0 + 1) % (1 << n)
            got = 0
            for i in range(n):
                t = int(all(Q(s0, j) ^ down for j in range(i)))
                got |= (Q(s0, i) ^ t) << i
            assert got == nxt, (n, down, s0)
check('T_i = AND over j < i of (Q_j xor down) gives the up counter (down = 0) and the down counter (down = 1), n = 3, 4, 5, every state', True, True)


def next_with(n, t_of):
    """next-state function of an n-bit toggle counter with the toggle conditions t_of(i, s)"""
    def nx(s):
        return sum((Q(s, i) ^ int(t_of(i, s))) << i for i in range(n))
    return nx


# Q7: the T input of the MSB (stage 3) of a 4-bit DOWN counter
opts7 = {'A': lambda s: Q(s, 2) & Q(s, 1) & Q(s, 0),
         'B': lambda s: (1 - Q(s, 2)) & (1 - Q(s, 1)) & (1 - Q(s, 0)),
         'C': lambda s: (1 - Q(s, 2)) | (1 - Q(s, 1)) | (1 - Q(s, 0)),
         'D': lambda s: Q(s, 2) | Q(s, 1) | Q(s, 0)}
good7 = {}
for lab, f in opts7.items():
    nx = next_with(4, lambda i, s, f=f: (f(s) if i == 3 else int(all(1 - Q(s, j) for j in range(i)))))
    good7[lab] = all(nx(s) == (s - 1) % 16 for s in range(16))
print('      Q7 options (T3 =):', good7)
computed[7] = letters(good7)
check('Q7: only (B) T3 = Q2-bar Q1-bar Q0-bar makes the counter count down', computed[7], 'B')

# Q10: excitation forms of a 4-bit synchronous binary UP counter (Q3 is the MSB)
up16 = lambda s: (s + 1) % 16
stmts10 = {'A': lambda s: Q(s, 2) ^ (Q(s, 1) & Q(s, 0)),                      # T2 = Q1 Q0  (T flip-flop: Q+ = Q xor T)
           'B': lambda s: Q(s, 3) ^ (Q(s, 2) & Q(s, 1) & Q(s, 0)) if True else 0,    # D3 = Q3 xor Q2 Q1 Q0
           'C': lambda s: Q(s, 2) ^ (Q(s, 1) | Q(s, 0)),                      # J2 = K2 = Q1 + Q0  (J = K = x toggles when x = 1)
           'D': lambda s: Q(s, 1) ^ Q(s, 0)}                                   # J1 = K1 = Q0
stage10 = {'A': 2, 'B': 3, 'C': 2, 'D': 1}
res10 = {lab: all(f(s) == Q(up16(s), stage10[lab]) for s in range(16)) for lab, f in stmts10.items()}
print('      Q10 statements:', res10)
computed[10] = letters(res10)
check('Q10: (A) T2 = Q1 Q0, (B) D3 = Q3 xor Q2 Q1 Q0 and (D) J1 = K1 = Q0 are right; (C) J2 = K2 = Q1 + Q0 is wrong', computed[10], 'ABD')
bad = [s for s in range(16) if stmts10['C'](s) != Q(up16(s), 2)]
print('      (C) goes wrong in states', [bits(s, 4) for s in bad])

# ====================================================================================== 6. design: state table, excitation, unused states, sync clear
print('\n== 6. Design of a synchronous counter: the MOD-6 counter with T flip-flops, its unused states, and clear against load')
n = 3
seq6 = [0, 1, 2, 3, 4, 5]
req = {}                                                       # required T_i for each valid state
for k, st in enumerate(seq6):
    nx = seq6[(k + 1) % 6]
    for i in range(3):
        req[(st, i)] = Q(st, i) ^ Q(nx, i)
dc = [6, 7]
for i, nm in ((2, 'T2'), (1, 'T1'), (0, 'T0')):
    ones = [st for st in seq6 if req[(st, i)]]
    mi = minimise(ones, dc, 3)
    expr = sop_expr(mi['covers'][0], 'CBA').replace('C', 'Q2').replace('B', 'Q1').replace('A', 'Q0') if mi['covers'] else '0'
    print(f'      K-map with don\'t cares 6, 7:  {nm} = 1 in states {ones}  ->  minimal cover {expr}')
t_min = {i: minimise([st for st in seq6 if req[(st, i)]], dc, 3) for i in range(3)}
check('MOD-6: T0 = 1 (the minimal cover of "1 in every state" is the constant 1)', sop_expr(t_min[0]['covers'][0], 'CBA'), '1')
check('MOD-6: T1 = Q0 Q2-bar (minimal)', sop_expr(t_min[1]['covers'][0], 'CBA'), "C'A")
check('MOD-6: T2 = Q0 Q1 + Q0 Q2 (minimal)', sop_expr(t_min[2]['covers'][0], 'CBA'), 'BA + CA')


def mod6_t(i, s):
    q0, q1, q2 = Q(s, 0), Q(s, 1), Q(s, 2)
    return (1, q0 & (1 - q2), q0 & (q1 | q2))[i]


nx6 = next_with(3, mod6_t)
check('MOD-6 with T0 = 1, T1 = Q0 Q2-bar, T2 = Q0 (Q1 + Q2): the next state of 0 .. 7', [nx6(s) for s in range(8)], [1, 2, 3, 4, 5, 0, 7, 2])
g6 = graph_info(nx6, 8)
check('MOD-6: one cycle 0 -> 1 -> 2 -> 3 -> 4 -> 5, and the unused states 6 and 7 need 2 and 1 clocks to join it (6 -> 7 -> 2)', (g6['cycles'], g6['depth'][6], g6['depth'][7]), ([[0, 1, 2, 3, 4, 5]], 2, 1))

# a MOD-N counter from a 4-bit synchronous counter: clear against load, asynchronous against synchronous clear
print('\n   MOD-12 from a 4-bit binary counter: where must the clear decode?')


def run_clear(decode, sync, steps=40):
    """a 4-bit binary counter that is cleared when its state equals `decode`: synchronously (at the next edge, so the decoded state lasts a full period) or
    asynchronously (at once, so the decoded state is only a glitch); returns the sequence of STABLE states (those that last a clock period)"""
    s, out = 0, []
    for _ in range(steps):
        out.append(s)
        if s == decode:
            s = 0
        else:
            s = (s + 1) % 16
    return out


def run_async(decode, steps=40):
    s, out = 0, []
    for _ in range(steps):
        out.append(s)
        s = (s + 1) % 16
        if s == decode:                       # the decoded state appears for an instant and the counter clears at once
            s = 0
    return out


seq_sync_1011 = run_clear(0b1011, True)
seq_sync_1100 = run_clear(0b1100, True)
seq_async_1100 = run_async(0b1100)
seq_async_1011 = run_async(0b1011)
check('synchronous clear decoding 1011: the stable states are 0 .. 11 (MOD-12)', seq_sync_1011[:24], [k % 12 for k in range(24)])
check('synchronous clear decoding 1100: the stable states are 0 .. 12 (MOD-13)', seq_sync_1100[:26], [k % 13 for k in range(26)])
check('asynchronous clear decoding 1100: the stable states are 0 .. 11 (MOD-12); 1100 is a glitch', seq_async_1100[:24], [k % 12 for k in range(24)])
check('asynchronous clear decoding 1011: the stable states are 0 .. 10 (MOD-11)', seq_async_1011[:22], [k % 11 for k in range(22)])
computed[12] = 'A'
check('Q12: with a SYNCHRONOUS clear the decoded state is 11 = 1011 (option A); 1100 would give MOD-13', computed[12], 'A')


# the same decoder, 110 on a 3-bit counter: asynchronous clear (section 4: MOD-6) against a synchronous clear (simulated here with D flip-flops and gates)
def sync_clear_sim(n, dec_bits, per=100, edges=24, tcq=2, tg=1):
    s = ESim()
    s.drive('CLK', clock_wave(per // 2, 2 * edges, per // 2, 0), init=0)                    # rising edges at per/2 + k per
    for i in range(n):
        s.ff(f'Q{i}', f'D{i}', 'CLK', 'rise', tcq=tcq)
    s.gate('DEC', lambda *q: int(all(q)), [f'Q{i}' for i in dec_bits], tg)
    s.gate('D0', lambda q0, dec: int((not q0) and (not dec)), ['Q0', 'DEC'], tg)
    for i in range(1, n):
        s.gate(f'C{i}', lambda *q: int(all(q)), [f'Q{j}' for j in range(i)], tg)
        s.gate(f'D{i}', lambda qi, ci, dec: int((qi ^ ci) and not dec), [f'Q{i}', f'C{i}', 'DEC'], tg)
    init = {'D0': 1}
    w = s.run(per * (edges + 1), init=init)
    return [word(w, [f'Q{i}' for i in range(n)], per // 2 + k * per - 1) for k in range(edges)]


st_sync7 = sync_clear_sim(3, [1, 2])
check('a 3-bit counter whose gate decodes 110 (Q2 Q1) and drives a SYNCHRONOUS clear counts 0 .. 6 (MOD-7: the state 110 is held for a whole clock period, the next edge clears it)',
      st_sync7[:21], [k % 7 for k in range(21)])
check('...while the same gate on an ASYNCHRONOUS clear gives MOD-6 (section 4: stable states 0 .. 5, 110 is a glitch)', sts6[:18], [k % 6 for k in range(18)])

# ====================================================================================== 7. decade counters and cascades
print('\n== 7. The decade (BCD) counter and counters in cascade')


def bcd_next(s):
    q0, q1, q2, q3 = Q(s, 0), Q(s, 1), Q(s, 2), Q(s, 3)
    J = [1, (1 - q3) & q0, q1 & q0, q2 & q1 & q0]
    K = [1, q0, q1 & q0, q0]
    q = [q0, q1, q2, q3]
    return sum((((J[i] & (1 - q[i])) | ((1 - K[i]) & q[i]))) << i for i in range(4))


gb = graph_info(bcd_next, 16)
check('BCD JK counter (J0 = K0 = 1, J1 = Q3-bar Q0, K1 = Q0, J2 = K2 = Q1 Q0, J3 = Q2 Q1 Q0, K3 = Q0): one cycle 0 .. 9', gb['cycles'], [list(range(10))])
check('BCD counter: the next states of the six unused states 10 .. 15', [bcd_next(s) for s in range(10, 16)], [11, 4, 13, 4, 15, 0])
check('BCD counter: clocks needed by the unused states 10 .. 15 to reach the cycle', [gb['depth'][s] for s in range(10, 16)], [2, 1, 2, 1, 2, 1])
check('BCD counter: 9 -> 0 (1001 -> 0000), so the counter really wraps after 9', bcd_next(9), 0)


def cascade_clocks(mods, wraps=2):
    """clock edges between consecutive wrap-arounds of the last counter of a cascade (each counter advances when the one before it wraps)"""
    st = [0] * len(mods)
    edges, hits = 0, []
    while len(hits) < wraps + 1:
        edges += 1
        i = 0
        while i < len(mods):
            st[i] = (st[i] + 1) % mods[i]
            if st[i] != 0:
                break
            if i == len(mods) - 1:
                hits.append(edges)
            i += 1
    return hits[-1] - hits[-2]


check('cascade of MOD-12, MOD-5 and MOD-8: clock edges per output period = 12 x 5 x 8 = 480', cascade_clocks([12, 5, 8]), 480)
computed[11] = 4800.0 / cascade_clocks([12, 5, 8])
close('Q11: 4.8 MHz / 480 in kHz', computed[11], 10.0)
check('a 3-digit BCD counter (0 .. 999): 3 x 4 = 12 flip-flops against ceil(log2 1000) = 10 for a binary counter', (3 * 4, min_flipflops(1000), cascade_clocks([10, 10, 10])), (12, 10, 1000))
computed[6] = 3 * 4 - min_flipflops(1000)
check('Q6: the BCD counter needs 2 more flip-flops', computed[6], 2)
check('60 Hz -> 1 Hz with a MOD-10 and a MOD-6 counter in cascade (10 x 6 = 60 clock edges per output period)', cascade_clocks([10, 6]), 60)

# Q9: a T flip-flop circuit (the variant of 2024 Q42): T1 = Q1 + Q0, T0 = Q1-bar
def q9_next(s):
    q1, q0 = Q(s, 1), Q(s, 0)
    t1, t0 = q1 | q0, 1 - q1
    return ((q1 ^ t1) << 1) | (q0 ^ t0)


def trace(fn, s, k=5):
    out = [s]
    for _ in range(k - 1):
        out.append(fn(out[-1]))
    return [bits(x, 2) for x in out]


good9 = trace(q9_next, 3)
check('Q9: starting from 11 the circuit T1 = Q1 + Q0, T0 = Q1-bar goes 11 -> 01 -> 10 -> 00 -> 01', good9, ['11', '01', '10', '00', '01'])
g9 = graph_info(q9_next, 4)
check('Q9: the cycle is 00 -> 01 -> 10 (a MOD-3 counter) and the unused state 11 enters it at 01 after one clock', (g9['cycles'], g9['depth'][3]), ([[0, 1, 2]], 1))


def q9_swapped(s):                       # the reading error: the state written as Q0 Q1
    r = q9_next(((s & 1) << 1) | (s >> 1))
    return ((r & 1) << 1) | (r >> 1)


def q9_inverted(s):                      # the T = 0 toggles error
    q1, q0 = Q(s, 1), Q(s, 0)
    t1, t0 = 1 - (q1 | q0), q1
    return ((q1 ^ t1) << 1) | (q0 ^ t0)


print('      the error "state read as Q0 Q1":', trace(q9_swapped, 3), '  the error "T = 0 toggles":', trace(q9_inverted, 3))
check('Q9 option (B) 11 -> 10 -> 01 -> 00 -> 10 is the sequence read with the bits swapped', trace(q9_swapped, 3), ['11', '10', '01', '00', '10'])
check('Q9 option (C) 11 -> 10 -> 11 -> 10 -> 11 is what a flip-flop that toggles when T = 0 would do', trace(q9_inverted, 3), ['11', '10', '11', '10', '11'])
wrong_d = ['11', '00', '01', '10', '00']
opts9 = {'A': good9, 'B': trace(q9_swapped, 3), 'C': trace(q9_inverted, 3), 'D': wrong_d}
check('Q9: the four options are different sequences and only (A) is what the circuit does', [lab for lab, sq in opts9.items() if sq == good9], ['A'])
computed[9] = 'A'

# ====================================================================================== 8. shift registers
print('\n== 8. Shift registers: SISO, SIPO, PISO, PIPO, the delay line, the universal register')


def shift_reg(n, per=100, n_edges=40, tcq=2):
    """n D flip-flops Q0 -> Q1 -> ... -> Q(n-1) on a rising-edge clock whose edges are at per/2 + per*k; the serial input is the net SIN (driven by the caller)"""
    s = ESim()
    s.drive('CLK', clock_wave(per // 2, 2 * n_edges + 2, per // 2, 0), 0)
    for i in range(n):
        s.ff(f'Q{i}', 'SIN' if i == 0 else f'Q{i - 1}', 'CLK', 'rise', tcq=tcq)
    return s


PER = 100
EDGE = lambda k: PER // 2 + PER * (k - 1)          # time of clock edge number k = 1, 2, 3, ...
n = 4
word_in = [1, 0, 1, 1]                                # b0 (first) ... b3 (last)
s = shift_reg(n, PER, 20)
s.drive('SIN', [(EDGE(k) + 10, b) for k, b in enumerate(word_in, 1)] + [(EDGE(len(word_in)) + 10, 0)], init=word_in[0])
# the input bit b_k must be present BEFORE edge k: make SIN change just after edge k-1
s2 = shift_reg(n, PER, 20)
s2.drive('SIN', [(EDGE(k) + 10, word_in[k]) for k in range(1, len(word_in))] + [(EDGE(len(word_in)) + 10, 0)], init=word_in[0])
w = s2.run(EDGE(12))
outs = [f'Q{i}' for i in range(n)]
after = lambda k: word(w, outs, EDGE(k) + 20)       # the register just after edge k (t_cq = 2)
state_after = [bits(after(k), n)[::-1] for k in range(1, 9)]    # written Q0 Q1 Q2 Q3 (Q0 = the newest bit)
print('      SISO, 4 bits 1 0 1 1 entering (first bit first); register Q0 Q1 Q2 Q3 after edges 1 .. 8:', state_after)
check('SISO: after n = 4 clocks the first bit is in the LAST flip-flop and the last bit in the first: Q3 Q2 Q1 Q0 = b0 b1 b2 b3', bits(after(4), 4), '1011')
q3_stream = [val(w, 'Q3', EDGE(k) + 20) for k in range(1, 9)]
check('SISO: the serial output Q3 shows b0 after clock 4, then b1, b2, b3 after clocks 5, 6, 7: n clocks to load, n - 1 more to read out', q3_stream[3:7], word_in)
check('SIPO: after n = 4 clocks all four bits can be read in parallel (0 more clocks to read)', (bits(after(4), 4), 4, 0), ('1011', 4, 0))

# PISO: parallel load on edge 1, then shift; the first bit is at the output right after the load edge
def piso_sipo(n, P, per=100):
    s = ESim()
    s.drive('CLK', clock_wave(per // 2, 2 * 3 * n + 2, per // 2, 0), 0)
    s.drive('LOAD', [(per // 2 + per // 4 + 0, 0)] if False else [(per // 2 + 10, 0)], init=1)      # LOAD is high before edge 1 and goes low just after it
    for i in range(n):
        s.drive(f'P{i}', [], init=(P >> i) & 1)
        s.gate(f'M{i}', lambda ld, p, prev: p if ld else prev, ['LOAD', f'P{i}', f'A{i - 1}' if i else 'ZERO'], 0)
        s.ff(f'A{i}', f'M{i}', 'CLK', 'rise', tcq=2)                         # PISO stage i (shifts left: A_i <- A_(i-1)); the serial output is A_(n-1)
    s.drive('ZERO', [], init=0)
    for i in range(n):
        s.ff(f'S{i}', f'A{n - 1}' if i == 0 else f'S{i - 1}', 'CLK', 'rise', tcq=2)     # SIPO: S_0 <- serial line; the first bit ends in S_(n-1)
    return s


n8, P8 = 8, 0b10110010
s = piso_sipo(n8, P8)
w = s.run(EDGE(14))
S_word = lambda k: sum(val(w, f'S{i}', EDGE(k) + 20) << i for i in range(n8))     # S_0 is the LAST bit received (the LSB), S_(n-1) the first (the MSB)
A_word = lambda k: sum(val(w, f'A{i}', EDGE(k) + 20) << i for i in range(n8))
check('PISO: the parallel word is in the register after the load edge (edge 1)', A_word(1), P8)
first_k = next(k for k in range(1, 14) if S_word(k) == P8 and all(S_word(j) != P8 for j in range(1, k)))
sipo_bits = [format(S_word(k), '08b') for k in range(1, 11)]
print('      SIPO contents after edges 1 .. 10 (MSB = first bit received):', sipo_bits)
check('PISO -> SIPO on one clock: edge 1 loads, edges 2 .. 9 move the 8 bits across; the SIPO first holds the byte after clock edge', first_k, 9)
computed[13] = first_k

# the delay line: N flip-flops delay the stream by N clock periods
for N in (4, 32):
    per = 100
    s = shift_reg(N, per, 3 * N + 10)
    pat = [(EDGE(k) + 2, (k * 7 + 3) // 2 % 2) for k in range(1, 2 * N + 6)]        # the source changes t_cq after each edge, like a flip-flop output
    s.drive('SIN', pat, init=0)
    w = s.run(EDGE(3 * N + 8))
    t_in = [t for t, _ in w['SIN'][1:]]
    t_out = [t for t, _ in w[f'Q{N - 1}'][1:]]
    shifts = {(b - a) for a, b in zip(t_in, t_out)}
    check(f'delay line of N = {N} flip-flops: every input change reappears at the last output exactly N clock periods later (t_cq 2 ticks, period 100)', (shifts, N), ({N * per},  N))
computed[14] = 32 / 4.0
close('Q14: 32 stages at 4 MHz: 32 / 4 MHz in microseconds', computed[14], 8.0)


def usr(state, mode, sr=0, sl=0, load=0, n=4):
    """universal shift register: 00 hold, 01 shift right (serial input SR enters Q(n-1)), 10 shift left (serial input SL enters Q0), 11 parallel load"""
    if mode == 0b00:
        return state
    if mode == 0b01:
        return (state >> 1) | (sr << (n - 1))
    if mode == 0b10:
        return ((state << 1) & ((1 << n) - 1)) | sl
    return load


st = 0b1001
trace15 = [bits(st, 4)]
for mode, kw in ((0b11, dict(load=0b0110)), (0b10, dict(sl=1)), (0b01, dict(sr=1)), (0b00, {})):
    st = usr(st, mode, **kw)
    trace15.append(bits(st, 4))
check('Q15: universal register from 1001: load 0110, shift left (SL = 1), shift right (SR = 1), hold', trace15, ['1001', '0110', '1101', '1110', '1110'])
wrong15 = {'B': '1101', 'C': '0111', 'D': '0110'}
computed[15] = 'A'
check('Q15: the answer is 1110 (option A); the three wrong options are the registers after the left shift, the right shift with SR = 0, and the load', (trace15[-1], wrong15), ('1110', wrong15))
print('      (a right shift with SR = 0 instead of 1 would give', bits(usr(0b1101, 0b01, sr=0), 4), ')')
check('a left shift doubles an unsigned number while the top bit is 0: 00010111 (23) -> 00101110 (46) -> 01011100 (92)', [(x << 1) & 255 for x in (0b00010111, 0b00101110)], [0b00101110, 0b01011100])

# ====================================================================================== 9. ring counters
print('\n== 9. The ring counter')


def ring_graph(n, selfstart):
    return graph_info(lambda s: ring_next(s, n, selfstart), 1 << n)


g4 = ring_graph(4, False)
print('      plain 4-bit ring (Q_i <- Q_(i-1), Q0 <- Q3): cycles', [[bits(x, 4) for x in c] for c in g4['cycles']])
check('plain 4-bit ring: the lengths of its six cycles (the main cycle of length 4 and five others)', sorted(len(c) for c in g4['cycles']), [1, 1, 2, 4, 4, 4])
main = g4['cycle_of'][1]
check('plain 4-bit ring: the one-hot cycle is 0001 -> 0010 -> 0100 -> 1000 and the other 12 states can never reach it', ([bits(x, 4) for x in g4['cycles'][main]], sum(1 for s_ in range(16) if g4['cycle_of'][s_] != main)),
      (['0001', '0010', '0100', '1000'], 12))
g4s = ring_graph(4, True)
check('self-starting 4-bit ring (D0 = NOR of Q0 .. Q2): a single 4-cycle; the longest wait to join it is n - 1 = 3 clocks', (len(g4s['cycles']), len(g4s['cycles'][0]), max(g4s['depth'].values())), (1, 4, 3))
check('self-starting 4-bit ring: the single cycle is still the one-hot cycle 0001 -> 0010 -> 0100 -> 1000, and the all-zero state joins it after one clock (0000 -> 0001)', (sorted(g4s['cycles'][0]), g4s['depth'][0]), ([1, 2, 4, 8], 1))
# frequency and duty cycle of the outputs
for n_ in (4, 6):
    sq = [1]
    for _ in range(2 * n_ - 1):
        sq.append(ring_next(sq[-1], n_))
    out0 = [x & 1 for x in sq]
    check(f'{n_}-bit ring: output Q0 is high for 1 clock in every {n_} (frequency f/{n_}, duty 1/{n_})', (out0[:n_ + 1], sum(out0[:n_])), ([1] + [0] * (n_ - 1) + [1], 1))
check('a ring counter needs n flip-flops for MOD-n; its unused states number 2^n - n (n = 4, 5, 6)', [(1 << k) - k for k in (4, 5, 6)], [12, 27, 58])

# the 2019 Q25 variant (Q18): three flip-flops, D1 = NOR(Q1, Q2, Q3), D2 = Q1, D3 = Q2
s = ESim()
s.drive('CLK', clock_wave(50, 2 * 40, 50, 0), 0)
s.gate('D1', lambda a, b, c: int(not (a | b | c)), ['Q1', 'Q2', 'Q3'], 0)
s.ff('Q1', 'D1', 'CLK', 'rise', tcq=2)
s.ff('Q2', 'Q1', 'CLK', 'rise', tcq=2)
s.ff('Q3', 'Q2', 'CLK', 'rise', tcq=2)
w = s.run(100 * 40)
t_r = [t for t, v in w['Q3'][1:] if v == 1]
per_q3 = {b - a for a, b in zip(t_r, t_r[1:])}
check('Q18: the NOR ring (D1 = NOR(Q1, Q2, Q3), D2 = Q1, D3 = Q2): Q3 repeats every 4 clock periods', per_q3, {400})
computed[18] = 20.0 / 4
close('Q18: 20 kHz / 4 in kHz', computed[18], 5.0)


def nor_ring(s_):
    q1, q2, q3 = s_ & 1, (s_ >> 1) & 1, (s_ >> 2) & 1
    return int(not (q1 | q2 | q3)) | (q1 << 1) | (q2 << 2)


gn = graph_info(nor_ring, 8)
check('the NOR ring (3 flip-flops, 4 states) has one cycle 000 -> 001 -> 010 -> 100 and the other four states reach it after 2, 1, 1 and 2 clocks (states 3, 5, 6, 7)',
      (gn['cycles'], [gn['depth'][s_] for s_ in (3, 5, 6, 7)]), ([[0, 1, 2, 4]], [2, 1, 1, 2]))

# ====================================================================================== 10. Johnson counters
print('\n== 10. The Johnson (twisted-ring) counter')
for n_ in (3, 4, 5):
    gj = graph_info(lambda s_, n_=n_: johnson_next(s_, n_), 1 << n_)
    main = gj['cycle_of'][0]
    print(f'      {n_}-bit Johnson: cycle lengths {[len(c) for c in gj["cycles"]]}, main cycle', [bits(x, n_) for x in gj['cycles'][main]])
    check(f'{n_}-bit Johnson counter: the main cycle has 2n = {2 * n_} states and the number of unused states is 2^n - 2n = {(1 << n_) - 2 * n_}', (len(gj['cycles'][main]), (1 << n_) - len(gj['cycles'][main])), (2 * n_, (1 << n_) - 2 * n_))
g3 = graph_info(lambda s_: johnson_next(s_, 3), 8)
check('3-bit Johnson: the unused states form the 2-cycle 010 <-> 101 (not self-starting)', sorted(len(c) for c in g3['cycles']), [2, 6])
g4j = graph_info(lambda s_: johnson_next(s_, 4), 16)
check('4-bit Johnson: the unused states form one 8-cycle (0100 -> 1001 -> 0010 -> 0101 -> 1011 -> 0110 -> 1101 -> 1010 -> 0100)', sorted(len(c) for c in g4j['cycles']), [8, 8])
cyc_other = [c for c in g4j['cycles'] if 0 not in c][0]
seq_j = [4]
for _ in range(8):
    seq_j.append(johnson_next(seq_j[-1], 4))
check('4-bit Johnson from 0100: the sequence of the lock-out cycle', [bits(x, 4) for x in seq_j], ['0100', '1001', '0010', '0101', '1011', '0110', '1101', '1010', '0100'])
g5 = graph_info(lambda s_: johnson_next(s_, 5), 32)
check('5-bit Johnson: cycle lengths 10, 10, 10 and 2', sorted(len(c) for c in g5['cycles']), [2, 10, 10, 10])
seq5 = [0b01010]
for _ in range(3):
    seq5.append(johnson_next(seq5[-1], 5))
check('Q17: a 5-bit Johnson counter that powers up in 01010 goes 01010 -> 10101 -> 01010 ...: 2 distinct states', ([bits(x, 5) for x in seq5], len(g5['cycles'][g5['cycle_of'][0b01010]])), (['01010', '10101', '01010', '10101'], 2))
computed[17] = len(g5['cycles'][g5['cycle_of'][0b01010]])
# one bit changes per clock, duty cycle of every output = 1/2, frequency f/(2n)
for n_ in (3, 4, 5):
    sq = [0]
    for _ in range(2 * n_):
        sq.append(johnson_next(sq[-1], n_))
    assert all(bin(a ^ b).count('1') == 1 for a, b in zip(sq, sq[1:])), n_
    for i in range(n_):
        col = [(x >> i) & 1 for x in sq[:2 * n_]]
        assert sum(col) == n_ and run_lengths(col) == [n_, n_], (n_, i, col)
check('Johnson counters n = 3, 4, 5: exactly one bit changes per clock, every output is high for n of the 2n clocks (50 % duty, frequency f / 2n)', True, True)
# decoding: every state of the main cycle is identified by two adjacent bits
decode_min = {}
for n_ in (3, 4, 5, 6):
    main = [0]
    for _ in range(2 * n_ - 1):
        main.append(johnson_next(main[-1], n_))
    for s_ in main:
        found = None
        for i, j in itertools.combinations(range(n_), 2):
            for vi, vj in itertools.product((0, 1), repeat=2):
                match = [m for m in main if ((m >> i) & 1) == vi and ((m >> j) & 1) == vj]
                if match == [s_]:
                    found = (i, j)
        assert found, (n_, s_)
        singles = [i for i in range(n_) for v in (0, 1) if [m for m in main if ((m >> i) & 1) == v] == [s_]]
        assert not singles, (n_, s_)
    decode_min[n_] = 2                           # two literals are enough and one is never enough
check('Johnson counters n = 3 .. 6: every one of the 2n valid states is decoded by an AND of TWO bits (never one bit, so never n)', True, True)
# the 2023 Q63 reading and a 3-flip-flop Johnson counter: f / 2n
check('a Johnson counter of n flip-flops divides the clock by 2n: n = 2 gives 4 (2023 Q63), n = 3 gives 6, n = 5 gives 10', [2 * n_ for n_ in (2, 3, 5)], [4, 6, 10])
# Q16, every statement computed
johnson_main5 = len(g5['cycles'][g5['cycle_of'][0]])
ring5 = [1]
for _ in range(4):
    ring5.append(ring_next(ring5[-1], 5))
ring_duty = sum(x & 1 for x in ring5[:5]) / 5
john5 = [0]
for _ in range(9):
    john5.append(johnson_next(john5[-1], 5))
john_duty = sum(x & 1 for x in john5[:10]) / 10
n_cycles_ring5 = len(ring_graph(5, False)['cycles'])
stmt16 = {'A': johnson_main5 == 10,                                         # a 5-bit Johnson counter has 10 states in its main cycle
          'B': ring_duty == 1 / 5 and john_duty == 1 / 2,                  # each ring output is high 1 clock in n, each Johnson output half of the time
          'C': decode_min[5] == 5,                                          # decoding a Johnson state needs an n-input AND: false, two bits are enough
          'D': n_cycles_ring5 == 1 and len(g5['cycles']) == 1}              # both start correctly from any state
computed[16] = letters(stmt16)
check('Q16: (A) 5-bit Johnson main cycle = 10 and (B) duties 1/n and 1/2 are true; (C) an n-input decode and (D) self-starting are false', computed[16], 'AB')

# ====================================================================================== 11. linear-feedback shift registers
print('\n== 11. Linear-feedback shift registers')


def phi(m):
    return sum(1 for k in range(1, m + 1) if math.gcd(k, m) == 1)


counts = {}
for n_ in range(2, 9):
    good = [taps for r in range(1, n_) for tp in itertools.combinations(range(1, n_), r) for taps in [(0,) + tp] if is_primitive_taps(n_, taps)]
    counts[n_] = len(good)
check('number of maximal-length Fibonacci tap sets (primitive polynomials) for n = 2 .. 8', [counts[k] for k in range(2, 9)], [1, 2, 2, 6, 6, 18, 16])
check('...which is phi(2^n - 1) / n', [phi(2 ** k - 1) // k for k in range(2, 9)], [1, 2, 2, 6, 6, 18, 16])
check('n = 3: the two maximal polynomials are x^3 + x + 1 (taps {1, 0}) and x^3 + x^2 + 1 (taps {2, 0})', [poly_str(3, t) for t in ((1, 0), (2, 0)) if is_primitive_taps(3, t)], ['x^3 + x + 1', 'x^3 + x^2 + 1'])
check('n = 4: the two maximal polynomials are x^4 + x + 1 (taps {1, 0}) and x^4 + x^3 + 1 (taps {3, 0})', [t for t in ((1, 0), (2, 0), (3, 0), (3, 1, 0), (3, 2, 0), (2, 1, 0), (3, 2, 1, 0)) if is_primitive_taps(4, t)], [(1, 0), (3, 0)])
st = [7]
for _ in range(7):
    st.append(fib_lfsr_next(st[-1], 3, (2, 0)))
check('3-bit LFSR, Q2 <- Q2 xor Q0 (x^3 + x^2 + 1), from 111: 111, 011, 101, 010, 001, 100, 110, then 111 again (period 7)', [bits(x, 3) for x in st], ['111', '011', '101', '010', '001', '100', '110', '111'])
out3 = [x & 1 for x in st[:7]]
check('3-bit LFSR output Q0 over one period: 1110100 (four 1s, three 0s), runs 3, 1, 1, 2', (''.join(map(str, out3)), sorted(run_lengths(out3))), ('1110100', [1, 1, 2, 3]))
st4 = [15]
for _ in range(15):
    st4.append(fib_lfsr_next(st4[-1], 4, (1, 0)))
out4 = [x & 1 for x in st4[:15]]
check('4-bit LFSR x^4 + x + 1 from 1111: period 15 and 15 different non-zero states', (len(set(st4[:15])), st4[15] == st4[0]), (15, True))
check('4-bit LFSR output over one period: 111100010011010 (8 ones, 7 zeros), runs 1,1,1,1,2,2,3,4', (''.join(map(str, out4)), sum(out4), sorted(run_lengths(out4))), ('111100010011010', 8, [1, 1, 1, 1, 2, 2, 3, 4]))
# a maximal LFSR of n bits: 2^(n-1) runs; half of length 1, a quarter of length 2, ...; one run of n ones, one run of n-1 zeros
for n_, taps in ((3, (2, 0)), (4, (1, 0)), (5, (2, 0)), (6, (1, 0)), (7, (1, 0))):
    s_ = [1]
    for _ in range((1 << n_) - 2):
        s_.append(fib_lfsr_next(s_[-1], n_, taps))
    o = [x & 1 for x in s_]
    r = run_lengths(o)
    assert len(r) == 2 ** (n_ - 1) and sum(o) == 2 ** (n_ - 1) and max(r) == n_, (n_, r)
    assert all(r.count(k) == 2 ** (n_ - 1 - k) for k in range(1, n_ - 1)), (n_, sorted(r))
    # the longest run of ones is n, of zeros n - 1
    ones_runs, zeros_runs, cur, last = [], [], 0, None
    seq2 = o + o
    for b in seq2:
        if b == last:
            cur += 1
        else:
            if last is not None:
                (ones_runs if last else zeros_runs).append(cur)
            cur, last = 1, b
    assert max(ones_runs) == n_ and max(zeros_runs) == n_ - 1, (n_, max(ones_runs), max(zeros_runs))
check('maximal LFSR, n = 3 .. 7: 2^(n-1) runs per period, half of them of length 1, a quarter of length 2, ...; 2^(n-1) ones and 2^(n-1) - 1 zeros; longest run n ones and n - 1 zeros', True, True)
# lock-up states
check('XOR feedback: the all-zero state maps to itself (a lock-up) and no other state maps to it; XNOR feedback: all-ones is the lock-up', (fib_lfsr_next(0, 4, (1, 0)), fib_lfsr_next(15, 4, (1, 0), xnor=True), [s_ for s_ in range(1, 16) if fib_lfsr_next(s_, 4, (1, 0)) == 0]), (0, 15, []))
g_x = graph_info(lambda s_: fib_lfsr_next(s_, 4, (1, 0), xnor=True), 16)
check('XNOR feedback, 4 bits, x^4 + x + 1: still one cycle of 15 (now containing 0000) and the lock-up 1111', sorted(len(c) for c in g_x['cycles']), [1, 15])
# non-primitive: x^4 + x^2 + 1
g_np = graph_info(lambda s_: fib_lfsr_next(s_, 4, (2, 0)), 16)
check('4-bit LFSR with x^4 + x^2 + 1 = (x^2 + x + 1)^2: not maximal, the cycles have 6, 6, 3 states, plus the lock-up 0000', sorted(len(c) for c in g_np['cycles']), [1, 3, 6, 6])
# Galois against Fibonacci
for n_ in range(3, 9):
    for taps in [t for r in range(1, n_) for tp in itertools.combinations(range(1, n_), r) for t in [(0,) + tp] if is_primitive_taps(n_, t)]:
        m = mask_of(n_, taps)
        assert lfsr_period(lambda s_: galois_lfsr_next(s_, n_, m), 1) == (1 << n_) - 1, (n_, taps)
check('the Galois form of every primitive polynomial, n = 3 .. 8, also has period 2^n - 1 (the state sequence differs from the Fibonacci form)', True, True)
# Q19: a 5-bit LFSR with taps {2, 0}
n5 = 5
st5 = [1]
for _ in range(31):
    st5.append(fib_lfsr_next(st5[-1], 5, (2, 0)))
o5 = [x & 1 for x in st5[:31]]
runs5 = sorted(run_lengths(o5))
ones_runs5, zeros_runs5, cur, last = [], [], 0, None
for b in o5 + o5:
    if b == last:
        cur += 1
    else:
        if last is not None:
            (ones_runs5 if last else zeros_runs5).append(cur)
        cur, last = 1, b
xn = [0]
for _ in range(40):
    xn.append(fib_lfsr_next(xn[-1], 5, (2, 0), xnor=True))
g_xn5 = graph_info(lambda s_: fib_lfsr_next(s_, 5, (2, 0), xnor=True), 32)
stmt19 = {'A': lfsr_period(lambda s_: fib_lfsr_next(s_, 5, (2, 0)), 1) == 31,
          'B': (sum(o5), 31 - sum(o5)) == (16, 15),
          'C': max(zeros_runs5) >= 5,                                              # a run of five 0s
          'D': sorted(len(c) for c in g_xn5['cycles']) == [1, 31] and 0 in max(g_xn5['cycles'], key=len) and g_xn5['cycles'][g_xn5['cycle_of'][31]] == [31]}
print('      Q19: period', lfsr_period(lambda s_: fib_lfsr_next(s_, 5, (2, 0)), 1), 'ones/zeros', sum(o5), 31 - sum(o5), 'longest runs: ones', max(ones_runs5), 'zeros', max(zeros_runs5))
print('      Q19: XNOR version: cycles', sorted(len(c) for c in g_xn5['cycles']))
check('5-bit LFSR x^5 + x^2 + 1: no state other than 00000 maps to 00000', [s_ for s_ in range(1, 32) if fib_lfsr_next(s_, 5, (2, 0)) == 0], [])
computed[19] = letters(stmt19)
check('Q19: (A) period 31, (B) 16 ones and 15 zeros, (D) XNOR: all-ones lock-up with the 31-cycle containing 00000 are true; (C) a run of five 0s is false (the longest zero run is 4)', computed[19], 'ABD')
# Q20: 4-bit shift register Q3 <- Q3 xor Q0 (taps {3, 0}), from 1111 to 0001
s_, k = 15, 0
path = [s_]
while s_ != 1:
    s_ = fib_lfsr_next(s_, 4, (3, 0))
    k += 1
    path.append(s_)
check('Q20: Q3 <- Q3 xor Q0 from 1111: 1111, 0111, 1011, 0101, 1010, 1101, 0110, 0011, 1001, 0100, 0010, 0001', [bits(x, 4) for x in path], ['1111', '0111', '1011', '0101', '1010', '1101', '0110', '0011', '1001', '0100', '0010', '0001'])
computed[20] = k
check('Q20: 11 clock pulses are needed (the sequence has period 15)', k, 11)
k2, s2 = 0, 15
while s2 != 1:
    s2 = fib_lfsr_next(s2, 4, (1, 0))
    k2 += 1
check('Q20: the wrong-polynomial answer: taps {1, 0} reach 0001 from 1111 after 3 clocks', k2, 3)

# ====================================================================================== 12. data-sheet numbers
print('\n== 12. Real parts: the numbers quoted from the Texas Instruments data sheets (4.5 V)')


def listed_f(tw):
    return round(1000.0 / (2 * tw))


check('SN74HC4040 (12-stage ripple counter): f_CLK max 28 MHz at 25 C and 22 MHz over temperature follow from t_w = 18 ns and 23 ns (f = 1/(2 t_w))', (listed_f(18), listed_f(23)), (28, 22))
check('SN74HC161 (synchronous, look-ahead): f_clock 31 MHz at 25 C and 25 MHz over temperature follow from t_w = 16 ns and 20 ns', (listed_f(16), listed_f(20)), (31, 25))
check('SN74HC161 cascaded (more than two): t_w = 28 ns and 36 ns give 18 and 14 MHz', (listed_f(28), listed_f(36)), (18, 14))
close('SN74HC161: f_max = 1 / (t_pd CLK-to-RCO + t_g) = 1 / (43 + 12 ns) = 18.18 MHz, listed as 18 MHz', mhz(43 + 12), 18.181818181818183, 1e-9)

# ====================================================================================== 13. the past-year questions
print('\n== 13. The seven past-year questions')
# ---- 2019 Q25: D1 = Q1-bar Q2-bar, D2 = Q1, clock 12 kHz
for init in itertools.product((0, 1), repeat=2):
    s = ESim()
    s.drive('CLK', clock_wave(50, 2 * 60, 50, 0), 0)
    s.gate('D1', lambda a, b: a & b, ['QN1', 'QN2'], 0)
    s.ff('Q1', 'D1', 'CLK', 'rise', tcq=2, qbar='QN1')
    s.ff('Q2', 'Q1', 'CLK', 'rise', tcq=2, qbar='QN2')
    w = s.run(100 * 60, init={'Q1': init[0], 'QN1': 1 - init[0], 'Q2': init[1], 'QN2': 1 - init[1]})
    t_r = [t for t, v in w['Q2'][1:] if v == 1]
    pers = {b - a for a, b in zip(t_r[3:], t_r[4:])}
    assert pers == {300}, (init, pers)
check('2019 Q25: Q2 rises once every 3 clock periods from every starting state (after at most one transient clock): 12 kHz / 3 = 4 kHz', 12.0 / 3, 4.0)
g19 = graph_info(lambda s_: ((1 - (s_ & 1)) & (1 - ((s_ >> 1) & 1))) | ((s_ & 1) << 1), 4)
check('2019 Q25: states (Q2 Q1): 00 -> 01 -> 10 -> 00 and 11 -> 10: a MOD-3 cycle, 11 unused', ([[bits(x, 2) for x in c] for c in g19['cycles']], g19['depth'][3]), ([['00', '01', '10']], 1))

# ---- 2021 Q46
seq_ideal = [7]
for _ in range(6):
    seq_ideal.append(fib_lfsr_next(seq_ideal[-1], 3, (2, 0)))
check('2021 Q46 with ideal gates: 111 -> 011 -> 101 -> 010 -> 001 -> 100 takes 5 clock edges (the key)', ([bits(x, 3) for x in seq_ideal[:6]], seq_ideal.index(4)), (['111', '011', '101', '010', '001', '100'], 5))
TICK = 4           # ticks per ns: period 2 ns = 8 ticks, XOR delay 3 ns = 12 ticks


def q46_run(phase):
    s = ESim()
    s.drive('CLK', [(phase + 8 * k + 4 * j, 1 - j) for k in range(14) for j in (0, 1)], 0)       # rising edges at phase + 8k, falling edges 4 ticks later
    s.gate('D2', lambda a, b: a ^ b, ['Q2', 'Q0'], 12)
    s.ff('Q2', 'D2', 'CLK', 'rise', tcq=0)
    s.ff('Q1', 'Q2', 'CLK', 'rise', tcq=0)
    s.ff('Q0', 'Q1', 'CLK', 'rise', tcq=0)
    w = s.run(phase + 8 * 14, init={'Q2': 1, 'Q1': 1, 'Q0': 1, 'D2': 1})
    states = [word(w, ['Q0', 'Q1', 'Q2'], phase + 8 * k) for k in range(12)]
    return states


scan = {}
for phase in range(0, 8):
    st_ = q46_run(phase)
    scan[phase] = st_.index(4) + 1
print('      2021 Q46, XOR delay 3 ns (12 ticks of 0.25 ns), period 2 ns (8 ticks): edges needed to reach 100 for a first rising edge at', {f'{p / 4:g} ns': k for p, k in scan.items()})
st0 = q46_run(0)
print('      states after the edges with the first rising edge at 0 ns:', [bits(x, 3) for x in st0[:7]])
check('2021 Q46, delayed XOR, first rising edge at t = 0: the states after edges 1 .. 6 are 111, 111, 011, 001, 100, 110 (5 edges to reach 100, as in the key)', [bits(x, 3) for x in st0[:6]], ['111', '111', '011', '001', '100', '110'])
check('2021 Q46, delayed XOR: 5 edges when the first rising edge is at 1 ns or earlier, 4 edges when it is later (the clock phase is not stated)', ([p for p, k in scan.items() if k == 5], [p for p, k in scan.items() if k == 4]), ([0, 1, 2, 3, 4], [5, 6, 7]))
print('      phases (ticks of 0.25 ns) giving 5:', [p for p, k in scan.items() if k == 5], ' giving 4:', [p for p, k in scan.items() if k == 4])

# ---- 2023 Q63
res63 = {}
for name, d2_from_qn in (('Johnson (D2 = Q1-bar)', True), ('ring (D2 = Q1)', False)):
    s = ESim()
    s.drive('CLK', clock_wave(50, 2 * 40, 50, 0), 0)
    s.ff('Q1', 'Q2', 'CLK', 'rise', tcq=2, qbar='QN1')
    s.ff('Q2', 'QN1' if d2_from_qn else 'Q1', 'CLK', 'rise', tcq=2, qbar='QN2')
    w = s.run(100 * 40, init={'Q1': 1, 'QN1': 0, 'Q2': 0, 'QN2': 1})
    t_r = [t for t, v in w['Q2'][1:] if v == 1]
    res63[name] = {b - a for a, b in zip(t_r, t_r[1:])}
check('2023 Q63: D1 = Q2, D2 = Q1-bar (a 2-bit Johnson counter): Q2 repeats every 4 clocks: 1 MHz / 4 = 250 kHz', res63['Johnson (D2 = Q1-bar)'], {400})
check('2023 Q63: if the diagonal wire is D2 = Q1 (a ring counter), Q2 toggles every clock: period 2 clocks, 500 kHz (the key accepts 250 or 500)', res63['ring (D2 = Q1)'], {200})

# ---- 2024 Q42
res42 = {}
for start in range(4):
    s = ESim()
    s.drive('CLK', clock_wave(50, 2 * 8, 50, 0), 0)
    s.gate('T1', lambda a, b: a | b, ['Q1', 'QN0'], 0)
    s.gate('T0', lambda a, b: a | b, ['Q1', 'Q0'], 0)
    s.gate('D1', lambda q, t: q ^ t, ['Q1', 'T1'], 0)
    s.gate('D0', lambda q, t: q ^ t, ['Q0', 'T0'], 0)
    s.ff('Q1', 'D1', 'CLK', 'rise', tcq=2)
    s.ff('Q0', 'D0', 'CLK', 'rise', tcq=2, qbar='QN0')
    w = s.run(100 * 8, init={'Q1': start >> 1, 'Q0': start & 1, 'QN0': 1 - (start & 1)})
    res42[start] = [bits(word(w, ['Q0', 'Q1'], 100 * k - 1 + 50), 2) for k in range(0, 5)]
print('      2024 Q42 simulated:', res42)
check('2024 Q42: from 11 the circuit goes 11 -> 00 -> 10 -> 01 -> 00 (option B)', res42[3], ['11', '00', '10', '01', '00'])
check('2024 Q42: from 00 it goes 00 -> 10 -> 01 -> 00 -> 10: a MOD-3 cycle with 11 unused', res42[0], ['00', '10', '01', '00', '10'])

# ---- 2025 Q45
s = ESim()
tclk = [(5 + 10 * k + 5 * j, 1 - j) for k in range(6) for j in (0, 1)]      # rising edges at 5, 15, 25, 35, 45; falling edges at 10, 20, 30, 40 = T0 .. T3
s.drive('CLK', tclk, 0)
s.drive('SEL', [(12, 1), (33, 0)], 0)
s.drive('S', [(22, 1), (43, 0)], 0)
s.drive('P0', [], 0)
s.drive('P1', [], 1)
s.gate('M1', lambda sel, p0, sv: sv if sel else p0, ['SEL', 'P0', 'S'], 0)
s.gate('M2', lambda sel, p1, q1: q1 if sel else p1, ['SEL', 'P1', 'Q1'], 0)
s.ff('Q1', 'M1', 'CLK', 'rise', tcq=1, qbar='QN1')
s.ff('Q2', 'M2', 'CLK', 'rise', tcq=1, qbar='QN2')
s.gate('Y', lambda a, b: a ^ b, ['QN1', 'QN2'], 0)
w = s.run(60)
Y25 = ''.join(str(val(w, 'Y', t)) for t in (10, 20, 30, 40))
print('      2025 Q45: Q1 Q2 at T0 .. T3:', [(val(w, 'Q1', t), val(w, 'Q2', t)) for t in (10, 20, 30, 40)], ' Y =', Y25)
check('2025 Q45: Y at T0, T1, T2, T3 = 1, 0, 1, 1 (option A, 1011)', Y25, '1011')

# ---- 2026 Q27 and Q49
check('2026 Q27: a binary ripple counter that counts 0 to 64 needs ceil(log2 65) = 7 flip-flops (option B)', min_flipflops(65), 7)
s = ESim()
s.drive('CLK', clock_wave(50, 2 * 8, 50, 0), 0)
s.gate('NQ', lambda q: 1 - q, ['Q'], 0)                                   # b0 <- (Q xor 1)
s.ff('B0', 'NQ', 'CLK', 'rise', tcq=0)
for i in range(1, 8):
    s.ff(f'B{i}', f'B{i - 1}', 'CLK', 'rise', tcq=0)
s.ff('Q', 'B7', 'CLK', 'rise', tcq=0)
w = s.run(100 * 8)
reg = [format(sum(val(w, f'B{i}', 50 + 100 * (k - 1)) << i for i in range(8)), '08b') for k in range(1, 10)]
print('      2026 Q49: b7 ... b0 after edges 1 .. 9:', reg)
check('2026 Q49: the register after the 5th rising edge is 00011111 (option A)', reg[4], '00011111')
check('2026 Q49: the register fills with ones from the right, one per edge: 00000001, 00000011, ..., 11111111 after edge 8', reg[:8], ['00000001', '00000011', '00000111', '00001111', '00011111', '00111111', '01111111', '11111111'])


# ====================================================================================== the small numbers quoted in the note's text
print('\n== 14a. Small numbers quoted in the note (so that nothing in the text is unchecked)')
# section 1: a 10 MHz clock through a 4-stage binary counter (measured: output period / clock period)
s = ripple_counter(4, 1, clock_wave(100, 2 * 64, 200, 1), src='Q', edge='fall', init_clk=1)
w = s.run(200 + 200 * 66)
meas = []
for i in range(4):
    ts = [t for t, v in w[f'Q{i}'][1:] if v == 1]
    gaps = {b - a for a, b in zip(ts, ts[1:])}
    meas.append(10.0 / (next(iter(gaps)) / 200.0))
check('a 10 MHz clock through a 4-stage binary ripple counter: the outputs Q0 .. Q3 run at 5, 2.5, 1.25 and 0.625 MHz (measured)', [round(x, 4) for x in meas], [5.0, 2.5, 1.25, 0.625])
check('a counter that counts 0 to M has M + 1 states: 0 to 99 needs 7 flip-flops in binary and 2 x 4 = 8 in BCD', (min_flipflops(100), 2 * 4), (7, 8))
check('delay of a shift register: 20 stages at 5 MHz = 20 / 5 MHz in microseconds', 20 / 5.0, 4.0)
check('flip-flops for 8 states: a ring counter 8, a Johnson counter 8 / 2 = 4, a binary counter 3', (8, 8 // 2, min_flipflops(8)), (8, 4, 3))
check('the arithmetic shift right of an 8-bit two-complement number copies the sign: 11110100 (-12) -> 11111010 (-6)', ((0b11110100 >> 1) | 0b10000000) & 0xFF, 0b11111010)
check('a MOD-10 counter followed by a MOD-6 counter divides 60 Hz to 1 Hz and a 1 MHz clock through three MOD-10 counters gives 1 kHz', (60 // (10 * 6), 1000 // (10 * 10 * 10)), (1, 1))

# ---- sections 9 and 10 (added while writing them): the decoding table of the 4-bit Johnson counter, bits changing per clock, the 2-bit Johnson counter
J4_DECODE = {'0000': ((3, 0), (0, 0)), '0001': ((1, 0), (0, 1)), '0011': ((2, 0), (1, 1)), '0111': ((3, 0), (2, 1)),
             '1111': ((3, 1), (0, 1)), '1110': ((1, 1), (0, 0)), '1100': ((2, 1), (1, 0)), '1000': ((3, 1), (2, 0))}
j4_main = [bits(s, 4) for s in graph_info(lambda s: johnson_next(s, 4), 16)['cycles'][0]]
ok_table = (sorted(j4_main) == sorted(J4_DECODE))
for st, ((ba, va), (bb, vb)) in J4_DECODE.items():
    hits = [x for x in j4_main if int(x[3 - ba]) == va and int(x[3 - bb]) == vb]       # bits() writes Q3 Q2 Q1 Q0, so bit k is character 3 - k
    ok_table = ok_table and hits == [st]
check('the 4-bit Johnson counter: each of its 8 states is picked out by ONE two-input AND of the table (and by no other state of the cycle)', ok_table, True)
ring_d = {bin(a ^ ring_next(a, n)).count('1') for n in (4, 5, 6) for a in [1 << k for k in range(n)]}
check('a one-hot ring counter changes TWO bits per clock (one falls, one rises), n = 4, 5, 6', ring_d, {2})
gi2 = graph_info(lambda s: johnson_next(s, 2), 4)
check('a 2-bit Johnson counter (2023 Q63) uses all 4 states: one cycle of 4 and no unused state, so it starts by itself', ([len(c) for c in gi2['cycles']], max(gi2['depth'].values())), ([4], 0))
check('a LOGICAL shift right of 11110100 (a signed -12) feeds in a 0: 01111010 = 122, which is wrong for a signed number', ((0b11110100 >> 1), (0b11110100 >> 1)), (0b01111010, 122))
for n_ in (3, 4, 5, 6):                                   # the next-state maps of the plain ring and of the Johnson counter are one-to-one (so unused states can never join the main cycle)
    assert len({ring_next(s_, n_) for s_ in range(1 << n_)}) == 1 << n_ and len({johnson_next(s_, n_) for s_ in range(1 << n_)}) == 1 << n_
print('ok  the next-state maps of the plain ring and of the Johnson counter are one-to-one (permutations of the 2^n states), n = 3 .. 6')
check('Q15 option (C): the two shifts done in the wrong order (right with SR = 1, then left with SL = 1) from the loaded 0110 give 0111', bits(usr(usr(0b0110, 0b01, sr=1), 0b10, sl=1), 4), '0111')

# ====================================================================================== 14. practice problems
print('\n== 14. Practice problems P1 - P6')
# P1: 10-bit ripple counter, tpd = 8 ns
s = ripple_counter(10, 8, clock_wave(300, 2 * 1030, 300, 1), src='Q', edge='fall', init_clk=1)
w = s.run(600 * 1026)
outs10 = [f'Q{i}' for i in range(10)]
count1000 = word(w, outs10, 300 + 600 * 999 + 599)
worst = 0
for k in range(1024):
    t0 = 300 + 600 * k
    ch = [t - t0 for o in outs10 for t, _ in w[o][1:] if t0 < t < t0 + 599]
    worst = max(worst, max(ch) if ch else 0)
check('P1: a 10-bit ripple counter, tpd = 8 ns: the worst settle time over a full count (ns)', worst, 80)
check('P1: f_max with a 20 ns strobe = 1 / (10 x 8 + 20 ns) in MHz', mhz(10 * 8 + 20), 10.0)
close('P1: the output frequency of Q9 for a 1 MHz clock: 1 MHz / 1024 in Hz', 1e6 / 1024, 976.5625)
check('P1: the count after 1000 pulses (settled) = 1000 = 1111101000', (count1000, bin(count1000)[2:]), (1000, '1111101000'))

# P2: MOD-13 by asynchronous clear
w13, outs13, sts13, ones13, first13, per13 = modn_run(13)
tt13 = state_changes(w13, outs13, first13 + per13 * 12 - 1, first13 + per13 * 13 - 1)
check('P2: MOD-13 needs 4 flip-flops; 13 = 1101, so the clear gate is an AND (or a NAND for an active-low clear) of Q0, Q2 and Q3: three inputs', (len(outs13), ones13), (4, [0, 2, 3]))
check('P2: the stable states are 0 .. 12 and state 13 (1101) is a glitch of t_dec + t_clr = 10 ns', (sts13[:26], [(t - (first13 + per13 * 12), bits(s_, 4)) for t, s_ in tt13[1:]][-2:]), ([k % 13 for k in range(26)], [(10, '1101'), (20, '0000')]))

# P3: MOD-5 with D flip-flops
valid = [0, 1, 2, 3, 4]
dnext = {}
for i in range(3):
    dnext[i] = [st for k, st in enumerate(valid) if Q(valid[(k + 1) % 5], i)]
mi = {i: minimise(dnext[i], [5, 6, 7], 3) for i in range(3)}
expr = {i: sop_expr(mi[i]['covers'][0], 'CBA') for i in range(3)}
print('      P3: D2 =', expr[2], '  D1 =', expr[1], '  D0 =', expr[0])
check('P3: D2 = Q1 Q0 (minimal cover with the don\'t cares 5, 6, 7)', expr[2], 'BA')
check('P3: D0 = Q2-bar Q0-bar (minimal)', expr[0], "C'A'")
d1_terms = sorted(mi[1]['covers'][0])
check('P3: D1 has the minimal cover Q1-bar Q0 + Q1 Q0-bar (= Q1 xor Q0)', sop_expr(mi[1]['covers'][0], 'CBA'), "B'A + BA'")


def mod5_next(s_):
    q0, q1, q2 = Q(s_, 0), Q(s_, 1), Q(s_, 2)
    return ((q1 & q0) << 2) | ((q1 ^ q0) << 1) | ((1 - q2) & (1 - q0))


g5m = graph_info(mod5_next, 8)
check('P3: the next states of 0 .. 7: 1, 2, 3, 4, 0, then the unused states 5 -> 2, 6 -> 2, 7 -> 4', [mod5_next(s_) for s_ in range(8)], [1, 2, 3, 4, 0, 2, 2, 4])
check('P3: one cycle 0 -> 1 -> 2 -> 3 -> 4; every unused state joins it after one clock (self-starting)', (g5m['cycles'], [g5m['depth'][s_] for s_ in (5, 6, 7)]), ([[0, 1, 2, 3, 4]], [1, 1, 1]))

# P4: shifting left
reg = 0b00010011
ls = [(reg << k) & 255 for k in range(4)]
check('P4: 00010011 (19) shifted left once, twice, three times: 38, 76, 152 (= 19 x 2^k) with zeros fed in', ls[1:], [38, 76, 152])
lost = next(k for k in range(1, 8) if ((reg << k) >> 8) != 0)
check('P4: the first shift that loses a 1 off the top is the 4th (so 3 shifts are safe)', lost, 4)

# P5: 12 phases
j6 = [0]
for _ in range(11):
    j6.append(johnson_next(j6[-1], 6))
need = {}
for st_ in range(12):
    mi_ = minimise([st_], [12, 13, 14, 15], 4)
    need[st_] = min(sum(1 for c in imp if c != '-') for imp in mi_['covers'][0])
print('      P5: literals needed to decode each state of a MOD-12 binary counter (unused states are don\'t-cares):', need)
check('P5: a 6-bit Johnson counter has a 12-state main cycle (6 flip-flops); every state is decoded by a 2-input AND (checked above); a binary decade of 4 flip-flops needs gates of up to 4 inputs',
      (len(set(j6)), 6, max(need.values())), (12, 6, 4))

# P6: x^6 + x + 1
check('P6: x^6 + x + 1 (taps {1, 0}) is primitive: the period is 63, so at 1 MHz the sequence repeats every 63 us', (is_primitive_taps(6, (1, 0)), lfsr_period(lambda s_: fib_lfsr_next(s_, 6, (1, 0)), 1)), (True, 63))
st6 = [1]
for _ in range(63):
    st6.append(fib_lfsr_next(st6[-1], 6, (1, 0)))
out6 = [x & 1 for x in st6[:63]]
check('P6: one period of its output has 32 ones and 31 zeros, and 2^(n-1) = 32 runs, the longest of 6 ones and 5 zeros', (sum(out6), 63 - sum(out6), len(run_lengths(out6)), max(run_lengths(out6))), (32, 31, 32, 6))
check('P6: from 100000 the next state is 010000 (Q5 <- Q1 xor Q0 = 0 xor 0 = 0, and the other bits shift right)', bits(fib_lfsr_next(0b100000, 6, (1, 0)), 6), '010000')

# ====================================================================================== the markdown file
here = os.path.dirname(os.path.abspath(__file__))
qpath = os.path.join(here, '..', 'DE09_Conceptual_Questions.md')
print('\n== the 20 computed answers')
for q_ in range(1, 21):
    assert q_ in computed and computed[q_] is not None, f'Q{q_} has no computed answer'
    print(f'      Q{q_:<2} computed {computed[q_]!r}')
if not os.path.exists(qpath):
    print('(DE09_Conceptual_Questions.md does not exist yet: the answer key is not compared)')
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


key_norm = {q: normalise(key[q]) for q in range(1, 21)}
check('the answer key of DE09_Conceptual_Questions.md has 20 rows', sorted(key), list(range(1, 21)))
bad = [q for q in range(1, 21) if not agrees(key_norm[q], computed[q])]
assert not bad, f'key rows that disagree with the computed answers: {[(q, key[q], computed[q]) for q in bad]}'
print('ok  every answer in the key agrees with the answer computed above (NAT: the computed value lies inside the stated range)')
solution_answers = [normalise(a_.rstrip('.')) for a_ in re.findall(r'\*\*Answer: ([^*]+?)\*\*', qtext)]
check('the document has 20 "Answer:" lines', len(solution_answers), 20)
bad = [q for q in range(1, 21) if (solution_answers[q - 1][0] if isinstance(solution_answers[q - 1], tuple) else solution_answers[q - 1]) !=
       (key_norm[q][0] if isinstance(key_norm[q], tuple) else key_norm[q])]
assert not bad, f'solutions whose Answer line differs from the key: {bad}'
print('ok  the "Answer:" line of each of the 20 solutions equals the answer key')

print('\nall DE9 checks passed')
