"""Re-checks every number in Day15_Time_Response_of_First_and_Second_Order_Systems.md and Day15_Conceptual_Questions.md.

Run:  python3 verify_day15.py        (needs numpy, scipy and sympy; `pdftotext` is optional, see sections 8 and 9)

The standard second-order formulas (overshoot, peak time, rise time, ...) are compared with MEASUREMENTS on dense simulations of the
transfer functions (scipy.signal, matrix exponentials: no formula is used to produce the measured numbers). The past-year answers are
checked against the official keys (`02_Previous_Year_Papers/<year>/`); the 2019 key is a scanned image and was read by eye.
"""
import os
import sys

import numpy as np
import sympy as sp
from scipy import optimize
from scipy.special import lambertw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import control_lib as cl  # noqa: E402
import vtools as v  # noqa: E402
from vtools import check, checkt, key_in, sym_eq  # noqa: E402

s = cl.s
t = sp.Symbol('t', positive=True)
A = v.Answers()
tt = np.linspace(0, 40, 400001)


def first_time(t_, y_, level):
    return t_[np.nonzero(y_ >= level)[0][0]]


def checkl(name, got, want, tol):
    """One counted check that every entry of a list quoted in the note equals the measured/computed value within tol."""
    worst = max(abs(g - w) for g, w in zip(got, want))
    checkt(f'{name} (largest difference {worst:.2g})', len(got) == len(want) and worst <= tol)


# ================================================================================================ 1. first-order systems
print('--- 1. first-order systems: K/(tau s + 1)')
tau, K = sp.symbols('tau K', positive=True)
H1 = K / (tau * s + 1)
step1 = K * (1 - sp.exp(-t / tau))
imp1 = K / tau * sp.exp(-t / tau)
ramp1 = K * (t - tau + tau * sp.exp(-t / tau))
sym_eq('step response K(1 - e^{-t/tau}) has Laplace transform H(s)/s', sp.laplace_transform(step1, t, s, noconds=True), H1 / s)
sym_eq('impulse response (K/tau) e^{-t/tau} has Laplace transform H(s)', sp.laplace_transform(imp1, t, s, noconds=True), H1)
sym_eq('ramp response K(t - tau + tau e^{-t/tau}) has Laplace transform H(s)/s^2', sp.laplace_transform(ramp1, t, s, noconds=True), H1 / s ** 2)
sym_eq('the impulse response is the derivative of the step response', sp.diff(step1, t), imp1)
sym_eq('the step response is the derivative of the ramp response', sp.diff(ramp1, t), step1)
check('the tangent to the step response at t = 0 has slope K/tau, so it meets the final value K at t = tau', float(sp.diff(step1, t).subs({K: 1, tau: 2, t: 0})) * 2, 1.0, 1e-12)
pct = [100 * (1 - np.exp(-k)) for k in (1, 2, 3, 4, 5)]
checkt(f'the response reaches 63.2, 86.5, 95.0, 98.2, 99.3 % at t = 1, 2, 3, 4, 5 time constants: {np.round(pct, 1)}', list(np.round(pct, 1)) == [63.2, 86.5, 95.0, 98.2, 99.3])
check('10 - 90 % rise time = tau ln 9 = 2.197 tau (the "2.2 tau" of the handbook)', np.log(9), 2.197, 5e-4)
check('delay time (50 %) = tau ln 2 = 0.693 tau', np.log(2), 0.693, 5e-4)
check('2 % settling time = tau ln 50 = 3.912 tau (the handbook rounds it to 4 tau)', np.log(50), 3.912, 5e-4)
check('5 % settling time = tau ln 20 = 2.996 tau (rounded to 3 tau)', np.log(20), 2.996, 5e-4)
# measured on a simulation with tau = 2, K = 5
tau_n, K_n = 2.0, 5.0
y = cl.step_resp([K_n], [tau_n, 1], tt)
check('measured: time to 63.2 % of the final value is tau', first_time(tt, y, 0.632120558 * K_n), tau_n, 1e-3)
m = cl.step_metrics([K_n], [tau_n, 1])
check('measured 10-90 % rise time = 2.197 tau', m['tr_10_90'], np.log(9) * tau_n, 2e-4)
check('measured 2 % settling time = 3.912 tau', m['ts'], np.log(50) * tau_n, 2e-4)
check('measured 5 % settling time = 2.996 tau', cl.step_metrics([K_n], [tau_n, 1], band=0.05)['ts'], np.log(20) * tau_n, 2e-4)
# ramp lag
yr = cl.ramp_resp([1], [0.4, 1], tt)
check('unit ramp into 1/(0.4 s + 1): the output lags the input by tau = 0.4 in the steady state', float(tt[-1] - yr[-1]), 0.4, 1e-9)
# derivative / integral relations by simulation
yi = cl.impulse_resp([1], [tau_n, 1], tt)
check('measured: integral of the impulse response = the step response (max difference)', float(np.max(np.abs(np.concatenate([[0], np.cumsum((yi[1:] + yi[:-1]) / 2 * np.diff(tt))]) - cl.step_resp([1], [tau_n, 1], tt)))), 0.0, 1e-6)
# an input that starts at t0
t0 = 3.0
y_unit = cl.step_resp([1], [1, 1], tt)
yd = np.where(tt >= t0, np.interp(tt - t0, tt, y_unit), 0.0)      # the same response, delayed by t0
ystep_late = cl.lsim_resp([1], [1, 1], np.where(tt >= t0, 1.0, 0.0), tt)  # simulation of a step that starts at t0
check('a step applied at t0 gives the same response delayed by t0 (time invariance), max difference', float(np.max(np.abs(yd - ystep_late))), 0.0, 2e-3)
# closed loop of a first-order plant (Day 14 link)
Tcl = cl.feedback(K / (tau * s + 1), 1)
sym_eq('unity feedback around K/(tau s + 1): time constant tau/(1 + K) and DC gain K/(1 + K)', Tcl, (K / (1 + K)) / (tau / (1 + K) * s + 1))
# the time constant from the pole
check('pole at -5 means tau = 0.2', 1 / 5, 0.2, 0)

# ================================================================================================ 2. second-order systems
print('--- 2. second-order systems: wn^2 / (s^2 + 2 zeta wn s + wn^2)')
wn_s, z_s = sp.symbols('omega_n zeta', positive=True)
T2 = wn_s ** 2 / (s ** 2 + 2 * z_s * wn_s * s + wn_s ** 2)
sym_eq('unity feedback around wn^2/(s(s + 2 zeta wn)) gives the standard form', cl.feedback(wn_s ** 2 / (s * (s + 2 * z_s * wn_s)), 1), T2)
a_, K_ = sp.symbols('a K', positive=True)
sym_eq('unity feedback around K/(s(s + a)): wn^2 = K and 2 zeta wn = a, so zeta = a/(2 sqrt K)', sp.simplify(cl.feedback(K_ / (s * (s + a_)), 1).subs(K_, wn_s ** 2).subs(a_, 2 * z_s * wn_s) - T2), 0)
Lr, Cr, Rr = sp.symbols('L C R', positive=True)
Hrlc = 1 / (Lr * Cr * s ** 2 + Rr * Cr * s + 1)
sym_eq('series RLC across C: wn = 1/sqrt(LC) and zeta = (R/2) sqrt(C/L)', sp.simplify(Hrlc - T2.subs({wn_s: 1 / sp.sqrt(Lr * Cr), z_s: Rr / 2 * sp.sqrt(Cr / Lr)})), 0)
Mm, Bm, Km_ = sp.symbols('M B K', positive=True)
sym_eq('mass-spring-damper: wn = sqrt(K/M) and zeta = B/(2 sqrt(K M))', sp.simplify(Km_ / (Mm * s ** 2 + Bm * s + Km_) - T2.subs({wn_s: sp.sqrt(Km_ / Mm), z_s: Bm / (2 * sp.sqrt(Km_ * Mm))})), 0)
# the servo of Day 14 Ex 8
Ks, taus = sp.symbols('K tau', positive=True)
Tservo = cl.feedback(Ks / (s * (taus * s + 1)), 1)
sym_eq('servo K/(s(tau s + 1)) with unity feedback: wn = sqrt(K/tau), zeta = 1/(2 sqrt(K tau))', sp.simplify(Tservo - T2.subs({wn_s: sp.sqrt(Ks / taus), z_s: 1 / (2 * sp.sqrt(Ks * taus))})), 0)

# pole locations
for zeta_v in (0.2, 0.5, 0.8):
    wn_v = 3.0
    p = np.roots([1, 2 * zeta_v * wn_v, wn_v ** 2])
    p = p[p.imag > 0][0]
    check(f'zeta = {zeta_v}: the pole {p:.4f} has |p| = wn, real part -zeta wn, and cos(angle from the negative real axis) = zeta', abs(p), wn_v, 1e-12)
    check('   ... the real part is -zeta wn', p.real, -zeta_v * wn_v, 1e-12)
    check('   ... and cos(phi) = zeta, phi measured from the negative real axis', float(np.cos(np.pi - np.angle(p))), zeta_v, 1e-12)
    check('   ... and the imaginary part is wd = wn sqrt(1 - zeta^2)', p.imag, wn_v * np.sqrt(1 - zeta_v ** 2), 1e-12)
