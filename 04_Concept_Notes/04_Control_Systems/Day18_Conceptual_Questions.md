# Day 18 — 20 Conceptual Questions (Frequency Response: Bode, Polar and Nyquist Plots, Gain and Phase Margin)

**Companion to:** `Day18_Frequency_Response_Bode_and_Nyquist.md` (read §1–§9 first)
**Time:** 45 minutes, pencil and paper. A calculator helps for Q1, Q3, Q7, Q8 and Q17.
**Format:** GATE style. Each question tests **one idea**, and the wrong options are the mistakes students actually make.

| Type | How it works | Self-score |
|---|---|---|
| **MCQ** | exactly one correct option | 1 mark if right |
| **MSQ** | one or more correct options; **no partial credit** | 1 mark only if your set is exactly right |
| **NAT** | type a number, no options | 1 mark if right |

Every number in the solutions is re-checked by `tools/verify_day18.py` (511 checks in all: the steady-state output of Q1 on a simulated response, each peak, crossover and margin by solving for it on the exact `G(jω)`, each Nyquist count by the winding number of the mapped contour and by the closed-loop roots, each option of the MCQ and MSQ questions by testing its statement, and the key table against the answers the verifier derives), and each answer was also derived by hand. Unless a question says otherwise, **feedback is negative and unity**, `ω` is in rad/s, `s` is the Laplace variable and "dB" means `20 log₁₀` of a magnitude.

## What is in the set

| # | Type | Concept | Level | Review in the Day 18 note |
|---|---|---|---|---|
| 1 | NAT | The steady state for a constant plus a sine | Easy | §1.1, Ex 1 |
| 2 | MCQ | Reading a slope in dB per octave | Easy | §2.1 |
| 3 | NAT | The resonant peak of a second-order system | Easy | §3.2 |
| 4 | MSQ | Four statements about the second-order response | Medium | §3.1, §3.2, §3.3 |
| 5 | NAT | The ramp error from the initial Bode line | Medium | §4.2 |
| 6 | MCQ | Which transfer function has slopes −40, −20, −40 | Easy | §4.3 |
| 7 | NAT | The phase margin of a type-1 loop | Medium | §8.1 |
| 8 | NAT | The gain margin of a third-order loop | Medium | §8.1, Ex 8 |
| 9 | MCQ | Which change keeps the crossover and lowers the PM | Medium | §5, §9 |
| 10 | MSQ | Four statements about Bode plots | Medium | §2.3, §4.1, §5 |
| 11 | MCQ | The start and end of a polar plot | Easy | §6 |
| 12 | NAT | The Nyquist count with `P = 2` | Medium | §7.2 |
| 13 | NAT | The marginal gain of a triple pole | Medium | §8.1, §7.5 |
| 14 | MSQ | The contour and its image | Medium | §7.3 |
| 15 | MCQ | A conditionally stable loop | Hard | §8.2, Ex 7 |
| 16 | NAT | The delay margin | Medium | §9 |
| 17 | NAT | The overshoot for a 60° phase margin | Medium | §3.4 |
| 18 | MCQ | Stability from `ω_pc` and `ω_gc` | Medium | §8.2, Ex 8 |
| 19 | MSQ | Gain and phase margin: four statements | Hard | §8.1, §8.2 |
| 20 | NAT | The gain for a 45° phase margin | Easy | §8.1, §3.4 |

---

## Part A: The sinusoid, decibels and the second-order peak

### Q1 · NAT
A stable system has `H(s) = 20/(s + 10)`. The input is `u(t) = 4 + 6 sin 10t`. In steady state the **largest** value of the output is ______ (round off to two decimal places).

### Q2 · MCQ
On a straight segment of an asymptotic Bode magnitude plot the gain falls by `18 dB` as `ω` goes from `2 rad/s` to `16 rad/s`. The number of poles minus zeros (poles at the origin included) whose corner frequencies lie below `2 rad/s` is

- (A) 1
- (B) 2
- (C) 3
- (D) 0

### Q3 · NAT
For `T(s) = 400/(s² + 10s + 400)` the peak value of `|T(jω)|` (the resonant peak `M_r`, as a plain ratio and not in dB) is ______ (round off to two decimal places).

