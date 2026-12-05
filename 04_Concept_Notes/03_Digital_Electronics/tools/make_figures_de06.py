"""Regenerates every Day 6 figure in ../figures (prefix de06_).   Needs: matplotlib numpy
Usage:  python3 make_figures_de06.py            (all figures)      python3 make_figures_de06.py 3 7      (only figures 3 and 7)
Every number drawn comes from arith_lib.py / cmos_lib.py / digital_lib.py (netlists, the switch-level simulator, the minimiser): nothing is typed in by hand
except the pictures themselves, and each figure function asserts the numbers it prints.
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
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle   # noqa: E402

from fig_helpers import Figs                                          # noqa: E402  (also sets the shared matplotlib style)
import arith_lib as L                                                 # noqa: E402
import cmos_lib as CM                                                 # noqa: E402
import digital_lib as D                                               # noqa: E402
from de06_lib import mux_function, mux_inputs, tree_count, hc138, enc8, pe4, pe_n, pe16_built, hc148, cascade16                          # noqa: E402
from gate_draw import (and_gate, or_gate, not_gate, mux_box, chip, wire, junction, arrow, wave, bubble,   # noqa: E402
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


# ====================================================================================== 1. the multiplexer: symbol, gates, switch, and what a 2:1 MUX costs
def fig_mux_basics():
    # --- numbers behind the cost table (the same checks as verify_de06.py section 1)
    c = L.Circuit()
    s_, d0_, d1_ = c.input('S'), c.input('D0'), c.input('D1')
    ns_ = c.gate('NOT', s_)
    y1 = c.gate('OR', c.gate('AND', d0_, ns_), c.gate('AND', d1_, s_))
    assert all(c.eval({'S': s, 'D0': x, 'D1': z})[y1] == (z if s else x) for s, x, z in ins_(3)) and len(c.gates) == 4
    c = L.Circuit()
    s_, d0_, d1_ = c.input('S'), c.input('D0'), c.input('D1')
    ns_ = c.gate('NOT', s_)
    y2 = c.gate('NAND', c.gate('NAND', d0_, ns_), c.gate('NAND', d1_, s_))
    assert all(c.eval({'S': s, 'D0': x, 'D1': z})[y2] == (z if s else x) for s, x, z in ins_(3)) and len(c.gates) == 4
    tg = CM.Net()
    tg.pmos('S', 'VDD', 'SB').nmos('S', 'SB', 'GND')
    tg.nmos('SB', 'D0', 'Y').pmos('S', 'D0', 'Y')
    tg.nmos('S', 'D1', 'Y').pmos('SB', 'D1', 'Y')
    tt = CM.truth_table(tg, ['S', 'D0', 'D1'], 'Y', derived=['SB'])
    assert tg.count() == 6 and all(tt[(s, x, z)] == str(z if s else x) for s, x, z in ins_(3))
    pg = CM.Net()
    pg.pmos('S', 'VDD', 'SB').nmos('S', 'SB', 'GND')
    pg.nmos('SB', 'D0', 'Y')
    pg.nmos('S', 'D1', 'Y')
    tt2 = CM.truth_table(pg, ['S', 'D0', 'D1'], 'Y', derived=['SB'])
    assert pg.count() == 4 and {v for (s, x, z), v in tt2.items() if (z if s else x) == 1} == {'1w'} and {v for (s, x, z), v in tt2.items() if (z if s else x) == 0} == {'0'}

    assert 2 * 6 + 6 + 2 == 20 and 3 * 4 + 2 == 14                      # AND2 = OR2 = 6 T, NAND2 = 4 T, NOT = 2 T (Day 4)
    fig, ax = plt.subplots(figsize=(12.6, 7.9))
    setup(ax, (0, 25.5), (-1.3, 15))
    text(ax, 0.2, 14.5, '(a) the 2:1 multiplexer', ha='left', size=11, weight='bold')
    m = mux_box(ax, 2.2, 11.1, 2.2, 3.0, 2, labels=['I0', 'I1'], out_label=None, sel_labels=['S'], title='MUX', sel_colors=[RED])
    for (px, py), nm in zip(m['ins'], ('I0', 'I1')):
        wire(ax, [(px - 1.2, py), (px, py)])
        text(ax, px - 1.3, py, nm, ha='right', size=10)
    wire(ax, [m['out'], (m['out'][0] + 1.0, m['out'][1])])
    text(ax, m['out'][0] + 1.1, m['out'][1], 'Y', ha='left', size=10)
    text(ax, 3.3, 8.25, "Y = S'·I0 + S·I1", size=11)
    text(ax, 3.3, 7.6, 'S = 0  →  Y = I0,   S = 1  →  Y = I1', size=9.5, color=GREY)

    text(ax, 8.6, 14.5, '(b) gate level: 4 gates', ha='left', size=11, weight='bold')
    a1_in, a1_out = and_gate(ax, 12.0, 12.6, 2, label=None)
    a2_in, a2_out = and_gate(ax, 12.0, 10.0, 2, label=None)
    o_in, o_out = or_gate(ax, 14.6, 11.3, 2)
    n_in, n_out = not_gate(ax, 10.0, 8.4)
    # data inputs
    wire(ax, [(8.8, a1_in[0][1]), a1_in[0]])
    text(ax, 8.7, a1_in[0][1], 'I0', ha='right', size=10)
    wire(ax, [(8.8, a2_in[0][1]), a2_in[0]])
    text(ax, 8.7, a2_in[0][1], 'I1', ha='right', size=10)
    # select: S goes to the NOT and to the second AND
    wire(ax, [(8.8, 8.4), n_in])
    text(ax, 8.7, 8.4, 'S', ha='right', size=10, color=RED)
    junction(ax, 9.4, 8.4)
    wire(ax, [(9.4, 8.4), (9.4, a2_in[1][1]), a2_in[1]])
    wire(ax, [n_out, (n_out[0] + 0.3, n_out[1]), (n_out[0] + 0.3, a1_in[1][1]), a1_in[1]])
    text(ax, n_out[0] + 0.45, 9.1, "S'", ha='left', size=9.5)
    wire(ax, [a1_out, (a1_out[0] + 0.35, a1_out[1]), (a1_out[0] + 0.35, o_in[0][1]), o_in[0]])
    wire(ax, [a2_out, (a2_out[0] + 0.35, a2_out[1]), (a2_out[0] + 0.35, o_in[1][1]), o_in[1]])
    wire(ax, [o_out, (o_out[0] + 0.9, o_out[1])])
    text(ax, o_out[0] + 1.0, o_out[1], 'Y', ha='left', size=10)
    text(ax, 13.0, 13.7, "I0·S'", size=9.5, color=GREY)
    text(ax, 13.0, 8.85, 'I1·S', size=9.5, color=GREY)
    text(ax, 13.0, 7.2, "1 NOT + 2 AND2 + 1 OR2", size=9.5, color=GREY)

    text(ax, 19.4, 14.5, '(c) the same thing as a switch', ha='left', size=11, weight='bold')
    for yy, nm in ((12.7, 'I0'), (10.1, 'I1')):
        dot(ax, 20.4, yy, INK, 0.12)
        text(ax, 20.15, yy, nm, ha='right', size=10)
    dot(ax, 24.1, 11.4, INK, 0.12)
    text(ax, 24.35, 11.4, 'Y', ha='left', size=10)
    wire(ax, [(24.1, 11.4), (20.5, 12.6)], BLUE, 2.4)                    # lever in the S = 0 position
    wire(ax, [(24.1, 11.4), (20.5, 10.2)], GREY, 1.6, ls='--')           # the S = 1 position
    text(ax, 22.7, 13.1, 'S = 0', size=9.5, color=BLUE)
    text(ax, 22.7, 9.7, 'S = 1', size=9.5, color=GREY)

    text(ax, 0.2, 6.4, '(d) the 4:1 multiplexer', ha='left', size=11, weight='bold')
    m4 = mux_box(ax, 2.4, 3.1, 2.4, 3.6, 4, labels=['I0', 'I1', 'I2', 'I3'], out_label=None, sel_labels=['S1', 'S0'], title='4:1', sel_colors=[GREEN, BLUE])
    for (px, py), nm in zip(m4['ins'], ('I0', 'I1', 'I2', 'I3')):
        wire(ax, [(px - 0.9, py), (px, py)])
    wire(ax, [m4['out'], (m4['out'][0] + 0.8, m4['out'][1])])
    text(ax, m4['out'][0] + 0.9, m4['out'][1], 'Y', ha='left', size=10)
    text(ax, 0.2, -0.75, "Y = I0·S1'S0' + I1·S1'S0 + I2·S1S0' + I3·S1S0", ha='left', size=9.5)
    table(ax, 6.7, 5.7, [1.1, 1.1, 1.0], [['S1', 'S0', 'Y'], ['0', '0', 'I0'], ['0', '1', 'I1'], ['1', '0', 'I2'], ['1', '1', 'I3']], row_h=0.58, size=9.5,
          aligns=['center', 'center', 'center'])

    text(ax, 10.6, 6.4, '(e) four ways to build the 2:1 multiplexer', ha='left', size=11, weight='bold')
    table(ax, 10.6, 5.7, [5.6, 4.1, 5.2],
          [['Realisation', 'Cost', 'Output levels'],
           ['AND-OR: 1 NOT, 2 AND2, 1 OR2', '4 gates = 20 transistors', 'full 0 and 1'],
           ['NAND-NAND: 3 NAND2, 1 NOT', '4 gates = 14 transistors', 'full 0 and 1'],
           ['transmission gates: 2 TG, 1 NOT', '6 transistors', 'full 0 and 1'],
           ['nMOS pass gates: 2 nMOS, 1 NOT', '4 transistors', 'a 1 is degraded: $V_{DD}-V_{Tn}$']],
          row_h=0.72, size=9.0, fills={3: LGREEN, 4: LRED})
    text(ax, 10.6, 1.45, 'The AND-OR form has a static-1 hazard when S changes with I0 = I1 = 1 (section 12); the redundant AND(I0, I1) term removes it.', ha='left', size=8.8, color=GREY)
    text(ax, 10.6, 0.8, 'The two transistor versions were solved with the switch-level simulator of Day 4 (all 8 input combinations).', ha='left', size=8.8, color=GREY)
    save(fig, 'de06_mux_basics')


# ====================================================================================== 2. multiplexer trees
LPURPLE = '#e6dcf2'


def fig_mux_tree():
    rows = [(8, [2, 2, 2]), (16, [2, 2, 2, 2]), (16, [4, 4]), (64, [4, 4, 4]), (64, [8, 8]), (128, [8, 8, 2])]
    counts = {(n, tuple(f_)): tree_count(f_)[1] for n, f_ in rows}
    assert counts == {(8, (2, 2, 2)): 7, (16, (2, 2, 2, 2)): 15, (16, (4, 4)): 5, (64, (4, 4, 4)): 21, (64, (8, 8)): 9, (128, (8, 8, 2)): 19}
    for (n, f_), t in zip(rows, counts.values()):                     # uniform trees: (N - 1)/(m - 1)
        if len(set(f_)) == 1:
            assert t * (f_[0] - 1) == n - 1, (n, f_, t)
    S0C, S1C, S2C, S3C = BLUE, GREEN, PURPLE, RED                     # one colour per select bit, in both trees

    fig, ax = plt.subplots(figsize=(11.6, 8.8))
    setup(ax, (0, 25.2), (-0.6, 19.6))
    # ---------------- 8:1 from seven 2:1
    text(ax, 0.2, 19.0, '8:1 from seven 2:1 multiplexers', ha='left', size=11.5, weight='bold')
    w, h = 1.5, 1.6
    l1 = []
    for k in range(4):
        yc = 17.2 - 2.5 * k
        m = mux_box(ax, 2.0, yc, w, h, 2, out_label=None, sel_labels=['S0'], sel_colors=[S0C], size=9, fc=LBLUE)
        for j, (px, py) in enumerate(m['ins']):
            wire(ax, [(px - 0.7, py), (px, py)])
            text(ax, px - 0.8, py, f'D{2 * k + j}', ha='right', size=8.5)
        l1.append(m)
    l2 = []
    for k in range(2):
        yc = (l1[2 * k]['out'][1] + l1[2 * k + 1]['out'][1]) / 2
        m = mux_box(ax, 5.2, yc, w, 2.3, 2, out_label=None, sel_labels=['S1'], sel_colors=[S1C], size=9, fc=LGREEN, ec=GREEN)
        for j in range(2):
            o, p = l1[2 * k + j]['out'], m['ins'][j]
            wire(ax, [o, (o[0] + 0.7, o[1]), (o[0] + 0.7, p[1]), p])
        l2.append(m)
    yc = (l2[0]['out'][1] + l2[1]['out'][1]) / 2
    m3 = mux_box(ax, 8.4, yc, w, 3.2, 2, out_label=None, sel_labels=['S2'], sel_colors=[S2C], size=9, fc=LPURPLE, ec=PURPLE)
    for j in range(2):
        o, p = l2[j]['out'], m3['ins'][j]
        wire(ax, [o, (o[0] + 0.7, o[1]), (o[0] + 0.7, p[1]), p])
    wire(ax, [m3['out'], (m3['out'][0] + 0.8, m3['out'][1])])
    text(ax, m3['out'][0] + 0.9, m3['out'][1], 'Y', ha='left', size=10)
    text(ax, 5.6, 7.2, 'The LOW select bit S0 drives the first level (next to the data);\nthe HIGH bit S2 drives the last level, one multiplexer from the output.', size=8.8, color=GREY)

    # ---------------- 16:1 from five 4:1
    text(ax, 13.6, 19.0, '16:1 from five 4:1 multiplexers', ha='left', size=11.5, weight='bold')
    w4, h4 = 1.9, 3.1
    f1 = []
    for k in range(4):
        yc = 16.9 - 3.95 * k
        m = mux_box(ax, 15.6, yc, w4, h4, 4, out_label=None, sel_labels=['S1', 'S0'], sel_colors=[S1C, S0C], size=9, fc=LBLUE)
        for j, (px, py) in enumerate(m['ins']):
            wire(ax, [(px - 0.6, py), (px, py)])
            text(ax, px - 0.7, py, f'D{4 * k + j}', ha='right', size=7.5)
        f1.append(m)
    ym = sum(m['out'][1] for m in f1) / 4
    f2 = mux_box(ax, 21.2, ym, 2.0, 4.6, 4, out_label=None, sel_labels=['S3', 'S2'], sel_colors=[S3C, S2C], size=9, fc=LYEL, ec='#b8860b')
    dx = [1.5, 0.8, 0.8, 1.5]                                           # staircase routing: no wire crosses another
    for j in range(4):
        o, p = f1[j]['out'], f2['ins'][j]
        wire(ax, [o, (o[0] + dx[j], o[1]), (o[0] + dx[j], p[1]), p])
    wire(ax, [f2['out'], (f2['out'][0] + 0.8, f2['out'][1])])
    text(ax, f2['out'][0] + 0.9, f2['out'][1], 'Y', ha='left', size=10)
    text(ax, 19.6, 1.95, 'S1 S0 select inside a group of four; S3 S2 pick the group.\nInterchange the two pairs and the tree works only when S3S2 = S1S0: 4 of the 16 codes.', size=8.6, color=GREY)

    # ---------------- count table (lower left)
    text(ax, 0.2, 6.3, 'How many multiplexers? (N = number of data inputs)', ha='left', size=11, weight='bold')
    trows = [['N:1 multiplexer built from', 'levels, data side first', 'total']]
    for n, f_ in rows:
        lv, tot = tree_count(f_)
        kinds = sorted(set(f_), reverse=True)
        name = f'{n}:1 from ' + ' and '.join(f'{x}:1' for x in kinds)
        trows.append([name, ' + '.join(map(str, lv)), str(tot)])
    table(ax, 0.2, 5.8, [4.7, 4.0, 1.2], trows, row_h=0.56, size=8.6, aligns=['left', 'left', 'center'], fills={1: LBLUE, 3: LBLUE})
    text(ax, 0.2, 1.4, 'Shaded rows are the two trees drawn above.', ha='left', size=8.6, color=GREY)
    text(ax, 0.2, 0.9, 'With m:1 multiplexers only, N = m^k inputs need (N - 1)/(m - 1) of them.', ha='left', size=8.6, color=GREY)
    text(ax, 0.2, 0.4, 'Gate-O-Pedia p. 5.33: 32:1 from 2:1 needs 31.', ha='left', size=8.6, color=GREY)
    text(ax, 0.2, -0.1, 'Mixed sizes (128:1 = 8:1 and 2:1): 16 + 2 + 1 = 19; each level = previous count / its fan-in.', ha='left', size=8.6, color=GREY)
    save(fig, 'de06_mux_tree')


# ====================================================================================== 3. implementing a function with a multiplexer
def sym(d, name):
    return {'0': '0', '1': '1', 'x': name, "x'": name + "'"}[d]


def fig_mux_function():
    f = tuple(int(m in (1, 2, 6, 7)) for m in range(8))
    d_c = mux_inputs(f, 3, 2)
    d_b = mux_inputs(f, 3, 1)
    d_a = mux_inputs(f, 3, 0)
    assert d_c == ['x', "x'", '0', '1'] and d_b == ['x', "x'", 'x', 'x'] and d_a == ['0', "x'", '1', 'x']
    for dv, d in ((2, d_c), (1, d_b), (0, d_a)):
        assert mux_function(d, 3, dv) == f                              # each assignment really realises f
    P2 = tuple(int(m in (1, 3, 4, 11, 12, 13, 14, 15)) for m in range(16))
    d_p2 = mux_inputs(P2, 4, 3)
    assert d_p2 == ['x', 'x', "x'", '0', '0', 'x', '1', '1'] and mux_function(d_p2, 4, 3) == P2
    assert len(set(mux_function(d, 3, 2) for d in itertools.product(('0', '1', 'x', "x'"), repeat=4))) == 256 and 4 ** 4 == 256 and 4 ** 8 == 65536 and 3 ** 4 == 81

    fig, ax = plt.subplots(figsize=(12.6, 8.9))
    setup(ax, (0, 25.5), (-1.2, 16.4))
    # ---- (a) the residue method
    text(ax, 0.2, 15.9, '(a) the residue method: f = \u03a3m(1, 2, 6, 7), data variable C', ha='left', size=11, weight='bold')
    rows = [['A', 'B', 'C', 'f']] + [[str(m >> 2), str((m >> 1) & 1), str(m & 1), str(f[m])] for m in range(8)]
    rh = 0.56
    top = 15.1
    table(ax, 0.3, top, [0.9, 0.9, 0.9, 0.9], rows, row_h=rh, size=10, aligns=['center'] * 4, fills={1: LBLUE, 2: LBLUE, 5: LBLUE, 6: LBLUE})
    for k in range(4):
        y0 = top - (1 + 2 * k) * rh
        y1 = top - (3 + 2 * k) * rh
        line(ax, [(4.1, y0 - 0.06), (4.3, y0 - 0.06), (4.3, y1 + 0.06), (4.1, y1 + 0.06)], GREY, 1.2, 3)
        text(ax, 4.45, (y0 + y1) / 2, f'f = {sym(d_c[k], "C")}', ha='left', size=10.5, color=RED, weight='bold')
    text(ax, 0.3, top - 9 * rh - 0.55, 'Within each pair of rows A and B are fixed,\nso f depends on C only: it is one of\n0, 1, C and C\'.', ha='left', size=9.2, color=GREY, va='top')
    m4 = mux_box(ax, 10.6, 11.3, 2.2, 3.4, 4, labels=['I0', 'I1', 'I2', 'I3'], out_label=None, sel_labels=['A', 'B'], title='4:1', sel_colors=[GREEN, BLUE])
    for (px, py), d in zip(m4['ins'], d_c):
        wire(ax, [(px - 1.0, py), (px, py)])
        text(ax, px - 1.1, py, sym(d, 'C'), ha='right', size=10.5, color=RED, weight='bold')
    wire(ax, [m4['out'], (m4['out'][0] + 0.9, m4['out'][1])])
    text(ax, m4['out'][0] + 1.0, m4['out'][1], 'f', ha='left', size=11)
    text(ax, 11.7, 8.55, 'S1 = A, S0 = B', size=9.2, color=GREY)

    # ---- (b) the rule and the universality of the multiplexer
    text(ax, 15.6, 15.9, '(b) the rule', ha='left', size=11, weight='bold')
    table(ax, 15.6, 15.2, [2.3, 2.3, 2.6], [['f at C = 0', 'f at C = 1', 'data input'], ['0', '0', '0'], ['1', '1', '1'], ['0', '1', 'C'], ['1', '0', "C'"]],
          row_h=0.56, size=10, aligns=['center'] * 3, fills={3: LGREEN, 4: LGREEN})
    text(ax, 15.6, 11.95, 'One 2:1 multiplexer plus the constants 0 and 1 gives NOT, AND, OR, XOR:', ha='left', size=9.2, color=GREY)
    xs = [('NOT x', 'MUX(x; 1, 0)'), ('x AND y', 'MUX(x; 0, y)'), ('x OR y', 'MUX(x; y, 1)'), ('x XOR y', "MUX(x; y, y')")]
    xv = {'NOT x': lambda x, y: 1 - x, 'x AND y': lambda x, y: x & y, 'x OR y': lambda x, y: x | y, 'x XOR y': lambda x, y: x ^ y}
    mx = {'NOT x': lambda x, y: (1, 0), 'x AND y': lambda x, y: (0, y), 'x OR y': lambda x, y: (y, 1), 'x XOR y': lambda x, y: (y, 1 - y)}
    for nm, fn in xv.items():
        assert all((mx[nm](x, y)[x]) == fn(x, y) for x, y in ins_(2)), nm
    table(ax, 15.6, 11.55, [3.1, 4.0], [['function', 'multiplexer, select = x']] + [[a_, b_] for a_, b_ in xs], row_h=0.5, size=9.6, aligns=['left', 'left'])

    # ---- (c) the choice of data variable
    text(ax, 0.2, 7.55, '(c) the same f with a different data variable', ha='left', size=11, weight='bold')
    hdr = ['data variable', 'selects (MSB first)', 'I0', 'I1', 'I2', 'I3']
    table(ax, 0.3, 7.0, [3.0, 3.5, 1.1, 1.1, 1.1, 1.1],
          [hdr, ['C', 'A, B'] + [sym(d, 'C') for d in d_c], ['B', 'A, C'] + [sym(d, 'B') for d in d_b], ['A', 'B, C'] + [sym(d, 'A') for d in d_a]],
          row_h=0.56, size=10, aligns=['center'] * 6)
    text(ax, 0.3, 4.55, "All three realise f. Choose the variable whose data inputs need no inverter and\nfewest different wires; with C they are (C, C', 0, 1).", ha='left', size=9.2, color=GREY, va='top')
    text(ax, 0.3, 3.3, 'Counting (checked by trying every assignment)', ha='left', size=10, weight='bold')
    table(ax, 0.3, 2.95, [3.4, 3.0, 2.8, 3.0],
          [['multiplexer', 'data inputs from', 'assignments', 'functions obtained'], ['4:1 (3 variables)', "0, 1, C, C'", '4^4 = 256', 'all 256, each once'],
           ['8:1 (4 variables)', "0, 1, D, D'", '4^8 = 65,536', 'all 65,536, each once'], ['4:1, no inverter', '0, 1, C', '3^4 = 81', '81 of the 256']],
          row_h=0.5, size=9.2, aligns=['left', 'left', 'left', 'left'])
    text(ax, 0.3, 0.4, 'n variables need a 2^(n-1):1 multiplexer; the n-th variable, 0 and 1 feed its data inputs.', ha='left', size=9.0, color=GREY)

    # ---- (d) four variables
    text(ax, 14.3, 7.55, "(d) four variables, 8:1 multiplexer: F = \u03a3m(1, 3, 4, 11, 12, 13, 14, 15)", ha='left', size=10.6, weight='bold')
    rows4 = [['A B C', 'F at D=0', 'F at D=1', 'data input']]
    for k in range(8):
        rows4.append([f'{k >> 2}{(k >> 1) & 1}{k & 1}', str(P2[2 * k]), str(P2[2 * k + 1]), sym(d_p2[k], 'D')])
    table(ax, 14.3, 7.0, [1.6, 1.8, 1.8, 1.9], rows4, row_h=0.5, size=9.4, aligns=['center'] * 4, fills={k + 1: LGREEN for k in range(8) if d_p2[k] in ('x', "x'")})
    text(ax, 14.3, 1.95, "Selects A, B, C = S2, S1, S0; data inputs I0 to I7 = (D, D, D', 0, 0, D, 1, 1).", ha='left', size=9.2)
    text(ax, 14.3, 1.3, 'Shaded rows: the data input is D or D\' (F still depends on D there).', ha='left', size=8.8, color=GREY)
    save(fig, 'de06_mux_function')


# ====================================================================================== 4. the multiplexer questions of GATE 2020, 2022, 2023, 2026
def fig_pyq_mux():
    # ---- solve each question here (the same models as verify_de06.py section 9) and take the answers from the code
    f20 = {(P, Q, R): [R, 0, R, 1][2 * P + Q] for P, Q, R in ins_(3)}
    o20 = {'A': lambda P, Q, R: (P & Q) | ((1 - Q) & R), 'B': lambda P, Q, R: P | (Q & (1 - R)),
           'C': lambda P, Q, R: (P & (1 - Q) & R) | ((1 - P) & Q), 'D': lambda P, Q, R: (1 - Q) | (P & R)}
    r20 = [k for k, fn in o20.items() if all(fn(*b) == f20[b] for b in f20)]
    o22 = {'A': (0, 0, 1, 1), 'B': (1, 0, 1, 0), 'C': (0, 1, 1, 0), 'D': (1, 1, 0, 0)}
    r22 = [k for k, a in o22.items() if all(a[2 * C_ + D_] == (C_ ^ D_) for C_, D_ in ins_(2))]
    f23 = {(P, Q): (P if Q else 0) for P, Q in ins_(2)}
    o23 = {'A': lambda P, Q: P & Q, 'B': lambda P, Q: P | Q, 'C': lambda P, Q: 1 - (P & Q), 'D': lambda P, Q: 1 - (P | Q)}
    r23 = [k for k, fn in o23.items() if all(fn(*b) == f23[b] for b in f23)]
    f26 = {(x, y, z): [1, 0, 1, y][2 * x + z] for x, y, z in ins_(3)}
    o26 = {'A': lambda x, y, z: (x & z) | y, 'B': lambda x, y, z: (x & (1 - y)) | z, 'C': lambda x, y, z: (x & y) | (1 - z), 'D': lambda x, y, z: ((1 - x) & y) | (1 - z)}
    r26 = [k for k, fn in o26.items() if all(fn(*b) == f26[b] for b in f26)]
    assert (r20, r22, r23, r26) == (['A'], ['C'], ['A'], ['C'])         # = the official keys
    # what the three wrong options of 2022 Q19 realise
    cand = {'C': lambda C_, D_: C_, "D'": lambda C_, D_: 1 - D_, "C'": lambda C_, D_: 1 - C_}
    name22 = {k: [n for n, fn in cand.items() if all(a[2 * C_ + D_] == fn(C_, D_) for C_, D_ in ins_(2))][0] for k, a in o22.items() if k != 'C'}
    assert name22 == {'A': 'C', 'B': "D'", 'D': "C'"}

    fig, ax = plt.subplots(figsize=(12.6, 9.4))
    setup(ax, (0, 25.5), (-0.6, 18.2))
    GOOD, DIM = GREEN, GREY

    def options(x, y, items, good, size=9.4, dy=0.55):
        for i, (k, t) in enumerate(items):
            col = GOOD if k == good else DIM
            text(ax, x, y - i * dy, f'({k}) {t}' + ('    = official key' if k == good else ''), ha='left', size=size, color=col, weight='bold' if k == good else 'normal')

    # ------------------------------------------------ (a) 2020 Q10
    text(ax, 0.2, 17.7, '(a) GATE 2020 Q10: F = ?', ha='left', size=11, weight='bold')
    mx, my, mw, mh = 3.4, 14.3, 2.2, 3.6
    m = mux_box(ax, mx, my, mw, mh, 4, labels=['I0', 'I1', 'I2', 'I3'], out_label=None, sel_labels=['P', 'Q'], title='4:1', sel_colors=[GREEN, BLUE])
    for (px, py), d in zip(m['ins'], ['R', '0', 'R', '1']):
        wire(ax, [(px - 1.0, py), (px, py)])
        text(ax, px - 1.1, py, d, ha='right', size=10.5, color=RED, weight='bold')
    wire(ax, [m['out'], (m['out'][0] + 0.9, m['out'][1])])
    text(ax, m['out'][0] + 1.0, m['out'][1], 'F', ha='left', size=11)
    ex = mx + 0.35 * mw
    ey = my + mh / 2 - 0.16 * mh * 0.35
    wire(ax, [(ex, ey), (ex, ey + 0.5)])
    ax.add_patch(Circle((ex, ey + 0.585), 0.085, fc='white', ec=INK, lw=1.4, zorder=4))
    wire(ax, [(ex, ey + 0.67), (ex, ey + 1.0), (ex - 0.8, ey + 1.0)])
    text(ax, ex - 0.9, ey + 1.0, '0', ha='right', size=10.5, color=RED, weight='bold')
    text(ax, ex + 0.2, ey + 0.35, 'EN', ha='left', size=8.5, color=GREY)
    text(ax, 4.5, 11.45, 'EN is active LOW: the 0 on it enables the multiplexer', size=8.6, color=GREY)
    table(ax, 8.0, 17.0, [0.9, 0.9, 1.0], [['P', 'Q', 'F'], ['0', '0', 'R'], ['0', '1', '0'], ['1', '0', 'R'], ['1', '1', '1']], row_h=0.5, size=10, aligns=['center'] * 3)
    text(ax, 8.0, 14.2, "F = P'Q'R + PQ'R + PQ\n  = Q'R + PQ", ha='left', size=10, va='top')
    options(0.4, 10.6, [('A', "PQ + Q'R"), ('B', "P + QR'"), ('C', "PQ'R + P'Q"), ('D', "Q' + PR")], 'A')

    # ------------------------------------------------ (b) 2022 Q19
    text(ax, 13.2, 17.7, '(b) GATE 2022 Q19: output = C XOR D, find A0 to A3', ha='left', size=11, weight='bold')
    mx, my = 16.6, 14.3
    m = mux_box(ax, mx, my, mw, mh, 4, labels=['0', '1', '2', '3'], out_label=None, sel_labels=['C', 'D'], title='MUX', sel_colors=[GREEN, BLUE])
    for (px, py), nm in zip(m['ins'], ['A0', 'A1', 'A2', 'A3']):
        wire(ax, [(px - 1.0, py), (px, py)])
        text(ax, px - 1.1, py, nm, ha='right', size=10.5, color=RED, weight='bold')
    wire(ax, [m['out'], (m['out'][0] + 0.9, m['out'][1])])
    text(ax, m['out'][0] + 1.0, m['out'][1], 'OUTPUT', ha='left', size=10)
    text(ax, 17.7, 11.45, 'S1 = C, S0 = D', size=8.6, color=GREY)
    table(ax, 20.6, 17.0, [0.8, 0.8, 1.7, 1.2], [['C', 'D', 'C xor D', 'input'], ['0', '0', '0', 'A0'], ['0', '1', '1', 'A1'], ['1', '0', '1', 'A2'], ['1', '1', '0', 'A3']],
          row_h=0.5, size=9.6, aligns=['center'] * 4)
    text(ax, 20.6, 13.0, 'so A0 A1 A2 A3 = 0 1 1 0', ha='left', size=9.8, va='top')
    options(13.6, 10.6, [('A', 'A = 0 0 1 1:  output = C'), ('B', "A = 1 0 1 0:  output = D'"), ('C', 'A = 0 1 1 0:  output = C XOR D'), ('D', "A = 1 1 0 0:  output = C'")], 'C')

    # ------------------------------------------------ (c) 2023 Q23
    text(ax, 0.2, 8.3, '(c) GATE 2023 Q23: Y = ?', ha='left', size=11, weight='bold')
    mx, my, mw2, mh2 = 4.2, 5.7, 2.0, 2.3
    m = mux_box(ax, mx, my, mw2, mh2, 2, labels=['I0', 'I1'], out_label=None, sel_labels=['Q'], title='2:1', sel_colors=[BLUE])
    (p0x, p0y), (p1x, p1y) = m['ins']
    wire(ax, [(p0x - 0.9, p0y), (p0x, p0y)])
    text(ax, p0x - 1.0, p0y, '0 (ground)', ha='right', size=9.6, color=RED, weight='bold')
    wire(ax, [(p1x - 0.9, p1y), (p1x, p1y)])
    text(ax, p1x - 1.0, p1y, 'P', ha='right', size=10.5, color=RED, weight='bold')
    wire(ax, [m['out'], (m['out'][0] + 0.9, m['out'][1])])
    text(ax, m['out'][0] + 1.0, m['out'][1], 'Y', ha='left', size=11)
    text(ax, 8.4, 6.9, "Y = Q'\u00b70 + Q\u00b7P = PQ", ha='left', size=10.5)
    text(ax, 8.4, 6.2, 'Q = 0 selects I0 = 0, so Y = 0;\nQ = 1 selects I1, so Y = P.', ha='left', size=9.0, color=GREY, va='top')
    options(0.4, 2.55, [('A', 'Y = PQ  (AND)'), ('B', 'Y = P + Q  (OR)'), ('C', "Y = (PQ)'  (NAND)"), ('D', "Y = (P + Q)'  (NOR)")], 'A')

    # ------------------------------------------------ (d) 2026 Q48
    text(ax, 13.2, 8.3, '(d) GATE 2026 Q48: f(x, y, z) = ?', ha='left', size=11, weight='bold')
    mx, my = 16.6, 5.4
    m = mux_box(ax, mx, my, mw, mh, 4, labels=['I0', 'I1', 'I2', 'I3'], out_label=None, sel_labels=['x', 'z'], title='4:1', sel_colors=[GREEN, BLUE])
    (a0x, a0y), (a1x, a1y), (a2x, a2y), (a3x, a3y) = m['ins']
    bx = a0x - 0.75                                                         # the vertical wire tied to the 1
    wire(ax, [(a0x - 1.5, a0y), (a0x, a0y)])
    text(ax, a0x - 1.6, a0y, '1', ha='right', size=10.5, color=RED, weight='bold')
    wire(ax, [(bx, a0y), (bx, a2y), (a2x, a2y)])
    junction(ax, bx, a0y)
    hop = np.linspace(0, np.pi, 20)
    wire(ax, [(a1x - 1.5, a1y), (bx - 0.2, a1y)] + [(bx - 0.2 + 0.4 * t / np.pi, a1y + 0.22 * np.sin(t)) for t in hop] + [(bx + 0.2, a1y), (a1x, a1y)])
    text(ax, a1x - 1.6, a1y, '0', ha='right', size=10.5, color=RED, weight='bold')
    wire(ax, [(a3x - 1.5, a3y), (a3x, a3y)])
    text(ax, a3x - 1.6, a3y, 'y', ha='right', size=10.5, color=RED, weight='bold')
    wire(ax, [m['out'], (m['out'][0] + 0.9, m['out'][1])])
    text(ax, m['out'][0] + 1.0, m['out'][1], 'f', ha='left', size=11)
    text(ax, 17.7, 2.7, 'S1 = x, S0 = z;  the 0 wire hops over the vertical wire:\nno connection, and I2 is tied to the 1', size=8.4, color=GREY, va='top')
    table(ax, 21.4, 8.0, [0.8, 0.8, 1.0], [['x', 'z', 'f'], ['0', '0', '1'], ['0', '1', '0'], ['1', '0', '1'], ['1', '1', 'y']], row_h=0.46, size=9.6, aligns=['center'] * 3)
    text(ax, 21.4, 5.55, "f = z' + xyz\n  = xy + z'", ha='left', size=9.8, va='top')
    options(13.6, 1.45, [('A', 'xz + y'), ('B', "xy' + z"), ('C', "xy + z'"), ('D', "x'y + z'")], 'C', size=9.2, dy=0.45)
    save(fig, 'de06_pyq_mux')


# ====================================================================================== 5. the decoder at gate level
def dec_netlist(n):
    c = L.Circuit()
    A = c.bus('A', n)
    nA = [c.gate('NOT', a) for a in A]
    outs = [c.gate('AND', *[A[i] if (k >> i) & 1 else nA[i] for i in range(n)]) for k in range(1 << n)]
    return c, A, outs


def fig_decoder():
    # the numbers: every decoder output is a minterm and exactly one output is 1; the gate counts of the table
    cnt = {}
    for n in range(2, 6):
        c, A, outs = dec_netlist(n)
        for code in range(1 << n):
            v = c.eval(L.assign(A, code))
            assert [v[o] for o in outs] == [int(k == code) for k in range(1 << n)]
        cnt[n] = (dict(c.counts()), sum(len(i) for _, _, i in c.gates))
    assert cnt == {2: ({'NOT': 2, 'AND': 4}, 10), 3: ({'NOT': 3, 'AND': 8}, 27), 4: ({'NOT': 4, 'AND': 16}, 68), 5: ({'NOT': 5, 'AND': 32}, 165)}

    fig, ax = plt.subplots(figsize=(12.6, 8.6))
    setup(ax, (0, 25.5), (0.2, 17.0))
    text(ax, 0.2, 16.5, '(a) a 3:8 decoder: 3 NOT gates and 8 AND3 gates', ha='left', size=11, weight='bold')
    names = ['A2', 'A1', 'A0']
    rail = [15.3, 14.6, 13.9]
    xt = [2.0, 4.6, 7.2]
    xn = [2.4, 5.0, 7.6]
    xc = [3.9, 6.5, 9.1]
    x_and = 10.6
    ygate = [11.6 - 1.22 * k for k in range(8)]
    ins_pts = {}
    for k in range(8):
        pts, out = and_gate(ax, x_and, ygate[k], 3, w=1.0, h=0.9)
        ins_pts[k] = pts
        wire(ax, [out, (out[0] + 0.5, out[1])])
        bits = [(k >> 2) & 1, (k >> 1) & 1, k & 1]
        expr = ''.join(f'{nm}' + ('' if b else "'") for nm, b in zip(names, bits))
        text(ax, out[0] + 0.6, out[1], f'Y{k}', ha='left', size=10, weight='bold')
        text(ax, out[0] + 1.35, out[1], f'= m{k} = {expr}', ha='left', size=9, color=GREY)
    for i in range(3):
        wire(ax, [(0.9, rail[i]), (xt[i], rail[i])])
        text(ax, 0.8, rail[i], names[i], ha='right', size=10.5, weight='bold')
        junction(ax, xt[i], rail[i])
        a_, b_ = not_gate(ax, xn[i], rail[i])
        wire(ax, [(xt[i], rail[i]), (xn[i], rail[i])])
        wire(ax, [b_, (xc[i], rail[i])])
        low_t = max(k for k in range(8) if (k >> (2 - i)) & 1)           # the lowest gate that uses the true line
        low_c = max(k for k in range(8) if not (k >> (2 - i)) & 1)
        wire(ax, [(xt[i], rail[i]), (xt[i], ins_pts[low_t][i][1])], BLUE, 1.5)
        wire(ax, [(xc[i], rail[i]), (xc[i], ins_pts[low_c][i][1])], ORANGE, 1.5)
        for k in range(8):
            bit = (k >> (2 - i)) & 1
            xl = xt[i] if bit else xc[i]
            yy = ins_pts[k][i][1]
            wire(ax, [(xl, yy), ins_pts[k][i]], BLUE if bit else ORANGE, 1.2)
            junction(ax, xl, yy, BLUE if bit else ORANGE, 0.07)
    text(ax, 5.5, 2.15, 'blue: the true input lines;  orange: the complemented lines\n(a dot marks a connection, a plain crossing is not one)', size=8.8, color=GREY, va='top')

    # ---- (b) the one-hot matrix
    text(ax, 16.4, 16.5, '(b) exactly one output is 1', ha='left', size=11, weight='bold')
    x0, y0, cw, ch = 17.6, 15.3, 0.85, 0.62
    for k in range(8):
        text(ax, x0 + (k + 0.5) * cw, y0 + 0.35, f'Y{k}', size=8.8, weight='bold')
        text(ax, x0 - 0.15, y0 - (k + 0.5) * ch, f'{k >> 2}{(k >> 1) & 1}{k & 1}', ha='right', size=9.2)
        for j in range(8):
            on = (j == k)
            ax.add_patch(Rectangle((x0 + j * cw, y0 - (k + 1) * ch), cw, ch, fc=LGREEN if on else 'white', ec='#bbbbbb', lw=0.8, zorder=1))
            text(ax, x0 + (j + 0.5) * cw, y0 - (k + 0.5) * ch, '1' if on else '0', size=9.5, weight='bold' if on else 'normal', color=GREEN if on else '#999999')
    text(ax, x0 - 1.15, y0 + 0.35, 'A2A1A0', ha='right', size=8.8, weight='bold')
    text(ax, 16.4, y0 - 8 * ch - 0.55, 'Row k of the input code switches on output Y_k only:\nthe outputs are the 8 minterms of A2, A1, A0.', ha='left', size=9.0, color=GREY, va='top')

    # ---- (c) gate counts
    text(ax, 16.4, 8.4, '(c) cost of an n-input decoder', ha='left', size=11, weight='bold')
    rows = [['decoder', 'gates', 'gate inputs']]
    for n in range(2, 6):
        cn, gi = cnt[n]
        rows.append([f'{n}:{2 ** n}', f"{cn['AND']} AND{n} + {cn['NOT']} NOT", str(gi)])
    table(ax, 16.4, 7.9, [2.2, 3.7, 2.6], rows, row_h=0.58, size=9.6, aligns=['left', 'left', 'center'])
    text(ax, 16.4, 4.7, 'Cost grows as 2^n AND gates of n inputs each: a 5:32 decoder in one\nstage needs 32 five-input gates, which is why big decoders are\nbuilt in two levels from smaller ones (the next figures).', ha='left', size=9.0, color=GREY, va='top')
    save(fig, 'de06_decoder')


# ====================================================================================== 6. functions from a decoder
def fig_decoder_function():
    # numbers: the full adder from a decoder and two OR4 gates (13 gates, 35 gate inputs), the NAND form on an active-low decoder
    c, A, outs = dec_netlist(3)
    S = c.gate('OR', outs[1], outs[2], outs[4], outs[7])
    Co = c.gate('OR', outs[3], outs[5], outs[6], outs[7])
    assert all((lambda v: 2 * v[Co] + v[S] == x + y + z)(c.eval({'A2': x, 'A1': y, 'A0': z})) for x, y, z in ins_(3))
    assert (len(c.gates), sum(len(i) for _, _, i in c.gates)) == (13, 35)
    for code in range(8):
        yb = [0 if k == code else 1 for k in range(8)]
        assert (1 - min(yb[1], yb[2], yb[4], yb[7]) == int(code in (1, 2, 4, 7))) and (yb[3] == int(code != 3))
        assert (max(yb[1], yb[4], yb[6]) == 1)                           # the OR of any two different active-low outputs is constant 1

    fig, ax = plt.subplots(figsize=(12.6, 8.4))
    setup(ax, (0, 25.5), (0.0, 16.4))
    # ---------------- (a)
    text(ax, 0.2, 15.9, '(a) full adder from a 3:8 decoder and two OR gates', ha='left', size=11, weight='bold')
    ch_ = chip(ax, 2.0, 3.3, 2.6, 10.8, '3:8\ndecoder', left=['A2', 'A1', 'A0'], right=[f'Y{k}' for k in range(8)], size=9.4)
    for (px, py), nm in zip(ch_['L'], ['x', 'y', 'cin']):
        wire(ax, [(px - 0.7, py), (px, py)])
        text(ax, px - 0.8, py, nm, ha='right', size=10.5, weight='bold')
    pins = ch_['R']
    orS_in, orS_out = or_gate(ax, 11.6, 8.6, 4, w=1.2, h=1.5)
    orC_in, orC_out = or_gate(ax, 11.6, 4.6, 4, w=1.2, h=1.5)
    for in_pts, ks, col, xb0 in ((orS_in, (1, 2, 4, 7), BLUE, 7.0), (orC_in, (3, 5, 6, 7), RED, 8.9)):
        for j, k in enumerate(ks):
            xb = xb0 + 0.38 * j
            wire(ax, [pins[k], (xb, pins[k][1]), (xb, in_pts[j][1]), in_pts[j]], col, 1.4)
            junction(ax, xb, pins[k][1], col, 0.06)
    wire(ax, [orS_out, (orS_out[0] + 0.9, orS_out[1])])
    text(ax, orS_out[0] + 1.0, orS_out[1], "Sum = \u03a3m(1, 2, 4, 7)", ha='left', size=10, color=BLUE, weight='bold')
    wire(ax, [orC_out, (orC_out[0] + 0.9, orC_out[1])])
    text(ax, orC_out[0] + 1.0, orC_out[1], "Cout = \u03a3m(3, 5, 6, 7)", ha='left', size=10, color=RED, weight='bold')
    text(ax, 0.3, 2.45, 'Every output is a minterm, so any function is the OR of the lines of its minterms.\nThe adder: 1 decoder + 2 OR4 = 13 gates with 35 gate inputs\n(two half adders and an OR need only 5 gates).', ha='left', size=9.0, color=GREY, va='top')

    # ---------------- (b) active-low decoder, NAND
    text(ax, 14.9, 15.9, '(b) an ACTIVE-LOW decoder: use NAND for the ones', ha='left', size=11, weight='bold')
    ch2 = chip(ax, 16.4, 9.0, 2.4, 5.2, '3:8', left=['A2', 'A1', 'A0'], right=[f'Y{k}' for k in range(8)], size=8.6, right_bubbles=range(8))
    for (px, py), nm in zip(ch2['L'], ['A', 'B', 'C']):
        wire(ax, [(px - 0.6, py), (px, py)])
        text(ax, px - 0.7, py, nm, ha='right', size=10.5, weight='bold')
    p2 = ch2['R']
    n_in, n_out = and_gate(ax, 22.0, 10.0, 4, w=1.1, h=1.5, bubbled=True)
    for j, k in enumerate((1, 2, 4, 7)):
        xb = 20.2 + 0.32 * j
        wire(ax, [p2[k], (xb, p2[k][1]), (xb, n_in[j][1]), n_in[j]], BLUE, 1.4)
        junction(ax, xb, p2[k][1], BLUE, 0.06)
    wire(ax, [n_out, (n_out[0] + 0.7, n_out[1])])
    text(ax, n_out[0] + 0.8, n_out[1], "F = \u03a3m(1, 2, 4, 7)", ha='left', size=9.6, color=BLUE, weight='bold')
    wire(ax, [p2[3], (p2[3][0] + 6.3, p2[3][1])], RED, 1.4)
    text(ax, p2[3][0] + 6.4, p2[3][1], "h = Y3 = \u03a3m(0, 1, 2, 4, 5, 6, 7)", ha='left', size=9.4, color=RED, weight='bold')
    text(ax, 14.9, 7.75, "Output k is 0 when the code is k. The AND of lines T is 0 for every code in T,\nso NAND(Y_k for k in T) = \u03a3m(T).  A function with many ones is easier through\nits zeros: here m3 is the only zero, so h is the single line Y3 with no gate.", ha='left', size=9.0, color=GREY, va='top')
    text(ax, 14.9, 6.35, "Warning: the OR of two or more different active-low outputs is the\nconstant 1 (at most one of them is 0), so it is useless as a function.", ha='left', size=9.0, color=RED, va='top')
    # ---------------- (c) rule table
    rows = [['outputs', 'function f = \u03a3m(T), T = its minterms', 'gate'],
            ['active high', 'the lines Y_k with k in T', 'OR'], ['active high', 'the lines with k not in T  (gives f)', 'NOR'],
            ['active low', 'the lines Y_k with k in T', 'NAND'], ['active low', 'the lines with k not in T  (gives f)', 'AND']]
    table(ax, 14.9, 3.9, [2.3, 6.6, 1.3], rows, row_h=0.55, size=9.2, aligns=['left', 'left', 'center'])
    save(fig, 'de06_decoder_function')


# ====================================================================================== 7. cascading 74138-type decoders
def fig_decoder_cascade():
    wiring = [('1', 'S4', 'S3'), ('S3', 'S4', '0'), ('S4', '0', 'S3'), ('S4', '~S3', '0')]     # (G1, G2A, G2B) of chips 0..3
    ok24 = ok32 = True
    for code in range(32):
        s4, s3, rest = (code >> 4) & 1, (code >> 3) & 1, code & 7
        outs = []
        for g1, g2a, g2b in wiring:
            val = {'1': 1, '0': 0, 'S4': s4, 'S3': s3, '~S4': 1 - s4, '~S3': 1 - s3}
            outs += hc138(val[g1], val[g2a], val[g2b], (rest >> 2) & 1, (rest >> 1) & 1, rest & 1)
        ok32 &= outs == [0 if k == code else 1 for k in range(32)]
        ok24 &= (outs[:24] == [0 if k == code else 1 for k in range(24)]) if code < 24 else all(o == 1 for o in outs[:24])
    assert ok32 and ok24
    assert sum(w.count('~') if isinstance(w, str) else 0 for chip_w in wiring for w in chip_w) == 1      # one inverter, on chip 3 only
    assert not any('~' in w for chip_w in wiring[:3] for w in chip_w)                                    # chips 0-2: no inverter (24 lines)

    fig, ax = plt.subplots(figsize=(12.6, 8.2))
    setup(ax, (0, 25.5), (0.6, 15.6))
    text(ax, 0.2, 15.1, '(a) a 32-line decoder from four 3:8 decoders with enables (74138 type: outputs and G2A, G2B are active low)', ha='left', size=11, weight='bold')
    xs = [1.9, 8.1, 14.3, 21.0]
    ybot, hh, ww = 6.6, 6.0, 2.4
    for c_, (x, (g1, g2a, g2b)) in enumerate(zip(xs, wiring)):
        ch_ = chip(ax, x, ybot, ww, hh, f'chip {c_}', left=['A', 'B', 'C', 'G2A', 'G2B', 'G1'], right=[f'Y{k}' for k in range(8)], size=8.6,
                   left_bubbles=(3, 4), right_bubbles=range(8))
        for i, nm in enumerate(['A0', 'A1', 'A2']):
            px, py = ch_['L'][i]
            text(ax, px - 0.1, py, nm, ha='right', size=9, color=GREY)
        for i, sig in ((3, g2a), (4, g2b), (5, g1)):
            px, py = ch_['L'][i]
            if sig.startswith('~'):
                n_in, n_out = not_gate(ax, px - 2.1, py)
                wire(ax, [n_out, (px, py)])
                text(ax, n_in[0] - 0.1, n_in[1], sig[1:], ha='right', size=10, color=RED, weight='bold')
            else:
                text(ax, px - 0.1, py, sig, ha='right', size=10, color=RED if sig in ('S4', 'S3') else INK, weight='bold')
        for k in range(8):
            px, py = ch_['R'][k]
            text(ax, px + 0.1, py, str(8 * c_ + k), ha='left', size=7.6, color=BLUE)
        text(ax, x + ww / 2, ybot - 0.65, f'lines {8 * c_}\u2013{8 * c_ + 7}', size=9.6, color=BLUE, weight='bold')
    text(ax, 0.4, 14.0, "A, B, C of every chip are wired to A0, A1, A2.   S4 S3 are the two upper address bits.   Blue numbers: the line number 0 to 31.", ha='left', size=9.2, color=GREY)

    # ---- the wiring table
    text(ax, 0.2, 5.0, '(b) which chip is enabled', ha='left', size=11, weight='bold')
    rows = [['chip', 'G1', 'G2A', 'G2B', 'enabled when'],
            ['0', '1', 'S4', 'S3', 'S4 = 0 and S3 = 0'], ['1', 'S3', 'S4', '0', 'S4 = 0 and S3 = 1'],
            ['2', 'S4', '0', 'S3', 'S4 = 1 and S3 = 0'], ['3', 'S4', "S3'", '0', 'S4 = 1 and S3 = 1   (needs the inverter)']]
    table(ax, 0.3, 4.5, [1.4, 1.4, 1.4, 1.4, 6.8], rows, row_h=0.56, size=9.6, aligns=['center'] * 4 + ['left'], fills={4: LRED, 1: LGREEN, 2: LGREEN, 3: LGREEN})
    text(ax, 14.0, 4.9, 'What the exhaustive search over all wirings shows', ha='left', size=10.4, weight='bold')
    text(ax, 14.0, 4.35, '24 lines = chips 0, 1, 2:  no inverter (G1 takes a true signal,\nG2A, G2B take a true signal or 0).\n32 lines = four chips: one inverter, because S4 AND S3 both\ntrue needs one of them on an active-LOW enable pin.', ha='left', size=9.2, va='top')
    text(ax, 14.0, 2.3, 'Simulated on all 32 codes: only the selected line is low.\nWith S4 S3 = 11 the first three chips leave all 24 lines high.', ha='left', size=9.0, color=GREY, va='top')
    save(fig, 'de06_decoder_cascade')


# ====================================================================================== 8. the demultiplexer
def fig_demux():
    # numbers: 1:4 demultiplexer = decoder with enable (the enable is the data input); a MUX followed by a DEMUX
    c = L.Circuit()
    S = c.bus('S', 2)
    d = c.input('D')
    nS = [c.gate('NOT', a) for a in S]
    ys = [c.gate('AND', S[1] if (k >> 1) & 1 else nS[1], S[0] if k & 1 else nS[0], d) for k in range(4)]
    for code in range(4):
        for dv in (0, 1):
            v = c.eval({**L.assign(S, code), 'D': dv})
            assert [v[o] for o in ys] == [dv if k == code else 0 for k in range(4)]
    assert dict(c.counts()) == {'NOT': 2, 'AND': 4}
    same = sum(1 for sel in range(4) for x in ins_(4) if [(x[sel] if k == sel else 0) for k in range(4)] == list(x))
    assert same == 8

    fig, ax = plt.subplots(figsize=(12.6, 10.0))
    setup(ax, (0, 25.5), (-4.8, 16.2))
    text(ax, 0.2, 15.7, '(a) a 1:4 demultiplexer is a decoder whose enable is the data input', ha='left', size=11, weight='bold')
    names = ['S1', 'S0']
    rail = [14.6, 13.9, 13.2]
    xt, xn, xc = [2.0, 4.6], [2.4, 5.0], [3.9, 6.5]
    xd = 7.4
    x_and = 9.0
    yg = [10.8 - 1.25 * k for k in range(4)]
    pts = []
    for k in range(4):
        ip, op = and_gate(ax, x_and, yg[k], 3, w=1.0, h=0.9)
        pts.append(ip)
        wire(ax, [op, (op[0] + 0.5, op[1])])
        sel = f"{'S1' if (k >> 1) & 1 else "S1'"}{'S0' if k & 1 else "S0'"}"
        text(ax, op[0] + 0.6, op[1], f'Y{k}', ha='left', size=10, weight='bold')
        text(ax, op[0] + 1.3, op[1], f'= D\u00b7{sel}', ha='left', size=9.2, color=GREY)
    for i in range(2):
        wire(ax, [(0.9, rail[i]), (xt[i], rail[i])])
        text(ax, 0.8, rail[i], names[i], ha='right', size=10.5, weight='bold')
        junction(ax, xt[i], rail[i])
        a_, b_ = not_gate(ax, xn[i], rail[i])
        wire(ax, [(xt[i], rail[i]), (xn[i], rail[i])])
        wire(ax, [b_, (xc[i], rail[i])])
        low_t = max(k for k in range(4) if (k >> (1 - i)) & 1)
        low_c = max(k for k in range(4) if not (k >> (1 - i)) & 1)
        wire(ax, [(xt[i], rail[i]), (xt[i], pts[low_t][i][1])], BLUE, 1.5)
        wire(ax, [(xc[i], rail[i]), (xc[i], pts[low_c][i][1])], ORANGE, 1.5)
        for k in range(4):
            bit = (k >> (1 - i)) & 1
            xl = xt[i] if bit else xc[i]
            wire(ax, [(xl, pts[k][i][1]), pts[k][i]], BLUE if bit else ORANGE, 1.2)
            junction(ax, xl, pts[k][i][1], BLUE if bit else ORANGE, 0.07)
    wire(ax, [(0.9, rail[2]), (xd, rail[2])], GREEN, 1.8)
    text(ax, 0.8, rail[2], 'D (data)', ha='right', size=10.5, weight='bold', color=GREEN)
    wire(ax, [(xd, rail[2]), (xd, pts[3][2][1])], GREEN, 1.8)
    for k in range(4):
        wire(ax, [(xd, pts[k][2][1]), pts[k][2]], GREEN, 1.4)
        junction(ax, xd, pts[k][2][1], GREEN, 0.07)
    text(ax, 0.3, 5.9, 'The select code chooses which AND gate lets D through;\nthe other three outputs stay 0.  With D tied to 1 the circuit is the 2:4 decoder.', ha='left', size=9.2, color=GREY, va='top')

    text(ax, 15.2, 15.7, '(b) function table', ha='left', size=11, weight='bold')
    rows = [['S1', 'S0', 'Y0', 'Y1', 'Y2', 'Y3']] + [[str(k >> 1), str(k & 1)] + ['D' if j == k else '0' for j in range(4)] for k in range(4)]
    table(ax, 15.2, 15.0, [1.0, 1.0, 1.3, 1.3, 1.3, 1.3], rows, row_h=0.6, size=10.4, aligns=['center'] * 6, fills={1: LBLUE, 3: LBLUE})
    text(ax, 15.2, 11.65, 'Y_k = D when the select code is k, and 0 otherwise.\nOne data input, n select lines, 2^n outputs.', ha='left', size=9.4, va='top')
    text(ax, 15.2, 9.9, 'Other 1:N demultiplexers: 1:8 = decoder 3:8 with enable (3 selects),\n1:16 = decoder 4:16 with enable (4 selects).', ha='left', size=9.0, color=GREY, va='top')

    # ---- (c) multiplexer + demultiplexer link (time-division multiplexing)
    text(ax, 0.2, 2.9, '(c) a multiplexer and a demultiplexer sharing one line (the idea of time-division multiplexing)', ha='left', size=11, weight='bold')
    xm, xd2, yb, hh = 3.4, 13.2, -2.6, 3.8
    cm = chip(ax, xm, yb, 3.4, hh, None, left=['I0', 'I1', 'I2', 'I3'], right=['Y'], bottom=['S1', 'S0'], size=9.4, fc=LBLUE, ec=BLUE)
    cd = chip(ax, xd2, yb, 3.4, hh, None, left=['D'], right=['Y0', 'Y1', 'Y2', 'Y3'], bottom=['S1', 'S0'], size=9.4, fc=LGREEN, ec=GREEN)
    text(ax, xm + 1.7, yb + hh - 0.4, 'MUX 4:1', size=10, weight='bold', color=BLUE, z=5)
    text(ax, xd2 + 1.7, yb + hh - 0.4, 'DEMUX 1:4', size=10, weight='bold', color=GREEN, z=5)
    for i, (px, py) in enumerate(cm['L']):
        wire(ax, [(px - 0.7, py), (px, py)])
        text(ax, px - 0.8, py, f'X{i}', ha='right', size=10, weight='bold')
    wire(ax, [cm['R'][0], cd['L'][0]], INK, 2.2)
    text(ax, (cm['R'][0][0] + cd['L'][0][0]) / 2, cm['R'][0][1] + 0.35, 'one shared line', size=9.4, color=GREY)
    for i, (px, py) in enumerate(cd['R']):
        wire(ax, [(px, py), (px + 0.7, py)])
        text(ax, px + 0.8, py, f'Z{i}', ha='left', size=10, weight='bold')
    for i, (col, y_bus, nm) in enumerate(((GREEN, -3.7, 'S1'), (BLUE, -4.2, 'S0'))):
        x1, x2 = cm['B'][i][0], cd['B'][i][0]
        wire(ax, [cm['B'][i], (x1, y_bus), (x2, y_bus), cd['B'][i]], col, 1.5)
        junction(ax, x1, y_bus, col, 0.07)
        junction(ax, x2, y_bus, col, 0.07)
        text(ax, x1 - 0.2, y_bus, nm, ha='right', size=9.6, color=col, weight='bold')
    text(ax, 18.6, 1.0, "With select code k the output Z_k equals X_k\nand the other three outputs are 0.\n\nThe pair reproduces all four inputs in only 8 of the\n64 (select, inputs) cases, so the select lines are\nstepped by a counter and each output is held\nbetween its turns: time-division multiplexing.", ha='left', size=9.2, va='top')
    save(fig, 'de06_demux')


# ====================================================================================== 9. the simple (octal) encoder
def fig_encoder():
    cols = {'A': (4, 5, 6, 7), 'B': (2, 3, 6, 7), 'C': (1, 3, 5, 7)}
    onehot = [tuple(int(k == i) for k in range(8)) for i in range(8)]
    assert [enc8(d) for d in onehot] == list(range(8)) and enc8((0,) * 8) == 0
    pairs = list(itertools.combinations(range(8), 2))
    res2 = {(i, j): enc8(tuple(int(k in (i, j)) for k in range(8))) for i, j in pairs}
    bad = [(i, j) for (i, j), o in res2.items() if o not in (i, j)]
    assert (len(pairs), sum(1 for (i, j), o in res2.items() if o == j), len(bad), res2[(3, 5)]) == (28, 19, 9, 7)
    assert (sum(1 for d in ins_(8) if sum(d) == 1), sum(1 for d in ins_(8) if sum(d) == 0), sum(1 for d in ins_(8) if sum(d) >= 2)) == (8, 1, 247)

    fig, ax = plt.subplots(figsize=(12.6, 8.0))
    setup(ax, (0, 25.5), (1.4, 16.2))
    text(ax, 0.2, 15.7, '(a) octal-to-binary encoder = three OR gates (an OR plane)', ha='left', size=11, weight='bold')
    ytop, dy = 13.6, 0.95
    xl, xr = 2.4, 10.0
    xc = {'A': 5.3, 'B': 7.0, 'C': 8.7}
    for k in range(8):
        y = ytop - k * dy
        wire(ax, [(xl, y), (xr, y)], BLUE if k else GREY, 1.4)
        text(ax, xl - 0.15, y, f'D{k}', ha='right', size=10, weight='bold')
    text(ax, xl - 0.15, ytop + 0.65, 'inputs', ha='right', size=9, color=GREY)
    for nm, x in xc.items():
        y_end = ytop - 7 * dy - 0.55
        wire(ax, [(x, ytop + 0.45), (x, y_end)], RED, 1.8)
        text(ax, x, ytop + 0.8, nm, size=11, weight='bold', color=RED)
        for k in cols[nm]:
            dot(ax, x, ytop - k * dy, INK, 0.11)
        block(ax, x, y_end - 0.35, 1.1, 0.7, 'OR', fc=LRED, ec=RED, size=9.4)
        wire(ax, [(x, y_end - 0.7), (x, y_end - 1.15)], RED, 1.4)
    text(ax, 0.3, 4.2, "A = D4 + D5 + D6 + D7     B = D2 + D3 + D6 + D7     C = D1 + D3 + D5 + D7", ha='left', size=9.4)
    text(ax, 0.3, 3.55, 'D0 is not wired: its code 000 is also the code of "no input", so a valid\nbit (or a priority encoder) is needed to tell them apart.', ha='left', size=9.0, color=GREY, va='top')

    # ---- (b) two lines active
    text(ax, 13.8, 15.7, '(b) two lines active: the codes are OR-ed', ha='left', size=11, weight='bold')
    text(ax, 13.8, 14.75, 'D3 and D5:   011  OR  101  =  111  = 7,  which is neither 3 nor 5', ha='left', size=10, color=RED, weight='bold')
    text(ax, 13.8, 14.05, 'Of the 28 pairs, the output is the code of the higher line in 19\n(its code contains the lower code); it names neither line in 9:', ha='left', size=9.4, va='top')
    items = [f'D{i}, D{j}  \u2192  {res2[(i, j)]}' for i, j in bad]
    for n_, it in enumerate(items):
        text(ax, 14.2 + 3.7 * (n_ % 3), 12.2 - 0.62 * (n_ // 3), it, ha='left', size=9.6)
    text(ax, 13.8, 9.8, '(b) is the reason for the priority encoder: it first\nchooses ONE line (the highest) and then encodes it.', ha='left', size=9.4, color=GREY, va='top')

    text(ax, 13.8, 8.0, '(c) the 256 input patterns of an 8-line encoder', ha='left', size=11, weight='bold')
    table(ax, 13.8, 7.4, [5.8, 2.2, 2.4], [['pattern', 'how many', 'output'], ['exactly one line active', '8', 'its code'], ['no line active', '1', '000 (looks like D0)'], ['two or more lines active', '247', 'OR of the codes']],
          row_h=0.58, size=9.4, aligns=['left', 'center', 'left'], fills={3: LRED})
    save(fig, 'de06_encoder')


# ====================================================================================== 10. the priority encoder
def fig_priority():
    # the equations of Gate-O-Pedia p. 5.40 on all 15 non-zero inputs, and the five gates
    for d3, d2, d1, d0 in ins_(4):
        code, v = pe4(d3, d2, d1, d0)
        A_, B_, V_ = d3 | d2, d3 | ((1 - d2) & d1), d3 | d2 | d1 | d0
        assert v == V_ and (not v or 2 * A_ + B_ == code)
    c = L.Circuit()
    d3, d2, d1, d0 = (c.input(n) for n in ('D3', 'D2', 'D1', 'D0'))
    c.gate('OR', d3, d2), c.gate('OR', d3, c.gate('AND', c.gate('NOT', d2), d1)), c.gate('OR', d3, d2, d1, d0)
    assert (len(c.gates), dict(c.counts())) == (5, {'OR': 3, 'NOT': 1, 'AND': 1})
    # GATE 2024 Q40: AB = 00, 01, 10, 11 for D3, D2, D1, D0
    code24 = {3: 0, 2: 1, 1: 2, 0: 3}
    spec = {}
    for m in range(1, 16):
        hi, _ = pe4((m >> 3) & 1, (m >> 2) & 1, (m >> 1) & 1, m & 1)
        spec[m] = code24[hi] & 1
    def bit(m, i):
        return (m >> i) & 1
    opts = {'A': (lambda m: (1 - bit(m, 3)) & (1 - bit(m, 2)), "D3'D2'"),
            'B': (lambda m: ((1 - bit(m, 3)) & bit(m, 2)) | ((1 - bit(m, 3)) & (1 - bit(m, 1))), "D3'D2 + D3'D1'"),
            'C': (lambda m: (bit(m, 3) & (1 - bit(m, 2))) | ((1 - bit(m, 3)) & bit(m, 1)), "D3D2' + D3'D1"),
            'D': (lambda m: (1 - bit(m, 3)) & (1 - bit(m, 1)), "D3'D1'")}
    good = [k for k, (fn, _) in opts.items() if all(fn(m) == spec[m] for m in spec)]
    assert good == ['B']
    first_fail = {k: next(m for m in range(1, 16) if fn(m) != spec[m]) for k, (fn, _) in opts.items() if k != 'B'}
    assert first_fail == {'A': 2, 'C': 1, 'D': 6}                         # worked by hand: A fails at 0010, C at 0001, D at 0110

    fig, ax = plt.subplots(figsize=(12.6, 9.2))
    setup(ax, (0, 25.5), (3.2, 17.8))
    text(ax, 0.2, 17.3, '(a) 4-input priority encoder: D3 has the highest priority', ha='left', size=11, weight='bold')
    rows = [['D3', 'D2', 'D1', 'D0', 'A', 'B', 'V'], ['0', '0', '0', '0', '0', '0', '0'], ['0', '0', '0', '1', '0', '0', '1'], ['0', '0', '1', 'x', '0', '1', '1'],
            ['0', '1', 'x', 'x', '1', '0', '1'], ['1', 'x', 'x', 'x', '1', '1', '1']]
    table(ax, 0.3, 16.6, [0.85] * 7, rows, row_h=0.55, size=9.8, aligns=['center'] * 7, fills={5: LBLUE, 3: LBLUE})
    text(ax, 7.2, 16.1, "A = D3 + D2", ha='left', size=10.4, weight='bold')
    text(ax, 7.2, 15.45, "B = D3 + D2'D1", ha='left', size=10.4, weight='bold')
    text(ax, 7.2, 14.8, "V = D3 + D2 + D1 + D0", ha='left', size=10.4, weight='bold')
    text(ax, 7.2, 14.0, 'A B is the code of the HIGHEST active input;\nV = 1 says that some input is active.', ha='left', size=9.0, color=GREY, va='top')
    text(ax, 0.3, 12.95, 'All-zero input and D0 alone both give A B = 00: only V (0 or 1) tells them apart.', ha='left', size=9.2, color=GREY)

    text(ax, 0.2, 12.3, '(b) the five gates (checked on all 15 non-zero inputs)', ha='left', size=11, weight='bold')
    xs = {'D3': 1.4, 'D2': 2.2, 'D1': 3.0, 'D0': 3.8}
    low = {'D3': 5.125, 'D2': 4.775, 'D1': 4.425, 'D0': 4.075}
    for nm, x in xs.items():
        wire(ax, [(x, 11.5), (x, low[nm])], BLUE, 1.5)
        text(ax, x, 11.8, nm, size=10, weight='bold')

    def tap(nm, y, to):
        wire(ax, [(xs[nm], y), to], BLUE, 1.3)
        junction(ax, xs[nm], y, BLUE, 0.07)
    oa_in, oa_out = or_gate(ax, 6.2, 10.0, 2)
    tap('D3', oa_in[0][1], oa_in[0])
    tap('D2', oa_in[1][1], oa_in[1])
    n_in, n_out = not_gate(ax, 4.4, 7.325)
    tap('D2', 7.325, n_in)
    an_in, an_out = and_gate(ax, 6.2, 7.1, 2)
    wire(ax, [n_out, an_in[0]])
    tap('D1', an_in[1][1], an_in[1])
    ob_in, ob_out = or_gate(ax, 8.6, 8.1, 2)
    tap('D3', ob_in[0][1], ob_in[0])
    wire(ax, [an_out, (an_out[0] + 0.5, an_out[1]), (an_out[0] + 0.5, ob_in[1][1]), ob_in[1]])
    ov_in, ov_out = or_gate(ax, 6.2, 4.6, 4, w=1.2, h=1.5)
    for j, nm in enumerate(('D3', 'D2', 'D1', 'D0')):
        tap(nm, ov_in[j][1], ov_in[j])
    wire(ax, [oa_out, (oa_out[0] + 0.7, oa_out[1])])
    text(ax, oa_out[0] + 0.8, oa_out[1], 'A', ha='left', size=11, weight='bold')
    wire(ax, [ob_out, (ob_out[0] + 0.7, ob_out[1])])
    text(ax, ob_out[0] + 0.8, ob_out[1], 'B', ha='left', size=11, weight='bold')
    wire(ax, [ov_out, (ov_out[0] + 0.7, ov_out[1])])
    text(ax, ov_out[0] + 0.8, ov_out[1], 'V', ha='left', size=11, weight='bold')
    text(ax, 0.3, 3.5, '3 OR + 1 AND + 1 NOT = 5 gates', ha='left', size=9.4, color=GREY)

    # ---- (c) GATE 2024 Q40
    text(ax, 14.0, 17.3, '(c) GATE 2024 Q40: code A B = 00, 01, 10, 11 for D3, D2, D1, D0;  B = ?', ha='left', size=11, weight='bold')
    kx, ky, cs = 16.0, 15.4, 1.1
    rl, cl = ['00', '01', '11', '10'], ['00', '01', '11', '10']
    text(ax, kx - 0.15, ky + 0.3, 'D3D2 \\ D1D0', ha='right', size=9, color=GREY)
    for r in range(4):
        text(ax, kx - 0.2, ky - (r + 0.5) * cs, rl[r], ha='right', size=9.6, weight='bold')
        for cc in range(4):
            m = (int(rl[r][0]) << 3) | (int(rl[r][1]) << 2) | (int(cl[cc][0]) << 1) | int(cl[cc][1])
            val = 'x' if m == 0 else str(spec[m])
            ax.add_patch(Rectangle((kx + cc * cs, ky - (r + 1) * cs), cs, cs, fc=LYEL if val == '1' else 'white', ec='#999999', lw=1.0, zorder=1))
            text(ax, kx + (cc + 0.5) * cs, ky - (r + 0.5) * cs, val, size=11, weight='bold' if val == '1' else 'normal', color='#222222' if val != 'x' else GREY)
    for cc in range(4):
        text(ax, kx + (cc + 0.5) * cs, ky + 0.3, cl[cc], size=9.6, weight='bold')
    ax.add_patch(FancyBboxPatch((kx + 0.05, ky - 2 * cs + 0.05), 4 * cs - 0.1, cs - 0.1, boxstyle='round,pad=0.02,rounding_size=0.25', fc='none', ec=RED, lw=2.0, zorder=6))
    ax.add_patch(FancyBboxPatch((kx + 0.14, ky - 2 * cs + 0.14), 2 * cs - 0.28, 2 * cs - 0.28, boxstyle='round,pad=0.02,rounding_size=0.25', fc='none', ec=BLUE, lw=2.0, ls='--', zorder=6))
    text(ax, kx + 4.6 * cs, ky - 1.5 * cs, "D3'D2", ha='left', size=10, color=RED, weight='bold')
    text(ax, kx + 4.6 * cs, ky - 0.5 * cs, "D3'D1'", ha='left', size=10, color=BLUE, weight='bold')
    text(ax, 14.0, 10.3, "x = all-zero input (no valid code: don't care).\nB = D3'D2 + D3'D1'", ha='left', size=9.8, va='top')

    rows_o = [['option', 'expression', 'checked on the 15 non-zero inputs']]
    for k, (fn, ex) in opts.items():
        if k == 'B':
            rows_o.append([f'({k})', ex, 'correct: the official key'])
        else:
            m = first_fail[k]
            rows_o.append([f'({k})', ex, f'wrong at D3D2D1D0 = {m:04b}  (needs B = {spec[m]})'])
    table(ax, 14.0, 8.7, [1.4, 3.6, 6.4], rows_o, row_h=0.6, size=9.4, aligns=['center', 'left', 'left'], fills={2: LGREEN})
    text(ax, 14.0, 5.6, "(A) is the expression for A, the OTHER code bit.\n(D) is only one of the two product terms of B.", ha='left', size=9.0, color=GREY, va='top')
    save(fig, 'de06_priority')


# ====================================================================================== 11. larger priority encoders
def fig_priority_cascade():
    ok = True
    for n_ in range(1 << 16):
        x = [(n_ >> i) & 1 for i in range(16)]
        ok &= pe16_built(x) == pe_n(x)
        active = [i for i in range(16) if x[i] == 0]                    # for the 148 cascade the inputs are active LOW
        A3, A2, A1, A0, GS = cascade16(x)
        code = ((1 - A3) << 3) | ((1 - A2) << 2) | ((1 - A1) << 1) | (1 - A0)
        ok &= ((GS == 0) and (code == max(active))) if active else (GS == 1)
    assert ok                                                             # both constructions correct on all 65,536 inputs
    assert tree_count([4, 4, 4])[1] == 21

    fig, ax = plt.subplots(figsize=(12.6, 8.8))
    setup(ax, (0, 29.5), (-1.9, 15.8))
    # ---------------- (a) 16:4 from five 4:2 priority encoders and a 2-bit 4:1 multiplexer
    text(ax, 0.2, 15.3, '(a) 16 inputs: five 4-input encoders and a 2-bit 4:1 multiplexer', ha='left', size=11, weight='bold')
    ys = [11.2, 7.9, 4.6, 1.3]
    ww, hh = 2.4, 2.6
    for r, g in enumerate((3, 2, 1, 0)):
        pins = [f'I{4 * g + 3 - j}' for j in range(4)]
        ch_ = chip(ax, 1.6, ys[r], ww, hh, None, left=pins, right=['Q', 'V'], size=8.8, fc=LBLUE, ec=BLUE)
        text(ax, 1.6 + ww / 2, ys[r] + hh + 0.22, f'PE {g}', size=9.4, weight='bold', color=BLUE)
        qx, qy = ch_['R'][0]
        vx, vy = ch_['R'][1]
        wire(ax, [(qx, qy), (qx + 1.3, qy)], BLUE, 1.6)
        text(ax, qx + 1.4, qy, f'Q{g}', ha='left', size=9.6, weight='bold', color=BLUE)
        wire(ax, [(vx, vy), (vx + 1.3, vy)], RED, 1.6)
        text(ax, vx + 1.4, vy, f'V{g}', ha='left', size=9.6, weight='bold', color=RED)
    # fifth encoder: looks at the four valid bits
    pe5 = chip(ax, 9.6, 8.6, 2.6, 3.2, 'PE 4', left=['V3', 'V2', 'V1', 'V0'], right=['G', 'V'], size=9.2, fc=LRED, ec=RED)
    for pnt, nm in zip(pe5['L'], ['V3', 'V2', 'V1', 'V0']):
        wire(ax, [(pnt[0] - 0.55, pnt[1]), pnt], RED, 1.6)
        text(ax, pnt[0] - 0.65, pnt[1], nm, ha='right', size=9.6, weight='bold', color=RED)
    gx, gy = pe5['R'][0]
    vx5, vy5 = pe5['R'][1]
    wire(ax, [(gx, gy), (gx + 1.2, gy)], GREEN, 1.8)
    text(ax, gx + 1.3, gy, 'A3 A2', ha='left', size=9.6, weight='bold', color=GREEN)
    wire(ax, [(vx5, vy5), (vx5 + 1.2, vy5)], RED, 1.8)
    text(ax, vx5 + 1.3, vy5, 'V', ha='left', size=9.6, weight='bold', color=RED)
    m2 = mux_box(ax, 9.9, 4.3, 2.2, 3.6, 4, labels=['Q3', 'Q2', 'Q1', 'Q0'], out_label=None, sel_labels=['', ''], title='4:1', size=9.2)
    for pnt, nm in zip(m2['ins'], ['Q3', 'Q2', 'Q1', 'Q0']):
        wire(ax, [(pnt[0] - 0.7, pnt[1]), pnt], BLUE, 1.6)
        text(ax, pnt[0] - 0.8, pnt[1], nm, ha='right', size=9.6, weight='bold', color=BLUE)
    wire(ax, [m2['out'], (m2['out'][0] + 1.0, m2['out'][1])], BLUE, 1.8)
    text(ax, m2['out'][0] + 1.1, m2['out'][1], 'A1 A0', ha='left', size=9.6, weight='bold', color=BLUE)
    ybus = m2['sel'][0][1] - 1.15
    wire(ax, [(gx + 0.6, gy), (gx + 0.6, ybus), (m2['sel'][1][0], ybus)], GREEN, 1.4)
    junction(ax, gx + 0.6, gy, GREEN, 0.07)
    for sp in m2['sel']:
        wire(ax, [(sp[0], ybus), sp], GREEN, 1.4)
    junction(ax, m2['sel'][0][0], ybus, GREEN, 0.07)
    text(ax, m2['sel'][0][0] - 0.2, ybus + 0.45, 'G1', ha='right', size=9, color=GREEN, weight='bold')
    text(ax, m2['sel'][1][0] + 0.2, ybus + 0.45, 'G0', ha='left', size=9, color=GREEN, weight='bold')
    text(ax, 0.3, -0.5, 'Each of the four encoders finds the highest active input of its group\n(Q = its code, V = the group has an active input). The fifth finds the\nhighest group G = A3 A2 (and V); the multiplexer passes that group\'s\nQ as A1 A0. Checked on all 65,536 inputs.', ha='left', size=8.8, color=GREY, va='top')

    # ---------------- (b) two 74148 for 16 lines
    text(ax, 17.0, 15.3, '(b) two 74148 chips, 16 lines (all pins active low)', ha='left', size=11, weight='bold')
    hi = chip(ax, 17.8, 9.0, 2.6, 5.4, '74148\nhigh', left=['0', '1', '2', '3', '4', '5', '6', '7', 'EI'], right=['A2', 'A1', 'A0', 'GS', 'EO'], size=8.2, fc=LGREEN, ec=GREEN,
              left_bubbles=range(9), right_bubbles=range(5))
    lo = chip(ax, 17.8, 1.3, 2.6, 5.4, '74148\nlow', left=['0', '1', '2', '3', '4', '5', '6', '7', 'EI'], right=['A2', 'A1', 'A0', 'GS', 'EO'], size=8.2, fc=LYEL, ec='#b8860b',
              left_bubbles=range(9), right_bubbles=range(5))
    for k in range(8):
        px, py = hi['L'][k]
        text(ax, px - 0.1, py, f'I{8 + k}', ha='right', size=8.2, color=GREY)
        px, py = lo['L'][k]
        text(ax, px - 0.1, py, f'I{k}', ha='right', size=8.2, color=GREY)
    text(ax, hi['L'][8][0] - 0.1, hi['L'][8][1], 'L', ha='right', size=9, weight='bold')
    text(ax, lo['L'][8][0] - 0.1, lo['L'][8][1], 'from EO', ha='right', size=8.4, color=RED, weight='bold')
    text(ax, 19.1, 7.9, 'EO of the high chip\n-> EI of the low chip', size=8.6, color=RED, weight='bold')
    yand = [11.6, 10.2, 8.8, 7.4]
    ands = []
    for k, nm in enumerate(['A2', 'A1', 'A0', 'GS']):
        ip, op = and_gate(ax, 24.8, yand[k], 2, w=0.95, h=0.9)
        ands.append(ip)
        wire(ax, [op, (op[0] + 0.5, op[1])])
        text(ax, op[0] + 0.6, op[1], nm if nm != 'GS' else 'GS', ha='left', size=9.6, weight='bold')
        xh = 22.5 - 0.35 * k
        xl = 21.1 + 0.35 * k
        py = hi['R'][k]
        wire(ax, [py, (xh, py[1]), (xh, ip[0][1]), ip[0]], GREEN, 1.4)
        pl = lo['R'][k]
        wire(ax, [pl, (xl, pl[1]), (xl, ip[1][1]), ip[1]], '#b8860b', 1.4)
    A3x, A3y = hi['R'][3]
    wire(ax, [(22.0, A3y), (22.0, 14.7), (27.4, 14.7)], GREEN, 1.4)
    junction(ax, 22.0, A3y, GREEN, 0.07)
    text(ax, 27.5, 14.7, 'A3', ha='left', size=9.6, weight='bold')
    text(ax, 17.0, -0.5, 'A3 = GS of the high chip; A2 A1 A0 = AND of the two chips\n(an idle chip gives HHH); GS of the pair = AND of the two GS.\nCode and GS are active low. Checked on all 65,536 patterns.', ha='left', size=8.8, color=GREY, va='top')
    save(fig, 'de06_priority_cascade')


# ====================================================================================== 12. ROM, PLA and PAL as AND/OR planes
def plane(ax, x0, ytop, rows, and_dots, or_dots, nouts, and_prog, or_prog, row_labels, out_labels, dy=0.6):
    """AND plane (6 input columns A, A', B, B', C, C') and OR plane (`nouts` columns); `rows` product lines, `and_dots[j]` = column indices connected on row j,
    `or_dots` = list of (row, output). Programmable crosspoints are coloured, fixed ones grey."""
    cx = [x0 + o for o in (0.0, 0.5, 1.2, 1.7, 2.4, 2.9)]
    xo = [x0 + 4.0 + 0.9 * k for k in range(nouts)]
    ybot = ytop - rows * dy - 0.1
    for c_, (x, nm) in enumerate(zip(cx, ['A', "A'", 'B', "B'", 'C', "C'"])):
        wire(ax, [(x, ytop + 0.1), (x, ybot)], '#555555', 1.2)
        text(ax, x, ytop + 0.4, nm, size=9.4, weight='bold')
    for k, x in enumerate(xo):
        wire(ax, [(x, ytop + 0.1), (x, ybot)], '#555555', 1.2)
        text(ax, x, ybot - 0.4, out_labels[k], size=9.4, weight='bold', color=RED)
    for j in range(rows):
        y = ytop - (j + 0.5) * dy
        wire(ax, [(x0 - 0.3, y), (xo[-1] + 0.4, y)], '#999999', 1.0)
        text(ax, x0 - 0.4, y, row_labels[j], ha='right', size=9.2)
        for c_ in and_dots[j]:
            dot(ax, cx[c_], y, BLUE if and_prog else '#777777', 0.1)
    for j, k in or_dots:
        dot(ax, xo[k], ytop - (j + 0.5) * dy, RED if or_prog else '#777777', 0.1)
    return ybot


def fig_rom_pla_pal():
    F1 = tuple(int(m in (0, 1, 2, 4)) for m in range(8))
    F2 = tuple(int(m in (0, 5, 6, 7)) for m in range(8))

    def lit_cols(lits):                                                   # lits: dict var(0=A,1=B,2=C) -> 1 true / 0 complemented
        return sorted(2 * v + (0 if b else 1) for v, b in lits.items())

    def prod_val(lits, m):
        return int(all(((m >> (2 - v)) & 1) == b for v, b in lits.items()))
    # ROM: all 8 minterms (fixed AND plane); OR plane = the table
    rom_rows = [{0: (m >> 2) & 1, 1: (m >> 1) & 1, 2: m & 1} for m in range(8)]
    rom_or = [(m, 0) for m in range(8) if F1[m]] + [(m, 1) for m in range(8) if F2[m]]
    assert all(F1[m] == int(any(r == m and o == 0 for r, o in rom_or)) and F2[m] == int(any(r == m and o == 1 for r, o in rom_or)) for m in range(8))
    # PLA: four shared products, F1 is taken inverted (programmable output polarity)
    pla_rows = [{0: 1, 1: 1}, {0: 1, 2: 1}, {1: 1, 2: 1}, {0: 0, 1: 0, 2: 0}]                       # AB, AC, BC, A'B'C'
    pla_or = [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (3, 1)]
    assert all(F1[m] == 1 - int(any(prod_val(pla_rows[j], m) for j, k in pla_or if k == 0)) for m in range(8))
    assert all(F2[m] == int(any(prod_val(pla_rows[j], m) for j, k in pla_or if k == 1)) for m in range(8))
    pla_and = sum(len(r) for r in pla_rows)
    assert (pla_and, len(pla_or), (2 * 3 + 2) * 4, 2 * 3 * 4, 2 * 4) == (9, 6, 32, 24, 8)
    # PAL: three fixed product lines per output, nothing shared
    pal_rows = [{0: 0, 1: 0}, {0: 0, 2: 0}, {1: 0, 2: 0}, {0: 1, 1: 1}, {0: 1, 2: 1}, {0: 0, 1: 0, 2: 0}]   # F1: A'B', A'C', B'C'; F2: AB, AC, A'B'C'
    pal_or = [(0, 0), (1, 0), (2, 0), (3, 1), (4, 1), (5, 1)]
    assert all(F1[m] == int(any(prod_val(pal_rows[j], m) for j, k in pal_or if k == 0)) for m in range(8))
    assert all(F2[m] == int(any(prod_val(pal_rows[j], m) for j, k in pal_or if k == 1)) for m in range(8))
    pal_and = sum(len(r) for r in pal_rows)
    assert (pal_and, 2 * 3 * 6) == (13, 36)
    assert 2 ** 3 * 2 == 16 and sum(F1) + sum(F2) == 8

    def name(lits):
        return ''.join('ABC'[v] + ('' if b else "'") for v, b in sorted(lits.items()))

    fig, ax = plt.subplots(figsize=(12.6, 8.6))
    setup(ax, (0, 28.0), (0.4, 15.4))
    ytop = 12.6
    text(ax, 0.2, 15.0, 'The same two functions, F1 = \u03a3m(0, 1, 2, 4) and F2 = \u03a3m(0, 5, 6, 7), as an AND plane followed by an OR plane', ha='left', size=11, weight='bold')
    text(ax, 0.3, 14.2, '(a) ROM: the AND plane is FIXED', ha='left', size=10.6, weight='bold', color=GREEN)
    plane(ax, 1.6, ytop, 8, [lit_cols(r) for r in rom_rows], rom_or, 2, False, True, [f'm{m}' for m in range(8)], ['F1', 'F2'])
    text(ax, 10.2, 14.2, '(b) PLA: both planes programmable', ha='left', size=10.6, weight='bold', color=BLUE)
    plane(ax, 11.6, ytop, 4, [lit_cols(r) for r in pla_rows], pla_or, 2, True, True, [name(r) for r in pla_rows], ["F1'", 'F2'])
    text(ax, 19.6, 14.2, '(c) PAL: the OR plane is FIXED', ha='left', size=10.6, weight='bold', color=ORANGE)
    plane(ax, 21.0, ytop, 6, [lit_cols(r) for r in pal_rows], pal_or, 2, True, False, [name(r) for r in pal_rows], ['F1', 'F2'])
    text(ax, 1.6, 6.75, 'all 8 minterms are always there;\nyou program which of them each output ORs.\n2^3 \u00d7 2 = 16 bits, 8 of them 1', ha='left', size=9.0, color=GREY, va='top')
    text(ax, 11.6, 8.9, "F1 = (AB + AC + BC)' uses an output inverter;\nAB and AC are SHARED by both outputs.\n4 product lines, crosspoints (2n + m)p = 32\n(AND 24, OR 8), of which 15 are used", ha='left', size=9.0, color=GREY, va='top')
    text(ax, 21.0, 7.95, 'each output has its own 3 product lines,\nnothing is shared: 6 lines; programmable\ncrosspoints 2n \u00d7 p = 36, of which 13 are used', ha='left', size=9.0, color=GREY, va='top')
    text(ax, 0.3, 4.6, 'Blue / red dots: programmed connections (AND plane / OR plane).  Grey dots: fixed connections.', ha='left', size=9.0, color=GREY)
    table(ax, 0.3, 4.0, [2.0, 8.0, 7.0, 9.6], [['', 'AND plane', 'OR plane', 'product terms'], ['ROM', 'fixed: all 2^n minterms', 'programmable', '2^n, however simple the function'],
          ['PLA', 'programmable', 'programmable', 'as many as the chip has, shared by the outputs'], ['PAL', 'programmable', 'fixed', 'a fixed number per output, not shared']],
          row_h=0.62, size=9.6, aligns=['center', 'left', 'left', 'left'], fills={1: LGREEN, 2: LBLUE, 3: '#fde8cc'})
    save(fig, 'de06_rom_pla_pal')


# ====================================================================================== 13. the static-1 hazard of the AND-OR multiplexer
def fig_hazard():
    def build(consensus):
        c = L.Circuit()
        sn, d0, d1 = c.input('S'), c.input('D0'), c.input('D1')
        ns = c.gate('NOT', sn)
        t0, t1 = c.gate('AND', d0, ns), c.gate('AND', d1, sn)
        nets = {'S': sn, "S'": ns, 't1 = D1\u00b7S': t1, "t0 = D0\u00b7S'": t0}
        terms = [t0, t1]
        if consensus:
            t2 = c.gate('AND', d0, d1)
            terms.append(t2)
            nets['t2 = D0\u00b7D1'] = t2
        y = c.gate('OR', *terms)
        nets['Y'] = y
        return c, nets

    old, new_ = {'S': 1, 'D0': 1, 'D1': 1}, {'S': 0, 'D0': 1, 'D1': 1}
    sims = {}
    for cons in (False, True):
        c, nets = build(cons)
        wf = c.simulate(old, new_, L.unit)
        sims[cons] = (nets, wf)
        for nm, net in nets.items():
            if nm == 'S':
                wf.setdefault(net, (1, [(0.0, 0)]))
    assert sims[False][1][sims[False][0]['Y']] == (1, [(2.0, 0), (3.0, 1)])      # the glitch: Y falls at t = 2 and rises again at t = 3
    assert sims[True][1][sims[True][0]['Y']] == (1, [])                          # with the consensus term Y never moves
    # glitch width against the inverter delay (the other gates take one unit)
    c, nets = build(False)
    width = {}
    for dn in (0.0, 0.5, 1.0, 2.0, 3.0):
        wf = c.simulate(old, new_, lambda op, n, dn=dn: dn if op == 'NOT' else 1.0)
        tr = wf[nets['Y']][1]
        width[dn] = (tr[1][0] - tr[0][0]) if len(tr) == 2 else None
    assert width == {0.0: None, 0.5: 0.5, 1.0: 1.0, 2.0: 2.0, 3.0: 3.0}

    fig, ax = plt.subplots(figsize=(12.6, 8.4))
    setup(ax, (0, 27.0), (0.0, 15.6))
    lane_h, gap = 0.8, 1.15

    def draw(x0, ytop, key, title):
        nets, wf = sims[key]
        text(ax, x0 - 2.7, ytop + 1.45, title, ha='left', size=11, weight='bold')
        names = list(nets.keys())
        tsc = 1.75
        for t in range(0, 6):
            line(ax, [(x0 + t * tsc, ytop + 0.7), (x0 + t * tsc, ytop - len(names) * gap + 0.45)], '#cccccc', 0.8, 1, '--')
            text(ax, x0 + t * tsc, ytop - len(names) * gap + 0.1, str(t), size=8.6, color=GREY)
        text(ax, x0 + 5.3 * tsc, ytop - len(names) * gap - 0.35, 'time, in gate delays', size=8.6, color=GREY)
        for i, nm in enumerate(names):
            y = ytop - i * gap - 0.5
            init, tr = wf[nets[nm]]
            wave(ax, x0, y, lane_h, init, tr, 5.0, tscale=tsc, color=RED if nm == 'Y' else (BLUE if nm == 'S' else INK), lw=2.2 if nm == 'Y' else 1.8, label=nm, label_dx=-0.25 - 0.6 * tsc, size=9.6, t_start=-0.6)
        return x0, ytop, names, tsc

    x0, ytop, names, tsc = draw(5.0, 13.3, False, "(a) AND-OR multiplexer: S falls with D0 = D1 = 1 (Y should stay 1)")
    iy = names.index('Y')
    yy = ytop - iy * gap - 0.5
    ax.add_patch(Rectangle((x0 + 2.0 * tsc, yy - 0.12), 1.0 * tsc, lane_h + 0.24, fc=LRED, ec=RED, lw=1.0, alpha=0.55, zorder=1))
    text(ax, x0 + 2.5 * tsc, yy + lane_h * 0.55, 'glitch', size=9.4, color=RED, weight='bold')
    text(ax, 0.3, 4.6, 'S falls at 0.  t1 = D1\u00b7S falls at 1 (one AND delay), but S\' rises at 1 and t0 = D0\u00b7S\' rises only at 2.\nFor one unit, from 2 to 3, both terms are 0, so Y dips to 0 and returns to 1 at 3.', ha='left', size=9.2, va='top')

    x1, ytop1, names1, tsc1 = draw(18.6, 13.3, True, "(b) with the consensus term D0\u00b7D1")
    text(ax, 14.4, 3.0, "t2 = D0\u00b7D1 stays 1 while S changes, so Y never moves.\nThe function is unchanged: S'D0 + SD1 + D0D1 = S'D0 + SD1.", ha='left', size=9.2, va='top')

    text(ax, 0.3, 2.7, '(c) the glitch width follows the inverter delay (other gates 1 unit)', ha='left', size=10.4, weight='bold')
    rows = [['inverter delay', '0', '0.5', '1', '2', '3'], ['glitch width at Y', 'none'] + [f'{width[d]:g}' for d in (0.5, 1.0, 2.0, 3.0)]]
    table(ax, 0.3, 2.3, [3.6, 1.6, 1.6, 1.6, 1.6, 1.6], rows, row_h=0.55, size=9.4, aligns=['left'] + ['center'] * 5)
    text(ax, 0.3, 0.85, 'Of the 24 single-input changes of the AND-OR multiplexer only this one glitches\n(S falling 1 to 0 with D0 = D1 = 1); with the consensus term none does.', ha='left', size=9.0, color=GREY, va='top')
    save(fig, 'de06_hazard')


FIGS = {1: fig_mux_basics, 2: fig_mux_tree, 3: fig_mux_function, 4: fig_pyq_mux, 5: fig_decoder, 6: fig_decoder_function, 7: fig_decoder_cascade, 8: fig_demux, 9: fig_encoder, 10: fig_priority, 11: fig_priority_cascade, 12: fig_rom_pla_pal, 13: fig_hazard}

if __name__ == '__main__':
    todo = [int(a) for a in sys.argv[1:]] or sorted(FIGS)
    for k in todo:
        FIGS[k]()
