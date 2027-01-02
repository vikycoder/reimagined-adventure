# Day 17 — 20 Conceptual Questions (The Root Locus)

**Companion to:** `Day17_Root_Locus.md` (read §1–§9 first)
**Time:** 45 minutes, pencil and paper. A calculator helps for Q6, Q7 and Q18.
**Format:** GATE style. Each question tests **one idea**, and the wrong options are the mistakes students actually make.

| Type | How it works | Self-score |
|---|---|---|
| **MCQ** | exactly one correct option | 1 mark if right |
| **MSQ** | one or more correct options; **no partial credit** | 1 mark only if your set is exactly right |
| **NAT** | type a number, no options | 1 mark if right |

Every number in the solutions is re-checked by `tools/verify_day17.py` (each locus by root finding of `D(s) + K N(s) = 0`, each break point, angle and crossing against the closed-loop poles, each option of the MCQ and MSQ questions by testing its statement, and the key table against the answers the verifier derives), and each answer was also derived by hand. Unless a question says otherwise, **feedback is negative**, the gain `K` goes from 0 to ∞, and `s` is the Laplace variable. "Monic" means every factor is written `(s − a)`.

## What is in the set

| # | Type | Concept | Level | Review in the Day 17 note |
|---|---|---|---|---|
| 1 | MCQ | Which loop gives the complementary locus | Easy | §2.2 |
| 2 | NAT | The centroid of the asymptotes | Easy | §4.2 |
| 3 | NAT | The length of the real-axis locus | Medium | §4.1 |
| 4 | MSQ | The angle and magnitude conditions | Medium | §2.1 |
| 5 | MCQ | The real axis with a right-half-plane zero | Medium | §2.2, §4.1 |
| 6 | NAT | The break-away point of a third-order loop | Medium | §5.2 |
| 7 | NAT | The radius of the circle | Medium | §5.6 |
| 8 | NAT | The departure angle from a triple pole | Easy | §6.3 |
| 9 | MSQ | Four statements about break points | Medium | §5.2, §5.3, §5.4, §5.5 |
| 10 | MCQ | Which `G(s)` gives four rays from `−2` | Medium | §4.2 |
| 11 | NAT | The marginal gain of a third-order loop | Medium | §7.1 |
| 12 | NAT | The gain for a given damping ratio | Medium | §7.2, §7.3 |
| 13 | MSQ | What an extra pole or zero does | Hard | §8.1 |
| 14 | MCQ | Asymptotes on the axis, and stability | Medium | §8.1 |
| 15 | NAT | The smallest stabilising gain with a pole at `+1` | Hard | §7.1, §9.2 |
| 16 | NAT | The sum of the closed-loop poles | Medium | §8.2 |
| 17 | MCQ | Positive feedback around a second-order loop | Medium | §9.1 |
| 18 | NAT | The angle of departure from a complex pole | Medium | §6.1 |
| 19 | MCQ | The locus of `K(s + 1)²/s³` | Hard | §6.3, §9.2 |
| 20 | MSQ | A third-order loop: four statements | Hard | §5.2, §7.1 |

---

## Part A: The conditions, the real axis and the asymptotes

### Q1 · MCQ
Write the characteristic equation of each loop as `1 + κ F(s) = 0`, with `F(s)` monic. For which loop do the closed-loop poles satisfy the **0°** angle condition (the **complementary** locus) over the gain range given?

- (A) negative feedback, loop gain `K(s + 2)/(s(s + 1))`, `K` from 0 to ∞
- (B) positive feedback, loop gain `K(2 − s)/(s(s + 1))`, `K` from 0 to ∞
- (C) negative feedback, loop gain `K(2 − s)/(s(s + 1))`, `K` from 0 to ∞
- (D) positive feedback, loop gain `K(s + 2)/(s(s + 1))`, `K` from 0 to −∞

