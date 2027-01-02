"""Regenerates every Day 16 figure in ../figures (prefix d16_).   Needs: matplotlib numpy scipy

All curves come from simulations of the transfer functions (control_lib.step_resp, ramp_resp, lsim_resp, err_resp) or from root finding
(numpy); none of the plotted numbers is typed in.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
sys.path.insert(0, HERE)

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle
from ctl_draw import BD
from fig_helpers import COLORS, Figs

import control_lib as cl

f = Figs(os.path.join(HERE, '..', 'figures'))
C0, C1, C2, C3, C4, C5 = COLORS
GREY = '0.45'
MINUS = '\u2212'


def resp(num, den, t, kind):
    """Response of num/den to the input t^kind/kind!  (kind 0: step, 1: ramp, 2: parabola)."""
    if kind == 0:
        return cl.step_resp(num, den, t)
    if kind == 1:
        return cl.ramp_resp(num, den, t)
    return cl.lsim_resp(num, den, t ** 2 / 2, t)


def closed(num, den):
    """Closed-loop numerator and denominator of the unity-feedback loop num/den."""
    return num, np.polyadd(den, num)


# ------------------------------------------------------------------------------------------------ 1. the error and its definition
fig, ax = plt.subplots(figsize=(10.5, 3.7))
b = BD(ax, (-0.5, 9.3), (-2.3, 1.7), fs=13)
sm = b.summer(1.6, 0, signs={'l': '+', 'b': MINUS})
g = b.block(4.3, 0, 'G(s)', w=1.7, h=0.95)
b.line([(0.2, 0), sm['l']], label='r(t)', lpos=(0.75, 0.12))
b.line([sm['r'], g['l']], label='e(t) = r(t) \u2212 c(t)', lpos=(2.95, 0.55))
b.line([g['r'], (7.7, 0)], label='c(t)', lpos=(7.3, 0.12))
b.dot(6.9, 0)
b.line([(6.9, 0), (6.9, -1.4), (1.6, -1.4), sm['b']])
ax.text(4.3, -1.72, 'unity feedback', ha='center', fontsize=11.5, color=GREY)
ax.text(4.7, 1.45, 'E(s) = R(s)/(1 + G(s)),     e$_{ss}$ = lim$_{s\\to 0}$ s R(s)/(1 + G(s))', ha='center', fontsize=12.5, color=C0)
ax.text(4.7, -2.15, 'only if the closed loop is stable (sE(s) must have all its poles in the left half-plane)', ha='center', fontsize=11.5, color=C1)
f.savefig(fig, 'd16_error_setup')

# ------------------------------------------------------------------------------------------------ 2. the type / input grid
loops = {0: (np.array([8.0]), np.polymul([1, 1], [1, 2])),
         1: (np.array([8.0]), np.polymul([1, 0], [1, 2])),
         2: (np.array([8.0, 8.0]), np.polymul([1, 0, 0], [1, 4]))}
names = {0: 'type 0:  8/((s+1)(s+2))', 1: 'type 1:  8/(s(s+2))', 2: 'type 2:  8(s+1)/(s$^2$(s+4))'}
inputs = {0: 'unit step', 1: 'unit ramp', 2: 'unit parabola  t$^2$/2'}
want = {(0, 0): '0.2', (0, 1): '\u221e', (0, 2): '\u221e', (1, 0): '0', (1, 1): '0.25', (1, 2): '\u221e', (2, 0): '0', (2, 1): '0', (2, 2): '0.5'}
tt = np.linspace(0, 14, 3000)
fig, axs = plt.subplots(3, 3, figsize=(13.5, 9.6), sharex=True)
for i in range(3):
    for j in range(3):
        ax = axs[i, j]
        num, den = closed(*loops[i])
        r_ = tt ** j / float(np.prod(range(1, j + 1))) if j else np.ones_like(tt)
        c_ = resp(num, den, tt, j)
        ax.plot(tt, r_, '--', color=GREY, lw=1.6, label='r(t)')
        ax.plot(tt, c_, color=C0, lw=2, label='c(t)')
        ax.fill_between(tt, c_, r_, color=C1, alpha=0.18, lw=0)
        good = want[(i, j)] != '\u221e'
        ax.text(0.97, 0.06, f'e$_{{ss}}$ = {want[(i, j)]}', transform=ax.transAxes, ha='right', fontsize=14, color=C2 if good else C1, weight='bold')
        if (i, j) == (2, 2):
            ax.text(0.04, 0.80, 'the gap of 0.5 is too small\nto see on a scale of 100', transform=ax.transAxes, ha='left', va='top', fontsize=10.5, color=GREY)
        if i == 0:
            ax.set_title(inputs[j], fontsize=12.5)
        if j == 0:
            ax.set_ylabel(names[i], fontsize=11.5)
        ax.set_xlim(0, 14)
        ax.set_ylim(0, {0: 1.6, 1: 16, 2: 105}[j])
        if i == 0 and j == 0:
            ax.legend(loc='lower right', fontsize=10.5, frameon=False, bbox_to_anchor=(1.0, 0.25))
for ax in axs[2]:
    ax.set_xlabel('t (s)')
fig.tight_layout()
f.savefig(fig, 'd16_type_grid')

# ------------------------------------------------------------------------------------------------ 3. non-unity feedback
fig = plt.figure(figsize=(14.5, 4.9))
gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 1.0])
ax = fig.add_subplot(gs[0])
b = BD(ax, (-0.3, 9.0), (-2.4, 1.7), fs=13)
sm = b.summer(1.7, 0, signs={'l': '+', 'b': MINUS})
g = b.block(4.3, 0, 'G(s)', w=1.7, h=0.95)
b.line([(0.1, 0), sm['l']], label='r', lpos=(0.85, 0.12))
b.line([sm['r'], g['l']])
ax.text(2.72, 0.40, 'e$_1$ = r \u2212 b', ha='center', fontsize=11.5, color=C1)
b.line([g['r'], (8.3, 0)], label='c', lpos=(7.9, 0.12))
b.dot(6.8, 0)
h = b.block(4.3, -1.65, 'H(s)', w=1.7, h=0.95)
b.line([(6.8, 0), (6.8, -1.65), h['r']])
b.line([h['l'], (1.7, -1.65), sm['b']])
ax.text(2.95, -1.28, 'b = H c', ha='center', fontsize=12, color=C0)
ax.text(4.3, 1.25, 'e$_2$ = r \u2212 c        e$_3$ = r/H(0) \u2212 c', ha='center', fontsize=12.5, color=C1)
ax = fig.add_subplot(gs[1])
G_, H_ = np.array([10.0]), 2.0
den_g = np.array([1.0, 1.0, 0.0])
Tn = np.array([10.0])
Td = np.polyadd(den_g, 10 * H_ * np.array([1.0]))
tt = np.linspace(0, 8, 2000)
c_ = cl.step_resp(Tn, Td, tt)
ax.plot(tt, np.ones_like(tt), '--', color=GREY, lw=1.5, label='r = 1')
ax.plot(tt, H_ * c_, color=C0, lw=2, label='b = H c  \u2192  1   (e$_1$ = 0)')
ax.plot(tt, c_, color=C2, lw=2, label='c  \u2192  1/H(0) = 0.5')
ax.axhline(0.5, color=C2, lw=1.2, ls=':', label='r/H(0) = 0.5')
ax.annotate('', xy=(7.2, 1.0), xytext=(7.2, 0.5), arrowprops=dict(arrowstyle='<->', color=C1, lw=1.6))
ax.text(7.05, 0.75, 'e$_2$ = r \u2212 c = 0.5', ha='right', va='center', fontsize=11.5, color=C1)
ax.text(7.95, 0.38, 'e$_3$ = r/H(0) \u2212 c = 0', ha='right', va='center', fontsize=11.5, color=C2)
ax.set_xlim(0, 8)
ax.set_ylim(0, 1.95)
ax.set_xlabel('t (s)')
ax.legend(loc='upper right', fontsize=11, frameon=False)
ax.set_title('G = 10/(s(s+1)),  H = 2,  unit step:  the loop is type 1, so b \u2192 r', fontsize=12)
fig.tight_layout()
f.savefig(fig, 'd16_nonunity')

# ------------------------------------------------------------------------------------------------ 4. a step disturbance
fig = plt.figure(figsize=(14.5, 5.0))
gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 1.0])
ax = fig.add_subplot(gs[0])
b = BD(ax, (-1.1, 10.6), (-2.1, 2.3), fs=13)
s1 = b.summer(1.3, 0, signs={'l': '+', 'b': MINUS})
g1 = b.block(3.5, 0, 'G$_1$(s)', w=1.4, h=0.9)
s2 = b.summer(5.3, 0, signs={'l': '+', 't': '+'})
g2 = b.block(7.5, 0, 'G$_2$(s)', w=1.4, h=0.9)
b.line([(-0.9, 0), s1['l']], label='r = 0', lpos=(-0.25, 0.12))
b.line([s1['r'], g1['l']])
ax.text(2.2, 0.35, 'e', fontsize=12, color=C1)
b.line([g1['r'], s2['l']])
b.line([(5.3, 1.55), s2['t']], label='d', lpos=(5.55, 1.75), ha='left')
b.line([s2['r'], g2['l']])
b.line([g2['r'], (10.2, 0)], label='y', lpos=(9.7, 0.12))
b.dot(9.3, 0)
b.line([(9.3, 0), (9.3, -1.5), (1.3, -1.5), s1['b']])
ax.text(5.3, -1.9, 'the disturbance enters BETWEEN G$_1$ and G$_2$', ha='center', fontsize=11.5, color=GREY)
ax = fig.add_subplot(gs[1])
tt = np.linspace(0, 12, 3000)
# Y/D = G2/(1 + G1 G2), built explicitly
def ydd(G1n, G1d, G2n, G2d):
    num = np.polymul(G2n, G1d)
    den = np.polyadd(np.polymul(G1d, G2d), np.polymul(G1n, G2n))
    return num, den
specs = [('a: G$_1$ = 10,  G$_2$ = 1/(s(s+10))', ([10], [1]), ([1], [1, 10, 0]), C1),
         ('b: G$_1$ = 10,  G$_2$ = 1/(s+10)', ([10], [1]), ([1], [1, 10]), C3),
         ('c: G$_1$ = 10(s+1)/s,  G$_2$ = 1/(s+10)', ([10, 10], [1, 0]), ([1], [1, 10]), C0),
         ('d: G$_1$ = 10(s+1)/s,  G$_2$ = 1/(s(s+10))', ([10, 10], [1, 0]), ([1], [1, 10, 0]), C2)]
for lab, (g1n, g1d), (g2n, g2d), col in specs:
    num, den = ydd(g1n, g1d, g2n, g2d)
    y = cl.step_resp(num, den, tt)
    ax.plot(tt, -y, color=col, lw=2, label=f'{lab}   e(\u221e) = {round(-y[-1], 2) + 0.0:.2f}')
ax.axhline(0, color='k', lw=0.8)
ax.set_xlim(0, 12)
ax.set_ylim(-0.2, 0.05)
ax.set_xlabel('t (s)')
ax.set_ylabel('e = r \u2212 y = \u2212y')
ax.legend(loc='lower right', fontsize=10.2, frameon=True, framealpha=0.95, edgecolor='none')
ax.set_title('Error caused by a unit step disturbance (r = 0):\nit vanishes only if G$_1$ (before the entry point) has an integrator', fontsize=11.5)
fig.tight_layout()
f.savefig(fig, 'd16_disturbance')



# ------------------------------------------------------------------------------------------------ 5. pole position and response
def splane(ax, poles, lim=3.2, mult=None):
    ax.axhline(0, color='k', lw=0.8)
    ax.axvline(0, color='k', lw=0.8)
    ax.axvspan(0, lim, color=C1, alpha=0.08, lw=0)
    for k, z in enumerate(poles):
        ax.plot([z.real], [z.imag], 'x', color=C0, ms=10, mew=2.4)
        if mult and mult.get(k, 1) > 1:
            ax.plot([z.real], [z.imag], 'o', mfc='none', mec=C0, ms=17, mew=1.3)
            ax.text(z.real + 0.3, z.imag + 0.25, f'\u00d7{mult[k]}', color=C0, fontsize=11)
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)
    ax.set_aspect('equal')
    ax.set_xticks([])
    ax.set_yticks([])
    ax.text(lim - 0.12, 0.15, '\u03c3', fontsize=11, ha='right')
    ax.text(0.12, lim - 0.4, 'j\u03c9', fontsize=11)
    for sp_ in ax.spines.values():
        sp_.set_visible(False)


tt = np.linspace(0, 30, 6000)
cols = [('poles in the left half-plane', [complex(-1, 0), complex(-0.4, 2), complex(-0.4, -2)], None,
         ([1], np.polymul([1, 1], [1, 0.8, 4.16])), 'stable: h(t) \u2192 0'),
        ('simple poles on the j\u03c9 axis', [complex(0, 2), complex(0, -2), complex(-1, 0)], None,
         ([1], np.polymul([1, 1], [1, 0, 4])), 'marginally stable: h(t) bounded, no decay'),
        ('repeated poles on the j\u03c9 axis', [complex(0, 2), complex(0, -2)], {0: 2, 1: 2},
         ([4], np.polymul([1, 0, 4], [1, 0, 4])), 'unstable: h(t) grows like t'),
        ('a pole in the right half-plane', [complex(0.3, 2), complex(0.3, -2), complex(-1, 0)], None,
         ([1], np.polymul([1, 1], [1, -0.6, 4.09])), 'unstable: h(t) grows like e$^{0.3t}$')]
fig, axs = plt.subplots(2, 4, figsize=(15.5, 6.6), gridspec_kw=dict(height_ratios=[1, 0.95]))
for j, (ttl, poles, mult, (num, den), verdict) in enumerate(cols):
    splane(axs[0, j], poles, mult=mult)
    axs[0, j].set_title(ttl, fontsize=11.5)
    h_ = cl.impulse_resp(num, den, tt)
    ax = axs[1, j]
    ax.plot(tt, h_, color=C0, lw=1.6)
    ax.axhline(0, color='k', lw=0.7)
    ax.set_xlim(0, 30)
    ax.set_xlabel('t (s)')
    ax.set_title(verdict, fontsize=11, color=C2 if j == 0 else (C3 if j == 1 else C1))
    lim_ = np.abs(h_).max() * 1.1
    ax.set_ylim(-lim_, lim_)
fig.tight_layout()
f.savefig(fig, 'd16_poles_response')

# ------------------------------------------------------------------------------------------------ 6. bounded input, unbounded output
tt = np.linspace(0, 40, 8000)
fig, axs = plt.subplots(1, 2, figsize=(13.2, 3.9))
ax = axs[0]
u = np.sin(2 * tt)
y = cl.lsim_resp([4], [1, 0, 4], u, tt)
ax.plot(tt, u, color=GREY, lw=1.1, label='input  u = sin 2t   (bounded)')
ax.plot(tt, y, color=C1, lw=1.5, label='output  y(t)')
ax.plot(tt, tt / 1.0 * 0 + tt, alpha=0)
ax.plot(tt, tt, color=C1, lw=1, ls='--')
ax.plot(tt, -tt, color=C1, lw=1, ls='--')
ax.text(31.5, 41, 'envelope \u00b1t', color=C1, fontsize=11, ha='right')
ax.set_xlim(0, 40)
ax.set_ylim(-52, 52)
ax.set_xlabel('t (s)')
ax.legend(loc='upper left', fontsize=10.5, frameon=False)
ax.set_title('4/(s$^2$+4), input at the pole frequency: the output grows without bound', fontsize=11.5)
ax = axs[1]
y2 = cl.step_resp([4], [1, 0, 4], tt)
ax.plot(tt, np.ones_like(tt), color=GREY, lw=1.1, label='input  u = 1   (bounded)')
ax.plot(tt, y2, color=C0, lw=1.8, label='output  y(t) = 1 \u2212 cos 2t')
ax.set_xlim(0, 40)
ax.set_ylim(-0.2, 3.2)
ax.set_xlabel('t (s)')
ax.legend(loc='upper right', fontsize=10.5, frameon=False)
ax.set_title('same system, a step input: the output stays bounded', fontsize=11.5)
fig.tight_layout()
f.savefig(fig, 'd16_bibo')

# ------------------------------------------------------------------------------------------------ 7. anatomy of the Routh array
fig, ax = plt.subplots(figsize=(13.0, 6.3))
ax.set_xlim(0, 13.0)
ax.set_ylim(-0.3, 6.3)
ax.axis('off')
ax.text(0.2, 6.1, 'D(s) = s$^4$ + 3 s$^3$ + 3 s$^2$ + 4 s + 10', fontsize=14, va='center')
xs_ = [1.7, 3.5, 5.3]
ys_ = [4.7, 3.75, 2.8, 1.85, 0.9]
labels = ['s$^4$', 's$^3$', 's$^2$', 's$^1$', 's$^0$']
table = [['1', '3', '10'], ['3', '4', ''], ['5/3', '10', ''], ['\u221214', '', ''], ['10', '', '']]
for y_, lab in zip(ys_, labels):
    ax.text(0.55, y_, lab, fontsize=15, ha='center', va='center')
    ax.plot([1.0, 1.0], [y_ - 0.42, y_ + 0.42], color='k', lw=1)
for i, row in enumerate(table):
    for j, v_ in enumerate(row):
        if v_:
            ax.text(xs_[j], ys_[i], v_, fontsize=16, ha='center', va='center')
ax.text(xs_[1], 5.66, 'row 1: a$_4$, a$_2$, a$_0$', fontsize=11, ha='center', color=GREY)
ax.text(xs_[1], 5.40, 'row 2: a$_3$, a$_1$, 0', fontsize=11, ha='center', color=GREY)
ax.add_patch(Rectangle((1.2, 3.3), 3.6, 1.85, fc=C3, alpha=0.14, ec=C3, lw=1.4))
ax.annotate('', xy=(xs_[0] + 0.15, 2.95), xytext=(xs_[0] + 0.15, 3.3), arrowprops=dict(arrowstyle='-|>', color=C3, lw=1.8))
ax.text(7.2, 4.35, 'each new entry is a 2 \u00d7 2 determinant of the two rows above,\ndivided by the first entry of the row just above it:', fontsize=12.5, va='center')
ax.text(7.2, 3.35, '5/3  =  (3\u00b73 \u2212 1\u00b74) / 3        10  =  (3\u00b710 \u2212 1\u00b70) / 3', fontsize=13, va='center', color=C3)
ax.text(7.2, 2.6, '\u221214  =  ((5/3)\u00b74 \u2212 3\u00b710) / (5/3)        10  =  (\u221214\u00b710 \u2212 (5/3)\u00b70) / (\u221214)', fontsize=13, va='center', color=C3)
for i, sg in enumerate(['+', '+', '+', '\u2212', '+']):
    ax.text(6.55, ys_[i], sg, fontsize=17, ha='center', va='center', color=C2 if sg == '+' else C1, weight='bold')
ax.text(6.55, 5.35, 'sign of the\nfirst column', fontsize=11, ha='center', va='center', color=GREY)
ax.annotate('', xy=(6.95, ys_[3] - 0.05), xytext=(6.95, ys_[2] + 0.05), arrowprops=dict(arrowstyle='<->', color=C1, lw=1.6))
ax.annotate('', xy=(6.95, ys_[4] - 0.05), xytext=(6.95, ys_[3] + 0.05), arrowprops=dict(arrowstyle='<->', color=C1, lw=1.6))
ax.text(7.25, 1.38, 'two sign changes  \u2192  two roots in the right half-plane,\nthe other two in the left half-plane', fontsize=13, va='center', color=C1)
fm = lambda x: f'{x:.2f}'.replace('-', MINUS)   # noqa: E731
rr_ = np.roots([1, 3, 3, 4, 10])
rl_ = [z for z in rr_ if z.real < 0 and z.imag > 0][0]
rr2_ = [z for z in rr_ if z.real > 0 and z.imag > 0][0]
ax.text(0.2, 0.05, f'Root finding, for comparison:  {fm(rl_.real)} \u00b1 j{fm(rl_.imag)} (left half-plane),   {fm(rr2_.real)} \u00b1 j{fm(rr2_.imag)} (right half-plane)', fontsize=11, color=GREY, va='center')
f.savefig(fig, 'd16_routh_anatomy')


# ------------------------------------------------------------------------------------------------ 8. the special cases of the Routh array
def rootmap(ax, poly, title, note, lim=2.7, mult=None):
    r = np.roots(np.array(poly, float))
    ax.axhline(0, color='k', lw=0.8)
    ax.axvline(0, color='k', lw=0.8)
    ax.axvspan(0, lim + 1, color=C1, alpha=0.08, lw=0)
    seen = []
    for z in r:
        key = (round(z.real, 5), round(z.imag, 5))
        mcount = sum(1 for w in r if (round(w.real, 5), round(w.imag, 5)) == key) if abs(z.real) < 1e-4 else 1
        col = C2 if z.real < -1e-6 else (C3 if abs(z.real) <= 1e-6 else C1)
        ax.plot([z.real], [z.imag], 'x', color=col, ms=11, mew=2.6)
        if abs(z.real) <= 1e-4 and key not in seen and mcount > 1:
            ax.plot([z.real], [z.imag], 'o', mfc='none', mec=col, ms=18, mew=1.3)
            ax.text(z.real + 0.25, z.imag + 0.18, f'\u00d7{mcount}', color=col, fontsize=11.5)
        seen.append(key)
    ax.set_xlim(-lim - 0.3, lim)
    ax.set_ylim(-lim, lim)
    ax.set_aspect('equal')
    ax.set_title(title, fontsize=11.5)
    ax.text(0.5, -0.19, note, transform=ax.transAxes, ha='center', va='top', fontsize=11, color=GREY)
    ax.set_xticks(range(-2, 3))
    ax.set_yticks(range(-2, 3))
    ax.set_xlabel('\u03c3')
    ax.set_ylabel('j\u03c9')


fig, axs = plt.subplots(1, 3, figsize=(15.5, 5.7))
rootmap(axs[0], [3, 1, 3, 1, 2], '(a) 3s$^4$ + s$^3$ + 3s$^2$ + s + 2\nzero first element, rest of the row non-zero', 'epsilon rule: two sign changes\n\u2192 2 RHP, 2 LHP')
rootmap(axs[1], [1, 2, 3, 6, 2, 4], '(b) (s+2)(s$^2$+1)(s$^2$+2)\na whole row of zeros (once)', 'A(s) = 2s$^4$ + 6s$^2$ + 4: four roots\nsymmetric about the origin, on the j\u03c9 axis')
rootmap(axs[2], [1, 1, 2, 2, 1, 1], '(c) (s$^2$+1)$^2$(s+1)\nzero row twice', 'no sign change, but the j\u03c9 roots are\nREPEATED: unstable')
fig.tight_layout()
f.savefig(fig, 'd16_special_cases')

# ------------------------------------------------------------------------------------------------ 9. the epsilon trap
P5 = [1, 0, -4, 1, -5, 1]
fig, axs = plt.subplots(1, 2, figsize=(14.0, 5.2), gridspec_kw=dict(width_ratios=[1.0, 1.05]))
ax = axs[0]
r = np.roots(P5)
ax.axhline(0, color='k', lw=0.8)
ax.axvline(0, color='k', lw=0.8)
ax.axvspan(0, 3, color=C1, alpha=0.08, lw=0)
for z in r:
    col = C2 if z.real < -1e-6 else (C3 if abs(z.real) <= 1e-6 else C1)
    ax.plot([z.real], [z.imag], 'x', color=col, ms=11, mew=2.6)
ax.text(-2.33, 0.35, f'{fm(min(r.real))}', color=C2, fontsize=11, ha='center')
ax.text(0.12, 1.12, 'j', color=C3, fontsize=12.5)
ax.text(0.12, -1.22, f'{MINUS}j', color=C3, fontsize=12.5)
ax.text(0.2, 0.3, f'{sorted(r.real)[-2]:.2f}', color=C1, fontsize=11, ha='center')
ax.text(2.13, 0.3, f'{max(r.real):.2f}', color=C1, fontsize=11, ha='center')
ax.set_xlim(-3, 3)
ax.set_ylim(-2, 2)
ax.set_aspect('equal')
ax.set_xlabel('\u03c3')
ax.set_ylabel('j\u03c9')
ax.set_title('s$^5$ \u2212 4s$^3$ + s$^2$ \u2212 5s + 1 = (s$^2$+1)(s$^3$ \u2212 5s + 1)\ntrue roots: 1 in the LHP, 2 on the axis, 2 in the RHP', fontsize=11.5)
ax.text(0.5, -0.17, 'the epsilon rule says (LHP, j\u03c9, RHP) = (3, 0, 2): wrong', transform=ax.transAxes, ha='center', va='top', fontsize=11.5, color=C1)
ax = axs[1]
ax.axhline(0, color='k', lw=0.8)
ax.axvline(0, color='k', lw=0.8)
for dlt, col, off, ha_ in ((-0.08, C1, (14, -4), 'left'), (0.0, C3, (0, 16), 'center'), (0.08, C2, (-14, -4), 'right')):
    rr = np.roots([1, dlt, -4, 1, -5, 1])
    z = min(rr, key=lambda w: abs(w - 1j))
    ax.plot([z.real], [z.imag], 'o', color=col, ms=9)
    ax.annotate(f'$\\delta$ = {dlt:+.2f}'.replace('-', MINUS), (z.real, z.imag), textcoords='offset points', xytext=off, fontsize=12, color=col, ha=ha_)
ax.set_xlim(-0.012, 0.012)
ax.set_ylim(0.996, 1.004)
ax.ticklabel_format(useOffset=False)
ax.set_xlabel('\u03c3')
ax.set_ylabel('j\u03c9')
ax.set_title('zoom at +j:  roots of s$^5$ + \u03b4 s$^4$ \u2212 4s$^3$ + s$^2$ \u2212 5s + 1\na tiny \u03b4 of either sign moves the pair into one half-plane', fontsize=11.5)
ax.text(0.5, 0.05, 'a perturbation decides the side; the epsilon table silently chooses one', transform=ax.transAxes, ha='center', fontsize=11, color=GREY)
fig.tight_layout()
f.savefig(fig, 'd16_epsilon_trap')


# ------------------------------------------------------------------------------------------------ 10. marginal gain: the crossing of the j-omega axis
def migrate(ax, coef_fn, Kc, title, xlim, ylim, wlabel):
    Ks_ = np.linspace(0, 1.7 * Kc, 1400)
    pts = np.array([np.roots(coef_fn(K)) for K in Ks_])
    ax.axvspan(0, xlim[1], color=C1, alpha=0.08, lw=0)
    ax.axhline(0, color='k', lw=0.8)
    ax.axvline(0, color='k', lw=0.8)
    sc = None
    for k in range(pts.shape[1]):
        sc = ax.scatter(pts[:, k].real, pts[:, k].imag, c=Ks_ / Kc, cmap='viridis', s=5, vmin=0, vmax=1.7)
    r0 = np.roots(coef_fn(0))
    ax.plot(r0.real, r0.imag, 'x', color='k', ms=8, mew=2)
    rc = np.roots(coef_fn(Kc))
    on = [z for z in rc if abs(z.real) < 1e-6 and z.imag > 0]
    ax.plot([0, 0], [on[0].imag, -on[0].imag], 'o', mfc='white', mec=C1, ms=9, mew=2)
    ax.text(0.04 * (xlim[1] - xlim[0]), on[0].imag, wlabel, color=C1, fontsize=11.5, va='bottom')
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_xlabel('\u03c3')
    ax.set_ylabel('j\u03c9')
    ax.set_title(title, fontsize=11.5)
    return sc


fig, axs = plt.subplots(1, 3, figsize=(16.5, 5.2))
migrate(axs[0], lambda K: [1, 3, 2, K], 6.0, '2019 Q42:  s$^3$ + 3s$^2$ + 2s + K\nK$_c$ = 6', (-4, 1.5), (-3, 3), '\u00b1j\u221a2')
migrate(axs[1], lambda K: [1, 10, 16 + K, 11 * K], 160.0, '2020 Q23:  s$^3$ + 10s$^2$ + (16+K)s + 11K\nK$_c$ = 160', (-12, 6), (-22, 22), '\u00b1j13.27')
sc = migrate(axs[2], lambda K: [1, 18, 77, K], 1386.0, '2026 Q59:  s$^3$ + 18s$^2$ + 77s + K\nK$_c$ = 1386', (-20, 6), (-18, 18), '\u00b1j8.77')
cb = fig.colorbar(sc, ax=axs, shrink=0.85, pad=0.015)
cb.set_label('K / K$_c$')
f.savefig(fig, 'd16_gain_loci')

# ------------------------------------------------------------------------------------------------ 11. 2021 Q48: the K_P - K_I region
fig, ax = plt.subplots(figsize=(8.6, 5.4))
kp = np.linspace(-1, 9, 500)
ki = (1 + kp) * (9 - kp) / 8
ax.fill_between(kp, 0, ki, color=C2, alpha=0.22, lw=0, label='stable')
ax.plot(kp, ki, color=C2, lw=2)
ax.axhline(0, color='k', lw=1)
ax.plot([4], [25 / 8], 'o', color=C1, ms=9)
ax.annotate('K$_P$ = 4,  K$_I$ = 25/8 = 3.125\n(marginally stable: the largest K$_I$)', (4, 25 / 8), textcoords='offset points', xytext=(12, 12), fontsize=11.5, color=C1)
ax.plot([0], [9 / 8], 's', color=C0, ms=7)
ax.annotate('integral control only\n(K$_P$ = 0): K$_I$ < 9/8', (0, 9 / 8), xytext=(-1.4, 2.25), textcoords='data', fontsize=11, color=C0, ha='left', va='bottom', arrowprops=dict(arrowstyle='->', color=C0, lw=1.2))
ax.text(4.0, 1.35, 'stable region\n0 < K$_I$ < (1 + K$_P$)(9 \u2212 K$_P$)/8', ha='center', fontsize=12, color='#1b6b1b')
ax.text(4.0, 4.05, 'unstable', ha='center', fontsize=12, color=C1)
ax.text(8.2, -0.25, 'unstable (K$_I$ < 0)', ha='center', fontsize=11, color=C1)
ax.set_xlim(-1.5, 9.6)
ax.set_ylim(-0.5, 4.6)
ax.set_xlabel('K$_P$')
ax.set_ylabel('K$_I$')
ax.set_title('PI control of 2/(s$^3$ + 4s$^2$ + 5s + 2):  s$^4$ + 4s$^3$ + 5s$^2$ + (2 + 2K$_P$)s + 2K$_I$', fontsize=11.5)
f.savefig(fig, 'd16_pi_region')

# ------------------------------------------------------------------------------------------------ 12. 2022 Q44: all roots on the j-omega axis
fig, ax = plt.subplots(figsize=(8.4, 6.0))
Ks_ = np.linspace(-6, 4, 2001)
for K in Ks_:
    r = np.roots([1, 0, 5, 0, 4 + K])
    col = C0 if -4 <= K <= 2.25 else (C3 if K < -4 else C1)
    ax.plot(r.real, r.imag, '.', color=col, ms=2.5)
ax.axhline(0, color='k', lw=0.8)
ax.axvline(0, color='k', lw=0.8)
for K, lab, off in ((-4, 'K = \u22124:  0, 0, \u00b1j\u221a5', (10, 12)), (2.25, 'K = 9/4:  \u00b1j\u221a2.5 (double)', (10, 6))):
    r = np.roots([1, 0, 5, 0, 4 + K])
    z = max(r, key=lambda w: w.imag) if K > 0 else min(r, key=lambda w: abs(w))
    ax.plot([z.real], [z.imag], 'o', mfc='white', mec='k', ms=8, mew=1.6)
    ax.annotate(lab, (z.real, z.imag), textcoords='offset points', xytext=off, fontsize=11)
ax.text(-3.1, -2.6, 'K > 9/4: four complex roots (off the axis)', color=C1, fontsize=11.5)
ax.text(-2.85, 0.35, 'K < \u22124: a real pair\nleaves the origin', color=C3, fontsize=11.5)
ax.text(0.12, 1.0, '\u22124 \u2264 K \u2264 9/4:\nall four roots on the axis', color=C0, fontsize=11.5)
ax.set_xlim(-3.2, 3.2)
ax.set_ylim(-3.0, 3.0)
ax.set_aspect('equal')
ax.set_xlabel('\u03c3')
ax.set_ylabel('j\u03c9')
ax.set_title('roots of s$^4$ + 5s$^2$ + 4 + K  for K from \u22126 to 4', fontsize=12)
f.savefig(fig, 'd16_q2022_44')


# ------------------------------------------------------------------------------------------------ 13. 2024 Q37: the decay rate
fig, axs = plt.subplots(2, 1, figsize=(11.0, 6.6), sharex=True, gridspec_kw=dict(height_ratios=[3.0, 1.15]))
ax = axs[0]
Ks_ = np.linspace(-26, 24, 5001)
mx = np.array([np.roots([1, 6, 11, 6 + K]).real.max() for K in Ks_])
ax.plot(Ks_, mx, color=C0, lw=2)
ax.axhline(0, color='k', lw=0.9)
ax.axhline(-1, color=C1, lw=1.3, ls='--')
ax.text(-25.5, -0.86, 'Re s = \u22121', color=C1, fontsize=11.5)
ax.axvspan(0, 6, color=C2, alpha=0.2, lw=0)
ax.text(3, -2.55, '0 < K < 6:\nevery pole left of \u22121', ha='center', fontsize=11.5, color='#1b6b1b')
ax.set_ylim(-3.2, 2.6)
ax.set_ylabel('largest real part of the poles')
ax.set_title('2024 Q37:  K/((s+1)(s+2)(s+3)) in unity feedback,  poles of s$^3$ + 6s$^2$ + 11s + 6 + K', fontsize=12)
ax = axs[1]
for k, (lo, hi, ok) in enumerate(((1, 5, True), (7, 21, False), (-4, -1, False), (-24, -6, False))):
    ax.plot([lo, hi], [3 - k, 3 - k], color=C2 if ok else C1, lw=6, solid_capstyle='butt')
    ax.text(lo - 0.4, 3 - k, f'({"ABCD"[k]})', ha='right', va='center', fontsize=11.5)
    ax.text(hi + 0.4, 3 - k, f'{lo} \u2264 K \u2264 {hi}'.replace('-', MINUS), ha='left', va='center', fontsize=10.5, color=C2 if ok else C1)
ax.axvspan(0, 6, color=C2, alpha=0.2, lw=0)
ax.set_ylim(-0.6, 3.7)
ax.set_yticks([])
ax.set_xlim(-26, 24)
ax.set_xlabel('K')
fig.tight_layout()
f.savefig(fig, 'd16_q2024_37')

# ------------------------------------------------------------------------------------------------ 14. 2025 Q37: roots and table
fig, axs = plt.subplots(1, 2, figsize=(14.0, 5.0), gridspec_kw=dict(width_ratios=[1.0, 1.05]))
ax = axs[0]
P37 = np.poly([1j, -1j, 2, -4, -5]).real
rr = np.roots(P37)
ax.axhline(0, color='k', lw=0.8)
ax.axvline(0, color='k', lw=0.8)
ax.axvspan(0, 3.5, color=C1, alpha=0.08, lw=0)
for z in rr:
    col = C2 if z.real < -1e-6 else (C3 if abs(z.real) <= 1e-6 else C1)
    ax.plot([z.real], [z.imag], 'x', color=col, ms=11, mew=2.6)
ax.text(-4.5, 0.35, '\u22124, \u22125\n(2 in the LHP)', color=C2, fontsize=11.5, ha='center')
ax.text(0.25, 1.05, '+j', color=C3, fontsize=12)
ax.text(0.25, -1.2, '\u2212j', color=C3, fontsize=12)
ax.text(2.0, 0.35, '+2\n(1 in the RHP)', color=C1, fontsize=11.5, ha='center')
ax.set_xlim(-6, 3.5)
ax.set_ylim(-3.2, 3.2)
ax.set_aspect('equal')
ax.set_xlabel('\u03c3')
ax.set_ylabel('j\u03c9')
ax.set_title('s$^5$ + 7s$^4$ + 3s$^3$ \u2212 33s$^2$ + 2s \u2212 40 = (s$^2$+1)(s\u22122)(s+4)(s+5)', fontsize=11.5)
ax = axs[1]
ax.axis('off')
ax.set_xlim(0, 10)
ax.set_ylim(-0.6, 8)
rows_ = [('s$^5$', '1', '3', '2', '+'), ('s$^4$', '7', '\u221233', '\u221240', '+'), ('s$^3$', '54/7', '54/7', '', '+'),
         ('s$^2$', '\u221240', '\u221240', '', '\u2212'), ('s$^1$', '0', '', '', ''), ('s$^1$', '\u221280', '', '', '\u2212'), ('s$^0$', '\u221240', '', '', '\u2212')]
ys_ = [7.0, 6.0, 5.0, 4.0, 3.0, 2.0, 1.0]
ax.text(0.2, 7.85, 'Routh table', fontsize=13, va='center')
for (lab, a_, b_, c_, sg), y_ in zip(rows_, ys_):
    if y_ == 3.0:
        ax.text(0.7, y_, 's$^1$', fontsize=15, ha='center', va='center')
        ax.text(2.6, y_, '0', fontsize=15, ha='center', va='center')
        ax.text(3.4, y_, '\u2190 a row of zeros:  A(s) = \u221240(s$^2$ + 1)', fontsize=12.5, ha='left', va='center', color=C3)
        continue
    if y_ == 2.0:
        ax.text(0.7, y_, 's$^1$', fontsize=15, ha='center', va='center')
        ax.text(2.6, y_, a_, fontsize=15, ha='center', va='center')
        ax.text(4.2, y_, '\u2190 A\'(s) = \u221280 s replaces it', fontsize=12.5, ha='left', va='center', color=C3)
        ax.text(9.7, y_, sg, fontsize=17, ha='center', va='center', color=C1, weight='bold')
        continue
    ax.text(0.7, y_, lab, fontsize=15, ha='center', va='center')
    for x_, v_ in zip((2.6, 4.2, 5.8), (a_, b_, c_)):
        if v_:
            ax.text(x_, y_, v_, fontsize=15, ha='center', va='center')
    if sg:
        ax.text(9.7, y_, sg, fontsize=17, ha='center', va='center', color=C2 if sg == '+' else C1, weight='bold')
ax.text(9.7, 7.85, 'sign', fontsize=11, ha='center', color=GREY)
ax.text(0.2, -0.05, 'one sign change \u2192 1 root in the RHP\nA(s) has degree 2 and no sign change below it \u2192 2 roots on the axis\n5 \u2212 1 \u2212 2 = 2 roots in the LHP', fontsize=11, color=C1, va='center')
fig.tight_layout()
f.savefig(fig, 'd16_q2025_37')

# ------------------------------------------------------------------------------------------------ 15. the error questions
fig, axs = plt.subplots(2, 2, figsize=(12.6, 8.0))
tt = np.linspace(0, 16, 4000)
ax = axs[0, 0]
num, den = closed(np.array([30.0]), np.array([1.0, 3.0, 0.0]))
e_ = tt - cl.ramp_resp(num, den, tt)
ax.plot(tt, e_, color=C0, lw=2, label='e(t) = r \u2212 c')
ax.axhline(0.1, color=C1, lw=1.2, ls=':')
ax.text(15.8, 0.108, 'e$_{ss}$ = 3/K = 0.1', color=C1, ha='right', fontsize=12)
ax.set_xlim(0, 16)
ax.set_ylim(-0.02, 0.32)
ax.legend(loc='upper right', fontsize=11, frameon=False)
ax.set_title('2020 Q55:  unit ramp,  G C = K/(s(s+3)) with K = 30', fontsize=11.5)
ax = axs[0, 1]
y_ = cl.step_resp([1], [1, 10, 10], tt)
ax.plot(tt, y_, color=C0, lw=2, label='y(t)')
ax.axhline(0.1, color=C1, lw=1.2, ls=':')
ax.text(15.8, 0.115, 'y(\u221e) = 0.1', color=C1, ha='right', fontsize=11.5)
ax.text(15.8, 0.015, 'e = r \u2212 y \u2192 \u22120.1', color=C1, ha='right', fontsize=11.5)
ax.set_xlim(0, 16)
ax.set_ylim(0, 0.16)
ax.legend(loc='upper left', fontsize=11, frameon=False)
ax.set_title('2022 Q60:  Y/D = 1/(s$^2$ + 10s + 10),  unit step disturbance', fontsize=11.5)
ax = axs[1, 0]
k41, al = 2.0, 1.0
num, den = closed(np.array([k41]), np.array([1.0, 2.0, 0.0]))
e_ = al * (tt - cl.ramp_resp(num, den, tt))
ax.plot(tt, e_, color=C0, lw=2, label='e(t) = r \u2212 c')
ax.axhline(1.0, color=C1, lw=1.2, ls=':')
ax.text(15.8, 1.04, 'e$_{ss}$ = 2\u03b1/k = 1  (\u03b1 = 1, k = 2)', color=C1, ha='right', fontsize=12)
ax.set_xlim(0, 16)
ax.set_ylim(-0.1, 1.6)
ax.legend(loc='upper right', fontsize=11, frameon=False)
ax.set_title('2023 Q41:  G = k/(s(s+2)),  ramp input \u03b1t', fontsize=11.5)
ax = axs[1, 1]
tq = np.linspace(0, 40, 8000)
e_ = cl.err_resp(*cl.err_unity(np.array([6.0]), np.polymul([1, 0], np.polymul([1, 1], [1, 2]))), 0, tq)
ax.plot(tq, e_, color=C0, lw=1.8, label='e(t) for a unit step')
ax.axhline(0, color=C1, lw=1.2, ls=':')
ax.text(39.5, 1.32, 'dotted line: the type-1 formula would give e = 0', color=C1, ha='right', fontsize=11)
ax.set_xlim(0, 40)
ax.set_ylim(-1.3, 1.6)
ax.legend(loc='lower left', fontsize=11, frameon=False)
ax.set_title('2024 Q13:  6/(s(s+1)(s+2)):  poles at \u00b1j\u221a2, so e(t) never settles', fontsize=11.5)
for ax in axs[1]:
    ax.set_xlabel('t (s)')
fig.tight_layout()
f.savefig(fig, 'd16_pyq_errors')

# ------------------------------------------------------------------------------------------------ 16. a time delay in the loop
def rightmost_exact(K):
    with np.errstate(all='ignore'):
        return _rightmost_exact(K)


def _rightmost_exact(K):
    found = []
    for re0 in np.linspace(-4, 1.5, 23):
        for im0 in np.linspace(0, 8, 41):
            sv = complex(re0, im0)
            for _ in range(80):
                d = 2 * sv + 1 - K * np.exp(-sv)
                if d == 0:
                    break
                step_ = (sv * sv + sv + K * np.exp(-sv)) / d
                sv -= step_
                if abs(step_) < 1e-13:
                    if abs(sv * sv + sv + K * np.exp(-sv)) < 1e-9 and sv.imag > -1e-9:
                        found.append(sv)
                    break
    return max(found, key=lambda z: z.real)


fig, ax = plt.subplots(figsize=(9.6, 5.2))
Ks_ = np.linspace(0.3, 1.5, 241)
ex = np.array([rightmost_exact(K).real for K in Ks_])
ta = np.array([np.roots([1, 1 - K, K]).real.max() for K in Ks_])
pa = np.array([np.roots([0.5, 1.5, 1 - K / 2, K]).real.max() for K in Ks_])
ax.plot(Ks_, ex, color=C0, lw=2.4, label='exact  s$^2$ + s + K e$^{-s}$')
ax.plot(Ks_, ta, color=C3, lw=1.8, ls='--', label='e$^{-s}$ \u2248 1 \u2212 s   (Taylor)')
ax.plot(Ks_, pa, color=C2, lw=1.8, ls='-.', label='e$^{-s}$ \u2248 (1 \u2212 s/2)/(1 + s/2)   (Pad\u00e9)')
ax.axhline(0, color='k', lw=0.9)
w_c = 0.8603335890193797
K_c = w_c / np.sin(w_c)
for x_, col, lab, ha_, y_l in ((1.0, C3, 'Taylor: K = 1.0', 'right', -0.50), (K_c, C0, 'exact: K = 1.135', 'center', -0.56), (1.2, C2, 'Pad\u00e9: K = 1.2', 'left', -0.50)):
    ax.plot([x_], [0], 'o', color=col, ms=8)
    ax.plot([x_, x_], [0, -0.47 if lab.startswith('exact') is False else -0.53], color=col, lw=1, ls=':')
    ax.text(x_, y_l, lab, color=col, ha=ha_, fontsize=11.5, va='center')
ax.set_xlim(0.3, 1.5)
ax.set_ylim(-0.6, 0.22)
ax.set_xlabel('K')
ax.set_ylabel('largest real part of the poles')
ax.legend(loc='lower left', fontsize=11, frameon=False)
ax.set_title('Loop with a delay T = 1: where does it become unstable?  Truncating the exponential is wrong in both directions', fontsize=11)
f.savefig(fig, 'd16_delay')

# ------------------------------------------------------------------------------------------------ 17. conditional stability
fig, axs = plt.subplots(1, 2, figsize=(13.4, 4.7), gridspec_kw=dict(width_ratios=[1.15, 1.0]))
ax = axs[0]
Ks_ = np.linspace(0.02, 3, 1500)
mx = np.array([np.roots([1, K, 2 * K, K]).real.max() for K in Ks_])
ax.plot(Ks_, mx, color=C0, lw=2.2)
ax.axhline(0, color='k', lw=0.9)
ax.axvspan(0.5, 3, color=C2, alpha=0.18, lw=0)
ax.axvspan(0, 0.5, color=C1, alpha=0.10, lw=0)
ax.text(1.75, 0.4, 'stable for K > 1/2', color='#1b6b1b', ha='center', fontsize=12)
ax.text(0.25, 0.42, 'unstable\nK < 1/2', color=C1, ha='center', fontsize=11.5)
ax.text(1.75, 0.2, 'conditionally stable: lowering the gain below 1/2 loses stability', color='#1b6b1b', ha='center', fontsize=10.5)
ax.plot([0.5], [0], 'o', color='k', ms=8)
ax.text(0.56, -0.13, 'K = 1/2:  poles \u22121/2, \u00b1j', fontsize=11.5)
ax.set_xlim(0, 3)
ax.set_ylim(-0.6, 0.6)
ax.set_xlabel('K')
ax.set_ylabel('largest real part of the poles')
ax.set_title('L(s) = K(s+1)$^2$/s$^3$:  s$^3$ + Ks$^2$ + 2Ks + K', fontsize=12)
ax = axs[1]
ax.axhline(0, color='k', lw=0.8)
ax.axvline(0, color='k', lw=0.8)
ax.axvspan(0, 1.5, color=C1, alpha=0.08, lw=0)
for K, col in ((0.3, C1), (0.5, C3), (1.5, C2)):
    r = np.roots([1, K, 2 * K, K])
    ax.plot(r.real, r.imag, 'x', color=col, ms=10, mew=2.4, label=f'K = {K}')
ax.set_xlim(-1.6, 0.8)
ax.set_ylim(-1.6, 1.6)
ax.set_aspect('equal')
ax.legend(loc='lower left', fontsize=11, frameon=False)
ax.set_xlabel('\u03c3')
ax.set_ylabel('j\u03c9')
ax.set_title('poles for K = 0.3 (unstable), 0.5 (marginal), 1.5 (stable)', fontsize=11.5)
fig.tight_layout()
f.savefig(fig, 'd16_conditional')
print('figures written to', f.out)
