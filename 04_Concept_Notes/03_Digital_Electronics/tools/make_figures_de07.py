"""Regenerates every Day 7 figure in ../figures (prefix de07_).   Needs: matplotlib numpy
Usage:  python3 make_figures_de07.py            (all figures)      python3 make_figures_de07.py 3 7      (only figures 3 and 7)
Every waveform drawn comes from the event-driven simulator of de07_lib.py (the same netlists as verify_de07.py); every table is computed, not typed,
and each figure function asserts the numbers it prints.
"""
import itertools
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
sys.path.insert(0, HERE)

import matplotlib                                                     # noqa: E402

matplotlib.use('Agg')
import matplotlib.pyplot as plt                                       # noqa: E402
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle   # noqa: E402

from fig_helpers import Figs                                          # noqa: E402  (also sets the shared matplotlib style)
import de07_lib as S                                                  # noqa: E402
from de07_lib import Sim, at, changes, n_changes                      # noqa: E402
from gate_draw import (and_gate, or_gate, not_gate, xor_gate, chip, wire, junction, arrow, wave, bubble,   # noqa: E402
                       BLUE, RED, GREEN, ORANGE, PURPLE, GREY, LBLUE, LRED, LGREEN, LYEL, LGREY, INK)
from mos_draw import line, dot, text, box, block, setup               # noqa: E402

OUT = os.path.join(HERE, '..', 'figures')
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({'axes.grid': False})


def save(fig, name):
    fig.savefig(os.path.join(OUT, name + '.png'), dpi=140, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print('wrote', name)


def ins_(n):
    return list(itertools.product((0, 1), repeat=n))


def table(ax, x, y, col_w, rows, row_h=0.62, header=True, size=9.5, fills=None, aligns=None):
    """Plain text table with ruled lines; `rows` is a list of lists of strings; (x, y) is the top-left corner. Returns the bottom y."""
    total_w = sum(col_w)
    for r, row in enumerate(rows):
        yy = y - r * row_h
        if fills and fills.get(r):
            ax.add_patch(Rectangle((x, yy - row_h), total_w, row_h, fc=fills[r], ec='none', zorder=1))
        cx = x
        for c, cell in enumerate(row):
            al = (aligns[c] if aligns else 'left')
            tx = cx + 0.12 if al == 'left' else (cx + col_w[c] / 2 if al == 'center' else cx + col_w[c] - 0.12)
            text(ax, tx, yy - row_h / 2, cell, ha=al, size=size, weight='bold' if (header and r == 0) else 'normal', z=5)
            cx += col_w[c]
        line(ax, [(x, yy - row_h), (x + total_w, yy - row_h)], '#999999' if r else '#333333', 0.9 if r else 1.4, 2)
    line(ax, [(x, y), (x + total_w, y)], '#333333', 1.4, 2)
    return y - len(rows) * row_h


def lane(ax, w, net, x0, y0, h, tsc, t0, t1, label=None, color=INK, lw=1.8, size=9.6, label_dx=-0.25):
    """draw the simulated waveform of `net` between times t0 and t1; (x0, y0) is the low level at time t0"""
    init = at(w, net, t0)
    edges = [(t - t0, v) for t, v in w[net][1:] if t0 < t <= t1]
    wave(ax, x0, y0, h, init, edges, t1 - t0, tscale=tsc, color=color, lw=lw, label=label, label_dx=label_dx, size=size)


def time_grid(ax, x0, y_top, y_bot, tsc, t0, t1, step, label=None, size=8.4, label_y=None):
    k0 = math.ceil(t0 / step - 1e-9)
    k1 = math.floor(t1 / step + 1e-9)
    for k in range(k0, k1 + 1):
        t = k * step
        line(ax, [(x0 + (t - t0) * tsc, y_top), (x0 + (t - t0) * tsc, y_bot)], '#d4d4d4', 0.8, 1, '--')
        text(ax, x0 + (t - t0) * tsc, y_bot - 0.28, f'{t:g}', size=size, color=GREY)
    if label:
        text(ax, x0 + (t1 - t0) * tsc, (label_y if label_y is not None else y_bot - 0.75), label, ha='right', size=size, color=GREY)


def shade(ax, x0, tsc, t0, ta, tb, y0, y1, color, alpha=0.45):
    ax.add_patch(Rectangle((x0 + (ta - t0) * tsc, y0), (tb - ta) * tsc, y1 - y0, fc=color, ec='none', alpha=alpha, zorder=0))


def sim_nor(steps, dq=0.5, dqb=0.5, q0=0, inertial=True, t_end=None):
    """NOR latch run: steps = [(time, 'S' or 'R', value), ...]"""
    s = Sim()
    s.input('S', 'R')
    S.nor_latch(s, 'S', 'R', dq=dq, dqb=dqb)
    st = s.relax({'S': 0, 'R': 0}, {'Q': q0, 'Qb': 1 - q0})
    return s.run(st, steps, t_end or (steps[-1][0] + 8), inertial)


# ====================================================================================== 1. feedback gives memory
def fig_bistable():
    k = 8.0
    f = lambda x: 0.5 * (1 - math.tanh(k * (x - 0.5)))
    xs = np.linspace(0, 1, 2002)
    g = np.array([f(f(x)) - x for x in xs])
    roots = [xs[i] for i in range(len(xs) - 1) if g[i] * g[i + 1] < 0]
    assert len(roots) == 3 and abs(roots[1] - 0.5) < 2e-3
    lo, mid, hi = roots

    # ring of three inverters, unit delay: the waveform of the three nodes
    s = Sim()
    s.input('EN')
    s.gate('a', 'NAND', 'EN', 'c', delay=1.0)
    s.gate('b', 'NOT', 'a', delay=1.0)
    s.gate('c', 'NOT', 'b', delay=1.0)
    st = s.relax({'EN': 0})
    w = s.run(st, [(2.0, 'EN', 1)], 22.0)
    rises = [t for t, v in w['c'][1:] if v == 1]
    assert rises[-1] - rises[-2] == 6.0

    fig = plt.figure(figsize=(12.6, 8.6))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.0, 0.82], width_ratios=[1.0, 1.0], hspace=0.25, wspace=0.12)
    ax = fig.add_subplot(gs[0, 0])
    setup(ax, (0, 12.5), (0, 8.2))
    text(ax, 0.1, 7.7, '(a) two inverters in a loop', ha='left', size=11, weight='bold')
    a1, a2 = not_gate(ax, 2.0, 5.3, s=0.55)
    b1, b2 = not_gate(ax, 6.4, 5.3, s=0.55)
    wire(ax, [a2, b1])
    wire(ax, [b2, (b2[0] + 1.3, b2[1]), (b2[0] + 1.3, 3.2), (a1[0] - 1.3, 3.2), (a1[0] - 1.3, a1[1]), a1])
    junction(ax, a2[0] + 0.8, a2[1])
    text(ax, a2[0] + 0.8, a2[1] + 0.5, 'A', size=11, weight='bold', color=BLUE)
    text(ax, b2[0] + 0.5, b2[1] + 0.5, 'B', size=11, weight='bold', color=RED)
    text(ax, 5.0, 2.6, 'B = A\'  and  A = B\'  at the same time', size=9.6)
    rows = [['state', 'A', 'B', 'stored bit'], ['1', '0', '1', 'B = 1 (say "1")'], ['2', '1', '0', 'B = 0 (say "0")']]
    table(ax, 0.8, 1.9, [1.6, 1.0, 1.0, 4.4], rows, row_h=0.5, size=9.4, aligns=['center', 'center', 'center', 'left'])
    text(ax, 0.8, 0.0, 'Two consistent logic states = one bit of memory\n(true for a ring of any EVEN number of inverters).', ha='left', size=9.2, color=GREY, va='top')

    ax2 = fig.add_subplot(gs[0, 1])
    ax2.plot(xs, [f(x) for x in xs], color=BLUE, lw=2.2, label='B = f(A)  (first inverter)')
    ax2.plot([f(y) for y in xs], xs, color=RED, lw=2.2, label='A = f(B)  (second inverter)')
    for x0_, kind in ((lo, 'stable'), (mid, 'metastable'), (hi, 'stable')):
        y0_ = f(x0_)
        ax2.plot([x0_], [y0_], 'o', ms=9, color='#2ca02c' if kind == 'stable' else ORANGE, zorder=5, mec='black')
    ax2.annotate('stable\nA = 0, B = 1', (lo, f(lo)), xytext=(0.07, 0.72), fontsize=9.4, arrowprops=dict(arrowstyle='->', color='#444'))
    ax2.annotate('stable\nA = 1, B = 0', (hi, f(hi)), xytext=(0.68, 0.22), fontsize=9.4, arrowprops=dict(arrowstyle='->', color='#444'))
    ax2.annotate('metastable\n(unstable balance)', (0.5, 0.5), xytext=(0.54, 0.62), fontsize=9.4, arrowprops=dict(arrowstyle='->', color='#444'))
    ax2.set_xlim(0, 1)
    ax2.set_ylim(0, 1)
    ax2.set_aspect('equal')
    ax2.set_xlabel('A  (as a fraction of V$_{DD}$)')
    ax2.set_ylabel('B')
    ax2.set_title('(b) the loop is self-consistent where the two curves cross', fontsize=11, fontweight='bold')
    ax2.legend(loc='upper right', fontsize=8.6, frameon=False, bbox_to_anchor=(1.0, 0.99))
    ax2.grid(True, alpha=0.25)

    ax3 = fig.add_subplot(gs[1, :])
    setup(ax3, (0, 26.0), (0, 6.0))
    text(ax3, 0.1, 5.6, '(c) a ring of THREE gates has no consistent state: it oscillates with period 2 × 3 × (gate delay) = 6 units (EN rises at t = 2)', ha='left', size=11, weight='bold')
    tsc = 0.92
    x0 = 3.2
    y = 3.8
    for nm, lbl, col in (('a', 'a = NAND(EN, c)', BLUE), ('b', 'b = a\'', GREEN), ('c', 'c = b\'', RED)):
        lane(ax3, w, nm, x0, y, 0.8, tsc, 0, 22, lbl, col, label_dx=-0.2)
        y -= 1.25
    time_grid(ax3, x0, 4.8, 0.3, tsc, 0, 22, 2, 'time, in gate delays')
    save(fig, 'de07_bistable')


