"""Re-checks every number in Day16_Steady_State_Error_and_Routh_Hurwitz_Stability.md and Day16_Conceptual_Questions.md.

Run:  python3 verify_day16.py        (needs numpy, scipy and sympy; `pdftotext` is optional, see section 11)

Steady-state errors are MEASURED on simulations of the error transfer function (scipy.signal, matrix exponentials), not produced by the
final-value formula; the formulas are then compared with the measurements. The Routh routine in control_lib.py (exact rational
arithmetic) is compared with numerical root finding on thousands of polynomials whose roots are known. The past-year answers are
checked against the official keys (`02_Previous_Year_Papers/<year>/`); the 2019 and 2021 keys are scanned images, read by eye.
"""
import collections
import itertools
import os
import random
import sys
from fractions import Fraction

import numpy as np
import sympy as sp
from scipy import optimize
from scipy import signal as sg

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import control_lib as cl  # noqa: E402
import vtools as v  # noqa: E402
from vtools import check, checkt, key_in, sym_eq  # noqa: E402

s = cl.s
A = v.Answers()


def checkl(name, got, want, tol):
    """One counted check that every entry of a list quoted in the note equals the measured/computed value within tol."""
    worst = max(abs(g - w) for g, w in zip(got, want))
    checkt(f'{name} (largest difference {worst:.2g})', len(got) == len(want) and worst <= tol)


def lim0(expr, power):
    """lim_{s->0} s^power * expr(s) for a sympy rational function expr; returns a sympy number or oo."""
    return sp.limit(sp.simplify(s ** power * expr), s, 0)


def poly_coeffs(expr):
    return [float(c) for c in sp.Poly(sp.expand(expr), s).all_coeffs()]


def tf_parts(expr):
    num, den = sp.fraction(sp.cancel(sp.together(expr)))
    return poly_coeffs(num), poly_coeffs(den)


T_END = 400.0
tt = np.linspace(0, T_END, 800001)


def e_measured(G, kind, H=1, tend=T_END):
    """Error e = r - b (b = H c) of the loop G, H for the input t^kind / kind!, read at t = tend (simulation of the error transfer function)."""
    num_g, den_g = tf_parts(G)
    num_h, den_h = tf_parts(H)
    # E/R = 1/(1 + G H) = den_g den_h / (den_g den_h + num_g num_h)
    den = np.polyadd(np.polymul(den_g, den_h), np.polymul(num_g, num_h))
    num = np.polymul(den_g, den_h)
    t_ = np.linspace(0, tend, 400001)
    return t_, cl.err_resp(num, den, kind, t_)


# ================================================================================================ 1. the type table, measured
print('--- 1. system type, error constants, the type table (unity feedback), measured by simulation')
G0 = 8 / ((s + 1) * (s + 2))                     # type 0
G1 = 8 / (s * (s + 2))                           # type 1
G2 = 8 * (s + 1) / (s ** 2 * (s + 4))            # type 2
types = {0: G0, 1: G1, 2: G2}
# the closed loops are stable
for n, G in types.items():
    num, den = tf_parts(G)
    cp = np.polyadd(den, num)
    checkt(f'type {n}: the closed loop (characteristic polynomial {np.round(cp, 3).tolist()}) is stable', np.all(np.roots(cp).real < 0))
# error constants by sympy limits
Kp = {n: lim0(G, 0) for n, G in types.items()}
Kv = {n: lim0(G, 1) for n, G in types.items()}
Ka = {n: lim0(G, 2) for n, G in types.items()}
checkt(f'K_p = {Kp[0]}, oo, oo for the types 0, 1, 2', (Kp[0], Kp[1], Kp[2]) == (4, sp.oo, sp.oo))
checkt(f'K_v = 0, {Kv[1]}, oo', (Kv[0], Kv[1], Kv[2]) == (0, 4, sp.oo))
checkt(f'K_a = 0, 0, {Ka[2]}', (Ka[0], Ka[1], Ka[2]) == (0, 0, 2))
# the nine entries of the table: formula against measurement
want = {(0, 0): 1 / (1 + 4), (1, 0): 0.0, (2, 0): 0.0, (1, 1): 1 / 4, (2, 1): 0.0, (2, 2): 1 / 2}
for (n, kind), w in want.items():
    t_, e = e_measured(types[n], kind)
    check(f'type {n}, input t^{kind}/{kind}!: the measured error at t = {T_END:g} s', e[-1], w, 1e-6)
