# Day 15 — Control Systems II: Time Response of First- and Second-Order Systems

**Covers:** the **test signals** (impulse, step, ramp), the **transient and steady-state** parts of a response and the **pole ↔ mode map** · **first-order systems** (time constant, rise, delay and settling time, the ramp lag) · the **standard second-order system** (`ζ`, `ω_n`, pole geometry in the s-plane, the damping cases) · the **step-response specifications** (peak time, percentage overshoot, rise time, settling time, decay ratio) and how to read `ζ` and `ω_n` off a plot · the **critically damped, overdamped and undamped** cases · the **impulse** and **ramp** responses · what **gain**, **rate feedback** and **PD control** do · the effect of a **zero** or an **extra pole** and the **dominant-pole** rule · stability of a second-order polynomial
**Matches:** Day 15 of `03_Study_Plans/20_Day_Plan_Networks_Signals_Control.md` (Gate-O-Pedia pp. 4.8 – 4.26)
**Time:** about 6 hours
**Companion:** `Day15_Conceptual_Questions.md` (20 GATE-style conceptual questions with solutions)
**Needs from earlier days:** Day 14 (the closed-loop transfer function `G/(1 + GH)` and the servo `K/(s(τs + 1))`), Day 11 (the Laplace transform, partial fractions, poles and zeros), Day 3 (first- and second-order circuit responses).

> **Why this day matters.** Three past questions are time-response questions, **6 marks** in all: **2019 Q31** (2 marks: the time for a critically damped system to reach 94 % of its final value), **2022 Q50** (2: two second-order systems with the same `ζ` but different `ω_n` and DC gain, and which of four properties they share) and **2025 Q36** (2: can an integral or a PD controller stabilise a double integrator). I found no others on the step response itself, but today's formulas sit under the rest of the block: the ramp error `2ζ/ω_n` is the first steady-state-error result (Day 16), `ζ` and `ω_n` are what the root locus moves (Day 17), Day 18 relates them to the frequency response, and the PD and rate-feedback loops of §7 are the first compensators (Day 19). The day has one idea: **read `ζ` and `ω_n` from the poles, and turn every specification into a region of the s-plane.**

Every number in this note is re-checked by `tools/verify_day15.py` (377 checks). The closed-form step, impulse and ramp responses are compared with scipy simulations; the standard second-order formulas (overshoot, peak time, rise time) are compared with **measurements** on dense simulations of the transfer functions (400,001 points), not with each other; every table below is a set of counted checks; the effects of a zero, an extra pole and a second real pole are measured, not quoted; the answers to the three past questions are compared with the official keys (2022 and 2025 from the answer-key PDFs, 2019 from the scanned key, read by eye); and the answers to the 20 conceptual questions are derived independently of the key table.

## How to use this note

| Step | What | Time |
|---|---|---|
| 1 | Read §1–§2 (test signals, the pole ↔ mode map, first-order systems). **Do Ex 1 and Ex 2 with the solution covered** | 50 min |
| 2 | Read §3 (the standard second-order system, pole geometry, the damping cases). **Do Ex 3** | 40 min |
| 3 | Read §4 (peak time, overshoot, rise time, settling time; reading `ζ` and `ω_n` from a plot). **Do Ex 4 and Ex 5** | 60 min |
| 4 | Read §5–§6 (critical, over- and undamped; impulse and ramp). **Do Ex 6 – Ex 8** | 50 min |
| 5 | Read §7–§8 (gain, rate feedback, PD; zeros, extra poles, dominant poles). **Do Ex 9 and Ex 10** | 50 min |
| 6 | Read §9, then do §10: the three past-year questions. Try each one from the paper first | 40 min |
| 7 | Do §11 practice, then read §12 (mistakes) | 40 min |
| 8 | Take the **20 conceptual questions** (timed), then copy §13 onto your Control formula sheet | 45 min |

---

## 1. Time response: test signals, transient and steady state, and the pole ↔ mode map

### 1.1 The test signals

| Signal | `r(t)` | `R(s)` | What it tests |
|---|---|---|---|
| **Impulse** | `δ(t)` | `1` | the system's signature: the response is the impulse response `h(t) = L⁻¹{T(s)}` |
| **Step** | `u(t)` | `1/s` | a sudden change: speed, overshoot, settling (today) |
| **Ramp** | `t·u(t)` | `1/s²` | tracking a steadily moving reference (Day 16) |
| **Parabola** | `t²u(t)/2` | `1/s³` | tracking a constant acceleration (Day 16) |

For an LTI system `C(s) = T(s)R(s)`. Multiplying by `1/s` is integrating, so **the step response is the integral of the impulse response, and the ramp response is the integral of the step response**; read the other way, the impulse response is the derivative of the step response. That is why §6 costs almost nothing once the step response is known.

### 1.2 Transient and steady state

`c(t) = c_tr(t) + c_ss(t)`. If `T(s)` is stable the transient dies away, and for a unit step **the steady-state value is the DC gain `T(0)`** (final-value theorem: `lim s·T(s)/s`). The specifications of §4 describe how the transient gets there.

### 1.3 The pole ↔ mode map

Every pole of `T(s)` contributes a **mode** to every response. A **zero never creates a mode**: it only changes how much of each mode is present (§8).

| Pole of `T(s)` | Mode in `c(t)` | Behaviour |
|---|---|---|
| real, at `−a` (`a > 0`) | `e^{−at}` | decays; time constant `1/a` |
| real, at `+a` | `e^{+at}` | grows without bound |
| pair `−σ ± jω` (`σ > 0`) | `e^{−σt} cos(ωt + φ)` | decaying oscillation: decay rate `σ`, frequency `ω` |
| pair `±jω` | `cos(ωt + φ)` | sustained oscillation: never settles |
| pair `+σ ± jω` | `e^{σt} cos(ωt + φ)` | growing oscillation |

Three pictures to keep: **further left means faster decay** (`σ`); **further from the real axis means faster oscillation** (`ω`); and **the pole closest to the imaginary axis dominates the late response** (§8).

---

## 2. First-order systems

### 2.1 The model and its three responses

![First-order step, impulse and unit-ramp responses with the tangent at the origin](figures/d15_first_order.png)

`T(s) = K/(τs + 1) = (K/τ)/(s + 1/τ)`: one pole at `−1/τ`, DC gain `K`, **time constant `τ`**. Examples: an RC low-pass (`τ = RC`), an RL circuit (`τ = L/R`), a thermal mass, and a unity-feedback loop around an integrator (`1/(τs)` becomes `1/(τs + 1)`). The three responses, each the derivative of the next:

- **step:** `c(t) = K(1 − e^{−t/τ})`
- **impulse:** `c(t) = (K/τ) e^{−t/τ}`
- **unit ramp:** `c(t) = K(t − τ + τ e^{−t/τ})`

### 2.2 The numbers to remember

| `t` | `τ` | `2τ` | `3τ` | `4τ` | `5τ` |
|---|---|---|---|---|---|
| step response as a fraction of `K` | 63.2 % | 86.5 % | 95.0 % | 98.2 % | 99.3 % |

| Quantity | Exact | Rule of thumb |
|---|---|---|
| rise time `t_r` (10 % → 90 %) | `τ ln 9 = 2.197τ` | `2.2τ` |
| delay time `t_d` (to 50 %) | `τ ln 2 = 0.693τ` | `0.693τ` |
| settling time `t_s`, 2 % band | `τ ln 50 = 3.912τ` | `4τ` |
| settling time `t_s`, 5 % band | `τ ln 20 = 2.996τ` | `3τ` |