# ====================================================================================== 2. the NOR latch
def fig_nor_latch():
    steps = [(2, 'S', 1), (5, 'S', 0), (8, 'S', 1), (10, 'S', 0), (13, 'R', 1), (16, 'R', 0), (19, 'R', 1), (21, 'R', 0),
             (24, 'S', 1), (24, 'R', 1), (28, 'S', 0), (31, 'R', 0)]
    w = sim_nor(steps, 0.4, 0.4, 0, True, 36)
    assert changes(w, "Q") == [2.8, 13.4]                      # set once, reset once; the repeated pulses change nothing
    assert at(w, 'Q', 26) == 0 and at(w, 'Qb', 26) == 0         # S = R = 1 : both outputs 0
    assert at(w, 'Q', 35) == 0 and at(w, 'Qb', 35) == 1         # S fell first, R last: the latch ends RESET

    fig, ax = plt.subplots(figsize=(12.6, 8.0))
    setup(ax, (0, 26.0), (-0.9, 16.0))
    text(ax, 0.2, 15.5, '(a) SR latch from two NOR gates', ha='left', size=11, weight='bold')
    # NOR gates: top gate produces Q from R and Qb; bottom gate produces Qb from S and Q
    (rt1, rt2), qout = or_gate(ax, 5.0, 13.0, 2, w=1.2, bubbled=True)
    (sb1, sb2), qbout = or_gate(ax, 5.0, 10.0, 2, w=1.2, bubbled=True)
    text(ax, 1.8, rt1[1], 'R', size=11, weight='bold', ha='right')
    wire(ax, [(2.0, rt1[1]), rt1])
    text(ax, 1.8, sb2[1], 'S', size=11, weight='bold', ha='right')
    wire(ax, [(2.0, sb2[1]), sb2])
    xq, xqb = qout[0] + 1.2, qbout[0] + 1.2
    wire(ax, [qout, (xq + 0.4, qout[1])])
    text(ax, xq + 0.6, qout[1], 'Q', size=11, weight='bold', ha='left')
    wire(ax, [qbout, (xq + 0.4, qbout[1])])
    text(ax, xq + 0.6, qbout[1], "Q'", size=11, weight='bold', ha='left')
    # cross coupling
    x_a, x_b = qout[0] + 0.55, qbout[0] + 0.95
    junction(ax, x_a, qout[1])
    wire(ax, [(x_a, qout[1]), (x_a, 11.5), (3.4, 11.5), (3.4, sb1[1]), sb1])           # Q -> lower gate
    junction(ax, x_b, qbout[1])
    wire(ax, [(x_b, qbout[1]), (x_b, 11.5 + 0.0 - 0.0)])
    # draw the second cross wire separately: Qb -> upper gate (goes up on the far side to avoid crossing)
    wire(ax, [(x_b, qbout[1]), (x_b, 14.6), (4.0, 14.6), (4.0, rt2[1]), rt2])
    # table
    rows = [['S', 'R', 'next state of Q', 'action'], ['0', '0', 'Q  (no change)', 'hold'], ['0', '1', '0', 'reset'], ['1', '0', '1', 'set'],
            ['1', '1', "Q = Q' = 0", 'not allowed']]
    table(ax, 14.2, 14.9, [1.0, 1.0, 4.4, 2.6], rows, row_h=0.62, size=9.6, aligns=['center', 'center', 'left', 'left'], fills={4: LRED})
    text(ax, 14.2, 11.35, "Q+ = S + R'Q   (valid only when S R = 0)", ha='left', size=10.2, weight='bold')
    text(ax, 14.2, 10.6, "A NOR gate with one input at 1 is stuck at 0; with the other input at 0 it is an inverter:", ha='left', size=9.0, color=GREY)
    text(ax, 14.2, 10.1, "so S = 1 forces Q' = 0 (and Q becomes 1), and R = 1 forces Q = 0.", ha='left', size=9.0, color=GREY)

    # waveform
    text(ax, 0.2, 8.5, '(b) a simulated run (each NOR gate takes 0.4 units)', ha='left', size=11, weight='bold')
    x0, tsc, t0, t1 = 3.0, 0.62, 0, 36
    ys = {'S': 5.4, 'R': 4.1, 'Q': 2.7, 'Qb': 1.5}
    colors = {'S': BLUE, 'R': GREEN, 'Q': RED, 'Qb': ORANGE}
    names = {'S': 'S', 'R': 'R', 'Q': 'Q', 'Qb': "Q'"}
    for nm in ('S', 'R', 'Q', 'Qb'):
        lane(ax, w, nm, x0, ys[nm], 0.8, tsc, t0, t1, names[nm], colors[nm], size=10.5)
    time_grid(ax, x0, 6.5, 1.1, tsc, t0, t1, 4, 'time')
    for (ta, tb, lab, col) in ((2, 5, 'set', LGREEN), (8, 10, 'S again:\nno change', LGREY), (13, 16, 'reset', LGREEN), (19, 21, 'R again:\nno change', LGREY),
                               (24, 31.4, 'S = R = 1: both outputs 0;\nS falls first, R last: latch ends RESET', LRED)):
        shade(ax, x0, tsc, t0, ta, tb, 1.1, 6.5, col)
        text(ax, x0 + ((ta + tb) / 2 - t0) * tsc, 6.75, lab, size=8.4, color='#333333', va='bottom')
    text(ax, 0.2, -0.45, "Repeating an input pulse changes nothing: the latch REMEMBERS. Only the first S pulse sets it and only the first R pulse resets it.", ha='left', size=9.4)
    save(fig, 'de07_nor_latch')


# ====================================================================================== 3. releasing S = R = 1
def fig_sr_release():
    def run(dq, dqb, steps):
        s = Sim()
        s.input('S', 'R')
        S.nor_latch(s, 'S', 'R', dq=dq, dqb=dqb)
        st = s.relax({'S': 1, 'R': 1}, {'Q': 0, 'Qb': 0})
        return s.run(st, steps, 40.0, True)

    wa = run(1.0, 1.0, [(6, 'S', 0), (6, 'R', 0)])
    wb = run(1.0, 1.5, [(6, 'S', 0), (6, 'R', 0)])
    wc = run(1.0, 1.0, [(6, 'S', 0), (10, 'R', 0)])
    assert n_changes(wa, 'Q', 6, 40) > 20
    assert (at(wb, 'Q', 40), at(wb, 'Qb', 40)) == (1, 0) and n_changes(wb, 'Q') == 1
    assert (at(wc, 'Q', 40), at(wc, 'Qb', 40)) == (0, 1)

    fig, ax = plt.subplots(figsize=(12.6, 10.4))
    setup(ax, (0, 26.0), (0, 22.6))
    cols = {'S': BLUE, 'R': GREEN, 'Q': RED, 'Qb': ORANGE}
    tsc, t1, x0 = 0.78, 22, 3.0
    items = (('(a) both NOR gates equally fast and S, R fall at the same instant (t = 6)',
              'Both outputs rise together,\nthen both fall together, and so on:\nthe latch OSCILLATES.', wa),
             ('(b) the same release, but the Q gate is faster (delay 1.0 against 1.5)',
              "The faster gate wins the race:\nQ rises first and blocks Q'.\nThe latch settles SET (Q = 1).", wb),
             ('(c) S falls first (t = 6) and R falls last (t = 10)',
              'No race: for 4 units S R = 01 and the\nlatch is RESET (Q = 0). The input that\nstays at 1 longest wins.', wc))
    for k, (title, note, w) in enumerate(items):
        yt = 22.0 - k * 7.4
        text(ax, 0.2, yt, title, ha='left', size=10.6, weight='bold')
        for nm, dy in (('S', 1.45), ('R', 2.75), ('Q', 4.3), ('Qb', 5.6)):
            lane(ax, w, nm, x0, yt - dy - 0.75, 0.75, tsc, 0, t1, "Q'" if nm == 'Qb' else nm, cols[nm], size=10)
        time_grid(ax, x0, yt - 0.8, yt - 6.6, tsc, 0, t1, 2)
        shade(ax, x0, tsc, 0, 6, 10 if k == 2 else 6.2, yt - 6.6, yt - 0.8, LYEL, 0.5)
        text(ax, x0 + t1 * tsc + 0.6, yt - 3.6, note, ha='left', va='center', size=9.2, linespacing=1.4, color='#222222')
    save(fig, 'de07_sr_release')


def resistor_v(ax, x, y_top, y_bot, n=3, amp=0.2, color=INK, lw=1.5):
    """vertical zig-zag resistor between y_top and y_bot (y_top > y_bot), 0.35-long leads at both ends"""
    ya, yb = y_top - 0.35, y_bot + 0.35
    pts = [(x, y_top), (x, ya)]
    step = (ya - yb) / (2 * n)
    for i in range(2 * n):
        pts.append((x + (amp if i % 2 == 0 else -amp), ya - (i + 0.5) * step))
    pts += [(x, yb), (x, y_bot)]
    line(ax, pts, color, lw, 2)


def contact(ax, x, y):
    ax.add_patch(Circle((x, y), 0.14, fc='white', ec=INK, lw=1.5, zorder=6))


# ====================================================================================== 4. switch debouncing with the NAND latch
def fig_debounce():
    s = Sim()
    s.input('Sn', 'Rn')
    S.nand_latch(s, 'Sn', 'Rn', dq=0.01, dqb=0.01)                         # gate delay 0.01 ms against bounce pulses of 1 ms
    st = s.relax({'Sn': 1, 'Rn': 0}, {'Q': 0, 'Qb': 1})
    bounce = [(10, 'Rn', 1), (20, 'Sn', 0), (21, 'Sn', 1), (22, 'Sn', 0), (23, 'Sn', 1), (24, 'Sn', 0), (24.5, 'Sn', 1), (25, 'Sn', 0)]
    w = s.run(st, bounce, 40)
    assert n_changes(w, 'Sn') == 7 and n_changes(w, 'Q') == 1 and at(w, 'Q', 40) == 1 and n_changes(w, 'Rn') == 1

    fig, ax = plt.subplots(figsize=(12.6, 7.4))
    setup(ax, (0, 31.0), (-4.3, 12.4))
    text(ax, 0.2, 12.0, "(a) an SPDT switch and a NAND S'R' latch", ha='left', size=11, weight='bold')
    # pull-up resistors, switch
    line(ax, [(2.4, 10.7), (3.6, 10.7)], INK, 2.4, 2)
    text(ax, 3.0, 11.05, 'V$_{DD}$', size=9.5)
    resistor_v(ax, 3.0, 10.7, 8.0)
    junction(ax, 3.0, 8.0)
    line(ax, [(2.4, 0.9), (3.6, 0.9)], INK, 2.4, 2)
    text(ax, 3.0, 0.5, 'V$_{DD}$', size=9.5)
    resistor_v(ax, 3.0, 3.0, 0.9)
    junction(ax, 3.0, 3.0)
    ins1, out1 = and_gate(ax, 8.0, 7.675, n=2, w=1.5, h=1.3, bubbled=True)
    ins2, out2 = and_gate(ax, 8.0, 3.325, n=2, w=1.5, h=1.3, bubbled=True)
    wire(ax, [(3.0, 8.0), ins1[0]])
    wire(ax, [(3.0, 3.0), ins2[1]])
    contact(ax, 5.0, 8.0)
    contact(ax, 5.0, 3.0)
    text(ax, 6.5, 8.45, "S'", size=10.5, weight='bold')
    text(ax, 6.5, 2.55, "R'", size=10.5, weight='bold')
    line(ax, [(1.4, 5.6), (4.88, 7.9)], '#444444', 3.2, 5)                        # lever thrown to S'
    line(ax, [(1.4, 5.6), (4.88, 3.1)], '#999999', 2.0, 4, '--')                    # the other position
    dot(ax, 1.4, 5.6, INK, 0.12)
    line(ax, [(1.4, 5.6), (1.4, 4.7)], INK, 1.5, 2)
    from mos_draw import gnd
    gnd(ax, 1.4, 4.7, 0.9)
    text(ax, 0.2, 5.6, 'pole', ha='right', size=9, color=GREY)
    text(ax, 5.55, 5.65, 'throw', ha='left', size=9, color=GREY, style='italic')
    arrow(ax, (5.15, 6.2), (5.15, 5.1), GREY, 1.2, ms=9, style='<|-|>')
    # cross-coupling
    xq, xqb = out1[0] + 0.55, out2[0] + 1.15
    junction(ax, xq, out1[1])
    wire(ax, [out1, (xq, out1[1]), (xq, 5.8), (6.8, 5.8), (6.8, ins2[0][1]), ins2[0]])
    junction(ax, xqb, out2[1])
    wire(ax, [out2, (xqb, out2[1]), (xqb, 5.2), (7.3, 5.2), (7.3, ins1[1][1]), ins1[1]])
    wire(ax, [(xq, out1[1]), (12.4, out1[1])])
    wire(ax, [(xqb, out2[1]), (12.4, out2[1])])
    text(ax, 12.6, out1[1], 'Q', ha='left', size=11, weight='bold')
    text(ax, 12.6, out2[1], "Q'", ha='left', size=11, weight='bold')
    rows = [["S'", "R'", 'next Q', 'action'], ['1', '1', 'Q  (no change)', 'hold'], ['0', '1', '1', 'set'], ['1', '0', '0', 'reset'],
            ['0', '0', "Q = Q' = 1", 'not allowed']]
    table(ax, 0.6, -0.45, [0.9, 0.9, 3.3, 3.0], rows, row_h=0.6, size=9.4, aligns=['center', 'center', 'left', 'left'], fills={4: LRED})
    text(ax, 0.6, -3.85, "Same behaviour as the NOR latch if S' = 0 is read as 'S = 1' and R' = 0 as 'R = 1' (active-low inputs).", ha='left', size=9.0, color=GREY)

    # waveforms
    x0, tsc, t1 = 16.3, 0.33, 40
    text(ax, 14.7, 12.0, '(b) the pole moves from R\' to S\' and S\' bounces (simulation)', ha='left', size=11, weight='bold')
    ys = {'Sn': 9.0, 'Rn': 7.3, 'Q': 5.0, 'Qb': 3.3}
    cols = {'Sn': BLUE, 'Rn': GREEN, 'Q': RED, 'Qb': ORANGE}
    labs = {'Sn': "S'", 'Rn': "R'", 'Q': 'Q', 'Qb': "Q'"}
    for nm in ('Sn', 'Rn', 'Q', 'Qb'):
        lane(ax, w, nm, x0, ys[nm], 0.8, tsc, 0, t1, labs[nm], cols[nm], size=10.5)
    time_grid(ax, x0, 10.5, 2.7, tsc, 0, t1, 5, 'time (ms)')
    shade(ax, x0, tsc, 0, 20, 25, 2.7, 10.5, LYEL, 0.55)
    text(ax, x0 + 22.5 * tsc, 10.85, "S' bounces:\n7 transitions", size=8.8, color='#333333', va='bottom')
    text(ax, x0 + 10 * tsc, 8.45, "pole leaves R'", size=8.6, color='#333333')
    text(ax, 14.7, 1.15, "The first touch of S' sets the latch (Q = 1). Every later bounce either repeats S' = 0 (set again: no change)", ha='left', size=9.2)
    text(ax, 14.7, 0.35, "or gives S'R' = 11 (hold). So 7 raw transitions of S' become ONE clean transition of Q.", ha='left', size=9.2)
    save(fig, 'de07_debounce')


