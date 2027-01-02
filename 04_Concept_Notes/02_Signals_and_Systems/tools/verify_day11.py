"""Re-checks every number in Day11_Laplace_Transform.md and Day11_Conceptual_Questions.md.

Run:  python3 verify_day11.py            (needs numpy and scipy)

Laplace transforms are computed by numerical integration at chosen complex values of s and compared with the closed forms of
the note; the properties are tested on example signals; inverse transforms are compared with the impulse and step responses
computed by scipy; the frequency-response and group-delay claims are tested by simulating the systems (an ODE solver and an
FFT filter); the past-year answers are checked against the official keys (`02_Previous_Year_Papers/<year>/`).
The scanned 2019 key was read by eye.
"""
import numpy as np
from scipy import integrate, optimize, signal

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


def L_num(x, s, t0=0.0, T=80.0, n=1_600_001):
    """Unilateral Laplace integral  int_{t0}^{T} x(t) e^{-st} dt  by the trapezoid rule (s inside the ROC, T large)."""
    t = np.linspace(t0, T, n)
    return np.trapezoid(x(t) * np.exp(-s * t), t)


def L_bil(x, s, a=-60.0, b=60.0, n=2_400_001):
    """Bilateral Laplace integral  int_a^b x(t) e^{-st} dt."""
    t = np.linspace(a, b, n)
    return np.trapezoid(x(t) * np.exp(-s * t), t)


u = lambda t: np.where(t >= 0, 1.0, 0.0)
s0 = 1.5 + 0.7j
sp_ = 1.0 + 0.5j
tt = np.linspace(0, 6, 601)


def imp(num, den, T=tt):
    return signal.impulse((num, den), T=T)[1]


def stp(num, den, T=tt):
    return signal.step((num, den), T=T)[1]


# ================================================================================ 1. standard transforms
print('--- 1. standard (unilateral) transforms, numerical integration at s = 1.5 + 0.7j')
table = [
    ('u(t)', lambda t: np.ones_like(t), 1 / s0),
    ('t u(t)', lambda t: t, 1 / s0 ** 2),
    ('t^2 u(t)', lambda t: t ** 2, 2 / s0 ** 3),
    ('e^{-2t} u(t)', lambda t: np.exp(-2 * t), 1 / (s0 + 2)),
    ('t e^{-2t} u(t)', lambda t: t * np.exp(-2 * t), 1 / (s0 + 2) ** 2),
    ('sin 3t u(t)', lambda t: np.sin(3 * t), 3 / (s0 ** 2 + 9)),
    ('cos 3t u(t)', lambda t: np.cos(3 * t), s0 / (s0 ** 2 + 9)),
    ('e^{-t} cos 2t u(t)', lambda t: np.exp(-t) * np.cos(2 * t), (s0 + 1) / ((s0 + 1) ** 2 + 4)),
    ('e^{-t} sin 2t u(t)', lambda t: np.exp(-t) * np.sin(2 * t), 2 / ((s0 + 1) ** 2 + 4)),
]
for nm, f, want in table:
    checkv(f'L{{{nm}}}', L_num(f, s0), want, 2e-5)
s3 = 3.0 + 0.7j
checkv('L{e^{2t} u(t)} = 1/(s - 2) for Re s > 2 (s = 3 + 0.7j): a growing exponential has a transform', L_num(lambda t: np.exp(2 * t), s3), 1 / (s3 - 2), 2e-5)
t0_, sg = 0.05, 0.002
gauss = lambda t: np.exp(-(t - t0_) ** 2 / (2 * sg ** 2)) / (sg * np.sqrt(2 * pi))
checkv('L{delta(t - t0)} = e^{-s t0}: a unit-area Gaussian of width 0.002 centred at t0 = 0.05', L_num(gauss, s0, T=1.0, n=2_000_001), np.exp(-s0 * t0_), 1e-4)
checkv('Fourier = Laplace on the j-omega axis: e^{-2t}u(t) has X(s = j3) = 1/(2 + j3)  (the axis is inside the ROC Re s > -2)', L_num(lambda t: np.exp(-2 * t), 3j), 1 / (2 + 3j), 2e-5)
checkt('   but for e^{2t}u(t) the j-omega axis is outside the ROC: int_0^T e^{2t} e^{-0.5jt} dt explodes (T = 20: above 1e15)', abs(L_num(lambda t: np.exp(2 * t), 0.5j, T=20.0, n=2_000_001)) > 1e15)

# ================================================================================ 2. the region of convergence
print('--- 2. the region of convergence')
checkv('e^{-t}u(t) has the transform 1/(s + 1) for Re s > -1  (s = 0.5)', L_num(lambda t: np.exp(-t), 0.5), 1 / 1.5, 1e-5)
checkt('   at the pole (s = -1) and beyond it (s = -2) the integral diverges: at s = -1, int_0^T = T (10 -> 20); at s = -2 it is e^T - 1 (2.2e4 -> 4.8e8)',
       abs(L_num(lambda t: np.exp(-t), -1.0, T=20.0, n=200001) - L_num(lambda t: np.exp(-t), -1.0, T=10.0, n=200001)) > 9.9 and L_num(lambda t: np.exp(-t), -2.0, T=20.0, n=200001) > 1e8)
checkv('-e^{-t}u(-t) has the SAME algebraic transform 1/(s + 1), but for Re s < -1  (s = -2)', L_bil(lambda t: -np.exp(-t) * (t < 0), -2.0), 1 / (-2.0 + 1), 1e-4)
rect01 = lambda t: np.where(t <= 1, 1.0, 0.0)
checkt('a finite-duration signal (rectangle on [0, 1]) converges for every s, e.g. s = -5 (ROC = whole plane): int_0^1 e^{5t} = (e^5 - 1)/5',
       abs(L_num(rect01, -5.0, T=1.0, n=400001) - (np.exp(5) - 1) / 5) < 1e-3)
# two-sided signal e^{-|t|}: strip -1 < Re s < 1
checkv('two-sided e^{-|t|} has X(s) = 2/(1 - s^2) on the strip -1 < Re s < 1  (s = 0.3 + 0.2j)', L_bil(lambda t: np.exp(-np.abs(t)), 0.3 + 0.2j), 2 / (1 - (0.3 + 0.2j) ** 2), 1e-4)
checkt('   and outside the strip (s = 2) the integral diverges: int_{-T}^0 e^{t} e^{-2t} dt = e^T - 1 (T = 30: above 1e12)', L_bil(lambda t: np.exp(-np.abs(t)), 2.0, -30.0, 0.0, 600001) > 1e12)
# time reversal
checkv('time reversal: x(-t) <-> X(-s), ROC reflected.  x = e^{-t}u(t): e^{t}u(-t) has 1/(1 - s) for Re s < 1  (s = 0.3 + 0.2j)',
       L_bil(lambda t: np.exp(t) * (t < 0), 0.3 + 0.2j), 1 / (1 - (0.3 + 0.2j)), 1e-4)

# the ROC of a sum can be LARGER than the intersection of the two ROCs: a pole cancels
pulse_e = lambda t: np.exp(-t) * (t < 1)
Xpulse = lambda s: (1 - np.exp(-(s + 1))) / (s + 1)
checkv('the ROC of a sum can be larger than the intersection: e^{-t}u(t) - e^{-t}u(t - 1) = e^{-t} on [0, 1) has X = (1 - e^{-(s+1)})/(s + 1), valid at s = -3',
       L_num(pulse_e, -3.0, T=1.0, n=400001), Xpulse(-3.0), 1e-4)
