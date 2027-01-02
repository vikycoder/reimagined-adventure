# Day 15 — 20 Conceptual Questions (Time Response of First- and Second-Order Systems)

**Companion to:** `Day15_Time_Response_of_First_and_Second_Order_Systems.md` (read §1–§9 first)
**Time:** 40 minutes, pencil and paper. A calculator helps for Q6, Q7, Q11 and Q13.
**Format:** GATE style. Each question tests **one idea**, and the wrong options are the mistakes students actually make.

| Type | How it works | Self-score |
|---|---|---|
| **MCQ** | exactly one correct option | 1 mark if right |
| **MSQ** | one or more correct options; **no partial credit** | 1 mark only if your set is exactly right |
| **NAT** | type a number, no options | 1 mark if right |

Every number in the solutions is re-checked by `tools/verify_day15.py` (each answer by simulating the transfer function with scipy and measuring the quantity asked, each option of the MCQ and MSQ questions by testing its statement, and the key table against the answers the verifier derives), and each answer was also derived by hand. Unless a question says otherwise, **feedback is negative**, `s` is the Laplace variable, every initial condition is zero, and a **settling time is the 2 % settling time**.

## What is in the set

| # | Type | Concept | Level | Review in the Day 15 note |
|---|---|---|---|---|
| 1 | NAT | From the rise time to the settling time of a first-order system | Easy | §2 |
| 2 | NAT | The time constant of a unity-feedback loop | Easy | §2 |
| 3 | MSQ | Facts about `1/(τs + 1)` | Medium | §2 |
| 4 | NAT | The lag of a first-order system behind a ramp | Easy | §2 |
| 5 | MCQ | Pole positions and the kind of step response | Easy | §1 |
| 6 | NAT | The overshoot of a series RLC circuit | Medium | §3, §4 |
| 7 | NAT | The peak time of a unity-feedback servo | Medium | §3, §4 |
| 8 | NAT | The settling time from the characteristic equation | Easy | §4 |
| 9 | MCQ | Moving a pole pair along a ray of constant `ζ` | Medium | §3, §4 |
| 10 | MSQ | Raising the gain of `K/(s(s + 2))` | Medium | §7 |
| 11 | NAT | `ω_n` from the overshoot and the peak time | Medium | §4 |
| 12 | MCQ | Which specifications depend on `ζ` alone | Medium | §4 |
| 13 | NAT | A critically damped response: the 90 % time | Medium | §5 |
| 14 | MCQ | The settling time with two real poles | Medium | §8 |
| 15 | NAT | The first peak of an impulse response | Hard | §6 |
| 16 | NAT | The ramp error of a second-order system | Medium | §6 |
| 17 | MSQ | What a zero and an extra pole do | Hard | §8 |
| 18 | MSQ | Two systems with the same real part but different `ζ` | Hard | §4, §10 (2022 Q50) |
| 19 | MCQ | Stabilising an unstable plant | Hard | §9, §10 (2025 Q36) |
| 20 | MCQ | A numerator zero and a DC gain | Hard | §7, §8 |

---

## Part A: Test signals, poles and first-order systems

### Q1 · NAT
A first-order system with unity DC gain has a unit-step response whose 10 % to 90 % rise time is measured as `4.4 s`. Using the rules of thumb `t_r = 2.2τ` and `t_s = 4τ`, the settling time (2 % band) is ______ s (round off to two decimal places).

### Q2 · NAT
A plant `G(s) = 9/(0.5s + 1)` is placed in a unity negative-feedback loop. The time constant of the closed-loop system is ______ s (round off to two decimal places).

### Q3 · MSQ
For the first-order system `T(s) = 1/(τs + 1)`, which statements are true?

- (A) The tangent to the unit-step response at `t = 0` meets the final value at `t = τ`
- (B) The impulse response at `t = τ` is `36.8 %` of its value at `t = 0⁺`
- (C) The 2 % settling time is `2τ`
- (D) The steady-state error to a unit-ramp input is zero

### Q4 · NAT
The ramp input `r(t) = 8t` (`t ≥ 0`) is applied to the system `T(s) = 1/(0.25s + 1)` with output `c(t)`. In the steady state, `r(t) − c(t)` equals ______ (round off to two decimal places).

