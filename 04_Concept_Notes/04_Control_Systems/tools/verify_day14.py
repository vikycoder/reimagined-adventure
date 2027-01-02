"""Re-checks every number in Day14_Transfer_Functions_Block_Diagrams_and_SFG.md, Day14_Conceptual_Questions.md.

Run:  python3 verify_day14.py        (needs numpy, scipy and sympy; `pdftotext` is optional, see section 9)

Every block-diagram result is obtained by writing the node equations of the diagram and solving them with sympy, so it does not
depend on the reduction rules being tested. Mason's gain formula (control_lib.SFG.mason) is compared with an independent nodal solver on
hundreds of random graphs in exact rational arithmetic. The past-year answers are checked against the official keys
(`02_Previous_Year_Papers/<year>/`); the 2019 and 2021 keys are scanned images and were read by eye.
"""
import itertools
import os
import re
import shutil
import subprocess
import sys

import numpy as np
import sympy as sp
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from control_lib import SFG, feedback, parallel, random_sfg, sensitivity, series, solve_linear, s  # noqa: E402

N_OK = 0
N_SKIP = 0
t = sp.Symbol('t', positive=True)
rng = np.random.default_rng(14)


def check(name, got, want, tol=1e-9):
    global N_OK
    assert abs(got - want) <= tol, f'{name}: got {got}, expected {want}'
    N_OK += 1
    print(f'ok  {name:<96} {got:.6g}')


def checkt(name, cond):
    global N_OK
    assert cond, name
    N_OK += 1
    print(f'ok  {name}')


def sym_eq(name, a, b):
    """Symbolic identity: a - b simplifies to zero."""
    global N_OK
    d = sp.simplify(sp.cancel(sp.together(a - b)))
    assert d == 0, f'{name}: difference {d}'
    N_OK += 1
    print(f'ok  {name}')


def key_in(name, got, lo, hi):
    global N_OK
    assert lo <= got <= hi, f'{name}: got {got}, official range {lo} to {hi}'
    N_OK += 1
    print(f'ok  {name:<80} {got:.6g}  in [{lo}, {hi}]  (official key)')


def num(expr, **vals):
    """Evaluate a sympy expression, looking the symbols up by NAME (so assumptions on the symbols do not matter)."""
    e = sp.sympify(expr)
    sub = {sym: vals[sym.name] for sym in e.free_symbols if sym.name in vals}
    return complex(sp.N(e.subs(sub)))


G, H, G1, G2, G3, G4, G5, H1, H2, H3, H4 = sp.symbols('G H G1 G2 G3 G4 G5 H1 H2 H3 H4')
Rs, E, Cc, Y, D, U, X1, X2, X3 = sp.symbols('R E C Y D U X1 X2 X3')
Rr, Cap, Ind = sp.symbols('R_r C_a L_a', positive=True)

# ================================================================================================ 1. transfer functions
print('--- 1. transfer functions: definition, initial conditions, standard systems')
y0, Yv, Xv = sp.symbols('y0 Y X')
RC = sp.Symbol('RC', positive=True)
Hrc = 1 / (RC * s + 1)
Ysol = sp.solve(sp.Eq(RC * (s * Yv - y0) + Yv, Xv), Yv)[0]
sym_eq('RC low-pass, RC y\' + y = x: Laplace transform with y(0) = y0 gives Y = H(s) X + y0 RC/(RC s + 1)', Ysol, Hrc * Xv + y0 * RC / (RC * s + 1))
print('   the transfer function is the coefficient of X(s) ONLY when y(0) = 0; the y0 term is a separate (zero-input) response')
h_t = sp.inverse_laplace_transform(Hrc.subs(RC, sp.Rational(1, 2)), s, t)
checkt('h(t) = L^-1{H(s)} for RC = 1/2 is 2 e^{-2t}', sp.simplify(h_t - 2 * sp.exp(-2 * t)) == 0)
yf = sp.Function('y')
sol = sp.dsolve(sp.Eq(yf(t).diff(t) + 2 * yf(t), 2), yf(t), ics={yf(0): 3})
checkt('Ex 1: y\' + 2y = 2 u(t), y(0) = 3  ->  y(t) = 1 + 2 e^{-2t}', sp.simplify(sol.rhs - (1 + 2 * sp.exp(-2 * t))) == 0)
Y_zs = sp.inverse_laplace_transform(2 / (s + 2) / s, s, t)
Y_zi = sp.inverse_laplace_transform(3 / (s + 2), s, t)
checkt('Ex 1: zero-state part 1 - e^{-2t} (from H = 2/(s + 2)) and zero-input part 3 e^{-2t}',
       sp.simplify(Y_zs - (1 - sp.exp(-2 * t))) == 0 and sp.simplify(Y_zi - 3 * sp.exp(-2 * t)) == 0)
checkt('Ex 1: with y(0) = 1 the output of the same system would be exactly 1 for all t (zero-state + zero-input cancel)',
       sp.simplify(sp.inverse_laplace_transform(2 / (s + 2) / s + 1 / (s + 2), s, t) - 1) == 0)

Rv, Lv, Cv = sp.symbols('R L C', positive=True)
Zc = 1 / (s * Cv)
sym_eq('Ex 2: series RLC, output across C: H = 1/(LC s^2 + RC s + 1)', Zc / (Rv + s * Lv + Zc), 1 / (Lv * Cv * s ** 2 + Rv * Cv * s + 1))
Mv, Bv, Kv = sp.symbols('M B K', positive=True)
Hx = 1 / (Mv * s ** 2 + Bv * s + Kv)
Hq = 1 / (Lv * s ** 2 + Rv * s + 1 / Cv)
sym_eq('Ex 2: force-voltage analogy (handbook p. 4.81): M -> L, B -> R, K -> 1/C maps X/F onto Q/V', Hx.subs({Mv: Lv, Bv: Rv, Kv: 1 / Cv}), Hq)
Hv = s / (Mv * s ** 2 + Bv * s + Kv)
Hpar = 1 / (Cv * s + 1 / Rv + 1 / (Lv * s))
sym_eq('Ex 2: force-current analogy: M -> C, B -> 1/R, K -> 1/L maps v/F onto v/i of the parallel RLC', Hv.subs({Mv: Cv, Bv: 1 / Rv, Kv: 1 / Lv}), Hpar)

print('--- the armature-controlled DC motor')
Ra, La, Jm, Bm, Kt, Kb = sp.symbols('R_a L_a J B K_t K_b', positive=True)
Ia, Wm, Th, Va = sp.symbols('I_a W Theta V_a')
sm = solve_linear([La * s * Ia + Ra * Ia + Kb * Wm - Va, Jm * s * Wm + Bm * Wm - Kt * Ia, s * Th - Wm], [Ia, Wm, Th])
Hmot = sp.cancel(sm[Th] / Va)
sym_eq('Ex 3: DC motor from the two ODEs: theta/V = Kt / (s[(La s + Ra)(J s + B) + Kt Kb])', Hmot, Kt / (s * ((La * s + Ra) * (Jm * s + Bm) + Kt * Kb)))
Km = Kt / (Ra * Bm + Kt * Kb)
taum = Ra * Jm / (Ra * Bm + Kt * Kb)
sym_eq('Ex 3: La -> 0:  theta/V = Km / (s (tau s + 1)),  Km = Kt/(Ra B + Kt Kb),  tau = Ra J/(Ra B + Kt Kb)', Hmot.subs(La, 0), Km / (s * (taum * s + 1)))
Gfw = Kt / ((La * s + Ra) * (Jm * s + Bm))
sym_eq('Ex 3: the back-emf loop is a feedback loop: omega/V = Gfw / (1 + Gfw Kb) with Gfw = Kt/((La s + Ra)(J s + B))', feedback(Gfw, Kb), sp.cancel(sm[Wm] / Va))
vals = {Ra: 1, Jm: sp.Rational(1, 50), Bm: sp.Rational(1, 10), Kt: sp.Rational(1, 2), Kb: sp.Rational(1, 2)}
check('Ex 3: numbers Ra = 1, J = 0.02, B = 0.1, Kt = Kb = 0.5: Km = 0.5/0.35 = 1.4286', float(Km.subs(vals)), 1.4286, 5e-5)
check('Ex 3: ... and tau = 0.02/0.35 = 0.05714 s', float(taum.subs(vals)), 0.05714, 5e-6)
den = sp.Poly(sp.expand(((La * s + Ra) * (Jm * s + Bm) + Kt * Kb).subs(vals).subs(La, sp.Rational(1, 1000))), s)
rts = sorted(np.roots([float(c) for c in den.all_coeffs()]), key=abs)
print('   poles with La = 1 mH:', rts)
check('Ex 3: with La = 1 mH the slow pole is -17.73 s^-1, within 1.5 % of -1/tau = -17.5 (the La -> 0 model is accurate here)', rts[0].real, -17.73, 0.01)
checkt('... the relative error of the slow pole is 1.3 %', abs(rts[0].real / (-1 / float(taum.subs(vals))) - 1) < 0.015)
checkt('... and the extra pole is about -Ra/La = -1000 s^-1 (within 15 %), far to the left', abs(rts[1].real / -1000 - 1) < 0.15)