### Q2 · NAT
The asymptotes of the root locus of `K(s + 4)/(s(s + 1)(s + 2)(s + 3)(s + 5))`, `K > 0`, meet at `σ = ______` on the real axis (round off to two decimal places).

### Q3 · NAT
For `K(s + 3)(s + 8)/(s(s + 1)(s + 5))`, `K > 0`, the total length of the part of the real axis between `s = −9` and `s = 0` that belongs to the root locus is ______ (round off to the nearest integer).

### Q4 · MSQ
Let `F(s) = N(s)/D(s)` be monic, and let `s₀` be a point that is neither a pole nor a zero of `F`. Which statements are correct?

- (A) If `K = 1/|F(s₀)|` is a positive number, then `s₀` is a closed-loop pole for that `K`.
- (B) `s₀` is on the direct locus if and only if `−D(s₀)/N(s₀)` is a positive real number, that is, `∠F(s₀)` is an odd multiple of 180°.
- (C) On the direct locus the gain at `s₀` is `K = Π|s₀ − pⱼ| / Π|s₀ − zᵢ|`.
- (D) A complex point can lie on the direct locus and on the complementary locus at the same time.

### Q5 · MCQ
A unity negative-feedback loop has `G(s) = K(1 − s)/(s(s + 2))`, `K > 0`. The part of the real axis that belongs to the locus of the closed-loop poles is

- (A) `0 ≤ σ ≤ 1` and `σ ≤ −2`
- (B) `−2 ≤ σ ≤ 0` only
- (C) `σ ≤ −2` and `σ ≥ 1`
- (D) `−2 ≤ σ ≤ 0` and `σ ≥ 1`

---

## Part B: Break points, circles and the angles of the branches

### Q6 · NAT
The break-away point of the root locus of `K/(s(s + 1)(s + 3))`, `K > 0`, is at `σ = ______` (round off to two decimal places).

### Q7 · NAT
The complex closed-loop poles of `K(s + 5)/(s(s + 2))`, `K > 0`, lie on a circle. The radius of the circle is ______ (round off to two decimal places).

### Q8 · NAT
For `K/(s + 1)³`, `K > 0`, the branch that leaves the triple pole into the upper half-plane leaves at an angle of ______ degrees from the positive real axis.

### Q9 · MSQ
Which statements about break points are correct?

- (A) Every real root of `dK/ds = 0` is a break point of the direct locus.
- (B) At a break-away point, `K` (as a function of the real variable `s`) has a local maximum.
- (C) If the segment between two adjacent real zeros is on the locus, it contains at least one break-in point.
- (D) At a break point where two branches meet, they arrive along the real axis and leave at 90° to it.

### Q10 · MCQ
The root locus of a unity negative-feedback loop `K G(s)`, `K > 0`, consists of exactly **four straight half-lines** that leave the point `s = −2` at the angles `±45°` and `±135°`. Then `G(s)` is

- (A) `1/(s⁴ + 4)`
- (B) `1/(s + 2)⁴`
- (C) `(s − 2)/(s + 2)⁵`
- (D) `1/(s + 2)³`

---

## Part C: Crossings, gain and the effect of poles and zeros

### Q11 · NAT
The root locus of `K/(s(s + 2)(s + 6))`, `K > 0`, crosses the imaginary axis for `K = ______`.

### Q12 · NAT
The loop `K/(s(s + 4)²)`, `K > 0`, has a closed-loop pair at `−1 ± j√3` (damping ratio 0.5) for `K = ______`.

### Q13 · MSQ
Let `L₁ = K/(s(s + 1))`, `L₂ = K/(s(s + 1)(s + 3))` and `L₃ = K(s + 3)/(s(s + 1))`, all with negative unity feedback and `K > 0`. Which statements are correct?

- (A) Adding the pole at `−3` to `L₁` moves the centroid to the right, which is why the locus of `L₂` bends toward the right half-plane.
- (B) The closed loops of `L₁` and `L₃` are stable for every `K > 0`.
- (C) The closed loop of `L₂` is unstable for `K > 12`.
- (D) The asymptotes of `L₂` are at `±60°` and `180°`.

