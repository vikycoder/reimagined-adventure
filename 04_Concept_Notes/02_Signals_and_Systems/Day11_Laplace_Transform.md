# Day 11 — Signals and Systems V: The Laplace Transform, Poles and Zeros, and the Frequency Response

**Covers:** from the Fourier transform to the Laplace transform (`s = σ + jω`) · the bilateral and unilateral transforms · the **region of convergence** and what it says (right-sided, left-sided, two-sided, finite duration) · the standard pairs · the properties (shifts, scaling, differentiation and `0⁻`, integration, multiplication by `t`, convolution, periodic signals) · the initial- and final-value theorems and when they fail · the inverse transform by partial fractions (simple, repeated, complex and improper) · LTI systems: differential equation to `H(s)`, zero-input and zero-state response · **poles, zeros, causality and stability** · minimum-phase and all-pass systems · the frequency response from the pole-zero plot · **phase delay and group delay**
**Matches:** Day 11 of `03_Study_Plans/20_Day_Plan_Networks_Signals_Control.md` (Gate-O-Pedia pp. 3.42 – 3.50; the plan notes that group and phase delay are not in the handbook, so they are built here)
**Time:** about 6 hours in total
**Companion:** `Day11_Conceptual_Questions.md`, 20 GATE-style conceptual questions with solutions
**Needs from earlier days:** Day 3 §7 (the s-domain circuit models and the initial- and final-value theorems), Day 8 (convolution, the impulse response, `e^{st}` as an eigenfunction), Day 10 (the Fourier transform, distortion-free transmission, group delay).

> **Why this day matters.** Only **two** past questions in 2019–2026 land directly on this day: **2019 Q5** (the "forced response" of a system with a zero in the right half-plane, 1 mark) and **2020 Q49** (find a pole from a measured steady-state output, 2 marks). Two more that I solved on other days use it: 2026 Q13 (the transform of `u(t − 2) ∗ t u(t)`, Day 8) and 2022 Q23 (a flat magnitude is not a pure delay, Day 10). So the day does not pay for itself in direct marks. It pays through the days after it: **everything in Days 14–19 is this day in another dress.** A transfer function is `H(s)`; stability is "no poles in the right half-plane"; a Bode plot is `H(jω)` read along the imaginary axis; a root locus is the path of the poles; the time-response formulas of Control are inverse Laplace transforms; and the Networks transients of Day 3 are solved in the same s-domain. A student who has this day cold finds those six days much shorter.

Every number in this note is re-checked by `tools/verify_day11.py` (195 checks): the transform pairs and properties are compared with numerical integration at complex values of `s`; each region of convergence is tested by showing where the integral converges and where it explodes; the inverse transforms, step responses and initial-condition problems are compared with an ODE solver; the frequency-response and group-delay claims are tested on simulated signals (an ODE simulation and an FFT filter); and the answers to the two past-year questions are checked against the official keys in `02_Previous_Year_Papers/` (2020 Q49: key 3.95 to 4.05. **2019 Q5: the scanned key reads "D OR A"**, so the verifier checks both options).

## How to use this note

| Step | What | Time |
|---|---|---|
| 1 | Read §1–§2 (the transform and the region of convergence). **Write the ROC rules from memory** | 45 min |
| 2 | Read §3–§4 (pairs, properties). **Do Ex 1–Ex 4 with the solution covered** | 60 min |
| 3 | Read §5 (inverse transforms, initial and final value). **Do Ex 5–Ex 7** | 55 min |
| 4 | Read §6–§7 (`H(s)`, initial conditions, poles, zeros, stability). **Do Ex 8–Ex 9** | 60 min |
| 5 | Read §8–§9 (frequency response, phase and group delay, connections) | 45 min |
| 6 | Do §10: the two past-year questions. Try each one from the paper first | 25 min |
| 7 | Do §11 practice, then read §12 (mistakes) | 40 min |
| 8 | Take the **20 conceptual questions** (timed), then copy §13 onto your Signals formula sheet | 45 min |

---

## 1. From Fourier to Laplace

The Fourier transform of Day 10 needs `∫|x(t)|dt < ∞`. A growing signal such as `e^{2t}u(t)`, and the impulse response of every unstable system, has none. The cure is to multiply by a **convergence factor** `e^{−σt}` before transforming: `∫x(t)e^{−σt}e^{−jωt}dt`. With `s = σ + jω` that is the Laplace transform:

```
bilateral (two-sided):    X(s) = ∫_{−∞}^{∞} x(t) e^{−st} dt
unilateral (one-sided):   X(s) = ∫_{0⁻}^{∞}  x(t) e^{−st} dt
inverse (either):         x(t) = (1/2πj) ∫_{c−j∞}^{c+j∞} X(s) e^{st} ds      (c inside the ROC; in practice use partial fractions, §5)
```

- **Fourier is a slice of Laplace.** `X(jω) = X(s)|_{s = jω}` **provided the `jω` axis lies inside the region of convergence** (§2). Laplace is the Fourier transform of `x(t)e^{−σt}`.
- **Why `0⁻`.** The lower limit `0⁻` means "just before `t = 0`". It lets an impulse at the origin count (`L{δ(t)} = 1`), and it makes `y(0⁻)` the **initial state** of a system: the energy stored before the input acts. (Wikipedia gives the same reading: `0⁻` is shorthand for `lim_{ε→0⁺}∫_{−ε}^{∞}`, so "any point mass located at 0 is entirely captured by the Laplace transform".)
- **Which one to use.** The **unilateral** transform for causal inputs and differential equations with initial conditions (circuits and control: nearly every GATE use). The **bilateral** transform when the question is about the region of convergence, causality, or two-sided signals. The two agree for a signal that is zero for `t < 0`.
- **The eigenfunction argument.** `e^{st}` into an LTI system comes out as `H(s)e^{st}` with `H(s) = ∫h(τ)e^{−sτ}dτ`, wherever that integral converges (Day 8 §6 did the case `s = jω`). So **the transfer function is the Laplace transform of the impulse response**, and convolution `y = x ∗ h` becomes the product `Y(s) = X(s)H(s)`.

---

## 2. The region of convergence (ROC)

The **region of convergence** is the set of `s` for which the integral converges. Because `|e^{−jωt}| = 1`, convergence depends on `σ = Re s` only, so the ROC is always a **vertical strip** (or half-plane, or the whole plane).

**The same algebra can belong to different signals.** Both of these have `X(s) = 1/(s + 1)`:

| Signal | Transform | ROC |
|---|---|---|
| `e^{−t}u(t)` (right-sided) | `1/(s + 1)` | `Re s > −1` |
| `−e^{−t}u(−t)` (left-sided) | `1/(s + 1)` | `Re s < −1` |

so **`X(s)` without its ROC does not determine `x(t)`.**

![the region of convergence for four kinds of signal](figures/d11_roc.png)

**The rules** (each one is a consequence of "convergence depends on `σ` only"):

| Signal | ROC | Example |
|---|---|---|
| Right-sided (zero before some time; **causal** is the case "zero before 0") | a **right half-plane** `Re s > σ₀`, to the right of the rightmost pole (rational `X`) | `e^{−t}u(t)`: `Re s > −1` |
| Left-sided | a **left half-plane** `Re s < σ₀`, to the left of the leftmost pole | `−e^{−t}u(−t)`: `Re s < −1` |
| Two-sided | a **strip** `σ₁ < Re s < σ₂` between two poles (or empty) | `e^{−\|t\|}`: `−1 < Re s < 1` |
| Finite duration and absolutely integrable | the **whole plane** | rectangle on `[0, 1]`, the half-sine of Ex 3 |