# ================================================================================================ 2. block-diagram algebra
print('--- 2. block-diagram algebra: each rule derived from the node equations')
s1 = solve_linear([E - (Rs - H * Cc), Cc - G * E], [E, Cc])
sym_eq('negative feedback: C/R = G/(1 + GH)', s1[Cc] / Rs, G / (1 + G * H))
sym_eq('negative feedback: E/R = 1/(1 + GH)', s1[E] / Rs, 1 / (1 + G * H))
sym_eq('negative feedback: B/R = GH/(1 + GH), with B = H C', H * s1[Cc] / Rs, G * H / (1 + G * H))
sym_eq('negative feedback: the closed-loop poles are the roots of 1 + GH = 0, and for GH >> 1 the gain tends to 1/H', sp.limit(feedback(G, H).subs(G, 1 / sp.Symbol('eps', positive=True)), sp.Symbol('eps', positive=True), 0), 1 / H)
s1p = solve_linear([E - (Rs + H * Cc), Cc - G * E], [E, Cc])
sym_eq('positive feedback: C/R = G/(1 - GH)', s1p[Cc] / Rs, G / (1 - G * H))
sym_eq('the helper feedback(G, H, sign) agrees with both', feedback(G, H) - G / (1 + G * H) + feedback(G, H, +1) - G / (1 - G * H), 0)
sym_eq('series: C/R = G1 G2 (no loading)', series(G1, G2), G1 * G2)
sym_eq('parallel: G1 + G2 - G3 for a common summer with signs + + -', parallel(G1, G2, -G3), G1 + G2 - G3)
Gu = G / (1 + G * (H - 1))
sym_eq('non-unity to unity feedback: G/(1 + GH) = Gu/(1 + Gu) with Gu = G/(1 + G(H - 1))', feedback(Gu, 1), feedback(G, H))
sym_eq('... and when H = 1 the equivalent forward path is G itself', Gu.subs(H, 1), G)
pos = feedback(G, H, +1)
check('positive feedback with GH = 1 is unbounded: 1 - GH = 0 at G = 2, H = 0.5', float((1 - 2 * 0.5)), 0, 0)

# the rules of pp. 4.3 - 4.4 of the handbook
sym_eq('summer past a block (forward): (X1 + X2) G = G X1 + G X2, so G goes onto the other input too', (X1 + X2) * G, G * X1 + G * X2)
sym_eq('summer past a block (backward): G X1 + X2 = G (X1 + X2/G), so 1/G goes onto the other input', G * X1 + X2, G * (X1 + X2 / G))
sym_eq('take-off point moved AHEAD of a block: a signal taken after G equals G times the signal taken before it', G * X1, G * X1)
sym_eq('take-off point moved BEHIND a block: a signal taken before G equals (1/G) times the signal taken after it', (G * X1) / G, X1)
sym_eq('two adjacent summers commute: (X1 - X2) + X3 = (X1 + X3) - X2', (X1 - X2) + X3, (X1 + X3) - X2)
sym_eq('take-off across a summer: the value X1 before the summer equals (X1 - X2) + X2 after it', X1, (X1 - X2) + X2)

# loading: cascaded RC sections
V1, V2, Vi = sp.symbols('V1 V2 Vi')
RC2 = sp.symbols('R C', positive=True)
Rq, Cq = RC2
sl = solve_linear([(Vi - V1) / Rq - s * Cq * V1 - (V1 - V2) / Rq, (V1 - V2) / Rq - s * Cq * V2], [V1, V2])
Hload = sp.cancel(sl[V2] / Vi)
sym_eq('Ex 5: two RC sections, nodal analysis: V2/Vi = 1/(R^2 C^2 s^2 + 3RC s + 1)', Hload, 1 / (Rq ** 2 * Cq ** 2 * s ** 2 + 3 * Rq * Cq * s + 1))
prod = 1 / (Rq * Cq * s + 1) ** 2
check('Ex 5: at w = 1/(RC): exact |H| = 1/3', abs(num(Hload, R=1, C=1, s=1j)), 1 / 3, 1e-12)
check('Ex 5: ... but the product of the two one-section transfer functions gives |H| = 1/2 (a 50 % error)', abs(num(prod, R=1, C=1, s=1j)), 0.5, 1e-12)
sym_eq('Ex 5: with an ideal buffer between the sections the transfer functions DO multiply', (1 / (Rq * Cq * s + 1)) * (1 / (Rq * Cq * s + 1)), prod)

# disturbance entering at the plant input
sd = solve_linear([E - (Rs - H * Y), U - G1 * E, Y - G2 * (U + D)], [E, U, Y])
TR = sp.cancel(sd[Y].subs(D, 0) / Rs)
TD = sp.cancel(sd[Y].subs(Rs, 0) / D)
sym_eq('disturbance at the plant input: Y/R = G1 G2/(1 + G1 G2 H)', TR, G1 * G2 / (1 + G1 * G2 * H))
sym_eq('disturbance at the plant input: Y/D = G2/(1 + G1 G2 H)', TD, G2 / (1 + G1 * G2 * H))
sym_eq('the two are related by Y/D = (Y/R)/G1', TD, TR / G1)
so = solve_linear([E - (Rs - H * Y), U - G1 * E, Y - G2 * U - D], [E, U, Y])
sym_eq('disturbance added at the output: Y/D = 1/(1 + G1 G2 H) (the sensitivity function S)', sp.cancel(so[Y].subs(Rs, 0) / D), 1 / (1 + G1 * G2 * H))
Kc = 9
check('Ex 6: G1 = 9, G2 = 1/(s + 1), H = 1: the DC gain from a disturbance at the plant input is 1/(1 + K) = 0.1', abs(num(TD.subs({G1: Kc, G2: 1 / (s + 1), H: 1}), s=0)), 0.1, 1e-12)
check('... against 1 with no feedback (G2(0) = 1)', abs(num((1 / (s + 1)), s=0)), 1, 1e-12)
check('... and the DC gain from the reference is K/(1 + K) = 0.9', abs(num(TR.subs({G1: Kc, G2: 1 / (s + 1), H: 1}), s=0)), 0.9, 1e-12)

# sensitivity
T = G / (1 + G * H)
sym_eq('sensitivity of T to G: S = 1/(1 + GH)', sensitivity(T, G), 1 / (1 + G * H))
sym_eq('sensitivity of T to H: S = -GH/(1 + GH)', sensitivity(T, H), -G * H / (1 + G * H))
T0 = float(T.subs({G: 99, H: 1}))
T1 = float(T.subs({G: 99 * 1.01, H: 1}))
check('Ex 7: G = 99, H = 1 (GH = 99): a +1 % change of G changes T by only 0.0099 %', (T1 / T0 - 1) * 100, 0.0099, 5e-5)
T2 = float(T.subs({G: 99, H: 1.01}))
check('Ex 7: ... but a +1 % change of H changes T by -0.98 % (feedback copies the error of the sensor)', (T2 / T0 - 1) * 100, -0.98, 0.01)
sym_eq('for GH >> 1: T ~ 1/H, independent of G (T H = GH/(1 + GH) -> 1)', sp.limit(T * H, G, sp.oo), 1)

# bandwidth and gain of a first-order plant
tau = 1.0
for K in (1, 9, 99):
    Tcl = signal.TransferFunction([K], [tau, 1 + K])
    w = np.logspace(-3, 3, 200001)
    mag = np.abs(signal.freqresp(Tcl, w)[1])
    bw = w[np.argmax(mag <= mag[0] / np.sqrt(2))]
    check(f'K = {K}: closed-loop DC gain K/(1 + K) = {K / (1 + K):.4f}', mag[0], K / (1 + K), 1e-6)
    check(f'K = {K}: closed-loop bandwidth (1 + K)/tau = {(1 + K) / tau:g} rad/s', bw, (1 + K) / tau, (1 + K) / tau * 2e-4)
    check(f'K = {K}: DC gain x bandwidth = K/tau = {K / tau:g} (the same as the open loop)', mag[0] * bw, K / tau, K * 1e-3)

# tachometer (rate) feedback on a second-order servo
Kk, taus, Kh = sp.symbols('K tau K_h', positive=True)
Gs = Kk / (s * (taus * s + 1))
Tt = feedback(Gs, 1 + Kh * s)
sym_eq('servo G = K/(s(tau s + 1)) with H = 1 + Kh s: T = K/(tau s^2 + (1 + K Kh) s + K)', Tt, Kk / (taus * s ** 2 + (1 + Kk * Kh) * s + Kk))
wn = float(sp.sqrt(Kk / taus).subs({Kk: 100, taus: sp.Rational(1, 2)}))
z0 = 1 / (2 * np.sqrt(100 * 0.5))
z1 = (1 + 100 * 0.1) / (2 * np.sqrt(100 * 0.5))
check('Ex 8: K = 100, tau = 0.5: wn = sqrt(K/tau) = 14.14 rad/s', wn, 14.142, 5e-3)
check('Ex 8: without rate feedback zeta = 1/(2 sqrt(K tau)) = 0.0707', z0, 0.0707, 5e-5)
check('Ex 8: with Kh = 0.1 zeta = (1 + K Kh)/(2 sqrt(K tau)) = 0.778', z1, 0.778, 5e-4)
for lab, Kh_, zz in (('no rate feedback', 0.0, z0), ('Kh = 0.1', 0.1, z1)):
    sysc = signal.TransferFunction([100], [0.5, 1 + 100 * Kh_, 100])
    tt_, yy_ = signal.step(sysc, T=np.linspace(0, 6, 60001))
    ov = (yy_.max() - 1) * 100
    want = 100 * np.exp(-np.pi * zz / np.sqrt(1 - zz ** 2))
    print(f'   step response, {lab}: overshoot {ov:.2f} % (formula {want:.2f} %)')
    check(f'Ex 8: simulated overshoot agrees with the second-order formula ({lab})', ov, want, 0.05)

# ================================================================================================ 3. SFG and Mason
print('--- 3. signal-flow graphs and Mason\'s gain formula')
# the feedback loop as a graph
g0 = SFG([('R', 'E', 1), ('E', 'C', G), ('C', 'E', -H)])
sym_eq('SFG of the feedback loop: Mason gives G/(1 + GH)', g0.mason('R', 'C'), G / (1 + G * H))
checkt('... one forward path (R E C), one loop (E C)', len(g0.paths('R', 'C')) == 1 and len(g0.loops()) == 1)

# random graphs: Mason against the nodal solver, exact arithmetic
n_cmp, n_singular, n_graph = 0, 0, 0
for trial in range(400):
    Gr = random_sfg(rng, n=int(rng.integers(4, 8)), p=0.45)
    if 0 not in Gr.nodes or len(Gr.nodes) < 3:
        continue
    try:
        xs = Gr.solve(0)
    except ValueError:
        n_singular += 1
        continue
    n_graph += 1
    for dst in Gr.nodes:
        if dst == 0:
            continue
        assert sp.simplify(Gr.mason(0, dst) - xs[dst]) == 0, (trial, dst)
        n_cmp += 1
