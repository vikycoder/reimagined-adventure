# Day 16 — Control Systems III: Steady-State Error and Routh–Hurwitz Stability

**Covers:** the **error** `e = r − c` and the **final-value theorem** (and when it fails) · **system type** and the **error constants** `K_p`, `K_v`, `K_a` · the error with **non-unity feedback** (three definitions) · the error caused by a **disturbance** · **stability**: poles, BIBO, marginal stability, the coefficient conditions · the **Routh array**, its order-2, 3 and 4 shortcuts and its **two special cases** (a zero in the first column, a row of zeros), including the case where the `ε` rule fails · **gain ranges**, conditional stability and a two-parameter (PI) region · **relative stability** (a shifted axis) and why a **time delay** breaks the method
**Matches:** Day 16 of `03_Study_Plans/20_Day_Plan_Networks_Signals_Control.md` (Gate-O-Pedia pp. 4.27 – 4.37)
**Time:** about 6 hours
**Companion:** `Day16_Conceptual_Questions.md` (20 GATE-style conceptual questions with solutions)
**Needs from earlier days:** Day 14 (the closed-loop transfer function `G/(1 + GH)` and block diagrams), Day 15 (poles ↔ modes, the second-order stability test, the ramp error `2ζ/ω_n`), Day 11 (Laplace transform, the final-value theorem, poles and zeros).

> **Why this day matters.** This is the biggest Control day in the past papers: **eleven questions, 20 marks** (2019 – 2026). Four are about the **steady-state error**: **2020 Q55** (2 marks: the gain that gives a ramp error of 0.1), **2022 Q60** (2: the error due to a step disturbance), **2023 Q41** (2: the ramp error of `k/(s(s + 2))`) and **2024 Q13** (1: a trap, because the error formula gives 0 for a loop that is not asymptotically stable). Seven are about **stability by the Routh array**: the gain for marginal stability (**2019 Q42**, **2020 Q23**, **2026 Q59**), the largest integral gain of a PI controller (**2021 Q48**), the range of `K` that puts all roots of an even polynomial on the axis (**2022 Q44**), poles faster than `e^{−t}` (**2024 Q37**) and the split of a quintic into left, axis and right roots (**2025 Q37**). Six of the eleven are numerical answers (NAT). None of the eleven needs the `ε` rule; two (2022 Q44 and 2025 Q37) need the row-of-zeros rule. The rest of the day is the material that makes those answers quick and the traps visible.

Every number in this note is re-checked by `tools/verify_day16.py` (235 checks). The steady-state errors are **measured** on simulations of the error transfer function, not produced by the final-value formula they are meant to test; the Routh routine of `tools/control_lib.py` (exact rational arithmetic) is compared with numerical root finding on **12,000 structured polynomials** whose roots are known by construction and on **11,206 random ones**; the order-2, 3 and 4 rules are compared with root finding on every polynomial of a grid (6,561 cubics, 7,776 quartics); the limits of the `ε` rule are measured, not asserted; and the eleven past-year answers are compared with the official keys (the 2019 and 2021 keys are scanned images, read by eye). The run takes about a minute.

## How to use this note

| Step | What | Time |
|---|---|---|
| 1 | Read §1–§2 (the error, the final-value theorem, type and error constants). **Do Ex A and Ex B with the solution covered** | 40 min |
| 2 | Read §3–§4 (non-unity feedback, the disturbance). Work the two worked examples before reading their answers | 35 min |
| 3 | Read §5 (stability classes, BIBO, the coefficient conditions) | 25 min |
| 4 | Read §6 (the Routh array and the low-order shortcuts). **Do Ex 1** | 35 min |
| 5 | Read §7 (the two special cases and where the `ε` rule fails). **Do Ex 2 – Ex 6** | 45 min |
| 6 | Read §8–§9 (gain ranges, conditional stability, the shifted axis, the delay warning). **Do Ex 7 – Ex 9** | 45 min |
| 7 | Do §10: the eleven past-year questions. Try each one from the paper first | 60 min |
| 8 | Do §11 practice, then read §12 (mistakes) | 35 min |
| 9 | Take the **20 conceptual questions** (timed), then copy §13 onto your Control formula sheet | 40 min |

---

## 1. The error and the final-value theorem

### 1.1 The error

For the unity-feedback loop the **error** is the difference at the summing junction:

`e(t) = r(t) − c(t)`,   `E(s) = R(s)/(1 + G(s))`,   where `G` is the **open-loop** transfer function.

The **steady-state error** is `e_ss = lim_{t→∞} e(t)`. It measures how well the output follows the reference **after the transient has died away**; how the output gets there is Day 15. The handbook (p. 4.27) lists four forms of "system error", including `∫r − ∫c` and `dr/dt − dc/dt`; no past question uses the last two, and this note uses `e = r − c` (or `r − b` with feedback, §3).

![The unity-feedback loop with the error e = r minus c and the final-value formula with its condition](figures/d16_error_setup.png)

### 1.2 The final-value theorem, and its condition

`lim_{t→∞} e(t) = lim_{s→0} s E(s)`   **provided `sE(s)` has all its poles in the open left half-plane** (a single pole at the origin is the boundary case discussed below).

For `E = R/(1 + G)` the poles of `E(s)` are the **closed-loop poles** and the poles of `R(s)`; the extra `s` cancels one pole of a step, ramp or parabola at the origin. So the formula is meaningful **only if the closed loop is stable**. If it is not, the limit can still come out as a perfectly ordinary number (0, or `1/(1 + K_p)`) and be **wrong**: the error has no limit at all. The page on the final-value theorem at Wikipedia states the pole condition and shows `9/(s² + 9)` (poles at `±j3`) as a case where the prediction is not valid; §10 has the past-year version (2024 Q13).

Two remarks on the "infinite" entries of the table in §2. When `sE(s)` has a pole at the origin, the limit formally gives `∞`, and the measured error does grow without bound (§2 measures it: the error of a type-0 loop to a ramp grows at the rate `1/(1 + K_p)`), so "`∞`" is the right answer there. What breaks the theorem for good is a pole **on the `jω` axis at `ω ≠ 0`**, or in the right half-plane: then `e(t)` oscillates or blows up and the formula gives a finite number that means nothing.

### 1.3 The recipe

1. Write the closed-loop characteristic polynomial and **test stability** (§5–§7). If the loop is not asymptotically stable, there is no steady-state error to compute.
2. Only then evaluate `e_ss = lim_{s→0} s R(s)/(1 + G(s))`, or read the **type** and the **error constant** (§2).
3. For a combined input, **add the errors** of the parts (superposition).
4. With `H ≠ 1` or a disturbance, first decide which error the question defines (§3, §4).

The words "position, velocity and acceleration error" name the **input** (step, ramp, parabola), not a quantity in the plant: the velocity error is the error of a unity-feedback servo to a **ramp**.

---

## 2. System type, error constants and the type table

### 2.1 The type and the constants

The **type** of a loop is the number of free integrators (poles at `s = 0`) in the **open-loop** transfer function `G(s)H(s)`. The **error constants** are

`K_p = lim_{s→0} G(s)`,   `K_v = lim_{s→0} s G(s)`,   `K_a = lim_{s→0} s² G(s)`.

In the **time-constant (Bode) form** `G(s) = K ∏(1 + sT_z) / (s^N ∏(1 + sT_p))` the gain `K` **is** the error constant of the matching input (`K_p` for `N = 0`, `K_v` for `N = 1`, `K_a` for `N = 2`). If the loop is written with monic factors (root-locus form, Day 17), convert first:

**Ex A.** `G(s) = 100(s + 3)/(s(s + 6)(s + 10))`, `r = 2t`. The loop is type 1 (and stable: `s³ + 16s² + 160s + 300`). `K_v = 100 · 3/(6 · 10) = 5`, so `e_ss = 2/K_v = 0.4` (measured: 0.4). The number `100` in the numerator is **not** `K_v`.

### 2.2 The type table

| Type | Step `u(t)` | Ramp `t u(t)` | Parabola `t² u(t)/2` |
|---|---|---|---|
| 0 | `1/(1 + K_p)` | `∞` | `∞` |
| 1 | `0` | `1/K_v` | `∞` |
| 2 | `0` | `0` | `1/K_a` |
| 3 | `0` | `0` | `0` |

Read it as a staircase: **each type has a finite non-zero error for exactly one input**, the one whose transform is `1/s^{N+1}`; simpler inputs give zero, harder inputs give infinity. An input of amplitude `A` multiplies the error by `A`. **A parabola written `t²` is `2 · (t²/2)`**: `r = 3t²` on a loop with `K_a = 2` gives `e = 6/K_a = 3`, not `3/K_a`.

The table is **measured** in the verifier on three stable loops, not quoted from the formulas:

| Loop | Type | Constant | Step | Ramp | Parabola |
|---|---|---|---|---|---|
| `8/((s + 1)(s + 2))` | 0 | `K_p = 4` | 0.2 | grows | grows |
| `8/(s(s + 2))` | 1 | `K_v = 4` | 0 | 0.25 | grows |
| `8(s + 1)/(s²(s + 4))` | 2 | `K_a = 2` | 0 | 0 | 0.5 |