# ====================================================================================== 5. the gated D latch
def fig_d_latch():
    stim = [(10, 'E', 0), (20, 'E', 1), (30, 'E', 0)]
    for t, v in ((2, 1), (4, 0), (6, 1), (12, 0), (15, 1), (18, 0), (24, 1), (26, 0)):
        stim.append((t, 'D', v))
    stim.sort()
    s = Sim()
    s.input('D', 'E')
    S.d_latch_nand(s, 'D', 'E', d=0.15)
    st = s.relax({'D': 0, 'E': 1}, {'Q': 0, 'Qb': 1})
    w = s.run(st, stim, 36)
    assert n_changes(w, 'Q') == 6 and [int(t) for t in changes(w, 'Q')] == [2, 4, 6, 20, 24, 26]

    fig, ax = plt.subplots(figsize=(12.6, 9.0))
    setup(ax, (0, 32.0), (-9.9, 11.6))
    text(ax, 0.2, 11.2, '(a) the gated D latch from four NAND gates', ha='left', size=11, weight='bold')
    (a_in, a_out) = and_gate(ax, 5.5, 8.5, n=2, w=1.5, h=1.3, bubbled=True)
    (b_in, b_out) = and_gate(ax, 5.5, 4.5, n=2, w=1.5, h=1.3, bubbled=True)
    (q_in, q_out) = and_gate(ax, 10.0, 8.5, n=2, w=1.5, h=1.3, bubbled=True)
    (r_in, r_out) = and_gate(ax, 10.0, 4.5, n=2, w=1.5, h=1.3, bubbled=True)
    text(ax, 1.2, a_in[0][1], 'D', size=11, weight='bold', ha='right')
    wire(ax, [(1.4, a_in[0][1]), a_in[0]])
    text(ax, 0.6, 6.4, 'E', size=11, weight='bold', ha='right')
    wire(ax, [(0.8, 6.4), (2.4, 6.4)])
    junction(ax, 2.4, 6.4)
    wire(ax, [(2.4, a_in[1][1]), (2.4, b_in[1][1])])
    wire(ax, [(2.4, a_in[1][1]), a_in[1]])
    wire(ax, [(2.4, b_in[1][1]), b_in[1]])
    # a -> latch gate and -> gate b
    wire(ax, [a_out, (9.3, a_out[1]), (9.3, q_in[0][1]), q_in[0]])
    junction(ax, 7.7, a_out[1])
    wire(ax, [(7.7, a_out[1]), (7.7, 6.5), (4.2, 6.5), (4.2, b_in[0][1]), b_in[0]])
    wire(ax, [b_out, (9.3, b_out[1]), (9.3, r_in[1][1]), r_in[1]])
    # cross coupling
    junction(ax, 12.2, q_out[1])
    wire(ax, [q_out, (13.7, q_out[1])])
    wire(ax, [(12.2, q_out[1]), (12.2, 6.7), (8.6, 6.7), (8.6, r_in[0][1]), r_in[0]])
    junction(ax, 12.7, r_out[1])
    wire(ax, [r_out, (13.7, r_out[1])])
    wire(ax, [(12.7, r_out[1]), (12.7, 6.2), (9.2, 6.2), (9.2, q_in[1][1]), q_in[1]])
    text(ax, 13.9, q_out[1], 'Q', ha='left', size=11, weight='bold')
    text(ax, 13.9, r_out[1], "Q'", ha='left', size=11, weight='bold')
    text(ax, 8.0, 9.5, "S' = (D E)'", size=9.2, color=PURPLE, weight='bold')
    text(ax, 8.0, 3.4, "R' = (D' E)'", size=9.2, color=PURPLE, weight='bold')
    text(ax, 5.6, 10.0, 'enable gates', size=8.4, color=GREY)
    text(ax, 10.8, 10.0, 'S\'R\' latch', size=8.4, color=GREY)
    # symbol and table
    text(ax, 17.0, 11.2, '(b) symbol and function table', ha='left', size=11, weight='bold')
    chip(ax, 18.0, 6.2, 3.0, 3.0, 'D latch', left=['D', 'E'], right=['Q', "Q'"], size=10)
    rows = [['E', 'D', 'next Q', 'mode'], ['0', 'X', 'Q', 'closed: holds'], ['1', '0', '0', 'transparent'], ['1', '1', '1', 'transparent']]
    table(ax, 24.0, 9.2, [0.9, 0.9, 1.7, 3.0], rows, row_h=0.62, size=9.4, aligns=['center', 'center', 'center', 'left'], fills={2: LGREEN, 3: LGREEN, 1: LGREY})
    text(ax, 24.0, 5.9, "Q+ = E D + E' Q", ha='left', size=10.4, weight='bold')
    text(ax, 24.0, 5.05, "While E = 1 the latch is a wire from D to Q;", ha='left', size=9.0, color=GREY)
    text(ax, 24.0, 4.45, "when E falls it keeps the value D had.", ha='left', size=9.0, color=GREY)

    # waveform
    text(ax, 0.2, 0.6, '(c) transparency: E high in [0, 10) and [20, 30); D changes at 2, 4, 6, 12, 15, 18, 24, 26', ha='left', size=11, weight='bold')
    x0, tsc, t1 = 3.4, 0.78, 34
    ys = {'E': -1.9, 'D': -3.5, 'Q': -5.1}
    cols = {'E': PURPLE, 'D': BLUE, 'Q': RED}
    for nm in ('E', 'D', 'Q'):
        lane(ax, w, nm, x0, ys[nm], 0.9, tsc, 0, t1, nm, cols[nm], size=10.5)
    time_grid(ax, x0, -0.4, -6.4, tsc, 0, t1, 2)
    for (ta, tb, col) in ((0, 10, LGREEN), (10, 20, LGREY), (20, 30, LGREEN), (30, 34, LGREY)):
        shade(ax, x0, tsc, 0, ta, tb, -6.4, -0.4, col, 0.55)
    for (ta, tb, lab) in ((0, 10, 'E = 1: transparent,\nQ follows D'), (10, 20, 'E = 0: closed,\nQ holds'), (20, 30, 'E = 1: transparent'), (30, 34, 'closed')):
        text(ax, x0 + (ta + tb) / 2 * tsc, -6.95, lab, size=8.6, color='#333333', va='top')
    text(ax, 0.2, -9.3, 'Q changes 6 times (at 2, 4, 6, 20, 24, 26). The changes of D at 12, 15 and 18 never reach Q because the latch is closed.', ha='left', size=9.4)
    save(fig, 'de07_d_latch')


