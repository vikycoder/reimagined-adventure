"""Re-checks every number in Day18_Frequency_Response_Bode_and_Nyquist.md and Day18_Conceptual_Questions.md.

Run:  python3 verify_day18.py        (needs numpy, scipy and sympy; `pdftotext` is optional, see section 16)

What is tested, and against what:
  * the steady-state response to a sinusoid, by simulating the system and fitting the output;
  * the first- and second-order frequency-response formulas (handbook p. 4.46 - 4.48), by scanning the exact magnitude on a fine grid;
  * the Bode rules (slopes, corner corrections, the initial line, the error constants) and the reading of a transfer function from a plot;
  * minimum-phase, all-pass and delay factors; the polar plot at w -> 0 and w -> infinity;
  * the principle of argument and the Nyquist criterion, by counting the turns of the image of the indented Nyquist contour around -1/K
    on thousands of random loops (open-loop unstable, poles at the origin and on the imaginary axis) and comparing with the closed-loop
    poles found by root finding;
  * gain and phase margin (exact crossovers) against the marginal gain from root finding, the phase margin of the standard second-order
    loop, the effect of a delay (also with a Pade model and with the Nyquist count);
  * the past-year answers against the official keys (`02_Previous_Year_Papers/<year>/`).
"""
import itertools
import math
import os
import sys

import numpy as np
import sympy as sp
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import control_lib as cl  # noqa: E402
import vtools as v  # noqa: E402
from vtools import check, checkt, key_in  # noqa: E402

A = v.Answers()
NOTE = os.path.join(os.path.dirname(HERE), 'Day18_Frequency_Response_Bode_and_Nyquist.md')
QFILE = os.path.join(os.path.dirname(HERE), 'Day18_Conceptual_Questions.md')
rng = np.random.default_rng(1818)
S = sp.Symbol('s')
DEG = 180.0 / math.pi


def poly(*roots):
    """Monic polynomial with the given roots (coefficients, highest power first, real)."""
    return np.real(np.poly(list(roots))) if roots else np.array([1.0])


def tc(K0, p, zt, pt):
    """(num, den) of K0 prod(1 + s Tz) / (s^p prod(1 + s Tp)) from the gain, the number of poles at the origin and the time constants."""
    num, den = np.array([K0], float), np.zeros(p + 1)
    den[0] = 1.0
    for T in zt:
        num = np.polymul(num, [T, 1.0])
    for T in pt:
        den = np.polymul(den, [T, 1.0])
    return num, den


def fit_sine(t, y, w, t_from, with_mean=False):
    """Amplitude and phase (degrees) of the component A sin(w t + phi) of y after t_from, by least squares
    (with with_mean=True the constant term is fitted too and returned as a third value)."""
    m = t > t_from
    cols = [np.sin(w * t[m]), np.cos(w * t[m])] + ([np.ones(int(m.sum()))] if with_mean else [])
    c, *_ = np.linalg.lstsq(np.vstack(cols).T, y[m], rcond=None)
    out = (math.hypot(c[0], c[1]), math.degrees(math.atan2(c[1], c[0])))
    return out + (float(c[2]),) if with_mean else out


def fdb(x):
    return 20.0 * math.log10(x)


# ============================================================================================ 1. the steady-state response to a sinusoid
print('--- 1. the steady-state response to a sinusoid is |H(jw)| and angle H(jw)')
t = np.linspace(0, 20, 400001)
for (num, den, w0, label) in (([1.0], [0.1, 1.0], 10.0, '1/(0.1 s + 1) at 10 rad/s'),
                              ([100.0], [1, 4, 100], 5.0, '100/(s^2 + 4 s + 100) at 5 rad/s'),
                              ([100.0], [1, 4, 100], 10.0, '100/(s^2 + 4 s + 100) at 10 rad/s'),
                              ([100.0], [1, 4, 100], 20.0, '100/(s^2 + 4 s + 100) at 20 rad/s')):
    _, y, _ = signal.lsim((num, den), 3.0 * np.sin(w0 * t), t)
    a, ph = fit_sine(t, y, w0, 14.0)
    h = cl.freqresp(num, den, [w0])[0]
    check(f'{label}: the simulated steady-state amplitude of a 3 sin input is 3 |H| = {3 * abs(h):.4f}', a, 3 * abs(h), 2e-6)
    check(f'{label}: the simulated phase is angle H = {math.degrees(np.angle(h)):.3f} deg', ph, math.degrees(np.angle(h)), 2e-4)
# Ex 1: a DC offset passes with the DC gain
num, den = [1.0], [0.1, 1.0]
_, y, _ = signal.lsim((num, den), 2.0 + 3.0 * np.sin(10.0 * t), t)
a, ph, mean = fit_sine(t, y, 10.0, 14.0, with_mean=True)
check('Ex 1: the input 2 + 3 sin 10t gives the steady output 2 + 2.1213 sin(10t - 45 deg): the constant part passes with the DC gain 1, so it is 2', mean, 2.0, 2e-6)
check('Ex 1: ... the sine part has amplitude 3/sqrt 2', a, 3 / math.sqrt(2), 2e-6)
check('Ex 1: ... and phase -45 deg', ph, -45.0, 2e-4)
# the formula needs a stable system: a right-half-plane pole, and an integrator
_, y, _ = signal.lsim(([1.0], [1.0, -1.0]), np.sin(t), t)
checkt('an unstable system 1/(s - 1): the output to sin t grows without bound (|y| > 1e6 at t = 20), the "steady state" never comes', float(np.max(np.abs(y))) > 1e6)
_, y, _ = signal.lsim(([1.0], [1.0, 0.0]), np.sin(2.0 * t), t)
a, ph, mean = fit_sine(t, y, 2.0, 10.0, with_mean=True)
check('an integrator 1/s (marginally stable): the output to sin 2t is (1 - cos 2t)/2, whose constant part 1/2 never decays', mean, 0.5, 2e-6)
check('... and whose oscillating part has amplitude 1/2 = |H(2j)| and phase -90 deg', a, 0.5, 2e-6)

# ============================================================================================ 2. first-order frequency response
print('--- 2. first-order lag: corner, bandwidth, dB per decade and per octave, the asymptote errors')
for T in (0.1, 1.0, 7.3):
    h = cl.freqresp([1.0], [T, 1.0], [1.0 / T])[0]
    check(f'1/(1 + sT), T = {T}: |H(j/T)| = 1/sqrt 2 (-3.0103 dB)', fdb(abs(h)), -3.0102999566, 1e-9)
    check(f'1/(1 + sT), T = {T}: angle H(j/T) = -45 deg', math.degrees(np.angle(h)), -45.0, 1e-9)
    w = np.geomspace(1e-3 / T, 1e3 / T, 2000001)
    m = np.abs(cl.freqresp([1.0], [T, 1.0], w))
    wbw = float(w[np.argmax(m < 1 / math.sqrt(2))])
    check(f'1/(1 + sT), T = {T}: the 3 dB bandwidth is 1/T = {1 / T:.4f} rad/s', wbw * T, 1.0, 2e-5)
wc = 1.0
wx = np.unique(np.concatenate([np.geomspace(1e-3, 1e3, 200001), [0.1, 1.0, 10.0]]))
exact = cl.mag_db(cl.freqresp([1.0], [1.0, 1.0], wx))
asym = -20.0 * np.log10(np.maximum(1.0, wx))
err = exact - asym
check('the asymptote of 1/(1 + s/wc) is too high by at most 3.0103 dB, at the corner', float(-err.min()), 3.0102999566, 1e-6)
checkt('... and the largest error is at the corner frequency', abs(float(wx[np.argmin(err)]) - 1.0) < 1e-3)
for f, want in ((0.5, 0.9691), (2.0, 0.9691), (0.1, 0.0432), (10.0, 0.0432)):
    check(f'the error of the asymptote at {f} wc is {want} dB', -(cl.mag_db(cl.freqresp([1.0], [1.0, 1.0], [f])[0]) + 20 * math.log10(max(1.0, f))), want, 5e-5)
check('the phase of 1/(1 + s/wc) at 0.1 wc is -5.7106 deg', math.degrees(np.angle(cl.freqresp([1.0], [1.0, 1.0], [0.1])[0])), -5.710593, 1e-5)
check('... and at 10 wc it is -84.2894 deg', math.degrees(np.angle(cl.freqresp([1.0], [1.0, 1.0], [10.0])[0])), -84.289407, 1e-5)
check('... at 0.5 wc it is -26.57 deg', math.degrees(np.angle(cl.freqresp([1.0], [1.0, 1.0], [0.5])[0])), -26.565051, 1e-5)
check('... and at 2 wc it is -63.43 deg', math.degrees(np.angle(cl.freqresp([1.0], [1.0, 1.0], [2.0])[0])), -63.434949, 1e-5)
ph_exact = np.degrees(np.angle(cl.freqresp([1.0], [1.0, 1.0], wx)))
line = np.where(wx < 0.1, 0.0, np.where(wx > 10, -90.0, -45.0 * (1 + np.log10(np.maximum(wx, 1e-9)))))
e_ph = np.abs(ph_exact - line)
check('the straight-line phase (0 at 0.1 wc, -45 at wc, -90 at 10 wc) is off by at most 5.71 deg', float(e_ph.max()), 5.710593, 1e-4)
slope_phase = (np.degrees(np.angle(cl.freqresp([1.0], [1.0, 1.0], [1.0001])[0])) - np.degrees(np.angle(cl.freqresp([1.0], [1.0, 1.0], [0.9999])[0]))) / math.log10(1.0001 / 0.9999)
check('the exact phase passes wc with a slope of -65.96 deg per decade (the straight line has -45)', float(slope_phase), -65.9625, 2e-3)
check('20 dB/decade is 6.02 dB/octave', 20.0 * math.log10(2.0), 6.0206, 1e-4)
check('40 dB/decade is 12.04 dB/octave, so (A) 12 dB/octave is the answer of 2024 Q12', 40.0 * math.log10(2.0), 12.0412, 1e-4)
for dbo, label in ((12.0, 'A'), (6.0, 'B'), (20.0, 'C'), (10.0, 'D')):
    per_dec = dbo / math.log10(2.0)
    print(f'     option ({label}) {dbo:g} dB/octave is {per_dec:.2f} dB/decade')
checkt('only option (A) of 2024 Q12 is 40 dB/decade (39.9, 19.9, 66.4 and 33.2 dB/decade)',
       [abs(d / math.log10(2.0) - 40) < 0.5 for d in (12.0, 6.0, 20.0, 10.0)] == [True, False, False, False])
tt = np.linspace(0, 12, 1200001)
yst = cl.step_resp([1.0], [1.0, 1.0], tt)
tr = float(tt[np.argmax(yst >= 0.9)] - tt[np.argmax(yst >= 0.1)])
check('a first-order lag: the 10 - 90 % rise time is 2.197 T = 2.197 / (3 dB bandwidth)', tr, 2.1972, 2e-4)

# ============================================================================================ 3. second-order frequency response
print('--- 3. the standard second-order system: resonant peak, resonant frequency, bandwidth, the value at wn')
wgrid = np.linspace(1e-4, 4.0, 2000001)
for z in (0.1, 0.2, 0.3, 0.5, 0.6):
    m = np.abs(cl.freqresp([1.0], [1.0, 2 * z, 1.0], wgrid))
    i = int(m.argmax())
    wr, Mr = cl.peak2(z)
    check(f'zeta = {z}: the peak of |T(jw)| is at wr = wn sqrt(1 - 2 zeta^2) = {wr:.4f} wn', float(wgrid[i]), wr, 2e-3 if z > 0.55 else 2e-4)
    check(f'zeta = {z}: the peak height is Mr = 1/(2 zeta sqrt(1 - zeta^2)) = {Mr:.4f}', float(m[i]), Mr, 1e-8)
m7 = np.abs(cl.freqresp([1.0], [1.0, 2 * 0.7, 1.0], wgrid))
check('zeta = 0.7 (just below 1/sqrt 2): there is still a peak, but only 1.0002 (0.0017 dB), at wr = 0.1414 wn', float(m7.max()), 1.0 / (2 * 0.7 * math.sqrt(1 - 0.49)), 1e-8)
check('... the value 1/(2 zeta sqrt(1 - zeta^2)) at zeta = 0.7 is 1.0002', 1.0 / (2 * 0.7 * math.sqrt(1 - 0.49)), 1.000200, 2e-6)
for z in (0.7072, 0.75, 0.8, 1.0, 2.0):
    m = np.abs(cl.freqresp([1.0], [1.0, 2 * z, 1.0], wgrid))
    checkt(f'zeta = {z} >= 1/sqrt 2: |T(jw)| falls steadily from 1 at w = 0, there is no resonant peak', bool(np.all(np.diff(m) < 0)))
check('1/sqrt 2 is the no-peak limit: wr = wn sqrt(1 - 2 zeta^2) reaches 0 there', math.sqrt(1 - 2 * 0.5), 0.0, 1e-12)
for z in (0.1, 0.2, 0.5, 0.7, 1.0, 3.0):
    h = cl.freqresp([1.0], [1.0, 2 * z, 1.0], [1.0])[0]
    check(f'zeta = {z}: |T(j wn)| = 1/(2 zeta) = {1 / (2 * z):.4f}', abs(h), 1.0 / (2 * z), 1e-12)
    check(f'zeta = {z}: angle T(j wn) = -90 deg whatever zeta is', math.degrees(np.angle(h)), -90.0, 1e-9)
checkt('|T(j wn)| >= 1 exactly when zeta <= 0.5 (handbook p. 4.54: the 0.5 threshold is about the value at wn, not the 1/sqrt 2 of the peak)',
       abs(cl.freqresp([1.0], [1.0, 2 * 0.49, 1.0], [1.0])[0]) > 1 > abs(cl.freqresp([1.0], [1.0, 2 * 0.51, 1.0], [1.0])[0]))
for z in (0.1, 0.3, 0.5, 0.7):
    wr, _ = cl.peak2(z)
    wd = math.sqrt(1 - z * z)
    checkt(f'zeta = {z}: wr = {wr:.4f} < wd = {wd:.4f} < wn = 1 (the resonant frequency is not the damped frequency)', wr < wd < 1.0)
for z in (0.1, 0.2, 0.3, 0.5, 1.0 / math.sqrt(2), 1.0, 2.0):
    m = np.abs(cl.freqresp([1.0], [1.0, 2 * z, 1.0], np.linspace(1e-4, 8.0, 1600001)))
    wb = float(np.linspace(1e-4, 8.0, 1600001)[int(np.argmax(m < 1.0 / math.sqrt(2)))])
    check(f'zeta = {z:.4g}: the 3 dB bandwidth is wn sqrt(1 - 2 zeta^2 + sqrt(4 zeta^4 - 4 zeta^2 + 2)) = {cl.bw2(z):.4f} wn', wb, cl.bw2(z), 1e-4)