1. **The ROC contains no poles.** `X(s)` is infinite at a pole, so the integral cannot converge there. For a rational `X(s)` the edges of the ROC are poles (or `±∞`).
2. **The `jω` axis is in the ROC ⇔ the Fourier transform exists** (the signal is absolutely integrable), and then `X(jω) = X(s)|_{s = jω}`.
3. **A growing signal can have a Laplace transform but no Fourier transform.** `e^{2t}u(t) ↔ 1/(s − 2)` for `Re s > 2`, and the `jω` axis is outside that region.
4. **Time reversal** flips the ROC: `x(−t) ↔ X(−s)`. For example `e^{t}u(−t) ↔ 1/(1 − s)` for `Re s < 1`.
5. **A sum.** The ROC of `x₁ + x₂` contains the intersection of the two ROCs, and it **can be larger** when a pole cancels: `e^{−t}u(t) − e^{−t}u(t − 1)` is the finite pulse `e^{−t}` on `[0, 1)`, with `X(s) = (1 − e^{−(s+1)})/(s + 1)`. The pole at `s = −1` is removable (the numerator vanishes there), so the ROC is the whole plane, although each term alone needs `Re s > −1`.
6. **The unilateral transform always converges on a right half-plane** (the signal before `0` is thrown away, so only the growth for `t > 0` matters). Its ROC therefore carries no information, and is usually not quoted.

### One algebraic `X(s)`, several signals

Take `X(s) = 1/((s + 1)(s + 2)(s² + 2s + 5))`, with poles at `−2`, `−1` and `−1 ± 2j`. Recipe:

> **A pole to the LEFT of the ROC contributes a right-sided term `r e^{pt}u(t)`. A pole to the RIGHT of the ROC contributes a left-sided term `−r e^{pt}u(−t)`.** (`r` is the residue.)

The boundaries of the possible ROCs are the vertical lines through the poles. Poles with the same real part share a line, so

**number of ROCs = (number of DISTINCT real parts among the poles) + 1.**

Here the real parts are `−2` and `−1` (the pole at `−1` and the pair `−1 ± 2j` share the line `Re s = −1`), so there are **3 ROCs** and three different signals: `Re s < −2` (left-sided), `−2 < Re s < −1` (two-sided), `Re s > −1` (right-sided, causal). Counting every pole (5 ROCs) or counting a conjugate pair once (4) is wrong. The `jω` axis (`Re s = 0`) lies in the region `Re s > −1`, so **only the right-sided signal has a Fourier transform**; the other two grow as `t → −∞` and are not absolutely integrable.

---

## 3. The standard pairs

Unilateral pairs (each signal is multiplied by `u(t)`), with their regions of convergence. `a` and `ω₀` are real.

| Signal | `X(s)` | ROC |
|---|---|---|
| `δ(t)` | `1` | whole plane |
| `δ(t − t₀)`, `t₀ ≥ 0` | `e^{−st₀}` | whole plane |
| `u(t)` | `1/s` | `Re s > 0` |
| `t·u(t)` (ramp) | `1/s²` | `Re s > 0` |
| `tⁿ·u(t)` | `n!/s^{n+1}` | `Re s > 0` |
| `e^{−at}u(t)` | `1/(s + a)` | `Re s > −a` |
| `t e^{−at}u(t)` | `1/(s + a)²` | `Re s > −a` |
| `tⁿe^{−at}u(t)` | `n!/(s + a)^{n+1}` | `Re s > −a` |
| `cos ω₀t · u(t)` | `s/(s² + ω₀²)` | `Re s > 0` |
| `sin ω₀t · u(t)` | `ω₀/(s² + ω₀²)` | `Re s > 0` |
| `e^{−at}cos ω₀t · u(t)` | `(s + a)/((s + a)² + ω₀²)` | `Re s > −a` |
| `e^{−at}sin ω₀t · u(t)` | `ω₀/((s + a)² + ω₀²)` | `Re s > −a` |
| `−e^{−at}u(−t)` (left-sided) | `1/(s + a)` | `Re s < −a` |
| `e^{−a\|t\|}` (bilateral) | `2a/(a² − s²)` | `−a < Re s < a` |

- **Each factor `1/s` is an integration**: `u, t u, t²u/2 ↔ 1/s, 1/s², 1/s³`.
- **A pole at `−a` gives `e^{−at}`.** A complex pair `−a ± jω₀` gives `e^{−at}` times a sinusoid of frequency `ω₀`. The position of the poles is the time behaviour (§7).
- On the `jω` axis the pairs reduce to the Day 10 pairs: `e^{−a|t|} ↔ 2a/(a² + ω²)`, `e^{−at}u(t) ↔ 1/(a + jω)`. The step `u(t)` is the exception: its pole is **on** the axis, and its Fourier transform carries the extra impulse `πδ(ω)` (Day 10 §2).

---

## 4. Properties

Unilateral transform, `x(t) ↔ X(s)`, unless the table says otherwise.

| Property | Time domain | `s`-domain |
|---|---|---|
| Linearity | `αx + βy` | `αX + βY` (ROC contains the intersection) |
| Time shift (delay, `t₀ ≥ 0`) | `x(t − t₀)u(t − t₀)` | `e^{−st₀}X(s)` |
| Shift in `s` (multiplication by an exponential) | `e^{s₀t}x(t)` | `X(s − s₀)` (ROC shifted by `Re s₀`) |
| Scaling (`a > 0`) | `x(at)` | `(1/a)X(s/a)` |
| First derivative | `dx/dt` | `sX(s) − x(0⁻)` |
| Second derivative | `d²x/dt²` | `s²X(s) − s x(0⁻) − x′(0⁻)` |
| Integral | `∫_{0⁻}^{t}x(τ)dτ` | `X(s)/s` |
| Multiplication by `t` | `t·x(t)` | `−dX/ds` |
| Convolution | `x ∗ h` | `X(s)H(s)` (ROC contains the intersection) |
| Periodic signal, period `T` | `x(t)` with first period `x₁(t)` | `X₁(s)/(1 − e^{−sT})` |
| Time reversal (bilateral) | `x(−t)` | `X(−s)` (ROC reflected) |
| Initial value | `x(0⁺)` | `lim_{s→∞} sX(s)` (§5) |
| Final value | `x(∞)` | `lim_{s→0} sX(s)` (§5) |

For the **bilateral** transform the derivative rule is simply `dx/dt ↔ sX(s)`: there is no initial condition, because the signal has no beginning.

### Two points that cost marks

**(1) Use `0⁻` in the derivative rule, not `0⁺`.** Take `x(t) = e^{−t}u(t)`, which jumps from 0 to 1 at the origin. Its derivative contains an impulse: `x′ = −e^{−t}u(t) + δ(t)`, so

`L{x′} = −1/(s + 1) + 1 = s/(s + 1) = sX(s) − x(0⁻)`, with `x(0⁻) = 0`.

With `x(0⁺) = 1` you would get `sX − 1 = −1/(s + 1)` and **lose the impulse**. The differentiation rule takes `0⁻`; the initial-value theorem of §5 returns `0⁺`.

**(2) The shift rule needs the delayed step.** `x(t − t₀)u(t − t₀)` has the transform `e^{−st₀}X(s)`. The signal `x(t − t₀)u(t)` does not (Ex 1).

### Ex 1 · Shift and power (2026 Q13)

`x(t) = u(t − 2) ∗ t u(t)`. The convolution is `∫₀^{t−2} τ dτ = (t − 2)²/2` for `t ≥ 2`. Using the convolution rule directly, `X(s) = e^{−2s}·(1/s)·(1/s²) =` **`e^{−2s}/s³`** (this is option D of 2026 Q13, Day 8 §7). The same result from the shift rule: `t²u(t)/2 ↔ 1/s³`, delayed by 2.

### Ex 2 · Multiplication by `t`

`x(t) = t e^{−t}cos 2t · u(t)`. Start from `e^{−t}cos 2t · u ↔ (s + 1)/((s + 1)² + 4)`, then `t·x ↔ −d/ds`:

`−d/ds [(s + 1)/D] = −[D − 2(s + 1)²]/D² = ((s + 1)² − 4)/D²`, with `D = (s + 1)² + 4`.

Answer: **`((s + 1)² − 4)/((s + 1)² + 4)²`**. (The sign matters: `+dX/ds` would have the opposite sign.)

### Ex 3 · A finite pulse (whole-plane ROC)

`x(t) = sin(πt)[u(t) − u(t − 1)]`, one half-cycle of a sine. Since `sin π(t − 1) = −sin πt`, it equals `sin πt · u(t) + sin π(t − 1) · u(t − 1)`, so

