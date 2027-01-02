# Day 14 — 20 Conceptual Questions (Transfer Functions, Block Diagrams and Signal-Flow Graphs)

**Companion to:** `Day14_Transfer_Functions_Block_Diagrams_and_SFG.md` (read §1–§9 first)
**Time:** 40 minutes, pencil and paper. A calculator helps for Q1 and Q5.
**Format:** GATE style. Each question tests **one idea**, and the wrong options are the mistakes students actually make.

| Type | How it works | Self-score |
|---|---|---|
| **MCQ** | exactly one correct option | 1 mark if right |
| **MSQ** | one or more correct options; **no partial credit** | 1 mark only if your set is exactly right |
| **NAT** | type a number, no options | 1 mark if right |

Every number in the solutions is re-checked by `tools/verify_day14.py` (each block diagram and each option by writing its node equations and solving them with sympy, Mason's formula against an independent nodal solver, the DC-motor and mass–spring–damper transfer functions from their differential equations, and the feedback numbers by measurement with scipy), and each answer was also derived by hand. Unless a question says otherwise, **feedback is negative**, `s` is the Laplace variable, and every initial condition is zero.

## What is in the set

| # | Type | Concept | Level | Review in the Day 14 note |
|---|---|---|---|---|
| 1 | NAT | Zero-state plus zero-input response | Easy | §2 |
| 2 | MCQ | What a transfer function is, and is not | Easy | §2 |
| 3 | NAT | The damper in the force–current analogy | Medium | §2 |
| 4 | MSQ | Transfer functions of a mass–spring–damper | Medium | §2 |
| 5 | NAT | The time constant of a DC motor | Medium | §2 |
| 6 | NAT | A closed-loop pole with non-unity feedback | Easy | §3 |
| 7 | MCQ | Positive feedback | Easy | §3 |
| 8 | MCQ | Moving a take-off point | Easy | §3 |
| 9 | MSQ | Block-diagram equivalences and loading | Medium | §3 |
| 10 | NAT | A disturbance at the plant input | Medium | §4 |
| 11 | NAT | Sensitivity to the sensor | Medium | §5 |
| 12 | NAT | Trading gain for bandwidth | Medium | §5 |
| 13 | MSQ | Definitions for signal-flow graphs | Medium | §6, §7 |
| 14 | NAT | Mason's formula with touching loops | Hard | §7 |
| 15 | MCQ | A unity self-loop in the middle of a path | Hard | §7 |
| 16 | NAT | The ratio of two inner nodes | Hard | §7 |
| 17 | NAT | Two loops that overlap | Medium | §3, §7 |
| 18 | MCQ | A feedback loop that carries something | Hard | §10 (2026 Q19) |
| 19 | MSQ | What feedback does | Medium | §5 |
| 20 | MCQ | Facts about Mason's formula | Hard | §7 |

---

## Part A: The transfer function and its models

### Q1 · NAT
A system obeys `y′(t) + 2y(t) = 2x(t)`. The input is a unit step `x(t) = u(t)` and the initial condition is `y(0) = 3`. The value of `y(1)` is ______ (round off to two decimal places).

### Q2 · MCQ
Which statement about the transfer function `H(s)` of a linear time-invariant system is correct?

- (A) `Y(s)/X(s)` equals `H(s)` whatever the initial conditions are
- (B) `H(s)` changes when a different input signal is applied
- (C) `H(s)` is the Laplace transform of the impulse response, and a non-zero initial state adds a separate zero-input term to the output
- (D) The system `y(t) = x²(t)` has a transfer function, because `Y(s)` can still be divided by `X(s)`

### Q3 · NAT
A mechanical system has a mass `M = 2 kg`, a damper `B = 4 N·s/m` and a spring `K = 8 N/m`. It is modelled by a **parallel RLC circuit** using the **force–current** analogy (force ↔ current, velocity ↔ voltage, with every mechanical unit taken as the numerically equal electrical unit). The resistance `R` of the circuit is ______ Ω.

### Q4 · MSQ
A mass `M` is driven by a force `f(t)` against a spring `K` and a viscous damper `B`, so `M x″ + B x′ + K x = f`. Which statements are true? (`v = x′` is the velocity.)

- (A) `X(s)/F(s) = 1/(Ms² + Bs + K)`
- (B) `V(s)/F(s) = s/(Ms² + Bs + K)`
- (C) The DC gain of `X(s)/F(s)` is `1/B`
- (D) If `B = 0`, the poles are at `±j√(K/M)`

### Q5 · NAT
An armature-controlled DC motor with a load has `R_a = 2 Ω`, `J = 0.05 kg·m²`, `B = 0.1 N·m·s/rad` and `K_t = K_b = 0.2` (SI units). The armature inductance is negligible. Writing `Θ(s)/V_a(s) = K_m/(s(τs + 1))`, the time constant is `τ = ` ______ s (round off to two decimal places).

---

## Part B: Block-diagram algebra and what feedback does

### Q6 · NAT
A plant `G(s) = 10/(s + 1)` is in a **negative** feedback loop with `H = 0.5`. The closed-loop pole is at `s = ` ______ (round off to two decimal places).

### Q7 · MCQ
A plant `G(s) = 4/(s + 2)` is connected in a loop with **positive** unity feedback. The closed-loop transfer function is

- (A) `4/(s + 6)`
- (B) `4/(s − 2)`
- (C) `(s + 2)/(s − 2)`
- (D) `4/(s + 2)`

### Q8 · MCQ
A signal `X` enters a block `G`, and a branch is taken off at the **input** of `G`. The take-off point is moved to the **output** of `G`. To keep the branch signal equal to `X`, a block must be put in that branch with transfer function

- (A) `G`
- (B) `1/G`
- (C) `1`
- (D) `G²`

### Q9 · MSQ
Which of the following are correct?

- (A) A summer that follows a block `G` can be moved ahead of it if a block `1/G` is put on the summer's other input
- (B) Two summers that follow each other (no take-off point between them) may be interchanged
- (C) A take-off point may be moved from after a summer to before it with no other change
- (D) Two identical RC low-pass sections joined directly have a transfer function equal to the product of the two one-section transfer functions

### Q10 · NAT
A unity-feedback loop (`H = 1`) has a forward path `G₁ = 4` followed by `G₂ = 2/(s + 1)`. A **constant disturbance** `d` is added to the signal between `G₁` and `G₂`. The DC gain from `D` to the output `Y` (that is, `Y/D` at `s = 0`) is ______ (round off to two decimal places).

### Q11 · NAT
In `T = G/(1 + GH)` the forward gain is `G = 50` and the feedback gain is `H = 0.2`. The sensitivity of `T` to the feedback path, `S_H^T = (H/T)(∂T/∂H)`, is ______ (round off to two decimal places).

### Q12 · NAT
A plant `20/(0.05s + 1)` is placed in a **unity** negative feedback loop. The closed-loop `−3 dB` bandwidth is ______ rad/s.

---

## Part C: Signal-flow graphs and Mason's formula

### Q13 · MSQ
Which statements about signal-flow graphs are true?

- (A) A source (input) node has only outgoing branches, and a sink (output) node has only incoming branches
- (B) Two loops that have no node in common are non-touching loops
- (C) A forward path may visit the same node twice, as long as it does not use the same branch twice
- (D) In a block-diagram-to-graph conversion, a block becomes a branch and a summer becomes a node

### Q14 · NAT
A signal-flow graph has the branches shown: `R → a` (`1`), `a → b` (`2`), `b → c` (`3`), `c → C` (`1`), a skip branch `a → c` (`4`), and two return branches `b → a` (`−1/2`) and `c → b` (`−1`).

![The graph of Q14](figures/d14_q14_sfg.png)

The overall gain `C/R` is ______ (round off to two decimal places).

### Q15 · MCQ
In a signal-flow graph the input `R` goes to an intermediate node `a` with gain `1`, the node `a` has a **self-loop of gain `1`**, and `a` goes to the output `C` with gain `G`. Solving the node equations exactly, the gain `C/R` is

- (A) `G`
- (B) unbounded: the denominator of Mason's formula is zero
- (C) `G/2`
- (D) `−G`

### Q16 · NAT
A graph has the branches `R → x₁` (`1`), `x₁ → x₂` (`2`), `x₂ → x₃` (`3`) and a return branch `x₃ → x₁` (`−0.1`). The ratio of the **node values** `x₃/x₁` is ______ (round off to two decimal places).

### Q17 · NAT
A block diagram has a forward path `G₁ → G₂ → G₃`. The feedback `H₁` is taken from the **output of `G₂`** back to the summer in front of `G₁`, and the feedback `H₂` is taken from the **output of `G₃`** back to a summer between `G₁` and `G₂`. Both feedbacks are negative.

![The two overlapping loops of Q17](figures/d14_nested_loops.png)

With `G₁ = 2`, `G₂ = 1/(s + 1)`, `G₃ = 3`, `H₁ = 1` and `H₂ = 1/2`, the DC gain `C/R` at `s = 0` is ______ (round off to two decimal places).

---

## Part D: Putting it together

### Q18 · MCQ
A reference `R` enters a summer whose other (negative) input is a signal `f`; the summer's output is `e = R − f`. The error `e` drives two blocks, `A = 1/(s + 2)` and `B = 2/(s + 2)`. The output of `A` is `C`. A second summer forms `f = C − B·e`. The transfer function `C/R` is

- (A) `1/(s + 3)`
- (B) `1/(s + 1)`
- (C) `1/(s + 5)`
- (D) `1/(s + 2)`

### Q19 · MSQ
Which statements about negative feedback `T = G/(1 + GH)` are true?

- (A) Wherever `|1 + GH| > 1`, the sensitivity `S_G^T` has magnitude less than `1`
- (B) For a large loop gain `GH` the sensitivity `S_H^T` tends to `0`, so feedback makes `T` insensitive to the sensor
- (C) For a plant `K/(τs + 1)` in unity feedback, the product of the DC gain and the bandwidth stays `K/τ`
- (D) Positive feedback always makes a system unstable

### Q20 · MCQ
Which statement about Mason's gain formula is correct?

- (A) A unity-gain self-loop on an intermediate node can always be ignored
- (B) Only loops with negative gain are included in `Δ`
- (C) A self-loop on the input node `R` itself does not change the ratio `C/R`, but it does change the ratio of `C` to the external signal that feeds `R`
- (D) Two loops that share a node are non-touching if they use different branches

---

## Score yourself

<details>
<summary><b>Answer key (open after you finish all 20)</b></summary>

| Q | Answer | Q | Answer |
|---|---|---|---|
| 1 | 1.27 (range 1.27 to 1.27) | 11 | -0.91 (range -0.91 to -0.91) |
| 2 | C | 12 | 420 (range 420 to 420) |
| 3 | 0.25 (range 0.25 to 0.25) | 13 | A, B, D |
| 4 | A, B, D | 14 | 3.33 (range 3.33 to 3.33) |
| 5 | 0.42 (range 0.41 to 0.43) | 15 | B |
| 6 | -6.00 (range -6.00 to -6.00) | 16 | 6.00 (range 6.00 to 6.00) |
| 7 | B | 17 | 1.33 (range 1.33 to 1.33) |
| 8 | B | 18 | B |
| 9 | A, B | 19 | A, C |
| 10 | 0.22 (range 0.22 to 0.22) | 20 | C |

**How to read your score**

| Score | What to do |
|---|---|
| 17–20 | You are ready for Day 15 (time response of first- and second-order systems). |
| 13–16 | Re-read the "Review" section for each question you missed, then redo only those questions tomorrow. |
| 12 or less | Re-read §1–§9 of the Day 14 note, redo the worked examples with the solution covered, then retake this set after 24 hours. |

Keep a note of **why** each miss happened: the zero-input term left out, `1/R` against `R` in the analogy, the `1 +` dropped from `1 + GH`, `G` against `1/G` when a take-off point moves, the sign of positive feedback, `S_G` confused with `S_H`, a node visited twice, a loop that was never listed, or touching loops counted as non-touching.

</details>

## Solutions

<details>
<summary><b>Q1 · Zero-state plus zero-input response</b></summary>

**Answer: 1.27.**

Transform with the initial value: `sY − 3 + 2Y = 2/s`, so `Y(s) = 2/(s(s + 2)) + 3/(s + 2)`. The first term is `G(s)X(s)` with `G = 2/(s + 2)`: the **zero-state** response `1 − e^{−2t}`. The second term is the **zero-input** response `3e^{−2t}`, which the transfer function knows nothing about. Adding them,

`y(t) = 1 + 2e^{−2t}`,  `y(1) = 1 + 2e^{−2} = 1.2707`.

A student who computes the output from `H(s)` alone gets `1 − e^{−2} = 0.8647`: the transfer function describes the response to the input **with zero initial conditions**.

*Review:* §2.
</details>

<details>
<summary><b>Q2 · What a transfer function is, and is not</b></summary>

**Answer: C.**

(C) is the definition: `H(s) = L{h(t)}`, and for a non-zero initial state the output is `H(s)X(s)` plus a zero-input term (Q1 shows it). (A) is false: with `y(0) = 3` in Q1 the ratio `Y/X` is not `2/(s + 2)`, it also contains the `3/(s + 2)` term and changes with the input. (B) is false: `H(s)` is a property of the system, not of the input. (D) is false: for `y = x²` the ratio is `(s + 1)/(s + 2)` with `x = e^{−t}` but `(s + 2)/(s + 4)` with `x = e^{−2t}`, so no single `H(s)` exists; the transfer function needs **linearity** (and time invariance).

*Review:* §2.
</details>

<details>
<summary><b>Q3 · The damper in the force–current analogy</b></summary>

**Answer: 0.25.**

In the force–current analogy, mass → capacitance (`C = M = 2 F`), spring → inductance `L = 1/K = 0.125 H`, and the damper → **conductance** `1/R = B`, so `R = 1/B = 0.25 Ω`. Check: the impedance of the parallel circuit gives `v/i = 1/(sC + 1/R + 1/(sL)) = s/(Cs² + s/R + 1/L) = s/(2s² + 4s + 8)`, which is `V/F = s/(Ms² + Bs + K)` of the mechanical system. The answer `4` is the **force–voltage** (series RLC) result, where the damper is the resistance `R = B`.

*Review:* §2.
</details>

<details>
<summary><b>Q4 · Transfer functions of a mass–spring–damper</b></summary>

**Answer: A, B, D.**

Transforming `M x″ + B x′ + K x = f` with zero initial conditions gives `(Ms² + Bs + K)X = F`. (A) is `X/F = 1/(Ms² + Bs + K)`. (B) multiplies by `s` for the velocity: `V/F = s/(Ms² + Bs + K)`. (C) is false: at DC the force is balanced by the **spring**, `X/F(0) = 1/K`, and the damper takes no force at rest. (D) is true: with `B = 0` the denominator is `Ms² + K`, and the roots are `±j√(K/M)`, an undamped oscillation.

*Review:* §2.
</details>

<details>
<summary><b>Q5 · The time constant of a DC motor</b></summary>

**Answer: 0.42.**

With `L_a = 0`, `Θ/V_a = K_t/(s(R_aJ s + R_aB + K_tK_b))`, so `τ = R_aJ/(R_aB + K_tK_b) = 2(0.05)/(2(0.1) + 0.2(0.2)) = 0.1/0.24 = 0.4167 s`. The poles of `Θ/V_a` are `0` and `−1/τ = −2.4`. The back-emf adds damping `K_tK_b/R_a = 0.02` to the friction, so `τ = J/(B + K_tK_b/R_a) = 0.05/0.12`. The answer `0.5 = J/B` forgets the back-emf.

*Review:* §2 (Ex 3).
</details>

<details>
<summary><b>Q6 · A closed-loop pole with non-unity feedback</b></summary>

**Answer: −6.00.**

`T = G/(1 + GH) = (10/(s + 1))/(1 + 5/(s + 1)) = 10/(s + 6)`, so the pole is at `−6`. Forgetting `H` (using `H = 1`) gives `10/(s + 11)` and the pole `−11`; ignoring the feedback altogether leaves the open-loop pole at `−1`.

*Review:* §3.
</details>

<details>
<summary><b>Q7 · Positive feedback</b></summary>

**Answer: B.**

For positive feedback `T = G/(1 − GH) = (4/(s + 2))/(1 − 4/(s + 2)) = 4/(s + 2 − 4) = 4/(s − 2)`. The pole moves from `−2` to `+2`, so the loop is unstable. (A) is the **negative** feedback result `4/(s + 6)`. (C) is `1/(1 − GH)`, with the numerator `G` forgotten. (D) is the open loop.

*Review:* §3.
</details>

<details>
<summary><b>Q8 · Moving a take-off point</b></summary>

**Answer: B.**

After the move the signal at the take-off is `G X`. To get back `X` the branch must be multiplied by `1/G`. Option (A) gives `G²X`, (C) leaves `GX`, and (D) gives `G³X`: each differs from `X` unless `G = 1`. Mnemonic: moving a take-off **past** a block in the direction of the flow puts `1/G` in the branch, and moving it **against** the flow puts `G` in.

*Review:* §3.
</details>

<details>
<summary><b>Q9 · Block-diagram equivalences and loading</b></summary>

**Answer: A, B.**

(A) is true: `G X₁ + X₂ = G(X₁ + X₂/G)`. (B) is true: summation is commutative and associative, `(X₁ − X₂) + X₃ = (X₁ + X₃) − X₂`. (C) is false: after the summer the signal is `X₁ − X₂`, but ahead of it the signal is `X₁`; an **extra summer** (subtracting `X₂` again) is needed to rebuild it. (D) is false: the second section loads the first, and the exact transfer function is `1/(R²C²s² + 3RCs + 1)`; at `ω = 1/(RC)` its magnitude is `1/3`, while the product of the two one-section functions gives `1/2`.

*Review:* §3.
</details>

<details>
<summary><b>Q10 · A disturbance at the plant input</b></summary>

**Answer: 0.22.**

With `D` added between `G₁` and `G₂`, `Y/D = G₂/(1 + G₁G₂H) = (2/(s + 1))/(1 + 8/(s + 1)) = 2/(s + 9)`, whose DC value is `2/9 = 0.2222`. The tempting answer `1/(1 + G₁) = 0.2` forgets that the disturbance also passes through `G₂(0) = 2`: the general DC value is `G₂(0)/(1 + G₁(0)G₂(0))`. Without feedback the disturbance would reach the output with gain `G₂(0) = 2`.

*Review:* §4.
</details>

<details>
<summary><b>Q11 · Sensitivity to the sensor</b></summary>

**Answer: −0.91.**

`S_H^T = −GH/(1 + GH)` with `GH = 50 × 0.2 = 10`, so `S_H^T = −10/11 = −0.909`. (The sensitivity to the forward path is `S_G^T = 1/(1 + GH) = 1/11 = 0.09`.) Feedback copies a change of the sensor almost one-for-one into `T`: a `+1 %` error in `H` gives about `−0.91 %` in `T`.

*Review:* §5.
</details>

<details>
<summary><b>Q12 · Trading gain for bandwidth</b></summary>

**Answer: 420.**

The closed loop is `T = 20/(0.05s + 1 + 20) = 20/(0.05s + 21)`: the DC gain falls to `20/21` and the pole moves to `s = −21/0.05 = −420`, so the bandwidth is **`420 rad/s`** (the open-loop bandwidth was `1/0.05 = 20 rad/s`). The bandwidth grew by the factor `1 + K = 21`, the DC gain shrank by the same factor, and the product of gain and bandwidth is unchanged at `K/τ = 400`. Answering `20` is the open-loop value.

*Review:* §5.
</details>

<details>
<summary><b>Q13 · Definitions for signal-flow graphs</b></summary>

**Answer: A, B, D.**

(A) and (B) are the definitions. (C) is false: a forward path (and a loop) **may not visit a node twice**. For the graph `R → a` (`1`), `a → b` (`2`), `b → a` (`−1`), `a → C` (`3`), the true gain is `C/R = 3/(1 + 2) = 1`. Counting the "path" `R a b a C` (gain `−6`) as a second forward path would give `(3 − 6)/3 = −1`. (D) is the conversion rule: a block is a branch with the block's gain, and a summer is a node (a minus sign goes onto the incoming branch).

*Review:* §6, §7.
</details>

<details>
<summary><b>Q14 · Mason's formula with touching loops</b></summary>

**Answer: 3.33.**

**Forward paths:** `R a b c C` has gain `1·2·3·1 = 6`, and `R a c C` has gain `1·4·1 = 4`. **Loops:** `(a b)` has gain `2(−½) = −1`, `(b c)` has gain `3(−1) = −3`, and `(a c b)` (along `a → c`, back through `c → b`, then `b → a`) has gain `4(−1)(−½) = +2`. Every pair of loops shares a node, so there are no non-touching pairs: `Δ = 1 − (−1 − 3 + 2) = 3`. Both forward paths touch all three loops, so `Δ₁ = Δ₂ = 1`.

`C/R = (6 + 4)/3 = 10/3 = 3.33`.

A nodal solution agrees. The loop `(a c b)` has a **positive** gain; leaving it out gives `Δ = 5` and the wrong answer `2`.

*Review:* §7.
</details>

<details>
<summary><b>Q15 · A unity self-loop in the middle of a path</b></summary>

**Answer: B.**

The node equation at `a` is `x_a = R + 1·x_a`, which has no solution for `R ≠ 0`: `Δ = 1 − 1 = 0` and the gain is **unbounded**. For a self-loop of gain `g` the result is `C/R = G/(1 − g)`: `g = −1` gives `G/2` (option C) and `g = 2` gives `−G` (option D); `g = 1` is the singular case. Option (A) is what you get by **ignoring** the loop. The handbook says such a loop "can be ignored" to get a finite answer, but that is an exam convention, not mathematics; if a problem gives this loop, recheck the graph.

*Review:* §7.
</details>

<details>
<summary><b>Q16 · The ratio of two inner nodes</b></summary>

**Answer: 6.00.**

`x₁` is **not** a source node (the return branch enters it), so Mason cannot be applied from `x₁`. Use the node equations: `x₂ = 2x₁`, `x₃ = 3x₂ = 6x₁`, so `x₃/x₁ = 6` exactly; the return branch changes the value of `x₁` but not the ratio. Equivalently `x₃/x₁ = (x₃/R)/(x₁/R) = (6/1.6)/(1/1.6) = 6`. Treating `x₁` as a source and keeping the return loop gives `6/(1 + 0.6) = 3.75`, which is wrong.

*Review:* §7.
</details>

<details>
<summary><b>Q17 · Two loops that overlap</b></summary>

**Answer: 1.33.**

There is one forward path `G₁G₂G₃` and two loops, `−G₁G₂H₁` and `−G₂G₃H₂`. Both pass through `G₂`, so they **touch**: `Δ = 1 + G₁G₂H₁ + G₂G₃H₂` with no product term. Then `C/R = G₁G₂G₃/(1 + G₁G₂H₁ + G₂G₃H₂) = 6/(s + 1 + 2 + 1.5) = 6/(s + 4.5)`, and at `s = 0` this is `6/4.5 = 4/3 = 1.33`. Treating the two loops as non-touching would add the product `(2)(1.5)` to `Δ` and give `6/7.5 = 0.80`.

*Review:* §3, §7.
</details>

<details>
<summary><b>Q18 · A feedback loop that carries something</b></summary>

**Answer: B.**

`C = A e` and `f = C − B e = (A − B)e`, with `e = R − f`. Then `e = R/(1 + A − B)` and `C/R = A/(1 + A − B)`. With `A = 1/(s + 2)` and `B = 2/(s + 2)`: `1 + A − B = 1 − 1/(s + 2) = (s + 1)/(s + 2)`, so `C/R = 1/(s + 1)`. (A) `1/(s + 3)` is `A/(1 + A)`, ordinary unity feedback. (C) `1/(s + 5)` is `A/(1 + A + B)`, with the sign of `B` reversed. (D) `1/(s + 2)` is just `A`, which is correct only when `A = B` makes the feedback signal zero, as in 2026 Q19.

*Review:* §10 (2026 Q19).
</details>

<details>
<summary><b>Q19 · What feedback does</b></summary>

**Answer: A, C.**

(A) is true because `S_G^T = 1/(1 + GH)`. (B) is false: `S_H^T = −GH/(1 + GH) → −1` for large `GH` (`−0.91` at `GH = 10`), so **feedback copies the sensor's errors**. (C) is true: `T = K/(τs + 1 + K)` has DC gain `K/(1 + K)` and bandwidth `(1 + K)/τ`, whose product is `K/τ`. (D) is false: positive feedback on `1/(s + 1)` with `H = ½` gives `1/(s + ½)`, a stable system; positive feedback is unstable only when the pole actually crosses into the right half-plane (Q7 does this).

*Review:* §5.
</details>

<details>
<summary><b>Q20 · Facts about Mason's formula</b></summary>

**Answer: C.**

(C) is true: for `X → R (1)`, a self-loop `H` at `R` and `R → C (G)`, the value at `R` is `X/(1 − H)` but the ratio `C/R` is just `G`; the self-loop is part of `C/X = G/(1 − H)`. (A) is false: a unity self-loop at an intermediate node makes `Δ = 0` (Q15). (B) is false: loops of positive gain are normal (the product of two negative feedbacks, or `+G₄H₁H₂` in Ex 10) and must be included. (D) is false: two loops that share a **node** touch, even if they use different branches; take the chain `R → x₁ → x₂ → x₃ → C` (gains `1, G₁, G₂, G₃`) with return branches `x₂ → x₁` (`−H₁`), `x₃ → x₂` (`−H₂`) and `C → x₃` (`−H₃`): the loops `(x₁x₂)` and `(x₂x₃)` share `x₂`, so counting them as non-touching would add a term `G₁H₁G₂H₂` that is not in `Δ`, and the result would disagree with the nodal solution (only `(x₁x₂)` and `(x₃C)` are non-touching).

*Review:* §7.
</details>