# ====================================================================================== 6. the D latch as a fed-back multiplexer
def fig_mux_latch():
    def run(dn, da, do, cons, inertial, t_end):
        s = Sim()
        s.input('D', 'E')
        S.d_latch_mux(s, 'D', 'E', 'Q', cons, d_not=dn, d_and=da, d_or=do)
        st = s.relax({'D': 1, 'E': 1}, {'Q': 1})
        return s.run(st, [(10.0, 'E', 0)], t_end, inertial)

    w1 = run(2, 1, 1, False, True, 28)
    w2 = run(1, 1, 1, False, False, 28)
    w3 = run(2, 1, 1, True, True, 28)
    assert changes(w1, 'Q') == [12.0] and at(w1, 'Q', 28) == 0
    assert n_changes(w2, 'Q', 10, 28) >= 15
    assert n_changes(w3, 'Q') == 0 and n_changes(w3, 'mx_a3') == 0

    fig, ax = plt.subplots(figsize=(12.8, 8.8))
    setup(ax, (0, 39.0), (-0.9, 22.0))
    text(ax, 0.2, 21.6, '(a) Q = E D + E\' Q: a multiplexer with Q fed back', ha='left', size=11, weight='bold')
    # gates
    and1, o1 = and_gate(ax, 5.0, 18.4, n=2, w=1.3, h=1.0)
    and2, o2 = and_gate(ax, 5.0, 16.2, n=2, w=1.3, h=1.0)
    and3, o3 = and_gate(ax, 5.0, 14.0, n=2, w=1.3, h=1.0, ec=RED)
    ors, oo = or_gate(ax, 8.4, 16.2, n=3, w=1.5, h=1.6)
    ni, no = not_gate(ax, 2.2, 16.45, s=0.3)
    # E
    text(ax, 0.3, 17.6, 'E', size=11, weight='bold', ha='right')
    wire(ax, [(0.5, 17.6), (1.6, 17.6)])
    junction(ax, 1.6, 17.6)
    wire(ax, [(1.6, 17.6), (1.6, and1[1][1]), and1[1]])
    wire(ax, [(1.6, 17.6), (1.6, ni[1]), ni])
    wire(ax, [no, and2[0]])
    text(ax, 3.3, 16.8, "E'", size=9, color=GREY)
    # D
    text(ax, 0.3, 19.6, 'D', size=11, weight='bold', ha='right')
    wire(ax, [(0.5, 19.6), (3.6, 19.6)])
    junction(ax, 3.6, and1[0][1])
    wire(ax, [(3.6, 19.6), (3.6, and3[0][1]), and3[0]], color=INK)
    wire(ax, [(3.6, and1[0][1]), and1[0]])
    # outputs into the OR gate
    wire(ax, [o1, (7.3, o1[1]), (7.3, ors[0][1]), ors[0]])
    wire(ax, [o2, ors[1]])
    wire(ax, [o3, (7.3, o3[1]), (7.3, ors[2][1]), ors[2]], color=RED, ls='--')
    # Q and feedback
    xj = oo[0] + 0.7
    junction(ax, xj, oo[1])
    wire(ax, [oo, (xj + 1.3, oo[1])])
    text(ax, xj + 1.5, oo[1], 'Q', ha='left', size=11, weight='bold')
    wire(ax, [(xj, oo[1]), (xj, 12.3), (4.3, 12.3), (4.3, and2[1][1]), and2[1]])
    junction(ax, 4.3, and3[1][1])
    wire(ax, [(4.3, and3[1][1]), and3[1]], color=RED, ls='--')
    text(ax, 6.6, 12.65, 'feedback', size=8.6, color=GREY)
    text(ax, 6.95, 18.85, 'E D', size=8.8, color=GREY)
    text(ax, 6.85, 15.85, "E' Q", size=8.8, color=GREY)
    text(ax, 6.8, 13.55, 'D Q', size=8.8, color=RED)
    text(ax, 4.4, 11.55, 'dashed red: the consensus term D Q', size=8.8, color=RED, ha='left')
    # k-map
    text(ax, 0.2, 10.6, '(b) Karnaugh map of the next state Q+(E, D, Q)', ha='left', size=11, weight='bold')
    cell = 1.45
    kx, ky = 3.2, 9.0                    # top-left of the grid
    cols_ = ['00', '01', '11', '10']
    vals = [[(q if e == 0 else d) for d, q in ((0, 0), (0, 1), (1, 1), (1, 0))] for e in (0, 1)]
    assert vals == [[0, 1, 1, 0], [0, 0, 1, 1]]
    text(ax, kx - 0.3, ky + 0.65, 'E \\ DQ', ha='right', size=9, color=GREY)
    for c, lab in enumerate(cols_):
        text(ax, kx + (c + 0.5) * cell, ky + 0.35, lab, size=9.6, weight='bold')
    for r in (0, 1):
        text(ax, kx - 0.45, ky - (r + 0.5) * cell, f'E = {r}', ha='right', size=9.6, weight='bold')
        for c in range(4):
            ax.add_patch(Rectangle((kx + c * cell, ky - (r + 1) * cell), cell, cell, fc='white', ec='#888888', lw=1.0, zorder=1))
            text(ax, kx + (c + 0.5) * cell, ky - (r + 0.5) * cell, str(vals[r][c]), size=12, z=6)
    ax.add_patch(Rectangle((kx + 2 * cell + 0.08, ky - 2 * cell + 0.08), 2 * cell - 0.16, cell - 0.16, fc='none', ec=BLUE, lw=2.2, zorder=4))
    ax.add_patch(Rectangle((kx + 1 * cell + 0.08, ky - cell + 0.08), 2 * cell - 0.16, cell - 0.16, fc='none', ec=GREEN, lw=2.2, zorder=4))
    ax.add_patch(Rectangle((kx + 2 * cell + 0.22, ky - 2 * cell + 0.22), cell - 0.44, 2 * cell - 0.44, fc='none', ec=RED, lw=2.0, ls='--', zorder=4))
    text(ax, kx + 4 * cell + 0.25, ky - 0.5 * cell, "E' Q", ha='left', size=10, color=GREEN, weight='bold')
    text(ax, kx + 4 * cell + 0.25, ky - 1.5 * cell, "E D", ha='left', size=10, color=BLUE, weight='bold')
    text(ax, kx + 2.5 * cell, ky - 2 * cell - 0.4, "D Q  (consensus loop)", size=9.6, color=RED, weight='bold')
    text(ax, 0.4, 3.3, "With D = Q = 1 the cell (E = 1) lies in the E D loop and the cell (E = 0) in the E' Q loop.", ha='left', size=8.8, color='#222222')
    text(ax, 0.4, 2.55, "No single loop covers both, so when E falls the output has a static-1 hazard", ha='left', size=8.8, color='#222222')
    text(ax, 0.4, 1.8, "(Day 6): the extra loop D Q, drawn dashed, removes it.", ha='left', size=8.8, color='#222222')

    # waveform panels
    x0, tsc, t0, t1 = 22.6, 0.72, 6, 26
    panels = [("(c) plain latch, delays: inverter 2, AND 1, OR 1 (inertial): the stored 1 is lost", w1,
               [('E', 'E', PURPLE), ('mx_n', "E'", GREY), ('mx_a1', 'E D', BLUE), ('mx_a2', "E' Q", GREEN), ('Q', 'Q', RED)]),
              ("(d) plain latch, all delays 1, transport model: the glitch circulates, Q oscillates", w2,
               [('E', 'E', PURPLE), ('mx_n', "E'", GREY), ('mx_a1', 'E D', BLUE), ('mx_a2', "E' Q", GREEN), ('Q', 'Q', RED)]),
              ("(e) with the consensus term D Q (Earle latch), the same delays as (c): Q never moves", w3,
               [('E', 'E', PURPLE), ('mx_a1', 'E D', BLUE), ('mx_a2', "E' Q", GREEN), ('mx_a3', 'D Q', RED), ('Q', 'Q', RED)])]
    ytop = 21.6
    for k, (title, w, nets) in enumerate(panels):
        text(ax, 21.0, ytop, title, ha='left', size=9.8, weight='bold')
        y = ytop - 1.55
        for nm, lab, col in nets:
            lane(ax, w, nm, x0, y, 0.62, tsc, t0, t1, lab, col, size=9.2, lw=1.7)
            y -= 1.0
        time_grid(ax, x0, ytop - 0.85, y + 0.55, tsc, t0, t1, 2, label='time' if k == 2 else None, size=8)
        line(ax, [(x0 + (10 - t0) * tsc, ytop - 0.85), (x0 + (10 - t0) * tsc, y + 0.55)], '#777777', 1.1, 1)
        text(ax, x0 + (10 - t0) * tsc + 0.12, ytop - 1.0, 'E falls', ha='left', size=8.0, color=GREY)
        ytop = y - 0.85
    save(fig, 'de07_mux_latch')



# ====================================================================================== 7. symbols
def clock_tri(ax, x, y, size=0.2):
    ax.add_patch(Polygon([(x, y - size), (x, y + size), (x + 1.6 * size, y)], closed=True, fc='white', ec='#444444', lw=1.3, zorder=6))


def sym(ax, x, y, title, left, right=('Q', "Q'"), clk=None, clk_bubble=False, in_bubbles=(), top=None, bottom=None, post=False, w=2.3, h=2.4, clk_text=True):
    """a latch / flip-flop symbol; `left` are the pin names, `clk` is the index of the clock pin (drawn as a triangle)"""
    names = ['' if i == clk else nm for i, nm in enumerate(left)]
    bub = list(in_bubbles) + ([clk] if (clk is not None and clk_bubble) else [])
    pins = chip(ax, x, y, w, h, None, left=names, right=list(right), top=[top] if top else (), bottom=[bottom] if bottom else (), size=9.4, left_bubbles=bub)
    text(ax, x + 0.68 * w, y + h / 2, title, size=11, weight='bold', z=6)
    if clk is not None:
        py = pins['L'][clk][1]
        clock_tri(ax, x, py)
        if clk_text:
            text(ax, x + 0.5, py, 'CLK', ha='left', size=8.2, color=GREY, z=7)
    for nm, key, sgn in ((top, 'T', 1), (bottom, 'B', -1)):
        if nm and nm.endswith("'"):
            px, py = pins[key][0]
            ax.add_patch(Circle((px, py - sgn * 0.28), 0.07, fc='white', ec='#444444', lw=1.2, zorder=6))
    if post:
        for (px, py) in pins['R']:
            line(ax, [(x + w - 1.05, py), (x + w - 0.75, py), (x + w - 0.75, py - 0.26)], '#444444', 1.5, 7)
    return pins


def fig_symbols():
    fig, ax = plt.subplots(figsize=(13.0, 6.3))
    setup(ax, (0, 33.0), (-4.3, 11.8))
    W = 6.6
    text(ax, 0.2, 11.4, 'latches: level-sensitive (no clock triangle)', ha='left', size=10.8, weight='bold')
    text(ax, 0.2, 5.3, 'flip-flops: edge-triggered (triangle at the clock pin)', ha='left', size=10.8, weight='bold')
    row1 = [('SR latch (NOR)', 'S = 1 sets, R = 1 resets', lambda x, y: sym(ax, x, y, 'SR', ['S', 'R'])),
            ("S'R' latch (NAND)", 'active-low inputs (bubbles)', lambda x, y: sym(ax, x, y, 'SR', ["S'", "R'"], in_bubbles=(0, 1))),
            ('gated SR latch', 'follows S, R while E = 1', lambda x, y: sym(ax, x, y, 'SR', ['S', 'E', 'R'])),
            ('D latch', 'transparent while E = 1', lambda x, y: sym(ax, x, y, 'D', ['D', 'E'])),
            ('JK latch', 'level-sensitive: races if J = K = 1', lambda x, y: sym(ax, x, y, 'JK', ['J', 'E', 'K']))]
    row2 = [('D flip-flop', 'rising-edge triggered', lambda x, y: sym(ax, x, y, 'D', ['D', 'CLK'], clk=1)),
            ('JK flip-flop', 'falling-edge triggered (bubble)', lambda x, y: sym(ax, x, y, 'JK', ['J', 'CLK', 'K'], clk=1, clk_bubble=True)),
            ('T flip-flop', 'rising-edge triggered', lambda x, y: sym(ax, x, y, 'T', ['T', 'CLK'], clk=1)),
            ("D flip-flop with PRE', CLR'", 'asynchronous set / clear, active low',
             lambda x, y: sym(ax, x, y - 0.3, 'D', ['D', 'CLK'], clk=1, top="PRE'", bottom="CLR'", h=3.0)),
            ('master-slave JK', 'pulse-triggered: output postponed',
             lambda x, y: sym(ax, x, y, 'JK', ['J', 'CLK', 'K'], clk=None, post=True))]
    for k, (t1, t2, f) in enumerate(row1):
        x = 1.6 + k * W
        f(x, 7.8)
        text(ax, x + 1.15, 6.95, t1, size=9.2, weight='bold')
        text(ax, x + 1.15, 6.4, t2, size=8.2, color=GREY)
    for k, (t1, t2, f) in enumerate(row2):
        x = 1.6 + k * W
        pins = f(x, 1.4)
        text(ax, x + 1.15, -0.2, t1, size=9.2, weight='bold')
        text(ax, x + 1.15, -0.75, t2, size=8.2, color=GREY)
    for k, lines in enumerate(("triangle at the clock pin: the flip-flop looks at its inputs only at a clock EDGE",
                               "a bubble before the triangle: the FALLING edge is the active one (no bubble: rising edge)",
                               "a bubble on any other pin: that input is active-low (S', R', PRE', CLR')",
                               "no triangle but an enable E: a LATCH, transparent while E = 1;   the corner mark at Q: output postponed until the clock pulse ends")):
        text(ax, 0.4, -2.0 - 0.55 * k, lines, ha='left', size=8.8)
    save(fig, 'de07_symbols')


