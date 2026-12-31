"""Regenerates every Day 10 figure in ../figures (prefix de10_).   Needs: matplotlib numpy pillow, and pdftoppm (poppler) for the two past-paper crops.
Usage:  python3 make_figures_de10.py            (all figures)      python3 make_figures_de10.py 3 7      (only figures 3 and 7)
Every machine, every table and every waveform that is drawn comes from de10_lib.py (the machines and the gate-level simulator that verify_de10.py uses),
and each figure function asserts the numbers it prints.  Figures 16 and 17 crop the two past-year questions out of ../../../02_Previous_Year_Papers.
"""
import itertools
import math
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
sys.path.insert(0, HERE)

import matplotlib                                                     # noqa: E402

matplotlib.use('Agg')
import matplotlib.pyplot as plt                                       # noqa: E402
from matplotlib.patches import Circle, FancyArrowPatch, Polygon, Rectangle   # noqa: E402

import fig_helpers                                                    # noqa: E402,F401  (sets the shared matplotlib style)
from de07_lib import jk_next, d_next, t_next                          # noqa: E402
from de09_lib import val, word                                              # noqa: E402
from de10_lib import (Machine, detector_mealy, detector_moore, mealy_to_moore, minimise_machine, distinguishable_pairs, classes_from_pairs, encodings,   # noqa: E402
                      canonical, design_d, detector_circuits, pulses, min_bits, equivalent, eval_design, one_hot)
from digital_lib import eval_cover, literals                          # noqa: E402
from fsm_draw import (Diagram, INK, BLUE, RED, GREEN, ORANGE, PURPLE, GREY, LBLUE, LRED, LGREEN, LYEL, LGREY, LPURP,   # noqa: E402
                      text, line, arrowhead, setup, box, table, lane, v_at, flipflop, draw_machine)

OUT = os.path.join(HERE, '..', 'figures')
PAPERS = os.path.join(HERE, '..', '..', '..', '02_Previous_Year_Papers')
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({'axes.grid': False})
FIGS = {}


def fig(n):
    def deco(f):
        FIGS[n] = f
        return f
    return deco


def save(fig_, name):
    fig_.savefig(os.path.join(OUT, name + '.png'), dpi=140, bbox_inches='tight', facecolor='white')
    plt.close(fig_)
    print('wrote', name)


def Q(s, i):
    return (s >> i) & 1


def fmt(cover, names):
    """sum of products with a space between the literals (as in the note)"""
    terms = [' '.join(nm + ("'" if ch == '0' else '') for ch, nm in zip(imp, names) if ch != '-') or '1' for imp in cover]
    return ' + '.join(sorted(terms)) if terms else '0'


def b2l(s):
    return [int(c) for c in s]


def s2b(zs):
    return ''.join(str(int(z)) for z in zs)


# ====================================================================================== 1. Mealy and Moore: the block diagrams
@fig(1)
def fig_blocks():
    fig_, axes = plt.subplots(1, 2, figsize=(14.6, 4.6))
    for ax, kind in zip(axes, ('moore', 'mealy')):
        setup(ax, (-0.3, 11.9), (-0.8, 6.2))
        text(ax, 5.8, 5.95, 'Moore machine:  Z = f(state)' if kind == 'moore' else 'Mealy machine:  Z = f(state, X)', size=13, weight='bold')
        box(ax, 1.6, 2.1, 2.5, 1.8, 'next-state\nlogic  δ', fc=LBLUE, size=10.5)
        box(ax, 5.3, 2.1, 1.9, 1.8, 'state\nflip-flops', fc=LYEL, size=10.5)
        box(ax, 8.5, 2.1, 2.3, 1.8, 'output\nlogic  f', fc=LGREEN, size=10.5)
        line(ax, [(0.3, 3.0), (1.6, 3.0)])
        arrowhead(ax, (1.2, 3.0), (1.6, 3.0), ms=10)
        text(ax, 0.2, 3.0, 'X', ha='right', size=12, weight='bold')
        line(ax, [(4.1, 3.0), (5.3, 3.0)])
        arrowhead(ax, (4.9, 3.0), (5.3, 3.0), ms=10)
        text(ax, 4.7, 3.3, 'D', size=10, color=BLUE)
        line(ax, [(7.2, 3.0), (8.5, 3.0)])
        arrowhead(ax, (8.1, 3.0), (8.5, 3.0), ms=10)
        text(ax, 7.85, 3.3, 'Q', size=10, color=BLUE)
        line(ax, [(7.75, 3.0), (7.75, 1.0), (1.1, 1.0), (1.1, 2.5), (1.6, 2.5)])
        arrowhead(ax, (1.2, 2.5), (1.6, 2.5), ms=10)
        text(ax, 4.4, 0.7, 'present state (fed back)', size=9.5, color=GREY)
        ax.plot([7.75], [3.0], 'o', color=INK, ms=4, zorder=6)
        line(ax, [(10.8, 3.0), (11.7, 3.0)])
        arrowhead(ax, (11.3, 3.0), (11.7, 3.0), ms=10)
        text(ax, 11.75, 3.0, 'Z', ha='left', size=12, weight='bold')
        line(ax, [(6.25, 1.5), (6.25, 2.1)])
        arrowhead(ax, (6.25, 1.8), (6.25, 2.1), ms=10)
        text(ax, 6.25, 1.25, 'CLK', size=10, weight='bold')
        ax.add_patch(Polygon([(6.05, 2.1), (6.25, 2.4), (6.45, 2.1)], closed=True, fc='white', ec=INK, lw=1.2, zorder=4))
        if kind == 'mealy':
            line(ax, [(0.85, 3.0), (0.85, 4.9), (9.65, 4.9), (9.65, 3.9)], color=RED, lw=1.8)
            arrowhead(ax, (9.65, 4.3), (9.65, 3.9), color=RED, ms=10)
            ax.plot([0.85], [3.0], 'o', color=RED, ms=4, zorder=6)
            text(ax, 5.2, 5.2, 'X also reaches the output logic', size=9.5, color=RED)
            text(ax, 5.8, -0.45, 'Z can change in the middle of a cycle when X changes', size=10, color=RED, style='italic')
        else:
            text(ax, 5.8, -0.45, 'Z changes only after a clock edge (the state changes)', size=10, color=BLUE, style='italic')
    fig_.suptitle('Figure 1.  In cycle t the state is s_t and the input x_t;  Mealy output f(s_t, x_t),  Moore output f(s_t);  the next state d(s_t, x_t) is loaded at the clock edge',
                  fontsize=10.5, y=0.0, color=GREY)
    save(fig_, 'de10_mealy_moore_blocks')


# ====================================================================================== 2. the edge detector: one behaviour, two machines
@fig(2)
def fig_edge_waves():
    edge = Machine('mealy', [0, 1], 2, {(s, x): x for s in (0, 1) for x in (0, 1)}, {(s, x): s ^ x for s in (0, 1) for x in (0, 1)}, 0, 'edge')
    emo = mealy_to_moore(edge)
    x = b2l('0110100')
    zm, sm = edge.run(x)
    zo, so = emo.outputs_with_final(x)
    assert s2b(zm) == '0101110' and s2b(zo) == '00101110' and zo[1:] == zm
    fig_, ax = plt.subplots(figsize=(12.6, 6.8))
    setup(ax, (-2.6, 9.4), (-0.8, 8.9))
    text(ax, 3.4, 8.6, 'The edge detector: the same behaviour as a Mealy machine (2 states) and as a Moore machine (4 states)', size=12.5, weight='bold')
    n = 8
    W = 1.0
    rows = [('clock', 7.0), ('input X', 5.9), ('Mealy state\n(previous X)', 4.8), ('Mealy Z\n= state xor X', 3.7), ('Moore state\n(prev X, Z)', 2.1), ('Moore Z', 1.0)]
    for lab, yy in rows:
        text(ax, -0.2, yy + 0.3, lab, ha='right', size=10, weight='bold', color=INK)
    for k in range(n + 1):
        line(ax, [(k * W, 0.7), (k * W, 7.6)], '#cccccc', 0.8, 1, ls=':')
    for k in range(n):
        text(ax, k * W + 0.5, 7.85, f't = {k}', size=9, color=GREY)

    def bits_lane(y0, vals, color, hatch_last=False):
        pts = []
        for k, v in enumerate(vals):
            pts += [(k * W, y0 + 0.6 * v), ((k + 1) * W, y0 + 0.6 * v)]
        xs, ys = zip(*pts)
        ax.plot(xs, ys, color=color, lw=2.2, zorder=4, solid_joinstyle='miter')
        for k in range(1, len(vals)):
            if vals[k] != vals[k - 1]:
                line(ax, [(k * W, y0), (k * W, y0 + 0.6)], color, 2.2, 4)
        for k, v in enumerate(vals):
            if not (hatch_last and k == len(vals) - 1):
                text(ax, k * W + 0.5, y0 + 0.3, str(v), size=9, color=color, z=9)

    clk = []
    for k in range(n):
        clk += [(k * W, 1), (k * W + 0.5, 0), ((k + 1) * W, 0)]
    xs, ys = zip(*[(a, 7.0 + 0.6 * b) for a, b in clk])
    ax.plot(xs, ys, color=INK, lw=2.0, zorder=4, drawstyle='steps-post')
    xin = x + [0]
    bits_lane(5.9, xin, BLUE, hatch_last=True)
    ax.add_patch(Rectangle((7 * W, 5.9), W, 0.6, fc='none', ec=GREY, hatch='///', lw=0, zorder=2))
    text(ax, 7.5, 6.8, "(not used)", size=8, color=GREY)
    for k, s_ in enumerate(sm[:n]):
        box(ax, k * W + 0.06, 4.82, W - 0.12, 0.56, str(s_), fc=LYEL, ec='#999999', size=10, lw=0.8)
    bits_lane(3.7, list(zm) + [0], RED, hatch_last=True)
    ax.add_patch(Rectangle((7 * W, 3.7), W, 0.6, fc='none', ec=GREY, hatch='///', lw=0, zorder=2))
    for k, st in enumerate(so[:n]):
        box(ax, k * W + 0.06, 2.12, W - 0.12, 0.56, f'{st[0]},{st[1]}', fc=LGREEN, ec='#999999', size=9.2, lw=0.8)
    bits_lane(1.0, list(zo), GREEN)
    for k in range(n - 1):                                           # the Moore output is the Mealy output one cycle later
        if zm[k]:
            arrowhead(ax, (k * W + 0.5, 3.62), (k * W + 1.5, 1.7), color=PURPLE, lw=1.3, ms=9)
    text(ax, 8.0, 3.0, 'each 1 of the Mealy Z\nreappears one cycle later\nin the Moore Z', ha='left', size=9.5, color=PURPLE, style='italic')
    text(ax, 3.4, -0.45, 'The Mealy output is seen in the cycle of the change; the Moore output (a function of the state only) one cycle later.   Input 0 1 1 0 1 0 0.',
         size=9.6, color=GREY)
    save(fig_, 'de10_edge_waveforms')


