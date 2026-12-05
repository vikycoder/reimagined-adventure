"""Regenerates every Day 5 figure in ../figures (prefix de05_).   Needs: matplotlib schemdraw
Every timing in the figures comes from arith_lib.py (gate-level netlists, longest-path analysis and event-driven simulation): nothing is typed in by hand.
"""
import itertools
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
sys.path.insert(0, HERE)

import matplotlib                                                     # noqa: E402

matplotlib.use('Agg')
import matplotlib.pyplot as plt                                       # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle, Wedge   # noqa: E402
import schemdraw                                                      # noqa: E402
import schemdraw.elements as elm                                      # noqa: E402
import schemdraw.logic as lg                                          # noqa: E402

from fig_helpers import COLORS, Figs                                  # noqa: E402
import arith_lib as L                                                 # noqa: E402
from mos_draw import line, dot, text, box, block, setup               # noqa: E402

f = Figs(os.path.join(HERE, '..', 'figures'))
BLUE, RED, GREEN, ORANGE, PURPLE, GREY = COLORS[0], COLORS[1], COLORS[2], COLORS[3], COLORS[4], '#666666'
LBLUE, LRED, LGREEN, LYEL, LGREY = '#dbe9f6', '#f8dcdc', '#dff0df', '#fdf1c9', '#eeeeee'


def arrow(ax, p, q, color='#222222', lw=1.6, z=4, style='-|>', ms=11, ls='-'):
    ax.annotate('', xy=q, xytext=p, arrowprops=dict(arrowstyle=style, color=color, lw=lw, shrinkA=0, shrinkB=0, mutation_scale=ms, ls=ls), zorder=z)


def build_ripple(n, **kw):
    c = L.Circuit()
    A, B = c.bus('A', n), c.bus('B', n)
    cin = c.input('CIN')
    S, cs = L.ripple_adder(c, A, B, cin, **kw)
    return c, A, B, cin, S, cs


# ====================================================================================== 1. half adder and full adder (gate level)
def new_drawing(fontsize=11):
    d = schemdraw.Drawing(show=False)
    d.config(fontsize=fontsize, unit=1)
    return d


def wire(d, p, q, k=0.5, shape='z'):
    d += lg.Wire(shape, k=k).at(p).right().to(q)


def jdot(d, p):
    d += lg.Dot().at(p).right()


def fig_adders():
    d = new_drawing()
    # ---------------- half adder
    gx = lg.Xor().at((3.0, 1.9)).right()
    ga = lg.And().at((3.0, -1.9)).right()
    d += gx
    d += ga
    ya, yb = 0.55, -0.55
    d += elm.Line().at((-0.2, ya)).right(1.2).label('A', loc='left')
    d += elm.Line().at((-0.2, yb)).right(1.2).label('B', loc='left')
    pa, pb = (1.0, ya), (1.0, yb)
    wire(d, pa, gx.in1, 0.25)
    wire(d, pa, ga.in1, 0.55)
    wire(d, pb, gx.in2, 0.40)
    wire(d, pb, ga.in2, 0.70)
    jdot(d, pa)
    jdot(d, pb)
    d += elm.Line().at(gx.out).right(0.9).label('S = A ⊕ B', loc='right')
    d += elm.Line().at(ga.out).right(0.9).label('C = AB', loc='right')
    d += elm.Label().at((3.0, 3.6)).label('HALF ADDER', fontsize=12)
    d += elm.Label().at((3.0, -3.6)).label('2 gates', fontsize=10)
    # ---------------- full adder = two half adders + OR
    ox = 12.5
    x1 = lg.Xor().at((ox + 3.0, 1.9)).right()
    a1 = lg.And().at((ox + 3.0, -2.4)).right()
    x2 = lg.Xor().at((ox + 8.4, 3.4)).right()
    a2 = lg.And().at((ox + 8.4, -0.3)).right()
    og = lg.Or().at((ox + 12.4, -1.7)).right()
    for g in (x1, a1, x2, a2, og):
        d += g
    d += elm.Line().at((ox - 0.2, 0.9)).right(1.2).label('A', loc='left')
    d += elm.Line().at((ox - 0.2, 0.0)).right(1.2).label('B', loc='left')
    pa, pb = (ox + 1.0, 0.9), (ox + 1.0, 0.0)
    wire(d, pa, x1.in1, 0.25)
    wire(d, pa, a1.in1, 0.55)
    wire(d, pb, x1.in2, 0.40)
    wire(d, pb, a1.in2, 0.70)
    jdot(d, pa)
    jdot(d, pb)
    # P = A xor B goes to the second half adder
    pp_ = (x1.out[0] + 0.5, x1.out[1])
    d += elm.Line().at(x1.out).right(0.5)
    wire(d, pp_, x2.in1, 0.35)
    wire(d, pp_, a2.in1, 0.35)
    jdot(d, pp_)
    d += elm.Label().at((pp_[0] + 1.1, pp_[1] + 0.35)).label('P = A ⊕ B', fontsize=10)
    # carry in
    cy = -4.0
    d += elm.Line().at((ox - 0.2, cy)).right(ox * 0 + 7.6).label('Cin', loc='left')
    pc = (ox + 7.4, cy)
    wire(d, pc, x2.in2, 0.5, shape='|-')
    wire(d, pc, a2.in2, 0.5, shape='|-')
    jdot(d, pc)
    # G1 = AB and G2 = P Cin into the OR
    wire(d, a1.out, og.in2, 0.5)
    wire(d, a2.out, og.in1, 0.5)
    d += elm.Line().at(x2.out).right(1.6).label('S = P ⊕ Cin', loc='right')
    d += elm.Line().at(og.out).right(1.0).label('Cout', loc='right')
    d += elm.Label().at((og.out[0] + 0.9, og.out[1] - 0.75)).label('= G + P·Cin', fontsize=10)
    d += elm.Label().at((a1.out[0] + 1.3, a1.out[1] - 0.45)).label('G = AB', fontsize=10)
    d += elm.Label().at((ox + 7.0, 5.0)).label('FULL ADDER = two half adders + OR  (5 gates)', fontsize=12)
    f.save(d, 'de05_adders')




fig_adders()


