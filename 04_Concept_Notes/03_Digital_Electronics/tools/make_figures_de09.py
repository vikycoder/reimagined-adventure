"""Regenerates every Day 9 figure in ../figures (prefix de09_).   Needs: matplotlib numpy pillow, and pdftoppm (poppler) for the seven past-paper crops
Usage:  python3 make_figures_de09.py            (all figures)      python3 make_figures_de09.py 3 7      (only figures 3 and 7)
Every waveform, every state sequence and every number drawn comes from the simulator ESim of de09_lib.py and from the next-state functions of that file
(the same netlists as verify_de09.py); each figure function asserts the numbers it prints.  Figure 0 crops the seven past-paper questions out of
../../../02_Previous_Year_Papers (needs pdftoppm).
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
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle, Arc   # noqa: E402

from fig_helpers import Figs                                          # noqa: E402  (also sets the shared matplotlib style)
from de09_lib import (ESim, val, word, state_changes, clock_wave, ripple_counter, graph_info, bits, ring_next, johnson_next, fib_lfsr_next, run_lengths, is_primitive_taps, poly_str)   # noqa: E402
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


def Q(s, i):
    return (s >> i) & 1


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
    init = val(w, net, t0)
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


def clock_tri(ax, x, y, size=0.2):
    ax.add_patch(Polygon([(x, y - size), (x, y + size), (x + 1.6 * size, y)], closed=True, fc='white', ec='#444444', lw=1.3, zorder=6))


def ff(ax, x, y, kind='T', w=1.5, h=1.9, bubble_clk=False, qbar=True, label=None, fc='#f4f7fb', title_size=10.5):
    """an edge-triggered flip-flop symbol with its lower-left corner at (x, y); returns the outer ends of its pins:
    dict(D = data/toggle input, CK = clock, Q, QN)"""
    ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec='#444444', lw=1.5, zorder=3))
    d = (x - 0.4, y + 0.74 * h)
    ck = (x - 0.4, y + 0.24 * h)
    q = (x + w + 0.4, y + 0.74 * h)
    qn = (x + w + 0.4, y + 0.24 * h)
    line(ax, [d, (x, d[1])], '#444444', 1.4, 3)
    text(ax, x + 0.16, d[1], kind, ha='left', size=title_size, weight='bold', z=6)
    if bubble_clk:
        line(ax, [ck, (x - 0.2, ck[1])], '#444444', 1.4, 3)
        ax.add_patch(Circle((x - 0.1, ck[1]), 0.1, fc='white', ec='#444444', lw=1.3, zorder=6))
    else:
        line(ax, [ck, (x, ck[1])], '#444444', 1.4, 3)
    clock_tri(ax, x, ck[1], 0.17)
    line(ax, [(x + w, q[1]), q], '#444444', 1.4, 3)
    text(ax, x + w - 0.14, q[1], 'Q', ha='right', size=title_size - 0.5, z=6)
    if qbar:
        line(ax, [(x + w, qn[1]), qn], '#444444', 1.4, 3)
        text(ax, x + w - 0.14, qn[1], r'$\overline{Q}$', ha='right', size=title_size - 0.5, z=6)
    if label:
        text(ax, x + w / 2, y + h + 0.22, label, size=9.4, color=GREY)
    return dict(D=d, CK=ck, Q=q, QN=qn)


def render_page(pdf, page, dpi=170):
    d = tempfile.mkdtemp()
    subprocess.run(['pdftoppm', '-r', str(dpi), '-f', str(page), '-l', str(page), '-png', pdf, os.path.join(d, 'p')], check=True)
    f = [x for x in os.listdir(d) if x.endswith('.png')][0]
    from PIL import Image
    return Image.open(os.path.join(d, f)).convert('RGB')


# ====================================================================================== 0. the seven past-paper questions
@fig(0)
def fig_pyq_crops():
    crops = [('de09_pyq_2019q25', '2019', 15, (170, 1062, 1290, 1452)),
             ('de09_pyq_2021q46', '2021', 33, (215, 826, 1232, 1346)),
             ('de09_pyq_2023q63', '2023', 43, (170, 170, 1236, 655)),
             ('de09_pyq_2024q42', '2024', 32, (170, 180, 1236, 1130)),
             ('de09_pyq_2025q45', '2025', 40, (170, 170, 1236, 1580)),
             ('de09_pyq_2026q27', '2026', 27, (170, 212, 1236, 968)),
             ('de09_pyq_2026q49', '2026', 46, (170, 212, 1236, 1775))]
    for name, year, page, box_ in crops:
        im = render_page(os.path.join(PAPERS, year, f'GATE{year}_EC_QuestionPaper.pdf'), page)
        out = im.crop(box_)
        out.save(os.path.join(OUT, name + '.png'))
        print('wrote', name, out.size)


# ====================================================================================== 1. the ripple counter
@fig(1)
def fig_ripple():
    PER, HALF, TPD = 20, 10, 2
    n = 3
    clk = clock_wave(HALF, 2 * 9 + 1, HALF, start_level=1)               # falling edges at 10, 30, ..., 170
    w = ripple_counter(n, TPD, clk, src='Q', edge='fall', init_clk=1).run(200)
    for k in range(10):                                                  # the count after k falling edges, read just before the next one
        t = 0 if k == 0 else HALF + PER * (k - 1) + 16
        assert word(w, ['Q0', 'Q1', 'Q2'], t) == k % 8, (k, t)
    fig_, ax = plt.subplots(figsize=(12.6, 7.4))
    setup(ax, (0, 16.0), (-0.5, 14.2))
    text(ax, 8.0, 13.8, 'A 3-bit asynchronous (ripple) up counter: every stage divides the frequency by 2', size=12.6, weight='bold')
    # ---- circuit
    pins = []
    xs = [2.7, 7.3, 11.9]
    for i, x in enumerate(xs):
        pins.append(ff(ax, x, 9.4, 'T', bubble_clk=True, label=f'stage {i}'))
    text(ax, 0.55, 10.2, 'CLK', ha='right', size=10.4, weight='bold')
    wire(ax, [(0.65, 9.85), (xs[0] - 0.4, 9.85)], INK, 1.5)
    arrow(ax, (0.62, 9.85), (0.7, 9.85), INK, 1.5, ms=1)
    for i, x in enumerate(xs):
        px = pins[i]
        wire(ax, [(px['D'][0] - 0.02, px['D'][1]), (px['D'][0] - 0.5, px['D'][1])], INK, 1.4)
        text(ax, px['D'][0] - 0.62, px['D'][1], '1', ha='right', size=10, weight='bold', color=GREEN)
        wire(ax, [px['Q'], (px['Q'][0] + 0.55, px['Q'][1])], INK, 1.5)
        junction(ax, px['Q'][0] + 0.55, px['Q'][1])
        text(ax, px['Q'][0] + 0.62, px['Q'][1] + 0.28, f'Q{i}', ha='left', size=10.6, weight='bold', color=BLUE)
        if i < n - 1:                                                   # Q_i drives the clock of the next stage
            nx = pins[i + 1]
            wire(ax, [(px['Q'][0] + 0.55, px['Q'][1]), (px['Q'][0] + 0.55, nx['CK'][1] + 0.0), (nx['CK'][0] - 0.0, nx['CK'][1])], INK, 1.5)
        else:
            wire(ax, [(px['Q'][0] + 0.55, px['Q'][1]), (px['Q'][0] + 1.0, px['Q'][1])], INK, 1.5)
    # CLK bus to stage 0 clock pin
    wire(ax, [(0.7, 9.85), (0.7, pins[0]['CK'][1]), (pins[0]['CK'][0], pins[0]['CK'][1])], INK, 1.5)
    text(ax, 8.0, 12.3, 'toggle flip-flops (T = 1), active on the FALLING edge of their clock input (bubble);  stage 0 is clocked by CLK,\n'
                        'stage i by the Q output of stage i-1.  Each Q falls once for every two falls of the previous one.', size=9.8, color=GREY, linespacing=1.4)
    # ---- waveforms
    x0, tsc = 1.9, 0.0735
    y_top = 7.2
    rows = [('CLK', 'CLK', INK, 'f'), ('Q0', 'Q0', BLUE, 'f/2'), ('Q1', 'Q1', RED, 'f/4'), ('Q2', 'Q2', GREEN, 'f/8')]
    ys = [y_top - 1.8 * k for k in range(4)]
    for (lab, net, col, ff_), yy in zip(rows, ys):
        lane(ax, w, net, x0, yy - 1.0, 1.0, tsc, 0, 190, None, col, 2.1)
        text(ax, x0 - 0.25, yy - 0.5, lab, ha='right', size=11.2, weight='bold', color=col)
        text(ax, x0 + 190 * tsc + 0.2, yy - 0.5, ff_, ha='left', size=10.2, color=col)
    for j in range(9):                                                   # falling-edge markers
        te = HALF + PER * j
        line(ax, [(x0 + te * tsc, y_top + 0.15), (x0 + te * tsc, ys[-1] - 1.25)], '#c8c8c8', 0.8, 1, '--')
    # count strip
    ytxt = ys[-1] - 1.75
    for k in range(10):
        ta = 0 if k == 0 else HALF + PER * (k - 1) + TPD * 3 / 2
        tb = HALF + PER * k if k < 9 else 190
        text(ax, x0 + (ta + tb) / 2 * tsc, ytxt, str(k % 8), size=11.2, weight='bold')
        text(ax, x0 + (ta + tb) / 2 * tsc, ytxt - 0.5, format(k % 8, '03b'), size=8.8, color=GREY)
    text(ax, x0 - 0.25, ytxt, 'count', ha='right', size=10.2, color=GREY)
    text(ax, x0 - 0.25, ytxt - 0.5, 'Q2Q1Q0', ha='right', size=8.8, color=GREY)
    text(ax, x0 + 5, y_top + 0.55, 'falling edges of CLK (dashed)', ha='left', size=9, color=GREY)
    # annotation on the stagger
    text(ax, x0 + 190 * tsc, ytxt - 1.25, 'The tiny lag after each edge is the propagation delay t$_{pd}$ of one stage; it adds up along the chain (Section 3 of the note).', ha='right', size=9.4, color=GREY)
    save(fig_, 'de09_ripple_counter')


# ====================================================================================== 2. the four ripple wirings
@fig(2)
def fig_wirings():
    PER, HALF, TPD = 20, 10, 2
    cases = [('A', 'fall', 'Q', 'falling-edge flip-flops, clocked from Q', 'UP'),
             ('B', 'fall', 'QN', 'falling-edge flip-flops, clocked from $\\overline{Q}$', 'DOWN'),
             ('C', 'rise', 'Q', 'rising-edge flip-flops, clocked from Q', 'DOWN'),
             ('D', 'rise', 'QN', 'rising-edge flip-flops, clocked from $\\overline{Q}$', 'UP')]
    fig_, axes = plt.subplots(2, 2, figsize=(13.4, 8.6))
    seqs = {}
    for (tag, edge, src, title, direction), ax in zip(cases, axes.flat):
        init_clk = 1 if edge == 'fall' else 0
        clk = clock_wave(HALF, 2 * 9 + 1, HALF, start_level=init_clk)
        w = ripple_counter(3, TPD, clk, src=src, edge=edge, init_clk=init_clk).run(200)
        # the count read just before each next active edge (3 stages settled)
        first = HALF if edge == 'fall' else HALF                              # the first active edge of the clock
        counts = [word(w, ['Q0', 'Q1', 'Q2'], 0)]
        for j in range(8):
            counts.append(word(w, ['Q0', 'Q1', 'Q2'], first + PER * j + 16))
        up = [k % 8 for k in range(9)]
        dn = [(-k) % 8 for k in range(9)]
        assert counts == (up if direction == 'UP' else dn), (tag, counts)
        seqs[tag] = counts
        setup(ax, (0, 15.6), (-0.1, 7.0))
        ax.set_title(f'({tag})  {title}', fontsize=11.4, fontweight='bold', pad=4)
        xs = [1.6, 6.0, 10.4]
        pins = []
        for i, x in enumerate(xs):
            pins.append(ff(ax, x, 4.0, 'T', w=1.4, h=1.8, bubble_clk=(edge == 'fall'), label=f'stage {i}', title_size=9.8))
        text(ax, 0.2, 4.72, 'CLK', ha='left', size=9.4, weight='bold')
        wire(ax, [(0.95, 4.45), (0.95, pins[0]['CK'][1]), (pins[0]['CK'][0], pins[0]['CK'][1])], INK, 1.4)
        for i, px in enumerate(pins):
            wire(ax, [px['D'], (px['D'][0] - 0.35, px['D'][1])], INK, 1.3)
            text(ax, px['D'][0] - 0.42, px['D'][1], '1', ha='right', size=8.6, color=GREEN, weight='bold')
            outp = px['Q'] if src == 'Q' else px['QN']
            unused = px['QN'] if src == 'Q' else px['Q']
            if i < 2:
                nx = pins[i + 1]
                bx = outp[0] + 0.5
                wire(ax, [outp, (bx, outp[1]), (bx, nx['CK'][1]), nx['CK']], RED if src == 'QN' else BLUE, 1.7)
            else:
                wire(ax, [outp, (outp[0] + 0.5, outp[1])], RED if src == 'QN' else BLUE, 1.7)
        # tapped outputs Q_i: a short stub up from the Q pin with a label (the counter outputs are always the Q pins)
        for i, px in enumerate(pins):
            qx, qy = px['Q']
            if src == 'QN':
                wire(ax, [(qx - 0.0, qy), (qx + 0.25, qy)], INK, 1.3)
                text(ax, qx + 0.3, qy + 0.1, f'Q{i}', ha='left', size=9.2, weight='bold', color=BLUE)
            else:
                text(ax, qx + 0.3, qy + 0.38, f'Q{i}', ha='left', size=9.2, weight='bold', color=BLUE)
        # sequence + direction
        col = GREEN if direction == 'UP' else RED
        ax.add_patch(FancyBboxPatch((0.2, 0.1), 15.1, 2.95, boxstyle='round,pad=0.02,rounding_size=0.25', fc='#fafafa', ec=col, lw=1.8))
        text(ax, 0.6, 2.45, f'counts {direction}', ha='left', size=12.0, weight='bold', color=col)
        text(ax, 15.0, 2.45, 'Q2Q1Q0 after each clock:', ha='right', size=9.4, color=GREY)
        seq_txt = '  '.join(format(c, '03b') for c in counts[:7]) + ' ...'
        text(ax, 7.75, 1.5, seq_txt, size=11.2, weight='bold', family='monospace')
        text(ax, 7.75, 0.62, 'decimal:  ' + ', '.join(str(c) for c in counts[:7]) + ', ...', size=9.4, color=GREY)
    fig_.suptitle('The four ways to chain toggle flip-flops into a ripple counter (checked by simulation from the reset state 000)', fontsize=13, fontweight='bold', y=0.995)
    fig_.tight_layout(rect=(0, 0.04, 1, 0.97), h_pad=2.2)
    fig_.text(0.5, 0.012, 'Rule: the next stage toggles when Q$_i$ FALLS (1 to 0) in (A) and (D), and when Q$_i$ RISES (0 to 1) in (B) and (C).\n'
              'A fall of Q$_i$ is a carry into the next bit (the count goes UP); a rise is a borrow (the count goes DOWN).',
              ha='center', va='bottom', fontsize=9.8, color=INK, linespacing=1.4)
    save(fig_, 'de09_four_wirings')


# ====================================================================================== 3. settling of a ripple counter
@fig(3)
def fig_settle():
    TPD, N, T0, STROBE = 50, 4, 100, 30
    names = [f'Q{i}' for i in range(N)]

    def run_from(k, n_edges, t_end):
        clk = clock_wave(115, n_edges, T0, start_level=1)               # falling edges at 100, 330, ...
        init = {f'Q{i}': (k >> i) & 1 for i in range(N)}
        return ripple_counter(N, TPD, clk, 'Q', 'fall', init_clk=1).run(t_end, init)

    settle = []
    for k in range(16):                                                 # one falling edge applied to every starting count
        w1 = run_from(k, 1, 600)
        last = max(t for n_ in names for t, _ in w1[n_][1:])
        settle.append(last - T0)
        assert settle[-1] == min(N, (k ^ (k + 1)).bit_length()) * TPD, (k, settle[-1])
    assert settle[7] == settle[15] == N * TPD == 200 and settle[0] == 50 and settle[3] == 150
    w = run_from(7, 4, 480)                                             # 0111 -> 1000 at the edge at 100, then 1000 -> 1001 at 330
    seq = state_changes(w, names, 0, 480)
    assert seq == [(0, 7), (150, 6), (200, 4), (250, 0), (300, 8), (380, 9)], seq
    T_MIN = N * TPD + STROBE
    assert T_MIN == 230 and abs(1e3 / T_MIN - 4.3478) < 1e-3                # 230 ns -> 4.348 MHz

    fig_ = plt.figure(figsize=(14.6, 7.0))
    ax = fig_.add_axes([0.0, 0.0, 0.665, 1.0])
    setup(ax, (0, 16.6), (-1.4, 13.3))
    text(ax, 8.3, 12.85, 'Ripple counter, 4 stages, t$_{pd}$ = 50 ns per stage: the count 0111 becomes 1000 only after 4 delays', size=12.3, weight='bold')
    x0, tsc, t_end = 1.9, 0.0305, 440
    lane_cols = [INK, BLUE, RED, GREEN, ORANGE]
    yb = [10.4 - 1.75 * k for k in range(5)]
    shade(ax, x0, tsc, 0, 150, 300, 2.75, 11.7, LRED, 0.75)
    shade(ax, x0, tsc, 0, 0, 150, 2.75, 11.7, LGREEN, 0.5)
    shade(ax, x0, tsc, 0, 300, 380, 2.75, 11.7, LGREEN, 0.5)
    clkw = {'CLK': [(0, 1), (T0, 0), (215, 1), (330, 0)]}
    for lab, net, col, yy in zip(['CLK'] + names, ['CLK'] + names, lane_cols, yb):
        src = clkw if net == 'CLK' else w
        lane(ax, src, net, x0, yy, 0.95, tsc, 0, t_end, None, col, 2.1)
        text(ax, x0 - 0.2, yy + 0.47, lab, ha='right', size=11.2, weight='bold', color=col)
    for t in (T0, 330):
        line(ax, [(x0 + t * tsc, 11.7), (x0 + t * tsc, 2.75)], ORANGE if t == T0 else '#999999', 1.0, 1, '--')
    text(ax, x0 + T0 * tsc, 11.95, 'active edge', size=9.2, color=GREY)
    text(ax, x0 + 330 * tsc, 11.95, 'next active edge', size=9.2, color=GREY)
    # the delay between the edges of consecutive lanes
    for i, (ta, tb) in enumerate([(100, 150), (150, 200), (200, 250), (250, 300)]):
        ya = yb[i] + 0.48
        yc = yb[i + 1] + 0.48
        arrow(ax, (x0 + ta * tsc, ya), (x0 + ta * tsc, yc + 0.03), '#999999', 1.0, ms=7)
        dim(ax, x0 + ta * tsc + 0.02, x0 + tb * tsc, yb[i + 1] + 0.95 + 0.32, '', color=GREY, size=8, lw=1.0)
    for i, (ta, tb) in enumerate([(100, 150), (150, 200), (200, 250), (250, 300)]):
        text(ax, x0 + (ta + tb) / 2 * tsc, yb[i + 1] + 1.22, 't$_{pd}$', size=8.8, color=GREY)
    # the state strip
    ys = 1.55
    bounds = [0, 150, 200, 250, 300, 380, t_end]
    states = [7, 6, 4, 0, 8, 9]
    for (ta, tb), s_ in zip(zip(bounds, bounds[1:]), states):
        ok = s_ in (7, 8, 9)
        ax.add_patch(Rectangle((x0 + ta * tsc, ys - 0.5), (tb - ta) * tsc, 1.0, fc=(LGREEN if ok else LRED), ec='#888888', lw=0.8, zorder=2))
        text(ax, x0 + (ta + tb) / 2 * tsc, ys + 0.12, str(s_), size=12, weight='bold', color=(GREEN if ok else RED), z=6)
        text(ax, x0 + (ta + tb) / 2 * tsc, ys - 0.27, format(s_, '04b'), size=8.2, color=GREY, z=6)
    text(ax, x0 - 0.2, ys + 0.1, 'count', ha='right', size=10.4, color=GREY)
    text(ax, x0 - 0.2, ys - 0.3, 'Q3Q2Q1Q0', ha='right', size=8.4, color=GREY)
    text(ax, x0 + 225 * tsc, 2.42, 'wrong counts on the outputs: 6, 4, 0', size=9.2, color=RED, weight='bold')
    # settling time and the minimum period
    yd = 0.35
    arrow(ax, (x0 + T0 * tsc, yd), (x0 + 300 * tsc, yd), INK, 1.4, ms=9, style='<|-|>')
    text(ax, x0 + 200 * tsc, yd + 0.33, 'settling time = 4 x 50 = 200 ns', size=9.8, weight='bold')
    arrow(ax, (x0 + 300 * tsc, yd), (x0 + 330 * tsc, yd), RED, 1.4, ms=8, style='<|-|>')
    text(ax, x0 + 345 * tsc, yd + 0.33, 'strobe 30 ns', size=9.2, color=RED, ha='left', weight='bold')
    yd2 = -0.5
    arrow(ax, (x0 + T0 * tsc, yd2), (x0 + 330 * tsc, yd2), PURPLE, 1.6, ms=9, style='<|-|>')
    text(ax, x0 + 215 * tsc, yd2 - 0.36, 'T$_{min}$ = 4 t$_{pd}$ + t$_{strobe}$ = 230 ns   ->   f$_{max}$ = 1 / 230 ns = 4.348 MHz', size=10.0, weight='bold', color=PURPLE)
    # ----- right: settling time after the edge that leaves each count
    ax2 = fig_.add_axes([0.715, 0.2, 0.275, 0.62])
    cols = {50: GREEN, 100: BLUE, 150: ORANGE, 200: RED}
    ax2.barh(range(16), settle, color=[cols[v] for v in settle], height=0.72, zorder=3)
    ax2.set_yticks(range(16))
    ax2.set_yticklabels([f'{k:2d}  ({format(k, "04b")})' for k in range(16)], fontsize=8.6, family='monospace')
    ax2.invert_yaxis()
    ax2.set_xlim(0, 235)
    ax2.set_xticks([0, 50, 100, 150, 200])
    ax2.tick_params(axis='x', labelsize=9)
    ax2.grid(axis='x', color='#dddddd', lw=0.8, zorder=0)
    ax2.set_axisbelow(True)
    for sp in ('top', 'right'):
        ax2.spines[sp].set_visible(False)
    for k, v in enumerate(settle):
        ax2.text(v + 4, k, f'{v // TPD}', va='center', fontsize=8.6, color=GREY)
    ax2.set_xlabel('ns after the active edge (simulated)', fontsize=9.6)
    ax2.set_title('time to settle after the edge that\nleaves count k  (bar label = stages that flip)', fontsize=10.2, fontweight='bold', pad=8)
    fig_.text(0.715, 0.09, 'From count k to k+1, the number of stages that flip is\n(trailing 1s of k) + 1, at most 4: so 7 (0111) and\n15 (1111) are the worst cases.', fontsize=9.4, color=INK, va='top', linespacing=1.35)
    save(fig_, 'de09_ripple_settle')


# ====================================================================================== 4. MOD-6 by asynchronous clear
@fig(4)
def fig_mod_n_clear():
    TPD, TDEC, TCLR, PER = 10, 5, 5, 60
    clk = clock_wave(PER // 2, 2 * 8 + 1, PER // 2, start_level=1)       # falling edges at 30, 90, ..., 450
    w = ripple_counter(3, TPD, clk, 'Q', 'fall', init_clk=1, clear=[1, 2], t_dec=TDEC, t_clr=TCLR).run(510)
    for k in range(9):                                                    # stable counts: 0 1 2 3 4 5 0 1 2
        t = 0 if k == 0 else PER // 2 + PER * (k - 1) + 45
        assert word(w, ['Q0', 'Q1', 'Q2'], t) == k % 6, (k, t)
    seq = state_changes(w, ['Q0', 'Q1', 'Q2'], 0, 510)
    te = PER // 2 + 5 * PER                                              # the edge that takes 5 (101) to 0 : 330
    chain = [(t - te, s) for t, s in seq if te < t <= te + 40]
    assert word(w, ['Q0', 'Q1', 'Q2'], te) == 5 and chain == [(10, 4), (20, 6), (30, 0)], chain            # 101 -> 100 -> 110 -> 000
    assert TDEC + TCLR == 10
    pulses = [(t, v) for t, v in w['CLR'][1:]]
    assert [v for _, v in pulses][:2] == [1, 0] and pulses[0][0] == te + 25 and pulses[1][0] == te + 35     # CLR high for 10 ns
    fig_, ax = plt.subplots(figsize=(16.4 * 0.74, 19.4 * 0.74))
    setup(ax, (0, 16.4), (-4.4, 15.0))
    text(ax, 8.2, 14.6, 'MOD-6 counter: a 3-bit ripple counter cleared asynchronously as soon as it shows 6 (110)', size=12.6, weight='bold')
    xs = [2.6, 7.0, 11.4]
    pins = [ff(ax, x, 11.0, 'T', bubble_clk=True, label=f'stage {i}') for i, x in enumerate(xs)]
    text(ax, 0.3, 12.0, 'CLK', ha='left', size=10.4, weight='bold')
    wire(ax, [(0.2, 11.456), (pins[0]['CK'][0], pins[0]['CK'][1])], INK, 1.5)
    for i, px in enumerate(pins):
        wire(ax, [px['D'], (px['D'][0] - 0.4, px['D'][1])], INK, 1.4)
        text(ax, px['D'][0] - 0.46, px['D'][1], '1', ha='right', size=10, weight='bold', color=GREEN)
        wire(ax, [px['Q'], (px['Q'][0] + 0.55, px['Q'][1])], INK, 1.5)
        junction(ax, px['Q'][0] + 0.55, px['Q'][1])
        text(ax, px['Q'][0] + 0.12, px['Q'][1] + 0.3, f'Q{i}', ha='left', size=10.6, weight='bold', color=BLUE)
        if i < 2:
            nx = pins[i + 1]
            wire(ax, [(px['Q'][0] + 0.55, px['Q'][1]), (px['Q'][0] + 0.55, nx['CK'][1]), nx['CK']], INK, 1.5)
        else:
            wire(ax, [(px['Q'][0] + 0.55, px['Q'][1]), (px['Q'][0] + 1.0, px['Q'][1])], INK, 1.5)
    # asynchronous clear bus
    bus_y = 9.6
    cx = [xs[i] + 0.75 for i in range(3)]
    for c in cx:
        arrow(ax, (c, bus_y), (c, 11.0), RED, 1.5, ms=9)
        junction(ax, c, bus_y, RED)
        text(ax, c + 0.16, 10.35, 'CLR', ha='left', size=8.8, color=RED)
    wire(ax, [(13.0, bus_y), (cx[0], bus_y)], RED, 1.6)
    # decode gate
    ins, out = and_gate(ax, 10.0, 8.0, n=2, w=1.0, h=1.0)
    q1_tap = (pins[1]['Q'][0] + 0.55, pins[1]['Q'][1])
    wire(ax, [q1_tap, (q1_tap[0], ins[0][1]), ins[0]], INK, 1.5)
    junction(ax, q1_tap[0], q1_tap[1] - 0.0)
    q2_tap = (pins[2]['Q'][0] + 0.55, pins[2]['Q'][1])
    wire(ax, [q2_tap, (q2_tap[0], 6.95), (9.6, 6.95), (9.6, ins[1][1]), ins[1]], INK, 1.5)
    wire(ax, [out, (13.0, out[1]), (13.0, bus_y)], RED, 1.6)
    text(ax, 10.5, 8.0, 'AND', size=8.6, color=GREY)
    text(ax, 9.3, ins[0][1] + 0.3, 'Q1', ha='right', size=9.4, color=BLUE, weight='bold')
    text(ax, 12.0, 6.68, 'Q2', ha='center', size=9.4, color=BLUE, weight='bold')
    text(ax, 12.3, 8.28, 'CLR', ha='center', size=9.6, color=RED, weight='bold')
    text(ax, 0.3, 8.4, 'Decode the first state that must not be shown:\n6 = 110, so AND the 1-bits (Q2, Q1).\nWhen it appears, CLR = 1 clears every stage,\nand the count restarts at 0.', ha='left', size=9.8, va='center', color=INK, linespacing=1.4)
    # ---- waveforms
    x0, tsc, t_end = 1.9, 0.0262, 510
    names = ['CLK', 'Q0', 'Q1', 'Q2', 'CLR']
    cols = [INK, BLUE, RED, GREEN, PURPLE]
    yb = [5.0 - 1.3 * k for k in range(5)]
    for nm, col, yy in zip(names, cols, yb):
        lane(ax, w if nm != 'CLK' else {'CLK': [(0, 1)] + [(t, v) for t, v in clk]}, nm, x0, yy, 0.8, tsc, 0, t_end, None, col, 2.0)
        text(ax, x0 - 0.2, yy + 0.4, nm, ha='right', size=11, weight='bold', color=col)
    time_grid(ax, x0, yb[0] + 0.95, yb[-1] - 0.2, tsc, 0, t_end, 60, None, size=8.2)
    text(ax, x0 - 0.2, yb[-1] - 0.48, 'ns', ha='right', size=8.6, color=GREY)
    # strip of states
    ys = yb[-1] - 1.2
    for k in range(9):
        ta = 0 if k == 0 else PER // 2 + PER * (k - 1) + 30
        tb = PER // 2 + PER * k if k < 8 else t_end
        ok = True
        ax.add_patch(Rectangle((x0 + ta * tsc, ys - 0.4), (tb - ta) * tsc, 0.8, fc=LGREEN, ec='#888888', lw=0.8, zorder=2))
        text(ax, x0 + (ta + tb) / 2 * tsc, ys, str(k % 6), size=11.5, weight='bold', color=GREEN, z=6)
    for k in range(1, 9):
        ta = PER // 2 + PER * (k - 1)
        if k % 6 == 0:                                                    # the edge from 5: 5 -> 4 -> 6 -> 0 inside these 30 ns
            ax.add_patch(Rectangle((x0 + (ta + 10) * tsc, ys - 0.4), 20 * tsc, 0.8, fc=LRED, ec=RED, lw=0.9, zorder=3))
    text(ax, x0 - 0.2, ys, 'count', ha='right', size=10.2, color=GREY)
    # zoom callout for the first wrap edge (te = 330)
    xg = x0 + (te + 20) * tsc
    arrow(ax, (xg, ys - 0.45), (xg - 0.6, ys - 1.15), RED, 1.4, ms=9)
    text(ax, xg - 0.7, ys - 1.65, 'After the edge from count 5 the stages show 100 (4) for 10 ns, then 110 (6) for\nt$_{dec}$ + t$_{clr}$ = 5 + 5 = 10 ns, then 000.  The 6 is a glitch (a spike on Q1 and on CLR),\nnever a stable count.', ha='right', size=9.4, color=RED, va='center', linespacing=1.4)
    text(ax, 0.3, -3.9, 'Simulated with t$_{pd}$ = 10 ns per stage, t$_{dec}$ = 5 ns (AND gate), t$_{clr}$ = 5 ns (clear to Q), clock period 60 ns.', ha='left', size=8.8, color=GREY)
    save(fig_, 'de09_mod_n_clear')


# ====================================================================================== 5. synchronous counter
def sync_counter_sim(n, chain, P, tcq=10, tand=5, txor=4, start=7, n_edges=6, first=30, t_end=None):
    """n-bit synchronous binary counter made of T flip-flops (D = Q xor T with an XOR delay `txor`), common clock with period P.  The simulator needs the data to arrive
    strictly BEFORE the clock edge, i.e. it models a setup time of 1 tick.
    chain=True : T_i = T_(i-1) AND Q_(i-1)  (a chain of 2-input ANDs);  chain=False : T_i = one (i)-input AND of Q0..Q_(i-1)."""
    s = ESim()
    edges = []
    for j in range(n_edges):
        edges += [(first + P * j, 1), (first + P * j + P // 2, 0)]
    s.drive('CLK', edges, init=0)
    s.gate('D0', lambda q: 1 - q, ['Q0'], txor)
    s.gate('T1', lambda q: q, ['Q0'], 0)
    for i in range(2, n):
        if chain:
            s.gate(f'T{i}', lambda a, b: a & b, [f'T{i - 1}', f'Q{i - 1}'], tand)
        else:
            s.gate(f'T{i}', lambda *q: int(all(q)), [f'Q{j}' for j in range(i)], tand)
    for i in range(1, n):
        s.gate(f'D{i}', lambda q, t: q ^ t, [f'Q{i}', f'T{i}'], txor)
    for i in range(n):
        s.ff(f'Q{i}', f'D{i}', 'CLK', 'rise', tcq=tcq)
    init = {f'Q{i}': (start >> i) & 1 for i in range(n)}
    # consistent initial values of the T / D nets (start state `start`)
    for i in range(1, n):
        init[f'T{i}'] = int(all((start >> j) & 1 for j in range(i)))
    init['D0'] = 1 - (start & 1)
    for i in range(1, n):
        init[f'D{i}'] = ((start >> i) & 1) ^ init[f'T{i}']
    return s.run(t_end or (first + P * n_edges + 30), init)


def sync_works(n, chain, P, start=0, n_edges=None):
    """True when the counter counts correctly through every transition of a full cycle (and one more edge) at clock period P"""
    n_edges = n_edges or (1 << n) + 1
    w = sync_counter_sim(n, chain, P, start=start, n_edges=n_edges)
    names = [f'Q{i}' for i in range(n)]
    for j in range(1, n_edges + 1):                                       # state read 5 ns before the next edge (or 40 ns after the last one)
        t = 30 + P * j - 1 if j < n_edges else 30 + P * (j - 1) + 40
        if word(w, names, t) != (start + j) % (1 << n):
            return False
    return True


@fig(5)
def fig_sync():
    TCQ, TAND, TXOR = 10, 5, 4                                            # + 1 ns of setup that the simulator requires = the 5 ns "T-input stage"
    pmin_chain = next(P for P in range(8, 80) if sync_works(4, True, P))
    pmin_flat = next(P for P in range(8, 80) if sync_works(4, False, P))
    assert pmin_chain == TCQ + 2 * TAND + TXOR + 1 == 25 and pmin_flat == TCQ + TAND + TXOR + 1 == 20
    assert not sync_works(4, True, 24) and sync_works(4, True, 25) and not sync_works(4, False, 19) and sync_works(4, False, 20)
    P = 25
    w = sync_counter_sim(4, True, P, start=6, n_edges=3)
    names = [f'Q{i}' for i in range(4)]
    seq = state_changes(w, names, 20, 100)
    assert seq == [(20, 6), (40, 7), (65, 8), (90, 9)], seq               # every bit of the count changes together, 10 ns after the edge
    assert w['T3'] == [(0, 0), (50, 1), (70, 0)], w['T3']                  # T3 rises 2 AND delays after Q0 rose (30 + 10 + 10), then falls with the count 1000
    fig_ = plt.figure(figsize=(17.4 * 0.8, 16.0 * 0.8))
    ax = fig_.add_axes([0, 0, 1, 1])
    setup(ax, (0, 17.4), (-3.8, 12.2))
    text(ax, 8.7, 11.75, 'Synchronous 4-bit counter: one clock for all flip-flops, the counting logic decides who toggles', size=13, weight='bold')
    xs = [2.0 + 4.0 * i for i in range(4)]
    yf = 8.6
    pins = [ff(ax, x, yf, 'T', label=f'stage {i}') for i, x in enumerate(xs)]
    for i, px in enumerate(pins):
        wire(ax, [px['Q'], (px['Q'][0] + 0.4, px['Q'][1])], INK, 1.5)
        text(ax, px['Q'][0] + 0.1, px['Q'][1] + 0.3, f'Q{i}', ha='left', size=10.6, weight='bold', color=BLUE)
    # T0 = 1
    wire(ax, [pins[0]['D'], (pins[0]['D'][0] - 0.4, pins[0]['D'][1])], INK, 1.4)
    text(ax, pins[0]['D'][0] - 0.46, pins[0]['D'][1], '1', ha='right', size=10, weight='bold', color=GREEN)
    # T1 = Q0
    j0 = (pins[0]['Q'][0] + 0.4, pins[0]['Q'][1])
    wire(ax, [j0, pins[1]['D']], INK, 1.5)
    junction(ax, *j0)
    text(ax, 5.0, pins[1]['D'][1] - 0.32, 'T1 = Q0', ha='center', size=9.2, color=PURPLE, weight='bold')
    # AND chain
    ya = 6.5
    a_in, a_out = and_gate(ax, 8.35, ya, n=2, w=0.8, h=1.0)
    b_in, b_out = and_gate(ax, 12.35, ya, n=2, w=0.8, h=1.0)
    j1 = (pins[1]['Q'][0] + 0.25, pins[1]['Q'][1])
    j2 = (pins[2]['Q'][0] + 0.25, pins[2]['Q'][1])
    wire(ax, [pins[1]['Q'], j1], INK, 1.5)
    wire(ax, [pins[2]['Q'], j2], INK, 1.5)
    junction(ax, *j1)
    junction(ax, *j2)
    wire(ax, [j0, (j0[0], a_in[1][1]), a_in[1]], INK, 1.5)
    wire(ax, [j1, (j1[0], a_in[0][1]), a_in[0]], INK, 1.5)
    wire(ax, [a_out, (a_out[0], pins[2]['D'][1]), pins[2]['D']], INK, 1.5)
    junction(ax, *a_out)
    wire(ax, [a_out, (9.9, a_out[1]), (9.9, b_in[1][1]), b_in[1]], INK, 1.5)
    wire(ax, [j2, (j2[0], b_in[0][1]), b_in[0]], INK, 1.5)
    wire(ax, [b_out, (b_out[0], pins[3]['D'][1]), pins[3]['D']], INK, 1.5)
    text(ax, 8.65, ya, 'AND', size=8.6, color=GREY)
    text(ax, 12.65, ya, 'AND', size=8.6, color=GREY)
    text(ax, a_out[0] + 0.15, 7.3, 'T2 = Q0 Q1', ha='left', size=9.4, color=PURPLE, weight='bold')
    text(ax, b_out[0] + 0.15, 7.3, 'T3 = Q0 Q1 Q2', ha='left', size=9.4, color=PURPLE, weight='bold')
    # clock bus
    cy = 7.9
    wire(ax, [(0.5, cy), (xs[3] - 0.55, cy)], INK, 1.6)
    text(ax, 0.5, cy + 0.28, 'CLK', ha='left', size=10.4, weight='bold')
    for i, px in enumerate(pins):
        wire(ax, [(xs[i] - 0.55, cy), (xs[i] - 0.55, px['CK'][1]), px['CK']], INK, 1.5)
        junction(ax, xs[i] - 0.55, cy)
    text(ax, 0.5, 6.3, 'Every flip-flop sees the same clock edge,\nso every Q changes t$_{cq}$ after it:\nno ripple, no wrong intermediate counts.', ha='left', size=9.8, va='center', linespacing=1.45)
    # ---- waveforms (period 25 ns = the minimum for this chain)
    x0, tsc, t0, t1 = 1.9, 0.19, 20, 100
    rows = [('CLK', 'CLK', INK), ('Q0', 'Q0', BLUE), ('Q1', 'Q1', RED), ('Q2', 'Q2', GREEN), ('Q3', 'Q3', ORANGE), ('T3', 'T3', PURPLE)]
    yb = [4.55 - 0.9 * k for k in range(6)]
    for (lab, net, col), yy in zip(rows, yb):
        lane(ax, w, net, x0, yy, 0.58, tsc, t0, t1, None, col, 2.0)
        text(ax, x0 - 0.2, yy + 0.29, lab, ha='right', size=10.6, weight='bold', color=col)
    for te in (30, 55, 80):
        line(ax, [(x0 + (te - t0) * tsc, yb[0] + 0.85), (x0 + (te - t0) * tsc, yb[-1] - 0.15)], '#bbbbbb', 0.9, 1, '--')
    text(ax, x0 + (30 - t0) * tsc, yb[0] + 1.05, 'edge 1', size=8.6, color=GREY)
    text(ax, x0 + (55 - t0) * tsc, yb[0] + 1.05, 'edge 2', size=8.6, color=GREY)
    text(ax, x0 + (80 - t0) * tsc, yb[0] + 1.05, 'edge 3', size=8.6, color=GREY)
    # counts under the lanes
    ys = yb[-1] - 0.62
    bounds = [20, 40, 65, 90, 100]
    for (ta, tb), s_ in zip(zip(bounds, bounds[1:]), (6, 7, 8, 9)):
        ax.add_patch(Rectangle((x0 + (ta - t0) * tsc, ys - 0.27), (tb - ta) * tsc, 0.54, fc=LGREEN, ec='#888888', lw=0.8, zorder=2))
        text(ax, x0 + (ta + tb - 2 * t0) / 2 * tsc, ys, f'{s_}  ({format(s_, "04b")})', size=9.4, weight='bold', color=GREEN, z=6)
    text(ax, x0 - 0.2, ys, 'count', ha='right', size=9.8, color=GREY)
    # dimensions after edge 1 at t = 30: t_cq, the AND chain up to T3, the XOR + setup stage, edge 2 at 55
    yd2 = ys - 0.95
    arrow(ax, (x0 + (30 - t0) * tsc, yd2), (x0 + (40 - t0) * tsc, yd2), INK, 1.3, ms=8, style='<|-|>')
    arrow(ax, (x0 + (40 - t0) * tsc, yd2), (x0 + (50 - t0) * tsc, yd2), PURPLE, 1.3, ms=8, style='<|-|>')
    arrow(ax, (x0 + (50 - t0) * tsc, yd2), (x0 + (55 - t0) * tsc, yd2), RED, 1.3, ms=8, style='<|-|>')
    for xx in (30, 40, 50, 55):
        line(ax, [(x0 + (xx - t0) * tsc, yd2 - 0.15), (x0 + (xx - t0) * tsc, yd2 + 0.15)], '#777777', 0.9, 3)
    text(ax, x0 + (35 - t0) * tsc, yd2 - 0.34, 't$_{cq}$ = 10', size=8.8)
    text(ax, x0 + (45 - t0) * tsc, yd2 - 0.34, '2 t$_{and}$ = 10', size=8.8, color=PURPLE)
    text(ax, x0 + (52.5 - t0) * tsc, yd2 - 0.7, 'XOR 4 + t$_{su}$ 1 = 5', size=8.8, color=RED)
    text(ax, x0 + (62 - t0) * tsc, yd2 - 0.05, 'The period must cover the whole path from one edge to the next:\nT $\\geq$ t$_{cq}$ + 2 t$_{and}$ + (XOR + t$_{su}$) = 10 + 10 + 5 = 25 ns', ha='left', va='center', size=9.6, color=INK, linespacing=1.45)
    text(ax, 0.4, -3.35, 'Simulated (t$_{cq}$ = 10, t$_{and}$ = 5, XOR 4 + t$_{su}$ 1 = 5 ns), through a full count cycle: the chain counter works at T = 25 ns and fails at 24 ns; with one 3-input AND per stage (no chain)\n'
         'it works down to T = t$_{cq}$ + t$_{and}$ + 5 = 20 ns.  For n bits the chain needs t$_{cq}$ + (n-2) t$_{and}$ + 5; the flat version stays at t$_{cq}$ + t$_{and}$ + 5 if the wide ANDs are as fast.', ha='left', size=8.8, color=GREY, linespacing=1.45)
    save(fig_, 'de09_sync_counter')


# ====================================================================================== 6. design of a MOD-6 counter with T flip-flops
def table_down(ax, x, y, col_w, rows, row_h=0.78, size=10, fills=None, header_rows=1, vlines=(), grey_rows=(), bold_cols=()):
    """a table for a y-DOWN axes: top-left corner (x, y); `rows` = lists of strings"""
    total = sum(col_w)
    for r, row in enumerate(rows):
        yy = y + r * row_h
        if fills and r in fills:
            ax.add_patch(Rectangle((x, yy), total, row_h, fc=fills[r], ec='none', zorder=1))
        cx = x
        for c, cell in enumerate(row):
            col = GREY if r in grey_rows else INK
            text(ax, cx + col_w[c] / 2, yy + row_h / 2, cell, size=size, weight='bold' if (r < header_rows or c in bold_cols) else 'normal', color=col, z=5)
            cx += col_w[c]
        line(ax, [(x, yy + row_h), (x + total, yy + row_h)], '#999999' if r >= header_rows else '#333333', 0.9 if r >= header_rows else 1.4, 2)
    line(ax, [(x, y), (x + total, y)], '#333333', 1.4, 2)
    cx = x
    for c, wd in enumerate(col_w[:-1]):
        cx += wd
        if c in vlines:
            line(ax, [(cx, y), (cx, y + len(rows) * row_h)], '#333333', 1.2, 2)
    return y + len(rows) * row_h


def node(ax, x, y, label, fc='#ffffff', ec=INK, r=0.62, size=9.2, lw=1.6, color=INK, ls='-'):
    ax.add_patch(Circle((x, y), r, fc=fc, ec=ec, lw=lw, ls=ls, zorder=4))
    text(ax, x, y, label, size=size, weight='bold', color=color, z=6)


def edge(ax, p, q, r=0.62, color=INK, lw=1.6, ls='-', ms=11, r2=None, rad=0.0):
    """an arrow between two circles (centres p and q, radius r) that starts and stops on their rims"""
    dx, dy = q[0] - p[0], q[1] - p[1]
    d = math.hypot(dx, dy)
    ux, uy = dx / d, dy / d
    a = (p[0] + ux * r, p[1] + uy * r)
    b = (q[0] - ux * (r2 or r) - 0.02 * ux, q[1] - uy * (r2 or r) - 0.02 * uy)
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle='-|>', mutation_scale=ms, lw=lw, color=color, ls=ls, shrinkA=0, shrinkB=0, zorder=3,
                                 connectionstyle=f'arc3,rad={rad}'))


@fig(6)
def fig_mod6_design():
    from digital_lib import minimise, sop_expr
    from kmap_draw import draw_kmap
    nxt = {s: (s + 1) % 6 for s in range(6)}
    Tv = {(s, i): ((s >> i) & 1) ^ ((nxt[s] >> i) & 1) for s in range(6) for i in range(3)}
    cov = {i: minimise([s for s in range(6) if Tv[(s, i)]], [6, 7], 3) for i in range(3)}
    exprs = {i: sop_expr(cov[i]['covers'][0], 'CBA') for i in range(3)}
    assert exprs == {0: '1', 1: "C'A", 2: 'BA + CA'}, exprs                    # T0 = 1, T1 = Q2' Q0, T2 = Q1 Q0 + Q2 Q0

    def realised_next(s):
        q = [(s >> i) & 1 for i in range(3)]
        t0 = 1
        t1 = (1 - q[2]) & q[0]
        t2 = (q[1] & q[0]) | (q[2] & q[0])
        return s ^ (t0 | (t1 << 1) | (t2 << 2))
    assert [realised_next(s) for s in range(8)] == [1, 2, 3, 4, 5, 0, 7, 2]       # the valid cycle, and 6 -> 7 -> 2
    info = graph_info(realised_next, 8)
    assert info['cycles'] == [[0, 1, 2, 3, 4, 5]] and info['depth'][6] == 2 and info['depth'][7] == 1

    fig_, ax = plt.subplots(figsize=(27.0 * 0.56, 13.4 * 0.56))
    ax.set_xlim(0, 27.0)
    ax.set_ylim(13.4, 0)
    ax.set_aspect('equal')
    ax.axis('off')
    fig_.subplots_adjust(left=0.005, right=0.995, top=0.995, bottom=0.005)
    text(ax, 13.5, 0.55, 'Designing a MOD-6 counter with T flip-flops: state table, K-maps with don\'t-cares, and what the unused states do', size=13, weight='bold')
    # ---- 1. state table
    text(ax, 0.3, 1.55, '1. State table', ha='left', size=11.2, weight='bold')
    text(ax, 0.3, 2.15, 'T flip-flop: T = Q xor Q$^+$ (toggle exactly when the bit changes)', ha='left', size=9.2, color=GREY)
    rows = [['Q2', 'Q1', 'Q0', 'Q2$^+$', 'Q1$^+$', 'Q0$^+$', 'T2', 'T1', 'T0']]
    for s in range(8):
        pres = list(format(s, '03b'))
        if s < 6:
            nx = list(format(nxt[s], '03b'))
            tt = [str(Tv[(s, 2)]), str(Tv[(s, 1)]), str(Tv[(s, 0)])]
        else:
            nx, tt = ['X'] * 3, ['X'] * 3
        rows.append(pres + nx + tt)
    wd = [0.95] * 3 + [1.05] * 3 + [0.95] * 3
    table_down(ax, 0.3, 2.6, wd, rows, row_h=0.82, size=10.6, vlines=(2, 5), grey_rows=(7, 8), fills={7: '#f5f5f5', 8: '#f5f5f5'})
    text(ax, 0.3, 10.3, 'Rows 110 and 111 are not used: their next state and\nT inputs are don\'t-cares (X), free to make the logic smaller.', ha='left', size=9.4, color=INK, linespacing=1.4, va='top')
    # ---- 2. K-maps
    text(ax, 11.2, 1.55, '2. K-map for each T input', ha='left', size=11.2, weight='bold')
    specs = [(2, 'T2', {3: 1, 5: 1}, [dict(cells=[3, 7], color=BLUE), dict(cells=[5, 7], color=RED)], 'T2 = Q1 Q0 + Q2 Q0'),
             (1, 'T1', {1: 1, 3: 1}, [dict(cells=[1, 3], color=BLUE)], 'T1 = $\\overline{Q2}$ Q0'),
             (0, 'T0', {s: 1 for s in range(6)}, [dict(cells=list(range(8)), color=GREEN)], 'T0 = 1')]
    for k, (i, nm, ones, groups, label) in enumerate(specs):
        y0 = 3.5 + k * 3.35
        x0 = 13.0
        vals = {m: 0 for m in range(8)}
        vals.update({m: 1 for m in range(6) if Tv[(m, i)]})
        vals.update({6: 'X', 7: 'X'})
        assert {m for m in range(6) if vals[m] == 1} == set(ones), (nm, vals)
        draw_kmap(ax, 3, vals, groups, x0=x0, y0=y0, cs=0.95, names='CBA', corner=False, fs_val=12, fs_head=9)
        text(ax, x0 - 0.3, y0 - 0.36 * 0.95, 'Q2 \\ Q1Q0', ha='right', size=8.2, color=GREY, style='italic')
        text(ax, 11.2, y0 + 0.95, nm, ha='left', size=13, weight='bold', color=PURPLE)
        text(ax, x0 + 4 * 0.95 + 0.25, y0 + 0.95, label, ha='left', size=10.6, weight='bold')
    text(ax, 13.0, 13.0, 'X cells (110, 111) are used as 1 wherever that makes a bigger loop.', ha='left', size=9.2, color=GREY)
    # ---- 3. state diagram
    text(ax, 21.0, 1.55, '3. What the circuit really does', ha='left', size=11.2, weight='bold')
    cx, cy, R = 23.4, 6.15, 2.75
    pos = {s: (cx + R * math.cos(math.radians(-90 + 60 * s)), cy + R * math.sin(math.radians(-90 + 60 * s))) for s in range(6)}
    for s in range(6):
        edge(ax, pos[s], pos[(s + 1) % 6], 0.66, INK, 1.7)
    for s in range(6):
        node(ax, *pos[s], format(s, '03b'), fc=LGREEN, ec=GREEN, r=0.66, size=9.4)
        ux, uy = math.cos(math.radians(-90 + 60 * s)), math.sin(math.radians(-90 + 60 * s))
        text(ax, pos[s][0] + ux * 1.18, pos[s][1] + uy * 1.0, str(s), size=9.2, color=GREY)
    p6, p7 = (21.9, 11.45), (25.2, 11.45)
    node(ax, *p6, '110', fc=LRED, ec=RED, r=0.66, size=9.4, ls='--')
    node(ax, *p7, '111', fc=LRED, ec=RED, r=0.66, size=9.4, ls='--')
    edge(ax, p6, p7, 0.66, RED, 1.7, '--')
    edge(ax, p7, pos[2], 0.66, RED, 1.7, '--', rad=-0.25)
    text(ax, 21.0, 12.7, 'Unused states 6 and 7 are not stable: 6 (110) goes to 7 (111),\nthen 7 goes to 2 (010).  The counter corrects itself within 2 clocks.\n(Checked with the realised T equations: next states 0..7 = 1, 2, 3, 4, 5, 0, 7, 2.)', ha='left', size=9.0, color=RED, linespacing=1.4, va='center')
    text(ax, cx, cy, 'MOD-6\nsequence', size=9.6, color=GREY, linespacing=1.3)
    save(fig_, 'de09_mod6_design')


# ====================================================================================== 7. the decade (BCD) counter
@fig(7)
def fig_bcd():
    def jk_next(s):
        q = [(s >> i) & 1 for i in range(4)]
        J = [1, (1 - q[3]) & q[0], q[1] & q[0], q[2] & q[1] & q[0]]
        K = [1, q[0], q[1] & q[0], q[0]]
        out = 0
        for i in range(4):                                             # JK: 00 hold, 01 reset, 10 set, 11 toggle
            nq = (J[i] & (1 - q[i])) | ((1 - K[i]) & q[i])
            out |= nq << i
        return out
    nx = [jk_next(s) for s in range(16)]
    assert nx[:10] == [1, 2, 3, 4, 5, 6, 7, 8, 9, 0] and nx[10:] == [11, 4, 13, 4, 15, 0], nx
    info = graph_info(jk_next, 16)
    assert info['cycles'] == [list(range(10))] and [info['depth'][s] for s in range(10, 16)] == [2, 1, 2, 1, 2, 1]
    fig_, ax = plt.subplots(figsize=(26.5 * 0.52, 14.2 * 0.52))
    ax.set_xlim(0, 26.5)
    ax.set_ylim(14.2, 0)
    ax.set_aspect('equal')
    ax.axis('off')
    fig_.subplots_adjust(left=0.005, right=0.995, top=0.995, bottom=0.005)
    text(ax, 13.2, 0.55, 'A decade (BCD) counter: 10 states in a 4-bit counter, the other 6 states are unused', size=13, weight='bold')
    cx, cy, R, r = 6.3, 7.0, 4.3, 0.6
    ang = lambda k: math.radians(-90 + 36 * k)
    pos = {k: (cx + R * math.cos(ang(k)), cy + R * math.sin(ang(k))) for k in range(10)}
    for k in range(10):
        edge(ax, pos[k], pos[(k + 1) % 10], r, INK, 1.7)
    for k in range(10):
        node(ax, *pos[k], format(k, '04b'), fc=LGREEN, ec=GREEN, r=r, size=8.6)
        text(ax, pos[k][0] + 1.0 * math.cos(ang(k)) * 1.0, pos[k][1] + 1.0 * math.sin(ang(k)) * 1.0, str(k), size=9.4, color=GREY)
    text(ax, cx, cy, 'counts 0 to 9,\nthen back to 0', size=10.4, color=GREY, linespacing=1.35)
    un = {14: (15.4, 2.35), 15: (12.6, 2.35), 10: (15.4, 9.6), 11: (12.6, 9.6), 12: (15.4, 12.6), 13: (12.6, 12.6)}
    for s, p in un.items():
        node(ax, *p, format(s, '04b'), fc=LRED, ec=RED, r=r, size=8.6, ls='--')
        text(ax, p[0], p[1] - 0.95, str(s), size=9.4, color=GREY)
    for a, b in ((10, 11), (12, 13), (14, 15)):
        edge(ax, un[a], un[b], r, RED, 1.7, '--')
    edge(ax, un[11], pos[4], r, RED, 1.7, '--')
    edge(ax, un[13], pos[4], r, RED, 1.7, '--')
    edge(ax, un[15], pos[0], r, RED, 1.7, '--')
    text(ax, 12.6, 4.4, 'unused: 10 to 15\n(dashed, red)', ha='left', size=9.6, color=RED, linespacing=1.35)
    text(ax, 0.4, 13.7, 'If the counter ever wakes up in an unused state it rejoins the valid cycle in at most 2 clocks:\n10 -> 11 -> 4,   12 -> 13 -> 4,   14 -> 15 -> 0   (from the J, K equations at the right).', ha='left', size=9.4, color=RED, linespacing=1.45, va='center')
    # ---- right panel
    x0 = 18.2
    text(ax, x0, 1.7, 'JK design (all four on one clock)', ha='left', size=11.4, weight='bold')
    eqs = ['J$_0$ = K$_0$ = 1', 'J$_1$ = $\\overline{Q_3}$ Q$_0$       K$_1$ = Q$_0$', 'J$_2$ = K$_2$ = Q$_1$ Q$_0$', 'J$_3$ = Q$_2$ Q$_1$ Q$_0$       K$_3$ = Q$_0$']
    for i, e in enumerate(eqs):
        text(ax, x0 + 0.2, 3.1 + 1.05 * i, e, ha='left', size=12.2)
    ax.add_patch(FancyBboxPatch((x0 - 0.2, 2.2), 8.2, 4.55, boxstyle='round,pad=0.02,rounding_size=0.2', fc='#fafafa', ec='#999999', lw=1.0, zorder=0))
    notes = ['The 4-bit binary up counter would have J$_i$ = K$_i$ = Q$_0$ ... Q$_{i-1}$.',
             'Only two things change:',
             '  - J$_1$ is blocked while Q$_3$ = 1, so 1001 cannot set Q$_1$;',
             '  - K$_3$ = Q$_0$, so Q$_3$ resets on the clock that leaves 1001.',
             'Together they turn the step 1001 -> 1010 into 1001 -> 0000.',
             '',
             '10 states need 4 flip-flops (2$^3$ = 8 < 10 $\\leq$ 16 = 2$^4$).',
             'Cascading decades: the carry (the clock that takes 9 to 0) feeds the next decade,',
             'so the moduli multiply: 10 x 10 = 100;  a 3-digit BCD counter uses 12 flip-flops.']
    for i, t in enumerate(notes):
        text(ax, x0 - 0.1, 7.6 + 0.78 * i, t, ha='left', size=9.6, color=INK if i not in (7, 8) else '#333333')
    save(fig_, 'de09_bcd_counter')


# ====================================================================================== 8. the four shift-register types and a SISO timeline
def mini_ff(ax, x, y, w=0.9, h=1.1, d_pin=True):
    ax.add_patch(Rectangle((x, y), w, h, fc='#f4f7fb', ec='#444444', lw=1.4, zorder=3))
    text(ax, x + 0.19, y + h * 0.6, 'D', size=9, weight='bold', z=6)
    text(ax, x + w - 0.19, y + h * 0.6, 'Q', size=9, weight='bold', z=6)
    ax.add_patch(Polygon([(x + w / 2 - 0.14, y), (x + w / 2 + 0.14, y), (x + w / 2, y + 0.22)], closed=True, fc='white', ec='#444444', lw=1.2, zorder=6))
    return dict(D=(x, y + h * 0.6), Q=(x + w, y + h * 0.6), CK=(x + w / 2, y), top=(x + w / 2, y + h))


def reg4(ax, px, py, kind, title, sub):
    """one panel (top-left corner (px, py), y UP) with four D flip-flops; kind in 'SISO', 'SIPO', 'PISO', 'PIPO'"""
    W, H, pitch = 0.9, 1.1, 1.95
    text(ax, px + 0.1, py - 0.3, title, ha='left', size=11.2, weight='bold')
    text(ax, px + 0.1, py - 0.8, sub, ha='left', size=9.0, color=GREY)
    yb = py - 3.3
    xs = [px + 1.2 + i * pitch for i in range(4)]
    f = [mini_ff(ax, x, yb, W, H) for x in xs]
    for i in range(3):
        if kind in ('SISO', 'SIPO', 'PISO'):
            arrow(ax, (f[i]['Q'][0], f[i]['Q'][1]), (f[i + 1]['D'][0] - (0.55 if kind == 'PISO' else 0.0), f[i + 1]['D'][1]), INK, 1.5, ms=8)
    # clock
    yc = yb - 0.55
    wire(ax, [(xs[0] + W / 2 - 0.5, yc), (xs[3] + W / 2, yc)], INK, 1.5)
    text(ax, xs[0] + W / 2 - 0.55, yc, 'CLK', ha='right', size=8.8, weight='bold')
    for fi in f:
        wire(ax, [(fi['CK'][0], yc), (fi['CK'][0], fi['CK'][1] - 0.0)], INK, 1.4)
        junction(ax, fi['CK'][0], yc)
    # serial input
    if kind in ('SISO', 'SIPO', 'PISO'):
        x_in = f[0]['D'][0] - (0.55 if kind == 'PISO' else 0.0)
        arrow(ax, (px + 0.2, f[0]['D'][1]), (x_in, f[0]['D'][1]), INK, 1.5, ms=8)
        text(ax, px + 0.2, f[0]['D'][1] + 0.3, 'SI' if kind != 'PISO' else 'SI=0', ha='left', size=9 if kind != 'PISO' else 8.4, weight='bold', color=GREEN)
    # parallel inputs
    if kind in ('PISO', 'PIPO'):
        for i in range(4):
            xin = f[i]['D'][0] - (0.28 if kind == 'PISO' else 0.0)
            if kind == 'PIPO':
                arrow(ax, (f[i]['D'][0] - 0.35, f[i]['D'][1] + 1.0), (f[i]['D'][0] - 0.35, f[i]['D'][1]), GREEN, 1.4, ms=8)
                wire(ax, [(f[i]['D'][0] - 0.35, f[i]['D'][1]), f[i]['D']], INK, 1.4)
                text(ax, f[i]['D'][0] - 0.35, f[i]['D'][1] + 1.25, f'P{i}', size=9, weight='bold', color=GREEN)
            else:
                mx = f[i]['D'][0] - 0.55
                ax.add_patch(Rectangle((mx, f[i]['D'][1] - 0.4), 0.45, 0.8, fc='#eef3fb', ec='#1f5fbf', lw=1.3, zorder=3))
                text(ax, mx + 0.225, f[i]['D'][1] - 0.02, 'M', size=8.2, color='#1f5fbf', weight='bold', z=6)
                wire(ax, [(mx + 0.45, f[i]['D'][1]), f[i]['D']], INK, 1.4)
                arrow(ax, (mx + 0.225, f[i]['D'][1] + 1.1), (mx + 0.225, f[i]['D'][1] + 0.4), GREEN, 1.4, ms=8)
                text(ax, mx + 0.225, f[i]['D'][1] + 1.35, f'P{i}', size=9, weight='bold', color=GREEN)
    # outputs
    if kind in ('SISO', 'PISO'):
        arrow(ax, f[3]['Q'], (f[3]['Q'][0] + 0.5, f[3]['Q'][1]), INK, 1.5, ms=8)
        text(ax, f[3]['Q'][0] + 0.55, f[3]['Q'][1], 'SO', ha='left', size=9, weight='bold', color=RED)
    else:
        for i in range(4):
            wire(ax, [f[i]['Q'], (f[i]['Q'][0] + 0.25, f[i]['Q'][1])], INK, 1.4)
            arrow(ax, (f[i]['Q'][0] + 0.25, f[i]['Q'][1]), (f[i]['Q'][0] + 0.25, f[i]['Q'][1] + 1.0), RED, 1.4, ms=8)
            text(ax, f[i]['Q'][0] + 0.25, f[i]['Q'][1] + 1.25, f'Q{i}', size=9, weight='bold', color=RED)
    return f


@fig(8)
def fig_shift_registers():
    n = 4
    data = [1, 0, 1, 1]                                                # first bit in = 1, then 0, 1, 1
    # ---- simulate the 4-stage SISO register with ESim (D0 = DIN, D_i = Q_(i-1)); DIN carries d_k before edge k
    s = ESim()
    CLK = [(10 + 20 * k, 1 - (k % 2)) for k in range(0)]
    edges = []
    for k in range(1, 9):
        edges += [(20 * k, 1), (20 * k + 10, 0)]
    s.drive('CLK', edges, init=0)
    din = [(0, 0)]
    d = data + [0] * 4
    chg = []
    for k in range(1, 9):                                              # DIN holds d_k from 2 ticks after edge k-1 until 2 ticks after edge k
        chg.append((20 * (k - 1) + 2 if k > 1 else 0, d[k - 1]))
    s.drive('DIN', [(t, v) for t, v in chg if t > 0], init=d[0])
    for i in range(4):
        s.ff(f'Q{i}', 'DIN' if i == 0 else f'Q{i - 1}', 'CLK', 'rise', tcq=2)
    w = s.run(180)
    grid = [[val(w, f'Q{i}', 20 * k + 15) for k in range(0, 9)] for i in range(4)]        # state after edge k (k = 0 ... 8)
    for k in range(0, 9):                                              # Q_i after edge k = d_(k-i) (1-based), 0 outside the data
        for i in range(4):
            idx = k - i
            expect = d[idx - 1] if 1 <= idx <= 8 else 0
            assert grid[i][k] == expect, (i, k, grid[i][k], expect)
    assert [grid[3][k] for k in range(4, 8)] == data and grid[0][4] == 1 and [grid[i][4] for i in range(4)] == [1, 1, 0, 1]   # Q0..Q3 after edge 4
    fig_, ax = plt.subplots(figsize=(19.0 * 0.78, 18.4 * 0.78))
    setup(ax, (0, 19.0), (0, 18.4))
    text(ax, 9.5, 18.0, 'Shift registers: four ways to use a chain of flip-flops', size=13.2, weight='bold')
    panels = [('SISO', 'serial in, serial out', 'n clocks to load n bits; n-1 more clocks to read them out.\nA delay line: the output is the input delayed by n clock periods.'),
              ('SIPO', 'serial in, parallel out', 'n clocks to load; then all n bits are there at once (0 more clocks).\nSerial-to-parallel conversion.'),
              ('PISO', 'parallel in, serial out', '1 clock to load all n bits (M = 2:1 mux, LOAD = 1), then n-1 more\nclocks to shift them out. Parallel-to-serial conversion.'),
              ('PIPO', 'parallel in, parallel out', '1 clock in, 0 clocks out: a plain n-bit storage register\n(no shifting between the stages).')]
    for (kind, sub, cap), (px, py) in zip(panels, [(0.2, 17.3), (9.6, 17.3), (0.2, 11.6), (9.6, 11.6)]):
        reg4(ax, px, py, kind, kind, sub)
        text(ax, px + 0.1, py - 4.5, cap, ha='left', size=8.8, color=INK, linespacing=1.4, va='top')
        ax.add_patch(FancyBboxPatch((px, py - 5.2), 9.2, 5.5, boxstyle='round,pad=0.02,rounding_size=0.25', fc='none', ec='#bbbbbb', lw=1.0, zorder=0))
    # ---- the timeline of a 4-bit SISO register
    text(ax, 0.2, 5.65, 'SISO timeline: the word 1 0 1 1 is fed in (first bit first) and then the input stays 0', ha='left', size=11.2, weight='bold')
    x0, y0 = 0.25, 5.1
    cw, rh, lw_ = 1.65, 0.72, 2.3
    labels = ['after edge', 'DIN (before it)', 'Q0', 'Q1', 'Q2', 'Q3 = SO']
    pastel = {1: '#cfe3f7', 2: '#fdf1c9', 3: '#d8efd8', 4: '#e6d9f4'}
    for r, lab in enumerate(labels):
        yy = y0 - (r + 1) * rh
        text(ax, x0 + lw_ - 0.15, yy + rh / 2, lab, ha='right', size=9.8, weight='bold')
    for k in range(9):
        xx = x0 + lw_ + k * cw
        text(ax, xx + cw / 2, y0 - 0.5 * rh, str(k) if k else '0 (start)', size=9.4 if k else 8.4, weight='bold')
    for r in range(1, 6):
        for k in range(9):
            xx = x0 + lw_ + k * cw
            yy = y0 - (r + 1) * rh
            if r == 1:                                                  # DIN
                bit_idx = k + 1                                          # the bit presented before edge k+1... shown under edge k+1's column -> use k >= 1 only
                if k == 0:
                    continue
                v = d[k - 1]
                src = k if 1 <= k <= 4 else 0
            else:
                i = r - 2
                v = grid[i][k]
                idx = k - i
                src = idx if 1 <= idx <= 4 else 0
            ax.add_patch(Rectangle((xx, yy), cw, rh, fc=pastel.get(src, '#f4f4f4'), ec='#888888', lw=0.8, zorder=2))
            text(ax, xx + cw / 2, yy + rh / 2, str(v), size=11.4, weight='bold' if src else 'normal', color=INK if src else '#999999', z=6)
    # frames
    xk4 = x0 + lw_ + 4 * cw
    ax.add_patch(Rectangle((xk4, y0 - 6 * rh), cw, 4 * rh, fc='none', ec=GREEN, lw=2.6, zorder=7))
    xs0 = x0 + lw_ + 4 * cw
    ax.add_patch(Rectangle((xs0, y0 - 6 * rh), 4 * cw, rh, fc='none', ec=RED, lw=2.6, zorder=7))
    text(ax, xk4 + cw / 2, y0 - 6 * rh - 0.33, 'all 4 bits loaded\n(SIPO: read here)', size=8.8, color=GREEN, weight='bold', va='top', linespacing=1.3)
    text(ax, xs0 + 4.3 * cw, y0 - 6 * rh - 0.33, 'serial output 1 0 1 1: edges 4 to 7\n(n-1 = 3 more clocks after the load)', size=8.8, color=RED, weight='bold', va='top', linespacing=1.3)
    text(ax, x0 + lw_ + 4.5 * cw, y0 - 6 * rh - 1.5, 'The same colour marks the same bit as it moves one stage to the right at every edge.  A cell in grey is an old 0 (the register started cleared, and DIN stays 0 after the word).', size=8.8, color=GREY, ha='center')
    save(fig_, 'de09_shift_registers')


# ====================================================================================== 9. the universal shift register
@fig(9)
def fig_universal():
    # ---- simulate the 4-bit universal register: D_i = mux(S1 S0; Q_i, Q_(i+1) | SR, Q_(i-1) | SL, P_i)
    ops = [('11', 0, 0, '1000', 'load 1000'),
           ('01', 0, 0, '0000', 'shift right, SR = 0'),
           ('01', 0, 1, '0000', 'shift right, SR = 1'),
           ('10', 1, 0, '0000', 'shift left, SL = 1'),
           ('00', 0, 0, '0000', 'hold'),
           ('10', 0, 0, '0000', 'shift left, SL = 0')]          # (S1S0, SL, SR, P3P2P1P0, note)
    s = ESim()
    edges = []
    for k in range(1, 7):
        edges += [(20 * k, 1), (20 * k + 10, 0)]
    s.drive('CLK', edges, init=0)
    for name, getter in (('S1', lambda o: int(o[0][0])), ('S0', lambda o: int(o[0][1])), ('SL', lambda o: o[1]), ('SR', lambda o: o[2])):
        chg = [(20 * (k - 1) + 2, getter(ops[k - 1])) for k in range(2, 7)]
        s.drive(name, chg, init=getter(ops[0]))
    for i in range(4):
        s.drive(f'P{i}', [(20 * (k - 1) + 2, int(ops[k - 1][3][3 - i])) for k in range(2, 7)], init=int(ops[0][3][3 - i]))
    for i in range(4):
        up = f'Q{i + 1}' if i < 3 else 'SR'
        dn = f'Q{i - 1}' if i > 0 else 'SL'
        s.gate(f'D{i}', lambda s1, s0, h, r, l, p: (h, r, l, p)[(s1 << 1) | s0], ['S1', 'S0', f'Q{i}', up, dn, f'P{i}'], 0)
        s.ff(f'Q{i}', f'D{i}', 'CLK', 'rise', tcq=2)
    w = s.run(150)
    states = [sum(val(w, f'Q{i}', 20 * k + 15) << i for i in range(4)) for k in range(1, 7)]
    assert [format(x, '04b') for x in states] == ['1000', '0100', '1010', '0101', '0101', '1010'], states
    assert states[5] == 2 * states[4] == 10                                 # shifting left with SL = 0 doubles the value (no overflow)

    fig_, ax = plt.subplots(figsize=(20.4 * 0.78, 15.7 * 0.78))
    setup(ax, (0, 20.4), (-0.4, 15.3))
    text(ax, 10.2, 14.95, 'The universal shift register: a 4:1 multiplexer in front of every flip-flop chooses what the next clock does', size=13, weight='bold')
    # ---- (a) one stage
    text(ax, 0.3, 14.2, '(a) one stage (stage i)', ha='left', size=11.2, weight='bold')
    mx, my, mw, mh = 3.9, 11.4, 1.5, 3.4
    pins = mux_box(ax, mx, my, mw, mh, 4, labels=['0', '1', '2', '3'], out_label=None, sel_labels=['S1', 'S0'], size=10)
    names = ['Q$_i$   (hold)', 'Q$_{i+1}$   (shift right)', 'Q$_{i-1}$   (shift left)', 'P$_i$   (parallel load)']
    for (px, py), nm in zip(pins['ins'], names):
        wire(ax, [(px - 0.45, py), (px, py)], INK, 1.5)
        text(ax, px - 0.55, py, nm, ha='right', size=9.8)
    f = ff(ax, 7.2, my - 0.74 * 1.9, 'D', w=1.5, h=1.9)
    wire(ax, [pins['out'], f['D']], INK, 1.6)
    wire(ax, [f['Q'], (f['Q'][0] + 0.7, f['Q'][1])], INK, 1.6)
    text(ax, f['Q'][0] + 0.75, f['Q'][1], 'Q$_i$', ha='left', size=10.6, weight='bold', color=BLUE)
    text(ax, f['CK'][0] - 0.1, f['CK'][1] - 0.45, 'CLK', ha='right', size=9, weight='bold')
    text(ax, 0.3, 8.4, 'S1 S0 are shared by all four stages, so one clock edge does\nthe same thing to the whole register.', ha='left', size=9.4, color=GREY, linespacing=1.4, va='center')
    # ---- mode table
    text(ax, 11.2, 14.2, 'mode select', ha='left', size=11.2, weight='bold')
    rows = [['S1 S0', 'action at the clock edge', 'D$_i$ ='], ['0 0', 'hold', 'Q$_i$'], ['0 1', 'shift right  (SR enters Q3)', 'Q$_{i+1}$'],
            ['1 0', 'shift left  (SL enters Q0)', 'Q$_{i-1}$'], ['1 1', 'parallel load', 'P$_i$']]
    table_down_up = []
    y_top = 13.5
    cw_ = [1.5, 5.4, 1.9]
    rh = 0.8
    for r, row in enumerate(rows):
        yy = y_top - (r + 1) * rh
        if r == 0:
            ax.add_patch(Rectangle((11.2, yy), sum(cw_), rh, fc='#eeeeee', ec='none', zorder=1))
        cx = 11.2
        for c, cell in enumerate(row):
            text(ax, cx + cw_[c] / 2, yy + rh / 2, cell, size=10.4, weight='bold' if r == 0 else 'normal', z=5)
            cx += cw_[c]
        line(ax, [(11.2, yy), (11.2 + sum(cw_), yy)], '#999999', 0.9, 2)
    line(ax, [(11.2, y_top), (11.2 + sum(cw_), y_top)], '#333333', 1.4, 2)
    text(ax, 11.2, y_top - 5 * rh - 0.55, 'The top stage takes SR in place of Q$_{i+1}$ and the bottom stage takes SL in place of Q$_{i-1}$.', ha='left', size=9.0, color=GREY)
    # ---- (b) data flow
    text(ax, 0.3, 7.5, '(b) where the bits go', ha='left', size=11.2, weight='bold')
    bx = [3.4, 6.3, 9.2, 12.1]
    for k, x in enumerate(bx):
        ax.add_patch(Rectangle((x, 5.0), 1.6, 1.4, fc='#f4f7fb', ec='#444444', lw=1.5, zorder=3))
        text(ax, x + 0.8, 5.7, f'Q{3 - k}', size=12, weight='bold', z=6)
    for k in range(3):
        arrow(ax, (bx[k] + 1.6, 6.05), (bx[k + 1], 6.05), BLUE, 1.8, ms=10)
        arrow(ax, (bx[k + 1], 5.35), (bx[k] + 1.6, 5.35), RED, 1.8, ms=10)
    arrow(ax, (1.7, 6.05), (bx[0], 6.05), BLUE, 1.8, ms=10)
    text(ax, 1.5, 6.4, 'SR', ha='right', size=10.4, weight='bold', color=BLUE)
    arrow(ax, (bx[3] + 3.2, 5.35), (bx[3] + 1.6, 5.35), RED, 1.8, ms=10)
    text(ax, bx[3] + 3.3, 5.7, 'SL', ha='left', size=10.4, weight='bold', color=RED)
    text(ax, bx[3] + 4.0, 6.15, 'shift right (01): Q3 -> Q2 -> Q1 -> Q0, SR in at Q3, old Q0 lost', ha='left', size=9.4, color=BLUE, weight='bold')
    text(ax, bx[3] + 4.0, 5.25, 'shift left (10): Q0 -> Q1 -> Q2 -> Q3, SL in at Q0, old Q3 lost', ha='left', size=9.4, color=RED, weight='bold')
    text(ax, bx[3] + 4.0, 4.6, 'shift left with SL = 0 multiplies by 2 (as long as the top bit is 0)', ha='left', size=9.0, color=GREY)
    # ---- (c) an example run
    text(ax, 0.3, 3.85, '(c) an example run (simulated: the register powers up as 0000)', ha='left', size=11.2, weight='bold')
    head = ['edge', 'S1 S0', 'SL', 'SR', 'P3P2P1P0', 'Q3Q2Q1Q0 after', 'decimal', 'what happened']
    wd = [1.0, 1.4, 0.9, 0.9, 1.9, 2.5, 1.5, 6.4]
    y_t = 3.45
    rh2 = 0.5
    allrows = [head]
    for k in range(6):
        o = ops[k]
        allrows.append([str(k + 1), o[0][0] + ' ' + o[0][1], str(o[1]) if o[0] == '10' else '-', str(o[2]) if o[0] == '01' else '-',
                        o[3] if o[0] == '11' else '-', format(states[k], '04b'), str(states[k]), o[4]])
    allrows[6][7] = 'shift left, SL = 0:  0101 (5) -> 1010 (10) = 5 x 2'
    for r, row in enumerate(allrows):
        yy = y_t - (r + 1) * rh2
        if r == 0:
            ax.add_patch(Rectangle((0.3, yy), sum(wd), rh2, fc='#eeeeee', ec='none', zorder=1))
        cx = 0.3
        for c, cell in enumerate(row):
            text(ax, cx + wd[c] / 2 if c < 7 else cx + 0.15, yy + rh2 / 2, cell, ha='center' if c < 7 else 'left', size=9.4, weight='bold' if (r == 0 or c == 5) else 'normal', z=5)
            cx += wd[c]
        line(ax, [(0.3, yy), (0.3 + sum(wd), yy)], '#999999', 0.8, 2)
    line(ax, [(0.3, y_t), (0.3 + sum(wd), y_t)], '#333333', 1.4, 2)
    save(fig_, 'de09_universal_sr')


# ====================================================================================== 10. ring and Johnson counters: circuits and waveforms
def ring_sim(n, johnson, init_state, n_clk=8, selfstart=False):
    s = ESim()
    edges = []
    for k in range(1, n_clk + 1):
        edges += [(20 * k, 1), (20 * k + 10, 0)]
    s.drive('CLK', edges, init=0)
    for i in range(n):
        if i > 0:
            d = f'Q{i - 1}'
        elif johnson:
            d = f'QN{n - 1}'
        else:
            d = f'Q{n - 1}'
        s.ff(f'Q{i}', d, 'CLK', 'rise', tcq=1, qbar=f'QN{i}')
    init = {f'Q{i}': (init_state >> i) & 1 for i in range(n)}
    return s.run(20 * n_clk + 20, init)


def reg_circuit(ax, x_first, y_c, n, johnson, title):
    """n D flip-flops in a chain (Q_i -> D_(i+1)) with the feedback of the last stage to D0: Q (ring) or Q-bar (Johnson)"""
    xs = [x_first + 2.9 * i for i in range(n)]
    pins = [ff(ax, x, y_c, 'D', w=1.5, h=1.9, title_size=10.4) for x in xs]
    for i, px in enumerate(pins):
        text(ax, px['Q'][0] - 0.05, px['Q'][1] + 0.3, f'Q{i}', ha='left', size=10.2, weight='bold', color=BLUE)
        if i < n - 1:
            arrow(ax, px['Q'], pins[i + 1]['D'], INK, 1.5, ms=8)
    top = y_c + 2.55
    last = pins[-1]
    src = last['QN'] if johnson else last['Q']
    xr = last['Q'][0] + 0.45
    wire(ax, [src, (xr, src[1]), (xr, top), (x_first - 0.95, top), (x_first - 0.95, pins[0]['D'][1]), pins[0]['D']], RED, 1.8)
    junction(ax, xr, src[1], RED)
    if johnson:
        text(ax, 6.2, top + 0.3, 'feedback: the INVERTED last output $\\overline{Q_3}$ goes back to D0', size=9.4, color=RED, weight='bold')
    else:
        wire(ax, [last['Q'], (xr, last['Q'][1])], INK, 1.5)
        text(ax, 6.2, top + 0.3, 'feedback: the last output Q3 goes back to D0', size=9.4, color=RED, weight='bold')
    yc = y_c - 0.75
    wire(ax, [(x_first - 1.0, yc), (xs[-1] - 0.55, yc)], INK, 1.6)
    text(ax, x_first - 1.05, yc, 'CLK', ha='right', size=9.4, weight='bold')
    for x, px in zip(xs, pins):
        wire(ax, [(x - 0.55, yc), (x - 0.55, px['CK'][1]), px['CK']], INK, 1.5)
        junction(ax, x - 0.55, yc)
    text(ax, x_first - 0.9, top + 1.0, title, ha='left', size=11.6, weight='bold')


@fig(10)
def fig_ring_johnson():
    n = 4
    ring_states = [ring_sim(n, False, 1), None]
    seq_ring, s_ = [], 1
    for _ in range(8):
        s_ = ring_next(s_, n)
        seq_ring.append(s_)
    seq_j, s_ = [], 0
    for _ in range(8):
        s_ = johnson_next(s_, n)
        seq_j.append(s_)
    assert seq_ring == [2, 4, 8, 1, 2, 4, 8, 1] and seq_j == [1, 3, 7, 15, 14, 12, 8, 0]
    fig_, ax = plt.subplots(figsize=(27.4 * 0.62, 14.2 * 0.62))
    setup(ax, (0, 27.4), (-0.4, 13.8))
    for row, (johnson, init) in enumerate([(False, 1), (True, 0)]):
        w = ring_sim(n, johnson, init)
        exp = seq_j if johnson else seq_ring
        for k in range(1, 9):                                              # state after edge k, read 15 ticks after it
            assert word(w, [f'Q{i}' for i in range(n)], 20 * k + 15) == exp[k - 1]
        T = 12.7 - 6.9 * row                                               # the top of this row
        y_c = T - 3.6                                                      # bottom of the flip-flops
        reg_circuit(ax, 1.9, y_c, n, johnson, 'Johnson (twisted-ring) counter:  D0 = $\\overline{Q_3}$' if johnson else 'Ring counter:  D0 = Q3')
        x0, tsc = 14.6, 0.0705
        yb = [T - 1.5 - 0.95 * k for k in range(5)]
        cols = [INK, BLUE, RED, GREEN, ORANGE]
        for nm, col, yy in zip(['CLK', 'Q0', 'Q1', 'Q2', 'Q3'], cols, yb):
            lane(ax, w, nm, x0, yy, 0.6, tsc, 0, 180, None, col, 2.0)
            text(ax, x0 - 0.2, yy + 0.3, nm, ha='right', size=10.4, weight='bold', color=col)
        for k in range(1, 9):
            line(ax, [(x0 + 20 * k * tsc, yb[0] + 0.7), (x0 + 20 * k * tsc, yb[-1] - 0.1)], '#cccccc', 0.8, 1, '--')
        ys = yb[-1] - 0.62
        st = [init] + exp
        for k in range(0, 9):
            ta = 0 if k == 0 else 20 * k + 3
            tb = 20 * (k + 1) if k < 8 else 180
            if k == 0:
                tb = 20
            ax.add_patch(Rectangle((x0 + ta * tsc, ys - 0.26), (tb - ta) * tsc, 0.52, fc=LGREEN if k < 8 else '#f3f3f3', ec='#888888', lw=0.7, zorder=2))
            if tb - ta >= 15:
                text(ax, x0 + (ta + tb) / 2 * tsc, ys, format(st[k], '04b'), size=8.6, weight='bold', color=GREEN if k < 8 else GREY, z=6)
        text(ax, x0 - 0.2, ys, 'Q3Q2Q1Q0', ha='right', size=8.6, color=GREY)
        cap = ('Q0..Q3 are each high for 1 clock in 4: frequency f/4, duty 25 %.\n4 flip-flops give only 4 states.  The outputs are the decoded\nstates for free: no gates are needed.' if not johnson else
               'Q0..Q3 are each high for 4 clocks in 8: frequency f/8, duty 50 %.\n4 flip-flops give 8 states.  Only one bit changes per clock, and\nevery state is decoded by a 2-input AND.')
        text(ax, 1.0, T - 4.75, cap, ha='left', size=9.6, color=INK, linespacing=1.45, va='top')
    text(ax, 13.7, 13.45, 'Both counters shift the same way; they differ only in what is fed back to D0', size=12.6, weight='bold')
    save(fig_, 'de09_ring_johnson')


# ====================================================================================== 11. state graphs of ring and Johnson counters (valid and unused cycles)
RING_R = {2: 0.95, 3: 1.05, 4: 1.2, 6: 1.5, 8: 1.9, 10: 2.3}


def cycle_panel(ax, cx, cy, states, nbits, ok, r_node=0.52, size=7.6, rotate=-90):
    """draw one cycle of states as a ring of nodes with arrows; green = the intended cycle, red dashed = an unused one"""
    k = len(states)
    fc, ec = (LGREEN, GREEN) if ok else (LRED, RED)
    ls = '-' if ok else '--'
    if k == 1:                                                         # a state that maps to itself: a small loop above the node
        node(ax, cx, cy, format(states[0], f'0{nbits}b'), fc=fc, ec=ec, r=r_node, size=size, ls=ls)
        c0 = (cx, cy - r_node - 0.1)
        phis = [math.radians(a) for a in np.linspace(-35, 215, 30)]
        pts = [(c0[0] + 0.3 * math.cos(p), c0[1] - 0.3 * math.sin(p)) for p in phis]
        line(ax, pts, ec, 1.5, 3, '-' if ok else '--')
        ax.annotate('', xy=pts[-1], xytext=pts[-3], arrowprops=dict(arrowstyle='-|>', color=ec, lw=1.4, mutation_scale=10, shrinkA=0, shrinkB=0), zorder=4)
        return
    R = RING_R[k]
    pts = [(cx + R * math.cos(math.radians(rotate + 360 * i / k)), cy + R * math.sin(math.radians(rotate + 360 * i / k))) for i in range(k)]
    for i in range(k):
        edge(ax, pts[i], pts[(i + 1) % k], r_node, ec, 1.5, ls, ms=9, rad=0.4 if k == 2 else 0.0)
    for st, p in zip(states, pts):
        node(ax, *p, format(st, f'0{nbits}b'), fc=fc, ec=ec, r=r_node, size=size, lw=1.4, ls=ls)


@fig(11)
def fig_state_graphs():
    def cycles_of(fn, nbits):
        info = graph_info(fn, 1 << nbits)
        return info['cycles'], info
    ring_c, ring_i = cycles_of(lambda s: ring_next(s, 4), 4)
    assert sorted(len(c) for c in ring_c) == [1, 1, 2, 4, 4, 4] and [1, 2, 4, 8] in ring_c
    ss_c, ss_i = cycles_of(lambda s: ring_next(s, 4, selfstart=True), 4)
    assert ss_c == [[1, 2, 4, 8]] and max(ss_i['depth'].values()) == 3 and ss_i['depth'][0] == 1
    j4_c, j4_i = cycles_of(lambda s: johnson_next(s, 4), 4)
    assert sorted(len(c) for c in j4_c) == [8, 8]
    j3_c, j3_i = cycles_of(lambda s: johnson_next(s, 3), 3)
    assert sorted(len(c) for c in j3_c) == [2, 6]
    j5_c, j5_i = cycles_of(lambda s: johnson_next(s, 5), 5)
    assert sorted(len(c) for c in j5_c) == [2, 10, 10, 10]
    main4 = [c for c in j4_c if 0 in c][0]
    other4 = [c for c in j4_c if 0 not in c][0]
    assert sorted(other4) == sorted([4, 9, 2, 5, 11, 6, 13, 10]) and all(johnson_next(a, 4) == b for a, b in zip(other4, other4[1:] + other4[:1]))   # 0100 1001 0010 0101 1011 0110 1101 1010
    main3 = [c for c in j3_c if 0 in c][0]
    other3 = [c for c in j3_c if 0 not in c][0]
    assert other3 == [2, 5]
    W, H = 29.4, 16.6
    fig_, ax = plt.subplots(figsize=(W * 0.56, H * 0.56))
    ax.set_xlim(0, W)
    ax.set_ylim(H, 0)
    ax.set_aspect('equal')
    ax.axis('off')
    fig_.subplots_adjust(left=0.003, right=0.997, top=0.997, bottom=0.003)
    text(ax, W / 2, 0.5, 'Every state of a ring or Johnson counter belongs to a cycle: only one of them is the intended one', size=13.2, weight='bold')
    # ---- row 1: the plain 4-bit ring counter
    text(ax, 0.3, 1.5, 'Plain 4-bit ring counter (D0 = Q3): the 16 states fall into 6 separate cycles', ha='left', size=11.2, weight='bold')
    order = sorted(ring_c, key=lambda c: (c != [1, 2, 4, 8], len(c), c[0]))
    xs = [2.6, 7.6, 10.9, 14.3, 19.4, 25.0]
    for c, x in zip(order, xs):
        cycle_panel(ax, x, 4.6, c, 4, c == [1, 2, 4, 8])
    text(ax, 2.6, 6.95, 'wanted: one-hot', size=9.2, color=GREEN, weight='bold')
    text(ax, 7.6, 6.95, 'trap', size=9.2, color=RED, weight='bold')
    text(ax, 10.9, 6.95, 'trap', size=9.2, color=RED, weight='bold')
    text(ax, 14.3, 6.95, 'trap', size=9.2, color=RED, weight='bold')
    text(ax, 19.4, 6.95, 'trap', size=9.2, color=RED, weight='bold')
    text(ax, 25.0, 6.95, 'trap', size=9.2, color=RED, weight='bold')
    text(ax, 0.3, 7.75, 'A ring that powers up (or is disturbed) in any red state never returns to the one-hot cycle by itself:  12 of its 16 states are unused (2$^n$ - n).', ha='left', size=9.6, color=RED)
    line(ax, [(0.3, 8.35), (W - 0.3, 8.35)], '#cccccc', 1.0, 1)
    # ---- row 2: three fixes / cases
    text(ax, 0.3, 9.2, '(1) Self-starting ring:  D0 = NOR(Q0, Q1, Q2)', ha='left', size=10.4, weight='bold')
    text(ax, 0.3, 9.85, 'One cycle only; every other state leads into it:\n0000 joins after 1 clock, the longest wait is n - 1 = 3 clocks.', ha='left', size=9.0, color=GREY, linespacing=1.4, va='top')
    cycle_panel(ax, 3.2, 13.4, ss_c[0], 4, True)
    text(ax, 3.2, 15.5, '0000, 1111, 0101, ... all lead here', size=8.6, color=GREY)
    text(ax, 9.7, 9.2, '(2) 4-bit Johnson counter:  D0 = $\\overline{Q_3}$', ha='left', size=10.4, weight='bold')
    text(ax, 9.7, 9.85, 'Two cycles of 8 states: the main one is 2n = 8 long; the other 8 states are a lock-up.', ha='left', size=9.0, color=GREY, va='top')
    cycle_panel(ax, 12.9, 13.4, main4, 4, True, r_node=0.56)
    cycle_panel(ax, 19.0, 13.4, other4, 4, False, r_node=0.56)
    text(ax, 12.9, 16.1, 'main cycle', size=9.2, color=GREEN, weight='bold')
    text(ax, 19.0, 16.1, 'unused cycle: never leaves', size=9.2, color=RED, weight='bold')
    text(ax, 23.6, 9.2, '(3) 3-bit and 5-bit Johnson', ha='left', size=10.4, weight='bold')
    text(ax, 23.6, 9.85, '3 bits: one cycle of 6 and one of 2.', ha='left', size=9.0, color=GREY, va='top')
    cycle_panel(ax, 25.0, 13.4, main3, 3, True, r_node=0.5, size=7.2)
    cycle_panel(ax, 28.3, 13.4, other3, 3, False, r_node=0.5, size=7.2)
    text(ax, 23.6, 10.5, '5 bits: cycles 10, 10, 10 and 2', ha='left', size=9.0, color=RED, va='top')
    save(fig_, 'de09_state_graphs')


# ====================================================================================== 12. the LFSR
@fig(12)
def fig_lfsr():
    n3, taps3 = 3, [2, 0]
    seq3, s_ = [], 0b111
    for _ in range(7):
        seq3.append(s_)
        s_ = fib_lfsr_next(s_, n3, taps3)
    assert seq3 == [7, 3, 5, 2, 1, 4, 6] and s_ == 7                      # 111 -> 011 -> 101 -> 010 -> 001 -> 100 -> 110 -> 111
    assert fib_lfsr_next(0, n3, taps3) == 0                                # the XOR lock-up
    n4, taps4 = 4, [1, 0]
    assert is_primitive_taps(4, [1, 0]) and poly_str(4, [1, 0]) == 'x^4 + x + 1'
    st4, s_ = [], 0b1111
    for _ in range(15):
        st4.append(s_)
        s_ = fib_lfsr_next(s_, n4, taps4)
    assert s_ == 0b1111 and len(set(st4)) == 15
    out4 = [x & 1 for x in st4]
    assert ''.join(map(str, out4)) == '111100010011010' and sum(out4) == 8
    runs = run_lengths(out4)
    assert sorted(runs) == [1, 1, 1, 1, 2, 2, 3, 4] and len(runs) == 8
    W, H = 26.6, 15.4
    fig_, ax = plt.subplots(figsize=(W * 0.6, H * 0.6))
    setup(ax, (0, W), (0, H))
    text(ax, W / 2, 15.0, 'A linear feedback shift register (LFSR): a shift register whose input is the XOR of some of its own bits', size=13, weight='bold')
    # ---------- (a) circuit
    text(ax, 0.3, 14.05, '(a) 3-bit LFSR: D2 = Q2 xor Q0,   D1 = Q2,   D0 = Q1   (polynomial x$^3$ + x$^2$ + 1)', ha='left', size=10.8, weight='bold')
    xs = [3.5, 7.0, 10.5]
    yb = 10.6
    f = [ff(ax, x, yb, 'D', w=1.5, h=1.9, title_size=10.4) for x in xs]
    names = ['Q2', 'Q1', 'Q0']
    for p_, nm in zip(f, names):
        text(ax, p_['Q'][0] - 0.1, p_['Q'][1] + 0.3, nm, ha='left', size=10.4, weight='bold', color=BLUE)
    arrow(ax, f[0]['Q'], f[1]['D'], INK, 1.5, ms=8)
    arrow(ax, f[1]['Q'], f[2]['D'], INK, 1.5, ms=8)
    j2 = (f[0]['Q'][0] + 0.55, f[0]['Q'][1])
    junction(ax, *j2)
    xin, xout = xor_gate(ax, 1.0, f[0]['D'][1], n=2, w=1.15, h=0.9)
    arrow(ax, xout, f[0]['D'], INK, 1.5, ms=8)
    text(ax, 1.55, f[0]['D'][1], 'xor', size=7.8, color=GREY)
    # Q0 -> XOR upper input along the top
    j0 = (f[2]['Q'][0] + 0.5, f[2]['Q'][1])
    wire(ax, [f[2]['Q'], j0], INK, 1.5)
    junction(ax, *j0)
    wire(ax, [j0, (j0[0], 13.25), (0.45, 13.25), (0.45, xin[0][1]), xin[0]], INK, 1.6)
    # Q2 -> XOR lower input, below flip-flop 2
    wire(ax, [j2, (j2[0], 10.0), (0.8, 10.0), (0.8, xin[1][1]), xin[1]], INK, 1.6)
    arrow(ax, j0, (j0[0] + 1.2, j0[1]), INK, 1.5, ms=8)
    text(ax, j0[0] + 1.3, j0[1], 'out', ha='left', size=10, weight='bold', color=RED)
    yc = 9.2
    wire(ax, [(1.2, yc), (xs[2] - 0.55, yc)], INK, 1.6)
    text(ax, 1.15, yc, 'CLK', ha='right', size=9.4, weight='bold')
    for x, p_ in zip(xs, f):
        wire(ax, [(x - 0.55, yc), (x - 0.55, p_['CK'][1]), p_['CK']], INK, 1.5)
        junction(ax, x - 0.55, yc)
    text(ax, 0.3, 8.65, 'Shift right:  Q1 <- Q2,  Q0 <- Q1,  Q2 <- Q2 xor Q0.  The all-zero state feeds back 0, so 000 is a lock-up:\nthe register must be started from a non-zero state (the seed).', ha='left', size=9.3, color=GREY, linespacing=1.45, va='top')
    # ---------- (b) the 7-state cycle
    text(ax, 14.9, 14.05, '(b) all 7 non-zero states in one cycle (period 2$^3$ - 1 = 7)', ha='left', size=10.8, weight='bold')
    cx, cy, R = 19.4, 10.3, 2.45
    pos = {k: (cx + R * math.cos(math.radians(90 - 360 * k / 7)), cy + R * math.sin(math.radians(90 - 360 * k / 7))) for k in range(7)}
    for k in range(7):
        edge(ax, pos[k], pos[(k + 1) % 7], 0.62, INK, 1.6)
    for k in range(7):
        node(ax, *pos[k], format(seq3[k], '03b'), fc=LGREEN, ec=GREEN, r=0.62, size=9.2)
    text(ax, cx, cy, 'seed 111, then\n011, 101, 010,\n001, 100, 110,\nthen 111 again', size=8.6, color=GREY, linespacing=1.4)
    node(ax, 24.6, 9.0, '000', fc=LRED, ec=RED, r=0.62, size=9.2, ls='--')
    c0 = (24.6, 9.0 + 0.62 + 0.1)
    phis = [math.radians(a) for a in np.linspace(-35, 215, 30)]
    pts_ = [(c0[0] + 0.3 * math.cos(p), c0[1] + 0.3 * math.sin(p)) for p in phis]
    line(ax, pts_, RED, 1.5, 3, '--')
    ax.annotate('', xy=pts_[-1], xytext=pts_[-3], arrowprops=dict(arrowstyle='-|>', color=RED, lw=1.4, mutation_scale=10, shrinkA=0, shrinkB=0), zorder=4)
    text(ax, 24.6, 7.9, 'lock-up: 000 stays 000', size=9.0, color=RED, weight='bold')
    text(ax, 0.3, 7.35, 'Output Q0 as the seven states go round:   1 1 1 0 1 0 0,   then repeats', ha='left', size=9.6, weight='bold')
    assert ''.join(str(x & 1) for x in seq3) == '1110100'
    line(ax, [(0.3, 6.9), (W - 0.3, 6.9)], '#cccccc', 1.0, 1)
    # ---------- (c) 4-bit LFSR, x^4 + x + 1, output stream
    text(ax, 0.3, 6.45, '(c) 4-bit LFSR  x$^4$ + x + 1  (D3 = Q1 xor Q0, shift right, output Q0), seed 1111: the output stream of one period', ha='left', size=10.8, weight='bold')
    bw = 1.5
    bx0 = 3.3
    for k in range(15):
        x = bx0 + k * bw
        text(ax, x + bw / 2, 5.65, str(k), size=8.6, color=GREY)
        ax.add_patch(Rectangle((x, 4.7), bw, 0.7, fc='#f4f4f4', ec='#888888', lw=0.8, zorder=2))
        text(ax, x + bw / 2, 5.05, format(st4[k], '04b'), size=8.8, z=6)
    text(ax, bx0 - 0.2, 5.65, 'clock edges so far', ha='right', size=8.6, color=GREY)
    text(ax, bx0 - 0.2, 5.05, 'state Q3Q2Q1Q0', ha='right', size=9.0, color=GREY)
    # output bits grouped by runs (the first run starts at k = 0 because the seed 1111 starts a run of ones)
    runs_lin, i = [], 0
    while i < 15:
        j = i
        while j + 1 < 15 and out4[j + 1] == out4[i]:
            j += 1
        runs_lin.append((i, j - i + 1, out4[i]))
        i = j + 1
    assert [r[1] for r in runs_lin] == [4, 3, 1, 2, 2, 1, 1, 1]
    for (i, L, b) in runs_lin:
        x = bx0 + i * bw
        ax.add_patch(Rectangle((x, 3.8), L * bw, 0.75, fc=('#cfe3f7' if b else '#fdf1c9'), ec='#555555', lw=1.1, zorder=2))
        for t in range(L):
            text(ax, x + (t + 0.5) * bw, 4.17, str(b), size=11.5, weight='bold', z=6)
        text(ax, x + L * bw / 2, 3.35, f'run of {L}', size=8.4, color=GREY)
    text(ax, bx0 - 0.2, 4.17, 'output Q0', ha='right', size=9.4, weight='bold')
    text(ax, 0.3, 2.45, 'Period 15 = 2$^4$ - 1: every non-zero state appears exactly once because x$^4$ + x + 1 is PRIMITIVE.   The output has 8 ones and 7 zeros (2$^{n-1}$ and 2$^{n-1}$ - 1),', ha='left', size=9.6)
    text(ax, 0.3, 1.8, 'and 8 = 2$^{n-1}$ runs: four of length 1, two of length 2, one of length 3, one of length 4.  The longest run of ones is n = 4 and of zeros n - 1 = 3 (here 1111 and 000).', ha='left', size=9.6)
    text(ax, 0.3, 1.0, 'A non-primitive feedback (e.g. x$^4$ + x$^2$ + 1) splits the 15 non-zero states into several shorter cycles instead.   The "random-looking" stream is fully determined: it is a pseudo-random sequence.', ha='left', size=9.0, color=GREY)
    save(fig_, 'de09_lfsr')

if __name__ == '__main__':
    todo = [int(a) for a in sys.argv[1:]] or sorted(FIGS)
    for k in todo:
        FIGS[k]()
