"""Regenerates every Day 11 figure in ../figures (prefix de11_).   Needs: matplotlib numpy pillow, and pdftoppm (poppler) for the two past-paper crops.
Usage:  python3 make_figures_de11.py            (all figures)      python3 make_figures_de11.py 3 7      (only figures 3 and 7)
Every number, level and waveform that is drawn comes from de11_lib.py (the converter models that verify_de11.py uses), and each figure function asserts
the numbers it prints.  Figures 17 and 18 crop the two past-year questions out of ../../../02_Previous_Year_Papers.
"""
import math
import os
import subprocess
import sys
import tempfile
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
from de11_lib import (Frx, step, dac_ideal, adc_floor, adc_flash, priority_encode, adc_counter, adc_sar, adc_dual_slope, weighted_dac,   # noqa: E402
                      r2r_voltage_mode, r2r_current_mode, dac_levels, dnl_inl, sqnr_midrise_sine, db)
from fsm_draw import (INK, BLUE, RED, GREEN, ORANGE, PURPLE, GREY, LBLUE, LRED, LGREEN, LYEL, LGREY, LPURP,   # noqa: E402
                      text, line, arrowhead, setup, box, table)
from conv_draw import (ground, dot, zigzag, res, opamp, switch2, nmos_h, cap, bit_switch, spst, node_label)   # noqa: E402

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


def bits_of(code, n):
    return [(code >> i) & 1 for i in range(n - 1, -1, -1)]


def block_row(ax, items, x0, y, w, h, gap, size=10, fc=LGREY):
    """a row of boxes joined by arrows; items = [(label, fc), ...]; returns the list of centres"""
    cs = []
    for k, (lab, col) in enumerate(items):
        x = x0 + k * (w + gap)
        box(ax, x, y - h / 2, w, h, lab, fc=col, size=size, lw=1.5)
        cs.append((x + w / 2, y))
        if k:
            arrowhead(ax, (x - gap + 0.02, y), (x - 0.02, y), INK, 1.6, 12)
    return cs


# ====================================================================================== 1. the data-conversion chain
@fig(1)
def fig_chain():
    fig_, ax = plt.subplots(figsize=(13.2, 5.2))
    setup(ax, (-0.3, 15.7), (-1.2, 6.0), 'The data-conversion chain: what each block does and what it costs')
    items = [('Anti-alias\nlow-pass filter', LBLUE), ('Sample\nand hold', LYEL), ('ADC', LGREEN), ('Digital\nprocessing', LGREY), ('DAC', LGREEN), ('Reconstruction\nlow-pass filter', LBLUE)]
    cs = block_row(ax, items, 0.2, 4.0, 2.05, 1.2, 0.55, size=10.2)
    notes = ['removes everything above\nf_s / 2, or it folds back\ninto the band (aliasing)',
             'freezes V_in while the\nconverter works: needs\nacquisition time and a\nlow-leakage capacitor',
             'n bits per sample:\nthe step is one LSB, the\nerror is +-1/2 LSB;\nSNR = 6.02 n + 1.76 dB',
             'works on the\nn-bit words',
             'n bits in, one of 2^n\nanalogue levels out\n(a staircase)',
             'smooths the staircase\nback into a signal']
    for (cx, cy), nt in zip(cs, notes):
        text(ax, cx, 2.45, nt, size=8.6, color=INK, va='center', linespacing=1.3)
    # the three operations
    for k, (name, col, desc) in enumerate((('1  sample', ORANGE, 'one value every T_s = 1 / f_s'), ('2  quantise', PURPLE, 'round to one of 2^n levels: error up to 1/2 LSB'),
                                           ('3  encode', GREEN, 'write the level number in n bits: rate n f_s'))):
        x = 0.2 + k * 5.2
        box(ax, x, -0.75, 5.0, 1.15, None, fc='white', ec=col, lw=1.6)
        text(ax, x + 0.15, -0.02, name, size=10.5, color=col, weight='bold', ha='left')
        text(ax, x + 0.15, -0.47, desc, size=8.6, ha='left')
    text(ax, 8.0, 5.35, 'the ADC does 2 and 3; the sample-and-hold does 1', size=9.5, color=GREY, style='italic')
    save(fig_, 'de11_01_chain')


# ====================================================================================== 2. the two step conventions
@fig(2)
def fig_conventions():
    fig_, (a, b) = plt.subplots(1, 2, figsize=(12.6, 4.8), gridspec_kw={'width_ratios': [1.15, 1]})
    n = 3
    codes = list(range(2 ** n))
    vA = [float(dac_ideal(c, n, 8, 'A')) for c in codes]
    vB = [float(dac_ideal(c, n, 8, 'B')) for c in codes]
    a.step(codes, vA, where='mid', color=RED, lw=2.2, label='A:  step = V_FS / (2^n - 1)   (all-ones = V_FS = 8 V)')
    a.step(codes, vB, where='mid', color=BLUE, lw=2.2, label='B:  step = V_R / 2^n   (reference V_R = 8 V)')
    a.plot(codes, vA, 'o', color=RED, ms=6)
    a.plot(codes, vB, 's', color=BLUE, ms=6)
    a.annotate('', xy=(7, vA[7]), xytext=(7, vB[7]), arrowprops=dict(arrowstyle='<->', color=INK, lw=1.4))
    a.text(6.3, 7.75, 'at the top the two differ by\none B step (8 V against 7 V)', ha='right', va='center', fontsize=8.6)
    a.annotate('', xy=(6.38, 7.62), xytext=(6.9, 7.2), arrowprops=dict(arrowstyle='-', color=GREY, lw=0.8))
    a.set_xlabel('input code D')
    a.set_ylabel('output (V)')
    a.set_title('A 3-bit DAC under the two conventions (same V = 8 V)', fontsize=11, fontweight='bold')
    a.legend(loc='lower right', fontsize=8.8, frameon=False)
    a.set_xticks(codes)
    a.set_xticklabels([format(c, '03b') for c in codes], fontsize=8.5)
    a.grid(True, alpha=0.25)
    ns = list(range(3, 13))
    ratio = [100 * (float(step(1, k, 'A') / step(1, k, 'B')) - 1) for k in ns]
    assert abs(ratio[0] - 100 / 7) < 1e-9 and abs(ratio[5] - 100 / 255) < 1e-9
    b.bar(ns, ratio, color=ORANGE, width=0.7)
    for k, r in zip(ns, ratio):
        b.text(k, r + 0.25, f'{r:.2f}' if r < 1 else f'{r:.1f}', ha='center', fontsize=8.2)
    b.set_xlabel('number of bits n')
    b.set_ylabel('(A step / B step - 1), per cent')
    b.set_title('How far apart the two conventions are: 100 / (2^n - 1) %', fontsize=11, fontweight='bold')
    b.set_xticks(ns)
    b.grid(True, axis='y', alpha=0.25)
    fig_.tight_layout()
    save(fig_, 'de11_02_conventions')


# ====================================================================================== 3. the quantiser: transfer characteristic and error
@fig(3)
def fig_quantiser():
    fig_, (a, b) = plt.subplots(1, 2, figsize=(12.6, 4.8))
    n, vr = 3, 8.0
    d = vr / 2 ** n
    x = np.linspace(0, vr - 1e-9, 4001)
    code_floor = np.floor(x / d)
    a.step(x, code_floor, where='post', color=BLUE, lw=2.2, label='truncating: code = floor(V / step)')
    code_round = np.minimum(np.floor(x / d + 0.5), 2 ** n - 1)
    a.step(x, code_round, where='post', color=RED, lw=2.0, ls='--', label='rounding: code = round(V / step)')
    a.plot([0, vr], [0, 2 ** n], color=GREY, lw=1.2, ls=':')
    a.set_xlabel('analogue input V (V),   step = 1 V')
    a.set_ylabel('output code')
    a.set_title('3-bit ADC: 8 codes, 8 steps of the input range', fontsize=11, fontweight='bold')
    a.set_xticks(range(0, 9))
    a.set_yticks(range(0, 8))
    a.legend(loc='upper left', fontsize=8.8, frameon=False)
    a.grid(True, alpha=0.25)
    err_t = x - code_floor * d
    mask = x <= 7.5 * d                                   # above 7.5 steps a rounding converter with 8 codes overloads (the code stays 7)
    err_r = (x - code_round * d)[mask]
    xr = x[mask]
    assert abs(err_t.max() - d) < 1e-2 and err_t.min() >= -1e-12
    assert abs(err_r.max() - d / 2) < 1e-2 and abs(err_r.min() + d / 2) < 1e-2
    p_noise = float(np.mean(err_r[: len(err_r) - 1] ** 2))
    et = (err_t / d).copy()
    et[np.where(np.abs(np.diff(et, prepend=et[0])) > 0.5)[0]] = np.nan
    er = (err_r / d).copy()
    er[np.where(np.abs(np.diff(er, prepend=er[0])) > 0.5)[0]] = np.nan
    b.plot(x, et, color=BLUE, lw=2, label='truncating: 0 to +1 LSB  (mean 1/2 LSB)')
    b.plot(xr, er, color=RED, lw=2, ls='--', label='rounding: -1/2 to +1/2 LSB  (up to 7.5 V)')
    b.set_ylim(-0.7, 1.75)
    b.axhline(0, color=INK, lw=0.8)
    b.axvspan(7.5, 8.0, color=LRED, alpha=0.6)
    b.text(7.75, -0.45, 'overload\nof the\nrounding\nADC', ha='center', fontsize=7.8, color=RED)
    b.set_xlabel('analogue input V (V)')
    b.set_ylabel('error = input - level   (in LSB)')
    b.set_title('Quantisation error: a sawtooth, power = LSB^2 / 12', fontsize=11, fontweight='bold')
    b.set_xticks(range(0, 9))
    b.legend(loc='upper left', fontsize=8.8, frameon=False)
    b.grid(True, alpha=0.25)
    assert abs(p_noise / d ** 2 - 1 / 12) < 2e-3, p_noise / d ** 2
    b.text(7.4, 1.42, f'measured mean-square error\n(rounding): {p_noise / d ** 2:.4f} LSB^2\n1 / 12 = {1 / 12:.4f}', ha='right', va='center', fontsize=8.4, bbox=dict(fc=LYEL, ec='#bbb', lw=0.8))
    fig_.tight_layout()
    save(fig_, 'de11_03_quantiser')


