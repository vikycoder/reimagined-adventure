"""Regenerates every Day 8 figure in ../figures (prefix de08_).   Needs: matplotlib numpy pillow, and pdftoppm (poppler) for the six past-paper crops
Usage:  python3 make_figures_de08.py            (all figures)      python3 make_figures_de08.py 3 7      (only figures 3 and 7)
Every waveform and every number drawn comes from the simulators of de07_lib.py, arith_lib.py and de08_lib.py (the same netlists as verify_de08.py); each
figure function asserts the numbers it prints.  Figure 0 crops the six past-paper questions out of ../../../02_Previous_Year_Papers (needs pdftoppm).
"""
import itertools
import math
import os
import subprocess
import sys
import tempfile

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
from de07_lib import Sim, at, changes                                 # noqa: E402
from arith_lib import Circuit                                         # noqa: E402
from de08_lib import TSim, sta                                        # noqa: E402
import de08_lib as T8                                                 # noqa: E402
from gate_draw import (and_gate, or_gate, not_gate, xor_gate, mux_box, chip, wire, junction, arrow, wave, bubble,   # noqa: E402
                       BLUE, RED, GREEN, ORANGE, PURPLE, GREY, LBLUE, LRED, LGREEN, LYEL, LGREY, INK)
from mos_draw import line, dot, text, box, block, setup               # noqa: E402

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


def dim(ax, x0, x1, y, label, color=INK, size=9.4, above=True, lw=1.3):
    """a horizontal dimension arrow from x0 to x1 at height y with a label"""
    arrow(ax, (x0, y), (x1, y), color, lw, ms=9, style='<|-|>')
    text(ax, (x0 + x1) / 2, y + (0.28 if above else -0.28), label, size=size, color=color, weight='bold')


def settle_stats(c, delay, out):
    """over all pairs of input vectors (all changing at time 0): histogram of the time of the LAST output change (0 = no change), and the first-change times"""
    vs = [dict(zip(c.inputs, b)) for b in itertools.product((0, 1), repeat=len(c.inputs))]
    hist, firsts = {}, set()
    for o in vs:
        for n in vs:
            tr = c.simulate(o, n, delay)[out][1]
            last = tr[-1][0] if tr else 0.0
            hist[last] = hist.get(last, 0) + 1
            if tr:
                firsts.add(tr[0][0])
    return hist, firsts


def chain(n, d_rise, d_fall):
    """n inverters in series (transport delays); returns (simulator, last net)"""
    s = TSim()
    s.input('IN')
    prev = 'IN'
    for i in range(1, n + 1):
        s.gate(f'n{i}', 'NOT', prev, d=d_rise, d_fall=d_fall)
        prev = f'n{i}'
    return s, prev


def chain_run(n, d_rise, d_fall, new):
    s, out = chain(n, d_rise, d_fall)
    st = s.relax({'IN': 1 - new}, {})
    return s.run(st, [(10, 'IN', new)], 1, 0, t_end=400)['waves'], out


# ====================================================================================== 0. the six past-paper questions
def render_page(pdf, page, dpi=170):
    d = tempfile.mkdtemp()
    subprocess.run(['pdftoppm', '-r', str(dpi), '-f', str(page), '-l', str(page), '-png', pdf, os.path.join(d, 'p')], check=True)
    f = [x for x in os.listdir(d) if x.endswith('.png')][0]
    from PIL import Image
    return Image.open(os.path.join(d, f)).convert('RGB')


@fig(0)
def fig_pyq_crops():
    crops = [('de08_pyq_2020q50', '2020', 17, (108, 278, 1066, 1035)),
             ('de08_pyq_2021q31', '2021', 24, (220, 222, 1226, 1040)),
             ('de08_pyq_2023q24', '2023', 17, (170, 170, 1236, 680)),
             ('de08_pyq_2023q34', '2023', 23, (170, 170, 1236, 572)),
             ('de08_pyq_2024q41', '2024', 31, (170, 185, 1236, 760)),
             ('de08_pyq_2025q62', '2025', 51, (170, 778, 1236, 1450))]
    for name, year, page, box_ in crops:
        im = render_page(os.path.join(PAPERS, year, f'GATE{year}_EC_QuestionPaper.pdf'), page)
        out = im.crop(box_)
        out.save(os.path.join(OUT, name + '.png'))
        print('wrote', name, out.size)


