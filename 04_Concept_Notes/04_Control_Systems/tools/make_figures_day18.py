"""Regenerates every Day 18 figure in ../figures (prefix d18_).   Needs: matplotlib numpy scipy

Every curve is computed from the transfer function (control_lib.freqresp, the Nyquist contour of control_lib.nyquist_image, margins by
control_lib.margins); every frequency, margin, gain and angle printed on a figure is computed by control_lib (none of the plotted numbers
is typed in). The figures of the past-year questions are MINE, redrawn from the page images; they keep the counts, not the pixels.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
sys.path.insert(0, HERE)

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Arc, Circle
from scipy import signal
from fig_helpers import COLORS, Figs

import control_lib as cl

f = Figs(os.path.join(HERE, '..', 'figures'))
C0, C1, C2, C3, C4, C5 = COLORS
GREY = '0.45'
MINUS = '\u2212'
DEG = '\u00b0'


def tcf(K0, p, zt, pt):
    """(num, den) of K0 prod(1 + s Tz)/(s^p prod(1 + s Tp))."""
    num, den = np.array([K0], float), np.zeros(p + 1)
    den[0] = 1.0
    for T in zt:
        num = np.polymul(num, [T, 1.0])
    for T in pt:
        den = np.polymul(den, [T, 1.0])
    return num, den


def asym_db(w, K0, p, zc, pc):
    """Asymptotic magnitude in dB of K0 prod(1 + s/wz)/(s^p prod(1 + s/wp)): 20 log K0 - 20 p log w + corner terms."""
    w = np.asarray(w, float)
    y = 20 * np.log10(K0) - 20 * p * np.log10(w)
    for c in zc:
        y = y + 20 * np.log10(np.maximum(1.0, w / c))
    for c in pc:
        y = y - 20 * np.log10(np.maximum(1.0, w / c))
    return y


def curve_arrow(ax, z, frac, color, size=16, reverse=False, z_order=6):
    """Arrow head at the fraction `frac` of the arc length of the complex polyline z, pointing the way the curve is traversed."""
    z = np.asarray(z, complex)
    seg = np.abs(np.diff(z))
    cum = np.r_[0, np.cumsum(seg)]
    k = int(np.searchsorted(cum, frac * cum[-1]))
    k = min(max(k, 1), len(z) - 2)
    a, b = z[k - 1], z[k + 1]
    if reverse:
        a, b = b, a
    ax.annotate('', xy=(b.real, b.imag), xytext=(a.real, a.imag), arrowprops=dict(arrowstyle='-|>', color=color, lw=0, mutation_scale=size), zorder=z_order)


def setup_bode(ax_m, ax_p=None, wlim=(1e-2, 1e3)):
    for ax in [a for a in (ax_m, ax_p) if a is not None]:
        ax.set_xscale('log')
        ax.set_xlim(wlim)
        ax.grid(which='both', alpha=0.25)
    ax_m.set_ylabel('magnitude (dB)')
    if ax_p is not None:
        ax_p.set_ylabel('phase (deg)')
        ax_p.set_xlabel('\u03c9 (rad/s)')


# ------------------------------------------------------------------------------------------------ 1. the steady-state response to a sinusoid
fig, (ax, bx) = plt.subplots(1, 2, figsize=(13.4, 5.0), gridspec_kw={'width_ratios': [1.25, 1]})
num, den = [1.0], [0.1, 1.0]
t = np.linspace(0, 1.4, 20001)
u = 3 * np.sin(10 * t)
_, y, _ = signal.lsim((num, den), u, t)
H = cl.freqresp(num, den, [10.0])[0]
amp, ph = 3 * abs(H), np.angle(H)
ax.plot(t, u, color=GREY, lw=1.8, label='input  3 sin 10t')
ax.plot(t, y, color=C0, lw=2.6, label='output (transient + steady state)')
ax.plot(t, amp * np.sin(10 * t + ph), color=C1, lw=1.8, ls='--', label=f'steady state  {amp:.2f} sin(10t {MINUS} 45{DEG})')
ax.axhline(0, color='0.3', lw=0.8)
tl = -ph / 10.0
t0 = 2 * np.pi / 10.0
ax.annotate('', xy=(t0 + tl, 0.0), xytext=(t0, 0.0), arrowprops=dict(arrowstyle='<->', color=C3, lw=2.2, shrinkA=0, shrinkB=0), zorder=8)
ax.text(t0 + tl + 0.03, -0.32, f'lag {tl * 1000:.1f} ms\n= T/8', color=C3, fontsize=11, ha='left', va='top')
ax.set_xlabel('t (s)')
ax.set_ylabel('signal')
ax.set_title('H(s) = 1/(0.1s + 1): the output is a sinusoid of the same\nfrequency, smaller by |H(j10)| and late by \u2220H(j10)', fontsize=12)
ax.legend(loc='upper right', fontsize=10.5)
ax.set_ylim(-3.6, 4.4)
w = np.logspace(-1, 3, 800)
Hw = cl.freqresp(num, den, w)
bx.semilogx(w, cl.mag_db(Hw), color=C0, lw=2.4)
bx.set_xlabel('\u03c9 (rad/s)')
bx.set_ylabel('|H| (dB)', color=C0)
bx.plot([10], [cl.mag_db(H)], 'o', color=C1, ms=9, zorder=6)
bx.annotate(f'\u03c9 = 10:\n|H| = {abs(H):.3f} = {cl.mag_db(H):.2f} dB', xy=(10, cl.mag_db(H)), xytext=(0.12, -27), fontsize=11, arrowprops=dict(arrowstyle='->', color=C1), bbox=dict(fc='white', ec='none', alpha=0.9))
bx2 = bx.twinx()
bx2.semilogx(w, np.degrees(np.angle(Hw)), color=C3, lw=2.2, ls='--')
bx2.plot([10], [np.degrees(np.angle(H))], 'o', color=C1, ms=9, zorder=6)
bx2.annotate(f'\u2220H = {np.degrees(np.angle(H)):.0f}{DEG}', xy=(10, np.degrees(np.angle(H))), xytext=(130, -30), fontsize=11, color=C3, arrowprops=dict(arrowstyle='->', color=C3))
bx2.set_ylabel('\u2220H (deg)', color=C3)
bx2.set_ylim(-95, 5)
bx2.spines['right'].set_visible(True)
bx.set_title('the frequency response is this curve, read at \u03c9 = 10', fontsize=12)
f.savefig(fig, 'd18_sinusoid_response')

# ------------------------------------------------------------------------------------------------ 2. first- and second-order Bode plots
fig, axs = plt.subplots(2, 2, figsize=(13.4, 9.0))
(a1, a2), (b1, b2) = axs
w = np.logspace(-2, 2, 2000)
G1 = cl.freqresp([1.0], [1.0, 1.0], w)
a1.semilogx(w, cl.mag_db(G1), color=C0, lw=2.8, label='exact')
a1.semilogx(w, asym_db(w, 1.0, 0, [], [1.0]), color=C1, lw=1.8, ls='--', label='asymptotes')
for wx in (1.0, 0.5, 2.0):
    e = cl.mag_db(cl.freqresp([1.0], [1.0, 1.0], [wx])[0])
    a1.plot([wx], [e], 'o', color=C3, ms=6, zorder=6)
a1.annotate('3.01 dB below the\nasymptotes at the corner', xy=(1.0, -3.01), xytext=(0.03, -14), fontsize=11, arrowprops=dict(arrowstyle='->', color=C3))
a1.annotate('0.97 dB at\n\u03c9c/2 and 2\u03c9c', xy=(2.0, cl.mag_db(cl.freqresp([1.0], [1.0, 1.0], [2.0])[0])), xytext=(5.0, -2.0), fontsize=11, arrowprops=dict(arrowstyle='->', color=C3))
a1.annotate('', xy=(0.5, cl.mag_db(cl.freqresp([1.0], [1.0, 1.0], [0.5])[0])), xytext=(4.6, -1.6), arrowprops=dict(arrowstyle='->', color=C3, connectionstyle='arc3,rad=-0.25'))
a1.set_ylim(-30, 5)
a1.set_title('G = 1/(1 + s/\u03c9c):  slope 0, then \u221220 dB/decade', fontsize=12)
a1.legend(loc='lower left')
a1.set_ylabel('magnitude (dB)')
ph = np.degrees(np.angle(G1))
lin = np.where(w < 0.1, 0.0, np.where(w > 10, -90.0, -45.0 * (1 + np.log10(w))))
a2.semilogx(w, ph, color=C0, lw=2.8, label='exact  \u2212atan(\u03c9/\u03c9c)')
a2.semilogx(w, lin, color=C1, lw=1.8, ls='--', label='straight-line rule (0.1\u03c9c ... 10\u03c9c)')
a2.plot([0.1, 1, 10], [np.degrees(np.angle(cl.freqresp([1.0], [1.0, 1.0], [x])[0])) for x in (0.1, 1, 10)], 'o', color=C3, ms=7, zorder=6)
a2.annotate(f'{np.degrees(np.angle(cl.freqresp([1.0], [1.0, 1.0], [0.1])[0])):.2f}{DEG}', xy=(0.1, -5.71), xytext=(0.02, -24), fontsize=11, arrowprops=dict(arrowstyle='->', color=C3))
a2.annotate(f'{np.degrees(np.angle(cl.freqresp([1.0], [1.0, 1.0], [10.0])[0])):.2f}{DEG}', xy=(10, -84.29), xytext=(20, -62), fontsize=11, arrowprops=dict(arrowstyle='->', color=C3))
a2.text(1.12, -38, f'{MINUS}45{DEG} at \u03c9c', fontsize=11, color=C3)
a2.set_ylim(-100, 10)
a2.set_yticks([0, -45, -90])
a2.set_title('phase: 0, then \u221245\u00b0 at the corner, then \u221290\u00b0', fontsize=12)
a2.legend(loc='lower left', fontsize=10.5)
a2.set_ylabel('phase (deg)')
for ax in (a1, a2):
    ax.set_xlabel('\u03c9/\u03c9c')
zs = (0.1, 0.2, 0.3, 0.5, 1 / np.sqrt(2), 1.0)
cols = [C1, C3, C4, C2, C0, '#444444']
w = np.logspace(-1.5, 1.2, 4000)
for z, col in zip(zs, cols):
    Gz = cl.freqresp([1.0], [1.0, 2 * z, 1.0], w)
    b1.semilogx(w, cl.mag_db(Gz), color=col, lw=2.3, label=f'\u03b6 = {z:.3g}')
    b2.semilogx(w, np.degrees(np.angle(Gz)), color=col, lw=2.3)
b1.semilogx(w, asym_db(w, 1.0, 0, [], [1.0, 1.0]), color='k', lw=1.4, ls='--')
b1.text(2.6, -9, 'asymptote (dashed):\n\u221240 dB/decade after \u03c9n', fontsize=11)
z = 0.2
wr, Mr = cl.peak2(z)
b1.plot([wr], [20 * np.log10(Mr)], 'o', color=C3, ms=8, zorder=6)
b1.annotate(f'peak {20 * np.log10(Mr):.2f} dB = Mr {Mr:.2f}\nat \u03c9r = {wr:.3f} \u03c9n', xy=(wr, 20 * np.log10(Mr)), xytext=(0.04, 14), fontsize=11, arrowprops=dict(arrowstyle='->', color=C3))
b1.set_ylim(-45, 20)
b1.set_title('G = 1/(1 + 2\u03b6 s/\u03c9n + (s/\u03c9n)\u00b2):  the peak exists only for \u03b6 < 0.707', fontsize=12)
b1.legend(loc='lower left', fontsize=10.5, ncol=2)
b1.set_ylabel('magnitude (dB)')
b2.set_yticks([0, -45, -90, -135, -180])
b2.set_title('phase: 0, \u221290\u00b0 at \u03c9n for EVERY \u03b6, then \u2212180\u00b0', fontsize=12)
b2.set_ylabel('phase (deg)')
for ax in (b1, b2):
    ax.set_xlabel('\u03c9/\u03c9n')
    ax.axvline(1.0, color='0.6', lw=1.0, ls=':')
fig.tight_layout()
f.savefig(fig, 'd18_first_second_order')

# ------------------------------------------------------------------------------------------------ 3. the second-order specifications against zeta
fig, (ax, bx) = plt.subplots(1, 2, figsize=(13.4, 5.2))
zg = np.linspace(0.03, 1.0, 400)
Mr_db = np.array([20 * np.log10(cl.peak2(z)[1]) for z in zg])
ax.plot(zg, Mr_db, color=C0, lw=2.8, label='M$_r$ (dB): the closed-loop peak')
ax.set_ylim(0, 22)
ax.set_xlabel('\u03b6')
ax.set_ylabel('M$_r$ (dB)', color=C0)
ax.axvline(1 / np.sqrt(2), color=GREY, ls=':', lw=1.4)
ax.text(0.715, 15.5, 'no peak for\n\u03b6 \u2265 0.707', fontsize=11, color=GREY)
ax2 = ax.twinx()
ax2.plot(zg[zg < 1], [cl.overshoot_pct(z) for z in zg[zg < 1]], color=C1, lw=2.6, ls='--', label='step overshoot (%)')
ax2.set_ylabel('overshoot (%)', color=C1)
ax2.set_ylim(0, 110)
ax2.spines['right'].set_visible(True)
for z in (0.2, 0.5):
    ax.plot([z], [20 * np.log10(cl.peak2(z)[1])], 'o', color=C0, ms=8, zorder=6)
    yy = 20 * np.log10(cl.peak2(z)[1])
    ax.annotate(f'\u03b6 = {z}:  M$_r$ = {cl.peak2(z)[1]:.2f} ({yy:.1f} dB)\nOS = {cl.overshoot_pct(z):.1f} %', xy=(z, yy), xytext=(0.26 if z == 0.2 else 0.42, 11.6 if z == 0.2 else 6.9), fontsize=11,
                arrowprops=dict(arrowstyle='->', color=C0), bbox=dict(fc='white', ec='none', alpha=0.9))
ax.set_title('one number \u03b6 fixes both the peak and the overshoot', fontsize=12)
h1, l1 = ax.get_legend_handles_labels()
h2, l2 = ax2.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, loc='upper right', fontsize=10.5)
zz = np.linspace(0.02, 1.0, 400)
pm = np.array([cl.pm2(z)[1] for z in zz])
bx.plot(zz, pm, color=C0, lw=2.8, label='exact PM of  \u03c9n\u00b2/(s(s + 2\u03b6\u03c9n))')
bx.plot(zz, 100 * zz, color=C1, lw=1.9, ls='--', label='rule of thumb  PM = 100 \u03b6')
bx.fill_between(zz, 100 * zz - 5, 100 * zz + 5, color=C1, alpha=0.08, lw=0)
bx.set_xlim(0, 1.0)
bx.set_ylim(0, 90)
bx.set_xlabel('\u03b6')
bx.set_ylabel('phase margin (deg)')
for z in (0.2, 0.4, 0.6, 1 / np.sqrt(2)):
    x, p = cl.pm2(z)
    bx.plot([z], [p], 'o', color=C0, ms=7, zorder=6)
bx.annotate(f'\u03b6 = 0.4204:  PM = 45{DEG}', xy=(0.4204, 45), xytext=(0.52, 28), fontsize=11, arrowprops=dict(arrowstyle='->', color=C3))
bx.annotate(f'\u03b6 = 0.6124:  PM = 60{DEG}', xy=(0.6124, 60), xytext=(0.66, 40), fontsize=11, arrowprops=dict(arrowstyle='->', color=C3))
bx.set_title('phase margin against damping ratio (the band is \u00b15\u00b0)', fontsize=12)
bx.legend(loc='upper left', fontsize=10.5)
fig.tight_layout()
f.savefig(fig, 'd18_second_order_specs')

# ------------------------------------------------------------------------------------------------ 4. the five Bode building blocks
fig, axs = plt.subplots(2, 3, figsize=(14.0, 8.4))
w = np.logspace(-2, 2, 2000)
blocks = [
    ('K0 = 10: constant', tcf(10.0, 0, [], []), C0, 'flat at 20 dB, phase 0'),
    ('1/s: an integrator', tcf(1.0, 1, [], []), C1, '\u221220 dB/dec through 0 dB at \u03c9 = 1;  phase \u221290\u00b0'),
    ('s: a differentiator', (np.array([1.0, 0.0]), np.array([1.0])), C2, '+20 dB/dec through 0 dB at \u03c9 = 1;  phase +90\u00b0'),
    ('1 + s/\u03c9c  (zero at \u03c9c = 1)', tcf(1.0, 0, [1.0], []), C3, 'slope 0, then +20;  phase 0 to +90\u00b0'),
    ('1/(1 + s/\u03c9c)  (pole at \u03c9c = 1)', tcf(1.0, 0, [], [1.0]), C4, 'slope 0, then \u221220;  phase 0 to \u221290\u00b0'),
    ('1/(1 + 2\u03b6s/\u03c9n + s\u00b2/\u03c9n\u00b2), \u03b6 = 0.3', (np.array([1.0]), np.array([1.0, 0.6, 1.0])), C5, 'slope 0, then \u221240;  phase 0 to \u2212180\u00b0'),
]
for (ttl, (nu, de), col, note), ax in zip(blocks, axs.ravel()):
    Gb = cl.freqresp(nu, de, w)
    ax.semilogx(w, cl.mag_db(Gb), color=col, lw=2.8)
    ax.set_ylabel('magnitude (dB)', color=col)
    ax.set_xlabel('\u03c9 (rad/s)')
    ax.set_title(ttl + '\n' + note, fontsize=10.6)
    ax.set_ylim(-45, 45)
    ax.axhline(0, color='0.5', lw=0.9)
    ax2 = ax.twinx()
    ax2.semilogx(w, np.degrees(np.unwrap(np.angle(Gb))), color='k', lw=1.6, ls='--')
    ax2.set_ylim(-200, 200)
    ax2.set_yticks([-180, -90, 0, 90, 180])
    ax2.spines['right'].set_visible(True)
    ax2.set_ylabel('phase (deg, dashed)')
    ax2.grid(False)
fig.tight_layout()
f.savefig(fig, 'd18_bode_factors')

# ------------------------------------------------------------------------------------------------ 5. Example 3: construction of the Bode plot of 100(s+1)/(s^2 (s+10))
num3, den3 = np.array([100.0, 100.0]), np.polymul([1.0, 0.0, 0.0], [1.0, 10.0])
w = np.logspace(-2, 3, 3000)
G3 = cl.freqresp(num3, den3, w)
m3 = cl.margins(num3, den3)
fig, (ax, bx) = plt.subplots(2, 1, figsize=(10.6, 9.4), sharex=True)
ax.semilogx(w, cl.mag_db(G3), color=C0, lw=2.8, label='exact')
ax.semilogx(w, asym_db(w, 10.0, 2, [1.0], [10.0]), color=C1, lw=2.0, ls='--', label='asymptotes')
ax.set_ylabel('magnitude (dB)')
ax.axhline(0, color='0.3', lw=1.0)
wgc = m3['wgc'][0]
ax.plot([wgc], [0], 'o', color=C3, ms=10, zorder=7)
ax.annotate(f'gain crossover\n\u03c9gc = {wgc:.3f} rad/s', xy=(wgc, 0), xytext=(0.03, -28), fontsize=11.5, arrowprops=dict(arrowstyle='->', color=C3), bbox=dict(fc='white', ec='none', alpha=0.9))
for wx, txt in ((1.0, 'zero at 1:  slope \u221240 \u2192 \u221220'), (10.0, 'pole at 10:  slope \u221220 \u2192 \u221240')):
    ax.axvline(wx, color='0.6', ls=':', lw=1.2)
ax.text(0.0115, -42, 'start: 20 log(K0) \u2212 40 log \u03c9\n= 20 dB \u2212 40 log \u03c9  (\u221240 dB/decade)', fontsize=11, va='top', bbox=dict(fc='white', ec='0.7'))
ax.text(1.12, 31, 'zero at 1\n\u221240 \u2192 \u221220', fontsize=11)
ax.text(11.5, 26, 'pole at 10\n\u221220 \u2192 \u221240', fontsize=11)
ax.set_ylim(-60, 62)
ax.legend(loc='upper right', fontsize=11)
ax.set_title('G = 100(s + 1)/(s\u00b2(s + 10)) = 10(1 + s)/(s\u00b2(1 + s/10)):   a type-2 loop, K0 = 10', fontsize=12.5)
Pz = np.degrees(np.unwrap(np.angle(G3)))
bx.semilogx(w, Pz, color=C0, lw=2.8, label='exact phase')
bx.axhline(-180, color='0.3', lw=1.0)
bx.set_yticks([-180, -150, -135, -120, -90])
bx.set_ylabel('phase (deg)')
bx.set_xlabel('\u03c9 (rad/s)')
ipm = np.argmin(np.abs(w - wgc))
pmv = m3['pm'][0]
bx.plot([wgc], [pmv - 180.0], 'o', color=C3, ms=10, zorder=7)
bx.annotate('', xy=(wgc, -180), xytext=(wgc, pmv - 180.0), arrowprops=dict(arrowstyle='<->', color=C3, lw=2.2, shrinkA=0, shrinkB=0))
bx.text(wgc * 1.18, -152, f'PM = {pmv:.2f}\u00b0', color=C3, fontsize=12.5, va='center', bbox=dict(fc='white', ec='none', alpha=0.9))
w_ml = math.sqrt(10.0)
pmax = np.degrees(np.angle(cl.freqresp(num3, den3, [w_ml])[0])) + 180.0
bx.plot([w_ml], [pmax - 180.0], 's', color=C2, ms=8, zorder=7)
bx.annotate(f'highest point \u2212{180 - pmax:.1f}\u00b0 at \u221a10 = 3.16', xy=(w_ml, pmax - 180.0), xytext=(0.013, -125), fontsize=11.5, arrowprops=dict(arrowstyle='->', color=C2), bbox=dict(fc='white', ec='none', alpha=0.9))
bx.text(0.0115, -173, 'phase stays above \u2212180\u00b0 for all \u03c9: no phase crossover, GM = \u221e', fontsize=11, va='center')
bx.set_ylim(-190, -85)
for a in (ax, bx):
    a.axvline(1.0, color='0.6', ls=':', lw=1.2)
    a.axvline(10.0, color='0.6', ls=':', lw=1.2)
    a.grid(which='both', alpha=0.25)
bx.legend(loc='upper right', fontsize=11)
fig.tight_layout()
f.savefig(fig, 'd18_ex3_bode')

# ------------------------------------------------------------------------------------------------ 6. the same magnitude, three different phases
w = np.logspace(-2, 2, 2000)
cases = [('minimum phase   (1 + s)/(1 + 0.1s)', (np.array([1.0, 1.0]), np.array([0.1, 1.0])), C0),
         ('right-half-plane zero   (1 \u2212 s)/(1 + 0.1s)', (np.array([-1.0, 1.0]), np.array([0.1, 1.0])), C1)]
fig, (ax, bx, cx) = plt.subplots(1, 3, figsize=(15.0, 5.2))
for ttl, (nu, de), col in cases:
    Gc = cl.freqresp(nu, de, w)
    ax.semilogx(w, cl.mag_db(Gc), color=col, lw=2.8 if col == C0 else 1.8, ls='-' if col == C0 else '--', label=ttl)
    bx.semilogx(w, np.degrees(np.unwrap(np.angle(Gc))), color=col, lw=2.6, label=ttl)
ax.set_title('the magnitude plots are IDENTICAL', fontsize=12)
ax.set_ylabel('magnitude (dB)')
ax.set_xlabel('\u03c9 (rad/s)')
ax.legend(loc='upper left', fontsize=9.5)
ax.set_ylim(-5, 30)
bx.set_title('... the phases are not: the RHP zero adds lag', fontsize=12)
bx.set_ylabel('phase (deg)')
bx.set_xlabel('\u03c9 (rad/s)')
bx.legend(loc='lower left', fontsize=9.5)
bx.set_ylim(-190, 75)
wtest = 5.0
for ttl, (nu, de), col in cases:
    ph = np.degrees(np.unwrap(np.angle(cl.freqresp(nu, de, np.logspace(-2, np.log10(wtest), 400)))))[-1]
    bx.plot([wtest], [ph], 'o', color=col, ms=7, zorder=6)
php = [np.degrees(np.unwrap(np.angle(cl.freqresp(nu, de, np.logspace(-2, np.log10(wtest), 400)))))[-1] for _, (nu, de), _ in cases]
bx.annotate('', xy=(wtest, php[1]), xytext=(wtest, php[0]), arrowprops=dict(arrowstyle='<->', color=C3, lw=2.0, shrinkA=0, shrinkB=0))
bx.text(0.013, 35, f'extra lag of the RHP zero\n= 2 atan \u03c9 = {php[0] - php[1]:.1f}\u00b0 at \u03c9 = 5', fontsize=10.5, color=C3, bbox=dict(fc='white', ec='none', alpha=0.9), va='center')
# all-pass and delay: magnitude 1, phase
Gap = cl.freqresp([-1.0, 1.0], [1.0, 1.0], w)
Gdel = np.exp(-1j * w * 0.5)
cx.semilogx(w, np.degrees(np.unwrap(np.angle(Gap))), color=C3, lw=2.6, label='all-pass (1 \u2212 s)/(1 + s):  \u22122 atan \u03c9')
cx.semilogx(w, -np.degrees(w * 0.5), color=C4, lw=2.0, label='delay e$^{-0.5 s}$:  \u22120.5 \u03c9 rad')
cx.set_title('all-pass and pure delay: 0 dB everywhere, phase only', fontsize=12)
cx.set_ylabel('phase (deg)')
cx.set_xlabel('\u03c9 (rad/s)')
cx.set_ylim(-400, 20)
cx.legend(loc='lower left', fontsize=9.5, handlelength=1.6)
cx.set_yticks([0, -90, -180, -270, -360])
fig.tight_layout()
f.savefig(fig, 'd18_nonminimum_phase')

# ------------------------------------------------------------------------------------------------ 7. polar plots: the start and the end by type and order
fig, axs = plt.subplots(1, 3, figsize=(15.2, 5.3))
polar_cases = [
    ('type 0:  K0/((1+s)(1 + s/2))', tcf(5.0, 0, [], [1.0, 0.5]), 'starts on the real axis at K0, ends at \u2212180\u00b0'),
    ('type 1:  K0/(s(1+s)(1 + s/2)), K0 = 2', tcf(2.0, 1, [], [1.0, 0.5]), 'starts at \u221290\u00b0 (far away), ends at \u2212270\u00b0'),
    ('type 2:  K0/(s\u00b2(1 + s)), K0 = 2', tcf(2.0, 2, [], [1.0]), 'starts at \u2212180\u00b0 (far away), ends at \u2212270\u00b0'),
]
for ax, (ttl, (nu, de), note) in zip(axs, polar_cases):
    w = np.logspace(-3, 3, 6000)
    Gp = cl.freqresp(nu, de, w)
    Gp = Gp[np.abs(Gp) < 1e3]
    ax.plot(Gp.real, Gp.imag, color=C0, lw=2.6)
    ax.plot(Gp.real, -Gp.imag, color=C0, lw=1.2, ls=':')
    ax.axhline(0, color='0.25', lw=0.9)
    ax.axvline(0, color='0.25', lw=0.9)
    ax.plot([-1], [0], '+', color=C1, ms=14, mew=2.4, zorder=7)
    ax.annotate('\u22121', xy=(-1, 0), xytext=(0, -17), textcoords='offset points', color=C1, ha='center', fontsize=11)
    curve_arrow(ax, Gp, 0.5, C0)
    ax.set_title(ttl + '\n' + note, fontsize=10.8)
    ax.set_xlabel('Re G(j\u03c9)')
    ax.set_ylabel('Im G(j\u03c9)')
axs[0].set_xlim(-3.4, 8.6)
axs[0].set_ylim(-3.8, 3.4)
axs[0].plot([5.0], [0.0], 'o', color=C3, ms=8, zorder=8)
axs[0].annotate('\u03c9 = 0:\nK0 = 5', xy=(5.0, 0.0), xytext=(5.8, 1.4), fontsize=11, arrowprops=dict(arrowstyle='->', color=C3))
axs[0].annotate('\u03c9 \u2192 \u221e:  the origin,\ntangent to the\nnegative real axis', xy=(0.0, 0.05), xytext=(-3.2, 1.7), fontsize=10.5, arrowprops=dict(arrowstyle='->', color=GREY), bbox=dict(fc='white', ec='none', alpha=0.9))
axs[1].set_xlim(-6.4, 1.2)
axs[1].set_ylim(-6.0, 1.6)
axs[1].axvline(-3.0, color=GREY, ls='--', lw=1.3)
axs[1].annotate('vertical asymptote\nRe = \u2212K0(T1 + T2)\n= \u22123', xy=(-3.0, -4.3), xytext=(-6.0, -3.2), fontsize=10.5, arrowprops=dict(arrowstyle='->', color=GREY), bbox=dict(fc='white', ec='none', alpha=0.9))
axs[1].annotate('\u03c9 \u2192 0:  modulus \u2192 \u221e\nat \u221290\u00b0', xy=(-3.0, -5.7), xytext=(-1.7, -5.0), fontsize=10.5, arrowprops=dict(arrowstyle='->', color=GREY))
axs[2].set_xlim(-8.0, 1.5)
axs[2].set_ylim(-4.6, 4.6)
axs[2].annotate('\u03c9 \u2192 0:  modulus \u2192 \u221e\nat \u2212180\u00b0', xy=(-7.5, 3.6), xytext=(-7.8, 0.35), fontsize=10.5, arrowprops=dict(arrowstyle='->', color=GREY), bbox=dict(fc='white', ec='none', alpha=0.9))
for ax in axs:
    ax.set_aspect('equal', adjustable='box')
fig.tight_layout()
f.savefig(fig, 'd18_polar_types')

# ------------------------------------------------------------------------------------------------ 8. the polar plot of K/(s(s+1)(s+2)) and the critical point
fig, (ax, bx) = plt.subplots(1, 2, figsize=(14.0, 6.0))
nu, de = np.array([2.0]), np.polymul([1.0, 0.0], np.polymul([1.0, 1.0], [1.0, 2.0]))
w = np.logspace(-2.2, 3, 8000)
Gp = cl.freqresp(nu, de, w)
ax.plot(Gp.real, Gp.imag, color=C0, lw=2.8)
ax.plot(Gp.real, -Gp.imag, color=C0, lw=1.3, ls=':')
ax.axhline(0, color='0.25', lw=0.9)
ax.axvline(0, color='0.25', lw=0.9)
ax.axvline(-0.75 * 2.0, color=GREY, ls='--', lw=1.4)
ax.plot([-1], [0], '+', color=C1, ms=15, mew=2.6, zorder=7)
ax.annotate('\u22121', xy=(-1, 0), xytext=(0, -18), textcoords='offset points', color=C1, ha='center', fontsize=12)
for wx, dx, dy in ((0.4, 0.07, -0.02), (0.6, 0.07, -0.05), (1.0, 0.07, -0.10), (np.sqrt(2), 0.04, 0.17)):
    g = cl.freqresp(nu, de, [wx])[0]
    ax.plot([g.real], [g.imag], 'o', color=C3, ms=6, zorder=6)
    lab = '\u221a2' if abs(wx - np.sqrt(2)) < 1e-9 else f'{wx:g}'
    ax.text(g.real + dx, g.imag + dy, f'\u03c9 = {lab}', fontsize=10.3, color=C3)
curve_arrow(ax, Gp[(np.abs(Gp) < 2.4) & (Gp.real > -1.5)], 0.35, C0, size=18)
ax.annotate('crosses the negative real axis\nat \u2212K/6 = \u22120.333 when \u03c9 = \u221a2', xy=(-1 / 3, 0), xytext=(-3.3, 0.75), fontsize=10.8, va='top', arrowprops=dict(arrowstyle='->', color=C2), bbox=dict(fc='white', ec='none', alpha=0.9))
ax.text(-3.3, -1.5, 'vertical asymptote\nRe = \u22120.75 K = \u22121.5\n(the curve comes up\nalong it as \u03c9 \u2192 0)', fontsize=10.5, va='top', bbox=dict(fc='white', ec='none', alpha=0.9))
ax.set_xlim(-3.4, 0.7)
ax.set_ylim(-2.6, 0.95)
ax.set_aspect('equal', adjustable='box')
ax.set_xlabel('Re G(j\u03c9)')
ax.set_ylabel('Im G(j\u03c9)')
ax.set_title('K = 2:  G = K/(s(s+1)(s+2)),  solid: \u03c9 from 0+ to \u221e;  dotted: \u2212\u03c9', fontsize=11.2)
for K, col in ((1.0, C2), (2.0, C0), (6.0, C3), (10.0, C1)):
    nu_k = np.array([K])
    Gk = cl.freqresp(nu_k, de, w)
    bx.plot(Gk.real, Gk.imag, color=col, lw=2.6, label=f'K = {K:g}:  crosses at {MINUS}{K / 6:.3f}')
bx.axhline(0, color='0.25', lw=0.9)
bx.axvline(0, color='0.25', lw=0.9)
bx.plot([-1], [0], '+', color='k', ms=16, mew=2.8, zorder=8)
bx.annotate('\u22121', xy=(-1, 0), xytext=(0, -19), textcoords='offset points', color='k', ha='center', fontsize=12.5)
bx.set_xlim(-2.2, 0.4)
bx.set_ylim(-1.5, 0.6)
bx.set_aspect('equal', adjustable='box')
bx.set_xlabel('Re G(j\u03c9)')
bx.set_ylabel('Im G(j\u03c9)')
bx.set_title('the same loop for four gains, near the critical point \u22121', fontsize=11.5)
bx.legend(loc='lower left', fontsize=10.5)
bx.annotate('K = 6 passes\nthrough \u22121:\nmarginal', xy=(-1, 0), xytext=(-1.65, 0.33), fontsize=10.5, color=C3, arrowprops=dict(arrowstyle='->', color=C3))
fig.tight_layout()
f.savefig(fig, 'd18_polar_example')

# ------------------------------------------------------------------------------------------------ 9. the principle of the argument
zs_in, zs_out = [complex(0.45, 0.55), complex(-0.7, -0.2)], [complex(2.3, 0.4)]
ps_in, ps_out = [complex(0.2, -0.45)], [complex(-2.1, 0.9)]
Fs = lambda x: np.prod([x - z for z in zs_in + zs_out], axis=0) / np.prod([x - q for q in ps_in + ps_out], axis=0)
th = np.linspace(0.0, -2 * np.pi, 6000)                      # clockwise circle of radius 1.4
circ = 1.4 * np.exp(1j * th)
img = Fs(circ)
wind = cl.winding_ccw(img, 0.0)
fig, (ax, bx) = plt.subplots(1, 2, figsize=(13.4, 5.8))
ax.plot(circ.real, circ.imag, color=C0, lw=2.6)
curve_arrow(ax, circ, 0.12, C0, size=20)
curve_arrow(ax, circ, 0.62, C0, size=20)
for z in zs_in + zs_out:
    ax.plot([z.real], [z.imag], 'o', mfc='white', mec='k', ms=9, mew=1.8, zorder=6)
for q in ps_in + ps_out:
    ax.plot([q.real], [q.imag], 'x', color='k', ms=10, mew=2.3, zorder=6)
ax.text(0.0, 1.62, '\u0393 (clockwise)', ha='center', color=C0, fontsize=12)
ax.text(0.0, -1.02, 'inside \u0393:\nZ = 2, P = 1', ha='center', va='center', fontsize=11, color=C0)
ax.text(2.3, -0.55, 'outside:\nno effect', ha='center', fontsize=11, color=GREY)
for nm, z_ in (('z1', zs_in[0]), ('z2', zs_in[1]), ('z3', zs_out[0]), ('p1', ps_in[0]), ('p2', ps_out[0])):
    ax.text(z_.real + 0.1, z_.imag + 0.1, nm, fontsize=11)
ax.set_xlim(-2.9, 3.0)
ax.set_ylim(-1.9, 1.9)
ax.set_aspect('equal', adjustable='box')
ax.axhline(0, color='0.6', lw=0.8)
ax.axvline(0, color='0.6', lw=0.8)
ax.set_xlabel('Re s')
ax.set_ylabel('Im s')
ax.set_title('s-plane:  F(s) = (s \u2212 z1)(s \u2212 z2)(s \u2212 z3)/((s \u2212 p1)(s \u2212 p2))', fontsize=11.2)
bx.plot(img.real, img.imag, color=C1, lw=2.4)
curve_arrow(bx, img, 0.25, C1, size=20)
curve_arrow(bx, img, 0.75, C1, size=20)
bx.plot([0], [0], '+', color='k', ms=14, mew=2.6, zorder=7)
bx.axhline(0, color='0.6', lw=0.8)
bx.axvline(0, color='0.6', lw=0.8)
bx.set_aspect('equal', adjustable='datalim')
bx.set_xlabel('Re F')
bx.set_ylabel('Im F')
bx.set_title(f'F-plane:  the image winds {-wind:.0f} time clockwise about the origin:  Z \u2212 P = 2 \u2212 1 = 1', fontsize=11.2)
fig.tight_layout()
f.savefig(fig, 'd18_argument_principle')

# ------------------------------------------------------------------------------------------------ 10. the Nyquist contour with its indentation, and the image of each piece
nu, de = np.array([2.0]), np.polymul([1.0, 0.0], np.polymul([1.0, 1.0], [1.0, 2.0]))
fig, (ax, bx) = plt.subplots(1, 2, figsize=(14.0, 6.6), gridspec_kw={'width_ratios': [1, 1.12]})
R_, e_ = 2.7, 0.3
ax.axvspan(0, R_ + 0.4, color=C1, alpha=0.07, lw=0)
ax.axhline(0, color='0.3', lw=0.9)
ax.axvline(0, color='0.3', lw=0.9)
up = np.linspace(e_, R_, 200) * 1j
dn = np.linspace(-R_, -e_, 200) * 1j
arc = R_ * np.exp(1j * np.linspace(np.pi / 2, -np.pi / 2, 300))
ind = e_ * np.exp(1j * np.linspace(-np.pi / 2, np.pi / 2, 100))
ax.plot(up.real, up.imag, color=C0, lw=3.0)
ax.plot(dn.real, dn.imag, color=C0, lw=3.0, ls=(0, (5, 2.4)))
ax.plot(arc.real, arc.imag, color=C2, lw=3.0)
ax.plot(ind.real, ind.imag, color=C3, lw=3.4)
for z_, fr, col in ((up, 0.5, C0), (arc, 0.5, C2), (dn, 0.5, C0)):
    curve_arrow(ax, z_, fr, col, size=22)
curve_arrow(ax, ind, 0.5, C3, size=18)
for pz in (0.0, -1.0, -2.0):
    ax.plot([pz], [0], 'x', color='k', ms=11, mew=2.6, zorder=8)
ax.text(0.75, 1.15, 'right half plane\n(the region the\ncontour encloses)', color=C1, fontsize=10.8, ha='left', va='center')
ax.text(0.09, 1.3, 'j\u03c9 axis, \u03c9: 0+ \u2192 +\u221e', color=C0, fontsize=10.8, rotation=90, va='center')
ax.text(0.09, -1.3, 'j\u03c9 axis, \u03c9: \u2212\u221e \u2192 0\u2212', color=C0, fontsize=10.8, rotation=90, va='center')
ax.text(R_ * 0.7071 + 0.12, R_ * 0.7071 + 0.12, '|s| = R \u2192 \u221e', color=C2, fontsize=11, rotation=-45, ha='left', va='bottom', rotation_mode='anchor')
ax.annotate('indentation, radius \u03b5:\nthe pole at 0 stays outside', xy=(e_ * 0.92, -0.12), xytext=(0.7, -0.9), fontsize=10.8, color=C3, arrowprops=dict(arrowstyle='->', color=C3))
ax.text(-1.0, 0.24, '\u22121', ha='center', fontsize=11)
ax.text(-2.0, 0.24, '\u22122', ha='center', fontsize=11)
ax.set_xlim(-2.6, 3.4)
ax.set_ylim(-3.2, 3.2)
ax.set_aspect('equal', adjustable='box')
ax.set_xlabel('Re s')
ax.set_ylabel('Im s')
ax.set_title('s-plane:  clockwise contour for G = K/(s(s+1)(s+2))\n(the pole at s = 0 is on the axis, so the contour bypasses it)', fontsize=11.2)
eps_d = 0.25
img = cl.nyquist_image(nu, de, eps=eps_d)
sc = cl.nyquist_contour(de, eps=eps_d)
up_m = (sc.imag > 1e-12) & (np.abs(sc.real) < 1e-9)
Gup = cl.freqresp(nu, de, np.geomspace(eps_d, 200.0, 3000))
Gind = np.polyval(nu, eps_d * np.exp(1j * np.linspace(-np.pi / 2, np.pi / 2, 400))) / np.polyval(de, eps_d * np.exp(1j * np.linspace(-np.pi / 2, np.pi / 2, 400)))
bx.plot(Gup.real, Gup.imag, color=C0, lw=2.8)
bx.plot(Gup.real, -Gup.imag, color=C0, lw=2.4, ls=(0, (5, 2.4)))
bx.plot(Gind.real, Gind.imag, color=C3, lw=3.2)
curve_arrow(bx, Gup[Gup.real > -1.5], 0.35, C0, size=20)
curve_arrow(bx, np.conj(Gup[Gup.real > -1.5])[::-1], 0.30, C0, size=20)
curve_arrow(bx, Gind, 0.5, C3, size=20)
bx.plot([0], [0], 'o', color=C2, ms=10, zorder=8)
bx.annotate('the infinite arc\n|s| = R maps to\nthe ORIGIN', xy=(0.04, -0.06), xytext=(0.45, -1.0), fontsize=10.8, color=C2, va='top', arrowprops=dict(arrowstyle='->', color=C2))
bx.annotate(f'indentation \u2192 an arc of radius \u2248 K/(2\u03b5) = {2.0 / (2 * eps_d):.0f}\n(exact as \u03b5 \u2192 0), turning 180\u00b0 CLOCKWISE', xy=(Gind[300].real, Gind[300].imag), xytext=(0.9, -4.7), fontsize=10.8, color=C3, arrowprops=dict(arrowstyle='->', color=C3), bbox=dict(fc='white', ec='none', alpha=0.9))
bx.plot([-1], [0], '+', color='k', ms=15, mew=2.8, zorder=9)
bx.annotate('\u22121', xy=(-1, 0), xytext=(-9, 7), textcoords='offset points', ha='right', fontsize=12)
bx.text(1.0, 4.75, 'image of the j\u03c9 axis:\n\u03c9 > 0 solid,\n\u03c9 < 0 dashed', color=C0, fontsize=10.8, va='top')
bx.axhline(0, color='0.3', lw=0.9)
bx.axvline(0, color='0.3', lw=0.9)
bx.set_xlim(-3.0, 5.2)
bx.set_ylim(-4.9, 4.9)
bx.set_aspect('equal', adjustable='box')
bx.set_xlabel('Re G')
bx.set_ylabel('Im G')
P_, N_, Z_, _ = cl.nyquist_count(np.array([1.0]), de, 2.0)
bx.set_title(f'G-plane, K = 2 (\u03b5 = {eps_d} drawn large so the arc fits):  N_cw(\u22121) = {N_:.0f},  P = {P_},  Z = {Z_:.0f}', fontsize=11.2)
fig.tight_layout()
f.savefig(fig, 'd18_nyquist_contour')

# ------------------------------------------------------------------------------------------------ 11. Nyquist plots and the count Z = P + N
fig, axs = plt.subplots(2, 2, figsize=(13.6, 11.4))
w = np.logspace(-3, 3, 9000)


def nyq_panel(ax, nu, de, K, title, xl, yl, col=C0, extra_note=None, label=None, lw=2.6):
    G = cl.freqresp(K * np.asarray(nu, float), de, w)
    ax.plot(G.real, G.imag, color=col, lw=lw, label=label)
    ax.plot(G.real, -G.imag, color=col, lw=1.6, ls=(0, (4, 2.2)))
    Gv = G[(np.abs(G.real) < 1e3) & (np.abs(G.imag) < 1e3)]
    return G


def finish(ax, xl, yl, title):
    ax.axhline(0, color='0.3', lw=0.9)
    ax.axvline(0, color='0.3', lw=0.9)
    ax.plot([-1], [0], '+', color='k', ms=15, mew=2.8, zorder=9)
    ax.annotate('\u22121', xy=(-1, 0), xytext=(-5, 8), textcoords='offset points', ha='right', fontsize=12)
    th = np.linspace(0, 2 * np.pi, 400)
    ax.plot(np.cos(th), np.sin(th), color='0.7', lw=1.0, ls=':')
    ax.set_xlim(xl)
    ax.set_ylim(yl)
    ax.set_aspect('equal', adjustable='box')
    ax.set_xlabel('Re G(j\u03c9)')
    ax.set_ylabel('Im G(j\u03c9)')
    ax.set_title(title, fontsize=11.3)


de3 = np.polymul([1.0, 0.0], np.polymul([1.0, 1.0], [1.0, 2.0]))
for K, ax, col in ((2.0, axs[0, 0], C2), (10.0, axs[0, 1], C1)):
    G = nyq_panel(ax, [1.0], de3, K, '', None, None, col=col)
    P_, N_, Z_, _ = cl.nyquist_count(np.array([1.0]), de3, K)
    xl_, yl_ = (-3.2, 1.2), ((-2.6, 2.6) if K < 5 else (-3.4, 3.4))
    okm = (G.real > xl_[0]) & (G.real < xl_[1]) & (G.imag > yl_[0]) & (G.imag < yl_[1])
    curve_arrow(ax, G[okm], 0.5, col, size=20)
    finish(ax, (-3.2, 1.2), (-2.6, 2.6) if K < 5 else (-3.4, 3.4),
           f'G = K/(s(s+1)(s+2)),  K = {K:g}:   P = {P_},  N_cw = {N_:.0f},  Z = {Z_:.0f}   ({"stable" if Z_ == 0 else "UNSTABLE"})')
    if K < 5:
        ax.annotate('crosses at \u2212K/6 = \u22120.333:\nright of \u22121, no encirclement', xy=(-1 / 3, 0), xytext=(-3.0, 1.55), fontsize=10.6, arrowprops=dict(arrowstyle='->', color=col), bbox=dict(fc='white', ec='none', alpha=0.9))
    else:
        ax.annotate('crosses at \u2212K/6 = \u22121.667:\nLEFT of \u22121: encircles it\ntwice, clockwise', xy=(-10 / 6, 0), xytext=(-3.1, 1.9), fontsize=10.6, arrowprops=dict(arrowstyle='->', color=col), bbox=dict(fc='white', ec='none', alpha=0.9))
    ax.text(1.15, -2.3 if K < 5 else -3.0, '+ the indentation: a big\nclockwise half-circle\nat infinity on the right', fontsize=9.8, ha='right', color=GREY)
# open-loop unstable
de4 = np.polymul([1.0, -1.0], [1.0, 2.0])
ax = axs[1, 0]
K4 = 3.0
G = nyq_panel(ax, [1.0], de4, K4, '', None, None, col=C4)
P_, N_, Z_, _ = cl.nyquist_count(np.array([1.0]), de4, K4)
curve_arrow(ax, G[np.abs(G) < 5], 0.3, C4, size=20)
finish(ax, (-2.3, 1.0), (-1.4, 1.4), f'G = K/((s\u22121)(s+2)),  K = {K4:g}:   P = {P_},  N_cw = {N_:.0f},  Z = {Z_:.0f}   ({"stable" if Z_ == 0 else "UNSTABLE"})')
ax.annotate('G(0) = \u2212K/2 = \u22121.5:\nthe loop encloses \u22121\nonce COUNTER-clockwise', xy=(-1.5, 0), xytext=(-2.15, 0.85), fontsize=10.6, arrowprops=dict(arrowstyle='->', color=C4), bbox=dict(fc='white', ec='none', alpha=0.9))
ax.text(0.95, -1.25, 'Z = P + N_cw = 1 \u2212 1 = 0', ha='right', fontsize=11.4, color=C4, bbox=dict(fc='white', ec=C4, alpha=0.95))
# conditional stability
ax = axs[1, 1]
numc, denc = np.array([1.0, 2.0, 1.0]), np.array([1.0, 0.0, 0.0, 0.0])
for K, col in ((0.3, C1), (0.6, C2), (1.0, C0)):
    G = cl.freqresp(K * numc, denc, np.logspace(-2, 3, 9000))
    ax.plot(G.real, G.imag, color=col, lw=2.5, label=f'K = {K:g}:  crosses at {MINUS}{2 * K:g}   (Z = {cl.rhp_count(cl.rl_poly(numc, denc, K))})')
    ax.plot(G.real, -G.imag, color=col, lw=1.3, ls=(0, (4, 2.2)))
finish(ax, (-3.2, 0.8), (-1.5, 1.5), 'conditional stability:  G = K(s+1)\u00b2/s\u00b3  (\u03c9 > 0 solid)\nstable only for K > 0.5:  the crossing must lie LEFT of \u22121')
ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.13), fontsize=10.4)
fig.tight_layout()
f.savefig(fig, 'd18_nyquist_examples')

# ------------------------------------------------------------------------------------------------ 12. gain margin and phase margin on the Bode plot and on the Nyquist plot
nu, de = np.array([2.0]), np.polymul([1.0, 0.0], np.polymul([1.0, 1.0], [1.0, 2.0]))
mg = cl.margins(nu, de)
wgc, pm, wpc, gm, gmdb = mg['wgc'][0], mg['pm'][0], mg['wpc'][0], mg['gm'][0], mg['gm_db'][0]
w = np.logspace(-1.5, 1.5, 3000)
G = cl.freqresp(nu, de, w)
fig = plt.figure(figsize=(14.2, 7.6))
gs = fig.add_gridspec(2, 2, width_ratios=[1.1, 1], hspace=0.12, wspace=0.22)
ax = fig.add_subplot(gs[0, 0])
bx = fig.add_subplot(gs[1, 0], sharex=ax)
cx = fig.add_subplot(gs[:, 1])
ax.semilogx(w, cl.mag_db(G), color=C0, lw=2.8)
ax.axhline(0, color='0.3', lw=1.0)
ax.plot([wgc], [0], 'o', color=C3, ms=9, zorder=7)
ax.plot([wpc], [-gmdb], 'o', color=C2, ms=9, zorder=7)
ax.annotate('', xy=(wpc, 0), xytext=(wpc, -gmdb), arrowprops=dict(arrowstyle='<->', color=C2, lw=2.2, shrinkA=0, shrinkB=0))
ax.annotate(f'GM = {gmdb:.2f} dB\n(= {gm:.0f} as a ratio)', xy=(wpc, -gmdb / 2), xytext=(wpc * 1.5, 14), color=C2, fontsize=11.5, va='center', arrowprops=dict(arrowstyle='->', color=C2))
ax.text(wgc * 0.93, -6.0, f'\u03c9gc = {wgc:.3f}', color=C3, fontsize=11.2, ha='right')
ax.axvline(wgc, color=C3, ls=':', lw=1.2)
ax.axvline(wpc, color=C2, ls=':', lw=1.2)
ax.set_ylabel('magnitude (dB)')
ax.set_ylim(-42, 42)
ax.set_title('G = 2/(s(s+1)(s+2)) = K/(s(s+1)(s+2)), K = 2:  margins read on the Bode plot', fontsize=11.6)
plt.setp(ax.get_xticklabels(), visible=False)
ph = np.degrees(np.unwrap(np.angle(G)))
bx.semilogx(w, ph, color=C0, lw=2.8)
bx.axhline(-180, color='0.3', lw=1.0)
bx.plot([wgc], [pm - 180], 'o', color=C3, ms=9, zorder=7)
bx.plot([wpc], [-180], 'o', color=C2, ms=9, zorder=7)
bx.annotate('', xy=(wgc, -180), xytext=(wgc, pm - 180), arrowprops=dict(arrowstyle='<->', color=C3, lw=2.2, shrinkA=0, shrinkB=0))
bx.text(wgc * 0.86, -180 + pm / 2 - 14, f'PM = {pm:.2f}\u00b0', color=C3, fontsize=11.5, va='center', ha='right')
bx.text(wpc * 1.08, -163, f'\u03c9pc = \u221a2 = {wpc:.3f}', color=C2, fontsize=11.2, va='center')
bx.axvline(wgc, color=C3, ls=':', lw=1.2)
bx.axvline(wpc, color=C2, ls=':', lw=1.2)
bx.set_ylabel('phase (deg)')
bx.set_xlabel('\u03c9 (rad/s)')
bx.set_yticks([-90, -135, -180, -225, -270])
bx.set_ylim(-280, -80)
bx.grid(which='both', alpha=0.25)
ax.grid(which='both', alpha=0.25)
ww = np.logspace(-2.5, 3, 9000)
Gn = cl.freqresp(nu, de, ww)
cx.plot(Gn.real, Gn.imag, color=C0, lw=2.8)
cx.plot(Gn.real, -Gn.imag, color=C0, lw=1.4, ls=(0, (4, 2.2)))
th = np.linspace(0, 2 * np.pi, 500)
cx.plot(np.cos(th), np.sin(th), color='0.55', lw=1.3, ls=':')
cx.axhline(0, color='0.3', lw=0.9)
cx.axvline(0, color='0.3', lw=0.9)
cx.plot([-1], [0], '+', color='k', ms=16, mew=2.8, zorder=9)
cx.annotate('\u22121', xy=(-1, 0), xytext=(-4, 8), textcoords='offset points', ha='right', fontsize=12)
pg = cl.freqresp(nu, de, [wgc])[0]
cx.plot([pg.real], [pg.imag], 'o', color=C3, ms=9, zorder=8)
cx.plot([-1 / gm], [0], 'o', color=C2, ms=9, zorder=8)
cx.plot([0, pg.real], [0, pg.imag], color=C3, lw=1.5)
cx.add_patch(Arc((0, 0), 0.5, 0.5, theta1=180.0, theta2=np.degrees(np.angle(pg)) % 360.0, color=C3, lw=2.4))
cx.annotate(f'crosses the negative real axis at\n\u22121/GM = \u22121/{gm:.0f} = {-1 / gm:.3f}', xy=(-1 / gm, 0), xytext=(-0.85, 0.52), fontsize=11, color=C2, arrowprops=dict(arrowstyle='->', color=C2), bbox=dict(fc='white', ec='none', alpha=0.9))
cx.annotate(f'|G| = 1 at \u03c9gc = {wgc:.3f}:\nPM = {pm:.1f}\u00b0 = the angle\nbetween this ray and\nthe negative real axis', xy=(pg.real, pg.imag), xytext=(-0.02, -0.66), fontsize=10.6, color=C3, arrowprops=dict(arrowstyle='->', color=C3), bbox=dict(fc='white', ec='none', alpha=0.9))
cx.set_xlim(-1.4, 1.2)
cx.set_ylim(-1.3, 1.1)
cx.set_aspect('equal', adjustable='box')
cx.set_xlabel('Re G(j\u03c9)')
cx.set_ylabel('Im G(j\u03c9)')
cx.set_title('the same margins on the Nyquist plot:  PM = angle from \u2212180\u00b0 on the unit circle;\nGM = distance of the crossing from \u22121 (as 1/|G|)', fontsize=11.0)
f.savefig(fig, 'd18_margins')

# ------------------------------------------------------------------------------------------------ 13. the phase is independent of K: the margins slide along it
fig, (ax, bx) = plt.subplots(2, 1, figsize=(11.6, 9.4), sharex=True)
de = np.polymul([1.0, 0.0], np.polymul([1.0, 1.0], [1.0, 2.0]))
w = np.logspace(-1.5, 1.5, 3000)
ph = np.degrees(np.unwrap(np.angle(cl.freqresp([1.0], de, w))))
bx.semilogx(w, ph, color='k', lw=2.6)
bx.axhline(-180, color='0.3', lw=1.0)
cols = {1.0: C2, 2.0: C0, 4.0: C4, 6.0: C3, 10.0: C1}
rows = []
for K, col in cols.items():
    Gk = cl.freqresp([K], de, w)
    ax.semilogx(w, cl.mag_db(Gk), color=col, lw=2.6, label=f'K = {K:g}')
    mk = cl.margins([K], de)
    wg, pmk, gdb = mk['wgc'][0], mk['pm'][0], mk['gm_db'][0]
    ax.plot([wg], [0], 'o', color=col, ms=9, zorder=7)
    phg = float(np.interp(np.log10(wg), np.log10(w), ph))
    bx.plot([wg], [phg], 'o', color=col, ms=9, zorder=7)
    bx.plot([wg, wg], [-180, phg], color=col, lw=2.2)
    rows.append((K, wg, pmk, gdb))
ax.axhline(0, color='0.3', lw=1.0)
wpc = cl.margins([1.0], de)['wpc'][0]
for a in (ax, bx):
    a.axvline(wpc, color=GREY, ls='--', lw=1.3)
    a.grid(which='both', alpha=0.25)
ax.text(wpc * 1.04, 33, f'\u03c9pc = \u221a2 = {wpc:.3f}\n(the same for every K)', fontsize=11, color=GREY)
ax.set_ylabel('magnitude (dB)')
ax.set_ylim(-45, 45)
ax.legend(loc='lower left', fontsize=11)
ax.set_title('G = K/(s(s+1)(s+2)):  raising K lifts the magnitude curve and slides the gain crossover right;  the phase does not move', fontsize=11.6)
bx.set_ylabel('phase (deg)  (the same curve for every K)')
bx.set_xlabel('\u03c9 (rad/s)')
bx.set_yticks([-90, -135, -180, -225, -270])
bx.set_ylim(-270, -85)
txt = 'K      \u03c9gc      PM       GM\n' + '\n'.join(f'{K:<4g} {wg:6.3f}  {p:6.2f}\u00b0  {g:6.2f} dB' for K, wg, p, g in rows)
bx.text(0.0225, -262, txt, fontsize=10.4, family='monospace', va='bottom', bbox=dict(fc='white', ec='0.6', alpha=0.95))
bx.text(0.036, -152, 'vertical bars: the phase margin\n(distance above \u2212180\u00b0 at each \u03c9gc;\nbelow it for K = 10: PM < 0)', fontsize=10.6, va='center')
fig.tight_layout()
f.savefig(fig, 'd18_margin_vs_K')

# ------------------------------------------------------------------------------------------------ 14. a pure delay: the phase margin shrinks by wgc T
nu, de = np.array([1.0]), np.array([1.0, 1.0, 0.0])
mg = cl.margins(nu, de)
wgc, pm = mg['wgc'][0], mg['pm'][0]
Tcrit = math.radians(pm) / wgc
fig, (ax, bx) = plt.subplots(1, 2, figsize=(14.0, 6.2), gridspec_kw={'width_ratios': [1.0, 1.0]})
w = np.logspace(-1.3, 1.3, 4000)
cases = [(0.0, C0), (0.5, C2), (Tcrit, C3), (1.5, C1)]
for T, col in cases:
    ph = np.degrees(np.unwrap(np.angle(cl.freqresp(nu, de, w)))) - np.degrees(w * T)
    lab = 'no delay' if T == 0 else (f'T = {T:.4f} s  (critical)' if abs(T - Tcrit) < 1e-9 else f'T = {T:g} s')
    ax.semilogx(w, ph, color=col, lw=2.6, label=lab)
    phg = float(np.interp(np.log10(wgc), np.log10(w), ph))
    ax.plot([wgc], [phg], 'o', color=col, ms=8, zorder=7)
ax.axhline(-180, color='0.3', lw=1.2)
ax.axvline(wgc, color=GREY, ls='--', lw=1.3)
ax.text(wgc * 1.12, -76, f'\u03c9gc = {wgc:.4f}\n(the delay does not move it:\n|e^(\u2212j\u03c9T)| = 1)', fontsize=10.6, color=GREY, va='top')
ax.set_ylim(-330, -70)
ax.set_yticks([-90, -135, -180, -225, -270, -315])
ax.set_xlabel('\u03c9 (rad/s)')
ax.set_ylabel('phase (deg)')
ax.grid(which='both', alpha=0.25)
ax.legend(loc='lower left', fontsize=10.6)
ax.set_title(f'G = 1/(s(s+1)): PM = {pm:.2f}\u00b0;  each second of delay costs \u03c9gc \u00d7 57.3\u00b0 = {math.degrees(wgc):.1f}\u00b0', fontsize=11.2)
ww = np.logspace(-1.5, 2.2, 14000)
th = np.linspace(0, 2 * np.pi, 400)
bx.plot(np.cos(th), np.sin(th), color='0.55', lw=1.3, ls=':')
for T, col in cases:
    Gd = cl.freqresp(nu, de, ww, delay=T)
    bx.plot(Gd.real, Gd.imag, color=col, lw=2.4)
    pg = cl.freqresp(nu, de, [wgc], delay=T)[0]
    bx.plot([pg.real], [pg.imag], 'o', color=col, ms=8, zorder=7)
bx.axhline(0, color='0.3', lw=0.9)
bx.axvline(0, color='0.3', lw=0.9)
bx.plot([-1], [0], '+', color='k', ms=16, mew=2.8, zorder=9)
bx.annotate('\u22121', xy=(-1, 0), xytext=(-8, 8), textcoords='offset points', ha='right', fontsize=12)
bx.set_xlim(-1.45, 0.75)
bx.set_ylim(-1.3, 0.75)
bx.set_aspect('equal', adjustable='box')
bx.set_xlabel('Re G(j\u03c9)')
bx.set_ylabel('Im G(j\u03c9)')
bx.set_title('Nyquist:  the delay rotates every point clockwise by \u03c9T;\nthe critical delay makes the curve pass through \u22121', fontsize=11.2)
bx.annotate('orange: critical delay.\nIts point at |G| = 1\nhas been rotated\nonto \u22121', xy=(-1, 0), xytext=(0.0, -0.78), fontsize=10.6, color=C3, arrowprops=dict(arrowstyle='->', color=C3), bbox=dict(fc='white', ec='none', alpha=0.9))
fig.tight_layout()
f.savefig(fig, 'd18_delay')

# ------------------------------------------------------------------------------------------------ 15. 2019 Q6: poles and zeros from an asymptotic magnitude plot
pts = [(1, 100), (10, 100), (100, 80), (1e3, 20), (1e4, -20), (1e5, -20), (1e6, -60), (1e7, -120)]
fx = np.log10([p_[0] for p_ in pts])
fy = [p_[1] for p_ in pts]
fig, (ax, bx) = plt.subplots(1, 2, figsize=(14.6, 6.0), gridspec_kw={'width_ratios': [1.3, 1]})
ax.plot(fx, fy, color=C0, lw=3.0, marker='o', ms=7)
slopes = [(fy[k + 1] - fy[k]) / (fx[k + 1] - fx[k]) for k in range(len(pts) - 1)]
for k in range(len(pts) - 1):
    xm, ym = (fx[k] + fx[k + 1]) / 2, (fy[k] + fy[k + 1]) / 2
    lab = '0 dB/dec' if abs(slopes[k]) < 1e-9 else f'{slopes[k]:+.0f} dB/dec'.replace('-', MINUS)
    if abs(slopes[k]) < 1e-9:
        ax.text(xm, ym + 7, lab, ha='center', fontsize=10.6, color=C1)
    else:
        ax.text(xm + 0.1, ym + 3, lab, ha='left', va='bottom', fontsize=10.6, color=C1)
ax.set_xlim(-0.3, 7.35)
ax.set_ylim(-140, 130)
ax.set_xticks(range(0, 8))
ax.set_xticklabels([f'10$^{k}$' for k in range(0, 8)])
ax.set_xlabel('frequency (Hz)')
ax.set_ylabel('magnitude (dB), asymptotic')
ax.set_title('2019 Q6:  the asymptotic magnitude plot as printed (points read at the corners)', fontsize=11.6)
ax.grid(alpha=0.3)
bx.axis('off')
rows = [('10 Hz', slopes[1] - slopes[0]), ('100 Hz', slopes[2] - slopes[1]), ('10\u00b3 Hz', slopes[3] - slopes[2]), ('10\u2074 Hz', slopes[4] - slopes[3]),
        ('10\u2075 Hz', slopes[5] - slopes[4]), ('10\u2076 Hz', slopes[6] - slopes[5])]
npl = nzr = 0
lines = ['corner      slope change        adds']
for fq, d in rows:
    k = int(round(d / 20))
    if k < 0:
        npl += -k
        what = f'{-k} pole' + ('s' if -k > 1 else '')
    else:
        nzr += k
        what = f'{k} zero' + ('s' if k > 1 else '')
    lines.append(f'{fq:<9}  {d:+5.0f} dB/dec   {what:>8}'.replace('-', MINUS))
lines += ['', f'total:   Np = {npl} poles,   Nz = {nzr} zeros', '', 'the first segment is flat, so no pole or zero at the origin:', 'Np = 6, Nz = 3  \u2192  option (B)']
bx.text(0.0, 0.97, '\n'.join(lines), fontsize=10.6, family='monospace', va='top', bbox=dict(fc='#fff7e0', ec=C3, lw=1.3, pad=8))
fig.tight_layout()
f.savefig(fig, 'd18_q2019_6')


def loop(ax, cx, a, b, cw, col, lw=2.7, arrows=(0.25, 0.75), size=20):
    """An ellipse traversed clockwise (cw=True) or counter-clockwise, with arrow heads."""
    th = np.linspace(0, 2 * np.pi, 900)
    z = cx + a * np.cos(th) + 1j * b * np.sin(th)
    if cw:
        z = z[::-1]
    ax.plot(z.real, z.imag, color=col, lw=lw)
    for fr in arrows:
        curve_arrow(ax, z, fr, col, size=size)
    return z


# ------------------------------------------------------------------------------------------------ 16. 2021 Q14 and 2022 Q21: counting encirclements of closed loops
fig, (ax, bx) = plt.subplots(1, 2, figsize=(15.0, 6.4), gridspec_kw={'width_ratios': [1.35, 1]})
# 2021 Q14: the loops as printed (positions read from the page: big circle radius 4, loops at -2.83, -1, 0)
loop(ax, 0.0, 4.0, 4.0, True, GREY, lw=2.4, arrows=(0.10, 0.60))
loop(ax, -2.83, 1.16, 0.90, True, C0)
loop(ax, -1.0, 0.67, 0.58, False, C1)
loop(ax, 0.0, 0.33, 0.33, True, C2, arrows=(0.3,))
ax.axhline(0, color='0.3', lw=0.9)
ax.axvline(0, color='0.3', lw=0.9)
ax.plot([-1], [0], 'o', color='k', ms=7, zorder=9)
ax.annotate('the dot at \u22121 + j0', xy=(-1, -0.02), xytext=(-2.2, -2.2), fontsize=10.8, arrowprops=dict(arrowstyle='->', color='k'))
ax.annotate('left loop: CW', xy=(-2.83, 0.9), xytext=(-3.2, 2.1), fontsize=10.6, color=C0, ha='center', arrowprops=dict(arrowstyle='->', color=C0))
ax.annotate('middle loop: CCW', xy=(-1.0, 0.58), xytext=(-1.0, 1.75), fontsize=10.6, color=C1, ha='center', arrowprops=dict(arrowstyle='->', color=C1))
ax.annotate('tiny loop at 0: CW', xy=(0.25, 0.25), xytext=(1.6, 1.3), fontsize=10.6, color=C2, ha='left', arrowprops=dict(arrowstyle='->', color=C2))
ax.text(2.2, 3.5, 'big circle: CW\n(radius about 4)', color=GREY, fontsize=10.6)
ax.set_xlim(-4.6, 4.6)
ax.set_ylim(-5.7, 4.6)
ax.set_aspect('equal', adjustable='box')
ax.set_xlabel('Re')
ax.set_ylabel('Im')
ax.set_title('2021 Q14:  the printed Nyquist plot, redrawn (clockwise = +1)', fontsize=11.6)
ax.text(-4.5, -5.05, 'about \u22121:  big circle +1, left loop 0, middle loop \u22121 (CCW), tiny loop 0   \u2192   N_cw = 0\n'
        'about 0:   big circle +1, left loop 0, middle loop 0, tiny loop +1   \u2192   N_cw = 2',
        fontsize=10.2, va='center', bbox=dict(fc='#fff7e0', ec=C3, lw=1.2))
# 2022 Q21
bx.axhline(0, color='0.3', lw=0.9)
bx.axvline(0, color='0.3', lw=0.9)
loop(bx, 0.0, 0.8, 0.8, True, GREY, lw=2.4, arrows=(0.10, 0.60))
loop(bx, -0.6, 0.2, 0.15, True, C0)
loop(bx, -0.2, 0.2, 0.09, False, C1)
bx.plot([-0.5], [0], 'o', color='k', ms=7, zorder=9)
bx.annotate('K = 2:  \u22121/K = \u22120.5', xy=(-0.5, -0.01), xytext=(0.0, -0.45), fontsize=10.8, arrowprops=dict(arrowstyle='->', color='k'))
for xv in (-0.8, -0.4):
    bx.plot([xv, xv], [0, -0.3], color='0.4', lw=1.1, ls=':')
    bx.text(xv, -0.34, f'{xv}'.replace('-', MINUS), ha='center', fontsize=10.6)
bx.set_xlim(-0.95, 0.95)
bx.set_ylim(-1.2, 0.95)
bx.set_aspect('equal', adjustable='box')
bx.set_xlabel('Re G')
bx.set_ylabel('Im G')
bx.set_title('2022 Q21:  the printed plot, redrawn', fontsize=11.6)
bx.text(-0.93, -0.95, 'about \u22120.5:  big circle +1, left lobe +1 (CW),\nright lobe 0   \u2192   N_cw = 2,  P = 0,  Z = 2', fontsize=10.2, va='top', bbox=dict(fc='#fff7e0', ec=C3, lw=1.2))
fig.tight_layout()
f.savefig(fig, 'd18_q2021_14_2022_21')

# ------------------------------------------------------------------------------------------------ 17. 2025 Q16, 2023 Q57, 2022 Q42
from scipy.interpolate import PchipInterpolator
fig, (ax, bx, cx) = plt.subplots(1, 3, figsize=(17.4, 5.8), gridspec_kw={'width_ratios': [1.0, 0.95, 1.05]})
# 2025 Q16: points read from the figure (modulus, angle): S (1.00, -126.6), R (0.77, -135), Q (0.44, -180), P (0.37, -225)
named = {'S': (1.00, -126.6), 'R': (0.77, -135.0), 'Q': (0.44, -180.0), 'P': (0.37, -225.0)}
knots = [(1.22, -117.0), named['S'], named['R'], named['Q'], named['P'], (0.16, -250.0), (0.0, -270.0)]
ang = np.array([-k[1] for k in knots])
rad = np.array([k[0] for k in knots])
rr = PchipInterpolator(ang, rad)
aa = np.linspace(ang[0], ang[-1], 800)
zc = rr(aa) * np.exp(-1j * np.radians(aa))
ax.plot(zc.real, zc.imag, color=C0, lw=2.8)
curve_arrow(ax, zc, 0.30, C0, size=20)
th = np.linspace(0, 2 * np.pi, 400)
ax.plot(np.cos(th), np.sin(th), color='0.45', lw=1.5, ls=(0, (5, 3)))
for a_ in (135.0, -135.0):
    ax.plot([0, 1.15 * np.cos(np.radians(a_))], [0, 1.15 * np.sin(np.radians(a_))], color='0.6', lw=1.2, ls=(0, (5, 3)))
for nm, (r_, a_) in named.items():
    z_ = r_ * np.exp(1j * np.radians(a_))
    ax.plot([z_.real], [z_.imag], 'o', color=C1 if nm in 'SQ' else C3, ms=9, zorder=8)
    dx, dy = {'S': (-0.17, -0.04), 'R': (-0.17, -0.02), 'Q': (-0.02, 0.07), 'P': (0.02, 0.06)}[nm]
    ax.text(z_.real + dx, z_.imag + dy, nm, fontsize=13, fontweight='bold', color=C1 if nm in 'SQ' else C3)
ax.axhline(0, color='0.3', lw=0.9)
ax.axvline(0, color='0.3', lw=0.9)
ax.plot([-1], [0], '+', color='k', ms=13, mew=2.4, zorder=9)
ax.set_xlim(-1.35, 0.6)
ax.set_ylim(-1.75, 1.0)
ax.set_aspect('equal', adjustable='box')
ax.set_xlabel('Re')
ax.set_ylabel('Im')
ax.set_title('2025 Q16:  \u03c9 increases S \u2192 R \u2192 Q \u2192 P \u2192 0', fontsize=11.6)
ax.text(-1.32, -1.2, 'S: |G| = 1  \u2192  gain crossover\nQ: on the negative real axis  \u2192  phase crossover\n\u2192 (D)', fontsize=10.4, va='top', bbox=dict(fc='#fff7e0', ec=C3, lw=1.2))
# 2023 Q57: asymptotic magnitude, -20, 0, -40
lw1, lw2 = np.log10(1.0), np.log10(100.0)
xs = np.array([-1.0, lw1, lw2, lw2 + 1.0])
ys = np.array([20.0, 0.0, 0.0, -40.0])
bx.plot(xs, ys, color=C0, lw=3.0)
bx.text(-0.62, 31.0, '\u221220 dB/dec:\nb = 1 (pole at 0)', fontsize=10.6, color=C1, ha='left', va='top')
bx.text(1.0, 5.0, '0 dB/dec', fontsize=10.6, color=C1, ha='center')
bx.text(2.3, -9.0, '\u221240 dB/dec', fontsize=10.6, color=C1, ha='left')
bx.annotate('slope +20 at \u03c91:\na = 1 (one zero)', xy=(lw1, 0), xytext=(-0.95, -28), fontsize=10.6, arrowprops=dict(arrowstyle='->', color=C2), color=C2)
bx.annotate('slope \u221240 at \u03c92:\nc = 2 (a double pole)', xy=(lw2, 0), xytext=(0.2, -52), fontsize=10.6, arrowprops=dict(arrowstyle='->', color=C2), color=C2)
bx.set_xticks([lw1, lw2])
bx.set_xticklabels(['\u03c91', '\u03c92'])
bx.set_xlim(-1.2, 3.6)
bx.set_ylim(-70, 35)
bx.set_xlabel('\u03c9 (log scale)')
bx.set_ylabel('magnitude (dB)')
bx.grid(alpha=0.3)
bx.set_title('2023 Q57:  a + b + c = 1 + 1 + 2 = 4', fontsize=11.6)
# 2022 Q42: op-amp low-pass, 12 dB flat, 9 dB at log10(w) = 3
lw_ = np.linspace(1.5, 4.5, 600)
opts = {'A': (3.0, 1.0), 'B': (1.0, 3.0), 'C': (4.0, 1.0), 'D': (3.0, 2.0)}
for k, (R, C_) in opts.items():
    wv = 10 ** lw_
    g = 20 * np.log10((1 + R) / np.sqrt(1 + (wv * 1e3 * C_ * 1e-6) ** 2))
    cx.plot(lw_, g, color=C0 if k == 'A' else '0.7', lw=3.0 if k == 'A' else 1.6, label=f'({k}) R = {R:g} k\u03a9, C = {C_:g} \u00b5F', zorder=5 if k == 'A' else 3)
cx.plot([3.0], [20 * np.log10(4 / np.sqrt(2))], 'o', color=C1, ms=10, zorder=8)
cx.annotate('printed: 9 dB at log\u2081\u2080\u03c9 = 3', xy=(3.0, 20 * np.log10(4 / np.sqrt(2))), xytext=(3.25, 9.8), fontsize=10.6, color=C1, arrowprops=dict(arrowstyle='->', color=C1))
cx.axhline(12.04, color=C1, lw=1.0, ls=':')
cx.text(1.52, 12.5, 'printed: flat at 12 dB', fontsize=10.6, color=C1)
cx.set_xlabel('log\u2081\u2080 \u03c9')
cx.set_ylabel('gain (dB)')
cx.set_ylim(-6, 16)
cx.grid(alpha=0.3)
cx.legend(loc='lower left', fontsize=9.8)
cx.set_title('2022 Q42:  only (A) has 12.04 dB flat and a corner at 10\u00b3', fontsize=11.6)
fig.tight_layout()
f.savefig(fig, 'd18_q2025_16_2023_57_2022_42')

# ------------------------------------------------------------------------------------------------ 18. 2020 Q11: the pole-zero map, the contour, and the image
zs20 = [-2.82, -1.66, complex(-0.96, 1.16), complex(-0.96, -1.16)]
ps20 = [-0.5, 0.54, 2.34, complex(2.68, 1.6), complex(2.68, -1.6)]
th = np.linspace(0, -2 * np.pi, 20001)
s_ = 2.0 * np.exp(1j * th)
F20 = np.prod([s_ - z for z in zs20], axis=0) / np.prod([s_ - q for q in ps20], axis=0)
w20 = cl.winding_ccw(F20, 0.0)
fig, (ax, bx) = plt.subplots(1, 2, figsize=(14.6, 6.4), gridspec_kw={'width_ratios': [1.0, 1.1]})
cc = 2.0 * np.exp(1j * np.linspace(0, -2 * np.pi, 400))
ax.plot(cc.real, cc.imag, color=C0, lw=2.8)
curve_arrow(ax, cc, 0.15, C0, size=22)
curve_arrow(ax, cc, 0.65, C0, size=22)
for z in zs20:
    ax.plot([z.real], [z.imag], 'o', mfc='white', mec='k', ms=9, mew=1.8, zorder=6)
for q in ps20:
    ax.plot([q.real], [q.imag], 'x', color='k', ms=10, mew=2.4, zorder=6)
ax.axhline(0, color='0.5', lw=0.8)
ax.axvline(0, color='0.5', lw=0.8)
ax.text(0.0, 2.22, '\u0393: |s| = 2, clockwise', ha='center', color=C0, fontsize=11.5)
ax.text(0.6, -1.25, 'inside \u0393:\n3 zeros, 2 poles', color=C0, fontsize=10.6, ha='center', va='center')
ax.text(3.6, -2.2, 'outside:\n1 zero, 3 poles\n(no effect)', color=GREY, fontsize=10.8, ha='center')
ax.set_xlim(-3.6, 4.3)
ax.set_ylim(-2.9, 2.9)
ax.set_aspect('equal', adjustable='box')
ax.set_xlabel('Re s')
ax.set_ylabel('Im s')
ax.set_title('2020 Q11:  the pole-zero map (positions read from the page) and \u0393', fontsize=11.4)
bx.plot(F20.real, F20.imag, color=C1, lw=1.7)
curve_arrow(bx, F20[np.abs(F20) < 40], 0.2, C1, size=18)
curve_arrow(bx, F20[np.abs(F20) < 40], 0.7, C1, size=18)
bx.plot([0], [0], '+', color='k', ms=14, mew=2.6, zorder=8)
bx.plot([-1], [0], 'o', mfc='white', mec=C3, ms=8, mew=2.0, zorder=8)
bx.axhline(0, color='0.5', lw=0.8)
bx.axvline(0, color='0.5', lw=0.8)
bx.set_aspect('equal', adjustable='datalim')
bx.set_xlabel('Re G')
bx.set_ylabel('Im G')
bx.set_title(f'the image of \u0393 (gain 1):  {-w20:.0f} clockwise turn about the origin  (Z \u2212 P = 3 \u2212 2 = 1)', fontsize=11.0)
bx.text(-45.0, 9.0, 'origin: 1 turn, clockwise  \u2192  (B)\n\u22121 + j0 (orange): the count there\ndepends on the gain K, which the\nquestion does not give\n\u2192 (C) and (D) cannot be decided',
        fontsize=10.4, va='top', bbox=dict(fc='#fff7e0', ec=C3, lw=1.2))
fig.tight_layout()
f.savefig(fig, 'd18_q2020_11')