# the infinite entries: the error keeps growing (type 0 ramp, type 0 and 1 parabola)
for (n, kind) in ((0, 1), (0, 2), (1, 2)):
    t_, e = e_measured(types[n], kind, tend=200.0)
    grows = e[-1] > e[len(e) // 2] + 1.0
    checkt(f'type {n}, input t^{kind}/{kind}!: the error grows without bound (e(200) = {e[-1]:.1f} against e(100) = {e[len(e) // 2]:.1f})', grows)
# type 0 ramp: the error grows with slope 1/(1 + Kp)
t_, e = e_measured(G0, 1, tend=200.0)
check('type 0, ramp: the error grows at the rate 1/(1 + K_p) = 0.2', (e[-1] - e[len(e) // 2]) / (t_[-1] - t_[len(t_) // 2]), 0.2, 1e-6)
# a finite error does not depend on when the input is applied (time invariance)
t_, e = e_measured(G1, 1, tend=100.0)
checkt('a finite error is independent of a shift of the input: the ramp error of type 1 is 0.25 at t = 60 and at t = 100', abs(e[np.searchsorted(t_, 60)] - e[-1]) < 1e-9)
# combined input and amplitude
num, den = tf_parts(G1)
E_num, E_den = cl.err_unity(num, den)
t_ = np.linspace(0, 200, 400001)
e_step = cl.err_resp(E_num, E_den, 0, t_)
e_ramp = cl.err_resp(E_num, E_den, 1, t_)
check('type 1 loop, input r = 1 + 2t: e = 0 + 2/K_v = 0.5 (superposition of the step and the ramp errors, measured)', (e_step + 2 * e_ramp)[-1], 0.5, 1e-6)
e_par = cl.err_resp(*cl.err_unity(*tf_parts(G2)), 2, t_)
check('type 2 loop, input r = 3t^2 = 6 (t^2/2): e = 6/K_a = 3 (measured), not 3/K_a = 1.5', 6 * e_par[-1], 3.0, 1e-6)
# three worked examples of the note
Gx = 100 * (s + 3) / (s * (s + 6) * (s + 10))
checkt('Ex (time-constant form): 100(s + 3)/(s(s + 6)(s + 10)) has a stable loop', np.all(np.roots(np.polyadd(*[np.array(a) for a in (tf_parts(Gx)[1], tf_parts(Gx)[0])])).real < 0))
check('Ex: its K_v = 100 * 3/(6 * 10) = 5', float(lim0(Gx, 1)), 5.0, 1e-12)
t_, e = e_measured(Gx, 1, tend=100.0)
check('Ex: for r = 2t the measured error is 2/5 = 0.4', 2 * e[-1], 0.4, 1e-6)
# the standard second-order form: K_v = wn/(2 zeta), e_ramp = 2 zeta/wn (Day 15)
zeta_, wn_ = sp.Rational(2, 5), 5
Gs = wn_ ** 2 / (s * (s + 2 * zeta_ * wn_))
check('the standard second-order loop w_n^2/(s(s + 2 zeta w_n)): K_v = w_n/(2 zeta) = 6.25', float(lim0(Gs, 1)), 6.25, 1e-12)
t_, e = e_measured(Gs, 1, tend=60.0)
check('its unit-ramp error is 2 zeta/w_n = 0.16 (Day 15), measured', e[-1], 0.16, 1e-6)
# design: K/(s(s+5)), unit ramp error <= 0.1  ->  K >= 50, then zeta and overshoot
Kd = sp.Symbol('K', positive=True)
Kv_d = lim0(Kd / (s * (s + 5)), 1)
check('K/(s(s + 5)): K_v = K/5, so a unit-ramp error of at most 0.1 needs K >= 50', float(sp.solve(sp.Eq(1 / Kv_d, sp.Rational(1, 10)), Kd)[0]), 50.0, 1e-12)
z_d = 5 / (2 * np.sqrt(50))
check('with K = 50 the damping ratio is 5/(2 sqrt(50)) = 0.3536', z_d, 0.3536, 5e-5)
check('and the overshoot is 30.50 %', cl.overshoot_pct(z_d), 30.50, 5e-3)
t_, e = e_measured(50 / (s * (s + 5)), 1, tend=40.0)
check('K = 50: the measured unit-ramp error is 0.1', e[-1], 0.1, 1e-6)

# ================================================================================================ 2. non-unity feedback
print('--- 2. non-unity feedback: the three errors')
Gn = 10 / (s * (s + 1))
Hn = sp.Integer(2)
Tn = sp.cancel(Gn / (1 + Gn * Hn))
num_t, den_t = tf_parts(Tn)
t_ = np.linspace(0, 300, 600001)
c_step = cl.step_resp(num_t, den_t, t_)
check('G = 10/(s(s + 1)), H = 2: the output of the closed loop settles at T(0) = 0.5 for a unit step', c_step[-1], 0.5, 1e-9)
check('e1 = r - b = 1 - H c = 0 (type 1 around G H = 20/(s(s + 1)))', 1 - 2 * c_step[-1], 0.0, 1e-9)
check('e2 = r - c = 1/2', 1 - c_step[-1], 0.5, 1e-9)
check('e3 = r/H(0) - c = 0', 1 / 2 - c_step[-1], 0.0, 1e-9)
Geq = sp.cancel(Gn / (1 + Gn * (Hn - 1)))
sym_eq('e2 is the unity-feedback error of G_eq = G/(1 + G (H - 1)) = 10/(s^2 + s + 10)', Geq, 10 / (s ** 2 + s + 10))
check('G_eq is type 0 with K_p = 1, so e2 = 1/(1 + 1) = 0.5 for a step', float(lim0(Geq, 0)), 1.0, 1e-12)
# ramp: e1 = 1/K_v(GH) = 1/20, e3 = e1/H(0) = 1/40, e2 grows
c_ramp = cl.ramp_resp(num_t, den_t, t_)
check('unit ramp: e1 = r - H c = 1/K_v(GH) = 0.05', (t_ - 2 * c_ramp)[-1], 0.05, 1e-6)
check('unit ramp: e3 = r/H(0) - c = 0.025 = e1/H(0)', (t_ / 2 - c_ramp)[-1], 0.025, 1e-6)
e2_slope = ((t_ - c_ramp)[-1] - (t_ - c_ramp)[len(t_) // 2]) / (t_[-1] - t_[len(t_) // 2])
check('unit ramp: e2 = r - c grows without bound, at the rate 1 - T(0) = 0.5', e2_slope, 0.5, 1e-6)
sym_eq('E/R for e2 is (1 + G H - G)/(1 + G H) (handbook p. 4.29, case 2)', 1 - Gn / (1 + Gn * Hn), (1 + Gn * Hn - Gn) / (1 + Gn * Hn))

# ================================================================================================ 3. disturbance
print('--- 3. a step disturbance between G1 and G2')
cases = {
    'a: G1 = 10, G2 = 1/(s(s + 10))  (integrator after the disturbance)': (10 + 0 * s, 1 / (s * (s + 10)), -sp.Rational(1, 10)),
    'b: G1 = 10, G2 = 1/(s + 10)  (no integrator)': (10 + 0 * s, 1 / (s + 10), -sp.Rational(1, 20)),
    'c: G1 = 10(s + 1)/s, G2 = 1/(s + 10)  (integrator before the disturbance)': (10 * (s + 1) / s, 1 / (s + 10), sp.Integer(0)),
    'd: G1 = 10(s + 1)/s, G2 = 1/(s(s + 10))  (integrators on both sides)': (10 * (s + 1) / s, 1 / (s * (s + 10)), sp.Integer(0)),
}
t_ = np.linspace(0, 300, 600001)
for name, (G1_, G2_, want_e) in cases.items():
    Ty = sp.cancel(G2_ / (1 + G1_ * G2_))                 # Y/D, with r = 0 and H = 1
    nn, dd = tf_parts(Ty)
    checkt(f'disturbance case {name}: the closed loop is stable', np.all(np.roots(dd).real < 0))
    y = cl.step_resp(nn, dd, t_)
    check(f'disturbance case {name}: e = -y measured at t = 300 s', -y[-1], float(want_e), 1e-7)
    fv = sp.limit(-Ty, s, 0)
    check(f'disturbance case {name}: the final-value formula -G2(0)/(1 + G1(0)G2(0)) (limit)', float(fv), float(want_e), 1e-12)
# 2022 Q60 in the same notation
Gq = 1 / (s * (s + 10))
Tq = sp.cancel(Gq / (1 + 10 * Gq))
sym_eq('2022 Q60: Y/D = G2/(1 + G1 G2) = 1/(s^2 + 10 s + 10)', Tq, 1 / (s ** 2 + 10 * s + 10))
# the general rule with H = 1 and an integrator in G2: e = -1/G1(0)
g1s = sp.Symbol('g1', positive=True)
Tg = sp.cancel((1 / (s * (s + 7))) / (1 + g1s / (s * (s + 7))))
check('integrator in G2: e(inf) = -1/G1(0), here -1/g1 at g1 = 4', float(sp.limit(-Tg.subs(g1s, 4), s, 0)), -0.25, 1e-12)

# ================================================================================================ 4. stability classes and the final-value theorem
print('--- 4. stability: pole locations, bounded and unbounded responses')
t_ = np.linspace(0, 200, 400001)
# (i) a simple imaginary pair: bounded impulse response, unbounded response to a bounded input at the pole frequency
h = cl.impulse_resp([4], [1, 0, 4], t_)
checkt(f'4/(s^2 + 4): the impulse response 2 sin 2t is bounded (max |h| = {np.abs(h).max():.3f})', abs(np.abs(h).max() - 2.0) < 1e-3)
y_step = cl.step_resp([4], [1, 0, 4], t_)
checkt(f'4/(s^2 + 4): the response to the bounded input 1 is bounded (max {y_step.max():.3f})', y_step.max() <= 2.0 + 1e-6)
y_res = cl.lsim_resp([4], [1, 0, 4], np.sin(2 * t_), t_)
checkt(f'4/(s^2 + 4): the bounded input sin 2t gives an output that grows: max |y| on [0, 200] is {np.abs(y_res).max():.1f} (about t/2)', np.abs(y_res).max() > 90)
# (ii) a repeated imaginary pair: the impulse response itself grows
h2 = cl.impulse_resp([4], np.polymul([1, 0, 4], [1, 0, 4]), t_)
checkt(f'4/(s^2 + 4)^2: the impulse response grows like t (max |h| on [0, 200] is {np.abs(h2).max():.1f})', np.abs(h2).max() > 5)
# (iii) the three classes of the pole table, by the largest |h(t)| for late t
for name, den, cls in (('(s + 1)(s^2 + 4)', np.polymul([1, 1], [1, 0, 4]), 'bounded'), ('(s - 1)(s^2 + 4)', np.polymul([1, -1], [1, 0, 4]), 'growing'),
                       ('s^2 (s + 1)', np.polymul([1, 0, 0], [1, 1]), 'growing'), ('s (s + 1)', np.polymul([1, 0], [1, 1]), 'bounded')):
    hh = cl.impulse_resp([1], den, np.linspace(0, 60, 200001))
    tail = np.abs(hh[-20000:]).max()
    want_grow = cls == 'growing'
    checkt(f'impulse response of 1/[{name}] is {cls} (largest |h| over the last 10 s: {tail:.3g})', (tail > 5) == want_grow)
# (iv) the final-value theorem fails for a marginally stable loop: 2024 Q13 preview, G = 6/(s(s + 1)(s + 2))
Gm = 6 / (s * (s + 1) * (s + 2))
numm, denm = tf_parts(Gm)
cpm = np.polyadd(denm, numm)
rts = np.sort_complex(np.roots(cpm))
checkt(f'G = 6/(s(s + 1)(s + 2)): the closed-loop poles are {np.round(rts, 4)}: a pair at +-j sqrt 2 and one at -3',
       np.allclose(sorted(rts.real), [-3, 0, 0], atol=1e-9) and np.allclose(sorted(abs(rts.imag)), [0, np.sqrt(2), np.sqrt(2)], atol=1e-9))
check('the final-value formula would give e = 1/(1 + K_p) = 0 (K_p is infinite)', float(sp.limit(1 / (1 + Gm), s, 0)), 0.0, 1e-12)
t_ = np.linspace(0, 300, 600001)
e_m = cl.err_resp(*cl.err_unity(numm, denm), 0, t_)
late = e_m[t_ > 200]
checkt(f'but the measured e(t) keeps oscillating between {late.min():.3f} and {late.max():.3f} for t > 200 s: it has no limit', late.max() - late.min() > 0.5)

# ================================================================================================ 5. the Routh array, against root finding
print('--- 5. the Routh array (exact arithmetic) against numerical root finding')
pool = []
for a in range(1, 6):
    pool.append(([1, a], (1, 0, 0)))                       # s + a
    pool.append(([1, -a], (0, 0, 1)))                      # s - a
for w in range(1, 4):
    pool.append(([1, 0, w * w], (0, 2, 0)))                # s^2 + w^2
for a in range(1, 4):
    pool.append(([1, 0, -a * a], (1, 0, 1)))               # s^2 - a^2  (the real pair +-a)
for b in (1, 2, 3):
    for c in (2, 5, 10):
        pool.append(([1, b, c], (2, 0, 0)))                # stable complex pair
        pool.append(([1, -b, c], (0, 0, 2)))               # unstable complex pair
for b, c in ((1, 2), (2, 5), (1, 5), (2, 2)):
    pool.append((cl.poly_from_factors([1, b, c], [1, -b, c]), (2, 0, 2)))   # the quartet -+sigma +- j omega
pool.append(([1, 0], (0, 1, 0)))                           # s


def corpus(seed, n):
    """n products of pool factors; a quarter of them repeat one factor. Yields (poly, truth, idxs)."""
    rng = random.Random(seed)
    for _ in range(n):
        idxs = [rng.randrange(len(pool)) for _ in range(rng.randint(1, 5))]
        if rng.random() < 0.25:
            idxs.append(rng.choice(idxs))
        fs = [pool[i] for i in idxs]
        yield cl.poly_from_factors(*[f for f, _ in fs]), tuple(sum(tr[i] for _, tr in fs) for i in range(3)), idxs


def lir(r):
    return (r['n_lhp'], r['n_imag'], r['n_rhp'])


tally = collections.Counter()
exact_bad, exact_n = [], 0                       # tables that need no epsilon: exact
noimag_bad, noimag_n = [], 0                     # epsilon needed, no jw roots
imag_bad, imag_n, imag_rhp_bad = [], 0, 0        # epsilon needed AND jw roots AND no zero row in the table
zre_bad, zre_n = [], 0                           # epsilon needed AND jw roots AND a zero row later in the table
rev_bad, rev_n, rev_eps = [], 0, 0               # the reversed polynomial of the no-zero-row group
imag_count_bad, imag_count_n = [], 0
zrow_bad, zrow_n = [], 0
N_CORPUS = 12000
for poly, truth, idxs in corpus(16, N_CORPUS):
    r1 = cl.routh(poly)
    key = ('eps' if r1['eps_cases'] else '') + (f'zero{r1["zero_rows"]}' if r1['zero_rows'] else '') + ('origin' if r1['origin'] else '') or 'regular'
    tally[key] += 1
    got = lir(r1)
    # the exact jw-axis root count (origin included) from the even and odd parts
    imag_count_n += 1
    if cl.imag_axis_roots(poly) != truth[1]:
        imag_count_bad.append((poly, truth))
    if not r1['eps_cases']:
        exact_n += 1
        if got != truth:
            exact_bad.append((poly, truth, got))
    elif truth[1] - r1['origin'] == 0:
        noimag_n += 1
        if got != truth:
            noimag_bad.append((poly, truth, got))
    elif r1['zero_rows']:
        zre_n += 1
        if got != truth:
            zre_bad.append((poly, truth, got))
    else:
        imag_n += 1
        if got != truth:
            imag_bad.append((poly, truth, got))
        if got[2] != truth[2]:
            imag_rhp_bad += 1
        if r1['origin'] == 0:
            rr = cl.routh(poly[::-1])
            if not rr['eps_cases']:
                rev_n += 1
                if lir(rr) != truth:
                    rev_bad.append((poly, truth, lir(rr)))
            else:
                rev_eps += 1
checkt(f'Routh tables that need no epsilon (regular, one, two or three zero rows, roots at the origin): {exact_n} polynomials, {len(exact_bad)} disagreements with the known roots',
       not exact_bad and exact_n > 6000)
checkt(f'zero first element, polynomial WITHOUT roots on the imaginary axis: the epsilon rule gives the right split in {noimag_n - len(noimag_bad)} of {noimag_n} polynomials', not noimag_bad and noimag_n > 400)
checkt(f'zero first element AND a zero row later in the table (polynomial with jw roots): the split is right in {zre_n - len(zre_bad)} of {zre_n} polynomials', not zre_bad and zre_n > 50)
checkt(f'zero first element, NO zero row, polynomial WITH jw roots: the table cannot show the axis roots, so the split is wrong in {len(imag_bad)} of {imag_n} polynomials (it files them in a half-plane), and even the right-half-plane count is wrong in {imag_rhp_bad} of them', imag_n > 100 and len(imag_bad) == imag_n and imag_rhp_bad > 0.2 * imag_n)
checkt(f'... for those of them with a non-zero constant term whose reversed polynomial needs no epsilon ({rev_n} of {rev_n + rev_eps} cases) the reversed table is exact, {len(rev_bad)} disagreements', rev_n > 100 and not rev_bad)
checkt(f'the exact count of jw-axis roots from the common factor of the even and odd parts agrees with the construction in all {imag_count_n} polynomials ({len(imag_count_bad)} disagreements)', not imag_count_bad)
print(f'   categories over {N_CORPUS} polynomials: {dict(tally)}; epsilon-and-jw cases whose reversed table still needs epsilon: {rev_eps}')
# number of zero rows = largest multiplicity in the common part of D(s) and D(-s) (no epsilon needed)
xs = sp.Symbol('xs')
for poly, truth, idxs in corpus(5, 1500):
    r1 = cl.routh(poly)
    if r1['eps_cases']:
        continue
    a = list(poly)
    while a[-1] == 0:
        a.pop()
    D = sum(c * xs ** (len(a) - 1 - i) for i, c in enumerate(a))
    Gc = sp.gcd(sp.Poly(D, xs), sp.Poly(D.subs(xs, -xs), xs))
    mult = 0 if Gc.degree() == 0 else max(e for _, e in sp.factor_list(Gc.as_expr())[1])
    zrow_n += 1
    if mult != r1['zero_rows']:
        zrow_bad.append((poly, mult, r1['zero_rows']))
FLAG_ZEROROW = not zrow_bad
checkt(f'the number of zero rows equals the largest multiplicity of a root that has its mirror image about the origin (gcd of D(s) and D(-s)): {zrow_n} polynomials, {len(zrow_bad)} disagreements', not zrow_bad and zrow_n > 1000)
# random coefficients
rng2 = random.Random(7)
n2 = bad2 = n2eps = n2lim = 0
for trial in range(12000):
    deg = rng2.randint(2, 9)
    poly = [1] + [rng2.randint(-6, 9) for _ in range(deg)]
    if poly[-1] == 0:
        continue
    roots_ = np.roots(np.array(poly, float))
    if np.any((np.abs(roots_.real) > 1e-9) & (np.abs(roots_.real) < 1e-5)):
        continue                                # too close to the axis to be classified by floating point
    truth = cl.roots_lir(poly, 1e-7)
    rr = cl.routh(poly)
    n2 += 1
    n2eps += bool(rr['eps_cases'])
    if rr['eps_cases'] and not rr['zero_rows'] and truth[1] > 0:
        n2lim += 1                              # the known limitation: skipped here, counted in the group above
        continue
    bad2 += lir(rr) != truth
checkt(f'random integer coefficients (degree 2 - 9): {n2} polynomials ({n2eps} needing epsilon; {n2lim} of them with jw roots, the known limitation); {bad2} other disagreements with root finding', bad2 == 0 and n2 > 9000)
# the concrete failure of the epsilon rule quoted in the note
P5 = [1, 0, -4, 1, -5, 1]
sym_eq('s^5 - 4 s^3 + s^2 - 5 s + 1 = (s^2 + 1)(s^3 - 5 s + 1)', s ** 5 - 4 * s ** 3 + s ** 2 - 5 * s + 1, (s ** 2 + 1) * (s ** 3 - 5 * s + 1))
rr = cl.routh(P5)
checkt(f'its Routh table has a zero first element and no zero row; the epsilon rule reports (LHP, jw, RHP) = {lir(rr)}', rr['eps_cases'] == 1 and rr['zero_rows'] == 0 and lir(rr) == (3, 0, 2))
checkt(f'the true roots give {cl.roots_lir(P5, 1e-7)}: one in the LHP, two on the axis (+-j), two in the RHP', cl.roots_lir(P5, 1e-7) == (1, 2, 2))
xx = sp.Symbol('xx')
E5 = sp.Poly(xx + 1, xx)                                  # even part s^2 + 1 = x + 1 (x = s^2)
O5 = sp.Poly(xx ** 2 - 4 * xx - 5, xx)                    # odd part s^5 - 4 s^3 - 5 s = s (x^2 - 4x - 5)
checkt('the even part E(x) = x + 1 and the odd part O(x) = x^2 - 4x - 5 = (x + 1)(x - 5) share the factor x + 1 (x = s^2): the jw roots', sp.gcd(E5, O5) == sp.Poly(xx + 1, xx) and sp.expand(s * (xx ** 2 - 4 * xx - 5).subs(xx, s ** 2) + (xx + 1).subs(xx, s ** 2) - (s ** 5 - 4 * s ** 3 + s ** 2 - 5 * s + 1)) == 0)
checkt('and the exact jw-root count of s^5 - 4 s^3 + s^2 - 5 s + 1 is 2', cl.imag_axis_roots(P5) == 2)
rrev = cl.routh(P5[::-1])
checkt(f'the reversed polynomial (coefficients 1, -5, 1, -4, 0, 1) has a table without epsilon and gives the right split {lir(rrev)}', rrev['eps_cases'] == 0 and lir(rrev) == (1, 2, 2))

# ================================================================================================ 6. low-order rules and the worked Routh tables
print('--- 6. order 2, 3 and 4 rules; the worked Routh tables')


def n_stable(poly):
    return bool(np.all(np.roots(np.array(poly, float)).real < -1e-9))


n = bad = 0
for a2, a1, a0 in itertools.product(range(-3, 4), repeat=3):
    if a2 == 0:
        continue
    n += 1
    rule = (a2 > 0 and a1 > 0 and a0 > 0) or (a2 < 0 and a1 < 0 and a0 < 0)
    bad += rule != n_stable([a2, a1, a0])
checkt(f'order 2: stable if and only if all three coefficients have the same strict sign: {n} quadratics (coefficients -3..3), {bad} disagreements with root finding', bad == 0)
n = bad = bad_routh = 0
cnt = collections.Counter()
for a3, a2, a1, a0 in itertools.product(range(1, 10), repeat=4):
    IP, EP = a2 * a1, a3 * a0
    want = (3, 0, 0) if IP > EP else ((1, 2, 0) if IP == EP else (1, 0, 2))
    n += 1
    cnt[want] += 1
    bad += cl.roots_lir([a3, a2, a1, a0], 1e-7) != want
    bad_routh += lir(cl.routh([a3, a2, a1, a0])) != want
checkt(f'order 3, all coefficients positive: IP = a2 a1 against EP = a3 a0 decides: IP > EP gives (LHP, jw, RHP) = (3, 0, 0), IP = EP gives (1, 2, 0), IP < EP gives (1, 0, 2): {n} cubics ({dict(cnt)}), {bad} disagreements with root finding, {bad_routh} with the Routh routine', bad == 0 and bad_routh == 0)
n = nst = 0
for a2, a1, a0 in itertools.product(range(-4, 5), repeat=3):
    if min(a2, a1, a0) > 0:
        continue
    n += 1
    nst += n_stable([1, a2, a1, a0])
checkt(f'order 3: a cubic with a zero or negative coefficient is never stable: {n} cubics, {nst} stable', nst == 0)
n = bad = 0
for a4, a3, a2, a1, a0 in itertools.product(range(1, 7), repeat=5):
    rule = a3 * a2 > a4 * a1 and a1 * (a3 * a2 - a4 * a1) > a3 ** 2 * a0
    n += 1
    bad += rule != n_stable([a4, a3, a2, a1, a0])
checkt(f'order 4, all coefficients positive: stable iff a3 a2 > a4 a1 and a1 (a3 a2 - a4 a1) > a3^2 a0: {n} quartics (coefficients 1..6), {bad} disagreements', bad == 0)
n = nst = 0
for d in (3, 4, 5):
    for tail in itertools.product(range(-2, 4), repeat=d):
        if min(tail) > 0:
            continue
        n += 1
        nst += n_stable([1] + list(tail))
FLAG_MISSING = nst == 0
checkt(f'a polynomial of degree 3, 4 or 5 with a zero or negative coefficient (a missing power included) has a root in the closed right half-plane: {n} polynomials, {nst} stable', nst == 0)
cubic_all_positive_unstable = cl.roots_lir([1, 1, 2, 8], 1e-7)
checkt(f's^3 + s^2 + 2 s + 8 = (s + 2)(s^2 - s + 4): all coefficients positive yet (LHP, jw, RHP) = {cubic_all_positive_unstable}',
       cubic_all_positive_unstable == (1, 0, 2) and sp.expand((s + 2) * (s ** 2 - s + 4)) == s ** 3 + s ** 2 + 2 * s + 8)


def trim(row):
    r = [Fraction(x) for x in row]
    while r and r[-1] == 0:
        r.pop()
    return r


def table(poly, want, zero_rows=0, eps_cases=0):
    r = cl.routh(poly)
    got = [trim(x) for x in r['rows']]
    return got == [[Fraction(c) for c in w] for w in want] and r['zero_rows'] == zero_rows and r['eps_cases'] == eps_cases, r


F_ = Fraction
okA, rA = table([1, 3, 3, 4, 10], [[1, 3, 10], [3, 4], [F_(5, 3), 10], [-14], [10]])
checkt('Ex 1: s^4 + 3 s^3 + 3 s^2 + 4 s + 10: the table is [1 3 10], [3 4], [5/3 10], [-14], [10]', okA)
checkt(f'   first column + + + - +: two sign changes, so 2 right-half-plane roots; measured (LHP, jw, RHP) = {cl.roots_lir([1, 3, 3, 4, 10], 1e-7)}', lir(rA) == (2, 0, 2) == cl.roots_lir([1, 3, 3, 4, 10], 1e-7))
rB = cl.routh([3, 1, 3, 1, 2])
eps = Fraction(1, 10 ** 6)
checkt('Ex 2 (handbook p. 4.34): 3 s^4 + s^3 + 3 s^2 + s + 2: s^2 row is [0 2] -> [eps 2]; s^1 entry (eps - 2)/eps; the s^0 entry is 2, not 0 as the handbook prints it',
       [trim(x) for x in rB['rows']] == [[3, 3, 2], [1, 1], [eps, 2], [1 - 2 / eps], [2]] and rB['eps_cases'] == 1 and rB['zero_rows'] == 0)
checkt(f'   first column 3, 1, eps, (1 - 2/eps) < 0, 2: two sign changes; measured (LHP, jw, RHP) = {cl.roots_lir([3, 1, 3, 1, 2], 1e-7)}', lir(rB) == (2, 0, 2) == cl.roots_lir([3, 1, 3, 1, 2], 1e-7))
checkt('   the answer does not depend on the size of eps (1e-3, 1e-6, 1e-12)', all(lir(cl.routh([3, 1, 3, 1, 2], eps=Fraction(1, 10 ** e))) == (2, 0, 2) for e in (3, 6, 12)))
okC, rC = table([1, 2, 3, 6, 2, 4], [[1, 3, 2], [2, 6, 4], [8, 12], [3, 4], [F_(4, 3)], [4]], zero_rows=1)
checkt('Ex 3: (s + 2)(s^2 + 1)(s^2 + 2) = s^5 + 2 s^4 + 3 s^3 + 6 s^2 + 2 s + 4: the s^3 row is zero; A(s) = 2 s^4 + 6 s^2 + 4, A\'(s) = 8 s^3 + 12 s; the table is [1 3 2], [2 6 4], [8 12], [3 4], [4/3], [4]',
       okC and sp.expand((s + 2) * (s ** 2 + 1) * (s ** 2 + 2)) == s ** 5 + 2 * s ** 4 + 3 * s ** 3 + 6 * s ** 2 + 2 * s + 4 and rC['aux'] == [(1, 4)])
checkt(f'   no sign change, auxiliary polynomial of degree 4: four jw roots (+-j, +-j sqrt 2) and one LHP root; measured {cl.roots_lir([1, 2, 3, 6, 2, 4], 1e-7)}', lir(rC) == (1, 4, 0) == cl.roots_lir([1, 2, 3, 6, 2, 4], 1e-7))
okD, rD = table([1, 1, 2, 2, 1, 1], [[1, 2, 1], [1, 2, 1], [4, 4], [1, 1], [2], [1]], zero_rows=2)
checkt('Ex 4: (s^2 + 1)^2 (s + 1): two zero rows (s^3 and s^1); the table is [1 2 1], [1 2 1], [4 4], [1 1], [2], [1]', okD and sp.expand((s ** 2 + 1) ** 2 * (s + 1)) == s ** 5 + s ** 4 + 2 * s ** 3 + 2 * s ** 2 + s + 1)
checkt(f'   still no sign change, but the +-j roots are repeated: (LHP, jw, RHP) = {lir(rD)} = measured {cl.roots_lir([1, 1, 2, 2, 1, 1], 1e-7)}', lir(rD) == (1, 4, 0) == cl.roots_lir([1, 1, 2, 2, 1, 1], 1e-7))
t_ = np.linspace(0, 300, 300001)
hD = cl.impulse_resp([1], [1, 1, 2, 2, 1, 1], t_)
checkt(f'   and the impulse response of 1/[(s^2 + 1)^2 (s + 1)] grows like t (max |h| {np.abs(hD).max():.1f} on [0, 300]): unstable, not marginal', np.abs(hD).max() > 20)
okF, rF = table([1, 2, 1, 2], [[1, 1], [2, 2], [4], [2]], zero_rows=1)
checkt('Ex 5: s^3 + 2 s^2 + s + 2 = (s + 2)(s^2 + 1): the s^1 row [0] is zero; A(s) = 2 s^2 + 2, A\'(s) = 4 s; the table is [1 1], [2 2], [4], [2]', okF and sp.expand((s + 2) * (s ** 2 + 1)) == s ** 3 + 2 * s ** 2 + s + 2)
checkt(f'   (LHP, jw, RHP) = {lir(rF)}: marginally stable (simple jw roots)', lir(rF) == (1, 2, 0))
rO = cl.routh([1, 3, 2, 0, 0])
checkt(f'Ex 6: s^4 + 3 s^3 + 2 s^2 = s^2 (s + 1)(s + 2): factor out s^2 first (two roots at the origin, repeated, so unstable); the rest is (LHP, jw-apart-from-origin, RHP) = {(rO["n_lhp"], rO["n_imag"] - rO["origin"], rO["n_rhp"])}',
       rO['origin'] == 2 and (rO['n_lhp'], rO['n_imag'], rO['n_rhp']) == (2, 2, 0))
hO = cl.impulse_resp([1], [1, 3, 2, 0, 0], np.linspace(0, 100, 100001))
checkt(f'   the impulse response of 1/[s^2 (s + 1)(s + 2)] grows like t ({hO[-1]:.1f} at t = 100): a double root at the origin is unstable', hO[-1] > 40)
# the counting formula for the imaginary roots and the handbook's unexplained "- C"
n_zr = {k_: sum(c for kk, c in tally.items() if kk.startswith(k_) or kk.startswith('eps' + k_)) for k_ in ('zero1', 'zero2', 'zero3')}
n_zr_exact = sum(c for kk, c in tally.items() if 'zero' in kk and 'eps' not in kk)
checkt(f'the rule "roots on the axis = degree of the highest auxiliary polynomial - 2 x (sign changes from that row down)" needs no correction term: it agreed with the known roots in all {n_zr_exact} zero-row polynomials of section 5 without epsilon (one, two or three zero rows; the handbook\'s "- C" is not needed)',
       not exact_bad and n_zr_exact > 5000)

# ================================================================================================ 7. gain ranges and conditional stability
print('--- 7. marginal gains, crossing frequencies, ranges of the gain')
Ks = sp.Symbol('K', positive=True)
w_ = sp.Symbol('w', positive=True)


def crossing(char_poly_sym, name, K_want, w_want):
    """Solve D(jw) = 0 for (K, w): real and imaginary parts separately. Returns the solution list (K, w)."""
    D = sp.expand(char_poly_sym.subs(s, sp.I * w_))
    sol = sp.solve([sp.re(D), sp.im(D)], [Ks, w_], dict=True)
    sol = [d for d in sol if d[Ks] > 0 and d[w_] > 0]
    checkt(f'{name}: substituting s = jw gives K = {sol[0][Ks]}, w = {sol[0][w_]} (exactly one positive solution)', len(sol) == 1 and sp.simplify(sol[0][Ks] - K_want) == 0 and sp.simplify(sol[0][w_] - w_want) == 0)


def marginal(name, coef_fn, Kc, wc, n_poles):
    lo = cl.roots_lir(coef_fn(Kc * (1 - 1e-3)), 1e-7)
    at = np.roots(np.array(coef_fn(Kc), float))
    hi = cl.roots_lir(coef_fn(Kc * (1 + 1e-3)), 1e-7)
    on_axis = sorted(abs(z.imag) for z in at if abs(z.real) < 1e-7 and abs(z.imag) > 1e-6)
    checkt(f'{name}: just below K_c all poles are in the LHP {lo}, at K_c two poles sit at +-j {on_axis[0]:.4f}, just above K_c two are in the RHP {hi}',
           lo == (n_poles, 0, 0) and len(on_axis) == 2 and abs(on_axis[0] - wc) < 1e-6 and hi == (n_poles - 2, 0, 2))


crossing(s ** 3 + 3 * s ** 2 + 2 * s + Ks, 'G = 1/((s + 1)(s + 2)) with integral control K/s (2019 Q42)', 6, sp.sqrt(2))
marginal('2019 Q42: s^3 + 3 s^2 + 2 s + K', lambda K: [1, 3, 2, K], 6.0, np.sqrt(2), 3)
crossing(s ** 3 + 10 * s ** 2 + (16 + Ks) * s + 11 * Ks, 'K(s + 11)/(s(s + 2)(s + 8)) (2020 Q23)', 160, 4 * sp.sqrt(11))
marginal('2020 Q23: s^3 + 10 s^2 + (16 + K) s + 11 K', lambda K: [1, 10, 16 + K, 11 * K], 160.0, np.sqrt(176), 3)
crossing(s ** 3 + 18 * s ** 2 + 77 * s + Ks, 'K/(s(s + 7)(s + 11)) (2026 Q59)', 1386, sp.sqrt(77))
marginal('2026 Q59: s^3 + 18 s^2 + 77 s + K', lambda K: [1, 18, 77, K], 1386.0, np.sqrt(77), 3)
crossing(s ** 3 + 6 * s ** 2 + 8 * s + Ks, 'K/(s(s + 2)(s + 4)) (Ex 7)', 48, 2 * sp.sqrt(2))
marginal('Ex 7: s^3 + 6 s^2 + 8 s + K', lambda K: [1, 6, 8, K], 48.0, np.sqrt(8), 3)
a_, b_ = sp.symbols('a b', positive=True)
sol_ab = sp.solve([sp.re(sp.expand((s ** 3 + (a_ + b_) * s ** 2 + a_ * b_ * s + Ks).subs(s, sp.I * w_))), sp.im(sp.expand((s ** 3 + (a_ + b_) * s ** 2 + a_ * b_ * s + Ks).subs(s, sp.I * w_)))], [Ks, w_], dict=True)
sol_ab = [d for d in sol_ab if d[w_].is_positive]
checkt(f'for K/(s(s + a)(s + b)) substituting s = jw gives K = {sol_ab[0][Ks]} and w = {sol_ab[0][w_]}: (a, b) = (7, 11) gives 1386, (1, 2) gives 6 (the K/s case of 2019), (2, 4) gives 48',
       len(sol_ab) == 1 and sp.simplify(sol_ab[0][Ks] - a_ * b_ * (a_ + b_)) == 0 and sp.simplify(sol_ab[0][w_] ** 2 - a_ * b_) == 0
       and [int((a_ * b_ * (a_ + b_)).subs({a_: x, b_: y})) for x, y in ((7, 11), (1, 2), (2, 4))] == [1386, 6, 48])
# the quartic example
Kq = sp.Symbol('Kq')
rq = cl.routh([1, 6, 11, 6, 10])
checkt(f'Ex 8: s^4 + 6 s^3 + 11 s^2 + 6 s + K: the s^1 entry is (60 - 6K)/10, so 0 < K < 10; at K = 10 the zero row gives A(s) = 10 s^2 + 10 and (s^2 + 1)(s^2 + 6 s + 10): {lir(rq)}',
       lir(rq) == (2, 2, 0) and sp.expand((s ** 2 + 1) * (s ** 2 + 6 * s + 10)) == s ** 4 + 6 * s ** 3 + 11 * s ** 2 + 6 * s + 10)
stab_K = [K for K in np.arange(-3, 14, 0.01) if n_stable([1, 6, 11, 6, K])]
checkt(f'   scan of K from -3 to 14: stable exactly for {min(stab_K):.2f} <= K <= {max(stab_K):.2f} (0 < K < 10)', 0.0 < min(stab_K) <= 0.011 and 9.98 <= max(stab_K) < 10.0)
# conditional stability: s^3 + K s^2 + 2 K s + K
cond = [K for K in np.arange(0.01, 6, 0.01) if n_stable([1, K, 2 * K, K])]
checkt(f'Ex 9 (conditional stability): L = K(s + 1)^2/s^3 gives s^3 + K s^2 + 2 K s + K, stable iff 2K^2 > K, i.e. K > 1/2: the scan finds stability from K = {min(cond):.2f} up (0.51 is the first stable step)', abs(min(cond) - 0.51) < 1e-9)
checkt('   below K = 1/2 two poles are in the RHP (for 0 < K < 1/2)', all(cl.roots_lir([1, K, 2 * K, K], 1e-7) == (1, 0, 2) for K in np.arange(0.01, 0.5, 0.01)))
checkt('   at K = 1/2 the poles are -1/2 and +-j: s^3 + s^2/2 + s + 1/2 = (s + 1/2)(s^2 + 1)', sp.expand((s + sp.Rational(1, 2)) * (s ** 2 + 1)) == s ** 3 + s ** 2 / 2 + s + sp.Rational(1, 2))
# 2021 Q48: the two-parameter region
print('   two-parameter region (2021 Q48):')
KP, KI = sp.symbols('KP KI', real=True)
region_ok = region_n = 0
worst = 0
for kp in np.linspace(-1.6, 9.6, 225):
    for ki in np.linspace(-0.5, 4.5, 201):
        b = (1 + kp) * (9 - kp) / 8 - ki               # distance to the boundary of the claimed region
        if abs(b) < 2e-3 or abs(ki) < 2e-3 or abs(kp - 9) < 2e-3:
            continue
        rule = (kp < 9) and (ki > 0) and (ki < (1 + kp) * (9 - kp) / 8)
        got = n_stable([1, 4, 5, 2 + 2 * kp, 2 * ki])
        region_n += 1
        region_ok += rule == got
checkt(f'2021 Q48: the region K_I < (1 + K_P)(9 - K_P)/8, 0 < K_I, K_P < 9 (from the Routh table) against closed-loop poles on a grid: {region_ok} of {region_n} points agree', region_ok == region_n and region_n > 30000)
kp_grid = np.linspace(-0.99, 8.99, 100001)
bound = (1 + kp_grid) * (9 - kp_grid) / 8
check('   the largest K_I on the boundary over K_P is 25/8 = 3.125', bound.max(), 3.125, 1e-9)
check('   ... reached at K_P = 4', kp_grid[np.argmax(bound)], 4.0, 1e-3)
sym_eq('   (1 + K_P)(9 - K_P)/8 = 25/8 - (K_P - 4)^2/8', (1 + KP) * (9 - KP) / 8, sp.Rational(25, 8) - (KP - 4) ** 2 / 8)
at = np.roots([1, 4, 5, 2 + 2 * 4, 2 * 3.125])
checkt(f'   at K_P = 4, K_I = 25/8 the poles are {np.round(np.sort_complex(at), 4)}: a pair at +-j sqrt(5/2) = +-j1.5811 (marginal), the others in the LHP',
       sum(abs(z.real) < 1e-7 for z in at) == 2 and abs(max(z.imag for z in at) - np.sqrt(2.5)) < 1e-6 and sum(z.real < -1e-7 for z in at) == 2)
checkt('   slightly above (K_I = 3.13) the loop is unstable, slightly below (K_I = 3.12) it is stable', (not n_stable([1, 4, 5, 10, 2 * 3.13])) and n_stable([1, 4, 5, 10, 2 * 3.12]))
rq48 = cl.routh([1, 4, 5, 10, Fraction(25, 4)])
checkt(f'   the Routh table at K_I = 25/8 has a zero row (s^1) with A(s) = (5/2) s^2 + 25/4 = (5/2)(s^2 + 5/2): {lir(rq48)}', rq48['zero_rows'] == 1 and rq48['aux'] == [(2, 2)] and lir(rq48) == (2, 2, 0))
# a few points of the note: the plant with integral control alone
checkt('   integral control alone (K_P = 0): K_I < 9/8, with K_I = 1 stable and K_I = 1.2 unstable', n_stable([1, 4, 5, 2, 2 * 1.0]) and not n_stable([1, 4, 5, 2, 2 * 1.2]))

# ================================================================================================ 8. relative stability, and where Routh stops
print('--- 8. shifted axis; time delay')
zz = sp.Symbol('zz')
shifted = sp.expand(((s + 1) * (s + 2) * (s + 3) + Ks).subs(s, zz - 1))
checkt(f'2024 Q37: with s = z - 1, (s + 1)(s + 2)(s + 3) + K becomes {shifted}: z^3 + 3 z^2 + 2 z + K', sp.expand(shifted - (zz ** 3 + 3 * zz ** 2 + 2 * zz + Ks)) == 0)
ks = np.arange(-30, 70, 0.01)
decay = [K for K in ks if np.roots([1, 6, 11, 6 + K]).real.max() < -1 - 1e-9]
stable_all = [K for K in ks if np.roots([1, 6, 11, 6 + K]).real.max() < -1e-9]
checkt(f'   the scan of K: every pole to the left of Re s = -1 exactly for {min(decay):.2f} <= K <= {max(decay):.2f} (0 < K < 6)', 0.0 < min(decay) <= 0.011 and 5.98 <= max(decay) < 6.0)
checkt(f'   (the loop is merely stable for {min(stable_all):.2f} <= K <= {max(stable_all):.2f}, i.e. -6 < K < 60)', -6.0 < min(stable_all) <= -5.98 and 59.98 <= max(stable_all) < 60.0)
print('   time delay: s^2 + s + K e^{-sT}, T = 1')
F_d = lambda sv, K: sv * sv + sv + K * np.exp(-sv)          # noqa: E731
dF_d = lambda sv, K: 2 * sv + 1 - K * np.exp(-sv)           # noqa: E731


def rightmost(K):
    found = []
    for re0 in np.linspace(-4, 1.5, 23):
        for im0 in np.linspace(0, 8, 41):
            sv = complex(re0, im0)
            for _ in range(80):
                d = dF_d(sv, K)
                if d == 0:
                    break
                step = F_d(sv, K) / d
                sv -= step
                if abs(step) < 1e-13:
                    if abs(F_d(sv, K)) < 1e-9 and sv.imag > -1e-9:
                        found.append(sv)
                    break
    return max(found, key=lambda z: z.real)


w_c = optimize.brentq(lambda w: w * np.tan(w) - 1, 0.1, 1.4)
K_c = w_c / np.sin(w_c)
check('exact critical frequency: w tan w = 1 gives w = 0.8603', w_c, 0.8603, 5e-5)
check('exact critical gain: K = w/sin w = 1.1349 (T = 1)', K_c, 1.1349, 5e-5)
r_lo, r_at, r_hi = rightmost(K_c * 0.97), rightmost(K_c), rightmost(K_c * 1.03)
checkt(f'Newton search for the rightmost root of s^2 + s + K e^(-s): real part {r_lo.real:.4f} at 0.97 K_c, {r_at.real:.1e} at K_c (root {r_at.imag:.4f}j), {r_hi.real:.4f} at 1.03 K_c',
       r_lo.real < -1e-3 and abs(r_at.real) < 1e-8 and abs(r_at.imag - w_c) < 1e-8 and r_hi.real > 1e-3)
tay = [K for K in np.arange(0.05, 3, 0.005) if n_stable([1, 1 - K, K])]
checkt(f'Taylor truncation e^(-s) = 1 - s: s^2 + (1 - K) s + K is stable for K < 1 (scan: up to {max(tay):.3f}): 12 % below the true 1.135', 0.99 <= max(tay) < 1.0)
pad = [K for K in np.arange(0.05, 3, 0.005) if n_stable([F_(1, 2), F_(3, 2), 1 - F_(K).limit_denominator(1000) / 2, F_(K).limit_denominator(1000)])]
checkt(f'Pade (1 - s/2)/(1 + s/2): s^3/2 + 3 s^2/2 + (1 - K/2) s + K is stable for K < 6/5 (scan: up to {max(pad):.3f}): 6 % ABOVE the true 1.135, so it wrongly declares 1.135 < K < 1.2 stable', 1.19 <= max(pad) < 1.2 and 1.2 > K_c)
checkt('the approximations err in opposite directions: 1.0 < 1.135 < 1.2', 1.0 < K_c < 1.2)
sym_eq('Pade algebra: (s^2 + s)(1 + s/2) + K(1 - s/2) = s^3/2 + 3 s^2/2 + (1 - K/2) s + K', (s ** 2 + s) * (1 + s / 2) + Ks * (1 - s / 2), s ** 3 / 2 + 3 * s ** 2 / 2 + (1 - Ks / 2) * s + Ks)

# ================================================================================================ 9. the eleven past-year questions
print('--- 9. past-year questions')
# ---- 2019 Q42: NAT, K for exactly two poles on the jw axis
ks = np.arange(0.01, 60, 0.01)
two_on_axis = [round(float(K), 2) for K in ks if sum(abs(z.real) < 1e-7 and abs(z.imag) > 1e-3 for z in np.roots([1, 3, 2, K])) == 2]
checkt(f'2019 Q42: a scan of K = 0.01 ... 60 finds exactly two poles on the jw axis only at K = {two_on_axis}', two_on_axis == [6.0])
A19_42 = 6.0
key_in('2019 Q42: K (2 decimals) = 6.00; official key 5.99 to 6.01 (scanned)', A19_42, 5.99, 6.01)
checkt('2019 Q42: the third pole is at -3 and the two on the axis at +-j sqrt 2', np.allclose(sorted(np.roots([1, 3, 2, 6.0]).real), [-3, 0, 0], atol=1e-9))
# ---- 2020 Q23
A20_23 = 160.0
key_in('2020 Q23: K for marginal stability = 160; official key 160', A20_23, 160, 160)
# ---- 2020 Q55: unity ramp error 0.1 with C(s) = K (s + 1)/(s + 3)
Kc55 = sp.Symbol('K55', positive=True)
GC = sp.cancel(1 / (s * (s + 1)) * Kc55 * (s + 1) / (s + 3))
sym_eq('2020 Q55: G C = K/(s(s + 3)) after the cancellation of (s + 1)', GC, Kc55 / (s * (s + 3)))
kv55 = sp.limit(s * GC, s, 0)
sym_eq('2020 Q55: K_v = K/3', kv55, Kc55 / 3)
A20_55 = float(sp.solve(sp.Eq(1 / kv55, sp.Rational(1, 10)), Kc55)[0])
t_, e55 = e_measured(30 / (s * (s + 3)), 1, tend=80.0)
check('2020 Q55: K = 30 gives a measured unit-ramp error of 0.1', e55[-1], 0.1, 1e-6)
check('2020 Q55: solving 3/K = 0.1', A20_55, 30.0, 1e-12)
cp55 = sp.expand(s * (s + 1) * (s + 3) + 30 * (s + 1))
checkt('2020 Q55: the closed-loop characteristic polynomial s(s + 1)(s + 3) + 30 (s + 1) = (s + 1)(s^2 + 3 s + 30): stable, the cancelled pole stays at -1', sp.expand(cp55 - (s + 1) * (s ** 2 + 3 * s + 30)) == 0 and np.all(np.roots(poly_coeffs(cp55)).real < 0))
key_in('2020 Q55: K = 30; official key 30', A20_55, 30, 30)
# ---- 2021 Q48
A21_48 = float(bound.max())
key_in('2021 Q48: maximum K_I = 25/8; official key 3.125 (scanned)', A21_48, 3.125, 3.125)
# ---- 2022 Q44
kgrid = np.arange(-10, 10, 0.001)
on_axis_all = [K for K in kgrid if np.all(np.abs(np.roots([1, 0, 5, 0, 4 + K]).real) < 1e-5)]
lo44, hi44 = min(on_axis_all), max(on_axis_all)
xq = sp.Symbol('xq')
ends_exact = all(all(r.is_real and r <= 0 for r in sp.roots(xq ** 2 + 5 * xq + 4 + Kv_, xq)) for Kv_ in (-4, sp.Rational(9, 4)))
outside_exact = any(all(r.is_real and r <= 0 for r in sp.roots(xq ** 2 + 5 * xq + 4 + Kv_, xq)) for Kv_ in (sp.Rational(-41, 10), sp.Rational(23, 10)))
checkt(f'2022 Q44: s^4 + 5 s^2 + 4 + K has all four roots on the jw axis for K from {lo44:.3f} to {hi44:.3f} (grid 0.001); exact endpoints -4 and 9/4 included ({ends_exact}), -4.1 and 2.3 excluded ({not outside_exact})',
       abs(lo44 + 4) < 2e-3 and abs(hi44 - 2.25) < 2e-3 and ends_exact and not outside_exact)
opts44 = {'A': (-4, 2.25), 'B': (-3, 4.5), 'C': (-6, 1.25), 'D': (-5, 0)}
A22_44 = [k for k, (lo, hi) in opts44.items() if abs(lo - lo44) < 2e-3 and abs(hi - hi44) < 2e-3]
checkt(f'2022 Q44: the options whose interval is the whole set: {A22_44}', A22_44 == ['A'])
for k, K in (('B', 4.0), ('C', -5.0), ('D', -5.0)):
    r_ = np.roots([1, 0, 5, 0, 4 + K])
    checkt(f'   option ({k}) fails inside its interval: K = {K:g} has roots {np.round(np.sort_complex(r_), 3)} (some off the axis)', not np.all(np.abs(r_.real) < 1e-5))
checkt('   option (D) is also too small: K = 1 is missing from -5 <= K <= 0 but works', np.all(np.abs(np.roots([1, 0, 5, 0, 5]).real) < 1e-5))
A22_44 = A22_44[0]
# ---- 2022 Q60
A22_60 = -0.10
key_in('2022 Q60: e(inf) = r - y = -y(inf) = -0.10; official key -0.11 to -0.09', A22_60, -0.11, -0.09)
# ---- 2023 Q41
k41, al41 = 3.0, 2.5
t_, e41 = e_measured(k41 / (s * (s + 2)), 1, tend=80.0)
e41 = al41 * e41[-1]
opts41 = {'A': 2 * al41 / k41, 'B': al41 / k41, 'C': al41 / (2 * k41), 'D': al41 / (4 * k41)}
A23_41 = min(opts41, key=lambda k: abs(opts41[k] - e41))
check('2023 Q41: the measured ramp error for k = 3, alpha = 2.5 is 2 alpha/k = 1.6667', e41, 5 / 3, 1e-6)
checkt(f'2023 Q41: options evaluate to {({k: round(x, 4) for k, x in opts41.items()})}: the measured value matches only (A)', A23_41 == 'A' and sum(abs(x - e41) < 1e-3 for x in opts41.values()) == 1)
# ---- 2024 Q13
tq = np.linspace(0, 300, 600001)
e13 = cl.err_resp(*cl.err_unity(*tf_parts(6 / (s * (s + 1) * (s + 2)))), 0, tq)
late = e13[tq > 200]
opts13 = {'A': 0.0, 'B': 1 / 3, 'C': 1 / 4}
settled = late.max() - late.min() < 1e-3
A24_13 = [k for k, x in opts13.items() if settled and abs(late[-1] - x) < 1e-3] or (['D'] if not settled else [])
checkt(f'2024 Q13: e(t) for t > 200 swings between {late.min():.3f} and {late.max():.3f} (no limit), so none of (A) 0, (B) 1/3, (C) 1/4 holds: (D)', A24_13 == ['D'])
A24_13 = A24_13[0]
# ---- 2024 Q37
opts37 = {'A': (1, 5), 'B': (7, 21), 'C': (-4, -1), 'D': (-24, -6)}
inside = {}
for k, (lo, hi) in opts37.items():
    Ks_ = np.linspace(lo, hi, 401)
    inside[k] = all(np.roots([1, 6, 11, 6 + K]).real.max() < -1 - 1e-9 for K in Ks_)
checkt(f'2024 Q37: options whose whole interval keeps every pole left of Re s = -1: {[k for k, x in inside.items() if x]}', [k for k, x in inside.items() if x] == ['A'])
A24_37 = 'A'
worst_B = max(np.roots([1, 6, 11, 6 + K]).real.max() for K in np.linspace(7, 21, 401))
checkt(f'   option (B) fails: at K = 7 the rightmost pole is at Re = {np.roots([1, 6, 11, 13]).real.max():.3f} > -1 (and at K = 21 it is at {np.roots([1, 6, 11, 27]).real.max():.3f})', np.roots([1, 6, 11, 13]).real.max() > -1 and worst_B > -1)
checkt(f'   options (C) and (D) fail: negative K gives a pole at Re = {np.roots([1, 6, 11, 5]).real.max():.3f} (K = -1) and {np.roots([1, 6, 11, -18]).real.max():.3f} (K = -24)', np.roots([1, 6, 11, 5]).real.max() > -1 and np.roots([1, 6, 11, -18]).real.max() > 0)
checkt(f'   (A) is a sub-range of the true range {min(decay):.2f} to {max(decay):.2f} (0 < K < 6): the question asks for a condition that is enough, and (A) is the only option inside it', min(decay) < opts37['A'][0] and opts37['A'][1] < max(decay))
# ---- 2025 Q37
P37 = [1, 7, 3, -33, 2, -40]
sym_eq('2025 Q37: (s^2 + 1)(s - 2)(s + 4)(s + 5) = s^5 + 7 s^4 + 3 s^3 - 33 s^2 + 2 s - 40', (s ** 2 + 1) * (s - 2) * (s + 4) * (s + 5), sum(c * s ** (5 - i) for i, c in enumerate(P37)))
r37 = cl.routh(P37)
rows37 = [trim(x) for x in r37['rows']]
checkt(f'2025 Q37: the Routh table is {[[str(c) for c in rw] for rw in rows37]}', rows37 == [[1, 3, 2], [7, -33, -40], [F_(54, 7), F_(54, 7)], [-40, -40], [-80], [-40]] and r37['zero_rows'] == 1 and r37['aux'] == [(3, 2)])
checkt(f'   (LHP, jw, RHP) = {lir(r37)} from the table and {cl.roots_lir(P37, 1e-7)} from the roots', lir(r37) == (2, 2, 1) == cl.roots_lir(P37, 1e-7))
opts37b = {'A': (2, 2, 1), 'B': (3, 2, 0), 'C': (1, 2, 2), 'D': (0, 4, 1)}
A25_37 = [k for k, x in opts37b.items() if x == lir(r37)]
checkt(f'   option matching the split: {A25_37}', A25_37 == ['A'])
A25_37 = A25_37[0]
# ---- 2026 Q59
A26_59 = 1386.0
key_in('2026 Q59: K = 18 x 77 = 1386; official key 1386 to 1386', A26_59, 1386, 1386)

# ================================================================================================ 10. practice problems P1 - P6
print('--- 10. practice problems')
# P1: type 1 with a zero; r = 2 + 4t
GP1 = 10 * (s + 3) / (s * (s + 2) * (s + 6))
nP1, dP1 = tf_parts(GP1)
checkt('P1: the loop 10(s + 3)/(s(s + 2)(s + 6)) is stable: s^3 + 8 s^2 + 22 s + 30 (IP = 176 > EP = 30)', np.allclose(np.polyadd(dP1, nP1), [1, 8, 22, 30]) and np.all(np.roots(np.polyadd(dP1, nP1)).real < 0))
check('P1: K_v = 10 x 3/(2 x 6) = 2.5', float(lim0(GP1, 1)), 2.5, 1e-12)
t_ = np.linspace(0, 200, 400001)
eP1 = cl.err_resp(*cl.err_unity(nP1, dP1), 0, t_) * 2 + cl.err_resp(*cl.err_unity(nP1, dP1), 1, t_) * 4
check('P1: r = 2 + 4t gives e = 0 + 4/K_v = 1.6 (measured)', eP1[-1], 1.6, 1e-6)
# P2: type 2, r = t^2
GP2 = 50 * (s + 1) / (s ** 2 * (s + 10))
nP2, dP2 = tf_parts(GP2)
checkt('P2: the loop is stable: s^3 + 10 s^2 + 50 s + 50 (IP = 500 > EP = 50)', np.allclose(np.polyadd(dP2, nP2), [1, 10, 50, 50]) and np.all(np.roots(np.polyadd(dP2, nP2)).real < 0))
check('P2: K_a = 50 x 1/10 = 5', float(lim0(GP2, 2)), 5.0, 1e-12)
eP2 = 2 * cl.err_resp(*cl.err_unity(nP2, dP2), 2, t_)
check('P2: r = t^2 = 2 (t^2/2) gives e = 2/K_a = 0.4 (measured)', eP2[-1], 0.4, 1e-6)
# P3: non-unity feedback
GP3, HP3 = 40 / (s * (s + 5)), sp.Rational(1, 2)
TP3 = sp.cancel(GP3 / (1 + GP3 * HP3))
nT, dT = tf_parts(TP3)
checkt('P3: closed loop s^2 + 5 s + 20 is stable', np.allclose(np.polyadd(tf_parts(GP3)[1], np.array(tf_parts(GP3)[0]) * 0.5), [1, 5, 20]))
cP3 = cl.step_resp(nT, dT, t_)[-1]
check('P3: unit step: c(inf) = 1/H(0) = 2', cP3, 2.0, 1e-9)
check('P3: e1 = r - H c = 0', 1 - 0.5 * cP3, 0.0, 1e-9)
check('P3: e2 = r - c = -1', 1 - cP3, -1.0, 1e-9)
check('P3: e3 = r/H(0) - c = 0', 1 / 0.5 - cP3, 0.0, 1e-9)
cr = cl.ramp_resp(nT, dT, t_)
check('P3: unit ramp: e1 = r - H c = 1/K_v(G H) = 0.25', (t_ - 0.5 * cr)[-1], 0.25, 1e-6)
check('P3: K_v of G H = 20/(s(s + 5)) is 4', float(lim0(GP3 * HP3, 1)), 4.0, 1e-12)
# P4: disturbance with a P and a PI controller
yP = cl.step_resp([1], [1, 2 + 18], t_)[-1]
check('P4 (a): plant 1/(s + 2), controller K = 18, unit step disturbance at the plant input: y(inf) = 1/(2 + K) = 0.05', yP, 0.05, 1e-9)
check('P4 (a): the smallest K with |y(inf)| <= 0.05 is 18', 1 / 0.05 - 2, 18.0, 1e-12)
TPI = sp.cancel((1 / (s + 2)) / (1 + 18 * (s + 1) / s / (s + 2)))            # Y/D with C = 18 (s + 1)/s
nPI, dPI = tf_parts(TPI)
checkt('P4 (b): with C = 18(s + 1)/s the loop s^2 + 20 s + 18 is stable', np.allclose(dPI, [1, 20, 18]) and np.all(np.roots(dPI).real < 0))
check('P4 (b): the disturbance is rejected completely: y(inf) = 0 (measured at t = 200 s)', cl.step_resp(nPI, dPI, np.linspace(0, 200, 400001))[-1], 0.0, 1e-9)
# P5: K range, marginal K and w, ramp error
cP5 = lambda K: [1, 4, 6, 4, K]                                                     # noqa: E731
scan5 = [K for K in np.arange(0.01, 9, 0.01) if n_stable(cP5(K))]
checkt(f'P5: s^4 + 4 s^3 + 6 s^2 + 4 s + K is stable for {min(scan5):.2f} <= K <= {max(scan5):.2f} (0 < K < 5)', 0 < min(scan5) <= 0.011 and 4.98 <= max(scan5) < 5.0)
crossing(s ** 4 + 4 * s ** 3 + 6 * s ** 2 + 4 * s + Ks, 'P5: G = K/(s(s + 2)(s^2 + 2 s + 2))', 5, 1)
sym_eq('P5: s (s + 2)(s^2 + 2 s + 2) = s^4 + 4 s^3 + 6 s^2 + 4 s', s * (s + 2) * (s ** 2 + 2 * s + 2), s ** 4 + 4 * s ** 3 + 6 * s ** 2 + 4 * s)
sym_eq('P5: at K = 5: (s^2 + 1)(s^2 + 4 s + 5)', s ** 4 + 4 * s ** 3 + 6 * s ** 2 + 4 * s + 5, (s ** 2 + 1) * (s ** 2 + 4 * s + 5))
check('P5: K_v = K/4, so K = 4 gives a unit-ramp error of 1 (measured)', e_measured(4 / (s * (s + 2) * (s ** 2 + 2 * s + 2)), 1, tend=200.0)[1][-1], 1.0, 1e-6)
# P6: relative stability
shift6 = sp.expand((s ** 3 + 6 * s ** 2 + 8 * s + Ks).subs(s, zz - sp.Rational(1, 2)))
checkt(f'P6: s = z - 1/2 turns s^3 + 6 s^2 + 8 s + K into {shift6}', sp.expand(shift6 - (zz ** 3 + sp.Rational(9, 2) * zz ** 2 + sp.Rational(11, 4) * zz + Ks - sp.Rational(21, 8))) == 0)
dec6 = [K for K in np.arange(0, 20, 0.005) if np.roots([1, 6, 8, K]).real.max() < -0.5 - 1e-9]
checkt(f'P6: the scan gives every pole left of Re s = -0.5 for {min(dec6):.3f} <= K <= {max(dec6):.3f} (21/8 = 2.625 < K < 15: (9/2)(11/4) = 99/8 = 12.375, 12.375 + 2.625 = 15)', 2.625 < min(dec6) <= 2.63 and 14.99 <= max(dec6) < 15.0)

# ================================================================================================ 11. the 20 conceptual questions
print('--- 11. the 20 conceptual questions')
t_ = np.linspace(0, 400, 800001)
# Q1 (MCQ): type 2, which input leaves a finite non-zero error
G_q1 = 20 * (s + 1) / (s ** 2 * (s + 5))
n_, d_ = tf_parts(G_q1)
checkt('Q1: the loop 20(s + 1)/(s^2 (s + 5)) is stable (s^3 + 5 s^2 + 20 s + 20, IP = 100 > 20)', np.allclose(np.polyadd(d_, n_), [1, 5, 20, 20]) and np.all(np.roots(np.polyadd(d_, n_)).real < 0))
e_q1 = [e_measured(G_q1, k, tend=200.0)[1][-1] for k in (0, 1, 2)]
check('Q1: step error is 0', e_q1[0], 0.0, 1e-9)
check('Q1: ramp error is 0', e_q1[1], 0.0, 1e-9)
check('Q1: parabola error is 1/K_a = 1/4 = 0.25', e_q1[2], 0.25, 1e-6)
A.reg(1, 'ABC'[[abs(e) > 1e-6 for e in e_q1].index(True)])
# Q2 (NAT): ramp amplitude 5, type 1 with a zero
G_q2 = 50 * (s + 4) / (s * (s + 2) * (s + 10))
n_, d_ = tf_parts(G_q2)
checkt('Q2: the loop is stable (s^3 + 12 s^2 + 70 s + 200, IP = 840 > 200)', np.allclose(np.polyadd(d_, n_), [1, 12, 70, 200]) and np.all(np.roots(np.polyadd(d_, n_)).real < 0))
check('Q2: K_v = 50 x 4/(2 x 10) = 10', float(lim0(G_q2, 1)), 10.0, 1e-12)
e2 = 5 * e_measured(G_q2, 1, tend=100.0)[1][-1]
check('Q2: e_ss for r = 5t is 5/K_v = 0.5 (measured)', e2, 0.5, 1e-6)
A.reg(2, 0.5)
# Q3 (NAT): combined input on a type-2 loop
G_q3 = 10 * (s + 1) / (s ** 2 * (s + 5))
n_, d_ = tf_parts(G_q3)
checkt('Q3: the loop is stable (s^3 + 5 s^2 + 10 s + 10, IP = 50 > 10)', np.allclose(np.polyadd(d_, n_), [1, 5, 10, 10]) and np.all(np.roots(np.polyadd(d_, n_)).real < 0))
check('Q3: K_a = 10 x 1/5 = 2', float(lim0(G_q3, 2)), 2.0, 1e-12)
E3 = cl.err_unity(n_, d_)
e3 = 2 * cl.err_resp(*E3, 0, t_)[-1] + 4 * cl.err_resp(*E3, 1, t_)[-1] + 6 * cl.err_resp(*E3, 2, t_)[-1]
check('Q3: r = 2 + 4t + 3t^2: e = 0 + 0 + 6/K_a = 3 (measured by superposition)', e3, 3.0, 1e-5)
A.reg(3, 3.0)
# Q4 (NAT): design K from a ramp error, then the overshoot
K4 = 4 / 0.05 * 1.0
K4 = float(sp.solve(sp.Eq(4 / Kc55, sp.Rational(1, 20)), Kc55)[0])
check('Q4: K/(s(s + 4)), unit-ramp error 0.05: K_v = K/4 = 20, K = 80', K4, 80.0, 1e-9)
check('Q4: the measured unit-ramp error with K = 80 is 0.05', e_measured(K4 / (s * (s + 4)), 1, tend=60.0)[1][-1], 0.05, 1e-6)
z4 = 4 / (2 * np.sqrt(K4))
m4 = cl.step_metrics([K4], [1, 4, K4])
check('Q4: zeta = 4/(2 sqrt 80) = 0.2236', z4, 0.2236, 5e-5)
check('Q4: the overshoot from the formula exp(-pi zeta/sqrt(1 - zeta^2)) is 48.64 %', cl.overshoot_pct(z4), 48.64, 5e-3)
check('Q4: the measured step overshoot', m4['Mp'], 48.64, 5e-3)
A.reg(4, round(m4['Mp'], 1))
# Q5 (MSQ): loops with a steady-state error that exists
loops5 = {'A': [5], 'B': [4], 'C': [6], 'D': [10]}
dens5 = {'A': [1, 1], 'B': [1, 2, 0], 'C': np.polymul(np.polymul([1, 0], [1, 1]), [1, 2]), 'D': np.polymul([1, 0, 0], [1, 5])}
ok5 = set()
for k, nn_ in loops5.items():
    cp_ = np.polyadd(dens5[k], nn_)
    lir_ = cl.roots_lir(list(cp_), 1e-7)
    if lir_[1] == 0 and lir_[2] == 0:
        ok5.add(k)
    print(f'   Q5 ({k}): characteristic polynomial {np.round(cp_, 3).tolist()} -> (LHP, jw, RHP) = {lir_}')
checkt(f'Q5: the loops with a stable closed loop (so a real steady-state step error) are {sorted(ok5)}', ok5 == {'A', 'B'})
check('Q5 (A): the step error of 5/(s + 1) is 1/(1 + 5) = 1/6', e_measured(5 / (s + 1), 0, tend=60.0)[1][-1], 1 / 6, 1e-9)
check('Q5 (B): the step error of 4/(s(s + 2)) is 0', e_measured(4 / (s * (s + 2)), 0, tend=60.0)[1][-1], 0.0, 1e-9)
A.reg(5, frozenset(ok5))
# Q6 (NAT): e2 = r - c for a sensor gain 0.25
GQ6, HQ6 = 12 / (s * (s + 3)), sp.Rational(1, 4)
TQ6 = sp.cancel(GQ6 / (1 + GQ6 * HQ6))
nq, dq = tf_parts(TQ6)
checkt('Q6: the closed loop s^2 + 3 s + 3 is stable', np.allclose(dq, [1, 3, 3]) and np.all(np.roots(dq).real < 0))
cq6 = cl.step_resp(nq, dq, t_)[-1]
check('Q6: the output settles at 1/H(0) = 4', cq6, 4.0, 1e-9)
check('Q6: e = r - c = -3', 1 - cq6, -3.0, 1e-9)
A.reg(6, -3.0)
# Q7 (MCQ): where the integrator must sit
e7 = {}
for name, (G1_, G2_, want_e) in cases.items():
    Ty = sp.cancel(G2_ / (1 + G1_ * G2_))
    nn, dd = tf_parts(Ty)
    e7[name[0]] = -cl.step_resp(nn, dd, np.linspace(0, 300, 600001))[-1]
has_int_in_G1 = {'a': False, 'b': False, 'c': True, 'd': True}
checkt(f'Q7: the disturbance error is zero exactly when G1 (before the entry point) holds an integrator: {({k: round(x, 4) for k, x in e7.items()})}',
       all((abs(e7[k]) < 1e-6) == has_int_in_G1[k] for k in e7))
checkt('   an integrator only in G2 (case a) leaves e = -1/G1(0) = -0.1, and with none (case b) e = -G2(0)/(1 + G1(0) G2(0)) = -0.05: both non-zero', abs(e7['a'] + 0.1) < 1e-6 and abs(e7['b'] + 0.05) < 1e-6)
A.reg(7, 'B')
# Q8 (NAT)
G1_, G2_ = 20 + 0 * s, 1 / (s * (s + 4))
Ty = sp.cancel(G2_ / (1 + G1_ * G2_))
nn, dd = tf_parts(Ty)
checkt('Q8: the loop s^2 + 4 s + 20 is stable', np.allclose(dd, [1, 4, 20]) and np.all(np.roots(dd).real < 0))
e8 = -cl.step_resp(nn, dd, t_)[-1]
check('Q8: e = r - y = -y(inf) = -1/G1(0) = -0.05', e8, -0.05, 1e-9)
A.reg(8, -0.05)
# Q9 (MSQ): non-unity feedback, G = 10/(s(s + 2)), H = 2
GQ9, HQ9 = 10 / (s * (s + 2)), sp.Integer(2)
TQ9 = sp.cancel(GQ9 / (1 + GQ9 * HQ9))
nq, dq = tf_parts(TQ9)
checkt('Q9: the closed loop s^2 + 2 s + 20 is stable', np.allclose(dq, [1, 2, 20]) and np.all(np.roots(dq).real < 0))
cq9 = cl.step_resp(nq, dq, t_)[-1]
stmts9 = {'A': abs(1 - 2 * cq9) < 1e-6, 'B': abs(cq9 - 1) < 1e-6, 'C': abs((1 - cq9) - 0.5) < 1e-6, 'D': abs(1 - cq9) < 1e-6}
checkt(f'Q9: c(inf) = {cq9:.4f}; e1 = r - Hc = {1 - 2 * cq9:.1e} (A true), c(inf) = 1 is false (B), e2 = r - c = {1 - cq9:.4f} (C true), r - c = 0 is false (D)', stmts9 == {'A': True, 'B': False, 'C': True, 'D': False})
A.reg(9, frozenset(k for k, x in stmts9.items() if x))
# Q10 (MCQ): roots -2 and +-j3
den10 = np.polymul([1, 2], [1, 0, 9])
h10 = cl.impulse_resp([1], den10, np.linspace(0, 300, 600001))
y10 = cl.lsim_resp([1], den10, np.sin(3 * np.linspace(0, 300, 600001)), np.linspace(0, 300, 600001))
checkt(f'Q10: roots -2, +-j3: the impulse response stays bounded (max |h| {np.abs(h10).max():.3f}) but the bounded input sin 3t gives |y| up to {np.abs(y10).max():.1f} and growing: marginally stable, not BIBO stable',
       np.abs(h10).max() < 1 and np.abs(y10).max() > 5 and np.abs(y10[-100000:]).max() > np.abs(y10[:100000]).max())
A.reg(10, 'B')
# Q11 (NAT): right-half-plane roots
P11 = [1, 2, 2, 4, 11, 10]
r11 = cl.routh(P11)
checkt(f'Q11: s^5 + 2 s^4 + 2 s^3 + 4 s^2 + 11 s + 10: a zero first element (epsilon case), no jw roots; table gives (LHP, jw, RHP) = {lir(r11)}, roots give {cl.roots_lir(P11, 1e-7)}',
       r11['eps_cases'] == 1 and lir(r11) == (3, 0, 2) == cl.roots_lir(P11, 1e-7) and cl.imag_axis_roots(P11) == 0)
sc11 = cl._sign_changes(r11['col'])
A.reg(11, float(sc11))
# Q12 (NAT): frequency of sustained oscillation of K/(s(s + 3)(s + 6))
crossing(s ** 3 + 9 * s ** 2 + 18 * s + Ks, 'Q12: K/(s(s + 3)(s + 6))', 162, 3 * sp.sqrt(2))
marginal('Q12: s^3 + 9 s^2 + 18 s + K', lambda K: [1, 9, 18, K], 162.0, np.sqrt(18), 3)
A.reg(12, float(np.sqrt(18)))
# Q13 (NAT): quartic K_max
scan13 = [K for K in np.arange(0.01, 30, 0.01) if n_stable([1, 6, 13, 12, K])]
checkt(f'Q13: s^4 + 6 s^3 + 13 s^2 + 12 s + K is stable for {min(scan13):.2f} <= K <= {max(scan13):.2f} (0 < K < 22)', 0 < min(scan13) <= 0.011 and 21.98 <= max(scan13) < 22.0)
r13 = cl.routh([1, 6, 13, 12, 22])
sym_eq('Q13: at K = 22 the polynomial factors as (s^2 + 2)(s^2 + 6 s + 11)', s ** 4 + 6 * s ** 3 + 13 * s ** 2 + 12 * s + 22, (s ** 2 + 2) * (s ** 2 + 6 * s + 11))
checkt(f'Q13: the table at K = 22 has a zero row with A(s) = 11 s^2 + 22 and (LHP, jw, RHP) = {lir(r13)}', r13['zero_rows'] == 1 and lir(r13) == (2, 2, 0))
A.reg(13, 22.0)
# Q14 (MSQ): statements on the Routh test
stmt14 = {
    'A': FLAG_MISSING,                                                   # a missing power -> a root in the closed RHP (exhaustive test of section 6)
    'B': not (cl.roots_lir([1, 1, 2, 8], 1e-7) == (3, 0, 0)),            # all coefficients positive is enough (false: s^3 + s^2 + 2 s + 8)
    'C': FLAG_ZEROROW,                                                   # a zero row <-> roots symmetric about the origin
    'D': lir(r11)[0] == sc11,                                            # sign changes = number of LHP roots (false: Q11 has 2 changes, 3 LHP roots, 2 RHP)
}
stmt14['B'] = not stmt14['B']                                            # B asserts the equivalence, so it is true only if no counterexample exists
checkt(f'Q14: (A) missing power -> closed-RHP root: {stmt14["A"]}; (B) positive coefficients suffice: {stmt14["B"]} (s^3 + s^2 + 2 s + 8); (C) zero row <-> symmetric roots: {stmt14["C"]}; (D) sign changes = LHP roots: {stmt14["D"]} (Q11: {sc11} changes, {lir(r11)[0]} LHP)',
       stmt14 == {'A': True, 'B': False, 'C': True, 'D': False})
A.reg(14, frozenset(k for k, x in stmt14.items() if x))
# Q15 (MCQ): the cubic 2 s^3 + 3 s^2 + 4 s + 6
P15 = [2, 3, 4, 6]
checkt(f'Q15: IP = 3 x 4 = 12 = EP = 2 x 6; (2 s + 3)(s^2 + 2) = 2 s^3 + 3 s^2 + 4 s + 6; (LHP, jw, RHP) = {lir(cl.routh(P15))} = roots {cl.roots_lir(P15, 1e-7)}',
       3 * 4 == 2 * 6 and sp.expand((2 * s + 3) * (s ** 2 + 2)) == 2 * s ** 3 + 3 * s ** 2 + 4 * s + 6 and lir(cl.routh(P15)) == (1, 2, 0) == cl.roots_lir(P15, 1e-7))
A.reg(15, 'B')
# Q16 (NAT): imaginary-axis roots of s^6 + 2 s^5 + 15 s^4 + 20 s^3 + 59 s^2 + 18 s + 45
P16 = [1, 2, 15, 20, 59, 18, 45]
sym_eq('Q16: (s^2 + 1)(s^2 + 9)(s^2 + 2 s + 5) = s^6 + 2 s^5 + 15 s^4 + 20 s^3 + 59 s^2 + 18 s + 45', (s ** 2 + 1) * (s ** 2 + 9) * (s ** 2 + 2 * s + 5), sum(c * s ** (6 - i) for i, c in enumerate(P16)))
r16 = cl.routh(P16)
checkt(f'Q16: the table has one zero row, A(s) = s^4 + 10 s^2 + 9, no sign change: (LHP, jw, RHP) = {lir(r16)}; the roots give {cl.roots_lir(P16, 1e-7)}; the exact count is {cl.imag_axis_roots(P16)}',
       r16['zero_rows'] == 1 and r16['aux'] == [(2, 4)] and lir(r16) == (2, 4, 0) == cl.roots_lir(P16, 1e-7) and cl.imag_axis_roots(P16) == 4)
A.reg(16, 4.0)
# Q17 (MCQ): to test Re s < -2, apply Routh to D(z - 2)
rng17 = np.random.default_rng(17)
agree_minus = agree_plus = n17 = 0
for _ in range(4000):
    nr = rng17.integers(1, 3)                                     # real roots
    nc = rng17.integers(0, 2)                                     # complex pairs
    roots_ = list(rng17.uniform(-5, 1, nr)) + [complex(a, b) for a, b in zip(rng17.uniform(-5, 1, nc), rng17.uniform(0.2, 3, nc))]
    roots_ = roots_ + [z.conjugate() for z in roots_ if isinstance(z, complex)]
    D = np.poly(roots_).real
    if min(abs(np.array(roots_).real + 2)) < 1e-3 or min(abs(np.array(roots_).real)) < 1e-3:
        continue
    n17 += 1
    truth = max(np.array(roots_).real) < -2
    agree_minus += truth == n_stable(np.polyval(D, np.poly1d([1, -2])).coeffs)       # D(z - 2)
    agree_plus += truth == n_stable(np.polyval(D, np.poly1d([1, 2])).coeffs)         # D(z + 2)
checkt(f'Q17: "every root left of Re s = -2" holds exactly when D(z - 2) is Hurwitz: {agree_minus} of {n17} random polynomials agree; the wrong shift D(z + 2) agrees in only {agree_plus}', agree_minus == n17 and agree_plus < 0.9 * n17)
A.reg(17, 'A')
# Q18 (MCQ): the epsilon-rule trap
checkt(f'Q18: s^5 - 4 s^3 + s^2 - 5 s + 1 = (s^2 + 1)(s^3 - 5 s + 1): epsilon table (3, 0, 2), truth {cl.roots_lir(P5, 1e-7)}: the jw roots +-j were pushed into the LHP by the epsilon perturbation', lir(cl.routh(P5)) == (3, 0, 2) and cl.roots_lir(P5, 1e-7) == (1, 2, 2))
A.reg(18, 'B')
# Q19 (NAT): Pade threshold
Kp_ = sp.Symbol('Kp')
thr = sp.solve(sp.Eq(sp.Rational(3, 2) * (1 - Kp_ / 2), Kp_ / 2), Kp_)[0]
check('Q19: (3/2)(1 - K/2) = K/2 gives K = 6/5', float(thr), 1.2, 1e-12)
A.reg(19, 1.2)
# Q20 (MSQ): conditional stability
stmt20 = {
    'A': all(n_stable([1, K, 2 * K, K]) == (K > 0.5) for K in np.arange(0.02, 8, 0.02) if abs(K - 0.5) > 1e-9),
    'B': all(n_stable([1, K, 2 * K, K]) for K in np.arange(0.02, 8, 0.02)),
    'C': any(not n_stable([1, K, 2 * K, K]) for K in np.arange(0.02, 0.5, 0.02)) and n_stable([1, 1, 2, 1]),
    'D': cl.routh([1, F_(1, 2), 1, F_(1, 2)])['zero_rows'] == 1 and lir(cl.routh([1, F_(1, 2), 1, F_(1, 2)])) == (1, 2, 0),
}
checkt(f'Q20: (A) stable iff K > 1/2: {stmt20["A"]}; (B) stable for every K > 0: {stmt20["B"]}; (C) conditionally stable (unstable below 1/2, stable above): {stmt20["C"]}; (D) poles +-j at K = 1/2: {stmt20["D"]}', stmt20 == {'A': True, 'B': False, 'C': True, 'D': True})
A.reg(20, frozenset(k for k, x in stmt20.items() if x))

# ================================================================================================ 12. the note, the question file and the official keys
print('--- 12. past-year table of the note and the key table of the question file')
NOTE = os.path.join(os.path.dirname(HERE), 'Day16_Steady_State_Error_and_Routh_Hurwitz_Stability.md')
QFILE = os.path.join(os.path.dirname(HERE), 'Day16_Conceptual_Questions.md')
PYQ = {(2019, 42): ('NAT', 2, '5.99 to 6.01', 23), (2020, 23): ('NAT', 1, '160', 8), (2020, 55): ('NAT', 2, '30', 18),
       (2021, 48): ('NAT', 2, '3.125', 35), (2022, 44): ('MCQ', 2, A22_44, 37), (2022, 60): ('NAT', 2, '-0.11 to -0.09', 49),
       (2023, 41): ('MCQ', 2, A23_41, 28), (2024, 13): ('MCQ', 1, A24_13, 11), (2024, 37): ('MCQ', 2, A24_37, 28),
       (2025, 37): ('MCQ', 2, A25_37, 32), (2026, 59): ('NAT', 2, '1386', 56)}
v.check_pyq(NOTE, r'^## 10\. Past-year questions', PYQ, scanned_keys=((2019, 42), (2021, 48)))
v.check_question_file(QFILE, A)

v.finish()
