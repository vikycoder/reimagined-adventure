"""Regenerates every Day 11 figure in ../figures (prefix d11_).   Needs: matplotlib numpy scipy"""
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


def splane(ax, poles=(), zeros=(), xlim=(-4, 4), ylim=(-3, 3), title=None, roc=None, roc_color=C0):
    """s-plane: jω axis dashed, ROC shaded (roc = (lo, hi) in σ), poles as x, zeros as o."""
    ax.set_xlim(*xlim); ax.set_ylim(*ylim)
    ax.grid(False)
    if roc is not None:
        lo, hi = roc
        ax.axvspan(max(lo, xlim[0]), min(hi, xlim[1]), color=roc_color, alpha=0.18, lw=0)
    ax.axhline(0, color='0.55', lw=1)
    ax.axvline(0, color='k', lw=1.3, ls='--')
    for p in poles:
        ax.plot(np.real(p), np.imag(p), 'x', color=C1, ms=11, mew=2.6, zorder=5)
    for z in zeros:
        ax.plot(np.real(z), np.imag(z), 'o', mfc='white', mec=C0, ms=9, mew=2.2, zorder=5)
    ax.set_xlabel('σ = Re s'); ax.set_ylabel('jω')
    ax.set_aspect('equal', adjustable='box')
    if title:
        ax.set_title(title, fontsize=10.5)


# ------------------------------------------------------------------ 1. the region of convergence for four kinds of signal
fig, axs = plt.subplots(1, 4, figsize=(16, 4.3))
cases = [
    ('right-sided: $e^{-t}u(t)$\n$X = 1/(s+1)$,  Re s > −1', [-1], [], (-1, np.inf), 'jω axis inside the ROC: Fourier transform = X(jω)', GREEN),
    ('left-sided: $-e^{-t}u(-t)$\n$X = 1/(s+1)$,  Re s < −1', [-1], [], (-np.inf, -1), 'jω axis outside the ROC: no Fourier transform', RED),
    ('two-sided: $e^{-|t|}$\n$X = 2/(1-s^2)$,  −1 < Re s < 1', [-1, 1], [], (-1, 1), 'jω axis inside the ROC (a strip)', GREEN),
    ('finite duration: rectangle on [0, 1]\nno poles: ROC = whole plane', [], [], (-np.inf, np.inf), 'jω axis inside the ROC', GREEN),
]
for ax, (ttl, ps, zs, roc, note, col) in zip(axs, cases):
    splane(ax, ps, zs, xlim=(-3, 3), ylim=(-2.4, 2.4), title=ttl, roc=roc)
    ax.text(0, -2.05, note, ha='center', va='center', fontsize=9.2, color=col, bbox=dict(fc='white', ec='none', alpha=0.85, pad=1.5))
axs[0].text(1.6, 1.5, 'ROC', color=C0, fontsize=12, ha='center')
axs[1].text(-2.0, 1.5, 'ROC', color=C0, fontsize=12, ha='center')
axs[2].text(0.55, 1.5, 'ROC', color=C0, fontsize=12, ha='center')
axs[3].text(1.6, 1.5, 'ROC', color=C0, fontsize=12, ha='center')
fig.tight_layout(); f.savefig(fig, 'd11_roc')