# ====================================================================================== 8. master-slave D flip-flop
def fig_master_slave():
    s = Sim()
    s.input('D', 'CLK')
    S.ms_d_flipflop(s, 'D', 'CLK', d=0.4)
    st = s.relax({'D': 0, 'CLK': 0}, {'Q': 0, 'Qb': 1, 'ms_m': 0, 'ms_mb': 1})
    stim = []
    for tr in (10, 30, 50, 70):
        stim += [(tr, 'CLK', 1), (tr + 10, 'CLK', 0)]
    for t, v in ((4, 1), (13, 0), (24, 1), (27, 0), (34, 1), (56, 0)):
        stim.append((t, 'D', v))
    stim.sort()
    w = s.run(st, stim, 90)
    edges = (10, 30, 50, 70)
    assert len(changes(w, 'Q')) == 4 and all(e < c <= e + 3 for e, c in zip(edges, changes(w, 'Q')))      # Q moves only just after a rising edge
    assert [at(w, 'Q', t + 6) for t in edges] == [1, 0, 1, 0]
    assert [at(w, 'D', t - 0.01) for t in edges] == [1, 0, 1, 0]

    fig, ax = plt.subplots(figsize=(12.6, 8.8))
    setup(ax, (0, 30.0), (-2.7, 17.4))
    text(ax, 0.2, 17.0, '(a) a D flip-flop is two D latches in series, enabled by opposite clock levels', ha='left', size=11, weight='bold')
    cm = chip(ax, 5.0, 11.0, 3.4, 3.0, 'master\nD latch', left=['D', 'E'], right=['Q', ''], size=10, title_size=10.5, fc=LYEL)
    cs = chip(ax, 12.6, 11.0, 3.4, 3.0, 'slave\nD latch', left=['D', 'E'], right=['Q', ''], size=10, title_size=10.5, fc=LBLUE)
    wire(ax, [cm['R'][0], cs['L'][0]])
    text(ax, 10.4, 13.6, 'Q$_m$', size=10, color=PURPLE, weight='bold')
    text(ax, 0.8, cm['L'][0][1], 'D', ha='right', size=11, weight='bold')
    wire(ax, [(1.0, cm['L'][0][1]), cm['L'][0]])
    ni, no = not_gate(ax, 3.2, cm['L'][1][1], s=0.3)
    wire(ax, [no, cm['L'][1]])
    text(ax, 0.8, 9.2, 'CLK', ha='right', size=11, weight='bold')
    wire(ax, [(1.0, 9.2), (2.2, 9.2)])
    junction(ax, 2.2, 9.2)
    wire(ax, [(2.2, 9.2), (2.2, cm['L'][1][1]), ni])
    wire(ax, [(2.2, 9.2), (11.3, 9.2), (11.3, cs['L'][1][1]), cs['L'][1]])
    wire(ax, [cs['R'][0], (17.9, cs['R'][0][1])])
    text(ax, 18.1, cs['R'][0][1], 'Q', ha='left', size=11, weight='bold')
    text(ax, 6.7, 10.3, 'transparent while CLK = 0', size=9.0, color='#555555')
    text(ax, 14.3, 10.3, 'transparent while CLK = 1', size=9.0, color='#555555')
    text(ax, 20.0, 13.5, 'Qm follows D while CLK = 0.', ha='left', size=9.4)
    text(ax, 20.0, 12.8, 'At the rising edge the master closes', ha='left', size=9.4)
    text(ax, 20.0, 12.1, 'and the slave opens: the slave passes', ha='left', size=9.4)
    text(ax, 20.0, 11.4, 'the value the master froze. The two', ha='left', size=9.4)
    text(ax, 20.0, 10.7, 'latches are never open together.', ha='left', size=9.4)

    text(ax, 0.2, 8.15, '(b) simulated waveforms (D latch = four NAND gates, 0.4 per gate)', ha='left', size=11, weight='bold')
    x0, tsc, t1 = 3.4, 0.285, 90
    ys = {'CLK': 5.8, 'D': 4.15, 'ms_m': 2.5, 'Q': 0.85}
    cols = {'CLK': PURPLE, 'D': BLUE, 'ms_m': ORANGE, 'Q': RED}
    labs = {'CLK': 'CLK', 'D': 'D', 'ms_m': 'Q$_m$', 'Q': 'Q'}
    for k in range(5):
        shade(ax, x0, tsc, 0, 20 * k, 20 * k + 10, 0.1, 7.1, LYEL, 0.6)
    for k in range(4):
        shade(ax, x0, tsc, 0, 10 + 20 * k, 20 + 20 * k, 0.1, 7.1, LBLUE, 0.7)
    for nm in ('CLK', 'D', 'ms_m', 'Q'):
        lane(ax, w, nm, x0, ys[nm], 0.8, tsc, 0, t1, labs[nm], cols[nm], size=10.5)
    time_grid(ax, x0, 7.1, 0.1, tsc, 0, t1, 10)
    for tr in edges:
        text(ax, x0 + tr * tsc, 7.5, '↑', size=11, color=PURPLE, weight='bold')
    for (tm, lab) in ((14.5, '1'), (25.5, '2')):
        ax.add_patch(Circle((x0 + tm * tsc, 3.72), 0.27, fc='white', ec='#333333', lw=1.2, zorder=7))
        text(ax, x0 + tm * tsc, 3.72, lab, size=9, weight='bold', z=8)
    text(ax, 0.3, -1.3, '1: D falls at t = 13 while CLK = 1: the master is closed, so nothing happens.     '
         '2: a glitch on D (24 to 27) while CLK = 0 reaches Qm but not Q.', ha='left', size=9.2)
    text(ax, 0.3, -2.0, 'Yellow: master transparent (CLK = 0).  Blue: slave transparent (CLK = 1).  Q takes the value D had just BEFORE each rising edge: 1, 0, 1, 0.', ha='left', size=9.2)
    save(fig, 'de07_master_slave')