`X(s) = π/(s² + π²) · (1 + e^{−s}) =` **`π(1 + e^{−s})/(s² + π²)`**.

The denominator vanishes at `s = ±jπ`, and so does `1 + e^{−s}` (at `s = jπ`: `1 + e^{−jπ} = 0`). The poles cancel, as they must for a finite-duration signal, and the ROC is the whole plane.

### Ex 4 · A periodic signal

A square wave of period `T = 2`, equal to 1 on `[0, 1)` and 0 on `[1, 2)`. The first period has `X₁(s) = (1 − e^{−s})/s`, so

`X(s) = X₁/(1 − e^{−2s}) = (1 − e^{−s})/(s(1 − e^{−s})(1 + e^{−s})) =` **`1/(s(1 + e^{−s}))`**.

---

## 5. The inverse transform, and the initial- and final-value theorems

### Partial fractions

For a rational `X(s) = N(s)/D(s)`:

1. **If `deg N ≥ deg D`**, divide first. The polynomial part is **impulses** (a constant gives `kδ(t)`, an `s` gives `δ′(t)`, and so on). Only the proper remainder goes to step 2.
2. **Factor `D(s)`** and expand:
   - a simple pole `p`: `r/(s − p)`, with `r = lim_{s→p}(s − p)X(s)` (the **residue**);
   - a repeated pole of order `m`: `r₁/(s − p) + r₂/(s − p)² + … + r_m/(s − p)^m`, where `r_m = lim (s − p)^m X(s)` and the others come from derivatives (or from matching the large-`s` behaviour);
   - a complex pair: keep it as one term `(As + B)/((s + a)² + ω₀²)`; write the numerator as `A(s + a) + (B − aA)` and use the damped cosine and sine pairs.
3. **Invert term by term with the table, and let the ROC decide the sidedness**: the recipe of §2 (pole to the left of the ROC: right-sided; to the right: left-sided). For a causal signal every term is right-sided.

**A free coefficient.** If `X(s)` decays like `1/s²` or faster (`deg D − deg N ≥ 2`), the coefficients of the first-order terms `r/(s − p)` add up to zero, because each contributes `r/s` at large `s`. That gives one coefficient without any algebra (used in Ex 5).

### Ex 5 · Repeated pole

`X(s) = (s + 5)/(s(s + 1)²) = 5/s + A/(s + 1) + B/(s + 1)²`.

- `5 = lim s·X = (0 + 5)/1`.
- `B = lim (s + 1)²X = (−1 + 5)/(−1) = −4`.
- `X` decays like `1/s²`, so the `1/s` coefficients sum to zero: `5 + A = 0`, `A = −5`.

`x(t) =` **`5 − 5e^{−t} − 4te^{−t}`** for `t ≥ 0`. Checks: `x(0⁺) = 0` and `lim s·X = lim (s + 5)/(s + 1)² = 0` ✓. `x(∞) = 5` and `lim_{s→0} (s + 5)/(s + 1)² = 5` ✓.

### Ex 6 · An improper `X(s)`

`X(s) = (s² + 3s + 3)/((s + 1)(s + 2))`. Divide: `s² + 3s + 3 = 1·(s² + 3s + 2) + 1`, so

`X = 1 + 1/((s + 1)(s + 2)) = 1 + 1/(s + 1) − 1/(s + 2)`, and `x(t) =` **`δ(t) + e^{−t}u(t) − e^{−2t}u(t)`**.

The constant 1 is the impulse. (A numerical package that returns only the "response for `t > 0`" leaves the impulse out.)

### Ex 7 · Complex poles

`X(s) = (2s + 3)/((s + 1)² + 4)`. Write the numerator as `2(s + 1) + 1`:

`X = 2(s + 1)/((s + 1)² + 4) + (1/2)·2/((s + 1)² + 4)`, so `x(t) =` **`e^{−t}(2cos 2t + ½ sin 2t)`**.

### The ROC decides: the same `X(s)`, two signals

`X(s) = (3s + 5)/((s + 1)²(s + 2)) = 1/(s + 1) + 2/(s + 1)² − 1/(s + 2)` (check: `(s + 1)(s + 2) + 2(s + 2) − (s + 1)² = 3s + 5`).

- **ROC `Re s > −1`** (right-sided, all poles to the left): `x(t) = (e^{−t} + 2te^{−t} − e^{−2t})u(t)`.
- **ROC `−2 < Re s < −1`** (the pole at `−2` is to the left, the double pole at `−1` to the right): `x(t) = −(e^{−t} + 2te^{−t})u(−t) − e^{−2t}u(t)`.

(These are practice problems P1 and P2.)

### The initial- and final-value theorems

```
initial value:   x(0⁺) = lim_{s→∞} s X(s)         if X(s) is STRICTLY proper (deg N < deg D)
final value:     x(∞)  = lim_{s→0}  s X(s)         if every pole of sX(s) is in the OPEN left half-plane
```

- **Cancel common factors first**: a cancelled pole does not exist.
- **Initial value.** It returns `x(0⁺)`, the value just *after* the origin. If `X(s)` is not strictly proper, its polynomial part is impulses at the origin (Ex 6), which have no value at `0⁺`: apply the theorem to the proper remainder. For `X = (4s + 3)/(s(s + 2))`: `lim (4s + 3)/(s + 2) = 4`.
- **Final value.** It needs `x(t)` to *have* a limit. The test is on the poles of `sX(s)`: none on the `jω` axis (except the single pole of `X` at the origin, which `s` cancels) and none in the right half-plane. Wikipedia states it as: every pole of `F(s)` is in the open left half-plane or at the origin, with at most one at the origin. For `X = (s + 3)/(s(s + 1)(s + 2))`: `lim_{s→0} (s + 3)/((s + 1)(s + 2)) = 3/2`.
- **When the final-value theorem fails** (the limit of `sX(s)` exists and is wrong or meaningless):

| `x(t)` | `X(s)` | `lim_{s→0} sX` | What `x(t)` really does |
|---|---|---|---|
| `sin t` | `1/(s² + 1)` | `0` | oscillates forever: no limit |
| `eᵗ` | `1/(s − 1)` | `0` | grows without bound |
| `t` (ramp) | `1/s²` | `∞` | grows without bound |
| decaying term plus a tone (practice P3b) | `(s + 3)/((s + 1)(s² + 4))` | `0` | keeps oscillating at 2 rad/s with amplitude 0.806 |

The oscillating rows are the dangerous ones: the answer `0` looks reasonable, and the theorem's condition (no poles of `sX(s)` on the `jω` axis) is the only warning.

---
## 6. LTI systems: from a differential equation to `H(s)`

A causal LTI system described by a linear differential equation with constant coefficients,

`a_N y^{(N)} + … + a₁y′ + a₀y = b_M x^{(M)} + … + b₁x′ + b₀x`,

becomes algebra after transforming with **zero initial conditions**: `A(s)Y(s) = B(s)X(s)`, so

```
H(s) = Y(s)/X(s) = B(s)/A(s)          (replace d/dt by s;  H(s) is the transform of h(t))
```

Cascade: `H₁H₂`. Parallel: `H₁ + H₂`. Feedback: `H/(1 + HF)` (Day 14).

### Ex 8 · Reading `H` and `h` off an equation

`y″ + 5y′ + 6y = x′ + 4x` gives `H(s) = (s + 4)/(s² + 5s + 6) = (s + 4)/((s + 2)(s + 3)) = 2/(s + 2) − 1/(s + 3)`, so

`h(t) =` **`(2e^{−2t} − e^{−3t})u(t)`**. The DC gain is `H(0) = 4/6 = 2/3`: a constant input of 1 gives a constant output of `2/3` once the transient has died.

### Initial conditions: zero-input plus zero-state

`H(s)` describes the system **at rest**. With a non-zero initial state `y(0⁻), y′(0⁻), …` the transform of the equation contains extra terms (from the derivative rules of §4), and

