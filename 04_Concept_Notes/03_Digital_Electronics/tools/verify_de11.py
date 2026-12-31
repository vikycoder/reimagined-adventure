"""Re-checks every number in DE11_Data_Converters.md and DE11_Conceptual_Questions.md.

Run:  python3 verify_de11.py

Everything is computed from first principles (exact fractions wherever possible; numpy only for the noise measurements):
  * the DACs are not taken from a formula: the weighted-resistor DAC and the two R-2R ladders are solved by Kirchhoff's current law with an exact linear
    solver (de11_lib.py), and the textbook formulas are then compared with the solution for every input code;
  * the converters (counter, successive approximation, flash, dual slope) are run as algorithms on a fine grid of inputs and compared with the
    definition of an ideal converter; their numbers of clock periods are counted, not assumed;
  * the quantisation noise is MEASURED on millions of samples and compared with Delta^2/12 and with 6.02 N + 1.76 dB;
  * the sampling switch of the past-year question 2020 Q36 is solved by brute force over every input and capacitor voltage;
  * the eight past-year questions and the five related quantiser / PCM questions of the communications papers (2019 Q46, 2021 Q23, 2021 Q52,
    2022 Q64, 2024 Q57) are solved from their statements and compared with the official keys, which were read from the answer-key files
    (2020, 2022-2025 as text; 2019 and 2021 from images of the key pages);
  * the answer key of DE11_Conceptual_Questions.md is parsed from that file and compared with the 20 answers computed here.

Two conventions for the size of one step are in use (de11_lib.step): 'A' = V_FS / (2^n - 1) (V_FS is the value of the all-ones code, as in the
Gate-O-Pedia notes and in "calibrated over the full range 0 to V") and 'B' = V_R / 2^n (V_R is the reference, as in most textbooks).
"""
import itertools
import math
import os
import random
import re
from fractions import Fraction as Fr

import numpy as np

from de11_lib import (Frx, step, dac_ideal, adc_floor, adc_flash, priority_encode, adc_counter, adc_sar, adc_dual_slope, solve, weighted_dac,
                      r2r_voltage_mode, r2r_current_mode, dac_levels, dnl_inl, sqnr_midrise_sine, sqnr_midrise_uniform, db)


def check(name, got, want):
    assert got == want, f'{name}: got {got!r}, expected {want!r}'
    print(f'ok  {name:<112} {got!r}')


def close(name, got, want, tol=1e-9):
    assert abs(got - want) <= tol, f'{name}: got {got!r}, expected {want!r}'
    print(f'ok  {name:<112} {got:.6g}')


def inside(name, got, lo, hi):
    assert lo <= got <= hi, f'{name}: got {got!r}, expected a value in [{lo}, {hi}]'
    print(f'ok  {name:<112} {got:.6g}  in [{lo}, {hi}]')


def bits_of(code, n):
    """MSB first"""
    return [(code >> i) & 1 for i in range(n - 1, -1, -1)]


def weighted_current(code, n, vref, R):
    """total current drawn from V_Ref by the weighted-resistor DAC: bit i (0 = LSB) has the resistor R 2^(n-1-i)"""
    return sum(Fr(b) * Frx(vref) / (Frx(R) * 2 ** (n - 1 - i)) for i, b in enumerate(reversed(bits_of(code, n))))


computed = {}          # question number -> the answer computed in this file (compared with the key at the end)

# ====================================================================================== 1. resolution, the two conventions, the DAC output
print('\n== 1. levels, resolution and the two step conventions')
for n in (3, 4, 6, 8, 10, 12, 16):
    assert len(set(dac_ideal(c, n, 1, 'A') for c in range(2 ** n))) == 2 ** n          # 2^n different output levels
check('an n-bit DAC has 2^n different output levels and 2^n - 1 steps (n = 3, 4, 6, 8, 10, 12, 16)', [2 ** n for n in (3, 4, 6, 8, 10, 12, 16)],
      [8, 16, 64, 256, 1024, 4096, 65536])
check('convention A: the all-ones code gives V_FS exactly (every n)', all(dac_ideal(2 ** n - 1, n, Frx('6.3'), 'A') == Frx('6.3') for n in range(2, 17)), True)
check('convention B: the all-ones code is one step SHORT of V_R: V_R (1 - 2^-n) (every n)',
      all(dac_ideal(2 ** n - 1, n, 8, 'B') == 8 * (1 - Fr(1, 2 ** n)) for n in range(2, 17)), True)
check('the two conventions describe the same converter when V_R = V_FS 2^n / (2^n - 1): a 3-bit DAC with a 1 V step has V_FS = 7 V (A) or V_R = 8 V (B)',
      (step(7, 3, 'A'), step(8, 3, 'B')), (Fr(1), Fr(1)))
for n, v in ((4, 5), (8, 5)):
    close(f'step of the {n}-bit DAC with 5 V: convention A (mV)', float(step(v, n, 'A')) * 1000, 1000 * 5 / (2 ** n - 1), 1e-9)
    close(f'step of the {n}-bit DAC with 5 V: convention B (mV)', float(step(v, n, 'B')) * 1000, 1000 * 5 / 2 ** n, 1e-9)
close('the two steps differ by the factor 2^n / (2^n - 1): for n = 8, 256 / 255', float(step(5, 8, 'A') / step(5, 8, 'B')), 256 / 255)
close('so for an 8-bit DAC the two conventions differ by 0.39 per cent of the output (%)', 100 * (256 / 255 - 1), 0.392157, 1e-6)
close('code 200 of an 8-bit DAC, 5 V: convention A (V)', float(dac_ideal(200, 8, 5, 'A')), 200 * 5 / 255)
close('code 200 of an 8-bit DAC, 5 V: convention B (V)', float(dac_ideal(200, 8, 5, 'B')), 200 * 5 / 256)
for n in (4, 6, 8, 10, 12, 16):
    close(f'Gate-O-Pedia: % resolution = 100 / (2^n - 1) for n = {n}', 100 * float(step(1, n, 'A')), 100 / (2 ** n - 1))
check('% resolution of a 4-bit DAC, as a fraction (1 / 15 = 6.67 %) and of an 8-bit DAC (1 / 255 = 0.392 %)', (round(100 / 15, 2), round(100 / 255, 3)), (6.67, 0.392))
check('dynamic range 20 log10(2^n): n = 8 -> 48.2 dB, n = 10 -> 60.2 dB, n = 12 -> 72.2 dB, n = 16 -> 96.3 dB',
      tuple(round(20 * math.log10(2 ** n), 1) for n in (8, 10, 12, 16)), (48.2, 60.2, 72.2, 96.3))

# Q1: the least number of bits for a resolution of 0.05 per cent, under both conventions
n_a = next(n for n in range(1, 40) if 100 / (2 ** n - 1) <= 0.05)
n_b = next(n for n in range(1, 40) if 100 / 2 ** n <= 0.05)
check('Q1: least n with 100 / (2^n - 1) <= 0.05 per cent (convention A) and with 100 / 2^n <= 0.05 per cent (convention B)', (n_a, n_b), (11, 11))
check('Q1: 10 bits are not enough: 100 / 1023 = 0.0978 per cent; 11 bits give 100 / 2047 = 0.0489 per cent; 12 bits 0.0244 per cent', (round(100 / 1023, 4), round(100 / 2047, 4), round(100 / 4095, 4)), (0.0978, 0.0489, 0.0244))
computed[1] = n_a

# Q2: calibrated 0 to 12.75 V, 8 bits, code 11001000
v2 = dac_ideal(0b11001000, 8, Frx('12.75'), 'A')
check('Q2: the step is 12.75 / 255 = 0.05 V = 50 mV', step(Frx('12.75'), 8, 'A'), Fr(1, 20))
check('Q2: code 11001000 = 200 gives 200 x 0.05 = 10 V', v2, Fr(10))
check('Q2: the wrong options: (A) dividing by 2^n gives 9.96 V, (C) the code plus one gives 10.05 V, (D) the complemented code gives 2.75 V',
      (round(float(dac_ideal(200, 8, Frx('12.75'), 'B')), 2), float(dac_ideal(201, 8, Frx('12.75'), 'A')), float(dac_ideal(55, 8, Frx('12.75'), 'A'))),
      (9.96, 10.05, 2.75))
computed[2] = 'B'

# Q3: full-scale error of an ideal DAC = half a step
v3 = Frx('10.23')
check('Q3: a 10-bit DAC with V_FS = 10.23 V has the step 10.23 / 1023 = 10 mV', step(v3, 10, 'A'), Fr(1, 100))
check('Q3: the maximum full-scale error of an ideal converter = half a step = 5 mV; as a percentage of V_FS it is half the % resolution',
      (float(step(v3, 10, 'A') / 2 * 1000), round(float(step(v3, 10, 'A') / 2 / v3 * 100), 4), round(100 / 1023 / 2, 4)), (5.0, 0.0489, 0.0489))
computed[3] = 5

# the examples of the note
n_, v_ = 6, Frx('6.3')
check('P1: a 6-bit DAC calibrated 0 to 6.3 V has the step 0.1 V; the code 100101 = 37 gives 3.7 V; % resolution 1.587 %; half step 50 mV',
      (step(v_, n_, 'A'), dac_ideal(0b100101, n_, v_, 'A'), round(100 / 63, 3), step(v_, n_, 'A') / 2), (Fr(1, 10), Fr(37, 10), 1.587, Fr(1, 20)))
check('P1: the output 2.4 V needs the code 2.4 / 0.1 = 24 = 011000', (Frx('2.4') / step(v_, n_, 'A'), format(24, '06b'), dac_ideal(24, n_, v_, 'A')), (Fr(24), '011000', Frx('2.4')))

# ====================================================================================== 2. the weighted-resistor DAC
print('\n== 2. the weighted-resistor DAC (exact KCL at the summing node)')
rng = random.Random(11)
worst = 0
for n in range(2, 9):
    for _ in range(20):
        vref, rf, R = Fr(rng.randint(1, 20), 4), Fr(rng.randint(1, 30), 3), Fr(rng.randint(1, 30), 2)
        for code in range(2 ** n):
            got = weighted_dac(bits_of(code, n), vref, rf, R)
            want = -vref * (rf / R) * code / 2 ** (n - 1)
            assert got == want, (n, code)
