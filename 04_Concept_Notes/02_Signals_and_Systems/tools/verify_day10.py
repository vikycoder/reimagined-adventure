"""Re-checks every number in Day10_Fourier_Transform_and_Sampling.md and Day10_Conceptual_Questions.md.

Run:  python3 verify_day10.py            (needs numpy and scipy)

Fourier transforms are computed by numerical integration (trapezoid rule on a fine grid) and compared with the closed forms
of the note; the properties are tested on example signals; sampling is tested with the Poisson summation formula, with ideal
sinc interpolation and with direct sample-by-sample comparison; the past-year answers are checked against the official keys
(`02_Previous_Year_Papers/<year>/`).  The scanned 2019 and 2021 keys were read by eye.
"""
import numpy as np
from scipy import integrate, special

pi = np.pi
N_OK = 0


def check(name, got, want, tol=1e-6):
    global N_OK
    assert abs(got - want) <= tol, f'{name}: got {got}, expected {want}'
    N_OK += 1
    print(f'ok  {name:<86} {got:.6g}')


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
    print(f'ok  {name:<70} {got:.6g}  in [{lo}, {hi}]  (official key)')


def X_num(x, w, T=40.0, n=800001):
    """X(w) = integral x(t) e^{-jwt} dt by the trapezoid rule on [-T, T]."""
    t = np.linspace(-T, T, n)
    xt = x(t)
    return np.array([np.trapezoid(xt * np.exp(-1j * wi * t), t) for wi in np.atleast_1d(w)])


u = lambda t: np.where(t >= 0, 1.0, 0.0)
rect = lambda t: np.where(np.abs(t) < 0.5, 1.0, 0.0)
tri = lambda t: np.maximum(1 - np.abs(t), 0.0)
sinc_w = lambda w: np.sinc(w / pi)            # sin(w)/w  (normalised numpy sinc of w/pi)

# ================================================================================ 1. standard pairs
print('--- 1. standard transform pairs')
w = np.array([0.0, 1.0, 3.0, 7.0])
a = 2.0
checkv('e^{-2t}u(t)  <->  1/(2 + jw)', X_num(lambda t: np.exp(-a * t) * u(t), w), 1 / (a + 1j * w), 2e-4)
a = 1.5
checkv('e^{-1.5|t|}  <->  2a/(a^2 + w^2)', X_num(lambda t: np.exp(-a * np.abs(t)), w), 2 * a / (a ** 2 + w ** 2), 2e-4)
T = 3.0
checkv('rect(t/3)  <->  3 sin(1.5w)/(1.5w)', X_num(lambda t: rect(t / T), w[1:], T=6, n=1200001), T * sinc_w(T * w[1:] / 2), 2e-4)
check('rect(t/3): X(0) = area = 3', X_num(lambda t: rect(t / T), [0.0], T=6, n=1200001)[0].real, 3.0, 2e-4)
check('rect(t/3): first zero at w = 2 pi/3', abs(X_num(lambda t: rect(t / T), [2 * pi / T], T=6, n=1200001)[0]), 0.0, 3e-4)
checkv('tri(t)  <->  sinc^2(w/2) = (sin(w/2)/(w/2))^2', X_num(tri, w[1:], T=6, n=1200001), sinc_w(w[1:] / 2) ** 2, 1e-5)
checkv('e^{-t^2}  <->  sqrt(pi) e^{-w^2/4}', X_num(lambda t: np.exp(-t ** 2), w, T=12, n=400001), np.sqrt(pi) * np.exp(-w ** 2 / 4), 1e-6)
checkv('e^{-pi t^2}  <->  e^{-w^2/(4 pi)}   (self-dual in f)', X_num(lambda t: np.exp(-pi * t ** 2), w, T=12, n=400001), np.exp(-w ** 2 / (4 * pi)), 1e-6)
checkv('t e^{-t}u(t)  <->  1/(1 + jw)^2', X_num(lambda t: t * np.exp(-t) * u(t), w), 1 / (1 + 1j * w) ** 2, 2e-4)
for a_ in (0.2, 0.05):
    Xs = X_num(lambda t: np.sign(t) * np.exp(-a_ * np.abs(t)), [3.0], T=600, n=2400001)[0]
    print(f'    sgn(t) e^(-{a_}|t|) at w = 3 : {Xs:.5f}   (2/(jw) = {2 / (1j * 3):.5f})')
checkv('sgn(t) e^{-a|t|} -> 2/(jw) as a -> 0 (a = 0.05)', Xs, 2 / (1j * 3.0), 2e-2)
check('FT of a unit step: u(t) = 1/2 + sgn(t)/2 gives 1/(jw) + pi delta (the 1/(jw) part at w = 3)', (1 / (1j * 3.0)).imag, -1 / 3, 1e-12)
# area of the windowed exponential's transform is 2 pi: the meaning of  e^{j w0 t} <-> 2 pi delta(w - w0)
Tw = 30.0
for L in (50.0,):
    area = 4 * special.sici(L * Tw)[0]      # integral over |D| < L of 2 sin(D T)/D
    check('e^{jw0t} windowed to |t| < T: the transform has area -> 2 pi', area, 2 * pi, 3e-2)

# ================================================================================ 2. properties
print('--- 2. properties')
x0 = lambda t: np.exp(-np.abs(t))              # X0 = 2/(1 + w^2)
X0 = lambda w_: 2 / (1 + w_ ** 2)
w = np.array([0.0, 0.7, 2.0, 5.0])
t0 = 1.3
checkv('shift: x(t - 1.3) <-> e^{-j w 1.3} X(w)', X_num(lambda t: x0(t - t0), w), np.exp(-1j * w * t0) * X0(w), 3e-4)
w0 = 4.0
checkv('modulation: x(t) cos(4t) <-> [X(w - 4) + X(w + 4)]/2', X_num(lambda t: x0(t) * np.cos(w0 * t), w), (X0(w - w0) + X0(w + w0)) / 2, 3e-4)
for s in (2.0, -2.0, 0.5):
    checkv(f'scaling: x({s} t) <-> X(w/{s})/|{s}|', X_num(lambda t: x0(s * t), w, T=80, n=1600001), X0(w / s) / abs(s), 5e-4)