# ------------------------------------------------------------------ 2. one H(s), three ROCs, three different systems
fig = plt.figure(figsize=(15, 6.6))
gs = GridSpec(2, 3, height_ratios=[1.0, 1.05], hspace=0.42, wspace=0.28)
H_cases = [
    ((2, np.inf), 'ROC  Re s > 2\ncausal, UNSTABLE', lambda t: (np.exp(2 * t) - np.exp(-t)) / 3 * (t >= 0), (-1.5, 2.2), (-0.6, 5), RED),
    ((-1, 2), 'ROC  −1 < Re s < 2\nnon-causal, STABLE', lambda t: -np.exp(-t) / 3 * (t >= 0) - np.exp(2 * t) / 3 * (t < 0), (-4, 4), (-0.45, 0.05), GREEN),
    ((-np.inf, -1), 'ROC  Re s < −1\nanti-causal, UNSTABLE', lambda t: (np.exp(-t) - np.exp(2 * t)) / 3 * (t < 0), (-2.2, 1.5), (-0.6, 5), RED),
]
for k, (roc, ttl, h, tl, yl, col) in enumerate(H_cases):
    ax = fig.add_subplot(gs[0, k])
    splane(ax, [-1, 2], [], xlim=(-3.5, 3.5), ylim=(-2.2, 2.2), title=f'H(s) = 1/((s+1)(s−2)),  {ttl}', roc=roc)
    ax.title.set_color(col)
    ax2 = fig.add_subplot(gs[1, k])
    t = np.linspace(tl[0], tl[1], 4001)
    ax2.plot(t, h(t), color=col)
    ax2.axhline(0, color='0.5', lw=0.8); ax2.axvline(0, color='0.5', lw=0.8)
    ax2.set_xlim(*tl); ax2.set_ylim(*yl); ax2.set_xlabel('t'); ax2.set_ylabel('h(t)')
[fig.axes[i].set_title(fig.axes[i].get_title(), fontsize=10.5, color=c) for i, c in ((0, RED), (2, GREEN), (4, RED))]
fig.axes[1].set_title(r'$h(t) = (e^{2t} - e^{-t})\,u(t)/3$', fontsize=10.5); fig.axes[3].set_title(r'$h(t) = -e^{-t}u(t)/3 - e^{2t}u(-t)/3$', fontsize=10.5); fig.axes[5].set_title(r'$h(t) = (e^{-t} - e^{2t})\,u(-t)/3$', fontsize=10.5)
f.savefig(fig, 'd11_three_rocs')

# ------------------------------------------------------------------ 3. pole locations and impulse responses
tp = lambda tmax: np.linspace(0, tmax, 4001)
cases = [
    ('1. real pole, left half-plane', [-1], lambda t: np.exp(-t), 8, (-0.1, 1.1), GREEN, 'h = $e^{-t}$: decays, stable'),
    ('2. pole at the origin', [0], lambda t: np.ones_like(t), 8, (-0.1, 1.6), ORANGE, 'constant: integrator, BIBO unstable'),
    ('3. real pole, right half-plane', [1], lambda t: np.exp(t), 4, (0, 60), RED, 'grows: unstable'),
    ('4. complex pair, left half-plane', [-0.3 + 2j, -0.3 - 2j], lambda t: np.exp(-0.3 * t) * np.sin(2 * t), 14, (-1.1, 1.1), GREEN, 'damped oscillation: stable'),
    ('5. pair on the jω axis', [2j, -2j], lambda t: np.sin(2 * t), 14, (-1.4, 1.4), ORANGE, 'sustained oscillation: BIBO unstable'),
    ('6. complex pair, right half-plane', [0.3 + 2j, 0.3 - 2j], lambda t: np.exp(0.3 * t) * np.sin(2 * t), 14, (-70, 70), RED, 'growing oscillation: unstable'),
    ('7. double pole at the origin', [0, 0], lambda t: t, 8, (0, 8.5), RED, 'ramp: unstable'),
    ('8. double pair on the jω axis', [2j, -2j, 2j, -2j], lambda t: (np.sin(2 * t) - 2 * t * np.cos(2 * t)) / 16, 24, (-3.6, 3.6), RED, 'growing oscillation: unstable'),
]
fig = plt.figure(figsize=(16, 11.2))
gs = GridSpec(4, 4, height_ratios=[1.0, 1.25, 1.0, 1.25], hspace=0.78, wspace=0.32)
for k, (ttl, poles, h, tmax, yl, col, verdict) in enumerate(cases):
    r, c = divmod(k, 4)
    ax = fig.add_subplot(gs[2 * r, c])
    splane(ax, poles, [], xlim=(-3, 3), ylim=(-3, 3), title=ttl)
    ax.title.set_color(col)
    if k in (6, 7):
        ax.text(0.5, 0.35 if k == 6 else 2.0, '×2', color=C1, fontsize=10)
    ax.set_xlabel(''); ax.set_ylabel(''); ax.set_xticks([]); ax.set_yticks([])
    ax2 = fig.add_subplot(gs[2 * r + 1, c])
    t = tp(tmax)
    ax2.plot(t, h(t), color=col)
    ax2.axhline(0, color='0.5', lw=0.8)
    ax2.set_xlim(0, tmax); ax2.set_ylim(*yl); ax2.set_xlabel('t (s)'); ax2.set_title(verdict, fontsize=10, color=col)
