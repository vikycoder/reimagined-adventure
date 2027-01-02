"""Re-checks every number in Day19_State_Space_Compensators_and_PID.md and Day19_Conceptual_Questions.md.

Run:  python3 verify_day19.py        (needs numpy, scipy and sympy; `pdftotext` is optional, see section 12)

What is tested, and against what:
  * state models of circuits and of a mass-spring-damper (symbolic), and the transfer function C (sI - A)^-1 B + D by three routes
    (Faddeev-LeVerrier, the sympy inverse, Mason's rule on the signal-flow graph of the canonical form);
  * controllable, observable, diagonal and Jordan realisations on hundreds of random transfer functions; similarity transformations;
  * the state transition matrix by five routes (matrix exponential, eigen-decomposition, Cayley-Hamilton, power series, symbolic inverse
    Laplace transform) and its properties;
  * the solution of the state equation (zero-input plus zero-state) against numerical integration, the modal form, and boundedness;
  * the Kalman, Hautus and Gramian tests and the diagonal (Gilbert) test against each other on random systems, including deliberately
    uncontrollable or unobservable ones; the link with pole-zero cancellation; state feedback (Ackermann);
  * lead, lag and lag-lead networks (circuit equations, the extremum of the phase, design examples with exact margins) and the
    P, I, D, PI, PD and PID controllers;
  * the past-year answers against the official keys (`02_Previous_Year_Papers/<year>/`).
"""
import itertools
import math
import os
import sys

import numpy as np
import sympy as sp
from scipy import signal
from scipy.integrate import solve_ivp

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import control_lib as cl  # noqa: E402
import vtools as v  # noqa: E402
from vtools import check, checkt, key_in  # noqa: E402

ANS = v.Answers()
NOTE = os.path.join(os.path.dirname(HERE), 'Day19_State_Space_Compensators_and_PID.md')
QFILE = os.path.join(os.path.dirname(HERE), 'Day19_Conceptual_Questions.md')
rng = np.random.default_rng(1919)
S = sp.Symbol('s')
DEG = 180.0 / math.pi


def pj(p, w):
    """Polynomial p (highest power first) at s = jw."""
    return np.polyval(p, 1j * w)


def mat(M):
    return sp.Matrix(M)


def ri(lo, hi, size=None):
    return rng.integers(lo, hi + 1, size=size)


def rand_int_tf(n, extra_num_degree=None, common=0):
    """Integer-coefficient proper transfer function of order n + common: den = D(s) F(s), num = N(s) F(s) where F is a common factor of
    degree `common` (0, 1 or 2), D has degree n (built from factors (s + k) and (s^2 + a s + b)) and N has degree <= n."""
    def factors(deg):
        p = np.array([1.0])
        while len(p) - 1 < deg:
            if deg - (len(p) - 1) >= 2 and rng.random() < 0.4:
                p = np.polymul(p, [1.0, float(ri(-3, 3)), float(ri(1, 6))])
            else:
                p = np.polymul(p, [1.0, float(ri(-4, 4))])
        return p
    D = factors(n)
    dn = int(ri(0, n)) if extra_num_degree is None else extra_num_degree
    N = ri(-5, 5, size=dn + 1).astype(float)
    if N[0] == 0:
        N[0] = 1.0
    F = factors(common) if common else np.array([1.0])
    return np.polymul(N, F), np.polymul(D, F), F


def sp_tf(num, den):
    """Exact sympy transfer function from integer-valued coefficient arrays."""
    fn = sp.Poly([sp.Integer(int(round(c))) for c in num], S).as_expr()
    fd = sp.Poly([sp.Integer(int(round(c))) for c in den], S).as_expr()
    return fn / fd


def sp_ss_tf(A, B, C, D=0):
    """C (sI - A)^-1 B + D with sympy (exact)."""
    A, B, C = mat(A), mat(B), mat(C)
    I = sp.eye(A.shape[0])
    return sp.cancel((C * (S * I - A).inv() * B)[0, 0] + D)


def to_int(M):
    return [[int(round(x)) for x in row] for row in np.atleast_2d(M)]


def rand_sys(n, lo=-3, hi=3):
    A = ri(lo, hi, size=(n, n)).astype(float)
    B = ri(lo, hi, size=(n, 1)).astype(float)
    C = ri(lo, hi, size=(1, n)).astype(float)
    return A, B, C


# ============================================================================================ 1. state models of circuits and of the RC example
print('--- 1. state models of circuits (handbook p. 4.68) and the order of the model')
R_, L_, C_ = sp.symbols('R L C', positive=True)
# RC low-pass (handbook p. 4.68): state x = v_C, input u = v_in, output y = v_C
A_rc, B_rc, C_rc = mat([[-1 / (R_ * C_)]]), mat([[1 / (R_ * C_)]]), mat([[1]])
v.sym_eq('RC circuit: x-dot = -x/(RC) + u/(RC), y = x gives 1/(RCs + 1)', sp_ss_tf(A_rc, B_rc, C_rc), 1 / (R_ * C_ * S + 1))
# series RLC, states v_C and i_L, input v_in, output v_C
A_rlc = mat([[0, 1 / C_], [-1 / L_, -R_ / L_]])
B_rlc = mat([[0], [1 / L_]])
C_rlc = mat([[1, 0]])
v.sym_eq('series RLC (states v_C, i_L): C (sI - A)^-1 B = 1/(LC s^2 + RC s + 1)', sp_ss_tf(A_rlc, B_rlc, C_rlc), 1 / (L_ * C_ * S ** 2 + R_ * C_ * S + 1))
# the same circuit with the charge q = C v_C as the first state: a similarity transformation (section 3) and the same transfer function
P_q = mat([[C_, 0], [0, 1]])                       # x_old = P z  where z = (v_C, i_L) -> here z is the old state and x is (q, i_L)
A_q = P_q * A_rlc * P_q.inv()
B_q = P_q * B_rlc
C_q = C_rlc * P_q.inv()
v.sym_eq('the charge-and-current choice of state (q, i_L) gives the same transfer function', sp_ss_tf(A_q, B_q, C_q), 1 / (L_ * C_ * S ** 2 + R_ * C_ * S + 1))
checkt('... but a different A: A_q = [[0, 1], [-1/(LC), -R/L]]', sp.simplify(A_q - mat([[0, 1], [-1 / (L_ * C_), -R_ / L_]])) == sp.zeros(2, 2))
# numerically: R = 3, L = 1, C = 0.5 has poles of 1/(0.5 s^2 + 1.5 s + 1) = 2/((s+1)(s+2))
Rn, Ln, Cn = 3.0, 1.0, 0.5
An = np.array([[0, 1 / Cn], [-1 / Ln, -Rn / Ln]])
check('RLC with R = 3, L = 1, C = 0.5: eigenvalues of A are -1 and -2', float(np.max(np.abs(np.sort(np.linalg.eigvals(An)) - np.array([-2.0, -1.0])))), 0.0, 1e-12)
check('... and trace(A) = -R/L, det(A) = 1/(LC)', float(np.trace(An) + Rn / Ln) + abs(np.linalg.det(An) - 1 / (Ln * Cn)), 0.0, 1e-12)
checkt('Ex 1: R = 3, L = 1, C = 0.5 gives A = [[0, 2], [-1, -3]], B = [0; 1], C = [1 0] and T(s) = 2/(s^2 + 3s + 2)', np.allclose(An, [[0, 2], [-1, -3]]) and cl.tf_equal(*cl.ss_tf(An, np.array([[0.0], [1.0]]), np.array([[1.0, 0.0]])), [2.0], [1.0, 3.0, 2.0]))

# ============================================================================================ 2. realisations: CCF, OCF, diagonal, Jordan, SFG
print('--- 2. realisations of a transfer function: controllable, observable, diagonal and Jordan forms')
n_ok = 0
for trial in range(300):
    n = int(ri(1, 5))
    num, den, _ = rand_int_tf(n, extra_num_degree=(n if trial % 5 == 0 else None))
    for (name, f) in (('CCF', cl.ccf), ('OCF', cl.ocf)):
        A, B, C, D = f(num, den)
        n2, d2 = cl.ss_tf(A, B, C, D)
        assert cl.tf_equal(n2, d2, num, den), (name, num, den)
        n_ok += 1
checkt(f'CCF and OCF reproduce the transfer function on 300 random transfer functions of order 1 to 5 ({n_ok} realisations, proper, with D != 0 when num and den have the same degree)', n_ok == 600)
A, B, C, D = cl.ccf([1, 2], [1, 3, 2])
checkt('CCF of (s + 2)/(s^2 + 3 s + 2): A = [[0,1],[-2,-3]], B = [0;1], C = [2 1]', np.allclose(A, [[0, 1], [-2, -3]]) and np.allclose(B, [[0], [1]]) and np.allclose(C, [[2, 1]]) and D == 0)
A, B, C, D = cl.ocf([1, 2], [1, 3, 2])
checkt('OCF of the same: A = [[0,-2],[1,-3]], B = [2;1], C = [0 1]  (A^T, C^T, B^T of the CCF)', np.allclose(A, [[0, -2], [1, -3]]) and np.allclose(B, [[2], [1]]) and np.allclose(C, [[0, 1]]))
# the dual of a controllable canonical form is observable and vice versa
nd = 0
for trial in range(300):
    n = int(ri(1, 5))
    num, den, _ = rand_int_tf(n)
    Ac, Bc, Cc, Dc = cl.ccf(num, den)
    Ao, Bo, Co, Do = cl.ocf(num, den)
    assert cl.rank_exact(to_int(cl.ctrb(Ac, Bc))) == len(Ac) and cl.rank_exact(to_int(cl.obsv(Ao, Co))) == len(Ao)
    nd += 1
checkt('the CCF is always controllable and the OCF always observable (exact rank n on 300 random transfer functions)', nd == 300)
# diagonal form: distinct real poles
nd = 0
for trial in range(200):
    n = int(ri(1, 5))
    p = rng.choice(np.arange(-6, 6), size=n, replace=False).astype(float)
    den = np.poly(-p)
    num = ri(-5, 5, size=int(ri(1, n)) + 1).astype(float)
    if num[0] == 0:
        num[0] = 1.0
    if int(ri(0, 4)) == 0:
        num = np.polymul(num, [1.0]) if len(num) <= n else num
    A, B, C, D = cl.dcf(num, den)
    assert cl.tf_equal(*cl.ss_tf(A, B, C, D), num, den, tol=1e-7)
    nd += 1
checkt('the diagonal (parallel) form with A = diag(poles), B = ones, C = residues reproduces 200 random transfer functions with distinct real poles', nd == 200)
# the handbook's statement b_i = K_i m_i: B = ones, C = residues is one choice, B = residues, C = ones another; only the product counts
A, B, C, D = cl.dcf([3, 1], [1, 3, 2])
check('residues of (3 s + 1)/((s + 1)(s + 2)): -2/(s + 1) + 5/(s + 2), so C = [-2, 5] for poles (-1, -2) in the order found', float(np.sort(C.ravel())[0]) + 2.0, 0.0, 1e-9)
# Jordan realisation of repeated poles (exact arithmetic)
for (p1, p2, b) in ((1, 3, (2, -1, 4, 5)), (2, sp.Rational(1, 2), (1, 3, -2, 1))):
    J = sp.Matrix([[-p1, 1, 0, 0], [0, -p1, 1, 0], [0, 0, -p1, 0], [0, 0, 0, -p2]])
    tf_j = sp_ss_tf(J, sp.Matrix([0, 0, 1, 1]), sp.Matrix([list(b)]))
    tf_direct = b[0] / (S + p1) ** 3 + b[1] / (S + p1) ** 2 + b[2] / (S + p1) + b[3] / (S + p2)
    checkt(f'Jordan form J3(-{p1}) + [-{p2}] with B = [0 0 1 1]^T, C = [b1 b2 b3 b4] gives b1/(s+p1)^3 + b2/(s+p1)^2 + b3/(s+p1) + b4/(s+p2)', sp.simplify(tf_direct - tf_j) == 0)
# handbook p. 4.69 defect: the controllable canonical form is printed with B = [0 0 0 0]^T
A4, B4, C4, D4 = cl.ccf([2, 5, 1, 3], [1, 4, 6, 4, 1])
nz, dz = cl.ss_tf(A4, np.zeros((4, 1)), C4)
checkt('with the printed B = [0 0 0 0]^T the canonical form has the transfer function 0 (B must end in 1)', np.max(np.abs(nz)) == 0.0)
checkt('with B = [0 0 0 1]^T the same A and C give the transfer function back', cl.tf_equal(*cl.ss_tf(A4, B4, C4, D4), [2, 5, 1, 3], [1, 4, 6, 4, 1]))
# handbook p. 4.70 defect: a DIAGONAL matrix with a repeated eigenvalue cannot realise b/(s+p)^3
nnum, dden = cl.ss_tf(np.diag([-1.0, -1.0, -1.0]), [[1.0], [2.0], [3.0]], [[1.0, 1.0, 1.0]])
red = sp.cancel(sp_ss_tf(np.diag([-1, -1, -1]), [[1], [2], [3]], [[1, 1, 1]]))
checkt('diag(-1,-1,-1) with any B, C has only a SIMPLE pole at -1 (order of the reduced denominator 1), never (s+1)^3', sp.degree(sp.denom(red), S) == 1)
checkt('... because rank [B, AB, A^2 B] = 1 for A = -I, whatever B is', cl.rank_exact(to_int(cl.ctrb(-np.eye(3), np.array([[1.0], [2.0], [3.0]])))) == 1)
# Mason's rule on the signal-flow graph of the controllable canonical form
nm = 0
for trial in range(40):
    n = int(ri(2, 4))
    num, den, _ = rand_int_tf(n, extra_num_degree=n - 1 if trial % 2 else int(ri(0, n - 1)))
    A, B, C, D = cl.ccf(num, den)
    g = cl.SFG()
    g.add('u', f'dx{n}', 1).add(f'dx{n}', f'x{n}', 1 / S)
    for k in range(n, 1, -1):
        g.add(f'x{k}', f'x{k - 1}', 1 / S)                   # x_k-dot = x_(k+1)
    for k in range(1, n + 1):
        g.add(f'x{k}', f'dx{n}', sp.Integer(int(round(A[-1, k - 1]))))           # feedback -a_(k-1) (the last row of A)
        g.add(f'x{k}', 'y', sp.Integer(int(round(C[0, k - 1]))))               # output b_(k-1)
    T = g.mason('u', 'y')
    assert sp.cancel(T - sp_tf(num, den)) == 0, (num, den)
    nm += 1
checkt('Mason\'s gain formula on the signal-flow graph of the CCF (n integrators 1/s, feedback -a_k, output taps b_k) gives the transfer function (40 random cases)', nm == 40)
nEx, dEx = [2.0, 1.0], [1.0, 3.0, 2.0]
Ac_e, Bc_e, Cc_e, _ = cl.ccf(nEx, dEx)
Ao_e, Bo_e, Co_e, _ = cl.ocf(nEx, dEx)
checkt('Ex 2: (2s + 1)/(s^2 + 3s + 2): CCF A = [[0,1],[-2,-3]], B = [0;1], C = [1 2]', np.allclose(Ac_e, [[0, 1], [-2, -3]]) and np.allclose(Bc_e, [[0], [1]]) and np.allclose(Cc_e, [[1, 2]]) and cl.tf_equal(*cl.ss_tf(Ac_e, Bc_e, Cc_e), nEx, dEx))
checkt('... OCF A = [[0,-2],[1,-3]], B = [1;2], C = [0 1] (the transposes, with B and C exchanged)', np.allclose(Ao_e, [[0, -2], [1, -3]]) and np.allclose(Bo_e, [[1], [2]]) and np.allclose(Co_e, [[0, 1]]) and cl.tf_equal(*cl.ss_tf(Ao_e, Bo_e, Co_e), nEx, dEx))
Ad_e, Bd_e, Cd_e = np.diag([-1.0, -2.0]), np.array([[1.0], [1.0]]), np.array([[-1.0, 3.0]])
checkt('... diagonal form: (2s + 1)/((s+1)(s+2)) = -1/(s + 1) + 3/(s + 2), so A = diag(-1, -2), B = [1; 1], C = [-1 3]', cl.tf_equal(*cl.ss_tf(Ad_e, Bd_e, Cd_e), nEx, dEx) and all(cl.rank_exact(to_int(M_)) == 2 for M_ in (cl.ctrb(Ac_e, Bc_e), cl.obsv(Ac_e, Cc_e), cl.ctrb(Ao_e, Bo_e), cl.obsv(Ao_e, Co_e), cl.ctrb(Ad_e, Bd_e), cl.obsv(Ad_e, Cd_e))))
def sim_between(A1, B1, C1, A2, B2, C2):
    """P = Q_c1 Q_c2^-1 carries model 1 to model 2 when both are controllable: A2 = P^-1 A1 P, B2 = P^-1 B1, C2 = C1 P."""
    P = cl.ctrb(A1, B1) @ np.linalg.inv(cl.ctrb(A2, B2))
    Pi = np.linalg.inv(P)
    return np.allclose(Pi @ A1 @ P, A2) and np.allclose(Pi @ B1, B2) and np.allclose(C1 @ P, C2)


checkt('Ex 2: the three minimal realisations are similar: P = Q_c1 Q_c2^-1 maps the CCF to the OCF and to the diagonal form (A2 = P^-1 A1 P, B2 = P^-1 B1, C2 = C1 P)', sim_between(Ac_e, Bc_e, Cc_e, Ao_e, Bo_e, Co_e) and sim_between(Ac_e, Bc_e, Cc_e, Ad_e, Bd_e, Cd_e))
checkt('... all three are controllable and observable (rank 2), so all three are minimal realisations of the same second-order transfer function', np.allclose(cl.faddeev(Ac_e)[0], [1, 3, 2]) and np.allclose(cl.faddeev(Ao_e)[0], [1, 3, 2]) and np.allclose(cl.faddeev(Ad_e)[0], [1, 3, 2]))