# differentiation: triangle derivative
h = 1e-5
dtri = lambda t: (tri(t + h) - tri(t - h)) / (2 * h)
Xd = X_num(dtri, w[1:], T=6, n=1200001)
checkv('differentiation: FT{d tri/dt} = jw sinc^2(w/2)', Xd, 1j * w[1:] * sinc_w(w[1:] / 2) ** 2, 2e-3)
checkv('multiplication by t: FT{t x} = j dX/dw   (x = e^{-|t|}, X = 2/(1+w^2))', X_num(lambda t: t * x0(t), w), 1j * (-4 * w / (1 + w ** 2) ** 2), 3e-4)
# integration: x = t e^{-t^2} has zero area; its integral is -e^{-t^2}/2 ; FT of x = -j sqrt(pi) (w/2) e^{-w^2/4}
gx = lambda t: t * np.exp(-t ** 2)
Xg = X_num(gx, w[1:], T=12, n=400001)
checkv('t e^{-t^2}  <->  -j (sqrt(pi)/2) w e^{-w^2/4}', Xg, -1j * np.sqrt(pi) / 2 * w[1:] * np.exp(-w[1:] ** 2 / 4), 1e-6)
checkv('integration (zero-area x): FT{int x} = X/(jw) = -e^{-t^2}/2 <-> -(sqrt(pi)/2) e^{-w^2/4}', Xg / (1j * w[1:]), -np.sqrt(pi) / 2 * np.exp(-w[1:] ** 2 / 4), 1e-6)
# convolution: rect * rect = tri
t = np.linspace(-4, 4, 80001)
conv = np.convolve(rect(t), rect(t), mode='same') * (t[1] - t[0])
check('convolution: rect * rect = tri (max abs difference)', np.max(np.abs(conv - tri(t))), 0.0, 2e-4)
# conjugate symmetry
z = lambda t: np.exp(-t) * u(t) * np.cos(2 * t)     # real signal
Xz = X_num(z, [-3.0, 3.0])
check('real x: X(-w) = conj X(w)', abs(Xz[0] - np.conj(Xz[1])), 0.0, 1e-6)
ev = X_num(lambda t: np.exp(-np.abs(t)) * np.cos(t), [2.0], T=40)[0]
od = X_num(lambda t: t * np.exp(-np.abs(t)), [2.0], T=40)[0]
check('real even x: X is real (imag part)', abs(ev.imag), 0.0, 1e-7)
check('real odd x: X is imaginary (real part)', abs(od.real), 0.0, 1e-7)
# area rules
check('X(0) = integral of x  (x = tri: area 1)', X_num(tri, [0.0], T=6, n=1200001)[0].real, 1.0, 1e-5)
Xw = np.linspace(-400, 400, 800001)
check('x(0) = (1/2pi) integral of X dw   (x = e^{-|t|}: 1)', np.trapezoid(X0(Xw), Xw) / (2 * pi), 1.0, 2e-3)

# ================================================================================ 3. energy and Parseval
print('--- 3. Parseval and energy')
ex = lambda t: np.exp(-t) * u(t)
check('Parseval: energy of e^{-t}u(t) in time = 1/2', integrate.quad(lambda t: np.exp(-2 * t), 0, np.inf)[0], 0.5, 1e-12)
check('Parseval: (1/2pi) int |1/(1+jw)|^2 dw = 1/2', integrate.quad(lambda w_: 1 / (1 + w_ ** 2), -np.inf, np.inf)[0] / (2 * pi), 0.5, 1e-9)
check('Parseval in f: int |X(f)|^2 df  (X = 1/(1 + j 2 pi f)) = 1/2', integrate.quad(lambda f_: 1 / (1 + (2 * pi * f_) ** 2), -np.inf, np.inf)[0], 0.5, 1e-9)
# fraction of the energy of e^{-t}u(t) inside |w| < W  =  (2/pi) arctan W
for W in (1.0, 6.3138):
    fr = integrate.quad(lambda w_: 1 / (1 + w_ ** 2), -W, W)[0] / (2 * pi) / 0.5
    check(f'fraction of energy of e^(-t)u(t) in |w| < {W}  =  (2/pi) arctan {W}', fr, 2 / pi * np.arctan(W), 1e-9)
Wc = np.tan(0.45 * pi)
check('90 % energy bandwidth of e^{-t}u(t):  W = tan(0.45 pi) rad/s', Wc, 6.3138, 1e-4)
check('   in Hz:  W/(2 pi)', Wc / (2 * pi), 1.0049, 1e-4)

# ================================================================================ 4. LTI systems and frequency response
print('--- 4. frequency response and the pure-delay trap (2022 Q23)')
Nf = 1 << 16
tt = np.linspace(-200, 200, Nf, endpoint=False)
dt = tt[1] - tt[0]
om = 2 * pi * np.fft.fftfreq(Nf, dt)
xin = np.exp(-tt ** 2)                               # X = sqrt(pi) e^{-w^2/4}: essentially zero beyond |w| = 8
alpha = 8.0
Hmag = (np.abs(om) <= alpha).astype(float)
H_delay = Hmag * np.exp(-1j * om * 2.0)              # magnitude rect, linear phase: a pure delay of 2 s for band-limited inputs
H_warp = Hmag * np.exp(-1j * 0.05 * om * np.abs(om))  # same magnitude, odd quadratic phase (a real system): not a delay
y1 = np.fft.ifft(np.fft.fft(xin) * H_delay).real
y2 = np.fft.ifft(np.fft.fft(xin) * H_warp).real
xd = np.exp(-(tt - 2.0) ** 2)
check('linear phase: y(t) = x(t - 2) for a band-limited input (max error)', np.max(np.abs(y1 - xd)), 0.0, 1e-6)
err2 = np.max(np.abs(y2 - xd))
checkt(f'same |H| but non-linear phase: output is NOT a delayed copy (max error {err2:.3f} > 0.1)', err2 > 0.1)
Sx = np.abs(np.fft.fft(xin)) ** 2
check('|H| = 1 in the band: output energy spectrum = input energy spectrum (both phases)', np.max(np.abs(np.abs(np.fft.fft(y2)) ** 2 - Sx)), 0.0, 1e-6 * Sx.max())