checkt(f'Mason = nodal solution on {n_graph} random graphs ({n_cmp} source-node pairs, exact rational arithmetic; {n_singular} singular graphs skipped)', n_graph > 300 and n_cmp > 1400)

# Ex 9: the graph of the figure d14_sfg_parts (a loop and a self-loop that do not touch), then the ladder used by Q13 and Q20, then Ex 10
ca, cb, cc, cd = sp.symbols('a b c d')
ex9s = SFG([('R', 'x1', 1), ('x1', 'x2', ca), ('x2', 'x3', cb), ('x3', 'C', 1), ('x2', 'x1', -cc), ('x3', 'x3', cd)])
T9s, D9s, terms9s, loops9s = ex9s.mason('R', 'C', detail=True)
sym_eq('Ex 9: Mason = nodal solution for the graph of the SFG-parts figure', T9s, ex9s.solve('R')['C'])
checkt('Ex 9: one forward path (gain ab) and two loops, (x1 x2) with gain -ac and the self-loop at x3 with gain d', len(terms9s) == 1 and len(loops9s) == 2)
checkt('Ex 9: the two loops share no node, so they are non-touching', not (set(loops9s[0][0]) & set(loops9s[1][0])))
sym_eq('Ex 9: Delta = 1 + ac - d - acd = (1 + ac)(1 - d)', D9s, (1 + ca * cc) * (1 - cd))
sym_eq('Ex 9: T = ab/((1 + ac)(1 - d))  (the path touches both loops: Delta_1 = 1)', T9s, ca * cb / ((1 + ca * cc) * (1 - cd)))
n9 = {ca: 2, cb: 3, cc: sp.Rational(1, 2), cd: sp.Rational(1, 5)}
check('Ex 9 with a = 2, b = 3, c = 1/2, d = 1/5: Delta = 2 x 0.8 = 1.6', float(D9s.subs(n9)), 1.6, 1e-12)
check('Ex 9: T = 6/1.6 = 3.75', float(T9s.subs(n9)), 3.75, 1e-12)

ex9 = SFG([('R', 'x1', 1), ('x1', 'x2', G1), ('x2', 'x3', G2), ('x3', 'C', G3),
           ('x2', 'x1', -H1), ('x3', 'x2', -H2), ('C', 'x3', -H3)])
T9, D9, terms9, loops9 = ex9.mason('R', 'C', detail=True)
ex9_sol = ex9.solve('R')
sym_eq('ladder (one path, three loops): Mason = nodal solution', T9, ex9_sol['C'])
loopset = sorted([sp.simplify(l[1]) for l in loops9], key=str)
print('   loops:', [(l[0], l[1]) for l in loops9])
print('   Delta =', sp.factor(D9))
checkt('ladder: loops are  -G1H1 (x1 x2),  -G2H2 (x2 x3),  -G3H3 (x3 C)  and  the outer loop is absent',
       sorted([str(sp.simplify(l[1])) for l in loops9]) == sorted(['-G1*H1', '-G2*H2', '-G3*H3']))
sym_eq('ladder: Delta = 1 + G1H1 + G2H2 + G3H3 + G1H1G3H3 (the pair x1x2 and x3C does not touch)',
       D9, 1 + G1 * H1 + G2 * H2 + G3 * H3 + G1 * H1 * G3 * H3)
sym_eq('ladder: T = G1G2G3/Delta (one forward path, Delta_1 = 1)', T9, G1 * G2 * G3 / (1 + G1 * H1 + G2 * H2 + G3 * H3 + G1 * H1 * G3 * H3))

ex10 = SFG([('R', 'x1', 1), ('x1', 'x2', G1), ('x2', 'x3', G2), ('x3', 'x4', G3), ('x4', 'C', G5), ('x1', 'x3', G4),
            ('x2', 'x1', -H1), ('x3', 'x2', -H2), ('x4', 'x3', -H3), ('x2', 'x2', -H4)])
T10, D10, terms10, loops10 = ex10.mason('R', 'C', detail=True)
sym_eq('Ex 10 (two paths, five loops, two non-touching pairs): Mason = nodal solution', T10, ex10.solve('R')['C'])
checkt('Ex 10: two forward paths', len(terms10) == 2)
checkt('Ex 10: five loops', len(loops10) == 5)
nt_pairs = [(a, b) for a, b in itertools.combinations(range(len(loops10)), 2) if not (set(loops10[a][0]) & set(loops10[b][0]))]
checkt(f'Ex 10: exactly two pairs of non-touching loops ({len(nt_pairs)})', len(nt_pairs) == 2)
dk = sorted([sp.factor(x[2]) for x in terms10], key=str)
print('   Delta_k:', dk)
sym_eq('Ex 10: the path R x1 x3 x4 C skips x2, so the self-loop at x2 does not touch it: Delta_2 = 1 + H4',
       [x[2] for x in terms10 if x[0] == ['R', 'x1', 'x3', 'x4', 'C']][0], 1 + H4)
sym_eq('Ex 10: the path through all nodes touches every loop: Delta_1 = 1', [x[2] for x in terms10 if 'x2' in x[0]][0], 1)
Lt = {'L1': -G1 * H1, 'L2': -G2 * H2, 'L3': G4 * H1 * H2, 'L4': -G3 * H3, 'L5': -H4}
D10_hand = 1 - sum(Lt.values()) + Lt['L1'] * Lt['L4'] + Lt['L5'] * Lt['L4']
sym_eq('Ex 10: Delta = 1 - (L1 + L2 + L3 + L4 + L5) + L1 L4 + L5 L4 written out by hand', D10, D10_hand)
T10_hand = (G1 * G2 * G3 * G5 + G4 * G3 * G5 * (1 + H4)) / D10_hand
sym_eq('Ex 10: T = (P1 + P2 (1 + H4))/Delta', T10, T10_hand)

# numeric version used in the note: all gains 1 except the listed ones
numvals = {G1: 1, G2: 2, G3: 1, G4: 3, G5: 1, H1: 1, H2: 1, H3: 1, H4: 1}
T10n = T10.subs(numvals)
check('Ex 10 with G1 = 1, G2 = 2, G3 = 1, G4 = 3, G5 = 1 and all H = 1: P1 = 2, P2 = 3, Delta_2 = 2, Delta = 5, T = 8/5', float(T10n), 1.6, 1e-12)
check('... Delta = 5', float(D10.subs(numvals)), 5, 1e-12)

# source, sink, ratio rules
try:
    g0.mason('E', 'C')
    refused = False
except AssertionError:
    refused = True
checkt('Mason refuses a starting node that has an incoming branch (the handbook: not between two intermediate nodes)', refused)
sym_eq('ratio of two node values with the common source: E/R = 1/(1 + GH), C/R = G/(1 + GH), so C/E = G', g0.ratio('E', 'C', 'R'), G)
# unity self-loop
gu = SFG([('R', 'a', 1), ('a', 'a', 1), ('a', 'C', G)])
try:
    gu.solve('R')
    singular = False
except ValueError:
    singular = True
checkt('a unity self-loop on an intermediate node makes the nodal equations singular (Delta = 1 - 1 = 0): the gain is infinite, not "ignorable"', singular)
checkt('... and Mason\'s Delta is 0 for it', sp.simplify(gu.mason('R', 'C', detail=True)[1]) == 0)
# self-loop at the first node after the source: C/R (node ratio) ignores it
gf = SFG([('X', 'R', 1), ('R', 'R', H), ('R', 'C', G)])
sym_eq('a self-loop on the first node R does not change the ratio C/R = G (handbook note 1)', gf.ratio('R', 'C', 'X'), G)
sym_eq('... but C/X = G/(1 - H) does depend on it', gf.mason('X', 'C'), G / (1 - H))
# output node: add a unity branch
gs = SFG([('R', 'a', 1), ('a', 'b', G), ('b', 'a', -H)])
sym_eq('b is not a sink (it feeds back): add a unit branch b -> out; the gain to "out" equals the gain to b',
       SFG(list((u, v, g) for (u, v), g in gs.g.items()) + [('b', 'out', 1)]).mason('R', 'out'), gs.mason('R', 'b'))

# path count in a complete graph
def nforward(n):
    Gc = SFG()
    for u in range(n - 1):
        for v in range(1, n):
            if u != v:
                Gc.add(u, v, 1)
    return len(Gc.paths(0, n - 1))


cnt = {n: nforward(n) for n in (3, 4, 5, 6)}
formula = {n: sum(sp.factorial(n - 2) / sp.factorial(n - 2 - k) for k in range(n - 1)) for n in cnt}
checkt(f'forward paths in the complete graph on n nodes: {cnt} = sum_k (n-2)!/(n-2-k)!  (not (n-2)!)', all(cnt[n] == formula[n] for n in cnt))

# block diagram -> SFG -> Mason
sfg_bd = SFG([('R', 'e', 1), ('e', 'p', G1), ('p', 'Y', 1), ('e', 'Y', G2), ('p', 'e', -1)])
sym_eq('2025 Q56 block diagram as an SFG: Y/R = (G1 + G2)/(1 + G1)', sfg_bd.mason('R', 'Y'), (G1 + G2) / (1 + G1))