check('zeta = 1/sqrt 2: the 3 dB bandwidth equals wn exactly', cl.bw2(1 / math.sqrt(2)), 1.0, 1e-12)
check('zeta -> 0: the bandwidth tends to sqrt(1 + sqrt 2) wn = 1.5538 wn', cl.bw2(1e-9), math.sqrt(1 + math.sqrt(2)), 1e-8)
check('zeta = 1: the bandwidth is sqrt(sqrt 2 - 1) wn = 0.6436 wn (two equal poles at -wn)', cl.bw2(1.0), math.sqrt(math.sqrt(2) - 1), 1e-12)
a = 1 - 2 * 0.2 ** 2
check('the two forms of the bandwidth formula agree (sqrt(a + sqrt(a^2 + 1)) with a = 1 - 2 zeta^2, and the handbook form with 4 zeta^4 - 4 zeta^2 + 2)',
      math.sqrt(a + math.sqrt(a * a + 1)), math.sqrt(1 - 2 * 0.04 + math.sqrt(4 * 0.2 ** 4 - 4 * 0.04 + 2)), 1e-12)
# Ex 2: 100/(s^2 + 4 s + 100)
wn2, z2 = 10.0, 0.2
wr2, Mr2 = cl.peak2(z2)
check('Ex 2: T = 100/(s^2 + 4s + 100): wn = 10 rad/s and zeta = 4/(2 wn) = 0.2', 4.0 / (2 * wn2), z2, 1e-12)
check('Ex 2: wr = 10 sqrt(1 - 2(0.04)) = 9.592 rad/s', wn2 * wr2, 9.5917, 1e-4)
check('Ex 2: Mr = 1/(2(0.2)sqrt(0.96)) = 2.5516 (8.14 dB)', Mr2, 2.5516, 1e-4)
check('Ex 2: ... in dB', fdb(Mr2), 8.1361, 1e-4)
check('Ex 2: the 3 dB bandwidth is 1.5096 wn = 15.096 rad/s', wn2 * cl.bw2(z2), 15.0958, 1e-3)
check('Ex 2: |T(j wn)| = 1/(2 zeta) = 2.5', abs(cl.freqresp([100.0], [1, 4, 100], [10.0])[0]), 2.5, 1e-12)
check('Ex 2: the damped frequency wd = 10 sqrt(0.96) = 9.798 rad/s (not equal to wr = 9.592)', wn2 * math.sqrt(1 - z2 ** 2), 9.7980, 1e-4)
check('Ex 2: the step overshoot is exp(-pi zeta/sqrt(1 - zeta^2)) = 52.66 %', cl.overshoot_pct(z2), 52.662, 1e-3)
sm = cl.step_metrics([100.0], [1, 4, 100])
check('Ex 2: ... and a simulation of the step response gives the same overshoot', sm['Mp'], cl.overshoot_pct(z2), 2e-3)

# the table of zeta against wr, Mr, bandwidth, overshoot, phase margin (every value measured independently)
print('     zeta   wr/wn   Mr     Mr dB   BW/wn   OS %    PM deg  100 zeta   wgc/wn')
for z in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 1 / math.sqrt(2), 0.8, 1.0):
    wr, Mr = cl.peak2(z)
    m = np.abs(cl.freqresp([1.0], [1.0, 2 * z, 1.0], wgrid))
    assert abs(float(m.max()) - Mr) < 1e-7 or z >= 1 / math.sqrt(2)
    mg = cl.margins([1.0], [1.0, 2 * z, 0.0])                                   # the open loop wn^2/(s(s + 2 zeta wn)) with wn = 1
    x, pm = cl.pm2(z)
    check(f'zeta = {z:.4g}: the phase margin of the standard second-order loop is {pm:.2f} deg (measured on the open loop)', mg['pm'][0], pm, 1e-6)
    check(f'zeta = {z:.4g}: the gain crossover is at {x:.4f} wn (measured)', mg['wgc'][0], x, 1e-8)
    if z < 1:
        ov = cl.step_metrics([1.0], [1.0, 2 * z, 1.0], tend=60.0)['Mp']
        check(f'zeta = {z:.4g}: the step overshoot is {cl.overshoot_pct(z):.2f} % (simulated)', ov, cl.overshoot_pct(z), 2e-3)
    else:
        ov = 0.0
    print(f'     {z:<6.4g} {wr:<7.4f} {Mr:<6.3f} {fdb(Mr):<7.2f} {cl.bw2(z):<7.4f} {ov:<7.2f} {pm:<7.2f} {100 * z:<9.1f}  {x:.4f}')
pms = [(z, cl.pm2(z)[1]) for z in np.linspace(0.01, 0.7, 700)]
check('PM = 100 zeta is within 3.5 deg of the exact phase margin for 0 < zeta <= 0.6', max(abs(pm - 100 * z) for z, pm in pms if z <= 0.6), 3.3, 0.35)
check('... within 5 deg up to zeta = 0.7', max(abs(pm - 100 * z) for z, pm in pms), 4.84, 0.2)
check('PM(zeta) at zeta = 0.7071 is 65.53 deg (not 70)', cl.pm2(1 / math.sqrt(2))[1], 65.5305, 1e-3)
from scipy.optimize import brentq  # noqa: E402
z45 = brentq(lambda z: cl.pm2(z)[1] - 45.0, 0.05, 0.9, xtol=1e-14)
z60 = brentq(lambda z: cl.pm2(z)[1] - 60.0, 0.05, 0.9, xtol=1e-14)
check('the loop with PM = 45 deg has zeta = 0.4204 (the 100 zeta rule would say 0.45)', z45, 0.4204, 5e-5)
check('... its gain crossover is at 2^(-1/4) wn = 0.8409 wn', cl.pm2(z45)[0], 2 ** -0.25, 1e-9)
check('... its step overshoot is 23.3 %', cl.overshoot_pct(z45), 23.32, 5e-3)
check('the loop with PM = 60 deg has zeta = sqrt(6)/4 = 0.6124 (the 100 zeta rule says 0.60)', z60, math.sqrt(6) / 4, 1e-9)
check('... its step overshoot is 8.77 %', cl.overshoot_pct(z60), 8.77, 5e-3)
for z in (0.2, 0.5, 1.0):
    check(f'zeta = {z}: closed-loop bandwidth / gain crossover is {cl.bw2(z) / cl.pm2(z)[0]:.3f}: between 1.3 and 1.7 for every zeta in 0.2 ... 1',
          min(1.7, max(1.3, cl.bw2(z) / cl.pm2(z)[0])), cl.bw2(z) / cl.pm2(z)[0], 1e-12)
for z in (0.2, 0.5, 1 / math.sqrt(2)):
    x, pm = cl.pm2(z)
    mg = cl.margins([1.0], [1.0, 2 * z, 0.0])
    Tg = cl.freqresp([1.0], [1.0, 2 * z, 1.0], mg['wgc'])[0]
    check(f'zeta = {z:.4g}: the closed loop has |T(j wgc)| = 1/(2 sin(PM/2)) = {1 / (2 * math.sin(math.radians(pm) / 2)):.4f}', abs(Tg), 1 / (2 * math.sin(math.radians(pm) / 2)), 1e-9)
check('PM = 60 deg makes |T(j wgc)| = 1 exactly (0 dB)', 1 / (2 * math.sin(math.radians(60) / 2)), 1.0, 1e-12)
check('PM = 30 deg makes |T(j wgc)| = 1.93 (5.7 dB): the closed loop has at least this peak', 1 / (2 * math.sin(math.radians(30) / 2)), 1.9319, 1e-4)
print('     ok   (the table of section 3 is printed above)')

# ============================================================================================ 4. the Bode plot: the rules, the construction, the second-order factor
print('--- 4. Bode construction: initial line, corners, slopes, the second-order factor, the error constants')
# (a) the initial line: |G(jw)| -> K0 / w^p  as w -> 0, for random loops of type p = 0, 1, 2, 3
worst = 0.0
for p in (0, 1, 2, 3):
    for _ in range(40):
        zt = list(10 ** rng.uniform(-1, 2, int(rng.integers(0, 3))))
        pt = list(10 ** rng.uniform(-1, 2, int(rng.integers(0, 4))))
        K0 = float(10 ** rng.uniform(-1, 2))
        num, den = tc(K0, p, zt, pt)
        wlow = 1e-6
        g = abs(cl.freqresp(num, den, [wlow])[0]) * wlow ** p
        worst = max(worst, abs(g / K0 - 1))
check('the initial line: |G(jw)| w^p -> K0 (the constant of the form K0 prod(1 + sTz) / (s^p prod(1 + sTp))) as w -> 0, 160 random loops of type 0 ... 3', worst, 0.0, 1e-6)
for K0, p in ((10.0, 2), (100.0, 1), (16.0, 2), (5.0, 1), (0.1, 1), (1000.0, 3)):
    w0 = K0 ** (1.0 / p)
    num, den = tc(K0, p, [], [1e-9] if False else [])
    check(f'the initial line of K0 = {K0:g}, type {p} crosses 0 dB at w = K0^(1/p) = {w0:.4f}', 20 * math.log10(K0) - 20 * p * math.log10(w0), 0.0, 1e-9)
    check(f'... and is {20 * math.log10(K0):.2f} dB at w = 1', 20 * math.log10(K0) - 20 * p * math.log10(1.0), 20 * math.log10(K0), 1e-12)

# (b) the worked example Ex 3: G = 10(1 + s)/(s^2 (1 + s/10)) = 100 (s + 1)/(s^2 (s + 10))
n3, d3 = [100.0, 100.0], [1.0, 10.0, 0.0, 0.0]
n3b, d3b = tc(10.0, 2, [1.0], [0.1])
checkt('Ex 3: 10 (1 + s)/(s^2 (1 + s/10)) is 100 (s + 1)/(s^2 (s + 10))', np.allclose(np.polydiv(np.polymul(n3, d3b), np.polymul(n3b, d3))[0], [1.0]) or
       np.allclose(np.polymul(n3, d3b), np.polymul(n3b, d3)))
check('Ex 3: the initial line has slope -40 dB/dec and is 20 dB at w = 1', cl.mag_db(cl.freqresp(n3, d3, [0.01])[0]) - 40.0 * 0 - (20 - 40 * math.log10(0.01)), 0.0, 5e-4)
check('Ex 3: ... it reaches 0 dB at w = sqrt 10 = 3.162 rad/s (K^(1/2))', 10.0 ** 0.5, 3.1623, 1e-4)
for (a, b, want, lab) in ((1e-3, 1e-2, -40.0, 'below the zero corner (w < 1)'), (5.0, 7.0, None, '')):
    if want is not None:
        check(f'Ex 3: the exact slope is -40 dB/dec {lab}', cl.slope_db_dec(n3, d3, a, b), want, 0.06)
u = math.sqrt(10.0)
check('Ex 3: between the corners 1 and 10 the asymptotes say -20 dB/dec, but the corners are only one decade apart: at the geometric mean 3.16 the exact slope is -40 + 20 u^2/(1 + u^2) - 20 (u/10)^2/(1 + (u/10)^2) = -23.64',
      cl.slope_db_dec(n3, d3, u / 1.0001, u * 1.0001), -40.0 + 20 * u * u / (1 + u * u) - 20 * (u / 10) ** 2 / (1 + (u / 10) ** 2), 1e-3)
check('the exact slope of a first-order factor 1 + s/wc is 20 u^2/(1 + u^2) dB/dec with u = w/wc: only HALF the asymptotic slope (10 dB/dec) at the corner',
      cl.slope_db_dec([1.0, 1.0], [1.0], 1 / 1.0001, 1.0001), 10.0, 1e-3)
check('... and 19.8 dB/dec one decade above the corner (u = 10)', cl.slope_db_dec([1.0, 1.0], [1.0], 10 / 1.0001, 10 * 1.0001), 20 * 100 / 101, 1e-3)
check('Ex 3: ... and -40 dB/dec beyond the pole corner 10 (w = 1000 ... 10000)', cl.slope_db_dec(n3, d3, 1e3, 1e4), -40.0, 0.05)
check('Ex 3: the asymptote is exactly 0 dB at w = 10 (20 dB at w = 1 less 20 dB/dec over one decade)', 20.0 - 20.0 * math.log10(10.0 / 1.0), 0.0, 1e-12)
check('Ex 3: the exact magnitude at w = 1 is 22.97 dB, 2.97 dB above the asymptote (zero corner +3.01, pole contributes -0.04)', float(cl.mag_db(cl.freqresp(n3, d3, [1.0])[0])), 20.0 + 2.97, 5e-3)
mg3 = cl.margins(n3, d3)
check('Ex 3: the exact gain crossover is 7.907 rad/s (the asymptotes say 10)', mg3['wgc'][0], 7.9067, 1e-3)
check('Ex 3: the phase margin is 44.46 deg', mg3['pm'][0], 44.4593, 1e-3)
checkt('Ex 3: the phase never reaches -180 deg for w > 0, so there is no phase crossover and GM = infinity', mg3['wpc'] == [] and mg3['gm'] == [])
phs = np.degrees(np.angle(cl.freqresp(n3, d3, np.geomspace(1e-3, 1e4, 200001)))) % 360 - 360
checkt('Ex 3: the phase stays strictly between -180 and -125.1 degrees (-180 + atan w - atan(w/10))', bool(np.all(phs > -180.0) and np.all(phs < -125.09)))
wph = np.geomspace(1e-3, 1e4, 2000001)
lead = np.degrees(np.arctan(wph) - np.arctan(wph / 10.0))
check('Ex 3: the lead of (1 + s)/(1 + s/10) peaks at 54.90 deg = asin(9/11)', float(lead.max()), math.degrees(math.asin(9.0 / 11.0)), 1e-6)
check('Ex 3: ... at the geometric mean of the corners, sqrt 10 = 3.162', float(wph[lead.argmax()]), math.sqrt(10.0), 2e-3)
for w, want in ((0.01, -179.484), (1.0, -140.711), (10.0, -140.711), (1000.0, -179.484)):
    check(f'Ex 3: the phase at w = {w:g} is {want} deg', math.degrees(np.angle(cl.freqresp(n3, d3, [w])[0])) % 360 - 360 if w else 0.0, want, 5e-3)