# ====================================================================================== 2. the ripple-carry adder with its arrival times
def fig_ripple_chain():
    c, A, B, cin, S, cs = build_ripple(4)
    t = c.arrival(L.unit)
    ts, tc = [int(t[x]) for x in S], [int(t[x]) for x in cs]            # sums S0..S3, carries C1..C4
    assert ts == [2, 4, 6, 8] and tc == [3, 5, 7, 9], (ts, tc)
    fig, ax = plt.subplots(figsize=(11.6, 4.7), dpi=160)
    setup(ax, (-2.4, 15.4), (-4.2, 4.0))
    xs = {3: 2.4, 2: 6.0, 1: 9.6, 0: 13.2}                              # MSB on the left, like a written number
    w = 2.0
    for i, x in xs.items():
        block(ax, x, 0.0, w, 1.7, f'FA{i}', fc=LBLUE, ec=BLUE, size=13)
        for dx, nm in ((-0.5, f'A{i}'), (0.5, f'B{i}')):
            arrow(ax, (x + dx, 2.5), (x + dx, 0.85), color='#333333', lw=1.3)
            text(ax, x + dx, 2.8, nm, size=11)
        arrow(ax, (x, -0.85), (x, -1.9), color='#333333', lw=1.3)
        text(ax, x, -2.3, f'S{i}', size=11.5, weight='bold')
        text(ax, x, -2.95, f't = {ts[i]}', size=10.5, color=GREEN)
    # carry chain: from the right (LSB) to the left (MSB)
    arrow(ax, (15.2, 0.0), (xs[0] + w / 2, 0.0), color=RED, lw=3.0)
    text(ax, 14.65, 0.65, 'Cin', size=11.5, weight='bold', color=RED)
    text(ax, 14.65, -0.6, 't = 0', size=10, color=RED)
    for i in range(4):
        x_from = xs[i] - w / 2
        x_to = (xs[i + 1] + w / 2) if i < 3 else -1.6
        arrow(ax, (x_from, 0.0), (x_to, 0.0), color=RED, lw=3.0)
        mid = (x_from + x_to) / 2
        text(ax, mid, 0.65, f'C{i + 1}', size=11.5, weight='bold', color=RED)
        text(ax, mid, -0.6, f't = {tc[i]}', size=10, color=RED)
    text(ax, 6.8, 3.7, '4-bit ripple-carry adder: every carry waits for the stage before it', size=13, weight='bold')
    text(ax, 6.8, -3.65, 'unit gate delays, all inputs and Cin applied at t = 0, each full adder = two half adders + OR.', size=10, color=GREY)
    text(ax, 6.8, -4.0, 'One stage adds 2 gate delays to the carry (AND, OR): C(n) is valid at 2n + 1 and S(n-1) at 2n.', size=10, color=GREY)
    f.savefig(fig, 'de05_ripple_chain')


fig_ripple_chain()


# ====================================================================================== 3. the carry rippling: event-driven waveforms
def wave(ax, y0, init, trans, t_end, color, h=0.62, t_start=-1.2):
    xs, ys, cur, last = [t_start], [init], init, t_start
    for t, v in trans:
        xs += [t, t]
        ys += [cur, v]
        cur = v
    xs.append(t_end)
    ys.append(cur)
    ax.plot(xs, [y0 + h * y for y in ys], color=color, lw=2.2, solid_joinstyle='miter')


def fig_ripple_waves():
    c, A, B, cin, S, cs = build_ripple(4)
    old = {**L.assign(A, 0b1111), **L.assign(B, 0), 'CIN': 0}
    new = {**old, 'CIN': 1}
    wf = c.simulate(old, new, L.unit)
    tc = [wf[x][1][-1][0] for x in cs]
    ts = [wf[x][1][-1][0] for x in S]
    assert tc == [2.0, 4.0, 6.0, 8.0] and ts == [1.0, 3.0, 5.0, 7.0], (tc, ts)
    assert all(len(wf[x][1]) == 1 for x in cs + S)                       # a clean single transition, no glitches
    rows = [('Cin', 'CIN', RED)] + [(f'C{i + 1}', cs[i], RED) for i in range(4)] + [(f'S{i}', S[i], GREEN) for i in range(4)]
    fig, ax = plt.subplots(figsize=(10.4, 6.0), dpi=160)
    ax.grid(False)
    for k, (nm, net, col) in enumerate(rows):
        y0 = -1.2 * k - (0.5 if k >= 5 else 0.0)
        init, trans = wf[net]
        wave(ax, y0, init, trans, 10.0, col)
        ax.text(-1.5, y0 + 0.31, nm, ha='right', va='center', fontsize=12, fontweight='bold', color=col)
        for t, v in trans:
            ax.text(t + 0.12, y0 + 0.78, f't = {int(t)}', fontsize=9.5, color=col, va='bottom')
    for t in range(0, 10):
        ax.axvline(t, color='#bbbbbb', lw=0.7, ls=':', zorder=0)
        ax.text(t, 1.35, str(t), ha='center', fontsize=9, color=GREY)
    ax.text(4.5, 1.9, 'gate delays after the input change (unit delay per gate)', ha='center', fontsize=10, color=GREY)
    ax.set_xlim(-2.6, 10.3)
    ax.set_ylim(-11.2, 2.3)
    ax.axis('off')
    ax.set_title('A = 1111, B = 0000: Cin rises at t = 0 and the carry ripples through all four stages (2 gate delays each);\nthe sum goes from 1111 to 1 0000, each bit one gate delay after its carry', fontsize=11.5, fontweight='bold')
    f.savefig(fig, 'de05_ripple_waves')


fig_ripple_waves()


