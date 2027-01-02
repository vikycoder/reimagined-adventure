"""control_lib.py: a small toolkit for the Control Systems days (numpy, scipy, sympy only; python-control is NOT needed).

Day 14  signal-flow graphs: paths, loops, non-touching loops, Mason's gain formula, and an INDEPENDENT nodal solver that is
        used to test the formula on hundreds of random graphs; block-diagram helpers (feedback, sensitivity).
Later days append their own sections (time-domain specifications, Routh, root locus, frequency response, state space).
"""
import itertools

import numpy as np
import sympy as sp

s = sp.Symbol('s')


# ============================================================================================ Day 14: block-diagram algebra
def feedback(G, H=1, sign=-1):
    """Closed-loop transfer function G / (1 - sign * G * H): sign = -1 is negative feedback, +1 is positive feedback."""
    return sp.cancel(sp.sympify(G) / (1 - sign * sp.sympify(G) * sp.sympify(H)))


def series(*Gs):
    out = sp.Integer(1)
    for g in Gs:
        out = out * sp.sympify(g)
    return sp.cancel(out)


def parallel(*Gs):
    return sp.cancel(sum(sp.sympify(g) for g in Gs))


def sensitivity(T, p):
    """Fractional sensitivity of T to the parameter p:  S = (p / T) dT/dp."""
    return sp.cancel(p / T * sp.diff(T, p))


def solve_linear(eqs, unknowns):
    """Solve a list of linear equations (sympy Eq or expressions equal to 0) for the unknowns; returns a dict."""
    sol = sp.solve(eqs, unknowns, dict=True)
    assert len(sol) == 1, 'the equations have no unique solution'
    return {k: sp.cancel(v) for k, v in sol[0].items()}


# ============================================================================================ Day 14: signal-flow graphs
class SFG:
    """A signal-flow graph. Nodes are names; branches carry gains (numbers or sympy expressions).
    Two branches between the same ordered pair of nodes are added (the usual SFG simplification)."""

    def __init__(self, edges=None):
        self.g = {}
        for (u, v, gain) in (edges or []):
            self.add(u, v, gain)

    def add(self, u, v, gain):
        self.g[(u, v)] = self.g.get((u, v), 0) + sp.sympify(gain)
        return self

    # ---- structure
    @property
    def nodes(self):
        out = []
        for (u, v) in self.g:
            for n in (u, v):
                if n not in out:
                    out.append(n)
        return out

    def succ(self, u):
        return [(v, g) for (a, v), g in self.g.items() if a == u]

    def is_source(self, n):
        """A source (input) node has only outgoing branches."""
        return not any(v == n for (_, v) in self.g)

    def is_sink(self, n):
        """A sink (output) node has only incoming branches."""
        return not any(u == n for (u, _) in self.g)

    # ---- forward paths and loops
    def paths(self, src, dst):
        """All forward paths src -> dst (no node visited twice): a list of (node list, path gain)."""
        out = []

        def dfs(u, path, gain):
            if u == dst and len(path) > 1:
                out.append((list(path), gain))
                return
            for v, g in self.succ(u):
                if v not in path:
                    dfs(v, path + [v], gain * g)

        dfs(src, [src], sp.Integer(1))
        return out

    def loops(self):
        """All loops (simple cycles, self-loops included): a list of (node list, loop gain). Each cycle appears once."""
        nodes = self.nodes
        idx = {n: i for i, n in enumerate(nodes)}
        out = []
        for start in nodes:
            def dfs(u, path, gain):
                for v, g in self.succ(u):
                    if v == start:
                        out.append((list(path), gain * g))
                    elif idx[v] > idx[start] and v not in path:
                        dfs(v, path + [v], gain * g)

            dfs(start, [start], sp.Integer(1))
        return out

    @staticmethod
    def delta(loops):
        """1 - (sum of loop gains) + (sum of products of 2 non-touching loops) - (3 non-touching loops) + ..."""
        sums = [sp.Integer(1)]

        def rec(i, used, prod, k):
            for j in range(i, len(loops)):
                nj, gj = loops[j]
                if used & set(nj):
                    continue
                while len(sums) <= k + 1:
                    sums.append(sp.Integer(0))
                sums[k + 1] += prod * gj
                rec(j + 1, used | set(nj), prod * gj, k + 1)

        rec(0, set(), sp.Integer(1), 0)
        return sum(((-1) ** k) * sums[k] for k in range(len(sums)))

    def mason(self, src, dst, detail=False):
        """Mason's gain formula  T = (sum_k P_k Delta_k) / Delta  from the SOURCE node src to the node dst."""
        assert self.is_source(src), 'Mason needs an input (source) node: a node with no incoming branches'
        loops = self.loops()
        D = self.delta(loops)
        num = sp.Integer(0)
        terms = []
        for path, gain in self.paths(src, dst):
            untouched = [(ln, lg) for (ln, lg) in loops if not (set(ln) & set(path))]
            Dk = self.delta(untouched)
            terms.append((path, gain, Dk))
            num += gain * Dk
        T = sp.cancel(num / D)
        return (T, D, terms, loops) if detail else T

    def ratio(self, a, b, src):
        """Gain from node a to node b when neither is the input: (b/src) / (a/src). Mason cannot be applied directly."""
        return sp.cancel(self.mason(src, b) / self.mason(src, a))

    def solve(self, src):
        """INDEPENDENT check: solve the nodal equations  x_v = sum_u g_uv x_u  for every node except src, with x_src = 1.
        Branches that end on src are ignored (src is forced). Returns {node: value}; raises if the equations are singular."""
        nodes = [n for n in self.nodes if n != src]
        idx = {n: i for i, n in enumerate(nodes)}
        A = sp.eye(len(nodes))
        b = sp.zeros(len(nodes), 1)
        for (u, v), g in self.g.items():
            if v == src:
                continue
            if u == src:
                b[idx[v]] += g
            else:
                A[idx[v], idx[u]] -= g
        if sp.cancel(A.det()) == 0:
            raise ValueError('singular nodal equations (for example a unity self-loop on an intermediate node)')
        x = A.LUsolve(b)
        return {n: sp.cancel(x[idx[n]]) for n in nodes}


