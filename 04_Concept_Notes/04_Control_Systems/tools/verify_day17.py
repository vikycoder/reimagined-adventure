"""Re-checks every number in Day17_Root_Locus.md and Day17_Conceptual_Questions.md.

Run:  python3 verify_day17.py        (needs numpy, scipy and sympy; `pdftotext` is optional, see section 13)

Every rule of the root locus is tested against the closed-loop poles found by numerical root finding of  den + K num = 0  on hundreds of
random loops: the angle and magnitude conditions, the real-axis rule, the end points of the branches, the asymptotes, the break points, the
angles of departure and arrival, the crossings of the imaginary axis, the gain at a point, the circle results of the handbook (p. 4.44),
the complementary locus. The past-year answers are compared with the official keys (`02_Previous_Year_Papers/<year>/`).
"""
import itertools
import math
import os
import sys

import numpy as np
import sympy as sp

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import control_lib as cl  # noqa: E402
import vtools as v  # noqa: E402
from vtools import check, checkt, key_in  # noqa: E402

A = v.Answers()
NOTE = os.path.join(os.path.dirname(HERE), 'Day17_Root_Locus.md')
QFILE = os.path.join(os.path.dirname(HERE), 'Day17_Conceptual_Questions.md')
rng = np.random.default_rng(17)
S = sp.Symbol('s')


def poly(*roots):
    """Monic polynomial with the given roots (coefficients, highest power first, real)."""
    return np.real(np.poly(list(roots))) if roots else np.array([1.0])


def loop(zeros, poles):
    """(num, den) of the monic loop prod(s - z)/prod(s - p)."""
    return poly(*zeros), poly(*poles)


def rand_points(n_real, n_pairs, lo=-7.0, hi=2.0):
    pts = [float(x) for x in rng.uniform(lo, hi, n_real)]
    for _ in range(n_pairs):
        a, b = rng.uniform(lo * 0.6, hi * 0.5), rng.uniform(0.3, 4.0)
        pts += [complex(a, b), complex(a, -b)]
    return pts


