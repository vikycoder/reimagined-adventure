"""Regenerates the Day 13 figures in ../figures (prefix de13_).   Needs: matplotlib numpy.
Usage:  python3 make_figures_de13.py            (both figures)      python3 make_figures_de13.py 2      (only figure 2)

Figure 1 draws the marks of the 54 past-year digital questions (de13_data.py, the same rows that verify_de13.py checks against the official keys);
every number that is drawn is asserted against the totals that verify_de13.py prints (54 questions, 80 marks, 45 marks in the four heaviest days).
Figure 2 is a prerequisite matrix.  The marks on its right come from the same data; the dots are my own reading of how the twelve days lean on each other
(an editorial judgement, not data), and the script only checks that the matrix is consistent (a day can lean only on an earlier day).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
sys.path.insert(0, HERE)

import matplotlib                                                     # noqa: E402

matplotlib.use('Agg')
import matplotlib.pyplot as plt                                       # noqa: E402
from matplotlib.patches import Rectangle                              # noqa: E402

import fig_helpers                                                    # noqa: E402,F401  (sets the shared matplotlib style)
from de13_data import PYQ, DAYS                                       # noqa: E402
from fsm_draw import INK, BLUE, RED, GREEN, ORANGE, PURPLE, GREY, LGREY   # noqa: E402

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


# ---------------------------------------------------------------- the data
YEARS = list(range(2019, 2027))
marks_day = {d: sum(r[3] for r in PYQ if r[5] == d) for d in range(1, 13)}
qs_day = {d: sum(1 for r in PYQ if r[5] == d) for d in range(1, 13)}
marks_year_day = {(y, d): sum(r[3] for r in PYQ if r[0] == y and r[5] == d) for y in YEARS for d in range(1, 13)}

GROUPS = [('Numbers, logic, maps (D1-D3)', [1, 2, 3], BLUE),
          ('CMOS and timing (D4, D8)', [4, 8], ORANGE),
          ('Adders, multiplexers, decoders (D5, D6)', [5, 6], GREEN),
          ('Latches, counters, machines (D7, D9, D10)', [7, 9, 10], PURPLE),
          ('Converters and memory (D11, D12)', [11, 12], RED)]
group_of = {d: (name, col) for name, days, col in GROUPS for d in days}
assert sorted(d for _n, days, _c in GROUPS for d in days) == list(range(1, 13))

SHORT = {1: 'Number systems and codes', 2: 'Boolean algebra and gates', 3: 'Karnaugh maps', 4: 'Static CMOS logic', 5: 'Arithmetic circuits',
         6: 'Multiplexers, decoders, encoders', 7: 'Latches and flip-flops', 8: 'Timing analysis', 9: 'Counters and shift registers',
         10: 'Finite state machines', 11: 'Data converters', 12: 'Memories and computer organization'}


@fig(1)
def marks_by_topic():
    # totals that verify_de13.py also checks
    assert len(PYQ) == 54 and sum(marks_day.values()) == 80
    heavy = sorted(marks_day, key=lambda d: (-marks_day[d], d))[:4]
    assert sorted(heavy) == [4, 8, 9, 11] and sum(marks_day[d] for d in heavy) == 45
    fig_, (ax, bx) = plt.subplots(1, 2, figsize=(16.5, 7.0), gridspec_kw={'width_ratios': [1.0, 1.05], 'wspace': 0.32})

    # ---- left: marks by day, heaviest first
    order = sorted(range(1, 13), key=lambda d: (-marks_day[d], d))
    ys = list(range(len(order)))[::-1]
    for y, d in zip(ys, order):
        ax.barh(y, marks_day[d], color=group_of[d][1], height=0.68, zorder=3)
        ax.text(marks_day[d] + 0.25, y, f"{marks_day[d]} {'mark' if marks_day[d] == 1 else 'marks'}  ({qs_day[d]} q)", va='center', ha='left', fontsize=11, color=INK)
    ax.set_yticks(ys)
    ax.set_yticklabels([f'D{d}  {SHORT[d]}' for d in order], fontsize=11.5)
    ax.set_xlim(0, 19.5)
    ax.set_xlabel('marks in the eight papers 2019-2026', fontsize=11.5)
    ax.set_title('Marks by topic (80 marks, 54 questions)', fontsize=13.5, fontweight='bold', pad=10)
    ax.grid(axis='x', alpha=0.25, zorder=0)
    ax.spines[['top', 'right']].set_visible(False)
    ax.tick_params(axis='y', length=0)
    # a bracket round the four heaviest
    ax.annotate('', xy=(16.6, ys[0] + 0.4), xytext=(16.6, ys[3] - 0.4), arrowprops=dict(arrowstyle='-', color=INK, lw=1.3))
    ax.text(16.9, (ys[0] + ys[3]) / 2, '45 of 80\n= 56 %', va='center', ha='left', fontsize=11, color=INK, fontweight='bold')

    # ---- right: marks by year, stacked by topic group
    bottoms = [0] * len(YEARS)
    for name, days, col in GROUPS:
        vals = [sum(marks_year_day[(y, d)] for d in days) for y in YEARS]
        bx.bar(YEARS, vals, bottom=bottoms, color=col, width=0.72, label=name, zorder=3)
        for x, v, b in zip(YEARS, vals, bottoms):
            if v:
                bx.text(x, b + v / 2, str(v), ha='center', va='center', fontsize=10.5, color='white', fontweight='bold', zorder=5)
        bottoms = [b + v for b, v in zip(bottoms, vals)]
    tot = {y: sum(marks_year_day[(y, d)] for d in range(1, 13)) for y in YEARS}
    assert bottoms == [tot[y] for y in YEARS] and sum(tot.values()) == 80
    assert tot == {2019: 10, 2020: 11, 2021: 9, 2022: 9, 2023: 8, 2024: 11, 2025: 9, 2026: 13}
    for y in YEARS:
        nq = sum(1 for r in PYQ if r[0] == y)
        bx.text(y, tot[y] + 0.35, f'{tot[y]} marks\n{nq} q', ha='center', va='bottom', fontsize=10.5, color=INK)
    bx.set_ylim(0, 16.5)
    bx.set_xticks(YEARS)
    bx.set_xlabel('paper', fontsize=11.5)
    bx.set_ylabel('digital marks in the paper', fontsize=11.5)
    bx.set_title('Marks by year and by group of topics (average 10 per paper)', fontsize=13.5, fontweight='bold', pad=10)
    bx.grid(axis='y', alpha=0.25, zorder=0)
    bx.spines[['top', 'right']].set_visible(False)
    bx.legend(loc='upper left', fontsize=10, frameon=True, framealpha=0.95, ncol=1, bbox_to_anchor=(0.0, 1.0))
    save(fig_, 'de13_marks_by_topic')


# rows: the day; entries: the earlier days it leans on. 'E' = essential (you cannot follow the day without it), 'H' = helpful.
# This is my own reading of the twelve notes, not data.
LEANS = {
    2: {1: 'H'},
    3: {2: 'E'},
    4: {2: 'E'},
    5: {1: 'E', 2: 'E', 3: 'H'},
    6: {2: 'E', 3: 'E', 4: 'H'},
    7: {2: 'E', 4: 'H'},
    8: {4: 'E', 7: 'E'},
    9: {7: 'E', 8: 'H'},
    10: {3: 'E', 7: 'E', 9: 'H'},
    11: {1: 'E', 9: 'E', 5: 'H', 6: 'H'},
    12: {1: 'E', 6: 'E', 7: 'E', 5: 'H', 8: 'H', 10: 'H'},
}


@fig(2)
def prerequisites():
    for d, deps in LEANS.items():
        assert all(p < d for p in deps), (d, deps)          # a day can lean only on an earlier day
    ess_count = {p: sum(1 for d, deps in LEANS.items() if deps.get(p) == 'E') for p in range(1, 13)}
    help_count = {p: sum(1 for d, deps in LEANS.items() if deps.get(p) == 'H') for p in range(1, 13)}
    assert ess_count[2] == 5 and ess_count[7] == 4 and ess_count[1] == 3 and ess_count[12] == 0

    fig_, ax = plt.subplots(figsize=(13.2, 8.6))
    ax.set_xlim(-10.2, 17.8)
    ax.set_ylim(-3.9, 13.3)
    ax.set_aspect('equal')
    ax.axis('off')
    # column headers (the day that is leaned on)
    for p in range(1, 13):
        x = p - 0.5
        ax.text(x, 12.15, f'D{p}', ha='center', va='center', fontsize=11.5, fontweight='bold', color=group_of[p][1])
    ax.text(6.0, 12.75, 'the day it leans on (prerequisite)', ha='center', va='center', fontsize=11, color=GREY, style='italic')
    # rows: day d at y = 12 - d (row 1 on top)
    for d in range(1, 13):
        y = 11.5 - (d - 1)
        if d % 2 == 0:
            ax.add_patch(Rectangle((-10.1, y - 0.5), 27.2, 1.0, fc='#f5f5f5', ec='none', zorder=0))
        ax.text(-10.0, y, f'D{d}  {SHORT[d]}', ha='left', va='center', fontsize=11.5, color=group_of[d][1], fontweight='bold')
        for p in range(1, 13):
            cx = p - 0.5
            if p == d:
                ax.add_patch(Rectangle((cx - 0.5, y - 0.5), 1.0, 1.0, fc=LGREY, ec='white', lw=1.0, zorder=1))
            kind = LEANS.get(d, {}).get(p)
            if kind == 'E':
                ax.plot(cx, y, 'o', ms=17, color=group_of[p][1], zorder=4)
            elif kind == 'H':
                ax.plot(cx, y, 'o', ms=15, mfc='white', mec=group_of[p][1], mew=2.2, zorder=4)
        # marks of the day (bar) on the right
        ax.barh(y, marks_day[d] * 0.3, left=12.75, height=0.6, color=group_of[d][1], zorder=3)
        ax.text(12.75 + marks_day[d] * 0.3 + 0.15, y, f'{marks_day[d]}', va='center', ha='left', fontsize=11, color=INK)
    ax.text(14.4, 12.15, 'marks', ha='center', va='center', fontsize=11.5, fontweight='bold', color=INK)
    # vertical guide lines
    for p in range(0, 13):
        ax.plot([p, p], [-1.9, 12.0], color='#dddddd', lw=0.8, zorder=0)
    # bottom rows: how many later days lean on this one
    ax.text(-10.0, -0.55, 'later days that need it (essential)', ha='left', va='center', fontsize=10.5, color=INK)
    ax.text(-10.0, -1.45, 'later days it helps', ha='left', va='center', fontsize=10.5, color=INK)
    for p in range(1, 13):
        ax.text(p - 0.5, -0.55, str(ess_count[p]), ha='center', va='center', fontsize=11.5, fontweight='bold', color=INK)
        ax.text(p - 0.5, -1.45, str(help_count[p]), ha='center', va='center', fontsize=11.5, color=GREY)
    # legend
    ax.plot(-9.6, -2.6, 'o', ms=14, color=INK)
    ax.text(-9.2, -2.6, 'essential: the day does not make sense without it', ha='left', va='center', fontsize=10.5)
    ax.plot(3.6, -2.6, 'o', ms=12, mfc='white', mec=INK, mew=2.0)
    ax.text(4.0, -2.6, 'helpful: it makes the day easier', ha='left', va='center', fontsize=10.5)
    ax.text(-10.0, -3.4, 'The colour of a dot is the colour of the day it points to. The dots are my own reading of the twelve notes (a judgement, not data); the marks are counted from the eight papers.',
            ha='left', va='center', fontsize=10, color=GREY, style='italic')
    ax.set_title('Which earlier days does each day lean on?  (a missed question: go to the dots in its row)', fontsize=13.5, fontweight='bold', pad=16)
    save(fig_, 'de13_prerequisites')


if __name__ == '__main__':
    want = [int(a) for a in sys.argv[1:]] or sorted(FIGS)
    for k in want:
        FIGS[k]()
