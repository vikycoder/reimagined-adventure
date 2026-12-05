"""CMOS helpers shared by verify_de04.py and make_figures_de04.py (standard library only).

Three independent tools:

1. A square-law MOSFET model (no channel-length modulation) and a CMOS inverter solver:
       i_n(vgs, vds, k, vt)                   drain current of an n-channel device, k = mu * Cox * W / L  (A/V^2)
       vout_of(vin, vdd, kn, kp, vtn, vtp)    static output voltage (current equality, bisection)
       v_m(...) / v_m_numeric(...)            switching threshold: closed form and from the transfer curve
       unity_gain_points(...)                 V_IL and V_IH (the points where dVout/dVin = -1)
       region_n / region_p                    'cutoff' | 'triode' | 'saturation'

2. A switch-level simulator for transistor networks:
       Net().nmos(gate, a, b) / .pmos(gate, a, b)    add a transistor (source and drain are interchangeable)
       solve(net, signals, node)                     -> '1', '1w', '0', '0w', 'Z' or 'X'
       evaluate(net, inputs, derived, out)           same, after computing internal control nodes in order
   '1w' / '0w' mean a degraded level (a 1 that reaches the node only through nMOS devices, or a 0 that reaches it only through pMOS devices).
   Static complementary gates are generated from a series/parallel expression with build_static_gate().

3. Small numerical helpers: an RK4 integrator and the exact square-law propagation delay.
"""
import itertools
import math

# ====================================================================================== 1. square-law device and inverter


def i_n(vgs, vds, k, vt):
    """n-channel current (A) for vds >= 0; k = mu*Cox*W/L (A/V^2); square law, lambda = 0."""
    if vgs <= vt:
        return 0.0
    vov = vgs - vt
    if vds < vov:
        return k * (vov * vds - vds * vds / 2.0)
    return k / 2.0 * vov * vov


def i_p(vsg, vsd, k, vt_abs):
    """p-channel current (A) written with the source-referred quantities vsg, vsd and |VTp|."""
    return i_n(vsg, vsd, k, vt_abs)


def region_n(vgs, vds, vt):
    if vgs <= vt:
        return 'cutoff'
    return 'triode' if vds < vgs - vt else 'saturation'


def region_p(vsg, vsd, vt_abs):
    return region_n(vsg, vsd, vt_abs)


def vout_of(vin, vdd, kn, kp, vtn, vtp_abs, iters=200):
    """Static output voltage for a given input: the root of In(vout) = Ip(vout), found by bisection."""
    lo, hi = 0.0, vdd

    def f(vo):
        return i_n(vin, vo, kn, vtn) - i_p(vdd - vin, vdd - vo, kp, vtp_abs)

    for _ in range(iters):
        mid = (lo + hi) / 2.0
        if f(mid) < 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def v_m(vdd, kn, kp, vtn, vtp_abs):
    """Switching threshold from the saturation-current equality: VM = (VTn + r (VDD - |VTp|)) / (1 + r), r = sqrt(kp / kn)."""
    r = math.sqrt(kp / kn)
    return (vtn + r * (vdd - vtp_abs)) / (1.0 + r)


def v_m_numeric(vdd, kn, kp, vtn, vtp_abs):
    """VM from the transfer curve itself: the input at which the output equals the input (bisection on vout(vin) - vin)."""
    lo, hi = vtn, vdd - vtp_abs
    for _ in range(100):
        mid = (lo + hi) / 2.0
        if vout_of(mid, vdd, kn, kp, vtn, vtp_abs) - mid > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def supply_current(vin, vdd, kn, kp, vtn, vtp_abs):
    """Static current drawn from VDD for a given input (equals the nMOS current at the solved output)."""
    vo = vout_of(vin, vdd, kn, kp, vtn, vtp_abs)
    return i_n(vin, vo, kn, vtn)


def gain(vin, vdd, kn, kp, vtn, vtp_abs, h=1e-6):
    a = vout_of(vin - h, vdd, kn, kp, vtn, vtp_abs)
    b = vout_of(vin + h, vdd, kn, kp, vtn, vtp_abs)
    return (b - a) / (2 * h)


def unity_gain_points(vdd, kn, kp, vtn, vtp_abs):
    """(VIL, VIH): the two inputs at which the small-signal gain dVout/dVin equals -1 (VOH = VDD and VOL = 0 for this inverter)."""
    vm = v_m(vdd, kn, kp, vtn, vtp_abs)
    eps = 1e-4
    lo, hi = vtn + 1e-9, vm - eps                      # the gain goes from 0 towards -infinity as vin rises to VM
    for _ in range(100):
        mid = (lo + hi) / 2.0
        if gain(mid, vdd, kn, kp, vtn, vtp_abs) > -1.0:
            lo = mid
        else:
            hi = mid
    vil = (lo + hi) / 2.0
    lo, hi = vm + eps, vdd - vtp_abs - 1e-9           # the gain returns from -infinity towards 0 as vin rises from VM
    for _ in range(100):
        mid = (lo + hi) / 2.0
        if gain(mid, vdd, kn, kp, vtn, vtp_abs) < -1.0:
            lo = mid
        else:
            hi = mid
    vih = (lo + hi) / 2.0
    return vil, vih