# ====================================================================================== 3. a pattern 10 (falling edge) detector, Mealy and Moore
@fig(3)
def fig_pattern10():
    m = detector_mealy('10', True)
    mo = detector_moore('10', True)
    fig_, axes = plt.subplots(1, 2, figsize=(13.2, 3.9), gridspec_kw=dict(width_ratios=[1, 1.3]))
    ax = axes[0]
    setup(ax, (-1.3, 5.6), (-2.1, 2.9), '(a) Mealy: 2 states, the 1 sits on an arrow')
    d = Diagram(ax, 0.55)
    d.state('S0', 0.6, 0.5, 'S0', sub='nothing', size=11)
    d.state('S1', 3.8, 0.5, 'S1', sub='seen 1', size=11)
    d.start('S0', 'left', 0.55)
    d.loop('S0', '0/0', 90)
    d.loop('S1', '1/0', 90)
    d.arrow('S0', 'S1', '1/0', rad=-0.3, label_off=0.25)
    d.arrow('S1', 'S0', '0/1', rad=-0.3, color=RED, weight='bold', label_off=0.25)
    assert [(m.delta[(s, x)], m.out[(s, x)]) for s in (0, 1) for x in (0, 1)] == [(0, 0), (1, 0), (0, 1), (1, 0)]
    text(ax, 2.2, -1.8, 'arrow label  input / output', size=9.2, color=GREY)
    ax = axes[1]
    setup(ax, (-1.3, 8.4), (-2.6, 2.9), '(b) Moore: 3 states, the 1 sits in a state')
    d = Diagram(ax, 0.62)
    d.state('S0', 0.6, 0.5, 'S0', sub='Z = 0', size=11)
    d.state('S1', 3.7, 0.5, 'S1', sub='Z = 0', size=11)
    d.state('S2', 6.8, 0.5, 'S2', sub='Z = 1', size=11, fc=LRED, ec=RED)
    d.start('S0', 'left', 0.55)
    d.loop('S0', '0', 90)
    d.loop('S1', '1', 90)
    d.arrow('S0', 'S1', '1', rad=-0.25, label_off=0.22)
    d.arrow('S1', 'S2', '0', rad=-0.25, label_off=0.22)
    d.arrow('S2', 'S1', '1', rad=-0.25, label_off=0.22)
    d.arrow('S2', 'S0', '0', rad=-0.42, label_off=0.25)
    assert len(mo.states) == 3 and mo.out == {0: 0, 1: 0, 2: 1}
    text(ax, 3.7, -2.3, 'arrow label  input   (the output belongs to the state)', size=9.2, color=GREY)
    fig_.suptitle('Figure 3.  The detector of the pattern 1 0 (a falling edge) in the two models', fontsize=11.5, y=1.0, fontweight='bold')
    save(fig_, 'de10_pattern10')


# ====================================================================================== 4. flip-flops are small state machines
@fig(4)
def fig_flipflops():
    def arcs(nxt, n_in, a, b):
        return [x for x in range(n_in) if nxt(x, a) == b]
    dd = lambda x, q: d_next(x, q)                       # noqa: E731
    tt = lambda x, q: t_next(x, q)                       # noqa: E731
    jj = lambda x, q: jk_next(x >> 1, x & 1, q)          # noqa: E731
    assert [arcs(dd, 2, 0, 0), arcs(dd, 2, 0, 1), arcs(dd, 2, 1, 1), arcs(dd, 2, 1, 0)] == [[0], [1], [1], [0]]
    assert [arcs(tt, 2, 0, 0), arcs(tt, 2, 0, 1), arcs(tt, 2, 1, 1), arcs(tt, 2, 1, 0)] == [[0], [1], [0], [1]]
    assert [arcs(jj, 4, 0, 0), arcs(jj, 4, 0, 1), arcs(jj, 4, 1, 1), arcs(jj, 4, 1, 0)] == [[0, 1], [2, 3], [0, 2], [1, 3]]
    fig_, axes = plt.subplots(1, 3, figsize=(14.6, 3.4), gridspec_kw=dict(width_ratios=[1, 1, 1.15]))
    specs = [('D flip-flop:  Q+ = D', ['D = 0', 'D = 1', 'D = 1', 'D = 0'], 'the arrow label is the new state itself'),
             ('T flip-flop:  Q+ = T xor Q', ['T = 0', 'T = 1', 'T = 0', 'T = 1'], 'T = 1 swaps, T = 0 holds'),
             ('JK flip-flop:  Q+ = J Q\' + K\' Q', ['J = 0\n(JK = 00, 01)', 'J = 1\n(JK = 10, 11)', 'K = 0\n(JK = 00, 10)', 'K = 1\n(JK = 01, 11)'], 'a state tests only one of the inputs')]
    for k, (ax, (title, labs, note)) in enumerate(zip(axes, specs)):
        dx = 5.0 if k == 2 else 4.0
        setup(ax, (-1.9, dx + 2.3), (-2.0, 3.2), title, 11.5)
        d = Diagram(ax, 0.55)
        d.state('0', 0.4, 0.4, 'Q = 0', size=10.5)
        d.state('1', 0.4 + dx, 0.4, 'Q = 1', size=10.5)
        d.loop('0', labs[0], 90, size=9, label_gap=0.3 if k == 2 else 0.16)
        d.loop('1', labs[2], 90, size=9, label_gap=0.3 if k == 2 else 0.16)
        d.arrow('0', '1', labs[1], rad=-0.3, label_off=0.45 if k == 2 else 0.38, size=9)
        d.arrow('1', '0', labs[3], rad=-0.3, label_off=0.45 if k == 2 else 0.38, size=9)
        text(ax, 0.4 + dx / 2, -1.8, note, size=9.2, color=GREY)
    fig_.suptitle('Figure 4.  A flip-flop is a 2-state machine whose output is its state (the arrows show the inputs that cause each move)', fontsize=11, y=1.01, fontweight='bold')
    save(fig_, 'de10_flipflop_diagrams')


# ====================================================================================== 5. two circuits analysed (examples A and B of section 4)
def jkbox(ax, x, y, w=1.5, h=1.7, name=None):
    ax.add_patch(Rectangle((x, y), w, h, fc='#fafafa', ec=INK, lw=1.6, zorder=3))
    j, k, q = (x, y + h * 0.76), (x, y + h * 0.24), (x + w, y + h * 0.76)
    text(ax, x + 0.12, j[1], 'J', ha='left', size=10, weight='bold')
    text(ax, x + 0.12, k[1], 'K', ha='left', size=10, weight='bold')
    text(ax, x + w - 0.12, q[1], 'Q', ha='right', size=10, weight='bold')
    ax.add_patch(Polygon([(x + w / 2 - 0.15, y), (x + w / 2, y + 0.26), (x + w / 2 + 0.15, y)], closed=True, fc='white', ec=INK, lw=1.2, zorder=4))
    if name:
        text(ax, x + w / 2 + 0.15, y + h / 2 + 0.02, name, size=9.5, color=GREY)
    return dict(J=j, K=k, Q=q, CK=(x + w / 2, y))