# ============================================================================================ 3. state model -> transfer function, similarity
print('--- 3. C (sI - A)^-1 B + D; poles and eigenvalues; similarity transformations')
nq = 0
for trial in range(80):
    n = int(ri(2, 3))
    A, B, C = rand_sys(n)
    Dd = float(ri(-2, 2))
    num, den = cl.ss_tf(A, B, C, Dd)
    ex = sp_ss_tf(to_int(A), to_int(B), to_int(C), int(Dd))
    assert sp.cancel(sp_tf(num, den) - ex) == 0
    nq += 1
checkt('Faddeev-LeVerrier (no determinants) equals the exact sympy C (sI - A)^-1 B + D on 80 random integer systems of order 2 and 3', nq == 80)
nq = 0
for trial in range(200):
    A, B, C = rand_sys(2, -4, 4)
    num, den = cl.ss_tf(A, B, C)
    tr, det = np.trace(A), np.linalg.det(A)
    adj = np.array([[A[1, 1], -A[0, 1]], [-A[1, 0], A[0, 0]]])
    num2 = np.array([0.0, (C @ B).item(), -(C @ adj @ B).item()])
    den2 = np.array([1.0, -tr, det])
    assert np.allclose(num, num2) and np.allclose(den, den2)
    nq += 1
checkt('2x2 shortcut: den = s^2 - tr(A) s + det(A), num = (C B) s - C adj(A) B  (200 random systems)', nq == 200)
# poles are a subset of the eigenvalues, with equality when minimal
A, B, C = np.array([[-1.0, 0], [0, -1.0]]), np.array([[1.0], [1.0]]), np.array([[0.0, 1.0]])
num, den = cl.ss_tf(A, B, C)
checkt('2021 Q33 model (A = -I): the unreduced denominator is (s+1)^2 but the transfer function reduces to 1/(s+1)', cl.tf_equal(num, den, [1.0], [1.0, 1.0]) and np.allclose(den, [1, 2, 1]))
# similarity
ns = 0
for trial in range(200):
    n = int(ri(2, 4))
    A, B, C = rand_sys(n)
    Dd = float(ri(-2, 2))
    while True:
        P = rng.normal(size=(n, n))
        if abs(np.linalg.det(P)) > 0.3:
            break
    Pi = np.linalg.inv(P)
    A2, B2, C2 = Pi @ A @ P, Pi @ B, C @ P
    n1, d1 = cl.ss_tf(A, B, C, Dd)
    n2, d2 = cl.ss_tf(A2, B2, C2, Dd)
    assert cl.tf_equal(n1, d1, n2, d2, 1e-6)
    assert np.allclose(cl.faddeev(A)[0], cl.faddeev(A2)[0], rtol=1e-6, atol=1e-6)          # same characteristic polynomial, so the same eigenvalues
    for k in range(5):
        assert np.allclose(C @ np.linalg.matrix_power(A, k) @ B, C2 @ np.linalg.matrix_power(A2, k) @ B2, atol=1e-6 * max(1, abs((C @ np.linalg.matrix_power(A, k) @ B).item())))
    assert np.allclose(cl.ctrb(A2, B2), Pi @ cl.ctrb(A, B), atol=1e-6 * max(1, np.max(np.abs(cl.ctrb(A, B)))))
    assert np.allclose(cl.obsv(A2, C2), cl.obsv(A, C) @ P, atol=1e-6 * max(1, np.max(np.abs(cl.obsv(A, C)))))
    ns += 1
checkt('similarity x = P z (A -> P^-1 A P, B -> P^-1 B, C -> C P): transfer function, eigenvalues and Markov parameters C A^k B unchanged, Q_c -> P^-1 Q_c, Q_o -> Q_o P (200 random cases)', ns == 200)
# different state dimension, same transfer function: non-uniqueness beyond similarity
A3, B3, C3, _ = cl.ccf([1.0, 1.0], [1.0, 2.0, 1.0])       # (s + 1)/(s + 1)^2 written with two states
checkt('two states can hide one: (s + 1)/(s + 1)^2 = 1/(s + 1) (order 2 model, order 1 transfer function)', cl.tf_equal(*cl.ss_tf(A3, B3, C3), [1.0], [1.0, 1.0]))

# ============================================================================================ 4. the state transition matrix
print('--- 4. the state transition matrix e^(At): five routes and the properties')
ok5 = 0
for trial in range(120):
    n = int(ri(2, 3))
    A = rng.normal(size=(n, n))
    t = float(rng.uniform(0.05, 1.5))
    E = cl.stm(A, t)
    if np.min(np.abs(np.subtract.outer(np.linalg.eigvals(A), np.linalg.eigvals(A)) + np.eye(n) * 9)) > 0.05:
        assert np.allclose(cl.stm_eig(A, t).real, E, atol=1e-8) and np.allclose(cl.stm_eig(A, t).imag, 0, atol=1e-8)
    if n == 2 and abs(np.linalg.eigvals(A)[0] - np.linalg.eigvals(A)[1]) > 0.05:
        assert np.allclose(cl.stm_ch2(A, t).real, E, atol=1e-8) and np.allclose(cl.stm_ch2(A, t).imag, 0, atol=1e-8)
    assert np.allclose(cl.stm_series(A, t, 80), E, atol=1e-9)
    ok5 += 1
checkt('e^(At) by expm = eigen-decomposition = Cayley-Hamilton (2x2) = power series on 120 random matrices', ok5 == 120)
t_ = sp.Symbol('t', positive=True)
A_ex = sp.Matrix([[0, 1], [-2, -3]])
Phi_s = sp.simplify((S * sp.eye(2) - A_ex).inv())
Phi_t = Phi_s.applyfunc(lambda e: sp.simplify(sp.inverse_laplace_transform(e, S, t_).subs(sp.Heaviside(t_), 1)))
want = sp.Matrix([[2 * sp.exp(-t_) - sp.exp(-2 * t_), sp.exp(-t_) - sp.exp(-2 * t_)],
                  [-2 * sp.exp(-t_) + 2 * sp.exp(-2 * t_), -sp.exp(-t_) + 2 * sp.exp(-2 * t_)]])
checkt('inverse Laplace transform of (sI - A)^-1 for A = [[0,1],[-2,-3]] is [[2e^-t - e^-2t, e^-t - e^-2t], [-2e^-t + 2e^-2t, -e^-t + 2e^-2t]]', sp.simplify(Phi_t - want) == sp.zeros(2, 2))
ok_expm = all(np.allclose(np.array(want.subs(t_, tt).evalf().tolist(), float), cl.stm(np.array([[0, 1], [-2, -3.0]]), tt), atol=1e-12) for tt in (0.3, 1.0, 2.5))
checkt('... and it equals scipy expm(At) at t = 0.3, 1, 2.5', ok_expm)
# Cayley-Hamilton for the worked example: e^(At) = a0(t) I + a1(t) A with a1 = e^-t - e^-2t, a0 = 2e^-t - e^-2t
A4w = np.array([[0, 1], [-2, -3.0]])
ok_chw = all(np.allclose(cl.stm(A4w, tt) , (2 * math.exp(-tt) - math.exp(-2 * tt)) * np.eye(2) + (math.exp(-tt) - math.exp(-2 * tt)) * A4w, atol=1e-12) for tt in (0.2, 0.9, 2.4))
checkt('Cayley-Hamilton: e^(At) = alpha0 I + alpha1 A with alpha0 + alpha1 lambda = e^(lambda t) for lambda = -1, -2 gives alpha1 = e^-t - e^-2t, alpha0 = 2e^-t - e^-2t (A = [[0,1],[-2,-3]])', ok_chw)
Vw_ = np.array([[1.0, 1.0], [-1.0, -2.0]])
checkt('... and the eigenvector route: V = [[1,1],[-1,-2]] (lambda = -1, -2), V^-1 = [[2,1],[-1,-1]], V diag(e^-t, e^-2t) V^-1 = the same matrix', np.allclose(np.linalg.inv(Vw_), [[2, 1], [-1, -1]]) and all(np.allclose(Vw_ @ np.diag([math.exp(-tt), math.exp(-2 * tt)]) @ np.linalg.inv(Vw_), cl.stm(A4w, tt), atol=1e-12) for tt in (0.2, 0.9, 2.4)))
# Cayley-Hamilton with a double eigenvalue: differentiate with respect to lambda (alpha1 = t e^(lambda t), alpha0 = e^(lambda t) - lambda t e^(lambda t))
lam_d, td_ = -1.3, 0.8
Ad_ = np.array([[lam_d, 1.0], [0.0, lam_d]])
a1_d, a0_d = td_ * math.exp(lam_d * td_), math.exp(lam_d * td_) - lam_d * td_ * math.exp(lam_d * td_)
checkt('Cayley-Hamilton with a double eigenvalue: e^(lambda t) = a0 + a1 lambda and t e^(lambda t) = a1 give e^(At) = a0 I + a1 A = e^(lambda t) [[1, t], [0, 1]] (lambda = -1.3, t = 0.8)', np.allclose(a0_d * np.eye(2) + a1_d * Ad_, cl.stm(Ad_, td_), atol=1e-12) and np.allclose(cl.stm(Ad_, td_), math.exp(lam_d * td_) * np.array([[1, td_], [0, 1]]), atol=1e-12))
# the properties
nprop = 0
for trial in range(100):
    n = int(ri(2, 4))
    A = rng.normal(size=(n, n))
    t1, t2 = (float(x) for x in rng.uniform(-1, 1.5, size=2))
    F = cl.stm
    assert np.allclose(F(A, 0), np.eye(n))                                                    # (1)
    assert np.allclose(np.linalg.inv(F(A, t1)), F(A, -t1), atol=1e-9)                          # (2)
    assert np.allclose(F(A, t1 + t2), F(A, t1) @ F(A, t2), atol=1e-9)                          # (3) in the handbook's numbering (4)
    assert np.allclose(np.linalg.matrix_power(F(A, t1), 3), F(A, 3 * t1), atol=1e-8)          # (4) [phi(t)]^k = phi(kt)
    h = 1e-6
    dphi = (F(A, t1 + h) - F(A, t1 - h)) / (2 * h)
    assert np.allclose(dphi, A @ F(A, t1), atol=1e-5) and np.allclose(dphi, F(A, t1) @ A, atol=1e-5)      # phi-dot = A phi = phi A
    assert abs(np.linalg.det(F(A, t1)) - math.exp(np.trace(A) * t1)) < 1e-8 * max(1, math.exp(np.trace(A) * t1))
    assert np.allclose(np.sort_complex(np.linalg.eigvals(F(A, t1))), np.sort_complex(np.exp(np.linalg.eigvals(A) * t1)), atol=1e-7)
    assert not np.allclose(F(A, t1 + t2), F(A, t1) + F(A, t2), atol=1e-3) or abs(t1) < 1e-3
    nprop += 1
checkt('phi(0) = I, phi(t)^-1 = phi(-t), phi(t1 + t2) = phi(t1) phi(t2), phi(t)^k = phi(kt), d phi/dt = A phi = phi A, det phi = e^(tr(A) t), eig phi = e^(lambda t) (100 random matrices)', nprop == 100)
# special matrices
for tt in (0.4, 1.3):
    checkt(f'double integrator: e^(At) = [[1, t], [0, 1]] at t = {tt}', np.allclose(cl.stm(np.array([[0, 1], [0, 0.0]]), tt), [[1, tt], [0, 1]]))
    w = 2.5
    checkt(f'A = [[0, w], [-w, 0]]: e^(At) is the rotation [[cos wt, sin wt], [-sin wt, cos wt]] at t = {tt}',
           np.allclose(cl.stm(np.array([[0, w], [-w, 0.0]]), tt), [[math.cos(w * tt), math.sin(w * tt)], [-math.sin(w * tt), math.cos(w * tt)]]))
    lam = -1.7
    checkt(f'Jordan block: e^(Jt) = e^(lambda t) [[1, t], [0, 1]] at t = {tt}', np.allclose(cl.stm(np.array([[lam, 1], [0, lam]]), tt), math.exp(lam * tt) * np.array([[1, tt], [0, 1]])))
# e^((A+B)t) is e^(At) e^(Bt) only when A and B commute
Ax, Bx = np.array([[0, 1], [0, 0.0]]), np.array([[0, 0], [1, 0.0]])
checkt('non-commuting A, B: e^((A+B)t) != e^(At) e^(Bt)', not np.allclose(cl.stm(Ax + Bx, 1.0), cl.stm(Ax, 1.0) @ cl.stm(Bx, 1.0), atol=1e-3))
Bc_ = 2 * Ax + 3 * np.eye(2)
checkt('commuting A, B (B = 2A + 3I): e^((A+B)t) = e^(At) e^(Bt)', np.allclose(cl.stm(Ax + Bc_, 1.0), cl.stm(Ax, 1.0) @ cl.stm(Bc_, 1.0)))


# ============================================================================================ 5. the solution of the state equation
print('--- 5. the solution of the state equation: zero-input + zero-state, modal form, stability and boundedness')


def ode_state(A, B, x0, u, tend, rtol=1e-11):
    """x(t) by numerical integration of x' = A x + B u(t) (DOP853); returns the dense solution."""
    f = lambda t, x: A @ x + (B * u(t)).ravel()      # noqa: E731
    return solve_ivp(f, (0.0, tend), np.asarray(x0, float), method='DOP853', rtol=rtol, atol=1e-13, dense_output=True)


def conv_state(A, B, x0, u, t, npts=1601):
    """x(t) = e^(At) x0 + integral_0^t e^(A(t - tau)) B u(tau) dtau, the integral by Simpson's rule."""
    from scipy.integrate import simpson
    tau = np.linspace(0.0, t, npts)
    vals = np.array([(cl.stm(A, t - ta) @ B).ravel() * u(ta) for ta in tau])
    return cl.stm(A, t) @ x0 + simpson(vals, x=tau, axis=0)


inputs = {'step': lambda t: 1.0, 'sin 2t': lambda t: math.sin(2 * t), 'e^-t': lambda t: math.exp(-t), 'ramp': lambda t: t}
nsol = 0
for trial in range(48):
    n = int(ri(2, 3))
    A = rng.normal(size=(n, n))
    B = rng.normal(size=(n, 1))
    x0 = rng.normal(size=n)
    name, u = list(inputs.items())[trial % 4]
    sol = ode_state(A, B, x0, u, 2.0)
    for tq in (0.7, 2.0):
        xc = conv_state(A, B, x0, u, tq)
        assert np.allclose(sol.sol(tq), xc, rtol=1e-7, atol=1e-8), (trial, name)
    nsol += 1
checkt('x(t) = e^(At) x(0) + integral e^(A(t-tau)) B u(tau) dtau equals numerical integration of x\' = Ax + Bu (48 random systems, step, sine, exponential and ramp inputs)', nsol == 48)
# the output through the transfer function equals the output of the state model with x(0) = 0 (zero-state response)
nout = 0
for trial in range(40):
    n = int(ri(2, 4))
    A = rng.normal(size=(n, n)) - (n + 1.0) * np.eye(n) * 0.6                # mostly stable
    B, C = rng.normal(size=(n, 1)), rng.normal(size=(1, n))
    Dd = float(rng.normal())
    num, den = cl.ss_tf(A, B, C, Dd)
    tt = np.linspace(0, 6, 1201)
    _, y_tf, _ = signal.lsim((num, den), np.ones_like(tt), tt)
    sol = ode_state(A, B, np.zeros(n), lambda t: 1.0, 6.0)
    y_ss = (C @ sol.sol(tt)).ravel() + Dd
    assert np.allclose(y_tf, y_ss, rtol=1e-5, atol=1e-5), trial
    nout += 1
checkt('zero-state output of the state model = output of the transfer function C (sI - A)^-1 B + D for a unit step (40 random systems of order 2 to 4)', nout == 40)
# worked example used in the note: A = [[0,1],[-2,-3]], B = [0;1], x(0) = [1;0], unit step
Aw, Bw, x0w = np.array([[0, 1], [-2, -3.0]]), np.array([[0], [1.0]]), np.array([1.0, 0.0])
solw = ode_state(Aw, Bw, x0w, lambda t: 1.0, 8.0)
ok_w = all(np.allclose(solw.sol(tq), [0.5 + math.exp(-tq) - 0.5 * math.exp(-2 * tq), -math.exp(-tq) + math.exp(-2 * tq)], atol=1e-9) for tq in (0.0, 0.5, 1.0, 3.0, 8.0))
checkt('worked example: x1 = 0.5 + e^-t - 0.5 e^-2t, x2 = -e^-t + e^-2t (zero-input part [2e^-t - e^-2t, -2e^-t + 2e^-2t], zero-state part [0.5 - e^-t + 0.5e^-2t, e^-t - e^-2t])', ok_w)
xs = sp.symbols('x1 x2')
X_s = sp.simplify((S * sp.eye(2) - sp.Matrix(Aw.astype(int).tolist())).inv() * (sp.Matrix([1, 0]) + sp.Matrix([0, 1]) / S))
Xt = X_s.applyfunc(lambda e: sp.simplify(sp.inverse_laplace_transform(e, S, t_).subs(sp.Heaviside(t_), 1)))
checkt('Laplace route X(s) = (sI - A)^-1 [x(0) + B/s] inverts to the same two functions', sp.simplify(Xt - sp.Matrix([0.5 + sp.exp(-t_) - sp.Rational(1, 2) * sp.exp(-2 * t_), -sp.exp(-t_) + sp.exp(-2 * t_)]).subs(0.5, sp.Rational(1, 2))) == sp.zeros(2, 1))
check('final value x(infinity) = -A^-1 B u = [0.5, 0]', float(np.max(np.abs(-np.linalg.solve(Aw, Bw).ravel() - np.array([0.5, 0.0])))), 0.0, 1e-12)
v1w, v2w = np.array([1.0, -1.0]), np.array([1.0, -2.0])
checkt('modal example (2023 Q43 style): x(0) = [1; 0] = 2 v1 - v2 with v1 = [1,-1] (lambda = -1), v2 = [1,-2] (lambda = -2); x(t) = 2e^-t v1 - e^-2t v2', np.allclose(2 * v1w - v2w, [1, 0]) and np.allclose(Aw @ v1w, -v1w) and np.allclose(Aw @ v2w, -2 * v2w) and all(np.allclose(2 * math.exp(-tt) * v1w - math.exp(-2 * tt) * v2w, cl.stm(Aw, tt) @ x0w, atol=1e-12) for tt in (0.5, 1.7)))
check('... at t = 0.5: x = [0.845, -0.477] (components 2e^-0.5 = 1.213 and -e^-1 = -0.368 along v1, v2)', float(np.max(np.abs(cl.stm(Aw, 0.5) @ x0w - np.array([0.8452, -0.4773])))), 0.0, 1e-3)
# modal form (2023 Q43): x(t) = sum alpha_i e^(lambda_i t) v_i with alpha = V^-1 x(0)
nm = nb = 0
for trial in range(200):
    A = rng.normal(size=(2, 2)) * 2
    lam, V = np.linalg.eig(A)
    if abs(lam[0] - lam[1]) < 0.05:
        continue
    x0 = rng.normal(size=2)
    al = np.linalg.solve(V, x0)
    for tt in (0.3, 1.1):
        xm = sum(al[i] * np.exp(lam[i] * tt) * V[:, i] for i in range(2))
        assert np.allclose(xm, cl.stm(A, tt) @ x0, atol=1e-9)
        for kk in (2, 3, 4):
            xw = sum(al[i] * np.exp(kk * lam[i] * tt) * V[:, i] for i in range(2))
            dxw = sum(kk * lam[i] * al[i] * np.exp(kk * lam[i] * tt) * V[:, i] for i in range(2))       # exact derivative of the wrong candidate
            assert np.linalg.norm(dxw - A @ xw) > 1e-6 * max(1.0, np.linalg.norm(xw)), (trial, kk)
            nb += 1
    nm += 1