def noise_margins(vdd, kn, kp, vtn, vtp_abs):
    vil, vih = unity_gain_points(vdd, kn, kp, vtn, vtp_abs)
    return dict(VIL=vil, VIH=vih, VM=v_m(vdd, kn, kp, vtn, vtp_abs), NML=vil - 0.0, NMH=vdd - vih)


# ====================================================================================== 2. switch-level simulator


class Net:
    """A transistor network. Node and signal names are strings; 'VDD' is the logic-1 source and 'GND' the logic-0 source.
    Every transistor is (kind, gate, a, b) with kind 'n' or 'p'; source and drain are interchangeable (a pass device is bidirectional)."""

    def __init__(self):
        self.fets = []

    def nmos(self, gate, a, b):
        self.fets.append(('n', gate, a, b))
        return self

    def pmos(self, gate, a, b):
        self.fets.append(('p', gate, a, b))
        return self

    def count(self):
        return len(self.fets)

    def merge(self, other):
        self.fets += other.fets
        return self


def _on(kind, gate_value):
    return (kind == 'n' and gate_value == 1) or (kind == 'p' and gate_value == 0)


def solve(net, signals, node, primary=None):
    """Logic state of `node`.

    signals : {name: 0 | 1} for the gate signals and the input pins that are wired to transistor terminals ('VDD' = 1 and 'GND' = 0 are added).
    primary : the names that act as DRIVERS (default: every name in `signals`). A control signal computed earlier from other devices is
              passed in `signals` but is not a driver, so leave it out of `primary`.
    The node is connected through the transistors that are ON; the drivers it can reach decide its state:
        '1' / '0'    a full level: reached through pMOS devices only (for a 1) or nMOS devices only (for a 0), or directly
        '1w' / '0w'  a degraded level (a 1 reached only through some nMOS device, a 0 reached only through some pMOS device)
        'Z'          no driver reachable (high impedance),  'X'  a 0 and a 1 both reachable (contention)
    """
    known = dict(signals)
    known['VDD'], known['GND'] = 1, 0
    drivers = set(primary if primary is not None else signals) | {'VDD', 'GND'}
    on = [(k, a, b) for (k, g, a, b) in net.fets if g in known and _on(k, known[g])]

    def reach(start, kinds):
        seen, stack = {start}, [start]
        while stack:
            x = stack.pop()
            for k, a, b in on:
                if k in kinds and (a == x or b == x):
                    y = b if a == x else a
                    if y not in seen:
                        seen.add(y)
                        stack.append(y)
        return seen

    anyreach = reach(node, ('n', 'p'))
    vals = {known[s] for s in drivers if s in anyreach and s in known}
    if not vals:
        return 'Z'
    if vals == {0, 1}:
        return 'X'
    v = next(iter(vals))
    strong_reach = reach(node, ('p',) if v == 1 else ('n',))
    strong = any(known[s] == v and s in strong_reach for s in drivers if s in known)
    return f'{v}' if strong else f'{v}w'


def evaluate(net, inputs, derived, out):
    """Solve `out` after computing the internal control nodes `derived` (a list in topological order, e.g. the output of an inverter
    that feeds a later gate). Every transistor gate must be known when `out` is solved."""
    sig = dict(inputs)
    for node in derived:
        v = solve(net, sig, node, primary=inputs.keys())
        if v not in ('0', '1'):
            raise ValueError(f'control node {node} is {v} for {inputs}')
        sig[node] = int(v)
    missing = [g for (_, g, _, _) in net.fets if g not in sig and g not in ('VDD', 'GND')]
    if missing:
        raise ValueError(f'unknown gate signals {sorted(set(missing))}')
    return solve(net, sig, out, primary=inputs.keys())


def truth_table(net, inputs, out, derived=(), fixed=None):
    """{input tuple: state of `out`} over all 2^n assignments of the names in `inputs`; `fixed` holds constant extra inputs."""
    res = {}
    for bits in itertools.product((0, 1), repeat=len(inputs)):
        sig = dict(zip(inputs, bits))
        if fixed:
            sig.update(fixed)
        res[bits] = evaluate(net, sig, list(derived), out)
    return res


# ---- static complementary gates from a series/parallel expression.
# expression: 'A' (a leaf: one input) | ('S', e1, e2, ...) series | ('P', e1, e2, ...) parallel.  The expression describes the PULL-DOWN network.