# ====================================================================================== 1. the delay of a gate
@fig(1)
def fig_gate_delay():
    w, out = chain_run(1, 2, 3, 1)
    assert [t - 10 for t in T8.change_times(w, out)] == [3]
    w2, out2 = chain_run(1, 2, 3, 0)
    assert [t - 10 for t in T8.change_times(w2, out2)] == [2]
    fig_, ax = plt.subplots(figsize=(11.4, 5.4))
    ax.set_xlim(0, 20)
    ax.set_ylim(-2.6, 7.2)
    ax.axis('off')

    def ramp(t50, width, rising, y0, h):
        ts = [t50 - width / 2, t50 + width / 2]
        ys = [y0, y0 + h] if rising else [y0 + h, y0]
        return ts, ys

    def draw(y0, h, edges, color, label):
        xs, ys = [0.0], [y0 + h * (0 if edges[0][1] else 1)]
        for (t50, rising, width) in edges:
            a, b = ramp(t50, width, rising, y0, h)
            xs += [a[0], b[0] if False else a[1]]
            ys += [ys[-1], y0 + h * (1 if rising else 0)]
        xs.append(20.0)
        ys.append(ys[-1])
        ax.plot(xs, ys, color=color, lw=2.4, zorder=5)
        ax.text(-0.3, y0 + h / 2, label, ha='right', va='center', fontsize=12, fontweight='bold', color=color)
        for lv in (0.5,):
            ax.plot([0, 20], [y0 + lv * h] * 2, color='#bbbbbb', lw=0.8, ls=(0, (4, 3)), zorder=1)

    draw(4.4, 2.4, [(3.0, True, 1.2), (13.0, False, 1.2)], BLUE, 'IN')
    draw(0.0, 2.4, [(6.0, False, 1.8), (15.0, True, 1.8)], RED, 'OUT')
    for t, y_top, y_bot in ((3.0, 5.6, -0.3), (6.0, 5.6, -0.3), (13.0, 5.6, -0.3), (15.0, 5.6, -0.3)):
        ax.plot([t, t], [y_bot, y_top], color=GREY, lw=0.9, ls=':', zorder=1)
    for (ta, tb, lab) in ((3.0, 6.0, 't$_{pHL}$ = 3 ns'), (13.0, 15.0, 't$_{pLH}$ = 2 ns')):
        ax.annotate('', xy=(tb, 3.75), xytext=(ta, 3.75), arrowprops=dict(arrowstyle='<|-|>', color=INK, lw=1.6, shrinkA=0, shrinkB=0), zorder=6)
        ax.text((ta + tb) / 2, 3.2, lab, ha='center', va='center', fontsize=12.5, fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.15', fc='white', ec='none'), zorder=7)
    # 10 % and 90 % marks on the falling output edge: the transition time is not the delay
    y_lo, y_hi = 0.24, 2.16
    for yy in (y_lo, y_hi):
        ax.plot([5.0, 7.2], [yy, yy], color=ORANGE, lw=0.9, ls=(0, (2, 2)), zorder=2)
    ax.text(7.35, y_hi, '90 %', fontsize=9, color=ORANGE, va='center')
    ax.text(7.35, y_lo, '10 %', fontsize=9, color=ORANGE, va='center')
    ax.text(8.1, 0.62, 'the 10 % to 90 % time of an edge\nis the transition time t$_t$:\nit is NOT the delay', fontsize=9.6, color=ORANGE, va='center')
    ax.text(0.0, -1.2, 'Rule: a delay is measured between the 50 % points of the input edge and of the output edge it causes.', fontsize=11.2, va='center')
    ax.text(0.0, -1.85, 'An inverter that is slower for a falling output has t$_{pHL}$ > t$_{pLH}$; a data sheet quotes t$_{pd}$ as the LARGER of the two (SN74HC74 note).', fontsize=11.2, va='center')
    ax.text(0.0, -2.5, 'Used here: t$_{pLH}$ = 2 ns, t$_{pHL}$ = 3 ns (simulated, edges drawn with a finite slope).', fontsize=10.2, va='center', color=GREY)
    ax.set_title('The delay of one gate: from the 50 % point of the input to the 50 % point of the output', fontsize=12.5, fontweight='bold', pad=8)
    save(fig_, 'de08_gate_delay')


# ====================================================================================== 2. five inverters, two directions
@fig(2)
def fig_chain():
    n, dr, df = 5, 2, 3
    res = {}
    for new in (1, 0):
        w, out = chain_run(n, dr, df, new)
        res[new] = (w, out, [T8.change_times(w, f'n{i}')[0] - 10 for i in range(1, n + 1)])
    assert res[1][2] == [3, 5, 8, 10, 13] and res[0][2] == [2, 5, 7, 10, 12]
    table_rows = [['n', 'input rises', 'input falls']]
    for k in range(1, 9):
        a = T8.change_times(*chain_run(k, dr, df, 1)[0:1], f'n{k}')[0] - 10
        b = T8.change_times(*chain_run(k, dr, df, 0)[0:1], f'n{k}')[0] - 10
        table_rows.append([str(k), f'{a} ns', f'{b} ns'])
    assert table_rows[5] == ['5', '13 ns', '12 ns'] and table_rows[4] == ['4', '10 ns', '10 ns']
    fig_, ax = plt.subplots(figsize=(13.2, 8.4))
    setup(ax, (0, 43), (0.2, 25.4))
    text(ax, 0.2, 25.0, 'Five inverters in series, t$_{pLH}$ = 2 ns and t$_{pHL}$ = 3 ns: the delay depends on the direction of the input edge', ha='left', size=11.6, weight='bold')
    # the chain
    x = 4.0
    wire(ax, [(1.0, 22.7), (x, 22.7)])
    text(ax, 0.5, 22.7, 'IN', ha='right', size=10.5)
    prev = (x, 22.7)
    for i in range(1, 6):
        a, b = not_gate(ax, x, 22.7, s=0.5)
        wire(ax, [prev, a])
        text(ax, x + 0.45, 23.7, f'n{i}', size=9.4, color=GREY)
        prev = b
        x += 3.4
        wire(ax, [b, (x, 22.7)])
    x0, tsc = 4.4, 1.12
    for col, (new, ttl) in enumerate(((1, 'input rises (n1 falls first)'), (0, 'input falls (n1 rises first)'))):
        xo = x0 + col * 21.5
        w, out, ts = res[new]
        text(ax, xo + 8.2, 20.4, ttl, size=10.5, weight='bold')
        for r, net in enumerate(['IN'] + [f'n{i}' for i in range(1, 6)]):
            y0 = 18.2 - r * 2.55
            col_ = BLUE if r == 0 else RED
            lane(ax, w, net, xo, y0, 1.2, tsc, 8, 25, net, col_, size=9.8, label_dx=-0.3)
        time_grid(ax, xo, 19.7, 2.6, tsc, 8, 25, 2, None, size=8.2)
        for r, t in enumerate(ts):
            yy = 18.2 - (r + 1) * 2.55 + 0.6
            text(ax, xo + (10 + t - 8) * tsc + 0.2, yy + 0.95, f'{t}', size=9.2, color=GREEN, weight='bold', ha='left')
        text(ax, xo + 9.3, 1.1, f'time after the input edge (ns): n5 changes at {ts[-1]} ns', size=9.6, color=INK)
    save(fig_, 'de08_chain')


# ====================================================================================== 3. contamination and propagation delay
@fig(3)
def fig_tcd_tpd():
    c = Circuit()
    for n_ in 'abc':
        c.input(n_)
    c.gate('XOR', 'a', 'b', out='x')
    c.gate('AND', 'x', 'c', out='y')
    dly = lambda op, n: {'XOR': 4.0, 'AND': 2.0}[op]
    tpd = c.arrival(dly)['y']
    hist, firsts = settle_stats(c, dly, 'y')
    assert tpd == 6.0 and sorted(firsts) == [2.0, 6.0] and hist == {0.0: 36, 2.0: 12, 6.0: 16}
    fig_, ax = plt.subplots(figsize=(12.8, 6.6))
    setup(ax, (0, 41), (-0.5, 19.6))
    text(ax, 0.2, 19.1, 'y = (a XOR b) AND c   with   XOR = 4 ns,  AND = 2 ns:  the shortest path and the longest path', ha='left', size=11.6, weight='bold')
    # (a) the circuit
    px, py = 1.2, 14.4
    text(ax, 0.2, 17.6, '(a)', ha='left', size=11, weight='bold')
    ins, out = xor_gate(ax, px + 3.0, py + 1.7, w=1.6, h=1.2)
    text(ax, px + 3.8, py + 3.0, 'XOR 4 ns', size=9.6, color=GREY)
    for k, nm in enumerate(('a', 'b')):
        wire(ax, [(px + 1.0, ins[k][1]), ins[k]])
        text(ax, px + 0.8, ins[k][1], nm, ha='right', size=10.5)
    ins2, out2 = and_gate(ax, px + 8.0, py + 0.9, w=1.4, h=1.2)
    text(ax, px + 8.7, py + 2.25, 'AND 2 ns', size=9.6, color=GREY)
    wire(ax, [out, (px + 6.2, out[1]), (px + 6.2, ins2[0][1]), ins2[0]], RED, 2.4)
    wire(ax, [(px + 6.4, ins2[1][1] - 0.0), ins2[1]], BLUE, 2.4)
    wire(ax, [(px + 1.0, ins2[1][1] - 0.0), (px + 6.4, ins2[1][1] - 0.0)], BLUE, 2.4)
    text(ax, px + 0.8, ins2[1][1], 'c', ha='right', size=10.5)
    wire(ax, [out2, (px + 11.4, out2[1])])
    text(ax, px + 11.7, out2[1], 'y', ha='left', size=11, weight='bold')
    # path legend
    text(ax, 14.9, 16.2, 'longest path: a (or b) -> XOR -> AND = 4 + 2 = 6 ns   (t$_{pd}$)', ha='left', size=10.6, color=RED, weight='bold')
    text(ax, 14.9, 14.7, 'shortest path: c -> AND = 2 ns   (t$_{cd}$)', ha='left', size=10.6, color=BLUE, weight='bold')
    text(ax, 14.9, 13.2, 'The delay of the block is NOT one number: it depends on which input moves.', ha='left', size=10.2)
    # (b) the window
    text(ax, 0.2, 12.2, '(b)  after ANY change of the inputs at time 0 ns', ha='left', size=11, weight='bold')
    x0, tsc = 3.0, 4.2
    yb = 8.2
    ax.add_patch(Rectangle((x0, yb), 2.0 * tsc, 1.4, fc=LGREEN, ec=GREEN, lw=1.4, zorder=2))
    ax.add_patch(Rectangle((x0 + 2.0 * tsc, yb), 4.0 * tsc, 1.4, fc=LYEL, ec=ORANGE, lw=1.4, zorder=2))
    ax.add_patch(Rectangle((x0 + 6.0 * tsc, yb), 2.0 * tsc, 1.4, fc=LBLUE, ec=BLUE, lw=1.4, zorder=2))
    text(ax, x0 + 1.0 * tsc, yb + 0.7, 'y still holds\nits OLD value', size=9.4, color=GREEN, weight='bold')
    text(ax, x0 + 4.0 * tsc, yb + 0.7, 'y MAY change (any time in here)', size=9.8, color=ORANGE, weight='bold')
    text(ax, x0 + 7.0 * tsc, yb + 0.7, 'y is FINAL', size=9.6, color=BLUE, weight='bold')
    for t in range(0, 9):
        line(ax, [(x0 + t * tsc, yb), (x0 + t * tsc, yb - 0.25)], GREY, 1.0, 2)
        text(ax, x0 + t * tsc, yb - 0.65, str(t), size=9, color=GREY)
    text(ax, x0 + 8.0 * tsc + 0.2, yb - 0.65, 'ns', size=9, color=GREY, ha='left')
    for t, lab in ((2.0, 't$_{cd}$ = 2 ns'), (6.0, 't$_{pd}$ = 6 ns')):
        line(ax, [(x0 + t * tsc, yb + 1.4), (x0 + t * tsc, yb + 2.1)], INK, 1.6, 4)
        text(ax, x0 + t * tsc, yb + 2.5, lab, size=10.4, weight='bold')
    dim(ax, x0 + 2.0 * tsc, x0 + 6.0 * tsc, yb - 1.55, 'uncertainty window = t$_{pd}$ - t$_{cd}$ = 4 ns', color=ORANGE, size=10.0, above=False)
    # (c) what really happens over the 64 input changes
    text(ax, 0.2, 4.9, '(c)  all 8 x 8 = 64 changes of (a, b, c), simulated: when does y make its LAST change?', ha='left', size=11, weight='bold')
    bars = [('no change at all', hist[0.0], GREY), ('last change at 2 ns', hist[2.0], BLUE), ('last change at 6 ns', hist[6.0], RED)]
    for k, (lab, v, col) in enumerate(bars):
        yy = 3.5 - k * 1.3
        ax.add_patch(Rectangle((11.0, yy - 0.45), v * 0.36, 0.9, fc=col, ec='none', alpha=0.85, zorder=2))
        text(ax, 10.6, yy, lab, ha='right', size=10.2)
        text(ax, 11.0 + v * 0.36 + 0.25, yy, f'{v}', ha='left', size=10.4, weight='bold')
    text(ax, 33.0, 2.4, 'the output never changes\nbefore 2 ns and is always\nfinished by 6 ns', ha='center', size=10.0, color=INK)
    save(fig_, 'de08_tcd_tpd')


# ====================================================================================== 4. arrival times
def badge(ax, x, y, s, color=GREEN, size=9.2, r=0.46):
    ax.add_patch(Circle((x, y), r, fc='white', ec=color, lw=1.4, zorder=6))
    text(ax, x, y, s, size=size, color=color, weight='bold', z=7)


@fig(4)
def fig_arrival():
    c5 = Circuit()
    for n_ in 'abcd':
        c5.input(n_)
    c5.gate('NAND', 'a', 'b', out='g1')
    c5.gate('NOR', 'g1', 'c', out='g2')
    c5.gate('XOR', 'g2', 'd', out='g3')
    c5.gate('AND', 'g1', 'g3', out='g4')
    c5.gate('OR', 'g4', 'g2', out='o')
    d5 = lambda op, n: {'NAND': 1.0, 'NOR': 2.0, 'XOR': 3.0, 'AND': 2.0, 'OR': 1.0}[op]
    arr = c5.arrival(d5, {'c': 3.0})
    assert tuple(arr[k] for k in ('g1', 'g2', 'g3', 'g4', 'o')) == (1.0, 5.0, 8.0, 10.0, 11.0)
    arr0 = c5.arrival(d5)
    assert arr0['o'] == 9.0
    fig_, ax = plt.subplots(figsize=(13.0, 7.4))
    setup(ax, (0, 31), (-3.6, 16.2))
    text(ax, 0.2, 15.8, 'Arrival times: inputs a, b, d arrive at 0 ns, input c arrives at 3 ns', ha='left', size=11.6, weight='bold')
    # gates
    g1_in, g1_out = and_gate(ax, 5.0, 12.2, w=1.5, h=1.1, bubbled=True)
    g2_in, g2_out = or_gate(ax, 10.0, 10.2, w=1.6, h=1.1, bubbled=True)
    g3_in, g3_out = xor_gate(ax, 15.2, 8.0, w=1.7, h=1.1)
    g4_in, g4_out = and_gate(ax, 20.0, 11.0, w=1.5, h=1.1)
    o_in, o_out = or_gate(ax, 25.0, 9.8, w=1.6, h=1.1)
    for (x, y, s_) in ((5.75, 13.15, 'NAND 1 ns'), (10.85, 11.15, 'NOR 2 ns'), (16.0, 9.0, 'XOR 3 ns'), (20.75, 11.95, 'AND 2 ns'), (25.8, 10.75, 'OR 1 ns')):
        text(ax, x, y, s_, size=9.0, color=GREY)
    RED_, BLK = RED, INK
    # input wires
    wire(ax, [(1.8, g1_in[0][1]), g1_in[0]])
    wire(ax, [(1.8, g1_in[1][1]), g1_in[1]])
    text(ax, 1.6, g1_in[0][1], 'a', ha='right', size=10.4)
    text(ax, 1.6, g1_in[1][1], 'b', ha='right', size=10.4)
    wire(ax, [(1.8, g2_in[1][1]), g2_in[1]], RED_, 2.6)
    text(ax, 1.6, g2_in[1][1], 'c', ha='right', size=10.4)
    wire(ax, [(1.8, g3_in[1][1]), g3_in[1]])
    text(ax, 1.6, g3_in[1][1], 'd', ha='right', size=10.4)
    # g1 -> g2 (in0) and g4 (in0)
    jx = 8.3
    wire(ax, [g1_out, (jx, g1_out[1]), (jx, g2_in[0][1]), g2_in[0]])
    junction(ax, jx, g1_out[1])
    wire(ax, [(jx, g1_out[1]), (jx, 14.2), (18.6, 14.2), (18.6, g4_in[0][1]), g4_in[0]])
    # g2 -> g3 (in0) and o (in1)
    jx2 = 13.4
    wire(ax, [g2_out, (jx2, g2_out[1]), (jx2, g3_in[0][1]), g3_in[0]], RED_, 2.6)
    junction(ax, jx2, g2_out[1])
    wire(ax, [(jx2, g2_out[1]), (jx2, 6.4), (23.4, 6.4), (23.4, o_in[1][1]), o_in[1]])
    # g3 -> g4 (in1), g4 -> o (in0)
    wire(ax, [g3_out, (18.0, g3_out[1]), (18.0, g4_in[1][1]), g4_in[1]], RED_, 2.6)
    wire(ax, [g4_out, (23.0, g4_out[1]), (23.0, o_in[0][1]), o_in[0]], RED_, 2.6)
    wire(ax, [o_out, (28.6, o_out[1])], RED_, 2.6)
    text(ax, 28.9, o_out[1], 'o', ha='left', size=11, weight='bold')
    # arrival badges
    for (x, y, s_, col) in ((1.0, g1_in[0][1] + 0.0, '0', GREY), (0.2, 0, '', GREY)):
        pass
    for (x, y, s_) in ((7.4, g1_out[1] + 0.85, '1'), (12.4, g2_out[1] + 0.85, '5'), (17.7, g3_out[1] + 0.85, '8'), (22.4, g4_out[1] + 0.85, '10'), (27.6, o_out[1] + 0.85, '11')):
        badge(ax, x, y, s_, RED_ if s_ in ('5', '8', '10', '11') else GREEN)
    badge(ax, 0.5, g2_in[1][1] + 0.0, '3', RED_)
    for (y, nm) in ((g1_in[0][1] + 0.12, 'a'), (g1_in[1][1] - 0.12, 'b')):
        badge(ax, 0.5, y, '0', GREY, size=7.4, r=0.3)
    badge(ax, 0.5, g3_in[1][1], '0', GREY)
    # critical path legend + path table
    text(ax, 0.2, 4.3, 'Rule: the arrival time at a gate output = (latest arrival among its inputs) + (the gate delay).', ha='left', size=10.6)
    text(ax, 0.2, 3.3, 'g2 = max(1, 3) + 2 = 5     g3 = 5 + 3 = 8     g4 = max(1, 8) + 2 = 10     o = max(10, 5) + 1 = 11', ha='left', size=10.4)
    text(ax, 0.2, 2.1, 'Critical path (red):  c -> NOR -> XOR -> AND -> OR = 3 + 2 + 3 + 2 + 1 = 11 ns.   It starts at the LATE input, not at the first gate.', ha='left', size=10.6, color=RED, weight='bold')
    text(ax, 0.2, 0.9, 'If c also arrived at 0 ns the output would arrive at 9 ns, along  a -> NAND -> NOR -> XOR -> AND -> OR  = 1 + 2 + 3 + 2 + 1.', ha='left', size=10.4)
    text(ax, 0.2, -0.3, 'Slack = required time - arrival time:  with the output required by 12 ns the slack is 12 - 11 = 1 ns; negative slack = a setup violation.', ha='left', size=10.4)
    text(ax, 0.2, -1.5, 'Latest arrival at o along each input:  a, b: 9 ns   c: 11 ns   d: 3 + 2 + 1 = 6 ns', ha='left', size=10.4, color=GREY)
    save(fig_, 'de08_arrival')


# ====================================================================================== 6. loops: 2023 Q34 and 2024 Q41
@fig(6)
def fig_loops():
    # the NAND pair, gate delay 1 ns
    sl = Sim()
    sl.input('A', 'B')
    sl.gate('Q', 'NAND', 'A', 'Qb', delay=1.0)
    sl.gate('Qb', 'NAND', 'B', 'Q', delay=1.0)
    st0 = sl.relax({'A': 1, 'B': 1}, {'Q': 0, 'Qb': 1})
    w_ok = sl.run(st0, [(5.0, 'A', 0)], 14.0, inertial=False)
    assert changes(w_ok, 'Q') == [6.0] and changes(w_ok, 'Qb') == [7.0]                        # settles 2 gate delays after A falls
    st1 = sl.relax({'A': 0, 'B': 0}, None)
    w_osc = sl.run(st1, [(5.0, 'A', 1), (5.0, 'B', 1)], 14.0, inertial=False)
    assert len(changes(w_osc, 'Q')) >= 8 and changes(w_osc, 'Q') == changes(w_osc, 'Qb')
    w_ok2 = sl.run(st1, [(5.0, 'A', 1), (6.5, 'B', 1)], 14.0, inertial=False)
    assert at(w_ok2, 'Q', 14.0) == 0 and at(w_ok2, 'Qb', 14.0) == 1 and len(changes(w_ok2, 'Q')) == 1
    # the multiplexer loop of 2024 Q41
    sm = Sim()
    sm.input('S')
    sm.gate('Yb', 'NOT', 'Y', delay=0.0)
    sm.gate('Y', 'MUX', 'S', 'Y', 'Yb', delay=10.0)
    stm = sm.relax({'S': 0}, {'Y': 0, 'Yb': 1})
    w_mux = sm.run(stm, [(5.0, 'S', 1)], 90.0, inertial=False)
    chy = changes(w_mux, 'Y')
    assert [round(b - a, 6) for a, b in zip(chy, chy[1:])] == [10.0] * (len(chy) - 1) and chy[0] == 15.0

    fig_, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.6, 6.6), gridspec_kw={'width_ratios': [1.0, 1.15]})
    setup(ax1, (0, 27), (0, 27.4))
    text(ax1, 0.1, 27.0, '2023 Q34: two cross-coupled NAND gates, 1 ns each', ha='left', size=11.2, weight='bold')
    nq_in, nq_out = and_gate(ax1, 3.0, 24.0, w=1.6, h=1.0, bubbled=True)
    nb_in, nb_out = and_gate(ax1, 3.0, 20.8, w=1.6, h=1.0, bubbled=True)
    wire(ax1, [(0.8, nq_in[0][1]), nq_in[0]])
    text(ax1, 0.6, nq_in[0][1], 'A', ha='right', size=10.5)
    wire(ax1, [(0.8, nb_in[1][1]), nb_in[1]])
    text(ax1, 0.6, nb_in[1][1], 'B', ha='right', size=10.5)
    wire(ax1, [nq_out, (9.3, nq_out[1])])
    text(ax1, 9.5, nq_out[1], 'Q', ha='left', size=10.5, weight='bold')
    wire(ax1, [nb_out, (9.3, nb_out[1])])
    text(ax1, 9.5, nb_out[1], 'Q̅', ha='left', size=10.5, weight='bold')
    wire(ax1, [(6.2, nq_out[1]), (6.2, 22.6), (2.3, 22.6), (2.3, nb_in[0][1]), nb_in[0]])
    wire(ax1, [(6.9, nb_out[1]), (6.9, 22.9), (1.7, 22.9), (1.7, nq_in[1][1]), nq_in[1]])
    junction(ax1, 6.2, nq_out[1])
    junction(ax1, 6.9, nb_out[1])
    xa, tsc = 3.0, 1.62
    for k, (w, nets, ttl, y_top) in enumerate(((w_ok, ('A', 'Q', 'Qb'), 'A falls with B = 1: both outputs settle after 2 gate delays', 17.6),
                                                  (w_osc, ('A', 'B', 'Q', 'Qb'), 'A and B rise TOGETHER from 0 0: Q and Q̅ never settle', 9.4))):
        text(ax1, 0.4, y_top + 0.9, ttl, ha='left', size=10.0, weight='bold', color=RED if k else GREEN)
        for r, net in enumerate(nets):
            y0 = y_top - 0.95 - r * 1.75
            lane(ax1, w, net, xa, y0, 1.0, tsc, 0, 14, {'Qb': 'Q̅'}.get(net, net), BLUE if net in 'AB' else RED, size=9.6, label_dx=-0.3)
        time_grid(ax1, xa, y_top + 0.3, y_top - 0.95 - (len(nets) - 1) * 1.75 - 0.3, tsc, 0, 14, 2, None, size=8.2)
    text(ax1, 0.4, 0.5, 'An oscillation has no "settling time": the critical path of the question is read as 2 ns.', ha='left', size=9.3, color=GREY)
    # the multiplexer loop
    setup(ax2, (0, 33), (0, 27.4))
    text(ax2, 0.1, 27.0, '2024 Q41: a 2-to-1 MUX (10 ns) feeding its own output and the inverse of it (0 ns)', ha='left', size=11.2, weight='bold')
    pins = mux_box(ax2, 4.6, 22.2, 3.0, 4.2, 2, labels=['0', '1'], out_label=None, sel_labels=['S'], size=10.4)
    wire(ax2, [pins['out'], (9.0, pins['out'][1]), (9.0, 25.6), (1.4, 25.6), (1.4, pins['ins'][0][1]), pins['ins'][0]])
    junction(ax2, 9.0, pins['out'][1])
    wire(ax2, [(9.0, pins['out'][1]), (10.0, pins['out'][1])])
    text(ax2, 10.2, pins['out'][1], 'Y', ha='left', size=11, weight='bold')
    a_, b_ = not_gate(ax2, 2.0, pins['ins'][1][1] - 0.0, s=0.4)
    junction(ax2, 1.4, pins['ins'][0][1])
    wire(ax2, [(1.4, pins['ins'][0][1]), (1.4, pins['ins'][1][1]), a_])
    wire(ax2, [b_, pins['ins'][1]])
    wire(ax2, [pins['sel'][0], (pins['sel'][0][0], pins['sel'][0][1] - 0.0)])
    text(ax2, pins['sel'][0][0] - 0.3, pins['sel'][0][1] - 0.0, '', size=1)
    xw, tscm = 3.4, 0.37
    for r, (net, col, lab) in enumerate((('S', BLUE, 'S'), ('Y', RED, 'Y'))):
        y0 = 15.6 - r * 3.4
        lane(ax2, w_mux, net, xw, y0, 1.2, tscm, 0, 80, lab, col, size=10.4, label_dx=-0.3)
    time_grid(ax2, xw, 18.2, 8.6, tscm, 0, 80, 10, 'ns', size=8.2, label_y=7.5)
    text(ax2, xw + 5 * tscm + 0.2, 17.5, 'S rises at 5 ns', size=9.2, color=BLUE, ha='left')
    y_h, y_p = 11.3, 9.9
    arrow(ax2, (xw + 15 * tscm, y_h), (xw + 25 * tscm, y_h), GREEN, 1.4, ms=9, style='<|-|>')
    text(ax2, xw + 25 * tscm + 0.35, y_h, '10 ns = one trip through the MUX', ha='left', size=9.2, color=GREEN, weight='bold')
    arrow(ax2, (xw + 15 * tscm, y_p), (xw + 35 * tscm, y_p), ORANGE, 1.4, ms=9, style='<|-|>')
    text(ax2, xw + 35 * tscm + 0.35, y_p, 'period 20 ns', ha='left', size=9.6, color=ORANGE, weight='bold')
    text(ax2, 0.4, 4.7, 'With S = 1 the output is Y = NOT Y: it flips again 10 ns after every flip', ha='left', size=10.2)
    text(ax2, 0.4, 3.7, '(the inverter has zero delay), so Y is a square wave with period 2 x 10 ns = 20 ns,', ha='left', size=10.2)
    text(ax2, 0.4, 2.7, 'f = 1 / 20 ns = 50 MHz.   With S = 0 the MUX passes Y to Y: the loop just holds.', ha='left', size=10.2, weight='bold')
    text(ax2, 0.4, 1.5, 'A loop delay D gives a square wave of period 2D: one trip inverts the signal, a second brings it back.', ha='left', size=9.4, color=GREY)
    save(fig_, 'de08_loops')