fig.suptitle('impulse response h(t) for each pole position (the poles are the only thing that matters for the shape)', fontsize=12, y=0.995)
f.savefig(fig, 'd11_pole_locations')

# ------------------------------------------------------------------ 4. the s-plane landscape and the frequency response
fig, axs = plt.subplots(1, 2, figsize=(14, 5.0), gridspec_kw=dict(width_ratios=[1.15, 1]))
sig_ = np.linspace(-4, 2, 601); om_ = np.linspace(-4.5, 4.5, 901)
S = sig_[None, :] + 1j * om_[:, None] + 1e-9
Hs = lambda s: (s ** 2 + 4) / (s ** 2 + 2 * s + 5)
Z = np.log10(np.abs(Hs(S)) + 1e-12)
im = axs[0].pcolormesh(sig_, om_, np.clip(Z, -2, 1.2), cmap='viridis', shading='auto')
axs[0].axvline(0, color='white', lw=2.4)
axs[0].plot([-1, -1], [2, -2], 'x', color=C1, ms=12, mew=3)
axs[0].plot([0, 0], [2, -2], 'o', mfc='none', mec='white', ms=10, mew=2.4)
axs[0].text(-1.0, 2.3, 'poles  −1 ± 2j', color='w', fontsize=10, va='bottom', ha='center')
axs[0].text(0.15, 2.3, 'zeros  ±2j', color='w', fontsize=10, va='bottom', ha='left')
axs[0].text(0.08, -3.7, 'jω axis', color='w', fontsize=10.5, rotation=90, va='bottom')
axs[0].set_xlabel('σ = Re s'); axs[0].set_ylabel('ω'); axs[0].set_title('log₁₀|H(s)| over the s-plane,   H(s) = (s² + 4)/(s² + 2s + 5)', fontsize=11)
axs[0].grid(False)
cb = fig.colorbar(im, ax=axs[0], fraction=0.046, pad=0.02); cb.set_label('log₁₀|H(s)|  (clipped)')
w = np.linspace(-4.5, 4.5, 2001)
axs[1].plot(np.abs(Hs(1j * w)), w, color=C0, lw=2.4)
axs[1].axhline(2, color='0.6', lw=0.8, ls=':'); axs[1].axhline(-2, color='0.6', lw=0.8, ls=':')
axs[1].set_xlabel('|H(jω)|'); axs[1].set_ylabel('ω'); axs[1].set_ylim(-4.5, 4.5); axs[1].set_xlim(0, 1.3)
axs[1].set_title('the same surface cut along the jω axis = frequency response', fontsize=11)
axs[1].annotate('zero on the axis:\nH(j2) = 0 (notch)', xy=(0.0, 2), xytext=(0.22, 2.9), fontsize=10, arrowprops=dict(arrowstyle='->', color='k'))
axs[1].annotate('H(0) = 4/5', xy=(0.8, 0), xytext=(0.95, 0.9), fontsize=10, arrowprops=dict(arrowstyle='->', color='k'))
axs[1].annotate('→ 1 as |ω| → ∞', xy=(0.93, 4.4), xytext=(1.0, 3.3), fontsize=10, arrowprops=dict(arrowstyle='->', color='k'))
fig.tight_layout(); f.savefig(fig, 'd11_landscape')

