"""Drawing helpers for the Day 11 figures (resistors, op-amps, switches, MOSFET switch, ladders); matplotlib only.

The generic helpers (text, line, arrowhead, setup, box) come from fsm_draw.py, the ground symbol and the capacitor from mos_draw.py.  Every function here only
draws; the numbers that appear in the figures are computed in de11_lib.py and asserted in make_figures_de11.py.
"""
import math

import matplotlib

matplotlib.use('Agg')
from matplotlib.patches import Circle, Polygon, Rectangle                  # noqa: E402

from fsm_draw import INK, BLUE, RED, GREEN, ORANGE, PURPLE, GREY, LBLUE, LRED, LGREEN, LYEL, LGREY, LPURP, text, line, arrowhead, setup, box   # noqa: E402,F401
from mos_draw import gnd as _gnd, capacitor as _capacitor              # noqa: E402


def ground(ax, x, y, width=0.5, color=INK):
    """ground symbol hanging below (x, y)"""
    line(ax, [(x, y), (x, y - 0.15)], color, 1.5)
    for k, w in enumerate((width, width * 0.66, width * 0.33)):
        line(ax, [(x - w / 2, y - 0.15 - 0.09 * k), (x + w / 2, y - 0.15 - 0.09 * k)], color, 1.5)


def dot(ax, x, y, r=0.065, color=INK):
    ax.add_patch(Circle((x, y), r, color=color, zorder=6))


def zigzag(ax, p, q, n=6, amp=0.13, color=INK, lw=1.6, lead=0.18):
    """resistor symbol between p and q (any direction); `lead` is the fraction of the length kept straight at each end"""
    (x0, y0), (x1, y1) = p, q
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -uy, ux
    pts = [(x0, y0), (x0 + ux * lead * L, y0 + uy * lead * L)]
    body = L * (1 - 2 * lead)
    for k in range(n):
        t = lead * L + body * (k + 0.5) / n
        s = amp if k % 2 == 0 else -amp
        pts.append((x0 + ux * t + nx * s, y0 + uy * t + ny * s))
    pts += [(x1 - ux * lead * L, y1 - uy * lead * L), (x1, y1)]
    line(ax, pts, color, lw)


def res(ax, p, q, label=None, side=1, size=9.5, color=INK, off=0.33, **kw):
    """resistor with its label at the side (side = +1 left of the direction of travel, -1 right)"""
    zigzag(ax, p, q, color=color, **kw)
    if label:
        (x0, y0), (x1, y1) = p, q
        L = math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        mx, my = (x0 + x1) / 2 - uy * off * side, (y0 + y1) / 2 + ux * off * side
        text(ax, mx, my, label, size=size, color=color)


def opamp(ax, x, y, w=1.7, h=1.6, size=12):
    """triangle pointing right; (x, y) is the middle of the input side.  Returns the pins."""
    ax.add_patch(Polygon([(x, y + h / 2), (x, y - h / 2), (x + w, y)], closed=True, fc='white', ec=INK, lw=1.8, zorder=4))
    text(ax, x + 0.2, y + h * 0.25, '\u2212', size=size + 2, weight='bold')
    text(ax, x + 0.2, y - h * 0.25, '+', size=size + 2, weight='bold')
    return {'minus': (x, y + h * 0.25), 'plus': (x, y - h * 0.25), 'out': (x + w, y)}


def switch2(ax, x, y, up, label=None, size=9.5, length=0.9, color=INK):
    """a two-way switch whose common terminal is at (x, y), drawn as a lever; up = True throws it to the contact above (V_Ref), False to the contact below (0 V).
    The two contacts are at (x, y + length) and (x, y - length)."""
    dot(ax, x, y + length, 0.06, color)
    dot(ax, x, y - length, 0.06, color)
    dot(ax, x, y, 0.07, color)
    tipx, tipy = x - 0.30, y + (length - 0.16 if up else -(length - 0.16))
    line(ax, [(x, y), (tipx, tipy)], color, 1.8)
    if label:
        text(ax, x - 0.62, y, label, size=size, color=color)