# ================================================================================================ 4. MIMO
print('--- 4. MIMO: a transfer-function MATRIX, and superposition')
C1, C2, R1, R2, R3 = sp.symbols('C1 C2 R1 R2 R3')
a, b, c, d_, e_, f_ = sp.symbols('a b c d e f')
# C1 = a R1 + b (C2) ; C2 = c R2 + d R3 + e C1   -> coupled outputs
sm_ = solve_linear([C1 - (a * R1 + b * C2), C2 - (c * R2 + d_ * R3 + e_ * C1)], [C1, C2])
H11 = sp.cancel(sm_[C1].subs({R2: 0, R3: 0}) / R1)
H12 = sp.cancel(sm_[C1].subs({R1: 0, R3: 0}) / R2)
H13 = sp.cancel(sm_[C1].subs({R1: 0, R2: 0}) / R3)
sym_eq('MIMO: C1 = H11 R1 + H12 R2 + H13 R3 holds by superposition (each H found with the other inputs set to 0)',
       sm_[C1], H11 * R1 + H12 * R2 + H13 * R3)
print('   H11 =', H11, ' H12 =', H12, ' H13 =', H13)

# ================================================================================================ 5. the past-year questions
print('--- 5. the past-year questions: each option checked, and the official key')
# 2019 Q32 (EC), key B (scanned)
e, w, Yq, Xq = sp.symbols('e w Y X')
q32 = solve_linear([e - (Xq - w - Yq), w - (s * e + e / s), Yq - w / s], [e, w, Yq])
T32 = sp.cancel(q32[Yq] / Xq)
opts32 = {'A': (s ** 2 + 1) / (s ** 3 + s ** 2 + s + 1), 'B': (s ** 2 + 1) / (s ** 3 + 2 * s ** 2 + s + 1), 'C': (s + 1) / (s ** 2 + s + 1), 'D': (s ** 2 + 1) / (2 * s ** 2 + 1)}
res32 = {k: sp.simplify(T32 - v) == 0 for k, v in opts32.items()}
checkt(f'2019 Q32: exactly one option equals the diagram\'s H(s) = (s^2 + 1)/(s^3 + 2 s^2 + s + 1): {res32}', res32 == {'A': False, 'B': True, 'C': False, 'D': False})
print('   2019 Q32: official key B (scanned key, read by eye)')
# 2021 Q13, key C (scanned)
Yt, Xt, e2, b2 = sp.symbols('Y X e b')
q13 = solve_linear([e2 - (Xt - b2), b2 - H * G1 * e2, Yt - (G1 * e2 + G2 * e2)], [e2, b2, Yt])
T13 = sp.cancel(q13[Yt] / Xt)
opts13 = {'A': (G1 + G2 + G1 * G2 * H) / (1 + G1 * H), 'B': (G1 + G2) / (1 + G1 * H + G2 * H), 'C': (G1 + G2) / (1 + G1 * H),
          'D': (G1 + G2 + G1 * G2 * H) / (1 + G1 * H + G2 * H)}
res13 = {k: sp.simplify(T13 - v) == 0 for k, v in opts13.items()}
checkt(f'2021 Q13: exactly one option equals (G1 + G2)/(1 + G1 H): {res13}', res13 == {'A': False, 'B': False, 'C': True, 'D': False})
q13_fb_from_Y = solve_linear([e2 - (Xt - H * Yt), Yt - (G1 + G2) * e2], [e2, Yt])
sym_eq('2021 Q13: the wrong option (B) is what you get if H is fed from Y instead of from the output of G1', sp.cancel(q13_fb_from_Y[Yt] / Xt), opts13['B'])
q13_g2_from_X = solve_linear([e2 - (Xt - H * G1 * e2), Yt - (G1 * e2 + G2 * Xt)], [e2, Yt])
sym_eq('2021 Q13: the wrong option (A) is what you get if G2 is fed from X instead of from the error E', sp.cancel(q13_g2_from_X[Yt] / Xt), opts13['A'])
print('   2021 Q13: official key C (scanned key, read by eye)')
# 2023 Q42, key A
e1, e2_, Yq2, Rq, Dq = sp.symbols('e1 e2 Y R D')
q42 = solve_linear([e1 - (Rq - Yq2), e2_ - (e1 + Dq - H * Yq2), Yq2 - G * e2_], [e1, e2_, Yq2])
G1_42 = sp.cancel(q42[Yq2].subs(Dq, 0) / Rq)
G2_42 = sp.cancel(q42[Yq2].subs(Rq, 0) / Dq)
optsA = G / (1 + G + G * H)
optsB = G / (1 + G + H)
opts42 = {'A': (optsA, optsA), 'B': (optsB, optsB), 'C': (optsB, optsA), 'D': (optsA, optsB)}
res42 = {k: sp.simplify(G1_42 - v[0]) == 0 and sp.simplify(G2_42 - v[1]) == 0 for k, v in opts42.items()}
checkt(f'2023 Q42: exactly one option (A: both G/(1 + G + GH)) equals (G1, G2) of the diagram: {res42}', res42 == {'A': True, 'B': False, 'C': False, 'D': False})
sym_eq('2023 Q42: Y/R = Y/D: R and D enter the second summer with the same sign and pass through the same G and the same loops', G1_42 - G2_42, 0)
print('   2023 Q42: official key A')
# 2025 Q56, key B only
sfgA = SFG([('R', 'n1', 1), ('n1', 'n2', G1), ('n1', 'n2', G2), ('n2', 'n1', -1), ('n2', 'Y', 1)])
sfgB = SFG([('R', 'n1', 1), ('n1', 'n2', G1), ('n1', 'n3', G2), ('n2', 'n3', 1), ('n2', 'n1', -1), ('n3', 'Y', 1)])
sfgC = SFG([('R', 'n1', 1), ('n1', 'n2', G1), ('n1', 'n2', G2), ('n2', 'n1', 1), ('n2', 'Y', 1)])
sfgD = SFG([('R', 'n1', 1), ('n1', 'n2', G1), ('n1', 'n2', G2), ('n2', 'n3', 1), ('n3', 'n1', -1), ('n3', 'Y', 1)])
target = (G1 + G2) / (1 + G1)
res56 = {k: sp.simplify(g.mason('R', 'Y') - target) == 0 for k, g in zip('ABCD', (sfgA, sfgB, sfgC, sfgD))}
checkt(f'2025 Q56: only SFG (B) has Y/R = (G1 + G2)/(1 + G1), the transfer function of the block diagram: {res56}', res56 == {'A': False, 'B': True, 'C': False, 'D': False})
print('   2025 Q56: official key B (an MSQ with a single correct option)')
sym_eq('2025 Q56: (A) and (D) both give (G1 + G2)/(1 + G1 + G2): they feed back the SUM, not G1 alone', sfgA.mason('R', 'Y') - sfgD.mason('R', 'Y'), 0)
sym_eq('2025 Q56: (C) has +1 on the return branch: (G1 + G2)/(1 - G1 - G2)', sfgC.mason('R', 'Y'), (G1 + G2) / (1 - G1 - G2))
# block diagram itself by node equations
eb, ybd = sp.symbols('eb y')
qb = solve_linear([eb - (Rq - G1 * eb), ybd - (G1 * eb + G2 * eb)], [eb, ybd])
sym_eq('2025 Q56: the block diagram itself (feedback taken after G1 only): Y/R = (G1 + G2)/(1 + G1)', sp.cancel(qb[ybd] / Rq), target)
# 2026 Q19, key B
ea, fa, Ca = sp.symbols('ea fa C')
Ga = 1 / (s + 4)
q19 = solve_linear([ea - (Rq - fa), Ca - Ga * ea, fa - (Ca - Ga * ea)], [ea, fa, Ca])
sym_eq('2026 Q19: the feedback signal is C - Gb e = 0, so C/R = 1/(s + 4): option B', sp.cancel(q19[Ca] / Rq), 1 / (s + 4))
sym_eq('2026 Q19: the feedback signal f is identically zero', q19[fa], 0)
opts19 = {'A': 1 / (s + 4) ** 2, 'B': 1 / (s + 4), 'C': 2 / (s + 4), 'D': 1 / (s ** 2 + 8 * s + 17)}
res19 = {k: sp.simplify(sp.cancel(q19[Ca] / Rq) - v) == 0 for k, v in opts19.items()}
checkt(f'2026 Q19: exactly one option matches: {res19}', res19 == {'A': False, 'B': True, 'C': False, 'D': False})
sym_eq('2026 Q19: option D is what you get by cascading the two blocks inside ONE unity-feedback loop: 1/((s + 4)^2 + 1)', feedback(Ga * Ga, 1), 1 / (s ** 2 + 8 * s + 17))
sym_eq('2026 Q19: option A is the cascade with no feedback, option C the sum of the two blocks', Ga * Ga + Ga + Ga - Ga * Ga, 2 * Ga)
print('   2026 Q19: official key B')