# ====================================================================================== 4. the weighted-resistor DAC
@fig(5)
def fig_weighted():
    fig_, ax = plt.subplots(figsize=(13.0, 7.6))
    setup(ax, (-0.6, 13.4), (-3.3, 8.3), 'Weighted-resistor DAC (4 bits): one resistor per bit, R, 2R, 4R, 8R')
    xs = [1.8, 3.6, 5.4, 7.2]
    labels = ['R', '2R', '4R', '8R']
    names = ['$b_3$ (MSB)', '$b_2$', '$b_1$', '$b_0$ (LSB)']
    ytop, ysw, ybus = 7.0, 4.3, 2.4
    line(ax, [(0.9, ytop), (7.8, ytop)], INK, 2.0)
    text(ax, 0.75, ytop, '$V_{Ref}$', size=11, ha='right')
    for x, lab, nm in zip(xs, labels, names):
        dot(ax, x, ytop)
        res(ax, (x, ytop), (x, 5.0), lab, side=1, off=0.42, size=10.5)
        line(ax, [(x, 5.0), (x, ysw)], INK, 1.6)
        c = spst(ax, x, ysw, closed=(nm.startswith('$b_3') or nm.startswith('$b_1')), label=None)
        text(ax, x + 0.5, ysw - 0.35, nm, size=9.5, ha='left')
        line(ax, [c, (x, ybus)], INK, 1.6)
        dot(ax, x, ybus)
    line(ax, [(xs[0], ybus), (9.1, ybus)], INK, 2.0)
    dot(ax, 9.1, ybus)
    op = opamp(ax, 9.4, 1.95, 1.9, 1.8)
    line(ax, [(9.1, ybus), op['minus']], INK, 1.8)
    line(ax, [op['plus'], (8.7, op['plus'][1])], INK, 1.8)
    ground(ax, 8.7, op['plus'][1], 0.55)
    line(ax, [(9.1, ybus), (9.1, 5.3)], INK, 1.8)
    res(ax, (9.1, 5.3), (12.0, 5.3), '$R_f$', side=-1, off=0.4, size=11)
    line(ax, [(12.0, 5.3), (12.0, op['out'][1])], INK, 1.8)
    line(ax, [op['out'], (12.0, op['out'][1]), (12.6, op['out'][1])], INK, 1.8)
    dot(ax, 12.0, op['out'][1])
    ax.add_patch(Circle((12.7, op['out'][1]), 0.1, fc='white', ec=INK, lw=1.6, zorder=6))
    text(ax, 12.95, op['out'][1] + 0.05, '$V_o$', size=12, ha='left')
    text(ax, 5.4, 1.85, 'the bus is the summing node: a virtual ground (0 V)', size=8.8, ha='center', color=GREY)
    text(ax, 0.9, 7.55, 'a closed switch connects its resistor to the summing node:  b = 1   (drawn: the code 1010)', size=9.0, color=GREY, style='italic', ha='left')
    # the working
    text(ax, 0.0, 0.85, 'Current of bit i:  $I_i = b_i V_{Ref} / R_i$     summing node at 0 V,   so   $V_o = -R_f \\sum I_i$', size=11, ha='left')
    text(ax, 0.0, 0.1, '$V_o = -V_{Ref}\\,(R_f / R)\\,(b_3 + b_2/2 + b_1/4 + b_0/8) = -V_{Ref}\\,(R_f / R)\\,D\\,/\\,2^{\\,n-1}$     one step = $V_{Ref}\\,R_f / (R\\,2^{\\,n-1})$',
         size=11, ha='left')
    # the table: R = 10 k, Rf = 5 k, V_Ref = 5 V
    rows = [['code', '0001', '0010', '0100', '1000', '1011', '1111']]
    vals = []
    for c in (1, 2, 4, 8, 11, 15):
        v = weighted_dac(bits_of(c, 4), 5, 5, 10)
        vals.append(v)
    assert vals == [Fr(-5, 16), Fr(-5, 8), Fr(-5, 4), Fr(-5, 2), Fr(-55, 16), Fr(-75, 16)], vals
    rows.append(['D'] + [str(c) for c in (1, 2, 4, 8, 11, 15)])
    rows.append(['$V_o$ (V)'] + [f'{float(v):.4f}' for v in vals])
    text(ax, 0.0, -0.75, 'Example: R = 10 k, $R_f$ = 5 k, $V_{Ref}$ = 5 V, 4 bits: step = 5 x 0.5 / 8 = 0.3125 V', size=10.5, ha='left', weight='bold')
    table(ax, 0.0, -1.1, [1.5, 1.35, 1.35, 1.35, 1.35, 1.35, 1.35], rows, row_h=0.62, size=10, aligns=['left'] + ['center'] * 6, fills={0: LGREY})
    save(fig_, 'de11_05_weighted')


# ====================================================================================== 5. the R-2R ladder, voltage mode
@fig(6)
def fig_r2r_voltage():
    fig_, ax = plt.subplots(figsize=(13.2, 7.6))
    setup(ax, (-0.8, 14.0), (-3.3, 8.3), 'R-2R ladder, voltage mode (4 bits)')
    xs = [2.0, 4.8, 7.6, 10.4]                 # nodes of b3 (MSB, output) .. b0 (LSB)
    names = ['$b_3$', '$b_2$', '$b_1$', '$b_0$']
    ybus, ylegtop, ylegbot = 5.0, 5.0, 2.7
    line(ax, [(0.2, ybus), (xs[0], ybus)], INK, 2.0)
    ax.add_patch(Circle((0.1, ybus), 0.1, fc='white', ec=INK, lw=1.6, zorder=6))
    text(ax, -0.1, ybus + 0.05, '$V_{out}$', size=12, ha='right')
    for k in range(3):
        res(ax, (xs[k], ybus), (xs[k + 1], ybus), 'R', side=-1, off=0.38, size=10.5)
    for k, (x, nm) in enumerate(zip(xs, names)):
        dot(ax, x, ybus)
        res(ax, (x, ybus), (x, ylegbot), '2R', side=-1, off=0.42, size=10.5)
        bit_switch(ax, x, ylegbot - 0.35, nm)
        text(ax, x, ylegbot - 1.05, '$V_{Ref}$ if 1,\n0 V if 0', size=8.4, color=GREY)
    # termination
    line(ax, [(xs[3], ybus), (12.2, ybus)], INK, 2.0)
    res(ax, (12.2, ybus), (12.2, 2.9), '2R', side=-1, off=0.42, size=10.5)
    line(ax, [(12.2, 2.9), (12.2, 2.5)], INK, 1.6)
    ground(ax, 12.2, 2.5, 0.6)
    text(ax, 12.2, 1.75, 'termination', size=8.6, color=GREY)
    dot(ax, 12.2, ybus)
    # what each node sees to the right
    for k, x in enumerate(xs):
        arrowhead(ax, (x + 0.15, ybus + 0.9), (x + 1.3, ybus + 0.9), BLUE, 1.6, 11)
        text(ax, x + 0.75, ybus + 1.22, 'R', size=11, color=BLUE, weight='bold')
    for k in range(3):
        arrowhead(ax, (xs[k] + 1.6, ybus + 1.85), (xs[k + 1] + 0.05, ybus + 1.85), RED, 1.6, 11)
        text(ax, (xs[k] + xs[k + 1]) / 2 + 0.8, ybus + 2.17, '2R', size=11, color=RED, weight='bold')
    text(ax, 12.9, 6.9, 'looking to the right\nof a node (with its own\n2R leg): R', size=8.8, color=BLUE, ha='center')
    text(ax, 12.9, 7.8, 'looking to the right\nafter the next R: 2R', size=8.8, color=RED, ha='center')
    # the result
    text(ax, 0.0, 0.7, 'Every node sees R to its right, so the voltage halves at each step; by superposition bit k alone gives  $V_{Ref}\\,2^{k}/2^{n}$  at the output (Thevenin source behind R):',
         size=10.5, ha='left')
    text(ax, 0.0, 0.0, '$V_{out} = V_{Ref}\\,(b_3/2 + b_2/4 + b_1/8 + b_0/16) = V_{Ref}\\,D/2^{n}$,     output resistance $R$  (a load $R_L$ gives  $V_{out} R_L/(R + R_L)$)', size=10.5, ha='left')
    rows = [['code', '0000', '0001', '0100', '1000', '1011', '1111']]
    vo = [r2r_voltage_mode(bits_of(c, 4), 10, 1)[-1] for c in (0, 1, 4, 8, 11, 15)]
    assert vo == [Fr(0), Fr(5, 8), Fr(5, 2), Fr(5), Fr(55, 8), Fr(75, 8)], vo
    rows.append(['$V_{out}$ (V),  $V_{Ref}$ = 10 V'] + [f'{float(v):.4f}' for v in vo])
    vl = r2r_voltage_mode(bits_of(8, 4), 10, 1, rload=Fr(1))[-1]
    assert vl == Fr(5, 2)
    table(ax, 0.0, -0.55, [3.6, 1.35, 1.35, 1.35, 1.35, 1.35, 1.35], rows, row_h=0.62, size=10, aligns=['left'] + ['center'] * 6, fills={0: LGREY})
    text(ax, 0.0, -2.35, 'With a load $R_L$ = R the code 1000 gives 2.5 V instead of 5 V: follow the ladder with a buffer amplifier, or use the current-mode ladder.',
         size=9.6, ha='left', color=GREY)
    save(fig_, 'de11_06_r2r_voltage')