Two ways to read `τ` from a measured step response: **the time at which the response reaches 63.2 % of its final value**, or the **tangent at `t = 0`**: the initial slope is `K/τ`, so the tangent meets the final value `K` at `t = τ` (dotted line in the figure). A step applied at `t₀` instead of `0` gives the same response delayed by `t₀` (time invariance).

**Ramp.** A unit ramp into `1/(τs + 1)` comes out parallel to the input and **late by `τ`**: the steady-state error is `τ` (for `K = 1`; Day 16 treats the general case).

**Ex 1. An RC circuit.** `R = 10 kΩ`, `C = 100 µF`, a `5 V` step. Then `τ = RC = 1 s` and `v_C = 5(1 − e^{−t})`. The time to reach `4 V`: `e^{−t} = 0.2`, so **`t = ln 5 = 1.609 s`**. At `t = 0⁺` the capacitor is a short circuit and the current is `5 V/10 kΩ = 0.5 mA`. The 2 % settling time is `3.912 s` (`4 s` by the rule).

### 2.3 Feedback changes the time constant

**Ex 2.** A plant `19/(2s + 1)` (DC gain 19, `τ = 2 s`) in a unity-feedback loop:

`T = 19/(2s + 1 + 19) = 19/(2s + 20) = 0.95/(0.1s + 1)`

The closed-loop time constant is `τ/(1 + K) = 2/20 = 0.1 s`, twenty times faster (the 63.2 % time is `0.1 s`), and the DC gain falls from 19 to `K/(1 + K) = 0.95`, so **the steady-state error to a unit step is `0.05`**. The plant alone needed `7.8 s` to settle; the loop needs `0.39 s`. This is Day 14's gain-for-bandwidth trade, now seen in time.

---

## 3. The standard second-order system

### 3.1 The standard form and where it comes from

`T(s) = ω_n² / (s² + 2ζω_n s + ω_n²)`

`ω_n` is the **undamped natural frequency** (rad/s) and `ζ` the **damping ratio** (no units). The poles are `s = −ζω_n ± jω_n√(1 − ζ²)`. Three names to attach to them:

`σ = ζω_n` (decay rate),  `ω_d = ω_n√(1 − ζ²)` (damped frequency),  `φ = cos⁻¹ζ`

The form turns up everywhere, and in each case you read `ω_n` and `ζ` off the **closed-loop denominator**, after dividing so that the `s²` coefficient is 1:

| System | `ω_n` | `ζ` |
|---|---|---|
| unity feedback around `ω_n²/(s(s + 2ζω_n))` | `ω_n` | `ζ` |
| unity feedback around `K/(s(s + a))`, i.e. `K/(s² + as + K)` | `√K` | `a/(2√K)` |
| the servo `K/(s(τs + 1))` of Day 14, unity feedback | `√(K/τ)` | `1/(2√(Kτ))` |
| series `RLC`, output across `C` | `1/√(LC)` | `(R/2)√(C/L)` |
| mass–spring–damper, `M x″ + B x′ + K x = f` | `√(K/M)` | `B/(2√(KM))` |

### 3.2 Pole geometry

![One pole in the s-plane, and the regions a specification selects](figures/d15_s_plane.png)

The two poles lie on a **circle of radius `ω_n`**, at the angle `φ` from the **negative real axis** where **`cos φ = ζ`**; their real part is `−ζω_n` and their imaginary part `±ω_d`. The loci of constants:

| Constant | Locus |
|---|---|
| `ω_n` | a circle about the origin |
| `ζ` | a straight line through the origin (the wedge edge in the figure) |
| `σ = ζω_n` | a vertical line |
| `ω_d` | a horizontal line |

So **a specification is a region**: `M_p ≤ 16.3 %` means `ζ ≥ 0.5`, a wedge of half-angle `60°` about the negative real axis; `t_s ≤ 4 s` means `σ ≥ 1`, everything left of a vertical line; `t_p ≤ T` means `ω_d ≥ π/T`. The shaded region of the figure satisfies both of the first two. Day 17 asks where the poles of a loop can be made to lie.

### 3.3 The damping cases

| `ζ` | Poles | Name | Unit-step response |
|---|---|---|---|
| `0` | `±jω_n` | undamped | `1 − cos ω_n t`: oscillates forever, peak value 2 |
| `0 < ζ < 1` | `−ζω_n ± jω_d` | **underdamped** | oscillates about the final value inside a decaying envelope: overshoot |
| `1` | `−ω_n`, twice | **critically damped** | the fastest response with no overshoot |
| `> 1` | `−ζω_n ± ω_n√(ζ² − 1)`, both real | **overdamped** | no overshoot; the sum of two exponentials, the slower one dominates |
| `< 0` | in the **right** half-plane | negative damping | a growing oscillation: unstable |

The underdamped step response is

**`c(t) = 1 − ( e^{−ζω_n t}/√(1 − ζ²) ) · sin(ω_d t + φ)`**,  `φ = cos⁻¹ζ`

![Unit-step responses for a family of damping ratios](figures/d15_step_family.png)

**Ex 3.** `G(s) = 100/(s(s + 10))` in a unity-feedback loop. `T = 100/(s² + 10s + 100)`, so `ω_n = 10`, `ζ = 10/(2·10) = 0.5`, `φ = 60°`, `ω_d = 8.66 rad/s`. Then (formulas of §4) `M_p = 16.30 %`, `t_p = π/8.66 = 0.3628 s`, `t_r = (π − π/3)/8.66 = 0.2418 s`, and `t_s = 4/(ζω_n) = 0.8 s` by the rule (the exact 2 % value, measured, is `0.808 s`).

---

## 4. The step-response specifications of an underdamped system

### 4.1 The definitions and the formulas

![The delay, rise, peak and settling times and the overshoot drawn on one response](figures/d15_step_specs.png)

| Specification | Definition | Formula |
|---|---|---|
| **peak time** `t_p` | time of the first (largest) peak | **`π/ω_d`** |
| **percentage overshoot** `M_p` | `(c_max − c_final)/c_final × 100` | **`100 exp(−πζ/√(1 − ζ²))`** |
| **rise time** `t_r` | from 0 to 100 % of the final value | **`(π − φ)/ω_d`** |
| **settling time** `t_s` | after which the response stays within ±2 % (or ±5 %) of the final value | **`≈ 4/(ζω_n)`** (2 %),  `≈ 3/(ζω_n)` (5 %) |
| **delay time** `t_d` | time to reach 50 % of the final value | (read it off) |
| **decay ratio** | second overshoot ÷ first overshoot | `exp(−2πζ/√(1 − ζ²)) = (M_p/100)²` |

The first **undershoot** has the same value `e^{−2πζ/√(1 − ζ²)}`, measured from the final value, and the number of damped cycles before the response settles is `t_s/T_d = (2/π)√(1 − ζ²)/ζ` (`3.12` for `ζ = 0.2`). **Conventions differ between books** (rise time as 10 → 90 %, 5 → 95 % or 0 → 100 %): for an underdamped system the handbook (pp. 4.19, 4.23), and the formula above, use 0 → 100 %; it uses 10 → 90 % for critically damped and overdamped systems, which never reach 100 % in finite time. Use the definition the question states.

### 4.2 The numbers

![Overshoot against damping ratio, and the three times against damping ratio](figures/d15_mp_vs_zeta.png)

`ω_n = 1` (for any other `ω_n` divide every time by `ω_n`):

