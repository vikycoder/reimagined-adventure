# Day 17 — Control Systems IV: The Root Locus

**Covers:** the **closed-loop poles as the gain moves** · the **angle and magnitude conditions** · the **direct** (`K > 0`, negative feedback) and **complementary** (`K < 0`, positive feedback) loci · the construction rules: **branches, real axis, asymptotes and centroid, break-away and break-in points, angles of departure and arrival, the `jω` crossing, the gain at a point** · a **given damping ratio** · the effect of **adding poles and zeros** · the **sum of the closed-loop poles** · a locus in a **parameter other than the gain** · the **circle** results of the handbook
**Matches:** Day 17 of `03_Study_Plans/20_Day_Plan_Networks_Signals_Control.md` (Gate-O-Pedia pp. 4.38 – 4.45)
**Time:** about 6 hours
**Companion:** `Day17_Conceptual_Questions.md` (20 GATE-style conceptual questions with solutions)
**Needs from earlier days:** Day 14 (the closed-loop transfer function `G/(1 + GH)` and the characteristic equation `1 + GH = 0`), Day 15 (pole position ↔ damping ratio, natural frequency, settling time), Day 16 (the Routh array, the marginal gain, conditional stability).

> **Why this day matters.** The root locus has **five past-year questions, 8 marks** (2020 – 2026): **2020 Q40** (2 marks: where the break points lie), **2022 Q22** (1: which `G(s)` gives a locus of five straight rays), **2024 Q38** (2: the zero position `α` for closed-loop poles at `−1 ± j√3`), **2025 Q26** (1, MSQ: is `−1 + j` on the locus?) and **2026 Q40** (2: the gain and zero for poles at `−3 ± j√5`). Only two of the five need a rule of the locus (the break points and the centroid). **Three are solved by matching the characteristic polynomial, or by one angle test, without drawing anything**. So the skill is twofold: know **which** rule answers the question (§10 says which), and know the few rules well enough to sketch a locus in two minutes when a question really asks for the picture. The rules also explain the stability results of Day 16: every `jω` crossing you computed there (`K = 6, 48, 160, 1386`) is a point where a branch of a locus crosses the imaginary axis.

Every number in this note is re-checked by `tools/verify_day17.py` (148 checks). The locus is **never taken from the rules it is meant to test**: every closed-loop pole comes from root finding of `D(s) + K N(s) = 0`, and the rules are compared with it on **random loops**: the angle and magnitude conditions on 4,415 closed-loop poles (`K > 0`) and 4,470 (`K < 0`); the real-axis rule on 3,744 points; the end points, the number of branches, the asymptotes and the centroid on 300 loops; the sum of the closed-loop poles; the break points (280 valid ones, each a double root of the characteristic polynomial); the departure and arrival angles on 300 loops for each of the two loci; and the `jω` crossings against a direct count of right-half-plane poles. The five past-year questions are solved **independently of their keys** and then compared with the official key PDFs.

## How to use this note

| Step | What | Time |
|---|---|---|
| 1 | Read §1–§2 (the idea, the two conditions, which locus is which). **Do Ex 1 with the solution covered** | 35 min |
| 2 | Read §3–§4 (branches, the real axis, asymptotes). **Do the first half of Ex 2** | 35 min |
| 3 | Read §5 (break points). **Do Ex 2 (second half) and Ex 3** | 45 min |
| 4 | Read §6–§7 (angles of departure and arrival, the `jω` crossing, the gain at a point). **Do Ex 4 and Ex 5** | 50 min |
| 5 | Read §8 (effect of poles and zeros, the sum rule, a locus in another parameter). **Do Ex 6 and Ex 7** | 35 min |
| 6 | Read §9 (the complementary locus, multiple poles, conditional stability). **Do Ex 8 and Ex 9** | 35 min |
| 7 | Do §10: the five past-year questions. Try each one from the paper first | 35 min |
| 8 | Do §11 practice, then read §12 (mistakes) | 35 min |
| 9 | Take the **20 conceptual questions** (timed), then copy §13 onto your Control formula sheet | 40 min |

---

## 1. What the root locus is

### 1.1 The idea

The closed-loop poles are the roots of the **characteristic equation** `1 + G(s)H(s) = 0` (Day 14). Write the loop gain as a **gain `K` times a monic rational function**:

`G(s)H(s) = K · F(s)`,   `F(s) = N(s)/D(s) = (s − z₁)(s − z₂)⋯(s − z_Z) / [(s − p₁)(s − p₂)⋯(s − p_P)]`.

Then the characteristic equation is

`D(s) + K N(s) = 0`,   equivalently   `1 + K F(s) = 0`,   equivalently   `F(s) = −1/K`.

The **root locus** is the set of all roots of this equation as `K` goes from `0` to `∞`. At `K = 0` the roots are the **poles** of `F` (the open-loop poles); as `K → ∞` they move to the **zeros** of `F`, or off to infinity if there are fewer zeros than poles. You get the whole family of closed-loop pole positions in **one picture**, instead of solving a new polynomial for every `K`. That is what makes it a design tool: it shows, in one view, which gains give which damping ratio, which give instability (the branches that cross into the right half-plane), and what adding a pole, a zero or a compensator does (§8).

![The two conditions at one point: the angles and distances seen from the poles of F(s) = 1/(s(s+2)), and the locus with four gains marked](figures/d17_angle_mag.png)

### 1.2 `K` is the gain of the **monic** form

`P` is the number of poles, `Z` the number of zeros (`P ≥ Z` for a physical loop). **`K` multiplies the monic form**, with every factor written `(s − a)`. It is **not** the DC gain and it is **not** the gain in the time-constant form:

- `K (1 + 0.5 s)/(s (1 + 0.2 s))` is `2.5 K (s + 2)/(s (s + 5))`: the monic gain is `2.5 K`.
- `10(s + 2)/(s (s + 5))` has monic gain 10; in the time-constant form it is `4(1 + s/2)/(s(1 + s/5))`, whose constant 4 is the velocity constant `K_v`, not the monic gain.

If a question gives a loop in time-constant form, convert it **before** reading a gain off the locus. A factor written `(a − s)` instead of `(s − a)` hides a minus sign: that changes which locus you are drawing (§2.2).

### 1.3 What the locus does not show

The locus shows the closed-loop **poles** only. The closed-loop **zeros** do not move with `K`: for unity feedback they are the zeros of `G`; with `H ≠ 1` they are the zeros of `G` **and the poles of `H`** (not the zeros of `GH`). So a zero of `H` makes the locus bend toward it, but it is **not** a zero of `C(s)/R(s)`; this matters for the step response (overshoot caused by closed-loop zeros, Day 15). Verified on a small loop in the verifier: with `G = K(s + 1)/(s(s + 2))` and `H = (s + 5)/(s + 3)`, the numerator of `G/(1 + GH)` is `K(s + 1)(s + 3)`.

---

## 2. The angle and magnitude conditions

### 2.1 The two conditions

A complex number `s₀` is a closed-loop pole for some `K` exactly when `F(s₀) = −1/K` for a real `K`. Take the magnitude and the angle of both sides:

| Condition | For `K > 0` (direct locus) | For `K < 0` (complementary locus) |
|---|---|---|
| **Angle** | `∠F(s₀) = 180°` (mod 360°): an **odd** multiple of 180° | `∠F(s₀) = 0°` (mod 360°): an **even** multiple of 180° |
| **Magnitude** | `K = 1/\|F(s₀)\|` | `−K = 1/\|F(s₀)\|` |

with

`∠F(s₀) = Σ ∠(s₀ − zᵢ) − Σ ∠(s₀ − pⱼ)`,   `1/|F(s₀)| = Π |s₀ − pⱼ| / Π |s₀ − zᵢ|`.

Each `∠(s₀ − a)` is the angle of the **vector from the pole or zero `a` to the test point `s₀`**, measured from the positive real axis. In words: **zero angles add, pole angles subtract; the locus is the set of points where the total is 180°** (odd). The magnitude condition then gives the gain **at** such a point: `K = (product of the distances to the poles)/(product of the distances to the zeros)`.

**The two conditions are not interchangeable.** The magnitude condition can always be satisfied by some `K` (take `K = 1/|F(s₀)|`), so it says nothing about whether the point is on the locus. **Only the angle condition decides that.** This is exactly the trap of 2025 Q26 (§10). The verifier confirms both conditions on 4,415 closed-loop poles of random loops (worst angle error `1.4×10⁻⁸` degrees, worst magnitude error `8.8×10⁻¹⁰`), and the complementary versions on 4,470 poles.

### 2.2 Which locus is it? (handbook p. 4.38)

What decides the locus is the **sign of `K` in `1 + K F(s) = 0` with `F` monic**:

| Feedback | Characteristic equation (`F` monic) | Locus for `K` from 0 to ∞ |
|---|---|---|
| negative, gain `+K` | `1 + K F = 0` | **direct** (DRL): angle 180° |
| positive, gain `+K` | `1 − K F = 0` | **complementary** (CRL): angle 0° |
| negative, gain `−K` | `1 − K F = 0` | complementary |
| positive, gain `−K` | `1 + K F = 0` | direct |

Two practical rules follow:

1. **Always write the characteristic equation first**, put `F` into monic form, and read the sign. Every factor `(a − s)` that you turn into `−(s − a)` **flips** the sign. `K(1 − s)/(s(s + 2)) = −K(s − 1)/(s(s + 2))`, so with negative feedback and `K > 0` this is a **complementary** locus in monic form (a right-half-plane zero, Q5 of the conceptual questions).
2. The **complementary locus** is also the locus of **negative `K`**: negative `K` with negative feedback, or positive feedback (§9). The rules are the same with "odd" and "even" swapped and the angles shifted by 180°.

### Ex 1 — test a point, and read the gain

`G(s)H(s) = K/(s(s + 2))`. Is `s₀ = −1 + j` on the root locus? If so, for which `K`?

**Solution.** `F = 1/(s(s + 2))` has no zeros. The vector from the pole `0` to `s₀` is `−1 + j`: angle `135°`, length `√2`. The vector from the pole `−2` is `1 + j`: angle `45°`, length `√2`. So `∠F(s₀) = −(135° + 45°) = −180°`: an odd multiple of 180°, **on the locus**. The gain is `K = |s₀| · |s₀ + 2| = √2 · √2 = 2`. Check: `s² + 2s + 2 = 0` has the roots `−1 ± j`. ✓ (left panel of the figure above; the right panel shows the whole locus, the vertical line `Re s = −1`, with `K = 0.5, 1, 2, 5` marked.)

---

## 3. The branches: where they start, where they end

1. **Number of branches** = the degree of `D(s) + K N(s)` = `max(P, Z)`; for a proper loop (`P ≥ Z`) that is `P`.
2. **Start** (`K = 0`): every branch starts at an **open-loop pole**. **End** (`K → ∞`): `Z` branches end at the **open-loop zeros**; the other `P − Z` go to **infinity** along the asymptotes (§4.2). Checked on 300 random loops: at `K = 10⁻⁹` every pole has a closed-loop pole on top of it, at `K = 10¹²` every zero does, and exactly `P − Z` of the closed-loop poles are far away at `K = 10³⁰`.
3. **Symmetry.** The coefficients are real, so the roots come in conjugate pairs: **the locus is symmetric about the real axis**.
4. **Branches meet only at break points** (§5): two branches can share a point only if the polynomial has a double root there.
5. **Multiple poles and zeros.** An `m`-fold pole is the start of `m` branches, an `m`-fold zero the end of `m` branches (their angles are in §6.3).

A branch that ends at a zero has a **continuous** path from a pole: poles and zeros are the only places where `K = 0` and `K = ∞`. This is why a real segment between a pole and a zero on the locus needs no break point, while a segment between **two poles** or **two zeros** must contain one (§5.4).

---

## 4. The real axis and the asymptotes

### 4.1 The real-axis rule

A point `x` on the real axis is on the **direct locus** iff the **number of real poles and zeros to its right is odd**. It is on the **complementary locus** iff that number is **even** (zero counts as even: everything to the right of the right-most pole or zero is on the complementary locus).

*Why.* A complex pole or zero contributes two angles `±θ` to `∠F(x)`, which cancel. A real pole or zero to the right of `x` contributes `180°`; one to the left contributes `0°`. So `∠F(x) = 180° × (number to the right)` (mod 360°): an odd count gives the odd multiple of 180° that the direct locus requires. **Count poles and zeros together, ignore the complex ones, count the ones to the right.**

![The real-axis rule for K(s+2)(s+6)/(s(s+4)(s+8)): the direct locus on the odd counts, the complementary locus on the even counts](figures/d17_real_axis.png)

Verified against the sign of `K = −D(x)/N(x)` (positive on the direct locus, negative on the complementary one) at 3,744 random real points, with no disagreement.

### 4.2 The asymptotes and the centroid

When `P > Z`, `P − Z` branches go to infinity. For large `|s|` the ratio `D/N` behaves like `(s − σ_A)^{P−Z}`, where

`σ_A = (Σ pⱼ − Σ zᵢ)/(P − Z)`   (the **centroid**, a real number because complex poles and zeros come in pairs).

*Why.* Expand `D/N = s^{P−Z} − (Σp − Σz)s^{P−Z−1} + ⋯`. The binomial expansion of `(s − σ_A)^{P−Z}` starts `s^{P−Z} − (P − Z)σ_A s^{P−Z−1} + ⋯`, so the first two terms agree when `σ_A = (Σp − Σz)/(P − Z)`. On the locus `D/N = −K`, so far away `(s − σ_A)^{P−Z} ≈ −K`, which has the solutions `s = σ_A + K^{1/(P−Z)} e^{jφ}` with

`φ = (2q + 1) · 180°/(P − Z)`   for the direct locus,   `φ = 2q · 180°/(P − Z)`   for the complementary locus,   `q = 0, 1, …, P − Z − 1`.

| `P − Z` | Angles of the asymptotes (direct locus) |
|---|---|
| 1 | `180°` (along the negative real axis; the centroid plays no role) |
| 2 | `±90°` |
| 3 | `±60°` and `180°` |
| 4 | `±45°` and `±135°` |
| 5 | `±36°`, `±108°` and `180°` |

All are measured **from the positive real axis, starting at the centroid**, and the asymptotes are symmetric about the real axis. Verified on 300 random loops: at `K = 10²⁰` the far closed-loop poles lie at these angles (worst difference 0.00°) and their mean is the centroid (worst difference `4.9×10⁻⁹`).

![The asymptotes and centroid for P minus Z equal to 2, 3 and 4](figures/d17_asymptotes.png)

### Ex 2 — first half: a complete sketch of `K/(s(s + 2)(s + 4))`

The open-loop poles are `0, −2, −4` (`P = 3`, `Z = 0`).

1. **Branches:** three, starting at `0`, `−2`, `−4`.
2. **Real axis:** to the right of `x` in `(−2, 0)` there is one pole (odd): on the locus. In `(−4, −2)` there are two (even): **not**. Left of `−4` there are three (odd): on the locus. **Segments: `[−2, 0]` and `(−∞, −4]`.**
3. **Asymptotes:** `P − Z = 3`: angles `60°, 180°, −60°`; centroid `σ_A = (0 − 2 − 4)/3 = −2`.

The branches from `0` and `−2` approach each other on `[−2, 0]` and must **break away** (§5); the branch from `−4` runs left along the axis. The complete picture, with the break-away point and the `jω` crossing that §5 and §7 compute, is the figure in §7 ("Ex 2, last part").

---
## 5. Break-away and break-in points

### 5.1 What they are

A **break point** is a **real** point where two branches of the locus meet (the characteristic polynomial has a **double root** there) and then leave the real axis (**break-away**) or arrive on it (**break-in**). At a break-away point, two real closed-loop poles collide as `K` grows and become a complex pair. At a break-in point, a complex pair lands on the axis and splits into two real poles.

### 5.2 How to find them

On the real axis the gain that puts a closed-loop pole at `σ` is `K(σ) = −D(σ)/N(σ)`. A double root of `D + K₀N` at `σ₀` needs `D(σ₀) + K₀N(σ₀) = 0` **and** `D′(σ₀) + K₀N′(σ₀) = 0`. Eliminating `K₀` gives

`dK/dσ = 0`   ⇔   `B(σ) ≡ D N′ − D′ N = 0`.

For a loop with **no zeros** (`N = 1`) this is just `D′(σ) = 0`. The procedure:

1. Form `B(s) = D N′ − D′ N` and find its **real** roots.
2. **Keep a root only if it is on the locus you are drawing**: it must lie on a real-axis segment of that locus, which is the same as `K(σ₀) = −D(σ₀)/N(σ₀) > 0` for the direct locus (`< 0` for the complementary locus). A root with the wrong sign of `K` is a break point of the **other** locus.
3. The gain at the break point is `K₀ = −D(σ₀)/N(σ₀)`.
4. A root of `B` at a **multiple pole or zero** (where `K = 0` or `∞`) is not a break point: the `m` branches simply start or end there.

**Every break point is a root of `B`, but not every root of `B` is a break point.** Keeping all of them is the standard way to lose marks (2020 Q40, §10).

### 5.3 Break-away or break-in?

Along the real axis, **`K(σ)` has a local maximum at a break-away point and a local minimum at a break-in point.** Reason: at a break-away point two real roots exist for `K < K₀` and disappear (become complex) for `K > K₀`, so `K₀` is the largest gain for which they exist; a break-in point is the smallest gain at which two real roots appear. In practice:

- a break point **between two adjacent poles** is a break-away point; between two adjacent zeros, a break-in point;
- the second derivative decides: `d²K/dσ² = B′(σ₀)/N(σ₀)²` at a root of `B`, so `B′(σ₀) < 0` means a maximum of `K`, a break-away point (verified symbolically).

![K(sigma) on the real axis for K/(s(s+2)(s+4)) and for K(s+3)/(s(s+1)): the break-away points are maxima of K, the break-in point is a minimum](figures/d17_breakpoints.png)

### 5.4 Where to expect them

- Between **two adjacent real poles** (no other pole or zero between them) with the segment on the locus, there is **at least one break-away point**: both branches start at the poles, move toward each other along the segment, and cannot pass each other without a collision.
- Between **two adjacent real zeros** (no other pole or zero between them) with the segment on the locus, there is **at least one break-in point**, for the same reason read backwards.
- Between a **pole and a zero** on the locus, a break point is not forced (there can be none, or a pair).

Verified on random loops: all 215 such pole segments of the sample hold a break-away point, and all 25 such zero segments hold a break-in point (no exception).

### 5.5 How the branches leave