# ====================================================================================== 6. the R-2R ladder, current mode (inverting)
@fig(7)
def fig_r2r_current():
    fig_, ax = plt.subplots(figsize=(13.4, 7.8))
    setup(ax, (-0.8, 18.6), (-3.4, 7.6), 'R-2R ladder, current mode (4 bits): every leg ends at 0 V, so the currents are fixed and only their steering changes')
    xs = [2.2, 5.0, 7.8, 10.6]
    names = ['$b_3$', '$b_2$', '$b_1$', '$b_0$']
    ybus, ysw = 5.6, 2.55
    line(ax, [(0.2, ybus), (xs[0], ybus)], INK, 2.0)
    text(ax, 0.1, ybus + 0.05, '$V_{Ref}$', size=12, ha='right')
    for k in range(3):
        res(ax, (xs[k], ybus), (xs[k + 1], ybus), 'R', side=-1, off=0.38, size=10.5)
    volts = ['$V_{Ref}$', '$V_{Ref}/2$', '$V_{Ref}/4$', '$V_{Ref}/8$']
    cur = ['$V_{Ref}/2R$', '$V_{Ref}/4R$', '$V_{Ref}/8R$', '$V_{Ref}/16R$']
    ybot_bus, ygnd = 0.3, 1.2
    for k, (x, nm) in enumerate(zip(xs, names)):
        dot(ax, x, ybus)
        text(ax, x, ybus + 0.5, volts[k], size=9.6, color=BLUE)
        res(ax, (x, ybus), (x, ysw + 0.5), '2R', side=-1, off=0.42, size=10.5)
        ax.add_patch(Rectangle((x - 0.5, ysw), 1.0, 0.5, fc=LYEL, ec=INK, lw=1.4, zorder=4))
        text(ax, x, ysw + 0.25, nm, size=10)
        text(ax, x + 0.62, 4.15, cur[k], size=9, color=RED, ha='left')
        arrowhead(ax, (x + 0.35, 4.55), (x + 0.35, 3.75), RED, 1.4, 9)
        # steering: left to ground, right to the summing bus
        line(ax, [(x - 0.27, ysw), (x - 0.27, ygnd)], INK, 1.6)
        ground(ax, x - 0.27, ygnd, 0.45)
        line(ax, [(x + 0.27, ysw), (x + 0.27, ybot_bus)], INK, 1.6)
        dot(ax, x + 0.27, ybot_bus)
        text(ax, x - 0.5, ysw - 0.3, '0', size=8.6, color=GREY)
        text(ax, x + 0.52, ysw - 0.3, '1', size=8.6, color=GREY)
    # termination
    line(ax, [(xs[3], ybus), (12.9, ybus)], INK, 2.0)
    dot(ax, 12.9, ybus)
    res(ax, (12.9, ybus), (12.9, 3.2), '2R', side=-1, off=0.42, size=10.5)
    line(ax, [(12.9, 3.2), (12.9, 2.9)], INK, 1.6)
    ground(ax, 12.9, 2.9, 0.6)
    text(ax, 13.55, 3.6, '$V_{Ref}/16R$', size=9, color=RED, ha='left')
    text(ax, 13.55, 4.1, '(termination)', size=8.4, color=GREY, ha='left')
    # op-amp: summing bus to the minus input, R_f from the output back to it
    xo = 13.6
    op = opamp(ax, xo, ybot_bus - 0.45, 2.0, 1.8)
    line(ax, [(xs[0] + 0.27, ybot_bus), op['minus']], INK, 2.0)
    text(ax, 6.2, -0.25, 'summing bus = virtual ground (0 V): only the legs with b = 1 feed the op-amp', size=9.2, color=GREY)
    xf = 13.1
    dot(ax, xf, ybot_bus)
    line(ax, [(xf, ybot_bus), (xf, 1.75)], INK, 1.8)
    res(ax, (xf, 1.75), (17.0, 1.75), '$R_f$', side=1, off=0.4, size=11)
    line(ax, [(17.0, 1.75), (17.0, op['out'][1]), op['out']], INK, 1.8)
    dot(ax, 17.0, op['out'][1])
    line(ax, [(17.0, op['out'][1]), (17.6, op['out'][1])], INK, 1.8)
    ax.add_patch(Circle((17.7, op['out'][1]), 0.1, fc='white', ec=INK, lw=1.6, zorder=6))
    text(ax, 17.95, op['out'][1] + 0.05, '$V_o$', size=12, ha='left')
    line(ax, [op['plus'], (xo - 0.5, op['plus'][1])], INK, 1.8)
    ground(ax, xo - 0.5, op['plus'][1], 0.5)
    # the working and the example
    text(ax, 0.0, -1.55, 'The legs carry  $V_{Ref}/2R,\\ V_{Ref}/4R, ...$  whichever way the switches are set, so the current drawn from $V_{Ref}$ is always  $V_{Ref}/R$.', size=10.2, ha='left')
    text(ax, 0.0, -2.2, 'Into the summing node:  $I = V_{Ref}\\,D/(R\\,2^{n})$,   so   $V_o = -R_f\\,I = -(R_f/R)\\,V_{Ref}\\,D/2^{n}$.', size=10.2, ha='left')
    text(ax, 0.0, -2.85, 'Example: R = 5 k, $R_f$ = 15 k, $V_{Ref}$ = 2 V, code 0101:  $I$ = 0.125 mA,  $V_o$ = -1.875 V;  the current from $V_{Ref}$ is 0.4 mA for every code.', size=10.2, ha='left')
    V, legs, term, iout, itot = r2r_current_mode(bits_of(5, 4), 2, 5)
    assert iout == Fr(1, 8) and -Fr(15) * iout == Fr(-15, 8) and itot == Fr(2, 5), (iout, itot)
    assert [legs[k] for k in (3, 2, 1, 0)] == [Fr(1, 5), Fr(1, 10), Fr(1, 20), Fr(1, 40)] and term == Fr(1, 40)
    save(fig_, 'de11_07_r2r_current')