| `ζ` | `M_p` | `ω_n t_p` | `ω_n t_r` (0 → 100 %) | `ω_n t_s` exact (2 %) | `4/ζ` (rule) | rule against exact |
|---|---|---|---|---|---|---|
| 0.1 | 72.92 % | 3.157 | 1.679 | 38.383 | 40.000 | +4.2 % |
| 0.2 | 52.66 % | 3.206 | 1.809 | 19.602 | 20.000 | +2.0 % |
| 0.3 | 37.23 % | 3.293 | 1.966 | 11.230 | 13.333 | +18.7 % |
| 0.4 | 25.38 % | 3.428 | 2.163 | 8.409 | 10.000 | +18.9 % |
| 0.5 | 16.30 % | 3.628 | 2.418 | 8.076 | 8.000 | −0.9 % |
| 0.6 | 9.48 % | 3.927 | 2.768 | 5.943 | 6.667 | +12.2 % |
| 0.7 | 4.60 % | 4.399 | 3.285 | 5.979 | 5.714 | −4.4 % |
| 0.8 | 1.52 % | 5.236 | 4.164 | 3.756 | 5.000 | +33.1 % |
| 0.9 | 0.15 % | 7.207 | 6.173 | 4.700 | 4.444 | −5.4 % |

Also `ζ = 1/√2 = 0.707` gives `M_p = 4.32 %`. Read the table twice:

- **The overshoot depends on `ζ` alone**; the three times scale as `1/ω_n`. So `ζ` sets the *shape* of the response and `ω_n` the *speed*.
- **`4/(ζω_n)` is a rule, not the exact 2 % time.** The exact time is not even monotonic in `ζ`, because the response enters the ±2 % band at a peak or a trough. Over `0.1 ≤ ζ ≤ 0.9` the rule is never more than 6 % low and up to 33 % high (`ζ = 0.8`), and it is within 1 % at `ζ = 0.5`. Use it for design and for a question that says "approximately"; for an exact value, measure.

### 4.3 Which pole coordinate controls what

![Three families of pole pairs: the same real part, the same damped frequency and the same damping ratio](figures/d15_pole_families.png)

- **Same `σ` (vertical line):** the same decay factor `e^{−σt}` and the same `4/σ`; the oscillation and the overshoot change.
- **Same `ω_d` (horizontal line):** the same oscillation, the same `t_p`; the decay and the overshoot change.
- **Same `ζ` (radial line):** the same overshoot; everything scales in time. (This is 2022 Q50.)

### 4.4 Reading `ζ` and `ω_n` from a plot, and designing from a specification

![A measured step response with its peak marked, and the values read from it](figures/d15_inverse_reading.png)

To identify the standard form from a measured unit-step response:

1. the **final value** gives the DC gain;
2. `M_p` = (peak − final)/final gives **`ζ = −ln(M_p/100) / √(π² + ln²(M_p/100))`** (`5 %` gives `0.6901`, `10 %` gives `0.5912`, `16.3 %` gives `0.500`, `25 %` gives `0.4037`);
3. the peak time gives `ω_d = π/t_p`, and then **`ω_n = ω_d/√(1 − ζ²)`**;
4. write `T = (final value) · ω_n²/(s² + 2ζω_n s + ω_n²)`.

**Ex 4.** A unit-step response peaks at `1.163` at `t = 3.63 s` and settles at `1`. Then `M_p = 16.3 %`, so `ζ = 0.500`; `ω_d = π/3.63 = 0.865`, so `ω_n = 0.865/0.866 = 1.00 rad/s`, and **`T = 1/(s² + s + 1)`**.

**Ex 5. Design.** Choose `a` and `K` in `T = K/(s² + as + K)` so that `M_p ≤ 10 %` and `t_s = 2 s` (the 4/σ rule, so `σ = 2`). The overshoot gives `ζ = 0.5912`. Since `σ = a/2 = 2`, `a = 4`; then `ω_n = σ/ζ = 3.383` and **`K = ω_n² = 11.45`**. The poles are `−2 ± j2.729`, and the simulated overshoot is `10.00 %`. Two specifications needed two free parameters: `a` sets `σ` (and so `t_s`), and then `K` sets `ζ`. If `a` were already fixed at another value, no gain `K` could move `σ` (§7.1).

---

## 5. Critically damped, overdamped and undamped systems

![Critically damped and overdamped step responses, and the dominant-pole rule](figures/d15_critical_overdamped.png)

### 5.1 Critical damping, `ζ = 1`

`c(t) = 1 − (1 + ω_n t) e^{−ω_n t}`, a double pole at `−ω_n`, **no overshoot**, and the quickest approach to the final value without crossing it. In units of `1/ω_n`: the response reaches **90 % at `3.890`, 94 % at `4.522`, 98 % at `5.834`**, and the 10 → 90 % rise time is `3.358`. The handbook's `t_s = 6T` with `T = 1/ω_n` (p. 4.17) is therefore an approximation to `5.83/ω_n`.

### 5.2 Overdamping, `ζ > 1`

Two real poles `−1/τ₁` and `−1/τ₂` with `τ₁τ₂ = 1/ω_n²` and `τ₁ + τ₂ = 2ζ/ω_n`. The response is `1 − (p₂ e^{−p₁t} − p₁ e^{−p₂t})/(p₂ − p₁)` with `p₁ < p₂` the two pole magnitudes: the **slow pole** sets the speed, and the fast pole only rounds off the start (left panel; the right panel is §8.3). For `ζ = 2`, `ω_n = 1` the poles are `−0.268` and `−3.732` and the 10 → 90 % rise time is `8.23`, against `2.197/0.268 = 8.20` for the slow pole alone and `3.358` for critical damping. **More damping beyond `ζ = 1` makes the response slower, not faster.** (For `ζ > 1` do not use `ω_d`: `√(1 − ζ²)` is imaginary.)

### 5.3 Undamped and negatively damped

`ζ = 0`: poles on the imaginary axis, `c(t) = 1 − cos ω_n t`, a peak of `2` (100 % overshoot) and **no decay**: the response never settles. `ζ < 0`: the poles are in the right half-plane and the oscillation **grows**, like `e^{|ζ|ω_n t}`.