### Q5 · MCQ
Which set of closed-loop poles gives a unit-step response that stays **bounded** but **never settles** to a constant?

- (A) `s = ±j4`
- (B) `s = −1 ± j3`
- (C) `s = −2` and `s = −5`
- (D) `s = +0.5 ± j3`

---

## Part B: The standard second-order system

### Q6 · NAT
A series RLC circuit has `L = 0.8 H`, `C = 50 mF` and `R = 3.2 Ω`. The input is a step in the source voltage and the output is the voltage across the capacitor. The peak percentage overshoot of the output is ______ % (round off to two decimal places).

### Q7 · NAT
The open-loop transfer function `G(s) = 25/(s(s + 4))` is placed in a unity negative-feedback loop. The peak time of the closed-loop unit-step response is ______ s (round off to two decimal places).

### Q8 · NAT
The characteristic equation of a unity-feedback system is `s² + 4s + 16 = 0`. Using the approximation `t_s = 4/(ζω_n)`, the settling time is ______ s (round off to two decimal places).

### Q9 · MCQ
The dominant closed-loop poles of a system are moved from `−2 ± j2` to `−4 ± j4`, with nothing else changed. Compared with before, the unit-step response has

- (A) twice the percentage overshoot and the same settling time
- (B) the same percentage overshoot and half the settling time
- (C) half the percentage overshoot and the same settling time
- (D) the same percentage overshoot and twice the settling time

### Q10 · MSQ
The transfer function `G(s) = K/(s(s + 2))` is placed in a unity negative-feedback loop, and `K` is increased from `2` to `8`. Which statements are true?

- (A) The percentage overshoot of the step response increases
- (B) The peak time decreases
- (C) The settling-time estimate `4/(ζω_n)` increases
- (D) The real part of the closed-loop poles stays at `−1`

### Q11 · NAT
An underdamped second-order system with unity DC gain has a unit-step response with a peak overshoot of `16.3 %` and a peak time of `1.0 s`. Its undamped natural frequency `ω_n` is ______ rad/s (round off to two decimal places).

### Q12 · MCQ
Two underdamped second-order systems have the **same damping ratio** `ζ` and **different** natural frequencies `ω_n`. Which pair of quantities is the same for both systems?

- (A) the peak time and the settling time
- (B) the rise time and the peak overshoot
- (C) the peak time and the peak overshoot
- (D) the peak overshoot and the decay ratio

---

## Part C: Other damping cases, impulse and ramp, zeros and poles

### Q13 · NAT
The system `9/(s² + 6s + 9)` is given a unit step. The time taken for the output to reach `90 %` of its final value is ______ s (round off to two decimal places).

### Q14 · MCQ
A system with unity DC gain has two real poles, at `s = −1` and `s = −20`, and no zeros. The best estimate of its 2 % settling time is

- (A) `0.2 s`
- (B) `0.9 s`
- (C) `4 s`
- (D) `4.2 s`

### Q15 · NAT
The unit-impulse response of `4/(s² + 2s + 4)` has its first positive peak at `t = ` ______ s (round off to two decimal places).

### Q16 · NAT
The system `25/(s² + 4s + 25)` is driven by a unit ramp. In the steady state the output lags the input by ______ (round off to two decimal places).

### Q17 · MSQ
Start from `T₀(s) = 1/(s² + s + 1)` (`ζ = 0.5`, `ω_n = 1`, overshoot `16.3 %`, peak time `3.63 s`). Which statements are true?

- (A) Adding a zero at `s = −1`, so `T = (s + 1)/(s² + s + 1)`, increases the percentage overshoot
- (B) Adding a zero at `s = +1`, so `T = (1 − s)/(s² + s + 1)`, makes the output first move in the direction **opposite** to its final value
- (C) Adding a real pole at `s = −1`, so `T = 1/((s² + s + 1)(s + 1))`, increases the percentage overshoot
- (D) Adding the zero at `s = −1` leaves the peak time unchanged

---

## Part D: Mixed