# ------------------------------------------------------------------ 5. |H(jω)| and ∠H(jω) from the pole-zero vectors
fig = plt.figure(figsize=(15, 5.6))
gs = GridSpec(1, 2, width_ratios=[1.25, 1], wspace=0.28)
ax = fig.add_subplot(gs[0, 0])
splane(ax, [-2, -5], [-1], xlim=(-6.6, 1.6), ylim=(-0.9, 4.7), title=r'$H(s) = 2(s+1)/((s+2)(s+5))$,  test point $s = j3$')
ax.plot(0, 3, 'o', color='k', ms=7, zorder=6); ax.text(0.15, 2.85, 'jω = j3', fontsize=10.5)
for x0, col, lab in ((-1, C0, 'zero'), (-2, C1, 'pole'), (-5, C3, 'pole')):
    ax.annotate('', xy=(0, 3), xytext=(x0, 0), arrowprops=dict(arrowstyle='-|>', color=col, lw=1.8), zorder=4)
ax.text(-1, -0.5, 'd_z', color=C0, fontsize=10.5, ha='center'); ax.text(-2, -0.5, 'd₁', color=C1, fontsize=10.5, ha='center'); ax.text(-5, -0.5, 'd₂', color=C3, fontsize=10.5, ha='center')
ax.text(-6.5, 4.6, 'd_z = |j3 + 1| = √10 = 3.16     θ_z = 71.6°\n'
                   'd₁ = |j3 + 2| = √13 = 3.61     θ₁ = 56.3°\n'
                   'd₂ = |j3 + 5| = √34 = 5.83     θ₂ = 31.0°\n'
                   '|H| = 2 d_z/(d₁ d₂) = 0.301\n'
                   '∠H = θ_z − θ₁ − θ₂ = −15.7° = −0.274 rad', fontsize=9.6, va='top', ha='left',
        bbox=dict(fc='white', ec='0.6', boxstyle='round,pad=0.4'), zorder=7)
ax = fig.add_subplot(gs[0, 1])
wv = np.linspace(0, 20, 2001)
Hgeo = lambda s: 2 * (s + 1) / ((s + 2) * (s + 5))
ax.plot(wv, np.abs(Hgeo(1j * wv)), color=C0)
ax.set_xlabel('ω (rad/s)'); ax.set_ylabel('|H(jω)|', color=C0); ax.set_xlim(0, 20); ax.set_ylim(0, 0.4)
ax.plot(3, abs(Hgeo(3j)), 'o', color='k', zorder=6)
ax3 = ax.twinx(); ax3.grid(False)
ax3.plot(wv, np.degrees(np.unwrap(np.angle(Hgeo(1j * wv)))), color=C1)
ax3.plot(3, np.degrees(np.angle(Hgeo(3j))), 'o', color='k', zorder=6)
ax3.set_ylabel('phase (degrees)', color=C1); ax3.set_ylim(-100, 25)
ax.set_title('the same H(jω): the point ω = 3 is marked', fontsize=11)
ax.annotate('|H| = 0.301', xy=(3, abs(Hgeo(3j))), xytext=(6.0, 0.36), fontsize=10, arrowprops=dict(arrowstyle='->'))
ax3.annotate('∠H = −15.7°', xy=(3, np.degrees(np.angle(Hgeo(3j)))), xytext=(8.0, -15), fontsize=10, arrowprops=dict(arrowstyle='->'))
fig.subplots_adjust(left=0.05, right=0.93, bottom=0.12, top=0.9)
f.savefig(fig, 'd11_polezero_geometry')