def random_sfg(rng, n=6, p=0.4, gmax=3):
    """A random graph on nodes 0..n-1 with source 0 (no incoming branches) and integer gains. Returns an SFG."""
    G = SFG()
    for u in range(n):
        for v in range(1, n):
            if rng.random() < p:
                gain = int(rng.integers(1, gmax + 1)) * int(rng.choice([-1, 1]))
                G.add(u, v, gain)
    return G


# ============================================================================================ Day 15: time response
from scipy import signal as _signal  # noqa: E402


def step_resp(num, den, t):
    """Unit-step response of num/den (coefficient lists) on the time grid t, by scipy (matrix exponentials, no formulas)."""
    return _signal.step(_signal.TransferFunction(num, den), T=t)[1]


def impulse_resp(num, den, t):
    return _signal.impulse(_signal.TransferFunction(num, den), T=t)[1]


def ramp_resp(num, den, t):
    """Unit-ramp response: the step response of H(s)/s, integrated numerically is avoided: use num/(den * s)."""
    return _signal.step(_signal.TransferFunction(num, np.polymul(den, [1, 0])), T=t)[1]


def step_metrics(num, den, tend=None, n=400001, band=0.02):
    """Measured step-response specifications: final value, peak value and time, percent overshoot, the 0-100 % rise time
    (first crossing of the final value), the 10-90 % rise time, and the settling time into +- band of the final value.
    Everything is read off a dense simulation, so it does not rely on the standard formulas."""
    num = np.atleast_1d(np.asarray(num, float))
    den = np.atleast_1d(np.asarray(den, float))
    poles = np.roots(den)
    assert np.all(poles.real < 0), 'unstable: no final value'
    if tend is None:
        tend = 12.0 / min(-poles.real)
    t = np.linspace(0, tend, n)
    y = step_resp(num, den, t)
    yss = num[-1] / den[-1]
    k = int(np.argmax(y))
    out = {'yss': yss, 'ypeak': y[k], 'tpeak': t[k], 'Mp': max(0.0, (y[k] - yss) / yss * 100.0)}
    # 0-100 %: first time y reaches yss
    idx = np.nonzero(y >= yss)[0]
    out['tr_0_100'] = t[idx[0]] if idx.size else np.nan
    t10 = t[np.nonzero(y >= 0.1 * yss)[0][0]]
    t90 = t[np.nonzero(y >= 0.9 * yss)[0][0]]
    out['tr_10_90'] = t90 - t10
    outside = np.nonzero(np.abs(y - yss) > band * abs(yss))[0]
    out['ts'] = t[outside[-1] + 1] if outside.size else 0.0
    out['t'], out['y'] = t, y
    return out


def time_to_reach(num, den, frac, tend=None, n=400001):
    """First time at which the step response reaches frac * (final value)."""
    num = np.atleast_1d(np.asarray(num, float))
    den = np.atleast_1d(np.asarray(den, float))
    if tend is None:
        tend = 12.0 / min(-np.roots(den).real)
    t = np.linspace(0, tend, n)
    y = step_resp(num, den, t)
    yss = num[-1] / den[-1]
    return t[np.nonzero(y >= frac * yss)[0][0]]


def lsim_resp(num, den, u, t):
    """Response of num/den to an arbitrary input samples u on the (equally spaced) grid t."""
    return _signal.lsim(_signal.TransferFunction(num, den), U=u, T=t)[1]


def overshoot_pct(zeta):
    """Percent overshoot of the standard second-order step response, 0 <= zeta < 1."""
    return 100.0 * np.exp(-np.pi * zeta / np.sqrt(1.0 - zeta ** 2))


def zeta_from_overshoot(Mp_pct):
    """Damping ratio that gives the percent overshoot Mp_pct (0 < Mp_pct < 100)."""
    L = np.log(Mp_pct / 100.0)
    return -L / np.sqrt(np.pi ** 2 + L ** 2)


def step2(zeta, wn, t):
    """Closed-form unit-step response of wn^2 / (s^2 + 2 zeta wn s + wn^2) for every damping case."""
    t = np.asarray(t, float)
    if zeta == 0:
        return 1 - np.cos(wn * t)
    if 0 < zeta < 1:
        wd = wn * np.sqrt(1 - zeta ** 2)
        phi = np.arccos(zeta)
        return 1 - np.exp(-zeta * wn * t) / np.sqrt(1 - zeta ** 2) * np.sin(wd * t + phi)
    if zeta == 1:
        return 1 - (1 + wn * t) * np.exp(-wn * t)
    if zeta > 1:
        r = wn * np.sqrt(zeta ** 2 - 1)
        p1, p2 = wn * zeta - r, wn * zeta + r          # slow and fast pole magnitudes
        return 1 - (p2 * np.exp(-p1 * t) - p1 * np.exp(-p2 * t)) / (p2 - p1)
    raise ValueError('zeta < 0: the response grows; use the simulation')


def impulse2(zeta, wn, t):
    """Closed-form unit-impulse response of wn^2 / (s^2 + 2 zeta wn s + wn^2), 0 < zeta < 1."""
    wd = wn * np.sqrt(1 - zeta ** 2)
    return wn / np.sqrt(1 - zeta ** 2) * np.exp(-zeta * wn * np.asarray(t, float)) * np.sin(wd * np.asarray(t, float))