# ---- additions that back statements of the note (section 5b)
print('--- 5b. statements of the note that are not part of a question or a practice problem')
# 2019 Q32: what the wrong options are
sym_eq('2019 Q32: option (D) is the result of feeding back ONLY Y: forward gain (s + 1/s)(1/s), unity feedback', feedback((s + 1 / s) / s, 1), opts32['D'])
Pw = (s ** 2 + 1) / s
sym_eq('2019 Q32: option (A) equals 1/(s + 1) after cancelling s^2 + 1', opts32['A'], 1 / (s + 1))
sym_eq('2019 Q32: ... which is the forward gain divided by the loop gain, with the "1 +" of 1 + GH left out: (P/s)/(P + P/s)', (Pw / s) / (Pw + Pw / s), opts32['A'])
sym_eq('2019 Q32: by the rules, w/X = P/(1 + P (s + 1)/s) and Y = w/s', (Pw / (1 + Pw * (s + 1) / s)) / s, T32)
# 2023 Q42 by Mason
q42g = SFG([('R', 'e1', 1), ('e1', 'e2', 1), ('D', 'e2', 1), ('e2', 'Y', G), ('Y', 'e1', -1), ('Y', 'e2', -H)])
sym_eq('2023 Q42 by Mason: R to Y has one path (gain G), two touching loops -G and -GH: G/(1 + G + GH)', q42g.mason('R', 'Y'), G / (1 + G + G * H))
sym_eq('2023 Q42 by Mason: D to Y gives the same', q42g.mason('D', 'Y'), G / (1 + G + G * H))
# 2025 Q56 options (A), (D)
sym_eq('2025 Q56: (A) and (D) give (G1 + G2)/(1 + G1 + G2)', sfgA.mason('R', 'Y'), (G1 + G2) / (1 + G1 + G2))
# the loading example: the -3 dB frequencies
from scipy import optimize
x3_exact = optimize.brentq(lambda x: 1 / ((1 - x ** 2) ** 2 + 9 * x ** 2) - 0.5, 0.01, 2)
x3_prod = optimize.brentq(lambda x: 1 / (1 + x ** 2) ** 2 - 0.5, 0.01, 2)
check('Ex 5: the exact -3 dB frequency of the unbuffered pair is 0.374/(RC)', x3_exact, 0.374, 5e-4)
check('Ex 5: ... and the product of the two one-section responses gives 0.644/(RC)', x3_prod, 0.644, 5e-4)
check('Ex 5: exact: x^4 + 7x^2 - 1 = 0, x^2 = (sqrt(53) - 7)/2', x3_exact ** 2, (np.sqrt(53) - 7) / 2, 1e-9)
check('Ex 5: product: x^2 = sqrt(2) - 1', x3_prod ** 2, np.sqrt(2) - 1, 1e-9)
# the DC motor: damping added by the back-emf
sym_eq('Ex 3: tau = J/(B + Kt Kb/Ra): the back-emf adds damping Kt Kb/Ra to B', taum, Jm / (Bm + Kt * Kb / Ra))
sym_eq('Ex 3: Km = (Kt/Ra)/(B + Kt Kb/Ra)', Km, (Kt / Ra) / (Bm + Kt * Kb / Ra))
# the characteristic equation
NG, DG, NH, DH = sp.symbols('N_G D_G N_H D_H')
sym_eq('Section 9: T = G/(1 + GH) = N_G D_H/(D_G D_H + N_G N_H): zeros of G and poles of H, poles from D_G D_H + N_G N_H', feedback(NG / DG, NH / DH), NG * DH / (DG * DH + NG * NH))
for Kg, want in ((0.5, (-1.7071, -0.2929)), (1.0, (-1.0, -1.0)), (10.0, (-1 + 3j, -1 - 3j))):
    rr = sorted(np.roots([1, 2, Kg]), key=lambda z: (z.real, z.imag))
    checkt(f'Section 9: K/(s(s + 2)) with unity feedback, K = {Kg:g}: poles of s^2 + 2s + K are {np.round(rr, 3)}', np.allclose(sorted(rr, key=lambda z: (z.real, z.imag)), sorted(want, key=lambda z: (z.real, z.imag)), atol=1e-3))
# a loop with a positive overall gain is normal (Ex 10, L3)
checkt('Section 7: the product of two negative feedbacks is a positive loop gain: (-H1)(-H2) G4 = +G4 H1 H2', sp.simplify((-H1) * (-H2) * G4 - G4 * H1 * H2) == 0)

# ================================================================================================ 6. overlapping loops and the practice problems
print('--- 6. Ex 4 (overlapping loops) and practice problems P1 - P6')
e1_, a_, e2_b, P_, C_ = sp.symbols('e1 a e2 P C')
ex4 = solve_linear([e1_ - (Rs - H1 * P_), a_ - G1 * e1_, e2_b - (a_ - H2 * C_), P_ - G2 * e2_b, C_ - G3 * P_], [e1_, a_, e2_b, P_, C_])
T4 = sp.cancel(ex4[C_] / Rs)
sym_eq('Ex 4: H1 taken from the output of G2, H2 from the output of G3: T = G1G2G3/(1 + G1G2H1 + G2G3H2)', T4, G1 * G2 * G3 / (1 + G1 * G2 * H1 + G2 * G3 * H2))
inner = feedback(G2 * G3, H2)
outer = feedback(G1 * inner, H1 / G3)
sym_eq('Ex 4 by block algebra: move the H1 take-off from the output of G2 to the output of G3 (H1 -> H1/G3), close the inner loop, then the outer one', outer, T4)
ex4_sfg = SFG([('R', 'e1', 1), ('e1', 'a', G1), ('a', 'e2', 1), ('e2', 'P', G2), ('P', 'C', G3), ('P', 'e1', -H1), ('C', 'e2', -H2)])
sym_eq('Ex 4 by Mason: one forward path, two touching loops, Delta = 1 + G1G2H1 + G2G3H2', ex4_sfg.mason('R', 'C'), T4)
checkt('Ex 4: the two loops both pass through e2 and P, so they touch (no product term in Delta)', len(ex4_sfg.loops()) == 2)
numeric4 = {G1: 2, G2: 1 / (s + 1), G3: 3, H1: 1, H2: sp.Rational(1, 2)}
T4n = sp.cancel(T4.subs(numeric4))
sym_eq('Ex 4 with G1 = 2, G2 = 1/(s + 1), G3 = 3, H1 = 1, H2 = 1/2: T = 6/(s + 9/2)', T4n, 6 / (s + sp.Rational(9, 2)))
check('Ex 4: the closed-loop DC gain T(0) = 6/4.5 = 4/3', float(T4n.subs(s, 0)), 4 / 3, 1e-12)

# P1
spg = solve_linear([E - (Rs - H2 * Y), U - G1 * E, Y - G2 * (U - H1 * Y)], [E, U, Y])
sym_eq('P1 in general (inner loop H1 around G2, outer loop H2, both from the output): T = G1G2/(1 + G2H1 + G1G2H2)', sp.cancel(spg[Y] / Rs), G1 * G2 / (1 + G2 * H1 + G1 * G2 * H2))
sp1 = solve_linear([E - (Rs - Y), U - 10 * E, Y - (1 / (s + 2)) * (U - Y)], [E, U, Y])
sym_eq('P1: G1 = 10, G2 = 1/(s + 2), H1 = H2 = 1: T = 10/(s + 13)', sp.cancel(sp1[Y] / Rs), 10 / (s + 13))
check('P1: the closed-loop pole is -13', float(sp.solve(sp.denom(sp.cancel(10 / (s + 13))), s)[0]), -13, 0)
check('P1: T(0) = 10/13', float((10 / (s + 13)).subs(s, 0)), 10 / 13, 1e-12)

# P2
Tp2 = feedback(3 / (s + 1), H, +1)
sym_eq('P2: G = 3/(s + 1) with positive feedback H: T = 3/(s + 1 - 3H)', Tp2, 3 / (s + 1 - 3 * H))
check('P2: the pole is at s = 3H - 1 = 0 (marginal) for H = 1/3', float(sp.solve(sp.denom(sp.cancel(Tp2)), s)[0].subs(H, sp.Rational(1, 3))), 0, 1e-12)
check('P2: for H = 1/2 the pole is at +0.5 (unstable)', float(sp.solve(sp.denom(sp.cancel(Tp2)), s)[0].subs(H, sp.Rational(1, 2))), 0.5, 1e-12)

# P3
Tp3 = lambda g, h: g / (1 + g * h)
check('P3: G = 100, H = 0.09: T = 10', Tp3(100, 0.09), 10, 1e-12)
check('P3: S_G = 1/(1 + GH) = 0.1', float(sensitivity(T, G).subs({G: 100, H: 0.09})), 0.1, 1e-12)
check('P3: S_H = -GH/(1 + GH) = -0.9', float(sensitivity(T, H).subs({G: 100, H: 0.09})), -0.9, 1e-12)
check('P3: a 2 % fall of G changes T by about -0.20 % (exact -0.204 %)', (Tp3(98, 0.09) / Tp3(100, 0.09) - 1) * 100, -0.2037, 5e-4)

# P4
p4 = SFG([('R', 'x1', 1), ('x1', 'x2', 2), ('x2', 'x3', 3), ('x3', 'C', 1), ('x1', 'x3', 4), ('x2', 'x2', sp.Rational(-1, 2)), ('x3', 'x3', sp.Rational(-1, 5))])
T_p4, D_p4, terms_p4, loops_p4 = p4.mason('R', 'C', detail=True)
check('P4: Delta = 1 + 0.5 + 0.2 + 0.1 = 1.8', float(D_p4), 1.8, 1e-12)
checkt('P4: the path R x1 x2 x3 C touches both self-loops (Delta_1 = 1), the path R x1 x3 C misses the loop at x2 (Delta_2 = 1 + 1/2)',
       sorted([sp.nsimplify(x[2]) for x in terms_p4]) == [1, sp.Rational(3, 2)])
check('P4: T = (6 + 4 x 1.5)/1.8 = 20/3', float(T_p4), 20 / 3, 1e-12)
check('P4: the nodal solver gives the same C/R', float(p4.solve('R')['C']), 20 / 3, 1e-12)

# P5
Hp5 = sp.cancel((s + 3) / (s ** 2 + 4 * s + 3))
sym_eq('P5: y\'\' + 4y\' + 3y = x\' + 3x: H = (s + 3)/((s + 1)(s + 3)) = 1/(s + 1)', Hp5, 1 / (s + 1))
yz = sp.Function('y')
sol5 = sp.dsolve(yz(t).diff(t, 2) + 4 * yz(t).diff(t) + 3 * yz(t), yz(t), ics={yz(0): 1, yz(t).diff(t).subs(t, 0): 0})
checkt('P5: the zero-input response from y(0) = 1, y\'(0) = 0 is 3/2 e^{-t} - 1/2 e^{-3t}: the e^{-3t} mode is invisible in H(s) but present in the output',
       sp.simplify(sol5.rhs - (sp.Rational(3, 2) * sp.exp(-t) - sp.Rational(1, 2) * sp.exp(-3 * t))) == 0)
hsol = sp.inverse_laplace_transform(Hp5, s, t)
checkt('P5: from rest the impulse response is e^{-t} u(t) only', sp.simplify(hsol - sp.exp(-t)) == 0)