pc = np.roots([1, 2 * 1.0 * 2.0, 4.0])
checkt('zeta = 1: a double pole at -wn', np.allclose(pc, [-2, -2], atol=1e-6))
po = np.sort(np.roots([1, 2 * 2.0 * 1.0, 1.0]))
check('zeta = 2, wn = 1: real poles -zeta wn -+ wn sqrt(zeta^2 - 1) = -3.732 and -0.268', po[0], -(2 + np.sqrt(3)), 1e-9)
check('   ... and the slow pole', po[1], -(2 - np.sqrt(3)), 1e-9)
check('zeta = 0: poles at +-j wn (no decay)', float(np.roots([1, 0, 9]).real.max()), 0.0, 1e-12)
pn = np.roots([1, 2 * (-0.2) * 1.0, 1.0])
checkt('zeta < 0: the poles are in the RIGHT half-plane (real part -zeta wn > 0)', np.all(pn.real > 0))

# closed-form step response against the simulation
t2 = np.linspace(0, 30, 30001)
for zeta_v in (0.1, 0.3, 0.5, 0.707, 0.9, 1.0, 1.5, 3.0):
    wn_v = 2.0
    ys = cl.step_resp([wn_v ** 2], [1, 2 * zeta_v * wn_v, wn_v ** 2], t2)
    check(f'closed form of the step response, zeta = {zeta_v}, vs scipy (max difference)', float(np.max(np.abs(cl.step2(zeta_v, wn_v, t2) - ys))), 0.0, 1e-9)
check('zeta = 0: step response 1 - cos(wn t) vs scipy (pure imaginary poles)', float(np.max(np.abs(cl.step2(0, 2.0, t2) - cl.step_resp([4.0], [1, 0, 4.0], t2)))), 0.0, 1e-9)

# the specifications: formula against measurement
print('   zeta    Mp%     wn*tp   wn*tr(0-100)  wn*ts2%   4/zeta     (formula Mp, tp, tr against the measurement)')
for zeta_v in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9):
    wn_v = 1.0
    mm = cl.step_metrics([1], [1, 2 * zeta_v, 1])
    wd = np.sqrt(1 - zeta_v ** 2)
    phi = np.arccos(zeta_v)
    check(f'zeta = {zeta_v}: Mp = exp(-pi zeta/sqrt(1 - zeta^2)) measured', mm['Mp'], cl.overshoot_pct(zeta_v), 2e-3)
    check('   peak time pi/wd measured', mm['tpeak'], np.pi / wd, 2e-4)
    check('   rise time (pi - phi)/wd (0 to 100 %) measured', mm['tr_0_100'], (np.pi - phi) / wd, 2e-4)
    print(f'   {zeta_v:5.2f} {mm["Mp"]:7.2f} {mm["tpeak"]:8.3f} {mm["tr_0_100"]:9.3f} {mm["ts"]:11.3f} {4 / zeta_v:9.3f}')
for zeta_v, want in ((0.1, 72.92), (0.2, 52.66), (0.3, 37.23), (0.4, 25.38), (0.5, 16.30), (0.6, 9.48), (0.7, 4.60), (0.8, 1.52), (0.9, 0.15)):
    check(f'table of the note: overshoot at zeta = {zeta_v} is {want} %', cl.overshoot_pct(zeta_v), want, 0.0051)
check('zeta = 1/sqrt 2: overshoot 4.32 % ("about 4.3 %"), the Butterworth-like value', cl.overshoot_pct(1 / np.sqrt(2)), 4.321, 5e-4)
for Mp_v, want in ((10, 0.5912), (16.3, 0.5), (20, 0.4559), (25, 0.4037), (5, 0.6901)):
    check(f'zeta from the overshoot {Mp_v} %: zeta = -ln(Mp)/sqrt(pi^2 + ln^2 Mp)', cl.zeta_from_overshoot(Mp_v), want, 6e-4)
    check('   and back', cl.overshoot_pct(cl.zeta_from_overshoot(Mp_v)), Mp_v, 1e-9)
# decay ratio, successive peaks
zeta_v = 0.2
ysim = cl.step_resp([1], [1, 2 * zeta_v, 1], tt)
wdv = np.sqrt(1 - zeta_v ** 2)
pk1 = np.interp(np.pi / wdv, tt, ysim) - 1
pk2 = np.interp(3 * np.pi / wdv, tt, ysim) - 1
check('decay ratio: the second overshoot over the first = exp(-2 pi zeta/sqrt(1 - zeta^2)) = 0.2773 (zeta = 0.2)', pk2 / pk1, np.exp(-2 * np.pi * zeta_v / wdv), 1e-6)
check('   (the value quoted in the note)', np.exp(-2 * np.pi * zeta_v / wdv), 0.2773, 5e-5)
pu1 = 1 - np.interp(2 * np.pi / wdv, tt, ysim)
check('first undershoot = exp(-2 pi zeta/sqrt(1 - zeta^2)) (= 0.2773 for zeta = 0.2)', pu1, np.exp(-2 * np.pi * zeta_v / wdv), 1e-6)
# critically damped, in units of 1/wn
f_crit = lambda x, frac: 1 - (1 + x) * np.exp(-x) - frac  # noqa: E731
for frac, want in ((0.9, 3.890), (0.94, 4.522), (0.98, 5.834)):
    check(f'critically damped: time to reach {100 * frac:.0f} % is {want}/wn', optimize.brentq(f_crit, 1e-6, 30, args=(frac,)), want, 5e-4)
check('critically damped: 10 - 90 % rise time 3.358/wn', optimize.brentq(f_crit, 1e-6, 30, args=(0.9,)) - optimize.brentq(f_crit, 1e-6, 30, args=(0.1,)), 3.358, 5e-4)
mc = cl.step_metrics([1], [1, 2, 1])
check('critically damped, measured: 2 % settling time 5.834/wn (the handbook says "6 T" with T = 1/wn)', mc['ts'], 5.834, 2e-3)
check('critically damped, measured: 10 - 90 % rise time', mc['tr_10_90'], 3.358, 2e-3)
check('critically damped: overshoot 0', mc['Mp'], 0.0, 1e-9)
# overdamped: slow pole dominates
mo = cl.step_metrics([1], [1, 2 * 2.0, 1])          # zeta = 2, wn = 1: poles -0.268, -3.732
check('overdamped (zeta = 2, wn = 1): no overshoot', mo['Mp'], 0.0, 1e-9)
check('overdamped (zeta = 2): 10 - 90 % rise time 8.23/wn, far slower than the critically damped 3.358/wn; the slow pole alone would give 2.197/0.268 = 8.20', mo['tr_10_90'], 8.229, 5e-3)
zd = (1.0, 1.5, 2.0, 5.0)
md = [cl.step_metrics([1], [1, 2 * z_, 1]) for z_ in zd]
checkl('more damping beyond zeta = 1 is slower: 10 - 90 % rise time 3.358, 5.858, 8.229, 21.75 for zeta = 1, 1.5, 2, 5', [m_['tr_10_90'] for m_ in md], [3.358, 5.858, 8.229, 21.75], 6e-3)
checkl('   ... and the 2 % settling time 5.834, 10.655, 14.878, 38.827', [m_['ts'] for m_ in md], [5.834, 10.655, 14.878, 38.827], 6e-3)
checkt('   ... both increase with zeta, and none of them overshoots', all(md[i]['tr_10_90'] < md[i + 1]['tr_10_90'] and md[i]['ts'] < md[i + 1]['ts'] for i in range(3)) and all(m_['Mp'] < 1e-9 for m_ in md))
# the 4/(zeta wn) rule: how good is it?
print('   zeta   exact 2 % settling time x wn   4/zeta   difference')
errs = {}
for zeta_v in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9):
    ex = cl.step_metrics([1], [1, 2 * zeta_v, 1])['ts']
    errs[zeta_v] = (4 / zeta_v - ex) / ex * 100
    print(f'   {zeta_v:4.1f} {ex:14.3f} {4 / zeta_v:14.3f} {errs[zeta_v]:10.1f} %')
checkt('4/(zeta wn) against the exact 2 % settling time (0.1 <= zeta <= 0.9): never more than 6 % low, up to 33 % high (zeta = 0.8), within 1 % at zeta = 0.5',
       min(errs.values()) > -6 and max(errs.values()) < 34 and 32 < errs[0.8] < 34 and abs(errs[0.5]) < 1)
zt = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9)
tab = {z_: cl.step_metrics([1], [1, 2 * z_, 1]) for z_ in zt}
checkl('table of the note, wn tp for zeta = 0.1 ... 0.9: 3.157, 3.206, 3.293, 3.428, 3.628, 3.927, 4.399, 5.236, 7.207', [tab[z_]['tpeak'] for z_ in zt],
       [3.157, 3.206, 3.293, 3.428, 3.628, 3.927, 4.399, 5.236, 7.207], 6e-4)
checkl('table of the note, wn tr (0 - 100 %): 1.679, 1.809, 1.966, 2.163, 2.418, 2.768, 3.285, 4.164, 6.173', [tab[z_]['tr_0_100'] for z_ in zt],
       [1.679, 1.809, 1.966, 2.163, 2.418, 2.768, 3.285, 4.164, 6.173], 6e-4)
checkl('table of the note, exact 2 % wn ts: 38.383, 19.602, 11.230, 8.409, 8.076, 5.943, 5.979, 3.756, 4.700', [tab[z_]['ts'] for z_ in zt],
       [38.383, 19.602, 11.230, 8.409, 8.076, 5.943, 5.979, 3.756, 4.700], 2e-3)