# ====================================================================================== 5. the false path of 2021 Q31
def q31_circuit():
    c = Circuit()
    for n_ in 'PQRST':
        c.input(n_)
    c.gate('AND', 'P', 'Q', out='g1')
    c.gate('XOR', 'Q', 'R', out='x')
    c.gate('AND', 'R', 'S', out='g2')
    c.gate('MUX', 'T', 'x', 'g2', out='m1')
    c.gate('AND', 'g1', 'm1', out='a3')
    c.gate('MUX', 'T', 'g1', 'a3', out='Y')
    return c


def circuit_paths(c, target):
    gates = {out: (op, ins) for out, op, ins in c.gates}
    if target in gates:
        res = []
        for i in gates[target][1]:
            for p in circuit_paths(c, i):
                res.append(p + [target])
        return res
    return [[target]]


def sensitisable(c, p):
    from arith_lib import OPS
    gates = {out: (op, ins) for out, op, ins in c.gates}
    for bits in itertools.product((0, 1), repeat=len(c.inputs)):
        vals = c.eval(dict(zip(c.inputs, bits)))
        good = True
        for a, b in zip(p, p[1:]):
            op, ins = gates[b]
            args = [vals[i] for i in ins]
            k = [j for j, i in enumerate(ins) if i == a][0]
            lo_, hi_ = list(args), list(args)
            lo_[k], hi_[k] = 0, 1
            if OPS[op](lo_) == OPS[op](hi_):
                good = False
                break
        if good:
            return True
    return False