# ------------------------------------------------------------------ 6. group delay and phase delay of the all-pass (2 − s)/(2 + s)
a = 2.0
Hap = lambda w: (a - 1j * w) / (a + 1j * w)
fig = plt.figure(figsize=(15, 8.2))
gs = GridSpec(2, 2, height_ratios=[1, 1.1], hspace=0.5, wspace=0.36)
w = np.linspace(0.01, 12, 3000)
ax = fig.add_subplot(gs[0, 0])
ax.plot(w, np.abs(Hap(w)), color=C0, label='|H(jω)| = 1 (all-pass)')
ax.set_ylim(0, 1.3); ax.set_xlabel('ω (rad/s)'); ax.set_ylabel('magnitude', color=C0)
ax2 = ax.twinx(); ax2.grid(False)
ax2.plot(w, np.degrees(np.angle(Hap(w))), color=C1, label='phase')
ax2.set_ylabel('phase (degrees)', color=C1); ax2.set_ylim(-190, 10)
ax.set_title('H(s) = (2 − s)/(2 + s):  flat magnitude, phase −2 arctan(ω/2)', fontsize=11)
ax2.plot(2, -90, 'o', color='k'); ax2.annotate('−90° at ω = 2', xy=(2, -90), xytext=(3.2, -60), fontsize=10, arrowprops=dict(arrowstyle='->'))
ax = fig.add_subplot(gs[0, 1])
tau_g = 2 * a / (a ** 2 + w ** 2)
tau_p = 2 * np.arctan(w / a) / w
ax.plot(w, tau_g, color=C2, label='group delay  −dφ/dω = 4/(4 + ω²)')
ax.plot(w, tau_p, color=C3, label='phase delay  −φ/ω = 2 arctan(ω/2)/ω')
ax.plot(2, 0.5, 'o', color=C2); ax.plot(2, pi / 4, 'o', color=C3)
ax.annotate('0.500 s', xy=(2, 0.5), xytext=(3.4, 0.38), fontsize=10, color=C2, arrowprops=dict(arrowstyle='->', color=C2))
ax.annotate('0.785 s', xy=(2, pi / 4), xytext=(3.4, 0.95), fontsize=10, color=C3, arrowprops=dict(arrowstyle='->', color=C3))
ax.set_xlabel('ω (rad/s)'); ax.set_ylabel('delay (s)'); ax.set_ylim(0, 1.15); ax.legend(loc='upper right', fontsize=9.5)
ax.set_title('two different delays (equal only for a pure delay)', fontsize=11)
# time-domain experiment
Nf, dt = 2 ** 15, 0.05
tg = (np.arange(Nf) - Nf // 2) * dt
sig = 6.0
om = 2 * pi * np.fft.fftfreq(Nf, dt)
xin = np.exp(-tg ** 2 / (2 * sig ** 2)) * np.cos(2.0 * tg)
yout = np.fft.ifft(np.fft.fft(xin) * Hap(om)).real
env = lambda z: np.abs(signal.hilbert(z))
cen = lambda z: np.sum(tg * env(z) ** 2) / np.sum(env(z) ** 2)
d_env = cen(yout) - cen(xin)
ax = fig.add_subplot(gs[1, 0])
m = np.abs(tg) <= 14
ax.plot(tg[m], xin[m], color=C0, lw=1.1, label=r'input  $x(t) = e^{-t^2/72}\cos 2t$')
ax.plot(tg[m], yout[m], color=C1, lw=1.1, label='output y(t)')
ax.plot(tg[m], env(xin)[m], color=C0, ls='--', lw=1.4); ax.plot(tg[m], env(yout)[m], color=C1, ls='--', lw=1.4)
ax.axvline(0, color=C0, lw=0.8, ls=':'); ax.axvline(d_env, color=C1, lw=0.8, ls=':')
ax.set_xlabel('t (s)'); ax.set_xlim(-14, 14); ax.set_ylim(-1.15, 1.15); ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.2), ncol=2, fontsize=9.5)
ax.set_title(f'narrow-band pulse through the all-pass: the ENVELOPE (dashed) is late by {d_env:.2f} s', fontsize=11)
ax = fig.add_subplot(gs[1, 1])
m = np.abs(tg) <= 3.2
ax.plot(tg[m], xin[m], color=C0, lw=2.0, label='input')
ax.plot(tg[m], yout[m], color=C1, lw=2.0, label='output')
ax.plot(tg[m], np.exp(-(tg[m] - d_env) ** 2 / (2 * sig ** 2)) * np.cos(2.0 * (tg[m] - pi / 4)), color='0.5', lw=1.0, ls=':', label='ideal: carrier delayed 0.785 s')
ax.axhline(0, color='0.5', lw=0.8)
ax.set_xlabel('t (s)'); ax.set_xlim(-3.2, 3.2); ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.2), ncol=3, fontsize=9.5)
ax.set_title('zoom: the CARRIER is delayed by the phase delay 0.785 s (phase −π/2)', fontsize=11)
f.savefig(fig, 'd11_group_delay')

