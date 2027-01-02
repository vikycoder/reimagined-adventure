# Day 11 — 20 Conceptual Questions (The Laplace Transform, Poles and Zeros, and the Frequency Response)

**Companion to:** `Day11_Laplace_Transform.md` (read §1–§8 first)
**Time:** 40 minutes, pencil and paper. A calculator helps for Q1, Q6, Q11, Q14, Q16 and Q19.
**Format:** GATE style. Each question tests **one idea**, and the wrong options are the mistakes students actually make.

| Type | How it works | Self-score |
|---|---|---|
| **MCQ** | exactly one correct option | 1 mark if right |
| **MSQ** | one or more correct options; **no partial credit** | 1 mark only if your set is exactly right |
| **NAT** | type a number, no options | 1 mark if right |

Every number in the solutions is re-checked by `tools/verify_day11.py` (transforms by numerical integration, the ROC statements by showing where the integral converges and where it does not, the system and frequency-response claims by an ODE solver and an FFT filter), and each answer was also derived by hand. `L{·}` is the **unilateral** transform unless the question says "region of convergence" or "bilateral", and `u(t)` is the unit step.

## What is in the set

| # | Type | Concept | Level | Review in the Day 11 note |
|---|---|---|---|---|
| 1 | NAT | A transform evaluated at a point | Easy | §3 |
| 2 | MCQ | The ROC of a right-sided signal, and when a Fourier transform exists | Medium | §2 |
| 3 | MSQ | Facts about the region of convergence | Medium | §2 |
| 4 | MCQ | A left-sided exponential | Medium | §2, §3 |
| 5 | NAT | How many signals share one `X(s)` | Hard | §2 |
| 6 | NAT | A derivative and its initial condition | Easy | §4, §6 |
| 7 | MCQ | The transform of `t e^{−2t}u(t)` | Easy | §3, §4 |
| 8 | NAT | The initial-value theorem | Easy | §5 |
| 9 | NAT | The final-value theorem | Easy | §5 |
| 10 | MCQ | When the final-value theorem applies | Medium | §5 |
| 11 | NAT | A convolution through the transform | Medium | §4, §5 |
| 12 | MSQ | Which properties are stated correctly | Medium | §4 |
| 13 | MCQ | The ROC decides causality and stability | Medium | §7 |
| 14 | NAT | The impulse response from `H(s)` | Medium | §5, §6 |
| 15 | MSQ | Stability: the standard cases and the trap | Hard | §7 |
| 16 | NAT | A sinusoid through a first-order system | Easy | §8 |
| 17 | MCQ | A notch filter | Hard | §7, §8 |
| 18 | NAT | Group delay of an all-pass system | Medium | §8 |
| 19 | NAT | The undershoot of a right-half-plane zero | Hard | §7, §10 |
| 20 | MSQ | Properties of a first-order all-pass system | Hard | §7, §8 |

---

## Part A: The transform and its region of convergence

### Q1 · NAT
`x(t) = 3e^{−t}u(t) + 2e^{−4t}u(t)`. The value of its Laplace transform `X(s)` at `s = 1` is ______.

### Q2 · MCQ
A **right-sided** signal `x(t)` has `X(s) = 1/((s + 1)(s − 2)(s + 3))`. Which statement is true?

- (A) Its Fourier transform is `X(jω)`, because `X(s)` is a rational function
- (B) Its ROC is `Re s > 2`, and it has no Fourier transform (as an ordinary function), because `x(t)` grows
- (C) Its ROC is `−1 < Re s < 2`, and its Fourier transform is `X(jω)`
- (D) Its ROC is `Re s > −3`, the region to the right of the leftmost pole

### Q3 · MSQ
Which statements about the **region of convergence** are true?

- (A) The ROC of a rational `X(s)` contains no poles
- (B) A finite-duration, absolutely integrable signal has the whole `s`-plane as its ROC
- (C) A right-sided signal, when its transform exists, has an ROC that is a right half-plane
- (D) The ROC of a two-sided signal, when it exists, is a right half-plane

