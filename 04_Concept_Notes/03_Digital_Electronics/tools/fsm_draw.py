"""Drawing helpers for the Day 10 figures (state diagrams, tables, waveform lanes, small block diagrams); matplotlib only.

    d = Diagram(ax)                       # a state diagram on a matplotlib Axes (data coordinates = the drawing grid)
    d.state('S0', x, y, sub='00')         # circle; `sub` is a second line (the code or the output of a Moore state)
    d.arrow('S0', 'S1', '1/0', rad=0.0)   # arrow between two states; rad > 0 bows it to the right of the direction of travel
    d.loop('S0', '0/0', angle=90)         # self-loop outside the circle at the given polar angle

    table(ax, x, y, col_w, rows, ...)     # ruled text table
    lane(ax, wave, t0, t1, x0, y0, h, tsc, color)   # one step waveform; wave = [(t, v), ...] from the event simulator

Every figure script asserts the numbers it draws against the machines of de10_lib.py (the same ones verify_de10.py uses).
"""
import math

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt                                              # noqa: E402
from matplotlib.patches import Circle, FancyArrowPatch, PathPatch, Rectangle, Polygon   # noqa: E402
from matplotlib.path import Path                                             # noqa: E402

INK = '#222222'
BLUE, RED, GREEN, ORANGE, PURPLE, GREY = '#1f5fbf', '#b3261e', '#2e7d32', '#d9730d', '#7b3fa0', '#777777'
LBLUE, LRED, LGREEN, LYEL, LGREY, LPURP = '#dbe9f6', '#f8dcdc', '#dff0df', '#fdf1c9', '#eeeeee', '#ece0f4'


def text(ax, x, y, s, ha='center', va='center', size=10, color=INK, weight='normal', style='normal', z=8, **kw):
    return ax.text(x, y, s, ha=ha, va=va, fontsize=size, color=color, fontweight=weight, fontstyle=style, zorder=z, **kw)


def line(ax, pts, color=INK, lw=1.5, z=3, ls='-'):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=color, lw=lw, solid_capstyle='round', solid_joinstyle='round', zorder=z, ls=ls)


def arrowhead(ax, p, q, color=INK, lw=1.5, ms=11, z=5, ls='-'):
    """arrow from p to q (head at q)"""
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle='-|>', mutation_scale=ms, color=color, lw=lw, shrinkA=0, shrinkB=0, zorder=z, linestyle=ls))


def setup(ax, xlim, ylim, title=None, size=12.5):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect('equal')
    ax.axis('off')
    if title:
        ax.text((xlim[0] + xlim[1]) / 2, ylim[1] - 0.15, title, ha='center', va='top', fontsize=size, fontweight='bold', color=INK)


def box(ax, x, y, w, h, label=None, fc='#f3f3f3', ec='#444444', size=10, lw=1.4, weight='normal', color=INK, z=2):
    ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec, lw=lw, zorder=z))
    if label:
        text(ax, x + w / 2, y + h / 2, label, size=size, weight=weight, color=color)


def table(ax, x, y, col_w, rows, row_h=0.55, header=True, size=9.5, fills=None, aligns=None, bold_rows=(), colors=None):
    """Ruled text table; `rows` is a list of lists of strings; (x, y) is the top-left corner.  Returns the y of the bottom edge."""
    total_w = sum(col_w)
    for r, row in enumerate(rows):
        yy = y - r * row_h
        if fills and fills.get(r):
            ax.add_patch(Rectangle((x, yy - row_h), total_w, row_h, fc=fills[r], ec='none', zorder=1))
        cx = x
        for c, cell in enumerate(row):
            al = aligns[c] if aligns else 'left'
            tx = cx + 0.1 if al == 'left' else (cx + col_w[c] / 2 if al == 'center' else cx + col_w[c] - 0.1)
            col = (colors or {}).get((r, c), INK)
            text(ax, tx, yy - row_h / 2, cell, ha=al, size=size, weight='bold' if ((header and r == 0) or r in bold_rows) else 'normal', color=col, z=5)
            cx += col_w[c]
        line(ax, [(x, yy - row_h), (x + total_w, yy - row_h)], '#999999' if r else '#333333', 0.9 if r else 1.3, 2)
    line(ax, [(x, y), (x + total_w, y)], '#333333', 1.3, 2)
    return y - len(rows) * row_h