### Q14 · MCQ
A unity negative-feedback loop has `G(s) = K(s + 3)/(s(s + 1)(s + 2))`, `K > 0`. The centroid of its asymptotes is `0` and their angles are `±90°`, so the asymptotes **are** the imaginary axis. Which statement is correct?

- (A) The closed loop is stable for every `K > 0`.
- (B) The closed loop is unstable for every `K > 0`.
- (C) The closed loop is stable for `0 < K < 6` only.
- (D) The closed loop is stable for small `K` and has poles on the imaginary axis for large `K`.

### Q15 · NAT
A negative-feedback loop has `G(s)H(s) = K(s + 2)/(s(s − 1)(s + 5))`. The closed loop is stable only for `K` greater than ______.

---

## Part D: The sum rule, positive feedback and traps

### Q16 · NAT
For `K(s + 5)/(s(s + 1)(s + 2)(s + 3))`, `K > 0`, the sum of the four closed-loop poles is ______ for every `K`.

### Q17 · MCQ
**Positive** feedback is applied around `G(s) = K/(s(s + 2))`, `K > 0`. The closed loop is

- (A) stable for every `K > 0`
- (B) stable for `0 < K < 2` only
- (C) unstable for every `K > 0`
- (D) stable for `K > 2` only

### Q18 · NAT
The loop `K(s + 2)/((s + 3)(s² + 2s + 2))`, `K > 0`, has its branch leave the pole `−1 + j` at an angle of ______ degrees (round off to one decimal place).

### Q19 · MCQ
For `K(s + 1)²/s³`, `K > 0`, with negative unity feedback, which description of the root locus is correct?

- (A) The three branches leave the triple pole at `±90°` and `180°` and stay in the left half-plane.
- (B) The branches leave at `0°` and `±120°`, and the closed loop is unstable for every `K`.
- (C) The branches leave at `±60°` and `180°`, and the closed loop is stable only for `0 < K < 1/2`.
- (D) The branches leave at `±60°` and `180°`; two of them go through the right half-plane and come back, crossing the imaginary axis at `±j` for `K = 1/2`, and the closed loop is stable only for `K > 1/2`.

### Q20 · MSQ
For `K/(s(s + 3)(s + 6))`, `K > 0`, which statements are correct?

- (A) The three asymptotes meet at `−3`.
- (B) The other root of `dK/ds = 0`, at `−3 − √3`, is a break-in point.
- (C) There is a break-away point at `−3 + √3 = −1.27`.
- (D) The locus crosses the imaginary axis at `ω = √18` for `K = 162`.

---

## Score yourself

<details>
<summary><b>Answer key (open after you finish all 20)</b></summary>

| Q | Answer | Q | Answer |
|---|---|---|---|
| 1 | C | 11 | 96 (range 96 to 96) |
| 2 | -1.75 (range -1.75 to -1.75) | 12 | 24 (range 24 to 24) |
| 3 | 4 (range 4 to 4) | 13 | B, C, D |
| 4 | B, C | 14 | A |
| 5 | D | 15 | 10 (range 10 to 10) |
| 6 | -0.45 (range -0.46 to -0.44) | 16 | -6 (range -6 to -6) |
| 7 | 3.87 (range 3.86 to 3.88) | 17 | C |
| 8 | 60 (range 60 to 60) | 18 | 108.4 (range 108.3 to 108.5) |
| 9 | B, C, D | 19 | D |
| 10 | B | 20 | A, C, D |

**How to read your score**

| Score | What to do |
|---|---|
| 17–20 | You are ready for Day 18 (frequency response, Bode plots and the Nyquist criterion). |
| 13–16 | Re-read the "Review" section for each question you missed, then redo only those questions tomorrow. |
| 12 or less | Re-read §1–§9 of the Day 17 note, redo the worked examples with the solution covered, then retake this set after 24 hours. |