### Q4 · MSQ
For the standard second-order system `T(s) = ω_n²/(s² + 2ζω_n s + ω_n²)`, with `0 < ζ < 1` unless a statement says otherwise, which statements are correct?

- (A) For `ζ = 0.5`, `|T(jω_n)| = 1`.
- (B) For `ζ = 0.5`, `|T(jω)|` has no peak above its value `1` at `ω = 0`.
- (C) The 3 dB bandwidth is larger for `ζ = 0.2` than for `ζ = 1`.
- (D) The resonant frequency `ω_r` equals the damped frequency `ω_d = ω_n√(1 − ζ²)`.

### Q5 · NAT
The Bode magnitude plot of a minimum-phase, unity-feedback, type-1 system has an initial straight line of slope `−20 dB/decade` that passes through `26 dB` at `ω = 0.2 rad/s`. The steady-state error of the closed loop to a unit ramp is ______ (round off to two decimal places).

---

## Part B: Bode plots and the margins

### Q6 · MCQ
The asymptotic Bode magnitude plot of a minimum-phase system has slope `−40 dB/decade` for `ω < 2 rad/s`, `−20 dB/decade` for `2 < ω < 20` and `−40 dB/decade` for `ω > 20`. With `K > 0`, the transfer function is

- (A) `K(1 + s/2)/(s²(1 + s/20))`
- (B) `K/(s²(1 + s/2)(1 + s/20))`
- (C) `K(1 + s/20)/(s²(1 + s/2))`
- (D) `K(1 + s/2)/(s(1 + s/20))`

### Q7 · NAT
A unity-feedback loop has `G(s) = 10/(s(s + 2))`. Its phase margin is ______ degrees (round off to two decimal places).

### Q8 · NAT
A unity-feedback loop has `G(s) = 10/(s(s + 1)(s + 5))`. Its gain margin is ______ dB (round off to two decimal places).

### Q9 · MCQ
The loop `G(s) = 1/(s(s + 1))` has gain crossover `ω_gc = 0.786 rad/s` and phase margin `51.8°`. Which **one** change keeps `ω_gc` unchanged and lowers the phase margin?

- (A) Multiply `G(s)` by `e^{−0.1s}`.
- (B) Multiply `G(s)` by `2`.
- (C) Multiply `G(s)` by `1/(1 + s)`.
- (D) Multiply `G(s)` by `(1 + 2s)`.

### Q10 · MSQ
Which statements are correct?

- (A) For a minimum-phase transfer function with `n` poles and `m` zeros (`n > m`, poles at the origin included), the phase tends to `−90°(n − m)` as `ω → ∞`.
- (B) `(1 − s)/(1 + s)` has the same Bode magnitude plot as the constant `1`.
- (C) The asymptotic (straight-line) Bode magnitude plot gives the exact gain crossover frequency.
- (D) A pure delay `e^{−sT}` changes the Bode magnitude plot.

---

## Part C: Polar and Nyquist plots

### Q11 · MCQ
The polar plot of `G(s) = K/(s²(1 + sT))`, `K, T > 0`, starts (`ω → 0⁺`) and ends (`ω → ∞`) as follows:

- (A) starts at `−90°` with infinite modulus; ends at `−270°` at the origin
- (B) starts at `−180°` with infinite modulus; ends at `−270°` at the origin
- (C) starts at `−180°` with infinite modulus; ends at `−180°` at the origin
- (D) starts at `0°` with modulus `K`; ends at `−270°` at the origin

### Q12 · NAT
The open-loop transfer function `G(s)H(s)` of a negative-feedback system has `P = 2` poles in the right half of the s-plane. Its Nyquist plot (the full contour, `ω` from −∞ to +∞) encircles the point `−1 + j0` exactly **once, counter-clockwise**. The number of closed-loop poles in the right half-plane is ______.

### Q13 · NAT
A unity negative-feedback loop has `G(s) = K/(s + 1)³`, `K > 0`. The closed loop is marginally stable for `K = ______`.

### Q14 · MSQ
Which statements about the Nyquist contour and its image are correct?