### Q18 · MSQ
Two systems have the unit-step responses given by `T_a(s) = 5/(s² + 2s + 5)` and `T_b(s) = 10/(s² + 2s + 10)`. Which statements are true?

- (A) Both have the same settling-time estimate `4/(ζω_n)`
- (B) Both have the same steady-state value
- (C) Both have the same percentage peak overshoot
- (D) Both have the same peak time

### Q19 · MCQ
A plant `G(s) = 1/(s(s − 1))` is in a unity negative-feedback loop with a controller `M(s)`. Consider the statements:

(i) A proportional controller `M(s) = K`, with a positive real `K`, can make the closed loop stable.
(ii) A PD controller `M(s) = K_P + K_D s`, with positive real `K_P` and `K_D`, can make the closed loop stable.

Which option is correct?

- (A) (i) is TRUE and (ii) is FALSE
- (B) (i) is FALSE and (ii) is TRUE
- (C) Both (i) and (ii) are FALSE
- (D) Both (i) and (ii) are TRUE

### Q20 · MCQ
The transfer function `T(s) = 4(s + 2)/(s² + 2s + 4)` is driven by a unit step. The response has

- (A) a final value of `1` and a peak overshoot of `16.3 %`
- (B) a final value of `2` and a peak overshoot of `16.3 %`
- (C) a final value of `2` and a peak overshoot **greater** than `16.3 %`
- (D) a final value of `1` and a peak overshoot **greater** than `16.3 %`

---

## Score yourself

<details>
<summary><b>Answer key (open after you finish all 20)</b></summary>

| Q | Answer | Q | Answer |
|---|---|---|---|
| 1 | 8.00 (range 7.80 to 8.20) | 11 | 3.63 (range 3.60 to 3.65) |
| 2 | 0.05 (range 0.05 to 0.05) | 12 | D |
| 3 | A, B | 13 | 1.30 (range 1.29 to 1.31) |
| 4 | 2.00 (range 2.00 to 2.00) | 14 | C |
| 5 | A | 15 | 0.60 (range 0.60 to 0.61) |
| 6 | 25.38 (range 25.30 to 25.50) | 16 | 0.16 (range 0.16 to 0.16) |
| 7 | 0.69 (range 0.68 to 0.69) | 17 | A, B |
| 8 | 2.00 (range 1.95 to 2.05) | 18 | A, B |
| 9 | B | 19 | B |
| 10 | A, B, D | 20 | C |

**How to read your score**

| Score | What to do |
|---|---|
| 17–20 | You are ready for Day 16 (steady-state error and Routh–Hurwitz stability). |
| 13–16 | Re-read the "Review" section for each question you missed, then redo only those questions tomorrow. |
| 12 or less | Re-read §1–§9 of the Day 15 note, redo the worked examples with the solution covered, then retake this set after 24 hours. |

Keep a note of **why** each miss happened: `τ` read as the time to reach the final value, the closed-loop time constant taken as `τ/K` instead of `τ/(1 + K)`, `ω_n` used where `ω_d` belongs, the pole angle measured from the wrong axis, a DC gain other than `1` ignored, `4/(ζω_n)` treated as exact, the overshoot formula applied to a system with a zero, the impulse-response peak put at `π/ω_d`, or "all coefficients positive" mistaken for stability.

</details>

## Solutions

<details>
<summary><b>Q1 · From the rise time to the settling time of a first-order system</b></summary>

**Answer: 8.00.**

For a first-order system `t_r = 2.2τ`, so `τ = 4.4/2.2 = 2 s`, and `t_s = 4τ = 8 s`. With the exact factors (`t_r = 2.197τ`, `t_s = 3.912τ`) the time constant is `2.003 s` and the settling time `7.83 s`; the accepted range covers both. The common slips: using `2.2τ` as the settling time (`4.4 s`, rise time confused with settling time), `3τ` (`6 s`, the 5 % band), or stopping at the time constant (`2 s`).

*Review:* §2.
</details>

<details>
<summary><b>Q2 · The time constant of a unity-feedback loop</b></summary>

**Answer: 0.05.**