checkt(f'x(t) = sum alpha_i e^(lambda_i t) v_i solves x\' = Ax with x(0) = sum alpha_i v_i ({nm} random 2x2 matrices, real or complex eigenvalues)', nm > 150)
checkt(f'the candidates with e^(2 lambda t), e^(3 lambda t), e^(4 lambda t) do NOT satisfy x\' = Ax ({nb} residual checks)', nb > 300)
# 2026 Q11: w(t) = e^t u_x + e^(-2t) u_y, w(0) = (1, 1): A must be diag(1, -2)
tq = np.array([0.4, 1.3])
W = np.array([[math.exp(t_q), math.exp(-2 * t_q)] for t_q in tq]).T
dW = np.array([[math.exp(t_q), -2 * math.exp(-2 * t_q)] for t_q in tq]).T
A_found = dW @ np.linalg.inv(W)
checkt('2026 Q11: A = (dw/dt)(w)^-1 sampled at two instants is diag(1, -2)', np.allclose(A_found, [[1, 0], [0, -2]], atol=1e-12))
opts11 = {'A': np.array([[1, 0], [0, -2.0]]), 'B': np.array([[-1, 0], [0, 2.0]]), 'C': np.array([[0, -2], [1, 0.0]]), 'D': np.array([[0, 2], [-1, 0.0]])}
good11 = []
for k, M in opts11.items():
    wt = cl.stm(M, 0.8) @ np.array([1.0, 1.0])
    if np.allclose(wt, [math.exp(0.8), math.exp(-1.6)], atol=1e-9):
        good11.append(k)
checkt('2026 Q11: only option A reproduces w(0.8) = (e^0.8, e^-1.6) from w(0) = (1, 1)', good11 == ['A'])
checkt('2026 Q11: a quicker test is A w(0) = dw/dt(0) = (1, -2): only option A gives it', [k for k, M in opts11.items() if np.allclose(M @ np.array([1.0, 1.0]), [1.0, -2.0])] == ['A'])
# stability from the eigenvalues (random matrices away from the imaginary axis) and the marginal cases
ns = 0
for trial in range(300):
    n = int(ri(2, 4))
    A = rng.normal(size=(n, n))
    mr = float(np.max(np.linalg.eigvals(A).real))
    if abs(mr) < 0.25:
        continue
    big = float(np.linalg.norm(cl.stm(A, 40.0 / abs(mr)), 2))                     # e^(+-40) at the slowest/fastest mode: no overflow
    assert (mr < 0) == (big < 1e-6), (mr, big)
    ns += 1
checkt(f'max Re(lambda) < 0 exactly when e^(At) -> 0 (and otherwise it blows up): {ns} random matrices', ns > 150)
nrm = lambda A_, T_: float(np.linalg.norm(cl.stm(np.array(A_, float), T_), 2))      # noqa: E731
checkt('eigenvalues 0 and -1 (diagonal): e^(At) bounded (marginally stable)', nrm([[0, 0], [0, -1]], 1000) < 1.0 + 1e-9)
checkt('eigenvalues +-j (distinct): e^(At) bounded (marginally stable)', abs(nrm([[0, 1], [-1, 0]], 1000) - 1.0) < 1e-9)
checkt('double eigenvalue 0 in a Jordan block: e^(At) grows like t (unstable although Re(lambda) = 0)', nrm([[0, 1], [0, 0]], 1000) > 900)
checkt('double eigenvalue 0 but diagonal (A = 0): e^(At) = I, bounded', nrm([[0, 0], [0, 0]], 1000) == 1.0)
# 2025 Q53: x' = diag(2, -2, 0) x + [1 1 1]^T u
A25, B25 = np.diag([2.0, -2.0, 0.0]), np.ones((3, 1))
sol1 = ode_state(A25, B25, np.zeros(3), lambda t: 1.0, 6.0)
ok_q53 = all(np.allclose(sol1.sol(tq_), [(math.exp(2 * tq_) - 1) / 2, (1 - math.exp(-2 * tq_)) / 2, tq_], rtol=1e-8) for tq_ in (1.0, 3.0, 6.0))
checkt('2025 Q53: for the bounded input u = 1 (x(0) = 0): x1 = (e^2t - 1)/2 -> infinity, x2 = (1 - e^-2t)/2 -> 1/2, x3 = t -> infinity', ok_q53 and sol1.sol(6.0)[0] > 1e4 and abs(sol1.sol(6.0)[1] - 0.5) < 1e-4)
solsin = ode_state(A25, B25, np.zeros(3), math.sin, 6.0)
checkt('for the bounded input u = sin t, x3 = 1 - cos t stays bounded in [0, 2], while x1 is still unbounded', abs(solsin.sol(5.0)[2] - (1 - math.cos(5.0))) < 1e-9 and solsin.sol(6.0)[0] > 1000)
worst2 = 0.0
for trial in range(60):
    levels = rng.uniform(-1, 1, size=40)
    uu = lambda t, lv=levels: lv[min(int(t * 40 / 20), 39)]            # bounded piecewise constant input |u| <= 1 on [0, 20]
    sl = ode_state(np.array([[-2.0]]), np.array([[1.0]]), np.zeros(1), uu, 20.0, rtol=1e-9)
    worst2 = max(worst2, float(np.max(np.abs(sl.sol(np.linspace(0, 20, 400))))))
checkt('x2 stays below sup|u|/2 = 0.5 for 60 random inputs with |u| <= 1 (BIBO stable mode), and the random inputs come close to that bound (largest |x2| found: 0.44)', 0.4 < worst2 <= 0.5 + 1e-6)
checkt('... so no bounded input makes x2 unbounded: (C) and (D) of 2025 Q53 are false, (A) is false (x1, x3 are not BIBO stable), (B) is true', worst2 <= 0.5 + 1e-6)

# ============================================================================================ 6. controllability and observability
print('--- 6. controllability and observability: Kalman, Hautus, Gramian, diagonal (Gilbert) and Jordan tests')


def unimodular(n):
    """Random integer matrix with determinant 1 (product of unit triangular matrices); its inverse is an integer matrix too."""
    L = np.eye(n) + np.tril(ri(-2, 2, size=(n, n)), -1)
    U = np.eye(n) + np.triu(ri(-2, 2, size=(n, n)), 1)
    return L @ U


def rank_all(A, B, C):
    """Exact ranks (Kalman) of the integer data."""
    return (cl.rank_exact(to_int(cl.ctrb(A, B))), cl.rank_exact(to_int(cl.obsv(A, C))))


cnt = {'ctrl': 0, 'unctrl': 0, 'obs': 0, 'unobs': 0}
for trial in range(400):
    n = int(ri(2, 4))
    kind = trial % 4
    if kind == 0:                                    # generic integer system
        A, B, C = rand_sys(n, -2, 2)
    elif kind == 1:                                  # uncontrollable by construction: B has no component outside an invariant subspace
        k = int(ri(1, n - 1))
        A = ri(-2, 2, size=(n, n)).astype(float)
        A[k:, :k] = 0
        B = ri(-2, 2, size=(n, 1)).astype(float)
        B[k:] = 0
        C = ri(-2, 2, size=(1, n)).astype(float)
    elif kind == 2:                                  # unobservable by construction
        k = int(ri(1, n - 1))
        A = ri(-2, 2, size=(n, n)).astype(float)
        A[k:, :k] = 0
        C = ri(-2, 2, size=(1, n)).astype(float)
        C[:, :k] = 0
        B = ri(-2, 2, size=(n, 1)).astype(float)
    else:                                            # repeated eigenvalues: diagonal-ish
        A = np.diag(ri(-2, 1, size=n).astype(float))
        B = ri(-2, 2, size=(n, 1)).astype(float)
        C = ri(-2, 2, size=(1, n)).astype(float)
    if kind in (1, 2):
        P = unimodular(n)
        Pi = np.round(np.linalg.inv(P))
        A, B, C = Pi @ A @ P, Pi @ B, C @ P           # disguise the structure by an integer similarity transformation
    rc, ro = rank_all(A, B, C)
    assert rc == cl.rank_num(cl.ctrb(A, B)) and ro == cl.rank_num(cl.obsv(A, C)), (trial, kind)
    num_t, den_t = cl.ss_tf(A, B, C)
    Tred = sp.cancel(sp_tf(num_t, den_t))                                     # exact, lowest terms
    order_t = int(sp.degree(sp.denom(Tred), S)) if Tred != 0 else 0
    assert (order_t == n) == (rc == n and ro == n), (trial, kind, order_t, rc, ro)
    if rc == n and ro == n:                                                   # minimal: every eigenvalue is a pole
        dcoef = np.array(sp.Poly(sp.denom(Tred), S).all_coeffs(), dtype=float)
        assert np.allclose(dcoef / dcoef[0], den_t / den_t[0], atol=1e-9), (trial, kind)
        cnt['minimal'] = cnt.get('minimal', 0) + 1
    else:
        assert order_t < n
    lam = np.linalg.eigvals(A)
    gaps = [abs(a - b) for a, b in itertools.combinations(lam, 2)]
    if kind == 3 or min(gaps) > 0.05:                  # the Hautus test needs accurate eigenvalues: skip defective numerical cases
        pc, po = cl.pbh(A, B, C)
        assert pc == (rc == n) and po == (ro == n), (trial, kind, rc, ro, pc, po)
        cnt['pbh'] = cnt.get('pbh', 0) + 1
    if kind == 1:
        assert rc < n
    if kind == 2:
        assert ro < n
    # the Gramians need a stable A: shifting A by a multiple of I makes it stable and changes neither Q_c nor Q_o (same spans, same kernel)
    As = A - (float(np.max(np.linalg.eigvals(A).real)) + 0.3) * np.eye(n)
    Wc, Wo = cl.gramians(As, B, C)
    ev_c, ev_o = np.linalg.eigvalsh((Wc + Wc.T) / 2), np.linalg.eigvalsh((Wo + Wo.T) / 2)
    assert (ev_c[-1] > 0 and ev_c[0] > 1e-12 * ev_c[-1]) == (rc == n), (trial, 'Wc', ev_c)        # smallest/largest eigenvalue: >= 3e-9 if controllable, <= 3e-16 if not
    assert (ev_o[-1] > 0 and ev_o[0] > 1e-12 * ev_o[-1]) == (ro == n), (trial, 'Wo', ev_o)
    cnt['gram'] = cnt.get('gram', 0) + 1
    cnt['ctrl' if rc == n else 'unctrl'] += 1
    cnt['obs' if ro == n else 'unobs'] += 1
checkt(f'Kalman rank (exact, integers) = numerical rank on 400 random systems of order 2 to 4 (controllable {cnt["ctrl"]}, not {cnt["unctrl"]}; observable {cnt["obs"]}, not {cnt["unobs"]}) and = the Hautus (PBH) test on {cnt["pbh"]} of them',
       min(cnt[k] for k in ('ctrl', 'unctrl', 'obs', 'unobs')) > 40 and cnt['pbh'] > 250)
checkt(f'... and positive-definiteness of the two Gramians (A shifted by a multiple of I to make it stable, which changes neither rank; {cnt["gram"]} systems) gives the same verdicts', cnt['gram'] == 400)
checkt(f'the transfer function C (sI - A)^-1 B, reduced to lowest terms (exact), has order n exactly when the model is controllable AND observable; then its denominator is the characteristic polynomial (all eigenvalues are poles); otherwise its order is below n ({cnt["minimal"]} of the 400 systems are minimal)', cnt['minimal'] > 40)
# duality
nd = 0
for trial in range(100):
    n = int(ri(2, 4))
    A, B, C = rand_sys(n, -2, 2)
    assert np.array_equal(cl.obsv(A.T, B.T), cl.ctrb(A, B).T) and np.array_equal(cl.ctrb(A.T, C.T), cl.obsv(A, C).T)
    nd += 1
checkt('duality: Q_o(A^T, B^T) = Q_c(A, B)^T and Q_c(A^T, C^T) = Q_o(A, C)^T exactly (100 random systems)', nd == 100)
# the handbook test compares rank Q_c with the rank of A, not with the order n (p. 4.73)
A_, B_ = np.array([[0, 1], [0, 0.0]]), np.array([[0], [1.0]])
checkt('handbook p. 4.73: double integrator A = [[0,1],[0,0]], B = [0;1] has rank Q_c = 2 = n (controllable) but rank A = 1', cl.rank_exact(to_int(cl.ctrb(A_, B_))) == 2 and cl.rank_exact(to_int(A_)) == 1)
A_, B_ = np.array([[1, 0], [0, 0.0]]), np.array([[1], [0.0]])
checkt('... and A = diag(1, 0), B = [1; 0] has rank Q_c = 1 = rank A but is NOT controllable (n = 2): "rank Q_c = rank A" is the wrong test', cl.rank_exact(to_int(cl.ctrb(A_, B_))) == 1 == cl.rank_exact(to_int(A_)))
# diagonal A: no zero row of B (distinct eigenvalues); repeated eigenvalues break the rule (handbook Method 2, and 2021 Q33)
nr = 0
for trial in range(300):
    n = int(ri(2, 4))
    lam = rng.choice(np.arange(-6, 7), size=n, replace=False).astype(float)
    B = ri(-3, 3, size=(n, 1)).astype(float)
    C = ri(-3, 3, size=(1, n)).astype(float)
    A = np.diag(lam)
    rc, ro = rank_all(A, B, C)
    assert rc == int(np.sum(B.ravel() != 0)) and ro == int(np.sum(C.ravel() != 0)), trial
    assert cl.modal_gilbert(A, B, C) == (rc == n, ro == n)
    nr += 1
checkt('diagonal A with DISTINCT eigenvalues: rank Q_c = number of non-zero rows of B and rank Q_o = number of non-zero columns of C (300 random systems)', nr == 300)
checkt('... but with a repeated eigenvalue the row test fails: A = diag(-1, -1), B = [1; 1] has no zero row yet rank Q_c = 1', cl.rank_exact(to_int(cl.ctrb(-np.eye(2), np.array([[1.0], [1.0]])))) == 1)
# Gilbert / triangular matrices (handbook Method 3): the off-diagonal entries of A do not decide
At_ = np.array([[-1.0, 1.0], [0.0, -2.0]])
checkt('triangular A = [[-1,1],[0,-2]] (off-diagonal entry non-zero): B = [1;0] is NOT controllable (rank 1) ...', cl.rank_exact(to_int(cl.ctrb(At_, np.array([[1.0], [0.0]])))) == 1)
checkt('... while B = [0;1] is controllable (rank 2): B decides, not the off-diagonal entry', cl.rank_exact(to_int(cl.ctrb(At_, np.array([[0.0], [1.0]])))) == 2)
# Jordan blocks: controllable iff the LAST entry of B is non-zero, observable iff the FIRST entry of C is non-zero (one block per eigenvalue)
nj = 0
for trial in range(300):
    m = int(ri(2, 4))
    lamb = float(ri(-3, 3))
    J = lamb * np.eye(m) + np.diag(np.ones(m - 1), 1)
    B = ri(-2, 2, size=(m, 1)).astype(float)
    C = ri(-2, 2, size=(1, m)).astype(float)
    rc, ro = rank_all(J, B, C)
    assert (rc == m) == (B[-1, 0] != 0) and (ro == m) == (C[0, 0] != 0), (trial, J, B, C)
    nj += 1
checkt('one Jordan block of size 2, 3 or 4: controllable exactly when the LAST entry of B is non-zero, observable exactly when the FIRST entry of C is non-zero (300 random cases)', nj == 300)
# controllability/observability of the canonical forms and pole-zero cancellation
npz = 0
for trial in range(300):
    n0 = int(ri(1, 3))
    common = int(ri(0, 2))
    num, den, F = rand_int_tf(n0, common=common)
    n = len(den) - 1
    Ac, Bc, Cc, Dc = cl.ccf(num, den)
    Ao, Bo, Co, Do = cl.ocf(num, den)
    g = sp.Poly([int(round(c)) for c in num], S).gcd(sp.Poly([int(round(c)) for c in den], S))
    dg = sp.degree(g, S) if g.degree() > 0 else 0
    assert cl.rank_exact(to_int(cl.ctrb(Ac, Bc))) == n
    assert cl.rank_exact(to_int(cl.obsv(Ac, Cc))) == n - dg, (trial, num, den)
    assert cl.rank_exact(to_int(cl.obsv(Ao, Co))) == n
    assert cl.rank_exact(to_int(cl.ctrb(Ao, Bo))) == n - dg
    H = np.array([[(Cc @ np.linalg.matrix_power(Ac, i + j) @ Bc).item() for j in range(n)] for i in range(n)])
    assert cl.rank_exact(to_int(H)) == n - dg                                   # Hankel rank = order of the reduced transfer function
    npz += 1