# ====================================================================================== 4. 4-bit carry-lookahead adder
def fig_cla4():
    c = L.Circuit()
    A, B = c.bus('A', 4), c.bus('B', 4)
    cin = c.input('CIN')
    S, cs, P, G = L.cla_adder(c, A, B, cin)
    t = c.arrival(L.unit)
    assert {t[x] for x in P + G} == {1.0} and [t[x] for x in cs] == [3.0] * 4 and [t[x] for x in S] == [2.0, 4.0, 4.0, 4.0]
    n_cla, n_rip = len(c.gates), len(build_ripple(4)[0].gates)
    assert (n_cla, n_rip) == (26, 20) and (c.max_fanin('AND'), c.max_fanin('OR')) == (5, 5)
    fig, ax = plt.subplots(figsize=(11.6, 7.4), dpi=160)
    setup(ax, (-2.8, 15.4), (-4.9, 8.8))
    xs = {3: 2.4, 2: 5.6, 1: 8.8, 0: 12.0}
    ytop, ypg, ylook, ysum = 7.8, 6.0, 3.4, 0.5
    for i, x in xs.items():
        for dx, nm in ((-0.45, f'A{i}'), (0.45, f'B{i}')):
            text(ax, x + dx, ytop + 0.35, nm, size=11)
            arrow(ax, (x + dx, ytop), (x + dx, ypg + 0.62), color='#333333', lw=1.2)
        block(ax, x, ypg, 2.5, 1.15, f'P{i} = A{i} \u2295 B{i}\nG{i} = A{i}\u00b7B{i}', fc=LBLUE, ec=BLUE, size=10.5)
        arrow(ax, (x + 0.55, ypg - 0.58), (x + 0.55, ylook + 0.75), color=BLUE, lw=1.6)
        line(ax, [(x - 0.75, ypg - 0.58), (x - 0.75, ysum + 1.0)], PURPLE, 1.7, z=5, ls='--')
        arrow(ax, (x - 0.75, ysum + 1.0), (x - 0.75, ysum + 0.55), color=PURPLE, lw=1.7, ls='--')
        block(ax, x, ysum, 2.5, 1.05, f'S{i} = P{i} \u2295 C{i}', fc=LGREEN, ec=GREEN, size=11)
        arrow(ax, (x + 0.55, ylook - 0.75), (x + 0.55, ysum + 0.55), color=RED, lw=1.8)
        text(ax, x + 0.95, ysum + 1.5, f'C{i}', size=10.5, color=RED, weight='bold', ha='left')
        arrow(ax, (x, ysum - 0.55), (x, ysum - 1.35), color='#333333', lw=1.2)
        text(ax, x, ysum - 1.62, f'S{i}', size=11, weight='bold')
    block(ax, 7.0, ylook, 12.6, 1.5, '', fc=LYEL, ec=ORANGE)
    text(ax, 6.45, ylook, 'Carry-lookahead\nlogic (2 levels)', size=10.5, weight='bold', color='#7a4a00', linespacing=1.2)
    arrow(ax, (14.9, ylook), (13.3, ylook), color=RED, lw=2.0)
    text(ax, 14.15, ylook + 0.4, 'C0 = Cin', size=10.5, color=RED, weight='bold')
    arrow(ax, (0.7, ylook), (-1.0, ylook), color=RED, lw=2.0)
    text(ax, -1.9, ylook + 0.42, 'C4', size=10.5, color=RED, weight='bold')
    text(ax, -1.9, ylook - 0.42, '= Cout', size=9.5, color=RED)
    for y, lab in ((ypg, 't = 1'), (ylook, 't = 3'), (ysum, 't = 4')):
        ax.plot([-0.4, 14.0], [y - 0.0, y - 0.0], color='#cccccc', lw=0.8, ls=':', zorder=0)
    for y, lab in ((ypg, 't = 1'), (ysum, 't = 4')):
        text(ax, -1.0, y, lab, size=11, weight='bold', color=GREY, ha='right')
    text(ax, 7.0, 8.55, '4-bit carry-lookahead adder (P = A \u2295 B, G = AB): all carries are ready together', size=13, weight='bold')
    text(ax, -0.6, -2.85, 'C1 = G0 + P0 C0        C2 = G1 + P1 G0 + P1 P0 C0        C3 = G2 + P2 G1 + P2 P1 G0 + P2 P1 P0 C0', size=10, ha='left')
    text(ax, -0.6, -3.35, 'C4 = G3 + P3 G2 + P3 P2 G1 + P3 P2 P1 G0 + P3 P2 P1 P0 C0          (the widest AND and OR gates have 5 inputs)', size=10, ha='left')
    text(ax, -0.6, -4.1, f'{n_cla} gates against {n_rip} for the 4-bit ripple adder; all outputs by t = 4 instead of t = 9 (S0 needs only C0, so it is ready at t = 2).', size=9.8, color=GREY, ha='left')
    text(ax, -0.6, -4.5, 'The carries C1 to C4 are valid at t = 3 and the sums at t = 4; the dashed purple lines carry P straight to the sum gates.', size=9.8, color=GREY, ha='left')
    f.savefig(fig, 'de05_cla4')


fig_cla4()


# ====================================================================================== 5. speed against hardware: the 16-bit adders
def fig_adder_speed():
    def stats(builder, delay, **kw):
        c = L.Circuit()
        A, B = c.bus('A', 16), c.bus('B', 16)
        cin = c.input('CIN')
        r = builder(c, A, B, cin, **kw)
        S, cout = r[0], (r[1][-1] if isinstance(r[1], list) else r[1])
        t = c.arrival(delay)
        return len(c.gates), max(max(t[x] for x in S), t[cout]), max(c.max_fanin('AND'), c.max_fanin('OR'))
    rows = [('ripple-carry', stats(L.ripple_adder, L.unit), BLUE, 'every gate 1 unit'),
            ('carry-select\n(4-bit blocks)', stats(L.carry_select_adder, L.unit_mux2, block=4), GREEN, 'gate 1, 2:1 MUX 2 units'),
            ('lookahead, two levels\n(4-bit blocks)', stats(L.cla_adder_2level, L.unit, block=4), ORANGE, 'every gate 1 unit'),
            ('lookahead, one level', stats(L.cla_adder, L.unit), PURPLE, 'every gate 1 unit')]
    assert [(r[1][0], r[1][1], r[1][2]) for r in rows] == [(80, 33.0, 2), (155, 15.0, 2), (154, 8.0, 5), (200, 4.0, 17)]
    fig, ax = plt.subplots(figsize=(10.6, 4.9), dpi=160)
    ys = list(range(len(rows)))[::-1]
    for y, (nm, (g, d, fi), col, model) in zip(ys, rows):
        ax.barh(y, d, height=0.56, color=col, alpha=0.88, zorder=3)
        ax.text(d + 0.6, y + 0.06, f'{d:g} gate delays', va='center', fontsize=11.5, fontweight='bold', color=col)
        ax.text(d + 0.6, y - 0.27, f'{g} gates, widest AND/OR gate has {fi} inputs  ({model})', va='center', fontsize=9.3, color=GREY)
    ax.set_yticks(ys)
    ax.set_yticklabels([r[0] for r in rows], fontsize=11)
    ax.set_xlim(0, 56)
    ax.set_xlabel('worst-case delay of the 16-bit adder (all inputs applied at t = 0)', fontsize=10.5)
    ax.grid(axis='x', alpha=0.3)
    ax.set_axisbelow(True)
    ax.spines['left'].set_visible(False)
    ax.tick_params(axis='y', length=0)
    ax.set_title('16-bit adders built in this note: speed is bought with gates and with wide gates', fontsize=12.5, fontweight='bold')
    f.savefig(fig, 'de05_adder_speed')


fig_adder_speed()