class Diagram:
    """A state diagram: circles, arrows between them, self-loops.  The arrows are drawn from rim to rim."""

    def __init__(self, ax, r=0.5):
        self.ax = ax
        self.r = r
        self.pos = {}
        self.rad = {}

    def state(self, name, x, y, label=None, sub=None, r=None, fc='white', ec=INK, lw=1.8, size=11, sub_size=8.6, double=False, color=INK, ls='-'):
        r = r or self.r
        self.pos[name] = (x, y)
        self.rad[name] = r
        self.ax.add_patch(Circle((x, y), r, fc=fc, ec=ec, lw=lw, zorder=4, linestyle=ls))
        if double:
            self.ax.add_patch(Circle((x, y), r * 0.82, fc='none', ec=ec, lw=lw * 0.8, zorder=4))
        lab = name if label is None else label
        if sub is None:
            text(self.ax, x, y, lab, size=size, weight='bold', color=color)
        else:
            text(self.ax, x, y + r * 0.22, lab, size=size, weight='bold', color=color)
            text(self.ax, x, y - r * 0.36, sub, size=sub_size, color=GREY if color == INK else color)

    def _rim(self, name, theta):
        x, y = self.pos[name]
        r = self.rad[name]
        return (x + r * math.cos(theta), y + r * math.sin(theta))

    def arrow(self, a, b, label=None, rad=0.0, color=INK, lw=1.5, label_t=0.5, label_off=0.0, size=9.5, ls='-', ms=11, weight='normal', label_color=None, label_dx=0.0, label_dy=0.0):
        """arrow from state a to state b; the curve bows to the right of the direction of travel when rad > 0"""
        (xa, ya), (xb, yb) = self.pos[a], self.pos[b]
        th = math.atan2(yb - ya, xb - xa)
        bend = math.atan(2 * rad)
        pa = self._rim(a, th - bend)
        pb = self._rim(b, th + math.pi + bend)
        self.ax.add_patch(FancyArrowPatch(pa, pb, connectionstyle=f'arc3,rad={rad}', arrowstyle='-|>', mutation_scale=ms, color=color, lw=lw, shrinkA=0, shrinkB=0, zorder=5, linestyle=ls))
        if label:
            dx, dy = pb[0] - pa[0], pb[1] - pa[1]
            c = ((pa[0] + pb[0]) / 2 + rad * dy, (pa[1] + pb[1]) / 2 - rad * dx)             # the control point of the quadratic curve
            t = label_t
            mx = (1 - t) ** 2 * pa[0] + 2 * t * (1 - t) * c[0] + t ** 2 * pb[0]
            my = (1 - t) ** 2 * pa[1] + 2 * t * (1 - t) * c[1] + t ** 2 * pb[1]
            n = math.hypot(dx, dy) or 1
            nx, ny = dy / n, -dx / n                                                           # unit normal to the right of the travel direction
            mag = label_off if label_off else 0.2                                               # distance from the curve, on its outer side
            off = mag if rad >= 0 else -mag
            text(self.ax, mx + nx * off + label_dx, my + ny * off + label_dy, label, size=size, color=label_color or color, weight=weight, z=9)
        return pa, pb

    def loop(self, a, label=None, angle=90, color=INK, lw=1.5, size=9.5, h=0.62, spread=32, ms=11, label_gap=0.16, weight='normal', label_color=None, label_dx=0.0, label_dy=0.0):
        x, y = self.pos[a]
        r = self.rad[a]
        a1, a2 = math.radians(angle - spread), math.radians(angle + spread)
        p0 = (x + r * math.cos(a1), y + r * math.sin(a1))
        p3 = (x + r * math.cos(a2), y + r * math.sin(a2))
        k = r + h
        c1 = (x + k * math.cos(math.radians(angle - spread * 0.55)), y + k * math.sin(math.radians(angle - spread * 0.55)))
        c2 = (x + k * math.cos(math.radians(angle + spread * 0.55)), y + k * math.sin(math.radians(angle + spread * 0.55)))
        path = Path([p0, c1, c2, p3], [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4])
        self.ax.add_patch(FancyArrowPatch(path=path, arrowstyle='-|>', mutation_scale=ms, color=color, lw=lw, shrinkA=0, shrinkB=0, zorder=5))
        if label:
            th = math.radians(angle)
            top = r + h * 0.78 + label_gap
            text(self.ax, x + top * math.cos(th) + label_dx, y + top * math.sin(th) + label_dy, label, size=size, color=label_color or color, weight=weight, z=9)

    def start(self, a, side='left', length=0.7, color=INK):
        """the arrow that marks the initial state"""
        x, y = self.pos[a]
        r = self.rad[a]
        dx, dy = {'left': (-1, 0), 'right': (1, 0), 'top': (0, 1), 'bottom': (0, -1)}[side]
        arrowhead(self.ax, (x + dx * (r + length), y + dy * (r + length)), (x + dx * r, y + dy * r), color, 1.5)


