# Day 12 — Signals and Systems VI: The z-Transform, Discrete-Time Systems and the DTFT

**Covers:** from the Laplace transform to the z-transform (`z = e^{sT}`) · the bilateral and unilateral transforms · the **region of convergence** as a **ring** and what it says (right-sided, left-sided, two-sided, finite duration) · the standard pairs · poles and the shape of the impulse response · the properties (shifts and the ROC at `0` and `∞`, scaling in `z`, reversal, multiplication by `n`, convolution, accumulation) · the inverse transform (partial fractions, long division, the ROC decides) · the initial- and final-value theorems and when they fail · difference equations, `H(z)`, **causality and stability** (the unit circle, the second-order triangle) · the unilateral transform and initial conditions · the **DTFT** (existence, periodicity, pairs, properties, Parseval, impulses) · the frequency response from the pole-zero plot · all-pass, minimum-phase and linear-phase systems · periodicity of discrete-time sinusoids
**Matches:** Day 12 of `03_Study_Plans/20_Day_Plan_Networks_Signals_Control.md` (Gate-O-Pedia pp. 3.51 – 3.64)
**Time:** about 6 hours in total
**Companion:** `Day12_Conceptual_Questions.md`, 20 GATE-style conceptual questions with solutions
**Needs from earlier days:** Day 7 §2.1 (periodicity of discrete-time sinusoids), Day 8 (discrete convolution, `z^n` as an eigenfunction), Day 10 (the Fourier transform, sampling and aliasing), Day 11 (the region of convergence, poles and zeros, all-pass and minimum-phase systems: **today is Day 11 again, for sequences**).

> **Why this day matters.** Eight past questions land directly on this day, **11 marks** in all: **2019 Q3** (zeros of `H(z)H(1/z)`), **2020 Q14** (the pole-zero plot of a four-tap filter), **2020 Q53** (the all-pass condition), **2021 Q41** (an integral of two DTFTs), **2024 Q24** (causal, stable, minimum-phase, initial and final value), **2024 Q56** (the period of a discrete-time sinusoid), **2025 Q27** (true statements about the ROC and the DTFT) and **2026 Q16** (a second-order difference equation with a pole cancelled). Six of the eight papers have at least one; 2022 and 2023 have none that I could find (their discrete-time questions are the convolution and Fourier-series ones of Days 8–9). The day is also the bridge to Day 13: the DFT is the DTFT **sampled** at `N` equally spaced points, and the filter-design methods (impulse invariance, bilinear transform) are the map `z = e^{sT}` of §1. Nothing here is new in spirit. Every Day 11 statement has a twin: **strip → ring, `jω` axis → unit circle, left half-plane → inside the unit circle, `s` → `z`.** The new parts are the periodicity of the DTFT and the fact that `z^{−1}` is a delay.

Every number in this note is re-checked by `tools/verify_day12.py` (302 checks): each transform pair is compared with a direct (truncated) summation at a complex `z`; each region of convergence is tested by showing where the sum converges and where it explodes; the properties are tested on example sequences; inverse transforms and system responses are compared with scipy's `lfilter`; the DTFT claims are tested on a frequency grid; and the answers to the eight past-year questions are checked against the official keys in `02_Previous_Year_Papers/` (**the scanned 2019 and 2021 keys were read by eye: 2019 Q3 is D and 2021 Q41 is 7.9 to 8.1; the 2024 Q56 key accepts two different answers**).

## How to use this note

| Step | What | Time |
|---|---|---|
| 1 | Read §1–§2 (from Laplace to `z`, the region of convergence). **Write the ROC rules from memory** | 45 min |
| 2 | Read §3–§4 (pairs, pole locations, properties). **Do Ex 1–Ex 3 with the solution covered** | 60 min |
| 3 | Read §5 (inverse transforms, initial and final value). **Do Ex 4–Ex 6** | 50 min |
| 4 | Read §6 (`H(z)`, causality, stability, initial conditions). **Do Ex 7–Ex 8** | 50 min |
| 5 | Read §7–§8 (the DTFT, frequency response from the pole-zero plot). **Do Ex 9** | 55 min |
| 6 | Read §9 (all-pass, minimum-phase, linear-phase, periodicity) | 25 min |
| 7 | Do §10: the eight past-year questions. Try each one from the paper first | 45 min |
| 8 | Do §11 practice, then read §12 (mistakes) | 40 min |
| 9 | Take the **20 conceptual questions** (timed), then copy §13 onto your Signals formula sheet | 45 min |

---

## 1. From Laplace to z

A computer, a DSP chip and every digital filter works on **samples** `x[n] = x_c(nT)`. The Laplace transform of the sampled signal `Σ x_c(nT)δ(t − nT)` is `Σ x[n] e^{−snT}`. Write `z = e^{sT}` and it becomes the **z-transform**:

```
bilateral (two-sided):    X(z) = Σ_{n=−∞}^{∞} x[n] z^{−n}
unilateral (one-sided):   X(z) = Σ_{n=0}^{∞}  x[n] z^{−n}
inverse:                  x[n] = (1/2πj) ∮ X(z) z^{n−1} dz      (a circle inside the ROC; in practice use partial fractions, §5)
```

- **`z^{−1}` is a one-sample delay.** `Σ x[n]z^{−n} = x[0] + x[1]z^{−1} + x[2]z^{−2} + …`: the coefficient of `z^{−n}` is the sample at time `n`. A causal sequence therefore has only **negative** powers of `z`; an anti-causal one has only non-negative powers. (Reading the `z` powers the wrong way round is a common slip.)
- **Which one to use.** The **unilateral** transform for causal inputs and difference equations with initial conditions. The **bilateral** transform when the question is about the ROC, causality, or two-sided sequences. They agree for a sequence that is zero for `n < 0`.
- **Fourier is a slice of z.** `X(e^{jΩ}) = X(z)|_{z = e^{jΩ}}` **provided the unit circle lies inside the region of convergence** (§2). This is the **DTFT** of §7, and it is the twin of "the `jω` axis is in the ROC" of Day 11.

**The map `z = e^{sT}`** explains why the same ideas return in the same order:

| In the s-plane | In the z-plane (`z = e^{sT}`) |
|---|---|
| left half-plane `σ < 0` | **inside** the unit circle `\|z\| < 1` |
| the `jω` axis `σ = 0` | **on** the unit circle `\|z\| = 1` |
| right half-plane `σ > 0` | **outside** the unit circle `\|z\| > 1` |
| a vertical line `Re s = σ₀` | a **circle** of radius `e^{σ₀T}` |
| a horizontal line `Im s = ω₀` | a **ray** at the angle `ω₀T` |
| `ω` and `ω + 2π/T` | the **same** `z` (this is aliasing: §7 and Day 10) |

![the map from the s-plane to the z-plane](figures/d12_s_to_z.png)

A strip of height `2π/T` covers the whole `z`-plane once. So the s-plane, which has infinitely many copies of every frequency, folds onto one plane. **Two consequences.** (1) A pole at `s = p` of a continuous-time system becomes a pole at `z = e^{pT}` of its sampled version (impulse invariance: `h[n] = T h_c(nT)`; for `h_c = e^{−t}u(t)` the pole `s = −1` goes to `z = e^{−T}`). (2) Stable continuous systems (poles in the left half-plane) give stable discrete systems (poles inside the circle); the bilinear transform of Day 13 is a different map with the same property.

**The twin table** (learn it as one list):

| Day 11 (Laplace) | Day 12 (z) |
|---|---|
| region of convergence: a **strip** `σ₁ < Re s < σ₂` | a **ring** `r₁ < \|z\| < r₂` |
| right-sided: to the **right** of the rightmost pole | right-sided: **outside** the outermost pole |
| left-sided: to the **left** of the leftmost pole | left-sided: **inside** the innermost (non-zero) pole |
| `jω` axis in the ROC ⇔ Fourier transform exists | **unit circle** in the ROC ⇔ DTFT exists |
| causal and stable ⇔ poles in the open left half-plane | causal and stable ⇔ poles **inside** the unit circle |
| `e^{−at}u(t) ↔ 1/(s + a)` | `a^n u[n] ↔ z/(z − a) = 1/(1 − az^{−1})` |
| `e^{st}` is an eigenfunction: `H(s)` | `z^n` is an eigenfunction: `H(z)` |

---

## 2. The region of convergence (ROC)

The **region of convergence** is the set of `z` for which `Σ x[n]z^{−n}` converges (absolutely). Because `|z^{−n}| = |z|^{−n}` depends on `|z|` only, the ROC is always a **ring** centred at the origin (or a disc, the exterior of a circle, or the whole plane). Exactly as in Day 11, **the same algebra can belong to different sequences:**

| Sequence | Transform | ROC |
|---|---|---|
| `0.8ⁿu[n]` (right-sided) | `z/(z − 0.8)` | `\|z\| > 0.8` |
| `−0.8ⁿu[−n−1]` (left-sided) | `z/(z − 0.8)` | `\|z\| < 0.8` |

so **`X(z)` without its ROC does not determine `x[n]`.**

![the region of convergence for four kinds of sequence](figures/d12_roc.png)

**The rules** (each is a consequence of "convergence depends on `|z|` only"):

| Sequence | ROC | Example |
|---|---|---|
| Right-sided (zero before some `n₀`); **causal** is the case `n₀ = 0` | the **exterior** of a circle `\|z\| > r₁`, outside the outermost pole; it includes `z = ∞` **only if the sequence is causal** | `0.8ⁿu[n]`: `\|z\| > 0.8` |
| Left-sided; **anti-causal** is "zero for `n > 0`" | the **interior** of a circle `\|z\| < r₂`, inside the innermost non-zero pole; it includes `z = 0` only if anti-causal | `−0.8ⁿu[−n−1]`: `\|z\| < 0.8` |
| Two-sided | a **ring** `r₁ < \|z\| < r₂` between two poles (or empty) | `0.6^{\|n\|}`: `0.6 < \|z\| < 1/0.6` |
| Finite duration | the **whole plane** except `z = 0` (if some `x[n] ≠ 0` with `n > 0`) and except `z = ∞` (if some `x[n] ≠ 0` with `n < 0`) | `{1, 2, 3}` at `n = 0, 1, 2`: all `z ≠ 0` |