@fig(5)
def fig_false_path():
    c = q31_circuit()
    dly = lambda op, n: {'XOR': 4.0, 'AND': 2.0, 'MUX': 1.0}[op]
    arr = c.arrival(dly)
    assert tuple(arr[k] for k in ('g1', 'x', 'g2', 'm1', 'a3', 'Y')) == (2.0, 4.0, 2.0, 5.0, 7.0, 8.0)
    hist, firsts = settle_stats(c, dly, 'Y')
    assert hist == {0.0: 696, 1.0: 27, 3.0: 192, 4.0: 31, 5.0: 30, 6.0: 48} and max(hist) == 6.0
    gate_op = {out: op for out, op, ins in c.gates}
    rows = []
    for p in circuit_paths(c, 'Y'):
        rows.append((sum(dly(gate_op[n_], 0) for n_ in p[1:]), ' → '.join(p), sensitisable(c, p)))
    rows.sort(key=lambda r: (-r[0], r[1]))
    assert len(rows) == 10 and [r for r in rows if not r[2]][0][0] == 8.0 and max(r[0] for r in rows if r[2]) == 6.0

    fig_, ax = plt.subplots(figsize=(14.0, 9.4))
    setup(ax, (0, 56), (-1.2, 30.8))
    text(ax, 0.2, 30.4, '2021 Q31: the longest path on the drawing is 8 ns, but the true maximum delay is 6 ns', ha='left', size=12.2, weight='bold')
    # gates
    a1_in, a1_out = and_gate(ax, 5.0, 26.0, w=1.5, h=1.0)                    # P . Q
    x_in, x_out = xor_gate(ax, 5.0, 22.0, w=1.7, h=1.0)                      # Q xor R
    a2_in, a2_out = and_gate(ax, 5.0, 18.0, w=1.5, h=1.0)                    # R . S
    m1 = mux_box(ax, 11.0, 20.0, 2.8, 5.4, 2, labels=['0', '1'], out_label=None, sel_labels=[''], size=10.0, title='MUX')
    a3_in, a3_out = and_gate(ax, 17.6, 22.6, w=1.5, h=1.0)
    m2 = mux_box(ax, 22.6, 23.4, 3.0, 6.6, 2, labels=['0', '1'], out_label=None, sel_labels=[''], size=10.0, title='MUX')
    for (x, y, s_) in ((5.75, 27.15, 'AND 2 ns'), (5.85, 23.2, 'XOR 4 ns'), (5.75, 19.15, 'AND 2 ns'), (12.4, 23.2, 'MUX 1 ns'), (16.1, 24.45, 'AND 2 ns'), (24.1, 27.2, 'MUX 1 ns')):
        text(ax, x, y, s_, size=8.8, color=GREY)
    # inputs
    ys_in = {'P': 26.25, 'Q': 24.6, 'R': 20.0, 'S': 17.75, 'T': 14.2}
    for nm, yy in ys_in.items():
        text(ax, 1.0, yy, nm, ha='right', size=10.6, weight='bold')
        wire(ax, [(1.2, yy), (2.4 if nm in 'QR' else 5.0, yy)])
    wire(ax, [(1.2, 26.25), a1_in[0]])
    wire(ax, [(2.4, 24.6), (2.4, a1_in[1][1]), a1_in[1]])
    wire(ax, [(2.4, 24.6), (2.4, x_in[0][1]), x_in[0]])
    junction(ax, 2.4, 24.6)
    wire(ax, [(2.4, 20.0), (2.4, x_in[1][1]), x_in[1]])
    wire(ax, [(2.4, 20.0), (2.4, a2_in[0][1]), a2_in[0]])
    junction(ax, 2.4, 20.0)
    wire(ax, [(1.2, 17.75), a2_in[1]])
    # XOR -> MUX1.0 (red false path), AND2 -> MUX1.1
    wire(ax, [x_out, (9.2, x_out[1]), (9.2, m1['ins'][0][1]), m1['ins'][0]], RED, 2.6)
    wire(ax, [a2_out, (9.2 + 0.4, a2_out[1]), (9.6, m1['ins'][1][1]), m1['ins'][1]], GREEN, 2.6)
    # MUX1 -> AND3.1 ; AND1 -> AND3.0 and MUX2.0
    wire(ax, [m1['out'], (15.6, m1['out'][1]), (15.6, a3_in[1][1]), a3_in[1]], RED, 2.6)
    wire(ax, [a1_out, (14.3, a1_out[1]), (14.3, a3_in[0][1]), a3_in[0]])
    junction(ax, 14.3, a1_out[1])
    wire(ax, [(14.3, a1_out[1]), (14.3, 29.0), (21.0, 29.0), (21.0, m2['ins'][0][1]), m2['ins'][0]])
    wire(ax, [a3_out, (20.6, a3_out[1]), (20.6, m2['ins'][1][1]), m2['ins'][1]], RED, 2.6)
    wire(ax, [m2['out'], (27.4, m2['out'][1])], RED, 2.6)
    text(ax, 27.7, m2['out'][1], 'Y', ha='left', size=11.5, weight='bold')
    # T to both selects
    wire(ax, [(1.2, 14.2), (m2['sel'][0][0], 14.2), m2['sel'][0]])
    wire(ax, [(m1['sel'][0][0], 14.2), m1['sel'][0]])
    junction(ax, m1['sel'][0][0], 14.2)
    text(ax, m1['sel'][0][0] + 0.4, 15.0, 'S0', ha='left', size=9.2)
    text(ax, m2['sel'][0][0] + 0.4, 15.0, 'S0', ha='left', size=9.2)
    # arrival times
    for (x, y, s_, col) in ((7.6, 26.6, '2', GREEN), (7.7, 22.8, '4', RED), (7.6, 18.6, '2', GREEN), (14.2, 20.0, '5', RED), (20.0, 23.5, '7', RED), (26.6, 23.4, '8', RED)):
        badge(ax, x, y, s_, col)
    text(ax, 27.7, 20.9, 'arrival\n(ns)', ha='left', size=8.6, color=GREY)
    text(ax, 0.4, 12.0, 'RED: the path Q or R → XOR → MUX → AND → MUX = 8 ns on paper. To pass the XOR the first MUX needs T = 0, to pass the AND the second MUX needs T = 1,', ha='left', size=9.8, color=RED)
    text(ax, 0.4, 11.0, 'but both selects are the same signal T. No input change can make this path carry a transition: it is a FALSE PATH.', ha='left', size=9.8, color=RED)
    text(ax, 0.4, 9.7, 'GREEN: R or S → AND → MUX → AND → MUX = 2 + 1 + 2 + 1 = 6 ns (T = 1 at both MUX): the longest path that can be used  →  key (C) 6 ns.', ha='left', size=9.8, color=GREEN, weight='bold')
    # table of the ten paths
    text(ax, 0.4, 7.9, 'All ten input-to-Y paths, found by following the netlist; "usable" = some input vector sends a transition along all of it', ha='left', size=9.6, weight='bold')
    for col in range(2):
        for r in range(5):
            d_, pth, ok_ = rows[col * 5 + r]
            yy = 6.5 - r * 1.2
            colr = GREEN if ok_ else RED
            text(ax, 0.6 + col * 26.5, yy, f'{d_:.0f} ns', ha='left', size=9.4, weight='bold', color=colr)
            text(ax, 3.2 + col * 26.5, yy, pth, ha='left', size=9.0)
            text(ax, 21.0 + col * 26.5, yy, 'usable' if ok_ else 'FALSE', ha='left', size=9.0, color=colr, weight='bold')
    # histogram of the last-change time
    text(ax, 33.0, 29.4, 'all 32 x 32 = 1024 input changes, simulated:', ha='left', size=10.0, weight='bold')
    text(ax, 33.0, 28.6, 'time of the last change of Y', ha='left', size=10.0, weight='bold')
    order = [(0.0, 'none'), (1.0, '1 ns'), (3.0, '3 ns'), (4.0, '4 ns'), (5.0, '5 ns'), (6.0, '6 ns'), (7.0, '7 ns'), (8.0, '8 ns')]
    for k, (t, lab) in enumerate(order):
        v = hist.get(t, 0)
        yy = 26.9 - k * 1.45
        text(ax, 36.0, yy, lab, ha='right', size=9.6, color=INK if t not in (7.0, 8.0) else RED)
        ax.add_patch(Rectangle((36.4, yy - 0.5), v * 0.0225, 1.0, fc=(GREY if t == 0 else (BLUE if t < 6 else ORANGE)), ec='none', alpha=0.9, zorder=2))
        text(ax, 36.4 + v * 0.0225 + 0.25, yy, f'{v}' if v else '0   never', ha='left', size=9.6, weight='bold', color=RED if t in (7.0, 8.0) else INK)
    save(fig_, 'de08_false_path')