At a simple break point (two branches), the branches arrive along the real axis and leave **at 90° to it**. If `n` branches meet at the same point, the leaving directions are **`180°/n` away from the arriving ones** (the handbook p. 4.42 writes this as "`±180°/n`"). Verified: `n = 2` on the break points of the example loop (deviation 0.008°) and `n = 3` on a triple root: for `K/(s(s² + 3s + 3))`, `dK/ds = −3(s + 1)²` has the double root `−1` with `K = 1`, and `D + K = (s + 1)³ + (K − 1)`: for `K = 0.999` the roots reach `−1` along `0°, ±120°`, for `K = 1.001` they leave along `60°, 180°, −60°`.

### Ex 2 — second half: the break-away point of `K/(s(s + 2)(s + 4))`

`D = s³ + 6s² + 8s`, `N = 1`, so `B = −D′ = −(3s² + 12s + 8)`, with the roots `s = −2 ± 2/√3 = −0.845` and `−3.155`.

- `−0.845` lies in `[−2, 0]`, on the locus, and `K = −D(−0.845) = 3.079 > 0`: a **valid break-away point** (the branches from `0` and `−2` collide at `K = 3.079`).
- `−3.155` lies in `(−4, −2)`, which is **not** on the direct locus, and `K = −3.079 < 0`: **rejected** (it is a break point of the complementary locus, §9).

At `K = 3.079` the characteristic polynomial has the double root `−0.845`, and at `K = −3.079` the double root `−3.155` (verified: the closest two roots differ only by numerical noise, `1.3×10⁻⁸` and `4.9×10⁻⁸`). `K(σ) = −σ(σ + 2)(σ + 4)` is odd about `σ = −2`, which is why the two gains are equal and opposite.

### Ex 3 — a zero outside the poles: a circle

`K(s + 3)/(s(s + 1))`: `D = s² + s`, `N = s + 3`, `B = D N′ − D′ N = s² + s − (2s + 1)(s + 3) = −(s² + 6s + 3)`, so `s = −3 ± √6`.

- `−0.551` lies in `[−1, 0]` (between two poles) with `K = 0.101`: a **break-away** point.
- `−5.449` lies in `(−∞, −3]` (left of the zero) with `K = 9.899`: a **break-in** point.

The real closed-loop poles exist for `K < 0.101`, a complex pair for `0.101 < K < 9.899`, and two real poles again for `K > 9.899`. The complex part of the locus is a **circle with its centre at the zero** `−3` and radius `√6 = 2.449`, which is `√(3 × 2)`: the product of the distances from the zero to the two poles.

### 5.6 The circle law and the handbook's circles (p. 4.44)

**General law (derived and verified here).** If a loop has **two real poles `p₁, p₂`**, **one real zero `z`** outside the segment between them, and nothing else, the complex closed-loop poles lie on the circle

`|s − z|² = (z − p₁)(z − p₂)`   (centre at the zero, radius `√((z − p₁)(z − p₂))`),

and the break points are `z ± radius`. The circle belongs to the **direct** locus when the zero is to the **left of both poles**, and to the **complementary** locus when it is to the **right of both**. *Proof in two lines:* with `u = s − z` the characteristic polynomial is `u² + (2z − p₁ − p₂ + K)u + (z − p₁)(z − p₂)`; the constant term does not contain `K`, and for a complex pair of roots the constant term is `|u|²`. Verified on 300 random loops for each case (worst deviation `2.3×10⁻¹³`), and no complex pole appears in the two other combinations.

The handbook's "few important results" are special cases. **I had to correct two of them** (the handbook prints (1) and (5) in a form that does not give the circle it states; §15):

| # | Loop | Break points | Circle |
|---|---|---|---|
| 1 | `K(s + b)/(s(s + a))`, `b > a` | `−b ± √(b² − ab)` | centre `−b`, radius `√(b² − ab)` |
| 2 | `−K(s − b)/(s(s + a))` | `b ± √(b² + ab)` | centre `b`, radius `√(b² + ab)` |
| 3 | `K s/((s − a)(s − b))` | `±√(ab)` | centre `0`, radius `√(ab)` |
| 4 | `−K s/((s + a)(s + b))` | `±√(ab)` | centre `0`, radius `√(ab)` |
| 5 | `K(s + a)²/(s + b)²` | the circle meets the axis at `−a` and `−b` | centre `−(a + b)/2`, radius `\|a − b\|/2` |

Ex 3 is case 1 with `a = 1`, `b = 3`. Case 5 is a **full circle** through the double pole `−b` and the double zero `−a`: the handbook calls these two points its break points, but they are where the branches start and end (`K = 0` and `K = ∞`), so by the definition of §5.2 the locus has no break point (right panel below). All five are verified symbolically or numerically in the verifier. The handbook prints case 1 without the factor `s` in the denominator (`K(s + b)/(s + a)` has no break point at all) and case 5 as `K(s + a²)/(s + b)²`; the circle of the table belongs to `K(s + a)²/(s + b)²`.

![Two circles: K(s+3)/(s(s+1)) with centre at the zero, and K(s+1)^2/(s+3)^2 as a full circle](figures/d17_circle.png)

---

## 6. Angles of departure and arrival

### 6.1 The formulas

Near a **simple complex pole** `p₀`, the locus leaves at the angle `θ_d`, found from the angle condition on a test point very close to `p₀`: the vector from `p₀` to the test point has the angle `θ_d` and every other vector is just the vector to `p₀` itself. With `φ` the angle of the vector from each **other** pole or zero **to `p₀`**:

`θ_d = 180° − (Σ φ_poles − Σ φ_zeros)`   (direct locus; use `0°` instead of `180°` for the complementary locus).

Near a **simple complex zero** `z₀`, the locus arrives at

`θ_a = 180° − (Σ φ_zeros(other) − Σ φ_poles)`   (`0°` for the complementary locus),

where now the zero angles are those of the **other** zeros and the pole angles those of **all** the poles, all seen from `z₀`. The handbook (Rules 10 and 11, pp. 4.42 – 4.43) writes the same two formulas: `θ_d = 180° − [Σφ_p − Σφ_z]` and `θ_a = 180° − [Σφ_z − Σφ_p]`. Verified on 300 random loops for each of the direct and complementary loci (worst error `0.0001°`).

### Ex 4 — the departure angle of `K(s + 2)/((s + 3)(s² + 2s + 2))`

The poles are `−3` and `−1 ± j`; the zero is `−2`. At `p₀ = −1 + j`:

- from the pole `−3`: the vector `2 + j`, angle `26.565°`;
- from the pole `−1 − j`: the vector `2j`, angle `90°`;
- from the zero `−2`: the vector `1 + j`, angle `45°`.

`θ_d = 180° − (26.565° + 90° − 45°) = 108.435°`. By symmetry the lower pole leaves at `−108.435°`. The branches go up and outward (left panel below), then bend toward the vertical asymptotes `±90°` at the centroid `(−3 − 1 − 1 + 2)/2 = −1.5` (`P − Z = 2`).

![The departure angle: the three vectors to the pole and the result 108.4 degrees, and the locus itself](figures/d17_departure.png)

### 6.2 Real poles and zeros

For a real pole or zero the angle is `0°` or `180°` and the real-axis rule (§4.1) already gives it: a branch leaves a real pole **into** the segment that is on the locus.

### 6.3 Multiple poles and zeros

At an **`m`-fold pole** `p₀` the `m` branches leave at

`θ_q = [180° − (Σ φ_others) + 360° q]/m`,   `q = 0, …, m − 1`   (the sum over the **other** poles and zeros, zero angles with the opposite sign),

**equally spaced by `360°/m`**. An `m`-fold zero works the same way for arrival.

| Loop | Pole | Angles |
|---|---|---|
| `K/(s + 1)³` | triple at `−1` | `3θ = 180° + 360°q`: `60°, 180°, −60°` |
| `K/(s + 1)⁴` | fourfold at `−1` | `±45°, ±135°` |
| `K/(s(s + 4)²)` | double at `−4`; the pole at `0` is seen at `180°` | `2θ = 180° − 180° + 360°q`: **`0°` and `180°`** (they leave along the real axis, not at `±90°`) |
| `K(s + 1)²/s³` | triple at `0`; the double zero at `−1` is seen at `0°` (the vector from `−1` to `0` points along `+x`) | `3θ = 180° − 0° + 360°q`: `60°, 180°, −60°` |

The third row is a typical trap: "a double pole leaves at `±90°`" is true only when the other poles and zeros do not change the sum. Verified numerically for `m = 2, 3, 4` and for the last two rows.

---

## 7. The `jω` crossing, the gain at a point, a given damping ratio

### 7.1 Where the locus crosses the imaginary axis

The crossing gives the **marginal gain** (Day 16) and the **frequency of the sustained oscillation**. Two ways:

1. **Routh array** of `D + K N`: the row that contains `K` is made zero; the **auxiliary polynomial** of the row above gives `ω` (for a cubic `s³ + a₂s² + a₁s + a₀`, the crossing is at `a₂a₁ = a₀` and `ω = √a₁`).
2. **Substitute `s = jω`** in `D(jω) + K N(jω) = 0` and solve the real and imaginary parts for `ω` and `K`.

Both give the same pair (handbook Rule 12 says "use Routh"). Verified against a direct count of right-half-plane poles: on 103 computed crossings of random loops every one is a closed-loop pole on the axis, and every change in the number of right-half-plane poles for `10⁻⁴ < K < 10⁶` happens at a computed crossing (or through the origin). For `K/(s(s + a)(s + b))` the crossing is at `K_c = ab(a + b)`, `ω = √(ab)` (200 random pairs, worst error `2.3×10⁻¹³`).