1. **The ROC contains no poles**, but it **can contain zeros**. (`δ[n] − 0.5δ[n−1]` has `X = (z − 0.5)/z`: a zero at `z = 0.5`, and the ROC is every `z ≠ 0`. This is one of the false statements in 2025 Q27.)
2. **The unit circle is in the ROC ⇔ `Σ|x[n]| < ∞` ⇔ the DTFT exists** as an ordinary function, and then `X(e^{jΩ}) = X(z)|_{z = e^{jΩ}}`.
3. **A growing sequence can have a z-transform but no DTFT.** `2ⁿu[n] ↔ z/(z − 2)` for `|z| > 2`, and the unit circle is outside that region.
4. **Time reversal** inverts the ROC: `x[−n] ↔ X(1/z)`, `|z| ∈ 1/R`.
5. **A sum.** The ROC of `x₁ + x₂` contains the intersection of the two ROCs, and it **can be larger** when a pole cancels. `0.5ⁿ(u[n] − u[n − 4])` is a four-sample pulse, whose transform is a finite sum with ROC "every `z ≠ 0`", although each of its two infinite pieces alone needs `|z| > 0.5`. If the intersection is empty there is generally no `z` at which both sums converge, so the bilateral z-transform of the sum does not exist.
6. **Rational `X(z)`: how many ROCs?** The boundaries of the ROCs are the magnitudes of the **non-zero finite poles**. With `m` distinct magnitudes there are **`m + 1` ROCs**, so `m + 1` different sequences share that algebra. Poles that share a magnitude (such as `+0.5` and `−0.5`) count once.
7. **The unilateral transform always converges on the exterior of a circle**, so its ROC carries no information and is usually not quoted.

### One algebraic `X(z)`, several sequences

`X(z) = 1/((1 − 0.5z^{−1})(1 − 2z^{−1}))` has two poles, `0.5` and `2`, so **three** ROCs. The partial fractions are `X = A/(1 − 0.5z^{−1}) + B/(1 − 2z^{−1})` with `A = 1/(1 − 2/0.5) = −1/3` and `B = 1/(1 − 0.5/2) = 4/3`. A pole **inside** the ROC's inner edge gives a right-sided term; a pole **outside** the ROC gives a left-sided term:

| ROC | Sequence | Causal? | Stable? (unit circle in the ROC?) |
|---|---|---|---|
| `\|z\| > 2` | `(A·0.5ⁿ + B·2ⁿ)u[n]` | yes | **no** (grows like `2ⁿ`) |
| `0.5 < \|z\| < 2` | `A·0.5ⁿu[n] − B·2ⁿu[−n−1]` | no (two-sided) | **yes**: `Σ\|x[n]\| = 2` |
| `\|z\| < 0.5` | `−(A·0.5ⁿ + B·2ⁿ)u[−n−1]` | anti-causal | **no** (grows as `n → −∞`) |

For the middle one `x[0] = A = −1/3`, `x[1] = −1/6` and `x[−1] = −B/2 = −2/3`. Only this one has a DTFT. The lesson of Day 11 holds word for word: **the same formula, three systems; the ROC is part of the answer.**

![one X(z), three ROCs, three signals](figures/d12_three_rocs.png)

---

## 3. The standard pairs, and what a pole does

| `x[n]` | `X(z)` | ROC |
|---|---|---|
| `δ[n]` | `1` | all `z` |
| `δ[n − k]`, `k > 0` | `z^{−k}` | `z ≠ 0` |
| `δ[n + k]`, `k > 0` | `z^{k}` | `z ≠ ∞` (not causal) |
| `u[n]` | `z/(z − 1) = 1/(1 − z^{−1})` | `\|z\| > 1` |
| `−u[−n−1]` | `z/(z − 1)` | `\|z\| < 1` |
| `aⁿu[n]` | `z/(z − a)` | `\|z\| > \|a\|` |
| `−aⁿu[−n−1]` | `z/(z − a)` | `\|z\| < \|a\|` |
| `n aⁿu[n]` | `az/(z − a)²` | `\|z\| > \|a\|` |
| `n² aⁿu[n]` | `az(z + a)/(z − a)³` | `\|z\| > \|a\|` |
| `a^{\|n\|}`, `\|a\| < 1` | `z(1 − a²)/((z − a)(1 − az))` | `\|a\| < \|z\| < 1/\|a\|` |
| `cos(Ω₀n)u[n]` | `(z² − z cos Ω₀)/(z² − 2z cos Ω₀ + 1)` | `\|z\| > 1` |
| `sin(Ω₀n)u[n]` | `z sin Ω₀/(z² − 2z cos Ω₀ + 1)` | `\|z\| > 1` |
| `aⁿcos(Ω₀n)u[n]` | `(z² − az cos Ω₀)/(z² − 2az cos Ω₀ + a²)` | `\|z\| > \|a\|` |
| `aⁿsin(Ω₀n)u[n]` | `az sin Ω₀/(z² − 2az cos Ω₀ + a²)` | `\|z\| > \|a\|` |

(Every row was checked by summing the series at a complex `z` inside the ROC.)

**A pole decides the shape of the impulse response.** A causal sequence has one term `rⁿ cos(θn + φ)` for every pole pair `re^{±jθ}`: the **radius** sets the growth or decay **per sample**, the **angle** sets the oscillation frequency in rad/sample.

| Pole(s) of a causal system | Impulse response | Verdict |
|---|---|---|
| real, `0 < p < 1` | smooth decay | stable |
| real, `−1 < p < 0` | decays with alternating sign (frequency `π`) | stable |
| `p = 1` | a constant: `u[n]` | marginal: not BIBO stable |
| `p = −1` | `(−1)ⁿ` for ever | marginal |
| real, `\|p\| > 1` | grows geometrically | unstable |
| pair `re^{±jθ}`, `r < 1` | decaying oscillation at `θ` | stable |
| pair with `r = 1` | sustained sinusoid | marginal |
| pair with `r > 1` | growing oscillation | unstable |
| repeated pole on the circle | grows like `n` (`n u[n]` for a double pole at 1) | unstable |

![the impulse response for eight pole positions](figures/d12_pole_locations.png)

**Zero poles.** A pole at the origin is just a delay: `z^{−3}` has a third-order pole at `z = 0`. It never affects stability or the magnitude response (`|e^{jΩ}| = 1`); it adds linear phase.

---

## 4. Properties

| Property | Time domain | `z`-domain | ROC |
|---|---|---|---|
| Linearity | `a x₁ + b x₂` | `a X₁ + b X₂` | contains `R₁ ∩ R₂` |
| Time shift (delay) | `x[n − k]` | `z^{−k}X(z)` | `R`, except `z = 0` or `z = ∞` may be added or removed |
| Scaling in `z` | `aⁿ x[n]` | `X(z/a)` | `\|a\|R` |
| Modulation (`a = e^{jΩ₀}`) | `e^{jΩ₀n}x[n]` | `X(e^{−jΩ₀}z)` | `R` (same radii: the plot rotates) |
| Time reversal | `x[−n]` | `X(1/z)` | `1/R` |
| Multiplication by `n` | `n x[n]` | `−z dX/dz` | `R` |
| Convolution | `x ∗ h` | `X(z)H(z)` | contains `R_x ∩ R_h` |
| Accumulation | `Σ_{k ≤ n} x[k]` | `X(z)/(1 − z^{−1})` | contains `R ∩ {\|z\| > 1}` |
| First difference | `x[n] − x[n − 1]` | `(1 − z^{−1})X(z)` | contains `R` (`z = 0` may be excluded) |
| Conjugation | `x*[n]` | `X*(z*)` | `R` |
| Up-sampling by `L` | `x[n/L]` (`n` a multiple of `L`, else 0) | `X(z^L)` | `R^{1/L}` |

(All of them were tested on a sample sequence at a complex `z`.)

### Two points that cost marks

1. **A shift can change the ROC at `0` and `∞`, and so it can change causality.** A delay (`x[n − k]`, `k > 0`) adds a pole at `z = 0` and removes `z = 0` from the ROC. An **advance** (`x[n + k]`) multiplies by `z^k`, which is **infinite at `z = ∞`**, so `∞` is removed and the sequence is no longer causal, even though the ROC is still "outside the outermost pole". (Ex 1 and Ex 7.)
2. **Unilateral shifts bring in the initial conditions.** `Z{y[n − 1]} = z^{−1}Y(z) + y[−1]` and `Z{y[n − 2]} = z^{−2}Y(z) + z^{−1}y[−1] + y[−2]`: the samples before `n = 0` are invisible to the unilateral transform, so they have to be added back. (§6 and Ex 8.)

### Ex 1 · An advance breaks causality
`x[n] = 0.5ⁿu[n]` has `X = z/(z − 0.5)`. Let `y[n] = x[n + 2]`. Then `Y(z) = z²X(z) = z³/(z − 0.5)`, with ROC `|z| > 0.5` **but not including `∞`**. The sequence `y[n] = 0.5^{n+2}u[n + 2]` starts at `n = −2`, and `y[−2] = 1`. The verifier sums it from `n = −2` and recovers `z³/(z − 0.5)`.

### Ex 2 · Multiplication by `n`
Start from `aⁿu[n] ↔ z/(z − a)` and differentiate: `−z d/dz [z/(z − a)] = −z·(−a)/(z − a)² = az/(z − a)²`. So `n aⁿu[n] ↔ az/(z − a)²`, with the same ROC `|z| > |a|`. For `a = 0.5` this gives `0.5z/(z − 0.5)²`. Differentiating once more gives `n²aⁿu[n] ↔ az(z + a)/(z − a)³`.

### Ex 3 · Convolution is multiplication
`h₁[n] = 0.5ⁿu[n]` and `h₂[n] = 0.25ⁿu[n]` are cascaded. Then `H(z) = z²/((z − 0.5)(z − 0.25))`, with ROC `|z| > 0.5` (the intersection). Partial fractions (§5) give `h[n] = (2·0.5ⁿ − 0.25ⁿ)u[n]`: for example `h[0] = 1`, `h[1] = 0.75`, `h[2] = 0.4375`. Check: `h₁ ∗ h₂` at `n = 1` is `0.5 + 0.25 = 0.75` ✓.

---

## 5. The inverse transform, and the initial- and final-value theorems

### Partial fractions, with the ROC choosing each term

For a rational `X(z)`: (1) if the numerator degree is **at least** the denominator degree (counted in `z`), divide first, which leaves a constant (and possibly delays or advances) plus a proper part; (2) expand `X(z)/z` or work in powers of `z^{−1}`; (3) **use the ROC to choose each term's side**:

