# Day 10 — 20 Conceptual Questions (The Fourier Transform and Sampling)

**Companion to:** `Day10_Fourier_Transform_and_Sampling.md` (read §1–§9 first)
**Time:** 40 minutes, pencil and paper. A calculator helps for Q3, Q5, Q7, Q11 and Q13.
**Format:** GATE style. Each question tests **one idea**, and the wrong options are the mistakes students actually make.

| Type | How it works | Self-score |
|---|---|---|
| **MCQ** | exactly one correct option | 1 mark if right |
| **MSQ** | one or more correct options; **no partial credit** | 1 mark only if your set is exactly right |
| **NAT** | type a number, no options | 1 mark if right |

Every number in the solutions is re-checked by `tools/verify_day10.py` (transforms by numerical integration, the filter and aliasing claims on simulated signals), and each answer was also derived by hand. `X(jω)` always means `∫x(t)e^{−jωt}dt`, and `sinc(x) = sin(πx)/(πx)`, unless the question says otherwise.

## What is in the set

| # | Type | Concept | Level | Review in the Day 10 note |
|---|---|---|---|---|
| 1 | NAT | Magnitude of a one-sided exponential | Easy | §2 |
| 2 | MCQ | Transform of a two-sided exponential | Easy | §2 |
| 3 | NAT | Transform of a rectangular pulse | Easy | §2 |
| 4 | MCQ | Where a rectangular pulse's spectrum first vanishes | Easy | §2 |
| 5 | NAT | The area rule for `x(0)` | Medium | §1, §3 |
| 6 | MCQ | Time scaling | Medium | §3 |
| 7 | NAT | The phase of a delayed signal | Medium | §3 |
| 8 | MSQ | Symmetry of the spectrum of a real signal | Medium | §4 |
| 9 | MCQ | The transform of a derivative at DC | Medium | §3 |
| 10 | NAT | Modulation by a cosine | Medium | §3, §6 |
| 11 | NAT | Inverse transform of a rectangular spectrum | Medium | §2 |
| 12 | NAT | Convolution becomes a product | Medium | §3 |
| 13 | NAT | Parseval, with the `2π` | Medium | §4 |
| 14 | MSQ | Energy and bandwidth of a one-sided exponential | Hard | §4 |
| 15 | MCQ | When modulation leaves exactly half the energy | Hard | §6 |
| 16 | MCQ | Which phase response is distortion-free | Medium | §5 |
| 17 | MCQ | A sinusoid through an RC filter | Easy | §5 |
| 18 | NAT | Nyquist rate of a squared signal | Hard | §6, §7 |
| 19 | NAT | The tone you hear after an alias | Medium | §7 |
| 20 | MSQ | The sampling theorem and reconstruction | Hard | §7, §8 |

---

## Part A: The standard pairs

### Q1 · NAT
`x(t) = 10e^{−3t}u(t)`. The magnitude `|X(jω)|` at `ω = 4 rad/s` is ______.

### Q2 · MCQ
The Fourier transform of `x(t) = e^{−2|t|}` is:

- (A) `1/(4 + ω²)`
- (B) `4/(4 + ω²)`
- (C) `2/(4 + ω²)`
- (D) `1/(2 + jω)`

### Q3 · NAT
`x(t) = 3` for `|t| < 1` and `x(t) = 0` otherwise. The magnitude `|X(jω)|` at `ω = π/2 rad/s` is ______ (round off to two decimal places).

### Q4 · MCQ
A rectangular pulse has duration 0.5 ms. The first frequency at which its magnitude spectrum is zero is:

- (A) 0.5 kHz
- (B) 1 kHz
- (C) 2 kHz
- (D) 4 kHz

---

## Part B: Properties

### Q5 · NAT
A signal has the Fourier transform `X(jω) = 8e^{−|ω|}`. The value `x(0)` is ______ (round off to two decimal places).

### Q6 · MCQ
`x(t) = e^{−|t|}` has the transform `X(jω) = 2/(1 + ω²)`. The transform of `x(3t)` is:

- (A) `6/(9 + ω²)`
- (B) `6/(1 + 9ω²)`
- (C) `18/(9 + ω²)`
- (D) `2/(3(1 + 9ω²))`