@fig(5)
def fig_analysis():
    exA = Machine('mealy', range(4), 2, {(s, x): (Q(s, 0) << 1) | x for s in range(4) for x in (0, 1)},
                  {(s, x): Q(s, 1) & (1 - Q(s, 0)) & x for s in range(4) for x in (0, 1)}, 0, 'A')

    def nxtB(s, x):
        q1, q0 = Q(s, 1), Q(s, 0)
        return (jk_next(x & q0, x, q1) << 1) | jk_next(x & (1 - q1), x, q0)
    exB = Machine('moore', range(4), 2, {(s, x): nxtB(s, x) for s in range(4) for x in (0, 1)}, {s: Q(s, 1) for s in range(4)}, 0, 'B')
    assert [(exA.delta[(s, x)], exA.out[(s, x)]) for s in range(4) for x in (0, 1)] == [(0, 0), (1, 0), (2, 0), (3, 0), (0, 0), (1, 1), (2, 0), (3, 0)]
    assert [(exB.delta[(s, 0)], exB.delta[(s, 1)]) for s in range(4)] == [(0, 1), (1, 2), (2, 0), (3, 0)]
    fig_, axes = plt.subplots(2, 2, figsize=(14.2, 9.6), gridspec_kw=dict(height_ratios=[0.8, 1.25]))
    # ---- A: circuit
    ax = axes[0][0]
    setup(ax, (-0.4, 9.6), (-0.2, 4.9), 'Example A: two D flip-flops and an AND gate (Mealy)', 12)
    f0 = flipflop(ax, 2.0, 1.4, 1.4, 1.7, 'D', title='Q0')
    f1 = flipflop(ax, 5.3, 1.4, 1.4, 1.7, 'D', title='Q1')
    text(ax, 0.2, f0['D'][1], 'X', ha='right', size=12, weight='bold')
    line(ax, [(0.3, f0['D'][1]), f0['D']])
    line(ax, [f0['Q'], f1['D']])
    ax.plot([4.1], [f0['Q'][1]], 'o', color=INK, ms=4, zorder=6)
    text(ax, 3.75, f0['Q'][1] + 0.22, 'Q0', size=10, color=BLUE)
    text(ax, 4.75, f0['Q'][1] + 0.3, 'D1 = Q0', size=9.5, color=GREY)
    text(ax, 1.2, f0['D'][1] + 0.3, 'D0 = X', size=9.5, color=GREY)
    for f in (f0, f1):
        line(ax, [(f['CK'][0] - 0.45, f['CK'][1]), f['CK']])
        text(ax, f['CK'][0] - 0.5, f['CK'][1], 'CLK', ha='right', size=8.5, color=GREY)
    line(ax, [f1['Q'], (7.5, f1['Q'][1])])
    text(ax, 7.6, f1['Q'][1], 'Q1', ha='left', size=10, color=BLUE)
    box(ax, 5.2, 0.0, 4.2, 0.8, "Z = Q1 · Q0' · X   (one AND gate)", fc=LGREEN, size=9.8)
    # ---- A: diagram
    ax = axes[1][0]
    setup(ax, (-1.8, 6.2), (-1.5, 5.6), 'its state diagram (arrow label X/Z)', 11.5)
    pos = {0: (0.3, 3.6), 1: (4.0, 3.6), 3: (4.0, 0.3), 2: (0.3, 0.3)}
    draw_machine(ax, exA, pos, names={s: format(s, '02b') for s in range(4)}, r=0.62, hl={(2, 1)}, state_size=11,
                 rads={(0, 1): -0.25, (1, 3): -0.25, (3, 2): -0.25, (2, 0): -0.25, (1, 2): -0.18, (2, 1): -0.18},
                 loops={0: 140, 3: -40}, start=0, start_side='left', label_off={(1, 2): 0.2, (2, 1): 0.2, (0, 1): 0.25, (3, 2): 0.25, (1, 3): 0.25, (2, 0): 0.25},
                 label_t={(1, 2): 0.3, (2, 1): 0.3})
    text(ax, 2.15, -1.1, "Z = 1 only on the arrow 10 -1/1-> 01", size=9.8, color=RED)
    # ---- B: circuit
    ax = axes[0][1]
    setup(ax, (-0.4, 9.6), (-0.2, 4.9), 'Example B: two JK flip-flops, Moore output Z = Q1', 12)
    j1 = jkbox(ax, 5.2, 2.55, name='FF1')
    j0 = jkbox(ax, 5.2, 0.15, name='FF0')
    for p, eq in ((j1['J'], 'J1 = X Q0'), (j1['K'], 'K1 = X'), (j0['J'], "J0 = X Q1'"), (j0['K'], 'K0 = X')):
        line(ax, [(p[0] - 0.7, p[1]), p])
        text(ax, p[0] - 0.8, p[1], eq, ha='right', size=10, color=INK)
    line(ax, [j1['CK'], (j1['CK'][0], j1['CK'][1] - 0.28)])
    text(ax, j1['CK'][0] + 0.15, j1['CK'][1] - 0.42, 'CLK', ha='left', size=8.5, color=GREY)
    line(ax, [j0['CK'], (j0['CK'][0], j0['CK'][1] - 0.0)])
    text(ax, j0['CK'][0] + 0.15, j0['CK'][1] - 0.2, 'CLK', ha='left', size=8.5, color=GREY)
    line(ax, [j1['Q'], (7.8, j1['Q'][1])])
    text(ax, 7.9, j1['Q'][1], 'Q1 = Z', ha='left', size=10.5, color=BLUE, weight='bold')
    line(ax, [j0['Q'], (7.8, j0['Q'][1])])
    text(ax, 7.9, j0['Q'][1], 'Q0', ha='left', size=10.5, color=BLUE)
    # ---- B: diagram
    ax = axes[1][1]
    setup(ax, (-1.8, 9.0), (-3.2, 3.9), 'its state diagram (arrow label X; the output is in the circle)', 11.5)
    posB = {0: (0.4, 1.7), 1: (3.6, 1.7), 2: (6.8, 1.7), 3: (0.4, -1.9)}
    draw_machine(ax, exB, posB, names={s: format(s, '02b') for s in range(4)}, subs={s: f'Z = {Q(s, 1)}' for s in range(4)}, r=0.7, state_size=11,
                 rads={(0, 1): -0.2, (1, 2): -0.2, (2, 0): -0.4}, loops={0: 100, 1: 90, 2: 80, 3: 180},
                 fills={3: ('#f1f1f1', GREY)}, start=0, start_side='left', dashed={3}, label_off={(2, 0): 0.28})
    text(ax, 3.6, -2.9, 'the unused state 11 (dashed): X = 0 holds it, X = 1 sends it to 00', size=9.4, color=GREY)
    fig_.subplots_adjust(hspace=0.12, wspace=0.06)
    save(fig_, 'de10_analysis_examples')


# ====================================================================================== 6. the 101 detector in four versions
@fig(6)
def fig_four_versions():
    versions = [('(a) Mealy, overlapping: 3 states', detector_mealy('101', True), {(2, 1)}),
                ('(b) Mealy, non-overlapping: 3 states', detector_mealy('101', False), set()),
                ('(c) Moore, overlapping: 4 states', detector_moore('101', True), {(3, 0), (3, 1)}),
                ('(d) Moore, non-overlapping: 4 states', detector_moore('101', False), {(3, 0), (3, 1)})]
    assert [len(v[1].states) for v in versions] == [3, 3, 4, 4]
    fig_, axes = plt.subplots(2, 2, figsize=(14.4, 7.2))
    for ax, (title, m, hl) in zip(axes.flat, versions):
        n = len(m.states)
        setup(ax, (-1.4, 11.0), (-3.0, 2.7), title, 11.5)
        sp = 4.1 if n == 3 else 3.0
        pos = {s: (sp * s + 0.4, 0.5) for s in m.states}
        if m.kind == 'mealy':
            rads = {(0, 1): -0.28, (1, 2): -0.28, (2, 1): -0.28, (2, 0): -0.5}
            if m.delta[(2, 1)] == 0:
                rads = {(0, 1): -0.28, (1, 2): -0.28, (2, 0): -0.45}
            sub = {0: 'nothing', 1: 'seen 1', 2: 'seen 10'}
            draw_machine(ax, m, pos, subs=sub, names={s: f'S{s}' for s in m.states}, r=0.62, hl=hl, rads=rads, loops={0: 90, 1: 90}, start=0,
                         label_off={(2, 0): 0.25, (2, 1): 0.25, (1, 2): 0.25, (0, 1): 0.25} if m.delta[(2, 1)] == 1 else {(2, 0): 0.55, (1, 2): 0.25, (0, 1): 0.25})
            if m.delta[(2, 1)] == 1:
                text(ax, 4.6, -2.7, 'red arrow: completes 1 0 1, output 1, next state S1 (the last 1 may start a new match)', size=9.2, color=RED)
            else:
                text(ax, 4.6, -2.7, 'S2 returns to S0 on both inputs: 1/1 completes 1 0 1, then the search restarts from nothing', size=9.2, color=RED)
        else:
            overl = m.delta[(3, 0)] == 2
            rads = {(0, 1): -0.28, (1, 2): -0.28, (2, 3): -0.28, (3, 2): -0.28, (2, 0): -0.3, (3, 1): 0.5}
            if not overl:
                rads[(3, 0)] = -0.45
            sub = {s: f'Z = {m.out[s]}' for s in m.states}
            draw_machine(ax, m, pos, subs=sub, names={s: f'S{s}' for s in m.states}, r=0.62, hl=hl, rads=rads, loops={0: 90, 1: 90}, fills={3: (LRED, RED)}, start=0,
                         label_off={(2, 0): 0.25, (3, 2): 0.25, (2, 3): 0.25, (1, 2): 0.25, (0, 1): 0.25, (3, 1): 0.25, (3, 0): 0.25})
            text(ax, 4.9, -2.7, 'red arrows leave the found state: ' + ('S3 -0-> S2, S3 -1-> S1 (the border state "1")' if overl else 'S3 -0-> S0, S3 -1-> S1 (as from S0)'), size=9.2, color=RED)
    fig_.suptitle('Figure 6.  The detector of 1 0 1 in four versions (arrow label: input/output for Mealy, input for Moore)', fontsize=12, y=0.995, fontweight='bold')
    fig_.subplots_adjust(hspace=0.08, wspace=0.04)
    save(fig_, 'de10_detector_101_four')