# ====================================================================================== 7. DAC errors: monotonicity and the MSB tolerance
@fig(8)
def fig_dac_errors():
    fig_, (a, b, c) = plt.subplots(1, 3, figsize=(15.4, 4.9), gridspec_kw={'width_ratios': [1.25, 1.0, 1.0]})
    codes = list(range(16))
    cases = [(Fr(0), GREY, 'ideal (MSB weight 8)'), (Fr(3, 2), BLUE, 'MSB too heavy: weight 9.5'), (Fr(-3, 2), RED, 'MSB too light: weight 6.5')]
    for e, col, lab in cases:
        lv = [float(v) for v in dac_levels([Fr(1), Fr(2), Fr(4), 8 + e])]
        a.step(codes, lv, where='mid', color=col, lw=2.0, label=lab)
        a.plot(codes, lv, 'o', color=col, ms=4.5)
    lv_bad = dac_levels([Fr(1), Fr(2), Fr(4), Fr(13, 2)])
    assert lv_bad[7] > lv_bad[8], 'the light-MSB DAC must go down at the major carry'
    a.annotate('output goes DOWN\nat 0111 to 1000', xy=(7.5, 6.75), xytext=(1.2, 12.0), fontsize=8.8, color=RED, arrowprops=dict(arrowstyle='->', color=RED, lw=1.3))
    a.set_xlabel('input code D')
    a.set_ylabel('output (units of the nominal LSB)')
    a.set_title('4-bit weighted DAC with an error in the MSB', fontsize=11, fontweight='bold')
    a.set_xticks(codes)
    a.set_xticklabels([format(k, '04b') for k in codes], rotation=90, fontsize=7.6)
    a.legend(loc='lower right', fontsize=8.4, frameon=False)
    a.grid(True, alpha=0.25)
    es = [Fr(k, 4) for k in range(-12, 13)]
    carry = [float(1 + e) for e in es]                       # the step at the major carry 0111 -> 1000, in nominal LSB
    for e in es:
        lv = dac_levels([Fr(1), Fr(2), Fr(4), 8 + e])
        assert (lv[8] - lv[7]) == 1 + e
    b.plot([float(e) for e in es], carry, color=PURPLE, lw=2.2)
    b.axhline(0, color=INK, lw=0.9)
    b.fill_between([float(e) for e in es], carry, 0, where=[v < 0 for v in carry], color=LRED, alpha=0.8)
    b.axvline(-1, color=RED, ls='--', lw=1.4)
    b.text(-1.1, 1.6, 'e = -1:\nstep = 0\n(a code is\nmissing)', ha='right', fontsize=8.6, color=RED)
    b.text(-2.95, -0.3, 'e < -1:\nnegative\nstep', ha='left', va='top', fontsize=8.6, color=RED)
    b.text(0.4, 0.4, 'monotonic for\ne > -1 LSB', fontsize=9, color=GREEN, ha='left')
    b.set_xlabel('MSB weight error  e  (nominal LSB)')
    b.set_ylabel('step at the major carry  = 1 + e  (LSB)')
    b.set_title('The step at 0111 to 1000 is 1 + e', fontsize=11, fontweight='bold')
    b.grid(True, alpha=0.25)
    ns = list(range(6, 17))
    tol = [100.0 / 2 ** n for n in ns]
    for n, t in zip(ns, tol):
        eps = Fr(1, 2 ** n - 1)
        w = [Fr(2 ** i) for i in range(n - 1)] + [Fr(2 ** (n - 1)) / (1 + eps)]
        if n <= 12:
            lv = dac_levels(w)
            assert max(abs(lv[k] - k) for k in range(2 ** n)) == Fr(1, 2)
    c.bar(ns, tol, color=ORANGE, width=0.7)
    c.set_yscale('log')
    for n, t in zip(ns, tol):
        c.text(n, t * 1.18, f'{t:.3g}', ha='center', fontsize=7.6, rotation=90, va='bottom')
    c.set_ylim(1e-3, 6)
    c.set_xlabel('number of bits n')
    c.set_ylabel('MSB resistor tolerance (%) for an error of 1/2 LSB')
    c.set_title('How well the MSB branch must match: 100 / 2^n %', fontsize=11, fontweight='bold')
    c.set_xticks(ns)
    c.grid(True, axis='y', alpha=0.25)
    fig_.tight_layout()
    save(fig_, 'de11_08_dac_errors')


# ====================================================================================== 8. the sample-and-hold circuit and its waveforms
def simulate_sh(t_end=100.0, dt=0.01, tau=1.0, period=20.0, window=6.0, droop=0.004):
    """MOSFET switch + capacitor: while the gate is high the capacitor charges towards the input through R_on (time constant tau); while it is low the
    capacitor only loses charge slowly (droop, in volts per unit time).  Units: tau = 1.  Returns t, v_in, v_gate, v_out."""
    t = np.arange(0.0, t_end, dt)
    vin = 0.65 * np.sin(2 * np.pi * t / 47.0) + 0.1 * np.sin(2 * np.pi * t / 13.0)
    gate = ((t % period) < window).astype(float)
    vo = np.zeros_like(t)
    v = 0.0
    for k in range(1, len(t)):
        if gate[k]:
            v += (vin[k] - v) * (1 - math.exp(-dt / tau))
        else:
            v -= droop * dt
        vo[k] = v
    return t, vin, gate, vo


@fig(9)
def fig_sample_hold():
    fig_ = plt.figure(figsize=(14.2, 5.6))
    gs = fig_.add_gridspec(1, 2, width_ratios=[0.9, 1.3], wspace=0.16)
    ax = fig_.add_subplot(gs[0])
    setup(ax, (-0.3, 7.5), (-0.2, 8.1), 'The circuit: switch + capacitor')
    pins = nmos_h(ax, 3.1, 3.6, 'n', gate_label='$V_G$', body_label='substrate', size=10)
    line(ax, [(0.6, 3.6), pins['L']], INK, 2.0)
    ax.add_patch(Circle((0.5, 3.6), 0.1, fc='white', ec=INK, lw=1.6, zorder=6))
    text(ax, 0.25, 3.95, '$V_I$', size=12, ha='right')
    line(ax, [pins['R'], (5.2, 3.6)], INK, 2.0)
    dot(ax, 5.2, 3.6)
    line(ax, [(5.2, 3.6), (6.3, 3.6)], INK, 2.0)
    ax.add_patch(Circle((6.4, 3.6), 0.1, fc='white', ec=INK, lw=1.6, zorder=6))
    text(ax, 6.4, 4.0, '$V_o$', size=12, ha='center')
    cap(ax, 5.2, 3.6, h=1.8, w=0.8, label='C', size=11)
    ground(ax, 5.2, 1.8, 0.7)
    # the gate drive: a pulse source
    ax.add_patch(Circle((3.1, 6.1), 0.45, fc='white', ec=INK, lw=1.6, zorder=5))
    line(ax, [(2.85, 5.95), (2.85, 6.25), (3.05, 6.25), (3.05, 5.95), (3.3, 5.95)], INK, 1.5)
    line(ax, [(3.1, 5.65), (3.1, pins['G'][1])], INK, 1.8)
    line(ax, [(3.1, 6.55), (3.1, 6.95), (2.1, 6.95), (2.1, 6.75)], INK, 1.5)
    ground(ax, 2.1, 6.75, 0.5)
    text(ax, 3.8, 6.3, '$V_G$ high: switch on', size=9, ha='left', color=GREEN)
    text(ax, 3.8, 5.9, '$V_G$ low: switch off', size=9, ha='left', color=RED)
    text(ax, 3.1, 1.95, 'tied to the most negative\nvoltage of the circuit', size=8.6, color=GREY)
    text(ax, 0.2, 0.5, 'on:  $V_o$ follows $V_I$ with time constant $\\tau = R_{on} C$\noff: C holds its charge (and leaks a little: droop)', size=9.4, ha='left')
    bx = fig_.add_subplot(gs[1])
    t, vin, gate, vo = simulate_sh()
    bx.plot(t, vin, color=GREY, lw=1.4, label='input $V_I(t)$')
    bx.plot(t, vo, color=BLUE, lw=2.2, label='output $V_o(t)$')
    bx.fill_between(t, -1.45, -1.45 + 0.35 * gate, step='pre', color=ORANGE, alpha=0.9)
    bx.text(0.3, -1.38, '$V_G$', fontsize=9.5, color='white', fontweight='bold', va='center')
    # the three marked events of the third cycle: 1 acquisition, 2 the switch opens (the sample), 3 hold
    t1 = 46.0
    k_end = int(t1 / 0.01) - 1
    held = vo[k_end]
    # after 6 time constants the settling error is negligible; what is left is the tracking lag of the RC network behind a MOVING input: about tau x dV_I/dt
    assert abs(held - vin[k_end]) <= 0.135 + 0.01, (held, vin[k_end])
    for tx, lab in ((42.0, '1'), (46.2, '2'), (54.0, '3')):
        yv = vo[int(tx / 0.01)]
        bx.plot([tx], [yv], 'o', color=INK, ms=13, mfc='white', zorder=6)
        bx.text(tx, yv, lab, ha='center', va='center', fontsize=8.8, fontweight='bold', zorder=7)
    bx.text(1.5, 1.38, '1  acquisition: $V_o$ settles onto $V_I$      2  the switch opens: this value is the sample      3  hold: flat, with a small droop',
            fontsize=8.8, ha='left', va='center', bbox=dict(fc=LYEL, ec='#bbb', lw=0.8))
    bx.set_xlim(0, 100)
    bx.set_ylim(-1.6, 1.55)
    bx.set_xlabel('time (units of $\\tau$ = $R_{on}$ C)')
    bx.set_ylabel('voltage (normalised)')
    bx.set_title('Waveforms: the capacitor must settle within the sampling window', fontsize=11, fontweight='bold')
    bx.legend(loc='upper right', bbox_to_anchor=(1.0, 0.9), fontsize=8.8, frameon=False)
    bx.grid(True, alpha=0.25)
    # check the settling claim of the simulation: after a window of 6 tau the error is below e^-6 of the step (about 0.25 per cent)
    assert math.exp(-6.0) < 0.0025 + 1e-12
    save(fig_, 'de11_09_sample_hold')