# ------------------------------------------------------------------ 7. 2019 Q5: the wrong-way start of a non-minimum-phase step response
fig, axs = plt.subplots(1, 2, figsize=(14, 4.9), gridspec_kw=dict(width_ratios=[0.8, 1.35]))
splane(axs[0], [-1, -3], [3], xlim=(-4.5, 4.5), ylim=(-3, 3), title=r'$G(s) = (3 - s)/((s+1)(s+3))$:  zero at +3', roc=(-1, np.inf))
axs[0].text(1.3, 1.9, 'ROC (causal)', color=C0, fontsize=10)
t = np.linspace(0, 6, 2001)
y = 1 - 2 * np.exp(-t) + np.exp(-3 * t)
ax = axs[1]
ax.plot(t, y, color=C0, lw=2.8, label=r'step response  $y = 1 - 2e^{-t} + e^{-3t}$   (option A)')
ax.axhline(1, color=C2, ls='--', lw=1.6, label=r'steady-state part  $G(0)u(t) = u(t)$   (option D)')
ax.plot(t, -2 * np.exp(-t), color=C3, lw=1.1, label=r'$-2e^{-t}$')
ax.plot(t, np.exp(-3 * t), color=C4, lw=1.1, label=r'$e^{-3t}$')
ax.plot(t, 1 - np.exp(-t), color='0.55', lw=1.4, ls='-.', label=r'minimum-phase partner $1/(s+1)$: $1 - e^{-t}$')
tm = np.log(1.5) / 2
ax.plot(tm, 1 - 2 * np.exp(-tm) + np.exp(-3 * tm), 'o', color=C1, ms=8, zorder=6)
ax.annotate('undershoot: min = −0.0887\nat t = ln(1.5)/2 = 0.203 s', xy=(tm, -0.0887), xytext=(1.0, -0.62), fontsize=10, arrowprops=dict(arrowstyle='->'))
ax.set_ylim(-2.2, 1.35); ax.set_xlim(0, 6); ax.set_xlabel('t (s)')
ax.legend(loc='lower right', fontsize=9, framealpha=0.95)
ax.set_title('2019 Q5: the right-half-plane zero makes the response start the wrong way', fontsize=11)
fig.tight_layout(); f.savefig(fig, 'd11_pyq_2019q5')