checkt('   each term alone has ROC Re s > -1: at s = -3 the integral of e^{-t} e^{3t} up to T = 20 is (e^{40} - 1)/2, above 1e15', L_num(lambda t: np.exp(-t), -3.0, T=20.0, n=400001) > 1e15)
check('   the apparent pole at s = -1 is removable: X -> 1 as s -> -1 (s = -1 + 1e-7)', Xpulse(-1.0 + 1e-7), 1.0, 1e-6)

# one algebraic X(s), several signals: X = 1/((s + 1)(s + 2)(s^2 + 2s + 5)), poles -2, -1, -1 +- 2j
den_ = np.polymul(np.polymul([1, 1], [1, 2]), [1, 2, 5])
r_, p_, _ = signal.residue([1], den_)
Xg = lambda s: 1 / ((s + 1) * (s + 2) * (s ** 2 + 2 * s + 5))


def x_for_roc(sigma0):
    """The signal whose bilateral transform is Xg on the ROC that contains the line Re s = sigma0:
    a pole to the LEFT of the ROC gives a right-sided term r e^{pt}u(t); a pole to the RIGHT gives a left-sided term -r e^{pt}u(-t)."""
    def f(t):
        out = np.zeros(t.shape, dtype=complex)
        for ri, pi_ in zip(r_, p_):
            if pi_.real < sigma0:
                out += np.where(t >= 0, ri * np.exp(pi_ * np.maximum(t, 0)), 0)
            else:
                out += np.where(t < 0, -ri * np.exp(pi_ * np.minimum(t, 0)), 0)
        return out.real
    return f


tests = [(-3.0 + 0.3j, 'Re s < -2  (left-sided: every pole is to the right)'),
         (-1.5 + 0.3j, '-2 < Re s < -1  (two-sided)'),
         (0.5 + 0.3j, 'Re s > -1  (right-sided: causal)')]
xs = []
for st, nm in tests:
    xk = x_for_roc(st.real)
    xs.append(xk)
    checkv(f'the signal of the ROC "{nm}" transforms back to X(s) at s = {st}', L_bil(xk, st, -90.0, 90.0, 3_600_001), Xg(st), 2e-4)
tq = np.array([-1.0, 1.0])
vals = [x_(tq) for x_ in xs]
checkt('   the three signals are different: x(-1) and x(1) = ' + '; '.join(f'({v[0]:.3f}, {v[1]:.3f})' for v in vals),
       all(np.max(np.abs(vals[i] - vals[j])) > 1e-3 for i in range(3) for j in range(i + 1, 3)))


def n_rocs(poles):
    return len(set(np.round(np.real(poles), 9))) + 1


checkt('number of different ROCs = (number of DIFFERENT real parts among the poles) + 1 = 3 here', n_rocs(p_) == 3 and len(set(np.round(np.real(p_), 9))) == 2)
checkt('   counting every pole separately (5) or a conjugate pair once (4) would be wrong', len(p_) + 1 == 5 and (len(p_) - 1) + 1 == 4 and n_rocs(p_) != 5 and n_rocs(p_) != 4)

# ================================================================================ 3. properties
print('--- 3. properties')
ex = lambda t: np.exp(-t)                       # x(t) = e^{-t} u(t),  X(s) = 1/(s + 1)
Xex = lambda s: 1 / (s + 1)
checkv('time shift: x(t - 2)u(t - 2) <-> e^{-2s} X(s)', L_num(lambda t: np.exp(-(t - 2)) * (t >= 2), sp_), np.exp(-2 * sp_) * Xex(sp_), 2e-5)
checkv('s-shift: e^{-3t} x(t) <-> X(s + 3)', L_num(lambda t: np.exp(-3 * t) * ex(t), sp_), Xex(sp_ + 3), 2e-5)
xt_ = lambda t: t * np.exp(-t)                  # X(s) = 1/(s+1)^2
checkv('scaling: x(2t) <-> X(s/2)/2  (x = t e^{-t})', L_num(lambda t: xt_(2 * t), sp_), 0.5 / (sp_ / 2 + 1) ** 2, 2e-5)
xd = lambda t: np.exp(-t) * np.cos(2 * t)        # x(0) = 1,  X = (s+1)/((s+1)^2+4)
xdp = lambda t: -np.exp(-t) * np.cos(2 * t) - 2 * np.exp(-t) * np.sin(2 * t)
Xd = lambda s: (s + 1) / ((s + 1) ** 2 + 4)
checkv("differentiation: L{x'} = s X(s) - x(0-)   (x = e^{-t} cos 2t, x(0) = 1)", L_num(xdp, sp_), sp_ * Xd(sp_) - 1, 2e-5)
xdpp = lambda t: -3 * np.exp(-t) * np.cos(2 * t) + 4 * np.exp(-t) * np.sin(2 * t)     # x'' of x = e^{-t} cos 2t
checkv("second derivative: L{x''} = s^2 X(s) - s x(0-) - x'(0-)   (x = e^{-t} cos 2t: x(0) = 1, x'(0) = -1)", L_num(xdpp, sp_), sp_ ** 2 * Xd(sp_) - sp_ * 1.0 - (-1.0), 2e-5)
# the 0- versus 0+ point: x = e^{-t}u(t) jumps at 0, x' = -e^{-t}u(t) + delta(t)
lhs = L_num(lambda t: -np.exp(-t), sp_) + 1.0     # the delta contributes exactly 1 to a transform that starts at 0-
checkv("0- versus 0+: x = e^{-t}u(t) jumps at 0, x' = -e^{-t}u(t) + delta(t); L{x'} = s X(s) - x(0-) = s/(s + 1) (x(0-) = 0)", lhs, sp_ * Xex(sp_) - 0.0, 2e-5)
checkv('   with x(0+) = 1 instead, s X - x(0+) = -1/(s + 1): only the non-impulsive part, the delta is lost', L_num(lambda t: -np.exp(-t), sp_), sp_ * Xex(sp_) - 1.0, 2e-5)
checkv('integration: L{int_0^t e^{-tau} dtau} = X(s)/s = 1/(s(s + 1))', L_num(lambda t: 1 - np.exp(-t), sp_), 1 / (sp_ * (sp_ + 1)), 2e-5)
h_ = 1e-5
dX = (Xd(sp_ + h_) - Xd(sp_ - h_)) / (2 * h_)
checkv('multiplication by t: L{t x(t)} = -dX/ds   (x = e^{-t} cos 2t)', L_num(lambda t: t * xd(t), sp_), -dX, 2e-5)
checkt('   (+dX/ds would be wrong: it has the opposite sign)', abs(L_num(lambda t: t * xd(t), sp_) - dX) > 1e-3)
tc = np.linspace(0, 1, 100001)
conv = np.trapezoid(np.exp(-tc) * np.exp(-2 * (1 - tc)), tc)
check('convolution: (e^{-t}u * e^{-2t}u)(1) = e^{-1} - e^{-2}', conv, np.exp(-1) - np.exp(-2), 1e-8)
check('   = 0.2325 (Q11)', conv, 0.2325, 1e-4)
checkv('   L{e^{-t}u * e^{-2t}u} = 1/((s + 1)(s + 2))', L_num(lambda t: np.exp(-t) - np.exp(-2 * t), sp_), 1 / ((sp_ + 1) * (sp_ + 2)), 2e-5)
# Ex 1 - Ex 4
s13 = 1.5
check('Ex 1: L{(t - 2)^2/2 u(t - 2)} = e^{-2s}/s^3 at s = 1.5  (this is x = u(t - 2) * t u(t), 2026 Q13)', L_num(lambda t: (t - 2) ** 2 / 2 * (t >= 2), s13, T=60.0).real, np.exp(-2 * s13) / s13 ** 3, 1e-5)
Xe2 = lambda s: ((s + 1) ** 2 - 4) / ((s + 1) ** 2 + 4) ** 2
checkv('Ex 2: L{t e^{-t} cos 2t u(t)} = ((s + 1)^2 - 4)/((s + 1)^2 + 4)^2', L_num(lambda t: t * np.exp(-t) * np.cos(2 * t), sp_), Xe2(sp_), 2e-5)
Xe3 = lambda s: pi * (1 + np.exp(-s)) / (s ** 2 + pi ** 2)
hsine = lambda t: np.sin(pi * t) * (t <= 1)
checkv('Ex 3: half-sine pulse sin(pi t)[u(t) - u(t - 1)] <-> pi (1 + e^{-s})/(s^2 + pi^2)', L_num(hsine, sp_, T=1.0, n=800001), Xe3(sp_), 2e-5)
checkv('   (and at s = -3, where the whole-plane ROC matters: a finite-duration signal converges everywhere)', L_num(hsine, -3.0, T=1.0, n=800001), Xe3(-3.0), 2e-5)
sq = lambda t: ((t % 2) < 1).astype(float)       # square wave, period 2, 1 during the first half
s_ = 1.2
checkv('Ex 4: periodic square wave (period 2): X(s) = P(s)/(1 - e^{-2s}) = 1/(s(1 + e^{-s}))', L_num(sq, s_, T=60.0, n=2_400_001), 1 / (s_ * (1 + np.exp(-s_))), 1e-4)
checkv('   the same, with P(s) = (1 - e^{-s})/s for the first period', (1 - np.exp(-s_)) / (s_ * (1 - np.exp(-2 * s_))), 1 / (s_ * (1 + np.exp(-s_))), 1e-12)