check('the KCL solution of the weighted-resistor DAC equals - V_Ref (Rf / R) D / 2^(n-1) exactly, for n = 2..8, random V_Ref, Rf, R, every code', True, True)
check('the resistors are R, 2R, 4R, ..., 2^(n-1) R: the largest / smallest ratio is 2^(n-1) (n = 4, 8, 12 -> 8, 128, 2048)', [2 ** (n - 1) for n in (4, 8, 12)], [8, 128, 2048])
# the printed formula of Gate-O-Pedia p. 5.77 contains the step twice
vref_, rf_, R_, n_ = Fr(5), Fr(3), Fr(2), 4
res_ = vref_ / 2 ** (n_ - 1) * (rf_ / R_)
printed = vref_ / 2 ** (n_ - 1) * res_ * (rf_ / R_) * 11
true_ = res_ * 11
check('Gate-O-Pedia p. 5.77 prints V_out = (V_Ref / 2^(n-1)) x Resolution x (Rf / R) x D with Resolution = (V_Ref / 2^(n-1)) (Rf / R): that is the step squared, '
      'so it is the true output times the step (not a voltage); the correct form drops one factor', printed / true_ == res_, True)
check('and the page has no minus sign: the summing amplifier inverts, V_out = - V_Ref (Rf / R) D / 2^(n-1)', weighted_dac([1, 0, 1, 1], 5, 3, 2), -Fr(5) * Fr(3, 2) * 11 / 8)

# the worked example of the note: 4 bits, R = 10 kOhm, Rf = 5 kOhm, V_Ref = 5 V
ex = {c: weighted_dac(bits_of(c, 4), 5, 5, 10) for c in (0b1011, 0b1111, 0b0001)}
check('note §4: 4 bits, 10 k / 20 k / 40 k / 80 k, Rf = 5 k, V_Ref = 5 V: the step is 5 x 0.5 / 8 = 0.3125 V; code 1011 gives -3.4375 V; code 1111 gives -4.6875 V',
      (ex[0b0001], ex[0b1011], ex[0b1111]), (Fr(-5, 16), Fr(-55, 16), Fr(-75, 16)))
check('note §4: the same DAC, the largest current (all ones) from V_Ref is 5 V (1/10k + 1/20k + 1/40k + 1/80k) = 0.9375 mA',
      float(weighted_current(15, 4, 5, 10000) * 1000), 0.9375)
check('the current drawn from V_Ref by the weighted-resistor DAC is NOT the same for every code: it is proportional to the code (16 different values for 4 bits)',
      (len({weighted_current(c, 4, 5, 10000) for c in range(16)}), all(weighted_current(c, 4, 5, 10000) == c * weighted_current(1, 4, 5, 10000) for c in range(16))),
      (16, True))

# 2025 Q35 (the figure of the question, V_Ref = 2 V, Rf = R): 1110 -> 1101
vo_1110 = weighted_dac([1, 1, 1, 0], 2, 1, 1)
vo_1101 = weighted_dac([1, 1, 0, 1], 2, 1, 1)
check('PYQ 2025 Q35: V_o(1110) = -3.5 V, V_o(1101) = -3.25 V', (vo_1110, vo_1101), (Fr(-7, 2), Fr(-13, 4)))
check('PYQ 2025 Q35: the magnitude of the change = 0.25 V = 250 mV (the key reads 250 to 250)', abs(vo_1110 - vo_1101) * 1000, 250)
check('PYQ 2025 Q35: this is one step, V_Ref Rf / (R 2^(n-1)) = 2 / 8 = 0.25 V, because 1110 -> 1101 is a change of 14 - 13 = 1 count', (Fr(2, 8), 14 - 13), (Fr(1, 4), 1))

# Q6: 5 bits, R_MSB = 5 kOhm, Rf = 10 kOhm, V_Ref = 4 V, code 10011
v6 = weighted_dac(bits_of(0b10011, 5), 4, 10, 5)
check('Q6: 5 bits, 5 k ... 80 k, Rf = 10 k, V_Ref = 4 V: the step is 4 x 2 / 16 = 0.5 V; code 10011 = 19 gives -9.5 V', (v6, Fr(4) * 2 / 16), (Fr(-19, 2), Fr(1, 2)))
check('Q6: the wrong options: dividing by 2^n instead of 2^(n-1) gives 4.75 V; using the code 18 gives 9.0 V',
      (float(Fr(4) * 2 * 19 / 32), float(Fr(4) * 2 * 18 / 16)), (4.75, 9.0))
computed[6] = float(-v6)

# Q7: LSB resistor of an 8-bit weighted DAC with a 2 kOhm MSB resistor
check('Q7: the LSB resistor of an 8-bit weighted DAC with R_MSB = 2 kOhm is 2 x 2^7 = 256 kOhm (the slips: 2 x 2^8 = 512, 2 x 255 = 510)', (2 * 2 ** 7, 2 * 2 ** 8, 2 * 255), (256, 512, 510))
computed[7] = 'B'

# ====================================================================================== 3. the R-2R ladders
print('\n== 3. the R-2R ladders (exact nodal analysis)')
for n in (2, 3, 4, 6, 8):
    for code in range(2 ** n):
        V = r2r_voltage_mode(bits_of(code, n), 5, Fr(7, 3))
        assert V[-1] == Fr(5) * code / 2 ** n, (n, code)
check('voltage-mode ladder (Fig. 6.4): the unloaded output node is exactly V_Ref D / 2^n, for n = 2, 3, 4, 6, 8 and EVERY code', True, True)
# Thevenin resistance from the loaded output, for several loads
bad = []
for n in (3, 5, 6):
    for code in range(1, 2 ** n):
        vth = Fr(5) * code / 2 ** n
        for rl in (Fr(1, 2), Fr(1), Fr(3), Fr(10)):
            vl = r2r_voltage_mode(bits_of(code, n), 5, 1, rload=rl)[-1]
            rth = rl * (vth / vl - 1)
            if rth != 1:
                bad.append((n, code, rl, rth))
check('the Thevenin resistance seen at the output of the voltage-mode ladder is R for every code and every load (n = 3, 5, 6; loads R/2, R, 3R, 10R)', len(bad), 0)
V_ex = r2r_voltage_mode(bits_of(0b1011, 4), 10, 1)
check('note §5: 4 bits, V_Ref = 10 V, code 1011: the node voltages V0 .. V3 (LSB node first) are 5.703125, 6.40625, 5.3125, 6.875 V; the output is V3 = 10 x 11 / 16',
      [float(v) for v in V_ex], [5.703125, 6.40625, 5.3125, 6.875])
# independent KCL check of that solution: the current leaving each node through its leg, its neighbours and the termination sums to zero
bits_ex = list(reversed(bits_of(0b1011, 4)))
res_kcl = []
for k in range(4):
    cur = (V_ex[k] - (10 if bits_ex[k] else 0)) / 2                 # leg of 2R to V_Ref or to ground
    if k == 0:
        cur += V_ex[k] / 2                                           # the termination
    if k > 0:
        cur += V_ex[k] - V_ex[k - 1]
    if k < 3:
        cur += V_ex[k] - V_ex[k + 1]
    res_kcl.append(cur)
check('        and Kirchhoff\'s current law holds at each of the four nodes for those voltages (the four residual currents are all 0)', res_kcl, [0, 0, 0, 0])
check('note §5: codes 0110 and 1001 give 3.75 V and 5.625 V; the Thevenin voltage of the single-MSB code 1000 is V_Ref / 2',
      (r2r_voltage_mode(bits_of(6, 4), 10, 1)[-1], r2r_voltage_mode(bits_of(9, 4), 10, 1)[-1], r2r_voltage_mode(bits_of(8, 4), 10, 1)[-1]),
      (Fr(15, 4), Fr(45, 8), Fr(5)))
# resistance seen into each node, looking towards the LSB end, with the node's own 2R leg
bad = []
for n in (4, 6):
    for node in range(n):
        # replace the upper part by an ideal source test: drive node `node` with 1 V and everything above it open; the lower part (nodes 0..node) is the ladder
        m = node + 1
        A = [[Fr(0)] * m for _ in range(m)]
        b = [Fr(0)] * m
        for k in range(m):
            A[k][k] += Fr(1, 2)                      # the 2R leg to ground (the bit is 0)
            if k == 0:
                A[k][k] += Fr(1, 2)                  # the termination
            if k > 0:
                A[k][k] += 1
                A[k][k - 1] -= 1
            if k < m - 1:
                A[k][k] += 1
                A[k][k + 1] -= 1
        # inject 1 A into the top node of this sub-ladder and read its voltage = the resistance seen there
        b[m - 1] = Fr(1)
        r_in = solve(A, b)[m - 1]
        if r_in != 1:
            bad.append((n, node, r_in))
check('the resistance seen at any node, looking towards the LSB end and counting that node\'s own 2R leg, is R (n = 4, 6, every node)', len(bad), 0)
check('so after the next series R the load on the node above is R + R = 2R, which is why every leg is 2R and the voltage halves at each step', Fr(1) + Fr(1), 2)

# current-mode ladder
bad_i = bad_t = 0
for n in (3, 4, 6, 8):
    for code in range(2 ** n):
        V, legs, term, iout, itot = r2r_current_mode(bits_of(code, n), 5, Fr(3, 2))
        if iout != Fr(5) * code / (Fr(3, 2) * 2 ** n):
            bad_i += 1
        if itot != Fr(5) / Fr(3, 2):
            bad_t += 1
check('current-mode ladder (Fig. 6.6): the current into the summing node is V_Ref D / (R 2^n) for every code (n = 3, 4, 6, 8)', bad_i, 0)
check('current-mode ladder: the total current drawn from V_Ref is V_Ref / R for EVERY code (the legs always end at 0 V or at the virtual ground)', bad_t, 0)
V, legs, term, iout, itot = r2r_current_mode(bits_of(0, 5), 1, 1)
check('the leg currents are V_Ref/(2R), V_Ref/(4R), ..., V_Ref/(2^n R) (n = 5, MSB first) and the termination carries the same current as the LSB leg',
      ([legs[k] for k in range(4, -1, -1)], term), ([Fr(1, 2 ** (j + 1)) / 1 for j in range(5)], Fr(1, 32)))
check('the sum of the leg currents plus the termination is V_Ref / R', sum(legs) + term, 1)
check('current mode: every leg ends at 0 V whatever the code, so the node voltages are V_Ref / 2^j (j = 4 .. 0 from the MSB node to the LSB node, n = 5)',
      [float(v) for v in V], [1 / 16, 1 / 8, 1 / 4, 1 / 2, 1])