### Q4 · MCQ
The (bilateral) Laplace transform of `x(t) = −e^{−2t}u(−t)` is:

- (A) `1/(s + 2)`, with `Re s < −2`
- (B) `1/(s + 2)`, with `Re s > −2`
- (C) `−1/(s + 2)`, with `Re s < −2`
- (D) `1/(s − 2)`, with `Re s < 2`

### Q5 · NAT
How many **different** signals `x(t)` have the bilateral transform `X(s) = 1/((s + 1)(s + 2)(s² + 2s + 5))`, each with its own region of convergence? ______

---

## Part B: Properties, inversion and the value theorems

### Q6 · NAT
A system obeys `y′(t) + 2y(t) = 0` for `t ≥ 0`, with `y(0⁻) = 3`. The value of `y(1)` is ______ (round off to two decimal places).

### Q7 · MCQ
The Laplace transform of `t e^{−2t}u(t)` is:

- (A) `1/(s + 2)²`
- (B) `1/(s − 2)²`
- (C) `1/(s + 2)`
- (D) `2/(s + 2)³`

### Q8 · NAT
A causal signal has `X(s) = (4s + 3)/(s(s + 2))`. Its initial value `x(0⁺)` is ______.

### Q9 · NAT
A causal signal has `X(s) = (s + 3)/(s(s + 1)(s + 2))`. Its final value `x(∞)` is ______.

### Q10 · MCQ
For which causal signal can the final-value theorem be used to find a **finite** `x(∞)`?

- (A) `X(s) = 1/(s² + 1)`
- (B) `X(s) = 1/(s − 1)`
- (C) `X(s) = 1/(s(s + 2))`
- (D) `X(s) = 1/s²`

### Q11 · NAT
`x(t) = e^{−t}u(t) ∗ e^{−2t}u(t)`. The value of `x(1)` is ______ (round off to two decimal places).

### Q12 · MSQ
`x(t) ↔ X(s)` (unilateral). Which statements are true?

- (A) `x(t − 2)u(t − 2) ↔ e^{−2s}X(s)`
- (B) `e^{−3t}x(t) ↔ X(s + 3)`
- (C) `x′(t) ↔ sX(s) − x(0⁻)`
- (D) `t·x(t) ↔ dX/ds`

---

## Part C: Systems, poles and stability

### Q13 · MCQ
An LTI system has `H(s) = 1/((s + 1)(s − 2))`, with region of convergence `−1 < Re s < 2`. The system is:

- (A) causal and stable
- (B) causal and unstable
- (C) non-causal and stable
- (D) non-causal and unstable

### Q14 · NAT
A causal LTI system has `H(s) = (s + 4)/((s + 2)(s + 3))`. Its impulse response at `t = 0.5 s` is ______ (round off to two decimal places).

### Q15 · MSQ
Which statements are true?

- (A) A causal system with `H(s) = 1/((s + 1)(s + 3))` is BIBO stable
- (B) The integrator `H(s) = 1/s` is not BIBO stable
- (C) A causal system with `H(s) = 1/(s² + 4)` is not BIBO stable
- (D) Every stable LTI system has all its poles in the open left half-plane

---

## Part D: Frequency response and delay

### Q16 · NAT
`H(s) = 20/(s + 5)` and the input is `x(t) = 2cos 5t`. The amplitude of the steady-state output is ______ (round off to two decimal places).

### Q17 · MCQ
`H(s) = (s² + 9)/(s² + 3s + 9)` and the input is `x(t) = cos 2t + cos 3t`. The steady-state output is:

- (A) `0.64 cos(2t − 50.2°)`
- (B) `cos 2t + cos 3t`
- (C) `0.64 cos(2t − 50.2°) + cos 3t`
- (D) `0.64 cos(2t + 50.2°)`