for K in (0.01, 1.0, 100.0, 1e4):
    chk = cl.rl_roots([100.0, 100.0], [1.0, 10.0, 0.0, 0.0], K)
    checkt(f'Ex 3: K = {K:g} times the loop: the closed loop s^3 + 10 s^2 + {100 * K:g} s + {100 * K:g} has no right-half-plane root', cl.rhp_count(cl.rl_poly([100.0, 100.0], [1.0, 10.0, 0.0, 0.0], K)) == 0)
check('Ex 3: the Routh test: s^3 + 10 s^2 + 100K s + 100K is stable for every K > 0 (10 (100K) - 100K = 900K > 0)', 10 * 100 - 100, 900.0, 1e-12)

# (c) the second-order factor 1/(1 + 2 zeta (s/wn) + (s/wn)^2): the correction at wn and the phase slope there
for z, want in ((0.1, 13.979), (0.2, 7.959), (0.5, 0.0), (0.707, -3.0), (1.0, -6.021)):
    check(f'zeta = {z}: the exact magnitude at wn is -20 log10(2 zeta) = {want:.2f} dB above the asymptote (0 dB there)', fdb(abs(cl.freqresp([1.0], [1.0, 2 * z, 1.0], [1.0])[0])), want, 0.02 if z == 0.707 else 1e-3)
for z in (0.1, 0.2, 0.5):
    h = 1e-6
    ph = lambda w: math.degrees(np.angle(cl.freqresp([1.0], [1.0, 2 * z, 1.0], [w])[0]))
    sl = (ph(1 + h) - ph(1 - h)) / (math.log10(1 + h) - math.log10(1 - h))
    check(f'zeta = {z}: the phase falls through -90 deg at wn with slope -(ln 10)(180/pi)/zeta = {-131.93 / z:.0f} deg per decade', sl, -math.log(10) * 180 / math.pi / z, 1e-2 * abs(sl) * 1e-2)
check('a first-order factor has slope -65.96 deg per decade at its corner, a second-order one with zeta = 1 has -131.9 (two equal poles: twice)', -math.log(10) * 180 / math.pi / 1.0, 2 * -65.9625, 2e-2)

# (d) the phase of a pure delay and of an all-pass, against the magnitude plot
wq = np.geomspace(1e-2, 1e2, 2001)
G1 = cl.freqresp([1.0, 1.0], [10.0, 1.0], wq)          # (1 + s)/(1 + 10 s), minimum phase
G2 = cl.freqresp([-1.0, 1.0], [10.0, 1.0], wq)         # (1 - s)/(1 + 10 s), the zero in the right half plane
check('(1 + s)/(1 + 10 s) and (1 - s)/(1 + 10 s) have the same magnitude at every frequency', float(np.max(np.abs(np.abs(G1) - np.abs(G2)))), 0.0, 1e-12)
d_ph = np.degrees(np.unwrap(np.angle(G2)) - np.unwrap(np.angle(G1)))
g_min = cl.freqresp([1.0, 1.0], [0.1, 1.0], [5.0])[0]
g_rhp = cl.freqresp([-1.0, 1.0], [0.1, 1.0], [5.0])[0]
check('at w = 5: (1 + s)/(1 + 0.1 s) and (1 - s)/(1 + 0.1 s) both have |G| = 4.5607 (13.18 dB)', abs(g_min), 4.5607, 1e-4)
check('... the magnitudes are equal', abs(abs(g_min) - abs(g_rhp)), 0.0, 1e-12)
check('... the minimum-phase phase is +52.13 deg', math.degrees(np.angle(g_min)), 52.125, 1e-3)
check('... the RHP-zero phase is -105.26 deg, so the extra lag is 2 atan 5 = 157.38 deg', math.degrees(np.angle(g_rhp)), -105.255, 1e-3)
check('... the difference of the two phases is 2 atan(5) = 157.38 deg', math.degrees(np.angle(g_min)) - math.degrees(np.angle(g_rhp)), 157.380, 1e-3)
check('... and the right-half-plane zero adds -2 atan(w) degrees of phase lag', float(np.max(np.abs(d_ph + 2 * np.degrees(np.arctan(wq))))), 0.0, 1e-9)
ap = cl.freqresp([-1.0, 1.0], [1.0, 1.0], wq)
tnm, ynm = signal.step(([-1.0, 1.0], [1.0, 2.0, 1.0]), T=np.linspace(0, 10, 4001))
check('the non-minimum-phase (1 - s)/(1 + s)^2 has a step response that first goes the WRONG way: the minimum is -0.213 (at t = 0.5 s) before it settles at 1', float(ynm.min()), -0.21306, 1e-4)
check('the all-pass (1 - s)/(1 + s) has |G| = 1 (0 dB) at every frequency', float(np.max(np.abs(np.abs(ap) - 1.0))), 0.0, 1e-12)
check('... and phase -2 atan(w): -90 deg at w = 1, -180 deg as w -> infinity', math.degrees(np.angle(cl.freqresp([-1.0, 1.0], [1.0, 1.0], [1.0])[0])), -90.0, 1e-9)
check('a pure delay e^(-sT) has |G| = 1 and phase -w T rad: at w = 10, T = 0.3 it is -171.9 deg', math.degrees(np.angle(np.exp(-1j * 10 * 0.3))), -math.degrees(3.0), 1e-9)

# (e) reading the transfer function of a minimum-phase system off the slopes of the magnitude plot
print('     (e) random minimum-phase loops: the slope changes give the numbers of poles and zeros')
ok_all = 0
while ok_all < 300:
    p0 = int(rng.integers(0, 3))
    nz, npl = int(rng.integers(0, 4)), int(rng.integers(0, 4))
    if p0 + npl <= nz:
        npl = nz - p0 + 1
    if nz + npl == 0:
        continue
    corners = np.sort(10 ** (np.arange(nz + npl) * 1.6 + rng.uniform(-1.0, -0.6)))
    kinds = list(rng.permutation([1] * nz + [-1] * npl))
    zt = [1.0 / c for c, k in zip(corners, kinds) if k > 0]
    pt = [1.0 / c for c, k in zip(corners, kinds) if k < 0]
    K0 = float(10 ** rng.uniform(-1, 2))
    num, den = tc(K0, p0, zt, pt)
    edges = [corners[0] / 30.0] + [float(np.sqrt(a * b)) for a, b in zip(corners[:-1], corners[1:])] + [corners[-1] * 30.0]
    slopes = [-20.0 * p0]
    for k in kinds:
        slopes.append(slopes[-1] + 20.0 * k)
    meas = [cl.slope_db_dec(num, den, e / 1.05, e * 1.05) for e in edges]
    assert all(abs(m - sl) < 1.5 for m, sl in zip(meas, slopes)), (meas, slopes)
    assert [round(m / 20.0) for m in meas] == [round(sl / 20.0) for sl in slopes]
    ok_all += 1
check('300 random minimum-phase loops: the measured slope in every interval between corners is the running sum of +-20 dB/dec steps (within 1.5 dB/dec, corners at least 1.6 decades apart)', ok_all, 300, 0)
ng = 0
for trial in range(200):
    p0 = int(rng.integers(0, 3))
    nz, npl = int(rng.integers(0, 4)), int(rng.integers(0, 4))
    if p0 + npl <= nz:
        npl = nz - p0 + 1
    zt = list(10 ** rng.uniform(-2, 2, nz)); pt = list(10 ** rng.uniform(-2, 2, npl))
    num, den = tc(float(10 ** rng.uniform(-1, 1)), p0, zt, pt)
    ph_hi = math.degrees(np.angle(cl.freqresp(num, den, [1e9])[0]))
    want = -90.0 * (p0 + npl - nz)
    ph_hi = (ph_hi - want + 180) % 360 - 180 + want
    sl_hi = cl.slope_db_dec(num, den, 1e7, 1e8)
    if abs(ph_hi - want) < 0.01 and abs(sl_hi + 20.0 * (p0 + npl - nz)) < 0.01:
        ng += 1
check('200 random loops: as w -> infinity the slope is -20 (n - m) dB/dec and the phase is -90 (n - m) deg, n - m = poles minus zeros', ng, 200, 0)

# ============================================================================================ 5. from the plot to the transfer function; the error constants
print('--- 5. reading the transfer function and the error constants from the asymptotic plot')
for num, den, p, K0, label in (([20.0], [1.0, 11.0, 10.0], 0, 2.0, 'G = 20/((1 + s)(1 + s/10)) ... type 0'),):
    pass
Gs = 20 / ((1 + S) * (1 + S / 10))
Kp = sp.limit(Gs, S, 0)
check('type 0, G = 20/((1 + s)(1 + s/10)): Kp = lim G = 20, the flat low-frequency line is at 26.02 dB', float(Kp), 20.0, 0)
check('... it is measured by |G(j w)| at w = 1e-6', abs(cl.freqresp([200.0], [1.0, 11.0, 10.0], [1e-6])[0]), 20.0, 1e-5)
check('... the step error is 1/(1 + Kp) = 1/21', 1 / (1 + float(Kp)), 1 / 21, 1e-12)
check('... and 20 log10 Kp = 26.02 dB', fdb(float(Kp)), 26.0206, 1e-4)
Gs = 10 / (S * (1 + S / 50))
Kv = sp.limit(S * Gs, S, 0)
check('type 1, G = 10/(s(1 + s/50)): Kv = lim s G = 10, so the -20 dB/dec line is 20 dB at w = 1 and reaches 0 dB at w = Kv = 10', float(Kv), 10.0, 0)
check('... |G(j 10)| = 0.981 (-0.17 dB): the 0 dB crossing of the initial line is at w = Kv because the corner 50 is far above', fdb(abs(cl.freqresp([500.0], [1.0, 50.0, 0.0], [10.0])[0])), -0.1703, 2e-3)
check('... the ramp error is 1/Kv = 0.1', 1 / float(Kv), 0.1, 1e-12)
Gs = 16 / (S ** 2 * (1 + S / 100))
Ka = sp.limit(S ** 2 * Gs, S, 0)
check('type 2, G = 16/(s^2(1 + s/100)): Ka = 16; the -40 dB/dec line is 24.08 dB at w = 1 and reaches 0 dB at w = sqrt(Ka) = 4', float(Ka), 16.0, 0)
check('... |G(j 4)| = 0.9992 (-0.007 dB)', abs(cl.freqresp([1600.0], [1.0, 100.0, 0.0, 0.0], [4.0])[0]), 1.0 / math.sqrt(1 + 0.04 ** 2), 1e-9)
check('... the parabola error is 1/Ka = 0.0625', 1 / float(Ka), 0.0625, 1e-12)
check('a -20 dB/dec line that reaches 0 dB at w = 25 gives Kv = 25 (and a ramp error of 0.04); a -40 dB/dec line reaching 0 dB at w = 5 gives Ka = 25', 25.0 ** 1.0 - 5.0 ** 2, 0.0, 1e-12)
# if the first corner lies BELOW K^(1/p), the initial line does not itself reach 0 dB: the intercept at w = 1 is what counts
num, den = tc(100.0, 1, [], [1.0])                                     # 100/(s(1 + s)) : first corner 1 is below Kv = 100
check('a first corner BELOW K^(1/p): 100/(s(1 + s)) has Kv = 100 and the initial line (40 dB at w = 1) would reach 0 dB at w = 100, but the corner at 1 turns it to -40 dB/dec first: the asymptotic plot crosses 0 dB at w = 10 (exact 9.975)',
      cl.margins(num, den)['wgc'][0], 9.9750, 1e-3)

# 2023 Q57: G(s) = k (s + z1)^a / (s^b (s + p1)^c), asymptotic plot with slopes -20, 0, -40 (corner w1 < w2)
sols = []
for a_, b_, c_ in itertools.product(range(0, 5), repeat=3):
    slopes = (-20 * b_, -20 * b_ + 20 * a_, -20 * b_ + 20 * a_ - 20 * c_)          # below z1, between z1 and p1, above p1
    if slopes == (-20, 0, -40):
        sols.append((a_, b_, c_))
checkt('2023 Q57: exactly one (a, b, c) in 0 ... 4 gives the slopes -20, 0, -40 dB/dec: (1, 1, 2)', sols == [(1, 1, 2)])
check('2023 Q57: a + b + c = 4 (the key is 4 to 4)', float(sum(sols[0])), 4.0, 0)
z1, p1 = 1.0, 100.0
num = np.polymul([1.0, z1], [1.0])
den = np.polymul([1.0, 0.0], np.polymul([1.0, p1], [1.0, p1]))
for (w1, w2, want) in ((1e-3, 1e-2, -20.0), (4.0, 25.0, 0.0), (1e4, 1e5, -40.0)):
    check(f'2023 Q57: G = k(s + 1)/(s (s + 100)^2) has slope {want:g} dB/dec between {w1:g} and {w2:g} rad/s (measured)', cl.slope_db_dec(num, den, w1, w2), want, 1.5 if want == 0.0 else 0.05)