- (A) A pole of `G(s)H(s)` at the origin is avoided by a small indentation into the right half-plane, so that pole is **not** counted in `P`.
- (B) For one pole at the origin, the small semicircle around it maps to a large arc of `180°` traversed clockwise.
- (C) For a strictly proper `G(s)H(s)`, the large semicircle of radius `R → ∞` maps to the origin.
- (D) If `G(s)H(s)` has no right-half-plane poles, the closed loop is stable only if the Nyquist plot passes through `−1`.

### Q15 · MCQ
A unity negative-feedback loop has `G(s) = K(s + 1)²/s³`. The closed loop is stable

- (A) for every `K > 0`
- (B) only for `K < 0.5`
- (C) only for `K > 0.5`
- (D) only for `K > 2`

---

## Part D: Delay, overshoot and traps

### Q16 · NAT
A unity-feedback loop has a phase margin of `45°` at the gain crossover `ω_gc = 2 rad/s`. The largest extra pure time delay the loop can tolerate before it becomes unstable is ______ s (round off to two decimal places).

### Q17 · NAT
The loop `G(s) = ω_n²/(s(s + 2ζω_n))` with unity feedback is designed for a phase margin of exactly `60°`. The step overshoot of the closed loop is ______ % (round off to one decimal place).

### Q18 · MCQ
A unity-feedback loop is minimum phase, with one gain crossover `ω_gc` and one phase crossover `ω_pc`. The closed loop is stable if and only if

- (A) `ω_pc > ω_gc`
- (B) `ω_pc < ω_gc`
- (C) `ω_pc = ω_gc`
- (D) `|G(jω_pc)| > 1`

### Q19 · MSQ
Which statements about gain margin (GM) and phase margin (PM) are correct?

- (A) A loop can have an infinite gain margin and a finite phase margin.
- (B) A closed loop that is stable can have a negative gain margin in dB.
- (C) The phase margin is measured at the phase crossover frequency.
- (D) If the Nyquist plot passes through `−1`, then `GM = 0 dB` and `PM = 0°` at the same time.

### Q20 · NAT
The loop `G(s) = K/(s(s + 1))` with unity feedback must have a phase margin of exactly `45°`. The required gain is `K = ______` (round off to two decimal places).

---

## Score yourself

<details>
<summary><b>Answer key (open after you finish all 20)</b></summary>

| Q | Answer | Q | Answer |
|---|---|---|---|
| 1 | 16.49 (range 16.48 to 16.50) | 11 | B |
| 2 | A | 12 | 1 (range 1 to 1) |
| 3 | 2.07 (range 2.06 to 2.08) | 13 | 8 (range 8 to 8) |
| 4 | A, C | 14 | A, B, C |
| 5 | 0.25 (range 0.24 to 0.26) | 15 | C |
| 6 | A | 16 | 0.39 (range 0.38 to 0.40) |
| 7 | 34.93 (range 34.9 to 35.0) | 17 | 8.8 (range 8.7 to 8.9) |
| 8 | 9.54 (range 9.53 to 9.55) | 18 | A |
| 9 | A | 19 | A, B, D |
| 10 | A, B | 20 | 1.41 (range 1.40 to 1.42) |

**How to read your score**

| Score | What to do |
|---|---|
| 17–20 | You are ready for Day 19 (state-space models, compensators and the PID controller). |
| 13–16 | Re-read the "Review" section for each question you missed, then redo only those questions tomorrow. |
| 12 or less | Re-read §1–§9 of the Day 18 note, redo the worked examples with the solution covered, then retake this set after 24 hours. |

Keep a note of **why** each miss happened: the gain of the sine applied to the constant part (or the DC gain to the sine), dB per decade and dB per octave confused, `1/(2ζ)` given as the peak, the gain crossover read from the asymptotes, the phase margin read at the phase crossover, `10 log₁₀` used for a magnitude ratio, the direction of an encirclement reversed in `Z = P + N_cw`, the rule "stable if the gain margin is above 0 dB" applied to a conditionally stable loop, a delay margin left in degrees.

</details>

## Solutions

<details>
<summary><b>Q1 · The steady state for a constant plus a sine</b></summary>

**Answer: 16.49.**