# ================================================================================ 5. modulation, bandwidth bookkeeping
print('--- 5. modulation and bandwidth')
# 2023 Q27: energy of m(t) cos(w0 t), w0 = 10 B, m(t) = sinc^2 (band-limited to 1 Hz: B = 2 pi rad/s)
tq = np.linspace(-600, 600, 2400001)
m = np.sinc(tq) ** 2
Em = np.trapezoid(m ** 2, tq)
Emod = np.trapezoid((m * np.cos(10 * 2 * pi * tq)) ** 2, tq)
check('2023 Q27: energy(m cos w0 t) / energy(m) = 1/2 for w0 > B', Emod / Em, 0.5, 2e-4)
# 2023 Q49: h(t) = pi (sin Wt/(pi t))^2 cos(10 W t)   (note the factor pi in front), W = 1, at w = 10.5
f49 = lambda t: pi * (np.sin(t) / (pi * t)) ** 2 * np.cos(10 * t)
tg = np.linspace(1e-9, 6000, 24_000_001)
H105 = 2 * np.trapezoid(f49(tg) * np.cos(10.5 * tg), tg)
check('2023 Q49: H(10.5 W) = 3W/8  (W = 1; h has the factor pi in front)', H105, 3 / 8, 1e-3)
check('2023 Q49: output amplitude = 10 H = 15 W/4   (option A)', 10 * 3 / 8, 15 / 4, 1e-12)
# the triangle: FT{(sin Wt / (pi t))^2} = (W/pi) tri(w/2W), check with W = 1 at w = 0.5 and 1.9
def Hsq(wv):
    return 2 * np.trapezoid((np.sin(tg) / (pi * tg)) ** 2 * np.cos(wv * tg), tg)
check('FT{(sin t/(pi t))^2} at w = 0.5 is (1/pi)(1 - 0.5/2) = 0.75/pi', Hsq(0.5), 0.75 / pi, 3e-4)
check('FT{(sin t/(pi t))^2} at w = 2.5 (beyond 2W) is 0', Hsq(2.5), 0.0, 3e-4)
# 2023 Q50: occupied bands of y(t)
B = 4e3 * pi
f = np.linspace(-40e3 * pi, 40e3 * pi, 800001)
Xb = np.maximum(1 - np.abs(f) / B, 0)
def shifted(spec, f0):
    return np.interp(f - f0, f, spec, left=0, right=0)
Y = 0.5 * (shifted(Xb, 4e3 * pi) + shifted(Xb, -4e3 * pi)) + 0.5 * (shifted(Xb, 12e3 * pi) + shifted(Xb, -12e3 * pi))
wmax = f[np.abs(Y) > 1e-9].max()
check('2023 Q50: highest frequency of y(t) = 12 pi e3 + 4 pi e3 = 16 pi e3 rad/s', wmax / (1e3 * pi), 16.0, 0.01)
check('2023 Q50: Nyquist rate = 2 * 16 pi e3 = 32 pi e3 rad/s', 2 * wmax / (1e3 * pi), 32.0, 0.02)
# 2021 Q4: x band-limited to B = 10 kHz; y(t) = x(t) x(1 + t/2): spectra convolve, supports add
fB = np.linspace(-60, 60, 120001)
X1 = np.maximum(1 - np.abs(fB) / 10, 0)
X2 = 2 * np.maximum(1 - np.abs(2 * fB) / 10, 0)      # x(1 + t/2): compressed spectrum (bandwidth 5 kHz), height x2
conv = np.convolve(X1, X2, mode='same') * (fB[1] - fB[0])
bw = fB[conv > 1e-9].max()
check('2021 Q4: bandwidth of x(t) x(1 + t/2) = 10 + 5 = 15 kHz', bw, 15.0, 0.02)
check('2021 Q4: Nyquist rate = 30 kHz', 2 * bw, 30.0, 0.04)

# ================================================================================ 6. sampling
print('--- 6. sampling, aliasing, reconstruction')
# Poisson summation: FT of sum x(nT) delta(t - nT)  =  sum x(nT) e^{-jwnT}  =  (1/T) sum_k X(w - 2 pi k / T)
T = 0.7
ws = np.array([0.0, 1.0, 3.3, 7.0])
n = np.arange(-60, 61)
lhs = np.array([np.sum(np.exp(-(n * T) ** 2) * np.exp(-1j * wi * n * T)) for wi in ws])
rhs = np.array([sum(np.sqrt(pi) * np.exp(-(wi - 2 * pi * k / T) ** 2 / 4) for k in range(-40, 41)) / T for wi in ws])
checkv('impulse sampling: sum x(nT) e^{-jwnT} = (1/T) sum_k X(w - k ws)  (Gaussian, T = 0.7)', lhs, rhs, 1e-9)
# ideal reconstruction of a band-limited signal from samples taken at Ts < pi/wc, with offset tau (2025 Q38)
xsig = lambda t: np.sinc(t) ** 2                     # band-limited to 1 Hz: wc = 2 pi rad/s, pi/wc = 0.5 s
Ts, tau = 0.4, 0.13
nn = np.arange(-6000, 6001)
tev = np.linspace(-3, 3, 13)
rec = np.array([np.sum(xsig(tau + nn * Ts) * np.sinc((tv - tau - nn * Ts) / Ts)) for tv in tev])
check('2025 Q38: reconstruction from samples at tau + n Ts gives f(t), not f(t - tau)  (max error)', np.max(np.abs(rec - xsig(tev))), 0.0, 5e-4)
checkt('   ... and it differs clearly from f(t - tau) (max difference > 0.05)', np.max(np.abs(rec - xsig(tev - tau))) > 0.05)
# aliasing of a tone
fs = 100.0
nk = np.arange(0, 20)
checkv('aliasing: cos(2 pi 70 t) and cos(2 pi 30 t) have identical samples at fs = 100', np.cos(2 * pi * 70 * nk / fs), np.cos(2 * pi * 30 * nk / fs), 1e-9)
checkv('aliasing of a SINE: sin(2 pi 70 t) gives samples of -sin(2 pi 30 t)  (phase flips)', np.sin(2 * pi * 70 * nk / fs), -np.sin(2 * pi * 30 * nk / fs), 1e-9)
checkv('aliasing: 60 Hz and 140 Hz both land on 40 Hz at fs = 100 (P5)', np.cos(2 * pi * 60 * nk / fs) + np.cos(2 * pi * 140 * nk / fs), 2 * np.cos(2 * pi * 40 * nk / fs), 1e-9)
alias = lambda f0, fs_: abs(f0 - fs_ * np.round(f0 / fs_))
check('alias of 70 Hz at fs = 100: |70 - 100 round(0.7)| = 30 Hz', alias(70, 100), 30.0, 1e-12)
check('alias of 140 Hz at fs = 100', alias(140, 100), 40.0, 1e-12)
check('alias of 60 Hz at fs = 100', alias(60, 100), 40.0, 1e-12)
# sampling exactly at 2f: the phase decides everything
phi = pi / 2
checkv('fs = 2f: samples of cos(2 pi f t + pi/2) are all zero (cannot be recovered)', np.cos(pi * nk + phi), 0.0, 1e-9)
checkv('fs = 2f: samples of cos(2 pi f t) alternate +1, -1', np.cos(pi * nk), (-1.0) ** nk, 1e-12)
# zero-order hold droop
check('zero-order hold |H| at f = fs/2 is 2/pi = -3.92 dB', abs(np.sinc(0.5)), 2 / pi, 1e-12)
check('   in dB', 20 * np.log10(2 / pi), -3.9224, 1e-3)
# band-pass sampling: a band [fL, fH]; allowed fs satisfy 2fH/k <= fs <= 2fL/(k-1)
def bp_ok(fL, fH, fs_):
    """True if the replicas of the band [fL, fH] (and its mirror image) do not overlap at sampling rate fs_."""
    lo, hi = [], []
    for k in range(-12, 13):
        lo += [fL + k * fs_, -fH + k * fs_]
        hi += [fH + k * fs_, -fL + k * fs_]
    iv = sorted(zip(lo, hi))
    return all(iv[i][1] <= iv[i + 1][0] + 1e-9 for i in range(len(iv) - 1))