### Q7 · NAT
`x(t) = e^{−(t−2)}u(t − 2)`. The phase `∠X(jω)` at `ω = 1 rad/s`, in radians, is ______ (round off to two decimal places).

### Q8 · MSQ
`x(t)` is a real signal. Which statements about `X(jω)` are always true?

- (A) `|X(jω)|` is an even function of `ω`
- (B) `∠X(jω)` is an odd function of `ω`
- (C) `Re{X(jω)}` is an odd function of `ω`
- (D) `Im{X(jω)}` is an odd function of `ω`

### Q9 · MCQ
`x(t) = e^{−|t|}`. The Fourier transform of `dx/dt`, evaluated at `ω = 0`, is:

- (A) 2
- (B) it does not exist, because `dx/dt` is discontinuous at `t = 0`
- (C) 1
- (D) 0

### Q10 · NAT
`x(t)` is band-limited to `|ω| < 10 rad/s` and `X(0) = 4`. The signal `y(t) = x(t)cos(50t)` has `Y(j50) =` ______.

### Q11 · NAT
A signal has `X(jω) = 1` for `|ω| < 5 rad/s` and `X(jω) = 0` otherwise. The value `x(0.7 s)` is ______ (round off to two decimal places).

### Q12 · NAT
`x(t) = e^{−2t}u(t)` and `y(t) = x(t) * x(t)`. The magnitude `|Y(j2)|` is ______ (round off to three decimal places).

### Q13 · NAT
`x(t) = 3e^{−t}u(t)` and `X(jω)` is its Fourier transform. The value of `∫_{−∞}^{∞}|X(jω)|²dω` is ______ (round off to one decimal place).

### Q14 · MSQ
`x(t) = e^{−2t}u(t)`. Which statements are true?

- (A) The energy of `x(t)` is `1/4`
- (B) Half of the energy lies in `|ω| < 2 rad/s`
- (C) `∫|X(jω)|²dω = π/2`
- (D) `|X(jω)|` has its maximum at `ω = 2 rad/s`

---

## Part C: LTI systems and modulation

### Q15 · MCQ
`m(t) = sinc²(t)` is strictly band-limited to 1 Hz and has energy `E`. The energy of `m(t)cos(2πf_c t)` is **exactly** `E/2`:

- (A) for every `f_c > 0`
- (B) exactly when `f_c ≥ 0.5 Hz`
- (C) exactly when `f_c ≥ 1 Hz`
- (D) only in the limit `f_c → ∞`

### Q16 · MCQ
An LTI system has `|H(jω)| = 2` for `|ω| ≤ 20 rad/s`. For inputs band-limited to 20 rad/s, which phase response, given for `0 < ω ≤ 20` (with `H(−jω) = H*(jω)`), makes the output exactly `y(t) = 2x(t − 3)`?

- (A) `∠H = −3` rad, the same at every positive `ω`
- (B) `∠H = −3ω` rad
- (C) `∠H = −0.15ω²` rad
- (D) `∠H = −π/2` rad

### Q17 · MCQ
`H(jω) = 1/(1 + jω)` is the frequency response of an RC low-pass filter. The steady-state output for the input `4cos t` is:

- (A) `2.83cos(t − 45°)`
- (B) `4cos(t − 45°)`
- (C) `2.83cos(t + 45°)`
- (D) `2cos(t − 45°)`

---

## Part D: Sampling

### Q18 · NAT
`x(t) = cos(200πt) + sin(500πt + 1)`. The Nyquist rate of `x²(t)` is ______ Hz.

### Q19 · NAT
A 7 kHz tone is sampled at 10 kHz with no anti-aliasing filter, and the samples are passed through an ideal reconstruction low-pass filter with cut-off 5 kHz. The frequency of the reconstructed tone is ______ kHz.

### Q20 · MSQ
`x(t)` is strictly band-limited to `B` Hz, and is sampled with period `T = 1/f_s`. Which statements are true?

- (A) Sampling at exactly `f_s = 2B` always allows perfect reconstruction
- (B) For `f_s > 2B`, an ideal low-pass filter with gain `T` and a cut-off between `B` and `f_s − B` recovers `x(t)`
- (C) If the samples are taken at `t = τ + nT` instead of `t = nT`, the same ideal filter returns `x(t − τ)`
- (D) The spectrum of the impulse-sampled signal is `(1/T)ΣX(j(ω − kω_s))`, with `ω_s = 2π/T`