# ====================================================================================== 6. the adder-subtractor and its flags
def xor_sym(ax, x, y, r=0.42, label=None, color='#333333', fc='white'):
    ax.add_patch(Circle((x, y), r, fc=fc, ec=color, lw=1.6, zorder=4))
    line(ax, [(x - r * 0.62, y), (x + r * 0.62, y)], color, 1.6, z=5)
    line(ax, [(x, y - r * 0.62), (x, y + r * 0.62)], color, 1.6, z=5)
    if label:
        text(ax, x + r + 0.2, y, label, size=10.5, ha='left')


def fig_addsub():
    fig, ax = plt.subplots(figsize=(11.8, 6.6), dpi=160)
    setup(ax, (-2.4, 16.4), (-6.5, 8.2))
    xs = {3: 2.4, 2: 6.0, 1: 9.6, 0: 13.2}
    ym = 6.2
    line(ax, [(15.6, ym), (1.0, ym)], PURPLE, 2.6)
    text(ax, 15.9, ym, 'M', size=14, weight='bold', color=PURPLE, ha='left')
    text(ax, 8.3, ym + 0.55, 'M = 0: add (A + B)          M = 1: subtract (A - B = A + B\' + 1)', size=10.5, color=PURPLE)
    for i, x in xs.items():
        block(ax, x, 0.0, 2.1, 1.6, f'FA{i}', fc=LBLUE, ec=BLUE, size=13)
        arrow(ax, (x - 0.55, 2.6), (x - 0.55, 0.8), color='#333333', lw=1.3)
        text(ax, x - 0.55, 2.9, f'A{i}', size=11)
        # B_i xor M -> Y_i
        text(ax, x + 0.55, 4.7, f'B{i}', size=11)
        arrow(ax, (x + 0.55, 4.45), (x + 0.55, 3.62), color='#333333', lw=1.3)
        xor_sym(ax, x + 0.55, 3.2)
        line(ax, [(x + 1.55, ym), (x + 1.55, 3.2), (x + 0.97, 3.2)], PURPLE, 1.6)
        dot(ax, x + 1.55, ym, color=PURPLE, r=0.1)
        arrow(ax, (x + 0.55, 2.78), (x + 0.55, 0.8), color='#333333', lw=1.3)
        text(ax, x + 0.97, 1.75, f'Y{i}', size=10, color=GREY, ha='left')
        arrow(ax, (x, -0.8), (x, -1.7), color='#333333', lw=1.3)
        text(ax, x, -2.0, f'S{i}', size=11.5, weight='bold')
    # carry chain, M enters as the carry-in of FA0
    arrow(ax, (15.1, 0.0), (xs[0] + 1.05, 0.0), color=RED, lw=2.6)
    line(ax, [(15.1, ym), (15.1, 0.0)], PURPLE, 2.0)
    text(ax, 14.4, -0.62, 'C0 = M', size=10.5, weight='bold', color=RED, ha='left')
    for i in range(1, 4):
        arrow(ax, (xs[i - 1] - 1.05, 0.0), (xs[i] + 1.05, 0.0), color=RED, lw=2.6)
        text(ax, (xs[i - 1] + xs[i]) / 2, 0.55, f'C{i}', size=10.5, weight='bold', color=RED)
    arrow(ax, (xs[3] - 1.05, 0.0), (-0.3, 0.0), color=RED, lw=2.6)
    text(ax, 0.55, 0.55, 'C4', size=10.5, weight='bold', color=RED)
    # flags
    text(ax, 7.0, -3.2, 'flags', size=12, weight='bold', color='#333333')
    fx = [0.6, 4.9, 9.2, 13.5]
    labels = [('C = C4', 'unsigned carry out;\nafter A - B, C = 1 means\nno borrow (A \u2265 B)'), ('V = C3 \u2295 C4', 'signed overflow: the\ncarries into and out of\nthe MSB differ'),
              ('N = S3', 'sign bit of the result\n(wrong as a comparison\nwhenever V = 1)'), ('Z = NOR(S3..S0)', '1 when the result is\nzero (A = B after A - B)')]
    for x, (a, b) in zip(fx, labels):
        block(ax, x, -3.95, 3.7, 0.8, a, fc=LYEL, ec=ORANGE, size=11)
        text(ax, x, -5.3, b, size=9.2, color=GREY, linespacing=1.3)
    text(ax, 7.0, 7.75, '4-bit adder-subtractor: an XOR on every B input and M as the carry-in', size=13, weight='bold')
    f.savefig(fig, 'de05_addsub')


fig_addsub()


# ====================================================================================== 7. carry and overflow on the number circle
def pol(r, deg):
    a = math.radians(deg)
    return (r * math.cos(a), r * math.sin(a))


def ring(ax, mode):
    """The 16 four-bit patterns on a circle; position k sits at 90 - 22.5 k degrees (0000 at the top, clockwise)."""
    for k in range(16):
        mid = 90 - 22.5 * k
        neg = k >= 8
        ax.add_patch(Wedge((0, 0), 3.9, mid - 11.25, mid + 11.25, width=1.35, fc=(LRED if neg else LBLUE) if mode == 'signed' else (LGREY if k % 2 == 0 else '#e2e2e2'), ec='white', lw=1.5, zorder=2))
        text(ax, *pol(3.22, mid), format(k, '04b'), size=8.6, color='#333333')
        val = (k - 16 if neg else k) if mode == 'signed' else k
        text(ax, *pol(4.38, mid), str(val), size=11.5, weight='bold', color=(RED if (neg and mode == 'signed') else '#222222'))


def arc_arrow(ax, r, a_from, a_to, color, lw=3.2):
    """Arrow along the circle of radius r from angle a_from to a_to (degrees; a_to < a_from means clockwise)."""
    n = max(8, int(abs(a_to - a_from) / 2))
    pts = [pol(r, a_from + (a_to - a_from) * i / n) for i in range(n + 1)]
    xs, ys = zip(*pts[:-1])
    ax.plot(xs, ys, color=color, lw=lw, solid_capstyle='round', zorder=6)
    arrow(ax, pts[-2], pts[-1], color=color, lw=lw, z=7, ms=16)


