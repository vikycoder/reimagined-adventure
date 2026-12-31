"""Drawing helpers for the Day 12 figures (memory arrays, bit-field strips, register blocks, pipeline charts); matplotlib only.

The generic helpers (text, line, arrowhead, setup, box, table, the colour names) come from fsm_draw.py.  Every function here only draws; the numbers that
appear in the figures are computed in de12_lib.py and asserted in make_figures_de12.py.
"""
import matplotlib

matplotlib.use('Agg')
from matplotlib.patches import Circle, Polygon, Rectangle                   # noqa: E402

from fsm_draw import INK, BLUE, RED, GREEN, ORANGE, PURPLE, GREY, LBLUE, LRED, LGREEN, LYEL, LGREY, LPURP, text, line, arrowhead, setup, box, table   # noqa: E402,F401

STAGE_FC = {'IF': '#cfe3f7', 'ID': '#d8efd8', 'EX': '#fde9b8', 'MEM': '#f4d3e6', 'WB': '#e1d6f2'}
STAGES = ('IF', 'ID', 'EX', 'MEM', 'WB')


def strip(ax, x, y, fields, unit=0.25, h=0.7, size=9.5, show_bits=True, lw=1.4):
    """A row of bit fields drawn left to right; fields = [(label, bits, fill colour)].  Each box is `unit * bits` wide; the bit count stands above it.
    Returns the x of the right edge."""
    cx = x
    for lab, bits, fc in fields:
        w = unit * bits
        ax.add_patch(Rectangle((cx, y), w, h, fc=fc, ec=INK, lw=lw, zorder=3))
        text(ax, cx + w / 2, y + h / 2, lab, size=size, z=5)
        if show_bits:
            text(ax, cx + w / 2, y + h + 0.17, str(bits), size=size - 1, color=GREY)
        cx += w
    return cx


def memcol(ax, x, y, cells, w=1.5, h=0.42, hl=(), size=9.5, addr_w=0.9, colors=None):
    """A vertical memory drawn downwards from the top edge y; cells = [(address text, content text)].  `hl` = indices that are highlighted (yellow);
    `colors` = {index: fill}.  Returns the list of the centre y of every cell."""
    ys = []
    for k, (a, c) in enumerate(cells):
        yy = y - (k + 1) * h
        fc = (colors or {}).get(k, LYEL if k in hl else 'white')
        ax.add_patch(Rectangle((x, yy), w, h, fc=fc, ec=INK, lw=1.2, zorder=3))
        text(ax, x + w / 2, yy + h / 2, c, size=size, z=5)
        text(ax, x - 0.1, yy + h / 2, a, size=size - 1, ha='right', color=GREY)
        ys.append(yy + h / 2)
    return ys


def reg(ax, x, y, w, h, label, fc=LBLUE, size=10, sub=None, weight='bold'):
    """A register / block drawn with its lower-left corner at (x, y); returns its centre."""
    ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=INK, lw=1.5, zorder=3))
    text(ax, x + w / 2, y + h / 2 + (0.11 if sub else 0), label, size=size, weight=weight, z=5)
    if sub:
        text(ax, x + w / 2, y + h / 2 - 0.17, sub, size=size - 2.5, color=GREY, z=5)
    return (x + w / 2, y + h / 2)


def thick(ax, pts, color=INK, lw=5.0, z=2):
    line(ax, pts, color, lw, z)


def stage_chart(ax, t, labels, x0=0.0, y0=0.0, cw=0.62, rh=0.55, size=8.5, n_cycles=None, show_axis=True, title=None, bubble_fc='#e8e8e8'):
    """A space-time chart of a 5-stage pipeline.  t = list of {stage number: entry cycle} (as returned by de12_lib.schedule), one row per instruction, drawn
    top to bottom.  A stage that is held (the instruction waits in it) is drawn as the stage cell followed by grey 'stall' cells.  Returns the number of cycles."""
    last = max(ti[5] for ti in t)
    ncyc = n_cycles or last
    for i, ti in enumerate(t):
        yy = y0 - i * rh
        text(ax, x0 - 0.12, yy - rh / 2, labels[i], size=size, ha='right')
        for s in range(1, 6):
            start = ti[s]
            end = ti[s + 1] if s < 5 else ti[5] + 1
            for c in range(start, end):
                held = c > start
                fc = bubble_fc if held else STAGE_FC[STAGES[s - 1]]
                ax.add_patch(Rectangle((x0 + (c - 1) * cw, yy - rh), cw, rh, fc=fc, ec=INK, lw=0.9, zorder=3))
                text(ax, x0 + (c - 0.5) * cw, yy - rh / 2, STAGES[s - 1], size=size - (0.5 if len(STAGES[s - 1]) > 2 else 0),
                     color=GREY if held else INK, z=5, style='italic' if held else 'normal')
    if show_axis:
        for c in range(1, ncyc + 1):
            text(ax, x0 + (c - 0.5) * cw, y0 + 0.2, str(c), size=size, color=GREY)
        text(ax, x0 - 0.12, y0 + 0.2, 'cycle', size=size, color=GREY, ha='right')
    if title:
        text(ax, x0 + ncyc * cw / 2, y0 + 0.62, title, size=size + 1.5, weight='bold')
    return ncyc


def inv(ax, x, y, d=1, size=0.5, color=INK, lw=1.6):
    """An inverter symbol (triangle and bubble) centred at (x, y); d = +1 points right, -1 points left.  Returns (input point, output point)."""
    tip = x + d * size * 0.8
    r = 0.09
    ax.add_patch(Polygon([(x - d * size, y - size * 0.8), (x - d * size, y + size * 0.8), (tip, y)], closed=True, fc='white', ec=color, lw=lw, zorder=4))
    ax.add_patch(Circle((tip + d * r, y), r, fc='white', ec=color, lw=lw * 0.85, zorder=5))
    return (x - d * size, y), (tip + d * 2 * r, y)