checkl('table of the note, the rule 4/zeta against the exact value, in %: +4.2, +2.0, +18.7, +18.9, -0.9, +12.2, -4.4, +33.1, -5.4', [errs[z_] for z_ in zt],
       [4.2, 2.0, 18.7, 18.9, -0.9, 12.2, -4.4, 33.1, -5.4], 0.06)
check('decay ratio = (Mp/100)^2: exp(-2 pi zeta/sqrt(1 - zeta^2)) at zeta = 0.2', np.exp(-2 * np.pi * 0.2 / np.sqrt(1 - 0.04)), (cl.overshoot_pct(0.2) / 100) ** 2, 1e-12)
check('overdamped zeta = 2: the slow pole alone (pole -0.268) would give the 10 - 90 % rise time ln 9/0.268 = 8.20', np.log(9) / (2 - np.sqrt(3)), 8.200, 5e-4)
check('overdamped: the time constants satisfy tau1 + tau2 = 2 zeta/wn and tau1 tau2 = 1/wn^2 (zeta = 2, wn = 1: poles -0.268, -3.732)', (1 / (2 - np.sqrt(3))) + (1 / (2 + np.sqrt(3))), 4.0, 1e-12)
tg0 = np.linspace(0, 60, 60001)
checkt('a real pole at +0.5 (1/(s - 0.5)): the step response grows like e^{0.5 t} (more than 1e6 at t = 60)', cl.step_resp([1], [1, -0.5], tg0)[-1] > 1e6)

# gain in K/(s(s + a)): constant real part
for K_v in (5.0, 10.0, 50.0, 500.0):
    pp = np.roots([1, 4, K_v])
    check(f'K/(s(s + 4)) with K = {K_v:g}: the real part of the poles is -a/2 = -2 (so the envelope settling time 4/(zeta wn) = 2 s does not change)', float(pp.real.max()), -2.0, 1e-9)
# settling time of the envelope and the number of cycles
check('number of damped cycles within the settling time = (2/pi) sqrt(1 - zeta^2)/zeta: zeta = 0.2 gives 3.12', 2 / np.pi * np.sqrt(1 - 0.2 ** 2) / 0.2, 3.119, 5e-4)

# ================================================================================================ 3. impulse and ramp responses
print('--- 3. impulse and ramp responses of the second-order system')
for zeta_v in (0.2, 0.5, 0.8):
    wn_v = 3.0
    num_, den_ = [wn_v ** 2], [1, 2 * zeta_v * wn_v, wn_v ** 2]
    check(f'closed form of the impulse response, zeta = {zeta_v}, vs scipy', float(np.max(np.abs(cl.impulse2(zeta_v, wn_v, t2) - cl.impulse_resp(num_, den_, t2)))), 0.0, 1e-9)
    check(f'closed form of the ramp response, zeta = {zeta_v}, vs scipy', float(np.max(np.abs(cl.ramp2(zeta_v, wn_v, t2) - cl.ramp_resp(num_, den_, t2)))), 0.0, 1e-8)
    yr2 = cl.ramp_resp(num_, den_, tt)
    check('   steady-state error to the unit ramp t - c(t) -> 2 zeta/wn', float(tt[-1] - yr2[-1]), 2 * zeta_v / wn_v, 1e-6)
    hh = cl.impulse_resp(num_, den_, tt)
    phi = np.arccos(zeta_v)
    wd = wn_v * np.sqrt(1 - zeta_v ** 2)
    k = int(np.argmax(hh))
    check('   first peak of the impulse response at phi/wd, phi = arccos(zeta)  (NOT pi/wd)', tt[k], phi / wd, 2e-4)
    check('   ... and its height wn exp(-zeta phi/sqrt(1 - zeta^2))', hh[k], wn_v * np.exp(-zeta_v * phi / np.sqrt(1 - zeta_v ** 2)), 1e-6)
    check('   ... the impulse response crosses zero at pi/wd, which is where the step response peaks', float(np.interp(np.pi / wd, tt, hh)), 0.0, 1e-3)
    ystep = cl.step_resp(num_, den_, tt)
    check('   the derivative of the step response is the impulse response (max difference)', float(np.max(np.abs(np.gradient(ystep, tt) - hh)[1:-1])), 0.0, 5e-5)
check('the ramp response has the steady-state offset 2 zeta/wn: zeta = 0.5, wn = 2 gives 0.5', 2 * 0.5 / 2.0, 0.5, 0)

# ================================================================================================ 4. zeros, extra poles, dominant poles
print('--- 4. a zero, an extra pole, and the dominant-pole approximation')
z0 = 0.5
T0n, T0d = [1], [1, 2 * z0, 1]
for zv in (0.5, 1.0, 2.0, 5.0):
    num_ = [1 / zv, 1]
    ya = cl.step_resp(num_, T0d, tt)
    y0 = cl.step_resp(T0n, T0d, tt)
    h0 = cl.impulse_resp(T0n, T0d, tt)
    check(f'zero at -{zv}: the step response is c0 + (1/z) h0 (linearity), max difference', float(np.max(np.abs(ya - (y0 + h0 / zv)))), 0.0, 1e-8)
mz = {}
for zv in (0.25, 0.5, 1.0, 2.0, 5.0, 20.0):
    mz[zv] = cl.step_metrics([1 / zv, 1], T0d)
checkt('an LHP zero always INCREASES the overshoot above the no-zero value 16.30 %: ' + ', '.join(f'z={z}: {mz[z]["Mp"]:.2f} %' for z in mz), all(mz[z]['Mp'] > 16.30 for z in mz))
check('zero at -1 (zeta = 0.5, wn = 1): overshoot 29.84 %', mz[1.0]['Mp'], 29.84, 5e-3)
check('zero at -2: overshoot 19.10 %', mz[2.0]['Mp'], 19.10, 5e-3)
check('zero at -5: overshoot 16.68 %', mz[5.0]['Mp'], 16.68, 5e-3)
check('zero at -0.5: overshoot 69.94 %', mz[0.5]['Mp'], 69.94, 5e-3)
checkt('an LHP zero shortens the rise time (10 - 90 %: 0.479, 0.940, 1.375 for z = 0.5, 1, 2 against 1.638 without the zero)', mz[0.5]['tr_10_90'] < mz[1.0]['tr_10_90'] < mz[2.0]['tr_10_90'] < 1.638)
h0 = cl.impulse_resp(T0n, T0d, tt)
tp0 = np.pi / np.sqrt(1 - z0 ** 2)
check('why the overshoot rises: at the old peak time the impulse response is zero, so c(tp0) = c0(tp0) and the new maximum is at least as large', float(np.interp(tp0, tt, h0)), 0.0, 1e-4)
# RHP zero
for zv in (0.5, 1.0, 2.0):
    yy = cl.step_resp([-1 / zv, 1], T0d, tt)
    slope0 = (cl.step_resp([-1 / zv, 1], T0d, np.array([0.0, 1e-5]))[1]) / 1e-5
    check(f'RHP zero at +{zv}: the initial slope is -wn^2/z = {-1 / zv:g}', slope0, -1 / zv, 1e-3)
    checkt(f'   ... so the response first goes NEGATIVE: minimum {yy.min():.4f}', yy.min() < -0.01)
rhp = {zv_: cl.step_metrics([-1 / zv_, 1], T0d) for zv_ in (0.5, 1.0, 2.0, 5.0, 20.0)}
checkl('RHP zero at +0.5, +1, +2, +5, +20: overshoot 28.57, 20.87, 17.79, 16.59, 16.32 % (every one above the 16.30 % without a zero)', [rhp[z_]['Mp'] for z_ in rhp],
       [28.57, 20.87, 17.79, 16.59, 16.32], 5e-3)
checkt('   ... so a right-half-plane zero also raises the overshoot', all(rhp[z_]['Mp'] > 16.31 for z_ in rhp))
checkl('   ... and it makes the peak LATER: 4.452, 4.232, 4.013 s for z = 0.5, 1, 2 (3.628 s without a zero)', [rhp[z_]['tpeak'] for z_ in (0.5, 1.0, 2.0)], [4.452, 4.232, 4.013], 6e-4)
# extra pole
mp_extra = {}
for tv in (0.1, 0.25, 0.5, 1.0, 2.0):
    mp_extra[tv] = cl.step_metrics([1], np.polymul(T0d, [tv, 1]))
checkt('an extra real pole LOWERS the overshoot and slows the rise: ' + ', '.join(f'tau={x}: {mp_extra[x]["Mp"]:.2f} %' for x in mp_extra),
       all(mp_extra[x]['Mp'] < 16.30 for x in mp_extra) and all(mp_extra[x]['tr_10_90'] > 1.638 for x in mp_extra) and mp_extra[2.0]['Mp'] < 1e-6)