A stable `H` treats each part of the input on its own. The constant `4` sees the DC gain `H(0) = 20/10 = 2` and becomes `8`. The sine sees `H(j10) = 20/(10 + j10)`, with `|H(j10)| = 20/(10√2) = √2` and `∠H(j10) = −45°`, so it becomes `6√2 sin(10t − 45°) = 8.485 sin(10t − 45°)`. The steady output is `y = 8 + 8.485 sin(10t − 45°)` (measured on a simulated response: constant part `8.000`, amplitude `8.485`, phase `−45.00°`). Its largest value is `8 + 8.485 = 16.49`; the phase only moves the peak in time. The slips: the DC gain `2` used for the sine as well (`8 + 12 = 20`), the gain `√2` used for the constant as well (`4√2 + 6√2 = 14.14`), the constant left unchanged (`4 + 8.485 = 12.49`).

*Review:* §1.1, Ex 1.
</details>

<details>
<summary><b>Q2 · Reading a slope in dB per octave</b></summary>

**Answer: A.**

Three octaves, from `2` to `16 rad/s`, is a factor `2³ = 8`, that is `log₁₀ 8 = 0.903` decades. `−18 dB` over `0.903` decades is `−19.9 ≈ −20 dB/decade`, which is `−6 dB/octave`: **one** net pole, (A). Every pole or zero changes the slope by `20 dB/decade = 6.02 dB/octave`. The slips: (C) divides `18 dB` by `6 dB` and forgets that the `18 dB` is spread over three octaves; (B) would need `36 dB` over the same three octaves (`12 dB/octave = 40 dB/decade`); (D) would be a flat segment.

*Review:* §2.1.
</details>

<details>
<summary><b>Q3 · The resonant peak of a second-order system</b></summary>

**Answer: 2.07.**

`ω_n² = 400` gives `ω_n = 20 rad/s`, and `2ζω_n = 10` gives `ζ = 0.25`. The peak is `M_r = 1/(2ζ√(1 − ζ²)) = 1/(0.5 × 0.9682) = 2.066`, at `ω_r = ω_n√(1 − 2ζ²) = 18.71 rad/s` (a scan of the exact `|T(jω)|` gives the same `2.0656`). The slip is `1/(2ζ) = 2.00`: that is the value at `ω_n`, not the peak (the peak is higher by the factor `1/√(1 − ζ²) = 1.033`).

*Review:* §3.2.
</details>

<details>
<summary><b>Q4 · Four statements about the second-order response</b></summary>

**Answer: A, C.**

(A) is true: `|T(jω_n)| = 1/(2ζ)`, which is `1` at `ζ = 0.5`. (B) is false: `ζ = 0.5` is below `1/√2 = 0.707`, so there is a peak, `M_r = 1/(2ζ√(1 − ζ²)) = 1.155`, at `ω_r = 0.707 ω_n`. (C) is true: the bandwidth is `1.51 ω_n` at `ζ = 0.2` and `0.644 ω_n` at `ζ = 1` (a lightly damped system is faster and peakier). (D) is false: `ω_r = ω_n√(1 − 2ζ²)` is always below `ω_d = ω_n√(1 − ζ²)`; at `ζ = 0.3` they are `0.905 ω_n` and `0.954 ω_n`.

*Review:* §3.1, §3.2, §3.3.
</details>

<details>
<summary><b>Q5 · The ramp error from the initial line</b></summary>

**Answer: 0.25.**

For a type-1 loop the initial line is `K_v/ω`, so at `ω = 0.2` it gives `20 log₁₀(K_v/0.2) = 26 dB`: `K_v/0.2 = 10^1.3 = 19.95`, `K_v = 3.99` (the line reaches `0 dB` at `ω = K_v`). The unit-ramp error is `1/K_v = 0.2506 ≈ 0.25`. The slips: reading `26 dB` as `K_v = 26` (error `0.038`) or as `10^(26/20) = 19.95` (error `0.050`) forgets that the value is read at `0.2 rad/s`, not at `1 rad/s`.

*Review:* §4.2.
</details>

<details>
<summary><b>Q6 · Which transfer function has slopes −40, −20, −40</b></summary>