fL, fH = 20.0, 25.0                                      # MHz, B = 5, fH/B = 5
checkt('band-pass sampling [20, 25] MHz: fs = 10 MHz = 2 fH/floor(fH/B) is alias-free', bp_ok(fL, fH, 10.0))
checkt('   fs = 9 MHz is not alias-free', not bp_ok(fL, fH, 9.0))
checkt('   fs = 10.5 MHz is not alias-free', not bp_ok(fL, fH, 10.5))
checkt('   the low-pass rule 2 fH = 50 MHz would also work, of course', bp_ok(fL, fH, 50.0))

# ================================================================================ 7. past-year questions
print('--- 7. past-year questions')
# 2019 Q46 (NAT 11.80 to 11.82): AM signal with fmax = 600 + 15 kHz, 1.2 x Nyquist, 256 levels = 8 bits
fmax = 600 + 15
rate = 1.2 * 2 * fmax * 1e3 * 8 / 1e6
key_in('2019 Q46: bit rate of the digitised AM signal (Mb/s)', rate, 11.80, 11.82)
# 2020 Q52 (NAT 58.50 to 58.80): integral |X|^2 dw for the piecewise-linear x(t) of the figure
knots = np.array([-1.0, 0.0, 1.0, 2.0, 3.0])
vals = np.array([0.0, 1.0, 3.0, 1.0, 0.0])
slope = np.diff(vals) / np.diff(knots)
dslope = np.diff(np.concatenate([[0.0], slope, [0.0]]))            # slope changes at the knots
xq = lambda t: np.interp(t, knots, vals, left=0, right=0)
Et = integrate.quad(lambda t: xq(t) ** 2, -1, 3, points=[0, 1, 2])[0]
check('2020 Q52: energy of x(t) = 28/3', Et, 28 / 3, 1e-9)
Xpwl = lambda wv: -np.sum(dslope * np.exp(-1j * wv * knots)) / wv ** 2
checkv('   X(w) of a piecewise-linear x from its slope changes = numerical transform (w = 1.3, 4)', [Xpwl(1.3), Xpwl(4.0)], X_num(xq, [1.3, 4.0], T=4, n=800001), 1e-5)
wg = np.linspace(-800, 800, 1_600_001)
wg = wg[np.abs(wg) > 1e-9]
Ig = np.trapezoid(np.array([abs(Xpwl(v)) ** 2 for v in wg[::20]]), wg[::20])
key_in('2020 Q52: integral |X(w)|^2 dw = 2 pi E = 2 pi (28/3)', 2 * pi * Et, 58.50, 58.80)
check('   numerical integral of |X(w)|^2 over |w| < 800 agrees with 2 pi E (tail ~ 1e-6)', Ig, 2 * pi * 28 / 3, 2e-2)
# 2021 Q4 (B): 30 kHz -- see section 5
print('    2021 Q4: 30 kHz is option (B): official key B')
# 2022 Q15 (A): x(t) = t/(1+t^2)^2
Xa = lambda wv: pi / (2j) * wv * np.exp(-np.abs(wv))
Xb_ = lambda wv: pi / 2 * wv * np.exp(-np.abs(wv))
Xc = lambda wv: pi / (2j) * np.exp(-np.abs(wv))
Xd = lambda wv: pi / 2 * np.exp(-np.abs(wv))
def inv(Xf, tv):
    re = integrate.quad(lambda wv: (Xf(wv) * np.exp(1j * wv * tv)).real, 0, 60, limit=400)[0] + integrate.quad(lambda wv: (Xf(-wv) * np.exp(-1j * wv * tv)).real, 0, 60, limit=400)[0]
    im = integrate.quad(lambda wv: (Xf(wv) * np.exp(1j * wv * tv)).imag, 0, 60, limit=400)[0] + integrate.quad(lambda wv: (Xf(-wv) * np.exp(-1j * wv * tv)).imag, 0, 60, limit=400)[0]
    return (re + 1j * im) / (2 * pi)
for tv in (0.5, 1.7):
    target = tv / (1 + tv ** 2) ** 2
    check(f'2022 Q15: option (A) inverts to t/(1+t^2)^2 at t = {tv}', inv(Xa, tv).real, target, 1e-7)
    check(f'   (A) has no imaginary part at t = {tv}', inv(Xa, tv).imag, 0.0, 1e-7)
for nm, Xf in (('B', Xb_), ('C', Xc), ('D', Xd)):
    v = inv(Xf, 0.5)
    checkt(f'   option ({nm}) does not invert to 0.5/(1.25)^2 = {0.5 / 1.25 ** 2:.4f}  (it gives {v:.4f})', abs(v - 0.5 / 1.25 ** 2) > 0.05)