# ====================================================================================== 7. the parameters of a flip-flop
@fig(7)
def fig_ff_params():
    fig_, ax = plt.subplots(figsize=(13.4, 7.6))
    setup(ax, (0, 50), (0, 27.6))
    text(ax, 0.2, 27.2, 'A rising-edge flip-flop:  t$_{su}$ = 3 ns,  t$_h$ = 1 ns,  clock-to-Q between 2 ns (t$_{cq,min}$) and 4 ns (t$_{cq,max}$)', ha='left', size=11.6, weight='bold')
    x0, tsc = 5.0, 1.55
    te = 10.0                                    # the active edge
    tsu, th, tcq_lo, tcq_hi = 3.0, 1.0, 2.0, 4.0
    t_end = 24.0
    # the forbidden window
    ax.add_patch(Rectangle((x0 + (te - tsu) * tsc, 2.0), (tsu + th) * tsc, 22.0, fc=LRED, ec='none', alpha=0.85, zorder=0))
    line(ax, [(x0 + (te - tsu) * tsc, 2.0), (x0 + (te - tsu) * tsc, 24.0)], RED, 1.2, 1, '--')
    line(ax, [(x0 + (te + th) * tsc, 2.0), (x0 + (te + th) * tsc, 24.0)], RED, 1.2, 1, '--')
    line(ax, [(x0 + te * tsc, 2.0), (x0 + te * tsc, 24.0)], PURPLE, 1.6, 1, '-')
    text(ax, x0 + te * tsc, 24.6, 'active clock edge', size=9.8, color=PURPLE, weight='bold')
    # clock
    wave(ax, x0, 21.6, 1.1, 0, [(te, 1), (te + 6, 0), (te + 12, 1)], t_end, tscale=tsc, color=PURPLE, lw=2.0, label='CLK', label_dx=-0.3, size=10.4)
    # four versions of D: (name, change time, verdict)
    cases = [('D', 3.0, 'legal: 7 ns before the edge', GREEN),
             ('D', 8.0, 'SETUP violation: 2 ns before the edge (needs at least 3)', RED),
             ('D', 10.5, 'HOLD violation: 0.5 ns after the edge (needs at least 1)', RED),
             ('D', 11.0, 'legal: exactly t$_h$ after the edge (zero margin)', GREEN)]
    for k, (nm, tc, verdict, col) in enumerate(cases):
        y0 = 18.0 - k * 3.1
        wave(ax, x0, y0, 1.1, 0, [(tc, 1)], t_end, tscale=tsc, color=BLUE, lw=2.0, label='D', label_dx=-0.3, size=10.4)
        ax.add_patch(Circle((x0 + tc * tsc, y0 + 0.55), 0.34, fc='white', ec=col, lw=1.6, zorder=6))
        text(ax, x0 + t_end * tsc + 0.3, y0 + 0.55, verdict, ha='left', size=9.6, color=col, weight='bold')
    # Q: what the legal case gives
    y0q = 6.4
    wave(ax, x0, y0q, 1.1, 0, [(te + tcq_hi, 1)], t_end, tscale=tsc, color=RED, lw=2.0, label='Q', label_dx=-0.3, size=10.4)
    ax.add_patch(Rectangle((x0 + (te + tcq_lo) * tsc, y0q - 0.15), (tcq_hi - tcq_lo) * tsc, 1.4, fc=LYEL, ec=ORANGE, lw=1.0, zorder=2, hatch='///', alpha=0.9))
    text(ax, x0 + (te + 3.0) * tsc, y0q + 1.9, 'Q changes somewhere in here', size=9.2, color=ORANGE, weight='bold', ha='left')
    # dimension arrows
    yd = 3.6
    arrow(ax, (x0 + (te - tsu) * tsc, yd), (x0 + te * tsc, yd), RED, 1.4, ms=9, style='<|-|>')
    text(ax, x0 + (te - tsu / 2) * tsc, yd - 0.55, 't$_{su}$ = 3 ns', size=10.2, color=RED, weight='bold')
    arrow(ax, (x0 + te * tsc, yd), (x0 + (te + th) * tsc, yd), RED, 1.4, ms=9, style='<|-|>')
    text(ax, x0 + (te + th) * tsc + 0.2, yd - 0.55, 't$_h$ = 1 ns', size=10.2, color=RED, weight='bold', ha='left')
    arrow(ax, (x0 + te * tsc, 4.0 + 1.6), (x0 + (te + tcq_lo) * tsc, 4.0 + 1.6), ORANGE, 1.4, ms=8, style='<|-|>')
    arrow(ax, (x0 + te * tsc, 4.0 + 0.7), (x0 + (te + tcq_hi) * tsc, 4.0 + 0.7), ORANGE, 1.4, ms=8, style='<|-|>')
    text(ax, x0 + (te + tcq_lo) * tsc + 0.25, 4.0 + 1.6, 't$_{cq,min}$ = 2 ns', size=9.2, color=ORANGE, weight='bold', ha='left')
    text(ax, x0 + (te + tcq_hi) * tsc + 0.25, 4.0 + 0.7, 't$_{cq,max}$ = 4 ns', size=9.2, color=ORANGE, weight='bold', ha='left')
    text(ax, x0 + (te - 0.5 * tsu + 0.5 * th) * tsc, 0.35, 'aperture = t$_{su}$ + t$_h$ = 4 ns: D must not change inside it', size=10.2, color=RED, weight='bold')
    for t in range(0, 25, 4):
        text(ax, x0 + t * tsc, 1.55, str(t), size=8.4, color=GREY)
    text(ax, x0 + 25.2 * tsc, 1.55, 'ns', ha='left', size=8.4, color=GREY)
    save(fig_, 'de08_ff_params')


# ====================================================================================== 8. the aperture of the six-NAND flip-flop, measured
@fig(8)
def fig_aperture():
    U = 20.0

    def trial(d0, lead):
        s = Sim()
        s.input('D', 'CLK')
        S.dff_edge(s, 'D', 'CLK', d=U)
        st = s.relax({'D': d0, 'CLK': 0}, {'Q': d0, 'Qb': 1 - d0})
        t_c = 20 * U
        w = s.run(st, sorted([(t_c, 'CLK', 1), (t_c - lead, 'D', 1 - d0)]), 90 * U, inertial=False)
        n_q, q_end = len(w['Q']) - 1, w['Q'][-1][1]
        if n_q == 0 and q_end == d0:
            return 'old', w, t_c
        if n_q == 1 and q_end == 1 - d0:
            return 'new', w, t_c
        return 'unresolved', w, t_c

    zones = {}
    for d0 in (0, 1):
        res = {x: trial(d0, x)[0] for x in range(-3 * 20, 3 * 20 + 1)}
        old = [x for x, v in res.items() if v == 'old']
        new = [x for x, v in res.items() if v == 'new']
        unr = [x for x, v in res.items() if v == 'unresolved']
        assert max(old) < min(unr) and max(unr) < min(new)
        zones[d0] = (-max(old) / U, min(new) / U, min(unr) / U, max(unr) / U)
    assert zones[0][:2] == (1.0, 1.0) and zones[1][:2] == (0.0, 2.0)
    cq = {}
    for d in (1, 0):
        s = Sim()
        s.input('D', 'CLK')
        S.dff_edge(s, 'D', 'CLK', d=1.0)
        st = s.relax({'D': d, 'CLK': 0}, {'Q': 1 - d, 'Qb': d})
        w = s.run(st, [(20.0, 'CLK', 1)], 60.0, inertial=False)
        cq[d] = changes(w, 'Q')[0] - 20.0
    assert cq == {1: 2.0, 0: 3.0}
    fig_, ax = plt.subplots(figsize=(13.4, 7.4))
    setup(ax, (0, 50), (0, 25.4))
    text(ax, 0.2, 25.0, 'The six-NAND flip-flop of Day 7 (every gate d): where may D change?  (measured, 20 steps per gate delay)', ha='left', size=11.6, weight='bold')
    x0, sc = 25.0, 6.4                          # x position of the clock edge, units per gate delay
    # axis
    for k in range(-3, 4):
        line(ax, [(x0 + k * sc, 6.6), (x0 + k * sc, 20.2)], '#d4d4d4', 0.8, 1, '--')
        text(ax, x0 + k * sc, 6.0, f'{-k:+d} d' if k else 'edge', size=9.2, color=GREY)
    line(ax, [(x0, 6.6), (x0, 20.6)], PURPLE, 1.8, 3)
    text(ax, x0, 21.1, 'rising clock edge', size=10, color=PURPLE, weight='bold')
    text(ax, x0 - 3 * sc, 5.0, '<  D changes BEFORE the edge', size=9.6, color=GREY, ha='left')
    text(ax, x0 + 3 * sc, 5.0, 'D changes AFTER the edge  >', size=9.6, color=GREY, ha='right')
    text(ax, x0, 4.2, 'time of the D change relative to the clock edge, in gate delays d  (positive = before the edge)', size=9.6, color=GREY)
    strips = [(0, 'D rises', 17.2), (1, 'D falls', 11.2)]
    for d0, nm, yc in strips:
        hold, setup_, ulo, uhi = zones[d0]
        # x positions: lead L is drawn at x0 - L*sc?  positive lead = before the edge = to the left
        def X(lead):
            return x0 - lead * sc
        ax.add_patch(Rectangle((X(3), yc - 1.0), X(setup_) - X(3), 2.0, fc=LGREEN, ec=GREEN, lw=1.2, zorder=2))
        ax.add_patch(Rectangle((X(setup_), yc - 1.0), X(-hold) - X(setup_), 2.0, fc=LRED, ec=RED, lw=1.2, zorder=2))
        ax.add_patch(Rectangle((X(-hold), yc - 1.0), X(-3) - X(-hold), 2.0, fc=LBLUE, ec=BLUE, lw=1.2, zorder=2))
        text(ax, X(3) + 0.3, yc + 1.55, nm, ha='left', size=11, weight='bold')
        text(ax, (X(3) + X(setup_)) / 2, yc, 'new value\ncaptured', size=9.2, color=GREEN, weight='bold')
        text(ax, (X(setup_) + X(-hold)) / 2, yc, 'unresolved', size=9.2, color=RED, weight='bold')
        text(ax, (X(-hold) + X(-3)) / 2, yc, 'old value\nkept', size=9.2, color=BLUE, weight='bold')
        dim(ax, X(setup_), X(0), yc - 1.55, f't$_{{su}}$ = {setup_:g} d', color=INK, size=9.4, above=False)
        dim(ax, X(0), X(-hold), yc - 1.55 - 0.0, '', color=INK, size=9.4, above=False) if hold > 0 else None
        if hold > 0:
            text(ax, X(-hold / 2), yc - 2.35, f't$_h$ = {hold:g} d', size=9.4, weight='bold')
        else:
            text(ax, X(0) + 1.4, yc - 2.35, 't$_h$ = 0', size=9.4, weight='bold')
        text(ax, X(-3) + 0.3, yc + 1.55, f'window {setup_ + hold:g} d wide', ha='right', size=9.4, color=RED, weight='bold')
    text(ax, 0.4, 2.7, 'Data-sheet style (the worst of each direction): t$_{su}$ = 2 d and t$_h$ = 1 d, clock-to-Q 2 d (Q rises) or 3 d (Q falls).', ha='left', size=10.2)
    text(ax, 0.4, 1.6, 'Setup and hold limits are not the same for a rising and a falling D: they come from the gates behind D inside the flip-flop.', ha='left', size=10.2)
    text(ax, 0.4, 0.5, 'Inside the unresolved zone this idealised model keeps oscillating for ever; a real flip-flop hangs near mid-level and then drops to 0 or 1 (metastability, section 12).', ha='left', size=9.4, color=GREY)
    save(fig_, 'de08_aperture')


# ====================================================================================== shared by figures 9 and 11: flip-flop A -> logic -> flip-flop B
TCQ_, TL_, TSU_, TH_ = 4, 6, 2, 2                         # ticks of 0.5 ns:  tcq 2 ns, logic 3 ns, tsu 1 ns, th 1 ns


def r2r_pass(T, skew):
    """A -> logic -> B with B's clock `skew` ticks late; True when B sees no setup or hold violation AND captures what A launched (T and skew in ticks of 0.5 ns)"""
    s = TSim()
    s.input('IN')
    s.ff('QA', 'IN', tcq=TCQ_, tsu=TSU_, th=TH_)
    s.gate('L', 'BUF', 'QA', d=TL_)
    s.ff('QB', 'L', tcq=TCQ_, tsu=TSU_, th=TH_, skew=skew)
    bits = [1, 0, 1, 1, 0, 0, 1, 0, 1, 0]
    st = s.relax({'IN': 0}, {'QA': 0, 'QB': 0})
    res = s.run(st, [(k * T + 4, 'IN', b) for k, b in enumerate(bits)], T, len(bits))
    bad = [v for v in res['setup'] + res['hold'] if v[0] == 'QB']
    sa, sb = [v for _, v in res['samples']['QA']], [v for _, v in res['samples']['QB']]
    functional = all(sb[k] == sa[k - 1] for k in range(2, len(bits)))
    return (not bad) and functional


