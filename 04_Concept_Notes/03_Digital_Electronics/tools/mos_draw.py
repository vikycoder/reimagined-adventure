"""Small matplotlib helpers for drawing transistor-level schematics (used by make_figures_de04.py).

The MOSFET is drawn vertically: the gate lead comes in from the LEFT, the two channel terminals leave on the RIGHT, one at the top (T) and one at
the bottom (B).  In a pull-up network the top terminal is the source of the pMOS (towards VDD); in a pull-down network the bottom terminal is the
source of the nMOS (towards ground).  Two symbol styles are supported:
    'bubble'  a small circle on the gate of a pMOS (the usual digital convention; 2019 Q14, 2019 Q15 use it)
    'arrow'   no bubble; an arrow on the source lead, pointing INTO the channel for a p-channel device and AWAY from it for an n-channel device
              (2026 Q20 uses it)
"""
import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt                       # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle   # noqa: E402

NMOS_C = '#b3261e'      # nMOS and the pull-down network
PMOS_C = '#1f5fbf'      # pMOS and the pull-up network
WIRE_C = '#222222'
GRID_C = '#888888'
FONT = 11


def line(ax, pts, color=WIRE_C, lw=1.6, z=2, ls='-'):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=color, lw=lw, solid_capstyle='round', solid_joinstyle='round', zorder=z, ls=ls)


def dot(ax, x, y, color=WIRE_C, r=0.09):
    ax.add_patch(Circle((x, y), r, color=color, zorder=6))


def text(ax, x, y, s, ha='center', va='center', size=FONT, color='#111111', weight='normal', style='normal', z=8, **kw):
    ax.text(x, y, s, ha=ha, va=va, fontsize=size, color=color, fontweight=weight, fontstyle=style, zorder=z, **kw)


def mos(ax, x, y, kind, gate=None, name=None, style='bubble', color=None, lw=1.9, gate_size=FONT, name_dx=0.18):
    """A vertical MOSFET centred at (x, y). Returns {'G': .., 'T': .., 'B': ..} with the lead end points."""
    color = color or (NMOS_C if kind == 'n' else PMOS_C)
    xp, xc, xt = x - 0.30, x - 0.12, x + 0.55      # gate plate, channel, terminal column
    line(ax, [(xp, y - 0.5), (xp, y + 0.5)], color, lw)                                    # gate plate
    for y0, y1 in [(y + 0.5, y + 0.3), (y + 0.15, y - 0.15), (y - 0.3, y - 0.5)]:          # broken channel (enhancement type)
        line(ax, [(xc, y0), (xc, y1)], color, lw)
    line(ax, [(xc, y + 0.4), (xt, y + 0.4), (xt, y + 1.0)], color, lw)                     # top terminal
    line(ax, [(xc, y - 0.4), (xt, y - 0.4), (xt, y - 1.0)], color, lw)                     # bottom terminal
    if kind == 'p' and style == 'bubble':
        r = 0.11
        ax.add_patch(Circle((xp - r, y), r, fill=False, ec=color, lw=lw * 0.8, zorder=4))
        line(ax, [(x - 1.0, y), (xp - 2 * r, y)], color, lw)
    else:
        line(ax, [(x - 1.0, y), (xp, y)], color, lw)
    if style == 'arrow':
        if kind == 'n':      # source at the bottom: the arrow points away from the channel
            ax.annotate('', xy=(xt - 0.03, y - 0.4), xytext=(xc + 0.22, y - 0.4),
                        arrowprops=dict(arrowstyle='-|>', color=color, lw=lw * 0.7, mutation_scale=11, shrinkA=0, shrinkB=0), zorder=6)
        else:                # source at the top: the arrow points into the channel
            ax.annotate('', xy=(xc + 0.03, y + 0.4), xytext=(xt - 0.22, y + 0.4),
                        arrowprops=dict(arrowstyle='-|>', color=color, lw=lw * 0.7, mutation_scale=11, shrinkA=0, shrinkB=0), zorder=6)
    if gate is not None:
        text(ax, x - 1.06, y, gate, ha='right', size=gate_size, color=color, weight='bold')
    if name is not None:
        text(ax, xt + name_dx, y, name, ha='left', size=gate_size - 1, color=color)
    return {'G': (x - 1.0, y), 'T': (xt, y + 1.0), 'B': (xt, y - 1.0)}


def vdd(ax, x, y, width=0.9, label='$V_{DD}$'):
    line(ax, [(x - width / 2, y), (x + width / 2, y)], WIRE_C, 2.4)
    text(ax, x, y + 0.28, label, size=FONT)


def gnd(ax, x, y, width=0.9):
    for i, w in enumerate((width, width * 0.66, width * 0.33)):
        line(ax, [(x - w / 2, y - i * 0.16), (x + w / 2, y - i * 0.16)], WIRE_C, 2.0)


def box(ax, x0, y0, x1, y1, color, label=None, alpha=0.10, label_pos='tl', size=FONT - 1):
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=color, ec=color, alpha=alpha, lw=0, zorder=0))
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc='none', ec=color, lw=1.0, ls='--', zorder=1))
    if label and label_pos == 'rc':                       # right edge, vertically centred, may have several lines
        text(ax, x1 - 0.15, (y0 + y1) / 2, label, ha='right', va='center', size=size, color=color, weight='bold', linespacing=1.25)
    elif label:
        lx = x0 + 0.12 if label_pos.endswith('l') else x1 - 0.12
        ly = y1 - 0.2 if label_pos.startswith('t') else y0 + 0.2
        text(ax, lx, ly, label, ha='left' if label_pos.endswith('l') else 'right', va='center', size=size, color=color, weight='bold')


def block(ax, x, y, w, h, label, fc='#f2f2f2', ec='#444444', size=FONT):
    """A labelled rectangle centred at (x, y)."""
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle='round,pad=0.02,rounding_size=0.12', fc=fc, ec=ec, lw=1.3, zorder=3))
    text(ax, x, y, label, size=size)


def inverter(ax, x, y, size=0.5, label=None):
    """A triangle-and-bubble inverter symbol pointing right, centred at (x, y); returns (input point, output point)."""
    ax.add_patch(Polygon([(x - size, y - size * 0.8), (x - size, y + size * 0.8), (x + size * 0.8, y)], closed=True, fc='white', ec=WIRE_C, lw=1.5, zorder=3))
    ax.add_patch(Circle((x + size * 0.8 + 0.09, y), 0.09, fc='white', ec=WIRE_C, lw=1.3, zorder=4))
    if label:
        text(ax, x - size * 0.25, y, label, size=FONT - 2)
    return (x - size, y), (x + size * 0.8 + 0.18, y)


def capacitor(ax, x, y, h=0.9, w=0.7, color=WIRE_C):
    """A vertical capacitor centred at (x, y) with leads of total height h; returns (top, bottom) points."""
    line(ax, [(x, y + h / 2), (x, y + 0.12)], color, 1.8)
    line(ax, [(x - w / 2, y + 0.12), (x + w / 2, y + 0.12)], color, 2.4)
    line(ax, [(x - w / 2, y - 0.12), (x + w / 2, y - 0.12)], color, 2.4)
    line(ax, [(x, y - 0.12), (x, y - h / 2)], color, 1.8)
    return (x, y + h / 2), (x, y - h / 2)


def setup(ax, xlim, ylim, title=None, title_size=FONT + 1):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect('equal')
    ax.axis('off')
    if title:
        ax.set_title(title, fontsize=title_size, fontweight='bold', pad=6)