# 2022 Q23 (C): see section 4
print('    2022 Q23: Statement I false (magnitude alone does not make a delay), Statement II true: option (C), official key C')
# 2023 Q28 (C): FT of e^{-t^2}
check('2023 Q28: FT of e^{-t^2} at w = 2 is sqrt(pi) e^{-1}', X_num(lambda t: np.exp(-t ** 2), [2.0], T=12, n=400001)[0].real, np.sqrt(pi) * np.exp(-1), 1e-7)
# 2024 Q44 (official: marks to all): y(t) = -x((t-2)/4)
xq44 = lambda t: -tri(2 * (t + 0.5))                 # inverted triangle on [-1, 0], minimum -1 at t = -0.5
yq44 = lambda t: tri(t / 2)                          # triangle on [-2, 2], height 1
tc = np.linspace(-6, 6, 13)
check('2024 Q44: y(t) = -x((t - 2)/4)  (max difference over a grid)', np.max(np.abs(yq44(tc) - (-xq44((tc - 2) / 4)))), 0.0, 1e-12)
fh = np.array([0.0, 0.3, 0.9])
Xf = lambda fv: X_num(xq44, 2 * pi * fv, T=4, n=800001)
Yf = lambda fv: X_num(yq44, 2 * pi * fv, T=6, n=800001)
optB = -4 * Xf(4 * fh) * np.exp(-1j * 4 * pi * fh)
optA = -4 * Xf(4 * fh) * np.exp(-1j * pi * fh)
optC = -0.25 * Xf(fh / 4) * np.exp(-1j * pi * fh)
optD = -0.25 * Xf(fh / 4) * np.exp(-1j * 4 * pi * fh)
checkv('2024 Q44: Y(f) = -4 X(4f) e^{-j4 pi f}  is option (B)', Yf(fh), optB, 2e-4)
for nm, o in (('A', optA), ('C', optC), ('D', optD)):
    checkt(f'   option ({nm}) is wrong (max error {np.max(np.abs(Yf(fh) - o)):.3f})', np.max(np.abs(Yf(fh) - o)) > 0.05)
# 2024 Q48 (official: marks to all): sampled 2cos(8 pi t + pi/3) at 15 Hz through h(t) = sin(2 pi t)/(pi t) cos(38 pi t - pi/2)
fs48 = 15.0
k = np.arange(15)
xs = 2 * np.cos(8 * pi * k / fs48 + pi / 3)            # one period (1 s) of the samples
Sk = np.fft.fft(xs)                                       # x_s(t) = sum xs[n] delta(t - n/15): line at harmonic m (Hz) has weight Sk[m mod 15]
def Hf(fq):
    """H(f) = (1/2j)[G(f - 19) - G(f + 19)], G = rect of half-width 1 Hz."""
    G = lambda v: 1.0 if abs(v) < 1 else (0.5 if abs(abs(v) - 1) < 1e-12 else 0.0)
    return (G(fq - 19) - G(fq + 19)) / 2j
tq48 = np.linspace(0, 0.2, 9)
xo = np.zeros_like(tq48, dtype=complex)
for mharm in range(-60, 61):
    xo += Sk[mharm % 15] * Hf(mharm) * np.exp(1j * 2 * pi * mharm * tq48)
xo = xo.real
cand = {'A': 15 * np.sin(38 * pi * tq48 + pi / 3), 'B': 15 * np.sin(38 * pi * tq48 - pi / 3),
        'C': 15 * np.cos(38 * pi * tq48 - pi / 6), 'D': 15 * np.cos(38 * pi * tq48 + pi / 6)}
checkv('2024 Q48: output = 15 cos(38 pi t - pi/6)  (option C) from the line spectrum of x_s and H(f)', xo, cand['C'], 1e-9)
checkv('   option (A) 15 sin(38 pi t + pi/3) is the SAME signal as option (C): sin(x + pi/3) = cos(x - pi/6)  (two right options: the key gives marks to all)', xo, cand['A'], 1e-9)
for nm in 'BD':
    checkt(f'   option ({nm}) is wrong (max error {np.max(np.abs(xo - cand[nm])):.2f})', np.max(np.abs(xo - cand[nm])) > 1.0)
# cross-check of H(19): numerical integral of h(t) e^{-j 2 pi 19 t} with a smooth taper
Tt = 400.0
tt2 = np.linspace(-Tt, Tt, 3_200_001)
hh = np.sinc(2 * tt2) * 2 * np.sin(38 * pi * tt2)          # sin(2 pi t)/(pi t) = 2 sinc(2t);  cos(38 pi t - pi/2) = sin(38 pi t)
taper = 0.5 * (1 + np.cos(pi * tt2 / Tt))
H19 = np.trapezoid(hh * taper * np.exp(-1j * 2 * pi * 19 * tt2), tt2)
check('   H(19 Hz) = -j/2 by numerical integration of h(t) (real part)', H19.real, 0.0, 5e-3)
check('   H(19 Hz) = -j/2 by numerical integration of h(t) (imaginary part)', H19.imag, -0.5, 5e-3)
# 2025 Q18 (A)
for nm, ff in (('e^{-t^2}', lambda t: np.exp(-t ** 2)), ('t e^{-t^2}', lambda t: t * np.exp(-t ** 2)), ('e^{-|t|} cos 3t', lambda t: np.exp(-np.abs(t)) * np.cos(3 * t))):
    L1 = integrate.quad(lambda t: abs(ff(t)), -30, 30, limit=400)[0]
    Fw = np.abs(X_num(ff, np.linspace(0, 8, 33), T=30, n=300001))
    checkt(f'2025 Q18: |F(w)| <= int|f| for f = {nm}  (max |F| = {Fw.max():.4f}, int|f| = {L1:.4f})', Fw.max() <= L1 + 1e-6)
F0 = X_num(lambda t: np.exp(-t ** 2), [0.0], T=12)[0].real
F2 = X_num(lambda t: np.exp(-t ** 2), [2.0], T=12)[0].real
checkt(f'   (B) false: |F(0)| = int|f| for f >= 0, so it is not strictly greater ({F0:.5f} vs {np.sqrt(pi):.5f})', abs(F0 - np.sqrt(pi)) < 1e-9)
checkt(f'   (D) false: |F(2)| = {F2:.4f} < int f = {np.sqrt(pi):.4f} for e^(-t^2)', F2 < np.sqrt(pi))
Ft1 = abs(X_num(lambda t: t * np.exp(-t ** 2), [1.0], T=12)[0])
checkt(f'   (C) false: f = t e^(-t^2) has int f = 0 but |F(1)| = {Ft1:.4f} > 0', Ft1 > 0.1)
# 2026 Q15 (D)
nn2 = np.arange(10)
x1 = np.cos(20 * pi * nn2 / 40.0)
x2 = np.cos(100 * pi * nn2 / 40.0)
checkv('2026 Q15: the ten samples of cos(20 pi t) and cos(100 pi t) at 40 Hz are identical  (option D)', x1, x2, 1e-9)
checkt('   (A) false: the first three samples of x1 are not greater than those of x2 (they are equal)', not np.all(x1[:3] > x2[:3] + 1e-9))
checkt('   (B) false: the last three samples of x1 are not greater than those of x2', not np.all(x1[-3:] > x2[-3:] + 1e-9))
checkt('   (C) false: the samples of x2 are not greater than those of x1', not np.all(x2 > x1 + 1e-9))
# 2026 Q46 (B): 99 % of the energy of e^{-2t}u(t) within B Hz
Wq = 2 * np.tan(0.99 * pi / 2)
Bq = Wq / (2 * pi)
frac = integrate.quad(lambda wv: 1 / (4 + wv ** 2), -Wq, Wq)[0] / (2 * pi) / 0.25
check('2026 Q46: energy of e^{-2t}u(t) = 1/4', integrate.quad(lambda t: np.exp(-4 * t), 0, np.inf)[0], 0.25, 1e-12)
check('   fraction of energy inside |w| < W is (2/pi) arctan(W/2); at the answer it is 0.99', frac, 0.99, 1e-9)
check('   B = W/(2 pi) in Hz', Bq, 20.2626, 1e-3)
checkt(f'   63/pi = {63 / pi:.4f} < B = {Bq:.4f} < 64/pi = {64 / pi:.4f}   (option B)', 63 / pi < Bq < 64 / pi)
checkt('   (A) B > 1 kHz, (C) 126/pi < B < 128/pi and (D) B < 1 Hz are all false', not (Bq > 1000) and not (126 / pi < Bq < 128 / pi) and not (Bq < 1))