# ====================================================================================== 7. the prefix rule: the main path and the fall-back arrows
@fig(7)
def fig_prefix_rule():
    from de10_lib import longest_prefix_suffix, border
    p = '1101'
    m = detector_mealy(p, True)
    rows = []
    for s in range(4):
        pre = p[:s]
        for x in '01':
            string = pre + x
            if string == p:
                nxt = border(p)
                note = f'a match: the next state is the border of {p}, "{p[:border(p)]}"'
            else:
                nxt = longest_prefix_suffix(p, string)
                note = f'longest suffix that is a prefix: "{string[len(string) - nxt:]}"' if nxt else 'no suffix is a prefix: ""'
            assert m.delta[(s, int(x))] == nxt
            rows.append((s, pre, x, string, nxt, note))
    fig_ = plt.figure(figsize=(14.0, 9.4))
    ax = fig_.add_axes([0.02, 0.46, 0.96, 0.52])
    setup(ax, (-1.4, 14.4), (-3.7, 3.6), 'The detector of 1 1 0 1 (overlapping): main path (blue), fall-back arrows (grey), match arrow (red)', 12)
    pos = {s: (3.6 * s + 0.6, 0.4) for s in range(4)}
    main = {(0, 1), (1, 1), (2, 0)}
    draw_machine(ax, m, pos, names={s: f'S{s}' for s in range(4)}, subs={0: '""', 1: '"1"', 2: '"11"', 3: '"110"'}, r=0.7, hl={(3, 1)}, main=main, plain='#666666',
                 rads={(1, 0): -0.75, (3, 0): -0.4, (3, 1): 0.45}, loops={0: 100, 2: 90}, start=0, label_off={(1, 0): 0.25, (3, 0): 0.25, (3, 1): 0.3})
    text(ax, 6.7, -3.35, 'S_i: the last i inputs are the first i bits of the pattern.  Every other arrow goes to the state of the longest suffix that is still a prefix.', size=9.5, color=GREY)
    ax2 = fig_.add_axes([0.07, 0.02, 0.86, 0.40])
    setup(ax2, (0, 15), (0, 4.4))
    tab = [['state', 'input', 'string so far', 'rule', 'next state / output']]
    for s, pre, x, string, nxt, note in rows:
        tab.append([f'S{s}  ("{pre}")', x, f'"{string}"', note, f'S{nxt}' + (' / 1' if string == p else ' / 0')])
    fills = {r: (LRED if rows[r - 1][3] == p else (LBLUE if (rows[r - 1][0], int(rows[r - 1][2])) in main else None)) for r in range(1, 9)}
    table(ax2, 0.2, 4.3, [2.5, 1.2, 2.2, 6.2, 2.4], tab, row_h=0.46, size=9.2, fills=fills, aligns=['left', 'center', 'center', 'left', 'center'])
    save(fig_, 'de10_prefix_rule')


# ====================================================================================== 8. synthesis of the 101 detector: from the table to gates
@fig(8)
def fig_synthesis():
    from gate_draw import and_gate, not_gate, wire, junction
    m = detector_mealy('101', True)
    des = design_d(m, (0, 1, 2), 2)
    names3 = ['Q1', 'Q0', 'X']
    assert [fmt(des['D'][1], names3), fmt(des['D'][0], names3), fmt(des['Z'], names3)] == ["Q0 X'", 'X', 'Q1 X']
    fig_, axes = plt.subplots(1, 2, figsize=(14.6, 6.2), gridspec_kw=dict(width_ratios=[1, 1.15]))
    ax = axes[0]
    setup(ax, (0, 9.4), (-0.6, 8.0), 'steps 1 - 5: the table with codes A = 00, B = 01, C = 10', 11.5)
    rows = [['state', 'Q1 Q0', 'X', 'next Q1+ Q0+', 'Z', 'D1 D0']]
    nm = {0: 'A', 1: 'B', 2: 'C'}
    for s in range(3):
        for x in (0, 1):
            t = m.delta[(s, x)]
            rows.append([nm[s], format(s, '02b'), str(x), format(t, '02b'), str(m.out[(s, x)]), format(t, '02b')])
    rows.append(['unused', '11', 'x', 'd d', 'd', 'd d'])
    table(ax, 0.1, 7.2, [1.25, 1.2, 0.7, 2.1, 0.7, 1.4], rows, row_h=0.55, size=9.5, fills={6: LRED, 7: LGREY}, aligns=['left', 'center', 'center', 'center', 'center', 'center'])
    text(ax, 4.6, 2.35, "D1 = Q0 X'", size=13, weight='bold', color=BLUE)
    text(ax, 4.6, 1.65, 'D0 = X', size=13, weight='bold', color=BLUE)
    text(ax, 4.6, 0.95, 'Z = Q1 X', size=13, weight='bold', color=RED)
    text(ax, 4.6, 0.2, "3 product terms, 5 literals (11 is a don't care)", size=9.2, color=GREY)
    ax = axes[1]
    setup(ax, (0, 10.9), (-1.0, 7.4), 'steps 6 - 7: the circuit', 11.5)
    f0 = flipflop(ax, 6.0, 4.2, 1.4, 1.7, 'D', title='Q0')
    f1 = flipflop(ax, 6.0, 0.6, 1.4, 1.7, 'D', title='Q1')
    xin = f0['D'][1]
    wire(ax, [(0.4, xin), f0['D']])
    text(ax, 0.3, xin, 'X', ha='right', size=12, weight='bold')
    junction(ax, 1.2, xin)
    wire(ax, [(1.2, xin), (1.2, -0.25), (8.0, -0.25)])
    junction(ax, 1.2, 2.9)
    na, nb = not_gate(ax, 1.6, 2.9)
    wire(ax, [(1.2, 2.9), na])
    ins, out = and_gate(ax, 3.7, 2.1, 2, 1.1, 0.9)
    wire(ax, [nb, (2.9, nb[1]), (2.9, ins[1][1]), ins[1]])
    text(ax, 2.7, 3.15, "X'", size=9.5, color=GREY)
    wire(ax, [out, (5.4, out[1]), (5.4, f1['D'][1]), f1['D']])
    wire(ax, [f0['Q'], (8.2, f0['Q'][1]), (8.2, 6.6), (3.3, 6.6), (3.3, ins[0][1]), ins[0]])
    junction(ax, 8.2, f0['Q'][1])
    text(ax, 8.3, f0['Q'][1] + 0.25, 'Q0', ha='left', size=10, color=BLUE)
    for f in (f0, f1):
        wire(ax, [(f['CK'][0] - 0.5, f['CK'][1]), f['CK']])
        text(ax, f['CK'][0] - 0.55, f['CK'][1], 'CLK', ha='right', size=8.5, color=GREY)
    zi, zo = and_gate(ax, 8.6, 0.35, 2, 1.1, 0.9)
    wire(ax, [f1['Q'], (7.9, f1['Q'][1]), (7.9, zi[0][1]), zi[0]])
    junction(ax, 7.9, f1['Q'][1])
    wire(ax, [(8.0, -0.25), (8.0, zi[1][1]), zi[1]])
    text(ax, 7.75, f1['Q'][1] + 0.3, 'Q1', ha='right', size=10, color=BLUE)
    wire(ax, [zo, (10.5, zo[1])])
    text(ax, 10.55, zo[1], 'Z', ha='left', size=12, weight='bold', color=RED)
    fig_.subplots_adjust(wspace=0.04)
    save(fig_, 'de10_synthesis_101')