"Grows" means the measured error keeps increasing (for the type-0 ramp it grows at `1/(1 + K_p) = 0.2` per second).

![A three by three grid of step, ramp and parabola responses for a type 0, type 1 and type 2 loop with the error shaded and the steady-state value printed](figures/d16_type_grid.png)

### 2.3 Superposition, and why a finite error does not depend on when the input starts

The loop is linear, so the error of a sum is the sum of the errors. On the type-1 loop above, `r = 1 + 2t` gives `e = 0 + 2/K_v = 0.5` (measured by adding the measured step and ramp errors). A finite error is a constant and does not depend on the instant the input is applied.

### 2.4 Error against damping: the design trade

For the standard second-order loop `ω_n²/(s(s + 2ζω_n))` the constant is `K_v = ω_n/(2ζ)` and the ramp error is `2ζ/ω_n` (Day 15; with `ω_n = 5`, `ζ = 0.4`: `K_v = 6.25`, `e = 0.16`, measured).

**Ex B.** `G = K/(s(s + 5))`, unit-ramp error at most `0.1`. `K_v = K/5`, so `K ≥ 50`. With `K = 50` the closed loop `s² + 5s + 50` has `ζ = 5/(2√50) = 0.354` and a **30.5 % overshoot**. Raising the gain lowers the error and the damping together: a plain gain cannot satisfy both a tight error and a small overshoot, which is the reason for the compensators of Day 19.

### 2.5 Traps in reading the type

- The type is counted on the **open loop**. It says nothing by itself about stability: `10/(s²(s + 5))` is type 2, but its closed loop `s³ + 5s² + 10` has no `s` term and is **unstable**, so no error constant means anything (§5.4).
- A higher type does not mean a better loop; it buys zero error for more inputs and costs stability margin.
- Poles and zeros away from the origin change the value of `K_v`, not the type.

---

## 3. Non-unity feedback: which error?

With a feedback element `H(s)` the summing junction compares `r` with the **fed-back signal** `b = H c`, and the word "error" can mean three different things:

| Error | Definition | Transfer function | Use |
|---|---|---|---|
| `e₁` | `r − b`, the signal at the junction | `E₁/R = 1/(1 + GH)` | apply the type table to the **open loop `GH`** |
| `e₂` | `r − c` | `E₂/R = (1 + GH − G)/(1 + GH) = 1 − T` | equals the unity-feedback error of `G_eq = G/(1 + G(H − 1))` |
| `e₃` | `r/H(0) − c`, the output against the value the sensor scale says it should reach | `e₃ = e₁/H(0)` in steady state | the fair tracking error when `H` is a sensor gain |

(`T = G/(1 + GH)`; the handbook treats the `H ≠ 1` cases on pp. 4.29 – 4.30.) **Always read which error the question defines.** If it marks `E(s)` at the junction, use `GH` and the table. If it says `e = r − y` with `H ≠ 1`, use `1 − T`.

**Example.** `G = 10/(s(s + 1))`, `H = 2`. The closed loop `s² + s + 20` is stable, `T(0) = 1/H(0) = 0.5`.

| Input | `e₁ = r − b` | `e₂ = r − c` | `e₃ = r/H(0) − c` |
|---|---|---|---|
| unit step | `0` (type 1 around `GH = 20/(s(s + 1))`) | `0.5` | `0` |
| unit ramp | `1/K_v(GH) = 1/20 = 0.05` | grows at `1 − T(0) = 0.5` per second | `0.025 = e₁/H(0)` |

`e₂` for the step is the type-0 error of `G_eq = G/(1 + G(H − 1)) = 10/(s² + s + 10)`, `K_p = 1`: `1/(1 + 1) = 0.5`. All six numbers are measured in the verifier.

![The loop with the three error definitions marked and the step response of the fed-back signal b and of the output c](figures/d16_nonunity.png)

The picture says it directly: the fed-back signal `b = Hc` settles on the reference `r = 1` (type 1, `e₁ = 0`), while the output `c` settles on `1/H(0) = 0.5`. Whether that counts as an error is a matter of definition, and the definition is in the question.

---

## 4. The error caused by a disturbance

A disturbance `d` enters **between** `G₁` and `G₂` (as in 2022 Q60). With `r = 0` and unity feedback,

`Y/D = G₂/(1 + G₁G₂)`,   `e = r − y = −y`,   `e(∞) = −G₂(0)/(1 + G₁(0)G₂(0))` for a unit step `d`.

Four cases with `G₁ = 10` or `10(s + 1)/s` and `G₂ = 1/(s + 10)` or `1/(s(s + 10))`, each measured on the closed loop:

| Case | `G₁` | `G₂` | Integrator | `e(∞)` |
|---|---|---|---|---|
| a | `10` | `1/(s(s + 10))` | after the entry point only | `−0.10 = −1/G₁(0)` |
| b | `10` | `1/(s + 10)` | none | `−0.05` |
| c | `10(s + 1)/s` | `1/(s + 10)` | before the entry point | `0` |
| d | `10(s + 1)/s` | `1/(s(s + 10))` | on both sides | `0` |

**The rule: a constant disturbance is rejected completely only by an integrator in the part of the loop *before* the point where it enters (in `G₁`).** An integrator after the entry point (case a) does not help: `G₂(0) = ∞` makes `e = −1/G₁(0)`, which is reduced only by raising the gain in front of the disturbance. An integrator before it (`G₁(0) = ∞`) forces `y(∞) = 0`: the controller keeps integrating until the constant push is cancelled. This is why a PI controller rejects a load step and a proportional controller leaves an offset (P4 in §11).

![The loop with a disturbance entering between G1 and G2 and the error of four cases after a unit step disturbance](figures/d16_disturbance.png)

Mind the sign: with `r = 0` the error is `e = −y`, so 2022 Q60 is **−0.10**, not `+0.10`.

---

## 5. Stability: poles, BIBO and the coefficient conditions

### 5.1 The four classes

For a rational transfer function, the impulse response is a sum of modes `t^k e^{pt}` over the poles `p`, so the class is read from the pole positions:

| Poles of the closed loop | Impulse response | Class |
|---|---|---|
| all in the open left half-plane | decays to zero | **stable** (asymptotically, and BIBO) |
| simple poles on the `jω` axis (a simple pole at the origin included), the rest in the LHP | bounded, does not decay | **marginally stable** |
| a **repeated** pole on the `jω` axis (`(s² + 4)²`, `s²`) | grows like `t` | **unstable** |
| any pole in the open right half-plane | grows like `e^{σt}` | **unstable** |

![Four pole patterns in the s-plane with the matching impulse responses: decaying, bounded, growing like t and growing exponentially](figures/d16_poles_response.png)

The four impulse responses in the picture are measured. The word "marginal" is used in the sense above (simple axis poles) throughout GATE Control; it is the boundary between stable and unstable, and it is where the gain for "marginal stability" questions comes from (§8).

### 5.2 Marginal stability is not BIBO stability

A system is **BIBO stable** when **every** bounded input gives a bounded output, which for a rational system means all poles in the **open** left half-plane. The Wikipedia page on BIBO stability states the pole condition in those words; it does not discuss marginal stability, so the example below is checked here by simulation:

`4/(s² + 4)` (poles `±j2`): the impulse response `2 sin 2t` is bounded, and the response to a step is bounded (peak 2), **but** the bounded input `sin 2t`, at the pole frequency, produces an output that grows like `t/2` (resonance; the measured peak exceeds 90 within 200 s). So a marginally stable system is **not** BIBO stable.

![Output of a marginally stable system for a bounded input at the pole frequency (growing) and for a step (bounded)](figures/d16_bibo.png)

### 5.3 The characteristic equation

The closed-loop poles are the roots of `1 + G(s)H(s) = 0`. With `G = N₁/D₁` and `H = N₂/D₂` this is `D₁D₂ + N₁N₂ = 0`; for unity feedback `D + N = 0`. Stability is a property of the **closed** loop: an unstable open loop can be stabilised, and a stable one destabilised, by feedback. A pole cancelled between blocks (the `(s + 1)` of 2020 Q55) stays a root of the characteristic polynomial; a **stable** cancellation is harmless, an unstable one hides an unstable mode.

### 5.4 The coefficient conditions: necessary, not sufficient

Write the characteristic polynomial with a positive leading coefficient, `D(s) = a_n sⁿ + … + a₀`.

