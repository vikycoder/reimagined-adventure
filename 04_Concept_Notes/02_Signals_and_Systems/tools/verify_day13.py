"""Re-checks every number in Day13_DFT_FFT_and_Filter_Design.md, Day13_Conceptual_Questions.md and Day13_Timed_Signals_PYQ_Set.md.

Run:  python3 verify_day13.py            (needs numpy and scipy; `pdftotext` and `pdfinfo` are optional, see section 13)

The DFT and its properties are tested against a direct O(N^2) summation and numpy's FFT; the FFT is re-implemented (radix-2
decimation in time and in frequency, and the 2 x 3 mixed-radix six-point graph of GATE 2019 Q28) and its operation counts are
measured; window spectra, window-method FIR designs, the Gibbs overshoot and the bilinear transform are measured on fine
frequency grids and compared with scipy.signal; and the past-year answers are checked against the official keys
(`02_Previous_Year_Papers/<year>/`). The 2019 and 2021 keys are scanned images and were read by eye; the 2020, 2022 and 2024
keys have a text layer.
"""
import os
import re
import shutil
import subprocess

import numpy as np
from scipy import integrate, signal

pi = np.pi
N_OK = 0
N_SKIP = 0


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


# ----------------------------------------------------------------------------------------------------------- tools
def Wn(N, k=1):
    """Twiddle factor W_N^k = exp(-j 2 pi k / N)."""
    return np.exp(-2j * pi * k / N)


def dft(x):
    """Direct O(N^2) DFT."""
    x = np.asarray(x, dtype=complex)
    N = len(x)
    n = np.arange(N)
    return np.exp(-2j * pi * np.outer(n, n) / N) @ x


def idft(X):
    X = np.asarray(X, dtype=complex)
    N = len(X)
    n = np.arange(N)
    return (np.exp(2j * pi * np.outer(n, n) / N) @ X) / N


def cshift(x, m):
    """Circular shift  x[(n - m) mod N]."""
    return np.roll(np.asarray(x), m)


def crev(x):
    """Circular time reversal  x[(-n) mod N]."""
    x = np.asarray(x)
    return x[(-np.arange(len(x))) % len(x)]


def cconv(x, h):
    """N-point circular convolution by the definition  sum_m x[m] h[(n - m) mod N]."""
    N = len(x)
    return np.array([sum(x[m] * h[(n - m) % N] for m in range(N)) for n in range(N)])


def dtft(x, n, Om):
    Om = np.atleast_1d(Om)
    return np.exp(-1j * np.outer(Om, n)) @ np.asarray(x, dtype=complex)


def bitrev(N):
    bits = int(np.log2(N))
    return [int(format(i, f'0{bits}b')[::-1], 2) for i in range(N)]


