"""Regenerates every Day 13 figure in ../figures (prefix d13_).   Needs: matplotlib numpy scipy"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle
from scipy import signal
from fig_helpers import COLORS, Figs

f = Figs(os.path.join(HERE, '..', 'figures'))
C0, C1, C2, C3, C4 = COLORS[0], COLORS[1], COLORS[2], COLORS[3], COLORS[4]
pi = np.pi
GREEN, ORANGE, RED, GREY = '#2ca02c', '#ff7f0e', '#d62728', '0.45'


def stem(ax, n, y, col=C0, title=None, xlabel='n', ms=6):
    ml, sl, bl = ax.stem(n, y, linefmt=col, markerfmt='o', basefmt='k-')
    plt.setp(ml, color=col, ms=ms)
    ax.axhline(0, color='k', lw=0.8)
    if title:
        ax.set_title(title, fontsize=10.5)
    ax.set_xlabel(xlabel)


def W(N, k):
    return np.exp(-2j * pi * k / N)


def window(name, M):
    n = np.arange(M + 1)
    return {'rect': np.ones(M + 1), 'hann': 0.5 - 0.5 * np.cos(2 * pi * n / M),
            'hamming': 0.54 - 0.46 * np.cos(2 * pi * n / M),
            'blackman': 0.42 - 0.5 * np.cos(2 * pi * n / M) + 0.08 * np.cos(4 * pi * n / M)}[name]


def hd_lp(wc, M):
    n = np.arange(M + 1) - M / 2
    return np.where(n == 0, wc / pi, np.sin(wc * n) / (pi * np.where(n == 0, 1, n)))


# ------------------------------------------------------------------ 1. the DFT samples the DTFT on the unit circle
fig, axs = plt.subplots(1, 2, figsize=(13, 5.0), gridspec_kw={'width_ratios': [1, 1.35]})
ax = axs[0]
t = np.linspace(0, 2 * pi, 400)
ax.plot(np.cos(t), np.sin(t), 'k--', lw=1.3)
ax.axhline(0, color='0.6', lw=1); ax.axvline(0, color='0.6', lw=1)
Nn = 8
for k in range(Nn):
    ax.plot(np.cos(2 * pi * k / Nn), np.sin(2 * pi * k / Nn), 'o', color=C1, ms=9, zorder=5)
    r = 1.2
    ax.text(r * np.cos(2 * pi * k / Nn), r * np.sin(2 * pi * k / Nn), f'k={k}', ha='center', va='center', fontsize=10.5)
ax.set_xlim(-1.55, 1.55); ax.set_ylim(-1.55, 1.55); ax.set_aspect('equal', adjustable='box'); ax.grid(False)
ax.set_xlabel('Re z'); ax.set_ylabel('Im z')
ax.set_title('N = 8: the DFT evaluates X(z) at the 8th roots of unity\n' + r'$z_k=e^{j2\pi k/8}$, i.e. $\Omega_k=2\pi k/8$', fontsize=10.5)
ax.annotate('', xy=(0.78, 0.78), xytext=(1.0, 0.0), arrowprops=dict(arrowstyle='->', color=C0, lw=1.6, connectionstyle='arc3,rad=0.25'))
ax.text(0.0, 0.0, 'bins k and N-k are\nmirror images\n(k and -k)', ha='center', va='center', fontsize=9.5, color=GREY)
ax = axs[1]
xs = np.array([1., 2, 3, 4])
Om = np.linspace(0, 2 * pi, 800)
Xc = np.abs(np.exp(-1j * np.outer(Om, np.arange(4))) @ xs)
ax.plot(Om / pi, Xc, color='0.6', lw=1.8, label=r'$|X(e^{j\Omega})|$ (the DTFT)')
for Nz, col, off, lab in ((16, C2, 0.0, '16-point DFT (zero-padded)'), (4, C1, 0.0, '4-point DFT of the 4 samples')):
    X = np.abs(np.fft.fft(xs, Nz))
    ml, sl, bl = ax.stem(2 * np.arange(Nz) / Nz, X, linefmt=col, markerfmt='o', basefmt=' ', label=lab)
    plt.setp(ml, color=col, ms=7 if Nz == 4 else 4.5)
ax.set_xlabel(r'$\Omega/\pi$   (bin $k$ sits at $2k/N$)'); ax.set_ylabel('magnitude')
ax.set_title('x = {1, 2, 3, 4}: DFT samples of the DTFT; zero-padding only adds samples', fontsize=10.5)
ax.legend(loc='upper center', fontsize=9.5)
ax.set_ylim(0, 12.5)
fig.tight_layout(); f.savefig(fig, 'd13_dft_samples')

# ------------------------------------------------------------------ 2. leakage and windows on the DFT
fig, axs = plt.subplots(1, 3, figsize=(16, 4.6), sharey=True)
Nl = 32
nn = np.arange(Nl)
fine = 1 << 12
cases = [(5.0, 'rect', 'tone exactly on bin 5\n(rectangular window)'),
         (5.5, 'rect', 'tone between bins 5 and 6\n(rectangular window)'),
         (5.5, 'hann', 'tone between bins 5 and 6\n(Hann window)')]
for ax, (m, wn, ttl) in zip(axs, cases):
    w = np.ones(Nl) if wn == 'rect' else 0.5 - 0.5 * np.cos(2 * pi * nn / Nl)        # periodic Hann for spectrum analysis
    xx = np.exp(2j * pi * m * nn / Nl) * w
    X = np.abs(np.fft.fft(xx))
    Xf = np.abs(np.fft.fft(xx, fine))
    ref = Xf.max()
    dB = lambda a: 20 * np.log10(np.maximum(a / ref, 1e-5))
    ax.plot(np.arange(fine) / fine * Nl, dB(Xf), color='0.75', lw=1.3)
    ml, sl, bl = ax.stem(np.arange(Nl), dB(X), linefmt=C0, markerfmt='o', basefmt=' ', bottom=-100)
    plt.setp(ml, color=C0, ms=5)
    ax.set_title(ttl, fontsize=10.5)
    ax.set_xlabel('bin k'); ax.set_xlim(-0.5, Nl - 0.5); ax.set_ylim(-100, 6)
axs[0].set_ylabel('|X[k]| in dB, relative to the peak of the envelope')
axs[1].annotate('first side lobe\n-13 dB', xy=(8.6, -13.3), xytext=(13, -4), fontsize=9.5, color=RED, arrowprops=dict(arrowstyle='->', color=RED))
axs[2].annotate('side lobes fall fast\n(first one -31 dB)', xy=(9.5, -32), xytext=(13, -15), fontsize=9.5, color=GREEN, arrowprops=dict(arrowstyle='->', color=GREEN))
axs[0].text(19.5, -7, 'the other 31 bins are exactly zero:\nthe grey envelope has a null at every other bin', ha='center', va='center', fontsize=9.5, color=GREY, bbox=dict(fc='white', ec='none', alpha=0.95, pad=2))
fig.suptitle('N = 32 complex tone: leakage appears when the tone is not on a bin; a window trades a wider main lobe for lower side lobes', fontsize=11)
fig.tight_layout(); f.savefig(fig, 'd13_leakage')

# ------------------------------------------------------------------ 3. the windows and their spectra
fig, axs = plt.subplots(1, 2, figsize=(14, 4.8))
M = 63
cols = {'rect': C0, 'hann': C2, 'hamming': C3, 'blackman': C1}
labs = {'rect': 'rectangular', 'hann': 'Hann', 'hamming': 'Hamming', 'blackman': 'Blackman'}
L = 1 << 15
om = 2 * pi * np.arange(L // 2) / L
spec_lab = {'rect': 'rectangular: main lobe 4π/N, side lobe -13 dB', 'hann': 'Hann: 8π/N, -31 dB',
            'hamming': 'Hamming: 8π/N, -42 dB', 'blackman': 'Blackman: 12π/N, -58 dB'}
for nm in cols:
    w = window(nm, M)
    axs[0].plot(np.arange(M + 1), w, color=cols[nm], label=labs[nm], lw=2)
    Wf = np.abs(np.fft.fft(w, L))[:L // 2]
    Wf /= Wf[0]
    axs[1].plot(om / pi, 20 * np.log10(np.maximum(Wf, 1e-7)), color=cols[nm], lw=1.6, label=spec_lab[nm])
axs[0].set_xlabel('n'); axs[0].set_title('windows of length 64 (M = 63)', fontsize=10.5); axs[0].legend(fontsize=9.5)
axs[1].set_ylim(-110, 48); axs[1].set_xlim(0, 0.5); axs[1].set_yticks([-100, -80, -60, -40, -20, 0])
axs[1].legend(fontsize=9.5, loc='upper right', ncol=2)
axs[1].set_xlabel(r'$\Omega/\pi$'); axs[1].set_ylabel('dB (relative to the peak)')
axs[1].set_title('spectra: main lobe width (null to null) and peak side lobe', fontsize=10.5)
fig.tight_layout(); f.savefig(fig, 'd13_windows')

# ------------------------------------------------------------------ 4. circular versus linear convolution
fig, axs = plt.subplots(1, 3, figsize=(16, 4.4))
xc, hc = np.array([1, 2, 3, 4.]), np.array([1, 1, 1.])
y = np.convolve(xc, hc)
stem(axs[0], np.arange(6), y, C0, 'linear convolution of {1,2,3,4} and {1,1,1}:\n6 = 4 + 3 - 1 samples')
for n_, v in zip(range(6), y):
    axs[0].text(n_, v + 0.7, f'{v:g}', ha='center', fontsize=10)
axs[0].axvspan(3.5, 5.5, color=ORANGE, alpha=0.2)
axs[0].text(4.5, 11.3, 'these two\nwrap around', ha='center', fontsize=10, color=ORANGE)
axs[0].set_ylim(0, 13.5); axs[0].set_xlim(-0.6, 5.6)
yc = np.array([y[0] + y[4], y[1] + y[5], y[2], y[3]])
stem(axs[1], np.arange(4), yc, C1, 'N = 4 circular convolution:  y_c[n] = y[n] + y[n+4]')
for n_, v in zip(range(4), yc):
    axs[1].text(n_, v + 0.7, f'{v:g}', ha='center', fontsize=10)
axs[1].annotate('1 + 7', xy=(0, 8), xytext=(0.0, 11.0), ha='center', fontsize=10, color=ORANGE, arrowprops=dict(arrowstyle='->', color=ORANGE))
axs[1].annotate('3 + 4', xy=(1, 7), xytext=(1.0, 10.0), ha='center', fontsize=10, color=ORANGE, arrowprops=dict(arrowstyle='->', color=ORANGE))
axs[1].set_ylim(0, 13.5); axs[1].set_xlim(-0.6, 5.6)
yc6 = np.real(np.fft.ifft(np.fft.fft(xc, 6) * np.fft.fft(hc, 6)))
stem(axs[2], np.arange(6), yc6, C2, 'N = 6 = L + M - 1: circular = linear\n(zero-pad both to 6 first)')
for n_, v in zip(range(6), yc6):
    axs[2].text(n_, v + 0.7, f'{v:g}', ha='center', fontsize=10)
axs[2].set_ylim(0, 13.5); axs[2].set_xlim(-0.6, 5.6)
fig.tight_layout(); f.savefig(fig, 'd13_circular')

# ------------------------------------------------------------------ 5. the radix-2 decimation-in-time flow graph, N = 8
fig, ax = plt.subplots(figsize=(13, 6.6))
ax.axis('off')
order = [0, 4, 2, 6, 1, 5, 3, 7]
ys = {r: 7 - r for r in range(8)}
xcol = [0.0, 3.2, 6.6, 10.4]
stages = [[(0, 1, 0, 2), (2, 3, 0, 2), (4, 5, 0, 2), (6, 7, 0, 2)],
          [(0, 2, 0, 4), (1, 3, 1, 4), (4, 6, 0, 4), (5, 7, 1, 4)],
          [(0, 4, 0, 8), (1, 5, 1, 8), (2, 6, 2, 8), (3, 7, 3, 8)]]
for r in range(8):
    ax.text(xcol[0] - 0.25, ys[r], f'x[{order[r]}]', ha='right', va='center', fontsize=11)
    ax.text(xcol[3] + 0.25, ys[r], f'X[{r}]', ha='left', va='center', fontsize=11)
for c, st in enumerate(stages):
    x0, x1 = xcol[c], xcol[c + 1]
    for (rt, rb, k, m) in st:
        kw = dict(arrowstyle='->', lw=1.2, color='0.25', shrinkA=0, shrinkB=0, mutation_scale=9)
        ax.annotate('', xy=(x1, ys[rt]), xytext=(x0, ys[rt]), arrowprops=kw)
        ax.annotate('', xy=(x1, ys[rb]), xytext=(x0, ys[rb]), arrowprops=kw)
        ax.annotate('', xy=(x1, ys[rb]), xytext=(x0, ys[rt]), arrowprops=kw)
        ax.annotate('', xy=(x1, ys[rt]), xytext=(x0, ys[rb]), arrowprops=kw)
        ax.plot([x0, x1], [ys[rt], ys[rt]], alpha=0)
        if k != 0 or m != 2:
            lab = rf'$W_{{{m}}}^{{{k}}}$' if k != 0 else r'$W^{0}$'
        if k != 0:
            ax.text(x0 + 0.30 * (x1 - x0), ys[rb] + 0.13, rf'$W_{{{m}}}^{{{k}}}$', fontsize=9.5, color=C1, ha='center', bbox=dict(fc='white', ec='none', pad=0.6, alpha=0.95))
        ax.text(x0 + 0.62 * (x1 - x0), ys[rb] - 0.27, '-1', fontsize=9.5, color=C0, ha='center', bbox=dict(fc='white', ec='none', pad=0.6, alpha=0.95))
    for r in range(8):
        ax.plot(x1, ys[r], 'o', color='k', ms=4)
for r in range(8):
    ax.plot(xcol[0], ys[r], 'o', color='k', ms=4)
for c, ttl in enumerate(['stage 1: 2-point DFTs', 'stage 2: 4-point', 'stage 3: 8-point']):
    ax.text((xcol[c] + xcol[c + 1]) / 2, 7.85, ttl, ha='center', fontsize=10.5, weight='bold')
ax.text(5.2, -0.95, 'Each butterfly:  top out = a + W b,  bottom out = a - W b   (W multiplies the lower input; unlabelled W = 1).\n'
        'N = 8 -> 3 stages x 4 butterflies = 12 butterflies = 12 complex multiplications, 24 complex additions.   Input bit-reversed, output natural.',
        ha='center', fontsize=10)
ax.set_xlim(-1.6, 11.8); ax.set_ylim(-1.5, 8.3)
fig.tight_layout(); f.savefig(fig, 'd13_fft_dit8')

# ------------------------------------------------------------------ 6. operation counts
fig, axs = plt.subplots(1, 2, figsize=(12.5, 4.6))
Ns = 2 ** np.arange(1, 13)
axs[0].loglog(Ns, Ns ** 2, 'o-', color=C1, label=r'direct DFT: $N^2$')
axs[0].loglog(Ns, Ns / 2 * np.log2(Ns), 's-', color=C2, label=r'FFT: $(N/2)\log_2 N$')
axs[0].set_xlabel('N'); axs[0].set_ylabel('complex multiplications'); axs[0].legend(fontsize=10)
axs[0].set_title('N = 1024: 1 048 576 against 5 120', fontsize=10.5)
axs[0].annotate('204.8 x', xy=(1024, 1024 ** 2), xytext=(60, 2.2e5), fontsize=11, color=GREY, arrowprops=dict(arrowstyle='->', color=GREY))
axs[1].semilogx(Ns, Ns ** 2 / (Ns / 2 * np.log2(Ns)), 'o-', color=C0)
axs[1].set_xlabel('N'); axs[1].set_ylabel('direct / FFT  (=  2N / log2 N)')
axs[1].set_title('the advantage grows almost linearly with N', fontsize=10.5)
fig.tight_layout(); f.savefig(fig, 'd13_fft_counts')

# ------------------------------------------------------------------ 7. the four linear-phase FIR types
fig, axs = plt.subplots(2, 4, figsize=(16, 6.4))
ex = [('Type I: symmetric, M = 4 (even)', [1, 2, 3, 2, 1.], 1),
      ('Type II: symmetric, M = 3 (odd)', [1, 2, 2, 1.], 1),
      ('Type III: antisymmetric, M = 4 (even)', [1, 2, 0, -2, -1.], -1),
      ('Type IV: antisymmetric, M = 3 (odd)', [1, 2, -2, -1.], -1)]
Omg = np.linspace(0, pi, 600)
notes = ['no forced zero:\nany filter type', 'A(pi) = 0: no high-pass', 'A(0) = A(pi) = 0:\nband-pass only', 'A(0) = 0: no low-pass']
for j, ((ttl, h, sym), note) in enumerate(zip(ex, notes)):
    h = np.array(h)
    Mo = len(h) - 1
    stem(axs[0, j], np.arange(len(h)), h, C0, ttl + f'\n(dashed line: centre of symmetry M/2 = {Mo / 2:g})')
    axs[0, j].axvline(Mo / 2, color=C1, ls='--', lw=1.3)
    Hh = np.exp(-1j * np.outer(Omg, np.arange(len(h)))) @ h * np.exp(1j * Omg * Mo / 2)
    A = Hh.real if sym == 1 else Hh.imag
    axs[1, j].plot(Omg / pi, A, color=C2, lw=2.2)
    axs[1, j].axhline(0, color='k', lw=0.8)
    axs[1, j].set_xlabel(r'$\Omega/\pi$'); axs[1, j].set_title(note, fontsize=10.5, color=RED)
    axs[1, j].set_ylabel('real amplitude A(Ω)' if sym == 1 else 'real amplitude A(Ω) (after the j)')
fig.suptitle(r'linear phase:  $H(e^{j\Omega}) = e^{-j\Omega M/2}A(\Omega)$ (symmetric)  or  $j\,e^{-j\Omega M/2}A(\Omega)$ (antisymmetric),  group delay M/2 samples', fontsize=11)
fig.tight_layout(); f.savefig(fig, 'd13_fir_types')

# ------------------------------------------------------------------ 8. the window method
fig, axs = plt.subplots(1, 3, figsize=(17, 4.9))
wc = 0.3 * pi
M = 40
n = np.arange(M + 1)
stem(axs[0], n, hd_lp(wc, M), C0, 'ideal sinc (delayed by M/2 = 20) and its Hamming-windowed version', ms=4)
axs[0].plot(n, hd_lp(wc, M) * window('hamming', M), 'o-', color=C1, ms=4, lw=1.4, label='times the Hamming window')
axs[0].plot(n, 0.3 * window('hamming', M), '--', color=GREY, lw=1, label='the window (scaled)')
axs[0].legend(fontsize=9.5, loc='upper left')
for nm in ('rect', 'hann', 'hamming', 'blackman'):
    w_, Hh = signal.freqz(hd_lp(wc, M) * window(nm, M), worN=4096)
    axs[1].plot(w_ / pi, 20 * np.log10(np.maximum(np.abs(Hh), 1e-6)), color=cols[nm], label=labs[nm])
axs[1].axvline(0.3, color='0.6', ls=':')
axs[1].set_ylim(-100, 5); axs[1].set_xlim(0, 1)
axs[1].set_xlabel(r'$\Omega/\pi$'); axs[1].set_ylabel('|H| in dB')
axs[1].set_title('M = 40, cutoff 0.3π: the window sets the stopband level\n(-21, -44, -53, -75 dB), not M', fontsize=10.5)
axs[1].legend(fontsize=9.5, loc='upper right')
for Mg, col in ((20, C2), (60, C3), (200, C1)):
    w_, Hh = signal.freqz(hd_lp(wc, Mg), worN=1 << 15)
    axs[2].plot(w_ / pi, np.abs(Hh), color=col, lw=1.5, label=f'M = {Mg}')
axs[2].axhline(1.0895, color='k', ls=':', lw=1)
axs[2].text(0.30, 1.15, '1.0895: an 8.95 % overshoot for every M', fontsize=9.5, ha='left')
axs[2].set_xlim(0.0, 0.6); axs[2].set_ylim(-0.05, 1.22)
axs[2].set_xlabel(r'$\Omega/\pi$'); axs[2].set_ylabel('|H| (linear)')
axs[2].set_title('Gibbs: the rectangular window overshoots 9 % at every length;\nlonger filters only make the wiggles narrower', fontsize=10.5)
axs[2].legend(fontsize=9.5, loc='lower left')
axs[2].annotate('gain 0.5 at wc = 0.3π', xy=(0.3, 0.5), xytext=(0.37, 0.62), fontsize=9.5, arrowprops=dict(arrowstyle='->', color=GREY))
fig.tight_layout(); f.savefig(fig, 'd13_window_design')

# ------------------------------------------------------------------ 9. the bilinear transform
fig, axs = plt.subplots(1, 3, figsize=(17, 5.2))
ax = axs[0]
ax.set_xlim(-3, 3); ax.set_ylim(-3, 3); ax.set_aspect('equal', adjustable='box'); ax.grid(False)
ax.axhline(0, color='0.6', lw=1); ax.axvline(0, color='0.6', lw=1)
T_ = 1.0
# left: s-plane mapped to z-plane; draw on one axes: the unit circle and a few images
tt = np.linspace(0, 2 * pi, 500)
ax.plot(np.cos(tt), np.sin(tt), 'k--', lw=1.5)
ax.fill(np.cos(tt), np.sin(tt), color=C0, alpha=0.12)
for sig, col, lab in ((-0.3, C2, 'σ = -0.3 (left half-plane): inside'), (-1.0, C3, 'σ = -1 (left half-plane): inside'),
                      (1.0, C1, 'σ = +1 (right half-plane): outside')):
    wv = np.linspace(-80, 80, 4000)
    zz = (1 + (sig + 1j * wv) * T_ / 2) / (1 - (sig + 1j * wv) * T_ / 2)
    ax.plot(zz.real, zz.imag, color=col, lw=1.8, label=lab)
ax.plot([1], [0], 'ko'); ax.plot([-1], [0], 'ko')
ax.text(1.12, 0.12, 's = 0 → z = 1', fontsize=9.5)
ax.text(-1.15, 0.12, 's = ∞ → z = -1', fontsize=9.5, ha='right')
ax.set_title('z = (1 + sT/2)/(1 - sT/2): vertical lines of the s-plane\nbecome circles; the jω axis becomes the unit circle', fontsize=10.5)
ax.legend(fontsize=8.6, loc='lower left', framealpha=0.95); ax.set_xlabel('Re z'); ax.set_ylabel('Im z')
ax = axs[1]
wT = np.linspace(0, 12, 500)
ax.plot(wT, 2 * np.arctan(wT / 2), color=C0, lw=2.4, label=r'$\Omega = 2\arctan(\omega T/2)$')
ax.plot(wT, wT, '--', color=GREY, label=r'$\Omega=\omega T$ (no warping)')
ax.axhline(pi, color='k', lw=1, ls=':')
ax.text(8.2, pi + 0.08, r'$\Omega=\pi$: the whole axis $\omega\to\infty$ is squeezed below it', fontsize=9.5, ha='center')
ax.set_xlim(0, 12); ax.set_ylim(0, 3.7)
ax.set_xlabel(r'analog $\omega T$'); ax.set_ylabel(r'digital $\Omega$ (rad/sample)')
Oc_ = 0.2 * pi
wcT = 2 * np.tan(Oc_ / 2)
ax.plot([wcT, wcT], [0, Oc_], color=C1, lw=1.4); ax.plot([0, wcT], [Oc_, Oc_], color=C1, lw=1.4)
ax.annotate(r'pre-warp: to land at $\Omega_c=0.2\pi$' + '\n' + r'design the analog filter at' + '\n' + r'$\omega_c T = 2\tan(\Omega_c/2)=0.650$', xy=(wcT, Oc_),
            xytext=(2.4, 1.35), fontsize=9.5, color=C1, arrowprops=dict(arrowstyle='->', color=C1))
ax.set_title('frequency warping: no aliasing, but the axis is bent', fontsize=10.5); ax.legend(fontsize=9.5, loc='lower right')
ax = axs[2]
Om_ = np.linspace(0, pi, 800)
Kp = np.tan(0.5 * 1.0)
b1, a1 = Kp / (1 + Kp), (1 - Kp) / (1 + Kp)
Hbil = np.abs(b1 * (1 + np.exp(-1j * Om_)) / (1 - a1 * np.exp(-1j * Om_)))
Hii = np.abs(1 / (1 - np.exp(-1) * np.exp(-1j * Om_)))
Han = 1 / np.sqrt(1 + Om_ ** 2)
ax.plot(Om_, Han, color=GREY, lw=2, label=r'analog $1/(s+1)$, read at $\omega=\Omega/T$, $T=1$')
ax.plot(Om_, Hii, color=C1, lw=2, label='impulse invariance (aliasing: gain too high, DC 1.58)')
ax.plot(Om_, Hbil, color=C0, lw=2, label='bilinear, pre-warped so that -3 dB is at Ω = 1')
ax.axhline(1 / np.sqrt(2), color='k', ls=':', lw=1); ax.axvline(1.0, color='k', ls=':', lw=1)
ax.text(2.0, 0.73, '-3 dB', fontsize=9.5)
ax.set_xlabel(r'$\Omega$ (rad/sample)'); ax.set_ylabel('magnitude'); ax.set_xlim(0, pi); ax.set_ylim(0, 1.7)
ax.set_title('one RC low-pass, two digital versions', fontsize=10.5); ax.legend(fontsize=8.6, loc='upper right')
fig.tight_layout(); f.savefig(fig, 'd13_bilinear')

# ------------------------------------------------------------------ 10. an IIR design (Butterworth order 6, bilinear) against a linear-phase FIR
from math import comb
Op, Os = 0.2 * pi, 0.3 * pi
wp_ = 2 * np.tan(Op / 2)
Nb = 6
wc_an = wp_ / (10 ** 0.1 - 1) ** (1 / (2 * Nb))
Oc_d = 2 * np.arctan(wc_an / 2)
wcx = np.tan(Oc_d / 2)
sk = wcx * np.exp(1j * (pi / 2 + (2 * np.arange(Nb) + 1) * pi / (2 * Nb)))
zk = (1 + sk) / (1 - sk)
aa = np.real(np.poly(zk)); bb = np.array([comb(Nb, i) for i in range(Nb + 1)], float); bb *= aa.sum() / bb.sum()
fig, axs = plt.subplots(1, 3, figsize=(17, 5.0))
ax = axs[0]
w_, Hd = signal.freqz(bb, aa, worN=4096)
ax.plot(w_ / pi, 20 * np.log10(np.maximum(np.abs(Hd), 1e-6)), color=C0)
ax.plot([0.2], [-1], 'o', color=C1); ax.plot([0.3], [-15], 's', color=C1)
ax.annotate('spec: -1 dB at 0.2π\n(met exactly)', xy=(0.2, -1), xytext=(0.32, -4), fontsize=9.5, color=C1, arrowprops=dict(arrowstyle='->', color=C1))
ax.annotate('spec: -15 dB at 0.3π\n(actual -17.7 dB)', xy=(0.3, -15), xytext=(0.45, -30), fontsize=9.5, color=C1, arrowprops=dict(arrowstyle='->', color=C1))
ax.set_ylim(-80, 3); ax.set_xlim(0, 1); ax.set_xlabel(r'$\Omega/\pi$'); ax.set_ylabel('|H| in dB')
ax.set_title('Butterworth, order 6 (N = 5.30 rounded up), bilinear with pre-warping', fontsize=10.5)
ax = axs[1]
tt = np.linspace(0, 2 * pi, 400)
ax.plot(np.cos(tt), np.sin(tt), 'k--', lw=1.3); ax.axhline(0, color='0.6', lw=1); ax.axvline(0, color='0.6', lw=1)
ax.plot(zk.real, zk.imag, 'x', color=C1, ms=11, mew=2.5, label='6 poles, all inside: stable')
ax.plot([-1], [0], 'o', mfc='white', mec=C0, ms=10, mew=2.2, label='6 zeros, all at z = -1')
ax.legend(fontsize=9.5, loc='lower center', framealpha=0.95)
ax.set_xlim(-1.6, 1.6); ax.set_ylim(-1.6, 1.6); ax.set_aspect('equal', adjustable='box'); ax.grid(False)
ax.set_xlabel('Re z'); ax.set_ylabel('Im z'); ax.set_title('the digital filter: zeros at the image of s = ∞', fontsize=10.5)
ax = axs[2]
wg = np.linspace(0.001, 0.6 * pi, 400)
_, gd = signal.group_delay((bb, aa), w=wg)
ax.plot(wg / pi, gd, color=C0, lw=2, label='IIR (order 6): delay varies with frequency')
ax.axhline(33.0, color=C2, lw=2, label='FIR, Type I (Hamming, M = 66): constant 33')
ax.set_ylim(0, 40); ax.set_xlabel(r'$\Omega/\pi$'); ax.set_ylabel('group delay (samples)')
ax.set_title('group delay: varies for the IIR, constant for the FIR', fontsize=10.5); ax.legend(fontsize=9.5, loc='center right')
fig.tight_layout(); f.savefig(fig, 'd13_iir_design')

# ------------------------------------------------------------------ PYQ 2019 Q28: the six-point graph
fig, axs = plt.subplots(1, 2, figsize=(15, 5.6), gridspec_kw={'width_ratios': [1.55, 1]})
ax = axs[0]
ax.axis('off')
rows = {0: 5, 3: 4.4, 1: 3, 4: 2.4, 2: 1, 5: 0.4}
xL, xM, xR = 0.0, 2.6, 6.0
kw = dict(arrowstyle='->', lw=1.3, color='0.25', shrinkA=0, shrinkB=0, mutation_scale=10)
for a, b, yc in ((0, 3, 0), (1, 4, 1), (2, 5, 2)):
    yt, yb = rows[a], rows[b]
    ax.annotate('', xy=(xM, yt), xytext=(xL, yt), arrowprops=kw)
    ax.annotate('', xy=(xM, yb), xytext=(xL, yb), arrowprops=kw)
    ax.annotate('', xy=(xM, yb), xytext=(xL, yt), arrowprops=kw)
    ax.annotate('', xy=(xM, yt), xytext=(xL, yb), arrowprops=kw)
    ax.text(xL + 1.6, yb - 0.32, '-1', color=C0, fontsize=10, ha='center')
    ax.text(xL - 0.2, yt, f'x[{a}]', ha='right', va='center', fontsize=11)
    ax.text(xL - 0.2, yb, f'x[{b}]', ha='right', va='center', fontsize=11)
    ax.plot([xL, xL, xM, xM], [yt, yb, yt, yb], 'ko', ms=4)
outs = {'a1': (rows[3], 1.0, r'$a_1=1$'), 'a2': (rows[4], W(6, 1), r'$a_2=W_6$'), 'a3': (rows[5], W(6, 2), r'$a_3=W_6^2$')}
tgt = (xR, 3.0)
for key, (yy, val, lab) in outs.items():
    ax.annotate('', xy=tgt, xytext=(xM, yy), arrowprops=dict(arrowstyle='->', lw=1.4, color=C1, shrinkA=0, shrinkB=0, mutation_scale=10))
ax.text(xM + 1.5, rows[3] + 0.12, r'$a_1$', color=C1, fontsize=12)
ax.text(xM + 1.5, rows[4] + 0.35, r'$a_2$', color=C1, fontsize=12)
ax.text(xM + 1.5, rows[5] + 0.3, r'$a_3$', color=C1, fontsize=12)
ax.plot(tgt[0], tgt[1], 'o', color=C1, ms=7)
ax.text(tgt[0] + 0.15, tgt[1], 'X[1]', fontsize=12, va='center')
ax.text(xM + 0.12, rows[3] + 0.22, 'x0 - x3', fontsize=9, color=GREY)
ax.text(xM + 0.12, rows[4] - 0.3, 'x1 - x4', fontsize=9, color=GREY)
ax.text(xM + 0.12, rows[5] - 0.3, 'x2 - x5', fontsize=9, color=GREY)
ax.text(3.1, -0.75, r'$X[1]=(x_0-x_3)\cdot 1+(x_1-x_4)\,W_6+(x_2-x_5)\,W_6^{2}$  →  (C)', fontsize=12.5, ha='center', color=C1)
ax.set_xlim(-1.3, 7.3); ax.set_ylim(-1.3, 5.7)
ax.set_title('2019 Q28: only the lower (difference) outputs reach X[1]', fontsize=10.5)
ax = axs[1]
ax.plot(np.cos(tt), np.sin(tt), 'k--', lw=1.3); ax.axhline(0, color='0.6', lw=1); ax.axvline(0, color='0.6', lw=1)
for k in range(6):
    z_ = W(6, k)
    used = k in (0, 1, 2)
    ax.plot(z_.real, z_.imag, 'o', color=C1 if used else 'k', ms=10 if used else 7, zorder=5)
    lab = {0: r'$W_6^0=1$', 1: r'$W_6$', 2: r'$W_6^2$', 3: r'$W_6^3=-1$', 4: r'$W_6^4$', 5: r'$W_6^5$'}[k]
    ax.text(1.22 * z_.real, 1.22 * z_.imag, lab, ha='center', va='center', fontsize=10.5, color=C1 if used else 'k')
ax.set_xlim(-1.7, 1.7); ax.set_ylim(-1.5, 1.5); ax.set_aspect('equal', adjustable='box'); ax.grid(False)
ax.set_title(r'$W_6=e^{-j2\pi/6}$: six points on the circle, clockwise', fontsize=10.5)
ax.text(0, 0.02, r'$W_6^3=-1$ is why' + '\n' + r'$x_3,x_4,x_5$ enter with a minus' + '\n' + r'(the $k=1$ output)', ha='center', va='center', fontsize=9.5, color=GREY, bbox=dict(fc='white', ec='none', alpha=0.95, pad=2))
fig.tight_layout(); f.savefig(fig, 'd13_pyq_2019q28')

# ------------------------------------------------------------------ PYQ 2020 Q29
fig, axs = plt.subplots(1, 2, figsize=(14, 4.7))
n8 = np.arange(8)
tc = np.linspace(0, 7, 400)
axs[0].plot(tc, np.cos(pi * tc / 2), color='0.7', lw=1.6, label=r'$\cos(200\pi t)$ with $t=n/400$, i.e. $\cos(\pi n/2)$')
stem(axs[0], n8, np.cos(pi * n8 / 2), C0, 'the 8 samples: {1, 0, -1, 0, 1, 0, -1, 0}', 'n')
axs[0].legend(fontsize=9.5, loc='upper center'); axs[0].set_ylim(-1.35, 1.9)
X8 = np.abs(np.fft.fft(np.cos(pi * n8 / 2)))
stem(axs[1], n8, X8, C1, '|X[k]|: exactly two non-zero bins, X[2] = X[6] = 4', 'bin k')
for k in (2, 6):
    axs[1].text(k, 4.35, '4', ha='center', fontsize=11)
axs[1].set_ylim(0, 5.3)
secax = axs[1].secondary_xaxis('top', functions=(lambda k: k * 50.0, lambda fq: fq / 50.0))
secax.set_xlabel('frequency (Hz): bin spacing f_s/N = 400/8 = 50 Hz')
secax.set_xticks([0, 100, 200, 300])
axs[1].annotate('100 Hz = bin 2', xy=(2, 4), xytext=(2.4, 4.7), fontsize=9.5, color=GREY, arrowprops=dict(arrowstyle='->', color=GREY))
axs[1].annotate('300 Hz = bin 6\n(= -100 Hz)', xy=(6, 4), xytext=(6.0, 2.4), fontsize=9.5, color=GREY, ha='center', arrowprops=dict(arrowstyle='->', color=GREY))
fig.tight_layout(); f.savefig(fig, 'd13_pyq_2020q29')

# ------------------------------------------------------------------ PYQ 2021 Q5
fig, axs = plt.subplots(1, 2, figsize=(15, 4.7))
yl = np.convolve(np.ones(16), np.ones(16))
nn31 = np.arange(31)
ax = axs[0]
ml, sl, bl = ax.stem(nn31[:15], yl[:15], linefmt=C0, markerfmt='o', basefmt='k-', label='n = 0..14  (alias y[n + 16] lands on it)')
plt.setp(ml, color=C0)
ml, sl, bl = ax.stem(nn31[15:16], yl[15:16], linefmt=C2, markerfmt='o', basefmt='k-', label='n = 15  (no partner: y[31] does not exist)')
plt.setp(ml, color=C2, ms=9)
ml, sl, bl = ax.stem(nn31[16:], yl[16:], linefmt=ORANGE, markerfmt='o', basefmt='k-', label='n = 16..30  (wrap onto n - 16)')
plt.setp(ml, color=ORANGE)
ax.set_title('linear convolution of two 16-point sequences (boxcars here):\n31 samples, indices 0 ... 30', fontsize=10.5)
ax.set_xlabel('n'); ax.legend(fontsize=9, loc='upper right'); ax.set_ylim(0, 19)
ax = axs[1]
zc = np.array([yl[k] + (yl[k + 16] if k + 16 < 31 else 0) for k in range(16)])
ml, sl, bl = ax.stem(np.arange(16), zc, linefmt=C1, markerfmt='o', basefmt='k-')
plt.setp(ml, color=C1)
ax.plot(np.arange(16), yl[:16], 's', color=C0, ms=6, label='y[k] (linear)')
ax.plot([15], [yl[15]], 'o', mfc='none', mec=C2, ms=16, mew=2.5, label='z[15] = y[15]: the only k where they agree')
ax.set_title('16-point circular convolution  z[k] = y[k] + y[k + 16]  (k = 15: no alias)', fontsize=10.5)
ax.set_xlabel('k'); ax.legend(fontsize=9.5, loc='lower right'); ax.set_ylim(0, 19)
ax.text(7, 17.5, 'here z[k] = 16 for every k; y[k] = k + 1 is smaller for k < 15', fontsize=9.5, ha='center', color=GREY)
fig.tight_layout(); f.savefig(fig, 'd13_pyq_2021q5')

# ------------------------------------------------------------------ PYQ 2022 Q55 and 2024 Q59
fig, axs = plt.subplots(2, 3, figsize=(15, 7.0))
x8 = np.array([1, 0, 0, 0, 2, 0, 0, 0.])
X8c = np.fft.fft(x8)
stem(axs[0, 0], np.arange(8), x8, C0, 'x = {1,0,0,0,2,0,0,0}   (N = 8)', 'n')
stem(axs[0, 1], np.arange(8), X8c.real, C2, 'X = DFT(x) = 1 + 2(-1)^k', 'k')
y8 = np.fft.fft(X8c).real
stem(axs[0, 2], np.arange(8), y8, C1, 'y = DFT(DFT(x)) = N x[(-n) mod N]', 'n')
axs[0, 2].text(0.25, 8.2, 'y[0] = 8', ha='left', fontsize=11, color=C1)
axs[0, 2].text(4, 17.2, '16', ha='center', fontsize=11, color=C1)
axs[0, 2].set_ylim(0, 19)
axs[0, 0].set_ylim(0, 2.8); axs[0, 1].set_ylim(-1.8, 3.8)
xq = np.array([1, 2, 1, 3.])
stem(axs[1, 0], np.arange(4), xq, C0, 'x = {1,2,1,3}   (N = 4)', 'n')
F2 = np.fft.fft(np.fft.fft(xq)).real
stem(axs[1, 1], np.arange(4), F2, C2, 'DFT(DFT(x)) = 4 x[(-n) mod 4] = {4,12,4,8}', 'n')
F4 = np.fft.fft(np.fft.fft(np.fft.fft(np.fft.fft(xq)))).real
stem(axs[1, 2], np.arange(4), F4, C1, 'y = F⁴ x = N² x = 16 x = {16,32,16,48}', 'n')
for n_, v in enumerate(F4):
    axs[1, 2].text(n_, v + 2.5, f'{v:g}', ha='center', fontsize=10)
axs[1, 2].set_ylim(0, 72)
axs[1, 2].text(1.2, 58, 'Y[0] = sum y = 112\n(y[0] = 16 is NOT the question)', ha='center', fontsize=10, color=C1)
for ax in axs[1, :]:
    ax.set_xticks([0, 1, 2, 3])
for ax in axs[1, :2]:
    ax.set_ylim(0, 15)
fig.suptitle('2022 Q55 (top):  y[0] = 8;        2024 Q59 (bottom):  Y[0] = 16 (1+2+1+3) = 112', fontsize=11)
fig.tight_layout(); f.savefig(fig, 'd13_pyq_repeated_dft')

print('Day 13 figures done')