**Answer: A.**

The first slope, `−40 dB/decade`, is two poles at the origin. At `ω = 2` the slope rises by `20` to `−20`: a **zero** at `2`, the factor `(1 + s/2)`. At `ω = 20` it falls by `20` to `−40`: a **pole** at `20`, the factor `(1 + s/20)`. That is (A). Measured on the exact magnitude of each option, the slopes in the three intervals are (A) `−40, −20, −40`; (B) `−40, −60, −80`; (C) `−40, −60, −40` (zero and pole swapped); (D) `−20, 0, −20` (only one pole at the origin).

*Review:* §4.3.
</details>

<details>
<summary><b>Q7 · The phase margin of a type-1 loop</b></summary>

**Answer: 34.93.**

`|G(jω)| = 10/(ω√(ω² + 4)) = 1` gives `ω⁴ + 4ω² − 100 = 0`, `ω² = −2 + √104 = 8.198`, `ω_gc = 2.863 rad/s`. The phase is `∠G = −90° − atan(ω/2)`, so `PM = 180° + ∠G(jω_gc) = 90° − atan(2.863/2) = 90° − 55.07° = 34.93°`. The slips: the asymptotic crossover (`10/ω² = 1`, `ω = √10 = 3.16`) gives `32.3°`, and reading the phase at the corner `ω = 2` gives `45°`.

*Review:* §8.1.
</details>

<details>
<summary><b>Q8 · The gain margin of a third-order loop</b></summary>

**Answer: 9.54.**

`∠G(jω) = −90° − atan ω − atan(ω/5) = −180°` needs `atan ω + atan(ω/5) = 90°`, that is `ω · ω/5 = 1`: `ω_pc = √5 = 2.236 rad/s`. There `|G| = 10/(√5 · √6 · √30) = 10/30 = 1/3`, so `GM = 3` and `20 log₁₀ 3 = 9.54 dB`. Routh agrees: `s³ + 6s² + 5s + K` has its `s¹` entry `(30 − K)/6` equal to zero at `K_c = 30`, and `30/10 = 3`. The slips: `10 log₁₀ 3 = 4.77 dB` (the wrong factor), the sign `−9.54 dB`, or stopping at `3`.

*Review:* §8.1, Ex 8.
</details>

<details>
<summary><b>Q9 · Which change keeps the crossover and lowers the PM</b></summary>

**Answer: A.**

| Change | `ω_gc` (rad/s) | PM |
|---|---|---|
| none | 0.786 | 51.8° |
| (A) `e^{−0.1s}` | 0.786 | 47.3° |
| (B) `× 2` | 1.250 | 38.7° |
| (C) `× 1/(1 + s)` | 0.682 | 21.4° |
| (D) `× (1 + 2s)` | 1.817 | 103.4° |

A pure delay has `|e^{−jωT}| = 1`, so it cannot move the gain crossover; it only subtracts `ωT` radians from the phase: `0.786 × 0.1 rad = 4.5°`, so `PM = 51.83° − 4.50° = 47.32°`. (B), (C) and (D) all change `|G|`, so they move the crossover (and the zero in (D) raises the margin). The all-pass `(1 − s)/(1 + s)` would also qualify, but it is not among the options.

*Review:* §5, §9.
</details>

<details>
<summary><b>Q10 · Four statements about Bode plots</b></summary>

**Answer: A, B.**

(A) is true: every left-half-plane pole ends at `−90°` and every left-half-plane zero at `+90°`, and every pole at the origin contributes `−90°` (checked on random minimum-phase loops). (B) is true: `|(1 − jω)/(1 + jω)| = 1` at every `ω` (the all-pass: the same magnitude, an extra phase lag `−2 atan ω`). (C) is false: the straight lines are up to `3 dB` away from the true curve at a corner, so the crossings differ; for `2500/(s(s + 5)(s + 50))` the asymptotes give `7.07 rad/s` and the exact curve `6.22 rad/s`. (D) is false: `|e^{−jωT}| = 1`, so a delay changes only the phase, by `−ωT`.

*Review:* §2.3, §4.1, §5.
</details>

<details>
<summary><b>Q11 · The start and end of a polar plot</b></summary>

