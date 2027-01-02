# Day 14 — Control Systems I: Transfer Functions, Block Diagrams and Signal-Flow Graphs

**Covers:** what a control system is (components, open loop, closed loop, the **feedback principle**) · the **transfer function** (definition, zero initial conditions, poles, zeros, electrical and mechanical models, the analogies, the DC motor) · **block-diagram algebra** (series, parallel, negative and positive feedback, moving summers and take-off points, the loading caveat) · **two inputs, disturbances and MIMO** · **what feedback does** (sensitivity, disturbance rejection, the gain–bandwidth trade, rate feedback) · **signal-flow graphs** (definitions, block-diagram conversion) and **Mason's gain formula** with its special cases
**Matches:** Day 14 of `03_Study_Plans/20_Day_Plan_Networks_Signals_Control.md` (Gate-O-Pedia pp. 4.1 – 4.7)
**Time:** about 6 hours
**Companion:** `Day14_Conceptual_Questions.md` (20 GATE-style conceptual questions with solutions)
**Needs from earlier days:** Day 11 (the Laplace transform, poles and zeros), Day 3 (RC and RLC circuits and their equations), Day 8 (LTI systems and the impulse response).

> **Why this day matters.** Five past questions land on today's tools, **8 marks** in all: **2019 Q32** (2 marks), **2021 Q13** (1), **2023 Q42** (2), **2025 Q56** (2) and **2026 Q19** (1). Each is a block diagram or a signal-flow graph that has to be reduced to one transfer function. I could find none in 2020, 2022 or 2024. Every one of the five is solved reliably by **writing the node equations** (one equation per summer and per block) instead of hunting for a reduction rule, and that is the habit this note builds. The day is also the foundation of the control block: the closed-loop transfer function `G/(1 + GH)` is the object whose **poles** you study on Days 15 – 17 and whose **frequency response** you study on Day 18.

Every number in this note is re-checked by `tools/verify_day14.py` (242 checks). Every block-diagram result is obtained by writing the node equations of the diagram and solving them with sympy, so it does not depend on the reduction rules being tested; Mason's gain formula is compared with an independent nodal solver on more than 300 random graphs (more than 1,400 node values, exact rational arithmetic); the DC-motor transfer function is derived from its two differential equations; the feedback numbers (sensitivity, bandwidth, overshoot) are measured with scipy; and the answers to the five past questions are compared with the official keys (2023, 2025 and 2026 from the answer-key PDFs; 2019 and 2021 are scanned keys, read by eye).

## How to use this note

| Step | What | Time |
|---|---|---|
| 1 | Read §1–§2 (components, feedback principle, the transfer function). **Do Ex 1 – Ex 3 with the solution covered** | 50 min |
| 2 | Read §3–§4 (block-diagram algebra, two inputs). **Do Ex 4 – Ex 6** | 55 min |
| 3 | Read §5 (what feedback does). **Do Ex 7 and Ex 8** | 35 min |
| 4 | Read §6–§7 (signal-flow graphs, Mason). **Do Ex 9 and Ex 10** | 60 min |
| 5 | Read §8–§9 (MIMO, the characteristic equation). **Do Ex 11** | 25 min |
| 6 | Do §10: the five past-year questions. Try each one from the paper first | 40 min |
| 7 | Do §11 practice, then read §12 (mistakes) | 40 min |
| 8 | Take the **20 conceptual questions** (timed), then copy §13 onto your Control formula sheet | 45 min |

---

## 1. Control systems: components, open loop, closed loop and the feedback principle

### 1.1 The components

The syllabus line is "basic control system components". Every loop you will meet is built from the same five parts:

| Part | Its job | Typical hardware |
|---|---|---|
| **Plant** (process) | the thing being controlled, with transfer function `G(s)` | motor and load, furnace, aircraft |
| **Sensor** (measuring element) | turns the output into a signal the loop can compare, with transfer function `H(s)` | tachogenerator (speed), potentiometer or synchro (angle), thermocouple |
| **Error detector** (summer) | forms `e = r − b` | a pair of potentiometers, a synchro pair, an op-amp subtractor |
| **Controller** | turns the error into the actuating signal: a gain, a lead or lag network, a PID (Day 19) | op-amp circuit, microcontroller |
| **Actuator** | supplies the power that moves the plant | DC servo motor, valve, power amplifier |