# ====================================================================================== 9. state reduction of the seven-state machine
@fig(9)
def fig_reduction():
    from de10_lib import all_strings
    L = list('ABCDEFG')
    tbl = {'A': (('C', 0), ('B', 0)), 'B': (('D', 0), ('A', 0)), 'C': (('E', 0), ('B', 0)), 'D': (('F', 0), ('A', 0)),
           'E': (('F', 0), ('G', 0)), 'F': (('E', 0), ('G', 0)), 'G': (('A', 0), ('D', 1))}
    idx = {s: i for i, s in enumerate(L)}
    m = Machine('mealy', range(7), 2, {(idx[s], x): idx[tbl[s][x][0]] for s in L for x in (0, 1)}, {(idx[s], x): tbl[s][x][1] for s in L for x in (0, 1)}, 0, 'seven')
    rounds, mini = minimise_machine(m)
    dist = distinguishable_pairs(m)
    assert len(dist) == 18 and classes_from_pairs(m, dist) == [[0, 1], [2, 3], [4, 5], [6]]
    assert [[''.join(L[i] for i in b) for b in r] for r in rounds] == [['ABCDEF', 'G'], ['ABCD', 'EF', 'G'], ['AB', 'CD', 'EF', 'G']]
    sep = {}
    for (a, b), d in dist.items():
        best = next(xs for ln in range(1, 5) for xs in all_strings(2, ln) if m.run(list(xs), a)[0] != m.run(list(xs), b)[0])
        assert len(best) == d
        sep[(a, b)] = ''.join(map(str, best))
    assert {d: sum(1 for v in dist.values() if v == d) for d in (1, 2, 3)} == {1: 6, 2: 8, 3: 4}
    assert (sep[(0, 6)], sep[(0, 4)], sep[(0, 2)]) == ('1', '11', '011')
    assert [(mini.delta[(s, 0)], mini.out[(s, 0)], mini.delta[(s, 1)], mini.out[(s, 1)]) for s in range(4)] == [(1, 0, 0, 0), (2, 0, 0, 0), (2, 0, 3, 0), (0, 0, 1, 1)]
    cls = {0: LBLUE, 1: LBLUE, 2: LGREEN, 3: LGREEN, 4: LYEL, 5: LYEL, 6: LRED}
    W, H = 14.4, 8.6
    fig_ = plt.figure(figsize=(W, H))

    def axbox(x0, y0, x1, y1, xl, yl_top=None, title=None):
        ax = fig_.add_axes([x0, y0, x1 - x0, y1 - y0])
        wi, hi = (x1 - x0) * W, (y1 - y0) * H
        span = (xl[1] - xl[0]) * hi / wi
        setup(ax, xl, (0, span), title, 11.5)
        return ax, span
    # --- the table
    ax, span = axbox(0.02, 0.62, 0.50, 0.97, (0, 9.4), title='the machine: next state / output Z')
    rows = [['state', 'X = 0', 'X = 1']] + [[s, f'{tbl[s][0][0]} / {tbl[s][0][1]}', f'{tbl[s][1][0]} / {tbl[s][1][1]}'] for s in L]
    table(ax, 1.4, span - 0.6, [1.8, 2.8, 2.8], rows, row_h=0.42, size=9.6, fills={r + 1: cls[r] for r in range(7)}, aligns=['center', 'center', 'center'])
    # --- the implication triangle
    ax, span = axbox(0.02, 0.01, 0.50, 0.59, (0, 9.4), title='implication table: the length of the shortest input that tells a pair apart')
    cw, ch, x0, ytop = 1.2, 0.86, 1.2, span - 1.35
    for j in range(6):
        text(ax, x0 + cw * (j + 0.5), ytop + 0.28, L[j], size=11, weight='bold')
    shade = {1: LYEL, 2: LBLUE, 3: LPURP}
    for i in range(1, 7):
        text(ax, x0 - 0.35, ytop - ch * (i - 0.5), L[i], size=11, weight='bold')
        for j in range(i):
            d = dist.get((j, i))
            fc = shade[d] if d else LGREEN
            ax.add_patch(Rectangle((x0 + cw * j, ytop - ch * i), cw, ch, fc=fc, ec='#777777', lw=0.9, zorder=2))
            if d:
                text(ax, x0 + cw * (j + 0.5), ytop - ch * (i - 0.5) + 0.14, str(d), size=12, weight='bold', z=5)
                text(ax, x0 + cw * (j + 0.5), ytop - ch * (i - 0.5) - 0.22, 'X: ' + ' '.join(sep[(j, i)]), size=7.8, color=GREY, z=5)
            else:
                text(ax, x0 + cw * (j + 0.5), ytop - ch * (i - 0.5), '=', size=15, weight='bold', color=GREEN, z=5)
    lx = x0 + cw * 3.4
    for k_, (fc, lab) in enumerate([(LYEL, 'told apart by 1 input'), (LBLUE, 'by 2 inputs'), (LPURP, 'by 3 inputs'), (LGREEN, 'equivalent (AB, CD, EF)')]):
        ax.add_patch(Rectangle((lx, ytop - 0.45 - k_ * 0.42), 0.32, 0.28, fc=fc, ec='#777777', lw=0.9))
        text(ax, lx + 0.45, ytop - 0.31 - k_ * 0.42, lab, ha='left', size=8.8)
    # --- the rounds of Moore's method
    ax, span = axbox(0.52, 0.66, 1.0, 0.97, (0, 10.2), title="Moore's method: split the blocks until nothing changes")
    names = ['round 0 (outputs)', 'round 1', 'round 2', 'round 3']
    for r_ in range(4):
        part = rounds[min(r_, 2)]
        y = span - 1.0 - r_ * 0.78
        text(ax, 0.2, y, names[r_], ha='left', size=9.6, weight='bold' if r_ < 3 else 'normal', color=INK if r_ < 3 else GREY)
        x = 3.0
        for b in part:
            w = 0.55 * len(b) + 0.15
            ax.add_patch(Rectangle((x, y - 0.27), w, 0.54, fc=cls[b[0]] if r_ == 2 or r_ == 3 else '#f3f3f3', ec='#555555', lw=1.2, zorder=2))
            text(ax, x + w / 2, y, ''.join(L[i] for i in b), size=10.5, weight='bold', z=5)
            x += w + 0.28
        if r_ == 3:
            text(ax, x + 0.1, y, 'no change: stop, 4 blocks', ha='left', size=9.2, color=GREY)
        if r_ == 0:
            text(ax, x + 0.1, y, 'G is the only state with Z = 1', ha='left', size=9.2, color=GREY)
        if r_ == 1:
            text(ax, x + 0.1, y, 'on X = 1, E and F go to G', ha='left', size=9.2, color=GREY)
        if r_ == 2:
            text(ax, x + 0.1, y, 'on X = 0, C and D go to EF', ha='left', size=9.2, color=GREY)
    # --- the reduced machine
    ax, span = axbox(0.52, 0.02, 0.98, 0.63, (-1.7, 9.3), title='the reduced machine: P = AB, Q = CD, R = EF, S = G')
    pos = {0: (0.3, span - 2.4), 1: (3.8, span - 2.4), 2: (7.3, span - 2.4), 3: (3.8, span - 5.6)}
    names4 = {0: 'P', 1: 'Q', 2: 'R', 3: 'S'}
    subs4 = {0: 'AB', 1: 'CD', 2: 'EF', 3: 'G'}
    fills4 = {0: (LBLUE, INK), 1: (LGREEN, INK), 2: (LYEL, INK), 3: (LRED, INK)}
    draw_machine(ax, mini, pos, names=names4, subs=subs4, fills=fills4, r=0.72, hl={(3, 1)}, rads={(0, 1): -0.3, (1, 0): -0.3}, loops={0: 120, 2: 60}, start=0, start_side='left',
                 label_off={(0, 1): 0.3, (1, 0): 0.3, (3, 0): 0.42, (2, 3): 0.42}, label_t={(3, 0): 0.33}, state_size=12)
    text(ax, 3.8, 0.35, '4 states need 2 flip-flops (the original 7 needed 3)', size=9.6, color=GREY)
    save(fig_, 'de10_reduction_7state')


# ====================================================================================== 10. the 24 assignments fall into three groups
@fig(10)
def fig_groups():
    m = detector_mealy('1101', True)
    arrows = [(s, x) for s in range(4) for x in (0, 1) if m.delta[(s, x)] != s]
    assert [(s, x, m.delta[(s, x)]) for s, x in arrows] == [(0, 1, 1), (1, 0, 0), (1, 1, 2), (2, 0, 3), (3, 0, 0), (3, 1, 1)]
    groups = {}
    for a in encodings(4, 2):
        opp = tuple(sorted(tuple(sorted(p)) for p in itertools.combinations(range(4), 2) if bin(a[p[0]] ^ a[p[1]]).count('1') == 2))
        bc = sum(bin(a[s] ^ a[m.delta[(s, x)]]).count('1') for s, x in arrows)
        groups.setdefault(opp, []).append((a, design_d(m, a, 2)['cost'], bc))
    assert sorted(len(v) for v in groups.values()) == [8, 8, 8]
    spec = [(((0, 2), (1, 3)), (1, 3, 2, 0), 7, [(4, 7), (4, 8)], 'Gray-like: neighbours (S0 S1, S1 S2, S2 S3, S3 S0) are one bit apart'),
            (((0, 1), (2, 3)), (0, 3, 1, 2), 9, [(4, 9), (5, 10)], 'S0 S1 and S2 S3 are opposite corners'),
            (((0, 3), (1, 2)), (0, 1, 2, 3), 8, [(6, 17), (7, 17), (7, 18), (8, 18)], 'the natural order 00 01 10 11: S0 S3 and S1 S2 are opposite')]
    corners = {0: (0.0, 0.0), 1: (2.2, 0.0), 3: (2.2, 2.2), 2: (0.0, 2.2)}
    fig_, axes = plt.subplots(1, 3, figsize=(14.4, 5.3))
    for ax, (opp, rep, bc_exp, costs_exp, note) in zip(axes, spec):
        v = groups[opp]
        assert {x[2] for x in v} == {bc_exp} and sorted({x[1] for x in v}) == costs_exp
        setup(ax, (-1.2, 3.5), (-1.9, 3.7))
        d = Diagram(ax, 0.42)
        for s in range(4):
            cx, cy = corners[rep[s]]
            d.state(s, cx, cy, f'S{s}', sub=format(rep[s], '02b'), size=11, fc=LGREY)
        for s, x in arrows:
            t = m.delta[(s, x)]
            hd = bin(rep[s] ^ rep[t]).count('1')
            both = (t, s) in [(a_, m.delta[(a_, x_)]) for a_, x_ in arrows]
            d.arrow(s, t, None, rad=-0.22 if both else 0.0, color=BLUE if hd == 1 else RED, lw=1.5 if hd == 1 else 2.0)
        cnt = {c: sum(1 for x in v if x[1] == c) for c in costs_exp}
        titles = ['group 1', 'group 2', 'group 3']
        text(ax, 1.1, 3.35, titles[spec.index((opp, rep, bc_exp, costs_exp, note))] + ':  opposite pairs ' + ', '.join('{S%d, S%d}' % p for p in opp), size=10.2, weight='bold')
        text(ax, 1.1, -0.95, f'bit changes on the six arrows: {bc_exp}', size=9.8, color=INK)
        text(ax, 1.1, -1.35, 'costs (terms, literals): ' + ', '.join(f'({c[0]},{c[1]}) x {n}' for c, n in cnt.items()), size=9.8, color=INK)
        text(ax, 1.1, -1.75, note, size=8.6, color=GREY)
    fig_.suptitle('Figure 10.  The 24 assignments of codes to the four states of the 1 1 0 1 detector: three groups of 8 (blue arrows change one bit, red arrows two)', fontsize=11.5, y=0.99, fontweight='bold')
    fig_.subplots_adjust(wspace=0.02, top=0.93)
    save(fig_, 'de10_assignment_groups')


