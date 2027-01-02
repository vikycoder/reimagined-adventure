"""Regenerates every Day 10 figure in ../figures (prefix d10_).   Needs: matplotlib numpy scipy"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))

import matplotlib.pyplot as plt
import numpy as np
from fig_helpers import COLORS, Figs

f = Figs(os.path.join(HERE, '..', 'figures'))
C0, C1, C2, C3, C4 = COLORS[0], COLORS[1], COLORS[2], COLORS[3], COLORS[4]
pi = np.pi
u = lambda t: np.where(t >= 0, 1.0, 0.0)
rect = lambda t: np.where(np.abs(t) < 0.5, 1.0, 0.0)
tri = lambda t: np.maximum(1 - np.abs(t), 0.0)


def arrow_x(ax, x, y, s):
    ax.annotate('', xy=(x, y), xytext=(x, 0), arrowprops=dict(arrowstyle='-|>', color=C1, lw=1.8))
    ax.text(x, y + 0.05, s, ha='center', color=C1, fontsize=10)


# ------------------------------------------------------------------ 1. a gallery of transform pairs
fig, axs = plt.subplots(2, 5, figsize=(16, 5.4))
t = np.linspace(-4, 4, 4001)
w = np.linspace(-14, 14, 4001)
pairs = [
    ('rect(t)  ->  sinc', rect(t), np.sinc(w / (2 * pi)), (-2, 2), '|sin(ω/2)/(ω/2)|'),
    ('e^{-t}u(t)  ->  1/(1+jω)', np.exp(-t.clip(0)) * u(t), 1 / np.sqrt(1 + w ** 2), (-1, 4), '1/√(1+ω²)'),
    ('e^{-|t|}  ->  2/(1+ω²)', np.exp(-np.abs(t)), 2 / (1 + w ** 2), (-4, 4), '2/(1+ω²)'),
    ('e^{-t²}  ->  √π e^{-ω²/4}', np.exp(-t ** 2), np.sqrt(pi) * np.exp(-w ** 2 / 4), (-3, 3), '√π e^{-ω²/4}'),
    ('tri(t)  ->  sinc²', tri(t), np.sinc(w / (2 * pi)) ** 2, (-2, 2), 'sinc²(ω/2π)'),
]
for k, (ttl, xt, Xw, xl, yl) in enumerate(pairs):
    axs[0, k].plot(t, xt, color=C0); axs[0, k].set_title(ttl, fontsize=11); axs[0, k].set_xlim(*xl); axs[0, k].set_xlabel('t')
    axs[1, k].plot(w, np.abs(Xw), color=C1); axs[1, k].set_xlabel('ω (rad/s)'); axs[1, k].set_title('|X(jω)| = ' + yl, fontsize=10)
    axs[1, k].set_xlim(-14, 14)
axs[0, 0].set_ylabel('x(t)'); axs[1, 0].set_ylabel('|X(jω)|')
fig.tight_layout(); f.savefig(fig, 'd10_pairs')

# ------------------------------------------------------------------ 2. narrow in time = wide in frequency
fig, axs = plt.subplots(1, 2, figsize=(11.5, 3.3))
w = np.linspace(-30, 30, 6001)
for T, col in ((0.5, C0), (1.0, C1), (2.0, C2)):
    axs[0].plot(t, rect(t / T), color=col, label=f'width {T:g}')
    axs[1].plot(w, T * np.sinc(w * T / (2 * pi)), color=col, label=f'first null at ω = 2π/{T:g} = {2 * pi / T:.1f}')
axs[0].set_title('rect(t/T): T = 0.5, 1, 2'); axs[0].set_xlabel('t'); axs[0].legend(fontsize=9, loc='upper right'); axs[0].set_xlim(-2, 2)
axs[1].set_title('X(jω) = T sinc(ωT/2π): height ∝ T, width ∝ 1/T'); axs[1].set_xlabel('ω (rad/s)'); axs[1].legend(fontsize=8.5, loc='upper right'); axs[1].set_xlim(-30, 30)
fig.tight_layout(); f.savefig(fig, 'd10_scaling')

# ------------------------------------------------------------------ 3. modulation and products: spectra shift and add
fig, axs = plt.subplots(1, 3, figsize=(15, 3.2))
fr = np.linspace(-25, 25, 5001)
X = tri(fr / 5)
axs[0].plot(fr, X, color=C0); axs[0].set_title('x(t), bandwidth B = 5'); axs[0].set_xlabel('f'); axs[0].set_ylim(0, 1.15)
axs[1].plot(fr, 0.5 * tri((fr - 15) / 5) + 0.5 * tri((fr + 15) / 5), color=C1)
axs[1].set_title('x(t)cos(2π·15t): two copies, half height'); axs[1].set_xlabel('f'); axs[1].set_ylim(0, 1.15)
axs[1].annotate('', xy=(20, 0.62), xytext=(10, 0.62), arrowprops=dict(arrowstyle='<->', color='k')); axs[1].text(15, 0.66, 'width 2B', ha='center')
X2 = 2 * tri(2 * fr / 5)
conv = np.convolve(X, X2, mode='same') * (fr[1] - fr[0])
axs[2].plot(fr, X / X.max(), color=C0, lw=1.2, label='X (B = 5)'); axs[2].plot(fr, X2 / X2.max(), color=C3, lw=1.2, label='spectrum of x(1 + t/2) (B = 2.5)')
axs[2].plot(fr, conv / conv.max(), color=C1, label='product x(t)x(1 + t/2): B = 7.5'); axs[2].set_xlabel('f'); axs[2].legend(fontsize=8, loc='center right', bbox_to_anchor=(1.0, 0.62)); axs[2].set_title('product in time = convolution: widths add (2021 Q4)')
fig.tight_layout(); f.savefig(fig, 'd10_modulation')

# ------------------------------------------------------------------ 4. sampling in the frequency domain
fig, axs = plt.subplots(4, 1, figsize=(10.5, 8.6), sharex=True)
fr = np.linspace(-9, 9, 9001)
B = 1.0
axs[0].plot(fr, tri(fr / B), color=C0, lw=2.4); axs[0].set_ylabel('X(f)'); axs[0].set_title('original spectrum, band-limited to B = 1 (shown with height 1)')
for ax, fs, ttl in ((axs[1], 3.0, 'fs = 3B: replicas are separated (gap fs − 2B = B)'), (axs[2], 2.0, 'fs = 2B (critical): replicas touch'), (axs[3], 1.4, 'fs = 1.4B < 2B: replicas overlap: ALIASING')):
    tot = 0
    for k in range(-6, 7):
        r = tri((fr - k * fs) / B)
        ax.plot(fr, r, color=C0 if k == 0 else C3, lw=1.3 if k else 2.2)
        tot = tot + r
    if fs < 2 * B:
        ax.plot(fr, tot, color=C1, lw=1.5, ls='--', label='sum (what the sampler produces)'); ax.legend(fontsize=8.5, loc='upper right')
    ax.set_ylabel('X_s(f)·T'); ax.set_title(ttl, fontsize=10.5)
    ax.axvspan(-B, B, color=C2, alpha=0.12)
axs[1].text(0.0, 1.05, 'ideal LPF: gain T, cutoff between B and fs − B', ha='center', fontsize=9, color=C2)
axs[3].set_xlabel('frequency f (in units of B)')
for ax in axs:
    ax.set_xlim(-8, 8); ax.set_ylim(0, 1.5)
fig.tight_layout(); f.savefig(fig, 'd10_sampling_spectra')

# ------------------------------------------------------------------ 5. aliasing in time and the folding diagram
fig, axs = plt.subplots(1, 2, figsize=(13.5, 3.6))
tc = np.linspace(0, 0.1, 4001)
tn = np.arange(0, 11) / 100.0
axs[0].plot(tc, np.cos(2 * pi * 30 * tc), color=C0, label='30 Hz'); axs[0].plot(tc, np.cos(2 * pi * 70 * tc), color=C3, label='70 Hz', lw=1.4)
axs[0].plot(tn, np.cos(2 * pi * 30 * tn), 'o', color=C1, ms=7, label='samples at fs = 100 Hz (identical for both)')
axs[0].set_xlabel('t (s)'); axs[0].set_title('two different tones, one set of samples'); axs[0].legend(fontsize=8.5, loc='upper center', bbox_to_anchor=(0.5, -0.22), ncol=3, frameon=False)
f0 = np.linspace(0, 300, 3001)
fs = 100.0
axs[1].plot(f0, np.abs(f0 - fs * np.round(f0 / fs)), color=C0)
axs[1].axvline(fs / 2, color='0.6', ls=':'); axs[1].text(fs / 2 + 3, 5, 'fs/2', color='0.4')
for fx in (30, 70, 130):
    axs[1].plot([fx], [alias_f := abs(fx - fs * np.round(fx / fs))], 'o', color=C1)
axs[1].set_xlabel('true frequency (Hz)'); axs[1].set_ylabel('apparent frequency (Hz)'); axs[1].set_title('folding: apparent = |f − fs·round(f/fs)|, fs = 100 Hz')
fig.tight_layout(); f.savefig(fig, 'd10_aliasing')

# ------------------------------------------------------------------ 6. reconstruction: sinc interpolation and the zero-order hold
fig, axs = plt.subplots(1, 3, figsize=(16, 3.4))
Ts = 0.4
tt = np.linspace(-2.2, 2.2, 2201)
xs_ = lambda t: np.sinc(t) ** 2
n = np.arange(-10, 11)
axs[0].plot(tt, xs_(tt), color='0.6', lw=1.2, label='x(t) = sinc²(t)')
for k in (-3, 0, 2):
    axs[0].plot(tt, xs_(k * Ts) * np.sinc((tt - k * Ts) / Ts), lw=1.0, color=COLORS[3 + (k % 2)], alpha=0.8)
axs[0].plot(tt, sum(xs_(k * Ts) * np.sinc((tt - k * Ts) / Ts) for k in n), color=C0, lw=1.8, ls='--', label='sum of sincs')
axs[0].plot(n * Ts, xs_(n * Ts), 'o', color=C1, ms=5)
axs[0].set_xlim(-2.2, 2.2); axs[0].set_title('ideal (sinc) interpolation, Ts = 0.4'); axs[0].legend(fontsize=8.5)
zoh = np.repeat(xs_(n * Ts), 200)
tz = np.repeat(n * Ts, 200) + np.tile(np.linspace(0, Ts, 200, endpoint=False), len(n))
axs[1].plot(tt, xs_(tt), color='0.6', lw=1.2); axs[1].step(n * Ts, xs_(n * Ts), where='post', color=C3, label='zero-order hold'); axs[1].plot(n * Ts, xs_(n * Ts), 'o', color=C1, ms=4)
axs[1].set_xlim(-2.2, 2.2); axs[1].set_title('zero-order hold: a staircase (a delay of Ts/2 too)'); axs[1].legend(fontsize=8.5)
fq = np.linspace(0, 2.5, 501)
axs[2].plot(fq, np.abs(np.sinc(fq)), color=C3, label='|H_ZOH(f)| = |sinc(f/fs)|')
axs[2].plot([0.5], [2 / pi], 'o', color=C1); axs[2].text(0.55, 0.68, '2/π = −3.92 dB at fs/2', fontsize=9)
axs[2].axvline(0.5, color='0.6', ls=':'); axs[2].set_xlabel('f / fs'); axs[2].set_title('ZOH droop and the unwanted images'); axs[2].legend(fontsize=8.5)
fig.tight_layout(); f.savefig(fig, 'd10_reconstruction')

# ------------------------------------------------------------------ PYQ figures
# 2020 Q52: piecewise-linear pulse and Parseval
fig, axs = plt.subplots(1, 2, figsize=(12.5, 3.4))
knots = np.array([-1.0, 0.0, 1.0, 2.0, 3.0]); vals = np.array([0.0, 1.0, 3.0, 1.0, 0.0])
tt = np.linspace(-2, 4, 1201)
axs[0].plot(tt, np.interp(tt, knots, vals, left=0, right=0), color=C0); axs[0].fill_between(tt, np.interp(tt, knots, vals, left=0, right=0) ** 2, color=C3, alpha=0.25, label='x² (area = 28/3)')
axs[0].plot(knots, vals, 'o', color=C1, ms=5); axs[0].legend(fontsize=9); axs[0].set_title('x(t): energy = 1/3 + 13/3 + 13/3 + 1/3 = 28/3'); axs[0].set_xlabel('t')
dsl = np.diff(np.diff(np.concatenate([[0], vals, [0]])) / 1.0)
ww = np.linspace(-6, 6, 6001); ww = ww[np.abs(ww) > 1e-9]
Xw = np.array([-np.sum(np.diff(np.concatenate([[0.0], np.diff(vals), [0.0]])) * np.exp(-1j * v * knots)) / v ** 2 for v in ww])
axs[1].plot(ww, np.abs(Xw) ** 2, color=C1); axs[1].set_title('|X(ω)|²:  ∫|X|²dω = 2π·(28/3) = 58.64'); axs[1].set_xlabel('ω (rad/s)')
fig.tight_layout(); f.savefig(fig, 'd10_pyq_2020q52')

# 2022 Q23: same |H|, different phase
fig, axs = plt.subplots(1, 3, figsize=(15, 3.4))
wv = np.linspace(-12, 12, 2401)
alpha = 8.0
Hm = (np.abs(wv) <= alpha).astype(float)
axs[0].plot(wv, Hm, color=C0); axs[0].set_title('|H|: the figure of 2022 Q23 (height 1 on −α…α)'); axs[0].set_xlabel('ω (rad/s)'); axs[0].set_ylim(0, 1.3)
axs[0].set_xticks([-8, 0, 8]); axs[0].set_xticklabels(['−α', '0', 'α'])
tg = np.linspace(-6, 10, 4096, endpoint=False)
Nf = 4096
dt = tg[1] - tg[0]
om = 2 * pi * np.fft.fftfreq(Nf, dt)
xin = np.exp(-(tg - 1.0) ** 2)
for lab, ph, col in (('phase −2ω  (pure delay of 2 s)', -2 * om, C0), ('phase −0.05ω|ω|  (same |H|, not a delay)', -0.05 * om * np.abs(om), C1)):
    Hh = (np.abs(om) <= alpha) * np.exp(1j * ph)
    y = np.fft.ifft(np.fft.fft(xin) * Hh).real
    axs[1].plot(tg, y, color=col, label=lab)
axs[1].plot(tg, xin, color='0.6', ls=':', label='input x(t)')
axs[1].set_title('outputs for a band-limited input (α = 8)'); axs[1].set_xlabel('t (s)'); axs[1].legend(fontsize=8, loc='center right', bbox_to_anchor=(1.0, 0.62)); axs[1].set_xlim(-4, 9)
axs[2].plot(wv, np.where(Hm > 0, -2 * wv, np.nan), color=C0, label='linear'); axs[2].plot(wv, np.where(Hm > 0, -0.05 * wv * np.abs(wv), np.nan), color=C1, label='non-linear')
axs[2].set_title('the two phase responses ∠H (rad)'); axs[2].set_xlabel('ω (rad/s)'); axs[2].legend(fontsize=9)
fig.tight_layout(); f.savefig(fig, 'd10_pyq_2022q23')

# 2023 Q50: occupied bands
fig, ax = plt.subplots(figsize=(11, 3.2))
fk = np.linspace(-20, 20, 4001)       # units of 1e3 pi rad/s
Bq = 4.0
def sh(c):
    return tri((fk - c) / Bq)
ax.plot(fk, 0.5 * (sh(4) + sh(-4)), color=C0, label='x₁(t)cos(4π·10³t): from 0 to 8')
ax.plot(fk, 0.5 * (sh(12) + sh(-12)), color=C3, label='x₂(t)cos(12π·10³t): from 8 to 16')
ax.axvline(16, color=C1, ls='--'); ax.text(16.2, 0.3, 'highest frequency 16π·10³\n⟹ Nyquist rate 32π·10³ rad/s', color=C1, fontsize=10)
ax.set_xlabel('ω (units of π·10³ rad/s)'); ax.set_title('2023 Q50: spectrum of y(t) = x₁cos(4π·10³t) + x₂cos(12π·10³t)'); ax.legend(fontsize=9, loc='upper center', bbox_to_anchor=(0.5, -0.4), ncol=2, frameon=False); ax.set_xlim(-20, 25)
fig.tight_layout(); f.savefig(fig, 'd10_pyq_2023q50')

# 2024 Q44: signals and the mapping
fig, axs = plt.subplots(1, 3, figsize=(15, 3.3))
tt = np.linspace(-3, 3, 3001)
xq = lambda t: -tri(2 * (t + 0.5))
axs[0].plot(tt, xq(tt), color=C0); axs[0].set_title('x(t): inverted triangle on [−1, 0]'); axs[0].set_xlabel('t')
axs[1].plot(tt, tri(tt / 2), color=C1); axs[1].set_title('y(t): triangle on [−2, 2]'); axs[1].set_xlabel('t')
axs[2].plot(tt, xq(tt), color=C0, lw=1.3, label='x(t)'); axs[2].plot(tt, xq(tt / 4), color=C3, lw=1.3, label='x(t/4)  (stretched ×4)')
axs[2].plot(tt, xq((tt - 2) / 4), color=C2, lw=1.3, label='x((t−2)/4)  (delayed by 2)'); axs[2].plot(tt, -xq((tt - 2) / 4), color=C1, lw=2.2, label='−x((t−2)/4) = y(t)')
axs[2].legend(fontsize=8, loc='lower right'); axs[2].set_title('y(t) = −x((t − 2)/4)  ⟹  Y(f) = −4 X(4f) exp(−j4πf)'); axs[2].set_xlabel('t')
fig.tight_layout(); f.savefig(fig, 'd10_pyq_2024q44')

# 2024 Q48: line spectrum of the sampled signal and the band-pass filter
fig, ax = plt.subplots(figsize=(12, 3.6))
for m in range(-3, 4):
    for base, ph in ((4, 'π/3'), (-4, '−π/3')):
        fq = base + 15 * m
        if abs(fq) <= 48:
            ax.vlines(fq, 0, 15, color=C1 if abs(fq) == 19 else C0, lw=2.4 if abs(fq) == 19 else 1.4)
ax.add_patch(plt.Rectangle((18, 0), 2, 17, color=C2, alpha=0.25)); ax.add_patch(plt.Rectangle((-20, 0), 2, 17, color=C2, alpha=0.25))
ax.text(19, 17.4, 'passband of h(t)\n18–20 Hz', ha='center', fontsize=9, color=C2); ax.text(-19, 17.4, '−20…−18 Hz', ha='center', fontsize=9, color=C2)
ax.text(19, -3.1, '19 = 4 + 15', ha='center', fontsize=9, color=C1); ax.text(-19, -3.1, '−19 = −4 − 15', ha='center', fontsize=9, color=C1)
ax.set_xlim(-50, 50); ax.set_ylim(-4.5, 21); ax.set_xlabel('f (Hz)'); ax.set_ylabel('line weight'); ax.set_title('2024 Q48: lines of x_s at ±4 + 15m Hz (weight 15); only ±19 Hz fall in the passband')
fig.tight_layout(); f.savefig(fig, 'd10_pyq_2024q48')

# 2026 Q46: energy fraction within W
fig, ax = plt.subplots(figsize=(9, 3.4))
Bh = np.linspace(0, 40, 4001)
ax.plot(Bh, 2 / pi * np.arctan(2 * pi * Bh / 2), color=C0)
ax.axhline(0.99, color='0.6', ls=':'); ax.plot([20.2626], [0.99], 'o', color=C1)
ax.annotate('99 % of the energy: B = 20.26 Hz\n(63/π = 20.05 < B < 20.37 = 64/π)', xy=(20.26, 0.99), xytext=(22, 0.78), arrowprops=dict(arrowstyle='->'), fontsize=10)
ax.set_xlabel('B (Hz)'); ax.set_ylabel('fraction of energy'); ax.set_title('2026 Q46: x(t) = exp(−2t)u(t):  fraction of energy in |f| < B  =  (2/π) arctan(πB)')
ax.set_ylim(0, 1.05)
fig.tight_layout(); f.savefig(fig, 'd10_pyq_2026q46')

print('done')