# ================================================================================ 8. extra facts used in the note
print('--- 8. extra facts used in the note')
# 1/(1+t^2)^2 <-> (pi/2)(1 + |w|) e^{-|w|}   (worked example of 2022 Q15)
Wsq = lambda wv: np.pi / 2 * (1 + np.abs(wv)) * np.exp(-np.abs(wv))
for tv in (0.0, 0.5, 1.7):
    val = 2 * integrate.quad(lambda wv: Wsq(wv) * np.cos(wv * tv), 0, 60, limit=400)[0] / (2 * pi)
    check(f'1/(1+t^2)^2 is the inverse transform of (pi/2)(1+|w|)e^(-|w|) at t = {tv}', val, 1 / (1 + tv ** 2) ** 2, 1e-8)
# band-pass sampling: the set of alias-free rates for [20, 25] MHz is the union of [2fH/k, 2fL/(k-1)]
grid = np.arange(2.0, 60.0, 0.05)
ok = np.array([bp_ok(20.0, 25.0, g) for g in grid])
pred = np.zeros_like(ok)
for kk in range(1, 6):
    lo_, hi_ = 2 * 25.0 / kk, (2 * 20.0 / (kk - 1) if kk > 1 else np.inf)
    pred |= (grid >= lo_ - 1e-9) & (grid <= hi_ + 1e-9)
checkt('band-pass sampling [20, 25] MHz: alias-free rates = union of [2fH/k, 2fL/(k-1)], k = 1..5 (grid of 1160 rates)', np.array_equal(ok, pred))
checkt('   the smallest alias-free rate on the grid is 10 MHz = 2 fH / floor(fH/B)', abs(grid[ok].min() - 10.0) < 1e-9)
# Nyquist rates of derived signals: x with components at 100 and 250 Hz
tn_ = np.arange(0, 4, 1 / 8000.0)
xn_ = np.cos(2 * pi * 100 * tn_) + np.sin(2 * pi * 250 * tn_ + 1)
def top_freq(sig, fsn=8000.0, thr=1e-6):
    S = np.abs(np.fft.rfft(sig * np.hanning(len(sig)))) / len(sig)
    fq = np.fft.rfftfreq(len(sig), 1 / fsn)
    return fq[S > thr * S.max() * 1e3][-1] if False else fq[S > 1e-3 * S.max()][-1]
check('top frequency of x (100 and 250 Hz components)', top_freq(xn_), 250.0, 1.0)
check('top frequency of x^2 is 500 Hz (Nyquist rate 1000 Hz)', top_freq(xn_ ** 2), 500.0, 1.0)

# Ex 1: y(t) = x(2t - 4) = x(2(t - 2))  <->  (1/2) X(w/2) e^{-j 2 w}   (x = e^{-|t|})
wE = np.array([0.7, 2.0])
checkv('Ex 1: FT{x(2t - 4)} = (1/2) X(w/2) e^{-j2w}  (shift by 2, not 4)', X_num(lambda t: x0(2 * t - 4), wE, T=40, n=1600001), 0.5 * X0(wE / 2) * np.exp(-2j * wE), 5e-4)
checkt('   shifting by 4 instead would be wrong', np.max(np.abs(0.5 * X0(wE / 2) * np.exp(-4j * wE) - 0.5 * X0(wE / 2) * np.exp(-2j * wE))) > 0.05)
# group delay of 1/(1 + jw):  tau_g = 1/(1 + w^2)
dw = 1e-5
tg1 = -(np.angle(1 / (1 + 1j * (1 + dw))) - np.angle(1 / (1 + 1j * (1 - dw)))) / (2 * dw)
check('group delay of H = 1/(1 + jw) at w = 1 is 1/(1 + w^2) = 0.5 s', tg1, 0.5, 1e-6)
check('   phase delay at w = 1 is arctan(1)/1 = 0.785 s (not equal to the group delay)', -np.angle(1 / (1 + 1j)) / 1.0, pi / 4, 1e-12)
# band-pass remark in P4: y occupies 9..11 Hz
checkt('band-pass sampling of the 9-11 Hz signal of P4: 4.45 Hz is alias-free, 4.0 Hz is not', bp_ok(9.0, 11.0, 4.45) and not bp_ok(9.0, 11.0, 4.0))

# natural sampling with a rectangular pulse train (period T, width d):  X_s(w) = sum_n c_n X(w - n w_s),  c_n = (d/T) sinc(n d/T)
Tn_, dn_ = 0.7, 0.2
tn2 = np.linspace(-14, 14, 2_800_001)
pt = np.zeros_like(tn2)
for m_ in range(-25, 26):
    pt += (np.abs(tn2 - m_ * Tn_) < dn_ / 2)
wn_ = np.array([0.5, 2.0])
Xs_num = np.array([np.trapezoid(np.exp(-tn2 ** 2) * pt * np.exp(-1j * w_ * tn2), tn2) for w_ in wn_])
Xs_th = sum((dn_ / Tn_) * np.sinc(k_ * dn_ / Tn_) * np.sqrt(pi) * np.exp(-((wn_ - k_ * 2 * pi / Tn_) ** 2) / 4) for k_ in range(-6, 7))
checkv('natural sampling: X_s(w) = sum c_n X(w - n w_s), c_n = (d/T) sinc(nd/T); baseband weight c_0 = d/T (Gaussian, T = 0.7, d = 0.2)', Xs_num, Xs_th, 3e-3)