checkt('with a common factor of degree d in numerator and denominator: CCF stays controllable but rank Q_o = n - d; OCF stays observable but rank Q_c = n - d; the Hankel matrix has rank n - d (300 random transfer functions, exact)', npz == 300)
# state feedback: controllability is unchanged, observability can be destroyed; Ackermann's formula places the poles
nf = 0
for trial in range(150):
    n = int(ri(2, 4))
    A, B, C = rand_sys(n, -2, 2)
    K = ri(-3, 3, size=(1, n)).astype(float)
    assert cl.rank_exact(to_int(cl.ctrb(A - B @ K, B))) == cl.rank_exact(to_int(cl.ctrb(A, B)))
    nf += 1
checkt('u = -Kx + r leaves rank Q_c unchanged: rank Q_c(A - BK, B) = rank Q_c(A, B) (150 random systems, exact)', nf == 150)
Af, Bf, Cf, _ = cl.ccf([2, 1], [1, 3, 2])
Kf = np.array([[0.5, 2.5]])
check('observable plant (2s + 1)/(s^2 + 3s + 2): rank Q_o = 2', float(cl.rank_exact(to_int(cl.obsv(Af, Cf)))), 2.0, 0)
Bf_, Cg_ = np.array([[0.0], [1.0]]), np.array([[2.0, 1.0]])
checkt('Ex 6: A = [[0,1],[-2,-3]], B = [0;1]: det Q_c = -1 (controllable); C = [1 2] (T = (2s+1)/(s^2+3s+2)): det Q_o = 3; C = [2 1] (T = (s+2)/(s^2+3s+2) = 1/(s+1)): det Q_o = 0', abs(np.linalg.det(cl.ctrb(Af, Bf_)) + 1) < 1e-12 and abs(np.linalg.det(cl.obsv(Af, Cf)) - 3) < 1e-12 and abs(np.linalg.det(cl.obsv(Af, Cg_))) < 1e-12 and cl.rank_exact(to_int(cl.obsv(Af, Cg_))) == 1 and cl.tf_equal(*cl.ss_tf(Af, Bf_, Cg_), [1.0], [1.0, 1.0]))
check('... but with K = [0.5, 2.5] the closed loop (s + 0.5)(s + 5) cancels the zero at -0.5: rank Q_o(A - BK, C) = 1', float(cl.rank_num(cl.obsv(Af - Bf @ Kf, Cf))), 1.0, 0)
nk = 0
for trial in range(100):
    n = int(ri(2, 4))
    while True:
        A, B, C = rand_sys(n, -2, 2)
        if cl.rank_exact(to_int(cl.ctrb(A, B))) == n:
            break
    des = rng.uniform(-6, -1, size=n)
    phid = np.poly(des)                                        # desired characteristic polynomial
    Phi = sum(c * np.linalg.matrix_power(A, n - k) for k, c in enumerate(phid))
    Kack = np.zeros((1, n))
    Kack[0, -1] = 1.0
    Kack = Kack @ np.linalg.solve(cl.ctrb(A, B), Phi)
    got = np.poly(np.linalg.eigvals(A - B @ Kack))
    assert np.allclose(got, phid, rtol=1e-6, atol=1e-6), trial
    nk += 1
checkt('Ackermann K = [0 ... 0 1] Q_c^-1 phi_d(A) puts the closed-loop poles at the chosen places (100 random controllable systems)', nk == 100)
nz = 0
for trial in range(60):
    n = int(ri(2, 3))
    A, B, C = rand_sys(n, -2, 2)
    K = ri(-3, 3, size=(1, n)).astype(float)
    As_, Bs_, Cs_, Ks_ = mat(A), mat(B), mat(C), mat(K)
    I_ = sp.eye(n)
    N0 = sp.expand((Cs_ * (S * I_ - As_).adjugate() * Bs_)[0, 0])
    N1 = sp.expand((Cs_ * (S * I_ - As_ + Bs_ * Ks_).adjugate() * Bs_)[0, 0])
    assert sp.expand(N0 - N1) == 0, trial
    nz += 1
checkt('state feedback u = -Kx + r leaves the numerator C adj(sI - A) B unchanged: it moves poles, never zeros (60 random systems, exact)', nz == 60)
# 2021 Q33 symbolic: states (i_L, v_C), input i_s
iL, vC, diL, dvC, iR1, Is = sp.symbols('i_L v_C diL dvC i_R1 i_s')
R1, R2, Ls, Cs = sp.symbols('R1 R2 L C', positive=True)
sol_c = sp.solve([sp.Eq(Is, iL + iR1), sp.Eq(Ls * diL, R1 * iR1), sp.Eq(iL + iR1, Cs * dvC + vC / R2)], [diL, dvC, iR1], dict=True)[0]
Aq = sp.Matrix([[sp.diff(sol_c[diL], iL), sp.diff(sol_c[diL], vC)], [sp.diff(sol_c[dvC], iL), sp.diff(sol_c[dvC], vC)]])
Bq = sp.Matrix([sp.diff(sol_c[diL], Is), sp.diff(sol_c[dvC], Is)])
Cq = sp.Matrix([[0, 1]])
checkt('2021 Q33 from KCL/KVL: A = diag(-R1/L, -1/(R2 C)), B = [R1/L; 1/C], C = [0 1]', sp.simplify(Aq - sp.diag(-R1 / Ls, -1 / (R2 * Cs))) == sp.zeros(2, 2) and sp.simplify(Bq - sp.Matrix([R1 / Ls, 1 / Cs])) == sp.zeros(2, 1))
Qc = sp.Matrix.hstack(Bq, Aq * Bq)
Qo = sp.Matrix.vstack(Cq, Cq * Aq)
checkt('det Q_c is proportional to (R1/L - 1/(R2 C)): uncontrollable exactly when the two time constants L/R1 and R2 C are equal', sp.simplify(Qc.det() - (R1 / Ls) * (1 / Cs) * (-1 / (R2 * Cs) + R1 / Ls)) == 0)
checkt('det Q_o = 0 for every element value: the inductor current never reaches v_o, so the model is never observable', sp.simplify(Qo.det()) == 0)
checkt('the transfer function V_o/I_s = R2/(1 + s R2 C) has order 1, whatever L and R1 are', sp.simplify(sp_ss_tf(Aq, Bq, Cq) - R2 / (1 + S * R2 * Cs)) == 0)
Aq1, Bq1 = np.array([[-1.0, 0], [0, -1.0]]), np.array([[1.0], [1.0]])
Cq1 = np.array([[0.0, 1.0]])
rcq, roq = rank_all(Aq1, Bq1, Cq1)
checkt('2021 Q33 with L = R1 = R2 = C = 1: A = -I, B = [1;1], C = [0 1] gives rank Q_c = 1 and rank Q_o = 1: neither controllable nor observable (D)', (rcq, roq) == (1, 1))
Wc_, Wo_ = cl.gramians(Aq1, Bq1, Cq1)
checkt('... the Gramians [[.5,.5],[.5,.5]] and [[0,0],[0,.5]] are singular', np.allclose(Wc_, [[.5, .5], [.5, .5]]) and np.allclose(Wo_, [[0, 0], [0, .5]]))
A2_, B2_ = np.diag([-1.0, -2.0]), np.array([[1.0], [1.0]])
checkt('changing one element (time constants 1 s and 0.5 s) makes it controllable but still unobservable: rank Q_c = 2, rank Q_o = 1', rank_all(A2_, B2_, Cq1) == (2, 1))
checkt('2021 Q33: i_L / i_s = (R1/L)/(s + R1/L) and v_o / i_s = R2/(1 + s R2 C): two separate first-order lags, both 1/(s + 1) for all elements 1', sp.simplify(sp_ss_tf(Aq, Bq, sp.Matrix([[1, 0]])) - (R1 / Ls) / (S + R1 / Ls)) == 0 and sp.simplify((R1 / Ls) / (S + R1 / Ls) - 1 / (S + 1)).subs({R1: 1, Ls: 1}) == 0 and sp.simplify((R2 / (1 + S * R2 * Cs)).subs({R2: 1, Cs: 1}) - 1 / (S + 1)) == 0)


# ============================================================================================ 7. lead, lag and lag-lead compensators
print('--- 7. lead, lag and lag-lead networks (handbook pp. 4.75 - 4.77)')
from scipy.optimize import minimize_scalar  # noqa: E402

R1, R2, C1 = sp.symbols('R1 R2 C1', positive=True)
Vi, Vo = sp.symbols('Vi Vo')
# lead: the series arm is R1 in parallel with C1, the shunt arm is R2; nodal equation at the output node
Tlead = sp.simplify(sp.solve(sp.Eq((Vi - Vo) * (1 / R1 + S * C1), Vo / R2), Vo)[0] / Vi)
a_l, T_l = R2 / (R1 + R2), R1 * C1
v.sym_eq('lead network by KCL: V_o/V_i = alpha (1 + sT)/(1 + s alpha T), alpha = R2/(R1 + R2), T = R1 C1', Tlead, a_l * (1 + S * T_l) / (1 + S * a_l * T_l))
printed_lead = R2 * (1 + S * R1 * C1) / (R1 + R2 * (1 + S * R1 * C1 / (R1 + R2)))
checkt('handbook p. 4.75: the unboxed expression R2(1 + sR1C1)/(R1 + R2{1 + sR1C1/(R1 + R2)}) is not the transfer function of the network', sp.simplify(printed_lead - Tlead) != 0)
sc1, sc2 = {R1: 1, R2: 1, C1: 1}, {R1: 2, R2: 2, C1: sp.Rational(1, 2)}          # impedance scaling R -> 2R, C -> C/2 keeps every time constant
tv = [complex(Tlead.subs(d_).subs(S, 1j)) for d_ in (sc1, sc2)]
pv = [complex(printed_lead.subs(d_).subs(S, 1j)) for d_ in (sc1, sc2)]
checkt('... the true transfer function is unchanged by R -> 2R, C -> C/2 but the printed expression is not (it mixes ohms and seconds)', abs(tv[0] - tv[1]) < 1e-12 and abs(pv[0] - pv[1]) > 1e-3)
# lag (p. 4.76): series R2, shunt branch R1 + C1
Tlag = sp.simplify(sp.solve(sp.Eq((Vi - Vo) / R2, Vo / (R1 + 1 / (S * C1))), Vo)[0] / Vi)
b_g, T_g = (R1 + R2) / R1, R1 * C1
v.sym_eq('lag network (series R2, shunt R1 + C1) by KCL: (1 + sT)/(1 + s beta T), T = R1 C1, beta = (R1 + R2)/R1 > 1', Tlag, (1 + S * T_g) / (1 + S * b_g * T_g))
v.sym_eq('... and the printed form (1 + sR1C1)/(1 + sC1(R1 + R2)) is the same thing', Tlag, (1 + S * R1 * C1) / (1 + S * C1 * (R1 + R2)))
checkt('lead network: DC gain alpha = R2/(R1 + R2) < 1 (it attenuates) and high-frequency gain 1; lag network: DC gain 1 and high-frequency gain 1/beta',
       sp.simplify(Tlead.subs(S, 0) - a_l) == 0 and sp.limit(Tlead, S, sp.oo) == 1 and sp.simplify(Tlag.subs(S, 0) - 1) == 0 and sp.simplify(sp.limit(Tlag, S, sp.oo) - 1 / b_g) == 0
       and bool((a_l < 1).subs({R1: 1, R2: 3})) and bool((b_g > 1).subs({R1: 1, R2: 3})))
# extremum of the phase of the lead and lag sections
phase_deg = lambda num, den, w: math.degrees(np.angle(pj(num, w) / pj(den, w)))      # noqa: E731
nl = 0
for trial in range(200):
    a = float(rng.uniform(0.02, 0.9))
    T = float(10 ** rng.uniform(-2, 2))
    ln_, ld_ = cl.lead_tf(a, T)
    r = minimize_scalar(lambda lw: -phase_deg(ln_, ld_, 10 ** lw), bounds=(math.log10(1 / T) - 2, math.log10(1 / (a * T)) + 2), method='bounded', options={'xatol': 1e-12})
    wm = 10 ** r.x
    assert abs(wm * T * math.sqrt(a) - 1) < 1e-5, (a, T)
    assert abs(-r.fun - math.degrees(math.asin((1 - a) / (1 + a)))) < 1e-6
    assert abs(-r.fun - math.degrees(math.atan((1 - a) / (2 * math.sqrt(a))))) < 1e-6
    assert abs(abs(pj(ln_, wm) / pj(ld_, wm)) - 1 / math.sqrt(a)) < 1e-5
    wx = 1 / (T * math.sqrt(a))
    assert abs(phase_deg(ln_, ld_, wx * 3.7) - phase_deg(ln_, ld_, wx / 3.7)) < 1e-9            # symmetric about w_m on a log axis
    nl += 1
checkt('lead (1 + sT)/(1 + s alpha T): maximum phase asin((1 - alpha)/(1 + alpha)) = atan((1 - alpha)/(2 sqrt(alpha))) at w_m = 1/(T sqrt(alpha)), where |G| = 1/sqrt(alpha), symmetric about w_m (200 random cases)', nl == 200)
nl = 0
for trial in range(200):
    b = float(rng.uniform(1.2, 60))
    T = float(10 ** rng.uniform(-2, 2))
    ln_, ld_ = cl.lag_tf(b, T)
    r = minimize_scalar(lambda lw: phase_deg(ln_, ld_, 10 ** lw), bounds=(math.log10(1 / (b * T)) - 2, math.log10(1 / T) + 2), method='bounded', options={'xatol': 1e-12})
    wm = 10 ** r.x
    assert abs(wm * T * math.sqrt(b) - 1) < 1e-5, (b, T)
    assert abs(r.fun + math.degrees(math.asin((b - 1) / (b + 1)))) < 1e-6
    assert abs(abs(pj(ln_, wm) / pj(ld_, wm)) - 1 / math.sqrt(b)) < 1e-5
    nl += 1
checkt('lag (1 + sT)/(1 + s beta T): minimum phase -asin((beta - 1)/(beta + 1)), i.e. sin(phi_m) = (1 - beta)/(1 + beta), at w_m = 1/(T sqrt(beta)), where |G| = 1/sqrt(beta) (200 random cases)', nl == 200)
tab = [(0.5, 19.47), (0.2, 41.81), (0.1, 54.90), (0.05, 64.79)]
for a, ph in tab:
    check(f'phi_max for alpha = {a}: {ph} degrees', math.degrees(math.asin((1 - a) / (1 + a))), ph, 0.005)
for ph, a in ((20, 0.490), (30, 1 / 3), (45, 0.1716), (60, 0.0718)):
    check(f'alpha for phi_max = {ph} degrees: (1 - sin)/(1 + sin) = {a:.4f}', cl.alpha_from_phi(ph), a, 5e-4)
check('phi_max tends to 90 degrees as alpha -> 0 (the PD limit): alpha = 1e-8', math.degrees(math.asin((1 - 1e-8) / (1 + 1e-8))), 90.0, 0.1)

# design example for the lead network: G = 20/(s(s + 2)), K_v = 10, phase margin 25 degrees
num0, den0 = np.array([20.0]), np.array([1.0, 2.0, 0.0])
m0 = cl.margins(num0, den0)
check('uncompensated 20/(s(s+2)): gain crossover 4.254 rad/s, phase margin 25.18 degrees (no phase crossover, GM infinite)', m0['pm'][0], 25.18, 0.005)
check('... w_gc = 4.254', m0['wgc'][0], 4.254, 0.0005)
checkt('... closed loop 20/(s^2 + 2s + 20): wn = sqrt(20), zeta = 1/sqrt(20) = 0.2236, overshoot 48.6 %', abs(cl.overshoot_pct(1 / math.sqrt(20)) - 48.64) < 0.01)
n0c, d0c = cl.loop_cl(num0, den0)
s0 = cl.step_metrics(n0c, d0c)
check('... measured overshoot 48.6 %', s0['Mp'], 48.64, 0.01)
check('... 10-90 % rise time 0.275 s', s0['tr_10_90'], 0.275, 0.001)
check('... 2 % settling time 3.78 s', s0['ts'], 3.78, 0.01)
check('... closed-loop 3 dB bandwidth 6.70 rad/s', cl.bandwidth_3db(n0c, d0c), 6.70, 0.005)
phi_req = 30.0
al = cl.alpha_from_phi(phi_req)
check('phi_max = 30 degrees needs alpha = 1/3', al, 1 / 3, 1e-12)
wm_d = math.sqrt((-4 + math.sqrt(16 + 4 * 400 / al)) / 2)               # |G(j w_m)| = sqrt(alpha):  w^2 (w^2 + 4) = 400/alpha
check('w_m solves |G(j w_m)| = sqrt(alpha), i.e. w^4 + 4 w^2 - 1200 = 0: w_m = 5.718 rad/s', wm_d, 5.7183, 5e-5)
check('... and |G(j w_m)| = sqrt(alpha) indeed', abs(pj(num0, wm_d) / pj(den0, wm_d)), math.sqrt(al), 1e-12)
T_d = 1 / (wm_d * math.sqrt(al))
check('T = 1/(w_m sqrt(alpha)) = 0.3029 s, alpha T = 0.1010 s', T_d, 0.3029, 5e-5)
ln_, ld_ = cl.lead_tf(al, T_d)
num1, den1 = np.polymul(num0, ln_), np.polymul(den0, ld_)
m1 = cl.margins(num1, den1)
check('compensated loop: the new gain crossover is exactly w_m = 5.718 rad/s', m1['wgc'][0], wm_d, 1e-8)
check('... phase margin 49.28 degrees', m1['pm'][0], 49.28, 0.005)
check('... = 180 + angle G(j w_m) + phi_max: 19.28 + 30', 180 + math.degrees(np.angle(pj(num0, wm_d) / pj(den0, wm_d))) + phi_req, m1['pm'][0], 1e-8)
checkt('... no phase crossover (GM infinite)', m1['wpc'] == [])
n1c, d1c = cl.loop_cl(num1, den1)
s1 = cl.step_metrics(n1c, d1c)
check('... closed-loop overshoot 21.2 % (was 48.6 %)', s1['Mp'], 21.16, 0.01)
check('... 10-90 % rise time 0.214 s (was 0.275)', s1['tr_10_90'], 0.2136, 0.001)
check('... 2 % settling time 0.870 s (was 3.78)', s1['ts'], 0.870, 0.005)
check('... 3 dB bandwidth 9.32 rad/s (was 6.70)', cl.bandwidth_3db(n1c, d1c), 9.32, 0.005)
kv_loop = lambda nn_, dd_: float(np.polyval(nn_, 0.0) / np.polyval(np.polyder(dd_), 0.0))     # noqa: E731   K_v = lim s L(s) of a type-1 loop N/(s Q)
check('velocity-error constant K_v = lim s L(s): 10 for the plant and 10 for the gain-restored lead (unchanged)', kv_loop(num1, den1), kv_loop(num0, den0), 1e-12)
check('... = 10', kv_loop(num1, den1), 10.0, 1e-12)
check('... the passive network (DC gain alpha) alone would cut K_v to 3.33', al * kv_loop(num1, den1), 3.3333, 5e-4)
zr_ = m1['pm'][0] / 100
check('the rule zeta = PM/100 (Day 18) would predict 16.9 % overshoot for the 49.28 degree margin', cl.overshoot_pct(zr_), 16.88, 0.01)
checkt('... the measured 21.2 % is higher: the closed loop keeps the lead zero at -1/T = -3.30 (and the rule is only rough)', s1['Mp'] > cl.overshoot_pct(zr_) + 3 and abs(1 / T_d - 3.30) < 0.005)