# ====================================================================================== 9. settling error against time
@fig(10)
def fig_settling():
    fig_, ax = plt.subplots(figsize=(8.8, 5.0))
    tt = np.linspace(0, 13, 600)
    ax.semilogy(tt, np.exp(-tt), color=BLUE, lw=2.4, label='error left after t:  $e^{-t/\\tau}$  (fraction of the step)')
    cols = {8: GREEN, 10: ORANGE, 12: RED}
    for N, col in cols.items():
        t_n = N * math.log(2)
        assert abs(math.exp(-t_n) - 2.0 ** -N) < 1e-15
        ax.plot([0, t_n], [2.0 ** -N] * 2, color=col, lw=1.0, ls='--')
        ax.plot([t_n], [2.0 ** -N], 'o', color=col, ms=7)
        ax.text(t_n + 0.12, 2.0 ** -N * 1.3, f'{N} bits: $t = {N}\\ln 2\\,\\tau = {t_n:.2f}\\,\\tau$', fontsize=9, color=col)
        t_h = (N + 1) * math.log(2)
        ax.plot([t_h], [2.0 ** -(N + 1)], 's', color=col, ms=6, mfc='white')
    ax.plot([], [], 's', color=GREY, mfc='white', label='half-LSB accuracy: one more bit,  $t = (N+1)\\ln 2\\,\\tau$')
    ax.plot([], [], 'o', color=GREY, label='error equal to 1 LSB of an N-bit converter:  $2^{-N}$')
    ax.set_xlim(0, 13)
    ax.set_ylim(1e-6, 1.5)
    ax.set_xlabel('t / $\\tau$   (time in units of the time constant $R_{on} C$)')
    ax.set_ylabel('remaining error / full-scale step')
    ax.set_title('Acquisition time: each extra bit costs  $\\tau \\ln 2$ = 0.69 $\\tau$', fontsize=11, fontweight='bold')
    ax.legend(loc='upper right', fontsize=8.6, frameon=False)
    ax.grid(True, which='major', alpha=0.3)
    fig_.tight_layout()
    save(fig_, 'de11_10_settling')


# ====================================================================================== 10. the gate levels of a MOSFET sampling switch
@fig(11)
def fig_switch_levels():
    fig_, ax = plt.subplots(figsize=(13.2, 6.6))
    setup(ax, (-24.5, 25.5), (-8.2, 8.6), 'Gate levels for a MOSFET sampling switch: it must conduct for EVERY input when sampling and for NONE when holding')

    def row(y, title, sub, vmax, left, right):
        """left / right = (boundary, kind, label) with kind 'on' (green, sample) or 'off' (red, hold); the zone is drawn from the end of the axis to the boundary"""
        text(ax, -24.2, y + 2.25, title, size=11, ha='left', weight='bold')
        text(ax, -24.2, y + 1.55, sub, size=9.2, ha='left', color=GREY)
        line(ax, [(-23, y), (23, y)], INK, 1.6)
        for v in range(-20, 21, 10):
            line(ax, [(v, y - 0.12), (v, y + 0.12)], INK, 1.2)
            text(ax, v, y - 0.55, f'{v} V', size=8.6, color=GREY)
        ax.add_patch(Rectangle((-vmax, y + 0.2), 2 * vmax, 0.62, fc=LBLUE, ec=BLUE, lw=1.0, zorder=2))
        text(ax, vmax + 0.6, y + 0.51, f'<-  the input V_I can be anywhere in  -{vmax} V .. +{vmax} V', size=8.6, color=BLUE, ha='left')
        for (bnd, kind, lab, x0, x1) in (left + (-23, left[0]), right + (right[0], 23)):
            fc, ec = (LGREEN, GREEN) if kind == 'on' else (LRED, RED)
            ax.add_patch(Rectangle((x0, y - 2.7), x1 - x0, 1.4, fc=fc, ec=ec, lw=1.2, zorder=2))
            text(ax, (x0 + x1) / 2, y - 2.0, lab, size=9, color=ec)
        text(ax, (left[0] + right[0]) / 2, y - 2.0, 'in between:\non for some V_I,\noff for others', size=7.8, color=GREY)

    vt, vmax = 3, 10
    sample_min, hold_max = vmax + vt, -vmax + vt
    assert (sample_min, hold_max) == (13, -7)                 # confirmed by the brute-force search in verify_de11.py
    row(4.2, 'n-channel, V_T = +3 V, inputs within +-10 V   (2020 Q36)',
        'source = the LOWER terminal;  on when  V_G - V_source >= V_T.   Sample: worst case V_source = +10 V (V_G >= 13).   Hold: worst case V_source = -10 V (V_G <= -7).',
        vmax, (hold_max, 'off', 'V_G <= -7 V:  HOLD\n(off for every V_I)'), (sample_min, 'on', 'V_G >= 13 V:  SAMPLE\n(on for every V_I)'))
    vtp, vmp = -1.5, 4
    sample_max_p, hold_min_p = -vmp + vtp, vmp + vtp
    assert (sample_max_p, hold_min_p) == (-5.5, 2.5)
    row(-3.2, 'p-channel, V_T = -1.5 V, inputs within +-4 V   (the same idea, mirrored)',
        'source = the HIGHER terminal;  on when  V_source - V_G >= |V_T|.   Sample: worst case V_source = -4 V (V_G <= -5.5).   Hold: worst case V_source = +4 V (V_G >= 2.5).',
        vmp, (sample_max_p, 'on', 'V_G <= -5.5 V:  SAMPLE\n(on for every V_I)'), (hold_min_p, 'off', 'V_G >= 2.5 V:  HOLD\n(off for every V_I)'))
    save(fig_, 'de11_11_switch_levels')


def comparator(ax, x, y, w=1.1, h=0.9, label=None, size=9):
    """a right-pointing triangle with the inputs on the left: '+' on top, '-' below; returns the pins"""
    ax.add_patch(Polygon([(x, y + h / 2), (x, y - h / 2), (x + w, y)], closed=True, fc='white', ec=INK, lw=1.6, zorder=4))
    text(ax, x + 0.17, y + h * 0.22, '+', size=size, weight='bold')
    text(ax, x + 0.17, y - h * 0.22, '\u2212', size=size, weight='bold')
    if label:
        text(ax, x + w * 0.5, y, label, size=size - 1)
    return {'plus': (x, y + h * 0.22), 'minus': (x, y - h * 0.22), 'out': (x + w, y)}


def and_gate(ax, x, y, w=0.8, h=0.8):
    """a simple AND symbol pointing right (flat left side, round right side); returns the pins"""
    th = np.linspace(-math.pi / 2, math.pi / 2, 30)
    xs = [x, x + w / 2] + list(x + w / 2 + (w / 2) * np.cos(th)) + [x + w / 2, x]
    ys = [y + h / 2, y + h / 2] + list(y + (h / 2) * np.sin(th)) + [y - h / 2, y - h / 2]
    ax.add_patch(Polygon(list(zip(xs, ys)), closed=True, fc='white', ec=INK, lw=1.6, zorder=4))
    return {'in1': (x, y + h * 0.22), 'in2': (x, y - h * 0.22), 'out': (x + w, y)}