def fig_number_circle():
    fig, axes = plt.subplots(1, 2, figsize=(12.6, 7.4), dpi=160)
    # ------------------------------------------------ unsigned reading
    ax = axes[0]
    setup(ax, (-6.2, 6.2), (-7.4, 6.2))
    ring(ax, 'unsigned')
    cb = 101.25                                                          # the boundary between 1111 and 0000
    line(ax, [pol(1.4, cb), pol(5.35, cb)], BLUE, 3.0, z=5, ls='--')
    text(ax, -1.9, 5.65, 'carry boundary', size=11, weight='bold', color=BLUE)
    text(ax, 0.0, -0.55, 'unsigned reading', size=12.5, weight='bold')
    text(ax, 0.0, -1.2, '0 to 15', size=11)
    arc_arrow(ax, 1.9, 90 - 22.5 * 13, 90 - 22.5 * 18, BLUE)
    text(ax, 0.0, -6.15, '13 + 5 = 18 wraps past 15 and lands on 2 (0010):\nthe blue arc crosses the blue line, so C = 1', size=10.2, color=BLUE, linespacing=1.35)
    text(ax, 0.0, -7.1, '', size=10)
    # ------------------------------------------------ signed reading
    ax = axes[1]
    setup(ax, (-6.2, 6.2), (-7.4, 6.2))
    ring(ax, 'signed')
    ob = 90 - 22.5 * 7.5                                                 # the boundary between 0111 and 1000
    line(ax, [pol(1.4, ob), pol(5.35, ob)], RED, 3.0, z=5, ls='--')
    text(ax, 3.3, -5.55, 'overflow boundary', size=11, weight='bold', color=RED)
    text(ax, 0.0, 0.85, 'two\'s-complement reading', size=12.5, weight='bold')
    text(ax, 0.0, 0.2, '-8 to 7', size=11)
    arc_arrow(ax, 2.2, 90 - 22.5 * 6, 90 - 22.5 * 9, RED)
    arc_arrow(ax, 1.5, 90 - 22.5 * 10, 90 - 22.5 * 7, GREEN, lw=2.8)
    text(ax, 0.0, -6.15, '6 + 3 = 9 reads as -7 (1001): the red arc crosses the line, V = 1\n(-6) + (-3) = -9 reads as +7 (0111): the green arc crosses it backwards, V = 1', size=9.9, color='#333333', linespacing=1.5)
    fig.text(0.5, 0.045, 'The two lines lie opposite each other. C watches the blue line (unsigned), V watches the red line (signed): '
             'the same four bits are read both ways, so C and V are independent.', ha='center', fontsize=10.2, color='#333333')
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    f.savefig(fig, 'de05_number_circle')


fig_number_circle()


# ====================================================================================== 8. the BCD adder
def route(ax, pts, color, lw=1.8, ls='-', head=True):
    """A polyline with an arrow head on its last segment."""
    line(ax, pts[:-1] if head else pts, color, lw, z=4, ls=ls)
    if head:
        arrow(ax, pts[-2], pts[-1], color=color, lw=lw, ls=ls)


def fig_bcd_adder():
    fig, ax = plt.subplots(figsize=(11.8, 6.2), dpi=160)
    setup(ax, (-2.6, 17.4), (-3.0, 7.6))
    for y, nm in ((3.5, 'A3..A0'), (2.5, 'B3..B0'), (1.5, 'Cin')):
        arrow(ax, (-0.4, y), (1.9, y), color='#333333', lw=1.5)
        text(ax, -0.5, y + 0.07, nm, size=10.5, ha='right')
    text(ax, -0.5, 4.35, 'two BCD digits and the\ncarry from the digit below', size=9.3, color=GREY, ha='right', linespacing=1.25)
    block(ax, 3.6, 2.5, 3.4, 3.0, '4-bit\nbinary\nadder', fc=LBLUE, ec=BLUE, size=12.5)
    # carry out of the first adder -> K logic
    route(ax, [(5.3, 3.5), (6.2, 3.5), (6.2, 5.55), (7.0, 5.55)], RED, 2.2)
    text(ax, 5.75, 3.85, 'CO', size=10.5, weight='bold', color=RED)
    # the binary sum Z
    arrow(ax, (5.3, 1.5), (8.0, 1.5), color='#333333', lw=2.2)
    text(ax, 5.55, 1.05, 'Z3 Z2 Z1 Z0 (binary sum)', size=10, ha='left')
    dot(ax, 6.7, 1.5, color='#333333', r=0.1)
    route(ax, [(6.7, 1.5), (6.7, 5.1), (7.0, 5.1)], '#555555', 1.6, ls='--')
    text(ax, 6.85, 4.3, 'Z3 Z2 Z1', size=9.4, ha='left', color='#555555')
    block(ax, 9.3, 5.5, 4.6, 1.2, 'K = CO + Z3 Z2 + Z3 Z1', fc=LYEL, ec=ORANGE, size=12)
    block(ax, 9.8, 1.9, 3.6, 3.0, '4-bit\nbinary\nadder', fc=LBLUE, ec=BLUE, size=12.5)
    arrow(ax, (9.3, 4.9), (9.3, 3.4), color=ORANGE, lw=2.4)
    text(ax, 9.45, 4.15, '0 K K 0', size=10.8, weight='bold', color='#7a4a00', ha='left')
    arrow(ax, (10.6, -0.7), (10.6, 0.4), color=GREY, lw=1.4)
    text(ax, 10.6, -1.05, 'Cin = 0', size=9.8, color=GREY)
    arrow(ax, (11.6, 2.4), (14.4, 2.4), color=GREEN, lw=2.4)
    text(ax, 14.55, 2.4, 'S3..S0\n(BCD digit)', size=10.8, weight='bold', color=GREEN, ha='left', linespacing=1.25)
    line(ax, [(11.6, 0.9), (13.3, 0.9)], GREY, 1.6, ls='--')
    text(ax, 13.6, 0.9, '\u00d7', size=15, color=GREY)
    text(ax, 14.1, 0.9, 'carry out not used', size=9.6, color=GREY, ha='left')
    arrow(ax, (11.6, 5.5), (14.4, 5.5), color=RED, lw=2.4)
    text(ax, 14.55, 5.5, 'carry to the\nnext digit = K', size=10.8, weight='bold', color=RED, ha='left', linespacing=1.25)
    text(ax, 7.4, 7.2, 'BCD digit adder: add in binary, then add 0110 whenever the sum is 10 or more', size=13, weight='bold')
    text(ax, 7.4, -2.3, 'K = 1 when the binary sum is 10 to 19: CO = 1 (16 to 19), or Z3 Z2 = 1 (12 to 15), or Z3 Z1 = 1 (10, 11, 14, 15).\n'
         'Adding 0110 (= 6) turns a sum of 10 to 19 into 16 to 25: a carry out and the right decimal digit.', size=9.6, color=GREY, linespacing=1.4)
    f.savefig(fig, 'de05_bcd_adder')


fig_bcd_adder()


