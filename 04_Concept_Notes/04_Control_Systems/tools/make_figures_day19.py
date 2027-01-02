"""Regenerates every Day 19 figure in ../figures (prefix d19_).   Needs: matplotlib numpy scipy schemdraw pillow

Every curve is computed (control_lib: state-space helpers, margins, step responses; scipy: matrix exponential); every frequency,
margin, gain and angle printed on a figure is computed by control_lib or by the formula shown next to it (none of the plotted numbers
is typed in). The figures of the past-year questions are MINE, redrawn from the page images; they keep the values, not the pixels.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
sys.path.insert(0, HERE)

import matplotlib.pyplot as plt
import numpy as np
import schemdraw.elements as e
from scipy import signal
from scipy.integrate import solve_ivp
from fig_helpers import COLORS, Figs

import control_lib as cl
from ctl_draw import BD, SFGD

f = Figs(os.path.join(HERE, '..', 'figures'))
C0, C1, C2, C3, C4, C5 = COLORS
GREY = '0.45'
MINUS = '\u2212'
DEG = '\u00b0'
OHM = '\u03a9'


def pjw(p, w):
    return np.polyval(p, 1j * np.asarray(w, float))


# ------------------------------------------------------------------------------------------------ 1. the state model: block diagram and the RLC circuit
fig, ax = plt.subplots(figsize=(11.0, 4.4))
bd = BD(ax, (-0.2, 11.2), (-0.6, 4.3), fs=13)
Bb = bd.block(1.75, 2.0, 'B', w=1.1, h=0.8)
s1 = bd.summer(3.3, 2.0, signs={'l': '+', 'b': '+'})
It = bd.block(5.1, 2.0, '1/s', w=1.2, h=0.8)
dotx = bd.dot(6.7, 2.0)
Cb = bd.block(7.8, 2.0, 'C', w=1.1, h=0.8)
s2 = bd.summer(9.3, 2.0, signs={'l': '+', 't': '+'})
bd.line([(0.0, 2.0), Bb['l']], label='u', lpos=(0.2, 2.16))
bd.line([Bb['r'], s1['l']])
bd.line([s1['r'], It['l']], label='\u1e8b', lpos=(4.05, 2.12))
bd.line([It['r'], (6.7, 2.0)], label='x', lpos=(6.15, 2.12))
bd.line([(6.7, 2.0), Cb['l']])
bd.line([Cb['r'], s2['l']])
bd.line([s2['r'], (10.6, 2.0)], label='y', lpos=(10.1, 2.12))
Ab = bd.block(5.1, 0.35, 'A', w=1.1, h=0.8)
bd.line([(6.7, 2.0), (6.7, 0.35), Ab['r']])
bd.line([Ab['l'], (3.3, 0.35), s1['b']])
dotu = bd.dot(0.6, 2.0)
Db = bd.block(5.1, 3.55, 'D', w=1.1, h=0.8)
bd.line([(0.6, 2.0), (0.6, 3.55), Db['l']])
bd.line([Db['r'], (9.3, 3.55), s2['t']])
bd.text(5.5, -0.5, '\u1e8b = A x + B u          y = C x + D u', fs=13)
f.savefig(fig, 'd19_state_block')

d = f.new(unit=2.6, fontsize=13)
src = d.add(e.SourceV().up())
d.add(e.Label().at((src.center[0] - 0.6, src.center[1])).label('$v_i$', loc='center'))
d.add(e.Resistor().right().label('$R$', loc='top'))
ind = d.add(e.Inductor().right().label('$L$', loc='top'))
d.add(e.Label().at((ind.center[0], ind.center[1] - 0.42)).label('$i_L\\rightarrow$', loc='center'))
d.add(e.Dot())
d.push()
d.add(e.Line().right(1.0))
d.add(e.Dot(open=True).label('$v_o = v_C$', loc='right'))
d.pop()
cap = d.add(e.Capacitor().down())
d.add(e.Label().at((cap.center[0] + 0.45, cap.center[1])).label('$C$', loc='center'))
d.add(e.Label().at((cap.center[0] - 0.55, cap.center[1])).label('$v_C$', loc='center'))
d.add(e.Label().at((cap.center[0] - 0.55, cap.center[1] + 0.42)).label('+', loc='center'))
d.add(e.Label().at((cap.center[0] - 0.55, cap.center[1] - 0.42)).label('\u2212', loc='center'))
d.add(e.Line().left(2 * 2.6))
f.save(d, 'd19_rlc_circuit')

# ------------------------------------------------------------------------------------------------ 2. signal-flow graph of the controllable canonical form
fig, ax = plt.subplots(figsize=(12.6, 5.0))
sg = SFGD(ax, (-0.6, 11.0), (-4.0, 2.4), fs=13)
X = {'u': 0.0, 'dx3': 1.9, 'x3': 3.8, 'x2': 5.7, 'x1': 7.6, 'y': 9.9}
sg.node('u', X['u'], 0.0, 'u', 'tl')
sg.node('dx3', X['dx3'], 0.0, '\u1e8b\u2083', 'tl')
sg.node('x3', X['x3'], 0.0, 'x\u2083', 'tl')
sg.node('x2', X['x2'], 0.0, 'x\u2082', 'tl')
sg.node('x1', X['x1'], 0.0, 'x\u2081', 'tl')
sg.node('y', X['y'], 0.0, 'y', 'tr')
sg.branch('u', 'dx3', '1')
sg.branch('dx3', 'x3', '1/s')
sg.branch('x3', 'x2', '1/s')
sg.branch('x2', 'x1', '1/s')
sg.branch('x1', 'y', 'b\u2080')
sg.branch('x2', 'y', 'b\u2081', rad=-0.30, loff=0.0)
sg.branch('x3', 'y', 'b\u2082', rad=-0.50, loff=0.0)
sg.branch('x3', 'dx3', f'{MINUS}a\u2082', rad=-0.38, loff=0.0)
sg.branch('x2', 'dx3', f'{MINUS}a\u2081', rad=-0.62, loff=0.0)
sg.branch('x1', 'dx3', f'{MINUS}a\u2080', rad=-0.86, loff=0.0)
sg.text(5.0, -3.75, 'x\u2081\u2032 = x\u2082,   x\u2082\u2032 = x\u2083,   x\u2083\u2032 = \u2212a\u2080x\u2081 \u2212 a\u2081x\u2082 \u2212 a\u2082x\u2083 + u,   y = b\u2080x\u2081 + b\u2081x\u2082 + b\u2082x\u2083', fs=12)
f.savefig(fig, 'd19_ccf_sfg')


# ------------------------------------------------------------------------------------------------ 3. 2021 Q33: the circuit and its two decoupled first-order loops
d = f.new(unit=2.6, fontsize=13)
src = d.add(e.SourceI().up())
d.add(e.Label().at((src.center[0] - 0.65, src.center[1])).label('$i_s$', loc='center'))
d.add(e.Line().right(0.7))
d.add(e.Dot())
d.push()
d.add(e.Line().up(1.1))
ind = d.add(e.Inductor().right())
d.add(e.Label().at((ind.center[0], ind.center[1] + 0.45)).label('$L$ = 1 H', loc='center'))
d.add(e.Label().at((ind.center[0], ind.center[1] - 0.45)).label('$i_L\\rightarrow$', loc='center'))
d.add(e.Line().down(1.1))
d.pop()
r1 = d.add(e.Resistor().right())
d.add(e.Label().at((r1.center[0], r1.center[1] - 0.66)).label('$R_1$ = 1 \u03a9', loc='center'))
xb, yb = d.here
d.add(e.Dot())
d.add(e.Label().at((xb + 1.0, yb + 0.32)).label('$v_o$', loc='center'))
d.push()
cap = d.add(e.Capacitor().down())
d.add(e.Label().at((cap.center[0] + 1.05, cap.center[1])).label('$C$ = 1 F', loc='center'))
d.add(e.Label().at((cap.center[0] - 0.8, cap.center[1])).label('$v_C$', loc='center'))
d.add(e.Label().at((cap.center[0] - 0.8, cap.center[1] + 0.45)).label('+', loc='center'))
d.add(e.Label().at((cap.center[0] - 0.8, cap.center[1] - 0.45)).label('\u2212', loc='center'))
d.add(e.Dot())
d.pop()
d.add(e.Line().right(3.3))
d.add(e.Dot())
r2 = d.add(e.Resistor().down())
d.add(e.Label().at((r2.center[0] + 1.2, r2.center[1])).label('$R_2$ = 1 \u03a9', loc='center'))
d.add(e.Line().tox(src.start))
f.panel(d, 'q33_circuit')

fig, ax = plt.subplots(figsize=(6.4, 3.7))
bd = BD(ax, (-0.3, 9.3), (-0.3, 5.0), fs=12)
bd.dot(0.9, 2.5)
bd.line([(0.0, 2.5), (0.9, 2.5)], arrow=False, label='$i_s$', lpos=(0.35, 2.68))
T1 = bd.block(4.0, 3.9, '$i_L$:  $(R_1/L)/(s + R_1/L)$\n$= 1/(s + 1)$', w=3.7, h=1.05, fs=11)
T2 = bd.block(4.0, 1.1, '$v_o$:  $R_2/(R_2 C s + 1)$\n$= 1/(s + 1)$', w=3.7, h=1.05, fs=11)
bd.line([(0.9, 2.5), (0.9, 3.9), T1['l']])
bd.line([(0.9, 2.5), (0.9, 1.1), T2['l']])
bd.line([T1['r'], (7.3, 3.9)], label='$i_L$', lpos=(6.55, 4.05))
ax.plot([7.55], [3.9], marker='x', color=COLORS[1], ms=13, mew=3.0, zorder=6)
bd.text(7.4, 3.2, 'dead end: $i_L$ never\nreaches $v_o$', fs=11, color=COLORS[1])
bd.line([T2['r'], (8.6, 1.1)], label='$v_o$', lpos=(7.3, 1.26))
f.panel_fig(fig, 'q33_model')
f.hstack(['q33_circuit', 'q33_model'], 'd19_q2021_33',
         captions=['2021 Q33 (my redraw of the circuit): the two states\nare the inductor current and the capacitor voltage',
                   'the same circuit as two separate first-order loops:\nthe inductor current never reaches the output'])
f.cleanup()


# ------------------------------------------------------------------------------------------------ 4. the state transition matrix and the phase plane
def path_arrow(ax, xy, frac, color, size=15, z_order=6):
    """Arrow head at the fraction `frac` of the arc length of the polyline xy (an N x 2 array), pointing along the motion."""
    seg = np.hypot(*np.diff(xy, axis=0).T)
    cum = np.r_[0, np.cumsum(seg)]
    k = int(np.searchsorted(cum, frac * cum[-1]))
    k = min(max(k, 1), len(xy) - 2)
    ax.annotate('', xy=tuple(xy[k + 1]), xytext=tuple(xy[k - 1]), arrowprops=dict(arrowstyle='-|>', color=color, lw=0, mutation_scale=size), zorder=z_order)


A5 = np.array([[0, 1], [-2, -3.0]])
fig, (ax, bx) = plt.subplots(1, 2, figsize=(13.4, 5.6), gridspec_kw={'width_ratios': [1.0, 1.0]})
tt = np.linspace(0, 5, 1001)
Ph = np.array([cl.stm(A5, t) for t in tt])
names = [('\u03c6\u2081\u2081', 0, 0, C0, '2e\u207b\u1d57 \u2212 e\u207b\u00b2\u1d57'), ('\u03c6\u2081\u2082', 0, 1, C2, 'e\u207b\u1d57 \u2212 e\u207b\u00b2\u1d57'),
         ('\u03c6\u2082\u2081', 1, 0, C1, f'{MINUS}2e\u207b\u1d57 + 2e\u207b\u00b2\u1d57'), ('\u03c6\u2082\u2082', 1, 1, C3, f'{MINUS}e\u207b\u1d57 + 2e\u207b\u00b2\u1d57')]
for nm_, i, j, col, expr in names:
    ax.plot(tt, Ph[:, i, j], color=col, lw=2.6, label=f'{nm_}(t) = {expr}')
ax.axhline(0, color='0.3', lw=0.8)
ax.plot([0, 0], [1, 1], 'o', color='k', ms=6)
ax.annotate('\u03c6(0) = I:\n\u03c6\u2081\u2081 = \u03c6\u2082\u2082 = 1,  \u03c6\u2081\u2082 = \u03c6\u2082\u2081 = 0', xy=(0, 1), xytext=(1.3, 1.08), fontsize=11, arrowprops=dict(arrowstyle='->', color='k'))
ax.set_xlabel('t (s)')
ax.set_ylabel('entries of e\u1d2c\u1d57')
ax.set_ylim(-1.3, 1.45)
ax.set_title('e^(At) for A = [[0, 1], [\u22122, \u22123]]: every entry is a\nmix of e\u207b\u1d57 and e\u207b\u00b2\u1d57 (the two modes)', fontsize=12)
ax.legend(loc='lower right', fontsize=10.5)

lam, V = np.linalg.eig(A5)
lam, V = lam.real, V.real                            # real eigenvalues: numpy may still return a complex dtype
order = np.argsort(-lam)
lam, V = lam[order], V[:, order]
v1, v2 = V[:, 0] / V[0, 0], V[:, 1] / V[0, 1]           # normalised so the first component is 1: [1, -1] and [1, -2]
tq = np.linspace(0, 6, 1500)
for ang in np.linspace(0, 2 * np.pi, 13)[:-1]:
    x0 = 1.6 * np.array([np.cos(ang), np.sin(ang)])
    X = np.array([cl.stm(A5, t) @ x0 for t in tq])
    bx.plot(X[:, 0], X[:, 1], color='0.62', lw=1.3, zorder=2)
    path_arrow(bx, X, 0.2, '0.45', size=12)
for v_, col, lbl in ((v1, C1, f'eigenvector for \u03bb = {lam[0].real:.0f}:  [1, {v1[1]:.0f}]'), (v2, C2, f'eigenvector for \u03bb = {lam[1].real:.0f}:  [1, {v2[1]:.0f}]')):
    s_ = np.linspace(-2.0, 2.0, 5)
    bx.plot(s_ * v_[0], s_ * v_[1], color=col, lw=2.6, zorder=3, label=lbl)
    for sgn in (-1, 1):
        X = np.array([cl.stm(A5, t) @ (sgn * 1.7 * v_) for t in tq])
        path_arrow(bx, X, 0.32, col, size=16)
x0w = np.array([1.0, 0.0])
Xw = np.array([cl.stm(A5, t) @ x0w for t in tq])
bx.plot(Xw[:, 0], Xw[:, 1], color=C0, lw=3.4, zorder=5, label='x(0) = [1, 0]:  x(t) = \u03c6(t) x(0)')
bx.plot([1.0], [0.0], 'o', color=C0, ms=9, zorder=6)
path_arrow(bx, Xw, 0.35, C0, size=18)
bx.plot([0], [0], 'k+', ms=12, mew=2.5)
bx.set_xlim(-2.3, 2.3)
bx.set_ylim(-2.3, 2.3)
bx.set_aspect('equal')
bx.set_xlabel('x\u2081')
bx.set_ylabel('x\u2082')
bx.legend(loc='upper left', fontsize=10.5, framealpha=1.0)
bx.set_title('phase plane: a state that starts on an eigenvector stays on it;\nall others bend towards the slow mode (\u03bb = \u22121)', fontsize=12)
f.savefig(fig, 'd19_stm_phase')

# ------------------------------------------------------------------------------------------------ 5. modal form (2023 Q43) and the saddle of 2026 Q11
fig, (ax, bx) = plt.subplots(1, 2, figsize=(13.4, 5.6))
alpha_ = np.linalg.solve(np.column_stack([v1, v2]), x0w)       # x(0) = alpha1 v1 + alpha2 v2
ax.set_aspect('equal')
ax.set_xlim(-1.7, 3.0)
ax.set_ylim(-2.9, 2.5)
ax.axhline(0, color='0.85', lw=0.8)
ax.axvline(0, color='0.85', lw=0.8)
for t_show, col, ls_, lw_ in ((0.0, 'k', '-', 2.6), (0.5, C4, '--', 2.2)):
    a1_, a2_ = alpha_[0] * math.exp(lam[0].real * t_show), alpha_[1] * math.exp(lam[1].real * t_show)
    p1, p2 = a1_ * v1, a2_ * v2
    tag = 't = 0' if t_show == 0 else f't = {t_show}'
    ax.annotate('', xy=tuple(p1), xytext=(0, 0), arrowprops=dict(arrowstyle='-|>', color=C1, lw=lw_, ls=ls_, shrinkA=0, shrinkB=0, mutation_scale=16))
    ax.annotate('', xy=tuple(p2), xytext=(0, 0), arrowprops=dict(arrowstyle='-|>', color=C2, lw=lw_, ls=ls_, shrinkA=0, shrinkB=0, mutation_scale=16))
    ax.plot([p1[0], (p1 + p2)[0]], [p1[1], (p1 + p2)[1]], color='0.5', lw=1.2, ls=':')
    ax.plot([p2[0], (p1 + p2)[0]], [p2[1], (p1 + p2)[1]], color='0.5', lw=1.2, ls=':')
    ax.annotate('', xy=tuple(p1 + p2), xytext=(0, 0), arrowprops=dict(arrowstyle='-|>', color=col, lw=lw_ + 0.6, ls=ls_, shrinkA=0, shrinkB=0, mutation_scale=18))
    ax.plot(*(p1 + p2), 'o', color=col, ms=8)
    ax.text(p1[0] + (0.25 if t_show else 0.1), p1[1] + (0.05 if t_show else -0.12), f'{a1_:.3f} v\u2081' if t_show else f'\u03b1\u2081 v\u2081 = {a1_:.0f} v\u2081', color=C1, fontsize=11, ha='left', va='center' if t_show else 'top')
    ax.text(p2[0] + 0.05, p2[1] + 0.08, f'{a2_:.3f} v\u2082' if t_show else f'\u03b1\u2082 v\u2082 = {MINUS}{abs(a2_):.0f} v\u2082', color=C2, fontsize=11, ha='left', va='bottom')
    xv = p1 + p2
    ax.text(xv[0] + 0.07, xv[1] + (0.05 if t_show == 0 else 0.07), f'x({t_show:g}) = [{xv[0]:.3f}, {xv[1]:.3f}]' if t_show else 'x(0) = [1, 0]', color=col, fontsize=11, ha='left', va='bottom')
ax.text(-1.6, -2.55, f'v\u2081 = [1, {v1[1]:.0f}] (\u03bb\u2081 = {lam[0].real:.0f}),   v\u2082 = [1, {v2[1]:.0f}] (\u03bb\u2082 = {lam[1].real:.0f})', fontsize=11, va='top')
ax.set_xlabel('x\u2081')
ax.set_ylabel('x\u2082')
ax.set_title('2023 Q43:  x(t) = \u03a3 \u03b1\u1d62 e^(\u03bb\u1d62 t) v\u1d62,   \u03b1 from x(0) = \u03a3 \u03b1\u1d62 v\u1d62\n(each modal component shrinks at its own rate)', fontsize=12)

A26 = np.diag([1.0, -2.0])
bx.set_aspect('equal')
bx.set_xlim(-0.2, 3.6)
bx.set_ylim(-0.2, 2.6)
bx.axhline(0, color='0.3', lw=1.0)
bx.axvline(0, color='0.3', lw=1.0)
for y0 in (0.25, 0.5, 1.0, 1.6, 2.2):
    tq2 = np.linspace(0, 2.6, 800)
    X = np.array([cl.stm(A26, t) @ np.array([0.0 if y0 is None else 1.0, y0]) for t in tq2])
    X = X[(X[:, 0] < 3.6) & (X[:, 1] < 2.6)]
    bx.plot(X[:, 0], X[:, 1], color='0.62', lw=1.3)
tq2 = np.linspace(0, 1.3, 600)
Xw26 = np.array([cl.stm(A26, t) @ np.array([1.0, 1.0]) for t in tq2])
bx.plot(Xw26[:, 0], Xw26[:, 1], color=C0, lw=3.4, label='w(t) = [e\u1d57, e\u207b\u00b2\u1d57] from w(0) = [1, 1]', zorder=5)
bx.plot([1.0], [1.0], 'o', color=C0, ms=9, zorder=6)
path_arrow(bx, Xw26, 0.5, C0, size=18)
dw0 = A26 @ np.array([1.0, 1.0])
bx.annotate('', xy=(1.0 + 0.6 * dw0[0], 1.0 + 0.6 * dw0[1]), xytext=(1.0, 1.0), arrowprops=dict(arrowstyle='-|>', color=C1, lw=2.4, shrinkA=0, shrinkB=0, mutation_scale=16), zorder=7)
bx.text(2.0, 2.05, f'\u1e87(0) = A w(0) = [{dw0[0]:.0f}, {MINUS}{abs(dw0[1]):.0f}]:\nthe row sums of A must be {dw0[0]:.0f} and {MINUS}{abs(dw0[1]):.0f},\nwhich only option (A) gives', color=C1, fontsize=11, ha='left', va='top')
bx.set_xlabel('w\u2081 (component along u\u2093)')
bx.set_ylabel('w\u2082 (component along u\u1d67)')
bx.legend(loc='upper right', fontsize=10.5)
bx.set_title('2026 Q11 (saddle): one growing mode e\u1d57 along u\u2093,\none decaying mode e\u207b\u00b2\u1d57 along u\u1d67', fontsize=12)
f.savefig(fig, 'd19_q2023_q2026')

# ------------------------------------------------------------------------------------------------ 6. the reachable set tells what controllability means
Tq = 3.0
grid = np.linspace(0, Tq, 3001)


def gram_T(A, B):
    """Finite-horizon controllability Gramian W(T) = integral of e^(A tau) B B^T e^(A^T tau) over [0, T] (trapezoid rule)."""
    E = np.array([cl.stm(A, t) @ B for t in grid])                    # shape (N, n, 1)
    W = np.einsum('kij,klj->kil', E, E)
    return np.trapezoid(W, grid, axis=0)


def reach_panel(ax, A, B, title, rng_):
    W = gram_T(A, B)
    w, U = np.linalg.eigh((W + W.T) / 2)
    Rm = U @ np.diag(np.sqrt(np.clip(w, 0, None)))
    th = np.linspace(0, 2 * np.pi, 400)
    bd_ = Rm @ np.array([np.cos(th), np.sin(th)])
    ax.fill(bd_[0], bd_[1], color=C0, alpha=0.16, zorder=1)
    ax.plot(bd_[0], bd_[1], color=C0, lw=2.6, zorder=3, label='boundary: all inputs with \u222bu\u00b2 = 1')
    E = np.array([cl.stm(A, Tq - t) @ B for t in grid]).reshape(len(grid), -1)
    pts = []
    for _ in range(260):
        k = int(rng_.integers(3, 9))
        cuts = np.sort(rng_.uniform(0, Tq, k - 1))
        vals = rng_.normal(size=k)
        u = vals[np.searchsorted(cuts, grid)]
        u = u / math.sqrt(np.trapezoid(u ** 2, grid))                    # unit energy
        pts.append(np.trapezoid(E * u[:, None], grid, axis=0))
    pts = np.array(pts)
    ax.plot(pts[:, 0], pts[:, 1], '.', color=C1, ms=6, zorder=4, label='x(3) reached by random inputs')
    ax.plot([0], [0], 'k+', ms=11, mew=2.2)
    ax.set_aspect('equal')
    ax.set_xlim(-0.75, 0.75)
    ax.set_ylim(-0.75, 0.75)
    ax.set_xlabel('x\u2081(3)')
    ax.set_ylabel('x\u2082(3)')
    ax.set_title(title, fontsize=11.5)
    return W


fig, axs = plt.subplots(1, 3, figsize=(14.0, 5.0))
rr = np.random.default_rng(1919)
cases = [(np.diag([-1.0, -2.0]), np.array([[1.0], [1.0]]), 'A = diag(\u22121, \u22122),  B = [1, 1]\u1d40'),
         (np.diag([-1.0, -1.0]), np.array([[1.0], [1.0]]), 'A = diag(\u22121, \u22121),  B = [1, 1]\u1d40'),
         (np.diag([-1.0, -2.0]), np.array([[1.0], [0.0]]), 'A = diag(\u22121, \u22122),  B = [1, 0]\u1d40')]
for ax, (A_, B_, ttl) in zip(axs, cases):
    rk = cl.rank_exact([[int(round(x)) for x in row] for row in cl.ctrb(A_, B_)])
    W = reach_panel(ax, A_, B_, f'{ttl}\nrank [B AB] = {rk}: ' + ('controllable' if rk == 2 else 'NOT controllable'), rr)
axs[0].legend(loc='lower right', fontsize=9.5)
f.savefig(fig, 'd19_reachable')

# ------------------------------------------------------------------------------------------------ 7. the lead and lag networks
d = f.new(unit=2.0, fontsize=13)
x0_ = d.here[0]
d.add(e.Dot(open=True).label('$v_i$', loc='left'))
d.add(e.Line().right(0.4))
d.add(e.Dot())
d.push()
d.add(e.Line().up(0.9))
cp = d.add(e.Capacitor().right())
d.add(e.Label().at((cp.center[0], cp.center[1] + 0.42)).label('$C_1$', loc='center'))
d.add(e.Line().down(0.9))
d.pop()
rr1 = d.add(e.Resistor().right())
d.add(e.Label().at((rr1.center[0], rr1.center[1] - 0.6)).label('$R_1$', loc='center'))
xn, yn = d.here
d.add(e.Dot())
d.push()
d.add(e.Line().right(0.6))
d.add(e.Dot(open=True).label('$v_o$', loc='right'))
d.pop()
rr2 = d.add(e.Resistor().down().length(2.4))
d.add(e.Label().at((rr2.center[0] + 0.5, rr2.center[1])).label('$R_2$', loc='center'))
d.push()
d.add(e.Line().right(0.6))
d.add(e.Dot(open=True))
d.pop()
d.add(e.Line().tox(x0_))
d.add(e.Dot(open=True))
f.panel(d, 'net_lead')

d = f.new(unit=2.0, fontsize=13)
x0_ = d.here[0]
d.add(e.Dot(open=True).label('$v_i$', loc='left'))
rs = d.add(e.Resistor().right())
d.add(e.Label().at((rs.center[0], rs.center[1] + 0.42)).label('$R_2$', loc='center'))
d.add(e.Dot())
d.push()
d.add(e.Line().right(0.6))
d.add(e.Dot(open=True).label('$v_o$', loc='right'))
d.pop()
ra = d.add(e.Resistor().down().length(1.2))
d.add(e.Label().at((ra.center[0] + 0.5, ra.center[1])).label('$R_1$', loc='center'))
cb = d.add(e.Capacitor().down().length(1.2))
d.add(e.Label().at((cb.center[0] + 0.5, cb.center[1])).label('$C_1$', loc='center'))
d.push()
d.add(e.Line().right(0.6))
d.add(e.Dot(open=True))
d.pop()
d.add(e.Line().tox(x0_))
d.add(e.Dot(open=True))
f.panel(d, 'net_lag')
f.hstack(['net_lead', 'net_lag'], 'd19_lead_lag_networks',
         captions=['lead network:  T(s) = \u03b1 (1 + sT)/(1 + s\u03b1T)\n\u03b1 = R\u2082/(R\u2081 + R\u2082) < 1,   T = R\u2081C\u2081',
                   'lag network:  T(s) = (1 + sT)/(1 + s\u03b2T)\n\u03b2 = (R\u2081 + R\u2082)/R\u2081 > 1,   T = R\u2081C\u2081'])
f.cleanup()


# ------------------------------------------------------------------------------------------------ 8. Bode plots of the lead and the lag network
def asym_tf_db(w, k_dc, zeros_c, poles_c):
    """Asymptotic magnitude (dB) of k_dc * prod(1 + s/wz)/prod(1 + s/wp): 20 log k_dc + 20 dB/dec past each zero corner, -20 past each pole corner."""
    w = np.asarray(w, float)
    y = 20 * np.log10(k_dc) * np.ones_like(w)
    for c in zeros_c:
        y = y + 20 * np.log10(np.maximum(1.0, w / c))
    for c in poles_c:
        y = y - 20 * np.log10(np.maximum(1.0, w / c))
    return y


fig, axs = plt.subplots(2, 2, figsize=(13.4, 8.4), sharex=True)
w = np.logspace(-2, 3, 3000)
al_, Tl_ = 0.1, 1.0
be_, Tg_ = 10.0, 1.0
nL_, dL_ = cl.lead_tf(al_, Tl_)
Gld = al_ * cl.freqresp(nL_, dL_, w)
nG_, dG_ = cl.lag_tf(be_, Tg_)
Ggl = cl.freqresp(nG_, dG_, w)
wm_ld = 1.0 / (Tl_ * math.sqrt(al_))
phm_ld = math.degrees(math.asin((1 - al_) / (1 + al_)))
wm_lg = 1.0 / (Tg_ * math.sqrt(be_))
phm_lg = -math.degrees(math.asin((be_ - 1) / (be_ + 1)))
for col_, (G, asy, wm_, phm_, ttl, cc) in enumerate((
        (Gld, asym_tf_db(w, al_, [1 / Tl_], [1 / (al_ * Tl_)]), wm_ld, phm_ld, 'lead  \u03b1(1 + sT)/(1 + s\u03b1T),   \u03b1 = 0.1,  T = 1', C0),
        (Ggl, asym_tf_db(w, 1.0, [1 / Tg_], [1 / (be_ * Tg_)]), wm_lg, phm_lg, 'lag  (1 + sT)/(1 + s\u03b2T),   \u03b2 = 10,  T = 1', C1))):
    am, ap = axs[0, col_], axs[1, col_]
    am.semilogx(w, cl.mag_db(G), color=cc, lw=2.8, label='exact')
    am.semilogx(w, asy, color='0.35', lw=1.6, ls='--', label='asymptotes')
    ph_ = np.degrees(np.unwrap(np.angle(G)))
    ap.semilogx(w, ph_, color=cc, lw=2.8)
    for a in (am, ap):
        a.axvline(wm_, color=C2, lw=1.6, ls=':')
        a.grid(which='both', alpha=0.25)
    am.plot([wm_], [cl.mag_db(np.interp(wm_, w, np.abs(G)))], 'o', color=C2, ms=8, zorder=6)
    ap.plot([wm_], [float(np.interp(wm_, w, ph_))], 'o', color=C2, ms=8, zorder=6)
    am.set_title(ttl, fontsize=12.5)
    am.set_ylabel('magnitude (dB)')
    ap.set_ylabel('phase (deg)')
    ap.set_xlabel('\u03c9 (rad/s)')
    am.set_xlim(1e-2, 1e3)
    am.set_ylim(-30, 7)
    ap.set_ylim(-75, 75)
    ap.axhline(0, color='0.3', lw=0.8)
a0, a1, b0, b1 = axs[0, 0], axs[0, 1], axs[1, 0], axs[1, 1]
a0.legend(loc='lower right', fontsize=10.5)
a1.legend(loc='lower right', fontsize=10.5)
a0.text(0.012, -4.0, f'corners 1/T = {1 / Tl_:g}\nand 1/(\u03b1T) = {1 / (al_ * Tl_):g}\nDC gain \u03b1 = {20 * math.log10(al_):.0f} dB\nhigh-frequency gain 1 (0 dB)', fontsize=11, va='top')
a0.annotate(f'at \u03c9\u2098 = 1/(T\u221a\u03b1) = {wm_ld:.3f}:\n|G| = \u221a\u03b1 = {20 * math.log10(math.sqrt(al_)):.0f} dB', xy=(wm_ld, -10), xytext=(7.0, -13.0), fontsize=11, color=C2,
            arrowprops=dict(arrowstyle='->', color=C2), va='top')
b0.annotate(f'\u03c6\u2098 = asin((1 \u2212 \u03b1)/(1 + \u03b1)) = {phm_ld:.1f}\u00b0\nat \u03c9\u2098 = {wm_ld:.3f} rad/s,\nthe geometric mean of the two corners', xy=(wm_ld, phm_ld), xytext=(0.012, -30), fontsize=11, color=C2,
            arrowprops=dict(arrowstyle='->', color=C2), va='top')
a1.text(0.012, -21.0, f'corners 1/(\u03b2T) = {1 / (be_ * Tg_):g} and 1/T = {1 / Tg_:g}\nDC gain 1 (0 dB)\nhigh-frequency gain 1/\u03b2 = {20 * math.log10(1 / be_):.0f} dB', fontsize=11, va='top')
a1.annotate(f'at \u03c9\u2098 = 1/(T\u221a\u03b2) = {wm_lg:.3f}:\n|G| = 1/\u221a\u03b2 = {20 * math.log10(1 / math.sqrt(be_)):.0f} dB', xy=(wm_lg, -10), xytext=(1.6, -1.5), fontsize=11, color=C2,
            arrowprops=dict(arrowstyle='->', color=C2), va='top')
b1.annotate(f'\u03c6\u2098 = \u2212asin((\u03b2 \u2212 1)/(\u03b2 + 1)) = {phm_lg:.1f}\u00b0\nat \u03c9\u2098 = {wm_lg:.3f} rad/s', xy=(wm_lg, phm_lg), xytext=(2.5, -32), fontsize=11, color=C2,
            arrowprops=dict(arrowstyle='->', color=C2), va='top')
f.savefig(fig, 'd19_lead_lag_bode')


def phase_of(G):
    return np.degrees(np.unwrap(np.angle(G)))


# ------------------------------------------------------------------------------------------------ 9. lead design on 20/(s(s + 2))
num0, den0 = np.array([20.0]), np.array([1.0, 2.0, 0.0])
phi_m = 30.0
al = cl.alpha_from_phi(phi_m)
wm_d = math.sqrt((-4 + math.sqrt(16 + 4 * 400 / al)) / 2)                # |G(j w_m)| = sqrt(alpha)  <=>  w^2 (w^2 + 4) = 400/alpha
T_d = 1 / (wm_d * math.sqrt(al))
ln_, ld_ = cl.lead_tf(al, T_d)
num1, den1 = np.polymul(num0, ln_), np.polymul(den0, ld_)
m0, m1 = cl.margins(num0, den0), cl.margins(num1, den1)
n0c, d0c = cl.loop_cl(num0, den0)
n1c, d1c = cl.loop_cl(num1, den1)
s0, s1 = cl.step_metrics(n0c, d0c, tend=8.0), cl.step_metrics(n1c, d1c, tend=8.0)
bw0, bw1 = cl.bandwidth_3db(n0c, d0c), cl.bandwidth_3db(n1c, d1c)

fig = plt.figure(figsize=(14.2, 8.8))
gs = fig.add_gridspec(2, 2, width_ratios=[1.15, 1.0], hspace=0.32, wspace=0.22)
am, ap = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[1, 0])
as_, ab = fig.add_subplot(gs[0, 1]), fig.add_subplot(gs[1, 1])
w = np.logspace(-1, 2, 3000)
G0, Gc, G1 = cl.freqresp(num0, den0, w), cl.freqresp(ln_, ld_, w), cl.freqresp(num1, den1, w)
am.semilogx(w, cl.mag_db(G0), color=C0, lw=2.6, label='plant  20/(s(s + 2))')
am.semilogx(w, cl.mag_db(Gc), color=C3, lw=2.0, ls='--', label='lead  (1 + sT)/(1 + s\u03b1T),  \u03b1 = 1/3')
am.semilogx(w, cl.mag_db(G1), color=C1, lw=2.8, label='compensated loop')
am.axhline(0, color='0.3', lw=0.9)
for wg, col in ((m0['wgc'][0], C0), (m1['wgc'][0], C1)):
    am.axvline(wg, color=col, lw=1.3, ls=':')
    am.plot([wg], [0], 'o', color=col, ms=7, zorder=6)
am.annotate(f'plant crossover {m0["wgc"][0]:.2f} rad/s', xy=(m0['wgc'][0], 0), xytext=(0.13, -8), fontsize=11, color=C0, arrowprops=dict(arrowstyle='->', color=C0), va='top')
am.annotate(f'new crossover = \u03c9\u2098 = {m1["wgc"][0]:.2f} rad/s', xy=(m1['wgc'][0], 0), xytext=(7.5, 22), fontsize=11, color=C1, arrowprops=dict(arrowstyle='->', color=C1), va='bottom')
am.set_ylabel('magnitude (dB)')
am.set_ylim(-45, 40)
am.set_xlim(0.1, 100)
am.legend(loc='lower left', fontsize=10.5)
am.set_title('the lead raises the gain above its corner, so the crossover moves\nout to \u03c9\u2098, where the plant\'s phase is still higher', fontsize=12)
ph0, ph1, phc = phase_of(G0), phase_of(G1), phase_of(Gc)
ap.semilogx(w, ph0, color=C0, lw=2.6, label=f'plant:  PM = {m0["pm"][0]:.1f}\u00b0')
ap.semilogx(w, phc, color=C3, lw=2.0, ls='--', label=f'lead:  \u03c6\u2098 = {math.degrees(math.asin((1 - al) / (1 + al))):.0f}\u00b0 at \u03c9\u2098')
ap.semilogx(w, ph1, color=C1, lw=2.8, label=f'compensated:  PM = {m1["pm"][0]:.1f}\u00b0')
ap.axhline(-180, color='0.3', lw=0.9)
for wg, col, p_ in ((m0['wgc'][0], C0, ph0), (m1['wgc'][0], C1, ph1)):
    y_ = float(np.interp(wg, w, p_))
    ap.axvline(wg, color=col, lw=1.3, ls=':')
    ap.annotate('', xy=(wg, -180), xytext=(wg, y_), arrowprops=dict(arrowstyle='<->', color=col, lw=2.2, shrinkA=0, shrinkB=0))
ap.set_xlim(0.1, 100)
ap.set_ylim(-200, 125)
ap.set_xlabel('\u03c9 (rad/s)')
ap.set_ylabel('phase (deg)')
ap.legend(loc='upper right', fontsize=10.5)
for a in (am, ap):
    a.grid(which='both', alpha=0.25)
as_.plot(s0['t'], s0['y'], color=C0, lw=2.6, label=f'plant:  overshoot {s0["Mp"]:.1f} %,  2 % settling {s0["ts"]:.2f} s')
as_.plot(s1['t'], s1['y'], color=C1, lw=2.8, label=f'compensated:  overshoot {s1["Mp"]:.1f} %,  settling {s1["ts"]:.2f} s')
as_.axhline(1.0, color='0.3', lw=0.9)
as_.set_xlim(0, 6)
as_.set_ylim(0, 2.0)
as_.set_xlabel('t (s)')
as_.set_ylabel('closed-loop step response')
as_.legend(loc='upper right', fontsize=10.5)
as_.set_title('closed-loop step responses (unity feedback)', fontsize=12)
wb = np.logspace(-1, 2, 2000)
Tcl0 = cl.freqresp(n0c, d0c, wb)
Tcl1 = cl.freqresp(n1c, d1c, wb)
ab.semilogx(wb, cl.mag_db(Tcl0), color=C0, lw=2.6, label=f'plant: bandwidth {bw0:.2f} rad/s')
ab.semilogx(wb, cl.mag_db(Tcl1), color=C1, lw=2.8, label=f'compensated: bandwidth {bw1:.2f} rad/s')
ab.axhline(-3.0103, color='0.3', lw=1.0, ls='--')
ab.text(0.11, -3.6, '\u22123 dB', fontsize=10.5, color='0.3', va='top')
ab.set_xlim(0.1, 100)
ab.set_ylim(-40, 10)
ab.set_xlabel('\u03c9 (rad/s)')
ab.set_ylabel('|T(j\u03c9)| (dB)')
ab.grid(which='both', alpha=0.25)
ab.legend(loc='lower left', fontsize=10.5)
ab.set_title('closed-loop magnitude: the lead widens the bandwidth', fontsize=12)
f.savefig(fig, 'd19_lead_design')

# ------------------------------------------------------------------------------------------------ 10. lag design on 10/(s(s + 1)(s + 2))
numL, denL = np.array([10.0]), np.polymul([1.0, 0.0], np.polymul([1.0, 1.0], [1.0, 2.0]))
w_new = (-3 + math.sqrt(17)) / 2
bet, Tlg = 7.5, 18.0
ln2, ld2 = cl.lag_tf(bet, Tlg)
numC, denC = np.polymul(numL, ln2), np.polymul(denL, ld2)
mL, mC = cl.margins(numL, denL), cl.margins(numC, denC)
nCc, dCc = cl.loop_cl(numC, denC)
sC = cl.step_metrics(nCc, dCc, tend=70.0)
numK, denK = np.array([1.6]), denL
mK = cl.margins(numK, denK)
nKc, dKc = cl.loop_cl(numK, denK)
sK = cl.step_metrics(nKc, dKc, tend=70.0)

fig = plt.figure(figsize=(14.2, 8.8))
gs = fig.add_gridspec(2, 2, width_ratios=[1.15, 1.0], hspace=0.32, wspace=0.22)
am, ap = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[1, 0])
as_, ab = fig.add_subplot(gs[0, 1]), fig.add_subplot(gs[1, 1])
w = np.logspace(-3, 1, 3000)
G0, Gc, G1 = cl.freqresp(numL, denL, w), cl.freqresp(ln2, ld2, w), cl.freqresp(numC, denC, w)
am.semilogx(w, cl.mag_db(G0), color=C0, lw=2.6, label='plant  10/(s(s + 1)(s + 2))')
am.semilogx(w, cl.mag_db(Gc), color=C3, lw=2.0, ls='--', label='lag  (1 + sT)/(1 + s\u03b2T),  \u03b2 = 7.5,  T = 18 s')
am.semilogx(w, cl.mag_db(G1), color=C1, lw=2.8, label=f'compensated loop: crossover {mC["wgc"][0]:.3f} rad/s')
am.axhline(0, color='0.3', lw=0.9)
am.axvline(w_new, color=C2, lw=1.4, ls=':')
am.plot([mC['wgc'][0]], [0], 'o', color=C1, ms=7, zorder=6)
gnew = cl.freqresp(numL, denL, [w_new])[0]
am.text(w_new * 1.08, 57, f'\u03c9 = {w_new:.4f}', color=C2, fontsize=11, va='top')
am.set_ylabel('magnitude (dB)')
am.set_ylim(-60, 60)
am.set_xlim(1e-3, 10)
am.legend(loc='lower left', fontsize=10.5)
am.set_title('the lag is used for its gain cut, not its phase: it brings |G| to 0 dB\nat the frequency where the plant\'s own phase is \u2212135\u00b0', fontsize=12)
ph0, ph1, phc = phase_of(G0), phase_of(G1), phase_of(Gc)
ap.semilogx(w, ph0, color=C0, lw=2.6, label=f'plant alone:  PM = {mL["pm"][0]:.1f}\u00b0 (unstable)')
ap.semilogx(w, phc, color=C3, lw=2.0, ls='--', label='lag network')
ap.semilogx(w, ph1, color=C1, lw=2.8, label=f'compensated:  PM = {mC["pm"][0]:.1f}\u00b0')
ap.axhline(-180, color='0.3', lw=0.9)
ap.axvline(w_new, color=C2, lw=1.4, ls=':')
wg = mC['wgc'][0]
y_ = float(np.interp(wg, w, ph1))
ap.annotate('', xy=(wg, -180), xytext=(wg, y_), arrowprops=dict(arrowstyle='<->', color=C1, lw=2.2, shrinkA=0, shrinkB=0))
ap.text(0.0013, 42, f'design frequency {w_new:.4f} rad/s:\nplant angle {np.degrees(np.angle(gnew)):.0f}\u00b0, |G| = {abs(gnew):.2f} = \u03b2', color=C2, fontsize=11, va='top')
ap.set_xlim(1e-3, 10)
ap.set_ylim(-275, 45)
ap.set_xlabel('\u03c9 (rad/s)')
ap.set_ylabel('phase (deg)')
ap.legend(loc='lower left', fontsize=10.5)
for a in (am, ap):
    a.grid(which='both', alpha=0.25)
as_.plot(sC['t'], sC['y'], color=C1, lw=2.8, label=f'lag design:  PM {mC["pm"][0]:.1f}\u00b0,  overshoot {sC["Mp"]:.1f} %,  settling {sC["ts"]:.0f} s')
as_.plot(sK['t'], sK['y'], color=C0, lw=2.4, ls='--', label=f'K = 1.6 only:  PM {mK["pm"][0]:.1f}\u00b0,  overshoot {sK["Mp"]:.1f} %,  settling {sK["ts"]:.0f} s')
as_.axhline(1.0, color='0.3', lw=0.9)
as_.set_xlim(0, 70)
as_.set_ylim(0, 1.7)
as_.set_xlabel('t (s)')
as_.set_ylabel('closed-loop step response')
as_.legend(loc='upper right', fontsize=10)
as_.set_title('similar phase margin, similar overshoot ...', fontsize=12)
tr_ = np.linspace(0, 160, 16001)
eC = cl.err_resp(*cl.err_unity(numC, denC), 1, tr_)
eK = cl.err_resp(*cl.err_unity(numK, denK), 1, tr_)
ab.plot(tr_, eC, color=C1, lw=2.8, label='lag design:  e(\u221e) = 1/K\u1d65 = 0.20   (K\u1d65 = 5)')
ab.plot(tr_, eK, color=C0, lw=2.4, ls='--', label='K = 1.6 only:  e(\u221e) = 1/K\u1d65 = 1.25   (K\u1d65 = 0.8)')
ab.axhline(1 / 5, color=C1, lw=1.0, ls=':')
ab.axhline(1 / 0.8, color=C0, lw=1.0, ls=':')
ab.set_xlim(0, 160)
ab.set_ylim(0, 2.3)
ab.set_xlabel('t (s)')
ab.set_ylabel('error to a unit ramp  e(t)')
ab.legend(loc='upper right', fontsize=10)
ab.set_title('... but the lag design tracks a ramp 6.25 times better', fontsize=12)
ab.grid(alpha=0.3)
f.savefig(fig, 'd19_lag_design')

# ------------------------------------------------------------------------------------------------ 11. P, PI, PD and PID on a third-order plant, and the PD on a lightly damped second-order plant
Gn, Gd = np.array([6.0]), np.polymul([1.0, 1.0], np.polymul([1.0, 2.0], [1.0, 3.0]))


def pid_loop(kp, ti=None, td=None):
    """(num, den) of the open loop C(s) G(s) with C = kp (1 + 1/(ti s) + td s) (terms left out when ti or td is None)."""
    nc, dc = np.array([kp]), np.array([1.0])
    if ti is not None and td is not None:
        nc, dc = kp * np.array([ti * td, ti, 1.0]), np.array([ti, 0.0])
    elif ti is not None:
        nc, dc = kp * np.array([ti, 1.0]), np.array([ti, 0.0])
    elif td is not None:
        nc, dc = kp * np.array([td, 1.0]), np.array([1.0])
    return np.polymul(nc, Gn), np.polymul(dc, Gd)


fig, (ax, bx) = plt.subplots(1, 2, figsize=(13.6, 5.4))
rows = [('P   ($K_p$ = 2)', pid_loop(2.0), C0, '-'), ('PI   ($K_p$ = 2, $T_i$ = 2)', pid_loop(2.0, ti=2.0), C3, '-'),
        ('PD   ($K_p$ = 2, $T_d$ = 0.5)', pid_loop(2.0, td=0.5), C2, '-'), ('PID   ($K_p$ = 2, $T_i$ = 2, $T_d$ = 0.5)', pid_loop(2.0, ti=2.0, td=0.5), C1, '-'),
        ('PID   ($K_p$ = 3, $T_i$ = 2, $T_d$ = 0.5)', pid_loop(3.0, ti=2.0, td=0.5), C4, '--')]
for lbl, (nn, dd), col, ls_ in rows:
    nc_, dc_ = cl.loop_cl(nn, dd)
    sm = cl.step_metrics(nc_, dc_, tend=9.0)
    ax.plot(sm['t'], sm['y'], color=col, lw=2.6, ls=ls_, label=f'{lbl}:  final {sm["yss"]:.2f},  overshoot {sm["Mp"]:.1f} %')
ax.axhline(1.0, color='0.3', lw=0.9)
ax.set_xlim(0, 9)
ax.set_ylim(0, 1.5)
ax.set_xlabel('t (s)')
ax.set_ylabel('closed-loop step response')
ax.set_title('plant 6/((s + 1)(s + 2)(s + 3)):  P leaves an offset (0.67), I removes it,\nD damps the oscillation, and both together do both', fontsize=12)
ax.legend(loc='lower right', fontsize=9.6)
ax.grid(alpha=0.3)
G2 = (np.array([25.0]), np.array([1.0, 2.0, 0.0]))
nA, dA = cl.loop_cl(*G2)
nB, dB = cl.loop_cl(np.polymul([0.2, 1.0], G2[0]), G2[1])
sa, sb = cl.step_metrics(nA, dA, tend=8.0), cl.step_metrics(nB, dB, tend=8.0)
bx.plot(sa['t'], sa['y'], color=C0, lw=2.6, label=f'P only:  \u03b6 = 0.2,  overshoot {sa["Mp"]:.1f} %,  settling {sa["ts"]:.2f} s')
bx.plot(sb['t'], sb['y'], color=C1, lw=2.8, label=f'PD  (1 + 0.2s):  \u03b6\u2032 = 0.7,  overshoot {sb["Mp"]:.1f} %,  settling {sb["ts"]:.2f} s')
bx.axhline(1.0, color='0.3', lw=0.9)
bx.set_xlim(0, 4.5)
bx.set_ylim(0, 2.0)
bx.set_xlabel('t (s)')
bx.set_ylabel('closed-loop step response')
bx.set_title('plant 25/(s(s + 2)), \u03b6 = 0.2:  the derivative term adds damping\n(the ramp error 2\u03b6/\u03c9\u2099 = 0.08 is unchanged)', fontsize=12)
bx.legend(loc='upper right', fontsize=9.4)
bx.grid(alpha=0.3)
f.savefig(fig, 'd19_pid_responses')

# ------------------------------------------------------------------------------------------------ 12. 2025 Q53: which states stay bounded
A25, B25 = np.diag([2.0, -2.0, 0.0]), np.ones((3, 1))


def sim_states(T_end, n_pts=2001):
    t = np.linspace(0, T_end, n_pts)
    X = np.array([np.array([(math.exp(2 * tt) - 1) / 2, (1 - math.exp(-2 * tt)) / 2, tt]) for tt in t])
    return t, X


fig, (ax, bx) = plt.subplots(1, 2, figsize=(13.4, 5.2))
t1, X1 = sim_states(3.0)
# check the closed forms against a direct simulation of x' = Ax + Bu, u = 1 (so that the plotted curves are the model's, not typed in)
sol = solve_ivp(lambda t, x: A25 @ x + B25[:, 0] * 1.0, (0, 3.0), np.zeros(3), t_eval=t1, rtol=1e-11, atol=1e-13)
assert np.allclose(sol.y.T, X1, rtol=1e-6, atol=1e-8)
for k, (col, lbl) in enumerate(((C1, 'x\u2081 = (e\u00b2\u1d57 \u2212 1)/2   (\u03bb = +2)'), (C2, 'x\u2082 = (1 \u2212 e\u207b\u00b2\u1d57)/2   (\u03bb = \u22122)'), (C0, 'x\u2083 = t   (\u03bb = 0)'))):
    ax.plot(t1, X1[:, k], color=col, lw=2.8, label=lbl)
ax.set_xlim(0, 3)
ax.set_ylim(0, 6)
ax.set_xlabel('t (s)')
ax.set_ylabel('state')
ax.set_title('2025 Q53:  x\u2032 = diag(2, \u22122, 0) x + [1, 1, 1]\u1d40 u,   u = 1,   x(0) = 0', fontsize=12)
ax.legend(loc='upper left', fontsize=10.5)
ax.grid(alpha=0.3)
t2, X2 = sim_states(12.0, 4001)
for k, col in enumerate((C1, C2, C0)):
    bx.semilogy(t2, np.maximum(X2[:, k], 1e-12), color=col, lw=2.8)
bx.text(0.4, 2e9, 'x\u2081 grows like e\u00b2\u1d57: unbounded (exponentially)', color=C1, fontsize=11.5)
bx.text(4.6, 60.0, 'x\u2083 = t: unbounded (linearly)', color=C0, fontsize=11.5)
bx.text(4.6, 0.09, 'x\u2082 \u2192 1/2: bounded', color=C2, fontsize=11.5)
bx.set_xlim(0, 12)
bx.set_ylim(1e-2, 1e11)
bx.set_xlabel('t (s)')
bx.set_ylabel('state (log scale)')
bx.set_title('a bounded input drives every mode the input reaches:\nonly the mode with Re(\u03bb) < 0 stays bounded, so the system is not BIBO stable', fontsize=12)
bx.grid(alpha=0.3, which='both')
f.savefig(fig, 'd19_q2025_53')

# ------------------------------------------------------------------------------------------------ 13. 2024 Q53: same transfer function, different state model
S24 = (np.array([[0, -2], [1, -3.0]]), np.array([[1.0], [0.0]]), np.array([[2.0, -5.0]]))
opts24 = {'A': (np.array([[0, 1], [-2, -3.0]]), np.array([[0.0], [1.0]]), np.array([[1.0, 2.0]])),
          'B': (np.array([[0, 1], [-2, -3.0]]), np.array([[1.0], [0.0]]), np.array([[0.0, 2.0]])),
          'C': (np.diag([-1.0, -2.0]), np.array([[-1.0], [3.0]]), np.array([[1.0, 1.0]])),
          'D': (np.diag([-1.0, -2.0]), np.array([[1.0], [1.0]]), np.array([[1.0, 2.0]]))}
tt = np.linspace(0, 6, 1201)
fig, ax = plt.subplots(figsize=(10.6, 5.4))
nS, dS = cl.ss_tf(*S24)
yS = cl.step_resp(nS, dS, tt)
ax.plot(tt, yS, color='k', lw=5.0, alpha=0.30, label='S:  T(s) = (2s + 1)/(s\u00b2 + 3s + 2)')
styles = {'A': (C0, '-', 2.6), 'B': (C1, '-', 2.6), 'C': (C2, '--', 2.6), 'D': (C3, '-', 2.6)}
for key, (col, ls_, lw_) in styles.items():
    nn, dd = cl.ss_tf(*opts24[key])
    same = cl.tf_equal(nn, dd, nS, dS)
    ax.plot(tt, cl.step_resp(nn, dd, tt), color=col, ls=ls_, lw=lw_, label=f'option ({key})' + ('  =  same T(s) as S' if same else '  \u2260  T(s) of S'))
ax.axhline(0, color='0.3', lw=0.8)
ax.set_xlabel('t (s)')
ax.set_ylabel('zero-state step response of the output')
ax.set_title('2024 Q53: the outputs of S, (A) and (C) coincide (A drawn solid, C dashed on top of it);\n(B) and (D) are different transfer functions', fontsize=12)
ax.set_ylim(-2.5, 4.8)
ax.legend(loc='upper right', fontsize=10.5)
ax.grid(alpha=0.3)
f.savefig(fig, 'd19_q2024_53')

# ------------------------------------------------------------------------------------------------ 14. lag-lead (band reject) and lead-lag (band pass)
w = np.logspace(-3, 4, 7001)
lag_a = cl.freqresp([10.0, 1.0], [100.0, 1.0], w)                   # lag:  zero 0.1, pole 0.01
lead_a = cl.freqresp([0.1, 1.0], [0.01, 1.0], w)                    # lead: zero 10,  pole 100
G_ll = lag_a * lead_a
lead_b = cl.freqresp([10.0, 1.0], [1.0, 1.0], w)                    # lead: zero 0.1, pole 1
lag_b = cl.freqresp([0.01, 1.0], [0.1, 1.0], w)                     # lag:  zero 100, pole 10
G_bp = lead_b * lag_b
fig, axs = plt.subplots(2, 2, figsize=(13.4, 8.4), sharex=True)
for col_, (G, secs, ttl, cc) in enumerate((
        (G_ll, ((lag_a, 'lag section'), (lead_a, 'lead section')),
         'lag\u2013lead (band-reject): the lag comes first, at the lower frequencies\nlag (1 + 10s)/(1 + 100s)  \u00d7  lead (1 + 0.1s)/(1 + 0.01s)', C1),
        (G_bp, ((lead_b, 'lead section'), (lag_b, 'lag section')),
         'lead\u2013lag (band-pass): the lead comes first, at the lower frequencies\nlead (1 + 10s)/(1 + s)  \u00d7  lag (1 + 0.01s)/(1 + 0.1s)', C0))):
    am, ap = axs[0, col_], axs[1, col_]
    am.semilogx(w, cl.mag_db(G), color=cc, lw=3.0, label='product')
    ap.semilogx(w, phase_of(G), color=cc, lw=3.0)
    for (Gs, lbl), ls_, c2 in zip(secs, ('--', ':'), (C3, C2)):
        am.semilogx(w, cl.mag_db(Gs), color=c2, lw=1.8, ls=ls_, label=lbl)
        ap.semilogx(w, phase_of(Gs), color=c2, lw=1.8, ls=ls_)
    am.axhline(0, color='0.3', lw=0.8)
    ap.axhline(0, color='0.3', lw=0.8)
    am.set_title(ttl, fontsize=12)
    am.set_ylabel('magnitude (dB)')
    ap.set_ylabel('phase (deg)')
    ap.set_xlabel('\u03c9 (rad/s)')
    for a in (am, ap):
        a.grid(which='both', alpha=0.25)
    am.set_xlim(1e-3, 1e4)
    am.set_ylim(-32, 25)
    am.legend(loc='upper left' if col_ == 0 else 'lower left', fontsize=10.5)
    ap.set_ylim(-75, 75)
mag_ll, mag_bp = np.abs(G_ll), np.abs(G_bp)
k1, k2 = int(np.argmin(mag_ll)), int(np.argmax(mag_bp))
axs[0, 0].plot([w[k1]], [cl.mag_db(mag_ll[k1])], 'o', color=C2, ms=8, zorder=6)
axs[0, 0].annotate(f'minimum |G| = {mag_ll[k1]:.2f} = 1/\u03b2  ({cl.mag_db(mag_ll[k1]):.0f} dB)\nat \u03c9 = {w[k1]:.2g} rad/s', xy=(w[k1], cl.mag_db(mag_ll[k1])), xytext=(2.0, -24), fontsize=11, color=C2,
                   arrowprops=dict(arrowstyle='->', color=C2), va='top')
axs[1, 0].annotate(f'phase: negative below \u03c9 = {w[k1]:.2g}, positive above,\nexactly zero at \u03c9 = 1/\u221a(T\u2081T\u2082) = {w[k1]:.2g}', xy=(w[k1], 0.0), xytext=(1.2e-3, -48), fontsize=11, color=C2,
                   arrowprops=dict(arrowstyle='->', color=C2), va='top')
axs[0, 1].plot([w[k2]], [cl.mag_db(mag_bp[k2])], 'o', color=C2, ms=8, zorder=6)
axs[0, 1].annotate(f'peak |G| = {mag_bp[k2]:.2f} ({cl.mag_db(mag_bp[k2]):.1f} dB)\nat \u03c9 = {w[k2]:.3f} = \u221a10 rad/s', xy=(w[k2], cl.mag_db(mag_bp[k2])), xytext=(1.2e-3, 15), fontsize=11, color=C2,
                   arrowprops=dict(arrowstyle='->', color=C2), va='top')
axs[1, 1].annotate(f'phase: positive below \u03c9 = {w[k2]:.3f}, negative above,\nzero exactly there', xy=(w[k2], 0.0), xytext=(2e-3, -48), fontsize=11, color=C2,
                   arrowprops=dict(arrowstyle='->', color=C2), va='top')
f.savefig(fig, 'd19_lag_lead_shapes')

# ------------------------------------------------------------------------------------------------ 15. mass-spring-damper against the series RLC circuit (force-voltage analogy)
d = f.new(unit=2.6, fontsize=13)
x0_ = d.here[0]
src = d.add(e.SourceV().up())
d.add(e.Label().at((src.center[0] - 0.6, src.center[1])).label('$v$', loc='center'))
d.add(e.Resistor().right().label('$R$', loc='top'))
d.add(e.Inductor().right().label('$L$', loc='top'))
cc_ = d.add(e.Capacitor().down())
d.add(e.Label().at((cc_.center[0] + 0.45, cc_.center[1])).label('$C$', loc='center'))
d.add(e.Line().tox(x0_))
f.panel(d, 'msd_rlc')

fig, ax = plt.subplots(figsize=(6.6, 3.6))
ax.set_xlim(-0.6, 8.0)
ax.set_ylim(-0.6, 3.9)
ax.set_aspect('equal')
ax.axis('off')
ax.plot([0, 0], [0.2, 3.3], color='k', lw=3.0)
for yy in np.linspace(0.3, 3.2, 10):
    ax.plot([0, -0.3], [yy, yy - 0.3], color='k', lw=1.4)
ax.plot([0, 8.0 - 2.3 - 1.4 - 0.0], [0.2, 0.2], color='0.0', lw=0.0)
floor_y = 0.15
ax.plot([0, 6.5], [floor_y, floor_y], color='k', lw=2.0)
xm0, xm1 = 4.3, 5.9
# spring (upper): zigzag from the wall to the mass
ys = 2.7
xz = np.linspace(0.0, 1.0, 2).tolist()
pts = [(0.0, ys), (0.7, ys)]
nz = 8
for k in range(nz):
    pts.append((0.7 + (k + 0.5) * (xm0 - 1.4) / nz, ys + (0.32 if k % 2 == 0 else -0.32)))
pts += [(xm0 - 0.7, ys), (xm0, ys)]
ax.plot(*zip(*pts), color='k', lw=2.0)
ax.text(2.4, ys + 0.55, 'spring  K', ha='center', fontsize=12)
# damper (lower): a dashpot
yd = 1.3
ax.plot([0, 1.4], [yd, yd], color='k', lw=2.0)
ax.plot([1.4, 1.4], [yd - 0.38, yd + 0.38], color='k', lw=2.0)
ax.plot([1.4, 2.7], [yd + 0.38, yd + 0.38], color='k', lw=2.0)
ax.plot([1.4, 2.7], [yd - 0.38, yd - 0.38], color='k', lw=2.0)
ax.plot([2.0, 2.0], [yd - 0.26, yd + 0.26], color='k', lw=3.2)
ax.plot([2.0, xm0], [yd, yd], color='k', lw=2.0)
ax.text(2.4, yd - 0.85, 'damper  B', ha='center', fontsize=12)
from matplotlib.patches import Rectangle  # noqa: E402
ax.add_patch(Rectangle((xm0, 0.3), xm1 - xm0, 3.0 - 0.3, fc='#eaf1fb', ec='k', lw=2.0, zorder=3))
ax.text((xm0 + xm1) / 2, 1.8, 'M', ha='center', va='center', fontsize=16, zorder=4)
ax.annotate('', xy=(7.7, 1.8), xytext=(xm1, 1.8), arrowprops=dict(arrowstyle='-|>', color=C1, lw=3.0, mutation_scale=18))
ax.text(6.8, 2.15, 'f(t)', color=C1, fontsize=14, ha='center')
ax.annotate('', xy=(xm1 + 0.9, 3.55), xytext=(xm1, 3.55), arrowprops=dict(arrowstyle='-|>', color=C0, lw=2.4, mutation_scale=15))
ax.plot([xm1, xm1], [3.35, 3.7], color=C0, lw=1.6)
ax.text(xm1 + 1.15, 3.55, 'x(t)', color=C0, fontsize=13, va='center')
f.panel_fig(fig, 'msd_mech')
f.hstack(['msd_mech', 'msd_rlc'], 'd19_msd_analogy',
         captions=['mass\u2013spring\u2013damper:  M x\u2033 + B x\u2032 + K x = f\nstates x and v = x\u2032',
                   'series RLC:  L q\u2033 + R q\u2032 + q/C = v  (q = \u222bi dt)\nforce\u2013voltage analogy:  f\u2194v,  x\u2194q,  M\u2194L,  B\u2194R,  K\u21941/C'])
f.cleanup()