# ====================================================================================== 11. the counter (ramp) ADC
@fig(12)
def fig_counter():
    fig_ = plt.figure(figsize=(14.4, 5.6))
    gs = fig_.add_gridspec(1, 2, width_ratios=[1.2, 1.0], wspace=0.14)
    ax = fig_.add_subplot(gs[0])
    setup(ax, (-0.4, 12.4), (-0.4, 7.6), 'Counter ADC: count up until the DAC level reaches the input')
    box(ax, 0.0, 3.35, 1.3, 0.9, 'clock', fc=LGREY, size=10)
    g = and_gate(ax, 2.2, 4.0, 0.9, 0.9)               # in1 (upper) at y = 4.2, in2 (lower) at y = 3.8
    arrowhead(ax, (1.3, g['in2'][1]), g['in2'], INK, 1.5, 10)
    box(ax, 3.8, 3.4, 2.1, 1.2, 'n-bit\nup counter', fc=LBLUE, size=10)
    arrowhead(ax, g['out'], (3.8, 4.0), INK, 1.5, 10)
    box(ax, 6.5, 3.4, 1.9, 1.2, 'n-bit\nDAC', fc=LGREEN, size=10)
    arrowhead(ax, (5.9, 4.0), (6.5, 4.0), INK, 1.5, 10)
    cmp_ = comparator(ax, 9.4, 4.0, 1.2, 1.0, size=10)
    line(ax, [(8.4, 4.0), (8.9, 4.0), (8.9, cmp_['minus'][1]), cmp_['minus']], INK, 1.5)
    arrowhead(ax, (8.9, cmp_['minus'][1]), cmp_['minus'], INK, 1.5, 10)
    line(ax, [(8.3, 5.0), (8.9, 5.0), (8.9, cmp_['plus'][1])], INK, 1.5)
    arrowhead(ax, (8.9, cmp_['plus'][1]), cmp_['plus'], INK, 1.5, 10)
    text(ax, 8.2, 5.0, '$V_a$', size=11, ha='right')
    # feedback: the comparator output enables the AND gate while V_DAC < V_a (enters the upper input, from the left)
    line(ax, [cmp_['out'], (11.7, 4.0), (11.7, 6.3), (1.75, 6.3), (1.75, g['in1'][1])], INK, 1.5)
    arrowhead(ax, (1.75, g['in1'][1]), g['in1'], INK, 1.5, 10)
    text(ax, 6.7, 6.6, 'comparator output: 1 while $V_{DAC} < V_a$ (counting goes on), 0 once it is reached (counting stops)', size=8.8, color=GREEN)
    box(ax, 3.8, 1.3, 2.1, 0.9, 'latch / output', fc=LYEL, size=10)
    arrowhead(ax, (4.85, 3.4), (4.85, 2.2), INK, 1.5, 10)
    text(ax, 5.05, 2.8, 'n bits', size=8.8, ha='left')
    arrowhead(ax, (5.9, 1.75), (6.8, 1.75), INK, 1.5, 10)
    text(ax, 6.95, 1.95, 'digital code', size=9.4, ha='left')
    text(ax, 6.95, 1.5, '(read when the comparator\noutput falls)', size=8.6, ha='left', va='top', color=GREY)
    ax2 = fig_.add_subplot(gs[1])
    n, vr = 4, 16
    cases = [('6.3', BLUE), ('12.6', RED)]
    res_ = {}
    for sva, col in cases:
        va = Frx(sva)
        code, clocks = adc_counter(va, n, vr, 'B')
        res_[sva] = (code, clocks)
        ts = list(range(0, clocks + 1))
        ax2.step(ts, [float(dac_ideal(min(k, 15), n, vr, 'B')) for k in ts], where='post', color=col, lw=2.0)
        ax2.plot(ts, [float(dac_ideal(min(k, 15), n, vr, 'B')) for k in ts], 'o', color=col, ms=4)
        ax2.axhline(float(va), color=col, ls='--', lw=1.2)
        ax2.text(0.25, float(va) + 0.35, f'$V_a$ = {sva} V', color=col, fontsize=9.2)
        ax2.annotate(f'stops at count {code}: {clocks} clock periods\nerror = +{float(dac_ideal(code, n, vr, "B") - va):.1f} V', xy=(clocks, float(dac_ideal(code, n, vr, 'B'))),
                     xytext=(clocks - (6.3 if sva == '12.6' else 5.9), float(dac_ideal(code, n, vr, 'B')) + (1.9 if sva == '12.6' else 2.5)), fontsize=8.6, color=col,
                     arrowprops=dict(arrowstyle='->', color=col, lw=1.1))
    assert res_['6.3'] == (7, 7) and res_['12.6'] == (13, 13)
    ax2.set_xlabel('clock periods')
    ax2.set_ylabel('DAC output (V)')
    ax2.set_title('Twice the input needs about twice the time\n(4 bits, $V_R$ = 16 V, step = 1 V)', fontsize=10.6, fontweight='bold')
    ax2.set_xlim(-0.3, 14.5)
    ax2.set_ylim(-0.3, 16)
    ax2.grid(True, alpha=0.25)
    save(fig_, 'de11_12_counter')


# ====================================================================================== 12. the successive-approximation ADC
@fig(13)
def fig_sar():
    fig_ = plt.figure(figsize=(14.6, 6.4))
    gs = fig_.add_gridspec(2, 2, width_ratios=[1.05, 1.0], wspace=0.14, hspace=0.45)
    ax = fig_.add_subplot(gs[:, 0])
    setup(ax, (-0.4, 11.8), (-0.4, 8.6), 'SAR ADC: a binary search driven by one comparator')
    box(ax, 0.0, 5.6, 1.4, 0.9, '$V_a$\n(held)', fc=LYEL, size=10)
    cmp_ = comparator(ax, 3.2, 6.05, 1.3, 1.1, size=10)
    line(ax, [(1.4, 6.05), (2.3, 6.05), (2.3, cmp_['plus'][1])], INK, 1.5)
    arrowhead(ax, (2.3, cmp_['plus'][1]), cmp_['plus'], INK, 1.5, 10)
    box(ax, 5.8, 5.55, 2.6, 1.0, 'SAR register\n(n bits)', fc=LBLUE, size=10)
    arrowhead(ax, cmp_['out'], (5.8, 6.05), INK, 1.5, 10)
    text(ax, 5.15, 6.4, 'keep /\nreject', size=8.2, color=GREEN, va='bottom')
    box(ax, 5.8, 3.1, 2.6, 1.0, 'n-bit DAC', fc=LGREEN, size=10)
    arrowhead(ax, (7.1, 5.55), (7.1, 4.1), INK, 1.5, 10)
    text(ax, 7.25, 4.85, 'trial code', size=8.6, ha='left')
    line(ax, [(5.8, 3.6), (2.6, 3.6), (2.6, cmp_['minus'][1])], INK, 1.5)
    arrowhead(ax, (2.6, cmp_['minus'][1]), cmp_['minus'], INK, 1.5, 10)
    text(ax, 3.6, 3.85, '$V_{DAC}$', size=9.6)
    box(ax, 9.5, 7.0, 1.7, 0.8, 'clock', fc=LGREY, size=10)
    line(ax, [(10.35, 7.0), (10.35, 6.3), (8.4, 6.3)], INK, 1.5)
    arrowhead(ax, (8.9, 6.3), (8.4, 6.3), INK, 1.5, 10)
    box(ax, 9.5, 4.2, 1.9, 0.9, 'digital\noutput', fc=LYEL, size=10)
    line(ax, [(8.4, 5.8), (8.95, 5.8), (8.95, 4.65)], INK, 1.5)
    arrowhead(ax, (8.95, 4.65), (9.5, 4.65), INK, 1.5, 10)
    text(ax, 0.1, 1.55, 'Each clock period tests one bit, MSB first:\n set the bit, compare $V_{DAC}$ with $V_a$,\n keep the bit if $V_{DAC} \\leq V_a$, otherwise clear it.\n n bits need n clock periods, whatever $V_a$ is.\n\n The input must be held: a sample-and-hold\n (or a charge-redistribution input) is needed.', size=9.4, ha='left', va='center')
    for k, (conv, label, rowk) in enumerate((('A', 'step = $V_{FS}/(2^n-1)$ = 5/15 V   (Gate-O-Pedia p. 5.80)', 0), ('B', 'step = $V_R/2^n$ = 5/16 V', 1))):
        a2 = fig_.add_subplot(gs[rowk, 1])
        code, trials = adc_sar(Frx('3.5'), 4, 5, conv)
        lv = [float(l) for _t, l, _k in trials]
        for i, (t_, l_, keep) in enumerate(trials, start=1):
            a2.plot([i], [float(l_)], 'o' if keep else 'X', color=GREEN if keep else RED, ms=9)
            a2.text(i, float(l_) + (-0.3 if keep else 0.2), format(t_, '04b'), ha='center', va='top' if keep else 'bottom', fontsize=8.6)
        a2.plot(range(1, 5), lv, color=GREY, lw=1.0, ls=':')
        a2.axhline(3.5, color=BLUE, lw=1.6)
        a2.text(5.85, 3.55, '$V_a$ = 3.5 V', color=BLUE, fontsize=9, va='bottom', ha='right')
        a2.set_xlim(0.5, 5.9)
        a2.set_ylim(1.9, 4.7)
        a2.set_xticks([1, 2, 3, 4])
        a2.set_xticklabels(['clock 1', 'clock 2', 'clock 3', 'clock 4'])
        a2.set_ylabel('trial level (V)')
        a2.set_title(f'{label}:  result {format(code, "04b")}', fontsize=9.8, fontweight='bold')
        a2.grid(True, alpha=0.25)
        if rowk == 0:
            a2.plot([], [], 'o', color=GREEN, label='bit kept ($V_{DAC} \\leq V_a$)')
            a2.plot([], [], 'X', color=RED, label='bit cleared')
            a2.legend(loc='lower right', fontsize=8.4, frameon=False)
    assert adc_sar(Frx('3.5'), 4, 5, 'A')[0] == 0b1010 and adc_sar(Frx('3.5'), 4, 5, 'B')[0] == 0b1011
    save(fig_, 'de11_13_sar')