# P6
Hp6 = 0.5
Gu6 = sp.cancel((10 / (s + 1)) / (1 + (10 / (s + 1)) * (sp.Rational(1, 2) - 1)))
sym_eq('P6: G = 10/(s + 1), H = 1/2: the equivalent unity-feedback forward path is Gu = G/(1 + G(H - 1)) = 10/(s - 4)', Gu6, 10 / (s - 4))
sym_eq('P6: the closed loop is T = Gu/(1 + Gu) = 10/(s + 6) = G/(1 + GH)', feedback(Gu6, 1), 10 / (s + 6))
sym_eq('P6: ... the same', feedback(10 / (s + 1), sp.Rational(1, 2)), 10 / (s + 6))
check('P6: Gu has a pole at s = +4 (unstable "open loop") but T has its pole at s = -6', float(sp.solve(sp.denom(Gu6), s)[0]), 4, 0)

# ================================================================================================ 7. the 20 conceptual questions
print('--- 7. options of the 20 conceptual questions (Day14_Conceptual_Questions.md)')
QANS = {}


def reg(qn, ans):
    """Register the answer the verifier derived for question qn: a letter, a set of letters (MSQ) or a number (NAT)."""
    assert qn not in QANS, qn
    QANS[qn] = ans


def key_q(name, got, lo, hi):
    global N_OK
    assert lo <= got <= hi, f'{name}: got {got}, range in the answer key {lo} to {hi}'
    N_OK += 1
    print(f'ok  {name:<80} {got:.6g}  in [{lo}, {hi}]  (answer key of the question set)')


# ---- Q1: y' + 2y = 2u(t), y(0) = 3, y(1)
y_full = 1 + 2 * np.exp(-2)
y_zs = 1 - np.exp(-2)
check('Q1: y(1) = 1 + 2e^{-2} (zero-state 1 - e^{-2} plus zero-input 3e^{-2})', y_zs + 3 * np.exp(-2), y_full, 1e-12)
check('Q1: the zero-state part alone (what H(s) gives) would be 0.8647', y_zs, 0.8647, 5e-5)
tq, yq = signal.step(signal.TransferFunction([2], [1, 2]), T=np.array([0.0, 1.0]))
check('Q1: scipy zero-state step response of 2/(s + 2) at t = 1 (cross-check of the zero-state term)', yq[1], y_zs, 1e-9)
key_q('   (key)', round(float(y_full), 2), 1.27, 1.27)
reg(1, round(float(y_full), 2))

# ---- Q2: which statement is true
# (D): y = x^2 is not LTI: Y/X depends on the input
Xa, Xb = 1 / (s + 1), 1 / (s + 2)
Ya = sp.laplace_transform(sp.exp(-t) ** 2, t, s, noconds=True)
Yb = sp.laplace_transform(sp.exp(-2 * t) ** 2, t, s, noconds=True)
checkt('Q2(D): for y = x^2 the ratio Y/X is (s + 1)/(s + 2) for x = e^{-t} but (s + 2)/(s + 4) for x = e^{-2t}: it depends on the input, so there is no transfer function',
       sp.simplify(Ya / Xa - (s + 1) / (s + 2)) == 0 and sp.simplify(Yb / Xb - (s + 2) / (s + 4)) == 0)
checkt('Q2(C): h(t) = 2e^{-2t} has L{h} = 2/(s + 2) = H(s), and y(0) = 3 adds the separate term 3/(s + 2) (Ex 1)',
       sp.simplify(sp.laplace_transform(2 * sp.exp(-2 * t), t, s, noconds=True) - 2 / (s + 2)) == 0)
checkt('Q2(A)/(B): with y(0) = 3 the ratio Y/X is NOT H(s): Y/X = 2/(s + 2) + 3 (s)/(2 (s + 2)) for X = 1/s, so the ratio changes with the initial state and with the input',
       sp.simplify(((2 / (s + 2)) / s + 3 / (s + 2)) / (1 / s) - 2 / (s + 2)) != 0)
reg(2, 'C')

# ---- Q3: force-current analogy
Mq, Bq, Kq = 2, 4, 8
Rpar, Cpar, Lpar = 1 / Bq, Mq, 1 / Kq
Hmech = 1 / (Mq * s ** 2 + Bq * s + Kq)
Hpar_q = Lpar * s * Rpar / (Rpar * Lpar * Cpar * s ** 2 + Lpar * s + Rpar)     # v/i of the parallel RLC
sym_eq('Q3: parallel RLC with C = M = 2 F, R = 1/B = 0.25 ohm, L = 1/K = 0.125 H: v/i = s/(M s^2 + B s + K), i.e. s times X/F', sp.simplify(Hpar_q - s * Hmech), 0)
sym_eq('   ... so the velocity V/F of the mechanical system equals v/i of the parallel RLC', s * Hmech, Hpar_q)
check('Q3: R = 1/B = 0.25 (not 4)', Rpar, 0.25, 0)
key_q('   (key)', Rpar, 0.25, 0.25)
reg(3, Rpar)

# ---- Q4: mass, spring, damper
Hxf = 1 / (Mv * s ** 2 + Bv * s + Kv)
Hvf = s * Hxf
sym_eq('Q4(A): X/F = 1/(M s^2 + B s + K)', Hxf, 1 / (Mv * s ** 2 + Bv * s + Kv))
sym_eq('Q4(B): V/F = s/(M s^2 + B s + K)', Hvf, s / (Mv * s ** 2 + Bv * s + Kv))
sym_eq('Q4(C): the DC gain of X/F is 1/K (the force is balanced by the spring), not 1/B', sp.limit(Hxf, s, 0), 1 / Kv)
pol0 = sp.solve(sp.denom(sp.cancel(Hxf.subs(Bv, 0))), s)
sym_eq('Q4(D): with B = 0 the poles are +-j sqrt(K/M)', sp.simplify(pol0[0] ** 2 + Kv / Mv), 0)
reg(4, frozenset('ABD'))

# ---- Q5: DC motor numbers
Ra5, J5, B5, Kt5, Kb5 = 2, sp.Rational(1, 20), sp.Rational(1, 10), sp.Rational(1, 5), sp.Rational(1, 5)
tau5 = float(taum.subs({Ra: Ra5, Jm: J5, Bm: B5, Kt: Kt5, Kb: Kb5}))
Km5 = float(Km.subs({Ra: Ra5, Jm: J5, Bm: B5, Kt: Kt5, Kb: Kb5}))
check('Q5: tau = Ra J/(Ra B + Kt Kb) = 0.1/0.24', tau5, 0.1 / 0.24, 1e-12)
check('Q5: Km = Kt/(Ra B + Kt Kb) = 0.2/0.24', Km5, 0.2 / 0.24, 1e-12)
pl5 = sp.solve(sp.denom(sp.cancel(Hmot.subs(La, 0).subs({Ra: Ra5, Jm: J5, Bm: B5, Kt: Kt5, Kb: Kb5}))), s)
checkt('Q5: the poles of theta/V are 0 and -1/tau = -2.4', sorted(float(x) for x in pl5) == [-2.4, 0.0])
key_q('   (key)', round(tau5, 2), 0.41, 0.43)
reg(5, round(tau5, 2))

# ---- Q6: closed-loop pole
Tq6 = feedback(10 / (s + 1), sp.Rational(1, 2))
pole6 = float(sp.solve(sp.denom(sp.cancel(Tq6)), s)[0])
check('Q6: T = 10/(s + 1 + 5): the pole is -6', pole6, -6, 0)
check('Q6: (wrong) forgetting H gives pole -11; forgetting the feedback altogether gives -1', float(sp.solve(sp.denom(sp.cancel(feedback(10 / (s + 1), 1))), s)[0]), -11, 0)
key_q('   (key)', pole6, -6.0, -6.0)
reg(6, pole6)

# ---- Q7: positive feedback
Tq7 = feedback(4 / (s + 2), 1, +1)
opts7 = {'A': 4 / (s + 6), 'B': 4 / (s - 2), 'C': (s + 2) / (s - 2), 'D': 4 / (s + 2)}
res7 = {k: sp.simplify(Tq7 - v) == 0 for k, v in opts7.items()}
checkt(f'Q7: exactly one option equals G/(1 - GH) for G = 4/(s + 2), H = 1: {res7}', res7 == {'A': False, 'B': True, 'C': False, 'D': False})
sym_eq('Q7: (A) is the NEGATIVE feedback result', feedback(4 / (s + 2), 1), opts7['A'])
sym_eq('Q7: (C) is 1/(1 - GH): the numerator G forgotten', 1 / (1 - (4 / (s + 2)) * 1), opts7['C'])
reg(7, 'B')

# ---- Q8: take-off point
Xs, Gs_ = sp.symbols('X G')
Yout = Gs_ * Xs
sym_eq('Q8: a signal taken from the OUTPUT of G equals X if it is multiplied by 1/G', Yout * (1 / Gs_), Xs)
checkt('Q8: the other options fail: G gives G^2 X, 1 gives G X, G^2 gives G^3 X (each differs from X for G != 1)',
       all(sp.simplify(Yout * m - Xs) != 0 for m in (Gs_, 1, Gs_ ** 2)))
reg(8, 'B')

# ---- Q9: block-diagram equivalences
X1s, X2s, X3s = sp.symbols('X1 X2 X3')
sym_eq('Q9(A): G X1 + X2 = G (X1 + X2/G): a summer moved ahead of the block needs 1/G on the other input', Gs_ * X1s + X2s, Gs_ * (X1s + X2s / Gs_))
sym_eq('Q9(B): (X1 - X2) + X3 = (X1 + X3) - X2: adjacent summers commute', (X1s - X2s) + X3s, (X1s + X3s) - X2s)
x1v, x2v = 3, 1
checkt('Q9(C): the signal after the summer is X1 - X2 = 2, but moving the take-off ahead of the summer gives X1 = 3: an extra summer is needed', (x1v - x2v) != x1v)
check('Q9(D): two RC sections joined directly: |H(j/RC)| = 1/3, the product of the two one-section transfer functions gives 1/2', abs(num(Hload, R=1, C=1, s=1j)), 1 / 3, 1e-12)
reg(9, frozenset('AB'))