# ================================================================================ 4. inverse transforms by partial fractions
print('--- 4. inverse transforms (residues), compared with the impulse response of the system whose transfer function is X(s)')
den5 = np.polymul([1, 0], np.polymul([1, 1], [1, 1]))
r, p, k = signal.residue([1, 5], den5)
print('    residues of (s+5)/(s(s+1)^2):', np.round(r, 6), np.round(p, 6))
x5 = imp([1, 5], den5)
checkv('Ex 5: X = (s + 5)/(s(s + 1)^2)  ->  x(t) = 5 - 5 e^{-t} - 4 t e^{-t}', x5, 5 - 5 * np.exp(-tt) - 4 * tt * np.exp(-tt), 1e-4)
check('   x(0+) = 0: the IVT gives lim s X(s) = lim s(s + 5)/(s(s + 1)^2) = 0', x5[0], 0.0, 1e-6)
check('   x(inf) = 5 (the FVT: s X -> 5 at s = 0): x(40)', 5 - 5 * np.exp(-40.0) - 4 * 40 * np.exp(-40.0), 5.0, 1e-9)
rr, pp, kk = signal.residue([1, 3, 3], [1, 3, 2])
check('Ex 6: X = (s^2 + 3s + 3)/((s + 1)(s + 2)): polynomial part k = 1, i.e. a delta(t)', kk[0], 1.0, 1e-9)
checkv('   and the proper remainder 1/((s+1)(s+2)) gives e^{-t} - e^{-2t}', imp([1], [1, 3, 2]), np.exp(-tt) - np.exp(-2 * tt), 1e-4)
checkv('   the same, as the impulse response of the bi-proper system (scipy leaves the delta out)', imp([1, 3, 3], [1, 3, 2]), np.exp(-tt) - np.exp(-2 * tt), 1e-4)
checkv('Ex 7: (2s + 3)/((s + 1)^2 + 4)  ->  e^{-t}(2 cos 2t + 0.5 sin 2t)', imp([2, 3], [1, 2, 5]), np.exp(-tt) * (2 * np.cos(2 * tt) + 0.5 * np.sin(2 * tt)), 1e-4)
# P1, P2:  X = (3s + 5)/((s + 1)^2 (s + 2))
XP = lambda s: (3 * s + 5) / ((s + 1) ** 2 * (s + 2))
xP1 = imp([3, 5], np.polymul(np.polymul([1, 1], [1, 1]), [1, 2]))
checkv('P1: X = (3s + 5)/((s + 1)^2 (s + 2)), ROC Re s > -1: x(t) = e^{-t} + 2 t e^{-t} - e^{-2t}', xP1, np.exp(-tt) + 2 * tt * np.exp(-tt) - np.exp(-2 * tt), 1e-4)
check('   x(0+) = 0 (IVT: s X(s) -> 0 as s -> infinity, the numerator has degree 1 and the denominator 3)', xP1[0], 0.0, 1e-6)
xP2 = lambda t: np.where(t < 0, -(np.exp(np.minimum(-t, 60)) + 2 * t * np.exp(np.minimum(-t, 60))), 0.0) + np.where(t >= 0, -np.exp(-2 * np.maximum(t, 0)), 0.0)
sP2 = -1.5 + 0.4j
checkv('P2: the same X, ROC -2 < Re s < -1: x = -(e^{-t} + 2t e^{-t})u(-t) - e^{-2t}u(t)  (tested at s = -1.5 + 0.4j)', L_bil(xP2, sP2), XP(sP2), 2e-4)
checkt('   and that is a different signal from the causal one of P1 (x(1): -0.135 against 0.968)', abs(xP2(np.array([1.0]))[0] - (-np.exp(-2))) < 1e-12 and abs(xP1[100] - 0.968) < 1e-3)

# ================================================================================ 5. initial and final value theorems
print('--- 5. initial and final value theorems')
# X = (4s + 3)/(s(s + 2)) = 1.5/s + 2.5/(s + 2)
check('IVT: x(0+) = lim s X(s) for X = (4s+3)/(s(s+2))  (s = 1e9)', 1e9 * (4e9 + 3) / (1e9 * (1e9 + 2)), 4.0, 1e-6)
ya = stp([4, 3], [1, 2])
checkv('   x(t) = 1.5 + 2.5 e^{-2t}  (step response of (4s + 3)/(s + 2))', ya, 1.5 + 2.5 * np.exp(-2 * tt), 1e-4)
check('   x(inf) = lim_{s->0} s X(s) = 3/2  (s = 1e-9)', 1e-9 * (4e-9 + 3) / (1e-9 * (1e-9 + 2)), 1.5, 1e-6)
checkv('FVT: X = (s+3)/(s(s+1)(s+2)): x(t) = 1.5 - 2 e^{-t} + 0.5 e^{-2t}', stp([1, 3], np.polymul([1, 1], [1, 2])), 1.5 - 2 * np.exp(-tt) + 0.5 * np.exp(-2 * tt), 1e-4)
check('   limit of s X(s) as s -> 0 (s = 1e-9) = 3/2', 1e-9 * (1e-9 + 3) / (1e-9 * (1e-9 + 1) * (1e-9 + 2)), 1.5, 1e-6)
# not strictly proper: impulse at the origin
sbig = 1e6
check('IVT needs a strictly proper X: for (s^2 + 3s + 3)/((s+1)(s+2)) the product s X(s) grows like s (s X(s)/s at s = 1e6 is 1) because of the delta(t) term',
      (sbig ** 2 + 3 * sbig + 3) / ((sbig + 1) * (sbig + 2)), 1.0, 1e-5)
check('   the regular part 1/((s + 1)(s + 2)) has x(0+) = lim s X = 0', sbig / ((sbig + 1) * (sbig + 2)), 0.0, 1e-5)
# cases where the FVT fails
tl = np.linspace(0, 60, 60001)
checkt('FVT fails for sin t: s X(s) = s/(s^2 + 1) -> 0 as s -> 0 (1e-9), but sin t has no limit: over 40 <= t <= 60 it still swings between -1 and 1',
       abs(1e-9 / (1e-18 + 1)) < 1e-6 and np.sin(tl[tl >= 40]).max() > 0.999 and np.sin(tl[tl >= 40]).min() < -0.999)