# ====================================================================================== 13. the flash ADC
@fig(14)
def fig_flash():
    fig_ = plt.figure(figsize=(14.4, 7.2))
    gs = fig_.add_gridspec(1, 2, width_ratios=[1.0, 0.95], wspace=0.06)
    ax = fig_.add_subplot(gs[0])
    setup(ax, (-1.2, 10.4), (-1.9, 11.5), 'Flash ADC (3 bits): 8 resistors, 7 comparators, one encoder')
    n, vref, va = 3, 4, Frx('2.3')
    therm, code = adc_flash(va, n, vref)
    assert therm == [1, 1, 1, 1, 0, 0, 0] and code == 4
    ytop, ybot = 9.0, 1.0
    xl = 0.6
    line(ax, [(xl, ytop + 0.5), (xl, ytop)], INK, 1.8)
    text(ax, xl + 0.1, ytop + 0.85, '$V_{ref}$ = 4 V', size=10, ha='left')
    for k in range(8):
        res(ax, (xl, ytop - k), (xl, ytop - k - 1), 'R', side=1, off=0.4, size=9.4)
    line(ax, [(xl, ybot), (xl, ybot - 0.3)], INK, 1.8)
    ground(ax, xl, ybot - 0.3, 0.6)
    xbus = 2.9
    line(ax, [(xbus, ybot + 0.55), (xbus, ytop - 0.55)], BLUE, 2.0)
    text(ax, xbus, ytop - 0.1, '$V_a$', size=11, color=BLUE)
    xc = 3.9
    for k in range(1, 8):
        ytap = ybot + k
        line(ax, [(xl, ytap), (1.5, ytap)], INK, 1.3)
        dot(ax, xl, ytap)
        cp = comparator(ax, xc, ytap, 0.95, 0.72, size=7.8)
        on = therm[k - 1]
        line(ax, [(1.5, ytap), (xc - 0.5, ytap), (xc - 0.5, cp['minus'][1]), cp['minus']], INK, 1.2)
        line(ax, [(xbus, cp['plus'][1]), cp['plus']], BLUE, 1.2)
        dot(ax, xbus, cp['plus'][1], 0.05, BLUE)
        text(ax, 1.55, ytap + 0.16, f'{k * 0.5:.1f} V', size=7.4, color=GREY, ha='left')
        ax.add_patch(Circle((5.45, ytap), 0.16, fc=GREEN if on else 'white', ec=INK if on else GREY, lw=1.3, zorder=5))
        line(ax, [cp['out'], (5.29, ytap)], INK, 1.2)
        line(ax, [(5.61, ytap), (7.1, ytap)], INK, 1.2)
        text(ax, 5.8, ytap + 0.2, f'$C_{k}$ = {on}', size=8.4, ha='left', va='bottom', color=GREEN if on else GREY)
    box(ax, 7.1, 1.4, 1.5, 7.2, 'priority\nencoder\n(7 to 3)', fc=LBLUE, size=9.6)
    for j, bit in enumerate(format(code, '03b')):
        yb = 5.8 - j * 1.0
        line(ax, [(8.6, yb), (9.3, yb)], INK, 1.5)
        text(ax, 9.45, yb, f'$D_{2 - j}$ = {bit}', size=10, ha='left')
    text(ax, -1.0, -0.65, 'comparator k is on (1) when $V_a \\geq k V_{ref}/8$;', size=9, ha='left', color=GREY)
    text(ax, -1.0, -1.3, 'the encoder gives the number of the highest comparator that is on', size=9, ha='left', color=GREY)
    # the table of codes and the bubble
    bx = fig_.add_subplot(gs[1])
    setup(bx, (0, 10.0), (-1.9, 11.5), 'All eight outputs')
    rows = [['$V_a$ range (V)', 'C1 ... C7', 'code']]
    for c in range(8):
        lo = c * 0.5
        th, cd = adc_flash(Frx(str(lo + 0.25)), n, vref)
        assert cd == c
        rows.append([f'{lo:.1f} to {lo + 0.5:.1f}', ' '.join(str(t) for t in th), format(cd, '03b')])
    table(bx, 0.0, 10.0, [3.2, 3.6, 1.8], rows, row_h=0.62, size=9.6, aligns=['center', 'center', 'center'], fills={0: LGREY, 5: LGREEN})
    # a bubble example (a comparator out of order)
    bub = [1, 1, 1, 0, 1, 0, 0]
    pe = priority_encode(bub)
    assert pe == 5 and sum(bub) == 4
    text(bx, 0.0, 3.6, 'A bubble:  one comparator out of step (offset, noise)', size=10.2, ha='left', weight='bold')
    text(bx, 0.0, 2.9, f'C1 ... C7 = {" ".join(str(t) for t in bub)}', size=9.4, ha='left')
    text(bx, 0.0, 2.3, '(the input is between 1.5 V and 2.0 V, so the true code is 3; C5 is wrong)', size=9.0, ha='left')
    text(bx, 0.0, 1.5, f'priority encoder: highest comparator on = C5, output {format(pe, "03b")} = {pe}  (error +2 steps)', size=9.2, ha='left', color=RED)
    text(bx, 0.0, 0.8, f'a "count the ones" encoder: {sum(bub)} = {format(sum(bub), "03b")}  (error +1 step)', size=9.2, ha='left', color=ORANGE)
    text(bx, 0.0, 0.0, 'Real flash converters use gray-code or bubble-correction logic before the encoder.', size=8.8, ha='left', color=GREY)
    save(fig_, 'de11_14_flash')


# ====================================================================================== 14. the dual-slope ADC
@fig(15)
def fig_dual():
    fig_ = plt.figure(figsize=(14.4, 5.8))
    gs = fig_.add_gridspec(1, 2, width_ratios=[1.0, 1.1], wspace=0.14)
    ax = fig_.add_subplot(gs[0])
    setup(ax, (-0.4, 10.9), (-0.4, 9.7), 'Dual-slope ADC: block diagram and the two phases')
    box(ax, 0.0, 4.9, 1.7, 1.4, 'input\nswitch', fc=LYEL, size=10)
    text(ax, 0.85, 7.05, '$V_a$', size=11, color=BLUE)
    text(ax, 0.85, 3.95, '$-V_{ref}$', size=11, color=RED)
    arrowhead(ax, (0.85, 6.85), (0.85, 6.3), BLUE, 1.5, 10)
    arrowhead(ax, (0.85, 4.15), (0.85, 4.9), RED, 1.5, 10)
    res(ax, (1.7, 5.6), (3.0, 5.6), 'R', side=-1, off=0.4, size=10.5)
    op = opamp(ax, 3.6, 5.6, 1.6, 1.5)
    line(ax, [(3.0, 5.6), (3.3, 5.6)], INK, 1.5)
    line(ax, [(3.3, 5.6), (3.3, op['minus'][1]), op['minus']], INK, 1.5)
    # feedback capacitor (drawn horizontally)
    yfb = 7.2
    line(ax, [(3.3, op['minus'][1]), (3.3, yfb), (4.2, yfb)], INK, 1.5)
    line(ax, [(4.2, yfb - 0.22), (4.2, yfb + 0.22)], INK, 2.2)
    line(ax, [(4.45, yfb - 0.22), (4.45, yfb + 0.22)], INK, 2.2)
    text(ax, 4.33, yfb + 0.5, 'C', size=10.5)
    line(ax, [(4.45, yfb), (5.5, yfb), (5.5, op['out'][1])], INK, 1.5)
    dot(ax, 5.5, op['out'][1])
    dot(ax, 3.3, op['minus'][1])
    line(ax, [op['plus'], (3.25, op['plus'][1])], INK, 1.5)
    ground(ax, 3.25, op['plus'][1], 0.4)
    line(ax, [op['out'], (6.3, op['out'][1])], INK, 1.5)
    comp = comparator(ax, 6.3, 5.6, 1.1, 0.95, size=9)
    line(ax, [comp['minus'], (6.05, comp['minus'][1])], INK, 1.5)
    ground(ax, 6.05, comp['minus'][1], 0.35)
    box(ax, 8.1, 5.1, 2.5, 1.0, 'control logic\n+ n-bit counter', fc=LBLUE, size=9.6)
    arrowhead(ax, comp['out'], (8.1, 5.6), INK, 1.5, 10)
    box(ax, 8.1, 3.4, 2.5, 0.9, 'clock', fc=LGREY, size=10)
    arrowhead(ax, (9.35, 4.3), (9.35, 5.1), INK, 1.5, 10)
    line(ax, [(9.35, 6.1), (9.35, 8.0), (2.2, 8.0), (2.2, 6.0), (1.7, 6.0)], INK, 1.1, ls='--')
    arrowhead(ax, (2.0, 6.0), (1.7, 6.0), INK, 1.1, 9)
    text(ax, 5.8, 8.35, 'the control logic flips the input switch', size=8.6, color=GREY)
    text(ax, 5.2, 4.1, 'integrator:  $v = -\\frac{1}{RC}\\int V_a\\,dt$', size=9.4, color=GREY)
    text(ax, 0.0, 2.5, 'Phase 1: $T_1 = 2^n T_{clk}$ (fixed): $v(T_1) = -V_a T_1/(RC)$.', size=9.6, ha='left')
    text(ax, 0.0, 1.8, 'Phase 2: connect $-V_{ref}$, count clock periods $N_2$ until $v$ is back to 0:', size=9.6, ha='left')
    text(ax, 0.0, 1.0, '$V_a T_1 = V_{ref} N_2 T_{clk}$   so   $N_2 = 2^n V_a/V_{ref}$:  no R, C or clock frequency left.', size=9.6, ha='left')
    ax2 = fig_.add_subplot(gs[1])
    rc, vref, n = 16.0, 5.0, 4
    labels_ = []
    for sva, col in (('1.25', BLUE), ('2.5', RED)):
        va = float(Frx(sva))
        N2, total = adc_dual_slope(Frx(sva), n, 5)
        t1 = [0, 16]
        v1 = [0, -va]
        t2 = [16, 16 + N2]
        v2 = [-va, -va + vref * N2 / rc]
        assert abs(v2[1]) < 1e-9
        ax2.plot(t1, v1, color=col, lw=2.4)
        ax2.plot(t2, v2, color=col, lw=2.4)
        ax2.text(16 + N2 + 0.3, 0.12, f'$N_2$ = {N2}', color=col, fontsize=9.5)
        ax2.plot([16 + N2], [0], 'o', color=col, ms=6)
        labels_.append((sva, col, va))
    ax2.axvline(16, color=GREY, ls='--', lw=1.0)
    ax2.text(16.2, -2.85, '$T_1$ = 16 clock periods\n(the same for every input)', fontsize=8.8, color=GREY, va='bottom')
    ax2.axhline(0, color=INK, lw=0.8)
    ax2.set_xlim(0, 30)
    ax2.set_ylim(-3.1, 0.7)
    ax2.set_xlabel('clock periods')
    ax2.set_ylabel('integrator output $v$ (V)')
    ax2.set_title('The second slope is the same for both inputs; the second time scales with $V_a$\n(4 bits, $V_{ref}$ = 5 V, RC = 16 clock periods)', fontsize=10.2, fontweight='bold')
    ax2.grid(True, alpha=0.25)
    fig_.canvas.draw()
    for sva, col, va in labels_:
        p0 = ax2.transData.transform((0, 0))
        p1 = ax2.transData.transform((16, -va))
        ang = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
        ax2.annotate(f'$V_a$ = {sva} V', xy=(7.0, -va * 7.0 / 16), xytext=(0, -7), textcoords='offset points', rotation=ang, rotation_mode='anchor',
                     ha='center', va='top', color=col, fontsize=9.5)
    save(fig_, 'de11_15_dual_slope')


