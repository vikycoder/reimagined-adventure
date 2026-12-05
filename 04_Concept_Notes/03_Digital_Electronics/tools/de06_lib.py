"""Helpers shared by verify_de06.py and make_figures_de06.py (Day 6: multiplexers, the residue method, decoders, encoders).

    tree_count(fanins)            number of multiplexers per level (data side first) and in total, for a tree with these fan-ins
    residue_symbol(f0, f1)        data input needed when the function is f0 at x = 0 and f1 at x = 1: '0', '1', 'x' or "x'"
    mux_inputs(tt, n, data_var)   the data inputs of the 2^(n-1):1 multiplexer that realises the truth table `tt` (index m, variable 0 = MSB)
    mux_function(data, n, data_var)   the inverse: the truth table realised by a multiplexer with these data inputs
"""
import math


def tree_count(fanins):
    """Number of multiplexers in a tree whose levels (data side first) have the fan-ins `fanins`: per-level counts, total."""
    n = math.prod(fanins)
    cnt, lvl = [], n
    for f in fanins:
        lvl //= f
        cnt.append(lvl)
    return cnt, sum(cnt)


def residue_symbol(f0, f1):
    """Data input for a select combination where the function is f0 at x = 0 and f1 at x = 1."""
    return {(0, 0): '0', (1, 1): '1', (0, 1): 'x', (1, 0): "x'"}[(f0, f1)]


def mux_inputs(tt, n, data_var):
    """Data inputs of the 2^(n-1):1 MUX for the function tt (index m with variable 0 = MSB), when `data_var` is the data variable
    and the other variables, in their original order, are the select lines (the first of them the MSB select)."""
    others = [v for v in range(n) if v != data_var]
    out = []
    for k in range(1 << (n - 1)):
        bits = {others[i]: (k >> (n - 2 - i)) & 1 for i in range(n - 1)}
        vals = []
        for xv in (0, 1):
            m = 0
            for v in range(n):
                m = (m << 1) | (xv if v == data_var else bits[v])
            vals.append(tt[m])
        out.append(residue_symbol(*vals))
    return out


def mux_function(data, n, data_var):
    """Inverse: the truth table realised by a 2^(n-1):1 MUX with these data inputs ('0', '1', 'x', "x'")."""
    others = [v for v in range(n) if v != data_var]
    tt = []
    for m in range(1 << n):
        bits = [(m >> (n - 1 - i)) & 1 for i in range(n)]
        k = 0
        for v in others:
            k = (k << 1) | bits[v]
        xv = bits[data_var]
        d = data[k]
        tt.append({'0': 0, '1': 1, 'x': xv, "x'": 1 - xv}[d])
    return tuple(tt)


# ------------------------------------------------------------------------------------------------ decoders, encoders, priority encoders
def hc138(G1, G2A, G2B, C, B, A):
    """SN74HC138 (Texas Instruments data sheet, Table 8-1): active-low outputs Y0..Y7; enabled when G1 = 1 and G2A = G2B = 0."""
    y = [1] * 8
    if G1 == 1 and G2A == 0 and G2B == 0:
        y[4 * C + 2 * B + A] = 0
    return y


def enc8(d):
    """Octal-to-binary encoder of Gate-O-Pedia p. 5.38: A = D4+D5+D6+D7, B = D2+D3+D6+D7, C = D1+D3+D5+D7 (D0 is not connected)."""
    return ((d[4] | d[5] | d[6] | d[7]) << 2) | ((d[2] | d[3] | d[6] | d[7]) << 1) | (d[1] | d[3] | d[5] | d[7])


def pe4(d3, d2, d1, d0):
    """Priority encoder, D3 highest priority: (code = index of the highest active input, valid)."""
    for i, d in ((3, d3), (2, d2), (1, d1), (0, d0)):
        if d:
            return i, 1
    return 0, 0


def pe_n(bits):
    """(index of the highest active input, valid) of a list of bits (index 0 = lowest priority)."""
    for i in range(len(bits) - 1, -1, -1):
        if bits[i]:
            return i, 1
    return 0, 0


def pe16_built(x):
    """16-to-4 priority encoder built from five 4-to-2 priority encoders and two 4:1 multiplexers (a 2-bit-wide 4:1 multiplexer)."""
    groups = [x[4 * g:4 * g + 4] for g in range(4)]
    first = [pe_n(g) for g in groups]                                  # four 4-to-2 encoders: (code, valid)
    G, V = pe_n([v for _, v in first])                                 # fifth encoder looks at the four valid bits
    low = first[G][0]                                                  # the multiplexers select the code of the winning group
    return (4 * G + low) if V else 0, V


def hc148(EI, I):
    """SN74HC148 (Texas Instruments data sheet, Table 8-1): inputs and outputs are active LOW (level 1 = H, 0 = L), EI enable input,
    EO enable output, GS group signal. Returns (A2, A1, A0, GS, EO)."""
    if EI == 1:
        return (1, 1, 1, 1, 1)
    low = [i for i in range(8) if I[i] == 0]
    if not low:
        return (1, 1, 1, 1, 0)
    code = max(low) ^ 7                                                # the code is output active low
    return ((code >> 2) & 1, (code >> 1) & 1, code & 1, 0, 1)


def cascade16(I16):
    """Two 74HC148 for 16 lines (Figure 9-1 of the data sheet, the version with 2-input AND gates for active-low data):
    returns (A3, A2, A1, A0, GS), all active low."""
    hi = hc148(0, I16[8:16])                                           # high chip: external enable active (L); its EO enables the low chip
    lo = hc148(hi[4], I16[0:8])
    A = [hi[0] & lo[0], hi[1] & lo[1], hi[2] & lo[2]]                  # A2, A1, A0: AND of the two chips (an idle chip outputs HHH)
    A3 = hi[3]                                                         # MSB: GS of the high chip (L when a line 8..15 is active)
    GS = hi[3] & lo[3]                                                 # L when any of the 16 lines is active
    return A3, A[0], A[1], A[2], GS