```
y(t) = y_zi(t)    +    y_zs(t)
       from the        from the input,
       initial state   with the system at rest   (= h ∗ x;  Y_zs = H·X)
```

A second split, by *whose pole it is*: **natural** response (the terms at the poles of the system, the roots of `A(s)`, whatever the input) and **forced** response (the terms at the poles of the input). The zero-input response is entirely natural; the zero-state response is natural plus forced. (Some books call the whole zero-state response "forced"; see 2019 Q5 in §10.)

### Ex 9 · A second-order equation with initial conditions

`y″ + 3y′ + 2y = u(t)`, with `y(0⁻) = 1` and `y′(0⁻) = 0`. Transform (`L{y″} = s²Y − s·y(0⁻) − y′(0⁻)`, `L{y′} = sY − y(0⁻)`):

`s²Y − s + 3(sY − 1) + 2Y = 1/s`, so `(s² + 3s + 2)Y = s + 3 + 1/s`, and

`Y(s) = (s² + 3s + 1)/(s(s + 1)(s + 2))`. Split the right-hand side into its two sources:

- zero-input: `(s + 3)/((s + 1)(s + 2)) = 2/(s + 1) − 1/(s + 2)`, so `y_zi = 2e^{−t} − e^{−2t}`;
- zero-state: `1/(s(s + 1)(s + 2)) = (1/2)/s − 1/(s + 1) + (1/2)/(s + 2)`, so `y_zs = ½ − e^{−t} + ½e^{−2t}`.

Total: **`y(t) = ½ + e^{−t} − ½e^{−2t}`**. Natural part (poles `−1`, `−2`): `e^{−t} − ½e^{−2t}`. Forced part (the pole of `u` at 0): `½`. Check: `y(0⁺) = ½ + 1 − ½ = 1 = y(0⁻)`: the input has no impulse, so the output is continuous.

![zero-input plus zero-state, natural plus forced](figures/d11_zi_zs.png)

---

## 7. Poles, zeros, causality and stability

Write `H(s) = K (s − z₁)…(s − z_M) / ((s − p₁)…(s − p_N))`. The **poles** `p_i` are where `H` is infinite, the **zeros** `z_i` where it vanishes.

### The ROC decides causality and stability, not the formula

`H(s) = 1/((s + 1)(s − 2))` has three possible ROCs, and so three different systems:

![three ROCs of the same H(s): causal and unstable, non-causal and stable, anti-causal and unstable](figures/d11_three_rocs.png)

| ROC | `h(t)` | Causal? | Stable? |
|---|---|---|---|
| `Re s > 2` | `(e^{2t} − e^{−t})u(t)/3` | yes | **no**: `e^{2t}` grows |
| `−1 < Re s < 2` | `−e^{−t}u(t)/3 − e^{2t}u(−t)/3` | **no** | **yes**: `∫\|h\| = 1/3 + 1/6 = 1/2` |
| `Re s < −1` | `(e^{−t} − e^{2t})u(−t)/3` | no (anti-causal) | no |

**The rules**

- **Causal** ⇔ `h(t) = 0` for `t < 0` ⇔ (for rational `H`) the ROC is a right half-plane, **to the right of the rightmost pole**. For a non-rational `H` this is not enough: `e^{sT}` (`T > 0`, a pure *advance*) converges everywhere and is not causal.
- **BIBO stable** ⇔ `∫|h(t)|dt < ∞` ⇔ **the `jω` axis is inside the ROC**.
- **Causal and stable (rational `H`)** ⇔ **all poles in the open left half-plane** (strictly left; the ROC `Re s > σ_max` must contain `σ = 0`, so `σ_max < 0`).
- A **stable but non-causal** system has its ROC between poles on **both sides** of the axis (the middle row above). "Stable ⇔ all poles in the left half-plane" is true **only for causal systems**.

### What each pole position does

![impulse response for each pole position](figures/d11_pole_locations.png)

| Pole(s) | `h(t)` | Behaviour | BIBO stable? |
|---|---|---|---|
| real, left half-plane (`−a`) | `e^{−at}` | decays | **yes** |
| at the origin | `u(t)` (integrator `1/s`) | constant; a step input gives a ramp | no (marginal) |
| real, right half-plane | `e^{at}` | grows | no |
| complex pair, left half-plane (`−a ± jb`) | `e^{−at}sin bt` | damped oscillation | **yes** |
| complex pair **on** the `jω` axis (`±jb`) | `sin bt` | sustained oscillation; the input `sin bt` makes the output grow like `t` (resonance) | no (marginal) |
| complex pair, right half-plane | `e^{at}sin bt` | growing oscillation | no |
| **repeated** pole at the origin | `t·u(t)` | ramp | no |
| **repeated** pair on the axis (`1/(s² + b²)²`) | `(sin bt − bt cos bt)/(2b³)` | oscillation growing like `t` | no |

- **Marginal stability** (control books): simple poles on the `jω` axis and none in the right half-plane. The impulse response stays bounded, but the system is **not BIBO stable**: the integrator `1/s` with input `u(t)` gives `y = t`, and `1/(s² + 4)` with input `sin 2t` gives a response that grows like `t/4`.
- A **repeated** pole on the axis is unstable even for the impulse response (`t` or `t·sin bt` grows).
- The **speed** of the decay is set by the real part: `e^{−at}` has time constant `1/a`; the **oscillation frequency** is the imaginary part.

### Zeros

Zeros do **not** change stability or the natural modes. They change how the modes are *weighted* and the shape of the frequency response:

- a zero **at the origin** blocks DC (`H = s` is the differentiator: `|H(jω)| = ω`, phase `+90°`);
- a zero **on the `jω` axis** at `±jω₀` gives `H(jω₀) = 0`: a perfect **notch** at that frequency. `(s² + 9)/(s² + 3s + 9)` removes a 3 rad/s tone exactly;
- a zero in the **right half-plane** makes the system **non-minimum-phase** (below).

### Minimum-phase and all-pass systems

- A causal, stable system is **minimum-phase** when its inverse is also causal and stable: **all poles and all zeros in the open left half-plane**.
- Every rational `H` factors as `H = H_min · H_ap`, where `H_ap` is an **all-pass** section that moves each right-half-plane zero `+b` to `−b` without changing the magnitude: the factor `(b − s)/(b + s)`.
- **All-pass** `(a − s)/(a + s)`: `|H(jω)| = 1` at every frequency, phase `−2arctan(ω/a)` (`0°` at DC, `−90°` at `ω = a`, `−180°` at high frequency), and a zero at `+a` mirroring the pole at `−a`.
- **Same magnitude, more lag.** Among all systems with a given `|H(jω)|`, the minimum-phase one has the **least phase lag and the least group delay**; the non-minimum-phase version adds the all-pass lag on top. In the time domain an all-pass section changes the waveform even though it changes no amplitude: the step response of `(2 − s)/(2 + s)` is `1 − 2e^{−2t}`, which **starts at −1** and ends at `+1`.
- **The step response of a right-half-plane zero starts the wrong way** (an *undershoot*). The system of 2019 Q5, `G = (3 − s)/((s + 1)(s + 3))`, is `[1/(s + 1)] · [(3 − s)/(3 + s)]`: a minimum-phase first-order lag times an all-pass. Its step response dips to `−0.0887` before settling at 1 (§10).

---

## 8. The frequency response, phase delay and group delay

### `H(jω)` is `H(s)` on the imaginary axis

For a **stable** system, `H(jω) = H(s)|_{s = jω}` is the Fourier transform of `h`, and for the input `A cos(ω₀t + φ)` the output, once the transient has died, is

```
y_ss(t) = A |H(jω₀)| cos(ω₀t + φ + ∠H(jω₀))
```

(For an unstable system `H(jω)` is just a number: the transient grows and there is no steady state.)

![log of |H(s)| over the s-plane and along the jω axis](figures/d11_landscape.png)

The picture shows `|H(s)|` as a landscape over the `s`-plane: **poles are peaks**, **zeros are pits**, and the frequency response is the height along the `jω` axis. Here the zeros sit *on* the axis at `±2j`, so the response touches zero there.

### Reading `|H|` and `∠H` from the pole-zero plot

