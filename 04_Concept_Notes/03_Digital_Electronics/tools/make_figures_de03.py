"""Figures for DE03_Karnaugh_Maps_and_Minimization.md  ->  ../figures/de03_*.png

Run:  python3 make_figures_de03.py          (needs matplotlib; K-map drawing is in kmap_draw.py)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import matplotlib                                                 # noqa: E402

matplotlib.use('Agg')
import matplotlib.pyplot as plt                                   # noqa: E402
from matplotlib.patches import Rectangle                          # noqa: E402

import digital_lib as L                                           # noqa: E402
from kmap_draw import draw_kmap, legend_lines, setup_axes, position, layout   # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'figures')
RED, BLUE, GREEN, ORANGE, PURPLE, TEAL = '#d62728', '#1f77b4', '#2ca02c', '#e67e22', '#8e44ad', '#16a085'


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=170, facecolor='white')
    plt.close(fig)
    print('wrote', os.path.normpath(path))


def title(ax, x, y, text, fs=11, weight='bold', ha='left', color='#111'):
    ax.text(x, y, text, ha=ha, va='center', fontsize=fs, fontweight=weight, color=color)


# ====================================================================================== 1. layouts of the 2-, 3- and 4-variable maps
def fig_layouts():
    W, H = 22.5, 6.4
    fig, ax = setup_axes(W, H, scale=0.55)
    title(ax, 0.2, 0.35, '2 variables', fs=11)
    draw_kmap(ax, 2, x0=2.2, y0=1.5, cs=1.15, names='AB')
    title(ax, 6.6, 0.35, '3 variables', fs=11)
    draw_kmap(ax, 3, x0=8.1, y0=1.5, cs=1.15, names='ABC')
    title(ax, 14.2, 0.35, '4 variables', fs=11)
    draw_kmap(ax, 4, x0=16.4, y0=1.5, cs=1.15, names='ABCD')
    ax.text(0.2, 5.6, 'The numbers in the cells are minterm numbers (first variable = most significant bit).', fontsize=9.5, color='#333', va='center')
    ax.text(0.2, 6.1, 'Headers run 00, 01, 11, 10 (Gray code), so neighbouring cells differ in one variable, and so do the cells on opposite edges.', fontsize=9.5, color='#333', va='center')
    save(fig, 'de03_layouts.png')



# ====================================================================================== 2. legal and illegal groups on a 4-variable map
def fig_groups():
    cs = 1.0
    pw, ph = 5.6, 6.2                      # panel size in cell units
    W, H = 4 * pw + 0.4, 3 * ph + 0.9
    fig, ax = setup_axes(W, H, scale=0.46)
    ones = lambda cells: {m: 1 for m in cells}
    legal = [
        ('1 cell', 'ABC\'D', [13], '4 literals'), ('2 cells', "BC'D", [5, 13], '3 literals (A drops out)'),
        ('4 cells (square)', 'BD', [5, 7, 13, 15], '2 literals'), ('8 cells', 'B', [4, 5, 7, 6, 12, 13, 15, 14], '1 literal'),
        ('wraps left to right', "A'B'D'", [0, 2], '2 cells: C drops out'), ('wraps top to bottom', "B'C'D'", [0, 8], '2 cells: A drops out'),
        ('the four corners', "B'D'", [0, 2, 8, 10], '4 cells: A and C drop out'), ('wraps left to right', "AD'", [8, 10, 12, 14], '4 cells: B and C drop out'),
    ]
    colors = [RED, BLUE, GREEN, ORANGE, PURPLE, TEAL, RED, BLUE]
    for i, (cap, term, cells, note) in enumerate(legal):
        r, c = divmod(i, 4)
        x0, y0 = c * pw + 1.1, r * ph + 1.0
        draw_kmap(ax, 4, values=ones(cells), default=None, groups=[dict(cells=cells, color=colors[i])], x0=x0, y0=y0, cs=cs, names='ABCD', fs_val=12, corner=False)
        ax.text(x0 + 2.0, y0 + 4.5, term, ha='center', va='center', fontsize=12.5, fontweight='bold', color=colors[i])
        ax.text(x0 + 2.0, y0 + 5.0, f'{cap}: {note}' if i < 4 else cap + ', ' + note, ha='center', va='center', fontsize=8.6, color='#333')
    # illegal shapes
    bad = [
        ('3 cells in a row', 'not a power of two', [0, 1, 3], True), ('L shape', 'not a rectangle', [0, 1, 4], False),
        ('diagonal pair', 'the cells differ in two variables', [0, 5], False), ('2 x 3 block of 6 cells', 'not a power of two', [0, 1, 3, 4, 5, 7], True),
    ]
    for i, (cap, why, cells, loop) in enumerate(bad):
        x0, y0 = i * pw + 1.1, 2 * ph + 1.0
        fills = {m: '#f6d5d5' for m in cells}
        grp = [dict(cells=cells, color=RED, ls='--')] if loop else []
        draw_kmap(ax, 4, values=ones(cells), default=None, groups=grp, x0=x0, y0=y0, cs=cs, names='ABCD', fs_val=12, corner=False, cell_fill=fills)
        ax.text(x0 + 2.0, y0 + 4.5, '✗  ' + cap, ha='center', va='center', fontsize=11.5, fontweight='bold', color=RED)
        ax.text(x0 + 2.0, y0 + 5.0, why, ha='center', va='center', fontsize=8.6, color='#333')
    ax.text(0.2, H - 0.35, 'A group is a rectangle of 1, 2, 4, 8 or 16 cells (on the wrapped-around map); a group of 2$^k$ cells removes k variables.', fontsize=9.5, color='#222', va='center')
    save(fig, 'de03_groups.png')


# ====================================================================================== 3. three-variable examples: wrap-around and a cyclic function
def fig_three_var():
    cs = 1.15
    W, H = 22.0, 6.9
    fig, ax = setup_axes(W, H, scale=0.56)
    on_a = [0, 2, 4, 6, 7]
    x0 = 1.3
    title(ax, 0.2, 0.4, "(a) F = Σm(0, 2, 4, 6, 7)", fs=10.5)
    draw_kmap(ax, 3, values={m: (1 if m in on_a else 0) for m in range(8)}, groups=[dict(cells=[0, 2, 4, 6], color=RED), dict(cells=[6, 7], color=BLUE)], x0=x0 + 0.5, y0=1.5, cs=cs, names='ABC')
    ax.text(0.4, 4.7, "C' = {0, 2, 4, 6}  (wraps around the left and right edges)", fontsize=9, color=RED, va='center')
    ax.text(0.4, 5.2, "AB = {6, 7}", fontsize=9, color=BLUE, va='center')
    ax.text(0.4, 5.9, "F = C' + AB   (3 literals)", fontsize=10, fontweight='bold', va='center')
    on_c = [0, 1, 2, 5, 6, 7]
    title(ax, 7.9, 0.4, "(b) F = Σm(0, 1, 2, 5, 6, 7): cover 1", fs=10.5)
    draw_kmap(ax, 3, values={m: (1 if m in on_c else 0) for m in range(8)}, groups=[dict(cells=[0, 1], color=RED), dict(cells=[2, 6], color=BLUE), dict(cells=[5, 7], color=GREEN)], x0=8.6 + 0.5, y0=1.5, cs=cs, names='ABC')
    ax.text(7.9, 4.7, "A'B' + BC' + AC", fontsize=10, fontweight='bold', va='center')
    ax.text(7.9, 5.2, "6 literals", fontsize=9, va='center', color='#333')
    title(ax, 15.2, 0.4, "(c) the same function: cover 2", fs=10.5)
    draw_kmap(ax, 3, values={m: (1 if m in on_c else 0) for m in range(8)}, groups=[dict(cells=[0, 2], color=RED), dict(cells=[1, 5], color=BLUE), dict(cells=[6, 7], color=GREEN)], x0=15.9 + 0.5, y0=1.5, cs=cs, names='ABC')
    ax.text(15.2, 4.7, "A'C' + B'C + AB", fontsize=10, fontweight='bold', va='center')
    ax.text(15.2, 5.2, "6 literals", fontsize=9, va='center', color='#333')
    ax.text(7.9, 6.2, "All six pairs are prime implicants and none is essential (a cyclic function): two different minimum covers.", fontsize=9, va='center', color='#333')
    save(fig, 'de03_three_var.png')


# ====================================================================================== 4. 2024 Q19
def fig_pyq19():
    cs = 1.3
    W, H = 16.6, 7.6
    fig, ax = setup_axes(W, H, scale=0.6)
    on = [0, 2, 5, 7, 8, 10, 12, 13, 14, 15]
    groups = [dict(cells=[0, 2, 8, 10], color=RED), dict(cells=[5, 7, 13, 15], color=BLUE), dict(cells=[8, 10, 12, 14], color=GREEN, ls='--'), dict(cells=[12, 13, 14, 15], color=ORANGE, ls='--')]
    title(ax, 0.2, 0.4, 'GATE 2024 EC Q19:  F(A,B,C,D) = Σm(0, 2, 5, 7, 8, 10, 12, 13, 14, 15)', fs=11)
    draw_kmap(ax, 4, values={m: (1 if m in on else 0) for m in range(16)}, groups=groups, x0=1.9, y0=2.0, cs=cs, names='ABCD')
    legend_lines(ax, 8.7, 2.1, [
        (RED, '-', "B'D'  {0, 2, 8, 10}: essential (only it covers 0 and 2)"),
        (BLUE, '-', "BD  {5, 7, 13, 15}: essential (only it covers 5 and 7)"),
        (GREEN, '--', "AD'  {8, 10, 12, 14}: prime, not essential"),
        (ORANGE, '--', "AB  {12, 13, 14, 15}: prime, not essential"),
    ], fs=9.2, dy=0.62)
    ax.text(8.7, 5.0, "After the two essential primes, only 12 and 14 are left:", fontsize=9.2, va='center')
    ax.text(8.7, 5.5, "either AB or AD' finishes the cover (two minimum covers, 6 literals).", fontsize=9.2, va='center')
    ax.text(8.7, 6.4, "Essential prime implicants: BD and B'D'   →   option (A)", fontsize=10.5, fontweight='bold', va='center', color='#111')
    save(fig, 'de03_pyq_2024q19.png')


# ====================================================================================== 5. 2026 Q56
def fig_pyq56():
    cs = 1.15
    W, H = 24.5, 8.2
    fig, ax = setup_axes(W, H, scale=0.5)
    on = [0, 2, 5, 7, 8, 10, 13, 14, 15]
    title(ax, 0.2, 0.4, "GATE 2026 EC Q56:  f(w,x,y,z) = Σm(0, 2, 5, 7, 8, 10, 13, 14, 15),  w = MSB", fs=11)
    groups = [dict(cells=[0, 2, 8, 10], color=RED), dict(cells=[5, 7, 13, 15], color=BLUE), dict(cells=[14, 15], color=ORANGE, ls='--'), dict(cells=[10, 14], color=GREEN, ls='--')]
    draw_kmap(ax, 4, values={m: (1 if m in on else 0) for m in range(16)}, groups=groups, x0=1.9, y0=2.0, cs=cs, names='wxyz')
    legend_lines(ax, 0.4, 7.0, [(RED, '-', "x'z'  essential"), (BLUE, '-', "xz  essential")], fs=9, dy=0.5)
    legend_lines(ax, 5.3, 7.0, [(ORANGE, '--', "wxy  {14, 15}"), (GREEN, '--', "wyz'  {10, 14}")], fs=9, dy=0.5)
    ax.text(10.0, 3.0, "Cell 14 is the only 1 left after x'z' and xz,", fontsize=9.2, va='center')
    ax.text(10.0, 3.5, "so either wxy or wyz' completes the cover:", fontsize=9.2, va='center')
    ax.text(10.0, 4.2, "(A)  x'z' + xz + wxy        valid", fontsize=10, va='center', fontweight='bold', color=GREEN)
    ax.text(10.0, 4.8, "(D)  x'z' + xz + wyz'       valid", fontsize=10, va='center', fontweight='bold', color=GREEN)
    # option B drawn on its own map
    optB = {5, 6, 7, 8, 10, 13, 14, 15}
    title(ax, 17.2, 0.4, "Option (B) xz + wxy + wx'z' + w'xyz'", fs=10.5)
    draw_kmap(ax, 4, values={m: (1 if m in optB else 0) for m in range(16)}, x0=18.6, y0=2.0, cs=cs, names='wxyz', bad={6, 0, 2})
    ax.text(17.4, 7.0, "Red cells disagree with f: 6 is covered although f(6) = 0;", fontsize=9, va='center', color=RED)
    ax.text(17.4, 7.5, "0 and 2 are 1 in f but option (B) does not cover them.", fontsize=9, va='center', color=RED)
    save(fig, 'de03_pyq_2026q56.png')


# ====================================================================================== 6. don't-cares
def fig_dontcare():
    cs = 1.2
    W, H = 20.6, 8.0
    fig, ax = setup_axes(W, H, scale=0.52)
    title(ax, 0.2, 0.4, "BCD prime-digit detector: F = 1 for the digits 2, 3, 5, 7", fs=11)
    vals0 = {m: (1 if m in (2, 3, 5, 7) else 0) for m in range(16)}
    title(ax, 0.2, 1.15, "without don't-cares (10 to 15 treated as 0)", fs=9.5, weight='normal')
    draw_kmap(ax, 4, values=vals0, groups=[dict(cells=[2, 3], color=RED), dict(cells=[5, 7], color=BLUE)], x0=1.9, y0=2.4, cs=cs, names='ABCD')
    ax.text(0.4, 7.45, "F = A'B'C + A'BD    (6 literals)", fontsize=10.5, fontweight='bold', va='center')
    vals1 = {m: (1 if m in (2, 3, 5, 7) else ('X' if m >= 10 else 0)) for m in range(16)}
    title(ax, 10.8, 1.15, "with don't-cares X at 10 to 15 (those codes never occur)", fs=9.5, weight='normal')
    draw_kmap(ax, 4, values=vals1, groups=[dict(cells=[2, 3, 10, 11], color=RED), dict(cells=[5, 7, 13, 15], color=BLUE)], x0=12.5, y0=2.4, cs=cs, names='ABCD')
    ax.text(11.0, 7.45, "F = B'C + BD    (4 literals)", fontsize=10.5, fontweight='bold', va='center')
    save(fig, 'de03_dontcare.png')


# ====================================================================================== 7. product of sums
def fig_pos():
    cs = 1.2
    W, H = 20.6, 8.3
    fig, ax = setup_axes(W, H, scale=0.52)
    on = [0, 1, 2, 5, 8, 9, 10]
    vals = {m: (1 if m in on else 0) for m in range(16)}
    title(ax, 0.2, 0.4, "F = Σm(0, 1, 2, 5, 8, 9, 10)", fs=11)
    title(ax, 0.2, 1.15, "group the 1s  →  sum of products", fs=9.5, weight='normal')
    draw_kmap(ax, 4, values=vals, groups=[dict(cells=[0, 2, 8, 10], color=RED), dict(cells=[0, 1, 8, 9], color=BLUE), dict(cells=[1, 5], color=GREEN)], x0=1.9, y0=2.4, cs=cs, names='ABCD')
    ax.text(0.4, 7.5, "F = B'D' + B'C' + A'C'D     (7 literals)", fontsize=10.5, fontweight='bold', va='center')
    title(ax, 10.8, 1.15, "group the 0s  →  F' as a sum of products, then De Morgan", fs=9.5, weight='normal')
    draw_kmap(ax, 4, values=vals, bold=0, groups=[dict(cells=[12, 13, 14, 15], color=ORANGE), dict(cells=[3, 7, 11, 15], color=PURPLE), dict(cells=[4, 6, 12, 14], color=TEAL)], x0=12.5, y0=2.4, cs=cs, names='ABCD')
    ax.text(10.9, 7.5, "F' = AB + CD + BD'   →   F = (A'+B')(C'+D')(B'+D)     (6 literals)", fontsize=10.5, fontweight='bold', va='center')
    save(fig, 'de03_pos.png')


# ====================================================================================== 8. five variables
def fig_five_var():
    cs = 1.2
    W, H = 21.5, 9.1
    fig, ax = setup_axes(W, H, scale=0.52)
    on = [0, 2, 5, 7, 13, 15, 16, 18, 21, 23, 29, 31]
    vals = {m: (1 if m in on else 0) for m in range(32)}
    groups = [dict(cells=[5, 7, 13, 15, 21, 23, 29, 31], color=RED), dict(cells=[0, 2, 16, 18], color=BLUE)]
    title(ax, 0.2, 0.4, "F(A,B,C,D,E) = Σm(0, 2, 5, 7, 13, 15, 16, 18, 21, 23, 29, 31)", fs=11)
    title(ax, 1.5, 1.25, "A = 0   (minterms 0 to 15)", fs=9.8, weight='normal')
    draw_kmap(ax, 4, values=vals, groups=groups, x0=2.0, y0=2.5, cs=cs, names='BCDE', offset=0)
    title(ax, 11.9, 1.25, "A = 1   (minterms 16 to 31)", fs=9.8, weight='normal')
    draw_kmap(ax, 4, values=vals, groups=groups, x0=12.4, y0=2.5, cs=cs, names='BCDE', offset=16)
    ax.text(0.4, 7.95, "A cell and the cell at the same place in the other layer are neighbours, so a loop drawn in both layers is ONE group and A drops out:", fontsize=9, va='center')
    ax.text(0.4, 8.6, "octet CE (red)    quad B'C'E' (blue, also wraps left to right)    F = B'C'E' + CE", fontsize=10, fontweight='bold', va='center')
    save(fig, 'de03_five_var.png')


# ====================================================================================== 9. static-1 hazard
def mini_sim(terms_extra=False, horizon=6):
    """Unit-delay transport simulation of F = AB + A'C (+ BC) with B = C = 1 and A falling at t = 0.  Returns signal -> values for t = -1 .. horizon."""
    A = lambda t: 1 if t < 0 else 0
    nA = lambda t: 1 - A(t - 1)
    AB = lambda t: A(t - 1) & 1
    ACn = lambda t: nA(t - 1) & 1
    BC = lambda t: 1
    F = lambda t: AB(t - 1) | ACn(t - 1) | (BC(t - 1) if terms_extra else 0)
    ts = list(range(-1, horizon + 1))
    return ts, {'A': [A(t) for t in ts], "A'": [nA(t) for t in ts], 'AB': [AB(t) for t in ts], "A'C": [ACn(t) for t in ts], 'BC': [BC(t) for t in ts], 'F': [F(t) for t in ts]}