```
1/(1 − p z^{−1}) ↔  pⁿ u[n]          if the ROC is  |z| > |p|   (pole INSIDE the ROC's inner edge: right-sided)
                 ↔ −pⁿ u[−n−1]       if the ROC is  |z| < |p|   (pole OUTSIDE the ROC: left-sided)
1/(1 − p z^{−1})² ↔ (n + 1) pⁿ u[n]      for |z| > |p|
```

Complex poles `re^{±jθ}` combine into `rⁿ cos(nθ + φ)`. **The ROC is given with the problem; without it the inverse is ambiguous (§2).**

### Ex 4 · Repeated and complex poles
(a) `X(z) = 1/(1 − 0.5z^{−1})²`, `|z| > 0.5`: `x[n] = (n + 1)0.5ⁿ u[n]`, so `x[0] = 1`, `x[1] = 1`, `x[2] = 0.75`.
(b) `X(z) = 1/(1 − z^{−1} + 0.5z^{−2})`, `|z| > 1/√2`: the poles are `0.5 ± 0.5j = (1/√2)e^{±jπ/4}`, radius `0.707`, angle `45°`. Hence `x[n] = (1/√2)ⁿ [cos(nπ/4) + sin(nπ/4)] u[n]`: `x[0] = 1`, `x[1] = 1`, `x[2] = 0.5`. The same values follow from the recursion `x[n] = x[n − 1] − 0.5x[n − 2]` ✓. The envelope decays by `0.707` per sample and the oscillation has period 8 samples.

### Long division: causal or anti-causal
The ROC also tells you **which way to divide**. For a causal sequence, divide in **descending** powers of `z` (so you get powers of `z^{−1}`). For an anti-causal one, divide in **ascending** powers of `z`.

### Ex 5 · The same `X(z)`, divided two ways
`X(z) = 1/(1 − 0.5z^{−1}) = z/(z − 0.5)`.
- `|z| > 0.5`: `1 + 0.5z^{−1} + 0.25z^{−2} + …`, that is `x[n] = 0.5ⁿu[n]`.
- `|z| < 0.5`: `X = −2z/(1 − 2z) = −2z − 4z² − 8z³ − …`, that is `x[−1] = −2`, `x[−2] = −4`, …, `x[n] = −0.5ⁿ u[−n−1]` (at `n = −1` this is `−0.5^{−1} = −2` ✓).

**An improper ratio** splits into a constant and a proper part: `H(z) = (2z² + 3)/(z² − 1/9) = 2 + (29/9)/(z² − 1/9)`. The constant `2` is `h[0]`. The rest is a function of `z²`, so the odd samples vanish: `h = {2, 0, 29/9, 0, 29/81, …}` (this is 2024 Q24, §10).

### The initial- and final-value theorems

```
initial value:  x[0] = lim_{z→∞} X(z)                       (x[n] causal)
final value:    x[∞] = lim_{z→1} (1 − z^{−1}) X(z)          (all poles of (1 − z^{−1})X(z) strictly inside |z| = 1)
```

Cancel common factors first. The initial-value theorem works because a causal `X(z)` has only negative powers of `z`, so `X(∞) = x[0]`. The final-value theorem needs the sequence to **settle**: the only pole of `X` allowed on or outside the circle is a **simple pole at `z = 1`** (which the factor `1 − z^{−1}` removes).

| `X(z)` | `x[n]` | formula `lim (1 − z^{−1})X` at `z → 1` | what the sequence really does |
|---|---|---|---|
| `z/(z − 1)` | `u[n]` | 1 | tends to 1 ✓ (allowed) |
| `z/(z − 2)` | `2ⁿu[n]` | 0 | **grows without bound** |
| `z/(z + 1)` | `(−1)ⁿu[n]` | 0 | alternates `±1` for ever |
| `(z² − z cos 0.5)/(z² − 2z cos 0.5 + 1)` | `cos(0.5n)u[n]` | 0 | oscillates for ever, no limit |

The three bad rows all *return the number 0*: the formula gives an answer even when the limit does not exist. **Check the pole locations before you apply the theorem.**

### Ex 6 · Both theorems
`X(z) = (z² + 0.5)/((z − 1)(z − 0.5))`, causal. Initial value: degree 2 over degree 2, so `x[0] = lim X = 1`. Final value: the pole at `z = 1` is simple and the other pole `0.5` is inside, so `x[∞] = lim (z − 1)X(z) = (1 + 0.5)/(1 − 0.5) = 3`. The verifier runs the recursion: `x[0] = 1`, and the sequence tends to 3 ✓.

---

## 6. Discrete-time LTI systems: from a difference equation to `H(z)`

A difference equation `y[n] + a₁y[n − 1] + … = b₀x[n] + b₁x[n − 1] + …` becomes, with zero initial state, `H(z) = Y/X = (b₀ + b₁z^{−1} + …)/(1 + a₁z^{−1} + …)`. **No feedback terms** (`a_k = 0`): an **FIR** system, all its poles sit at `z = 0`. **With** feedback: **IIR**. Example: `y[n] = 0.9y[n − 1] + x[n]` gives `H = 1/(1 − 0.9z^{−1}) = z/(z − 0.9)`, `h[n] = 0.9ⁿu[n]`, and a step input settles at `H(1) = 10` (the DC gain; the verifier simulates it).

**Eigenfunction.** `zₒⁿ → H(zₒ)zₒⁿ` for `zₒ` in the ROC. On the unit circle, `zₒ = e^{jΩ}`, this is the **frequency response** of §8.

### Causality and stability: read them from the ROC

| Property | `h[n]` | ROC of `H(z)` |
|---|---|---|
| Causal | `h[n] = 0` for `n < 0` | exterior of a circle **including `z = ∞`** |
| Anti-causal | `h[n] = 0` for `n > 0` | interior of a circle including `z = 0` |
| BIBO stable | `Σ\|h[n]\| < ∞` | **contains the unit circle** |
| Causal **and** stable | | all poles **strictly inside** `\|z\| < 1` |
| Anti-causal and stable | | all poles strictly outside |
| Stable but not causal | | a ring around the unit circle: poles inside **and** outside |

For a **rational** `H(z)`, *causal* means: the ROC is outside the outermost pole **and** `H(∞)` is finite, that is, the numerator degree does not exceed the denominator degree (in powers of `z`). **Poles and zeros at `z = 0` are not "unstable"**; only the magnitude of the non-zero poles matters.

### Ex 7 · Outside the outermost pole is not enough
`H(z) = z²/(z − 0.5)` has one pole at `0.5` and ROC `|z| > 0.5`. But `H(z) = z · 1/(1 − 0.5z^{−1})`: the factor `z` is an **advance**, so `h[n] = 0.5^{n+1}u[n + 1]` and `h[−1] = 1`. The system is **not causal**: numerator degree 2 exceeds denominator degree 1, so `H(∞) = ∞`. (It is stable, since the pole is inside the circle.)

### The second-order stability triangle
For `z² + a₁z + a₂` both roots are inside the unit circle **if and only if** `|a₂| < 1` and `|a₁| < 1 + a₂`. The three edges are `a₂ = 1` (the product of the roots reaches 1), `a₁ = −(1 + a₂)` (a root at `z = +1`) and `a₁ = 1 + a₂` (a root at `z = −1`). The verifier compares the roots with the triangle for 20,000 random points: no disagreement.

![the stability triangle](figures/d12_stability_triangle.png)

The denominator of 2026 Q16, `z² − (5/6)z + 1/6`, has `a₁ = −5/6`, `a₂ = 1/6`: `|a₂| < 1` and `|a₁| = 5/6 < 7/6`, so it is stable (its roots are `1/2` and `1/3`). The parabola `a₂ = a₁²/4` separates real roots (below it) from complex ones.

### Initial conditions: the unilateral transform
Use the unilateral shift rules of §4 to solve a difference equation with a non-zero initial state. The response splits as in Day 11: **zero-input** (initial state only) plus **zero-state** (input only, state zero), or **natural** (shaped by the poles) plus **forced** (shaped by the input).

### Ex 8 · `y[n] = 0.5y[n − 1] + u[n]` with `y[−1] = 1`
`Y(z) − 0.5[z^{−1}Y(z) + y[−1]] = z/(z − 1)`, so `Y(z)(1 − 0.5z^{−1}) = 0.5 + z/(z − 1)`. Dividing by `z` and expanding: `Y(z)/z = (1.5z − 0.5)/((z − 1)(z − 0.5)) = 2/(z − 1) − 0.5/(z − 0.5)`, so
`y[n] = 2 − 0.5^{n+1}` for `n ≥ 0`.
It splits into a zero-input part `0.5^{n+1}` (the initial state decaying) and a zero-state part `2(1 − 0.5^{n+1})` (the step response). Check: `y[0] = 0.5·1 + 1 = 1.5 = 2 − 0.5` ✓. The recursion in the verifier agrees to `10^{−12}`.

---

## 7. The DTFT

**Definition.** `X(e^{jΩ}) = Σ_n x[n]e^{−jΩn}`, and `x[n] = (1/2π)∫_{2π} X(e^{jΩ})e^{jΩn}dΩ` (any interval of length `2π`). Because `e^{−j(Ω+2π)n} = e^{−jΩn}` for integer `n`, **the DTFT is periodic with period `2π`**, always. One period, `−π < Ω ≤ π`, is the whole story; `Ω = 0` is the lowest frequency and `Ω = ±π` the highest (`x[n] = (−1)ⁿ`).

**Existence.**
- `Σ|x[n]| < ∞` (the ROC contains the unit circle): the sum converges for every `Ω` and `X(e^{jΩ}) = X(z)|_{z = e^{jΩ}}`.
- Finite energy but not absolutely summable, such as the ideal low-pass `sin(Ω_c n)/(πn)`: the sum converges only in the mean-square sense (the partial sums ripple near the edges: Gibbs). The handbook (p. 3.61) says a "well defined" DTFT needs `x[n]` absolutely summable, and lists "all energy signals" under "well defined"; the second statement holds only in this mean-square sense, and the sum does not converge pointwise for such a signal.
- `u[n]`, constants and sinusoids: a DTFT only with **impulses**, in the generalised sense.

**The DTFT is the Fourier transform of the samples, periodised.** If `x[n] = x_c(nT)`, then `X(e^{jΩ}) = (1/T)Σ_k X_c(j(Ω − 2πk)/T)`: copies of the continuous spectrum spaced `2π` apart, which overlap when `T` is too large (aliasing, Day 10). The verifier checks this for a sampled Gaussian to `10^{−12}`.