Keep a note of **why** each miss happened: the magnitude condition taken as proof that a point is on the locus, a minus sign lost in a factor `(a − s)` or in the feedback, the real-axis count made on the wrong side, the centroid divided by `P` instead of `P − Z`, every root of `dK/ds` kept, a departure angle with the wrong sign, the centroid used as a stability test, the direct-locus rules applied to positive feedback.

</details>

## Solutions

<details>
<summary><b>Q1 · Which loop gives the complementary locus</b></summary>

**Answer: C.**

Put each loop into `1 + κF = 0` with `F` monic and read the sign of `κ`. (A) `1 + K(s + 2)/(s(s + 1))`: `κ = +K`, **direct**. (B) Positive feedback gives `1 − K(2 − s)/(s(s + 1)) = 1 + K(s − 2)/(s(s + 1))`: `κ = +K`, **direct** (the two minus signs cancel). (C) `1 + K(2 − s)/(s(s + 1)) = 1 − K(s − 2)/(s(s + 1))`: `κ = −K`, **complementary**. (D) Positive feedback with `K` negative, `K = −k`: `1 + k(s + 2)/(s(s + 1))`, **direct**. Measured on the closed-loop poles: the angle of `F` is 180° for (A), (B), (D) and 0° for (C). The traps are reading the sign off the printed form and forgetting the feedback sign, or flipping only one of the two signs.

*Review:* §2.2.
</details>

<details>
<summary><b>Q2 · The centroid of the asymptotes</b></summary>

**Answer: -1.75.**

`P = 5` poles (`0, −1, −2, −3, −5`, sum `−11`) and `Z = 1` zero (`−4`), so `P − Z = 4` and `σ_A = (Σp − Σz)/(P − Z) = (−11 + 4)/4 = −1.75`. The angles are `±45°` and `±135°`. The slips: dividing by `P` (`−1.40`), leaving out the zero (`−2.75`), or subtracting the zero with the wrong sign (`−3.75`).

*Review:* §4.2.
</details>

<details>
<summary><b>Q3 · The length of the real-axis locus</b></summary>

**Answer: 4.**

Order the real poles and zeros: `0, −1, −3, −5, −8`. A point is on the locus when an **odd** number of them lie to its right. `(−1, 0)`: one (`0`): **on**, length 1. `(−3, −1)`: two: off. `(−5, −3)`: three: **on**, length 2. `(−8, −5)`: four: off. `(−∞, −8)`: five: **on**, so `(−9, −8)` counts, length 1. The total is `1 + 2 + 1 = 4`. Counting the poles alone gives `[−1, 0]` and `(−9, −5)`, a total of 5; counting from the left instead of the right gives the other segments (total 5).

*Review:* §4.1.
</details>

<details>
<summary><b>Q4 · The angle and magnitude conditions</b></summary>

**Answer: B, C.**

(A) is false: the magnitude condition is met by `K = 1/|F(s₀)|` at **every** point, so it cannot tell you that the point is a closed-loop pole; only the angle condition can (the trap of 2025 Q26; checked on a loop at `s₀ = −0.5 + j`, where `K = 1/|F|` does not put a pole at `s₀`). (B) is true: `1 + KF(s₀) = 0` means `F(s₀) = −1/K`, a negative real number for `K > 0`, equivalently `−D/N` is positive real and `∠F` is an odd multiple of 180° (2006 of 2006 test points agree). (C) is true: it is the magnitude condition (worst error `0` at the closed-loop poles of the test loop). (D) is false: it would need `F(s₀)` to be both negative and positive real, which is impossible unless `F` is zero or infinite there; away from the poles and zeros the two loci never meet.

*Review:* §2.1.
</details>

<details>
<summary><b>Q5 · The real axis with a right-half-plane zero</b></summary>

**Answer: D.**

