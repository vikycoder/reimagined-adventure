"""ctl_draw.py: block diagrams and signal-flow graphs on a matplotlib axis (shared by the Control days).

    fig, ax = plt.subplots(figsize=(8, 3.2))
    bd = BD(ax, (0, 8), (0, 3))
    g = bd.block(3, 2, 'G(s)')                  # returns the anchor points l, r, t, b, c
    sm = bd.summer(1.4, 2, signs={'l': '+', 'b': '-'})
    bd.line([(0.2, 2), sm['l']], label='R(s)')
    bd.line([sm['r'], g['l']])

    sg = SFGD(ax, (0, 8), (-2, 2))
    sg.node('a', 1, 0); sg.node('b', 4, 0)
    sg.branch('a', 'b', 'G', rad=0.0)
    sg.branch('b', 'a', '-H', rad=0.5)        # rad > 0 bends a right-to-left branch ABOVE the axis
"""
import numpy as np
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle
from matplotlib.path import Path

LW = 1.5
MINUS = '\u2212'


def _t(text):
    return text.replace('-', MINUS) if isinstance(text, str) and text.strip().startswith('-') else text


class BD:
    """A block-diagram canvas in data coordinates."""

    def __init__(self, ax, xlim, ylim, fs=12):
        self.ax, self.fs = ax, fs
        ax.set_xlim(*xlim)
        ax.set_ylim(*ylim)
        ax.set_aspect('equal')
        ax.axis('off')

    def block(self, x, y, text, w=1.5, h=0.8, fs=None, fc='#eaf1fb'):
        self.ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, fc=fc, ec='k', lw=LW, zorder=3))
        self.ax.text(x, y, text, ha='center', va='center', fontsize=fs or self.fs, zorder=4)
        return dict(l=(x - w / 2, y), r=(x + w / 2, y), t=(x, y + h / 2), b=(x, y - h / 2), c=(x, y))

    def summer(self, x, y, r=0.27, signs=None, fs=None):
        """signs: dict with keys l, t, b, r giving '+' or '-' next to that port."""
        self.ax.add_patch(Circle((x, y), r, fc='white', ec='k', lw=LW, zorder=3))
        d = r * 0.7071
        self.ax.plot([x - d, x + d], [y - d, y + d], 'k', lw=1.0, zorder=4)
        self.ax.plot([x - d, x + d], [y + d, y - d], 'k', lw=1.0, zorder=4)
        off = r + 0.15
        pos = {'l': (x - off - 0.03, y + 0.2), 't': (x + 0.22, y + off + 0.03), 'b': (x + 0.22, y - off - 0.03),
               'r': (x + off + 0.03, y + 0.2)}
        for k, sg in (signs or {}).items():
            px, py = pos[k]
            self.ax.text(px, py, MINUS if sg == '-' else sg, ha='center', va='center', fontsize=fs or self.fs, zorder=4)
        return dict(l=(x - r, y), r=(x + r, y), t=(x, y + r), b=(x, y - r), c=(x, y))

    def dot(self, x, y, r=0.065):
        self.ax.add_patch(Circle((x, y), r, fc='k', ec='k', zorder=5))
        return (x, y)

    def line(self, pts, arrow=True, label=None, lpos=None, fs=None, ha='center', va='bottom', color='k', lw=LW, ls='-'):
        """A polyline through pts with an arrow head on the last segment; label placed at lpos (default: above the first segment)."""
        pts = list(pts)
        xs, ys = zip(*pts)
        if arrow:
            if len(pts) > 2:
                self.ax.plot(xs[:-1], ys[:-1], color=color, lw=lw, ls=ls, zorder=2, solid_capstyle='butt')
            self.ax.annotate('', xy=pts[-1], xytext=pts[-2], zorder=2,
                             arrowprops=dict(arrowstyle='-|>', color=color, lw=lw, ls=ls, shrinkA=0, shrinkB=0, mutation_scale=13))
        else:
            self.ax.plot(xs, ys, color=color, lw=lw, ls=ls, zorder=2)
        if label is not None:
            if lpos is None:
                (x0, y0), (x1, y1) = pts[0], pts[1]
                lpos = ((x0 + x1) / 2, (y0 + y1) / 2 + 0.06)
            self.ax.text(lpos[0], lpos[1], label, ha=ha, va=va, fontsize=fs or self.fs, color=color, zorder=4)

    def text(self, x, y, s, fs=None, ha='center', va='center', **kw):
        self.ax.text(x, y, s, ha=ha, va=va, fontsize=fs or self.fs, zorder=6, **kw)