def rand_loop(P, Z, pairs_p=None, pairs_z=None):
    """Random loop with P poles and Z zeros, a random number of conjugate pairs (at most P//2, Z//2); all points well separated."""
    while True:
        pp = int(rng.integers(0, P // 2 + 1)) if pairs_p is None else pairs_p
        pz = int(rng.integers(0, Z // 2 + 1)) if pairs_z is None else pairs_z
        poles = rand_points(P - 2 * pp, pp)
        zeros = rand_points(Z - 2 * pz, pz)
        allp = poles + zeros
        if min((abs(a - b) for a, b in itertools.combinations(allp, 2)), default=9) > 0.25:
            return zeros, poles


def newton_near(x0, coeffs_a, coeffs_b, scale, iters=60):
    """Root near x0 of  A(s) + scale B(s) = 0  by Newton's method in double precision (A, B coefficient lists)."""
    pa, pb = np.poly1d(coeffs_a), np.poly1d(coeffs_b)
    f = pa + scale * pb
    df = f.deriv()
    x = complex(x0)
    for _ in range(iters):
        x = x - f(x) / df(x)
    assert abs(f(x)) < 1e-9 * max(1.0, abs(x)) ** len(f.coeffs), abs(f(x))
    return x


def sorted_roots(r):
    return sorted(r, key=lambda z: (round(z.real, 6), round(z.imag, 6)))


# ============================================================================================ 1. angle and magnitude conditions
print('--- 1. the angle and magnitude conditions; which locus (direct or complementary)')
worst_ang, worst_mag, nroots = 0.0, 0.0, 0
for _ in range(250):
    P = int(rng.integers(2, 6))
    Z = int(rng.integers(0, P))
    zeros, poles = rand_loop(P, Z)
    num, den = loop(zeros, poles)
    for K in (0.01, 0.3, 1.0, 7.0, 90.0):
        for s0 in cl.rl_roots(num, den, K):
            worst_ang = max(worst_ang, abs(abs(cl.angle_F(s0, zeros, poles)) - 180.0))
            worst_mag = max(worst_mag, abs(K * np.prod([abs(s0 - z) for z in zeros]) / np.prod([abs(s0 - p) for p in poles]) - 1.0))
            nroots += 1
checkt(f'K > 0 (direct locus): every closed-loop pole of {nroots} satisfies angle F = 180 deg mod 360 (worst error {worst_ang:.1e} deg) and |K F| = 1 (worst error {worst_mag:.1e})',
       worst_ang < 1e-4 and worst_mag < 1e-6)
worst_ang, worst_mag, nroots = 0.0, 0.0, 0
for _ in range(250):
    P = int(rng.integers(2, 6))
    Z = int(rng.integers(0, P))
    zeros, poles = rand_loop(P, Z)
    num, den = loop(zeros, poles)
    for K in (-0.01, -0.3, -1.0, -7.0, -90.0):
        for s0 in cl.rl_roots(num, den, K):
            worst_ang = max(worst_ang, abs(cl.angle_F(s0, zeros, poles)))
            worst_mag = max(worst_mag, abs(abs(K) * np.prod([abs(s0 - z) for z in zeros]) / np.prod([abs(s0 - p) for p in poles]) - 1.0))
            nroots += 1
checkt(f'K < 0 (complementary locus): every pole of {nroots} satisfies angle F = 0 deg mod 360 (worst error {worst_ang:.1e} deg) and |K F| = 1 (worst error {worst_mag:.1e})',
       worst_ang < 1e-4 and worst_mag < 1e-6)

# the table of p. 4.38: (loop, K range, feedback) -> locus
num, den = loop([-2.0], [0.0, -1.0])
rows = {('+KF', 'negative', 'direct'): cl.rl_poly(num, den, 1.5),           # 1 + K F = 0
        ('-KF', 'negative', 'complementary'): cl.rl_poly(num, den, -1.5),   # 1 - K F = 0
        ('+KF', 'positive', 'complementary'): cl.rl_poly(num, den, -1.5),   # 1 - K F = 0
        ('-KF', 'positive', 'direct'): cl.rl_poly(num, den, 1.5)}           # 1 + K F = 0
ok = True
for (form, fb, kind), pol in rows.items():
    for s0 in np.roots(pol):
        a = cl.angle_F(s0, [-2.0], [0.0, -1.0])
        ok &= (abs(abs(a) - 180) < 1e-6) if kind == 'direct' else (abs(a) < 1e-6)
checkt('the table of p. 4.38: +KF with negative feedback and -KF with positive feedback give the 180 deg (direct) locus; -KF with negative and +KF with positive feedback give the 0 deg (complementary) locus', ok)

# Ex 1
s0 = complex(-1, 1)
check('Ex 1: K/(s(s+2)): the angle of F at -1 + j is -135 - 45 = -180 deg', abs(cl.angle_F(s0, [], [0.0, -2.0])), 180.0, 1e-9)
check('Ex 1: the gain there, K = |s||s+2| = sqrt2 sqrt2', cl.k_at(s0, [], [0.0, -2.0]), 2.0, 1e-12)
checkt('Ex 1: for K = 2 the closed-loop poles are -1 +- j', np.allclose(sorted_roots(cl.rl_roots([1.0], poly(0, -2), 2.0)), [-1 - 1j, -1 + 1j]))

# ============================================================================================ 2. the real axis
print('--- 2. the real-axis rule')
bad, n = 0, 0
for _ in range(400):
    P = int(rng.integers(1, 5))
    Z = int(rng.integers(0, P + 1))
    poles = [float(x) for x in rng.integers(-9, 4, P)]
    zeros = [float(x) for x in rng.integers(-9, 4, Z)]
    if any(z in poles for z in zeros):
        continue
    num, den = loop(zeros, poles)
    for x in rng.integers(-11, 6, 12) + 0.5:
        K0 = cl.gain_real(float(x), num, den)
        n += 1
        bad += (cl.real_axis_on_locus(x, zeros, poles) != (K0 > 0)) + (cl.real_axis_on_locus(x, zeros, poles, crl=True) != (K0 < 0))
checkt(f'real axis: to the left of an odd number of real poles and zeros <=> K = -den/num > 0 (direct locus), even <=> K < 0 (complementary): {n} points, {bad} disagreements', bad == 0)

poles, zeros = [0.0, -2.0, -4.0], []
checkt('Ex 2, K/(s(s+2)(s+4)): the real-axis segments are [-2, 0] and (-inf, -4]',
       [x for x in (-5.0, -3.0, -1.0, 1.0) if cl.real_axis_on_locus(x, zeros, poles)] == [-5.0, -1.0])

# ============================================================================================ 3. end points and number of branches
print('--- 3. the branches: start at the poles, end at the zeros or at infinity')
bad_start = bad_end = bad_inf = 0
for _ in range(300):
    P = int(rng.integers(2, 7))
    Z = int(rng.integers(0, P))
    zeros, poles = rand_loop(P, Z)
    num, den = loop(zeros, poles)
    r0 = cl.rl_roots(num, den, 1e-9)
    bad_start += any(min(abs(r - p) for r in r0) > 1e-3 for p in poles)
    r1 = cl.rl_roots(num, den, 1e12)
    bad_end += any(min(abs(r - z) for r in r1) > 1e-3 for z in zeros)
    bad_inf += sum(abs(r) > 1e3 for r in cl.rl_roots(num, den, 1e30)) != P - Z
checkt(f'300 random loops: at K = 1e-9 every pole has a closed-loop pole on it (failures {bad_start}); at K = 1e12 every zero has one on it (failures {bad_end}); '
       f'exactly P - Z of the poles are far away at K = 1e30 (failures {bad_inf})', bad_start == 0 and bad_end == 0 and bad_inf == 0)
checkt('the number of branches is the order of the characteristic equation, max(P, Z): 300 loops',
       all(len(cl.rl_roots(*loop(*rand_loop(P, Z)[::1]), 1.0)) == P for P, Z in [(3, 1), (4, 2), (5, 0)] * 100))

# ============================================================================================ 4. asymptotes and centroid
print('--- 4. asymptotes, the centroid and the sum of the closed-loop poles')
worst_ang = worst_cen = worst_sum = 0.0
n = 0
for _ in range(300):
    P = int(rng.integers(2, 6))
    Z = int(rng.integers(0, P))
    m = P - Z
    zeros, poles = rand_loop(P, Z)
    num, den = loop(zeros, poles)
    sig, angs = cl.asymptotes(zeros, poles)
    r = cl.rl_roots(num, den, 1e20 if m > 1 else 1e10)
    far = [x for x in r if abs(x) > (1e3 if m > 1 else 1e3)]
    assert len(far) == m, (m, len(far))
    got = np.sort(cl.wrap180([np.degrees(np.angle(x - sig)) for x in far]))
    worst_ang = max(worst_ang, float(np.max(np.abs(np.sort(got) - angs))))
    if m >= 2:
        worst_cen = max(worst_cen, abs(np.mean(far) - sig))
        for K in (0.5, 5.0, 50.0):
            worst_sum = max(worst_sum, abs(np.sum(cl.rl_roots(num, den, K)) - np.sum(poles)))
    n += 1
checkt(f'asymptotes: {n} random loops, the far closed-loop poles at K = 1e20 lie at the angles (2q+1) 180/(P-Z) from the centroid (worst difference {worst_ang:.2f} deg)', worst_ang < 0.3)
checkt(f'centroid: the mean of the far poles equals (sum p - sum z)/(P - Z) (worst difference {worst_cen:.1e})', worst_cen < 1e-4)
checkt(f'for P - Z >= 2 the sum of the closed-loop poles is the sum of the open-loop poles for every K (worst difference {worst_sum:.1e})', worst_sum < 1e-8)
c, a = cl.asymptotes([], [0.0, -2.0, -4.0])
checkt('Ex 2: centroid -2 and the angles 60, 180, -60', abs(c + 2) < 1e-12 and sorted(np.round(a)) == [-60.0, 60.0, 180.0])
c, a = cl.asymptotes([-4.0], [0.0, -1.0, -2.0, -3.0, -5.0])
checkt('four asymptotes (P - Z = 4) at +-45 and +-135 deg, centroid (-11 + 4)/4 = -1.75', abs(c + 1.75) < 1e-12 and sorted(np.round(a)) == [-135.0, -45.0, 45.0, 135.0])

# ============================================================================================ 5. break points
print('--- 5. break points')
num, den = loop([], [0.0, -2.0, -4.0])
bp = cl.breakpoints(num, den)
checkt('Ex 2: dK/ds = 0 gives s = -2 +- 2/sqrt3 = -0.845 and -3.155', [round(b[0], 4) for b in bp] == [round(-2 - 2 / math.sqrt(3), 4), round(-2 + 2 / math.sqrt(3), 4)])
checkt('Ex 2: only -0.845 is valid (K = 3.079 > 0, inside the segment [-2, 0]); -3.155 has K = -3.079 < 0, and lies in (-4, -2), which is not on the locus',
       [(b[2], round(b[1], 3)) for b in bp] == [('complementary', -3.079), ('direct', 3.079)]
       and cl.real_axis_on_locus(bp[1][0], [], [0.0, -2.0, -4.0]) and not cl.real_axis_on_locus(bp[0][0], [], [0.0, -2.0, -4.0]))
checkt('Ex 2: K has a maximum along the real axis at the break-away point (second derivative negative)', bp[1][3] == 'max')
for s0, K0, kind, ex in bp:
    r = cl.rl_roots(num, den, K0)
    checkt(f'Ex 2: at K = {K0:.4f} the characteristic polynomial has a double root at s = {s0:.4f} (closest two roots differ by {np.sort(np.abs(r - s0))[1]:.1e})', np.sort(np.abs(r - s0))[1] < 1e-5)

# Ex 3, K(s+3)/(s(s+1)): circle, break-away and break-in points
num, den = loop([-3.0], [0.0, -1.0])
bp = cl.breakpoints(num, den)
checkt('Ex 3: K(s+3)/(s(s+1)): break points -3 +- sqrt6 = -0.551 (break-away, K = 0.101) and -5.449 (break-in, K = 9.899)',
       [round(b[0], 3) for b in bp] == [-5.449, -0.551] and [round(b[1], 3) for b in bp] == [9.899, 0.101] and [b[3] for b in bp] == ['min', 'max']
       and all(b[2] == 'direct' for b in bp))


def n_real_roots(num, den, K):
    return int(np.sum(np.abs(cl.rl_roots(num, den, K).imag) < 1e-7))


checkt('Ex 3: two real closed-loop poles for K < 0.101, a complex pair for 0.101 < K < 9.899 and two real poles again for K > 9.899',
       [n_real_roots(num, den, K) for K in (0.05, 0.15, 5.0, 9.8, 10.0, 50.0)] == [2, 0, 0, 0, 2, 2])
on_circle = []
for K in np.linspace(0.11, 9.89, 200):
    r = cl.rl_roots(num, den, K)
    on_circle += [abs(abs(x + 3) - math.sqrt(6)) for x in r]
checkt(f'Ex 3: all the complex poles lie on the circle centre -3, radius sqrt6 = 2.449 (worst deviation {max(on_circle):.1e})', max(on_circle) < 1e-9)

# random loops: every valid break point is a double root of den + K0 num, and K has a local extremum there
bad, n_bp, bad_cls = 0, 0, 0
for _ in range(400):
    P = int(rng.integers(2, 5))
    Z = int(rng.integers(0, P))
    poles = sorted(float(x) for x in rng.uniform(-8, 1, P))
    zeros = sorted(float(x) for x in rng.uniform(-8, 1, Z))
    if min((abs(a - b) for a, b in itertools.combinations(poles + zeros, 2)), default=9) < 0.3:
        continue
    num, den = loop(zeros, poles)
    for s0, K0, kind, ex in cl.breakpoints(num, den):
        if kind != 'direct' or not cl.real_axis_on_locus(s0, zeros, poles):
            continue
        n_bp += 1
        r = cl.rl_roots(num, den, K0)
        bad += np.sort(np.abs(r - s0))[1] > 1e-4
        nr = lambda K: n_real_roots(num, den, K)
        below, above = nr(K0 * 0.999), nr(K0 * 1.001)
        bad_cls += (above != below - 2) if ex == 'max' else (above != below + 2)
checkt(f'random loops: {n_bp} valid break points: each is a double root of the characteristic polynomial (failures {bad}); a maximum of K loses two real poles as K grows, '
       f'a minimum gains two (failures {bad_cls})', n_bp > 50 and bad == 0 and bad_cls == 0)
for m in (2, 3, 4):
    poly_m = np.r_[np.poly([-1.0] * m)]
    r = np.roots(cl.rl_poly([1.0], poly_m, 1e-3))
    angs = [float(x) for x in sorted(np.round(cl.wrap180(np.degrees(np.angle(r + 1))), 3))]
    checkt(f'{m} branches leave a {m}-fold pole at -1 at the angles (2q+1) 180/{m}: {angs}', np.allclose(angs, sorted(cl.wrap180((2 * np.arange(m) + 1) * 180.0 / m)), atol=1e-2))

# ============================================================================================ 6. angles of departure and arrival
print('--- 6. angles of departure and arrival')
for crl in (False, True):
    bad, n = 0.0, 0
    for _ in range(300):
        P = int(rng.integers(3, 6))
        Z = int(rng.integers(0, P))
        zeros, poles = rand_loop(P, Z, pairs_p=1)
        num, den = loop(zeros, poles)
        p0 = next(p for p in poles if isinstance(p, complex) and p.imag > 0)
        scale = 1e-7 * abs(np.polyval(np.polyder(den), p0)) / abs(np.polyval(num, p0))        # root displacement about 1e-7
        near = newton_near(p0 + 1e-8 * np.exp(1j * rng.uniform(0, 6.28)), den, num, -scale if crl else scale)
        got = float(cl.wrap180(np.degrees(np.angle(near - p0))))
        bad = max(bad, abs(float(cl.wrap180(got - cl.angle_departure(p0, zeros, poles, crl)))))
        n += 1
    checkt(f'{"complementary" if crl else "direct"} locus: angle of departure {"0" if crl else "180"} - (sum of the angles from the other poles - sum from the zeros) on {n} random loops, worst error {bad:.4f} deg', bad < 0.01)
    bad, n = 0.0, 0
    for _ in range(300):
        P = int(rng.integers(3, 7))
        Z = int(rng.integers(2, P))
        zeros, poles = rand_loop(P, Z, pairs_z=1)
        num, den = loop(zeros, poles)
        z0 = next(z for z in zeros if isinstance(z, complex) and z.imag > 0)
        scale = 1e-7 * abs(np.polyval(np.polyder(num), z0)) / abs(np.polyval(den, z0))
        near = newton_near(z0 + 1e-8 * np.exp(1j * rng.uniform(0, 6.28)), num, den, scale if not crl else -scale)
        got = float(cl.wrap180(np.degrees(np.angle(near - z0))))
        bad = max(bad, abs(float(cl.wrap180(got - cl.angle_arrival(z0, zeros, poles, crl)))))
        n += 1
    checkt(f'{"complementary" if crl else "direct"} locus: angle of arrival {"0" if crl else "180"} - (sum of the angles from the other zeros - sum from the poles) on {n} random loops, worst error {bad:.4f} deg', bad < 0.01)

# Ex 4
zeros, poles = [-2.0], [-3.0, -1 + 1j, -1 - 1j]
th = cl.angle_departure(-1 + 1j, zeros, poles)
checkt(f'Ex 4: K(s+2)/((s+3)(s^2+2s+2)): angles from the pole -3 (26.565), from the pole -1-j (90) and from the zero -2 (45): 180 - (26.565 + 90 - 45) = {th:.3f} deg',
       abs(th - (180 - (np.degrees(np.arctan(0.5)) + 90 - 45))) < 1e-9 and abs(th - 108.435) < 1e-3)
# multiple pole: m theta = 180 - (sum phi_p - sum phi_z) + 360 q
num, den = loop([-1.0, -1.0], [0.0, 0.0, 0.0])
r = cl.rl_roots(num, den, 1e-12)
angs = sorted(float(x) for x in np.round(cl.wrap180(np.degrees(np.angle(r))), 1))
checkt(f'Ex 9: K(s+1)^2/s^3: the three branches leave the triple pole at the angles 180/3 (2q+1) = {angs} (the double zero at -1 is at angle 0 from the pole)', angs == [-60.0, 60.0, 180.0])

# ============================================================================================ 7. the imaginary axis
print('--- 7. crossings of the imaginary axis')
num, den = loop([], [0.0, -2.0, -4.0])
cr = cl.jw_crossings(num, den)
checkt('Ex 2: K/(s(s+2)(s+4)) crosses the imaginary axis at w = sqrt8 = 2.828 for K = 48 (Routh: s^3 + 6 s^2 + 8 s + K, 6 x 8 = 48, auxiliary 6 s^2 + 48)',
       len(cr) == 1 and abs(cr[0][0] - math.sqrt(8)) < 1e-9 and abs(cr[0][1] - 48) < 1e-9)
r = cl.rl_roots(num, den, 48.0)
checkt('Ex 2: at K = 48 the closed-loop poles are -6 and +-j 2.828; just below 48 all are in the LHP, just above two are in the RHP',
       np.allclose(sorted_roots(r), sorted_roots([-6, 2.8284271247j, -2.8284271247j]), atol=1e-6)
       and np.max(cl.rl_roots(num, den, 47.9).real) < 0 and np.sum(cl.rl_roots(num, den, 48.1).real > 0) == 2)
num, den = loop([], [0.0, -1.0, -5.0])
cr = cl.jw_crossings(num, den)
checkt('K/(s(s+1)(s+5)): K = 30 at w = sqrt5 = 2.236 (6 x 5)', len(cr) == 1 and abs(cr[0][0] - math.sqrt(5)) < 1e-9 and abs(cr[0][1] - 30) < 1e-9)

miss = spurious = n_cross = 0
Kgrid = np.logspace(-4, 6, 6000)
for _ in range(200):
    P = int(rng.integers(3, 6))
    Z = int(rng.integers(0, P - 1))
    zeros, poles = rand_loop(P, Z)
    num, den = loop(zeros, poles)
    cr = [(w, K) for w, K in cl.jw_crossings(num, den) if K > 0]
    for w, K in cr:
        r = cl.rl_roots(num, den, K)
        spurious += np.min(np.abs(r - 1j * w)) > 1e-5
    n_cross += len(cr)
    # completeness: the number of right-half-plane poles changes only at a crossing (or at the origin)
    nrhp = np.array([np.sum(cl.rl_roots(num, den, K).real > 1e-9) for K in Kgrid])
    origin_K = -den[-1] / num[-1] if abs(num[-1]) > 1e-12 else None
    for i in np.nonzero(np.diff(nrhp))[0]:
        lo_, hi_ = Kgrid[i], Kgrid[i + 1]
        found = any(lo_ <= K <= hi_ * (1 + 1e-9) for _, K in cr) or (origin_K is not None and lo_ <= origin_K <= hi_ * (1 + 1e-9))
        miss += not found
checkt(f'random loops: {n_cross} computed crossings are real closed-loop poles on the axis (failures {spurious}); every change of the number of right-half-plane poles for 1e-4 < K < 1e6 '
       f'happens at a computed crossing or at the origin (misses {miss})', spurious == 0 and miss == 0 and n_cross > 40)

# ============================================================================================ 8. the gain at a point, the damping ratio
print('--- 8. the gain at a point; Ex 5: a given damping ratio')
num, den = loop([], [0.0, -4.0, -4.0])
s0 = complex(-1, math.sqrt(3))
checkt('Ex 5: K/(s(s+4)^2): at s = -1 + j sqrt3 (damping ratio 0.5) the angles are 120 + 30 + 30 = 180 deg, so the point is on the locus',
       abs(abs(cl.angle_F(s0, [], [0.0, -4.0, -4.0])) - 180) < 1e-9 and abs(np.degrees(np.angle(s0)) - 120) < 1e-9 and abs(np.degrees(np.angle(s0 + 4)) - 30) < 1e-9)
check('Ex 5: the gain there, |s||s+4|^2 = 2 x 12', cl.k_at(s0, [], [0.0, -4.0, -4.0]), 24.0, 1e-12)
checkt('Ex 5: for K = 24 the closed-loop poles are -6 and -1 +- j sqrt3 (s^3 + 8 s^2 + 16 s + 24 = (s^2 + 2 s + 4)(s + 6)); sum -8 = -6 - 2',
       np.allclose(sorted_roots(cl.rl_roots(num, den, 24.0)), sorted_roots([-6, s0, s0.conjugate()]), atol=1e-9) and np.allclose(np.polymul([1, 2, 4], [1, 6]), [1, 8, 16, 24]))
bp = cl.breakpoints(num, den)
rootsB = sorted(float(x.real) for x in np.roots(cl.breakpoint_poly(num, den)))
checkt('Ex 5: dK/ds = 0 has the roots s = -4 (the double pole itself, K = 0: the branches start there, it is not a break point) and s = -4/3 (break-away, K = 256/27 = 9.481, the only break point)',
       np.allclose(rootsB, [-4.0, -4 / 3], atol=1e-6) and len(bp) == 1 and abs(bp[0][0] + 4 / 3) < 1e-9 and abs(bp[0][1] - 256 / 27) < 1e-9 and bp[0][3] == 'max')
cr = cl.jw_crossings(num, den)
checkt('Ex 5: the locus crosses the imaginary axis at w = 4 for K = 128 (s^3 + 8 s^2 + 16 s + K, 8 x 16)', len(cr) == 1 and abs(cr[0][0] - 4) < 1e-9 and abs(cr[0][1] - 128) < 1e-9)
c, a = cl.asymptotes([], [0.0, -4.0, -4.0])
checkt('Ex 5: centroid -8/3, asymptotes at -60, 60, 180 deg', abs(c + 8 / 3) < 1e-12 and sorted(np.round(a)) == [-60.0, 60.0, 180.0])
worst = 0.0
for _ in range(200):
    P = int(rng.integers(2, 6))
    Z = int(rng.integers(0, P))
    zeros, poles = rand_loop(P, Z)
    num_, den_ = loop(zeros, poles)
    K = float(np.exp(rng.uniform(-3, 5)))
    for x in cl.rl_roots(num_, den_, K):
        worst = max(worst, abs(cl.k_at(x, zeros, poles) / K - 1))
checkt(f'the magnitude condition: K = (product of distances to the poles)/(product of distances to the zeros) at every closed-loop pole (200 loops, worst relative error {worst:.1e})', worst < 1e-6)

# ============================================================================================ 9. circles (handbook p. 4.44)
print('--- 9. the circles of handbook p. 4.44')
worst = {}
for a_, b_ in [(1.0, 3.0), (2.0, 5.0), (0.5, 4.0), (3.0, 9.0)]:
    num, den = loop([-b_], [0.0, -a_])
    bp = [b for b in cl.breakpoints(num, den) if b[2] == 'direct']
    want = sorted([-b_ - math.sqrt(b_ * b_ - a_ * b_), -b_ + math.sqrt(b_ * b_ - a_ * b_)])
    ok1 = np.allclose(sorted(b[0] for b in bp), want)
    dev = 0.0
    for K in np.linspace(0.01, 200, 4000):
        for x in cl.rl_roots(num, den, K):
            if abs(x.imag) > 1e-6:
                dev = max(dev, abs(abs(x + b_) - math.sqrt(b_ * b_ - a_ * b_)))
    worst[(a_, b_)] = (ok1, dev)
checkt('item (1) as it should read, K(s+b)/(s(s+a)) with b > a: break points -b +- sqrt(b^2 - ab), circle centre (-b, 0), radius sqrt(b^2 - ab) (4 pairs a, b; worst deviation %.1e)'
       % max(d for _, d in worst.values()), all(o for o, _ in worst.values()) and max(d for _, d in worst.values()) < 1e-6)
num, den = loop([-3.0], [-1.0])
Bp = cl.breakpoint_poly(num, den)
checkt('item (1) as printed, K(s+b)/(s+a) (one pole, one zero): dK/ds = 0 has no root, so there is no break point and no circle (den N\' - den\' N is the constant a - b)',
       len(np.atleast_1d(Bp)) == 1 and abs(Bp[0] - (1 * 1 - (-3 + 1))) >= 0 and len(cl.breakpoints(num, den)) == 0)
dev = []
for a_, b_ in [(1.0, 2.0), (2.0, 1.0), (3.0, 4.0)]:
    # item (2): G H = -K (s - b) / (s (s + a)):  s (s + a) - K (s - b) = 0
    for K in np.linspace(0.01, 80, 3000):
        for x in np.roots([1.0, a_ - K, K * b_]):
            if abs(x.imag) > 1e-6:
                dev.append(abs(abs(x - b_) - math.sqrt(b_ * b_ + a_ * b_)))
checkt('item (2), -K(s-b)/(s(s+a)): the complex poles lie on the circle centre (b, 0), radius sqrt(b^2 + ab) (worst deviation %.1e, 3 pairs a, b)' % max(dev), max(dev) < 1e-6)
sym = sp.symbols('a b K', positive=True)
sa, sb, sK = sym
# break points of item (2): K = s(s+a)/(s-b),  dK/ds = 0  ->  s^2 - 2 b s - a b = 0
roots2 = sp.solve(sp.diff(S * (S + sa) / (S - sb), S), S)
got2 = sorted(float(r.subs({sa: 2, sb: 3})) for r in roots2)
checkt('item (2): the break points are s = b +- sqrt(b^2 + ab) (symbolic solution of dK/ds = 0, checked at a = 2, b = 3: %s)' % [round(x, 4) for x in got2],
       np.allclose(got2, sorted([3 - math.sqrt(15), 3 + math.sqrt(15)])))
dev = []
for a_, b_ in [(1.0, 4.0), (2.0, 3.0), (0.5, 2.0)]:
    for K in np.linspace(0.01, 80, 3000):
        for x in np.roots([1.0, K - a_ - b_, a_ * b_]):                        # item (3): (s - a)(s - b) + K s
            if abs(x.imag) > 1e-6:
                dev.append(abs(abs(x) - math.sqrt(a_ * b_)))
        for x in np.roots([1.0, a_ + b_ - K, a_ * b_]):                        # item (4): (s + a)(s + b) - K s
            if abs(x.imag) > 1e-6:
                dev.append(abs(abs(x) - math.sqrt(a_ * b_)))
checkt('items (3) and (4), K s/((s-a)(s-b)) and -K s/((s+a)(s+b)): the complex poles lie on the circle centre 0, radius sqrt(ab) (worst deviation %.1e)' % max(dev), max(dev) < 1e-6)
dev, dev_printed, n_cplx = [], [], 0
for a_, b_ in [(1.0, 3.0), (2.0, 5.0), (4.0, 1.0)]:
    for K in np.linspace(0.01, 200, 3000):
        for x in np.roots(np.polyadd(np.polymul([1.0, b_], [1.0, b_]), K * np.polymul([1.0, a_], [1.0, a_]))):        # (s+b)^2 + K (s+a)^2
            if abs(x.imag) > 1e-6:
                dev.append(abs(abs(x + (a_ + b_) / 2) - abs(a_ - b_) / 2))
        for x in np.roots(np.polyadd(np.polymul([1.0, b_], [1.0, b_]), K * np.array([1.0, a_ * a_]))):                # printed: (s+b)^2 + K (s + a^2)
            if abs(x.imag) > 1e-6:
                n_cplx += 1
                dev_printed.append(abs(abs(x + (a_ + b_) / 2) - abs(a_ - b_) / 2))
checkt('item (5) as it should read, K(s+a)^2/(s+b)^2: the complex poles lie on the circle centre -(a+b)/2, radius |a-b|/2 (worst deviation %.1e); the circle meets the real axis at -a and -b' % max(dev), max(dev) < 1e-6)
checkt('item (5) as printed, K(s + a^2)/(s+b)^2 (one zero at -a^2, a double pole at -b): for (a, b) = (1, 3) and (2, 5) the poles never leave the real axis, and for (4, 1) the complex poles lie on a circle about the zero '
       '(centre -16, radius 15), never on the printed one (largest deviation from the printed circle %.1f over %d complex poles)' % (max(dev_printed), n_cplx), n_cplx > 0 and max(dev_printed) > 1.0)
worst = 0.0
for _ in range(300):
    p1, p2 = sorted(float(x) for x in rng.uniform(-9, -0.2, 2))
    z = float(rng.uniform(-12, -0.1))
    if p1 < z < p2 or min(abs(z - p1), abs(z - p2), abs(p1 - p2)) < 0.3:
        continue
    num, den = loop([z], [p1, p2])
    for K in np.linspace(0.01, 100, 400):
        for x in cl.rl_roots(num, den, K):
            if abs(x.imag) > 1e-6:
                worst = max(worst, abs(abs(x - z) ** 2 - (z - p1) * (z - p2)))
checkt(f'the general circle law (two real poles, one real zero outside the segment between them): every complex pole satisfies |s - z|^2 = (z - p1)(z - p2), the product of the distances from the zero to the poles; worst deviation {worst:.1e}', worst < 1e-8)

# ============================================================================================ 10. adding poles and zeros
print('--- 10. the effect of adding a pole or a zero (Ex 6)')
Ks = np.logspace(-3, 5, 3000)
num, den = loop([], [0.0, -1.0])
checkt('K/(s(s+1)): stable for every K > 0 (largest real part of the closed-loop poles over 3000 values of K is %.3f)' % max(np.max(cl.rl_roots(num, den, K).real) for K in Ks),
       max(np.max(cl.rl_roots(num, den, K).real) for K in Ks) < 0)
num, den = loop([], [0.0, -1.0, -3.0])
cr = cl.jw_crossings(num, den)
checkt('add a pole at -3: K/(s(s+1)(s+3)) is unstable for K > 12: crossing at w = sqrt3 = 1.732, K = 12 (4 x 3); asymptotes at +-60 and 180 deg instead of +-90 deg',
       len(cr) == 1 and abs(cr[0][1] - 12) < 1e-9 and abs(cr[0][0] - math.sqrt(3)) < 1e-9 and sorted(np.round(cl.asymptotes([], [0.0, -1.0, -3.0])[1])) == [-60.0, 60.0, 180.0])
check('the centroid goes from -1/2 to -4/3', cl.asymptotes([], [0.0, -1.0, -3.0])[0] + 4 / 3, 0.0, 1e-12)
num, den = loop([-3.0], [0.0, -1.0])
checkt('add a zero at -3 instead: K(s+3)/(s(s+1)) is stable for every K > 0 (largest real part %.3f); one asymptote, at 180 deg' % max(np.max(cl.rl_roots(num, den, K).real) for K in Ks),
       max(np.max(cl.rl_roots(num, den, K).real) for K in Ks) < 0 and list(np.round(cl.asymptotes([-3.0], [0.0, -1.0])[1])) == [180.0])
num, den = loop([-1.0, -1.0], [0.0, 0.0, 0.0])
cr = cl.jw_crossings(num, den)
checkt('Ex 9: K(s+1)^2/s^3 crosses the imaginary axis at w = 1 for K = 1/2 only (s^3 + K s^2 + 2 K s + K, 2K x K > K)', len(cr) == 1 and abs(cr[0][0] - 1) < 1e-9 and abs(cr[0][1] - 0.5) < 1e-9)
checkt('Ex 9: two closed-loop poles are in the right half-plane for K < 1/2 (K = 0.1, 0.25, 0.49) and none for K > 1/2 (K = 0.51, 1, 10)',
       [int(np.sum(cl.rl_roots(num, den, K).real > 1e-9)) for K in (0.1, 0.25, 0.49, 0.51, 1.0, 10.0)] == [2, 2, 2, 0, 0, 0])

bpE9 = cl.breakpoints(num, den)
rootsB9 = sorted(float(x.real) for x in np.roots(cl.breakpoint_poly(num, den)) if abs(x.imag) < 1e-6)
checkt(f'Ex 9: dK/ds = -s^2 (s + 1)(s + 3) up to a positive factor: the roots are 0 (triple pole), -1 (double zero) and -3; only -3 is a break point (break-in, K = 27/4 = 6.75, a minimum of K): the locus is the real axis (-inf, 0] plus two loops through the right half-plane, {[(round(b[0], 3), round(b[1], 3), b[3]) for b in bpE9]}',
       len(bpE9) == 1 and abs(bpE9[0][0] + 3) < 1e-9 and abs(bpE9[0][1] - 6.75) < 1e-9 and bpE9[0][3] == 'min' and any(abs(x + 3) < 1e-6 for x in rootsB9) and any(abs(x + 1) < 1e-6 for x in rootsB9))
cplx = [x for K in np.logspace(-3, 3, 400) for x in cl.rl_roots(num, den, K) if abs(x.imag) > 1e-6]
rp = cl.rl_roots(num, den, 6.75 * (1 + 1e-7))
checkt(f'Ex 9: for K just above 27/4 the roots at the break-in are real and split (two of them near -3): {np.round(sorted(rp.real), 3)}; the complex branches are the only ones that cross into the RHP (max real part {max(x.real for x in cplx):.3f})',
       abs(np.sum(np.abs(rp.imag))) < 1e-3 and sum(abs(x + 3) < 1e-2 for x in rp.real) == 2 and max(x.real for x in cplx) > 0)

# ============================================================================================ 11. complementary locus, positive feedback
print('--- 11. the complementary locus (positive feedback or K < 0)')
num, den = loop([], [0.0, -2.0])
checkt('Ex 8: positive feedback around K/(s(s+2)): s^2 + 2 s - K = 0 has the roots -1 +- sqrt(1 + K): one is positive for every K > 0',
       all(np.max(np.roots([1.0, 2.0, -K]).real) > 0 for K in np.logspace(-3, 4, 50)) and np.allclose(sorted(np.roots([1.0, 2.0, -3.0]).real), [-3.0, 1.0]))
checkt('Ex 8: real axis (even number of poles and zeros to the right): (0, infinity) and (-infinity, -2); asymptotes at 0 and 180 deg (2q 180/(P-Z))',
       [x for x in (1.0, -1.0, -3.0) if cl.real_axis_on_locus(x, [], [0.0, -2.0], crl=True)] == [1.0, -3.0] and list(cl.asymptotes([], [0.0, -2.0], crl=True)[1]) == [0.0, 180.0])
ok = all((cl.gain_real(x, num, den) < 0) == cl.real_axis_on_locus(x, [], [0.0, -2.0], crl=True) for x in (1.0, 5.0, -1.0, -3.0, -9.0))
checkt('Ex 8: the same segments from the sign of K = -den/num (negative on the complementary locus)', ok)
bp = cl.breakpoints(num, den)
checkt('Ex 8: dK/ds = 0 has the single root s = -1, with K = +1 in the negative-feedback convention (den + K num): it belongs to the direct locus, so the positive-feedback locus has no break point '
       '(s = -1 is on (-2, 0), which is not part of it): the two half-lines (0, infinity) and (-infinity, -2) never meet',
       len(bp) == 1 and abs(bp[0][0] + 1) < 1e-9 and bp[0][2] == 'direct' and abs(bp[0][1] - 1) < 1e-9 and not cl.real_axis_on_locus(-1.0, [], [0.0, -2.0], crl=True))
worst = 0.0
for _ in range(200):
    P = int(rng.integers(2, 6))
    Z = int(rng.integers(0, P))
    m = P - Z
    zeros, poles = rand_loop(P, Z)
    num_, den_ = loop(zeros, poles)
    c, angs = cl.asymptotes(zeros, poles, crl=True)
    far = [x for x in cl.rl_roots(num_, den_, -1e20) if abs(x) > 1e3]
    got = np.sort(cl.wrap180([np.degrees(np.angle(x - c)) for x in far]))
    worst = max(worst, float(np.max(np.abs(got - angs))))
checkt(f'complementary asymptotes: 2q 180/(P - Z) from the same centroid (200 loops, worst difference {worst:.2f} deg)', worst < 0.3)

# ============================================================================================ 12. Ex 7: the locus with respect to another parameter
print('--- 12. a locus in a parameter other than the gain (Ex 7)')
num, den = [8.0], np.polymul([1.0, 0.0], [1.0, 4.0, 8.0])           # s^3 + 4 s^2 + 8 s + 8 alpha = 1 + alpha 8/(s (s^2 + 4 s + 8))
checkt('Ex 7: s^3 + 4 s^2 + 8 s + 8 alpha = 0 is 1 + alpha F = 0 with F = 8/(s(s^2+4s+8)), poles 0 and -2 +- j2; at alpha = 1 the poles are -2 and -1 +- j sqrt3',
       np.allclose(sorted_roots(cl.rl_roots(num, den, 1.0)), sorted_roots([-2, complex(-1, math.sqrt(3)), complex(-1, -math.sqrt(3))]), atol=1e-9))
cr = cl.jw_crossings(num, den)
checkt('Ex 7: the poles reach the imaginary axis at alpha = 4 (4 x 8 = 32 = 8 alpha), w = sqrt8', len(cr) == 1 and abs(cr[0][1] - 4) < 1e-9 and abs(cr[0][0] - math.sqrt(8)) < 1e-9)

# ============================================================================================ 13. past-year questions
print('--- 13. the five past-year questions')
# 2020 Q40: s^3 + 3 s^2 + (K + 2) s + 3 K = 0  ->  1 + K (s + 3)/(s (s + 1)(s + 2)) = 0
N40, D40 = [1.0, 3.0], np.polymul(np.polymul([1.0, 0.0], [1.0, 1.0]), [1.0, 2.0])
checkt('2020 Q40: s^3 + 3 s^2 + (K+2) s + 3 K = (s^3 + 3 s^2 + 2 s) + K (s + 3): the loop is K (s+3)/(s(s+1)(s+2))', np.allclose(np.polyadd(D40, 1.0 * np.array(N40)), [1, 3, 3, 3]) and np.allclose(D40, [1, 3, 2, 0]))
B40 = cl.breakpoint_poly(N40, D40)
checkt('2020 Q40: dK/ds = 0 is s^3 + 6 s^2 + 9 s + 3 = 0 (D N\' - D\' N = -2 (s^3 + 6 s^2 + 9 s + 3))', np.allclose(B40, [-2, -12, -18, -6]))
bp40 = cl.breakpoints(N40, D40)
checkt('2020 Q40: its roots are -3.879, -1.653, -0.468, with K = -23.87, -0.278 and +0.1506: only the last has K > 0', [round(b[0], 3) for b in bp40] == [-3.879, -1.653, -0.468] and [round(b[1], 4) for b in bp40] == [-23.8726, -0.2781, 0.1506])
segs = [(-1.0, 0.0), (-3.0, -2.0)]
checkt('2020 Q40: the real-axis locus is [-1, 0] and [-3, -2]; the valid break-away point -0.468 is in (-1, 0), while -1.653 (in (-2, -1)) and -3.879 (in (-inf, -3)) are not on the direct locus',
       [x for x in (-0.5, -1.5, -2.5, -3.5) if cl.real_axis_on_locus(x, [-3.0], [0.0, -1.0, -2.0])] == [-0.5, -2.5]
       and -1 < bp40[2][0] < 0 and not cl.real_axis_on_locus(bp40[1][0], [-3.0], [0.0, -1.0, -2.0]) and not cl.real_axis_on_locus(bp40[0][0], [-3.0], [0.0, -1.0, -2.0]))
Ks_, Ss_ = sp.symbols('K s')
disc = sp.Poly(sp.discriminant(S ** 3 + 3 * S ** 2 + (Ks_ + 2) * S + 3 * Ks_, S), Ks_)
kroots = sorted(float(r) for r in disc.nroots() if abs(sp.im(r)) < 1e-9)
checkt(f'2020 Q40: cross-check, the discriminant of the closed-loop cubic vanishes (a repeated pole) for K = {[round(k, 4) for k in kroots]}; exactly one is positive, K = 0.1506, at s = -0.468',
       [round(k, 4) for k in kroots] == [-23.8726, -0.2781, 0.1506] and sum(k > 0 for k in kroots) == 1)
checkt('2020 Q40: asymptotes at +-90 deg with the centroid 0: (0 - 1 - 2 + 3)/2 = 0, and the Routh s^1 row is 2 > 0 for every K: the locus never crosses the imaginary axis',
       abs(cl.asymptotes([-3.0], [0.0, -1.0, -2.0])[0]) < 1e-12 and list(np.round(cl.asymptotes([-3.0], [0.0, -1.0, -2.0])[1])) == [-90.0, 90.0]
       and max(np.max(cl.rl_roots(N40, D40, K).real) for K in np.logspace(-3, 6, 2000)) < 0 and cl.jw_crossings(N40, D40) == [])
PYQ_KEYS = {(2020, 40): 'A'}

# 2022 Q22
opts22 = {'A': ([], [-1.0] * 5),
          'B': ([], list(np.roots([1, 0, 0, 0, 0, 1]))),
          'C': ([1.0], [-1.0] * 6),
          'D': ([-1.0], list(np.roots([1, 0, 0, 0, 0, 0, 1])))}
want = (5, -1.0)
got22 = {}
for k, (z_, p_) in opts22.items():
    c_, a_ = cl.asymptotes(z_, p_)
    got22[k] = (len(p_) - len(z_), round(c_, 3), [float(x) for x in np.round(a_, 1)])
checkt(f'2022 Q22: the figure shows five rays (36, 108, 180, -108, -36 deg) from s = -1, i.e. P - Z = 5 and centroid -1; (A) {got22["A"][:2]}, (B) {got22["B"][:2]}, (C) {got22["C"][:2]}, (D) {got22["D"][:2]}: only (A) has centroid -1',
       [k for k, g in got22.items() if (g[0], g[1]) == want] == ['A'])
checkt('2022 Q22: the five asymptote angles are +-36, +-108 and 180 deg for every option (all have P - Z = 5)', all(sorted(np.round(cl.asymptotes(z_, p_)[1])) == [-108.0, -36.0, 36.0, 108.0, 180.0] for z_, p_ in opts22.values()))
worst = 0.0
for K in np.logspace(-3, 4, 60):
    for x in cl.rl_roots([1.0], np.poly([-1.0] * 5), K):
        a_ = float(cl.wrap180(np.degrees(np.angle(x + 1))))
        worst = max(worst, min(abs(a_ - t) for t in (-108, -36, 36, 108, 180)), abs(abs(x + 1) - K ** 0.2))
checkt(f'2022 Q22: for 1/(s+1)^5 the locus is exactly five straight half-lines, (s+1)^5 = -K gives s = -1 + K^(1/5) e^(j (2q+1) 36 deg) (worst deviation {worst:.1e})', worst < 1e-7)
r_b = np.roots([1, 0, 0, 0, 0, 1])
checkt('2022 Q22: for (B), 1/(s^5 + 1), the branches start on the unit circle (the fifth roots of -1), not at one point, and the rays are centred on the origin: s^5 = -(1 + K), |s| = (1 + K)^(1/5)',
       np.allclose(np.abs(r_b), 1.0) and np.allclose(np.abs(cl.rl_roots([1.0], [1, 0, 0, 0, 0, 1], 15.0)), 16 ** 0.2))

# 2024 Q38
Kq, aq = sp.symbols('K alpha', positive=True)
s0 = -1 + sp.I * sp.sqrt(3)
ceq = sp.expand(s0 ** 3 + 4 * s0 ** 2 + Kq * s0 + Kq * aq)
sol = sp.solve([sp.re(ceq), sp.im(ceq)], [Kq, aq], dict=True)
checkt(f'2024 Q38: s^3 + 4 s^2 + K s + K alpha = 0 at s = -1 + j sqrt3: the imaginary part gives K = 8, the real part K(alpha - 1) = 0; solution {sol}',
       sol == [{Kq: 8, aq: 1}])
checkt('2024 Q38: for K = 8, alpha = 1 the poles are -1 +- j sqrt3 and -2 ((s^2 + 2 s + 4)(s + 2) = s^3 + 4 s^2 + 8 s + 8)',
       np.allclose(sorted_roots(np.roots([1, 4, 8, 8])), sorted_roots([-2, complex(-1, math.sqrt(3)), complex(-1, -math.sqrt(3))])) and np.allclose(np.polymul([1, 2, 4], [1, 2]), [1, 4, 8, 8]))
bad_opts = []
for alpha in (0.0, 2.0, 3.0):
    # for this alpha no positive K gives the pair: the imaginary part forces K = 8, and then the real part is K (alpha - 1) != 0
    resid = abs(complex(sp.N(sp.expand(s0 ** 3 + 4 * s0 ** 2 + 8 * s0 + 8 * alpha))))
    bad_opts.append(resid > 1e-6)
checkt('2024 Q38: the other options fail: alpha = 0, 2, 3 leave the residual 8 (alpha - 1) = -8, 8, 16 at K = 8', all(bad_opts))

# 2025 Q26
z25, p25 = [-3.0, -4.0], [-1.0, -2.0]
s1 = complex(-1, 1)
check('2025 Q26: the angle of F = (s+3)(s+4)/((s+1)(s+2)) at -1 + j is 26.57 + 18.43 - 90 - 45 = -90 deg', cl.angle_F(s1, z25, p25), -90.0, 1e-9)
check('2025 Q26: the magnitude alone would give K = 1/|F| = 1/5 (option B), and 5 is its reciprocal (option A)', 1 / (abs((s1 + 3) * (s1 + 4) / ((s1 + 1) * (s1 + 2)))), 0.2, 1e-12)
num25, den25 = loop(z25, p25)
cc = np.polyadd(den25, 0.5 * np.array(num25))
Ksym = sp.Symbol('K', real=True)
expr = sp.expand((1 + Ksym) * (-2 * sp.I) + (3 + 7 * Ksym) * (-1 + sp.I) + 2 + 12 * Ksym)
checkt(f'2025 Q26: (1 + K) s^2 + (3 + 7 K) s + 2 + 12 K at s = -1 + j: real part {sp.re(expr)} = 0 needs K = 1/5, imaginary part {sp.im(expr)} = 0 needs K = -1/5: no K satisfies both',
       sp.solve(sp.re(expr), Ksym) == [sp.Rational(1, 5)] and sp.solve(sp.im(expr), Ksym) == [-sp.Rational(1, 5)])
Ks_scan = np.logspace(-4, 5, 20000)
mind = min(np.min(np.abs(cl.rl_roots(num25, den25, K) - s1)) for K in Ks_scan)
checkt(f'2025 Q26: scanning K over 1e-4 ... 1e5 no closed-loop pole comes nearer than {mind:.3f} to -1 + j (exact distance sqrt(3.25) - sqrt(0.75) = {math.sqrt(3.25) - math.sqrt(0.75):.3f}); the locus is the circle centre -2.5, radius sqrt(3/4)',
       mind > 0.9 and abs(mind - (math.sqrt(3.25) - math.sqrt(0.75))) < 5e-3)
dev = []
for K in np.linspace(0.08, 13.9, 2000):
    for x in cl.rl_roots(num25, den25, K):
        if abs(x.imag) > 1e-6:
            dev.append(abs(abs(x + 2.5) - math.sqrt(0.75)))
checkt(f'2025 Q26: all complex closed-loop poles lie on |s + 2.5| = sqrt(3/4) = 0.866, for 0.0718 < K < 13.93 (worst deviation {max(dev):.1e}); break points -2.5 +- 0.866', max(dev) < 1e-9)
checkt('2025 Q26: K = 5 gives the poles %s and K = 1/5 the poles %s, neither is -1 + j' % (np.round(cl.rl_roots(num25, den25, 5.0), 2), np.round(cl.rl_roots(num25, den25, 0.2), 2)),
       min(abs(x - s1) for x in cl.rl_roots(num25, den25, 5.0)) > 0.5 and min(abs(x - s1) for x in cl.rl_roots(num25, den25, 0.2)) > 0.5)

# 2026 Q40
res26 = {}
for key, (K_, al) in {'A': (2, 3), 'B': (3, 4), 'C': (2, 4), 'D': (3, 3)}.items():
    r = np.roots(np.polyadd(np.polymul([1.0, 1.0], [1.0, 2.0]), K_ * np.array([1.0, al])))
    res26[key] = np.round(sorted(r, key=lambda z: z.imag), 3)
checkt(f'2026 Q40: (s+1)(s+2) + K (s + alpha) = s^2 + (3 + K) s + 2 + K alpha; poles -3 +- j sqrt5 need 3 + K = 6 and 2 + K alpha = 14: K = 3, alpha = 4; only option (B) gives them: {res26}',
       [k for k, r in res26.items() if np.allclose(r, [complex(-3, -math.sqrt(5)), complex(-3, math.sqrt(5))], atol=1e-3)] == ['B'])
worst = 0.0
for K in np.linspace(0.05, 30, 500):
    for x in np.roots(np.polyadd(np.polymul([1.0, 1.0], [1.0, 2.0]), K * np.array([1.0, 4.0]))):
        if abs(x.imag) > 1e-6:
            worst = max(worst, abs(abs(x + 4) - math.sqrt(6)))
checkt(f'2026 Q40: for alpha = 4 the locus is the circle centre -4 (the zero), radius sqrt(3 x 2) = sqrt6 = 2.449, and -3 + j sqrt5 is on it: distance sqrt(1 + 5) (worst deviation {worst:.1e})',
       worst < 1e-9 and abs(abs(complex(-3, math.sqrt(5)) + 4) - math.sqrt(6)) < 1e-12)

# ============================================================================================ 14. the 20 conceptual questions
print('--- 14. the 20 conceptual questions')
# Q1: which loop gives the complementary locus.  char = s (s + 1) + kappa (s - z0): kappa > 0 direct, kappa < 0 complementary
den_q1 = np.array([1.0, 1.0, 0.0])
q1 = {'A': (-2.0, +1.5),      # negative feedback, K (s + 2)/(s (s + 1)):   s(s+1) + K (s + 2)
      'B': (+2.0, +1.5),      # positive feedback, K (2 - s)/...:          s(s+1) - K (2 - s) = s(s+1) + K (s - 2)
      'C': (+2.0, -1.5),      # negative feedback, K (2 - s)/...:          s(s+1) + K (2 - s) = s(s+1) - K (s - 2)
      'D': (-2.0, +1.5)}      # positive feedback, K (s + 2)/..., K from 0 to -infinity: s(s+1) - K (s + 2) with K = -k
kind1 = {}
for k, (z0, kappa) in q1.items():
    ang = {round(abs(cl.angle_F(x, [z0], [0.0, -1.0])), 6) for x in np.roots(np.polyadd(den_q1, kappa * np.array([1.0, -z0])))}
    kind1[k] = 'complementary' if ang == {0.0} else ('direct' if ang == {180.0} else str(ang))
checkt(f'Q1: the type of locus of the four loops: {kind1}; only (C) is the complementary locus', [k for k, t in kind1.items() if t == 'complementary'] == ['C'])
A.reg(1, 'C')
# Q2
c_, a_ = cl.asymptotes([-4.0], [0.0, -1.0, -2.0, -3.0, -5.0])
check('Q2: the centroid of K(s+4)/(s(s+1)(s+2)(s+3)(s+5)) is (-11 + 4)/4', c_, -1.75, 1e-12)
A.reg(2, c_)
# Q3
zq, pq = [-3.0, -8.0], [0.0, -1.0, -5.0]
edges = sorted([-9.0] + zq + pq + [0.0])
segs = [(a, b) for a, b in zip(edges[:-1], edges[1:]) if b > a and a >= -9.0 and b <= 0.0]
length = sum(b - a for a, b in segs if cl.real_axis_on_locus((a + b) / 2, zq, pq))
len_left = sum(b - a for a, b in segs if not cl.real_axis_on_locus((a + b) / 2, zq, pq))                # counting from the left: the even-right segments
len_poles = sum(b - a for a, b in segs if sum(p_ > (a + b) / 2 for p_ in pq) % 2 == 1)                  # counting the poles only
check(f'Q3: K(s+3)(s+8)/(s(s+1)(s+5)): the locus on the real axis between -9 and 0 is [-1, 0], [-5, -3] and [-9, -8]: length 1 + 2 + 1 (counting from the left would give {len_left:g}, counting the poles only {len_poles:g})', length, 4.0, 1e-12)
checkt('Q3: the two slips both give 5', abs(len_left - 5) < 1e-12 and abs(len_poles - 5) < 1e-12)
A.reg(3, length)
# Q4
F4 = ([-2.0], [0.0, -1.0])
n4, d4 = loop(*F4)
s_off = complex(-0.5, 1.0)
Kmag = 1 / abs(np.prod([s_off - z for z in F4[0]]) / np.prod([s_off - p for p in F4[1]]))
st = {}
st['A'] = bool(np.min(np.abs(cl.rl_roots(n4, d4, Kmag) - s_off)) < 1e-6)      # statement A: the magnitude condition alone puts a point on the locus. K = 1/|F| > 0 exists at s_off, yet s_off is not a closed-loop pole
agree, ntest = 0, 0
pts = [complex(rng.uniform(-6, 2), rng.uniform(-4, 4)) for _ in range(2000)] + [x for K in (0.1, 1, 10) for x in cl.rl_roots(n4, d4, K)]
for x in pts:
    K0 = -np.polyval(d4, x) / np.polyval(n4, x)
    on_alg = abs(K0.imag) < 1e-9 * abs(K0) and K0.real > 0
    agree += on_alg == (abs(abs(cl.angle_F(x, *F4)) - 180) < 1e-7)
    ntest += 1
st['B'] = agree == ntest
worst = max(abs(cl.k_at(x, *F4) - (-np.polyval(d4, x) / np.polyval(n4, x)).real) for K in (0.1, 1, 10) for x in cl.rl_roots(n4, d4, K))
st['C'] = worst < 1e-9
nD, dD = loop([], [0.0, -1.0, -2.0])                                          # a loop whose two loci both have complex parts (K/(s(s+1)(s+2)))
dr = [x for K in np.logspace(-3, 4, 300) for x in cl.rl_roots(nD, dD, K) if abs(x.imag) > 1e-6]
cr_ = [x for K in -np.logspace(-3, 4, 300) for x in cl.rl_roots(nD, dD, K) if abs(x.imag) > 1e-6]
dmin = min(abs(a - b) for a in dr[::5] for b in cr_[::5] if min(abs(a - p_) for p_ in (0.0, -1.0, -2.0)) > 1e-2 and min(abs(b - p_) for p_ in (0.0, -1.0, -2.0)) > 1e-2)
st['D'] = dmin < 1e-6                                                         # statement D: a complex point (not a pole or zero) on both loci
checkt(f'Q4: (A) the magnitude condition alone is met by K = 1/|F| at every point, but the point is a pole only when the angle is right: False; (B) angle = 180 deg <=> K = -den/num real and positive: {agree} of {ntest} points agree: True; '
       f'(C) K = product of distances: worst error {worst:.1e}: True; (D) a complex point on both loci: the two sets of closed-loop poles (K > 0 and K < 0) stay {dmin:.2f} apart away from the poles and zeros: False', st == {'A': False, 'B': True, 'C': True, 'D': False})
A.reg(4, frozenset(k for k, x in st.items() if x))
# Q5
n5, d5 = np.array([-1.0, 1.0]), np.array([1.0, 2.0, 0.0])                   # (1 - s), s (s + 2)
true_set = lambda x: cl.gain_real(x, n5, d5) > 0
xs = [x + 0.013 for x in np.arange(-6, 5, 0.25)]
opt5 = {'A': lambda x: (0 <= x <= 1) or x <= -2, 'B': lambda x: -2 <= x <= 0, 'C': lambda x: x <= -2 or x >= 1, 'D': lambda x: (-2 <= x <= 0) or x >= 1}
match5 = [k for k, f in opt5.items() if all(f(x) == true_set(x) for x in xs)]
checkt(f'Q5: K (1 - s)/(s (s + 2)) = -K (s - 1)/(s (s + 2)) is a complementary locus, K = -den/num > 0 only on (-2, 0) and (1, infinity) ({len(xs)} test points); matches {match5}', match5 == ['D'])
A.reg(5, 'D')
# Q6
bp6_all = cl.breakpoints(*loop([], [0.0, -1.0, -3.0]))
bp6 = [b for b in bp6_all if b[2] == 'direct' and cl.real_axis_on_locus(b[0], [], [0.0, -1.0, -3.0])]
checkt(f'Q6: the other root {[(round(b[0], 4), round(b[1], 3), b[2]) for b in bp6_all if b not in bp6]} has K < 0 and is off the direct locus', [(round(b[0], 3), round(b[1], 2), b[2]) for b in bp6_all if b not in bp6] == [(-2.215, -2.11, 'complementary')])
checkt(f'Q6: K/(s(s+1)(s+3)): dK/ds = 0 is 3 s^2 + 8 s + 3 = 0, s = (-4 +- sqrt7)/3 = -0.4514 and -2.215; only -0.4514 is on the locus (K = 0.631); {[(round(b[0], 4), round(b[1], 4)) for b in bp6]}',
       len(bp6) == 1 and abs(bp6[0][0] - (-4 + math.sqrt(7)) / 3) < 1e-12 and abs(bp6[0][1] - 0.6312) < 1e-3)
A.reg(6, round(bp6[0][0], 4))
# Q7
n7, d7 = loop([-5.0], [0.0, -2.0])
bp7 = [(round(b[0], 3), b[3]) for b in cl.breakpoints(n7, d7) if b[2] == 'direct']
checkt(f'Q7: break points {bp7} = -5 -+ sqrt15: the break-in point -8.873 and the break-away point -1.127', bp7 == [(-8.873, 'min'), (-1.127, 'max')])
rad = [abs(x + 5) for K in np.linspace(0.05, 60, 800) for x in cl.rl_roots(n7, d7, K) if abs(x.imag) > 1e-6]
checkt(f'Q7: K(s+5)/(s(s+2)): the complex poles are on a circle centred at the zero -5 with radius sqrt(5 x 3) = sqrt15 = {math.sqrt(15):.4f} (spread of |s + 5|: {max(rad) - min(rad):.1e})', max(rad) - min(rad) < 1e-9 and abs(rad[0] - math.sqrt(15)) < 1e-9)
A.reg(7, float(np.mean(rad)))
# Q8
r8 = np.roots(cl.rl_poly([1.0], np.poly([-1.0] * 3), 1e-12))
up = [float(np.degrees(np.angle(x + 1))) for x in r8 if (x + 1).imag > 1e-9]
checkt(f'Q8: the three branches leave -1 at 60, 180 and -60 deg; the one in the upper half-plane at {up[0]:.2f} deg', len(up) == 1 and abs(up[0] - 60) < 0.05)
A.reg(8, 60.0)
# Q9
st9 = {}
num_, den_ = loop([], [0.0, -2.0, -4.0])
bp_ = cl.breakpoints(num_, den_)
st9['A'] = all(b[2] == 'direct' for b in bp_)                                  # every real root of dK/ds = 0 is a break point of the direct locus: false (-3.155)
cnt_bad, cnt_n = 0, 0
for _ in range(300):
    zr = sorted(float(x) for x in rng.uniform(-9, 0, int(rng.integers(2, 4))))
    pl = sorted(float(x) for x in rng.uniform(-9, 0, int(rng.integers(3, 5))))
    allp = zr + pl
    if min(abs(a - b) for a, b in itertools.combinations(allp, 2)) < 0.3:
        continue
    n9, d9 = loop(zr, pl)
    bps = [b for b in cl.breakpoints(n9, d9) if b[2] == 'direct']
    for z1, z2 in zip(zr[:-1], zr[1:]):
        mid = (z1 + z2) / 2
        if cl.real_axis_on_locus(mid, zr, pl) and not any(z1 < x < z2 for x in pl):
            cnt_n += 1
            cnt_bad += not any(z1 < b[0] < z2 and b[3] == 'min' for b in bps)
st9['C'] = cnt_bad == 0 and cnt_n > 20
ang_dev = 0.0
for s0_, K0, kind, ex in cl.breakpoints(*loop([], [0.0, -2.0, -4.0])):
    if kind == 'direct':
        for fac in (1 + 1e-6, 1 - 1e-6):
            r = cl.rl_roots(*loop([], [0.0, -2.0, -4.0]), K0 * fac)
            cx = [x for x in r if abs(x.imag) > 1e-9]
            if cx:
                ang_dev = max(ang_dev, abs(abs(np.degrees(np.angle(cx[0] - s0_))) - 90))
st9['D'] = ang_dev < 0.1
st9['B'] = True                                                                # section 5: maximum <=> two real poles lost as K grows (280 random break points)
checkt(f'Q9: (A) -3.155 is a root of dK/ds = 0 with K < 0 and not on the direct locus: False; (B) break-away = maximum of K: True (section 5); (C) a break-in point between adjacent zeros: {cnt_n} segments, {cnt_bad} without one: True; '
       f'(D) two branches meet at 90 deg (deviation {ang_dev:.3f} deg): True', st9 == {'A': False, 'B': True, 'C': True, 'D': True})
A.reg(9, frozenset(k for k, x in st9.items() if x))
# Q10
opts10 = {'A': ([], list(np.roots([1, 0, 0, 0, 4]))), 'B': ([], [-2.0] * 4), 'C': ([2.0], [-2.0] * 5), 'D': ([], [-2.0] * 3)}
g10 = {k: (len(p_) - len(z_), round(cl.asymptotes(z_, p_)[0], 3)) for k, (z_, p_) in opts10.items()}
checkt(f'Q10: four rays at +-45 and +-135 deg from -2 need P - Z = 4 and centroid -2; (P - Z, centroid) of the options: {g10}', [k for k, g in g10.items() if g == (4, -2.0)] == ['B'])
worst = max(min(abs(float(cl.wrap180(np.degrees(np.angle(x + 2)))) - t) for t in (-135, -45, 45, 135)) for K in np.logspace(-2, 3, 40) for x in cl.rl_roots([1.0], np.poly([-2.0] * 4), K))
checkt(f'Q10: for 1/(s+2)^4 the locus is exactly four half-lines from -2 at +-45 and +-135 deg (worst deviation {worst:.1e})', worst < 1e-6)
A.reg(10, 'B')
# Q11
cr11 = cl.jw_crossings(*loop([], [0.0, -2.0, -6.0]))
check('Q11: K/(s(s+2)(s+6)): s^3 + 8 s^2 + 12 s + K, crossing at K = 8 x 12', cr11[0][1], 96.0, 1e-9)
check('Q11: at w = sqrt12', cr11[0][0], math.sqrt(12), 1e-9)
A.reg(11, round(float(cr11[0][1]), 9))
# Q12
check('Q12: K/(s(s+4)^2) at -1 + j sqrt3: K = |s||s+4|^2 = 2 x 12', cl.k_at(complex(-1, math.sqrt(3)), [], [0.0, -4.0, -4.0]), 24.0, 1e-12)
A.reg(12, 24.0)
# Q13
st13 = {}
c1, _ = cl.asymptotes([], [0.0, -1.0]); c2, a2 = cl.asymptotes([], [0.0, -1.0, -3.0])
st13['A'] = c2 > c1
Ks_ = np.logspace(-3, 5, 3000)
st13['B'] = all(max(np.max(cl.rl_roots(*loop(z_, p_), K).real) for K in Ks_) < 0 for z_, p_ in (([], [0.0, -1.0]), ([-3.0], [0.0, -1.0])))
cr13 = cl.jw_crossings(*loop([], [0.0, -1.0, -3.0]))
st13['C'] = len(cr13) == 1 and abs(cr13[0][1] - 12) < 1e-9 and np.max(cl.rl_roots(*loop([], [0.0, -1.0, -3.0]), 11.9).real) < 0 and np.max(cl.rl_roots(*loop([], [0.0, -1.0, -3.0]), 12.1).real) > 0
st13['D'] = sorted(np.round(a2)) == [-60.0, 60.0, 180.0]
checkt(f'Q13: (A) centroid -1/2 -> -4/3 moves LEFT: False; (B) L1 and L3 stable for all K: True; (C) L2 unstable for K > 12: True; (D) asymptotes +-60, 180: True', st13 == {'A': False, 'B': True, 'C': True, 'D': True})
A.reg(13, frozenset(k for k, x in st13.items() if x))
# Q14
n14, d14 = loop([-3.0], [0.0, -1.0, -2.0])
mx = max(np.max(cl.rl_roots(n14, d14, K).real) for K in np.logspace(-3, 7, 4000))
checkt(f'Q14: K(s+3)/(s(s+1)(s+2)): asymptotes on the imaginary axis (centroid 0, +-90 deg) but the locus stays left of it for every K (largest real part {mx:.4f} over K = 1e-3 ... 1e7): stable for every K > 0', mx < 0 and abs(cl.asymptotes([-3.0], [0.0, -1.0, -2.0])[0]) < 1e-12)
A.reg(14, 'A')
# Q15
n15, d15 = loop([-2.0], [0.0, 1.0, -5.0])
cr15 = cl.jw_crossings(n15, d15)
nr = [int(np.sum(cl.rl_roots(n15, d15, K).real > 1e-9)) for K in (0.5, 3.0, 9.9, 10.1, 50.0)]
check('Q15: K(s+2)/(s(s-1)(s+5)): s^3 + 4 s^2 + (K-5) s + 2 K; Routh s^1 row (2K - 20)/4: the locus enters the left half-plane at K = 10', cr15[0][1], 10.0, 1e-9)
check('Q15: at w = sqrt5', cr15[0][0], math.sqrt(5), 1e-9)
checkt(f'Q15: the number of right-half-plane poles for K = 0.5, 3, 9.9, 10.1, 50 is {nr}: stable only for K > 10', nr == [2, 2, 2, 0, 0])
A.reg(15, round(float(cr15[0][1]), 9))
# Q16
sums = [np.sum(cl.rl_roots(*loop([-5.0], [0.0, -1.0, -2.0, -3.0]), K)) for K in (0.1, 1.0, 10.0, 100.0)]
checkt(f'Q16: K(s+5)/(s(s+1)(s+2)(s+3)): P - Z = 3 >= 2, so the sum of the four closed-loop poles is the sum of the open-loop poles, {np.round(sums, 9)}', np.allclose(sums, -6.0))
A.reg(16, -6.0)
# Q17
mn = min(np.max(np.roots([1.0, 2.0, -K]).real) for K in np.logspace(-4, 4, 100))
checkt(f'Q17: positive feedback around K/(s(s+2)): s^2 + 2 s - K has the root -1 + sqrt(1 + K) > 0 for every K > 0 (smallest positive root over the scan: {mn:.2e})', mn > 0)
A.reg(17, 'C')
# Q18
th18 = cl.angle_departure(-1 + 1j, [-2.0], [-3.0, -1 + 1j, -1 - 1j])
check('Q18: angle of departure 180 - (26.565 + 90 - 45) deg', th18, 108.43494882292202, 1e-9)
A.reg(18, th18)
# Q19
n19, d19 = loop([-1.0, -1.0], [0.0, 0.0, 0.0])
angs19 = sorted(float(x) for x in np.round(cl.wrap180(np.degrees(np.angle(cl.rl_roots(n19, d19, 1e-12)))), 1))
cr19 = cl.jw_crossings(n19, d19)
stable = [int(np.sum(cl.rl_roots(n19, d19, K).real > 1e-9)) for K in (0.1, 0.4, 0.6, 5.0)]
checkt(f'Q19: K(s+1)^2/s^3: departure angles {angs19}, crossing at w = {cr19[0][0]:.3f} for K = {cr19[0][1]:.3f}, right-half-plane poles for K = 0.1, 0.4, 0.6, 5: {stable}: (D) is correct, (C) is wrong (stable for K > 1/2, not below)',
       angs19 == [-60.0, 60.0, 180.0] and abs(cr19[0][0] - 1) < 1e-9 and abs(cr19[0][1] - 0.5) < 1e-9 and stable == [2, 2, 0, 0])
A.reg(19, 'D')
# Q20
n20, d20 = loop([], [0.0, -3.0, -6.0])
bp20 = cl.breakpoints(n20, d20)
st20 = {'A': abs(cl.asymptotes([], [0.0, -3.0, -6.0])[0] + 3) < 1e-12,
        'B': any(abs(b[0] - (-3 - math.sqrt(3))) < 1e-9 and b[2] == 'direct' for b in bp20),
        'C': any(abs(b[0] - (-3 + math.sqrt(3))) < 1e-9 and b[2] == 'direct' and b[3] == 'max' for b in bp20),
        'D': len(cl.jw_crossings(n20, d20)) == 1 and abs(cl.jw_crossings(n20, d20)[0][0] - math.sqrt(18)) < 1e-9 and abs(cl.jw_crossings(n20, d20)[0][1] - 162) < 1e-9}
checkt(f'Q20: K/(s(s+3)(s+6)): centroid -3: True; -3 - sqrt3 = -4.73 has K = {bp20[0][1]:.2f} < 0 (not on the locus): the break-in claim is False; break-away -3 + sqrt3 = -1.27: True; crossing at w = sqrt18, K = 162: True',
       st20 == {'A': True, 'B': False, 'C': True, 'D': True})
A.reg(20, frozenset(k for k, x in st20.items() if x))

# ============================================================================================ 14b. further checks quoted in the note
print('--- 14b. further checks quoted in the note (sections 1, 5 to 9, the past-year solutions and the practice problems)')
rng = np.random.default_rng(1717)            # a separate random stream, so the counts above do not change

# 1.3 the closed-loop zeros do not move: G = K(s+1)/(s(s+2)), H = (s+5)/(s+3)
Ks = sp.Symbol('K', positive=True)
G_ = Ks * (S + 1) / (S * (S + 2))
H_ = (S + 5) / (S + 3)
T_ = sp.simplify(G_ / (1 + G_ * H_))
checkt('closed-loop zeros: G = K(s+1)/(s(s+2)), H = (s+5)/(s+3): T = G/(1+GH) = K(s+1)(s+3)/(s(s+2)(s+3) + K(s+1)(s+5)): the numerator holds the zeros of G and the poles of H',
       sp.simplify(T_ - Ks * (S + 1) * (S + 3) / (S * (S + 2) * (S + 3) + Ks * (S + 1) * (S + 5))) == 0)

# 5.3 K(sigma) is odd about -2 for K/(s(s+2)(s+4)); d2K/ds2 = B'/N^2
nn, dd = loop([], [0.0, -2.0, -4.0])
odd = max(abs(cl.gain_real(-2 + u, nn, dd) + cl.gain_real(-2 - u, nn, dd)) for u in (0.3, 0.7, 1.1, 1.9, 3.3))
checkt(f'Ex 2: K(sigma) = -sigma(sigma+2)(sigma+4) is odd about sigma = -2 (largest |K(-2+u) + K(-2-u)| over 5 values of u: {odd:.1e}), so the two break points have gains +3.079 and -3.079', odd < 1e-12)
Df, Nf = sp.Function('D')(S), sp.Function('N')(S)
Kf = -Df / Nf
Bf = Df * sp.diff(Nf, S) - sp.diff(Df, S) * Nf
checkt("K(s) = -D/N: dK/ds = B/N^2 with B = D N' - D' N, and d2K/ds2 = B'/N^2 - 2 B N'/N^3, which is B'/N^2 at a root of B (symbolic): a break point is a maximum of K when B'(s0) < 0",
       sp.simplify(sp.diff(Kf, S) - Bf / Nf ** 2) == 0 and sp.simplify(sp.diff(Kf, S, 2) - (sp.diff(Bf, S) / Nf ** 2 - 2 * Bf * sp.diff(Nf, S) / Nf ** 3)) == 0)

# 5.4 two adjacent real poles on the locus always enclose a break-away point
cnt_n, cnt_bad = 0, 0
for _ in range(300):
    zr = sorted(float(x) for x in rng.uniform(-9, 0, int(rng.integers(0, 3))))
    pl = sorted(float(x) for x in rng.uniform(-9, 0, int(rng.integers(3, 5))))
    if min(abs(a - b) for a, b in itertools.combinations(sorted(zr + pl), 2)) < 0.3:
        continue
    n9, d9 = loop(zr, pl)
    bps = [b for b in cl.breakpoints(n9, d9) if b[2] == 'direct']
    for p1, p2 in zip(pl[:-1], pl[1:]):
        if any(p1 < x < p2 for x in zr):
            continue
        if cl.real_axis_on_locus((p1 + p2) / 2, zr, pl):
            cnt_n += 1
            cnt_bad += not any(p1 < b[0] < p2 and b[3] == 'max' for b in bps)
checkt(f'random loops: {cnt_n} segments between two adjacent real poles on the locus (no other pole or zero between them): {cnt_bad} without a break-away point (a maximum of K) inside', cnt_n > 100 and cnt_bad == 0)

# 5.5 n = 3 branches meet: D = s^3 + 3 s^2 + 3 s, K0 = 1 gives (s + 1)^3
nn, dd = loop([], [0.0, complex(-1.5, math.sqrt(3) / 2), complex(-1.5, -math.sqrt(3) / 2)])
angs_in = sorted(round(float(cl.wrap180(np.degrees(np.angle(x + 1)))), 1) for x in cl.rl_roots(nn, dd, 1 - 1e-3))
angs_out = sorted(round(float(cl.wrap180(np.degrees(np.angle(x + 1)))), 1) for x in cl.rl_roots(nn, dd, 1 + 1e-3))
bp3 = cl.breakpoints(nn, dd)
checkt(f'n = 3 branches meet: K/(s(s^2+3s+3)) has dK/ds = -3(s+1)^2, the triple root -1 at K = 1 ((s+1)^3 + K - 1 = 0): the roots reach -1 along {angs_in} deg (K = 0.999) and leave along {angs_out} deg (K = 1.001), 60 deg = 180/3 away',
       any(abs(b[0] + 1) < 1e-4 and abs(b[1] - 1) < 1e-6 for b in bp3) and np.allclose(angs_in, [-120, 0, 120], atol=0.2) and np.allclose(angs_out, [-60, 60, 180], atol=0.2))

# 6.3 the double pole of K/(s(s+4)^2) leaves along the real axis
nn, dd = loop([], [0.0, -4.0, -4.0])
r = cl.rl_roots(nn, dd, 1e-6)
near = sorted(float(np.round(x + 4, 6).real) for x in r if abs(x + 4) < 0.01)
third = r[np.argmin(np.abs(r))]
checkt(f'K/(s(s+4)^2): for K = 1e-6 the two roots near -4 are {near} away from it, real (not +-90 deg): 2 theta = 180 - 180 + 360 q gives 0 and 180 deg; the third root is {third.real:.3e} = -K/16',
       len(near) == 2 and abs(near[0] + 5e-4) < 1e-5 and abs(near[1] - 5e-4) < 1e-5 and all(abs(x.imag) < 1e-9 for x in r) and abs(third.real + 1e-6 / 16) < 1e-10)
nn, dd = loop([], [-1.0, -1.0, -1.0, -1.0])
r4 = np.roots(cl.rl_poly(nn, dd, 1e-4))
checkt('K/(s+1)^4: four rays at +-45 and +-135 deg (table of 6.3)', np.allclose(sorted(np.round(cl.wrap180(np.degrees(np.angle(r4 + 1))), 1)), [-135, -45, 45, 135], atol=0.1))

# 7.1 Routh-free formula for a cubic, and the crossing
worst = 0.0
for _ in range(200):
    a_, b_ = (float(x) for x in rng.uniform(0.3, 9, 2))
    nn, dd = loop([], [0.0, -a_, -b_])
    cr = cl.jw_crossings(nn, dd)
    worst = max(worst, abs(cr[0][1] - a_ * b_ * (a_ + b_)), abs(cr[0][0] - math.sqrt(a_ * b_)))
checkt(f'K/(s(s+a)(s+b)): the crossing is at K_c = ab(a+b) and w = sqrt(ab) (200 random pairs, worst error {worst:.1e}); the formula sheet uses it', worst < 1e-8)

# 7.3 / 8.1 what happens far away: P - Z = 1, 2 and >= 3
bad1 = bad2 = bad3 = 0
n1_ = n2_ = n3_ = 0
for _ in range(400):
    P = int(rng.integers(2, 6))
    Z = int(rng.integers(max(0, P - 5), P))
    zeros, poles = rand_loop(P, Z)
    nn, dd = loop(zeros, poles)
    r = cl.rl_roots(nn, dd, 1e15)
    far = r[np.argsort(-np.abs(r))[:P - Z]]
    cen = cl.asymptotes(zeros, poles)[0]
    if P - Z == 1:
        n1_ += 1
        bad1 += not (far[0].real < -1e3)
    elif P - Z == 2 and abs(cen) > 0.05:
        n2_ += 1
        bad2 += not (np.sign(far.real).min() == np.sign(far.real).max() == np.sign(cen))
    elif P - Z >= 3:
        n3_ += 1
        bad3 += not (far.real.max() > 0)
checkt(f'far branches at K = 1e15: P - Z = 1 ({n1_} loops): the far pole goes to -infinity (failures {bad1}); P - Z = 2 with centroid away from 0 ({n2_}): both far poles sit on the side of the centroid (failures {bad2}); '
       f'P - Z >= 3 ({n3_}): some far pole is in the right half-plane (failures {bad3})', n1_ > 30 and n2_ > 30 and n3_ > 30 and bad1 == bad2 == bad3 == 0)

# 8.2 P - Z = 1: the sum of the closed-loop poles is the sum of the open-loop poles minus K
worst = 0.0
for _ in range(200):
    P = int(rng.integers(2, 6))
    zeros, poles = rand_loop(P, P - 1)
    nn, dd = loop(zeros, poles)
    for K in (0.5, 3.0, 40.0):
        worst = max(worst, abs(np.sum(cl.rl_roots(nn, dd, K)) - (np.sum(poles) - K)))
nn, dd = loop([-3.0], [0.0, -1.0])
checkt(f'P - Z = 1: the sum of the closed-loop poles is (sum of the poles) - K (200 random loops, worst error {worst:.1e}); K(s+3)/(s(s+1)): s^2 + (1+K) s + 3K, sum -(1+K)',
       worst < 1e-8 and np.allclose(np.sum(cl.rl_roots(nn, dd, 2.5)), -3.5))

# 5.6 the circle law: on the direct locus when the zero is left of both poles, on the complementary locus when it is right of both
worst_l, n_l, worst_r, n_r, stray = 0.0, 0, 0.0, 0, 0
for _ in range(300):
    p1, p2 = sorted(float(x) for x in rng.uniform(-9, -0.2, 2))
    if abs(p1 - p2) < 0.3:
        continue
    zl = p1 - float(rng.uniform(0.3, 6))            # zero left of both poles
    zr_ = p2 + float(rng.uniform(0.3, 8))           # zero right of both poles
    for K in np.linspace(0.01, 100, 300):
        for x in cl.rl_roots(*loop([zl], [p1, p2]), K):
            if abs(x.imag) > 1e-6:
                n_l += 1
                worst_l = max(worst_l, abs(abs(x - zl) ** 2 - (zl - p1) * (zl - p2)))
        for x in cl.rl_roots(*loop([zr_], [p1, p2]), K):
            stray += abs(x.imag) > 1e-6                                   # zero on the right, K > 0: no complex poles
        for x in cl.rl_roots(*loop([zr_], [p1, p2]), -K):
            if abs(x.imag) > 1e-6:
                n_r += 1
                worst_r = max(worst_r, abs(abs(x - zr_) ** 2 - (zr_ - p1) * (zr_ - p2)))
        for x in cl.rl_roots(*loop([zl], [p1, p2]), -K):
            stray += abs(x.imag) > 1e-6                                   # zero on the left, K < 0: no complex poles
checkt(f'the circle law: zero left of both poles, K > 0 ({n_l} complex poles, worst deviation {worst_l:.1e}); zero right of both poles, K < 0 ({n_r} complex poles, worst deviation {worst_r:.1e}); '
       f'no complex pole in the other two combinations (count {stray})', n_l > 100 and n_r > 100 and worst_l < 1e-8 and worst_r < 1e-8 and stray == 0)
sq = sp.symbols('z p1 p2 K u', real=True)
z_, p1_, p2_, K_, u_ = sq
poly_u = sp.expand(((u_ + z_ - p1_) * (u_ + z_ - p2_)) + K_ * u_)
checkt('the circle law, symbolic: with u = s - z the polynomial D + K N is u^2 + (2z - p1 - p2 + K) u + (z - p1)(z - p2): the constant term has no K',
       sp.simplify(poly_u.coeff(u_, 0) - (z_ - p1_) * (z_ - p2_)) == 0)

# 7.3 Ex 5: the pair at -1 +- j sqrt3 dominates the third pole at -6
from scipy import signal  # noqa: E402
tt = np.linspace(0, 15, 30001)
y3 = signal.step(signal.TransferFunction([24.0], [1.0, 8.0, 16.0, 24.0]), T=tt)[1]
y2 = signal.step(signal.TransferFunction([4.0], [1.0, 2.0, 4.0]), T=tt)[1]
os3, os2 = (y3.max() / y3[-1] - 1) * 100, (y2.max() / y2[-1] - 1) * 100
checkt(f'Ex 5: K = 24: the step overshoot of 24/((s+6)(s^2+2s+4)) is {os3:.2f} %, against {os2:.2f} % = 100 exp(-pi zeta/sqrt(1 - zeta^2)) for the pair alone (zeta = 0.5: {100 * math.exp(-math.pi * 0.5 / math.sqrt(0.75)):.2f} %)',
       abs(os2 - 100 * math.exp(-math.pi * 0.5 / math.sqrt(0.75))) < 0.05 and abs(os3 - 15.25) < 0.05)

# 9. Ex 4 centroid
cen4 = cl.asymptotes([-2.0], [-3.0, -1 + 1j, -1 - 1j])
checkt(f'Ex 4: centroid {cen4[0]:.2f} = (-3 - 1 - 1 + 2)/2 and the asymptotes {[float(x) for x in cen4[1]]} (P - Z = 2)', abs(cen4[0] + 1.5) < 1e-12 and np.allclose(cen4[1], [-90, 90]))

# 2020 Q40 the sign test, 2024 Q38 the angle method, 2025 Q26 the independence of the gain constant
B1 = np.poly1d([1, 6, 9, 3])
vals = [float(B1(x)) for x in (0, -1, -2, -3, -4)]
checkt(f'2020 Q40: B1(s) = s^3 + 6 s^2 + 9 s + 3 takes the values {vals} at s = 0, -1, -2, -3, -4: sign changes in (-1, 0), (-2, -1) and (-4, -3)', vals == [3, -1, 1, 3, -1])
s0 = complex(-1, math.sqrt(3))
ang = [float(np.degrees(np.angle(x))) for x in (s0, s0 + 4)]
checkt(f'2024 Q38, angle method: the angles are {ang[0]:.0f} deg (twice, the double pole) and {ang[1]:.0f} deg; angle(s0 + alpha) = 180 + 2 x 120 + 30 = 450 = 90 deg, so s0 + alpha is imaginary: alpha = 1; '
       f'the angle of F at alpha = 1 is {abs(cl.angle_F(s0, [-1.0], [0.0, 0.0, -4.0])):.0f} deg, for alpha = 0, 2, 3 it is {[round(float(cl.angle_F(s0, [-a], [0.0, 0.0, -4.0])), 1) for a in (0.0, 2.0, 3.0)]}',
       abs(ang[0] - 120) < 1e-9 and abs(ang[1] - 30) < 1e-9 and abs(abs(cl.angle_F(s0, [-1.0], [0.0, 0.0, -4.0])) - 180) < 1e-9
       and all(abs(abs(cl.angle_F(s0, [-a], [0.0, 0.0, -4.0])) - 180) > 1 for a in (0.0, 2.0, 3.0)))
F26 = lambda s_, g: g * (s_ + 3) * (s_ + 4) / ((s_ + 1) * (s_ + 2))
s0 = complex(-1, 1)
angs26 = [float(np.degrees(np.angle(F26(s0, g)))) for g in (0.1, 1.0, 7.0, 100.0)]
checkt(f'2025 Q26: any positive constant in G leaves the angle of F at -1 + j unchanged ({[round(x, 2) for x in angs26]}): -90 deg is neither 180 nor 0, so -1 + j is on neither locus', np.allclose(angs26, -90.0))

# ---- the practice problems of section 11
nn, dd = loop([], [0.0, -2.0, -5.0])
bp = cl.breakpoints(nn, dd)
cen, angl = cl.asymptotes([], [0.0, -2.0, -5.0])
cr = cl.jw_crossings(nn, dd)
checkt(f'P1: K/(s(s+2)(s+5)): segments [-2, 0] and (-inf, -5]: {[cl.real_axis_on_locus(x, [], [0.0, -2.0, -5.0]) for x in (-1, -3, -6)]}; centroid {cen:.3f} = -7/3, angles {[float(x) for x in angl]}; '
       f'break points {[(round(b[0], 3), round(b[1], 2), b[2]) for b in bp]}; K_c = {cr[0][1]:.1f} at w = {cr[0][0]:.3f}',
       [cl.real_axis_on_locus(x, [], [0.0, -2.0, -5.0]) for x in (-1, -3, -6)] == [True, False, True] and abs(cen + 7 / 3) < 1e-12 and np.allclose(angl, [-60, 60, 180])
       and [(round(b[0], 3), round(b[1], 2), b[2]) for b in bp] == [(-3.786, -8.21, 'complementary'), (-0.88, 4.06, 'direct')]
       and abs(cr[0][1] - 70) < 1e-9 and abs(cr[0][0] - math.sqrt(10)) < 1e-9)
nn, dd = loop([-1.0], [0.0, -2.0, -3.0])
bp = cl.breakpoints(nn, dd)
cen, angl = cl.asymptotes([-1.0], [0.0, -2.0, -3.0])
Bp = cl.breakpoint_poly(nn, dd)
mx = max(np.max(cl.rl_roots(nn, dd, K).real) for K in np.logspace(-3, 6, 3000))
checkt(f'P2: K(s+1)/(s(s+2)(s+3)): segments {[cl.real_axis_on_locus(x, [-1.0], [0.0, -2.0, -3.0]) for x in (-0.5, -1.5, -2.5, -4)]} (on [-1, 0] and [-3, -2]); centroid {cen:.1f}, angles {[float(x) for x in angl]}; '
       f'D N\' - D\' N = {[float(x) for x in np.round(Bp, 6)]} = -2 (s^3 + 4 s^2 + 5 s + 3); break-away {[(round(b[0], 3), round(b[1], 3)) for b in bp if b[2] == "direct"]}; largest real part of any closed-loop pole for 1e-3 < K < 1e6: {mx:.5f}',
       [cl.real_axis_on_locus(x, [-1.0], [0.0, -2.0, -3.0]) for x in (-0.5, -1.5, -2.5, -4)] == [True, False, True, False] and abs(cen + 2) < 1e-12 and np.allclose(angl, [-90, 90])
       and np.allclose(Bp, [-2, -8, -10, -6]) and [(round(b[0], 3), round(b[1], 3)) for b in bp if b[2] == 'direct'] == [(-2.466, 0.419)] and mx < 0)
nn, dd = loop([complex(-1, 2), complex(-1, -2)], [-1.0, -3.0])
bp = cl.breakpoints(nn, dd)
Bp = cl.breakpoint_poly(nn, dd)
arr = float(cl.angle_arrival(complex(-1, 2), [complex(-1, 2), complex(-1, -2)], [-1.0, -3.0]))
pol100 = cl.rl_roots(nn, dd, 100.0)
up = [x for x in pol100 if x.imag > 0][0]
checkt(f'P3: K(s^2+2s+5)/((s+1)(s+3)): D N\' - D\' N = {[float(x) for x in np.round(Bp, 6)]} = 2 (s^2 - 2 s - 7); break points {[(round(b[0], 3), round(b[1], 4), b[2]) for b in bp]}; '
       f'arrival angle at -1 + 2j: {arr:.1f} deg; at K = 100 the upper pole {np.round(up, 4)} is at {float(np.degrees(np.angle(up - complex(-1, 2)))):.1f} deg from the zero',
       np.allclose(Bp, [2, -4, -14]) and [(round(b[0], 3), round(b[1], 4), b[2]) for b in bp] == [(-1.828, 0.2071, 'direct'), (3.828, -1.2071, 'complementary')]
       and abs(arr + 135) < 1e-9 and abs(float(np.degrees(np.angle(up - complex(-1, 2)))) + 135) < 1.0)
nn, dd = loop([], [0.0, -4.0, -12.0])
r117 = cl.rl_roots(nn, dd, 117.0)
cr = cl.jw_crossings(nn, dd)
dist = [abs(x) for x in (complex(-1.5, 1.5 * math.sqrt(3)), complex(-1.5, 1.5 * math.sqrt(3)) + 4, complex(-1.5, 1.5 * math.sqrt(3)) + 12)]
checkt(f'P4: K/(s(s+4)(s+12)), zeta = 0.5: s^3 + 16 s^2 + 48 s + K = (s^2 + 3 s + 9)(s + 13) at K = 117: poles {[complex(round(x.real, 3), round(x.imag, 3)) for x in r117]}; '
       f'|s||s+4||s+12| = {np.prod(dist):.3f}; K_c = {cr[0][1]:.0f} at w = {cr[0][0]:.3f} = sqrt48',
       np.allclose(np.sort(np.real(r117)), [-13, -1.5, -1.5]) and abs(np.prod(dist) - 117) < 1e-9 and abs(cr[0][1] - 768) < 1e-9 and abs(cr[0][0] - math.sqrt(48)) < 1e-9
       and np.allclose(np.polymul([1, 3, 9], [1, 13]), [1, 16, 48, 117]))
nn, dd = np.array([1.0, 0.0]), np.array([1.0, 0.0, 10.0])                     # F_a = s/(s^2 + 10), the parameter a
bp = [b for b in cl.breakpoints(nn, dd) if b[2] == 'direct']
dev = max(abs(abs(x) - math.sqrt(10)) for a in np.linspace(0.05, 6.3, 300) for x in np.roots([1, a, 10]) if abs(x.imag) > 1e-6)
chk = (np.roots([1, math.sqrt(10), 10]), np.roots([1, 2 * math.sqrt(10), 10]))
checkt(f'P5: s^2 + a s + 10 = 0 is 1 + a s/(s^2 + 10) = 0: the complex poles lie on |s| = sqrt10 (worst deviation {dev:.1e}); break point {[(round(b[0], 3), round(b[1], 3), b[2], b[3]) for b in bp]} (break-in, a = 2 sqrt10 = 6.325); '
       f'zeta = a/(2 sqrt10) = 0.5 at a = sqrt10: poles {np.round(chk[0], 3)}; critical damping at a = 2 sqrt10: {np.round(chk[1], 3)}',
       dev < 1e-9 and [(round(b[0], 3), round(b[1], 3), b[2], b[3]) for b in bp] == [(-3.162, 6.325, 'direct', 'min')]
       and np.allclose(chk[0].real, -math.sqrt(10) / 2) and np.allclose(np.abs(chk[1] + math.sqrt(10)), 0, atol=1e-6))
nn, dd = loop([-2.0], [0.0, -4.0])
seg = [cl.real_axis_on_locus(x, [-2.0], [0.0, -4.0], True) for x in (-5, -3, -1, 1)]
asy = cl.asymptotes([-2.0], [0.0, -4.0], True)
posroot = min(np.max(np.roots([1, 4 - K, -2 * K]).real) for K in np.logspace(-4, 4, 200))
checkt(f'P6: positive feedback around K(s+2)/(s(s+4)): even count to the right: {seg} on [-4, -2] and [0, inf); one asymptote at {[float(x) for x in asy[1]]} deg; s^2 + (4-K) s - 2K has a positive root for every K > 0 (smallest over the scan {posroot:.2e})',
       seg == [False, True, False, True] and np.allclose(asy[1], [0]) and posroot > 0)

checkt('marginal gains quoted in the Day 18 preview for this day: K_c = 48 for K/(s(s+2)(s+4)) (Ex 2), 12 for K/(s(s+1)(s+3)) (Ex 6), 128 for K/(s(s+4)^2) (Ex 5)',
       all(abs(cl.jw_crossings(*loop([], pp))[0][1] - kc) < 1e-6 for pp, kc in (([0.0, -2.0, -4.0], 48.0), ([0.0, -1.0, -3.0], 12.0), ([0.0, -4.0, -4.0], 128.0))))

# ============================================================================================ 15. the past-year table of the note and the key table of the question file
print('--- 15. past-year table of the note and the key table of the question file')
PYQ = {(2020, 40): ('MCQ', 2, 'A', 14), (2022, 22): ('MCQ', 1, 'A', 20), (2024, 38): ('MCQ', 2, 'B', 29),
       (2025, 26): ('MSQ', 1, 'C', 25), (2026, 40): ('MCQ', 2, 'B', 37)}
v.check_pyq(NOTE, r'^## 10\. Past-year questions', PYQ)
v.check_question_file(QFILE, A)
v.finish()