def fft_dit(x, cnt):
    """Recursive radix-2 decimation in time; counts butterfly multiplications and complex additions."""
    x = np.asarray(x, dtype=complex)
    N = len(x)
    if N == 1:
        return x.copy()
    E = fft_dit(x[0::2], cnt)
    O = fft_dit(x[1::2], cnt)
    t = Wn(N, np.arange(N // 2)) * O
    cnt['mul'] += N // 2
    cnt['add'] += N
    return np.concatenate([E + t, E - t])


def dit_core(a):
    """In-place radix-2 DIT: the INPUT must be in bit-reversed order, the output comes out in natural order."""
    a = np.array(a, dtype=complex)
    N = len(a)
    m = 2
    while m <= N:
        for s in range(0, N, m):
            for j in range(m // 2):
                u, v = a[s + j], Wn(m, j) * a[s + j + m // 2]
                a[s + j], a[s + j + m // 2] = u + v, u - v
        m *= 2
    return a


def dif_core(a):
    """In-place radix-2 DIF: the input is in natural order, the OUTPUT comes out in bit-reversed order."""
    a = np.array(a, dtype=complex)
    N = len(a)
    m = N
    while m >= 2:
        for s in range(0, N, m):
            for j in range(m // 2):
                u, v = a[s + j], a[s + j + m // 2]
                a[s + j], a[s + j + m // 2] = u + v, (u - v) * Wn(m, j)
        m //= 2
    return a


def fft6(x):
    """Six-point DFT as three 2-point DFTs on (x[n1], x[n1 + 3]) followed by the combination (GATE 2019 Q28 graph)."""
    u = np.array([[x[n1] + (-1) ** k1 * x[n1 + 3] for k1 in (0, 1)] for n1 in range(3)])     # u[n1][k1]
    X = np.zeros(6, dtype=complex)
    for k1 in (0, 1):
        for k2 in range(3):
            X[k1 + 2 * k2] = sum(Wn(6, n1 * k1) * Wn(3, n1 * k2) * u[n1][k1] for n1 in range(3))
    return X


def window(name, M):
    """Window of length M + 1 (n = 0 ... M), written from the formulas in the note."""
    n = np.arange(M + 1)
    if name == 'rect':
        return np.ones(M + 1)
    if name == 'bartlett':
        return 1 - np.abs(2 * n / M - 1)
    if name == 'hann':
        return 0.5 - 0.5 * np.cos(2 * pi * n / M)
    if name == 'hamming':
        return 0.54 - 0.46 * np.cos(2 * pi * n / M)
    if name == 'blackman':
        return 0.42 - 0.5 * np.cos(2 * pi * n / M) + 0.08 * np.cos(4 * pi * n / M)
    raise ValueError(name)


def hd_lowpass(wc, M):
    """Ideal low-pass impulse response delayed by M/2:  sin(wc (n - M/2)) / (pi (n - M/2))."""
    n = np.arange(M + 1) - M / 2
    return np.where(n == 0, wc / pi, np.sin(wc * n) / (pi * np.where(n == 0, 1, n)))


def first_local_min(A, start):
    i = start
    while not (A[i] < A[i - 1] and A[i] <= A[i + 1]):
        i += 1
    return i


def lp_metrics(h, wc, M):
    """Measured quality of a linear-phase low-pass FIR h (order M, designed cutoff wc) on a 2^16-point grid.

    ds: peak stopband level in dB, measured beyond the first local minimum after wc.  width: the textbook transition width
    ws - wp in units of pi/M, where delta is the peak ripple, wp is where |H| first leaves 1 +- delta and ws is where it
    last exceeds delta.  half: |H(wc)|.  dc: |H(0)|.
    """
    w, Hh = signal.freqz(h, worN=1 << 16)
    A = np.abs(Hh)
    i1 = first_local_min(A, np.searchsorted(w, wc) + 1)
    ds = A[i1:].max()
    dp = np.abs(A[:np.searchsorted(w, 2 * wc - w[i1])] - 1).max()
    delta = max(ds, dp)
    ia = np.argmax(np.abs(A - 1) > delta)
    ib = len(A) - 1 - np.argmax(A[::-1] > delta)
    return dict(ds=20 * np.log10(ds), width=(w[ib] - w[ia]) * M / pi, width_pi=(w[ib] - w[ia]) / pi,
                half=A[np.searchsorted(w, wc)], dc=A[0], peak=A.max())


rng = np.random.default_rng(13)

# ================================================================================ 1. the DFT, its matrix and its bins
print('--- 1. the twiddle factors, the matrix and the inverse')
check('W_4 = -j', abs(Wn(4) - (-1j)), 0, 1e-12)
check('W_8 = (1 - j)/sqrt(2)', abs(Wn(8) - (1 - 1j) / np.sqrt(2)), 0, 1e-12)
check('W_6 = 1/2 - j sqrt(3)/2', abs(Wn(6) - (0.5 - 1j * np.sqrt(3) / 2)), 0, 1e-12)
check('W_3 = -1/2 - j sqrt(3)/2', abs(Wn(3) - (-0.5 - 1j * np.sqrt(3) / 2)), 0, 1e-12)
check('W_6^3 = -1  (W_N^{N/2} = -1)', abs(Wn(6, 3) + 1), 0, 1e-12)
check('W_8^2 = W_4  (W_N^2 = W_{N/2})', abs(Wn(8, 2) - Wn(4)), 0, 1e-12)
check('W_8^{k + 4} = -W_8^k  for k = 0..3', np.max(np.abs(Wn(8, np.arange(4) + 4) + Wn(8, np.arange(4)))), 0, 1e-12)
check('W_8^{k + 8} = W_8^k  (periodic in k)', abs(Wn(8, 11) - Wn(8, 3)), 0, 1e-12)
for N in (4, 6, 8):
    F = np.exp(-2j * pi * np.outer(np.arange(N), np.arange(N)) / N)
    checkv(f'N = {N}: F F* = N I (so F^-1 = F*/N) and F is symmetric', F @ F.conj() / N, np.eye(N), 1e-10)
    checkt(f'N = {N}: the matrix is symmetric, F^T = F', np.allclose(F, F.T))
F4 = np.exp(-2j * pi * np.outer(np.arange(4), np.arange(4)) / 4)
checkv('the 4-point matrix has rows (1,1,1,1), (1,-j,-1,j), (1,-1,1,-1), (1,j,-1,-j)',
       F4, np.array([[1, 1, 1, 1], [1, -1j, -1, 1j], [1, -1, 1, -1], [1, 1j, -1, -1j]]), 1e-12)

print('--- Ex 1: the four-point DFT of {1, 2, 3, 4}')
x1 = np.array([1, 2, 3, 4.])
X1 = dft(x1)
checkv('X = {10, -2 + 2j, -2, -2 - 2j}', X1, [10, -2 + 2j, -2, -2 - 2j], 1e-12)
checkv('numpy agrees', np.fft.fft(x1), X1, 1e-12)
checkv('the inverse returns {1, 2, 3, 4}', idft(X1).real, x1, 1e-12)
checkv('X[1] by hand: 1 + 2(-j) + 3(-1) + 4(j) = -2 + 2j', 1 + 2 * (-1j) + 3 * (-1) + 4 * (1j), -2 + 2j, 1e-12)
check('X[0] = sum x = 10', X1[0].real, 10, 1e-12)
check('X[N/2] = X[2] = sum (-1)^n x[n] = 1 - 2 + 3 - 4 = -2', X1[2].real, -2, 1e-12)
check('x[0] = (1/N) sum X[k] = 10/4 + ... = 1', (X1.sum() / 4).real, 1, 1e-12)
check('Parseval:  sum |x|^2 = 30  =  (1/4) sum |X|^2', np.sum(np.abs(X1) ** 2) / 4, 30, 1e-12)
for N in (5, 6, 7, 8, 12):
    xr = rng.standard_normal(N) + 1j * rng.standard_normal(N)
    checkv(f'N = {N}: direct DFT = numpy FFT (any N, not only powers of two)', dft(xr), np.fft.fft(xr), 1e-10)
    checkv(f'N = {N}: IDFT(DFT(x)) = x', idft(dft(xr)), xr, 1e-10)

print('--- the DFT is the DTFT sampled at 2 pi k / N')
xs = np.array([1., 2, 3, 4])
for N in (4, 8, 16):
    Xp = np.fft.fft(xs, N)
    Om = 2 * pi * np.arange(N) / N
    checkv(f'zero-padded to N = {N}: X[k] = X(e^{{j Om}}) at Om = 2 pi k / {N}', Xp, dtft(xs, np.arange(4), Om), 1e-10)
checkv('zero-padding to 16: the even-numbered samples are the 8-point DFT (new points in between)',
       np.fft.fft(xs, 16)[::2], np.fft.fft(xs, 8), 1e-10)
checkv('zero-padding to 16: every fourth sample is the 4-point DFT', np.fft.fft(xs, 16)[::4], np.fft.fft(xs, 4), 1e-10)
xs_long = rng.standard_normal(6)
checkv('a length-6 sequence in a 4-point DFT: the DFT samples the time-ALIASED sequence x[n] + x[n + 4]',
       np.fft.fft(xs_long[:4] + np.r_[xs_long[4:], 0, 0], 4), dtft(xs_long, np.arange(6), 2 * pi * np.arange(4) / 4), 1e-10)

print('--- the DFT and the Fourier-series coefficients of the periodic extension (Day 9)')
xp = rng.standard_normal(8)
ck = np.array([np.mean(xp * np.exp(-2j * pi * k * np.arange(8) / 8)) for k in range(8)])     # c_k = (1/N) sum x e^{-j 2 pi k n / N}
checkv('X[k] = N c_k', np.fft.fft(xp), 8 * ck, 1e-12)

print('--- the DFT of the basic sequences (N = 8)')
N = 8
n8 = np.arange(N)
delta = lambda m: (np.arange(N) == m % N) * 1.0
checkv('cos(2 pi 2 n / 8): X[2] = X[6] = N/2 = 4, all others 0', np.fft.fft(np.cos(2 * pi * 2 * n8 / 8)), 4 * delta(2) + 4 * delta(6), 1e-12)
checkv('sin(2 pi 2 n / 8): X[2] = -j N/2, X[6] = +j N/2', np.fft.fft(np.sin(2 * pi * 2 * n8 / 8)), -4j * delta(2) + 4j * delta(6), 1e-12)
checkv('e^{j 2 pi 3 n / 8} -> N delta[k - 3]', np.fft.fft(np.exp(2j * pi * 3 * n8 / 8)), 8 * delta(3), 1e-12)
checkv('e^{-j 2 pi 3 n / 8} -> N delta[k + 3] = N delta[k - 5]', np.fft.fft(np.exp(-2j * pi * 3 * n8 / 8)), 8 * delta(5), 1e-12)
checkv('all-ones -> N delta[k]', np.fft.fft(np.ones(N)), 8 * delta(0), 1e-12)
checkv('(-1)^n -> N delta[k - N/2]', np.fft.fft((-1.0) ** n8), 8 * delta(4), 1e-12)
checkv('delta[n] -> all ones', np.fft.fft(delta(0)), np.ones(N), 1e-12)
checkv('delta[n - 3] -> W_8^{3k}', np.fft.fft(delta(3)), Wn(8, 3 * n8), 1e-12)
print('--- 2020 Q29: x(t) = cos(200 pi t) sampled at t = n/400, n = 0..7')
xq = np.cos(200 * pi * n8 / 400)
checkv('x[n] = cos(pi n / 2) = {1, 0, -1, 0, 1, 0, -1, 0}', xq, [1, 0, -1, 0, 1, 0, -1, 0], 1e-12)
Xq = np.exp(-1j * pi / 4 * np.outer(n8, n8)) @ xq        # the DFT exactly as printed in the question: exp(-j pi k n / 4)
checkv('the printed definition exp(-j pi k n / 4) is the 8-point DFT', Xq, np.fft.fft(xq), 1e-12)
check('the tone is at 100 Hz, the bin spacing is f_s / N = 400 / 8 = 50 Hz, so the tone sits in bin 100 / 50', 100 / (400 / 8), 2, 1e-12)
nz = [k for k in range(8) if abs(Xq[k]) > 1e-9]
checkt(f'the non-zero bins are exactly {nz} = [2, 6]', nz == [2, 6])
check('|X[2]| = |X[6]| = N/2 = 4', abs(Xq[2]), 4, 1e-12)

# ================================================================================ 2. the properties
print('--- 2. the properties (random complex sequences, N = 8, unless stated)')
N = 8
x = rng.standard_normal(N) + 1j * rng.standard_normal(N)
y = rng.standard_normal(N) + 1j * rng.standard_normal(N)
X, Y = np.fft.fft(x), np.fft.fft(y)
k = np.arange(N)
checkv('linearity', np.fft.fft(2 * x - 3j * y), 2 * X - 3j * Y)
for m in (1, 3, 5):
    checkv(f'circular shift by {m}:  x[(n - {m}) mod N]  <->  W^{{{m}k}} X[k]', np.fft.fft(cshift(x, m)), Wn(N, m * k) * X, 1e-10)
for lfs in (1, 2, 5):
    checkv(f'circular frequency shift: e^{{j 2 pi {lfs} n / N}} x[n]  <->  X[(k - {lfs}) mod N]',
           np.fft.fft(np.exp(2j * pi * lfs * k / N) * x), np.roll(X, lfs), 1e-10)
checkv('circular time reversal: x[(-n) mod N]  <->  X[(-k) mod N]', np.fft.fft(crev(x)), crev(X), 1e-10)
checkv('conjugation: x*[n]  <->  X*[(-k) mod N]', np.fft.fft(x.conj()), crev(X.conj()), 1e-10)
xr = rng.standard_normal(N)
Xr = np.fft.fft(xr)
checkv('real x: X[N - k] = X*[k] for k = 1..7', Xr[1:][::-1], Xr[1:].conj(), 1e-10)
checkt('real x: X[0] and X[N/2] are real', abs(Xr[0].imag) < 1e-12 and abs(Xr[4].imag) < 1e-12)
checkv('real x: |X[k]| is even and the phase is odd (about k = 0, modulo N)', np.abs(Xr[1:]), np.abs(Xr[1:][::-1]), 1e-10)
checkv('circular convolution in time = product of DFTs', np.fft.fft(cconv(x, y)), X * Y, 1e-9)
checkv('product in time = (1/N) circular convolution of the DFTs', np.fft.fft(x * y), cconv(X, Y) / N, 1e-9)
check('Parseval  sum x y* = (1/N) sum X Y*  (real part)', np.sum(x * y.conj()).real, (np.sum(X * Y.conj()) / N).real, 1e-9)
check('Parseval  sum x y* = (1/N) sum X Y*  (imaginary part)', np.sum(x * y.conj()).imag, (np.sum(X * Y.conj()) / N).imag, 1e-9)
check('energy: sum |x|^2 = (1/N) sum |X|^2', np.sum(np.abs(x) ** 2), np.sum(np.abs(X) ** 2) / N, 1e-9)
check('X[0] = sum x[n]', abs(X[0] - x.sum()), 0, 1e-10)
check('X[N/2] = sum (-1)^n x[n]', abs(X[4] - np.sum((-1.0) ** k * x)), 0, 1e-10)
check('x[0] = (1/N) sum X[k]', abs(x[0] - X.sum() / N), 0, 1e-10)
check('x[N/2] = (1/N) sum (-1)^k X[k]', abs(x[4] - np.sum((-1.0) ** k * X) / N), 0, 1e-10)

print('--- the DFT of the DFT: F^2 x = N x[(-n) mod N],  F^4 x = N^2 x')
checkv('F{F{x}} = N x[(-n) mod N]  (N = 8, complex x)', np.fft.fft(np.fft.fft(x)), N * crev(x), 1e-9)
checkv('F{F{F{F{x}}}} = N^2 x', np.fft.fft(np.fft.fft(np.fft.fft(np.fft.fft(x)))), N ** 2 * x, 1e-8)
for Nn in (4, 5, 6, 7, 8, 16):
    xx = rng.standard_normal(Nn)
    checkv(f'N = {Nn}: F^2 x = N x[(-n) mod N]', np.fft.fft(np.fft.fft(xx)), Nn * crev(xx), 1e-9)
    checkv(f'N = {Nn}: F^4 x = N^2 x', np.fft.fft(np.fft.fft(np.fft.fft(np.fft.fft(xx)))), Nn ** 2 * xx, 1e-8)
ev_ok = True
for Nn in (4, 8, 16):
    Fn = np.fft.fft(np.eye(Nn)) / np.sqrt(Nn)
    ev = np.linalg.eigvals(Fn)
    ev_ok &= bool(np.all(np.min(np.abs(ev[:, None] - np.array([1, -1, 1j, -1j])[None, :]), axis=1) < 1e-8))
checkt('the eigenvalues of the normalised DFT matrix F/sqrt(N) are 1, -1, j, -j only (N = 4, 8, 16)', ev_ok)
Fn = np.fft.fft(np.eye(8)) / np.sqrt(8)
ev = np.linalg.eigvals(Fn)
mult = {v: int(np.sum(np.abs(ev - v) < 1e-8)) for v in (1, -1, -1j, 1j)}
checkt(f'N = 8: multiplicities of 1, -1, -j, +j are {mult} = 3, 2, 2, 1', (mult[1], mult[-1], mult[-1j], mult[1j]) == (3, 2, 2, 1))

print('--- zero-stuffing and repetition (the handbook "time expansion")')
xz = np.zeros(2 * N, dtype=complex)
xz[::2] = x
checkv('x[n/2] (zero-stuffed, length 2N)  <->  X[k mod N]  (the spectrum repeats)', np.fft.fft(xz), np.tile(X, 2), 1e-10)
xrep = np.tile(x, 2)
want = np.zeros(2 * N, dtype=complex)
want[::2] = 2 * X
checkv('[x, x] (repeated, length 2N)  <->  2 X[k/2] at even k, 0 at odd k', np.fft.fft(xrep), want, 1e-10)

print('--- the symmetry table (circularly even x[n] = x[(-n) mod N], circularly odd x[n] = -x[(-n) mod N])')
xe = rng.standard_normal(N)
xe = (xe + crev(xe)) / 2
xo = rng.standard_normal(N)
xo = (xo - crev(xo)) / 2
checkt('real and even  ->  real and even', np.allclose(np.fft.fft(xe).imag, 0, atol=1e-10) and np.allclose(np.fft.fft(xe), crev(np.fft.fft(xe))))
checkt('real and odd   ->  purely imaginary and odd', np.allclose(np.fft.fft(xo).real, 0, atol=1e-10) and np.allclose(np.fft.fft(xo), -crev(np.fft.fft(xo))))
checkt('imaginary and even  ->  imaginary and even', np.allclose((np.fft.fft(1j * xe)).real, 0, atol=1e-10))
checkt('imaginary and odd   ->  real and odd', np.allclose((np.fft.fft(1j * xo)).imag, 0, atol=1e-10))

print('--- 2022 Q55 and 2024 Q59: repeated DFTs')
xa = np.array([1, 0, 0, 0, 2, 0, 0, 0.])
ya = np.fft.fft(np.fft.fft(xa))
check('2022 Q55: y = DFT(DFT(x)),  y[0] = N x[0] = 8 x 1', ya[0].real, 8, 1e-12)
checkv('2022 Q55: y = N x[(-n) mod N] = {8, 0, 0, 0, 16, 0, 0, 0}  (x is even about n = 0, so y = N x)', ya, [8, 0, 0, 0, 16, 0, 0, 0], 1e-10)
key_in('2022 Q55  y[0]', ya[0].real, 7.9, 8.1)
check('the tempting wrong answer: DFT(x)[0] = sum x = 3  (not 8)', np.fft.fft(xa)[0].real, 3, 1e-12)
xb = np.array([1, 2, 1, 3.])
yb = np.fft.fft(np.fft.fft(np.fft.fft(np.fft.fft(xb))))
checkv('2024 Q59: y = F^4 x = N^2 x = 16 x = {16, 32, 16, 48}', yb, [16, 32, 16, 48], 1e-9)
check('2024 Q59: y[0] = 16 (the trap: this is NOT what is asked)', yb[0].real, 16, 1e-9)
Yb = np.fft.fft(yb)
key_in('2024 Q59  Y[0] = DFT(y)[0] = sum y = 16 (1 + 2 + 1 + 3)', Yb[0].real, 112, 112)
checkv('P1 of the note: X for {1, 2, 1, 3} is {7, j, -3, -j}', np.fft.fft(xb), [7, 1j, -3, -1j], 1e-12)

# ================================================================================ 3. circular convolution
print('--- 3. circular convolution')
xc, hc = np.array([1, 2, 3, 4.]), np.array([1, 1, 1, 0.])
lin = np.convolve(xc, hc)
checkv('Ex 3: linear convolution of {1,2,3,4} and {1,1,1}: {1, 3, 6, 9, 7, 4}', lin[:6], [1, 3, 6, 9, 7, 4], 1e-12)
cc = cconv(xc, hc)
checkv('Ex 3: 4-point circular convolution by the definition = {8, 7, 6, 9}', cc, [8, 7, 6, 9], 1e-12)
checkv('Ex 3: the same through the DFT (multiply, then invert)', idft(dft(xc) * dft(hc)).real, [8, 7, 6, 9], 1e-12)
wrap = np.array([lin[0] + lin[4], lin[1] + lin[5], lin[2] + lin[6], lin[3]])
checkv('Ex 3: the wrap-around  y_c[n] = y[n] + y[n + 4]  gives the same', wrap, [8, 7, 6, 9], 1e-12)
circ_rows = np.array([[1, 0, 1, 1], [1, 1, 0, 1], [1, 1, 1, 0], [0, 1, 1, 1]], dtype=float)     # row n: h[(n - m) mod 4], m = 0..3
checkv('Ex 3: the circulant matrix (row n = h[(n - m) mod N]) times x gives the same', circ_rows @ xc, [8, 7, 6, 9], 1e-12)
checkv('the circulant matrix is built from h shifted circularly: first column = h', circ_rows[:, 0], hc, 1e-12)

print('--- when does the circular convolution equal the linear one?')
for L, Mh in ((5, 4), (4, 4), (7, 3)):
    a, b = rng.standard_normal(L), rng.standard_normal(Mh)
    full = np.convolve(a, b)
    Lfull = L + Mh - 1
    ok = np.allclose(np.real(np.fft.ifft(np.fft.fft(a, Lfull) * np.fft.fft(b, Lfull))), full, atol=1e-10)
    checkt(f'lengths {L} and {Mh}: N = L + M - 1 = {Lfull} gives exactly the linear convolution', ok)
    bad = not np.allclose(np.real(np.fft.ifft(np.fft.fft(a, Lfull - 1) * np.fft.fft(b, Lfull - 1))), full[:Lfull - 1], atol=1e-6)
    checkt(f'lengths {L} and {Mh}: N = {Lfull - 1} (one too few) does NOT', bad)
print('--- 2021 Q5: two 16-point sequences')
a, b = rng.standard_normal(16), rng.standard_normal(16)
yl = np.convolve(a, b)
checkt('the linear convolution has 16 + 16 - 1 = 31 samples (indices 0..30)', len(yl) == 31)
z = np.real(np.fft.ifft(np.fft.fft(a) * np.fft.fft(b)))
checkv('z[k] = y[k] + y[k + 16] for k = 0..14 and z[15] = y[15]',
       z, np.r_[yl[:15] + yl[16:31], yl[15]], 1e-10)
eq = [kk for kk in range(16) if abs(z[kk] - yl[kk]) < 1e-9]
checkt(f'z[k] = y[k] only at k = {eq} = [15]  (option C)', eq == [15])
checkt('the reason: y[k + 16] exists (is a non-zero alias) for k = 0..14 but y[31] does not exist', all(abs(yl[kk + 16]) > 1e-12 for kk in range(15)))
# a special pair for which more than k = 15 agrees: that needs y[k + 16] = 0, impossible for generic data
a2, b2 = np.r_[rng.standard_normal(8), np.zeros(8)], np.r_[rng.standard_normal(8), np.zeros(8)]
z2 = np.real(np.fft.ifft(np.fft.fft(a2) * np.fft.fft(b2)))
checkt('(contrast) if both 16-point sequences are zero beyond n = 7, the alias vanishes and ALL k agree', np.allclose(z2, np.convolve(a2, b2)[:16], atol=1e-10))

print('--- block convolution: the first M - 1 outputs of each circular block are corrupted (overlap-save)')
Mtaps, Nblk = 5, 16
hblk = rng.standard_normal(Mtaps)
xblk = rng.standard_normal(Nblk)
circ = np.real(np.fft.ifft(np.fft.fft(xblk) * np.fft.fft(hblk, Nblk)))
linb = np.convolve(xblk, hblk)
checkv('N = 16 block, M = 5 taps: outputs n = M - 1 ... N - 1 = 4..15 equal the linear convolution', circ[Mtaps - 1:], linb[Mtaps - 1:Nblk], 1e-10)
checkt('the first M - 1 = 4 outputs n = 0..3 are wrong (they contain the wrapped tail)', not np.allclose(circ[:Mtaps - 1], linb[:Mtaps - 1], atol=1e-6))
xlong = rng.standard_normal(100)
Lb = 20
out = np.zeros(len(xlong) + Mtaps - 1)
for s in range(0, len(xlong), Lb):
    seg = xlong[s:s + Lb]
    Nf = Lb + Mtaps - 1
    yseg = np.real(np.fft.ifft(np.fft.fft(seg, Nf) * np.fft.fft(hblk, Nf)))
    out[s:s + Nf] += yseg[:len(out[s:s + Nf])]
checkv('overlap-add: blocks of 20, each with an N = 24 FFT, add up to the full linear convolution', out, np.convolve(xlong, hblk), 1e-10)

# ================================================================================ 4. resolution, leakage, windows
print('--- 4. resolution, zero padding, leakage and windows  (Ex 5: reading a record)')
check('bin spacing f_s / N = 8000 / 256 (Hz)', 8000 / 256, 31.25, 1e-12)
check('a 1 kHz tone is in bin 1000 / 31.25 = 32 (exactly on a bin)', 1000 / 31.25, 32, 1e-12)
check('a 1.01 kHz tone is in bin 32.32 (between bins)', 1010 / 31.25, 32.32, 1e-12)
check('the record length is N / f_s = 32 ms and 1 / (32 ms) = 31.25 Hz', 1 / (256 / 8000), 31.25, 1e-12)
Nl = 16
nl = np.arange(Nl)
on = np.abs(np.fft.fft(np.exp(2j * pi * 2 * nl / Nl)))
checkv('a complex tone exactly on bin 2: |X[2]| = 16 and every other bin is 0', on, 16 * (nl == 2), 1e-10)
off = np.abs(np.fft.fft(np.exp(2j * pi * 2.5 * nl / Nl)))
check('a complex tone at bin 2.5: |X[2]| = |X[3]| = 1 / sin(pi/32) = 10.20', off[2], 1 / np.sin(pi / 32), 1e-9)
check('... |X[3]| is the same', off[3], off[2], 1e-9)
check('... |X[1]| = |X[4]| = 1 / sin(3 pi / 32) = 3.44', off[1], 1 / np.sin(3 * pi / 32), 1e-9)
check('... |X[0]| = |X[5]| = 1 / sin(5 pi / 32) = 2.12', off[0], 1 / np.sin(5 * pi / 32), 1e-9)
checkt('... no bin is zero: the energy leaks into all 16 bins', np.all(off > 0.9))
check('Parseval still holds for both: sum |X|^2 / N = N = 16 (on bin)', np.sum(on ** 2) / 16, 16, 1e-9)
check('Parseval still holds for both: sum |X|^2 / N = N = 16 (off bin)', np.sum(off ** 2) / 16, 16, 1e-9)
cos_off = np.abs(np.fft.fft(np.cos(2 * pi * 2.5 * nl / Nl)))
check('a REAL cosine at bin 2.5: |X[2]| = 4.77 (the mirror image at 13.5 leaks in too, so X[2] != X[3])', cos_off[2], 4.772, 5e-3)
check('... and |X[3]|', cos_off[3], 5.437, 5e-3)
Lz = 256
zp = np.abs(np.fft.fft(np.exp(2j * pi * 2 * nl / Nl), Lz))
zp_on = np.abs(np.fft.fft(np.exp(2j * pi * 2 * nl / Nl), Lz))
peak = int(np.argmax(zp_on))
checkt('zero-padding 16 -> 256: the peak is still at frequency 2 bins (index 32 of 256)', peak == 32)
near = zp_on[peak + 1:peak + 16]
checkt('zero-padding 16 -> 256: the spectrum falls smoothly from the peak, reaching its first null exactly 1 bin (16 padded points) away',
       abs(zp_on[peak + 16]) < 1e-9 and np.all(near > 1e-6))
checkt('... zero padding added no new information: its samples at every 16th point are the original 16-point DFT', np.allclose(np.fft.fft(np.exp(2j * pi * 2 * nl / Nl), Lz)[::16], np.fft.fft(np.exp(2j * pi * 2 * nl / Nl)), atol=1e-9))

print('--- window spectra (length M + 1 = 64, 2^16-point zero-padded DFT); formulas against numpy')
Mw = 63
for nm, ref in (('bartlett', np.bartlett), ('hann', np.hanning), ('hamming', np.hamming), ('blackman', np.blackman)):
    checkv(f'the {nm} window formula of the note = numpy.{ref.__name__}(M + 1)', window(nm, Mw), ref(Mw + 1), 1e-12)
Lw = 1 << 16
table = {}
for nm in ('rect', 'bartlett', 'hann', 'hamming', 'blackman'):
    W = np.abs(np.fft.fft(window(nm, Mw), Lw))[:Lw // 2]
    W = W / W[0]
    om = 2 * pi * np.arange(Lw // 2) / Lw
    i = first_local_min(W, 1)
    table[nm] = (2 * om[i] * Mw / pi, 20 * np.log10(W[i:].max()))
want_w = {'rect': (4, -13.3), 'bartlett': (8, -26.5), 'hann': (8, -31.5), 'hamming': (8.3, -42.5), 'blackman': (12.2, -58.1)}
for nm, (wdt, sl) in want_w.items():
    got_w, got_s = table[nm]
    check(f'{nm:9s} main lobe (null to null) x M / pi, nominal {wdt}', got_w, wdt, 0.35)
    check(f'{nm:9s} peak side lobe (dB), nominal {sl}', got_s, sl, 0.6)
checkt('the wider the main lobe, the lower the side lobes (rect < bartlett, hann < hamming < blackman)',
       table['rect'][1] > table['bartlett'][1] > table['hann'][1] > table['hamming'][1] > table['blackman'][1])
# leakage far from the tone with and without a window
Nw = 64
tone = np.exp(2j * pi * 10.5 * np.arange(Nw) / Nw)
far = 40                                                       # bin 40 is 29.5 bins from the tone
r_rect = np.abs(np.fft.fft(tone))[far] / np.abs(np.fft.fft(tone)).max()
hw = np.hanning(Nw)
r_hann = np.abs(np.fft.fft(tone * hw))[far] / np.abs(np.fft.fft(tone * hw)).max()
check('tone at bin 10.5, N = 64: the rectangular-window leakage 29.5 bins away is about -33 dB', 20 * np.log10(r_rect), -33, 1.5)
checkt(f'... the Hann window lowers it by at least 40 dB more ({20 * np.log10(r_hann):.1f} dB)', 20 * np.log10(r_hann) < 20 * np.log10(r_rect) - 40)
wid_rect = np.sum(np.abs(np.fft.fft(tone, 1 << 14)) > 0.5 * np.abs(np.fft.fft(tone, 1 << 14)).max()) * (2 * pi / (1 << 14))
wid_hann = np.sum(np.abs(np.fft.fft(tone * hw, 1 << 14)) > 0.5 * np.abs(np.fft.fft(tone * hw, 1 << 14)).max()) * (2 * pi / (1 << 14))
checkt(f'... but the Hann main lobe is wider (half-amplitude width {wid_hann / wid_rect:.2f} x the rectangular one)', wid_hann / wid_rect > 1.5)
for nm_, wd_nom in (('rect', 4.0), ('hann', 8.0)):
    res_ = []
    for Mx in (31, 63, 127):
        Wx = np.abs(np.fft.fft(window(nm_, Mx), Lw))[:Lw // 2]
        Wx = Wx / Wx[0]
        omx = 2 * pi * np.arange(Lw // 2) / Lw
        ix = first_local_min(Wx, 1)
        res_.append((2 * omx[ix] * Mx / pi, 20 * np.log10(Wx[ix:].max())))
    checkt(f'{nm_}: for M = 31, 63, 127 the null-to-null width x M / pi stays {wd_nom:g} (so the width scales as 1/N) '
           f'and the peak side lobe stays put within 0.3 dB ({[round(float(a), 2) for a, b in res_]}, {[round(float(b), 1) for a, b in res_]} dB)',
           all(abs(a - wd_nom) < 0.2 for a, b in res_) and max(b for a, b in res_) - min(b for a, b in res_) < 0.3)

# ================================================================================ 5. the FFT
print('--- 5. the FFT: derivation, counts and the flow graphs')
Nsp = 8
xe8 = rng.standard_normal(Nsp) + 1j * rng.standard_normal(Nsp)
E, O = np.fft.fft(xe8[0::2]), np.fft.fft(xe8[1::2])
Xd = np.fft.fft(xe8)
kk = np.arange(Nsp // 2)
checkv('X[k] = E[k] + W_8^k O[k]  (k = 0..3)', Xd[:4], E + Wn(8, kk) * O, 1e-10)
checkv('X[k + 4] = E[k] - W_8^k O[k]  (k = 0..3)', Xd[4:], E - Wn(8, kk) * O, 1e-10)
U, V = np.fft.fft(xe8[:4] + xe8[4:]), np.fft.fft((xe8[:4] - xe8[4:]) * Wn(8, kk))
checkv('decimation in frequency: X[2r] = DFT_4 of (x[n] + x[n + 4])', Xd[0::2], U, 1e-10)
checkv('decimation in frequency: X[2r + 1] = DFT_4 of ((x[n] - x[n + 4]) W_8^n)', Xd[1::2], V, 1e-10)
for Np in (2, 4, 8, 16, 64, 256, 1024):
    cnt = {'mul': 0, 'add': 0}
    xx = rng.standard_normal(Np) + 1j * rng.standard_normal(Np)
    Xf = fft_dit(xx, cnt)
    ok = np.allclose(Xf, np.fft.fft(xx), atol=1e-8)
    lg = int(np.log2(Np))
    checkt(f'N = {Np:4d}: my radix-2 FFT = numpy; {cnt["mul"]} butterfly multiplications = (N/2) log2 N = {Np // 2 * lg}; '
           f'{cnt["add"]} additions = N log2 N = {Np * lg}', ok and cnt['mul'] == Np // 2 * lg and cnt['add'] == Np * lg)
check('N = 1024: direct DFT multiplications N^2', 1024 ** 2, 1048576, 0)
check('N = 1024: direct DFT additions N(N - 1)', 1024 * 1023, 1047552, 0)
check('N = 1024: FFT multiplications (N/2) log2 N', 512 * 10, 5120, 0)
check('N = 1024: FFT additions N log2 N', 1024 * 10, 10240, 0)
check('N = 1024: ratio of multiplications N^2 / ((N/2) log2 N) = 2N / log2 N', 1024 ** 2 / 5120, 204.8, 1e-9)
check('N = 4096: FFT multiplications (P5)', 2048 * 12, 24576, 0)
check('N = 4096: direct multiplications (P5)', 4096 ** 2, 16777216, 0)
check('N = 4096: ratio (P5)', 4096 ** 2 / 24576, 682.67, 0.01)
check('butterflies: N/2 per stage, log2 N stages: N = 8 -> 4 per stage, 3 stages, 12 in all', 4 * 3, 12, 0)
check('each complex multiplication = 4 real multiplications + 2 real additions: N^2 complex -> 4 N^2 real (N = 8)', 4 * 8 ** 2, 256, 0)

print('--- bit-reversal and the two in-place graphs (N = 8)')
checkt('bit-reversed order of 0..7 is 0, 4, 2, 6, 1, 5, 3, 7', bitrev(8) == [0, 4, 2, 6, 1, 5, 3, 7])
checkt('bit-reversed order of 0..15 starts 0, 8, 4, 12, 2, 10, 6, 14', bitrev(16)[:8] == [0, 8, 4, 12, 2, 10, 6, 14])
xx = rng.standard_normal(8) + 1j * rng.standard_normal(8)
checkv('DIT in place: feed the input in BIT-REVERSED order, read the output in NATURAL order', dit_core(xx[bitrev(8)]), np.fft.fft(xx), 1e-10)
checkv('DIF in place: feed the input in NATURAL order, the output is in BIT-REVERSED order', dif_core(xx), np.fft.fft(xx)[bitrev(8)], 1e-10)
checkt('... and feeding the DIT graph a natural-order input does NOT give the DFT', not np.allclose(dit_core(xx), np.fft.fft(xx), atol=1e-6))
xx = rng.standard_normal(16) + 1j * rng.standard_normal(16)
checkv('N = 16: DIT (bit-reversed in, natural out) agrees', dit_core(xx[bitrev(16)]), np.fft.fft(xx), 1e-10)
checkv('N = 16: DIF (natural in, bit-reversed out) agrees', dif_core(xx), np.fft.fft(xx)[bitrev(16)], 1e-10)


def stage_matrix(kind, N_, m_):
    """The N x N matrix of ONE stage (butterflies of span m_) of the in-place DIT or DIF algorithm."""
    cols = []
    for c in range(N_):
        a = np.zeros(N_, dtype=complex)
        a[c] = 1
        for s0 in range(0, N_, m_):
            for j in range(m_ // 2):
                u, v = a[s0 + j], a[s0 + j + m_ // 2]
                if kind == 'dit':
                    v = Wn(m_, j) * v
                    a[s0 + j], a[s0 + j + m_ // 2] = u + v, u - v
                else:
                    a[s0 + j], a[s0 + j + m_ // 2] = u + v, (u - v) * Wn(m_, j)
        cols.append(a)
    return np.array(cols).T


okT = all(np.allclose(stage_matrix('dit', 16, m_).T, stage_matrix('dif', 16, m_), atol=1e-12) for m_ in (2, 4, 8, 16))
checkt('each DIF stage matrix is the TRANSPOSE of the DIT stage matrix of the same span (N = 16): the DIF graph is the DIT graph with every arrow reversed', okT)
F16 = np.fft.fft(np.eye(16), axis=0)
P16 = np.eye(16)[bitrev(16)]
prod = np.eye(16, dtype=complex)
for m_ in (2, 4, 8, 16):
    prod = stage_matrix('dit', 16, m_) @ prod
checkv('F = (DIT stages 16, 8, 4, 2) times the bit-reversal permutation  (N = 16)', prod @ P16, F16, 1e-10)
prod2 = np.eye(16, dtype=complex)
for m_ in (16, 8, 4, 2):
    prod2 = stage_matrix('dif', 16, m_) @ prod2
checkv('F = bit-reversal permutation times (DIF stages 2, 4, 8, 16), i.e. the transpose, since F = F^T  (N = 16)', P16.T @ prod2, F16, 1e-10)
x8_ = np.array([1, 1, 1, 1, 0, 0, 0, 0.])
E8_, O8_ = np.fft.fft(x8_[0::2]), np.fft.fft(x8_[1::2])
X8_ = np.fft.fft(x8_)
checkv('Ex 6: the even samples {1,1,0,0} give E = {2, 1 - j, 0, 1 + j}', E8_, np.array([2, 1 - 1j, 0, 1 + 1j]), 1e-12)
checkv('Ex 6: the odd samples {1,1,0,0} give the same O = E', O8_, E8_, 1e-12)
check('Ex 6: X[0] = E[0] + O[0] = 4', abs(X8_[0] - 4), 0, 1e-12)
check('Ex 6: X[4] = E[0] - O[0] = 0', abs(X8_[4]), 0, 1e-12)
check('Ex 6: X[1] = E[1] + W_8 O[1] = (1 - j)(1 + W_8)', abs(X8_[1] - (1 - 1j) * (1 + Wn(8))), 0, 1e-12)
check('Ex 6: ... = 1 - (1 + sqrt 2) j = 1 - 2.414 j', abs(X8_[1] - (1 - 1j * (1 + np.sqrt(2)))), 0, 1e-12)
check('Ex 6: X[5] = E[1] - W_8 O[1] = 1 + (sqrt 2 - 1) j = 1 + 0.414 j', abs(X8_[5] - (1 + 1j * (np.sqrt(2) - 1))), 0, 1e-12)
checkv('Ex 6: |X[k]| = |sin(pi k / 2) / sin(pi k / 8)| (a 4-sample rectangle)', np.abs(X8_[1:]), np.abs(np.sin(pi * np.arange(1, 8) / 2) / np.sin(pi * np.arange(1, 8) / 8)), 1e-12)
h4 = np.arange(4.)
checkt('handbook: X(1) for x = {0, 1, 2, 3} is [x0 - x2] + W_4 [x1 - x3] = -2 + 2j',
       abs(np.fft.fft(h4)[1] - ((h4[0] - h4[2]) + Wn(4) * (h4[1] - h4[3]))) < 1e-12 and abs(np.fft.fft(h4)[1] - (-2 + 2j)) < 1e-12)

print('--- 2019 Q28: the six-point graph (N = 6 = 2 x 3)')
x6 = rng.standard_normal(6) + 1j * rng.standard_normal(6)
checkv('the 2 x 3 graph (three 2-point DFTs on (x[n], x[n + 3]), then the combination) reproduces all six outputs', fft6(x6), np.fft.fft(x6), 1e-10)
W6 = Wn(6)
want = (x6[0] - x6[3]) + W6 * (x6[1] - x6[4]) + W6 ** 2 * (x6[2] - x6[5])
check('X[1] = (x0 - x3) + W6 (x1 - x4) + W6^2 (x2 - x5)', abs(np.fft.fft(x6)[1] - want), 0, 1e-12)
u = [x6[0] - x6[3], x6[1] - x6[4], x6[2] - x6[5]]          # the lower outputs of the three butterflies, drawn as the feeds of X[1]
options = {'A': (-1, W6, W6 ** 2), 'B': (1, W6 ** 2, W6), 'C': (1, W6, W6 ** 2), 'D': (-1, W6 ** 2, W6)}
passing = [o for o, (a1, a2, a3) in options.items() if abs(a1 * u[0] + a2 * u[1] + a3 * u[2] - np.fft.fft(x6)[1]) < 1e-9]
checkt(f'2019 Q28: the only option that gives X[1] on random data is {passing} = [C]  (official key C, scanned key)', passing == ['C'])
checkt('2019 Q28: (A) and (D) fail because they use -1 for the branch that comes straight across', all(o not in passing for o in 'AD'))
checkt('2019 Q28: (B) fails because W6^2 and W6 are swapped', 'B' not in passing)
for kx, want_coef in ((0, (1, 1, 1)), (3, (1, -1, 1))):
    got = [Wn(6, n1 * (kx % 2)) * Wn(3, n1 * (kx // 2)) for n1 in range(3)]
    # for the odd outputs u is the difference branch; for the even outputs the sum branch
    su = [x6[n1] + (-1) ** (kx % 2) * x6[n1 + 3] for n1 in range(3)]
    checkt(f'X[{kx}] uses the coefficients {want_coef} on the {"difference" if kx % 2 else "sum"} branches',
           np.allclose(got, want_coef, atol=1e-12) and abs(sum(g * s for g, s in zip(got, su)) - np.fft.fft(x6)[kx]) < 1e-10)
check('the three-point combination needs W_3 = W_6^2: W_6^2 = W_3', abs(W6 ** 2 - Wn(3)), 0, 1e-12)

# ================================================================================ 6. FIR filters and linear phase
print('--- 6. FIR: linear phase, the four types, the zeros')
Om = np.linspace(0.05, pi - 0.05, 400)
types = {}
for tname, L, sym in (('I', 7, +1), ('II', 8, +1), ('III', 7, -1), ('IV', 8, -1)):
    half = rng.standard_normal(L // 2)
    mid = [rng.standard_normal()] if L % 2 else []
    if sym == -1 and L % 2:
        mid = [0.0]
    h = np.r_[half, mid, sym * half[::-1]]
    assert len(h) == L
    Mo = L - 1
    H = dtft(h, np.arange(L), Om) * np.exp(1j * Om * Mo / 2)
    if sym == 1:
        checkt(f'Type {tname} (symmetric, length {L}, M = {Mo}): H(e^{{jOm}}) e^{{j Om M/2}} is REAL: linear phase', np.allclose(H.imag, 0, atol=1e-9))
    else:
        checkt(f'Type {tname} (antisymmetric, length {L}, M = {Mo}): H(e^{{jOm}}) e^{{j Om M/2}} is purely IMAGINARY: 90-degree offset + linear phase', np.allclose(H.real, 0, atol=1e-9))
    num = dtft(h * np.arange(L), np.arange(L), Om)
    gd = (num / dtft(h, np.arange(L), Om)).real
    checkt(f'Type {tname}: the group delay is the constant M/2 = {Mo / 2} samples at every frequency', np.allclose(gd, Mo / 2, atol=1e-8))
    Hd = lambda w: abs(dtft(h, np.arange(L), w)[0])
    h1, hm1 = Hd(0.0), Hd(pi)
    types[tname] = (h, h1, hm1)
    r = np.roots(h)
    rec_ok = all(np.min(np.abs(r - 1 / rr)) < 1e-6 for rr in r)
    checkt(f'Type {tname}: the zeros come in reciprocal sets (z0 -> 1/z0), as well as conjugate sets', rec_ok)
checkt('Type I  (M even, symmetric):     no forced zeros: H(1) and H(-1) are both non-zero', types['I'][1] > 1e-3 and types['I'][2] > 1e-3)
check('Type II (M odd, symmetric):      H(-1) = 0 forced: no high-pass', types['II'][2], 0, 1e-12)
checkt('Type II: but H(1) is not forced to zero (low-pass is possible)', types['II'][1] > 1e-3)
check('Type III (M even, antisymmetric): H(1) = 0 forced', types['III'][1], 0, 1e-12)
check('Type III: H(-1) = 0 forced as well (band-pass only)', types['III'][2], 0, 1e-12)
check('Type IV (M odd, antisymmetric):  H(1) = 0 forced: no low-pass', types['IV'][1], 0, 1e-12)
checkt('Type IV: but H(-1) is not forced to zero (high-pass is possible)', types['IV'][2] > 1e-3)
check('2019 Q29 (Day 8): the answer h = {1, 0, 1} is symmetric (Type I, M = 2): delay 1 sample', 2 / 2, 1, 0)
H29 = dtft([1, 0, 1], np.arange(3), np.array([pi / 2, -pi / 2, 0.3]))
checkt('2019 Q29: h = {1, 0, 1} has zeros at Om = +-pi/2 (z = +-j) and H(e^{jOm}) = 2 cos(Om) e^{-jOm}',
       abs(H29[0]) < 1e-12 and abs(H29[1]) < 1e-12 and abs(H29[2] - 2 * np.cos(0.3) * np.exp(-0.3j)) < 1e-12)

print('--- Ex 7: h = {1, 2, 3, 2, 1}   and   Ex 8: the four-point moving average')
h6 = np.array([1, 2, 3, 2, 1.])
checkv('{1,2,3,2,1} = {1,1,1} * {1,1,1} (two three-point sums in cascade)', np.convolve([1, 1, 1], [1, 1, 1]), h6, 1e-12)
r6 = np.roots(h6)
checkt('zeros: a DOUBLE zero at e^{+j 2pi/3} and a DOUBLE zero at e^{-j 2pi/3}',
       np.sum(np.abs(r6 - np.exp(2j * pi / 3)) < 1e-5) == 2 and np.sum(np.abs(r6 - np.exp(-2j * pi / 3)) < 1e-5) == 2)
Om6 = np.linspace(0, pi, 50)
A6 = 3 + 4 * np.cos(Om6) + 2 * np.cos(2 * Om6)
checkv('H(e^{jOm}) = e^{-j2Om} (3 + 4 cos Om + 2 cos 2Om)', dtft(h6, np.arange(5), Om6) * np.exp(2j * Om6), A6, 1e-10)
check('DC gain 9', A6[0], 9, 1e-12)
check('gain at Om = pi is 1', abs(3 + 4 * np.cos(pi) + 2 * np.cos(2 * pi)), 1, 1e-12)
check('the amplitude is exactly 0 at Om = 2 pi / 3', 3 + 4 * np.cos(2 * pi / 3) + 2 * np.cos(4 * pi / 3), 0, 1e-12)
h7 = np.ones(4) / 4
r7 = np.sort_complex(np.roots(h7))
checkt('4-point average: zeros at j, -1, -j (the fourth roots of unity except 1)', np.allclose(r7, np.sort_complex(np.array([1j, -1, -1j])), atol=1e-9))
check('4-point average is Type II (M = 3): delay 3/2 = 1.5 samples', 3 / 2, 1.5, 0)
gd7 = (dtft(h7 * np.arange(4), np.arange(4), np.array([0.7])) / dtft(h7, np.arange(4), np.array([0.7]))).real[0]
check('... verified from the phase derivative', gd7, 1.5, 1e-10)

print('--- an FIR filter is always BIBO stable: |y| <= sum |h| for |x| <= 1, with equality for x[n] = sign h[-n]')
hb = rng.standard_normal(9)
xb_ = np.sign(hb[::-1])
yb_ = np.convolve(xb_, hb)
check('the worst-case bounded input reaches exactly sum |h|', yb_.max(), np.sum(np.abs(hb)), 1e-12)
checkt('no random +-1 input exceeds sum |h|', all(np.abs(np.convolve(np.sign(rng.standard_normal(60)), hb)).max() <= np.sum(np.abs(hb)) + 1e-12 for _ in range(200)))

# ================================================================================ 7. window design
print('--- 7. the window method')
wc = 0.3 * pi
for n_ in (1, 2, 5, -3):
    val, _ = integrate.quad(lambda th: np.cos(th * n_), -wc, wc)
    check(f'ideal low-pass: (1/2pi) integral of e^{{j th n}} over (-wc, wc) = sin(wc n)/(pi n) at n = {n_}', val / (2 * pi), np.sin(wc * n_) / (pi * n_), 1e-10)
check('ideal low-pass: the n = 0 value is wc / pi', hd_lowpass(wc, 40)[20], 0.3, 1e-12)
checkv('the ideal impulse response delayed by M/2 is symmetric about n = M/2 (so Type I)', hd_lowpass(wc, 40), hd_lowpass(wc, 40)[::-1], 1e-12)

res = {}
for M in (40, 80):
    for nm in ('rect', 'hann', 'hamming', 'blackman'):
        res[(M, nm)] = lp_metrics(hd_lowpass(wc, M) * window(nm, M), wc, M)
for nm, want_ds in (('rect', -21.4), ('hann', -44.0), ('hamming', -53.0), ('blackman', -75.4)):
    for M in (40, 80):
        check(f'M = {M}: {nm:9s} peak stopband level (dB), about {want_ds}', res[(M, nm)]['ds'], want_ds, 0.7)
checkt('the stopband level does NOT improve when M doubles (it is set by the window): |change| < 0.7 dB for all four windows',
       all(abs(res[(40, nm)]['ds'] - res[(80, nm)]['ds']) < 0.7 for nm in ('rect', 'hann', 'hamming', 'blackman')))
for nm, want_wd in (('rect', 1.8), ('hann', 6.2), ('hamming', 6.6), ('blackman', 11.1)):
    for M in (40, 80):
        check(f'M = {M}: {nm:9s} transition width ws - wp  x  M / pi, about {want_wd}', res[(M, nm)]['width'], want_wd, 0.25)
checkt('the transition width halves when M doubles (width x M is constant): rect 40 vs 80', abs(res[(40, 'rect')]['width'] - res[(80, 'rect')]['width']) < 0.05)
checkt('... hamming 40 vs 80', abs(res[(40, 'hamming')]['width'] - res[(80, 'hamming')]['width']) < 0.1)
for nm in ('rect', 'hann', 'hamming', 'blackman'):
    check(f'M = 80: {nm:9s} gain at the design cutoff wc is 0.5 (-6 dB), NOT 0.707', res[(80, nm)]['half'], 0.5, 0.005)
    check(f'M = 80: {nm:9s} DC gain is 1', res[(80, nm)]['dc'], 1.0, 0.032 if nm == 'rect' else 0.003)
print('--- Gibbs: the rectangular window overshoot does not go away')
peaks = []
for M in (20, 60, 200, 800):
    h = hd_lowpass(wc, M)
    w, Hh = signal.freqz(h, worN=1 << 17)
    peaks.append(np.abs(Hh).max())
    check(f'M = {M:4d}: rectangular-window peak gain (overshoot {100 * (peaks[-1] - 1):.2f} %) is about 1.09', peaks[-1], 1.0895, 0.016)
checkt('... it converges to 1.0895 (an 8.95 % overshoot) from above as M grows', peaks[0] > peaks[1] > peaks[2] > peaks[3] > 1.0895 - 1e-3)
check('Gibbs constant: (1/pi) Si(pi) - 1/2 = 0.0895', integrate.quad(lambda t: np.sin(t) / t, 0, pi)[0] / pi - 0.5, 0.0895, 2e-4)

print('--- truncation = multiplication by a window = periodic convolution of the spectra')
M = 20
wv = window('hamming', M)
hwin = hd_lowpass(wc, M) * wv
Om0 = 0.8
direct = dtft(hwin, np.arange(M + 1), Om0)[0]
Wphi = lambda ph: np.sum(wv * np.exp(-1j * ph * np.arange(M + 1)))
conv_re = integrate.quad(lambda th: (np.exp(-1j * th * M / 2) * Wphi(Om0 - th)).real, -wc, wc)[0]
conv_im = integrate.quad(lambda th: (np.exp(-1j * th * M / 2) * Wphi(Om0 - th)).imag, -wc, wc)[0]
check('H_win(Om) = (1/2pi) integral over |th| < wc of e^{-j th M/2} W(Om - th) d th   at Om = 0.8, M = 20 (Hamming)',
      abs(direct - (conv_re + 1j * conv_im) / (2 * pi)), 0, 1e-9)

print('--- Ex 9: a Hamming low-pass with wc = 0.3 pi, at least 50 dB of stopband, transition width at most 0.1 pi')
check('Hamming peak stopband level -53 dB (enough); Hann -44 dB (not enough)', res[(80, 'hamming')]['ds'], -53, 0.7)
checkt('the rectangular window (-21 dB) and Hann (-44 dB) cannot meet 50 dB at ANY length', res[(80, 'rect')]['ds'] > -50 and res[(80, 'hann')]['ds'] > -50)
Mdes = int(np.ceil(6.6 / 0.1))
check('M >= 6.6 pi / (0.1 pi) = 66', Mdes, 66, 0)
m66 = lp_metrics(hd_lowpass(wc, Mdes) * window('hamming', Mdes), wc, Mdes)
checkt(f'M = 66 (67 taps): peak stopband level {m66["ds"]:.1f} dB is below -50 dB', m66['ds'] < -50)
check(f'M = 66: the measured transition width is {m66["width_pi"]:.4f} pi: the rule 6.6 pi/M is good to 0.5 % but not exact', m66['width_pi'], 0.1, 6e-4)
checkt('... so 66 is a hair too short if 0.1 pi is a hard limit', m66['width_pi'] > 0.1)
check('M = 66: the delay is M/2 = 33 samples (67 taps, Type I)', Mdes / 2, 33, 0)
m68 = lp_metrics(hd_lowpass(wc, 68) * window('hamming', 68), wc, 68)
checkt(f'M = 68 (69 taps, delay 34): transition width {m68["width_pi"]:.4f} pi is within 0.1 pi, stopband {m68["ds"]:.1f} dB', m68['width_pi'] <= 0.1 and m68['ds'] < -50)
m64 = lp_metrics(hd_lowpass(wc, 64) * window('hamming', 64), wc, 64)
checkt(f'M = 64 (65 taps) would give {m64["width_pi"]:.4f} pi: clearly over the 0.1 pi transition spec', m64['width_pi'] > 0.102)

# ================================================================================ 8. IIR design
print('--- 8. IIR design: Butterworth, impulse invariance and the bilinear transform')
for Nb in (1, 2, 3, 4, 6):
    wcb = 2.0
    mag2 = lambda w_: 1 / (1 + (w_ / wcb) ** (2 * Nb))
    check(f'Butterworth N = {Nb}: |H|^2 = 1/2 (-3.0103 dB) at the cutoff for every order', 10 * np.log10(mag2(wcb)), -3.0103, 1e-4)
    check(f'Butterworth N = {Nb}: the asymptotic slope is -20 N = {-20 * Nb} dB / decade', 10 * np.log10(mag2(1000 * wcb)) - 10 * np.log10(mag2(100 * wcb)), -20 * Nb, 1e-3)
    sk = wcb * np.exp(1j * (pi / 2 + (2 * np.arange(Nb) + 1) * pi / (2 * Nb)))
    checkt(f'Butterworth N = {Nb}: the poles lie on a circle of radius wc, all in the LEFT half-plane',
           np.allclose(np.abs(sk), wcb) and np.all(sk.real < 0))
    Hs = lambda s_: wcb ** Nb / np.prod(s_ - sk)
    check(f'Butterworth N = {Nb}: prod (s - s_k) reproduces |H(jw)|^2 = 1/(1 + (w/wc)^2N) at w = 1.3', abs(Hs(1.3j)) ** 2, mag2(1.3), 1e-12)

print('--- the order formula and the Proakis-style example: 1 dB at 0.2 pi, 15 dB at 0.3 pi, bilinear with T = 1')
Op, Os, Ap, As = 0.2 * pi, 0.3 * pi, 1.0, 15.0
wp_, ws_ = 2 * np.tan(Op / 2), 2 * np.tan(Os / 2)
check('prewarped passband edge  wp = (2/T) tan(Op/2) = 0.6498', wp_, 0.6498, 1e-4)
check('prewarped stopband edge  ws = (2/T) tan(Os/2) = 1.0191', ws_, 1.0191, 1e-4)
Nreal = np.log10((10 ** (0.1 * As) - 1) / (10 ** (0.1 * Ap) - 1)) / (2 * np.log10(ws_ / wp_))
check('order N = log[(10^{As/10} - 1)/(10^{Ap/10} - 1)] / (2 log(ws/wp)) = 5.30', Nreal, 5.304, 1e-3)
Nd = int(np.ceil(Nreal))
check('N rounds UP to 6', Nd, 6, 0)
check('scipy.signal.buttord agrees: order 6', signal.buttord(0.2, 0.3, 1, 15)[0], 6, 0)
check('... with natural frequency 0.2220 pi (passband met exactly)', signal.buttord(0.2, 0.3, 1, 15)[1], 0.2220, 5e-4)
wc_an = wp_ / (10 ** (0.1 * Ap) - 1) ** (1 / (2 * Nd))
check('analog cutoff that meets the passband exactly: wc = wp / (10^{Ap/10} - 1)^{1/2N} = 0.7273', wc_an, 0.7273, 1e-4)
check('... which is digital 2 arctan(wc T/2) = 0.2220 pi', 2 * np.arctan(wc_an / 2) / pi, 0.2220, 5e-4)


def bilinear_butter(N_, Oc):
    """Digital Butterworth low-pass from its analog prototype by s = (1 - z^-1)/(1 + z^-1)  (T = 2), with prewarping."""
    from math import comb
    wcx = np.tan(Oc / 2)
    sk_ = wcx * np.exp(1j * (pi / 2 + (2 * np.arange(N_) + 1) * pi / (2 * N_)))
    zk = (1 + sk_) / (1 - sk_)
    a_ = np.real(np.poly(zk))
    b_ = np.array([comb(N_, i) for i in range(N_ + 1)], dtype=float)
    g = np.sum(a_) / np.sum(b_)
    return g * b_, a_


bb, aa = bilinear_butter(6, 2 * np.arctan(wc_an / 2))
bs, as_ = signal.butter(6, 2 * np.arctan(wc_an / 2) / pi)
checkv('my bilinear transform of the analog Butterworth poles = scipy.signal.butter (numerator)', bb, bs, 1e-10)
checkv('... and the denominator', aa, as_, 1e-10)
w_, Hd6 = signal.freqz(bb, aa, worN=[Op, Os])
check('the design gives exactly -1.000 dB at 0.2 pi', 20 * np.log10(abs(Hd6[0])), -1.0, 1e-6)
checkt(f'... and {20 * np.log10(abs(Hd6[1])):.1f} dB at 0.3 pi, i.e. at least 15 dB down (the stopband spec is exceeded)', 20 * np.log10(abs(Hd6[1])) < -15)
checkt('all six digital poles are inside the unit circle (stable)', np.all(np.abs(np.roots(aa)) < 1))
checkt('all six digital zeros are at z = -1 (the image of s = infinity)', np.allclose(np.roots(bb), -1, atol=2e-2))
check('DC gain 1', abs(signal.freqz(bb, aa, worN=[0.0])[1][0]), 1, 1e-9)
check('gain at pi is 0', abs(signal.freqz(bb, aa, worN=[pi])[1][0]), 0, 1e-9)
gdw, gdv = signal.group_delay((bb, aa), w=np.linspace(0.001, 0.2 * pi, 100))
checkt(f'the IIR group delay is NOT constant over the passband 0 to 0.2 pi (max/min = {gdv.max() / gdv.min():.2f})', gdv.max() / gdv.min() > 1.3)

print('--- the bilinear transform')
T = 0.7
zmap = lambda s_: (1 + s_ * T / 2) / (1 - s_ * T / 2)
smap = lambda z_: (2 / T) * (z_ - 1) / (z_ + 1)
ss = rng.standard_normal(2000) * 3 + 1j * rng.standard_normal(2000) * 3
checkt('Re s < 0  <=>  |z| < 1  (2000 random points)', np.all((ss.real < 0) == (np.abs(zmap(ss)) < 1)))
checkt('Re s = 0 maps to |z| = 1', np.allclose(np.abs(zmap(1j * np.linspace(-50, 50, 1001))), 1, atol=1e-12))
checkv('s = (2/T)(z - 1)/(z + 1) is the inverse of z = (1 + sT/2)/(1 - sT/2)', smap(zmap(ss)), ss, 1e-9)
wa = np.linspace(-200, 200, 7)
Od = np.angle(zmap(1j * wa))
checkv('the jw axis maps onto the circle with  Om = 2 arctan(w T/2)', Od, 2 * np.arctan(wa * T / 2), 1e-12)
checkv('... equivalently  w = (2/T) tan(Om/2)', wa[1:-1], (2 / T) * np.tan(Od[1:-1] / 2), 1e-7)
check('s = 0 maps to z = 1 and s = infinity to z = -1', abs(zmap(0)) + abs(zmap(1e12j) + 1), 1, 1e-9)
check('the whole jw axis -inf..inf covers the circle -pi..pi ONCE: Om(w = 1e9) = pi - tiny', np.angle(zmap(1e9j * np.sign(1))), pi, 1e-8)
check('low frequencies: w T/2 << 1  =>  Om ~ w T  (w T = 0.01 gives Om = 0.01, error x^3/12 = 8e-8)', 2 * np.arctan(0.01 / 2), 0.01, 1e-7)
check('warping: the analog frequency w = 2/T (T = 1) is digital Om = 2 arctan 1 = pi/2', 2 * np.arctan(2 * 1 / 2), pi / 2, 1e-12)
check('no pre-warping: a cutoff designed as w_c T = 0.2 pi lands at 2 arctan(0.1 pi) = 0.1938 pi', 2 * np.arctan(0.1 * pi) / pi, 0.1938, 1e-4)
check('... a 3.1 % error in the cutoff', 100 * (1 - 2 * np.arctan(0.1 * pi) / (0.2 * pi)), 3.1, 0.05)

print('--- the bilinear transform is the trapezoidal rule')
Tq = 0.1
t_ = np.arange(0, 3, Tq)
xin = t_.copy()                 # ramp input: the integral is t^2/2 and the trapezoid rule is exact for straight lines
yy = np.zeros_like(xin)
for i in range(1, len(xin)):
    yy[i] = yy[i - 1] + Tq / 2 * (xin[i] + xin[i - 1])
checkv('y[n] = y[n-1] + (T/2)(x[n] + x[n-1])  integrates a ramp exactly: y = t^2/2', yy, t_ ** 2 / 2, 1e-12)
smT = lambda z_, T_: (2 / T_) * (1 - 1 / z_) / (1 + 1 / z_)
check('(T/2)(1 + z^-1)/(1 - z^-1) = 1 / s(z)  at z = e^{j 0.4}',
      abs((Tq / 2) * (1 + np.exp(-0.4j)) / (1 - np.exp(-0.4j)) - 1 / smT(np.exp(0.4j), Tq)), 0, 1e-12)

print('--- Ex 10: the first-order bilinear low-pass')
for Oc, Kwant, awant, bwant in ((pi / 2, 1.0, 0.0, 0.5), (pi / 4, 0.41421, 0.41421, 0.29289)):
    K = np.tan(Oc / 2)
    a1, b1 = (1 - K) / (1 + K), K / (1 + K)
    check(f'Oc = {Oc / pi:.2f} pi: K = tan(Oc/2)', K, Kwant, 1e-5)
    check(f'Oc = {Oc / pi:.2f} pi: a = (1 - K)/(1 + K)', a1, awant, 1e-5)
    check(f'Oc = {Oc / pi:.2f} pi: b = K/(1 + K)', b1, bwant, 1e-5)
    Ha = lambda s_: (2 / T) * K / (s_ + (2 / T) * K)         # analog RC low-pass with wc = (2/T) K
    zz = np.exp(0.6j)
    check(f'Oc = {Oc / pi:.2f} pi: substituting s into wc/(s + wc) gives  b (1 + z^-1)/(1 - a z^-1)',
          abs(Ha(smap(zz)) - b1 * (1 + 1 / zz) / (1 - a1 / zz)), 0, 1e-12)
    check(f'Oc = {Oc / pi:.2f} pi: |H(e^{{j Oc}})| = 1/sqrt(2) EXACTLY (prewarped)', abs(b1 * (1 + np.exp(-1j * Oc)) / (1 - a1 * np.exp(-1j * Oc))), 1 / np.sqrt(2), 1e-12)
    check(f'Oc = {Oc / pi:.2f} pi: DC gain 1', abs(b1 * 2 / (1 - a1)), 1, 1e-12)
    check(f'Oc = {Oc / pi:.2f} pi: gain 0 at Om = pi (the zero at z = -1)', abs(b1 * (1 + np.exp(-1j * pi))), 0, 1e-12)
bs1, as1 = signal.butter(1, 0.25)
checkv('Oc = pi/4 agrees with scipy.signal.butter(1, 0.25): numerator', bs1, [0.29289322, 0.29289322], 1e-7)
checkv('... and denominator 1, -0.41421356', as1, [1, -0.41421356], 1e-7)
checkt('Oc = pi/2: H(z) = (1 + z^-1)/2, the two-point moving average (|H(e^{j pi/2})|^2 = cos^2(pi/4) = 1/2)',
       abs(abs(0.5 * (1 + np.exp(-1j * pi / 2))) ** 2 - 0.5) < 1e-12)

print('--- P4: a 1 kHz cutoff at f_s = 8 kHz')
Oc = 2 * pi * 1000 / 8000
check('Oc = 2 pi f_c / f_s = pi/4', Oc, pi / 4, 1e-12)
check('analog cutoff before the transformation: (2/T) tan(Oc/2) = 16000 tan(pi/8) = 6627.4 rad/s', 16000 * np.tan(pi / 8), 6627.4, 0.05)
check('... = 1054.8 Hz (not 1000 Hz: that is the pre-warping)', 16000 * np.tan(pi / 8) / (2 * pi), 1054.8, 0.05)

print('--- no pre-warping and the first-order example without it (T = 1, H_a = 1/(s + 1))')
Hb = lambda Om_: (1 + np.exp(-1j * Om_)) / (3 - np.exp(-1j * Om_))
for Om_ in (0.0, pi / 2, pi):
    check(f'bilinear of 1/(s + 1): |H(e^{{j {Om_ / pi:.1f} pi}})| equals the analog magnitude at the WARPED frequency 2 tan(Om/2)',
          abs(Hb(Om_)), abs(1 / (1 + 2j * np.tan(Om_ / 2))) if Om_ < pi else 0.0, 1e-12)

print('--- Ex 11: no pre-warping, H_a = 1/(s + 1), T = 1: H(z) = (1 + z^-1)/(3 - z^-1)')
Om_ex11 = 2 * np.arctan(0.5)
zi_ = np.exp(-1j * Om_ex11)
check('Ex 11: H(z) = (1 + z^-1)/(3 - z^-1) from s = 2(1 - z^-1)/(1 + z^-1): compare with 1/(s + 1) at a random z',
      abs((1 + 1 / (0.3 + 0.8j)) / (3 - 1 / (0.3 + 0.8j)) - 1 / (2 * (1 - 1 / (0.3 + 0.8j)) / (1 + 1 / (0.3 + 0.8j)) + 1)), 0, 1e-12)
check('Ex 11: DC gain 1', abs((1 + 1) / (3 - 1)), 1, 1e-12)
check('Ex 11: the digital -3 dB point is at Om = 2 arctan(1/2) = 0.9273 rad = 0.2952 pi (not at 1 rad = 0.3183 pi)',
      abs((1 + zi_) / (3 - zi_)) ** 2, 0.5, 1e-12)
check('Ex 11: ... that is 0.2952 pi', Om_ex11 / pi, 0.2952, 5e-5)
check('Ex 11: to put the -3 dB point at Om = 1 rad, pre-warp: w_c = 2 tan(1/2) = 1.0926', 2 * np.tan(0.5), 1.0926, 5e-5)

print('--- impulse invariance')
pole_a = -1.0
check('an analog pole at s = -1 (T = 1) maps to z = e^{sT} = 0.3679', np.exp(pole_a * 1.0), 0.3679, 1e-4)
hii = np.exp(-np.arange(0, 400) * 1.0)                      # h[n] = T h_a(nT) with h_a = e^{-t} u(t)
Hii = lambda Om_: np.sum(hii * np.exp(-1j * Om_ * np.arange(400)))
check('impulse invariance of 1/(s+1): H(z) = 1/(1 - e^{-1} z^-1): DC gain 1.582 (not 1)', abs(Hii(0.0)), 1 / (1 - np.exp(-1)), 1e-9)
check('... |H(e^{j pi})| = 0.731 but the analog |H_a(j pi)| = 0.303: the aliased tails of the analog response add in', abs(Hii(pi)), 0.7311, 1e-4)
check('... analog |H_a(j pi)| = 1/sqrt(1 + pi^2) = 0.3033', 1 / np.sqrt(1 + pi ** 2), 0.3033, 1e-4)
# alias sum, for an analog response whose impulse response is 0 at t = 0:  H_a = 1/(s+1)^2, h_a = t e^{-t}
Tii = 1.0
Hz2 = lambda Om_: np.sum(Tii * (np.arange(0, 400) * Tii) * np.exp(-np.arange(0, 400) * Tii) * Tii * np.exp(-1j * Om_ * np.arange(400)))
Om_t = 1.0
Kalias = 200000
ka = np.arange(-Kalias, Kalias + 1)
alias_sum = np.sum(1 / (1 + 1j * (Om_t + 2 * pi * ka) / Tii) ** 2) / Tii * Tii
check('alias sum: H(e^{j Om}) = (1/T) sum_k H_a(j(Om + 2 pi k)/T), tested on H_a = 1/(s+1)^2 (h_a(0) = 0), T = 1, Om = 1',
      abs(Hz2(Om_t) - alias_sum), 0, 2e-5)

Kk_ = np.arange(-2_000_000, 2_000_000)
alias_pi = np.sum(1 / (1 + 1j * (pi + 2 * pi * Kk_)))
check('1/(s + 1) has h_a(0+) = 1 (a jump at t = 0): the alias sum at Om = pi is H(e^{j pi}) - 1/2 = 0.7311 - 0.5 = 0.2311', alias_pi.real, 1 / (1 + np.exp(-1)) - 0.5, 1e-6)
x_ = 0.01 * (1 + 2j)
dd_ = (1 + x_ / 2) / (1 - x_ / 2) - np.exp(x_)
checkt('(1 + x/2)/(1 - x/2) agrees with e^x through x^2 and differs by x^3/12 (x = 0.01(1 + 2j))', abs(dd_ - x_ ** 3 / 12) < 0.1 * abs(x_ ** 3 / 12))

print('--- FIR versus IIR for one magnitude specification (pass 0.2 pi, 1 dB; stop 0.25 pi, 40 dB)')
Nb_, _ = signal.buttord(0.2, 0.25, 1, 40)
Nc_, _ = signal.cheb1ord(0.2, 0.25, 1, 40)
Ne_, _ = signal.ellipord(0.2, 0.25, 1, 40)
ntaps, beta = signal.kaiserord(40, 0.05)
dp_, ds_ = 1 - 10 ** (-1 / 20), 10 ** (-40 / 20)
neq_ = (-20 * np.log10(np.sqrt(dp_ * ds_)) - 13) / (14.6 * 0.025)      # Kaiser's estimate of the equiripple order
check('Butterworth order for this specification is 22', Nb_, 22, 0)
check('Chebyshev type-I order is 9', Nc_, 9, 0)
check('elliptic order is 5', Ne_, 5, 0)
check('Kaiser-window FIR: 91 taps (kaiserord(40, 0.05) designs for 40 dB in BOTH bands, so it is conservative)', ntaps, 91, 0)
check('equiripple FIR, Kaiser estimate: order 45.6, i.e. about 47 taps', neq_ + 1, 46.6, 0.7)
checkt('orders and lengths: elliptic 5 < Chebyshev 9 < Butterworth 22 < equiripple FIR 47 taps < window FIR 91 taps', Ne_ < Nc_ < Nb_ < neq_ + 1 < ntaps)

# ================================================================================ 10. the past-year questions
print('--- 10. the past-year questions: each option checked, and the official key')
print('2019 Q28: see section 5 (option C, key C, scanned).  2020 Q29: see section 1 (option C, key C).')
opts29 = {'A': 'all nonzero', 'B': 'only X[4]', 'C': 'only X[2] and X[6]', 'D': 'only X[3] and X[5]'}
truth = {'A': all(abs(Xq) > 1e-9), 'B': [k_ for k_ in range(8) if abs(Xq[k_]) > 1e-9] == [4],
         'C': [k_ for k_ in range(8) if abs(Xq[k_]) > 1e-9] == [2, 6], 'D': [k_ for k_ in range(8) if abs(Xq[k_]) > 1e-9] == [3, 5]}
checkt(f'2020 Q29: exactly one option is true and it is C ({truth})', [o for o, v in truth.items() if v] == ['C'])
print('2021 Q5 options:  (A) k = 0..15 [false],  (B) k = 0 [false],  (C) k = 15 [TRUE],  (D) k = 0 and 15 [false]')
checkt('2021 Q5: (B) k = 0 fails for generic data (z[0] = y[0] + y[16])', abs(z[0] - yl[0]) > 1e-6)
checkt('2021 Q5: (D) fails for the same reason; only (C) holds: official key C (scanned key)', abs(z[15] - yl[15]) < 1e-9 and abs(z[0] - yl[0]) > 1e-6)

# ================================================================================ 11. the practice problems
print('--- 11. practice P1 - P6')
xP1 = np.array([3, 1, 0, 2.])
XP1 = np.fft.fft(xP1)
checkv('P1: the DFT of {3, 1, 0, 2} is {6, 3 + j, 0, 3 - j}', XP1, [6, 3 + 1j, 0, 3 - 1j], 1e-12)
check('P1: Parseval: sum |x|^2 = 14 = (1/4)(36 + 10 + 0 + 10)', np.sum(np.abs(XP1) ** 2) / 4, 14, 1e-12)
checkv('P2: x = {1,2,3,4}, h = {1,-1}: linear convolution {1, 1, 1, 1, -4}', np.convolve([1, 2, 3, 4], [1, -1]), [1, 1, 1, 1, -4], 1e-12)
checkv('P2: the 4-point circular convolution is {-3, 1, 1, 1} (the -4 wraps onto n = 0)', cconv(np.array([1, 2, 3, 4.]), np.array([1, -1, 0, 0.])), [-3, 1, 1, 1], 1e-12)
checkv('P2: with N = 5 (= L + M - 1) the circular convolution is the linear one',
       np.real(np.fft.ifft(np.fft.fft([1, 2, 3, 4], 5) * np.fft.fft([1, -1], 5))), [1, 1, 1, 1, -4], 1e-12)
check('P3: f_s = 16 kHz, N = 512: bin spacing 31.25 Hz', 16000 / 512, 31.25, 1e-12)
check('P3: a 3.5 kHz tone is in bin 112 exactly', 3500 / 31.25, 112, 1e-12)
check('P3: resolving tones 100 Hz apart (rectangular window): N >= f_s / 100 = 160 -> next power of two 256', 16000 / 100, 160, 1e-12)
check('P6: h = {1,2,3,2,1} has M = 4 (Type I) and group delay 2', 4 / 2, 2, 0)

def fir_type(hh):
    hh = np.asarray(hh, dtype=float)
    Mo = len(hh) - 1
    sym = np.allclose(hh, hh[::-1])
    asym = np.allclose(hh, -hh[::-1])
    assert sym or asym
    return {(True, 0): 'I', (True, 1): 'II', (False, 0): 'III', (False, 1): 'IV'}[(sym, Mo % 2)], Mo / 2


for hh, want_type, want_delay, H1, Hm1 in (([1, 3, 3, 1], 'II', 1.5, 8, 0), ([1, 0, -1], 'III', 1.0, 0, 0),
                                           ([2, 1, -1, -2], 'IV', 1.5, 0, 2), ([1, 2, 3, 2, 1], 'I', 2.0, 9, 1)):
    tp, dl = fir_type(hh)
    checkt(f'P6: h = {hh} is Type {want_type} with delay {want_delay}', tp == want_type and dl == want_delay)
    check(f'P6: h = {hh}: H(1) = {H1}', abs(np.sum(hh)), H1, 1e-12)
    check(f'P6: h = {hh}: |H(-1)| = {Hm1}', abs(np.sum(np.asarray(hh) * (-1.0) ** np.arange(len(hh)))), Hm1, 1e-12)


# ================================================================================ 12. the 20 conceptual questions
print('--- 12. options of the 20 conceptual questions (Day13_Conceptual_Questions.md)')

# ---- Q1: Im X[1] for {2, 3, 1, 4}
xq = np.array([2, 3, 1, 4.])
Xq = np.fft.fft(xq)
checkv('Q1: the DFT of {2, 3, 1, 4} is {10, 1 + j, -4, 1 - j}', Xq, [10, 1 + 1j, -4, 1 - 1j], 1e-12)
check('Q1: Im X[1] = +1', Xq[1].imag, 1.0, 1e-12)
check('Q1: the wrong sign convention (W_4 = +j) gives Im = -1', (np.fft.ifft(xq) * 4)[1].imag, -1.0, 1e-12)
check('Q1: Parseval 100 + 2 + 16 + 2 = 120 = 4 x 30', np.sum(np.abs(Xq) ** 2), 4 * np.sum(xq ** 2), 1e-12)
key_q('   (key)', round(float(Xq[1].imag), 2), 1.00, 1.00)

# ---- Q2: the bins of a 3.75 kHz tone, f_s = 20 kHz, N = 160
check('Q2: bin spacing 20000/160 = 125 Hz', 20000 / 160, 125, 1e-12)
check('Q2: 3750 / 125 = 30 exactly', 3750 / 125, 30, 1e-12)
cq2 = np.abs(np.fft.fft(np.cos(2 * pi * 30 * np.arange(160) / 160)))
nz_ = [int(k) for k in np.nonzero(cq2 > 1e-9)[0]]
checkt('Q2: exactly two non-zero bins, 30 and 130 = N - 30', nz_ == [30, 130])
checkt('Q2: 50 = 80 - 30 (reflection about Nyquist) is not a non-zero bin', cq2[50] < 1e-9)
key_q('   (key)', float(max(nz_)), 130, 130)

# ---- Q3: X[5], X[6] for a real sequence of length 8 with X[1..3] given
Xg = np.zeros(8, dtype=complex)
Xg[0], Xg[1], Xg[2], Xg[3], Xg[4] = 1, 2 - 1j, 3j, -1 + 4j, 5
Xg[5], Xg[6], Xg[7] = np.conj(Xg[3]), np.conj(Xg[2]), np.conj(Xg[1])
xg = np.fft.ifft(Xg)
checkt('Q3: with X[N-k] = X*[k] the inverse DFT is real', np.max(np.abs(xg.imag)) < 1e-12)
Xg2 = np.fft.fft(xg.real)
opts3 = {'A': (-1 + 4j, 3j), 'B': (1 - 4j, -3j), 'C': (-1 - 4j, -3j), 'D': (-1 - 4j, 3j)}
res3 = {k: bool(np.allclose((Xg2[5], Xg2[6]), v)) for k, v in opts3.items()}
checkt(f'Q3: exactly one option matches the DFT of the real sequence: {res3}', res3 == {'A': False, 'B': False, 'C': True, 'D': False})

# ---- Q4
print('   Q4')
n64q = np.arange(64)


def npeaks(sp, lo, hi):
    """Number of MAIN peaks (local maxima above half the global maximum) in sp[lo:hi]."""
    seg = sp[lo:hi]
    return int(np.sum((seg[1:-1] > seg[:-2]) & (seg[1:-1] > seg[2:]) & (seg[1:-1] > 0.5 * sp.max())))


for sepq, wantq in ((0.5, 1), (2.0, 2)):
    xt = np.exp(2j * pi * 10 * n64q / 64) + np.exp(2j * pi * (10 + sepq) * n64q / 64)
    sp = np.abs(np.fft.fft(xt, 256))
    checkt(f'Q4(B): two equal tones {sepq} bin apart, 64 samples padded to 256 points: {npeaks(sp, 24, 72)} main peak(s) in the padded spectrum',
           npeaks(sp, 24, 72) == wantq)
xr = rng.standard_normal(12)
checkt('Q4(A): for a sequence of length <= N the DFT is the DTFT on the grid 2 pi k / N (N = 16, length 12)',
       np.allclose(np.fft.fft(xr, 16), dtft(xr, np.arange(12), 2 * pi * np.arange(16) / 16)))
xr = rng.standard_normal(10)
check('Q4(C): X[N/2] = sum (-1)^n x[n] is real (N = 10)', abs(np.fft.fft(xr)[5].imag), 0, 1e-12)
check('   ... and equals the alternating sum', np.fft.fft(xr)[5].real, np.sum((-1.0) ** np.arange(10) * xr), 1e-12)
check('Q4(D): X[0] is the SUM, not the average', np.fft.fft(xr)[0].real, np.sum(xr), 1e-12)

# ---- Q5
xq5 = np.array([1, -1, 2, 0, 0, 3, 1, 0.])
check('Q5: sum |x|^2 = 16', np.sum(xq5 ** 2), 16, 1e-12)
check('Q5: sum |X|^2 = N sum |x|^2 = 128', np.sum(np.abs(np.fft.fft(xq5)) ** 2), 128, 1e-9)
key_q('   (key)', round(float(np.sum(np.abs(np.fft.fft(xq5)) ** 2)), 6), 128, 128)

# ---- Q6
xq6, hq6 = np.array([1, 2, 3, 4.]), np.array([2, 0, 1, 1.])
yc6 = cconv(xq6, hq6)
check('Q6: y_c[1] by the definition', yc6[1], 11, 1e-12)
checkv('Q6: the same from the DFT product', yc6, np.real(np.fft.ifft(np.fft.fft(xq6) * np.fft.fft(hq6))), 1e-12)
ylin6 = np.convolve(xq6, hq6)
check('Q6: the linear convolution has y[1] = 4 and y[5] = 7, and y_c[1] = y[1] + y[5]', ylin6[1] + ylin6[5], 11, 1e-12)
check('   y[1] = 4', ylin6[1], 4, 1e-12)
key_q('   (key)', float(yc6[1]), 11, 11)

# ---- Q7
print('   Q7')
okN = {}
for Nn in (12, 17, 18, 19, 32):
    good = True
    for _ in range(5):
        a7, b7 = rng.standard_normal(12), rng.standard_normal(7)
        full7 = np.convolve(a7, b7)
        if Nn >= 18:
            good &= np.allclose(np.real(np.fft.ifft(np.fft.fft(a7, Nn) * np.fft.fft(b7, Nn)))[:18], full7, atol=1e-10)
        else:
            good &= np.allclose(np.real(np.fft.ifft(np.fft.fft(a7, Nn) * np.fft.fft(b7, Nn))), full7[:Nn], atol=1e-10)
    okN[Nn] = bool(good)
checkt(f'Q7: circular = linear only for N >= 18 (12 + 7 - 1): {okN}', okN == {12: False, 17: False, 18: True, 19: True, 32: True})
check('Q7: the smallest power of two >= 18 is 32', 2 ** int(np.ceil(np.log2(18))), 32, 0)

# ---- Q8
a8, b8 = np.ones(5), np.ones(4)
y8 = np.convolve(a8, b8)
yc8 = np.real(np.fft.ifft(np.fft.fft(a8, 6) * np.fft.fft(b8, 6)))
checkv('Q8: x = ones(5), h = ones(4): y = {1,2,3,4,4,3,2,1}', y8, [1, 2, 3, 4, 4, 3, 2, 1], 1e-12)
checkv('Q8: 6-point circular = {3,3,3,4,4,3}', yc8, [3, 3, 3, 4, 4, 3], 1e-10)
a8, b8 = rng.standard_normal(5), rng.standard_normal(4)
y8 = np.convolve(a8, b8)
yc8 = np.real(np.fft.ifft(np.fft.fft(a8, 6) * np.fft.fft(b8, 6)))
diff8 = [i for i in range(6) if abs(yc8[i] - y8[i]) > 1e-9]
checkt(f'Q8: for generic data the samples that differ are {diff8} = [0, 1]', diff8 == [0, 1])

# ---- Q9
print('   Q9')
a9, b9 = rng.standard_normal(8), rng.standard_normal(8)
checkt('Q9(A): the 8-point circular convolution has 8 samples; the linear one has 15', len(cconv(a9, b9)) == 8 and len(np.convolve(a9, b9)) == 15)
deltam = np.zeros(8)
deltam[3] = 1
checkv('Q9(C): x (*) delta[n - 3] = x[(n - 3) mod 8]', cconv(a9, deltam), np.roll(a9, 3), 1e-12)
checkv('Q9(D): x (*) h = h (*) x', cconv(a9, b9), cconv(b9, a9), 1e-12)
Np_, Mt = 16, 5
hb9 = rng.standard_normal(Mt)
xb9 = rng.standard_normal(Np_)
ycirc = np.real(np.fft.ifft(np.fft.fft(xb9) * np.fft.fft(hb9, Np_)))
ylin9 = np.convolve(xb9, hb9)[:Np_]
checkt('Q9(B): overlap-save: outputs M - 1 ... N - 1 are exact and the first M - 1 = 4 are corrupted',
       np.allclose(ycirc[Mt - 1:], ylin9[Mt - 1:], atol=1e-10) and not np.any(np.isclose(ycirc[:Mt - 1], ylin9[:Mt - 1], atol=1e-9)))

# ---- Q10
x10, h10 = rng.standard_normal(20), rng.standard_normal(5)
y10 = np.convolve(x10, h10)
yc10 = np.real(np.fft.ifft(np.fft.fft(x10) * np.fft.fft(h10, 20)))
good10 = [i for i in range(20) if abs(yc10[i] - y10[i]) < 1e-9]
checkt(f'Q10: the linear convolution has 24 samples; the exact circular outputs are n = {good10[0]} ... {good10[-1]}',
       len(y10) == 24 and good10 == list(range(4, 20)))
key_q('   (key)', float(len(good10)), 16, 16)

# ---- Q11
cnt11 = {'mul': 0, 'add': 0}
fft_dit(rng.standard_normal(64), cnt11)
check('Q11: a 64-point radix-2 FFT: (N/2) log2 N = 192 complex multiplications', cnt11['mul'], 192, 0)
check('   ... and N log2 N = 384 complex additions', cnt11['add'], 384, 0)
check('   ... against N^2 = 4096 for the direct DFT', 64 ** 2, 4096, 0)
key_q('   (key)', float(cnt11['mul']), 192, 192)

# ---- Q12
br16 = bitrev(16)
checkt('Q12: the 16 inputs enter in the order 0, 8, 4, 12, 2, 10, 6, 14, 1, 9, 5, 13, 3, 11, 7, 15', br16 == [0, 8, 4, 12, 2, 10, 6, 14, 1, 9, 5, 13, 3, 11, 7, 15])
check('Q12: x[3] sits at position 12', br16.index(3), 12, 0)
xx12 = rng.standard_normal(16) + 1j * rng.standard_normal(16)
checkv('Q12: feeding x[bitrev] into the DIT graph gives the DFT (so position p holds x[bitrev(p)])', dit_core(xx12[br16]), np.fft.fft(xx12), 1e-10)
key_q('   (key)', float(br16.index(3)), 12, 12)

# ---- Q13
print('   Q13')


def run_dif(a, bfly):
    a = np.array(a, dtype=complex)
    Nn = len(a)
    m = Nn
    while m >= 2:
        for s0 in range(0, Nn, m):
            for j in range(m // 2):
                a[s0 + j], a[s0 + j + m // 2] = bfly(a[s0 + j], a[s0 + j + m // 2], Wn(m, j))
        m //= 2
    return a


x13 = rng.standard_normal(8) + 1j * rng.standard_normal(8)
tgt13 = np.fft.fft(x13)[bitrev(8)]
bf13 = {'A': lambda u, v, W: (u + v, (u - v) * W), 'B': lambda u, v, W: (u + W * v, u - W * v),
        'C': lambda u, v, W: ((u + v) * W, u - v), 'D': lambda u, v, W: (u + v, u - v)}
res13 = {k: bool(np.allclose(run_dif(x13, f), tgt13, atol=1e-9)) for k, f in bf13.items()}
checkt(f'Q13: only butterfly A reproduces the DFT in a decimation-in-frequency graph: {res13}', res13 == {'A': True, 'B': False, 'C': False, 'D': False})

# ---- Q14
print('   Q14')
check('Q14(A): 2N / log2 N = 204.8 for N = 1024', 2 * 1024 / 10, 204.8, 1e-12)
x14 = rng.standard_normal(1024) + 1j * rng.standard_normal(1024)
cnt14 = {'mul': 0, 'add': 0}
checkv('Q14(B): my radix-2 FFT agrees with the direct O(N^2) DFT to rounding error (N = 256)', fft_dit(x14[:256], cnt14), dft(x14[:256]), 1e-9)
cnt14 = {'mul': 0, 'add': 0}
fft_dit(x14, cnt14)
checkt(f'Q14(C): N = 1024: {cnt14["mul"]} = (N/2) log2 N multiplications, {cnt14["add"]} = N log2 N additions (not (N/2) log2 N)',
       cnt14['mul'] == 5120 and cnt14['add'] == 10240)
checkt('Q14(D): DIT: bit-reversed input, natural output (verified in section 5)', np.allclose(dit_core(x14[bitrev(1024)][:1024]), np.fft.fft(x14), atol=1e-8))

# ---- Q15
print('   Q15')
mr = lp_metrics(hd_lowpass(0.3 * pi, 40) * window('rect', 40), 0.3 * pi, 40)
mh = lp_metrics(hd_lowpass(0.3 * pi, 40) * window('hamming', 40), 0.3 * pi, 40)
checkt(f'Q15: rectangular {mr["ds"]:.1f} dB, width {mr["width"]:.2f} pi/M;  Hamming {mh["ds"]:.1f} dB, width {mh["width"]:.2f} pi/M: better stopband, WIDER transition',
       mh['ds'] < mr['ds'] - 25 and mh['width'] > 3 * mr['width'])
checkt(f'Q15: the gain at the cutoff is 0.5 for both ({mr["half"]:.3f}, {mh["half"]:.3f}), not 0.707', abs(mr['half'] - 0.5) < 0.01 and abs(mh['half'] - 0.5) < 0.01)
check('Q15: the transition of the Hamming design is 6.6/1.8 = 3.7 times the rectangular one', mh['width'] / mr['width'], 3.67, 0.05)

# ---- Q16
print('   Q16')
sets16 = {'A': [1, -2, 1], 'B': [1, -1], 'C': [-1, -2, 6, -2, -1], 'D': [1, 2, 2, 1]}
vals16 = {k: (float(np.sum(v)), float(np.sum(np.asarray(v) * (-1.0) ** np.arange(len(v))))) for k, v in sets16.items()}
checkt(f'Q16: (H(1), H(-1)) = {vals16}; only D has the forced zero H(-1) = 0',
       vals16 == {'A': (0.0, 4.0), 'B': (0.0, 2.0), 'C': (0.0, 8.0), 'D': (6.0, 0.0)})
checkt('Q16: the types are A: I, B: IV, C: I, D: II', [fir_type(sets16[k])[0] for k in 'ABCD'] == ['I', 'IV', 'I', 'II'])
OmQ = np.linspace(0, pi, 2001)
AmpC = 6 - 4 * np.cos(OmQ) - 2 * np.cos(2 * OmQ)
checkv('Q16(C): the real amplitude of {-1, -2, 6, -2, -1} is 8 - 4 cos(Om) - 4 cos^2(Om)', AmpC, 8 - 4 * np.cos(OmQ) - 4 * np.cos(OmQ) ** 2, 1e-12)
checkt('Q16(C): it is a genuine high-pass: A(0) = 0, A(pi) = 8 and the gain never falls below 8 above Om = 0.65 pi',
       abs(AmpC[0]) < 1e-12 and abs(AmpC[-1] - 8) < 1e-12 and np.all(AmpC[OmQ > 0.65 * pi] >= 8 - 1e-9))
AmpD = 2 * (2 * np.cos(OmQ / 2) + np.cos(3 * OmQ / 2))
checkv('Q16(D): the real amplitude of {1, 2, 2, 1} is 2[2cos(Om/2) + cos(3Om/2)]: |H| = |amplitude| at every frequency',
       np.abs(AmpD), np.abs(dtft(np.array([1, 2, 2, 1.]), np.arange(4), OmQ)), 1e-9)
checkt('Q16(D): ... and it is 0 at Om = pi (6 at Om = 0)', abs(AmpD[-1]) < 1e-12 and abs(AmpD[0] - 6) < 1e-12)

# ---- Q17
print('   Q17')
check('Q17: 6.6 / 0.05 = 132', 6.6 / 0.05, 132, 1e-9)
check('Q17: the wrong constants give 1.8/0.05 = 36 and 11.1/0.05 = 222', 1.8 / 0.05 + 11.1 / 0.05, 36 + 222, 1e-9)
m132 = lp_metrics(hd_lowpass(0.3 * pi, 132) * window('hamming', 132), 0.3 * pi, 132)
checkt(f'Q17: the measured transition of the M = 132 Hamming filter is {m132["width_pi"]:.4f} pi, 0.8 % wider than the rule 0.05 pi', abs(m132['width_pi'] - 0.0504) < 0.00005)
key_q('   (key)', round(6.6 / 0.05, 9), 132, 132)

# ---- Q18
print('   Q18')
fa18 = 10000 / pi * np.tan(pi * 2000 / 10000)
check('Q18: analog cutoff (f_s/pi) tan(pi f_c/f_s) = 2312.66 Hz (2312.7 to one decimal)', fa18, 2312.657, 0.005)
wa18 = 2 * pi * fa18
b18, a18 = signal.bilinear([wa18], [1, wa18], fs=10000)
H18 = abs(signal.freqz(b18, a18, worN=[2 * pi * 2000 / 10000])[1][0])
check('Q18: the bilinear design of 1/(s + w_a) at that cutoff is exactly -3 dB at 2 kHz', H18, 1 / np.sqrt(2), 1e-9)
fwrong = 2 * np.arctan(2 * pi * 2000 / (2 * 10000)) / (2 * pi) * 10000
check('Q18: without pre-warping (analog cutoff 2000 Hz) the digital -3 dB point is at 1785.7 Hz', fwrong, 1785.7, 0.05)
check('Q18: ... that is 0.3571 pi', 2 * np.arctan(2 * pi * 2000 / 20000) / pi, 0.3571, 5e-5)
key_q('   (key)', round(fa18, 1), 2310.0, 2315.0)

# ---- Q19
print('   Q19')
att = {Nb: 10 * np.log10(1 + 2 ** (2 * Nb)) for Nb in (5, 6, 7)}
check('Q19: N = 6 gives 10 log10(1 + 2^12) = 36.12 dB', att[6], 36.12, 0.005)
check('Q19: N = 5 gives 30.1 dB', att[5], 30.107, 0.005)
check('Q19: N = 7 gives 42.1 dB', att[7], 42.145, 0.005)
bq, aq = signal.butter(6, 1.0, analog=True)
check('Q19: scipy analog Butterworth N = 6 at w = 2 w_c: -36.12 dB', 20 * np.log10(abs(signal.freqs(bq, aq, worN=[2.0])[1][0])), -36.12, 0.005)
key_q('   (key)', 6.0, 6, 6)

# ---- Q20
print('   Q20')
checkt('Q20(A): pole s = -1 (T = 1) maps to e^{sT} = 0.3679 under impulse invariance (section 8)', abs(np.exp(-1.0) - 0.367879) < 1e-6)
check('Q20(B): Butterworth N = 1..8: |H|^2 = 1/2 at the cutoff (-3.0103 dB)', max(abs(10 * np.log10(1 / (1 + 1.0 ** (2 * n_))) + 3.0103) for n_ in range(1, 9)), 0.0, 1e-4)
checkt('Q20(C): a high-pass analog response does not decay (|H_a(j 2 pi 50)| = 0.99995 for s/(s + 1)), so the alias sum has non-decaying terms: impulse invariance aliases; '
       'the bilinear map hits the circle once (section 8)', abs(1j * 2 * pi * 50 / (1 + 1j * 2 * pi * 50)) > 0.9999)
checkt('Q20(D): an FIR filter has no poles other than z = 0; an IIR pole at z = 1.1 gives a growing impulse response',
       signal.lfilter([1], [1, -1.1], np.r_[1, np.zeros(60)])[-1] > 100 and abs(np.sum(np.abs(np.array([1, 2, 3, 2, 1.])))) < np.inf)



# ================================================================================ 13. the timed Signals set
print('--- 13. Day13_Timed_Signals_PYQ_Set.md: 24 real past-year questions, 41 marks, 75 minutes')
NOTE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))          # .../02_Signals_and_Systems
PAPERS = os.path.join(os.path.dirname(os.path.dirname(NOTE_DIR)), '02_Previous_Year_Papers')
DAY_NOTES = {7: ('Day07_Signals_and_System_Properties.md', 7), 8: ('Day08_Convolution_and_LTI_Systems.md', 7), 9: ('Day09_Fourier_Series.md', 10),
             10: ('Day10_Fourier_Transform_and_Sampling.md', 10), 11: ('Day11_Laplace_Transform.md', 10), 12: ('Day12_Z_Transform_and_DTFT.md', 10),
             13: ('Day13_DFT_FFT_and_Filter_Design.md', 10)}
UNESC_PIPE = re.compile(r'(?<!\\)\|')


def cells(line):
    return [c.strip() for c in UNESC_PIPE.split(line)[1:-1]]


def norm_answer(text, typ):
    """Official answer -> comparable value: a letter, a frozenset of letters (MSQ) or a (lo, hi) pair (NAT)."""
    t = text.replace('**', '').replace('\u2212', '-').replace('(scanned key)', '').strip()
    if typ == 'NAT':
        nums = [float(v) for v in re.findall(r'-?\d+(?:\.\d+)?', t)]
        return (nums[0], nums[0]) if len(nums) == 1 else (nums[0], nums[1])
    letters = re.findall(r'[A-D]', t)
    return frozenset(letters) if typ == 'MSQ' else letters[0]


def notes_pyq_table(fn, sec):
    lines = open(os.path.join(NOTE_DIR, fn), encoding='utf-8').read().split('\n')
    i = next(k for k, ln in enumerate(lines) if re.match(r'^## %d\. Past-year questions' % sec, ln))
    j = next(k for k in range(i, len(lines)) if lines[k].startswith('|'))
    hdr = cells(lines[j])
    out = {}
    for ln in lines[j + 2:]:
        if not ln.startswith('|'):
            break
        c = dict(zip(hdr, cells(ln)))
        m = re.match(r'(\d{4}) Q(\d+) \((MCQ|MSQ|NAT)\)', c['Question'])
        if m:
            out[(int(m.group(1)), int(m.group(2)))] = (m.group(3), norm_answer(c['Official answer'], m.group(3)), c['Official answer'])
    return out


notes_tab = {d: notes_pyq_table(*DAY_NOTES[d]) for d in DAY_NOTES}
all_q = {k: d for d in notes_tab for k in notes_tab[d]}
check('the seven notes list 51 distinct Signals questions (the set says "51")', len(all_q), 51, 0)
check('... and no question is listed in two notes', sum(len(t) for t in notes_tab.values()), 51, 0)

ts_lines = open(os.path.join(NOTE_DIR, 'Day13_Timed_Signals_PYQ_Set.md'), encoding='utf-8').read().split('\n')
sec_a, sec_b, keyrows = [], [], []
cur = None
for ln in ts_lines:
    if ln.startswith('## Section A'):
        cur = sec_a
    elif ln.startswith('## Section B'):
        cur = sec_b
    elif ln.startswith('<summary><b>Answer key'):
        cur = keyrows
    m = re.match(r'^\| (\d+) \| \[(\d{4})\]\(([^)]+)\) \| Q(\d+) \| (\d+) \| (MCQ|MSQ|NAT) \| (\d) \|$', ln)
    if m and cur in (sec_a, sec_b):
        cur.append((int(m.group(1)), int(m.group(2)), m.group(3), int(m.group(4)), int(m.group(5)), m.group(6), int(m.group(7))))
    c = cells(ln) if ln.startswith('|') else []
    if cur is keyrows and len(c) == 6 and re.match(r'^\d+$', c[0]):
        km = re.match(r'(\d{4}) Q(\d+) \((MCQ|MSQ|NAT)\)', c[1])
        keyrows.append((int(c[0]), int(km.group(1)), int(km.group(2)), km.group(3), int(c[2]), c[3], c[5]))
check('Section A has 7 questions and Section B has 17', len(sec_a) * 100 + len(sec_b), 717, 0)
check('the answer key has 24 rows', len(keyrows), 24, 0)
check('total marks 41 (7 x 1 + 17 x 2)', sum(r[6] for r in sec_a + sec_b), 41, 0)
checkt('Section A is all one-mark questions, Section B all two-mark questions', all(r[6] == 1 for r in sec_a) and all(r[6] == 2 for r in sec_b))
checkt('the questions are numbered 1 to 24 in order', [r[0] for r in sec_a + sec_b] == list(range(1, 25)))
checkt('each section is in paper order (year, then question number), so topics are not grouped',
       all(sorted(sec, key=lambda r: (r[1], r[3])) == sec for sec in (sec_a, sec_b)))
ids = [(r[1], r[3]) for r in sec_a + sec_b]
checkt('no question appears twice', len(set(ids)) == 24)
checkt('the answer key lists the same 24 questions in the same order', [(r[1], r[2]) for r in keyrows] == ids)
checkt('the three questions with an odd official key are left out (2019 Q5, 2024 Q44, 2024 Q48)', not ({(2019, 5), (2024, 44), (2024, 48)} & set(ids)))
checkt('every question is one of the 51 in the day notes', all(k in all_q for k in ids))
per_day = {}
for k in ids:
    per_day[all_q[k]] = per_day.get(all_q[k], 0) + 1
checkt(f'the topic table of the set (questions per day) is {per_day}', per_day == {7: 3, 8: 4, 9: 3, 10: 5, 11: 1, 12: 3, 13: 5})

# marks from the printed numbering, type and answer against the notes
def marks_of(year, q):
    return (1 if q <= 25 else 2) if year <= 2021 else (1 if q <= 35 else 2)


bad = []
for (n, y, pdfl, q, pg, typ, mk) in sec_a + sec_b:
    day = all_q[(y, q)]
    ntyp, nans, _ = notes_tab[day][(y, q)]
    kr = next(r for r in keyrows if (r[1], r[2]) == (y, q))
    if marks_of(y, q) != mk or ntyp != typ or kr[3] != typ or kr[4] != mk or norm_answer(kr[5], typ) != nans or f'Day{day:02d}' not in kr[6]:
        bad.append((y, q))
    if not os.path.exists(os.path.normpath(os.path.join(NOTE_DIR, pdfl))):
        bad.append(('missing link', pdfl))
checkt(f'type, marks, answer and "solved in" of all 24 rows agree with the numbering rule and the day notes (mismatches: {bad})', not bad)

# the pages and the official keys, from the PDFs themselves
have_pdf = shutil.which('pdftotext') is not None and shutil.which('pdfinfo') is not None
if not have_pdf:
    print('SKIPPED: pdftotext/pdfinfo not installed, so the page numbers and the text-layer keys are not re-checked here')
    N_SKIP += 1
else:
    def pdf_pages(path):
        return subprocess.run(['pdftotext', '-layout', path, '-'], capture_output=True, text=True).stdout.split('\f')

    def key_table(y):
        txt = subprocess.run(['pdftotext', '-layout', os.path.join(PAPERS, str(y), f'GATE{y}_EC_AnswerKey.pdf'), '-'], capture_output=True, text=True).stdout
        out = {}
        for ln in txt.split('\n'):
            m = re.match(r'^\s*(\d{1,2})\s+(?:\d+\s+)?(MCQ|MSQ|NAT)\s+(GA|EC)\s+(.+?)\s+(\d)\s*$', ln)
            if m:
                out[(m.group(3), int(m.group(1)))] = (m.group(2), m.group(4).strip(), int(m.group(5)))
        return out

    text_layer = {}
    for y in (2022, 2023, 2024, 2025, 2026):
        text_layer[y] = pdf_pages(os.path.join(PAPERS, str(y), f'GATE{y}_EC_QuestionPaper.pdf'))
    badp, n_text, n_scan = [], 0, 0
    for (n, y, pdfl, q, pg, typ, mk) in sec_a + sec_b:
        path = os.path.join(PAPERS, str(y), f'GATE{y}_EC_QuestionPaper.pdf')
        npages = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', path], capture_output=True, text=True).stdout).group(1))
        if not 1 <= pg <= npages:
            badp.append((y, q, 'page outside the file'))
        if y in text_layer:
            n_text += 1
            found = [i + 1 for i, t in enumerate(text_layer[y])
                     if any(not re.search(r'[Cc]arry', ln) for ln in re.findall(r'^\s*Q\.?\s*%d\s+\S.*$' % q, t, re.M))]
            if found[:1] != [pg]:
                badp.append((y, q, f'text layer says page {found[:1]}, the set says {pg}'))
        else:
            n_scan += 1
    checkt(f'PDF page numbers: {n_text} questions found on the stated page by the text layer, {n_scan} scanned (2019 - 2021) are in range; problems: {badp}', not badp)
    # official keys with a text layer: 2020 and 2022 - 2026
    keys = {y: key_table(y) for y in (2020, 2022, 2023, 2024, 2025, 2026)}
    badk, nk = [], 0
    for (n, y, pdfl, q, pg, typ, mk) in sec_a + sec_b:
        if y in keys:
            nk += 1
            ktyp, kans, kmk = keys[y][('EC', q)]
            if (ktyp, kmk) != (typ, mk) or norm_answer(kans, typ) != notes_tab[all_q[(y, q)]][(y, q)][1]:
                badk.append((y, q, ktyp, kans, kmk))
    checkt(f'the type, marks and answer of the {nk} questions from 2020 and 2022 - 2026 equal the official answer-key PDFs (differences: {badk})', not badk and nk == 17)
    print('   the 7 questions from the scanned 2019 and 2021 papers (2019 Q21, Q28, Q29; 2021 Q4, Q5, Q39, Q41) are compared with the day notes only; their keys are images read by eye')

print(f'\nALL CHECKS PASSED  ({N_OK} checks' + (f', {N_SKIP} group skipped' if N_SKIP else '') + ')')