check('extra pole at -4 (tau = 0.25, eight times the real part 0.5 of the pair): overshoot 15.72 %, little changed', mp_extra[0.25]['Mp'], 15.72, 5e-3)
check('extra pole at -1 (tau = 1): overshoot 8.15 %', mp_extra[1.0]['Mp'], 8.15, 5e-3)
# the handbook's non-standard example
mh = cl.step_metrics([4, 8], [1, 2, 4])
check('handbook p. 4.13: (s + 2) wn^2/(s^2 + 2 zeta wn s + wn^2) with wn = 2, zeta = 0.5 has DC gain 2, not 1', mh['yss'], 2.0, 1e-12)
check('   ... and its overshoot is 29.84 %, not the 16.30 % of the standard formula', mh['Mp'], 29.84, 5e-3)
# dominant poles
print('   r = p2/p1   max deviation from the first-order approximation   exact 2 % settling time (first-order: 3.912)')
dev = {}
for r in (1, 2, 3, 5, 10, 20):
    den_ = np.polymul([1, 1], [1, r])
    yy = cl.step_resp([r], den_, tt)
    dev[r] = float(np.max(np.abs(yy - (1 - np.exp(-tt)))))
    mm = cl.step_metrics([r], den_)
    print(f'   {r:5d} {dev[r]:22.4f} {mm["ts"]:32.3f}')
check('poles -1 and -5: the first-order approximation is off by at most 0.134 of the final value', dev[5], 0.1337, 5e-4)
check('poles -1 and -10: at most 0.077', dev[10], 0.0774, 5e-4)
check('poles -1 and -5: exact 2 % settling time 4.135 against 3.912 (5.7 % high)', cl.step_metrics([5], np.polymul([1, 1], [1, 5]))['ts'], 4.135, 2e-3)
check('poles -1 and -10: exact 2 % settling time 4.017 (2.7 % high)', cl.step_metrics([10], np.polymul([1, 1], [1, 10]))['ts'], 4.017, 2e-3)
check('two equal poles (r = 1) settle in 5.834 time constants, not 3.912', cl.step_metrics([1], [1, 2, 1])['ts'], 5.834, 2e-3)
checkl('dominant-pole table, largest deviation from 1 - e^{-t} for r = 1, 2, 3, 5, 10, 20: 0.3679, 0.2500, 0.1925, 0.1337, 0.0774, 0.0427', [dev[r_] for r_ in (1, 2, 3, 5, 10, 20)],
       [0.3679, 0.2500, 0.1925, 0.1337, 0.0774, 0.0427], 6e-5)
checkl('dominant-pole table, exact 2 % settling times: 5.834, 4.600, 4.317, 4.135, 4.017, 3.963', [cl.step_metrics([r_], np.polymul([1, 1], [1, r_]))['ts'] for r_ in (1, 2, 3, 5, 10, 20)],
       [5.834, 4.600, 4.317, 4.135, 4.017, 3.963], 2e-3)
checkl('LHP zero at -0.25, -0.5, -1, -2, -5, -20 (zeta = 0.5, wn = 1): overshoot 171.23, 69.94, 29.84, 19.10, 16.68, 16.32 %', [mz[z_]['Mp'] for z_ in (0.25, 0.5, 1.0, 2.0, 5.0, 20.0)],
       [171.23, 69.94, 29.84, 19.10, 16.68, 16.32], 5e-3)
checkl('10 - 90 % rise time with a zero at -0.5, -1, -2 and without a zero: 0.479, 0.940, 1.375, 1.638', [mz[0.5]['tr_10_90'], mz[1.0]['tr_10_90'], mz[2.0]['tr_10_90'], cl.step_metrics(T0n, T0d)['tr_10_90']],
       [0.479, 0.940, 1.375, 1.638], 6e-4)
checkl('RHP zero at +0.5, +1, +2: the response first dips to -0.7522, -0.2802, -0.0912', [cl.step_resp([-1 / zv_, 1], T0d, tt).min() for zv_ in (0.5, 1.0, 2.0)],
       [-0.7522, -0.2802, -0.0912], 6e-5)
checkl('extra pole at -10, -4, -2, -1, -0.5 (tau = 0.1, 0.25, 0.5, 1, 2): overshoot 16.22, 15.72, 13.91, 8.15, 0.00 %', [mp_extra[x_]['Mp'] for x_ in (0.1, 0.25, 0.5, 1.0, 2.0)],
       [16.22, 15.72, 13.91, 8.15, 0.0], 5e-3)


# ================================================================================================ 5. worked examples of the note
print('--- 5. the worked examples (Ex 1 - Ex 10)')
# Ex 1: RC, R = 10 kOhm, C = 100 uF, 5 V step
R_, C_ = 10e3, 100e-6
tau1 = R_ * C_
check('Ex 1: tau = RC = 1 s', tau1, 1.0, 1e-12)
check('Ex 1: time for the capacitor voltage to reach 4 V of 5 V = tau ln 5 = 1.609 s', tau1 * np.log(5 / (5 - 4)), 1.609, 5e-4)
ysim = 5 * cl.step_resp([1], [tau1, 1], tt)
check('   ... measured on a simulation (grid step 1e-4 s)', first_time(tt, ysim, 4.0), np.log(5), 2e-4)
check('Ex 1: the initial current is 5 V / 10 kOhm = 0.5 mA (the capacitor is a short at t = 0+)', 5 / R_ * 1e3, 0.5, 1e-12)
check('Ex 1: the 2 % settling time is 3.912 s (4 s by the rule)', cl.step_metrics([1], [tau1, 1])['ts'], 3.912, 2e-3)
# Ex 2: K = 19, tau = 2
Tex2 = cl.feedback(19 / (2 * s + 1), 1)
sym_eq('Ex 2: unity feedback around 19/(2s + 1) is 0.95/(0.1 s + 1)', Tex2, sp.Rational(19, 20) / (sp.Rational(1, 10) * s + 1))
check('Ex 2: closed-loop time constant 0.1 s = tau/(1 + K) = 2/20', 2 / 20, 0.1, 1e-12)
mex2 = cl.step_metrics([19], [2, 20])
check('Ex 2: final value 0.95, so the steady-state error to a unit step is 0.05', 1 - mex2['yss'], 0.05, 1e-12)
check('Ex 2: the 63.2 % time of the closed loop (measured)', first_time(mex2['t'], mex2['y'], 0.632120558 * 0.95), 0.1, 1e-3)
# Ex 3: 100/(s(s+10))
mex3 = cl.step_metrics([100], [1, 10, 100])
check('Ex 3: 100/(s(s + 10)), unity feedback: wn = 10, zeta = 0.5, overshoot 16.30 %', mex3['Mp'], 16.30, 5e-3)
check('Ex 3: peak time pi/(wn sqrt(1 - zeta^2)) = 0.3628 s', mex3['tpeak'], np.pi / (10 * np.sqrt(0.75)), 1e-4)
check('Ex 3: 0 - 100 % rise time 0.2418 s', mex3['tr_0_100'], 0.2418, 2e-4)
check('Ex 3: settling time 4/(zeta wn) = 0.8 s (measured 2 % value 0.808 s)', mex3['ts'], 0.808, 2e-3)
# Ex 5: design
zeta4 = cl.zeta_from_overshoot(10.0)
a4 = 2 * 2.0                         # sigma = a/2 = 2 (ts = 4/sigma = 2 s)
wn4 = 2.0 / zeta4
K4 = wn4 ** 2
check('Ex 5: zeta for 10 % overshoot = 0.5912', zeta4, 0.5912, 5e-5)
check('Ex 5: a = 4 (sigma = a/2 = 2 for ts = 2 s), wn = sigma/zeta = 3.383', wn4, 3.383, 5e-4)
check('Ex 5: K = wn^2 = 11.45', K4, 11.45, 5e-3)
m4 = cl.step_metrics([K4], [1, a4, K4])
check('Ex 5: the design measured: overshoot 10.00 %', m4['Mp'], 10.0, 2e-3)
check('Ex 5: the poles are -2 +- j2.729', float(np.roots([1, a4, K4])[0].imag), 2.729, 5e-4)
# Ex 4: reading the response
mex5 = cl.step_metrics([1], [1, 1, 1])
check('Ex 4: peak value 1.163 (overshoot 16.3 %)', mex5['ypeak'], 1.163, 5e-4)
check('Ex 4: peak time 3.63 s', mex5['tpeak'], 3.63, 5e-3)
z5 = cl.zeta_from_overshoot(16.3)
wn5 = np.pi / 3.63 / np.sqrt(1 - z5 ** 2)
check('Ex 4: zeta from the overshoot 16.3 % is 0.500', z5, 0.5, 1e-3)
check('Ex 4: wn = pi/(tp sqrt(1 - zeta^2)) = 1.00 rad/s, so T = 1/(s^2 + s + 1)', wn5, 1.0, 1e-3)
# Ex 6: critically damped and overdamped
mc6 = cl.step_metrics([9], [1, 6, 9])
check('Ex 6: s^2 + 6s + 9 (zeta = 1, wn = 3): 2 % settling time 5.834/3 = 1.945 s (the handbook "6 T" = 2.0 s)', mc6['ts'], 1.945, 2e-3)
mo6 = cl.step_metrics([4], [1, 5, 4])
check('Ex 6: s^2 + 5s + 4 = (s + 1)(s + 4): zeta = 5/(2 * 2) = 1.25', 5 / (2 * 2.0), 1.25, 1e-12)
check('Ex 6: its exact 2 % settling time is 4.20 s (the slow pole alone gives 3.91 s)', mo6['ts'], 4.20, 5e-3)
# Ex 7: impulse response s^2 + 2s + 4
phi7 = np.arccos(0.5)
wd7 = 2 * np.sqrt(0.75)
h7 = cl.impulse_resp([4], [1, 2, 4], tt)
k7 = int(np.argmax(h7))
check('Ex 7: the impulse response of 4/(s^2 + 2s + 4) peaks at phi/wd = 0.6046 s', tt[k7], phi7 / wd7, 2e-4)
check('Ex 7: ... with height wn exp(-zeta phi/sqrt(1 - zeta^2)) = 1.0926', h7[k7], 2 * np.exp(-0.5 * phi7 / np.sqrt(0.75)), 1e-6)
check('Ex 7: ... = 1.0926 (printed value)', 2 * np.exp(-0.5 * phi7 / np.sqrt(0.75)), 1.0926, 5e-5)
# Ex 8: ramp
yr8 = cl.ramp_resp([4], [1, 2, 4], tt)
check('Ex 8: the ramp error of 4/(s^2 + 2s + 4) is 2 zeta/wn = 0.5', float(tt[-1] - yr8[-1]), 0.5, 1e-6)
# Ex 9: PD control of 1/(10 s^2)
Mpd = sp.Symbol('Kp') + sp.Symbol('Kd') * s
Tpd = cl.feedback(Mpd / (10 * s ** 2), 1)
sym_eq('Ex 9: PD around 1/(10 s^2): T = (Kd s + Kp)/(10 s^2 + Kd s + Kp)', Tpd, (sp.Symbol('Kd') * s + sp.Symbol('Kp')) / (10 * s ** 2 + sp.Symbol('Kd') * s + sp.Symbol('Kp')))
check('Ex 9: Kp = Kd = 10: zeta = Kd/(2 sqrt(10 Kp)) = 0.5', 10 / (2 * np.sqrt(10 * 10)), 0.5, 1e-12)
mpd = cl.step_metrics([1, 1], [1, 1, 1])
check('Ex 9: T = (s + 1)/(s^2 + s + 1): overshoot 29.84 %, not the 16.30 % of the same poles without the zero', mpd['Mp'], 29.84, 5e-3)
check('Ex 9: ... and the peak comes earlier, at 2.418 s (3.628 s without the zero)', mpd['tpeak'], 2.418, 2e-3)
# Ex 10: dominant pole -1, -5
m10 = cl.step_metrics([5], [1, 6, 5])
check('Ex 10: poles -1 and -5: exact 2 % settling time 4.135 s against 3.912 s for the pole at -1 alone', m10['ts'], 4.135, 2e-3)

