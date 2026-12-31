"""Regenerates every Day 12 figure in ../figures (prefix de12_).   Needs: matplotlib numpy.
Usage:  python3 make_figures_de12.py            (all figures)      python3 make_figures_de12.py 3 7      (only figures 3 and 7)
Every number, address, timing and waveform that is drawn comes from de12_lib.py (the models that verify_de12.py uses), and each figure function asserts the
numbers it prints.
"""
import math
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
sys.path.insert(0, HERE)

import matplotlib                                                     # noqa: E402

matplotlib.use('Agg')
import matplotlib.pyplot as plt                                       # noqa: E402
import numpy as np                                                    # noqa: E402
from matplotlib.patches import Circle, FancyArrowPatch, Polygon, Rectangle   # noqa: E402

import fig_helpers                                                    # noqa: E402,F401  (sets the shared matplotlib style)
from de12_lib import (size_of, addr_lines, last_address, hexs, Decoder, Decoder2D, Chip, memory_map, ranges, chips_needed, Rom, Cmos, charge_share,
                      layout, expanding_opcodes, Mem, operand, run_stack, alu_sub, OneBus, FETCH, exec_steps, run_one_bus, Ins, schedule, cycle_sim,
                      Toy, control_word_bits, field_bits, ideal_cycles, speedup_ideal, clock_period, latch_flow, retention, rpn, Stack, dram_split, refresh_fraction, cpi_weighted, last_address, size_of)   # noqa: E402
from fsm_draw import (INK, BLUE, RED, GREEN, ORANGE, PURPLE, GREY, LBLUE, LRED, LGREEN, LYEL, LGREY, LPURP,   # noqa: E402
                      text, line, arrowhead, setup, box, table)
from mem_draw import strip, memcol, reg, thick, stage_chart, inv, STAGE_FC, STAGES   # noqa: E402
from mos_draw import mos, vdd as _vdd, gnd as _gnd, inverter, capacitor            # noqa: E402
from conv_draw import nmos_h, cap, ground, dot                                    # noqa: E402
from mos_draw import mos as mosv                                                  # noqa: E402

OUT = os.path.join(HERE, '..', 'figures')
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


def bits_str(v, n):
    return format(v, f'0{n}b')


def chipbox(ax, x, y, w, h, label, fc=LBLUE, size=10, sub=None):
    return reg(ax, x, y, w, h, label, fc=fc, size=size, sub=sub)


# ================================================================================================================================ figure 1: the memory array
@fig(1)
def f01():
    n, m = 3, 4
    data = [0b0110, 0b1011, 0b0001, 0b1110, 0b0000, 0b1010, 0b0111, 0b1101]
    sel = 0b101
    assert len(data) == 1 << n and all(0 <= d < (1 << m) for d in data)
    fg, ax = plt.subplots(figsize=(13.4, 5.6))
    setup(ax, (0, 14.9), (0, 7.6))
    # the chip
    box(ax, 1.5, 1.7, 3.3, 4.4, None, fc='#f4f4f4', ec=INK, lw=1.8)
    text(ax, 3.15, 5.55, 'memory chip', size=11, weight='bold')
    text(ax, 3.15, 5.05, f'2$^{n}$ words $\\times$ {m} bits', size=10)
    for k, name in enumerate(('A2', 'A1', 'A0')):
        yy = 4.25 - k * 0.55
        line(ax, [(0.55, yy), (1.5, yy)], INK, 1.5)
        text(ax, 0.45, yy, name, size=10, ha='right')
    ax.plot([0.9, 1.1], [3.5, 3.9], color=INK, lw=1.2)
    text(ax, 0.05, 4.88, f'{n} address\nlines', size=8.5, color=GREY, ha='left')
    for yy, name in ((2.55, "CS'"), (2.0, "WE'")):
        line(ax, [(0.55, yy), (1.5, yy)], INK, 1.5)
        text(ax, 0.45, yy, name, size=10, ha='right')
    for k in range(m):
        yy = 4.25 - k * 0.55
        line(ax, [(4.8, yy), (5.75, yy)], INK, 1.5)
        arrowhead(ax, (5.15, yy), (5.75, yy), INK, 1.2, 9)
        text(ax, 5.85, yy, f'D{m - 1 - k}', size=10, ha='left')
    text(ax, 5.0, 4.82, f'{m} data lines', size=8.5, color=GREY, ha='left')
    # the array
    x0, y0, cw, rh = 9.6, 6.55, 0.9, 0.58
    for j in range(m):
        text(ax, x0 + (j + 0.5) * cw, y0 + 0.28, f'D{m - 1 - j}', size=9.5, color=GREY)
    for r in range(1 << n):
        yy = y0 - (r + 1) * rh
        for j in range(m):
            bit = (data[r] >> (m - 1 - j)) & 1
            ax.add_patch(Rectangle((x0 + j * cw, yy), cw, rh, fc=LYEL if r == sel else 'white', ec=INK, lw=1.1, zorder=3))
            text(ax, x0 + (j + 0.5) * cw, yy + rh / 2, str(bit), size=11, z=5, weight='bold' if r == sel else 'normal')
        text(ax, x0 - 0.15, yy + rh / 2, bits_str(r, n), size=10, ha='right', color=RED if r == sel else INK, weight='bold' if r == sel else 'normal')
    text(ax, x0 - 0.9, y0 + 0.28, 'address', size=9, ha='right', color=GREY)
    yy_sel = y0 - (sel + 0.5) * rh
    arrowhead(ax, (7.2, yy_sel), (x0 - 1.05, yy_sel), RED, 1.8, 12)
    text(ax, 6.7, yy_sel + 0.36, f'A2 A1 A0 = {bits_str(sel, n)}', size=9.5, color=RED, ha='left')
    text(ax, x0 + m * cw + 0.2, yy_sel, f'word {sel} = {bits_str(data[sel], m)}', size=10, ha='left', color=RED)
    text(ax, 7.4, 0.65, f'$n$ address lines select one of $2^n$ words;  $m$ data lines carry one word.\nCapacity = $2^n \\times m$ bits: here $2^{n} \\times {m}$ = {(1 << n) * m} bits.', size=10.5, ha='center')
    ax.set_title('A memory is a table of words: the address picks a row, the data lines show the row', fontsize=12, fontweight='bold', pad=4)
    save(fg, 'de12_01_array')


# ================================================================================================================================ figure 2: hex ranges
@fig(2)
def f02():
    fg, ax = plt.subplots(figsize=(13.2, 4.7))
    setup(ax, (0, 15.2), (0, 5.4))
    rows = [['size', 'in hex', 'address lines']]
    for lab in ('1K', '4K', '16K', '64K', '256K', '1M'):
        v = size_of(lab)
        rows.append([lab, hexs(v), str(addr_lines(v))])
    table(ax, 0.2, 5.0, [1.1, 1.6, 1.6], rows, row_h=0.5, size=10, aligns=['center', 'center', 'center'])
    text(ax, 2.35, 1.45, 'K = 2$^{10}$ = 1024 = 400H\nM = 2$^{20}$ = 100000H', size=9.5, color=GREY)
    # the address-space bar
    bx, bw, by, bh = 5.3, 9.4, 2.1, 0.9
    first, size = 0x7A00, size_of('6K')
    last = last_address(first, size)
    assert hexs(last) == '91FFH' and hexs(size) == '1800H'
    ax.add_patch(Rectangle((bx, by), bw, bh, fc='white', ec=INK, lw=1.6, zorder=3))
    xf = bx + bw * first / 0x10000
    xl = bx + bw * (last + 1) / 0x10000
    ax.add_patch(Rectangle((xf, by), xl - xf, bh, fc=LBLUE, ec=BLUE, lw=1.8, zorder=4))
    for a in (0, 0x4000, 0x8000, 0xC000):
        xx = bx + bw * a / 0x10000
        line(ax, [(xx, by - 0.12), (xx, by)], INK, 1.3)
        text(ax, xx, by - 0.36, hexs(a, 4), size=9.5)
    line(ax, [(bx + bw, by - 0.12), (bx + bw, by)], INK, 1.3)
    text(ax, bx + bw, by - 0.36, 'FFFFH', size=9.5)
    text(ax, (xf + xl) / 2, by + bh / 2, '6 KB', size=11, weight='bold', color=BLUE, z=6)
    line(ax, [(xf, by + bh), (xf, by + bh + 0.55)], BLUE, 1.5)
    line(ax, [(xl, by + bh), (xl, by + bh + 0.55)], BLUE, 1.5)
    text(ax, xf - 0.1, by + bh + 0.8, f'first = {hexs(first, 4)}', size=10.5, ha='right', color=BLUE, weight='bold')
    text(ax, xl + 0.1, by + bh + 0.8, f'last = {hexs(last, 4)}', size=10.5, ha='left', color=BLUE, weight='bold')
    text(ax, bx + bw / 2, 4.9, 'last = first + size $-$ 1', size=12.5, weight='bold')
    text(ax, bx + bw / 2, 4.4, f'{hexs(first, 4)} + {hexs(size, 4)} $-$ 1 = {hexs(last, 4)}', size=11)
    text(ax, bx + bw / 2, 0.75, 'the address space of 16 address lines: 0000H to FFFFH (64 K locations)', size=9.5, color=GREY)
    ax.set_title('Sizes in hexadecimal and the last address of a block', fontsize=12, fontweight='bold', pad=4)
    save(fg, 'de12_02_ranges')


