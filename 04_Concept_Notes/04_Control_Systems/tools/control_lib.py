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