# ====================================================================================== 9. the setup constraint on a timeline
@fig(9)
def fig_setup_timeline():
    TQ, TL, TS = 2.0, 3.0, 1.0
    t_min = TQ + TL + TS
    assert t_min == 6.0 and round(1000.0 / t_min, 2) == 166.67
    for T_, want in ((8.0, True), (6.0, True), (5.5, False), (5.0, False)):       # the timing simulator agrees with the picture
        assert r2r_pass(int(T_ * 2), 0) == want, T_
    fig_, ax = plt.subplots(figsize=(14.0, 8.6))
    setup(ax, (0, 56), (-1.2, 34.0))
    text(ax, 0.2, 33.5, 'Setup: the new data must reach the capturing flip-flop at least t$_{su}$ BEFORE the next clock edge', ha='left', size=12.2, weight='bold')
    # block diagram
    yb = 28.0
    block(ax, 8.0, yb, 6.4, 5.0, 'flip-flop A\n(launches)', fc=LYEL, ec=ORANGE, size=10.2)
    block(ax, 26.0, yb, 12.0, 5.0, 'combinational logic\nt$_{logic,max}$ = 3 ns', fc=LBLUE, ec=BLUE, size=10.2)
    block(ax, 44.0, yb, 6.4, 5.0, 'flip-flop B\n(captures)', fc=LRED, ec=RED, size=10.2)
    wire(ax, [(1.0, yb), (4.8, yb)])
    text(ax, 1.0, yb + 0.9, 'IN', ha='left', size=9.6)
    wire(ax, [(11.2, yb), (20.0, yb)])
    text(ax, 15.6, yb + 0.9, 'Q$_A$', size=9.6)
    wire(ax, [(32.0, yb), (40.8, yb)])
    text(ax, 36.4, yb + 0.9, 'D$_B$', size=9.6)
    wire(ax, [(47.2, yb), (52.0, yb)])
    text(ax, 51.8, yb + 0.9, 'Q$_B$', ha='right', size=9.6)
    wire(ax, [(3.0, 22.4), (44.0, 22.4)], PURPLE, 1.8)
    text(ax, 2.6, 22.4, 'CLK', ha='right', size=9.8, color=PURPLE, weight='bold')
    for xc in (6.4, 42.4):
        wire(ax, [(xc, 22.4), (xc, yb - 2.5)], PURPLE, 1.8)
        ax.add_patch(Polygon([(xc - 0.55, yb - 2.5), (xc, yb - 1.8), (xc + 0.55, yb - 2.5)], closed=False, fill=False, ec=PURPLE, lw=1.5, zorder=6))
    junction(ax, 6.4, 22.4, PURPLE)
    text(ax, 9.6, yb - 3.55, 't$_{cq}$ = 2 ns', size=9.6, color=ORANGE, weight='bold')
    text(ax, 45.6, yb - 3.55, 't$_{su}$ = 1 ns', size=9.6, color=RED, weight='bold')
    # timeline
    x0, tsc = 9.0, 3.4
    rows = [(8.0, 17.2, 'T = 8 ns'), (6.0, 11.6, 'T = 6 ns'), (5.0, 6.0, 'T = 5 ns')]
    for gt in range(0, 9):
        line(ax, [(x0 + gt * tsc, 19.6), (x0 + gt * tsc, 2.6)], '#dddddd', 0.8, 1, '--')
        text(ax, x0 + gt * tsc, 2.0, str(gt), size=8.8, color=GREY)
    text(ax, x0 + 8.6 * tsc, 2.0, 'ns after the launch edge', ha='left', size=8.8, color=GREY)
    line(ax, [(x0, 19.4), (x0, 2.7)], PURPLE, 2.0, 4)
    text(ax, x0, 20.1, 'launch edge', size=9.8, color=PURPLE, weight='bold')

    def seg(t0, t1, y, fc, ec, label, hatch=None, color=INK):
        ax.add_patch(Rectangle((x0 + t0 * tsc, y - 1.05), (t1 - t0) * tsc, 2.1, fc=fc, ec=ec, lw=1.3, zorder=3, hatch=hatch))
        text(ax, x0 + (t0 + t1) / 2 * tsc, y, label, size=9.6, color=color, weight='bold')

    verdicts = {8.0: ('slack = +2 ns: works', GREEN), 6.0: ('slack = 0: the fastest clock\nf$_{max}$ = 1 / 6 ns = 166.67 MHz', GREEN), 5.0: ('slack = −1 ns: SETUP VIOLATION\n(the data is 1 ns too late)', RED)}
    for T_, y, lab in rows:
        text(ax, 0.4, y, lab, ha='left', size=11.2, weight='bold')
        seg(0, TQ, y, LYEL, ORANGE, 't$_{cq}$ 2')
        seg(TQ, TQ + TL, y, LBLUE, BLUE, 'logic 3')
        seg(TQ + TL, TQ + TL + TS, y, LRED, RED, 't$_{su}$ 1')
        if T_ > t_min:
            seg(t_min, T_, y, LGREEN, GREEN, 'slack 2', hatch='///')
        line(ax, [(x0 + T_ * tsc, y - 1.75), (x0 + T_ * tsc, y + 1.75)], PURPLE, 2.6, 5)
        text(ax, x0 + T_ * tsc, y + 2.2, 'capture edge', size=8.8, color=PURPLE, weight='bold')
        vt, vc = verdicts[T_]
        text(ax, x0 + 8.9 * tsc, y, vt, ha='left', size=9.8, color=vc, weight='bold')
    # bottom formulas
    text(ax, 0.4, 0.55, 'T  ≥  t$_{cq,max}$ + t$_{logic,max}$ + t$_{su}$  =  2 + 3 + 1  =  6 ns      →      f$_{max}$ = 166.67 MHz', ha='left', size=11.2, weight='bold')
    text(ax, 0.4, -0.5, 'The launching flip-flop contributes its t$_{cq}$, the capturing flip-flop its t$_{su}$.  A capture clock that is later by the skew δ moves the capture edge out with it:  T ≥ 6 − δ.', ha='left', size=9.6)
    save(fig_, 'de08_setup')


# ====================================================================================== 10. hold and skew
def six_nand_skew_zones(d1):
    """two six-NAND flip-flops of Day 7 in series, the second clocked `skew` ticks later (20 ticks = one gate delay): (largest skew that shifts correctly,
    smallest skew with race-through), in gate delays, found by scanning the skew in steps of d/20"""
    U = 20.0

    def shift2(skew):
        s = Sim()
        s.input('D1', 'CLK')
        s.gate('CLK2', 'BUF', 'CLK', delay=float(skew))
        S.dff_edge(s, 'D1', 'CLK', 'Q1', 'Q1b', d=U, pre='a_')
        S.dff_edge(s, 'Q1', 'CLK2', 'Q2', 'Q2b', d=U, pre='b_')
        old = 1 - d1
        st = s.relax({'D1': d1, 'CLK': 0}, {'Q1': old, 'Q1b': d1, 'Q2': old, 'Q2b': d1})
        w = s.run(st, [(20 * U, 'CLK', 1)], 90 * U, inertial=False)
        assert w['Q1'][-1][1] == d1
        n2, q2 = len(w['Q2']) - 1, w['Q2'][-1][1]
        if n2 == 0 and q2 == old:
            return 'correct'
        if n2 == 1 and q2 == d1:
            return 'race-through'
        return 'unresolved'

    res = {k: shift2(k) for k in range(0, 121)}
    ok = [k for k, v in res.items() if v == 'correct']
    race = [k for k, v in res.items() if v == 'race-through']
    unr = [k for k, v in res.items() if v == 'unresolved']
    assert max(ok) < min(unr) and max(unr) < min(race) and sorted(ok + unr + race) == sorted(res)
    return max(ok) / U, min(race) / U