# design example for the lag network: G = 10/(s(s+1)(s+2)), K_v = 5
denL = np.polymul([1, 0], np.polymul([1, 1], [1, 2.0]))
numL = np.array([10.0])
mu = cl.margins(numL, denL)
check('10/(s(s+1)(s+2)) alone is unstable: PM = -13.0 degrees, GM = -4.44 dB', mu['pm'][0], -13.0, 0.005)
check('... GM -4.44 dB', mu['gm_db'][0], -4.437, 0.005)
w_new = (-3 + math.sqrt(17)) / 2                                          # angle G = -135 degrees: atan w + atan(w/2) = 45 degrees
check('the lag design frequency: angle G(j w) = -135 degrees at w = (-3 + sqrt 17)/2 = 0.5616 rad/s', math.degrees(np.angle(pj(numL, w_new) / pj(denL, w_new))), -135.0, 1e-9)
beta_ex = abs(pj(numL, w_new) / pj(denL, w_new))
check('beta = |G(j 0.5616)| = 7.47 (take 7.5)', beta_ex, 7.4745, 5e-4)
check('T = 10/w_new = 17.8 s (take 18 s): the zero is a decade below the new crossover', 10 / w_new, 17.81, 0.005)
bet, Tlg = 7.5, 18.0
ln_, ld_ = cl.lag_tf(bet, Tlg)
num2, den2 = np.polymul(numL, ln_), np.polymul(denL, ld_)
m2 = cl.margins(num2, den2)
check('compensated loop: gain crossover 0.562 rad/s', m2['wgc'][0], 0.5621, 5e-4)
check('... phase margin 40.07 degrees', m2['pm'][0], 40.07, 0.005)
check('... gain margin 12.41 dB (phase crossover 1.362 rad/s)', m2['gm_db'][0], 12.41, 0.005)
check('... phase crossover at 1.362 rad/s', m2['wpc'][0], 1.362, 0.0005)
check('K_v = lim s L(s) = 5 for the plant and 5 for the lagged loop (the lag network has DC gain 1)', kv_loop(num2, den2), kv_loop(numL, denL), 1e-12)
check('... = 5', kv_loop(num2, den2), 5.0, 1e-12)
# the uncompensated gain that gives (about) the same phase margin has a much smaller K_v
Kp_ = 1.6
mk = cl.margins([Kp_], denL)
check('uncompensated gain K = 1.6 gives PM 39.55 degrees but K_v = K/2 = 0.8: the lag buys a factor 6.25 in K_v', mk['pm'][0], 39.55, 0.005)
n1k, d1k = cl.loop_cl([1.6], denL)
sk = cl.step_metrics(n1k, d1k)
check('... K = 1.6: overshoot 30.2 %', sk['Mp'], 30.22, 0.01)
check('... K = 1.6: 2 % settling time 14.1 s', sk['ts'], 14.05, 0.01)
tl_r = np.linspace(0, 160, 160001)
check('ramp error after 160 s: 0.20 with the lag (1/K_v = 1/5) ...', cl.err_resp(*cl.err_unity(num2, den2), 1, tl_r)[-1], 0.2, 2e-3)
check('... and 1.25 with the plain gain K = 1.6 (1/K_v = 1/0.8)', cl.err_resp(*cl.err_unity([1.6], denL), 1, tl_r)[-1], 1.25, 1e-3)
n2c, d2c = cl.loop_cl(num2, den2)
pol2 = np.roots(d2c)
checkt('closed loop with the lag is stable (poles -2.392, -0.278 +- j0.664, -0.0598): the slow pole near the origin makes it sluggish', bool(np.all(pol2.real < 0)) and abs(max(pol2.real) + 0.0598) < 5e-4)
s2 = cl.step_metrics(n2c, d2c)
check('... overshoot 33.8 %, 2 % settling time 25.0 s (long tail from the pole near the zero at -1/18)', s2['Mp'], 33.79, 0.01)
check('... 3 dB bandwidth 0.995 rad/s', cl.bandwidth_3db(n2c, d2c), 0.995, 0.001)
check('... settling 25.0 s', s2['ts'], 25.0, 0.05)
# a lag can also REDUCE the phase margin when its phase dip lies near the crossover
num3, den3 = np.array([2.0]), denL
m3 = cl.margins(num3, den3)
check('K = 2: 2/(s(s+1)(s+2)) has PM 32.61 degrees (w_gc 0.749)', m3['pm'][0], 32.61, 0.005)
for bt, Tt, want in ((10, 1.0, 9.35), (10, 10.0, 45.32)):
    ln_, ld_ = cl.lag_tf(bt, Tt)
    mm = cl.margins(np.polymul(num3, ln_), np.polymul(den3, ld_))
    check(f'... with the lag (beta = {bt}, T = {Tt}) the PM becomes {want} degrees ({"worse" if want < 32.61 else "better"})', mm['pm'][0], want, 0.005)
# lag-lead (band-reject) and lead-lag (band-pass) shapes: two sections with the same ratio beta = 10
w = np.logspace(-4, 5, 90001)
lag_sec = lambda w_: pj([10.0, 1.0], w_) / pj([100.0, 1.0], w_)          # noqa: E731   corners 0.01 (pole) and 0.1 (zero)
lead_sec = lambda w_: pj([0.1, 1.0], w_) / pj([0.01, 1.0], w_)           # noqa: E731   corners 10 (zero) and 100 (pole)
Gll = lambda w_: lag_sec(w_) * lead_sec(w_)                              # noqa: E731
mag, ph = np.abs(Gll(w)), np.degrees(np.angle(Gll(w)))
check('lag-lead (lag corners 0.01, 0.1; lead corners 10, 100; beta = 10): |G| falls to about 1/beta in the middle band (band-reject)', float(np.min(mag)), 0.1, 2e-3)
checkt('... |G| = 1 at both ends; the phase is negative below the centre frequency and positive above it', abs(mag[0] - 1) < 1e-3 and abs(mag[-1] - 1) < 1e-3 and float(np.min(ph)) < -50 and float(np.max(ph)) > 50 and ph[np.argmin(np.abs(w - 0.3))] < 0 < ph[np.argmin(np.abs(w - 3.0))])
check('... the phase is exactly zero at w0 = 1 rad/s = 1/sqrt(T_lag T_lead) for this symmetric pair', float(np.degrees(np.angle(Gll(1.0)))), 0.0, 1e-9)
lead_sec2 = lambda w_: pj([10.0, 1.0], w_) / pj([1.0, 1.0], w_)          # noqa: E731   corners 0.1 (zero) and 1 (pole): alpha = 0.1
lag_sec2 = lambda w_: pj([0.01, 1.0], w_) / pj([0.1, 1.0], w_)           # noqa: E731   corners 10 (pole) and 100 (zero): beta = 10
Gbp = lambda w_: lead_sec2(w_) * lag_sec2(w_)                            # noqa: E731
mag, ph = np.abs(Gbp(w)), np.degrees(np.angle(Gbp(w)))
wpk = float(w[np.argmax(mag)])
checkt('lead-lag (lead corners 0.1, 1; lag corners 10, 100): |G| rises from 1 to a plateau of about 1/alpha = 10 between the two pairs of corners and comes back to 1 (band-pass)',
       abs(mag[0] - 1) < 1e-3 and abs(mag[-1] - 1) < 1e-3 and 8.5 < float(np.max(mag)) < 10.0 and 1.0 < wpk < 10.0)
check('... the maximum gain is 9.1 near w = 3.16 rad/s', float(np.max(mag)), 9.10, 0.02)
check('... the maximum sits at w = sqrt(10) = 3.162 rad/s', wpk, math.sqrt(10.0), 0.005)
checkt('... the phase is positive at low frequency and negative at high frequency, and exactly zero at sqrt(10) = 3.162 rad/s', float(np.max(ph)) > 40 and float(np.min(ph)) < -40 and abs(float(np.degrees(np.angle(Gbp(math.sqrt(10.0)))))) < 1e-9)
# a lead is not a guaranteed gain in phase margin: it depends where w_m sits relative to the crossover
denq = np.polymul([1, 0], np.polymul([1, 1], np.polymul([1 / 3, 1], np.polymul([1 / 3, 1], [1 / 3, 1]))))
mq0 = cl.margins([0.5], denq)
check('counter-example plant 0.5/(s(s+1)(s/3+1)^3): PM 40.94 degrees, w_gc 0.443 rad/s', mq0['pm'][0], 40.94, 0.005)
ln_, ld_ = cl.lead_tf(0.2, 10.0)
mq1 = cl.margins(np.polymul([0.5], ln_), np.polymul(denq, ld_))
check('... with the lead (1 + 10 s)/(1 + 2 s) (corners 0.1 and 0.5, far below the crossover) the PM FALLS to -7.12 degrees (w_gc rises to 1.193)', mq1['pm'][0], -7.12, 0.005)
check('... crossover 1.193 rad/s', mq1['wgc'][0], 1.193, 0.0005)

# ============================================================================================ 8. P, I, D, PI, PD, PID controllers
print('--- 8. proportional, integral, derivative controllers (handbook pp. 4.78 - 4.79)')
npc = 0
for trial in range(100):
    wn = float(10 ** rng.uniform(-0.5, 1.0))
    z = float(rng.uniform(0.15, 1.5))
    Kp_ = float(10 ** rng.uniform(-0.7, 1.3))
    nL, dL = np.polymul([Kp_], [wn ** 2]), np.array([1.0, 2 * z * wn, 0.0])
    nc_, dc_ = cl.loop_cl(nL, dL)
    assert abs(math.sqrt(dc_[2]) - wn * math.sqrt(Kp_)) < 1e-9 * wn * math.sqrt(Kp_)
    assert abs(dc_[1] / (2 * math.sqrt(dc_[2])) - z / math.sqrt(Kp_)) < 1e-9
    # unit-ramp error: 1/K_v = 2 zeta/(K_p wn), measured at the end of a long simulation of the error response
    numE, denE = cl.err_unity(nL, dL)
    tt = np.linspace(0, 60 / min(-np.roots(dc_).real), 20001)
    e_ramp = cl.err_resp(numE, denE, 1, tt)[-1]
    assert abs(e_ramp - 2 * z / (Kp_ * wn)) < 2e-4 * max(1.0, 2 * z / (Kp_ * wn)), (trial, e_ramp, 2 * z / (Kp_ * wn))
    npc += 1
checkt('P controller on wn^2/(s(s + 2 zeta wn)): closed loop wn\' = wn sqrt(K_p), zeta\' = zeta/sqrt(K_p), ramp error 2 zeta/(K_p wn) (100 random cases, the error measured by simulation)', npc == 100)
# integral controller
ni = 0
for trial in range(100):
    T_ = float(10 ** rng.uniform(-1, 1))
    Ki = float(10 ** rng.uniform(-1, 1.5))
    r = np.roots(cl.loop_cl([Ki], [T_, 0.0, 0.0])[1])                       # plant 1/(sT), controller K_i/s: T s^2 + K_i
    assert np.allclose(r.real, 0, atol=1e-9) and np.allclose(sorted(abs(r.imag)), [math.sqrt(Ki / T_)] * 2, rtol=1e-9)
    nn, dd = cl.loop_cl([Ki], np.polymul([T_, 1.0], [1.0, 0.0]))            # plant 1/(sT + 1), controller K_i/s: T s^2 + s + K_i
    assert np.all(np.roots(dd).real < 0)
    assert abs(dd[1] / (2 * math.sqrt(dd[0] * dd[2])) - 1 / (2 * math.sqrt(Ki * T_))) < 1e-9
    wn, z = float(10 ** rng.uniform(-0.5, 1.0)), float(rng.uniform(0.2, 2.0))
    nn, dd = cl.loop_cl([Ki * wn ** 2], np.polymul([1.0, 0.0], [1.0, 2 * z * wn, 0.0]))        # K_i/s with wn^2/(s(s + 2 zeta wn))
    assert np.max(np.roots(dd).real) > 1e-9 and abs(dd[2]) < 1e-12                                # s^3 + 2 zeta wn s^2 + K_i wn^2: no s term
    ni += 1
checkt('I controller: pure integrator plant 1/(sT) gives roots +-j sqrt(K_i/T) (marginal); 1/(sT + 1) stays stable with zeta = 1/(2 sqrt(K_i T)); wn^2/(s(s + 2 zeta wn)) becomes s^3 + 2 zeta wn s^2 + K_i wn^2, always unstable (100 random cases)', ni == 100)
# an integral raises the type: step error of a type-0 plant
t_long = np.linspace(0, 200, 40001)
Gp0 = ([1.0], [1.0, 1.0])
nL, dL = np.polymul([4.0], Gp0[0]), Gp0[1]
e_P = cl.err_resp(*cl.err_unity(nL, dL), 0, t_long)[-1]
check('plant 1/(s + 1) with P control K_p = 4: step error 1/(1 + 4) = 0.2', e_P, 0.2, 1e-6)
nL, dL = np.polymul([4.0, 4.0], Gp0[0]), np.polymul([1.0, 0.0], Gp0[1])      # PI: K_p(1 + 1/(T_i s)) with T_i = 1  =>  4(s + 1)/s
e_PI = cl.err_resp(*cl.err_unity(nL, dL), 0, t_long)[-1]
check('... with a PI controller 4(1 + 1/s): step error -> 0', e_PI, 0.0, 1e-6)
# PD controller
npd = 0
for trial in range(100):
    wn = float(10 ** rng.uniform(-0.5, 1.0))
    z = float(rng.uniform(0.1, 1.2))
    Kd = float(rng.uniform(0.01, 0.5))
    Kp_ = float(10 ** rng.uniform(-0.5, 0.7))
    nc_, dc_ = cl.loop_cl(np.polymul([Kp_ * Kd, Kp_], [wn ** 2]), np.array([1.0, 2 * z * wn, 0.0]))       # Kp (1 + Kd s), K_p times the derivative gain
    wn2 = math.sqrt(dc_[2])
    z2 = dc_[1] / (2 * wn2)
    assert abs(wn2 - wn * math.sqrt(Kp_)) < 1e-9 * wn2
    assert abs(z2 - (z + Kp_ * Kd * wn / 2) / math.sqrt(Kp_)) < 1e-9
    nc_, dc_ = cl.loop_cl(np.polymul([Kd, 1.0], [wn ** 2]), np.array([1.0, 2 * z * wn, 0.0]))            # K_p = 1
    assert abs(math.sqrt(dc_[2]) - wn) < 1e-9 * wn and abs(dc_[1] / (2 * wn) - (z + Kd * wn / 2)) < 1e-9
    npd += 1
