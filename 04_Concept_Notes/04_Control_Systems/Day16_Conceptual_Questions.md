# Day 16 — 20 Conceptual Questions (Steady-State Error and Routh–Hurwitz Stability)

**Companion to:** `Day16_Steady_State_Error_and_Routh_Hurwitz_Stability.md` (read §1–§9 first)
**Time:** 45 minutes, pencil and paper. A calculator helps for Q4 and Q12.
**Format:** GATE style. Each question tests **one idea**, and the wrong options are the mistakes students actually make.

| Type | How it works | Self-score |
|---|---|---|
| **MCQ** | exactly one correct option | 1 mark if right |
| **MSQ** | one or more correct options; **no partial credit** | 1 mark only if your set is exactly right |
| **NAT** | type a number, no options | 1 mark if right |

Every number in the solutions is re-checked by `tools/verify_day16.py` (each error by measuring the closed-loop response of the transfer function, each Routh answer against numerical root finding, each option of the MCQ and MSQ questions by testing its statement, and the key table against the answers the verifier derives), and each answer was also derived by hand. Unless a question says otherwise, **feedback is negative**, the loops are unity-feedback, and `s` is the Laplace variable.

## What is in the set

| # | Type | Concept | Level | Review in the Day 16 note |
|---|---|---|---|---|
| 1 | MCQ | Which input leaves a finite, non-zero error on a type-2 loop | Easy | §2 |
| 2 | NAT | The ramp error of a type-1 loop with a zero | Easy | §2 |
| 3 | NAT | A combined input on a type-2 loop (`t²` against `t²/2`) | Medium | §2 |
| 4 | NAT | From a ramp-error specification to the overshoot | Medium | §2 |
| 5 | MSQ | When the error formula may be used | Medium | §1, §5 |
| 6 | NAT | The error `r − c` with a sensor gain | Medium | §3 |
| 7 | MCQ | Where the integrator must sit to reject a disturbance | Medium | §4 |
| 8 | NAT | The error caused by a step disturbance | Medium | §4 |
| 9 | MSQ | Three errors of one loop with `H = 2` | Medium | §3 |
| 10 | MCQ | Marginal stability against BIBO stability | Easy | §5 |
| 11 | NAT | Right-half-plane roots with a zero in the first column | Medium | §7 |
| 12 | NAT | The oscillation frequency at the marginal gain | Medium | §8 |
| 13 | NAT | The largest gain of a quartic | Medium | §8 |
| 14 | MSQ | Four statements about the Routh test | Medium | §5, §6, §7 |
| 15 | MCQ | The cubic with `IP = EP` | Easy | §6 |
| 16 | NAT | Axis roots from a row of zeros | Hard | §7 |
| 17 | MCQ | Which shift tests the poles to the left of a line | Medium | §9 |
| 18 | MCQ | Why the `ε` count is wrong | Hard | §7 |
| 19 | NAT | A Padé approximation of a delay | Hard | §9 |
| 20 | MSQ | Conditional stability | Hard | §8 |

---

## Part A: Steady-state error and the type table

### Q1 · MCQ
A unity negative-feedback loop has `G(s) = 20(s + 1)/(s²(s + 5))`, and the closed loop is stable. For which input is the steady-state error **finite and non-zero**?

- (A) a unit step
- (B) a unit ramp
- (C) a unit parabola `t²/2`
- (D) none of these

### Q2 · NAT
A unity negative-feedback loop has `G(s) = 50(s + 4)/(s(s + 2)(s + 10))` and is stable. The steady-state error for `r(t) = 5t` is ______ (round off to two decimal places).

### Q3 · NAT
A unity negative-feedback loop has `G(s) = 10(s + 1)/(s²(s + 5))` and is stable. The steady-state error for `r(t) = 2 + 4t + 3t²` is ______ (round off to two decimal places).