# inverting output V_o = - Rf V_Ref D / (R 2^n); non-inverting 1 + Rf / R1
vo = lambda rf, R, vref, D, n: -rf * vref * D / (R * 2 ** n)
check('note §5: current mode, R = 5 k, Rf = 15 k, V_Ref = 2 V, n = 4, code 0101: V_o = -3 x 2 x 5 / 16 = -1.875 V', vo(Fr(15), Fr(5), Fr(2), 5, 4), Fr(-15, 8))
V, legs, term, iout, itot = r2r_current_mode(bits_of(5, 4), 2, 5)
check('        the same value from the ladder solution: I_in = 2 x 5 / (5 k x 16) = 0.125 mA, times Rf = 15 k', -Fr(15) * iout, Fr(-15, 8))
check('        and the current drawn from V_Ref is 2 V / 5 k = 0.4 mA for this code and for every other', itot, Fr(2, 5))
check('non-inverting amplifier on the voltage-mode ladder: V_o = (1 + Rf / R1) V_Ref D / 2^n (no current flows into the + input, so the ladder is unloaded)',
      (1 + Fr(7, 3)) * r2r_voltage_mode(bits_of(37, 6), 5, 1)[-1], (1 + Fr(7, 3)) * Fr(5) * 37 / 64)

# Q8: voltage-mode, 6 bits, V_Ref = 6.4 V, code 101010
v8 = r2r_voltage_mode(bits_of(0b101010, 6), Frx('6.4'), 1)[-1]
check('Q8: 6 bits, V_Ref = 6.4 V, code 101010 = 42: V_o = 6.4 x 42 / 64 = 4.2 V', v8, Frx('4.2'))
check('Q8: the wrong options: dividing by 2^n - 1 = 63 gives 4.27 V; dividing by 2^(n-1) = 32 (the weighted-DAC denominator) gives 8.4 V',
      (round(6.4 * 42 / 63, 2), round(6.4 * 42 / 32, 2)), (4.27, 8.4))
computed[8] = float(v8)

# Q9: current mode, 8 bits, R = 10 k, Rf = 20 k, V_Ref = 5 V, code A0
V, legs, term, iout, itot = r2r_current_mode(bits_of(0xA0, 8), 5, 10)
v9 = -Fr(20) * iout            # kOhm x (V / kOhm) = V
check('Q9: 8 bits, R = 10 k, Rf = 20 k, V_Ref = 5 V, code A0 = 160: V_o = - 2 x 5 x 160 / 256 = -6.25 V', v9, Fr(-25, 4))
check('Q9: the wrong options: using 2^(n-1) gives 12.5 V; ignoring Rf / R gives 3.125 V', (2 * 5 * 160 / 128, 5 * 160 / 256), (12.5, 3.125))
computed[9] = float(-v9)

# Q10: statements
cur_w = {weighted_current(c, 4, 5, 1) for c in range(16)}
cur_r = {r2r_current_mode(bits_of(c, 4), 5, 1)[4] for c in range(16)}
R_th_unloaded = 1
vload_changes = r2r_voltage_mode(bits_of(8, 4), 5, 1)[-1] != r2r_voltage_mode(bits_of(8, 4), 5, 1, rload=Fr(1))[-1]
check('Q10 (A) the R-2R ladder needs only two resistor values, R and 2R: True; (B) the weighted DAC draws the same current for every code: ' +
      f'{len(cur_w) == 1}; (C) the current-mode ladder draws the same current for every code: {len(cur_r) == 1}; (D) the unloaded voltage-mode output keeps ' +
      f'its value when a load is connected: {not vload_changes}', (True, len(cur_w) == 1, len(cur_r) == 1, not vload_changes), (True, False, True, False))
computed[10] = 'A,C'

# ====================================================================================== 4. errors of a DAC: offset, DNL, INL, monotonicity
print('\n== 4. DAC errors: DNL, INL, monotonicity, and how accurate the MSB branch must be')
lev = dac_levels([1, 2, 4, 8])
dnl, inl = dnl_inl(lev)
check('an ideal 4-bit binary DAC: every step is 1 LSB (DNL = 0) and the INL is 0 at every code', (max(abs(x) for x in dnl), max(abs(x) for x in inl)), (0, 0))
rows = {}
for e in (Fr(1, 2), Fr(-1, 2), Fr(-1), Fr(-3, 2), Fr(3, 2)):
    lv = dac_levels([Fr(1), Fr(2), Fr(4), 8 + e])
    steps = [lv[k + 1] - lv[k] for k in range(15)]
    rows[e] = (steps[7], min(steps), max(steps), all(s > 0 for s in steps))
check('note §3: MSB weight 8 + e, 4 bits: the step at the major carry 0111 -> 1000 equals 1 + e LSB (e = 1/2, -1/2, -1, -3/2, 3/2 -> 3/2, 1/2, 0, -1/2, 5/2)',
      [rows[e][0] for e in rows], [Fr(3, 2), Fr(1, 2), Fr(0), Fr(-1, 2), Fr(5, 2)])
check('        the DAC stays monotonic (every step positive) for e = 1/2, -1/2, 3/2; at e = -1 a step is 0 (a missing code); at e = -3/2 a step is negative',
      [rows[e][3] for e in rows], [True, True, False, False, True])
lv_h = dac_levels([Fr(1), Fr(2), Fr(4), Fr(19, 2)])
lsb_h = (lv_h[-1] - lv_h[0]) / 15
dnl_h = dnl_inl(lv_h)[0][7]
check('        a heavy MSB (e = +3/2): the end-point LSB is 16.5 / 15 = 1.1 nominal LSB and the DNL at the carry is 2.5 / 1.1 - 1 = 1.27 LSB',
      (lsb_h, dnl_h, round(float(dnl_h), 2)), (Fr(11, 10), Fr(5, 2) / Fr(11, 10) - 1, 1.27))
lv_ = dac_levels([Fr(1), Fr(2), Fr(4), Fr(13, 2)])
check('        e = -3/2: the levels around the carry (codes 0110, 0111, 1000, 1001) are 6, 7, 6.5, 7.5 LSB: the output goes DOWN at the carry',
      [lv_[6], lv_[7], lv_[8], lv_[9]], [6, 7, Fr(13, 2), Fr(15, 2)])
# the accuracy needed: the MSB branch alone may move the output by at most 1/2 LSB
for n in (8, 10, 12):
    eps = Fr(1, 2 ** n - 1)
    w = [Fr(2 ** i) for i in range(n - 1)] + [Fr(2 ** (n - 1)) / (1 + eps)]       # MSB resistor too LARGE by eps: its branch current is smaller
    lv = dac_levels(w)
    worst_err = max(abs(lv[c] - c) for c in range(2 ** n))
    assert worst_err == Fr(1, 2), (n, worst_err)
    close(f'n = {n}: an MSB resistor high by {float(100 * eps):.4f} % (= 100 / (2^n - 1)) moves the output by exactly 1/2 LSB at the top', float(worst_err), 0.5)
check('so the MSB resistor must be accurate to about 1 / 2^n of its value: 8 bits -> 0.39 %, 10 bits -> 0.098 %, 12 bits -> 0.024 %',
      tuple(round(100 / 2 ** n, 3) for n in (8, 10, 12)), (0.391, 0.098, 0.024))

# ====================================================================================== 5. sample and hold
print('\n== 5. sample and hold')
for N in (8, 10, 12, 16):
    t = N * math.log(2)
    assert abs(math.exp(-t) - 2.0 ** -N) < 1e-15
check('RC charging: the error remaining after t = N ln 2 time constants is exactly 2^-N of the step (N = 8, 10, 12, 16)', True, True)
check('t / tau for N-bit accuracy (error <= 1 LSB of the full scale): N = 8, 10, 12, 16 -> 5.55, 6.93, 8.32, 11.09 time constants',
      tuple(round(N * math.log(2), 2) for N in (8, 10, 12, 16)), (5.55, 6.93, 8.32, 11.09))
check('t / tau for an error within HALF an LSB (that is N + 1 bits): N = 8, 10, 12, 16 -> 6.24, 7.62, 9.01, 11.78 time constants',
      tuple(round((N + 1) * math.log(2), 2) for N in (8, 10, 12, 16)), (6.24, 7.62, 9.01, 11.78))


def settle_time(N, tau, dt_div=100000):
    """time-stepping (exact per-step update) of the RC charge from 0 towards 1 until the remaining error is 2^-N"""
    dt = tau / dt_div
    v, t = 0.0, 0.0
    while 1.0 - v > 2.0 ** -N:
        v += (1.0 - v) * (1 - math.exp(-dt / tau))
        t += dt
    return t


close('a time-stepping simulation of the RC charge (tau = 1 us, step 1 V): 12-bit accuracy is reached at 8.318 us', settle_time(12, 1.0), 12 * math.log(2), 1e-4)
close('PYQ 2023 Q62: 12-bit accuracy, tau = 1 us: t = 12 ln 2 x 1 us = 8.318 us (the key reads 8.30 to 8.34)', 12 * math.log(2), 8.3178, 1e-3)
inside('PYQ 2023 Q62: the value lies inside the key range', 12 * math.log(2), 8.30, 8.34)
close('note §6: tau = 2 us: 8-bit accuracy needs 8 ln 2 x 2 = 11.09 us', 8 * math.log(2) * 2, 11.0904, 1e-3)
close('        within half an LSB it needs 9 ln 2 x 2 = 12.48 us', 9 * math.log(2) * 2, 12.4766, 1e-3)
def tracking_lag(slope, tau, t_end_div=12, dt_div=20000):
    """RC network driven by a ramp of the given slope: after many time constants the output lags the input by slope x tau"""
    dt = tau / dt_div
    v, t = 0.0, 0.0
    while t < t_end_div * tau:
        v += (slope * t - v) * (1 - math.exp(-dt / tau))
        t += dt
    return slope * t - v


close('a switch + capacitor tracking a MOVING input (a ramp of slope m, here m = 0.1 V per tau): the output settles to a lag of m x tau = 0.1 V behind the input', tracking_lag(0.1, 1.0), 0.1, 1e-3)
q17 = 11 * math.log(2) * 0.5
close('Q17: tau = 0.5 us, half an LSB of a 10-bit ADC: t = 11 ln 2 x 0.5 us = 3.81 us', q17, 3.8123, 1e-3)
check('Q17: the wrong answers: 10 ln 2 x 0.5 = 3.47 us (1 LSB), 10 x 0.5 = 5 us (ten time constants), 11 x 0.5 = 5.5 us',
      (round(10 * math.log(2) * 0.5, 2), 10 * 0.5, 11 * 0.5), (3.47, 5.0, 5.5))