`T = G/(1 + G) = (9/(0.5s + 1))/(1 + 9/(0.5s + 1)) = 9/(0.5s + 10) = 0.9/(0.05s + 1)`. The closed-loop time constant is `τ/(1 + K) = 0.5/10 = 0.05 s`, ten times smaller, while the DC gain has fallen to `0.9`. The open-loop value is `0.5 s`; dividing by `K` instead of `1 + K` gives `0.056 s`.

*Review:* §2.
</details>

<details>
<summary><b>Q3 · Facts about 1/(τs + 1)</b></summary>

**Answer: A, B.**

(A) is true: the step response `1 − e^{−t/τ}` has initial slope `1/τ`, and the final value is `1`, so the tangent reaches it at `t = τ`. (B) is true: `h(t) = (1/τ)e^{−t/τ}`, so `h(τ)/h(0⁺) = e^{−1} = 0.368`. (C) is false: at `2τ` the response has reached only `86.5 %`; the 2 % time is `3.912τ`. (D) is false: the unit-ramp response is `t − τ + τe^{−t/τ}`, which trails the ramp by `τ` for ever.

*Review:* §2.
</details>

<details>
<summary><b>Q4 · The lag of a first-order system behind a ramp</b></summary>

**Answer: 2.00.**

For `1/(τs + 1)` the unit-ramp response is `t − τ + τe^{−t/τ}`, a steady-state lag of `τ`. The system is linear, so the input `8t` gives eight times the response, and the lag is `8τ = 8 × 0.25 = 2`. The slip `0.25` forgets the amplitude of the ramp.

*Review:* §2.
</details>

<details>
<summary><b>Q5 · Pole positions and the kind of step response</b></summary>

**Answer: A.**

A response that stays bounded but never settles needs poles on the imaginary axis: `±j4` gives a step response `1 − cos 4t`, which swings between `0` and `2` for ever. (B) `−1 ± j3` is a decaying oscillation that settles. (C) `−2` and `−5` decay without oscillating and settle. (D) `+0.5 ± j3` is in the right half-plane: a **growing** oscillation, unbounded. The damping ratio of (A) is `0`, of (B) `0.316`, of (D) `−0.16`.

*Review:* §1.
</details>

<details>
<summary><b>Q6 · The overshoot of a series RLC circuit</b></summary>

**Answer: 25.38.**

`V_C/V_i = 1/(LCs² + RCs + 1) = 25/(s² + 4s + 25)`, so `ω_n = 1/√(LC) = 1/√(0.8 × 0.05) = 5 rad/s` and `ζ = (R/2)√(C/L) = 1.6 × 0.25 = 0.4`. The DC gain is `1`, and `M_p = 100 exp(−π(0.4)/√(1 − 0.16)) = 100 exp(−1.371) = 25.38 %`. Inverting the ratio, `ζ = (R/2)√(L/C) = 6.4`, would say the circuit is heavily overdamped with no overshoot at all.

*Review:* §3, §4.
</details>

<details>
<summary><b>Q7 · The peak time of a unity-feedback servo</b></summary>

**Answer: 0.69.**

`T = 25/(s² + 4s + 25)`: `ω_n = 5`, `2ζω_n = 4` so `ζ = 0.4`, and `ω_d = 5√(1 − 0.16) = 4.583 rad/s`. The peak time is `t_p = π/ω_d = 0.6856 s`. The slip `π/ω_n = 0.63 s` uses `ω_n` where the damped frequency belongs.

*Review:* §3, §4.
</details>

<details>
<summary><b>Q8 · The settling time from the characteristic equation</b></summary>

**Answer: 2.00.**

`ω_n² = 16` gives `ω_n = 4`, and `2ζω_n = 4` gives `ζ = 0.5`, so `ζω_n = 2` and `t_s = 4/2 = 2 s`. (The exact 2 % time, measured, is `2.02 s`, inside the accepted range.) The slips: `4/ω_n = 1 s` (forgetting `ζ`) and `4/ζ = 8 s`.

*Review:* §4.
</details>

<details>
<summary><b>Q9 · Moving a pole pair along a ray of constant ζ</b></summary>

**Answer: B.**

