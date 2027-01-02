# Day 18 — Control Systems V: Frequency Response (Bode, Polar and Nyquist Plots; Gain and Phase Margin)

**Covers:** the **steady-state response to a sinusoid** and the frequency response `G(jω)` · **Bode plots** (the building blocks, the straight-line rules and their errors, the procedure, reading a transfer function off a plot) · the **second-order factor**: resonant peak `M_r`, `ω_r`, bandwidth and the link to `ζ` · **minimum and non-minimum phase**, the all-pass and the pure delay · the **polar plot** (start, end, asymptote) · the **principle of the argument** and the **Nyquist criterion** `Z = P + N` (indentations, open-loop unstable loops, conditional stability, poles on the axis) · **gain margin and phase margin** · the **delay margin** · the handbook's tables and where they misprint
**Matches:** Day 18 of `03_Study_Plans/20_Day_Plan_Networks_Signals_Control.md` (Gate-O-Pedia pp. 4.46 – 4.67)
**Time:** about 7 hours
**Companion:** `Day18_Conceptual_Questions.md` (20 GATE-style conceptual questions with solutions)
**Needs from earlier days:** Day 14 (transfer function, poles and zeros, the closed loop `G/(1 + GH)`), Day 15 (`ζ`, `ω_n` and the overshoot of the second-order system), Day 16 (the Routh array, the marginal gain `K_c`, conditional stability), Day 17 (the `jω` crossing of the root locus is today's phase crossover).

> **Why this day matters.** The frequency response has **nine past-year questions, 11 marks** (2019 – 2025): **2019 Q6** and **2023 Q57** (read the number of poles and zeros off an asymptotic Bode plot), **2024 Q12** (40 dB/decade is how many dB per octave), **2022 Q42** (a Bode plot of an op-amp circuit fixes `R` and `C`; 2 marks), **2023 Q25** (the phase crossover frequency), **2025 Q16** (gain and phase crossover on a Nyquist plot) and **2020 Q11, 2021 Q14, 2022 Q21** (count encirclements on a Nyquist plot or a mapped contour). Almost every one is a **counting question**: slopes on a Bode plot, encirclements on a Nyquist plot. The marks are lost on the **conventions** (clockwise or counter-clockwise, which `P` goes into `Z = P + N`, dB per decade or per octave). §7 fixes one convention and sticks to it. §10 shows that **one of the three encirclement keys (2021 Q14) only follows from a stated reading of its figure**, and says which.

Every number in this note is re-checked by `tools/verify_day18.py` (511 checks). The frequency response is **never taken from the rules it is meant to test**: the steady-state amplitude and phase are measured on a simulated output; the Bode rules are compared with the exact curve of the transfer function (slope changes on 300 random loops, the high-frequency slope and phase on 200, the initial line on 160 loops of type 0 to 3); the polar-plot start and end on 300 random loops; the principle of the argument on 600 random circles (296 counter-clockwise, 304 clockwise); the **Nyquist criterion on 4,038 random open loops** (0, 1 or 2 poles at the origin, some with a pair on the imaginary axis, right-half-plane poles and zeros, gain `0.05 … 60`, 800 of them with negative gain), where `Z = P + N_cw` equals the number of closed-loop right-half-plane roots **in every case**; the counting shortcut of §7.4 on 2,353 random loops of type 0 and 1; the sign rule "stable ⇔ PM > 0 and GM > 1" on 4,729 random loops (it holds in all of them, and **fails** in 128 of 271 loops with several crossovers, so it is not a general test), and the handbook's Type A and Type B rows of the sign table on named loops (§8.3); the delay margin by three independent methods (a root solve of `s(s + 1) + e^{−sT} = 0`, the Nyquist count and a Padé model). The nine past-year questions are solved **independently of their keys** and then compared with the official key PDFs.

## How to use this note

| Step | What | Time |
|---|---|---|
| 1 | Read §1–§2 (the sinusoid, Bode building blocks). **Do Ex 1** | 35 min |
| 2 | Read §3 (second-order factor, `M_r`, bandwidth, `ζ` and PM). **Do Ex 2** | 45 min |
| 3 | Read §4–§5 (constructing a Bode plot, reading a transfer function, minimum phase). **Do Ex 3** | 55 min |
| 4 | Read §6 (the polar plot). **Do Ex 4, then sketch the start and end of three other loops from memory** | 30 min |
| 5 | Read §7 (principle of the argument, the contour, the Nyquist criterion). **Do Ex 5 and Ex 6** | 75 min |
| 6 | Read §8–§9 (gain and phase margin, delay margin). **Do Ex 7, Ex 8 and Ex 9** | 55 min |
| 7 | Do §10: the nine past-year questions. Try each one from the paper first | 50 min |
| 8 | Do §11 practice, then read §12 (mistakes) | 40 min |
| 9 | Take the **20 conceptual questions** (timed), then copy §13 onto your Control formula sheet | 45 min |

---

## 1. The frequency response

### 1.1 What a stable system does to a sinusoid

Apply `u(t) = A sin(ωt)` to a **stable** linear time-invariant system `H(s)`. When the transient has died out the output is

`y_ss(t) = A · |H(jω)| · sin(ωt + ∠H(jω))`.

The reason is that `e^{jωt}` is an **eigenfunction** of every LTI system: the input `e^{jωt}` produces `H(jω) e^{jωt}`, and a sine is the imaginary part of `e^{jωt}`. So the complex number `H(jω)` carries everything: its **modulus is the amplitude gain**, its **angle is the phase shift** (a lag when negative). The function `H(jω)` for `ω ≥ 0` is the **frequency response**: the transfer function evaluated **on the imaginary axis**, `s = jω`. Linearity lets you treat each frequency of the input separately, and `ω = 0` is a constant input, passed with the gain `H(0)`.

Two warnings. **Unstable systems have no steady state**: for `1/(s − 1)` driven by `sin t` the output is above `10⁶` at `t = 20` (verified), so `H(jω)` still exists as a number but means nothing as a steady-state gain. **A marginally stable system** is a trap of its own: the integrator `1/s` driven by `sin 2t` gives `(1 − cos 2t)/2`, whose oscillating part has amplitude `1/2 = |H(2j)|` and phase `−90°`, but whose constant part `1/2` never decays.

### Ex 1 — the steady state of `1/(0.1 s + 1)` for `u = 2 + 3 sin 10t`

The constant `2` passes with `H(0) = 1`. At `ω = 10`: `H(j10) = 1/(1 + j) = (1/√2) ∠ −45°`. Superposing,

`y_ss = 2 + (3/√2) sin(10t − 45°) = 2 + 2.1213 sin(10t − 45°)`.

A phase of `−45°` at `10` rad/s is a **time** lag of `45/360` of a period `T = 2π/10 = 0.628 s`, that is `T/8 = 78.5 ms`. Verified: the verifier simulates the system, discards the transient and fits a sinusoid (with a constant term) to the rest; amplitude, phase and mean agree with `|H|`, `∠H` and `H(0)` to five digits.

![The response of 1/(0.1s + 1) to 3 sin 10t: the output is a delayed and smaller sinusoid, read off the Bode plot at omega = 10](figures/d18_sinusoid_response.png)

### 1.2 Three pictures of one function

| Plot | What is drawn | Use it for |
|---|---|---|
| **Bode** | `20 log₁₀ \|G\|` (dB) and `∠G` (degrees), each against `log₁₀ ω` | building the response factor by factor; corner frequencies, slopes, crossovers, margins; finding a transfer function from a plot |
| **Polar** | the point `G(jω)` in the complex plane, `ω` a parameter along the curve | the shape of the response; the start and the end of the curve |
| **Nyquist** | the polar plot for `ω ≥ 0`, **plus its mirror image** (`ω ≤ 0`), closed by the arcs at infinity | stability of the closed loop by counting encirclements of `−1` |

---

## 2. Bode plots: the building blocks

### 2.1 Decibels, decades and octaves

The magnitude is plotted as `20 log₁₀ |G|` dB (20, because `|G|` is an **amplitude** ratio). A factor of 10 in `|G|` is 20 dB and a factor of 2 is 6.02 dB. The frequency axis is logarithmic: a **decade** is a factor of 10 in `ω`, an **octave** a factor of 2 (`log₁₀ 2 = 0.301`). Hence

`20 dB/decade = 20 × 0.301 = 6.02 dB/octave`,   `40 dB/decade = 12.04 dB/octave`.

**2024 Q12** asks for `40 dB/decade` in dB per octave: **(A) 12** (the others, 6, 20 and 10 dB/octave, are 19.9, 66.4 and 33.2 dB/decade; verified). The handbook (p. 4.49) writes "slope = dB/decade = dB/octave", which mixes the two units; it is a shorthand, and the two numbers differ by the factor 3.32.

The reason for the logarithms is that the **product** of factors becomes a **sum**: if `G = K₀ G₁ G₂ ⋯` then `|G|_dB = 20 log K₀ + |G₁|_dB + |G₂|_dB + ⋯` and `∠G = ∠G₁ + ∠G₂ + ⋯`. So you draw each factor once and **add the curves**.

### 2.2 The building blocks

Write every loop in the **Bode (time-constant) form**

`G(s) = K₀ (1 + s/ω_z1)(1 + s/ω_z2) ⋯ / ( s^p (1 + s/ω_p1)(1 + s/ω_p2) ⋯ )`,

with `K₀ = lim s^p G(s)`, the constant of the form, and `p` the number of poles at the origin (the **type**). `K₀` is **not** the monic gain of Day 17: for `10(s + 2)/(s(s + 5))` the monic gain is 10, but `K₀ = 10 · 2/5 = 4` (which is the velocity constant `K_v`).

| Factor | Asymptotic magnitude | Phase |
|---|---|---|
| constant `K₀` | flat at `20 log₁₀ K₀` dB | 0° (`−180°` if `K₀ < 0`) |
| `1/s^p` | `−20p` dB/decade, through 0 dB at `ω = 1` | `−90p°` |
| `s^p` | `+20p` dB/decade, through 0 dB at `ω = 1` | `+90p°` |
| zero `1 + s/ω_c` | 0 up to `ω_c`, then `+20` dB/decade | 0° → `+45°` at `ω_c` → `+90°` |
| pole `1/(1 + s/ω_c)` | 0 up to `ω_c`, then `−20` dB/decade | 0° → `−45°` at `ω_c` → `−90°` |
| complex pair `1/(1 + 2ζs/ω_n + s²/ω_n²)` | 0 up to `ω_n`, then `−40` dB/decade | 0° → **`−90°` at `ω_n` for every `ζ`** → `−180°` |
| delay `e^{−sτ}` | 0 dB at every `ω` | `−ωτ` rad, without bound |

![The seven building blocks of a Bode plot: magnitude in colour, phase dashed](figures/d18_bode_factors.png)

### 2.3 The first-order factor: how good are the straight lines?

For `1/(1 + s/ω_c)` the exact magnitude is `1/√(1 + (ω/ω_c)²)` and the phase is `−atan(ω/ω_c)`. The asymptotes meet at the **corner** `ω_c`; the exact curve lies **below** them, by the most at the corner:

| `ω/ω_c` | 0.1 | 0.5 | 1 | 2 | 10 |
|---|---|---|---|---|---|
| asymptote minus exact (dB) | 0.04 | 0.97 | **3.01** | 0.97 | 0.04 |
| exact phase | −5.71° | −26.57° | **−45°** | −63.43° | −84.29° |

The standard **straight-line phase**: 0° up to `0.1 ω_c`, a line through `−45°` at `ω_c`, `−90°` from `10 ω_c`; its largest error is `5.71°` (at `0.1 ω_c` and `10 ω_c`). The exact phase passes `ω_c` with a slope of `−65.96°` per decade, against `−45°` per decade for the line. At the corner the magnitude is `1/√2`, `−3.01 dB`, so **the corner is also the 3 dB bandwidth**: `1/(1 + sT)` has bandwidth `1/T` (and a 10 – 90 % step rise time of `2.197 T = 2.197/bandwidth`: the wider the band, the faster the system).

A zero `1 + s/ω_c` is the exact mirror image: the same numbers with the opposite sign in both the dB and the degrees.

![A first-order factor (top) and a second-order factor for several damping ratios (bottom): exact curves and asymptotes](figures/d18_first_second_order.png)

---

## 3. The second-order factor and the resonant peak

### 3.1 Magnitude and phase

With `u = ω/ω_n`, `G = 1/(1 − u² + 2jζu)` and

`|G| = 1/√((1 − u²)² + (2ζu)²)`,   `∠G = −atan(2ζu/(1 − u²))`.

- **At `ω = ω_n`:** `|G| = 1/(2ζ)` and `∠G = −90°` for **every** `ζ`. The asymptote (0 dB) is therefore off by `−20 log₁₀(2ζ)` dB there: `+7.96 dB` for `ζ = 0.2`, `0 dB` for `ζ = 0.5`, `−3.01 dB` for `ζ = 0.707`. (Handbook p. 4.54: the threshold `ζ = 0.5` is where the value at `ω_n` equals 1, correct; the threshold `1/√2` is where the **peak** disappears.)
- **The phase** changes fastest for small `ζ`: its slope at `ω_n` is `−131.93/ζ` degrees per decade, so the lightly damped factor jumps through `−90°` almost at once.

### 3.2 The resonant peak

For `ζ < 1/√2` the magnitude has a maximum,

`ω_r = ω_n √(1 − 2ζ²)`,   `M_r = 1/(2ζ √(1 − ζ²))`,

and for `ζ ≥ 1/√2` there is **no peak** (`|G|` falls from 1 at `ω = 0`, `M_r = 1`). The handbook (p. 4.47) prints "for `ξ ≥ 1/2`, `ω_r` does not exist"; the threshold is `1/√2`, as the line above it says (checked on a zoomed crop; a `ζ = 0.5` system has `M_r = 1.155` at `0.707 ω_n`). **Three different frequencies** belong to one second-order system, in this order:

`ω_r < ω_d < ω_n`,   i.e.   `ω_n √(1 − 2ζ²) < ω_n √(1 − ζ²) < ω_n`

(the peak of the magnitude, the ringing of the step response, the undamped natural frequency and the `−90°` point).

### 3.3 Bandwidth

The (3 dB) bandwidth of `T = ω_n²/(s² + 2ζω_n s + ω_n²)` is the frequency where `|T|` has fallen to `1/√2` of `|T(0)| = 1`:

`ω_b = ω_n √( 1 − 2ζ² + √(4ζ⁴ − 4ζ² + 2) )`.

It equals `ω_n` at `ζ = 1/√2`, tends to `1.5538 ω_n` as `ζ → 0` and is `0.6436 ω_n` at `ζ = 1`. (The handbook, p. 4.47, writes the 3 dB level as "`ω_c = |T(j0)|/√2 rad/s`": the right-hand side is a **magnitude**, not a frequency.)

### 3.4 One number, many specifications

For the standard loop `G = ω_n²/(s(s + 2ζω_n))` with unity feedback (closed loop `T` above):

| `ζ` | `ω_r/ω_n` | `M_r` | `M_r` (dB) | `ω_b/ω_n` | overshoot | PM (loop) | `100ζ` | `ω_gc/ω_n` |
|---|---|---|---|---|---|---|---|---|
| 0.1 | 0.9899 | 5.025 | 14.02 | 1.5428 | 72.92 % | 11.42° | 10.0 | 0.9901 |
| 0.2 | 0.9592 | 2.552 | 8.14 | 1.5096 | 52.66 % | 22.60° | 20.0 | 0.9608 |
| 0.3 | 0.9055 | 1.747 | 4.85 | 1.4537 | 37.23 % | 33.27° | 30.0 | 0.9144 |
| 0.4 | 0.8246 | 1.364 | 2.70 | 1.3745 | 25.38 % | 43.12° | 40.0 | 0.8544 |
| 0.5 | 0.7071 | 1.155 | 1.25 | 1.2720 | 16.30 % | 51.83° | 50.0 | 0.7862 |
| 0.6 | 0.5292 | 1.042 | 0.35 | 1.1482 | 9.48 % | 59.19° | 60.0 | 0.7157 |
| 0.7071 | no peak | 1 | 0 | 1.0000 | 4.32 % | 65.53° | 70.7 | 0.6436 |
| 0.8 | no peak | 1 | 0 | 0.8709 | 1.52 % | 69.86° | 80.0 | 0.5868 |

Every entry was measured, not looked up: the overshoot on a simulated step, the PM and `ω_gc` on the open loop, `M_r` and `ω_r` by scanning the exact magnitude. Three consequences:

- **`PM ≈ 100 ζ`** (degrees) is within `3.3°` up to `ζ = 0.6` and `4.84°` off at `ζ = 0.7` (`5.18°` at `0.707`): use it for quick estimates only below `ζ ≈ 0.6`.
- **PM = 45°** corresponds to `ζ = 0.4204` (overshoot `23.32 %`, `ω_gc = 2^{−1/4} ω_n`); **PM = 60°** to `ζ = √6/4 = 0.6124` (overshoot `8.77 %`).
- At the gain crossover the closed-loop magnitude is **exactly** `|T(jω_gc)| = 1/(2 sin(PM/2))` (verified): `1` for PM = 60° but `1.93` for PM = 30°, which is why a small phase margin means a large closed-loop peak. The bandwidth is between `1.3` and `1.7` times `ω_gc` for this loop.

![Mr and the overshoot against zeta, and the phase margin against zeta with the rule of thumb](figures/d18_second_order_specs.png)

### Ex 2 — `T(s) = 100/(s² + 4s + 100)`

`ω_n = 10`, `2ζω_n = 4`, so **`ζ = 0.2`**. Then `ω_r = 10√(1 − 0.08) = 9.592`, **`M_r = 1/(0.4 √0.96) = 2.5516` = 8.136 dB**, `|T(jω_n)| = 1/(2ζ) = 2.5` (7.96 dB, just below the peak), the bandwidth `ω_b = 1.5096 ω_n = 15.10` rad/s and the step overshoot `exp(−πζ/√(1 − ζ²)) = 52.66 %`. All confirmed on the exact curve and on a simulation.

---

## 4. Constructing a Bode plot

### 4.1 The procedure

1. **Bode form** (§2.2): get `K₀`, the type `p`, and every corner frequency `1/T` with its kind (zero, pole, complex pair).
2. **Initial line.** For `ω` below the first corner the magnitude is `20 log K₀ − 20p log ω`: a line of slope `−20p` dB/decade. It passes `20 log K₀` dB at `ω = 1`, and reaches 0 dB at `ω = K₀^{1/p}`.
3. **Corners in increasing order.** At each corner the slope changes by `+20` (zero), `−20` (pole), `±40` (double zero, pole pair) dB/decade.
4. **Phase.** Start at `−90p°`; each pole adds `−90°` (mostly around its corner), each zero `+90°`; end at `−90°(n − m)` with `n` poles and `m` zeros.
5. **Exact values** where needed (the gain crossover, the margins): the asymptotes are only a guide (§2.3).

### 4.2 The initial line is the error constant

From Day 16: the initial line of a **type-0** loop is flat at `20 log K_p`. For **type 1** the extended `−20` dB/decade line reaches 0 dB at `ω = K_v`. For **type 2** the extended `−40` dB/decade line reaches 0 dB at `ω = √K_a`. (The handbook's statements are right; I checked `K_v`, and the `√K_a` rule, on random loops.)

### Ex 3 — `G(s) = 100(s + 1)/(s²(s + 10))`

Bode form: `G = 10 (1 + s)/(s² (1 + s/10))`: `K₀ = 10`, type 2, a zero at 1, a pole at 10.

- **Initial line:** `20 log 10 = 20 dB` at `ω = 1`, slope `−40`: it crosses 0 dB at `ω = √K₀ = 3.16` (`= √K_a`).
- **Corner 1 (zero):** the slope turns from `−40` to `−20`. **Corner 10 (pole):** from `−20` back to `−40`.
- **The asymptotic 0 dB crossing:** at `ω = 1` the level is 20 dB, the next decade falls 20 dB, so the asymptotes cross 0 dB **exactly at the pole corner `ω = 10`**. The exact gain crossover is lower: **`ω_gc = 7.907` rad/s** (near a corner, the exact curve lies below the asymptote).
- **Phase:** `−180°` at low `ω`, rising as the zero acts (`atan ω`) and falling again as the pole acts: `∠G = −180° + atan ω − atan(ω/10)`. The largest value is the **lead of a zero and a pole a decade apart**: `asin(9/11) = 54.90°` at the geometric mean `√10 = 3.16`, so the phase peaks at `−125.10°` and stays between `−180°` and `−125.1°`.
- **Margins:** `PM = 180° + ∠G(j7.907) = 44.46°`; the phase **never reaches** `−180°`, so there is no phase crossover and **GM = ∞**. Consistently, the Routh test on `s³ + 10s² + 100K s + 100K` gives `10 · 100K − 100K = 900K > 0`: the loop is stable for **every** `K > 0`.

One more fact from this example: corners exactly a decade apart are *not* far enough apart for the straight lines to be exact: the true slope at the geometric mean of the corners (`√10`) is `−23.64` dB/decade, not `−20`.

![Example 3: the exact and the asymptotic magnitude, the phase with its maximum, and the phase margin at the gain crossover](figures/d18_ex3_bode.png)

### 4.3 Reading a transfer function from a Bode plot

Run the construction backwards. Read the **slope of the initial line** (`−20p` gives the type `p`), then **each corner**: a change of `+20` dB/decade is a zero, `−20` a pole, `±40` a double one or a pair. Count the total and you have the numbers of poles and zeros, as in **2019 Q6** and **2023 Q57** (§10). To get `K₀`, use a point on the initial line. **For a minimum-phase system this determines `G(s)` completely** (magnitude fixes phase: §5). The slope at **high** frequency is `−20(n − m)` dB/decade, so it gives the **relative degree** `n − m` directly (verified, slope and phase, on 200 random minimum-phase loops).

## 5. Minimum phase, non-minimum phase, the all-pass and the delay

A transfer function is **minimum phase** when it has no pole and no zero in the open right half-plane (poles and zeros at the origin or on the `jω` axis are allowed: handbook p. 4.65). A zero in the right half-plane makes it **non-minimum phase, Type A** in the handbook's naming (all poles in the left half-plane, some zeros in the right); a pole in the right half-plane makes the **open loop unstable, Type B** (all zeros on the left, some poles on the right).

Everything follows from one identity. Reflect a zero across the axis, `1 + s/a → 1 − s/a`: the magnitude `|1 ± jω/a|` does not change at all, but the phase changes from `+atan(ω/a)` to `−atan(ω/a)`. So the **magnitude plot is identical** and the **phase lag is larger by `2 atan(ω/a)`**.

| at ω = 5 | `(1 + s)/(1 + 0.1 s)` (minimum phase) | `(1 − s)/(1 + 0.1 s)` (RHP zero) |
|---|---|---|
| magnitude | 4.5607 = 13.18 dB | 4.5607 = 13.18 dB |
| phase | +52.13° | −105.26° |

The two phases differ by `2 atan 5 = 157.38°` (verified at a grid of frequencies: the difference is `2 atan ω` to nine digits).

What this means:

1. **For a minimum-phase system the magnitude plot fixes the phase plot, and so fixes `G(s)`** (Bode's gain–phase relation: roughly, the phase is `90°` times the local slope in units of 20 dB/decade). For a non-minimum-phase system it does not: `(1 + s)/(1 + 10s)` and `(1 − s)/(1 + 10s)` have the same magnitude at every frequency (verified), so a magnitude plot alone cannot tell them apart.
2. Among all systems with a given magnitude plot, the minimum-phase one has the **least phase lag** (that is the name). A non-minimum-phase loop has **less phase margin than its magnitude plot suggests**.
3. In the time domain a right-half-plane zero makes the step response **start in the wrong direction**: the step response of `(1 − s)/(1 + s)²` first dips to `−0.213` (at `t = 0.5 s`) before it settles at 1.
4. **The all-pass** `(1 − s)/(1 + s)` has `|G| = 1` (0 dB at every frequency) and phase `−2 atan ω`: `0°`, then `−90°` at `ω = 1`, then `−180°` for large `ω`. It changes only the phase.
5. **The pure delay** `e^{−sT}` has `|G| = 1` and phase `−ωT` rad `= −57.30° · ωT`, **without bound**: at `ω = 10`, `T = 0.3 s` it is `−171.9°`. It is not a rational function, so Bode and Nyquist treat it exactly, while the root locus and the Routh array can only use a Padé approximation.

The handbook defines the three classes on p. 4.65, and its two Bode summary tables (pp. 4.50 – 4.51) give the initial slope, the 0 dB intercept and the phase of `K s^p`; I checked the tables against computed curves and found them correct.

![The same magnitude with a different phase: a minimum-phase and a right-half-plane-zero factor, the all-pass and the delay](figures/d18_nonminimum_phase.png)

---

## 6. The polar plot

The **polar plot** is the curve `G(jω)` in the complex plane as `ω` runs from 0 to ∞, with `ω` as a parameter along the curve. For a loop in Bode form with `p` poles at the origin, `n` poles and `m` zeros in all:

| | at `ω → 0` | at `ω → ∞` |
|---|---|---|
| **magnitude** | `K₀` if `p = 0`; infinite if `p ≥ 1` | 0 if `n > m` (a finite real value if `n = m`) |
| **angle** (minimum phase, `K₀ > 0`) | `−90° · p` | `−90° · (n − m)` |

Verified on 300 random minimum-phase loops: the polar plot starts at the angle `−90°p` and ends at `−90°(n − m)` (mod 360°). For example `6/((1 + s)(1 + s/2))` is at `6` on the positive real axis at `ω = 10⁻⁸` and ends at `−180°`; `1/(s²(s + 1))` is at `−180°` for small `ω` and at `−270°` for large `ω` (the curve comes in to the origin along the positive imaginary axis).

**The vertical asymptote of a type-1 loop.** For `G = K₀ ∏(1 + sT_z)/(s ∏(1 + sT_p))`, expand for small `ω`: `G(jω) ≈ −jK₀/ω − K₀ (ΣT_p − ΣT_z)`. So the curve goes to `−j∞` along the vertical line

`Re G = −K₀ (ΣT_p − ΣT_z)`

(verified on 100 random type-1 loops to `10⁻¹⁴`). Type 0 has no asymptote (it starts at the finite point `K₀`); a type-2 loop starts at infinity at `−180°` with no finite asymptote at all, because both the real and the imaginary part are unbounded.

**Where the curve crosses the axes.** The crossing of the **negative real axis** is the phase crossover (`Im G = 0`); the crossing of the **unit circle** is the gain crossover (`|G| = 1`). These two points give the margins (§8).

### Ex 4 — the polar plot of `G(s) = K/(s(s + 1)(s + 2))`

Bode form `G = (K/2)/(s(1 + s)(1 + s/2))`, so `K₀ = K/2`, `p = 1`, `n − m = 3`.

- **Start:** `−90°` at infinity, with the vertical asymptote `Re G = −(K/2)(1 + 0.5) = −0.75 K` (`−1.5` for `K = 2`).
- **End:** the origin, at `−270°` (along the positive imaginary axis, from above).
- **Crossing of the negative real axis:** `Im G(jω) = 0` at `ω = √2`, and there `|G| = K/(√2 · √3 · √6) = K/6`, so the curve crosses at **`−K/6`** (verified for `K = 1, 2, 5`: `−0.1667`, `−0.3333`, `−0.8333`, with `Im = 10⁻¹⁷`). The crossing frequency does not depend on `K`.

For `K = 2` the curve crosses at `−0.333`, to the right of `−1`. For `K = 6` it would pass through `−1`.

![The polar plots of four loop types, showing their starting and ending angles](figures/d18_polar_types.png)

![The polar plot of K/(s(s+1)(s+2)) for K = 2: the vertical asymptote and the crossing of the negative real axis](figures/d18_polar_example.png)

---

## 7. The Nyquist criterion

### 7.1 The principle of the argument

Let `F(s)` be a ratio of polynomials and `Γ` a closed contour in the `s`-plane, traversed **clockwise**, that passes through no pole or zero of `F`. If `Γ` encloses `Z` zeros and `P` poles of `F`, then as `s` goes once round `Γ`, the point `F(s)` goes round the origin

**`N_cw = Z − P`** times clockwise (a negative value means counter-clockwise).

Each enclosed zero adds `−2π` to the angle of `F(s)`, each enclosed pole `+2π`, and zeros and poles outside `Γ` add nothing. The verifier draws 600 random circles (296 counter-clockwise, 304 clockwise) and checks that the image of `F = ∏(s − z)/∏(s − p)` winds `Z − P` times about the origin, in the direction of the contour, every time. (The handbook's version, pp. 4.55 – 4.56, says "`N = P_c − Z_c` times, in the direction opposite to the contour"; it is the same statement with `N` counted counter-clockwise. It prints `(P_c − P_z)` for `(P_c − Z_c)` on pp. 4.56 and 4.57.)

![The principle of the argument: a contour enclosing two zeros and one pole maps to a curve that winds once clockwise about the origin](figures/d18_argument_principle.png)

### 7.2 Apply it to `F = 1 + G(s)H(s)`

- The **zeros** of `F` are the **closed-loop poles** (`1 + GH = 0`).
- The **poles** of `F` are the **open-loop poles** (the poles of `GH`).
- Take for `Γ` the **Nyquist contour**: the whole imaginary axis, closed by a semicircle of infinite radius in the right half-plane, so that it encloses the entire right half-plane. Then `Z` is the number of closed-loop poles in the right half-plane and `P` the number of open-loop poles there.
- `F` encircles the origin exactly when `GH` encircles `−1`.

So **`Z = P + N_cw`**, where `N_cw` is the number of **clockwise** encirclements of **`−1`** by the Nyquist plot of `G(s)H(s)`.

> **The Nyquist criterion.** The closed loop is stable ⇔ `Z = 0` ⇔ `N_cw = −P` ⇔ **the number of counter-clockwise encirclements of `−1` equals the number of open-loop poles in the right half-plane.** For an open-loop stable system (`P = 0`): no encirclement of `−1`.

If the loop has a gain `K` in front, draw the plot of `G(jω)` once and count the encirclements of **`−1/K`** instead of moving the plot (handbook p. 4.62, Case 5, "`−A/B`"). Everything below uses **one convention**: clockwise, `Z = P + N_cw`.

### 7.3 The contour, piece by piece

| Piece of the contour | What `G(s)` does |
|---|---|
| the positive imaginary axis, `ω = 0⁺ → +∞` | the **polar plot** you already know |
| the infinite semicircle | for a **strictly proper** `G` it maps to **the origin** (verified: `\|G\| < 10⁻¹¹` at `\|s\| = 10⁶`) |
| the negative imaginary axis, `ω = −∞ → 0⁻` | the **mirror image** of the polar plot in the real axis, because `G(−jω) = conj(G(jω))`; it is run **the other way**: from the origin outwards |
| a pole of `G` **on the axis** (at the origin or at `±jω₀`) | a small **indentation into the right half-plane**, `s = εe^{jθ}`, `θ` from `−90°` to `+90°`, so that the pole is **left outside** the contour and is **not** counted in `P` |

The **indentation** maps to a **very large arc**: near a pole of order `p` at the origin `G ≈ K₀/s^p = (K₀/ε^p) e^{−jpθ}`, whose angle goes from `+90°p` down to `−90°p`: the image turns **`180°p` clockwise** at radius `K₀/ε^p → ∞`. Verified for `p = 1, 2, 3` (turns of `−180.01°`, `−360.01°`, `−540.01°` at `ε = 10⁻⁴`, with the radius `1/ε^p` to four digits). The big arc closes the curve: from the end of the mirror branch (angle `+90°p`) round to the start of the polar plot (angle `−90°p`).

The handbook's contour description (p. 4.59) prints the range of contour [II] as "`−π/2 < θ < −π/2`"; the upper limit must be `+π/2`. Its Case 3 on p. 4.61, "`N.S.C. for 1 − GH`", lists the closed-loop system as `G/(1 + GH)` in the first bullet, where `G/(1 − GH)` is meant (the second bullet has it right). Both checked on zoomed crops of the page.

![The Nyquist contour with its indentation and the image of each piece for K/(s(s+1)(s+2)), K = 2](figures/d18_nyquist_contour.png)

### 7.4 A shortcut for counting, for loops of type 0 and type 1

When the closing arc stays on the right (type 0, or type 1 with `K₀ K > 0`), the mirror image is a copy of the polar plot, so

**`N_cw = 2 × (upward crossings of the real axis to the left of −1 by the branch ω > 0, minus the downward crossings)`.**

(At the left of `−1`, a clockwise loop about `−1` moves **up**.) Verified against the full winding count on **2,353 random type-0 and type-1 loops** (gain `0.05 … 300`, no poles on the axis): no mismatch, 226 of the loops with a nonzero count; `N_cw` took the values `−2, 0, +2` only, so the rule has not been tested beyond two encirclements. Higher types have a closing arc of `360°` or more, which can itself cross the real axis; count those loops with a drawing of the whole contour.

### Ex 5 — `G(s) = K/(s(s + 1)(s + 2))`, `K = 2` and `K = 10`

`P = 0` (poles `0, −1, −2`: none in the open right half-plane). The plot is the one of Ex 4: the crossing of the negative real axis is at `−K/6`.

- **`K = 2`:** the crossing `−0.333` is **to the right of −1**. `N_cw = 0`, so `Z = 0 + 0 = 0`: **stable**. (Roots of `s³ + 3s² + 2s + 2`: `−2.521` and `−0.239 ± 0.858j`.)
- **`K = 10`:** the crossing `−1.667` is **to the left of −1**, and it is crossed upward, by the polar branch and by its mirror image: `N_cw = 2`, so `Z = 0 + 2 = 2`: **two unstable poles**. (Roots: `−3.309`, `0.154 ± 1.732j`.)
- **`K = 6`:** the crossing is exactly `−1`; the closed loop has the roots `±j√2` and `−3`: **marginal**. Routh on `s³ + 3s² + 2s + K` gives `3 · 2 − K = 0`, `K_c = 6`, and the auxiliary equation `3s² + 6 = 0` gives `ω = √2`: the same number as the crossing frequency.

Nyquist counts at `K = 5, 5.9` give `Z = 0` and at `K = 6.1, 7, 20` give `Z = 2`, as the root finder says.

### Ex 6 — an open-loop unstable loop, `G(s) = K/((s − 1)(s + 2))`

`P = 1` (pole at `+1`). `G(0) = −K/2`, the phase is `−180° + atan ω − atan(ω/2)` (slightly above `−180°` and back to `−180°` at infinity), so the polar plot starts on the negative real axis at `−K/2` and returns to the origin from below. With its mirror image it is a lens on the negative real axis, traversed **counter-clockwise**.

- If `K/2 > 1` (**`K > 2`**): the point `−1` is **inside** the lens: `N_cw = −1`, so `Z = 1 + (−1) = 0`: **stable**. (`K = 3`: `P = 1`, `N_cw = −1`, `Z = 0`; the closed loop is `s² + s + 1`, with roots `−0.5 ± 0.866j`.)
- If `K < 2`: `−1` is outside: `N_cw = 0`, `Z = 1`: **unstable** (`K = 1` and `K = 1.9` both give `Z = 1`, `K = 2.1` gives `Z = 0`). Routh confirms: `s² + s + (K − 2)`.

**Lesson.** Feedback can stabilise an unstable plant, but **only if the gain is large enough**. The gain margin here is measured at `ω = 0` (`|G(0)| = K/2`): `GM = 2/K`, which is **below 1 (negative in dB) although the loop is stable**. At `K = 3` the gain margin is `−3.52 dB` and the phase margin is `+17.94°` (gain crossover `0.924 rad/s`). The handbook's margin table for Type B is discussed in §8.3.

![The Nyquist plots of the worked examples: K/(s(s+1)(s+2)) for K = 2 and K = 10, K/((s-1)(s+2)) for K = 3, and the conditionally stable K(s+1)^2/s^3](figures/d18_nyquist_examples.png)

### 7.5 Poles on the imaginary axis, and the value of the gain

A pair of open-loop poles on the axis, as in `K/((s² + 1)(s + 1))`, is also indented round; they are not counted in `P`. Here `P = 0` and `N_cw = 2`, so `Z = 2` for **every** `K > 0` (verified at `K = 0.5, 1, 5, 50`), and Routh agrees: `s³ + s² + s + 1 + K` has first-column entries `1, 1, −K, 1 + K`, so two sign changes for all `K > 0`. With **negative** gain (`K = −0.5`, the critical point is then at `+2` on the plot of the positive-gain loop) the closed loop is stable (`Z = 0`). The closing arcs are crucial: forgetting them changes the count.

---

## 8. Gain margin and phase margin

### 8.1 Definitions

- **Gain crossover** `ω_gc`: `|G(jω_gc)| = 1` (0 dB); the plot crosses the **unit circle**.
- **Phase crossover** `ω_pc`: `∠G(jω_pc) = −180°`; the plot crosses the **negative real axis**.
- **Phase margin** `PM = 180° + ∠G(jω_gc)`: the extra phase lag, at the gain crossover, that brings the plot to `−1`.
- **Gain margin** `GM = 1/|G(jω_pc)|`, in dB `GM_dB = −20 log₁₀ |G(jω_pc)|`: the factor by which the gain can be multiplied before the plot reaches `−1`. If the loop is stable and the gain is `K`, the marginal gain is **`K_c = K · GM`** (verified: `K·GM = 6` for every `K` in Ex 8).

If no valid phase crossover exists, the gain margin is `+∞ dB` (as in Ex 3) or, for some unstable loops, negative (Ex 6 at `ω = 0`). The handbook's remark that "G.M cannot be 0 or ∞ in ratio" (p. 4.66) is right only **when** a valid `ω_pc` exists; its next note says `GM = ±∞ dB` when there is none.

**Compute the phase as the sum of the factor angles, not from the principal value.** A calculator returns an angle between `−180°` and `+180°`; a loop whose true phase has gone through `−360°` then seems to have a different phase margin. The verifier's margin function uses the principal value and is right only when the total lag stays above `−360°`; a loop with a large delay (§9) or with many poles is where this matters.

### 8.2 The sign rule, and when it fails

> **For an open-loop stable, minimum-phase loop of type 0 or 1 with one gain crossover and one phase crossover: stable ⇔ `PM > 0` and `GM > 1` (`GM_dB > 0`); and the same as `ω_pc > ω_gc`.**

Verified on **4,729 random loops** of this kind: no exception. The same rule fails in **128 of 271** loops that have **several** crossovers, so it is **not a general test**. It also fails for a conditionally stable loop (Ex 7), for type `≥ 2` loops with conditional stability, and for open-loop unstable loops (Ex 6). **Use the Nyquist count whenever a loop does not fit the conditions.**

The idea of the handbook's Routh shortcut for the gain margin (p. 4.67: insert `K`, find the `K` that makes the Routh array marginal, and `GM = K_c/K`) gives the same number as the crossover computation on the worked loops, Ex 8 and 2023 Q25 (§10). I did not test the table of "valid / invalid odd row and last row" cases printed with it.

### 8.3 The handbook's sign table (p. 4.66) and its Type B row

The table lists, for minimum-phase loops and for the non-minimum-phase Types A and B, the signs of `GM_dB` and `PM` for a stable and for an unstable closed loop. I tested it on examples:

- **Minimum phase:** stable ⇔ both positive, as printed (Ex 8).
- **Type A**, `K(1 − s)/(s + 1)²` (stable for `K < 2`): `K = 1.5` and `1.9` are stable with `PM = 35.43°` and `5.27°` and `GM = 2.50` and `0.45 dB`; `K = 2.5` and `3` are unstable with `PM = −19.27°` and `−31.59°` and `GM = −1.94` and `−3.52 dB`. **The row holds on this example.**
- **Type B**: the table says a **stable** loop has **negative** GM and **negative** PM. For `K/(s − 1)` at `K = 2` and for `K/((s − 1)(s + 2))` at `K = 2.1 … 50`, the loop is stable, the gain margin is negative in dB (`−0.42 … −27.96 dB`) as printed, but the **phase margin is positive** (`+60°`, and `+7.8° … +19.3°`). **I could not reproduce the printed PM sign** for a stable Type B loop; I do not know which loops it is meant for. Do not use the sign table for Types A and B: count the encirclements.

### Ex 7 — a conditionally stable loop: `G(s) = K(s + 1)²/s³`

A triple pole at the origin (type 3, so the closing arc turns `540°`), `P = 0`. Routh on `s³ + K s² + 2K s + K`: `K · 2K − 1 · K = K(2K − 1) > 0`, so the loop is **stable only for `K > 0.5`**: the plot crosses the negative real axis at `ω = 1`, at `G(j) = −2K` (verified). The margins:

| `K` | crossing | `GM` (dB) | PM | closed loop |
|---|---|---|---|---|
| 0.3 | −0.6 | **+4.437** | −13.68° | **unstable** (`Z = 2`) |
| 0.6 | −1.2 | −1.584 | +5.34° | stable |
| 1 | −2 | −6.021 | +21.39° | stable |
| 10 | −20 | −26.02 | +78.69° | stable |

**Lowering the gain of a stable loop makes it unstable**: this is **conditional stability**. The gain margin alone misleads at `K = 0.3` (`+4.44 dB`, yet unstable), and the sign rule of §8.2 wrongly calls the stable loops `K = 0.6, 1, 10` unstable, because their gain margins are negative in dB. Only the encirclement count is right in all four cases.

### Ex 8 — the margins of `G(s) = K/(s(s + 1)(s + 2))`

`K_c = 6`, `ω_pc = √2` for every `K`; `ω_gc` and the phase margin change with `K`:

| `K` | `ω_gc` | PM | `ω_pc` | `GM = 6/K` | `GM` (dB) | closed loop |
|---|---|---|---|---|---|---|
| 1 | 0.4457 | 53.41° | 1.4142 | 6.00 | 15.56 | stable |
| 2 | 0.7494 | 32.61° | 1.4142 | 3.00 | 9.54 | stable |
| 4 | 1.1432 | 11.42° | 1.4142 | 1.50 | 3.52 | stable |
| 6 | 1.4142 | 0 | 1.4142 | 1.00 | 0 | marginal (`±j√2`) |
| 10 | 1.8022 | −13.00° | 1.4142 | 0.60 | −4.44 | **2 unstable poles** |

The handbook's last table (p. 4.67) prints `ω_pc > ω_gc` in all three rows. For stable, marginal and unstable loops it must read **`>`, `=`, `<`**, which is what the table above shows for `K = 1, 6, 10`: `1.4142 > 0.4457`, `= 1.4142`, `< 1.8022`.

The picture below is the same loop, drawn two ways for `K = 2`: the Bode plot (`ω_gc = 0.749` and the phase margin at the top; the `−180°` line and the phase crossover `ω_pc = √2` with the gain margin `9.54 dB` below) and the Nyquist plot (the unit circle and the negative real axis).

![The margins of K/(s(s+1)(s+2)) at K = 2, read on the Bode plot and on the Nyquist plot](figures/d18_margins.png)

![The gain crossover, the phase margin and the gain margin of K/(s(s+1)(s+2)) against K](figures/d18_margin_vs_K.png)

---

## 9. The delay margin

A **pure delay** `e^{−sT}` multiplies `G` by a factor of magnitude 1 and phase `−ωT`. So the **gain crossover does not move** and the phase margin drops by exactly `ω_gc T` (in radians):

`PM(T) = PM₀ − ω_gc · T`   (verified as an identity).

The loop reaches marginal stability when `PM(T) = 0`, so the **delay margin** is

`T_max = PM₀(rad)/ω_gc = (PM₀ · π/180)/ω_gc`.

### Ex 9 — `G(s) = 1/(s(s + 1))` with a delay

`ω_gc = 0.7862` rad/s and `PM₀ = 51.83°`. So **`T_max = 0.9046 rad / 0.7862 = 1.1506 s`**, and each second of delay costs `0.7862 × 57.30° = 45.0°` (a delay of `0.1 s` costs `4.50°`). Checked three independent ways:

1. the root of `s(s + 1) + e^{−sT} = 0` on the imaginary axis (a root finder gives `T = 1.1506` at `ω = 0.7862`);
2. the **Nyquist count**: `Z = 0` at `T = 1.10` and `1.15`, `Z = 2` at `T = 1.16` and `1.20`;
3. a **Padé** model of the delay (a rational approximation), whose Routh test gives the same limit to within the approximation error.

**Warning.** A loop with a delay has an unbounded phase, so for large `T` the phase passes `−180°` **several times**, there are several phase crossovers, and the simple sign rule of §8.2 stops being a general test. The computation above is for the first crossing.

![A delay does not change the gain plot and takes away phase at the rate omega times T: the phase margin of 1/(s(s+1)) against the delay](figures/d18_delay.png)

---
## 10. Past-year questions (all solved; one key follows only from a stated reading)

Papers and keys: `02_Previous_Year_Papers/<year>/`. **Try each question from the paper first.** Seven of the nine questions are built on a **figure** (a Bode plot, a pole-zero map or a Nyquist plot). Every figure was read from the page image (the 2020 paper is a scanned image throughout), and **the figures below are mine, redrawn from those readings**, not copies. The keys of 2020, 2022, 2023, 2024 and 2025 have a text layer and are compared with the verifier; the **2019 and 2021 answer keys are scanned images, which I read by eye** (2019 Q6: B, 2021 Q14: D). One more question in this area, 2023 Q22 (the oscillation of a cascade of common-source amplifiers in a feedback loop), has the official key `MTA` (marks to all) and is not used here.

| # | Question | Marks | Official answer | Concept it tests |
|---|---|---|---|---|
| 1 | 2019 Q6 (MCQ) | 1 | **B** | Read the numbers of poles and zeros from the **changes of slope** of an asymptotic Bode plot |
| 2 | 2020 Q11 (MCQ) | 1 | **B** | Principle of the argument: the image of a clockwise contour winds `Z − P` times about the **origin** |
| 3 | 2021 Q14 (MCQ) | 1 | **D** | A complete Nyquist plot, one right-half-plane zero: `P` from the origin count, `Z = P + N` from the `−1` count |
| 4 | 2022 Q21 (MCQ) | 1 | **C** | Gain `K = 2` moves the critical point to `−1/K = −0.5`; count the encirclements |
| 5 | 2022 Q42 (MCQ) | 2 | **A** | A Bode plot of an op-amp low-pass gives the gain (12 dB) and the corner (10³ rad/s): `R` and `C` |
| 6 | 2023 Q25 (MCQ) | 1 | **A** | Phase crossover frequency of `k/(s(1 + sT₁)(1 + sT₂))` |
| 7 | 2023 Q57 (NAT) | 2 | **4** | Exponents `a`, `b`, `c` of `k(s + z)^a/(s^b (s + p)^c)` from slopes `−20, 0, −40` dB/decade |
| 8 | 2024 Q12 (MCQ) | 1 | **A** | `40 dB/decade = 12 dB/octave` |
| 9 | 2025 Q16 (MCQ) | 1 | **D** | Which labelled points of a Nyquist plot are the gain and the phase crossover |

Total: **11 marks**. Five questions are **counting questions on a figure** (1, 2, 3, 4, 7), three are **reading a crossover or a unit** (6, 8, 9), and one (5) is circuit analysis that ends in a Bode plot.

### 2019 Q6 (MCQ, 1 mark): how many poles and zeros?
`02_Previous_Year_Papers/2019/GATE2019_EC_QuestionPaper.pdf`, PDF page 8. For an LTI system, the Bode plot for its gain is as illustrated in the figure shown. The number of system poles `N_p` and the number of system zeros `N_z` in the frequency range `1 Hz ≤ f ≤ 10⁷ Hz` is (A) `N_p = 5, N_z = 2`, (B) `N_p = 6, N_z = 3`, (C) `N_p = 7, N_z = 4`, (D) `N_p = 4, N_z = 2`. **The figure** (read from the page): the gain is flat at 100 dB up to `10¹ Hz`, then falls at `−20` dB/decade, at `−60` dB/decade from `10²`, at `−40` dB/decade from `10³`, is flat (0 dB/decade) from `10⁴` to `10⁵`, falls at `−40` dB/decade from `10⁵`, and at `−60` dB/decade from `10⁶` to `10⁷ Hz`.

**Solution.** A corner is a pole or a zero, and **the size of the change of slope** tells how many: `−20` is one pole, `−40` two poles, `+20` one zero, `+40` two zeros.

| Corner (Hz) | slope before → after | change | counts as |
|---|---|---|---|
| `10¹` | 0 → −20 | −20 | 1 pole |
| `10²` | −20 → −60 | −40 | 2 poles |
| `10³` | −60 → −40 | +20 | 1 zero |
| `10⁴` | −40 → 0 | +40 | 2 zeros |
| `10⁵` | 0 → −40 | −40 | 2 poles |
| `10⁶` | −40 → −60 | −20 | 1 pole |

Poles `1 + 2 + 2 + 1 = 6`, zeros `1 + 2 = 3`: **(B), the official key**. Check: the final slope `−60` dB/decade must equal `−20(n − m) = −20(6 − 3)`, and it does. The verifier builds a transfer function with exactly these six corners (each corner a decade apart from the next, so the slopes are only approximate) and measures the slope between the corners: `−1.0, −22.0, −53.9, −38.0, −8.1, −38.0, −57.9` dB/decade, each within `8.5` dB/decade of the printed value and each rounding to it.

![The 2019 Q6 plot redrawn, with the slope of every segment and the corner list](figures/d18_q2019_6.png)

**The traps.** Counting the **corners** (there are six) instead of the **size** of each slope change; reading a change of `±40` as one pole or one zero. (A), (C) and (D) come from exactly these slips.

### 2020 Q11 (MCQ, 1 mark): the image of a contour
`02_Previous_Year_Papers/2020/GATE2020_EC_QuestionPaper.pdf`, PDF page 5 (scanned; "Q.No. 11" is in the middle of the page). The pole-zero map of a rational function `G(s)` is shown below. When the closed contour `Γ` is mapped into the `G(s)`-plane, then the mapping encircles (A) the origin of the `G(s)`-plane once in the counter-clockwise direction, (B) the origin of the `G(s)`-plane once in the clockwise direction, (C) the point `−1 + j0` of the `G(s)`-plane once in the counter-clockwise direction, (D) the point `−1 + j0` of the `G(s)`-plane once in the clockwise direction. **The figure** (read from the page): a circle `Γ`, drawn with one arrowhead that makes it **clockwise**. Inside it are **3 zeros** (one on the real axis and a conjugate pair) and **2 poles** (both on the real axis); outside it are one zero (on the real axis, to the left) and three poles (one on the real axis, to the right, and a conjugate pair). The map has **no numeric scale**: for the verifier's reconstruction I gave the points coordinates by taking the radius of `Γ` to be 2 (zeros at `−1.66`, `−0.96 ± 1.16j` inside and `−2.82` outside; poles at `−0.5`, `0.54` inside and `2.34`, `2.68 ± 1.6j` outside). Only **which points are inside `Γ`** matters for the answer, and one pole is close to the circle, so the count of 2 poles inside is a reading of the picture.

**Solution.** The principle of the argument (§7.1): a clockwise contour that encloses `Z` zeros and `P` poles of `G` maps to a curve that winds `N_cw = Z − P` times clockwise **about the origin**, because the origin is where `G(s) = 0`. Here `N_cw = 3 − 2 = 1`: **once, clockwise, about the origin: (B), the official key.** Zeros and poles outside `Γ` do not count.

Options (C) and (D) name `−1 + j0`, a point that means nothing for a general rational function: the winding number about `−1` depends on the **gain**, which is not given. With the positions above, the verifier finds the image winding 1 time clockwise about the origin at every gain tried (`K = 10⁻³, 1, 10³`), but 0 times about `−1` at `K = 10⁻³` and once at `K = 10³`. So (C) and (D) **cannot be decided** and only (B) follows from the figure.

![The pole-zero map with the contour Gamma, and the image of Gamma winding once clockwise about the origin](figures/d18_q2020_11.png)

**The traps.** Counting all four zeros or all five poles instead of those **inside** `Γ`; counting `P − Z` (which gives counter-clockwise, option A); believing that `−1 + j0` is special here.

### 2021 Q14 (MCQ, 1 mark): reading a complete Nyquist plot
`02_Previous_Year_Papers/2021/GATE2021_EC_QuestionPaper.pdf`, PDF page 16. The complete Nyquist plot of the open-loop transfer function `G(s)H(s)` of a feedback control system is shown in the figure. If `G(s)H(s)` has one zero in the right-half of the `s`-plane, the number of poles that the closed-loop system will have in the right-half of the `s`-plane is (A) 0, (B) 1, (C) 4, (D) 3. **The figure** (read from the page, redrawn in the left panel of the figure below): a **big circle** about the origin, a **left loop** on the negative real axis, a **middle loop** round the marked point `−1 + j0`, and a **tiny loop** at the origin. As I read the arrowheads: the big circle and the left loop and the tiny loop are clockwise, the middle loop counter-clockwise. **Official key: (D), 3** (read by eye from the scanned key).

**Solution.** Two counts are needed.

1. **The closed loop:** `Z = P + N_cw(−1)`. About `−1`: the big circle turns clockwise round it (`+1`), the middle loop counter-clockwise (`−1`); the left loop and the tiny loop do not enclose it. So `N_cw(−1) = 0` (verified on the redrawn curve), and **`Z = P`**.
2. **The open-loop poles `P`:** not given, so the premise about the zero must supply it. The origin is where `GH = 0`, so the winding about the **origin** is `N_cw(0) = Z_GH − P`, with `Z_GH = 1`. As I read the arrows, the origin is encircled clockwise **twice** (the big circle and the tiny loop): `N_cw(0) = 2`, so `P = 1 − 2 = −1`, which is **impossible**.

So **the premise and the arrows as I read them contradict each other.** If every arrow is reversed, `N_cw(0) = −2` and `P = 1 − (−2) = 3`; `N_cw(−1)` is still `0`, so `Z = P = 3`: option **(D)**, the official key. I could reproduce the key **only under that reading**; I cannot tell from the scan whether the arrows are printed the other way round, and I found no other reading that gives an option. If you meet this question, the method above is the answer: `Z = P + N(−1)` and `P` from the origin count.

**The traps.** Reading the left loop as an encirclement of `−1` (it lies to the left, round `−2.8`, and does not contain `−1`); not seeing that the loops at the origin also say something about `GH`; taking `Z = N` (`0`) and forgetting `P`.

![Left panel: 2021 Q14, the printed Nyquist plot redrawn. Right panel: 2022 Q21, the printed plot with the critical point minus 0.5 for K = 2](figures/d18_q2021_14_2022_21.png)

### 2022 Q21 (MCQ, 1 mark): the gain moves the critical point
`02_Previous_Year_Papers/2022/GATE2022_EC_QuestionPaper.pdf`, PDF page 19. Consider a closed-loop control system with unity negative feedback and `KG(s)` in the forward path, where the gain `K = 2`. The complete Nyquist plot of the transfer function `G(s)` is shown in the figure. Note that the Nyquist contour has been chosen to have the clockwise sense. Assume `G(s)` has no poles on the closed right-half of the complex plane. The number of poles of the closed-loop transfer function in the closed right-half of the complex plane is (A) 0, (B) 1, (C) 2, (D) 3. **The figure** (right panel above): a **big circle** of radius 0.8, clockwise, and two lobes on the negative real axis: a **left lobe** from `−0.8` to `−0.4` (clockwise) and a **right lobe** from `−0.4` to `0` (counter-clockwise); the printed dimensions are `0.8` and `0.4`, and `−1` is marked on the axis.

**Solution.** The plot is that of `G`, not of `KG`, so with `K = 2` the critical point is **`−1/K = −0.5`**. `P = 0` (the premise). Count the clockwise encirclements of `−0.5`:

| Curve | contains `−0.5`? | direction | contribution to `N_cw` |
|---|---|---|---|
| big circle (radius 0.8) | yes | clockwise | `+1` |
| left lobe (`−0.8 … −0.4`) | yes | clockwise | `+1` |
| right lobe (`−0.4 … 0`) | no | counter-clockwise | `0` |

`N_cw = 2`, so `Z = P + N_cw = 2`: **(C), the official key.** The verifier also counts the neighbours of this case: for `K = 1` (critical point `−1`, outside the big circle) the count is `0`, for `K = 3` (critical point `−1/3`, inside the right lobe and the big circle) it is `1 − 1 = 0`. So it is exactly the value `K = 2` that lands `−0.5` in the left lobe.

**The traps.** Counting encirclements of `−1` (which gives 0, option A); drawing the critical point at `−1/K` on the wrong side of the printed dimensions; counting the right lobe.

### 2022 Q42 (MCQ, 2 marks): an op-amp circuit read on a Bode plot
`02_Previous_Year_Papers/2022/GATE2022_EC_QuestionPaper.pdf`, PDF page 35. A circuit with an ideal op-amp is shown. The Bode plot for the magnitude (in dB) of the gain transfer function `A_V(jω) = V_out(jω)/V_in(jω)` of the circuit is also provided (here `ω` is the angular frequency in rad/s). The values of `R` and `C` are (A) `R = 3 kΩ, C = 1 µF`, (B) `R = 1 kΩ, C = 3 µF`, (C) `R = 4 kΩ, C = 1 µF`, (D) `R = 3 kΩ, C = 2 µF`. **The circuit and the plot** (read from the page): `V_in` drives the non-inverting input through **1 kΩ**, with **`C`** from that input to ground; the inverting input goes to ground through **1 kΩ**, and **`R`** is the feedback resistor from the output. The plot, `20 log₁₀|A_V|` against `log₁₀ ω`, is **flat at 12 dB** and then falls, passing **9 dB at `log₁₀ ω = 3`**.

**Solution.** The low-pass `1 kΩ`–`C` gives `1/(1 + jω·1kΩ·C)`; the non-inverting stage multiplies by `1 + R/1 kΩ`:

`A_V(jω) = (1 + R/1 kΩ)/(1 + jω · 1 kΩ · C)`.

- **Flat level:** `12 dB` is `10^{12/20} = 3.98`, so `1 + R/1 kΩ ≈ 4`, **`R = 3 kΩ`** (`2.98 kΩ` exactly; the grid has 3 dB steps).
- **Corner:** the `−3 dB` point, `12 − 3 = 9 dB`, is at `log₁₀ ω = 3`, i.e. `ω = 10³ rad/s = 1/(1 kΩ · C)`, so **`C = 1 µF`**.

**(A).** The four options, evaluated (verifier): (A) `12.04 dB`, corner `1000 rad/s`; (B) `6.02 dB`, `333`; (C) `13.98 dB`, `1000`; (D) `12.04 dB`, `500 rad/s`. Only (A) has both the flat level and the corner of the plot, and its magnitude at `ω = 1000` is `12.04 − 3.01 = 9.03 dB`.

**The traps.** Using the inverting gain `−R/1 kΩ` (gives 3, i.e. 9.5 dB), or forgetting the `1 +`; taking the **corner** to be the frequency where the plot first leaves the flat line: the corner is the **`−3 dB` point**, and the curve has already bent well before it (`0.04 dB` down at a tenth of the corner, `0.97 dB` at half of it; §2.3).

### 2023 Q25 (MCQ, 1 mark): the phase crossover frequency
`02_Previous_Year_Papers/2023/GATE2023_EC_QuestionPaper.pdf`, PDF page 18. The open loop transfer function of a unity negative feedback system is `G(s) = k/(s(1 + sT₁)(1 + sT₂))`, where `k`, `T₁` and `T₂` are positive constants. The phase cross-over frequency, in rad/s, is (A) `1/√(T₁T₂)`, (B) `1/(T₁T₂)`, (C) `1/(T₁√T₂)`, (D) `1/(T₂√T₁)`.

**Solution.** `∠G(jω) = −90° − atan(ωT₁) − atan(ωT₂)`. Setting it to `−180°` gives `atan(ωT₁) + atan(ωT₂) = 90°`, and two angles that add to `90°` have tangents whose **product is 1**: `ω² T₁ T₂ = 1`, so **`ω_pc = 1/√(T₁T₂)`: (A), the official key.** Two sanity checks that need no algebra: the answer must be **symmetric in `T₁` and `T₂`** (swapping them does not change `G`), which removes (C) and (D); and `ω` must have the units of `1/time`, which removes (B) (`1/time²`).

At this frequency `|G| = k T₁T₂/(T₁ + T₂)`, so `GM = (T₁ + T₂)/(k T₁ T₂)` and the marginal gain is `K_c = (T₁ + T₂)/(T₁ T₂)`: the same number as the Routh array of `T₁T₂ s³ + (T₁ + T₂) s² + s + k` (first column `1 · (T₁ + T₂) − k T₁ T₂`). Verified on 200 random `(T₁, T₂, k)`: the numerically found crossovers give `ω_pc = 1/√(T₁T₂)` and this gain margin to `10⁻¹⁵`; for `T₁ = 1`, `T₂ = 0.25` option (A) gives `2 rad/s`.

**The traps.** Forgetting the square root (B); an asymmetric guess (C), (D).

### 2023 Q57 (NAT, 2 marks): the exponents from the slopes
`02_Previous_Year_Papers/2023/GATE2023_EC_QuestionPaper.pdf`, PDF page 41. The asymptotic magnitude Bode plot of a minimum phase system is shown in the figure. The transfer function of the system is `G(s) = k(s + z)^a/(s^b (s + p)^c)`, where `k, z, p, a, b` and `c` are positive constants. The value of `(a + b + c)` is ______ (rounded off to the nearest integer). **The figure** (read from the page): slope **`−20` dB/decade** up to `ω₁`, **flat** (0 dB/decade) from `ω₁` to `ω₂`, and **`−40` dB/decade** beyond `ω₂`. **Official key: 4 (4 to 4).**

**Solution.** Read the slope changes (§4.3):

- the initial slope is `−20 b = −20`, so **`b = 1`** (one pole at the origin; `z` and `p` are corner frequencies, not poles at the origin);
- at `ω₁` the slope changes by `+20`: a **single zero**, so **`a = 1`** (it must be the zero `z`: a pole cannot raise the slope);
- at `ω₂` the slope changes by `−40`: a **double pole** at `p`, so **`c = 2`**.

`a + b + c = 1 + 1 + 2 = 4`. Check: the final slope is `−20(n − m) = −20((b + c) − a) = −20(3 − 1) = −40`. ✓. The verifier tests every `(a, b, c)` with each value from 0 to 4: **only `(1, 1, 2)` gives the slopes `−20, 0, −40`**, and the transfer function `k(s + 1)/(s(s + 100)²)` has the measured slopes `−20.0` (0.001 to 0.01 rad/s), `−1.0` (4 to 25 rad/s: close to the asymptotic `0`, pulled down by about `1` dB/decade by the tail of the double pole at 100) and `−40.0` (`10⁴` to `10⁵`).

**The traps.** Writing the initial slope as `−20 (b + c)` or forgetting that **`z`, `p` are corner frequencies, not an order**; reading the second corner as a single pole (`c = 1` would leave a slope of `−20`).

![Left: 2025 Q16 (which points are the crossovers). Middle: 2023 Q57, the slopes and the exponents. Right: 2022 Q42, the four options against the plot](figures/d18_q2025_16_2023_57_2022_42.png)

### 2024 Q12 (MCQ, 1 mark): dB per decade and per octave
`02_Previous_Year_Papers/2024/GATE2024_EC_QuestionPaper.pdf`, PDF page 10. In the context of Bode magnitude plots, 40 dB/decade is the same as ______. (A) 12 dB/octave, (B) 6 dB/octave, (C) 20 dB/octave, (D) 10 dB/octave.

**Solution.** A decade is a factor 10 in frequency and an octave a factor 2, and `log₁₀ 2 = 0.30103`. So 1 octave is `0.301` decade, and `40 dB/decade × 0.301 decade/octave = 12.04 dB/octave`: **(A), the official key.** (The others are `19.9`, `66.4` and `33.2` dB/decade.) A `−40` dB/decade slope is the slope of a **double pole**: 12 dB/octave, the same as two single poles' 6 dB/octave each.

**The traps.** The conversion factor is `log₁₀ 2 = 0.301`, so `20 dB/decade ≈ 6 dB/octave` and `40 ≈ 12`; option (B), 6 dB/octave, is the slope of a **single** pole (`≈ 20` dB/decade), and option (C), 20 dB/octave, is `66` dB/decade.

### 2025 Q16 (MCQ, 1 mark): gain and phase crossover on a Nyquist plot
`02_Previous_Year_Papers/2025/GATE2025_EC_QuestionPaper.pdf`, PDF page 15. The Nyquist plot of a system is given in the figure below. Let `ω_P`, `ω_Q`, `ω_R` and `ω_S` be the positive frequencies at the points `P`, `Q`, `R` and `S`, respectively. Which one of the following statements is TRUE? (A) `ω_S` is the gain crossover frequency and `ω_P` is the phase crossover frequency, (B) `ω_Q` is the gain crossover frequency and `ω_R` is the phase crossover frequency, (C) `ω_Q` is the gain crossover frequency and `ω_S` is the phase crossover frequency, (D) `ω_S` is the gain crossover frequency and `ω_Q` is the phase crossover frequency. **The figure** (read from the page; left panel above): the positive-frequency branch runs from `ω = 0⁺` (far out, lower left) through `S`, `R`, `Q`, `P` to the origin; a **dashed circle of radius 1** is drawn; `S` lies on it; `Q` lies on the **negative real axis**. The values I read: `S` at modulus `1.00`, angle `−126.6°`; `R` at `0.77`, `−135°`; `Q` at `0.44`, `−180°`; `P` at `0.37`, `−225°`.

**Solution.** The **gain crossover** is where `|G| = 1`: the point on the unit circle, **`S`**. The **phase crossover** is where `∠G = −180°`: the point on the negative real axis, **`Q`**. No other labelled point is on the circle or on that axis. So `ω_S` is the gain crossover and `ω_Q` is the phase crossover: **(D), the official key.** Since `ω` grows along the curve from `ω = 0⁺` towards the origin, `ω_S < ω_R < ω_Q < ω_P`, and **`ω_gc < ω_pc`**, as it must be for a stable loop (§8.2). From the figure: `PM = 180° − 126.6° = 53.4°` and `GM = 1/0.44 = 2.27 = 7.1 dB` (readings, so approximate).

**The traps.** Swapping the two crossovers (options B, C); taking the *closest* point to the origin or the point at `45°` as a crossover.

---
## 11. Practice (answers at the end of this section)

**P1.** `G(s) = 20/(s(s + 2)(s + 10))` in a unity-feedback loop. Write it in Bode form and find (a) `K_v` and the ramp error, (b) the asymptotic and the exact gain crossover, (c) the phase margin, (d) the phase crossover, the gain margin (ratio and dB) and the marginal gain `K_c`.

**P2.** The initial `−20` dB/decade line of a Bode plot is at **20 dB at `ω = 1`**, and the only corners are poles at `5` and `50` rad/s. (a) Write `G(s)`. (b) Where do the asymptotes cross 0 dB, and what phase margin would you estimate from that point? (c) Find the exact gain crossover and phase margin, and the phase crossover and gain margin.

**P3.** The closed-loop frequency response of a standard second-order system has a peak `M_r = 1.5` at `8.63 rad/s`. Find `ζ`, `ω_n` and the step overshoot.

**P4.** `G(s) = K/((s − 1)(s + 2))` in a unity-feedback loop. (a) What is `P`? (b) Use the Nyquist criterion to find the values of `K` for which the closed loop is stable, and check with Routh. (c) Where does the plot start?

**P5.** `G(s) = 9/(s(s + 3))`. Find the gain crossover, the phase margin and the **delay margin**; what phase margin is left after a delay of 0.2 s?

**P6.** `G(s) = K(1 + s)²/(s²(1 + 10s))`. (a) Write the characteristic polynomial and find the values of `K` for which the closed loop is stable. (b) For `K = 2` and `K = 10`, find the gain margin (dB) and the phase margin, and compare them with your answer to (a).

<details><summary><b>Answers</b></summary>

**P1.** Bode form `G = 1/(s(1 + s/2)(1 + s/10))`. (a) **`K_v = 1`**, ramp error **`1/K_v = 1`**. (b) The initial line is 0 dB at `ω = K_v = 1`, below the first corner (2), so the asymptotic crossover is about `1`; the **exact `ω_gc = 0.907`**. (c) **`PM = 60.42°`**. (d) The phase crossover is the square root of the product of the outer corners, `ω_pc = √(2 × 10) = 4.472`; **`GM = 12` = 21.58 dB**, and `K_c = 20 × 12 = 240` (Routh on `s³ + 12s² + 20s + 20`: `12 × 20 = 240`). The loop is stable.

**P2.** (a) `K_v = 10` (the line is `20 log K_v = 20 dB` at `ω = 1`): **`G = 10/(s(1 + s/5)(1 + s/50)) = 2500/(s(s + 5)(s + 50))`**. (b) At `ω = 5` the asymptote is `20 − 20 log 5 = 6.02 dB`, then falls `40` dB/decade: the crossing is at `5 × 10^{6.02/40} = 7.07 rad/s`; the estimate `PM = 90° − atan(7.07/5) − atan(7.07/50) = 27.2°`. (c) The exact crossover is **`6.218 rad/s`** (12 % below the asymptotic one) and **`PM = 31.71°`**, so the asymptotic estimate is poor (27.2° against 31.7°) because the crossing is within a factor 1.4 of a corner. **`ω_pc = √(5 × 50) = 15.81`**, **`GM = 5.5` = 14.81 dB** (Routh: `(5 + 50) × 250 = 13,750 = 2500 × 5.5`).

**P3.** `M_r = 1/(2ζ√(1 − ζ²)) = 1.5` gives `4ζ⁴ − 4ζ² + 4/9 = 0`, so `ζ² = (1 − √5/3)/2`, **`ζ = 0.3568`** (the other root, `0.934`, is above `1/√2` and has no peak). `ω_r/ω_n = √(1 − 2ζ²) = 0.8633`, so **`ω_n = 8.63/0.8633 = 10 rad/s`**. The overshoot is `exp(−πζ/√(1 − ζ²)) = exp(−1.2) = 30.1 %`. (The 1.5 peak is 3.52 dB; a scan of `100/(s² + 7.136s + 100)` puts the peak at `8.63 rad/s`.)

**P4.** (a) **`P = 1`** (the pole at `+1`). (b) `G(0) = −K/2`; the plot is a lens on the negative real axis that starts at `−K/2` and returns to the origin, run counter-clockwise (Ex 6). `−1` is inside it when `K/2 > 1`: **`K > 2`**, where `N_cw = −1` and `Z = 1 − 1 = 0`. For `K = 1` and `1.9`, `Z = 1`; for `K = 2.1` and `3`, `Z = 0`. Routh on `s² + s + (K − 2)`: `K − 2 > 0` ✓. At `K = 2` the plot passes through `−1` (at `ω = 0`). (c) **At `−K/2`** on the negative real axis.

**P5.** `9/(s(s + 3)) = 3/(s(1 + s/3))`: `K_v = 3`. **`ω_gc = 2.358 rad/s`**, **`PM = 51.83°`** (the same as `1/(s(s + 1))`: the scaling `s → s/3` moves the frequency axis only). **Delay margin `= 0.9046/2.358 = 0.3835 s`**. A delay of `0.2 s` takes `2.358 × 0.2 × 57.2958° = 27.02°`, leaving **`PM = 24.8°`**. (A Nyquist count at 0.99 and 1.01 of the delay margin gives `Z = 0` and `Z = 2`.)

**P6.** (a) `s²(1 + 10s) + K(1 + s)² = 10s³ + (1 + K)s² + 2Ks + K`. Routh: `(1 + K)(2K) − 10K > 0`, i.e. `1 + K > 5`: **stable for `K > 4`** (and unstable for every `K < 4`: conditionally stable). (b) The phase crossover is at `ω = 2/√5 = 0.894 rad/s` whatever `K` is. **`K = 2`:** `GM = +6.02 dB` and `PM = −14.77°`: **unstable**, consistent with (a) (`Z = 2`). **`K = 10`:** `GM = −7.96 dB` (negative!) and `PM = +25.22°`: **stable** (`Z = 0`). Nyquist counts: `Z = 2` at `K = 2` and `3.9`, `Z = 0` at `K = 4.1` and `10`. So **a negative gain margin in dB goes with a stable loop here**: the sign rule of §8.2 does not apply.

</details>

---

## 12. The mistakes that cost marks (checklist)

**Bode plots**
- [ ] Mixing `K₀` of the **time-constant form** with the **monic** gain of the root locus (`10(s + 2)/(s(s + 5))`: monic gain 10, `K₀ = K_v = 4`).
- [ ] Reading `20 dB/decade` as `20 dB/octave` (it is `6.02`), or `40 dB/decade` as `20` or `24` dB/octave (it is `12.04`, 2024 Q12).
- [ ] Counting **corners** instead of the **size of the slope change** (2019 Q6), or missing that `±40` is a pair.
- [ ] Forgetting that a **zero at the origin** raises the initial slope and a **pole at the origin** lowers it, and that the **first line passes `20 log K₀` dB at `ω = 1`**, not at the first corner.
- [ ] Taking the asymptotic crossover for the **exact** gain crossover, especially **near a corner**: it is off by a factor `1.1 … 1.4` (P2) and the phase margin estimate with it by several degrees.
- [ ] Forgetting the **correction at a second-order corner**: `−20 log(2ζ)` dB at `ω_n`, and a phase that goes through `−90°` at `ω_n` **for every `ζ`**.
- [ ] Assuming that the magnitude plot fixes the phase: it does only for **minimum-phase** systems (§5).

**Second-order and bandwidth**
- [ ] Using the **peak** formulas for `ζ ≥ 1/√2` (there is no peak; the handbook's `1/2` is a misprint) or mixing up `ω_r`, `ω_d` and `ω_n`.
- [ ] Taking `PM ≈ 100ζ` beyond `ζ ≈ 0.6`, or for a loop that is not the standard one.
- [ ] Reading the closed-loop bandwidth off the **open-loop** corner.

**Nyquist**
- [ ] Mixing the **two conventions**: use one, `Z = P + N_cw`, with `N_cw` counted clockwise about `−1`.
- [ ] Counting **encirclements of the origin** instead of `−1`, or forgetting that `K ≠ 1` moves the point to `−1/K` (2022 Q21).
- [ ] Forgetting `P`: a stable closed loop with `P > 0` needs **`P` counter-clockwise** encirclements, not zero.
- [ ] Putting the indentation around an axis pole **into the left** half-plane (it goes into the **right**, and the pole stays outside), or turning the big arc the **wrong way** (it is `180°p` **clockwise**).
- [ ] Drawing only the polar plot and forgetting the **mirror image** (the count doubles) and the closing arcs.
- [ ] Forgetting that the mirror image is run **from the origin outwards**, so it crosses the real axis in the same sense as the polar branch.
- [ ] Counting a loop that does not contain `−1` (2021 Q14's left loop).

**Margins**
- [ ] Reading the **phase margin at the phase crossover**, or the gain margin at the gain crossover.
- [ ] Measuring the phase margin from `0°` instead of from `−180°`, or with the principal value of the angle when the true phase is below `−360°`.
- [ ] Giving a gain margin in dB with the wrong sign: `GM_dB = −20 log|G(jω_pc)|`.
- [ ] Applying "stable ⇔ PM > 0 and GM > 1" to **conditionally stable**, open-loop-unstable or multi-crossover loops (Ex 6, Ex 7, P6).
- [ ] Using the handbook's **Type B** sign row or the `ω_pc > ω_gc` table as printed (§8.3, Ex 8).
- [ ] Forgetting that a **delay** leaves `ω_gc` alone and takes `ω_gc T` radians from the phase margin (§9).

---

## 13. One-page formula sheet (copy this)

```
SINUSOID          stable H(s), u = A sin(wt):  y_ss = A |H(jw)| sin(wt + angle H(jw));  w = 0 passes with H(0);  unstable: no steady state
DB                20 log10|G|;  x2 = 6.02 dB, x10 = 20 dB;  20 dB/dec = 6.02 dB/oct;  40 dB/dec = 12.04 dB/oct;  octave = factor 2, decade = factor 10
BODE FORM         G = K0 prod(1 + s/wz) / (s^p prod(1 + s/wp));  K0 = lim s^p G (NOT the monic gain);  initial line: 20 log K0 - 20 p log w
ERROR CONSTANTS   p = 0: flat at 20 log Kp;  p = 1: -20 dB/dec line reaches 0 dB at w = Kv;  p = 2: -40 dB/dec line reaches 0 dB at w = sqrt(Ka)
FIRST ORDER       1/(1 + s/wc): corner wc, |G| = -3.01 dB and -45 deg at wc;  asymptote error 3.01 dB at wc, 0.97 dB at wc/2 and 2wc, 0.04 dB at wc/10 and 10wc;  phase line error 5.71 deg
                  zero = mirror image;  3 dB bandwidth = wc;  rise time 2.2/BW
SECOND ORDER      1/(1 + 2 zeta s/wn + s^2/wn^2):  |G(j wn)| = 1/(2 zeta), angle -90 for ALL zeta;  error at wn: -20 log(2 zeta) dB;  phase slope at wn: -131.93/zeta deg/decade
PEAK              zeta < 1/sqrt2:  wr = wn sqrt(1 - 2 zeta^2),  Mr = 1/(2 zeta sqrt(1 - zeta^2));  zeta >= 1/sqrt2: none;  wr < wd < wn
BANDWIDTH         wb = wn sqrt(1 - 2 zeta^2 + sqrt(4 zeta^4 - 4 zeta^2 + 2)):  wn at zeta = 0.707, 1.554 wn at zeta -> 0, 0.644 wn at zeta = 1
STANDARD LOOP     wn^2/(s(s + 2 zeta wn)):  PM = atan(2 zeta/sqrt(sqrt(1 + 4 zeta^4) - 2 zeta^2)) ~ 100 zeta (zeta <= 0.6);  PM 45: zeta 0.4204 (OS 23.3%);  PM 60: zeta 0.6124 (OS 8.77%)
                  |T(j wgc)| = 1/(2 sin(PM/2))
SLOPES            corner: +20 zero, -20 pole, +-40 double;  high-frequency slope -20(n - m) dB/dec, phase -90(n - m) deg (minimum phase)
MIN / NON-MIN     RHP zero (1 - s/a): same |G| as (1 + s/a), extra lag 2 atan(w/a);  all-pass (1 - s)/(1 + s): 0 dB, -2 atan w;  delay e^(-sT): 0 dB, -wT rad
POLAR             start -90 p deg (p = type), end -90 (n - m);  type 1: asymptote Re = -K0 (sum Tp - sum Tz);  type 0 starts at K0
ARGUMENT          clockwise contour with Z zeros and P poles of F inside:  F winds N_cw = Z - P times clockwise about 0
NYQUIST           F = 1 + GH:  Z = P + N_cw   (N_cw = clockwise encirclements of -1 by GH; gain K: encirclements of -1/K);  stable <=> Z = 0 <=> N_ccw = P
CONTOUR           jw axis up, big semicircle in RHP (strictly proper: maps to 0), mirror image (run from 0 outwards), indent AXIS POLES INTO the RHP: pole of order p at 0 -> arc 180p deg clockwise
SHORTCUT          type 0/1 (K0 K > 0):  N_cw = 2 (up - down crossings of the real axis left of -1, by w > 0)
MARGINS           gain crossover |G| = 1;  phase crossover angle = -180;  PM = 180 + angle G(j wgc);  GM = 1/|G(j wpc)|, in dB = -20 log|G(j wpc)|;  K_c = K GM
SIGN RULE         open-loop stable, minimum phase, type 0/1, ONE crossover of each: stable <=> PM > 0, GM > 1 <=> wpc > wgc.  Fails: conditional, open-loop unstable, several crossovers -> count encirclements
DELAY             wgc unchanged;  PM' = PM - wgc T (rad);  delay margin Tmax = PM(rad)/wgc
EXAMPLES          K/(s(s+1)(s+2)): Kc = 6, wpc = sqrt2, asymptote Re = -0.75 K, crossing -K/6;  K(s+1)^2/s^3: stable iff K > 1/2 (crossing -2K at w = 1);  K/(s-1): stable iff K > 1, PM = acos(1/K)
                  K(1-s)/(s+1)^2: stable iff K < 2, wpc = sqrt3;  K/((s^2+1)(s+1)): unstable for all K > 0;  K/((s-1)(s+2)): stable iff K > 2;  k/(s(1+sT1)(1+sT2)): wpc = 1/sqrt(T1 T2), GM = (T1 + T2)/(k T1 T2)
```

---

## 14. Self-test before you move to Day 19

You are ready if you can, **without looking**:

- [ ] give the steady-state response of a stable system to `A sin ωt` and say why an unstable system has none (Ex 1)
- [ ] convert `20 dB/decade` and `40 dB/decade` to dB per octave, and the Bode form `K₀` to the monic gain and back (§2.1, 2024 Q12)
- [ ] sketch the Bode plot of a loop with an integrator, a zero and a pole, with the initial line, the corner slopes and the phase (Ex 3)
- [ ] read a transfer function, its type and its error constant off an asymptotic plot, and count poles and zeros from the slope changes (2019 Q6, 2023 Q57)
- [ ] state `M_r`, `ω_r`, the bandwidth and the phase margin of the standard second-order system in terms of `ζ`, and say when there is no peak (§3, Ex 2, P3)
- [ ] explain what a right-half-plane zero, an all-pass and a delay do to the magnitude and to the phase (§5)
- [ ] give the starting and ending angles of a polar plot from the type and the relative degree, and the asymptote of a type-1 loop (Ex 4)
- [ ] state the principle of the argument and the Nyquist criterion `Z = P + N_cw`, and apply them with indentations, a gain `K` and an open-loop unstable plant (§7, Ex 5, Ex 6, 2020 Q11, 2022 Q21)
- [ ] find the gain and phase margins, say when the sign rule is valid, and recognise conditional stability (§8, Ex 7, Ex 8, P6)
- [ ] compute the delay margin and the effect of a given delay on the phase margin (§9, P5)
- [ ] solve 2023 Q25 (phase crossover) and 2025 Q16 (which point is which crossover) in under a minute each
- [ ] score at least 17/20 on `Day18_Conceptual_Questions.md`

**Day 19 preview: state space and compensation.** Today's margins are the **specifications** of tomorrow. A **lead compensator** `(1 + s/z)/(1 + s/p)` adds phase where you need it: Ex 3 showed that a zero and a pole a decade apart give at most `asin(9/11) = 54.9°` of lead, at their geometric mean (`ω = √(zp)`), so placing that point at the desired gain crossover raises the phase margin; a **lag compensator** lowers the gain at crossover instead, and **PID** combines both. On the other side, the **state-space model** `ẋ = Ax + Bu` describes the same loop in the time domain: the closed-loop poles you followed on Day 17 are the **eigenvalues of `A`**, and the transfer function you plotted today is `C(sI − A)⁻¹B + D`. Tomorrow you solve the state equation with the **state-transition matrix** `e^{At}`, and ask whether the states can be steered (**controllability**) and recovered from the output (**observability**).

---

## 15. Sources and further reading

**Pages read for this note.** I read the extracted text of all 22 handbook pages, rendered every page as an image, and checked each defect listed below on the rendered page or on a zoomed crop. Three Wikipedia pages were read by a page-reading tool, which reported what each contained; I did not read those pages myself, so what follows for them is that tool's report. I give the coverage, and I mark what is the tool's report. Every statement that matters was verified numerically in this repository.

- **Gate-O-Pedia handbook** (`01_Notes/`), pp. 4.46 – 4.67 (PDF pages 262 – 283; the printed page number is at the **foot** of each page and PDF page = printed page + 216). The **text** of all 22 pages was extracted and read. Every page was rendered as an image (80 dpi); the diagrams and symbols were checked on **220-dpi crops** of pp. 4.46, 4.47, 4.59, 4.61 and 4.67, and on 120 – 150 dpi renders of pp. 4.49, 4.56, 4.57, 4.62, 4.64, 4.65 and 4.66. The handbook supplied: the first- and second-order frequency response (pp. 4.46 – 4.48), the Bode construction, summary tables and examples (pp. 4.48 – 4.54), the mapping rules and the principle of the argument (pp. 4.55 – 4.57), the Nyquist contour and the `N = P − Z` rules for `1 + GH`, `1 − GH` and `A + BGH` (pp. 4.58 – 4.62), the polar and Nyquist plots and the indentation rules (pp. 4.62 – 4.64), and gain and phase margin with the sign tables (pp. 4.65 – 4.67). Its **defects**, each checked as stated:
  - **p. 4.47:** the 3 dB bandwidth is printed "`ω_c = |T(j0)|/√2 rad/s`", where the right-hand side is a **magnitude**, not a frequency; "for `ξ ≥ 1/2`, `ω_r` does not exist" must read `1/√2` (the line above says `ξ < 1/√2`); `ε` is printed for `ξ` in the `ω_r` formula; the magnitude expression prints "`i −`" for "`1 −`" and "`s2`" for `s²` (checked on 220-dpi crops).
  - **p. 4.49:** the slope is printed "`dB/decade = dB/octave`", an equals sign between two units (the conversion `20 dB/decade = 6 dB/octave` is correct on p. 4.50).
  - **pp. 4.56 – 4.57:** `(P_c − P_z)` is printed for `(P_c − Z_c)`; and "`(AD(S) + BH(S))/D(S)`" appears (twice) for the numerator `AD + BN`, with a stray "`B =`".
  - **p. 4.59:** contour [II] is printed "`−π/2 < θ < −π/2`"; the upper limit is `+π/2` (zoomed crop).
  - **p. 4.61:** in Case 3 (`1 − GH`) the first bullet lists the closed-loop system as `G/(1 + GH)` where `G/(1 − GH)` is meant; the second bullet is right (zoomed crop).
  - **p. 4.62:** "poles of 0 system `G/(4 + 3GH)`" should read "poles of the closed-loop system".
  - **p. 4.64:** the image of the negative-frequency segment is called the "inverse polar plot" (a name that normally means the plot of `1/G(jω)`) and is described as the "error image" (for mirror image) of the polar plot with respect to the horizontal axis "keeping the same flow direction"; read literally this is the wrong way round, since the branch `ω = −∞ → 0⁻` is run from the origin outwards, opposite to the mirrored polar path.
  - **p. 4.65:** item (2) of the gain margin says the gain needed "such that the closed-loop system becomes stable"; item (3) says "marginally stable", which is what is meant.
  - **p. 4.66:** "G.M cannot be 0 or ∞ in ratio" is true only when a valid `ω_pc` exists (the note above it gives `±∞ dB` when there is none); and the **Type B row of the sign table** (stable ⇒ negative PM) did not hold on the two stable Type B loops I tested (§8.3). I did not test the "valid / invalid odd row and last row" table of the Routh shortcut (p. 4.67).
  - **p. 4.67:** the last table prints `ω_pc > ω_gc` in **all three rows**; it must read `>`, `=`, `<` for stable, marginal and unstable (zoomed crop; verified in Ex 8).
  - **Not defects** (checked): the p. 4.46 diagram (`K` is outside the loop; `T = K/(Ts + 1)` is right); the Bode summary tables (pp. 4.50 – 4.51); the `K_v` intercept and the `√K_a` rule; the bandwidth formula (p. 4.48: both forms are equal); Case 3 (1) – (3) (p. 4.54: the `0.5` threshold is for the value at `ω_n`, the `1/√2` one is for the peak); the flow chart (p. 4.62); the principle of the argument `N = P_c − Z_c` with the direction rule; the Type A row of the sign table (p. 4.66); the delay note (p. 4.67).
- [Wikipedia: Bode plot](https://en.wikipedia.org/wiki/Bode_plot). The reading tool returned about **39,950 of 57,040 characters verbatim** (the rest only as its own summary, which I did not use). From that report: the page states the construction from the individual factors, the straight-line rules and the gain and phase margins. It carries errors as printed: it says a quadratic `ax² + bx + c` "can be approximated as `(ax + c)²`" (wrong as written), its slope rules confuse the roots with the frequency, and the gain-margin passage came through garbled. Sections the tool did not return verbatim: the end of a figure caption, the Bode plotter, related plots, see also, notes, references and external links.
- [Wikipedia: Nyquist stability criterion](https://en.wikipedia.org/wiki/Nyquist_stability_criterion). The reading tool returned the **whole page** (about 42,760 characters). From that report: the page states the criterion with clockwise-positive encirclements and the contour that goes up the imaginary axis; it is **not consistent** with itself (`N = P − Z` in the Cauchy section, `N = Z − P` in the definition, `−1` in the criterion and `−1/k` in the derivation), gives no definition of the margins and has one garbled summary bullet. This is why §7 fixes **one** convention.
- [Wikipedia: Phase margin](https://en.wikipedia.org/wiki/Phase_margin). The reading tool returned the **whole page** (about 22,060 characters). From that report: it defines the phase margin as the difference between `180°` and the phase at the `0 dB` point and the gain margin as the difference between `0 dB` and the gain at the `−180°` point. Its statement that "both margins should be positive, or the phase margin should be greater than the gain margin" is not a single clear condition (the two are in different units), its design rule of thumb "minimum phase margin of 45°" is easily confused with "minimum phase", and a remark that a phase margin of `1°` is "theoretically stable" has no source there; the two ways of defining the phase margin coincide only for **unity feedback**.

**Standard results not taken from those pages, so derived and verified in this repository** (`tools/verify_day18.py`): the steady-state sinusoid response (measured on a simulated output); the first-order asymptote errors, the second-order `|G(jω_n)|`, `ω_r`, `M_r`, the bandwidth, and the overshoot and phase-margin tables (measured, not looked up); `PM(ζ)`, `|T(jω_gc)| = 1/(2 sin(PM/2))`; the Bode construction rules on random loops (initial line, slope changes, high-frequency slope and phase); the error constants from the plot; the minimum-phase and all-pass identities; the polar start and end and the type-1 asymptote; the **principle of the argument on 600 random circles**; the indentation arcs (`180°p`); the **Nyquist criterion `Z = P + N_cw` on 4,038 random open loops**; the counting shortcut (2,353 loops); the sign rule (4,729 loops; fails in 128 of 271 multi-crossover loops); the margin tables; the conditional and the open-loop-unstable examples (including the Type A and Type B tests); and the delay margin by three methods.

**Not verified numerically:** Bode's gain–phase relation (the statement that the phase is about `90°` per `20 dB/decade` of local slope; it is a rule of thumb); the physical remarks (lead and lag design, "a delay is destabilising"); the Routh shortcut's "valid / invalid row" table of the handbook; that the Type B row of the handbook's sign table is **never** right (I tested two loops, so it is only "not reproduced"); the counting shortcut for `|N_cw| > 2` or for loops of type `≥ 2`; and the claim that no other past question is mainly about frequency response, which rests on my sweep of the 2019 – 2026 Control questions (2023 Q22 aside, whose key is `MTA`). The margin function of `control_lib.py` uses the principal value of the angle, so it is right only when the total lag stays above `−360°` (§8.1).

**About the answer keys and the figures.** The keys of 2020, 2022, 2023, 2024 and 2025 have a text layer and were compared directly by the verifier: 2020 Q11 **B**, 2022 Q21 **C**, 2022 Q42 **A**, 2023 Q25 **A**, 2023 Q57 **4**, 2024 Q12 **A**, 2025 Q16 **D**. The 2019 and 2021 keys are scanned images, so 2019 Q6 **B** and 2021 Q14 **D** were read by eye. **2021 Q14 follows only from a reading** in which the arrows of the figure are reversed (§10); I could not confirm that from the scan. The 2020 paper is scanned, so the text of 2020 Q11 is as I read it from the page; the pole-zero map has no numeric scale, and the positions in the verifier are my own normalisation. The seven question diagrams in §10 (four image files) are **redrawn from my readings**, not copies, and the other figures are generated by `tools/make_figures_day18.py`, every plotted number coming from `tools/control_lib.py`.

**Recommended practice:** Gate-O-Pedia pp. 4.46 – 4.67 after this note, with the corrections above in mind; a standard control text (Nise, Ogata or Kuo) for Bode, Nyquist and margins with more examples, or the NPTEL and MIT OCW control lectures (I did not extract their text for this note); then `Day18_Conceptual_Questions.md`.