computed[17] = round(q17, 2)
tau6 = 500 * 100e-12
close('P6: tau = R_on C = 500 ohm x 100 pF = 50 ns', tau6 * 1e9, 50.0, 1e-9)
close('P6: acquisition to half an LSB of a 12-bit converter: 13 ln 2 x 50 ns = 450.5 ns', 13 * math.log(2) * tau6 * 1e9, 450.5, 0.05)
close('P6: the droop rate I / C = 20 pA / 100 pF = 0.2 V/s = 0.2 mV per ms', 20e-12 / 100e-12 * 1e3, 200.0, 1e-9)
close('P6: over a 10 us hold the droop is 2 uV, far below half an LSB (0.5 mV of 4.096 V / 4096 = 1 mV)', 20e-12 / 100e-12 * 10e-6 * 1e6, 2.0, 1e-9)


# the sampling switch of 2020 Q36, solved by brute force
def nmos_conducts(vg, vt, v1, v2):
    """an n-channel switch between two terminals at v1, v2: the SOURCE is the lower terminal; it conducts when V_GS >= V_T (the boundary included)"""
    return vg - min(v1, v2) >= vt


def pmos_conducts(vg, vt, v1, v2):
    """a p-channel switch: the source is the HIGHER terminal; it conducts when V_SG >= |V_T| (V_T is negative)"""
    return max(v1, v2) - vg >= -vt


def gate_levels(kind, vt, vmax, step_=Fr(1, 2)):
    """(levels that sample every input, levels that hold for every pair of voltages) for inputs in [-vmax, vmax]; the capacitor may be at any voltage in
    the same range.  Sampling: the switch must still conduct when the capacitor has reached the input (v_c = v_in), for EVERY input.  Holding: the
    switch must be OFF for EVERY pair (input, capacitor voltage)."""
    grid = [-vmax + step_ * k for k in range(int(2 * vmax / step_) + 1)]
    gates = [-3 * vmax + step_ * k for k in range(int(6 * vmax / step_) + 1)]
    f = nmos_conducts if kind == 'n' else pmos_conducts
    on_levels = [g for g in gates if all(f(g, vt, v, v) for v in grid)]
    off_levels = [g for g in gates if all(not f(g, vt, vi, vc) for vi in grid for vc in grid)]
    return on_levels, off_levels


on_n3, off_n3 = gate_levels('n', 3, 10)
check('PYQ 2020 Q36: NMOS, V_T = 3 V, V_I and the capacitor within +-10 V: the LOWEST gate level that samples every input is 13 V', min(on_n3), 13)
check('PYQ 2020 Q36: the HIGHEST gate level that keeps the switch off for every pair of voltages is just below -7 V (the grid of 0.5 V gives -7.5; limit value -7 V)',
      (max(off_n3), max(off_n3) < -7 <= max(off_n3) + Fr(1, 2)), (Fr(-15, 2), True))
q36_options = {'A': (3, -3), 'B': (10, -10), 'C': (13, -7), 'D': (10, -13)}
check('PYQ 2020 Q36: the pair (minimum V_G for sampling, maximum V_G for holding) = (13, -7) matches only option C',
      [k for k, v in q36_options.items() if v == (int(min(on_n3)), -7)], ['C'])
on_n1, off_n1 = gate_levels('n', 1, 4)
check('note §6: NMOS, V_T = 1 V, inputs within +-4 V: sample with at least 5 V; hold at or below -3 V (grid value -3.5)', (min(on_n1), max(off_n1) < -3 <= max(off_n1) + Fr(1, 2)), (5, True))
on_p2, off_p2 = gate_levels('p', -2, 5)
check('Q18: PMOS, V_T = -2 V, inputs within +-5 V: the HIGHEST gate level that still samples every input is -7 V', max(on_p2), -7)
check('Q18: and the LOWEST gate level that keeps the switch off for every pair of voltages is just above 3 V (limit value 3 V, grid value 3.5)',
      (min(off_p2), min(off_p2) > 3 >= min(off_p2) - Fr(1, 2)), (Fr(7, 2), True))
q18_options = {'A': (-7, 3), 'B': (-3, 7), 'C': (3, -7), 'D': (-5, 5)}
check('Q18: (max V_G for sampling, min V_G for holding) = (-7, 3) matches only option A; B is the sign slip V_I + |V_T| (-5 + 2, 5 + 2), C swaps the two, D ignores V_T',
      ([k for k, v in q18_options.items() if v == (int(max(on_p2)), 3)], (-5 + 2, 5 + 2)), (['A'], (-3, 7)))
computed[18] = 'A'

# ====================================================================================== 6. quantisation noise, SNR, ENOB
print('\n== 6. quantisation noise, SNR and ENOB (measured on up to a million samples)')
rs = np.random.default_rng(5)
meas = {}
for n in (6, 8, 10, 12, 14):
    vals = [sqnr_midrise_sine(n, nsamp=1 << 17, ratio=r, phase=p) for r, p in zip(rs.uniform(0.01, 0.49, 6), rs.uniform(0, 6.28, 6))]
    meas[n] = float(np.mean(vals))
    inside(f'measured SQNR of a full-scale sine through an ideal {n}-bit quantiser (mean of 6 random frequencies and phases) against 6.02 N + 1.76 dB',
           meas[n], 6.02 * n + 1.76 - 0.5, 6.02 * n + 1.76 + 0.5)
check('the rule 6.02 N + 1.76 dB: N = 8 -> 49.92; N = 10 -> 61.96; N = 12 -> 74.00; N = 14 -> 86.04; N = 16 -> 98.08',
      tuple(round(6.02 * n + 1.76, 2) for n in (8, 10, 12, 14, 16)), (49.92, 61.96, 74.0, 86.04, 98.08))
for n in (6, 8, 10):
    close(f'measured SQNR of an input uniform over the whole range, {n} bits: 6.02 N (no 1.76) dB', sqnr_midrise_uniform(n), 6.0206 * n, 0.05)
d_ = 1 / 2 ** 8
x_ = rs.uniform(-0.5, 0.5, 1 << 20)
q_ = np.clip((np.floor(x_ / d_) + 0.5) * d_, -0.5 + d_ / 2, 0.5 - d_ / 2)
close('measured mean-square quantisation error / (Delta^2 / 12), 8 bits, uniform input (should be 1)', float(np.mean((x_ - q_) ** 2) / (d_ ** 2 / 12)), 1.0, 5e-3)
x2_ = 0.1 * x_
q2_ = np.clip((np.floor(x2_ / d_) + 0.5) * d_, -0.5 + d_ / 2, 0.5 - d_ / 2)
close('the same with an input ten times smaller: the noise power is unchanged (ratio of the two noise powers)', float(np.mean((x2_ - q2_) ** 2) / np.mean((x_ - q_) ** 2)), 1.0, 2e-2)
close('so the SQNR falls by 20 dB: the two measured SQNRs (uniform input, 8 bits) differ by',
      db(np.mean(x_ ** 2) / np.mean((x_ - q_) ** 2)) - db(np.mean(x2_ ** 2) / np.mean((x2_ - q2_) ** 2)), 20.0, 0.3)
check('error limits of a rounding quantiser: within -Delta/2 .. +Delta/2 (measured)', (float(np.max(x_ - q_)) <= d_ / 2 + 1e-12, float(np.min(x_ - q_)) >= -d_ / 2 - 1e-12), (True, True))
tr_ = np.floor(x_ / d_) * d_
check('error limits of a TRUNCATING quantiser: 0 .. +Delta (measured), mean Delta/2',
      (float(np.min(x_ - tr_)) >= -1e-12, float(np.max(x_ - tr_)) <= d_ + 1e-12, round(float(np.mean(x_ - tr_)) / d_, 2)), (True, True, 0.5))
check('Q4 (A) rounding error in -Delta/2 .. +Delta/2: True; (B) mean-square Delta^2 / 12: True; (C) each extra bit lowers the noise power by about 3 dB: False (it is 6.02 dB: '
      'Delta halves, the power falls to a quarter); (D) a smaller signal has a larger noise power: False (the noise power does not depend on the signal)',
      (True, True, round(10 * math.log10(4), 2) == 3.0, bool(np.mean((x2_ - q2_) ** 2) > 1.1 * np.mean((x_ - q_) ** 2))), (True, True, False, False))
computed[4] = 'A,B'


def sqnr_amp(n, amp, ratio, phase, nsamp=1 << 17):
    """SQNR (dB) of a sine of amplitude `amp` (full-scale amplitude is 0.5) through an n-bit mid-rise quantiser of range 1"""
    t = np.arange(nsamp)
    x = amp * np.sin(2 * np.pi * ratio * t + phase)
    d = 1.0 / 2 ** n
    q = np.clip((np.floor(x / d) + 0.5) * d, -0.5 + d / 2, 0.5 - d / 2)
    return db(np.mean(x ** 2) / np.mean((x - q) ** 2))


half = float(np.mean([sqnr_amp(14, 0.25, r, p) for r, p in zip(rs.uniform(0.01, 0.49, 4), rs.uniform(0, 6.28, 4))]))
inside('Q5: measured SQNR of a 14-bit quantiser with a sine of HALF the full-scale amplitude (dB)', half, 79.9, 80.2)
close('Q5: 6.02 x 14 + 1.76 - 6.02 = 80.02 dB (the signal power is a quarter, the noise power the same: 20 log10(1/2) = -6.02 dB)', 6.02 * 14 + 1.76 + 20 * math.log10(0.5), 80.0194, 1e-3)
check('Q5: to one decimal place the answer is 80.0; the wrong answers: 86.0 (no amplitude correction), 83.0 (-3 dB), 74.0 (-12 dB, amplitude / 4)',
      (round(6.02 * 14 + 1.76 + 20 * math.log10(0.5), 1), round(6.02 * 14 + 1.76, 1), round(6.02 * 14 + 1.76 - 3.01, 1), round(6.02 * 14 + 1.76 + 20 * math.log10(0.25), 1)),
      (80.0, 86.0, 83.0, 74.0))
computed[5] = 80.0


def enob(sinad_db):
    return (sinad_db - 1.76) / 6.02