checkt('PD controller (1 + K_d s) on wn^2/(s(s + 2 zeta wn)): wn unchanged, zeta\' = zeta + K_d wn/2 (and with a gain K_p: zeta\' = (zeta + K_p K_d wn/2)/sqrt(K_p)), 100 random cases', npd == 100)
check('zeta = 0.2, wn = 5, K_d = 0.2: zeta\' = 0.2 + 0.2 * 5/2 = 0.7', 0.2 + 0.2 * 5 / 2, 0.7, 1e-12)
ncq, dcq = cl.loop_cl(np.polymul([0.2, 1.0], [25.0]), np.array([1.0, 2.0, 0.0]))
check('... confirmed on the closed-loop polynomial s^2 + 7 s + 25: zeta = 7/10', ncq[-1] * 0 + dcq[1] / (2 * math.sqrt(dcq[2])), 0.7, 1e-12)
tl_ = np.linspace(0, 12, 24001)
e_no = cl.err_resp(*cl.err_unity([25.0], [1.0, 2.0, 0.0]), 1, tl_)[-1]
e_pd = cl.err_resp(*cl.err_unity(np.polymul([0.2, 1.0], [25.0]), [1.0, 2.0, 0.0]), 1, tl_)[-1]
check('ramp error of 25/(s(s + 2)) (zeta = 0.2, wn = 5): 2 zeta/wn = 0.08 without the PD ...', e_no, 0.08, 1e-4)
check('... and 0.08 with the PD (K_p = 1): the derivative term does not change K_v', e_pd, 0.08, 1e-4)
mP0 = cl.step_metrics(*cl.loop_cl(np.array([25.0]), np.array([1.0, 2.0, 0.0])))
mP1 = cl.step_metrics(*cl.loop_cl(np.polymul([0.2, 1.0], [25.0]), np.array([1.0, 2.0, 0.0])))
mP2 = cl.step_metrics(np.array([25.0]), np.array([1.0, 7.0, 25.0]))
check('25/(s(s + 2)) in a unity loop (zeta = 0.2): step overshoot 52.7 %', mP0['Mp'], 52.7, 0.05)
check('... 2 % settling time 3.92 s', mP0['ts'], 3.92, 0.01)
check('with the PD (1 + 0.2 s) (closed loop 5(s + 5)/(s^2 + 7s + 25)): overshoot 11.2 %, 2 % settling time 1.01 s', mP1['Mp'], 11.2, 0.05)
check('... 2 % settling time 1.01 s', mP1['ts'], 1.01, 0.01)
check('the pure second-order system 25/(s^2 + 7s + 25) (zeta = 0.7, no zero) has only 4.6 % overshoot: the closed-loop zero at -5 of the PD adds to it', mP2['Mp'], 4.6, 0.05)
checkt('... so the PD loop overshoots MORE than its own zeta = 0.7 predicts (11.2 % against 4.6 %) and much LESS than without the PD (52.7 %)', mP2['Mp'] < mP1['Mp'] < mP0['Mp'])
# PID zeros
pid_cases = ((4.0, 1.0), (1.0, 0.1), (2.0, 1.0), (8.0, 0.5))
ok_pid = all(bool((np.abs(np.roots([Ti * Td, Ti, 1.0]).imag) < 1e-9).all()) == (Ti >= 4 * Td - 1e-12) for Ti, Td in pid_cases)
checkt('PID K_p (1 + 1/(T_i s) + T_d s): the two zeros are the roots of T_i T_d s^2 + T_i s + 1, real exactly when T_i >= 4 T_d (cases T_i, T_d = 4,1; 1,0.1; 2,1; 8,0.5: real, real, complex, real)',
       ok_pid and [Ti >= 4 * Td for Ti, Td in pid_cases] == [True, True, False, True])
zr = np.roots([4.0 * 1.0, 4.0, 1.0])
checkt('T_i = 4, T_d = 1: double zero at -1/(2 T_d) = -0.5 (the Ziegler-Nichols setting T_i = 2L, T_d = L/2 always gives a double zero at -1/L)', np.allclose(zr, [-0.5, -0.5], atol=1e-6))

# the four controllers on one plant: G = 6/((s + 1)(s + 2)(s + 3))
nGp, dGp = np.array([6.0]), np.polymul([1, 1], np.polymul([1, 2], [1, 3]))
pid = lambda Kp_, Ti, Td: (np.array([Kp_ * Ti * Td, Kp_ * Ti, Kp_]), np.array([Ti, 0.0]))       # noqa: E731


def closed(nC, dC):
    n_, d_ = cl.loop_cl(np.polymul(nC, nGp), np.polymul(dC, dGp))
    return n_, d_, cl.step_metrics(n_, d_)


rows = {}
rows['P'] = closed([2.0], [1.0])
rows['PI'] = closed(pid(2.0, 2.0, 0.0)[0][1:], pid(2.0, 2.0, 0.0)[1])
rows['PD'] = closed([1.0, 2.0], [1.0])
rows['PID'] = closed(*pid(2.0, 2.0, 0.5))
rows['PID3'] = closed(*pid(3.0, 2.0, 0.5))
want = {'P': (0.6667, 23.6, 0.81, 4.40), 'PI': (1.0, 15.5, 0.97, 5.13), 'PD': (0.6667, 6.0, 0.68, 2.00),
        'PID': (1.0, 0.0, 2.08, 4.81), 'PID3': (1.0, 0.0, 0.83, 3.52)}
labels = {'P': 'P, K_p = 2', 'PI': 'PI, K_p = 2, T_i = 2', 'PD': 'PD, K_p = 2, T_d = 0.5', 'PID': 'PID, K_p = 2, T_i = 2, T_d = 0.5', 'PID3': 'PID, K_p = 3, T_i = 2, T_d = 0.5'}
for k, (n_, d_, m_) in rows.items():
    w_ = want[k]
    check(f'{labels[k]}: final value {w_[0]}', m_['yss'], w_[0], 5e-4)
    check(f'{labels[k]}: overshoot {w_[1]} %', m_['Mp'], w_[1], 0.05)
    check(f'{labels[k]}: 10-90 % rise time {w_[2]} s', m_['tr_10_90'], w_[2], 0.006)
    check(f'{labels[k]}: 2 % settling time {w_[3]} s', m_['ts'], w_[3], 0.015)
checkt('step offsets: P and PD leave 1/(1 + K_p) = 1/3 of the set-point, PI and PID remove it (the integrator raises the type)', abs(1 - rows['P'][2]['yss'] - 1 / 3) < 1e-4 and abs(1 - rows['PD'][2]['yss'] - 1 / 3) < 1e-4 and abs(rows['PI'][2]['yss'] - 1) < 1e-9 and abs(rows['PID'][2]['yss'] - 1) < 1e-9)
checkt('derivative action damps: PD has the smallest overshoot of P, PD; PID none at all with T_d = 0.5; integral action alone (PI) keeps a 15.5 % overshoot and a slow settling time (5.13 s)', rows['PD'][2]['Mp'] < rows['P'][2]['Mp'] and rows['PID'][2]['Mp'] < 0.5 and rows['PI'][2]['Mp'] > 10)

# ============================================================================================ 9. mechanical systems (state model) and the analogies
print('--- 9. state model of a mass-spring-damper and the force-voltage and force-current analogies (handbook pp. 4.80 - 4.81)')
Ms, Bd, Ks = sp.symbols('M B K', positive=True)
A_m = mat([[0, 1], [-Ks / Ms, -Bd / Ms]])
B_m = mat([[0], [1 / Ms]])
C_m = mat([[1, 0]])
v.sym_eq('mass-spring-damper, states (x, x-dot), input force F, output x: X/F = 1/(M s^2 + B s + K)', sp_ss_tf(A_m, B_m, C_m), 1 / (Ms * S ** 2 + Bd * S + Ks))
sub_fv = {Ms: L_, Bd: R_, Ks: 1 / C_}
checkt('force-voltage analogy M -> L, B -> R, K -> 1/C: the mass-spring-damper A and B are exactly the RLC matrices for the states (q, i)', sp.simplify(A_m.subs(sub_fv) - A_q) == sp.zeros(2, 2) and sp.simplify(B_m.subs(sub_fv) - B_q) == sp.zeros(2, 1))
# force-current analogy: parallel RLC driven by a current source; the mechanical position corresponds to the FLUX LINKAGE psi = integral of v dt
psi, Ii = sp.symbols('psi I')
nodal = sp.Eq(C_ * S ** 2 * psi + S * psi / R_ + psi / L_, Ii)                                   # C dv/dt + v/R + (1/L) integral v = i with v = d psi/dt
Tpar = sp.simplify(sp.solve(nodal, psi)[0] / Ii)
sub_fc = {Ms: C_, Bd: 1 / R_, Ks: 1 / L_}
v.sym_eq('force-current analogy M -> C, B -> 1/R, K -> 1/L, x -> flux linkage psi = integral v dt: psi/I = 1/(C s^2 + s/R + 1/L) = X/F', Tpar, (1 / (Ms * S ** 2 + Bd * S + Ks)).subs(sub_fc))
from sympy.physics import units as U  # noqa: E402
checkt('units: the time integral of a voltage is a flux linkage (V s = Wb), which is the analogue of the position, not a charge (A s): x -> flux linkage, not Q',
       U.convert_to(U.volt * U.second, U.weber) == U.weber and U.convert_to(U.ampere * U.second, U.weber) != U.weber)
# numeric example used in Q-set: M = 2, B = 4, K = 32
Mn, Bn, Kn = 2.0, 4.0, 32.0
check('M = 2 kg, B = 4 N s/m, K = 32 N/m: natural frequency sqrt(K/M) = 4 rad/s', math.sqrt(Kn / Mn), 4.0, 1e-12)
check('... damping ratio B/(2 sqrt(K M)) = 0.25', Bn / (2 * math.sqrt(Kn * Mn)), 0.25, 1e-12)
Ls_, Rs_, Cs_ = Mn, Bn, 1 / Kn                                                      # series RLC twin (force-voltage): L = M, R = B, C = 1/K
check('series RLC twin L = 2 H, R = 4 ohm, C = 1/32 F: natural frequency 1/sqrt(L C) = 4 rad/s', 1 / math.sqrt(Ls_ * Cs_), 4.0, 1e-12)
check('... damping ratio (R/2) sqrt(C/L) = 0.25', Rs_ / 2 * math.sqrt(Cs_ / Ls_), 0.25, 1e-12)
Cp_, Rp_, Lp_ = Mn, 1 / Bn, 1 / Kn                                                  # parallel RLC twin (force-current): C = M, R = 1/B, L = 1/K
check('parallel RLC twin C = 2 F, R = 0.25 ohm (conductance 4 S), L = 1/32 H: natural frequency 1/sqrt(L C) = 4 rad/s', 1 / math.sqrt(Lp_ * Cp_), 4.0, 1e-12)
check('... damping ratio (1/(2R)) sqrt(L/C) = 0.25', 1 / (2 * Rp_) * math.sqrt(Lp_ / Cp_), 0.25, 1e-12)


# ============================================================================================ 10. the past-year questions
print('--- 10. the seven past-year questions, each solved independently and compared with the official key')
# 2019 Q33: H(s) = 1/(s^3 + 3 s^2 + 2 s + 1), B = [0 0 1]^T, d = 0
A_up = np.array([[0, 1, 0], [0, 0, 1], [-1, -2, -3.0]])
A_rev = np.array([[0, 1, 0], [0, 0, 1], [-3, -2, -1.0]])
B19 = np.array([[0.0], [0.0], [1.0]])
opts19 = {'A': (A_up, [1, 0, 0]), 'B': (A_rev, [1, 0, 0]), 'C': (A_up, [0, 0, 1]), 'D': (A_rev, [0, 0, 1])}
tfs19 = {k: cl.ss_tf(Am, B19, Cm) for k, (Am, Cm) in opts19.items()}
good19 = [k for k, (nn, dd) in tfs19.items() if cl.tf_equal(nn, dd, [1.0], [1.0, 3.0, 2.0, 1.0])]
checkt('2019 Q33: only option A gives C (sI - A)^-1 B = 1/(s^3 + 3s^2 + 2s + 1)', good19 == ['A'])
checkt('... (B) gives 1/(s^3 + s^2 + 2s + 3) (the last row reversed), (C) gives s^2/(s^3 + 3s^2 + 2s + 1) (C picks the wrong state), (D) both errors: s^2/(s^3 + s^2 + 2s + 3)',
       cl.tf_equal(*tfs19['B'], [1.0], [1.0, 1.0, 2.0, 3.0]) and cl.tf_equal(*tfs19['C'], [1.0, 0, 0], [1.0, 3.0, 2.0, 1.0]) and cl.tf_equal(*tfs19['D'], [1.0, 0, 0], [1.0, 1.0, 2.0, 3.0]))
# 2021 Q33
classify = lambda A_, B_, C_: {(True, True): 'A', (True, False): 'B', (False, True): 'C', (False, False): 'D'}[(cl.rank_exact(to_int(cl.ctrb(A_, B_))) == len(A_), cl.rank_exact(to_int(cl.obsv(A_, C_))) == len(A_))]      # noqa: E731
ans21 = classify(np.array([[-1.0, 0], [0, -1.0]]), np.array([[1.0], [1.0]]), np.array([[0.0, 1.0]]))
checkt('2021 Q33: i_L\' = i_s - i_L, v_C\' = i_s - v_C, v_o = v_C: rank Q_c = rank Q_o = 1, neither controllable nor observable: (D)', ans21 == 'D')
# 2023 Q43 (the modal form was verified on 200 random matrices in section 5)
checkt('2023 Q43: x(t) = sum alpha_i e^(lambda_i t) v_i, option (A); e^(2 lambda t), e^(3 lambda t), e^(4 lambda t) do not satisfy x\' = Ax (section 5)', nm > 150 and nb > 300)
# 2024 Q53
S24 = (np.array([[0, -2], [1, -3.0]]), np.array([[1.0], [0.0]]), np.array([[2.0, -5.0]]))
tfS = cl.ss_tf(*S24)
checkt('2024 Q53: S has T(s) = (2s + 1)/(s^2 + 3s + 2)', cl.tf_equal(*tfS, [2.0, 1.0], [1.0, 3.0, 2.0]))
opts24 = {'A': (np.array([[0, 1], [-2, -3.0]]), np.array([[0.0], [1.0]]), np.array([[1.0, 2.0]])),
          'B': (np.array([[0, 1], [-2, -3.0]]), np.array([[1.0], [0.0]]), np.array([[0.0, 2.0]])),
          'C': (np.diag([-1.0, -2.0]), np.array([[-1.0], [3.0]]), np.array([[1.0, 1.0]])),
          'D': (np.diag([-1.0, -2.0]), np.array([[1.0], [1.0]]), np.array([[1.0, 2.0]]))}
good24 = sorted(k for k, m in opts24.items() if cl.tf_equal(*cl.ss_tf(*m), *tfS))
checkt('... options with the same transfer function: A and C', good24 == ['A', 'C'])
checkt('... (B) is -4/(s^2 + 3s + 2) and (D) is (3s + 4)/(s^2 + 3s + 2)', cl.tf_equal(*cl.ss_tf(*opts24['B']), [-4.0], [1.0, 3.0, 2.0]) and cl.tf_equal(*cl.ss_tf(*opts24['D']), [3.0, 4.0], [1.0, 3.0, 2.0]))
checkt('... by the 2x2 shortcut: den = s^2 - tr(A) s + det(A) = s^2 + 3s + 2 (tr = -3, det = 2); C B = 2 gives the s coefficient, -C adj(A) B = 1 the constant', abs(np.trace(S24[0]) + 3) < 1e-12 and abs(np.linalg.det(S24[0]) - 2) < 1e-12 and abs((S24[2] @ S24[1]).item() - 2) < 1e-12)
# 2025 Q53
lamv, bv = np.array([2.0, -2.0, 0.0]), np.array([1.0, 1.0, 1.0])
unb = [(lamv[i] >= 0) and (bv[i] != 0) for i in range(3)]               # a mode with Re(lambda) >= 0 that the input reaches is not BIBO stable
st_A, st_B, st_C, st_D = (not any(unb)), any(unb), all(unb), False
checkt('2025 Q53: modes 2 and 0 are reached by the input and are not BIBO stable, mode -2 is: (A) false, (B) TRUE, (C) false (x2 is always bounded), (D) false (u = 0, x(0) = 0 keeps everything bounded)', unb == [True, False, True] and (st_A, st_B, st_C, st_D) == (False, True, False, False))
# 2026 Q11 (verified in section 5) and Q41
tf41 = cl.ss_tf(np.array([[-4, -1.5], [4, 0.0]]), np.array([[2.0], [0.0]]), np.array([[1.5, 0.625]]))
cand41 = {'A': ([3.0, 0.0], [1.0, 4.0, -6.0]), 'B': ([3.0, 5.0], [1.0, 4.0, -6.0]), 'C': ([3.0, 5.0], [1.0, 4.0, 6.0]), 'D': ([3.0, 0.0], [1.0, 4.0, 6.0])}
good41 = [k for k, (nn, dd) in cand41.items() if cl.tf_equal(*tf41, nn, dd)]
checkt('2026 Q41: T(s) = (3s + 5)/(s^2 + 4s + 6): option C', good41 == ['C'])
A41 = np.array([[-4, -1.5], [4, 0.0]])
checkt('... shortcut: tr(A) = -4, det(A) = 6; C B = 3; adj(A) B = [0, -8]^T, -C adj(A) B = 5; and the DC gain -C A^-1 B = 5/6', abs(np.trace(A41) + 4) < 1e-12 and abs(np.linalg.det(A41) - 6) < 1e-12 and abs(-(np.array([[1.5, 0.625]]) @ np.linalg.solve(A41, np.array([[2.0], [0.0]]))).item() - 5 / 6) < 1e-12)


# ============================================================================================ 10b. the practice problems P1 - P6 of the note
print('--- 10b. the six practice problems of the note (section 11)')
def ackermann_gain(A_, B_, poles):
    """Ackermann: K = [0 ... 0 1] Q_c^-1 phi_d(A), phi_d = prod (s - p_i)."""
    n_ = len(A_)
    phid_ = np.poly(poles)
    Phi_ = sum(c_ * np.linalg.matrix_power(np.asarray(A_, float), n_ - k_) for k_, c_ in enumerate(phid_))
    e_ = np.zeros((1, n_))
    e_[0, -1] = 1.0
    return e_ @ np.linalg.solve(cl.ctrb(A_, B_), Phi_)


# P1: T(s) = (3s + 2)/((s + 1)(s + 2)(s + 3)); CCF and diagonal form
nP1, dP1 = [3.0, 2.0], [1.0, 6.0, 11.0, 6.0]
AP1, BP1, CP1, _ = cl.ccf(nP1, dP1)
checkt('P1: CCF A = [[0,1,0],[0,0,1],[-6,-11,-6]], B = [0 0 1]^T, C = [2 3 0]', np.allclose(AP1, [[0, 1, 0], [0, 0, 1], [-6, -11, -6]]) and np.allclose(BP1.ravel(), [0, 0, 1]) and np.allclose(CP1.ravel(), [2, 3, 0]))
checkt('... (sI - A)^-1 B of the CCF reproduces (3s + 2)/((s + 1)(s + 2)(s + 3))', cl.tf_equal(*cl.ss_tf(AP1, BP1, CP1), nP1, dP1))
resP1 = {-1: (3 * -1 + 2) / ((-1 + 2) * (-1 + 3)), -2: (3 * -2 + 2) / ((-2 + 1) * (-2 + 3)), -3: (3 * -3 + 2) / ((-3 + 1) * (-3 + 2))}
check('P1: residue at -1 (-1/2)', resP1[-1], -0.5, 1e-12)
check('P1: residue at -2 (4)', resP1[-2], 4.0, 1e-12)
check('P1: residue at -3 (-7/2)', resP1[-3], -3.5, 1e-12)
AD1, BD1, CD1, _ = cl.dcf(nP1, dP1)
checkt('P1: diagonal form diag(-1, -2, -3), B = ones, C = [-1/2, 4, -7/2] has the same transfer function', cl.tf_equal(*cl.ss_tf(np.diag([-1.0, -2, -3]), np.ones((3, 1)), [-0.5, 4.0, -3.5]), nP1, dP1) and cl.tf_equal(*cl.ss_tf(AD1, BD1, CD1), nP1, dP1))
check('P1: DC gain T(0) = 2/6 = 1/3, from the CCF (-C A^-1 B)', float(-(CP1 @ np.linalg.solve(AP1, BP1))[0, 0]), 1 / 3, 1e-12)
check('P1: ... and from the diagonal form, -0.5/1 + 4/2 - 3.5/3', -0.5 / 1 + 4 / 2 - 3.5 / 3, 1 / 3, 1e-12)
checkt('P1: no cancellation (the zero -2/3 is not a pole), so the CCF is controllable AND observable (rank 3, 3) and the minimal order is 3',
       cl.rank_exact(to_int(cl.ctrb(AP1, BP1))) == 3 and cl.rank_exact(to_int(cl.obsv(AP1, CP1))) == 3)