### Ex 2 — last part: the `jω` crossing and the complete sketch of `K/(s(s + 2)(s + 4))`

`D + K N = s³ + 6s² + 8s + K`. Routh: `[1, 8]`, `[6, K]`, `[(48 − K)/6]`, `[K]`: the `s¹` row vanishes at **`K = 48`**, the auxiliary polynomial `6s² + 48 = 0` gives **`ω = √8 = 2.83`**. At `K = 48` the closed-loop poles are `−6` and `±j2.83` (sum `−6`, the sum of the open-loop poles); below `48` all three are in the left half-plane, above `48` two are in the right half-plane. Putting the pieces together (real axis `[−2, 0]` and `(−∞, −4]`, centroid `−2`, break-away `−0.845`, crossing `±j2.83`):

![The complete sketch of K/(s(s+2)(s+4)) with its break-away point, centroid, asymptotes and jw crossing](figures/d17_sketch_ex2.png)

And the same loop for three gains, with the step response (Day 15) of the closed loop: damped for `K = 20`, **sustained** at `ω = 2.83` for `K = 48`, growing for `K = 100`.

![Closed-loop poles and step responses of K/(s(s+2)(s+4)) for K equal to 20, 48 and 100](figures/d17_jw_cross.png)

### 7.2 The gain at a point

`K = Π|s₀ − pⱼ| / Π|s₀ − zᵢ|` at any point `s₀` **already known to be on the locus**: multiply the distances to the poles, divide by the product of the distances to the zeros (Ex 1: `√2 · √2 = 2`). Verified on 200 random loops at every closed-loop pole (worst relative error `2×10⁻¹¹`).

### 7.3 A given damping ratio

A closed-loop pole pair with damping ratio `ζ` lies on the line through the origin at the angle `φ = cos⁻¹ ζ` from the **negative** real axis: `s = −ζω_n ± jω_n√(1 − ζ²)`. To design for `ζ`: draw that line, find where it meets the locus (angle condition), read `K` from the magnitude condition, and find the remaining poles from the polynomial.

### Ex 5 — `K/(s(s + 4)²)` with `ζ = 0.5`

Here `ζ = 0.5` is a line at `60°` from the negative axis, `s = re^{j120°}`. Try `s₀ = −1 + j√3` (`r = 2`): the angles are `120°` from `0` and `30°` from each `−4` (`s₀ + 4 = 3 + j√3`), so `∠F = −(120° + 30° + 30°) = −180°`: **on the locus**. The gain is `K = |s₀||s₀ + 4|² = 2 × 12 = 24`.

`D + 24 = s³ + 8s² + 16s + 24 = (s² + 2s + 4)(s + 6)`: the poles are `−1 ± j√3` and `−6`. The third pole also follows from the **sum rule** (§8.2): the poles sum to `−8`, so the third is `−8 − (−2) = −6`. The real part of the real pole (`−6`) is six times that of the pair (`−1`), so the pair dominates and Day 15's second-order formulas (`ω_n = 2`, `ζ = 0.5`) are a good estimate: the measured step overshoot is `15.25 %`, against `16.30 %` for the pair alone (`100·e^{−πζ/√(1−ζ²)}`).

The other features of this loop: the centroid is `−8/3`, the asymptotes are `±60°` and `180°`; the double pole at `−4` splits **along the real axis** (§6.3); the right-hand branch meets the branch from `0` at the break-away point `−4/3` (`K = 256/27 = 9.48`, the poles are real for `K` below that); the locus crosses the axis at `ω = 4` for **`K = 128`** (`8 × 16`). The ratio `128/24 = 5.33` is how much the gain can be raised before the loop goes unstable: the **gain margin** (Day 18).

![K/(s(s+4)^2): the zeta = 0.5 line, the poles for K = 24, the break-away point, the centroid and the marginal crossing at K = 128](figures/d17_damping_gain.png)

---

## 8. Poles, zeros and parameters

### 8.1 Adding a pole or a zero

Adding a **pole** pushes the locus **toward the right half-plane**; adding a **zero** pulls it **toward the left**. The reason is in the asymptotes: a pole **raises** `P − Z` (more asymptotes, each less steep: `±90°` becomes `±60°` and `180°`), so the branches bend toward the right half-plane; a zero **lowers** `P − Z` and steepens the asymptotes (`±90°` becomes a single `180°`).

### Ex 6 — `K/(s(s + 1))`, then a pole, then a zero at `−3`

| Loop | `P − Z` | Asymptotes | Result |
|---|---|---|---|
| `K/(s(s + 1))` | 2 | `±90°`, centroid `−1/2` | **stable for every `K`** (`s² + s + K`) |
| `K/(s(s + 1)(s + 3))` | 3 | `±60°` and `180°`, centroid `−4/3` | **unstable for `K > 12`**: crossing at `ω = √3`, `K = 4 × 3 = 12` |
| `K(s + 3)/(s(s + 1))` | 1 | `180°` only; the complex part is the circle of Ex 3 | **stable for every `K`** |

![The same second-order loop with an extra pole at minus 3 and with an extra zero at minus 3](figures/d17_poles_zeros_effect.png)

**Read the centroid together with the angles.** Adding the pole moves the centroid **left** (`−1/2 → −4/3`), yet the loop becomes unstable, because the asymptotes change from vertical lines to `±60°` lines that run into the right half-plane. "The centroid moved left, so the system is more stable" is false (Q13 of the conceptual questions).

**A rule for large `K`.** The branches that go to infinity stay in the left half-plane when `P − Z = 1`, or when `P − Z = 2` and the centroid is negative; when `P − Z ≥ 3` some of them always go off into the right half-plane (some asymptote has an angle of magnitude below `90°`). Verified at `K = 10¹⁵` on 108, 133 and 156 random loops (`P − Z = 1`, `2` and `≥ 3`). For `P − Z = 2` and centroid **zero** the asymptotes lie **on** the axis and the next term decides: `K(s + 3)/(s(s + 1)(s + 2))` has the centroid `0` and the asymptotes `±90°`, yet the Routh row `s¹` is `2 > 0` for every `K` and the locus **never** reaches the axis (2020 Q40).

### 8.2 The sum of the closed-loop poles

If `P − Z ≥ 2`, the **coefficient of `s^{P−1}`** in `D(s) + K N(s)` does not depend on `K` (the `K N` term has degree `Z ≤ P − 2`). By Vieta, **the sum of the closed-loop poles equals the sum of the open-loop poles for every `K`**: whatever moves right is paid for by what moves left. It is the quickest way to find the last pole (Ex 5: `−6`). For `P − Z = 1` the sum is **not** constant: `Σ(roots) = Σp − K`. This rule is not in the handbook; it is derived here and verified on random loops (worst difference `4.6×10⁻¹⁴`, and `1.1×10⁻¹³` for the `P − Z = 1` form).

![The four closed-loop poles of K(s+5)/(s(s+1)(s+2)(s+3)) for four gains: their mean stays at minus 1.5](figures/d17_sum_of_roots.png)

### 8.3 A locus in a parameter other than the gain

If the parameter `α` is not the overall gain, rewrite the **characteristic equation** as `1 + α F_α(s) = 0` by dividing by the part that does **not** contain `α`. Then every rule of this note applies to `F_α`.

### Ex 7 — `s³ + 4s² + 8s + 8α = 0` (the 2024 Q38 loop with `K = 8`)

Dividing by `s³ + 4s² + 8s = s(s² + 4s + 8)` gives `1 + 8α/(s(s² + 4s + 8)) = 0`: a locus in `α` with the poles `0` and `−2 ± j2` and no zeros (`P − Z = 3`, gain `8α`). At `α = 1` (gain 8) the poles are `−2` and `−1 ± j√3` (this is the answer to 2024 Q38), and the locus crosses the imaginary axis at `α = 4` (gain 32 = `4 × 8`, `ω = √8`). The left panel of the figure in §10 shows it.

---

## 9. The complementary locus, multiple poles and conditional stability

### 9.1 The rules for `K < 0` (positive feedback)

The complementary locus (CRL) uses the **same** polynomial `D + K N` with `K` from `0` to `−∞`. Only the conditions change; everything else is identical:

| Rule | Direct locus (`K > 0`) | Complementary locus (`K < 0`) |
|---|---|---|
| angle condition | `∠F = 180°` (odd) | `∠F = 0°` (even) |
| real axis | odd number of real poles and zeros to the right | **even** number to the right |
| asymptote angles | `(2q + 1)·180°/(P − Z)` | `2q·180°/(P − Z)` |
| centroid | `(Σp − Σz)/(P − Z)` | the same |
| break points | roots of `B = D N′ − D′ N` with `K > 0` | the same roots with `K < 0` |
| departure and arrival | `180° − (⋯)` | `0° − (⋯)` |
| gain at a point | `K = Π\|s − p\| / Π\|s − z\|` | `−K` equals that |

The handbook numbers the complementary rules differently (its list puts the asymptote angles before the centroid) and gives no wording for the real axis beyond "replace odd with even"; the table above is the full set. Verified: the asymptotes of the complementary locus on 200 random loops, and the departure and arrival angles on 300 loops each (§6).

### Ex 8 — positive feedback around `K/(s(s + 2))`