# ================================================================================ 9. practice answers
print('--- 9. practice answers (P1-P6)')
Xp1 = lambda wv: 1 / (1 + 1j * wv) - 1 / (3 + 1j * wv)
check('P1: |X(j2)| = 2/sqrt(65)', abs(Xp1(2.0)), 2 / np.sqrt(65), 1e-12)
check('P1: |X(j2)| numerically', abs(Xp1(2.0)), 0.2481, 1e-4)
check('P1: angle of X(j2) in degrees', np.degrees(np.angle(Xp1(2.0))), -97.125, 1e-3)
checkv('P1: numerical transform of e^{-t}u - e^{-3t}u at w = 2', X_num(lambda t: (np.exp(-t) - np.exp(-3 * t)) * u(t), [2.0]), Xp1(2.0), 3e-4)
y2 = lambda t: rect(2 * t - 3)
Y2 = X_num(y2, [0.0, 4 * pi, 0.1], T=6, n=1200001)
check('P2: Y(0) = area of rect(2t - 3) = 1/2', Y2[0].real, 0.5, 1e-4)
check('P2: first null at w = 4 pi = 12.57 rad/s', abs(Y2[1]), 0.0, 2e-4)
check('P2: phase slope -1.5 w (delay 1.5 s): angle Y(j0.1) = -0.15 rad', np.angle(Y2[2]), -0.15, 1e-3)
frac = 2 / pi * np.arctan(2 * pi)
check('P3: fraction of the energy of e^{-t}u(t) in |f| < 1 Hz = (2/pi) arctan(2 pi)', frac, 0.8995, 1e-4)
check('   the same by numerical integration of |X|^2', integrate.quad(lambda wv: 1 / (1 + wv ** 2), -2 * pi, 2 * pi)[0] / (2 * pi) / 0.5, frac, 1e-9)
# P4: x = sinc^2(t) (1 Hz); y = x cos(2 pi 10 t); x^2 = sinc^4
ty = np.linspace(-800, 800, 3200001)
mm = np.sinc(ty) ** 2
check('P4(b): energy of y / energy of x = 1/2', np.trapezoid((mm * np.cos(2 * pi * 10 * ty)) ** 2, ty) / np.trapezoid(mm ** 2, ty), 0.5, 2e-4)
fgrid = np.linspace(-6, 6, 120001)
Xs = np.maximum(1 - np.abs(fgrid), 0)
sq_spec = np.convolve(Xs, Xs, mode='same') * (fgrid[1] - fgrid[0])
check('P4(c): spectrum of x^2 = sinc^4 extends to 2 Hz (Nyquist rate 4 Hz)', fgrid[sq_spec > 1e-9].max(), 2.0, 2e-3)
check('P4(a): y = x cos(2 pi 10 t) occupies up to 10 + 1 = 11 Hz; Nyquist rate 22 Hz', 2 * (10 + 1), 22.0, 1e-12)
nn_ = np.arange(0, 40)
checkv('P5: cos(2 pi 60 n/100) + cos(2 pi 140 n/100) = 2 cos(0.8 pi n)', np.cos(2 * pi * 60 * nn_ / 100) + np.cos(2 * pi * 140 * nn_ / 100), 2 * np.cos(0.8 * pi * nn_), 1e-9)
check('P5: 60 Hz sampled at 90 Hz appears at |60 - 90| = 30 Hz', alias(60, 90), 30.0, 1e-12)
check('P6: 5.5 kHz sampled at 8 kHz appears at 2.5 kHz', alias(5.5, 8.0), 2.5, 1e-12)
check('P6: 6 kHz sampled at 8 kHz appears at 2 kHz', alias(6.0, 8.0), 2.0, 1e-12)
check('P6: the reconstruction cutoff must lie between B = 3 and fs - B = 5 kHz (width of the window)', 8.0 - 3.0 - 3.0, 2.0, 1e-12)

# ================================================================================ 10. the 20 conceptual questions
print('--- 10. conceptual questions')
check('Q1: |X(j4)| for 10 e^{-3t}u(t) = 10/5', 10 / abs(3 + 4j), 2.0, 1e-12)
checkv('Q1: numerical', abs(X_num(lambda t: 10 * np.exp(-3 * t) * u(t), [4.0])[0]), 2.0, 1e-3)
Xq2 = X_num(lambda t: np.exp(-2 * np.abs(t)), [1.0])[0]
check('Q2: e^{-2|t|} at w = 1: option (B) 4/(4 + w^2) = 0.8', abs(Xq2), 4 / 5, 2e-4)
for nm_, val_ in (('A', 1 / 5), ('C', 2 / 5), ('D', abs(1 / (2 + 1j)))):
    checkt(f'   option ({nm_}) gives {val_:.3f} at w = 1, not {abs(Xq2):.3f}', abs(val_ - abs(Xq2)) > 0.05)
check('Q3: 3 rect(t/2) at w = pi/2 : 6 sin(w)/w', abs(X_num(lambda t: 3 * rect(t / 2), [pi / 2], T=4, n=800001)[0]), 6 / (pi / 2), 2e-4)
check('Q3: value', 6 / (pi / 2), 3.8197, 1e-4)
check('Q4: first null of a 0.5 ms rectangular pulse at 1/tau = 2 kHz', 1 / 0.5e-3, 2000.0, 1e-9)
check('Q5: x(0) = (1/2pi) int 8 e^{-|w|} dw = 16/(2 pi)', integrate.quad(lambda wv: 8 * np.exp(-abs(wv)), -60, 60, points=[0])[0] / (2 * pi), 16 / (2 * pi), 1e-9)
check('Q5: value', 16 / (2 * pi), 2.5465, 1e-4)
Xe = lambda wv: 1 / (1 + 1j * wv)
checkv('Q6: FT{x(3t)} = X(w/3)/3 for x = e^{-|t|}', X_num(lambda t: np.exp(-np.abs(3 * t)), [1.0, 2.0], T=20), X0(np.array([1.0, 2.0]) / 3) / 3, 3e-4)
Xq6 = X_num(lambda t: np.exp(-np.abs(3 * t)), [2.0], T=20)[0].real
check('Q6: option (A) 6/(9 + w^2) at w = 2', Xq6, 6 / 13, 3e-4)
for nm_, val_ in (('B', 6 / (1 + 9 * 4)), ('C', 18 / 13), ('D', 2 / (3 * (1 + 9 * 4)))):
    checkt(f'   option ({nm_}) gives {val_:.4f} at w = 2, not {Xq6:.4f}', abs(val_ - Xq6) > 0.02)