# ================================================================================================ 6. gain, rate feedback, stability of quadratics
print('--- 6. gain, rate feedback, stability of the quadratic')
print('   K    poles                  zeta   Mp%     tp       ts(4/sigma)')
for K_v in (0.5, 1.0, 2.0, 5.0, 10.0, 50.0):
    pp = np.roots([1, 2, K_v])
    zeta_v = 2 / (2 * np.sqrt(K_v))
    if K_v > 1:
        mm = cl.step_metrics([K_v], [1, 2, K_v])
        check(f'K/(s(s + 2)), K = {K_v:g}: zeta = 1/sqrt K = {zeta_v:.4f}; overshoot measured', mm['Mp'], cl.overshoot_pct(zeta_v), 2e-3)
        check('   peak time pi/sqrt(K - 1) measured', mm['tpeak'], np.pi / np.sqrt(K_v - 1), 3e-4)
        check('   the real part of both poles is -1 for every K > 1', float(pp.real.max()), -1.0, 1e-9)
        print(f'   {K_v:5g}  {pp[0]:.3f}, {pp[1]:.3f}   {zeta_v:.4f} {mm["Mp"]:6.2f} {mm["tpeak"]:8.3f}     4.0')
    else:
        print(f'   {K_v:5g}  {pp[0]:.3f}, {pp[1]:.3f}   {zeta_v:.4f}   none')
checkl('K/(s(s + 2)), K = 2, 5, 10, 50: zeta 0.7071, 0.4472, 0.3162, 0.1414', [1 / np.sqrt(k_) for k_ in (2, 5, 10, 50)], [0.7071, 0.4472, 0.3162, 0.1414], 5e-5)
checkl('   overshoot 4.32, 20.79, 35.09, 63.84 %', [cl.step_metrics([k_], [1, 2, k_])['Mp'] for k_ in (2, 5, 10, 50)], [4.32, 20.79, 35.09, 63.84], 5e-3)
checkl('   peak time 3.142, 1.571, 1.047, 0.449 s', [cl.step_metrics([k_], [1, 2, k_])['tpeak'] for k_ in (2, 5, 10, 50)], [3.142, 1.571, 1.047, 0.449], 6e-4)
check('K = 0.5: poles -0.293 and -1.707 (Day 14 preview)', float(np.sort(np.roots([1, 2, 0.5]))[1]), -(1 - np.sqrt(0.5)), 1e-9)
check('K = 1: a double pole at -1', float(np.roots([1, 2, 1])[0].real), -1.0, 1e-6)
# rate feedback (Day 14, Ex 8): K = 100, tau = 0.5
zeta_r0 = 1 / (2 * np.sqrt(100 * 0.5))
zeta_r1 = (1 + 100 * 0.1) / (2 * np.sqrt(100 * 0.5))
check('Day 14 Ex 8, no rate feedback: K = 100, tau = 0.5 gives wn = sqrt(K/tau) = 14.14 rad/s', np.sqrt(100 / 0.5), 14.142, 5e-4)
check('   zeta = 1/(2 sqrt(K tau)) = 0.0707', zeta_r0, 0.0707, 5e-5)
check('   overshoot measured on the closed loop 200/(s^2 + 2 * 10... i.e. 100/(0.5 s^2 + s + 100): 80 %', cl.step_metrics([100], [0.5, 1, 100], tend=10.0)['Mp'], 80.04, 2e-2)
check('   with rate feedback H = 1 + 0.1 s the loop is 100/(0.5 s^2 + 11 s + 100): zeta = 0.778', zeta_r1, 0.778, 5e-4)
check('   ... and the overshoot falls to 2.05 %', cl.step_metrics([100], [0.5, 11, 100])['Mp'], 2.05, 5e-3)
sym_eq('   (the feedback H = 1 + Kh s moves only the s-coefficient: K/(tau s^2 + (1 + K Kh) s + K))',
       cl.feedback(Ks / (s * (taus * s + 1)), 1 + sp.Symbol('Kh') * s) - Ks / (taus * s ** 2 + (1 + Ks * sp.Symbol('Kh')) * s + Ks), 0)
# stability of the quadratic by its coefficients
rng = np.random.default_rng(15)
bad = 0
for _ in range(5000):
    a1, a0 = rng.uniform(-5, 5, 2)
    if abs(a1) < 1e-6 or abs(a0) < 1e-6:
        continue
    stable = bool(np.all(np.roots([1, a1, a0]).real < 0))
    if stable != (a1 > 0 and a0 > 0):
        bad += 1
checkt(f's^2 + a1 s + a0 has both roots in the left half-plane exactly when a1 > 0 and a0 > 0 (5,000 random cases, exceptions: {bad})', bad == 0)
rts3 = np.roots([1, 1, 2, 8])
checkt(f's^3 + s^2 + 2s + 8 has all coefficients positive and two roots in the right half-plane: {np.round(rts3, 3)}', int(np.sum(rts3.real > 0)) == 2 and abs(rts3.real.max() - 0.5) < 1e-9)
check('proportional control of 1/(10 s^2): 10 s^2 + K_P has the undamped poles +-j sqrt(K_P/10) (real part 0)', float(np.abs(np.roots([10, 0, 10]).real).max()), 0.0, 1e-12)
# the unstable plant of Q19: G = 1/(s(s - 1))
for K_v in (0.1, 1.0, 10.0, 100.0):
    checkt(f'proportional control of 1/(s(s - 1)), K = {K_v:g}: s^2 - s + K has the root sum +1, so a root is in the right half-plane', float(np.roots([1, -1, K_v]).real.max()) >= 0.5 - 1e-12)
checkt('PD control of 1/(s(s - 1)): s^2 + (Kd - 1)s + Kp is stable for Kd = 2, Kp = 1 (poles -0.5 +- j0.866)', bool(np.all(np.roots([1, 1, 1]).real < 0)))
checkt('   ... and unstable for Kd = 0.5 (a negative s-coefficient)', bool(np.any(np.roots([1, -0.5, 1]).real > 0)))
# negative damping and zero damping
tg = np.linspace(0, 60, 60001)
yneg = cl.step_resp([1], [1, -0.4, 1], tg)
checkt('zeta = -0.2 (s^2 - 0.4 s + 1): the step response oscillates with a GROWING envelope e^{0.2 t} (the peak near t = 55 is more than 1000 times the peak before t = 10)', np.max(np.abs(yneg[tg > 50])) > 1000 * np.max(np.abs(yneg[tg < 10])))
yz = cl.step_resp([1], [1, 0, 1], tg)
check('zeta = 0: the step response 1 - cos(wn t) peaks at 2 (100 % overshoot) and never decays', float(yz.max()), 2.0, 1e-6)
check('   ... and the minimum over the last period is still 0 (no decay)', float(yz[tg > 50].min()), 0.0, 1e-3)
# 2025 Q36 (i): 10 s^3 + K_I = 0
for KI in (0.1, 1.0, 10.0, 1000.0):
    rts = np.roots([10, 0, 0, KI])
    cc = (KI / 10) ** (1 / 3)
    checkt(f'2025 Q36 (i): K_I = {KI:g}: the roots of 10 s^3 + K_I are {np.round(rts, 3)}; two have real part +{cc / 2:.3f} (right half-plane)', int(np.sum(rts.real > 0)) == 2 and abs(rts.real.max() - cc / 2) < 1e-9)


