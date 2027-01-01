"""Figures for DE04_Static_CMOS_Logic.md and DE04_Conceptual_Questions.md  ->  ../figures/de04_*.png

Run:  python3 make_figures_de04.py          (needs matplotlib; the circuit symbols are in mos_draw.py, the models in cmos_lib.py)
All curves are computed by cmos_lib.py (square-law model, lambda = 0), not drawn by hand.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import matplotlib                                                 # noqa: E402

matplotlib.use('Agg')
import matplotlib.pyplot as plt                                   # noqa: E402
from matplotlib.patches import FancyArrowPatch                    # noqa: E402

import cmos_lib as C                                              # noqa: E402
import mos_draw as M                                              # noqa: E402
from mos_draw import NMOS_C, PMOS_C, WIRE_C, line, dot, text, mos, vdd, gnd, box, block, inverter, capacitor, setup   # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'figures')
GREEN, PURPLE, ORANGE, GREY = '#2e7d32', '#7b3fa0', '#e67e22', '#666666'
P5 = dict(vdd=5.0, kn=1.0, kp=1.0, vtn=1.0, vtp_abs=1.0)


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=170, facecolor='white', bbox_inches='tight', pad_inches=0.15)
    plt.close(fig)
    print('wrote', os.path.normpath(path))


# ====================================================================================== 1. MOSFET symbols
def fig_symbols():
    fig, ax = plt.subplots(figsize=(11.5, 3.7), dpi=170)
    setup(ax, (-0.3, 17.0), (-3.2, 2.5))
    specs = [
        (2.0, 'n', 'bubble', 'n-channel (nMOS)', 'ON when the gate is 1', 'passes a strong 0, a weak 1', NMOS_C),
        (6.4, 'p', 'bubble', 'p-channel (pMOS), bubble style', 'ON when the gate is 0', 'passes a strong 1, a weak 0', PMOS_C),
        (10.8, 'n', 'arrow', 'n-channel, arrow style', 'arrow leaves the channel', '(as drawn in 2026 Q20)', NMOS_C),
        (15.0, 'p', 'arrow', 'p-channel, arrow style', 'arrow points into the channel', '(as drawn in 2026 Q20)', PMOS_C),
    ]
    for x, kind, style, t1, t2, t3, col in specs:
        t = mos(ax, x, 0.2, kind, gate='G', style=style)
        text(ax, x + 0.4, 2.0, t1, size=10, weight='bold', color=col)
        text(ax, x + 0.4, -1.85, t2, size=9.5)
        text(ax, x + 0.4, -2.45, t3, size=9.0, color=GREY)
        if kind == 'n':
            text(ax, t['T'][0] + 0.35, t['T'][1] - 0.15, 'D', size=9, color=GREY)
            text(ax, t['B'][0] + 0.35, t['B'][1] + 0.15, 'S', size=9, color=GREY)
        else:
            text(ax, t['T'][0] + 0.35, t['T'][1] - 0.15, 'S', size=9, color=GREY)
            text(ax, t['B'][0] + 0.35, t['B'][1] + 0.15, 'D', size=9, color=GREY)
    save(fig, 'de04_symbols.png')


# ====================================================================================== 2. the transfer curve, regions, noise margins, supply current
def vtc_points(p, step=0.005):
    vm = C.v_m(**p)
    pts = []
    v = 0.0
    while v <= p['vdd'] + 1e-9:
        if abs(v - vm) > 1e-9:
            pts.append((v, C.vout_of(v, **p)))
        v += step
    hi = C.vout_of(vm - 1e-11, **p)
    lo = C.vout_of(vm + 1e-11, **p)
    pts += [(vm, hi), (vm, lo)]
    pts.sort(key=lambda t: (t[0], -t[1]))
    return pts


def fig_vtc():
    p = P5
    vm = C.v_m(**p)
    vil, vih = C.unity_gain_points(**p)
    pts = vtc_points(p)
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(13.0, 5.4), dpi=170, gridspec_kw={'width_ratios': [1.15, 1]})
    bands = [(0, 1.0, '#eeeeee', 'A'), (1.0, vm, '#e3f0ff', 'B'), (vm - 0.04, vm + 0.04, '#ffd9b3', 'C'), (vm, 4.0, '#e8f6e8', 'D'), (4.0, 5.0, '#eeeeee', 'E')]
    for a, b, col, lab in bands:
        for axx in (ax, ax2):
            axx.axvspan(a, b, color=col, zorder=0, lw=0)
    for x, lab in [(0.5, 'A'), (1.75, 'B'), (vm, 'C'), (3.25, 'D'), (4.5, 'E')]:
        ax.text(x, 6.3, lab, ha='center', va='center', fontsize=12, fontweight='bold', zorder=6,
                bbox=dict(boxstyle='circle,pad=0.25', fc='white', ec='#555555', lw=1.0))
        ax2.text(x, 1.62, lab, ha='center', va='center', fontsize=12, fontweight='bold', zorder=6,
                 bbox=dict(boxstyle='circle,pad=0.25', fc='white', ec='#555555', lw=1.0))
    ax.plot([t[0] for t in pts], [t[1] for t in pts], color='#111111', lw=2.4, zorder=4)
    ax.plot([0, 5], [0, 5], color=GREY, lw=1.1, ls='--', zorder=3)
    ax.text(3.55, 3.0, r'$V_{out}=V_{in}$', color=GREY, fontsize=10, rotation=0)
    ax.plot([vm], [vm], 'o', color=ORANGE, ms=9, zorder=7)
    ax.annotate(r'$V_M=2.5$ V' + '\n' + 'both devices saturated', (vm, vm), xytext=(0.25, 2.2), fontsize=10, color=ORANGE,
                arrowprops=dict(arrowstyle='-', color=ORANGE, lw=1.2))
    for v, tag, col in [(vil, r'$V_{IL}=2.125$', GREEN), (vih, r'$V_{IH}=2.875$', PURPLE)]:
        vo = C.vout_of(v, **p)
        ax.plot([v], [vo], 's', color=col, ms=7, zorder=7)
        ax.plot([v, v], [0, vo], color=col, lw=1.0, ls=':', zorder=3)
        ax.plot([v - 0.45, v + 0.45], [vo + 0.45, vo - 0.45], color=col, lw=1.6, zorder=6)      # slope -1 tangent
    ax.text(vil - 0.12, 3.55, r'$V_{IL}$' + '\nslope $-1$', color=GREEN, fontsize=9.5, ha='right')
    ax.text(vih + 0.12, 1.2, r'$V_{IH}$' + '\nslope $-1$', color=PURPLE, fontsize=9.5, ha='left')
    ax.annotate('', xy=(0, 5.42), xytext=(vil, 5.42), arrowprops=dict(arrowstyle='<->', color=GREEN, lw=1.5))
    ax.text(vil / 2, 5.68, r'$NM_L=V_{IL}-V_{OL}=2.125$', ha='center', fontsize=9.5, color=GREEN)
    ax.annotate('', xy=(vih, 5.42), xytext=(5, 5.42), arrowprops=dict(arrowstyle='<->', color=PURPLE, lw=1.5))
    ax.text((vih + 5) / 2, 5.68, r'$NM_H=V_{OH}-V_{IH}=2.125$', ha='center', fontsize=9.5, color=PURPLE)
    ax.set_xlim(0, 5)
    ax.set_ylim(-0.25, 6.7)
    ax.set_xlabel(r'$V_{in}$ (V)')
    ax.set_ylabel(r'$V_{out}$ (V)')
    ax.set_title('Transfer curve of the symmetric inverter  ($V_{DD}=5$ V, $V_{Tn}=1$ V, $V_{Tp}=-1$ V, $k_n=k_p$)', fontsize=10.5, fontweight='bold')
    ax.set_xticks([0, 1, 2, 2.5, 3, 4, 5])
    ax.set_yticks([0, 1, 2, 3, 4, 5])
    cur = [(v / 1000.0, C.supply_current(v / 1000.0, **p)) for v in range(0, 5001, 5)]
    ax2.plot([c[0] for c in cur], [c[1] for c in cur], color='#111111', lw=2.4, zorder=4)
    ax2.plot([vm], [1.125], 'o', color=ORANGE, ms=9, zorder=7)
    ax2.annotate('largest supply current\n$(k_n/2)(V_M-V_{Tn})^2$ = 1.125 k\n(short-circuit current)', (vm, 1.125), xytext=(2.85, 1.36), fontsize=10, color=ORANGE,
                 arrowprops=dict(arrowstyle='-', color=ORANGE, lw=1.2))
    ax2.text(0.5, 0.06, 'no current:\nnMOS off', ha='center', fontsize=9, color=GREY)
    ax2.text(4.5, 0.06, 'no current:\npMOS off', ha='center', fontsize=9, color=GREY)
    ax2.set_xlim(0, 5)
    ax2.set_ylim(-0.05, 1.78)
    ax2.set_xlabel(r'$V_{in}$ (V)')
    ax2.set_ylabel(r'supply current $I_{DD}$ (units of $k$, V$^2$)')
    ax2.set_title('Supply current: flows only while both devices conduct', fontsize=10.5, fontweight='bold')
    ax2.set_xticks([0, 1, 2, 2.5, 3, 4, 5])
    save(fig, 'de04_vtc.png')


# ====================================================================================== 3. the effect of the strength ratio
def fig_vtc_beta():
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(12.6, 5.2), dpi=170)
    ratios = [0.25, 0.5, 1.0, 2.0, 4.0]
    cols = ['#0b5394', '#3d85c6', '#222222', '#e69138', '#b45f06']
    for r, col in zip(ratios, cols):
        p = dict(vdd=5.0, kn=1.0, kp=r, vtn=1.0, vtp_abs=1.0)
        pts = vtc_points(p, 0.01)
        ax.plot([t[0] for t in pts], [t[1] for t in pts], color=col, lw=2.1, label=f'$k_p/k_n={r:g}$')
        vm = C.v_m(**p)
        ax.plot([vm], [vm], 'o', color=col, ms=7, zorder=6)
    ax.plot([0, 5], [0, 5], color=GREY, lw=1.0, ls='--')
    ax.text(3.25, 4.72, r'$V_{out}=V_{in}$', color=GREY, fontsize=9.5)
    ax.annotate('wider pMOS:\ncurve shifts RIGHT,\n$V_M$ rises', (3.0, 3.0), xytext=(3.4, 1.6), fontsize=10, color='#b45f06',
                arrowprops=dict(arrowstyle='->', color='#b45f06', lw=1.2))
    ax.annotate('wider nMOS:\ncurve shifts LEFT,\n$V_M$ falls', (2.0, 2.0), xytext=(0.2, 2.25), fontsize=10, color='#0b5394',
                arrowprops=dict(arrowstyle='->', color='#0b5394', lw=1.2))
    ax.set_xlim(0, 5)
    ax.set_ylim(0, 5.2)
    ax.set_xlabel(r'$V_{in}$ (V)')
    ax.set_ylabel(r'$V_{out}$ (V)')
    ax.legend(loc='upper left', bbox_to_anchor=(0.0, 0.93), fontsize=9, frameon=False)
    ax.set_title('Transfer curves for five strength ratios (dots: $V_M$)', fontsize=10.5, fontweight='bold')
    rs = [10 ** (-0.6 + 1.2 * i / 24) for i in range(25)]
    nml, nmh = [], []
    for r in rs:
        nm = C.noise_margins(vdd=5.0, kn=1.0, kp=r, vtn=1.0, vtp_abs=1.0)
        nml.append(nm['NML'])
        nmh.append(nm['NMH'])
    ax2.plot(rs, nml, color=GREEN, lw=2.3, label=r'$NM_L$')
    ax2.plot(rs, nmh, color=PURPLE, lw=2.3, label=r'$NM_H$')
    ax2.plot([1.0], [2.125], 'o', color='#111111', ms=8, zorder=6)
    ax2.annotate('equal margins only at\n$k_p=k_n$: 2.125 V', (1.0, 2.125), xytext=(1.25, 2.9), fontsize=10,
                 arrowprops=dict(arrowstyle='-', color='#111111', lw=1.0))
    ax2.set_xscale('log')
    ax2.minorticks_off()
    ax2.set_xticks([0.25, 0.5, 1, 2, 4])
    ax2.set_xticklabels(['0.25', '0.5', '1', '2', '4'])
    ax2.set_xlabel(r'strength ratio $k_p/k_n$  (wider pMOS $\rightarrow$)')
    ax2.set_ylabel('noise margin (V)')
    ax2.legend(loc='lower center', fontsize=10, frameon=False, ncol=2)
    ax2.set_ylim(1.2, 3.1)
    ax2.set_title('A wider pMOS raises $NM_L$ and lowers $NM_H$ (2019 Q13)', fontsize=10.5, fontweight='bold')
    save(fig, 'de04_vtc_beta.png')


# ====================================================================================== 4. NAND2, NOR2 and AOI21 with their pull-up and pull-down networks
def rails(ax, xl, xr, ytop, ybot):
    line(ax, [(xl, ytop), (xr, ytop)], WIRE_C, 2.4)
    text(ax, xl - 0.1, ytop, r'$V_{DD}$', ha='right', size=11)


def draw_nand2(ax):
    setup(ax, (-3.3, 5.4), (-2.4, 8.4), 'NAND2:  F = (AB)\'')
    line(ax, [(-0.85, 7.4), (1.95, 7.4)], WIRE_C, 2.4)
    text(ax, -1.1, 7.4, r'$V_{DD}$', ha='right')
    a = mos(ax, -1.4, 5.8, 'p', gate='A')
    b = mos(ax, 1.4, 5.8, 'p', gate='B')
    for t in (a, b):
        line(ax, [t['T'], (t['T'][0], 7.4)], PMOS_C, 1.9)
    line(ax, [a['B'], (a['B'][0], 3.9), (1.95, 3.9)], PMOS_C, 1.9)
    line(ax, [b['B'], (1.95, 3.9)], PMOS_C, 1.9)
    n1 = mos(ax, 1.4, 2.9, 'n', gate='A')
    n2 = mos(ax, 1.4, 0.9, 'n', gate='B')
    line(ax, [n2['B'], (1.95, -1.2)], NMOS_C, 1.9)
    gnd(ax, 1.95, -1.2)
    line(ax, [(1.95, 3.9), (3.3, 3.9)], WIRE_C, 1.8)
    dot(ax, 1.95, 3.9)
    dot(ax, 3.3, 3.9)
    text(ax, 3.65, 3.9, 'F', size=12, weight='bold')
    box(ax, -3.0, 4.2, 5.0, 7.0, PMOS_C, 'PUN (pMOS)\nin PARALLEL', label_pos='rc')
    box(ax, -3.0, -0.4, 5.0, 3.6, NMOS_C, 'PDN (nMOS)\nin SERIES', label_pos='rc')
    text(ax, 0.9, -2.0, 'F = 1 if A = 0 or B = 0;  F = 0 only when A = B = 1', size=9.5, color=GREY)


def draw_nor2(ax):
    setup(ax, (-3.3, 5.4), (-2.4, 8.4), 'NOR2:  F = (A + B)\'')
    line(ax, [(1.95, 7.4), (1.95, 7.4)], WIRE_C, 2.4)
    line(ax, [(0.9, 7.4), (3.0, 7.4)], WIRE_C, 2.4)
    text(ax, 0.7, 7.4, r'$V_{DD}$', ha='right')
    a = mos(ax, 1.4, 5.8, 'p', gate='A')
    b = mos(ax, 1.4, 3.8, 'p', gate='B')
    line(ax, [a['T'], (a['T'][0], 7.4)], PMOS_C, 1.9)
    n1 = mos(ax, -1.4, 1.8, 'n', gate='A')
    n2 = mos(ax, 1.4, 1.8, 'n', gate='B')
    line(ax, [n1['T'], (n1['T'][0], 2.8), (1.95, 2.8)], NMOS_C, 1.9)
    line(ax, [n2['B'], (1.95, 0.2), (-0.85, 0.2), n1['B']], NMOS_C, 1.9)
    line(ax, [(0.55, 0.2), (0.55, -1.2)], NMOS_C, 1.9)
    gnd(ax, 0.55, -1.2)
    line(ax, [(1.95, 2.8), (3.3, 2.8)], WIRE_C, 1.8)
    dot(ax, 1.95, 2.8)
    dot(ax, 3.3, 2.8)
    text(ax, 3.65, 2.8, 'F', size=12, weight='bold')
    box(ax, -3.0, 3.1, 5.0, 7.0, PMOS_C, 'PUN (pMOS)\nin SERIES', label_pos='rc')
    box(ax, -3.0, -0.4, 5.0, 2.5, NMOS_C, 'PDN (nMOS)\nin PARALLEL', label_pos='rc')
    text(ax, 0.9, -2.0, 'F = 1 only when A = B = 0;  F = 0 if A = 1 or B = 1', size=9.5, color=GREY)


def draw_aoi21(ax):
    setup(ax, (-3.3, 5.4), (-2.4, 8.4), 'AOI21:  F = (AB + C)\'')
    line(ax, [(-0.85, 7.4), (1.95, 7.4)], WIRE_C, 2.4)
    text(ax, -1.1, 7.4, r'$V_{DD}$', ha='right')
    pa = mos(ax, -1.4, 5.8, 'p', gate='A')
    pb = mos(ax, 1.4, 5.8, 'p', gate='B')
    for t in (pa, pb):
        line(ax, [t['T'], (t['T'][0], 7.4)], PMOS_C, 1.9)
    line(ax, [pa['B'], (pa['B'][0], 4.8), (1.95, 4.8)], PMOS_C, 1.9)
    line(ax, [pb['B'], (1.95, 4.8)], PMOS_C, 1.9)
    pc = mos(ax, 0.0, 3.8, 'p', gate='C')
    line(ax, [(0.55, 4.8), pc['T']], PMOS_C, 1.9)
    dot(ax, 0.55, 4.8)
    # output node at y = 2.8
    line(ax, [pc['B'], (0.55, 2.8)], WIRE_C, 1.9)
    na = mos(ax, -1.4, 1.8, 'n', gate='A')
    nb = mos(ax, -1.4, -0.2, 'n', gate='B')
    nc = mos(ax, 1.4, 1.8, 'n', gate='C')
    line(ax, [(-0.85, 2.8), (1.95, 2.8)], WIRE_C, 1.9)
    dot(ax, 0.55, 2.8)
    line(ax, [nc['B'], (1.95, -1.2), (-0.85, -1.2), nb['B']], NMOS_C, 1.9)
    line(ax, [(0.55, -1.2), (0.55, -1.2)], NMOS_C, 1.9)
    gnd(ax, 0.55, -1.2)
    line(ax, [(1.95, 2.8), (3.3, 2.8)], WIRE_C, 1.8)
    dot(ax, 1.95, 2.8)
    dot(ax, 3.3, 2.8)
    text(ax, 3.65, 2.8, 'F', size=12, weight='bold')
    box(ax, -3.0, 2.95, 5.0, 7.0, PMOS_C, 'PUN (pMOS):\n(A parallel B)\nin series with C', label_pos='rc')
    box(ax, -3.0, -1.7, 5.0, 2.55, NMOS_C, 'PDN (nMOS):\n(A series B)\nin parallel with C', label_pos='rc')
    text(ax, 0.9, -2.0, 'F = 0 if C = 1 or A = B = 1;  otherwise F = 1', size=9.5, color=GREY)


def fig_gates():
    fig, axs = plt.subplots(1, 3, figsize=(16.5, 6.2), dpi=170)
    draw_nand2(axs[0])
    draw_nor2(axs[1])
    draw_aoi21(axs[2])
    save(fig, 'de04_gates.png')


# ====================================================================================== 5. pass transistors and the transmission gate
def fig_pass():
    fig = plt.figure(figsize=(13.6, 5.4), dpi=170)
    gs = fig.add_gridspec(1, 2, width_ratios=[1.05, 1.0], wspace=0.12)
    ax = fig.add_subplot(gs[0])
    t_end, steps = 14.0, 14000
    k = 1.0
    vdd_, vt_ = 5.0, 1.0

    def curve(f, y0):
        return C.rk4(f, y0, t_end, steps)

    n1 = curve(lambda t, v: C.i_n(vdd_ - v, vdd_ - v, k, vt_), 0.0)               # nMOS passing a 1
    n0 = curve(lambda t, v: -C.i_n(vdd_, v, k, vt_), vdd_)                        # nMOS passing a 0
    p1 = curve(lambda t, v: C.i_p(vdd_, vdd_ - v, k, vt_), 0.0)                   # pMOS passing a 1
    p0 = curve(lambda t, v: -C.i_p(v, v, k, vt_), vdd_)                           # pMOS passing a 0
    tg1 = curve(lambda t, v: C.i_n(vdd_ - v, vdd_ - v, k, vt_) + C.i_p(vdd_, vdd_ - v, k, vt_), 0.0)
    tg0 = curve(lambda t, v: -(C.i_n(vdd_, v, k, vt_) + C.i_p(v, v, k, vt_)), vdd_)
    for data, col, ls, lab in [(n1, NMOS_C, '-', 'nMOS passes 1: stops near $V_{DD}-V_{Tn}=4$ V'), (n0, NMOS_C, '--', 'nMOS passes 0: reaches 0 V'),
                               (p1, PMOS_C, '--', 'pMOS passes 1: reaches $V_{DD}$'), (p0, PMOS_C, '-', 'pMOS passes 0: stops near $|V_{Tp}|=1$ V'),
                               (tg1, GREEN, '-', 'transmission gate: both reach the rail'), (tg0, GREEN, '-', None)]:
        ax.plot([d[0] for d in data], [d[1] for d in data], color=col, ls=ls, lw=2.2, label=lab)
    ax.axhline(4.0, color=NMOS_C, lw=0.9, ls=':')
    ax.axhline(1.0, color=PMOS_C, lw=0.9, ls=':')
    ax.set_xlim(0, t_end)
    ax.set_ylim(-0.2, 5.6)
    ax.set_xlabel(r'time (units of $C/k$)')
    ax.set_ylabel(r'voltage on the load capacitor (V)')
    ax.set_yticks([0, 1, 2, 3, 4, 5])
    ax.legend(loc='center right', bbox_to_anchor=(1.0, 0.45), fontsize=8.6, frameon=True, framealpha=0.95)
    ax.set_title('What a pass device delivers to a capacitor ($V_{DD}=5$ V, $|V_T|=1$ V)', fontsize=10.5, fontweight='bold')
    # the transmission gate and a TG multiplexer
    ax2 = fig.add_subplot(gs[1])
    setup(ax2, (-4.6, 10.8), (-4.8, 4.2), 'Transmission gate  and  TG multiplexer ($Y=\\bar S A+SB$)')
    # TG
    n = mos(ax2, -2.2, 0.0, 'n', gate='S')
    p = mos(ax2, 0.8, 0.0, 'p', gate=r'$\bar S$')
    line(ax2, [n['T'], (n['T'][0], 1.3), (p['T'][0], 1.3)], WIRE_C, 1.8)
    line(ax2, [n['B'], (n['B'][0], -1.3), (p['B'][0], -1.3)], WIRE_C, 1.8)
    line(ax2, [p['T'], (p['T'][0], 1.3)], WIRE_C, 1.8)
    line(ax2, [p['B'], (p['B'][0], -1.3)], WIRE_C, 1.8)
    line(ax2, [(-4.2, 1.3), (-1.65, 1.3)], WIRE_C, 1.8)
    line(ax2, [(1.35, -1.3), (2.9, -1.3)], WIRE_C, 1.8)
    text(ax2, -4.4, 1.3, 'IN', ha='right', weight='bold')
    text(ax2, 3.2, -1.3, 'OUT', ha='left', weight='bold')
    text(ax2, -4.4, -3.0, 'nMOS and pMOS in parallel,', ha='left', size=9.5, color=GREY)
    text(ax2, -4.4, -3.6, 'complementary gates: ON when S = 1,', ha='left', size=9.5, color=GREY)
    text(ax2, -4.4, -4.2, 'passes a strong 0 AND a strong 1', ha='left', size=9.5, color=GREY)
    # multiplexer (block level)
    block(ax2, 6.4, 1.9, 2.2, 1.2, 'TG', fc='#e8f6e8')
    block(ax2, 6.4, -0.4, 2.2, 1.2, 'TG', fc='#e8f6e8')
    line(ax2, [(4.3, 1.9), (5.3, 1.9)], WIRE_C, 1.6)
    line(ax2, [(4.3, -0.4), (5.3, -0.4)], WIRE_C, 1.6)
    text(ax2, 4.1, 1.9, 'A', ha='right', weight='bold')
    text(ax2, 4.1, -0.4, 'B', ha='right', weight='bold')
    line(ax2, [(7.5, 1.9), (8.4, 1.9), (8.4, 0.75)], WIRE_C, 1.6)
    line(ax2, [(7.5, -0.4), (8.4, -0.4), (8.4, 0.75)], WIRE_C, 1.6)
    line(ax2, [(8.4, 0.75), (9.4, 0.75)], WIRE_C, 1.6)
    dot(ax2, 8.4, 0.75)
    text(ax2, 9.6, 0.75, 'Y', ha='left', weight='bold')
    text(ax2, 6.4, 3.0, 'ON when S = 0', size=9, color=GREY)
    text(ax2, 6.4, -1.5, 'ON when S = 1', size=9, color=GREY)
    text(ax2, 3.9, -3.0, '4 transistors + 2 (inverter', ha='left', size=9.5, color=GREY)
    text(ax2, 3.9, -3.6, 'for $\\bar S$) = 6 in all; a static', ha='left', size=9.5, color=GREY)
    text(ax2, 3.9, -4.2, 'CMOS 2:1 MUX needs 12', ha='left', size=9.5, color=GREY)
    save(fig, 'de04_pass.png')


# ====================================================================================== 6. tri-state buffer (2019 Q14) and the tri-state inverter
def fig_tristate():
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(14.2, 6.0), dpi=170, gridspec_kw={'width_ratios': [1.55, 1.0]})
    setup(ax, (-1.2, 12.0), (-2.8, 9.4), '2019 Q14: a tri-state buffer from a NAND, an inverter and a NOR')
    # inputs
    text(ax, -0.9, 7.6, 'EN', ha='right', weight='bold', size=12)
    text(ax, -0.9, 1.2, 'D', ha='right', weight='bold', size=12)
    block(ax, 3.7, 7.2, 2.4, 1.3, 'NAND', fc='#e3f0ff')
    block(ax, 3.7, 1.5, 2.4, 1.3, 'NOR', fc='#fde3e1')
    (ia, oa) = inverter(ax, 1.45, 4.35, 0.45)
    line(ax, [(-0.8, 7.6), (0.4, 7.6), (0.4, 4.35), (1.0, 4.35)], WIRE_C, 1.6)
    line(ax, [(0.4, 7.6), (2.5, 7.6)], WIRE_C, 1.6)
    dot(ax, 0.4, 7.6)
    line(ax, [(-0.8, 1.2), (0.0, 1.2), (0.0, 6.8), (2.5, 6.8)], WIRE_C, 1.6)
    line(ax, [(0.0, 1.2), (2.5, 1.2)], WIRE_C, 1.6)
    dot(ax, 0.0, 1.2)
    line(ax, [oa, (2.2, oa[1]), (2.2, 1.85), (2.5, 1.85)], WIRE_C, 1.6)
    text(ax, 1.7, 5.5, "EN'", size=10, color=GREY)
    # output stage
    p = mos(ax, 8.6, 6.8, 'p', gate=None)
    n = mos(ax, 8.6, 2.2, 'n', gate=None)
    line(ax, [(4.9, 7.2), (6.0, 7.2), (6.0, 6.8), p['G']], PMOS_C, 1.6)
    line(ax, [(4.9, 1.5), (6.0, 1.5), (6.0, 2.2), n['G']], NMOS_C, 1.6)
    text(ax, 6.55, 7.7, 'P = (EN·D)\'', size=10, color=PMOS_C, ha='center')
    text(ax, 6.55, 0.95, "N = (EN' + D)'", size=10, color=NMOS_C, ha='center')
    line(ax, [p['T'], (p['T'][0], 8.8)], PMOS_C, 1.9)
    line(ax, [(8.1, 8.8), (9.5, 8.8)], WIRE_C, 2.4)
    text(ax, 8.8, 9.1, r'$V_{DD}$')
    line(ax, [p['B'], n['T']], WIRE_C, 1.9)
    dot(ax, 9.15, 4.5)
    line(ax, [(9.15, 4.5), (10.8, 4.5)], WIRE_C, 1.8)
    text(ax, 11.3, 4.5, 'F', size=13, weight='bold')
    line(ax, [n['B'], (n['B'][0], 0.0)], NMOS_C, 1.9)
    gnd(ax, 9.15, 0.0)
    # truth table
    rows = ['EN  D | P  N | F', ' 0   0 | 1  0 | Hi-Z', ' 0   1 | 1  0 | Hi-Z', ' 1   0 | 1  1 | 0', ' 1   1 | 0  0 | 1']
    for i, r in enumerate(rows):
        text(ax, 3.0, -0.35 - 0.35 * i, r, ha='left', size=9.5, color='#111111', weight='bold' if i == 0 else 'normal', family='monospace')
    text(ax, 3.0, -2.45, 'pMOS ON when P = 0, nMOS ON when N = 1', ha='left', size=9.5, color=GREY)
    # tri-state inverter
    setup(ax2, (-2.6, 5.4), (-3.6, 9.4), 'Tri-state inverter\n(4 transistors + the inverter of EN)')
    line(ax2, [(-0.2, 8.6), (1.6, 8.6)], WIRE_C, 2.4)
    text(ax2, -0.5, 8.6, r'$V_{DD}$', ha='right')
    p1 = mos(ax2, 0.8, 6.8, 'p', gate='A')
    p2 = mos(ax2, 0.8, 4.8, 'p', gate="EN'")
    n1 = mos(ax2, 0.8, 2.2, 'n', gate='EN')
    n2 = mos(ax2, 0.8, 0.2, 'n', gate='A')
    line(ax2, [p1['T'], (p1['T'][0], 8.6)], PMOS_C, 1.9)
    line(ax2, [p2['B'], n1['T']], WIRE_C, 1.9)
    dot(ax2, 1.35, 3.5)
    line(ax2, [(1.35, 3.5), (3.2, 3.5)], WIRE_C, 1.8)
    text(ax2, 3.8, 3.5, 'OUT', ha='left', size=11, weight='bold')
    line(ax2, [n2['B'], (n2['B'][0], -1.1)], NMOS_C, 1.9)
    gnd(ax2, 1.35, -1.1)
    text(ax2, 1.2, -2.7, 'EN = 1:  OUT = A\'      EN = 0:  OUT floats (Hi-Z)', size=9.5, color=GREY)
    text(ax2, 1.2, -3.35, 'both middle transistors are OFF when EN = 0', size=9.5, color=GREY)
    save(fig, 'de04_tristate.png')


# ====================================================================================== 7. energy drawn from the supply while charging C
def fig_energy():
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(13.4, 5.2), dpi=170, gridspec_kw={'width_ratios': [0.9, 1.15]})
    setup(ax, (-2.8, 6.4), (-3.3, 7.4), 'Charging $C_L$ through the pull-up (output $0\\rightarrow1$)')
    line(ax, [(-0.6, 6.4), (1.3, 6.4)], WIRE_C, 2.4)
    text(ax, 0.35, 6.85, r'$V_{DD}$', size=11)
    p = mos(ax, 0.2, 4.6, 'p', gate='0 V')
    line(ax, [p['T'], (p['T'][0], 6.4)], PMOS_C, 1.9)
    line(ax, [p['B'], (p['B'][0], 2.4)], PMOS_C, 1.9)
    dot(ax, p['B'][0], 2.4)
    line(ax, [(p['B'][0], 2.4), (2.6, 2.4)], WIRE_C, 1.8)
    text(ax, 3.0, 2.4, r'$V_{out}$', ha='left', size=11)
    cap_top, cap_bot = capacitor(ax, p['B'][0], 1.15, h=2.0)
    line(ax, [(p['B'][0], 2.4), cap_top], WIRE_C, 1.8)
    gnd(ax, cap_bot[0], cap_bot[1])
    text(ax, p['B'][0] + 0.7, 1.15, r'$C_L$', ha='left', size=12)
    text(ax, 3.4, 5.5, r'supply gives', ha='left', size=10, color='#111111')
    text(ax, 3.4, 5.0, r'$Q=C_LV_{DD}$ at $V_{DD}$:', ha='left', size=10)
    text(ax, 3.4, 4.35, r'$E_{supply}=C_LV_{DD}^2$', ha='left', size=11, color='#111111', weight='bold')
    text(ax, 3.4, 3.5, r'$\frac{1}{2}C_LV_{DD}^2$ stored in $C_L$', ha='left', size=10.5, color=GREEN)
    text(ax, 3.4, 2.95, r'$\frac{1}{2}C_LV_{DD}^2$ heat in the pMOS', ha='left', size=10.5, color=NMOS_C)
    text(ax, 0.4, -2.1, 'the discharge ($1\\rightarrow0$) draws nothing from the supply:\nthe stored $\\frac{1}{2}C_LV_{DD}^2$ is dissipated in the nMOS', size=9.6, color=GREY)
    # numerical energies
    cap, vdd_ = 1.0, 1.0
    kp_ = 1.0
    t_end, steps = 40.0, 40000
    traj = C.rk4(lambda t, v: C.i_p(vdd_, vdd_ - v, kp_, 0.2) / cap, 0.0, t_end, steps)
    ts = [a for a, _ in traj]
    vs = [b for _, b in traj]
    dt = ts[1]
    es, ed, e_st = [0.0], [0.0], []
    for j in range(len(vs) - 1):
        i0, i1 = C.i_p(vdd_, vdd_ - vs[j], kp_, 0.2), C.i_p(vdd_, vdd_ - vs[j + 1], kp_, 0.2)
        es.append(es[-1] + vdd_ * 0.5 * (i0 + i1) * dt)
        ed.append(ed[-1] + (vdd_ - 0.5 * (vs[j] + vs[j + 1])) * 0.5 * (i0 + i1) * dt)
    e_st = [0.5 * cap * v * v for v in vs]
    ax2.plot(ts, es, color='#111111', lw=2.4, label=r'drawn from the supply  $\to C_LV_{DD}^2$')
    ax2.plot(ts, e_st, color=GREEN, lw=2.2, label=r'stored in $C_L$  $\to\frac{1}{2}C_LV_{DD}^2$')
    ax2.plot(ts, ed, color=NMOS_C, lw=2.2, label=r'dissipated in the pMOS  $\to\frac{1}{2}C_LV_{DD}^2$')
    ax2.axhline(1.0, color=GREY, lw=0.8, ls=':')
    ax2.axhline(0.5, color=GREY, lw=0.8, ls=':')
    ax2.set_xlim(0, 25)
    ax2.set_ylim(0, 1.18)
    ax2.set_xlabel(r'time (units of $C_L/k_p$)')
    ax2.set_ylabel(r'energy (units of $C_LV_{DD}^2$)')
    ax2.legend(loc='center right', bbox_to_anchor=(1.0, 0.22), fontsize=9.5, frameon=True, framealpha=0.95)
    ax2.set_title('Energy balance while the output charges (square-law pMOS)', fontsize=10.5, fontweight='bold')
    save(fig, 'de04_energy.png')


# ====================================================================================== 8. past-year circuits: 2019 Q15 and 2026 Q20
def fig_pyq_circuits():
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(14.4, 6.4), dpi=170, gridspec_kw={'width_ratios': [1.0, 1.0]})
    # ---- 2019 Q15
    setup(ax, (-4.0, 8.6), (-4.3, 9.4), '2019 Q15:  two pMOS in series, two nMOS as pass devices')
    line(ax, [(0.6, 8.6), (2.4, 8.6)], WIRE_C, 2.4)
    text(ax, 0.3, 8.6, r'$V_{DD}$', ha='right')
    pb = mos(ax, 1.3, 6.8, 'p', gate='B')
    pa = mos(ax, 1.3, 4.4, 'p', gate='A')
    line(ax, [pb['T'], (pb['T'][0], 8.6)], PMOS_C, 1.9)
    line(ax, [pb['B'], pa['T']], PMOS_C, 1.9)
    # F line
    yF = 2.5
    line(ax, [pa['B'], (pa['B'][0], yF)], PMOS_C, 1.9)
    line(ax, [(-0.85, yF), (6.0, yF)], WIRE_C, 1.9)
    dot(ax, pa['B'][0], yF)
    line(ax, [(6.0, yF), (7.0, yF)], WIRE_C, 1.8)
    dot(ax, 7.0, yF)
    text(ax, 7.35, yF, 'F', ha='left', size=13, weight='bold')
    n1 = mos(ax, -1.4, 0.6, 'n', gate='B')          # nMOS between F and A, gate B
    n2 = mos(ax, 3.6, 0.6, 'n', gate='A')           # nMOS between F and B, gate A
    line(ax, [n1['T'], (n1['T'][0], yF)], NMOS_C, 1.9)
    line(ax, [n2['T'], (n2['T'][0], yF)], NMOS_C, 1.9)
    dot(ax, n1['T'][0], yF)
    dot(ax, n2['T'][0], yF)
    line(ax, [n1['B'], (n1['B'][0], -1.3)], NMOS_C, 1.9)
    line(ax, [n2['B'], (n2['B'][0], -1.3)], NMOS_C, 1.9)
    dot(ax, n1['B'][0], -1.3)
    dot(ax, n2['B'][0], -1.3)
    text(ax, n1['B'][0], -1.85, 'input A', size=11, weight='bold')
    text(ax, n2['B'][0], -1.85, 'input B', size=11, weight='bold')
    text(ax, 0.6, -3.0, 'A = B = 0:  both pMOS on, F = 1 (strong)', size=9.5, color=GREY)
    text(ax, 0.6, -3.55, 'A ≠ B:  one nMOS passes the 0, F = 0', size=9.5, color=GREY)
    text(ax, 0.6, -4.1, 'A = B = 1:  nMOS pass 1s, F = 1 (weak: $V_{DD}-V_{Tn}$)  ⇒  XNOR', size=9.5, color=GREY, weight='bold')
    # ---- 2026 Q20
    setup(ax2, (-3.6, 7.4), (-4.3, 9.4), '2026 Q20:  pMOS in series, nMOS in parallel (arrow symbols)')
    line(ax2, [(0.8, 8.6), (2.6, 8.6)], WIRE_C, 2.4)
    text(ax2, 0.5, 8.6, r'$V_{DD}$', ha='right')
    qa = mos(ax2, 1.5, 6.8, 'p', gate='A', style='arrow')
    qb = mos(ax2, 1.5, 4.4, 'p', gate='B', style='arrow')
    line(ax2, [qa['T'], (qa['T'][0], 8.6)], PMOS_C, 1.9)
    line(ax2, [qa['B'], qb['T']], PMOS_C, 1.9)
    yY = 2.5
    line(ax2, [qb['B'], (qb['B'][0], yY)], PMOS_C, 1.9)
    line(ax2, [(-0.45, yY), (4.6, yY)], WIRE_C, 1.9)
    dot(ax2, qb['B'][0], yY)
    line(ax2, [(4.6, yY), (5.6, yY)], WIRE_C, 1.8)
    dot(ax2, 5.6, yY)
    text(ax2, 5.95, yY, 'Y', ha='left', size=13, weight='bold')
    m1 = mos(ax2, -1.0, 0.6, 'n', gate='A', style='arrow')
    m2 = mos(ax2, 2.2, 0.6, 'n', gate='B', style='arrow')
    line(ax2, [m1['T'], (m1['T'][0], yY)], NMOS_C, 1.9)
    line(ax2, [m2['T'], (m2['T'][0], yY)], NMOS_C, 1.9)
    dot(ax2, m1['T'][0], yY)
    dot(ax2, m2['T'][0], yY)
    line(ax2, [m1['B'], (m1['B'][0], -1.3), (m2['B'][0], -1.3), m2['B']], NMOS_C, 1.9)
    gnd(ax2, (m1['B'][0] + m2['B'][0]) / 2, -1.3)
    line(ax2, [((m1['B'][0] + m2['B'][0]) / 2, -1.3), ((m1['B'][0] + m2['B'][0]) / 2, -1.3)], NMOS_C, 1.0)
    text(ax2, 1.7, -3.0, 'arrow INTO the channel at the source ⇒ p-channel (top two)', size=9.5, color=GREY)
    text(ax2, 1.7, -3.55, 'arrow AWAY from the channel ⇒ n-channel (bottom two)', size=9.5, color=GREY)
    text(ax2, 1.7, -4.1, 'pull-up on only if A = B = 0;  pull-down on if A or B = 1  ⇒  NOR', size=9.5, color=GREY, weight='bold')
    save(fig, 'de04_pyq_circuits.png')


# ====================================================================================== 9. 2022 Q18: the diode-connected inverter
def fig_q18():
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(13.0, 5.2), dpi=170, gridspec_kw={'width_ratios': [1.0, 1.1]})
    setup(ax, (-3.6, 5.6), (-3.6, 8.2), '2022 Q18: both gates tied to the output')
    line(ax, [(-0.6, 7.2), (1.6, 7.2)], WIRE_C, 2.4)
    text(ax, 0.5, 7.7, '4 V', size=11)
    p = mos(ax, 0.6, 5.4, 'p', gate=None)
    n = mos(ax, 0.6, 2.0, 'n', gate=None)
    line(ax, [p['T'], (p['T'][0], 7.2)], PMOS_C, 1.9)
    line(ax, [p['B'], n['T']], WIRE_C, 1.9)
    yO = 3.7
    dot(ax, p['B'][0], yO)
    line(ax, [(p['B'][0], yO), (3.2, yO)], WIRE_C, 1.8)
    dot(ax, 3.2, yO)
    text(ax, 3.55, yO, r'$V_O$', ha='left', size=13, weight='bold')
    # gate tie: both gates joined to the output
    line(ax, [p['G'], (-1.6, 5.4), (-1.6, yO), (p['B'][0], yO)], WIRE_C, 1.7)
    line(ax, [n['G'], (-1.6, 2.0)], WIRE_C, 1.7)
    line(ax, [(-1.6, 2.0), (-1.6, yO)], WIRE_C, 1.7)
    dot(ax, -1.6, yO)
    line(ax, [n['B'], (n['B'][0], 0.2)], NMOS_C, 1.9)
    gnd(ax, n['B'][0], 0.2)
    text(ax, 2.0, 5.4, 'pMOS  W/L = 5\n$\\mu_p=40$, $V_{Tp}=-1$ V', ha='left', size=9.5, color=PMOS_C)
    text(ax, 2.0, 2.0, 'nMOS  W/L = 1\n$\\mu_n=300$, $V_{Tn}=1$ V', ha='left', size=9.5, color=NMOS_C)
    text(ax, 0.6, -1.5, '$k_n:k_p = 300\\cdot1 : 40\\cdot5 = 3:2$', size=10, color=GREY)
    text(ax, 0.6, -2.3, 'gate = drain, so both devices are saturated', size=9.5, color=GREY)
    # transfer curves
    pq = dict(vdd=4.0, kn=300.0, kp=200.0, vtn=1.0, vtp_abs=1.0)
    ps = dict(vdd=4.0, kn=1.0, kp=1.0, vtn=1.0, vtp_abs=1.0)
    a = vtc_points(pq, 0.005)
    b = vtc_points(ps, 0.005)
    ax2.plot([t[0] for t in b], [t[1] for t in b], color=GREY, lw=1.8, ls='--', label='symmetric: $k_n=k_p$')
    ax2.plot([t[0] for t in a], [t[1] for t in a], color='#111111', lw=2.4, label='this one: $k_n:k_p=3:2$')
    ax2.plot([0, 4], [0, 4], color=ORANGE, lw=1.4, label=r'$V_{out}=V_{in}$')
    vo = C.v_m(**pq)
    ax2.plot([vo], [vo], 'o', color=ORANGE, ms=9, zorder=7)
    ax2.annotate(r'$V_O=\frac{3+\sqrt{1.5}}{1+\sqrt{1.5}}=1.899$ V' + '\n(below 2 V: option C)', (vo, vo), xytext=(0.12, 2.35), fontsize=10.5, color=ORANGE,
                 arrowprops=dict(arrowstyle='->', color=ORANGE, lw=1.3))
    ax2.plot([2.0], [2.0], 'o', color=GREY, ms=6)
    ax2.set_xlim(0, 4)
    ax2.set_ylim(0, 4.2)
    ax2.set_xlabel(r'$V_{in}$ (V)')
    ax2.set_ylabel(r'$V_{out}$ (V)')
    ax2.legend(loc='lower right', bbox_to_anchor=(1.0, 0.04), fontsize=9, frameon=True, framealpha=0.95)
    ax2.set_title('Operating point = the switching threshold $V_M$', fontsize=10.5, fontweight='bold')
    save(fig, 'de04_pyq_q18.png')


# ====================================================================================== 10. the circuit of question 14 (a gate whose two networks are not duals)
def fig_q14():
    fig, ax = plt.subplots(figsize=(5.4, 6.0), dpi=170)
    setup(ax, (-3.0, 4.6), (-2.7, 8.6))
    line(ax, [(0.5, 7.6), (2.3, 7.6)], WIRE_C, 2.4)
    text(ax, 0.2, 7.6, r'$V_{DD}$', ha='right')
    pa = mos(ax, 1.3, 6.0, 'p', gate='A')
    pb = mos(ax, 1.3, 4.0, 'p', gate='B')
    line(ax, [pa['T'], (pa['T'][0], 7.6)], PMOS_C, 1.9)
    line(ax, [pa['B'], pb['T']], PMOS_C, 1.9)
    yF = 2.4
    line(ax, [pb['B'], (pb['B'][0], yF)], PMOS_C, 1.9)
    na = mos(ax, 1.3, 1.4, 'n', gate='A')
    nb = mos(ax, 1.3, -0.6, 'n', gate='B')
    line(ax, [na['T'], (na['T'][0], yF)], NMOS_C, 1.9)
    line(ax, [na['B'], nb['T']], NMOS_C, 1.9)
    dot(ax, 1.85, yF)
    line(ax, [(1.85, yF), (3.3, yF)], WIRE_C, 1.8)
    dot(ax, 3.3, yF)
    text(ax, 3.65, yF, 'F', ha='left', size=13, weight='bold')
    line(ax, [nb['B'], (nb['B'][0], -1.9)], NMOS_C, 1.9)
    gnd(ax, 1.85, -1.9)
    save(fig, 'de04_q14_circuit.png')


# ====================================================================================== 11. 2019 Q40 and 2022 Q20: pass transistors charging a capacitor
def _pass_tools():
    def rail(ax, x0, x1, y, label):
        line(ax, [(x0, y), (x1, y)], WIRE_C, 2.4)
        text(ax, (x0 + x1) / 2, y + 0.42, label, size=11.5, weight='bold')

    def cap_to_ground(ax, x, y_top, h=1.6):
        """A capacitor hanging from the point (x, y_top); returns the y of the ground symbol."""
        c_top, c_bot = capacitor(ax, x, y_top - h / 2, h=h)
        gnd(ax, x, c_bot[1])
        return c_bot[1]
    return rail, cap_to_ground


PASS_YLIM = (-4.4, 8.9)


def _panel_q40_1(ax):
    rail, cap_to_ground = _pass_tools()
    # 2019 Q40, circuit 1
    setup(ax, (-2.6, 7.4), PASS_YLIM, '2019 Q40, circuit 1  ($V_{Tn}$ = 0.6 V)')
    t1 = mos(ax, 0.0, 5.0, 'n', gate='3 V')
    t2 = mos(ax, 4.6, 2.2, 'n', gate=None)
    rail(ax, t1['T'][0], t2['T'][0], 7.4, '3 V')
    line(ax, [t1['T'], (t1['T'][0], 7.4)], NMOS_C, 1.9)
    line(ax, [t2['T'], (t2['T'][0], 7.4)], NMOS_C, 1.9)
    x_node = t1['B']
    dot(ax, *x_node)
    line(ax, [x_node, (x_node[0], 2.2), t2['G']], WIRE_C, 1.7)
    text(ax, x_node[0] + 0.3, 3.25, 'X = 2.4 V', ha='left', size=10, color=NMOS_C)
    line(ax, [t2['B'], (t2['B'][0], 0.2)], NMOS_C, 1.9)
    dot(ax, t2['B'][0], 0.6)
    line(ax, [(t2['B'][0], 0.6), (6.2, 0.6)], WIRE_C, 1.7)
    text(ax, 6.35, 0.6, '$V_{out1}$', ha='left', size=11.5, weight='bold')
    g = cap_to_ground(ax, t2['B'][0], 0.2)
    text(ax, 2.4, -3.2, 'X = 3 − 0.6;  it is the gate of the second device', size=9.5, color=GREY)
    text(ax, 2.4, -3.8, '$V_{out1}$ = 2.4 − 0.6 = 1.8 V (two drops)', size=10.5, weight='bold')


def _panel_q40_2(ax):
    rail, cap_to_ground = _pass_tools()
    # 2019 Q40, circuit 2
    setup(ax, (-2.6, 4.6), PASS_YLIM, '2019 Q40, circuit 2  ($V_{Tn}$ = 0.6 V)')
    ys = (5.7, 3.3, 0.9)
    ms = [mos(ax, 0.0, y, 'n', gate='3 V') for y in ys]
    rail(ax, ms[0]['T'][0] - 0.6, ms[0]['T'][0] + 0.6, 7.4, '3 V')
    line(ax, [ms[0]['T'], (ms[0]['T'][0], 7.4)], NMOS_C, 1.9)
    for a_, b_ in zip(ms[:-1], ms[1:]):
        line(ax, [a_['B'], b_['T']], NMOS_C, 1.9)
        dot(ax, a_['B'][0], (a_['B'][1] + b_['T'][1]) / 2)
        text(ax, a_['B'][0] + 0.3, (a_['B'][1] + b_['T'][1]) / 2, '2.4 V', ha='left', size=10, color=NMOS_C)
    line(ax, [ms[-1]['B'], (ms[-1]['B'][0], -0.6)], NMOS_C, 1.9)
    dot(ax, ms[-1]['B'][0], -0.15)
    line(ax, [(ms[-1]['B'][0], -0.15), (2.4, -0.15)], WIRE_C, 1.7)
    text(ax, 2.55, -0.15, '$V_{out2}$', ha='left', size=11.5, weight='bold')
    cap_to_ground(ax, ms[-1]['B'][0], -0.6, h=1.4)
    text(ax, 1.0, -3.2, 'all three gates at 3 V', size=9.5, color=GREY)
    text(ax, 1.0, -3.8, '$V_{out2}$ = 2.4 V (one drop only)', size=10.5, weight='bold')


def _panel_q20_n(ax):
    rail, cap_to_ground = _pass_tools()
    # 2022 Q20, nMOS
    setup(ax, (-2.6, 4.6), (-1.8, 8.0), '2022 Q20, nMOS  ($V_T$ = +1 V)')
    m = mos(ax, 0.0, 4.2, 'n', gate='5 V')
    rail(ax, m['T'][0] - 0.6, m['T'][0] + 0.6, 6.6, '5 V')
    line(ax, [m['T'], (m['T'][0], 6.6)], NMOS_C, 1.9)
    line(ax, [m['B'], (m['B'][0], 2.0)], NMOS_C, 1.9)
    dot(ax, m['B'][0], 2.4)
    line(ax, [(m['B'][0], 2.4), (2.4, 2.4)], WIRE_C, 1.7)
    text(ax, 2.55, 2.4, '$V_1$', ha='left', size=11.5, weight='bold')
    cap_to_ground(ax, m['B'][0], 2.0, h=1.6)
    text(ax, 1.0, -0.45, 'stops when $V_{GS} = V_T$', size=9.5, color=GREY)
    text(ax, 1.0, -1.15, '$V_1$ = 5 − 1 = 4 V (weak 1)', size=10.5, weight='bold')


def _panel_q20_p(ax):
    rail, cap_to_ground = _pass_tools()
    # 2022 Q20, pMOS
    setup(ax, (-2.6, 4.6), (-1.8, 8.0), '2022 Q20, pMOS  ($V_T$ = −1 V)')
    m = mos(ax, 0.0, 4.2, 'p', gate='−5 V')
    rail(ax, m['T'][0] - 0.6, m['T'][0] + 0.6, 6.6, '5 V')
    line(ax, [m['T'], (m['T'][0], 6.6)], PMOS_C, 1.9)
    line(ax, [m['B'], (m['B'][0], 2.0)], PMOS_C, 1.9)
    dot(ax, m['B'][0], 2.4)
    line(ax, [(m['B'][0], 2.4), (2.4, 2.4)], WIRE_C, 1.7)
    text(ax, 2.55, 2.4, '$V_2$', ha='left', size=11.5, weight='bold')
    cap_to_ground(ax, m['B'][0], 2.0, h=1.6)
    text(ax, 1.0, -0.45, '$V_{SG}$ = 10 V, stops at $V_{SD}$ = 0', size=9.5, color=GREY)
    text(ax, 1.0, -1.15, '$V_2$ = 5 V (strong 1)', size=10.5, weight='bold')


def fig_pyq_pass():
    fig, axs = plt.subplots(1, 2, figsize=(9.4, 5.6), dpi=170, gridspec_kw={'width_ratios': [10.0, 7.2]})
    _panel_q40_1(axs[0])
    _panel_q40_2(axs[1])
    save(fig, 'de04_pyq_2019q40.png')
    fig, axs = plt.subplots(1, 2, figsize=(8.2, 5.6), dpi=170)
    _panel_q20_n(axs[0])
    _panel_q20_p(axs[1])
    save(fig, 'de04_pyq_2022q20.png')


# ====================================================================================== 12. 2019 Q53: sizing an inverter for V_M = V_DD / 2
def fig_q53():
    vdd_, vtn_, vtp_, un_, up_ = 3.0, 0.7, 0.9, 100.0, 40.0

    def pars(ratio):
        return dict(vdd=vdd_, kn=un_ * ratio, kp=up_, vtn=vtn_, vtp_abs=vtp_)

    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(12.6, 4.9), dpi=170, gridspec_kw={'width_ratios': [1.0, 1.15]})
    for ratio, col, ls, lab in ((0.4, GREY, '--', 'equal thresholds assumed: 0.400'), (0.3, PURPLE, '-.', 'no square root: 0.300'), (0.225, '#111111', '-', 'correct sizing: 0.225')):
        pts = vtc_points(pars(ratio), 0.005)
        ax.plot([t[0] for t in pts], [t[1] for t in pts], color=col, lw=2.4 if ratio == 0.225 else 1.6, ls=ls, label=lab)
    ax.plot([0, vdd_], [0, vdd_], color=ORANGE, lw=1.3, label=r'$V_{out}=V_{in}$')
    ax.plot([1.5], [1.5], 'o', color=ORANGE, ms=9, zorder=7)
    ax.annotate(r'$V_M=V_{DD}/2=1.5$ V' + '\nat (W/L)$_n$/(W/L)$_p$\n= 0.225', (1.5, 1.5), xytext=(1.95, 0.22), fontsize=10.5, color=ORANGE,
                arrowprops=dict(arrowstyle='->', color=ORANGE, lw=1.3))
    ax.set_xlim(0, vdd_)
    ax.set_ylim(0, 3.15)
    ax.set_xlabel(r'$V_{in}$ (V)')
    ax.set_ylabel(r'$V_{out}$ (V)')
    ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.15), ncol=2, fontsize=9, frameon=False)
    ax.set_title('Transfer curves ($V_{DD}$ = 3 V, $V_{Tn}$ = 0.7 V, $|V_{Tp}|$ = 0.9 V)', fontsize=10.5, fontweight='bold')
    xs = [0.10 + 0.005 * i for i in range(0, 181)]
    ax2.plot(xs, [C.v_m(**pars(x)) for x in xs], color='#111111', lw=2.2)
    ax2.axhline(1.5, color=ORANGE, lw=1.2, ls=':')
    ax2.axvspan(0.210, 0.230, color=GREEN, alpha=0.25, lw=0, label='official key: 0.210 to 0.230')
    for x, col, lab, tx, ty in ((0.225, GREEN, '0.225', 0.30, 1.64), (0.3, PURPLE, '0.300', 0.43, 1.57), (0.4, GREY, '0.400', 0.52, 1.44)):
        v = C.v_m(**pars(x))
        ax2.plot([x], [v], 'o', color=col, ms=8, zorder=7)
        ax2.annotate(f'{lab}:  $V_M$ = {v:.3f} V', (x, v), xytext=(tx, ty), fontsize=9.5, color=col, arrowprops=dict(arrowstyle='-', color=col, lw=0.9))
    ax2.set_xlim(0.1, 1.0)
    ax2.set_ylim(1.2, 1.75)
    ax2.set_xlabel('(W/L)$_n$ / (W/L)$_p$')
    ax2.set_ylabel(r'switching threshold $V_M$ (V)')
    ax2.legend(loc='upper right', fontsize=9)
    ax2.set_title('A narrow key: 0.225 ± 0.015 holds $V_M$ within 0.03 V of 1.5 V', fontsize=10.5, fontweight='bold')
    save(fig, 'de04_pyq_2019q53.png')


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    which = sys.argv[1:] or ['symbols', 'vtc', 'vtc_beta', 'gates', 'pass', 'tristate', 'energy', 'pyq_circuits', 'q18', 'q14', 'pyq_pass', 'q53']
    funcs = {'symbols': fig_symbols, 'vtc': fig_vtc, 'vtc_beta': fig_vtc_beta, 'gates': fig_gates, 'pass': fig_pass, 'tristate': fig_tristate,
             'energy': fig_energy, 'pyq_circuits': fig_pyq_circuits, 'q18': fig_q18, 'q14': fig_q14, 'pyq_pass': fig_pyq_pass, 'q53': fig_q53}
    for w in which:
        funcs[w]()
