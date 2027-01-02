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