# ====================================================================================== 9. the 4 x 4 array multiplier
def fig_array_multiplier():
    c = L.Circuit()
    A, B = c.bus('A', 4), c.bus('B', 4)
    st = {'HA': 0, 'FA': 0}
    P = L.array_multiplier(c, A, B, st)
    assert st == {'HA': 4, 'FA': 8} and len(P) == 8
    fig, ax = plt.subplots(figsize=(11.2, 8.4), dpi=160)
    setup(ax, (-2.6, 14.6), (-11.6, 2.9))
    dx, dy = 3.1, 2.55
    X = lambda j: 1.0 + dx * j
    Y = lambda i: -1.0 - dy * (i - 1) - 1.3                              # adder rows 1..3
    # row 0: the partial products of b0 are the first operand
    for j in range(4):
        block(ax, X(j), 1.3, 1.5, 0.75, f'a{j}b0', fc=LGREY, ec=GREY, size=9.8)
    cell = {}
    for i in range(1, 4):
        for j in range(4):
            kind = 'HA' if (j == 0 or (i == 1 and j == 3)) else 'FA'
            cell[(i, j)] = kind
            block(ax, X(j), Y(i), 1.9, 1.15, kind, fc=LYEL if kind == 'HA' else LBLUE, ec=ORANGE if kind == 'HA' else BLUE, size=12.5)
            block(ax, X(j) - 0.62, Y(i) + 1.18, 1.3, 0.55, f'a{j}b{i}', fc=LGREY, ec=GREY, size=8.6)
            arrow(ax, (X(j) - 0.62, Y(i) + 0.9), (X(j) - 0.62, Y(i) + 0.58), color=GREY, lw=1.1, ms=8)
    assert sum(1 for k in cell.values() if k == 'HA') == 4 and sum(1 for k in cell.values() if k == 'FA') == 8
    # carries ripple along each row (towards the MSB), sums move one column down-left
    for i in range(1, 4):
        for j in range(3):
            arrow(ax, (X(j) + 0.95, Y(i) + 0.12), (X(j + 1) - 0.95, Y(i) + 0.12), color=RED, lw=1.8, ms=9)
    for i in range(1, 3):
        for j in range(1, 4):
            arrow(ax, (X(j) - 0.45, Y(i) - 0.58), (X(j - 1) + 0.3, Y(i + 1) + 0.58), color=GREEN, lw=1.5, ms=9)
        arrow(ax, (X(3), Y(i) - 0.58), (X(3), Y(i + 1) + 0.58), color=RED, lw=1.8, ms=9)         # the last carry goes straight down
    # row 0 feeds row 1 (the first operand, shifted)
    for j in range(1, 4):
        arrow(ax, (X(j) - 0.45, 1.3 - 0.38), (X(j - 1) + 0.3, Y(1) + 0.58), color=GREEN, lw=1.5, ms=9)
    text(ax, X(3) + 1.05, Y(1) + 0.72, '0', size=11, color=GREY)
    arrow(ax, (X(3) + 1.05, Y(1) + 0.55), (X(3) + 0.55, Y(1) + 0.3), color=GREY, lw=1.1, ms=8)
    # product bits
    arrow(ax, (X(0) - 0.45, 1.3 - 0.38), (-0.55, 1.3 - 1.1), color='#333333', lw=1.3, ms=8)
    text(ax, -1.0, 0.0, 'P0', size=11.5, weight='bold')
    for i in range(1, 4):
        arrow(ax, (X(0) - 0.7, Y(i) - 0.58), (-0.6, Y(i) - 0.95), color='#333333', lw=1.3, ms=8)
        text(ax, -1.05, Y(i) - 1.15, f'P{i}', size=11.5, weight='bold')
    for j in range(1, 4):
        arrow(ax, (X(j), Y(3) - 0.58), (X(j), Y(3) - 1.45), color='#333333', lw=1.3, ms=8)
        text(ax, X(j), Y(3) - 1.75, f'P{3 + j}', size=11.5, weight='bold')
    arrow(ax, (X(3) + 0.95, Y(3) + 0.12), (X(3) + 1.8, Y(3) - 0.75), color=RED, lw=1.8, ms=9)
    text(ax, X(3) + 2.1, Y(3) - 1.1, 'P7', size=11.5, weight='bold')
    text(ax, 6.3, 2.55, '4 x 4 array multiplier: 16 AND gates, 8 full adders, 4 half adders', size=13, weight='bold')
    text(ax, 6.0, -11.0, 'red: carry (ripples along the row, towards the MSB)     green: sum (moves down one row and one column towards the LSB)\n'
         'This is the arrangement checked in this note; other books place the cells differently, but any array of only full and half adders\n'
         'needs exactly 16 - 8 = 8 full adders (each one removes one bit from the 16 partial-product bits); the number of half adders is design-dependent.',
         size=9.6, color=GREY, linespacing=1.45)
    f.savefig(fig, 'de05_array_multiplier')


fig_array_multiplier()