close('ENOB = (SINAD - 1.76) / 6.02: an ideal N-bit converter with a full-scale sine has SINAD = 6.02 N + 1.76, so ENOB = N (N = 10)', enob(6.02 * 10 + 1.76), 10.0, 1e-12)
sinad_24 = 10 * math.log10(1 / 10e-6)
close('PYQ 2024 Q46: signal power 1 W, noise + distortion 10 uW: SINAD = 10 log10(10^5) = 50 dB', sinad_24, 50.0, 1e-9)
close('PYQ 2024 Q46: ENOB = (50 - 1.76) / 6.02 = 8.01', enob(sinad_24), 8.0133, 1e-3)
q46_options = {'A': 7, 'B': 8, 'C': 9, 'D': 10}
check('PYQ 2024 Q46: the nearest integer to 8.01 is 8: option B', [k for k, v in q46_options.items() if v == round(enob(sinad_24))], ['B'])
check('PYQ 2024 Q46: an ideal 10-bit converter would have SINAD = 61.96 dB; this one loses about two bits to noise and distortion', (round(6.02 * 10 + 1.76, 2), round(10 - enob(sinad_24), 2)), (61.96, 1.99))
sinad_19 = 10 * math.log10(0.5 / 2e-6)
close('Q19: signal power 0.5 W, noise + distortion 2 uW: SINAD = 10 log10(250000) = 53.98 dB', sinad_19, 53.9794, 1e-3)
close('Q19: ENOB = (53.98 - 1.76) / 6.02 = 8.67', enob(sinad_19), 8.6743, 1e-3)
check('Q19: the wrong answers: 8.97 (forgetting to subtract 1.76: 53.98 / 6.02), 9 (rounding to a whole number of bits), 12 (the nominal resolution of the converter)',
      (round(sinad_19 / 6.02, 2), round(enob(sinad_19)), 12), (8.97, 9, 12))
computed[19] = round(enob(sinad_19), 2)
check('note §7: a 12-bit ADC with a measured SINAD of 70.0 dB has ENOB = (70 - 1.76) / 6.02 = 11.34 bits', round(enob(70.0), 2), 11.34)
check('PYQ 2023 Q31: N = (61.96 - 1.76) / 6.02 = 10 bits exactly; 9 and 11 bits would give 55.94 and 67.98 dB',
      (round((61.96 - 1.76) / 6.02, 6), round(6.02 * 9 + 1.76, 2), round(6.02 * 11 + 1.76, 2)), (10.0, 55.94, 67.98))
q44_options = {'A': (61.96, 10), 'B': (61.96, 5), 'C': (33.36, 10), 'D': (33.36, 5)}
q44_got = (round(6.02 * 10 + 1.76, 2), 10 * 1.0)
check('PYQ 2025 Q44: maximum SNR of a 10-bit ADC = 6.02 x 10 + 1.76 = 61.96 dB (independent of the input frequency); data rate = 10 bits x 1 MHz = 10 Mbit/s: only option A',
      [k for k, v in q44_options.items() if v == q44_got], ['A'])
EA2 = Fr(2 ** 3 + 2 ** 3, 3 * 4)           # E[A^2] for A uniform on [-2, 2]: (b^3 - a^3) / (3 (b - a))
check('PYQ 2024 Q57: E[A^2] = (2^3 + 2^3) / (3 x 4) = 4/3 and E[cos^2] = 1/2, so the power of X is 2/3 = R_X(0)', (EA2, EA2 / 2), (Fr(4, 3), Fr(2, 3)))
Delta = Fr(4, 256)
snr57 = (Fr(2, 3)) / (Delta ** 2 / 12)
check('PYQ 2024 Q57: the range of X is -2 .. +2, so Delta = 4 / 256 = 1/64; noise power Delta^2 / 12; SQNR = (2/3) x 12 x 4096 = 32768 = 2^15', (Delta, snr57), (Fr(1, 64), Fr(32768)))
close('PYQ 2024 Q57: SQNR = 10 log10(2^15) = 45.15 dB', db(float(snr57)), 45.1545, 1e-3)
inside('PYQ 2024 Q57: inside the key range 45.00 to 45.30', db(float(snr57)), 45.00, 45.30)
A_ = rs.uniform(-2, 2, 2_000_000)
th_ = rs.uniform(0, 2 * np.pi, 2_000_000)
X_ = A_ * np.cos(th_)
qX = np.clip((np.floor(X_ / float(Delta)) + 0.5) * float(Delta), -2 + float(Delta) / 2, 2 - float(Delta) / 2)
close('PYQ 2024 Q57: a Monte-Carlo run (2 million samples of A cos(theta), 8-bit mid-rise quantiser) gives the same SQNR (dB)', db(np.mean(X_ ** 2) / np.mean((X_ - qX) ** 2)), 45.15, 0.08)


def alias(f, fs):
    f = f % fs
    return min(f, fs - f)


check('aliasing: a tone of f kHz sampled at 10 kS/s appears at |f - k f_s| (smallest k): 7 -> 3; 13 -> 3; 17 -> 3; 4 -> 4; 5 -> 5',
      [alias(f, 10) for f in (7, 13, 17, 4, 5)], [3, 3, 3, 4, 5])
check('a band-limited signal sampled at the Nyquist rate f_s = 2 f_max and coded with N bits gives the data rate N f_s: 4 kHz, 8 bits -> 64 kbit/s', 8 * 2 * 4, 64)

# ====================================================================================== 7. the counter (ramp) ADC
print('\n== 7. the counter ADC: it counts until the DAC level reaches the input')
bad = []
for n in (3, 4, 6):
    st = step(1, n, 'B')
    grid = [Fr(k, 64 * 2 ** n) for k in range(0, 64 * (2 ** n - 1) + 1)]            # inputs from 0 to 1 - 2^-n in fine steps
    for va in grid:
        code, clocks = adc_counter(va, n, 1, 'B')
        level = dac_ideal(code, n, 1, 'B')
        if not (level >= va and level - va < st and code == math.ceil(va / st) and clocks == code):
            bad.append((n, va, code))
check('counter ADC, n = 3, 4, 6, inputs on a fine grid: the output is ceil(V_a / step) clock periods, the DAC level is never below the input and exceeds it by less than one step', len(bad), 0)
check('the full-scale input needs 2^n - 1 clock periods (n = 3, 4, 6, 8: 7, 15, 63, 255)', [adc_counter(Fr(2 ** n - 1, 2 ** n), n, 1, 'B')[1] for n in (3, 4, 6, 8)], [7, 15, 63, 255])
check('conversion time is proportional to the input: for exact multiples of the step the clock count equals V_a / step (n = 6: V_a = 5, 10, 20, 40 steps -> 5, 10, 20, 40 clocks)',
      [adc_counter(Fr(k, 64), 6, 1, 'B')[1] for k in (5, 10, 20, 40)], [5, 10, 20, 40])
avg_clocks = Fr(sum(adc_counter(Fr(k, 64), 6, 1, 'B')[1] for k in range(64)), 64)
check('so the average over all 64 codes is (2^n - 1) / 2 = 31.5 clock periods (n = 6), against 2^(n-1) = 32 printed on Gate-O-Pedia p. 5.79; the printed MAXIMUM 2^(n-1) is the average, the maximum is 2^n - 1 = 63',
      (float(avg_clocks), 2 ** 5, max(adc_counter(Fr(k, 64), 6, 1, 'B')[1] for k in range(64))), (31.5, 32, 63))
check('note §8: 6 bits, f_clk = 100 kHz (T = 10 us): the maximum time is 63 x 10 us = 630 us; with V_FS = 6.3 V (step 0.1 V) an input of 0.4 V takes 4 clock periods = 40 us',
      (63 * 10, adc_counter(Fr('0.4'), 6, Fr('6.3'), 'A')[1] * 10), (630, 40))
check('doubling the clock frequency halves the conversion time (same count, half the period)', (adc_counter(Fr('0.4'), 6, Fr('6.3'), 'A')[1] * 10) / 2, 20)
check('Q11 (A) time proportional to the input: True; (B) a full-scale input needs 2^n - 1 clock periods: True; (C) the same time for every input: False; '
      '(D) the output never represents a level below the input, error 0 to +1 step: True',
      (True, adc_counter(Fr(255, 256), 8, 1, 'B')[1] == 255, len({adc_counter(Fr(k, 64), 6, 1, 'B')[1] for k in range(1, 60)}) == 1, len(bad) == 0), (True, True, False, True))
computed[11] = 'A,B,D'

# ====================================================================================== 8. the successive-approximation ADC
print('\n== 8. the successive-approximation (SAR) ADC')
bad = []
for conv in ('A', 'B'):
    for n in (4, 6, 8):
        st = step(1, n, conv)
        vmax = Fr(1) if conv == 'A' else 1 - Fr(1, 2 ** n)
        for k in range(0, 800):
            va = vmax * Fr(k, 799)
            code, trials = adc_sar(va, n, 1, conv)
            if len(trials) != n or code != adc_floor(va, n, 1, conv) or not (dac_ideal(code, n, 1, conv) <= va < dac_ideal(code, n, 1, conv) + st or code == 2 ** n - 1):
                bad.append((conv, n, va))
check('SAR, both conventions, n = 4, 6, 8, 800 inputs each: always exactly n trials, and the result is the input truncated to a whole number of steps (floor)', len(bad), 0)
code_a, tr_a = adc_sar(Frx('3.5'), 4, 5, 'A')
code_b, tr_b = adc_sar(Frx('3.5'), 4, 5, 'B')
check('Gate-O-Pedia p. 5.80, V_a = 3.5 V, V_FS = 5 V, 4 bits, step 5/15 = 1/3 V: the trial codes 1000 1100 1010 1011 give the levels 2.67, 4.00, 3.33, 3.67 V; kept, rejected, kept, rejected',
      ([format(t, '04b') for t, _l, _k in tr_a], [round(float(l), 2) for _t, l, _k in tr_a], [k for _t, _l, k in tr_a]),
      (['1000', '1100', '1010', '1011'], [2.67, 4.0, 3.33, 3.67], [True, False, True, False]))
check('        the result is 1010 = 10 (the level 3.33 V)', format(code_a, '04b'), '1010')
check('the same input with the step 5/16 V (convention B) gives 1000 1100 1010 1011 at 2.5, 3.75, 3.125, 3.4375 V: kept, rejected, kept, KEPT, so the result is 1011',
      ([float(l) for _t, l, _k in tr_b], [k for _t, _l, k in tr_b], format(code_b, '04b')), ([2.5, 3.75, 3.125, 3.4375], [True, False, True, True], '1011'))
check('so the result depends on the step convention: 3.5 V is 10.5 steps of 1/3 V but 11.2 steps of 5/16 V', (float(Fr(7, 2) / Fr(1, 3)), float(Fr(7, 2) / Fr(5, 16))), (10.5, 11.2))
check('SAR needs n clock periods whatever the input: n = 8 at 1 MHz gives 8 us (counter ADC: up to 255 us)', (8 * 1, 255 * 1), (8, 255))
# Q12: the clock needed
check('Q12: 12 bits, one clock per bit, 500 kS/s: the minimum clock is 12 x 500 kHz = 6 MHz (the slips: 500 kHz / 12 = 41.7 kHz, 2^12 x 500 kHz = 2048 MHz)',
      (12 * 500e3 / 1e6, round(500e3 / 12 / 1e3, 1), 2 ** 12 * 500e3 / 1e6), (6.0, 41.7, 2048.0))