def nmos_h(ax, x, y, kind='n', gate_label='$V_G$', body_label=None, size=10, color=INK, w=1.5):
    """a horizontal MOSFET used as a series switch: drain/source leads left and right at height y, gate above, body below.  (x, y) = centre of the channel.
    Returns the pins.  The arrow is on the SOURCE lead of the n-channel device (pointing out of the channel) and into the channel for a p-channel device."""
    half = w / 2
    gap = 0.16
    line(ax, [(x - half, y), (x - half * 0.45, y), (x - half * 0.45, y + 0.28)], color, 1.9)
    line(ax, [(x + half, y), (x + half * 0.45, y), (x + half * 0.45, y + 0.28)], color, 1.9)
    line(ax, [(x - half * 0.45, y + 0.28), (x + half * 0.45, y + 0.28)], color, 1.9)           # channel
    line(ax, [(x - half * 0.45, y + 0.28 + gap), (x + half * 0.45, y + 0.28 + gap)], color, 1.9)   # gate plate
    line(ax, [(x, y + 0.28 + gap), (x, y + 1.05)], color, 1.9)
    pins = {'L': (x - half, y), 'R': (x + half, y), 'G': (x, y + 1.05), 'B': (x, y + 0.28)}
    if body_label:
        line(ax, [(x, y + 0.28), (x, y - 0.65)], color, 1.2, ls='--')
        text(ax, x, y - 0.9, body_label, size=size - 0.5, color=color)
    text(ax, x + 0.32, y + 1.0, gate_label, size=size, ha='left', color=color)
    return pins


def cap(ax, x, y, h=0.9, w=0.7, color=INK, label=None, size=10):
    """vertical capacitor: top lead at (x, y), bottom lead at (x, y - h)"""
    gap = 0.14
    mid = y - h / 2
    line(ax, [(x, y), (x, mid + gap / 2)], color, 1.6)
    line(ax, [(x - w / 2, mid + gap / 2), (x + w / 2, mid + gap / 2)], color, 2.0)
    line(ax, [(x - w / 2, mid - gap / 2), (x + w / 2, mid - gap / 2)], color, 2.0)
    line(ax, [(x, mid - gap / 2), (x, y - h)], color, 1.6)
    if label:
        text(ax, x + 0.45, mid, label, size=size, ha='left', color=color)


def bit_switch(ax, x, y, name, size=9.5, color=INK):
    """the symbol used for 'the bit name selects V_Ref (1) or 0 V (0)': a small circle with a two-way arrow and the bit name beside it.  Lead enters from above."""
    ax.add_patch(Circle((x, y), 0.17, fc='white', ec=color, lw=1.6, zorder=5))
    line(ax, [(x - 0.07, y - 0.07), (x + 0.07, y + 0.07)], color, 1.4, z=6)
    text(ax, x + 0.42, y, name, size=size, ha='left', color=color)


def spst(ax, x, y, closed=False, label=None, size=9.5, color=INK, drop=0.75):
    """a vertical single-pole single-throw switch: the lead comes from above to the pivot at (x, y); the contact is at (x, y - drop).  Open: the lever points
    away from the contact.  Returns the point of the contact."""
    dot(ax, x, y, 0.06, color)
    dot(ax, x, y - drop, 0.06, color)
    if closed:
        line(ax, [(x, y), (x, y - drop)], color, 1.9)
    else:
        line(ax, [(x, y), (x + 0.34, y - drop * 0.82)], color, 1.9)
    if label:
        text(ax, x - 0.2, y - drop / 2, label, size=size, ha='right', color=color)
    return (x, y - drop)


def node_label(ax, x, y, s, size=9.5, color=INK, ha='left', dx=0.12, dy=0.0, **kw):
    text(ax, x + dx, y + dy, s, size=size, color=color, ha=ha, **kw)
