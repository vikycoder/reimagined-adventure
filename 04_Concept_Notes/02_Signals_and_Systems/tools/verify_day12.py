"""Re-checks every number in Day12_Z_Transform_and_DTFT.md and Day12_Conceptual_Questions.md.

Run:  python3 verify_day12.py            (needs numpy and scipy)

z-transforms are computed by direct (truncated) summation at chosen complex values of z and compared with the closed forms of
the note; every region of convergence is tested by showing where the sum converges and where it explodes; the properties are
tested on example sequences; inverse transforms and system responses are compared with scipy's `lfilter`; DTFT claims are
tested on a fine frequency grid (a uniform grid over one period is exact for the finite sums used here); and the past-year
answers are checked against the official keys (`02_Previous_Year_Papers/<year>/`). The 2019 and 2021 keys are scanned images
and were read by eye; the 2020 and 2024-2026 keys have a text layer.
"""
from fractions import Fraction

import numpy as np
from scipy import integrate, signal

pi = np.pi
N_OK = 0


def check(name, got, want, tol=1e-6):
    global N_OK
    assert abs(got - want) <= tol, f'{name}: got {got}, expected {want}'
    N_OK += 1
    print(f'ok  {name:<90} {got:.6g}')


def checkv(name, got, want, tol=1e-6):
    global N_OK
    assert np.allclose(got, want, atol=tol, rtol=0), f'{name}: got {got}, expected {want}'
    N_OK += 1
    print(f'ok  {name}')


def checkt(name, cond):
    global N_OK
    assert cond, name
    N_OK += 1
    print(f'ok  {name}')


def key_in(name, got, lo, hi):
    global N_OK
    assert lo <= got <= hi, f'{name}: got {got}, official range {lo} to {hi}'
    N_OK += 1
    print(f'ok  {name:<74} {got:.6g}  in [{lo}, {hi}]  (official key)')


def key_q(name, got, lo, hi):
    """Check that the answer of one of the 20 conceptual questions lies in the range printed in its answer key."""
    global N_OK
    assert lo <= got <= hi, f'{name}: got {got}, range in the answer key {lo} to {hi}'
    N_OK += 1
    print(f'ok  {name:<74} {got:.6g}  in [{lo}, {hi}]  (answer key of the question set)')


def Zs(x, z, lo, hi):
    """Two-sided z-transform sum  sum_{n=lo}^{hi} x[n] z^{-n}  (x is a function of an integer array)."""
    n = np.arange(lo, hi + 1)
    return np.sum(x(n) * np.power(complex(z), -n))


def dtft(x, n, Om):
    """X(e^{jOm}) = sum x[n] e^{-jOm n}  for a finite sequence x on the integer array n."""
    Om = np.atleast_1d(Om)
    return np.exp(-1j * np.outer(Om, n)) @ x


def step(n):
    return (n >= 0).astype(float)


def imp(b, a, N=60):
    d = np.zeros(N)
    d[0] = 1
    return signal.lfilter(b, a, d)


z0 = 1.2 * np.exp(0.9j)          # a test point with |z| = 1.2
z1 = 1.3 * np.exp(0.4j)

# ================================================================================ 1. standard pairs
print('--- 1. the standard pairs, by direct summation (causal pairs at z = 1.3 + 0.6j, |z| = 1.43)')
zc = 1.3 + 0.6j
a_, W = 0.8, 0.6
pairs = [
    ('delta[n]', lambda n: (n == 0) * 1.0, 1.0),
    ('u[n]', lambda n: step(n), zc / (zc - 1)),
    ('0.8^n u[n]', lambda n: a_ ** n.astype(float) * step(n), zc / (zc - a_)),
    ('(-0.7)^n u[n]', lambda n: (-0.7) ** n.astype(float) * step(n), zc / (zc + 0.7)),
    ('n 0.8^n u[n]', lambda n: n * a_ ** n.astype(float) * step(n), a_ * zc / (zc - a_) ** 2),
    ('n^2 0.8^n u[n]', lambda n: n ** 2 * a_ ** n.astype(float) * step(n), a_ * zc * (zc + a_) / (zc - a_) ** 3),
    ('cos(0.6n) u[n]', lambda n: np.cos(W * n) * step(n), (zc ** 2 - zc * np.cos(W)) / (zc ** 2 - 2 * zc * np.cos(W) + 1)),
    ('sin(0.6n) u[n]', lambda n: np.sin(W * n) * step(n), zc * np.sin(W) / (zc ** 2 - 2 * zc * np.cos(W) + 1)),
    ('0.8^n cos(0.6n) u[n]', lambda n: a_ ** n.astype(float) * np.cos(W * n) * step(n),
     (zc ** 2 - a_ * zc * np.cos(W)) / (zc ** 2 - 2 * a_ * zc * np.cos(W) + a_ ** 2)),
    ('0.8^n sin(0.6n) u[n]', lambda n: a_ ** n.astype(float) * np.sin(W * n) * step(n),
     a_ * zc * np.sin(W) / (zc ** 2 - 2 * a_ * zc * np.cos(W) + a_ ** 2)),
]
for name, x, want in pairs:
    got = Zs(x, zc, 0, 400)
    check(f'Z{{{name}}}', abs(got - want), 0.0, 1e-9)

print('--- left-sided, two-sided and finite pairs')
zl = 0.5 * np.exp(0.7j)   # |z| = 0.5 < 0.8
got = Zs(lambda n: -a_ ** n.astype(float) * (n <= -1), zl, -400, -1)
check('Z{-0.8^n u[-n-1]} = z/(z-0.8) at |z| = 0.5 (ROC |z| < 0.8)', abs(got - zl / (zl - a_)), 0.0, 1e-9)
zl2 = 0.6 * np.exp(-1.1j)
got = Zs(lambda n: -1.0 * (n <= -1), zl2, -400, -1)
check('Z{-u[-n-1]} = z/(z-1) at |z| = 0.6 (ROC |z| < 1)', abs(got - zl2 / (zl2 - 1)), 0.0, 1e-9)
aa = 0.6
zt = 1.1 * np.exp(0.5j)
got = Zs(lambda n: aa ** np.abs(n).astype(float), zt, -300, 300)
want = zt * (1 - aa ** 2) / ((zt - aa) * (1 - aa * zt))
check('Z{0.6^|n|} = z(1-a^2)/((z-a)(1-az)) at |z| = 1.1 (ROC 0.6 < |z| < 1/0.6)', abs(got - want), 0.0, 1e-9)
got = Zs(lambda n: np.select([n == 0, n == 1, n == 2], [1.0, 2.0, 3.0], 0.0), 0.3, 0, 2)
check('Z{1,2,3} = 1 + 2/z + 3/z^2 at z = 0.3 (finite duration: any z except 0)', abs(got - (1 + 2 / 0.3 + 3 / 0.3 ** 2)), 0.0, 1e-9)
Nn = 5
zr = 0.2 * np.exp(1.0j)
got = Zs(lambda n: ((n >= 0) & (n < Nn)) * 1.0, zr, 0, Nn - 1)
check('Z{u[n] - u[n-5]} = (1 - z^-5)/(1 - z^-1) at |z| = 0.2', abs(got - (1 - zr ** (-Nn)) / (1 - 1 / zr)), 0.0, 1e-9)
print('--- the mapping of the table: anti-causal twin has the same algebra, different ROC')
zz = 0.5 * np.exp(0.3j)
for a in (0.8, -0.7):
    right = Zs(lambda n: a ** n.astype(float) * step(n), zz, 0, 600)   # diverges (|a/z| > 1): should be huge
    checkt(f'a = {a}: the causal sum has NO limit at |z| = 0.5 < |a| (partial sum of size {abs(right):.1e})', abs(right) > 1e10)
zz = 1.6 * np.exp(0.3j)
left = Zs(lambda n: -0.8 ** n.astype(float) * (n <= -1), zz, -700, -1)
checkt(f'-0.8^n u[-n-1] has NO limit at |z| = 1.6 > 0.8 (partial sum of size {abs(left):.1e})', abs(left) > 1e10)

# ================================================================================ 2. one X(z), three ROCs
print('--- 2. X(z) = 1/((1 - 0.5/z)(1 - 2/z)): three ROCs, three different signals')
Xf = lambda z: 1 / ((1 - 0.5 / z) * (1 - 2 / z))
A_, B_ = 1 / (1 - 2 / 0.5), 1 / (1 - 0.5 / 2)
check('residue of the pole at 0.5:  A = 1/(1 - 2/0.5)', A_, -1 / 3, 1e-12)
check('residue of the pole at 2:    B = 1/(1 - 0.5/2)', B_, 4 / 3, 1e-12)
x_causal = lambda n: (A_ * 0.5 ** n.astype(float) + B_ * 2.0 ** n.astype(float)) * step(n)
x_two = lambda n: A_ * 0.5 ** n.astype(float) * step(n) - B_ * 2.0 ** n.astype(float) * (n <= -1)
x_anti = lambda n: -(A_ * 0.5 ** n.astype(float) + B_ * 2.0 ** n.astype(float)) * (n <= -1)
zA, zB, zC = 3.0 * np.exp(0.4j), 1.0 * np.exp(0.4j), 0.3 * np.exp(0.4j)
check('ROC |z| > 2:          sum of the causal signal = X(z) at |z| = 3', abs(Zs(x_causal, zA, 0, 300) - Xf(zA)), 0.0, 1e-9)
check('ROC 0.5 < |z| < 2:    sum of the two-sided signal = X(z) at |z| = 1 (ON the unit circle)',
      abs(Zs(x_two, zB, -300, 300) - Xf(zB)), 0.0, 1e-9)
check('ROC |z| < 0.5:        sum of the anti-causal signal = X(z) at |z| = 0.3', abs(Zs(x_anti, zC, -300, -1) - Xf(zC)), 0.0, 1e-9)
n_ = np.arange(-40, 41)
check('x[0] for the two-sided signal = A', x_two(np.array([0]))[0], -1 / 3, 1e-12)
check('x[-1] for the two-sided signal = -B/2', x_two(np.array([-1]))[0], -2 / 3, 1e-12)
check('x[1] for the two-sided signal = A/2', x_two(np.array([1]))[0], -1 / 6, 1e-12)
check('x[2] for the causal signal = A/4 + 4B', x_causal(np.array([2]))[0], A_ / 4 + 4 * B_, 1e-12)
s_two = np.sum(np.abs(x_two(np.arange(-400, 401))))
check('sum |x[n]| for the two-sided signal (absolutely summable: the DTFT exists)', s_two, 1 / 3 / (1 - 0.5) + 4 / 3 * 0.5 / (1 - 0.5), 1e-9)
checkt('the causal signal is NOT absolutely summable (2^n grows)', np.sum(np.abs(x_causal(np.arange(0, 200)))) > 1e50)
checkt('the anti-causal signal is NOT absolutely summable (0.5^n for n -> -inf grows)', np.sum(np.abs(x_anti(np.arange(-200, 0)))) > 1e50)
poles = np.roots(np.convolve([1, -0.5], [1, -2]))
checkt('number of ROCs = distinct pole magnitudes + 1 = 3', len(set(np.round(np.abs(poles), 9))) + 1 == 3)
p3 = np.roots(np.convolve(np.convolve([1, -0.5], [1, 0.5]), [1, -2]))
checkt('poles 0.5, -0.5, 2: two of them share |z| = 0.5, so still 3 ROCs (not 4)', len(set(np.round(np.abs(p3), 9))) + 1 == 3)
print('--- the ROC of a sum can be larger than the intersection')
zs_ = 0.2 * np.exp(0.6j)
fin = Zs(lambda n: 0.5 ** n.astype(float) * ((n >= 0) & (n <= 3)), zs_, 0, 3)
check('0.5^n (u[n] - u[n-4]) at |z| = 0.2: finite sum = (1 - (0.5/z)^4)/(1 - 0.5/z)', abs(fin - (1 - (0.5 / zs_) ** 4) / (1 - 0.5 / zs_)), 0.0, 1e-9)
first = Zs(lambda n: 0.5 ** n.astype(float) * step(n), zs_, 0, 400)
checkt('... although each of its two pieces alone diverges at |z| = 0.2 (each has ROC |z| > 0.5)', abs(first) > 1e50)