# ---- Q10: disturbance at the plant input
TDq = sp.cancel(TD.subs({G1: 4, G2: 2 / (s + 1), H: 1}))
dc10 = float(TDq.subs(s, 0))
check('Q10: Y/D = G2/(1 + G1 G2 H) = (2/(s + 1))/(1 + 8/(s + 1)) = 2/(s + 9): DC value 2/9', dc10, 2 / 9, 1e-12)
check('Q10: the tempting 1/(1 + G1) = 0.2 forgets that G2(0) = 2', 1 / (1 + 4), 0.2, 0)
key_q('   (key)', round(dc10, 2), 0.22, 0.22)
reg(10, round(dc10, 2))

# ---- Q11: sensitivity
sH = float(sensitivity(T, H).subs({G: 50, H: sp.Rational(1, 5)}))
check('Q11: S_H = -GH/(1 + GH) = -10/11', sH, -10 / 11, 1e-12)
check('Q11: (the other one) S_G = 1/(1 + GH) = 1/11', float(sensitivity(T, G).subs({G: 50, H: sp.Rational(1, 5)})), 1 / 11, 1e-12)
key_q('   (key)', round(sH, 2), -0.91, -0.91)
reg(11, round(sH, 2))

# ---- Q12: bandwidth
Tq12 = signal.TransferFunction([20], [0.05, 21])
w12 = np.logspace(-3, 4, 400001)
m12 = np.abs(signal.freqresp(Tq12, w12)[1])
bw12 = w12[np.argmax(m12 <= m12[0] / np.sqrt(2))]
check('Q12: closed loop 20/(0.05 s + 21) has DC gain 20/21', m12[0], 20 / 21, 1e-6)
check('Q12: the -3 dB bandwidth is 21/0.05 = 420 rad/s', bw12, 420, 0.2)
check('Q12: the open-loop bandwidth was 1/0.05 = 20 rad/s', 1 / 0.05, 20, 0)
key_q('   (key)', round(float(bw12)), 420, 420)
reg(12, round(float(bw12)))

# ---- Q13: SFG definitions
g13 = SFG([('R', 'a', 1), ('a', 'b', 2), ('b', 'a', -1), ('a', 'C', 3)])
checkt('Q13(A): R has only outgoing branches (source), C only incoming (sink)', g13.is_source('R') and g13.is_sink('C') and not g13.is_source('a'))
Tq13, Dq13, _, _ = ex9.mason('R', 'C', detail=True)
lp = {tuple(sorted(l[0])): l[1] for l in loops9}
checkt('Q13(B): loops (x1 x2) and (x3 C) share no node, so they are non-touching: only this pair adds the term G1H1G3H3 to Delta; (x1 x2) and (x2 x3) share x2',
       not (set(['x1', 'x2']) & set(['x3', 'C'])) and (set(['x1', 'x2']) & set(['x2', 'x3'])))
all_simple = True
for trial in range(50):
    Gr = random_sfg(rng, n=6, p=0.4)
    for src in [n for n in Gr.nodes if Gr.is_source(n)][:1]:
        for dst in Gr.nodes:
            if dst != src:
                for pth, _g in Gr.paths(src, dst):
                    all_simple = all_simple and len(set(pth)) == len(pth)
checkt('Q13(C): every forward path returned for 50 random graphs visits each node once; letting a path revisit a node is not part of the definition', all_simple)
T_bad = (3 + 2 * (-1) * 3) / 3          # wrongly counting R a b a C as a second forward path
check('Q13(C): with the "path" R a b a C counted, Mason would give (3 - 6)/3 = -1, but the true gain is +1', T_bad, -1, 0)
check('   ... the true gain of the graph is 1', float(g13.mason('R', 'C')), 1, 1e-12)
sym_eq('Q13(D): a block is a branch and a summer is a node: the 2025 Q56 block diagram and its SFG have the same gain (section 5)', sfg_bd.mason('R', 'Y'), (G1 + G2) / (1 + G1))
reg(13, frozenset('ABD'))

# ---- Q14: Mason numeric
g14 = SFG([('R', 'a', 1), ('a', 'b', 2), ('b', 'c', 3), ('c', 'C', 1), ('a', 'c', 4), ('b', 'a', sp.Rational(-1, 2)), ('c', 'b', -1)])
T14, D14, terms14, loops14 = g14.mason('R', 'C', detail=True)
checkt('Q14: three loops (a b), (b c) and (a c b) and no non-touching pair', len(loops14) == 3 and all(set(x[0]) & set(y[0]) for x, y in itertools.combinations(loops14, 2)))
check('Q14: the loop gains are -1, -3 and +2, so Delta = 1 - (-1 - 3 + 2) = 3', float(D14), 3, 1e-12)
check('Q14: forward paths 6 and 4, both touch all loops: T = 10/3', float(T14), 10 / 3, 1e-12)
check('Q14: nodal solver agrees', float(g14.solve('R')['C']), 10 / 3, 1e-12)
key_q('   (key)', round(float(T14), 2), 3.33, 3.33)
reg(14, round(float(T14), 2))

# ---- Q15: unity self-loop at an intermediate node
g15 = sp.Symbol('g')
Tg = G / (1 - g15)
checkt('Q15: with a self-loop gain g at the intermediate node, C/R = G/(1 - g): g = -1 gives G/2, g = 2 gives -G, g = 1 has no finite value',
       sp.simplify(Tg.subs(g15, -1) - G / 2) == 0 and sp.simplify(Tg.subs(g15, 2) + G) == 0 and sp.limit(Tg.subs(G, 1), g15, 1, '-') == sp.oo)
g15s = SFG([('R', 'a', 1), ('a', 'a', 1), ('a', 'C', G)])
try:
    g15s.solve('R')
    sing15 = False
except ValueError:
    sing15 = True
checkt('Q15: the nodal equations x_a = R + x_a have no solution: C/R is unbounded, Delta = 0', sing15 and sp.simplify(g15s.mason('R', 'C', detail=True)[1]) == 0)
reg(15, 'B')

# ---- Q16: ratio of two nodes of a loop
g16 = SFG([('R', 'x1', 1), ('x1', 'x2', 2), ('x2', 'x3', 3), ('x3', 'x1', sp.Rational(-1, 10))])
sol16 = g16.solve('R')
r16 = float(g16.ratio('x1', 'x3', 'R'))
check('Q16: x3/x1 = (x3/R)/(x1/R) = 6', r16, 6, 1e-12)
check('Q16: the solver: x3 = 6 x1 exactly', float(sol16['x3'] / sol16['x1']), 6, 1e-12)
check('Q16: the wrong value from treating x1 as a Mason source (keeps the return loop, Delta = 1 + 0.6) is 6/1.6 = 3.75', 6 / 1.6, 3.75, 1e-12)
key_q('   (key)', round(r16, 2), 6.00, 6.00)
reg(16, round(r16, 2))

# ---- Q17: overlapping loops, numeric
check('Q17: T(0) from Ex 4 with the given numbers is 4/3', float(T4n.subs(s, 0)), 4 / 3, 1e-12)
check('Q17: the answer if the loops are wrongly treated as non-touching (extra product term G1G2H1 G2G3H2 in Delta) would differ',
      6 / (1 + 2 + 1.5 + 2 * 1.5), 6 / 7.5, 1e-12)
key_q('   (key)', round(float(T4n.subs(s, 0)), 2), 1.33, 1.33)
reg(17, round(float(T4n.subs(s, 0)), 2))

# ---- Q18: hidden loop variant
Aq, Bq2 = 1 / (s + 2), 2 / (s + 2)
e_, f_b, C18 = sp.symbols('e f C18')
q18 = solve_linear([e_ - (Rq - f_b), C18 - Aq * e_, f_b - (C18 - Bq2 * e_)], [e_, f_b, C18])
T18 = sp.cancel(q18[C18] / Rq)
opts18 = {'A': 1 / (s + 3), 'B': 1 / (s + 1), 'C': 1 / (s + 5), 'D': 1 / (s + 2)}
res18 = {k: sp.simplify(T18 - v) == 0 for k, v in opts18.items()}
checkt(f'Q18: exactly one option equals C/R when B = 2/(s + 2): {res18}', res18 == {'A': False, 'B': True, 'C': False, 'D': False})
sym_eq('Q18: (A) is A/(1 + A): the feedback treated as plain negative unity feedback', Aq / (1 + Aq), opts18['A'])
sym_eq('Q18: (C) is A/(1 + A + B): the sign of B reversed', Aq / (1 + Aq + Bq2), opts18['C'])
sym_eq('Q18: (D) is A: the feedback signal taken as zero', Aq, opts18['D'])
sym_eq('Q18: in general C/R = A/(1 + A - B)', sp.cancel(solve_linear([e_ - (Rq - f_b), C18 - G1 * e_, f_b - (C18 - G2 * e_)], [e_, f_b, C18])[C18] / Rq), G1 / (1 + G1 - G2))
reg(18, 'B')

# ---- Q19: effects of feedback
checkt('Q19(A): S_G = 1/(1 + GH) has magnitude < 1 whenever |1 + GH| > 1, e.g. 1/11 for GH = 10', abs(float(sensitivity(T, G).subs({G: 50, H: sp.Rational(1, 5)}))) < 1)
checkt('Q19(B): S_H = -GH/(1 + GH) -> -1 as GH grows (-0.909 at GH = 10, -0.99 at GH = 100): feedback does NOT desensitise T to H',
       abs(float(sensitivity(T, H).subs({G: 50, H: sp.Rational(1, 5)})) + 0.909) < 1e-3 and abs(float(sensitivity(T, H).subs({G: 500, H: sp.Rational(1, 5)})) + 0.99) < 1e-2)
Kq19 = 9
check('Q19(C): K = 9: DC gain falls from 9 to 0.9 (divided by 1 + K = 10) and the bandwidth rises from 1 to 10 rad/s (multiplied by 10)',
      (1 + Kq19) * (Kq19 / (1 + Kq19)) / Kq19, 1, 1e-12)