@fig(10)
def fig_hold_skew():
    # the textbook numbers against the timing simulator: tcq 2 ns, logic 3 ns, th 1 ns -> skew limit 2 + 3 - 1 = 4 ns, for any period that is long enough
    assert all(r2r_pass(40, k) for k in range(0, 9)) and not any(r2r_pass(40, k) for k in range(9, 14))
    zr, zf = six_nand_skew_zones(1), six_nand_skew_zones(0)
    assert zr == (1.0, 3.0) and zf == (3.0, 5.0)
    fig_, ax = plt.subplots(figsize=(14.0, 8.2))
    setup(ax, (0, 56), (-1.0, 32.6))
    text(ax, 0.2, 32.1, 'Hold: the new data must not arrive while the capturing flip-flop is still holding the old value', ha='left', size=12.2, weight='bold')
    # ---- left panel: the textbook model
    text(ax, 0.4, 29.2, 'Textbook model:  t$_{cq}$ = 2 ns,  logic = 3 ns,  t$_h$ = 1 ns', ha='left', size=10.2, weight='bold')
    text(ax, 0.4, 28.0, 'D$_B$ changes 2 + 3 = 5 ns after the launch edge (green circle); red box = hold window, t$_h$ = 1 ns', ha='left', size=9.0, color=GREY)
    x0, tsc = 7.4, 2.9
    rows = [(0.0, 23.2, 'skew 0', 'margin = 5 \u2212 (0 + 1) = 4 ns: OK', GREEN),
            (4.0, 15.8, 'skew 4 ns', 'margin = 5 \u2212 (4 + 1) = 0: OK, exactly the limit', GREEN),
            (6.0, 8.4, 'skew 6 ns', 'margin = 5 \u2212 (6 + 1) = \u22122 ns: HOLD VIOLATION', RED)]
    for gt in range(0, 9):
        line(ax, [(x0 + gt * tsc, 26.6), (x0 + gt * tsc, 3.9)], '#dddddd', 0.8, 1, '--')
        text(ax, x0 + gt * tsc, 3.3, str(gt), size=8.8, color=GREY)
    text(ax, x0 + 4.0 * tsc, 2.2, 'ns after the launch edge (the edge that sends the new data)', size=8.8, color=GREY)
    line(ax, [(x0, 26.4), (x0, 4.0)], PURPLE, 1.6, 2, '--')
    text(ax, x0, 27.0, 'launch edge', size=9.4, color=PURPLE, weight='bold')
    for sk, y, lab, verdict, col in rows:
        text(ax, 0.4, y, lab, ha='left', size=10.4, weight='bold')
        ax.add_patch(Rectangle((x0 + sk * tsc, y - 2.5), 1.0 * tsc, 4.4, fc=LRED, ec=RED, lw=1.0, ls='--', zorder=1))
        wave(ax, x0, y - 1.0, 2.0, 0, [(5.0, 1)], 8.0, tscale=tsc, color=BLUE, lw=2.2)
        ax.add_patch(Circle((x0 + 5.0 * tsc, y - 1.0), 0.28, fc='white', ec=GREEN, lw=1.6, zorder=7))
        line(ax, [(x0 + sk * tsc, y - 2.5), (x0 + sk * tsc, y + 2.2)], PURPLE, 2.8, 5)
        text(ax, x0 + sk * tsc + 0.15, y + 2.65, 'capture edge', ha='left' if sk < 5 else 'right', size=8.6, color=PURPLE, weight='bold')
        text(ax, x0 + sk * tsc + 0.55 * tsc, y - 2.05, 'hold', size=8.0, color=RED)
        text(ax, x0 + 8.0 * tsc + 0.3, y, 'D$_B$', ha='left', size=9.4, color=BLUE, weight='bold')
        text(ax, x0, y - 3.25, verdict, ha='left', size=9.0, color=col, weight='bold')
    # ---- right panel: two six-NAND flip-flops
    text(ax, 33.0, 29.2, 'Measured: two six-NAND flip-flops of Day 7 in a row', ha='left', size=10.2, weight='bold')
    text(ax, 33.0, 28.0, 'How late may the second clock be?  (every gate delay = d)', ha='left', size=9.4, color=GREY)
    xs0, sc = 34.2, 3.0
    for gt in range(0, 8):
        line(ax, [(xs0 + gt * sc, 25.6), (xs0 + gt * sc, 11.9)], '#dddddd', 0.8, 1, '--')
        text(ax, xs0 + gt * sc, 11.3, f'{gt} d', size=8.8, color=GREY)
    text(ax, xs0 + 3.5 * sc, 10.2, 'skew of the second clock', size=8.8, color=GREY)
    for (d1, nm, yc, (ok_end, race_start)) in ((1, 'data RISING', 22.0, zr), (0, 'data FALLING', 15.4, zf)):
        text(ax, xs0, yc + 2.35, nm, ha='left', size=10.2, weight='bold')
        ax.add_patch(Rectangle((xs0, yc - 1.15), ok_end * sc, 2.3, fc=LGREEN, ec=GREEN, lw=1.2, zorder=2))
        ax.add_patch(Rectangle((xs0 + ok_end * sc, yc - 1.15), (race_start - ok_end) * sc, 2.3, fc=LRED, ec=RED, lw=1.2, zorder=2))
        ax.add_patch(Rectangle((xs0 + race_start * sc, yc - 1.15), (7 - race_start) * sc, 2.3, fc=LYEL, ec=ORANGE, lw=1.2, zorder=2))
        text(ax, xs0 + ok_end * sc / 2, yc, 'correct', size=8.8, color=GREEN, weight='bold')
        text(ax, xs0 + (ok_end + race_start) / 2 * sc, yc, 'unresolved', size=8.8, color=RED, weight='bold')
        text(ax, xs0 + (race_start + 7) / 2 * sc, yc, 'race-through', size=8.8, color=ORANGE, weight='bold')
        text(ax, xs0 + ok_end * sc, yc - 1.75, f'limit {ok_end:g} d', size=8.8, weight='bold')
    text(ax, 33.0, 8.6, 'limit = t$_{cq,min}$ − t$_h$ for the direction of the data:', ha='left', size=9.4)
    text(ax, 33.0, 7.5, 'rising: 2 − 1 = 1 d      falling: 3 − 0 = 3 d', ha='left', size=9.4, weight='bold')
    text(ax, 33.0, 6.4, 'worst case of both = 2 − 1 = 1 d', ha='left', size=9.4, weight='bold')
    text(ax, 33.0, 5.2, 'race-through: the data skips a stage', ha='left', size=9.0, color=ORANGE)
    # ---- bottom
    text(ax, 0.4, 0.55, 'hold:   t$_{cq,min}$ + t$_{logic,min}$  ≥  t$_h$ + δ      →      δ  ≤  2 + 3 − 1  =  4 ns          (the period T is not in the formula)', ha='left', size=11.0, weight='bold')
    text(ax, 0.4, -0.55, 'A hold violation is checked at ONE edge (the edge that launches the data); slowing the clock never cures it, it is cured by more delay in the data path or less skew.', ha='left', size=9.6)
    save(fig_, 'de08_hold_skew')


# ====================================================================================== 11. the (period, skew) region where the circuit works
@fig(11)
def fig_period_skew():
    cells = {}
    for T in range(6, 25):                                              # ticks of 0.5 ns: periods 3 ... 12 ns
        for skew in range(-6, 13):                                      # skews -3 ... +6 ns
            if skew >= T:
                continue
            ok = r2r_pass(T, skew)
            su_ok, h_ok = T >= TCQ_ + TL_ + TSU_ - skew, skew <= TCQ_ + TL_ - TH_
            assert ok == (su_ok and h_ok), (T, skew)
            cells[(T, skew)] = (ok, su_ok, h_ok)
    assert len(cells) == 333 and sum(v[0] for v in cells.values()) == 201
    assert not any((not v[1]) and (not v[2]) for v in cells.values())     # in this window the two limits never fail together
    for (T_, s_, want) in ((12, 0, True), (11, 0, False), (10, 2, True), (9, 2, False), (16, -4, True), (15, -4, False), (14, 8, True), (14, 9, False), (40, 9, False)):
        if (T_, s_) in cells:
            assert cells[(T_, s_)][0] == want, (T_, s_)
    assert r2r_pass(40, 8) and not r2r_pass(40, 9)                      # the hold limit does not depend on the period
    fig_, ax = plt.subplots(figsize=(14.0, 8.9))
    setup(ax, (0, 56), (0.4, 34.6))
    text(ax, 0.2, 34.1, 'Where does the circuit work?  Every combination of clock period T and skew δ (capture clock minus launch clock), simulated', ha='left', size=11.8, weight='bold')
    cw, ch = 1.2, 1.28
    gx0, gy0 = 6.4, 3.6

    def cx(skew):
        return gx0 + (skew + 6) * cw

    def cy(T):
        return gy0 + (T - 6) * ch

    for (T, skew), (ok, su_ok, h_ok) in cells.items():
        if ok:
            fc, ec = '#c9e8cf', '#7fbf8a'
        elif not su_ok:
            fc, ec = '#fde2b5', '#f0b05a'
        else:
            fc, ec = '#f6c9c6', '#e08a85'
        ax.add_patch(Rectangle((cx(skew) + 0.04, cy(T) + 0.04), cw - 0.08, ch - 0.08, fc=fc, ec=ec, lw=0.6, zorder=2))
    for T in range(6, 25):
        for skew in range(-6, 13):
            if (T, skew) not in cells:
                ax.add_patch(Rectangle((cx(skew) + 0.04, cy(T) + 0.04), cw - 0.08, ch - 0.08, fc='#efefef', ec='#d8d8d8', lw=0.5, zorder=2))
    # axes
    for k in range(-3, 7):
        text(ax, cx(2 * k) + cw / 2, gy0 - 0.65, f'{k:+d}' if k else '0', size=8.8, color=GREY)
    text(ax, cx(3) + cw, gy0 - 1.55, 'skew δ = capture clock − launch clock (ns)', size=9.6, color=INK)
    for k in range(3, 13):
        text(ax, gx0 - 0.35, cy(2 * k) + ch / 2, str(k), ha='right', size=8.8, color=GREY)
    text(ax, 1.0, cy(15) + ch, 'clock period T (ns)', size=9.6, color=INK, rotation=90)
    # the two limits (cells ON the line work: zero slack)
    line(ax, [(cx(-6) + cw / 2, cy(18) + ch / 2), (cx(6) + cw / 2, cy(6) + ch / 2)], BLUE, 2.2, 6, '--')
    line(ax, [(cx(8) + cw / 2, cy(6) - 0.2), (cx(8) + cw / 2, cy(24) + ch + 0.1)], RED, 2.2, 6, '--')
    text(ax, cx(-6) + 0.2, cy(21) + ch / 2 + 0.2, 'setup limit', ha='left', size=9.6, color=BLUE, weight='bold', rotation=0)
    text(ax, cx(-6) + 0.2, cy(21) + ch / 2 - 0.85, 'T = 6 − δ', ha='left', size=9.6, color=BLUE, weight='bold')
    text(ax, cx(8) + cw / 2 + 0.3, cy(24) + ch + 0.7, 'hold limit δ = 4 ns', ha='left', size=9.6, color=RED, weight='bold')
    # the four marked points
    marks = [('A', 12, 0), ('B', 10, 2), ('C', 14, 8), ('D', 16, -4)]
    for nm, T, skew in marks:
        ax.add_patch(Circle((cx(skew) + cw / 2, cy(T) + ch / 2), 0.5, fc='white', ec=INK, lw=1.5, zorder=8))
        text(ax, cx(skew) + cw / 2, cy(T) + ch / 2, nm, size=9.2, weight='bold', z=9)
    # right-hand explanation
    xr = 31.6
    text(ax, xr, 31.6, 'One square = one simulation of the circuit of figure 9', ha='left', size=10.2, weight='bold')
    text(ax, xr, 30.5, '(t$_{cq}$ 2, logic 3, t$_{su}$ 1, t$_h$ 1 ns; 10 data bits) with period T and skew δ.', ha='left', size=9.4)
    text(ax, xr, 29.4, '333 squares, 201 work, and every square agrees with the formulas.', ha='left', size=9.4)
    for k, (fc, ec, lab) in enumerate((('#c9e8cf', '#7fbf8a', 'works'), ('#fde2b5', '#f0b05a', 'SETUP violated   (T < 6 − δ)'),
                                       ('#f6c9c6', '#e08a85', 'HOLD violated   (δ > 4 ns, whatever T)'), ('#efefef', '#d8d8d8', 'not simulated (skew ≥ period)'))):
        yy = 27.7 - k * 1.45
        ax.add_patch(Rectangle((xr, yy - 0.5), 1.4, 1.0, fc=fc, ec=ec, lw=0.8))
        text(ax, xr + 2.0, yy, lab, ha='left', size=9.4)
    text(ax, xr, 21.4, 'Marked points (on or next to a limit: zero slack, still works)', ha='left', size=10.0, weight='bold')
    for k, (nm, lab) in enumerate((('A', 'δ = 0:  T ≥ 2 + 3 + 1 = 6 ns  →  166.67 MHz'),
                                   ('B', 'δ = +1 ns (capture clock late):  T ≥ 5 ns  →  200 MHz'),
                                   ('C', 'δ = +4 ns:  the hold limit; above it no period works'),
                                   ('D', 'δ = −2 ns (capture clock early):  T ≥ 8 ns  →  125 MHz'))):
        yy = 19.9 - k * 1.55
        ax.add_patch(Circle((xr + 0.7, yy), 0.5, fc='white', ec=INK, lw=1.3))
        text(ax, xr + 0.7, yy, nm, size=8.8, weight='bold')
        text(ax, xr + 1.8, yy, lab, ha='left', size=9.2)
    text(ax, xr, 13.3, 'Late capture clock (δ > 0):  more time for setup, less for hold.', ha='left', size=9.6, weight='bold', color=BLUE)
    text(ax, xr, 12.0, 'Early capture clock (δ < 0):  less time for setup, more for hold.', ha='left', size=9.6, weight='bold', color=BLUE)
    text(ax, xr, 10.7, 'A longer period cures a SETUP violation and never a HOLD violation.', ha='left', size=9.6, weight='bold', color=RED)
    text(ax, xr, 9.0, 'setup:  T ≥ t$_{cq,max}$ + t$_{logic,max}$ + t$_{su}$ − δ', ha='left', size=9.8)
    text(ax, xr, 7.8, 'hold:    δ ≤ t$_{cq,min}$ + t$_{logic,min}$ − t$_h$', ha='left', size=9.8)
    save(fig_, 'de08_period_skew')