In monic form `G = −K(s − 1)/(s(s + 2))`, so the characteristic equation is `s(s + 2) − K(s − 1) = 0`, that is `1 − K F = 0` with `F = (s − 1)/(s(s + 2))`: a **complementary** locus, which lives where an **even** number of poles and zeros lie to the right. `σ > 1`: zero to the right, even: **on**. `0 < σ < 1`: one (the zero): off. `−2 < σ < 0`: two (`0` and `1`): **on**. `σ < −2`: three: off. So the locus is `−2 ≤ σ ≤ 0` and `σ ≥ 1` (it agrees with the sign of `K = −D/N` at 44 test points). (A) is the answer for `K(s − 1)/(s(s + 2))` (the sign of the `(1 − s)` ignored), (B) forgets the branch that the right-half-plane zero attracts, and (C) mixes the two rules.

*Review:* §2.2, §4.1.
</details>

<details>
<summary><b>Q6 · The break-away point of a third-order loop</b></summary>

**Answer: -0.45.**

`D = s³ + 4s² + 3s` and `N = 1`, so `dK/ds = 0` is `D′ = 3s² + 8s + 3 = 0`, `s = (−4 ± √7)/3 = −0.4514` and `−2.215`. The real axis of the locus is `[−1, 0]` and `(−∞, −3]`. Only `−0.4514` is on it (`K = −D = 0.631 > 0`): **the break-away point is −0.45**. The other root, `−2.215`, lies in `(−3, −1)`, off the locus, with `K = −2.11 < 0`: it belongs to the complementary locus. Answering `−2.22` keeps a root without checking the sign of `K`.

*Review:* §5.2.
</details>

<details>
<summary><b>Q7 · The radius of the circle</b></summary>

**Answer: 3.87.**

Two real poles (`0`, `−2`) and one real zero (`−5`) **outside** the segment between them: the complex poles lie on a circle **centred at the zero** with `radius² = (z − p₁)(z − p₂) = (−5 − 0)(−5 + 2) = 15`, so the radius is `√15 = 3.87`. Directly: `s² + (2 + K)s + 5K = 0`, and with `u = s + 5` it is `u² + (K − 8)u + 15 = 0`, whose constant term (the product of the roots, `|u|²` for a complex pair) does not contain `K`. The break points are `−5 ± √15`: the break-away point `−1.13` and the break-in point `−8.87`. The slip `√10 = 3.16` uses the distances 5 and 2 instead of 5 and 3.

*Review:* §5.6.
</details>

<details>
<summary><b>Q8 · The departure angle from a triple pole</b></summary>

**Answer: 60.**

Near the triple pole `(s + 1)³ = −K`, so `s + 1 = K^{1/3} e^{jφ}` with `3φ = 180° + 360°q`: `φ = 60°, 180°, −60°`. The upper branch leaves at **60°**. The slip `120°` comes from using `360°/3` (the directions `0°, ±120°` belong to the **complementary** locus, `K < 0`), and `90°` from the rule for a double pole.

*Review:* §6.3.
</details>

<details>
<summary><b>Q9 · Four statements about break points</b></summary>

**Answer: B, C, D.**

(A) is false: a root of `dK/ds = 0` is a break point only if it is on the locus. For `K/(s(s + 2)(s + 4))` the roots are `−0.845` (`K = 3.08`, valid) and `−3.155` (`K = −3.08`, off the direct locus). (B) is true: two real poles exist for `K` below a break-away gain and disappear above it, so `K` has a maximum there (two real poles are lost as `K` grows, checked on 280 random break points). (C) is true: `K` goes to `∞` at both zeros, so it has a minimum in between, which is a break-in point (25 of 25 random segments). (D) is true: the two branches arrive along the axis and leave at 90° (measured deviation 0.008°).

*Review:* §5.2, §5.3, §5.4, §5.5.
</details>

<details>
<summary><b>Q10 · Which G(s) gives four rays from −2</b></summary>

**Answer: B.**