### Q4 · NAT
A unity negative-feedback loop has `G(s) = K/(s(s + 4))`. `K` is chosen so that the steady-state error for a **unit ramp** is `0.05`. The percentage overshoot of the unit-step response of this loop is ______ % (round off to one decimal place).

### Q5 · MSQ
For which of these unity negative-feedback loops does the error `e(t) = r(t) − c(t)` for a **unit step** settle to a constant value?

- (A) `G(s) = 5/(s + 1)`
- (B) `G(s) = 4/(s(s + 2))`
- (C) `G(s) = 6/(s(s + 1)(s + 2))`
- (D) `G(s) = 10/(s²(s + 5))`

---

## Part B: Non-unity feedback and disturbances

### Q6 · NAT
In a loop with `G(s) = 12/(s(s + 3))` the feedback element is a sensor with `H(s) = 0.25`. For a unit-step reference, the steady-state value of `e(t) = r(t) − c(t)` is ______ (round off to two decimal places).

### Q7 · MCQ
In a unity negative-feedback loop a constant (step) disturbance `d` is added **between** the controller `G₁(s)` and the plant `G₂(s)`, and `r = 0`. The steady-state output caused by `d` is **zero** only if an integrator is placed

- (A) in the plant `G₂`, after the point where `d` enters
- (B) in the controller `G₁`, before the point where `d` enters
- (C) anywhere in the forward path: its position does not matter
- (D) nowhere: no integrator can reduce the effect of a step disturbance to zero

### Q8 · NAT
In the loop above, `G₁(s) = 20` and `G₂(s) = 1/(s(s + 4))`, `r(t) = 0`, and the disturbance is a unit step. With `e(t) = r(t) − y(t)`, the steady-state error is ______ (round off to two decimal places).

### Q9 · MSQ
A loop has `G(s) = 10/(s(s + 2))` and `H(s) = 2`, and the reference is a unit step. Which statements are true?

- (A) The signal at the summing junction, `e₁ = r − Hc`, tends to zero
- (B) The output `c(t)` tends to `1`
- (C) `r − c` tends to `0.5`
- (D) `r − c` tends to zero, because the loop contains an integrator

---

## Part C: Stability and the Routh array

### Q10 · MCQ
A system has the transfer function `1/((s + 2)(s² + 9))`. Which statement is correct?

- (A) It is stable: every bounded input gives a bounded output
- (B) It is marginally stable: the impulse response is bounded, but the bounded input `sin 3t` gives an unbounded output
- (C) It is unstable, because poles on the imaginary axis always produce a growing impulse response
- (D) It is stable, because the pole at `−2` dominates

### Q11 · NAT
The characteristic polynomial of a closed loop is `s⁵ + 2s⁴ + 2s³ + 4s² + 11s + 10`. The number of roots in the **right half-plane** is ______.

### Q12 · NAT
A unity negative-feedback loop has `G(s) = K/(s(s + 3)(s + 6))`. At the value of `K` for which the loop is marginally stable, the closed loop oscillates at ______ rad/s (round off to two decimal places).

### Q13 · NAT
The closed-loop characteristic polynomial is `s⁴ + 6s³ + 13s² + 12s + K`. The largest value of `K` for which all roots are in the left half-plane is ______.

### Q14 · MSQ
Which statements about the Routh test are true?

- (A) If a power of `s` between the highest and the constant term is missing from the characteristic polynomial, at least one root lies in the closed right half-plane
- (B) If all coefficients of the characteristic polynomial are positive, all roots are in the left half-plane
- (C) A complete row of zeros in the array occurs only when some roots are symmetric about the origin
- (D) The number of sign changes in the first column equals the number of roots in the left half-plane

### Q15 · MCQ
The roots of `2s³ + 3s² + 4s + 6 = 0` are

- (A) all three in the left half-plane
- (B) one in the left half-plane and two on the imaginary axis
- (C) one in the left half-plane and two in the right half-plane
- (D) two in the left half-plane and one in the right half-plane

---

## Part D: Special cases, design and traps

