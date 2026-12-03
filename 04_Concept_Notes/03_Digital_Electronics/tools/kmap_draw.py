"""Karnaugh-map drawing for the make_figures_deNN.py scripts (matplotlib only).

    from kmap_draw import draw_kmap, legend_lines, setup_axes

Data coordinates: one K-map cell is `cs` x `cs` units, the map's top-left corner is (x0, y0), y grows DOWNWARD (call setup_axes()).
Group loops are drawn as rounded rectangles; a loop that wraps around an edge is cut into pieces that are open on the edge side, so
it looks like it leaves one side of the map and re-enters on the other.
"""
import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt                                  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle         # noqa: E402

G1, G2 = [0, 1], [0, 1, 3, 2]


def layout(n):
    if n == 2:
        return dict(R=2, C=2, rows=G1, cols=G1, rowbits=1, colbits=1)
    if n == 3:
        return dict(R=2, C=4, rows=G1, cols=G2, rowbits=1, colbits=2)
    if n == 4:
        return dict(R=4, C=4, rows=G2, cols=G2, rowbits=2, colbits=2)
    raise ValueError(n)


def position(n, m):
    """(row, column) of local minterm m (first variable = most significant bit)."""
    lay = layout(n)
    cb = lay['colbits']
    return lay['rows'].index(m >> cb), lay['cols'].index(m & ((1 << cb) - 1))


def minterm_at(n, r, c):
    lay = layout(n)
    return (lay['rows'][r] << lay['colbits']) | lay['cols'][c]


def _interval(idxs, n):
    idxs = set(idxs)
    k = len(idxs)
    if k == n:
        return 0, n
    for s in range(n):
        if {(s + i) % n for i in range(k)} == idxs:
            return s, k
    raise ValueError(f'not a cyclic interval: {sorted(idxs)} on a cycle of {n}')


def _pieces(s, k, n):
    """Split the cyclic interval [s, s + k) into drawable pieces (start, length, open_before, open_after)."""
    if s + k <= n:
        return [(s, k, False, False)]
    return [(s, n - s, False, True), (0, s + k - n, True, False)]


def _draw_piece(ax, x, y, w, h, color, ls, lw, open_l, open_r, open_t, open_b, inset, alpha=0.14):
    x1, y1, x2, y2 = x + inset, y + inset, x + w - inset, y + h - inset
    if not (open_l or open_r or open_t or open_b):
        ax.add_patch(Rectangle((x1, y1), x2 - x1, y2 - y1, fc=color, ec='none', alpha=alpha, zorder=1))
        ax.add_patch(FancyBboxPatch((x1, y1), x2 - x1, y2 - y1, boxstyle='round,pad=0,rounding_size=0.2', fc='none', ec=color, lw=lw, ls=ls, zorder=3))
        return
    if open_l:
        x1 = x
    if open_r:
        x2 = x + w
    if open_t:
        y1 = y
    if open_b:
        y2 = y + h
    ax.add_patch(Rectangle((x1, y1), x2 - x1, y2 - y1, fc=color, ec='none', alpha=alpha, zorder=1))
    sides = []
    if not open_t:
        sides.append(((x1, y1), (x2, y1)))
    if not open_b:
        sides.append(((x1, y2), (x2, y2)))
    if not open_l:
        sides.append(((x1, y1), (x1, y2)))
    if not open_r:
        sides.append(((x2, y1), (x2, y2)))
    for a, b in sides:
        ax.plot([a[0], b[0]], [a[1], b[1]], color=color, lw=lw, ls=ls, solid_capstyle='round', dash_capstyle='round', zorder=3)
    # small chevrons on the open sides show that the loop continues on the opposite edge of the map
    ym, xm = (y1 + y2) / 2, (x1 + x2) / 2
    for flag, (px, py, mk) in ((open_l, (x1 - 0.07, ym, '<')), (open_r, (x2 + 0.07, ym, '>')), (open_t, (xm, y1 - 0.07, '^')), (open_b, (xm, y2 + 0.07, 'v'))):
        if flag:
            ax.plot([px], [py], marker=mk, ms=4.5, color=color, zorder=4, clip_on=False)