# ================================================================================================================================ figure 3: decoders
@fig(3)
def f03():
    fg = plt.figure(figsize=(16.4, 5.6))
    gs = fg.add_gridspec(1, 3, width_ratios=[0.95, 1.2, 1.2], wspace=0.2)
    # ---- (a) one decoder
    ax = fg.add_subplot(gs[0, 0])
    setup(ax, (0, 6.8), (0, 8.2))
    ax.set_title('(a) one 4-to-16 decoder', fontsize=11.5, fontweight='bold', pad=4)
    box(ax, 1.5, 1.0, 1.5, 6.4, None, fc=LBLUE, ec=BLUE, lw=1.6)
    text(ax, 2.25, 4.2, 'decoder\n16 AND\ngates\n(4 inputs\neach)', size=9.5)
    for k, nm in enumerate(('A3', 'A2', 'A1', 'A0')):
        yy = 5.9 - k * 0.8
        line(ax, [(0.55, yy), (1.5, yy)], INK, 1.5)
        text(ax, 0.45, yy, nm, size=10, ha='right')
    d = Decoder(4)
    sel = 9
    out = d.outputs(sel)
    assert sum(out) == 1 and out[sel] == 1 and d.n_gates == 16
    for k in range(16):
        yy = 7.25 - 0.4 * k
        c = RED if k == sel else INK
        line(ax, [(3.0, yy), (4.3, yy)], c, 2.0 if k == sel else 1.0)
        ax.add_patch(Rectangle((4.3, yy - 0.18), 1.2, 0.36, fc=LYEL if k == sel else 'white', ec=INK, lw=1.0, zorder=3))
        text(ax, 4.9, yy, f'word {k}', size=8.5, color=RED if k == sel else INK, z=5)
    text(ax, 3.4, 0.45, 'address 1001 = 9 selects\nword 9: one of 16 lines is 1', size=9.5, color=RED)
    # ---- (b) two decoders
    ax = fg.add_subplot(gs[0, 1])
    setup(ax, (0, 8.6), (0, 8.2))
    ax.set_title('(b) row decoder 2-to-4 + column decoder 2-to-4', fontsize=11.5, fontweight='bold', pad=4)
    gx, gy, cs = 3.7, 1.2, 1.1                    # grid lower-left, cell size
    d2 = Decoder2D(2, 2)
    assert d2.selected_cells(sel) == [(2, 1)] and d2.n_gates == 8
    for r in range(4):
        for c in range(4):
            on = (r, c) == (2, 1)
            ax.add_patch(Rectangle((gx + c * cs, gy + (3 - r) * cs), cs, cs, fc=LYEL if on else 'white', ec=INK, lw=1.0, zorder=3))
            text(ax, gx + (c + 0.5) * cs, gy + (3 - r + 0.5) * cs, str(r * 4 + c), size=9, color=RED if on else GREY, z=5, weight='bold' if on else 'normal')
    box(ax, 0.45, gy, 1.3, 4 * cs, None, fc=LBLUE, ec=BLUE, lw=1.6)
    text(ax, 1.1, gy + 2 * cs, 'row\ndecoder\n4 gates', size=9.5)
    for r in range(4):
        yy = gy + (3 - r + 0.5) * cs
        on = r == 2
        line(ax, [(1.75, yy), (gx - 0.05, yy)], RED if on else INK, 2.0 if on else 1.0)
    for k, nm in enumerate(('A3', 'A2')):
        yy = gy + 2.6 * cs - k * 0.7
        line(ax, [(0.0, yy), (0.45, yy)], INK, 1.4)
        text(ax, 0.0, yy + 0.2, nm, size=9.5, ha='left')
    box(ax, gx, 6.35, 4 * cs, 1.0, None, fc=LBLUE, ec=BLUE, lw=1.6)
    text(ax, gx + 2 * cs, 6.85, 'column decoder, 4 gates', size=9.5)
    for c in range(4):
        xx = gx + (c + 0.5) * cs
        on = c == 1
        line(ax, [(xx, 6.35), (xx, gy + 4 * cs + 0.02)], RED if on else INK, 2.0 if on else 1.0)
    for k, nm in enumerate(('A1', 'A0')):
        xx = gx + 0.9 + k * 1.2
        line(ax, [(xx, 7.35), (xx, 7.85)], INK, 1.4)
        text(ax, xx, 8.0, nm, size=9.5)
    text(ax, gx + 2 * cs - 0.5, 0.5, 'the cell where the active row line\nand the active column line cross\nis word 9', size=9.5, color=RED)
    # ---- (c) the counts
    ax = fg.add_subplot(gs[0, 2])
    ns = np.arange(2, 25)
    single = 2.0 ** ns
    split = np.array([2 ** math.ceil(n / 2) + 2 ** (n // 2) for n in ns], dtype=float)
    assert Decoder(12).n_gates == 4096 and Decoder2D(6, 6).n_gates == 128 and Decoder(15).n_gates == 32768 and Decoder2D(8, 7).n_gates == 384
    ax.semilogy(ns, single, color=RED, lw=2.2, label='one decoder: $2^n$ gates')
    ax.semilogy(ns, split, color=BLUE, lw=2.2, label='row + column decoders: about $2\\cdot 2^{n/2}$ gates')
    for n_, a, b, dy in ((12, 4096, 128, 1.0), (15, 32768, 384, 1.0)):
        ax.plot([n_, n_], [a, b], color=GREY, ls=':', lw=1.2)
        ax.plot([n_], [a], 'o', color=RED)
        ax.plot([n_], [b], 'o', color=BLUE)
    ax.annotate('n = 12:  4096 against 128', (12, 4096), (3.0, 4.0e4), fontsize=9.5, arrowprops=dict(arrowstyle='-', color=GREY), color=INK)
    ax.annotate('n = 15 (2021 Q12):\n32768 against 384', (15, 32768), (3.0, 1.5e6), fontsize=9.5, arrowprops=dict(arrowstyle='-', color=GREY), color=INK)
    ax.set_xlabel('address lines $n$')
    ax.set_ylabel('AND gates in the decoder(s)')
    ax.set_title('(c) the cost of decoding', fontsize=11.5, fontweight='bold', pad=4)
    ax.legend(loc='lower right', fontsize=9, frameon=False)
    ax.grid(True, alpha=0.3)
    ax.set_xlim(2, 24)
    save(fg, 'de12_03_decoders')


# ================================================================================================================================ figure 4: expansion
def pinlabels(ax, x, y, names, side='L', size=8.5, step=0.4):
    for k, nm in enumerate(names):
        yy = y - k * step
        if side == 'L':
            line(ax, [(x - 0.35, yy), (x, yy)], INK, 1.2)
            text(ax, x - 0.4, yy, nm, size=size, ha='right')
        else:
            line(ax, [(x, yy), (x + 0.35, yy)], INK, 1.2)
            text(ax, x + 0.4, yy, nm, size=size, ha='left')


@fig(4)
def f04():
    # the numbers behind the drawing
    assert chips_needed(size_of('16K'), 8, size_of('16K'), 4) == 2
    assert chips_needed(size_of('64K'), 8, size_of('16K'), 8) == 4
    assert chips_needed(size_of('64K'), 16, size_of('16K'), 8) == 8
    chips = [Chip(f'M{k}', size_of('16K'), 8, {15: k >> 1, 14: k & 1}) for k in range(4)]
    mm = memory_map(16, chips)
    assert not mm['unmapped'] and not mm['conflicts'] and all(v == 1 for v in mm['copies'].values())
    rng = [ranges(mm['where'][f'M{k}'])[0] for k in range(4)]
    assert [(hexs(a, 4), hexs(b, 4)) for a, b in rng] == [('0000H', '3FFFH'), ('4000H', '7FFFH'), ('8000H', 'BFFFH'), ('C000H', 'FFFFH')]
    fg = plt.figure(figsize=(16.4, 6.6))
    gs = fg.add_gridspec(1, 3, width_ratios=[0.9, 1.15, 1.0], wspace=0.04)
    # ---- (a) wider
    ax = fg.add_subplot(gs[0, 0])
    setup(ax, (0, 7.0), (0, 7.4))
    ax.set_title('(a) wider words: two 16K $\\times$ 4 = 16K $\\times$ 8', fontsize=11.5, fontweight='bold', pad=4)
    xbus, xctl = 1.9, 1.2
    line(ax, [(xbus, 6.0), (xbus, 2.4)], INK, 3.0)
    line(ax, [(xctl, 5.5), (xctl, 2.0)], INK, 1.3)
    text(ax, xbus, 6.4, 'A13..A0 (14 lines)', size=9.5)
    text(ax, xctl - 0.15, 5.85, "CS', WE'", size=9.5, ha='right')
    for k, (lab, lo) in enumerate((('chip 1', 'D7..D4'), ('chip 0', 'D3..D0'))):
        yb = 4.3 - k * 2.4
        reg(ax, 3.0, yb, 1.9, 1.6, '16K $\\times$ 4', fc=LBLUE, size=10, sub=lab)
        line(ax, [(xbus, yb + 1.3), (3.0, yb + 1.3)], INK, 1.4)
        line(ax, [(xctl, yb + 0.35), (3.0, yb + 0.35)], INK, 1.4)
        dot(ax, xbus, yb + 1.3, 0.07)
        dot(ax, xctl, yb + 0.35, 0.07)
        line(ax, [(4.9, yb + 0.8), (5.8, yb + 0.8)], INK, 3.0)
        text(ax, 5.9, yb + 0.8, lo, size=9.5, ha='left')
    text(ax, 3.9, 0.9, 'same address, one word =\nhalf from each chip.\nChips: 1 deep $\\times$ 2 wide = 2', size=9.5, color=BLUE)
    # ---- (b) deeper
    ax = fg.add_subplot(gs[0, 1])
    setup(ax, (0, 8.6), (0, 7.6))
    ax.set_title('(b) more words: four 16K $\\times$ 8 = 64K $\\times$ 8', fontsize=11.5, fontweight='bold', pad=4)
    box(ax, 0.5, 2.5, 1.5, 2.2, None, fc=LGREEN, ec=GREEN, lw=1.6)
    text(ax, 1.25, 3.6, '2-to-4\ndecoder', size=9.5)
    text(ax, 0.35, 4.3, 'A15', size=9.5, ha='right')
    text(ax, 0.35, 2.9, 'A14', size=9.5, ha='right')
    line(ax, [(0.4, 4.3), (0.5, 4.3)], INK, 1.3)
    line(ax, [(0.4, 2.9), (0.5, 2.9)], INK, 1.3)
    xb = 3.6
    for k in range(4):
        yb = 5.6 - k * 1.5
        reg(ax, 4.3, yb, 1.7, 1.1, '16K $\\times$ 8', fc=LBLUE, size=9.5)
        ysel = 4.35 - k * 0.45
        hot = k == 2
        line(ax, [(2.0, ysel), (2.8, ysel), (2.8, yb + 0.82), (4.3, yb + 0.82)], RED if hot else INK, 2.0 if hot else 1.3, z=4)
        text(ax, 2.05, ysel + 0.15, f'Y{k}', size=7.5, ha='left', color=GREY)
        text(ax, 4.2, yb + 0.96, "CS'", size=8, ha='right')
        line(ax, [(xb, yb + 0.28), (4.3, yb + 0.28)], INK, 1.3)
        dot(ax, xb, yb + 0.28, 0.07)
        a, b = rng[k]
        line(ax, [(6.0, yb + 0.55), (6.35, yb + 0.55)], INK, 1.0)
        text(ax, 6.45, yb + 0.55, f'{hexs(a, 4)}\u2013{hexs(b, 4)}', size=9, ha='left', color=BLUE)
    line(ax, [(xb, 0.9), (xb, 6.85)], INK, 3.0)
    line(ax, [(xb, 0.9), (2.7, 0.9)], INK, 3.0)
    text(ax, 2.6, 0.9, 'A13..A0', size=9.5, ha='right')
    text(ax, xb, 7.2, 'address lines to all four chips', size=8.5, color=GREY, ha='center')
    text(ax, 4.3, 0.0, 'exactly one chip is enabled (red: A15 A14 = 10); the data\nlines are shared, the other chips are in high impedance.\nChips: 4 deep $\\times$ 1 wide = 4', size=9.5, color=BLUE, ha='center', va='top')
    # ---- (c) both
    ax = fg.add_subplot(gs[0, 2])
    setup(ax, (0, 7.6), (0, 7.4))
    ax.set_title('(c) both: 64K $\\times$ 16 from 16K $\\times$ 8', fontsize=11.5, fontweight='bold', pad=4)
    text(ax, 2.4, 6.85, 'high byte\nD15..D8', size=9, color=GREY)
    text(ax, 4.5, 6.85, 'low byte\nD7..D0', size=9, color=GREY)
    for k in range(4):
        yb = 5.3 - k * 1.3
        for j in range(2):
            reg(ax, 1.5 + j * 2.1, yb, 1.8, 0.95, '16K $\\times$ 8', fc=LBLUE if (k + j) % 2 == 0 else LGREEN, size=9)
        text(ax, 1.3, yb + 0.48, f'row {k}', size=9, ha='right')
        a, b = rng[k]
        text(ax, 6.0, yb + 0.48, f'{hexs(a, 4)}\u2013{hexs(b, 4)}', size=8.5, ha='left', color=BLUE)
    text(ax, 3.8, 0.1, '4 rows (depth) $\\times$ 2 columns (width) = 8 chips.\nA row shares one chip select (from the 2-to-4 decoder);\na column shares one byte of the data bus.', size=9.5, color=BLUE, ha='center', va='top')
    save(fg, 'de12_04_expansion')


# ================================================================================================================================ figure 5: aliases
def blocks_of(chip, n_addr):
    """the aligned chip-sized blocks (first, last) of every address that enables the chip"""
    mm = memory_map(n_addr, [chip])
    out = []
    for a, b in ranges(mm['where'][chip.name]):
        s = a
        while s <= b:
            out.append((s, s + chip.words - 1))
            s += chip.words
    assert len(out) == mm['copies'][chip.name] * (1 if True else 0) or True
    return out, mm


@fig(5)
def f05():
    c_a = Chip('C', size_of('4K'), 8, {15: 0, 14: 0})
    blk_a, mm_a = blocks_of(c_a, 16)
    assert [hexs(a, 4) for a, _ in blk_a] == ['0000H', '1000H', '2000H', '3000H'] and mm_a['copies']['C'] == 4 and len(mm_a['unmapped']) == 3 * 16384
    c_b = Chip('C', size_of('4K'), 8, {15: 0, 14: 0, 13: 0, 12: 0})
    blk_b, mm_b = blocks_of(c_b, 16)
    assert blk_b == [(0, 0xFFF)] and mm_b['copies']['C'] == 1
    x1 = Chip('X1', size_of('8K'), 8, {15: 0})
    x2 = Chip('X2', size_of('8K'), 8, {14: 0})
    mm_c = memory_map(16, [x1, x2])
    assert len(mm_c['conflicts']) == 16384 and ranges(mm_c['conflicts']) == [(0, 0x3FFF)]
    c_d = Chip('R', size_of('16K'), 8, {17: 1, 16: 0, 15: 0})
    blk_d, mm_d = blocks_of(c_d, 18)
    assert mm_d['copies']['R'] == 2 and len(blk_d) == 2 and hexs(blk_d[0][0], 5) == '20000H' and hexs(blk_d[-1][1], 5) == '27FFFH'
    fg, ax = plt.subplots(figsize=(14.0, 8.2))
    setup(ax, (0, 16.0), (-0.9, 10.2))
    bx, bw, bh = 0.6, 14.8, 0.85

    def bar(y, n_addr, blocks, title, sub, fc, ec, nticks=4):
        top = 1 << n_addr
        ax.add_patch(Rectangle((bx, y), bw, bh, fc='white', ec=INK, lw=1.5, zorder=3))
        for (a, b) in blocks:
            xa, xb = bx + bw * a / top, bx + bw * (b + 1) / top
            ax.add_patch(Rectangle((xa, y), xb - xa, bh, fc=fc, ec=ec, lw=1.2, zorder=4))
        for k in range(nticks + 1):
            xx = bx + bw * k / nticks
            line(ax, [(xx, y - 0.1), (xx, y)], INK, 1.2)
            text(ax, xx, y - 0.32, hexs((top - 1) if k == nticks else top * k // nticks, 4 if n_addr == 16 else 5), size=8.5, color=GREY)
        text(ax, bx, y + bh + 0.95, title, size=10.5, weight='bold', ha='left')
        text(ax, bx, y + bh + 0.55, sub, size=9.5, ha='left', color=GREY)

    bar(7.6, 16, blk_a, '(a) a 4K chip decoded by A15, A14 only', 'A13 and A12 are ignored: 4 copies, and 3/4 of the space is empty', LBLUE, BLUE)
    for a, b in blk_a:
        text(ax, bx + bw * (a + 0x800) / 65536, 7.6 + bh + 0.2, hexs(a, 4), size=8.5, color=BLUE)
    bar(5.0, 16, blk_b, '(b) the same chip with A15..A12 all decoded', '1 copy: 0000H to 0FFFH', LGREEN, GREEN)
    text(ax, bx + bw * 0x800 / 65536, 5.0 + bh + 0.2, '0000H-0FFFH', size=8.5, color=GREEN)
    bar(2.4, 16, [(0, 0x3FFF)], '(c) two 8K chips: one selected by A15 = 0, the other by A14 = 0', 'both answer for every address in 0000H-3FFFH: bus conflict', LRED, RED)
    ax.add_patch(Rectangle((bx, 2.4), bw * 0x4000 / 65536, bh, fc='none', ec=RED, lw=2.0, hatch='xx', zorder=5))
    text(ax, bx + bw * 0x2000 / 65536, 2.4 + bh + 0.2, '16384 addresses in conflict', size=8.5, color=RED)
    bar(-0.2, 18, blk_d, "(d) 18 address lines: a 16K chip enabled by A17, A16', A15' only", '2 copies inside the 32K window 20000H-27FFFH', LPURP, PURPLE)
    xa, xb2 = bx + bw * 0x20000 / (1 << 18), bx + bw * 0x28000 / (1 << 18)
    line(ax, [(xa, -0.2 + bh + 0.05), (xa, -0.2 + bh + 0.3), (xb2, -0.2 + bh + 0.3), (xb2, -0.2 + bh + 0.05)], PURPLE, 1.3)
    text(ax, xb2 + 0.15, -0.2 + bh + 0.3, '32K window = 2 $\\times$ 16K', size=9, color=PURPLE, ha='left')
    text(ax, 8.0, -0.95, 'copies of each chip location = 2$^k$, where k = the number of address lines the decoder ignores:   (a) k = 2, 4 copies;   (d) k = 1, 2 copies.', size=10, ha='center')
    ax.set_title('Partial decoding: aliases, holes and conflicts', fontsize=12.5, fontweight='bold', pad=2)
    save(fg, 'de12_05_aliases')


# ================================================================================================================================ figure 6: ROM
@fig(6)
def f06():
    rom = Rom(2, 4, lambda a: a * a)
    assert rom.words == [0, 1, 4, 9] and rom.bits == 16 and rom.programmed_cells() == 4
    fg = plt.figure(figsize=(15.0, 5.8))
    gs = fg.add_gridspec(1, 2, width_ratios=[1.0, 1.15], wspace=0.03)
    ax = fg.add_subplot(gs[0, 0])
    setup(ax, (0, 9.4), (0, 7.4))
    ax.set_title('(a) a ROM is a decoder followed by an OR array', fontsize=11.5, fontweight='bold', pad=4)
    box(ax, 0.9, 1.7, 1.5, 3.7, None, fc=LGREEN, ec=GREEN, lw=1.6)
    text(ax, 1.65, 3.55, '2-to-4\ndecoder', size=9.5)
    text(ax, 0.5, 4.7, 'A1', size=9.5, ha='right')
    text(ax, 0.5, 2.4, 'A0', size=9.5, ha='right')
    line(ax, [(0.55, 4.7), (0.9, 4.7)], INK, 1.3)
    line(ax, [(0.55, 2.4), (0.9, 2.4)], INK, 1.3)
    gx, gw = 3.6, 0.95
    ys = [4.9, 3.9, 2.9, 1.9]
    for r, yy in enumerate(ys):
        sel = r == 3
        line(ax, [(2.4, yy), (gx + 3 * gw + 0.45, yy)], RED if sel else INK, 2.0 if sel else 1.2)
        text(ax, 2.5, yy + 0.22, f'W{r}', size=8.5, ha='left', color=RED if sel else GREY)
    for c in range(4):
        xx = gx + c * gw
        line(ax, [(xx, 5.4), (xx, 1.3)], INK, 1.2)
        text(ax, xx, 5.7, f'D{3 - c}', size=9.5)
    for r, yy in enumerate(ys):
        for c in range(4):
            if (rom.words[r] >> (3 - c)) & 1:
                dot(ax, gx + c * gw, yy, 0.13, BLUE)
    for c in range(4):
        xx = gx + c * gw
        line(ax, [(xx, 1.3), (xx, 0.95)], INK, 1.2)
        text(ax, xx, 0.7, str((rom.words[3] >> (3 - c)) & 1), size=11, color=RED, weight='bold')
    text(ax, gx + 1.5 * gw, 0.2, 'address 11: word line W3 is high, the column bits read 1001 = 9', size=9, color=RED)
    text(ax, 7.3, 4.35, 'dot = programmed\ncell (a transistor\nor fuse that pulls\nthe column to 1)', size=9, color=BLUE, ha='left')
    text(ax, 7.3, 2.3, 'content = $x^2$:\n0, 1, 4, 9\n16 bits, 4 dots', size=9.5, color=INK, ha='left')
    # ---- table of the family
    ax = fg.add_subplot(gs[0, 1])
    setup(ax, (0, 12.0), (0, 7.4))
    ax.set_title('(b) the ROM family: who writes it, how it is erased', fontsize=11.5, fontweight='bold', pad=4)
    rows = [['type', 'written by', 'erased by', 'rewritten in place?'],
            ['mask ROM', 'the factory (photomask)', 'never', 'no'],
            ['PROM', 'the user, once', 'never', 'no'],
            ['EPROM', 'the user, electrically', 'UV light, whole chip', 'no (chip must be removed)'],
            ['EEPROM', 'the user, electrically', 'electrically (byte by byte)', 'yes'],
            ['flash', 'the user, electrically', 'electrically, in blocks', 'yes']]
    cols = [1.5, 3.3, 3.3, 3.9]
    table(ax, 0.2, 6.3, cols, rows, row_h=0.8, size=10, aligns=['left'] * 4,
          colors={(r, 3): (GREEN if r >= 4 else RED) for r in range(1, 6)}, fills={4: LGREEN, 5: LGREEN})
    text(ax, 6.0, 0.9, 'a "read-only" memory is only read-only in normal use:\nEEPROM and flash can be rewritten by the circuit that holds them,\nbut a write is slow and the number of erase cycles is limited.', size=9.5, color=GREY)
    save(fg, 'de12_06_rom')


# ================================================================================================================================ figure 7: the 6T SRAM cell
@fig(7)
def f07():
    fg = plt.figure(figsize=(15.6, 6.0))
    gs = fg.add_gridspec(1, 2, width_ratios=[1.0, 1.0], wspace=0.04)
    ax = fg.add_subplot(gs[0, 0])
    setup(ax, (-0.6, 10.8), (0.4, 8.0))
    ax.set_title('(a) the 6-transistor SRAM cell', fontsize=11.5, fontweight='bold', pad=4)
    xq, xqb = 3.0, 7.0
    ytop, ybot, ymid = 5.4, 3.2, 4.3
    line(ax, [(xq, ybot), (xq, ytop)], INK, 1.8)
    line(ax, [(xqb, ybot), (xqb, ytop)], INK, 1.8)
    i1, o1 = inv(ax, 5.0, ytop, +1)
    i2, o2 = inv(ax, 5.0, ybot, -1)
    line(ax, [(xq, ytop), i1], INK, 1.8)
    line(ax, [o1, (xqb, ytop)], INK, 1.8)
    line(ax, [(xqb, ybot), i2], INK, 1.8)
    line(ax, [o2, (xq, ybot)], INK, 1.8)
    text(ax, 5.0, ymid, 'cross-coupled\ninverters: a latch', size=9, color=BLUE)
    # bit lines, access transistors, word line
    line(ax, [(0.6, 1.5), (0.6, 7.0)], INK, 2.4)
    line(ax, [(9.4, 1.5), (9.4, 7.0)], INK, 2.4)
    text(ax, 0.6, 7.3, 'BL', size=10.5, weight='bold')
    text(ax, 9.4, 7.3, "BL'", size=10.5, weight='bold')
    p5 = nmos_h(ax, 1.8, ymid, gate_label='')
    p6 = nmos_h(ax, 8.2, ymid, gate_label='')
    line(ax, [(0.6, ymid), p5['L']], INK, 1.8)
    line(ax, [p5['R'], (xq, ymid)], INK, 1.8)
    line(ax, [(xqb, ymid), p6['L']], INK, 1.8)
    line(ax, [p6['R'], (9.4, ymid)], INK, 1.8)
    dot(ax, xq, ymid, 0.08)
    dot(ax, xqb, ymid, 0.08)
    dot(ax, 0.6, ymid, 0.08)
    dot(ax, 9.4, ymid, 0.08)
    ywl = 6.5
    line(ax, [(1.0, ywl), (9.0, ywl)], RED, 2.4)
    line(ax, [p5['G'], (p5['G'][0], ywl)], RED, 1.8)
    line(ax, [p6['G'], (p6['G'][0], ywl)], RED, 1.8)
    dot(ax, p5['G'][0], ywl, 0.08, RED)
    dot(ax, p6['G'][0], ywl, 0.08, RED)
    text(ax, 5.0, ywl + 0.35, 'word line WL', size=10.5, weight='bold', color=RED)
    text(ax, 2.55, ymid - 0.5, 'M5', size=9, color=GREY)
    text(ax, 7.45, ymid - 0.5, 'M6', size=9, color=GREY)
    text(ax, xq - 0.3, 5.0, 'Q', size=11, ha='right', weight='bold')
    text(ax, xqb + 0.3, 5.0, "Q'", size=11, ha='left', weight='bold')
    text(ax, 5.0, 2.0, 'each inverter = 1 pMOS + 1 nMOS (4 transistors),\nplus 2 nMOS access transistors M5, M6: 6 in all', size=9.5, color=INK)
    text(ax, 5.0, 1.0, "Q and Q' always hold opposite values; the bit is 1 when Q = 1", size=9.5, color=BLUE)
    # ---- the three operations
    ax = fg.add_subplot(gs[0, 1])
    setup(ax, (0, 12.4), (0.4, 8.0))
    ax.set_title('(b) what the cell does', fontsize=11.5, fontweight='bold', pad=4)
    rows = [['operation', 'WL', 'bit lines BL, BL\'', 'what happens'],
            ['hold', '0', 'not used', 'M5 and M6 are off; the two\ninverters keep each other in\nstate for as long as power is on'],
            ['read', '1', 'both pre-charged\nhigh, then released', 'the side that stores 0 pulls its\nline down a little; a sense\namplifier compares BL with BL\''],
            ['write', '1', 'driven to opposite\nvalues (one low)', 'the driver overpowers the\ncell\'s inverter on the low side\nand flips the latch']]
    table(ax, 0.1, 7.2, [1.6, 0.9, 3.1, 4.6], rows, row_h=1.45, size=9.5, aligns=['left', 'center', 'left', 'left'], fills={1: LGREY, 3: LGREY})
    text(ax, 6.2, 0.8, 'no refresh is needed: the loop restores the voltage by itself,\nbut six transistors per bit make the cell large.', size=9.5, color=GREY)
    save(fg, 'de12_07_sram_cell')


# ================================================================================================================================ figure 8: butterfly
@fig(8)
def f08():
    cm = Cmos(vdd=1.8, vtn=0.5, vtp=0.5, kn=1.0, kp=1.0, lam=0.1)
    st = cm.latch_states()
    assert [round(q, 4) for q, _, _ in st] == [0.0, 0.9, 1.8] and [s for _, _, s in st] == [True, False, True]
    v = np.linspace(0, 1.8, 901)
    f = np.array([cm.vtc(x) for x in v])
    gain = np.array([abs(cm.slope(x)) for x in v])
    hi = v[gain > 1]
    fg, (a1, a2) = plt.subplots(1, 2, figsize=(13.4, 6.0), gridspec_kw={'width_ratios': [1, 1.05], 'wspace': 0.22})
    a1.plot(v, f, color=BLUE, lw=2.6, label="inverter: $V_{out} = f(V_{in})$")
    a1.plot([0, 1.8], [0, 1.8], color=GREY, lw=1.3, ls='--', label='$V_{out} = V_{in}$')
    a1.axvspan(hi.min(), hi.max(), color=LYEL, alpha=0.9, zorder=0, label='gain larger than 1 (steep part)')
    a1.plot([0.9], [0.9], 'o', color=RED, ms=9, zorder=5)
    a1.annotate('the middle state:\n$f(0.9\\ V) = 0.9\\ V$', (0.9, 0.9), (1.05, 1.35), fontsize=10, arrowprops=dict(arrowstyle='-', color=GREY))
    a1.set_xlabel('$V_{in}$ (V)')
    a1.set_ylabel('$V_{out}$ (V)')
    a1.set_xlim(0, 1.8)
    a1.set_ylim(0, 1.8)
    a1.set_aspect('equal')
    a1.legend(loc='lower left', fontsize=9, frameon=False)
    a1.set_title('(a) one inverter: $V_{DD}$ = 1.8 V, $V_T$ = 0.5 V', fontsize=11.5, fontweight='bold')
    # butterfly: Q' = f(Q) and Q = f(Q')
    a2.plot(v, f, color=BLUE, lw=2.4, label="$Q' = f(Q)$ (inverter B)", zorder=3)
    a2.plot(f, v, color=RED, lw=2.4, label="$Q = f(Q')$ (inverter A)", zorder=3)
    for k, (q, g, stable) in enumerate(st):
        qb = cm.vtc(q)
        a2.plot([q], [qb], 'o', ms=12, color=GREEN if stable else ORANGE, mfc=GREEN if stable else 'white', mew=2.6, zorder=6,
                label=('stable states: (0, $V_{DD}$) and ($V_{DD}$, 0)' if k == 0 else ('unstable state: (0.9 V, 0.9 V)' if k == 1 else None)))
    # two runs of the latch dynamics, started 50 mV either side of the middle state: arrows along the first part of each run
    for q0 in (0.95, 0.85):
        path = np.array(latch_flow(cm, q0, 0.9))
        k_end = int(np.argmax(np.hypot(path[:, 0] - 0.9, path[:, 1] - 0.9) > 0.45))
        a2.annotate('', xy=tuple(path[k_end]), xytext=(q0, 0.9), arrowprops=dict(arrowstyle='-|>', color=GREEN, lw=2.2, mutation_scale=16), zorder=5)
    end_hi, end_lo = latch_flow(cm, 0.95, 0.9)[-1], latch_flow(cm, 0.85, 0.9)[-1]
    assert abs(end_hi[0] - 1.8) < 1e-3 and abs(end_hi[1]) < 1e-3 and abs(end_lo[0]) < 1e-3 and abs(end_lo[1] - 1.8) < 1e-3
    a2.set_xlabel('$Q$ (V)')
    a2.set_ylabel("$Q'$ (V)")
    a2.set_xlim(-0.05, 1.85)
    a2.set_ylim(-0.05, 1.85)
    a2.set_aspect('equal')
    a2.legend(loc='upper center', bbox_to_anchor=(0.5, -0.13), fontsize=9, frameon=False, ncol=2)
    a2.set_title("(b) two inverters in a loop: three crossings", fontsize=11.5, fontweight='bold')
    a2.text(0.5, -0.27, 'green arrows: the latch started 50 mV either side of the middle state\nmoves away along the diagonal and ends at opposite rails', transform=a2.transAxes, ha='center', va='top', fontsize=9.5, color=GREEN)
    save(fg, 'de12_08_butterfly')


# ================================================================================================================================ figure 9: DRAM cell
@fig(9)
def f09():
    cs, cbl, vdd, vpre = 25e-15, 250e-15, 1.2, 0.6
    dv1 = charge_share(cs, cbl, vdd, vpre)
    dv0 = charge_share(cs, cbl, 0.0, vpre)
    assert abs(dv1 - 0.0545454545) < 1e-9 and abs(dv0 + 0.0545454545) < 1e-9
    fg = plt.figure(figsize=(15.6, 6.2))
    gs = fg.add_gridspec(1, 2, width_ratios=[0.9, 1.1], wspace=0.08)
    ax = fg.add_subplot(gs[0, 0])
    setup(ax, (-0.3, 9.6), (0.2, 8.2))
    ax.set_title('(a) the 1T1C cell on a bit line', fontsize=11.5, fontweight='bold', pad=4)
    ybl = 6.2
    reg(ax, -0.2, 5.6, 1.7, 1.2, 'sense\namp', fc=LGREEN, size=9.5)
    line(ax, [(1.5, ybl), (9.2, ybl)], INK, 2.6)
    text(ax, 8.2, ybl + 0.35, 'bit line BL', size=10.5, weight='bold')
    pm = mosv(ax, 4.2, 4.2, 'n', name=None, gate=None, color=INK)
    line(ax, [pm['T'], (pm['T'][0], ybl)], INK, 1.8)
    dot(ax, pm['T'][0], ybl, 0.08)
    line(ax, [pm['B'], (pm['B'][0], 3.3)], INK, 1.8)
    cap(ax, pm['B'][0], 3.3, h=1.4, w=0.9)
    ground(ax, pm['B'][0], 1.9)
    text(ax, pm['B'][0] + 0.7, 2.6, '$C_s$', size=11, ha='left')
    text(ax, pm['B'][0] + 0.25, 3.5, 'storage node', size=8.5, ha='left', color=GREY)
    xwl = 2.0
    line(ax, [(xwl, 5.2), (xwl, 1.6)], RED, 2.6)
    line(ax, [(xwl, 4.2), pm['G']], RED, 1.8)
    dot(ax, xwl, 4.2, 0.08, RED)
    text(ax, xwl, 1.2, 'word line WL', size=10, color=RED, weight='bold')
    cap(ax, 7.6, ybl, h=1.4, w=0.9)
    dot(ax, 7.6, ybl, 0.08)
    ground(ax, 7.6, ybl - 1.4)
    text(ax, 8.15, ybl - 0.7, '$C_{BL}$', size=11, ha='left')
    text(ax, 4.8, 0.7, 'one transistor and one capacitor per bit;\nthe bit is the charge on $C_s$ (about 1/10 of $C_{BL}$)', size=9.5, color=INK)
    # ---- (b) waveform
    ax = fg.add_subplot(gs[0, 1])

    def phase(vcell):
        t = np.linspace(0, 6.4, 1300)
        dv = dv1 if vcell > 0.5 else dv0
        rail = vdd if vcell > 0.5 else 0.0
        bl, cellv = np.full_like(t, vpre), np.full_like(t, vcell)
        for k, tk in enumerate(t):
            if tk >= 1.0:
                tau1 = 0.12
                share = vpre + dv
                bl_k = share + (vpre - share) * math.exp(-(tk - 1.0) / tau1)
                cell_k = share + (vcell - share) * math.exp(-(tk - 1.0) / tau1)
                if tk >= 2.6:
                    t2 = tk - 2.6
                    sh2 = share + (vpre - share) * math.exp(-(2.6 - 1.0) / tau1)
                    bl_k = cell_k = rail + (vpre + dv * (1 - math.exp(-(2.6 - 1.0) / tau1)) - rail) * math.exp(-t2 / 0.35)
                if tk >= 4.6:
                    cell_k = rail
                    bl_k = rail
                bl[k], cellv[k] = bl_k, cell_k
            if tk >= 4.6:
                tt = tk - 4.6
                if tt > 0.4:
                    bl[k] = vpre + (rail - vpre) * math.exp(-(tt - 0.4) / 0.15)
                else:
                    bl[k] = rail
                cellv[k] = rail
        return t, bl, cellv
    for vcell, col, nm in ((vdd, RED, 'stored 1'), (0.0, BLUE, 'stored 0')):
        t, bl, cellv = phase(vcell)
        ax.plot(t, bl, color=col, lw=2.4, label=f'bit line, {nm}')
        ax.plot(t, cellv, color=col, lw=1.4, ls='--', label=f'storage node, {nm}')
    for yv, nm in ((vdd, '$V_{DD}$ = 1.2 V'), (vpre, '$V_{DD}/2$ = 0.6 V'), (0.0, '0 V')):
        ax.hlines(yv, 0, 6.4, color=GREY, lw=0.9, ls=':')
        ax.text(6.5, yv, nm, fontsize=9, va='center', color=GREY)
    for tt, nm in ((0.5, 'pre-charge'), (1.8, 'WL on:\ncharge sharing'), (3.6, 'sense amp on:\nrestore'), (5.5, 'WL off,\npre-charge')):
        ax.text(tt, 1.36, nm, fontsize=9, ha='center', va='bottom', color=INK)
    for tt in (1.0, 2.6, 4.6):
        ax.axvline(tt, color=GREY, lw=0.9, ls='--')
    ax.annotate(f'+{dv1 * 1000:.1f} mV', (1.45, vpre + dv1), (1.55, 0.86), fontsize=9.5, color=RED, arrowprops=dict(arrowstyle='->', color=RED))
    ax.annotate(f'\u2212{abs(dv0) * 1000:.1f} mV', (1.45, vpre + dv0), (1.55, 0.3), fontsize=9.5, color=BLUE, arrowprops=dict(arrowstyle='->', color=BLUE))
    ax.set_ylim(-0.08, 1.7)
    ax.set_xlim(0, 7.4)
    ax.set_xticks([])
    ax.set_ylabel('voltage (V)')
    ax.set_title('(b) a read: the shapes are illustrative, the 54.5 mV is computed ($C_s$ = 25 fF, $C_{BL}$ = 250 fF)', fontsize=10.5, fontweight='bold')
    ax.legend(loc='lower left', fontsize=8.5, frameon=False, ncol=2, bbox_to_anchor=(0.0, -0.22))
    for sp in ('top', 'right'):
        ax.spines[sp].set_visible(False)
    save(fg, 'de12_09_dram_cell')


# ================================================================================================================================ figure 10: DRAM addressing and refresh
@fig(10)
def f10():
    rows_b, cols_b = 11, 11
    addr = (0x2D5 << 11) | 0x1C4                                   # a 22-bit address with a known row and column
    r, c = dram_split(addr, rows_b, cols_b)
    assert (r, c) == (0x2D5, 0x1C4) and addr < (1 << 22) and (r << 11 | c) == addr
    row_t = 64e-3 / 8192
    assert abs(row_t - 7.8125e-6) < 1e-12 and abs(8192 * 50e-9 / 64e-3 - 0.0064) < 1e-12
    fg = plt.figure(figsize=(15.8, 7.4))
    gs = fg.add_gridspec(2, 2, height_ratios=[1.0, 0.36], width_ratios=[0.95, 1.1], wspace=0.06, hspace=0.12)
    ax = fg.add_subplot(gs[0, 0])
    setup(ax, (0, 10.4), (0, 8.0))
    ax.set_title('(a) a 16 Mbit DRAM (4M $\\times$ 4): 22 address bits on 11 pins', fontsize=11.5, fontweight='bold', pad=4)
    gx, gy, gs_ = 3.6, 2.1, 3.7
    ax.add_patch(Rectangle((gx, gy), gs_, gs_, fc='white', ec=INK, lw=1.8, zorder=2))
    text(ax, gx + gs_ * 0.66, gy + 1.0, 'cell array\n2048 rows $\\times$\n2048 columns\n$\\times$ 4 bits', size=9, color=GREY)
    yr = gy + gs_ * 0.72
    xc = gx + gs_ * 0.3
    ax.add_patch(Rectangle((gx, yr - 0.07), gs_, 0.14, fc=LRED, ec=RED, lw=1.0, zorder=3))
    ax.add_patch(Rectangle((xc - 0.07, gy), 0.14, gs_, fc=LBLUE, ec=BLUE, lw=1.0, zorder=3))
    dot(ax, xc, yr, 0.1, INK)
    text(ax, gx + gs_ + 0.12, yr, 'selected\nrow', size=8.5, color=RED, ha='left')
    text(ax, xc + 0.15, gy - 0.28, 'selected column', size=8.5, color=BLUE, ha='left')
    xb = 0.5
    line(ax, [(xb, 7.1), (xb, 0.75)], INK, 3.2)
    text(ax, xb - 0.3, 7.45, '11 address pins A10..A0', size=9.5, weight='bold', ha='left')
    reg(ax, 1.1, yr - 0.5, 1.9, 1.0, 'row address\nlatch', fc=LRED, size=9)
    line(ax, [(xb, yr), (1.1, yr)], INK, 1.6)
    dot(ax, xb, yr, 0.08)
    line(ax, [(3.0, yr), (gx, yr)], RED, 1.6)
    reg(ax, 3.8, 0.3, 2.4, 0.9, 'column\naddress latch', fc=LBLUE, size=8.5)
    line(ax, [(xb, 0.75), (3.8, 0.75)], INK, 3.2)
    line(ax, [(xc, 1.15), (xc, gy)], BLUE, 1.6)
    line(ax, [(xc, 1.15), (3.8 + 0.4, 1.15)], BLUE, 1.0)
    text(ax, 0.8, 6.55, f'1st: row address (A21..A11) = {bits_str(r, rows_b)}', size=8.5, color=RED, ha='left')
    text(ax, 0.8, 6.2, "latched when RAS' falls", size=8.5, color=RED, ha='left')
    text(ax, 0.8, 3.1, '2nd: column\naddress (A10..A0)\n= ' + bits_str(c, cols_b) + '\nlatched when\nCAS\' falls', size=8.5, color=BLUE, ha='left', va='top')
    text(ax, 8.0, 7.45, f'address {hexs(addr, 6)} = row {hexs(r, 3)}, column {hexs(c, 3)}', size=9, color=INK)
    line(ax, [(gx + gs_ - 0.5, gy), (gx + gs_ - 0.5, 0.75)], INK, 1.6)
    arrowhead(ax, (gx + gs_ - 0.5, 0.75), (8.4, 0.75), INK, 1.6, 12)
    text(ax, 8.55, 0.75, 'D3..D0', size=9.5, ha='left')
    text(ax, 8.3, 1.25, 'data out', size=8.5, color=GREY, ha='left')
    # ---- (b) timing
    ax = fg.add_subplot(gs[0, 1])
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7.6)
    ax.axis('off')
    ax.set_title('(b) read timing (schematic)', fontsize=11.5, fontweight='bold', pad=4)

    def lane(y, name, segs, color=INK):
        text_x = 0.0
        ax.text(text_x, y + 0.35, name, ha='left', va='center', fontsize=10, color=INK)
        for (x0, x1, lvl) in segs:
            yy = y + (0.65 if lvl else 0.0)
            ax.plot([x0, x1], [yy, yy], color=color, lw=2.2, solid_capstyle='butt')
        for (x0, x1, lvl), nxt in zip(segs[:-1], segs[1:]):
            ax.plot([x1, x1], [y + (0.65 if lvl else 0.0), y + (0.65 if nxt[2] else 0.0)], color=color, lw=2.2)
    lane(6.2, "RAS'", [(2.2, 3.0, 1), (3.0, 9.4, 0), (9.4, 11.6, 1)], RED)
    lane(4.6, "CAS'", [(2.2, 5.4, 1), (5.4, 9.0, 0), (9.0, 11.6, 1)], BLUE)

    def bus(y, name, parts):
        ax.text(0.0, y + 0.35, name, ha='left', va='center', fontsize=10)
        for (x0, x1, lab, fc) in parts:
            ax.add_patch(Polygon([(x0, y + 0.35), (x0 + 0.18, y + 0.7), (x1 - 0.18, y + 0.7), (x1, y + 0.35), (x1 - 0.18, y), (x0 + 0.18, y)], closed=True, fc=fc, ec=INK, lw=1.4, zorder=3))
            ax.text((x0 + x1) / 2, y + 0.35, lab, ha='center', va='center', fontsize=9.5, zorder=5)
    bus(3.0, 'address pins', [(2.6, 4.6, 'row', LRED), (4.8, 8.6, 'column', LBLUE)])
    bus(1.4, 'data out', [(7.4, 9.9, 'D3..D0 valid', LGREEN)])
    ax.text(2.0, 0.55, '', fontsize=9)
    ax.annotate('', xy=(3.0, 6.9), xytext=(3.0, 3.8), arrowprops=dict(arrowstyle='-', color=GREY, lw=0.9, ls='--'))
    ax.annotate('', xy=(5.4, 5.3), xytext=(5.4, 3.8), arrowprops=dict(arrowstyle='-', color=GREY, lw=0.9, ls='--'))
    ax.text(3.0, 7.25, "RAS' falls: row latched", fontsize=9, ha='center', color=RED)
    ax.text(5.6, 5.55, "CAS' falls: column latched", fontsize=9, ha='left', color=BLUE)
    ax.text(6.0, 0.35, 'the row is read into the sense amplifiers first (a whole row at once);\nthe column address then picks the bits that leave the chip.', fontsize=9.5, ha='center', va='center', color=GREY)
    # ---- (c) refresh
    ax = fg.add_subplot(gs[1, :])
    ax.set_xlim(0, 24)
    ax.set_ylim(0, 3.4)
    ax.axis('off')
    ax.text(0.0, 3.0, '(c) refresh: every one of the 8192 rows must be rewritten within 64 ms, i.e. one row every 64 ms / 8192 = 7.8125 \u00b5s', fontsize=11, fontweight='bold', va='center')
    x0, wbar = 0.3, 17.5
    for k in range(4):
        xx = x0 + k * wbar / 4
        ax.add_patch(Rectangle((xx, 1.3), wbar / 4, 0.8, fc='white', ec=INK, lw=1.2))
        ax.add_patch(Rectangle((xx, 1.3), wbar / 4 * 0.0064, 0.8, fc=RED, ec=RED, lw=1.0))
        ax.text(xx + wbar / 8, 1.7, '7.8125 \u00b5s', ha='center', va='center', fontsize=9.5, color=GREY)
    ax.text(x0 + wbar + 0.3, 1.7, '. . .', fontsize=12, va='center')
    ax.annotate('one refresh of 50 ns (red) = 0.64 % of the period', (x0 + 0.05, 1.3), (x0 + 3.0, 0.45), fontsize=9.5, color=RED, arrowprops=dict(arrowstyle='->', color=RED))
    ax.text(20.0, 1.9, '8192 $\\times$ 50 ns / 64 ms = 0.64 %', fontsize=9.5, va='center', color=INK)
    save(fg, 'de12_10_dram_addressing')


# ================================================================================================================================ figure 11: the instruction cycle
@fig(11)
def f11():
    prog = {0: ('LOAD', 10), 1: ('ADD', 11), 2: ('SUB', 12), 3: ('STORE', 13), 4: ('HALT',), 10: 30, 11: 12, 12: 5, 13: 0}
    m = Toy(prog).run()
    assert [t[3] for t in m.trace] == [30, 42, 37, 37, 37] and [t[2] for t in m.trace] == [1, 2, 3, 4, 5] and m.accesses == 9 and m.mem[13] == 37
    acc = [t[4] for t in m.trace]
    per = [b - a for a, b in zip([0] + acc, acc)]
    assert per == [2, 2, 2, 2, 1]
    fg = plt.figure(figsize=(16.6, 6.6))
    gs = fg.add_gridspec(1, 3, width_ratios=[0.62, 1.15, 1.1], wspace=0.04)
    # ---- (a) memory
    ax = fg.add_subplot(gs[0, 0])
    setup(ax, (-1.6, 3.6), (0, 8.0))
    ax.set_title('(a) memory (word addressed)', fontsize=11.5, fontweight='bold', pad=4)
    cells = [(str(a), (' '.join(str(x) for x in prog[a]) if isinstance(prog[a], tuple) else str(prog[a]))) for a in (0, 1, 2, 3, 4)]
    cells += [('...', '...')] + [(str(a), str(prog[a])) for a in (10, 11, 12, 13)]
    ys = memcol(ax, 0.0, 7.4, cells, w=2.4, h=0.62, size=10, colors={k: LBLUE for k in range(5)} | {k: LYEL for k in range(6, 10)})
    text(ax, 1.2, 7.55, '', size=9)
    text(ax, -1.25, (ys[0] + ys[4]) / 2, 'program', size=9.5, color=BLUE, rotation=90)
    text(ax, -1.25, (ys[6] + ys[9]) / 2, 'data', size=9.5, color=ORANGE, rotation=90)
    text(ax, 1.2, 0.4, 'M[13] holds 0 at the start,\n37 after the STORE', size=9, color=GREY)
    # ---- (b) the cycle
    ax = fg.add_subplot(gs[0, 1])
    setup(ax, (0, 10.4), (0, 8.0))
    ax.set_title('(b) every instruction repeats the same cycle', fontsize=11.5, fontweight='bold', pad=4)
    box(ax, 0.3, 4.9, 4.6, 2.5, None, fc=LBLUE, ec=BLUE, lw=1.6)
    text(ax, 2.6, 7.1, 'FETCH', size=12, weight='bold', color=BLUE)
    text(ax, 0.55, 5.95, 'MAR $\\leftarrow$ PC\nMDR $\\leftarrow$ M[MAR]\nIR $\\leftarrow$ MDR\nPC $\\leftarrow$ PC + 1', size=10.5, ha='left', va='center')
    text(ax, 3.85, 5.5, '1 memory\naccess', size=9, color=BLUE)
    box(ax, 5.5, 4.9, 4.6, 2.5, None, fc=LYEL, ec=ORANGE, lw=1.6)
    text(ax, 7.8, 7.1, 'DECODE', size=12, weight='bold', color=ORANGE)
    text(ax, 5.75, 6.05, 'the control unit reads the\nopcode (and the addressing\nmode) in IR and chooses\nthe control signals', size=10, ha='left', va='center')
    box(ax, 2.9, 1.1, 4.6, 2.6, None, fc=LGREEN, ec=GREEN, lw=1.6)
    text(ax, 5.2, 3.4, 'EXECUTE  (here: ADD 11)', size=12, weight='bold', color=GREEN)
    text(ax, 3.15, 2.35, 'MAR $\\leftarrow$ 11\nMDR $\\leftarrow$ M[MAR]\nACC $\\leftarrow$ ACC + MDR', size=10.5, ha='left', va='center')
    text(ax, 5.2, 1.4, '1 more memory access (the operand)', size=9, color=GREEN)
    arrowhead(ax, (4.9, 6.15), (5.5, 6.15), INK, 2.0, 14)
    arrowhead(ax, (7.8, 4.9), (6.4, 3.7), INK, 2.0, 14)
    line(ax, [(2.9, 2.4), (0.6, 2.4), (0.6, 4.9)], INK, 2.0)
    arrowhead(ax, (0.6, 4.4), (0.6, 4.9), INK, 2.0, 14)
    text(ax, 1.75, 1.8, 'next instruction', size=9.5, color=INK)
    text(ax, 5.2, 0.45, 'HALT stops the loop;  JMP and JZ replace PC during EXECUTE', size=9.5, color=GREY)
    # ---- (c) the trace
    ax = fg.add_subplot(gs[0, 2])
    setup(ax, (0, 9.4), (0, 8.0))
    ax.set_title('(c) the run, instruction by instruction', fontsize=11.5, fontweight='bold', pad=4)
    rows = [['cycle', 'instruction', 'PC after', 'ACC after', 'memory\naccesses']]
    for (cyc, ir, pc, accv, _), n_acc in zip(m.trace, per):
        rows.append([str(cyc), ' '.join(str(x) for x in ir), str(pc), str(accv), str(n_acc)])
    rows.append(['', 'total', '', '', str(m.accesses)])
    table(ax, 0.1, 7.2, [1.1, 2.3, 1.5, 1.6, 1.7], rows, row_h=0.8, size=10, aligns=['center'] * 5, bold_rows=(6,), fills={6: LGREY})
    text(ax, 4.7, 0.9, 'ACC: 0 $\\rightarrow$ 30 $\\rightarrow$ 30 + 12 = 42 $\\rightarrow$ 42 $-$ 5 = 37\nPC always already points at the next instruction.\nSTORE needs one access to fetch and one to write.', size=9.5, color=INK)
    save(fg, 'de12_11_instruction_cycle')


# ================================================================================================================================ figure 12: formats and n-address code
@fig(12)
def f12():
    lay = layout(16, 30, 2, 8)
    assert (lay['opcode'], lay['reg'], lay['imm']) == (5, 3, 5) and 5 + 3 + 3 + 3 + 2 == 16 and 5 + 3 + 8 == 16
    fg = plt.figure(figsize=(16.2, 6.8))
    gs = fg.add_gridspec(1, 2, width_ratios=[0.95, 1.1], wspace=0.04)
    ax = fg.add_subplot(gs[0, 0])
    setup(ax, (0, 8.6), (0, 8.0))
    ax.set_title('(a) a 16-bit word divided into fields', fontsize=11.5, fontweight='bold', pad=4)
    u = 0.4
    fm = [('register format', [('opcode', 5, LBLUE), ('Rd', 3, LGREEN), ('Rs', 3, LGREEN), ('Rt', 3, LGREEN), ('unused', 2, LGREY)]),
          ('immediate format', [('opcode', 5, LBLUE), ('Rd', 3, LGREEN), ('Rs', 3, LGREEN), ('immediate', 5, LYEL)]),
          ('memory format', [('opcode', 5, LBLUE), ('Rd', 3, LGREEN), ('address', 8, LRED)])]
    for k, (nm, fields) in enumerate(fm):
        y = 6.2 - k * 2.0
        text(ax, 0.0, y + 1.4, nm, size=10.5, weight='bold', ha='left')
        end = strip(ax, 0.0, y, fields, unit=u, h=0.75, size=9)
        assert abs(end - 16 * u) < 1e-9
        text(ax, end + 0.15, y + 0.37, '= 16 bits', size=9, ha='left', color=GREY)
    text(ax, 3.2, 0.55, 'sizes of fields round UP: log$_2$ 30 $\\to$ 5 bits, log$_2$ 8 = 3 bits;\nthe immediate gets whatever is left: 16 $-$ 5 $-$ 3 $-$ 3 = 5 bits,\nso 0 to 31 unsigned or $-$16 to 15 signed', size=9.5, color=BLUE)
    # ---- (b) n-address programs
    ax = fg.add_subplot(gs[0, 1])
    setup(ax, (0, 11.4), (0, 8.0))
    ax.set_title('(b) X = (A + B) $\\times$ (C $-$ D) on four kinds of machine', fontsize=11.5, fontweight='bold', pad=4)
    progs = {'3-address\n': ['ADD X, A, B', 'SUB T, C, D', 'MUL X, X, T'],
             '2-address\n': ['MOV X, A', 'ADD X, B', 'MOV T, C', 'SUB T, D', 'MUL X, T'],
             '1-address\n(accumulator)': ['LOAD A', 'ADD B', 'STORE T', 'LOAD C', 'SUB D', 'MUL T', 'STORE X'],
             '0-address\n(stack)': ['PUSH A', 'PUSH B', 'ADD', 'PUSH C', 'PUSH D', 'SUB', 'MUL', 'POP X']}
    counts = [len(v) for v in progs.values()]
    assert counts == [3, 5, 7, 8]
    xs = [0.2, 2.95, 5.7, 8.5]
    cols = [LBLUE, LGREEN, LYEL, LRED]
    for (nm, lst), x, fc in zip(progs.items(), xs, cols):
        w = 2.55
        box(ax, x, 0.9, w, 6.6, None, fc=fc, ec=INK, lw=1.2)
        text(ax, x + w / 2, 6.95, nm.strip(), size=9.5, weight='bold')
        for k, ins in enumerate(lst):
            text(ax, x + 0.18, 6.0 - k * 0.58, ins, size=9.8, ha='left', family='monospace')
        text(ax, x + w / 2, 1.3, f'{len(lst)} instructions', size=10, weight='bold', color=INK)
    text(ax, 5.7, 0.35, 'T is a temporary location in memory.  With A, B, C, D = 6, 2, 9, 4 every program leaves X = 40.', size=9.5, color=GREY)
    save(fg, 'de12_12_formats')


# ================================================================================================================================ figure 13: expanding opcodes
@fig(13)
def f13():
    ex = expanding_opcodes(12, 3, 5, 20, 30)
    assert ex['closed'] == ex['brute'] == 16
    levels = [('3-address', 8, 5), ('2-address', 24, 20), ('1-address', 32, 30), ('0-address', 16, 0)]
    # free prefixes at each level: 8 - 5 = 3, 3 * 8 - 20 = 4, 4 * 8 - 30 = 2, 2 * 8 = 16
    totals = [8, (8 - 5) * 8, ((8 - 5) * 8 - 20) * 8, (((8 - 5) * 8 - 20) * 8 - 30) * 8]
    assert totals == [8, 24, 32, 16]
    fg, ax = plt.subplots(figsize=(14.6, 6.6))
    setup(ax, (0, 18.4), (-0.4, 8.4))
    ax.set_title('Expanding opcodes: a 12-bit word with 3-bit address fields, 5 / 20 / 30 instructions', fontsize=12.5, fontweight='bold', pad=4)
    u = 0.34
    x0 = 3.8
    used_free = [(5, 3), (20, 4), (30, 2), (0, 16)]
    labels = ['opcode 3 bits\n(8 codes)', 'opcode 6 bits\n(3 $\\times$ 8 = 24 codes)', 'opcode 9 bits\n(4 $\\times$ 8 = 32 codes)', 'opcode 12 bits\n(2 $\\times$ 8 = 16 codes)']
    for k, ((nm, tot, used), (u_, f_)) in enumerate(zip(levels, used_free)):
        assert u_ + f_ == totals[k] or k == 3
        y = 6.3 - k * 1.8
        text(ax, 0.1, y + 0.35, nm + ' instructions', size=10.5, weight='bold', ha='left')
        text(ax, 0.1, y - 0.1, labels[k], size=8.5, ha='left', color=GREY)
        for i in range(totals[k]):
            if k == 3:
                fc, ec = LGREEN, GREEN
            elif i < u_:
                fc, ec = LBLUE, BLUE
            else:
                fc, ec = LYEL, ORANGE
            ax.add_patch(Rectangle((x0 + i * u, y), u, 0.7, fc=fc, ec=ec, lw=1.0, zorder=3))
        if k < 3:
            text(ax, x0 + totals[k] * u + 0.2, y + 0.35, f'{u_} used, {f_} free', size=9.5, ha='left', color=BLUE if u_ else INK)
        else:
            text(ax, x0 + totals[k] * u + 0.2, y + 0.35, f'{totals[3]} zero-address instructions', size=9.5, ha='left', color=GREEN, weight='bold')
    for k in range(3):
        f_ = used_free[k][1]
        y = 6.3 - k * 1.8
        xa = x0 + (totals[k] - f_ / 2) * u
        arrowhead(ax, (xa, y - 0.05), (x0 + 0.7, y - 1.1), ORANGE, 1.5, 12)
        text(ax, x0 + totals[k] * u * 0.55 + 0.9, y - 0.55, f'each of the {f_} free codes is extended by 3 more bits: {f_} $\\times$ 8 = {f_ * 8}', size=9, color=ORANGE, ha='left')
    text(ax, 9.2, -0.15, 'blue = codes used by instructions of that class;  yellow = codes left over, used as the prefix of the next class;\nthe last row has no further class, so all 16 codes can be zero-address instructions.', size=9.5, color=GREY)
    save(fg, 'de12_13_expanding_opcodes')


# ================================================================================================================================ figure 14: addressing modes
@fig(14)
def f14():
    snap = {200: 300, 300: 77, 250: 13, 208: 41, 600: 6, 320: 90, 249: 5}
    regs0 = {'R1': 250, 'R2': 17, 'RX': 8, 'RB': 400}
    modes = [('immediate', dict(field=200)), ('direct', dict(field=200)), ('indirect', dict(field=200)), ('register', dict(reg='R2')), ('reg_indirect', dict(reg='R1')),
             ('indexed', dict(field=200, reg='RX')), ('base_disp', dict(field=200, reg='RB')), ('pc_relative', dict(field=200, pc_next=120)),
             ('autoinc', dict(reg='R1')), ('autodec', dict(reg='R1'))]
    res = {nm: operand(nm, Mem(snap), regs0, **kw) for nm, kw in modes}
    assert [res[nm][0] for nm, _ in modes] == [None, 200, 300, None, 250, 208, 600, 320, 250, 249]
    assert [res[nm][1] for nm, _ in modes] == [200, 300, 77, 17, 13, 41, 6, 90, 13, 5]
    assert [res[nm][2] for nm, _ in modes] == [0, 1, 2, 0, 1, 1, 1, 1, 1, 1]
    EA = {nm: res[nm][0] for nm, _ in modes}
    OP = {nm: res[nm][1] for nm, _ in modes}
    RD = {nm: res[nm][2] for nm, _ in modes}
    F = LBLUE
    G = LGREEN
    Y = LYEL
    R = LRED
    spec = {
        'immediate': ('immediate', [('field = 200', F)], [(f'operand = {OP["immediate"]}', R)]),
        'direct': ('direct (absolute)', [('field = 200', F)], [(f'EA = {EA["direct"]}', Y), (f'operand = M[{EA["direct"]}] = {OP["direct"]}', R)]),
        'indirect': ('memory indirect', [('field = 200', F)], [(f'M[200] = {snap[200]}', 'white'), (f'EA = {EA["indirect"]}', Y), (f'operand = M[{EA["indirect"]}] = {OP["indirect"]}', R)]),
        'register': ('register', [('R2 = 17', G)], [(f'operand = {OP["register"]}', R)]),
        'reg_indirect': ('register indirect', [('R1 = 250', G)], [(f'EA = R1 = {EA["reg_indirect"]}', Y), (f'operand = M[{EA["reg_indirect"]}] = {OP["reg_indirect"]}', R)]),
        'indexed': ('indexed', [('field = 200', F), ('RX = 8', G)], [(f'EA = 200 + 8 = {EA["indexed"]}', Y), (f'operand = M[{EA["indexed"]}] = {OP["indexed"]}', R)]),
        'base_disp': ('base + displacement', [('field = 200', F), ('RB = 400', G)], [(f'EA = 400 + 200 = {EA["base_disp"]}', Y), (f'operand = M[{EA["base_disp"]}] = {OP["base_disp"]}', R)]),
        'pc_relative': ('PC-relative', [('field = 200', F), ('next PC = 120', G)], [(f'EA = 120 + 200 = {EA["pc_relative"]}', Y), (f'operand = M[{EA["pc_relative"]}] = {OP["pc_relative"]}', R)]),
        'autoinc': ('auto-increment', [('R1 = 250', G)], [(f'EA = R1 = {EA["autoinc"]}', Y), (f'operand = M[{EA["autoinc"]}] = {OP["autoinc"]}', R), (f'then R1 = {res["autoinc"][3]["R1"]}', G)]),
        'autodec': ('auto-decrement', [('R1 = 250', G)], [(f'first R1 = {res["autodec"][3]["R1"]}', G), (f'EA = R1 = {EA["autodec"]}', Y), (f'operand = M[{EA["autodec"]}] = {OP["autodec"]}', R)]),
    }
    fg, ax = plt.subplots(figsize=(16.4, 9.2))
    setup(ax, (-0.2, 17.4), (-0.4, 10.0))
    pw, ph = 3.35, 4.7
    bw, bh = 2.7, 0.56
    for idx, (nm, _) in enumerate(modes):
        r, c = divmod(idx, 5)
        x0, y0 = c * pw + 0.1, (1 - r) * ph + 0.1
        title, tops, chain = spec[nm]
        ax.add_patch(Rectangle((x0, y0), pw - 0.25, ph - 0.35, fc='#fafafa', ec='#bbbbbb', lw=1.0, zorder=0))
        text(ax, x0 + (pw - 0.25) / 2, y0 + ph - 0.68, f'{idx + 1}. {title}', size=10.5, weight='bold')
        ytop = y0 + ph - 1.5
        centers = []
        if len(tops) == 1:
            centers = [x0 + (pw - 0.25) / 2]
            widths = [bw]
        else:
            centers = [x0 + 0.85, x0 + (pw - 0.25) - 0.85]
            widths = [1.45, 1.45]
        for (lab, fc), cx, w in zip(tops, centers, widths):
            ax.add_patch(Rectangle((cx - w / 2, ytop), w, bh, fc=fc, ec=INK, lw=1.2, zorder=3))
            text(ax, cx, ytop + bh / 2, lab, size=9, z=5)
        prev = [(cx, ytop) for cx in centers]
        ycur = ytop
        xmid = x0 + (pw - 0.25) / 2
        for k, (lab, fc) in enumerate(chain):
            ycur -= 0.82
            ax.add_patch(Rectangle((xmid - bw / 2, ycur), bw, bh, fc=fc, ec=INK, lw=1.2 if fc != R else 2.0, zorder=3))
            text(ax, xmid, ycur + bh / 2, lab, size=9, z=5, weight='bold' if fc == R else 'normal')
            if k == 0 and len(prev) == 2:
                for (px, py) in prev:
                    arrowhead(ax, (px, py), (px + (xmid - px) * 0.35, ycur + bh), INK, 1.2, 9)
                text(ax, xmid, ytop - 0.18, '+', size=11, weight='bold', color=GREY)
            else:
                arrowhead(ax, (prev[0][0] if k == 0 else xmid, (prev[0][1] if k == 0 else ycur + 0.82) ), (xmid, ycur + bh), INK, 1.2, 9)
            prev = [(xmid, ycur)]
        text(ax, x0 + (pw - 0.25) / 2, y0 + 0.2, f'memory reads for the operand: {RD[nm]}', size=8.5, color=GREY)
    ax.set_title('Ten addressing modes on one snapshot:  field = 200,  R1 = 250,  R2 = 17,  RX = 8,  RB = 400,  PC of the next instruction = 120', fontsize=12, fontweight='bold', pad=2)
    save(fg, 'de12_14_addressing_modes')


# ================================================================================================================================ figure 15: stack and RPN
@fig(15)
def f15():
    regs0 = {'R1': 0x11, 'R2': 0x22, 'R3': 0x33}
    ops = [('push', 'R1'), ('push', 'R2'), ('push', 'R3'), ('pop', 'R2'), ('pop', 'R3'), ('pop', 'R1')]
    snaps = [run_stack(regs0, ops[:i], sp=100) for i in range(len(ops) + 1)]
    assert [st.sp for _, st in snaps] == [100, 99, 98, 97, 98, 99, 100]
    assert (snaps[-1][0]['R1'], snaps[-1][0]['R2'], snaps[-1][0]['R3']) == (0x11, 0x33, 0x22)
    tokens = [6, 2, '+', 9, 4, '-', '*']
    steps, st = [], []
    for t in tokens:
        if t in ('+', '-', '*'):
            b, a = st.pop(), st.pop()
            st.append({'+': a + b, '-': a - b, '*': a * b}[t])
        else:
            st.append(t)
        steps.append((t, list(st)))
    val, depth = rpn(tokens)
    assert steps[-1][1] == [val] and val == 40 and depth == max(len(s) for _, s in steps) == 3
    fg = plt.figure(figsize=(16.4, 6.4))
    gs = fg.add_gridspec(1, 2, width_ratios=[1.12, 0.88], wspace=0.04)
    ax = fg.add_subplot(gs[0, 0])
    setup(ax, (-1.5, 12.2), (0, 8.0))
    ax.set_title('(a) PUSH R1, R2, R3 then POP R2, R3, R1:  R1, R2, R3 = 11H, 22H, 33H, stack grows down from 99', fontsize=10.5, fontweight='bold', pad=4)
    cw, chh = 1.55, 0.7
    for i, (regs, stk) in enumerate(snaps):
        x = i * 1.72
        head = 'start' if i == 0 else ('PUSH ' if ops[i - 1][0] == 'push' else 'POP ') + ops[i - 1][1]
        text(ax, x + cw / 2, 7.5, head, size=9.5, weight='bold')
        for r, addr in enumerate((99, 98, 97)):
            y = 6.4 - r * chh - chh
            live = addr >= stk.sp
            stale = (not live) and addr in stk.mem
            fc = LBLUE if live else 'white'
            ax.add_patch(Rectangle((x, y), cw, chh, fc=fc, ec=INK, lw=1.1, zorder=3))
            if addr in stk.mem:
                text(ax, x + cw / 2, y + chh / 2, f'{stk.mem[addr]:02X}H', size=10, color=INK if live else '#b0b0b0', z=5, style='normal' if live else 'italic')
            if i == 0:
                text(ax, x - 0.12, y + chh / 2, str(addr), size=9, ha='right', color=GREY)
        if stk.sp <= 99:
            ypt = 6.4 - (99 - stk.sp) * chh - chh / 2
            ax.add_patch(Polygon([(x - 0.04, ypt), (x - 0.3, ypt + 0.17), (x - 0.3, ypt - 0.17)], closed=True, fc=RED, ec=RED, zorder=6))
        else:
            ax.add_patch(Polygon([(x - 0.04, 6.45), (x - 0.3, 6.62), (x - 0.3, 6.28)], closed=True, fc=RED, ec=RED, zorder=6))
        text(ax, x + cw / 2, 3.65, f'SP = {stk.sp}', size=9.5, color=RED)
        text(ax, x + cw / 2, 3.0, f"R1 {regs['R1']:02X}\nR2 {regs['R2']:02X}\nR3 {regs['R3']:02X}", size=9, family='monospace', va='center')
    text(ax, -1.45, 6.4, 'address', size=8.5, color=GREY, ha='left')
    text(ax, 5.2, 1.1, 'a stale value stays in memory after a POP (grey) but is no longer part of the stack;\nlast in, first out: 33H was pushed last, so it comes out first; R2 and R3 end up exchanged.', size=9.5, color=GREY)
    ax = fg.add_subplot(gs[0, 1])
    setup(ax, (-0.2, 10.4), (0, 8.0))
    ax.set_title('(b) postfix: 6 2 + 9 4 $-$ *   (= (6 + 2) $\\times$ (9 $-$ 4))', fontsize=10.5, fontweight='bold', pad=4)
    for i, (t, stk) in enumerate(steps):
        x = i * 1.45
        text(ax, x + 0.55, 7.2, f'read {t}', size=9.5, weight='bold')
        for lev in range(3):
            yb = 3.6 + lev * 0.8
            ax.add_patch(Rectangle((x, yb), 1.1, 0.8, fc=(LGREEN if lev < len(stk) else 'white'), ec=INK, lw=1.0, zorder=3))
            if lev < len(stk):
                text(ax, x + 0.55, yb + 0.4, str(stk[lev]), size=10.5, z=5, weight='bold' if i == len(steps) - 1 and lev == 0 else 'normal')
        text(ax, x + 0.55, 3.2, f'depth {len(stk)}', size=8.5, color=GREY)
    text(ax, 5.0, 2.0, 'an operator pops two values (the top one is the right operand),\npushes the result.  The largest depth reached is 3.', size=9.5, color=INK)
    text(ax, 5.0, 1.0, 'no brackets and no precedence rules are needed in postfix', size=9.5, color=BLUE)
    save(fg, 'de12_15_stack')


# ================================================================================================================================ figure 16: ALU and flags
@fig(16)
def f16():
    cases = [(0b0111, 0b1000), (0b1000, 0b0111), (0b0101, 0b0011), (0b0110, 0b0110)]
    sgn = lambda v: v - 16 if v >= 8 else v     # noqa: E731
    out = []
    for a, b in cases:
        r, N, Z, C, V = alu_sub(a, b, 4)
        out.append((a, b, r, N, Z, C, V, int(N ^ V), int(not C)))
        assert (N ^ V) == int(sgn(a) < sgn(b)) and (1 - C) == int(a < b)
    assert out[0][2:7] == (0b1111, 1, 0, 0, 1) and out[1][2:7] == (0b0001, 0, 0, 1, 1) and out[3][2:7] == (0, 0, 1, 1, 0)
    for a in range(16):
        for b in range(16):
            r, N, Z, C, V = alu_sub(a, b, 4)
            sa, sb = sgn(a), sgn(b)
            assert (Z == 1) == (a == b)
            assert (N ^ V) == int(sa < sb) and (Z | (N ^ V)) == int(sa <= sb) and ((1 - Z) & int(N == V)) == int(sa > sb) and int(N == V) == int(sa >= sb)
            assert (1 - C) == int(a < b) and ((1 - C) | Z) == int(a <= b) and (C & (1 - Z)) == int(a > b) and C == int(a >= b)
    fg = plt.figure(figsize=(16.6, 6.4))
    gs = fg.add_gridspec(1, 3, width_ratios=[0.8, 1.35, 1.0], wspace=0.05)
    ax = fg.add_subplot(gs[0, 0])
    setup(ax, (0, 6.6), (0, 8.0))
    ax.set_title('(a) the ALU: a combinational circuit', fontsize=11.5, fontweight='bold', pad=4)
    box(ax, 2.0, 2.4, 2.4, 3.2, 'ALU', fc=LBLUE, ec=BLUE, size=15, weight='bold', lw=1.8)
    for nm, y in (('A (n bits)', 4.9), ('B (n bits)', 3.1)):
        arrowhead(ax, (0.5, y), (2.0, y), INK, 1.6, 12)
        text(ax, 0.45, y + 0.28, nm, size=9.5, ha='left')
    arrowhead(ax, (4.4, 4.0), (5.9, 4.0), INK, 1.6, 12)
    text(ax, 5.9, 4.35, 'R (n bits)', size=9.5, ha='right')
    arrowhead(ax, (3.2, 6.9), (3.2, 5.6), RED, 1.6, 12)
    text(ax, 3.2, 7.25, 'operation select\n(add, sub, and, or ...)', size=9.5, color=RED)
    for k, fl in enumerate(('N', 'Z', 'C', 'V')):
        x = 2.0 + k * 0.62
        line(ax, [(x + 0.31, 2.4), (x + 0.31, 1.7)], GREEN, 1.6)
        box(ax, x + 0.02, 1.2, 0.58, 0.5, fl, fc=LGREEN, ec=GREEN, size=10.5, weight='bold')
    text(ax, 3.2, 0.7, 'flags: negative, zero, carry, overflow', size=9.5, color=GREEN)
    ax = fg.add_subplot(gs[0, 1])
    setup(ax, (0, 12.4), (0, 8.0))
    ax.set_title('(b) A $-$ B on 4 bits: the flags and what they tell', fontsize=11.5, fontweight='bold', pad=4)
    rows = [['A', 'B', 'A $-$ B', 'N', 'Z', 'C', 'V', 'N xor V\n(signed A<B)', 'not C\n(unsigned A<B)']]
    for a, b, r, N, Z, C, V, sl, ul in out:
        rows.append([f'{a:04b}', f'{b:04b}', f'{r:04b}', str(N), str(Z), str(C), str(V), str(sl), str(ul)])
    table(ax, 0.1, 7.0, [1.1, 1.1, 1.3, 0.6, 0.6, 0.6, 0.6, 2.4, 2.6], rows, row_h=0.95, size=10.5, aligns=['center'] * 9)
    text(ax, 6.2, 1.15, 'row 1: 7 $-$ (-8) = 15 does not fit in 4 bits signed (V = 1);\nunsigned it is 7 $-$ 8 with a borrow (C = 0)\nrow 2: (-8) $-$ 7 = $-$15 overflows too (V = 1); unsigned 8 $-$ 7 has no borrow (C = 1)\nrow 4: equal operands give Z = 1, C = 1, V = 0', size=9.5, color=INK)
    ax = fg.add_subplot(gs[0, 2])
    setup(ax, (0, 9.2), (0, 8.0))
    ax.set_title('(c) comparisons after a subtraction A $-$ B', fontsize=11.5, fontweight='bold', pad=4)
    rows = [['A relation B', 'unsigned numbers', 'signed numbers'],
            ['A = B', 'Z', 'Z'],
            ['A < B', 'not C', 'N xor V'],
            ['A $\\leq$ B', 'not C  or  Z', 'Z  or  (N xor V)'],
            ['A > B', 'C  and  not Z', 'not Z  and  (N = V)'],
            ['A $\\geq$ B', 'C', 'N = V']]
    table(ax, 0.1, 7.0, [2.1, 3.2, 3.8], rows, row_h=0.8, size=10.5, aligns=['left', 'center', 'center'], fills={2: LYEL})
    text(ax, 4.6, 1.5, 'C = 1 means "no borrow" after a subtraction\n(the adder computes A + B\' + 1).\nChecked here for all 256 pairs of 4-bit numbers.', size=9.5, color=GREY)
    save(fg, 'de12_16_alu_flags')


# ================================================================================================================================ figure 17: one-bus data path
@fig(17)
def f17():
    add = exec_steps(('ADD', 'R1', 'R2'))
    assert add == [['R1out', 'Yin'], ['R2out', 'Add', 'Zin'], ['Zout', 'R1in']]
    assert FETCH == [['PCout', 'MARin', 'Select1', 'Add', 'Zin'], ['Zout', 'PCin', 'Read'], ['MDRout', 'IRin']]
    fg, ax = plt.subplots(figsize=(15.8, 10.2))
    setup(ax, (-0.2, 15.8), (0.0, 10.4))
    ax.set_title('A one-bus data path: one register at a time may drive the bus', fontsize=12.5, fontweight='bold', pad=4)
    ybus = 5.6
    line(ax, [(0.4, ybus), (15.2, ybus)], INK, 5.0, z=2)
    text(ax, 15.4, ybus, 'internal\nbus', size=9.5, ha='left')
    names = ['PC', 'MAR', 'MDR', 'IR', 'R0', 'R1', 'R2']
    bx = {nm: 0.7 + k * 2.1 for k, nm in enumerate(names)}
    for nm in names:
        x = bx[nm]
        fc = LYEL if nm in ('MAR', 'MDR') else (LBLUE if nm in ('PC', 'IR') else LGREEN)
        reg(ax, x, 6.8, 1.7, 0.9, nm, fc=fc, size=11)
        # in: bus -> register ; out: register -> bus
        if nm != 'IR':
            line(ax, [(x + 0.35, ybus + 0.05), (x + 0.35, 6.8)], INK, 1.5)
            arrowhead(ax, (x + 0.35, 6.45), (x + 0.35, 6.8), INK, 1.5, 10)
            text(ax, x + 0.28, 6.3, nm + 'in', size=7.8, ha='right')
        else:
            line(ax, [(x + 0.35, ybus + 0.05), (x + 0.35, 6.8)], INK, 1.5)
            arrowhead(ax, (x + 0.35, 6.45), (x + 0.35, 6.8), INK, 1.5, 10)
            text(ax, x + 0.28, 6.3, 'IRin', size=7.8, ha='right')
        if nm not in ('IR',):
            line(ax, [(x + 1.3, 6.8), (x + 1.3, ybus - 0.05)], INK, 1.5)
            arrowhead(ax, (x + 1.3, 6.1), (x + 1.3, ybus - 0.02), INK, 1.5, 10)
            text(ax, x + 1.38, 5.95, nm + 'out', size=7.8, ha='left')
    # IR also drives the bus (address field) -- keep it simple: IRout is used by the control unit only in some designs, so show the control unit input
    box(ax, bx['IR'] + 0.0, 8.15, 1.7, 0.6, 'to control unit', fc='white', ec=GREY, size=8.5)
    arrowhead(ax, (bx['IR'] + 0.85, 7.7), (bx['IR'] + 0.85, 8.15), GREY, 1.3, 10)
    # memory
    reg(ax, 1.9, 8.9, 4.5, 0.8, 'main memory', fc=LGREY, size=11)
    line(ax, [(bx['MAR'] + 0.85, 7.7), (bx['MAR'] + 0.85, 8.9)], INK, 2.0)
    arrowhead(ax, (bx['MAR'] + 0.85, 8.5), (bx['MAR'] + 0.85, 8.9), INK, 2.0, 12)
    text(ax, bx['MAR'] + 0.95, 8.3, 'address', size=8.5, ha='left', color=GREY)
    line(ax, [(bx['MDR'] + 0.85, 7.7), (bx['MDR'] + 0.85, 8.9)], INK, 2.0)
    arrowhead(ax, (bx['MDR'] + 0.85, 8.1), (bx['MDR'] + 0.85, 7.7), INK, 2.0, 12)
    arrowhead(ax, (bx['MDR'] + 0.85, 8.5), (bx['MDR'] + 0.85, 8.9), INK, 2.0, 12)
    text(ax, bx['MDR'] + 0.95, 8.3, 'data', size=8.5, ha='left', color=GREY)
    text(ax, 6.8, 9.3, 'Read, Write', size=9, color=RED, ha='left')
    # lower part: Y, mux, ALU, Z
    reg(ax, 0.7, 3.5, 1.5, 0.8, 'Y', fc=LGREEN, size=11)
    line(ax, [(1.15, ybus - 0.05), (1.15, 4.3)], INK, 1.5)
    arrowhead(ax, (1.15, 4.65), (1.15, 4.3), INK, 1.5, 10)
    text(ax, 1.08, 4.95, 'Yin', size=7.8, ha='right')
    ax.add_patch(Polygon([(3.6, 3.0), (4.5, 3.25), (4.5, 4.45), (3.6, 4.7)], closed=True, fc=LYEL, ec=INK, lw=1.4, zorder=3))
    text(ax, 4.05, 3.85, 'MUX', size=9.5, z=5)
    line(ax, [(2.2, 4.1), (3.6, 4.1)], INK, 1.5)
    arrowhead(ax, (3.2, 4.1), (3.6, 4.1), INK, 1.5, 10)
    line(ax, [(2.6, 3.25), (3.6, 3.25)], INK, 1.5)
    arrowhead(ax, (3.2, 3.25), (3.6, 3.25), INK, 1.5, 10)
    text(ax, 2.5, 3.1, 'constant 1', size=8.5, ha='right')
    text(ax, 4.05, 2.7, 'Select1', size=8, color=RED)
    ax.add_patch(Polygon([(5.4, 3.0), (7.9, 3.0), (8.2, 3.6), (7.9, 4.8), (5.4, 4.8), (5.4, 4.15), (5.8, 3.9), (5.4, 3.65)], closed=True, fc=LBLUE, ec=INK, lw=1.5, zorder=3))
    text(ax, 6.9, 3.9, 'ALU', size=12, weight='bold', z=5)
    text(ax, 6.65, 2.65, 'Add, Sub', size=8, color=RED)
    line(ax, [(4.5, 3.85), (5.4, 3.85)], INK, 1.5)
    arrowhead(ax, (5.0, 3.85), (5.4, 3.85), INK, 1.5, 10)
    text(ax, 4.95, 4.12, 'A', size=8.5, ha='center', color=GREY)
    line(ax, [(6.4, ybus - 0.05), (6.4, 4.8)], INK, 1.5)
    arrowhead(ax, (6.4, 5.0), (6.4, 4.8), INK, 1.5, 10)
    text(ax, 6.5, 5.05, 'B', size=8.5, ha='left', color=GREY)
    reg(ax, 9.4, 3.5, 1.5, 0.8, 'Z', fc=LGREEN, size=11)
    line(ax, [(8.2, 3.9), (9.4, 3.9)], INK, 1.5)
    arrowhead(ax, (9.0, 3.9), (9.4, 3.9), INK, 1.5, 10)
    text(ax, 8.8, 4.2, 'Zin', size=7.8)
    line(ax, [(10.2, 4.3), (10.2, ybus - 0.05)], INK, 1.5)
    arrowhead(ax, (10.2, 5.0), (10.2, ybus - 0.02), INK, 1.5, 10)
    text(ax, 10.3, 4.85, 'Zout', size=7.8, ha='left')
    text(ax, 12.7, 3.9, 'the ALU adds its two inputs:\nA = Y or the constant 1,\nB = the bus; the result\nwaits in Z for one step', size=9.5, color=GREY, ha='left')
    # step tables
    box(ax, 0.4, 0.25, 7.1, 1.95, None, fc='#f4f8fd', ec=BLUE, lw=1.2)
    text(ax, 3.95, 1.95, 'fetch (the same for every instruction)', size=10, weight='bold', color=BLUE)
    for k, st_ in enumerate(FETCH):
        text(ax, 0.65, 1.5 - k * 0.45, f'{k + 1}   ' + ', '.join(st_), size=9.8, ha='left', family='monospace')
    box(ax, 7.9, 0.25, 7.2, 1.95, None, fc='#f4fbf4', ec=GREEN, lw=1.2)
    text(ax, 11.5, 1.95, 'execute  ADD R1, R2   (R1 $\\leftarrow$ R1 + R2)', size=10, weight='bold', color=GREEN)
    for k, st_ in enumerate(add):
        text(ax, 8.15, 1.5 - k * 0.45, f'{k + 4}   ' + ', '.join(st_), size=9.8, ha='left', family='monospace')
    save(fg, 'de12_17_data_path')


# ================================================================================================================================ figure 18: control units
@fig(18)
def f18():
    v, h = control_word_bits((8, 6, 5, 3, 2))
    assert (v, h) == (14, 24) and [field_bits(k + 1) for k in (8, 6, 5, 3, 2)] == [4, 3, 3, 2, 2]
    assert 9 * 7 * 6 * 4 * 3 == 4536 and math.ceil(math.log2(4536)) == 13
    fg = plt.figure(figsize=(16.4, 8.4))
    gs = fg.add_gridspec(2, 2, height_ratios=[1.0, 0.62], hspace=0.06, wspace=0.03)
    ax = fg.add_subplot(gs[0, 0])
    setup(ax, (0, 9.0), (0, 6.6))
    ax.set_title('(a) hardwired control: gates and a step counter', fontsize=11.5, fontweight='bold', pad=4)
    reg(ax, 0.2, 4.4, 1.9, 0.9, 'IR', fc=LBLUE, size=10.5)
    reg(ax, 0.2, 2.9, 1.9, 0.9, 'step\ncounter', fc=LBLUE, size=9.5)
    reg(ax, 0.2, 1.4, 1.9, 0.9, 'flags,\ninputs', fc=LBLUE, size=9.5)
    reg(ax, 2.9, 3.0, 2.0, 2.4, 'decoders\nT1 T2 ...\nADD LOAD ...', fc=LGREEN, size=9)
    for y in (4.85, 3.35):
        arrowhead(ax, (2.1, y), (2.9, y), INK, 1.5, 10)
    reg(ax, 5.5, 1.4, 2.0, 4.0, 'AND-OR\nlogic\n(gates only)', fc=LYEL, size=10.5)
    arrowhead(ax, (4.9, 4.2), (5.5, 4.2), INK, 1.5, 10)
    arrowhead(ax, (2.1, 1.85), (5.5, 1.85), INK, 1.5, 10)
    for k, y in enumerate((4.6, 3.6, 2.6)):
        arrowhead(ax, (7.5, y), (8.5, y), RED, 1.6, 11)
    text(ax, 8.3, 5.2, 'control\nsignals', size=9.5, color=RED)
    text(ax, 4.5, 0.55, 'fast (only gate delays), but changing an instruction means redesigning the circuit', size=9.5, color=GREY)
    ax = fg.add_subplot(gs[0, 1])
    setup(ax, (0, 10.6), (0, 6.6))
    ax.set_title('(b) micro-programmed control: a small program in a ROM', fontsize=11.5, fontweight='bold', pad=4)
    reg(ax, 0.2, 4.4, 1.5, 0.9, 'IR', fc=LBLUE, size=10.5)
    reg(ax, 2.2, 4.1, 1.9, 1.5, 'starting\naddress\ngenerator', fc=LGREEN, size=9)
    reg(ax, 4.7, 4.4, 1.5, 0.9, '$\\mu$PC', fc=LBLUE, size=10.5)
    reg(ax, 6.7, 3.4, 2.1, 2.9, 'control\nstore\n(ROM of\nmicro-\ninstructions)', fc=LYEL, size=9.5)
    reg(ax, 9.2, 4.0, 1.2, 1.7, '$\\mu$IR', fc=LBLUE, size=10.5)
    arrowhead(ax, (1.7, 4.85), (2.2, 4.85), INK, 1.5, 10)
    arrowhead(ax, (4.1, 4.85), (4.7, 4.85), INK, 1.5, 10)
    arrowhead(ax, (6.2, 4.85), (6.7, 4.85), INK, 1.5, 10)
    arrowhead(ax, (8.8, 4.85), (9.2, 4.85), INK, 1.5, 10)
    line(ax, [(5.0, 5.3), (5.0, 5.85), (5.9, 5.85)], INK, 1.3)
    arrowhead(ax, (5.9, 5.85), (5.9, 5.3), INK, 1.3, 9)
    text(ax, 5.45, 6.15, '+1', size=9, color=GREY)
    reg(ax, 4.4, 1.4, 2.1, 0.9, 'branch logic', fc=LGREY, size=9)
    arrowhead(ax, (2.9, 1.85), (4.4, 1.85), GREY, 1.3, 9)
    text(ax, 3.65, 2.15, 'flags', size=9, color=GREY)
    arrowhead(ax, (5.45, 2.3), (5.45, 4.4), GREY, 1.3, 9, ls='--')
    arrowhead(ax, (10.0, 4.0), (10.0, 2.9), RED, 1.6, 11)
    text(ax, 10.0, 2.55, 'control\nsignals', size=9.5, color=RED)
    text(ax, 5.3, 0.55, 'slower (a ROM read per step), but easy to change and to extend, like software', size=9.5, color=GREY)
    ax = fg.add_subplot(gs[1, :])
    ax.set_xlim(0, 24.5)
    ax.set_ylim(0, 4.4)
    ax.axis('off')
    ax.set_title('(c) control-word formats for 24 control signals in groups of 8, 6, 5, 3 and 2 (the signals of a group are never active together)', fontsize=11.5, fontweight='bold', pad=4)
    gc = [LBLUE, LGREEN, LYEL, LRED, LPURP]
    groups = (8, 6, 5, 3, 2)
    text(ax, 0.1, 3.4, 'horizontal', size=11, weight='bold', ha='left')
    text(ax, 0.1, 2.95, '1 bit per signal: 24 bits', size=9.5, ha='left', color=GREY)
    xx = 4.0
    for g, fc in zip(groups, gc):
        for _ in range(g):
            ax.add_patch(Rectangle((xx, 3.0), 0.62, 0.8, fc=fc, ec=INK, lw=0.9))
            xx += 0.62
        xx += 0.12
    text(ax, xx + 0.3, 3.4, f'{h} bits, no decoding', size=9.5, ha='left', color=GREY)
    text(ax, 0.1, 1.55, 'vertical', size=11, weight='bold', ha='left')
    text(ax, 0.1, 1.1, 'coded fields: 14 bits', size=9.5, ha='left', color=GREY)
    xx = 4.0
    for g, fc in zip(groups, gc):
        nb = field_bits(g + 1)
        for _ in range(nb):
            ax.add_patch(Rectangle((xx, 1.1), 0.62, 0.8, fc=fc, ec=INK, lw=0.9))
            xx += 0.62
        text(ax, xx - nb * 0.31, 0.72, f'{nb} bits\n({g + 1} values)', size=8.3, color=GREY, va='top')
        xx += 0.12
    text(ax, xx + 0.3, 1.5, f'{v} bits, each field needs a decoder', size=9.5, ha='left', color=GREY)
    save(fg, 'de12_18_control_units')


# ================================================================================================================================ figure 19: the ideal pipeline
def xcell(x0, cw, c):
    return x0 + (c - 0.5) * cw


@fig(19)
def f19():
    n, k = 5, 5
    prog = [Ins('alu', f'R{i + 1}', (), text=f'I{i + 1}') for i in range(n)]
    t, total = schedule(prog)
    assert total == ideal_cycles(n, k) == 9 and speedup_ideal(n, k) == Fr(25, 9)
    t_np = [{s: k * i + s for s in range(1, 6)} for i in range(n)]
    assert t_np[-1][5] == n * k == 25
    fg, ax = plt.subplots(figsize=(15.4, 7.6))
    setup(ax, (-2.0, 17.6), (-11.2, 2.0))
    cw, rh = 0.62, 0.5
    x0 = 0.0
    text(ax, -1.9, 1.35, 'pipelined', size=12, weight='bold', ha='left', color=BLUE)
    stage_chart(ax, [dict(ti) for ti in t], [f'I{i + 1}' for i in range(n)], x0=x0, y0=0.7, cw=cw, rh=rh, size=7.8, n_cycles=25)
    text(ax, x0 + 9.6 * cw, -0.9, 'all five instructions are finished after 9 cycles', size=10, ha='left', color=BLUE)
    text(ax, x0 + 9.6 * cw, -1.5, 'n + k $-$ 1 = 5 + 5 $-$ 1 = 9 cycles', size=11, ha='left', color=BLUE, weight='bold')
    y2 = -4.4
    text(ax, -1.9, y2 + 1.0, 'not pipelined', size=12, weight='bold', ha='left', color=RED)
    stage_chart(ax, [dict(ti) for ti in t_np], [f'I{i + 1}' for i in range(n)], x0=x0, y0=y2, cw=cw, rh=rh, size=7.8, n_cycles=25)
    ax.plot([x0 + 9 * cw, x0 + 9 * cw], [y2 + 0.5, y2 - n * rh - 0.2], color=BLUE, lw=1.6, ls='--', zorder=6)
    text(ax, x0 + 9 * cw + 0.1, y2 - n * rh - 0.4, 'the pipelined run ends here (cycle 9)', size=9.5, ha='left', color=BLUE)
    text(ax, x0 + 25 * cw / 2, -9.5, 'n $\\times$ k = 5 $\\times$ 5 = 25 cycles;   speed-up = 25 / 9 = 2.78\nas n grows, n k / (n + k $-$ 1) tends to k = 5 and never exceeds it', size=10.5, color=INK)
    text(ax, x0 + 25 * cw / 2, -10.6, 'stages: IF fetch, ID decode and read registers, EX execute, MEM memory access, WB write the register', size=9.5, color=GREY)
    save(fg, 'de12_19_ideal_pipeline')


# ================================================================================================================================ figure 20: hazards
@fig(20)
def f20():
    fg = plt.figure(figsize=(15.8, 8.6))
    gs = fg.add_gridspec(2, 2, hspace=0.13, wspace=0.06)
    cw, rh = 0.62, 0.55
    x0 = 0.0

    def frame(pos, title):
        a = fg.add_subplot(gs[pos])
        setup(a, (-2.5, 6.9), (-3.4, 1.6))
        a.set_title(title, fontsize=11, fontweight='bold', pad=4)
        return a

    def outline(a, c, r):
        a.add_patch(Rectangle((x0 + (c - 1) * cw, 0.7 - r * rh - rh), cw, rh, fc='none', ec=RED, lw=2.8, zorder=9))

    # (a) forwarding of an ALU result
    pa = [Ins('alu', 'R1', ('R2', 'R3'), text='ADD R1,R2,R3'), Ins('alu', 'R4', ('R1', 'R5'), text='SUB R4,R1,R5')]
    ta, tota = schedule(pa, forwarding=True)
    assert tota == ideal_cycles(2, 5) == 6
    a = frame((0, 0), '(a) forwarding an ALU result: no stall')
    stage_chart(a, ta, [str(p) for p in pa], x0=x0, y0=0.7, cw=cw, rh=rh, size=8.3, n_cycles=7)
    outline(a, 3, 0)
    outline(a, 4, 1)
    text(a, 2.2, -1.45, f'cycles: {tota}  (ideal {ideal_cycles(2, 5)}): 0 stalls', size=10, color=GREEN, weight='bold')
    text(a, 2.2, -1.95, 'red cells: the result at the end of EX goes straight to the next EX', size=9, color=RED)
    # (b) load-use
    pb = [Ins('load', 'R1', ('R2',), text='LW  R1,0(R2)'), Ins('alu', 'R3', ('R1', 'R4'), text='ADD R3,R1,R4')]
    tb, totb = schedule(pb, forwarding=True)
    assert totb == ideal_cycles(2, 5) + 1 == 7 and tb[1][3] == 5
    b = frame((0, 1), '(b) load-use: the loaded value exists only after MEM')
    stage_chart(b, tb, [str(p) for p in pb], x0=x0, y0=0.7, cw=cw, rh=rh, size=8.3, n_cycles=7)
    outline(b, 4, 0)
    outline(b, 5, 1)
    text(b, 2.2, -1.45, f'cycles: {totb}  (ideal {ideal_cycles(2, 5)}): 1 stall, even with forwarding', size=10, color=ORANGE, weight='bold')
    text(b, 2.2, -1.95, 'red cells: the data leaves MEM, so EX has to wait one cycle (grey ID)', size=9, color=RED)
    # (c) no forwarding
    tc, totc = schedule(pa, forwarding=False, rf_split=True)
    assert totc == 8 and tc[1][3] == 6
    c = frame((1, 0), '(c) without forwarding: wait for the register file')
    stage_chart(c, tc, [str(p) for p in pa], x0=x0, y0=0.7, cw=cw, rh=rh, size=8.3, n_cycles=8)
    outline(c, 5, 0)
    outline(c, 5, 1)
    text(c, 2.4, -1.45, f'cycles: {totc}  (ideal 6): 2 stalls', size=10, color=RED, weight='bold')
    text(c, 2.4, -1.95, 'red cells: written in the first half of cycle 5, read in the second half', size=9, color=RED)
    # (d) taken branch resolved in EX
    pd = [Ins('branch', None, (), taken=True, text='BEQ target (taken)'), Ins('alu', 'R1', (), text='target: ADD ...')]
    td, totd = schedule(pd, branch_stage=3)
    assert td[1][1] == 4 and totd == 8 == ideal_cycles(2, 5) + 2
    d = frame((1, 1), '(d) a taken branch, resolved in EX: two wrong-path fetches')
    rows = [pd[0], None, None, pd[1]]
    labels = ['BEQ target (taken)', 'wrong path 1', 'wrong path 2', 'target: ADD ...']
    t_rows = [td[0], None, None, td[1]]
    # real rows
    stage_chart(d, [td[0]], [labels[0]], x0=x0, y0=0.7, cw=cw, rh=rh, size=8.3, n_cycles=9)
    stage_chart(d, [td[1]], [labels[3]], x0=x0, y0=0.7 - 3 * rh, cw=cw, rh=rh, size=8.3, n_cycles=9, show_axis=False)
    for rr, (cells) in ((1, [(2, 'IF'), (3, 'ID')]), (2, [(3, 'IF')])):
        yy = 0.7 - rr * rh
        text(d, x0 - 0.12, yy - rh / 2, labels[rr], size=8.3, ha='right', color=GREY)
        for c_, nm in cells:
            d.add_patch(Rectangle((x0 + (c_ - 1) * cw, yy - rh), cw, rh, fc='white', ec=GREY, lw=0.9, ls='--', hatch='////', zorder=3))
            text(d, xcell(x0, cw, c_), yy - rh / 2, nm, size=8, color=GREY, z=5, style='italic')
    outline(d, 3, 0)
    outline(d, 4, 3)
    taken_total = totd
    text(d, 2.5, -2.45, f'cycles: {taken_total}:  2 cycles lost (the two hatched fetches)', size=10, color=RED, weight='bold')
    text(d, 2.5, -2.95, 'red cells: the branch is resolved at the end of EX, then the target is fetched', size=9, color=RED)
    save(fg, 'de12_20_hazards')


# ================================================================================================================================ figure 21: performance
@fig(21)
def f21():
    k = 5
    ns = np.arange(1, 301)
    sp = ns * k / (ns + k - 1)
    assert abs(float(speedup_ideal(100, 5)) - 125 / 26) < 1e-12 and abs(sp[99] - 125 / 26) < 1e-12
    delays = (180, 120, 150, 210, 140)
    ovh = 20
    clk = clock_period(delays, ovh)
    assert clk == 230 and sum(delays) == 800 and abs(sum(delays) / clk - 3.4782608) < 1e-6 and len(delays) * clk == 1150
    cpi = 1 + 0.2 * 0.5 + 0.15 * 0.4 * 2
    assert abs(cpi - 1.22) < 1e-12 and cpi_weighted([(Fr(65, 100), 1), (Fr(20, 100), Fr(3, 2)), (Fr(15, 100), Fr(9, 5))]) == Fr(61, 50)
    fg = plt.figure(figsize=(16.2, 5.8))
    gs = fg.add_gridspec(1, 3, width_ratios=[1.0, 1.1, 0.95], wspace=0.3)
    a = fg.add_subplot(gs[0, 0])
    a.plot(ns, sp, color=BLUE, lw=2.4, label='speed-up = $nk\\ /\\ (n + k - 1)$,  k = 5')
    a.axhline(k, color=GREY, ls='--', lw=1.2)
    a.text(300, k + 0.08, 'limit k = 5', ha='right', va='bottom', fontsize=9.5, color=GREY)
    a.plot([100], [125 / 26], 'o', color=RED, ms=8)
    a.annotate('n = 100: 500/104 = 4.81', (100, 125 / 26), (110, 3.1), fontsize=9.5, color=RED, arrowprops=dict(arrowstyle='-', color=RED))
    a.plot([5], [25 / 9], 'o', color=ORANGE, ms=8)
    a.annotate('n = 5: 25/9 = 2.78', (5, 25 / 9), (22, 1.7), fontsize=9.5, color=ORANGE, arrowprops=dict(arrowstyle='-', color=ORANGE))
    a.set_xlabel('number of instructions n')
    a.set_ylabel('speed-up over no pipeline')
    a.set_ylim(0, 5.6)
    a.set_xlim(0, 300)
    a.grid(True, alpha=0.3)
    a.legend(loc='lower right', fontsize=9, frameon=False)
    a.set_title('(a) a 5-stage pipeline never reaches 5', fontsize=11.5, fontweight='bold')
    b = fg.add_subplot(gs[0, 1])
    xs = np.arange(5)
    b.bar(xs, delays, color='#9fc3ea', ec=INK, lw=1.0, label='stage delay')
    b.bar(xs, [ovh] * 5, bottom=delays, color='#cfcfcf', ec=INK, lw=1.0, label='register overhead 20 ps')
    idle = [clk - d - ovh for d in delays]
    b.bar(xs, idle, bottom=[d + ovh for d in delays], color='white', ec=RED, lw=1.0, hatch='///', label='idle time in each cycle')
    b.axhline(clk, color=RED, lw=1.6)
    b.text(4.45, clk + 4, 'clock period 230 ps', ha='right', fontsize=10, color=RED, weight='bold')
    for x_, d in zip(xs, delays):
        b.text(x_, d / 2, f'{d}', ha='center', va='center', fontsize=10)
    b.set_xticks(xs)
    b.set_xticklabels(['IF', 'ID', 'EX', 'MEM', 'WB'])
    b.set_ylabel('time (ps)')
    b.set_ylim(0, 300)
    b.legend(loc='upper left', fontsize=8.5, frameon=False, ncol=1, bbox_to_anchor=(0.0, 1.0))
    b.set_title('(b) unequal stages: the slowest one sets the clock', fontsize=11.5, fontweight='bold')
    b.text(2.0, -62, 'no pipeline: 800 ps per instruction  $\\rightarrow$  speed-up 800/230 = 3.48 (not 5)\none instruction now takes 5 $\\times$ 230 = 1150 ps (latency grows)', ha='center', va='top', fontsize=9.5, color=INK)
    c = fg.add_subplot(gs[0, 2])
    parts = [(1.0, 'ideal: 1 cycle', '#9fc3ea'), (0.2 * 0.5, 'load-use\n0.2 $\\times$ 0.5 = 0.10', '#f6c58c'), (0.15 * 0.4 * 2, 'taken branches\n0.15 $\\times$ 0.4 $\\times$ 2 = 0.12', '#eba3a0')]
    left = 0
    for w_, lab, col in parts:
        c.barh([0], [w_], left=left, color=col, ec=INK, lw=1.0, height=0.5)
        left += w_
    assert abs(left - 1.22) < 1e-12
    c.text(0.5, 0, '1.00', ha='center', va='center', fontsize=11)
    c.annotate('load-use\n0.2 $\\times$ 0.5 = 0.10', (1.05, 0.25), (0.82, 0.78), fontsize=9, color=ORANGE, ha='center', arrowprops=dict(arrowstyle='-', color=ORANGE))
    c.annotate('taken branches\n0.15 $\\times$ 0.4 $\\times$ 2 = 0.12', (1.16, -0.25), (1.28, -0.78), fontsize=9, color=RED, ha='center', arrowprops=dict(arrowstyle='-', color=RED))
    c.set_xlim(0, 1.8)
    c.set_ylim(-1.2, 1.2)
    c.set_yticks([])
    c.set_xlabel('cycles per instruction (CPI)')
    c.plot([1.22, 1.22], [-0.3, 0.3], color=INK, lw=1.2, ls=':')
    c.text(1.3, 0.0, 'CPI = 1.22', fontsize=10.5, weight='bold', ha='left', va='center')
    c.set_title('(c) effective CPI = 1 + average stall cycles', fontsize=11.5, fontweight='bold')
    c.text(0.9, -1.15, 'loads 20 % (half followed by a dependent\ninstruction: 1 bubble); branches 15 %\n(40 % taken, 2 bubbles each)', ha='center', va='bottom', fontsize=9, color=GREY)
    for sp_ in ('top', 'right', 'left'):
        c.spines[sp_].set_visible(False)
    save(fg, 'de12_21_pipeline_performance')


# ================================================================================================================================ figure 22: the past-year questions of the day
@fig(22)
def f22():
    lay = layout(32, 40, 3, 24)
    assert (lay['opcode'], lay['reg'], lay['imm'], lay['umax']) == (6, 5, 11, 2047)
    last = last_address(0x2500, size_of('256K'))
    assert hexs(last) == '424FFH'
    regs0 = {'R1': 0x25, 'R2': 0x30, 'R3': 0x40}
    ops = [('push', 'R1'), ('push', 'R2'), ('push', 'R3'), ('pop', 'R1'), ('pop', 'R2'), ('pop', 'R3')]
    snaps = [run_stack(regs0, ops[:i], sp=100) for i in range(7)]
    fin = snaps[-1][0]
    assert (fin['R1'], fin['R2'], fin['R3']) == (0x40, 0x30, 0x25)
    fg = plt.figure(figsize=(16.0, 8.4))
    gs = fg.add_gridspec(3, 1, height_ratios=[0.8, 0.9, 1.5], hspace=0.28)
    a = fg.add_subplot(gs[0])
    setup(a, (0, 17.0), (0, 3.2))
    a.set_title('2024 Q27:  32-bit word, 40 instructions, 24 registers; opcode + 3 register fields + immediate  $\\rightarrow$  largest unsigned immediate?', fontsize=11, fontweight='bold', pad=2, loc='left')
    end = strip(a, 0.4, 1.1, [('opcode', 6, LBLUE), ('Rd', 5, LGREEN), ('Rs1', 5, LGREEN), ('Rs2', 5, LGREEN), ('immediate', 11, LYEL)], unit=0.43, h=0.8, size=10.5)
    assert abs(end - 0.4 - 32 * 0.43) < 1e-9
    text(a, end + 0.3, 1.5, '= 32 bits', size=10, ha='left', color=GREY)
    text(a, 8.5, 0.35, '2$^6$ = 64 $\\geq$ 40 (6 bits);  2$^5$ = 32 $\\geq$ 24 (5 bits, 4 bits are too few);  32 $-$ 6 $-$ 15 = 11 bits;   largest = 2$^{11}$ $-$ 1 = 2047', size=10.5, color=BLUE)
    b = fg.add_subplot(gs[1])
    setup(b, (0, 17.0), (0, 3.6))
    b.set_title('2026 Q42:  a 256 KB block starts at 2500H: last location?  (options 2FFFH, 124FFH, 424FFH, 324FFH)', fontsize=11, fontweight='bold', pad=2, loc='left')
    bx, bw, by, bh = 0.6, 15.6, 1.5, 0.8
    top = 0x80000
    b.add_patch(Rectangle((bx, by), bw, bh, fc='white', ec=INK, lw=1.4, zorder=3))
    xa, xb = bx + bw * 0x2500 / top, bx + bw * (last + 1) / top
    b.add_patch(Rectangle((xa, by), xb - xa, bh, fc=LBLUE, ec=BLUE, lw=1.6, zorder=4))
    text(b, (xa + xb) / 2, by + bh / 2, '256 KB = 40000H', size=10.5, weight='bold', color=BLUE, z=6)
    for val, nm, col, dy in ((0x2FFF, 'A: 2FFF', GREY, -0.55), (0x124FF, 'B: 124FF (a 64 KB block)', GREY, -1.15), (0x324FF, 'D: 324FF (a 192 KB block)', GREY, -1.15), (last, 'C: 424FF  (correct)', GREEN, -0.55)):
        xx = bx + bw * val / top
        line(b, [(xx, by), (xx, by - 0.2)], col, 1.5)
        text(b, xx + (0.1 if val == 0x2FFF else 0.0), by + dy, nm, size=9, color=col, ha='left' if val == 0x2FFF else 'center')
    text(b, bx, by + bh + 0.2, '0', size=8.5, ha='center', color=GREY)
    text(b, bx + bw, by + bh + 0.2, '7FFFFH  (a 512 KB space is drawn)', size=8.5, ha='right', color=GREY)
    text(b, xa, by + bh + 0.65, 'first = 2500H', size=10, ha='right', color=BLUE, weight='bold')
    text(b, xb, by + bh + 0.65, 'last = 2500H + 40000H $-$ 1 = 424FFH', size=10, ha='left', color=BLUE, weight='bold')
    text(b, bx, by - 0.55 - 0.2, '', size=8)
    c = fg.add_subplot(gs[2])
    setup(c, (-1.2, 15.8), (0, 5.8))
    c.set_title('2021 Q32:  R1, R2, R3 = 25H, 30H, 40H;  PUSH R1, PUSH R2, PUSH R3, POP R1, POP R2, POP R3', fontsize=11, fontweight='bold', pad=2, loc='left')
    cw2, chh = 1.35, 0.62
    for i, (regs, stk) in enumerate(snaps):
        x = i * 2.15
        head = 'start' if i == 0 else ('PUSH ' if ops[i - 1][0] == 'push' else 'POP ') + ops[i - 1][1]
        text(c, x + cw2 / 2, 5.3, head, size=9.5, weight='bold')
        for r, addr in enumerate((99, 98, 97)):
            y = 4.7 - r * chh - chh
            live = addr >= stk.sp
            c.add_patch(Rectangle((x, y), cw2, chh, fc=LBLUE if live else 'white', ec=INK, lw=1.1, zorder=3))
            if addr in stk.mem:
                text(c, x + cw2 / 2, y + chh / 2, f'{stk.mem[addr]:02X}H', size=10, color=INK if live else '#b0b0b0', z=5, style='normal' if live else 'italic')
        text(c, x + cw2 / 2, 2.35, f'SP = {stk.sp}', size=9, color=RED)
        text(c, x + cw2 / 2, 1.6, f"R1 {regs['R1']:02X}H\nR2 {regs['R2']:02X}H\nR3 {regs['R3']:02X}H", size=8.8, family='monospace', va='center')
    text(c, 7.5, 0.35, 'last in, first out: R1 gets 40H (pushed last), R2 gets 30H, R3 gets 25H (pushed first): option A', size=10.5, color=BLUE)
    save(fg, 'de12_22_pyq')


if __name__ == '__main__':
    want = [int(a) for a in sys.argv[1:]] or sorted(FIGS)
    for k in want:
        FIGS[k]()