`1 − K/(s(s + 2)) = 0` gives `s² + 2s − K = 0`, with the roots `−1 ± √(1 + K)`: **one root is positive for every `K > 0`**, so the loop is unstable for every gain. On the locus: the real axis is `(0, ∞)` (no poles or zeros to the right: even) and `(−∞, −2]` (two to the right: even); the asymptotes are `0°` and `180°` (`P − Z = 2`, angles `2q·180°/2`), from the centroid `−1`. The only root of `dK/ds = 0` is `s = −1`, which has `K = +1` in the negative-feedback convention: it belongs to the **direct** locus, so the positive-feedback locus has **no break point**: its two half-lines never meet.

![Negative feedback around K/(s(s+2)) (vertical line at minus 1) against positive feedback (two half-lines on the real axis)](figures/d17_crl.png)

### 9.2 Conditional stability

Some loops are stable only for a gain **above** a lower limit: the branches start on or near the axis, loop through the **right half-plane** and only then settle in the left half-plane. Day 16 §8.2 found the limit with the Routh array; the locus shows **why**.

### Ex 9 — `K(s + 1)²/s³` (the loop of Day 16 Ex 9)

- **Departure:** the triple pole at `0` sends branches at `60°, 180°, −60°` (§6.3).
- **Break point:** `B = −s²(s + 1)(s + 3)`; the only valid root is **`−3`**, with `K = 27/4 = 6.75` and a **minimum** of `K`: a **break-in** point (the roots at `0` and `−1` are a triple pole and a double zero, not break points).
- **Path:** the two branches that leave at `±60°` loop through the right half-plane and come back to the axis at `−3`; there one goes on to the double zero at `−1` and the other to `−∞`. The third branch leaves along the real axis and ends at `−1`.
- **Crossing:** `s³ + K(s² + 2s + 1)`: Routh `[1, 2K]`, `[K, K]`, `[2K − 1]`, `[K]`: the `s¹` entry is `(K · 2K − K)/K = 2K − 1`, which vanishes at **`K = 1/2`** with `ω = 1`. **Two closed-loop poles are in the right half-plane for `K < 1/2`**, none for `K > 1/2`.

So this loop is stable only for **`K > 1/2`**: **too little gain is unstable.** The right panel of the figure shows the three regimes in the time domain.

![The locus of K(s+1)^2/s^3 with its break-in point at minus 3 and the crossing at plus or minus j, and the step responses for K = 0.3, 0.5 and 2](figures/d17_cond_stable.png)

---
## 10. Past-year questions (all solved, all consistent with the official keys)

Papers and keys: `02_Previous_Year_Papers/<year>/`. **Try each question from the paper first.** The 2020 paper is a scanned image throughout (no usable text layer), so the text of 2020 Q40 is as I read it from the page image (its label "Q.No. 40" is at the foot of PDF page 13 and the question itself is at the top of page 14). The 2022 – 2026 papers have a text layer, but **the figures are images**: the locus of 2022 Q22, the locus of 2025 Q26 and the pole positions `−1 ± j√3` of 2024 Q38 (the text layer drops the `±` sign) were read from the page images, and so were the exponents of the four options of 2022 Q22. All five keys have a text layer and are compared with the verifier. The figures below are **mine**, not the paper's.

| # | Question | Marks | Official answer | Concept it tests |
|---|---|---|---|---|
| 1 | 2020 Q40 (MCQ) | 2 | **A** | Break points of `s³ + 3s² + (K + 2)s + 3K = 0`: roots of `dK/ds`, and which one is on the locus |
| 2 | 2022 Q22 (MCQ) | 1 | **A** | Which `G(s)` gives five straight rays from `−1`: asymptote angles and centroid |
| 3 | 2024 Q38 (MCQ) | 2 | **B** | `K(s + α)/(s²(s + 4))` with poles at `−1 ± j√3`: the zero `α` |
| 4 | 2025 Q26 (MSQ) | 1 | **C** | Is `−1 + j` on the locus? The angle condition against the magnitude condition |
| 5 | 2026 Q40 (MCQ) | 2 | **B** | `K(s + α)/((s + 1)(s + 2))` with poles at `−3 ± j√5`: the pair `(K, α)` |

Total: **8 marks**. Two questions use a rule of the locus (1, 2), one tests the angle condition (4), and **two are solved by matching the characteristic polynomial** (3, 5).

### 2020 Q40 (MCQ, 2 marks): where are the break points?
`02_Previous_Year_Papers/2020/GATE2020_EC_QuestionPaper.pdf`, PDF page 14 (scanned; the question starts at the top of page 14). The characteristic equation of a system is `s³ + 3s² + (K + 2)s + 3K = 0`. In the root locus plot for the given system, as `K` varies from 0 to `∞`, the break-away or break-in point(s) lie within (A) `(−1, 0)`, (B) `(−2, −1)`, (C) `(−3, −2)`, (D) `(−∞, −3)`.

**Solution.** Separate `K`: `s³ + 3s² + 2s + K(s + 3) = 0`, i.e. `1 + K(s + 3)/(s(s + 1)(s + 2)) = 0`: a zero at `−3`, poles at `0, −1, −2`. The real axis is `[−1, 0]` and `[−3, −2]` (§4.1). The break points are the real roots of `B = D N′ − D′ N = −2(s³ + 6s² + 9s + 3)`. Locate them by **sign changes** of `B₁(s) = s³ + 6s² + 9s + 3`: `B₁(0) = 3`, `B₁(−1) = −1`, `B₁(−2) = 1`, `B₁(−3) = 3`, `B₁(−4) = −1`, so there are roots in `(−1, 0)`, `(−2, −1)` and `(−4, −3)`: exactly `−0.468`, `−1.653`, `−3.879`. Now **keep only the ones on the locus**:

| Root | On the locus? | `K = −D/N` |
|---|---|---|
| `−0.468` | yes, it is in `[−1, 0]` | `+0.1506`: **a break-away point** |
| `−1.653` | no, `(−2, −1)` has two poles to its right | `−0.278` (complementary locus) |
| `−3.879` | no, left of `−3` the count is even | `−23.87` (complementary locus) |

So the only break point is `−0.468`, in **`(−1, 0)`: option (A)**, the official key. Cross-check, independent of `B`: the closed-loop cubic has a repeated root exactly when its discriminant vanishes, at `K = −23.87, −0.278, 0.1506`; exactly one of these is positive. The complex branches then run to the asymptotes `±90°` from the centroid `(0 − 1 − 2 + 3)/2 = 0` and **never reach the `jω` axis** (the Routh `s¹` entry is `2 > 0` for every `K`).

![The locus of K(s+3)/(s(s+1)(s+2)) with its only break-away point, and K as a function of sigma with the three roots of dK/dsigma](figures/d17_q2020_40.png)

**The traps.** Taking every real root of `B`: the roots `−1.653` and `−3.879` sit in the regions of options (B) and (D), and option (C) is the region `[−3, −2]`, which **is** on the locus but runs from a pole to a zero and holds no break point. Never checking the sign of `K` at a root is what makes all three wrong options look attractive.

### 2022 Q22 (MCQ, 1 mark): which `G(s)` gives five straight rays?
`02_Previous_Year_Papers/2022/GATE2022_EC_QuestionPaper.pdf`, PDF page 20. The root-locus plot of a closed-loop system with unity negative feedback and transfer function `KG(s)` in the forward path is shown in the figure (`K` is varied from 0 to `∞`). Select the transfer function `G(s)` that results in the root-locus plot shown. **The figure is five straight half-lines leaving one point of the real axis, `s = −1`, at the angles `36°`, `108°`, `180°`, `−108°`, `−36°`.** The options: (A) `1/(s + 1)⁵`, (B) `1/(s⁵ + 1)`, (C) `(s − 1)/(s + 1)⁶`, (D) `(s + 1)/(s⁶ + 1)`. (The text layer loses the exponents; I read them from the page image.)

**Solution.** Five asymptotes means `P − Z = 5`, and the angles `180°(2q + 1)/5 = 36°, 108°, 180°, …` are exactly what the figure shows. But **all four options have `P − Z = 5`** ((A) and (B): 5 poles, no zeros; (C) and (D): 6 poles, 1 zero), so the angles cannot separate them. The **centroid** does, and the figure says it is `−1`:

| Option | Poles, zeros | Centroid `(Σp − Σz)/5` |
|---|---|---|
| (A) `1/(s + 1)⁵` | five poles at `−1` | `−5/5 = `**`−1`** |
| (B) `1/(s⁵ + 1)` | the five roots of `s⁵ = −1` (sum 0) | `0` |
| (C) `(s − 1)/(s + 1)⁶` | six at `−1`, zero at `+1` | `(−6 − 1)/5 = −1.4` |
| (D) `(s + 1)/(s⁶ + 1)` | six roots of `s⁶ = −1` (sum 0), zero at `−1` | `(0 + 1)/5 = +0.2` |

Only **(A)**, the official key. In (A) all five poles sit at `−1`, so the five branches all **start** at `−1` and the locus is exactly five straight half-lines: `(s + 1)⁵ = −K` gives `s = −1 + K^{1/5} e^{j(2q + 1)36°}` (verified, deviation `9×10⁻¹²`). For (B) the branches start at five different points on the unit circle, so the figure would not have a single apex.

![The five options of 2022 Q22, each with its five asymptotes drawn from its own centroid: only option A starts at minus 1](figures/d17_q2022_22.png)