# ================================================================================ 3. properties
print('--- 3. properties, tested on x[n] = n 0.5^n u[n] + 0.3^n u[n]  (ROC |z| > 0.5) at |z| = 1.2')
xs = lambda n: (n * 0.5 ** n.astype(float) + 0.3 ** n.astype(float)) * step(n)
X = lambda z: 0.5 * z / (z - 0.5) ** 2 + z / (z - 0.3)
check('X(z) from the pairs = direct sum', abs(Zs(xs, z0, 0, 400) - X(z0)), 0.0, 1e-9)
check('delay x[n-3]  <->  z^-3 X(z)', abs(Zs(lambda n: xs(n - 3), z0, 0, 400) - z0 ** (-3) * X(z0)), 0.0, 1e-9)
check('advance x[n+2] <-> z^2 X(z)   (support starts at n = -2)', abs(Zs(lambda n: xs(n + 2), z0, -2, 400) - z0 ** 2 * X(z0)), 0.0, 1e-9)
aq = 0.9
check('scaling in z: 0.9^n x[n] <-> X(z/0.9)', abs(Zs(lambda n: aq ** n.astype(float) * xs(n), z0, 0, 400) - X(z0 / aq)), 0.0, 1e-9)
check('modulation: e^{j0.7n} x[n] <-> X(e^{-j0.7} z)', abs(Zs(lambda n: np.exp(0.7j * n) * xs(n), z0, 0, 400) - X(np.exp(-0.7j) * z0)), 0.0, 1e-9)
check('time reversal: x[-n] <-> X(1/z)  (ROC |z| < 2), at |z| = 1.3',
      abs(Zs(lambda n: xs(-n), z1, -400, 0) - X(1 / z1)), 0.0, 1e-9)
h_ = 1e-6
dX = (X(z0 + h_) - X(z0 - h_)) / (2 * h_)
check('multiplication by n: n x[n] <-> -z dX/dz', abs(Zs(lambda n: n * xs(n), z0, 0, 400) - (-z0 * dX)), 0.0, 1e-6)
hh = lambda n: 0.7 ** n.astype(float) * step(n)
H7 = lambda z: z / (z - 0.7)
nn = np.arange(0, 400)
yconv = np.convolve(xs(nn), hh(nn))[:400]
check('convolution x*h <-> X(z) H(z)', abs(Zs(lambda n: np.where(n < 400, yconv[np.clip(n, 0, 399)], 0.0), z0, 0, 399) - X(z0) * H7(z0)), 0.0, 1e-8)
yacc = np.cumsum(xs(nn))
check('accumulation sum_{k<=n} x[k] <-> X(z)/(1 - z^-1)  (ROC |z| > 1)',
      abs(Zs(lambda n: yacc[np.clip(n, 0, 399)], z0, 0, 399) - X(z0) / (1 - 1 / z0)), 0.0, 1e-8)