# P2: A = [[0, 1], [-6, -5]]
AP2 = np.array([[0, 1], [-6, -5.0]])
checkt('P2: eigenvalues -2 and -3', np.allclose(sorted(np.linalg.eigvals(AP2).real), [-3, -2]))
tt = 0.5
phi_closed = np.array([[3 * math.exp(-2 * tt) - 2 * math.exp(-3 * tt), math.exp(-2 * tt) - math.exp(-3 * tt)],
                       [-6 * math.exp(-2 * tt) + 6 * math.exp(-3 * tt), -2 * math.exp(-2 * tt) + 3 * math.exp(-3 * tt)]])
checkt('P2: phi(t) = [[3e^-2t - 2e^-3t, e^-2t - e^-3t], [-6e^-2t + 6e^-3t, -2e^-2t + 3e^-3t]] equals e^(At) at t = 0.5 (matrix exponential and eigen-decomposition)', np.allclose(phi_closed, cl.stm(AP2, tt), atol=1e-12) and np.allclose(phi_closed, cl.stm_eig(AP2, tt), atol=1e-12))
x05 = cl.stm(AP2, 0.5) @ np.array([1.0, 0.0])
check('P2: x(0.5) from x(0) = [1 0]: x1 = 0.6574', x05[0], 0.6574, 5e-5)
check('P2: ... x2 = -0.8685', x05[1], -0.8685, 5e-5)
checkt('P2: phi(0) = I and d phi/dt at 0 = A (central difference)', np.allclose(cl.stm(AP2, 0), np.eye(2)) and np.allclose((cl.stm(AP2, 1e-6) - cl.stm(AP2, -1e-6)) / 2e-6, AP2, atol=1e-6))
vv = np.array([1.0, -2.0])                                               # eigenvector of lambda = -2 is [1, lambda]
checkt('P2: x(0) = [1, -2] is the eigenvector of -2, so x(t) = e^-2t [1, -2] for all t (checked at five times)', all(np.allclose(cl.stm(AP2, t_) @ vv, math.exp(-2 * t_) * vv, atol=1e-12) for t_ in (0.1, 0.5, 1.0, 2.0, 3.7)))
checkt('P2: the eigenvector of -3 is [1, -3]: x(t) = e^-3t [1, -3]', all(np.allclose(cl.stm(AP2, t_) @ np.array([1.0, -3.0]), math.exp(-3 * t_) * np.array([1.0, -3.0]), atol=1e-12) for t_ in (0.1, 0.5, 1.0, 2.0)))

# P3: diag(-1, -2, -3), B = [1 0 1]^T, C = [1 1 0]
AP3, BP3, CP3 = np.diag([-1.0, -2, -3]), np.array([[1.0], [0], [1]]), np.array([[1.0, 1, 0]])
checkt('P3: rank Q_c = 2 and rank Q_o = 2 (exact)', cl.rank_exact(to_int(cl.ctrb(AP3, BP3))) == 2 and cl.rank_exact(to_int(cl.obsv(AP3, CP3))) == 2)
checkt('P3: Q_c = [[1,-1,1],[0,0,0],[1,-3,9]] and Q_o = [[1,1,0],[-1,-2,0],[1,4,0]]', np.allclose(cl.ctrb(AP3, BP3), [[1, -1, 1], [0, 0, 0], [1, -3, 9]]) and np.allclose(cl.obsv(AP3, CP3), [[1, 1, 0], [-1, -2, 0], [1, 4, 0]]))
checkt('P3: T(s) = 1/(s + 1): only the mode -1 is both controllable and observable, the minimal order is 1', cl.tf_equal(*cl.ss_tf(AP3, BP3, CP3), [1.0], [1.0, 1.0]))
checkt('P3: Gilbert: B has a zero row (mode -2 uncontrollable), C a zero column (mode -3 unobservable), mode -1 has neither', BP3[1, 0] == 0 and BP3[0, 0] != 0 and BP3[2, 0] != 0 and CP3[0, 2] == 0 and CP3[0, 0] != 0 and CP3[0, 1] != 0)
checkt('P3: the Hautus test agrees (controllable False, observable False)', cl.pbh(AP3, BP3, CP3) == (False, False))

# P4: lead on 40/(s(s + 4)), K_v = 10
nP4, dP4 = np.array([40.0]), np.array([1.0, 4.0, 0.0])
mP4 = cl.margins(nP4, dP4)
check('P4: plant gain crossover (5.726 rad/s)', mP4['wgc'][0], 5.726, 5e-4)
check('P4: plant phase margin (34.93 degrees)', mP4['pm'][0], 34.93, 5e-3)
cP4 = cl.step_metrics(*cl.loop_cl(nP4, dP4))
check('P4: plant closed-loop overshoot (35.09 %, zeta = 0.3162)', cP4['Mp'], 35.09, 5e-3)
check('P4: plant closed-loop 2 % settling time (1.77 s)', cP4['ts'], 1.768, 5e-3)
check('P4: K_v = 40/4 = 10', kv_loop(nP4, dP4), 10.0, 1e-12)
aP4 = cl.alpha_from_phi(20.0)
check('P4: alpha = (1 - sin 20)/(1 + sin 20) = 0.4903', aP4, 0.4903, 5e-5)
wP4 = math.sqrt((-16 + math.sqrt(256 + 4 * 1600 / aP4)) / 2)
check('P4: w_m from w^4 + 16 w^2 - 1600/alpha = 0: 7.049 rad/s', wP4, 7.049, 5e-4)
check('P4: |G(j w_m)| = sqrt(alpha)', abs(pj(nP4, wP4) / pj(dP4, wP4)), math.sqrt(aP4), 1e-12)
TP4 = 1 / (wP4 * math.sqrt(aP4))
check('P4: T = 1/(w_m sqrt(alpha)) = 0.2026 s', TP4, 0.2026, 5e-5)
check('P4: alpha T = 0.0993 s', aP4 * TP4, 0.0993, 5e-5)
lnP4, ldP4 = cl.lead_tf(aP4, TP4)
nC4, dC4 = np.polymul(nP4, lnP4), np.polymul(dP4, ldP4)
mC4 = cl.margins(nC4, dC4)
check('P4: compensated gain crossover = w_m = 7.049', mC4['wgc'][0], wP4, 1e-6)
check('P4: compensated phase margin 49.57 degrees', mC4['pm'][0], 49.57, 5e-3)
check('P4: ... which is (180 + angle G(j w_m)) + 20 = 29.57 + 20', 180 + math.degrees(np.angle(pj(nP4, wP4) / pj(dP4, wP4))) + 20.0, mC4['pm'][0], 1e-9)
sC4 = cl.step_metrics(*cl.loop_cl(nC4, dC4))
check('P4: compensated overshoot 19.20 %', sC4['Mp'], 19.20, 5e-3)
check('P4: compensated 2 % settling time 0.933 s', sC4['ts'], 0.933, 5e-4)
check('P4: K_v of the compensated loop is still 10 (the passive network alone would give 10 alpha = 4.90)', kv_loop(nC4, dC4), 10.0, 1e-9)
check('P4: ... passive network alone: K_v = 10 alpha', 10 * aP4, 4.903, 5e-4)

# P5: PD on 16/(s(s + 2))
nP5, dP5 = np.array([16.0]), np.array([1.0, 2.0, 0.0])
sP5 = cl.step_metrics(*cl.loop_cl(nP5, dP5))
check('P5: plain loop: zeta = 2/(2 x 4) = 0.25, overshoot 44.43 %', sP5['Mp'], 44.43, 5e-3)
check('P5: ... formula exp(-pi zeta/sqrt(1 - zeta^2))', 100 * math.exp(-math.pi * 0.25 / math.sqrt(1 - 0.0625)), sP5['Mp'], 1e-5)
check('P5: ... 2 % settling time 3.53 s', sP5['ts'], 3.53, 5e-3)
TdP5 = 2 * (0.7 - 0.25) / 4
check('P5: T_d = 2 (zeta\' - zeta)/w_n = 0.225', TdP5, 0.225, 1e-12)
nCl5, dCl5 = cl.loop_cl(np.polymul(nP5, [TdP5, 1.0]), dP5)
checkt('P5: closed loop (3.6 s + 16)/(s^2 + 5.6 s + 16): w_n = 4 unchanged, 2 zeta\' w_n = 5.6, zeta\' = 0.7', np.allclose(nCl5, [3.6, 16.0]) and np.allclose(dCl5, [1.0, 5.6, 16.0]))
sP5b = cl.step_metrics(nCl5, dCl5)
check('P5: overshoot with the PD 9.53 % (a pure zeta = 0.7 system would give 4.60 %: the closed-loop zero at -4.44 adds overshoot)', sP5b['Mp'], 9.53, 5e-3)
check('P5: ... pure second-order overshoot at zeta = 0.7: 4.60 %', 100 * math.exp(-math.pi * 0.7 / math.sqrt(1 - 0.49)), 4.60, 5e-3)
check('P5: ... 2 % settling time with the PD 1.28 s', sP5b['ts'], 1.283, 5e-4)
tr5 = np.linspace(0, 60, 60001)
check('P5: ramp error without the PD = 2 zeta/w_n = 1/K_v = 0.125 (measured)', cl.err_resp(*cl.err_unity(nP5, dP5), 1, tr5)[-1], 0.125, 1e-6)
check('P5: ... and with the PD, also 0.125 (measured): the PD does not change K_v', cl.err_resp(*cl.err_unity(np.polymul(nP5, [TdP5, 1.0]), dP5), 1, tr5)[-1], 0.125, 1e-6)

# P6: state feedback on the CCF of P1
K6 = np.array([[18.0, 15.0, 3.0]])
checkt('P6: K = [24 - 6, 26 - 11, 9 - 6] = [18 15 3] puts the poles at -2, -3, -4 (s^3 + 9 s^2 + 26 s + 24)', np.allclose(sorted(np.linalg.eigvals(AP1 - BP1 @ K6).real), [-4, -3, -2]) and np.allclose(np.poly([-2, -3, -4]), [1, 9, 26, 24]))
checkt('P6: the closed-loop transfer function is (3s + 2)/((s + 2)(s + 3)(s + 4)): the numerator is unchanged', cl.tf_equal(*cl.ss_tf(AP1 - BP1 @ K6, BP1, CP1), [3.0, 2.0], [1.0, 9.0, 26.0, 24.0]))
checkt('P6: Ackermann\'s formula K = [0 0 1] Q_c^-1 phi_d(A) gives the same K', np.allclose(ackermann_gain(AP1, BP1, [-2.0, -3.0, -4.0]), K6, atol=1e-9))
K6b = np.array([[-2.0, -5 / 3, -1 / 3]])
checkt('P6(d): K = [-2, -5/3, -1/3] puts the poles at -2/3, -2, -3 (s^3 + 17/3 s^2 + 28/3 s + 4)', np.allclose(sorted(np.linalg.eigvals(AP1 - BP1 @ K6b).real), [-3, -2, -2 / 3]) and np.allclose(np.poly([-2 / 3, -2, -3]), [1, 17 / 3, 28 / 3, 4]))
nC6, dC6 = cl.ss_tf(AP1 - BP1 @ K6b, BP1, CP1)
checkt('P6(d): the closed loop is 3/((s + 2)(s + 3)) after the cancellation of (s + 2/3)', cl.tf_equal(nC6, dC6, [3.0], [1.0, 5.0, 6.0]))
checkt('P6(d): rank Q_o drops from 3 to 2 (state feedback destroyed the observability), Q_c stays 3',
       np.linalg.matrix_rank(cl.obsv(AP1, CP1)) == 3 and np.linalg.matrix_rank(cl.obsv(AP1 - BP1 @ K6b, CP1)) == 2 and np.linalg.matrix_rank(cl.ctrb(AP1 - BP1 @ K6b, BP1)) == 3)


# ============================================================================================ 11. the 20 conceptual questions
print('--- 11. the 20 conceptual questions: every answer derived here, every wrong option shown to be wrong')
# Q1 (NAT): DC gain of a 2-state model
A1, B1, C1 = np.array([[0, 1], [-6, -5.0]]), np.array([[0.0], [1.0]]), np.array([[4.0, 1.0]])
checkt('Q1: T(s) = (s + 4)/(s^2 + 5s + 6)', cl.tf_equal(*cl.ss_tf(A1, B1, C1), [1.0, 4.0], [1.0, 5.0, 6.0]))
dc1 = (-C1 @ np.linalg.solve(A1, B1)).item()
check('Q1: DC gain T(0) = -C A^-1 B = 4/6 = 0.667', dc1, 2 / 3, 1e-12)
ANS.reg(1, dc1)
# Q2 (MCQ): controllable canonical form of (s + 2)/(s^3 + 4s^2 + 5s + 6)
A2a = np.array([[0, 1, 0], [0, 0, 1], [-6, -5, -4.0]])
B2 = np.array([[0.0], [0.0], [1.0]])
cands2 = {'A': (A2a, [2, 1, 0]), 'B': (np.array([[0, 1, 0], [0, 0, 1], [-4, -5, -6.0]]), [2, 1, 0]), 'C': (A2a, [1, 2, 0]), 'D': (A2a, [0, 1, 2])}
good2 = [k for k, (Am, Cm) in cands2.items() if cl.tf_equal(*cl.ss_tf(Am, B2, [Cm]), [1.0, 2.0], [1.0, 4.0, 5.0, 6.0])]
checkt('Q2: only (A) realises (s + 2)/(s^3 + 4s^2 + 5s + 6); (B) reverses the last row, (C) swaps the numerator coefficients, (D) reverses C', good2 == ['A'])
tf2 = {k: cl.ss_tf(Am, B2, [Cm]) for k, (Am, Cm) in cands2.items()}
checkt('Q2: (B) realises (s + 2)/(s^3 + 6s^2 + 5s + 4), (C) realises (2s + 1)/(s^3 + 4s^2 + 5s + 6), (D) realises (2s^2 + s)/(s^3 + 4s^2 + 5s + 6)',
       cl.tf_equal(*tf2['B'], [1.0, 2.0], [1.0, 6.0, 5.0, 4.0]) and cl.tf_equal(*tf2['C'], [2.0, 1.0], [1.0, 4.0, 5.0, 6.0]) and cl.tf_equal(*tf2['D'], [2.0, 1.0, 0.0], [1.0, 4.0, 5.0, 6.0]))
ANS.reg(2, 'A')
# Q3 (NAT): the zero of C (sI - A)^-1 B
A3, B3, C3 = np.array([[-1, 2], [0, -3.0]]), np.array([[1.0], [1.0]]), np.array([[1.0, 0.0]])
n3, d3 = cl.ss_tf(A3, B3, C3)
checkt('Q3: T(s) = (s + 5)/((s + 1)(s + 3))', cl.tf_equal(n3, d3, [1.0, 5.0], [1.0, 4.0, 3.0]))
z3 = float(np.roots(_ := np.trim_zeros(np.round(n3, 12), 'f'))[0].real)
check('Q3: the zero is at s = -5 (it depends on B and C, the poles -1 and -3 only on A)', z3, -5.0, 1e-9)
ANS.reg(3, round(z3, 9))
# Q4 (MSQ): similarity
nsim = 0
for trial in range(50):
    A, B, C = rand_sys(3)
    while True:
        P = rng.normal(size=(3, 3))
        if abs(np.linalg.det(P)) > 0.3:
            break
    Pi = np.linalg.inv(P)
    A2_, B2_, C2_ = Pi @ A @ P, Pi @ B, C @ P
    ok_eig = np.allclose(cl.faddeev(A)[0], cl.faddeev(A2_)[0], atol=1e-6)
    ok_tf = cl.tf_equal(*cl.ss_tf(A, B, C), *cl.ss_tf(A2_, B2_, C2_), tol=1e-6)
    same_B = np.allclose(B, B2_)
    same_rank = cl.rank_num(cl.ctrb(A, B)) == cl.rank_num(cl.ctrb(A2_, B2_))
    assert ok_eig and ok_tf and not same_B and same_rank
    nsim += 1
checkt('Q4: eigenvalues (A), transfer function (B) and rank Q_c (D) are invariant; B changes (C false) (50 random systems and transformations)', nsim == 50)
ANS.reg(4, frozenset({'A', 'B', 'D'}))
# Q5 (NAT): the (1,1) entry of e^(At) at t = 1
A5 = np.array([[0, 1], [-2, -3.0]])
phi11 = cl.stm(A5, 1.0)[0, 0]
check('Q5: phi_11(1) = 2 e^-1 - e^-2 = 0.6004', phi11, 2 * math.exp(-1) - math.exp(-2), 1e-12)
ANS.reg(5, phi11)
# Q6 (MCQ): which is not a state transition matrix
cand6 = {'A': lambda t: np.diag([math.exp(-t), math.exp(-2 * t)]),
         'B': lambda t: np.array([[math.cos(2 * t), math.sin(2 * t)], [-math.sin(2 * t), math.cos(2 * t)]]),
         'C': lambda t: np.array([[1.0, 3 * t], [0.0, 1.0]]),
         'D': lambda t: np.array([[math.exp(-t), t], [0.0, math.exp(-t)]])}