**The traps.** Reading the figure as "five asymptotes, so any of them"; and centring the asymptotes at the **origin** or at the sum of the poles without dividing by `P − Z`.

### 2024 Q38 (MCQ, 2 marks): the zero `α` for given poles
`02_Previous_Year_Papers/2024/GATE2024_EC_QuestionPaper.pdf`, PDF page 29. A satellite attitude control system, with the block diagram shown (unity negative feedback), has a plant `G(s) = 1/s²` cascaded with a compensator `C(s) = K(s + α)/(s + 4)`, where `K` and `α` are positive real constants. In order for the closed-loop system to have poles at `−1 ± j√3`, the value of `α` must be ____: (A) 0, (B) 1, (C) 2, (D) 3. (The `±` sign was read from the page image: the text layer drops it.)

**Solution 1: the characteristic polynomial.** `1 + CG = 0` gives `s²(s + 4) + K(s + α) = s³ + 4s² + Ks + Kα = 0`. At `s = −1 + j√3 = 2e^{j120°}` we have `s² = −2 − j2√3` and `s³ = 8` (`2³e^{j360°}`). Substitute:

- imaginary part: `−8√3 + K√3 = 0`, so **`K = 8`**;
- real part: `8 − 8 − K + Kα = K(α − 1) = 0`, so **`α = 1`**.

Check: `s³ + 4s² + 8s + 8 = (s + 2)(s² + 2s + 4)`, with the poles `−2` and `−1 ± j√3`. **(B)**, the official key. The other options leave the residual `8(α − 1)` at `K = 8`: `−8, 8, 16` for `α = 0, 2, 3`.

**Solution 2: the angle condition.** At `s₀ = −1 + j√3` the angles are `∠s₀ = 120°` (twice, from the double pole) and `∠(s₀ + 4) = ∠(3 + j√3) = 30°`. The condition `∠(s₀ + α) − 2 · 120° − 30° = 180°` gives `∠(s₀ + α) = 450° = 90°`: `s₀ + α` is purely imaginary, so `−1 + α = 0` and **`α = 1`**. No algebra with `K`.

**Solution 3: a locus in `α`** (Ex 7 and the left panel of the figure below): with `K = 8`, `1 + 8α/(s(s² + 4s + 8)) = 0`, and `α = 1` puts the poles at `−2` and `−1 ± j√3`.

**The traps.** Using the magnitude condition only (it cannot give `α`); assuming `α = 0` ("the compensator cancels a pole"); and solving only the imaginary part (which gives `K`, not `α`).

### 2025 Q26 (MSQ, 1 mark): is `−1 + j` on the locus?
`02_Previous_Year_Papers/2025/GATE2025_EC_QuestionPaper.pdf`, PDF page 25. Consider the unity-negative-feedback system of Figure (i), where the gain `K ≥ 0` (the block diagram shows `K` in front of a plant `G(s)` whose expression is **not printed**). The root locus of this system is shown in Figure (ii). For what value(s) of `K` will the system have a pole at `−1 + j1`? (A) `K = 5`, (B) `K = 1/5`, (C) for no positive value of `K`, (D) for all positive values of `K`.

**Solution.** Read the open-loop poles and zeros from Figure (ii): **zeros at `−3` and `−4`** (circles), **poles at `−2` and `−1`** (crosses), so `KG(s) ∝ K(s + 3)(s + 4)/((s + 1)(s + 2))`. Apply the **angle condition** at `s₀ = −1 + j`:

`∠F(s₀) = ∠(2 + j) + ∠(3 + j) − ∠(j) − ∠(1 + j) = 26.57° + 18.43° − 90° − 45° = −90°`.

That is **not** an odd multiple of 180°, so `−1 + j` is **not on the locus for any positive `K`** (it is not on the complementary locus either: `−90°` is not a multiple of 360°): **(C)**, the official key. The answer does not depend on the unknown constant in `G(s)`, because a positive gain does not change an angle.

The magnitude condition alone would give `K = 1/|F(s₀)| = 1/5` (the distances are `√5 · √10/(1 · √2) = 5`): that is option (B), and (A) is its reciprocal. Both are the **trap**. Algebraically, with the monic form, `(s + 1)(s + 2) + K(s + 3)(s + 4)` at `s₀` has real part `5K − 1` and imaginary part `5K + 1`, which would need `K = 1/5` and `K = −1/5` at the same time.

![The locus of 2025 Q26: the circle through the two break points, and the test point outside it](figures/d17_q2025_26.png)

The complex part of the locus is the circle `|s + 2.5|² = 3/4` (centre `−2.5`, radius `0.866`), which the closed-loop poles follow for `0.0718 < K < 13.93` (the break points are `−1.634` and `−3.366`). *Why a circle:* with `u = s + 2.5` the characteristic equation is `(u − 1.5)(u − 0.5) + K(u + 0.5)(u + 1.5) = 0`, i.e. `u² + 2[(K − 1)/(K + 1)]u + 0.75 = 0`, and a complex pair of roots has `|u|² = 0.75`. The zeros `−3, −4` are the mirror images of the poles `−2, −1` about `−2.5`, which makes the whole locus symmetric about `Re s = −2.5` with `K ↔ 1/K` (`0.0718 × 13.93 = 1`). The nearest approach to `−1 + j` is `√3.25 − √0.75 = 0.937`.

**The trap.** Computing `K` from the magnitude and stopping there.

### 2026 Q40 (MCQ, 2 marks): `(K, α)` for given poles
`02_Previous_Year_Papers/2026/GATE2026_EC_QuestionPaper.pdf`, PDF page 37. For the control system shown in the figure (unity negative feedback), a plant `G(s) = 1/((s + 1)(s + 2))` is connected in cascade with a compensator `C(s) = K(s + α)`, where `K` and `α` are positive real constants. Which pairs `(K, α)` are the correct values for the closed-loop system to have poles at `−3 ± j√5`? (A) `2, 3`, (B) `3, 4`, (C) `2, 4`, (D) `3, 3`.

**Solution.** `(s + 1)(s + 2) + K(s + α) = s² + (3 + K)s + (2 + Kα)`. The required poles give `(s + 3)² + 5 = s² + 6s + 14`. Match the coefficients:

- `3 + K = 6`, so **`K = 3`** (this already removes (A) and (C));
- `2 + Kα = 14`, so `3α = 12` and **`α = 4`**.

**(B)**, the official key. Check: `s² + 6s + 14` has the roots `−3 ± j√5`. The other options give `−2.5 ± j1.32` (A), `−2.5 ± j1.94` (C) and `−3 ± j√2` (D). A locus view: for `α = 4` the locus is the **circle with centre at the zero `−4`** and radius `√(3 × 2) = √6` (the general law of §5.6), and `−3 + j√5` lies on it (`|1 + j√5| = √6`): the gain there is `K = 3` by the magnitude condition.

![Left: the locus in alpha for 2024 Q38, with the answer alpha = 1 marked. Right: the circle of 2026 Q40 through minus 3 plus or minus j root 5](figures/d17_q2024_38_2026_40.png)

**The trap.** Using only the sum or only the product of the poles, or testing one option at a time instead of matching coefficients (two equations, two unknowns).

---
## 11. Practice (answers at the end of this section)

**P1.** `G(s)H(s) = K/(s(s + 2)(s + 5))`. Find (a) the real-axis segments, (b) the asymptote angles and the centroid, (c) the break-away point and its gain, (d) the marginal gain and the crossing frequency.

**P2.** `G(s)H(s) = K(s + 1)/(s(s + 2)(s + 3))`. Find (a) the real-axis segments, (b) the asymptotes, (c) the break-away point and its gain, (d) whether the loop is stable for every `K > 0`.

**P3.** `G(s)H(s) = K(s² + 2s + 5)/((s + 1)(s + 3))`. Find (a) the break-away point and its gain, (b) the angle of arrival at the zero `−1 + 2j`.

**P4.** `G(s)H(s) = K/(s(s + 4)(s + 12))`. Find (a) the gain for which the complex closed-loop poles have `ζ = 0.5`, and all three poles, (b) the marginal gain.

**P5.** A unity-feedback loop has `G(s) = 10/(s(s + a))` with the parameter `a > 0` varying. (a) Write the characteristic equation as `1 + a F_a(s) = 0` and give the poles and zeros of `F_a`. (b) Describe the locus. (c) Find `a` for `ζ = 0.5` and for critical damping.

**P6.** Positive feedback is applied around `K(s + 2)/(s(s + 4))`, `K > 0`. Find (a) the real-axis part of the locus, (b) the asymptote, (c) whether the loop is ever stable.

<details><summary><b>Answers</b></summary>

**P1.** (a) **`[−2, 0]` and `(−∞, −5]`** (one pole to the right in `(−2, 0)`; three in `(−∞, −5)`). (b) `P − Z = 3`: **`±60°` and `180°`**, centroid `−7/3 = −2.33`. (c) `D′ = 3s² + 14s + 10 = 0`: `s = (−14 ± √76)/6 = −0.880` and `−3.786`. Only `−0.880` is in `[−2, 0]`: **`σ = −0.880`, `K = 4.06`**. (`−3.786` is in `(−5, −2)`, off the locus, with `K = −8.21`.) (d) `s³ + 7s² + 10s + K`: **`K_c = 7 × 10 = 70`, `ω = √10 = 3.16`**.