With `s = jω`, each factor `(jω − z)` or `(jω − p)` is a **vector from the zero or pole to the point `jω`**:

```
|H(jω)| = |K| · (product of distances to the zeros) / (product of distances to the poles)
∠H(jω)  = (sum of the angles of the zero vectors) − (sum of the angles of the pole vectors)    (+π if K < 0)
```

### Ex 10 · The geometry at one frequency

`H(s) = 2(s + 1)/((s + 2)(s + 5))` at `ω = 3`:

- distances: to the zero `−1`: `√10`; to the poles `−2` and `−5`: `√13` and `√34`;
- `|H(j3)| = 2√10/(√13·√34) =` **0.301**;
- angles: zero `71.57°`, poles `56.31°` and `30.96°`, so `∠H(j3) = 71.57° − 56.31° − 30.96° =` **−15.7°** (`−0.274` rad).

![vectors from the zero and poles to the point j3](figures/d11_polezero_geometry.png)

Rules of thumb: a pole close to the axis makes a **peak** in `|H|` near its frequency; a zero close to the axis makes a **dip**; far from the axis a pole or zero only changes the response gently.

### Phase delay and group delay

Write `H(jω) = |H|e^{jφ(ω)}`. Two different delays are defined:

```
phase delay    τ_p(ω) = −φ(ω)/ω          the delay of a single sinusoid (the carrier)
group delay    τ_g(ω) = −dφ/dω           the delay of the ENVELOPE of a narrow-band signal around ω
```

(Wikipedia, in the words of its page on the subject: the phase delay is "the negative of the phase shift at each frequency divided by the value of that frequency", the group delay "the negative derivative of phase shift with respect to frequency", and "the envelope of the sinusoid is delayed in time by the group delay".)

- For a **pure delay** `e^{−sT}`, `φ = −ωT`, so **both are `T`**. Exactly the linear-phase, flat-magnitude case of distortion-free transmission (Day 10 §5). For any other phase they **differ**.
- **Group delay of a rational `H`**, term by term: a left-half-plane pole `−a` contributes `a/(a² + ω²)`; a **right**-half-plane zero `+b` contributes `b/(b² + ω²)`; a left-half-plane zero `−b` contributes `−b/(b² + ω²)` (negative!). Group delays **add in a cascade**, because phases add.
- **First-order all-pass** `(a − s)/(a + s)`: `φ = −2arctan(ω/a)`, `τ_g = 2a/(a² + ω²)`, always positive, largest (`2/a`) at DC. At `ω = a`: phase `−90°`, `τ_g = 1/a`, but `τ_p = (π/2)/a`, which is **`π/2` times larger**.
- **First-order low-pass** `1/(1 + s)`: `τ_g = 1/(1 + ω²)`. At `ω = 1`: `τ_g = 0.5 s`, `τ_p = arctan(1)/1 = 0.785 s`.

![all-pass: flat magnitude, two different delays, envelope and carrier](figures/d11_group_delay.png)

**The experiment behind the definitions.** A narrow-band pulse `e^{−t²/72}cos 2t` goes through `(2 − s)/(2 + s)`. Its **envelope** arrives `0.500 s` late (the group delay at 2 rad/s), while its **carrier** is shifted by `−π/2` (a delay of `0.785 s`): in the bottom-left panel the red envelope sits `0.5 s` to the right of the blue one, and in the bottom-right the carrier moves by a quarter of a cycle. Through `1/(1 + s)` with a 1 rad/s carrier the same experiment gives an envelope delay of `0.502 s` and a carrier shift of `−0.783` rad (`−π/4 = −0.785`).

**Non-minimum-phase, more lag.** For `G = (3 − s)/((s + 1)(s + 3))` and the minimum-phase `1/(s + 1)` the **magnitudes are identical** and the phases differ by the all-pass lag `−2arctan(ω/3)`: an extra `−90°` at `ω = 3`. At `ω = 10` the lag of `G` is `−arctan 10 − 2arctan(10/3) = −4.03 rad = −231°`, past `−180°`, against `−84°` for `1/(s + 1)`. The group delay is larger at every frequency, by `6/(9 + ω²)`. This is why a right-half-plane zero is dangerous in a feedback loop (Days 17–19): it costs phase without giving any attenuation.

---

## 9. How this day connects to the rest of the syllabus

- **Fourier (Day 10).** `X(jω) = X(s)|_{s = jω}` when the axis is in the ROC. Poles **on** the axis give impulses in the Fourier transform (`u(t)`, `cos ω₀t`), and growing signals have no Fourier transform at all.
- **Circuits (Day 3 §7).** The s-domain circuit is §6 applied to `R`, `L` and `C`: `sL` in series with a source `L·i(0⁻)`, `1/(sC)` in series with `v(0⁻)/s`. The initial-condition terms are exactly the zero-input part of §6, and the poles of the circuit's `H(s)` are its natural frequencies.
- **Z-transform (Day 12).** The same program for sequences: `X(z) = Σx[n]z^{−n}`, with ROCs that are rings instead of strips. The `jω` axis becomes the unit circle, and "left half-plane" becomes "inside the unit circle".
- **Control (Days 14–19).** A closed loop has `T = G/(1 + GF)`, whose poles are the roots of `1 + GF = 0`. Routh–Hurwitz (Day 16) tests "all poles in the open left half-plane" without finding them. The root locus (Day 17) follows the poles as a gain varies. Bode and Nyquist (Day 18) plot `H(jω)` from §8. The time responses of first- and second-order systems (Day 15) are the inverse transforms of §5 applied to `1/(τs + 1)` and `ω_n²/(s² + 2ζω_n s + ω_n²)`. State-space (Day 19) has `(sI − A)^{−1}` in place of `H`.

---

## 10. Past-year questions (all solved, all consistent with the official keys)

Papers and keys: `02_Previous_Year_Papers/<year>/`. **Try each question from the paper first.**

| # | Question | Marks | Official answer | Concept it tests |
|---|---|---|---|---|
| 1 | 2019 Q5 (MCQ) | 1 | **D OR A** (both accepted) | "Forced response" of a system with a right-half-plane zero |
| 2 | 2020 Q49 (NAT) | 2 | 3.95 to 4.05 | Steady-state sinusoidal response: amplitude fixes the pole |

Questions that belong to other days but use this day's tools: **2026 Q13** (the transform of `u(t − 2) ∗ t u(t)`; Ex 1 here and Day 8 §7), **2022 Q23** (a flat magnitude is not a pure delay; Day 10 §5 and §8 here). The transient questions of Networks that use the s-domain are in Day 3 §8. Control questions (Days 14–19) use §6–§8 throughout.

### 2019 Q5: the forced response of a system with a zero at +3
Let `Y(s)` be the unit-step response of a causal system with `G(s) = (3 − s)/((s + 1)(s + 3))`, that is `Y(s) = G(s)/s`. The forced response of the system is (A) `u(t) − 2e^{−t}u(t) + e^{−3t}u(t)`, (B) `2u(t) − 2e^{−t}u(t) + e^{−3t}u(t)`, (C) `2u(t)`, (D) `u(t)`.

![2019 Q5: the step response and its parts](figures/d11_pyq_2019q5.png)

Expand `Y(s) = (3 − s)/(s(s + 1)(s + 3))`. The residues are `3/(1·3) = 1` at `s = 0`, `(3 + 1)/((−1)(2)) = −2` at `s = −1`, and `(3 + 3)/((−3)(−2)) = 1` at `s = −3`:

`Y(s) = 1/s − 2/(s + 1) + 1/(s + 3)`, so `y(t) = u(t) − 2e^{−t}u(t) + e^{−3t}u(t)`: that is option (A).

The pole of `Y` at `s = 0` comes from the **input** (the step): its term is the **forced** (particular, steady-state) response `G(0)u(t) = u(t)`, option (D). The poles at `−1` and `−3` come from the **system** and give the natural response `−2e^{−t} + e^{−3t}`.