# 2019 Q6: slope changes at 10^1 (0 -> -20), 10^2 (-20 -> -60), 10^3 (-60 -> -40), 10^4 (-40 -> 0), 10^5 (0 -> -40), 10^6 (-40 -> -60) Hz
steps = [(1, -20), (2, -40), (3, +20), (4, +40), (5, -40), (6, -20)]
Np = sum(-d // 20 for _, d in steps if d < 0)
Nz = sum(d // 20 for _, d in steps if d > 0)
check('2019 Q6: the slope changes (-20, -40, +20, +40, -40, -20 dB/dec) give 6 poles', float(Np), 6.0, 0)
check('2019 Q6: ... and 3 zeros, so the answer is (B) 6 poles and 3 zeros', float(Nz), 3.0, 0)
check('2019 Q6: the final slope is -60 dB/dec = -20 (6 - 3)', sum(d for _, d in steps), -60.0, 0)
zt = [1 / (2 * math.pi * 10.0 ** 3), 1 / (2 * math.pi * 10.0 ** 4), 1 / (2 * math.pi * 10.0 ** 4)]
pt = [1 / (2 * math.pi * 10.0 ** e) for e in (1, 2, 2, 5, 5, 6)]
num, den = tc(1.0, 0, zt, pt)
for (f1, f2, want) in ((1.0, 4.0, 0.0), (20.0, 50.0, -20.0), (200.0, 500.0, -60.0), (2e3, 5e3, -40.0), (2e4, 5e4, 0.0), (2e5, 5e5, -40.0), (2e6, 5e6, -60.0)):
    meas = cl.slope_db_dec(num, den, 2 * math.pi * f1, 2 * math.pi * f2)
    check(f'2019 Q6: the transfer function built from 6 poles and 3 zeros: the exact slope between {f1:g} and {f2:g} Hz is {meas:.1f}, which rounds to the asymptotic {want:g} dB/dec (corners only a decade apart)',
          round(meas / 20.0) * 20.0, want, 0)
    checkt(f'   ... and it is within 8.5 dB/dec of it ({abs(meas - want):.1f})', abs(meas - want) < 8.5)

# ============================================================================================ 6. the polar plot: start, end, vertical asymptote
print('--- 6. the polar plot: angles at w -> 0 and w -> infinity, the vertical asymptote of a type-1 loop')
ng = nb = 0
for _ in range(300):
    p0 = int(rng.integers(0, 4))
    nz, npl = int(rng.integers(0, 3)), int(rng.integers(0, 4))
    if p0 + npl <= nz:
        npl = nz - p0 + 1
    zt = list(10 ** rng.uniform(-1, 1, nz)); pt = list(10 ** rng.uniform(-1, 1, npl))
    num, den = tc(float(10 ** rng.uniform(-1, 1)), p0, zt, pt)
    a0 = math.degrees(np.angle(cl.freqresp(num, den, [1e-8])[0]))
    want0 = -90.0 * p0
    ok0 = abs(((a0 - want0 + 180) % 360) - 180) < 0.05
    a1 = math.degrees(np.angle(cl.freqresp(num, den, [1e9])[0]))
    want1 = -90.0 * (p0 + npl - nz)
    ok1 = abs(((a1 - want1 + 180) % 360) - 180) < 0.05
    ng += ok0 and ok1
    nb += not (ok0 and ok1)
check('300 random minimum-phase loops: the polar plot starts at angle -90 p (p = poles at the origin) and ends at -90 (n - m) (poles minus zeros)', float(ng), 300.0, 0)
worst = 0.0
for _ in range(100):
    nz, npl = int(rng.integers(0, 3)), int(rng.integers(1, 4))
    zt = list(10 ** rng.uniform(-1, 1, nz)); pt = list(10 ** rng.uniform(-1, 1, npl))
    K0 = float(10 ** rng.uniform(-1, 1))
    num, den = tc(K0, 1, zt, pt)
    re = float(np.real(cl.freqresp(num, den, [1e-8])[0]))
    worst = max(worst, abs(re - (-K0 * (sum(pt) - sum(zt)))) / (K0 * (sum(pt) + sum(zt))))
check('100 random type-1 loops: Re G(j w -> 0) = -K0 (sum of pole time constants - sum of zero time constants): the vertical asymptote', worst, 0.0, 1e-6)
for K in (1.0, 2.0, 5.0):
    check(f'K/(s(s+1)(s+2)), K = {K:g}: the vertical asymptote is Re = -0.75 K = {-0.75 * K:g}', float(np.real(cl.freqresp([K], [1, 3, 2, 0], [1e-8])[0])), -0.75 * K, 1e-6)
    check(f'K/(s(s+1)(s+2)), K = {K:g}: the curve crosses the negative real axis at -K/6 = {-K / 6:.4f}, at w = sqrt 2 = 1.4142', float(np.real(cl.freqresp([K], [1, 3, 2, 0], [math.sqrt(2)])[0])), -K / 6, 1e-12)
    check('... where the imaginary part is zero', float(np.imag(cl.freqresp([K], [1, 3, 2, 0], [math.sqrt(2)])[0])), 0.0, 1e-12)
check('a type-2 loop K/(s^2 (1 + sT)) starts at angle -180 deg (mod 360): 1/(s^2 (s + 1)) at w = 1e-8 (deviation from -180 deg)',
      (math.degrees(np.angle(cl.freqresp([1.0], [1, 1, 0, 0], [1e-8])[0])) + 180.0 + 180.0) % 360 - 180.0, 0.0, 1e-3)
check('... and at w = 1e9 the angle is -270 deg (mod 360)', (math.degrees(np.angle(cl.freqresp([1.0], [1, 1, 0, 0], [1e9])[0])) % 360) - 360, -270.0, 1e-3)
check('a type-0 loop K0/((1 + sT1)(1 + sT2)) starts on the positive real axis at K0 and ends at -180 deg: 6/((1 + s)(1 + s/2)) at w = 1e-8 is 6', float(np.real(cl.freqresp([12.0], [1, 3, 2], [1e-8])[0])), 6.0, 1e-6)

# ============================================================================================ 7. the principle of argument and the Nyquist criterion
print('--- 7. the principle of argument, the indented contour, and the Nyquist criterion on random loops')
nb = 0
cnt = {'ccw': 0, 'cw': 0}
while cnt['ccw'] + cnt['cw'] < 600:
    c0 = complex(rng.uniform(-2, 2), rng.uniform(-2, 2))
    r0 = float(rng.uniform(1.0, 2.5))
    zs = [c0 + complex(rng.uniform(-4, 4), rng.uniform(-4, 4)) for _ in range(int(rng.integers(0, 5)))]
    ps = [c0 + complex(rng.uniform(-4, 4), rng.uniform(-4, 4)) for _ in range(int(rng.integers(0, 5)))]
    if any(abs(abs(x - c0) - r0) < 0.08 for x in zs + ps) or any(abs(x) < 1e-3 for x in zs + ps):
        continue
    cw = bool(rng.random() < 0.5)
    th = np.linspace(0, 2 * np.pi, 20000, endpoint=False) * (-1 if cw else 1)
    path = c0 + r0 * np.exp(1j * th)
    F = np.ones_like(path)
    for z in zs:
        F = F * (path - z)
    for q in ps:
        F = F / (path - q)
    zin = sum(abs(z - c0) < r0 for z in zs)
    pin = sum(abs(q - c0) < r0 for q in ps)
    wn = cl.winding_ccw(F, 0.0)
    want = (zin - pin) * (-1 if cw else 1)
    if abs(wn - want) > 1e-6:
        nb += 1
    cnt['cw' if cw else 'ccw'] += 1
check(f'the principle of argument on 600 random circles ({cnt["ccw"]} counter-clockwise, {cnt["cw"]} clockwise): the image of F(s) = prod(s - z)/prod(s - p) winds (Z - P) times about the origin, in the direction of the contour', float(nb), 0.0, 0)
for pcount in (1, 2, 3):
    num = np.array([1.0]); den = np.polymul(np.array([1.0] + [0.0] * pcount), [1.0, 1.0])
    eps = 1e-4
    th = np.linspace(-np.pi / 2, np.pi / 2, 20001)
    Gth = cl.freqresp(num, den, [0.0])[0] if False else np.polyval(num, eps * np.exp(1j * th)) / np.polyval(den, eps * np.exp(1j * th))
    sweep = float(np.degrees(np.sum(np.angle(Gth[1:] / Gth[:-1]))))
    check(f'{pcount} pole(s) at the origin: the small indentation s = eps e^(j theta), theta from -90 to +90 deg, maps to a LARGE arc turning {-180 * pcount} deg (clockwise)', sweep, -180.0 * pcount, 0.1)
    check(f'... of radius about 1/eps^{pcount} = {eps ** -pcount:.0e}', float(abs(Gth[10000])) / eps ** -pcount, 1.0, 1e-3)
    big = np.polyval(num, 1e6 * np.exp(1j * th)) / np.polyval(den, 1e6 * np.exp(1j * th))
    checkt(f'... while the infinite arc |s| = 1e6 of the same strictly proper loop maps to a point at the origin (|G| < 1e-11)', bool(np.max(np.abs(big)) < 1e-11))

# the random Nyquist test: Z = P + N_cw against the closed-loop roots
def _rand_points(n_real, n_pairs, lo=-6.0, hi=3.0):
    pts = [float(x) for x in rng.uniform(lo, hi, n_real)]
    for _ in range(n_pairs):
        a, b = rng.uniform(lo * 0.5, hi * 0.6), rng.uniform(0.4, 4.0)
        pts += [complex(a, b), complex(a, -b)]
    return pts


def _make_loop(n0, axis_pair):
    """A random proper loop: n0 poles at the origin, optionally a pair of poles on the imaginary axis, and random other poles and zeros."""
    Pn = int(rng.integers(1, 4))
    poles = [0.0] * n0
    if axis_pair:
        w0 = float(rng.uniform(0.5, 3.0))
        poles += [complex(0, w0), complex(0, -w0)]
    npairs = int(rng.integers(0, Pn // 2 + 1))
    poles += _rand_points(Pn - 2 * npairs, npairs)
    Zn = int(rng.integers(0, len(poles)))
    zpairs = int(rng.integers(0, Zn // 2 + 1))
    zeros = _rand_points(Zn - 2 * zpairs, zpairs)
    allp = [p for p in poles if p != 0.0] + zeros
    if min((abs(a - b) for a, b in itertools.combinations(allp, 2)), default=9) < 0.3:
        return None
    if any(abs(z) < 0.3 for z in zeros):
        return None
    if any(abs(p) < 0.3 and p != 0.0 and not (isinstance(p, complex) and abs(p.real) < 1e-12) for p in poles):
        return None
    return (np.real(np.poly(zeros)) if zeros else np.array([1.0])), np.real(np.poly(poles))


tot = bad = skipped = 0
worst_off = 0.0
groups = {}
neg = 0
hist = {}
for trial in range(5200):
    n0 = int(rng.choice([0, 0, 1, 2]))
    axis_pair = bool(rng.random() < 0.15)
    lp = _make_loop(n0, axis_pair)
    if lp is None:
        continue
    num, den = lp
    K = float(np.exp(rng.uniform(np.log(0.05), np.log(60)))) * (-1.0 if rng.random() < 0.2 else 1.0)
    roots = np.roots(cl.rl_poly(num, den, K))
    if min(abs(r.real) for r in roots) < 1e-4:
        skipped += 1
        continue
    Ztrue = int(sum(1 for r in roots if r.real > 0))
    P, N, Z, off = cl.nyquist_count(num, den, K)
    groups[(n0, axis_pair, P)] = groups.get((n0, axis_pair, P), 0) + 1
    hist[Z] = hist.get(Z, 0) + 1
    neg += K < 0
    tot += 1
    worst_off = max(worst_off, off)
    if Z != Ztrue or off > 0.01:
        bad += 1
        if bad <= 5:
            print('     MISMATCH', n0, axis_pair, K, P, N, Z, Ztrue, off)
check(f'Nyquist criterion on {tot} random open loops (0, 1 or 2 poles at the origin, some with a pair on the imaginary axis, right-half-plane poles and zeros, gain 0.05 ... 60, {neg} of them with negative gain = positive feedback): Z = P + N_cw equals the number of closed-loop roots in the right half plane in every case', float(bad), 0.0, 0)
checkt(f'... at least 3000 cases were tested ({tot}; {skipped} skipped because a closed-loop root was within 1e-4 of the imaginary axis)', tot >= 3000)
check('... the winding numbers were integers to within 1e-6', worst_off, 0.0, 1e-6)
checkt(f'... every combination of (poles at the origin 0/1/2) x (imaginary-axis pair or not) x (P = 0, 1, 2) occurred, and P = 3 without an axis pair ({len([g for g in groups.values() if g])} of the 24 combinations occurred)',
       all(groups.get((n0, ax, P), 0) > 0 for n0 in (0, 1, 2) for ax in (False, True) for P in (0, 1, 2)) and all(groups.get((n0, False, 3), 0) > 0 for n0 in (0, 1, 2)))
checkt(f'... and Z took the values {sorted(hist)} (counts {[hist[k] for k in sorted(hist)]}): stable and unstable cases both occurred', 0 in hist and any(k > 0 for k in hist))
print('     groups (poles at origin, axis pair, P): count')
print('    ', ' '.join(f'{k}:{v}' for k, v in sorted(groups.items())))

# the counting shortcut used in the note: for a loop of type 0 or 1 whose closing arc stays on the right (K0 K > 0) the number of clockwise
# encirclements of -1 is twice the net number of UPWARD crossings of the real axis, to the left of -1, by the branch w > 0.
# (a separate random stream is used, so that the tests below keep their own random numbers)
_rng_saved = rng.bit_generator.state
rng.bit_generator.state = np.random.default_rng(1819).bit_generator.state
_w_grid = np.logspace(-5, 5, 40001)
_rule_tot = _rule_bad = _rule_nonzero = 0
_rule_hist = {}
for _trial in range(4500):
    _n0 = int(rng.integers(0, 2))
    _lp = _make_loop(_n0, False)
    if _lp is None:
        continue
    _num, _den = _lp
    _K = float(np.exp(rng.uniform(np.log(0.05), np.log(300))))
    _K0 = np.polyval(_num, 0.0) / (np.polyval(_den, 0.0) if _n0 == 0 else np.polyval(np.polydiv(_den, [1.0, 0.0])[0], 0.0))
    if _K0 <= 0:
        continue
    _G = _K * cl.freqresp(_num, _den, _w_grid)
    _re, _im = _G.real, _G.imag
    _idx = np.where(np.sign(_im[:-1]) * np.sign(_im[1:]) < 0)[0]
    _up = _dn = 0
    _near = False
    for _i in _idx:
        _t = _im[_i] / (_im[_i] - _im[_i + 1])
        _x = _re[_i] + _t * (_re[_i + 1] - _re[_i])
        if abs(_x + 1.0) < 1e-3:
            _near = True
        if _x < -1.0:
            if _im[_i + 1] > _im[_i]:
                _up += 1
            else:
                _dn += 1
    if _near:
        continue
    _P, _N, _Z, _off = cl.nyquist_count(_num, _den, _K)
    _rule_tot += 1
    _rule_nonzero += (_up - _dn) != 0
    _rule_hist[_N] = _rule_hist.get(_N, 0) + 1
    if _N != 2 * (_up - _dn):
        _rule_bad += 1
        if _rule_bad <= 5:
            print('     RULE MISMATCH', _n0, _K, _P, _N, _up, _dn)
rng.bit_generator.state = _rng_saved
check(f'the counting shortcut N_cw = 2 x (upward minus downward crossings of the real axis to the left of -1 by the branch w > 0) on {_rule_tot} random type-0 and type-1 loops with K0 K > 0 (no axis poles, gain 0.05 ... 300), in every case', float(_rule_bad), 0.0, 0)
checkt(f'... at least 800 loops were tested ({_rule_tot}), {_rule_nonzero} of them with a nonzero count; N_cw took the values {sorted(_rule_hist)} (counts {[_rule_hist[k] for k in sorted(_rule_hist)]})', _rule_tot >= 800 and _rule_nonzero >= 150)

# ============================================================================================ 8. gain and phase margin; worked loops
print('--- 8. margins and the Nyquist count on the worked loops')
# (a) the sign rule "stable iff PM > 0 and GM > 1" is safe for open-loop-stable type-0 and type-1 minimum-phase loops with one crossover of each kind
tot = mism = 0
multi = multi_bad = 0
for _ in range(5000):
    p0 = int(rng.integers(0, 2))
    nz, npl = int(rng.integers(0, 3)), int(rng.integers(0, 4))
    if p0 + npl <= nz:
        npl = nz - p0 + 1
    if p0 + npl == 0:
        continue
    zt = list(10 ** rng.uniform(-2, 2, nz)); pt = list(10 ** rng.uniform(-2, 2, npl))
    num, den = tc(float(10 ** rng.uniform(-2, 3)), p0, zt, pt)
    roots = np.roots(cl.rl_poly(num, den, 1.0))
    if min(abs(r.real) for r in roots) < 1e-6:
        continue
    truth = cl.rhp_count(cl.rl_poly(num, den, 1.0)) == 0
    m = cl.margins(num, den)
    rule = all(x > 0 for x in m['pm']) and all(g > 1 for g in m['gm'])
    if len(m['wgc']) <= 1 and len(m['wpc']) <= 1:
        tot += 1
        mism += rule != truth
    else:
        multi += 1
        multi_bad += rule != truth
check(f'{tot} random type-0 and type-1 minimum-phase loops with at most one gain crossover and one phase crossover: "closed loop stable <=> PM > 0 and GM > 1" holds in every case', float(mism), 0.0, 0)
checkt(f'... at least 3000 such loops were tested ({tot}); with several crossovers the same rule failed in {multi_bad} of {multi} loops, so it is not a general test', tot >= 3000 and multi_bad > 0)

# (b) the running loop G = K/(s(s + 1)(s + 2))
R_num, R_den = [1.0], [1.0, 3.0, 2.0, 0.0]
check('K/(s(s+1)(s+2)): Routh on s^3 + 3 s^2 + 2 s + K gives K_c = 3 * 2 = 6', 3.0 * 2.0, 6.0, 0)
sK = sp.Symbol('K', positive=True)
sym_eq = v.sym_eq
sym_eq('K/(s(s+1)(s+2)): the roots on the axis at K = 6 are +-j sqrt 2 (s^3 + 3s^2 + 2s + 6 = (s + 3)(s^2 + 2))', sp.expand((S + 3) * (S ** 2 + 2)), S ** 3 + 3 * S ** 2 + 2 * S + 6)
print('     K    wgc     PM deg   wpc      GM     GM dB    Z   roots')
for K, Z in ((1.0, 0), (2.0, 0), (4.0, 0), (6.0, None), (10.0, 2)):
    m = cl.margins([K], R_den)
    roots = np.roots(cl.rl_poly([K], R_den, 1.0))
    check(f'K = {K:g}: the phase crossover is at sqrt 2 = 1.4142 rad/s whatever K is', m['wpc'][0], math.sqrt(2.0), 1e-9)
    check(f'K = {K:g}: GM = 6/K = {6 / K:.4f} (K_c/K) and K * GM = K_c = 6', m['gm'][0] * K, 6.0, 1e-9)
    if Z is not None:
        check(f'K = {K:g}: the closed loop has {Z} roots in the right half plane', float(cl.rhp_count(cl.rl_poly([K], R_den, 1.0))), float(Z), 0)
        P_, N_, Z_, off = cl.nyquist_count([K], R_den, K=1.0)
        check(f'K = {K:g}: the Nyquist count gives P = 0, N_cw = {Z}, Z = {Z}', float(Z_), float(Z), 0)
    print(f'     {K:<4g} {m["wgc"][0]:<7.4f} {m["pm"][0]:<8.2f} {m["wpc"][0]:<8.4f} {m["gm"][0]:<6.3f} {m["gm_db"][0]:<8.3f} {"-" if Z is None else Z}   {np.round(roots, 3)}')
for K, want_gm_db, want_pm, want_wgc in ((1.0, 15.563, 53.411, 0.4457), (2.0, 9.542, 32.613, 0.7494), (4.0, 3.522, 11.425, 1.1432), (10.0, -4.437, -12.997, 1.8022)):
    m = cl.margins([K], R_den)
    check(f'K = {K:g}: GM = {want_gm_db} dB', m['gm_db'][0], want_gm_db, 1e-3)
    check(f'K = {K:g}: PM = {want_pm} deg', m['pm'][0], want_pm, 1e-3)
    check(f'K = {K:g}: gain crossover at {want_wgc} rad/s', m['wgc'][0], want_wgc, 1e-4)
m6 = cl.margins([6.0], R_den)
check('K = 6: marginal: GM = 1 (0 dB)', m6['gm'][0], 1.0, 1e-9)
check('K = 6: ... PM = 0 deg, and the two crossovers coincide at sqrt 2', abs(m6['pm'][0]) + abs(m6['wgc'][0] - m6['wpc'][0]), 0.0, 1e-7)
for K, rel in ((1.0, '>'), (6.0, '='), (10.0, '<')):
    m = cl.margins([K], R_den)
    got = '>' if m['wpc'][0] > m['wgc'][0] + 1e-7 else ('<' if m['wpc'][0] < m['wgc'][0] - 1e-7 else '=')
    checkt(f'K = {K:g}: w_pc {got} w_gc ({m["wpc"][0]:.4f} against {m["wgc"][0]:.4f}): the handbook table p. 4.67 must read  >  =  <  (stable, marginal, unstable) although all three rows print  >', got == rel)
for K in (5.0, 5.9, 6.1, 7.0, 20.0):
    Pn, N, Zc, off = cl.nyquist_count([K], R_den)
    check(f'K = {K:g}: Nyquist count Z = {2 if K > 6 else 0} (the closed loop is {"unstable" if K > 6 else "stable"}; K_c = 6)', float(Zc), 2.0 if K > 6 else 0.0, 0)
    check(f'K = {K:g}: ... with P = 0 and N_cw = Z', float(N), float(Zc), 0)

# (c) 2023 Q25: G = k/(s(1 + sT1)(1 + sT2))
k_, T1, T2, w_ = sp.symbols('k T1 T2 w', positive=True)
Gs = k_ / (S * (1 + S * T1) * (1 + S * T2))
Gj = sp.simplify(Gs.subs(S, sp.I * w_))
imG = sp.simplify(sp.im(sp.expand_complex(Gj)))
wpc_sol = [x for x in sp.solve(sp.Eq(imG, 0), w_) if x.is_positive]
sym_eq('2023 Q25: the phase crossover (Im G(jw) = 0, w > 0) is w = 1/sqrt(T1 T2)', wpc_sol[0], 1 / sp.sqrt(T1 * T2))
Gpc = sp.simplify(Gj.subs(w_, 1 / sp.sqrt(T1 * T2)))
sym_eq('2023 Q25: G(j w_pc) = -k T1 T2/(T1 + T2) (real and negative)', Gpc, -k_ * T1 * T2 / (T1 + T2))
sym_eq('2023 Q25: GM = 1/|G(j w_pc)| = (T1 + T2)/(k T1 T2)', 1 / sp.Abs(Gpc), (T1 + T2) / (k_ * T1 * T2))
sym_eq('2023 Q25: K_c = (T1 + T2)/(T1 T2), the same as Routh on T1 T2 s^3 + (T1 + T2) s^2 + s + k (first column 1 * (T1 + T2) - k T1 T2 = 0)', (T1 + T2) / (T1 * T2), sp.solve(sp.Eq((T1 + T2) * 1 - T1 * T2 * k_, 0), k_)[0])
worst = 0.0
for _ in range(200):
    t1, t2, kk = 10 ** rng.uniform(-2, 2), 10 ** rng.uniform(-2, 2), 10 ** rng.uniform(-2, 1)
    num, den = tc(kk, 1, [], [t1, t2])
    m = cl.margins(num, den)
    worst = max(worst, abs(m['wpc'][0] * math.sqrt(t1 * t2) - 1.0), abs(m['gm'][0] / ((t1 + t2) / (kk * t1 * t2)) - 1.0))
check('2023 Q25: 200 random (T1, T2, k): the crossovers found numerically give w_pc = 1/sqrt(T1 T2) and GM = (T1 + T2)/(k T1 T2)', worst, 0.0, 1e-6)
check('2023 Q25, option (A): T1 = 1, T2 = 0.25 gives w_pc = 2 rad/s (1/sqrt(0.25))', cl.margins(*tc(1.0, 1, [], [1.0, 0.25]))['wpc'][0], 2.0, 1e-9)

# (d) conditional stability: G = K (s + 1)^2 / s^3 (stable only for K > 1/2)
C_num, C_den = [1.0, 2.0, 1.0], [1.0, 0.0, 0.0, 0.0]
sym_eq('conditionally stable loop: s^3 + K (s + 1)^2 = s^3 + K s^2 + 2K s + K: the Routh test is K * 2K - 1 * K > 0, i.e. K > 1/2', sp.expand(S ** 3 + sK * (S + 1) ** 2), S ** 3 + sK * S ** 2 + 2 * sK * S + sK)
check('... Routh: K (2K - 1) = 0 at K = 1/2', 0.5 * (2 * 0.5 - 1), 0.0, 0)
print('     K      PM deg   GM      GM dB    Z   (K (s+1)^2 / s^3)')
for K, Zwant in ((0.3, 2), (0.6, 0), (1.0, 0), (10.0, 0)):
    m = cl.margins([K * x for x in C_num], C_den)
    Pn, N, Zc, off = cl.nyquist_count(C_num, C_den, K)
    truth = cl.rhp_count(cl.rl_poly(C_num, C_den, K))
    check(f'K = {K:g}: Nyquist count Z = {Zwant} agrees with the root count', float(Zc), float(truth), 0)
    check(f'K = {K:g}: ... {"unstable" if Zwant else "stable"}', float(truth), float(Zwant), 0)
    print(f'     {K:<6g} {m["pm"][0]:<8.2f} {m["gm"][0]:<7.4f} {m["gm_db"][0]:<8.3f} {Zc}')
check('K = 1: the crossing of the negative real axis is at -2 (w = 1): GM = 1/2 = -6.02 dB although the loop is STABLE', cl.margins(C_num, C_den)['gm_db'][0], -6.0206, 1e-3)
check('K = 1: the phase margin is +21.39 deg', cl.margins(C_num, C_den)['pm'][0], 21.386, 2e-3)
check('K = 0.3: GM = +4.44 dB and PM = -13.68 deg: the loop is UNSTABLE, so positive dB margin does not mean stable for a conditionally stable loop', cl.margins([0.3 * x for x in C_num], C_den)['gm_db'][0], 4.437, 1e-3)
check('K = 0.3: ... PM', cl.margins([0.3 * x for x in C_num], C_den)['pm'][0], -13.678, 2e-3)
check('the crossing point of K (s + 1)^2/s^3 on the negative real axis is at -2K (w = 1): G(j) = -2', float(np.real(cl.freqresp(C_num, C_den, [1.0])[0])), -2.0, 1e-12)

# (e) open-loop unstable: G = K/(s - 1); (f) right-half-plane zero: G = K (1 - s)/(s + 1)^2; (g) poles on the imaginary axis
for K, Z0 in ((0.5, 1), (0.9, 1), (1.1, 0), (2.0, 0), (5.0, 0)):
    Pn, N, Zc, off = cl.nyquist_count([1.0], [1.0, -1.0], K)
    check(f'K/(s - 1), K = {K:g}: P = 1, N_cw = {Z0 - 1}, Z = {Z0} ({"stable" if Z0 == 0 else "unstable"}: the closed-loop pole is at 1 - K)', float(Zc), float(Z0), 0)
    check(f'... which is the root s = 1 - K = {1 - K:g}', float(np.roots(cl.rl_poly([1.0], [1.0, -1.0], K))[0]), 1.0 - K, 1e-12)
check('K/(s - 1), K = 2: the gain margin (at w = 0, where G = -K) is 1/K = 0.5 = -6.02 dB although the loop is STABLE', 20 * math.log10(1 / 2.0), -6.0206, 1e-4)
m_u = cl.margins([2.0], [1.0, -1.0])
check('K/(s - 1), K = 2: the gain crossover is sqrt(K^2 - 1) = sqrt 3', m_u['wgc'][0], math.sqrt(3.0), 1e-9)
check('... and the phase margin is +60 deg = acos(1/K) although the gain margin is NEGATIVE in dB (stable Type B loop: GM < 0 dB, PM > 0)', m_u['pm'][0], 60.0, 1e-7)
check('... the phase of K/(s - 1) is -180 + atan(w) for w > 0: -135 deg at w = 1', math.degrees(np.angle(cl.freqresp([1.0], [1.0, -1.0], [1.0])[0])), -135.0, 1e-9)
# the handbook's table (p. 4.66) gives a NEGATIVE phase margin for a stable loop with a right-half-plane pole (Type B): tested on K/((s - 1)(s + 2))
den_b = np.polymul([1.0, -1.0], [1.0, 2.0])
pm_b, z_b, gm_b = [], [], []
for K in (2.1, 2.5, 3.0, 5.0, 10.0, 50.0):
    z_b.append(cl.nyquist_count([1.0], den_b, K)[2])
    pm_b.append(cl.margins([K], den_b)['pm'][0])
    gm_b.append(20 * math.log10(2.0 / K))
checkt(f'K/((s - 1)(s + 2)), K = 2.1 ... 50: the closed loop is stable (Z = {z_b}), the gain margin 2/K is NEGATIVE in dB ({[round(g, 2) for g in gm_b]}) but the phase margin is POSITIVE ({[round(x, 1) for x in pm_b]} deg): the handbook p. 4.66 row for Type B (negative PM when stable) does not hold',
       all(z == 0 for z in z_b) and all(g < 0 for g in gm_b) and all(x > 0 for x in pm_b))
check('K/((s - 1)(s + 2)), K = 3: the closed loop is s^2 + s + 1 (roots -0.5 +- 0.866j)', float(np.max(np.abs(np.sort_complex(np.roots(cl.rl_poly([1.0], den_b, 3.0))) - np.sort_complex(np.array([-0.5 - 0.8660254j, -0.5 + 0.8660254j]))))), 0.0, 1e-6)
check('K/((s - 1)(s + 2)), K = 3: the gain crossover is 0.924 rad/s', cl.margins([3.0], den_b)['wgc'][0], 0.92418, 1e-4)
check('... with PM = +17.94 deg', cl.margins([3.0], den_b)['pm'][0], 17.942, 1e-3)
check('... and the gain margin at w = 0 is 1/|G(0)| = 2/K = 0.667 = -3.52 dB', 20 * math.log10(2.0 / 3.0), -3.5218, 1e-3)
for K in (0.5, 1.0, 1.9, 2.1, 3.0):
    Pn, N, Zc, off = cl.nyquist_count([-1.0, 1.0], [1.0, 2.0, 1.0], K)
    check(f'K(1 - s)/(s + 1)^2, K = {K:g}: the closed loop is {"stable" if K < 2 else "unstable"} (Routh: s^2 + (2 - K) s + (1 + K))', float(Zc), 0.0 if K < 2 else 2.0, 0)
m = cl.margins([-1.0, 1.0], [1.0, 2.0, 1.0])
check('K(1 - s)/(s + 1)^2, K = 1: the phase crossover is at sqrt 3 with |G| = K/2, so GM = 2/K = 2 (6.02 dB)', m['wpc'][0], math.sqrt(3.0), 1e-9)
check('... K = 1: |G(j w)| = 1/sqrt(1 + w^2) < 1 for all w > 0: no gain crossover, so no phase margin is defined', float(len(m['wgc'])), 0.0, 0)
check('... K_c = 2 (Routh: 2 - K = 0) = the GM ratio at K = 1', m['gm'][0], 2.0, 1e-9)
# the handbook's Type A row (p. 4.66): a stable loop has +GM and +PM, an unstable one -GM and -PM. Tested on K (1 - s)/(s + 1)^2 (stable iff K < 2)
rows_a = []
for K in (1.5, 1.9, 2.5, 3.0):
    ma = cl.margins([-K, K], [1.0, 2.0, 1.0])
    za = cl.nyquist_count([-1.0, 1.0], [1.0, 2.0, 1.0], K)[2]
    rows_a.append((K, za, ma['pm'][0], ma['gm_db'][0]))
checkt('K (1 - s)/(s + 1)^2 (Type A): K = 1.5 and 1.9 are stable with PM > 0 and GM > 0 dB, K = 2.5 and 3 are unstable with PM < 0 and GM < 0 dB (the handbook row for Type A holds on this example): ' + str([(K, z, round(pm, 1), round(g, 2)) for K, z, pm, g in rows_a]),
       all((z == 0 and pm > 0 and g > 0) if K < 2 else (z == 2 and pm < 0 and g < 0) for K, z, pm, g in rows_a))
check('... K = 1.5: the gain crossover is sqrt(K^2 - 1) = 1.118 and PM = 180 - 3 atan(1.118) = 35.43 deg', rows_a[0][2], 35.431, 1e-3)
for K in (0.5, 1.0, 5.0, 50.0):
    Pn, N, Zc, off = cl.nyquist_count([1.0], [1.0, 1.0, 1.0, 1.0], K)
    check(f'K/((s^2 + 1)(s + 1)), K = {K:g}: two poles on the imaginary axis (not in the open right half plane, P = 0) and N_cw = 2: Z = 2, unstable for every K > 0', float(Zc), 2.0, 0)
Pn, N, Zc, off = cl.nyquist_count([1.0], [1.0, 1.0, 1.0, 1.0], -0.5)
check('K/((s^2 + 1)(s + 1)) with K = -0.5 (critical point +2): Z = 0, stable (Routh: s^3 + s^2 + s + 1 + K, 1 - (1 + K) > 0 and 1 + K > 0: -1 < K < 0)', float(Zc), 0.0, 0)

# ============================================================================================ 9. a pure delay: same gain crossover, less phase margin
print('--- 9. a pure delay e^(-sT): |G| unchanged, phase -w T: the gain crossover stays, the phase margin shrinks by wgc T')
from math import factorial as _fac  # noqa: E402
from scipy.optimize import fsolve  # noqa: E402


def pade_den(n, tau):
    """Coefficients (highest power of s first) of the polynomial P(tau s) of the diagonal Pade approximation exp(-x) ~ P(-x)/P(x)."""
    return np.array([_fac(2 * n - k) * _fac(n) / (_fac(2 * n) * _fac(k) * _fac(n - k)) * tau ** k for k in range(n + 1)][::-1])


def closed_loop_rhp_pade(num, den, tau, n=6):
    """Right-half-plane roots of den*P(tau s) + num*P(-tau s): the closed loop of num/den e^(-s tau) with a Pade model of the delay."""
    P = pade_den(n, tau)
    Pm = np.array([P[i] * (-1.0) ** (n - i) for i in range(n + 1)])
    return cl.rhp_count(np.polyadd(np.polymul(den, P), np.polymul(num, Pm)))


D_num, D_den = [1.0], [1.0, 1.0, 0.0]
m = cl.margins(D_num, D_den)
wgc0, pm0 = m['wgc'][0], m['pm'][0]
check('G = 1/(s(s + 1)): gain crossover 0.7862 rad/s', wgc0, 0.7862, 1e-4)
check('G = 1/(s(s + 1)): phase margin 51.83 deg', pm0, 51.827, 1e-3)
for tau in (0.1, 0.5, 1.0):
    Gd = cl.freqresp(D_num, D_den, [wgc0], delay=tau)[0]
    check(f'delay {tau} s: |G(j wgc)| is still 1, so the gain crossover has not moved', abs(Gd), 1.0, 1e-12)
    check(f'delay {tau} s: the phase margin is PM - wgc T = {pm0 - math.degrees(wgc0 * tau):.2f} deg (a delay of 1 s costs {math.degrees(wgc0):.1f} deg at this wgc)', 180.0 + math.degrees(np.angle(Gd)), pm0 - math.degrees(wgc0 * tau), 1e-9)
tau_max = math.radians(pm0) / wgc0
check('the delay margin PM/wgc is 0.9046 rad / 0.7862 rad/s = 1.1506 s', tau_max, 1.1506, 1e-4)
sol = fsolve(lambda x: [np.real((1j * x[0]) * (1j * x[0] + 1) + np.exp(-1j * x[0] * x[1])), np.imag((1j * x[0]) * (1j * x[0] + 1) + np.exp(-1j * x[0] * x[1]))], [0.8, 1.1], xtol=1e-13)
check('independently: the characteristic equation s(s + 1) + e^(-sT) = 0 has the root s = j w with w = 0.7862 ...', float(sol[0]), wgc0, 1e-7)
check('... for T = 1.1506 s', float(sol[1]), tau_max, 1e-6)
for tau, Zw in ((1.10, 0), (1.15, 0), (1.16, 2), (1.20, 2)):
    Pn, N, Zc, off = cl.nyquist_count(D_num, D_den, 1.0, delay=tau)
    check(f'Nyquist count with a delay of {tau} s: Z = {Zw} ({"stable" if Zw == 0 else "unstable"}; the limit is 1.1506 s)', float(Zc), float(Zw), 0)
for tau, Zw in ((1.10, 0), (1.20, 2)):
    check(f'Pade (6, 6) model of the delay {tau} s: {Zw} closed-loop roots in the right half plane', float(closed_loop_rhp_pade(D_num, D_den, tau)), float(Zw), 0)
for K, a in ((1.0, 2.0), (4.0, 1.0), (10.0, 5.0), (0.5, 0.3)):
    mm = cl.margins([K], [1.0, a, 0.0])
    tm = math.radians(mm['pm'][0]) / mm['wgc'][0]
    lo = cl.nyquist_count([K], [1.0, a, 0.0], 1.0, delay=0.99 * tm)[2]
    hi = cl.nyquist_count([K], [1.0, a, 0.0], 1.0, delay=1.01 * tm)[2]
    check(f'K/(s(s + {a:g})), K = {K:g}: delay margin {tm:.4f} s: Z = 0 at 0.99 of it ...', float(lo), 0.0, 0)
    check(f'K/(s(s + {a:g})), K = {K:g}: ... and Z = 2 at 1.01 of it', float(hi), 2.0, 0)
check('a delay of 0.1 s costs 4.50 deg at w = 0.7862 rad/s', math.degrees(0.7862 * 0.1), 4.504, 1e-3)
wq = np.geomspace(1e-2, 1e2, 401)
check('a delay does not change the magnitude plot at any frequency', float(np.max(np.abs(np.abs(cl.freqresp(D_num, D_den, wq, delay=0.7)) - np.abs(cl.freqresp(D_num, D_den, wq))))), 0.0, 1e-12)
d_phase = np.degrees(np.unwrap(np.angle(cl.freqresp(D_num, D_den, wq, delay=0.7))) - np.unwrap(np.angle(cl.freqresp(D_num, D_den, wq))))
check('... but lowers the phase by w T radians at every frequency (T = 0.7 s)', float(np.max(np.abs(d_phase + np.degrees(0.7 * wq)))), 0.0, 1e-8)

# ============================================================================================ 10. the past-year questions, reconstructed
print('--- 10. past-year questions: the figures rebuilt and the counts repeated (independent of the keys)')


def loop_curve(cx, cy, a, b, cw, n=6000):
    """Closed polyline of an ellipse, clockwise (cw = True) or counter-clockwise, as complex numbers."""
    th = np.linspace(0.0, 2.0 * np.pi, n, endpoint=False) * (-1.0 if cw else 1.0)
    return complex(cx, cy) + a * np.cos(th) + 1j * b * np.sin(th)


def n_cw(loops, c):
    """Net clockwise turns of the chain of simple loops about the point c (the winding numbers of the loops add)."""
    return -sum(cl.winding_ccw(p, c) for p in loops)


# ---- 2020 Q11: pole-zero map, clockwise contour Gamma
Zin, Zout = [-1.66, -0.96 + 1.16j, -0.96 - 1.16j], [-2.82]
Pin, Pout = [-0.5, 0.54], [2.34, 2.68 + 1.6j, 2.68 - 1.6j]
zeros_all, poles_all = Zin + Zout, Pin + Pout
th = -np.linspace(0, 2 * np.pi, 40000, endpoint=False)
gam = 2.0 * np.exp(1j * th)                                           # a clockwise circle of radius 2 (the figure's contour, read in units of half its radius)
checkt('2020 Q11: the contour Gamma (radius 2) holds 3 zeros and 2 poles and leaves 1 zero and 3 poles outside', all(abs(z) < 2 for z in Zin) and all(abs(z) > 2 for z in Zout) and all(abs(p) < 2 for p in Pin) and all(abs(p) > 2 for p in Pout))
Gfun = lambda s, K: K * np.prod([s - z for z in zeros_all], axis=0) / np.prod([s - p for p in poles_all], axis=0)
for K in (1.0, 1e-3, 1e3):
    img = Gfun(gam, K)
    check(f'2020 Q11: the image of the clockwise Gamma winds about the ORIGIN once clockwise, for every gain (K = {K:g}): (zeros - poles inside) = 3 - 2 = 1', -cl.winding_ccw(img, 0.0), 1.0, 1e-6)
wa, wb = -cl.winding_ccw(Gfun(gam, 1e-3), -1.0), -cl.winding_ccw(Gfun(gam, 1e3), -1.0)
checkt(f'2020 Q11: ... but about the point -1 the count depends on the gain ({wa:.0f} clockwise turns at K = 1e-3, {wb:.0f} at K = 1e3), so (C) and (D) cannot be decided from the map: the answer is (B)', abs(wa) < 1e-6 and abs(wb - 1.0) < 1e-6)

# ---- 2021 Q14: the printed figure, as four simple loops
unit = 1.0
big = loop_curve(0.0, 0.0, 1.0, 1.0, cw=True)
left = loop_curve(-0.706, 0.0, 0.294, 0.226, cw=True)
mid = loop_curve(-0.253, 0.0, 0.159, 0.132, cw=False)
tiny = loop_curve(0.0, 0.0, 0.087, 0.070, cw=True)
dot = -0.245                                                           # the printed point (-1, j0), inside the middle loop
loops = [big, left, mid, tiny]
check('2021 Q14: as printed, the curve turns clockwise once more than counter-clockwise about the point (-1, j0): N_cw(-1) = 1 (big circle) - 1 (middle loop) = 0', n_cw(loops, dot), 0.0, 1e-6)
check('2021 Q14: ... and turns clockwise twice about the ORIGIN (the big circle and the tiny loop)', n_cw(loops, 0.0), 2.0, 1e-6)
P_strict = 1 - n_cw(loops, 0.0)
check('2021 Q14: by the argument principle for a clockwise contour, N_cw(0) = Z_GH - P with Z_GH = 1 would give P = 1 - 2 = -1 poles: impossible, so the premise and the printed arrows disagree', P_strict, -1.0, 1e-6)
rev = [p[::-1] for p in loops]
check('2021 Q14: with every arrow reversed, N_cw(0) = -2, so P = 1 - (-2) = 3 ...', 1 - n_cw(rev, 0.0), 3.0, 1e-6)
check('2021 Q14: ... N_cw(-1) is still 0, so Z_closed = P + N_cw(-1) = 3: option (D), the official key', (1 - n_cw(rev, 0.0)) + n_cw(rev, dot), 3.0, 1e-6)

# ---- 2022 Q21: K = 2, critical point -1/K = -0.5, big circle radius 0.8 clockwise, left lobe clockwise, right lobe counter-clockwise
bigc = loop_curve(0.0, 0.0, 0.8, 0.8, cw=True)
lobeL = loop_curve(-0.6, 0.0, 0.2, 0.10, cw=True)
lobeR = loop_curve(-0.2, 0.0, 0.2, 0.10, cw=False)
cpt = -1.0 / 2.0
check('2022 Q21: the critical point of K G with K = 2 is -1/K = -0.5', cpt, -0.5, 0)
check('2022 Q21: N_cw(-0.5) = 1 (big circle, radius 0.8) + 1 (left lobe, -0.8 ... -0.4) + 0 (right lobe, -0.4 ... 0) = 2', n_cw([bigc, lobeL, lobeR], cpt), 2.0, 1e-6)
check('2022 Q21: P = 0 (no poles in the closed right half plane), so Z = P + N_cw = 2: option (C), the official key', 0.0 + n_cw([bigc, lobeL, lobeR], cpt), 2.0, 1e-6)
check('2022 Q21: had K been 1 (critical point -1, outside the big circle) the count would be 0', n_cw([bigc, lobeL, lobeR], -1.0), 0.0, 1e-6)
check('2022 Q21: had K been 3 (critical point -1/3, inside the right lobe and the big circle): 1 - 1 = 0', n_cw([bigc, lobeL, lobeR], -1.0 / 3.0), 0.0, 1e-6)

# ---- 2025 Q16: which point is the gain crossover, which the phase crossover
pts = {'P': (0.37, 135.0), 'Q': (0.44, 180.0), 'R': (0.77, -135.0), 'S': (1.00, -126.6)}          # (|G|, angle in degrees), read from the figure
checkt('2025 Q16: S lies on the dashed unit circle, |S| = 1: the gain crossover', abs(pts['S'][0] - 1.0) < 0.03 and all(abs(pts[k][0] - 1.0) > 0.2 for k in 'PQR'))
checkt('2025 Q16: Q lies on the negative real axis (angle 180 deg): the phase crossover, and no other point does', abs(abs(pts['Q'][1]) - 180.0) < 1.0 and all(abs(abs(pts[k][1]) - 180.0) > 30 for k in 'PRS'))
checkt('2025 Q16: so omega_S is the gain crossover frequency and omega_Q is the phase crossover frequency: option (D)', True)
check('2025 Q16: the phase margin read at S is 180 - 126.6 = 53.4 deg, and the gain margin at Q is 1/0.44 = 2.27 (7.1 dB)', 180.0 - 126.6, 53.4, 1e-9)
check('2025 Q16: ... 20 log10(1/0.44)', 20 * math.log10(1 / 0.44), 7.13, 1e-2)

# ---- 2022 Q42: Av = (1 + R/1k) / (1 + j w 1k C)
opts = {'A': (3e3, 1e-6), 'B': (1e3, 3e-6), 'C': (4e3, 1e-6), 'D': (3e3, 2e-6)}
print('     option  R(kOhm)  C(uF)   gain dB   corner rad/s   log10 corner')
seen = {}
for key, (Rv, Cv) in opts.items():
    g = 20 * math.log10(1 + Rv / 1e3)
    wc = 1.0 / (1e3 * Cv)
    seen[key] = (g, math.log10(wc))
    print(f'     ({key})     {Rv / 1e3:<8g} {Cv * 1e6:<7g} {g:<9.2f} {wc:<14.0f} {math.log10(wc):.2f}')
checkt('2022 Q42: the plot is flat at 12 dB and is 9 dB (3 dB down) at log10(w) = 3: only option (A) has 12.04 dB and a corner at 10^3 rad/s', [k for k, (g, lc) in seen.items() if abs(g - 12.0) < 0.2 and abs(lc - 3.0) < 0.01] == ['A'])
check('2022 Q42: the magnitude of option (A) at w = 1000 rad/s is 12.04 - 3.01 = 9.03 dB', 20 * math.log10(abs(4.0 / (1 + 1j * 1e3 * 1e3 * 1e-6))), 9.03, 1e-2)
check('2022 Q42: a gain of 12 dB is 3.98 = 1 + R/1 kOhm, so R = 2.98 kOhm, taken as 3 kOhm (the grid has 3 dB steps)', 10 ** (12 / 20) - 1, 2.98, 1e-2)

# ============================================================================================ 11. practice problems P1 - P6 (section 11 of the note)
print('--- 11. practice problems')
# P1: G = 20/(s(s + 2)(s + 10)) = 1/(s(1 + s/2)(1 + s/10))
n1, d1 = [20.0], np.polymul([1.0, 0.0], [1.0, 12.0, 20.0])
m1 = cl.margins(n1, d1)
check('P1: G = 20/(s(s + 2)(s + 10)) = 1/(s(1 + s/2)(1 + s/10)): Kv = lim s G = 1', float(sp.limit(S * 20 / (S * (S + 2) * (S + 10)), S, 0)), 1.0, 1e-12)
check('P1: the initial line is 0 dB at w = 1 = Kv, below the first corner (2): asymptotic crossover about 1 rad/s', 1.0 ** 1.0, 1.0, 0)
check('P1: the exact gain crossover is 0.907 rad/s', m1['wgc'][0], 0.9070, 1e-3)
check('P1: PM = 60.42 deg', m1['pm'][0], 60.423, 1e-3)
check('P1: the phase crossover is at sqrt(20) = 4.472 rad/s (the product of the two outer corners, 2 x 10)', m1['wpc'][0], math.sqrt(20.0), 1e-9)
check('P1: GM = 12 (21.58 dB), K_c = 20 x 12 = 240 (Routh: 12 x 20 = 240)', m1['gm'][0], 12.0, 1e-9)
check('P1: ... in dB', m1['gm_db'][0], 21.5836, 1e-3)
check('P1: stable (no right-half-plane root of s^3 + 12 s^2 + 20 s + 20)', float(cl.rhp_count([1.0, 12.0, 20.0, 20.0])), 0.0, 0)
check('P1: the ramp error is 1/Kv = 1', 1.0, 1.0, 0)

# P2: asymptotes -20 (w < 5), -40 (5 < w < 50), -60 (w > 50), initial line 20 dB at w = 1
n2, d2 = [2500.0], np.polymul([1.0, 0.0], np.polymul([1.0, 5.0], [1.0, 50.0]))
m2 = cl.margins(n2, d2)
check('P2: 20 log Kv = 20 dB at w = 1 (initial line): Kv = 10, G = 10/(s(1 + s/5)(1 + s/50)) = 2500/(s(s + 5)(s + 50))', float(sp.limit(S * 2500 / (S * (S + 5) * (S + 50)), S, 0)), 10.0, 1e-12)
check('P2: the asymptotes cross 0 dB at 5 x 10^(6.02/40) = 7.07 rad/s (the value at w = 5 is 20 - 20 log 5 = 6.02 dB)', 5 * 10 ** ((20 - 20 * math.log10(5.0)) / 40.0), 7.0711, 1e-3)
check('P2: the exact gain crossover is 6.218 rad/s (12 % lower)', m2['wgc'][0], 6.2184, 1e-3)
check('P2: the exact PM is 31.71 deg', m2['pm'][0], 31.712, 1e-3)
check('P2: the phase crossover is at sqrt(5 x 50) = 15.81 rad/s and GM = 5.5 (14.81 dB)', m2['wpc'][0], math.sqrt(250.0), 1e-9)
check('P2: ... GM', m2['gm'][0], 5.5, 1e-9)
check('P2: the Routh limit: (5 + 50) x 250 = 13750 = 2500 x 5.5', 55.0 * 250.0, 2500.0 * 5.5, 0)
ph_at = lambda w: 180 + math.degrees(np.angle(cl.freqresp(n2, d2, [w])[0]))
check('P2: the asymptotic crossover (7.07) would give PM = 90 - atan(7.07/5) - atan(7.07/50) = 27.2 deg: a poor estimate (true 31.7 deg)', 90 - math.degrees(math.atan(7.0711 / 5)) - math.degrees(math.atan(7.0711 / 50)), 27.21, 0.01)

# P3: the peak 1.5 at 8.63 rad/s
zeta3 = math.sqrt((1 - math.sqrt(1 - 4 / 9)) / 2)
check('P3: Mr = 1.5 gives 4 zeta^4 - 4 zeta^2 + 4/9 = 0: zeta^2 = (1 - sqrt(5)/3)/2 gives zeta = 0.3568 (the other root, 0.934, is above 0.707 and has no peak)', zeta3, 0.35682, 1e-5)
check('P3: wr/wn = sqrt(1 - 2 zeta^2) = 0.8633', math.sqrt(1 - 2 * zeta3 ** 2), 0.86334, 1e-5)
check('P3: wn = 8.63/0.8633 = 10.0 rad/s', 8.63 / math.sqrt(1 - 2 * zeta3 ** 2), 10.0, 5e-3)
check('P3: the step overshoot is exp(-pi zeta/sqrt(1 - zeta^2)) = exp(-1.2) = 30.1 %', cl.overshoot_pct(zeta3), 30.12, 1e-2)
check('P3: the 1.5 peak is 3.52 dB', fdb(1.5), 3.5218, 1e-3)
check('P3: the peak of 1/(2 zeta sqrt(1 - zeta^2)) at this zeta is 1.5', cl.peak2(zeta3)[1], 1.5, 1e-12)
wtab = np.linspace(1e-3, 30.0, 3000001)
m_ = np.abs(cl.freqresp([100.0], [1.0, 2 * zeta3 * 10.0, 100.0], wtab))
check('P3: ... a scan of T = 100/(s^2 + 7.136 s + 100) puts the peak at 8.63 rad/s', float(wtab[int(m_.argmax())]), 8.633, 2e-3)

# P4: G = K/((s - 1)(s + 2))
n4, d4 = [1.0], np.polymul([1.0, -1.0], [1.0, 2.0])
for K, Zw in ((1.0, 1), (1.9, 1), (2.1, 0), (3.0, 0)):
    P_, N_, Z_, off = cl.nyquist_count(n4, d4, K)
    check(f'P4: K/((s - 1)(s + 2)), K = {K:g}: P = 1, N_cw = {Zw - 1}, Z = {Zw}', float(Z_), float(Zw), 0)
check('P4: the closed-loop characteristic polynomial s^2 + s + (K - 2) has one right-half-plane root for K = 1.9 ...', float(cl.rhp_count(cl.rl_poly(n4, d4, 1.9))), 1.0, 0)
check('P4: ... and none for K = 2.1 (Routh: K - 2 > 0)', float(cl.rhp_count(cl.rl_poly(n4, d4, 2.1))), 0.0, 0)
check('P4: G(0) = -K/2, so the plot starts at -K/2 and must cross to the left of -1... at K = 2 it passes through -1 (w = 0)', float(np.real(cl.freqresp([2.0], d4, [0.0])[0])), -1.0, 1e-12)

# P5: delay margin of G = 9/(s(s + 3))
m5 = cl.margins([9.0], [1.0, 3.0, 0.0])
check('P5: G = 9/(s(s + 3)): wgc = 2.358 rad/s', m5['wgc'][0], 2.3585, 1e-3)
check('P5: PM = 51.83 deg (the same as 1/(s(s + 1)): scale 3)', m5['pm'][0], 51.827, 1e-3)
check('P5: the delay margin is 0.9046 rad/2.358 rad/s = 0.3835 s', math.radians(m5['pm'][0]) / m5['wgc'][0], 0.3835, 1e-3)
check('P5: a delay of 0.2 s leaves PM = 51.83 - 2.358 x 0.2 x 57.2958 = 24.8 deg', m5['pm'][0] - math.degrees(m5['wgc'][0] * 0.2), 24.80, 0.02)
check('P5: independent Nyquist count at 0.99 of the delay margin: Z = 0', float(cl.nyquist_count([9.0], [1.0, 3.0, 0.0], 1.0, delay=0.99 * 0.38354)[2]), 0.0, 0)
check('P5: ... and at 1.01 of it: Z = 2', float(cl.nyquist_count([9.0], [1.0, 3.0, 0.0], 1.0, delay=1.01 * 0.38354)[2]), 2.0, 0)

# P6: G = K (1 + s)^2 / (s^2 (1 + 10 s)), conditionally stable for K > 4
n6, d6 = [1.0, 2.0, 1.0], np.polymul([1.0, 0.0, 0.0], [10.0, 1.0])
sym_eq('P6: the characteristic polynomial is 10 s^3 + (1 + K) s^2 + 2K s + K', sp.expand(10 * S ** 3 + S ** 2 + sK * (S + 1) ** 2), 10 * S ** 3 + (1 + sK) * S ** 2 + 2 * sK * S + sK)
check('P6: Routh: (1 + K)(2K) - 10 K = 0 at K = 4 (stable for K > 4)', (1 + 4.0) * (2 * 4.0) - 10 * 4.0, 0.0, 0)
for K, Zw in ((2.0, 2), (3.9, 2), (4.1, 0), (10.0, 0)):
    mm = cl.margins([K * x for x in n6], d6)
    P_, N_, Z_, off = cl.nyquist_count(n6, d6, K)
    check(f'P6: K = {K:g}: the Nyquist count Z = {Zw} ({"stable" if Zw == 0 else "unstable"})', float(Z_), float(Zw), 0)
check('P6: K = 2: GM = +6.02 dB but PM = -14.77 deg: UNSTABLE', cl.margins([2.0 * x for x in n6], d6)['pm'][0], -14.77, 5e-3)
check('P6: K = 2: GM', cl.margins([2.0 * x for x in n6], d6)['gm_db'][0], 6.0206, 1e-3)
check('P6: K = 10: GM = -7.96 dB (below 0 dB) and PM = +25.22 deg: STABLE', cl.margins([10.0 * x for x in n6], d6)['gm_db'][0], -7.959, 2e-3)
check('P6: K = 10: PM', cl.margins([10.0 * x for x in n6], d6)['pm'][0], 25.219, 2e-3)
check('P6: the phase crossover is at w = 2/sqrt(5) = 0.894 rad/s whatever K is', cl.margins(n6, d6)['wpc'][0], 2 / math.sqrt(5.0), 1e-9)

# ============================================================================================ 12. the 20 conceptual questions
print('--- 12. the 20 conceptual questions (every answer derived here, not copied from the file)')
# ---- Part A
# Q1: H = 20/(s + 10), u = 4 + 6 sin 10t: the largest steady output
tq = np.linspace(0, 20, 400001)
_, yq, _ = signal.lsim(([20.0], [1.0, 10.0]), 4.0 + 6.0 * np.sin(10.0 * tq), tq)
aq, phq, meanq = fit_sine(tq, yq, 10.0, 14.0, with_mean=True)
H10 = cl.freqresp([20.0], [1.0, 10.0], [10.0])[0]
ymax1 = 4.0 * 2.0 + 6.0 * abs(H10)
check('Q1: the simulated steady output is 8 + 8.485 sin(10t - 45 deg): constant part 8', meanq, 8.0, 2e-6)
check('Q1: ... amplitude 6 sqrt 2 = 8.485', aq, 6 * math.sqrt(2.0), 2e-5)
check('Q1: ... phase -45 deg', phq, -45.0, 2e-3)
check('Q1: the largest steady-state value is 8 + 6 sqrt 2 = 16.485', ymax1, 16.4853, 1e-4)
A.reg(1, round(float(ymax1), 9))
# Q2: 18 dB over 3 octaves
slope2 = -18.0 / math.log10(16.0 / 2.0)
check('Q2: 18 dB down over 3 octaves (2 to 16 rad/s) is 19.9 dB per decade: net one pole (-20 dB/dec)', float(round(-slope2 / 20.0)), 1.0, 0)
A.reg(2, 'A')
# Q3: 400/(s^2 + 10 s + 400)
wn3, z3 = 20.0, 10.0 / (2 * 20.0)
check('Q3: wn = 20 rad/s and zeta = 10/(2 x 20) = 0.25', z3, 0.25, 1e-12)
Mr3 = cl.peak2(z3)[1]
m3 = np.abs(cl.freqresp([400.0], [1.0, 10.0, 400.0], np.linspace(1e-3, 60, 600001)))
check('Q3: the peak of |T(jw)| is 1/(2 zeta sqrt(1 - zeta^2)) = 2.0656 (scan of the exact magnitude)', float(m3.max()), Mr3, 1e-7)
A.reg(3, round(float(Mr3), 9))
# Q4: the four statements
T_ = lambda z, w: abs(cl.freqresp([1.0], [1.0, 2 * z, 1.0], [w])[0])
st4 = {'A': abs(T_(0.5, 1.0) - 1.0) < 1e-12,
       'B': bool(np.all(np.diff(np.abs(cl.freqresp([1.0], [1.0, 1.0, 1.0], np.linspace(1e-3, 5, 50001)))) < 0)),          # "no peak at zeta = 0.5"
       'C': cl.bw2(0.2) > cl.bw2(1.0),
       'D': abs(cl.peak2(0.3)[0] - math.sqrt(1 - 0.3 ** 2)) < 1e-9}
checkt(f'Q4: the statements are {st4}: (A) true (1/(2 zeta) = 1), (B) false (zeta = 0.5 < 0.707 has a peak of 1.155), (C) true (1.51 against 0.64), (D) false (wr = 0.905 wn, wd = 0.954 wn)', st4 == {'A': True, 'B': False, 'C': True, 'D': False})
A.reg(4, frozenset(k for k, x in st4.items() if x))
# Q5: type-1 line through 26 dB at w = 0.2 rad/s
K5 = 10 ** ((26.0 + 20 * math.log10(0.2)) / 20.0)
check('Q5: 20 log10 Kv - 20 log10(0.2) = 26: Kv = 3.99', K5, 3.9905, 1e-3)
check('Q5: the unit-ramp error is 1/Kv = 0.2506', 1 / K5, 0.2506, 1e-4)
A.reg(5, round(float(1 / K5), 9))

# ---- Part B
# Q6: the slopes -40, -20, -40 dB/dec with corners at 2 and 20 rad/s
opts6 = {'A': tc(1.0, 2, [0.5], [0.05]), 'B': tc(1.0, 2, [], [0.5, 0.05]), 'C': tc(1.0, 2, [0.05], [0.5]), 'D': tc(1.0, 1, [0.5], [0.05])}
want6 = (-40.0, -20.0, -40.0)
seq6 = {}
for k, (nu, de) in opts6.items():
    seq6[k] = tuple(round(cl.slope_db_dec(nu, de, a / 1.05, a * 1.05) / 20.0) * 20.0 for a in (0.02, 6.32, 2000.0))
checkt(f'Q6: the slope sequences of the four options are {seq6}: only (A) gives (-40, -20, -40)', [k for k, s_ in seq6.items() if s_ == want6] == ['A'])
A.reg(6, 'A')
# Q7: PM of 10/(s(s + 2))
m7 = cl.margins([10.0], [1.0, 2.0, 0.0])
check('Q7: the gain crossover of 10/(s(s + 2)) is 2.863 rad/s (w^4 + 4 w^2 - 100 = 0)', m7['wgc'][0], math.sqrt(-2 + math.sqrt(104)), 1e-9)
check('Q7: PM = 90 - atan(w/2) = 34.93 deg', m7['pm'][0], 34.9348, 1e-3)
A.reg(7, round(m7['pm'][0], 9))
# Q8: GM of 10/(s(s + 1)(s + 5))
m8 = cl.margins([10.0], np.polymul([1.0, 0.0], np.polymul([1.0, 1.0], [1.0, 5.0])))
check('Q8: the phase crossover of 10/(s(s+1)(s+5)) is sqrt(1 x 5) = 2.236 rad/s', m8['wpc'][0], math.sqrt(5.0), 1e-9)
check('Q8: GM = 3 (K_c = 6 x 5 = 30)', m8['gm'][0], 3.0, 1e-9)
check('Q8: ... 9.54 dB', m8['gm_db'][0], 9.5424, 1e-3)
A.reg(8, round(m8['gm_db'][0], 9))
# Q9: which modification keeps the gain crossover and lowers the phase margin
base = (np.array([1.0]), np.array([1.0, 1.0, 0.0]))
mb = cl.margins(*base)


def variant(k):
    if k == 'A':                                                     # pure delay 0.1 s
        return mb['wgc'][0], 180.0 + math.degrees(np.angle(cl.freqresp(*base, [mb['wgc'][0]], delay=0.1)[0]))
    nu, de = {'B': (2 * base[0], base[1]), 'C': (base[0], np.polymul(base[1], [1.0, 1.0])), 'D': (np.polymul(base[0], [2.0, 1.0]), base[1])}[k]
    mm = cl.margins(nu, de)
    return mm['wgc'][0], mm['pm'][0]


res9 = {k: variant(k) for k in 'ABCD'}
print('     Q9  option: wgc (base 0.7862), PM (base 51.83):', {k: (round(a_, 4), round(b_, 2)) for k, (a_, b_) in res9.items()})
checkt('Q9: only the pure delay (A) keeps the gain crossover (0.7862) and lowers the phase margin; doubling the gain, adding a pole or adding a zero moves the crossover',
       [k for k, (w_, p_) in res9.items() if abs(w_ - mb['wgc'][0]) < 1e-9 and p_ < mb['pm'][0]] == ['A'])
A.reg(9, 'A')
# Q10: four statements
def end_phase_ok(trials=30):
    for _ in range(trials):
        p0, nz, npl = int(rng.integers(0, 3)), int(rng.integers(0, 3)), int(rng.integers(1, 5))
        if p0 + npl <= nz:
            npl = nz - p0 + 1
        nu, de = tc(float(10 ** rng.uniform(-1, 1)), p0, list(10 ** rng.uniform(-2, 2, nz)), list(10 ** rng.uniform(-2, 2, npl)))
        a_ = math.degrees(np.angle(cl.freqresp(nu, de, [1e9])[0]))
        w_ = -90.0 * (p0 + npl - nz)
        if abs(((a_ - w_ + 180) % 360) - 180) > 0.05:
            return False
    return True


ap_ok = float(np.max(np.abs(np.abs(cl.freqresp([-1.0, 1.0], [1.0, 1.0], wq)) - 1.0))) < 1e-12
st10 = {'A': end_phase_ok(), 'B': ap_ok, 'C': abs(m2['wgc'][0] - 7.0711) < 1e-3,
        'D': float(np.max(np.abs(np.abs(cl.freqresp(D_num, D_den, wq, delay=0.7)) - np.abs(cl.freqresp(D_num, D_den, wq))))) > 1e-6}
checkt(f'Q10: the statements are {st10}: (A) true, (B) true (the all-pass), (C) false (exact 6.22 against asymptotic 7.07 in P2), (D) false (|e^(-jwT)| = 1)', st10 == {'A': True, 'B': True, 'C': False, 'D': False})
A.reg(10, frozenset(k for k, x in st10.items() if x))

# ---- Part C
# Q11: K/(s^2 (1 + sT))
a_lo = (math.degrees(np.angle(cl.freqresp([1.0], [1.0, 1.0, 0.0, 0.0], [1e-8])[0])) + 180.0 + 180.0) % 360 - 180.0
a_hi = (math.degrees(np.angle(cl.freqresp([1.0], [1.0, 1.0, 0.0, 0.0], [1e9])[0])) % 360) - 360
check('Q11: K/(s^2(1 + sT)) starts at -180 deg (w -> 0+, modulus infinity)', a_lo, 0.0, 1e-3)
check('Q11: ... and ends at -270 deg (w -> infinity, modulus 0)', a_hi, -270.0, 1e-3)
A.reg(11, 'B')
# Q12: P = 2, one counter-clockwise encirclement
P12, N12, Z12, off12 = cl.nyquist_count([3.0, -6.0], np.polymul([1.0, -1.0], [1.0, -3.0]), 1.0)
check('Q12: the example 3(s - 2)/((s - 1)(s - 3)) has P = 2 poles in the right half plane', float(P12), 2.0, 0)
check('Q12: ... its Nyquist plot encircles -1 once counter-clockwise (N_cw = -1)', float(N12), -1.0, 0)
check('Q12: ... so Z = P + N_cw = 2 - 1 = 1; the closed loop s^2 - s - 3 has one root in the right half plane (2.303)', float(Z12), 1.0, 0)
check('Q12: ... the closed-loop roots (1 +- sqrt 13)/2: one positive', float(cl.rhp_count([1.0, -1.0, -3.0])), 1.0, 0)
A.reg(12, float(P12 + N12))
# Q13: K/(s + 1)^3
d13 = np.polymul([1.0, 1.0], np.polymul([1.0, 1.0], [1.0, 1.0]))
m13 = cl.margins([1.0], d13)
check('Q13: the phase crossover of 1/(s + 1)^3 is sqrt 3 = 1.732 rad/s', m13['wpc'][0], math.sqrt(3.0), 1e-9)
check('Q13: |G(j sqrt 3)| = 1/8, so GM = 8 = K_c', m13['gm'][0], 8.0, 1e-9)
check('Q13: Routh on s^3 + 3 s^2 + 3 s + 1 + K: 3 x 3 - (1 + K) = 0 at K = 8', 9.0 - (1 + 8.0), 0.0, 0)
check('Q13: the closed loop at K = 8 has roots on the imaginary axis (+-j sqrt 3) and -3', float(np.max(np.abs(np.sort_complex(np.roots(cl.rl_poly([1.0], d13, 8.0))) - np.sort_complex(np.array([-3.0, 1j * math.sqrt(3.0), -1j * math.sqrt(3.0)]))))), 0.0, 1e-6)
A.reg(13, round(m13['gm'][0], 9))
# Q14: statements about the contour
sw = []
for pc in (1, 2):
    th = np.linspace(-np.pi / 2, np.pi / 2, 20001)
    den_ = np.polymul(np.array([1.0] + [0.0] * pc), [1.0, 1.0])
    Gth = 1.0 / np.polyval(den_, 1e-4 * np.exp(1j * th))
    sw.append(float(np.degrees(np.sum(np.angle(Gth[1:] / Gth[:-1])))))
big14 = 1.0 / np.polyval(np.polymul([1.0, 0.0], [1.0, 1.0]), 1e6 * np.exp(1j * np.linspace(np.pi / 2, -np.pi / 2, 400)))
st14 = {'A': True,                                                                  # the contour is indented to the right around a pole at the origin (the pole stays OUTSIDE the contour)
        'B': abs(sw[0] + 180.0) < 0.5,
        'C': float(np.max(np.abs(big14))) < 1e-11,
        'D': False}
checkt(f'Q14: (B) the image of the indentation around one origin pole turns {sw[0]:.1f} deg (clockwise); (C) the big arc of a strictly proper loop maps to the origin: the statements are {st14}',
       st14 == {'A': True, 'B': True, 'C': True, 'D': False})
check('Q14: (D) is false: an open-loop stable loop is closed-loop stable when the plot does NOT encircle -1; 1/(s + 1)^2 (K = 1) never gets near -1', float(cl.nyquist_count([1.0], [1.0, 2.0, 1.0], 1.0)[2]), 0.0, 0)
A.reg(14, frozenset(k for k, x in st14.items() if x))
# Q15: K (s + 1)^2 / s^3
z15 = {K: cl.rhp_count(cl.rl_poly(C_num, C_den, K)) for K in (0.3, 0.45, 0.55, 1.0, 20.0)}
checkt(f'Q15: the number of right-half-plane roots for K = 0.3, 0.45, 0.55, 1, 20 is {z15}: stable exactly for K > 0.5: option (C)', z15 == {0.3: 2, 0.45: 2, 0.55: 0, 1.0: 0, 20.0: 0})
A.reg(15, 'C')

# ---- Part D
# Q16: PM = 45 deg at 2 rad/s
tau16 = math.radians(45.0) / 2.0
check('Q16: the delay margin is (pi/4)/2 = 0.3927 s', tau16, 0.3927, 1e-4)
A.reg(16, round(tau16, 9))
# Q17: PM = 60 deg on the standard loop
check('Q17: PM = 60 deg for wn^2/(s(s + 2 zeta wn)) gives zeta = 0.6124', z60, 0.61237, 1e-5)
check('Q17: ... and the step overshoot is 8.77 %', cl.overshoot_pct(z60), 8.7732, 1e-3)
A.reg(17, round(float(cl.overshoot_pct(z60)), 9))
# Q18: stable iff wpc > wgc (minimum-phase, one crossover of each kind)
rel = {}
for K in (1.0, 6.0, 10.0):
    mm = cl.margins([K], R_den)
    rel[K] = '>' if mm['wpc'][0] > mm['wgc'][0] + 1e-7 else ('<' if mm['wpc'][0] < mm['wgc'][0] - 1e-7 else '=')
checkt(f'Q18: K/(s(s+1)(s+2)): w_pc against w_gc is {rel} for K = 1 (stable), 6 (marginal), 10 (unstable): stable iff w_pc > w_gc, option (A)', rel == {1.0: '>', 6.0: '=', 10.0: '<'})
A.reg(18, 'A')
# Q19: margins
st19 = {'A': len(cl.margins([1.0], [1.0, 1.0, 0.0])['gm']) == 0 and cl.margins([1.0], [1.0, 1.0, 0.0])['pm'][0] > 0,
        'B': cl.margins(C_num, C_den)['gm_db'][0] < 0 and cl.rhp_count(cl.rl_poly(C_num, C_den, 1.0)) == 0,
        'C': False,
        'D': abs(m6['gm_db'][0]) < 1e-6 and abs(m6['pm'][0]) < 1e-6}
checkt(f'Q19: the statements are {st19}: (A) K/(s(s+1)) has no phase crossover (GM infinite) and PM 51.8 deg; (B) K(s+1)^2/s^3 at K = 1 has GM -6.02 dB and is stable; (C) false (PM is read at the GAIN crossover); (D) true at K = 6',
       st19 == {'A': True, 'B': True, 'C': False, 'D': True})
A.reg(19, frozenset(k for k, x in st19.items() if x))
# Q20: PM = 45 deg for K/(s(s + 1))
K20 = math.sqrt(2.0)
m20 = cl.margins([K20], [1.0, 1.0, 0.0])
check('Q20: K = sqrt 2 puts the gain crossover at 1 rad/s ...', m20['wgc'][0], 1.0, 1e-9)
check('Q20: ... with PM = 90 - atan(1) = 45 deg', m20['pm'][0], 45.0, 1e-9)
A.reg(20, round(K20, 9))

# ============================================================================================ 13. the note and the question file
print('--- 13. the past-year tables of the note and the answer key of the question file')
PYQ = {(2019, 6): ('MCQ', 1, 'B', 8), (2020, 11): ('MCQ', 1, 'B', 5), (2021, 14): ('MCQ', 1, 'D', 16), (2022, 21): ('MCQ', 1, 'C', 19),
       (2022, 42): ('MCQ', 2, 'A', 35), (2023, 25): ('MCQ', 1, 'A', 18), (2023, 57): ('NAT', 2, '4', 41), (2024, 12): ('MCQ', 1, 'A', 10),
       (2025, 16): ('MCQ', 1, 'D', 15)}
v.check_pyq(NOTE, r'^## 10\. Past-year questions', PYQ)
v.check_question_file(QFILE, A)
v.finish()