def ramp2(zeta, wn, t):
    """Closed-form unit-ramp response of wn^2 / (s^2 + 2 zeta wn s + wn^2), 0 < zeta < 1."""
    t = np.asarray(t, float)
    wd = wn * np.sqrt(1 - zeta ** 2)
    phi = np.arccos(zeta)
    return t - 2 * zeta / wn + np.exp(-zeta * wn * t) / (wn * np.sqrt(1 - zeta ** 2)) * np.sin(wd * t + 2 * phi)


# ============================================================================================ Day 16: steady-state error and Routh-Hurwitz
from fractions import Fraction as _Fr  # noqa: E402


def _sign_changes(col):
    sg = [(x > 0) - (x < 0) for x in col]
    assert 0 not in sg, 'a zero in the first column'
    return sum(1 for i in range(len(sg) - 1) if sg[i] != sg[i + 1])


def routh(coeffs, eps=_Fr(1, 10 ** 6)):
    """Routh array of the polynomial with the given coefficients (highest power first; ints or Fractions; exact arithmetic).

    Rules implemented: a zero first element (the rest of the row not zero) is replaced by +eps; a row of zeros is replaced by the
    derivative of the auxiliary polynomial formed from the row above; roots at the origin are divided out first and counted as
    imaginary-axis roots.  Counting: RHP roots = sign changes in the whole first column; imaginary-axis roots (other than the origin) =
    degree of the highest auxiliary polynomial - 2 * (sign changes from its row downwards); LHP roots = the rest.
    Returns a dict: rows (list of lists of Fractions), col, n_lhp, n_imag, n_rhp, eps_cases, zero_rows, aux, origin, degree."""
    a = [_Fr(c) for c in coeffs]
    while a and a[0] == 0:
        a.pop(0)
    assert a, 'the zero polynomial'
    if a[0] < 0:
        a = [-c for c in a]
    origin = 0
    while len(a) > 1 and a[-1] == 0:
        a.pop()
        origin += 1
    n = len(a) - 1
    out = dict(rows=[], col=[], n_lhp=0, n_imag=origin, n_rhp=0, eps_cases=0, zero_rows=0, aux=[], origin=origin, degree=n)
    if n == 0:
        return out
    w = n // 2 + 1
    rows = [a[0::2] + [_Fr(0)] * (w - len(a[0::2])), a[1::2] + [_Fr(0)] * (w - len(a[1::2]))]
    aux = []                                       # (index of the row that holds A(s), degree of A)

    def fix(i):
        row = rows[i]
        if all(x == 0 for x in row):               # a row of zeros: derivative of the auxiliary polynomial of the row above
            p = n - (i - 1)
            up = rows[i - 1]
            out['zero_rows'] += 1
            aux.append((i - 1, p))
            rows[i] = [(p - 2 * j) * up[j] for j in range(w)]
        elif row[0] == 0:                          # a zero first element, the rest not zero
            out['eps_cases'] += 1
            rows[i] = [eps] + row[1:]

    fix(1)
    for i in range(2, n + 1):
        p1, p2 = rows[i - 1], rows[i - 2]
        rows.append([(p1[0] * p2[j + 1] - p2[0] * p1[j + 1]) / p1[0] if j + 1 < w else _Fr(0) for j in range(w)])
        fix(i)
    col = [r[0] for r in rows]
    total = _sign_changes(col)
    n_imag_nz = 0
    if aux:
        i1, d1 = aux[0]
        n_imag_nz = d1 - 2 * _sign_changes(col[i1:])
    out.update(rows=rows, col=col, aux=aux, n_rhp=total, n_imag=origin + n_imag_nz, n_lhp=n - n_imag_nz - total)
    return out


def roots_lir(coeffs, tol=1e-7):
    """(left, imaginary, right) root counts of a polynomial by numerical root finding (a cross-check for routh)."""
    r = np.roots(np.asarray(coeffs, float))
    return int(np.sum(r.real < -tol)), int(np.sum(np.abs(r.real) <= tol)), int(np.sum(r.real > tol))


def poly_from_factors(*factors):
    """Product of polynomials given as coefficient lists (highest power first), with integer arithmetic."""
    p = [1]
    for f in factors:
        p = [int(x) for x in np.polymul(p, f)]
    return p


def err_unity(numG, denG):
    """E(s)/R(s) = 1/(1 + G) for unity negative feedback around numG/denG, as (num, den)."""
    numG = np.atleast_1d(np.asarray(numG, float))
    denG = np.atleast_1d(np.asarray(denG, float))
    return denG, np.polyadd(denG, numG)


def err_resp(numE, denE, kind, t):
    """Error e(t) for the input t^kind/kind! (kind 0: unit step, 1: unit ramp, 2: unit parabola t^2/2)
    when E(s)/R(s) = numE/denE; by simulation (the step response of E(s)/s^kind)."""
    den = np.polymul(np.asarray(denE, float), np.r_[1.0, np.zeros(kind)])
    return _signal.step(_signal.TransferFunction(np.asarray(numE, float), den), T=t)[1]