Both pairs lie on the same ray: `tan φ = 2/2 = 4/4 = 1`, so `φ = 45°` and `ζ = cos 45° = 0.7071` in both cases, and the percentage overshoot, which depends on `ζ` alone, is the same (`4.32 %`). The poles are twice as far from the origin, so `ω_n` doubles and every time is halved: `t_s = 4/σ` falls from `2 s` to `1 s` (measured ratio `2.00`). (A) and (C) would need `ζ` to change. (D) has the direction of the speed-up wrong: poles farther from the imaginary axis decay faster.

*Review:* §3, §4.
</details>

<details>
<summary><b>Q10 · Raising the gain of K/(s(s + 2))</b></summary>

**Answer: A, B, D.**

`T = K/(s² + 2s + K)` has poles `−1 ± j√(K − 1)`. Going from `K = 2` to `K = 8`: `ζ = 1/√K` falls from `0.707` to `0.354`, so (A) the overshoot rises from `4.32 %` to `30.50 %`; (B) the peak time `π/√(K − 1)` falls from `3.142 s` to `1.187 s`; (D) the real part stays at `−1`. (C) is false: because `σ = 1` in both cases, `4/(ζω_n) = 4 s` does not change (the oscillation simply gets faster inside the same decay). More gain does not speed up the decay.

*Review:* §7.
</details>

<details>
<summary><b>Q11 · ω_n from the overshoot and the peak time</b></summary>

**Answer: 3.63.**

`ζ = −ln(0.163)/√(π² + ln²(0.163)) = 1.814/3.628 = 0.500`. The peak time gives `ω_d = π/t_p = π rad/s`, and `ω_n = ω_d/√(1 − ζ²) = π/0.866 = 3.628 rad/s`. The slip `ω_n = π/t_p = 3.14` treats the peak time as `π/ω_n`; it is `π/ω_d`.

*Review:* §4.
</details>

<details>
<summary><b>Q12 · Which specifications depend on ζ alone</b></summary>

**Answer: D.**

`M_p = 100 exp(−πζ/√(1 − ζ²))` and the decay ratio `exp(−2πζ/√(1 − ζ²)) = (M_p/100)²` depend on `ζ` alone, so (D). The peak time `π/ω_d`, the rise time `(π − φ)/ω_d` and the settling time `≈ 4/(ζω_n)` all carry a factor `1/ω_n`: with the same `ζ` they scale in proportion (measured ratios `3.00` for `ω_n = 2` against `6`). Each of (A), (B) and (C) contains one of those times.

*Review:* §4.
</details>

<details>
<summary><b>Q13 · A critically damped response: the 90 % time</b></summary>

**Answer: 1.30.**

`9/(s² + 6s + 9) = 9/(s + 3)²`: `ω_n = 3`, `ζ = 1`, critically damped, with `c(t) = 1 − (1 + 3t)e^{−3t}`. The 90 % point needs `(1 + x)e^{−x} = 0.1` with `x = 3t`, which gives `x = 3.890`, so `t = 1.297 s`. The slips: treating it as first order with `τ = 1/3` (`t = τ ln 10 = 0.77 s`) and quoting the 2 % settling time (`5.834/3 = 1.94 s`).

*Review:* §5.
</details>

<details>
<summary><b>Q14 · The settling time with two real poles</b></summary>

**Answer: C.**

`T = 20/((s + 1)(s + 20))`. The pole at `−20` is twenty times farther from the imaginary axis than the pole at `−1`, so the slow pole dominates and `t_s ≈ 4/1 = 4 s`. The exact 2 % time, measured, is `3.96 s`. (A) `0.2 s = 4/20` uses the fast pole. (B) `0.9 s` is `4/ω_n` with `ω_n = √20`, as if the system were a standard second-order one. (D) `4.2 s = 4/1 + 4/20` adds the two settling times, but the modes act in parallel and the fast one is gone long before the slow one.

*Review:* §8.
</details>

<details>
<summary><b>Q15 · The first peak of an impulse response</b></summary>

**Answer: 0.60.**