---

## Score yourself

<details>
<summary><b>Answer key (open after you finish all 20)</b></summary>

| Q | Answer | Q | Answer |
|---|---|---|---|
| 1 | 2 (range 2 to 2) | 11 | −0.16 (range −0.17 to −0.15) |
| 2 | B | 12 | 0.125 (range 0.124 to 0.126) |
| 3 | 3.82 (range 3.81 to 3.83) | 13 | 28.3 (range 28.2 to 28.4) |
| 4 | C | 14 | A, B, C |
| 5 | 2.55 (range 2.54 to 2.56) | 15 | C |
| 6 | A | 16 | B |
| 7 | −2.79 (range −2.80 to −2.78) | 17 | A |
| 8 | A, B, D | 18 | 1000 (range 1000 to 1000) |
| 9 | D | 19 | 3 (range 3 to 3) |
| 10 | 2 (range 2 to 2) | 20 | B, D |

**How to read your score**

| Score | What to do |
|---|---|
| 17–20 | You are ready for Day 11 (the Laplace transform). |
| 13–16 | Re-read the "Review" section for each question you missed, then redo only those questions tomorrow. |
| 12 or less | Re-read §1–§6 of the Day 10 note, redo the worked examples with the solution covered, then retake this set after 24 hours. |

Keep a note of **why** each miss happened: a missing factor (`1/|a|` in scaling, `2π` in Parseval or the area rule), a shift and a scale applied in the wrong order, a symmetry or a sign, or a bandwidth rule (product, square, modulation) and the Nyquist rate. Those are four different fixes.

</details>

## Solutions

<details>
<summary><b>Q1 · Magnitude of a one-sided exponential</b></summary>

**Answer: 2.**

`e^{−3t}u(t) ↔ 1/(3 + jω)`, so `X(jω) = 10/(3 + jω)` and `|X(j4)| = 10/√(3² + 4²) = 10/5 =` **2**. (As a check, `X(0) = 10/3` is the area `10∫e^{−3t}dt`.)

*Review:* §2.
</details>

<details>
<summary><b>Q2 · Transform of a two-sided exponential</b></summary>

**Answer: B.**

`e^{−a|t|} ↔ 2a/(a² + ω²)`, and with `a = 2` that is **`4/(4 + ω²)`**. Check with the area rule: the area of `e^{−2|t|}` is `2 × ½ = 1`, and (B) gives `4/4 = 1` at `ω = 0`. (A) forgets the `2a`, giving 1/4; (C) has `2` instead of `2a`, giving 1/2; (D) is the transform of the **one-sided** `e^{−2t}u(t)`, which is complex.

*Review:* §2.
</details>

<details>
<summary><b>Q3 · Transform of a rectangular pulse</b></summary>

**Answer: 3.82.**

`3rect(t/2)` has width `τ = 2` and height 3: `X(jω) = 3·τ·sin(ωτ/2)/(ωτ/2) = 6sin ω/ω`. At `ω = π/2`, `sin ω = 1`, so `|X| = 6/(π/2) = 12/π =` **3.82**. (The area `X(0) = 6` is the height times the width.)

*Review:* §2.
</details>

<details>
<summary><b>Q4 · Where a rectangular pulse's spectrum first vanishes</b></summary>

**Answer: C.**

A rectangle of width `τ` has `X(f) = τ sinc(fτ)`, whose first zero is at `f = 1/τ = 1/(0.5 ms) =` **2 kHz**. (A) reads the 0.5 ms as 0.5 kHz; (B) is `1/(2τ)`, the half-width you would use for a "bandwidth" estimate; (D) is the second zero, `2/τ`.

*Review:* §2.
</details>

<details>
<summary><b>Q5 · The area rule for x(0)</b></summary>

**Answer: 2.55.**

`x(0) = (1/2π)∫X(jω)dω = (1/2π)·8·∫e^{−|ω|}dω = (1/2π)·8·2 = 8/π =` **2.55**. (The `1/2π` belongs to the `ω` convention; in `f` it would be a plain integral.)

*Review:* §1, §3.
</details>

<details>
<summary><b>Q6 · Time scaling</b></summary>

**Answer: A.**