# ====================================================================================== 12. pipelining, throughput and latency
def _pipeline_sim(seg, tcq, tsu, th, T, bits, offset=2):
    """registers R0 .. Rk, segment i (a buffer of seg[i] ticks) between R(i) and R(i+1); the input changes `offset` ticks after each edge"""
    s = TSim()
    s.input('IN')
    s.ff('R0', 'IN', tcq=tcq, tsu=tsu, th=th)
    prev = 'R0'
    for i, d_ in enumerate(seg):
        s.gate(f'L{i}', 'BUF', prev, d=d_)
        s.ff(f'R{i + 1}', f'L{i}', tcq=tcq, tsu=tsu, th=th)
        prev = f'R{i + 1}'
    st = s.relax({'IN': bits[0]}, {f'R{i}': 0 for i in range(len(seg) + 1)})
    return s, s.run(st, [(k * T + offset, 'IN', b) for k, b in enumerate(bits)], T, len(bits) + len(seg) + 2)


def _pipeline_min_T(seg, tcq, tsu, th=1, t_hi=80):
    import random
    rg = random.Random(7)
    streams = [[k % 2 for k in range(30)]] + [[rg.randint(0, 1) for _ in range(30)] for _ in range(3)]
    ok = {}
    for T in range(1, t_hi + 1):
        ok[T] = True
        for bits in streams:
            _, r = _pipeline_sim(seg, tcq, tsu, th, T, bits)
            if r['setup'] or r['hold']:
                ok[T] = False
                break
    best = None
    for T in range(t_hi, 0, -1):
        if ok[T]:
            best = T
        else:
            break
    return best


@fig(12)
def fig_pipeline():
    TICK, L_, TCQ_P, TSU_P = 0.5, 24, 2, 1                              # 12 ns of logic, tcq 1 ns, tsu 0.5 ns
    ks = (1, 2, 3, 4, 6, 12)
    tab = {}
    for k in ks:
        t_sim = _pipeline_min_T([L_ // k] * k, TCQ_P, TSU_P)
        assert t_sim == TCQ_P + L_ // k + TSU_P, (k, t_sim)
        T_ns = t_sim * TICK
        tab[k] = (T_ns, round(1000.0 / T_ns, 2), k * T_ns, tab[1][0] / T_ns if k > 1 else 1.0)       # the speed-up is kept unrounded and rounded once, for display
    assert {k: v[0] for k, v in tab.items()} == {1: 13.5, 2: 7.5, 3: 5.5, 4: 4.5, 6: 3.5, 12: 2.5}
    assert {k: v[1] for k, v in tab.items()} == {1: 74.07, 2: 133.33, 3: 181.82, 4: 222.22, 6: 285.71, 12: 400.0}
    assert {k: v[2] for k, v in tab.items()} == {1: 13.5, 2: 15.0, 3: 16.5, 4: 18.0, 6: 21.0, 12: 30.0}
    assert {k: round(v[3], 3) for k, v in tab.items()} == {1: 1.0, 2: 1.8, 3: 2.455, 4: 3.0, 6: 3.857, 12: 5.4}
    assert [f'{tab[k][3]:.2f}' for k in ks] == ['1.00', '1.80', '2.45', '3.00', '3.86', '5.40']
    # 2023 Q24: three flip-flops in series, 1 GHz, t_cq 0.3 ns, t_su 0.2 ns, t_h 0.1 ns (ticks of 0.1 ns, period 10 ticks)
    Tq = 10
    bits = [1, 0, 1, 1, 0, 0, 1, 0, 1, 1, 0, 1, 0, 0, 1, 1]
    s24 = TSim()
    s24.input('IN')
    prev = 'IN'
    for i in range(4):                                                  # Q0, Q1, Q2 and the flip-flop that READS the output
        s24.ff(f'Q{i}', prev, tcq=3, tsu=2, th=1)
        prev = f'Q{i}'
    st = s24.relax({'IN': bits[0]}, {f'Q{i}': 0 for i in range(4)})
    r24 = s24.run(st, [(k * Tq + 4, 'IN', b) for k, b in enumerate(bits)], Tq, len(bits) + 6)
    assert r24['setup'] == [] and r24['hold'] == []
    w24 = r24['waves']

    fig_, ax = plt.subplots(figsize=(14.0, 10.4))
    setup(ax, (0, 56), (-2.4, 41.6))
    text(ax, 0.2, 41.1, 'Pipelining and shift registers: clock rate, throughput and latency', ha='left', size=12.4, weight='bold')
    text(ax, 0.2, 39.7, 'A pipeline: 12 ns of logic cut into k equal stages by registers (t$_{cq}$ = 1 ns, t$_{su}$ = 0.5 ns); T = t$_{cq}$ + 12/k + t$_{su}$; every period measured by simulation', ha='left', size=9.6, color=GREY)
    # ---- table
    rows = [['k', 'period T (ns)', 'clock (MHz)', 'latency k·T (ns)', 'speed-up']]
    for k in ks:
        T_ns, mhz, lat, sp = tab[k]
        rows.append([str(k), f'{T_ns:g}', f'{mhz:.2f}', f'{lat:g}', f'{sp:.2f}'])
    rh = 1.9
    table(ax, 0.4, 37.8, [3.2, 7.2, 6.6, 8.4, 6.4], rows, row_h=rh, size=9.8, aligns=['center'] * 5, fills={0: LGREY})
    # ---- bars next to the table
    bx_c, bx_l = 34.5, 45.6
    text(ax, bx_c, 38.2, 'clock rate (0 to 400 MHz)', ha='left', size=9.4, color=BLUE, weight='bold')
    text(ax, bx_l, 38.2, 'latency (0 to 30 ns)', ha='left', size=9.4, color=ORANGE, weight='bold')
    for r, k in enumerate(ks):
        yy = 37.8 - (r + 1) * rh - rh / 2
        T_ns, mhz, lat, sp = tab[k]
        ax.add_patch(Rectangle((bx_c, yy - 0.55), mhz / 400.0 * 10.2, 1.1, fc=LBLUE, ec=BLUE, lw=1.0, zorder=3))
        ax.add_patch(Rectangle((bx_l, yy - 0.55), lat / 30.0 * 9.8, 1.1, fc=LYEL, ec=ORANGE, lw=1.0, zorder=3))
    text(ax, 0.4, 22.5, '• speed-up = T(1) / T(k) is always below k: the overhead t$_{cq}$ + t$_{su}$ = 1.5 ns is paid in EVERY stage,', ha='left', size=9.6)
    text(ax, 0.4, 21.4, '   and below (12 + 1.5) / 1.5 = 9 however many stages are used (k = 12 gives 5.4).', ha='left', size=9.6)
    text(ax, 0.4, 20.3, '• latency = k · T GROWS with k: pipelining raises the throughput (one result per period), not the speed of one result.', ha='left', size=9.6)

    # ---- 2023 Q24: the shift register
    text(ax, 0.2, 18.3, '2023 Q24: three D flip-flops in series, clock 1 GHz (t$_{cq}$ 0.3 ns, t$_{su}$ 0.2 ns, t$_h$ 0.1 ns): simulated', ha='left', size=10.4, weight='bold')
    x0, tsc, t_a, t_b = 9.2, 4.9, 1.0, 9.0                               # time in ns: window [1, 9]

    def X(t):
        return x0 + (t - t_a) * tsc

    lanes = [('CLK', 15.6), ('Input = D$_0$', 12.4), ('Q$_0$ = D$_1$', 9.2), ('Q$_1$ = D$_2$', 6.0), ('Q$_2$ = Output', 2.8)]
    for m in range(1, 10):
        line(ax, [(X(m), 17.0), (X(m), 1.4)], '#d8d8d8', 0.8, 1, '--')
        text(ax, X(m), 17.4, f'edge {m}' if m > 0 else '', size=8.2, color=PURPLE)
    for nm, yy in lanes:
        text(ax, x0 - 0.5, yy, nm, ha='right', size=9.4, weight='bold')
    wave(ax, x0, 15.0, 1.2, 0, [(0.0, 1)] + sum(([(m + 0.5 - t_a, 0), (m + 1.0 - t_a, 1)] for m in range(1, 9)), []), t_b - t_a, tscale=tsc, color=PURPLE, lw=2.0)
    hi = 3                                                              # the highlighted bit: b3
    for lane_i, (nm, yy) in enumerate(lanes[1:]):
        for k in range(0, 8):
            ta = (k + 0.4 if lane_i == 0 else k + 1 + 0.3 + (lane_i - 1)) if lane_i else k + 0.4
            if lane_i == 0:
                ta = k + 0.4
            else:
                ta = k + lane_i + 0.3
            tb = ta + 1.0
            lo_, hi_ = max(ta, t_a), min(tb, t_b)
            if hi_ - lo_ < 0.25:
                continue
            net = {0: 'IN', 1: 'Q0', 2: 'Q1', 3: 'Q2'}[lane_i]
            mid = int(round((ta + tb) / 2 * 10))
            assert at(w24, net, mid) == bits[k], (net, k)               # the cell shows what the simulator says
            fc, ec = (LYEL, ORANGE) if k == hi else (LBLUE, BLUE)
            c = 0.14
            xa, xb = X(lo_), X(hi_)
            ax.add_patch(Polygon([(xa, yy), (xa + c, yy + 0.8), (xb - c, yy + 0.8), (xb, yy), (xb - c, yy - 0.8), (xa + c, yy - 0.8)], closed=True, fc=fc, ec=ec, lw=1.3, zorder=3))
            if hi_ - lo_ > 0.6:
                text(ax, (xa + xb) / 2, yy, f'b{k}={bits[k]}', size=8.6, color=ORANGE if k == hi else INK, weight='bold' if k == hi else 'normal', z=6)
    # the journey of one bit and the two numbers
    arrow(ax, (X(hi + 1.0), 0.45), (X(hi + 4.0), 0.45), RED, 1.8, ms=11, style='<|-|>')
    text(ax, X(hi + 2.5), -0.45, 'latency = 3 clock periods = 3 ns', size=9.8, color=RED, weight='bold')
    text(ax, X(1.0) + 0.1, -1.7, 'b3 is captured by the first flip-flop at edge 4 and by the circuit that reads the output at edge 7: 3 periods later.', ha='left', size=9.0, color=GREY)
    text(ax, 55.8, 15.6, 'throughput:\none bit per period\n= 1 bit / 1 ns\n= 1000 Mbit/s', ha='right', size=9.6, color=BLUE, weight='bold', va='center', linespacing=1.3)
    save(fig_, 'de08_pipeline')

if __name__ == '__main__':
    todo = [int(a) for a in sys.argv[1:]] or sorted(FIGS)
    for k in todo:
        FIGS[k]()