### Q18 · NAT
The group delay of `H(s) = (2 − s)/(2 + s)` at `ω = 2 rad/s` is ______ s.

### Q19 · NAT
The unit-step response of the system `G(s) = (3 − s)/((s + 1)(s + 3))` first goes **negative** before settling. Its minimum value is ______ (round off to two decimal places).

### Q20 · MSQ
`H(s) = (a − s)/(a + s)` with `a > 0`. Which statements are true?

- (A) `|H(jω)| = 1` for every `ω`
- (B) The group delay is `2a/(a² + ω²)`, which is positive at every frequency
- (C) The system is minimum-phase
- (D) At `ω = a` the phase delay equals the group delay

---

## Score yourself

<details>
<summary><b>Answer key (open after you finish all 20)</b></summary>

| Q | Answer | Q | Answer |
|---|---|---|---|
| 1 | 1.9 (range 1.9 to 1.9) | 11 | 0.23 (range 0.22 to 0.24) |
| 2 | B | 12 | A, B, C |
| 3 | A, B, C | 13 | C |
| 4 | A | 14 | 0.51 (range 0.50 to 0.52) |
| 5 | 3 (range 3 to 3) | 15 | A, B, C |
| 6 | 0.41 (range 0.40 to 0.42) | 16 | 5.66 (range 5.65 to 5.67) |
| 7 | A | 17 | A |
| 8 | 4 (range 4 to 4) | 18 | 0.5 (range 0.5 to 0.5) |
| 9 | 1.5 (range 1.5 to 1.5) | 19 | −0.09 (range −0.10 to −0.08) |
| 10 | C | 20 | A, B |

**How to read your score**

| Score | What to do |
|---|---|
| 17–20 | You are ready for Day 12 (the z-transform and the DTFT). |
| 13–16 | Re-read the "Review" section for each question you missed, then redo only those questions tomorrow. |
| 12 or less | Re-read §1–§8 of the Day 11 note, redo the worked examples with the solution covered, then retake this set after 24 hours. |

Keep a note of **why** each miss happened: a missing ROC (which side, and whether the `jω` axis is inside), the `0⁻` versus `0⁺` rule or the conditions of the value theorems, the sign of the multiplication-by-`t` rule, poles read without the ROC when judging stability, or phase delay confused with group delay. Those are five different fixes.

</details>

## Solutions

<details>
<summary><b>Q1 · A transform evaluated at a point</b></summary>

**Answer: 1.9.**

`L{e^{−at}u(t)} = 1/(s + a)`, so `X(s) = 3/(s + 1) + 2/(s + 4)`, with region of convergence `Re s > −1`. The point `s = 1` is inside it, so `X(1) = 3/2 + 2/5 = 1.5 + 0.4 =` **1.9**. (A numerical integration of `∫(3e^{−t} + 2e^{−4t})e^{−t}dt` gives the same value.)

*Review:* §3.
</details>

<details>
<summary><b>Q2 · The ROC of a right-sided signal, and when a Fourier transform exists</b></summary>

**Answer: B.**

A right-sided signal has its ROC to the **right of the rightmost pole**: the poles are `−3`, `−1` and `2`, so the ROC is `Re s > 2`. The `jω` axis is **not** in it, so `X(jω)` cannot be obtained by setting `s = jω`. Indeed, the partial fractions `−(1/6)/(s + 1) + (1/15)/(s − 2) + (1/10)/(s + 3)` give `x(t) = (−e^{−t}/6 + e^{2t}/15 + e^{−3t}/10)u(t)`, which grows like `e^{2t}/15` (about `3.2 × 10⁷` at `t = 10`) and is not absolutely integrable. (A) forgets that the substitution needs the axis inside the ROC. (C) is the ROC of a **two-sided** signal, not a right-sided one. (D) uses the leftmost pole instead of the rightmost.

*Review:* §2.
</details>

<details>
<summary><b>Q3 · Facts about the region of convergence</b></summary>