**P2.** (a) **`[−1, 0]` and `[−3, −2]`**. (b) `P − Z = 2`: **`±90°`**, centroid `(−5 + 1)/2 = −2`. (c) `B = D N′ − D′ N = −2(s³ + 4s² + 5s + 3)`; the only real root is `−2.466`, in `[−3, −2]` (between the poles `−3` and `−2`): **`σ = −2.466`, `K = 0.419`**. (d) `s³ + 5s² + (6 + K)s + K`: the `s¹` entry is `(30 + 4K)/5 > 0`, so the loop is **stable for every `K > 0`**; the branches bend toward the asymptotes at `−2` and never reach the axis.

**P3.** `P = Z = 2`: both branches end at the zeros. (a) `B = 2(s² − 2s − 7)`, `s = 1 ± 2√2`: `−1.828` is in `[−3, −1]` (between the poles) with `K = (√2 − 1)/2 = 0.207`: **break-away at `−1.828`, `K = 0.207`** (`3.828` has `K = −1.207`: complementary locus). (b) The vectors to `z₀ = −1 + 2j` are: from the other zero `−1 − 2j`: `4j`, `90°`; from the pole `−1`: `2j`, `90°`; from the pole `−3`: `2 + 2j`, `45°`. `θ_a = 180° − (90° − (90° + 45°)) = 180° + 45° = 225°`: **`−135°`**. (At `K = 100` the pole is at `−1.010 + 1.990j`, in the direction `−135°` from the zero.)

**P4.** The cubic is `s³ + 16s² + 48s + K`. For `ζ = 0.5` write `(s² + ω_n s + ω_n²)(s + c)`: matching `s²` and `s¹` gives `c + ω_n = 16` and `ω_n(ω_n + c) = 16ω_n = 48`, so `ω_n = 3`, `c = 13`. (a) **`K = cω_n² = 117`**, poles **`−1.5 ± j2.60` and `−13`** (check: `|s||s + 4||s + 12| = 3 × 3.606 × 10.817 = 117`, and `−1.5 + j2.60 = 3e^{j120°}`). (b) **`K_c = 16 × 48 = 768`**, `ω = √48 = 6.93`.

**P5.** (a) `s² + as + 10 = 0`, so `1 + a · s/(s² + 10) = 0`: **`F_a = s/(s² + 10)`, poles `±j√10`, zero at `0`**. (b) The poles start on the `jω` axis at `±j3.16` (`a = 0`), move along the **circle `|s| = √10`** (centre at the zero, radius `√10`: the general law of §5.6) into the left half-plane, meet on the real axis at the **break-in point `−√10 = −3.16`**, then split: one goes to the zero `0`, the other to `−∞`. (c) For `ζ = 0.5`: `2ζω_n = a` with `ω_n = √10`, so **`a = √10 = 3.16`** (poles `−1.58 ± j2.74`); critical damping is at the break-in point, **`a = 2√10 = 6.32`** (double pole at `−3.16`).

**P6.** `1 − K(s + 2)/(s(s + 4)) = 0` is the complementary locus. (a) Even number to the right: **`[−4, −2]` and `[0, ∞)`** (the branch from `−4` runs to the zero `−2`; the branch from `0` runs off to the right). (b) `P − Z = 1`: a single asymptote at **`0°`**. (c) `s² + (4 − K)s − 2K = 0` has the product of roots `−2K < 0`: **one root is positive for every `K > 0`: never stable** (for example `K = 5` gives `3.70` and `−2.70`).

</details>

---

## 12. The mistakes that cost marks (checklist)

**Setting up the conditions**
- [ ] Reading `K` from the **time-constant form** or the DC gain: the locus uses the **monic** gain (§1.2).
- [ ] Missing a **hidden minus sign**: `K(1 − s)` or `K(a − s)` is a complementary locus in monic form; so is positive feedback (§2.2).
- [ ] Deciding that a point is on the locus from the **magnitude condition** alone (2025 Q26): it can always be met; only the angle decides.
- [ ] Measuring an angle from the **wrong point**: the vector goes **from the pole or zero to the test point**, measured from the positive real axis.
- [ ] Forgetting that the closed-loop **zeros do not move**: with `H ≠ 1` they are the zeros of `G` and the poles of `H`.

**Drawing the locus**
- [ ] Counting poles and zeros to the **left** of a real point, or counting complex ones, in the real-axis rule.
- [ ] Getting the centroid wrong: divide by **`P − Z`** (not `P`), use the **real parts** and remember the centroid is meaningless for `P − Z = 1`.
- [ ] Measuring the asymptote angles from the **origin** or from the wrong axis: they start **at the centroid**, from the **positive** real axis.
- [ ] Keeping **every real root** of `dK/ds = 0` as a break point: check that it is on the locus (`K > 0` for the direct locus) and that it is not a multiple pole or zero (2020 Q40).
- [ ] Mixing up **break-away** (between two poles, `K` maximum) and **break-in** (between two zeros, `K` minimum).
- [ ] Forgetting that a **double pole** need not leave at `±90°`: the other poles and zeros change the angle (`K/(s(s + 4)²)` leaves along the axis).
- [ ] Using the departure formula with the pole's **own** angle, or with the zero angles on the wrong side of the minus sign.