The signals: the **reference** `r(t)` (what you want), the **output** `c(t)`, the **feedback** `b(t)` (the sensor's reading of the output), the **error** `e(t) = r − b`, a **disturbance** `d(t)` (an unwanted input that acts on the plant) and **noise** `n(t)` (added by the sensor). The hardware examples are ordinary textbook material; I did not verify them here.

### 1.2 Open loop and closed loop

| | Open loop | Closed loop |
|---|---|---|
| Structure | reference → controller → plant → output; nothing looks at the output | the output is measured and compared with the reference; the error drives the plant |
| Transfer function | `G` | `G/(1 + GH)` |
| Accuracy | as good as the calibration of `G` | set by `H` when `GH` is large (§5.1) |
| Disturbances | passed straight to the output | reduced by the factor `1 + GH` (§4) |
| Stability | stable if `G` is stable | can be lost: the poles are the roots of `1 + GH = 0` |
| Cost and complexity | low | needs a sensor and a loop that must be designed |
| Examples | toaster timer, washing-machine cycle | thermostat, cruise control, a servo |

### 1.3 The feedback principle

![The closed loop: R, E, G, H, B and C](figures/d14_feedback_loop.png)

The summer subtracts the fed-back signal (**negative feedback**) and the loop equations are

`E = R − B`,  `B = H C`,  `C = G E`

Eliminating `E` and `B` gives the three transfer functions to remember:

**`C/R = G/(1 + GH)`**,  `E/R = 1/(1 + GH)`,  `B/R = GH/(1 + GH)`

`GH` is the **open-loop transfer function**: cut the loop at `B`, and `GH` is the gain from the summer's feedback input round to `B`. `1 + GH` is the **return difference**, and **`1 + G(s)H(s) = 0` is the characteristic equation**: its roots are the closed-loop poles (§9).

**The point of feedback.** When `GH ≫ 1` the closed-loop gain becomes `C/R ≈ 1/H`: the output follows the reference scaled by `1/H` **whatever `G` is**. With unity feedback (`H = 1`) the output follows the reference and the error is small. Precision comes from the **sensor** `H`, not from the powerful but sloppy plant `G`. §5 puts numbers on this, and shows what it costs.

---

## 2. The transfer function

### 2.1 Definition and the initial-condition rule

For a linear time-invariant system with input `x(t)` and output `y(t)`,

**`G(s) = Y(s)/X(s)` with every initial condition zero.**

Equivalent statements: `G(s)` is the Laplace transform of the impulse response `h(t)`, and `Y(s) = G(s)X(s)` is the **zero-state** response. The handbook (pp. 4.1 – 4.2) writes it `H(s)` and separates two cases: **(A)** initial conditions zero, so the transfer function exists and the output can be computed from it; **(B)** initial conditions not zero, so the transfer function is still found by setting them to zero, but **the output cannot be computed from the transfer function alone**.

**Ex 1. Initial conditions.** `y′ + 2y = 2x` with `x = u(t)` and `y(0) = 3`.

Transform with the initial value: `sY − 3 + 2Y = 2/s`, so `Y(s) = 2/(s(s + 2)) + 3/(s + 2)`. The first term is `G(s)X(s)` with `G = 2/(s + 2)`, the **zero-state** part `1 − e^{−2t}`. The second is the **zero-input** part `3e^{−2t}`. Adding them,

`y(t) = (1 − e^{−2t}) + 3e^{−2t} = 1 + 2e^{−2t}`

so `y(1) = 1 + 2e^{−2} = 1.2707`. The transfer function alone would give `0.8647`. (With `y(0) = 1` the two parts would cancel to a constant `1`.)

**Two things the transfer function needs.** The system must be **LTI**: a system such as `y = x²` has no transfer function, because the ratio `Y/X` changes with the input (`(s + 1)/(s + 2)` for `x = e^{−t}` and `(s + 2)/(s + 4)` for `x = e^{−2t}`). And it **hides** anything the input cannot excite or the output cannot show: `y″ + 4y′ + 3y = x′ + 3x` has `H = (s + 3)/((s + 1)(s + 3)) = 1/(s + 1)`, yet the mode `e^{−3t}` is present in the differential equation and appears whenever the initial conditions excite it (P5). Day 19 names this (an uncontrollable or unobservable mode).

### 2.2 Poles, zeros, order, DC gain

`G(s) = K (s − z₁)(s − z₂)… / ((s − p₁)(s − p₂)…)`. The **poles** `p` are the roots of the denominator (the natural modes), the **zeros** `z` the roots of the numerator, and the **order** is the degree of the denominator of the **cancelled** form. `G` is **proper** if the numerator degree is at most the denominator degree, and **strictly proper** if it is smaller. The **DC gain** is `G(0)` when there is no pole at the origin, and it is the final value of the unit-step response if the system is stable.

### 2.3 Building a transfer function

Write the physical equations, transform them with zero initial conditions, eliminate the internal variables and divide. For circuits, use impedances `R`, `sL`, `1/(sC)` and voltage division.

**Ex 2. Electrical and mechanical models, and the analogies.** A series `R`, `L`, `C` loop with the output taken across `C`:

`V_C/V_i = Z_C/(R + sL + Z_C) = 1/(LC s² + RC s + 1)`

A mass–spring–damper driven by a force `f`, `M x″ + B x′ + K x = f`, gives

`X/F = 1/(M s² + B s + K)`,  `V/F = s/(M s² + B s + K)`  (velocity `v = x′`)

and a rotating load `J θ″ + B θ′ + K θ = T` gives `Θ/T = 1/(J s² + B s + K)`. The damper between two moving points pushes with `F = B(v₂ − v₁)` (handbook p. 4.80). **The same equation means the same transfer function**, so each mechanical system has an electrical twin:

| Mechanical | Force–voltage analogy (series RLC, `F ↔ v`) | Force–current analogy (parallel RLC, `F ↔ i`) |
|---|---|---|
| mass `M` | inductance `L` | capacitance `C` |
| damper `B` | resistance `R` | conductance `1/R` |
| spring `K` | `1/C` | `1/L` |
| displacement `x` | charge `q` | flux linkage `φ` |
| velocity `v` | current `i` | voltage `v` |

Substituting the first column into `1/(M s² + B s + K)` gives `Q/V = 1/(L s² + R s + 1/C)` for the series loop, and `V/F = s/(M s² + B s + K)` becomes `v/i` of the parallel loop. **Trap:** in the force–current analogy the damper maps to `1/R`, not `R`: a `4 N·s/m` damper becomes a `0.25 Ω` resistor.

### 2.4 The armature-controlled DC motor

![The DC motor: electrical and mechanical parts, with the back-emf loop](figures/d14_dc_motor.png)

**Ex 3.** The electrical and mechanical equations are `L_a i′ + R_a i + K_b ω = v` and `J ω′ + B ω = K_t i`, with `θ′ = ω`. Transforming and eliminating `I_a` and `Ω`,

`Θ/V_a = K_t / ( s [ (L_a s + R_a)(J s + B) + K_t K_b ] )`

The term `K_t K_b` is the **back-emf loop**: the speed `ω` feeds a voltage `K_b ω` back against the supply, which is a negative feedback loop *inside the motor* (`Ω/V_a = G/(1 + G K_b)` with `G = K_t/((L_a s + R_a)(J s + B))`). For the small armature inductance of most servos, `L_a ≈ 0`:

**`Θ/V_a = K_m / ( s (τ s + 1) )`**,  `K_m = K_t/(R_a B + K_t K_b)`,  `τ = R_a J/(R_a B + K_t K_b)`

Written as `τ = J/(B + K_t K_b/R_a)`, the back-emf adds damping `K_t K_b/R_a` to the friction `B`. With `R_a = 1 Ω`, `J = 0.02`, `B = 0.1`, `K_t = K_b = 0.5`: `K_m = 0.5/0.35 = 1.4286` and `τ = 0.02/0.35 = 0.0571 s`. Keeping `L_a = 1 mH` moves the slow pole from `−1/τ = −17.5` to `−17.73 s⁻¹` (1.3 % away) and adds a fast pole at `−987 s⁻¹ ≈ −R_a/L_a`, far to the left, which is why dropping `L_a` is safe. **This `K_m/(s(τs + 1))` is the standard position servo of Days 15 – 19.**

---

## 3. Block-diagram algebra

### 3.1 The three elements

A **block** multiplies a signal by its transfer function. A **summer** adds its inputs with their signs; it needs at least two inputs and has one output. A **take-off point** (pick-off) has one input and any number of outputs, and every output carries **the same signal**. The handbook (p. 4.2) stresses that a block diagram shows signal flow and assumes **no loading**: a block's transfer function is the same whatever it is connected to (§3.5 shows where that fails for real circuits).

### 3.2 The three basic reductions

- **Series:** `G₁G₂`.
- **Parallel** (common input, common summer): `G₁ ± G₂`, and with signs `+ + −` the result is `G₁ + G₂ − G₃` (handbook p. 4.4).
- **Feedback:** `G/(1 + GH)` for **negative** feedback, and **`G/(1 − GH)`** for **positive** feedback (handbook p. 4.5 boxes the positive case).

A loop with a **non-unity** `H` is equivalent to a unity-feedback loop around `G_u = G/(1 + G(H − 1))`, because `G_u/(1 + G_u) = G/(1 + GH)` (P6). If `H = 1`, `G_u = G`. `G_u` is only a bookkeeping device: it can have a pole in the right half-plane while the closed loop is stable.

### 3.3 Moving summers and take-off points

![Three rules: a summer past a block, a take-off past a block, a take-off past a summer](figures/d14_block_rules.png)

| Move | What the branch that did not pass through the block needs |
|---|---|
| a **summer** from after `G` to before `G` | a block `1/G` on the other input |
| a **summer** from before `G` to after `G` | a block `G` on the other input |
| a **take-off** from before `G` to after `G` | a block `1/G` in the branch |
| a **take-off** from after `G` to before `G` | a block `G` in the branch |
| a **take-off** across a **summer** | an extra summer to rebuild the signal |
| two summers side by side | they may be interchanged or merged into one summer |

Each rule is the statement that **the signal on every wire is unchanged**: for a summer, `G X₁ + X₂ = G (X₁ + X₂/G)`; for a take-off, a signal taken after `G` is `G X`, so multiplying by `1/G` returns `X`. A summer with three inputs can be split into two summers in series (handbook p. 4.5).

### 3.4 A strategy that always works

1. Label **every** wire.
2. Write one equation per summer (sum of its inputs with signs) and one per block (output = `G` × input).
3. Eliminate the internal signals. The answer is right even if you never use a reduction rule.

When you prefer the rules: combine series and parallel blocks, close the **inner** loops first, and when two loops **overlap** (they share a block) move a take-off point or a summer until the loops nest. If the diagram is a tangle, convert it to a signal-flow graph and use Mason (§7).

![Ex 4: two overlapping loops, both passing through G₂](figures/d14_nested_loops.png)

**Ex 4. Overlapping loops.** The feedback `H₁` is taken at `P`, the output of `G₂`, and `H₂` at the output `C` of `G₃`. The node equations are `e₁ = R − H₁P`, `a = G₁e₁`, `e₂ = a − H₂C`, `P = G₂e₂`, `C = G₃P`, and their solution is

**`C/R = G₁G₂G₃ / (1 + G₁G₂H₁ + G₂G₃H₂)`**

By the rules: move the `H₁` take-off from `P` to `C`, which changes `H₁` into `H₁/G₃`; the inner loop is then `G₂G₃/(1 + G₂G₃H₂)`, and the outer loop around `G₁` times that, with feedback `H₁/G₃`, gives the same result. Mason gives it in one step: one forward path, two loops that **touch** (both use `G₂`), so `Δ = 1 + G₁G₂H₁ + G₂G₃H₂`. With `G₁ = 2`, `G₂ = 1/(s + 1)`, `G₃ = 3`, `H₁ = 1`, `H₂ = ½`: `C/R = 6/(s + 4.5)`, with DC gain `4/3`. **Trap:** reducing as if `H₁` and `H₂` were nested (an inner loop that contains the other) gives the wrong denominator.

### 3.5 The loading caveat

![Two RC sections with no buffer: the exact response against the product of the two responses](figures/d14_loading.png)

**Ex 5.** Two identical `RC` low-pass sections are joined directly. Each alone has `1/(RCs + 1)`, but the second section **draws current from the first**, so the transfer functions do not multiply. Nodal analysis gives

`V₂/V_i = 1/(R²C²s² + 3RCs + 1)`

At `ω = 1/(RC)` the exact gain is `1/|3j| = 1/3`, whereas the product `1/(1 + j)²` gives `1/2`. The exact `−3 dB` frequency is `0.374/(RC)` against `0.644/(RC)` for the product. With an ideal **buffer** between the sections the product is exact. A block diagram draws two blocks in series; whether `G₁G₂` is right depends on whether the second loads the first, so **derive the transfer function of a physical network from the circuit, not from the product of its parts**.

---

## 4. Two inputs and disturbances

An LTI system with several inputs obeys **superposition**: to find the transfer function from one input, set every other input to zero and reduce.

![A disturbance entering at the plant input and a disturbance added at the output](figures/d14_disturbance.png)

**Ex 6.** With a disturbance `D` entering **between** `G₁` and `G₂`,

`Y/R = G₁G₂/(1 + G₁G₂H)`,  `Y/D = G₂/(1 + G₁G₂H)` `= (Y/R)/G₁`

and with `D` added **at the output**, `Y/D = 1/(1 + G₁G₂H)` (the sensitivity function). The **denominator is the same for every input**: the poles belong to the loop, not to where an input enters; only the numerator changes.

Numbers: `G₁ = K = 9`, `G₂ = 1/(s + 1)`, `H = 1`. The DC gain from the reference is `K/(1 + K) = 0.9`, and from a disturbance at the plant input it is `1/(1 + K) = 0.1`, against `1` with no feedback. **A constant disturbance of size `d` moves the output by `0.1 d` instead of `d`.** The final value is valid because this loop is stable.

---

## 5. What feedback does

### 5.1 Sensitivity

The **sensitivity** of `T` to a parameter `p` is `S_p^T = (p/T)(∂T/∂p)`, the fractional change of `T` per fractional change of `p`. For `T = G/(1 + GH)`:

**`S_G^T = 1/(1 + GH)`**,  **`S_H^T = −GH/(1 + GH)`**

**Ex 7.** `G = 99`, `H = 1` (`GH = 99`, `T = 0.99`). A `+1 %` change in `G` changes `T` by only `+0.0099 %`, but a `+1 %` change in `H` changes it by `−0.98 %`. **Feedback desensitises the closed loop to the forward path and copies every error of the feedback path**: for `GH ≫ 1`, `T ≈ 1/H`, so the sensor has to be better than the plant. With `GH = 10`, `|S_G| = 0.091` and `|S_H| = 0.909` (panel (c) below).

### 5.2 The price: gain for bandwidth

![What feedback does: gain, bandwidth, step response, sensitivity, rate feedback](figures/d14_feedback_effects.png)

For a first-order plant `K/(τs + 1)` in a unity-feedback loop, `T = K/(τs + 1 + K)`: the DC gain is `K/(1 + K)`, the time constant `τ/(1 + K)` and the bandwidth `(1 + K)/τ`. The **product of gain and bandwidth stays `K/τ`**: feedback trades gain for speed.

| `K` | DC gain of the loop | bandwidth for `τ = 1 s` | gain × bandwidth |
|---|---|---|---|
| 1 | 0.5 | 2 rad/s | 1 |
| 9 | 0.9 | 10 rad/s | 9 |
| 99 | 0.99 | 100 rad/s | 99 |

### 5.3 Rate feedback

**Ex 8.** A servo `K/(s(τs + 1))` with `H = 1 + K_h s` (position plus velocity feedback from a tachogenerator) has

`T = K / ( τ s² + (1 + K K_h) s + K )`

so the natural frequency `ω_n = √(K/τ)` does not change, while the damping ratio grows from `ζ = 1/(2√(Kτ))` to `ζ = (1 + K K_h)/(2√(Kτ))`. With `K = 100`, `τ = 0.5`: `ω_n = 14.14 rad/s`, `ζ = 0.0707` without rate feedback and `ζ = 0.778` with `K_h = 0.1`, and the step-response overshoot falls from **80 %** to **about 2 %** (panel (d); the second-order formulas are derived on Day 15 and are checked here by simulation).

### 5.4 What feedback can hurt

It lowers the gain (`K` becomes `K/(1 + K)`), it passes sensor noise to the output, and it can destroy stability: **positive** feedback on `3/(s + 1)` gives `3/(s + 1 − 3H)`, whose pole has crossed into the right half-plane once `H > 1/3` (P2). Positive feedback is **not** always unstable (`1/(s + 1)` with `H = ½` has its pole at `−0.5`), but it is the wrong sign for regulation.

---

## 6. Signal-flow graphs

### 6.1 Definitions

![The parts of a signal-flow graph](figures/d14_sfg_parts.png)

An SFG is a set of **nodes** (variables) joined by directed **branches**, each with a **gain** (transmittance). **The value of a node is the sum, over its incoming branches, of the gain times the value of the branch's source node**; an outgoing branch copies the value, so a node is a summer and a take-off point in one.

- **Source (input) node:** only outgoing branches. **Sink (output) node:** only incoming branches. **Mixed node:** both. (The handbook, p. 4.6, calls a mixed node an "initial node".)
- **Forward path:** a path from the input to the output in which **no node is visited twice**. **Loop:** a closed path in which no node is visited twice; a branch from a node to itself is a **self-loop**.
- **Non-touching loops** have **no common node**.

### 6.2 Block diagram to signal-flow graph

A **block** becomes a **branch** with the block's transfer function as its gain; a **summer** becomes a **node** (a minus sign goes onto the incoming branch as `−1`); a **take-off point** is a **node**. The handbook adds the cautions: a take-off that comes **after** a summer is the **same node** as the summer, while a take-off **before** the summer is a separate node; the input is a source node; and an output node must have only incoming branches, so if the output node has outgoing branches add a **unity branch** to a new output node.

---

## 7. Mason's gain formula

### 7.1 The formula

From a source node to any other node,

**`T = Σ_k P_k Δ_k / Δ`**

- `P_k`: the gain of the `k`-th forward path.
- `Δ = 1 − Σ L_i + Σ L_i L_j − Σ L_i L_j L_k + …`, the sums running over all loops, all **pairs** of non-touching loops, all **triples** of mutually non-touching loops, and so on.
- `Δ_k`: `Δ` with every loop that **touches the `k`-th path** deleted.

**Procedure.** (1) mark the source and the sink; (2) list every forward path and its gain; (3) list **every loop**, self-loops included, and its gain; (4) mark which loops touch which (two loops touch if they share **any node**); (5) build `Δ` from the non-touching groups; (6) build each `Δ_k`; (7) assemble. **A loop with a positive gain is normal** (the product of two negative feedbacks is positive).

**Ex 9.** The graph of the figure above: `R → x₁ (1)`, `x₁ → x₂ (a)`, `x₂ → x₃ (b)`, `x₃ → C (1)`, a return branch `x₂ → x₁ (−c)` and a self-loop `d` at `x₃`. One forward path `P = ab`; two loops, `L₁ = −ac` (through `x₁`, `x₂`) and `L₂ = d` (at `x₃`), which share no node. Then

`Δ = 1 − (L₁ + L₂) + L₁L₂ = 1 + ac − d − acd = (1 + ac)(1 − d)`,  `Δ₁ = 1`,  **`T = ab / ((1 + ac)(1 − d))`**

For `a = 2`, `b = 3`, `c = ½`, `d = 0.2`: `Δ = 2 × 0.8 = 1.6` and `T = 6/1.6 = 3.75`.

![The Mason example of Ex 10: two forward paths, five loops](figures/d14_mason_example.png)

**Ex 10.** Six nodes `R, x₁, …, x₄, C`; forward branches `R → x₁ (1)`, `x₁ → x₂ (G₁)`, `x₂ → x₃ (G₂)`, `x₃ → x₄ (G₃)`, `x₄ → C (G₅)` and a skip `x₁ → x₃ (G₄)`; returns `x₂ → x₁ (−H₁)`, `x₃ → x₂ (−H₂)`, `x₄ → x₃ (−H₃)` and a self-loop `−H₄` at `x₂`.

- **Forward paths:** `P₁ = G₁G₂G₃G₅` and `P₂ = G₄G₃G₅`.
- **Loops:** `L₁ = −G₁H₁`, `L₂ = −G₂H₂`, `L₃ = +G₄H₁H₂` (from `x₁` along `G₄` to `x₃`, back through `−H₂` and `−H₁`; **a positive loop**), `L₄ = −G₃H₃`, `L₅ = −H₄`.
- **Non-touching pairs:** only `L₁L₄` and `L₅L₄` (`L₁` uses `x₁, x₂`, `L₄` uses `x₃, x₄`; `L₅` is at `x₂`).
- `Δ = 1 − (L₁ + L₂ + L₃ + L₄ + L₅) + L₁L₄ + L₅L₄`.
- `P₁` touches every loop, so `Δ₁ = 1`. `P₂` skips `x₂`, so it misses `L₅` and `Δ₂ = 1 − L₅ = 1 + H₄`.

**`T = ( G₁G₂G₃G₅ + G₄G₃G₅(1 + H₄) ) / Δ`.** With `G₁ = 1`, `G₂ = 2`, `G₃ = 1`, `G₄ = 3`, `G₅ = 1` and every `H = 1`: `P₁ = 2`, `P₂ = 3`, `Δ₂ = 2`, `Δ = 5`, so `T = (2 + 3 × 2)/5 = 8/5`.

### 7.2 Special cases (the handbook's notes, pp. 4.6 – 4.7)

1. **A self-loop on the first node** of the path can be ignored when you want the ratio of a later node to that node. If `R = HR + X` (so `R` has a self-loop and the input is `X`), `C/R = G` for `R → C (G)` whatever `H` is, but `C/X = G/(1 − H)` does depend on it (Q20).
2. **Mason cannot be applied directly between two intermediate nodes.** Use the ratio of two source-to-node gains: `y₅/y₂ = (y₅/R)/(y₂/R)`. In a loop `R → x₁ (1)`, `x₁ → x₂ (2)`, `x₂ → x₃ (3)`, `x₃ → x₁ (−0.1)`, the ratio `x₃/x₁` is exactly `6`, but "Mason from `x₁`" would keep the return loop and give `6/1.6 = 3.75` (Q16).
3. **A unity self-loop on an intermediate node.** The nodal equation is `x = R + x`, which has no solution: `Δ = 1 − 1 = 0` and the gain is infinite. The handbook says such a loop "can be ignored" to obtain a finite `C/R`. **That is an exam convention, not mathematics, and I found no GATE question that uses it.** If you meet such a loop, recheck the graph (Q15).
4. **Path counting.** The number of forward paths in a dense graph grows fast: in the complete graph on `n` nodes the count is `Σ_k (n − 2)!/(n − 2 − k)!` (`2, 5, 16, 65` for `n = 3, 4, 5, 6`), not `(n − 2)!`. Mason is for graphs you can list by eye; otherwise write the node equations.

---

## 8. MIMO systems

With several inputs and outputs there is no single transfer function: there is a **transfer-function matrix**, and the handbook (p. 4.5) says so ("T.F. cannot be calculated"). Each entry is found by superposition: the ratio `C₁/R₁` is taken with `R₂ = R₃ = 0`, and `C₁ = H₁₁R₁ + H₁₂R₂ + H₁₃R₃`.

**Ex 11.** `C₁ = aR₁ + bC₂` and `C₂ = cR₂ + dR₃ + eC₁` (the two outputs are coupled). Solving, `C₁ = (aR₁ + bcR₂ + bdR₃)/(1 − be)`, so

`H₁₁ = a/(1 − be)`,  `H₁₂ = bc/(1 − be)`,  `H₁₃ = bd/(1 − be)`

All three share the denominator `1 − be`, the **loop** formed by the coupling, in line with §4.

---

## 9. The characteristic equation: where Days 15 – 17 go

Write `G = N_G/D_G` and `H = N_H/D_H`. Then

`T = G/(1 + GH) = N_G D_H / ( D_G D_H + N_G N_H )`

The **closed-loop poles** are the roots of `D_G D_H + N_G N_H = 0` (equivalent to `1 + GH = 0`); the closed-loop **zeros** are the zeros of `G` and the **poles of `H`**. Feedback **moves the poles**, which is the whole story of Days 15 – 17. A preview: `G = K/(s(s + 2))` with `H = 1` has `T = K/(s² + 2s + K)`. For `K = 0.5` the poles are `−0.293` and `−1.707`, for `K = 1` a double pole at `−1`, and for `K = 10` the complex pair `−1 ± j3`: as the gain rises the poles meet and leave the real axis, which is what the root locus of Day 17 draws.

---

## 10. Past-year questions (all solved, all consistent with the official keys)

Papers and keys: `02_Previous_Year_Papers/<year>/`. **Try each question from the paper first.** The 2019, 2020 and 2021 papers are scanned, and so are the 2019 and 2021 keys; I read the scanned pages by eye. The figures below are **my redrawings**, and for 2019 Q32 and 2021 Q13 they are redrawn from the scanned pages.

| # | Question | Marks | Official answer | Concept it tests |
|---|---|---|---|---|
| 1 | 2019 Q32 (MCQ) | 2 | **B** (scanned key) | Two feedback paths into one summer: write `e`, `w`, `Y` and solve |
| 2 | 2021 Q13 (MCQ) | 1 | **C** (scanned key) | `G₂` driven by the error, `H` fed from the output of `G₁` |
| 3 | 2023 Q42 (MCQ) | 2 | **A** | Two inputs, `R` and `D`: `Y(1 + G + GH) = G(R + D)` |
| 4 | 2025 Q56 (MSQ) | 2 | **B** | Block diagram to signal-flow graph: only one of four graphs is right |
| 5 | 2026 Q19 (MCQ) | 1 | **B** | A loop whose feedback signal is identically zero |

Total: **8 marks**. Questions from other days that use today's tools: none that I could find; the time-domain questions that start from a closed loop (Day 15) reuse `G/(1 + G)`.

### 2019 Q32 (MCQ, 2 marks): two feedback paths
`02_Previous_Year_Papers/2019/GATE2019_EC_QuestionPaper.pdf`, PDF page 18 (scanned, printed page 13/27). The block diagram of a system has input `X(s)` and output `Y(s)`; the transfer function `H(s) = Y(s)/X(s)` is (A) `(s² + 1)/(s³ + s² + s + 1)`, (B) `(s² + 1)/(s³ + 2s² + s + 1)`, (C) `(s + 1)/(s² + s + 1)`, (D) `(s² + 1)/(2s² + 1)`.

![GATE 2019 Q32 redrawn: blocks s and 1/s in parallel, then 1/s, with two feedback paths](figures/d14_pyq_2019q32.png)

As I read the scanned figure, the first summer has three inputs, `X` with `+` and **two feedback signals with `−`**: the output `w` of the second summer and the output `Y`. The error goes through two parallel blocks, `s` and `1/s`, which are added in the second summer to give `w`, and a block `1/s` turns `w` into `Y`.

**Solution.** `e = X − w − Y`, `w = (s + 1/s) e = ((s² + 1)/s) e`, `Y = w/s`. Then `e = X − w(1 + 1/s) = X − w(s + 1)/s`, so `w = ((s² + 1)/s)(X − w(s + 1)/s)` and

`w (s² + (s² + 1)(s + 1))/s² = ((s² + 1)/s) X`,  `w = s(s² + 1) X/(s³ + 2s² + s + 1)`,  **`Y/X = w/(sX) = (s² + 1)/(s³ + 2s² + s + 1)`**: **(B)**.

By the rules: the forward gain to `w` is `P = (s² + 1)/s` and the feedback around it is `1 + 1/s`, so `w/X = P/(1 + P(s + 1)/s)`, and `Y = w/s`.

**The traps.** Option (D) is what you get by feeding back **only** `Y` (forward gain `(s² + 1)/s²`, unity feedback: `(s² + 1)/(2s² + 1)`). Option (A) equals `1/(s + 1)` after cancelling `s² + 1`, which is also the value you get by dividing the forward gain by the loop gain alone (the `1 +` of `1 + GH` left out). I found no simple slip that produces (C).

### 2021 Q13 (MCQ, 1 mark): `G₂` driven by the error
`02_Previous_Year_Papers/2021/GATE2021_EC_QuestionPaper.pdf`, PDF page 15 (scanned, page 15 of 36). The block diagram of a feedback control system (figure) has the transfer function `Y(s)/X(s)` equal to (A) `(G₁ + G₂ + G₁G₂H)/(1 + G₁H)`, (B) `(G₁ + G₂)/(1 + G₁H + G₂H)`, (C) `(G₁ + G₂)/(1 + G₁H)`, (D) `(G₁ + G₂ + G₁G₂H)/(1 + G₁H + G₂H)`.

![GATE 2021 Q13 redrawn: G₂ from the error, H from the output of G₁](figures/d14_pyq_2021q13.png)

As I read the scan: `X` enters a summer (`+` from `X`, `−` from the feedback); the summer's output goes to `G₁`; **the output of `G₁` is taken off and fed back through `H`**; the output of `G₁` and the output of `G₂` are added in a second summer to give `Y`; the branch to `G₂` leaves at the first summer.

**Solution.** `e = X − H G₁ e`, so `e = X/(1 + G₁H)`, and `Y = G₁e + G₂e = (G₁ + G₂) e`:

**`Y/X = (G₁ + G₂)/(1 + G₁H)`**: **(C)**, the scanned key. The drawing shows the branch to `G₂` leaving the top of the first summer; **the key (C) agrees only with `G₂` being driven by the error `e`**, and I read it that way.

**The traps.** (A) is the result if `G₂` is fed from `X` instead of from `e`: `Y = G₁e + G₂X` gives `(G₁ + G₂ + G₁G₂H)/(1 + G₁H)`. (B) is the result if `H` is fed from `Y` instead of from the output of `G₁`: `e = X − HY` and `Y = (G₁ + G₂)e`. I could not attribute (D) to a simple misreading.

### 2023 Q42 (MCQ, 2 marks): two inputs
`02_Previous_Year_Papers/2023/GATE2023_EC_QuestionPaper.pdf`, PDF page 29. In the block diagram `R(s)` and `D(s)` are two inputs and `Y(s) = G₁(s)R(s) + G₂(s)D(s)`. Options: (A) `G₁ = G₂ = G/(1 + G + GH)`, (B) `G₁ = G₂ = G/(1 + G + H)`, (C) `G₁ = G/(1 + G + H)` and `G₂ = G/(1 + G + GH)`, (D) `G₁ = G/(1 + G + GH)` and `G₂ = G/(1 + G + H)`.

![GATE 2023 Q42 redrawn: a unity feedback to the first summer, H to the second, D added at the second](figures/d14_pyq_2023q42.png)

The diagram: `R` enters a first summer (`+`) whose feedback input (`−`) is **the output `Y`** itself; its output goes to a second summer, which also receives `D` (`+`) and **`H(s)Y`** (`−`); the second summer feeds `G(s)`, whose output is `Y`.

**Solution.** `e₁ = R − Y`, `e₂ = e₁ + D − HY`, `Y = G e₂`, so `Y = G(R − Y + D − HY)` and

`Y (1 + G + GH) = G (R + D)`,  so **`G₁ = G₂ = G/(1 + G + GH)`**: **(A)**.

Mason agrees: one forward path `G` (from `R` or from `D`), two loops through `G`, `−G` (the unity loop) and `−GH`, which touch, so `Δ = 1 + G + GH`. **The traps:** (B), (C) and (D) drop the factor `G` that multiplies `H` in the denominator of one or both transfer functions: the `H` branch is a loop with gain `GH`, not `H`.

### 2025 Q56 (MSQ, 2 marks): from a block diagram to a signal-flow graph
`02_Previous_Year_Papers/2025/GATE2025_EC_QuestionPaper.pdf`, PDF page 48. Which of the four signal-flow graphs (A) – (D) represent the block diagram shown? (One or more may be correct.)

![GATE 2025 Q56: the block diagram (left) and the signal-flow graph of option B (right)](figures/d14_pyq_2025q56.png)

The block diagram: `R` enters a summer (`+` from `R`, `−` from the feedback); after the summer the signal splits at `P`, one branch going through `G₁` and the other through `G₂`; the output of `G₁` is taken off at `Q`, **fed back** to the first summer, and also added to the output of `G₂` in a second summer that gives `Y`.

**Solution.** `e = R − G₁e` and `Y = G₁e + G₂e`, so `e = R/(1 + G₁)` and **`Y/R = (G₁ + G₂)/(1 + G₁)`**. Now the four graphs, each reduced by Mason:

| Option | What the graph does | `Y/R` |
|---|---|---|
| (A) | `G₁` and `G₂` both go from `n₁` to `n₂`, and `n₂` feeds back with `−1` | `(G₁ + G₂)/(1 + G₁ + G₂)`: **feeds back the sum** |
| **(B)** | `G₁` from `n₁` to `n₂`; `G₂` from `n₁` to `n₃`; `n₂ → n₃` with gain 1; `−1` from `n₂` back to `n₁` | **`(G₁ + G₂)/(1 + G₁)`**: matches |
| (C) | as (A) but the return branch has gain **`+1`** | `(G₁ + G₂)/(1 − G₁ − G₂)` |
| (D) | as (A) but the feedback is taken after an extra node `n₃` | `(G₁ + G₂)/(1 + G₁ + G₂)` |

Only **(B)** is correct: the answer key is **B** alone. The rules used are those of §6.2: every block becomes a branch, every summer a node, and **a take-off after a summer shares its node** (`n₁` is the first summer and the take-off `P`).

### 2026 Q19 (MCQ, 1 mark): the feedback that is not there
`02_Previous_Year_Papers/2026/GATE2026_EC_QuestionPaper.pdf`, PDF page 19. A control system is shown in the figure; the transfer function is (A) `1/(s + 4)²`, (B) `1/(s + 4)`, (C) `2/(s + 4)`, (D) `1/(s² + 8s + 17)`.

![GATE 2026 Q19 redrawn: the second summer subtracts B e from C, so the feedback signal f is zero](figures/d14_pyq_2026q19.png)

The diagram: `R` enters a first summer (`+`) and its output `e` goes to **two** blocks, `A = 1/(s + 4)` and `B = 1/(s + 4)`. The output of `A` is `C`. The output of `B` goes to a second summer with a **minus** sign, and `C` is added to the second summer with a **plus** sign; the second summer's output `f` is the feedback signal to the first summer (`−`).

**Solution.** `C = A e`, `f = C − B e = (A − B) e`, and `e = R − f`. Because `A = B`, **`f = 0` identically**, so `e = R` and

**`C/R = A = 1/(s + 4)`**: **(B)**.

The loop looks like feedback but carries nothing. In general `C/R = A/(1 + A − B)`, which is why the question is safe to write down from first principles (Q18 changes `B`). **The traps:** (D) is what you get by putting the two blocks in cascade inside one unity feedback loop, `1/((s + 4)² + 1)`; (A) is the cascade with no feedback; (C) is the sum of the two blocks.

---

## 11. Practice (answers at the end of this section)

**P1.** `G₁ = 10`, `G₂ = 1/(s + 2)`. `H₁ = 1` is fed back around `G₂` alone (from the output of `G₂` to the summer in front of it), and `H₂ = 1` is fed back around the whole cascade. Find `C/R`, its pole and `C/R` at `s = 0`.

**P2.** `G = 3/(s + 1)` with **positive** feedback `H`. Find `C/R`, and the value of `H` at which the pole reaches the origin. What happens for `H = ½`?

**P3.** `G = 100`, `H = 0.09`. Find `T`, `S_G^T` and `S_H^T`, and the percentage change of `T` for a `2 %` fall of `G`.

**P4.** Branches: `R → x₁ (1)`, `x₁ → x₂ (2)`, `x₂ → x₃ (3)`, `x₃ → C (1)`, `x₁ → x₃ (4)`, a self-loop `−½` at `x₂` and a self-loop `−⅕` at `x₃`. Find `C/R` by Mason.

**P5.** `y″ + 4y′ + 3y = x′ + 3x`. Find `H(s)` and `h(t)`. With `x = 0`, `y(0) = 1` and `y′(0) = 0`, find `y(t)` and say what it shows.

**P6.** `G = 10/(s + 1)` with `H = ½` (negative). Find `C/R`, then the equivalent unity-feedback forward path `G_u` and its pole.

<details><summary><b>Answers</b></summary>

**P1.** With `C = G₂(G₁e − H₁C)` and `e = R − H₂C`: `C(1 + G₂H₁ + G₁G₂H₂) = G₁G₂R`, so `C/R = G₁G₂/(1 + G₂H₁ + G₁G₂H₂)`. Numbers: the denominator is `1 + 1/(s + 2) + 10/(s + 2) = (s + 13)/(s + 2)`, so **`C/R = 10/(s + 13)`**, **pole `−13`**, and `C/R(0) = 10/13 = 0.769`.

**P2.** `C/R = G/(1 − GH) = 3/(s + 1 − 3H)`. The pole is at `s = 3H − 1`, so it is at the origin when **`H = 1/3`**. For `H = ½` the pole is at `+0.5`, in the right half-plane: **unstable**.

**P3.** `T = 100/(1 + 9) = 10`. `S_G = 1/(1 + GH) = 0.1`, `S_H = −GH/(1 + GH) = −0.9`. A `2 %` fall of `G` changes `T` by about `0.1 × (−2 %) = −0.20 %` (the exact change is `−0.204 %`).

**P4.** Paths: `P₁ = 1·2·3·1 = 6` (through `x₂` and `x₃`), `P₂ = 1·4·1 = 4` (through `x₃` only). Loops: `L₁ = −½` at `x₂`, `L₂ = −⅕` at `x₃`, non-touching. `Δ = 1 + ½ + ⅕ + (½)(⅕) = 1.8`. `Δ₁ = 1`; `P₂` misses `x₂`, so `Δ₂ = 1 + ½ = 1.5`. `T = (6 + 4 × 1.5)/1.8 = 12/1.8 = ` **`20/3 = 6.67`**. (Check by nodal equations: `x₂ = 2x₁/1.5`, `x₃ = (3x₂ + 4x₁)/1.2`, with `x₁ = R`: `x₃ = 8/1.2 = 6.67`.)

**P5.** `H = (s + 3)/((s + 1)(s + 3)) = 1/(s + 1)`, so **`h(t) = e^{−t}u(t)`**. With `x = 0`: `y = 1.5e^{−t} − 0.5e^{−3t}`. The `e^{−3t}` mode is **invisible in `H(s)`** but present in the output when the initial conditions excite it: the transfer function is not the whole system.

**P6.** `C/R = G/(1 + GH) = 10/(s + 1 + 5) = ` **`10/(s + 6)`**. `G_u = G/(1 + G(H − 1)) = 10/(s + 1 − 5) = ` **`10/(s − 4)`**, with a pole at **`+4`**, although the closed loop `G_u/(1 + G_u) = 10/(s + 6)` is stable: the equivalent forward path is not a physical open loop.

</details>

---

## 12. The mistakes that cost marks (checklist)

**The transfer function**
- [ ] Using `Y/X` when the initial conditions are not zero. The transfer function describes the **zero-state** response only.
- [ ] Cancelling a common factor and forgetting that the cancelled mode still lives in the equations.
- [ ] Multiplying the transfer functions of two physical sections that load each other (two RC sections): derive the network instead.
- [ ] In the force–current analogy, mapping the damper `B` to `R` instead of `1/R`.

**Block diagrams**
- [ ] Reading the feedback formula with the wrong sign: **negative** feedback is `G/(1 + GH)`, **positive** is `G/(1 − GH)`.
- [ ] Putting `H` (not `GH`) into the denominator of a loop that encloses `G`.
- [ ] Taking a feedback branch from the wrong node (from `Y` instead of from the output of `G₁`: 2021 Q13).
- [ ] Moving a take-off or a summer across a block without the `G` or `1/G` it needs, or across a summer without the extra summer.
- [ ] Treating two overlapping loops as nested (Ex 4).
- [ ] Trusting a loop that "looks like" feedback without checking what it carries (2026 Q19: `f = 0`).

**Effects of feedback**
- [ ] Saying feedback desensitises the system to **everything**: it copies changes of `H` (`S_H → −1`).
- [ ] Forgetting that the gain falls by `1 + K` when the bandwidth rises by `1 + K`.
- [ ] Using `1/(1 + K)` for a disturbance at the plant input without the factor `G₂(0)` (Q10).

**Signal-flow graphs and Mason**
- [ ] Letting a forward path or a loop visit a node twice.
- [ ] Forgetting a **self-loop**, or a loop of **positive** gain.
- [ ] Calling two loops non-touching because they share a **branch-free** node: non-touching means **no common node**.
- [ ] Using `Δ` instead of `Δ_k` for a path that misses a loop (Ex 10, `P₂`).
- [ ] Applying Mason between two **intermediate** nodes (use the ratio of source-to-node gains) or with a mixed node as the source.
- [ ] Forgetting the `−1` of a minus sign when converting a summer to a node.

---

## 13. One-page formula sheet (copy this)

```
TRANSFER FUNCTION        G(s) = Y(s)/X(s), all initial conditions zero  (= L{h(t)}),  LTI only
                         poles = roots of the denominator, zeros = roots of the numerator, DC gain G(0)
                         Case A (zero IC): output from G.  Case B (non-zero IC): extra zero-input term
MODELS                   RC: 1/(RCs+1)   series RLC (across C): 1/(LCs^2+RCs+1)
                         mass-spring-damper: X/F = 1/(Ms^2+Bs+K)    rotation: Theta/T = 1/(Js^2+Bs+K)
                         F-V analogy: M->L, B->R, K->1/C.   F-I analogy: M->C, B->1/R, K->1/L
                         DC motor (La ~ 0): Theta/Va = Km/(s(tau s+1)), Km = Kt/(Ra B+Kt Kb), tau = Ra J/(Ra B+Kt Kb)
BLOCK ALGEBRA            series G1 G2     parallel G1 +- G2
                         negative feedback  C/R = G/(1+GH)     positive feedback  C/R = G/(1-GH)
                         non-unity -> unity: Gu = G/(1+G(H-1))
                         summer: after G -> before G puts 1/G on the other input (before -> after: G)
                         take-off: before G -> after G puts 1/G in the branch (after -> before: G)
                         take-off across a summer needs an extra summer.  Physical networks LOAD each other.
TWO INPUTS               superposition: set the other inputs to 0.  Denominator is common to all inputs.
                         D at plant input: Y/D = G2/(1+G1G2H).   D at output: Y/D = 1/(1+G1G2H)
FEEDBACK                 S_G = 1/(1+GH),  S_H = -GH/(1+GH),   GH >> 1:  T ~ 1/H
                         K/(tau s+1), unity feedback: gain K/(1+K), time constant tau/(1+K), bandwidth (1+K)/tau
                         characteristic equation  1 + G H = 0  (DG DH + NG NH = 0)
SIGNAL-FLOW GRAPH        block -> branch, summer -> node (minus sign -> gain -1), take-off -> node
                         source: only outgoing.  sink: only incoming.  mixed: both.
                         forward path / loop: no node visited twice.  non-touching: no common node
MASON                    T = sum(P_k Delta_k)/Delta
                         Delta = 1 - sum(L) + sum(L_i L_j, non-touching) - sum(L_i L_j L_k) + ...
                         Delta_k = Delta without the loops that touch path k
                         self-loop at the first node: ignore for ratios.   Unity self-loop at a middle node: Delta = 0.
                         intermediate to intermediate: y5/y2 = (y5/R)/(y2/R)
```

---

## 14. Self-test before you move to Day 15

You are ready if you can, **without looking**:

- [ ] define the transfer function, state the zero-initial-condition rule, and find the zero-state and zero-input parts of a response (Ex 1)
- [ ] write the transfer function of an RC or RLC network and of a mass–spring–damper, and map one onto the other by the two analogies
- [ ] reduce a block diagram by writing node equations, and by the series, parallel and feedback rules (2019 Q32, 2021 Q13, 2023 Q42)
- [ ] move a summer or a take-off point across a block, and say when an extra summer is needed
- [ ] find the response to a disturbance and to the reference, and say why the denominator is common
- [ ] compute the sensitivities and state what feedback gains and loses (gain, bandwidth, the error of `H`)
- [ ] convert a block diagram to a signal-flow graph and back (2025 Q56)
- [ ] apply Mason's formula: forward paths, loops, non-touching groups, `Δ_k`, and the three special cases of §7.2
- [ ] recognise a feedback loop that carries nothing (2026 Q19)
- [ ] score at least 17/20 on `Day14_Conceptual_Questions.md`

**Day 15 preview: time response.** The closed-loop transfer function `T = G/(1 + GH)` is now in your hands; tomorrow you ask what its **poles** do in time. A first-order system has a time constant, a second-order system `ω_n²/(s² + 2ζω_n s + ω_n²)` has a damping ratio and a natural frequency, and from them come the rise time, peak time, **peak overshoot** and settling time of the unit-step response (Gate-O-Pedia pp. 4.8 – 4.26). The servo `K_m/(s(τs + 1))` of today's DC motor and the rate-feedback loop of Ex 8 are the first two examples.

---

## 15. Sources and further reading

**Pages read for this note.** Research passes read the Wikipedia pages below through a page-reading tool. I give the coverage of each and mark what came back verbatim; the quoted phrases are as that tool returned them. Every statement that matters was also verified numerically in this repository.

- [Wikipedia: Mason's gain formula](https://en.wikipedia.org/wiki/Mason%27s_gain_formula). **Read in full** (21,457 characters). It gives `G = Σ G_kΔ_k/Δ` with `Δ = 1 − ΣL_i + ΣL_iL_j − …`, defines `Δ_k` as "the cofactor value of Δ for the kth forward path, with the loops touching the kth forward path removed", a loop as "a path that originates and ends on the same node in which no node is touched more than once" and a forward path as "a path from an input node to an output node in which no node is touched more than once". **Defects I noticed in what came back:** garbled fragments ("General form is p1−q", "subring R(1+<Li>)−1"), the typo "transient matrix" for "transmittance", a claim that there is one path "for each of the (n−2)! permutations of the intermediate vertices" (that counts only the paths that visit **every** intermediate node; the true number of simple paths in a complete graph is `Σ_k (n−2)!/(n−2−k)!`, which I computed here: 2, 5, 16, 65 for `n = 3, 4, 5, 6`), and an example that asserts "all the forward paths touch all the loops" without showing it. I did not use those parts.
- [Wikipedia: Signal-flow graph](https://en.wikipedia.org/wiki/Signal-flow_graph). **Read in part:** about 70 % (characters 0 – 79,888 of 114,038) came back verbatim; the remaining 34,150 characters (later notes and references) came back only as a summary, which I did not rely on. Quoted from the verbatim part: "A source node has only outgoing branches", "An output or sink node has only incoming branches", "Non-touching loops have no common nodes". **The page gives no block-diagram conversion rules**, so §6.2 rests on the handbook. **Defects:** an unsupported "in general, there are N − 1 paths from y_j to variable x_k", an over-general claim that "virtually all passive two-terminal devices show up in the SFG as a loop", Mason's rediscovery dated 1956 in one place and 1952 in another, and a garbled feedback-amplifier line (its final formula `G = G∞ T/(1 + T) + G₀/(1 + T)` does check out).
- [Wikipedia: Closed-loop transfer function](https://en.wikipedia.org/wiki/Closed-loop_transfer_function). **Read in full** (21,738 characters). It gives `Y/X = G/(1 + GH)` with the error `Z = X − HY` and calls `GH` the open-loop transfer function. It has **no** positive-feedback formula, **no** sensitivity and **no** numeric example, so those are derived and verified here.
- **Gate-O-Pedia handbook** (`01_Notes/`), pp. 4.1 – 4.7, plus the analogy pages 4.79 – 4.81 for the mechanical models. The text extraction loses the diagrams, so I **rendered pages 4.3 – 4.7 as images** and read them: the LTI and transfer-function definitions and the two initial-condition cases (pp. 4.1 – 4.2); the summer and take-off rules (pp. 4.3 – 4.4); the parallel, series and feedback formulas and the problem-solving tips (pp. 4.4 – 4.5); the MIMO remark (p. 4.5); the block-to-SFG mapping and the node definitions, with the "initial node" naming (p. 4.6); Mason's formula and its three notes (p. 4.7). **Cautions about the handbook:** its term "initial node" is the standard **mixed node**; its note that a unity self-loop at an intermediate node "can be ignored" is a **convention**, not mathematics (`Δ = 0`); and its "MG not allowed" remarks are correct (use the ratio of two source gains).

**Standard results not taken from those pages, so derived and verified in this repository** (`tools/verify_day14.py`): every block-diagram reduction of this note and of the five past questions by node equations; the equivalences of §3.3; the unity-feedback equivalent `G_u`; the loading example; the disturbance transfer functions; the sensitivities and the gain–bandwidth numbers (measured with scipy); rate feedback and its overshoot; the DC-motor transfer function from its two equations; Mason's formula against an independent nodal solver on random graphs in exact arithmetic (more than 300 graphs, more than 1,400 node values); the singularity of a unity self-loop; the ratio rule; the complete-graph path count; and the characteristic-equation preview.

**Not verified numerically:** the hardware examples of §1.1 and the general statements that feedback passes sensor noise to the output and can destabilise a loop (standard; the destabilising case is shown by P2 only).

**About the answer keys and the figures.** The 2023, 2025 and 2026 keys have a text layer and were read directly: 2023 Q42 is A, 2025 Q56 is B (an MSQ with a single correct option) and 2026 Q19 is B. The 2019 and 2021 keys are scanned images, which I read **by eye**: 2019 Q32 is B and 2021 Q13 is C. The 2019 and 2021 question papers are scanned too, so the figures of 2019 Q32 and 2021 Q13 are redrawn from the page images as I read them; the drawing of 2021 Q13 has the branch to `G₂` leaving the top of the first summer, and only the key (C) settles that it carries the error. The 2023, 2025 and 2026 figures are my redrawings of vector figures. **The claim that no other past question is on transfer functions, block diagrams or signal-flow graphs** rests on the question map I built from the text layers of 2022 – 2026 and the OCR text of the scanned 2019 – 2021 papers; a question that the OCR garbled could have escaped it.

**Recommended practice:** Gate-O-Pedia pp. 4.1 – 4.7 after this note, with the cautions above in mind; a standard control text (Nise, Ogata or Kuo) for more block-diagram reductions, or the NPTEL and MIT OCW control lectures (I did not extract their text for this note); then `Day14_Conceptual_Questions.md`.