`x(at) ↔ (1/|a|)X(jω/a)`, so `x(3t) ↔ (1/3)·2/(1 + ω²/9) =` **`6/(9 + ω²)`**. Direct check: `x(3t) = e^{−3|t|} ↔ 2·3/(3² + ω²)`. (B) `3X(3ω)` is the transform of the **stretched** signal `x(t/3)`; (C) is `X(ω/3)` without the `1/3`; (D) scales in the wrong direction, `(1/3)X(3ω)`.

*Review:* §3.
</details>

<details>
<summary><b>Q7 · The phase of a delayed signal</b></summary>

**Answer: −2.79.**

`x(t) = e^{−(t−2)}u(t − 2)` is `e^{−t}u(t)` delayed by 2, so `X(jω) = e^{−j2ω}/(1 + jω)`. The phase is `−2ω − arctan ω`; at `ω = 1` it is `−2 − π/4 = −2.785 ≈` **−2.79 rad**. (The delay changes only the phase; `|X|` is the same as for the undelayed signal.)

*Review:* §3.
</details>

<details>
<summary><b>Q8 · Symmetry of the spectrum of a real signal</b></summary>

**Answer: A, B, D.**

For a real `x(t)`, `X(−jω) = X*(jω)`. So `|X|` is even (A true), `∠X` is odd (B true), `Re X` is **even** (C false) and `Im X` is **odd** (D true).

*Review:* §4.
</details>

<details>
<summary><b>Q9 · The transform of a derivative at DC</b></summary>

**Answer: D.**

`dx/dt ↔ jωX(jω) = jω·2/(1 + ω²)`, which is **0** at `ω = 0`. Directly: `dx/dt = −sgn(t)e^{−|t|}` is odd, so its total area is zero, and the transform at DC is the area. (A) is `X(0) = 2`, forgetting the factor `jω`. (B) is false: `dx/dt` has a jump at `t = 0` but is absolutely integrable, so its transform exists. (C) is a made-up half of `X(0)`.

*Review:* §3.
</details>

<details>
<summary><b>Q10 · Modulation by a cosine</b></summary>

**Answer: 2.**

`y = x cos 50t ↔ ½[X(j(ω − 50)) + X(j(ω + 50))]`, so `Y(j50) = ½[X(0) + X(j100)] = ½[4 + 0] =` **2**. The second term is zero because `X` vanishes beyond `|ω| = 10`.

*Review:* §3, §6.
</details>

<details>
<summary><b>Q11 · Inverse transform of a rectangular spectrum</b></summary>

**Answer: −0.16.**

`x(t) = (1/2π)∫_{−5}^{5}e^{jωt}dω = sin(5t)/(πt)`. At `t = 0.7`: `sin(3.5)/(0.7π) = −0.3508/2.199 = −0.1595 ≈` **−0.16**. (At `t = 0` the value is `5/π`, the height of the main lobe.)

*Review:* §2.
</details>

<details>
<summary><b>Q12 · Convolution becomes a product</b></summary>

**Answer: 0.125.**

`X(jω) = 1/(2 + jω)`, so `Y = X² = 1/(2 + jω)²` (the transform of `te^{−2t}u(t)`). At `ω = 2`: `|Y| = 1/|2 + j2|² = 1/8 =` **0.125**.

*Review:* §3.
</details>

<details>
<summary><b>Q13 · Parseval, with the 2π</b></summary>

**Answer: 28.3.**

The energy is `E = ∫9e^{−2t}dt = 9/2`. Parseval gives `∫|X(jω)|²dω = 2πE = 9π =` **28.3**. (Without the `2π` you would answer 4.5.)

*Review:* §4.
</details>

<details>
<summary><b>Q14 · Energy and bandwidth of a one-sided exponential</b></summary>

**Answer: A, B, C.**

`|X(jω)|² = 1/(4 + ω²)`. **(A) True:** `E = ∫e^{−4t}dt = 1/4`. **(B) True:** the fraction inside `|ω| < W` is `(2/π)arctan(W/2)`, which at `W = 2` is `(2/π)(π/4) = ½`. **(C) True:** `∫|X|²dω = 2πE = π/2`. **(D) False:** `|X| = 1/√(4 + ω²)` is largest at `ω = 0` (value ½), and at `ω = 2` it is 0.354.