- **Necessary:** if every root is in the open left half-plane, then **every coefficient is positive** (the polynomial is a product of factors `s + a` and `s² + bs + c` with `a, b, c > 0`). So a **missing power** or a **negative coefficient** means the polynomial is **not stable**: it has a root in the **closed** right half-plane (`s² + 1` has no root in the open RHP, only two on the axis; the handbook's "at least one root in the RHP" should say closed). Checked on all 8,937 polynomials of degree 3, 4 and 5 over a grid of small integer coefficients with a zero or negative one: none is stable.
- **Not sufficient** from degree 3 up: `s³ + s² + 2s + 8 = (s + 2)(s² − s + 4)` has all coefficients positive and two roots in the RHP.
- **Sufficient and necessary for degree 2:** all three coefficients of the same strict sign (tested on 294 quadratics).

**The first thing to do with any characteristic polynomial is to look at its coefficients.** A gap or a minus sign answers "is it stable?" in five seconds; the table is only needed to count the roots or to find a range of gain.

---

## 6. The Routh array

### 6.1 Construction

For `D(s) = a_n sⁿ + a_{n−1}s^{n−1} + … + a₀` the first two rows hold the coefficients in alternation, and every new entry is built from the two rows above:

`new entry = (first entry of the row above × entry of the row two above to the right − first entry of the row two above × entry of the row above to the right) / first entry of the row above`

(a 2 × 2 determinant divided by the pivot). The array has `n + 1` rows, from `sⁿ` down to `s⁰`. A whole row may be multiplied by a **positive** number to simplify it.

**Rule: the number of sign changes in the first column equals the number of roots in the open right half-plane.** The Wikipedia page on the criterion words this as "non-negative" real part; the two agree when the table is regular, and with a row of zeros (§7) only the open-RHP version is right (2025 Q37 has one sign change and one RHP root, plus two on the axis). The verifier compares the open-RHP count with root finding.

**Ex 1.** `s⁴ + 3s³ + 3s² + 4s + 10`:

| Row | Entries |
|---|---|
| `s⁴` | `1`, `3`, `10` |
| `s³` | `3`, `4` |
| `s²` | `(3·3 − 1·4)/3 = 5/3`, `(3·10 − 1·0)/3 = 10` |
| `s¹` | `((5/3)·4 − 3·10)/(5/3) = −14` |
| `s⁰` | `10` |

The first column `+ + + − +` has two sign changes: **two roots in the right half-plane**, two in the left. Root finding agrees: `−1.98 ± j0.86` and `0.48 ± j1.38`.

![The Routh array of s^4 + 3s^3 + 3s^2 + 4s + 10 with the arithmetic of each entry and the two sign changes](figures/d16_routh_anatomy.png)

### 6.2 Why it works (one line)

The array is **Euclid's algorithm** applied to the even part and the odd part of `D(s)` (the Wikipedia page has a section on the connection): the signs of the quotients keep track of how many roots are on each side. The consequence used in §7 is that a row of zeros appears exactly when the even and the odd part share a factor, that is, when `D(s)` has roots symmetric about the origin.

### 6.3 The order-2, 3 and 4 shortcuts

Each rule below is compared with root finding over a whole grid in the verifier.

| Order | Condition for all roots in the open LHP (coefficients named `a_n … a₀`, all positive) |
|---|---|
| 2 | all three coefficients of the same strict sign |
| 3 | `IP > EP`, where `IP = a₂a₁` (inner product) and `EP = a₃a₀` (extreme product) |
| 4 | `a₃a₂ > a₄a₁` **and** `a₁(a₃a₂ − a₄a₁) > a₃²a₀` |

For the **cubic** the three cases are: `IP > EP`: stable (LHP, axis, RHP) = (3, 0, 0); `IP = EP`: one LHP root and a pair on the axis (`(a₃s + a₂)(s² + a₁/a₃)`), marginally stable; `IP < EP`: one LHP root and **two in the RHP**. (6,561 cubics with coefficients 1 – 9 agree. The handbook, p. 4.34, prints the third case as "IP = EP"; it must be `IP < EP`.) With a zero or negative coefficient a cubic is never stable.

**Use the shortcuts.** For `s³ + 3s² + 2s + K` the cubic rule gives `3·2 > K` at once: stable for `0 < K < 6`.

---

## 7. The two special cases

### 7.1 A zero in the first column, the rest of the row not zero: the `ε` rule

Replace the zero by a small **positive** `ε`, finish the table, let `ε → 0⁺` and count the sign changes.

**Ex 2** (the handbook's example, p. 4.34). `3s⁴ + s³ + 3s² + s + 2`:

| Row | Entries |
|---|---|
| `s⁴` | `3`, `3`, `2` |
| `s³` | `1`, `1` |
| `s²` | `0 → ε`, `2` |
| `s¹` | `(ε·1 − 1·2)/ε = 1 − 2/ε` (large and **negative**) |
| `s⁰` | `2` |

The first column `3, 1, ε, (1 − 2/ε), 2` has two sign changes: **two RHP roots**, two LHP; root finding agrees, and the answer does not depend on the size of `ε` (`10⁻³`, `10⁻⁶`, `10⁻¹²` tested). The handbook's version of this example prints the `s⁰` entry as 0; it is 2.

An alternative to `ε`: the **reversed polynomial** `sⁿ D(1/s)` has the same number of roots in the left half-plane, on the axis and in the right half-plane (each root `p` becomes `1/p`, which has the same sign of real part), and its table may avoid the zero.

![Root maps for three special cases: zero first element, a whole row of zeros once, and a zero row twice](figures/d16_special_cases.png)

### 7.2 A whole row of zeros: the auxiliary polynomial

A row of zeros means `D(s)` has roots **symmetric about the origin** (`±σ`, `±jω` or `±σ ± jω`; the handbook calls them roots at "image location"). Procedure:

1. Form the **auxiliary polynomial** `A(s)` from the row **just above** the zero row (it is an even polynomial).
2. Replace the zero row by the coefficients of `dA/ds` and continue.
3. Count as before: the sign changes of the whole first column give the roots in the open RHP; the roots of `A(s)` are roots of `D(s)`; and

**roots on the `jω` axis = degree of `A(s)` − 2 × (sign changes from the `A(s)` row downwards).**

(The handbook p. 4.35 writes a version of this with an undefined "− C"; no correction term is needed: the rule agreed with the known roots in all 6,091 zero-row polynomials of the corpus, with one, two and three zero rows.) The **number of zero rows** equals the largest multiplicity of a root that has its mirror image about the origin (tested on 1,356 polynomials).

**Ex 3.** `(s + 2)(s² + 1)(s² + 2) = s⁵ + 2s⁴ + 3s³ + 6s² + 2s + 4`. The `s³` row is zero; `A(s) = 2s⁴ + 6s² + 4`, `A′(s) = 8s³ + 12s`. The table is `[1 3 2]`, `[2 6 4]`, `[8 12]`, `[3 4]`, `[4/3]`, `[4]`: no sign change, `deg A = 4`, so **four roots on the axis** (`±j`, `±j√2`) and one (`−2`) in the LHP: marginally stable.

**Ex 4.** `(s² + 1)²(s + 1) = s⁵ + s⁴ + 2s³ + 2s² + s + 1`. **Two** zero rows (`s³` and `s¹`); the table is `[1 2 1]`, `[1 2 1]`, `[4 4]`, `[1 1]`, `[2]`, `[1]`: no sign change, four axis roots, but **repeated**. Two zero rows with no sign change means repeated `jω` roots: the system is **unstable** (measured: the impulse response grows like `t`). The counting rule says "four on the axis" and is silent about multiplicity; the number of zero rows is the warning.

**Ex 5.** `s³ + 2s² + s + 2 = (s + 2)(s² + 1)`. The `s¹` row is zero; `A(s) = 2s² + 2`, `A′(s) = 4s`; the table `[1 1]`, `[2 2]`, `[4]`, `[2]` has no sign change: (LHP, axis, RHP) = (1, 2, 0), **marginally stable**.

**Ex 6.** `s⁴ + 3s³ + 2s² = s²(s + 1)(s + 2)`. A polynomial that ends in zeros has roots at the origin: **factor out `s^k` first**. Here `s²` is a **double** root at the origin (unstable: the impulse response grows like `t`) and the rest is `s² + 3s + 2`, stable. A single root at the origin (`1/(s(s + 1))`) is marginal.

### 7.3 Where the `ε` rule fails

The `ε` rule perturbs the polynomial. If the polynomial has roots **on the `jω` axis** and the table shows a zero first element but **no zero row**, the perturbation moves the axis roots into a half-plane and the count is wrong. The Routh table cannot show axis roots without a zero row, so it files them under left or right.

**The counterexample.** `s⁵ − 4s³ + s² − 5s + 1 = (s² + 1)(s³ − 5s + 1)`. The truth: **one** LHP root, **two on the axis** (`±j`), **two** in the RHP. The `ε` table reports (LHP, axis, RHP) = (3, 0, 2): the pair `±j` has been counted as left-half-plane. The even part `x + 1` and the odd part `x² − 4x − 5 = (x + 1)(x − 5)` (`x = s²`) share the factor `x + 1`, which is exactly the `s² + 1`.

![Roots of s^5 − 4s^3 + s^2 − 5s + 1 and a zoom at +j showing how a tiny change of the fourth coefficient moves the pair into either half-plane](figures/d16_epsilon_trap.png)

**How often, measured** (12,000 structured polynomials with known roots):

- tables that need **no** `ε` (regular, or with zero rows, or with roots at the origin): **exact**, 10,779 polynomials, 0 disagreements;
- `ε` needed and **no** root on the axis: right in 993 of 993;
- `ε` needed, axis roots present and a zero row appears later in the table: right in 99 of 99;
- `ε` needed, axis roots present, **no** zero row: wrong in **129 of 129** (the split cannot show the axis roots), and even the **right-half-plane count** is wrong in 58 of them;
- of those 129, 119 have a non-zero constant term; for 113 of the 119 the table of the **reversed polynomial** needs no `ε` and is exact (for the other 6 it needs `ε` again, so it is no cure there).

**What to do.** In an exam this case is rare (none of the eleven past questions needs it). If the table has a zero first element, first check whether `s² + ω²` could divide the polynomial (even and odd parts with a common factor); if in doubt, build the table of the reversed polynomial, substitute `s = jω` and split into real and imaginary parts (§8.1), or find the roots.

---

## 8. Gain ranges, marginal gain and conditional stability

### 8.1 Two ways to find the marginal gain

For a characteristic polynomial that contains `K`, the loop is **marginally stable** at the value of `K` where a pole pair reaches the axis. Either

- **Routh:** set to zero the first-column entry that contains `K` (usually `s¹`); the row above gives `A(s)` and `ω`; or
- **`jω` substitution:** put `s = jω` in `D(s) = 0`; the real and imaginary parts are two equations in `K` and `ω`.

Both are computed for every case below (the substitution with sympy, and the neighbourhood of the answer by root finding: all poles in the LHP just below `K_c`, a pair at `±jω_c` at `K_c`, a pair in the RHP just above).

For the **cubic** `s³ + (a + b)s² + ab s + K`, that is `K/(s(s + a)(s + b))` in unity feedback: stable for `0 < K < ab(a + b)` and marginal at `K_c = ab(a + b)`, `ω_c = √(ab)`.

| Loop (unity feedback) | Characteristic polynomial | `K_c` | `ω_c` |
|---|---|---|---|
| `K/(s(s + 1)(s + 2))` (2019 Q42 has this loop) | `s³ + 3s² + 2s + K` | 6 | `√2` |
| `K(s + 11)/(s(s + 2)(s + 8))` (2020 Q23) | `s³ + 10s² + (16 + K)s + 11K` | 160 | `4√11 = 13.27` |
| `K/(s(s + 7)(s + 11))` (2026 Q59) | `s³ + 18s² + 77s + K` | `1386` | `√77 = 8.77` |
| **Ex 7.** `K/(s(s + 2)(s + 4))` | `s³ + 6s² + 8s + K` | 48 | `2√2 = 2.83` |

For 2020 Q23 the table gives the `s¹` entry `(160 − K)/10`, so `K < 160`, and `A(s) = 10s² + 11K = 0` gives `s² = −176`.

![Closed-loop poles of the three past-year loops as the gain grows, with the crossing of the imaginary axis marked](figures/d16_gain_loci.png)

**Ex 8.** `s⁴ + 6s³ + 11s² + 6s + K`. Rows `[1 11 K]`, `[6 6]`, `[10 K]`, `[(60 − 6K)/10]`, `[K]`: stable for `0 < K < 10`. At `K = 10` the `s¹` row is zero, `A(s) = 10s² + 10`, and `s⁴ + 6s³ + 11s² + 6s + 10 = (s² + 1)(s² + 6s + 10)`.

### 8.2 Conditional stability

**Ex 9.** `L(s) = K(s + 1)²/s³`. The characteristic polynomial is `s³ + Ks² + 2Ks + K`, stable iff `K · 2K > 1 · K`, i.e. **`K > 1/2`**. Below `1/2` two poles are in the RHP; at `K = 1/2` the polynomial is `(s + ½)(s² + 1)`. So the loop is stable only for **high** enough gain, and **lowering** the gain destroys stability: this is **conditional stability** (stable only inside a window of gain, here an unbounded window above `1/2`; a typical cause is several integrators in the loop). The handbook shows the idea tersely (p. 4.35), and the note uses the standard meaning.

![Largest real part of the poles of K(s+1)^2/s^3 against K and the pole positions for three gains](figures/d16_conditional.png)

### 8.3 Several parameters

With two unknowns the Routh conditions are **inequalities that cut a region**. For the PI loop of 2021 Q48 the region is `0 < K_I < (1 + K_P)(9 − K_P)/8`, `K_P < 9`, and the largest `K_I` is found by completing the square (§10). Read each entry of the first column as one inequality and check the **sign of the pivot** before multiplying through.

---

## 9. Relative stability, and where Routh stops

### 9.1 A shifted axis

To test whether **all poles lie to the left of the line `Re s = −σ₀`**, substitute `s = z − σ₀` in `D(s)` and apply Routh to the polynomial in `z`: all `z`-roots in the left half-plane means all `s`-roots have `Re s < −σ₀`. (**`z − σ₀`, not `z + σ₀`**: the shift `s = z + σ₀` tests a line on the other side; on the 3,997 random polynomials of the verifier the first agrees with the roots every time, the second only on 1,131 of them.) The number of sign changes counts the roots to the **right** of the line.

**2024 Q37** is this: `(s + 1)(s + 2)(s + 3) + K` with `s = z − 1` becomes `z³ + 3z² + 2z + K`, stable for `0 < K < 6`. The impulse response decays faster than `e^{−t}` exactly for `0 < K < 6` (the loop is merely stable for `−6 < K < 60`). **P6** in §11 uses `z − ½`.

### 9.2 A time delay is not a polynomial

A delay `e^{−sT}` has infinitely many poles, so the Routh array cannot be applied directly. The temptation is to approximate `e^{−sT}` by a polynomial or a Padé ratio. The handbook (p. 4.36) marks "`e^{−sT} ≈ 1 − sT`, then Routh" as a common mistake; the numbers agree, and the error goes **both ways**:

`s² + s + K e^{−s}` (`T = 1`): the exact boundary is `K_c = ω/sin ω = 1.135` at `ω = 0.860` (from `ω tan ω = 1`, both solved numerically and confirmed by a root search: the rightmost pole crosses the axis there). The Taylor truncation `1 − s` gives `s² + (1 − K)s + K`, stable for `K < 1` (**12 % low**); the Padé form `(1 − s/2)/(1 + s/2)` gives `s³/2 + 3s²/2 + (1 − K/2)s + K`, stable for `K < 6/5` (**6 % high**, so it declares `1.135 < K < 1.2` stable when it is not).

![Largest real part of the poles of s^2 + s + K e^(−s) against K with the Taylor and Pade approximations and their thresholds](figures/d16_delay.png)

The handbook's "Limitation of Routh" list (p. 4.36) says the same: finite-order polynomials with constant coefficients only. Use a delay only with the `jω` substitution (the frequency methods of Day 18 handle it exactly), never with a truncated series.

---

## 10. Past-year questions (all solved, all consistent with the official keys)

Papers and keys: `02_Previous_Year_Papers/<year>/`. **Try each question from the paper first.** The 2019 and 2021 papers and keys are scanned images, so the text of 2019 Q42 and 2021 Q48 is as I read it from the page, and their keys (5.99 to 6.01 and 3.125) were read by eye; the 2020 and 2022 – 2026 keys have a text layer and are compared by the verifier. The figures below are **mine**, not the paper's.

| # | Question | Marks | Official answer | Concept it tests |
|---|---|---|---|---|
| 1 | 2019 Q42 (NAT) | 2 | **5.99 to 6.01** (scanned key) | Integral control `K/s` on `1/(s² + 3s + 2)`: the gain at which two poles reach the `jω` axis |
| 2 | 2020 Q23 (NAT) | 1 | **160** | `K(s + 11)/(s(s + 2)(s + 8))`: the marginal gain |
| 3 | 2020 Q55 (NAT) | 2 | **30** | `G = 1/(s(s + 1))`, `C = K(s + 1)/(s + 3)`: `K_v` of the product, ramp error 0.1 |
| 4 | 2021 Q48 (NAT) | 2 | **3.125** (scanned key) | PI control of `2/(s³ + 4s² + 5s + 2)`: the largest `K_I` over both gains |
| 5 | 2022 Q44 (MCQ) | 2 | **A** | Even polynomial `s⁴ + 5s² + 4 + K`: all four roots on the axis |
| 6 | 2022 Q60 (NAT) | 2 | **-0.11 to -0.09** | The error due to a unit step disturbance (integrator after the entry point) |
| 7 | 2023 Q41 (MCQ) | 2 | **A** | Ramp error of `k/(s(s + 2))`: `2α/k` |
| 8 | 2024 Q13 (MCQ) | 1 | **D** | `6/(s(s + 1)(s + 2))`: the error formula fails, the poles are `±j√2` |
| 9 | 2024 Q37 (MCQ) | 2 | **A** | `K/((s + 1)(s + 2)(s + 3))`: decay faster than `e^{−t}` (shifted axis) |
| 10 | 2025 Q37 (MCQ) | 2 | **A** | A quintic: `(L, I, R) = (2, 2, 1)` from a row of zeros |
| 11 | 2026 Q59 (NAT) | 2 | **1386** | `K/(s(s + 7)(s + 11))`: the marginal gain |

Total: **20 marks**. Four of the eleven are error questions; their responses are in one picture, and each solution below points to its panel.

![Four past-year error questions: the ramp error of 2020 Q55, the disturbance of 2022 Q60, the ramp error of 2023 Q41 and the oscillating error of 2024 Q13](figures/d16_pyq_errors.png)

### 2019 Q42 (NAT, 2 marks): integral control and two poles on the axis
`02_Previous_Year_Papers/2019/GATE2019_EC_QuestionPaper.pdf`, PDF page 23 (scanned, printed page 18/27). A unity-feedback system has an integral compensator `K/s` in front of `G(s) = 1/(s² + 3s + 2)`, `K > 0`. The positive value of `K` for which there are **exactly two poles** of the closed loop on the `jω` axis is ____ (two decimal places).

**Solution.** The open loop is `K/(s(s + 1)(s + 2))` and the characteristic polynomial is `s(s² + 3s + 2) + K = s³ + 3s² + 2s + K`. The cubic rule (§6.3) gives stability for `K < 3 · 2 = 6`. At `K = 6`, `IP = EP` and `s³ + 3s² + 2s + 6 = (s + 3)(s² + 2)`: **two poles at `±j√2` and one at `−3`**. So **`K = 6.00`**, inside the official key 5.99 to 6.01 (scanned). A scan of `K` from 0.01 to 60 finds exactly two axis poles only at `K = 6.00`. The left panel of the root picture in §8.1 shows the pair crossing there.

**The traps.** The answer is the boundary value, not a range; and the polynomial is a cubic after the integrator is included (the plant alone is a quadratic, which would be stable for every `K`).

### 2020 Q23 (NAT, 1 mark): the marginal gain
`02_Previous_Year_Papers/2020/GATE2020_EC_QuestionPaper.pdf`, PDF page 8. The loop transfer function of a negative-feedback system is `G(s)H(s) = K(s + 11)/(s(s + 2)(s + 8))`. The value of `K` for which the system is **marginally stable** is ____.

**Solution.** `s(s + 2)(s + 8) + K(s + 11) = s³ + 10s² + (16 + K)s + 11K`. The table is `[1, 16 + K]`, `[10, 11K]`, `[(10(16 + K) − 11K)/10 = (160 − K)/10]`, `[11K]`, so the loop is stable for `0 < K < 160`. At **`K = 160`** the `s¹` row is zero with `A(s) = 10s² + 1760`, i.e. `s = ±j√176 = ±j13.27`. Official key: 160. (The `jω` substitution gives the same pair of numbers.)

**The traps.** Forgetting that the zero puts `K` into the `s` coefficient as well as into the constant term; the entry `10(16 + K) − 11K` is where `K` nearly cancels.

### 2020 Q55 (NAT, 2 marks): the gain for a ramp error of 0.1
`02_Previous_Year_Papers/2020/GATE2020_EC_QuestionPaper.pdf`, PDF page 18. In a closed loop with unity feedback, `C(s)` and `G(s)` are in series, `G(s) = 1/(s(s + 1))` and `C(s) = K(s + 1)/(s + 3)`. If the steady-state error for a **unit ramp** input is 0.1, then `K` is ____.

**Solution.** `C(s)G(s) = K(s + 1)/(s(s + 1)(s + 3)) = K/(s(s + 3))`, a type-1 loop with `K_v = K/3`. The closed loop is `(s + 1)(s² + 3s + 30)` for `K = 30`: stable (the cancelled pole stays at `−1`, a stable mode). `e_ss = 1/K_v = 3/K = 0.1`, so **`K = 30`**, the official key. Measured: the error of the closed loop with `K = 30` settles at 0.1 (top left panel of the figure above).

**The traps.** Taking `K_v = K` (forgetting the `/3`, which gives `K = 10`); and worrying about the cancellation: it does not change `K_v`, and the error is only meaningful because the remaining loop is stable.

### 2021 Q48 (NAT, 2 marks): the largest integral gain of a PI controller
`02_Previous_Year_Papers/2021/GATE2021_EC_QuestionPaper.pdf`, PDF page 35 (scanned, printed page 35 of 36). A unity-feedback system uses proportional-integral control `K_P + K_I/s` on the plant `2/(s³ + 4s² + 5s + 2)`. The stability is controlled by tuning `K_P` and `K_I`. The **maximum value of `K_I`** that keeps the system stable or, in the worst case, marginally stable is ____ (three decimal places).

![The stable region of the PI loop in the K_P, K_I plane with the maximum K_I = 25/8 marked at K_P = 4](figures/d16_pi_region.png)

**Solution.** The characteristic polynomial is `s(s³ + 4s² + 5s + 2) + 2(K_P s + K_I) = s⁴ + 4s³ + 5s² + (2 + 2K_P)s + 2K_I`. The table:

| Row | Entries |
|---|---|
| `s⁴` | `1`, `5`, `2K_I` |
| `s³` | `4`, `2 + 2K_P` |
| `s²` | `(9 − K_P)/2`, `2K_I` |
| `s¹` | `(2 + 2K_P) − 16K_I/(9 − K_P)` |
| `s⁰` | `2K_I` |

Conditions: `K_P < 9` (pivot of `s²`), `K_I > 0`, and the `s¹` entry positive: `K_I < (1 + K_P)(9 − K_P)/8`. The bound is a downward parabola, `25/8 − (K_P − 4)²/8`, so the largest `K_I` is **`25/8 = 3.125` at `K_P = 4`**, the official key (scanned). At that point the `s¹` row is zero with `A(s) = (5/2)s² + 25/4`: the marginal poles are `±j√(5/2) = ±j1.581`, and the other two are in the LHP. The verifier checks the region against the closed-loop poles on a grid of 44,749 points (all agree).

**The traps.** Integral control alone (`K_P = 0`) gives only `K_I < 9/8`; the question asks for the maximum over **both** gains.

### 2022 Q44 (MCQ, 2 marks): an even polynomial with all roots on the axis
`02_Previous_Year_Papers/2022/GATE2022_EC_QuestionPaper.pdf`, PDF page 37. Consider the even polynomial `p(s) = s⁴ + 5s² + 4 + K`, where `K` is an unknown real parameter. The complete range of `K` for which `p(s)` has **all its roots on the imaginary axis** is (A) `−4 ≤ K ≤ 9/4` (B) `−3 ≤ K ≤ 9/2` (C) `−6 ≤ K ≤ 5/4` (D) `−5 ≤ K ≤ 0`.

![The roots of s^4 + 5s^2 + 4 + K as K goes from −6 to 4: all on the axis for K from −4 to 9/4, a real pair leaving below −4, four complex roots above 9/4](figures/d16_q2022_44.png)

**Solution.** The polynomial is even, so put `x = s²`: `x² + 5x + (4 + K) = 0`. A root `s = jω` needs `x = −ω² ≤ 0`, so **both `x`-roots must be real and non-positive**: discriminant `25 − 4(4 + K) ≥ 0` gives `K ≤ 9/4`; product `4 + K ≥ 0` gives `K ≥ −4`; the sum `−5` is negative. Hence **`−4 ≤ K ≤ 9/4`: (A)**, the official key. The ends belong to the set: `K = −4` gives `s²(s² + 5)` (roots `0, 0, ±j√5`) and `K = 9/4` gives a double pair `±j√2.5`.

Routh cross-check: the `s³` row is a row of zeros at once (an even polynomial), `A(s) = p(s)`, `A′ = 4s³ + 10s`; the table `[1 5 4+K]`, `[4 10]`, `[5/2, 4 + K]`, `[(9 − 4K)/(5/2)]`, `[4 + K]` has no sign change for `−4 < K < 9/4`, so all four roots are on the axis. The table gives the open interval; the ends need the `x` argument.

**The traps.** (B) fails at `K = 4` (`x² + 5x + 8` has complex roots, so the `s`-roots are off the axis); (C) fails at `K = −5` (`x² + 5x − 1` has a positive root, giving real `s = ±0.44`); (D) is too small (`K = 1` works) and also fails at `K = −5`.

### 2022 Q60 (NAT, 2 marks): the error due to a step disturbance
`02_Previous_Year_Papers/2022/GATE2022_EC_QuestionPaper.pdf`, PDF page 49. In the block diagram `R(s)` goes through a summing junction (unity negative feedback from `Y`), then the gain `10`, then a second summing junction where the disturbance `D(s)` is added, then `1/(s(s + 10))` to give `Y(s)`. The error is `e(t) = r(t) − y(t)`. With `r(t) = 0`, the steady-state error `e(∞)` due to a unit step disturbance is ____ (two decimal places).

**Solution.** `G₁ = 10` (before the entry point) and `G₂ = 1/(s(s + 10))` (after it): case a of §4. `Y/D = G₂/(1 + G₁G₂) = 1/(s² + 10s + 10)`; the roots `−1.13` and `−8.87` are in the LHP, so `y(∞) = 1/10 = 0.1`. With `r = 0`, **`e(∞) = −y(∞) = −0.10`**, inside the official key −0.11 to −0.09 (top right panel of the figure above). The shortcut: with an integrator in `G₂`, `e = −1/G₁(0) = −1/10`.

**The traps.** The sign (`+0.10` is a common wrong answer: `e = r − y = −y`), and using `1/(1 + K_p)` for a disturbance that does not enter at the input.

### 2023 Q41 (MCQ, 2 marks): the ramp error of `k/(s(s + 2))`
`02_Previous_Year_Papers/2023/GATE2023_EC_QuestionPaper.pdf`, PDF page 28. A closed-loop system with unity negative feedback has the forward path `k/(s(s + 2))`, `k > 0`, `α > 0`. The steady-state error due to the ramp input `R(s) = α/s²` is (A) `2α/k` (B) `α/k` (C) `α/(2k)` (D) `α/(4k)`.

**Solution.** The loop is type 1 and stable (`s² + 2s + k`, `k > 0`); `K_v = lim s · k/(s(s + 2)) = k/2`, so `e_ss = α/K_v = `**`2α/k`: (A)**, the official key. Measured with `k = 3`, `α = 2.5`: 1.6667 = `2α/k`, and only option (A) matches (bottom left panel of the figure above).

**The traps.** Writing `K_v = k` (the gain in the numerator) without the `2` of the pole: (B). `α/(2k)` and `α/(4k)` come from dividing by extra factors of 2.

### 2024 Q13 (MCQ, 1 mark): the error formula fails
`02_Previous_Year_Papers/2024/GATE2024_EC_QuestionPaper.pdf`, PDF page 11. In the unity-feedback system shown, `G(s) = 6/(s(s + 1)(s + 2))`. If the input `r(t)` is a unit step, then (A) `lim e(t) = 0` (B) `lim e(t) = 1/3` (C) `lim e(t) = 1/4` (D) `lim e(t)` does not exist, `e(t)` is oscillatory.

**Solution.** The type-1 formula gives `1/(1 + K_p) = 0` (`K_p = ∞`): option (A), and it is **wrong**. The closed-loop polynomial is `s(s + 1)(s + 2) + 6 = s³ + 3s² + 2s + 6`, with `IP = 3 · 2 = 6 = EP`: `(s + 3)(s² + 2)`, poles `−3` and **`±j√2`**. The loop is only marginally stable, `E(s) = (s² + 3s + 2)/((s + 3)(s² + 2))` has poles on the axis, and the final-value theorem does not apply. Partial fractions give a sustained part `(9/11)cos(√2 t) + (6/(11√2)) sin(√2 t)`, of amplitude `√99/11 = 0.905`: `e(t)` oscillates between about `±0.905` forever (measured; bottom right panel). **(D)**, the official key.

**The traps.** Applying `1/(1 + K_p)` without checking stability is exactly (A). For a unit step on a type-1 loop the "obvious" answer is 0; the question is worth one mark because it rewards the habit of §1.3.

### 2024 Q37 (MCQ, 2 marks): decay faster than `e^{−t}`
`02_Previous_Year_Papers/2024/GATE2024_EC_QuestionPaper.pdf`, PDF page 28. A unity negative feedback system has the forward path `G(s) = K/((s + 1)(s + 2)(s + 3))`. The impulse response of the closed-loop system decays faster than `e^{−t}` if (A) `1 ≤ K ≤ 5` (B) `7 ≤ K ≤ 21` (C) `−4 ≤ K ≤ −1` (D) `−24 ≤ K ≤ −6`.

![The largest real part of the poles of the closed loop against K with the zone where every pole is left of −1 shaded, and the four options below](figures/d16_q2024_37.png)

**Solution.** The characteristic polynomial is `s³ + 6s² + 11s + 6 + K`. "Faster than `e^{−t}`" means **every pole has `Re s < −1`**: shift with `s = z − 1` (§9.1): `z³ + 3z² + 2z + K`, stable iff `0 < K < 3 · 2 = 6`. The question says "if", so a sufficient range is wanted: the only option **inside `(0, 6)`** is (A). The official key is **A**.

**The traps.** The ordinary stability range is `−6 < K < 60` (from `0 < 6 + K < 66`), and (B) `7 – 21` and (C) `−4 – −1` both lie inside it, so a student who tests plain stability finds three of the four options "stable". Only the shifted test removes them: at `K = 7` the rightmost pole is at `Re s > −1`, and for `K = −1` the real pole is at about `−0.68`; (D) is partly unstable.

### 2025 Q37 (MCQ, 2 marks): the split of a quintic
`02_Previous_Year_Papers/2025/GATE2025_EC_QuestionPaper.pdf`, PDF page 32. For `p(s) = s⁵ + 7s⁴ + 3s³ − 33s² + 2s − 40`, let `L`, `I`, `R` be the numbers of roots with negative real part, purely imaginary, and positive real part. Which option is correct? (A) `L = 2, I = 2, R = 1` (B) `L = 3, I = 2, R = 0` (C) `L = 1, I = 2, R = 2` (D) `L = 0, I = 4, R = 1`.

![The roots of the quintic and its Routh table with the row of zeros, the auxiliary polynomial and the sign column](figures/d16_q2025_37.png)

**Solution.**

| Row | Entries |
|---|---|
| `s⁵` | `1`, `3`, `2` |
| `s⁴` | `7`, `−33`, `−40` |
| `s³` | `54/7`, `54/7` |
| `s²` | `−40`, `−40` |
| `s¹` | `0`: a row of zeros; `A(s) = −40(s² + 1)`, `A′ = −80s` → `−80` |
| `s⁰` | `−40` |

The first column `1, 7, 54/7, −40, −80, −40` has **one sign change**: **`R = 1`**. The auxiliary polynomial has degree 2 and there is no sign change from its row downwards: **`I = 2`** (`±j`). Then `L = 5 − 1 − 2 = 2`. Factorisation confirms it: `p(s) = (s² + 1)(s − 2)(s + 4)(s + 5)`. **(A)**, the official key.

**The traps.** All four options add up to 5, so the sum does not help. The table rules them out one by one: (B) needs no sign change (`R = 0`), (C) needs two (`R = 2`) and (D) needs a degree-4 auxiliary polynomial (`I = 4`); the table has one sign change and an auxiliary polynomial of degree 2. I found no simple slip that produces (B), (C) or (D).

### 2026 Q59 (NAT, 2 marks): the marginal gain of `K/(s(s + 7)(s + 11))`
`02_Previous_Year_Papers/2026/GATE2026_EC_QuestionPaper.pdf`, PDF page 56. In the unity negative feedback system with forward path `K/(s(s + 7)(s + 11))`, the value of `K > 0` at which the system remains **marginally stable** is ____ (answer in integer).

**Solution.** `s³ + 18s² + 77s + K`: stable iff `K < 18 · 77 = 1386`. At **`K = 1386`** `IP = EP` and the polynomial factors as `(s + 18)(s² + 77)`: a pair at `±j√77 = ±j8.77` and a pole at `−18`. The official key is 1386 (right panel of the root picture in §8.1). The general rule of §8.1 gives it in one line: `ab(a + b) = 7 · 11 · 18`.

**The traps.** Using `K = 77` (`ab`) or `K = 18` (`a + b`); the answer is their product.

---

## 11. Practice (answers at the end of this section)

**P1.** `G(s) = 10(s + 3)/(s(s + 2)(s + 6))` in unity feedback, `r(t) = 2 + 4t`. Find `e_ss`.

**P2.** `G(s) = 50(s + 1)/(s²(s + 10))` in unity feedback, `r(t) = t²`. Find `e_ss`.

**P3.** `G(s) = 40/(s(s + 5))`, `H(s) = 0.5`. For a unit step find `c(∞)`, `e₁`, `e₂` and `e₃`; for a unit ramp find `e₁`.

**P4.** A plant `1/(s + 2)` is controlled in unity feedback by a unit step disturbance entering at the plant input, `r = 0`. (a) With a proportional controller `K`, find the smallest `K` that keeps `|y(∞)| ≤ 0.05`. (b) Find `y(∞)` with `C(s) = 18(s + 1)/s`.

**P5.** `G(s) = K/(s(s + 2)(s² + 2s + 2))` in unity feedback. Find (a) the range of `K` for stability, (b) the marginal gain and frequency, and (c) the unit-ramp error for `K = 4`.

**P6.** `K/(s(s + 2)(s + 4))` in unity feedback. Find the range of `K` for which **all poles are to the left of `Re s = −0.5`**.

<details><summary><b>Answers</b></summary>

**P1.** The closed loop is `s³ + 8s² + 22s + 30` (`IP = 176 > EP = 30`: stable). `K_v = 10 · 3/(2 · 6) = 2.5`. The step part gives 0, the ramp part `4/K_v`: **`e_ss = 1.6`**.

**P2.** `s³ + 10s² + 50s + 50` is stable (`IP = 500 > 50`). `K_a = 50 · 1/10 = 5`. `t² = 2 · (t²/2)`, so **`e_ss = 2/5 = 0.4`**.

**P3.** The closed loop `s² + 5s + 20` is stable, and `T(0) = 1/H(0)`: **`c(∞) = 2`**. `e₁ = r − Hc = 1 − 1 = `**`0`**; `e₂ = r − c = `**`−1`**; `e₃ = r/H(0) − c = 2 − 2 = `**`0`**. For the ramp, `GH = 20/(s(s + 5))` has `K_v = 4`, so **`e₁ = 1/4 = 0.25`**.

**P4.** `Y/D = P/(1 + CP)`. (a) With `C = K`: `Y/D = 1/(s + 2 + K)`, `y(∞) = 1/(2 + K) ≤ 0.05` gives **`K ≥ 18`**. (b) With `C = 18(s + 1)/s` the loop `s² + 20s + 18` is stable and `y(∞) = `**`0`**: the integrator sits before the entry point (§4).

**P5.** The characteristic polynomial is `s⁴ + 4s³ + 6s² + 4s + K`: rows `[1 6 K]`, `[4 4]`, `[5, K]`, `[4 − 4K/5]`, `[K]`. (a) **`0 < K < 5`**. (b) **`K_c = 5`**, and the zero `s¹` row gives `A(s) = 5s² + 5`: **`ω = 1`**; indeed `s⁴ + 4s³ + 6s² + 4s + 5 = (s² + 1)(s² + 4s + 5)`. (c) `K_v = K/(2 · 2) = K/4 = 1` for `K = 4`, so the **unit-ramp error is 1**.

**P6.** Put `s = z − ½` in `s³ + 6s² + 8s + K`: `z³ + 4.5z² + 2.75z + (K − 2.625)`. Stable in `z` iff `K − 2.625 > 0` and `4.5 · 2.75 = 12.375 > K − 2.625`: **`2.625 < K < 15`**. (The unshifted range is `0 < K < 48`: a loop can be stable and still have a pole within 0.5 of the axis.)

</details>

---

## 12. The mistakes that cost marks (checklist)

**Steady-state error**
- [ ] Using the error formula without first testing that the **closed loop is stable** (2024 Q13).
- [ ] Reading the type from the closed loop, or from the order of the system: it is the number of integrators of the **open loop** `GH`.
- [ ] Taking the numerator constant as `K_v`: use `K_v = lim sG(s)`, or the time-constant form (Ex A).
- [ ] Forgetting that a parabola `t²` is `2 · (t²/2)`: the error is `2/K_a`.
- [ ] Mixing up the three errors when `H ≠ 1` (`r − b`, `r − c`, `r/H(0) − c`; §3).
- [ ] Putting the integrator after the disturbance entry point and expecting it to reject the disturbance (§4), or forgetting the **minus sign** of `e = r − y = −y`.
- [ ] Reporting a finite error for an input the loop cannot follow (for example `1/K_v` for a type-0 loop and a ramp): that table entry is `∞`.

**Stability and the Routh array**
- [ ] Building the table before looking at the coefficients: a missing power or a negative coefficient already means "not stable".
- [ ] Concluding "stable" from positive coefficients alone for degree 3 or more (`s³ + s² + 2s + 8`).
- [ ] Dividing by the wrong pivot: each entry is divided by the first entry of the row **directly above**; multiply a row only by a **positive** number.
- [ ] Reporting the sign changes as the number of **left**-half-plane roots (they count the right-half-plane roots).
- [ ] In the `ε` case: choosing `ε` negative, or not letting `ε → 0⁺` before reading the signs; and trusting the `ε` count when the polynomial may have `jω` roots but no zero row (§7.3).
- [ ] With a row of zeros: forming `A(s)` from the **zero row** instead of the row **above** it; forgetting to replace the zero row by `dA/ds`.
- [ ] Calling a system with **two** zero rows marginal: repeated `jω` roots are unstable (Ex 4).
- [ ] Forgetting to factor out the roots at the origin first (Ex 6), or counting a double root at the origin as marginal.
- [ ] Confusing "marginally stable" (simple axis poles, bounded response to an impulse) with BIBO stable (it is not: a bounded input at the pole frequency grows).

**Gain ranges and relative stability**
- [ ] Giving a range when the question asks for the **value** at marginal stability, or the reverse.
- [ ] Reading the range from the first inequality only: every entry of the first column gives one (Ex 8, 2021 Q48).
- [ ] Shifting the wrong way: `s = z − σ₀`, not `z + σ₀`, to test `Re s < −σ₀` (2024 Q37, P6).
- [ ] Testing plain stability when the question asks for a **faster decay** (the options are built to catch this).
- [ ] Replacing a delay `e^{−sT}` by `1 − sT` and applying Routh (§9.2): the error is large and its direction is not fixed.
- [ ] For an even polynomial, using the table alone when the **end points** matter (2022 Q44: use `x = s²`).

---

## 13. One-page formula sheet (copy this)

```
ERROR                    e = r - c = r - G e  ->  E = R/(1 + G);   e_ss = lim s R/(1 + G)   ONLY if the closed loop is stable (2024 Q13)
                         input:  step 1/s   ramp 1/s^2   parabola 1/s^3 (this is t^2/2;  t^2 is twice as much)
TYPE AND CONSTANTS       type N = integrators in the OPEN loop GH;  Kp = lim G,  Kv = lim s G,  Ka = lim s^2 G
                         type 0: step 1/(1+Kp), ramp inf, parabola inf      type 1: 0, 1/Kv, inf      type 2: 0, 0, 1/Ka      type 3: 0, 0, 0
                         time-constant form K prod(1 + s Tz)/(s^N prod(1 + s Tp)):  K IS the constant;  monic form: Kv = K prod(z)/prod(p)
                         combined input: add the errors;  amplitude A multiplies the error
                         standard 2nd order w_n^2/(s(s + 2 zeta w_n)):  Kv = w_n/(2 zeta),  e_ramp = 2 zeta/w_n      K/(s(s+a)): Kv = K/a
NON-UNITY FEEDBACK       e1 = r - b (b = Hc): E1/R = 1/(1 + GH), use the type of GH        e2 = r - c: E2/R = (1 + GH - G)/(1 + GH) = 1 - T
                         e3 = r/H(0) - c = e1/H(0)         G_eq = G/(1 + G(H - 1)) is the unity-feedback loop for e2
DISTURBANCE              r = 0, d between G1 and G2:  Y/D = G2/(1 + G1 G2 H);   e = -y;   unit step, H = 1:  e = -G2(0)/(1 + G1(0) G2(0))
                         integrator in G1 (before the entry): e = 0.   integrator only in G2: e = -1/G1(0).   None: non-zero
STABILITY CLASSES        all poles open LHP: stable (BIBO).   simple jw poles (simple pole at 0 too), rest LHP: marginal (NOT BIBO stable)
                         repeated jw pole (s^2, (s^2 + w^2)^2) or any RHP pole: unstable.   marginal = boundary; gain for marginal stability: jw crossing
COEFFICIENTS             all roots in the open LHP  =>  all coefficients positive (no missing power).   NOT sufficient from degree 3 (s^3 + s^2 + 2s + 8)
                         missing power or a negative coefficient => a root in the CLOSED right half-plane
ORDER 2, 3, 4            order 2: a2, a1, a0 same strict sign
                         order 3 (all > 0): IP = a2 a1 > EP = a3 a0  stable;  IP = EP: one LHP + pair +-j sqrt(a1/a3);  IP < EP: one LHP + two RHP
                         order 4 (all > 0): a3 a2 > a4 a1  and  a1 (a3 a2 - a4 a1) > a3^2 a0
ROUTH ARRAY              row s^n: a_n, a_{n-2}, ...;  row s^{n-1}: a_{n-1}, a_{n-3}, ...;  rows A = [a1 a2 a3 ..] above B = [b1 b2 b3 ..]:  next row c_j = (b1 a_{j+1} - a1 b_{j+1})/b1
                         sign changes in the first column = roots in the OPEN right half-plane.   a row may be scaled by a POSITIVE number
ZERO IN FIRST COLUMN     replace by eps > 0, finish, eps -> 0+, count.  Fails (axis roots filed in a half-plane) when jw roots exist and no zero row appears.
                         Reversed polynomial s^n D(1/s) has the same (LHP, axis, RHP) split: retry without eps.
ROW OF ZEROS             A(s) from the row ABOVE the zero row (even polynomial); replace the zero row by dA/ds; roots of A are roots of D (symmetric about origin)
                         axis roots = deg A - 2 x (sign changes from the A(s) row down);  zero rows = largest multiplicity of a mirrored root;
                         two or more zero rows with no sign change: repeated jw roots: UNSTABLE.   Roots at the origin: factor out s^k first.
MARGINAL GAIN            set the K-containing first-column entry to 0 (usually s^1), omega from A(s);  or put s = jw in D(s) = 0 (real and imaginary parts)
                         K/(s(s+a)(s+b)):  stable for 0 < K < a b (a + b);  K_c = ab(a+b),  w_c = sqrt(ab)       (1,2): 6, sqrt2    (2,4): 48, 2 sqrt2    (7,11): 1386, sqrt77
CONDITIONAL STABILITY    K(s+1)^2/s^3: s^3 + K s^2 + 2K s + K stable only for K > 1/2:  lowering the gain loses stability
RELATIVE STABILITY       all roots with Re s < -sigma0  <=>  D(z - sigma0) is Hurwitz  (s = z - sigma0);   sign changes count the roots to the RIGHT of the line
                         even polynomial: put x = s^2;  all roots on the axis <=> both x roots real and <= 0
TIME DELAY               e^{-sT} is not a polynomial: Routh is not applicable;  1 - sT and Pade both mislead (s^2 + s + K e^{-s}: exact 1.135, Taylor 1.0, Pade(1,1) 1.2)
```

---

## 14. Self-test before you move to Day 17

You are ready if you can, **without looking**:

- [ ] state the final-value theorem with its condition, and say why the type-1 formula fails for `6/(s(s + 1)(s + 2))` (2024 Q13)
- [ ] fill the type table from memory, read `K_p`, `K_v`, `K_a` from a transfer function in either form, and handle `t²` against `t²/2` (Ex A)
- [ ] compute `e₁`, `e₂` and `e₃` for a loop with `H ≠ 1` (§3)
- [ ] say where the integrator must sit to reject a disturbance and find the error for each case of §4 (2022 Q60)
- [ ] classify poles as stable, marginal or unstable, and explain why a marginal system is not BIBO stable (§5)
- [ ] reject a polynomial from its coefficients, and state which of the conditions is necessary and which is sufficient (order 2 against order 3)
- [ ] build a Routh array, count the right-half-plane roots, and use the cubic and quartic shortcuts (Ex 1)
- [ ] handle a zero in the first column (Ex 2) and a row of zeros (Ex 3 – Ex 6), including the repeated-root case, and say when the `ε` rule fails (§7.3)
- [ ] find a marginal gain and the crossing frequency two ways (§8.1), and a range of gain with several inequalities (Ex 8, 2021 Q48)
- [ ] recognise conditional stability (Ex 9) and test for poles left of a line with the **correct** shift (2024 Q37, P6)
- [ ] explain why `e^{−sT}` cannot be replaced by `1 − sT` (§9.2)
- [ ] score at least 17/20 on `Day16_Conceptual_Questions.md`

**Day 17 preview: the root locus.** Today you asked **for which gain** the loop is stable; tomorrow you ask **where the poles go** as the gain rises from 0 to ∞. Every `jω` crossing you computed today (`K = 6, 48, 160, 1386`) is a point where a branch of the root locus crosses the imaginary axis, and the conditional-stability example of §8.2 is a locus that starts in the right half-plane. The rules of the locus (angle and magnitude conditions, asymptotes, breakaway points, the departure angle) draw the picture without solving the polynomial, and the Routh array supplies the crossing you cannot read from the sketch. 2020 Q40, 2022 Q22, 2024 Q38, 2025 Q26 and 2026 Q40 are the Day 17 questions.

---

## 15. Sources and further reading

**Pages read for this note.** A research pass read the three Wikipedia pages below through a page-reading tool, and I read the handbook pages as images. I give the coverage of each and mark what came back verbatim; every statement that matters was also verified numerically in this repository.

- **Gate-O-Pedia handbook** (`01_Notes/`), pp. 4.27 – 4.37 (PDF pages 243 – 253): **all 11 pages were rendered as images and viewed**, because the text extraction loses the symbols and the diagrams (and puts each page's footer before its text, so a page number taken from the extracted text is one too low). The handbook supplied: the error definitions and the type table (pp. 4.27 – 4.28), the three non-unity cases (pp. 4.29 – 4.30), the disturbance formula (pp. 4.30 – 4.31), the BIBO and marginal-stability picture (p. 4.31), the table of pole locations (p. 4.32), the Routh array and its special cases (pp. 4.32 – 4.36), the limits of Routh and the transportation lag (p. 4.36), and the shifted origin (p. 4.37). **Errors and gaps I found, read against the page images:**
  - **p. 4.27:** the "system error" forms (3) `∫r − ∫c` and (4) `dr/dt − dc/dt` are stated tersely and no past question uses them; the note uses `e = r − c` (or `r − b`).
  - **p. 4.32:** items (4) – (6) of the table of pole locations differ only by the words "multiple", "non repeated" and "repeated", and (5) and (6) read alike (both "unstable"); the note's table uses "simple" against "repeated".
  - **p. 4.33:** the formulas printed to the right of the Routh array are garbled, and two different formulas are both labelled `c₁`.
  - **p. 4.34:** rule (3) for a cubic is printed "IP = EP" but must be `IP < EP` (two RHP roots, one LHP); and the example `3s⁴ + s³ + 3s² + s + 2` prints the `s⁰` entry as 0, it is 2.
  - **p. 4.35:** the counting formula for the imaginary roots has an undefined "− C" (not needed, §7.2); "conditionally stable" is shown tersely, so the note uses the standard meaning (§8.2).
  - **p. 4.36:** "random power of `s` missing then at least 1 root in RHP" should say **closed** RHP (`s² + 1` has none in the open RHP); the **"Common Mistake"** box marks `e^{−x} ≈ 1 − x` followed by Routh as wrong, and my numbers agree (§9.2); the "Limitation of Routh" list (finite-order polynomials with constant coefficients only) is correct.
- [Wikipedia: Routh–Hurwitz stability criterion](https://en.wikipedia.org/wiki/Routh%E2%80%93Hurwitz_stability_criterion), [Final value theorem](https://en.wikipedia.org/wiki/Final_value_theorem) and [BIBO stability](https://en.wikipedia.org/wiki/BIBO_stability). The reading tool returned what it reported as the complete text of each page (about 33,700, 35,300 and 22,600 characters, no truncation marker), but **the formulas came back flattened** (fractions and superscripts merged into the line), so I used the pages only for statements in words and could not confirm any formula from them. I did not read the page text myself, and the wording below is as the reading pass reported it. What I took: the `ε` example ("replace 0 by ε > 0", with no caveat about the method); the auxiliary polynomial as the row "just above the row containing the zeroes", and the replacement of the zero row by the derivative's coefficients; the "same sign" conditions for orders 2, 3 and 4; the pole condition of the final-value theorem (open left half-plane, at most one pole at the origin) and the `9/(s² + 9)` case with poles at `±j3` where the prediction is not valid; and the BIBO condition that all poles be in the strict left half-plane. **Where the pages differ from this note:** the Routh page words the sign-change rule as the number of roots with a "non-negative" real part (§6.1); it gives the `ε` method without saying that it can mis-count axis roots (§7.3) and does not mention the reversed polynomial; the BIBO page does not discuss marginal stability.

**Standard results not taken from those pages, so derived and verified in this repository** (`tools/verify_day16.py`): the type table and the measured errors of three loops; superposition; the non-unity errors `e₁`, `e₂`, `e₃`; the four disturbance cases; the bounded and unbounded responses of each pole class and the resonance example; the Routh routine against root finding (12,000 structured and 11,206 random polynomials), including the limits of the `ε` rule and the reversed-polynomial fallback; the exact count of axis roots from the common factor of the even and odd parts; the zero-row count as the multiplicity of mirrored roots; the order-2, 3 and 4 rules; the marginal gains and crossing frequencies; the conditional-stability window; the PI region; the shifted axis; and the delay thresholds.

**Not verified numerically:** the physical remarks (servo, load step) and the general statement that "Routh is Euclid's algorithm on the even and odd parts" (taken from the Wikipedia page as a section title; what **is** verified is its consequence, that a zero row appears exactly when the even and odd parts share a factor). The claim that no other past question is mainly about the steady-state error or the Routh array rests on my sweep of the 2019 – 2026 Control questions; questions that need a Routh step inside a later topic are in the Day 17 note.

**About the answer keys and the figures.** The 2020 and 2022 – 2026 keys have a text layer and were compared directly by the verifier: 2020 Q23 is 160 and 2020 Q55 is 30; 2022 Q44 is **A**, 2022 Q60 is −0.11 to −0.09, 2023 Q41 **A**, 2024 Q13 **D**, 2024 Q37 **A**, 2025 Q37 **A**, 2026 Q59 1386. The 2019 and 2021 keys are scanned images, which I read **by eye**: 2019 Q42 is 5.99 to 6.01 and 2021 Q48 is 3.125. Those two papers are also scanned, so the question text is as I read it from the page image. The figures are generated by `tools/make_figures_day16.py`, and the numbers printed on them come from the same simulations as the verifier.

**Recommended practice:** Gate-O-Pedia pp. 4.27 – 4.37 after this note, with the cautions above in mind; a standard control text (Nise, Ogata or Kuo) for more steady-state and Routh problems, or the NPTEL and MIT OCW control lectures (I did not extract their text for this note); then `Day16_Conceptual_Questions.md`.