computed[12] = 6
# Q13: 4 bits, V_ref = 8 V, input 5.3 V
code13, tr13 = adc_sar(Frx('5.3'), 4, 8, 'B')
check('Q13: V_ref = 8 V (step 0.5 V), 4 bits, V_a = 5.3 V: trial levels 4.0 (keep), 6.0 (reject), 5.0 (keep), 5.5 (reject): the result is 1010',
      ([float(l) for _t, l, _k in tr13], [k for _t, _l, k in tr13], format(code13, '04b')), ([4.0, 6.0, 5.0, 5.5], [True, False, True, False], '1010'))
q13_options = {'A': '1001', 'B': '1010', 'C': '1011', 'D': '1100'}
check('Q13: only option B; C is the rounded-to-nearest value (5.3 / 0.5 = 10.6 rounds to 11), D is the first code that overshoots',
      ([k for k, v in q13_options.items() if v == format(code13, '04b')], round(5.3 / 0.5)), (['B'], 11))
computed[13] = 'B'
# P4 of the note: 6 bits, V_ref = 6.4 V, input 3.77 V
code4, tr4 = adc_sar(Frx('3.77'), 6, Frx('6.4'), 'B')
check('P4: 6 bits, V_ref = 6.4 V (step 0.1 V), V_a = 3.77 V: the trials 100000 110000 101000 100100 100110 100101 are kept, rejected, rejected, kept, rejected, kept',
      ([format(t, '06b') for t, _l, _k in tr4], [k for _t, _l, k in tr4]),
      (['100000', '110000', '101000', '100100', '100110', '100101'], [True, False, False, True, False, True]))
check('P4: the result is 100101 = 37 (3.7 V); the error 0.07 V is less than one step', (format(code4, '06b'), code4, Frx('3.77') - dac_ideal(code4, 6, Frx('6.4'), 'B')), ('100101', 37, Frx('0.07')))

# ====================================================================================== 9. the flash ADC
print('\n== 9. the flash ADC')
for n in (3, 4, 5):
    st = step(1, n, 'B')
    for k in range(0, 400):
        va = (1 - Fr(1, 10 ** 6)) * Fr(k, 399)
        therm, code = adc_flash(va, n, 1)
        assert len(therm) == 2 ** n - 1
        assert therm == sorted(therm, reverse=True), (n, va)                            # a thermometer code: ones first, then zeros
        assert code == adc_floor(va, n, 1, 'B'), (n, va)
check('flash ADC, n = 3, 4, 5: the comparator outputs form a thermometer code (ones, then zeros), and the priority encoder gives floor(V_a / step) for 400 inputs each', True, True)
check('flash converter sizes: n = 3, 4, 6, 8, 10: comparators 2^n - 1 = 7, 15, 63, 255, 1023; resistors 2^n = 8, 16, 64, 256, 1024; one more bit doubles the comparators plus one',
      ([2 ** n - 1 for n in (3, 4, 6, 8, 10)], [2 ** n for n in (3, 4, 6, 8, 10)], [(2 ** (n + 1) - 1) - 2 * (2 ** n - 1) for n in (3, 4, 6, 8, 10)]),
      ([7, 15, 63, 255, 1023], [8, 16, 64, 256, 1024], [1, 1, 1, 1, 1]))
th_, c_ = adc_flash(Frx('2.3'), 3, 4)
check('note §10: 3 bits, V_ref = 4 V: thresholds 0.5, 1.0, ..., 3.5 V; V_a = 2.3 V switches on the comparators of 0.5, 1.0, 1.5, 2.0 V; the code is 4 = 100',
      (th_, c_, format(c_, '03b')), ([1, 1, 1, 1, 0, 0, 0], 4, '100'))
bubble = [1, 1, 0, 1, 0, 0, 0]
q14 = {'priority encoder (highest comparator that is on)': priority_encode(bubble), 'number of ones': sum(bubble),
       'consecutive ones from the bottom': next((i for i, t in enumerate(bubble) if not t), len(bubble)), 'all comparators': len(bubble)}
check('Q14: the comparator outputs C1 .. C7 = 1 1 0 1 0 0 0 (a bubble at C3): highest-on 4 = 100; number of ones 3 = 011; run of ones from the bottom 2 = 010; all comparators 7 = 111',
      tuple(q14.values()), (4, 3, 2, 7))
q14_options = {'A': 0b010, 'B': 0b011, 'C': 0b100, 'D': 0b111}
check('Q14: with the priority encoder of the Gate-O-Pedia Fig. 6.9 the output is 100: option C', [k for k, v in q14_options.items() if v == priority_encode(bubble)], ['C'])
computed[14] = 'C'

# ====================================================================================== 10. the dual-slope ADC
print('\n== 10. the dual-slope ADC (exact arithmetic)')
bad = []
for n in (3, 4, 6):
    for k in range(0, 201):
        va = Fr(5) * Fr(k, 200)
        N2, total = adc_dual_slope(va, n, 5)
        if N2 != math.ceil(va * 2 ** n / 5) or total != 2 ** n + N2:
            bad.append((n, va))
check('dual slope, n = 3, 4, 6, V_ref = 5 V, 201 inputs each: the count of the second phase is ceil(2^n V_a / V_ref) and the total is 2^n + count clock periods', len(bad), 0)
check('the total conversion time is 2^n (1 + V_a / V_ref) T_clk as printed on p. 5.82: V_a = V_ref gives 2^(n+1), V_a = 0 gives 2^n (n = 4: 32 and 16)',
      (adc_dual_slope(5, 4, 5)[1], adc_dual_slope(0, 4, 5)[1]), (32, 16))
check('note §11: 4 bits, V_ref = 5 V, V_a = 2.5 V: T1 = 16 clock periods, the second phase takes 8, the total is 24', adc_dual_slope(Frx('2.5'), 4, 5), (8, 24))
rr = random.Random(3)
same = all(adc_dual_slope(Frx('2.5'), 4, 5, R=Fr(rr.randint(1, 50), 7), C=Fr(rr.randint(1, 50), 11), tclk=Fr(rr.randint(1, 50), 13)) == (8, 24) for _ in range(200))
check('the count does not change when R, C and the clock period change (200 random values; exact fractions) as long as both phases use the same ones', same, True)
check('but the count follows the reference: V_ref = 4 V instead of 5 V changes the count for V_a = 2.5 V from 8 to 10', (adc_dual_slope(Frx('2.5'), 4, 5)[0], adc_dual_slope(Frx('2.5'), 4, 4)[0]), (8, 10))
# mains rejection
f_main, T1 = 50.0, 0.1                                     # 5 whole periods
ts = np.linspace(0, T1, 200001)
ints = [float(np.trapezoid(np.sin(2 * np.pi * f_main * ts + ph), ts)) for ph in (0.0, 0.7, 2.0, 4.1)]
check('integrating a 50 Hz tone over 100 ms (5 whole periods) gives 0 for every phase (|integral| < 1e-8)', max(abs(i) for i in ints) < 1e-8, True)
ts2 = np.linspace(0, 0.095, 200001)
check('over 95 ms (4.75 periods) it does not: |integral| up to', round(max(abs(float(np.trapezoid(np.sin(2 * np.pi * f_main * ts2 + ph), ts2))) for ph in (0.0, 0.7, 2.0, 4.1)) * 1000, 2) > 1, True)
# Q15
N2_15, tot_15 = adc_dual_slope(Frx('3.75'), 10, 5)
check('Q15: 10 bits, V_ref = 5 V, V_a = 3.75 V: second phase 1024 x 3.75 / 5 = 768 clock periods; total 1792 periods = 1.792 ms at 1 MHz', (N2_15, tot_15, round(tot_15 / 1000.0, 6)), (768, 1792, 1.792))
check('Q15: the wrong answers: 1.024 ms (first phase only), 0.768 ms (second phase only), 2.048 ms (the maximum 2^(n+1) periods)', (1024 / 1e3, 768 / 1e3, 2048 / 1e3), (1.024, 0.768, 2.048))
computed[15] = round(tot_15 / 1000.0, 6)
# Q16
r_ = adc_dual_slope(Frx('3.1'), 6, 5)
chg = {'R': adc_dual_slope(Frx('3.1'), 6, 5, R=Fr(3, 2))[0] != r_[0], 'C': adc_dual_slope(Frx('3.1'), 6, 5, C=Fr(5, 7))[0] != r_[0],
       'f_clk': adc_dual_slope(Frx('3.1'), 6, 5, tclk=Fr(7, 3))[0] != r_[0], 'V_ref': adc_dual_slope(Frx('3.1'), 6, Fr(9, 2))[0] != r_[0]}
check('Q16: the count is unchanged when R, C or the clock period change (if constant during the conversion), and changes when V_ref changes', tuple(chg.values()), (False, False, False, True))
computed[16] = 'A,B,C'
# P5
N2_5, tot_5 = adc_dual_slope(Frx('1.6'), 8, Frx('2.56'))
check('P5: 8 bits, V_ref = 2.56 V, V_a = 1.6 V, 100 kHz: second phase 256 x 1.6 / 2.56 = 160 periods, total 416 periods = 4.16 ms; V_a = V_ref gives 512 periods = 5.12 ms; V_a = 0 gives 256 = 2.56 ms',
      (N2_5, tot_5 / 100.0, adc_dual_slope(Frx('2.56'), 8, Frx('2.56'))[1] / 100.0, adc_dual_slope(0, 8, Frx('2.56'))[1] / 100.0), (160, 4.16, 5.12, 2.56))

# ====================================================================================== 11. comparison of the four ADCs
print('\n== 11. speed of the four ADCs (clock periods for n bits)')
rows = {}
for n in (4, 8, 10, 12):
    rows[n] = {'flash': 1, 'SAR': n, 'counter max': 2 ** n - 1, 'dual min': 2 ** n, 'dual max': 2 ** (n + 1)}
check('clock periods for n = 8: flash 1, SAR 8, counter up to 255, dual slope 256 to 512', rows[8], {'flash': 1, 'SAR': 8, 'counter max': 255, 'dual min': 256, 'dual max': 512})
check('for every n = 2 .. 20 the order of the worst cases is flash < SAR < counter < dual slope (the counter\'s maximum 2^n - 1 is below the dual slope\'s minimum 2^n)',
      all(1 < n < 2 ** n - 1 < 2 ** n for n in range(3, 21)), True)
speed_order = sorted(['dual-slope', 'counter', 'SAR', 'flash'], key=lambda k_: {'flash': 1, 'SAR': 10, 'counter': 2 ** 10 - 1, 'dual-slope': 2 ** 10}[k_])
q20_options = {'A': ['flash', 'SAR', 'counter', 'dual-slope'], 'B': ['SAR', 'flash', 'counter', 'dual-slope'], 'C': ['flash', 'dual-slope', 'SAR', 'counter'],
               'D': ['flash', 'counter', 'SAR', 'dual-slope']}