![DTFT pairs and the periodic summation](figures/d12_dtft_pairs.png)

### Standard pairs (over one period; repeat every `2π`)

| `x[n]` | `X(e^{jΩ})` |
|---|---|
| `δ[n]` | `1` |
| `δ[n − k]` | `e^{−jΩk}` |
| `aⁿu[n]`, `\|a\| < 1` | `1/(1 − ae^{−jΩ})` |
| `a^{\|n\|}`, `\|a\| < 1` | `(1 − a²)/(1 − 2a cos Ω + a²)` (real and even) |
| rectangle `u[n] − u[n − N]` | `e^{−jΩ(N−1)/2} sin(NΩ/2)/sin(Ω/2)`: peak `N`, nulls at `2πk/N` |
| `sin(Ω_c n)/(πn)` | `1` for `\|Ω\| < Ω_c`, `0` for `Ω_c < \|Ω\| ≤ π` (ideal low-pass) |
| `1` | `2π Σ_k δ(Ω − 2πk)` |
| `e^{jΩ₀n}` | `2π Σ_k δ(Ω − Ω₀ − 2πk)` |
| `cos(Ω₀n)` | `π Σ_k [δ(Ω − Ω₀ − 2πk) + δ(Ω + Ω₀ − 2πk)]` |
| `u[n]` | `1/(1 − e^{−jΩ}) + π Σ_k δ(Ω − 2πk)` |

**Why the impulses have these areas.** `a^n u[n]` has `Re X = 1/2 + (1/2)(1 − a²)/(1 − 2a cos Ω + a²)`. The second term is a kernel of total area `π` over one period for every `a < 1`, and it narrows into a spike at `Ω = 0` as `a → 1`; away from `0` the real part tends to `1/2`. So `u[n] ↔ 1/(1 − e^{−jΩ}) + πδ(Ω)` (checked: area `π` for `a = 0.9, 0.99, 0.999`). A cosine cut to `2M + 1` samples gives a peak of area `π` at `+Ω₀` and another at `−Ω₀`, and the peak height `≈ (2M + 1)/2` grows with the window: the limit is the impulse pair.

### Properties

| Property | `x[n]` | `X(e^{jΩ})` |
|---|---|---|
| Linearity | `a x + b y` | `aX + bY` |
| Time shift | `x[n − k]` | `e^{−jΩk}X` |
| Frequency shift | `e^{jΩ₀n}x[n]` | `X(e^{j(Ω − Ω₀)})` |
| Alternating sign | `(−1)ⁿx[n]` | `X(e^{j(Ω − π)})`: low and high frequencies swap |
| Reversal | `x[−n]` | `X(e^{−jΩ})` |
| Conjugation | `x*[n]` | `X*(e^{−jΩ})` |
| Multiplication by `n` | `n x[n]` | `j dX/dΩ` |
| Convolution | `x ∗ h` | `X·H` |
| Product | `x[n]y[n]` | `(1/2π)∫_{2π} X(θ)Y(Ω − θ)dθ` (periodic convolution) |
| Up-sampling | `x[n/L]` | `X(e^{jLΩ})` |
| Parseval | `Σ\|x[n]\|²` | `(1/2π)∫_{2π}\|X\|²dΩ` |
| Generalised Parseval | `Σ x[n]y[n]` | `(1/2π)∫_{2π} X(e^{jΩ})Y(e^{−jΩ})dΩ` |

**Symmetries.** Real `x[n]` ⇒ `X(e^{−jΩ}) = X*(e^{jΩ})`: the magnitude is even, the phase is odd. Real **even** `x[n]` ⇒ `X` real and even. Real **odd** `x[n]` ⇒ `X` purely imaginary and odd. (All checked on random sequences.)

**The generalised Parseval relation is the key to 2021 Q41.** Write `Y(e^{−jΩ}) = Σ_m y[m]e^{+jΩm}`: the product with `X(e^{jΩ}) = Σ_n x[n]e^{−jΩn}` integrates to zero unless `m = n`, leaving `Σ x[n]y[n]`. In particular with `y = x*`, `Σ|x|² = (1/2π)∫|X|²`. The verifier tests the identity on random real sequences and then on 2021 Q41 itself.

---

## 8. The frequency response, and reading it from the pole-zero plot

For a stable system the **steady-state response** to `x[n] = A cos(Ω₀n + φ)` is `y[n] = A|H(e^{jΩ₀})| cos(Ω₀n + φ + ∠H(e^{jΩ₀}))` (an unstable system has no steady state).

**Geometry.** Write `H(z) = K Π(z − z_k)/Π(z − p_k)`. On the circle, `|H(e^{jΩ})|` is `|K|` times the product of the **distances** from the point `e^{jΩ}` to the zeros, divided by the product of the distances to the poles; the phase is the sum of the angles of the vectors from the zeros to `e^{jΩ}` minus the sum for the poles. A zero or a pole at the origin has distance 1 from every point of the circle, so it changes the phase but never the magnitude.

- A **pole near the circle** raises the gain near that angle. A **zero on the circle** makes an exact null there.
- Poles near `z = +1` give a **low-pass**; near `z = −1` a **high-pass**; a conjugate pair near `e^{±jθ}` a **resonance** at `Ω = θ`; zeros on the circle at `e^{±jθ}` with poles just inside a **notch**.

![the frequency response from the pole-zero plot](figures/d12_dtft_geometry.png)

| System | `\|H(e^{jΩ})\|` | Facts checked |
|---|---|---|
| `1/(1 − 0.5z^{−1})` | `\|H\|² = 1/(1.25 − cos Ω)` | DC gain 2; gain `2/3` at `Ω = π`; **3 dB point** at `cos Ω = 0.75`, `Ω = 0.7227` rad |
| `1/(1 + 0.5z^{−1})` | mirror image | `Ω → Ω − π`: gain 2 at `Ω = π` |
| `1 − 2cos(Ω₀)z^{−1} + z^{−2}` | null at `Ω₀` | `\|H(e^{jΩ₀})\| = 0` exactly (the zeros are `e^{±jΩ₀}`) |
| the same with poles at `0.9e^{±jΩ₀}` (`Ω₀ = 1.2`) | flat `≈ 1.10` except a narrow notch | `\|H(1)\| = 1.1015` |
| moving average `(1/N)Σ z^{−k}` | nulls at `2πk/N` | zeros at the `N`-th roots of unity except 1; group delay `(N − 1)/2` |

### Ex 9 · A sinusoid through a first-order low-pass
`H = 1/(1 − 0.5z^{−1})`, input `cos(πn/3)` (`Ω₀ = π/3`). `|H| = 1/√(1.25 − 0.5) = 1.1547`, `∠H = −arctan(0.5 sin 60°/(1 − 0.5 cos 60°)) = −arctan(0.433/0.75) = −30°`. The output is **`1.155 cos(πn/3 − 30°)`**. The verifier simulates the recursion and projects the last ten periods on `e^{jΩ₀n}`: amplitude `1.1547`, phase `−30.00°`. One trap: the largest output **sample** is only `1.0`, because the samples of a sinusoid at `Ω₀ = π/3` hit `cos` at `−30°`, `30°`, `90°`, … and never at the peak. Read the amplitude from the formula, not from the largest sample.

### Linear-phase FIR filters
If `h[n] = h[N − 1 − n]` (symmetric), then `H(e^{jΩ}) = e^{−jΩ(N−1)/2}·A(Ω)` with `A` **real**: the phase is exactly linear, the group delay is the constant `(N − 1)/2` samples, and there is no phase distortion (the twin of the distortion-free condition of Day 10). For `h = {2, −3, 4, −3, 2}`: `A(Ω) = 4 − 6 cos Ω + 4 cos 2Ω`, delay 2 samples. **Symmetry forces the zeros into reciprocal pairs** `z₀, 1/z₀` (and conjugates); an even-length symmetric filter always has a zero at `z = −1` (`{1, 2, 2, 1}`: `H(−1) = 0`), so it cannot be a high-pass. This is the reason behind 2019 Q3 (§10).

---

## 9. All-pass, minimum-phase, and discrete-time sinusoids

### The all-pass system
`H_ap(z) = (z^{−1} − a)/(1 − az^{−1})`, `|a| < 1` real. **`|H_ap(e^{jΩ})| = 1` for every `Ω`.** The pole is at `a` and the zero at `1/a`: **reciprocals**, the twin of Day 11's mirror images about the `jω` axis. The phase falls from 0 at `Ω = 0` to `−π` at `Ω = π`. The **group delay** is

`τ_g(Ω) = (1 − a²)/(1 + a² − 2a cos Ω)`, always positive, equal to `(1 + a)/(1 − a)` at `Ω = 0`, and with **mean value exactly 1 sample** over a period (a pole inside the circle winds the phase once).

For `a = 0.6`: `τ_g(0) = 4`, and `(1 + a)/(1 − a) = 4` ✓. For `a = 0.5` the delay is `3` samples at `Ω = 0` and `1/3` at `Ω = π`.

![all-pass systems](figures/d12_allpass.png)

**The all-pass condition in a question (2020 Q53).** For `H = K(z − α)/(z + 0.5)` with real `α`: `|e^{jΩ} − α|² = 1 + α² − 2α cos Ω` and `|e^{jΩ} + 0.5|² = 1.25 + cos Ω`. The ratio is constant exactly when `(1 + α²)/1.25 = −2α/1`, that is `α² + 2.5α + 1 = 0`, so **`α = −2` or `α = −0.5`**. The root `−0.5` cancels the pole (`H = K`); the question excludes it with `|α| > 1`, leaving **`α = −2`**, with `|H| = 2|K|`. The rule behind it: **a real all-pass zero is the reciprocal of the pole** (`1/(−0.5) = −2`).