### Q16 · NAT
The polynomial `s⁶ + 2s⁵ + 15s⁴ + 20s³ + 59s² + 18s + 45` has ______ roots on the imaginary axis.

### Q17 · MCQ
To decide with the Routh array whether **all** roots of `D(s)` lie to the **left of the line `Re s = −2`**, the test should be applied to

- (A) `D(z − 2)`
- (B) `D(z + 2)`
- (C) `D(2z)`
- (D) `D(z/2)`

### Q18 · MCQ
For `D(s) = s⁵ − 4s³ + s² − 5s + 1` the Routh array has a zero first element in the `s⁴` row and no zero row. The `ε` method reports (left, axis, right) = (3, 0, 2), but numerical root finding gives (1, 2, 2). The best explanation is

- (A) `ε` must be chosen negative, not positive
- (B) `D(s)` contains the factor `s² + 1`; the roots `±j` are on the axis, no zero row appears, and the `ε` perturbation files them in a half-plane
- (C) the table contains an arithmetic error
- (D) a polynomial with a missing power of `s` cannot be analysed by the Routh method

### Q19 · NAT
The closed-loop characteristic equation of a loop with a delay is `s² + s + K e^{−s} = 0`. The delay is replaced by the Padé form `e^{−s} ≈ (1 − s/2)/(1 + s/2)` and the Routh test is applied to the resulting polynomial. The largest `K` for which this approximate loop is stable is ______ (round off to one decimal place).

### Q20 · MSQ
A loop has `L(s) = K(s + 1)²/s³` with unity negative feedback and `K > 0`. Which statements are true?

- (A) The closed loop is stable if and only if `K > 1/2`
- (B) The closed loop is stable for every `K > 0`
- (C) The system is conditionally stable: lowering the gain of a stable loop can make it unstable
- (D) At `K = 1/2` the closed-loop poles include `±j`

---

## Score yourself

<details>
<summary><b>Answer key (open after you finish all 20)</b></summary>

| Q | Answer | Q | Answer |
|---|---|---|---|
| 1 | C | 11 | 2 (range 2 to 2) |
| 2 | 0.50 (range 0.50 to 0.50) | 12 | 4.24 (range 4.24 to 4.25) |
| 3 | 3.00 (range 3.00 to 3.00) | 13 | 22 (range 22 to 22) |
| 4 | 48.6 (range 48.5 to 48.7) | 14 | A, C |
| 5 | A, B | 15 | B |
| 6 | -3.00 (range -3.00 to -3.00) | 16 | 4 (range 4 to 4) |
| 7 | B | 17 | A |
| 8 | -0.05 (range -0.05 to -0.05) | 18 | B |
| 9 | A, C | 19 | 1.2 (range 1.2 to 1.2) |
| 10 | B | 20 | A, C, D |

**How to read your score**

| Score | What to do |
|---|---|
| 17–20 | You are ready for Day 17 (the root locus). |
| 13–16 | Re-read the "Review" section for each question you missed, then redo only those questions tomorrow. |
| 12 or less | Re-read §1–§9 of the Day 16 note, redo the worked examples with the solution covered, then retake this set after 24 hours. |

Keep a note of **why** each miss happened: the error formula applied to a loop that is not stable, `t²` taken as `t²/2`, the numerator constant read as `K_v`, the wrong error definition when `H ≠ 1`, the integrator placed after the disturbance, a missing power or a negative coefficient overlooked, positive coefficients mistaken for stability, the sign changes counted as left-half-plane roots, the auxiliary polynomial taken from the wrong row, or the axis shifted the wrong way.

</details>

## Solutions

<details>
<summary><b>Q1 · Which input leaves a finite, non-zero error on a type-2 loop</b></summary>

**Answer: C.**

