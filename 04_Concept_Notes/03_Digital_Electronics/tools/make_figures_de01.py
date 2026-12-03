"""Regenerates every Day 1 figure in ../figures (prefix de01_).   Needs: matplotlib numpy"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
sys.path.insert(0, HERE)

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch, Rectangle, Wedge
from fig_helpers import COLORS, Figs

import digital_lib as L

f = Figs(os.path.join(HERE, '..', 'figures'))
C0, C1, C2, C3, C4 = COLORS[0], COLORS[1], COLORS[2], COLORS[3], COLORS[4]
NEG, POS, GREY = '#fde0dd', '#deebf7', '#f0f0f0'

# ------------------------------------------------------------------ the 16 four-bit patterns in every representation
fig, ax = plt.subplots(figsize=(8.2, 6.6))
ax.axis('off')
cols = ['bits', 'unsigned', 'sign-\nmagnitude', "1's\ncomplement", "2's\ncomplement", 'excess-8']
rows, colors = [], []
for u in range(16):
    p = format(u, '04b')
    sm, oc, tc = L.from_sign_magnitude(p), L.from_ones_complement(p), L.from_twos_complement(p)
    vals = [u, sm, oc, tc, u - 8]
    txt = [str(u), '-0' if p == '1000' else str(sm), '-0' if p == '1111' else str(oc), str(tc), str(u - 8)]
    rows.append([p] + txt)
    colors.append([GREY] + [NEG if (v < 0 or t.startswith('-')) else POS for v, t in zip(vals, txt)])
tab = ax.table(cellText=rows, colLabels=cols, cellColours=colors, colColours=['#d9d9d9'] * 6, loc='center', cellLoc='center')
tab.auto_set_font_size(False)
tab.set_fontsize(11)
tab.scale(1, 1.42)
for (r, c), cell in tab.get_celld().items():
    cell.set_edgecolor('white')
    if r == 0:
        cell.set_height(cell.get_height() * 1.6)
        cell.set_text_props(weight='bold')
ax.set_title('all 16 four-bit patterns read in five ways (red = negative)', fontsize=12)
f.savefig(fig, 'de01_codes_table')

# ------------------------------------------------------------------ two's complement wheel
fig, ax = plt.subplots(figsize=(6.4, 6.4))
ax.set_aspect('equal')
ax.axis('off')
for u in range(16):
    a0 = 90 - (u + 0.5) * 22.5
    a1 = a0 + 22.5
    signed = L.from_twos_complement(format(u, '04b'))
    col = POS if signed >= 0 else NEG
    ax.add_patch(Wedge((0, 0), 1.0, a0, a1, width=0.38, fc=col, ec='white', lw=1.5))
    th = np.radians((a0 + a1) / 2)
    ax.text(1.12 * np.cos(th), 1.12 * np.sin(th), format(u, '04b'), ha='center', va='center', fontsize=9.5, family='monospace')
    ax.text(0.81 * np.cos(th), 0.81 * np.sin(th), str(u), ha='center', va='center', fontsize=10, color='#222222')
    ax.text(0.5 * np.cos(th), 0.5 * np.sin(th), str(signed), ha='center', va='center', fontsize=10.5, weight='bold', color=C1 if signed < 0 else C0)
ax.text(0, 0.0, "2's\ncomplement", ha='center', va='center', fontsize=10.5)
# the overflow boundary between 0111 (+7) and 1000 (-8)
th = np.radians(90 - 7.5 * 22.5)
ax.plot([0.63 * np.cos(th), 1.02 * np.cos(th)], [0.63 * np.sin(th), 1.02 * np.sin(th)], color='k', lw=2.4, ls='--')
ax.text(0.0, -1.42, '+7 → +8 wraps to −8 here: signed overflow', ha='center', fontsize=10.5, color='k')
ax.text(0, 1.38, 'adding 1 moves one step clockwise', ha='center', va='center', fontsize=10, color='0.3')
ax.text(0, -1.58, 'outer: bit pattern · middle: unsigned value · inner: signed value', ha='center', fontsize=9.5, color='0.35')
ax.set_xlim(-1.4, 1.4); ax.set_ylim(-1.7, 1.45)
f.savefig(fig, 'de01_twos_wheel')

# ------------------------------------------------------------------ IEEE 754 layouts and a worked decode
fig, ax = plt.subplots(figsize=(11.2, 4.6))
ax.axis('off')
ax.set_xlim(0, 32); ax.set_ylim(-4.6, 4.6)
bits = L.f32_bits(-6.625)
fields = [(0, 1, C1, 'sign\n1 bit'), (1, 9, C2, 'exponent  (bias 127)\n8 bits'), (9, 32, C0, 'fraction  (hidden leading 1)\n23 bits')]
for a, b, col, lab in fields:
    for i in range(a, b):
        ax.add_patch(Rectangle((i, 2.0), 1, 1.1, fc=col, ec='white', alpha=0.85))
        ax.text(i + 0.5, 2.55, bits[i], ha='center', va='center', fontsize=9, color='white', weight='bold', family='monospace')
    ax.text((a + b) / 2, 3.55, lab, ha='center', va='bottom', fontsize=9.5, color=col)
ax.text(-0.3, 2.55, 'single\n(32 bit)', ha='right', va='center', fontsize=10)
# double precision, proportional
tot = 64.0
x0 = 0.0
for n, col, lab in ((1, C1, ''), (11, C2, 'exponent: 11 bits'), (52, C0, 'fraction: 52 bits')):
    w = n / tot * 32
    ax.add_patch(Rectangle((x0, 0.2), w, 1.1, fc=col, ec='white', alpha=0.85))
    ax.text(x0 + w / 2, 0.75, lab, ha='center', va='center', fontsize=9, color='white', weight='bold')
    x0 += w
ax.text(-0.3, 0.75, 'double\n(64 bit, bias 1023)', ha='right', va='center', fontsize=10)
lines = ['Decode 0xC0D40000:   sign = 1 (negative)     exponent = 10000001₂ = 129, so 129 − 127 = 2     fraction = .10101₂',
         'value = (−1)^s × 1.fraction × 2^(e − bias) = −1.10101₂ × 2² = −110.101₂ = −(4 + 2 + 0.5 + 0.125) = −6.625']
for k, t in enumerate(lines):
    ax.text(16, -1.4 - 1.25 * k, t, ha='center', va='center', fontsize=10.2)
ax.text(16, -4.0, 'normal numbers: value = (−1)^s · 1.f · 2^(e − bias);   e = 0: zero / subnormal;   e = all ones: ∞ / NaN', ha='center', fontsize=9.8, color='0.3')
f.savefig(fig, 'de01_ieee754')

# ------------------------------------------------------------------ reflected Gray code
fig, ax = plt.subplots(figsize=(9.6, 3.9))
ax.axis('off')
ax.set_xlim(0, 12.6); ax.set_ylim(-0.9, 9.3)
seqs = {1: ['0', '1'], 2: ['00', '01', '11', '10'], 3: ['000', '001', '011', '010', '110', '111', '101', '100']}
xs = {1: 0.8, 2: 4.6, 3: 8.4}
dy = 0.95
for n, seq in seqs.items():
    x = xs[n]
    ax.text(x + 0.45, 8.75, f'{n}-bit Gray', ha='center', fontsize=11, weight='bold')
    m = len(seq)
    for i, sq in enumerate(seq):
        y = 7.8 - i * dy
        ax.text(x, y, sq[0], family='monospace', fontsize=13, ha='left', va='center', color=C0 if i < m // 2 else C1, weight='bold')
        ax.text(x + 0.2, y, sq[1:], family='monospace', fontsize=13, ha='left', va='center', color='k')
    ym = 7.8 - (m // 2 - 0.5) * dy
    ax.plot([x - 0.3, x + 1.1], [ym, ym], color='0.4', ls='--', lw=1.3)
    ax.text(x + 1.2, ym, 'mirror', fontsize=8.5, color='0.4', va='center')
ax.text(6.3, -0.55, 'n-bit code = (0 + the (n−1)-bit code) followed by (1 + the (n−1)-bit code written in reverse);   g = b ⊕ (b >> 1);   neighbours differ in exactly one bit', ha='center', fontsize=9.2, color='0.25')
f.savefig(fig, 'de01_gray')

# ------------------------------------------------------------------ overflow: the carry into and out of the MSB
fig, axs = plt.subplots(1, 3, figsize=(12.4, 3.5))
cases = [('0101', '0100', '5 + 4'), ('1011', '1010', '(−5) + (−6)'), ('0011', '1110', '3 + (−2)')]
X = lambda pos: 2.6 + 0.85 * pos            # pos 0 = MSB ... pos 3 = LSB
for ax, (a, b, lab) in zip(axs, cases):
    ax.axis('off'); ax.set_xlim(0, 6.2); ax.set_ylim(0, 6)
    s_, cout, ovf = L.add_flags(a, b)
    cin = [0] * 4                                  # carry INTO bit position i (index 0 = LSB)
    c = 0
    for i in range(4):
        cin[i] = c
        t = int(a[3 - i]) + int(b[3 - i]) + c
        c = t >> 1
    cin_msb = cin[3]
    ax.text(3.1, 5.6, lab, ha='center', fontsize=11.5, weight='bold')
    ax.text(0.2, 4.55, 'carry', fontsize=10, ha='left', color='0.4')
    ax.text(X(-1), 4.95, 'out', fontsize=8.5, ha='center', color='0.4')
    ax.text(X(-1), 4.55, str(cout), fontsize=12, ha='center', family='monospace', weight='bold', color=C1 if cout != cin_msb else C2)
    for pos in range(4):
        i = 3 - pos
        ax.text(X(pos), 4.55, str(cin[i]), fontsize=12, ha='center', family='monospace', weight='bold' if i == 3 else None, color=C3 if i == 3 else '0.4')
    ax.text(X(0), 4.95, 'into MSB', fontsize=8.5, ha='center', color=C3)
    for txt, y in ((a, 3.75), (b, 3.0)):
        for pos, ch in enumerate(txt):
            ax.text(X(pos), y, ch, fontsize=13, ha='center', family='monospace')
    ax.text(0.9, 3.0, '+', fontsize=13, ha='center')
    ax.plot([1.1, 6.0], [2.65, 2.65], color='k', lw=1.2)
    for pos, ch in enumerate(s_):
        ax.text(X(pos), 2.2, ch, fontsize=13, ha='center', family='monospace', weight='bold')
    va, vb, vs = L.from_twos_complement(a), L.from_twos_complement(b), L.from_twos_complement(s_)
    ax.text(3.1, 1.3, f'{va} + {vb} = {va + vb};  stored result = {vs}', ha='center', fontsize=10)
    ax.text(3.1, 0.45, f'carry in = {cin_msb}, carry out = {cout}  →  ' + ('OVERFLOW' if ovf else 'no overflow'), ha='center', fontsize=10.5, color=C1 if ovf else C2, weight='bold')
fig.tight_layout()
f.savefig(fig, 'de01_overflow')

# ------------------------------------------------------------------ 2020 Q38
fig, ax = plt.subplots(figsize=(10.8, 3.5))
ax.axis('off'); ax.set_xlim(0, 12); ax.set_ylim(0, 6)
ax.text(6, 5.55, '2020 Q38: the pattern 1100 read three ways, then P + Q + R in 6-bit 2\'s complement', ha='center', fontsize=11.5, weight='bold')
panels = [('sign-magnitude  (P)', 'sign bit 1 → negative\nmagnitude 100₂ = 4', 'P = −4', 0.3),
          ("1's complement  (Q)", 'MSB = 1 → negative\ninvert 1100 → 0011 = 3', 'Q = −3', 4.2),
          ("2's complement  (R)", 'MSB = 1 → negative\ninvert + 1: 0011 + 1 = 0100 = 4', 'R = −4', 8.1)]
for t, body, res, x in panels:
    ax.add_patch(FancyBboxPatch((x, 2.5), 3.6, 2.5, boxstyle='round,pad=0.05', fc='#f7f7f7', ec='0.6'))
    ax.text(x + 1.8, 4.65, t, ha='center', fontsize=10.5, weight='bold')
    ax.text(x + 1.8, 3.75, body, ha='center', va='center', fontsize=9.8)
    ax.text(x + 1.8, 2.85, res, ha='center', fontsize=12, color=C1, weight='bold')
ax.text(6, 1.65, 'P + Q + R = −4 − 3 − 4 = −11      6-bit: 2⁶ − 11 = 64 − 11 = 53 = 110101₂', ha='center', fontsize=11.5)
ax.text(6, 0.7, 'answer: (A) 110101        (B) = −14,  (C) = −3,  (D) = −7 in 6-bit 2\'s complement', ha='center', fontsize=10.5, color='0.35')
f.savefig(fig, 'de01_pyq_2020q38')

f.cleanup()
print('figures written to', f.out)