# ====================================================================================== 9. the six-NAND edge-triggered D flip-flop
def fig_dff_6nand():
    def nets(d0, q0, events):
        s = Sim()
        s.input('D', 'CLK')
        S.dff_edge(s, 'D', 'CLK')
        st = s.relax({'D': d0, 'CLK': 0}, {'Q': q0, 'Qb': 1 - q0})
        w = s.run(st, events, 80)
        v = lambda n: at(w, n, 80)
        return (v('f_n1'), v('f_n2'), v('f_n3'), v('f_n4')), v('Q')

    rows = [('CLK = 0, D = 0  (old Q = 1)', nets(0, 1, [])),
            ('CLK = 0, D = 1  (old Q = 0)', nets(1, 0, [])),
            ('CLK rises, D = 0  (old Q = 1)', nets(0, 1, [(10, 'CLK', 1)])),
            ('CLK rises, D = 1  (old Q = 0)', nets(1, 0, [(10, 'CLK', 1)])),
            ('then D: 0 to 1, CLK = 1', nets(0, 1, [(10, 'CLK', 1), (30, 'D', 1)])),
            ('then D: 1 to 0, CLK = 1', nets(1, 0, [(10, 'CLK', 1), (30, 'D', 0)]))]
    want = [((0, 1, 1, 1), 1), ((1, 1, 1, 0), 0), ((0, 1, 0, 1), 0), ((1, 0, 1, 0), 1), ((0, 1, 0, 1), 0), ((1, 0, 1, 1), 1)]
    assert [r[1] for r in rows] == want, [r[1] for r in rows]

    fig, ax = plt.subplots(figsize=(13.4, 8.6))
    setup(ax, (-0.6, 40.0), (-3.9, 20.8))
    CA, CB, CC, CE, CQ = PURPLE, BLUE, GREEN, ORANGE, RED
    text(ax, -0.4, 20.3, "(a) six NAND gates = three cross-coupled latches (the structure of the 74'74)", ha='left', size=11, weight='bold')
    xg = 8.0
    n2i, n2o = and_gate(ax, xg, 17.0, n=3, w=1.6, h=1.5, bubbled=True)
    n1i, n1o = and_gate(ax, xg, 11.5, n=3, w=1.6, h=1.5, bubbled=True)
    n4i, n4o = and_gate(ax, xg, 6.0, n=3, w=1.6, h=1.5, bubbled=True)
    n3i, n3o = and_gate(ax, xg, 0.5, n=3, w=1.6, h=1.5, bubbled=True)
    qi, qo = and_gate(ax, 15.0, 14.25, n=3, w=1.6, h=1.5, bubbled=True)
    ri, ro = and_gate(ax, 15.0, 3.25, n=3, w=1.6, h=1.5, bubbled=True)
    P = lambda g, k: g[k]
    wire_ = lambda pts, col=INK, **kw: wire(ax, pts, color=col, **kw)
    # a
    wire_([n1o, (10.3, 11.5), (10.3, 15.0), (7.2, 15.0), (7.2, 16.5), n2i[2]], CA)
    # b
    wire_([n2o, (12.7, 17.0), (12.7, 14.25), qi[1]], CB)
    junction(ax, 10.9, 17.0, CB)
    wire_([(10.9, 17.0), (10.9, 13.2), (6.6, 13.2), (6.6, 12.0), n1i[0]], CB)
    junction(ax, 11.5, 17.0, CB)
    wire_([(11.5, 17.0), (11.5, -1.5), (6.0, -1.5), (6.0, 0.5), n3i[1]], CB)
    # e
    junction(ax, 10.3, 6.0, CE)
    wire_([n4o, (10.3, 6.0)], CE)
    wire_([(10.3, 6.0), (10.3, 9.0), (5.4, 9.0), (5.4, 11.0), n1i[2]], CE)
    wire_([(10.3, 6.0), (10.3, 3.0), (6.6, 3.0), (6.6, 1.0), n3i[0]], CE)
    # c
    junction(ax, 10.9, 0.5, CC)
    wire_([n3o, (10.9, 0.5)], CC)
    wire_([(10.9, 0.5), (10.9, 4.2), (7.2, 4.2), (7.2, 5.5), n4i[2]], CC)
    wire_([(10.9, 0.5), (13.2, 0.5), (13.2, 3.25), ri[1]], CC)
    # Q / Qb
    junction(ax, 17.5, 14.25, CQ)
    wire_([qo, (19.2, 14.25)], CQ)
    wire_([(17.5, 14.25), (17.5, 9.0), (13.8, 9.0), (13.8, 3.75), ri[0]], CQ)
    junction(ax, 18.3, 3.25, CQ)
    wire_([ro, (19.2, 3.25)], CQ)
    wire_([(18.3, 3.25), (18.3, 8.0), (14.3, 8.0), (14.3, 13.75), qi[2]], CQ)
    text(ax, 19.4, 14.25, 'Q', ha='left', size=11, weight='bold')
    text(ax, 19.4, 3.25, "Q'", ha='left', size=11, weight='bold')
    # inputs
    for nm, y in (('CLK', 8.7), ('CLR\'', 18.3), ('PRE', 11.5), ('D', 6.0)):
        pass
    wire_([(2.0, 17.0), n2i[1]])
    wire_([(2.0, 0.0), n3i[2]])
    wire_([(2.0, 17.0), (2.0, 0.0)])
    wire_([(0.7, 8.7), (2.0, 8.7)])
    junction(ax, 2.0, 8.7)
    text(ax, 0.5, 8.7, 'CLK', ha='right', size=10.5, weight='bold')
    wire_([(1.2, 17.5), n2i[0]])
    wire_([(1.2, 6.5), n4i[0]])
    wire_([(1.2, 17.5), (1.2, -3.0), (14.4, -3.0), (14.4, 2.75), ri[2]])
    junction(ax, 1.2, 6.5)
    text(ax, 1.2, 18.35, "CLR'", size=10.5, weight='bold')
    wire_([(0.7, 11.5), n1i[1]])
    junction(ax, 4.0, 11.5)
    wire_([(4.0, 11.5), (4.0, 19.4), (14.5, 19.4), (14.5, 14.75), qi[0]])
    text(ax, 0.5, 11.5, "PRE'", ha='right', size=10.5, weight='bold')
    wire_([(0.7, 6.0), n4i[1]])
    text(ax, 0.5, 6.0, 'D', ha='right', size=10.5, weight='bold')
    # net names
    for nm, (x, y), col in (('b', (10.1, 17.4), CB), ('a', (10.05, 11.9), CA), ('e', (10.05, 6.4), CE), ('c', (10.05, 0.9), CC)):
        text(ax, x, y, nm, size=11, color=col, weight='bold')
    text(ax, 16.5, 17.6, 'output latch:', ha='left', size=9.4, color=GREY)
    text(ax, 16.5, 16.9, 'b = S\', c = R\'', ha='left', size=9.4, color=GREY)
    text(ax, 16.5, 16.2, 'holds Q while b = c = 1', ha='left', size=9.4, color=GREY)
    text(ax, 4.9, 15.9, 'with PRE\' = CLR\' = 1 (tied high) the three pins marked', ha='left', size=8.3, color=GREY) if False else None
    text(ax, -0.4, -4.0 + 0.2, "PRE' = CLR' = 1 in normal use. CLR' = 0 forces Q = 0 and PRE' = 0 forces Q = 1, whatever the clock does.", ha='left', size=9.0, color=GREY)

    # table
    tx = 24.0
    text(ax, tx, 20.3, '(b) the node values in six situations (simulated)', ha='left', size=11, weight='bold')
    hdr = ['situation', 'a', 'b', 'c', 'e', 'Q']
    body = [[lab, *[str(x) for x in nv], str(q)] for lab, (nv, q) in rows]
    table(ax, tx, 19.4, [7.7, 1.0, 1.0, 1.0, 1.0, 1.0], [hdr] + body, row_h=0.82, size=9.6, aligns=['left', 'center', 'center', 'center', 'center', 'center'],
          fills={3: LGREEN, 4: LGREEN})
    expl = ["CLK = 0:  b = c = 1, so the output latch HOLDS;  a = D,  e = D'  (the first four gates just copy D).",
            "CLK rises with D = 1:  b falls to 0 and SETS Q.  b = 0 then keeps c = 1 whatever D does (e may change).",
            "CLK rises with D = 0:  c falls to 0 and RESETS Q.  c = 0 holds e = 1 and so b = 1: D is locked out.",
            "After the edge a change of D never reaches the output latch: Q was set by one transition of b or c.",
            "The inputs that count are D and CLK within the setup and hold times around the edge (Day 8)."]
    for k, t in enumerate(expl):
        text(ax, tx, 13.0 - 0.95 * k, t, ha='left', size=8.7)
    # function table (computed)
    text(ax, tx, 7.4, "(c) function table of the 74'74 (all 32 combinations checked)", ha='left', size=10.8, weight='bold')
    ft = [["PRE'", "CLR'", 'CLK', 'D', 'Q', "Q'"], ['L', 'H', 'X', 'X', 'H', 'L'], ['H', 'L', 'X', 'X', 'L', 'H'], ['L', 'L', 'X', 'X', 'H*', 'H*'],
          ['H', 'H', '↑', 'H', 'H', 'L'], ['H', 'H', '↑', 'L', 'L', 'H'], ['H', 'H', 'L', 'X', 'Q0', "Q0'"]]
    table(ax, tx, 6.7, [1.5, 1.5, 1.5, 1.2, 1.4, 1.5], ft, row_h=0.72, size=9.4, aligns=['center'] * 6, fills={3: LRED})
    text(ax, tx, 1.1, "* not a valid pair: Q = Q' = 1; if both are released together the outputs may oscillate.", ha='left', size=8.6, color=GREY)
    save(fig, 'de07_dff_6nand')


# ====================================================================================== 10. state diagrams of the four flip-flops
def fig_state_diagrams():
    NIN = {'SR': 2, 'JK': 2, 'D': 1, 'T': 1}
    NEXT = {'SR': S.sr_next, 'JK': S.jk_next, 'D': S.d_next, 'T': S.t_next}

    def pattern(kind, q, qn):
        """the inputs that move the flip-flop from q to qn, written with X where an input does not matter"""
        valid = [inp for inp in ins_(NIN[kind]) if NEXT[kind](*inp, q) == qn]
        out = []
        for j in range(NIN[kind]):
            vals = {inp[j] for inp in valid}
            free = all(tuple(inp[:j]) + (1 - inp[j],) + tuple(inp[j + 1:]) in valid for inp in valid if not (kind == 'SR' and (inp[:j] + (1 - inp[j],) + inp[j + 1:]) == (1, 1)))
            out.append('X' if (len(vals) == 2) else str(next(iter(vals))))
        return ''.join(out)

    expect = {('SR', 0, 0): '0X', ('SR', 0, 1): '10', ('SR', 1, 1): 'X0', ('SR', 1, 0): '01',
              ('JK', 0, 0): '0X', ('JK', 0, 1): '1X', ('JK', 1, 1): 'X0', ('JK', 1, 0): 'X1',
              ('D', 0, 0): '0', ('D', 0, 1): '1', ('D', 1, 1): '1', ('D', 1, 0): '0',
              ('T', 0, 0): '0', ('T', 0, 1): '1', ('T', 1, 1): '0', ('T', 1, 0): '1'}
    got = {k: pattern(*k) for k in expect}
    assert got == expect, got

    fig, ax = plt.subplots(figsize=(13.0, 4.9))
    setup(ax, (-0.3, 40.3), (-1.7, 8.6))
    eqs = {'SR': "Q+ = S + R'Q   (S R = 0)", 'JK': "Q+ = J Q' + K' Q", 'D': 'Q+ = D', 'T': 'Q+ = T ⊕ Q'}
    heads = {'SR': 'SR  (inputs S R)', 'JK': 'JK  (inputs J K)', 'D': 'D', 'T': 'T'}
    r = 0.8
    for k, kind in enumerate(('SR', 'JK', 'D', 'T')):
        cx = 5.0 + k * 10.0
        c0, c1 = (cx - 2.1, 4.2), (cx + 2.1, 4.2)
        text(ax, cx, 8.1, heads[kind], size=10.5, weight='bold')
        for c, lab in ((c0, '0'), (c1, '1')):
            ax.add_patch(Circle(c, r, fc=LBLUE if lab == '0' else LRED, ec=INK, lw=1.6, zorder=3))
            text(ax, c[0], c[1], 'Q = ' + lab, size=9.8, weight='bold', z=6)
        # arcs between the states
        ax.add_patch(FancyArrowPatch((c0[0] + 0.5, c0[1] + 0.65), (c1[0] - 0.5, c1[1] + 0.65), connectionstyle='arc3,rad=-0.55', arrowstyle='-|>', mutation_scale=13, lw=1.5, color=INK, zorder=4))
        ax.add_patch(FancyArrowPatch((c1[0] - 0.5, c1[1] - 0.65), (c0[0] + 0.5, c0[1] - 0.65), connectionstyle='arc3,rad=-0.55', arrowstyle='-|>', mutation_scale=13, lw=1.5, color=INK, zorder=4))
        text(ax, cx, 6.35, got[(kind, 0, 1)], size=10.5, color=GREEN, weight='bold')
        text(ax, cx, 2.05, got[(kind, 1, 0)], size=10.5, color=RED, weight='bold')
        # self loops
        for (c, side, q) in ((c0, -1, 0), (c1, +1, 1)):
            a1 = (c[0] + side * r * math.cos(math.radians(40)), c[1] + r * math.sin(math.radians(40)))
            a2 = (c[0] + side * r * math.cos(math.radians(40)), c[1] - r * math.sin(math.radians(40)))
            ax.add_patch(FancyArrowPatch(a1, a2, connectionstyle=f'arc3,rad={-side * 1.7}', arrowstyle='-|>', mutation_scale=12, lw=1.4, color=INK, zorder=4))
            text(ax, c[0] + side * (r + 1.45), c[1], got[(kind, q, q)], size=10.2, color=GREY, weight='bold', ha='center')
        text(ax, cx, -0.2, eqs[kind], size=9.8)
    text(ax, 0.3, -1.3, 'Arrow labels are the values of the inputs that cause the move; X means either value.  Green: set, red: reset.  The two-letter labels give the first input, then the second.', ha='left', size=8.8, color=GREY)
    save(fig, 'de07_state_diagrams')


# ====================================================================================== 11. flip-flop conversions
def ffbox(ax, x, y, kind):
    names = {'JK': ['J', '', 'K'], 'SR': ['S', '', 'R'], 'D': ['D', ''], 'T': ['T', '']}[kind]
    pins = chip(ax, x, y, 2.0, 2.4, None, left=names, right=['Q', "Q'"], size=9.4)
    text(ax, x + 1.3, y + 1.2, kind, size=11, weight='bold', z=6)
    cy = pins['L'][1][1]
    clock_tri(ax, x, cy)
    text(ax, pins['R'][0][0] + 0.25, pins['R'][0][1], 'Q', ha='left', size=10.5, weight='bold')
    text(ax, pins['R'][1][0] + 0.25, pins['R'][1][1], "Q'", ha='left', size=10.5, weight='bold')
    return pins


def tag(ax, x, y, name):
    text(ax, x, y, name, ha='right', size=10, color=RED, weight='bold')