`G` has two integrators, so it is **type 2**: the step and ramp errors are zero, and only the parabola leaves a finite error. `K_a = lim s²G = 20 · 1/5 = 4`, so `e_ss = 1/K_a = 0.25`. The closed loop `s³ + 5s² + 20s + 20` is stable (`IP = 100 > EP = 20`), so the formulas apply (measured: 0, 0 and 0.25). (B) mixes this loop up with a type-1 loop; (D) forgets that `K_a` is finite.

*Review:* §2.
</details>

<details>
<summary><b>Q2 · The ramp error of a type-1 loop with a zero</b></summary>

**Answer: 0.50.**

One integrator, so the ramp error is finite. `K_v = lim sG = 50 · 4/(2 · 10) = 10`, and for `r = 5t` the error is `5/K_v = 0.50`. The loop is stable (`s³ + 12s² + 70s + 200`, `IP = 840 > 200`). The slips: reading the numerator `50` as `K_v` (error `0.10`), or forgetting the amplitude `5` (also `0.10`).

*Review:* §2.
</details>

<details>
<summary><b>Q3 · A combined input on a type-2 loop</b></summary>

**Answer: 3.00.**

`G` is type 2 with `K_a = 10 · 1/5 = 2`. The constant and the ramp give zero error. The parabola `3t²` is `6 · (t²/2)`, so its error is `6/K_a = 3`. The loop `s³ + 5s² + 10s + 10` is stable. Using `3/K_a = 1.5` forgets that `t²/2`, not `t²`, is the unit parabola; answering "infinity" or "0" ignores the type.

*Review:* §2.
</details>

<details>
<summary><b>Q4 · From a ramp-error specification to the overshoot</b></summary>

**Answer: 48.6.**

`K_v = K/4` and the unit-ramp error is `1/K_v = 4/K = 0.05`, so `K = 80`. The closed loop `s² + 4s + 80` has `ω_n = √80` and `ζ = 4/(2√80) = 0.2236`, giving an overshoot `100e^{−πζ/√(1−ζ²)} = 48.64 %` (formula and measurement agree). Taking `K_v = K` gives `K = 20`, `ζ = 0.447` and `20.8 %`.

*Review:* §2 (Ex B), and Day 15.
</details>

<details>
<summary><b>Q5 · When the error formula may be used</b></summary>

**Answer: A, B.**

The error settles only if the closed loop is stable. (A) `s + 6`: stable, `e = 1/(1 + 5) = 1/6`. (B) `s² + 2s + 4`: stable, `e = 0`. (C) `s³ + 3s² + 2s + 6 = (s + 3)(s² + 2)` has poles at `±j√2`: the error oscillates for ever, although the type-1 formula says 0. (D) `s³ + 5s² + 10` has no `s` term, so it has a root in the right half-plane: the error grows.

*Review:* §1, §5.
</details>

<details>
<summary><b>Q6 · The error r − c with a sensor gain</b></summary>

**Answer: -3.00.**

The closed loop `s² + 3s + 3` is stable and `c(∞) = T(0) = 1/H(0) = 4` (the loop is type 1 around `GH`, so `b = Hc → r = 1`). Then `e = r − c = 1 − 4 =` **`−3`**. The junction error `r − Hc` is `0`, and the fair error `r/H(0) − c` is `0` as well; only the literal `r − c` asked for is non-zero. A positive 3 is a sign slip.

*Review:* §3.
</details>

<details>
<summary><b>Q7 · Where the integrator must sit to reject a disturbance</b></summary>

**Answer: B.**

With `r = 0`, `e(∞) = −G₂(0)/(1 + G₁(0)G₂(0))`. An integrator in `G₁` (ahead of the entry point) makes `G₁(0) = ∞` and the error `0`. An integrator only in `G₂` makes `G₂(0) = ∞` and leaves `e = −1/G₁(0)`: the disturbance is reduced but never removed (measured for all four placements: `−0.10`, `−0.05`, `0`, `0`). So (A) and (C) are false; (D) is false because the integrator in `G₁` does it.

*Review:* §4.
</details>

<details>
<summary><b>Q8 · The error caused by a step disturbance</b></summary>