*Review:* §4.
</details>

<details>
<summary><b>Q15 · When modulation leaves exactly half the energy</b></summary>

**Answer: C.**

`m = sinc²(t)` has the triangular spectrum `tri(f)`, half-width `B = 1 Hz`. The modulated spectrum is two half-height copies centred on `±f_c`; they are separate only if `2f_c ≥ 2B`, that is `f_c ≥ 1 Hz`. Only then is there no cross term and the energy exactly `E/2`. Computed ratios: **0.811** at `f_c = 0.3 Hz`, **0.527** at `0.7 Hz`, and **0.500** at 1 Hz and at 3 Hz. So (A) is false, and (B) is false too (at 0.7 Hz, which exceeds 0.5 Hz, the ratio is 0.527: separating the copies needs `f_c ≥ B`, not `B/2`). (D) is false: the ratio is already exactly ½ from 1 Hz on.

*Review:* §6.
</details>

<details>
<summary><b>Q16 · Which phase response is distortion-free</b></summary>

**Answer: B.**

`y(t) = 2x(t − 3)` means `H(jω) = 2e^{−j3ω}` in the band: a flat magnitude and a **linear phase** of slope `−3`. (A) shifts the phase of every frequency by the same **angle** instead of the same **time** (it mixes `x` with its Hilbert transform); (C) is a quadratic phase, a group delay `0.3ω` that grows with frequency, so the pulse disperses; (D) is a pure 90° phase shift (a Hilbert transformer). Tested on a Gaussian pulse, the best delayed and scaled copy still misses the outputs of (A), (C) and (D) by 18 %, 10 % and 79 % (rms).

*Review:* §5.
</details>

<details>
<summary><b>Q17 · A sinusoid through an RC filter</b></summary>

**Answer: A.**

`H(j1) = 1/(1 + j) = (1/√2)e^{−j45°}`. The output of a real LTI system for `A cos(ω₀t + φ)` is `A|H(jω₀)|cos(ω₀t + φ + ∠H(jω₀))`, so `y = 4/√2 cos(t − 45°) =` **2.83cos(t − 45°)**. (B) forgets the attenuation; (C) has the phase sign wrong (a low-pass filter makes the output **lag**); (D) uses `|H| = ½`.

*Review:* §5.
</details>

<details>
<summary><b>Q18 · Nyquist rate of a squared signal</b></summary>

**Answer: 1000.**

`x` has components at 100 Hz and 250 Hz. Squaring gives `cos²(200πt)` (200 Hz), `sin²(500πt + 1)` (500 Hz), and the cross term `2cos(200πt)sin(500πt + 1)` (150 Hz and 350 Hz), plus DC. The highest frequency is **500 Hz**, so the Nyquist rate is **1000 Hz**. (The Nyquist rate of `x` itself is 500 Hz; the trap is to forget that squaring doubles the highest frequency, or to add the two tones, `2 × 350 = 700`.)

*Review:* §6, §7.
</details>

<details>
<summary><b>Q19 · The tone you hear after an alias</b></summary>

**Answer: 3.**

`f_alias = |7 − 10·round(0.7)| = |7 − 10| =` **3 kHz**. This lies below the 5 kHz cut-off, so the reconstruction filter passes it: a 3 kHz tone is heard (with its sign inverted if it was a sine), and nothing in the output says it was ever 7 kHz. (The anti-aliasing filter belongs **before** the sampler.)

*Review:* §7.
</details>

<details>
<summary><b>Q20 · The sampling theorem and reconstruction</b></summary>

**Answer: B, D.**

**(A) False.** At exactly `2B` the copies touch, and a component at `B` can be lost: `cos(2πBt + π/2)` is zero at all the sample instants. The theorem needs `f_s > 2B`. **(B) True:** with `f_s > 2B` the copies are separated, and the filter of gain `T` and cut-off between `B` and `f_s − B` keeps only the baseband copy. **(C) False:** the output is `x(t)`, not `x(t − τ)`. The shifted sampling grid gives the images the phases `e^{−jkω_sτ}`, but the baseband copy (`k = 0`) is untouched (this is 2025 Q38). **(D) True:** sampling by an impulse train gives `X_s(jω) = (1/T)ΣX(j(ω − kω_s))`.

*Review:* §7, §8.
</details>
