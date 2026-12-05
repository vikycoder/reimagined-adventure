"""Matplotlib gate symbols for the Digital Electronics figures (no schemdraw needed).

Every function draws on a matplotlib Axes whose data coordinates are the drawing grid, and returns the connection points, so a figure is
built by placing symbols and joining the returned points with `wire()`.

    ins, out = and_gate(ax, x, y, n=3)      # D-shaped AND, left edge at x, vertical centre y
    ins, out = or_gate(ax, x, y, n=4)       # shield-shaped OR
    a, b     = not_gate(ax, x, y)           # triangle + bubble: (input point, output point)
    pins     = mux_box(ax, x, y, w, h, 4)   # trapezoid multiplexer: dict(ins=[...], out=(..), sel=[...])
    pins     = chip(ax, x, y, w, h, 'title', left=[...], right=[...], bottom=[...])   # labelled rectangle with named pins
    wire(ax, [(x0, y0), (x1, y0), (x1, y1)]);  junction(ax, x, y)
    wave(ax, x0, y0, h, init, edges, t_end)   # a digital waveform
"""
import numpy as np
from matplotlib.patches import Circle, Polygon, Rectangle

from mos_draw import dot, line, text            # noqa: F401  (re-exported for the figure scripts)

INK = '#222222'
BLUE, RED, GREEN, ORANGE, PURPLE, GREY = '#1f77b4', '#d62728', '#2ca02c', '#ff7f0e', '#9467bd', '#666666'
LBLUE, LRED, LGREEN, LYEL, LGREY = '#dbe9f6', '#f8dcdc', '#dff0df', '#fdf1c9', '#eeeeee'


def _poly(ax, pts, fc='white', ec=INK, lw=1.5, z=3):
    ax.add_patch(Polygon(pts, closed=True, fc=fc, ec=ec, lw=lw, zorder=z, joinstyle='round'))


def _ys(y, h, n):
    r = h / 2
    return [y] if n == 1 else list(np.linspace(y + r - r / n, y - r + r / n, n))


def wire(ax, pts, color=INK, lw=1.5, z=2, ls='-'):
    line(ax, pts, color, lw, z, ls)


def junction(ax, x, y, color=INK, r=0.07):
    dot(ax, x, y, color, r)


def bubble(ax, x, y, r=0.085, ec=INK, lw=1.4):
    ax.add_patch(Circle((x + r, y), r, fc='white', ec=ec, lw=lw, zorder=4))
    return x + 2 * r


def and_gate(ax, x, y, n=2, w=1.0, h=0.9, bubbled=False, fc='white', ec=INK, lw=1.5, label=None, size=9):
    r = h / 2
    pts = [(x, y - r), (x, y + r), (x + w - r, y + r)]
    pts += [(x + w - r + r * np.cos(t), y + r * np.sin(t)) for t in np.linspace(np.pi / 2, -np.pi / 2, 28)]
    pts += [(x + w - r, y - r)]
    _poly(ax, pts, fc, ec, lw)
    outx = x + w
    if bubbled:
        outx = bubble(ax, outx, y, ec=ec, lw=lw)
    if label:
        text(ax, x + 0.38 * w, y, label, size=size)
    return [(x, yy) for yy in _ys(y, h, n)], (outx, y)


def or_gate(ax, x, y, n=2, w=1.1, h=0.9, bubbled=False, fc='white', ec=INK, lw=1.5, label=None, size=9):
    r = h / 2
    s = np.linspace(0, 1, 30)
    top = [((1 - t) ** 2 * x + 2 * (1 - t) * t * (x + 0.62 * w) + t ** 2 * (x + w), (1 - t) ** 2 * (y + r) + 2 * (1 - t) * t * (y + r) + t ** 2 * y) for t in s]
    bot = [((1 - t) ** 2 * (x + w) + 2 * (1 - t) * t * (x + 0.62 * w) + t ** 2 * x, (1 - t) ** 2 * y + 2 * (1 - t) * t * (y - r) + t ** 2 * (y - r)) for t in s]
    left = [(x + 2 * (1 - t) * t * 0.34 * w, y - r + 2 * r * t) for t in s]
    _poly(ax, top + bot + left, fc, ec, lw)
    pins = []
    for yy in _ys(y, h, n):
        t = 0.5 + (yy - y) / (2 * r)
        pins.append((x + 2 * (1 - t) * t * 0.34 * w, yy))
    outx = x + w
    if bubbled:
        outx = bubble(ax, outx, y, ec=ec, lw=lw)
    if label:
        text(ax, x + 0.45 * w, y, label, size=size)
    return pins, (outx, y)


def not_gate(ax, x, y, s=0.42, fc='white', ec=INK, lw=1.5):
    _poly(ax, [(x, y - s), (x, y + s), (x + 1.9 * s, y)], fc, ec, lw)
    outx = bubble(ax, x + 1.9 * s, y, ec=ec, lw=lw)
    return (x, y), (outx, y)


def xor_gate(ax, x, y, n=2, w=1.15, h=0.9, fc='white', ec=INK, lw=1.5):
    pins, out = or_gate(ax, x + 0.16, y, n, w - 0.16, h, False, fc, ec, lw)
    r = h / 2
    t = np.linspace(0, 1, 30)
    line(ax, [(x + 2 * (1 - s_) * s_ * 0.34 * (w - 0.16), y - r + 2 * r * s_) for s_ in t], ec, lw)
    return [(px - 0.16, py) for px, py in pins], out