**Answer: -0.05.**

`Y/D = G₂/(1 + G₁G₂) = 1/(s² + 4s + 20)` (stable), so `y(∞) = 1/20 = 0.05` and `e = r − y = `**`−0.05`**. With an integrator in `G₂` the shortcut is `e = −1/G₁(0) = −1/20`. The sign is negative because `r = 0`.

*Review:* §4.
</details>

<details>
<summary><b>Q9 · Three errors of one loop with H = 2</b></summary>

**Answer: A, C.**

The closed loop `s² + 2s + 20` is stable and `c(∞) = 1/H(0) = 0.5`. (A) is true: `Hc → 1 = r`, so `e₁ → 0` (type 1 around `GH`). (B) is false: `c → 0.5`. (C) is true: `r − c → 0.5`. (D) is false: the integrator forces the **junction** error to zero, not `r − c`, because the feedback gain is not 1.

*Review:* §3.
</details>

<details>
<summary><b>Q10 · Marginal stability against BIBO stability</b></summary>

**Answer: B.**

The poles are `−2` and `±j3`: a simple pair on the axis, the rest in the left half-plane, so the system is **marginally stable**. Its impulse response stays bounded and does not decay, but the bounded input `sin 3t` at the pole frequency drives the output to grow (measured), so it is **not** BIBO stable. (A) and (D) forget the axis pair; (C) is wrong for a **simple** pair: only repeated axis poles give a growing impulse response.

*Review:* §5.
</details>

<details>
<summary><b>Q11 · Right-half-plane roots with a zero in the first column</b></summary>

**Answer: 2.**

`s⁵: [1 2 11]`, `s⁴: [2 4 10]`, `s³: [0 6]`: a zero first element with the rest non-zero, so replace it by `ε`. Then `s²: [4 − 12/ε, 10]` (large and negative), `s¹ ≈ 6`, `s⁰ = 10`. The first column `1, 2, ε, (4 − 12/ε), 6, 10` has **two sign changes**: two roots in the right half-plane, three in the left (root finding agrees). Answering 3 reports the number of left-half-plane roots.

*Review:* §7.
</details>

<details>
<summary><b>Q12 · The oscillation frequency at the marginal gain</b></summary>

**Answer: 4.24.**

`s³ + 9s² + 18s + K` is stable for `K < 9 · 18 = 162`; at `K = 162` the polynomial is `(s + 9)(s² + 18)`, so the oscillation is at `ω = √18 = 4.243 rad/s` (for `K/(s(s + a)(s + b))`, `ω = √(ab)`). Reporting `K = 162` answers a different question; `√(a + b) = 3` or `18` come from mixing up the coefficients.

*Review:* §8.
</details>

<details>
<summary><b>Q13 · The largest gain of a quartic</b></summary>

**Answer: 22.**

Rows `[1 13 K]`, `[6 12]`, `[11 K]`, `[12 − 6K/11]`, `[K]`: the `s¹` entry is positive for `K < 22`, and the constant term for `K > 0`. At `K = 22` the `s¹` row is zero with `A(s) = 11s² + 22`, and `s⁴ + 6s³ + 13s² + 12s + 22 = (s² + 2)(s² + 6s + 11)`: a pair at `±j√2`, the rest in the left half-plane. Scanning `K` confirms stability up to 21.99.

*Review:* §8.
</details>

<details>
<summary><b>Q14 · Four statements about the Routh test</b></summary>

**Answer: A, C.**

(A) is true: if every root were in the open left half-plane all coefficients would be positive, so a missing power forces a root into the **closed** right half-plane. (B) is false: `s³ + s² + 2s + 8 = (s + 2)(s² − s + 4)` has all coefficients positive and two roots in the right half-plane. (C) is true: a zero row appears exactly when the even and odd parts share a factor, that is, when some roots are mirror images about the origin. (D) is false: the sign changes count the roots in the **right** half-plane (the polynomial of Q11 has two sign changes and three left-half-plane roots).