check('Q20: decreasing speed (increasing clock periods, n = 10) is flash, SAR, counter, dual slope: option A', [k for k, v in q20_options.items() if v == speed_order], ['A'])
computed[20] = 'A'
comparators = {'flash': 2 ** 10 - 1, 'SAR': 1, 'counter': 1, 'dual-slope': 1}
check('comparators needed for 10 bits: flash 1023, the other three one each; DACs: SAR and counter one, flash none, dual slope none (it integrates instead)', tuple(comparators.values()), (1023, 1, 1, 1))

# ====================================================================================== 12. the two past-year DAC questions and the practice problems
print('\n== 12. past-year DAC questions (2020 Q20, 2021 Q20) and the practice problems')
v20a = dac_ideal(0x13A, 10, 10, 'A')
v20b = dac_ideal(0x13A, 10, 10, 'B')
check('PYQ 2020 Q20: 13A hex = 314; calibrated 0 to 10 V: 314 x 10 / 1023 = 3.069 V (all-ones = 10 V) or 314 x 10 / 1024 = 3.066 V (reference 10 V); both lie in the key range 3.050 to 3.080',
      (0x13A, round(float(v20a), 3), round(float(v20b), 3), 3.05 <= float(v20a) <= 3.08 and 3.05 <= float(v20b) <= 3.08), (314, 3.069, 3.066, True))
v21a = dac_ideal(0b10010110, 8, Frx('7.68'), 'A')
v21b = dac_ideal(0b10010110, 8, Frx('7.68'), 'B')
check('PYQ 2021 Q20: 10010110 = 150; 7.68 V: 150 x 7.68 / 255 = 4.5176 V or 150 x 7.68 / 256 = 4.5 V exactly; both round to 4.5 (the key reads 4.5 to 4.5)',
      (0b10010110, round(float(v21a), 4), float(v21b), round(float(v21a), 1), round(float(v21b), 1)), (150, 4.5176, 4.5, 4.5, 4.5))
check('PYQ 2021 Q20: 7.68 V is 256 x 0.03 V, so the question was written with the step 7.68 / 256 = 30 mV in mind (the all-ones code is then 7.65 V)', (Frx('7.68') / 256, 255 * Frx('7.68') / 256),
      (Fr(3, 100), Frx('7.65')))
# P2: 3 bits, 4 k 8 k 16 k, Rf = 4 k, V_Ref = 4 V
vo2 = {c: weighted_dac(bits_of(c, 3), 4, 4, 4) for c in (0b011, 0b111)}
check('P2: 3 bits, 4 k / 8 k / 16 k, Rf = 4 k, V_Ref = 4 V: step 4 x 1 / 4 = 1 V; code 011 gives -3 V; code 111 gives -7 V; Rf = 2 k halves the step to 0.5 V',
      (vo2[0b011], vo2[0b111], weighted_dac(bits_of(0b001, 3), 4, 2, 4)), (Fr(-3), Fr(-7), Fr(-1, 2)))
# P3: 5 bits, current mode, R = 12 k, Rf = 18 k, V_Ref = 3.2 V
V3, legs3, term3, iout3, itot3 = r2r_current_mode(bits_of(0b11000, 5), Frx('3.2'), 12)
check('P3: 5 bits, R = 12 k, Rf = 18 k, V_Ref = 3.2 V, code 11000 = 24: V_o = -1.5 x 3.2 x 24 / 32 = -3.6 V; the step is 0.15 V; code 11111 gives -4.65 V',
      (-Fr(18) * iout3, Fr(18) * r2r_current_mode(bits_of(1, 5), Frx('3.2'), 12)[3], -Fr(18) * r2r_current_mode(bits_of(31, 5), Frx('3.2'), 12)[3]),
      (Frx('-3.6'), Frx('0.15'), Frx('-4.65')))
check('P3: the current drawn from V_Ref is 3.2 V / 12 kOhm = 0.2667 mA (the same for every code)', (round(float(itot3), 4), round(float(Frx('3.2') / 12), 4)), (0.2667, 0.2667))
# ====================================================================================== 13. numbers quoted in the note that have no question of their own
print('\n== 13. further numbers of the note, the practice problems and the five quantiser / PCM questions of the communications papers')
# section 1: the 8-bit DAC with 5 V, code 100
check('note §1.1: 8 bits, 5 V, code 100: convention A gives 100 x 5 / 255 = 1.9608 V, convention B gives 100 x 5 / 256 = 1.9531 V',
      (round(float(dac_ideal(100, 8, 5, 'A')), 4), round(float(dac_ideal(100, 8, 5, 'B')), 4)), (1.9608, 1.9531))
check('note §1.1: the steps with 5 V: 8 bits 19.608 mV and 19.531 mV; 4 bits 333.33 mV and 312.5 mV',
      (round(float(step(5, 8, 'A')) * 1000, 3), round(float(step(5, 8, 'B')) * 1000, 3), round(float(step(5, 4, 'A')) * 1000, 2), round(float(step(5, 4, 'B')) * 1000, 1)),
      (19.608, 19.531, 333.33, 312.5))
check('note §1.1: the gap 2^n / (2^n - 1) - 1 in per cent: 3, 4, 6, 8, 10 bits -> 14.3, 6.7, 1.6, 0.39, 0.098',
      tuple(round(100 / (2 ** n - 1), s_) for n, s_ in ((3, 1), (4, 1), (6, 1), (8, 2), (10, 3))), (14.3, 6.7, 1.6, 0.39, 0.098))
check('note §2: a 12-bit DAC with V_FS = 4.095 V has the step 1 mV, so the ideal full-scale error is 0.5 mV', (step(Frx('4.095'), 12, 'A') * 1000, step(Frx('4.095'), 12, 'A') * 500), (Fr(1), Fr(1, 2)))
# section 2: a smaller signal
q12 = float(np.mean([sqnr_amp(12, 0.125, r, p) for r, p in zip(rs.uniform(0.01, 0.49, 6), rs.uniform(0, 6.28, 6))]))
close('note §2: a 12-bit quantiser with a sine of a QUARTER of the full-scale amplitude: 74.00 - 12.04 = 61.96 dB by the rule', 6.02 * 12 + 1.76 + 20 * math.log10(0.25), 61.9, 0.07)
inside('        and measured', q12, 61.8, 62.0)
q40 = float(np.mean([sqnr_amp(10, 0.005, r, p) for r, p in zip(rs.uniform(0.01, 0.49, 6), rs.uniform(0, 6.28, 6))]))
rule40 = 6.02 * 10 + 1.76 - 40
check('note §2: a 10-bit quantiser with a sine 40 dB below full scale: the amplitude is 0.005 x 1024 = 5.12 steps', 0.005 * 2 ** 10, 5.12)
inside('        and the measured SQNR is about 0.7 dB BELOW the rule (21.96 dB): deviation', q40 - rule40, -0.85, -0.6)
check('note §2: forgetting the 1.76 in ENOB: 70 / 6.02 = 11.63 instead of (70 - 1.76) / 6.02 = 11.34', (round(70 / 6.02, 2), round((70 - 1.76) / 6.02, 2)), (11.63, 11.34))
# section 3 and 4: DAC comparisons
w4 = weighted_dac([0, 0, 0, 1], 5, 5, 10)
c4 = -Fr(5) * r2r_current_mode([0, 0, 0, 1], 5, 10)[3]
check('note §4.3: same R = 10 k, R_f = 5 k, V_Ref = 5 V, n = 4: the weighted DAC step is 0.3125 V and the current-mode ladder step is 0.15625 V: twice as large',
      (-w4, -c4, w4 / c4), (Fr(5, 16), Fr(5, 32), 2))
# the reference current of the voltage-mode ladder: sum over the bits that are 1 of (V_Ref - V_node) / 2R
cur_v = []
for code in range(16):
    Vn = r2r_voltage_mode(bits_of(code, 4), 10, 1)             # node 0 = LSB node
    cur_v.append(sum((Fr(10) - Vn[k]) / 2 for k in range(4) if (code >> k) & 1))
check('note §4.2: the current drawn from V_Ref by the voltage-mode ladder CHANGES with the code: 9 different values for the 16 codes of 4 bits (V_Ref = 10 V, R = 1: 0 for the code 0, 425/128 for 1111)',
      (len(set(cur_v)), cur_v[0], cur_v[15]), (9, 0, Fr(425, 128)))
check('note §4.4: the ladder has 2n resistors of two values: n - 1 of R and n + 1 of 2R (the termination included): n = 4 -> 3 + 5 = 8', ((4 - 1), (4 + 1), (4 - 1) + (4 + 1)), (3, 5, 8))
# section 5: a binary weighted DAC is monotonic iff every weight exceeds the sum of the lower weights
rr5 = random.Random(5)
bad5 = 0
for _ in range(300):
    ww = [Fr(rr5.randint(2, 40), 8) for _ in range(4)]
    lv5 = dac_levels(ww)
    mono = all(lv5[k + 1] > lv5[k] for k in range(15))
    rule5 = all(ww[k] > sum(ww[:k]) for k in range(4))
    if mono != rule5:
        bad5 += 1
check('note §5 and §14: a 4-bit binary-weighted DAC is monotonic exactly when every weight is larger than the sum of the lower weights (300 random weight sets)', bad5, 0)
# section 7: the counter ADC figure
check('note §7 (figure 12): 4 bits, V_R = 16 V (step 1 V): 6.3 V stops at count 7 (error +0.7 V), 12.6 V at count 13 (error +0.4 V)',
      (adc_counter(Frx('6.3'), 4, 16, 'B'), adc_counter(Frx('12.6'), 4, 16, 'B'), Frx('7') - Frx('6.3'), Frx('13') - Frx('12.6')), ((7, 7), (13, 13), Frx('0.7'), Frx('0.4')))
# section 9: the bubble of figure 14
bub = [1, 1, 1, 0, 1, 0, 0]
check('note §9 (figure 14): the thermometer code C1 .. C7 = 1110100 for an input between 1.5 V and 2.0 V (true code 3): priority encoder 5 = 101 (error +2), count of ones 4 = 100 (error +1)',
      (priority_encode(bub), format(priority_encode(bub), '03b'), sum(bub), format(sum(bub), '03b'), adc_flash(Frx('1.75'), 3, 4)[1]), (5, '101', 4, '100', 3))