def mux_box(ax, x, y, w, h, n_in, labels=None, out_label='Y', sel_labels=None, taper=0.16, fc='#eef3fb', ec='#1f5fbf', lw=1.6, size=10, title=None,
            sel_len=0.4, sel_colors=None):
    """Trapezoid multiplexer (wide side = data inputs). Returns dict(ins=[...], out=(...), sel=[...]) of connection points
    (`sel` holds the outer ends of the select stubs, which hang below the box)."""
    t = taper * h
    _poly(ax, [(x, y - h / 2), (x, y + h / 2), (x + w, y + h / 2 - t), (x + w, y - h / 2 + t)], fc, ec, lw)
    ys = list(np.linspace(y + h / 2 - h / (2 * n_in), y - h / 2 + h / (2 * n_in), n_in))
    ins = [(x, yy) for yy in ys]
    if labels:
        for (px, py), lb in zip(ins, labels):
            text(ax, px + 0.1, py, lb, ha='left', size=size - 1)
    out = (x + w, y)
    if out_label:
        text(ax, x + w + 0.12, y, out_label, ha='left', size=size)
    sel = []
    if sel_labels:
        k = len(sel_labels)
        for i, lb in enumerate(sel_labels):
            sx = x + w * (i + 1) / (k + 1)
            sy = y - h / 2 + t * (sx - x) / w                      # the bottom edge slopes up to the right
            line(ax, [(sx, sy), (sx, sy - sel_len)], ec, lw)
            sel.append((sx, sy - sel_len))
            if lb:
                text(ax, sx, sy - sel_len - 0.2, lb, va='top', size=size - 1, color=sel_colors[i] if sel_colors else INK)
    if title:
        text(ax, x + w / 2, y + 0.05, title, size=size, weight='bold', color=ec)
    return {'ins': ins, 'out': out, 'sel': sel}


def chip(ax, x, y, w, h, title=None, left=(), right=(), bottom=(), top=(), fc='#f2f2f2', ec='#444444', size=9, title_size=10, pin_len=0.35, lw=1.4,
         left_bubbles=(), right_bubbles=()):
    """Rectangle with named pins; returns {'L': [pt...], 'R': [...], 'B': [...], 'T': [...]} of the OUTER pin end points."""
    ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec, lw=lw, zorder=3))
    res = {'L': [], 'R': [], 'B': [], 'T': []}
    if title:
        text(ax, x + w / 2, y + h / 2, title, size=title_size, weight='bold', z=5)
    for key, names, side in (('L', left, 'L'), ('R', right, 'R')):
        n = len(names)
        for i, nm in enumerate(names):
            yy = y + h - (i + 0.5) * h / n
            xx0, xx1 = (x - pin_len, x) if side == 'L' else (x + w, x + w + pin_len)
            line(ax, [(xx0, yy), (xx1, yy)], ec, lw)
            if nm:
                text(ax, (x + 0.08) if side == 'L' else (x + w - 0.08), yy, nm, ha='left' if side == 'L' else 'right', size=size, z=5)
            res[key].append((xx0 if side == 'L' else xx1, yy))
    for key, names, side in (('B', bottom, 'B'), ('T', top, 'T')):
        n = len(names)
        for i, nm in enumerate(names):
            xx = x + (i + 0.5) * w / n
            yy0, yy1 = (y - pin_len, y) if side == 'B' else (y + h, y + h + pin_len)
            line(ax, [(xx, yy0), (xx, yy1)], ec, lw)
            if nm:
                text(ax, xx, (y + 0.17) if side == 'B' else (y + h - 0.17), nm, size=size, z=5)
            res[key].append((xx, yy0 if side == 'B' else yy1))
    for i in left_bubbles:
        px, py = res['L'][i]
        ax.add_patch(Circle((px + pin_len - 0.07, py), 0.07, fc='white', ec=ec, lw=lw * 0.9, zorder=5))
    for i in right_bubbles:
        px, py = res['R'][i]
        ax.add_patch(Circle((px - pin_len + 0.07, py), 0.07, fc='white', ec=ec, lw=lw * 0.9, zorder=5))
    return res


def arrow(ax, p, q, color=INK, lw=1.5, z=4, style='-|>', ms=10, ls='-'):
    ax.annotate('', xy=q, xytext=p, arrowprops=dict(arrowstyle=style, color=color, lw=lw, shrinkA=0, shrinkB=0, mutation_scale=ms, ls=ls), zorder=z)


def wave(ax, x0, y0, h, init, edges, t_end, tscale=1.0, color=INK, lw=1.8, label=None, label_dx=-0.25, size=10, t_start=0.0):
    """A digital waveform. `init` is the level before the first edge; `edges` = [(time, new level), ...]. Drawn from t_start to t_end."""
    pts = [(x0 + t_start * tscale, y0 + init * h)]
    lvl = init
    for t, v in edges:
        pts.append((x0 + t * tscale, y0 + lvl * h))
        pts.append((x0 + t * tscale, y0 + v * h))
        lvl = v
    pts.append((x0 + t_end * tscale, y0 + lvl * h))
    line(ax, pts, color, lw, 5)
    if label:
        text(ax, x0 + label_dx, y0 + h / 2, label, ha='right', size=size)