Yq7 = X_num(lambda t: np.exp(-(t - 2)) * u(t - 2), [1.0])[0]
check('Q7: angle of the transform of e^{-(t-2)}u(t-2) at w = 1 is -pi/4 - 2', np.angle(Yq7), -pi / 4 - 2 + 0, 1e-3)
check('Q7: value', -pi / 4 - 2, -2.7854, 1e-4)
Xr = X_num(z, [1.0, -1.0, 2.5, -2.5])
checkt('Q8: real x: |X| even and Re X even; Im X and angle X odd', abs(abs(Xr[0]) - abs(Xr[1])) < 1e-6 and abs(Xr[0].real - Xr[1].real) < 1e-6 and abs(Xr[0].imag + Xr[1].imag) < 1e-6 and abs(np.angle(Xr[0]) + np.angle(Xr[1])) < 1e-6)
dxq = lambda t: (np.exp(-np.abs(t + 1e-6)) - np.exp(-np.abs(t - 1e-6))) / 2e-6
check('Q9: the transform of dx/dt at w = 0 is 0 (x = e^{-|t|}, X(0) = 2)', abs(X_num(dxq, [0.0], T=30)[0]), 0.0, 2e-3)
check('Q10: y = x cos(50 t), X(0) = 4, X supported on |w| < 10: Y(j50) = X(0)/2', 0.5 * 4 + 0.5 * 0, 2.0, 1e-12)
tt11 = 0.7
val11 = integrate.quad(lambda wv: np.cos(wv * tt11), -5, 5)[0] / (2 * pi)
check('Q11: the inverse transform of 1 (|w| < 5) is sin(5t)/(pi t) at t = 0.7', val11, np.sin(5 * tt11) / (pi * tt11), 1e-9)
check('Q12: |Y(j2)| = 1/|2 + 2j|^2 for e^{-2t}u * e^{-2t}u', 1 / abs(2 + 2j) ** 2, 0.125, 1e-12)
checkv('Q12: numerical convolution transform', abs(X_num(lambda t: t * np.exp(-2 * t) * u(t), [2.0])[0]), 0.125, 2e-4)
check('Q13: int |X|^2 dw = 2 pi E,  E = 9/2  ->  9 pi', 2 * pi * integrate.quad(lambda t: 9 * np.exp(-2 * t), 0, np.inf)[0], 9 * pi, 1e-9)
check('Q13: value', 9 * pi, 28.2743, 1e-3)
check('Q14(A): energy of e^{-2t}u(t) = 1/4', integrate.quad(lambda t: np.exp(-4 * t), 0, np.inf)[0], 0.25, 1e-12)
check('Q14(B): fraction of the energy of e^{-2t}u(t) in |w| < 2 rad/s', integrate.quad(lambda wv: 1 / (4 + wv ** 2), -2, 2)[0] / (2 * pi) / 0.25, 0.5, 1e-9)
check('Q14(C): int |X|^2 dw = 2 pi E = pi/2', integrate.quad(lambda wv: 1 / (4 + wv ** 2), -np.inf, np.inf)[0], pi / 2, 1e-9)
checkt('Q14(D) false: |X(jw)| = 1/sqrt(4 + w^2) is largest at w = 0 (1/2), not at w = 2 (0.354)', 1 / np.sqrt(4 + 0) > 1 / np.sqrt(4 + 4))
for fc in (0.3, 0.7, 1.0, 3.0):
    r_ = np.trapezoid((mm * np.cos(2 * pi * fc * ty)) ** 2, ty) / np.trapezoid(mm ** 2, ty)
    print(f'    Q15: energy ratio of m cos(2 pi fc t) for fc = {fc} Hz (B = 1 Hz): {r_:.4f}')
r03 = np.trapezoid((mm * np.cos(2 * pi * 0.3 * ty)) ** 2, ty) / np.trapezoid(mm ** 2, ty)
r10 = np.trapezoid((mm * np.cos(2 * pi * 10 * ty)) ** 2, ty) / np.trapezoid(mm ** 2, ty)
checkt('Q15: the ratio is 1/2 only when the two shifted copies do not overlap (fc = 10 Hz: 0.5000; fc = 0.3 Hz: not 0.5)', abs(r10 - 0.5) < 2e-4 and abs(r03 - 0.5) > 0.05)
# Q16: |H| = 2 on |w| <= 20.  (B) phase -3w gives 2 x(t - 3); (A) constant -3 rad, (C) -0.15 w|w|, (D) constant -pi/2 do not
band = (np.abs(om) <= 20)
xg = np.exp(-(tt - 1) ** 2)
def out16(phase):
    return np.fft.ifft(np.fft.fft(xg) * 2 * np.exp(1j * phase) * band).real
want16 = 2 * np.exp(-(tt - 4) ** 2)
check('Q16: option (B) phase -3w  ->  y = 2 x(t - 3)  (max error)', np.max(np.abs(out16(-3 * om) - want16)), 0.0, 1e-6)
for nm_, ph_ in (('A', -3 * np.sign(om)), ('C', -0.15 * om * np.abs(om)), ('D', -(pi / 2) * np.sign(om))):
    yy = out16(ph_)
    dev = np.max(np.abs(yy - want16))
    resid = []
    for d in np.linspace(-8, 8, 321):                      # best scaled AND delayed copy of the input, any gain
        xd = np.exp(-(tt - 1 - d) ** 2)
        K = np.dot(yy, xd) / np.dot(xd, xd)
        resid.append(np.linalg.norm(yy - K * xd) / np.linalg.norm(yy))
    checkt(f'   option ({nm_}): output differs from 2x(t - 3) by {dev:.2f}; the best K x(t - d) still misses by {100 * min(resid):.0f} % (rms)', dev > 0.3 and min(resid) > 0.1)
Hh = 1 / (1 + 1j)
check('Q17: |H(j1)| 4 = 2.83 (amplitude of the output)', 4 * abs(Hh), 2.8284, 1e-4)
check('Q17: output phase -45 degrees', np.degrees(np.angle(Hh)), -45.0, 1e-9)
check('Q18: Nyquist rate of x^2 (components at 100 and 250 Hz) = 1000 Hz', 2 * top_freq(xn_ ** 2), 1000.0, 2.0)
check('Q19: 7 kHz sampled at 10 kHz is reconstructed at 3 kHz', alias(7.0, 10.0), 3.0, 1e-12)
print('    Q20: (B) and (D) true; (A) false (fs = 2B is not enough: section 6); (C) false (the output is x(t), not x(t - tau): 2025 Q38 check in section 6)')

print(f'\nALL CHECKS PASSED  ({N_OK} checks)')