**Why the key says "D OR A".** The phrase *forced response* is used in two ways. In one convention it is the part of the response that has the shape of the input (the particular solution), here `u(t)`, option (D). In the other it is the whole response to the input with the system initially at rest (the zero-state response, as opposed to the zero-input response), here the whole of option (A). The official key accepts both, so either letter earns the mark. (B) starts at 1 and ends at 2, and (C) is `2u(t)`: neither is the response or a part of it, because `G(0) = 3/3 = 1`, not 2. The right-half-plane zero at `+3` makes the response dip first: `y′(0⁺) = 2 − 3 = −1`, with a minimum of `−0.0887` at `t = ln(1.5)/2 = 0.203 s`.

### 2020 Q49: find the pole from a measured steady state
A system with `G(s) = 1/((s + 1)(s + a))`, `a > 0`, is subjected to the input `5cos 3t`. The steady-state output is `(1/√10)cos(3t − 1.892)`. The value of `a` is ______.

![2020 Q49: the frequency response and the simulated output](figures/d11_pyq_2020q49.png)

Both poles (`−1` and `−a`) are in the left half-plane, so the transients die out and the output is `5|G(j3)|cos(3t + ∠G(j3))`. The amplitude condition:

`|G(j3)| = 1/(|j3 + 1|·|j3 + a|) = 1/(√10·√(9 + a²))`, and `5|G(j3)| = 1/√10` gives `√(9 + a²) = 5`, so `a² = 16` and **`a = 4`**.

Check with the phase: `∠G(j3) = −arctan 3 − arctan(3/4) = −71.57° − 36.87° = −108.43° = −1.8925 rad`, matching the printed `−1.892`. (The printed phase alone, `a = 3/tan(1.892 − arctan 3) = 4.005`, also lies inside the official range, but it is sensitive to the rounding of `1.892`; the amplitude is the cleaner route.) The verifier also simulates the differential equation with input `5cos 3t` and measures the steady state: amplitude `1/√10`, phase `−1.8925`. The trap: forgetting the input amplitude 5 gives `9 + a² = 1`, which has no real solution.

---
## 11. Practice (answers at the end of this section)

**P1 · An inverse transform.** `X(s) = (3s + 5)/((s + 1)²(s + 2))` with ROC `Re s > −1`. Find `x(t)`, and check `x(0⁺)` with the initial-value theorem.

**P2 · The same `X(s)`, a different ROC.** `−2 < Re s < −1`. Find `x(t)`, and say whether it has a Fourier transform.

**P3 · Initial and final values.** (a) `X(s) = (2s + 1)/(s(s + 2))`. Find `x(0⁺)` and `x(∞)` from the theorems, then `x(t)`. (b) `X(s) = (s + 3)/((s + 1)(s² + 4))`. Can the final-value theorem be used? What does `x(t)` do?

**P4 · Initial conditions.** `y″ + 4y′ + 3y = 6u(t)` with `y(0⁻) = 2` and `y′(0⁻) = 0`. Find `y(t)`, and explain the result.

**P5 · A sinusoid through a first-order system.** `H(s) = 10/(s + 10)`, input `3 sin 10t`. Find the steady-state output.

**P6 · An all-pass system.** `H(s) = (2 − s)/(2 + s)`. (a) Find `|H(jω)|`. (b) Find the group delay at `ω = 2`. (c) Find the unit-step response and `y(0⁺)`.

<details>
<summary><b>Answers</b></summary>

- **P1:** `X = A/(s + 1) + B/(s + 1)² + C/(s + 2)` with `C = (3(−2) + 5)/(−2 + 1)² = −1`, `B = (3(−1) + 5)/(−1 + 2) = 2`, and `A + C = 0` (the `1/s` terms cancel because `X` decays like `1/s²`), so `A = 1`. Hence **`x(t) = (e^{−t} + 2te^{−t} − e^{−2t})u(t)`**. `x(0⁺) = 1 + 0 − 1 = 0`, and the theorem gives `lim s(3s + 5)/((s + 1)²(s + 2)) = 0` (degree 2 over degree 3) ✓.
- **P2:** the pole at `−2` is to the **left** of the ROC (right-sided term); the double pole at `−1` is to the **right** (left-sided terms): **`x(t) = −(e^{−t} + 2te^{−t})u(−t) − e^{−2t}u(t)`**. It has **no Fourier transform**: the `jω` axis is not in the ROC, and the left-sided part grows as `t → −∞`. (At `t = 1`, `x = −e^{−2} = −0.135`, against `0.968` for P1: a different signal from the same algebra.)
- **P3:** (a) `x(0⁺) = lim (2s + 1)/(s + 2) =` **2**; the pole of `sX = (2s + 1)/(s + 2)` is at `−2`, so the final-value theorem applies: `x(∞) = lim_{s→0}(2s + 1)/(s + 2) =` **1/2**. Partial fractions `½/s + (3/2)/(s + 2)` give **`x(t) = ½ + (3/2)e^{−2t}`** ✓. (b) **No.** `sX(s)` has poles at `±2j` on the `jω` axis. The formula would give `lim s(s + 3)/((s + 1)(s² + 4)) = 0`, but `x(t)` is a decaying term plus a **sustained oscillation at 2 rad/s of amplitude `2|r| = 2·|(2j + 3)/((2j + 1)(4j))| = 0.806`**, so it has no limit.
- **P4:** `(s²Y − 2s) + 4(sY − 2) + 3Y = 6/s`, so `(s² + 4s + 3)Y = 2s + 8 + 6/s = 2(s + 1)(s + 3)/s`, and `Y(s) = 2/s`: **`y(t) = 2` for all `t ≥ 0`**. The initial state is already the equilibrium of the constant input (`3y = 6`). The zero-input response (`decaying from 2`) and the zero-state response (`rising from 0 to 2`) add up to a constant: after cancelling `(s + 1)(s + 3)` there is no transient left.
- **P5:** `H(j10) = 10/(j10 + 10) = 1/(1 + j)`: `|H| = 1/√2` and `∠H = −45°`. The output is **`y = (3/√2) sin(10t − 45°) = 2.12 sin(10t − 45°)`** (`ω = 10` is the corner frequency: gain down to `0.707` and a lag of `45°`).
- **P6:** (a) `|H(jω)| = |2 − jω|/|2 + jω| =` **1** at every `ω`. (b) `τ_g = 2a/(a² + ω²) = 4/(4 + 4) =` **0.5 s** (and the phase delay is `(π/2)/2 = 0.785 s`). (c) `Y = (2 − s)/(s(2 + s)) = 1/s − 2/(s + 2)`, so **`y(t) = 1 − 2e^{−2t}`**: `y(0⁺) =` **−1** (the output starts at the *opposite* sign of its final value `+1`, although the magnitude response is flat).
</details>

---

## 12. The mistakes that cost marks (checklist)