# ====================================================================================== 11. the cost of every assignment
@fig(11)
def fig_costs():
    m = detector_mealy('1101', True)
    cost = {a: design_d(m, a, 2)['cost'] for a in encodings(4, 2)}
    from collections import Counter
    cnt = Counter(cost.values())
    assert sorted(cnt.items()) == [((4, 7), 4), ((4, 8), 4), ((4, 9), 4), ((5, 10), 4), ((6, 17), 2), ((7, 17), 2), ((7, 18), 2), ((8, 18), 2)]
    nat, gray = (0, 1, 2, 3), (0, 1, 3, 2)
    assert (cost[nat], cost[gray]) == ((6, 17), (4, 8)) and min(cost.values()) == (4, 7) and max(cost.values()) == (8, 18)
    oh = design_d(m, (1, 2, 4, 8), 4)
    assert oh['cost'] == (5, 12)
    names4 = ['Q3', 'Q2', 'Q1', 'Q0', 'X']
    arrows_oh = (9, 18)
    fig_ = plt.figure(figsize=(14.4, 6.0))
    ax = fig_.add_axes([0.05, 0.12, 0.40, 0.76])
    ax.set_xlim(3, 10)
    ax.set_ylim(5, 20)
    for (t, l), n in cnt.items():
        grp = 0 if (t, l) in ((4, 7), (4, 8)) else (1 if t <= 5 else 2)
        col = [BLUE, GREEN, RED][grp]
        ax.scatter([t], [l], s=70 + 110 * n, color=col, alpha=0.75, edgecolor=INK, lw=1.0, zorder=3)
        ax.text(t, l, str(n), ha='center', va='center', fontsize=9.5, fontweight='bold', color='white', zorder=4)
    ax.scatter([5], [12], marker='*', s=330, color=ORANGE, edgecolor=INK, lw=1.0, zorder=4)
    ax.scatter([9], [18], marker='*', s=330, color=PURPLE, edgecolor=INK, lw=1.0, zorder=4)
    ax.annotate('cheapest (4, 7)', xy=(4, 7), xytext=(5.2, 6.0), fontsize=9.5, arrowprops=dict(arrowstyle='->', color=INK))
    ax.annotate('Gray order 00 01 11 10: (4, 8)', xy=(4, 8), xytext=(4.9, 8.6), fontsize=9.5, arrowprops=dict(arrowstyle='->', color=INK))
    ax.annotate('natural binary: (6, 17)', xy=(6, 17), xytext=(4.2, 19.0), fontsize=9.5, arrowprops=dict(arrowstyle='->', color=INK))
    ax.annotate('one-hot, unused codes as don\'t cares\n(4 flip-flops): (5, 12)', xy=(5, 12), xytext=(5.5, 13.2), fontsize=9.2, arrowprops=dict(arrowstyle='->', color=INK))
    ax.annotate('one-hot read off the arrows\n(4 flip-flops): (9, 18)', xy=(9, 18), xytext=(6.9, 19.1), fontsize=9.2, arrowprops=dict(arrowstyle='->', color=INK))
    ax.scatter([], [], s=90, color=BLUE, edgecolor=INK, label='group 1 (neighbours adjacent)')
    ax.scatter([], [], s=90, color=GREEN, edgecolor=INK, label='group 2')
    ax.scatter([], [], s=90, color=RED, edgecolor=INK, label='group 3 (natural binary)')
    ax.legend(loc='lower right', fontsize=8.8, frameon=True)
    ax.set_xlabel('product terms (over D1, D0 and Z)')
    ax.set_ylabel('literals')
    ax.set_title('Figure 11.  All 24 two-flip-flop designs of the 1 1 0 1 detector\n(a dot is one cost value, the number inside it counts the assignments)', fontsize=10.5, fontweight='bold')
    ax.grid(True, alpha=0.25)
    ax.set_xticks(range(3, 11))
    ax2 = fig_.add_axes([0.50, 0.04, 0.49, 0.88])
    setup(ax2, (0, 10), (0, 10.4))
    designs = [
        ('cheapest: S0..S3 = 01, 11, 10, 00', design_d(m, (1, 3, 2, 0), 2), ['Q1', 'Q0', 'X'], ['D1', 'D0']),
        ('Gray order: S0..S3 = 00, 01, 11, 10', design_d(m, gray, 2), ['Q1', 'Q0', 'X'], ['D1', 'D0']),
        ('natural binary: S0..S3 = 00, 01, 10, 11', design_d(m, nat, 2), ['Q1', 'Q0', 'X'], ['D1', 'D0']),
    ]
    assert fmt(designs[0][1]['D'][1], ['Q1', 'Q0', 'X']) == 'X' and fmt(designs[0][1]['D'][0], ['Q1', 'Q0', 'X']) == "Q0 X' + Q1'" and fmt(designs[0][1]['Z'], ['Q1', 'Q0', 'X']) == "Q1' Q0' X"
    assert fmt(designs[1][1]['D'][1], ['Q1', 'Q0', 'X']) == 'Q0 X + Q1 Q0' and fmt(designs[1][1]['D'][0], ['Q1', 'Q0', 'X']) == 'X' and fmt(designs[1][1]['Z'], ['Q1', 'Q0', 'X']) == "Q1 Q0' X"
    assert fmt(designs[2][1]['D'][1], ['Q1', 'Q0', 'X']) == "Q1 Q0' + Q1' Q0 X"
    y = 9.8
    for title, des, nm, dn in designs:
        text(ax2, 0.1, y, f'{title}   cost ({des["cost"][0]}, {des["cost"][1]})', ha='left', size=10, weight='bold')
        y -= 0.5
        for i in (1, 0):
            text(ax2, 0.4, y, f'{dn[1 - i]} = ' + fmt(des['D'][i], nm), ha='left', size=9.6)
            y -= 0.42
        text(ax2, 0.4, y, 'Z = ' + fmt(des['Z'], nm), ha='left', size=9.6)
        y -= 0.78
    text(ax2, 0.1, y, f'one-hot (S0..S3 = 0001, 0010, 0100, 1000)   cost ({oh["cost"][0]}, {oh["cost"][1]})', ha='left', size=10, weight='bold')
    y -= 0.5
    for i in (3, 2, 1, 0):
        text(ax2, 0.4, y, f'D{i} = ' + fmt(oh['D'][i], names4), ha='left', size=9.6)
        y -= 0.42
    text(ax2, 0.4, y, 'Z = ' + fmt(oh['Z'], names4), ha='left', size=9.6)
    save(fig_, 'de10_assignment_costs')


# ====================================================================================== 12. an unused state that locks up
@fig(12)
def fig_lockup():
    tbl = {0: ((1, 0), (0, 0)), 1: ((1, 0), (2, 0)), 2: ((3, 0), (0, 0)), 3: ((1, 0), (4, 0)), 4: ((3, 1), (0, 0))}
    m = Machine('mealy', range(5), 2, {(s, x): tbl[s][x][0] for s in tbl for x in (0, 1)}, {(s, x): tbl[s][x][1] for s in tbl for x in (0, 1)}, 0, '01010')
    assert equivalent(m, detector_mealy('01010', True))
    designs = [('natural binary: S0..S4 = 000, 001, 010, 011, 100', (0, 1, 2, 3, 4)), ('assignment 001, 010, 011, 101, 110', (1, 2, 3, 5, 6))]
    res = []
    for title, a in designs:
        des = design_d(m, a, 3)
        rows = []
        for c in range(8):
            nm = f'S{a.index(c)}' if c in a else 'unused'
            row = [format(c, '03b'), nm]
            for x in (0, 1):
                nx, z = eval_design(des, c, x)
                row += [format(nx, '03b'), str(z)]
            rows.append(row)
        res.append((title, des, rows))
    assert res[0][1]['cost'] == (6, 14) and res[1][1]['cost'] == (10, 24)
    r0, r1 = res[0][2], res[1][2]
    assert [r[2] for r in r0[5:]] == ['011', '011', '011'] and [r[4] for r in r0[5:]] == ['010', '000', '100'] and [r[3] for r in r0[5:]] == ['1', '1', '1']
    assert r1[7][2:] == ['111', '0', '111', '0'] and r1[4][2:4] == ['111', '1'] and '111' not in (r1[0][2], r1[0][4])
    fig_, axes = plt.subplots(1, 2, figsize=(14.4, 5.6), gridspec_kw=dict(width_ratios=[1, 1]))
    for ax, (title, des, rows), a in zip(axes, res, (d[1] for d in designs)):
        setup(ax, (0, 9.4), (0, 9.5), title, 10.6)
        tab = [['code', 'state', 'X = 0: next', 'Z', 'X = 1: next', 'Z']] + rows
        fills, colors = {}, {}
        for r_, row in enumerate(rows, start=1):
            if row[1] == 'unused':
                fills[r_] = LGREY
        if a == (1, 2, 3, 5, 6):
            fills[8] = LRED
            fills[5] = LYEL
        else:
            for r_ in (6, 7, 8):
                fills[r_] = LYEL
        table(ax, 0.2, 8.4, [1.3, 1.5, 2.1, 0.7, 2.1, 0.7], tab, row_h=0.62, size=10, fills=fills, aligns=['center'] * 6)
        if a == (1, 2, 3, 5, 6):
            text(ax, 4.7, 2.3, '111 goes to 111 on both inputs, and 100 goes into it (X = 0):\nthe machine can never come back', size=10, color=RED)
            text(ax, 4.7, 1.2, 'cost (10, 24); the minimiser used the don\'t cares of 000, 100, 111', size=9.2, color=GREY)
        else:
            text(ax, 4.7, 2.3, '101, 110, 111 all go back to used states (011, 010, 000, 100),\nso the machine is self-starting, but each shows a false Z = 1 for X = 0', size=10, color=INK)
            text(ax, 4.7, 1.2, 'cost (6, 14); self-starting', size=9.2, color=GREY)
    fig_.suptitle("Figure 12.  The 0 1 0 1 0 detector in three flip-flops: what the unused codes do (yellow: an unused code with a false output Z = 1; red: the lock-up)",
                  fontsize=10.6, y=0.995, fontweight='bold')
    fig_.subplots_adjust(wspace=0.04, top=0.90)
    save(fig_, 'de10_lockup')