`ω_n = 2`, `ζ = 0.5`, `ω_d = √3 = 1.732`, so `h(t) = (ω_n/√(1 − ζ²)) e^{−ζω_n t} sin ω_d t = 2.309 e^{−t} sin 1.732t`. Setting `dh/dt = 0` gives `tan(ω_d t) = ω_d/σ = 1.732`, so `ω_d t = φ = cos⁻¹ζ = π/3` and **`t = φ/ω_d = 1.047/1.732 = 0.6046 s`** (the peak height is `1.0926`). The slip `π/ω_d = 1.81 s` is where `h` crosses zero, which is where the **step** response peaks.

*Review:* §6.
</details>

<details>
<summary><b>Q16 · The ramp error of a second-order system</b></summary>

**Answer: 0.16.**

`ω_n = 5`, `2ζω_n = 4` so `ζ = 0.4`. The steady-state ramp error is `2ζ/ω_n = 0.8/5 = 0.16` (equivalently `2ζω_n/ω_n² = 4/25`). The slips: `0.4` (quoting `ζ`), `0.8` (`2ζ`), or `0.2` (`1/ω_n`).

*Review:* §6.
</details>

<details>
<summary><b>Q17 · What a zero and an extra pole do</b></summary>

**Answer: A, B.**

(A) is true: a left-half-plane zero adds `1/z` times the derivative of the old response, and the overshoot rises from `16.30 %` to `29.84 %` for the zero at `−1`. (B) is true: the zero at `+1` gives an initial slope of `−1`, and the output dips to `−0.28` before rising to its final value of `1`. (C) is false: the extra pole at `−1` **lowers** the overshoot (to `8.15 %`) and slows the response. (D) is false: the zero moves the peak earlier, to `2.418 s` from `π/ω_d = 3.628 s`; the standard formula no longer applies.

*Review:* §8.
</details>

<details>
<summary><b>Q18 · Two systems with the same real part but different ζ</b></summary>

**Answer: A, B.**

`T_a`: `ω_n² = 5`, `σ = 1`, `ζ = 1/√5 = 0.447`. `T_b`: `ω_n² = 10`, `σ = 1`, `ζ = 1/√10 = 0.316`. (A) is true: `σ = ζω_n = 1` for both, so the estimate `4/σ = 4 s` is the same (the exact 2 % times are `3.74 s` and `3.54 s`). (B) is true: both DC gains are `1` (`5/5` and `10/10`). (C) is false: the overshoots are `20.79 %` and `35.09 %`. (D) is false: `t_p = π/ω_d` with `ω_d = 2` and `3 rad/s`, so `1.571 s` and `1.047 s`. This is the mirror image of 2022 Q50, where `ζ` was shared and `ω_n` differed.

*Review:* §4, §10 (2022 Q50).
</details>

<details>
<summary><b>Q19 · Stabilising an unstable plant</b></summary>

**Answer: B.**

(i) With `M = K` the characteristic equation is `s(s − 1) + K = s² − s + K = 0`. The coefficient of `s` is `−1` for every `K`, so the roots sum to `+1` and at least one has a positive real part: **no** `K > 0` stabilises the loop (for `K > 1/4` the poles are `½ ± j√(K − ¼)`, stuck at a real part of `+0.5`). So (i) is FALSE. (ii) With `M = K_P + K_D s` the equation is `s² + (K_D − 1)s + K_P = 0`, which is stable for `K_D > 1` and `K_P > 0`; for `K_D = 2`, `K_P = 1` it is `s² + s + 1`. So (ii) is TRUE. The answer is **(B)**, the mirror image of 2025 Q36: a proportional term cannot move the poles of this plant left, but the derivative term supplies the damping.

*Review:* §9, §10 (2025 Q36).
</details>

<details>
<summary><b>Q20 · A numerator zero and a DC gain</b></summary>

**Answer: C.**

The DC gain is `T(0) = 4 × 2/4 = 2`, so the final value is `2`. The denominator is the standard `ω_n = 2`, `ζ = 0.5`, but the numerator `4(s + 2)` contains a zero at `−2` (which is `−1` in units of `ω_n`, the case of Ex 9): the overshoot rises from `16.30 %` to `29.84 %`. (A) and (B) apply the standard overshoot formula to a system that is not in the standard form; (A) and (D) also forget the DC gain that the extra factor `(s + 2)/2` introduces.

*Review:* §7, §8.
</details>