1. **Giving `X(s)` without its ROC.** `1/(s + 1)` is `e^{−t}u(t)` for `Re s > −1` and `−e^{−t}u(−t)` for `Re s < −1` (§2, P2).
2. **Choosing the wrong sidedness when inverting.** A pole to the **left** of the ROC is a right-sided term, a pole to the **right** is left-sided (§2).
3. **Counting ROCs wrongly.** The number is (distinct real parts of the poles) + 1, not (number of poles) + 1 and not "a conjugate pair counts once" (§2, Q5).
4. **Using `x(0⁺)` in the derivative rule.** It is `x(0⁻)`; with `0⁺` an impulse at the origin is lost (§4).
5. **Applying the initial-value theorem to an improper `X(s)`.** The polynomial part is impulses; use the proper remainder (Ex 6).
6. **Applying the final-value theorem when `sX(s)` has a pole on the `jω` axis or in the right half-plane**: `sin t`, `eᵗ`, the ramp, P3(b). Check the poles first, and cancel common factors first (§5).
7. **The sign of the `t`-multiplication rule.** `t·x(t) ↔ −dX/ds` (Ex 2).
8. **A shift without the delayed step.** `x(t − t₀)u(t − t₀) ↔ e^{−st₀}X(s)`; `x(t − t₀)u(t)` is a different signal (Ex 1).
9. **Forgetting that `H(s)` is the zero-state part only.** Initial conditions at `0⁻` add the zero-input response (Ex 9, P4).
10. **Saying "stable ⇔ all poles in the left half-plane" for every system.** That is true for **causal** systems. A stable non-causal system has poles on both sides of the axis (§7).
11. **Calling poles on the `jω` axis "stable".** They are marginal, and **not BIBO stable**: `1/s` with a step, `1/(s² + 4)` with `sin 2t` (§7).
12. **Substituting `s = jω` when the axis is not in the ROC.** A growing signal has no Fourier transform, and an axis pole adds an impulse (§9).
13. **Mixing up phase delay and group delay.** `−φ/ω` (the carrier) is not `−dφ/dω` (the envelope). They agree only for a pure delay (§8).
14. **Thinking an all-pass system does nothing.** It keeps `|H| = 1` but adds phase lag and changes the waveform: the step response of `(2 − s)/(2 + s)` starts at `−1` (P6).
15. **Thinking a right-half-plane zero changes stability or gain.** It changes neither; it adds phase lag and makes the step response start the wrong way (2019 Q5, §8).
16. **The final value of a step response is `G(0)`**, not the numerator's constant term: for `(3 − s)/((s + 1)(s + 3))` it is `3/3 = 1`, not 3 (2019 Q5, Q19).
17. **"Forced response" has two meanings** (the part shaped like the input, or the whole zero-state response). Read the question; the 2019 key accepts both answers (§10).
18. **Omitting the input amplitude in a steady-state question.** 2020 Q49: without the factor 5 the equation `9 + a² = 1` has no solution.
19. **Adding the arctan angles without checking the quadrant.** A right-half-plane zero or a long cascade takes the phase past `−180°` (`−231°` at `ω = 10` in §8); do not reduce it to the principal value by reflex.
20. **Unilateral or bilateral?** A question about causality, two-sided signals or the ROC is a **bilateral** question; a circuit or differential equation with initial conditions is **unilateral**.

---

## 13. One-page formula sheet (copy this)

```
TRANSFORM   bilateral X(s) = ∫x e^{−st}dt;  unilateral ∫_{0⁻}^∞ (initial conditions at 0⁻; L{δ} = 1).   s = σ + jω.   X(jω) = X(s) at s = jω ONLY IF the jω axis is in the ROC.
ROC         vertical strip (depends on Re s only); no poles inside.  Right-sided: Re s > σ_max (rightmost pole);  left-sided: Re s < σ_min;  two-sided: strip;  finite duration: whole plane.
            Same X(s), different ROC, different x(t):  1/(s+1) = e^{−t}u (Re s > −1) or −e^{−t}u(−t) (Re s < −1).   Pole LEFT of the ROC -> right-sided term;  pole RIGHT -> left-sided term.
            Number of ROCs = (number of DISTINCT real parts of the poles) + 1.   ROC of a sum contains the intersection (larger if a pole cancels).   x(−t) <-> X(−s), ROC reflected.
PAIRS       δ <-> 1;  δ(t−t0) <-> e^{−st0};  u <-> 1/s;  tⁿu <-> n!/s^{n+1};  e^{−at}u <-> 1/(s+a);  tⁿe^{−at}u <-> n!/(s+a)^{n+1};  cos ω0t u <-> s/(s²+ω0²);  sin ω0t u <-> ω0/(s²+ω0²);
            e^{−at}cos ω0t u <-> (s+a)/((s+a)²+ω0²);  e^{−at}sin ω0t u <-> ω0/((s+a)²+ω0²);  e^{−a|t|} <-> 2a/(a²−s²), |Re s| < a.
PROPERTIES  x(t−t0)u(t−t0) <-> e^{−st0}X;  e^{s0t}x <-> X(s−s0);  x(at) <-> X(s/a)/a;  x′ <-> sX − x(0⁻);  x″ <-> s²X − s x(0⁻) − x′(0⁻);  ∫_{0⁻}^t x <-> X/s;
            t·x <-> −dX/ds;  x∗h <-> XH;  periodic with period T: X₁(s)/(1 − e^{−sT}) (X₁ = transform of one period).
INVERSE     if deg N >= deg D divide first (polynomial part = impulses);  partial fractions;  simple pole: r = lim (s−p)X;  X ~ 1/s² or faster => first-order coefficients sum to 0;  the ROC decides the sidedness.
IVT / FVT   x(0⁺) = lim_{s→∞} sX (X strictly proper; impulses excluded);   x(∞) = lim_{s→0} sX only if every pole of sX is in the OPEN left half-plane (fails: sin t, e^t, ramp).   Cancel common factors first.
SYSTEM      H(s) = B(s)/A(s) = L{h};  Y = HX is the zero-state part;  y = y_zi + y_zs  (natural = poles of H, forced = poles of X).   Cascade HH, parallel H+H.   DC gain H(0).
STABILITY   causal <-> ROC right of the rightmost pole (rational H);  BIBO stable <-> jω axis in the ROC;  causal AND stable <-> all poles in the OPEN left half-plane;  axis poles: marginal, NOT BIBO stable.
            stable non-causal <-> strip ROC (poles on both sides).   Zeros never affect stability.   Minimum-phase: all poles and zeros in the open LHP.   H = H_min x all-pass (b−s)/(b+s).
FREQ RESP   H(jω) = H(s) at s = jω (stable);  A cos(ω0t+φ) -> A|H(jω0)|cos(ω0t+φ+∠H(jω0)).   |H| = |K| prod(dist to zeros)/prod(dist to poles);  ∠H = sum(zero angles) − sum(pole angles).   Zero on the axis: notch.
DELAYS      phase delay τ_p = −φ/ω (carrier);  group delay τ_g = −dφ/dω (envelope);  pure delay e^{−sT}: both T.   Pole −a: +a/(a²+ω²);  zero +b: +b/(b²+ω²);  zero −b: −b/(b²+ω²);  cascade: τ_g add.
            all-pass (a−s)/(a+s): |H| = 1, φ = −2arctan(ω/a), τ_g = 2a/(a²+ω²), τ_p(a) = (π/2)τ_g(a), step response 1 − 2e^{−at} (starts at −1).   1/(1+s): τ_g = 1/(1+ω²).
```

---

## 14. Self-test before you move to Day 12

You are ready if you can, **without looking**:

- [ ] write the bilateral and unilateral definitions, and say why the lower limit is `0⁻`
- [ ] state the ROC rules (a strip, no poles, right/left/two-sided, finite duration) and find the ROC of a given signal
- [ ] explain why `1/(s + 1)` needs its ROC, list the signals that share a given `X(s)`, and count the ROCs
- [ ] write the table of pairs of §3 from memory
- [ ] apply the shift (with the delayed step), `s`-shift, scaling, derivative (with `0⁻`), integral, multiplication by `t` (with its sign), convolution and periodic rules
- [ ] invert a rational `X(s)` with simple, repeated, complex and improper terms, using the ROC to choose the sidedness
- [ ] state the conditions of the initial- and final-value theorems, and give three examples where the final-value theorem fails
- [ ] go from a differential equation to `H(s)` and back, and separate the zero-input from the zero-state response
- [ ] read causality and stability from the ROC and the poles, and explain why poles on the `jω` axis are not BIBO stable
- [ ] define minimum-phase and all-pass systems, and sketch the step response caused by a right-half-plane zero
- [ ] compute `|H(jω)|` and `∠H(jω)` from the pole-zero geometry, and write the steady-state response to a sinusoid
- [ ] define phase delay and group delay, and compute both for a first-order all-pass
- [ ] score at least 17/20 on `Day11_Conceptual_Questions.md`

**Day 12 preview:** the z-transform, the discrete-time twin of today. `X(z) = Σ x[n]z^{−n}`, with a region of convergence that is a **ring** `r₁ < |z| < r₂` instead of a strip. The `jω` axis becomes the **unit circle** (the DTFT is `X(z)` on it), "left half-plane" becomes "inside the unit circle", and the causal-and-stable test becomes "all poles inside the unit circle". The same trap returns: one algebraic `X(z)`, several ROCs, several signals.

---

## 15. Sources and further reading