def conduction(expr, values):
    """Conduction function of a series/parallel network of switches that are ON when their input is 1: series = AND, parallel = OR."""
    if isinstance(expr, str):
        return values[expr]
    op, *kids = expr
    vals = [conduction(k, values) for k in kids]
    return int(all(vals)) if op == 'S' else int(any(vals))


def dual(expr):
    """The dual network: series <-> parallel (the topology of the pull-up network)."""
    if isinstance(expr, str):
        return expr
    op, *kids = expr
    return ('P' if op == 'S' else 'S',) + tuple(dual(k) for k in kids)


def leaves(expr):
    if isinstance(expr, str):
        return [expr]
    out = []
    for k in expr[1:]:
        out += leaves(k)
    return out


def _build(net, expr, top, bottom, kind, counter, tag):
    """Instantiate `expr` between nodes `top` and `bottom`; internal nodes are named <tag>m<kind><number>."""
    if isinstance(expr, str):
        (net.nmos if kind == 'n' else net.pmos)(expr, top, bottom)
        return
    op, *kids = expr
    if op == 'P':
        for k in kids:
            _build(net, k, top, bottom, kind, counter, tag)
    else:
        nodes = [top] + [f'{tag}m{kind}{counter[0] + i}' for i in range(len(kids) - 1)] + [bottom]
        counter[0] += len(kids) - 1
        for k, (t, b) in zip(kids, zip(nodes[:-1], nodes[1:])):
            _build(net, k, t, b, kind, counter, tag)


def build_static_gate(pdn, out='OUT', tag=''):
    """A complementary static CMOS gate: the nMOS network `pdn` between `out` and GND and the dual pMOS network between VDD and `out`.
    Use a different `tag` for each gate that is merged into one Net, so that the internal node names stay distinct."""
    net = Net()
    counter = [0]
    _build(net, pdn, out, 'GND', 'n', counter, tag)
    _build(net, dual(pdn), 'VDD', out, 'p', counter, tag)
    return net


def min_paths(expr):
    """The minimal conducting sets of a series/parallel network: each is a tuple of leaf names that are in series on one path."""
    if isinstance(expr, str):
        return [(expr,)]
    op, *kids = expr
    parts = [min_paths(k) for k in kids]
    if op == 'P':
        return [p for ps in parts for p in ps]
    out = [()]
    for ps in parts:
        out = [a + b for a in out for b in ps]
    return out


def worst_resistance(expr, width, r0=1.0):
    """Worst-case resistance when only the weakest conducting path is on (series adds, parallel takes the larger branch).
    `width`: dict leaf -> W/L.  r0 = resistance of a W/L = 1 device of this polarity."""
    if isinstance(expr, str):
        return r0 / width[expr]
    op, *kids = expr
    rs = [worst_resistance(k, width, r0) for k in kids]
    return sum(rs) if op == 'S' else max(rs)


def worst_resistance_by_paths(expr, width, r0=1.0):
    """The same quantity from the enumeration of the minimal conducting paths (an independent check of worst_resistance)."""
    return max(sum(r0 / width[x] for x in path) for path in min_paths(expr))


def best_resistance(expr, width, r0=1.0):
    """Smallest resistance (every branch on): series adds, parallel combines as the reciprocal of the sum of conductances."""
    if isinstance(expr, str):
        return r0 / width[expr]
    op, *kids = expr
    rs = [best_resistance(k, width, r0) for k in kids]
    if op == 'S':
        return sum(rs)
    return 1.0 / sum(1.0 / r for r in rs)


# ====================================================================================== 3. numerical helpers


def rk4(f, y0, t_end, steps):
    """Fixed-step fourth-order Runge-Kutta for dy/dt = f(t, y) (scalar y); returns the list of (t, y)."""
    h = t_end / steps
    t, y = 0.0, y0
    out = [(t, y)]
    for _ in range(steps):
        k1 = f(t, y)
        k2 = f(t + h / 2, y + h * k1 / 2)
        k3 = f(t + h / 2, y + h * k2 / 2)
        k4 = f(t + h, y + h * k3)
        y += h * (k1 + 2 * k2 + 2 * k3 + k4) / 6
        t += h
        out.append((t, y))
    return out


def t_phl_exact(cl, vdd, kn, vtn):
    """Exact square-law time for the nMOS (gate stepped to VDD) to discharge CL from VDD to VDD/2, valid for VTn < VDD/2:
    t = CL / (kn (VDD - VTn)) * [ 2 VTn / (VDD - VTn) + ln(4 (VDD - VTn) / VDD - 1) ]."""
    a = vdd - vtn
    return cl / (kn * a) * (2 * vtn / a + math.log(4 * a / vdd - 1))