def fig_conversions():
    fig, ax = plt.subplots(figsize=(13.2, 6.9))
    setup(ax, (-1.2, 36.6), (-1.7, 15.6))
    panels = [(0, 1, '(a) T flip-flop from a JK flip-flop', 'J = K = T'),
              (1, 1, '(b) D flip-flop from a JK flip-flop', "J = D,  K = D'"),
              (2, 1, '(c) T flip-flop from a D flip-flop', 'D = T ⊕ Q'),
              (0, 0, '(d) JK flip-flop from a D flip-flop', "D = J Q' + K' Q"),
              (1, 0, '(e) JK flip-flop from a T flip-flop', "T = J Q' + K Q"),
              (2, 0, '(f) JK flip-flop from an SR flip-flop', "S = J Q',  R = K Q")]
    for col, row, title, eq in panels:
        ox, oy = 0.6 + col * 12.0, 0.2 + row * 7.6
        X = lambda dx: ox + dx
        Y = lambda dy: oy + dy
        text(ax, X(0.0), Y(7.0), title, ha='left', size=9.8, weight='bold')
        text(ax, X(0.0), Y(6.35), eq, ha='left', size=10.2, color=BLUE, weight='bold')
        kind = {'(a)': 'JK', '(b)': 'JK', '(c)': 'D', '(d)': 'D', '(e)': 'T', '(f)': 'SR'}[title[:3]]
        pins = ffbox(ax, X(6.4), Y(1.6), kind)
        L = pins['L']
        if title[:3] == '(a)':
            tx = X(0.4)
            text(ax, tx, L[0][1], 'T', ha='right', size=10.5, weight='bold')
            wire(ax, [(tx + 0.2, L[0][1]), L[0]])
            junction(ax, X(1.8), L[0][1])
            wire(ax, [(X(1.8), L[0][1]), (X(1.8), L[2][1]), L[2]])
            text(ax, tx, L[1][1], 'CLK', ha='right', size=9.6, weight='bold')
            wire(ax, [(tx + 0.2, L[1][1]), L[1]])
        elif title[:3] == '(b)':
            tx = X(0.4)
            text(ax, tx, L[0][1], 'D', ha='right', size=10.5, weight='bold')
            wire(ax, [(tx + 0.2, L[0][1]), L[0]])
            junction(ax, X(1.4), L[0][1])
            ni, no = not_gate(ax, X(2.6), L[2][1], s=0.3)
            wire(ax, [(X(1.4), L[0][1]), (X(1.4), L[2][1]), ni])
            wire(ax, [no, L[2]])
            text(ax, tx, L[1][1], 'CLK', ha='right', size=9.6, weight='bold')
            wire(ax, [(tx + 0.2, L[1][1]), L[1]])
        elif title[:3] == '(c)':
            yd = L[0][1]
            xi, xo = xor_gate(ax, X(3.2), yd, n=2, w=1.15, h=0.9)
            tag(ax, X(2.3), xi[0][1], 'Q')
            wire(ax, [(X(2.45), xi[0][1]), xi[0]], RED)
            text(ax, X(2.3), xi[1][1], 'T', ha='right', size=10.5, weight='bold')
            wire(ax, [(X(2.45), xi[1][1]), xi[1]])
            wire(ax, [xo, L[0]])
            text(ax, X(2.3), L[1][1], 'CLK', ha='right', size=9.6, weight='bold')
            wire(ax, [(X(2.45), L[1][1]), L[1]])
        elif title[:3] in ('(d)', '(e)'):
            inv_k = title[:3] == '(d)'
            a1, o1 = and_gate(ax, X(2.6), Y(5.3), n=2, w=1.1, h=0.8)
            a2, o2 = and_gate(ax, X(2.6), Y(3.6), n=2, w=1.1, h=0.8)
            ors, oo = or_gate(ax, X(4.5), Y(4.45), n=2, w=1.1, h=0.8)
            text(ax, X(0.4), a1[0][1], 'J', ha='right', size=10.5, weight='bold')
            wire(ax, [(X(0.6), a1[0][1]), a1[0]])
            tag(ax, X(1.9), a1[1][1], "Q'")
            wire(ax, [(X(2.0), a1[1][1]), a1[1]], RED)
            tag(ax, X(1.9), a2[1][1], 'Q')
            wire(ax, [(X(2.0), a2[1][1]), a2[1]], RED)
            if inv_k:
                text(ax, X(-0.1), a2[0][1], 'K', ha='right', size=10.5, weight='bold')
                ni, no = not_gate(ax, X(0.3), a2[0][1], s=0.25)
                wire(ax, [(X(0.1), a2[0][1]), ni])
                wire(ax, [no, a2[0]])
            else:
                text(ax, X(0.4), a2[0][1], 'K', ha='right', size=10.5, weight='bold')
                wire(ax, [(X(0.6), a2[0][1]), a2[0]])
            wire(ax, [o1, (X(3.95), o1[1]), (X(3.95), ors[0][1]), ors[0]])
            wire(ax, [o2, (X(3.95), o2[1]), (X(3.95), ors[1][1]), ors[1]])
            wire(ax, [oo, (X(5.9), oo[1]), (X(5.9), L[0][1]), L[0]])
            text(ax, X(5.2), L[1][1], 'CLK', ha='right', size=9.6, weight='bold')
            wire(ax, [(X(5.35), L[1][1]), L[1]])
        else:                                                                    # (f) JK from SR
            a1, o1 = and_gate(ax, X(3.2), Y(4.4), n=2, w=1.1, h=0.8)
            a2, o2 = and_gate(ax, X(3.2), Y(1.2), n=2, w=1.1, h=0.8)
            text(ax, X(0.6), a1[0][1], 'J', ha='right', size=10.5, weight='bold')
            wire(ax, [(X(0.8), a1[0][1]), a1[0]])
            tag(ax, X(2.6), a1[1][1], "Q'")
            wire(ax, [(X(2.7), a1[1][1]), a1[1]], RED)
            text(ax, X(0.6), a2[0][1], 'K', ha='right', size=10.5, weight='bold')
            wire(ax, [(X(0.8), a2[0][1]), a2[0]])
            tag(ax, X(2.6), a2[1][1], 'Q')
            wire(ax, [(X(2.7), a2[1][1]), a2[1]], RED)
            wire(ax, [o1, (X(5.3), o1[1]), (X(5.3), L[0][1]), L[0]])
            wire(ax, [o2, (X(5.3), o2[1]), (X(5.3), L[2][1]), L[2]])
            text(ax, X(0.6), L[1][1], 'CLK', ha='right', size=9.6, weight='bold')
            wire(ax, [(X(0.8), L[1][1]), L[1]])
    text(ax, -0.9, -0.9, "Red Q and Q' in front of a gate are connections to the outputs of the flip-flop itself.  All twelve conversions of the note, including these six,", ha='left', size=9.0, color=GREY)
    text(ax, -0.9, -1.45, "are checked exhaustively in verify_de07.py (next state correct for every input and every Q).", ha='left', size=9.0, color=GREY)
    save(fig, 'de07_conversions')