**Reading the locus**
- [ ] Concluding **stability** from the centroid alone (adding a pole moves it left, yet the loop becomes unstable, Ex 6), or from asymptotes on the axis (2020 Q40's loop never crosses).
- [ ] Assuming the **sum of the poles is constant** when `P − Z = 1`.
- [ ] Reading the gain from a sketch instead of from `K = Πdistances`.
- [ ] Forgetting **conditional stability**: a locus that starts in the right half-plane is unstable for small `K` (Ex 9).
- [ ] Solving a **"given the poles, find the parameters"** question by sketching: match the **polynomial** (2024 Q38, 2026 Q40).

---

## 13. One-page formula sheet (copy this)

```
FORM                    1 + K F(s) = 0,  F = N/D MONIC (every factor s - a);  K = the MONIC gain (convert time-constant form);  a factor (a - s) = -(s - a) flips the sign of K
CONDITIONS              angle of F = sum angle(s - z) - sum angle(s - p).   DIRECT (K > 0): angle 180 (odd), K = prod|s-p| / prod|s-z|.   COMPLEMENTARY (K < 0): angle 0 (even), -K = same product
                        negative feedback +K: direct;  positive feedback +K: complementary;  negative feedback -K: complementary;  positive feedback -K: direct.   ONLY the angle decides "on the locus"
BRANCHES                number = max(P, Z);  start at the poles (K = 0), end at the zeros (Z) or at infinity (P - Z);  symmetric about the real axis;  meet only at break points
REAL AXIS               direct: an ODD number of real poles + zeros to the RIGHT;  complementary: EVEN;  complex ones do not count
ASYMPTOTES              P - Z of them from the centroid sigma_A = (sum p - sum z)/(P - Z);  angles direct (2q+1)180/(P-Z), complementary 2q 180/(P-Z)
                        P-Z = 1: 180;   2: +-90;   3: +-60, 180;   4: +-45, +-135;   5: +-36, +-108, 180
BREAK POINTS            B(s) = D N' - D' N = 0 (no zeros: D' = 0);  keep the real roots ON the locus: K = -D/N > 0 (direct), < 0 (complementary);  a multiple pole or zero (K = 0 or inf) is not one
                        break-away = local MAX of K, between two adjacent poles;  break-in = local MIN, between two adjacent zeros;  two branches meet and leave at 90 deg, n branches 180/n
CIRCLES                 two real poles p1, p2 + one real zero z outside them:  |s - z|^2 = (z - p1)(z - p2), centre at the zero (either sign of K)
                        K(s+b)/(s(s+a)), b > a: centre -b, radius sqrt(b(b - a));   K(s+a)^2/(s+b)^2: full circle, centre -(a+b)/2, radius |a-b|/2, break points -a, -b
ANGLES                  departure from a complex pole: 180 - (sum of angles from the other poles - sum from the zeros);  arrival at a complex zero: 180 - (sum from the other zeros - sum from the poles)
                        complementary locus: 0 instead of 180.   m-fold pole: theta = [180 - (sum of the others) + 360 q]/m;  K/(s+1)^3: 60, 180, -60;  K/(s(s+4)^2): 0 and 180 at -4
JW CROSSING             Routh row of zeros (or s = jw in D + K N): K from the s^1 entry, w from the auxiliary polynomial;  K/(s(s+a)(s+b)): K_c = ab(a+b), w = sqrt(ab)
GAIN AND DAMPING        K at a point on the locus = product of distances to the poles / product to the zeros;  zeta = cos(angle from the NEGATIVE real axis);  gain margin preview = K_c/K
SUM OF POLES            P - Z >= 2: the sum of the closed-loop poles = the sum of the open-loop poles for every K (gives the last pole);  P - Z = 1: sum = (sum of poles) - K
LARGE K                 far branches end in the LHP for P-Z = 1 or (P-Z = 2 and negative centroid);  P-Z >= 3: some always in the RHP;  P-Z = 2, centroid 0: check Routh
POLES AND ZEROS         adding a pole pushes the locus right (more, less steep asymptotes);  a zero pulls it left;  the centroid alone misleads:  K/(s(s+1)) + pole -3: centroid -1/2 -> -4/3, yet K_c = 12
OTHER PARAMETER         divide the characteristic equation by the part without alpha: 1 + alpha F_alpha(s) = 0;   s^3 + 4s^2 + 8s + 8 alpha: poles 0, -2 +- 2j;  alpha = 1 -> -2, -1 +- j sqrt3
CLOSED-LOOP ZEROS       do not move with K: zeros of G and poles of H (not the zeros of GH)
GIVEN THE POLES         match D + K N with the expanded product of the given factors (2024 Q38: K = 8, alpha = 1;  2026 Q40: K = 3, alpha = 4) - no sketch needed
CONDITIONAL STABILITY   K(s+1)^2/s^3: leaves the triple pole at 60, 180, -60;  break-in -3 (K = 27/4);  crosses at w = 1, K = 1/2;  stable only for K > 1/2
```

---

## 14. Self-test before you move to Day 18

You are ready if you can, **without looking**:

- [ ] write the characteristic equation in the form `1 + K F(s) = 0` with `F` monic, and say which locus it is (direct or complementary) from the feedback and the sign of `K` (§2.2)
- [ ] state the angle and magnitude conditions, test whether a point is on the locus, and read the gain at a point (Ex 1, 2025 Q26)
- [ ] apply the real-axis rule to a loop with complex poles and zeros, for both loci (§4.1)
- [ ] give the number of asymptotes, their angles and the centroid for `P − Z = 1, 2, 3, 4, 5` (§4.2, 2022 Q22)
- [ ] find the break points from `D N′ − D′ N = 0`, reject the roots that are not on the locus, and say whether each is a break-away or a break-in point (Ex 2, Ex 3, 2020 Q40)
- [ ] compute the departure angle of a complex pole and the arrival angle at a complex zero (Ex 4, P3), and the angles at a multiple pole (§6.3)
- [ ] find the `jω` crossing (marginal gain and frequency) by Routh or by `s = jω` (Ex 2, Ex 5, P1)
- [ ] find the gain for a given damping ratio and the remaining poles from the sum rule (Ex 5, P4)
- [ ] predict what an extra pole or zero does to the locus, and explain why the centroid alone misleads (Ex 6)
- [ ] draw a locus in a parameter other than the gain (Ex 7, P5) and sketch the complementary locus for positive feedback (Ex 8, P6)
- [ ] recognise conditional stability on a locus (Ex 9)
- [ ] solve "given the closed-loop poles, find `K` and `α`" by **matching the polynomial** (2024 Q38, 2026 Q40)
- [ ] score at least 17/20 on `Day17_Conceptual_Questions.md`

**Day 18 preview: frequency response.** Today you followed the closed-loop poles as the gain grew; tomorrow you look at the same loop with sinusoidal inputs. The `jω` crossing of §7 is the bridge: at the crossing the angle condition reads `∠F(jω) = −180°` (the **phase crossover**) and the magnitude condition gives `K_c = 1/|F(jω)|`, so the ratio `K_c/K` at your design gain is the **gain margin** (Ex 5: `128/24 = 5.33`). Bode plots give these numbers from straight-line sketches, polar and Nyquist plots show the whole picture, and the **Nyquist criterion** counts right-half-plane poles even where Routh and the root locus cannot be used, for example for a loop with a time delay. Every marginal gain of this note (for instance `K = 48`, `12` and `128`) reappears tomorrow as the point where a plot crosses `−180°`.

---

## 15. Sources and further reading

**Pages read for this note.** I read the handbook pages as images. A research pass read the Wikipedia page below through a page-reading tool and reported what it contained; I did not read that page myself. I give the coverage and mark what is the reading tool's report. Every statement that matters was verified numerically in this repository.

- **Gate-O-Pedia handbook** (`01_Notes/`), pp. 4.38 – 4.45 (PDF pages 254 – 261): **all 8 pages were rendered as images and viewed**, and five of them (pp. 4.38, 4.40, 4.41, 4.42 and 4.44) again as high-resolution crops, because the text extraction loses symbols, diagrams and subscripts. The handbook supplied: the definitions of the direct and complementary loci, the angle and magnitude criteria and the feedback-sign table (p. 4.38), the direct-locus rules (real axis, end points, gain, asymptotes, centroid, break points, departure and arrival angles, the `jω` crossing: pp. 4.38 – 4.43), the complementary-locus rules (pp. 4.43 – 4.44), the five circle results (p. 4.44) and a few closing notes (p. 4.45). Its **defects**, each checked against the page image:
  - **p. 4.38:** the characteristic equation is printed "KF(s) = 1" where it should be `KF(s) = −1` (`1 + KF = 0`); the magnitude and angle conditions after it are right. The angle symbol prints as "<".
  - **p. 4.40:** Rule 6 prints "lz₁, lz₂" with a comma where a product is meant; "−ve f/b" means negative feedback.
  - **p. 4.41:** Rule 8 (i) "Calculated when P ± Z" should read `P ≠ Z`, and the formula uses `p` and `z` both as locations and as counts.
  - **p. 4.42:** in the break-point flowchart "S₀ is part of DRC → **Invalid** Break Point" should read **valid** (the next box says "valid"), "B.I.N" should be "B.I.P", and "DRC" is "D.R.L."; property (3) "for 2 adjacent open zeros → at least 1 BIP" drops the condition of property (2): the segment between them must be on the locus.
  - **p. 4.44:** the numbering of the complementary rules differs from the direct numbering (there 6 is the asymptote angles, 7 "Same" the centroid, 8 the gain; for the direct locus 6 is the gain, 7 the angles, 8 the centroid), the list gives no wording for the real axis beyond "replace odd with even", and the asymptote and departure rules are terse (the full set in §9.1 is derived and verified here). Item (1), `K(s + b)/(s + a)`, lacks the factor `s` in the denominator: its printed break points and circle belong to `K(s + b)/(s(s + a))` with `b > a`, and the printed function has no break point at all. Item (5), `K(s + a²)/(s + b)²`, should read `K(s + a)²/(s + b)²`: the circle of the table belongs to that function, and the printed one never produces it (verified).
  - **Not defects:** the departure and arrival formulas (Rules 10, 11), the "`±180°/n`" statement, and the maximum and minimum classification of break points are correct (verified in §5 and §6). Page 4.45's closing note defines minimum and non-minimum phase, which belongs to Day 18.
- [Wikipedia: Root locus](https://en.wikipedia.org/wiki/Root_locus) (it redirects to *Root locus analysis*). The reading tool returned about **39,950 characters verbatim** plus its own summary of a further 10,050 characters (a total it reported as 50,000), **with the formulas flattened** (fractions and equals signs merged into the line); the tool's report is the only thing I have, and it reads the page as carrying maintenance banners ("multiple issues", "needs more citations"). From that report: the page states the **angle condition** (the angle of `G(s)H(s)` is 180°) and the **magnitude condition**, the **real-axis rule** ("to the left of an odd number of poles and zeros"), the **asymptote angles and the centroid**, the break-away and break-in points as roots of `d(GH)/ds = 0`, and names the **angle of departure** without giving its formula. The report says the page does **not** state the number of branches or where they start and end, the **angle of arrival**, the **sum-of-poles rule**, or anything on the **complementary locus** or positive feedback. One statement to handle with care: it says "the open-loop zeros are the same as the closed-loop zeros", which holds for **unity feedback only** (§1.3). Nothing in this note rests on that page alone.

**Standard results not taken from those pages, so derived and verified in this repository** (`tools/verify_day17.py`): both conditions and the feedback-sign table; the real-axis rule (direct and complementary); the end points, the number of branches and the asymptotes and centroid on random loops; the **sum of the closed-loop poles** (constant for `P − Z ≥ 2`, and `Σp − K` for `P − Z = 1`); the break-point procedure, its maximum and minimum classification, and the random-loop test that every pair of adjacent poles (zeros) holds a break-away (break-in) point; the `n`-branch leaving directions on a triple root; the departure and arrival angles for both loci and for multiple poles; the `jω` crossings against a count of right-half-plane poles; the gain at a point; the **circle law** and the handbook's five circles (two of them corrected); the behaviour of the far branches for large `K`; the effect of an extra pole or zero; the closed-loop-zeros remark; loci in another parameter; the complementary locus rules and the positive-feedback example; conditional stability; and the answers to §11.

**Not verified numerically:** the physical remarks (servo design, "adding a pole makes the loop less stable" as a **general** rule: it is verified on Ex 6 and is the usual textbook rule of thumb, not a theorem for every loop), and the claim that no other past question is mainly about the root locus, which rests on my sweep of the 2019 – 2026 Control questions. Questions that use the `jω` crossing inside another topic are in the Day 16 and Day 18 notes.

**About the answer keys and the figures.** All five keys have a text layer and were compared directly by the verifier: 2020 Q40 **A**, 2022 Q22 **A**, 2024 Q38 **B**, 2025 Q26 **C**, 2026 Q40 **B**. The 2020 paper is a scanned image, so its question text is as I read it from the page. In 2022 – 2026 the locus figures and the pole positions of 2024 Q38 were read from the page images (the text layer loses the exponents of 2022 Q22 and the `±` sign of 2024 Q38), and the `G(s)` of 2025 Q26 is not printed: its poles and zeros were read from Figure (ii). The figures of this note are generated by `tools/make_figures_day17.py`, and every locus, break point, angle and gain printed on them comes from the same root finding as the verifier.

**Recommended practice:** Gate-O-Pedia pp. 4.38 – 4.45 after this note, with the corrections above in mind; a standard control text (Nise, Ogata or Kuo) for more loci, including compensator design on the locus (Day 19), or the NPTEL and MIT OCW control lectures (I did not extract their text for this note); then `Day17_Conceptual_Questions.md`.