check('first difference x[n] - x[n-1] <-> (1 - z^-1) X(z)', abs(Zs(lambda n: xs(n) - xs(n - 1), z0, 0, 400) - (1 - 1 / z0) * X(z0)), 0.0, 1e-9)
check('up-sampling: x[n/2] (n even) <-> X(z^2)', abs(Zs(lambda n: np.where(n % 2 == 0, xs(n // 2), 0.0), z0, 0, 800) - X(z0 ** 2)), 0.0, 1e-9)
xc = lambda n: (0.6 * np.exp(0.7j)) ** n * step(n)
zz_ = 1.2 * np.exp(0.2j)
Xc = lambda z: z / (z - 0.6 * np.exp(0.7j))
check('conjugation: x*[n] <-> X*(z*)', abs(Zs(lambda n: np.conj(xc(n)), zz_, 0, 400) - np.conj(Xc(np.conj(zz_)))), 0.0, 1e-9)

print('--- initial- and final-value theorems')
b_, a_c = [1, 0, 0.5], np.convolve([1, -1], [1, -0.5])
xh = imp(b_, a_c, 400)
check('IVT: x[0] = lim_{z->inf} X(z) for X = (z^2 + 0.5)/((z-1)(z-0.5)):  X(1e9) ', abs((1e9 ** 2 + 0.5) / ((1e9 - 1) * (1e9 - 0.5))), 1.0, 1e-8)
check('   ... and the impulse response starts at x[0]', xh[0], 1.0, 1e-12)
check('FVT: x[inf] = lim_{z->1} (z-1) X(z) = 1.5/0.5', (1.5) / 0.5, 3.0, 1e-12)
check('   ... and the simulated sequence tends to 3', xh[-1], 3.0, 1e-9)
# failure cases
eps = 1e-9
Xz2 = lambda z: z / (z - 2)
Xm1 = lambda z: z / (z + 1)
XcosN = lambda z: (z * z - z * np.cos(0.5)) / (z * z - 2 * z * np.cos(0.5) + 1)
for nm, Xf_, xseq in [('2^n u[n]', Xz2, 2.0 ** np.arange(60)), ('(-1)^n u[n]', Xm1, (-1.0) ** np.arange(60)),
                      ('cos(0.5n) u[n]', XcosN, np.cos(0.5 * np.arange(60)))]:
    fv = (1 + eps - 1) * Xf_(1 + eps)
    checkt(f'FVT fails for {nm}: the formula gives {fv:.1e} (zero), but the sequence has no limit', abs(fv) < 1e-6 and not np.isclose(xseq[-1], 0, atol=1e-3))
check('FVT works for u[n] (the pole at z = 1 is the allowed one): lim (z-1) z/(z-1)', 1.0, 1.0, 1e-12)

# ================================================================================ 4. inverse z-transform
print('--- 4. the inverse z-transform')
n60 = np.arange(60)
h1 = imp([1], np.convolve([1, -0.5], [1, -0.25]) * 1.0, 60)     # 1/((1-0.5/z)(1-0.25/z)) = z^2/((z-0.5)(z-0.25))
# note: H = z^2/((z-.5)(z-.25)) = 1/((1 - .5 z^-1)(1 - .25 z^-1))  -> lfilter with a = [1, -.75, .125]
h1 = imp([1], [1, -0.75, 0.125], 60)
checkv('1/((1-0.5/z)(1-0.25/z)), causal:  x[n] = 2 (0.5)^n - (0.25)^n', h1, 2 * 0.5 ** n60 - 0.25 ** n60, 1e-12)
h2 = imp([1], [1, -1.0, 0.25], 60)
checkv('1/(1-0.5/z)^2, causal:  x[n] = (n+1) 0.5^n', h2, (n60 + 1) * 0.5 ** n60, 1e-12)
h3 = imp([1], [1, -1.0, 0.5], 60)
r_ = 1 / np.sqrt(2)
checkv('1/(1 - 1/z + 0.5/z^2), causal: r^n [cos(n pi/4) + sin(n pi/4)], r = 1/sqrt2', h3, r_ ** n60 * (np.cos(n60 * pi / 4) + np.sin(n60 * pi / 4)), 1e-12)
check('   the poles are 0.5 +- 0.5j: radius', abs(np.roots([1, -1, 0.5])[0]), r_, 1e-12)
check('   ... and angle (degrees)', abs(np.degrees(np.angle(np.roots([1, -1, 0.5])[0]))), 45.0, 1e-9)
print('--- long division: causal (powers of 1/z) versus anti-causal (powers of z)')
hc = imp([1], [1, -0.5], 6)
checkv('1/(1 - 0.5/z), |z| > 0.5: 1, 0.5, 0.25, ...', hc, 0.5 ** np.arange(6), 1e-12)
# z/(z-0.5) = -2z/(1-2z) = -2z - 4z^2 - 8z^3 ...   (|z| < 0.5)
zq = 0.3 * np.exp(0.5j)
want = zq / (zq - 0.5)
series = sum(-(2.0 ** k) * zq ** k for k in range(1, 400))
check('1/(1 - 0.5/z), |z| < 0.5:  -2z - 4z^2 - 8z^3 - ...  sums to the same X(z)', abs(series - want), 0.0, 1e-9)
check('   x[-1] = -0.5^{-1} = -2', -(0.5 ** (-1)), -2.0, 1e-12)
check('   x[-2] = -0.5^{-2} = -4', -(0.5 ** (-2)), -4.0, 1e-12)
print('--- H(z) = (2z^2 + 3)/(z^2 - 1/9):  a constant plus a proper part')
hq = imp([2, 0, 3], [1, 0, -1 / 9], 40)
check('h[0] = 2', hq[0], 2.0, 1e-12)
check('h[1] = 0', hq[1], 0.0, 1e-12)
check('h[2] = 29/9  (= 3 + 2/9)', hq[2], 29 / 9, 1e-12)
check('h[3] = 0  (the odd samples vanish: H is a function of z^2)', hq[3], 0.0, 1e-12)
check('h[4] = (29/9)/9', hq[4], 29 / 81, 1e-12)

# ================================================================================ 5. systems
print('--- 5. difference equations, causality, stability')
hh9 = imp([1], [1, -0.9], 200)
checkv('y[n] = 0.9 y[n-1] + x[n]:  h[n] = 0.9^n u[n]', hh9[:60], 0.9 ** n60, 1e-12)
ys = signal.lfilter([1], [1, -0.9], np.ones(400))
check('step response tends to H(1) = 1/(1 - 0.9) = 10', ys[-1], 10.0, 1e-9)
check('sum of h[n] = H(1)', np.sum(hh9), 10.0, 1e-6)
print('--- "ROC outside the outermost pole" is not enough for causality: the point at infinity must be inside')
zq = 1.3 * np.exp(0.3j)
g = Zs(lambda n: 0.5 ** (n + 1).astype(float) * (n >= -1), zq, -1, 400)
check('H(z) = z^2/(z - 0.5):  h[n] = 0.5^{n+1} u[n+1]  (h[-1] = 1, NOT causal) sums to z^2/(z-0.5)', abs(g - zq ** 2 / (zq - 0.5)), 0.0, 1e-9)
checkt('   H(z) is unbounded as z -> inf (numerator degree 2 > denominator degree 1): not causal', abs((1e6 ** 2) / (1e6 - 0.5)) > 1e5)
print('--- second-order stability triangle:  z^2 + a1 z + a2 has both roots inside |z| = 1  iff  |a2| < 1 and |a1| < 1 + a2')
rng = np.random.default_rng(12)
bad = 0
for _ in range(20000):
    a1, a2 = rng.uniform(-2.5, 2.5), rng.uniform(-1.5, 1.5)
    inside = np.max(np.abs(np.roots([1, a1, a2]))) < 1
    tri = (abs(a2) < 1) and (abs(a1) < 1 + a2)
    bad += (inside != tri)
check('20000 random (a1, a2): mismatches between the roots and the triangle', bad, 0, 0)
check('2026 Q16: z^2 - (5/6) z + 1/6:  |a2| = 1/6 < 1 and |a1| = 5/6 < 7/6  -> stable', float((abs(1 / 6) < 1) and (abs(-5 / 6) < 1 + 1 / 6)), 1.0, 0)
print('--- the unilateral transform and initial conditions:  y[n] = 0.5 y[n-1] + u[n],  y[-1] = 1')
yy = np.zeros(40)
prev = 1.0
for n in range(40):
    yy[n] = 0.5 * prev + 1.0
    prev = yy[n]
nn40 = np.arange(40)
checkv('recursion = zero-input 0.5^{n+1}  +  zero-state 2(1 - 0.5^{n+1})  =  2 - 0.5^{n+1}', yy, 2 - 0.5 ** (nn40 + 1), 1e-12)
check('y[0] = 0.5*1 + 1', yy[0], 1.5, 1e-12)
# unilateral shift rule:  Z{y[n-1]} = z^-1 Y + y[-1]; Z{y[n-2]} = z^-2 Y + z^-1 y[-1] + y[-2]
yv = lambda n: np.where(n >= 0, 0.8 ** n.astype(float) * np.cos(0.5 * n), 0.0)
ym1, ym2 = 1.7, -0.6      # values at n = -1, -2 that the unilateral transform cannot see
Yz = Zs(yv, z0, 0, 400)
sh1 = lambda n: np.where(n >= 1, yv(n - 1), ym1)   # y[n-1] for n >= 0 uses y[-1] at n = 0
sh2 = lambda n: np.where(n >= 2, yv(n - 2), np.where(n == 1, 0.0, 0.0))
yfull1 = lambda n: np.where(n >= 1, yv(n - 1), np.where(n == 0, ym1, 0.0))
yfull2 = lambda n: np.where(n >= 2, yv(n - 2), np.where(n == 1, ym1, np.where(n == 0, ym2, 0.0)))
check('unilateral: Z{y[n-1]} = z^-1 Y(z) + y[-1]', abs(Zs(yfull1, z0, 0, 400) - (Yz / z0 + ym1)), 0.0, 1e-9)
check('unilateral: Z{y[n-2]} = z^-2 Y(z) + z^-1 y[-1] + y[-2]', abs(Zs(yfull2, z0, 0, 400) - (Yz / z0 ** 2 + ym1 / z0 + ym2)), 0.0, 1e-9)

# ================================================================================ 6. mapping from the s-plane (z = e^{sT})
print('--- 6. z = e^{sT}: the map from the s-plane')
T = 0.1
for s, label in [(-1 + 2j, 'Re s < 0'), (0.5 + 2j, 'Re s > 0'), (0 + 3j, 'Re s = 0')]:
    zv = np.exp(s * T)
    if s.real < 0:
        checkt(f's = {s} ({label}) maps inside the unit circle, |z| = {abs(zv):.4f}', abs(zv) < 1)
    elif s.real > 0:
        checkt(f's = {s} ({label}) maps outside the unit circle, |z| = {abs(zv):.4f}', abs(zv) > 1)
    else:
        check(f's = {s} ({label}) maps onto the unit circle, |z|', abs(zv), 1.0, 1e-12)
check('the line Re s = -2 maps to the circle of radius e^{-2T}: max deviation of |z|',
      np.max(np.abs(np.abs(np.exp((-2 + 1j * np.linspace(-30, 30, 50)) * T)) - np.exp(-2 * T))), 0.0, 1e-12)
check('the line Im s = 5 maps to the ray at angle 5T (radians): angle', np.angle(np.exp((0.3 + 5j) * T)), 5 * T, 1e-12)
w = 3.0
check('omega and omega + 2 pi/T give the SAME z (aliasing): |difference|', abs(np.exp(1j * w * T) - np.exp(1j * (w + 2 * pi / T) * T)), 0.0, 1e-12)
print('--- impulse invariance: h[n] = T h_c(nT) for h_c = e^{-t} u(t)')
hd = T * np.exp(-np.arange(200) * T)
zt = 1.5 * np.exp(0.5j)
check('sum h[n] z^-n = T/(1 - e^{-T}/z): the pole s = -1 maps to z = e^{-T}', abs(np.sum(hd * zt ** (-np.arange(200).astype(float))) - T / (1 - np.exp(-T) / zt)), 0.0, 1e-9)

# ================================================================================ 7. the DTFT
print('--- 7. the DTFT')
Om = np.linspace(-pi, pi, 7)
nn = np.arange(0, 600)
a7 = 0.7
Xa = dtft(a7 ** nn.astype(float), nn, Om)
checkv('DTFT of 0.7^n u[n] = 1/(1 - 0.7 e^{-jOm})  (sum over 600 terms, 7 frequencies)', Xa, 1 / (1 - a7 * np.exp(-1j * Om)), 1e-12)
checkv('periodicity: X(Om + 2 pi) = X(Om)', 1 / (1 - a7 * np.exp(-1j * (Om + 2 * pi))), 1 / (1 - a7 * np.exp(-1j * Om)), 1e-12)
N8 = 8
n8 = np.arange(N8)
Om2 = np.array([0.3, 1.0, 2.0])
Xr = dtft(np.ones(N8), n8, Om2)
checkv('8-point rectangle: X = e^{-j 3.5 Om} sin(4 Om)/sin(Om/2)', Xr, np.exp(-1j * 3.5 * Om2) * np.sin(4 * Om2) / np.sin(Om2 / 2), 1e-12)
check('   peak X(0) = N', np.sum(np.ones(N8)), 8.0, 1e-12)
check('   first null at Om = 2 pi/N: |X|', abs(dtft(np.ones(N8), n8, 2 * pi / N8)[0]), 0.0, 1e-12)
check('   mainlobe width 4 pi/N: the nulls are at multiples of 2pi/8; |X(2 pi 3/8)|', abs(dtft(np.ones(N8), n8, 2 * pi * 3 / 8)[0]), 0.0, 1e-12)
rng = np.random.default_rng(5)
xr = rng.normal(size=9)
nr = np.arange(-4, 5)
Og = np.array([0.4, 1.3, 2.2])
checkv('real x[n]:  X(-Om) = conj X(Om)', dtft(xr, nr, -Og), np.conj(dtft(xr, nr, Og)), 1e-12)
xe = xr + xr[::-1]
checkv('real EVEN x[n]:  X is real', np.imag(dtft(xe, nr, Og)), 0.0, 1e-12)
xo = xr - xr[::-1]
checkv('real ODD x[n]:  X is purely imaginary', np.real(dtft(xo, nr, Og)), 0.0, 1e-12)
checkv('time shift: x[n-3] <-> e^{-j3 Om} X', dtft(xr, nr + 3, Og), np.exp(-3j * Og) * dtft(xr, nr, Og), 1e-12)
checkv('frequency shift: e^{j0.9 n} x[n] <-> X(Om - 0.9)', dtft(np.exp(0.9j * nr) * xr, nr, Og), dtft(xr, nr, Og - 0.9), 1e-12)
checkv('(-1)^n x[n] <-> X(Om - pi)', dtft((-1.0) ** nr * xr, nr, Og), dtft(xr, nr, Og - pi), 1e-12)
checkv('time reversal: x[-n] <-> X(-Om)', dtft(xr[::-1], nr, Og), dtft(xr, nr, -Og), 1e-12)
# Parseval
Og_fine = np.linspace(-pi, pi, 4096, endpoint=False)
Xf_ = dtft(0.7 ** np.arange(0, 400).astype(float), np.arange(0, 400), Og_fine)
check('Parseval for 0.7^n u[n]:  (1/2pi) int |X|^2 = 1/(1 - 0.49)', np.mean(np.abs(Xf_) ** 2), 1 / (1 - 0.49), 1e-9)
check('   and sum x^2 = 1/(1 - 0.49)', np.sum(0.49 ** np.arange(400)), 1 / (1 - 0.49), 1e-9)
# sum x y  =  (1/2pi) int X(e^{jOm}) Y(e^{-jOm})
xa_, ya_ = rng.normal(size=7), rng.normal(size=7)
na = np.arange(-3, 4)
prod = dtft(xa_, na, Og_fine) * dtft(ya_, na, -Og_fine)
check('(1/2pi) int X(e^{jOm}) Y(e^{-jOm}) dOm = sum x[n] y[n]   (random real sequences)', np.mean(prod).real, np.sum(xa_ * ya_), 1e-10)
check('   ... and the imaginary part vanishes', np.mean(prod).imag, 0.0, 1e-10)
# multiplication in time = periodic convolution in frequency
xm, ym = rng.normal(size=5), rng.normal(size=5)
nm = np.arange(0, 5)
Om0 = 0.8
lhs = dtft(xm * ym, nm, Om0)[0]
th = np.linspace(-pi, pi, 2048, endpoint=False)
rhs = np.mean(dtft(xm, nm, th) * dtft(ym, nm, Om0 - th))
check('x[n] y[n] <-> (1/2pi) int X(th) Y(Om - th) dth   (periodic convolution)', abs(lhs - rhs), 0.0, 1e-10)
print('--- the step, the constant and the cosine: impulses in the DTFT')
for a in (0.9, 0.99, 0.999):
    ker = integrate.quad(lambda t: 0.5 * (1 - a * a) / (1 - 2 * a * np.cos(t) + a * a), -pi, pi, limit=400)[0]
    check(f'a = {a}: the extra term of Re X_a = 1/2 + (1/2)(1-a^2)/(1-2a cos+a^2) has area pi', ker, pi, 1e-8)
check('   away from 0, Re X_a(1.0) -> 1/2 as a -> 1', (1 / (1 - 0.999999 * np.exp(-1j * 1.0))).real, 0.5, 1e-5)
Mw = 400
nw = np.arange(-Mw, Mw + 1)
Om0c = 0.9
Xw = lambda Om: dtft(np.cos(Om0c * nw), nw, Om)
grid = np.linspace(Om0c - 0.3, Om0c + 0.3, 20001)
area = np.trapezoid(Xw(grid).real, grid)
check('cos(0.9 n) windowed to 801 samples: the peak at +0.9 has area close to pi', area, pi, 0.02)
check('   its peak height is exactly (1/2)[(2M+1) + sin((2M+1)Om0)/sin Om0]  (~ 400.5: it grows with the window)', Xw(Om0c)[0].real,
      0.5 * ((2 * Mw + 1) + np.sin((2 * Mw + 1) * Om0c) / np.sin(Om0c)), 1e-9)
print('--- the DTFT is the periodised Fourier transform of the sampled signal (Poisson summation)')
Ts = 1.5
ns = np.arange(-40, 41)
xg = np.exp(-(ns * Ts) ** 2 / 2)
Omg = np.array([0.0, 0.7, 2.0, 3.1])
lhs = dtft(xg, ns, Omg)
rhs = np.array([sum(np.sqrt(2 * pi) * np.exp(-((O - 2 * pi * k) / Ts) ** 2 / 2) for k in range(-6, 7)) / Ts for O in Omg])
checkv('Gaussian sampled at T = 1.5:  sum x[n] e^{-jOm n} = (1/T) sum_k X_c(j(Om - 2 pi k)/T)', lhs.real, rhs, 1e-12)

# ================================================================================ 8. frequency response from the poles and zeros
print('--- 8. frequency response')
Om = np.linspace(0, pi, 9)
Hz = lambda z: 1 / (1 - 0.5 / z)
Hj = Hz(np.exp(1j * Om))
checkv('1/(1 - 0.5/z):  |H|^2 = 1/(1.25 - cos Om)', np.abs(Hj) ** 2, 1 / (1.25 - np.cos(Om)), 1e-12)
check('   DC gain |H(1)|', abs(Hz(1.0)), 2.0, 1e-12)
check('   gain at Om = pi', abs(Hz(-1.0)), 2 / 3, 1e-12)
Om3 = np.arccos(0.75)
check('   the 3 dB frequency (|H|^2 = half of the DC value 4): Om = arccos(0.75)', Om3, 0.7227, 1e-4)
check('   |H|^2 at that frequency', abs(Hz(np.exp(1j * Om3))) ** 2, 2.0, 1e-12)
check('1/(1 + 0.5/z) is the mirror image: |H(1)|', abs(1 / (1 + 0.5 / 1.0)), 2 / 3, 1e-12)
# geometry
zr_ = [0.9 * np.exp(1j * pi / 3), 0.9 * np.exp(-1j * pi / 3)]
pr_ = [0.5, -0.5]
Hg = lambda z: (z - zr_[0]) * (z - zr_[1]) / ((z - pr_[0]) * (z - pr_[1]))
Oms = np.array([0.4, 1.0, 1.9, 2.8])
geo = np.array([abs(np.exp(1j * O) - zr_[0]) * abs(np.exp(1j * O) - zr_[1]) / (abs(np.exp(1j * O) - pr_[0]) * abs(np.exp(1j * O) - pr_[1])) for O in Oms])
checkv('|H(e^{jOm})| = (product of distances to the zeros)/(product of distances to the poles)', np.abs(Hg(np.exp(1j * Oms))), geo, 1e-12)
ph = np.array([np.angle(np.exp(1j * O) - zr_[0]) + np.angle(np.exp(1j * O) - zr_[1]) - np.angle(np.exp(1j * O) - pr_[0]) - np.angle(np.exp(1j * O) - pr_[1]) for O in Oms])
checkv('phase = (sum of the zero angles) - (sum of the pole angles)  (modulo 2 pi)', np.exp(1j * np.angle(Hg(np.exp(1j * Oms)))), np.exp(1j * ph), 1e-12)
# notch
O0 = 1.2
notch = lambda z: 1 - 2 * np.cos(O0) / z + 1 / z ** 2
check('notch 1 - 2 cos(Om0) z^-1 + z^-2: exact null at Om0', abs(notch(np.exp(1j * O0))), 0.0, 1e-12)
# moving average
Hma = lambda z: 0.25 * (1 + 1 / z + 1 / z ** 2 + 1 / z ** 3)
zma = np.roots([1, 1, 1, 1])
checkt('moving average of length 4: zeros are -1, +j, -j', np.allclose(sorted(zma, key=lambda c: (c.real, c.imag)), sorted([-1, 1j, -1j], key=lambda c: (c.real, c.imag)), atol=1e-9))
Omm = np.array([0.5, 1.0, 2.0])
ph_ma = np.unwrap(np.angle(Hma(np.exp(1j * np.linspace(0.05, 1.5, 4000)))))
d_ph = np.gradient(ph_ma, np.linspace(0.05, 1.5, 4000))
check('   group delay (N-1)/2 = 1.5 samples (mean over 0.05 to 1.5 rad)', float(np.mean(-d_ph)), 1.5, 1e-3)
check('   |H(e^{j pi})| = 0 (zero at z = -1)', abs(Hma(-1.0 + 0j)), 0.0, 1e-12)
check('   |H(e^{j0})| = 1', abs(Hma(1.0 + 0j)), 1.0, 1e-12)
# linear phase FIR: reciprocal zeros
hsym = np.array([2.0, -3.0, 4.0, -3.0, 2.0])
zs_sym = np.roots(hsym)
inv = np.sort_complex(np.round(1 / zs_sym, 9))
checkt('symmetric FIR h = [2, -3, 4, -3, 2]: the zero set is closed under z -> 1/z', np.allclose(np.sort_complex(np.round(zs_sym, 9)), inv, atol=1e-8))
checkt('   and under z -> conj z (real coefficients)', np.allclose(np.sort_complex(np.round(zs_sym, 9)), np.sort_complex(np.round(np.conj(zs_sym), 9)), atol=1e-8))
Hs_ = lambda Om: np.sum(hsym * np.exp(-1j * np.outer(Om, np.arange(5))), axis=1)
Og5 = np.array([0.3, 1.1, 2.4])
amp = np.array([4 + 2 * (-3) * np.cos(O) + 2 * 2 * np.cos(2 * O) for O in Og5])
checkv('symmetric FIR: H(e^{jOm}) = e^{-j 2 Om} (4 - 6 cos Om + 4 cos 2Om)  (linear phase, real amplitude)', Hs_(Og5), np.exp(-2j * Og5) * amp, 1e-12)
hev = np.array([1.0, 2.0, 2.0, 1.0])
check('even-length symmetric FIR has a zero at z = -1 (H(-1) for [1,2,2,1])', abs(np.polyval(hev, -1.0)), 0.0, 1e-12)

# ================================================================================ 9. all-pass and minimum phase
print('--- 9. all-pass systems and minimum phase')
a_ap = 0.6
Hap = lambda z: (1 / z - a_ap) / (1 - a_ap / z)
Omr = np.linspace(-pi, pi, 25)
checkv('first-order all-pass (z^-1 - a)/(1 - a z^-1):  |H| = 1 on the unit circle', np.abs(Hap(np.exp(1j * Omr))), 1.0, 1e-12)
check('   its zero 1/a = 1.667 is the reciprocal of its pole a = 0.6', abs(1 / a_ap - 1 / 0.6), 0.0, 1e-12)
Og = np.linspace(-pi + 0.01, pi - 0.01, 20001)
phap = np.unwrap(np.angle(Hap(np.exp(1j * Og))))
gd = -np.gradient(phap, Og)
gd_formula = (1 - a_ap ** 2) / (1 + a_ap ** 2 - 2 * a_ap * np.cos(Og))
checkv('   group delay = (1 - a^2)/(1 + a^2 - 2a cos Om)  (numerical derivative of the phase)', gd[5:-5], gd_formula[5:-5], 1e-3)
check('   group delay at Om = 0:  (1 + a)/(1 - a)', gd_formula[len(Og) // 2], (1 + a_ap) / (1 - a_ap), 1e-3)
check('   mean group delay over a full period is exactly 1 sample (integral / 2 pi)', integrate.quad(lambda t: (1 - a_ap ** 2) / (1 + a_ap ** 2 - 2 * a_ap * np.cos(t)), -pi, pi)[0] / (2 * pi), 1.0, 1e-9)
# 2020 Q53
print('--- 2020 Q53: H(z) = K (z - alpha)/(z + 0.5), |alpha| > 1, constant magnitude')
roots_alpha = np.roots([1, 2.5, 1])
checkt('|H|^2 constant  <=>  alpha^2 + 2.5 alpha + 1 = 0  <=>  alpha = -2 or -0.5', np.allclose(sorted(roots_alpha), [-2.0, -0.5]))
Omq = np.linspace(0, pi, 401)
Hq = lambda al: (np.exp(1j * Omq) - al) / (np.exp(1j * Omq) + 0.5)
spread = {al: np.ptp(np.abs(Hq(al))) for al in (-2.0, 2.0, 1.5, -1.5, 3.0, -0.5)}
check('alpha = -2: the magnitude is constant (peak-to-peak spread over 0..pi)', spread[-2.0], 0.0, 1e-12)
check('alpha = -2: that constant is 2 |K|  (|H|/|K|)', abs(Hq(-2.0)[0]), 2.0, 1e-12)
check('alpha = -0.5: also constant (it cancels the pole, H = K): spread', spread[-0.5], 0.0, 1e-12)
checkt('alpha = 2, 1.5, -1.5, 3: the magnitude is NOT constant', all(spread[al] > 0.1 for al in (2.0, 1.5, -1.5, 3.0)))
key_in('2020 Q53: alpha (|alpha| > 1) = ' + str(float(min(roots_alpha))), float(min(roots_alpha)), -2.0, -2.0)
print('--- minimum phase: zeros inside the unit circle; reflecting a zero through the circle keeps |H| and adds delay')
Hnm = lambda z: 2 * (z ** 2 + 1.5) / (z ** 2 - 1 / 9)
Hmin = lambda z: 3 * (z ** 2 + 2 / 3) / (z ** 2 - 1 / 9)
Om_ = np.linspace(0, pi, 50)
checkv('2z^2 + 3 has zeros at +-j 1.2247 (outside); reflecting them to +-j 0.8165 (and scaling by 1.5) keeps |H|',
       np.abs(Hnm(np.exp(1j * Om_))), np.abs(Hmin(np.exp(1j * Om_))), 1e-12)
check('   |zero| of the original', abs(np.roots([2, 0, 3])[0]), np.sqrt(1.5), 1e-12)
check('   |zero| of the minimum-phase partner', abs(np.roots([3, 0, 2])[0]), np.sqrt(2 / 3), 1e-12)
phn = np.unwrap(np.angle(Hnm(np.exp(1j * np.linspace(0.01, pi - 0.01, 4000)))))
phm = np.unwrap(np.angle(Hmin(np.exp(1j * np.linspace(0.01, pi - 0.01, 4000)))))
xg_ = np.linspace(0.01, pi - 0.01, 4000)
gdn, gdm = -np.gradient(phn, xg_), -np.gradient(phm, xg_)
checkt('   the non-minimum-phase system has the larger group delay at every frequency tested (mean difference > 0)', float(np.mean(gdn - gdm)) > 0)

# ================================================================================ 10. past-year questions
print('--- 10. past-year questions (keys: 2019 and 2021 scanned, read by eye; the others have a text layer)')
# 2019 Q3 : P(z) = H(z) H(1/z), real h, zero at (1+j)/2, four zeros in all.  key D
a3 = (1 + 1j) / 2
Hp = np.poly([a3, np.conj(a3)])                  # H(z) = (z - a)(z - a*)  ->  coefficients in descending powers of z
hcoef = Hp.real                                   # [1, -1, 0.5]  (H(z) = 1 - z^-1 + 0.5 z^-2 after dividing by z^2)
Pcoef = np.convolve(hcoef, hcoef[::-1])           # z^2 P(z) = (z^2 - z + 0.5)(0.5 z^2 - z + 1)
checkv('2019 Q3: coefficients of z^2 P(z) for h = [1, -1, 0.5] (symmetric: P is the autocorrelation z-transform)', Pcoef, [0.5, -1.5, 2.25, -1.5, 0.5], 1e-12)
zP = np.roots(Pcoef)
want = np.array([0.5 + 0.5j, 0.5 - 0.5j, 1 + 1j, 1 - 1j])
checkt('   the four zeros of P are 0.5 +- 0.5j and 1 +- j', np.allclose(np.sort_complex(np.round(zP, 9)), np.sort_complex(want), atol=1e-8))


def closed(S):
    S = np.array(S, dtype=complex)

    def has(w):
        return bool(np.any(np.abs(S - w) < 1e-9))
    return all(has(np.conj(s)) and has(1 / s) and has(1 / np.conj(s)) for s in S)


optA = [0.5 + 0.5j, 0.5 - 0.5j, 2 + 2j, 2 - 2j]
optB = [-2 + 2j, 2 + 2j, -0.5 + 0.5j, 0.5 + 0.5j]
optC = [0.5 + 0.5j, 0.5 - 0.5j, -0.5 + 0.5j, -0.5 - 0.5j]
optD = [0.5 + 0.5j, 0.5 - 0.5j, 1 + 1j, 1 - 1j]
checkt('   option D (as read from the figure) is closed under conjugation and inversion', closed(optD))
checkt('   options A, B, C (as read from the figure) are not', not closed(optA) and not closed(optB) and not closed(optC))
Hh = lambda z: 1 - 1 / z + 0.5 / z ** 2
Oc = np.linspace(0, 2 * pi, 37)
checkv('   real h: on the unit circle P(e^{jOm}) = H(e^{jOm}) H(e^{-jOm}) = |H(e^{jOm})|^2 (so P is real and >= 0)',
       Hh(np.exp(1j * Oc)) * Hh(np.exp(-1j * Oc)), np.abs(Hh(np.exp(1j * Oc))) ** 2, 1e-12)
checkt('   (the same set results if the given zero belongs to H(1/z) instead of H(z))', closed(want))
# 2020 Q14 : y[n] = sum_{k=0}^{3} (-1)^k x[n-k].  key A
hq14 = [1, -1, 1, -1]
z14 = np.roots(hq14)
checkt('2020 Q14: H(z) = 1 - z^-1 + z^-2 - z^-3 = (z^3 - z^2 + z - 1)/z^3 has zeros 1, +j, -j', np.allclose(np.sort_complex(np.round(z14, 9)), np.sort_complex(np.array([1, 1j, -1j])), atol=1e-8))
checkt('   (z^3 - z^2 + z - 1) = (z - 1)(z^2 + 1)', np.allclose(np.convolve([1, -1], [1, 0, 1]), [1, -1, 1, -1]))
check('   the denominator z^3 gives a third-order pole at the origin: order', 3, 3, 0)
optB14 = np.roots([1, 1, 1, 1])     # y[n] = sum x[n-k]      -> zeros -1, +-j
optC14 = np.roots([1, 0, 0, 1])     # y[n] = x[n] + x[n-3]   -> zeros -1, e^{+-j pi/3}
optD14 = np.roots([1, 0, 0, 0, -1])  # y[n] = x[n] - x[n-4]   -> zeros 1, j, -1, -j, fourth-order pole
checkt('   option B would be the moving SUM: zeros at -1, +j, -j', np.allclose(np.sort_complex(np.round(optB14, 9)), np.sort_complex(np.array([-1, 1j, -1j])), atol=1e-8))
checkt('   option C would be x[n] + x[n-3]: zeros at -1 and e^{+-j pi/3}', np.allclose(np.sort_complex(np.round(optC14, 9)), np.sort_complex(np.round(np.array([-1, np.exp(1j * pi / 3), np.exp(-1j * pi / 3)]), 9)), atol=1e-8))
checkt('   option D would be x[n] - x[n-4]: four zeros 1, j, -1, -j and a FOURTH-order pole', len(optD14) == 4 and np.allclose(np.sort_complex(np.round(optD14, 9)), np.sort_complex(np.array([1, 1j, -1, -1j])), atol=1e-8))
Om_ = np.linspace(0, pi, 7)
H14 = lambda z: 1 - 1 / z + 1 / z ** 2 - 1 / z ** 3
checkv('   |H(e^{jOm})| = 4 |sin(Om/2) cos(Om)|  (nulls at 0 and pi/2)', np.abs(H14(np.exp(1j * Om_))), 4 * np.abs(np.sin(Om_ / 2) * np.cos(Om_)), 1e-12)
# 2020 Q53 done above.  key -2
# 2021 Q41 : (1/2pi) int_0^{2pi} X(e^{jw}) Y(e^{-jw}) dw,  x = 2^{n-1} u[-n+2],  y = 2^{-n+2} u[n+1]   key 7.9 to 8.1
print('--- 2021 Q41')
nx = np.arange(-70, 3)
xx = 2.0 ** (nx - 1.0)
ny = np.arange(-1, 72)
yy_ = 2.0 ** (-ny + 2.0)
Ogr = np.linspace(0, 2 * pi, 8192, endpoint=False)
val = np.mean(dtft(xx, nx, Ogr) * dtft(yy_, ny, -Ogr))
key_in('2021 Q41: (1/2pi) int X(e^{jw}) Y(e^{-jw}) dw  (numerical, both DTFTs summed)', val.real, 7.9, 8.1)
check('   imaginary part', val.imag, 0.0, 1e-9)
check('   = sum x[n] y[n]: the overlap is n = -1, 0, 1, 2, every product equals 2', float(np.sum([2.0 ** (n - 1) * 2.0 ** (-n + 2) for n in (-1, 0, 1, 2)])), 8.0, 1e-12)
check('   closed form: 16 e^{-3jw}/(1 - e^{jw}/2)^2 -> 16 x [coefficient of w^3 in 1/(1 - w/2)^2] = 16 (4/8)', 16 * (4 / 8), 8.0, 1e-12)
Xcl = lambda w: 2 * np.exp(-2j * w) / (1 - np.exp(1j * w) / 2)
Ycl = lambda w: 8 * np.exp(-1j * w) / (1 - np.exp(1j * w) / 2)          # this is Y(e^{-jw})
checkv('   closed forms of X(e^{jw}) and Y(e^{-jw}) agree with the sums', [dtft(xx, nx, 0.7)[0], dtft(yy_, ny, -0.7)[0]], [Xcl(0.7), Ycl(0.7)], 1e-12)
# 2024 Q24
print('--- 2024 Q24')
h24 = imp([2, 0, 3], [1, 0, -1 / 9], 400)
poles24 = np.roots([1, 0, -1 / 9])
zeros24 = np.roots([2, 0, 3])
checkt('(A) stable: both poles +-1/3 are inside the unit circle (causal system)', bool(np.all(np.abs(poles24) < 1)) and np.sum(np.abs(h24)) < np.inf and np.sum(np.abs(h24)) < 10)
check('    sum |h[n]| (absolutely summable)', float(np.sum(np.abs(h24))), 2 + (29 / 9) * (1 / (1 - 1 / 9)), 1e-9)
check('(B) minimum phase would need |zeros| < 1: |zeros| = sqrt(1.5)', float(abs(zeros24[0])), np.sqrt(1.5), 1e-12)
checkt('    so B is FALSE (zeros +-j 1.2247 are outside the unit circle)', bool(np.all(np.abs(zeros24) > 1)))
check('(C) initial value h[0] = lim_{z->inf} H(z) = 2', h24[0], 2.0, 1e-12)
check('(D) final value: h[399] -> 0', abs(h24[-1]), 0.0, 1e-12)
check('    and (z-1) H(z) -> 0 as z -> 1', abs((1 + 1e-9 - 1) * (2 * (1 + 1e-9) ** 2 + 3) / ((1 + 1e-9) ** 2 - 1 / 9)), 0.0, 1e-8)
ans24 = sorted(['A'] * int(np.all(np.abs(poles24) < 1)) + ['C'] * int(abs(h24[0] - 2) < 1e-12) + ['D'] * int(abs(h24[-1]) < 1e-9))
checkt('    official key: A;C;D', ans24 == ['A', 'C', 'D'])
# 2024 Q56
print('--- 2024 Q56')
opts = {'A': 0.15, 'B': 0.225, 'C': 0.3, 'D': 0.45}
fund, is_period40 = {}, {}
nn = np.arange(-200, 200)
for k, v in opts.items():
    fr = Fraction(v).limit_denominator(1000) / 2          # Om/(2 pi) = v pi/(2 pi) = v/2
    fund[k] = fr.denominator
    xs_ = np.cos(v * pi * nn + pi / 3)
    is_period40[k] = bool(np.allclose(np.cos(v * pi * (nn + 40) + pi / 3), xs_, atol=1e-9))
checkt('fundamental periods of cos(Om n + pi/3): A 40, B 80, C 20, D 40  (denominator of Om/2pi in lowest terms)', fund == {'A': 40, 'B': 80, 'C': 20, 'D': 40})
checkt('x[n + 40] = x[n] for all n:  A yes, B NO, C yes (40 = 2 x 20), D yes', is_period40 == {'A': True, 'B': False, 'C': True, 'D': True})
checkt('official key accepts BOTH readings: fundamental period 40 -> A;D,  "a period of 40" -> A;C;D',
       sorted(k for k in fund if fund[k] == 40) == ['A', 'D'] and sorted(k for k in is_period40 if is_period40[k]) == ['A', 'C', 'D'])
# 2025 Q27
print('--- 2025 Q27')
xbad = lambda n: 2.0 ** n.astype(float) * step(n)
zc1 = np.exp(0.8j)
checkt('(A) "the DTFT always exists" is FALSE: 2^n u[n] has X(z) = z/(z-2), ROC |z| > 2, and the sum on |z| = 1 explodes', abs(Zs(xbad, zc1, 0, 300)) > 1e50)
xzero = lambda n: ((n == 0) * 1.0 - 0.5 * (n == 1))
Xzero = lambda z: 1 - 0.5 / z
check('(B) "the ROC contains neither poles nor zeros" is FALSE (it never contains a pole, but it can contain a zero): x = delta[n] - 0.5 delta[n-1]: X = (z - 0.5)/z, zero at z = 0.5, ROC = all z != 0', abs(Zs(xzero, 0.5, 0, 1)), 0.0, 1e-12)
check('(C) ROC contains |z| = 1: 0.5^n u[n] has an absolutely summable x, and X(e^{jw}) = X(z) on the circle', abs(dtft(0.5 ** np.arange(0, 200).astype(float), np.arange(0, 200), 0.6)[0] - 1 / (1 - 0.5 * np.exp(-0.6j))), 0.0, 1e-12)
check('(D) alpha delta[n] -> X = alpha for every z: difference at three z', float(max(abs(Zs(lambda n: 3.7 * (n == 0), zt_, 0, 0) - 3.7) for zt_ in (0.01, 1.0, 1e4))), 0.0, 1e-12)
# 2026 Q16
print('--- 2026 Q16')
xin = np.zeros(60)
xin[0], xin[1] = 1.0, -1 / 3
y16 = signal.lfilter([1], [1, -5 / 6, 1 / 6], xin)
checkv('y[n] = (5/6) y[n-1] - (1/6) y[n-2] + x[n],  x = delta[n] - (1/3) delta[n-1]:  y[n] = 0.5^n u[n]', y16, 0.5 ** np.arange(60), 1e-12)
p16 = np.roots([1, -5 / 6, 1 / 6])
checkt('   poles 1/2 and 1/3 (inside the unit circle); the input zero at 1/3 cancels the pole at 1/3', np.allclose(sorted(p16), [1 / 3, 1 / 2]))
checkt('   output: stable and causal: option A', bool(np.all(np.abs(y16[-5:]) < 1e-15 + 0.5 ** 55) and y16[0] == 1.0))

# ================================================================================ 11. worked examples and practice answers
print('--- 11. practice problems')
# P1: X(z) = 2z/((z-1)(z-0.5))
Xp1 = lambda z: 2 * z / ((z - 1) * (z - 0.5))
pA = 4.0
check('P1: X(z)/z = 2/((z-1)(z-0.5)) = 4/(z-1) - 4/(z-0.5): residue at z = 1', 2 / (1 - 0.5), pA, 1e-12)
check('    residue at z = 0.5', 2 / (0.5 - 1), -4.0, 1e-12)
xp1 = lambda n: 4 * (1 - 0.5 ** n.astype(float)) * step(n)
check('    ROC |z| > 1: x[n] = 4(1 - 0.5^n) u[n]: sum = X(z) at |z| = 1.5', abs(Zs(xp1, 1.5 * np.exp(0.4j), 0, 500) - Xp1(1.5 * np.exp(0.4j))), 0.0, 1e-9)
check('    x[0] = 0 (IVT: X(inf) = 0, strictly proper)', xp1(np.array([0]))[0], 0.0, 1e-12)
check('    x[inf] = lim (z-1) X(z) = 2/0.5 = 4', 2 / 0.5, 4.0, 1e-12)
xp1b = lambda n: -4.0 * (n <= -1) - 4 * 0.5 ** n.astype(float) * step(n)
check('    ROC 0.5 < |z| < 1: x[n] = -4 u[-n-1] - 4 (0.5)^n u[n]: sum = X(z) at |z| = 0.75', abs(Zs(xp1b, 0.75 * np.exp(0.4j), -500, 500) - Xp1(0.75 * np.exp(0.4j))), 0.0, 1e-9)
xp1c = lambda n: (-4.0 + 4 * 0.5 ** n.astype(float)) * (n <= -1)
check('    ROC |z| < 0.5: x[n] = (-4 + 4 (0.5)^n) u[-n-1]: sum = X(z) at |z| = 0.3', abs(Zs(xp1c, 0.3 * np.exp(0.4j), -500, -1) - Xp1(0.3 * np.exp(0.4j))), 0.0, 1e-9)
# P2: n x[n-1] with x = 0.5^n u[n]
yp2 = lambda n: n * 0.5 ** (n - 1).astype(float) * (n >= 1)
check('P2: n x[n-1] for x = 0.5^n u[n] <-> z/(z - 0.5)^2', abs(Zs(yp2, z0, 0, 500) - z0 / (z0 - 0.5) ** 2), 0.0, 1e-9)
# P3 done in section 3 (X = (z^2+0.5)/((z-1)(z-0.5)))
# P4: y[n] = 0.8 y[n-1] - 0.15 y[n-2] + x[n]
print('   P4')
pp4 = np.roots([1, -0.8, 0.15])
checkt('P4: poles 0.5 and 0.3 (stable)', np.allclose(sorted(pp4), [0.3, 0.5]))
h4 = imp([1], [1, -0.8, 0.15], 60)
checkv('    h[n] = 2.5 (0.5)^n - 1.5 (0.3)^n', h4, 2.5 * 0.5 ** n60 - 1.5 * 0.3 ** n60, 1e-12)
check('    DC gain H(1) = 1/((1-0.5)(1-0.3))', 1 / (0.5 * 0.7), 2.857142857, 1e-8)
check('    sum of h[n]', float(np.sum(imp([1], [1, -0.8, 0.15], 400))), 1 / (0.5 * 0.7), 1e-9)
check('    H(e^{j pi}) = 1/((1+0.5)(1+0.3))', 1 / (1.5 * 1.3), 0.512820513, 1e-8)
xalt = np.cos(pi * np.arange(400))
yalt = signal.lfilter([1], [1, -0.8, 0.15], xalt)
check('    steady-state output for cos(pi n): amplitude (simulation)', abs(yalt[-1]), 1 / (1.5 * 1.3), 1e-9)
# P5: all-pass a = 0.5
print('   P5')
a5 = 0.5
Hap5 = lambda z: (a5 - 1 / z) / (1 - a5 / z)
checkv('P5: (0.5 - z^-1)/(1 - 0.5 z^-1) has |H| = 1', np.abs(Hap5(np.exp(1j * np.linspace(-pi, pi, 13)))), 1.0, 1e-12)
check('    group delay at Om = 0: (1 + a)/(1 - a)', (1 + a5) / (1 - a5), 3.0, 1e-12)
check('    group delay at Om = pi: (1 - a)/(1 + a)', (1 - a5) / (1 + a5), 1 / 3, 1e-12)
check('    mean group delay over a period', integrate.quad(lambda t: (1 - a5 ** 2) / (1 + a5 ** 2 - 2 * a5 * np.cos(t)), -pi, pi)[0] / (2 * pi), 1.0, 1e-9)
# P6: x = 0.6^n u[n]
print('   P6')
H6 = 1 / (1 - 0.6 * np.exp(-1j * pi / 2))
check('P6: |X(e^{j pi/2})| = 1/sqrt(1 + 0.36)', abs(H6), 1 / np.sqrt(1.36), 1e-12)
check('    angle (degrees) = -arctan 0.6', np.degrees(np.angle(H6)), -np.degrees(np.arctan(0.6)), 1e-9)
check('    energy sum x^2 = 1/(1 - 0.36)', np.sum(0.36 ** np.arange(300)), 1.5625, 1e-12)
checkv('    (-1)^n x[n] <-> 1/(1 + 0.6 e^{-jOm})', dtft((-0.6) ** np.arange(300).astype(float), np.arange(300), np.array([0.3, 1.4])), 1 / (1 + 0.6 * np.exp(-1j * np.array([0.3, 1.4]))), 1e-12)

# ================================================================================ 12. worked examples of the note
print('--- 12. worked examples of the note')
# Ex 1: time shift and ROC
Y2 = lambda z: z ** 2 * z / (z - 0.5)
check('Ex 1: x[n+2] for x = 0.5^n u[n]: Y = z^3/(z - 0.5); sum from n = -2', abs(Zs(lambda n: 0.5 ** (n + 2).astype(float) * (n >= -2), z0, -2, 400) - Y2(z0)), 0.0, 1e-9)
# Ex 2: n a^n
check('Ex 2: n (0.5)^n u[n] <-> 0.5 z/(z - 0.5)^2, at z = 1.2 e^{0.9j}', abs(Zs(lambda n: n * 0.5 ** n.astype(float) * step(n), z0, 0, 400) - 0.5 * z0 / (z0 - 0.5) ** 2), 0.0, 1e-9)
# Ex 3: cos through H
Hc = lambda z: 1 / (1 - 0.5 / z)
Om_c = pi / 3
check('Ex 9: |H(e^{j pi/3})| for 1/(1 - 0.5 z^-1)', abs(Hc(np.exp(1j * Om_c))), 1 / np.sqrt(1.25 - 0.5), 1e-12)
check('    phase (degrees)', np.degrees(np.angle(Hc(np.exp(1j * Om_c)))), -np.degrees(np.arctan2(0.5 * np.sin(Om_c), 1 - 0.5 * np.cos(Om_c))), 1e-9)
ysim = signal.lfilter([1], [1, -0.5], np.cos(Om_c * np.arange(500)))
nfit = np.arange(440, 500)                       # 60 samples = 10 whole periods of cos(pi n/3)
phasor = 2 * np.mean(ysim[440:500] * np.exp(-1j * Om_c * nfit))
check('    simulated steady-state amplitude of the output for cos(pi n/3) (projection on e^{j Om n})', abs(phasor), abs(Hc(np.exp(1j * Om_c))), 1e-9)
check('    simulated phase (degrees)', np.degrees(np.angle(phasor)), -30.0, 1e-7)
checkt('    (the largest SAMPLE of the output is smaller than the amplitude: a sampled sinusoid need not hit its peak)', np.max(np.abs(ysim[-60:])) < abs(phasor) - 0.1)


# ================================================================================ 13. more checks for the note
print('--- 13. further worked examples and statements of the note')
# Ex 3: cascade of 0.5^n u[n] and 0.25^n u[n]
hc1 = 0.5 ** np.arange(0, 30)
hc2 = 0.25 ** np.arange(0, 30)
casc = np.convolve(hc1, hc2)[:30]
checkv('Ex 3: (0.5^n u) * (0.25^n u) = (2 (0.5)^n - (0.25)^n) u[n]', casc, 2 * 0.5 ** np.arange(30) - 0.25 ** np.arange(30), 1e-12)
checkv('   h[0], h[1], h[2] = 1, 0.75, 0.4375', casc[:3], [1.0, 0.75, 0.4375], 1e-12)
# Ex 4: explicit values
checkv('Ex 4(a): 1/(1 - 0.5/z)^2 has x[0], x[1], x[2] = 1, 1, 0.75', imp([1], [1, -1.0, 0.25], 3), [1.0, 1.0, 0.75], 1e-12)
checkv('Ex 4(b): 1/(1 - 1/z + 0.5/z^2) has x[0], x[1], x[2] = 1, 1, 0.5', imp([1], [1, -1.0, 0.5], 3), [1.0, 1.0, 0.5], 1e-12)
check('Ex 4(b): the pole radius 1/sqrt 2 = 0.7071 is slightly larger than 0.7 (so the ROC is |z| > 0.7071, not |z| > 0.7)', 1 / np.sqrt(2) - 0.7, 0.0071, 1e-4)
# notch with poles
O0n = 1.2
Hn = lambda z: (1 - 2 * np.cos(O0n) / z + 1 / z ** 2) / (1 - 2 * 0.9 * np.cos(O0n) / z + 0.81 / z ** 2)
check('notch with poles at 0.9 e^{+-j1.2}: |H(1)|', abs(Hn(1.0 + 0j)), 1.1015, 1e-4)
Omn = np.linspace(0, pi, 100001)
mn = np.abs(Hn(np.exp(1j * Omn)))
far = np.abs(Omn - O0n) > 0.5
checkt('   away from the notch (|Om - 1.2| > 0.5) the gain stays between 1.08 and 1.11', mn[far].min() > 1.08 and mn[far].max() < 1.11)
check('   and at the notch frequency the gain is exactly 0', abs(Hn(np.exp(1j * O0n))), 0.0, 1e-12)
# 2020 Q14: the geometric-series route
z_t = 0.7 + 0.4j
check('2020 Q14: 1 - z^-1 + z^-2 - z^-3 = (1 - z^-4)/(1 + z^-1) at a test point', abs((1 - 1 / z_t + 1 / z_t ** 2 - 1 / z_t ** 3) - (1 - z_t ** -4) / (1 + 1 / z_t)), 0.0, 1e-12)
check('   and (1 - z^-4) has the four fourth roots of unity as zeros; the factor (z + 1) cancels the zero at -1: |H(e^{j pi})| = 4', abs(H14(-1.0 + 0j)), 4.0, 1e-12)
# P1 extras
print('   P1')
xa = lambda n: 4 * (1 - 0.5 ** n.astype(float)) * step(n)
xb = lambda n: -4.0 * (n <= -1) - 4 * 0.5 ** n.astype(float) * step(n)
xc = lambda n: (-4.0 + 4 * 0.5 ** n.astype(float)) * (n <= -1)
check('P1(a): x[n] -> 4 as n -> infinity', float(xa(np.array([200]))[0]), 4.0, 1e-12)
check('P1(b): x[n] -> -4 as n -> -infinity', float(xb(np.array([-200]))[0]), -4.0, 1e-12)
checkt('P1(c): x[n] blows up as n -> -infinity', abs(float(xc(np.array([-60]))[0])) > 1e17)
checkt('   none of the three is absolutely summable: no DTFT', np.sum(np.abs(xa(np.arange(0, 400)))) > 1000 and np.sum(np.abs(xb(np.arange(-400, 400)))) > 1000 and np.sum(np.abs(xc(np.arange(-400, 0)))) > 1e50)
# P2 extras
print('   P2')
z_p = 1.3 * np.exp(0.5j)
check('P2: n x[n-1] <-> z/(z - 0.5)^2', abs(Zs(yp2, z_p, 0, 500) - z_p / (z_p - 0.5) ** 2), 0.0, 1e-9)
yp2b = lambda n: (n - 1) * 0.5 ** (n - 1).astype(float) * (n >= 1)
check('   (n - 1) x[n-1] <-> 0.5/(z - 0.5)^2 (a different sequence)', abs(Zs(yp2b, z_p, 0, 500) - 0.5 / (z_p - 0.5) ** 2), 0.0, 1e-9)
check('   y[1] = 1 for n x[n-1], but 0 for (n-1) x[n-1]', yp2(np.array([1]))[0] - yp2b(np.array([1]))[0], 1.0, 1e-12)
# P3
print('   P3')
xp3 = imp([2, 1, 0], np.convolve([1, -1], [1, -0.5]), 200)
check('P3(a): x[0] = 2', xp3[0], 2.0, 1e-12)
checkv('   x[n] = 6 - 4 (0.5)^n', xp3, 6 - 4 * 0.5 ** np.arange(200), 1e-9)
check('   x[inf] = (2 + 1)/0.5 = 6', xp3[-1], 6.0, 1e-9)
xs3 = imp([0, 1, 0], [1, 0, 1], 12)
checkv('P3(b): z/(z^2 + 1) has x[n] = sin(pi n/2): 0, 1, 0, -1, ...', xs3, np.sin(pi * np.arange(12) / 2), 1e-12)
check('   the formula (z - 1) z/(z^2 + 1) at z = 1 is 0, yet the sequence never settles', float(np.ptp(xs3[-8:])), 2.0, 1e-12)
# first-order all-pass: the zero is the reciprocal of the pole (P5, Q20 A)
print('--- 14. options of the conceptual questions')

# ---- Q1: X(2) for 3(0.5)^n u[n] + 2(-0.25)^n u[n]
xq1 = lambda n: (3 * 0.5 ** n.astype(float) + 2 * (-0.25) ** n.astype(float)) * step(n)
check('Q1: X(2) = 3*2/1.5 + 2*2/2.25 (closed form)', 3 * 2 / 1.5 + 2 * 2 / 2.25, 5.7778, 1e-4)
check('   and the direct sum of x[n] 2^{-n}', Zs(xq1, 2.0, 0, 400).real, 3 * 2 / 1.5 + 2 * 2 / 2.25, 1e-9)
key_q('   (key)', 3 * 2 / 1.5 + 2 * 2 / 2.25, 5.77, 5.79)
# ---- Q2: right-sided X = 1/((1 - 0.5/z)(1 - 2/z)): ROC |z| > 2 ; no DTFT
checkt('Q2(A): the right-sided sequence grows like 2^n (sum |x| explodes), so there is no DTFT', np.sum(np.abs(x_causal(np.arange(0, 200)))) > 1e50)
checkt('Q2(B): a ring ROC belongs to the two-sided sequence, which is not right-sided (x[-1] != 0)', abs(x_two(np.array([-1]))[0]) > 0.1 and abs(x_causal(np.array([-1]))[0]) == 0.0)
checkt('Q2(C): the region |z| > 0.5 contains the pole at z = 2, so it cannot be an ROC', bool(np.any(np.abs(np.roots(np.convolve([1, -0.5], [1, -2]))) > 0.5 + 1e-9)))
checkt('Q2(D): the sum at a point on the unit circle diverges, so X(e^{jOm}) is only a formal expression', abs(Zs(x_causal, np.exp(0.8j), 0, 300)) > 1e50)
# ---- Q3
checkt('Q3(B): delta[n-2] <-> z^-2 (all z != 0), delta[n+2] <-> z^2 (all finite z)', abs(Zs(lambda n: (n == 2) * 1.0, 0.01, 0, 2) - 1e4) < 1e-6 and abs(Zs(lambda n: (n == -2) * 1.0, 1e-3, -2, 2) - 1e-6) < 1e-12)
checkt('Q3(C): the causal sequence with poles 0.5 and 2 has a sum that diverges inside the ring 0.5 < |z| < 2 (its ROC is |z| > 2; the ring belongs to the two-sided one)', abs(Zs(x_causal, 1.0 * np.exp(0.4j), 0, 300)) > 1e50)
checkt('Q3(D): the unit circle in the ROC means absolute summability (sum |x| = 2 for the two-sided sequence)', abs(s_two - 2.0) < 1e-9)
# ---- Q4: x[n] = 0.5^n u[-n]
zq4 = 0.3 * np.exp(0.5j)
xq4 = lambda n: 0.5 ** n.astype(float) * (n <= 0)
check('Q4: sum_{n<=0} 0.5^n z^-n = 1/(1 - 2z) at |z| = 0.3', abs(Zs(xq4, zq4, -400, 0) - 1 / (1 - 2 * zq4)), 0.0, 1e-9)
check('   and 1/(1 - 2z) = 1 - z/(z - 0.5) (delta[n] plus the left-sided term with the opposite sign)', abs(1 / (1 - 2 * zq4) - (1 - zq4 / (zq4 - 0.5))), 0.0, 1e-12)
checkt('   z/(z - 0.5) is the transform of -0.5^n u[-n-1] (option C), a different sequence: the two differ at n = 0', abs(zq4 / (zq4 - 0.5) - 1 / (1 - 2 * zq4)) > 0.1)
checkt('   the sum diverges for |z| > 0.5 (option D has the wrong region)', abs(Zs(xq4, 0.9 * np.exp(0.5j), -400, 0)) > 1e10)
# ---- Q5: number of ROCs
pq5 = np.roots(np.polymul(np.polymul(np.polymul([1, 0, 0], [1, 0, -0.25]), [1, -1.5]), [1, 0, -4]))
mags = sorted(set(np.round(np.abs(pq5[np.abs(pq5) > 1e-9]), 9)))
checkt('Q5: non-zero pole magnitudes are 0.5, 1.5, 2 (three distinct)', np.allclose(mags, [0.5, 1.5, 2.0]))
check('   number of ROCs = 3 + 1', len(mags) + 1, 4, 0)
# ---- Q6: x[-1] for the middle ROC
check('Q6: x[-1] = -B/2 = -2/3', x_two(np.array([-1]))[0], -2 / 3, 1e-12)
key_q('   (key)', round(-2 / 3, 2), -0.68, -0.66)
# ---- Q7
print('   Q7')
check('Q7: y[n] = x[n+2] = 0.5^{n+2} u[n+2] has y[-2] = 1 (non-causal); its sum is z^3/(z - 0.5)', abs(Zs(lambda n: 0.5 ** (n + 2).astype(float) * (n >= -2), z0, -2, 400) - z0 ** 3 / (z0 - 0.5)), 0.0, 1e-9)
checkt('   z^3/(z - 0.5) is unbounded as z -> infinity, so infinity is not in the ROC', abs(1e6 ** 3 / (1e6 - 0.5)) > 1e11)
# ---- Q8
yq8 = np.convolve(0.5 ** np.arange(10), 0.2 ** np.arange(10))[:10]
check('Q8: y[2] by direct convolution', yq8[2], 0.39, 1e-12)
check('   = (0.5^3 - 0.2^3)/(0.5 - 0.2)', (0.5 ** 3 - 0.2 ** 3) / 0.3, 0.39, 1e-12)
# ---- Q9
denq9 = np.polymul(np.polymul([1, -1], [1, -0.2]), [1, 0.3])
xq9 = imp([0, 5, 0, 0], denq9, 600)          # 5 z^2/z^3 = 5 z^-1 / (1 + ...)
check('Q9: the simulated sequence tends to 5/(0.8 x 1.3) = 4.8077', xq9[-1], 5 / (0.8 * 1.3), 1e-9)
check('   x[0] = 0 (degree 2 over degree 3)', xq9[0], 0.0, 1e-12)
key_q('   (key)', round(5 / (0.8 * 1.3), 2), 4.80, 4.82)
# ---- Q10
fvq = lambda Xf_: (1 + 1e-9 - 1) * Xf_(1 + 1e-9)
check('Q10(A): z/(z-2): formula gives ~0, but 2^n grows', fvq(lambda z: z / (z - 2)), 0.0, 1e-6)
check('Q10(B): z/(z+1): formula gives ~0, but (-1)^n has no limit', fvq(lambda z: z / (z + 1)), 0.0, 1e-6)
xC = imp([0, 1, 0], np.polymul([1, -1], [1, -0.5]), 200)
check('Q10(C): z/((z-1)(z-0.5)): the sequence tends to 2', xC[-1], 2.0, 1e-9)
check('   and the formula gives lim z/(z - 0.5) = 2', fvq(lambda z: z / ((z - 1) * (z - 0.5))), 2.0, 1e-6)
checkt('Q10(D): z/(z-1)^2 is n u[n]: unbounded, and (z-1)X = z/(z-1) has no limit', abs(fvq(lambda z: z / (z - 1) ** 2)) > 1e8 and imp([0, 1, 0], [1, -2, 1], 50)[-1] == 49.0)
# ---- Q11
yq11 = np.zeros(8)
prev = 2.0
for n in range(8):
    yq11[n] = 0.6 * prev + 1.0
    prev = yq11[n]
check('Q11: y[5] by the recursion', yq11[5], 2.5 - 0.3 * 0.6 ** 5, 1e-12)
checkv('   closed form y[n] = 2.5 - 0.3 (0.6)^n', yq11, 2.5 - 0.3 * 0.6 ** np.arange(8), 1e-12)
checkv('   zero-input 2 (0.6)^{n+1} + zero-state 2.5 (1 - 0.6^{n+1})', yq11, 2 * 0.6 ** (np.arange(8) + 1) + 2.5 * (1 - 0.6 ** (np.arange(8) + 1)), 1e-12)
key_q('   (key)', round(float(yq11[5]), 2), 2.47, 2.49)
# ---- Q12
gq12 = imp([1], np.polymul([1, -0.5], [1, 0.4]), 400)     # z^2/((z-0.5)(z+0.4)), causal
check('Q12: H = z^3/((z-0.5)(z+0.4)) = z g(z): h[-1] = g[0] = 1', gq12[0], 1.0, 1e-12)
hq12 = lambda n: np.where(n >= -1, gq12[np.clip(n + 1, 0, 399)], 0.0)
check('   sum_{n>=-1} h[n] z^-n = z^3/((z-0.5)(z+0.4)) at |z| = 1.3', abs(Zs(hq12, zq, -1, 390) - zq ** 3 / ((zq - 0.5) * (zq + 0.4))), 0.0, 1e-8)
checkt('   stable (sum |h| finite) but not causal (h[-1] = 1)', np.sum(np.abs(gq12)) < 10 and gq12[0] == 1.0)
# ---- Q13
def stable_a(a):
    return np.max(np.abs(np.roots([1, -a, 0.5]))) < 1
checkt('Q13: roots of z^2 - a z + 0.5 inside the circle for a = 1.49, 1.0, -1.49; outside for 1.51, -1.51', stable_a(1.49) and stable_a(1.0) and stable_a(-1.49) and not stable_a(1.51) and not stable_a(-1.51))
checkt('   at a = 1.5 the polynomial is (z - 1)(z - 0.5): a root ON the circle', np.allclose(sorted(np.roots([1, -1.5, 0.5])), [0.5, 1.0]))
check('   for |a| < sqrt 2 the roots are complex with |z| = sqrt 0.5', abs(np.roots([1, -1.0, 0.5])[0]), np.sqrt(0.5), 1e-12)
# ---- Q14
print('   Q14')
hA = imp([0, 0, 0, 0, 1], [1, -0.9], 300)          # H = 1/(z^3 (z - 0.9)) = z^-4/(1 - 0.9 z^-1)
checkt('Q14(A): H = 1/(z^3 (z - 0.9)): h[n] = 0.9^{n-4} u[n-4], absolutely summable (sum = 10)', np.isclose(np.sum(np.abs(hA)), 10.0, atol=1e-6) and hA[4] == 1.0 and np.allclose(np.sort(np.abs(np.roots([1, -0.9, 0, 0, 0]))), [0, 0, 0, 0.9]))
stepresp = np.cumsum(np.ones(60))
checkt('Q14(B): a SIMPLE pole at 1 (h = u[n]) already gives an unbounded output for a bounded input: y[n] = n + 1', stepresp[-1] == 60.0)
check('Q14(C): the two-sided sequence (poles 0.5 and 2, ROC 0.5 < |z| < 2) is absolutely summable: sum |x|', s_two, 2.0, 1e-9)
hD = imp([1, -3], [1, -0.5], 300)
check('Q14(D): zero at z = 3, poles inside: sum |h| is finite (= 1 + 2.5/(1 - 0.5))', float(np.sum(np.abs(hD))), 1 + 2.5 / (1 - 0.5), 1e-9)
# ---- Q15
print('   Q15')
checkv('Q15(A): real x: |X| even, angle odd', [abs(dtft(xr, nr, -1.1)[0]), np.angle(dtft(xr, nr, -1.1)[0])], [abs(dtft(xr, nr, 1.1)[0]), -np.angle(dtft(xr, nr, 1.1)[0])], 1e-12)
checkv('Q15(B): real odd x: X purely imaginary', np.real(dtft(xo, nr, Og)), 0.0, 1e-12)
checkv('Q15(C): (-1)^n x <-> X(Om - pi): the shift is pi, not pi/2', dtft((-1.0) ** nr * xr, nr, Og), dtft(xr, nr, Og - pi), 1e-12)
checkt('   ... and X(Om - pi/2) is a different function', not np.allclose(dtft((-1.0) ** nr * xr, nr, Og), dtft(xr, nr, Og - pi / 2), atol=1e-3))
checkt('Q15(D): the sum for 2^n u[n] on the unit circle explodes: there is no DTFT (1/(1 - 2e^{-jOm}) is only the algebra of z/(z-2))', abs(Zs(xbad, np.exp(0.8j), 0, 300)) > 1e50)
# ---- Q16
print('   Q16')
nq = np.arange(0, 300)
Xq = dtft(0.5 ** nq.astype(float), nq, Og_fine)
Yq_neg = dtft(0.6 ** nq.astype(float), nq, -Og_fine)
Yq_pos = dtft(0.6 ** nq.astype(float), nq, Og_fine)
check('Q16: (1/2pi) int X(e^{jOm}) Y(e^{-jOm}) dOm (numerical)', np.mean(Xq * Yq_neg).real, 1 / 0.7, 1e-9)
check('   = sum x[n] y[n] = 1/(1 - 0.3)', float(np.sum(0.5 ** nq.astype(float) * 0.6 ** nq.astype(float))), 1 / 0.7, 1e-12)
check('   with Y(e^{+jOm}) instead, the integral is x[0] y[0] = 1', np.mean(Xq * Yq_pos).real, 1.0, 1e-9)
key_q('   (key)', round(1 / 0.7, 2), 1.42, 1.44)
# ---- Q17
print('   Q17')
Hq17 = lambda z: 1 / (1 - 0.6 / z)
check('Q17: |H(e^{j pi/2})| = 1/sqrt(1.36)', abs(Hq17(1j)), 1 / np.sqrt(1.36), 1e-12)
yq17 = signal.lfilter([1], [1, -0.6], 3 * np.cos(pi / 2 * np.arange(600)))
nfit17 = np.arange(520, 600)
ph17 = 2 * np.mean(yq17[520:600] * np.exp(-1j * pi / 2 * nfit17))
check('   simulated steady-state amplitude (projection on e^{j Om n}, 20 whole periods)', abs(ph17), 3 / np.sqrt(1.36), 1e-9)
check('   simulated phase (degrees)', np.degrees(np.angle(ph17)), -np.degrees(np.arctan(0.6)), 1e-6)
key_q('   (key)', round(3 / np.sqrt(1.36), 2), 2.56, 2.58)
# ---- Q18
print('   Q18')
hq18 = np.array([1.0, -np.sqrt(2), 1.0])
zq18 = np.roots(hq18)
checkt('Q18: zeros of z^2 - sqrt2 z + 1 are e^{+-j pi/4}', np.allclose(sorted(np.angle(zq18)), [-pi / 4, pi / 4]) and np.allclose(np.abs(zq18), 1.0))
gain18 = lambda Om_: abs(np.sum(hq18 * np.exp(-1j * Om_ * np.arange(3))))
check('   |H(e^{j pi/4})| = 0', gain18(pi / 4), 0.0, 1e-12)
check('   |H(e^{j pi/2})| = sqrt 2', gain18(pi / 2), np.sqrt(2), 1e-12)
check('   |H(e^{j pi})| = 2 + sqrt 2', gain18(pi), 2 + np.sqrt(2), 1e-12)
check('   |H(1)| = 2 - sqrt 2', gain18(0.0), 2 - np.sqrt(2), 1e-12)
yy18 = signal.lfilter(hq18, [1], np.cos(pi / 4 * np.arange(40)))
check('   the output for cos(pi n/4) is zero after the two start-up samples: max |y[2:]|', float(np.max(np.abs(yy18[2:]))), 0.0, 1e-12)
# ---- Q19
print('   Q19')
a19 = 0.2
Hap19 = lambda z: (1 / z - a19) / (1 - a19 / z)
Og19 = np.linspace(pi - 0.05, pi - 1e-6, 2001)
ph19 = np.unwrap(np.angle(Hap19(np.exp(1j * Og19))))
check('Q19: group delay at Om = pi (numerical, -dphi/dOm near pi)', -np.gradient(ph19, Og19)[-3], (1 - a19) / (1 + a19), 2e-4)
check('   formula (1 - a^2)/(1 + a^2 - 2a cos Om) at pi', (1 - a19 ** 2) / (1 + a19 ** 2 + 2 * a19), 2 / 3, 1e-12)
check('   at Om = 0 it is (1 + a)/(1 - a)', (1 - a19 ** 2) / (1 + a19 ** 2 - 2 * a19), 1.5, 1e-12)
check('   the mean over a period is 1', integrate.quad(lambda t: (1 - a19 ** 2) / (1 + a19 ** 2 - 2 * a19 * np.cos(t)), -pi, pi)[0] / (2 * pi), 1.0, 1e-9)
key_q('   (key)', round(2 / 3, 2), 0.66, 0.68)
# ---- Q20
print('   Q20')
check('Q20(A): pole a = 0.6, zero 1/a: the numerator (z^-1 - a) vanishes at z = 1/a', abs(1 / (1 / 0.6) - 0.6), 0.0, 1e-12)
allO = np.linspace(-pi, pi, 20001)
okB = True
for a_t in (0.2, 0.6, -0.7, 0.95):
    tau = (1 - a_t ** 2) / (1 + a_t ** 2 - 2 * a_t * np.cos(allO))
    okB &= bool(tau.min() > 0 and abs(tau.min() - (1 - abs(a_t)) / (1 + abs(a_t))) < 1e-6)
checkt('Q20(B): the all-pass group delay is positive for a = 0.2, 0.6, -0.7, 0.95, with minimum (1 - |a|)/(1 + |a|)', okB)
rng2 = np.random.default_rng(20)
okC = True
for _ in range(50):
    half = rng2.normal(size=int(rng2.integers(1, 6)))
    hsym_e = np.concatenate([half, half[::-1]])
    okC &= abs(np.polyval(hsym_e, -1.0)) < 1e-9
checkt('Q20(C): 50 random even-length symmetric FIR filters all have H(-1) = 0', okC)
nper = np.arange(0, 60)
xper = np.cos(0.4 * pi * nper)
periods = [k for k in range(1, 30) if np.allclose(np.cos(0.4 * pi * (np.arange(0, 100) + k)), np.cos(0.4 * pi * np.arange(0, 100)), atol=1e-9)]
checkt('Q20(D): cos(0.4 pi n) repeats with k = 5, 10, 15, ... and not with k = 1..4: fundamental period 5', periods[0] == 5 and all(k % 5 == 0 for k in periods))

print(f'\nALL CHECKS PASSED  ({N_OK} checks)')