checkt('FVT fails for e^{t}: s X(s) = s/(s - 1) -> 0 but e^t grows (e^10 = 22026)', abs(1e-9 / (1e-9 - 1)) < 1e-6 and np.exp(10.0) > 2e4)
checkt('FVT fails for the ramp t u(t): s X(s) = 1/s -> infinity (1e9 at s = 1e-9): the final value is not finite', 1e-9 * (1 / 1e-9 ** 2) > 1e8)
# P3(b)  X = (s + 3)/((s + 1)(s^2 + 4))
den3 = np.polymul([1, 1], [1, 0, 4])
x3 = imp([1, 3], den3, T=tl)
amp3 = 2 * abs((2j + 3) / ((2j + 1) * 4j))
check('P3(b): X = (s + 3)/((s + 1)(s^2 + 4)) has poles at +-2j: x(t) keeps oscillating with amplitude 2|r| = 0.806 (max |x| over 40 < t < 60)', np.max(np.abs(x3[tl >= 40])), amp3, 2e-3)
check('   yet s X(s) = s(s + 3)/((s + 1)(s^2 + 4)) -> 0 as s -> 0, which would wrongly suggest x(inf) = 0', 1e-9 * (1e-9 + 3) / ((1e-9 + 1) * (1e-18 + 4)), 0.0, 1e-6)
# P3(a)  X = (2s + 1)/(s(s + 2))
checkv('P3(a): X = (2s + 1)/(s(s + 2)): x(t) = 0.5 + 1.5 e^{-2t}, x(0+) = 2, x(inf) = 1/2', stp([2, 1], [1, 2]), 0.5 + 1.5 * np.exp(-2 * tt), 1e-4)

# ================================================================================ 6. the 2019 Q5 system
print('--- 6. 2019 Q5: unit-step response of G(s) = (3 - s)/((s + 1)(s + 3))')
Gnum, Gden = [-1, 3], np.polymul([1, 1], [1, 3])
Ggrid0 = (3 - 0.0) / ((0.0 + 1) * (0.0 + 3))
tstep = np.linspace(0, 10, 200001)
ystep = stp(Gnum, Gden, T=tstep)
yA = 1 - 2 * np.exp(-tstep) + np.exp(-3 * tstep)
checkv('the unit-step response is 1 - 2e^{-t} + e^{-3t}   (partial fractions of G(s)/s)', ystep, yA, 1e-5)
rG, pG, kG = signal.residue(np.array([-1, 3]), np.polymul(np.polymul([1, 0], [1, 1]), [1, 3]))
print('    residues of Y(s) = G(s)/s at the poles', np.round(pG, 6), ':', np.round(rG, 6))
checkv('   residues: 1 at s = 0, -2 at s = -1, 1 at s = -3', sorted(np.real(rG)), sorted([1.0, -2.0, 1.0]), 1e-9)
check('   the steady-state (forced, particular) part is G(0) u(t) = u(t), with G(0) = 3/3', Ggrid0, 1.0, 1e-12)
check('   and the response has indeed settled there: y(10) = 1 - 2e^{-10} + e^{-30} = 0.99991', ystep[-1], 1.0, 1.5e-4)
check('   the whole zero-state response is 1 - 2e^{-t} + e^{-3t} (option A): y(0) = 0', yA[0], 0.0, 1e-12)
checkt('   option (B) 2u - 2e^{-t}u + e^{-3t}u starts at 1 and ends at 2: it is not the response', abs((2 - 2 + 1) - yA[0]) > 0.5 and abs(2 - ystep[-1]) > 0.5)
checkt('   option (C) 2u(t) is not the response or its steady-state part (the step response never reaches 2)', np.max(np.abs(2.0 - ystep)) > 0.9)
imin = np.argmin(ystep)
check('   the right-half-plane zero at s = 3 makes the response start the wrong way: minimum at t = ln(1.5)/2', tstep[imin], np.log(1.5) / 2, 1e-3)
check('   ... with value 1 - 2 e^{-t*} + e^{-3t*}', ystep[imin], -0.0887, 1e-4)
check("   initial slope y'(0+) = 2 - 3 = -1", (yA[1] - yA[0]) / (tstep[1] - tstep[0]), -1.0, 1e-3)
Ggrid = lambda s: (3 - s) / ((s + 1) * (s + 3))
sg_ = np.array([0.3 + 1j, 2 - 3j, 1j * 5])
checkv('G = [1/(s + 1)] x [(3 - s)/(3 + s)]: a minimum-phase part times an all-pass', Ggrid(sg_), (1 / (sg_ + 1)) * ((3 - sg_) / (3 + sg_)), 1e-12)
ymin = stp([1], [1, 1], T=tstep)
checkt('   the minimum-phase partner 1/(s + 1) has the step response 1 - e^{-t}: it never goes negative (min = 0 at t = 0)', ymin.min() >= -1e-12 and abs(ymin[-1] - 1) < 1e-4)

# ================================================================================ 7. causality, stability and the ROC
print('--- 7. causality and stability from the ROC: H(s) = 1/((s + 1)(s - 2))')
H = lambda s: 1 / ((s + 1) * (s - 2))
h1 = lambda t: (np.exp(2 * t) - np.exp(-t)) / 3 * (t >= 0)                       # ROC Re s > 2
h2 = lambda t: -np.exp(-t) / 3 * (t >= 0) - np.exp(2 * t) / 3 * (t < 0)          # ROC -1 < Re s < 2
h3 = lambda t: (np.exp(-t) - np.exp(2 * t)) / 3 * (t < 0)                        # ROC Re s < -1
checkv('ROC Re s > 2: h = (e^{2t} - e^{-t})u(t)/3 (causal); transform at s = 3', L_bil(h1, 3.0, -5, 25, 3_000_001), H(3.0), 1e-5)
checkv('ROC -1 < Re s < 2: h = -e^{-t}u(t)/3 - e^{2t}u(-t)/3 (two-sided); transform at s = 0', L_bil(h2, 0.0, -30, 30, 3_000_001), H(0.0), 1e-5)
checkv('ROC Re s < -1: h = (e^{-t} - e^{2t})u(-t)/3 (anti-causal); transform at s = -2', L_bil(h3, -2.0, -30, 5, 3_000_001), H(-2.0), 1e-5)
tabs = np.linspace(-40, 40, 400001)
for nm, hh in (('h1', h1), ('h2', h2), ('h3', h3)):
    print(f'    int |{nm}| over [-40, 40] = {np.trapezoid(np.abs(hh(tabs)), tabs):.4g}')
checkt('only the two-sided h2 is absolutely integrable (stable); h1 and h3 blow up (the j-omega axis is outside their ROCs)',
       np.trapezoid(np.abs(h2(tabs)), tabs) < 1.0 and np.trapezoid(np.abs(h1(tabs)), tabs) > 1e10 and np.trapezoid(np.abs(h3(tabs)), tabs) > 1e10)
check('   the stable choice has int |h2| = 1/3 + 1/6 = 1/2', np.trapezoid(np.abs(h2(tabs)), tabs), 0.5, 1e-3)
checkv('   a stable h2 has a frequency response: H(j1) = 1/((1 + j)(j - 2)) from the integral of h2 e^{-jt}', L_bil(h2, 1j, -30, 30, 3_000_001), H(1j), 1e-5)
# the pole table
print('    pole table: impulse responses computed by scipy')
tp = np.linspace(0, 40, 40001)
cases = [('p = -1', [1], [1, 1]), ('p = 0', [1], [1, 0]), ('p = +1', [1], [1, -1]), ('p = -0.3 +- 2j', [2], [1, 0.6, 4.09]),
         ('p = +-2j', [2], [1, 0, 4]), ('p = +0.3 +- 2j', [2], [1, -0.6, 4.09]), ('p = 0 (double)', [1], [1, 0, 0]),
         ('p = +-2j (double)', [1], np.polymul([1, 0, 4], [1, 0, 4]))]