**Answer: A, B, C.**

**(A) True:** `X(s)` is infinite at a pole, so the integral cannot converge there (e.g. `e^{−t}u(t)` at `s = −1` gives `∫1 dt`, which diverges). **(B) True:** over a finite interval `e^{−st}` is bounded for every `s`, so the integral converges everywhere; any apparent pole cancels (`e^{−t}[u(t) − u(t − 1)]` has `X = (1 − e^{−(s+1)})/(s + 1)`, and the numerator vanishes at `s = −1`). **(C) True:** a right-sided signal converges for `Re s` greater than some `σ₀`, a right half-plane. **(D) False:** a two-sided signal has a **strip**: `e^{−|t|}` converges for `−1 < Re s < 1` only.

*Review:* §2.
</details>

<details>
<summary><b>Q4 · A left-sided exponential</b></summary>

**Answer: A.**

`∫_{−∞}^{0}−e^{−2t}e^{−st}dt = −∫_{−∞}^{0}e^{−(s+2)t}dt`. The integral converges only if `Re(s + 2) < 0` (so that `e^{−(s+2)t} → 0` as `t → −∞`), and then it equals `−1/(s + 2)`. With the leading minus sign the transform is **`1/(s + 2)`, for `Re s < −2`**. (B) is the transform of the **right-sided** `e^{−2t}u(t)`: the same algebra with the other region, so a different signal. (C) has a spurious sign. (D) has the wrong pole (`+2` instead of `−2`).

*Review:* §2, §3.
</details>

<details>
<summary><b>Q5 · How many signals share one X(s)</b></summary>

**Answer: 3.**

The poles are `−2`, `−1` and `−1 ± 2j`. The boundaries of the possible ROCs are the vertical lines through the poles, and the pole at `−1` and the pair `−1 ± 2j` **share** the line `Re s = −1`. So there are two lines (`Re s = −2` and `Re s = −1`) and three ROCs: `Re s < −2` (left-sided), `−2 < Re s < −1` (two-sided) and `Re s > −1` (right-sided, causal). Each gives a different signal. The rule is **(number of distinct real parts) + 1 = 2 + 1 =** **3**. (Counting every pole gives 5, and counting the conjugate pair once gives 4: both wrong.)

*Review:* §2.
</details>

<details>
<summary><b>Q6 · A derivative and its initial condition</b></summary>

**Answer: 0.41.**

Transform: `sY(s) − y(0⁻) + 2Y(s) = 0`, so `Y(s) = 3/(s + 2)` and `y(t) = 3e^{−2t}`. Then `y(1) = 3e^{−2} = 3 × 0.1353 =` **0.41**. (Forgetting the initial condition gives `Y = 0`; a sign slip in the pole gives `3e^{2}`.)

*Review:* §4, §6.
</details>

<details>
<summary><b>Q7 · The transform of t e^{−2t}u(t)</b></summary>

**Answer: A.**

`e^{−2t}u(t) ↔ 1/(s + 2)`, and multiplication by `t` corresponds to `−d/ds`: `−d/ds[1/(s + 2)] =` **`1/(s + 2)²`**. (B) is the transform of `t e^{+2t}u(t)`. (C) forgets the factor `t`. (D), `2/(s + 2)³`, is the transform of `t²e^{−2t}u(t)`.

*Review:* §3, §4.
</details>

<details>
<summary><b>Q8 · The initial-value theorem</b></summary>

**Answer: 4.**

`X(s)` is strictly proper (degree 1 over degree 2), so `x(0⁺) = lim_{s→∞}sX(s) = lim (4s + 3)/(s + 2) =` **4**. Check: `X = 1.5/s + 2.5/(s + 2)` gives `x(t) = 1.5 + 2.5e^{−2t}`, and `x(0⁺) = 4`.

*Review:* §5.
</details>

<details>
<summary><b>Q9 · The final-value theorem</b></summary>