### Minimum-phase systems
A causal, stable system whose zeros are also inside the unit circle is **minimum-phase**: the inverse is causal and stable, and of all the systems with the same `|H|`, it has the **least phase lag and group delay**. Any rational `H` factors as (minimum-phase) × (all-pass): **reflect each outside zero `z₀` to `1/z₀*`** (the magnitude stays the same, after a gain of `|z₀|`). Example (2024 Q24's system): `H = 2(z² + 1.5)/(z² − 1/9)` has zeros `±j1.2247`, outside; its minimum-phase partner `3(z² + 2/3)/(z² − 1/9)` has zeros `±j0.8165` and exactly the same `|H|` (checked at 50 frequencies), with a smaller group delay (checked: the difference has positive mean).

### Discrete-time sinusoids
`cos(Ω₀n + φ)` is periodic **only if `Ω₀/2π` is rational** `= p/q` in lowest terms, and then its **fundamental** period is `q` (Day 7 §2.1). Two further facts matter on the exam:

- **Every multiple of the fundamental period is also a period.** "Has a period of 40" is true when the fundamental period is 40, 20, 10, 8, 5, … , any divisor of 40. "Has **fundamental** period 40" is a stricter statement. (2024 Q56, §10.)
- **`Ω` and `Ω + 2π` are the same signal**, so frequencies above `π` fold back: `cos(1.5πn) = cos(0.5πn)`. Sampling a continuous sinusoid faster than twice its frequency avoids this (Day 10).

### How this day connects
- **Day 13 (DFT).** The DFT of an `N`-point sequence is the DTFT evaluated at `Ω_k = 2πk/N`: `X[k] = X(e^{j2πk/N})`. Everything in §7 carries over, with *circular* replacing *linear* convolution.
- **Filter design (Day 13).** Impulse invariance is the map `z = e^{sT}` of §1; the **bilinear transform** `s = (2/T)(1 − z^{−1})/(1 + z^{−1})` maps the whole left half-plane onto the inside of the unit circle (no aliasing, with a frequency warping).
- **Control (Days 14–19).** Discrete-time control uses `z` exactly as here; continuous-time control uses Day 11's `s`. The pole-location reasoning (stable ⇔ left half-plane / inside the unit circle) is the same.

---

## 10. Past-year questions (all solved, all consistent with the official keys)

Papers and keys: `02_Previous_Year_Papers/<year>/`. **Try each question from the paper first.** The 2019, 2020 and 2021 papers are scanned, and so are the 2019 and 2021 keys: I read the scanned pages by eye, and the options of the figure questions (2019 Q3, 2020 Q14) are described below **as I read the figures**.

| # | Question | Marks | Official answer | Concept it tests |
|---|---|---|---|---|
| 1 | 2019 Q3 (MCQ) | 1 | **D** (scanned key) | Zeros of `H(z)H(1/z)` come in reciprocal and conjugate sets |
| 2 | 2020 Q14 (MCQ) | 1 | **A** | Pole-zero plot from a difference equation |
| 3 | 2020 Q53 (NAT) | 2 | −2 | All-pass: the zero is the reciprocal of the pole |
| 4 | 2021 Q41 (NAT) | 2 | 7.9 to 8.1 (scanned key) | `(1/2π)∫X(e^{jω})Y(e^{−jω})dω = Σx[n]y[n]` |
| 5 | 2024 Q24 (MSQ) | 1 | **A;C;D** | Causal `H(z)`: stability, minimum phase, initial and final value |
| 6 | 2024 Q56 (MSQ) | 2 | **A;D OR A;C;D** | Period of a discrete-time sinusoid (a Day 7 topic) |
| 7 | 2025 Q27 (MSQ) | 1 | **C;D** | What the ROC does and does not say about the DTFT |
| 8 | 2026 Q16 (MCQ) | 1 | **A** | A difference equation whose input zero cancels a pole |

Questions that belong to other days but use this day's tools: **2019 Q29** (an FIR filter that blocks `e^{±jπn/2}`: the zeros of `H(e^{jΩ})`; Day 8 §7), **2019 Q44** (least-squares truncation of a DTFT; Day 9), and the DFT questions (Day 13). 2024 Q56 is really a Day 7 topic (§2.1 there); the question map placed it on Day 12, so it is solved here and §9 has the rule.

### 2019 Q3: the zeros of `H(z)H(1/z)`
Let `H(z)` be the z-transform of a real-valued discrete-time signal `h[n]`. If `P(z) = H(z)H(1/z)` has a zero at `z = ½ + ½j`, and `P(z)` has a total of four zeros, which plot represents all the zeros correctly? As I read the figure: (A) `½ ± ½j` and two zeros far outside, near `2 ± 2j`; (B) four zeros, all in the upper half-plane (near `−2 + 2j`, `2 + 2j`, `−½ + ½j`, `½ + ½j`); (C) `±½ ± ½j`, all four inside the unit circle; (D) `½ ± ½j` and `1 ± j`.

![2019 Q3: the zeros of P(z) and the autocorrelation](figures/d12_pyq_2019q3.png)

Two symmetries fix the answer.
1. **`h` is real**, so `H(z*) = H*(z)`, and a zero at `z₀` forces a zero at `z₀*`: `½ + ½j` brings `½ − ½j`.
2. **`P(1/z) = H(1/z)H(z) = P(z)`**, so a zero at `z₀` forces one at `1/z₀`: `1/(½ + ½j) = 2/(1 + j) = 1 − j`, and its conjugate `1 + j`.

The set `{½ + ½j, ½ − ½j, 1 − j, 1 + j}` has exactly four members and is closed under both operations: **option D**. Option (B) is not conjugate-symmetric. Option (C) has the conjugates but not the reciprocals (`1 − j` is missing). Option (A) has a pair far outside, but `|1/(½ + ½j)| = √2`, not `2√2`: `2 ± 2j` would be the reciprocals of `¼ ∓ ¼j`.

The same fact in the time domain: `P(z) = Σ r[k]z^{−k}` is the z-transform of the **autocorrelation** `r[k] = Σ h[n]h[n + k]`, which is even in `k`. For `h = {1, −1, ½}` (zeros of `H` at `½ ± ½j`): `r = {½, −3/2, 9/4, −3/2, ½}` at `k = −2 … 2`, and `z²P(z)` has degree 4, so four zeros, found numerically at `½ ± ½j` and `1 ± j`. On the unit circle `P(e^{jΩ}) = |H(e^{jΩ})|² ≥ 0`. (The same set results if the given zero belongs to `H(1/z)` rather than to `H(z)`.)

### 2020 Q14: a pole-zero plot from a difference equation
Which one of the following pole-zero plots corresponds to the transfer function of an LTI system characterized by the input-output difference equation `y[n] = Σ_{k=0}^{3}(−1)^k x[n − k]`? As I read the figures: (A) zeros at `1`, `+j`, `−j` and a third-order pole at the origin; (B) zeros at `−1`, `+j`, `−j` and a third-order pole; (C) zeros at `−1` and `e^{±jπ/3}` with a third-order pole; (D) four zeros `1, j, −1, −j` and a fourth-order pole.

![2020 Q14: the pole-zero plot and the magnitude response](figures/d12_pyq_2020q14.png)

`H(z) = 1 − z^{−1} + z^{−2} − z^{−3} = (z³ − z² + z − 1)/z³ = (z − 1)(z² + 1)/z³`. The zeros are `z = 1` and `z = ±j`; the denominator `z³` is a **third-order pole at the origin** (the delays): **option A**.

A second route: the four terms form a geometric series with ratio `−z^{−1}`, so `H = (1 − z^{−4})/(1 + z^{−1}) = (z⁴ − 1)/(z³(z + 1))`. The numerator has the four fourth roots of unity `1, j, −1, −j`, and the factor `z + 1` **cancels the zero at −1**. Option (D) is what you get if you forget the cancellation (it is the system `x[n] − x[n − 4]`); (B) is the plain moving sum `Σx[n − k]`, and (C) is `x[n] + x[n − 3]`. The zeros on the circle are exact nulls: `|H(e^{jΩ})| = 4|sin(Ω/2) cos Ω|` is zero at `Ω = 0` (the zero at 1) and at `Ω = π/2` (the zeros at `±j`), and reaches 4 at `Ω = π`.

### 2020 Q53: the all-pass condition
The transfer function of a stable discrete-time LTI system is `H(z) = K(z − α)/(z + 0.5)`, where `K` and `α` are real numbers. The value of `α` (rounded off to one decimal place) with `|α| > 1`, for which the magnitude response of the system is constant over all frequencies, is ______.

![2020 Q53: the magnitude for several values of α (lower right)](figures/d12_allpass.png)

On the circle `|e^{jΩ} − α|² = 1 − 2α cos Ω + α²` and `|e^{jΩ} + 0.5|² = 1.25 + cos Ω`. The ratio is independent of `Ω` exactly when the two are proportional, `(1 + α²)/1.25 = −2α/1`, that is

`α² + 2.5α + 1 = 0`, so `α = −0.5` or `α = −2`.

The root `−0.5` cancels the pole (`H = K`, trivially flat), and the question excludes it with `|α| > 1`. **`α = −2`**, and `|H| = 2|K|`. The rule to remember: for a real all-pass factor the zero is the **reciprocal of the pole**: `1/(−0.5) = −2`. (The verifier shows that `α = 2, 1.5, −1.5, 3` all give a magnitude that varies with `Ω`.) The stem says "stable": with the pole at `−0.5` that is automatic for a causal system.

### 2021 Q41: an integral of two DTFTs
Consider the signals `x[n] = 2^{n−1}u[−n + 2]` and `y[n] = 2^{−n+2}u[n + 1]`, where `u[n]` is the unit step sequence. Let `X(e^{jω})` and `Y(e^{jω})` be their DTFTs. The value of the integral `(1/2π)∫₀^{2π} X(e^{jω})Y(e^{−jω}) dω` (rounded off to one decimal place) is ______.

![2021 Q41: x[n], y[n] and the product](figures/d12_pyq_2021q41.png)

Do not compute the transforms. By the **generalised Parseval relation** of §7, `(1/2π)∫_{2π}X(e^{jω})Y(e^{−jω})dω = Σ_n x[n]y[n]`. Now `x[n]` is non-zero for `n ≤ 2` and `y[n]` for `n ≥ −1`, so the sum runs over `n = −1, 0, 1, 2`, and every product is `2^{n−1}·2^{−n+2} = 2`: the sum is `4 × 2 =` **8**. (A cross-check in the frequency domain: `X = 2e^{−2jω}/(1 − e^{jω}/2)` and `Y(e^{−jω}) = 8e^{−jω}/(1 − e^{jω}/2)`, so the integrand is `16e^{−3jω}/(1 − e^{jω}/2)²`; the average over a period keeps only the coefficient of `e^{3jω}` in the expansion, `16 × 4/8 = 8`. The verifier also integrates the two summed DTFTs numerically: 8.0000 with imaginary part `< 10⁻⁹`.) The trap is the argument `−ω` of `Y`: without it the integral would be a convolution evaluated at `n = 0`, not an inner product.

### 2024 Q24: a causal `H(z)`, four statements
For a causal discrete-time LTI system with transfer function `H(z) = (2z² + 3)/((z + 1/3)(z − 1/3))`, which of the following statements is/are true? (A) The system is stable. (B) The system is a minimum phase system. (C) The initial value of the impulse response is 2. (D) The final value of the impulse response is 0.

![2024 Q24 (top) and 2026 Q16 (bottom)](figures/d12_pyq_2024q24_2026q16.png)

- **(A) true.** Causal, and both poles `±1/3` are inside the unit circle. (`Σ|h[n]| = 2 + (29/9)/(1 − 1/9) = 5.625`, finite.)
- **(B) false.** Minimum phase needs the **zeros** inside the circle as well as the poles. `2z² + 3 = 0` gives `z = ±j√1.5 = ±j1.2247`, **outside**. (Reflecting them to `±j0.8165`, with gain 3, gives a system with the same `|H|` and less delay: §9.)
- **(C) true.** `h[0] = lim_{z→∞}H(z) = 2`. (Long division: `H = 2 + (29/9)/(z² − 1/9)`.)
- **(D) true.** The poles are inside, so the impulse response decays: `h = {2, 0, 29/9, 0, 29/81, …}` → 0. The final-value theorem agrees: the poles of `(z − 1)H(z)` are `±1/3`, inside the circle, and `lim_{z→1}(z − 1)H(z) = 0·H(1) = 0`.

Key: **A;C;D**.

### 2024 Q56: the period of a discrete-time sinusoid
The radian frequency value(s) for which the discrete time sinusoidal signal `x[n] = A cos(Ωn + π/3)` has a period of 40 is/are ______. (A) `0.15π`, (B) `0.225π`, (C) `0.3π`, (D) `0.45π`.

![2024 Q56: the four sinusoids and their fundamental periods](figures/d12_pyq_2024q56.png)

`x[n + N] = x[n]` for all `n` exactly when `ΩN` is a multiple of `2π`. With `N = 40`: `Ω = 2πm/40 = 0.05π·m`.
- (A) `0.15π = 3 × 0.05π` ✓. (B) `0.225π = 4.5 × 0.05π` ✗ (`Ω/2π = 9/80`, fundamental period **80**). (C) `0.3π = 6 × 0.05π` ✓ (`Ω/2π = 3/20`, fundamental period **20**, and `40 = 2 × 20`). (D) `0.45π = 9 × 0.05π` ✓ (`9/40`, fundamental period 40).

So **"has a period of 40" holds for A, C, D**, while **"has fundamental period 40" holds for A and D only**. The question says "a period of 40", which is the wording of the first reading; the official key lists both readings (**A;D OR A;C;D**), so an answer of either set is accepted. The lesson is §9: *every multiple of the fundamental period is also a period*.

### 2025 Q27: the ROC and the DTFT
Let `x[n]` be a discrete-time signal whose z-transform is `X(z)`. Which of the following statements is/are TRUE? (A) The DTFT of `x[n]` always exists. (B) The ROC of `X(z)` contains neither poles nor zeros. (C) The DTFT exists if the ROC contains the unit circle. (D) If `x[n] = αδ[n]`, then the ROC is the entire z-plane.

- **(A) false.** `2ⁿu[n]` has ROC `|z| > 2`, the unit circle is outside it, and the sum `Σ2ⁿe^{−jΩn}` explodes.
- **(B) false.** The ROC never contains a **pole**, but it can contain **zeros**: `x = δ[n] − 0.5δ[n − 1]` has `X = (z − 0.5)/z`, a zero at `z = 0.5`, and its ROC is every `z ≠ 0`, which includes `0.5`.
- **(C) true.** The unit circle in the ROC means `Σ|x[n]| < ∞`, and then the DTFT is `X(e^{jΩ})`. (It is an "if": the DTFT can also exist in a weaker sense when the circle is outside the ROC, such as the ideal low-pass sequence; that does not affect the statement.)
- **(D) true.** `αδ[n] ↔ α`, a constant, so the sum converges for every `z`.

Key: **C;D**.

### 2026 Q16: a difference equation whose input cancels a pole
The response of a discrete time system obeys `y[n] = (5/6)y[n − 1] − (1/6)y[n − 2] + x[n]`. The input is `x[n] = δ[n] − (1/3)δ[n − 1]`. Which of the following is TRUE for `y[n]`? (A) Stable and causal response. (B) Stable and non-causal. (C) Unstable and causal. (D) Unstable and non-causal.

Take the transform of the equation: `H(z) = 1/(1 − (5/6)z^{−1} + (1/6)z^{−2}) = z²/((z − ½)(z − ⅓))`, and `X(z) = 1 − (1/3)z^{−1} = (z − ⅓)/z`. Then

`Y(z) = H(z)X(z) = z/(z − ½)`, so **`y[n] = (½)ⁿ u[n]`**:

it decays, and it starts at `n = 0`. **Stable and causal: option A.** (Directly: `y[0] = 1`, `y[1] = 5/6 − 1/3 = 1/2`, `y[2] = (5/6)(1/2) − 1/6 = 1/4`.) The zero of the input at `⅓` cancels the pole at `⅓`, leaving only the pole at `½`. Both poles were inside the circle anyway (the stability triangle of §6: `a₁ = −5/6`, `a₂ = 1/6`), so the cancellation changes the shape of `y` but not its stability. **Beware** of a cancellation with a pole *outside* the circle: the system would still be unstable, and any non-zero initial state or any slightly different input would excite the hidden mode.

---
## 11. Practice (answers at the end of this section)

**P1 · One `X(z)`, three ROCs.** `X(z) = 2z/((z − 1)(z − 0.5))`. Find `x[n]` for (a) `|z| > 1`, (b) `0.5 < |z| < 1`, (c) `|z| < 0.5`; for (a) give `x[0]` and `x[∞]` from the theorems. Does any of the three sequences have a DTFT?

**P2 · Shift, then multiply by `n`.** `x[n] = 0.5ⁿu[n]` and `y[n] = n·x[n − 1]`. Find `Y(z)` and its ROC, and explain why `n·x[n − 1]` differs from `(n − 1)·x[n − 1]`.

**P3 · Final values.** (a) `X(z) = (2z² + z)/((z − 1)(z − 0.5))`, causal: find `x[0]` and `x[∞]`, and `x[n]`. (b) Can the final-value theorem be used for `X(z) = z/(z² + 1)`? What does `x[n]` do?

**P4 · A second-order system.** `y[n] = 0.8y[n − 1] − 0.15y[n − 2] + x[n]`. Find the poles, say whether the causal system is stable, find `h[n]`, the DC gain `H(1)`, and `|H(e^{jπ})|`.

**P5 · An all-pass section.** `H(z) = (0.5 − z^{−1})/(1 − 0.5z^{−1})`. Show that `|H| = 1`, and find the group delay at `Ω = 0` and `Ω = π` and its mean over one period.

**P6 · A one-sided exponential.** `x[n] = 0.6ⁿu[n]`. Find `|X(e^{jπ/2})|` and `∠X`, the energy `Σx²[n]`, and the DTFT of `(−1)ⁿx[n]`.

<details>
<summary><b>Answers</b></summary>

- **P1:** `X/z = 2/((z − 1)(z − 0.5)) = 4/(z − 1) − 4/(z − 0.5)`, so `X = 4z/(z − 1) − 4z/(z − 0.5)`. (a) `|z| > 1`: both poles are inside the ROC's inner edge, both terms right-sided: **`x[n] = 4(1 − 0.5ⁿ)u[n]`**; `x[0] = 0` (degree 1 over degree 2, so `X(∞) = 0`) and `x[∞] = lim (z − 1)X = 2/0.5 =` **4** (the pole at 1 is simple, the other is inside) ✓. (b) `0.5 < |z| < 1`: the pole at `1` is now outside the ROC, so its term is left-sided: **`x[n] = −4u[−n − 1] − 4(0.5)ⁿu[n]`**. (c) `|z| < 0.5`: both terms left-sided: **`x[n] = (−4 + 4(0.5)ⁿ)u[−n − 1]`**. **None has a DTFT**: the pole at `z = 1` is on the unit circle, so the circle is never inside an ROC (in (a) the sequence tends to 4 as `n → ∞`, in (b) it tends to −4 as `n → −∞`, and in (c) it blows up as `n → −∞`: none is absolutely summable).
- **P2:** `x[n − 1] ↔ z^{−1}·z/(z − 0.5) = 1/(z − 0.5)`. Multiplying by `n` is `−z d/dz`: `−z·(−1)/(z − 0.5)² =` **`z/(z − 0.5)²`**, ROC `|z| > 0.5`. Check: `y[1] = 1·x[0] = 1` and `y[2] = 2·0.5 = 1`, the coefficients of `z^{−1} + z^{−2} + …`. With `(n − 1)x[n − 1]` the factor is the shifted index: it is `z^{−1}` times the transform of `n x[n]`, that is `0.5/(z − 0.5)²`, a different sequence (`y[1] = 0`).
- **P3:** (a) `x[0] = lim X = 2`. The pole at `1` is simple and `0.5` is inside, so `x[∞] = lim (z − 1)X = (2 + 1)/0.5 =` **6**. Partial fractions: `X/z = (2z + 1)/((z − 1)(z − 0.5)) = 6/(z − 1) − 4/(z − 0.5)`, so **`x[n] = 6 − 4(0.5)ⁿ`**, `n ≥ 0`: `x[0] = 2`, `x[∞] = 6` ✓. (b) **No.** The poles `±j` are on the unit circle. `x[n] = sin(πn/2)u[n] = 0, 1, 0, −1, 0, 1, …` never settles, while the formula would give `lim (z − 1)z/(z² + 1) = 0`.
- **P4:** the characteristic polynomial `z² − 0.8z + 0.15 = (z − 0.5)(z − 0.3)`: poles **0.5 and 0.3**, both inside, so the causal system is **stable**. `H = z²/((z − 0.5)(z − 0.3))`, so **`h[n] = (2.5(0.5)ⁿ − 1.5(0.3)ⁿ)u[n]`** (`h[0] = 1`, `h[1] = 0.8` ✓). `H(1) = 1/((1 − 0.5)(1 − 0.3)) =` **2.857**, which is also `Σh[n]`. `H(e^{jπ}) = 1/((1 + 0.5)(1 + 0.3)) =` **0.513**: the response to `cos(πn)` is `0.513 cos(πn)` (simulated: 0.5128).
- **P5:** with `a = 0.5`, the group delay `(1 − a²)/(1 + a² − 2a cos Ω)` is **3 samples** at `Ω = 0` (`(1 + a)/(1 − a)`) and **1/3 sample** at `Ω = π` (`(1 − a)/(1 + a)`); its **mean over a period is exactly 1**. (Pole at `0.5`, zero at `2`: reciprocals.)
- **P6:** `X = 1/(1 − 0.6e^{−jΩ})`; at `Ω = π/2`, `e^{−jΩ} = −j`, so `X = 1/(1 + 0.6j)`: **`|X| = 1/√1.36 = 0.857`** and **`∠X = −arctan 0.6 = −30.96°`**. Energy `Σ0.36ⁿ = 1/(1 − 0.36) =` **1.5625**, which is also `(1/2π)∫|X|²dΩ` by Parseval. `(−1)ⁿx[n] = (−0.6)ⁿu[n] ↔` **`1/(1 + 0.6e^{−jΩ})`** = `X(e^{j(Ω − π)})`: the spectrum slides by `π`, turning a low-pass into a high-pass.
</details>

---

## 12. The mistakes that cost marks (checklist)

1. **Giving `X(z)` without its ROC.** `z/(z − 0.8)` is `0.8ⁿu[n]` for `|z| > 0.8` and `−0.8ⁿu[−n − 1]` for `|z| < 0.8` (§2).
2. **Choosing the wrong side when inverting.** A pole **inside** the ROC's inner boundary (smaller than `|z|`) gives a right-sided term; a pole **outside** the ROC gives a left-sided term (§5, P1).
3. **Counting ROCs wrongly.** The number is (distinct pole **magnitudes**, non-zero) + 1. Poles at `+0.5` and `−0.5` count once, and a pole at `z = 0` does not count (§2).
4. **Reading the powers of `z` backwards.** A causal sequence has only **negative** powers `z^{−n}`; an advance `z^{k}` is non-causal (§1, Ex 1).
5. **"ROC outside the outermost pole, so causal."** It must also contain `z = ∞`: `z²/(z − 0.5)` is non-causal (Ex 7).
6. **Treating a pole at `z = 0` as unstable.** It is a delay. It changes the phase, never the stability or `|H|` (§3, 2020 Q14).
7. **"Stable ⇔ poles inside the unit circle" for every system.** That is for **causal** systems. Stability is "unit circle in the ROC", and a stable non-causal system has poles on both sides (§6).
8. **Calling poles on the unit circle stable.** `u[n]` and `(−1)ⁿ` are marginal, and not BIBO stable (§3).
9. **Using the final-value theorem without checking the poles.** It returns `0` for `2ⁿu[n]`, `(−1)ⁿu[n]` and `cos(0.5n)u[n]`, which have no limit. Cancel common factors first (§5, P3b).
10. **Applying the initial-value theorem to a non-causal sequence.** `x[0] = X(∞)` is a causal-only statement; for an advance the limit is infinite (Ex 1).
11. **The order of a shift and a multiplication by `n`.** `n·x[n − 1]` is not `(n − 1)x[n − 1]` (P2).
12. **A unilateral shift without the initial conditions.** `Z{y[n − 1]} = z^{−1}Y + y[−1]` (Ex 8).
13. **The sign of the multiplication rule.** `n x[n] ↔ −z dX/dz` (Ex 2).
14. **`X(z/a)` or `X(az)`?** `aⁿx[n] ↔ X(z/a)`, and every pole radius is multiplied by `|a|` (§4).
15. **Time reversal.** `x[−n] ↔ X(1/z)`: a pole at `p` moves to `1/p`, and the ROC inverts (§4).
16. **Confusing `Ω` (rad/sample) with `ω` (rad/s).** `Ω = ωT`; the DTFT repeats every `2π`, so frequencies above `π` alias (§7).
17. **"The DTFT always exists."** It needs the unit circle in the ROC (`Σ|x| < ∞`), or impulses in the generalised sense (2025 Q27 A).
18. **"The ROC contains neither poles nor zeros."** It contains no poles, but it can contain zeros (2025 Q27 B).
19. **Substituting `z = e^{jΩ}` when the circle is not in the ROC.** `2ⁿu[n]` has no DTFT, and a pole on the circle adds an impulse (§7).
20. **"A sinusoid is always periodic."** `cos(Ωn)` is periodic only if `Ω/2π` is rational, its **fundamental** period is the denominator in lowest terms, and every multiple of it is also a period (2024 Q56).
21. **Reading the amplitude from the largest output sample.** A sampled sinusoid need not hit its peak: use `A|H(e^{jΩ})|` (Ex 9).
22. **The all-pass zero.** It is the **reciprocal** of the pole (`1/a`, or `1/a*`), not its negative; and the cancelling root `−0.5` of 2020 Q53 is excluded by `|α| > 1`.
23. **Assuming `H(z)H(1/z)` has only the zeros of `H`.** Its zeros come in reciprocal pairs and conjugate pairs (2019 Q3).
24. **Calling `2z² + 3` minimum phase.** Minimum phase needs every zero inside the circle too (2024 Q24 B).
25. **Forgetting that a symmetric even-length FIR filter has a zero at `z = −1`.** It can never be a high-pass (§8).

---

## 13. One-page formula sheet (copy this)

```
TRANSFORM   bilateral X(z) = Σ x[n] z^{−n};  unilateral Σ_{n≥0}.   z^{−1} = one-sample delay.   z = e^{sT}: left half-plane -> inside the circle, jω axis -> circle, ω and ω+2π/T -> same z.
            DTFT X(e^{jΩ}) = X(z) at z = e^{jΩ} ONLY IF the unit circle is in the ROC.
ROC         a ring (depends on |z| only); no poles inside; zeros allowed.   Right-sided: |z| > r_max (outside the outermost pole; includes ∞ only if causal).   Left-sided: |z| < r_min (includes 0 only if anti-causal).
            Two-sided: ring.   Finite duration: all z except 0 and/or ∞.   Same X(z), different ROC, different x[n]:  z/(z−a) = aⁿu[n] (|z|>|a|)  or  −aⁿu[−n−1] (|z|<|a|).
            Number of ROCs = (distinct non-zero pole magnitudes) + 1.   Sum: ROC contains the intersection (larger if a pole cancels).
PAIRS       δ <-> 1;  δ[n−k] <-> z^{−k};  u <-> z/(z−1);  aⁿu <-> z/(z−a);  n aⁿu <-> az/(z−a)²;  n²aⁿu <-> az(z+a)/(z−a)³;  a^{|n|} <-> z(1−a²)/((z−a)(1−az)), |a|<|z|<1/|a|;
            cos Ω0 n u <-> (z² − z cos Ω0)/(z² − 2z cos Ω0 + 1);  sin Ω0 n u <-> z sin Ω0/(z² − 2z cos Ω0 + 1);  aⁿ cos, aⁿ sin: replace z by z/a.
PROPERTIES  x[n−k] <-> z^{−k}X;  x[n+k] <-> z^{k}X (∞ leaves the ROC);  aⁿx <-> X(z/a);  e^{jΩ0 n}x <-> X(e^{−jΩ0}z);  x[−n] <-> X(1/z);  n x <-> −z dX/dz;  x∗h <-> XH;
            Σ_{k≤n} x <-> X/(1−z^{−1});  x[n/L] <-> X(z^L);  x* <-> X*(z*).   Unilateral: y[n−1] <-> z^{−1}Y + y[−1];  y[n−2] <-> z^{−2}Y + z^{−1}y[−1] + y[−2].
INVERSE     improper -> divide first;  partial fractions in X/z;  the ROC decides each term's side (pole inside the ROC edge: right-sided);  long division: descending powers for causal, ascending for anti-causal;
            1/(1−p z^{−1})² <-> (n+1)pⁿ u[n];  complex poles r e^{±jθ} -> rⁿ cos(θn + φ).
IVT / FVT   x[0] = lim_{z→∞} X(z) (causal only);   x[∞] = lim_{z→1} (1 − z^{−1})X(z) only if all poles of (1 − z^{−1})X are strictly inside |z| = 1 (fails: 2ⁿ, (−1)ⁿ, cos Ωn).   Cancel common factors first.
SYSTEM      H = B(z)/A(z);  y[n] + a1 y[n−1] + ... = b0 x[n] + ...;  FIR = all poles at 0;  DC gain H(1);  gain at Ω = π: H(−1).   zero-input + zero-state;  zⁿ -> H(z) zⁿ (eigenfunction).
STABILITY   causal <-> ROC outside the outermost pole AND contains ∞ (deg N ≤ deg D);   BIBO stable <-> unit circle in the ROC;   causal AND stable <-> all poles strictly inside |z| < 1 (zeros never matter).
            z² + a1 z + a2: both roots inside <-> |a2| < 1 and |a1| < 1 + a2.   Poles on the circle: marginal, not BIBO stable.   Minimum phase: poles AND zeros inside.
DTFT        X(e^{jΩ}) = Σ x[n] e^{−jΩn};  x[n] = (1/2π) ∫_{2π} X e^{jΩn} dΩ;  period 2π;  exists if Σ|x| < ∞.   Real x: |X| even, ∠X odd.   Real even x: X real even.   Real odd x: X imaginary odd.
            aⁿu <-> 1/(1−a e^{−jΩ});  rectangle of N: e^{−jΩ(N−1)/2} sin(NΩ/2)/sin(Ω/2) (nulls 2πk/N);  sin(Ωc n)/(πn) <-> ideal low-pass;  1 <-> 2πΣδ(Ω−2πk);  u <-> 1/(1−e^{−jΩ}) + πΣδ(Ω−2πk).
            x[n−k] <-> e^{−jΩk}X;  e^{jΩ0 n}x <-> X(Ω−Ω0);  (−1)ⁿx <-> X(Ω−π);  x[−n] <-> X(−Ω);  n x <-> j dX/dΩ;  x[n/L] <-> X(LΩ);  xy <-> (1/2π)∫X(θ)Y(Ω−θ)dθ (periodic).
            Parseval Σ|x|² = (1/2π)∫|X|²;   Σ x[n]y[n] = (1/2π)∫_{2π} X(e^{jΩ}) Y(e^{−jΩ}) dΩ.   Samples x[n] = xc(nT): X(e^{jΩ}) = (1/T) Σ_k Xc(j(Ω − 2πk)/T).
FREQ RESP   H(e^{jΩ}) = H(z) on the circle;  cos(Ω0 n + φ) -> |H(e^{jΩ0})| cos(Ω0 n + φ + ∠H);   |H| = |K| Π(dist to zeros)/Π(dist to poles);  zero on the circle = null;  pole near the circle = peak.
            group delay τ = −dφ/dΩ;  linear phase <-> h[n] = ±h[N−1−n], τ = (N−1)/2, zeros in reciprocal pairs, even length symmetric -> zero at z = −1.
ALL-PASS    (z^{−1} − a)/(1 − a z^{−1}):  |H| = 1;  pole a, zero 1/a;  τ(Ω) = (1−a²)/(1 + a² − 2a cos Ω), τ(0) = (1+a)/(1−a), mean over a period = 1.   H(z)H(1/z) zeros: reciprocal + conjugate sets.
PERIODICITY cos(Ω0 n + φ) periodic <-> Ω0/2π = p/q rational (lowest terms): FUNDAMENTAL period q;  every multiple of q is also a period.   Ω and Ω + 2π are the same signal.
```

---

## 14. Self-test before you move to Day 13

You are ready if you can, **without looking**:

- [ ] write the bilateral and unilateral definitions, say why `z^{−1}` is a delay, and draw the map `z = e^{sT}` (left half-plane, `jω` axis, vertical and horizontal lines)
- [ ] state the ROC rules (a ring, no poles, right- or left-sided, finite duration, `0` and `∞`) and find the ROC of a given sequence
- [ ] list the sequences that share a given `X(z)`, count the ROCs, and say which one has a DTFT
- [ ] write the table of pairs of §3 from memory, and describe the impulse response for each pole position
- [ ] apply the shift and advance (with the ROC at `0` and `∞`), `z`-scaling, reversal, multiplication by `n` (with its sign), convolution and accumulation rules
- [ ] invert a rational `X(z)` with simple, repeated, complex and improper terms, using the ROC to choose the side, and by long division
- [ ] state the conditions of the initial- and final-value theorems, and give three sequences where the final-value theorem fails
- [ ] go from a difference equation to `H(z)` and back, solve it with initial conditions, and separate the zero-input from the zero-state response
- [ ] read causality and stability from the ROC and the poles, and use the second-order stability triangle
- [ ] define the DTFT, state its period, its existence condition and its symmetries, and write the pairs and properties of §7
- [ ] use the generalised Parseval relation (2021 Q41) and explain the impulses in the DTFT of `u[n]` and of a sinusoid
- [ ] compute `|H(e^{jΩ})|` and `∠H` from the pole-zero geometry, and write the steady-state response to a sampled sinusoid
- [ ] define all-pass, minimum-phase and linear-phase systems, and find the zero of a real first-order all-pass section
- [ ] decide whether a discrete-time sinusoid is periodic and find its fundamental period
- [ ] score at least 17/20 on `Day12_Conceptual_Questions.md`

**Day 13 preview:** the **DFT** is the DTFT of a finite sequence sampled at `N` equally spaced frequencies, `X[k] = X(e^{j2πk/N})`: a finite sum, computed fast by the FFT. Sampling the spectrum makes the time sequence periodic, so convolution becomes **circular** and a linear convolution needs zero-padding to length `L + M − 1`. Then filter design: the **window method** for FIR filters (linear phase by symmetry, §8) and the **bilinear transform** `s = (2/T)(1 − z^{−1})/(1 + z^{−1})` for IIR filters, the mapping of §1 with no aliasing. The day ends with a timed Signals past-year set built from Days 7–13.

---

## 15. Sources and further reading

**Pages read for this note.** Research passes read the Wikipedia pages below through a page-reading tool. I give the coverage of each and mark what came back verbatim; the quoted phrases are as that tool returned them. Every statement that matters was also verified numerically in this repository.

- [Wikipedia: Z-transform](https://en.wikipedia.org/wiki/Z-transform). **Read in part:** about 61 % (39,950 of 65,733 characters) came back verbatim; the rest came back only as a summary, which I did not rely on, and the verbatim text stops inside the bilinear-transform subsection. From the verbatim part: the bilateral and unilateral definitions; the ROC as "the set of points in the complex plane for which the Z-transform summation absolutely converges", which "creates a circular band"; "If we need a causal system then the ROC must contain infinity"; "If the ROC contains the unit circle (i.e., |z|=1) then the system is stable"; "If we need both stability and causality, all the poles of the system function must be inside the unit circle"; the DTFT as the transform "evaluated along the z-domain's unit circle"; the initial-value theorem "If x[n] is causal, then x[0] = lim_{z→∞} X(z)" and the final-value theorem "If the poles of (z−1)X(z) are inside the unit circle, then x[∞] = lim_{z→1}(z−1)X(z)"; "the s-domain's left half-plane maps to the area inside the z-domain's unit circle"; and the rows for delay, advance, `z`-scaling, time reversal and convolution. **Flagged:** the tool reported that the page has a sentence saying a causal system gives positive powers of `z` (the opposite of its own example and of §1 here), a garbled algebra step in one example, and an odd `kT` in the Fourier-relationship equation: I used none of them. **Not read verbatim:** the rules for the ROC of a finite-duration sequence and the literal statement `z = e^{sT}`; both are verified in this repository instead.
- [Wikipedia: Discrete-time Fourier transform](https://en.wikipedia.org/wiki/Discrete-time_Fourier_transform). **Read in part:** about 71 % (39,930 of 56,116 characters) came back verbatim, ending in the reference list, so every body section was in the verbatim part. Used: the DTFT is "a periodic function of angular frequency, with periodicity 2π"; the DTFT is a Fourier series "that can also be expressed in terms of the bilateral Z-transform" with `z = e^{iω}`; it is a periodic summation of the continuous Fourier transform (Poisson summation); the table rows for `u[n]` (`1/(1 − e^{−iω}) + πΣδ(ω − 2πk)`), Parseval, convolution and periodic convolution. **Flagged:** the derivative-in-frequency row and the Hilbert-transform row look garbled, so I derived the rule `n x[n] ↔ j dX/dΩ` myself and checked it. **Not on the read part:** the existence conditions (absolutely or square summable) and the constant-sequence row: those are mine, checked here, and the handbook (p. 3.61) says "absolutely summable".
- [Wikipedia: All-pass filter](https://en.wikipedia.org/wiki/All-pass_filter) (read in full for Day 11, about 33,309 characters) and [Wikipedia: Minimum phase](https://en.wikipedia.org/wiki/Minimum_phase) (read in full, about 41,822 characters; several sections carry "no sources" or "dubious" banners): I rely only on the statements quoted in Day 11 §15 (the unit magnitude and reciprocal-style pole and zero; the unique factorisation into minimum phase and all-pass; the minimum group delay). The discrete-time group delay `(1 − a²)/(1 + a² − 2a cos Ω)` and its mean of 1 sample are derived and verified here.
- **Gate-O-Pedia handbook** (`01_Notes/`), pp. 3.51 – 3.64. I read the text extraction of those pages (Greek letters and some symbols are lost) and compared **structure and content**: the bilateral and unilateral definitions, the ROC tables (pp. 3.56 – 3.58), the properties including accumulation (p. 3.57), the initial- and final-value theorems with their conditions (p. 3.60), and the DTFT definition, pairs, properties and the Parseval relations (pp. 3.61 – 3.64). **One error found (in the text extraction):** the unilateral table entry on p. 3.59 (3) prints the denominator of `cos Ω₀n` as `Z² + 2Z cos Ω₀ n + 1`, with a plus sign and a stray `n`; the correct denominator is `z² − 2z cos Ω₀ + 1`, and the bilateral table on p. 3.54 has it right. **One loose statement:** p. 3.61 says a "well defined" DTFT needs `x[n]` absolutely summable and then lists "all energy signal" under it; energy signals need not be absolutely summable (§7). The handbook has **no** material on FIR or IIR filter design (it is Day 13 here), and nothing on all-pass, minimum-phase or group-delay ideas for sequences, so §8 and §9 are built here.

**Standard results not taken from those pages, so derived and verified in this repository** (`tools/verify_day12.py`): every pair of §3 and §7 by direct summation at a complex `z` or on a frequency grid; every ROC statement of §2 (where the sum converges and where it explodes, the three sequences of one `X(z)`, the count of ROCs, a sum whose ROC is larger than the intersection); every property of §4 and §7; the inverse transforms, the causal and anti-causal long division, and the improper ratio of §5; the initial- and final-value examples and counter-examples; the difference-equation results, the `z²/(z − 0.5)` causality trap, the stability triangle (20,000 random points), and the unilateral shift rules with initial conditions; the map `z = e^{sT}` and impulse invariance; the DTFT facts (periodicity, symmetries, Parseval and its generalisation, periodic convolution, the area of the impulse in `u[n]`, the windowed cosine, and Poisson summation for a sampled Gaussian); the frequency-response geometry, the notch, the moving average and the symmetric FIR; the all-pass, group-delay, 2020 Q53 and minimum-phase results; and every worked example, practice answer, conceptual-question answer and past-year solution.

**Not verified numerically:** the mean-square (Gibbs) convergence of the DTFT of an energy signal such as the ideal low-pass sequence (standard; only the windowed cosine is checked); the **general** statements that a minimum-phase system has the least group delay and that every rational `H` factors into minimum-phase times all-pass (standard; checked on one example each); the remark that the bilinear transform maps the left half-plane into the unit disc (standard; not checked in this day's verifier); and the qualitative remark that an unstable system has no steady state.

**About the answer keys.** The 2020 key and the 2024 – 2026 keys have a text layer and were read directly: 2020 Q14 is A, 2020 Q53 is −2, 2024 Q24 is A;C;D, 2024 Q56 is "A;D OR A;C;D", 2025 Q27 is C;D, and 2026 Q16 is A. The 2019 and 2021 keys are scanned images, which I read **by eye**: 2019 Q3 is D (the same page reads Q1 D, Q2 C, Q4 B) and 2021 Q41 is 7.9 to 8.1. The 2019, 2020 and 2021 question papers are scanned too: I read 2019 Q3, 2020 Q14, 2020 Q53 and 2021 Q41 from the page images, and the option figures of 2019 Q3 and 2020 Q14 are described as I read them.

**Recommended practice:** Gate-O-Pedia pp. 3.51 – 3.64, read after this note and with the two cautions above in mind; the lectures of MIT OCW 6.003 (Signals and Systems) or the NPTEL Signals and Systems course for the group-delay, all-pass and minimum-phase material the handbook lacks (I did not extract their text for this note); and any standard Signals and Systems text for the ROC rules (not consulted here).