def fig_hazard():
    fig = plt.figure(figsize=(12.6, 4.9), dpi=170)
    ax1 = fig.add_axes([0.0, 0.0, 0.40, 1.0])
    ax1.set_xlim(0, 9.4)
    ax1.set_ylim(8.6, 0)
    ax1.set_aspect('equal')
    ax1.axis('off')
    cs = 1.3
    on = [1, 3, 6, 7]
    title(ax1, 0.2, 0.45, "F = AB + A'C = Σm(1, 3, 6, 7)", fs=10.5)
    draw_kmap(ax1, 3, values={m: (1 if m in on else 0) for m in range(8)}, groups=[dict(cells=[1, 3], color=BLUE), dict(cells=[6, 7], color=RED), dict(cells=[3, 7], color=GREEN, ls='--', inset=0.2)], x0=2.2, y0=2.3, cs=cs, names='ABC')
    # arrow between cells 3 (row 0, col 2) and 7 (row 1, col 2)
    xa = 2.2 + 2.5 * cs
    ax1.annotate('', xy=(xa + 0.0, 2.3 + 1.25 * cs), xytext=(xa, 2.3 + 0.75 * cs), arrowprops=dict(arrowstyle='<->', color='black', lw=1.3), zorder=9)
    legend_lines(ax1, 0.4, 6.2, [(BLUE, '-', "A'C  {1, 3}"), (RED, '-', "AB  {6, 7}"), (GREEN, '--', "BC  {3, 7}  consensus term")], fs=8.8, dy=0.48)
    ax1.text(0.4, 7.9, "Cells 3 and 7 are neighbours (only A changes) but sit in different loops.", fontsize=8.6, va='center', color='#222')
    ax2 = fig.add_axes([0.45, 0.1, 0.54, 0.82])
    ts, sig = mini_sim(False)
    _, sig2 = mini_sim(True)
    tracks = [('A', sig['A'], '#333'), ("A' (inverter)", sig["A'"], '#333'), ('AB', sig['AB'], BLUE), ("A'C", sig["A'C"], BLUE), ('F = AB + A\'C', sig['F'], RED), ("F = AB + A'C + BC", sig2['F'], GREEN)]
    for k, (nm, vals, col) in enumerate(tracks):
        base = (len(tracks) - 1 - k) * 1.7
        xs = ts + [ts[-1] + 1]
        ys = [v * 1.0 + base for v in vals] + [vals[-1] + base]
        ax2.step(xs, ys, where='post', color=col, lw=2.0)
        ax2.text(ts[0] - 0.25, base + 0.5, nm, ha='right', va='center', fontsize=9.5, color='#111')
        ax2.plot([ts[0], xs[-1]], [base, base], color='#ddd', lw=0.6, zorder=0)
    ax2.axvline(0, color='#888', ls=':', lw=1)
    ax2.text(0.05, 10.0, 'A falls (t = 0)', fontsize=8.6, color='#444', va='bottom')
    # highlight the one-gate-delay window on the F = AB + A'C track (base 1.7, high level 2.7) and label it in the free band to its right
    ax2.add_patch(Rectangle((2, 1.7 - 0.12), 1, 1.0 + 0.24, fc=RED, ec='none', alpha=0.14, zorder=0))
    ax2.annotate('glitch: F = 0 for one gate delay', xy=(3.07, 2.2), xytext=(3.5, 2.2), fontsize=9.2, color=RED, arrowprops=dict(arrowstyle='->', color=RED, lw=1.2), va='center')
    ax2.set_xlim(ts[0] - 0.2, ts[-1] + 1.2)
    ax2.set_ylim(-0.4, 10.6)
    ax2.set_xlabel('time (units of one gate delay; B = C = 1)', fontsize=9)
    for sp in ('top', 'right', 'left'):
        ax2.spines[sp].set_visible(False)
    ax2.set_yticks([])
    ax2.set_xticks(range(0, 7))
    ax2.tick_params(labelsize=8.5)
    save(fig, 'de03_hazard.png')


if __name__ == '__main__':
    which = sys.argv[1:] or ['layouts', 'groups', 'three_var', 'pyq19', 'pyq56', 'dontcare', 'pos', 'five_var', 'hazard']
    for w in which:
        globals()[f'fig_{w}']()
