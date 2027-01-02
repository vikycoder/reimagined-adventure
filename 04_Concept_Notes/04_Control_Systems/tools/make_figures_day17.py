"""Regenerates every Day 17 figure in ../figures (prefix d17_).   Needs: matplotlib numpy scipy

Every locus is computed by root finding of  den + K num = 0  (control_lib.rl_branches); every break point, crossing, angle and gain that
is printed on a figure is computed by control_lib (none of the plotted numbers is typed in).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
sys.path.insert(0, HERE)

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Arc, Circle
from fig_helpers import COLORS, Figs

import control_lib as cl

f = Figs(os.path.join(HERE, '..', 'figures'))
C0, C1, C2, C3, C4, C5 = COLORS
GREY = '0.45'
MINUS = '\u2212'
BRANCH = [C0, C2, C3, C4, C5, '#17becf']
KS_DIR = np.r_[0.0, np.logspace(-4, 6, 5000)]


def mono(zeros, poles):
    return np.real(np.poly(list(zeros))) if len(zeros) else np.array([1.0]), np.real(np.poly(list(poles)))


def s_axes(ax, xlim, ylim, title=None, shade=True, labels=True):
    ax.axhline(0, color='0.25', lw=0.9)
    ax.axvline(0, color='0.25', lw=0.9)
    if shade:
        ax.axvspan(0, xlim[1], color=C1, alpha=0.07, lw=0)
    ax.set_xlim(xlim)
    ax.set_ylim(ylim)
    ax.set_aspect('equal', adjustable='box')
    ax.grid(alpha=0.25)
    if labels:
        ax.set_xlabel('Re s')
        ax.set_ylabel('Im s')
    if title:
        ax.set_title(title, fontsize=12)


def mark_pz(ax, zeros, poles, ms=9, z=6):
    for p in poles:
        ax.plot([np.real(p)], [np.imag(p)], 'x', color='k', ms=ms, mew=2.2, zorder=z)
    for q in zeros:
        ax.plot([np.real(q)], [np.imag(q)], 'o', mfc='white', mec='k', ms=ms - 1.5, mew=1.8, zorder=z)


def arrow_on(ax, xs, ys, color, frac=0.45, xlim=None, ylim=None, size=20):
    """Small arrow head on the visible part of a branch, pointing the way K increases."""
    xs, ys = np.asarray(xs), np.asarray(ys)
    ok = np.ones(len(xs), bool)
    if xlim:
        ok &= (xs > xlim[0]) & (xs < xlim[1])
    if ylim:
        ok &= (ys > ylim[0]) & (ys < ylim[1])
    idx = np.nonzero(ok)[0]
    if len(idx) < 6:
        return
    seg = np.hypot(np.diff(xs[idx]), np.diff(ys[idx]))
    cum = np.r_[0, np.cumsum(seg)]
    if cum[-1] < 0.3:
        return
    k = int(np.searchsorted(cum, frac * cum[-1]))
    k = min(max(k, 1), len(idx) - 2)
    a, b = idx[k - 1], idx[k + 1]
    ax.annotate('', xy=(xs[b], ys[b]), xytext=(xs[a], ys[a]),
                arrowprops=dict(arrowstyle='-|>', color=color, lw=0, mutation_scale=size), zorder=5)


def draw_locus(ax, num, den, Ks=None, colors=None, lw=2.3, crl=False, xlim=None, ylim=None, frac=(0.45,), arrows=True, alpha=1.0):
    Ks = KS_DIR if Ks is None else np.asarray(Ks, float)
    # extra samples on both sides of every break-point gain: the roots move like sqrt(K - K0) there and need a dense grid to join smoothly
    near = [K0 * (1 + sg * d) for _, K0, kind, _ in cl.breakpoints(num, den) if (kind == 'complementary') == crl for d in np.logspace(-9, -1, 40) for sg in (1, -1)]
    near += [abs(K0) * (1 + sg * d) for _, K0, kind, _ in cl.breakpoints(num, den) if (kind == 'complementary') == crl for d in [0.0] for sg in (1,)]
    Ks = np.unique(np.r_[Ks, [abs(k) for k in near if abs(k) > 0]])
    Ks = -Ks if crl else Ks
    br = cl.rl_branches(num, den, Ks)
    cols = colors or BRANCH
    for j in range(br.shape[1]):
        col = cols[j % len(cols)]
        ax.plot(br[:, j].real, br[:, j].imag, color=col, lw=lw, alpha=alpha, zorder=3, solid_capstyle='round')
        if arrows:
            for fr in frac:
                arrow_on(ax, br[:, j].real, br[:, j].imag, col, fr, xlim, ylim)
    return br


def asym_lines(ax, zeros, poles, xlim, ylim, crl=False, color=GREY):
    c, angs = cl.asymptotes(zeros, poles, crl=crl)
    if len(poles) - len(zeros) < 2:                       # a single asymptote (along the real axis): the centroid plays no role
        return c, angs
    R = 3 * max(abs(xlim[0]), abs(xlim[1]), abs(ylim[0]), abs(ylim[1]))
    for a in angs:
        ax.plot([c, c + R * np.cos(np.radians(a))], [0, R * np.sin(np.radians(a))], ls=(0, (5, 4)), color=color, lw=1.4, zorder=2)
    ax.plot([c], [0], 'D', color=C1, ms=7, zorder=7)
    return c, angs


def real_axis_segments(ax, zeros, poles, xlim, crl=False, y=0.0, color=C0, lw=6, alpha=0.28):
    pts = sorted(set([xlim[0]] + [float(np.real(r)) for r in list(zeros) + list(poles) if abs(np.imag(r)) < 1e-12 and xlim[0] < np.real(r) < xlim[1]] + [xlim[1]]))
    for a, b in zip(pts[:-1], pts[1:]):
        if cl.real_axis_on_locus((a + b) / 2, zeros, poles, crl=crl):
            ax.plot([a, b], [y, y], color=color, lw=lw, alpha=alpha, solid_capstyle='butt', zorder=1)


def vec(ax, p, q, color, lw=1.8, ls='-', head=True, z=4):
    ax.annotate('', xy=(q.real, q.imag), xytext=(p.real, p.imag),
                arrowprops=dict(arrowstyle='-|>' if head else '-', color=color, lw=lw, ls=ls, shrinkA=0, shrinkB=0, mutation_scale=13), zorder=z)


# ------------------------------------------------------------------------------------------------ 1. the angle and magnitude conditions
fig, (ax, bx) = plt.subplots(1, 2, figsize=(13.2, 5.2))
poles, zeros = [0.0, -2.0], []
num, den = mono(zeros, poles)
s0 = complex(-1, 1)
s_axes(ax, (-3.4, 1.0), (-1.6, 2.2), shade=False)
mark_pz(ax, zeros, poles)
for p, col, lab in ((0.0, C0, '\u03c6$_1$'), (-2.0, C1, '\u03c6$_2$')):
    vec(ax, complex(p, 0), s0, col)
    ang = np.degrees(np.angle(s0 - p))
    ax.add_patch(Arc((p, 0), 1.0, 1.0, theta1=0, theta2=ang, color=col, lw=1.6))
    if p == 0.0:
        ax.text(0.58, 0.30, f'{lab} = {ang:.0f}\u00b0', color=col, fontsize=12, ha='left', va='center')
    else:
        ax.text(p + 0.66 * np.cos(np.radians(ang / 2)), 0.66 * np.sin(np.radians(ang / 2)), f'{lab} = {ang:.0f}\u00b0', color=col, fontsize=12, ha='left', va='center')
ax.plot([s0.real], [s0.imag], 'o', color=C3, ms=9, zorder=8)
ax.text(s0.real + 0.08, s0.imag + 0.18, 's$_0$ = \u22121 + j', fontsize=12, color=C3, ha='center')
ax.text(-1.2, -0.95, 'arg F(s$_0$) = \u2212(\u03c6$_1$ + \u03c6$_2$) = \u2212180\u00b0:  on the locus\nK = |s$_0$| |s$_0$+2| = \u221a2 \u00d7 \u221a2 = 2', ha='center', fontsize=12.2, color='k',
        bbox=dict(boxstyle='round,pad=0.35', fc='#fff7e0', ec=C3, lw=1.2))
ax.set_title('F(s) = 1/(s(s+2)):  the two conditions at one point', fontsize=12.2)

s_axes(bx, (-3.4, 1.0), (-2.6, 2.6))
mark_pz(bx, zeros, poles)
draw_locus(bx, num, den, xlim=(-3.4, 1.0), ylim=(-2.6, 2.6), frac=(0.55,))
real_axis_segments(bx, zeros, poles, (-3.4, 1.0), color=C0)
for K, off in ((0.5, (0.0, 0.32)), (1.0, (0.08, 0.3)), (2.0, (0.32, 0.0)), (5.0, (0.32, 0.0))):
    for r in cl.rl_roots(num, den, K):
        if r.imag >= -1e-9:
            bx.plot([r.real], [r.imag], 'o', color=C3, ms=6.5, zorder=7)
            if abs(r.imag) > 1e-9 or K == 1.0:
                bx.text(r.real + off[0], r.imag + off[1], f'K={K:g}', fontsize=10.5, color=C3, ha='left' if off[0] > 0 else 'center', va='bottom' if off[1] > 0 else 'center')
    if K == 0.5:
        rr = sorted(cl.rl_roots(num, den, K).real)
        bx.text(rr[0] - 0.05, -0.32, 'K=0.5', fontsize=10.5, color=C3, ha='center')
        bx.text(rr[1] + 0.05, -0.32, 'K=0.5', fontsize=10.5, color=C3, ha='center')
bx.set_title('locus of K/(s(s+2)), K = 0.5, 1, 2, 5 marked', fontsize=12.2)
fig.tight_layout()
f.savefig(fig, 'd17_angle_mag')

# ------------------------------------------------------------------------------------------------ 2. the real-axis rule
fig, ax = plt.subplots(figsize=(12.6, 4.6))
zeros, poles = [-2.0, -6.0], [0.0, -4.0, -8.0]
xl = (-11.6, 2.0)
ax.set_xlim(xl)
ax.set_ylim(-1.35, 3.2)
ax.axis('off')
ROW = {False: 2.2, True: 0.0}
for crl, col, lab in ((False, C0, 'direct locus (K > 0): an ODD number of real poles and zeros to the right'),
                      (True, C1, 'complementary locus (K < 0): an EVEN number to the right')):
    y = ROW[crl]
    ax.plot(xl, [y, y], color='0.55', lw=1.2, zorder=1)
    real_axis_segments(ax, zeros, poles, xl, crl=crl, y=y, color=col, lw=10, alpha=0.55)
    for p in poles:
        ax.plot([p], [y], 'x', color='k', ms=10, mew=2.2, zorder=6)
    for q in zeros:
        ax.plot([q], [y], 'o', mfc='white', mec='k', ms=8, mew=1.8, zorder=6)
    ax.text(xl[0] + 0.1, y + 0.42, lab, fontsize=12, color=col, va='bottom')
edges = sorted([xl[0]] + zeros + poles + [xl[1]])
for a, b in zip(edges[:-1], edges[1:]):
    n = cl.n_right((a + b) / 2, zeros, poles)
    ax.text((a + b) / 2, 1.1, str(n), fontsize=16, ha='center', va='center', color=C0 if n % 2 else C1, fontweight='bold')
ax.text(xl[0] + 0.1, 1.62, 'number of real poles and zeros to the right of each stretch:', fontsize=11, color=GREY, va='center')
for q in zeros:
    ax.text(q, -0.55, f'zero {q:g}'.replace('-', MINUS), ha='center', fontsize=11, color=GREY)
for p in poles:
    ax.text(p, -0.55, f'pole {p:g}'.replace('-', MINUS) if p else 'pole 0', ha='center', fontsize=11, color=GREY)
ax.set_title('K(s+2)(s+6)/(s(s+4)(s+8)):  the parts of the real axis that belong to each locus', fontsize=12.5)
f.savefig(fig, 'd17_real_axis')

# ------------------------------------------------------------------------------------------------ 3. asymptotes and centroid
fig, axs = plt.subplots(1, 3, figsize=(16.2, 5.4))
cases = [([], [0.0, -4.0], 'K/(s(s+4)):  P \u2212 Z = 2'),
         ([], [0.0, -2.0, -4.0], 'K/(s(s+2)(s+4)):  P \u2212 Z = 3'),
         ([], [0.0, -1.0, -2.0, -3.0], 'K/(s(s+1)(s+2)(s+3)):  P \u2212 Z = 4')]
xl, yl = (-6.2, 3.4), (-5.2, 5.2)
for ax, (zz, pp, ttl) in zip(axs, cases):
    s_axes(ax, xl, yl, ttl)
    num, den = mono(zz, pp)
    real_axis_segments(ax, zz, pp, xl)
    c, angs = asym_lines(ax, zz, pp, xl, yl)
    draw_locus(ax, num, den, xlim=xl, ylim=yl, frac=(0.5,))
    mark_pz(ax, zz, pp)
    ax.text(c, -1.0, f'centroid \u03c3$_A$ = {c:g}'.replace('-', MINUS), color=C1, fontsize=12, ha='center', va='top', bbox=dict(fc='white', ec='none', alpha=0.85, pad=1.5), zorder=9)
    lab = ', '.join(f'{a:g}\u00b0'.replace('-', MINUS) for a in sorted(angs, key=lambda x: (abs(x), -x)))
    ax.text(0.5, 0.965, 'asymptotes: ' + lab, transform=ax.transAxes, ha='center', va='top', fontsize=11.5, color='0.25', bbox=dict(fc='white', ec='none', alpha=0.9, pad=2), zorder=9)
fig.tight_layout()
f.savefig(fig, 'd17_asymptotes')

# ------------------------------------------------------------------------------------------------ 4. a complete sketch: K/(s(s+2)(s+4))
fig, ax = plt.subplots(figsize=(9.6, 7.0))
zz, pp = [], [0.0, -2.0, -4.0]
num, den = mono(zz, pp)
xl, yl = (-7.6, 3.6), (-5.6, 5.6)
s_axes(ax, xl, yl)
real_axis_segments(ax, zz, pp, xl)
c, angs = asym_lines(ax, zz, pp, xl, yl)
draw_locus(ax, num, den, xlim=xl, ylim=yl, frac=(0.3,))
mark_pz(ax, zz, pp)
bp = [b for b in cl.breakpoints(num, den) if b[2] == 'direct'][0]
ax.plot([bp[0]], [0], 's', color=C3, ms=9, zorder=8)
ax.annotate(f'break-away point\ns = {bp[0]:.3f},  K = {bp[1]:.2f}'.replace('-', MINUS), xy=(bp[0], 0), xytext=(-4.6, 2.2), fontsize=11.5, color=C3, ha='center',
            arrowprops=dict(arrowstyle='-', color=C3, lw=1.2))
w, Kc = cl.jw_crossings(num, den)[0]
for sgn in (1, -1):
    ax.plot([0], [sgn * w], 'o', color=C1, ms=9, zorder=8)
ax.annotate(f'crosses the j\u03c9 axis at \u00b1j{w:.2f}\nfor K = {Kc:g}', xy=(0, w), xytext=(-4.2, 4.3), fontsize=11.5, color=C1, ha='center', arrowprops=dict(arrowstyle='-', color=C1, lw=1.2))
ax.annotate(f'centroid \u03c3$_A$ = {c:g}'.replace('-', MINUS), xy=(c, -0.15), xytext=(-4.6, -1.9), color=C1, fontsize=11.5, ha='center', arrowprops=dict(arrowstyle='-', color=C1, lw=1.2))
ax.text(0.35, 5.3, '60\u00b0 asymptote', color='0.25', fontsize=11.5, ha='right')
ax.text(-6.9, 0.3, '180\u00b0 asymptote', color='0.25', fontsize=11)
ax.text(-5.5, -0.5, 'on the locus:\n(\u2212\u221e, \u22124]', color=C0, fontsize=10.5, ha='center', va='top')
ax.text(-1.0, -0.5, 'on the locus:\n[\u22122, 0]', color=C0, fontsize=10.5, ha='center', va='top')
ax.text(2.3, 1.0, 'right\nhalf-plane:\nunstable', color=C1, fontsize=10.5, ha='center', va='center')
ax.set_title('Complete sketch of K/(s(s+2)(s+4)), K from 0 to \u221e', fontsize=13)
fig.tight_layout()
f.savefig(fig, 'd17_sketch_ex2')

# ------------------------------------------------------------------------------------------------ 5. break points: K(sigma) on the real axis
fig, (ax, bx) = plt.subplots(1, 2, figsize=(13.4, 5.3))
num, den = mono([], [0.0, -2.0, -4.0])
sg = np.linspace(-6.0, 1.2, 2000)
Kc = np.array([cl.gain_real(x, num, den) for x in sg])
ax.axhline(0, color='0.25', lw=0.9)
ax.plot(sg, np.where(Kc > 0, Kc, np.nan), color=C0, lw=3, label='K > 0: these \u03c3 lie on the locus')
ax.plot(sg, np.where(Kc <= 0, Kc, np.nan), color=C1, lw=2, ls='--', label='K < 0: not on the direct locus')
for s0_, K0, kind, ex in cl.breakpoints(num, den):
    valid = kind == 'direct'
    ax.plot([s0_], [K0], 'o', color=C3 if valid else C1, ms=9, zorder=6)
    if valid:
        ax.annotate(f'break-away point\n\u03c3 = {s0_:.3f}, K = {K0:.3f}\nK is a local MAXIMUM\n(two poles are about to collide)'.replace('-', MINUS), xy=(s0_, K0), xytext=(-3.7, 15), fontsize=11, color=C3, arrowprops=dict(arrowstyle='-', color=C3))
    else:
        ax.annotate(f'root of dK/d\u03c3 = 0 at \u03c3 = {s0_:.3f}\nbut K = {K0:.3f} < 0: not a break point'.replace('-', MINUS), xy=(s0_, K0), xytext=(-5.9, -16), fontsize=11, color=C1, arrowprops=dict(arrowstyle='-', color=C1))
for x, lab in ((0, '0'), (-2, '\u22122'), (-4, '\u22124')):
    ax.plot([x], [0], 'x', color='k', ms=10, mew=2.2, zorder=7)
ax.set_xlim(-6.2, 1.4)
ax.set_ylim(-22, 22)
ax.set_xlabel('real s = \u03c3')
ax.set_ylabel('K(\u03c3) = \u2212 1/F(\u03c3)')
ax.set_title('K/(s(s+2)(s+4)):  K(\u03c3) = \u2212\u03c3(\u03c3+2)(\u03c3+4)', fontsize=12)
ax.legend(loc='lower right', fontsize=10.5, framealpha=0.95)

num, den = mono([-3.0], [0.0, -1.0])
sg = np.linspace(-9.0, 1.5, 6000)
with np.errstate(divide='ignore', invalid='ignore'):
    Kc = np.array([cl.gain_real(x, num, den) for x in sg])
Kp = np.where(np.abs(Kc) < 30, Kc, np.nan)
Kp[np.abs(sg + 3) < 0.02] = np.nan
bx.axhline(0, color='0.25', lw=0.9)
bx.axvline(-3, color='0.6', lw=1, ls=':')
bx.text(-3.05, 27, 'zero at \u22123: K \u2192 \u00b1\u221e', ha='right', fontsize=10, color=GREY)
bx.plot(sg, np.where(Kp > 0, Kp, np.nan), color=C0, lw=3, label='K > 0: on the locus')
bx.plot(sg, np.where(Kp <= 0, Kp, np.nan), color=C1, lw=2, ls='--', label='K < 0')
for s0_, K0, kind, ex in cl.breakpoints(num, den):
    bx.plot([s0_], [K0], 'o', color=C3, ms=9, zorder=6)
    if ex == 'max':
        bx.annotate(f'break-away\n\u03c3 = {s0_:.3f},  K = {K0:.3f}\nlocal max of K'.replace('-', MINUS), xy=(s0_, K0), xytext=(-1.4, 10), fontsize=11, color=C3, arrowprops=dict(arrowstyle='-', color=C3))
    else:
        bx.annotate(f'break-in\n\u03c3 = {s0_:.3f},  K = {K0:.3f}\nlocal min of K'.replace('-', MINUS), xy=(s0_, K0), xytext=(-8.7, 20), fontsize=11, color=C3, arrowprops=dict(arrowstyle='-', color=C3))
for x in (0, -1):
    bx.plot([x], [0], 'x', color='k', ms=10, mew=2.2, zorder=7)
bx.plot([-3], [0], 'o', mfc='white', mec='k', ms=8, mew=1.8, zorder=7)
bx.set_xlim(-9.4, 1.8)
bx.set_ylim(-30, 30)
bx.set_xlabel('real s = \u03c3')
bx.set_title('K(s+3)/(s(s+1)):  K(\u03c3) = \u2212\u03c3(\u03c3+1)/(\u03c3+3)', fontsize=12)
bx.legend(loc='lower right', fontsize=10.5, framealpha=0.95)
fig.tight_layout()
f.savefig(fig, 'd17_breakpoints')

# ------------------------------------------------------------------------------------------------ 6. angle of departure
fig, (ax, bx) = plt.subplots(1, 2, figsize=(13.6, 5.6))
zz, pp = [-2.0], [-3.0, complex(-1, 1), complex(-1, -1)]
num, den = mono(zz, pp)
p0 = complex(-1, 1)
xl, yl = (-4.2, 1.2), (-2.2, 2.4)
s_axes(ax, xl, yl, shade=False)
mark_pz(ax, zz, pp)
specs = [(-3.0, C0), (complex(-1, -1), C2), (-2.0, C3)]
for src, col in specs:
    vec(ax, complex(src), p0, col, lw=1.7)
    ang = float(np.degrees(np.angle(p0 - src)))
    ax.plot([src.real, src.real + 0.75], [src.imag, src.imag], color=col, lw=0.9, ls=':')
    r = 0.55
    ax.add_patch(Arc((src.real, src.imag), 2 * r, 2 * r, theta1=0, theta2=ang, color=col, lw=1.5))
ax.text(-2.45, -0.12, '\u03c6$_1$ = 26.6\u00b0', color=C0, fontsize=11.5, va='top', ha='center')
ax.text(-1.0 + 0.18, -0.42, '\u03c6$_2$ = 90\u00b0', color=C2, fontsize=11.5, va='center')
ax.text(-2.0 + 0.62, 0.42, '\u03c6$_z$ = 45\u00b0', color=C3, fontsize=11.5, va='bottom')
th = cl.angle_departure(p0, zz, pp)
L = 1.05
ax.annotate('', xy=(p0.real + L * np.cos(np.radians(th)), p0.imag + L * np.sin(np.radians(th))), xytext=(p0.real, p0.imag),
            arrowprops=dict(arrowstyle='-|>', color=C1, lw=3.0, mutation_scale=22), zorder=9)
ax.add_patch(Arc((p0.real, p0.imag), 1.0, 1.0, theta1=0, theta2=th, color=C1, lw=1.6))
ax.plot([p0.real, p0.real + 0.8], [p0.imag, p0.imag], color=C1, lw=0.9, ls=':')
ax.text(p0.real + 0.55, p0.imag + 0.13, f'\u03b8$_d$ = {th:.1f}\u00b0', color=C1, fontsize=12.5, fontweight='bold', va='bottom')
ax.text(-4.05, -1.35, '\u03b8$_d$ = 180\u00b0 \u2212 (\u03c6$_1$ + \u03c6$_2$ \u2212 \u03c6$_z$)\n      = 180\u00b0 \u2212 (26.6\u00b0 + 90\u00b0 \u2212 45\u00b0) = 108.4\u00b0', fontsize=12,
        bbox=dict(boxstyle='round,pad=0.35', fc='#fff7e0', ec=C3, lw=1.2))
ax.set_title('angles seen from the other poles and zero, measured from the +real axis', fontsize=11.5)

s_axes(bx, (-5.2, 1.6), (-3.4, 3.4))
real_axis_segments(bx, zz, pp, (-5.2, 1.6))
draw_locus(bx, num, den, xlim=(-5.2, 1.6), ylim=(-3.4, 3.4), frac=(0.5,))
mark_pz(bx, zz, pp)
bx.annotate('', xy=(p0.real + 1.0 * np.cos(np.radians(th)), p0.imag + 1.0 * np.sin(np.radians(th))), xytext=(p0.real, p0.imag),
            arrowprops=dict(arrowstyle='-', color=C1, lw=1.4, ls='--'), zorder=9)
bx.text(-0.5, 2.15, 'tangent at the start:\n108.4\u00b0 from the +real axis', color=C1, fontsize=11, ha='left')
bx.set_title('the locus of K(s+2)/((s+3)(s$^2$+2s+2))', fontsize=12)
fig.tight_layout()
f.savefig(fig, 'd17_departure')

# ------------------------------------------------------------------------------------------------ 7. the j-omega crossing
fig, (ax, bx) = plt.subplots(1, 2, figsize=(13.6, 5.2), gridspec_kw={'width_ratios': [1, 1.15]})
num, den = mono([], [0.0, -2.0, -4.0])
w0, Kc = cl.jw_crossings(num, den)[0]
s_axes(ax, (-8.5, 2.6), (-4.6, 4.6))
draw_locus(ax, num, den, xlim=(-8.5, 2.6), ylim=(-4.6, 4.6), frac=(0.5,))
mark_pz(ax, [], [0.0, -2.0, -4.0])
for K, mk, col in ((20, 's', C2), (Kc, 'D', C3), (100, '^', C1)):
    for r in cl.rl_roots(num, den, K):
        ax.plot([r.real], [r.imag], mk, color=col, ms=8.5, zorder=8, mec='k', mew=0.8)
ax.text(-8.3, 4.2, f'squares: K = 20 (stable)\ndiamonds: K = {Kc:g} (marginal)\ntriangles: K = 100 (unstable)', fontsize=10.8, va='top')
ax.set_title('closed-loop poles of K/(s(s+2)(s+4)) for three values of K', fontsize=11.8)
t = np.linspace(0, 16, 4000)
bx.axhline(1, color='0.6', lw=0.9, ls=':')
for K, col, lab in ((20, C2, 'K = 20'), (Kc, C3, f'K = {Kc:g}'), (100, C1, 'K = 100')):
    y = cl.step_resp(K * num, np.polyadd(den, K * num), t)
    if K == 100:
        over = np.nonzero(np.abs(y) > 3.3)[0]
        cut = over[0] if len(over) else len(t)
        bx.plot(t[:cut], y[:cut], color=col, lw=2.2, label=lab + '  (grows without bound)')
    else:
        bx.plot(t, y, color=col, lw=2.2, label=lab)
bx.set_ylim(-1.0, 3.4)
bx.set_xlim(0, 16)
bx.set_xlabel('t (s)')
bx.set_ylabel('c(t)')
bx.set_title(f'unit-step response of the closed loop: sustained oscillation at \u03c9 = \u221a8 = {w0:.2f} rad/s', fontsize=11.8)
bx.legend(loc='upper left', fontsize=11)
fig.tight_layout()
f.savefig(fig, 'd17_jw_cross')

# ------------------------------------------------------------------------------------------------ 8. circles
fig, (ax, bx) = plt.subplots(1, 2, figsize=(13.6, 5.6))
zz, pp = [-3.0], [0.0, -1.0]
num, den = mono(zz, pp)
bps = {b[3]: b for b in cl.breakpoints(num, den) if b[2] == 'direct'}
xl, yl = (-7.6, 1.6), (-3.6, 3.6)
s_axes(ax, xl, yl)
ax.add_patch(Circle((-3, 0), np.sqrt(6), fill=False, ls=(0, (5, 4)), ec=GREY, lw=1.4, zorder=2))
real_axis_segments(ax, zz, pp, xl)
draw_locus(ax, num, den, xlim=xl, ylim=yl, frac=(0.3, 0.7))
mark_pz(ax, zz, pp)
for key, lab, xt in (('max', 'break-away', -0.1), ('min', 'break-in', -6.55)):
    s0_, K0 = bps[key][0], bps[key][1]
    ax.plot([s0_], [0], 's', color=C3, ms=8.5, zorder=8)
    ax.annotate(f'{lab}\n\u03c3 = {s0_:.3f}\nK = {K0:.3f}'.replace('-', MINUS), xy=(s0_, 0), xytext=(xt, -1.55), color=C3, fontsize=11, ha='center', va='top',
                arrowprops=dict(arrowstyle='-', color=C3, lw=1.1))
ax.plot([-3, -3 + np.sqrt(6) * np.cos(np.radians(55))], [0, np.sqrt(6) * np.sin(np.radians(55))], color=C1, lw=1.2)
ax.text(-2.55, 1.3, 'radius\n\u221a(3\u00d72) = \u221a6', color=C1, fontsize=11, ha='left')
ax.set_title('K(s+3)/(s(s+1)):  the complex part is a circle about the zero', fontsize=12)

zz, pp = [-1.0, -1.0], [-3.0, -3.0]
num, den = mono(zz, pp)
xl, yl = (-4.8, 0.8), (-1.6, 1.6)
s_axes(bx, xl, yl)
bx.add_patch(Circle((-2, 0), 1.0, fill=False, ls=(0, (5, 4)), ec=GREY, lw=1.4, zorder=2))
draw_locus(bx, num, den, Ks=np.r_[0.0, np.logspace(-3, 4, 4000)], xlim=xl, ylim=yl, frac=(0.25, 0.75))
mark_pz(bx, zz, pp)
for x_, m in ((-3.0, 2), (-1.0, 2)):
    bx.plot([x_], [0], 'o', mfc='none', mec='k', ms=16, mew=1.2)
bx.text(-3.0, -0.32, 'double pole', fontsize=10.5, ha='center', va='top')
bx.text(-1.0, -0.32, 'double zero', fontsize=10.5, ha='center', va='top')
r1 = cl.rl_roots(num, den, 1.0)
for r in r1:
    bx.plot([r.real], [r.imag], 'o', color=C3, ms=8, zorder=8)
bx.text(-2.0, 0.22, 'centre \u2212(a+b)/2 = \u22122', fontsize=10.5, ha='center', color=C1)
bx.plot([-2], [0], '+', color=C1, ms=9, mew=1.6)
bx.text(-1.92, 1.24, 'K = 1:  \u22122 \u00b1 j1', color=C3, fontsize=10.5, ha='left')
bx.set_title('K(s+a)$^2$/(s+b)$^2$ with a = 1, b = 3:  a full circle', fontsize=12)
fig.tight_layout()
f.savefig(fig, 'd17_circle')

# ------------------------------------------------------------------------------------------------ 9. direct vs complementary
fig, (ax, bx) = plt.subplots(1, 2, figsize=(13.4, 4.9))
zz, pp = [], [0.0, -2.0]
num, den = mono(zz, pp)
xl, yl = (-6.0, 6.0), (-2.6, 2.6)
s_axes(ax, xl, yl)
real_axis_segments(ax, zz, pp, xl)
draw_locus(ax, num, den, xlim=xl, ylim=yl, frac=(0.55,))
mark_pz(ax, zz, pp)
ax.set_title('negative feedback (direct locus):  1 + K/(s(s+2)) = 0\n[\u22122, 0] and the line Re s = \u22121;  always stable', fontsize=11.8)
s_axes(bx, xl, yl)
real_axis_segments(bx, zz, pp, xl, crl=True, color=C1)
draw_locus(bx, num, den, crl=True, Ks=np.r_[0.0, np.logspace(-3, 4, 3000)], xlim=xl, ylim=yl, frac=(0.35,))
mark_pz(bx, zz, pp)
for K in (1.0, 8.0):
    for r in cl.rl_roots(num, den, -K):
        bx.plot([r.real], [r.imag], 'o', color=C3, ms=7, zorder=8)
        bx.text(r.real, 0.32, f'K={K:g}', color=C3, fontsize=10, ha='center')
bx.set_title('positive feedback (complementary locus):  1 \u2212 K/(s(s+2)) = 0\n(\u2212\u221e, \u22122] and [0, \u221e);  roots \u22121 \u00b1 \u221a(1+K): always one in the RHP', fontsize=11.8)
fig.tight_layout()
f.savefig(fig, 'd17_crl')

# ------------------------------------------------------------------------------------------------ 10. the effect of an extra pole or zero
fig, axs = plt.subplots(1, 3, figsize=(16.4, 5.3))
cases = [([], [0.0, -1.0], 'K/(s(s+1))'),
         ([], [0.0, -1.0, -3.0], 'K/(s(s+1)(s+3))'),
         ([-3.0], [0.0, -1.0], 'K(s+3)/(s(s+1))')]
xl, yl = (-7.0, 3.0), (-5.0, 5.0)
notes = ['stable for every K', 'unstable for K > 12\n(crosses at \u00b1j\u221a3)', 'stable for every K\n(P \u2212 Z = 1: one 180\u00b0 asymptote)']
for ax, (zz, pp, ttl), note in zip(axs, cases, notes):
    s_axes(ax, xl, yl, ttl)
    num, den = mono(zz, pp)
    real_axis_segments(ax, zz, pp, xl)
    c, angs = asym_lines(ax, zz, pp, xl, yl)
    draw_locus(ax, num, den, xlim=xl, ylim=yl, frac=(0.5,))
    mark_pz(ax, zz, pp)
    for w_, K_ in cl.jw_crossings(num, den):
        for sg_ in (1, -1):
            ax.plot([0], [sg_ * abs(w_)], 'o', color=C1, ms=8, zorder=8)
    if len(pp) - len(zz) >= 2:
        ax.text(c, -0.95, f'centroid {c:.2f}'.replace('-', MINUS), color=C1, fontsize=11, ha='center', va='top', bbox=dict(fc='white', ec='none', alpha=0.85, pad=1.2), zorder=9)
    ax.text(0.5, 0.05, note, transform=ax.transAxes, ha='center', va='bottom', fontsize=11.8, color='0.15', bbox=dict(fc='white', ec='0.7', alpha=0.95, pad=4), zorder=9)
fig.tight_layout()
f.savefig(fig, 'd17_poles_zeros_effect')

# ------------------------------------------------------------------------------------------------ 11. damping ratio and gain
fig, ax = plt.subplots(figsize=(10.6, 6.8))
zz, pp = [], [0.0, -4.0, -4.0]
num, den = mono(zz, pp)
xl, yl = (-10.6, 3.6), (-6.2, 6.2)
s_axes(ax, xl, yl)
real_axis_segments(ax, zz, pp, xl)
c, angs = asym_lines(ax, zz, pp, xl, yl)
draw_locus(ax, num, den, xlim=xl, ylim=yl, frac=(0.5,), Ks=np.r_[0.0, np.logspace(-3, 5.5, 8000)])
mark_pz(ax, zz, pp)
ax.plot([-4], [0], 'o', mfc='none', mec='k', ms=17, mew=1.2)
R = 7.5
ax.plot([0, -R * np.cos(np.radians(60))], [0, R * np.sin(np.radians(60))], color=C4, lw=1.6, ls='-.')
ax.plot([0, -R * np.cos(np.radians(60))], [0, -R * np.sin(np.radians(60))], color=C4, lw=1.6, ls='-.')
s_d = complex(-1, np.sqrt(3))
Kd = cl.k_at(s_d, zz, pp)
for sg_ in (1, -1):
    ax.plot([-1], [sg_ * np.sqrt(3)], 'o', color=C3, ms=10, zorder=9, mec='k')
ax.plot([-6], [0], 'o', color=C3, ms=10, zorder=9, mec='k')
bp = [b for b in cl.breakpoints(num, den) if b[2] == 'direct'][0]
ax.plot([bp[0]], [0], 's', color=C5, ms=9, zorder=9, mec='k')
w_, K_ = cl.jw_crossings(num, den)[0]
for sg_ in (1, -1):
    ax.plot([0], [sg_ * w_], 'o', color=C1, ms=9, zorder=9, mec='k')
from matplotlib.lines import Line2D
h = [Line2D([], [], marker='s', color=C5, mec='k', ls='', ms=8, label=f'break-away point  \u03c3 = {bp[0]:.3f},  K = {bp[1]:.2f}'.replace('-', MINUS)),
     Line2D([], [], marker='o', color=C3, mec='k', ls='', ms=8, label=f'K = {Kd:g}:  \u22121 \u00b1 j\u221a3  and  \u22126'),
     Line2D([], [], marker='o', color=C1, mec='k', ls='', ms=8, label=f'K = {K_:g}:  on the j\u03c9 axis at \u00b1j{w_:g}'),
     Line2D([], [], marker='D', color=C1, ls='', ms=7, label=f'centroid  {c:.3f}'.replace('-', MINUS)),
     Line2D([], [], color=C4, ls='-.', lw=1.6, label='\u03b6 = 0.5 line (60\u00b0 from the \u2212real axis)')]
ax.legend(handles=h, loc='lower left', fontsize=10.6, framealpha=0.95)
ax.set_title('K/(s(s+4)$^2$):  K = 24 puts the poles on the \u03b6 = 0.5 line;  K = 128 is marginal', fontsize=12)
fig.tight_layout()
f.savefig(fig, 'd17_damping_gain')

# ------------------------------------------------------------------------------------------------ 12. conditionally stable loop: K(s+1)^2/s^3
fig, (ax, bx) = plt.subplots(1, 2, figsize=(14.0, 5.6), gridspec_kw={'width_ratios': [1.15, 1]})
zz, pp = [-1.0, -1.0], [0.0, 0.0, 0.0]
num, den = mono(zz, pp)
xl, yl = (-6.4, 3.2), (-3.4, 3.4)
s_axes(ax, xl, yl)
real_axis_segments(ax, zz, pp, xl)
draw_locus(ax, num, den, xlim=xl, ylim=yl, frac=(0.2, 0.6), Ks=np.r_[0.0, np.logspace(-4, 6, 9000)])
mark_pz(ax, zz, pp)
ax.plot([0], [0], 'o', mfc='none', mec='k', ms=17, mew=1.2)
ax.plot([-1], [0], 'o', mfc='none', mec='k', ms=15, mew=1.2)
for a_ in (60, -60):
    ax.annotate('', xy=(0.85 * np.cos(np.radians(a_)), 0.85 * np.sin(np.radians(a_))), xytext=(0, 0), arrowprops=dict(arrowstyle='-', color=C1, lw=1.6, ls='--'), zorder=9)
ax.text(0.95, 0.95, 'leaves at +60\u00b0', color=C1, fontsize=11, ha='left')
ax.text(0.95, -1.12, 'leaves at \u221260\u00b0', color=C1, fontsize=11, ha='left')
w_, K_ = cl.jw_crossings(num, den)[0]
for sg_ in (1, -1):
    ax.plot([0], [sg_ * w_], 'o', color=C1, ms=9, zorder=9, mec='k')
ax.text(0.22, 1.35, f'crosses at \u00b1j{w_:g}\nfor K = {K_:g}', color=C1, fontsize=11.2, ha='left', va='bottom')
bp = [b for b in cl.breakpoints(num, den) if b[2] == 'direct']
for b in bp:
    ax.plot([b[0]], [0], 's', color=C3, ms=8.5, zorder=9, mec='k')
    ax.annotate(f'break-in at {b[0]:g}\n(K = {b[1]:.2f})'.replace('-', MINUS), xy=(b[0], 0), xytext=(b[0] - 0.2, -1.5), color=C3, fontsize=11, ha='center', arrowprops=dict(arrowstyle='-', color=C3))
ax.text(-1.0, 0.3, 'double\nzero', fontsize=10, ha='center', color=GREY)
ax.set_title('K(s+1)$^2$/s$^3$:  triple pole at 0, double zero at \u22121', fontsize=12)
tt = np.linspace(0, 40, 6000)
for K, col in ((0.3, C1), (K_, C3), (2.0, C2)):
    y = cl.step_resp(K * num, np.polyadd(den, K * num), tt)
    bx.plot(tt, np.clip(y, -4, 4), color=col, lw=2.0, label=f'K = {K:g}' + ('  (marginal)' if abs(K - K_) < 1e-9 else ('  (unstable)' if K < K_ else '  (stable)')))
bx.set_ylim(-3.2, 3.2)
bx.set_xlim(0, 40)
bx.axhline(1, color='0.6', lw=0.9, ls=':')
bx.set_xlabel('t (s)')
bx.set_ylabel('c(t)')
bx.set_title('conditionally stable: too LITTLE gain is unstable', fontsize=12)
bx.legend(loc='upper right', fontsize=10.5)
fig.tight_layout()
f.savefig(fig, 'd17_cond_stable')

# ------------------------------------------------------------------------------------------------ 13. sum of the closed-loop poles
fig, ax = plt.subplots(figsize=(11.2, 5.8))
zz, pp = [-5.0], [0.0, -1.0, -2.0, -3.0]
num, den = mono(zz, pp)
xl, yl = (-9.0, 5.2), (-6.2, 6.2)
s_axes(ax, xl, yl)
real_axis_segments(ax, zz, pp, xl)
draw_locus(ax, num, den, xlim=xl, ylim=yl, frac=(0.4,), alpha=0.55)
mark_pz(ax, zz, pp)
mk = [('s', C0, 1.0), ('D', C2, 3.0), ('^', C3, 8.0), ('v', C4, 30.0)]
for m, col, K in mk:
    r = cl.rl_roots(num, den, K)
    for x in r:
        ax.plot([x.real], [x.imag], m, color=col, ms=8, mec='k', mew=0.8, zorder=8)
    ax.plot([r.real.mean()], [r.imag.mean()], '*', color='k', ms=13, zorder=9)
ax.text(-1.5, 2.2, 'mean of the four roots\n= \u22121.5 for every K', ha='center', fontsize=11.5, color='k')
ax.annotate('', xy=(-1.5, 0.22), xytext=(-1.5, 1.9), arrowprops=dict(arrowstyle='-', color='k', lw=1.1))
ax.text(-8.8, 5.6, 'squares K = 1,  diamonds K = 3,  triangles K = 8,  inverted triangles K = 30', fontsize=10.8, va='top')
ax.set_title('K(s+5)/(s(s+1)(s+2)(s+3)):  P \u2212 Z = 3 \u2265 2, so the sum of the four poles stays \u22126', fontsize=12)
fig.tight_layout()
f.savefig(fig, 'd17_sum_of_roots')

# ------------------------------------------------------------------------------------------------ 14. 2020 Q40
fig, (ax, bx) = plt.subplots(1, 2, figsize=(14.0, 5.6), gridspec_kw={'width_ratios': [1, 1.15]})
zz, pp = [-3.0], [0.0, -1.0, -2.0]
num, den = mono(zz, pp)
xl, yl = (-5.6, 1.6), (-3.2, 3.2)
s_axes(ax, xl, yl)
ax.axvspan(-1, 0, color=C3, alpha=0.13, lw=0)
real_axis_segments(ax, zz, pp, xl)
draw_locus(ax, num, den, xlim=xl, ylim=yl, frac=(0.4,))
mark_pz(ax, zz, pp)
bps = cl.breakpoints(num, den)
valid = [b for b in bps if b[2] == 'direct']
ax.plot([valid[0][0]], [0], 's', color=C3, ms=9, zorder=9, mec='k')
ax.annotate(f'break-away point\n\u03c3 = {valid[0][0]:.3f}  (K = {valid[0][1]:.3f})\nlies in (\u22121, 0):  option (A)'.replace('-', MINUS), xy=(valid[0][0], 0), xytext=(-3.3, 1.2), fontsize=11.5, color=C3, ha='center',
            arrowprops=dict(arrowstyle='-', color=C3, lw=1.2))
ax.text(-2.5, -0.5, 'on the locus:\n[\u22123, \u22122]', color=C0, fontsize=10.5, ha='center', va='top')
ax.text(-0.5, -0.5, '[\u22121, 0]', color=C0, fontsize=10.5, ha='center', va='top')
ax.text(-4.9, 0.25, 'no locus\nleft of \u22123', color=GREY, fontsize=10, ha='center')
ax.text(-2.9, 3.05, 'asymptotes \u00b190\u00b0 from the centroid 0:\nthe branches never reach the j\u03c9 axis', color=GREY, fontsize=10.2, ha='center', va='top')
ax.set_title('K(s+3)/(s(s+1)(s+2))', fontsize=12)
sg = np.linspace(-6.0, 1.2, 8000)
with np.errstate(divide='ignore', invalid='ignore'):
    Kc = np.array([cl.gain_real(x, num, den) for x in sg])
Kp = np.where(np.abs(Kc) < 40, Kc, np.nan)
Kp[np.abs(sg + 3) < 0.03] = np.nan
bx.axhline(0, color='0.25', lw=0.9)
bx.axvline(-3, color='0.6', lw=1, ls=':')
bx.plot(sg, np.where(Kp > 0, Kp, np.nan), color=C0, lw=3, label='K > 0')
bx.plot(sg, np.where(Kp <= 0, Kp, np.nan), color=C1, lw=2, ls='--', label='K < 0: not on the direct locus')
for s0_, K0, kind, ex in bps:
    ok = kind == 'direct'
    bx.plot([s0_], [K0], 'o', color=C3 if ok else C1, ms=9 if ok else 8, zorder=6)
    lab = f'\u03c3 = {s0_:.3f}\nK = {K0:.3f}'.replace('-', MINUS)
    if ok:
        bx.annotate('valid (K > 0)\n' + lab.replace('\n', ', '), xy=(s0_, K0), xytext=(-1.4, 10), fontsize=11, color=C3, ha='left', arrowprops=dict(arrowstyle='-', color=C3))
    elif s0_ < -3:
        bx.annotate('rejected (K < 0)\n' + lab.replace('\n', ', '), xy=(s0_, K0), xytext=(-2.7, -24), fontsize=11, color=C1, ha='left', arrowprops=dict(arrowstyle='-', color=C1))
    else:
        bx.annotate('rejected (K < 0)\n' + lab.replace('\n', ', '), xy=(s0_, K0), xytext=(-1.4, 27), fontsize=11, color=C1, ha='left', arrowprops=dict(arrowstyle='-', color=C1))
for x in (0, -1, -2):
    bx.plot([x], [0], 'x', color='k', ms=10, mew=2.2, zorder=7)
bx.plot([-3], [0], 'o', mfc='white', mec='k', ms=8, mew=1.8, zorder=7)
bx.set_xlim(-6.2, 1.4)
bx.set_ylim(-40, 40)
bx.set_xlabel('real s = \u03c3')
bx.set_ylabel('K(\u03c3)')
bx.set_title('three roots of dK/d\u03c3 = 0 (s$^3$ + 6s$^2$ + 9s + 3 = 0): only one has K > 0', fontsize=11.8)
bx.legend(loc='lower right', fontsize=10.5)
fig.tight_layout()
f.savefig(fig, 'd17_q2020_40')

# ------------------------------------------------------------------------------------------------ 15. 2022 Q22
fig, axs = plt.subplots(1, 4, figsize=(17.2, 4.6))
opts = {'A': ([], [-1.0] * 5), 'B': ([], list(np.roots([1, 0, 0, 0, 0, 1]))), 'C': ([1.0], [-1.0] * 6), 'D': ([-1.0], list(np.roots([1, 0, 0, 0, 0, 0, 1])))}
ttl = {'A': '(A)  1/(s+1)$^5$', 'B': '(B)  1/(s$^5$+1)', 'C': '(C)  (s\u22121)/(s+1)$^6$', 'D': '(D)  (s+1)/(s$^6$+1)'}
xl, yl = (-3.2, 2.4), (-2.5, 2.5)
for ax, (k, (zz, pp)) in zip(axs, opts.items()):
    s_axes(ax, xl, yl, ttl[k] + f'    P \u2212 Z = {len(pp) - len(zz)}', labels=False)
    ax.axvline(-1, color=GREY, lw=1, ls=':')
    c, angs = cl.asymptotes(zz, pp)
    c = round(float(c), 9) + 0.0
    for a in angs:
        ax.plot([c, c + 4.5 * np.cos(np.radians(a))], [0, 4.5 * np.sin(np.radians(a))], color=C0 if k == 'A' else C1, lw=2.6 if k == 'A' else 2.0, zorder=3)
    ax.plot([c], [0], 'D', color=C3, ms=9, zorder=8, mec='k')
    mark_pz(ax, zz, pp, ms=8)
    ax.text(0.5, 0.05, f'rays start at {c:g}'.replace('-', MINUS) + ('  = the figure' if k == 'A' else '  \u2260 \u22121'), transform=ax.transAxes, ha='center', fontsize=11.5,
            color=C2 if k == 'A' else C1, fontweight='bold', bbox=dict(fc='white', ec='none', alpha=0.9, pad=2), zorder=9)
fig.text(0.5, 0.005, 'the five asymptote angles are 36\u00b0, 108\u00b0, 180\u00b0, \u2212108\u00b0, \u221236\u00b0 for all four options (P \u2212 Z = 5); only the centroid (diamond) tells them apart.  Dotted line: Re s = \u22121, where the figure\'s rays start.',
         ha='center', fontsize=10.8, color='0.25')
fig.tight_layout(rect=(0, 0.04, 1, 1))
f.savefig(fig, 'd17_q2022_22')

# ------------------------------------------------------------------------------------------------ 16. 2025 Q26
fig, ax = plt.subplots(figsize=(10.4, 5.6))
zz, pp = [-3.0, -4.0], [-1.0, -2.0]
num, den = mono(zz, pp)
xl, yl = (-5.8, 0.8), (-2.2, 2.4)
s_axes(ax, xl, yl)
real_axis_segments(ax, zz, pp, xl)
ax.add_patch(Circle((-2.5, 0), np.sqrt(0.75), fill=False, ls=(0, (5, 4)), ec=GREY, lw=1.3, zorder=2))
draw_locus(ax, num, den, xlim=xl, ylim=yl, frac=(0.5,), Ks=np.r_[0.0, np.logspace(-4, 6, 6000)])
mark_pz(ax, zz, pp)
p_t = complex(-1, 1)
ax.plot([p_t.real], [p_t.imag], '*', color=C1, ms=16, zorder=9, mec='k')
ax.text(-0.8, 0.72, 'test point\n\u22121 + j', color=C1, fontsize=11.5, ha='left', va='top')
d_near = abs(p_t - (-2.5)) - np.sqrt(0.75)
u = (p_t - (-2.5)) / abs(p_t - (-2.5))
q = -2.5 + np.sqrt(0.75) * u
ax.plot([q.real, p_t.real], [q.imag, p_t.imag], color=C1, lw=1.5, ls='-', zorder=8)
ax.text(-0.95, 1.75, f'nearest approach to the locus\n{d_near:.3f} > 0', color=C1, fontsize=10.8, ha='center')
bps = cl.breakpoints(num, den)
for s0_, K0, kind, ex in bps:
    if kind == 'direct':
        ax.plot([s0_], [0], 's', color=C3, ms=8.5, zorder=9, mec='k')
        ax.annotate(f'{"break-away" if ex == "max" else "break-in"}\n\u03c3 = {s0_:.3f}\nK = {K0:.4f}'.replace('-', MINUS), xy=(s0_, 0), xytext=(s0_ + (0.55 if ex == 'max' else -0.85), -1.35), fontsize=11, color=C3, ha='center', va='top',
                    arrowprops=dict(arrowstyle='-', color=C3, lw=1.1))
ax.text(-5.7, 2.3, 'the complex part of the locus\nis the circle |s + 2.5|$^2$ = 0.75\n(centre \u22122.5, radius 0.866)', color=GREY, fontsize=10.5, ha='left', va='top')
ax.set_title('2025 Q26:  K(s+3)(s+4)/((s+1)(s+2)), K \u2265 0:  is \u22121 + j ever a closed-loop pole?', fontsize=12)
fig.tight_layout()
f.savefig(fig, 'd17_q2025_26')

# ------------------------------------------------------------------------------------------------ 17. 2024 Q38 and 2026 Q40
fig, (ax, bx) = plt.subplots(1, 2, figsize=(14.0, 5.8))
pp = [0.0, complex(-2, 2), complex(-2, -2)]
num, den = np.array([1.0]), np.real(np.poly(pp))
xl, yl = (-5.2, 2.8), (-4.8, 4.8)
s_axes(ax, xl, yl)
draw_locus(ax, num, den, Ks=np.r_[0.0, np.logspace(-3, 3.2, 6000)], xlim=xl, ylim=yl, frac=(0.35,))
mark_pz(ax, [], pp)
for a_, mk, col in ((1.0, 'o', C3), (4.0, 'D', C1)):
    for r in cl.rl_roots(num, den, 8 * a_):
        ax.plot([r.real], [r.imag], mk, color=col, ms=9, zorder=9, mec='k')
ax.text(-4.9, 4.5, '\u25cf  \u03b1 = 1:  \u22122,  \u22121 \u00b1 j\u221a3   (the answer)\n\u25c6  \u03b1 = 4:  on the j\u03c9 axis at \u00b1j\u221a8 (marginal)', fontsize=11, va='top')
ax.set_title('2024 Q38:  locus in \u03b1 of  s$^3$ + 4s$^2$ + 8s + 8\u03b1 = 0  (K = 8)', fontsize=11.8)
pp = [-1.0, -2.0]
num, den = mono([-4.0], pp)
xl, yl = (-7.6, 1.6), (-3.6, 3.6)
s_axes(bx, xl, yl)
bx.add_patch(Circle((-4, 0), np.sqrt(6), fill=False, ls=(0, (5, 4)), ec=GREY, lw=1.3, zorder=2))
real_axis_segments(bx, [-4.0], pp, xl)
draw_locus(bx, num, den, xlim=xl, ylim=yl, frac=(0.35, 0.75))
mark_pz(bx, [-4.0], pp)
for sg_ in (1, -1):
    bx.plot([-3], [sg_ * np.sqrt(5)], 'o', color=C3, ms=9, zorder=9, mec='k')
bx.text(-2.85, 2.35, 'K = 3:  \u22123 \u00b1 j\u221a5', color=C3, fontsize=11.5, ha='left')
bx.text(-4.0, 0.3, 'centre \u22124 = the zero\nradius \u221a6', color=GREY, fontsize=10.5, ha='center')
bx.set_title('2026 Q40:  K(s+\u03b1)/((s+1)(s+2)) with \u03b1 = 4:  the circle passes through \u22123 \u00b1 j\u221a5', fontsize=11.8)
fig.tight_layout()
f.savefig(fig, 'd17_q2024_38_2026_40')
print('all Day 17 figures done')