def lane(ax, wave, t0, t1, x0, y0, h, tsc, color=INK, lw=2.0, label=None, label_dx=-0.15, size=10, z=4):
    """draw the part t0 .. t1 of `wave` as a step waveform whose time t is at x0 + (t - t0) * tsc; the low level is y0, the high level y0 + h"""
    def v_at(t):
        v = wave[0][1]
        for tt, vv in wave:
            if tt <= t:
                v = vv
            else:
                break
        return v
    pts = [(x0, y0 + h * v_at(t0))]
    for tt, vv in wave:
        if t0 < tt <= t1:
            pts.append((x0 + (tt - t0) * tsc, pts[-1][1]))
            pts.append((x0 + (tt - t0) * tsc, y0 + h * vv))
    pts.append((x0 + (t1 - t0) * tsc, pts[-1][1]))
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=color, lw=lw, solid_joinstyle='miter', zorder=z)
    if label:
        text(ax, x0 + label_dx, y0 + h / 2, label, ha='right', size=size, weight='bold', color=color)


def v_at(wave, t):
    v = wave[0][1]
    for tt, vv in wave:
        if tt <= t:
            v = vv
        else:
            break
    return v


def flipflop(ax, x, y, w=1.3, h=1.5, label='D', qbar=False, title=None, size=10, fc='#fafafa', clk_label=None):
    """a D-type flip-flop box with a clock triangle; returns the pin positions"""
    ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=INK, lw=1.6, zorder=3))
    d = (x, y + h * 0.74)
    q = (x + w, y + h * 0.74)
    qn = (x + w, y + h * 0.26)
    ck = (x, y + h * 0.26)
    text(ax, x + 0.13, d[1], label, ha='left', size=size, weight='bold')
    text(ax, x + w - 0.13, q[1], 'Q', ha='right', size=size, weight='bold')
    if qbar:
        text(ax, x + w - 0.13, qn[1], "Q'", ha='right', size=size, weight='bold')
    ax.add_patch(Polygon([(x, ck[1] - 0.14), (x + 0.22, ck[1]), (x, ck[1] + 0.14)], closed=True, fc='white', ec=INK, lw=1.3, zorder=4))
    if title:
        text(ax, x + w / 2, y + h + 0.2, title, size=9, color=GREY)
    return dict(D=d, Q=q, QN=qn, CK=ck)


def draw_machine(ax, m, pos, names=None, subs=None, rads=None, loops=None, hl=(), r=0.5, fills=None, size=9.5, state_size=11, label_off=None, label_t=None,
                 hl_color=RED, main=(), main_color=BLUE, lw=1.5, start=None, start_side='left', double=(), label_dxy=None, plain=INK, dashed=(), in_label=None, out_label=None):
    """Draw every arrow of the machine `m` (a Machine of de10_lib) with the state positions `pos` = {state: (x, y)}.
    Mealy arrows are labelled input/output, Moore arrows input; arrows with the same source and destination share one label.
    `hl` is a set of (state, input) arrows drawn in red, `main` a set drawn in blue; `rads` = {(s, t): rad}; `loops` = {s: angle in degrees}."""
    names = names or {}
    subs = subs or {}
    rads = rads or {}
    loops = loops or {}
    fills = fills or {}
    label_off = label_off or {}
    label_t = label_t or {}
    label_dxy = label_dxy or {}
    d = Diagram(ax, r)
    for s in m.states:
        x, y = pos[s]
        fc, ec = fills.get(s, ('white', INK)) if isinstance(fills.get(s, None), tuple) else ('white', INK)
        d.state(s, x, y, names.get(s, str(s)), sub=subs.get(s), fc=fc, ec=ec, size=state_size, double=(s in double), ls='--' if s in dashed else '-')
    groups = {}
    for s in m.states:
        for x in range(m.n_in):
            t = m.delta[(s, x)]
            xl = in_label(x) if in_label else str(x)
            lab = f'{xl}/{out_label(m.out[(s, x)]) if out_label else m.out[(s, x)]}' if m.kind == 'mealy' else xl
            groups.setdefault((s, t), []).append((x, lab))
    for (s, t), items in groups.items():
        lab = '\n'.join(l for _, l in items) if len(items) > 1 and m.kind == 'mealy' else ', '.join(l for _, l in items)
        is_hl = any((s, x) in hl for x, _ in items)
        is_main = any((s, x) in main for x, _ in items)
        col = hl_color if is_hl else (main_color if is_main else plain)
        wt = 'bold' if (is_hl or is_main) else 'normal'
        if s == t:
            ang = loops.get(s, 90)
            d.loop(s, lab, ang, color=col, size=size, weight=wt, lw=lw + (0.4 if (is_hl or is_main) else 0), label_dx=label_dxy.get((s, t), (0, 0))[0], label_dy=label_dxy.get((s, t), (0, 0))[1])
        else:
            rad = rads.get((s, t), -0.28 if (t, s) in groups else 0.0)
            d.arrow(s, t, lab, rad=rad, color=col, lw=lw + (0.4 if (is_hl or is_main) else 0), size=size, weight=wt, label_off=label_off.get((s, t), 0.0),
                    label_t=label_t.get((s, t), 0.5), label_dx=label_dxy.get((s, t), (0, 0))[0], label_dy=label_dxy.get((s, t), (0, 0))[1])
    if start is not None:
        d.start(start, start_side)
    return d