**Answer: 1.5.**

The poles of `sX(s) = (s + 3)/((s + 1)(s + 2))` are at `−1` and `−2`, both in the open left half-plane, so the theorem applies: `x(∞) = lim_{s→0}(s + 3)/((s + 1)(s + 2)) = 3/2 =` **1.5**. Check: `x(t) = 1.5 − 2e^{−t} + 0.5e^{−2t}`.

*Review:* §5.
</details>

<details>
<summary><b>Q10 · When the final-value theorem applies</b></summary>

**Answer: C.**

**(C)** `1/(s(s + 2))` is `x(t) = (1 − e^{−2t})/2`, which settles at `1/2`; `sX = 1/(s + 2)` has its pole at `−2`, and `lim_{s→0} sX = 1/2` is correct. **(A)** is `sin t`: `sX = s/(s² + 1)` has poles on the `jω` axis, and the limit `0` is meaningless because `sin t` never settles. **(B)** is `eᵗ`: the pole of `sX` is at `+1`, in the right half-plane; `x` grows. **(D)** is the ramp `t`: `sX = 1/s` is infinite at `s = 0`; there is no finite final value.

*Review:* §5.
</details>

<details>
<summary><b>Q11 · A convolution through the transform</b></summary>

**Answer: 0.23.**

Convolution is a product: `X(s) = 1/((s + 1)(s + 2)) = 1/(s + 1) − 1/(s + 2)`, so `x(t) = e^{−t} − e^{−2t}` for `t ≥ 0`. Then `x(1) = e^{−1} − e^{−2} = 0.3679 − 0.1353 =` **0.2325**, which rounds to **0.23**. (The direct integral `∫₀¹e^{−τ}e^{−2(1−τ)}dτ` gives the same value.)

*Review:* §4, §5.
</details>

<details>
<summary><b>Q12 · Which properties are stated correctly</b></summary>

**Answer: A, B, C.**

**(A) True:** a delay `t₀` of a causal signal multiplies the transform by `e^{−st₀}`. **(B) True:** multiplying by `e^{−3t}` shifts `s` by `+3`: `X(s + 3)`. **(C) True:** the derivative rule is `sX(s) − x(0⁻)`, with `0⁻`. **(D) False:** multiplication by `t` corresponds to **`−dX/ds`**; the statement is missing the minus sign.

*Review:* §4.
</details>

<details>
<summary><b>Q13 · The ROC decides causality and stability</b></summary>

**Answer: C.**

A **strip** ROC, between the two poles, belongs to a **two-sided** impulse response: `h(t) = −e^{−t}u(t)/3 − e^{2t}u(−t)/3`. It is non-zero for `t < 0`, so the system is **non-causal**. The `jω` axis lies inside the strip, so `∫|h|dt` converges (it is `1/2`) and the system is **stable**. (A) would need the ROC to be to the right of the rightmost pole (`Re s > 2`), which excludes the axis. (B) is the system with `Re s > 2`: causal but unstable. (D) is the system with `Re s < −1`: anti-causal and unstable.

*Review:* §7.
</details>

<details>
<summary><b>Q14 · The impulse response from H(s)</b></summary>

**Answer: 0.51.**

`H(s) = (s + 4)/((s + 2)(s + 3)) = 2/(s + 2) − 1/(s + 3)` (residues `(−2 + 4)/(−2 + 3) = 2` and `(−3 + 4)/(−3 + 2) = −1`), so `h(t) = 2e^{−2t} − e^{−3t}` for `t ≥ 0`. At `t = 0.5`: `2e^{−1} − e^{−1.5} = 0.7358 − 0.2231 = 0.5127`, which rounds to **0.51**.

*Review:* §5, §6.
</details>

<details>
<summary><b>Q15 · Stability: the standard cases and the trap</b></summary>

**Answer: A, B, C.**

