"""Models of data converters for Day 11 (exact rational arithmetic wherever it is cheap).

Two conventions for the size of one step (the LSB) are in use, and the note and the past-year questions need both:
    'A'  the all-ones code gives the full-scale value V_FS            ->  step = V_FS / (2^n - 1)      (Gate-O-Pedia, "calibrated over the full range")
    'B'  V_R is the reference and the all-ones code is one step short  ->  step = V_R / 2^n              (the usual ADC convention)
Every converter below takes the convention as an argument.

Circuits (weighted-resistor DAC, R-2R ladders) are solved by Kirchhoff's current law with an exact linear solver, not by the textbook formula, so
that the formulas of the note are CHECKED and not assumed.
"""
import math
from fractions import Fraction as Fr


def Frx(x):
    """exact Fraction from an int, a Fraction or a decimal string / float (floats are read through their short decimal form)"""
    if isinstance(x, Fr):
        return x
    if isinstance(x, int):
        return Fr(x)
    return Fr(str(x))


def step(vfs, n, conv):
    vfs = Frx(vfs)
    return vfs / (2 ** n - 1) if conv == 'A' else vfs / 2 ** n


def dac_ideal(code, n, vfs, conv):
    """output of an ideal unipolar DAC"""
    return code * step(vfs, n, conv)


def adc_floor(va, n, vfs, conv):
    """ideal truncating ADC: the largest code whose DAC level does not exceed the input (this is what a SAR converter gives)"""
    va = Frx(va)
    c = math.floor(va / step(vfs, n, conv))
    return min(max(c, 0), 2 ** n - 1)


def adc_flash(va, n, vref):
    """flash converter of Gate-O-Pedia Fig. 6.9: a string of 2^n equal resistors gives the thresholds k vref / 2^n (k = 1 .. 2^n - 1); every
    comparator whose threshold is below the input is on (a thermometer code); the priority encoder gives the number of the highest one that is on"""
    va, vref = Frx(va), Frx(vref)
    therm = [1 if va >= vref * k / 2 ** n else 0 for k in range(1, 2 ** n)]
    return therm, priority_encode(therm)


def priority_encode(therm):
    """highest active comparator (1-based) = the output code; 0 if none is on"""
    code = 0
    for k, t in enumerate(therm, start=1):
        if t:
            code = k
    return code


def adc_counter(va, n, vfs, conv):
    """counter (ramp) ADC: the counter counts up from 0 and drives a DAC; it stops when the DAC level reaches the input.  Returns (code, clock cycles)."""
    va = Frx(va)
    code = 0
    while dac_ideal(code, n, vfs, conv) < va and code < 2 ** n - 1:
        code += 1
    return code, code


def adc_sar(va, n, vfs, conv):
    """successive-approximation ADC: from the MSB down, set the trial bit and keep it if the DAC level does not exceed the input.  Returns (code, trials)"""
    va = Frx(va)
    code = 0
    trials = []
    for k in range(n - 1, -1, -1):
        trial = code | (1 << k)
        level = dac_ideal(trial, n, vfs, conv)
        keep = level <= va
        trials.append((trial, level, keep))
        if keep:
            code = trial
    return code, trials


def adc_dual_slope(va, n, vref, R=Fr(1), C=Fr(1), tclk=Fr(1)):
    """dual-slope ADC, exact: phase 1 integrates the input for 2^n clock periods; phase 2 integrates -vref until the integrator output is back at 0.
    Returns (count of phase 2, total clock periods)."""
    va, vref, R, C, tclk = Frx(va), Frx(vref), Frx(R), Frx(C), Frx(tclk)
    t1 = 2 ** n * tclk
    v = -va * t1 / (R * C)
    k = 0
    while v < 0:
        v += vref * tclk / (R * C)
        k += 1
    return k, 2 ** n + k


# ------------------------------------------------------------------------------------------------------------------------- exact linear solver
def solve(A, b):
    """solve A x = b exactly (Fractions) by Gauss-Jordan elimination"""
    n = len(A)
    M = [[Frx(v) for v in row] + [Frx(bb)] for row, bb in zip(A, b)]
    for c in range(n):
        p = next(r for r in range(c, n) if M[r][c] != 0)
        M[c], M[p] = M[p], M[c]
        pv = M[c][c]
        M[c] = [v / pv for v in M[c]]
        for r in range(n):
            if r != c and M[r][c] != 0:
                f = M[r][c]
                M[r] = [a - f * bb for a, bb in zip(M[r], M[c])]
    return [M[r][n] for r in range(n)]


def weighted_dac(bits, vref, rf, R, n=None):
    """inverting summing amplifier with resistors R_i = R 2^(n-1-i) for bit i (bit n-1 is the MSB, R_MSB = R); ideal op-amp, so the summing node is at 0 V.
    KCL at the summing node: sum_i b_i vref / R_i + vo / rf = 0."""
    n = len(bits) if n is None else n
    vref, rf, R = Frx(vref), Frx(rf), Frx(R)
    current = sum(Fr(b) * vref / (R * 2 ** (n - 1 - i)) for i, b in enumerate(reversed(bits)))
    return -rf * current