hp = {nm: imp(n_, d_, T=tp) for nm, n_, d_ in cases}
checkt('p = -1: h = e^{-t} decays (h(40) < 1e-12)', abs(hp['p = -1'][-1]) < 1e-12 and abs(hp['p = -1'][0] - 1) < 1e-3)
checkv('p = 0: h = u(t), the integrator (constant 1)', hp['p = 0'][-1], 1.0, 1e-6)
check('p = +1: h = e^{t} grows (h(10) = e^10)', hp['p = +1'][10000], np.exp(10.0), 1.0)
checkv('p = -0.3 +- 2j: h = e^{-0.3t} sin 2t decays', hp['p = -0.3 +- 2j'], np.exp(-0.3 * tp) * np.sin(2 * tp), 1e-4)
checkv('p = +-2j: h = sin 2t, a sustained oscillation of constant amplitude', hp['p = +-2j'], np.sin(2 * tp), 1e-4)
checkv('p = +0.3 +- 2j: h = e^{0.3t} sin 2t grows', hp['p = +0.3 +- 2j'][:20001] / np.exp(0.3 * tp[:20001]), np.sin(2 * tp[:20001]), 1e-3)
checkv('p = 0 (double): h = t u(t) grows linearly', hp['p = 0 (double)'], tp, 1e-5)
checkt('p = +-2j (double): h = (sin 2t - 2t cos 2t)/16 grows like t/8 (amplitude at t = 40 is 5)',
       abs(np.max(np.abs(hp['p = +-2j (double)'][39000:])) - 5.0) < 0.3 and np.allclose(hp['p = +-2j (double)'], (np.sin(2 * tp) - 2 * tp * np.cos(2 * tp)) / 16, atol=1e-4))
# BIBO instability of marginal systems
tt2 = np.linspace(0, 60, 6001)
_, yosc, _ = signal.lsim(([1], [1, 0, 4]), np.sin(2 * tt2), tt2)
check('H = 1/(s^2 + 4), bounded input sin 2t: |y| grows like t/4 (y = (sin 2t - 2t cos 2t)/8): peak over 60 s', np.max(np.abs(yosc)), 15.0, 0.6)
_, yint, _ = signal.lsim(([1], [1, 0]), np.ones_like(tt2), tt2)
check('H = 1/s with a bounded input u(t): y = t grows without bound (y(60))', yint[-1], 60.0, 1e-6)
# differential equation -> H(s):   y'' + 5y' + 6y = x' + 4x
imp8 = imp([1, 4], [1, 5, 6])
checkv("Ex 8: y'' + 5y' + 6y = x' + 4x gives H = (s + 4)/((s + 2)(s + 3)), h(t) = 2 e^{-2t} - e^{-3t}", imp8, 2 * np.exp(-2 * tt) - np.exp(-3 * tt), 1e-4)
check('   DC gain H(0) = 4/6', 4 / 6, 0.6667, 1e-4)
# initial conditions: y'' + 3y' + 2y = u(t), y(0-) = 1, y'(0-) = 0
sol = integrate.solve_ivp(lambda t, y: [y[1], 1.0 - 3 * y[1] - 2 * y[0]], [0, 8], [1.0, 0.0], t_eval=np.linspace(0, 8, 801), rtol=1e-10, atol=1e-12)
te = sol.t
checkv("Ex 9: y'' + 3y' + 2y = u(t), y(0-) = 1, y'(0-) = 0:  y(t) = 1/2 + e^{-t} - e^{-2t}/2", sol.y[0], 0.5 + np.exp(-te) - 0.5 * np.exp(-2 * te), 1e-7)
checkv('   = zero-state 1/2 - e^{-t} + e^{-2t}/2 plus zero-input 2e^{-t} - e^{-2t}', (0.5 - np.exp(-te) + 0.5 * np.exp(-2 * te)) + (2 * np.exp(-te) - np.exp(-2 * te)), sol.y[0], 1e-7)
sol0 = integrate.solve_ivp(lambda t, y: [y[1], 1.0 - 3 * y[1] - 2 * y[0]], [0, 8], [0.0, 0.0], t_eval=te, rtol=1e-10, atol=1e-12)
checkv('   the zero-state part from a simulation with zero initial conditions', sol0.y[0], 0.5 - np.exp(-te) + 0.5 * np.exp(-2 * te), 1e-7)

# ================================================================================ 8. frequency response
print('--- 8. frequency response: 2020 Q49')
Gq = lambda s, a: 1 / ((s + 1) * (s + a))
amp = lambda a: 5 * abs(Gq(3j, a)) - 1 / np.sqrt(10)
a_sol = optimize.brentq(amp, 0.1, 50)
check('2020 Q49: 5 |G(j3)| = 1/sqrt(10) gives a', a_sol, 4.0, 1e-9)
check('   |G(j3)| = 1/(sqrt(10) sqrt(9 + a^2)) = 1/(5 sqrt(10)) at a = 4', abs(Gq(3j, 4.0)), 1 / (5 * np.sqrt(10)), 1e-12)
check('   the phase -arctan 3 - arctan(3/a) = -1.8925 rad (printed: -1.892): a second, independent condition', np.angle(Gq(3j, a_sol)), -1.892, 1e-3)
key_in('   from the printed (rounded) phase alone: a = 3/tan(1.892 - arctan 3) = 4.005', 3 / np.tan(1.892 - np.arctan(3.0)), 3.95, 4.05)
key_in('   2020 Q49: a', a_sol, 3.95, 4.05)
tsim = np.linspace(0, 60, 60001)
_, ysim, _ = signal.lsim(([1], np.polymul([1, 1], [1, 4])), 5 * np.cos(3 * tsim), tsim)
late = tsim > 40
A_ = np.vstack([np.cos(3 * tsim[late]), np.sin(3 * tsim[late])]).T
cc, *_ = np.linalg.lstsq(A_, ysim[late], rcond=None)
amp_sim, ph_sim = np.hypot(*cc), np.arctan2(-cc[1], cc[0])
check('   simulation of the ODE with input 5 cos 3t: steady-state amplitude 1/sqrt(10)', amp_sim, 1 / np.sqrt(10), 1e-5)
check('   ... and phase -1.8925', ph_sim, -1.8925, 1e-3)
wrongs = {a: (5 * abs(Gq(3j, a)), np.angle(Gq(3j, a))) for a in (1.0, 2.0, 3.0, 5.0)}
checkt('   other values of a do not fit the printed output: ' + ', '.join(f'a = {a:g}: amplitude {v[0]:.3f}, phase {v[1]:.3f}' for a, v in wrongs.items()), all(abs(v[0] - 1 / np.sqrt(10)) > 0.01 for v in wrongs.values()))
# notch filter: a zero on the j-omega axis blocks that frequency
Hn = lambda s: (s ** 2 + 9) / (s ** 2 + 3 * s + 9)
x23 = np.cos(2 * tsim) + np.cos(3 * tsim)
_, y23, _ = signal.lsim(([1, 0, 9], [1, 3, 9]), x23, tsim)
B_ = np.vstack([np.cos(2 * tsim[late]), np.sin(2 * tsim[late]), np.cos(3 * tsim[late]), np.sin(3 * tsim[late])]).T
c4, *_ = np.linalg.lstsq(B_, y23[late], rcond=None)
check('notch H = (s^2 + 9)/(s^2 + 3s + 9): H(j3) = 0 exactly', abs(Hn(3j)), 0.0, 1e-12)
check('   steady-state amplitude of the 3 rad/s component of cos 2t + cos 3t (simulation)', np.hypot(c4[2], c4[3]), 0.0, 1e-5)
check('   amplitude of the 2 rad/s component = |H(j2)| = 5/sqrt(61)', np.hypot(c4[0], c4[1]), 5 / np.sqrt(61), 1e-5)
check('   its phase -arctan(6/5) = -50.19 degrees', np.degrees(np.arctan2(-c4[1], c4[0])), -50.19, 0.01)
yA17 = 0.64 * np.cos(2 * tsim[late] - np.radians(50.2))
yB17 = x23[late]
yC17 = yA17 + np.cos(3 * tsim[late])
yD17 = 0.64 * np.cos(2 * tsim[late] + np.radians(50.2))
rms = lambda z: np.sqrt(np.mean((z - y23[late]) ** 2))
check('Q17: option (A) 0.64 cos(2t - 50.2 deg) matches the simulated output (rms error)', rms(yA17), 0.0, 2e-3)
checkt('   options (B), (C), (D) do not: rms errors ' + ', '.join(f'{rms(z):.2f}' for z in (yB17, yC17, yD17)), all(rms(z) > 0.3 for z in (yB17, yC17, yD17)))
# first-order low-pass  P5
Hp5 = 10 / (1j * 10 + 10)
check('P5: H = 10/(s + 10), input 3 sin 10t: output amplitude 3 |H(j10)| = 3/sqrt(2)', 3 * abs(Hp5), 2.1213, 1e-4)
check('   phase -45 degrees', np.degrees(np.angle(Hp5)), -45.0, 1e-9)
check('Q16: H = 20/(s + 5), input 2 cos 5t: amplitude 2|H(j5)|', 2 * abs(20 / (5j + 5)), 5.657, 1e-3)
# pole-zero geometry
Hg = lambda s: 2 * (s + 1) / ((s + 2) * (s + 5))
wv = 3.0
geom = 2 * abs(1j * wv + 1) / (abs(1j * wv + 2) * abs(1j * wv + 5))
check('pole-zero geometry: |H(jw)| = K prod|jw - z| / prod|jw - p|   (H = 2(s+1)/((s+2)(s+5)), w = 3)', geom, abs(Hg(1j * wv)), 1e-12)
ang = np.arctan2(wv, 1) - np.arctan2(wv, 2) - np.arctan2(wv, 5)
check('   and the phase is the sum of the angles of the vectors: angle(jw + 1) - angle(jw + 2) - angle(jw + 5)', ang, np.angle(Hg(1j * wv)), 1e-12)
Hdiff = lambda s: s
check('an ideal differentiator H = s: |H(jw)| = w and the phase is +90 degrees (w = 5)', abs(Hdiff(5j)), 5.0, 1e-12)
check('   phase', np.degrees(np.angle(Hdiff(5j))), 90.0, 1e-9)