# ====================================================================================== 10. Gray-code converters
def fig_gray():
    # the netlists behind the pictures
    c = L.Circuit()
    b = c.bus('B', 4)
    g = L.bin_to_gray(c, b)
    t1 = max(c.arrival(L.unit)[x] for x in g)
    c2 = L.Circuit()
    gi = c2.bus('G', 4)
    bb = L.gray_to_bin_chain(c2, gi)
    t2 = max(c2.arrival(L.unit)[x] for x in bb)
    assert (t1, t2) == (1.0, 3.0) and len(c.gates) == len(c2.gates) == 3
    fig, axes = plt.subplots(1, 2, figsize=(11.8, 5.6), dpi=160)
    # ---------------- binary -> Gray
    ax = axes[0]
    setup(ax, (-1.0, 9.0), (-2.6, 5.9))
    xs = {3: 1.2, 2: 3.4, 1: 5.6, 0: 7.8}
    for i in range(4):
        text(ax, xs[i], 5.2, f'b{i}', size=12, weight='bold')
    for i in range(4):
        line(ax, [(xs[i], 4.9), (xs[i], 0.9 if i == 3 else 2.0)], '#333333', 1.6)
    for i in range(3):                                                    # XOR_i between b_(i+1) and b_i
        xm = (xs[i] + xs[i + 1]) / 2
        yx = 2.0
        xor_sym(ax, xm, yx)
        line(ax, [(xs[i + 1], yx), (xm - 0.42, yx)], '#333333', 1.6)
        line(ax, [(xs[i], yx), (xm + 0.42, yx)], '#333333', 1.6)
        dot(ax, xs[i + 1], yx, color='#333333')
        if i != 0:
            pass
        arrow(ax, (xm, yx - 0.42), (xm, 0.2), color='#333333', lw=1.6)
        text(ax, xm, -0.25, f'g{i}', size=12, weight='bold', color=GREEN)
    # the b_i that feed two XORs get a dot; b0 feeds only XOR_0
    for i in (1, 2):
        dot(ax, xs[i], 2.0, color='#333333')
    dot(ax, xs[0], 2.0, color='#333333')
    arrow(ax, (xs[3], 0.9), (xs[3], 0.2), color='#333333', lw=1.6)
    text(ax, xs[3], -0.25, 'g3', size=12, weight='bold', color=GREEN)
    text(ax, 4.0, 6.0, 'binary to Gray', size=13, weight='bold')
    text(ax, 4.0, -1.1, 'g3 = b3,    g_i = b_i ⊕ b_(i+1)', size=11)
    text(ax, 4.0, -1.8, f'n - 1 = 3 XOR gates, all in one level: depth {int(t1)}', size=10.5, color=GREY)
    # ---------------- Gray -> binary (chain)
    ax = axes[1]
    setup(ax, (-1.0, 9.0), (-2.6, 5.9))
    for i in range(4):
        text(ax, xs[i], 5.2, f'g{i}', size=12, weight='bold')
    line(ax, [(xs[3], 4.9), (xs[3], 0.2)], '#333333', 1.6)
    arrow(ax, (xs[3], 0.35), (xs[3], 0.2), color='#333333', lw=1.6)
    text(ax, xs[3], -0.25, 'b3', size=12, weight='bold', color=GREEN)
    ys = {2: 3.7, 1: 2.3, 0: 0.9}
    for i in (2, 1, 0):
        xq, yq = xs[i], ys[i]
        xor_sym(ax, xq, yq)
        line(ax, [(xq, 4.9), (xq, yq + 0.42)], '#333333', 1.6)
        arrow(ax, (xq, yq + 0.9), (xq, yq + 0.43), color='#333333', lw=1.6)
        # from the previous b to the left input
        line(ax, [(xs[i + 1], yq), (xq - 0.42, yq)], RED if i != 2 else '#333333', 1.8)
        dot(ax, xs[i + 1], yq, color='#333333')
        arrow(ax, (xq, yq - 0.42), (xq, 0.2), color='#333333', lw=1.6)
        text(ax, xq, -0.25, f'b{i}', size=12, weight='bold', color=GREEN)
        if i != 0:
            dot(ax, xq, ys[i - 1], color='#333333')
    text(ax, 4.0, 6.0, 'Gray to binary (chain)', size=13, weight='bold')
    text(ax, 4.0, -1.1, 'b3 = g3,    b_i = b_(i+1) ⊕ g_i', size=11)
    text(ax, 4.0, -1.8, f'n - 1 = 3 XOR gates in a chain: depth {int(t2)} = n - 1', size=10.5, color=GREY)
    f.savefig(fig, 'de05_gray')


fig_gray()


# ====================================================================================== 11. parity generators
def fig_parity():
    n = 8
    fig, axes = plt.subplots(1, 2, figsize=(12.2, 5.4), dpi=160)
    ct = L.Circuit()
    d_t = ct.bus('D', n)
    pt = L.tree2(ct, 'XOR', d_t)
    depth_t = ct.arrival(L.unit)[pt]
    cc = L.Circuit()
    d_c = cc.bus('D', n)
    acc = d_c[0]
    for i in range(1, n):
        acc = cc.gate('XOR', acc, d_c[i])
    depth_c = cc.arrival(L.unit)[acc]
    assert (len(ct.gates), len(cc.gates), depth_t, depth_c) == (7, 7, 3.0, 7.0)
    # ---------------- chain
    ax = axes[0]
    setup(ax, (-0.8, 9.6), (-1.6, 9.4))
    text(ax, 4.4, 9.0, 'chain: 7 XOR gates, depth 7', size=12.5, weight='bold')
    xs = [0.2 + 1.15 * i for i in range(8)]
    for i in range(8):
        text(ax, xs[i], 8.2, f'd{i}', size=10.5, weight='bold')
    prev = (xs[0], 7.8)
    for k in range(1, 8):
        yk = 7.2 - 0.95 * (k - 1)
        xk = xs[k]
        xor_sym(ax, xk, yk, r=0.34)
        line(ax, [(xk, 7.8), (xk, yk + 0.34)], '#333333', 1.4)
        if k == 1:
            line(ax, [(xs[0], 7.8), (xs[0], yk), (xk - 0.34, yk)], '#333333', 1.4)
        else:
            line(ax, [(prev[0], prev[1] - 0.34), (prev[0], yk), (xk - 0.34, yk)], '#333333', 1.4)
        prev = (xk, yk)
    arrow(ax, (prev[0], prev[1] - 0.34), (prev[0], prev[1] - 1.1), color='#333333', lw=1.6)
    text(ax, prev[0], prev[1] - 1.45, 'P (even-parity bit)', size=10.5, weight='bold', color=GREEN)
    # ---------------- tree
    ax = axes[1]
    setup(ax, (-0.8, 11.2), (-1.6, 9.4))
    text(ax, 4.9, 9.0, 'balanced tree: 7 XOR gates, depth 3', size=12.5, weight='bold')
    xs = [0.5 + 1.2 * i for i in range(8)]
    for i in range(8):
        text(ax, xs[i], 8.2, f'd{i}', size=10.5, weight='bold')
    level1 = []
    for k in range(4):
        xm = (xs[2 * k] + xs[2 * k + 1]) / 2
        y1 = 6.5
        xor_sym(ax, xm, y1, r=0.36)
        line(ax, [(xs[2 * k], 7.8), (xs[2 * k], y1), (xm - 0.36, y1)], '#333333', 1.4)
        line(ax, [(xs[2 * k + 1], 7.8), (xs[2 * k + 1], y1), (xm + 0.36, y1)], '#333333', 1.4)
        level1.append(xm)
    level2 = []
    for k in range(2):
        xm = (level1[2 * k] + level1[2 * k + 1]) / 2
        y2 = 4.5
        xor_sym(ax, xm, y2, r=0.36)
        line(ax, [(level1[2 * k], 6.14), (level1[2 * k], y2), (xm - 0.36, y2)], '#333333', 1.4)
        line(ax, [(level1[2 * k + 1], 6.14), (level1[2 * k + 1], y2), (xm + 0.36, y2)], '#333333', 1.4)
        level2.append(xm)
    xm = sum(level2) / 2
    y3 = 2.5
    xor_sym(ax, xm, y3, r=0.36)
    line(ax, [(level2[0], 4.14), (level2[0], y3), (xm - 0.36, y3)], '#333333', 1.4)
    line(ax, [(level2[1], 4.14), (level2[1], y3), (xm + 0.36, y3)], '#333333', 1.4)
    arrow(ax, (xm, y3 - 0.36), (xm, y3 - 1.1), color='#333333', lw=1.6)
    text(ax, xm, y3 - 1.45, 'P (even-parity bit)', size=10.5, weight='bold', color=GREEN)
    for y, lab in ((6.5, 'level 1'), (4.5, 'level 2'), (2.5, 'level 3')):
        text(ax, 11.0, y, lab, size=9.2, color=GREY, ha='right')
    fig.text(0.5, 0.03, 'Both need n - 1 two-input XOR gates; the tree is faster: depth ⌈log2 n⌉ instead of n - 1.  P = d0 ⊕ d1 ⊕ ... ⊕ d7 = 1 when an odd number of data bits is 1.',
             ha='center', fontsize=10.2, color='#333333')
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    f.savefig(fig, 'de05_parity')


