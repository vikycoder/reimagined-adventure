# Day 19 — Control Systems VI: State Space, Compensators and PID

**Covers:** the **state-space model** `ẋ = Ax + Bu`, `y = Cx + Du` (state, order, state models of RLC circuits) · **realisations** of a transfer function (controllable, observable, diagonal and Jordan canonical forms; the signal-flow graph) · `T(s) = C(sI − A)⁻¹B + D`, **poles and eigenvalues**, **similarity transformations** · the **state-transition matrix** `e^{At}` (five ways to find it, its properties) · the **solution of the state equation** (zero-input and zero-state parts, the modal form, stability from the eigenvalues, BIBO against internal stability) · **controllability and observability** (Kalman rank tests, the Hautus test, Gramians, the diagonal and Jordan-form tests, pole–zero cancellation, state feedback) · the **lead, lag and lag–lead compensators** (the networks, maximum phase, two design examples) · the **P, I, D, PI, PD and PID controllers** · the **state model of a mass–spring–damper** and the two analogies · the handbook's misprints
**Matches:** Day 19 of `03_Study_Plans/20_Day_Plan_Networks_Signals_Control.md` (Gate-O-Pedia pp. 4.68 – 4.81)
**Time:** about 7 hours
**Companion:** `Day19_Conceptual_Questions.md` (20 GATE-style conceptual questions with solutions)
**Needs from earlier days:** Day 14 (transfer function, the mass–spring–damper and the two analogies, Mason's formula), Day 15 (`ζ` and `ω_n`), Day 16 (error constants, the Routh array), Day 17 (poles and the root locus), Day 18 (Bode plots and the margins: the compensators of §7 are designed on them).

> **Why this day matters.** State space has **seven past-year questions, 13 marks** (2019 – 2026): **2019 Q33** (which `A` and `C` give `1/(s³ + 3s² + 2s + 1)`), **2021 Q33** (an RLC circuit with the inductor current and the capacitor voltage as states: controllable? observable?), **2023 Q43** (the solution of `ẋ = Ax` from eigenvalues and eigenvectors), **2024 Q53** (MSQ: which state models have the same transfer function), **2025 Q53** (MSQ: bounded inputs and a three-state system), **2026 Q11** (read `A` off a given solution) and **2026 Q41** (the transfer function of a given `A`, `B`, `C`). Each is a two-minute question if you know one shortcut: the companion-matrix pattern, `det(sI − A)` and `C adj(A) B` for a `2 × 2`, a modal decomposition, or `rank [B AB]`. My sweep of the 2019 – 2026 papers found **no question on lead, lag or PID**, although the syllabus lists "compensators, PID controller"; §7 and §8 are there for the syllabus and for the concept questions. Three slips to watch for: **the wrong canonical form** (the last row of `A` is `−a₀ … −a_{n−1}` from the left, never reversed, and `C` takes the numerator coefficients from low to high powers), **Gilbert's diagonal test used when an eigenvalue is repeated** (2021 Q33) and **BIBO stability confused with internal stability** (2025 Q53). The one earlier state-space question, 2020 Q30 (the state equation of an RLC circuit), is solved on Networks Day 3.

Every number in this note is re-checked by `tools/verify_day19.py` (326 checks). **Nothing is taken from the rules it is meant to test.** The canonical forms reproduce the transfer function on 300 random transfer functions of order 1 to 5 (600 realisations), the diagonal form on 200 more with distinct poles, the Jordan form in exact arithmetic, and Mason's formula on the signal-flow graph of the canonical form on 40 random cases; `C(sI − A)⁻¹B + D` is compared with an exact symbolic computation on 80 systems, the `2 × 2` shortcut on 200, and the similarity invariants on 200; `e^{At}` is found five ways (matrix exponential, eigen-decomposition, Cayley–Hamilton, power series, inverse Laplace transform) and compared on 120 random matrices, and its properties on 100; the solution of the state equation is compared with **numerical integration** on 48 random systems (step, sine, exponential and ramp inputs), the modal solution on 200 random `2 × 2` matrices and the stability rule on 264; the **Kalman rank tests are computed in exact integer arithmetic on 400 random systems** (184 controllable and 216 not; 195 observable and 205 not) and agree with the **Hautus test** (352 of them) and with the **Gramian test** (all 400); Gilbert's diagonal test on 300, the Jordan-block test on 300, the effect of a pole–zero cancellation on 300, state feedback on 150 and Ackermann's formula on 100; the lead and lag networks are derived by circuit analysis, their extrema checked on 200 random cases each, and both design examples are simulated; the P, I and PD formulas are tested on 100 random second-order loops each (the errors by simulation); and the seven past-year questions are solved **independently of their keys** and then compared with the official key PDFs.

## How to use this note

| Step | What | Time |
|---|---|---|
| 1 | Read §1–§2 (the state model, canonical forms). **Do Ex 1 and Ex 2** | 50 min |
| 2 | Read §3 (transfer function from the state model, similarity). **Do Ex 3** | 25 min |
| 3 | Read §4–§5 (the state-transition matrix, solution of the state equation). **Do Ex 4 and Ex 5** | 70 min |
| 4 | Read §6 (controllability and observability). **Do Ex 6 and Ex 7** | 60 min |
| 5 | Read §7 (lead, lag, lag–lead). **Do Ex 8 and Ex 9** | 60 min |
| 6 | Read §8–§9 (P, I, D, PID; the mass–spring–damper). **Do Ex 10** | 35 min |
| 7 | Do §10: the seven past-year questions. Try each one from the paper first | 40 min |
| 8 | Do §11 practice, then read §12 (mistakes) | 40 min |
| 9 | Take the **20 conceptual questions** (timed), then copy §13 onto your Control formula sheet | 40 min |

---

## 1. The state model

### 1.1 State, input and output

A **state** is a set of variables `x₁(t), …, x_n(t)` that, together with the future input, fixes the future of the system. The **state model** of a linear time-invariant system is a pair of matrix equations

`ẋ = A x + B u`  (state equation)
`y = C x + D u`  (output equation)

with the state `x` (`n × 1`), the input `u` (`r × 1`) and the output `y` (`m × 1`); `A` is `n × n`, `B` is `n × r`, `C` is `m × n` and `D` is `m × r`. The number `n` is the **order** of the model. Here `r = m = 1` (one input, one output) unless a question says otherwise, so `B` is a column, `C` a row and `D` a number.

![The state model as a block diagram: B, a bank of n integrators 1/s, the feedback matrix A, the output matrix C and the direct path D](figures/d19_state_block.png)

The transfer function `C(sI − A)⁻¹B + D` (§3) describes only the input–output behaviour from a zero initial state. The state model also keeps the **internal** variables, so it can describe initial conditions, modes that the input or the output never reaches (§6), and several inputs and outputs (the handbook's MIMO remark, p. 4.69).

**Choosing the states of a circuit.** One state for each independent energy store: a **capacitor voltage** `v_C` (its derivative is `i_C/C`) or an **inductor current** `i_L` (its derivative is `v_L/L`). Write KCL at a capacitor node and KVL around an inductor loop, and eliminate everything else (resistor currents, internal voltages) until each `ẋ` is a combination of the states and the inputs.

### Ex 1 — the series RLC circuit

![A series RLC circuit driven by v_in, with the inductor current i_L and the capacitor voltage v_C as the two states](figures/d19_rlc_circuit.png)

Take `v_C` and `i_L` as the states, `v_in` as the input and `v_C` as the output. The capacitor gives `v̇_C = i_L/C` and the loop gives `L i̇_L = v_in − R i_L − v_C`, so

`A = [[0, 1/C], [−1/L, −R/L]]`, `B = [0; 1/L]`, `C = [1  0]`, `D = 0`.

(The capital `C` in `[1 0]` is the output matrix; the capacitance appears only in `1/C`.) The trace and the determinant are `tr A = −R/L` and `det A = 1/(LC)`, so the characteristic polynomial is `s² + (R/L)s + 1/(LC)`, that is `ω_n² = 1/(LC)` and `2ζω_n = R/L`, and `C(sI − A)⁻¹B = 1/(LCs² + RCs + 1)`. For `R = 3`, `L = 1`, `C = 0.5`:

`A = [[0, 2], [−1, −3]]`, `B = [0; 1]`, `T(s) = 2/(s² + 3s + 2) = 2/((s + 1)(s + 2))`,

and the eigenvalues of `A` are `−1` and `−2`: **the poles of `T` are the eigenvalues of `A`** (§3). The handbook's first example (p. 4.68) is the first-order case: the `RC` circuit with `x = v_C` has `ẋ = −x/(RC) + u/(RC)`, `y = x`, `T(s) = 1/(RCs + 1)`.

**The state model is not unique.** Taking the charge `q = C v_C` in place of `v_C` gives `A_q = [[0, 1], [−1/(LC), −R/L]]`, a different matrix with the same transfer function (verified). §3.2 shows that all such models are related by a similarity transformation.

---

## 2. From a transfer function to a state model

### 2.1 The controllable canonical form (CCF)

Take `T(s) = Y/U = (b_{n−1}s^{n−1} + … + b₁s + b₀)/(sⁿ + a_{n−1}s^{n−1} + … + a₁s + a₀)`. Introduce an intermediate signal `z` with `(sⁿ + a_{n−1}s^{n−1} + … + a₀) Z = U`, so that `Y = (b_{n−1}s^{n−1} + … + b₀) Z`, and take `x₁ = z`, `x₂ = ż`, …, `x_n = z^{(n−1)}`. Then `ẋ₁ = x₂`, …, `ẋ_{n−1} = x_n`, `ẋ_n = −a₀x₁ − a₁x₂ − … − a_{n−1}x_n + u` and `y = b₀x₁ + b₁x₂ + … + b_{n−1}x_n`:

`A = [[0, 1, 0, …, 0], [0, 0, 1, …, 0], …, [−a₀, −a₁, …, −a_{n−1}]]`, `B = [0 … 0 1]ᵀ`, `C = [b₀  b₁  …  b_{n−1}]`.

**Mnemonic.** The last row of `A` is `−a₀ −a₁ … −a_{n−1}` **from the left**, and `C` is `b₀ b₁ … b_{n−1}` **from the left**: both ascend. A numerator of the same degree as the denominator (`b_n ≠ 0`) is divided out first: `D = b_n` and each `b_k` in `C` becomes `b_k − b_n a_k`.

### 2.2 The observable canonical form (OCF), the diagonal form and the Jordan form

- **OCF:** the transpose model `A_o = Aᵀ`, `B_o = Cᵀ`, `C_o = Bᵀ`. The numerator coefficients now sit in `B`, and `C = [0 … 0 1]`. It has the same transfer function (the transpose of a `1 × 1` is itself).
- **Diagonal (parallel) form:** for **distinct** poles expand `T(s) = Σ k_i/(s − p_i)` (plus `D`). Then `A = diag(p₁, …, p_n)`, `B = [1 … 1]ᵀ` and `C = [k₁ … k_n]`; any split `k_i = c_i b_i` between `B` and `C` works (the handbook's `b_i = K_i m_i`, p. 4.70, is right). Each state is a separate first-order lag: a **mode** `e^{p_i t}`.
- **Jordan form:** a pole of multiplicity 3 at `−p` gives `b₁/(s + p)³ + b₂/(s + p)² + b₃/(s + p)`, realised by the **Jordan block** `J = [[−p, 1, 0], [0, −p, 1], [0, 0, −p]]` (ones on the **super**diagonal), with the entry of `B` in its last row equal to 1 and `C = [b₁ b₂ b₃]` for that block. A **diagonal** matrix `diag(−p, −p, −p)` cannot do this: with any `B` and `C` its transfer function has only a *simple* pole at `−p` (verified), because `A = −pI` makes `rank [B AB A²B] = 1`. The handbook's picture on p. 4.70 is of this kind (§15).

### 2.3 The signal-flow graph of the CCF

![The signal-flow graph of a third-order controllable canonical form: three integrators 1/s in a chain, feedback branches −a₂, −a₁, −a₀ and output branches b₂, b₁, b₀](figures/d19_ccf_sfg.png)

The graph has `n` integrators `1/s` in a chain, a feedback branch `−a_k` from each state back to the node `ẋ_n`, and an output branch `b_k` from each state to `y`. Every loop passes through `ẋ_n`, so **all loops touch each other** and every forward path touches every loop: Mason's formula gives `Δ = 1 + a_{n−1}/s + … + a₀/sⁿ` and `Δ_k = 1`. For `n = 3` the forward paths are `b₂/s`, `b₁/s²` and `b₀/s³`, so `T = (b₂s² + b₁s + b₀)/(s³ + a₂s² + a₁s + a₀)` (Day 14, §7). The verifier applies Mason's formula to the graph of 40 random canonical forms and recovers the transfer function each time.

### Ex 2 — three realisations of `T(s) = (2s + 1)/(s² + 3s + 2)`

This is the transfer function of the system `S` of 2024 Q53 (§10). Here `a₀ = 2`, `a₁ = 3`, `b₀ = 1`, `b₁ = 2`.

| Form | `A` | `B` | `C` |
|---|---|---|---|
| Controllable | `[[0, 1], [−2, −3]]` | `[0; 1]` | `[1  2]` |
| Observable | `[[0, −2], [1, −3]]` | `[1; 2]` | `[0  1]` |
| Diagonal | `diag(−1, −2)` | `[1; 1]` | `[−1  3]` |

The diagonal form comes from `T = −1/(s + 1) + 3/(s + 2)` (the residue at `−1` is `(2(−1) + 1)/(−1 + 2) = −1` and at `−2` it is `(2(−2) + 1)/(−2 + 1) = 3`). All three have the characteristic polynomial `s² + 3s + 2` and all three are controllable **and** observable (rank 2, §6), yet their matrices are different: one transfer function has many state models of the same order (§3.2).

**The handbook's controllable canonical form (p. 4.69) prints `B` as all zeros.** With `B = 0` nothing drives the chain and the transfer function is `0` (verified); `B` must end in `1`, as above.

---

## 3. From a state model to a transfer function

### 3.1 The formula

Transform `ẋ = Ax + Bu`, `y = Cx + Du` with `x(0) = 0`: `sX = AX + BU`, so `X = (sI − A)⁻¹BU` and

`T(s) = Y/U = C(sI − A)⁻¹B + D = C adj(sI − A) B / det(sI − A) + D`.

- The denominator is the **characteristic polynomial** `|sI − A|`; its roots are the **eigenvalues of `A`**. The numerator depends on `B` and `C` as well, so **the zeros of `T` depend on `B` and `C`, the eigenvalues on `A` alone**.
- The poles of `T(s)` are eigenvalues of `A`, but **not every eigenvalue is a pole**: a factor that cancels in `C adj(sI − A) B` is missing from `T(s)` (Ex 3, §6).
- `D ≠ 0` exactly when numerator and denominator have the same degree (a direct path from `u` to `y`).
- The **DC gain** is `T(0) = −C A⁻¹ B + D` when `A` is invertible (no eigenvalue at the origin).
- For `n ≥ 3` the Faddeev–LeVerrier recursion builds `adj(sI − A)` from `A` without any determinant; the verifier uses it and compares it with an exact symbolic inverse on 80 random systems.

**The `2 × 2` shortcut.** For `A = [[a, b], [c, d]]` one has `adj(sI − A) = sI − adj(A)` with `adj(A) = [[d, −b], [−c, a]]`, so (with `D = 0`)

`T(s) = ((CB) s − C adj(A) B) / (s² − tr(A) s + det(A))`.

Four numbers do it: `tr A`, `det A`, `CB` and `C adj(A) B` (tested on 200 random systems). It solves 2024 Q53 and 2026 Q41 in §10 without an inverse.

### Ex 3 — two states, one pole

`A = [[−1, 0], [0, −1]]`, `B = [1; 1]`, `C = [0  1]` (this is the model of 2021 Q33, §10). Since `(sI − A)⁻¹ = I/(s + 1)`,

`T(s) = CB/(s + 1) = 1/(s + 1)`, while `det(sI − A) = (s + 1)²`.

The model has **order 2**, the transfer function **order 1**: `(s + 1)/(s + 1)²` has lost a factor. One of the two modes is invisible in the input–output description; §6 shows that such a mode is uncontrollable, unobservable, or both.

### 3.2 Similarity transformations

A change of state `x = Pz` (`P` invertible) gives

`Ā = P⁻¹AP`, `B̄ = P⁻¹B`, `C̄ = CP`, `D̄ = D`.

| Unchanged | Changed |
|---|---|
| eigenvalues, characteristic polynomial, stability | the entries of `A`, `B` and `C` |
| `T(s)` and the Markov parameters `CAᵏB` (they generate the impulse response) | the matrices `Q_c → P⁻¹Q_c` and `Q_o → Q_o P` |
| the **ranks** of `Q_c` and `Q_o`: controllability and observability | |

(All tested on 200 random systems and random invertible `P`.) **Diagonalisation** is the useful case: if `A` has `n` independent eigenvectors `v_i`, then `P = V = [v₁ … v_n]` gives `V⁻¹AV = diag(λ₁, …, λ_n)`. The new `B̄ = V⁻¹B` and `C̄ = CV` show how strongly the input drives each mode and the output reads it (§6.4). Two models with the same `T(s)` and the same order are similar when both are controllable and observable (Ex 2); a model with hidden modes is not similar to a smaller one, since the order differs.

---

## 4. The state-transition matrix

### 4.1 Definition and five ways to find it

For `ẋ = Ax`, `x(0) = x₀`, the solution is `x(t) = φ(t) x₀`, where the **state-transition matrix** (STM) is

`φ(t) = e^{At} = I + At + A²t²/2! + …  = L⁻¹{(sI − A)⁻¹}`.

| Route | Formula | Best for |
|---|---|---|
| Laplace | `φ(t) = L⁻¹{(sI − A)⁻¹}` | `2 × 2` and `3 × 3` by hand (the handbook's method) |
| Eigen-decomposition | `φ = V e^{Λt} V⁻¹` | distinct eigenvalues |
| Cayley–Hamilton | `e^{At} = α₀(t)I + α₁(t)A + …` (`n` terms), with `e^{λ_i t} = α₀ + α₁λ_i + …` for every eigenvalue | no matrix inverse; for a double eigenvalue also differentiate with respect to `λ` |
| Jordan form | a block `[[λ, 1], [0, λ]]` gives `e^{λt}[[1, t], [0, 1]]` | repeated eigenvalues |
| Power series | `Σ (At)ᵏ/k!` | nilpotent `A`: the series stops |

The verifier compares the matrix exponential, the eigen-decomposition, Cayley–Hamilton (`2 × 2`) and the power series on 120 random matrices, and the inverse Laplace transform on the worked example.

### Ex 4 — the STM of `A = [[0, 1], [−2, −3]]`

**Laplace.** `sI − A = [[s, −1], [2, s + 3]]` and `|sI − A| = s² + 3s + 2 = (s + 1)(s + 2)`, so

`(sI − A)⁻¹ = 1/((s + 1)(s + 2)) · [[s + 3, 1], [−2, s]]`.

Partial fractions: `(s + 3)/((s + 1)(s + 2)) = 2/(s + 1) − 1/(s + 2)`, `1/((s + 1)(s + 2)) = 1/(s + 1) − 1/(s + 2)`, `−2/(…) = −2/(s + 1) + 2/(s + 2)` and `s/(…) = −1/(s + 1) + 2/(s + 2)`. Hence

`φ(t) = [[2e^{−t} − e^{−2t}, e^{−t} − e^{−2t}], [−2e^{−t} + 2e^{−2t}, −e^{−t} + 2e^{−2t}]]`.

Check: `φ(0) = I` and `φ̇(0) = [[0, 1], [−2, −3]] = A`.

**Cayley–Hamilton** (no inverse). `e^{At} = α₀I + α₁A` with `α₀ − α₁ = e^{−t}` (for `λ = −1`) and `α₀ − 2α₁ = e^{−2t}` (for `λ = −2`): `α₁ = e^{−t} − e^{−2t}` and `α₀ = 2e^{−t} − e^{−2t}`. The four entries follow at once: `φ₁₁ = α₀`, `φ₁₂ = α₁`, `φ₂₁ = −2α₁`, `φ₂₂ = α₀ − 3α₁`.

**Eigenvectors.** `λ = −1` has `v₁ = [1; −1]` and `λ = −2` has `v₂ = [1; −2]`; `V = [[1, 1], [−1, −2]]`, `V⁻¹ = [[2, 1], [−1, −1]]`, and `V diag(e^{−t}, e^{−2t}) V⁻¹` is the same matrix (all three routes verified at three instants).

![Left: the four entries of the state-transition matrix of the example matrix A against time; right: the phase plane with the two eigenvector lines and the trajectory from the initial state (1, 0)](figures/d19_stm_phase.png)

Every entry is a mix of the two modes `e^{−t}` and `e^{−2t}`. In the phase plane a state that starts **on an eigenvector stays on it** and shrinks along the line; every other trajectory bends towards the slow mode (`λ = −1`) because the fast mode dies first.

### 4.2 Properties

1. `φ(0) = I`.
2. `φ̇(t) = Aφ(t) = φ(t)A`, so `A = φ̇(0)`.
3. `φ⁻¹(t) = φ(−t)`: the matrix that runs time backwards.
4. `φ(t₁ + t₂) = φ(t₁) φ(t₂)` (the handbook, p. 4.71, prints `φ₁(t) φ₂(t)` here).
5. `φ(t)ᵏ = φ(kt)`.
6. `det φ(t) = e^{tr(A) t}`, and the eigenvalues of `φ(t)` are `e^{λ_i t}`.
7. `e^{(A + B)t} = e^{At} e^{Bt}` **only if `AB = BA`** (it fails for general `A`, `B`).

All seven are tested on random matrices (100 for the group, and a non-commuting and a commuting pair). **Not a property:** `φ(t₁ + t₂) = φ(t₁) + φ(t₂)`. The exponential turns sums into products, never into sums (Q8).

**Is this matrix an STM?** A differentiable `φ(t)` with `φ(0) = I` and `φ(t₁ + t₂) = φ(t₁)φ(t₂)` is `e^{At}` with `A = φ̇(0)`; a candidate that fails either condition is not a state-transition matrix (Q6).

### 4.3 Matrices worth remembering

| `A` | `e^{At}` |
|---|---|
| `[[0, 1], [0, 0]]` (double integrator) | `[[1, t], [0, 1]]` (the series stops: `A² = 0`) |
| `[[0, ω], [−ω, 0]]` (eigenvalues `±jω`) | `[[cos ωt, sin ωt], [−sin ωt, cos ωt]]`: a rotation, bounded |
| `[[λ, 1], [0, λ]]` (Jordan block) | `e^{λt} [[1, t], [0, 1]]` |
| `diag(λ₁, λ₂)` | `diag(e^{λ₁t}, e^{λ₂t})` |

(Each compared with the matrix exponential at two instants.)

---

## 5. The solution of the state equation

### 5.1 Zero-input plus zero-state

`x(t) = φ(t) x(0) + ∫₀ᵗ φ(t − τ) B u(τ) dτ`,  `y(t) = C x(t) + D u(t)`.

In the s-domain, `X(s) = (sI − A)⁻¹ x(0) + (sI − A)⁻¹ B U(s)`. The first term is the **zero-input response** (driven by the initial state alone), the second the **zero-state response** (driven by the input alone). The zero-state output is the output of `T(s)`: `Y_zs = T(s)U(s)`. The verifier integrates `ẋ = Ax + Bu` numerically on 48 random systems with step, sine, exponential and ramp inputs and compares with the formula, and compares the zero-state output with `T(s)` on 40 more. For a stable `A` and a constant input `u`, the state settles at `x(∞) = −A⁻¹B u` (put `ẋ = 0`).

### Ex 5 — the worked example

`A = [[0, 1], [−2, −3]]`, `B = [0; 1]`, `x(0) = [1; 0]`, `u = 1` (a unit step).

- **Zero-input part** (the first column of `φ`): `[2e^{−t} − e^{−2t}; −2e^{−t} + 2e^{−2t}]`.
- **Zero-state part.** `(sI − A)⁻¹B/s = [1; s]/(s(s + 1)(s + 2))`, so `x₁ = 1/(s(s + 1)(s + 2)) → 0.5 − e^{−t} + 0.5e^{−2t}` and `x₂ = 1/((s + 1)(s + 2)) → e^{−t} − e^{−2t}`.
- **Total:** `x₁ = 0.5 + e^{−t} − 0.5e^{−2t}`, `x₂ = −e^{−t} + e^{−2t}`, and `x(∞) = [0.5, 0] = −A⁻¹B` (as it must be: `A⁻¹ = [[−1.5, −0.5], [1, 0]]` and `−A⁻¹B = [0.5; 0]`).

The verifier checks both functions against numerical integration at five instants and against the inverse Laplace transform of `(sI − A)⁻¹[x(0) + B/s]`.

### 5.2 The modal form (2023 Q43)

If `A` has **distinct** eigenvalues `λ_i` with eigenvectors `v_i`, write `x(0) = Σ α_i v_i` (`α = V⁻¹x(0)`). Then

`x(t) = Σ α_i e^{λ_i t} v_i`.

Why: `x = e^{λt} v` satisfies `ẋ = λ e^{λt} v` and `Ax = e^{λt} Av`, which agree exactly when `Av = λv`; sums of solutions are solutions, and the `α_i` are fixed by `x(0)`. Each modal component stays on **its own eigenvector** and shrinks or grows at **its own rate**. The exponent must be exactly `λ_i t`: a term `e^{2λ_i t} v_i` would need `A v_i = 2λ_i v_i`, which is false (the verifier tests `k = 2, 3, 4` on random matrices: 1,200 residual checks, every one non-zero). The formula holds for complex eigenvalues too (tested on 200 random `2 × 2` matrices, real or complex spectra).

*Worked:* for the `A` of Ex 4, `x(0) = [1; 0] = 2v₁ − v₂`, so `x(t) = 2e^{−t}[1; −1] − e^{−2t}[1; −2]`; at `t = 0.5` the weights are `2e^{−0.5} = 1.213` and `−e^{−1} = −0.368`, giving `x = [0.845, −0.477]`. The picture is in §10 (2023 Q43).

### 5.3 Stability from the eigenvalues

| Eigenvalues of `A` | `e^{At}` | Name |
|---|---|---|
| all `Re λ < 0` | `→ 0` | asymptotically stable |
| `Re λ ≤ 0`, and every eigenvalue **on the `jω` axis is simple** (no Jordan block of size ≥ 2) | bounded, does not decay | marginally stable |
| some `Re λ > 0`, **or** a repeated `jω`-axis eigenvalue in a Jordan block | grows | unstable |

Checked on examples: `diag(0, −1)` is bounded; `[[0, ω], [−ω, 0]]` (eigenvalues `±jω`) is bounded; `[[0, 1], [0, 0]]` grows like `t`; `A = 0` (also a double eigenvalue at `0`, but diagonal) gives `e^{At} = I`, bounded. So **"a repeated eigenvalue on the axis is unstable" is true only for a Jordan block.** On 264 random matrices, `max Re λ < 0` held exactly when `e^{At} → 0`. In this note "stable" for a state model means **asymptotically stable**: all eigenvalues in the open left half-plane.

### 5.4 Internal stability against BIBO stability

| | Condition | What it guarantees |
|---|---|---|
| **Asymptotic (internal) stability** | every eigenvalue of `A` has `Re λ < 0` | the state decays from **every** initial state when `u = 0` |
| **BIBO stability** | every pole of `T(s)` has `Re < 0` | every bounded input gives a bounded output from a **zero** initial state |

Asymptotic stability implies BIBO stability. The converse fails when an eigenvalue with `Re λ ≥ 0` is **not a pole**. Example (Q15): `A = diag(1, −2)`, `B = [0; 1]`, `C = [1  1]` gives `T(s) = 1/(s + 2)`, which is BIBO stable. But the mode `e^{t}` is **uncontrollable** (the input never excites it, so the zero-state output stays bounded) and **observable** (it shows at the output): with `x(0) = [1; 0]` and `u = 0` the output is `e^{t}`, which grows. When the model is controllable **and** observable, every eigenvalue is a pole (§6.5) and the two tests agree. For a bounded-input question on a **diagonal** model (2025 Q53, §10) look mode by mode: a real mode with `λ ≥ 0` that the input reaches grows without bound under a constant input, and a mode with `λ < 0` stays bounded for every bounded input.

---

## 6. Controllability and observability

### 6.1 What they mean

- **Controllable:** for every initial state `x₀` and every target `x₁` there is an input `u(t)` on a finite interval that carries `x(0) = x₀` to `x(T) = x₁`.
- **Observable:** the initial state `x(0)` can be computed from the input and the output over a finite interval.

A mode is **uncontrollable** when no input influences it and **unobservable** when it never reaches the output. Such modes are missing from `T(s)`, because `T(s)` sees only what travels from the input to the output (§3.1).

![Three sets of states reachable at t = 3 with unit-energy inputs: an ellipse for a controllable pair, a line segment for each of two uncontrollable pairs](figures/d19_reachable.png)

The figure shows what "controllable" means. The dots are the states `x(3)` reached from `x(0) = 0` by random inputs of unit energy (`∫u² dt = 1` on `0 ≤ t ≤ 3`); the blue curve is the boundary of all reachable states. **Left:** `A = diag(−1, −2)`, `B = [1; 1]` is controllable, and the reachable states fill an ellipse. **Middle:** `A = diag(−1, −1)`, `B = [1; 1]`: both states obey `ẋ = −x + u` from the same start, so `x₁ = x₂` always and the reachable set is a **line**. **Right:** `B = [1; 0]` never touches `x₂`, and the reachable set is a line on the `x₁` axis. Rank `[B AB]` is 2, 1, 1.

### 6.2 Kalman's rank tests

`Q_c = [B  AB  A²B  …  A^{n−1}B]` and `Q_o = [C; CA; CA²; …; CA^{n−1}]` (the second is stacked).

- **Controllable ⇔ `rank Q_c = n`** (single input: `det Q_c ≠ 0`).
- **Observable ⇔ `rank Q_o = n`** (single output: `det Q_o ≠ 0`).

**Duality.** `(A, B)` is controllable exactly when `(Aᵀ, Bᵀ)` is observable: `Q_o(Aᵀ, Bᵀ) = Q_c(A, B)ᵀ` and `Q_c(Aᵀ, Cᵀ) = Q_o(A, C)ᵀ` (exact, 100 random systems). Every controllability fact has an observability twin, with `B ↔ Cᵀ`.

**The handbook's test (p. 4.73) compares `rank Q_c` with the rank of `A`.** It must be compared with `n`. Two counter-examples, both verified: the double integrator `A = [[0, 1], [0, 0]]`, `B = [0; 1]` has `rank Q_c = 2` (controllable) but `rank A = 1`; and `A = diag(1, 0)`, `B = [1; 0]` has `rank Q_c = 1 = rank A` but is **not** controllable (`n = 2`).

### Ex 6 — one `A` and `B`, two `C`s

`A = [[0, 1], [−2, −3]]`, `B = [0; 1]`. `Q_c = [B  AB] = [[0, 1], [1, −3]]`, `det Q_c = −1`: **controllable**, whatever `C` is.

| `C` | `T(s)` | `CA` | `Q_o` | `det Q_o` | Verdict |
|---|---|---|---|---|---|
| `[1  2]` | `(2s + 1)/((s + 1)(s + 2))` | `[−4, −5]` | `[[1, 2], [−4, −5]]` | `3` | observable |
| `[2  1]` | `(s + 2)/((s + 1)(s + 2)) = 1/(s + 1)` | `[−2, −1]` | `[[2, 1], [−2, −1]]` | `0` (rank 1) | **not observable** |

In the second row the mode that `T(s)` has lost is `e^{−2t}`: its eigenvector `[1; −2]` has `C v = 2 − 2 = 0`, so the output cannot see it.

### 6.3 The Hautus (PBH) test and the Gramians

**Hautus test.** `(A, B)` is controllable ⇔ `rank [λI − A   B] = n` for **every eigenvalue** `λ` of `A`; `(A, C)` is observable ⇔ `rank [λI − A; C] = n` for every eigenvalue. Its advantage is that it says **which** mode fails: an eigenvalue whose right eigenvector `v` has `Cv = 0` is unobservable (the `−2` mode above), and one whose left eigenvector `wᵀ` has `wᵀB = 0` is uncontrollable. It agrees with the Kalman tests on 352 random systems.

**Gramians.** For a stable `A`, `W_c = ∫₀^∞ e^{Aτ} B Bᵀ e^{Aᵀτ} dτ` and `W_o = ∫₀^∞ e^{Aᵀτ} Cᵀ C e^{Aτ} dτ` are **positive definite exactly when** the system is controllable, respectively observable, and singular otherwise (all 400 random systems, with `A` shifted by a multiple of `I` to make it stable, which changes neither `Q_c` nor `Q_o`). For the 2021 Q33 model (`A = −I`, `B = [1; 1]`, `C = [0 1]`): `W_c = [[0.5, 0.5], [0.5, 0.5]]` and `W_o = [[0, 0], [0, 0.5]]`, both singular. (The energy of the output from `x(0)` is `x(0)ᵀ W_o x(0)`, so `x(0) = [1; 0]` gives an output of zero energy.)

### 6.4 Diagonal (Gilbert) and Jordan forms

In a diagonal model every state is a separate first-order lag, driven through its row of `B` and read through its column of `C`.

- **Diagonal `A`, distinct eigenvalues:** controllable ⇔ **no row of `B` is zero**; observable ⇔ **no column of `C` is zero**. (300 random systems: `rank Q_c` equals the number of non-zero rows of `B`, and `rank Q_o` the number of non-zero columns of `C`.)
- **A repeated eigenvalue breaks the test.** `A = diag(−1, −1)` with `B = [1; 1]` has no zero row, yet `rank Q_c = 1`: two identical lags fed by the same input cannot be steered separately. **This is the trap of 2021 Q33.**
- **Jordan form** (one block per eigenvalue): controllable ⇔ the entry of `B` in the **last row** of each block is non-zero; observable ⇔ the entry of `C` in the **first column** of each block is non-zero (300 random cases, blocks of size 2 to 4).
- **Triangular `A`:** the off-diagonal entries of `A` do not decide. `A = [[−1, 1], [0, −2]]` with `B = [1; 0]` is **not** controllable (rank 1), but with `B = [0; 1]` it is (rank 2): `B` decides.

### 6.5 Pole–zero cancellation (one input, one output)

Let `T(s) = N(s)/D(s)` come from an `n`th-order model. The model is controllable **and** observable ⇔ `T(s)` has order `n` (no common factor) ⇔ the model is a **minimal realisation**. On the 400 random systems the reduced transfer function had order `n` exactly for the 95 systems that are controllable and observable, and its denominator was then the characteristic polynomial (every eigenvalue is a pole). If `N` and `D` share a factor of degree `d`:

- the **CCF** stays controllable but has `rank Q_o = n − d`;
- the **OCF** stays observable but has `rank Q_c = n − d`;
- the **Hankel matrix** `[C A^{i+j} B]` has rank `n − d`, the order of the minimal realisation

(300 random transfer functions, exact arithmetic). So **a CCF is observable if and only if `T(s)` has no pole–zero cancellation** (Ex 6, Q13). The handbook's "Method 4" (p. 4.74) is consistent with this: a canonical form `B = [0 … 0 b]ᵀ` is controllable whenever the scale `b ≠ 0`, and the same for `c` in the observable form.

### 6.6 State feedback

With `u = −Kx + r` the matrix `A` becomes `A − BK`.

- **Controllability is unchanged**: `rank Q_c(A − BK, B) = rank Q_c(A, B)` (150 random systems, exact).
- **Pole placement:** the closed-loop poles can be placed anywhere (in conjugate pairs) when `(A, B)` is controllable. For one input, **Ackermann's formula** `K = [0 … 0 1] Q_c⁻¹ φ_d(A)`, where `φ_d(s)` is the desired characteristic polynomial, does it; on 100 random controllable systems the closed-loop polynomial came out exactly as designed.
- **Observability can be lost**: Ex 7.

### Ex 7 — state feedback can hide a mode

The CCF of `(2s + 1)/(s² + 3s + 2)` is observable (`rank Q_o = 2`, Ex 6). Take `K = [0.5  2.5]`. Then `A − BK = [[0, 1], [−2.5, −5.5]]` has the characteristic polynomial `s² + 5.5s + 2.5 = (s + 0.5)(s + 5)`, and the closed-loop transfer function is `(2s + 1)/((s + 0.5)(s + 5)) = 2/(s + 5)`: the new pole at `−0.5` has landed on the zero at `−0.5` and cancelled it. `rank Q_o(A − BK, C)` is now 1. Feedback moved a pole, but it cannot move a zero, so it can create a cancellation (and with it an unobservable mode); it can never destroy controllability.

---

## 7. Compensators: lead, lag and lag–lead

### 7.1 Why compensate

The specifications of Days 15 – 18 (overshoot, settling time, error constants, margins) cannot always be met by changing the gain alone: a gain high enough for the error constant leaves too little phase margin, and a gain low enough for the phase margin leaves too large an error. A **compensator** `G_c(s)` in series with the plant reshapes the Bode plot. A **lead** adds phase around the gain crossover (more margin, more speed); a **lag** removes gain at the crossover (more accuracy at the same margin, less speed); a **lag–lead** does both. All three are designed on the Bode plot, with the margins of Day 18.

### 7.2 The lead network (handbook pp. 4.75 – 4.76)

![The passive lead network (R₁ in parallel with C₁ in the series arm, R₂ to ground) and the passive lag network (R₂ in series, R₁ + C₁ to ground)](figures/d19_lead_lag_networks.png)

The series arm is `R₁ ∥ C₁` and the shunt arm is `R₂`. Voltage division gives

`V_o/V_i = R₂(1 + sR₁C₁)/(R₁ + R₂ + sR₁R₂C₁) = α (1 + sT)/(1 + sαT)`, with `α = R₂/(R₁ + R₂) < 1` and `T = R₁C₁`.

- **Zero at `−1/T`, pole at `−1/(αT)`**: the pole is farther from the origin than the zero by the factor `1/α`.
- **DC gain `α`** (the network attenuates) and **high-frequency gain 1**. In design one writes the lead with a unity DC gain, `(1 + sT)/(1 + sαT)`, and lets an amplifier supply the factor `1/α`.
- **Maximum phase lead:** `φ_m = asin((1 − α)/(1 + α))`, at `ω_m = 1/(T√α)`, the **geometric mean of the two corner frequencies** `1/T` and `1/(αT)`. The phase curve is symmetric about `ω_m` on a log axis. At `ω_m` the magnitude of the unity-DC-gain form is `1/√α` (for the passive network, `√α`).
- Given a required lead, `α = (1 − sin φ_m)/(1 + sin φ_m)`.

| `α` | 0.5 | 0.2 | 0.1 | 0.05 | → 0 |
|---|---|---|---|---|---|
| `φ_m` | 19.47° | 41.81° | 54.90° | 64.79° | → 90° |

| required `φ_m` | 20° | 30° | 45° | 60° |
|---|---|---|---|---|
| `α` | 0.490 | 0.3333 | 0.1716 | 0.0718 |

(The entries come from the formulas, which the verifier compares with the numerically found maximum of the phase on 200 random `(α, T)`.) The limit `α → 0` is a pure `(1 + sT)`: a **PD** controller (§8), with `φ_m → 90°`. A small `α` needs a large amplifier gain `1/α` and amplifies high-frequency noise, which is why one section is rarely asked for more than about `60°`.

**The handbook's unboxed lead expression (p. 4.75) is wrong.** The line `R₂(1 + sR₁C₁)/(R₁ + R₂{1 + sR₁C₁/(R₁ + R₂)})` is not the transfer function of the network (its terms add a number to a conductance: halve `C₁` and double both resistors and it changes, while the true transfer function does not). The boxed `α(1 + sT)/(1 + sαT)` with `α = R₂/(R₁ + R₂)` and `T = R₁C₁`, and the formulas for `φ_max`, `ω_m` and `sin φ_max`, are right.

### 7.3 The lag network (handbook pp. 4.76 – 4.77)

The series arm is `R₂` and the shunt arm is `R₁` in series with `C₁`:

`V_o/V_i = (1 + sR₁C₁)/(1 + s(R₁ + R₂)C₁) = (1 + sT)/(1 + sβT)`, with `T = R₁C₁` and `β = (R₁ + R₂)/R₁ > 1`.

- **Zero at `−1/T`, pole at `−1/(βT)`**: the pole is **closer** to the origin than the zero.
- **DC gain 1** (so every error constant is unchanged) and **high-frequency gain `1/β`**.
- **Maximum phase lag:** `φ_min = −asin((β − 1)/(β + 1))` at `ω_m = 1/(T√β)`, where `|G| = 1/√β`.

![Bode plots of the passive lead with alpha = 0.1 and of the lag with beta = 10, T = 1: the lead peaks at 54.9 degrees at 3.162 rad/s, the lag dips to −54.9 degrees at 0.316 rad/s](figures/d19_lead_lag_bode.png)

**What a lag is for.** It does not help by its phase, which is negative. It helps by its **gain cut**: above its corners it lowers `|G|` by `β`, so the gain crossover moves down to a frequency where the plant's own phase is better, **while the low-frequency gain, and so `K_v`, stays where it was**. The price is a lower bandwidth and a slow tail in the response (a pole near the origin, next to the lag zero).

**The handbook's lag bullets need a condition.** p. 4.76 says "`β ≥ 1`: `e_ss` reduces". The network's DC gain is 1, so by itself it changes no error constant; the error falls only because the **loop gain is raised** to use the extra margin (Ex 9). And p. 4.77's "reduces P.M." holds for the network alone: a lag placed **on** the crossover lowers the margin (below), but a lag whose zero is well under the crossover raises it, because the crossover moves down.

### 7.4 Design in five lines

**Lead:** (1) choose the gain for the error constant; (2) measure the phase margin; (3) `φ_m` = (required margin − present margin) plus 5° – 10° to allow for the crossover moving out; (4) `α = (1 − sin φ_m)/(1 + sin φ_m)`; (5) put `ω_m` where the plant has `|G(jω_m)| = √α` (that is where the lead's gain makes it cross 0 dB), and `T = 1/(ω_m√α)`.

**Lag:** (1) choose the gain for the error constant; (2) find the frequency `ω_new` where the plant's phase is `−180° +` required margin `+ 5° … 12°` (the lag's own phase lag at `ω_new` is small if its zero is a decade below); (3) `β = |G(jω_new)|`; (4) put the zero a decade below `ω_new`: `T = 10/ω_new`; (5) check the margin.

### Ex 8 — a lead on `G(s) = 20/(s(s + 2))`

The error constant is `K_v = 10` and must stay. The loop alone has `ω_gc = 4.254 rad/s` and **`PM = 25.18°`**; the closed loop `20/(s² + 2s + 20)` has `ω_n = √20`, `ζ = 0.2236` and a step response with **overshoot 48.6 %**, 10 – 90 % rise time 0.275 s, 2 % settling time 3.78 s and bandwidth 6.70 rad/s.

- **Lead needed:** aim for about `50°`. The gap is `50° − 25° = 25°`, plus about `5°` because the crossover will move out, so `φ_m = 30°` and `α = (1 − 0.5)/(1 + 0.5) = 1/3`.
- **New crossover:** `|G(jω_m)| = √α = 0.5774`, i.e. `20/(ω√(ω² + 4)) = 0.5774`, which is `ω⁴ + 4ω² − 1200 = 0`: **`ω_m = 5.718 rad/s`**.
- **Time constants:** `T = 1/(ω_m√α) = 0.3029 s`, `αT = 0.1010 s`: **`G_c = (1 + 0.3029s)/(1 + 0.1010s)`**, with the gain restored (a passive network alone would give `K_v = 10α = 3.33`).
- **Result:** the crossover is exactly `ω_m = 5.718`, and `PM = 180° + ∠G(jω_m) + φ_m = 19.28° + 30° = 49.28°`. The step response has **overshoot 21.2 %**, rise time 0.214 s, **settling time 0.870 s** (down from 3.78 s) and bandwidth 9.32 rad/s. `K_v` is still 10, and there is no phase crossover (`GM = ∞`).

![Lead design on 20/(s(s+2)): the Bode plots of the plant, the lead and the compensated loop, the closed-loop step responses and the closed-loop magnitudes](figures/d19_lead_design.png)

The overshoot, 21.2 %, is a little above the 16.9 % that the rule `ζ ≈ PM/100` of Day 18 predicts for a `49.28°` margin: the closed loop keeps the lead's zero at `−1/T = −3.30`, which adds overshoot. **A lead is a gain of phase only if the crossover lands where its bump is.** Counter-example (verified): `0.5/(s(s + 1)(s/3 + 1)³)` has `PM = 40.94°`; the lead `(1 + 10s)/(1 + 2s)` (corners at 0.1 and 0.5, far below the crossover) lifts the gain so that the crossover jumps from 0.443 to 1.193 rad/s, where the plant's phase has fallen further than the lead can make up, and **the phase margin drops to `−7.12°`**.

### Ex 9 — a lag on `G(s) = 10/(s(s + 1)(s + 2))`

The error constant is `K_v = 10/2 = 5`. The loop alone is **unstable**: `PM = −13.0°`, `GM = −4.44 dB`. The specification is `PM ≈ 40°` with `K_v = 5`.

- **Design frequency.** Ask for a plant phase of `−180° + 40° + 5° = −135°`: `−90° − atan ω − atan(ω/2) = −135°` gives `ω² + 3ω − 2 = 0`, so **`ω_new = (−3 + √17)/2 = 0.5616 rad/s`**.
- **β.** `|G(jω_new)| = 7.4745`: take **`β = 7.5`**.
- **T.** A zero a decade below `ω_new`: `T = 10/ω_new = 17.8 s`, take **`T = 18 s`**: **`G_c = (1 + 18s)/(1 + 135s)`**.
- **Result:** `ω_gc = 0.562 rad/s`, **`PM = 40.07°`**, `GM = 12.41 dB` at `ω_pc = 1.362 rad/s`, `K_v = 5`. The closed-loop poles are `−2.392`, `−0.278 ± j0.664` and `−0.0598` (stable; the pole at `−0.0598` sits next to the zero at `−1/18 = −0.0556`, which leaves a slow tail). Step response: overshoot 33.8 %, settling time 25.0 s, bandwidth 0.995 rad/s.

![Lag design on 10/(s(s+1)(s+2)): the Bode plots of the plant, the lag and the compensated loop; the step response against the plain gain K = 1.6; the ramp errors of the two designs](figures/d19_lag_design.png)

**What the lag bought.** The plain gain `K = 1.6` gives nearly the same phase margin (`39.55°`), an overshoot of 30.2 % and a settling time of 14.1 s, **but `K_v = 0.8`**: its unit-ramp error is `1/K_v = 1.25` (measured `1.250` after 160 s) against **`0.20`** for the lag design (measured `0.200`). The lag gives a factor `6.25` in `K_v` and pays for it with the slower tail (25 s against 14 s).

**A lag can make the margin worse.** For `2/(s(s + 1)(s + 2))` the margin is `32.61°`. A lag `β = 10` with `T = 1` (its phase dip lands on the crossover) **lowers it to `9.35°`**; the same `β` with `T = 10` (zero well below the crossover) **raises it to `45.32°`**. The rule of the design recipe, a zero a decade below the new crossover, is what makes a lag work.

### 7.5 The lag–lead (and the lead–lag) compensator

A **lag–lead** is a lag section followed by a lead section: `[(1 + sT₁)/(1 + sβT₁)] · [(1 + sT₂)/(1 + sαT₂)]` with `β > 1`, `α < 1` and `T₁ > T₂` (the lag corners are the lower ones). Its **lag part** lets the loop keep a large low-frequency gain (and so `K_v`) while the gain near the crossover is cut; its **lead part** adds phase around the crossover.

![Magnitude and phase of a lag–lead (band-reject) and of a lead–lag (band-pass) built from the same two sections](figures/d19_lag_lead_shapes.png)

For the symmetric pair used in the figure (lag `(1 + 10s)/(1 + 100s)`, lead `(1 + 0.1s)/(1 + 0.01s)`, `β = 10`, `α = 0.1`): the gain falls to about `1/β = 0.10` (−20 dB) in the middle band, around `ω₀ = 1/√(T₁T₂) = 1 rad/s`, where the **phase is exactly zero**; it is negative below `ω₀` and positive above. The shape of `|G|` is a **band-reject** (notch-like) one. Reversing the order (lead corners `0.1, 1`, lag corners `10, 100`) gives a **lead–lag**, a **band-pass**: the gain rises from 1 towards a plateau of `1/α = 10` between the two pairs of corners; with the corners only a decade apart it peaks at `9.10` at `ω = √10 = 3.162 rad/s` (phase exactly zero there), and the phase is positive below and negative above. (The handbook's names, "B.P.F." for the lead–lag and "band reject" for the lag–lead, agree with this.) The handbook's formula for the lead–lag on p. 4.77 has mixed indices (`T₁` in both numerators, `T₂` in the denominators) and its statement `T₁ > T₂` contradicts its own pole–zero picture; the form above is the one that reproduces the shapes (§15).

---

## 8. P, I, D, PI, PD and PID controllers (handbook pp. 4.78 – 4.79)

| Controller | `G_c(s)` | Effect on the loop |
|---|---|---|
| **P** | `K_p` | raises the loop gain: faster, smaller error, **less damping**; a type-0 plant keeps an offset `1/(1 + K_p G(0))` |
| **I** | `K_i/s` | a pole at the origin: the **type rises by 1** (zero error for the next input) and the phase falls by 90°; on the standard second-order loop it is unstable for every `K_i` |
| **D** | `K_d s` | a zero: **phase lead** `+90°`, more damping and less overshoot; no change in the error constants (`K_d s` vanishes at `s = 0`); it amplifies high-frequency noise |
| **PI** | `K_p(1 + 1/(T_i s))` | type `+1` and a zero at `−1/T_i`: removes the offset; costs the phase `−atan(1/(ωT_i))` at frequency `ω`, so keep `T_i` well above `1/ω_gc`; slower than P in the example below |
| **PD** | `K_p(1 + T_d s)` | a zero at `−1/T_d`: phase `+atan(ωT_d)`, more damping and speed; no effect on `K_v` |
| **PID** | `K_p(1 + 1/(T_i s) + T_d s)` | both: the offset is removed and the damping is restored |

`K_i = K_p/T_i` and `K_d = K_p T_d`. The PID is `K_p(T_iT_d s² + T_i s + 1)/(T_i s)`: a pole at the origin and **two zeros**, the roots of `T_iT_d s² + T_i s + 1`, which are real exactly when `T_i ≥ 4T_d` (for `T_i = 4T_d` they coincide at `−1/(2T_d)`). The Ziegler–Nichols setting `T_i = 2L`, `T_d = L/2` always gives a double zero at `−1/L` (`L²s² + 2Ls + 1 = (Ls + 1)²`).

**On the standard second-order loop `ω_n²/(s(s + 2ζω_n))` with unity feedback** (every formula tested on 100 random loops):

- **P:** `ω_n' = ω_n√K_p`, `ζ' = ζ/√K_p`, ramp error `2ζ/(K_pω_n)` (measured by simulation). The handbook's formulas (p. 4.78) are right.
- **I:** the closed loop is `s³ + 2ζω_n s² + K_iω_n² = 0`. It has **no `s` term**, so it is **unstable for every `K_i`** (Routh). On a first-order plant `1/(sT + 1)` the result is `Ts² + s + K_i = 0`, stable, with `ζ = 1/(2√(K_iT))`; on a pure integrator `1/(sT)` it is `Ts² + K_i = 0`, with marginal roots `±j√(K_i/T)`. (The handbook's "1st order CLS to M.S" (marginally stable) holds for the plant `1/(sT)`; its figure prints the plant as `−1/(ST)`, whose roots `±√(K_i/T)` include a positive real one, §15.)
- **PD** `K_p(1 + T_d s)`: the closed loop is `s² + (2ζω_n + K_pT_dω_n²)s + K_pω_n²`. For `K_p = 1` the natural frequency `ω_n` is unchanged and **`ζ' = ζ + T_d ω_n/2`**; with a gain, `ω_n' = ω_n√K_p` and `ζ' = (ζ + K_pT_dω_n/2)/√K_p`.

### Ex 10 — a PD controller on `25/(s(s + 2))`

`ω_n = 5`, `ζ = 0.2`: the step response overshoots by **52.7 %** and settles (2 %) in 3.92 s. With `G_c = 1 + 0.2s`: `ζ' = 0.2 + 0.2 × 5/2 = 0.7`, and the closed loop is `5(s + 5)/(s² + 7s + 25)`. The overshoot falls to **11.2 %** and the settling time to **1.01 s**. The ramp error is `2ζ/ω_n = 0.08` **with and without** the PD (measured both ways): the derivative term does not touch `K_v`. Two cautions. A pure second-order system with `ζ = 0.7` would overshoot only `4.6 %`: the PD also puts a **zero at `−5`** in the closed loop, and that zero adds overshoot, so `ζ'` alone underestimates it. And the PD is physically a **differentiator**: it amplifies noise, which is why a real one is built with a small filter pole (a lead with small `α`).

### The controllers compared on one plant

`G(s) = 6/((s + 1)(s + 2)(s + 3))` (`G(0) = 1`), unity feedback, unit step (every entry simulated):

| Controller | Final value | Overshoot | 10 – 90 % rise | 2 % settling |
|---|---|---|---|---|
| P, `K_p = 2` | 0.6667 | 23.6 % | 0.81 s | 4.40 s |
| PI, `K_p = 2`, `T_i = 2` | 1.0000 | 15.5 % | 0.97 s | 5.13 s |
| PD, `K_p = 2`, `T_d = 0.5` | 0.6667 | 6.0 % | 0.68 s | 2.00 s |
| PID, `K_p = 2`, `T_i = 2`, `T_d = 0.5` | 1.0000 | 0 % | 2.08 s | 4.81 s |
| PID, `K_p = 3`, `T_i = 2`, `T_d = 0.5` | 1.0000 | 0 % | 0.83 s | 3.52 s |

![Left: step responses of P, PI, PD and two PID controllers on 6/((s+1)(s+2)(s+3)); right: P against PD on 25/(s(s+2))](figures/d19_pid_responses.png)

The pattern: **P** and **PD** leave an offset of `1/(1 + K_p) = 1/3` of the set-point (the plant has no integrator); **PI** and **PID** remove it (the integrator raises the type); **D** damps: PD overshoots least of the first three, and the PID here not at all; **I** alone costs stability: the PI keeps a `15.5 %` overshoot and the slowest settling of the first three.

---

## 9. Mechanical systems: state models and the analogies (handbook pp. 4.80 – 4.81)

The transfer-function side (the elements `M`, `B`, `K`, the force and torque equations, the analogy table) is on **Day 14, Ex 2**. This section adds the state-space side. (The damper `B` and the input matrix `B` share a letter; below, the input matrix is written `b`.)

![A mass–spring–damper driven by a force F, and its twin, a series RLC circuit driven by a voltage](figures/d19_msd_analogy.png)

### 9.1 The mass–spring–damper as a state model

`M ẍ + B ẋ + K x = F`. With `x₁ = x` (position) and `x₂ = ẋ` (velocity):

`A = [[0, 1], [−K/M, −B/M]]`, `b = [0; 1/M]`, `C = [1  0]`, and `X/F = 1/(Ms² + Bs + K)`.

Put this beside the RLC circuit written with the charge and the current, `A_q = [[0, 1], [−1/(LC), −R/L]]`, `b_q = [0; 1/L]` (Ex 1): **the two pairs of matrices are identical under `M → L`, `B → R`, `K → 1/C`**. That is the **force–voltage analogy**: force ↔ voltage, position `x` ↔ charge `q`, velocity `ẋ` ↔ current `i` (verified symbolically).

### 9.2 The force–current analogy

Map `M → C`, `B → 1/R`, `K → 1/L`, force ↔ current `i`, velocity `ẋ` ↔ node voltage `v`, and **position `x` ↔ the flux linkage `ψ = ∫ v dt`**. For the parallel `R`, `L`, `C` circuit driven by a current source, `C v̇ + v/R + (1/L)∫v dt = i` becomes `C ψ̈ + ψ̇/R + ψ/L = i`, so `Ψ/I = 1/(Cs² + s/R + 1/L)`, which is `X/F` with the mapping above (verified).

**The handbook's force–current table (p. 4.81) prints `Q` for the analogue of the position** and writes `V = dQ/dt`. Both are wrong: the time integral of a voltage is a **flux linkage** (volt·second = weber), a charge is the integral of a current (ampere·second = coulomb), and `ψ̇ = v` is what corresponds to `ẋ`. (The rest of the table, with `x → ψ` corrected, is right; Day 14 has it with `φ`.)

### 9.3 Numbers

`M = 2 kg`, `B = 4 N·s/m`, `K = 32 N/m`: `ω_n = √(K/M) = 4 rad/s`, `ζ = B/(2√(KM)) = 4/(2 × 8) = 0.25`. The series-RLC twin is `L = 2 H`, `R = 4 Ω`, `C = 1/32 F`; the parallel twin is `C = 2 F`, `R = 0.25 Ω` (the conductance is `B = 4 S`), `L = 1/32 H`.

---

## 10. Past-year questions (all solved; every answer agrees with the official key)

Papers and keys: `02_Previous_Year_Papers/<year>/`. **Try each question from the paper first.** Only one of the seven carries a figure (2021 Q33, a circuit); the other six are matrices and equations. The keys of 2023, 2024, 2025 and 2026 have a text layer and are compared with the verifier; the **2019 and 2021 papers and keys are scanned images, which I read by eye** (2019 Q33: A, 2021 Q33: D). Every matrix below was read from the page image. No question on lead, lag or PID turned up in 2019 – 2026; 2020 Q30 (the state equation of an RLC circuit, Networks Day 3) is the only other state-space question.

| # | Question | Marks | Official answer | Concept it tests |
|---|---|---|---|---|
| 1 | 2019 Q33 (MCQ) | 2 | **A** (scanned key) | The controllable canonical form: last row `−a₀ −a₁ −a₂`, `C = [b₀ b₁ b₂]` |
| 2 | 2021 Q33 (MCQ) | 2 | **D** (scanned key) | State model of an RLC circuit; equal time constants, and `i_L` never reaches `v_o` |
| 3 | 2023 Q43 (MCQ) | 2 | **A** | Modal solution `x(t) = Σ α_i e^{λ_i t} v_i` |
| 4 | 2024 Q53 (MSQ) | 2 | **A, C** | Same transfer function: the CCF and the diagonal form |
| 5 | 2025 Q53 (MSQ) | 2 | **B** | Bounded inputs on a diagonal model: which modes grow |
| 6 | 2026 Q11 (MCQ) | 1 | **A** | Read `A` from a given solution: `ẇ(0) = A w(0)` |
| 7 | 2026 Q41 (MCQ) | 2 | **C** | `C(sI − A)⁻¹B` by the `2 × 2` shortcut |

Total: **13 marks**. Four are **shortcut questions** on transfer functions and solutions (1, 4, 6, 7), one is **controllability of a circuit** (2), one is the **modal solution** (3) and one is **bounded-input reasoning** (5).

### 2019 Q33 (MCQ, 2 marks): which `A` and `C` realise `1/(s³ + 3s² + 2s + 1)`?
`02_Previous_Year_Papers/2019/GATE2019_EC_QuestionPaper.pdf`, PDF page 19 (scanned, printed page 14/27). Let the state-space representation of an LTI system be `ẋ(t) = A x(t) + B u(t)`, `y(t) = C x(t) + d u(t)`, where `A`, `B`, `C` are matrices, `d` is a scalar, `u(t)` is the input and `y(t)` the output. Let `B = [0 0 1]ᵀ` and `d = 0`. Which one of the following options for `A` and `C` ensures that the transfer function is `H(s) = 1/(s³ + 3s² + 2s + 1)`? (A) `A = [[0, 1, 0], [0, 0, 1], [−1, −2, −3]]` and `C = [1 0 0]`, (B) `A = [[0, 1, 0], [0, 0, 1], [−3, −2, −1]]` and `C = [1 0 0]`, (C) the `A` of (A) and `C = [0 0 1]`, (D) the `A` of (B) and `C = [0 0 1]`.

**Solution.** `B = [0 0 1]ᵀ` with ones on the superdiagonal is the **controllable canonical form** (§2.1). Its last row is `[−a₀, −a₁, −a₂]` **from the left**, here `[−1, −2, −3]`, and `C = [b₀ b₁ b₂]` are the numerator coefficients from the left: the numerator is the constant `1`, so `C = [1 0 0]`. That is **(A), the official key.**

The verifier computes `C(sI − A)⁻¹B` for all four: (A) `1/(s³ + 3s² + 2s + 1)`; (B) `1/(s³ + s² + 2s + 3)`; (C) `s²/(s³ + 3s² + 2s + 1)`; (D) `s²/(s³ + s² + 2s + 3)`. A two-second check uses the DC gain `b₀/a₀`: it is `1` for (A) and `1/3` for (B).

**The traps.** The last row read from the right (`−3, −2, −1`) gives the denominator backwards (B, D); `C = [0 0 1]` picks `x₃ = z̈` and puts `s²` in the numerator (C, D).

### 2021 Q33 (MCQ, 2 marks): controllable? observable?
`02_Previous_Year_Papers/2021/GATE2021_EC_QuestionPaper.pdf`, PDF page 26 (scanned, page 26 of 36). The electrical system shown in the figure converts the input source current `i_s(t)` to the output voltage `v_o(t)`. The current `i_L(t)` in the inductor and the voltage `v_C(t)` across the capacitor are taken as the state variables, both initially zero. The system is (A) completely state controllable as well as completely observable, (B) completely state controllable but not observable, (C) completely observable but not state controllable, (D) neither state controllable nor observable. **The figure** (read from the page): the current source `i_s` feeds a node; from that node to the output node `v_o` run a `1 H` inductor (current `i_L`) **in parallel with** a `1 Ω` resistor; at the output node a `1 F` capacitor (voltage `v_C`, plus on top) and a `1 Ω` resistor are connected in parallel to ground.

![2021 Q33 redrawn: the circuit with the two states i_L and v_C (left) and the same circuit as two separate first-order loops, the inductor current never reaching v_o (right)](figures/d19_q2021_33.png)

**Solution.** KCL at the source node: `i_s = i_L + i_R₁`, and the inductor has the same voltage as `R₁`, so `L di_L/dt = R₁ i_R₁` and `di_L/dt = (R₁/L)(i_s − i_L) = i_s − i_L`. The two branch currents add up to `i_s` again before they reach the output node, so `i_s = C dv_C/dt + v_C/R₂` and `dv_C/dt = i_s − v_C`. The output is `v_o = v_C`:

`A = [[−1, 0], [0, −1]]`, `B = [1; 1]`, `C = [0  1]`.

`Q_c = [B  AB] = [[1, −1], [1, −1]]` has rank 1: **not controllable**. `Q_o = [C; CA] = [[0, 1], [0, −1]]` has rank 1: **not observable**. **(D), the official key.**

*Why, in words.* **Observability:** `v_o` is the capacitor voltage and the inductor current never enters its equation, so `i_L` can never be seen at the output; this holds for **every** element value (`det Q_o = 0` symbolically). **Controllability:** both states obey the same law `ẋ = −x + i_s`, because the two time constants `L/R₁` and `R₂C` are both `1 s`; so the difference `i_L − v_C` obeys `ẋ = −x` with **no input** and stays at its initial value `0`: the input cannot move the two states apart. `V_o/I_s = R₂/(1 + sR₂C) = 1/(s + 1)` has order 1 for a model of order 2 (Ex 3).

**The trap.** Gilbert's diagonal test says: `A` is diagonal, `B` has no zero row (so "controllable"), `C = [0 1]` has a zero column (so "not observable"): answer (B). It does not apply, because the eigenvalue `−1` is **repeated** (§6.4). With a different element value, for example `R₂C = 0.5 s`, the model is controllable and (B) would be right; `det Q_c` is proportional to `R₁/L − 1/(R₂C)` (verified symbolically), so the circuit is uncontrollable exactly when `L/R₁ = R₂C`. The printed values make exactly that happen.

### 2023 Q43 (MCQ, 2 marks): the solution from eigenvalues and eigenvectors
`02_Previous_Year_Papers/2023/GATE2023_EC_QuestionPaper.pdf`, PDF page 30. The state equation of a second-order system is `ẋ(t) = A x(t)`, `x(0)` is the initial condition. Suppose `λ₁` and `λ₂` are two distinct eigenvalues of `A` and `v₁` and `v₂` are the corresponding eigenvectors. For constants `α₁` and `α₂`, the solution `x(t)` of the state equation is (A) `Σ α_i e^{λ_i t} v_i`, (B) `Σ α_i e^{2λ_i t} v_i`, (C) `Σ α_i e^{3λ_i t} v_i`, (D) `Σ α_i e^{4λ_i t} v_i` (all sums over `i = 1, 2`).

**Solution.** §5.2: `x = e^{λ_i t} v_i` is a solution exactly because `A v_i = λ_i v_i`; the sum is the general solution and the `α_i` come from `x(0) = Σ α_i v_i`. **(A), the official key.** In (B), (C) and (D) the derivative brings down `2λ_i`, `3λ_i` or `4λ_i`, but `A v_i` gives only `λ_i`: the equation is not satisfied (the verifier finds a non-zero residual in 1,200 random tests). The exponent must be exactly `λ_i t`.

![Left: the modal decomposition of the solution of the example matrix A at t = 0 and t = 0.5; right: the 2026 Q11 solution in the phase plane](figures/d19_q2023_q2026.png)

*The figure, left.* For `A = [[0, 1], [−2, −3]]` and `x(0) = [1; 0]`, `x(0) = 2v₁ − v₂` (black arrow = red `2v₁` + green `−v₂`). At `t = 0.5` the components have shrunk to `1.213 v₁` and `−0.368 v₂` (`2e^{−0.5}` and `−e^{−1}`): each stays on **its own eigenvector** and the sum is the purple `x(0.5) = [0.845, −0.477]`.

### 2024 Q53 (MSQ, 2 marks): which state models have the same transfer function?
`02_Previous_Year_Papers/2024/GATE2024_EC_QuestionPaper.pdf`, PDF page 41. Consider a system `S` represented in state space as `dx/dt = [[0, −2], [1, −3]] x + [1; 0] r`, `y = [2 −5] x`. Which of the state-space representations below has/have the same transfer function as `S`? (A) `A = [[0, 1], [−2, −3]]`, `B = [0; 1]`, `C = [1 2]`; (B) the same `A`, `B = [1; 0]`, `C = [0 2]`; (C) `A = [[−1, 0], [0, −2]]`, `B = [−1; 3]`, `C = [1 1]`; (D) the same `A` as (C), `B = [1; 1]`, `C = [1 2]`.

**Solution.** The `2 × 2` shortcut (§3.1) for `S`: `tr A = −3` and `det A = 0·(−3) − (−2)(1) = 2`, so the denominator is `s² + 3s + 2`. `CB = 2` is the coefficient of `s`. `adj(A) = [[−3, 2], [−1, 0]]`, `adj(A)B = [−3; −1]` and `C adj(A) B = −6 + 5 = −1`, so the constant term is `+1`: **`T_S(s) = (2s + 1)/(s² + 3s + 2)`**. Now the options:

| Option | What it is | Transfer function | Same as `S`? |
|---|---|---|---|
| (A) | the CCF with `b₀ = 1`, `b₁ = 2` (§2.1) | `(2s + 1)/(s² + 3s + 2)` | **yes** |
| (B) | the CCF `A`, but `B = [1; 0]`: `(sI − A)⁻¹B = [s + 3; −2]/(s² + 3s + 2)` and `C` picks `2 × (−2)` | `−4/(s² + 3s + 2)` | no |
| (C) | diagonal, `−1/(s + 1) + 3/(s + 2) = (2s + 1)/((s + 1)(s + 2))` | `(2s + 1)/(s² + 3s + 2)` | **yes** |
| (D) | diagonal, `1/(s + 1) + 2/(s + 2)` | `(3s + 4)/(s² + 3s + 2)` | no |

The key is **A, C**. Option (C) is the diagonal form of Ex 2 with the residues `−1` and `3` split between `B` and `C`.

![Zero-state step responses of S and of the four options: S, (A) and (C) coincide, (B) ends at −2 and (D) at 2](figures/d19_q2024_53.png)

**The traps.** Assuming that the same `A` (or the same eigenvalues) means the same transfer function: `B` and `C` fix the numerator, and (B) keeps `A` but changes both. And dismissing (C) because it "looks different": a similarity transformation changes every matrix.

### 2025 Q53 (MSQ, 2 marks): bounded inputs and a three-state system
`02_Previous_Year_Papers/2025/GATE2025_EC_QuestionPaper.pdf`, PDF page 46. Consider a system where `x₁(t)`, `x₂(t)` and `x₃(t)` are three internal state signals and `u(t)` is the input. The differential equations are `d/dt [x₁; x₂; x₃] = [[2, 0, 0], [0, −2, 0], [0, 0, 0]] [x₁; x₂; x₃] + [1; 1; 1] u`. Which of the following statements is/are TRUE? (A) The signals `x₁`, `x₂`, `x₃` are bounded for all bounded inputs. (B) There exists a bounded input such that at least one of `x₁`, `x₂`, `x₃` is unbounded. (C) There exists a bounded input such that `x₁`, `x₂` and `x₃` are unbounded. (D) `x₁`, `x₂` and `x₃` are unbounded for all bounded inputs.

**Solution.** The matrix is diagonal, so there are three **decoupled** scalar equations with the same input: `ẋ₁ = 2x₁ + u` (mode `+2`), `ẋ₂ = −2x₂ + u` (mode `−2`), `ẋ₃ = u` (mode `0`, an integrator). For the bounded input `u = 1` from `x(0) = 0`:

`x₁ = (e^{2t} − 1)/2 → ∞`, `x₂ = (1 − e^{−2t})/2 → 1/2`, `x₃ = t → ∞`.

- **(A) false:** `x₁` and `x₃` are unbounded for `u = 1`.
- **(B) true:** the same input. **This is the official key, B alone.**
- **(C) false:** `x₂` is the output of the stable lag `1/(s + 2)`: it stays bounded for **every** bounded input (`|x₂| ≤ sup|u|/2`, and the initial value decays), so all three can never be unbounded together. The verifier tried 60 random inputs with `|u| ≤ 1`: the largest `x₂` was `0.443 < 0.5`.
- **(D) false:** `u = 0` is a bounded input, and with `x(0) = 0` nothing moves.

![2025 Q53: the three states under u = 1 on a linear and on a logarithmic axis: x₁ grows like e^{2t}, x₃ like t, x₂ settles at 1/2](figures/d19_q2025_53.png)

**Two finer points** (both verified). The mode `0` is not BIBO stable, but it takes an input with a **non-zero mean** to make it grow: for `u = sin t`, `x₃ = 1 − cos t` stays in `[0, 2]` while `x₁` is still unbounded. And the three statements are about the **states**, not the output; with a given `C` a mode can still be hidden from the output (§6).

### 2026 Q11 (MCQ, 1 mark): read `A` off a given solution
`02_Previous_Year_Papers/2026/GATE2026_EC_QuestionPaper.pdf`, PDF page 11. Consider the differential equation `ẇ = A w` with `w(t = 0) = [1; 1]`. If `w(t) = eᵗ u_x + e^{−2t} u_y` is the solution, where `u_x` and `u_y` are unit vectors along the positive `x` and `y` axes, which option is the correct matrix `A`? (A) `[[1, 0], [0, −2]]`, (B) `[[−1, 0], [0, 2]]`, (C) `[[0, −2], [1, 0]]`, (D) `[[0, 2], [−1, 0]]`.

**Solution.** `w(t) = [eᵗ; e^{−2t}]`: the first component grows like `eᵗ`, the second decays like `e^{−2t}`, and neither involves the other, so `ẇ₁ = w₁` and `ẇ₂ = −2w₂`: **`A = diag(1, −2)`, option (A), the official key.** A test that needs no thinking: at `t = 0`, `ẇ(0) = A w(0)`. Here `ẇ(0) = [1; −2]` and `w(0) = [1; 1]`, so **the row sums of `A` must be `1` and `−2`**; the row sums of (B), (C), (D) are `(−1, 2)`, `(−2, 1)` and `(2, −1)`, and only (A) fits. (For a strict derivation use two instants: `A = Ẇ W⁻¹` with `W = [w(t₁)  w(t₂)]` gives `diag(1, −2)`; the verifier does this at `t = 0.4` and `1.3`.) The picture (right panel of the figure above) is a **saddle**: one mode grows, one decays, and a trajectory bends towards the `x` axis.

**The trap.** Swapping the two rates (option C has the right numbers `1` and `−2` in the wrong rows).

### 2026 Q41 (MCQ, 2 marks): the transfer function of a given model
`02_Previous_Year_Papers/2026/GATE2026_EC_QuestionPaper.pdf`, PDF page 38. The state and output equations of a control system are `ẋ = [[−4, −1.5], [4, 0]] x + [2; 0] u`, `y = [1.5  0.625] x`. Which expression correctly represents `Y(s)/U(s)` with zero initial conditions? (A) `3s/(s² + 4s − 6)`, (B) `(3s + 5)/(s² + 4s − 6)`, (C) `(3s + 5)/(s² + 4s + 6)`, (D) `3s/(s² + 4s + 6)`.

**Solution.** The `2 × 2` shortcut (§3.1): `tr A = −4` and `det A = (−4)(0) − (−1.5)(4) = +6`, so the denominator is `s² + 4s + 6` (this already removes (A) and (B), whose constant term is `−6`). `CB = 1.5 × 2 + 0.625 × 0 = 3` is the coefficient of `s`. `adj(A) = [[0, 1.5], [−4, −4]]`, `adj(A)B = [0; −8]`, `C adj(A) B = 0.625 × (−8) = −5`, so the constant term is `+5`:

**`T(s) = (3s + 5)/(s² + 4s + 6)`: (C), the official key.**

Check: `T(0) = −C A⁻¹ B = 5/6`, and (C) gives `5/6` at `s = 0` (while (D) would give `0`). The poles are `−2 ± j√2`: stable.

**The traps.** Reading the determinant as `−6` (forgetting the minus sign of `−1.5 × 4`), and forgetting `C adj(A) B` (the constant term), which leads to (D).

---

## 11. Practice (answers at the end of this section)

**P1.** `T(s) = (3s + 2)/((s + 1)(s + 2)(s + 3))`. (a) Write the controllable canonical form. (b) Write the diagonal form and find the residues. (c) Find `T(0)` from each model, and say whether either model can be reduced to a lower order.

**P2.** `A = [[0, 1], [−6, −5]]`. (a) Find the eigenvalues and the state-transition matrix `φ(t)`; check `φ(0)` and `φ̇(0)`. (b) Find `x(0.5)` for `x(0) = [1; 0]` and `u = 0`. (c) What is `x(t)` for `x(0) = [1; −2]`?

**P3.** `A = diag(−1, −2, −3)`, `B = [1; 0; 1]`, `C = [1  1  0]`. (a) Find `rank Q_c` and `rank Q_o`. (b) Find `T(s)`. (c) Which modes are uncontrollable, which are unobservable, and what is the order of a minimal realisation?

**P4.** `G(s) = 40/(s(s + 4))` in a unity-feedback loop. (a) Find `K_v`, the gain crossover, the phase margin and the closed-loop overshoot. (b) Design a lead compensator that raises the phase margin to about `50°` and keeps `K_v`: allow `5°` for the movement of the crossover, and give `α`, `ω_m`, `T`. (c) Check the compensated crossover, phase margin, overshoot, settling time and `K_v`.

**P5.** `G(s) = 16/(s(s + 2))` in a unity-feedback loop. (a) Find `ζ`, `ω_n`, the overshoot and the ramp error. (b) Find the PD time constant `T_d` that gives `ζ' = 0.7`. (c) Write the closed-loop transfer function with the PD and find the overshoot, settling time and ramp error. (d) Why is the overshoot larger than the `4.6 %` of a pure second-order system with `ζ = 0.7`?

**P6.** The controllable canonical form of P1 has `u = −Kx + r`. (a) Find `K` for closed-loop poles at `−2, −3, −4`. (b) What is the closed-loop transfer function? (c) Find `K` for poles at `−2/3, −2, −3`, the closed-loop transfer function, and `rank Q_o`.

<details><summary><b>Answers</b></summary>

**P1.** (a) The denominator is `s³ + 6s² + 11s + 6`, so `a₀ = 6`, `a₁ = 11`, `a₂ = 6`; the numerator gives `b₀ = 2`, `b₁ = 3`, `b₂ = 0`: **`A = [[0, 1, 0], [0, 0, 1], [−6, −11, −6]]`, `B = [0; 0; 1]`, `C = [2  3  0]`**. (b) The residues are `(3s + 2)/((s + 2)(s + 3))` at `s = −1`: `−1/2`; `(3s + 2)/((s + 1)(s + 3))` at `s = −2`: `−4/((−1)(1)) = 4`; `(3s + 2)/((s + 1)(s + 2))` at `s = −3`: `−7/((−2)(−1)) = −7/2`. **`A = diag(−1, −2, −3)`, `B = [1; 1; 1]`, `C = [−1/2  4  −7/2]`**. (c) **`T(0) = 2/6 = 1/3`** from both (`−CA⁻¹B` for the first; `−1/2 + 4/2 − (7/2)/3 = 1/3` for the second). The zero `−2/3` is not a pole, so there is no cancellation: both models are controllable and observable (for the CCF, rank 3 and 3), and **neither can be reduced**.

**P2.** (a) `λ² + 5λ + 6 = 0`: **`λ = −2, −3`**. `(sI − A)⁻¹ = [[s + 5, 1], [−6, s]]/((s + 2)(s + 3))`; partial fractions give `(s + 5)/((s + 2)(s + 3)) = 3/(s + 2) − 2/(s + 3)`, `1/(…) = 1/(s + 2) − 1/(s + 3)`, `−6/(…) = −6/(s + 2) + 6/(s + 3)` and `s/(…) = −2/(s + 2) + 3/(s + 3)`:
**`φ(t) = [[3e^{−2t} − 2e^{−3t}, e^{−2t} − e^{−3t}], [−6e^{−2t} + 6e^{−3t}, −2e^{−2t} + 3e^{−3t}]]`.** `φ(0) = [[1, 0], [0, 1]]` and `φ̇(0) = [[−6 + 6, −2 + 3], [12 − 18, 4 − 9]] = [[0, 1], [−6, −5]] = A` ✓. (b) `x(0.5)` is the first column of `φ(0.5)`: **`x = [3e^{−1} − 2e^{−1.5}; −6e^{−1} + 6e^{−1.5}] = [0.6574; −0.8685]`**. (c) For a companion matrix the eigenvector of `λ` is `[1; λ]`, so `[1; −2]` is the eigenvector of `−2` (`A [1; −2] = [−2; 4] = −2 [1; −2]`). The state stays on it: **`x(t) = e^{−2t} [1; −2]`**, a single mode (the first column minus twice the second column of `φ` gives the same).

**P3.** (a) `Q_c = [B  AB  A²B] = [[1, −1, 1], [0, 0, 0], [1, −3, 9]]`: the second row is zero, the other two are independent: **rank 2**. `Q_o = [C; CA; CA²] = [[1, 1, 0], [−1, −2, 0], [1, 4, 0]]`: the third column is zero: **rank 2**. (b) The eigenvalues are distinct, so the diagonal form is in front of you: `T = 1·1/(s + 1) + 1·0/(s + 2) + 0·1/(s + 3) = `**`1/(s + 1)`**. (c) **Mode `−2`** has `B₂ = 0`: **uncontrollable** (but observable, `C₂ = 1`). **Mode `−3`** has `C₃ = 0`: **unobservable** (but controllable, `B₃ = 1`). **Mode `−1`** is both. The transfer function sees only that one, so the **minimal order is 1** (the Hautus test agrees: neither full test is passed).

**P4.** (a) `K_v = 40/4 = 10`. The loop has **`ω_gc = 5.726 rad/s`** and **`PM = 34.93°`**; the closed loop `40/(s² + 4s + 40)` has `ω_n = 6.325`, `ζ = 0.3162` and **overshoot 35.1 %**, settling time 1.77 s. (b) The gap is `50° − 34.9° = 15.1°`; plus `5°`: `φ_m ≈ 20°`, so **`α = (1 − sin 20°)/(1 + sin 20°) = 0.4903`**. The new crossover is where `|G(jω)| = √α = 0.7002`: `40/(ω√(ω² + 16)) = 0.7002`, that is `ω⁴ + 16ω² − 1600/α = ω⁴ + 16ω² − 3263 = 0`, so **`ω_m = 7.049 rad/s`**. **`T = 1/(ω_m√α) = 0.2026 s`** and **`αT = 0.0993 s`**: `G_c = (1 + 0.2026s)/(1 + 0.0993s)`, with the gain `1/α` supplied by an amplifier. (c) The new crossover is `ω_m = 7.049`; **`PM = (180° + ∠G(jω_m)) + φ_m = 29.57° + 20° = 49.57°`**; the closed loop overshoots **19.2 %** and settles (2 %) in **0.933 s**; **`K_v = 10`** (the passive network alone would give `10α = 4.90`).

**P5.** (a) `16/(s² + 2s + 16)`: **`ω_n = 4`**, **`ζ = 2/8 = 0.25`**, overshoot `exp(−π × 0.25/√(1 − 0.0625))` = **44.4 %** (settling 3.53 s); `K_v = 16/2 = 8`, so the ramp error is **`1/8 = 0.125`** (`= 2ζ/ω_n`). (b) `ζ' = ζ + T_dω_n/2`: `0.7 = 0.25 + 2T_d`, **`T_d = 0.225`**. (c) The loop is `16(1 + 0.225s)/(s(s + 2))`, so the closed loop is **`(3.6s + 16)/(s² + 5.6s + 16)`**: `ω_n = 4` unchanged, `2ζ'ω_n = 5.6`, `ζ' = 0.7`. Overshoot **9.5 %**, settling time **1.28 s**, and the ramp error is still **`0.125`** (measured both ways; the PD does not change `K_v`). (d) The closed-loop transfer function has a **zero at `−16/3.6 = −4.44`**, which adds overshoot: the pure second-order `16/(s² + 5.6s + 16)` would give `4.6 %`.

**P6.** (a) With `u = −Kx + r` the last row of `A − BK` is `[−6 − k₁, −11 − k₂, −6 − k₃]`, so the closed-loop polynomial is `s³ + (6 + k₃)s² + (11 + k₂)s + (6 + k₁)`. The desired polynomial is `(s + 2)(s + 3)(s + 4) = s³ + 9s² + 26s + 24`: **`K = [18  15  3]`** (for a CCF, `k_i = desired − plant` coefficient). (b) **`T(s) = (3s + 2)/((s + 2)(s + 3)(s + 4))`**: the poles have moved, **the numerator has not** (feedback cannot move a zero). There is no cancellation, so the closed loop is still controllable and observable. (c) `(s + 2/3)(s + 2)(s + 3) = s³ + (17/3)s² + (28/3)s + 4`: **`K = [4 − 6, 28/3 − 11, 17/3 − 6] = [−2, −5/3, −1/3]`**. Now `T(s) = (3s + 2)/((s + 2/3)(s + 2)(s + 3)) = 3(s + 2/3)/(…) = `**`3/((s + 2)(s + 3))`**: the new pole has landed on the zero and cancelled it, **`rank Q_o` falls from 3 to 2** (the closed loop is no longer observable), and `rank Q_c` stays 3 (Ex 7).

</details>

---

## 12. The mistakes that cost marks (checklist)

**State models and realisations**
- [ ] Writing the **last row of the companion matrix reversed** (`−a_{n−1} … −a₀`) or taking `C` from the high powers: both give a different transfer function (2019 Q33, options B, C, D).
- [ ] A numerator of the **same degree** as the denominator: dividing out `D = b_n` first (§2.1); forgetting `D` in `T(s)`.
- [ ] Comparing matrices instead of transfer functions: **one transfer function has many state models** (2024 Q53, Ex 2).
- [ ] Taking the **zeros from `A`**: they depend on `B` and `C`; or the poles from `det(sI − A)` when the model has a cancellation (Ex 3).
- [ ] The `2 × 2` shortcut with the wrong sign: the numerator is `(CB)s − C adj(A) B`, so the constant term is **minus** `C adj(A) B`; check it against the DC gain `−CA⁻¹B` (2026 Q41).
- [ ] Copying the handbook's **CCF with `B = 0`** or its diagonal matrix as a **Jordan block** (§2, §15).
- [ ] Using resistor currents or internal voltages as **states**: one state per independent energy store, `v_C` or `i_L` (Ex 1).

**The state-transition matrix and the solution**
- [ ] Taking `e^{At}` **entry by entry** (`e^{a_ij t}`): true only for a diagonal `A`.
- [ ] `φ(t₁ + t₂) = φ(t₁) + φ(t₂)` (Q8), or `e^{(A+B)t} = e^{At}e^{Bt}` when `AB ≠ BA`.
- [ ] A wrong exponent in the modal form (`e^{2λt}` …, 2023 Q43), or using the entries of `x(0)` in place of `α = V⁻¹x(0)`.
- [ ] Forgetting the **zero-input part** `φ(t)x(0)`, or forgetting `(sI − A)⁻¹` in front of `x(0)` in the s-domain.
- [ ] Calling a **repeated `jω`-axis eigenvalue** unstable without asking whether it is in a **Jordan block** (`A = 0` is bounded, the double integrator grows).
- [ ] **BIBO stable ⇒ internally stable.** It is not (Q15). In a bounded-input question take the modes one by one and ask whether the input **reaches** each (2025 Q53).

**Controllability and observability**
- [ ] Comparing `rank Q_c` with `rank A` (the handbook) instead of with `n`.
- [ ] **Gilbert's diagonal test with a repeated eigenvalue** (2021 Q33), or with a non-diagonal `A`.
- [ ] Building `Q_c` as **rows** or `Q_o` as **columns**, or testing `Q_c` with `C` (it needs `A` and `B`; `Q_o` needs `A` and `C`).
- [ ] Confusing "not in `T(s)`" with "not in the model": hidden modes are missing from `T(s)` and present in the states (Q15).
- [ ] Forgetting that **state feedback can destroy observability** (it cannot destroy controllability), and that a **CCF is always controllable but observable only without cancellation** (Ex 7, Q13, Q14).
- [ ] Concluding "controllable and observable" from the **transfer function's order** without checking it equals `n` (§6.5).

**Lead, lag and lag–lead**
- [ ] Mixing the two time constants: the lead `(1 + sT)/(1 + sαT)` has its **zero at `−1/T`** and its **pole at `−1/(αT)`**, with `α < 1`; the lag has `β > 1` and the pole nearer the origin.
- [ ] **Forgetting the gain `1/α`:** the passive lead has DC gain `α`, so `K_v` falls to `αK_v` unless an amplifier restores it (Ex 8, P4).
- [ ] Putting `ω_m` at the **old** crossover: the crossover moves out to where `|G| = √α`; allow `5° – 10°` for it (Ex 8).
- [ ] Assuming that **a lead always raises the phase margin** (it can lower it, Ex 8), or that a **lag always lowers** it (its gain cut is what helps; its zero must sit a decade below the new crossover, Ex 9).
- [ ] Using `sin φ = (1 + α)/(1 − α)` or `(1 − α)/(1 + α)` upside down: `φ_m = asin((1 − α)/(1 + α))` for the lead and `−asin((β − 1)/(β + 1))` for the lag.
- [ ] Trusting the handbook's **unboxed lead formula**, the headings "Phase log" and "Lead – Log Compensator", its lead–lag formula and its `T₁ > T₂` (§7, §15).

**P, I, D and PID**
- [ ] Adding an **integral** to a type-1 second-order loop and expecting it to help: `s³ + 2ζω_n s² + K_iω_n²` has no `s` term and is unstable for every `K_i`.
- [ ] Believing that **P improves damping** (`ζ' = ζ/√K_p`) or that **D changes `K_v`** (it does not).
- [ ] Forgetting that the **PD zero stays in the closed loop** and adds overshoot (Ex 10, P5).
- [ ] `K_i = K_p/T_i` and `K_d = K_pT_d`: using `K_i = T_i` or `K_d = T_d`; and forgetting that the PID zeros are real only when `T_i ≥ 4T_d`.

---

## 13. One-page formula sheet (copy this)

```
STATE MODEL       x' = Ax + Bu, y = Cx + Du;  order n = number of independent energy stores (circuit states: v_C, i_L)
TRANSFER FN       T(s) = C adj(sI - A) B / det(sI - A) + D;  zeros depend on B, C;  poles = eigenvalues of A that are not cancelled;  T(0) = -C A^-1 B + D
2 x 2 SHORTCUT    T = ((C B) s - C adj(A) B) / (s^2 - tr(A) s + det(A));  adj [[a,b],[c,d]] = [[d,-b],[-c,a]]
CCF               A: ones on the superdiagonal, last row -a0 -a1 ... -a(n-1) FROM THE LEFT;  B = [0 ... 0 1]^T;  C = [b0 ... b(n-1)];  D = b_n;  always controllable, observable iff no pole-zero cancellation
OCF / DIAGONAL    OCF = (A^T, C^T, B^T), always observable;  diagonal: A = diag(p_i), B = ones, C = residues;  Jordan block [[-p,1,0],[0,-p,1],[0,0,-p]] (ones ABOVE the diagonal)
SIMILARITY        x = Pz:  A' = P^-1 A P, B' = P^-1 B, C' = C P;  unchanged: eigenvalues, T(s), rank Qc, rank Qo;  diagonalise with P = V
STM               phi(t) = e^(At) = L^-1 (sI - A)^-1 = V e^(Lt) V^-1 = a0 I + a1 A (Cayley-Hamilton);  phi(0) = I;  phi' = A phi;  phi^-1(t) = phi(-t);  phi(t1 + t2) = phi(t1) phi(t2);  det phi = e^(tr(A) t)
                  [[0,1],[0,0]] -> [[1,t],[0,1]];  [[0,w],[-w,0]] -> rotation by wt;  [[l,1],[0,l]] -> e^(lt)[[1,t],[0,1]];  e^((A+B)t) = e^(At) e^(Bt) only if AB = BA
SOLUTION          x(t) = phi(t) x0 + int_0^t phi(t - tau) B u(tau) dtau;  X(s) = (sI - A)^-1 [x0 + B U(s)];  constant input, stable A: x(inf) = -A^-1 B u
MODAL             distinct eigenvalues:  x(t) = sum alpha_i e^(l_i t) v_i,  alpha = V^-1 x0  (exponent exactly l_i t);  a companion matrix has eigenvectors [1, l, l^2, ...]^T
STABILITY         asymptotic: all Re l < 0;  marginal: Re l <= 0 with simple jw eigenvalues;  BIBO: poles of T(s) in the LHP;  asymptotic => BIBO, not conversely
CONTROLLABLE      rank [B AB ... A^(n-1) B] = n;  Hautus: rank [lI - A  B] = n for every eigenvalue
OBSERVABLE        rank [C; CA; ...; C A^(n-1)] = n;  Hautus: rank [lI - A; C] = n;  duality: (A, B) controllable <=> (A^T, B^T) observable
DIAGONAL TEST     distinct eigenvalues: controllable <=> no zero row of B;  observable <=> no zero column of C;  REPEATED eigenvalue: the test fails (2021 Q33)
MINIMAL           controllable AND observable <=> T(s) has order n (no cancellation);  Hankel rank = minimal order
STATE FEEDBACK    u = -Kx + r:  A - BK;  rank Qc unchanged;  poles placeable iff controllable;  Ackermann K = [0 ... 0 1] Qc^-1 phi_d(A);  CCF: k_i = desired a_i - plant a_i;  zeros unchanged => may cancel and lose observability
LEAD              (1 + sT)/(1 + s aT), a < 1 (passive network = a times this);  sin(phi_m) = (1 - a)/(1 + a) at w_m = 1/(T sqrt(a)) (geometric mean of the corners);  |G(j w_m)| = 1/sqrt(a);  a = (1 - sin phi)/(1 + sin phi)
                  a = 0.5, 0.2, 0.1, 0.05 -> phi_m = 19.47, 41.81, 54.90, 64.79 deg;  phi_m = 20, 30, 45, 60 deg -> a = 0.490, 0.333, 0.172, 0.072
LEAD DESIGN       phi_m = PM wanted - PM now + 5..10 deg;  find w_m with |G(j w_m)| = sqrt(a);  T = 1/(w_m sqrt(a));  amplifier gain 1/a keeps K_v;  new crossover = w_m
LAG               (1 + sT)/(1 + s bT), b > 1;  DC gain 1, high-frequency gain 1/b;  phase min = -asin((b - 1)/(b + 1)) at w_m = 1/(T sqrt(b))
LAG DESIGN        find w_new where the plant phase = -180 + PM + 5..12;  b = |G(j w_new)|;  zero a decade below:  T = 10/w_new;  K_v unchanged, bandwidth and speed fall
LAG-LEAD          lag corners low, lead corners high:  band-reject (gain dip, phase zero at the middle);  LEAD-LAG: band-pass (gain bump)
PID               K_p (1 + 1/(T_i s) + T_d s);  K_i = K_p/T_i, K_d = K_p T_d;  zeros: roots of T_i T_d s^2 + T_i s + 1, real iff T_i >= 4 T_d;  Ziegler-Nichols T_i = 2L, T_d = L/2: double zero at -1/L
STANDARD LOOP     w_n^2/(s(s + 2 zeta w_n)):  P: w_n sqrt(K_p), zeta/sqrt(K_p), ramp error 2 zeta/(K_p w_n);  PD K_p(1 + T_d s): zeta' = (zeta + K_p T_d w_n/2)/sqrt(K_p), K_p = 1: zeta + T_d w_n/2, K_v unchanged, zero stays in T(s)
                  I: s^3 + 2 zeta w_n s^2 + K_i w_n^2 (no s term): unstable for every K_i;  I on 1/(sT + 1): T s^2 + s + K_i, zeta = 1/(2 sqrt(K_i T));  P on a type-0 plant: offset 1/(1 + K_p G(0))
MECHANICAL        M x'' + B x' + K x = F:  A = [[0,1],[-K/M,-B/M]], b = [0; 1/M];  w_n = sqrt(K/M), zeta = B/(2 sqrt(KM));  force-voltage: M-L, B-R, K-1/C, x-q, F-v;  force-current: M-C, B-1/R, K-1/L, x-flux linkage, F-i
EXAMPLES          A = [[0,1],[-2,-3]]: phi = [[2e^-t - e^-2t, e^-t - e^-2t], [-2e^-t + 2e^-2t, -e^-t + 2e^-2t]];  (2s+1)/(s^2+3s+2): CCF C = [1 2], diagonal residues -1 and 3
                  20/(s(s+2)) + lead a = 1/3: w_m 5.718, T 0.3029, PM 25.2 -> 49.3 deg;  10/(s(s+1)(s+2)) + lag b = 7.5, T = 18: PM -13 -> 40.1 deg, K_v = 5;  25/(s(s+2)) + PD (1 + 0.2 s): zeta 0.2 -> 0.7
```

---

## 14. Self-test before you move to Day 20

You are ready if you can, **without looking**:

- [ ] write the controllable and observable canonical forms of a given `T(s)` (last row from the left, `C` from low to high powers) and the diagonal form from the residues (§2, Ex 2, 2019 Q33, P1)
- [ ] find `T(s)` from `A`, `B`, `C` with the `2 × 2` shortcut and say which of the poles and zeros come from `A` and which from `B`, `C` (§3, 2024 Q53, 2026 Q41)
- [ ] find `e^{At}` by Laplace, by Cayley–Hamilton and by eigenvectors, and state its properties (§4, Ex 4, Q6, Q8, P2)
- [ ] solve `ẋ = Ax + Bu` for a given `x(0)` and input, and write the modal form (§5, Ex 5, 2023 Q43, 2026 Q11)
- [ ] separate internal stability from BIBO stability and decide a bounded-input question mode by mode (§5.3 – 5.4, 2025 Q53, Q15)
- [ ] apply the Kalman tests, the Hautus test and the diagonal test, and say when the diagonal test fails (§6, Ex 6, 2021 Q33, P3)
- [ ] explain the link between pole–zero cancellation and a minimal realisation, and what state feedback can and cannot change (§6.5 – 6.6, Ex 7, P6)
- [ ] give `φ_m`, `ω_m` and `|G(jω_m)|` for a lead and for a lag, and design each on a Bode plot (§7, Ex 8, Ex 9, P4)
- [ ] say what P, I, D, PI, PD and PID each do to the type, the damping and the error, and find the PID zeros (§8, Ex 10, P5)
- [ ] write the state model of a mass–spring–damper and map it to both electrical analogies (§9)
- [ ] solve 2019 Q33, 2024 Q53 and 2026 Q41 in under two minutes each
- [ ] score at least 17/20 on `Day19_Conceptual_Questions.md`

**Day 20 preview: the combined test.** Tomorrow is not a new topic. The plan sets a **timed set of about 50 questions across Networks, Signals and Control** (3 hours, with the GATE virtual calculator), then **2 hours of analysis** (label each wrong or guessed question as a concept gap, a forgotten formula, a silly mistake or too slow) and **1 hour of repair** on your two weakest topics. Bring one page of formulas for each subject: for Control the `§13` sheets of Days 14 – 19 are the source, and the topics the plan marks as most frequent are **second-order time response** (Day 15), **Routh** (Day 16), **root locus** (Day 17), **Bode and Nyquist margins** (Day 18) and **state space** (Day 19). Day 20 has no concept note of its own yet, so use Gate-O-Pedia and the earlier notes for the review.

---

## 15. Sources and further reading

**Pages read for this note.** I read the extracted text of all 14 handbook pages and rendered every page as an image; I checked each defect listed below on the rendered page or on a zoomed crop. **No web page was read for this note: it rests on the handbook pages and on the past papers only.** Every statement that matters was verified numerically in this repository.

- **Gate-O-Pedia handbook** (`01_Notes/`), pp. 4.68 – 4.81 (PDF pages 284 – 297; the printed page number is at the **foot** of each page and PDF page = printed page + 216). The **text** of all 14 pages was extracted and read. Every page was rendered as an image (100 dpi) and viewed; the diagrams and symbols were checked on **higher-resolution crops** of pp. 4.69 (PDF 285: the CCF `B` matrix and the output-equation picture), 4.75 (PDF 291: the lead expression) and 4.78 (PDF 294: the integral and proportional controller figures). The handbook supplied: the state model and the state variables of a circuit (pp. 4.68 – 4.69), the canonical forms (pp. 4.69 – 4.70), the state-transition matrix and its properties (p. 4.71), the solution of the state equation and the poles (p. 4.72), controllability and observability with four methods of testing them (pp. 4.73 – 4.74), the lead, lag and lead–lag networks (pp. 4.75 – 4.77), the P, I, D, PI, PD and PID controllers (pp. 4.78 – 4.79) and the mechanical elements and analogies (pp. 4.80 – 4.81).
  - **p. 4.68:** "stable variable" for "state variable".
  - **p. 4.69:** the output-equation picture prints `y₁, y₀ … yₙ` and shows `C` as `n × n` (it is `m × n`, and `y` has `m` entries); the canonical-form expansion prints "`c₃d³`" for `c₃s³` and "`xi(t)`"; **the input matrix `B` of the controllable canonical form is printed as all zeros** (it must end in 1; with `B = 0` the transfer function is 0, §2.3).
  - **p. 4.70:** the **Jordan form** is printed as a diagonal matrix `diag(−p₁, −p₁, −p₁, p₂)` and called a Jordan block: there are no superdiagonal ones, the sign of `p₂` is lost and the last term reads `(s + p₂)⁴`; a diagonal matrix with a repeated eigenvalue gives only a simple pole (§2.2). The diagonal form `b_i = K_i m_i` and the observable form as the transpose of the controllable form are right.
  - **p. 4.71:** property (4) of the state-transition matrix is printed `φ(t₁ + t₂) = φ₁(t)φ₂(t)` (it is `φ(t₁)φ(t₂)`); `e^{AT}` and `[ST − A]⁻¹` appear for `e^{At}` and `[sI − A]⁻¹`.
  - **p. 4.72:** the non-homogeneous solution mixes the time and Laplace domains; "`[SI − A] = poles = D(S)`" lacks the determinant bars; `Y₂` and "`x(0⁻¹)`" are misprints.
  - **p. 4.73:** the controllability test compares `ρ(Q_C)` with `ρ(A)`, the rank of `A`, where it must be `n` (§6.2: two counter-examples); item (3) of the observability test is headed "`Q_C`" where `Q_O` is meant; Method 2 (diagonal form) says the entries "should not be all zero": the correct rule is **no row of `B` and no column of `C` entirely zero, with distinct eigenvalues**; Method 3, called the "Gilbert test", shows triangular matrices whose off-diagonal entries "should not be zero": that is not Gilbert's test and it contradicts Method 2 (§6.4: a triangular `A` does not decide).
  - **p. 4.75:** the **unboxed lead expression** `R₂(1 + SR₁C₁)/(R₁ + R₂{1 + SR₁C₁/(R₁ + R₂)})` is dimensionally inconsistent (it adds a number to a conductance and is not invariant under `R → 2R, C → C/2`); the boxed `α(1 + ST)/(1 + SαT)` with `α = R₂/(R₁ + R₂) < 1` and `T = R₁C₁`, `ω_max = 1/(T√α)` and `sin φ_max = (1 − α)/(1 + α)` are right (zoomed crop).
  - **p. 4.76:** the heading reads "Phase log Compensator" (lag compensator); the lag network `T(S) = (1 + ST)/(1 + SβT)`, `β = (R₁ + R₂)/R₁ > 1`, is right; the bullet "`β ≥ 1`: `e_ss` reduces" holds only if the loop gain is raised (the network's DC gain is 1), and "lead increases `e_ss`" only if the gain is not restored (§7.3).
  - **p. 4.77:** the title reads "Lead – Log Compensator"; the lead–lag formula `α(1 + ST₁)/(1 + αST₂) · (1 + ST₁)/(1 + βST₂)` has mixed indices (it should read `α(1 + sT₁)/(1 + sαT₁) · (1 + sT₂)/(1 + sβT₂)`), and the printed `T₁ > T₂` contradicts its own pole–zero picture (the lag–lead picture, `T₂ > T₁`, is consistent); "reduces P.M." for the lag is true of the network alone (§7.3). "B.P.F" for the lead–lag and "Band Reject filter" for the lag–lead are right (§7.5).
  - **p. 4.78:** the integral-controller figure prints the plant as `−1/(ST)`, with roots `±√(K_i/T)` (one positive), where `1/(sT)` (roots `±j√(K_i/T)`) is meant for its statement "1st order CLS to M.S"; the notation `K_i/S` and `K_i/ST` is mixed. Its other statement, "2nd order CLS to unstable", is right (§8). The **proportional-controller formulas and the three "Effects" lines are right** (`ω_n√K_p`, `ζ/√K_p`, `e_ss = A · 2ζ/(K_pω_n)`; `ζω_n` and `t_s` constant, `ζ ↓`, overshoot `↑`, `ω_d ↑`, `t_r ↓` for `K_p > 1`), and so is "2nd order CLS to unstable" for the integral controller on the type-1 second-order plant (zoomed crop; §8).
  - **p. 4.81:** the force–current analogy prints `Q` for the analogue of the position and `V = dQ/dt` (the analogue of `x` is the **flux linkage** `ψ`, `ψ̇ = v`); "`st`" appears for "`dt`" (§9.2).
  - **Not defects** (checked): p. 4.74 (Method 4: a CCF with `B = [0 0 b]ᵀ` and an OCF with `C = [c 0 0]`, `b, c ≠ 0`, are controllable and observable respectively); the mechanical elements and the force–voltage analogy on pp. 4.80 – 4.81 (they are the Day 14 material); the PD remark on p. 4.79 (`ζ' = ζ + K_dω_n/2` for `K_p = 1`); the PI, PD and PID effects on p. 4.79 are plausible, but I quote my own table and examples, not theirs.

**Standard results not taken from those pages, so derived and verified in this repository** (`tools/verify_day19.py`): the state models of the RLC, RC and mass–spring–damper systems (symbolically); the controllable, observable, diagonal and Jordan forms (300 + 200 random transfer functions, exact Jordan check), the signal-flow graph of the CCF by Mason's rule (40 cases); `C(sI − A)⁻¹B + D` against a symbolic inverse (80 systems), the `2 × 2` shortcut (200), the similarity invariants (200); `e^{At}` by five routes (120 matrices) and its properties (100); the solution of the state equation against numerical integration (48 systems), the modal form (200) and the stability rule (264); the **Kalman tests in exact arithmetic on 400 random systems** against the Hautus test (352), the Gramians (400), the diagonal test (300), the Jordan-block test (300), the cancellation test (300), state feedback (150) and Ackermann's formula (100); the extrema of the lead and lag phase on 200 random cases each (maximum phase, its frequency and the magnitude there; the symmetry about `ω_m` for the lead), the tables of `φ_m` and `α`; both compensator designs simulated (margins, closed-loop poles, step and ramp responses, bandwidth, `K_v`) with their comparisons (the plain gain `K = 1.6`; the lead that lowers the margin; the lag with `T = 1` and `T = 10`); the P, I and PD formulas on 100 random loops each, the PID zero condition, the five-controller table; the symbolic analogies; and the practice answers P1 – P6.

**Not verified numerically:** the rule that the order of a circuit model equals the number of independent energy stores (I checked only the examples in the note; it can fail with capacitor loops or inductor cut-sets); the **characterisation of a state-transition matrix** (`φ(0) = I`, `φ(t₁ + t₂) = φ(t₁)φ(t₂)`) as a theorem (I tested the listed properties and the four options of Q6, not the converse); the "if and only if" form of pole placement and the multi-input case (I tested single-input Ackermann only); physical and practical remarks (noise amplification by a lead or a D term, the practical limit of about `60°` from one lead section, the Ziegler–Nichols tuning rule beyond the double-zero identity); the handbook's tables of the effects of PI, PD and PID (p. 4.79); and the claim that no question on lead, lag or PID was asked in 2019 – 2026, which rests on my sweep of the Control questions. The margin function of `control_lib.py` uses the principal value of the angle, so it is right only when the total lag stays above `−360°` (true for every loop here).

**About the answer keys and the figures.** The keys of 2023, 2024, 2025 and 2026 have a text layer and were compared directly by the verifier: 2023 Q43 **A**, 2024 Q53 **A;C**, 2025 Q53 **B**, 2026 Q11 **A**, 2026 Q41 **C**. The **2019 and 2021 question papers and keys are scanned images**, so 2019 Q33 **A** and 2021 Q33 **D** were read by eye, and the verifier cannot compare them with a text layer; the circuit of 2021 Q33 is as I read it from the page. **2024 Q53:** the official key reads `A;C` and my own solution agrees. The question figures in §10 (`d19_q2021_33`, `d19_q2023_q2026`, `d19_q2024_53`, `d19_q2025_53`) are **redrawn from my readings**, not copies of the papers, and all the other figures are generated by `tools/make_figures_day19.py`, every plotted number coming from `tools/control_lib.py`.

**Recommended practice:** Gate-O-Pedia pp. 4.68 – 4.81 after this note, with the corrections above in mind; a standard control text (Nise, Ogata or Kuo) for canonical forms, observers and compensator design with more worked examples, or the NPTEL and MIT OCW control lectures (I did not extract their text for this note); then `Day19_Conceptual_Questions.md`.