# ================================================================================ 9. phase, minimum phase, all-pass, group delay
print('--- 9. phase and group delay')
wgrid = np.linspace(0.05, 20, 4000)
for a in (1.0, 2.0, 5.0):
    Hap_ = (a - 1j * wgrid) / (a + 1j * wgrid)
    checkt(f'all-pass (a - s)/(a + s), a = {a:g}: |H(jw)| = 1 for all w', np.max(np.abs(np.abs(Hap_) - 1)) < 1e-12)
a = 2.0
Hap = lambda w_: (a - 1j * w_) / (a + 1j * w_)
wt = np.array([0.5, 1.0, 2.0, 4.0])
checkv('   phase = -2 arctan(w/a)', np.angle(Hap(wt)), -2 * np.arctan(wt / a), 1e-12)
dw = 1e-6
tau = -(np.angle(Hap(wt + dw)) - np.angle(Hap(wt - dw))) / (2 * dw)
checkv('   group delay -d(phase)/dw = 2a/(a^2 + w^2)', tau, 2 * a / (a ** 2 + wt ** 2), 1e-6)
check('   at w = 2 (a = 2): group delay 0.5 s  (Q18, P6)', 2 * a / (a ** 2 + 4.0), 0.5, 1e-12)
check('   phase delay -phase/w = 2 arctan(w/a)/w at w = 2: pi/4 = 0.785 s  (not equal to the group delay)', 2 * np.arctan(2.0 / a) / 2.0, pi / 4, 1e-12)
check('   at w = a the phase is -90 degrees: H(ja) = (1 - j)/(1 + j) = -j', np.degrees(np.angle((a - 1j * a) / (a + 1j * a))), -90.0, 1e-9)
check('   and the phase delay (pi/2)/a is pi/2 times the group delay 1/a   (Q20 D)', (pi / 2 / a) / (1 / a), pi / 2, 1e-12)
# envelope / carrier experiment: a narrow-band Gaussian pulse through the all-pass
Nf, dt = 2 ** 17, 0.05
tg = (np.arange(Nf) - Nf // 2) * dt
sig = 15.0
om = 2 * pi * np.fft.fftfreq(Nf, dt)


def centroid(z_):
    e2 = np.abs(signal.hilbert(z_)) ** 2
    return np.sum(tg * e2) / np.sum(e2)


def through(Hf, w0):
    xin = np.exp(-tg ** 2 / (2 * sig ** 2)) * np.cos(w0 * tg)
    yout = np.fft.ifft(np.fft.fft(xin) * Hf(om)).real
    zx, zy = signal.hilbert(xin), signal.hilbert(yout)
    mid = np.abs(tg) < 10
    carrier = np.angle(np.sum(zy[mid] * np.conj(zx[mid])))
    return centroid(yout) - centroid(xin), carrier


d_env, d_car = through(lambda o: (a - 1j * o) / (a + 1j * o), 2.0)
check('narrow-band pulse (carrier 2 rad/s) through the all-pass (2 - s)/(2 + s): the ENVELOPE is delayed by the group delay 0.5 s', d_env, 0.5, 5e-3)
check('   while the CARRIER is shifted by the phase -pi/2, i.e. delayed by the phase delay 0.785 s', d_car, -pi / 2, 5e-3)
d_env1, d_car1 = through(lambda o: 1 / (1 + 1j * o), 1.0)
Hlp = lambda w_: 1 / (1 + 1j * w_)
tau_g = -(np.angle(Hlp(1 + dw)) - np.angle(Hlp(1 - dw))) / (2 * dw)
check('first-order low-pass H = 1/(1 + jw) at w = 1: group delay 1/(1 + w^2)', tau_g, 0.5, 1e-6)
check('   phase delay -angle(H)/w = arctan(1) (not the same)', -np.angle(Hlp(1.0)), pi / 4, 1e-12)
check('   envelope delay of a narrow-band pulse with carrier 1 rad/s through 1/(1 + s)', d_env1, 0.5, 5e-3)
check('   carrier phase shift -pi/4', d_car1, -pi / 4, 5e-3)
# group delay of a general rational H from its poles and zeros: LHP pole -a: +a/(a^2+w^2); LHP zero -b: -b/(b^2+w^2); RHP zero +b: +b/(b^2+w^2)
Hgd = lambda w_: 2 * (1j * w_ + 1) / ((1j * w_ + 2) * (1j * w_ + 5))
w3 = 3.0
tau_num = -(np.angle(Hgd(w3 + dw)) - np.angle(Hgd(w3 - dw))) / (2 * dw)
check('group delay of H = 2(s + 1)/((s + 2)(s + 5)) at w = 3 from the pole/zero terms: -1/(1 + 9) + 2/(4 + 9) + 5/(25 + 9)', tau_num, -1 / 10 + 2 / 13 + 5 / 34, 1e-6)
check('   a left-half-plane zero contributes NEGATIVE group delay: H = s + 2 at w = 1 has -2/(4 + 1)', -(np.angle((1j * (1 + dw) + 2)) - np.angle((1j * (1 - dw) + 2))) / (2 * dw), -2 / 5, 1e-6)
# group delays add in a cascade
Hc = lambda w_: Hlp(w_) * Hap(w_)
wq1 = 1.0
tau_c = -(np.angle(Hc(wq1 + dw)) - np.angle(Hc(wq1 - dw))) / (2 * dw)
check('cascade of 1/(1 + s) and (2 - s)/(2 + s): group delays add: 1/(1 + w^2) + 4/(4 + w^2) at w = 1', tau_c, 1 / 2 + 4 / 5, 1e-6)
# the pure delay e^{-sT}
Hd = lambda w_: np.exp(-1j * w_ * 0.7)
check('a pure delay e^{-sT}, T = 0.7: |H| = 1, phase -wT; phase delay and group delay are both T (w = 3)', -np.angle(Hd(3.0)) / 3.0, 0.7, 1e-12)
check('   group delay', -(np.angle(Hd(3.0 + dw)) - np.angle(Hd(3.0 - dw))) / (2 * dw), 0.7, 1e-6)
# non-minimum phase: same magnitude, more phase lag
Gfull = lambda s: (3 - s) / ((s + 1) * (s + 3))
Gmin = lambda s: 1 / (s + 1)
wq = np.array([0.3, 1.0, 3.0, 10.0])
checkv('G = (3 - s)/((s+1)(s+3)) and the minimum-phase 1/(s + 1) have the same magnitude', np.abs(Gfull(1j * wq)), np.abs(Gmin(1j * wq)), 1e-12)
checkv('   the phase of G is the minimum-phase phase plus the all-pass phase -2 arctan(w/3) (compared as e^{j phase}, so that the wrap at -pi does not matter)', np.exp(1j * np.angle(Gfull(1j * wq))), np.exp(1j * (-np.arctan(wq) - 2 * np.arctan(wq / 3))), 1e-12)
check('   at w = 10 the lag of G is -arctan 10 - 2 arctan(10/3) = -4.03 rad = -231 degrees (beyond -180), against -84 degrees for 1/(s + 1)', np.degrees(-np.arctan(10.0) - 2 * np.arctan(10 / 3)), -230.9, 0.1)
check('   at w = 3 the extra lag is pi/2', -2 * np.arctan(1.0), -pi / 2, 1e-12)
tg_full = -(np.angle(Gfull(1j * (wq + dw))) - np.angle(Gfull(1j * (wq - dw)))) / (2 * dw)
tg_min = -(np.angle(Gmin(1j * (wq + dw))) - np.angle(Gmin(1j * (wq - dw)))) / (2 * dw)
checkt('   and more group delay at every frequency (non-minimum phase has the larger group delay): ' + ', '.join(f'{x:.3f} > {y:.3f}' for x, y in zip(tg_full, tg_min)), np.all(tg_full > tg_min))
checkv('   the group delay difference is the all-pass term 2*3/(9 + w^2)', tg_full - tg_min, 6 / (9 + wq ** 2), 1e-5)
# step response of the all-pass (2 - s)/(2 + s)
yap = stp([-1, 2], [1, 2])
checkv('P6: step response of (2 - s)/(2 + s) is 1 - 2 e^{-2t}  (starts at -1, ends at +1)', yap, 1 - 2 * np.exp(-2 * tt), 1e-4)
check('   y(0+) = H(infinity) = -1', yap[0], -1.0, 1e-3)

# ================================================================================ 10. the other past-year questions of the day
print('--- 10. other questions that use the Laplace transform')
opts = {'A': np.exp(-2 * s13) / (s13 ** 2 * (s13 - 2)), 'B': np.exp(-2 * (s13 - 2)) / s13 ** 3, 'C': s13 * np.exp(-2 * s13) / (s13 - 2) ** 2}
L13 = L_num(lambda t: (t - 2) ** 2 / 2 * (t >= 2), s13, T=60.0).real
checkt('2026 Q13 (Day 8): options A, B, C give ' + ', '.join(f'{k}: {v:.4f}' for k, v in opts.items()) + f' against the true {L13:.4f} (option D)', all(abs(v - L13) > 0.01 for v in opts.values()) and abs(np.exp(-2 * s13) / s13 ** 3 - L13) < 1e-5)
print('    2022 Q23 (Day 10): a flat magnitude is not a pure delay: the phase must be linear as well')
print('    2019 Q5: key "D OR A" (the scanned official key lists both)')

# ================================================================================ 11. practice answers
print('--- 11. practice answers')
print('    P1, P2, P3: checked in sections 4 and 5')
solP4 = integrate.solve_ivp(lambda t, y: [y[1], 6.0 - 4 * y[1] - 3 * y[0]], [0, 10], [2.0, 0.0], t_eval=np.linspace(0, 10, 1001), rtol=1e-11, atol=1e-13)
check("P4: y'' + 4y' + 3y = 6u(t), y(0-) = 2, y'(0-) = 0: y stays exactly at 2 (max deviation over 10 s)", np.max(np.abs(solP4.y[0] - 2.0)), 0.0, 1e-8)
check('   Y(s) = [2(s + 4) + 6/s]/((s + 1)(s + 3)) = 2/s (after cancelling (s + 1)(s + 3)): at s = 1.7', (2 * (1.7 + 4) + 6 / 1.7) / ((1.7 + 1) * (1.7 + 3)), 2 / 1.7, 1e-12)
print('    P5, P6: checked in sections 8 and 9')

# ================================================================================ 12. the 20 conceptual questions
print('--- 12. conceptual questions')
check('Q1: X(1) = 3/(1 + 1) + 2/(1 + 4)', 3 / 2 + 2 / 5, 1.9, 1e-12)
checkv('   (numerical integration)', L_num(lambda t: 3 * np.exp(-t) + 2 * np.exp(-4 * t), 1.0, T=60.0), 1.9, 1e-4)
# Q2: right-sided, X = 1/((s + 1)(s - 2)(s + 3))
r2, p2, _ = signal.residue([1], np.polymul(np.polymul([1, 1], [1, -2]), [1, 3]))
x2 = lambda t: sum(ri * np.exp(pi_ * np.maximum(t, 0)) for ri, pi_ in zip(r2, p2)).real * (t >= 0)
s2 = 3.0 + 0.5j
checkv('Q2: right-sided, poles -1, 2, -3: the ROC is Re s > 2; the signal is (-e^{-t}/6 + e^{2t}/15 + e^{-3t}/10)u(t): transform at s = 3 + 0.5j', L_num(x2, s2, T=60.0), 1 / ((s2 + 1) * (s2 - 2) * (s2 + 3)), 2e-5)
check('   it grows like e^{2t}/15 (x(10) = 3.2e7): not absolutely integrable, so no Fourier transform by setting s = jw (options A is wrong)', float(x2(np.array([10.0]))[0]), np.exp(20.0) / 15 - np.exp(-10.0) / 6 + np.exp(-30.0) / 10, 1.0)
checkt('   the integral does not converge at Re s = 0 (the j-omega axis) or Re s = 1: int_0^20 |x| e^{-st} is above 1e10', abs(L_num(x2, 0.0, T=20.0, n=400001)) > 1e10 and abs(L_num(x2, 1.0, T=20.0, n=400001)) > 1e5)
# Q3
checkt('Q3 (A): no pole in the ROC: e^{-t}u(t) at its pole s = -1 is int 1 dt = T (diverges)', abs(L_num(lambda t: np.exp(-t), -1.0, T=40.0, n=400001) - 40.0) < 1e-6)
checkt('   (B): a finite-duration signal converges for every s (the rectangle at s = -5 and the half-sine at s = -3, sections 2 and 3)', abs(L_num(rect01, -5.0, T=1.0, n=400001) - (np.exp(5) - 1) / 5) < 1e-3 and abs(L_num(hsine, -3.0, T=1.0, n=800001) - Xe3(-3.0)) < 2e-5)
checkt('   (C): a right-sided signal converges on a right half-plane: e^{-t}u(t) at s = 0 (yes) and at s = -1.5 (no)', abs(L_num(lambda t: np.exp(-t), 0.0) - 1.0) < 1e-4 and L_num(lambda t: np.exp(-t), -1.5, T=40.0, n=400001) > 1e8)
checkt('   (D) is false: the two-sided e^{-|t|} has a strip, -1 < Re s < 1, not a right half-plane (section 2)', abs(L_bil(lambda t: np.exp(-np.abs(t)), 0.0) - 2.0) < 1e-4 and L_bil(lambda t: np.exp(-np.abs(t)), 1.5, -30.0, 0.0, 600001) > 1e6)
# Q4
checkv('Q4: -e^{-2t}u(-t): the bilateral integral at s = -3 is -1 = 1/(s + 2) (option A: 1/(s + 2), Re s < -2)', L_bil(lambda t: -np.exp(-2 * t) * (t < 0), -3.0), 1 / (-3.0 + 2), 1e-4)
checkt('   (B) 1/(s + 2) for Re s > -2 is e^{-2t}u(t): at s = 0 it gives 1/2 from the right-sided integral; (C) -1/(s + 2) would give +1; (D) 1/(s - 2) would give -0.2',
       abs(L_num(lambda t: np.exp(-2 * t), 0.0) - 0.5) < 1e-4 and abs(-1 / (-3.0 + 2) - 1.0) < 1e-12 and abs(1 / (-3.0 - 2) + 0.2) < 1e-12)
checkt('Q5: number of different signals with X = 1/((s + 1)(s + 2)(s^2 + 2s + 5)): 3 (section 2)', n_rocs(p_) == 3)
check('Q6: y\' + 2y = 0, y(0-) = 3: y(1) = 3 e^{-2}', 3 * np.exp(-2), 0.4060, 1e-4)
checkv('   (ODE solution)', integrate.solve_ivp(lambda t, y: [-2 * y[0]], [0, 1], [3.0], rtol=1e-11, atol=1e-13).y[0][-1], 3 * np.exp(-2), 1e-8)
checkv('Q7: L{t e^{-2t}u(t)} = 1/(s + 2)^2 (option A)', L_num(lambda t: t * np.exp(-2 * t), sp_), 1 / (sp_ + 2) ** 2, 2e-5)
for nm, f in (('B', 1 / (sp_ - 2) ** 2), ('C', 1 / (sp_ + 2)), ('D', 2 / (sp_ + 2) ** 3)):
    checkt(f'   option ({nm}) is not the transform', abs(f - 1 / (sp_ + 2) ** 2) > 1e-3)
check('Q8: x(0+) = lim s X(s), X = (4s + 3)/(s(s + 2)): the step response of (4s + 3)/(s + 2) starts at', ya[0], 4.0, 1e-3)
check('Q9: x(inf) = lim_{s->0} s X(s) = 3/(1 * 2) for X = (s + 3)/(s(s + 1)(s + 2))', 3 / (1 * 2), 1.5, 1e-12)
check('Q10: (C) 1/(s(s + 2)) -> x(t) = (1 - e^{-2t})/2 -> 1/2 = lim s X(s) = lim 1/(s + 2)', stp([1], [1, 2], T=np.array([0.0, 40.0]))[-1], 0.5, 1e-9)
checkt('   (A) 1/(s^2 + 1) = sin t and (B) 1/(s - 1) = e^t and (D) 1/s^2 = t have no finite final value; only (C) has', np.sin(tl[tl >= 40]).min() < -0.99 and np.exp(10.0) > 2e4)
check('Q11: (e^{-t}u * e^{-2t}u)(1) = e^{-1} - e^{-2}', conv, 0.2325, 1e-4)
checkt('Q12: (A), (B), (C) are verified in section 3; (D) is false because L{t x} = -dX/ds (section 3)', abs(L_num(lambda t: t * xd(t), sp_) + dX) < 2e-5)
checkt('Q13: H = 1/((s+1)(s-2)), ROC -1 < Re s < 2: the two-sided h2 is stable and not causal (it is nonzero for t < 0) (section 7)', np.trapezoid(np.abs(h2(tabs)), tabs) < 1.0 and abs(h2(np.array([-1.0]))[0]) > 0.01)
check('Q14: h(0.5) = 2 e^{-1} - e^{-1.5}', 2 * np.exp(-1) - np.exp(-1.5), 0.5127, 1e-4)
checkv('   (impulse response of (s + 4)/((s + 2)(s + 3)) at t = 0.5)', signal.impulse(([1, 4], [1, 5, 6]), T=np.array([0.0, 0.5]))[1][-1], 2 * np.exp(-1) - np.exp(-1.5), 1e-4)
stable1 = np.trapezoid(np.abs((np.exp(-tabs) - np.exp(-3 * tabs)) / 2 * (tabs >= 0)), tabs)
check('Q15 (A): causal H = 1/((s+1)(s+3)) (poles in the LHP) is stable: int |h| = int (e^{-t} - e^{-3t})/2 = 1/3', stable1, 1 / 3, 1e-3)
checkt('   causal H = 1/((s+1)(s-3)) (a pole in the RHP) is unstable: |h| = (e^{3t} - e^{-t})/4 blows up', np.trapezoid(np.abs((np.exp(3 * tabs) - np.exp(-tabs)) / 4 * (tabs >= 0)), tabs) > 1e10)
check('   (B) the integrator 1/s with a unit step: y(60)', yint[-1], 60.0, 1e-6)
check('   (C) the undamped oscillator 1/(s^2 + 4) with sin 2t: peak |y|', np.max(np.abs(yosc)), 15.0, 0.6)
checkt('   (D) is false: H = 1/((s+1)(s-2)) with ROC -1 < Re s < 2 is stable with a pole at +2 (section 7)', np.trapezoid(np.abs(h2(tabs)), tabs) < 1.0)
check('Q16: output amplitude 5.66', 2 * abs(20 / (5j + 5)), 5.657, 1e-3)
check('Q17: the notch zero at +-3j blocks cos 3t: |H(j3)| = 0', abs(Hn(3j)), 0.0, 1e-12)
check('Q18: group delay of (2 - s)/(2 + s) at w = 2', 2 * 2 / (4 + 4), 0.5, 1e-12)
check('Q19: the step response of (3 - s)/((s+1)(s+3)) dips to -0.0887 before settling at 1', ystep[imin], -0.0887, 1e-4)
check('   final value G(0) = 3/3 = 1 (not 3): the response at t = 10', ystep[-1], 1.0, 1.5e-4)
ab = 1.0
Hq20 = lambda w_: (ab - 1j * w_) / (ab + 1j * w_)
checkt('Q20 (A) |H| = 1, (B) group delay 2a/(a^2 + w^2) > 0: true.  (C) false: the zero at +a is in the right half-plane.  (D) false: phase delay (pi/2)/a is not the group delay 1/a',
       abs(abs(Hq20(0.7)) - 1) < 1e-12 and abs(-(np.angle(Hq20(0.7 + dw)) - np.angle(Hq20(0.7 - dw))) / (2 * dw) - 2 * ab / (ab ** 2 + 0.49)) < 1e-6
       and abs((-np.angle(Hq20(1.0)) / 1.0) - pi / 2) < 1e-12)

print(f'\nALL CHECKS PASSED  ({N_OK} checks)')