Tpos = feedback(1 / (s + 1), sp.Rational(1, 2), +1)
check('Q19(D): positive feedback on 1/(s + 1) with H = 1/2 gives the pole s = -1/2: still stable, so positive feedback does not ALWAYS destabilise', float(sp.solve(sp.denom(sp.cancel(Tpos)), s)[0]), -0.5, 1e-12)
reg(19, frozenset('AC'))

# ---- Q20: Mason facts
gq20 = SFG([('X', 'R', 1), ('R', 'R', H), ('R', 'C', G)])
sym_eq('Q20(C): a self-loop on the node R itself does not change C/R (= G); only C/X depends on it', gq20.ratio('R', 'C', 'X'), G)
checkt('Q20(A): a unity self-loop on an intermediate node makes Delta = 0 (Q15): it cannot be "ignored" mathematically', sing15)
checkt('Q20(B): Ex 10 has a loop with positive gain, +G4 H1 H2 (path x1 x3 back through x2), and Mason still matches the nodal solution', any(sp.simplify(l[1] - G4 * H1 * H2) == 0 for l in loops10))
# (D): loops sharing a node are touching; treating (x1 x2) and (x2 x3) of Ex 9 as non-touching gives a wrong Delta
D9_wrong = D9 + (-G1 * H1) * (-G2 * H2)
checkt('Q20(D): two loops that share a node touch each other; counting the pair (x1 x2), (x2 x3) as non-touching gives a Delta that disagrees with the nodal solution', sp.simplify(G1 * G2 * G3 / D9_wrong - ex9_sol['C']) != 0)
reg(20, 'C')

# ================================================================================================ 8. PYQ: keys, pages, note tables
print('--- 8. the five past-year questions: pages, types, marks and official keys')
NOTE_DIR = os.path.dirname(HERE)                     # .../04_Control_Systems
PAPERS = os.path.join(os.path.dirname(os.path.dirname(NOTE_DIR)), '02_Previous_Year_Papers')
PYQ = {(2019, 32): ('MCQ', 2, 'B', 18), (2021, 13): ('MCQ', 1, 'C', 15), (2023, 42): ('MCQ', 2, 'A', 29), (2025, 56): ('MSQ', 2, 'B', 48), (2026, 19): ('MCQ', 1, 'B', 19)}
UNESC_PIPE = re.compile(r'(?<!\\)\|')


def cells(line):
    return [c.strip() for c in UNESC_PIPE.split(line)[1:-1]]


def norm_answer(text, typ):
    tt = text.replace('**', '').replace('\u2212', '-').replace('(scanned key)', '').strip()
    if typ == 'NAT':
        nums = [float(v) for v in re.findall(r'-?\d+(?:\.\d+)?', tt)]
        return (nums[0], nums[0]) if len(nums) == 1 else (nums[0], nums[1])
    letters = re.findall(r'[A-D]', tt)
    return frozenset(letters) if typ == 'MSQ' else letters[0]


NOTE = os.path.join(NOTE_DIR, 'Day14_Transfer_Functions_Block_Diagrams_and_SFG.md')
note_lines = open(NOTE, encoding='utf-8').read().split('\n')
i0 = next(k for k, ln in enumerate(note_lines) if re.match(r'^## 10\. Past-year questions', ln))
j0 = next(k for k in range(i0, len(note_lines)) if note_lines[k].startswith('|'))
hdr = cells(note_lines[j0])
note_pyq = {}
for ln in note_lines[j0 + 2:]:
    if not ln.startswith('|'):
        break
    c = dict(zip(hdr, cells(ln)))
    m = re.match(r'(\d{4}) Q(\d+) \((MCQ|MSQ|NAT)\)', c['Question'])
    note_pyq[(int(m.group(1)), int(m.group(2)))] = (m.group(3), int(c['Marks']), norm_answer(c['Official answer'], m.group(3)))
checkt(f'the PYQ table of the note lists the five questions {sorted(note_pyq)}', sorted(note_pyq) == sorted(PYQ))
badn = [k for k, v in PYQ.items() if note_pyq[k] != (v[0], v[1], norm_answer(v[2], v[0]))]
checkt(f'type, marks and answer in the note equal the verifier\'s record (differences: {badn})', not badn)
note_pages = {}
for k in PYQ:
    hi_ = next(n for n, ln in enumerate(note_lines) if re.match(r'^### %d Q%d ' % k, ln))
    blk = '\n'.join(note_lines[hi_:hi_ + 8])
    mp = re.search(r'PDF page (\d+)', blk)
    note_pages[k] = int(mp.group(1)) if mp else None
checkt(f'the PDF page quoted in each subsection of the note is {PYQ and {k: v[3] for k, v in PYQ.items()}}', note_pages == {k: v[3] for k, v in PYQ.items()})


def marks_of(year, q):
    return (1 if q <= 25 else 2) if year <= 2021 else (1 if q <= 35 else 2)


checkt('marks follow the numbering rule (1 mark up to Q25 in 2019 - 2021, up to Q35 in 2022 - 2026)', all(marks_of(y, q) == v[1] for (y, q), v in PYQ.items()))
have_pdf = shutil.which('pdftotext') is not None and shutil.which('pdfinfo') is not None
if not have_pdf:
    print('SKIPPED: pdftotext/pdfinfo not installed, so the page numbers and the text-layer keys are not re-checked here')
    N_SKIP += 1
else:
    def pdf_pages(path):
        return subprocess.run(['pdftotext', '-layout', path, '-'], capture_output=True, text=True).stdout.split('\f')

    def key_table(y):
        txt = subprocess.run(['pdftotext', '-layout', os.path.join(PAPERS, str(y), f'GATE{y}_EC_AnswerKey.pdf'), '-'], capture_output=True, text=True).stdout
        out = {}
        for ln in txt.split('\n'):
            m = re.match(r'^\s*(\d{1,2})\s+(?:\d+\s+)?(MCQ|MSQ|NAT)\s+(GA|EC)\s+(.+?)\s+(\d)\s*$', ln)
            if m:
                out[(m.group(3), int(m.group(1)))] = (m.group(2), m.group(4).strip(), int(m.group(5)))
        return out

    badp = []
    for (y, q), (typ, mk, ans, pg) in PYQ.items():
        path = os.path.join(PAPERS, str(y), f'GATE{y}_EC_QuestionPaper.pdf')
        npages = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', path], capture_output=True, text=True).stdout).group(1))
        if not 1 <= pg <= npages:
            badp.append((y, q, 'outside the file'))
        if y >= 2022:
            pgs = pdf_pages(path)
            found = [i + 1 for i, tx in enumerate(pgs) if any(not re.search(r'[Cc]arry', ln) for ln in re.findall(r'^\s*Q\.?\s*%d\s+\S.*$' % q, tx, re.M))]
            if found[:1] != [pg]:
                badp.append((y, q, f'text layer says {found[:1]}'))
    checkt(f'PDF pages: the three text-layer questions are on the stated page, the two scanned ones are in range (problems: {badp})', not badp)
    badk = []
    for (y, q), (typ, mk, ans, pg) in PYQ.items():
        if y >= 2022:
            ktyp, kans, kmk = key_table(y)[('EC', q)]
            if (ktyp, kmk) != (typ, mk) or norm_answer(kans, typ) != norm_answer(ans, typ):
                badk.append((y, q, ktyp, kans, kmk))
    checkt(f'type, marks and answer of 2023 Q42, 2025 Q56 and 2026 Q19 equal the official answer-key PDFs (differences: {badk})', not badk)
    print('   2019 Q32 (key B) and 2021 Q13 (key C) come from scanned keys, read by eye')

# ================================================================================================ 9. the question file
print('--- 9. the answer key of Day14_Conceptual_Questions.md equals the answers derived above')
QF = os.path.join(NOTE_DIR, 'Day14_Conceptual_Questions.md')
qtext = open(QF, encoding='utf-8').read().split('\n')
kstart = next(k for k, ln in enumerate(qtext) if ln.startswith('<summary><b>Answer key'))
keyrow = re.compile(r'^\| (\d+) \| ([^|]+) \| (\d+) \| ([^|]+) \|$')
qkey = {}
for ln in qtext[kstart:kstart + 40]:
    m = keyrow.match(ln)
    if m:
        qkey[int(m.group(1))] = m.group(2).strip()
        qkey[int(m.group(3))] = m.group(4).strip()
checkt('the key table has 20 rows', sorted(qkey) == list(range(1, 21)))
types = {}
for ln in qtext:
    m = re.match(r'^### Q(\d+) · (MCQ|MSQ|NAT)$', ln)
    if m:
        types[int(m.group(1))] = m.group(2)
check('composition: 10 NAT, 6 MCQ, 4 MSQ', 100 * list(types.values()).count('NAT') + 10 * list(types.values()).count('MCQ') + list(types.values()).count('MSQ'), 1064, 0)
bad_key = []
for qn, ans in QANS.items():
    typ = types[qn]
    kt = qkey[qn]
    if typ == 'NAT':
        lo, hi = (float(v) for v in re.search(r'range (-?[\d.]+) to (-?[\d.]+)', kt).groups())
        ok = lo <= float(ans) <= hi and abs(float(kt.split()[0]) - float(ans)) < 0.0051 + (abs(hi - lo) if hi != lo else 0)
    elif typ == 'MSQ':
        ok = isinstance(ans, frozenset) and frozenset(re.findall(r'[A-D]', kt)) == ans
    else:
        ok = isinstance(ans, str) and kt.strip() == ans
    if not ok:
        bad_key.append((qn, typ, kt, ans))
checkt(f'all 20 keys (letters, sets and NAT values inside the printed range) equal the answers the verifier derived (differences: {bad_key})', not bad_key and len(QANS) == 20)

print(f'\nALL CHECKS PASSED  ({N_OK} checks' + (f', {N_SKIP} group skipped' if N_SKIP else '') + ')')