**(A) True:** a causal system with all poles in the open left half-plane is stable (`h = (e^{−t} − e^{−3t})u(t)/2`, `∫|h| = 1/3`). **(B) True:** the integrator is marginal, not BIBO stable: the bounded input `u(t)` gives `y = t`, which grows without limit. **(C) True:** the poles `±2j` are on the axis; the bounded input `sin 2t` resonates and the output grows like `t/4`. **(D) False:** "stable ⇒ all poles in the left half-plane" holds for **causal** systems only. `1/((s + 1)(s − 2))` with ROC `−1 < Re s < 2` is stable with a pole at `+2` (it is non-causal, Q13).

*Review:* §7.
</details>

<details>
<summary><b>Q16 · A sinusoid through a first-order system</b></summary>

**Answer: 5.66.**

`H(j5) = 20/(5 + j5)`, so `|H(j5)| = 20/(5√2) = 2√2 = 2.83`. The steady-state amplitude is `2 × 2.83 =` **5.66** (and the phase is `−45°`). The pole at `−5` is in the left half-plane, so a steady state exists.

*Review:* §8.
</details>

<details>
<summary><b>Q17 · A notch filter</b></summary>

**Answer: A.**

`H(j3) = (9 − 9)/(…) = 0`: the zeros at `±j3` **remove the 3 rad/s tone completely**. At `ω = 2`, `H(j2) = (9 − 4)/(9 − 4 + j6) = 5/(5 + j6)`, with `|H| = 5/√61 = 0.640` and `∠H = −arctan(6/5) = −50.2°`. So the output is `0.64 cos(2t − 50.2°)`. (B) passes both tones. (C) keeps the 3 rad/s tone, which the zeros kill. (D) has the wrong sign of the phase: the denominator is `5 + j6` (positive imaginary part), so the phase is a **lag**.

*Review:* §7, §8.
</details>

<details>
<summary><b>Q18 · Group delay of an all-pass system</b></summary>

**Answer: 0.5.**

`φ(ω) = −2arctan(ω/2)`, so `τ_g = −dφ/dω = 2·(1/2)/(1 + ω²/4) = 4/(4 + ω²)`. At `ω = 2` that is `4/8 =` **0.5 s**. (The phase delay at the same frequency is `−φ/ω = (π/2)/2 = 0.785 s`: not the same thing.)

*Review:* §8.
</details>

<details>
<summary><b>Q19 · The undershoot of a right-half-plane zero</b></summary>

**Answer: −0.09.**

`Y(s) = G(s)/s = 1/s − 2/(s + 1) + 1/(s + 3)`, so `y(t) = 1 − 2e^{−t} + e^{−3t}`. Setting `y′ = 2e^{−t} − 3e^{−3t} = 0` gives `e^{2t} = 3/2`, `t* = ln(1.5)/2 = 0.203 s`. Then `y(t*) = 1 − 2(1.5)^{−1/2} + (1.5)^{−3/2} = 1 − 1.633 + 0.544 = −0.0887`, which rounds to **−0.09**. The zero at `s = +3` makes the response start in the wrong direction (`y′(0⁺) = −1`); afterwards it rises to the final value `G(0) = 3/3 = 1`.

*Review:* §7, §10.
</details>

<details>
<summary><b>Q20 · Properties of a first-order all-pass system</b></summary>

**Answer: A, B.**

**(A) True:** `|a − jω| = |a + jω|` for real `a`. **(B) True:** `φ = −2arctan(ω/a)`, so `τ_g = −dφ/dω = 2a/(a² + ω²)`, which is positive and largest (`2/a`) at DC. **(C) False:** the zero at `s = +a` is in the right half-plane, so the system is **non-minimum-phase** (it is the all-pass factor that is *removed* to get the minimum-phase part). **(D) False:** at `ω = a` the phase is `−90°`, so the phase delay is `(π/2)/a`, while the group delay is `2a/(2a²) = 1/a`: they differ by a factor `π/2`.

*Review:* §7, §8.
</details>
