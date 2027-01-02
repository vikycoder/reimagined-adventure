# Day 19 — 20 Conceptual Questions (State Space, Compensators and PID)

**Companion to:** `Day19_State_Space_Compensators_and_PID.md` (read §1–§9 first)
**Time:** 45 minutes, pencil and paper. A calculator helps for Q5, Q7, Q16 and Q17.
**Format:** GATE style. Each question tests **one idea**, and the wrong options are the mistakes students actually make.

| Type | How it works | Self-score |
|---|---|---|
| **MCQ** | exactly one correct option | 1 mark if right |
| **MSQ** | one or more correct options; **no partial credit** | 1 mark only if your set is exactly right |
| **NAT** | type a number, no options | 1 mark if right |

Every number in the solutions is re-checked by `tools/verify_day19.py` (326 checks in all, the note's included: each transfer function from the model by the exact `C(sI − A)⁻¹B`, each state-transition matrix against the matrix exponential, each rank in exact integer arithmetic, each design number by solving for it on the exact `G(jω)` or by simulation, each option of the MCQ and MSQ questions by testing its statement, and the key table against the answers the verifier derives), and each answer was also derived by hand. Unless a question says otherwise, **feedback is negative and unity**, `s` is the Laplace variable, the model is `ẋ = Ax + Bu`, `y = Cx` with one input and one output, and `Q_c` and `Q_o` are the controllability and observability matrices.

## What is in the set

| # | Type | Concept | Level | Review in the Day 19 note |
|---|---|---|---|---|
| 1 | NAT | The DC gain from `A`, `B`, `C` | Easy | §3.1 |
| 2 | MCQ | The controllable canonical form | Easy | §2.1 |
| 3 | NAT | A zero comes from `B` and `C`, not from `A` | Medium | §3.1 |
| 4 | MSQ | What a similarity transformation keeps | Medium | §3.2 |
| 5 | NAT | One entry of `e^{At}` | Medium | §4.1, Ex 4 |
| 6 | MCQ | Which matrix is not a state-transition matrix | Medium | §4.2 |
| 7 | NAT | The time to reach a level | Medium | §5.1 |
| 8 | MSQ | Four properties of `e^{At}` | Medium | §4.2 |
| 9 | MCQ | The modal solution | Medium | §5.2 |
| 10 | NAT | The parameter value that loses controllability | Medium | §6.2 |
| 11 | MCQ | Which model is controllable and observable | Easy | §6.4 |
| 12 | NAT | `rank Q_c` with a repeated eigenvalue | Hard | §6.4 |
| 13 | NAT | `rank Q_o` after a cancellation | Medium | §6.5 |
| 14 | MSQ | State feedback and the canonical forms | Hard | §6.2, §6.5, §6.6 |
| 15 | MCQ | Internal against BIBO stability | Hard | §5.4 |
| 16 | NAT | The maximum phase lead | Easy | §7.2 |
| 17 | NAT | The frequency of the maximum lag | Medium | §7.3 |
| 18 | MSQ | What a lead does, and what it does not | Hard | §7.4, Ex 8 |
| 19 | NAT | The damping with a PD controller | Medium | §8, Ex 10 |
| 20 | MCQ | Which controller gives zero ramp error | Medium | §8 |

---

## Part A: The state model, the transfer function and the canonical forms

### Q1 · NAT
A system has the state model `ẋ = [[0, 1], [−6, −5]] x + [0; 1] u`, `y = [4  1] x`. Its DC gain `T(0)`, which is the steady-state output for a unit step input, is ______ (round off to two decimal places).

### Q2 · MCQ
Which pair `(A, C)`, with `B = [0 0 1]ᵀ`, is the **controllable canonical form** of `T(s) = (s + 2)/(s³ + 4s² + 5s + 6)`?

- (A) `A = [[0, 1, 0], [0, 0, 1], [−6, −5, −4]]`, `C = [2  1  0]`
- (B) `A = [[0, 1, 0], [0, 0, 1], [−4, −5, −6]]`, `C = [2  1  0]`
- (C) `A = [[0, 1, 0], [0, 0, 1], [−6, −5, −4]]`, `C = [1  2  0]`
- (D) `A = [[0, 1, 0], [0, 0, 1], [−6, −5, −4]]`, `C = [0  1  2]`

### Q3 · NAT
A model has `A = [[−1, 2], [0, −3]]`, `B = [1; 1]`, `C = [1  0]`. Its transfer function has exactly one finite zero, at `s = ______`.

### Q4 · MSQ
A state model `(A, B, C)` is changed to `(P⁻¹AP, P⁻¹B, CP)` by `x = Pz`, where `P` is an invertible matrix that is not the identity. Which of the following are **unchanged**?

- (A) the eigenvalues of `A`
- (B) the transfer function
- (C) the matrix `B`
- (D) the rank of the controllability matrix `Q_c`

---

## Part B: The state-transition matrix and the solution of the state equation

### Q5 · NAT
For `A = [[0, 1], [−2, −3]]`, the entry in the first row and first column of the state-transition matrix, `φ₁₁(t)`, at `t = 1 s` is ______ (round off to three decimal places).

### Q6 · MCQ
Which of the following is **not** the state-transition matrix of any system `ẋ = Ax`?

- (A) `[[e^{−t}, 0], [0, e^{−2t}]]`
- (B) `[[cos 2t, sin 2t], [−sin 2t, cos 2t]]`
- (C) `[[1, 3t], [0, 1]]`
- (D) `[[e^{−t}, t], [0, e^{−t}]]`

### Q7 · NAT
A first-order system `ẋ = −2x + 4u`, `x(0) = 3`, is driven by a unit step `u(t) = 1` for `t ≥ 0`. The time at which `x(t)` first equals `2.5` is ______ s (round off to two decimal places).

### Q8 · MSQ
`φ(t) = e^{At}` is the state-transition matrix of `ẋ = Ax`. Which statements are correct?

- (A) `φ⁻¹(t) = φ(−t)`.
- (B) `φ(t₁ + t₂) = φ(t₁) + φ(t₂)`.
- (C) `e^{(A+B)t} = e^{At}e^{Bt}` for every pair of square matrices `A` and `B` of the same size.
- (D) `det φ(t) = e^{tr(A) t}`.

### Q9 · MCQ
`ẋ = Ax` with `A = [[−2, 1], [1, −2]]` and `x(0) = [3; 1]`. The second state is

- (A) `x₂(t) = 2e^{−t} − e^{−3t}`
- (B) `x₂(t) = 2e^{−t} + e^{−3t}`
- (C) `x₂(t) = e^{−t} − 2e^{−3t}`
- (D) `x₂(t) = 3e^{−2t}`

---

## Part C: Controllability, observability and stability

### Q10 · NAT
For `A = [[0, 1], [2, −1]]` and `B = [1; k]`, the pair `(A, B)` is **not** controllable for exactly one **positive** value of `k`. That value is `k = ______`.

### Q11 · MCQ
Which of the following models is **both** completely controllable and completely observable?

- (A) `A = diag(−1, −2)`, `B = [1; 0]`, `C = [1  1]`
- (B) `A = diag(−1, −2)`, `B = [1; 1]`, `C = [0  1]`
- (C) `A = diag(−1, −1)`, `B = [1; 1]`, `C = [1  1]`
- (D) `A = diag(−1, −2)`, `B = [1; 1]`, `C = [1  1]`

### Q12 · NAT
`A = diag(−1, −1, −2, −3)` and `B = [1  1  1  1]ᵀ`. The rank of `[B  AB  A²B  A³B]` is ______.

### Q13 · NAT
The controllable canonical form (fourth order, `B = [0 0 0 1]ᵀ`) of `T(s) = (s + 1)(s + 3)/((s + 1)(s + 2)(s + 3)(s + 4))` has an observability matrix `Q_o` of rank ______.

### Q14 · MSQ
Which statements are correct?

- (A) If `(A, B)` is controllable, then `(A − BK, B)` is controllable for every gain row `K`.
- (B) If `(A, C)` is observable, then `(A − BK, C)` is observable for every gain row `K`.
- (C) The controllable canonical form of a transfer function that has a pole–zero cancellation is not observable.
- (D) `(A, B)` is controllable exactly when `rank Q_c` equals `rank A`.

### Q15 · MCQ
A system has `A = [[1, 0], [0, −2]]`, `B = [0; 1]` and `C = [1  1]`. The system is

- (A) asymptotically stable and BIBO stable
- (B) BIBO stable but not asymptotically stable
- (C) asymptotically stable but not BIBO stable
- (D) neither BIBO stable nor asymptotically stable

---

## Part D: Lead, lag, PD and PI controllers

### Q16 · NAT
The lead compensator `(1 + s/2)/(1 + s/18)` has its largest phase lead of ______ degrees (round off to two decimal places).

### Q17 · NAT
The lag compensator `(1 + 10s)/(1 + 100s)` has its largest phase lag at `ω = ______ rad/s` (round off to four decimal places).

### Q18 · MSQ
A unity-feedback loop has `G(s) = 20/(s(s + 2))`. A lead compensator `(1 + 0.3029s)/(1 + 0.101s)` is put in series, and an amplifier restores the low-frequency gain, so the new loop transfer function is `20(1 + 0.3029s)/(s(s + 2)(1 + 0.101s))`. Which statements are correct?

- (A) The gain crossover frequency rises.
- (B) The closed-loop 3 dB bandwidth rises.
- (C) The velocity-error constant `K_v` rises.
- (D) Adding a lead compensator always raises the phase margin of a loop.

### Q19 · NAT
A unity-feedback loop has `G(s) = 25/(s(s + 2))`. A PD controller `1 + 0.2s` is put in series with the plant. The damping ratio of the closed loop (of its poles) is ______ (round off to two decimal places).

### Q20 · MCQ
The plant is `1/(s(s + 2))` with unity feedback. Which controller makes the closed loop **stable** and gives **zero** steady-state error to a unit ramp input?

- (A) proportional, `G_c = 10`
- (B) integral, `G_c = 1/s`
- (C) proportional–integral, `G_c = 4(1 + 1/s)`
- (D) proportional–derivative, `G_c = 10(1 + 0.5s)`

---

## Score yourself

<details>
<summary><b>Answer key (open after you finish all 20)</b></summary>

| Q | Answer | Q | Answer |
|---|---|---|---|
| 1 | 0.67 (range 0.66 to 0.68) | 11 | D |
| 2 | A | 12 | 3 (range 3 to 3) |
| 3 | -5 (range -5 to -5) | 13 | 2 (range 2 to 2) |
| 4 | A, B, D | 14 | A, C |
| 5 | 0.600 (range 0.599 to 0.601) | 15 | B |
| 6 | D | 16 | 53.13 (range 53.12 to 53.14) |
| 7 | 0.35 (range 0.34 to 0.36) | 17 | 0.0316 (range 0.0315 to 0.0317) |
| 8 | A, D | 18 | A, B |
| 9 | A | 19 | 0.70 (range 0.69 to 0.71) |
| 10 | 1 (range 1 to 1) | 20 | C |

**How to read your score**

| Score | What to do |
|---|---|
| 17–20 | You are ready for Day 20 (the combined Networks, Signals and Control test). |
| 13–16 | Re-read the "Review" section for each question you missed, then redo only those questions tomorrow. |
| 12 or less | Re-read §1–§9 of the Day 19 note, redo the worked examples with the solution covered, then retake this set after 24 hours. |

Keep a note of **why** each miss happened: `CB` read as the DC gain, the last row of the canonical form reversed, a zero read from `A`, `e^{At}` taken entry by entry, `φ(t₁ + t₂)` written as a sum, Gilbert's test used with a repeated eigenvalue, the rank compared with `rank A` instead of `n`, BIBO stability taken for asymptotic stability, `atan` used where `asin` belongs in the lead formula, the amplifier gain `1/α` forgotten, or an integrator added to a type-1 second-order loop.

</details>

## Solutions

<details>
<summary><b>Q1 · The DC gain from A, B, C</b></summary>

**Answer: 0.67.**

`A` has eigenvalues `−2` and `−3`, so the model is stable and the steady-state step response is the DC gain `T(0) = −CA⁻¹B`. The `2 × 2` shortcut gives `tr A = −5`, `det A = 6`, `CB = [4  1][0; 1] = 1` and `C adj(A) B = [4  1][−1; 0] = −4` (with `adj(A) = [[−5, −1], [6, 0]]`), so `T(s) = (s + 4)/(s² + 5s + 6)` and **`T(0) = 4/6 = 0.667`**. The verifier recovers the same `T(s)` from `C(sI − A)⁻¹B` and the same DC gain from `−CA⁻¹B`. The slips: reading `CB = 1` as the DC gain, and stopping at the numerator's constant term `4` without dividing by `det A = 6`.

*Review:* §3.1.
</details>

<details>
<summary><b>Q2 · The controllable canonical form</b></summary>

**Answer: A.**

`T(s) = (s + 2)/(s³ + 4s² + 5s + 6)` has `a₀ = 6`, `a₁ = 5`, `a₂ = 4` and `b₀ = 2`, `b₁ = 1`, `b₂ = 0`. The controllable canonical form has ones on the superdiagonal, the last row `[−a₀, −a₁, −a₂] = [−6, −5, −4]` **from the left**, and `C = [b₀  b₁  b₂] = [2  1  0]`: that is (A). The verifier computes `C(sI − A)⁻¹B` for all four options: (A) gives `(s + 2)/(s³ + 4s² + 5s + 6)`. (B) has the last row reversed and realises `(s + 2)/(s³ + 6s² + 5s + 4)`. (C) swaps the numerator coefficients: `(2s + 1)/(s³ + 4s² + 5s + 6)`. (D) reverses `C`: `(2s² + s)/(s³ + 4s² + 5s + 6)`. The same pattern decides 2019 Q33.

*Review:* §2.1.
</details>

<details>
<summary><b>Q3 · A zero comes from B and C, not from A</b></summary>

**Answer: −5.**

`A` is triangular, so its eigenvalues `−1` and `−3` are the **poles**; the zero is not in `A`. The `2 × 2` shortcut: `tr A = −4`, `det A = 3`, `CB = 1`, `adj(A) = [[−3, −2], [0, −1]]`, `adj(A)B = [−5; −1]` and `C adj(A) B = −5`, so `T(s) = (s + 5)/(s² + 4s + 3) = (s + 5)/((s + 1)(s + 3))`: **the zero is at `s = −5`**. The slips: reading a zero off `A` (`−1` or `−3`), or giving `+5`, the constant of `s + 5`, instead of its root.

*Review:* §3.1.
</details>

<details>
<summary><b>Q4 · What a similarity transformation keeps</b></summary>

**Answer: A, B, D.**

`Ā = P⁻¹AP` is similar to `A`, so it has the same eigenvalues: (A) is true. `C̄(sI − Ā)⁻¹B̄ = CP(sI − P⁻¹AP)⁻¹P⁻¹B = C(sI − A)⁻¹B`: the transfer function is unchanged, (B) is true. `Q̄_c = P⁻¹Q_c` has the same rank as `Q_c`, so (D) is true. `B̄ = P⁻¹B` is a different matrix for a generic `P`: (C) is false. The verifier tests all four statements on 50 random third-order systems with random invertible `P`.

*Review:* §3.2.
</details>

<details>
<summary><b>Q5 · One entry of e^{At}</b></summary>

**Answer: 0.600.**

`sI − A = [[s, −1], [2, s + 3]]` and `|sI − A| = (s + 1)(s + 2)`, so the (1,1) entry of `(sI − A)⁻¹` is `(s + 3)/((s + 1)(s + 2)) = 2/(s + 1) − 1/(s + 2)` and `φ₁₁(t) = 2e^{−t} − e^{−2t}`. At `t = 1`: `0.7358 − 0.1353 = 0.6004`. (Check: `φ₁₁(0) = 2 − 1 = 1`.) The slips: exponentiating the entries one by one (`e^{a₁₁t} = e^0 = 1`), which is true only for a diagonal `A`, and using the entries of the last row, `−2` and `−3`, as the exponents instead of the eigenvalues `−1` and `−2`.

*Review:* §4.1, Ex 4.
</details>

<details>
<summary><b>Q6 · Which matrix is not a state-transition matrix</b></summary>

**Answer: D.**

A state-transition matrix satisfies `φ(0) = I` and `φ(t₁ + t₂) = φ(t₁)φ(t₂)`, and it is `e^{At}` with `A = φ̇(0)`. Reading `A` off each option at `t = 0` gives (A) `diag(−1, −2)`, (B) `[[0, 2], [−2, 0]]` (eigenvalues `±2j`: a rotation) and (C) `[[0, 3], [0, 0]]` (nilpotent, `A² = 0`, so `e^{At} = I + At`), and each reproduces its option exactly. For (D), `φ̇(0) = [[−1, 1], [0, −1]]`, whose exponential is `e^{−t}[[1, t], [0, 1]]`: the off-diagonal entry should be `te^{−t}`, not `t`. Directly: `φ(1)φ(1)` has (1,2) entry `2e^{−1} = 0.736`, while `φ(2)` has `2`. The slip: (D) looks like the Jordan block `[[e^{−t}, te^{−t}], [0, e^{−t}]]`, and only the missing factor `e^{−t}` gives it away.

*Review:* §4.2.
</details>

<details>
<summary><b>Q7 · The time to reach a level</b></summary>

**Answer: 0.35.**

With `u = 1` the equation is `ẋ = −2x + 4`, whose state moves from `3` towards `x(∞) = −A⁻¹Bu = 4/2 = 2`: `x(t) = 2 + (3 − 2)e^{−2t} = 2 + e^{−2t}`. Setting `2 + e^{−2t} = 2.5` gives `e^{−2t} = 0.5`, so **`t = ln 2/2 = 0.3466 s`** (a simulation of the equation crosses `2.5` at the same instant). The slips: dropping the forced part and solving `3e^{−2t} = 2.5`, which gives `ln(1.2)/2 = 0.0912 s`; and giving the time constant `0.5 s`.

*Review:* §5.1.
</details>

<details>
<summary><b>Q8 · Four properties of e^{At}</b></summary>

**Answer: A, D.**

(A) is true: `e^{At}e^{−At} = I`, so the inverse of `φ(t)` is `φ(−t)`. (B) is false: the exponential turns a **sum** of times into a **product**, `φ(t₁ + t₂) = φ(t₁)φ(t₂)`. (C) is false: `e^{(A+B)t} = e^{At}e^{Bt}` holds only when `AB = BA`. (D) is true: the eigenvalues of `φ(t)` are `e^{λ_i t}`, whose product is `e^{tr(A)t}`. The verifier tests all four on a random `3 × 3` pair: (A) and (D) hold to `10⁻⁹`, (B) and (C) fail.

*Review:* §4.2.
</details>

<details>
<summary><b>Q9 · The modal solution</b></summary>

**Answer: A.**

`A = [[−2, 1], [1, −2]]` has eigenvalues `−1` (eigenvector `[1; 1]`) and `−3` (eigenvector `[1; −1]`). Write `x(0) = [3; 1] = α₁[1; 1] + α₂[1; −1]`: `α₁ + α₂ = 3` and `α₁ − α₂ = 1`, so `α₁ = 2` and `α₂ = 1`. Then `x(t) = 2e^{−t}[1; 1] + e^{−3t}[1; −1]`, and **`x₂(t) = 2e^{−t} − e^{−3t}`**: (A). (B) is `x₁(t)`, the other component; (C) swaps the two weights; (D) uses the diagonal entry `−2` of `A` as if it were a rate. The verifier compares each option with `e^{At}x(0)` at `t = 0.4`.

*Review:* §5.2.
</details>

<details>
<summary><b>Q10 · The parameter value that loses controllability</b></summary>

**Answer: 1.**

`AB = [k; 2 − k]`, so `Q_c = [B  AB] = [[1, k], [k, 2 − k]]` and `det Q_c = (2 − k) − k² = −(k − 1)(k + 2)`. It is zero at `k = 1` and at `k = −2`; the positive value is **`k = 1`**. At these values `B` is an eigenvector of `A` (`[1; 1]` for `λ = 1` and `[1; −2]` for `λ = −2`), so the input can only push the state along one eigenvector and never reaches the other mode. The slips: the root `k = −2` (it is not positive), or an arithmetic sign slip in the determinant.

*Review:* §6.2.
</details>

<details>
<summary><b>Q11 · Which model is controllable and observable</b></summary>

**Answer: D.**

In a diagonal model with **distinct** eigenvalues the tests are on the rows of `B` and the columns of `C`. (A) `B = [1; 0]` has a zero row: the mode `−2` is uncontrollable (the model is observable but not controllable). (B) `C = [0  1]` has a zero column: the mode `−1` is unobservable (controllable but not observable). (C) has a **repeated** eigenvalue, so the test does not apply, and both states obey the same equation with the same input: `rank Q_c = 1` and `rank Q_o = 1`, neither. (D) has no zero row and no zero column: the exact ranks are 2 and 2. This is the trap of 2021 Q33.

*Review:* §6.4.
</details>

<details>
<summary><b>Q12 · rank Q_c with a repeated eigenvalue</b></summary>

**Answer: 3.**

For a diagonal `A`, `[B  AB  A²B  A³B]` has one row per state, `b_i[1, λ_i, λ_i², λ_i³]`. The two states with `λ = −1` give **identical rows**, so the four rows span at most three directions, and the three distinct eigenvalues `−1, −2, −3` give independent (Vandermonde) rows: the rank is **3**. The exact integer computation agrees. The slip: counting the states (4), which is what "no zero row in `B`" suggests and what the repeated eigenvalue forbids.

*Review:* §6.4.
</details>

<details>
<summary><b>Q13 · rank Q_o after a cancellation</b></summary>

**Answer: 2.**

The factor `(s + 1)(s + 3)` cancels: `T(s) = 1/((s + 2)(s + 4))`, a transfer function of order 2. A controllable canonical form is always controllable (`rank Q_c = 4`) and is observable only when nothing cancels, so here the observable part has dimension equal to the order of the reduced transfer function: **`rank Q_o = 2`** (the exact integer rank of the fourth-order companion model). The slips: answering 4 (believing that "a canonical form is observable"), or 3 (counting one cancellation instead of two).

*Review:* §6.5.
</details>

<details>
<summary><b>Q14 · State feedback and the canonical forms</b></summary>

**Answer: A, C.**

(A) is true: `rank Q_c(A − BK, B) = rank Q_c(A, B)` for every `K` (exact ranks on 25 random systems here and 150 in the note): feedback can move the poles but never destroys controllability. (B) is false: on the canonical form of `(2s + 1)/(s² + 3s + 2)` (observable) the gain `K = [0.5  2.5]` moves the poles to `−0.5` and `−5`, so the new pole cancels the zero at `−0.5` and `rank Q_o` falls to 1 (Ex 7). (C) is true (Q13). (D) is false: the double integrator `A = [[0, 1], [0, 0]]`, `B = [0; 1]` is controllable (`rank Q_c = 2`) but `rank A = 1`; the test compares with `n`, and the handbook's statement that compares with the rank of `A` is a misprint.

*Review:* §6.2, §6.5, §6.6.
</details>

<details>
<summary><b>Q15 · Internal against BIBO stability</b></summary>

**Answer: B.**

The mode `+1` has `B₁ = 0`: the input never reaches it, so it is missing from the transfer function `T(s) = 1/(s + 2)`, which is BIBO stable. But `A` has the eigenvalue `+1`, so the model is **not** asymptotically stable: that mode is observable (`C₁ = 1`), and with `u = 0` and `x(0) = [1; 0]` the output is `e^{t}`, which grows. That is (B). (A) would need every eigenvalue in the left half-plane. (C) is impossible: asymptotic stability always implies BIBO stability. (D) is wrong because `T(s)` is BIBO stable.

*Review:* §5.4.
</details>

<details>
<summary><b>Q16 · The maximum phase lead</b></summary>

**Answer: 53.13.**

The zero is at `2` and the pole at `18`, so `α = 2/18 = 1/9` (with `T = 1/2`) and `sin φ_m = (1 − α)/(1 + α) = (8/9)/(10/9) = 0.8`: **`φ_m = 53.13°`**, at `ω_m = √(2 × 18) = 6 rad/s`, the geometric mean of the corners. A numerical search of the phase of `(1 + s/2)/(1 + s/18)` finds the same maximum at the same frequency. The slip: taking `atan(0.8) = 38.66°`. The ratio `(1 − α)/(1 + α)` is a **sine**; the tangent form is `atan((1 − α)/(2√α)) = atan(4/3) = 53.13°`.

*Review:* §7.2.
</details>

<details>
<summary><b>Q17 · The frequency of the maximum lag</b></summary>

**Answer: 0.0316.**

`(1 + 10s)/(1 + 100s)` is a lag with `T = 10` and `β = 10`: its zero is at `1/T = 0.1 rad/s` and its pole at `1/(βT) = 0.01 rad/s`. The largest lag is at the geometric mean of the two corners, **`ω_m = 1/(T√β) = 1/(10√10) = √(0.01 × 0.1) = 0.0316 rad/s`**, and it equals `−asin((β − 1)/(β + 1)) = −asin(9/11) = −54.9°` (a numerical search agrees). The slips: giving the zero corner `0.1`, the pole corner `0.01`, or the arithmetic mean `0.055`.

*Review:* §7.3.
</details>

<details>
<summary><b>Q18 · What a lead does, and what it does not</b></summary>

**Answer: A, B.**

This is Ex 8. The plain loop has `ω_gc = 4.25 rad/s`, `PM = 25.2°` and a closed-loop bandwidth of `6.70 rad/s`. With the lead (`α = 1/3`, `ω_m = 5.72 rad/s`) the crossover moves out to `5.72 rad/s` (A is true), the bandwidth rises to `9.32 rad/s` (B is true) and the phase margin to `49.3°`. (C) is false: the amplifier restores the DC gain, so `K_v = 10` before and after (the passive network alone would give `10α = 3.33`). (D) is false: a lead adds phase only around `ω_m`, and it raises the gain above its corner, which pushes the crossover out to where the plant's own phase may be much worse. Counter-example: `0.5/(s(s + 1)(s/3 + 1)³)` has `PM = 40.94°`; with the lead `(1 + 10s)/(1 + 2s)` the crossover moves from `0.443` to `1.193 rad/s` and the phase margin **falls to `−7.12°`**.

*Review:* §7.4, Ex 8.
</details>

<details>
<summary><b>Q19 · The damping with a PD controller</b></summary>

**Answer: 0.70.**

`25/(s(s + 2))` has `ω_n = 5` and `2ζω_n = 2`, so `ζ = 0.2`. With `1 + 0.2s` in series the loop is `25(1 + 0.2s)/(s(s + 2))` and the closed-loop polynomial is `s² + 2s + 25 + 5s = s² + 7s + 25`: `ω_n = 5` is unchanged and `2ζ'ω_n = 7`, so **`ζ' = 0.7`** (equivalently `ζ' = ζ + T_dω_n/2 = 0.2 + 0.2 × 5/2`). The closed loop also has a zero at `−5`, so the step response overshoots `11.2 %`, more than the `4.6 %` of a pure `ζ = 0.7` system (Ex 10); the question asks for the damping of the poles. The slips: `0.2` (believing that the PD does not change `ζ`) and `ζ + T_dω_n = 1.2` (forgetting the factor `1/2`).

*Review:* §8, Ex 10.
</details>

<details>
<summary><b>Q20 · Which controller gives zero ramp error</b></summary>

**Answer: C.**

Zero error to a ramp needs a loop of **type 2** and a **stable** closed loop. (A) `K_p = 10` gives `10/(s(s + 2))`: type 1, `K_v = 5`, ramp error `0.2`. (B) `G_c = 1/s` gives `1/(s²(s + 2))`, type 2, but the closed-loop polynomial `s³ + 2s² + 1` has no `s` term: **unstable**. (C) `4(1 + 1/s)` gives `4(s + 1)/(s²(s + 2))`, type 2, with closed-loop polynomial `s³ + 2s² + 4s + 4`, stable (Routh: `2 × 4 > 4`), and the measured ramp error is `0`. (D) `10(1 + 0.5s) = 5(s + 2)` cancels the plant pole and leaves `5/s`: type 1, stable, ramp error `0.2`. The PI on a plant with an integrator is stable only for `T_i > 1/2` at this gain: `s³ + 2s² + 4s + 4/T_i` needs `8 > 4/T_i`.

*Review:* §8.
</details>