def r2r_voltage_mode(bits, vref, R=Fr(1), rload=None):
    """voltage-mode R-2R ladder (Gate-O-Pedia Fig. 6.4): node k (k = 0 .. n-1, bit k) has a leg of 2R to vref (bit = 1) or to ground (bit = 0); neighbouring
    nodes are joined by R; node 0 has one more 2R to ground (the termination); the output is node n-1, the MSB node, optionally loaded by rload to ground.
    Returns the list of node voltages V_0 .. V_(n-1)."""
    n = len(bits)
    vref, R = Frx(vref), Frx(R)
    g_leg, g_r = 1 / (2 * R), 1 / R
    A = [[Fr(0)] * n for _ in range(n)]
    b = [Fr(0)] * n
    for k in range(n):
        bit = list(reversed(bits))[k]
        A[k][k] += g_leg
        b[k] += g_leg * vref * bit
        if k == 0:
            A[k][k] += g_leg                      # the termination
        if k > 0:
            A[k][k] += g_r
            A[k][k - 1] -= g_r
        if k < n - 1:
            A[k][k] += g_r
            A[k][k + 1] -= g_r
        if k == n - 1 and rload is not None:
            A[k][k] += 1 / Frx(rload)
    return solve(A, b)


def r2r_current_mode(bits, vref, R=Fr(1)):
    """current-mode R-2R ladder (Gate-O-Pedia Fig. 6.6): the reference is applied to the MSB node, every 2R leg ends at 0 V (ground or the virtual ground
    of the op-amp, whichever the bit selects), node 0 has the extra 2R termination.  Returns (node voltages, leg currents, current into the summing node,
    total current drawn from the reference)."""
    n = len(bits)
    vref, R = Frx(vref), Frx(R)
    g_leg, g_r = 1 / (2 * R), 1 / R
    m = n - 1                                      # unknown nodes 0 .. n-2; node n-1 is the reference
    A = [[Fr(0)] * m for _ in range(m)]
    b = [Fr(0)] * m
    for k in range(m):
        A[k][k] += g_leg + (g_leg if k == 0 else 0)
        if k > 0:
            A[k][k] += g_r
            A[k][k - 1] -= g_r
        A[k][k] += g_r
        if k + 1 < m:
            A[k][k + 1] -= g_r
        else:
            b[k] += g_r * vref
    V = solve(A, b) + [vref] if m else [vref]
    legs = [v * g_leg for v in V]
    termination = V[0] * g_leg
    i_out = sum(Fr(bt) * i for bt, i in zip(reversed(bits), legs))
    i_total = legs[n - 1] + (V[n - 1] - V[n - 2]) * g_r if n > 1 else legs[0] + termination
    return V, legs, termination, i_out, i_total


# ------------------------------------------------------------------------------------------------------------------------- DAC errors
def dac_levels(weights):
    """analog output (in units of the nominal LSB) of a binary-weighted DAC whose bit i has the weight weights[i]"""
    n = len(weights)
    out = []
    for code in range(2 ** n):
        out.append(sum(w for i, w in enumerate(weights) if (code >> i) & 1))
    return out


def dnl_inl(levels):
    """DNL(k) = (L(k+1) - L(k)) / LSB - 1 and INL(k) = L(k) - ideal(k), with the LSB and the line taken from the end points"""
    n_codes = len(levels)
    lsb = (levels[-1] - levels[0]) / (n_codes - 1)
    dnl = [(levels[k + 1] - levels[k]) / lsb - 1 for k in range(n_codes - 1)]
    inl = [(levels[k] - levels[0]) / lsb - k for k in range(n_codes)]
    return dnl, inl


# ------------------------------------------------------------------------------------------------------------------------- quantisation noise
def sqnr_midrise_sine(n, nsamp=1 << 18, ratio=0.1234567891234, phase=0.3, amp=1.0):
    """measured signal-to-quantisation-noise ratio (dB) of a sine of amplitude amp x V/2 (amp = 1: full scale) through an n-bit uniform mid-rise quantiser"""
    import numpy as np
    t = np.arange(nsamp)
    x = 0.5 * amp * np.sin(2 * np.pi * ratio * t + phase)      # range V = 1
    d = 1.0 / 2 ** n
    q = (np.floor(x / d) + 0.5) * d
    q = np.clip(q, -0.5 + d / 2, 0.5 - d / 2)
    return 10 * math.log10(np.mean(x ** 2) / np.mean((x - q) ** 2))


def sqnr_midrise_uniform(n, nsamp=1 << 20, seed=1):
    """the same for an input that is uniformly distributed over the whole range"""
    import numpy as np
    rng = np.random.default_rng(seed)
    x = rng.uniform(-0.5, 0.5, nsamp)
    d = 1.0 / 2 ** n
    q = np.clip((np.floor(x / d) + 0.5) * d, -0.5 + d / 2, 0.5 - d / 2)
    return 10 * math.log10(np.mean(x ** 2) / np.mean((x - q) ** 2))


def db(ratio):
    return 10 * math.log10(ratio)