Four asymptotes mean `P − Z = 4`, and the branches start **at the same point**, so there is a fourfold pole at `−2`: `(s + 2)⁴ = −K` gives `s = −2 + K^{1/4}e^{j(2q+1)45°}`, exactly four half-lines (worst deviation `10⁻¹¹`). (A) has `P − Z = 4` and the right angles, but its poles are the four roots of `s⁴ = −4`, at `±1 ± j`: the rays are centred on the origin. (C) has `P − Z = 4` but the centroid `(−10 − 2)/4 = −3`. (D) has `P − Z = 3`, so three asymptotes.

*Review:* §4.2.
</details>

<details>
<summary><b>Q11 · The marginal gain of a third-order loop</b></summary>

**Answer: 96.**

`s(s + 2)(s + 6) + K = s³ + 8s² + 12s + K`. The Routh `s¹` entry is `(8 · 12 − K)/8`, which is zero at **`K = 96`**; the auxiliary polynomial `8s² + 96` gives `ω = √12 = 3.46`. The shortcut for `K/(s(s + a)(s + b))` is `K_c = ab(a + b) = 12 · 8`. The slips are `12` (the `s¹` coefficient) and `8` (the `s²` coefficient).

*Review:* §7.1.
</details>

<details>
<summary><b>Q12 · The gain for a given damping ratio</b></summary>

**Answer: 24.**

At `s₀ = −1 + j√3` the angles are `120°` from the pole `0` and `30°` from each pole at `−4`: `−(120 + 30 + 30) = −180°`, so the point **is** on the locus. The gain is `K = |s₀||s₀ + 4|² = 2 × 12 = 24`. Then `s³ + 8s² + 16s + 24 = (s² + 2s + 4)(s + 6)`: the third pole is `−6` (the sum rule, `−8 − (−2)`). The slip is `6.93`, which uses only one factor `|s₀ + 4|` for the double pole.

*Review:* §7.2, §7.3.
</details>

<details>
<summary><b>Q13 · What an extra pole or zero does</b></summary>

**Answer: B, C, D.**

(A) is false: the centroid moves **left**, from `−1/2` to `(−1 − 3)/3 = −4/3`. The locus bends toward the right half-plane because the asymptotes change from `±90°` to `±60°` and `180°`, not because of the centroid. (B) is true: `s² + s + K` is stable for every `K`, and so is `s² + (1 + K)s + 3K` (`L₃`: one asymptote at `180°`). (C) is true: `s³ + 4s² + 3s + K` crosses at `K = 4 · 3 = 12`, `ω = √3`, and is unstable above it. (D) is true (`P − Z = 3`).

*Review:* §8.1.
</details>

<details>
<summary><b>Q14 · Asymptotes on the axis, and stability</b></summary>

**Answer: A.**

The centroid is `(0 − 1 − 2 + 3)/2 = 0` and the angles are `±90°`, so the asymptotes lie **along** the imaginary axis. But the branches approach it from the left: the polynomial `s³ + 3s² + (K + 2)s + 3K` has the Routh `s¹` entry `(3(K + 2) − 3K)/3 = 2 > 0` for every `K`, so the locus **never crosses** the axis (the largest real part of any closed-loop pole, for `K` from `10⁻³` to `10⁷`, stays negative). (B) and (D) read "asymptote on the axis" as "pole on the axis". (C) is the answer for `K/(s(s + 1)(s + 2))` (`K_c = 1 · 2 · 3 = 6`); the zero at `−3` pulls the locus to the left and removes the crossing.

*Review:* §8.1.
</details>

<details>
<summary><b>Q15 · The smallest stabilising gain with a pole at +1</b></summary>

**Answer: 10.**

`s(s − 1)(s + 5) + K(s + 2) = s³ + 4s² + (K − 5)s + 2K`. The Routh array is `[1, K − 5]`, `[4, 2K]`, `[(4(K − 5) − 2K)/4 = (K − 10)/2]`, `[2K]`: the first column has no sign change only for **`K > 10`**. At `K = 10` the poles are `±j√5` and `−4`. The open-loop pole at `+1` starts in the right half-plane, and the locus only enters the left half-plane at the crossing: for `K = 0.5, 3, 9.9` there are two right-half-plane poles, for `K = 10.1` and `50` none. The slips are `5` (the `s¹` coefficient positive) and `20` (the factor 2 of `2K` lost).

