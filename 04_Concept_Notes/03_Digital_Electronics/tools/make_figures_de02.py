"""Regenerates every Day 2 figure in ../figures (prefix de02_).   Needs: matplotlib numpy schemdraw"""
import itertools
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
sys.path.insert(0, HERE)

import matplotlib.pyplot as plt
import schemdraw
import schemdraw.elements as elm
import schemdraw.logic as lg
from fig_helpers import COLORS, Figs

f = Figs(os.path.join(HERE, '..', 'figures'))
C0, C1, C2, C3 = COLORS[0], COLORS[1], COLORS[2], COLORS[3]
ONE, ZERO, HEAD = '#c6dbef', '#f7f7f7', '#d9d9d9'


def new_drawing(fontsize=11):
    d = schemdraw.Drawing(show=False)
    d.config(fontsize=fontsize, unit=1)
    return d


def gate(d, kind, x, y, ins=('A', 'B'), out='Y', title=None, lead=0.5, **kw):
    """Draw a gate at (x, y) with labelled input leads and an output lead; returns the gate."""
    g = kind(**kw).at((x, y)).right()
    d += g
    for i, nm in enumerate(ins, 1):
        if nm:
            d += elm.Line().at(getattr(g, f'in{i}')).left(lead).label(nm, loc='left')
    if out:
        d += elm.Line().at(g.out).right(lead).label(out, loc='right')
    if title:
        d += elm.Label().at((x + 0.9, y + 1.0)).label(title)
    return g


def off(p, dx=0.0, dy=0.0):
    return (p[0] + dx, p[1] + dy)


def wire(d, p, q, shape='z', k=0.5):
    d += lg.Wire(shape, k=k).at(p).right().to(q)


def dot(d, p):
    d += lg.Dot().at(p).right()


def truth_table(ax, header, rows, col_w=None, fs=11, hl=None):
    ax.axis('off')
    cells = [[str(c) for c in r] for r in rows]
    colors = [[(ONE if str(c) == '1' else ZERO) for c in r] for r in rows]
    tab = ax.table(cellText=cells, colLabels=header, cellColours=colors, colColours=[HEAD] * len(header), loc='center', cellLoc='center')
    tab.auto_set_font_size(False)
    tab.set_fontsize(fs)
    tab.scale(1, 1.55)
    for (r, c), cell in tab.get_celld().items():
        cell.set_edgecolor('white')
        if r == 0:
            cell.set_text_props(weight='bold')
    return tab


# ------------------------------------------------------------------ the standard gates
d = new_drawing()
specs = [(lg.Buf, ('A',), 'BUFFER', 'Y = A'), (lg.Not, ('A',), 'NOT', "Y = A'"), (lg.And, ('A', 'B'), 'AND', 'Y = AB'), (lg.Or, ('A', 'B'), 'OR', 'Y = A + B'),
         (lg.Nand, ('A', 'B'), 'NAND', "Y = (AB)'"), (lg.Nor, ('A', 'B'), 'NOR', "Y = (A + B)'"), (lg.Xor, ('A', 'B'), 'XOR', 'Y = A ⊕ B'), (lg.Xnor, ('A', 'B'), 'XNOR', "Y = (A ⊕ B)'")]