class SFGD:
    """A signal-flow-graph canvas: nodes are dots, branches are arrows (straight or curved) with the gain written on them."""

    def __init__(self, ax, xlim, ylim, fs=12):
        self.ax, self.fs = ax, fs
        self.pos = {}
        ax.set_xlim(*xlim)
        ax.set_ylim(*ylim)
        ax.set_aspect('equal')
        ax.axis('off')

    def node(self, name, x, y, label=None, lpos='t', r=0.085, fs=None, color='k'):
        self.pos[name] = (x, y)
        self.ax.add_patch(Circle((x, y), r, fc='white', ec=color, lw=LW, zorder=4))
        if label is not None:
            dx, dy = {'t': (0, 0.27), 'b': (0, -0.27), 'l': (-0.27, 0), 'r': (0.27, 0), 'tl': (-0.2, 0.25), 'tr': (0.2, 0.25),
                      'bl': (-0.2, -0.25), 'br': (0.2, -0.25)}[lpos]
            self.ax.text(x + dx, y + dy, label, ha='center', va='center', fontsize=fs or self.fs, zorder=6, color=color)

    def branch(self, u, v, gain, rad=0.0, loff=0.0, fs=None, color='k', lw=LW, lpos=None, ls='-'):
        """Arrow u -> v. rad > 0 bends the curve to the LEFT of the travel direction... see the note in the module doc:
        for a left-to-right branch rad > 0 bends BELOW the chord, and for a right-to-left branch it bends ABOVE."""
        (x1, y1), (x2, y2) = self.pos[u], self.pos[v]
        p = FancyArrowPatch((x1, y1), (x2, y2), connectionstyle=f'arc3,rad={rad}', arrowstyle='-|>', mutation_scale=14,
                            lw=lw, ls=ls, color=color, shrinkA=5.5, shrinkB=5.5, zorder=3)
        self.ax.add_patch(p)
        dx, dy = x2 - x1, y2 - y1
        mx, my = (x1 + x2) / 2 + 0.5 * rad * dy, (y1 + y2) / 2 - 0.5 * rad * dx       # the midpoint of the quadratic Bezier
        n = np.hypot(dx, dy)
        # push the label off the curve, on the side the curve bends to (or above a straight branch)
        if abs(rad) > 1e-9:
            sx, sy = np.sign(rad) * dy / n, -np.sign(rad) * dx / n
        else:
            sx, sy = (-dy / n, dx / n) if dx >= 0 else (dy / n, -dx / n)
            sy = abs(sy) if abs(sx) < 1e-9 else sy
        lx, ly = (lpos if lpos is not None else (mx + (0.2 + loff) * sx, my + (0.2 + loff) * sy))
        self.ax.text(lx, ly, _t(gain), ha='center', va='center', fontsize=fs or self.fs, color=color, zorder=6)

    def selfloop(self, name, gain, side='t', fs=None, color='k', size=0.55, lw=LW):
        """A self-loop drawn as a teardrop above ('t') or below ('b') the node, with the gain written beside it."""
        x, y = self.pos[name]
        k = 1 if side == 't' else -1
        verts = [(x - 0.06, y + k * 0.09), (x - size, y + k * size * 1.65), (x + size, y + k * size * 1.65), (x + 0.06, y + k * 0.09)]
        path = Path(verts, [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4])
        self.ax.add_patch(FancyArrowPatch(path=path, arrowstyle='-|>', mutation_scale=13, lw=lw, color=color,
                                          shrinkA=0, shrinkB=0, zorder=3, fc=color))
        self.ax.text(x, y + k * (size * 1.25 + 0.3), _t(gain), ha='center', va='center', fontsize=fs or self.fs, color=color, zorder=6)

    def text(self, x, y, s, fs=None, ha='center', va='center', **kw):
        self.ax.text(x, y, s, ha=ha, va=va, fontsize=fs or self.fs, zorder=6, **kw)