# ====================================================================================== 13. four classic machines
@fig(13)
def fig_classic():
    # serial adder: state = carry; input (a, b) = 2 a + b; output = sum bit
    adder = Machine('mealy', [0, 1], 4, {(c, ab): (((ab >> 1) + (ab & 1) + c) >> 1) for c in (0, 1) for ab in range(4)},
                    {(c, ab): ((ab >> 1) + (ab & 1) + c) & 1 for c in (0, 1) for ab in range(4)}, 0, 'serial adder')
    xs = [(((45 >> i) & 1) << 1) | ((27 >> i) & 1) for i in range(8)]
    zs, ss = adder.run(xs)
    assert sum(z << i for i, z in enumerate(zs)) == 72 and ''.join(map(str, ss)) == '011111100'
    # two's complementer
    comp = Machine('mealy', [0, 1], 2, {(0, 0): 0, (0, 1): 1, (1, 0): 1, (1, 1): 1}, {(0, 0): 0, (0, 1): 1, (1, 0): 1, (1, 1): 0}, 0, 'complementer')
    zs, ss = comp.run([(108 >> i) & 1 for i in range(8)])
    assert sum(z << i for i, z in enumerate(zs)) == 148 and ''.join(map(str, ss)) == '000111111'
    # remainder mod 3, most significant bit first
    mod3 = Machine('moore', [0, 1, 2], 2, {(r, x): (2 * r + x) % 3 for r in range(3) for x in (0, 1)}, {r: int(r == 0) for r in range(3)}, 0, 'mod 3')
    zs, ss = mod3.run([int(c) for c in format(107, 'b')])
    assert ss == [0, 1, 0, 0, 1, 2, 2, 2] and ss[-1] == 107 % 3 and format(107, 'b') == '1101011'
    # parity: a T flip-flop
    par = Machine('moore', [0, 1], 2, {(s, x): s ^ x for s in (0, 1) for x in (0, 1)}, {0: 0, 1: 1}, 0, 'parity')
    zs, ss = par.run([int(c) for c in '11010111'])
    assert ''.join(map(str, ss)) == '010011010' and ss[-1] == 0
    fig_, axes = plt.subplots(2, 2, figsize=(14.4, 8.2))
    ax = axes[0][0]
    setup(ax, (-1.6, 7.6), (-2.1, 3.5), 'serial adder (Mealy): state = carry, label ab/sum, LSB first', 11)
    pos = {0: (0.5, 0.5), 1: (5.5, 0.5)}
    draw_machine(ax, adder, pos, names={0: 'carry 0', 1: 'carry 1'}, r=0.85, state_size=9.6, in_label=lambda x: f'{x >> 1}{x & 1}', rads={(0, 1): -0.2, (1, 0): -0.2},
                 loops={0: 140, 1: 40}, start=0, start_side='left', hl={(0, 3), (1, 0)}, label_off={(0, 1): 0.35, (1, 0): 0.35}, label_dxy={(0, 0): (-0.35, 0.42), (1, 1): (0.35, 0.42)})
    text(ax, 3.0, -1.45, '45 + 27: the carries are 0 1 1 1 1 1 1 0 0, the sum is 72', size=9.6, color=GREY)
    ax = axes[0][1]
    setup(ax, (-1.6, 7.6), (-2.1, 3.5), "two's complementer (Mealy): label x/z, LSB first", 11)
    pos = {0: (0.5, 0.5), 1: (5.5, 0.5)}
    draw_machine(ax, comp, pos, names={0: 'no 1 yet', 1: 'a 1 seen'}, r=0.85, state_size=9.4, loops={0: 140, 1: 40}, start=0, start_side='left', hl={(0, 1)}, label_off={(0, 1): 0.3}, label_dxy={(0, 0): (-0.25, 0.3), (1, 1): (0.3, 0.3)})
    text(ax, 3.0, -1.45, 'copy up to and including the first 1, then invert: 108 gives 148 (256 - 108)', size=9.6, color=GREY)
    ax = axes[1][0]
    setup(ax, (-1.6, 9.3), (-1.9, 3.5), 'remainder mod 3 of a binary number, MSB first (Moore)', 11)
    pos = {0: (0.5, 0.9), 1: (4.0, 0.9), 2: (7.5, 0.9)}
    draw_machine(ax, mod3, pos, names={0: 'r = 0', 1: 'r = 1', 2: 'r = 2'}, subs={0: 'Z = 1', 1: 'Z = 0', 2: 'Z = 0'}, r=0.8, state_size=10.5, start=0, start_side='left', double={0},
                 rads={(0, 1): -0.3, (1, 0): -0.3, (1, 2): -0.3, (2, 1): -0.3, (2, 0): -0.4, (0, 2): 0.0}, loops={0: 120, 2: 60}, label_off={(0, 1): 0.3, (1, 0): 0.3, (1, 2): 0.3, (2, 1): 0.3, (2, 0): 0.3})
    text(ax, 4.0, -1.45, '107 = 1 1 0 1 0 1 1: states 0 1 0 0 1 2 2 2, remainder 2 (107 = 3 x 35 + 2)', size=9.6, color=GREY)
    ax = axes[1][1]
    setup(ax, (-1.6, 7.6), (-1.9, 3.5), 'parity of the inputs = a T flip-flop with T = X (Moore)', 11)
    pos = {0: (0.5, 0.9), 1: (5.5, 0.9)}
    draw_machine(ax, par, pos, names={0: 'even', 1: 'odd'}, subs={0: 'Z = 0', 1: 'Z = 1'}, r=0.85, state_size=10.5, loops={0: 140, 1: 40}, start=0, start_side='left', rads={(0, 1): -0.2, (1, 0): -0.2},
                 label_off={(0, 1): 0.3, (1, 0): 0.3})
    text(ax, 3.0, -1.45, '1 1 0 1 0 1 1 1: states 0 1 0 0 1 1 0 1 0 (six ones, so the final state is even)', size=9.6, color=GREY)
    fig_.suptitle('Figure 13.  Four classic machines', fontsize=12, y=0.995, fontweight='bold')
    fig_.subplots_adjust(hspace=0.06, wspace=0.04, top=0.94)
    save(fig_, 'de10_classic_machines')