**Pages read for this note.** Research passes read the Wikipedia pages below through a page-reading tool. I give the coverage of each and mark what came back verbatim; the quoted phrases are as that tool returned them. Every statement that matters was also verified numerically in this repository.

- [Wikipedia: Laplace transform](https://en.wikipedia.org/wiki/Laplace_transform). **Read in part:** about 33 % (the first 39,944 of 119,692 characters) came back verbatim; the rest came back only as a summary, which I did not rely on. From the verbatim part: the unilateral definition (over `t ≥ 0`), the bilateral definition, the remark that the lower limit `0⁻` is shorthand for `lim_{ε→0⁺}∫_{−ε}^{∞}` so that "any point mass located at 0 is entirely captured by the Laplace transform", the uniqueness statement (two functions with the same transform differ only on a set of measure zero), and the Bromwich inversion integral. **Not read verbatim:** the page's table of properties, its region-of-convergence section and its statements of the initial- and final-value theorems.
- [Wikipedia: Two-sided Laplace transform](https://en.wikipedia.org/wiki/Two-sided_Laplace_transform) (read in full, about 30,656 characters): the ROC is a strip `a < Re s < b`; convergence at `s₀` implies convergence for `Re s > Re s₀` (right-sided case); the same expression `1/(s + a)` for `e^{−at}u(t)` and `−e^{−at}u(−t)` with different regions; finite-duration pulses converge on the whole plane; the strip `−1 < Re s < 1` of `e^{−|t|}`; time reversal flips the strip; convolution gives the intersection of the strips; "bilateral transforms do not respect causality"; and the relation to the Fourier transform. The page has what looks like a typo (`ℑ(s)` for `ℜ(s)`) in its strip statement; I used the reading that this repository verifies.
- [Wikipedia: List of Laplace transforms](https://en.wikipedia.org/wiki/List_of_Laplace_transforms) (read in full, about 18,936 characters): compared with the table of §3. I also checked every pair numerically.
- [Wikipedia: Final value theorem](https://en.wikipedia.org/wiki/Final_value_theorem) (read in full, about 35,305 characters): the condition that "every pole of F(s) is either in the open left half plane or at the origin, and that F(s) has at most a single pole at the origin"; the `sin t` counter-example; the remark that `9/(s² + 9)` does not converge.
- [Wikipedia: Initial value theorem](https://en.wikipedia.org/wiki/Initial_value_theorem) (read in full, about 13,744 characters; the page carries a stub banner): the statement `lim_{t→0⁺}f(t) = lim_{s→∞}sF(s)` for a suitably bounded `f`. It says nothing about strict properness or impulses: **those two points in §5 are mine**, derived and verified here.
- [Wikipedia: BIBO stability](https://en.wikipedia.org/wiki/BIBO_stability) (read in full, about 22,616 characters): absolute integrability of `h`; "for a rational and continuous-time system, the condition for stability is that the region of convergence (ROC) of the Laplace transform includes the imaginary axis"; all poles in "the strict left half of the s-plane". It has no marginal-stability examples, so those of §7 are mine.
- [Wikipedia: Pole–zero plot](https://en.wikipedia.org/wiki/Pole%E2%80%93zero_plot) (read in full, about 20,625 characters): the ROC is a half-plane or strip containing no poles; "if the ROC includes the imaginary axis, then the system is BIBO stable"; "if the ROC extends rightward from the pole with the largest real-part (but not at infinity), then the system is causal". It has no distance formula for `|H|`, so the geometry of §8 is mine, and checked.
- [Wikipedia: Group delay and phase delay](https://en.wikipedia.org/wiki/Group_delay_and_phase_delay). **Read in part:** about 63 % (the first 39,934 of 62,966 characters, up to the start of section 7). The definitions quoted in §8, the statement that linear phase gives equal, constant delays, and the first-order RC low-pass `τ_g = ω₀/(ω² + ω₀²)`. The page does not use the words "carrier delay" or "envelope delay" (those are my loose labels). **Not read:** its sections 7 and 8.
- [Wikipedia: All-pass filter](https://en.wikipedia.org/wiki/All-pass_filter) (read in full, about 33,309 characters): the analog first-order `H(s) = (1 − sRC)/(1 + sRC)`, `|H| = 1`, phase `−2arctan(ωRC)`, quadrature at `ω = 1/RC`, and the pole and zero as reflections across the imaginary axis. It gives no group-delay formula for the all-pass; `2a/(a² + ω²)` is derived and verified here.
- [Wikipedia: Minimum phase](https://en.wikipedia.org/wiki/Minimum_phase) (read in full, about 41,822 characters): "the system and its inverse are causal and stable"; a system "can be uniquely factored into a series of an all-pass and a minimum phase system"; "the minimum phase system has the minimum group delay". Several sections of that page carry "no sources" or "dubious" banners, so I rely only on these statements, and I checked the factorisation and the group-delay comparison on the system of 2019 Q5.
- **Gate-O-Pedia handbook** (`01_Notes/`), pp. 3.42 – 3.50. I read the text extraction of those pages (Greek letters and some symbols are lost in it) and compared **structure and content**: the definitions, the ROC rules and the tables relating the ROC to the kind of signal, the properties, the causal and stable conditions, and the initial- and final-value theorems (with their conditions: the initial-value theorem for a causal `x(t)` with a strictly proper `X`, common factors cancelled, and the final-value theorem for poles of `sX(s)` strictly in the left half-plane; the handbook's other two final-value cases are marked "not applicable"). **Two things I did not take over:** (1) for the unilateral transform the handbook says that "no ROC exists", which is misleading: the ROC is a right half-plane, and it just carries no information; (2) its formula for the number of ROCs is garbled in the text extraction, so I derived the rule of §2 (distinct real parts plus one) and checked it on the example. The handbook has **no** section on group delay, phase delay, minimum-phase or all-pass systems, as the study plan already says, so §7 and §8 on those topics are built here.

**Standard results not taken from those pages, so derived and verified in this repository** (`tools/verify_day11.py`): the pairs and properties of §3–§4 by numerical integration at complex `s`; every ROC statement of §2 (where the integral converges and where it explodes, the three signals of one `X(s)`, the count of ROCs, and a sum whose ROC is larger than the intersection); the impulse and step responses of Ex 5–Ex 9 and P1–P6 against scipy's solvers; the pole-location table of §7; the three ROCs of `1/((s + 1)(s − 2))` with the integral of `|h|`; the initial- and final-value examples and counter-examples; the frequency-response results (an ODE simulation of 2020 Q49 and of the notch); the all-pass, group-delay and phase-delay formulas, the envelope-and-carrier experiment, the cascade rule, the pole and zero terms of the group delay, and the comparison of `G` with its minimum-phase partner; and every worked example, practice answer, conceptual-question answer and past-year solution.

**Not verified numerically:** the impulse parts of transforms (`δ` is approximated by a narrow Gaussian, so it is checked only to about `10⁻⁴`); the **general** statements that a minimum-phase system has the least group delay and that the all-pass factorisation exists for every rational `H` (standard results; checked here on one example each); the qualitative remarks that an unstable system has no steady state and that a pole on the `jω` axis puts an impulse in the Fourier transform; and the general `n` in `tⁿ ↔ n!/s^{n+1}` and `tⁿe^{−at}` (checked for `n = 0, 1, 2` and for `n = 1` respectively).

**About the answer keys.** The 2020 key has a text layer and was read directly (2020 Q49: 3.95 to 4.05, two marks). The 2019 key is a scanned image, which I read **by eye**; it reads "D OR A" for Q5, which is why §10 gives both options. The 2019 and 2020 question papers are scanned too: I read 2019 Q5 and 2020 Q49 from the page images (and confirmed the wording of 2020 Q49 from the image).

**Recommended practice:** Gate-O-Pedia pp. 3.42–3.50, read after this note and with the two cautions above in mind; the lectures of MIT OCW 6.003 (Signals and Systems) or the NPTEL Signals and Systems course for the phase- and group-delay material the handbook lacks (I did not extract their text for this note); and any standard Signals and Systems text for the region-of-convergence rules (not consulted here).