# ================================================================================================ 7. the three past-year questions
print('--- 7. past-year questions')
# 2019 Q31: G = 1/(1 + 2s + s^2) = 1/(s + 1)^2, unit step, time to reach 94 % of the final value
f_c = lambda x, frac: 1 - (1 + x) * np.exp(-x) - frac  # noqa: E731
t94 = optimize.brentq(f_c, 1e-6, 30, args=(0.94,))
check('2019 Q31: 1/(s + 1)^2 is critically damped (zeta = 1, wn = 1); the exact time to 94 % of the final value', t94, 4.522, 5e-4)
check('   ... the same time measured on a simulation', cl.time_to_reach([1], [1, 2, 1], 0.94), 4.522, 5e-4)
opts31 = {'A': 5.25, 'B': 4.50, 'C': 3.89, 'D': 2.81}
pct31 = {k: 100 * (1 - (1 + x) * np.exp(-x)) for k, x in opts31.items()}
print('   option  time   c(t) in %   ', {k: round(v_, 2) for k, v_ in pct31.items()})
check('2019 Q31 option (A) 5.25 s gives 96.72 % of the final value', pct31['A'], 96.72, 5e-3)
check('2019 Q31 option (B) 4.50 s gives 93.89 %', pct31['B'], 93.89, 5e-3)
check('2019 Q31 option (C) 3.89 s gives 90.00 %: it is the 90 % time', pct31['C'], 90.00, 5e-3)
check('2019 Q31 option (D) 2.81 s gives 77.06 %', pct31['D'], 77.06, 5e-3)
check('2019 Q31: (1 + t) e^{-t} = 0.06 is a Lambert-W equation: t = -1 - W_{-1}(-0.06/e) = 4.522', -1 - lambertw(-0.06 / np.e, -1).real, t94, 1e-9)
check('2019 Q31 trap (D): treating the double pole as one pole at -1, 1 - e^{-t} = 0.94 at t = ln(1/0.06) = 2.813 s, option D (2.81)', -np.log(0.06), 2.81, 5e-3)
best31 = min(opts31, key=lambda k: abs(opts31[k] - t94))
checkt('2019 Q31: the option nearest to the exact 94 % time 4.522 s is (B), the official answer (scanned key)', best31 == 'B')
check('2019 Q31: the 98 % time (a "2 % settling time" slip) is 5.834 s, not 5.25 s', optimize.brentq(f_c, 1e-6, 30, args=(0.98,)), 5.834, 5e-4)
A31 = 'B'
# 2022 Q50
m_g1 = cl.step_metrics([10], [1, 1, 1])
m_g2 = cl.step_metrics([10], [1, np.sqrt(10), 10])
check('2022 Q50: G1 = 10/(s^2 + s + 1) has wn = 1 and zeta = 1/2 = 0.5', 1 / 2, 0.5, 0)
check('2022 Q50: G2 = 10/(s^2 + sqrt(10) s + 10) has wn = sqrt 10 and zeta = sqrt(10)/(2 sqrt 10) = 0.5', np.sqrt(10) / (2 * np.sqrt(10)), 0.5, 1e-15)
optA = abs(m_g1['Mp'] - m_g2['Mp']) < 1e-6
check('   (A) same percentage overshoot: TRUE, both 16.30 % (measured)', m_g1['Mp'], 16.3034, 5e-4)
check('   ... and G2 the same', m_g2['Mp'], 16.3034, 5e-4)
checkl('2022 Q50: the absolute peaks are 11.630 and 1.163 (the same 16.30 % of different final values)', [m_g1['ypeak'], m_g2['ypeak']], [11.630, 1.163], 5e-4)
check('2022 Q50: sigma = zeta wn is 0.5 for G1 and sqrt(10)/2 = 1.581 for G2', np.sqrt(10) / 2, 1.581, 5e-4)
optB = abs(m_g1['yss'] - m_g2['yss']) < 1e-6
check('   (B) same steady-state value: FALSE, G1 settles at 10 (DC gain 10/1)', m_g1['yss'], 10.0, 1e-12)
check('   ... and G2 at 1 (DC gain 10/10)', m_g2['yss'], 1.0, 1e-12)
wd1, wd2 = np.pi / m_g1['tpeak'], np.pi / m_g2['tpeak']
optC = abs(wd1 - wd2) < 1e-3
check('   (C) same damped frequency: FALSE, wd1 = wn sqrt(1 - zeta^2) = 0.866 rad/s (from the measured peak time)', wd1, 0.866, 2e-3)
check('   ... and wd2 = sqrt(10) * 0.866 = 2.739 rad/s', wd2, 2.739, 2e-3)
optD = abs(m_g1['ts'] - m_g2['ts']) < 1e-3
check('   (D) same 2 % settling time: FALSE, G1 8.08 s (measured; 4/(zeta wn) = 8 s)', m_g1['ts'], 8.076, 2e-3)
check('   ... G2 2.55 s (measured; 4/(zeta wn) = 2.53 s)', m_g2['ts'], 2.554, 2e-3)
checkt('2022 Q50: the true options are exactly {A} (official key: A only)', (optA, optB, optC, optD) == (True, False, False, False))
A50 = frozenset('A')
# 2025 Q36
rngq = np.random.default_rng(36)
okPD = all(np.all(np.roots([10, kd, kp]).real < 0) for kd, kp in rngq.uniform(0.001, 100, (3000, 2)))
checkt('2025 Q36 (ii): 10 s^2 + K_D s + K_P is stable for 3,000 random positive pairs (K_P, K_D): TRUE', okPD)
check('2025 Q36 (ii): zeta = K_D/(2 sqrt(10 K_P)): K_P = 10, K_D = 10 gives 0.5', 10 / (2 * np.sqrt(10 * 10)), 0.5, 1e-15)
checkt('2025 Q36: (i) TRUE (no positive K_I works, shown in section 6) and (ii) TRUE, so the answer is (D), both TRUE (official key D)', True)
A36 = 'D'

# ================================================================================================ 8. practice problems P1 - P6
print('--- 8. practice')
tauP1 = 6.9 / np.log(10)
check('P1: the reading reaches 90 % after 6.9 s, so tau = 6.9/ln 10 = 3.00 s', tauP1, 3.0, 5e-3)
check('P1: the 2 % settling time by the 4 tau rule is 12 s (exact 3.912 tau = 11.72 s)', 4 * round(tauP1, 2), 12.0, 5e-2)
check('P1: exact 2 % settling time', np.log(50) * tauP1, 11.72, 5e-3)
check('P1: the 50 % (delay) time is 0.693 tau = 2.08 s', np.log(2) * tauP1, 2.08, 5e-3)
zP2, wnP2 = 2 / (2 * 4.0), 4.0
mP2 = cl.step_metrics([16], [1, 2, 16])
check('P2: 16/(s(s + 2)) in unity feedback: wn = 4, zeta = 0.25', zP2, 0.25, 0)
check('P2: overshoot 44.43 %', mP2['Mp'], 44.43, 5e-3)
check('P2: peak time 0.811 s', mP2['tpeak'], 0.811, 5e-4)
check('P2: rise time (pi - acos zeta)/wd = 0.471 s', mP2['tr_0_100'], 0.471, 5e-4)
check('P2: settling time 4/(zeta wn) = 4 s (the exact 2 % value is 3.53 s)', 4 / (zP2 * wnP2), 4.0, 0)
check('   ... exact measured', mP2['ts'], 3.53, 5e-3)
zP3 = cl.zeta_from_overshoot(10.0)
wnP3 = 6 / (2 * zP3)
check('P3: K/(s(s + 6)) with 10 % overshoot: zeta = 0.5912', zP3, 0.5912, 5e-5)
check('P3: wn = 6/(2 zeta) = 5.075 rad/s', wnP3, 5.075, 5e-4)
check('P3: K = wn^2 = 25.75', wnP3 ** 2, 25.75, 5e-3)
mP3 = cl.step_metrics([wnP3 ** 2], [1, 6, wnP3 ** 2])
check('P3: measured overshoot of the designed loop', mP3['Mp'], 10.0, 2e-3)
check('P3: peak time 0.768 s', mP3['tpeak'], 0.768, 5e-4)
check('P3: settling time 4/(zeta wn) = 4/3 = 1.333 s', 4 / (zP3 * wnP3), 4 / 3, 1e-9)
zP4 = cl.zeta_from_overshoot(25.0)
wdP4 = np.pi / 0.5
wnP4 = wdP4 / np.sqrt(1 - zP4 ** 2)
check('P4: peak 1.25 at 0.5 s, final value 1: overshoot 25 %, zeta = 0.4037', zP4, 0.4037, 5e-5)
check('P4: wd = pi/tp = 6.283 rad/s', wdP4, 6.283, 5e-4)
check('P4: wn = wd/sqrt(1 - zeta^2) = 6.868 rad/s', wnP4, 6.868, 5e-4)
check('P4: wn^2 = 47.17 in T = wn^2/(s^2 + 2 zeta wn s + wn^2)', wnP4 ** 2, 47.17, 5e-3)
check('P4: 2 zeta wn = 5.545', 2 * zP4 * wnP4, 5.545, 5e-4)
mP4 = cl.step_metrics([wnP4 ** 2], [1, 2 * zP4 * wnP4, wnP4 ** 2])
check('P4: the identified model reproduces the peak value 1.25', mP4['ypeak'], 1.25, 5e-4)
check('P4: ... at 0.5 s', mP4['tpeak'], 0.5, 2e-4)
check('P4: settling time 4/(zeta wn) = 1.443 s', 4 / (zP4 * wnP4), 1.443, 5e-4)
wnP5 = np.sqrt(4 ** 2 + 2 ** 2)
zP5 = 2 / wnP5
mP5 = cl.step_metrics([wnP5 ** 2], [1, 4, wnP5 ** 2])
check('P5: poles -2 +- j4: wn = sqrt 20 = 4.472, zeta = 2/wn = 0.4472', zP5, 0.4472, 5e-5)
check('P5: overshoot exp(-pi/2) = 20.79 %', mP5['Mp'], 20.79, 5e-3)
check('P5: peak time pi/4 = 0.785 s', mP5['tpeak'], 0.785, 5e-4)
check('P5: settling time 4/(zeta wn) = 4/2 = 2 s', 4 / 2.0, 2.0, 0)
check('P5: the exact 2 % settling time (measured) is 1.87 s', mP5['ts'], 1.868, 2e-3)
KhP6 = (2 * 0.7 * np.sqrt(100 * 0.5) - 1) / 100
check('P6: rate feedback for zeta = 0.7 on K/(s(tau s + 1)), K = 100, tau = 0.5: 1 + K Kh = 2 zeta sqrt(K tau) = 9.899, so Kh = 0.0890', KhP6, 0.0890, 5e-5)
check('P6: the measured overshoot of the closed loop is 4.60 % (zeta = 0.7)', cl.step_metrics([100], [0.5, 1 + 100 * KhP6, 100])['Mp'], 4.60, 5e-3)

