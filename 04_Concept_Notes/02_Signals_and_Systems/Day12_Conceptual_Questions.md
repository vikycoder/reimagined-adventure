# Day 12 — 20 Conceptual Questions (The z-Transform, Discrete-Time Systems and the DTFT)

**Companion to:** `Day12_Z_Transform_and_DTFT.md` (read §1–§9 first)
**Time:** 40 minutes, pencil and paper. A calculator helps for Q1, Q6, Q8, Q9, Q11, Q16, Q17 and Q19.
**Format:** GATE style. Each question tests **one idea**, and the wrong options are the mistakes students actually make.

| Type | How it works | Self-score |
|---|---|---|
| **MCQ** | exactly one correct option | 1 mark if right |
| **MSQ** | one or more correct options; **no partial credit** | 1 mark only if your set is exactly right |
| **NAT** | type a number, no options | 1 mark if right |

Every number in the solutions is re-checked by `tools/verify_day12.py` (transforms by direct summation at a complex `z`, the ROC statements by showing where the sum converges and where it explodes, the system claims by scipy's `lfilter` and by root finding, the DTFT and frequency-response claims on a frequency grid), and each answer was also derived by hand. `X(z)` is the **bilateral** z-transform unless a question gives an initial condition or says "unilateral", `u[n]` is the unit step, and `Ω` is in radians per sample.

## What is in the set

| # | Type | Concept | Level | Review in the Day 12 note |
|---|---|---|---|---|
| 1 | NAT | A transform evaluated at a point | Easy | §3 |
| 2 | MCQ | The ROC of a right-sided sequence, and when a DTFT exists | Medium | §2 |
| 3 | MSQ | Facts about the region of convergence | Medium | §2 |
| 4 | MCQ | A left-sided exponential that includes `n = 0` | Medium | §2, §3 |
| 5 | NAT | How many sequences share one `X(z)` | Hard | §2 |
| 6 | NAT | A sample of the two-sided sequence | Medium | §2, §5 |
| 7 | MCQ | An advance, and the ROC at infinity | Medium | §4 |
| 8 | NAT | A convolution through the transform | Medium | §4, §5 |
| 9 | NAT | The final-value theorem | Easy | §5 |
| 10 | MCQ | When the final-value theorem applies | Medium | §5 |
| 11 | NAT | A difference equation with an initial condition | Medium | §6 |
| 12 | MCQ | Outside the outermost pole is not enough for causality | Hard | §6 |
| 13 | NAT | The second-order stability boundary | Medium | §6 |
| 14 | MSQ | Stability: the standard cases and the trap | Hard | §3, §6 |
| 15 | MSQ | Facts about the DTFT | Medium | §7 |
| 16 | NAT | The generalised Parseval integral | Hard | §7 |
| 17 | NAT | A sampled sinusoid through a first-order system | Easy | §8 |
| 18 | MCQ | A zero on the unit circle blocks a frequency | Medium | §8 |
| 19 | NAT | Group delay of an all-pass section | Medium | §9 |
| 20 | MSQ | All-pass, symmetric FIR and periodicity | Hard | §8, §9 |

---

## Part A: The z-transform and its region of convergence

### Q1 · NAT
`x[n] = 3(0.5)ⁿu[n] + 2(−0.25)ⁿu[n]`. The value of its z-transform `X(z)` at `z = 2` is ______ (round off to two decimal places).

### Q2 · MCQ
A **right-sided** sequence `x[n]` has `X(z) = 1/((1 − 0.5z^{−1})(1 − 2z^{−1}))`. Which statement is true?

- (A) Its ROC is `|z| > 2`, and its DTFT does not exist (as an ordinary function), because `x[n]` grows
- (B) Its ROC is `0.5 < |z| < 2`, and its DTFT is `X(e^{jΩ})`
- (C) Its ROC is `|z| > 0.5`, the region outside the innermost pole
- (D) Its ROC is `|z| > 2`, and its DTFT is `X(e^{jΩ})`, because `X(z)` is a rational function

### Q3 · MSQ
Which statements about the **region of convergence** are true?

- (A) The ROC of a rational `X(z)` contains no poles
- (B) A finite-duration sequence has the whole `z`-plane as its ROC, except possibly `z = 0` and/or `z = ∞`
- (C) The ROC of a causal sequence can be a ring such as `0.5 < |z| < 2`
- (D) If the ROC contains the unit circle, then `Σ|x[n]|` is finite

### Q4 · MCQ
The sequence is `x[n] = (0.5)ⁿ u[−n]` (note `u[−n]`: it is 1 for every `n ≤ 0`, including `n = 0`). Its z-transform and ROC are

- (A) `1/(1 − 2z)`, `|z| < 0.5`
- (B) `1/(1 − 0.5z^{−1})`, `|z| > 0.5`
- (C) `z/(z − 0.5)`, `|z| < 0.5`
- (D) `1/(1 − 2z)`, `|z| > 0.5`

### Q5 · NAT
`X(z) = 1/(z²(z² − 0.25)(z − 1.5)(z² − 4))`. The number of different sequences (each with its own ROC) that have this z-transform is ______.

---

## Part B: Properties, inversion and the value theorems

### Q6 · NAT
`X(z) = 1/((1 − 0.5z^{−1})(1 − 2z^{−1}))`, with ROC `0.5 < |z| < 2`. The value of `x[−1]` is ______ (round off to two decimal places).

### Q7 · MCQ
`x[n] = (0.5)ⁿu[n]`, and `y[n] = x[n + 2]`. Which statement is true?

- (A) `Y(z) = z³/(z − 0.5)`, with ROC `|z| > 0.5` **excluding** `z = ∞`, so `y[n]` is not causal
- (B) `Y(z) = 1/(z(z − 0.5))`, with ROC `|z| > 0.5`
- (C) `Y(z) = z³/(z − 0.5)`, with ROC `|z| > 0.5` including `z = ∞`, so `y[n]` is causal
- (D) `Y(z) = z³/(z − 0.5)`, with ROC `|z| < 0.5`

### Q8 · NAT
`x[n] = (0.5)ⁿu[n]` and `h[n] = (0.2)ⁿu[n]`, and `y = x ∗ h`. The value of `y[2]` is ______ (round off to two decimal places).

### Q9 · NAT
A causal sequence has `X(z) = 5z²/((z − 1)(z − 0.2)(z + 0.3))`. Its final value `x[∞]` is ______ (round off to two decimal places).

### Q10 · MCQ
For which of these **causal** `X(z)` does the formula `lim_{z→1}(z − 1)X(z)` give the correct final value `x[∞]`?

- (A) `z/(z − 2)`
- (B) `z/(z + 1)`
- (C) `z/((z − 1)(z − 0.5))`
- (D) `z/(z − 1)²`

---

## Part C: Systems, causality and stability

### Q11 · NAT
`y[n] = 0.6y[n − 1] + x[n]` for `n ≥ 0`, with `x[n] = u[n]` and the initial condition `y[−1] = 2`. The value of `y[5]` is ______ (round off to two decimal places).

### Q12 · MCQ
`H(z) = z³/((z − 0.5)(z + 0.4))`, with ROC `|z| > 0.5`. Which statement is true?

- (A) Causal and stable, because the ROC lies outside the outermost pole
- (B) Stable but not causal
- (C) Causal but not stable
- (D) Neither causal nor stable

### Q13 · NAT
The causal system `y[n] = a·y[n − 1] − 0.5y[n − 2] + x[n]` is BIBO stable for every `a` in a range `−a_max < a < a_max`. The value of `a_max` is ______.

### Q14 · MSQ
Which statements about stability are true?

- (A) A causal system whose only poles are a simple pole at `z = 0.9` and a third-order pole at `z = 0` is BIBO stable
- (B) A causal system with a **simple** pole at `z = 1` is BIBO stable, but one with a double pole at `z = 1` is not
- (C) A system with poles at `z = 0.5` and `z = 2` can be BIBO stable, if it is not causal
- (D) A causal system with all its poles inside the unit circle and a zero at `z = 3` is BIBO stable

---

## Part D: The DTFT and the frequency response

### Q15 · MSQ
Which statements about the DTFT are true?

- (A) For a real sequence, `|X(e^{jΩ})|` is even in `Ω` and `∠X(e^{jΩ})` is odd
- (B) For a real and **odd** sequence, `X(e^{jΩ})` is purely imaginary
- (C) Multiplying a sequence by `(−1)ⁿ` shifts its spectrum by `π/2`
- (D) The DTFT of `x[n] = 2ⁿu[n]` is `1/(1 − 2e^{−jΩ})`

### Q16 · NAT
`x[n] = (0.5)ⁿu[n]` and `y[n] = (0.6)ⁿu[n]`, with DTFTs `X(e^{jΩ})` and `Y(e^{jΩ})`. The value of `(1/2π)∫_{−π}^{π} X(e^{jΩ}) Y(e^{−jΩ}) dΩ` is ______ (round off to two decimal places).

### Q17 · NAT
A causal system `y[n] = 0.6y[n − 1] + x[n]` has been driven for a long time (the transient has died out) by `x[n] = 3cos(πn/2)`. The amplitude of its steady-state output is ______ (round off to two decimal places).

### Q18 · MCQ
The FIR filter `y[n] = x[n] − √2·x[n − 1] + x[n − 2]` gives zero output (once both delayed taps see the input) for which input?

- (A) `cos(πn/4)`
- (B) `cos(πn/2)`
- (C) `(−1)ⁿ`
- (D) the constant `1`

### Q19 · NAT
`H(z) = (z^{−1} − 0.2)/(1 − 0.2z^{−1})`. Its group delay at `Ω = π`, in samples, is ______ (round off to two decimal places).

### Q20 · MSQ
Which statements are true?

- (A) The zero of a real first-order all-pass section `(z^{−1} − a)/(1 − az^{−1})`, `|a| < 1`, is the reciprocal of its pole
- (B) The group delay of such a stable all-pass section can be negative at some frequencies
- (C) An even-length FIR filter with symmetric coefficients has a zero at `z = −1`, so it cannot be a high-pass filter
- (D) `cos(0.4πn)` is periodic, with fundamental period 5

---

## Score yourself

<details>
<summary><b>Answer key (open after you finish all 20)</b></summary>

| Q | Answer | Q | Answer |
|---|---|---|---|
| 1 | 5.78 (range 5.77 to 5.79) | 11 | 2.48 (range 2.47 to 2.49) |
| 2 | A | 12 | B |
| 3 | A, B, D | 13 | 1.5 (range 1.5 to 1.5) |
| 4 | A | 14 | A, C, D |
| 5 | 4 (range 4 to 4) | 15 | A, B |
| 6 | −0.67 (range −0.68 to −0.66) | 16 | 1.43 (range 1.42 to 1.44) |
| 7 | A | 17 | 2.57 (range 2.56 to 2.58) |
| 8 | 0.39 (range 0.38 to 0.40) | 18 | A |
| 9 | 4.81 (range 4.80 to 4.82) | 19 | 0.67 (range 0.66 to 0.68) |
| 10 | C | 20 | A, C, D |

**How to read your score**

| Score | What to do |
|---|---|
| 17–20 | You are ready for Day 13 (the DFT and filter design). |
| 13–16 | Re-read the "Review" section for each question you missed, then redo only those questions tomorrow. |
| 12 or less | Re-read §1–§9 of the Day 12 note, redo the worked examples with the solution covered, then retake this set after 24 hours. |

Keep a note of **why** each miss happened: a missing ROC (which side, and whether the unit circle is inside), causality read from the poles alone (the point at infinity), the conditions of the final-value theorem, the direction of a shift or the order of a shift and a multiplication by `n`, or the reciprocal-zero rule of the all-pass section. Those are five different fixes.

</details>

## Solutions

<details>
<summary><b>Q1 · A transform evaluated at a point</b></summary>

**Answer: 5.78.**

`Z{aⁿu[n]} = z/(z − a)` for `|z| > |a|`, so `X(z) = 3z/(z − 0.5) + 2z/(z + 0.25)`, with ROC `|z| > 0.5` (the intersection of `|z| > 0.5` and `|z| > 0.25`). The point `z = 2` is inside it, so `X(2) = 3·2/1.5 + 2·2/2.25 = 4 + 1.778 =` **5.78**. (Summing `Σ[3(0.5)ⁿ + 2(−0.25)ⁿ]2^{−n}` directly gives the same number.)

*Review:* §3.
</details>

<details>
<summary><b>Q2 · The ROC of a right-sided sequence, and when a DTFT exists</b></summary>

**Answer: A.**

A right-sided sequence has its ROC **outside the outermost pole**: the poles are `0.5` and `2`, so the ROC is `|z| > 2`. The unit circle is **not** in it, so the DTFT cannot be obtained by setting `z = e^{jΩ}`. Indeed `x[n] = (−(1/3)(0.5)ⁿ + (4/3)2ⁿ)u[n]` grows like `2ⁿ`, and `Σ|x[n]|` diverges. (B) is the ROC of the **two-sided** sequence with this algebra (it does have a DTFT, but it is not right-sided: it has `x[−1] = −2/3`). (C) names a region that contains the pole at `2`, which no ROC can do: it is the region outside the *innermost* pole. (D) is the mistake "rational, so the substitution works": it works only if the unit circle is in the ROC.

*Review:* §2.
</details>

<details>
<summary><b>Q3 · Facts about the region of convergence</b></summary>

**Answer: A, B, D.**

**(A) True:** `X(z)` is infinite at a pole, so the sum cannot converge there. **(B) True:** `δ[n − 2] ↔ z^{−2}` is defined for every `z ≠ 0`, and `δ[n + 2] ↔ z²` for every finite `z`; a sequence with samples on both sides of the origin excludes both `0` and `∞`. **(C) False:** the ROC of a causal sequence is the **exterior** of a circle and contains `z = ∞` (only negative powers of `z` occur). A ring `0.5 < |z| < 2` belongs to a two-sided sequence: for the causal sequence with poles `0.5` and `2` the sum diverges inside that ring. **(D) True:** the z-transform converges **absolutely** on its ROC, so at `|z| = 1` it gives `Σ|x[n]| < ∞`.

*Review:* §2.
</details>

<details>
<summary><b>Q4 · A left-sided exponential that includes n = 0</b></summary>

**Answer: A.**

`x[n] = 0.5ⁿ` for `n ≤ 0`. With `m = −n`: `X(z) = Σ_{m≥0} 0.5^{−m}z^{m} = Σ(2z)^m = 1/(1 − 2z)`, which converges for `|2z| < 1`, that is `|z| < 0.5`. (C) is the transform of `−0.5ⁿu[−n − 1]`, which lives on `n ≤ −1` and has the opposite sign; our sequence is `δ[n] + 0.5ⁿu[−n − 1]`, so `X = 1 − z/(z − 0.5) = 1/(1 − 2z)`. (B) is the right-sided twin; (D) has the right algebra and the wrong region (the sum diverges for `|z| > 0.5`). Checked by summing at `z = 0.3e^{j0.5}`.

*Review:* §2, §3.
</details>

<details>
<summary><b>Q5 · How many sequences share one X(z)</b></summary>

**Answer: 4.**

The poles are `z = 0` (double), `±0.5`, `1.5` and `±2`. The **boundaries** of the ROCs are the magnitudes of the non-zero poles: `0.5` (two poles share it), `1.5` and `2` (two poles share it): **three** distinct magnitudes, so **3 + 1 = 4** ROCs: `0 < |z| < 0.5`, `0.5 < |z| < 1.5`, `1.5 < |z| < 2` and `|z| > 2`. That is four different sequences (one left-sided, two two-sided and one right-sided). The usual mistakes are counting poles (6 distinct poles would suggest 7 regions) or treating `+0.5` and `−0.5` as two boundaries; and a pole at the origin is not a boundary between two rings.

*Review:* §2.
</details>

<details>
<summary><b>Q6 · A sample of the two-sided sequence</b></summary>

**Answer: −0.67.**

`X = A/(1 − 0.5z^{−1}) + B/(1 − 2z^{−1})` with `A = 1/(1 − 2/0.5) = −1/3` and `B = 1/(1 − 0.5/2) = 4/3`. In the ring `0.5 < |z| < 2` the pole at `0.5` is **inside** the inner edge, so its term is right-sided, `A(0.5)ⁿu[n]`; the pole at `2` is **outside** the ROC, so its term is left-sided, `−B·2ⁿu[−n − 1]`. At `n = −1` only the left-sided term is present: `x[−1] = −B·2^{−1} = −(4/3)/2 = −2/3 =` **−0.67**. Forgetting the minus sign of the left-sided pair gives `+0.67`.

*Review:* §2, §5.
</details>

<details>
<summary><b>Q7 · An advance, and the ROC at infinity</b></summary>

**Answer: A.**

An advance by 2 multiplies by `z²`: `Y(z) = z²·z/(z − 0.5) = z³/(z − 0.5)`. The sequence is `y[n] = 0.5^{n+2}u[n + 2]`, which starts at `n = −2` (`y[−2] = 1`): **not causal**, so `z = ∞` is **not** in the ROC (the function `z³/(z − 0.5)` is unbounded as `z → ∞`), although the region is still `|z| > 0.5`. (B) is a *delay*; (C) claims that infinity is in the ROC, the classic slip; (D) has the wrong region. Checked by summing from `n = −2`.

*Review:* §4.
</details>

<details>
<summary><b>Q8 · A convolution through the transform</b></summary>

**Answer: 0.39.**

`Y(z) = X(z)H(z) = z²/((z − 0.5)(z − 0.2))`, whose inverse is `y[n] = (0.5^{n+1} − 0.2^{n+1})/(0.5 − 0.2)` for `n ≥ 0`. So `y[2] = (0.125 − 0.008)/0.3 =` **0.39**. Directly: `y[2] = Σ_{k=0}^{2} 0.5^k·0.2^{2−k} = 0.04 + 0.10 + 0.25 = 0.39` ✓.

*Review:* §4, §5.
</details>

<details>
<summary><b>Q9 · The final-value theorem</b></summary>

**Answer: 4.81.**

The poles are `1` (simple), `0.2` and `−0.3`: the last two are inside the unit circle, so the theorem applies. `x[∞] = lim_{z→1}(z − 1)X(z) = 5z²/((z − 0.2)(z + 0.3))|_{z=1} = 5/(0.8 × 1.3) = 5/1.04 =` **4.81**. (The simulated sequence settles at `4.8077`; its first sample is `x[0] = 0`, because the degree of the numerator is one less than that of the denominator.)

*Review:* §5.
</details>

<details>
<summary><b>Q10 · When the final-value theorem applies</b></summary>

**Answer: C.**

The theorem needs every pole of `(z − 1)X(z)` **strictly inside** the unit circle. (A) `z/(z − 2)` is `2ⁿu[n]`, which grows, yet the formula returns `0`. (B) `z/(z + 1)` is `(−1)ⁿu[n]`, which never settles, yet the formula returns `0`. **(C)** `z/((z − 1)(z − 0.5))` is `2(1 − 0.5ⁿ)u[n]`: the only pole on the circle is the simple one at `z = 1`, and `lim z/(z − 0.5) = 2` is the true limit. (D) `z/(z − 1)²` is `n u[n]`, unbounded: `(z − 1)X = z/(z − 1)` still has a pole at `1`, and the limit is infinite.

*Review:* §5.
</details>

<details>
<summary><b>Q11 · A difference equation with an initial condition</b></summary>

**Answer: 2.48.**

The recursion gives `y[0] = 0.6·2 + 1 = 2.2`. The unilateral transform gives `Y(z)(1 − 0.6z^{−1}) = 0.6y[−1] + z/(z − 1) = 1.2 + z/(z − 1)`, and the result is `y[n] = 2.5 − 0.3(0.6)ⁿ` for `n ≥ 0` (the forced part settles at `1/(1 − 0.6) = 2.5`, and the constant follows from `y[0] = 2.2`). So `y[5] = 2.5 − 0.3 × 0.07776 = 2.4767 ≈` **2.48**. The same result is the sum of the zero-input part `2(0.6)^{n+1}` (the initial state dying away) and the zero-state part `2.5(1 − 0.6^{n+1})` (the step response). Forgetting `y[−1]` gives `y[5] = 2.5(1 − 0.6⁶) = 2.38`.

*Review:* §6.
</details>

<details>
<summary><b>Q12 · Outside the outermost pole is not enough for causality</b></summary>

**Answer: B.**

`H(z) = z·[z²/((z − 0.5)(z + 0.4))]`: the bracket is a causal system `g[n]` with `g[0] = 1`, and the factor `z` is an **advance**, so `h[n] = g[n + 1]` and `h[−1] = 1 ≠ 0`: the system is **not causal**. The ROC `|z| > 0.5` lies outside the outermost pole, but it does not contain `z = ∞` (the numerator has degree 3 against 2 in the denominator). Both poles (`0.5` and `−0.4`) are inside the unit circle, and `Σ|h[n]|` is finite, so it is **stable**. (A) is the classic error of reading causality from the poles only; (C) and (D) would need a pole outside the unit circle.

*Review:* §6.
</details>

<details>
<summary><b>Q13 · The second-order stability boundary</b></summary>

**Answer: 1.5.**

`H(z) = z²/(z² − az + 0.5)`, so in `z² + a₁z + a₂` the coefficients are `a₁ = −a` and `a₂ = 0.5`. The stability triangle requires `|a₂| < 1` (true) and `|a₁| < 1 + a₂ = 1.5`, that is `|a| < 1.5`: **`a_max = 1.5`**. At `a = 1.5` the polynomial is `(z − 1)(z − 0.5)`, with a root **on** the circle at `z = +1` (`a₁ = −1.5` lies on the left edge of the triangle, where a root sits at `+1`); beyond it the larger root leaves the circle. For `|a| < √2` the roots are complex, with `|z| = √0.5 = 0.707`.

*Review:* §6.
</details>

<details>
<summary><b>Q14 · Stability: the standard cases and the trap</b></summary>

**Answer: A, C, D.**

**(A) True:** `H = 1/(z³(z − 0.9)) = z^{−4}/(1 − 0.9z^{−1})`, `h[n] = 0.9^{n−4}u[n − 4]`, with `Σ|h| = 10`. Poles at the origin are delays. **(B) False:** a simple pole at `1` is `h[n] = u[n]`, which is not absolutely summable; the bounded input `u[n]` produces `y[n] = n + 1`, unbounded. **(C) True:** with the ROC `0.5 < |z| < 2` the unit circle is inside, the sequence is two-sided and absolutely summable (`Σ|h| = 2` for the example of §2). **(D) True:** zeros never affect BIBO stability: `H = (z − 3)/(z − 0.5)` has `h[n] = 0.5ⁿu[n] − 3·0.5^{n−1}u[n − 1]` with `Σ|h| = 6`.

*Review:* §3, §6.
</details>

<details>
<summary><b>Q15 · Facts about the DTFT</b></summary>

**Answer: A, B.**

**(A) True:** real `x` gives `X(−Ω) = X*(Ω)`. **(B) True:** a real odd sequence gives `X` purely imaginary (and odd); a real even one gives `X` real and even. **(C) False:** `(−1)ⁿ = e^{jπn}`, so the spectrum shifts by **`π`**, and low and high frequencies swap. **(D) False:** `2ⁿu[n]` has **no** DTFT (its ROC is `|z| > 2`, the unit circle is outside, and `Σ2ⁿe^{−jΩn}` diverges); `1/(1 − 2e^{−jΩ})` is only the algebra of `z/(z − 2)` at `z = e^{jΩ}`, which does not represent the sum.

*Review:* §7.
</details>

<details>
<summary><b>Q16 · The generalised Parseval integral</b></summary>

**Answer: 1.43.**

By the generalised Parseval relation, `(1/2π)∫_{2π}X(e^{jΩ})Y(e^{−jΩ})dΩ = Σ_n x[n]y[n]` (the product with `e^{+jΩm}` from `Y(e^{−jΩ})` integrates to zero unless `m = n`). Here `Σ_{n≥0}(0.5 × 0.6)ⁿ = 1/(1 − 0.3) = 1.4286 ≈` **1.43**. A numerical integration of the two summed DTFTs gives the same value. The sign of the argument matters: with `Y(e^{+jΩ})` the integral would be `Σ x[n]y[−n] = x[0]y[0] = 1`.

*Review:* §7.
</details>

<details>
<summary><b>Q17 · A sampled sinusoid through a first-order system</b></summary>

**Answer: 2.57.**

`H(e^{jΩ}) = 1/(1 − 0.6e^{−jΩ})`. At `Ω = π/2`, `e^{−jΩ} = −j`, so `H = 1/(1 + 0.6j)`: `|H| = 1/√1.36 = 0.8575` and `∠H = −arctan 0.6 = −30.96°`. The steady-state output is `3(0.8575)cos(πn/2 − 30.96°)`: amplitude **2.57** (a simulation, projected on `e^{jπn/2}` over 20 whole periods, gives `2.5725` and `−30.96°`). The DC gain `1/(1 − 0.6) = 2.5` would be the wrong frequency (it gives `7.5`), and the amplitude is not `3`.

*Review:* §8.
</details>

<details>
<summary><b>Q18 · A zero on the unit circle blocks a frequency</b></summary>

**Answer: A.**

`H(z) = 1 − √2 z^{−1} + z^{−2} = (z² − √2 z + 1)/z²`, whose zeros are `z = (√2 ± j√2)/2 = e^{±jπ/4}`: **on the unit circle**, so `|H(e^{jπ/4})| = 0` exactly and `cos(πn/4)` is annihilated. Directly: `cos(Ω₀n) − √2 cos(Ω₀(n − 1)) + cos(Ω₀(n − 2)) = (2cos Ω₀ − √2)cos(Ω₀(n − 1))`, zero for `Ω₀ = π/4`. The other inputs are not blocked: `|H| = √2` at `π/2`, `2 + √2` at `π` (the input `(−1)ⁿ`) and `2 − √2 = 0.586` at `Ω = 0` (the constant).

*Review:* §8.
</details>

<details>
<summary><b>Q19 · Group delay of an all-pass section</b></summary>

**Answer: 0.67.**

For `(z^{−1} − a)/(1 − az^{−1})` the group delay is `τ(Ω) = (1 − a²)/(1 + a² − 2a cos Ω)`. With `a = 0.2` at `Ω = π`: `0.96/1.44 = (1 − a)/(1 + a) = 0.8/1.2 = 2/3 ≈` **0.67** sample. (At `Ω = 0` it is `(1 + a)/(1 − a) = 1.5`, and the mean over a full period is exactly `1` sample.) A numerical derivative of the unwrapped phase gives the same value.

*Review:* §9.
</details>

<details>
<summary><b>Q20 · All-pass, symmetric FIR and periodicity</b></summary>

**Answer: A, C, D.**

**(A) True:** the pole is at `z = a` and the numerator `z^{−1} − a` vanishes at `z = 1/a`: reciprocals, with `|H| = 1`. **(B) False:** `τ(Ω) = (1 − a²)/(1 + a² − 2a cos Ω) ≥ (1 − |a|)/(1 + |a|) > 0` for `|a| < 1`: a stable all-pass section never has a negative group delay (the mean over a period is 1). **(C) True:** for even length `N` the samples `h[n]` and `h[N − 1 − n]` have opposite parity of `n`, so `H(−1) = Σh[n](−1)ⁿ = 0` (checked on 50 random filters): zero gain at `Ω = π`, which a high-pass cannot have. **(D) True:** `Ω/2π = 0.2 = 1/5`, in lowest terms, so the fundamental period is 5 (the sequence repeats at `k = 5, 10, …`, never for `k = 1, …, 4`).

*Review:* §8, §9.
</details>