# section 10: the second input of figure 15
check('note §10 (figure 15): 4 bits, V_ref = 5 V: V_a = 1.25 V gives N2 = 4 (total 20); V_a = 2.5 V gives N2 = 8 (total 24)', (adc_dual_slope(Frx('1.25'), 4, 5), adc_dual_slope(Frx('2.5'), 4, 5)), ((4, 20), (8, 24)))
# section 11: n = 10
check('note §11: 10 bits: flash 1, SAR 10, counter up to 1023, dual slope 1024 to 2048 clock periods', (1, 10, 2 ** 10 - 1, 2 ** 10, 2 ** 11), (1, 10, 1023, 1024, 2048))
# the wrong options of 2020 Q36, as read in the note
check('note §12.2: the wrong options of 2020 Q36: (A) = (V_T, -V_T) forgets the signal; (B) = (V_m, -V_m) forgets the threshold; (D) = (V_m, -V_m - V_T) has the sign slip at the bottom',
      ((3, -3), (10, -10), (10, -10 - 3)), (q36_options['A'], q36_options['B'], q36_options['D']))
check('note §12.4: 61.96 / 6.02 = 10.29 (forgetting the 1.76 still rounds to 10 there)', round(61.96 / 6.02, 2), 10.29)
check('note §12.5: a half-LSB reading of 2023 Q62 would be 13 ln 2 = 9.01 us, outside the key 8.30 to 8.34', (round(13 * math.log(2), 2), not (8.30 <= 13 * math.log(2) <= 8.34)), (9.01, True))
check('note §12.6: forgetting the 1.76 in 2024 Q46: 50 / 6.02 = 8.31, which also rounds to 8', (round(50 / 6.02, 2), round(50 / 6.02)), (8.31, 8))
check('note §12.7: the slips in 2025 Q35: dividing by 2^n gives 125 mV; adding the two weights (3 steps) gives 750 mV', (float(Fr(2, 16) * 1000), float(3 * Fr(2, 8) * 1000)), (125.0, 750.0))
check('note §12.8: options B and D of 2025 Q44 read as 10 bits x 500 kHz (the input frequency) = 5 Mbps', 10 * 0.5, 5.0)
# practice problems
check('P2 (c): the largest current drawn by the 4 k / 8 k / 16 k weighted DAC with V_Ref = 4 V is 4 x (1/4 + 1/8 + 1/16) mA = 1.75 mA', float(weighted_current(7, 3, 4, 4000) * 1000), 1.75)
code_c, clk_c = adc_counter(Frx('3.77'), 6, Frx('6.4'), 'B')
check('P4: the counter ADC with the same 3.77 V, step 0.1 V: it counts on to 38 (3.8 V) after 38 periods, one code ABOVE the SAR result 37 (100101)', (code_c, clk_c, code_c - code4), (38, 38, 1))
check('P4: the SAR ADC always needs 6 periods; the six DAC levels are 3.2, 4.8, 4.0, 3.6, 3.8, 3.7 V', ([float(l) for _t, l, _k in tr4], len(tr4)), ([3.2, 4.8, 4.0, 3.6, 3.8, 3.7], 6))
check('P5: the dual-slope count does not change when the clock is changed from 100 kHz to 200 kHz (160); the times halve', (adc_dual_slope(Frx('1.6'), 8, Frx('2.56'), tclk=Fr(1, 2))[0], 416 / 100.0 / 2), (160, 2.08))
check('P6: half an LSB of a 4.096 V, 12-bit range is 0.5 mV, and the 2 uV droop is 250 times smaller', (4.096 / 4096 / 2 * 1000, round(0.5e-3 / 2e-6)), (0.5, 250))

# ---------------------------------------------------------------------------------- the five quantiser and PCM questions of the communications papers
f_hi = 600 + 15
rate19 = 8 * 1.2 * 2 * f_hi / 1000.0
check('PYQ 2019 Q46: highest frequency 600 + 15 = 615 kHz; Nyquist rate 1230 kHz; sampled at 1.2 x that = 1476 kHz; 256 levels need 8 bits: 8 x 1.476 = 11.808 Mbps',
      (f_hi, 2 * f_hi, round(1.2 * 2 * f_hi, 1), math.ceil(math.log2(256)), round(rate19, 3)), (615, 1230, 1476.0, 8, 11.808))
inside('PYQ 2019 Q46: inside the key 11.80 to 11.82 (the answer to two decimals is 11.81)', round(rate19, 2), 11.80, 11.82)
bitrate23 = 8 * 1.25 * 2 * 4.0
snr23 = 10 ** (26 / 10)
B23 = bitrate23 / math.log2(1 + snr23)
check('PYQ 2021 Q23: sampling rate 1.25 x 8 = 10 kHz, 8 bits: 80 kbit/s; 26 dB = 398.1; B = 80 / log2(399.1) = 9.26 kHz', (bitrate23, round(snr23, 1), round(math.log2(1 + snr23), 2), round(B23, 2)), (80.0, 398.1, 8.64, 9.26))
inside('PYQ 2021 Q23: inside the key 9.24 to 9.28', B23, 9.24, 9.28)
fs52 = 2 * 5e3
bits52 = int(50e3 // fs52)
delta52 = Fr(2, 2 ** bits52)
sqnr52 = Fr(1, 100) / (delta52 ** 2 / 12)
check('PYQ 2021 Q52: sampling at 10 kHz and 50 kbit/s allow 5 bits per sample: 32 levels, step 2/32 = 1/16 V; noise = step^2 / 12; signal power 0.1^2 = 0.01: ratio 30.72 (14.87 dB)',
      (bits52, delta52, sqnr52, round(db(float(sqnr52)), 2)), (5, Fr(1, 16), Fr(768, 25), 14.87))
inside('PYQ 2021 Q52: the linear ratio 30.72 lies inside the key 30.00 to 34.00 (the value in dB would not)', float(sqnr52), 30.0, 34.0)
check('PYQ 2021 Q52: and 14.87 is outside the key range, so the key is the linear ratio', 30.0 <= db(float(sqnr52)) <= 34.0, False)
# 2022 Q64: f(x) rises linearly from 0 at -2 to h at 0, is h on (0, 1], zero elsewhere
h22 = Fr(1, 2)
area22 = h22 * 2 / 2 + h22 * 1
check('PYQ 2022 Q64: reading the figure: area = h x 2 / 2 + h x 1 = 2h = 1, so h = 1/2', (area22, 2 * h22), (Fr(1), Fr(1)))
# exact centroids
mass_pos = h22 * 1
mean_pos = (h22 * Fr(1, 2)) / mass_pos
mass_neg = h22 * 2 / 2
# integral of x f(x) over (-2, 0), f = h (x + 2) / 2  ->  h/2 * [x^3/3 + x^2] from -2 to 0
int_neg = (h22 / 2) * (Fr(0) - (Fr(-8, 3) + 4))
mean_neg = int_neg / mass_neg
check('PYQ 2022 Q64: the best level of a region is its centroid: alpha* = E[x | x > 0] = 1/2 and beta* = E[x | x <= 0] = -2/3; the difference is 7/6 = 1.17',
      (mean_pos, mean_neg, mean_pos - mean_neg, round(float(mean_pos - mean_neg), 2)), (Fr(1, 2), Fr(-2, 3), Fr(7, 6), 1.17))
inside('PYQ 2022 Q64: inside the key 1.15 to 1.18', float(mean_pos - mean_neg), 1.15, 1.18)
# independent numerical search for the minimum of the mean-square error over (alpha, beta)
xs22 = np.linspace(-2, 1, 600001)
fx22 = np.where(xs22 <= 0, 0.25 * (xs22 + 2), 0.5)
dx22 = xs22[1] - xs22[0]


def mse22(a, b):
    return float(np.sum(np.where(xs22 > 0, (xs22 - a) ** 2, (xs22 - b) ** 2) * fx22) * dx22)


best22 = min(((mse22(a, b), a, b) for a in np.arange(0.40, 0.601, 0.01) for b in np.arange(-0.75, -0.58, 0.01)))
close('PYQ 2022 Q64: a numerical search over (alpha, beta) finds the minimum near alpha = 0.50 and beta = -0.67 (alpha - beta)', best22[1] - best22[2], 7 / 6, 0.021)

# ====================================================================================== the markdown file
here = os.path.dirname(os.path.abspath(__file__))
qpath = os.path.join(here, '..', 'DE11_Conceptual_Questions.md')
print('\n== the 20 computed answers')
for q_ in range(1, 21):
    assert q_ in computed and computed[q_] is not None, f'Q{q_} has no computed answer'
    print(f'      Q{q_:<2} computed {computed[q_]!r}')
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


computed_n = {q: (normalise(v) if isinstance(v, str) else v) for q, v in computed.items()}
key_norm = {q: normalise(key[q]) for q in range(1, 21)}
check('the answer key of DE11_Conceptual_Questions.md has 20 rows', sorted(key), list(range(1, 21)))
bad = [q for q in range(1, 21) if not agrees(key_norm[q], computed_n[q])]
assert not bad, f'key rows that disagree with the computed answers: {[(q, key[q], computed[q]) for q in bad]}'
print('ok  every answer in the key agrees with the answer computed above (NAT: the computed value lies inside the stated range)')
solution_answers = [normalise(a_.rstrip('.')) for a_ in re.findall(r'\*\*Answer: ([^*]+?)\*\*', qtext)]
check('the document has 20 "Answer:" lines', len(solution_answers), 20)
bad = [q for q in range(1, 21) if (solution_answers[q - 1][0] if isinstance(solution_answers[q - 1], tuple) else solution_answers[q - 1]) !=
       (key_norm[q][0] if isinstance(key_norm[q], tuple) else key_norm[q])]
assert not bad, f'solutions whose Answer line differs from the key: {bad}'
print('ok  the "Answer:" line of each of the 20 solutions equals the answer key')
kinds = re.findall(r'^### Q(\d+) · (NAT|MCQ|MSQ)', qtext, flags=re.M)
assert [int(n_) for n_, _k in kinds] == list(range(1, 21)), kinds
for n_, k_ in kinds:
    isnat = isinstance(key_norm[int(n_)], tuple)
    assert (k_ == 'NAT') == isnat, f'Q{n_} is a {k_} question but its key entry is {key[int(n_)]!r}'
    if k_ == 'MCQ':
        assert len(key_norm[int(n_)]) == 1, f'Q{n_} is an MCQ with the key {key[int(n_)]!r}'
print('ok  the type of every question (NAT / MCQ / MSQ) fits its key entry:', {t_: sum(1 for _n, k_ in kinds if k_ == t_) for t_ in ('NAT', 'MCQ', 'MSQ')})

print('\nall DE11 checks passed')