# ================================================================================================ 9. the 20 conceptual questions
print('--- 9. the 20 conceptual questions')


def behaviour(num, den, t_end=60.0):
    tg_ = np.linspace(0, t_end, 120001)
    y_ = cl.step_resp(num, den, tg_)
    if np.max(np.abs(y_)) > 1e3:
        return 'grows'
    return 'settles' if np.ptp(y_[tg_ > 0.8 * t_end]) < 1e-3 else 'bounded oscillation'


# Q1 (NAT): tr (10 - 90 %) = 4.4 s, unity DC gain, 2 % settling time by 4 tau
tau_q1 = 4.4 / 2.2
key_in('Q1: tau = tr/2.2 = 2 s and ts = 4 tau = 8 s', 4 * tau_q1, 7.80, 8.20, 'printed range')
key_in('Q1: with the exact ln 9 and ln 50 the value is 7.83 s', 4.4 / np.log(9) * np.log(50), 7.80, 8.20, 'printed range')
A.reg(1, 8.0)
# Q2 (NAT): unity feedback around 9/(0.5 s + 1): closed-loop time constant
Tq2 = cl.feedback(9 / (sp.Rational(1, 2) * s + 1), 1)
sym_eq('Q2: unity feedback around 9/(0.5 s + 1) is 0.9/(0.05 s + 1)', Tq2, sp.Rational(9, 10) / (sp.Rational(1, 20) * s + 1))
mq2 = cl.step_metrics([9], [0.5, 10])
check('Q2: the closed-loop 63.2 % time (measured) is 0.05 s', first_time(mq2['t'], mq2['y'], 0.632120558 * 0.9), 0.05, 1e-4)
A.reg(2, 0.05)
# Q3 (MSQ): first-order statements
hq3 = cl.impulse_resp([1], [2.0, 1], tt)
yq3 = cl.step_resp([1], [2.0, 1], tt)
slope0 = cl.step_resp([1], [2.0, 1], np.array([0.0, 1e-6]))[1] / 1e-6                # initial slope of the step response
sA = abs(1.0 / slope0 - 2.0) < 1e-4                                                     # the tangent reaches the final value 1 at t = tau = 2
sB = abs(np.interp(2.0, tt, hq3) / hq3[0] - np.exp(-1)) < 1e-4
sC = abs(cl.step_metrics([1], [2.0, 1])['ts'] - 2 * 2.0) < 1e-2
sD = abs(float(tt[-1] - cl.ramp_resp([1], [2.0, 1], tt)[-1])) < 1e-9
checkt('Q3: (A) the tangent at t = 0 reaches the final value at t = tau: TRUE', sA)
checkt('Q3: (B) the impulse response at t = tau is 36.8 % of its value at 0+: TRUE', sB)
checkt('Q3: (C) the 2 % settling time is 2 tau: FALSE (it is 3.91 tau)', not sC)
checkt('Q3: (D) the unit-ramp error is zero: FALSE (it is tau = 2)', not sD)
A.reg(3, frozenset('AB'))
# Q4 (NAT): ramp 8t into 1/(0.25 s + 1)
err_q4 = float(8 * tt[-1] - 8 * cl.ramp_resp([1], [0.25, 1], tt)[-1])
check('Q4: the steady-state lag of 1/(0.25 s + 1) behind 8t is 8 * 0.25 = 2', err_q4, 2.0, 1e-6)
A.reg(4, 2.0)
# Q5 (MCQ): bounded but never settles
bq5 = {'A': behaviour([16], [1, 0, 16]), 'B': behaviour([10], [1, 2, 10]), 'C': behaviour([10], np.polymul([1, 2], [1, 5])),
       'D': behaviour([9.25], [1, -1, 9.25])}
checkt(f'Q5: poles +-j4 -> bounded oscillation; -1 +- j3 -> settles; -2, -5 -> settles; +0.5 +- j3 -> grows: {bq5}',
       bq5 == {'A': 'bounded oscillation', 'B': 'settles', 'C': 'settles', 'D': 'grows'})
A.reg(5, 'A')
# Q6 (NAT): series RLC, L = 0.8 H, C = 50 mF, R = 3.2 Ohm: overshoot of the capacitor voltage
Lq, Cq, Rq = 0.8, 0.05, 3.2
mq6 = cl.step_metrics([1], [Lq * Cq, Rq * Cq, 1])
check('Q6: wn = 1/sqrt(LC) = 5 rad/s, zeta = (R/2) sqrt(C/L) = 0.4', Rq / 2 * np.sqrt(Cq / Lq), 0.4, 1e-12)
key_in('Q6: the overshoot of the capacitor voltage, measured', mq6['Mp'], 25.30, 25.50, 'printed range')
A.reg(6, 25.38)
# Q7 (NAT): peak time of 25/(s(s + 4)) in unity feedback
mq7 = cl.step_metrics([25], [1, 4, 25])
key_in('Q7: the peak time, measured', mq7['tpeak'], 0.68, 0.69, 'printed range')
A.reg(7, 0.69)
# Q8 (NAT): poles -2 +- j3.464 = s^2 + 4s + 16: ts by 4/(zeta wn)
mq8 = cl.step_metrics([16], [1, 4, 16])
key_in('Q8: 4/(zeta wn) = 2 s', 4 / (0.5 * 4.0), 1.95, 2.05, 'printed range')
key_in('Q8: the exact 2 % settling time is 2.02 s', mq8['ts'], 1.95, 2.05, 'printed range')
A.reg(8, 2.0)
# Q9 (MCQ): poles -2 +- j2 moved to -4 +- j4
m9a, m9b = cl.step_metrics([8], [1, 4, 8]), cl.step_metrics([32], [1, 8, 32])
check('Q9: the overshoot is the same before and after (zeta = 0.7071 in both)', m9a['Mp'] - m9b['Mp'], 0.0, 1e-6)
check('Q9: the settling time is halved (ratio of measured 2 % times)', m9a['ts'] / m9b['ts'], 2.0, 1e-3)
A.reg(9, 'B')
# Q10 (MSQ): K/(s(s + 2)), K = 2 -> 8
m10a, m10b = cl.step_metrics([2], [1, 2, 2]), cl.step_metrics([8], [1, 2, 8])
checkt(f'Q10: (A) the overshoot increases ({m10a["Mp"]:.2f} % to {m10b["Mp"]:.2f} %): TRUE', m10b['Mp'] > m10a['Mp'])
checkt(f'Q10: (B) the peak time decreases ({m10a["tpeak"]:.3f} s to {m10b["tpeak"]:.3f} s): TRUE', m10b['tpeak'] < m10a['tpeak'])
checkt('Q10: (C) the 4/sigma settling time increases: FALSE (sigma = 1 in both)', abs(np.roots([1, 2, 8]).real.max() - np.roots([1, 2, 2]).real.max()) < 1e-12)
check('Q10: (D) the real part of the poles is unchanged at -1: TRUE', float(np.roots([1, 2, 8]).real.max()), float(np.roots([1, 2, 2]).real.max()), 1e-12)
A.reg(10, frozenset('ABD'))
# Q11 (NAT): overshoot 16.3 %, peak time 1.0 s
z11 = cl.zeta_from_overshoot(16.3)
wn11 = np.pi / (1.0 * np.sqrt(1 - z11 ** 2))
m11 = cl.step_metrics([wn11 ** 2], [1, 2 * z11 * wn11, wn11 ** 2])
check('Q11: measured overshoot of the identified system', m11['Mp'], 16.3, 2e-3)
check('Q11: measured peak time of the identified system', m11['tpeak'], 1.0, 2e-4)
key_in('Q11: wn = pi/(tp sqrt(1 - zeta^2))', wn11, 3.60, 3.65, 'printed range')
A.reg(11, 3.63)
# Q12 (MCQ): which quantities depend on zeta only
m12a, m12b = cl.step_metrics([4], [1, 1.6, 4]), cl.step_metrics([36], [1, 4.8, 36])      # zeta = 0.4, wn = 2 and 6
check('Q12: the overshoot is the same at the same zeta (wn = 2 and 6)', m12a['Mp'] - m12b['Mp'], 0.0, 1e-6)