for k, (kind, ins, title, expr) in enumerate(specs):
    x, y = (k % 4) * 5.2, -(k // 4) * 3.4
    gate(d, kind, x, y, ins=ins, title=title)
    d += elm.Label().at((x + 0.9, y - 1.05)).label(expr)
d.save(os.path.join(f.out, 'de02_gates.png'), dpi=110, transparent=False)

# ------------------------------------------------------------------ truth table of the two-input gates
fig, ax = plt.subplots(figsize=(7.4, 3.0))
hdr = ['A', 'B', 'AND', 'OR', 'NAND', 'NOR', 'XOR', 'XNOR']
rows = []
for a, b in itertools.product((0, 1), repeat=2):
    rows.append([a, b, a & b, a | b, 1 - (a & b), 1 - (a | b), a ^ b, 1 - (a ^ b)])
truth_table(ax, hdr, rows, fs=12)
f.savefig(fig, 'de02_truth_table')

# ------------------------------------------------------------------ De Morgan: bubble pushing
d = new_drawing()
pairs = [(lg.Nand, {}, lg.Or, {'inputnots': [1, 2]}, "NAND  =  OR with inverted inputs:   (AB)' = A' + B'"),
         (lg.Nor, {}, lg.And, {'inputnots': [1, 2]}, "NOR  =  AND with inverted inputs:   (A + B)' = A'B'"),
         (lg.And, {}, lg.Nor, {'inputnots': [1, 2]}, "AND  =  NOR with inverted inputs:   AB = (A' + B')'"),
         (lg.Or, {}, lg.Nand, {'inputnots': [1, 2]}, "OR  =  NAND with inverted inputs:   A + B = (A'B')'")]
for k, (k1, kw1, k2, kw2, txt) in enumerate(pairs):
    y = -k * 3.3
    gate(d, k1, 0, y, **kw1)
    d += elm.Label().at((5.3, y)).label('≡', fontsize=22)
    gate(d, k2, 7.4, y, **kw2)
    d += elm.Label().at((3.6, y - 1.35)).label(txt, fontsize=10.5)
d.save(os.path.join(f.out, 'de02_demorgan.png'), dpi=110, transparent=False)

# ------------------------------------------------------------------ NOT, AND, OR, XOR from NAND gates only
d = new_drawing()
# NOT
g = lg.Nand().at((2.2, 0)).right()
d += g
d += elm.Line().at((0, 0)).right(0.9).label('A', loc='left')
dot(d, (0.9, 0))
wire(d, (0.9, 0), g.in1, 'z', 0.5)
wire(d, (0.9, 0), g.in2, 'z', 0.5)
d += elm.Line().at(g.out).right(0.5).label('A\'', loc='right')
d += elm.Label().at((2.9, 1.3)).label('NOT')
# AND
ox = 6.6
g1 = lg.Nand().at((ox + 1.2, 0)).right()
d += g1
d += elm.Line().at(g1.in1).left(0.5).label('A', loc='left')
d += elm.Line().at(g1.in2).left(0.5).label('B', loc='left')
g2 = lg.Nand().at((ox + 4.0, 0)).right()
d += g2
dot(d, off(g1.out, 0.4))
d += elm.Line().at(g1.out).to(off(g1.out, 0.4))
wire(d, off(g1.out, 0.4), g2.in1, 'z', 0.5)
wire(d, off(g1.out, 0.4), g2.in2, 'z', 0.5)
d += elm.Line().at(g2.out).right(0.5).label('AB', loc='right')
d += elm.Label().at((ox + 2.7, 1.3)).label('AND')
# OR
ox = 14.0
ga = lg.Nand().at((ox + 1.2, 1.2)).right()
gb = lg.Nand().at((ox + 1.2, -1.2)).right()
gc = lg.Nand().at((ox + 4.2, 0)).right()
[d.add(_g) for _g in (ga, gb, gc,)]
d += elm.Line().at((ox - 0.3, 1.2)).right(0.3).label('A', loc='left')
dot(d, (ox, 1.2))
wire(d, (ox, 1.2), ga.in1, 'z', 0.5); wire(d, (ox, 1.2), ga.in2, 'z', 0.5)
d += elm.Line().at((ox - 0.3, -1.2)).right(0.3).label('B', loc='left')
dot(d, (ox, -1.2))
wire(d, (ox, -1.2), gb.in1, 'z', 0.5); wire(d, (ox, -1.2), gb.in2, 'z', 0.5)
wire(d, ga.out, gc.in1, 'z', 0.5); wire(d, gb.out, gc.in2, 'z', 0.5)
d += elm.Line().at(gc.out).right(0.5).label('A + B', loc='right')
d += elm.Label().at((ox + 2.8, 2.5)).label('OR')
d.save(os.path.join(f.out, '_nand_row1.png'), dpi=110, transparent=False)

d = new_drawing()
# XOR with 4 NAND gates
g1 = lg.Nand().at((2.2, 0)).right()
g2 = lg.Nand().at((5.3, 1.4)).right()
g3 = lg.Nand().at((5.3, -1.4)).right()
g4 = lg.Nand().at((8.6, 0)).right()
[d.add(_g) for _g in (g1, g2, g3, g4,)]
d += elm.Line().at((0, 1.8)).right(0.8).label('A', loc='left')
dot(d, (0.8, 1.8)); wire(d, (0.8, 1.8), g2.in1, 'z', 0.5)
wire(d, (0.8, 1.8), g1.in1, 'z', 0.5)
d += elm.Line().at((0, -1.8)).right(0.8).label('B', loc='left')
dot(d, (0.8, -1.8)); wire(d, (0.8, -1.8), g3.in2, 'z', 0.5)
wire(d, (0.8, -1.8), g1.in2, 'z', 0.5)
d += elm.Line().at(g1.out).right(0.4)
dot(d, off(g1.out, 0.4))
wire(d, off(g1.out, 0.4), g2.in2, 'z', 0.5)
wire(d, off(g1.out, 0.4), g3.in1, 'z', 0.5)
wire(d, g2.out, g4.in1, 'z', 0.5); wire(d, g3.out, g4.in2, 'z', 0.5)
d += elm.Line().at(g4.out).right(0.6).label('A ⊕ B', loc='right')
d += elm.Label().at((5.5, 3.0)).label('XOR from four NAND gates')
d.save(os.path.join(f.out, '_nand_row2.png'), dpi=110, transparent=False)
from PIL import Image
a, b = Image.open(os.path.join(f.out, '_nand_row1.png')).convert('RGB'), Image.open(os.path.join(f.out, '_nand_row2.png')).convert('RGB')
W = max(a.width, b.width)
canvas = Image.new('RGB', (W, a.height + b.height + 10), 'white')
canvas.paste(a, ((W - a.width) // 2, 0)); canvas.paste(b, ((W - b.width) // 2, a.height + 10))
canvas.save(os.path.join(f.out, 'de02_nand_universal.png'))
os.remove(os.path.join(f.out, '_nand_row1.png')); os.remove(os.path.join(f.out, '_nand_row2.png'))

# ------------------------------------------------------------------ two-level forms: AND-OR = NAND-NAND, OR-AND = NOR-NOR
d = new_drawing()
def two_level(d, ox, oy, first, second, title, y_name):
    g1 = first().at((ox + 1.2, oy + 1.0)).right(); g2 = first().at((ox + 1.2, oy - 1.0)).right(); g3 = second().at((ox + 4.0, oy)).right()
    [d.add(_g) for _g in (g1, g2, g3,)]
    for g, (n1, n2) in ((g1, ('A', 'B')), (g2, ('C', 'D'))):
        d += elm.Line().at(g.in1).left(0.5).label(n1, loc='left'); d += elm.Line().at(g.in2).left(0.5).label(n2, loc='left')
    wire(d, g1.out, g3.in1, 'z', 0.5); wire(d, g2.out, g3.in2, 'z', 0.5)
    d += elm.Line().at(g3.out).right(0.5).label(y_name, loc='right')
    d += elm.Label().at((ox + 2.6, oy + 2.35)).label(title)
two_level(d, 0, 0, lg.And, lg.Or, 'AND-OR', 'AB + CD')
d += elm.Label().at((8.3, 0)).label('≡', fontsize=20)
two_level(d, 9.6, 0, lg.Nand, lg.Nand, 'NAND-NAND', 'AB + CD')
two_level(d, 0, -5.0, lg.Or, lg.And, 'OR-AND', '(A + B)(C + D)')
d += elm.Label().at((9.3, -5.0)).label('≡', fontsize=20)
two_level(d, 10.4, -5.0, lg.Nor, lg.Nor, 'NOR-NOR', '(A + B)(C + D)')
d.save(os.path.join(f.out, 'de02_two_level.png'), dpi=110, transparent=False)

# ------------------------------------------------------------------ 2022 Q49: the gate D(A, B) = A + B'
d = new_drawing()
Dg = lambda **kw: lg.Or(inputnots=[2], **kw)
# the gate itself
g = Dg().at((0, 0)).right(); d += g
d += elm.Line().at(g.in1).left(0.5).label('A', loc='left'); d += elm.Line().at(g.in2).left(0.5).label('B', loc='left')
d += elm.Line().at(g.out).right(0.5).label("Y = A + B'", loc='right')
d += elm.Label().at((0.9, 1.3)).label('the gate D')
# NOT  D(0, B)
g = Dg().at((7.0, 0)).right(); d += g
d += elm.Line().at(g.in1).left(0.5).label('0', loc='left'); d += elm.Line().at(g.in2).left(0.5).label('B', loc='left')
d += elm.Line().at(g.out).right(0.5).label("B'", loc='right')
d += elm.Label().at((7.9, 1.3)).label('NOT  =  D(0, B)')
# OR  D(A, D(0, B))
x0 = 14.0
ga = Dg().at((x0 + 1.2, -1.2)).right(); gb = Dg().at((x0 + 4.0, 0.2)).right()
[d.add(_g) for _g in (ga, gb,)]
d += elm.Line().at(ga.in1).left(0.5).label('0', loc='left'); d += elm.Line().at(ga.in2).left(0.5).label('B', loc='left')
d += elm.Line().at(gb.in1).left(0.5).label('A', loc='left')
wire(d, ga.out, gb.in2, 'z', 0.5)
d += elm.Line().at(gb.out).right(0.5).label('A + B', loc='right')
d += elm.Label().at((x0 + 2.8, 1.55)).label('OR  =  D(A, D(0, B))')
d.save(os.path.join(f.out, '_d_row1.png'), dpi=110, transparent=False)

d = new_drawing()
# NOR = D(0, OR)  : OR from two D gates then a third D(0, .)
x0 = 0.0
ga = Dg().at((x0 + 1.2, -1.2)).right(); gb = Dg().at((x0 + 4.0, 0.2)).right(); gc = Dg().at((x0 + 8.2, -0.6)).right()
[d.add(_g) for _g in (ga, gb, gc,)]
d += elm.Line().at(ga.in1).left(0.5).label('0', loc='left'); d += elm.Line().at(ga.in2).left(0.5).label('B', loc='left')
d += elm.Line().at(gb.in1).left(0.5).label('A', loc='left')
wire(d, ga.out, gb.in2, 'z', 0.5)
d += elm.Line().at(gc.in1).left(0.5).label('0', loc='left')
wire(d, gb.out, gc.in2, 'z', 0.5)
d += elm.Line().at(gc.out).right(0.5).label("(A + B)'", loc='right')
d += elm.Label().at((x0 + 5.0, 1.55)).label('NOR  =  D(0, OR)')
# NAND = D(D(0, A), B)
x1 = 15.0
gd = Dg().at((x1 + 1.2, 0.9)).right(); ge = Dg().at((x1 + 4.0, 0.0)).right()
[d.add(_g) for _g in (gd, ge,)]
d += elm.Line().at(gd.in1).left(0.5).label('0', loc='left'); d += elm.Line().at(gd.in2).left(0.5).label('A', loc='left')
wire(d, gd.out, ge.in1, 'z', 0.5)
d += elm.Line().at(ge.in2).left(0.5).label('B', loc='left')
d += elm.Line().at(ge.out).right(0.5).label("(AB)'", loc='right')
d += elm.Label().at((x1 + 2.8, 2.3)).label('NAND  =  D(D(0, A), B)')
# AND = D(0, NAND)
x2 = 24.5
gf = Dg().at((x2 + 1.2, 0.9)).right(); gg = Dg().at((x2 + 4.0, 0.0)).right(); gh = Dg().at((x2 + 8.4, -0.5)).right()
[d.add(_g) for _g in (gf, gg, gh,)]
d += elm.Line().at(gf.in1).left(0.5).label('0', loc='left'); d += elm.Line().at(gf.in2).left(0.5).label('A', loc='left')
wire(d, gf.out, gg.in1, 'z', 0.5)
d += elm.Line().at(gg.in2).left(0.5).label('B', loc='left')
d += elm.Line().at(gh.in1).left(0.5).label('0', loc='left')
wire(d, gg.out, gh.in2, 'z', 0.5)
d += elm.Line().at(gh.out).right(0.5).label('AB', loc='right')
d += elm.Label().at((x2 + 4.2, 2.3)).label('AND  =  D(0, NAND)')
d.save(os.path.join(f.out, '_d_row2.png'), dpi=110, transparent=False)
a, b = Image.open(os.path.join(f.out, '_d_row1.png')).convert('RGB'), Image.open(os.path.join(f.out, '_d_row2.png')).convert('RGB')
W = max(a.width, b.width)
canvas = Image.new('RGB', (W, a.height + b.height + 10), 'white')
canvas.paste(a, ((W - a.width) // 2, 0)); canvas.paste(b, ((W - b.width) // 2, a.height + 10))
canvas.save(os.path.join(f.out, 'de02_pyq_2022q49.png'))
os.remove(os.path.join(f.out, '_d_row1.png')); os.remove(os.path.join(f.out, '_d_row2.png'))

# ------------------------------------------------------------------ 2022 Q27: which options equal x + yz
fig, ax = plt.subplots(figsize=(9.6, 3.6))
hdr = ['x', 'y', 'z', 'x+yz', '(A)\nx+z+xy', '(B)\n(x+y)(x+z)', '(C)\nx+xy+yz', '(D)\nx+xz+xy']
rows = []
for x, y, z in itertools.product((0, 1), repeat=3):
    rows.append([x, y, z, x | (y & z), x | z | (x & y), (x | y) & (x | z), x | (x & y) | (y & z), x | (x & z) | (x & y)])
tab = truth_table(ax, hdr, rows, fs=10.5)
for r, row in enumerate(rows, 1):
    for c in (4, 7):
        if row[c] != row[3]:
            tab[(r, c)].set_facecolor('#fcbba1')
for (r, c), cell in tab.get_celld().items():
    if r == 0:
        cell.set_height(cell.get_height() * 1.5)
ax.set_title('red cells: where an option differs from x + yz.   (B) and (C) never differ', fontsize=10.5)
f.savefig(fig, 'de02_pyq_2022q27')

# ------------------------------------------------------------------ 2025 Q23: the 3-input majority gate
fig = plt.figure(figsize=(11.2, 3.5))
ax = fig.add_axes([0.0, 0.0, 0.36, 1.0])
rows = [[x, y, z, int(x + y + z >= 2)] for x, y, z in itertools.product((0, 1), repeat=3)]
truth_table(ax, ['X', 'Y', 'Z', 'F'], rows, fs=11)
ax.set_title('F = 1 when two or more inputs are 1', fontsize=10.5)
f.savefig(fig, '_maj_table')
d = new_drawing()
g1 = lg.And().at((2.2, 2.0)).right(); g2 = lg.And().at((2.2, 0.0)).right(); g3 = lg.And().at((2.2, -2.0)).right(); go = lg.Or(inputs=3).at((5.6, 0.0)).right()
[d.add(_g) for _g in (g1, g2, g3, go,)]
for g, (a, b) in ((g1, ('X', 'Y')), (g2, ('Y', 'Z')), (g3, ('Z', 'X'))):
    d += elm.Line().at(g.in1).left(0.5).label(a, loc='left'); d += elm.Line().at(g.in2).left(0.5).label(b, loc='left')
wire(d, g1.out, go.in1, 'z', 0.5); wire(d, g2.out, go.in2, 'z', 0.5); wire(d, g3.out, go.in3, 'z', 0.5)
d += elm.Line().at(go.out).right(0.5).label('F = XY + YZ + ZX', loc='right')
d.save(os.path.join(f.out, '_maj_circuit.png'), dpi=110, transparent=False)
a, b = Image.open(os.path.join(f.out, '_maj_table.png')).convert('RGB'), Image.open(os.path.join(f.out, '_maj_circuit.png')).convert('RGB')
H = max(a.height, b.height)
canvas = Image.new('RGB', (a.width + b.width + 30, H), 'white')
canvas.paste(a, (0, (H - a.height) // 2)); canvas.paste(b, (a.width + 30, (H - b.height) // 2))
canvas.save(os.path.join(f.out, 'de02_pyq_2025q23.png'))
os.remove(os.path.join(f.out, '_maj_table.png')); os.remove(os.path.join(f.out, '_maj_circuit.png'))

f.cleanup()
print('figures written to', f.out)