# ====================================================================================== 15. SNR: measured against the rule
@fig(4)
def fig_snr():
    fig_, (a, b) = plt.subplots(1, 2, figsize=(12.6, 4.9))
    rs = np.random.default_rng(7)
    ns = list(range(4, 17))
    meas = []
    for n in ns:
        vals = [sqnr_midrise_sine(n, nsamp=1 << 16, ratio=r, phase=p) for r, p in zip(rs.uniform(0.01, 0.49, 4), rs.uniform(0, 6.28, 4))]
        meas.append(float(np.mean(vals)))
    rule = [6.02 * n + 1.76 for n in ns]
    assert max(abs(m - r) for m, r in zip(meas, rule)) < 0.7, max(abs(m - r) for m, r in zip(meas, rule))
    a.plot(ns, rule, color=BLUE, lw=2.0, label='$6.02\\,N + 1.76$ dB')
    a.plot(ns, meas, 'o', color=RED, ms=6, label='measured: full-scale sine, ideal quantiser')
    a.set_xlabel('number of bits N')
    a.set_ylabel('SQNR (dB)')
    a.set_title('One more bit buys 6.02 dB', fontsize=11, fontweight='bold')
    a.legend(loc='upper left', fontsize=9, frameon=False)
    a.grid(True, alpha=0.25)
    a.set_xticks(ns)
    amp_db = [0, -6, -12, -20, -30, -40]
    n = 10
    mm = []
    for dbv in amp_db:
        vals = [sqnr_midrise_sine(n, nsamp=1 << 16, ratio=r, phase=p_, amp=10 ** (dbv / 20)) for r, p_ in zip(rs.uniform(0.01, 0.49, 6), rs.uniform(0, 6.28, 6))]
        mm.append(float(np.mean(vals)))
    line_ = [6.02 * n + 1.76 + dbv for dbv in amp_db]
    # the rule needs the signal to span many LSBs: at -40 dB of a 10-bit range the amplitude is about 5 LSB and the error is already a little non-uniform
    dev = [m - r for m, r in zip(mm, line_)]
    assert max(abs(d) for d in dev[:-1]) < 0.7 and abs(dev[-1]) < 1.2, [round(d, 2) for d in dev]
    b.plot(amp_db, line_, color=BLUE, lw=2.0, label='61.96 dB + (signal level in dB below full scale)')
    b.plot(amp_db, mm, 'o', color=RED, ms=6, label='measured, 10 bits')
    b.set_xlabel('signal amplitude (dB relative to full scale)')
    b.set_ylabel('SQNR (dB)')
    b.set_title('The noise power stays put, so SQNR falls 1 dB per dB of signal', fontsize=11, fontweight='bold')
    b.legend(loc='upper left', fontsize=9, frameon=False)
    b.grid(True, alpha=0.25)
    fig_.tight_layout()
    save(fig_, 'de11_04_snr')


# ====================================================================================== 16. speed of the four ADCs
@fig(16)
def fig_speed():
    fig_, (a, b) = plt.subplots(1, 2, figsize=(13.4, 5.0), gridspec_kw={'width_ratios': [1.1, 0.9]})
    ns = np.arange(4, 17)
    a.semilogy(ns, [1] * len(ns), color=GREEN, lw=2.2, label='flash: one clock period (plus the comparator delay)')
    a.semilogy(ns, ns, color=BLUE, lw=2.2, label='successive approximation: n periods, any input')
    a.semilogy(ns, 2.0 ** ns - 1, color=ORANGE, lw=2.2, label='counter: up to $2^n - 1$ periods (shorter for small inputs)')
    a.fill_between(ns, 2.0 ** ns, 2.0 ** (ns + 1), color=LRED, alpha=0.9)
    a.semilogy(ns, 2.0 ** ns, color=RED, lw=1.4)
    a.semilogy(ns, 2.0 ** (ns + 1), color=RED, lw=1.4, label='dual slope: between $2^n$ and $2^{n+1}$ periods')
    a.set_xlabel('number of bits n')
    a.set_ylabel('clock periods per conversion')
    a.set_title('Conversion time in clock periods', fontsize=11, fontweight='bold')
    a.legend(loc='upper left', fontsize=8.4, frameon=False)
    a.grid(True, which='major', alpha=0.3)
    a.set_xticks(list(range(4, 17, 2)))
    setup(b, (0, 10), (-0.4, 8.6), 'The same, in time at a 1 MHz clock')
    rows = [['n', 'flash', 'SAR', 'counter (max)', 'dual slope']]
    for n in (8, 10, 12):
        rows.append([str(n), '~ 1 us', f'{n} us', f'{2 ** n - 1} us', f'{2 ** n} to {2 ** (n + 1)} us'])
    table(b, 0.0, 7.4, [0.9, 1.5, 1.4, 2.5, 3.2], rows, row_h=0.7, size=9.6, aligns=['center'] * 5, fills={0: LGREY})
    text(b, 0.1, 3.9, 'order of speed (fastest first):  flash > SAR > counter > dual slope', size=10, ha='left', weight='bold')
    text(b, 0.1, 3.1, 'the counter\'s worst case ($2^n - 1$) is already below\nthe dual slope\'s best case ($2^n$)', size=9.2, ha='left')
    text(b, 0.1, 1.9, 'price: flash needs $2^n - 1$ comparators, so n is limited; the dual slope is the\nslowest but is independent of R, C and the clock, and averages out noise', size=9.2, ha='left')
    fig_.tight_layout()
    save(fig_, 'de11_16_speed')


# ====================================================================================== 17, 18. the two past-year questions that come with a diagram
def render_page(pdf, page, dpi=150):
    d = tempfile.mkdtemp()
    subprocess.run(['pdftoppm', '-r', str(dpi), '-f', str(page), '-l', str(page), '-png', pdf, os.path.join(d, 'p')], check=True)
    f = [x for x in os.listdir(d) if x.endswith('.png')][0]
    from PIL import Image
    return Image.open(os.path.join(d, f)).convert('RGB')


@fig(17)
def fig_pyq_2020():
    im = render_page(os.path.join(PAPERS, '2020', 'GATE2020_EC_QuestionPaper.pdf'), 12)
    out = im.crop((95, 885, 930, 1410))
    out.save(os.path.join(OUT, 'de11_pyq_2020q36.png'))
    print('wrote de11_pyq_2020q36', out.size)


@fig(18)
def fig_pyq_2025():
    im = render_page(os.path.join(PAPERS, '2025', 'GATE2025_EC_QuestionPaper.pdf'), 30)
    out = im.crop((150, 778, 1092, 1425))
    out.save(os.path.join(OUT, 'de11_pyq_2025q35.png'))
    print('wrote de11_pyq_2025q35', out.size)


if __name__ == '__main__':
    want = [int(a) for a in sys.argv[1:]] or sorted(FIGS)
    for k in want:
        FIGS[k]()