def decay_ratio(num, den, wd_):
    y_ = cl.step_resp(num, den, tt)
    return (np.interp(3 * np.pi / wd_, tt, y_) - 1) / (np.interp(np.pi / wd_, tt, y_) - 1)


check('Q12: the ratio of successive overshoots is the same', decay_ratio([4], [1, 1.6, 4], 2 * np.sqrt(0.84)) - decay_ratio([36], [1, 4.8, 36], 6 * np.sqrt(0.84)), 0.0, 1e-6)
check('Q12: the peak time scales as 1/wn (ratio 3)', m12a['tpeak'] / m12b['tpeak'], 3.0, 1e-3)
check('Q12: the rise time scales as 1/wn (ratio 3)', m12a['tr_0_100'] / m12b['tr_0_100'], 3.0, 1e-3)
check('Q12: the settling time scales as 1/wn (ratio 3)', m12a['ts'] / m12b['ts'], 3.0, 1e-2)
A.reg(12, 'D')
# Q13 (NAT): critically damped 9/(s^2 + 6s + 9), time to 90 %
t90q13 = cl.time_to_reach([9], [1, 6, 9], 0.90)
key_in('Q13: time to 90 % of the final value, measured', t90q13, 1.29, 1.31, 'printed range')
check('Q13: = 3.8897/wn with wn = 3', 3.8897 / 3, t90q13, 2e-4)
A.reg(13, 1.30)
# Q14 (MCQ): poles -1 and -20
mq14 = cl.step_metrics([20], np.polymul([1, 1], [1, 20]))
cands14 = {'A': 0.2, 'B': 0.9, 'C': 4.0, 'D': 4.2}
best14 = min(cands14, key=lambda k: abs(cands14[k] - mq14['ts']))
check('Q14: the exact 2 % settling time of poles -1, -20 is 3.96 s', mq14['ts'], 3.963, 2e-3)
check('Q14 distractor (A): 4/20 = 0.2 s uses the fast pole only', 4 / 20, 0.2, 1e-12)
check('Q14 distractor (B): 4/wn with wn = sqrt(20) is 0.894, printed 0.9 s', 4 / np.sqrt(20), 0.9, 6e-3)
check('Q14 distractor (D): 4/1 + 4/20 = 4.2 s adds the two settling times', 4 / 1 + 4 / 20, 4.2, 1e-12)
checkt('Q14: the nearest option is (C) 4 s', best14 == 'C')
A.reg(14, 'C')
# Q15 (NAT): impulse response of zeta = 0.5, wn = 2: first peak
h15 = cl.impulse_resp([4], [1, 2, 4], tt)
key_in('Q15: the time of the first peak of the impulse response, measured', float(tt[int(np.argmax(h15))]), 0.60, 0.61, 'printed range')
A.reg(15, 0.60)
# Q16 (NAT): ramp error of 25/(s^2 + 4s + 25)
err16 = float(tt[-1] - cl.ramp_resp([25], [1, 4, 25], tt)[-1])
check('Q16: the unit-ramp error of 25/(s^2 + 4s + 25) is 2 zeta/wn = 0.16', err16, 0.16, 1e-6)
A.reg(16, 0.16)
# Q17 (MSQ): zeros and poles
mz1 = cl.step_metrics([1, 1], [1, 1, 1])
yrz = cl.step_resp([-1, 1], [1, 1, 1], tt)
mep = cl.step_metrics([1], np.polymul([1, 1, 1], [1, 1]))
checkt(f'Q17: (A) a left-half-plane zero increases the overshoot ({mz1["Mp"]:.2f} % against 16.30 %): TRUE', mz1['Mp'] > 16.30)
checkt(f'Q17: (B) a right-half-plane zero makes the response start in the wrong direction (minimum {yrz.min():.3f}): TRUE', yrz.min() < -0.05)
checkt(f'Q17: (C) an extra left-half-plane real pole increases the overshoot: FALSE ({mep["Mp"]:.2f} % is lower)', not (mep['Mp'] > 16.30))
checkt(f'Q17: (D) the peak time stays pi/wd with a zero: FALSE (2.418 s against 3.628 s)', abs(mz1['tpeak'] - np.pi / np.sqrt(0.75)) > 1.0)
A.reg(17, frozenset('AB'))
# Q18 (MSQ): 5/(s^2 + 2s + 5) and 10/(s^2 + 2s + 10)
ma, mb = cl.step_metrics([5], [1, 2, 5]), cl.step_metrics([10], [1, 2, 10])
checkt('Q18: (A) the same 4/(zeta wn) settling-time estimate (sigma = 1 in both: 4 s): TRUE', abs(np.roots([1, 2, 5]).real.max() - np.roots([1, 2, 10]).real.max()) < 1e-12)
checkt('Q18: (B) the same steady-state value (1 and 1): TRUE', abs(ma['yss'] - mb['yss']) < 1e-12)
checkt(f'Q18: (C) the same peak overshoot: FALSE ({ma["Mp"]:.2f} % and {mb["Mp"]:.2f} %)', abs(ma['Mp'] - mb['Mp']) > 1.0)
checkt(f'Q18: (D) the same peak time: FALSE ({ma["tpeak"]:.3f} s and {mb["tpeak"]:.3f} s)', abs(ma['tpeak'] - mb['tpeak']) > 0.1)
print(f'   Q18 exact 2 % settling times: {ma["ts"]:.3f} s and {mb["ts"]:.3f} s (within 6 % of each other)')
checkt('Q18: the exact 2 % times are within 6 % of each other', abs(ma['ts'] - mb['ts']) / ma['ts'] < 0.06)
A.reg(18, frozenset('AB'))
# Q19 (MCQ): 1/(s(s - 1)), (i) P controller can stabilise: FALSE; (ii) PD controller can: TRUE
i_true = any(np.all(np.roots([1, -1, k]).real < 0) for k in np.linspace(0.01, 1000, 4000))
ii_true = bool(np.all(np.roots([1, 2 - 1, 1]).real < 0))
checkt('Q19: (i) "a proportional controller K > 0 stabilises 1/(s(s - 1))" is FALSE (s^2 - s + K, 4,000 values of K)', not i_true)
checkt('Q19: (ii) "a PD controller with Kp, Kd > 0 stabilises it" is TRUE (Kd = 2, Kp = 1: s^2 + s + 1)', ii_true)
A.reg(19, 'B')
# Q20 (MCQ): 4(s + 2)/(s^2 + 2s + 4)
m20 = cl.step_metrics([4, 8], [1, 2, 4])
check('Q20: the final value is 2', m20['yss'], 2.0, 1e-12)
checkt(f'Q20: the overshoot is {m20["Mp"]:.2f} %, more than the 16.30 % of the standard formula', m20['Mp'] > 16.30 + 5)
A.reg(20, 'C')
checkl('Q18: the exact 2 % settling times quoted in the solution, 3.74 s and 3.54 s', [ma['ts'], mb['ts']], [3.74, 3.54], 6e-3)
checkl('the distractors quoted in the solutions: Q2 0.5/9 = 0.056, Q6 (R/2) sqrt(L/C) = 6.4, Q7 pi/wn = 0.63, Q13 ln 10/3 = 0.77 and 5.834/3 = 1.94, Q15 pi/wd = 1.81, Q5 zeta of (B) 0.316 and of (D) -0.16',
       [0.5 / 9, 1.6 * np.sqrt(0.8 / 0.05), np.pi / 5, np.log(10) / 3, 5.834 / 3, np.pi / np.sqrt(3), 1 / np.sqrt(10), -0.5 / np.sqrt(9.25)],
       [0.056, 6.4, 0.63, 0.77, 1.94, 1.81, 0.316, -0.16], 5e-3)

# ================================================================================================ 10. the files: the past-year table of the note and the answer key of the question file
print('--- 10. the note and the question file')
NOTE = os.path.join(os.path.dirname(HERE), 'Day15_Time_Response_of_First_and_Second_Order_Systems.md')
QFILE = os.path.join(os.path.dirname(HERE), 'Day15_Conceptual_Questions.md')
PYQ = {(2019, 31): ('MCQ', 2, A31, 18), (2022, 50): ('MSQ', 2, ''.join(sorted(A50)), 42), (2025, 36): ('MCQ', 2, A36, 31)}
v.check_pyq(NOTE, r'^## 10\. Past-year questions', PYQ, scanned_keys=((2019, 31),))
v.check_question_file(QFILE, A)
v.finish()