def imag_axis_roots(coeffs):
    """Number of roots ON the imaginary axis (the origin included, multiplicities counted), found exactly (rational arithmetic).

    Write D(s) = E(s^2) + s O(s^2) with real polynomials E, O.  s = j w with w != 0 is a root iff E(-w^2) = 0 and O(-w^2) = 0,
    i.e. iff E(x) and O(x) share a root x = -w^2 < 0; the multiplicity of that common root is the multiplicity of +-j w in D.
    """
    import sympy as _sp
    a = [_sp.Rational(c.numerator, c.denominator) if isinstance(c, _Fr) else _sp.Rational(c) for c in coeffs]
    while a and a[0] == 0:
        a.pop(0)
    origin = 0
    while len(a) > 1 and a[-1] == 0:
        a.pop()
        origin += 1
    n = len(a) - 1
    if n == 0:
        return origin
    x = _sp.Symbol('x')
    E = _sp.Poly(sum(a[i] * x ** ((n - i) // 2) for i in range(n + 1) if (n - i) % 2 == 0), x)
    O = _sp.Poly(sum(a[i] * x ** ((n - i - 1) // 2) for i in range(n + 1) if (n - i) % 2 == 1), x)
    g = E if O.is_zero else _sp.gcd(E, O)
    total = 0
    if g.degree() > 0:
        for f, mult in _sp.factor_list(g.as_expr(), x)[1]:
            total += mult * _sp.Poly(f, x).count_roots(None, 0)
    return origin + 2 * total


# ============================================================================================ Day 17: root locus
from scipy.optimize import linear_sum_assignment as _lsa  # noqa: E402


def rl_poly(num, den, K):
    """Characteristic polynomial den + K num of the loop K num/den in negative feedback (coefficient lists, highest power first)."""
    return np.polyadd(np.atleast_1d(np.asarray(den, float)), K * np.atleast_1d(np.asarray(num, float)))


def rl_roots(num, den, K):
    """Closed-loop poles of the loop K num/den for one value of K (K < 0 gives the complementary locus)."""
    return np.roots(rl_poly(num, den, K))


def rl_branches(num, den, Ks):
    """Closed-loop poles for every K in Ks, matched from one K to the next (nearest neighbour, optimal assignment),
    so that each column of the result is one branch of the locus. Used for the figures."""
    Ks = np.asarray(Ks, float)
    out = None
    for i, K in enumerate(Ks):
        r = np.roots(rl_poly(num, den, K))
        if out is None:
            out = np.empty((len(Ks), len(r)), complex)
            out[0] = r
            continue
        rows, cols = _lsa(np.abs(out[i - 1][:, None] - r[None, :]))
        out[i, rows] = r[cols]
    return out


def wrap180(deg):
    """Angle in degrees wrapped to (-180, 180]."""
    d = (np.asarray(deg, float) + 180.0) % 360.0 - 180.0
    return np.where(d == -180.0, 180.0, d)


def angle_F(s0, zeros, poles):
    """Angle of F(s0) = prod(s0 - z)/prod(s0 - p) in degrees, wrapped to (-180, 180]."""
    a = sum(np.degrees(np.angle(s0 - z)) for z in zeros) - sum(np.degrees(np.angle(s0 - p)) for p in poles)
    return float(wrap180(a))


def k_at(s0, zeros, poles):
    """Gain of the magnitude condition at s0: prod|s0 - p| / prod|s0 - z| (loop K prod(s - z)/prod(s - p))."""
    return float(np.prod([abs(s0 - p) for p in poles]) / np.prod([abs(s0 - z) for z in zeros]))


def on_locus(s0, zeros, poles, crl=False, tol=1e-6):
    """Angle test: s0 lies on the direct locus iff angle F = 180 (mod 360); on the complementary locus iff angle F = 0 (mod 360)."""
    a = angle_F(s0, zeros, poles)
    return abs(a) < tol if crl else abs(abs(a) - 180.0) < tol


def asymptotes(zeros, poles, crl=False):
    """(centroid, sorted angles in degrees) of the asymptotes: (2q + 1) 180/(P - Z) for the direct locus, 2q 180/(P - Z) for the complementary."""
    m = len(poles) - len(zeros)
    assert m > 0
    c = float((np.sum(poles) - np.sum(zeros)).real / m)
    ang = wrap180((2 * np.arange(m) + (0 if crl else 1)) * 180.0 / m)
    return c, np.sort(ang)


def n_right(x, zeros, poles):
    """Number of real poles and zeros (multiplicity counted) to the right of the real point x."""
    return sum(1 for r in list(zeros) + list(poles) if abs(np.imag(r)) < 1e-12 and np.real(r) > x + 1e-12)


def real_axis_on_locus(x, zeros, poles, crl=False):
    """Real-axis rule: the direct locus lies to the left of an odd number of real poles and zeros, the complementary locus to the left of an even number."""
    n = n_right(x, zeros, poles)
    return n % 2 == 0 if crl else n % 2 == 1


def gain_real(x, num, den):
    """K = -den(x)/num(x) for which the real point x is a closed-loop pole."""
    return float(-np.polyval(den, x) / np.polyval(num, x))


def breakpoint_poly(num, den):
    """Coefficients of B(s) = den num' - den' num: the roots of B are the candidate break points, because K(s) = -den/num has dK/ds = B/num^2."""
    N, D = np.poly1d(np.atleast_1d(num)), np.poly1d(np.atleast_1d(den))
    return (D * N.deriv() - D.deriv() * N).coeffs


def breakpoints(num, den):
    """[(s0, K0, kind)] for the real roots s0 of dK/ds = 0: K0 = -den(s0)/num(s0); kind = 'direct' (K0 > 0) or 'complementary' (K0 < 0).
    Also 'max' / 'min' : K has a local maximum (break-away) or minimum (break-in) along the real axis at s0 (sign of B'(s0)).
    Roots of B at a multiple pole or multiple zero (K = 0 or infinity) are not break points and are left out."""
    B = np.poly1d(breakpoint_poly(num, den))
    out = []
    for r in B.roots:
        if abs(r.imag) < 1e-9:
            s0 = float(r.real)
            with np.errstate(divide='ignore', invalid='ignore'):
                K0 = gain_real(s0, num, den)
            if not np.isfinite(K0) or abs(K0) < 1e-9 or abs(K0) > 1e9:
                continue                                    # a multiple pole (K = 0) or multiple zero (K = infinity): m branches meet there, it is not a break point
            kind = 'direct' if K0 > 0 else 'complementary'
            extremum = 'max' if np.polyval(B.deriv(), s0) * np.polyval(num, s0) ** -2 < 0 else 'min'
            out.append((s0, K0, kind, extremum))
    return sorted(out)


def _others(points, p0):
    """The list without one occurrence of p0."""
    pts = list(points)
    i = int(np.argmin([abs(p - p0) for p in pts]))
    assert abs(pts[i] - p0) < 1e-9
    del pts[i]
    return pts


def angle_departure(p0, zeros, poles, crl=False):
    """Angle (degrees) at which a branch leaves the simple pole p0: 180 - (sum of angles from the other poles - sum from the zeros) for the
    direct locus; 0 - (...) for the complementary locus. Angles are measured from the positive real axis."""
    phi_p = sum(np.degrees(np.angle(p0 - p)) for p in _others(poles, p0))
    phi_z = sum(np.degrees(np.angle(p0 - z)) for z in zeros)
    return float(wrap180((0.0 if crl else 180.0) - (phi_p - phi_z)))


def angle_arrival(z0, zeros, poles, crl=False):
    """Angle (degrees) from which a branch arrives at the simple zero z0: 180 - (sum of angles from the other zeros - sum from the poles)
    for the direct locus; 0 - (...) for the complementary."""
    phi_z = sum(np.degrees(np.angle(z0 - z)) for z in _others(zeros, z0))
    phi_p = sum(np.degrees(np.angle(z0 - p)) for p in poles)
    return float(wrap180((0.0 if crl else 180.0) - (phi_z - phi_p)))


def _jw_parts(coeffs):
    """Real and imaginary parts, as polynomials in w, of the polynomial with the given coefficients evaluated at s = jw."""
    c = np.atleast_1d(np.asarray(coeffs, float))
    n = len(c) - 1
    re = np.zeros(n + 1)
    im = np.zeros(n + 1)
    for i, a in enumerate(c):
        k = n - i                                    # power of s
        sign = (-1.0) ** (k // 2)
        if k % 2 == 0:
            re[n - k] = a * sign                     # coefficient of w^k
        else:
            im[n - k] = a * sign
    return np.poly1d(re), np.poly1d(im)


def jw_crossings(num, den, tol=1e-9):
    """[(w, K)] with w > 0 such that den(jw) + K num(jw) = 0 for a real K (K of either sign): eliminate K, Im[den conj(num)] = 0,
    then K = -Re[den conj(num)] / |num|^2. A crossing of the direct locus has K > 0, of the complementary locus K < 0."""
    Dr, Di = _jw_parts(den)
    Nr, Ni = _jw_parts(num)
    f = Di * Nr - Dr * Ni
    out = []
    for w in np.roots(f.coeffs) if f.order > 0 else []:
        if abs(w.imag) < 1e-7 and w.real > 1e-9:
            w = float(w.real)
            n2 = Nr(w) ** 2 + Ni(w) ** 2
            if n2 > tol:
                out.append((w, float(-(Dr(w) * Nr(w) + Di(w) * Ni(w)) / n2)))
    return sorted(out)


# ============================================================================================ Day 18: frequency response
import math as _math  # noqa: E402


def freqresp(num, den, w, delay=0.0):
    """G(jw) = num(jw)/den(jw) e^(-jw delay) at the frequencies w (rad/s)."""
    s = 1j * np.asarray(w, float)
    return np.polyval(np.atleast_1d(num), s) / np.polyval(np.atleast_1d(den), s) * np.exp(-s * delay)


def mag_db(G):
    """20 log10 |G|."""
    return 20.0 * np.log10(np.abs(G))


def _angle_factor(r, w):
    """Continuous angle in degrees of (jw - r) for w > 0. A root r in the left half plane gives an angle in (-90, 90), a root in the
    right half plane an angle in (90, 270), a root on the imaginary axis +-90 (the 180 degree jump at w = Im r is real)."""
    w = np.asarray(w, float)
    a, b = float(np.real(r)), w - float(np.imag(r))
    if abs(a) < 1e-12:
        return 90.0 * np.sign(b)
    if a < 0:
        return np.degrees(np.arctan(b / (-a)))
    return 180.0 - np.degrees(np.arctan(b / a))


def phase_deg(zeros, poles, w, gain=1.0):
    """Continuous phase in degrees of gain * prod(jw - z) / prod(jw - p) for w > 0: the sum of the angles of the factors
    (no wrapping; a negative gain adds 180 degrees)."""
    ph = (180.0 if gain < 0 else 0.0) + sum(_angle_factor(z, w) for z in zeros) - sum(_angle_factor(p, w) for p in poles)
    return ph


def slope_db_dec(num, den, w1, w2):
    """Slope in dB per decade of the exact magnitude curve between the frequencies w1 and w2."""
    g = freqresp(num, den, [w1, w2])
    return float((mag_db(g[1]) - mag_db(g[0])) / _math.log10(w2 / w1))


def _polish(poly, x, iters=3):
    """A few Newton steps on a real polynomial (np.poly1d) from the real start x."""
    d = poly.deriv()
    for _ in range(iters):
        dx = d(x)
        if dx == 0:
            break
        x = x - poly(x) / dx
    return float(x)


def _real_positive_roots(poly, tol=1e-6):
    out = []
    if poly.order < 1:
        return out
    for x in np.roots(poly.coeffs):
        if abs(x.imag) <= tol * max(1.0, abs(x)) and x.real > 1e-9:
            out.append(_polish(poly, float(x.real)))
    return sorted(out)


def crossovers(num, den):
    """Exact crossover frequencies of G = num/den (real coefficients, w > 0).
    Returns (gain_crossovers, phase_crossovers): the w with |G(jw)| = 1, and the pairs (w, |G(jw)|) where G(jw) is real and negative."""
    Nr, Ni = _jw_parts(num)
    Dr, Di = _jw_parts(den)
    gc = _real_positive_roots(Nr * Nr + Ni * Ni - Dr * Dr - Di * Di)
    f = Ni * Dr - Nr * Di                                   # Im[N conj(D)]
    re = Nr * Dr + Ni * Di                                  # Re[N conj(D)]
    pc = []
    for w in _real_positive_roots(f):
        if re(w) < 0:
            pc.append((w, float(abs(np.polyval(num, 1j * w) / np.polyval(den, 1j * w)))))
    return gc, pc


def margins(num, den):
    """dict(wgc, pm, wpc, gm, gm_db): every gain crossover with its phase margin in degrees (180 + angle G, wrapped to (-180, 180]),
    every phase crossover with its gain margin 1/|G(j wpc)| (as a ratio and in dB)."""
    gc, pc = crossovers(num, den)
    pm = [float(wrap180(180.0 + np.degrees(np.angle(freqresp(num, den, w))))) for w in gc]
    gm = [1.0 / m for _, m in pc]
    return dict(wgc=gc, pm=pm, wpc=[w for w, _ in pc], gm=gm, gm_db=[20.0 * _math.log10(g) for g in gm])


# ---- second-order frequency-domain formulas (handbook p. 4.47 - 4.48, and the phase margin of the standard loop)
def peak2(zeta):
    """(wr/wn, Mr) of wn^2/(s^2 + 2 zeta wn s + wn^2), Mr = max|T|/|T(0)|; no peak for zeta >= 1/sqrt 2."""
    if zeta >= 2 ** -0.5:
        return 0.0, 1.0
    return _math.sqrt(1 - 2 * zeta ** 2), 1.0 / (2 * zeta * _math.sqrt(1 - zeta ** 2))


def bw2(zeta):
    """3 dB bandwidth over wn of the standard second-order system."""
    a = 1 - 2 * zeta ** 2
    return _math.sqrt(a + _math.sqrt(a * a + 1))


def pm2(zeta):
    """(wgc/wn, PM in degrees) of the loop wn^2/(s(s + 2 zeta wn)), whose closed-loop damping ratio is zeta."""
    x = _math.sqrt(_math.sqrt(1 + 4 * zeta ** 4) - 2 * zeta ** 2)
    return x, _math.degrees(_math.atan(2 * zeta / x))


# ---- the Nyquist criterion by brute force: the image of the indented Nyquist contour and its winding number
def rhp_count(coeffs, tol=1e-9):
    """Number of roots with Re > tol (open right half plane) of the polynomial."""
    return int(sum(1 for r in np.roots(coeffs) if r.real > tol))


def _axis_ordinates(den, tol=1e-9):
    """Sorted w >= 0 of the poles of den on the imaginary axis (each once; the conjugate is implied)."""
    om = sorted({round(abs(float(r.imag)), 9) for r in np.roots(den) if abs(r.real) < tol})
    return om


def nyquist_contour(den, eps=1e-4, npts=2500, rmax=None):
    """Points s of the clockwise Nyquist contour (the whole right half plane) indented to the right around every pole on the imaginary
    axis with half circles of radius eps. Starts at s = j*eps (or j*1e-6), runs up the axis, round the big arc, up the negative axis, and
    closes at the start. The lower half is the conjugate of the upper half."""
    den = np.atleast_1d(np.asarray(den, float))
    roots = np.roots(den)
    R = rmax or 1e6 * max(1.0, float(np.max(np.abs(roots))) if len(roots) else 1.0)
    om = _axis_ordinates(den)
    start = eps if (om and om[0] == 0.0) else 1e-6
    ks = [w for w in om if w > 0.0]
    upper = []
    a = start

    def seg_pts(a, b):
        """Log-spaced points of [a, b], denser towards both ends (the ends are next to a pole or start the contour)."""
        grid = np.geomspace(a, b, npts) if a > 0 else np.linspace(a, b, npts)
        left = [a + eps * (10.0 ** (j / 2.0) - 1.0) for j in range(0, 13)]
        right = [b - eps * (10.0 ** (j / 2.0) - 1.0) for j in range(0, 13)]
        pts = np.concatenate([grid, [x for x in left + right if a <= x <= b]])
        return np.unique(pts)

    for w0 in ks:
        upper += list(1j * seg_pts(a, w0 - eps))
        th = np.linspace(-np.pi / 2, np.pi / 2, 400)
        upper += list(1j * w0 + eps * np.exp(1j * th))
        a = w0 + eps
    grid = np.geomspace(a, R, npts * 2)
    left = [a + eps * (10.0 ** (j / 2.0) - 1.0) for j in range(0, 13)]
    upper += list(1j * np.unique(np.concatenate([grid, [x for x in left if x < R]])))
    arc = list(R * np.exp(1j * np.linspace(np.pi / 2, -np.pi / 2, 400)))
    lower = [np.conj(x) for x in reversed(upper)]
    closing = list(eps * np.exp(1j * np.linspace(-np.pi / 2, np.pi / 2, 400))) if (om and om[0] == 0.0) else []
    return np.array(upper + arc + lower + closing)


def nyquist_image(num, den, s=None, delay=0.0, maxstep=0.35, c=-1.0, **kw):
    """Image of the Nyquist contour under G = num/den e^(-s delay), refined by bisection wherever the angle of G - c moves by more than
    maxstep radians between neighbours. Returns the array of G values (a closed curve)."""
    num, den = np.atleast_1d(np.asarray(num, float)), np.atleast_1d(np.asarray(den, float))
    s = nyquist_contour(den, **kw) if s is None else np.asarray(s, complex)

    def g(x):
        return np.polyval(num, x) / np.polyval(den, x) * np.exp(-x * delay)

    for _ in range(14):
        z = g(s) - c
        step = np.abs(np.angle(z[1:] / z[:-1]))
        bad = np.where(step > maxstep)[0]
        if len(bad) == 0:
            break
        mids = 0.5 * (s[bad] + s[bad + 1])
        s = np.insert(s, bad + 1, mids)
    return g(s)


def winding_ccw(path, c):
    """Net number of counter-clockwise turns of the closed curve `path` around the point c (float; integer for a well-sampled curve)."""
    z = np.asarray(path, complex) - c
    d = np.angle(z[1:] / z[:-1])
    return float((d.sum() + np.angle(z[0] / z[-1])) / (2 * np.pi))


def nyquist_count(num, den, K=1.0, delay=0.0, **kw):
    """(P, N_cw, Z, off): P = open-loop poles in the open RHP, N_cw = clockwise encirclements of -1/K by G(jw) along the Nyquist contour,
    Z = P + N_cw = closed-loop poles in the RHP by the Nyquist criterion, off = distance of the winding number from an integer."""
    den = np.atleast_1d(np.asarray(den, float))
    c = -1.0 / K
    img = nyquist_image(num, den, delay=delay, c=c, **kw)
    wn = winding_ccw(img, c)
    ncw = -int(round(wn))
    P = rhp_count(den)
    return P, ncw, P + ncw, abs(wn - round(wn))


# ============================================================================================ Day 19: state space, compensators, PID
from scipy.linalg import expm as _expm            # noqa: E402
from scipy.linalg import solve_continuous_lyapunov as _lyap   # noqa: E402


def _trim(p, tol=1e-12):
    """Drop leading (highest-power) zeros of a coefficient array, keeping at least one entry."""
    p = np.atleast_1d(np.asarray(p, float))
    big = max(1.0, float(np.max(np.abs(p))))
    k = 0
    while k < len(p) - 1 and abs(p[k]) <= tol * big:
        k += 1
    return p[k:]


def faddeev(A):
    """Faddeev-LeVerrier: (c, Ms) with c = coefficients of det(sI - A), highest power first, and Ms = [M_1 ... M_n] such that
    adj(sI - A) = M_1 s^(n-1) + M_2 s^(n-2) + ... + M_n  (no determinants and no symbolic algebra needed)."""
    A = np.atleast_2d(np.asarray(A, float))
    n = A.shape[0]
    c, M, Ms = [1.0], np.zeros((n, n)), []
    for k in range(1, n + 1):
        M = A @ M + c[-1] * np.eye(n)
        Ms.append(M.copy())
        c.append(-float(np.trace(A @ M)) / k)
    return np.array(c), Ms


def ss_tf(A, B, C, D=0.0):
    """(num, den) of the SISO transfer function C (sI - A)^-1 B + D, highest power first (num has the length of den, leading zeros kept)."""
    A = np.atleast_2d(np.asarray(A, float))
    n = A.shape[0]
    B = np.asarray(B, float).reshape(n, 1)
    C = np.asarray(C, float).reshape(1, n)
    den, Ms = faddeev(A)
    num = np.zeros(n + 1)
    for k, M in enumerate(Ms, start=1):
        num[k] = float((C @ M @ B)[0, 0])
    return num + float(np.asarray(D).reshape(-1)[0]) * den, den


def tf_equal(n1, d1, n2, d2, tol=1e-8):
    """True if n1/d1 and n2/d2 are the same rational function (cross-multiplication)."""
    n1, d1, n2, d2 = (_trim(x) for x in (n1, d1, n2, d2))
    a, b = np.polymul(n1, d2), np.polymul(n2, d1)
    m = max(len(a), len(b))
    a, b = np.pad(a, (m - len(a), 0)), np.pad(b, (m - len(b), 0))
    return bool(np.max(np.abs(a - b)) <= tol * max(1.0, float(np.max(np.abs(a))), float(np.max(np.abs(b)))))


def ccf(num, den):
    """Controllable canonical form (A, B, C, D) of a proper num/den: companion matrix, B = [0 ... 0 1]^T, C = [b0 ... b(n-1)]."""
    den = _trim(den)
    n = len(den) - 1
    num = np.atleast_1d(np.asarray(num, float)) / den[0]
    den = den / den[0]
    num = np.pad(num, (n + 1 - len(num), 0))
    D = float(num[0])
    b = num[1:] - D * den[1:]
    A = np.zeros((n, n))
    A[:-1, 1:] = np.eye(n - 1)
    A[-1, :] = -den[:0:-1]
    B = np.zeros((n, 1))
    B[-1, 0] = 1.0
    return A, B, b[::-1].reshape(1, n).copy(), D


def ocf(num, den):
    """Observable canonical form: the dual of the controllable form (A -> A^T, B -> C^T, C -> B^T)."""
    A, B, C, D = ccf(num, den)
    return A.T.copy(), C.T.copy(), B.T.copy(), D


def dcf(num, den):
    """Diagonal (parallel) form for DISTINCT REAL poles: A = diag(poles), B = ones, C = residues, D = direct term."""
    den = _trim(den)
    n = len(den) - 1
    num = np.atleast_1d(np.asarray(num, float)) / den[0]
    den = den / den[0]
    num = np.pad(num, (n + 1 - len(num), 0))
    D = float(num[0])
    rem = num - D * den
    p = np.roots(den)
    assert np.allclose(p.imag, 0, atol=1e-9) and len(set(np.round(p.real, 9))) == n, 'dcf needs distinct real poles'
    p = p.real
    dp = np.polyder(den)
    K = np.array([np.polyval(rem, pi) / np.polyval(dp, pi) for pi in p])
    return np.diag(p), np.ones((n, 1)), K.reshape(1, n), D


def ctrb(A, B):
    """Controllability matrix [B AB ... A^(n-1) B]."""
    A = np.atleast_2d(np.asarray(A, float))
    n = A.shape[0]
    B = np.asarray(B, float).reshape(n, -1)
    return np.hstack([np.linalg.matrix_power(A, k) @ B for k in range(n)])


def obsv(A, C):
    """Observability matrix [C; CA; ...; C A^(n-1)]."""
    A = np.atleast_2d(np.asarray(A, float))
    n = A.shape[0]
    C = np.asarray(C, float).reshape(-1, n)
    return np.vstack([C @ np.linalg.matrix_power(A, k) for k in range(n)])


def rank_exact(M):
    """Rank of a matrix with integer or rational entries (exact, by sympy)."""
    return int(sp.Matrix(M).rank())


def rank_num(M):
    """Numerical rank with a tolerance scaled to the largest singular value."""
    M = np.atleast_2d(np.asarray(M))
    sv = np.linalg.svd(M.astype(complex) if np.iscomplexobj(M) else M.astype(float), compute_uv=False)
    return int(np.sum(sv > 1e-9 * max(1.0, sv[0])))


def pbh(A, B, C=None):
    """Hautus (PBH) rank tests over the eigenvalues of A: returns (controllable, observable); observable is None if C is None."""
    A = np.atleast_2d(np.asarray(A, float))
    n = A.shape[0]
    B = np.asarray(B, float).reshape(n, -1)
    lam = np.linalg.eigvals(A)
    ctl = all(rank_num(np.hstack([l * np.eye(n) - A, B])) == n for l in lam)
    if C is None:
        return ctl, None
    C = np.asarray(C, float).reshape(-1, n)
    return ctl, all(rank_num(np.vstack([l * np.eye(n) - A, C])) == n for l in lam)


def gramians(A, B, C):
    """(Wc, Wo) for a STABLE A:  A Wc + Wc A^T = -B B^T  and  A^T Wo + Wo A = -C^T C; positive definite exactly when controllable / observable."""
    A = np.atleast_2d(np.asarray(A, float))
    n = A.shape[0]
    B = np.asarray(B, float).reshape(n, -1)
    C = np.asarray(C, float).reshape(-1, n)
    return _lyap(A, -B @ B.T), _lyap(A.T, -C.T @ C)


def modal_gilbert(A, B, C, tol=1e-9):
    """Diagonalising test for DISTINCT eigenvalues: (no zero row in V^-1 B, no zero column in C V) = (controllable, observable)."""
    A = np.atleast_2d(np.asarray(A, float))
    n = A.shape[0]
    lam, V = np.linalg.eig(A)
    Bd = np.linalg.solve(V, np.asarray(B, float).reshape(n, -1))
    Cd = np.asarray(C, float).reshape(-1, n) @ V
    sc = max(1.0, float(np.max(np.abs(Bd))), float(np.max(np.abs(Cd))))
    return bool(np.all(np.max(np.abs(Bd), axis=1) > tol * sc)), bool(np.all(np.max(np.abs(Cd), axis=0) > tol * sc))


def stm(A, t):
    """State transition matrix e^(At) (scipy matrix exponential)."""
    return _expm(np.asarray(A, float) * t)


def stm_eig(A, t):
    """e^(At) = V diag(e^(lambda t)) V^-1  (distinct eigenvalues)."""
    lam, V = np.linalg.eig(np.asarray(A, float))
    return V @ np.diag(np.exp(lam * t)) @ np.linalg.inv(V)


def stm_ch2(A, t):
    """Cayley-Hamilton for a 2x2 matrix with distinct eigenvalues: e^(At) = a0 I + a1 A with e^(l_i t) = a0 + a1 l_i."""
    l1, l2 = np.linalg.eigvals(np.asarray(A, float))
    a1 = (np.exp(l1 * t) - np.exp(l2 * t)) / (l1 - l2)
    a0 = np.exp(l1 * t) - a1 * l1
    return a0 * np.eye(2) + a1 * np.asarray(A, float)


def stm_series(A, t, terms=60):
    """e^(At) from the power series sum (At)^k / k! (good for small ||At||)."""
    X = np.asarray(A, float) * t
    S, term = np.eye(X.shape[0]), np.eye(X.shape[0])
    for k in range(1, terms):
        term = term @ X / k
        S = S + term
    return S


def lead_tf(alpha, T):
    """(num, den) of the lead section (1 + sT)/(1 + s alpha T), alpha < 1 (unit DC gain; the passive network has the extra factor alpha)."""
    return np.array([T, 1.0]), np.array([alpha * T, 1.0])


def lag_tf(beta, T):
    """(num, den) of the lag section (1 + sT)/(1 + s beta T), beta > 1 (unit DC gain)."""
    return np.array([T, 1.0]), np.array([beta * T, 1.0])


def alpha_from_phi(phi_deg):
    """Lead ratio alpha = (1 - sin phi)/(1 + sin phi) that gives a maximum phase lead phi."""
    sn = np.sin(np.radians(phi_deg))
    return float((1 - sn) / (1 + sn))


def loop_cl(num, den):
    """Unity negative feedback around the loop num/den: returns (num, den + num)."""
    num, den = _trim(num), _trim(den)
    return num, np.polyadd(den, num)


def bandwidth_3db(num, den, wmax=1e4):
    """First frequency at which |T(jw)| falls to |T(0)|/sqrt(2) (log scan, then bisection)."""
    num, den = np.asarray(num, float), np.asarray(den, float)
    w = np.logspace(-4, np.log10(wmax), 40001)
    m = np.abs(np.polyval(num, 1j * w) / np.polyval(den, 1j * w))
    m0 = abs(np.polyval(num, 0.0) / np.polyval(den, 0.0))
    idx = np.nonzero(m < m0 / np.sqrt(2.0))[0]
    if len(idx) == 0:
        return float('inf')
    lo, hi = w[idx[0] - 1], w[idx[0]]
    f = lambda x: abs(np.polyval(num, 1j * x) / np.polyval(den, 1j * x)) - m0 / np.sqrt(2.0)   # noqa: E731
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if f(mid) > 0 else (lo, mid)
    return 0.5 * (lo + hi)