def draw_kmap(ax, n, values=None, groups=(), x0=0.0, y0=0.0, cs=1.0, names=None, offset=0, show_index=True, default=0,
              fs_val=13, fs_idx=6.5, fs_head=9.5, corner=True, bad=(), bad_color='#c0392b', head_color='#222', cell_fill=None, bold=1):
    """Draw an n-variable (2, 3 or 4) map.

    values : {global minterm: 0 | 1 | 'X'}   (None draws the empty layout; missing entries show `default`)
    groups : [{'cells': [global minterms], 'color': '#..', 'ls': '-', 'lw': 2.2}]   cells must form a legal (cyclic) rectangle
    offset : added to the printed/looked-up minterm numbers (use 16 for the A = 1 layer of a 5-variable map)
    bad    : global minterms drawn with a red outline (for "this cell is wrong" pictures)
    Returns the bounding box (xmin, ymin, xmax, ymax) of the drawn map including its headers.
    """
    lay = layout(n)
    R, C, rb, cb = lay['R'], lay['C'], lay['rowbits'], lay['colbits']
    names = names or 'ABCDE'[:n]
    for r in range(R):
        for c in range(C):
            m = minterm_at(n, r, c)
            g = offset + m
            v = None if values is None else values.get(g, default)
            fc = 'white'
            if cell_fill and g in cell_fill:
                fc = cell_fill[g]
            elif v == bold:
                fc = '#f3f7fd'
            elif v == 'X':
                fc = '#f4f4f4'
            ax.add_patch(Rectangle((x0 + c * cs, y0 + r * cs), cs, cs, fc=fc, ec='#555', lw=0.9, zorder=0))
            if v is not None:
                col = '#111' if v == bold else ('#777' if v == 'X' else '#aaa')
                ax.text(x0 + (c + 0.5) * cs, y0 + (r + 0.56) * cs, str(v), ha='center', va='center', fontsize=fs_val, color=col, fontweight='bold' if v == bold else 'normal', zorder=5)
            if show_index:
                ax.text(x0 + c * cs + 0.12 * cs, y0 + r * cs + 0.2 * cs, str(g), ha='left', va='center', fontsize=fs_idx, color='#777', zorder=5,
                        bbox=dict(boxstyle='square,pad=0.1', fc='white', ec='none', alpha=0.8))
            if g in bad:
                ax.add_patch(Rectangle((x0 + c * cs + 0.04, y0 + r * cs + 0.04), cs - 0.08, cs - 0.08, fc='none', ec=bad_color, lw=2.0, zorder=6))
    # headers (Gray code)
    for c in range(C):
        ax.text(x0 + (c + 0.5) * cs, y0 - 0.36 * cs, format(lay['cols'][c], f'0{cb}b'), ha='center', va='center', fontsize=fs_head, color=head_color)
    for r in range(R):
        ax.text(x0 - 0.27 * cs, y0 + (r + 0.5) * cs, format(lay['rows'][r], f'0{rb}b'), ha='right', va='center', fontsize=fs_head, color=head_color)
    if corner:
        ax.text(x0 - 0.27 * cs, y0 - 0.36 * cs, f'{names[:rb]} \\ {names[rb:]}', ha='right', va='center', fontsize=fs_head - 0.5, color='#555', style='italic')
    # group loops
    for gi, gr in enumerate(groups):
        cells = [m - offset for m in gr['cells'] if 0 <= m - offset < (1 << n)]
        if not cells:
            continue
        pos = [position(n, m) for m in cells]
        rs, cs_ = {p[0] for p in pos}, {p[1] for p in pos}
        assert len(rs) * len(cs_) == len(set(cells)), f'group {gr["cells"]} is not a rectangle on the map'
        rs0, rk = _interval(rs, R)
        cs0, ck = _interval(cs_, C)
        inset = gr.get('inset', 0.09 + 0.055 * (gi % 3)) * cs
        for (rstart, rlen, rob, roa) in _pieces(rs0, rk, R):
            for (cstart, clen, cob, coa) in _pieces(cs0, ck, C):
                _draw_piece(ax, x0 + cstart * cs, y0 + rstart * cs, clen * cs, rlen * cs, gr['color'], gr.get('ls', '-'), gr.get('lw', 2.2), cob, coa, rob, roa, inset)
    return (x0 - 0.9 * cs, y0 - 0.55 * cs, x0 + C * cs, y0 + R * cs)


def legend_lines(ax, x, y, entries, fs=9, dy=0.42, line=0.55, gap=0.15):
    """entries: [(color, ls, text)] -> a coloured line sample followed by the text, one per row, top-left at (x, y)."""
    for i, (color, ls, text) in enumerate(entries):
        yy = y + i * dy
        if color is not None:
            ax.plot([x, x + line], [yy, yy], color=color, lw=2.4, ls=ls, solid_capstyle='round', dash_capstyle='round')
        ax.text(x + line + gap if color is not None else x, yy, text, ha='left', va='center', fontsize=fs, color='#222')


def setup_axes(width, height, scale=0.62, dpi=170):
    """A figure whose axes use data units of one K-map cell; y grows downward."""
    fig, ax = plt.subplots(figsize=(width * scale, height * scale), dpi=dpi)
    ax.set_xlim(0, width)
    ax.set_ylim(height, 0)
    ax.set_aspect('equal')
    ax.axis('off')
    fig.subplots_adjust(left=0, right=1, top=1, bottom=0)
    return fig, ax