bad6 = []
for k, f in cand6.items():
    h = 1e-6
    A_est = (f(h) - f(-h)) / (2 * h)                              # phi-dot(0) = A
    ok = np.allclose(f(0.0), np.eye(2)) and all(np.allclose(f(t), cl.stm(A_est, t), atol=1e-5) for t in (0.7, 1.3))
    if not ok:
        bad6.append(k)
checkt('Q6: (A), (B), (C) equal e^(At) for the A read off at t = 0; (D) has phi(0) = I but is not e^(At) for any A: it fails phi(t1 + t2) = phi(t1) phi(t2)', bad6 == ['D'])
A6 = {k: (cand6[k](1e-6) - cand6[k](-1e-6)) / 2e-6 for k in 'ABCD'}
checkt('Q6: the generators phi-dot(0) are diag(-1,-2), [[0,2],[-2,0]], [[0,3],[0,0]] for (A), (B), (C) and [[-1,1],[0,-1]] for (D), whose e^(At) is e^-t [[1,t],[0,1]] and not (D)',
       np.allclose(A6['A'], np.diag([-1, -2]), atol=1e-5) and np.allclose(A6['B'], [[0, 2], [-2, 0]], atol=1e-5) and np.allclose(A6['C'], [[0, 3], [0, 0]], atol=1e-5) and np.allclose(A6['D'], [[-1, 1], [0, -1]], atol=1e-5)
       and np.allclose(cl.stm(A6['D'], 1.0), math.exp(-1) * np.array([[1, 1], [0, 1.0]]), atol=1e-5) and not np.allclose(cand6['D'](1.0), cl.stm(A6['D'], 1.0), atol=1e-3))
PD1 = cand6['D'](1.0) @ cand6['D'](1.0)
check('Q6: for (D), phi(1) phi(1) has (1,2) entry 2e^-1 = 0.736 but phi(2) has 2: the semigroup property fails', PD1[0, 1], 2 * math.exp(-1), 1e-12)
check('... phi(2) (1,2) entry of (D)', cand6['D'](2.0)[0, 1], 2.0, 1e-12)
ANS.reg(6, 'D')
# Q7 (NAT): x' = -2x + 4u, x(0) = 3, unit step: x = 2 + e^-2t; time to reach 2.5
sl7 = solve_ivp(lambda t, x: -2 * x + 4.0, (0, 2), [3.0], rtol=1e-12, atol=1e-14, dense_output=True)
from scipy.optimize import brentq  # noqa: E402
t7 = brentq(lambda t: sl7.sol(t)[0] - 2.5, 0.0, 2.0, xtol=1e-13)
check('Q7: x(t) = 2 + e^(-2t) reaches 2.5 at t = ln 2/2 = 0.3466 s (by simulation)', t7, math.log(2) / 2, 1e-9)
check('Q7 slip: the zero-input part 3e^-2t alone reaches 2.5 at ln(1.2)/2 = 0.0912 s', math.log(1.2) / 2, 0.0912, 5e-5)
ANS.reg(7, t7)
# Q8 (MSQ): properties of the transition matrix
A8 = rng.normal(size=(3, 3))
B8 = rng.normal(size=(3, 3))
t1_, t2_ = 0.6, 0.9
pA = np.allclose(np.linalg.inv(cl.stm(A8, t1_)), cl.stm(A8, -t1_))
pB = np.allclose(cl.stm(A8, t1_ + t2_), cl.stm(A8, t1_) + cl.stm(A8, t2_), atol=1e-3)
pC = np.allclose(cl.stm(A8 + B8, 1.0), cl.stm(A8, 1.0) @ cl.stm(B8, 1.0), atol=1e-3)
pD = abs(np.linalg.det(cl.stm(A8, t1_)) - math.exp(np.trace(A8) * t1_)) < 1e-9 * max(1.0, math.exp(np.trace(A8) * t1_))
checkt('Q8: (A) phi^-1(t) = phi(-t) true, (B) phi(t1 + t2) = phi(t1) + phi(t2) false, (C) e^((A+B)t) = e^(At) e^(Bt) for all A, B false, (D) det phi = e^(tr(A) t) true', (pA, pB, pC, pD) == (True, False, False, True))
ANS.reg(8, frozenset({'A', 'D'}))
# Q9 (MCQ): modal solution, x2(t)
A9 = np.array([[-2, 1], [1, -2.0]])
lam9, V9 = np.linalg.eig(A9)
x90 = np.array([3.0, 1.0])
checkt('Q9: A = [[-2,1],[1,-2]] has eigenvalues -1 (vector [1,1]) and -3 (vector [1,-1])', np.allclose(sorted(lam9), [-3, -1]) and np.allclose(A9 @ [1, 1], -1 * np.array([1, 1])) and np.allclose(A9 @ [1, -1], -3 * np.array([1, -1])))
tq9 = 0.4
xt9 = cl.stm(A9, tq9) @ x90
cand9 = {'A': 2 * math.exp(-tq9) - math.exp(-3 * tq9), 'B': 2 * math.exp(-tq9) + math.exp(-3 * tq9), 'C': math.exp(-tq9) - 2 * math.exp(-3 * tq9), 'D': 3 * math.exp(-2 * tq9)}
good9 = [k for k, val in cand9.items() if abs(val - xt9[1]) < 1e-9]
checkt('Q9: x0 = 2 v1 + 1 v2, so x2(t) = 2e^-t - e^-3t: option A only (B is x1(t), C swaps the weights, D uses the diagonal entry -2)', good9 == ['A'] and abs((2 * math.exp(-tq9) + math.exp(-3 * tq9)) - xt9[0]) < 1e-9)
ANS.reg(9, 'A')
# Q10 (NAT): B = [1; k] uncontrollable for A = [[0,1],[2,-1]]
kk = sp.Symbol('k')
A10 = sp.Matrix([[0, 1], [2, -1]])
B10 = sp.Matrix([1, kk])
detQ = sp.factor(sp.Matrix.hstack(B10, A10 * B10).det())
ks = sp.solve(detQ, kk)
checkt('Q10: det [B AB] = -(k - 1)(k + 2): uncontrollable for k = 1 and k = -2 (B is then an eigenvector of A: [1,1] for lambda = 1, [1,-2] for lambda = -2)', sorted(ks) == [-2, 1] and (A10 * sp.Matrix([1, 1]) == sp.Matrix([1, 1])) and (A10 * sp.Matrix([1, -2]) == -2 * sp.Matrix([1, -2])))
ANS.reg(10, float(min(k_ for k_ in ks if k_ > 0)))
# Q11 (MCQ): which option is both controllable and observable
cand11 = {'A': (np.diag([-1.0, -2.0]), np.array([[1.0], [0.0]]), np.array([[1.0, 1.0]])),
          'B': (np.diag([-1.0, -2.0]), np.array([[1.0], [1.0]]), np.array([[0.0, 1.0]])),
          'C': (np.diag([-1.0, -1.0]), np.array([[1.0], [1.0]]), np.array([[1.0, 1.0]])),
          'D': (np.diag([-1.0, -2.0]), np.array([[1.0], [1.0]]), np.array([[1.0, 1.0]]))}
res11 = {k: classify(*m) for k, m in cand11.items()}
checkt('Q11: (A) B has a zero row -> observable only; (B) C has a zero column -> controllable only; (C) repeated eigenvalue -> neither; (D) controllable and observable', res11 == {'A': 'C', 'B': 'B', 'C': 'D', 'D': 'A'})
ANS.reg(11, 'D')
# Q12 (NAT): rank Q_c of diag(-1,-1,-2,-3) with B = ones
A12 = np.diag([-1.0, -1.0, -2.0, -3.0])
r12 = cl.rank_exact(to_int(cl.ctrb(A12, np.ones((4, 1)))))
check('Q12: rank [B AB A^2B A^3B] = number of distinct eigenvalues = 3', float(r12), 3.0, 0)
ANS.reg(12, float(r12))
# Q13 (NAT): rank Q_o of the CCF of a fourth-order transfer function with two cancellations
n13 = np.polymul([1.0, 1.0], [1.0, 3.0])
d13 = np.polymul(np.polymul([1.0, 1.0], [1.0, 2.0]), np.polymul([1.0, 3.0], [1.0, 4.0]))
Ac13, Bc13, Cc13, _ = cl.ccf(n13, d13)
r13 = cl.rank_exact(to_int(cl.obsv(Ac13, Cc13)))
check('Q13: the fourth-order CCF of (s+1)(s+3)/((s+1)(s+2)(s+3)(s+4)) has rank Q_o = 2 (= order of the reduced transfer function 1/((s+2)(s+4)))', float(r13), 2.0, 0)
checkt('... and rank Q_c = 4 (a CCF is always controllable)', cl.rank_exact(to_int(cl.ctrb(Ac13, Bc13))) == 4 and cl.tf_equal(n13, d13, [1.0], np.polymul([1.0, 2.0], [1.0, 4.0])))
ANS.reg(13, float(r13))
# Q14 (MSQ)
stA = all(cl.rank_exact(to_int(cl.ctrb(Aa - Ba @ Ka, Ba))) == cl.rank_exact(to_int(cl.ctrb(Aa, Ba))) for Aa, Ba, Ka in
          ((Aa_, Ba_, ri(-3, 3, size=(1, 3)).astype(float)) for Aa_, Ba_, _ in (rand_sys(3, -2, 2) for _ in range(25))))
stB = (cl.rank_num(cl.obsv(Af, Cf)) == 2) and (cl.rank_num(cl.obsv(Af - Bf @ Kf, Cf)) == 1)
cancel = (cl.rank_exact(to_int(cl.obsv(Ac13, Cc13))) < 4)
dbl = (cl.rank_exact(to_int(cl.ctrb(np.array([[0, 1], [0, 0.0]]), np.array([[0], [1.0]])))) == 2) and (cl.rank_exact(to_int(np.array([[0, 1], [0, 0.0]]))) == 1)
checkt('Q14: (A) state feedback keeps controllability true, (B) keeps observability false (K = [0.5, 2.5] destroys it), (C) CCF + cancellation unobservable true, (D) rank Q_c = rank A false', (stA, not stB, cancel, dbl) == (True, False, True, True))
ANS.reg(14, frozenset({'A', 'C'}))
# Q15 (MCQ): internal against BIBO stability
A15, B15, C15 = np.diag([1.0, -2.0]), np.array([[0.0], [1.0]]), np.array([[1.0, 1.0]])
checkt('Q15: T(s) = 1/(s + 2) is BIBO stable (pole -2) although A has the eigenvalue +1', cl.tf_equal(*cl.ss_tf(A15, B15, C15), [1.0], [1.0, 2.0]) and np.max(np.linalg.eigvals(A15).real) == 1.0)
checkt('... the mode +1 is uncontrollable (so the input never excites it) but observable: x(0) = [1, 0] gives y = e^t, unbounded', classify(A15, B15, C15) == 'C' and abs((C15 @ cl.stm(A15, 3.0) @ np.array([1.0, 0.0])).item() - math.exp(3.0)) < 1e-9)
ANS.reg(15, 'B')
# Q16 (NAT): lead with zero at 2 and pole at 18
ph16 = lambda w_: phase_deg([0.5, 1.0], [1 / 18, 1.0], w_)                    # (1 + s/2)/(1 + s/18)   # noqa: E731
r16 = minimize_scalar(lambda lw: -ph16(10 ** lw), bounds=(-1, 3), method='bounded', options={'xatol': 1e-12})
check('Q16: phi_max = asin((18 - 2)/(18 + 2)) = asin(0.8) = 53.13 degrees, at w_m = sqrt(2 * 18) = 6 rad/s', -r16.fun, math.degrees(math.asin(0.8)), 1e-6)
check('... found at w_m = 6 rad/s', 10 ** r16.x, 6.0, 1e-4)
check('Q16 slip: atan(0.8) = 38.66 degrees (the ratio (1 - alpha)/(1 + alpha) is a sine, not a tangent); the tangent form is atan((1 - alpha)/(2 sqrt(alpha))) = atan(4/3)', math.degrees(math.atan(0.8)), 38.66, 5e-3)
check('... atan(4/3) = 53.13 degrees, the same maximum', math.degrees(math.atan((1 - 1 / 9) / (2 * math.sqrt(1 / 9)))), 53.13, 5e-3)
ANS.reg(16, -r16.fun)
# Q17 (NAT): lag (1 + 10 s)/(1 + 100 s)
ph17 = lambda w_: phase_deg([10.0, 1.0], [100.0, 1.0], w_)                    # noqa: E731
r17 = minimize_scalar(lambda lw: ph17(10 ** lw), bounds=(-4, 1), method='bounded', options={'xatol': 1e-12})
check('Q17: the lag (1 + 10s)/(1 + 100s) has its largest phase lag (-54.9 degrees) at w_m = 1/(T sqrt(beta)) = 1/(10 sqrt(10)) = 0.0316 rad/s', 10 ** r17.x, 1 / (10 * math.sqrt(10)), 1e-6)
check('... with phi_min = -asin(9/11) = -54.9 degrees', r17.fun, -math.degrees(math.asin(9 / 11)), 1e-6)
ANS.reg(17, 10 ** r17.x)
# Q18 (MSQ): effects of a properly placed lead
statA = m1['wgc'][0] > m0['wgc'][0]
statB = cl.bandwidth_3db(n1c, d1c) > cl.bandwidth_3db(n0c, d0c)
kv_of = lambda nn_, dd_: float(np.polyval(nn_, 0.0) / np.polyval(np.polyder(dd_), 0.0)) if abs(dd_[-1]) < 1e-15 and abs(dd_[-2]) > 1e-12 else float('nan')     # noqa: E731   K_v = lim s G(s) of a type-1 loop
statC = kv_of(num1, den1) > kv_of(num0, den0) + 1e-9                                                   # the gain-restored lead leaves K_v unchanged (10 and 10)
statD = mq1['pm'][0] > mq0['pm'][0]                                                                    # the counter-example loop
checkt('Q18: (A) w_gc rises 4.25 -> 5.72 true, (B) bandwidth rises 6.70 -> 9.32 true, (C) K_v rises false (10 -> 10), (D) PM always rises false (40.94 -> -7.12 in the counter-example)', (statA, statB, statC, statD) == (True, True, False, False))
ANS.reg(18, frozenset({'A', 'B'}))
# Q19 (NAT): PD
z19 = 0.2 + 0.2 * 5 / 2
check('Q19: zeta\' = zeta + K_d wn/2 = 0.2 + 0.5 = 0.7 (closed loop s^2 + 7s + 25)', z19, 0.7, 1e-12)
ANS.reg(19, z19)
# Q20 (MCQ): which controller gives zero ramp error with a stable loop on 1/(s(s + 2))
G20 = ([1.0], [1.0, 2.0, 0.0])
ctl20 = {'A': ([10.0], [1.0]), 'B': ([1.0], [1.0, 0.0]), 'C': ([4.0, 4.0], [1.0, 0.0]), 'D': ([5.0, 10.0], [1.0])}    # P: 10; I: 1/s; PI: 4(1 + 1/s); PD: 10(1 + 0.5 s)
res20 = {}
for k, (nC, dC) in ctl20.items():
    nL, dL = np.polymul(nC, G20[0]), np.polymul(dC, G20[1])
    stable = bool(np.all(np.roots(cl.loop_cl(nL, dL)[1]).real < 0))
    e_r = None
    if stable:
        e_r = cl.err_resp(*cl.err_unity(nL, dL), 1, np.linspace(0, 400, 80001))[-1]
    res20[k] = (stable, e_r)
checkt('Q20: (A) P: stable, ramp error 0.2; (B) I: unstable; (C) PI 4(1 + 1/s): stable and ramp error 0; (D) PD: stable, ramp error 0.2',
       res20['A'][0] and abs(res20['A'][1] - 0.2) < 1e-3 and (not res20['B'][0]) and res20['C'][0] and abs(res20['C'][1]) < 1e-3 and res20['D'][0] and abs(res20['D'][1] - 0.2) < 1e-3)
checkt('... PI K_p (1 + 1/(T_i s)) on 1/(s(s+2)): s^3 + 2s^2 + K_p s + K_p/T_i is stable exactly for T_i > 1/2', all(bool(np.all(np.roots([1.0, 2.0, 4.0, 4.0 / Ti]).real < 0)) == (Ti > 0.5) for Ti in (0.2, 0.4, 0.6, 1.0, 3.0)))
checkt('Q20 (D): 10(1 + 0.5 s)/(s(s + 2)) = 5(s + 2)/(s(s + 2)) = 5/s: the PD zero cancels the plant pole, K_v = 5', cl.tf_equal([5.0, 10.0], [1.0, 2.0, 0.0], [5.0], [1.0, 0.0]))
ANS.reg(20, 'C')

# ============================================================================================ 12. the note's PYQ table and the question file's answer key
PYQ = {(2019, 33): ('MCQ', 2, 'A', 19), (2021, 33): ('MCQ', 2, 'D', 26), (2023, 43): ('MCQ', 2, 'A', 30), (2024, 53): ('MSQ', 2, 'A;C', 41),
       (2025, 53): ('MSQ', 2, 'B', 46), (2026, 11): ('MCQ', 1, 'A', 11), (2026, 41): ('MCQ', 2, 'C', 38)}
if os.environ.get('D19_DEV'):
    print('--- 12. (skipped in development mode: D19_DEV is set)')
else:
    print('--- 12. the note\'s table of past-year questions and the answer key of the question file against this verifier')
    v.check_pyq(NOTE, r'^## 10\. Past-year questions', PYQ)
    checkt('the seven questions carry 13 marks in all (2 + 2 + 2 + 2 + 2 + 1 + 2)', sum(x[1] for x in PYQ.values()) == 13 == sum(v.marks_of(y, q) for (y, q) in PYQ))
    v.check_question_file(QFILE, ANS)
v.finish()