**Ex 6.** (a) `9/(s² + 6s + 9)`: `ω_n = 3`, `ζ = 6/(2·3) = 1`, so critically damped, with a 2 % settling time of `5.834/3 = 1.945 s` (the handbook's `6T` gives `2.0 s`). (b) `4/(s² + 5s + 4) = 4/((s + 1)(s + 4))`: `ω_n = 2`, `ζ = 5/(2·2) = 1.25`, overdamped. The slow pole at `−1` alone would settle in `3.91 s`; the exact 2 % time is **`4.20 s`**.

---

## 6. Impulse and ramp responses

![The impulse response is the derivative of the step response, and the unit-ramp response lags by a constant](figures/d15_impulse_ramp.png)

### 6.1 The impulse response

For `0 < ζ < 1`, `h(t) = dc/dt = ( ω_n/√(1 − ζ²) ) e^{−ζω_n t} sin(ω_d t)`. Because `h` is the derivative of the step response:

- **`h` crosses zero at `π/ω_d`**, which is exactly where the step response peaks (grey dot);
- **the first peak of `h` is at `t = φ/ω_d`** (red dot), **not** at `π/ω_d`, and its height is `ω_n e^{−ζφ/√(1 − ζ²)}`; that is where the step response rises fastest.

The handbook (p. 4.24) lists `t_p = nπ/ω_d` and `M_p` under the impulse response. Those are the extrema of the *step* response (and the zero crossings of `h`), not the peaks of `h`.

**Ex 7.** `4/(s² + 2s + 4)`: `ω_n = 2`, `ζ = 0.5`, `ω_d = 1.732`, `φ = 60°`. The impulse response `h(t) = 2.309 e^{−t} sin 1.732t` has its first peak at **`t = φ/ω_d = 0.6046 s`** with height **`2e^{−0.6046} = 1.0926`**.

### 6.2 The ramp response and the ramp error

For a unit ramp into the standard form, `E(s) = R(s)(1 − T(s)) = (s + 2ζω_n)/(s(s² + 2ζω_n s + ω_n²))`, so `e_ss = lim s·E(s) = 2ζω_n/ω_n²`:

**`e_ss = 2ζ/ω_n`**

The output follows the ramp with a **constant lag** (right panel). A larger `ω_n` lags less, but a larger `ζ` lags **more**: damping buys smoothness at the price of tracking error. Day 16 will show that this is `1/K_v` for the open loop `ω_n²/(s(s + 2ζω_n))`.

**Ex 8.** `4/(s² + 2s + 4)` (`ζ = 0.5`, `ω_n = 2`): `e_ss = 2(0.5)/2 = 0.5`: the output trails a unit ramp by half a unit.

---

## 7. Gain, rate feedback and PD control

### 7.1 The gain `K` in `K/(s(s + a))`

![Closed-loop poles and step responses of K/(s(s+2)) for four values of K](figures/d15_gain_K.png)

With unity feedback `T = K/(s² + as + K)`: `ω_n = √K`, `ζ = a/(2√K)`, and the poles are `−a/2 ± j√(K − a²/4)`. As `K` rises above `a²/4` **the real part stays at `−a/2`**: the poles climb a vertical line. For `a = 2`:

| `K` | poles | `ζ` | `M_p` | `t_p = π/√(K − 1)` | 4/σ |
|---|---|---|---|---|---|
| 0.5 | `−0.293`, `−1.707` | 1.414 | none | | |
| 1 | `−1` (double) | 1 | none | | |
| 2 | `−1 ± j1` | 0.7071 | 4.32 % | 3.142 s | 4 s |
| 5 | `−1 ± j2` | 0.4472 | 20.79 % | 1.571 s | 4 s |
| 10 | `−1 ± j3` | 0.3162 | 35.09 % | 1.047 s | 4 s |
| 50 | `−1 ± j7` | 0.1414 | 63.84 % | 0.449 s | 4 s |

**More gain buys a faster first peak and a larger overshoot, and it does not shorten the decay** (the decay factor `e^{−t}` is the same for every `K`). To change the decay one must change `a` as well. Day 17 draws exactly this vertical line as a root locus.

### 7.2 Rate (derivative) feedback

Putting the derivative in the **feedback path** of `K/(s(τs + 1))`, with `H = 1 + K_h s` (a tachogenerator, Day 14 Ex 8),

`T = K / ( τ s² + (1 + K K_h) s + K )`,  `ω_n = √(K/τ)` (unchanged),  **`ζ = (1 + K K_h)/(2√(Kτ))`**

and the numerator is still `K`: **no zero appears**, so the standard formulas apply. With `K = 100`, `τ = 0.5`: `ω_n = 14.14 rad/s`, and `K_h = 0` gives `ζ = 0.0707` and an overshoot of **80.04 %**, while `K_h = 0.1` gives `ζ = 0.778` and an overshoot of **2.05 %**.

### 7.3 PD control puts a zero in the forward path

![PD control of a double integrator: the response with and without the zero, and the derivative that the zero adds](figures/d15_pd_zero.png)

A controller `K_P + K_D s` in front of the plant `1/(Js²)` gives

`T = (K_D s + K_P)/(J s² + K_D s + K_P)`,  `ω_n = √(K_P/J)`,  `ζ = K_D/(2√(J K_P))`

with a **zero at `−K_P/K_D`** in the numerator. The damping comes from `K_D`, but the zero changes the response (§8).

**Ex 9.** `J = 10`, `K_P = K_D = 10`: `T = (10s + 10)/(10s² + 10s + 10) = (s + 1)/(s² + s + 1)`, so `ω_n = 1`, `ζ = 0.5`, and a zero at `−1`. The standard formulas would promise `M_p = 16.30 %` at `t_p = 3.628 s`; the true response has **`M_p = 29.84 %` at `t_p = 2.418 s`**. The overshoot of the PD loop is **not** the overshoot of its poles. Without `K_D` (proportional control alone) the denominator `10s² + K_P` has poles on the imaginary axis and the loop never settles.

---

## 8. Zeros, extra poles and the dominant-pole rule

### 8.1 A zero changes the weights, not the modes

![A left-half-plane zero, a right-half-plane zero and an extra real pole, each added to the same second-order system](figures/d15_zero_pole_effects.png)

Take `T₀ = ω_n²/(s² + 2ζω_n s + ω_n²)` with step response `c₀` and impulse response `h₀ = c₀′`. Adding a zero at `−z` gives `T = (1 + s/z)T₀`, and by linearity

**`c(t) = c₀(t) + (1/z) h₀(t)`**: the old step response plus `1/z` times its derivative

(right panel of the PD figure). Its consequences, for the base system `ζ = 0.5`, `ω_n = 1` (`M_p = 16.30 %`, 10 → 90 % rise time `1.638`):

**A left-half-plane zero raises the overshoot and shortens the rise time.** At the old peak time `π/ω_d` the impulse response is zero, so the new response equals the old one there, while just before it `h₀ > 0` lifts the new response above the old one: the maximum is larger and earlier. The closer the zero is to the origin, the stronger the effect:

| zero at `−z` | 0.25 | 0.5 | 1 | 2 | 5 | 20 |
|---|---|---|---|---|---|---|
| `M_p` | 171.23 % | 69.94 % | 29.84 % | 19.10 % | 16.68 % | 16.32 % |

The 10 → 90 % rise time with a zero at `−0.5`, `−1`, `−2` is `0.479`, `0.940`, `1.375` (against `1.638` without the zero).

**A right-half-plane zero starts the response in the wrong direction.** With `z > 0` in `T = (1 − s/z)T₀` the initial slope is `−ω_n²/z`, so `c(t)` first **dips below zero** (middle panel): to `−0.7522`, `−0.2802` and `−0.0912` for zeros at `+0.5`, `+1`, `+2`. The overshoot is also larger (`28.57 %`, `20.87 %`, `17.79 %` for the same three zeros, against `16.30 %`), and the peak comes **later** (`4.45`, `4.23`, `4.01 s` against `3.63 s`), the opposite of the left-half-plane zero. Systems with a right-half-plane zero are called non-minimum phase, and the wrong-way start limits how fast they can be made to respond.

### 8.2 An extra real pole makes it slower and reduces the overshoot

Multiplying `T₀` by `1/(τs + 1)` (an extra real pole at `−1/τ`) **lowers the overshoot and slows the rise**: `M_p` is `16.22, 15.72, 13.91, 8.15` and `0.00 %` for `τ = 0.1, 0.25, 0.5, 1` and `2` (poles at `−10, −4, −2, −1, −0.5`), and for `τ = 2` (a pole at `−0.5`, as far from the imaginary axis as the complex pair) there is **no** overshoot at all. The added lag smooths the response, which is the reverse of what a left-half-plane zero does.

### 8.3 The dominant-pole rule

When one real pole (or a complex pair) is much closer to the imaginary axis than the others, its mode outlasts theirs and the response looks like that of the dominant poles alone. The handbook's rule is that the others should be about **five times** farther to the left. The right panel of the figure in §5 shows the poles `−1` and `−r`, against the one-pole response `1 − e^{−t}`:

| `r` | 1 | 2 | 3 | 5 | 10 | 20 |
|---|---|---|---|---|---|---|
| largest difference from `1 − e^{−t}` | 0.3679 | 0.2500 | 0.1925 | 0.1337 | 0.0774 | 0.0427 |
| exact 2 % settling time (one pole alone: 3.912) | 5.834 | 4.600 | 4.317 | 4.135 | 4.017 | 3.963 |

So "five times farther" is a **first estimate**, not an equality: at `r = 5` the settling time is still `5.7 %` above the one-pole value and the curves differ by up to `0.134` of the final value (mostly at the start, where the true response has zero slope). Use the rule for orders of magnitude and to decide which pole to keep; do not use it for a closing numerical answer.

**Ex 10.** Poles at `−1` and `−5`, unit DC gain: `T = 5/((s + 1)(s + 5))`. By the rule, `t_s ≈ 3.91 s`. The exact 2 % time, measured, is **`4.135 s`**.

**A warning about the standard formulas.** The overshoot, peak-time and rise-time formulas of §4 are **exact only for the no-zero standard form `ω_n²/(s² + 2ζω_n s + ω_n²)`**. The handbook's own "non-standard second-order system" (p. 4.13), `(s + 2)ω_n²/(s² + 2ζω_n s + ω_n²)`, is the example: its DC gain is `2`, not `1`, and for `ω_n = 2`, `ζ = 0.5` (my choice of numbers) the overshoot is `29.84 %`, not `16.30 %`. A question that gives a zero, a controller or a numerator other than `ω_n²` is testing whether you notice; §8.1 tells you the direction of every effect.

---

## 9. Stability of a second-order polynomial

`s² + a₁s + a₀` has **both roots in the left half-plane if and only if `a₁ > 0` and `a₀ > 0`**. Reason: two real roots are both negative exactly when their sum `−a₁` is negative and their product `a₀` is positive; a complex pair has real part `−a₁/2` and product `a₀ > 0` automatically. (I also tested 5,000 random coefficient pairs.) Consequences:

- **Proportional control of a double integrator.** `1/(10s²)` with gain `K_P` gives `10s² + K_P`: the `s` coefficient is zero, so the poles are `±j√(K_P/10)`: **undamped**, never settling (marginal, not asymptotically stable).
- **An unstable plant.** `1/(s(s − 1))` with proportional gain `K` gives `s² − s + K`: the `s` coefficient is `−1` for every `K`, so **no gain stabilises it**. Adding a derivative term, `s² + (K_D − 1)s + K_P`, is stable for `K_D > 1` and `K_P > 0` (for `K_D = 2`, `K_P = 1`: `s² + s + 1`).
- **A missing power of `s` is fatal.** `10s³ + K_I` (2025 Q36, §10) has no `s²` and no `s` term, so it cannot have all roots in the left half-plane; its roots are the cube roots of `−K_I/10`, and two of them have real part `+½(K_I/10)^{1/3}`.
- **For degree three and above, positive coefficients are necessary but not sufficient.** `s³ + s² + 2s + 8` has all coefficients positive and two roots in the right half-plane. The exact test is the Routh array (Day 16).

---

## 10. Past-year questions (all solved, all consistent with the official keys)

Papers and keys: `02_Previous_Year_Papers/<year>/`. **Try each question from the paper first.** The 2019 paper and its key are scanned images, so the text of 2019 Q31 is as I read it from the page and its key (B) was read by eye; the 2022 and 2025 keys have a text layer and are compared by the verifier. The figures below are **my own plots and redrawings** (for 2025 Q36 the block diagram is redrawn from the paper).

| # | Question | Marks | Official answer | Concept it tests |
|---|---|---|---|---|
| 1 | 2019 Q31 (MCQ) | 2 | **B** (scanned key) | Critically damped `1/(s + 1)²`: the time to reach 94 % of the final value |
| 2 | 2022 Q50 (MSQ) | 2 | **A** | Same `ζ`, different `ω_n` and DC gain: what is shared (only the percentage overshoot) |
| 3 | 2025 Q36 (MCQ) | 2 | **D** | Double integrator: an integral controller cannot stabilise it, a PD controller can |

Total: **6 marks**. One more closed-loop stability question that starts from a characteristic polynomial, 2024 Q37, needs the Routh array on a shifted axis and is solved on Day 16.

### 2019 Q31 (MCQ, 2 marks): critically damped, time to 94 %
`02_Previous_Year_Papers/2019/GATE2019_EC_QuestionPaper.pdf`, PDF page 18 (scanned, printed page 13/27). A causal second-order system has `G(s) = 1/(1 + 2s + s²)` and a unit-step input `R(s) = 1/s`. The time taken by the output `c(t)` to reach 94 % of its steady-state value `lim c(t)`, rounded off to two decimal places, is (A) 5.25, (B) 4.50, (C) 3.89, (D) 2.81.

![2019 Q31: the critically damped step response with the four options marked](figures/d15_pyq_2019q31.png)

**Solution.** `1/(s + 1)²` is the standard form with `ω_n = 1` and `ζ = 1`: **critically damped**, unit DC gain, `c(t) = 1 − (1 + t)e^{−t}`. Set `c = 0.94`, i.e. `(1 + t)e^{−t} = 0.06`. There is no elementary closed form (it is a Lambert-W equation), so **test the options**:

| Option | `t` (s) | `c(t)` |
|---|---|---|
| (A) | 5.25 | 96.72 % |
| (B) | 4.50 | 93.89 % |
| (C) | 3.89 | 90.00 % |
| (D) | 2.81 | 77.06 % |

The exact root is **`t = 4.522 s`**, and **the nearest option is (B) 4.50 s**, the official answer (scanned key). Note that the exact value rounds to `4.52`, which is not printed; the question is answered by the closest option, and `4.50 s` corresponds to `93.89 %`, which rounds to `94 %`.

**The traps.** (D) 2.81 s is what you get by treating the double pole as a single pole at `−1`: `1 − e^{−t} = 0.94` gives `t = ln(1/0.06) = 2.813 s`. (C) 3.89 s is the **90 %** time of the critically damped response, and the "2 % settling time" would be `5.834 s`, which is not offered. I found no simple slip that produces (A).

### 2022 Q50 (MSQ, 2 marks): same `ζ`, different `ω_n` and DC gain
`02_Previous_Year_Papers/2022/GATE2022_EC_QuestionPaper.pdf`, PDF page 42. Two LTI systems have `G₁(s) = 10/(s² + s + 1)` and `G₂(s) = 10/(s² + s√10 + 10)` and unit-step responses `y₁(t)` and `y₂(t)`. Which statements are true? (A) the same percentage peak overshoot, (B) the same steady-state value, (C) the same damped frequency of oscillation, (D) the same 2 % settling time.

![2022 Q50: the poles of G₁ and G₂ on one radial line, and the two step responses](figures/d15_pyq_2022q50.png)

**Solution.** Read `ω_n` and `ζ` from each denominator, and the DC gain from the numerator:

| | `ω_n²` | `2ζω_n` | `ω_n` | `ζ` | DC gain |
|---|---|---|---|---|---|
| `G₁` | 1 | 1 | 1 | 0.5 | `10/1 = 10` |
| `G₂` | 10 | `√10` | `√10` | `√10/(2√10) = 0.5` | `10/10 = 1` |

**(A) true:** the percentage overshoot depends on `ζ` alone, so both are `16.30 %` (the absolute peaks differ: 11.63 and 1.163). **(B) false:** the final values are `10` and `1`. **(C) false:** `ω_d = ω_n√(1 − ζ²) = 0.866` and `2.739 rad/s`. **(D) false:** `4/(ζω_n) = 8 s` and `2.53 s` (exact 2 % times, measured: `8.08 s` and `2.55 s`). The answer is **A only**, the official key.

**The traps.** Normalising both denominators and forgetting the numerators gives a false (B); and (D) needs `σ = ζω_n`, which is `0.5` and `1.58`, not the same.

### 2025 Q36 (MCQ, 2 marks): integral and PD control of a double integrator
`02_Previous_Year_Papers/2025/GATE2025_EC_QuestionPaper.pdf`, PDF page 31. `G(s) = 1/(10s²)` is the transfer function of a second-order system, and a controller `M(s)` is connected in the unity-feedback configuration shown. (i) There exists **no** controller `M(s) = K_I/s`, with `K_I` a positive real number, for which the closed loop is stable. (ii) There exists **at least one** controller `M(s) = K_P + sK_D`, with `K_P` and `K_D` positive real numbers, for which the closed loop is stable. Options: (A) (i) TRUE and (ii) FALSE, (B) (i) FALSE and (ii) TRUE, (C) both FALSE, (D) both TRUE.

![2025 Q36: the loop, the roots of the integral-control polynomial, and the PD responses](figures/d15_pyq_2025q36.png)

**Solution.** The closed loop is `T = MG/(1 + MG)`.

**(i)** `M = K_I/s` gives `T = K_I/(10s³ + K_I)`. The characteristic polynomial `10s³ + K_I` has **no `s²` and no `s` term**, so it cannot have all its roots in the left half-plane. Explicitly the roots are the cube roots of `−K_I/10`: one real negative root and a pair with real part `+½(K_I/10)^{1/3}`. For `K_I = 10` they are `−1` and `0.5 ± j0.866`. So for every `K_I > 0` two roots are in the right half-plane: **no such controller exists, and (i) is TRUE**.

**(ii)** `M = K_P + K_D s` gives `T = (K_D s + K_P)/(10s² + K_D s + K_P)`. By §9 the polynomial `10s² + K_D s + K_P` is stable for **every** positive `K_P` and `K_D` (for instance `K_P = K_D = 10` gives `ζ = 0.5`, `ω_n = 1`). So such a controller exists, and **(ii) is TRUE**.

Both statements are true: **(D)**, the official key.

**The traps.** Proportional control alone gives `10s² + K_P` with poles `±j√(K_P/10)`: a student who stops there concludes "a double integrator cannot be stabilised by `K_P`" and is tempted by (A) or (C); the derivative term is what supplies the missing damping. The integral controller looks attractive because it adds an integrator, but it adds phase lag, and the cubic shows it.

---

## 11. Practice (answers at the end of this section)

**P1.** A first-order thermometer with unit DC gain reaches 90 % of a step change after `6.9 s`. Find `τ`, the 2 % settling time (by the `4τ` rule, and exactly) and the time to reach 50 %.

**P2.** `G(s) = 16/(s(s + 2))` in a unity-feedback loop. Find `ω_n`, `ζ`, `M_p`, `t_p`, `t_r` and `t_s`.

**P3.** `G(s) = K/(s(s + 6))` in unity feedback. Find `K` for a 10 % overshoot, and then `t_p` and `t_s`.

**P4.** A unit-step response (final value `1`) has its first peak `1.25` at `t = 0.5 s`. Find `T(s)` and the settling time.

**P5.** The closed-loop poles of a system are `−2 ± j4`. Find `ω_n`, `ζ`, `M_p`, `t_p` and `t_s`.

**P6.** For the servo `K/(s(τs + 1))` with `K = 100`, `τ = 0.5` and `H = 1 + K_h s`, find the `K_h` that gives `ζ = 0.7`, and the resulting overshoot.

<details><summary><b>Answers</b></summary>

**P1.** `1 − e^{−6.9/τ} = 0.9` gives `6.9/τ = ln 10`, so **`τ = 6.9/2.3026 = 3.00 s`**. The rule gives `t_s = 4τ = 12 s`; the exact 2 % time is `3.912τ = 11.72 s`. The 50 % time is `0.693τ = 2.08 s`.

**P2.** `T = 16/(s² + 2s + 16)`: **`ω_n = 4`**, `2ζω_n = 2` so **`ζ = 0.25`**. `ω_d = 4√(1 − 0.0625) = 3.873`. `M_p = 100e^{−π(0.25)/0.9682} = ` **`44.43 %`**; `t_p = π/3.873 = ` **`0.811 s`**; `t_r = (π − cos⁻¹0.25)/3.873 = ` **`0.471 s`**; `t_s = 4/(ζω_n) = ` **`4 s`** (the exact 2 % value is `3.53 s`).

**P3.** `ζ = 0.5912` for 10 % overshoot. `T = K/(s² + 6s + K)` gives `2ζω_n = 6`, so `ω_n = 6/(2 × 0.5912) = 5.075`, and **`K = ω_n² = 25.75`**. Then `ω_d = 5.075 × 0.8065 = 4.093` and **`t_p = π/4.093 = 0.768 s`**; `t_s = 4/(ζω_n) = 4/3 = ` **`1.333 s`** (note `ζω_n = a/2 = 3`).

**P4.** `M_p = 25 %`, so `ζ = 0.4037`. `ω_d = π/0.5 = 6.283`, so `ω_n = 6.283/√(1 − 0.4037²) = 6.868`. `ω_n² = 47.17` and `2ζω_n = 5.545`: **`T = 47.17/(s² + 5.545s + 47.17)`**, and `t_s = 4/(ζω_n) = 4/2.773 = ` **`1.443 s`**.

**P5.** `ω_n = √(2² + 4²) = √20 = ` **`4.472`**; `ζ = 2/4.472 = ` **`0.4472`**. `M_p = 100e^{−π(2)/4} = 100e^{−π/2} = ` **`20.79 %`**; `t_p = π/ω_d = π/4 = ` **`0.785 s`**; `t_s = 4/σ = 4/2 = ` **`2 s`** (exact 2 % value `1.87 s`).

**P6.** The denominator is `0.5s² + (1 + 100K_h)s + 100`, so `ζ = (1 + 100K_h)/(2√50)`. For `ζ = 0.7`: `1 + 100K_h = 1.4 × 7.071 = 9.899`, so **`K_h = 0.0890`**. The measured overshoot is `4.60 %` (the value for `ζ = 0.7`).

</details>

---

## 12. The mistakes that cost marks (checklist)

**First order**
- [ ] Treating `τ` as the time to **reach** the final value: it is the time to reach **63.2 %** (the tangent reaches the final value at `τ`).
- [ ] Forgetting `K`: the step response of `K/(τs + 1)` ends at `K`, not at `1`.
- [ ] Using `τ` for the closed-loop time constant of a unity-feedback loop instead of `τ/(1 + K)`.
- [ ] Calling `4τ` exact (`3.912τ`) or `3τ` the 2 % time (it is the 5 % time).

**Second order**
- [ ] Applying the formulas without first putting the closed loop in the standard form: divide so the `s²` coefficient is 1, read `ω_n² = ` constant term and `2ζω_n = ` `s` coefficient, and **check the numerator** (a DC gain other than 1, or a zero).
- [ ] Using `ω_n` in `t_p = π/ω_d`.
- [ ] Measuring the angle of a pole from the **imaginary** axis: `cos φ = ζ` is measured from the **negative real axis**.
- [ ] Forgetting that `M_p` is **relative to the final value**: the DC gain does not change it (2022 Q50).
- [ ] Reading `ζ = a/√K` instead of `a/(2√K)` for `K/(s(s + a))`.
- [ ] Using `4/(ζω_n)` when the question asks for the 5 % time (`3/(ζω_n)`), or as the exact value.
- [ ] Believing that more gain always makes `K/(s(s + a))` settle faster: the real part stays `−a/2` (§7.1).
- [ ] Using `ω_d` for an overdamped system (`√(1 − ζ²)` is imaginary when `ζ > 1`), or believing that `ζ > 1` is faster than `ζ = 1`.
- [ ] Putting the first peak of the **impulse** response at `π/ω_d` (that is its zero crossing; the peak is at `φ/ω_d`).

**Zeros, poles, stability**
- [ ] Applying the overshoot formula to a transfer function with a **zero** (PD control: `16.3 %` becomes `29.8 %`).
- [ ] Assuming a zero slows the response (a left-half-plane zero speeds it and raises the overshoot; a right-half-plane zero makes it start the wrong way).
- [ ] Assuming an extra pole only slows things (it also lowers the overshoot).
- [ ] Neglecting a pole that is only two or three times farther away than the dominant one (§8.3).
- [ ] Concluding "stable" from positive coefficients for a polynomial of degree three or more; and forgetting that a zero `s` coefficient (proportional control of `1/s²`) means **marginal**, not stable.

---

## 13. One-page formula sheet (copy this)

```
TEST SIGNALS             impulse 1, step 1/s, ramp 1/s^2, parabola 1/s^3.   C(s) = T(s) R(s)
                         step response = integral of the impulse response;  ramp response = integral of the step response
                         stable T, unit step:  steady-state value = T(0)  (the DC gain)
POLE -> MODE             real -a: e^{-at}     pair -sigma +- jw: e^{-sigma t} cos(wt + phi)     RHP: grows     +-jw: never settles
                         a zero changes the weights of the modes, it never creates one
FIRST ORDER              T = K/(tau s + 1)    pole -1/tau    step K(1 - e^{-t/tau})    impulse (K/tau) e^{-t/tau}
                         ramp K(t - tau + tau e^{-t/tau})    63.2 / 86.5 / 95.0 / 98.2 / 99.3 % at 1..5 tau
                         tr(10-90 %) = 2.197 tau   td = 0.693 tau   ts = 3.912 tau (2 %, rule 4 tau)   2.996 tau (5 %, rule 3 tau)
                         tangent at t = 0 meets the final value at t = tau.   unit-ramp lag = tau
                         unity feedback around K/(tau s+1): time constant tau/(1+K), DC gain K/(1+K)
SECOND ORDER (standard)  T = wn^2/(s^2 + 2 zeta wn s + wn^2)     poles  -zeta wn +- j wd,  wd = wn sqrt(1 - zeta^2)
                         |pole| = wn    sigma = zeta wn    cos(phi) = zeta,  phi from the NEGATIVE REAL axis
                         K/(s(s+a)), unity fb:  wn^2 = K, 2 zeta wn = a        series RLC across C:  wn = 1/sqrt(LC), zeta = (R/2) sqrt(C/L)
                         servo K/(tau s^2 + s) : wn = sqrt(K/tau), zeta = 1/(2 sqrt(K tau))      mass-spring-damper: wn = sqrt(K/M), zeta = B/(2 sqrt(K M))
UNDERDAMPED STEP         c = 1 - e^{-zeta wn t} sin(wd t + phi)/sqrt(1 - zeta^2)
                         tp = pi/wd      Mp = 100 exp(-pi zeta/sqrt(1 - zeta^2)) %      tr(0-100 %) = (pi - phi)/wd
                         ts(2 %) ~ 4/(zeta wn)     ts(5 %) ~ 3/(zeta wn)     (a rule: for 0.1 <= zeta <= 0.9 it is at most 6 % below and up to 33 % above the exact value)
                         decay ratio = exp(-2 pi zeta/sqrt(1 - zeta^2)) = (Mp/100)^2      cycles before settling = (2/pi) sqrt(1 - zeta^2)/zeta
                         zeta = -ln(Mp/100)/sqrt(pi^2 + ln^2(Mp/100))       wn = pi/(tp sqrt(1 - zeta^2))       Mp depends on zeta only
                         Mp for zeta = 0.1 ... 0.9:  72.9, 52.7, 37.2, 25.4, 16.3, 9.5, 4.6, 1.5, 0.15 %;   zeta = 0.707: 4.3 %
OTHER DAMPING            zeta = 1:  c = 1 - (1 + wn t) e^{-wn t};  90 / 94 / 98 % at 3.89 / 4.52 / 5.83 per wn;  tr(10-90 %) = 3.36/wn;  no overshoot
                         zeta > 1:  poles -zeta wn +- wn sqrt(zeta^2 - 1);  the slow pole dominates;  no overshoot;  more zeta = slower
                         zeta = 0:  c = 1 - cos(wn t), peak 2, never settles.    zeta < 0: right-half-plane poles, growing oscillation
IMPULSE AND RAMP         h(t) = dc/dt = (wn/sqrt(1 - zeta^2)) e^{-zeta wn t} sin(wd t);   first peak at phi/wd (NOT pi/wd);   zero crossings at n pi/wd
                         unit-ramp error of the standard form:  e_ss = 2 zeta/wn
GAIN, RATE, PD           K/(s(s+a)): poles -a/2 +- j sqrt(K - a^2/4): real part fixed, zeta = a/(2 sqrt K) falls, Mp and wd rise as K rises
                         H = 1 + Kh s on K/(s(tau s+1)):  wn unchanged,  zeta = (1 + K Kh)/(2 sqrt(K tau)),  no zero
                         PD (Kp + Kd s) on 1/(J s^2):  T = (Kd s + Kp)/(J s^2 + Kd s + Kp),  zero at -Kp/Kd
ZEROS AND POLES          LHP zero at -z:  c = c0 + (1/z) dc0/dt   (more overshoot, faster)      RHP zero: starts the wrong way, slope -wn^2/z
                         extra LHP real pole: less overshoot, slower       the standard formulas are exact ONLY for the no-zero standard form
                         dominant pole: the others at least ~5 times farther left gives a first estimate only (ts about 6 % high at ratio 5)
STABILITY                s^2 + a1 s + a0 stable  <=>  a1 > 0 and a0 > 0.    Degree >= 3: positive coefficients are necessary, not enough (Routh, Day 16)
```

---

## 14. Self-test before you move to Day 16

You are ready if you can, **without looking**:

- [ ] write the step, impulse and ramp responses of `K/(τs + 1)`, read `τ` from a plot, and quote `t_r`, `t_d` and `t_s` (Ex 1, Ex 2)
- [ ] put a closed loop in the standard form and read `ω_n` and `ζ` (Ex 3, the table of §3.1)
- [ ] locate the poles from `ζ` and `ω_n`, and turn a specification into a region of the s-plane (§3.2)
- [ ] compute `M_p`, `t_p`, `t_r` and `t_s`, and say which of them depend on `ζ` only
- [ ] find `ζ` and `ω_n` from a measured peak and peak time (Ex 4), and design `a` and `K` from `M_p` and `t_s` (Ex 5)
- [ ] describe the critically damped, overdamped and undamped responses, and find the 94 % time of `1/(s + 1)²` (2019 Q31)
- [ ] place the first peak of the impulse response, and find the ramp error `2ζ/ω_n` (Ex 7, Ex 8)
- [ ] say what more gain, rate feedback and a PD zero do to the poles and to the response (§7, Ex 9)
- [ ] predict the effect of a left-half-plane zero, a right-half-plane zero and an extra pole (§8), and state when the dominant-pole rule is only an estimate
- [ ] decide which of four properties two second-order systems share (2022 Q50) and whether a controller stabilises a double integrator (2025 Q36)
- [ ] score at least 17/20 on `Day15_Conceptual_Questions.md`

**Day 16 preview: steady-state error and Routh–Hurwitz stability.** Today you asked how the output **gets** to its final value; tomorrow you ask **where it ends up** for a step, a ramp and a parabola, and how to tell whether it gets there at all. The **system type** and the **error constants** `K_p`, `K_v`, `K_a` give the steady-state error of a unity-feedback loop (the ramp error `2ζ/ω_n` of §6.2 is the first case), and the **Routh array** counts the right-half-plane roots of a characteristic polynomial without solving it, which is how you handle the cubics and quartics that §9 could not (Gate-O-Pedia pp. 4.27 – 4.37). The first past question is 2024 Q37.

---

## 15. Sources and further reading

**Pages read for this note.** A research pass read the five Wikipedia pages below through a page-reading tool, and I read the handbook pages as images. I give the coverage of each and mark what came back verbatim; every statement that matters was also verified numerically in this repository.

- **Gate-O-Pedia handbook** (`01_Notes/`), pp. 4.8 – 4.26 (PDF pages 224 – 242): **all 19 pages were rendered as images and viewed** (in two-page contact sheets, with pp. 4.10, 4.13, 4.15, 4.17, 4.21, 4.24, 4.25 and 4.26 re-checked at full size), because the text extraction loses the Greek symbols and the diagrams. The handbook supplied: the first-order table of responses (p. 4.10), the second-order open- and closed-loop forms and the `ω'_n = √K ω_n`, `ζ' = ζ/√K` rule (p. 4.13), the first-order rise-, delay- and settling-time rules (p. 4.12), the damping cases and their pole plots (pp. 4.14 – 4.17), the second-order 0 → 100 % rise time (p. 4.19), the list of specifications (p. 4.21), the rise-time convention (0 → 100 % for under- and undamped, 10 → 90 % for critically damped and overdamped, p. 4.23), the impulse response (p. 4.24) and the cascade of a first-order block with a second-order system (pp. 4.25 – 4.26). **Corrections and cautions, each checked against the page image or by simulation:**
  - **p. 4.10 (first-order table):** the step row prints `C(S) = AK[1/S − 1/(s + 1)]`, which should read `1/(s + 1/T)`, and `C(t) = A(1 − e^{−t/T})u(t)`, which drops the `K` (the graph on the same page and the impulse row have `AK`).
  - **p. 4.13:** item (2), `Kω_n²/(s² + 2ζω_n s + ω_n²)`, is labelled "d.c gain = 0"; its DC gain is `K`. The page ends with a "non-standard second-order system" `(s + 2)ω_n²/(…)`; the standard formulas do not apply to it (§8.3).
  - **p. 4.15:** the overdamped case is printed "1 < ξ < 0"; it means `ζ > 1`.
  - **p. 4.17:** critical damping "t_s = 6T" (2 %), with `T = 1/ω_n`, is an approximation of `5.83/ω_n`.
  - **p. 4.21:** item (8), named "Maxima peak overshoot", has the formula `C_ss − C(t_pu1) = A e^{−2πξ/√(1 − ξ²)}`, which is the height of the first **undershoot**.
  - **p. 4.24:** the impulse-response section lists the step-response quantities `t_p = nπ/ω_d` and `M_p`; the first peak of the impulse response itself is at `φ/ω_d` (§6.1).
  - **pp. 4.25 – 4.26:** the cascade pages mark the second-order formulas "Formula Applicable", "Formula Allowed" or "Formula Invalid" depending on the real pole's position and on the numerator. The annotations are terse and **I am not sure I have read the intended cases**; what I verified is the rule of §8 (a zero changes the overshoot and the peak time; an extra pole lowers the overshoot; the formulas are exact only without a zero).
- [Wikipedia: Time constant](https://en.wikipedia.org/wiki/Time_constant), [Rise time](https://en.wikipedia.org/wiki/Rise_time), [Settling time](https://en.wikipedia.org/wiki/Settling_time), [Step response](https://en.wikipedia.org/wiki/Step_response) and [Overshoot (signal)](https://en.wikipedia.org/wiki/Overshoot_(signal)). All five came back as page text, but the reading tool could not state the character counts it had read (the counts it gave were the HTML sizes), and **formulas came back with fraction bars and radicals dropped**, so I could not confirm any formula from the returned text and relied on the numerical verification instead. What the pages did support: 63.2 % after one time constant and decay to 37 %, and "after about five time constants" the output has effectively reached its final value (the page gives no `3τ` value); the 10 → 90 % rise time as "approximately equal to 2.2 RC"; a 2 % or 5 % settling band; and the overshoot formula and its inverse `ζ = −ln(PO/100)/√(π² + ln²(PO/100))` (radicals lost in the text). **Defects I noticed:** in *Rise time* a conflicting statement is flagged by the page itself and the control-theory convention (0 → 100 %, 5 → 95 %, 10 → 90 % for under-, critically and overdamped systems) is attributed to one textbook, so conventions do differ; a garbled 20 → 80 % line; a quadratic rise-time fit that does not match the exact form; in *Step response* the page works with a two-pole amplifier and has no `ζ`–`ω_n` overshoot formula, and it states the settling band one-sidedly (`S(t) ≤ 1 + Δ`); and the page *Overshoot (signal)* defines overshoot "from the desired response" (Ogata's wording), which equals the control-theory "from the final value" only for a unit step. None of the pages gives a peak-time, damped-frequency or dominant-pole formula.

**Standard results not taken from those pages, so derived and verified in this repository** (`tools/verify_day15.py`): the step, impulse and ramp responses of first and second order (closed forms against scipy, for every damping case); the pole geometry; the overshoot, peak-time, rise-time and decay-ratio formulas against measurement; the inverse formula for `ζ`; the critically damped and overdamped times; the measured accuracy of the `4/(ζω_n)` rule (the table of §4.2); the impulse-response peak at `φ/ω_d`; the ramp error `2ζ/ω_n`; the gain, rate-feedback and PD results; the effect of a left- and a right-half-plane zero, of an extra pole and of a second real pole; the stability of a quadratic (5,000 random cases); the roots of `10s³ + K_I`; and the three past questions.

**Not verified numerically:** the hardware examples (thermal mass, tachogenerator) and the general remark that a right-half-plane zero limits how fast a system can be made to respond (standard; only the wrong-way start is measured here).

**About the answer keys and the figures.** The 2022 and 2025 keys have a text layer and were compared directly by the verifier: 2022 Q50 is **A** (an MSQ with a single correct option) and 2025 Q36 is **D**. The 2019 key is a scanned image, which I read **by eye**: 2019 Q31 is **B**. The 2019 paper is scanned, so the question text of 2019 Q31 is as I read it from the page image; the exact 94 % time is `4.522 s`, and only the official key (B, `4.50`) tells you which option the examiners intended. **The claim that no other past question is on the first- and second-order step response** rests on the question map I built from the text layers of 2022 – 2026 and the OCR text of the scanned 2019 – 2021 papers; a question that the OCR garbled could have escaped it.

**Recommended practice:** Gate-O-Pedia pp. 4.8 – 4.26 after this note, with the cautions above in mind; a standard control text (Nise, Ogata or Kuo) for more time-response problems, or the NPTEL and MIT OCW control lectures (I did not extract their text for this note); then `Day15_Conceptual_Questions.md`.