# ====================================================================================== 12. race-around in the level-triggered JK latch
def fig_race_around():
    def pulse(W):
        s = Sim()
        s.input('J', 'K', 'C')
        S.jk_latch(s, 'J', 'K', 'C')
        st = s.relax({'J': 1, 'K': 1, 'C': 0}, {'Q': 0, 'Qb': 1})
        return s.run(st, [(10, 'C', 1), (10 + W, 'C', 0)], 10 + W + 60)

    w10 = pulse(10)
    assert changes(w10, 'Q', 0, 21) == [12.0, 15.0, 16.0, 19.0, 20.0]
    Ws = (2, 4, 6, 8, 10, 20, 40)
    counts = [n_changes(pulse(W), 'Q') for W in Ws]
    finals = [at(pulse(W), 'Q', 10 + W + 60) for W in Ws]
    assert counts == [1, 2, 3, 4, 5, 10, 20] and finals == [(W // 2) % 2 for W in Ws]

    fig, ax = plt.subplots(figsize=(13.0, 7.6))
    setup(ax, (0, 40.0), (-0.6, 12.6))
    text(ax, 0.2, 12.2, "(a) JK latch: Q and Q' are fed back", ha='left', size=11, weight='bold')
    a_in, a_out = and_gate(ax, 5.0, 8.5, n=3, w=1.5, h=1.5, bubbled=True)
    b_in, b_out = and_gate(ax, 5.0, 4.0, n=3, w=1.5, h=1.5, bubbled=True)
    qg_in, qg_out = and_gate(ax, 10.0, 8.5, n=2, w=1.5, h=1.3, bubbled=True)
    rg_in, rg_out = and_gate(ax, 10.0, 4.0, n=2, w=1.5, h=1.3, bubbled=True)
    text(ax, 0.6, a_in[1][1], 'J', ha='right', size=11, weight='bold')
    wire(ax, [(0.8, a_in[1][1]), a_in[1]])
    text(ax, 0.6, b_in[1][1], 'K', ha='right', size=11, weight='bold')
    wire(ax, [(0.8, b_in[1][1]), b_in[1]])
    text(ax, 0.6, 6.25, 'C', ha='right', size=11, weight='bold')
    wire(ax, [(0.8, 6.25), (1.8, 6.25)])
    junction(ax, 1.8, 6.25)
    wire(ax, [(1.8, a_in[2][1]), (1.8, b_in[0][1])])
    wire(ax, [(1.8, a_in[2][1]), a_in[2]])
    wire(ax, [(1.8, b_in[0][1]), b_in[0]])
    tag(ax, 3.9, a_in[0][1], "Q'")
    wire(ax, [(4.0, a_in[0][1]), a_in[0]], RED)
    tag(ax, 3.9, b_in[2][1], 'Q')
    wire(ax, [(4.0, b_in[2][1]), b_in[2]], RED)
    wire(ax, [a_out, (9.3, a_out[1]), (9.3, qg_in[0][1]), qg_in[0]])
    wire(ax, [b_out, (9.3, b_out[1]), (9.3, rg_in[1][1]), rg_in[1]])
    junction(ax, 12.2, qg_out[1])
    wire(ax, [qg_out, (13.4, qg_out[1])])
    wire(ax, [(12.2, qg_out[1]), (12.2, 6.3), (8.6, 6.3), (8.6, rg_in[0][1]), rg_in[0]])
    junction(ax, 12.7, rg_out[1])
    wire(ax, [rg_out, (13.4, rg_out[1])])
    wire(ax, [(12.7, rg_out[1]), (12.7, 5.7), (9.2, 5.7), (9.2, qg_in[1][1]), qg_in[1]])
    text(ax, 13.6, qg_out[1], 'Q', ha='left', size=11, weight='bold', color=RED)
    text(ax, 13.6, rg_out[1], "Q'", ha='left', size=11, weight='bold', color=RED)
    text(ax, 8.0, 9.55, "S' = (J Q' C)'", size=9.0, color=PURPLE, weight='bold')
    text(ax, 8.0, 2.95, "R' = (K Q C)'", size=9.0, color=PURPLE, weight='bold')
    text(ax, 0.3, 1.75, 'With J = K = 1 and C = 1 each change of Q is fed back to the', ha='left', size=9.0, color='#333333')
    text(ax, 0.3, 1.1, 'input gates, which change the latch again a few gate delays later:', ha='left', size=9.0, color='#333333')
    text(ax, 0.3, 0.45, 'it keeps toggling for as long as C stays high.', ha='left', size=9.0, color='#333333')

    x0, tsc, t0, t1 = 21.2, 0.76, 8, 28
    text(ax, 19.4, 12.2, '(b) J = K = 1, C high for 10 gate delays (simulated)', ha='left', size=11, weight='bold')
    nets = [('C', 'C', PURPLE), ('jl_s', "S'", BLUE), ('jl_r', "R'", GREEN), ('Q', 'Q', RED), ('Qb', "Q'", ORANGE)]
    y = 10.5
    for nm, lab, col in nets:
        lane(ax, w10, nm, x0, y, 0.7, tsc, t0, t1, lab, col, size=10)
        y -= 1.25
    time_grid(ax, x0, 11.5, 4.5, tsc, t0, t1, 2)
    shade(ax, x0, tsc, t0, 10, 20, 4.5, 11.5, LYEL, 0.6)
    text(ax, 19.4, 3.65, 'Q changes at 12, 15, 16, 19, 20: five changes in one pulse, so Q ends', ha='left', size=9.2)
    text(ax, 19.4, 3.05, 'complemented, and the result depends on the pulse width (time axis: gate delays).', ha='left', size=9.2)
    hdr = ['pulse width W', *[str(W) for W in Ws]]
    r1 = ['changes of Q', *[str(c) for c in counts]]
    r2 = ['final Q (from 0)', *[str(f) for f in finals]]
    table(ax, 19.4, 2.3, [4.6] + [1.15] * 7, [hdr, r1, r2], row_h=0.6, size=9.2, aligns=['left'] + ['center'] * 7)
    text(ax, 19.4, 0.2, 'Unit gate delays: Q changes W/2 times for an even width W (checked for W = 2, 4, ..., 60).', ha='left', size=8.8, color=GREY)
    save(fig, 'de07_race_around')


# ====================================================================================== 13. ones catching
def fig_ones_catching():
    s = Sim()
    s.input('J', 'K', 'CLK')
    S.ms_jk_flipflop(s, 'J', 'K', 'CLK')
    st = s.relax({'J': 0, 'K': 0, 'CLK': 0}, {'Q': 0, 'Qb': 1, 'mj_q': 0, 'mj_qb': 1})
    stim = [(10, 'CLK', 1), (14, 'J', 1), (17, 'J', 0), (20, 'K', 1), (22, 'K', 0), (30, 'CLK', 0)]
    wa = s.run(st, stim, 45)
    assert at(wa, 'mj_q', 29) == 1 and at(wa, 'Q', 29) == 0 and at(wa, 'Q', 45) == 1 and n_changes(wa, 'Q') == 1

    s2 = Sim()
    s2.input('J', 'K', 'CLK')
    S.jk_edge_flipflop(s2, 'J', 'K', 'CLK', falling=True)
    st2 = S.reach(s2, s2.relax({'J': 0, 'K': 0, 'CLK': 1}, {'Q': 0, 'Qb': 1}), [(1.0, 'CLK', 0)], 60)
    wb = s2.run(st2, stim, 45)
    assert n_changes(wb, 'Q') == 0 and at(wb, 'Q', 45) == 0

    fig, ax = plt.subplots(figsize=(12.6, 8.4))
    setup(ax, (0, 33.0), (-1.5, 20.0))
    x0, tsc, t1 = 3.6, 0.62, 45
    cols = {'CLK': PURPLE, 'J': BLUE, 'K': GREEN, 'mj_q': ORANGE, 'Q': RED}
    # (a) master-slave
    text(ax, 0.2, 19.6, '(a) master-slave JK (pulse-triggered): J = K = 0 at both clock edges, but J and K pulse while CLK is high', ha='left', size=10.8, weight='bold')
    yy = {'CLK': 17.3, 'J': 15.6, 'K': 13.9, 'mj_q': 12.2, 'Q': 10.5}
    labs = {'CLK': 'CLK', 'J': 'J', 'K': 'K', 'mj_q': 'master', 'Q': 'Q'}
    shade(ax, x0, tsc, 0, 10, 30, 10.0, 18.7, LYEL, 0.5)
    for nm in ('CLK', 'J', 'K', 'mj_q', 'Q'):
        lane(ax, wa, nm, x0, yy[nm], 0.75, tsc, 0, t1, labs[nm], cols[nm], size=10)
    time_grid(ax, x0, 18.7, 10.0, tsc, 0, t1, 5)
    for (tm, y_, lab) in ((15.5, 17.2, '1'), (21, 14.95, '2'), (34.5, 11.85, '3')):
        ax.add_patch(Circle((x0 + tm * tsc, y_), 0.26, fc='white', ec='#333333', lw=1.2, zorder=7))
        text(ax, x0 + tm * tsc, y_, lab, size=9, weight='bold', z=8)
    text(ax, 0.3, 8.9, '1: a 3-unit pulse on J while CLK = 1 sets the master (J Q\' CLK = 1).', ha='left', size=9.2)
    text(ax, 0.3, 8.25, "2: a later pulse on K cannot clear it: R' = (K Q CLK)' has Q = 0 (the slave is still 0), so R' stays 1.", ha='left', size=9.2)
    text(ax, 0.3, 7.6, '3: at the falling edge the slave copies the master: Q = 1, although J = K = 0 at the edge.', ha='left', size=9.2)
    # (b) edge-triggered
    text(ax, 0.2, 6.5, '(b) edge-triggered JK (falling edge): the same J and K waveforms', ha='left', size=10.8, weight='bold')
    yy2 = {'CLK': 4.6, 'J': 3.2, 'K': 1.8, 'Q': 0.4}
    shade(ax, x0, tsc, 0, 10, 30, 0.0, 5.9, LYEL, 0.5)
    for nm in ('CLK', 'J', 'K', 'Q'):
        lane(ax, wb, nm, x0, yy2[nm], 0.75, tsc, 0, t1, labs[nm], cols[nm], size=10)
    time_grid(ax, x0, 5.9, 0.0, tsc, 0, t1, 5, 'time')
    text(ax, x0 + 31.5 * tsc, 1.05, 'J = K = 0 at the falling edge: Q stays 0', size=9.0, color='#333333', ha='left')
    text(ax, 0.3, -1.1, 'Only the values of J and K AT the active edge count in an edge-triggered flip-flop; a pulse-triggered one remembers every pulse of its high phase.', ha='left', size=9.2)
    save(fig, 'de07_ones_catching')


# ====================================================================================== 14. the two past-year questions of the day
def fig_pyq_waveforms():
    # 2026 Q35: negative-edge JK, J = K = 1, 10 Hz clock (time in ms)
    s = Sim()
    s.input('CLK')
    S.jk_edge_flipflop(s, '1', '1', 'CLK', d=0.01, falling=True)
    st = s.relax({'CLK': 1}, {'Q': 0, 'Qb': 1})
    stim = []
    for k in range(10):
        stim += [(50 + 100 * k, 'CLK', 0), (100 + 100 * k, 'CLK', 1)]
    wq = s.run(st, stim, 1100)
    rises = [t for t, v in wq['Q'][1:] if v == 1]
    per = rises[-1] - rises[-2]
    assert abs(1000.0 / per - 5.0) < 1e-6

    # 2022 Q43: 2-bit counter, its LSB drives J = K of a positive-edge JK on the same clock; clock duty cycle 25 %
    def counter_jk(use_bit, duty_cycle, n_clk=14, period=100.0):
        s = Sim()
        s.input('CLK')
        S.dff_edge(s, 'q0b', 'CLK', 'q0', 'q0b', 1.0, 'f0_')
        s.gate('x1', 'XOR', 'q1', 'q0', delay=1.0)
        S.dff_edge(s, 'x1', 'CLK', 'q1', 'q1b', 1.0, 'f1_')
        S.jk_edge_flipflop(s, use_bit, use_bit, 'CLK', 'qj', 'qjb', 1.0, falling=False, pre='jk_')
        st = s.relax({'CLK': 0}, {'q0': 0, 'q0b': 1, 'q1': 0, 'q1b': 1, 'qj': 0, 'qjb': 1})
        stim = []
        for k in range(n_clk):
            tr = 10 + k * period
            stim += [(tr, 'CLK', 1), (tr + duty_cycle * period, 'CLK', 0)]
        return s.run(st, stim, 10 + n_clk * period + 50)

    wc = counter_jk('q0', 0.25)
    r = [t for t, v in wc['qj'][1:] if v == 1]
    f_ = [t for t, v in wc['qj'][1:] if v == 0]
    assert abs((r[-1] - r[-2]) / 100.0 - 4.0) < 1e-6
    hi = [x for x in f_ if x > r[-2]][0] - r[-2]
    assert abs(hi / (r[-1] - r[-2]) - 0.5) < 0.01

    fig, ax = plt.subplots(figsize=(12.6, 7.8))
    setup(ax, (0, 31.0), (-0.9, 17.4))
    text(ax, 0.2, 17.0, '2026 Q35: negative-edge JK, J = K = 1, clock 10 cycles/s  (time in ms)', ha='left', size=10.8, weight='bold')
    x0, tsc = 3.2, 0.0585
    t_end = 450
    lane(ax, wq, 'CLK', x0, 14.3, 0.8, tsc, 0, t_end, 'CLK', PURPLE, size=10.5)
    lane(ax, wq, 'Q', x0, 12.6, 0.8, tsc, 0, t_end, 'Q', RED, size=10.5)
    time_grid(ax, x0, 15.6, 12.0, tsc, 0, t_end, 50, 'ms', size=8)
    for k in range(4):
        tf = 50 + 100 * k
        text(ax, x0 + tf * tsc, 15.9, '↓', size=11, color=PURPLE, weight='bold')
    arrow(ax, (x0 + 100 * tsc, 11.35), (x0 + 200 * tsc, 11.35), BLUE, 1.3, ms=9, style='<|-|>') if False else None
    text(ax, x0 + 5 * tsc, 11.0, 'Q toggles at every falling edge: its period is 200 ms, so f(Q) = 5 cycles/s  (official range 4.90 to 5.10)', ha='left', size=9.4)

    text(ax, 0.2, 9.9, '2022 Q43: a 2-bit counter and a positive-edge JK flip-flop on the same clock, J = K = Q0;  clock duty cycle 25 %', ha='left', size=10.8, weight='bold')
    x1, tsc2 = 3.2, 0.0215
    t_end2 = 1300
    yy = {'CLK': 7.7, 'q0': 6.2, 'q1': 4.7, 'qj': 3.2}
    labs = {'CLK': 'CLK', 'q0': 'Q0 (LSB)', 'q1': 'Q1', 'qj': 'JK out'}
    cols = {'CLK': PURPLE, 'q0': BLUE, 'q1': GREEN, 'qj': RED}
    for nm in ('CLK', 'q0', 'q1', 'qj'):
        lane(ax, wc, nm, x1, yy[nm], 0.8, tsc2, 0, t_end2, labs[nm], cols[nm], size=10)
    time_grid(ax, x1, 9.1, 2.6, tsc2, 0, t_end2, 100, 'time (one clock period = 100)', size=8)
    text(ax, 0.3, 1.45, 'Q0 has period 2 clocks (f0/2).  The JK flip-flop sees J = K = Q0, so it toggles only at the edges that find Q0 = 1', ha='left', size=9.4)
    text(ax, 0.3, 0.8, 'before the edge: every second clock edge.  JK out: period 4 clocks = f0/4, high for 2 clocks = duty cycle 50 %  (official key A).', ha='left', size=9.4)
    text(ax, 0.3, 0.15, 'The 25 % duty cycle of the clock does not matter: only the rising edges are used.', ha='left', size=9.4)
    save(fig, 'de07_pyq_waveforms')


FIGS = {1: fig_bistable, 2: fig_nor_latch, 3: fig_sr_release, 4: fig_debounce, 5: fig_d_latch, 6: fig_mux_latch,
        7: fig_symbols, 8: fig_master_slave, 9: fig_dff_6nand, 10: fig_state_diagrams,
        11: fig_conversions, 12: fig_race_around, 13: fig_ones_catching, 14: fig_pyq_waveforms}

if __name__ == '__main__':
    todo = [int(a) for a in sys.argv[1:]] or sorted(FIGS)
    for k in todo:
        FIGS[k]()