*Review:* §5, §6, §7.
</details>

<details>
<summary><b>Q15 · The cubic with IP = EP</b></summary>

**Answer: B.**

`IP = 3 · 4 = 12` and `EP = 2 · 6 = 12`: the borderline case of the cubic rule. `2s³ + 3s² + 4s + 6 = (2s + 3)(s² + 2)`: one root at `−3/2` and a pair at `±j√2`. `IP > EP` would give (A), `IP < EP` would give (C).

*Review:* §6.
</details>

<details>
<summary><b>Q16 · Axis roots from a row of zeros</b></summary>

**Answer: 4.**

Rows: `[1 15 59 45]`, `[2 20 18]`, `[5 50 45]`, then the `s³` row is **all zeros**. The auxiliary polynomial from the `s⁴` row is `5s⁴ + 50s² + 45 ∝ s⁴ + 10s² + 9`, of degree 4; replacing the zero row by `A′` and continuing gives the first column `1, 2, 5, 20, 25, 64, 45`: **no sign change**. So `4 − 2 · 0 = 4` roots are on the axis (`±j`, `±3j`); the other two are in the left half-plane. Indeed `(s² + 1)(s² + 9)(s² + 2s + 5)`. Answering 6 or 2 takes the wrong row or the degree of the wrong polynomial.

*Review:* §7.
</details>

<details>
<summary><b>Q17 · Which shift tests the poles to the left of a line</b></summary>

**Answer: A.**

Put `s = z − 2`. Then `Re s < −2` exactly when `Re z < 0`, so the polynomial in `z` must be Hurwitz: apply Routh to `D(z − 2)`. The shift `s = z + 2` in (B) tests `Re s < +2`; (C) and (D) only rescale the axis. Tested on 3,997 random polynomials, the test with `z − 2` agrees with the roots every time (the test with `z + 2` agrees on only 1,131).

*Review:* §9.
</details>

<details>
<summary><b>Q18 · Why the ε count is wrong</b></summary>

**Answer: B.**

`s⁵ − 4s³ + s² − 5s + 1 = (s² + 1)(s³ − 5s + 1)`: the pair `±j` is on the axis and the polynomial has **no** zero row, so the table cannot show it. The `ε` perturbation moves `±j` into a half-plane, and the table files it under the left half-plane: (3, 0, 2) instead of (1, 2, 2). (A) is not the issue: either sign of `ε` misfiles the pair. (C) The arithmetic is right. (D) A missing power is no obstacle in itself. The cure is to test for an `s² + ω²` factor, try the reversed polynomial (which needs no `ε` here), or find the roots.

*Review:* §7.
</details>

<details>
<summary><b>Q19 · A Padé approximation of a delay</b></summary>

**Answer: 1.2.**

`(s² + s)(1 + s/2) + K(1 − s/2) = s³/2 + 3s²/2 + (1 − K/2)s + K`. For a cubic the condition is `IP > EP`: `(3/2)(1 − K/2) > K/2`, i.e. `K < 6/5 = 1.2`. The **exact** threshold is `K = 1.135` and the first-order Taylor form `1 − s` gives `1.0`: the approximations err in opposite directions, and the Padé form wrongly declares `1.135 < K < 1.2` stable.

*Review:* §9.
</details>

<details>
<summary><b>Q20 · Conditional stability</b></summary>

**Answer: A, C, D.**

The characteristic polynomial is `s³ + Ks² + 2Ks + K`. The cubic rule needs `K · 2K > K`, i.e. `K > 1/2`: (A) is true and (B) is false (for `0 < K < 1/2` two poles are in the right half-plane). (C) is true: a stable loop (say `K = 1`) becomes unstable when the gain is lowered below `1/2`. (D) is true: at `K = 1/2` the polynomial is `(s + ½)(s² + 1)`, with poles `−1/2` and `±j`.

*Review:* §8.
</details>