**Answer: B.**

Two poles at the origin: as `ω → 0⁺` the phase is `−2 × 90° = −180°` and the modulus is infinite. As `ω → ∞` the three poles (two at the origin and one at `−1/T`) make `|G| → 0` at `−3 × 90° = −270°`. (A) counts one pole at the origin; (C) forgets the pole `(1 + sT)`, which adds `−90°` at high frequency; (D) is the start of a type-0 loop.

*Review:* §6.
</details>

<details>
<summary><b>Q12 · The Nyquist count with P = 2</b></summary>

**Answer: 1.**

`Z = P + N_cw`, where `N_cw` is the number of **clockwise** encirclements of `−1` (negative when they are counter-clockwise). Here `Z = 2 + (−1) = 1`. Check on `G = 3(s − 2)/((s − 1)(s − 3))`: `P = 2`, the plot encircles `−1` once counter-clockwise, and the closed loop `s² − s − 3` has the roots `(1 ± √13)/2 = 2.303` and `−1.303`, one in the right half-plane. The slip is counting the counter-clockwise encirclement as `+1`, which gives `Z = 3`.

*Review:* §7.2.
</details>

<details>
<summary><b>Q13 · The marginal gain of a triple pole</b></summary>

**Answer: 8.**

`∠G(jω) = −3 atan ω = −180°` gives `ω_pc = tan 60° = √3 = 1.732 rad/s`, where `|G| = K/(1 + 3)^(3/2) = K/8`. The loop is marginal when `|G(jω_pc)| = 1`: `K = 8`. Routh on `s³ + 3s² + 3s + (1 + K)` agrees: the `s¹` entry is `(9 − 1 − K)/3 = 0` at `K = 8`, and the row above gives `3s² + 9 = 0`, `s = ±j√3`, the same frequency. The closed-loop roots at `K = 8` are `−3` and `±j1.732`. The slip: leaving the `1` out of `1 + K` gives `9`.

*Review:* §8.1, §7.5.
</details>

<details>
<summary><b>Q14 · The contour and its image</b></summary>

**Answer: A, B, C.**

(A) is true: the contour goes round the origin pole on a small semicircle into the right half-plane, so the pole stays **outside** the contour and is not counted in `P`. (B) is true: on `s = εe^{jθ}`, `θ` from `−90°` to `+90°`, a single origin pole gives `G ≈ K₀/(εe^{jθ})`, whose angle turns through `−180°` (measured `−180.0°`) while the modulus is huge: a large clockwise arc. (C) is true: for a strictly proper `G` the modulus on `|s| = R → ∞` tends to zero (`|G| < 10⁻¹¹` on `R = 10⁶` for `1/(s(s + 1))`). (D) is false: when `G(s)H(s)` has no right-half-plane poles the closed loop is stable when the plot does **not encircle** `−1`, and a plot through `−1` means closed-loop poles on the imaginary axis. Example: `1/(s + 1)²` never goes near `−1` and has `Z = 0`.

*Review:* §7.3.
</details>

<details>
<summary><b>Q15 · A conditionally stable loop</b></summary>

**Answer: C.**

The characteristic equation is `s³ + Ks² + 2Ks + K = 0`. Routh: `s³`: `1, 2K`; `s²`: `K, K`; `s¹`: `(2K² − K)/K = 2K − 1`; `s⁰`: `K`. All the entries are positive exactly for `K > 0.5`. At `K = 0.5` the `s¹` row is zero and the roots are `−0.5` and `±j`; for `K = 0.3` and `0.45` there are two right-half-plane roots, for `K = 0.55, 1, 20` none. On the frequency plots: `∠G = 2 atan ω − 270°` equals `−180°` only at `ω = 1`, where `G(j1) = −2K`. The plot crosses the negative real axis at `−2K`, left of `−1` only if `K > 0.5`. This loop is **conditionally stable**: raising the gain stabilises it (`GM = −6.02 dB` at `K = 1`, and yet stable). (B) applies the rule "gain below the marginal value" of an ordinary loop; (D) reads the crossing as `−K/2`; (A) forgets that small `K` is unstable.

*Review:* §8.2, Ex 7.
</details>