# ====================================================================================== 14. timing of the 101 detector in gates
@fig(14)
def fig_timing():
    bits_ = [0, 1, 0, 1, 1, 0, 1]
    wv, t_end = detector_circuits(bits_)
    assert pulses(wv['Zm']) == [(55, 73), (115, 133)] and pulses(wv['Zreg']) == [(72, 92), (132, 152)] and pulses(wv['Zo']) == [(73, 93), (133, 153)]
    assert [t for t, v in wv['X'] if v == 1 and t > 0] == [14, 54, 114] and [t for t, v in wv['X'] if v == 0 and t > 0] == [34, 94, 134]
    assert [b - a for a, b in pulses(wv['Zm'])] == [18, 18] and 20 - 4 + 2 == 18
    assert [(t - 10) // 20 + 1 for t, _ in pulses(wv['Zm'])] == [3, 6] and [(t - 10) // 20 + 1 for t, _ in pulses(wv['Zo'])] == [4, 7]
    T0, T1 = 0, 160
    x0, tsc, h = 2.6, 0.085, 0.62
    names = [('CLK', 'CLK', INK, 1.0), ('X', 'X', BLUE, 1.0), ('M1', 'Q1 (Mealy)', INK, 1.0), ('M0', 'Q0 (Mealy)', INK, 1.0), ('Zm', 'Z Mealy', RED, 1.45),
             ('Zreg', 'Z registered', ORANGE, 1.45), ('N1', 'Q1 (Moore)', INK, 1.45), ('N0', 'Q0 (Moore)', INK, 1.0), ('Zo', 'Z Moore', PURPLE, 1.5)]
    ypos, y = {}, 0.0
    for net, lab, col, g in reversed(names):                       # build from the bottom up
        pass
    ys = []
    y = 0.0
    for net, lab, col, g in names:
        y += g
        ys.append(y)
    total = ys[-1] + 1.3
    ytop = total
    ypos = {net: total - ys[i] for i, (net, lab, col, g) in enumerate(names)}
    fig_ = plt.figure(figsize=(14.4, 8.6))
    ax = fig_.add_axes([0.01, 0.01, 0.98, 0.98])
    setup(ax, (0, x0 + (T1 - T0) * tsc + 0.4), (-2.3, ytop + 0.9))

    def tx(t):
        return x0 + (t - T0) * tsc
    for k in range(0, 8):                                                       # cycle bands: cycle k is between edge k-1 and edge k
        a, b = max(0, 10 + 20 * (k - 1)), 10 + 20 * k
        if k % 2 == 1:
            ax.add_patch(Rectangle((tx(a), -0.3), (b - a) * tsc, ytop - 0.1 + 0.3, fc='#f3f3f3', ec='none', zorder=0))
        if k >= 1:
            text(ax, tx((a + b) / 2), ytop + 0.3, f'cycle {k}', size=9.2, color=GREY)
    for k in range(0, 8):                                                       # rising clock edges
        ax.plot([tx(10 + 20 * k)] * 2, [-0.3, ytop - 0.1], color='#bbbbbb', lw=0.8, ls=(0, (4, 3)), zorder=1)
    for net, lab, col, g in names:
        lane(ax, wv[net], T0, T1, x0, ypos[net], h, tsc, color=col, label=lab, label_dx=-0.18, size=9.6)
    for (a, b), key, colr in [(p, 'Zm', RED) for p in pulses(wv['Zm'])] + [(p, 'Zreg', ORANGE) for p in pulses(wv['Zreg'])] + [(p, 'Zo', PURPLE) for p in pulses(wv['Zo'])]:
        ax.add_patch(Rectangle((tx(a), ypos[key]), (b - a) * tsc, h, fc=colr, alpha=0.22, ec='none', zorder=2))
        ax.annotate('', xy=(tx(a), ypos[key] + h + 0.16), xytext=(tx(b), ypos[key] + h + 0.16), arrowprops=dict(arrowstyle='<->', color=colr, lw=1.1, shrinkA=0, shrinkB=0))
        text(ax, tx((a + b) / 2), ypos[key] + h + 0.36, f'{a} - {b} ns  ({b - a} ns)', size=8.4, color=colr)
    ybot = -0.75
    text(ax, 0.15, ybot - 0.05, 'Mealy:', ha='left', size=9.0, weight='bold', color=RED)
    text(ax, 1.25, ybot - 0.05, "X rises at 54 ns and Z rises 1 ns later (one AND gate), inside the cycle; it falls at 73 ns, when the state flip-flops change after the edge at 70 ns:  18 ns = T - xd + tcq = 20 - 4 + 2", ha='left', size=9.0, color=RED)
    text(ax, 0.15, ybot - 0.55, 'Registered:', ha='left', size=9.0, weight='bold', color=ORANGE)
    text(ax, 1.85, ybot - 0.55, 'the same pulse through one more flip-flop: it starts at the clock edge (70 + 2 ns), lasts a whole cycle (20 ns), and comes one cycle later', ha='left', size=9.0, color=ORANGE)
    text(ax, 0.15, ybot - 1.05, 'Moore:', ha='left', size=9.0, weight='bold', color=PURPLE)
    text(ax, 1.25, ybot - 1.05, 'Z = Q1 Q0 changes only after the state flip-flops have changed: 70 + 2 + 1 = 73 ns, a cycle later than the Mealy pulse (cycle 4 instead of 3)', ha='left', size=9.0, color=PURPLE)
    text(ax, 0.15, ybot - 1.55, 'input 0 1 0 1 1 0 1 (bit k is sampled at edge k; X changes xd = 4 ns after each edge); T = 20 ns, edges at 10, 30, ...; gate delay 1 ns; clock-to-Q 2 ns', ha='left', size=8.8, color=GREY)
    fig_.suptitle('Figure 14.  The 1 0 1 detector built from gates: the Mealy output (a pulse inside the cycle), the same output registered, and the Moore output', fontsize=11.5, y=0.998, fontweight='bold')
    save(fig_, 'de10_timing')


# ====================================================================================== 15. the two glitch mechanisms
@fig(15)
def fig_glitches():
    wg, _ = detector_circuits([0, 1, 0, 0, 0, 0, 0], glitch=(60, 62))
    wd, _ = detector_circuits([0, 1, 0, 0, 0, 0, 0], tcq_o=(2, 3))
    wd2, _ = detector_circuits([0, 1, 0, 0, 0, 0, 0], tcq_o=(2, 2))
    assert pulses(wg['Zm']) == [(61, 63)] and pulses(wg['Zreg']) == [] and pulses(wd['Zo']) == [(53, 54)] and pulses(wd2['Zo']) == []
    assert [word(wg, ['M0', 'M1'], 20 + 20 * k) for k in range(5)] == [0, 1, 2, 0, 0]
    assert [(t, word(wd, ['N0', 'N1'], t + 0.5)) for t in (51, 52, 53, 54)] == [(51, 1), (52, 3), (53, 2), (54, 2)]
    fig_ = plt.figure(figsize=(14.4, 9.2))
    white = dict(fc='white', ec='none', pad=1.0)
    # ---------------- 15a: a glitch on the input reaches a Mealy output
    axa = fig_.add_axes([0.01, 0.50, 0.98, 0.45])
    T0, T1, x0, tsc, h, gap = 36, 96, 2.4, 0.2, 0.62, 0.95
    names = [('CLK', 'CLK', INK), ('X', 'X', BLUE), ('M1', 'Q1', INK), ('M0', 'Q0', INK), ('Zm', 'Z Mealy', RED), ('Zreg', 'Z registered', ORANGE)]
    ytop = len(names) * gap + 0.9
    setup(axa, (0, x0 + (T1 - T0) * tsc + 0.4), (-0.5, ytop + 0.5), '(a) a 2 ns glitch on X while the machine is in state C (input 0 1 0 0 0 0 0):  the Mealy output copies it, the registered output does not', 10.6)

    def ta(t):
        return x0 + (t - T0) * tsc
    for k in range(2, 5):
        axa.plot([ta(10 + 20 * k)] * 2, [-0.2, ytop - 0.6], color='#bbbbbb', lw=0.8, ls=(0, (4, 3)), zorder=1)
    yp = {}
    for i, (net, lab, col) in enumerate(names):
        y = ytop - 1.3 - i * gap
        yp[net] = y
        lane(axa, wg[net], T0, T1, x0, y, h, tsc, color=col, label=lab, label_dx=-0.15, size=9.4)
    ga, gb = pulses(wg['Zm'])[0]
    axa.add_patch(Rectangle((ta(ga), yp['Zm']), (gb - ga) * tsc, h, fc=RED, alpha=0.3, ec='none', zorder=2))
    axa.text(ta(gb + 1.5), yp['Zm'] + 0.3, 'false 1 at 61 - 63 ns (2 ns)', ha='left', va='center', fontsize=9.2, color=RED, bbox=white, zorder=8)
    axa.text(ta(64), yp['X'] + 0.3, 'glitch 60 - 62 ns', ha='left', va='center', fontsize=9.0, color=BLUE, bbox=white, zorder=8)
    for t, lab in ((43, 'state B'), (60, 'state C'), (80, 'state A')):
        axa.text(ta(t), yp['Zreg'] - 0.5, lab, ha='center', va='center', fontsize=8.8, color=GREY, bbox=white, zorder=8)
    axa.text(ta(72), yp['Zreg'] + 0.3, 'the edge at 70 ns samples X = 0: Z stays 0 (C -> A)', ha='left', va='center', fontsize=9.0, color=ORANGE, bbox=white, zorder=8)
    # ---------------- 15b: unequal clock-to-Q times make a decoding pulse in a Moore output
    axb = fig_.add_axes([0.01, 0.13, 0.98, 0.33])
    T0, T1, x0, tsc, h, gap = 40, 70, 2.4, 0.4, 0.62, 1.15
    names = [('CLK', 'CLK', INK), ('N1', 'Q1 (Moore)', INK), ('N0', 'Q0 (Moore)', INK), ('Zo', 'Z = Q1 Q0', PURPLE)]
    ytop = len(names) * gap + 0.9
    setup(axb, (0, x0 + (T1 - T0) * tsc + 0.4), (-0.5, ytop + 0.5), '(b) the state 01 -> 10 changes two bits: with clock-to-Q times of 2 ns (Q1) and 3 ns (Q0) the state passes through 11 for 1 ns', 10.6)

    def tb(t):
        return x0 + (t - T0) * tsc
    axb.plot([tb(50)] * 2, [-0.2, ytop - 0.6], color='#bbbbbb', lw=0.8, ls=(0, (4, 3)), zorder=1)
    yq = {}
    for i, (net, lab, col) in enumerate(names):
        y = ytop - 1.3 - i * gap
        yq[net] = y
        lane(axb, wd[net], T0, T1, x0, y, h, tsc, color=col, label=lab, label_dx=-0.15, size=9.4)
    a, b = pulses(wd['Zo'])[0]
    axb.add_patch(Rectangle((tb(a), yq['Zo']), (b - a) * tsc, h, fc=PURPLE, alpha=0.3, ec='none', zorder=2))
    axb.text(tb(b + 1.0), yq['Zo'] + 0.3, 'false 1 at 53 - 54 ns (1 ns): the state 11 is decoded as S3', ha='left', va='center', fontsize=9.2, color=PURPLE, bbox=white, zorder=8)
    axb.text(tb(53.5), yq['N1'] + 0.3, 'Q1 rises at 52 ns', ha='left', va='center', fontsize=8.8, color=INK, bbox=white, zorder=8)
    axb.text(tb(56), yq['N0'] + 0.3, 'Q0 falls at 53 ns', ha='left', va='center', fontsize=8.8, color=INK, bbox=white, zorder=8)
    axb.text(tb(41), yq['Zo'] - 0.45, 'with equal clock-to-Q times (2, 2) the same input gives no pulse', ha='left', va='center', fontsize=8.8, color=GREY, bbox=white, zorder=8)
    fig_.text(0.01, 0.075, 'Remedies:  (1) register the output (take Z from a flip-flop, as the orange waveform in (a); it costs one cycle of delay);   (2) take the output directly from one flip-flop (a one-hot code, or a spare output flip-flop);', fontsize=9.4, color=INK)
    fig_.text(0.01, 0.040, '(3) choose a code in which no change of two or more bits can pass through the code of the output state.  For the Moore 101 detector this is impossible with two flip-flops (all 24 assignments are exposed),', fontsize=9.4, color=INK)
    fig_.text(0.01, 0.005, 'and possible with three flip-flops (624 of the 1680 assignments are safe).', fontsize=9.4, color=INK)
    fig_.suptitle('Figure 15.  Two ways a combinational output can show a false pulse (waveforms from the gate-level simulator)', fontsize=11.5, y=0.998, fontweight='bold')
    save(fig_, 'de10_glitches')


# ====================================================================================== 16, 17. the two past-year questions
def render_page(pdf, page, dpi=170):
    d = tempfile.mkdtemp()
    subprocess.run(['pdftoppm', '-r', str(dpi), '-f', str(page), '-l', str(page), '-png', pdf, os.path.join(d, 'p')], check=True)
    f = [x for x in os.listdir(d) if x.endswith('.png')][0]
    from PIL import Image
    return Image.open(os.path.join(d, f)).convert('RGB')


@fig(16)
def fig_pyq_2019():
    im = render_page(os.path.join(PAPERS, '2019', 'GATE2019_EC_QuestionPaper.pdf'), 21)
    out = im.crop((170, 165, 1040, 1600))
    out.save(os.path.join(OUT, 'de10_pyq_2019q39.png'))
    print('wrote de10_pyq_2019q39', out.size)


@fig(17)
def fig_pyq_2020():
    im = render_page(os.path.join(PAPERS, '2020', 'GATE2020_EC_QuestionPaper.pdf'), 13)
    out = im.crop((60, 955, 1300, 1735))
    out.save(os.path.join(OUT, 'de10_pyq_2020q39.png'))
    print('wrote de10_pyq_2020q39', out.size)
def main():
    sel = [int(a) for a in sys.argv[1:]] or sorted(FIGS)
    for n in sel:
        FIGS[n]()


if __name__ == '__main__':
    main()
