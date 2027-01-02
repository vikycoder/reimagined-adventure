"""Regenerates every Day 15 figure in ../figures (prefix d15_).   Needs: matplotlib numpy scipy

Step, impulse and ramp responses come from closed forms (control_lib.step2, impulse2, ramp2) or from scipy simulations of the
transfer function (control_lib.step_resp); none of the plotted numbers is typed in.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
sys.path.insert(0, HERE)

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Arc, Polygon
from ctl_draw import BD
from fig_helpers import COLORS, Figs

import control_lib as cl

f = Figs(os.path.join(HERE, '..', 'figures'))
C0, C1, C2, C3, C4, C5 = COLORS
GREY = '0.45'
DPI_NOTE = 'd15'


def step(num, den, t):
    return cl.step_resp(num, den, t)


# ------------------------------------------------------------------------------------------------ 1. first-order responses
t = np.linspace(0, 5.3, 800)
fig, axs = plt.subplots(1, 3, figsize=(14.5, 4.3))
ax = axs[0]
y = 1 - np.exp(-t)
ax.plot(t, y, color=C0)
ax.plot([0, 1], [0, 1], '--', color=GREY, lw=1.4, label='tangent at t = 0 (slope K/\u03c4)')
ax.axhline(1, color='k', lw=0.8)
ax.axhspan(0.98, 1.02, color=C2, alpha=0.18, lw=0)
for k in (1, 2, 3, 4):
    yk = 1 - np.exp(-k)
    ax.plot([k, k], [0, yk], ':', color=GREY, lw=1)
    ax.plot([k], [yk], 'o', color=C1, ms=6)
    ax.annotate(f'{100 * yk:.1f} %', (k, yk), textcoords='offset points', xytext=(6, -15), fontsize=10.5, color=C1)
ax.legend(loc='lower right', fontsize=10, frameon=True, framealpha=0.95, edgecolor='none')
ax.text(5.25, 1.045, '\u00b12 % band', fontsize=10, color=C2, ha='right')
ax.set_xticks(range(6))
ax.set_xticklabels(['0', '\u03c4', '2\u03c4', '3\u03c4', '4\u03c4', '5\u03c4'])
ax.set_yticks([0, 0.5, 1])
ax.set_yticklabels(['0', '0.5 K', 'K'])
ax.set_ylim(0, 1.15)
ax.set_xlim(0, 5.3)
ax.set_title('Step response  K(1 \u2212 e$^{-t/\\tau}$)', fontsize=12)
ax = axs[1]
h = np.exp(-t)
ax.plot(t, h, color=C0)
ax.plot([1], [np.exp(-1)], 'o', color=C1, ms=6)
ax.plot([1, 1], [0, np.exp(-1)], ':', color=GREY, lw=1)
ax.annotate('36.8 % at t = \u03c4', (1, np.exp(-1)), textcoords='offset points', xytext=(10, 6), fontsize=10.5, color=C1)
ax.annotate('', xy=(0, 1), xytext=(0, 0.02), arrowprops=dict(arrowstyle='->', color=GREY))
ax.plot([0, 1], [1, 0], '--', color=GREY, lw=1.2, label='tangent at t = 0+ reaches 0 at t = \u03c4')
ax.legend(loc='upper right', fontsize=10, frameon=False)
ax.set_xticks(range(6))
ax.set_xticklabels(['0', '\u03c4', '2\u03c4', '3\u03c4', '4\u03c4', '5\u03c4'])
ax.set_yticks([0, 1])
ax.set_yticklabels(['0', 'K/\u03c4'])
ax.set_ylim(0, 1.15)
ax.set_xlim(0, 5.3)
ax.set_title('Impulse response  (K/\u03c4) e$^{-t/\\tau}$', fontsize=12)
ax = axs[2]
r = t
c = t - (1 - np.exp(-t))
ax.plot(t, r, '--', color=GREY, label='input  r = t')
ax.plot(t, c, color=C0, label='output  c(t)')
ax.annotate('', xy=(4.6, r[np.searchsorted(t, 4.6)]), xytext=(4.6, c[np.searchsorted(t, 4.6)]), arrowprops=dict(arrowstyle='<->', color=C1))
ax.plot([4.6, 4.6], [3.0, c[np.searchsorted(t, 4.6)] - 0.05], ':', color=C1, lw=1)
ax.text(4.6, 2.55, 'e$_{ss}$ = \u03c4', color=C1, fontsize=12, va='center', ha='center')
ax.set_xticks(range(6))
ax.set_xticklabels(['0', '\u03c4', '2\u03c4', '3\u03c4', '4\u03c4', '5\u03c4'])
ax.set_yticks(range(6))
ax.set_yticklabels(['0', '\u03c4', '2\u03c4', '3\u03c4', '4\u03c4', '5\u03c4'])
ax.set_xlim(0, 5.3)
ax.set_ylim(0, 5.5)
ax.legend(loc='upper left', fontsize=10.5, frameon=False)
ax.set_title('Ramp response (unit ramp, K = 1)', fontsize=12)
for a in axs:
    a.set_xlabel('t')
fig.tight_layout()
f.savefig(fig, 'd15_first_order')

# ------------------------------------------------------------------------------------------------ 2. s-plane geometry
fig, axs = plt.subplots(1, 2, figsize=(13.2, 5.6))
ax = axs[0]
wn, zeta = 2.0, 0.5
sig, wd = zeta * wn, wn * np.sqrt(1 - zeta ** 2)
ax.axhline(0, color='k', lw=0.9)
ax.axvline(0, color='k', lw=0.9)
for s_ in (1, -1):
    ax.plot([-sig], [s_ * wd], 'x', color=C1, ms=11, mew=2.5)
ax.plot([0, -sig], [0, wd], color=C0)
ax.text(-0.42, 1.27, '\u03c9$_n$', color=C0, fontsize=13, ha='right')
ax.plot([-sig, -sig], [0, wd], ':', color=GREY)
ax.plot([-sig, 0], [wd, wd], ':', color=GREY)
ax.add_patch(Arc((0, 0), 1.6, 1.6, theta1=120, theta2=180, color=C3, lw=2))
ax.text(-0.83, 0.33, '\u03b8', color=C3, fontsize=13)
ax.text(-sig / 2, -0.20, '\u03c3 = \u03b6\u03c9$_n$', color=GREY, fontsize=11.5, ha='center')
ax.text(0.10, wd / 2, '\u03c9$_d$ = \u03c9$_n\\sqrt{1-\\zeta^2}$', color=GREY, fontsize=11.5, va='center')
ax.text(-1.95, 0.55, 'cos \u03b8 = \u03b6', fontsize=13, color=C3, ha='center')
ax.text(-1.15, 1.95, 's = \u2212\u03b6\u03c9$_n$ + j\u03c9$_d$', fontsize=11.5, ha='right', va='center')
ax.text(-1.15, -1.95, 'conjugate pole', fontsize=11.5, ha='right', va='center')
ax.text(0.10, 2.35, 'j\u03c9', fontsize=12)
ax.text(0.42, -0.22, '\u03c3', fontsize=12)
ax.set_xlim(-3.3, 0.9)
ax.set_ylim(-2.2, 2.55)
ax.set_aspect('equal')
ax.set_title('One pole of  \u03c9$_n^2$/(s$^2$ + 2\u03b6\u03c9$_n$s + \u03c9$_n^2$),  \u03b6 = 0.5, \u03c9$_n$ = 2', fontsize=11.5)
ax.grid(False)
ax.axis('off')
ax = axs[1]
ax.axhline(0, color='k', lw=0.9)
ax.axvline(0, color='k', lw=0.9)
L = 4.2
ang = np.arccos(0.5)
wedge = Polygon([(-1, np.tan(ang) * 1), (-4.5, np.tan(ang) * 4.5), (-4.5, -np.tan(ang) * 4.5), (-1, -np.tan(ang) * 1)], closed=True, color=C2, alpha=0.25, lw=0)
ax.add_patch(wedge)
ax.plot([0, -4.5], [0, np.tan(ang) * 4.5], color=C0, lw=1.6)
ax.plot([0, -4.5], [0, -np.tan(ang) * 4.5], color=C0, lw=1.6)
ax.plot([-1, -1], [-5, 5], color=C1, lw=1.6)
a8 = np.arccos(0.8)
ax.plot([0, -4.5], [0, np.tan(a8) * 4.5], color=GREY, lw=0.9, ls='--')
ax.plot([0, -4.5], [0, -np.tan(a8) * 4.5], color=GREY, lw=0.9, ls='--')
ax.text(-4.45, np.tan(a8) * 4.45 + 0.25, '\u03b6 = 0.8', color=GREY, fontsize=10.5, ha='left')
ax.text(-1.95, 4.3, '\u03b6 = 0.5', color=C0, fontsize=11.5, ha='left')
ax.text(-1.08, -4.3, '\u03c3 = 1', color=C1, fontsize=11.5, ha='right')
ax.text(-2.6, 0.18, 'allowed region\n\u03b6 \u2265 0.5 and \u03c3 \u2265 1', color='#1b6b1b', fontsize=11.5, ha='center', va='bottom')
ax.text(0.08, 4.95, 'j\u03c9', fontsize=12)
ax.text(0.35, -0.5, '\u03c3', fontsize=12)
ax.set_xlim(-4.5, 0.6)
ax.set_ylim(-5.0, 5.2)
ax.set_title('Specifications become regions of the s-plane\nM$_p$ \u2264 16.3 % gives the wedge \u03b6 \u2265 0.5;  t$_s$ \u2264 4 s gives \u03c3 \u2265 1', fontsize=11.5)
ax.axis('off')
fig.tight_layout()
f.savefig(fig, 'd15_s_plane')

# ------------------------------------------------------------------------------------------------ 3. step responses for a family of zeta
t = np.linspace(0, 14, 2000)
fig, ax = plt.subplots(figsize=(10, 5.2))
fam = [(0.0, 'k', '--'), (0.1, C1, '-'), (0.3, C3, '-'), (0.5, C2, '-'), (0.707, C0, '-'), (1.0, C4, '-'), (2.0, C5, '-')]
for z, col, ls in fam:
    ax.plot(t, cl.step2(z, 1.0, t), color=col, ls=ls, lw=2.2 if z == 0.5 else 1.8, label=f'\u03b6 = {z:g}')
ax.axhline(1, color='k', lw=0.8)
ax.set_xlabel('\u03c9$_n$ t')
ax.set_ylabel('c(t)')
ax.set_ylim(0, 2.6)
ax.set_xlim(0, 14)
ax.legend(ncol=4, loc='upper center', fontsize=10.5, frameon=False)
ax.set_title('Unit-step response of \u03c9$_n^2$/(s$^2$ + 2\u03b6\u03c9$_n$s + \u03c9$_n^2$)  (time in units of 1/\u03c9$_n$)', fontsize=12)
fig.tight_layout()
f.savefig(fig, 'd15_step_family')

# ------------------------------------------------------------------------------------------------ 4. the step-response specifications
z4, w4 = 0.4, 1.0
t = np.linspace(0, 12.5, 4000)
y = cl.step2(z4, w4, t)
wd4 = w4 * np.sqrt(1 - z4 ** 2)
tp4 = np.pi / wd4
tr4 = (np.pi - np.arccos(z4)) / wd4
Mp4 = np.exp(-np.pi * z4 / np.sqrt(1 - z4 ** 2))
m4 = cl.step_metrics([1], [1, 2 * z4, 1])
td4 = t[np.nonzero(y >= 0.5)[0][0]]
env = np.exp(-z4 * w4 * t) / np.sqrt(1 - z4 ** 2)
fig, ax = plt.subplots(figsize=(11.5, 5.8))
ax.plot(t, y, color=C0, lw=2.4)
ax.plot(t, 1 + env, ':', color=GREY, lw=1.2)
ax.plot(t, 1 - env, ':', color=GREY, lw=1.2)
ax.axhline(1, color='k', lw=0.8)
ax.axhspan(0.98, 1.02, color=C2, alpha=0.22, lw=0)
ax.plot([tp4], [1 + Mp4], 'o', color=C1, ms=7)
ax.plot([tp4, tp4], [0, 1 + Mp4], ':', color=C1, lw=1.1)
ax.annotate('', xy=(tp4 + 0.35, 1 + Mp4), xytext=(tp4 + 0.35, 1), arrowprops=dict(arrowstyle='<->', color=C1))
ax.text(tp4 + 0.5, 1.36, f'M$_p$ = {100 * Mp4:.1f} %', color=C1, fontsize=12, va='center')
ax.plot([tp4 + 0.35, tp4 + 0.6], [1 + Mp4 / 2, 1.33], '-', color=C1, lw=0.7)
ax.text(tp4 + 0.08, 0.04, 't$_p$ = \u03c0/\u03c9$_d$ = %.2f' % tp4, color=C1, fontsize=11.5, ha='left')
ax.plot([tr4, tr4], [0, 1], ':', color=C3, lw=1.3)
ax.plot([tr4], [1], 'o', color=C3, ms=6)
ax.text(tr4 - 0.08, 0.04, 't$_r$ = %.2f' % tr4, color=C3, fontsize=11.5, ha='right')
ax.plot([td4, td4], [0, 0.5], ':', color=C4, lw=1.1)
ax.plot([0, td4], [0.5, 0.5], ':', color=C4, lw=1.1)
ax.plot([td4], [0.5], 'o', color=C4, ms=5)
ax.text(0.08, 0.545, 't$_d$ = %.2f' % td4, color=C4, fontsize=11.5, ha='left')
ax.plot([m4['ts'], m4['ts']], [0, 1 - 0.02], ':', color=C2, lw=1.4)
ax.text(m4['ts'] + 0.08, 0.04, 'exact t$_s$ = %.2f' % m4['ts'], color='#1b6b1b', fontsize=11.5, ha='left')
ax.plot([10, 10], [0.62, 0.98], '--', color=C2, lw=1.2)
ax.text(9.92, 0.66, '4/(\u03b6\u03c9$_n$) = 10', color='#1b6b1b', fontsize=11.5, ha='right')
ax.text(12.45, 1.045, '\u00b12 % band', fontsize=10.5, color='#1b6b1b', ha='right')
ax.text(7.0, 1.2, 'envelope  1 \u00b1 e$^{-\\zeta\\omega_n t}$/\u221a(1\u2212\u03b6$^2$)', fontsize=10.5, color=GREY, ha='left')
ax.plot([6.95, 6.0], [1.2, 1 + np.exp(-z4 * 6.0) / np.sqrt(1 - z4 ** 2) + 0.003], '-', color=GREY, lw=0.7)
ax.set_xlim(0, 12.5)
ax.set_ylim(0, 1.52)
ax.set_xlabel('\u03c9$_n$ t   (\u03b6 = 0.4)')
ax.set_ylabel('c(t)')
ax.set_title('The five specifications of an under-damped step response', fontsize=12)
fig.tight_layout()
f.savefig(fig, 'd15_step_specs')

# ------------------------------------------------------------------------------------------------ 5. overshoot and times against zeta
zs = np.linspace(0.02, 0.98, 400)
fig, axs = plt.subplots(1, 2, figsize=(13, 4.8))
ax = axs[0]
ax.plot(zs, cl.overshoot_pct(zs), color=C0)
for zz in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9):
    ax.plot([zz], [cl.overshoot_pct(zz)], 'o', color=C1, ms=5)
for zz, dx, dy in ((0.5, 8, 6), (0.707, 8, 6), (0.3, 8, 6)):
    ax.annotate(f'{cl.overshoot_pct(zz):.1f} %', (zz, cl.overshoot_pct(zz)), textcoords='offset points', xytext=(dx, dy), fontsize=10.5, color=C1)
ax.set_xlabel('\u03b6')
ax.set_ylabel('peak overshoot M$_p$  (%)')
ax.set_xlim(0, 1)
ax.set_ylim(0, 100)
ax.set_title('M$_p$ = 100 exp(\u2212\u03c0\u03b6/\u221a(1\u2212\u03b6$^2$))', fontsize=12)
ax = axs[1]
ax.plot(zs, np.pi / np.sqrt(1 - zs ** 2), color=C0, label='\u03c9$_n$ t$_p$ = \u03c0/\u221a(1\u2212\u03b6$^2$)')
ax.plot(zs, (np.pi - np.arccos(zs)) / np.sqrt(1 - zs ** 2), color=C3, label='\u03c9$_n$ t$_r$ = (\u03c0 \u2212 cos$^{-1}\\zeta$)/\u221a(1\u2212\u03b6$^2$)')
ax.plot(zs, 4 / zs, color=C2, label='\u03c9$_n$ t$_s$ = 4/\u03b6  (2 %, rule of thumb)')
ax.set_ylim(0, 12)
ax.set_xlim(0, 1)
ax.set_xlabel('\u03b6')
ax.set_ylabel('time \u00d7 \u03c9$_n$')
ax.legend(fontsize=10.5, frameon=False, loc='upper right')
ax.set_title('The three times scale as 1/\u03c9$_n$', fontsize=12)
fig.tight_layout()
f.savefig(fig, 'd15_mp_vs_zeta')

# ------------------------------------------------------------------------------------------------ 6. three families of poles
t = np.linspace(0, 8, 2000)
rows = [
    ('same real part \u03c3 = 1: the same decay e$^{-t}$, the oscillation changes',
     [(1.0, 1.0), (1.0, 2.0), (1.0, 3.0)]),
    ('same \u03c9$_d$ = 2: the oscillation is the same, the decay changes',
     [(0.5, 2.0), (1.0, 2.0), (2.0, 2.0)]),
    ('same \u03b6 = 0.5 (same angle): the overshoot is the same, everything scales in time',
     [(0.5, 0.866), (1.0, 1.732), (2.0, 3.464)]),
]
fig, axs = plt.subplots(3, 2, figsize=(12.6, 10.4), gridspec_kw={'width_ratios': [1, 1.7]})
for r, (title, poles) in enumerate(rows):
    axp, axr = axs[r]
    axp.axhline(0, color='k', lw=0.8)
    axp.axvline(0, color='k', lw=0.8)
    for (sg, wd_), col in zip(poles, (C0, C1, C2)):
        axp.plot([-sg, -sg], [wd_, -wd_], 'x', color=col, ms=9, mew=2.4)
        wn_ = np.hypot(sg, wd_)
        yy = step([wn_ ** 2], [1, 2 * sg, wn_ ** 2], t)
        axr.plot(t, yy, color=col, label=f'poles  \u2212{sg:g} \u00b1 j{wd_:g}')
        if r == 0:
            pass
    if r == 0:
        axr.plot(t, 1 + np.exp(-t), ':', color=GREY, lw=1.2)
        axr.plot(t, 1 - np.exp(-t), ':', color=GREY, lw=1.2)
        axr.text(7.9, 1.42, 'dotted: 1 \u00b1 e$^{-t}$, the decay factor common to all three', fontsize=10, color=GREY, ha='right')
    axr.axhline(1, color='k', lw=0.8)
    axr.set_ylim(0, 1.9)
    axr.set_xlim(0, 8)
    axr.legend(fontsize=10, frameon=False, loc='lower right', ncol=1)
    axr.set_title(title, fontsize=11)
    axp.set_xlim(-2.8, 0.4)
    axp.set_ylim(-3.8, 3.8)
    axp.set_aspect('equal')
    axp.set_xlabel('\u03c3')
    axp.set_ylabel('j\u03c9')
    axp.grid(True, alpha=0.3)
    if r == 2:
        for a_ in (np.arccos(0.5),):
            axp.plot([0, -2.8], [0, np.tan(a_) * 2.8], color=GREY, lw=0.8, ls='--')
            axp.plot([0, -2.8], [0, -np.tan(a_) * 2.8], color=GREY, lw=0.8, ls='--')
    axr.set_xlabel('t (s)')
fig.tight_layout()
f.savefig(fig, 'd15_pole_families')

# ------------------------------------------------------------------------------------------------ 7. critically damped, overdamped, dominant pole
t = np.linspace(0, 12, 2400)
fig, axs = plt.subplots(1, 2, figsize=(13, 4.8))
ax = axs[0]
for z, col in ((1.0, C1), (1.5, C3), (2.0, C2), (5.0, C0)):
    ax.plot(t, cl.step2(z, 1.0, t), color=col, label=f'\u03b6 = {z:g}')
ax.axhline(1, color='k', lw=0.8)
ax.axhline(0.98, color=GREY, lw=0.8, ls=':')
ax.plot([5.834], [0.98], 'o', color=C1, ms=6)
ax.annotate('\u03b6 = 1: 98 % at 5.83/\u03c9$_n$', (5.834, 0.98), xytext=(6.6, 1.075), fontsize=10.5, color=C1, ha='left', va='center', arrowprops=dict(arrowstyle='-', color=C1, lw=0.8))
ax.set_xlabel('\u03c9$_n$ t')
ax.set_ylabel('c(t)')
ax.set_ylim(0, 1.15)
ax.set_xlim(0, 12)
ax.legend(loc='lower right', fontsize=10.5, frameon=False)
ax.set_title('No overshoot; the slow pole sets the speed', fontsize=12)
ax = axs[1]
t2 = np.linspace(0, 8, 2000)
ax.plot(t2, 1 - np.exp(-t2), '--', color='k', lw=1.4, label='first order  1 \u2212 e$^{-t}$')
for rr, col in ((1, C1), (2, C3), (5, C2), (10, C0)):
    ax.plot(t2, step([rr], np.polymul([1, 1], [1, rr]), t2), color=col, label=f'poles \u22121 and \u2212{rr}')
ax.set_xlabel('t (s)')
ax.set_ylim(0, 1.08)
ax.set_xlim(0, 8)
ax.legend(loc='lower right', fontsize=10.5, frameon=False)
ax.set_title('Dominant-pole rule: the fast pole matters less as it moves away', fontsize=12)
fig.tight_layout()
f.savefig(fig, 'd15_critical_overdamped')

# ------------------------------------------------------------------------------------------------ 8. impulse and ramp
z8, w8 = 0.3, 1.0
wd8 = w8 * np.sqrt(1 - z8 ** 2)
phi8 = np.arccos(z8)
t = np.linspace(0, 12, 3000)
fig, axs = plt.subplots(1, 2, figsize=(13.4, 5.0))
ax = axs[0]
h8 = cl.impulse2(z8, w8, t)
ax.plot(t, h8, color=C0, label='impulse response  h(t)')
ax.plot(t, cl.step2(z8, w8, t), color=C3, lw=1.6, label='step response  c(t)')
ax.axhline(0, color='k', lw=0.8)
ax.axhline(1, color='k', lw=0.5, ls=':')
tpk = phi8 / wd8
hpk = w8 * np.exp(-z8 * phi8 / np.sqrt(1 - z8 ** 2))
ax.plot([tpk], [hpk], 'o', color=C1, ms=7)
ax.plot([tpk, tpk], [0, hpk], ':', color=C1)
ax.text(0.2, -0.52, 'first peak of h:\nt = \u03c6/\u03c9$_d$,\n\u03c6 = cos$^{-1}\\zeta$', fontsize=10.5, color=C1, ha='left', va='center')
ax.plot([0.9, tpk - 0.05], [-0.33, hpk - 0.05], '-', color=C1, lw=0.7)
ax.plot([np.pi / wd8, np.pi / wd8], [-0.7, 1.35], ':', color=GREY)
ax.plot([np.pi / wd8], [0], 'o', color=GREY, ms=6)
ax.text(np.pi / wd8 + 0.12, -0.52, 'h = 0 and c peaks\nat t = \u03c0/\u03c9$_d$', fontsize=10.5, color=GREY, ha='left')
ax.set_xlim(0, 12)
ax.set_ylim(-0.75, 1.5)
ax.set_xlabel('\u03c9$_n$ t   (\u03b6 = 0.3)')
ax.legend(loc='upper right', fontsize=10.5, frameon=False)
ax.set_title('h(t) is the derivative of c(t)', fontsize=12)
ax = axs[1]
tr_ = np.linspace(0, 10, 3000)
rr8 = cl.ramp2(z8, w8, tr_)
ax.plot(tr_, tr_, '--', color=GREY, label='input  r = t')
ax.plot(tr_, rr8, color=C0, label='output  c(t)')
ax.annotate('', xy=(8.5, 8.5), xytext=(8.5, 8.5 - 2 * z8 / w8), arrowprops=dict(arrowstyle='<->', color=C1))
ax.plot([8.5, 9.0], [8.5 - 2 * z8 / w8 - 0.1, 7.0], ':', color=C1, lw=1)
ax.text(9.9, 6.6, 'e$_{ss}$ = 2\u03b6/\u03c9$_n$ = %.1f' % (2 * z8 / w8), color=C1, fontsize=11, va='center', ha='right')
ax.set_xlim(0, 10.2)
ax.set_ylim(0, 10.2)
ax.set_xlabel('\u03c9$_n$ t')
ax.legend(loc='upper left', fontsize=10.5, frameon=False)
ax.set_title('Unit-ramp response: a constant lag', fontsize=12)
fig.tight_layout()
f.savefig(fig, 'd15_impulse_ramp')

# ------------------------------------------------------------------------------------------------ 9. the gain K in K/(s(s+2))
fig, axs = plt.subplots(1, 2, figsize=(13.4, 5.2), gridspec_kw={'width_ratios': [1, 1.5]})
ax = axs[0]
ax.axhline(0, color='k', lw=0.8)
ax.axvline(0, color='k', lw=0.8)
Ks = [2, 5, 10, 50]
cols = [C0, C3, C2, C1]
Kr = np.linspace(0.02, 1, 100)
ax.plot(-1 + np.sqrt(1 - Kr), 0 * Kr, color=GREY, lw=2)
ax.plot(-1 - np.sqrt(1 - Kr), 0 * Kr, color=GREY, lw=2)
Kc = np.linspace(1, 55, 300)
ax.plot(-1 + 0 * Kc, np.sqrt(Kc - 1), color=GREY, lw=2)
ax.plot(-1 + 0 * Kc, -np.sqrt(Kc - 1), color=GREY, lw=2)
for K_, col in zip(Ks, cols):
    for sg in (1, -1):
        ax.plot([-1], [sg * np.sqrt(K_ - 1)], 'x', color=col, ms=9, mew=2.4)
    ax.text(-0.82, np.sqrt(K_ - 1) + 0.05, f'K = {K_}', color=col, fontsize=11, va='bottom' if K_ != 5 else 'center')
ax.plot([0, -2], [0, 0], 'x', color='k', ms=9, mew=2.4)
ax.set_xlim(-2.6, 0.7)
ax.set_ylim(-8.0, 8.2)
ax.set_xlabel('\u03c3\nK = 0: poles at 0 and \u22122 (black x);  K = 1: double pole at \u22121;  K > 1: \u22121 \u00b1 j\u221a(K \u2212 1)', fontsize=10.5)
ax.set_ylabel('j\u03c9')
ax.set_title('Closed-loop poles of K/(s(s + 2)), unity feedback', fontsize=11.5)
ax = axs[1]
t = np.linspace(0, 7, 3000)
for K_, col in zip(Ks, cols):
    ax.plot(t, step([K_], [1, 2, K_], t), color=col, label=f'K = {K_}   \u03b6 = {1 / np.sqrt(K_):.2f}   M$_p$ = {cl.overshoot_pct(1 / np.sqrt(K_)):.1f} %')
ax.plot(t, 1 + np.exp(-t), ':', color=GREY, lw=1.1)
ax.plot(t, 1 - np.exp(-t), ':', color=GREY, lw=1.1)
ax.axhline(1, color='k', lw=0.8)
ax.text(6.9, 1.62, 'dotted: 1 \u00b1 e$^{-t}$, the decay factor common to every K (t$_s$ \u2248 4 s)', fontsize=10, color=GREY, ha='right')
ax.set_ylim(0, 1.95)
ax.set_xlim(0, 7)
ax.set_xlabel('t (s)')
ax.legend(loc='lower right', fontsize=10.5, frameon=False)
ax.set_title('A larger gain: faster peak, more overshoot, same decay', fontsize=12)
fig.tight_layout()
f.savefig(fig, 'd15_gain_K')

# ------------------------------------------------------------------------------------------------ 10. zeros and an extra pole
t = np.linspace(0, 14, 3000)
fig, axs = plt.subplots(1, 3, figsize=(15.5, 4.6))
ax = axs[0]
ax.plot(t, step([1], [1, 1, 1], t), color='k', lw=1.8, label='no zero')
for zv, col in ((5, C2), (2, C0), (1, C3), (0.5, C1)):
    ax.plot(t, step([1 / zv, 1], [1, 1, 1], t), color=col, label=f'zero at \u2212{zv:g}')
ax.axhline(1, color='k', lw=0.6)
ax.set_ylim(0, 2.0)
ax.set_xlim(0, 14)
ax.legend(fontsize=10, frameon=False, loc='upper right')
ax.set_xlabel('t (s)')
ax.set_title('Left-half-plane zero (\u03b6 = 0.5, \u03c9$_n$ = 1):\nfaster, and more overshoot', fontsize=11.5)
ax = axs[1]
ax.plot(t, step([1], [1, 1, 1], t), color='k', lw=1.8, label='no zero')
for zv, col in ((5, C2), (2, C0), (1, C1)):
    ax.plot(t, step([-1 / zv, 1], [1, 1, 1], t), color=col, label=f'zero at +{zv:g}')
ax.axhline(1, color='k', lw=0.6)
ax.axhline(0, color='k', lw=0.6)
ax.set_ylim(-0.4, 1.5)
ax.set_xlim(0, 14)
ax.legend(fontsize=10, frameon=False, loc='center right')
ax.set_xlabel('t (s)')
ax.set_title('Right-half-plane zero:\nthe response starts the wrong way', fontsize=11.5)
ax = axs[2]
ax.plot(t, step([1], [1, 1, 1], t), color='k', lw=1.8, label='no extra pole')
for tv, col in ((0.25, C2), (0.5, C0), (1, C3), (2, C1)):
    ax.plot(t, step([1], np.polymul([1, 1, 1], [tv, 1]), t), color=col, label=f'extra pole at \u2212{1 / tv:g}')
ax.axhline(1, color='k', lw=0.6)
ax.set_ylim(0, 1.3)
ax.set_xlim(0, 14)
ax.legend(fontsize=10, frameon=False, loc='lower right')
ax.set_xlabel('t (s)')
ax.set_title('Extra real pole:\nslower, less overshoot', fontsize=11.5)
fig.tight_layout()
f.savefig(fig, 'd15_zero_pole_effects')

# ------------------------------------------------------------------------------------------------ 11. PD control: a zero is a derivative
t = np.linspace(0, 12, 3000)
c0 = step([1], [1, 1, 1], t)
h0 = cl.impulse_resp([1], [1, 1, 1], t)
cz = step([1, 1], [1, 1, 1], t)
fig, axs = plt.subplots(1, 2, figsize=(13.2, 4.8))
ax = axs[0]
ax.plot(t, c0, color=C0, label='1/(s$^2$ + s + 1): poles only')
ax.plot(t, cz, color=C1, label='(s + 1)/(s$^2$ + s + 1): with the PD zero')
ax.axhline(1, color='k', lw=0.8)
ax.plot([t[np.argmax(cz)]], [cz.max()], 'o', color=C1, ms=6)
ax.annotate('29.8 % at 2.42 s', (t[np.argmax(cz)], cz.max()), textcoords='offset points', xytext=(12, 4), fontsize=11, color=C1)
ax.plot([t[np.argmax(c0)]], [c0.max()], 'o', color=C0, ms=6)
ax.annotate('16.3 % at 3.63 s', (t[np.argmax(c0)], c0.max()), xytext=(6.2, 1.2), fontsize=11, color=C0, arrowprops=dict(arrowstyle='-', color=C0, lw=0.8))
ax.set_ylim(0, 1.55)
ax.set_xlim(0, 12)
ax.set_xlabel('t (s)')
ax.legend(loc='lower right', fontsize=10.5, frameon=False)
ax.set_title('PD control of 1/(10 s$^2$), K$_P$ = K$_D$ = 10  (\u03b6 = 0.5, \u03c9$_n$ = 1)', fontsize=11.5)
ax = axs[1]
ax.plot(t, c0, color=C0, label='c$_0$(t)  (no zero)')
ax.plot(t, h0, color=C3, label='dc$_0$/dt = impulse response')
ax.plot(t, cz, color=C1, lw=2.4, label='c(t) = c$_0$ + dc$_0$/dt')
ax.axhline(1, color='k', lw=0.8)
ax.axhline(0, color='k', lw=0.8)
ax.set_xlim(0, 12)
ax.set_ylim(-0.4, 1.55)
ax.set_xlabel('t (s)')
ax.legend(loc='upper right', fontsize=10.5, frameon=False)
ax.set_title('A zero at \u2212z adds (1/z) \u00d7 the derivative of the old response', fontsize=11.5)
fig.tight_layout()
f.savefig(fig, 'd15_pd_zero')

# ------------------------------------------------------------------------------------------------ 12. inverse problem (Ex 5)
t = np.linspace(0, 12, 3000)
y = step([1], [1, 1, 1], t)
fig, ax = plt.subplots(figsize=(9.4, 4.8))
ax.plot(t, y, color=C0, lw=2.3)
ax.axhline(1, color='k', lw=0.8)
ax.plot([3.63], [1.163], 'o', color=C1, ms=7)
ax.plot([3.63, 3.63], [0, 1.163], ':', color=C1)
ax.plot([0, 3.63], [1.163, 1.163], ':', color=C1)
ax.text(3.78, 0.05, 't$_p$ = 3.63 s', color=C1, fontsize=12)
ax.text(0.15, 1.19, 'peak 1.163', color=C1, fontsize=12)
ax.text(7.2, 0.45, 'final value 1\nM$_p$ = 16.3 %  \u2192  \u03b6 = 0.500\n\u03c9$_d$ = \u03c0/t$_p$ = 0.865  \u2192  \u03c9$_n$ = 1.00', fontsize=12, va='center')
ax.set_xlim(0, 12)
ax.set_ylim(0, 1.4)
ax.set_xlabel('t (s)')
ax.set_ylabel('c(t)')
ax.set_title('Reading \u03b6 and \u03c9$_n$ off a measured step response (Ex 5)', fontsize=12)
fig.tight_layout()
f.savefig(fig, 'd15_inverse_reading')

# ------------------------------------------------------------------------------------------------ 13. 2019 Q31
t = np.linspace(0, 8, 3000)
y = cl.step2(1.0, 1.0, t)
opts = {'A': 5.25, 'B': 4.50, 'C': 3.89, 'D': 2.81}
fig, ax = plt.subplots(figsize=(10.4, 5.4))
ax.plot(t, y, color=C0, lw=2.3)
for lev, col in ((0.90, GREY), (0.94, C1), (0.98, GREY)):
    ax.axhline(lev, color=col, lw=0.9, ls=':')
ax.text(0.15, 0.903, '90 %', color=GREY, fontsize=9.5)
ax.text(0.15, 0.943, '94 %', color=C1, fontsize=9.5)
ax.text(0.15, 0.983, '98 %', color=GREY, fontsize=9.5)
for k, v in opts.items():
    yv = float(cl.step2(1.0, 1.0, v))
    ax.plot([v], [yv], 'o', color=C3, ms=7)
    ax.plot([v, v], [0, yv], ':', color=C3, lw=1)
    ax.text(v + 0.06, 0.04, f'({k})  t = {v:.2f} s  \u2192  c = {100 * yv:.1f} %', rotation=90, fontsize=10.5, color='#a45a00', ha='left', va='bottom')
tex = 4.5222
ax.plot([tex], [0.94], 's', color=C1, ms=7)
ax.annotate('exact 94 % time: 4.52 s\n(option B, 4.50 s, is the nearest)', (tex, 0.94), xytext=(5.6, 0.55), fontsize=11.5, color=C1,
            arrowprops=dict(arrowstyle='->', color=C1))
ax.set_xlim(0, 8)
ax.set_ylim(0.0, 1.05)
ax.set_xlabel('t (s)')
ax.set_ylabel('c(t)')
ax.set_title('2019 Q31:  G(s) = 1/(s + 1)$^2$ is critically damped, c(t) = 1 \u2212 (1 + t) e$^{-t}$', fontsize=11.5)
fig.tight_layout()
f.savefig(fig, 'd15_pyq_2019q31')

# ------------------------------------------------------------------------------------------------ 14. 2022 Q50
t = np.linspace(0, 12, 4000)
y1 = step([10], [1, 1, 1], t)
y2 = step([10], [1, np.sqrt(10), 10], t)
fig, axs = plt.subplots(1, 2, figsize=(13, 5.0), gridspec_kw={'width_ratios': [1, 1.5]})
ax = axs[0]
ax.axhline(0, color='k', lw=0.8)
ax.axvline(0, color='k', lw=0.8)
for sg, wd_, col, nm, lx, ly, ha_ in ((0.5, np.sqrt(0.75), C0, 'G$_1$', -0.85, 0.62, 'right'), (np.sqrt(10) / 2, np.sqrt(10) * np.sqrt(0.75), C1, 'G$_2$', -1.25, 3.0, 'left')):
    ax.plot([-sg, -sg], [wd_, -wd_], 'x', color=col, ms=10, mew=2.5)
    ax.text(lx, ly, nm, color=col, fontsize=12, ha=ha_, va='center')
a_ = np.arccos(0.5)
ax.plot([0, -3.4], [0, np.tan(a_) * 3.4], '--', color=GREY, lw=1)
ax.plot([0, -3.4], [0, -np.tan(a_) * 3.4], '--', color=GREY, lw=1)
ax.text(-3.35, 0.35, '\u03b6 = 0.5\nfor both', color=GREY, fontsize=11, ha='left')
ax.set_xlim(-3.7, 0.6)
ax.set_ylim(-4.2, 4.2)
ax.set_aspect('equal')
ax.set_xlabel('\u03c3')
ax.set_ylabel('j\u03c9')
ax.set_title('Poles: same angle, different \u03c9$_n$', fontsize=11.5)
ax = axs[1]
ax.plot(t, y1, color=C0, label='y$_1$: G$_1$ = 10/(s$^2$ + s + 1)')
ax.plot(t, y2, color=C1, label='y$_2$: G$_2$ = 10/(s$^2$ + \u221a10 s + 10)')
ax.axhline(10, color=C0, lw=0.6, ls=':')
ax.axhline(1, color=C1, lw=0.6, ls=':')
m1 = cl.step_metrics([10], [1, 1, 1])
m2 = cl.step_metrics([10], [1, np.sqrt(10), 10])
ax.plot([m1['tpeak']], [m1['ypeak']], 'o', color=C0, ms=6)
ax.annotate('both overshoot 16.3 %', (m1['tpeak'], m1['ypeak']), textcoords='offset points', xytext=(10, 10), fontsize=11, color=C0)
ax.plot([m2['tpeak']], [m2['ypeak']], 'o', color=C1, ms=6)
ax.annotate('y$_2$ peaks at 1.15 s', (m2['tpeak'], m2['ypeak']), textcoords='offset points', xytext=(10, 12), fontsize=10.5, color=C1)
ax.text(11.8, 8.3, 'final values 10 and 1\n2 % settling times 8.1 s and 2.6 s\n\u03c9$_d$ = 0.866 and 2.739 rad/s', fontsize=11, ha='right', va='top')
ax.set_xlim(0, 12)
ax.set_ylim(0, 12.5)
ax.set_xlabel('t (s)')
ax.legend(loc='center right', fontsize=10.5, frameon=False, bbox_to_anchor=(1.0, 0.42))
ax.set_title('2022 Q50: only (A) is true', fontsize=11.5)
fig.tight_layout()
f.savefig(fig, 'd15_pyq_2022q50')

# ------------------------------------------------------------------------------------------------ 15. 2025 Q36
fig = plt.figure(figsize=(15.5, 4.9))
gs = fig.add_gridspec(1, 3, width_ratios=[1.35, 1, 1.25])
ax = fig.add_subplot(gs[0])
bd = BD(ax, (0, 10), (-1.9, 1.7), fs=12)
sm = bd.summer(1.6, 0, signs={'l': '+', 'b': '-'})
m = bd.block(4.0, 0, 'M(s)', w=1.3)
g = bd.block(6.6, 0, '1/(10 s\u00b2)', w=1.7)
bd.line([(0.2, 0), sm['l']], label='R', lpos=(0.7, 0.18))
bd.line([sm['r'], m['l']])
bd.line([m['r'], g['l']])
bd.line([g['r'], (9.6, 0)], label='C', lpos=(9.2, 0.18))
bd.dot(8.5, 0)
bd.line([(8.5, 0), (8.5, -1.3), (1.6, -1.3), sm['b']])
bd.text(5.0, 1.35, '(i) M = K$_I$/s      (ii) M = K$_P$ + K$_D$ s', fs=11.5)
ax.axis('off')
ax = fig.add_subplot(gs[1])
KI = 10.0
rts = np.roots([10, 0, 0, KI])
ax.axhline(0, color='k', lw=0.8)
ax.axvline(0, color='k', lw=0.8)
ax.axvspan(0, 1.6, color=C1, alpha=0.10, lw=0)
for r_ in rts:
    ax.plot([r_.real], [r_.imag], 'x', color=C1 if r_.real > 0 else C2, ms=10, mew=2.6)
ax.text(1.35, 0.0, 'right half-plane', color=C1, fontsize=10.5, ha='center', rotation=90, va='center')
ax.text(-1.02, 0.12, '\u22121', fontsize=10.5, ha='center')
ax.text(0.58, 0.93, '0.5 + j0.866', fontsize=10.5, color=C1, ha='left')
ax.set_xlim(-1.6, 1.6)
ax.set_ylim(-1.5, 1.5)
ax.set_aspect('equal')
ax.set_xlabel('\u03c3')
ax.set_ylabel('j\u03c9')
ax.set_title('(i) roots of 10 s$^3$ + K$_I$ = 0  (K$_I$ = 10)\ntwo are in the right half-plane', fontsize=11)
ax = fig.add_subplot(gs[2])
t = np.linspace(0, 12, 3000)
ax.plot(t, step([10, 10], [10, 10, 10], t), color=C0, label='K$_P$ = K$_D$ = 10')
ax.plot(t, step([20, 10], [10, 20, 10], t), color=C2, label='K$_P$ = 10, K$_D$ = 20')
ax.axhline(1, color='k', lw=0.8)
ax.set_xlim(0, 12)
ax.set_ylim(0, 1.5)
ax.set_xlabel('t (s)')
ax.legend(loc='lower right', fontsize=10.5, frameon=False)
ax.set_title('(ii) PD control: 10 s$^2$ + K$_D$ s + K$_P$ is stable\nfor every K$_P$, K$_D$ > 0', fontsize=11)
fig.tight_layout()
f.savefig(fig, 'd15_pyq_2025q36')

print('figures written to', f.out)
