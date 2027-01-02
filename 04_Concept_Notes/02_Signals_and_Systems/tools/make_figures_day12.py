"""Regenerates every Day 12 figure in ../figures (prefix d12_).   Needs: matplotlib numpy scipy"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.gridspec import GridSpec
from scipy import signal
from fig_helpers import COLORS, Figs

f = Figs(os.path.join(HERE, '..', 'figures'))
C0, C1, C2, C3, C4 = COLORS[0], COLORS[1], COLORS[2], COLORS[3], COLORS[4]
pi = np.pi
GREEN, ORANGE, RED = '#2ca02c', '#ff7f0e', '#d62728'


def zplane(ax, poles=(), zeros=(), lim=2.2, title=None, mask=None, shade_color=C0, orders=None):
    """z-plane: unit circle dashed, ROC shaded where mask(|z|) is True, poles as x, zeros as o."""
    ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim)
    ax.grid(False)
    if mask is not None:
        g = np.linspace(-lim, lim, 700)
        xx, yy = np.meshgrid(g, g)
        m = mask(np.hypot(xx, yy)).astype(float)
        ax.contourf(xx, yy, m, levels=[0.5, 1.5], colors=[shade_color], alpha=0.18)
    ax.axhline(0, color='0.6', lw=1); ax.axvline(0, color='0.6', lw=1)
    t = np.linspace(0, 2 * pi, 400)
    ax.plot(np.cos(t), np.sin(t), 'k--', lw=1.3)
    for p in poles:
        ax.plot(np.real(p), np.imag(p), 'x', color=C1, ms=11, mew=2.6, zorder=5)
    for z in zeros:
        ax.plot(np.real(z), np.imag(z), 'o', mfc='white', mec=C0, ms=9, mew=2.2, zorder=5)
    ax.set_xlabel('Re z'); ax.set_ylabel('Im z')
    ax.set_aspect('equal', adjustable='box')
    if title:
        ax.set_title(title, fontsize=10.5)


def stem(ax, n, y, col=C0, title=None, xlabel='n'):
    ax.stem(n, y, linefmt=col, markerfmt='o', basefmt='k-')
    ax.axhline(0, color='k', lw=0.8)
    if title:
        ax.set_title(title, fontsize=10.5)
    ax.set_xlabel(xlabel)


# ------------------------------------------------------------------ 1. the ROC for four kinds of sequence
fig, axs = plt.subplots(1, 4, figsize=(16, 4.6))
cases = [
    (r'right-sided: $0.8^n u[n]$' + '\n' + r'$X=z/(z-0.8)$,  $|z|>0.8$', [0.8], [], lambda r: r > 0.8,
     'unit circle inside the ROC:\nDTFT = X(z) on the circle', GREEN, (1.55, 1.55)),
    (r'left-sided: $-0.8^n u[-n-1]$' + '\n' + r'same $X$,  $|z|<0.8$', [0.8], [], lambda r: r < 0.8,
     'unit circle outside the ROC:\nno DTFT', RED, (0.0, 1.55)),
    (r'two-sided: $0.6^{|n|}$' + '\n' + r'$0.6<|z|<1/0.6$', [0.6, 1 / 0.6], [], lambda r: (r > 0.6) & (r < 1 / 0.6),
     'unit circle inside the ring:\nDTFT exists', GREEN, (0.0, 1.55)),
    (r'finite: $\{1,2,3\}$ at $n=0,1,2$' + '\n' + r'$1+2z^{-1}+3z^{-2}$:  all $z\neq0$', [0, 0],
     list(np.roots([1, 2, 3])), lambda r: r > 0.0, 'double pole at z = 0 only;\nDTFT exists', GREEN, (0.0, 1.55)),
]
for ax, (ttl, ps, zs, mk, note, col, txy) in zip(axs, cases):
    zplane(ax, ps, zs, lim=2.2, title=ttl, mask=mk)
    ax.text(0, -1.85, note, ha='center', va='center', fontsize=9.2, color=col, bbox=dict(fc='white', ec='none', alpha=0.85, pad=1.5))
axs[0].text(1.55, 1.55, 'ROC', color=C0, fontsize=12, ha='center')
axs[1].text(0.0, 0.42, 'ROC', color=C0, fontsize=12, ha='center')
axs[2].text(0.0, 1.32, 'ROC', color=C0, fontsize=12, ha='center')
axs[3].text(1.55, 1.55, 'ROC', color=C0, fontsize=12, ha='center')
fig.tight_layout(); f.savefig(fig, 'd12_roc')

# ------------------------------------------------------------------ 2. one X(z), three ROCs, three different signals
fig = plt.figure(figsize=(15, 7.2))
gs = GridSpec(2, 3, height_ratios=[1.0, 1.05], hspace=0.5, wspace=0.3)
A_, B_ = -1 / 3, 4 / 3
rocs = [
    ('ROC  |z| > 2\ncausal, UNSTABLE', lambda r: r > 2, lambda n: (A_ * 0.5 ** n.astype(float) + B_ * 2.0 ** n.astype(float)) * (n >= 0),
     np.arange(-6, 9), RED, 'grows as 2ⁿ'),
    ('ROC  0.5 < |z| < 2\ntwo-sided, STABLE', lambda r: (r > 0.5) & (r < 2),
     lambda n: A_ * 0.5 ** n.astype(float) * (n >= 0) - B_ * 2.0 ** n.astype(float) * (n <= -1), np.arange(-9, 10), GREEN,
     'decays both ways'),
    ('ROC  |z| < 0.5\nanti-causal, UNSTABLE', lambda r: r < 0.5, lambda n: -(A_ * 0.5 ** n.astype(float) + B_ * 2.0 ** n.astype(float)) * (n <= -1),
     np.arange(-8, 7), RED, 'grows as n → −∞'),
]
for k, (ttl, mk, xf, nn, col, note) in enumerate(rocs):
    ax = fig.add_subplot(gs[0, k])
    zplane(ax, [0.5, 2], [], lim=2.9, title=ttl, mask=mk)
    ax.text(0.5, -2.45, 'poles 0.5 and 2', ha='center', fontsize=9.2, bbox=dict(fc='white', ec='none', alpha=0.85, pad=1))
    ax2 = fig.add_subplot(gs[1, k])
    y = xf(nn)
    stem(ax2, nn, y, col=col, title=r'$x[n]$:  ' + note)
    ax2.set_xlim(nn[0] - 0.7, nn[-1] + 0.7)
fig.suptitle(r'One algebraic $X(z)=1/((1-0.5z^{-1})(1-2z^{-1}))$, three regions of convergence, three different signals', fontsize=12.5, y=0.995)
f.savefig(fig, 'd12_three_rocs')

# ------------------------------------------------------------------ 3. the map z = e^{sT}
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6.2))
T = 1.0
ax1.set_xlim(-3.2, 2.2); ax1.set_ylim(-4.0, 4.0); ax1.grid(False)
ax1.axvspan(-3.2, 0, color=C0, alpha=0.13, lw=0)
ax1.axhline(0, color='0.6', lw=1); ax1.axvline(0, color='k', lw=1.4, ls='--')
for w_ in (pi, -pi):
    ax1.axhline(w_, color='0.4', lw=1, ls=':')
ax1.text(1.45, 3.35, r'$\omega=\pi/T$', fontsize=10, color='0.3'); ax1.text(1.4, -3.55, r'$\omega=-\pi/T$', fontsize=10, color='0.3')
sig_lines = [(-1.5, C2), (-0.5, C3), (0.5, C1)]
om = np.linspace(-pi, pi, 200)
for sg, cl in sig_lines:
    ax1.plot(sg * np.ones_like(om), om, color=cl, lw=2.4)
    ax1.text(sg + 0.07, 2.6, rf'$\sigma={sg}$', color=cl, fontsize=10, rotation=90, va='center')
ax1.plot(np.linspace(-3.2, 2.0, 50), pi / 2 * np.ones(50), color=C4, lw=2.2)
ax1.text(-3.1, pi / 2 + 0.15, r'$\omega=\pi/2$', color=C4, fontsize=10)
ax1.plot(np.linspace(-3.2, 2.0, 50), -pi / 4 * np.ones(50), color='#17becf', lw=2.2)
ax1.text(-3.1, -pi / 4 - 0.45, r'$\omega=-\pi/4$', color='#17becf', fontsize=10)
ax1.text(-3.05, -3.7, 'left half-plane', fontsize=11, color=C0)
ax1.text(0.08, 0.2, r'$j\omega$ axis', fontsize=10, rotation=90, va='bottom')
ax1.set_xlabel(r'$\sigma=\mathrm{Re}\,s$'); ax1.set_ylabel(r'$\omega=\mathrm{Im}\,s$   ($T=1$)')
ax1.set_title(r's-plane: one strip of height $2\pi/T$', fontsize=11)
ax2.set_xlim(-2.2, 2.2); ax2.set_ylim(-2.2, 2.2); ax2.set_aspect('equal', adjustable='box'); ax2.grid(False)
t = np.linspace(0, 2 * pi, 400)
ax2.fill(np.cos(t), np.sin(t), color=C0, alpha=0.13)
ax2.plot(np.cos(t), np.sin(t), 'k--', lw=1.4)
ax2.axhline(0, color='0.6', lw=1); ax2.axvline(0, color='0.6', lw=1)
for sg, cl in sig_lines:
    ax2.plot(np.exp(sg * T) * np.cos(t), np.exp(sg * T) * np.sin(t), color=cl, lw=2.4)
r_ = np.linspace(0, 2.1, 20)
ax2.plot(r_ * np.cos(pi / 2), r_ * np.sin(pi / 2), color=C4, lw=2.2)
ax2.plot(r_ * np.cos(-pi / 4), r_ * np.sin(-pi / 4), color='#17becf', lw=2.2)
ax2.text(0.06, 1.98, r'ray at $\omega T=\pi/2$', color=C4, fontsize=9.5)
ax2.text(1.22, -1.55, r'ray at $-\pi/4$', color='#17becf', fontsize=9.5)
ax2.plot([1.0], [0.0], 'ko', ms=5)
ax2.text(1.04, -0.17, r'$s=0\mapsto z=1$', fontsize=9.5)
ax2.plot([-2.1, 0.0], [0, 0], color='0.3', lw=3.0, alpha=0.35, solid_capstyle='butt')
ax2.text(-2.08, 0.13, r'$\omega=\pm\pi/T$: the negative real axis', fontsize=9.5)
ax2.text(-0.55, -0.66, 'inside the\nunit circle', ha='center', fontsize=10, color=C0)
key = [(-1.5, C2), (-0.5, C3), (0.5, C1)]
for k_, (sg, cl) in enumerate(key):
    ax2.text(-2.1, -1.84 - 0.17 * k_, rf'$\sigma={sg}$  →  $|z|=e^{{{sg}}}={np.exp(sg * T):.2f}$', color=cl, fontsize=9.5)
ax2.set_xlabel('Re z'); ax2.set_ylabel('Im z')
ax2.set_title(r'z-plane:  $z=e^{sT}$  (the strip wraps once around the origin)', fontsize=11)
fig.tight_layout(); f.savefig(fig, 'd12_s_to_z')

# ------------------------------------------------------------------ 4. where the pole sits decides the impulse response
fig, axs = plt.subplots(2, 4, figsize=(16, 7.4))
n = np.arange(0, 26)
th = pi / 4
pole_cases = [
    (r'pole 0.8: smooth decay', [0.8], 0.8 ** n, GREEN, 'ur'),
    (r'pole 0.4: fast decay', [0.4], 0.4 ** n, GREEN, 'ur'),
    (r'pole $-0.8$: alternating, decaying', [-0.8], (-0.8) ** n, ORANGE, 'ur'),
    (r'pole 1: a constant, $u[n]$', [1.0], np.ones_like(n, dtype=float), ORANGE, 'ur'),
    (r'pole 1.1: growing', [1.1], 1.1 ** n, RED, 'ul'),
    (r'pair $0.85e^{\pm j\pi/4}$: decaying oscillation', [0.85 * np.exp(1j * th), 0.85 * np.exp(-1j * th)], 0.85 ** n * np.cos(th * n), GREEN, 'ur'),
    (r'pair $e^{\pm j\pi/4}$: sustained sinusoid', [np.exp(1j * th), np.exp(-1j * th)], np.cos(th * n), ORANGE, 'ur'),
    (r'pair $1.1e^{\pm j\pi/4}$: growing oscillation', [1.1 * np.exp(1j * th), 1.1 * np.exp(-1j * th)], 1.1 ** n * np.cos(th * n), RED, 'ul'),
]
for ax, (ttl, ps, y, col, pos) in zip(axs.ravel(), pole_cases):
    stem(ax, n, y, col=col, title=ttl)
    lo, hi = min(0, float(np.min(y))), float(np.max(y))
    span = hi - lo
    ax.set_ylim(lo - 0.05 * span, hi + 0.85 * span)
    ax.set_xlim(-1, 26)
    x0 = 0.60 if pos == 'ur' else 0.04
    ins = ax.inset_axes([x0, 0.58, 0.36, 0.40])
    zplane(ins, ps, [], lim=1.45, mask=None)
    ins.set_xticks([]); ins.set_yticks([]); ins.set_xlabel(''); ins.set_ylabel('')
    for sp in ins.spines.values():
        sp.set_visible(True); sp.set_color('0.7')
fig.suptitle('Causal sequences: the impulse response is decided by where the pole(s) sit relative to the unit circle', fontsize=12.5)
fig.tight_layout(rect=(0, 0, 1, 0.97)); f.savefig(fig, 'd12_pole_locations')

# ------------------------------------------------------------------ 5. frequency response from the pole-zero plot
fig = plt.figure(figsize=(15, 8.2))
gs = GridSpec(2, 3, height_ratios=[1.0, 0.85], hspace=0.38, wspace=0.3)
Om = np.linspace(0, pi, 600)
zc = np.exp(1j * Om)
O0 = 1.2
configs = [
    (r'low-pass:  $H=1/(1-0.5z^{-1})$', [0.5], [], 1 / (1 - 0.5 / zc), 0.7, 'pole near z = 1\n→ gain peaks at Ω = 0'),
    (r'high-pass:  $H=1/(1+0.5z^{-1})$', [-0.5], [], 1 / (1 + 0.5 / zc), 2.6, 'pole near z = −1\n→ gain peaks at Ω = π'),
    (r'notch:  zeros $e^{\pm j1.2}$, poles $0.9e^{\pm j1.2}$', [0.9 * np.exp(1j * O0), 0.9 * np.exp(-1j * O0)], [np.exp(1j * O0), np.exp(-1j * O0)],
     (zc ** 2 - 2 * np.cos(O0) * zc + 1) / (zc ** 2 - 1.8 * np.cos(O0) * zc + 0.81), 0.7, 'zero ON the circle\n→ exact null at Ω = 1.2'),
]
for k, (ttl, ps, zs, Hv, probe, note) in enumerate(configs):
    ax = fig.add_subplot(gs[0, k])
    zplane(ax, ps, zs, lim=1.6, title=ttl)
    zp = np.exp(1j * probe)
    ax.plot(zp.real, zp.imag, 's', color=C4, ms=8, zorder=6)
    for p in ps[:1] + zs[:1]:
        ax.plot([zp.real, np.real(p)], [zp.imag, np.imag(p)], color='0.35', lw=1.2, ls='-')
    ax.text(0, -1.38, note, ha='center', va='center', fontsize=9.2, bbox=dict(fc='white', ec='none', alpha=0.85, pad=1.2))
    ax2 = fig.add_subplot(gs[1, k])
    ax2.plot(Om, np.abs(Hv), color=C0, lw=2.4)
    ax2.axvline(probe, color=C4, lw=1.2, ls=':')
    if k == 2:
        ax2.plot([O0], [0.0], 'o', color=C1, ms=7, zorder=6)
        ax2.text(O0 + 0.08, 0.12, 'null at Ω = 1.2', fontsize=9.5, color=C1)
    ax2.set_xlim(0, pi); ax2.set_xticks([0, pi / 4, pi / 2, 3 * pi / 4, pi]); ax2.set_xticklabels(['0', 'π/4', 'π/2', '3π/4', 'π'])
    ax2.set_xlabel('Ω (rad/sample)'); ax2.set_ylabel(r'$|H(e^{j\Omega})|$')
    ax2.set_ylim(0, max(1.3, float(np.max(np.abs(Hv))) * 1.15))
fig.suptitle(r'$|H(e^{j\Omega})|$ = (distances from $e^{j\Omega}$ to the zeros) ÷ (distances to the poles): a pole near the circle raises the gain, a zero on it makes a null', fontsize=12, y=0.995)
f.savefig(fig, 'd12_dtft_geometry')

# ------------------------------------------------------------------ 6. DTFT pairs and the periodic summation
fig, axs = plt.subplots(2, 2, figsize=(14.5, 9.2))
Og = np.linspace(-2 * pi, 2 * pi, 2001)
ax = axs[0, 0]
for a, cl in [(0.5, C2), (0.8, C0), (-0.5, C3)]:
    ax.plot(Og, np.abs(1 / (1 - a * np.exp(-1j * Og))), color=cl, label=rf'$a={a}$')
ax.set_title(r'$a^n u[n]\;\leftrightarrow\;1/(1-ae^{-j\Omega})$: always $2\pi$-periodic', fontsize=10.5)
ax.set_xlabel('Ω'); ax.set_ylabel('|X|')
ax.set_xticks([-2 * pi, -pi, 0, pi, 2 * pi]); ax.set_xticklabels(['−2π', '−π', '0', 'π', '2π'])
ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.17), ncol=3, frameon=False)
ax = axs[0, 1]
Nr = 8
Xr = np.abs(np.exp(-1j * np.outer(Og, np.arange(Nr))).sum(axis=1))
ax.plot(Og, Xr, color=C0)
for k in range(-7, 8):
    if k % Nr != 0:
        ax.plot([2 * pi * k / Nr], [0], 'o', color=C1, ms=5)
ax.text(0, 8.5, 'peak N = 8', ha='center', fontsize=10)
ax.set_ylim(0, 10)
ax.set_title(r'8-point rectangle: $|\sin(N\Omega/2)/\sin(\Omega/2)|$, nulls at $2\pi k/8$', fontsize=10.5)
ax.set_xlabel('Ω'); ax.set_ylabel('|X|')
ax.set_xticks([-2 * pi, -pi, 0, pi, 2 * pi]); ax.set_xticklabels(['−2π', '−π', '0', 'π', '2π'])
ax = axs[1, 0]
Ts = 1.5
Oo = np.linspace(-2 * pi, 2 * pi, 2001)
tot = np.zeros_like(Oo)
for k in range(-4, 5):
    cp = np.sqrt(2 * pi) * np.exp(-((Oo - 2 * pi * k) / Ts) ** 2 / 2) / Ts
    tot += cp
    ax.plot(Oo, cp, color='0.6', lw=1.3, label='copies of $X_c(j\\Omega/T)/T$' if k == 0 else None)
ax.plot(Oo, tot, color=C0, lw=2.6, label='their sum = DTFT of the samples')
ax.set_title(r'sampling a Gaussian ($T=1.5$): DTFT = periodised $X_c$, overlaps are aliasing', fontsize=10.5)
ax.set_xlabel('Ω'); ax.set_ylabel('X')
ax.set_xticks([-2 * pi, -pi, 0, pi, 2 * pi]); ax.set_xticklabels(['−2π', '−π', '0', 'π', '2π'])
ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.17), ncol=2, frameon=False)
ax = axs[1, 1]
Oh = np.linspace(-pi, pi, 4001)
for a, cl in [(0.9, C2), (0.99, C0)]:
    ax.plot(Oh, (1 / (1 - a * np.exp(-1j * Oh))).real, color=cl, label=rf'Re $X_a$,  $a={a}$')
ax.axhline(0.5, color='k', lw=1, ls='--')
ax.text(-3.05, 1.6, 'Re X → 1/2 away from Ω = 0  (dashed)', fontsize=9.5)
ax.set_ylim(0, 12)
ax.set_title(r'$u[n]$ as the limit $a\to1$: $\mathrm{Re}\,X\to\frac{1}{2}+\pi\delta(\Omega)$ (area of the spike = $\pi$)', fontsize=10.5)
ax.set_xlabel('Ω'); ax.set_ylabel('Re X')
ax.set_xticks([-pi, -pi / 2, 0, pi / 2, pi]); ax.set_xticklabels(['−π', '−π/2', '0', 'π/2', 'π'])
ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.17), ncol=2, frameon=False)
fig.tight_layout(); f.savefig(fig, 'd12_dtft_pairs')

# ------------------------------------------------------------------ 7. all-pass systems (and 2020 Q53)
fig, axs = plt.subplots(2, 2, figsize=(14, 9.6))
a_ap = 0.6
zplane(axs[0, 0], [a_ap], [1 / a_ap], lim=2.0, title=r'all-pass $(z^{-1}-a)/(1-az^{-1})$, $a=0.6$: zero = $1/a$, pole = $a$')
axs[0, 0].plot([a_ap, 1 / a_ap], [0, 0], color='0.4', lw=1.2, ls=':')
axs[0, 0].text(0.0, -1.62, 'pole a = 0.6,  zero 1/a = 1.67  (reciprocal)', ha='center', fontsize=9.5, bbox=dict(fc='white', ec='none', alpha=0.9, pad=1))
Og = np.linspace(0.001, pi - 0.001, 3000)
ax = axs[0, 1]
for a, cl in [(0.3, C2), (0.6, C0), (0.9, C1)]:
    Hh = (np.exp(-1j * Og) - a) / (1 - a * np.exp(-1j * Og))
    ax.plot(Og, np.unwrap(np.angle(Hh)), color=cl, label=rf'$a={a}$')
ax.set_title('phase: from 0 at Ω = 0 down to −π at Ω = π (one pole inside)', fontsize=10.5)
ax.set_xlabel('Ω'); ax.set_ylabel('∠H (rad)'); ax.set_xlim(0, pi)
ax.set_xticks([0, pi / 2, pi]); ax.set_xticklabels(['0', 'π/2', 'π'])
ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.17), ncol=3, frameon=False)
ax = axs[1, 0]
Ot = np.linspace(-pi, pi, 3000)
for a, cl in [(0.3, C2), (0.6, C0), (0.9, C1)]:
    ax.plot(Ot, (1 - a * a) / (1 + a * a - 2 * a * np.cos(Ot)), color=cl, label=rf'$a={a}$')
ax.axhline(1, color='k', ls='--', lw=1)
ax.text(-3.0, 9.0, 'dashed line: the mean over a period is 1 sample', fontsize=9.5)
ax.set_ylim(0, 10)
ax.set_title(r'group delay $\tau_g=(1-a^2)/(1+a^2-2a\cos\Omega)$  (area = $2\pi$)', fontsize=10.5)
ax.set_xlabel('Ω'); ax.set_ylabel('τ_g (samples)')
ax.set_xticks([-pi, 0, pi]); ax.set_xticklabels(['−π', '0', 'π'])
ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.17), ncol=3, frameon=False)
ax = axs[1, 1]
Oq = np.linspace(0, pi, 600)
for al, cl, ls in [(-2.0, C2, '-'), (-0.5, C3, '-'), (2.0, C1, '--'), (-1.5, C4, '--')]:
    ax.plot(Oq, np.abs((np.exp(1j * Oq) - al) / (np.exp(1j * Oq) + 0.5)), color=cl, ls=ls, label=rf'$\alpha={al}$')
ax.set_ylim(0, 6.5)
ax.set_title(r'2020 Q53:  $|H|/|K|$ for $H=K(z-\alpha)/(z+0.5)$', fontsize=10.5)
ax.text(0.08, 5.95, r'green: flat at $2|K|$ for $\alpha=-2$  (the answer)', color=C2, fontsize=10)
ax.text(0.08, 5.45, r'orange: flat at $|K|$ for $\alpha=-0.5$ (cancels the pole; $|\alpha|<1$)', color=C3, fontsize=10)
ax.set_xlabel('Ω'); ax.set_ylabel('|H|/|K|'); ax.set_xlim(0, pi)
ax.set_xticks([0, pi / 2, pi]); ax.set_xticklabels(['0', 'π/2', 'π'])
ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.17), ncol=4, frameon=False)
fig.tight_layout(); f.savefig(fig, 'd12_allpass')

# ------------------------------------------------------------------ 8. the second-order stability triangle
fig, ax = plt.subplots(figsize=(8.6, 6.4))
a1 = np.linspace(-3, 3, 400)
ax.fill([-2, 2, 0], [1, 1, -1], color=GREEN, alpha=0.18, label='stable: both roots inside |z| = 1')
ax.plot([-2, 2, 0, -2], [1, 1, -1, 1], color=GREEN, lw=2.4)
ax.plot(a1, a1 ** 2 / 4, color=C4, lw=2, label=r'$a_2=a_1^2/4$ (below it: complex roots)')
ax.plot([-5 / 6], [1 / 6], 'o', color=C1, ms=10, zorder=6)
ax.annotate('2026 Q16\n' + r'$z^2-\frac{5}{6} z+\frac{1}{6}$', xy=(-5 / 6, 1 / 6), xytext=(-2.55, -0.85), fontsize=10.5,
            arrowprops=dict(arrowstyle='->', color=C1, lw=1.5))
ax.plot([0], [0], 's', color='k', ms=7)
ax.text(0.08, -0.14, r'$z^2$: both roots at 0', fontsize=9.5)
ax.text(0.0, 0.62, 'STABLE', ha='center', fontsize=12, color=GREEN)
ax.text(0.0, 1.28, r'$a_2<1$  (product of roots < 1)', ha='center', fontsize=9.5)
ax.text(-2.95, -0.22, r'left edge: $a_1=-(1+a_2)$' + '\n(a root at $z=+1$)', fontsize=9.5, color=GREEN, rotation=0)
ax.text(1.05, -0.22, r'right edge: $a_1=1+a_2$' + '\n(a root at $z=-1$)', fontsize=9.5, color=GREEN)
ax.set_xlim(-3, 3); ax.set_ylim(-1.5, 1.7)
ax.set_xlabel(r'$a_1$'); ax.set_ylabel(r'$a_2$')
ax.set_title(r'stability of $z^2+a_1z+a_2$:  $|a_2|<1$ and $|a_1|<1+a_2$', fontsize=11.5)
ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.12), ncol=1, frameon=False)
fig.tight_layout(); f.savefig(fig, 'd12_stability_triangle')

# ------------------------------------------------------------------ 9. PYQ: 2019 Q3
fig, axs = plt.subplots(1, 2, figsize=(14, 6.2), gridspec_kw=dict(width_ratios=[1.15, 1.0]))
ax = axs[0]
a3 = (1 + 1j) / 2
zplane(ax, [], [], lim=1.9, title=r'2019 Q3:  $P(z)=H(z)H(1/z)$,  $h$ real,  zero at $\frac{1}{2}+\frac{1}{2} j$')
pts = {'given': a3, 'conjugate': np.conj(a3), '1/a*': 1 / np.conj(a3), '1/a': 1 / a3}
ax.plot([a3.real], [a3.imag], 'o', mfc=C1, mec=C1, ms=10, zorder=6)
for k, cl in [('conjugate', C0), ('1/a*', C0), ('1/a', C0)]:
    ax.plot([pts[k].real], [pts[k].imag], 'o', mfc='white', mec=cl, ms=10, mew=2.2, zorder=6)
ax.plot([0, 1.6], [0, 1.6], color='0.5', lw=1, ls=':'); ax.plot([0, 1.6], [0, -1.6], color='0.5', lw=1, ls=':')
ax.annotate('', xy=(0.5, -0.5), xytext=(0.5, 0.5), arrowprops=dict(arrowstyle='<->', color='0.3', lw=1.2))
ax.annotate('', xy=(1.0, 1.0), xytext=(0.58, 0.58), arrowprops=dict(arrowstyle='->', color='0.3', lw=1.2))
ax.text(-1.82, 1.78, 'given: ½ + ½j  (filled)', color=C1, fontsize=9.5)
ax.text(-1.82, 1.58, 'real h  ⇒  conjugate ½ − ½j', fontsize=9.5)
ax.text(-1.82, 1.38, r'$H(1/z)$  ⇒  reciprocals $1\pm j$', fontsize=9.5)
ax.text(1.02, 1.08, '1 + j', fontsize=10); ax.text(1.02, -1.2, '1 − j', fontsize=10)
ax.text(0.56, 0.3, '½ + ½j', fontsize=9.5, color=C1); ax.text(0.56, -0.38, '½ − ½j', fontsize=9.5)
ax.text(0.0, -1.7, 'answer D: zeros at ½ ± ½j and 1 ± j', ha='center', fontsize=10.5, bbox=dict(fc='white', ec='none', alpha=0.9, pad=1.5))
ax = axs[1]
h_ = np.array([1, -1, 0.5])
r_ = np.correlate(h_, h_, mode='full')
lags = np.arange(-2, 3)
stem(ax, lags, r_, col=C0, title=r'$P(z)=\sum_k r[k]z^{-k}$: the autocorrelation of $h=\{1,-1,0.5\}$', xlabel='lag k')
for lg, rv in zip(lags, r_):
    ax.text(lg, rv + (0.18 if rv > 0 else -0.32), f'{rv:g}', ha='center', fontsize=10)
ax.set_ylim(-2.8, 3.3); ax.set_xlim(-2.8, 2.8)
ax.text(0, 2.9, r'$r[k]=r[-k]$  ⇒  zeros in pairs $z,\,1/z$', ha='center', fontsize=10.5)
ax.text(0, -2.45, r'real coefficients  ⇒  zeros in pairs $z,\,z^*$', ha='center', fontsize=10.5)
fig.tight_layout(); f.savefig(fig, 'd12_pyq_2019q3')

# ------------------------------------------------------------------ 10. PYQ: 2020 Q14
fig, axs = plt.subplots(1, 2, figsize=(13.5, 5.8), gridspec_kw=dict(width_ratios=[1.0, 1.15]))
zplane(axs[0], [0, 0, 0], [1, 1j, -1j], lim=1.6, title=r'$y[n]=\sum_{k=0}^{3}(-1)^kx[n-k]$:  $H=\frac{z^3-z^2+z-1}{z^3}$')
axs[0].text(0.07, 0.12, '×3', color=C1, fontsize=12, fontweight='bold')
axs[0].text(1.04, 0.08, '1', fontsize=10); axs[0].text(0.07, 1.04, 'j', fontsize=10); axs[0].text(0.07, -1.16, '−j', fontsize=10)
axs[0].text(0.0, -1.42, 'zeros 1, ±j;  third-order pole at 0   (option A)', ha='center', fontsize=10, bbox=dict(fc='white', ec='none', alpha=0.9, pad=1))
Om = np.linspace(0, pi, 600)
axs[1].plot(Om, 4 * np.abs(np.sin(Om / 2) * np.cos(Om)), color=C0)
for w_, lab in [(0, '0'), (pi / 2, 'π/2')]:
    axs[1].plot([w_], [0], 'o', color=C1, ms=7)
axs[1].set_xlim(0, pi); axs[1].set_xticks([0, pi / 4, pi / 2, 3 * pi / 4, pi]); axs[1].set_xticklabels(['0', 'π/4', 'π/2', '3π/4', 'π'])
axs[1].set_title(r'$|H(e^{j\Omega})|=4\,|\sin(\Omega/2)\cos\Omega|$:  nulls at Ω = 0 and π/2', fontsize=10.5)
axs[1].set_xlabel('Ω'); axs[1].set_ylabel('|H|')
fig.tight_layout(); f.savefig(fig, 'd12_pyq_2020q14')

# ------------------------------------------------------------------ 11. PYQ: 2021 Q41
fig, axs = plt.subplots(1, 3, figsize=(15, 4.6))
nx = np.arange(-6, 5)
nyy = np.arange(-4, 7)
xv = np.where(nx <= 2, 2.0 ** (nx - 1.0), 0.0)
yv = np.where(nyy >= -1, 2.0 ** (-nyy + 2.0), 0.0)
stem(axs[0], nx, xv, col=C0, title=r'$x[n]=2^{n-1}u[-n+2]$  (nonzero for $n\leq2$)')
axs[0].set_xlim(-6.7, 6.7)
stem(axs[1], nyy, yv, col=C3, title=r'$y[n]=2^{-n+2}u[n+1]$  (nonzero for $n\geq-1$)')
axs[1].set_xlim(-6.7, 6.7)
nn = np.arange(-6, 7)
xp = np.where(nn <= 2, 2.0 ** (nn - 1.0), 0.0)
yp = np.where(nn >= -1, 2.0 ** (-nn + 2.0), 0.0)
stem(axs[2], nn, xp * yp, col=C2, title=r'$x[n]\,y[n]$:  four samples, each equal to 2')
axs[2].set_ylim(0, 3.2); axs[2].set_xlim(-6.7, 6.7)
axs[2].text(0.5, 2.7, r'$\frac{1}{2\pi}\int X(e^{j\omega})Y(e^{-j\omega})d\omega=\sum_n x[n]y[n]=4\times2=8$', ha='center', fontsize=10.5,
            bbox=dict(fc='white', ec='0.7', pad=2))
axs[2].axvspan(-1.4, 2.4, color=C2, alpha=0.10)
fig.tight_layout(); f.savefig(fig, 'd12_pyq_2021q41')

# ------------------------------------------------------------------ 12. PYQ: 2024 Q56
fig = plt.figure(figsize=(15, 8.6))
gs = GridSpec(4, 2, width_ratios=[0.8, 1.35], hspace=0.62, wspace=0.16)
axc = fig.add_subplot(gs[:, 0])
axc.set_aspect('equal'); axc.grid(False)
t = np.linspace(0, 2 * pi, 400)
axc.plot(np.cos(t), np.sin(t), 'k-', lw=1.3)
axc.axhline(0, color='0.6', lw=1); axc.axvline(0, color='0.6', lw=1)
optsA = [('A', 0.15, 40, C2), ('B', 0.225, 80, C1), ('C', 0.3, 20, C3), ('D', 0.45, 40, C0)]
offs = {'A': (1.12, -0.04), 'B': (1.13, 0.08), 'C': (1.02, 0.12), 'D': (0.72, 0.85)}
for lab, v, per, cl in optsA:
    axc.plot([0, np.cos(v * pi)], [0, np.sin(v * pi)], color=cl, lw=2)
    axc.plot([np.cos(v * pi)], [np.sin(v * pi)], 'o', color=cl, ms=9)
axc.text(np.cos(0.15 * pi) + 0.08, np.sin(0.15 * pi) - 0.22, 'A  0.15π', color=C2, fontsize=10.5)
axc.text(np.cos(0.225 * pi) + 0.02, np.sin(0.225 * pi) + 0.05, 'B  0.225π', color=C1, fontsize=10.5)
axc.text(np.cos(0.3 * pi) + 0.06, np.sin(0.3 * pi) + 0.1, 'C  0.3π', color=C3, fontsize=10.5)
axc.text(np.cos(0.45 * pi) - 0.5, np.sin(0.45 * pi) + 0.1, 'D  0.45π', color=C0, fontsize=10.5)
axc.set_xlim(-1.35, 1.6); axc.set_ylim(-1.6, 1.4)
axc.set_title(r'frequencies on the circle:  $\Omega/2\pi=3/40,\ 9/80,\ 3/20,\ 9/40$', fontsize=10.5)
axc.set_xticks([]); axc.set_yticks([])
axc.text(0, -1.33, 'fundamental period = denominator of Ω/2π\nin lowest terms:  A 40,  B 80,  C 20,  D 40', ha='center', va='center', fontsize=10.2)
nn = np.arange(0, 81)
for row, (lab, v, per, cl) in enumerate(optsA):
    ax = fig.add_subplot(gs[row, 1])
    y = np.cos(v * pi * nn + pi / 3)
    ax.stem(nn, y, linefmt=cl, markerfmt='o', basefmt='k-')
    ax.plot([0, 40], [y[0], y[40]], 's', color='k', ms=6, zorder=6, mfc='none', mew=1.6)
    ax.axvline(40, color='0.4', ls=':', lw=1.2)
    ok = np.isclose(y[0], y[40])
    ax.set_title(f'{lab}:  Ω = {v}π,  fundamental period {per};  x[0] = {y[0]:.2f},  x[40] = {y[40]:.2f}  →  '
                 + ('x[n+40] = x[n]  ✓' if ok else 'x[n+40] ≠ x[n]  ✗'), fontsize=10, color=(GREEN if ok else RED), loc='left')
    ax.set_ylim(-1.3, 1.3); ax.set_xlim(-1, 81)
    if row == 3:
        ax.set_xlabel('n')
fig.suptitle(r'2024 Q56:  $x[n]=A\cos(\Omega n+\pi/3)$ has "a period of 40" for A, C, D;  its FUNDAMENTAL period is 40 only for A and D', fontsize=12, y=0.995)
f.savefig(fig, 'd12_pyq_2024q56')

# ------------------------------------------------------------------ 13. PYQ: 2024 Q24 and 2026 Q16
fig, axs = plt.subplots(2, 2, figsize=(13.5, 9.6), gridspec_kw=dict(width_ratios=[1.0, 1.25], hspace=0.38, wspace=0.22))
zplane(axs[0, 0], [1 / 3, -1 / 3], [1j * np.sqrt(1.5), -1j * np.sqrt(1.5)], lim=1.8,
       title=r'2024 Q24:  $H=(2z^2+3)/((z+\frac{1}{3})(z-\frac{1}{3}))$, causal')
axs[0, 0].text(0.08, 1.30, r'zeros $\pm j1.22$: OUTSIDE', fontsize=9.5, color=C0)
axs[0, 0].text(0.0, -1.58, 'poles ±1/3 inside: stable (A)\nzeros outside: not minimum-phase (B false)', ha='center', va='center', fontsize=9.2,
               bbox=dict(fc='white', ec='none', alpha=0.9, pad=1))
h24 = signal.lfilter([2, 0, 3], [1, 0, -1 / 9], np.r_[1.0, np.zeros(19)])
stem(axs[0, 1], np.arange(20), h24, col=C0, title=r'$h[n]$:  $h[0]=2$ (C),  $h[n]\to0$ (D)')
axs[0, 1].text(1.0, 2.3, 'h[0] = 2', fontsize=10)
axs[0, 1].set_ylim(-0.3, 3.9)
zplane(axs[1, 0], [1 / 2, 1 / 3], [1 / 3], lim=1.25, title=r'2026 Q16:  $H=z^2/((z-\frac{1}{2})(z-\frac{1}{3}))$,  $X=(z-\frac{1}{3})/z$')
axs[1, 0].annotate('pole (from H) and zero (from X)\nat 1/3 cancel', xy=(1 / 3, 0.0), xytext=(-0.95, 0.55), fontsize=9.5, color=C1,
                   arrowprops=dict(arrowstyle='->', color=C1, lw=1.3))
axs[1, 0].annotate('pole at 1/2 remains', xy=(0.5, 0.0), xytext=(0.15, -0.55), fontsize=9.5, color=C1,
                   arrowprops=dict(arrowstyle='->', color=C1, lw=1.3))
axs[1, 0].text(0.0, -1.08, r'$Y=HX=z/(z-\frac{1}{2})$:  stable and causal (A)', ha='center', fontsize=9.5, bbox=dict(fc='white', ec='none', alpha=0.9, pad=1))
xin = np.zeros(20); xin[0], xin[1] = 1.0, -1 / 3
y16 = signal.lfilter([1], [1, -5 / 6, 1 / 6], xin)
stem(axs[1, 1], np.arange(20), y16, col=C2, title=r'$y[n]=(1/2)^n u[n]$:  input $\delta[n]-\frac{1}{3}\delta[n-1]$')
axs[1, 1].set_ylim(-0.1, 1.25)
fig.tight_layout(); f.savefig(fig, 'd12_pyq_2024q24_2026q16')
print('done')