*Review:* §7.1, §9.2.
</details>

<details>
<summary><b>Q16 · The sum of the closed-loop poles</b></summary>

**Answer: -6.**

`P − Z = 3 ≥ 2`, so the coefficient of `s³` in `D + K N` does not depend on `K` (the term `K N` has degree 1). By Vieta the sum of the four closed-loop poles equals the sum of the open-loop poles, `0 − 1 − 2 − 3 = −6`, for every `K` (checked at `K = 0.1, 1, 10, 100`). Adding the zero (`−1`), or reporting the mean `−1.5`, are the slips.

*Review:* §8.2.
</details>

<details>
<summary><b>Q17 · Positive feedback around a second-order loop</b></summary>

**Answer: C.**

With positive feedback `1 − K/(s(s + 2)) = 0`, so `s² + 2s − K = 0` with the roots `−1 ± √(1 + K)`: the root `−1 + √(1 + K)` is **positive for every `K > 0`** (the constant term is negative, so the Routh first column has a sign change). The locus is the complementary one: the real axis `(0, ∞)` and `(−∞, −2]`, two half-lines that never meet. (A) is the answer for negative feedback, and (B) and (D) are invented ranges.

*Review:* §9.1.
</details>

<details>
<summary><b>Q18 · The angle of departure from a complex pole</b></summary>

**Answer: 108.4.**

At `p₀ = −1 + j`: the vector from the pole `−3` is `2 + j`, angle `26.565°`; from the pole `−1 − j` it is `2j`, angle `90°`; from the zero `−2` it is `1 + j`, angle `45°`. `θ_d = 180° − (26.565° + 90° − 45°) = 108.435°`. Adding the zero angle with the wrong sign gives `18.4°`, and adding instead of subtracting the whole bracket gives `251.6° = −108.4°`, which is the angle at the **lower** pole.

*Review:* §6.1.
</details>

<details>
<summary><b>Q19 · The locus of K(s + 1)²/s³</b></summary>

**Answer: D.**

At the triple pole `3θ = 180° + 360°q` (the double zero at `−1` is at angle `0°` from the pole), so the directions are `60°, 180°, −60°`. The characteristic polynomial is `s³ + Ks² + 2Ks + K`; the Routh `s¹` entry is `2K − 1`, which is zero at `K = 1/2` with `ω = 1`. For `K < 1/2` two poles are in the right half-plane, and for `K > 1/2` none: the loop is stable only **above** `1/2`, which is conditional stability (measured right-half-plane poles at `K = 0.1, 0.4, 0.6, 5`: 2, 2, 0, 0). (B) gives the complementary directions and (C) reverses the inequality. (A) would need `±90°`, which is the rule for a double pole.

*Review:* §6.3, §9.2.
</details>

<details>
<summary><b>Q20 · A third-order loop: four statements</b></summary>

**Answer: A, C, D.**

`D = s³ + 9s² + 18s`. (A) is true: the centroid is `(0 − 3 − 6)/3 = −3` (angles `±60°` and `180°`). (B) is false: `D′ = 3s² + 18s + 18 = 0` gives `s = −3 ± √3`; at `−3 − √3 = −4.73` the gain is `K = −10.39 < 0` and the point is in `(−6, −3)`, which is not on the direct locus, so there is no break-in point. (C) is true: `−1.27` is in `[−3, 0]` with `K = 10.39`, a maximum of `K`. (D) is true: `K_c = ab(a + b) = 3 · 6 · 9 = 162`, `ω = √(3 · 6) = √18 = 4.24`.

*Review:* §5.2, §7.1.
</details>