fig_parity()


# ====================================================================================== 12. comparators
def fig_comparator():
    c = L.Circuit()
    A, B = c.bus('A', 4), c.bus('B', 4)
    gt, eq, lt = L.comparator(c, A, B)
    assert all((lambda v: (v[gt], v[eq], v[lt]) == (int(x > y), int(x == y), int(x < y)))(c.eval({**L.assign(A, x), **L.assign(B, y)})) for x in range(16) for y in range(16))
    fig, axes = plt.subplots(1, 2, figsize=(12.8, 6.4), dpi=160)
    # ---------------- one 4-bit comparator
    ax = axes[0]
    setup(ax, (-0.6, 10.8), (-3.4, 8.6))
    text(ax, 5.1, 8.2, 'a 4-bit magnitude comparator', size=12.5, weight='bold')
    for k, i in enumerate((3, 2, 1, 0)):
        x = 1.35 + 2.4 * k
        text(ax, x - 0.5, 7.4, f'A{i}', size=10.5)
        text(ax, x + 0.5, 7.4, f'B{i}', size=10.5)
        arrow(ax, (x - 0.5, 7.1), (x - 0.3, 6.2), color='#333333', lw=1.2, ms=8)
        arrow(ax, (x + 0.5, 7.1), (x + 0.3, 6.2), color='#333333', lw=1.2, ms=8)
        block(ax, x, 5.7, 1.9, 0.95, f'$x_{i} = A_{i} \\odot B_{i}$', fc=LBLUE, ec=BLUE, size=10)
        arrow(ax, (x, 5.2), (x, 4.4), color=BLUE, lw=1.4, ms=8)
    block(ax, 5.1, 3.8, 9.7, 1.1, 'priority logic: the most significant bit\nthat differs decides', fc=LYEL, ec=ORANGE, size=10.8)
    for x in (1.8, 5.1, 8.4):
        arrow(ax, (x, 3.25), (x, 2.45), color='#333333', lw=1.5)
    text(ax, 1.8, 2.05, 'A > B', size=11.5, weight='bold', color=GREEN)
    text(ax, 5.1, 2.05, 'A = B', size=11.5, weight='bold', color=GREEN)
    text(ax, 8.4, 2.05, 'A < B', size=11.5, weight='bold', color=GREEN)
    text(ax, 1.8, 0.7, "$A_3 B_3'$\n$+ x_3 A_2 B_2'$\n$+ x_3 x_2 A_1 B_1'$\n$+ x_3 x_2 x_1 A_0 B_0'$", size=9.2, color='#333333', linespacing=1.5)
    text(ax, 5.1, 0.7, '$x_3 x_2 x_1 x_0$\n(AND of the four\nXNOR outputs)', size=9.2, color='#333333', linespacing=1.5)
    text(ax, 8.4, 0.7, "$A_3' B_3$\n$+ x_3 A_2' B_2$\n$+ x_3 x_2 A_1' B_1$\n$+ x_3 x_2 x_1 A_0' B_0$", size=9.2, color='#333333', linespacing=1.5)
    # ---------------- the cascade
    ax = axes[1]
    setup(ax, (-1.0, 10.8), (-3.4, 8.6))
    text(ax, 4.9, 8.2, 'two stages make an 8-bit comparator', size=12.5, weight='bold')
    block(ax, 4.6, 6.0, 5.0, 2.4, 'high stage\nA7..A4 against B7..B4', fc=LBLUE, ec=BLUE, size=10.5)
    block(ax, 4.6, 1.4, 5.0, 2.4, 'low stage\nA3..A0 against B3..B0', fc=LBLUE, ec=BLUE, size=10.5)
    x_r = 7.1
    ys_out = {'A>B': 2.05, 'A=B': 1.4, 'A<B': 0.75}
    ys_in = {'A>B': 6.65, 'A=B': 6.0, 'A<B': 5.35}
    xw = {'A>B': 8.4, 'A=B': 8.9, 'A<B': 9.4}
    for nm in ys_out:
        line(ax, [(x_r, ys_out[nm]), (xw[nm], ys_out[nm]), (xw[nm], ys_in[nm])], RED, 1.8, z=4)
        arrow(ax, (xw[nm], ys_in[nm]), (x_r, ys_in[nm]), color=RED, lw=1.8, ms=9)
        text(ax, x_r + 0.15, ys_out[nm] + 0.22, nm, size=8.4, color=RED, ha='left')
        text(ax, x_r + 0.15, ys_in[nm] + 0.22, f'I({nm})', size=8.4, color=RED, ha='left')
    for nm, y in (('A > B', 6.65), ('A = B', 6.0), ('A < B', 5.35)):
        arrow(ax, (2.1, y), (-0.1, y), color=GREEN, lw=1.8, ms=9)
        text(ax, -0.3, y, nm, size=10.2, weight='bold', color=GREEN, ha='right')
    for y in ys_out.values():
        arrow(ax, (0.2, y), (2.1, y), color=PURPLE, lw=1.6, ms=9)
    text(ax, 0.1, -0.55, 'cascade inputs of the low stage tied to I(A>B) = 0, I(A=B) = 1, I(A<B) = 0', size=8.8, color=PURPLE, ha='left')
    text(ax, 4.6, 3.75, 'the low stage matters only if A7..A4 = B7..B4', size=9.4, color='#333333')
    text(ax, 4.6, -1.5, 'The cascade inputs of a stage matter only when its own four bit pairs are all equal.', size=9.5, color=GREY)
    text(ax, 4.6, -2.2, 'If the lowest stage is fed (0, 0, 0), equal 8-bit numbers produce NONE of the three outputs.', size=9.5, color=GREY)
    f.savefig(fig, 'de05_comparator')


fig_comparator()