<details>
<summary><b>Q16 · The delay margin</b></summary>

**Answer: 0.39.**

A delay `T` adds `−ωT` radians of phase and does not change `|G|`, so `PM(T) = PM₀ − ω_gc T`. The loop reaches the stability limit when `ω_gc T = PM₀`: `T_max = (π/4)/2 = 0.3927 s`. The slips: leaving the margin in degrees (`45/2 = 22.5`), or multiplying instead of dividing (`(π/4) × 2 = 1.57`).

*Review:* §9.
</details>

<details>
<summary><b>Q17 · The overshoot for a 60° phase margin</b></summary>

**Answer: 8.8.**

For `G = ω_n²/(s(s + 2ζω_n))` the gain crossover is `ω_gc = ω_n√(√(1 + 4ζ⁴) − 2ζ²)` and `PM = atan(2ζ/√(√(1 + 4ζ⁴) − 2ζ²))`. With `PM = 60°`, `tan 60° = √3`, so `4ζ² = 3(√(1 + 4ζ⁴) − 2ζ²)`, `10ζ² = 3√(1 + 4ζ⁴)`, `100ζ⁴ = 9 + 36ζ⁴`, `ζ⁴ = 9/64` and `ζ = √6/4 = 0.6124`. The overshoot is `exp(−πζ/√(1 − ζ²)) = exp(−2.433) = 8.77 %`. The rule of thumb `PM ≈ 100ζ` would say `ζ = 0.6` and `9.5 %`.

*Review:* §3.4.
</details>

<details>
<summary><b>Q18 · Stability from ω_pc and ω_gc</b></summary>

**Answer: A.**

For a minimum-phase loop with one crossover of each kind, `|G|` and the phase both fall as `ω` grows. The closed loop is stable when the gain has already dropped below `0 dB` by the time the phase reaches `−180°`: `|G(jω_pc)| < 1`, that is `ω_pc > ω_gc`. Checked on `K/(s(s + 1)(s + 2))`: `K = 1` has `ω_gc = 0.446 < ω_pc = 1.414`, stable; `K = 6` has `ω_gc = ω_pc = 1.414`, marginal; `K = 10` has `ω_gc = 1.802 > ω_pc`, two right-half-plane roots. (B) is the unstable case, (C) the marginal case. (D) is the unstable case again, in the language of the gain margin: `GM = 1/|G(jω_pc)|`, so stability needs `|G(jω_pc)| < 1`. The rule is for loops of this kind only; it fails for conditionally stable loops such as `K(s + 1)²/s³` (Q15).

*Review:* §8.2, Ex 8.
</details>

<details>
<summary><b>Q19 · Gain and phase margin: four statements</b></summary>

**Answer: A, B, D.**

(A) is true: for `1/(s(s + 1))` the phase tends to `−180°` only as `ω → ∞`, so there is no phase crossover and `GM = ∞`, while `PM = 51.8°`. (B) is true: `(s + 1)²/s³` has `GM = −6.02 dB` (its plot crosses the axis at `−2`, left of `−1`) and is stable (Q15). (C) is false: the phase margin is read at the **gain** crossover; the phase crossover is where the gain margin is read. (D) is true: a plot through `−1` has `|G| = 1` and `∠G = −180°` at one frequency, which is then both crossovers, so `GM = 0 dB` and `PM = 0°` (for example `K = 6` in `K/(s(s + 1)(s + 2))`).

*Review:* §8.1, §8.2.
</details>

<details>
<summary><b>Q20 · The gain for a 45° phase margin</b></summary>

**Answer: 1.41.**

`PM = 90° − atan ω_gc = 45°` gives `ω_gc = 1 rad/s`, and `|G(j1)| = K/(1 × √2) = 1` gives `K = √2 = 1.414`. Check: `K = 1` has `ω_gc = 0.786` and `PM = 51.8°`; `K = 2` has `ω_gc = 1.250` and `PM = 38.7°`. The slip `K = 1` comes from the asymptotes (the line `K/ω` meets the corner at `1`, "a 45° point"); it ignores the `3 dB` by which the true curve lies below the corner.

*Review:* §8.1, §3.4.
</details>