# ------------------------------------------------------------------ 8. 2020 Q49: steady-state output of 1/((s + 1)(s + a)) for input 5 cos 3t
fig = plt.figure(figsize=(14, 6.4))
gs = GridSpec(2, 2, width_ratios=[1, 1.15], hspace=0.5, wspace=0.27)
G4 = lambda s: 1 / ((s + 1) * (s + 4))
w = np.logspace(-1, 1.5, 800)
ax = fig.add_subplot(gs[0, 0])
ax.loglog(w, np.abs(G4(1j * w)), color=C0)
ax.plot(3, abs(G4(3j)), 'o', color='k', zorder=6)
ax.annotate('|G(j3)| = 1/(5√10) = 0.0632', xy=(3, abs(G4(3j))), xytext=(0.13, 0.015), fontsize=10, arrowprops=dict(arrowstyle='->'))
ax.set_xlabel('ω (rad/s)'); ax.set_ylabel('|G(jω)|'); ax.set_title(r'$G(s) = 1/((s+1)(s+4))$   (a = 4)', fontsize=11)
ax = fig.add_subplot(gs[1, 0])
ax.semilogx(w, np.degrees(np.unwrap(np.angle(G4(1j * w)))), color=C1)
ax.plot(3, np.degrees(np.angle(G4(3j))), 'o', color='k', zorder=6)
ax.annotate('−arctan 3 − arctan(3/4) = −108.4°\n= −1.8925 rad', xy=(3, np.degrees(np.angle(G4(3j)))), xytext=(0.13, -55), fontsize=10, arrowprops=dict(arrowstyle='->'))
ax.set_xlabel('ω (rad/s)'); ax.set_ylabel('phase (degrees)'); ax.set_ylim(-185, 5)
ax = fig.add_subplot(gs[:, 1])
tt = np.linspace(0, 16, 8001)
_, ysim, _ = signal.lsim(([1], np.polymul([1, 1], [1, 4])), 5 * np.cos(3 * tt), tt)
ax.plot(tt, 5 * np.cos(3 * tt) * 0.1, color=C0, lw=1.0, alpha=0.75, label='input 5 cos 3t  (drawn ÷ 10)')
ax.plot(tt, ysim, color=C1, lw=2.0, label='output: ODE simulation (starts from rest)')
ax.plot(tt, np.cos(3 * tt - 1.8925) / np.sqrt(10), color='k', lw=1.2, ls='--', label=r'steady state  $(1/\sqrt{10})\cos(3t - 1.892)$')
ax.axhline(0, color='0.5', lw=0.8)
ax.set_xlabel('t (s)'); ax.set_ylim(-0.75, 0.75); ax.set_xlim(0, 16); ax.legend(loc='upper right', fontsize=9.5)
ax.set_title(r'the transient ($e^{-t}$, $e^{-4t}$) dies out; only the steady state is left', fontsize=11)
f.savefig(fig, 'd11_pyq_2020q49')

# ------------------------------------------------------------------ 9. zero-input plus zero-state; natural plus forced
fig, axs = plt.subplots(1, 2, figsize=(14, 5.2), sharey=True)
t = np.linspace(0, 7, 1401)
zi = 2 * np.exp(-t) - np.exp(-2 * t)
zs = 0.5 - np.exp(-t) + 0.5 * np.exp(-2 * t)
nat = np.exp(-t) - 0.5 * np.exp(-2 * t)
tot = 0.5 + np.exp(-t) - 0.5 * np.exp(-2 * t)
ax = axs[0]
ax.plot(t, zi, color=C3, label=r'zero-input   $2e^{-t} - e^{-2t}$   (from $y(0^-) = 1$, $y^{\prime}(0^-) = 0$)')
ax.plot(t, zs, color=C2, label=r'zero-state   $1/2 - e^{-t} + e^{-2t}/2$   (from the input)')
ax.plot(t, tot, color=C0, lw=3, label=r'total  $y(t)$')
ax.set_title(r"$y'' + 3y' + 2y = u(t)$:  zero-input + zero-state", fontsize=11); ax.set_xlabel('t (s)'); ax.set_ylim(-0.1, 1.15)
ax.legend(fontsize=9.5, loc='upper center', bbox_to_anchor=(0.5, -0.16), ncol=1)
ax = axs[1]
ax.plot(t, nat, color=C4, label=r'natural  $e^{-t} - e^{-2t}/2$   (poles of the system)')
ax.plot(t, 0.5 * np.ones_like(t), color=C1, ls='--', label=r'forced  $1/2$   (pole of the input)')
ax.plot(t, tot, color=C0, lw=3, label=r'total  $y(t)$')
ax.set_title('the same total: natural + forced', fontsize=11); ax.set_xlabel('t (s)')
ax.legend(fontsize=9.5, loc='upper center', bbox_to_anchor=(0.5, -0.16), ncol=1)
fig.tight_layout(); f.savefig(fig, 'd11_zi_zs')
print('figures written to', f.out)
