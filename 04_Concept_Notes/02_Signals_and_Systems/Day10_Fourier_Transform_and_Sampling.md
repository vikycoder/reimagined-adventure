# Day 10 — Signals and Systems IV: The Fourier Transform and Sampling

**Covers:** from the Fourier series to the transform · the two conventions (`ω` and `f`) · existence · the standard pairs (exponentials, rectangle, triangle, Gaussian, sinc, impulse, step, sinusoids, impulse train) · the properties (shift, modulation, scaling, differentiation, integration, multiplication by `t`, duality, convolution, product, area rules) · symmetry of real signals · energy, Parseval and bandwidth · LTI systems in the frequency domain: distortion-free transmission, ideal filters, group delay · modulation and the bandwidth of sums, products and squares · impulse-train sampling, aliasing and the Nyquist rate · ideal and zero-order-hold reconstruction · band-pass sampling
**Matches:** Day 10 of `03_Study_Plans/20_Day_Plan_Networks_Signals_Control.md` (Gate-O-Pedia pp. 3.34 – 3.41 and 3.65 – 3.68)
**Time:** about 6 hours in total
**Companion:** `Day10_Conceptual_Questions.md`, 20 GATE-style conceptual questions with solutions
**Needs from earlier days:** Day 7 (energy, the signal operations), Day 8 §6 (`e^{jωt}` is an eigenfunction of an LTI system, so `H(jω)` exists), Day 9 (Parseval, and the pairing rule "periodic in one domain means discrete in the other").

> **Why this day matters.** I found **fifteen** past questions (**23 marks**) in the papers 2019–2026 that are about the Fourier transform or sampling, at least one in every year: 2019 Q46, 2020 Q52, 2021 Q4, 2022 Q15, 2022 Q23, 2023 Q27, Q28, Q49, Q50, 2024 Q44, Q48, 2025 Q18, Q38, 2026 Q15 and Q46. They fall into four families: **the transform of a given signal** (2022 Q15, 2023 Q28, 2024 Q44, 2025 Q18); **energy and bandwidth** (2020 Q52, 2023 Q27, 2026 Q46); **LTI systems and modulation** (2022 Q23, 2023 Q49, 2024 Q48); and **sampling** (2019 Q46, 2021 Q4, 2023 Q50, 2025 Q38, 2026 Q15). Two of them (2024 Q44 and Q48) were given **marks to all** in the official key, so my answers to those two come from my own derivation. The questions are short, but they punish a missing factor (`1/|a|`, `2π`), a wrong shift inside a scaled argument, and the words "Nyquist frequency".

Every number in this note is re-checked by `tools/verify_day10.py` (171 checks): the transform pairs and properties are compared with numerical integration, Parseval and the energy-bandwidth numbers are checked, the frequency-response and sampling claims are tested on simulated signals (including Poisson summation and the band-pass sampling rule), and the answers to the fifteen past-year questions are checked against the official keys in `02_Previous_Year_Papers/` (for the two marks-to-all questions the verifier checks my derivation instead).

## How to use this note

| Step | What | Time |
|---|---|---|
| 1 | Read §1–§2 (the definition, the standard pairs). **Write the table of pairs from memory** | 50 min |
| 2 | Read §3–§4 (properties, symmetry, energy). **Do Ex 1–Ex 3 with the solution covered** | 70 min |
| 3 | Read §5–§6 (LTI systems in the frequency domain, modulation, the bandwidth of combinations) | 45 min |
| 4 | Read §7–§9 (sampling, aliasing, reconstruction, band-pass sampling) | 55 min |
| 5 | Do §10: the fifteen past-year questions. Try each one from the paper first | 60 min |
| 6 | Do §11 practice, then read §12 (mistakes) | 35 min |
| 7 | Take the **20 conceptual questions** (timed), then copy §13 onto your Signals formula sheet | 45 min |

---

## 1. From the series to the transform

On Day 9 a periodic signal was a sum of harmonics at `kω₀`, `ω₀ = 2π/T₀`. Let the period grow: the spacing `ω₀` shrinks, the lines crowd together, and `T₀c_k` turns into a continuous function `X(jω)`. In the limit the series becomes a pair of integrals:

```
analysis:    X(jω) = ∫_{−∞}^{∞} x(t) e^{−jωt} dt
synthesis:   x(t)  = (1/2π) ∫_{−∞}^{∞} X(jω) e^{jωt} dω
```

- `X(jω)` says how much of the complex exponential `e^{jωt}` is in `x(t)`: the weight of the frequencies between `ω` and `ω + dω` is `X(jω)dω/2π`. `|X|` is the **magnitude spectrum** and `∠X` the **phase spectrum**.
- **Area rules.** `X(0) = ∫x dt` (the area of the signal) and `x(0) = (1/2π)∫X dω` (the area of the spectrum, divided by `2π`).

**Two conventions, one content.** GATE uses both. In ordinary frequency `f` (hertz), with `ω = 2πf`:

```
X(f) = ∫ x(t) e^{−j2πft} dt          x(t) = ∫ X(f) e^{j2πft} df          (no 2π in front of either integral)
```

`X(f)` is `X(jω)` evaluated at `ω = 2πf`. The `1/2π` disappears, and the only place it matters is when you integrate over the spectrum: `∫…dω = 2π∫…df`. 2022 Q15, 2023 Q28 and 2025 Q18 are written in `ω`; 2022 Q23 and 2024 Q44 are written in `f`. (Wikipedia also lists a "unitary" angular convention with `1/√(2π)` in front of both integrals; GATE does not use it.)

**Existence.** The integral converges if `x` is **absolutely integrable**, `∫|x|dt < ∞` (plus finitely many maxima, minima and jumps). Finite-energy signals have a transform as well. Signals that are neither (a constant, a sinusoid, the step) have a transform only in the sense of impulses: `1 ↔ 2πδ(ω)`. A growing exponential `e^{at}u(t)`, `a > 0`, has **no** Fourier transform; that is what the Laplace transform of Day 11 is for.

**A size bound (2025 Q18).** For every `ω`, `|X(jω)| = |∫x e^{−jωt}dt| ≤ ∫|x||e^{−jωt}|dt = ∫|x|dt`. Equality holds at `ω = 0` when `x ≥ 0`. (For an absolutely integrable `x`, also `X(jω) → 0` as `|ω| → ∞`: the Riemann–Lebesgue lemma.)

**The link to Day 9.** A periodic signal has the transform `X(jω) = 2πΣ c_k δ(ω − kω₀)`: an impulse of area `2πc_k` at every harmonic. The building block is `e^{jω₀t} ↔ 2πδ(ω − ω₀)`: a single line at `ω₀`.

---

## 2. The standard pairs

Learn this table; every other transform in the course is built from it with the properties of §3. `rect(t/τ)` is 1 for `|t| < τ/2`; `tri(t) = max(1 − |t|, 0)`.

| `x(t)` | `X(jω)` | Note |
|---|---|---|
| `δ(t)` | `1` | all frequencies equally |
| `1` | `2πδ(ω)` | DC; the dual of the row above |
| `e^{−at}u(t)`, `a > 0` | `1/(a + jω)` | `\|X\| = 1/√(a² + ω²)`, phase `−arctan(ω/a)` |
| `e^{−a\|t\|}`, `a > 0` | `2a/(a² + ω²)` | real and even: the two halves added |
| `t e^{−at}u(t)` | `1/(a + jω)²` | "multiply by `t`" (§3) |
| `rect(t/τ)` | `τ·sin(ωτ/2)/(ωτ/2)` | area `τ`; first null at `ω = 2π/τ` (`f = 1/τ`) |
| `sin(Wt)/(πt)` | `rect(ω/2W)` (1 for `\|ω\| < W`) | the ideal low-pass filter; the dual of the row above |
| `tri(t)` | `(sin(ω/2)/(ω/2))²` | `= rect * rect`; nulls at `ω = 2πk`; never negative |
| `e^{−t²}` | `√π e^{−ω²/4}` | a Gaussian is its own transform shape; `e^{−πt²} ↔ e^{−πf²}` |
| `sgn(t)` | `2/(jω)` | the limit of `sgn(t)e^{−a\|t\|}` as `a → 0` |
| `u(t)` | `πδ(ω) + 1/(jω)` | `u = ½ + ½sgn` |
| `e^{jω₀t}` | `2πδ(ω − ω₀)` | one line |
| `cos ω₀t` | `π[δ(ω − ω₀) + δ(ω + ω₀)]` | two lines of area `π` |
| `sin ω₀t` | `(π/j)[δ(ω − ω₀) − δ(ω + ω₀)]` | |
| `Σ_n δ(t − nT)` | `(2π/T) Σ_k δ(ω − 2πk/T)` | an impulse train is its own transform shape; the heart of sampling (§7) |

![a gallery of transform pairs](figures/d10_pairs.png)

**Derivations worth knowing.** `∫₀^∞e^{−(a+jω)t}dt = 1/(a + jω)`. The two-sided exponential is the sum `1/(a + jω) + 1/(a − jω) = 2a/(a² + ω²)`. The rectangle: `∫_{−τ/2}^{τ/2}e^{−jωt}dt = 2sin(ωτ/2)/ω`. The sinc pair is the rectangle pair read backwards by **duality**: if `x(t) ↔ X(jω)` then `X(t) ↔ 2πx(−ω)`. The Gaussian comes from completing the square, `−t² − jωt = −(t + jω/2)² − ω²/4`, and `∫e^{−y²}dy = √π` (2023 Q28 hands you that integral).

**The time–bandwidth trade-off.** Squeeze a pulse in time and its spectrum spreads: a rectangle of width `T` has height `∝ T` and first null at `2π/T`. A signal that is exactly zero outside a finite interval cannot also be exactly band-limited (a standard theorem, stated here without proof), so a "strictly band-limited" signal, such as `sin(Wt)/(πt)`, lasts for all time.

![rect(t/T) for three widths and their spectra](figures/d10_scaling.png)

**Sinc has two definitions.** In signal processing `sinc(x) = sin(πx)/(πx)` (zeros at the integers; this is what makes `rect(t) ↔ sinc(f)` in `f`). Many GATE questions use `sin x / x` (zeros at multiples of `π`). Always write the argument out.

---

## 3. Properties

With `x(t) ↔ X(jω)` and `y(t) ↔ Y(jω)`:

| Property | Time domain | Frequency domain |
|---|---|---|
| Linearity | `ax + by` | `aX + bY` |
| Time shift | `x(t − t₀)` | `e^{−jωt₀} X(jω)` (magnitude unchanged) |
| Frequency shift | `e^{jω₀t} x(t)` | `X(j(ω − ω₀))` |
| Modulation | `x(t)cos ω₀t` | `½[X(j(ω − ω₀)) + X(j(ω + ω₀))]` |
| Scaling | `x(at)`, `a ≠ 0` | `(1/\|a\|) X(jω/a)` |
| Reversal | `x(−t)` | `X(−jω)` |
| Conjugation | `x*(t)` | `X*(−jω)` |
| Duality | `X(t)` | `2π x(−ω)` |
| Differentiation | `dx/dt` | `jω X(jω)` |
| Integration | `∫_{−∞}^{t} x` | `X(jω)/(jω) + πX(0)δ(ω)` (just `X/(jω)` if `X(0) = 0`) |
| Multiplication by `t` | `t·x(t)` | `j dX/dω` |
| Convolution | `x * y` | `X · Y` |
| Product | `x · y` | `(1/2π) X * Y` |
| Parseval | `∫\|x\|²dt` | `(1/2π)∫\|X\|²dω = ∫\|X(f)\|²df` |

**Reading the table.**
- **Scaling** compresses one domain and stretches the other, and the height moves the opposite way: `x(2t)` is half as wide, its spectrum twice as wide and half as tall. The area rule explains the factor: `∫x(at)dt = (1/|a|)∫x dt`. Use `|a|`; a reversal (`a < 0`) does not change the height.
- **Shift and scale together.** Write `x(at − b) = x(a(t − b/a))`: scale first, then shift by `b/a`, not by `b`.
- **Differentiation** multiplies by `jω`, so it boosts high frequencies and kills DC: the transform of `dx/dt` is 0 at `ω = 0` whenever `x` vanishes at `±∞`. Integration divides by `jω` and needs `X(0) = 0` to avoid the extra impulse.
- **Convolution in time is multiplication in frequency** and the **product in time is `1/2π` times a convolution in frequency**. The `2π` is the price of the `ω` convention (in `f` it is a plain convolution).

**Ex 1 (a scaled, shifted argument).** `y(t) = x(2t − 4) = x(2(t − 2))`. Scale first: `x(2t) ↔ ½X(jω/2)`. Then delay by 2: `Y(jω) = ½X(jω/2)e^{−j2ω}`, **not** `e^{−j4ω}`.

**Ex 2 (the triangle without integrating).** `d²tri/dt² = δ(t + 1) − 2δ(t) + δ(t − 1) ↔ e^{jω} − 2 + e^{−jω} = −4sin²(ω/2)`. Dividing by `(jω)² = −ω²` gives `tri ↔ 4sin²(ω/2)/ω² = (sin(ω/2)/(ω/2))²`, as in the table.

**Ex 3 (two routes to the same answer).** `te^{−t²}`: by multiplication by `t`, `j d/dω[√π e^{−ω²/4}] = −j(√π/2)ωe^{−ω²/4}`. By differentiation, `te^{−t²} = −½ d/dt e^{−t²}` gives `−½·jω·√π e^{−ω²/4}`, the same. Likewise `te^{−t}u(t) ↔ j d/dω[1/(1 + jω)] = 1/(1 + jω)²`.

**Ex 4 (a product of two equal shapes).** `1/(1 + t²) ↔ πe^{−|ω|}` (duality applied to `e^{−|t|} ↔ 2/(1 + ω²)`). For the square, the product rule gives `1/(1 + t²)² ↔ (1/2π)(πe^{−|ω|}) * (πe^{−|ω|}) = (π/2)(1 + |ω|)e^{−|ω|}`, because `e^{−|ω|} * e^{−|ω|} = (1 + |ω|)e^{−|ω|}`.

---

## 4. Symmetry, energy and bandwidth

**Symmetry of a real signal.** For real `x(t)`: `X(−jω) = X*(jω)`, so `|X|` and `Re X` are **even** in `ω`, and `∠X` and `Im X` are **odd**.

| `x(t)` (real) | `X(jω)` |
|---|---|
| even | real and even |
| odd | purely imaginary and odd |
| neither | complex, with the conjugate symmetry above |

A shift adds a linear phase and leaves `|X|` alone. Use symmetry to eliminate options: in 2022 Q15, `x = t/(1 + t²)²` is real and odd, so `X` must be imaginary and odd, and only one option qualifies.

**Energy and Parseval.** `E = ∫|x|²dt = (1/2π)∫|X(jω)|²dω = ∫|X(f)|²df`. The function `|X(jω)|²` is the **energy spectral density**: the energy in a band is the integral of `|X|²` over the band **and its mirror image**, divided by `2π`. Two facts you will use: a shift does not change the energy, and `∫|X(ω)|²dω = 2πE` (2020 Q52).

**Bandwidth has several meanings.** *Absolute* (the spectrum is exactly zero beyond `B`; "strictly band-limited", 2023 Q27), *null-to-null* (the first null of a pulse spectrum, `1/τ` for a rectangle of width `τ`), *3 dB*, and *energy* (`B` contains a stated fraction of the energy, 2026 Q46). For the one-sided exponential `x = e^{−at}u(t)`:

```
E = 1/(2a),      |X|² = 1/(a² + ω²),      fraction of the energy in |ω| < W  =  (2/π) arctan(W/a)
90 % of the energy:  W = a·tan(0.45π)  = 6.314 a          99 % of the energy:  W = a·tan(0.495π) = 63.66 a
```

The tail falls only as `1/ω²`, so each extra "9" costs a factor of about 10 in bandwidth. (With `a = 1`: the 90 % bandwidth is `6.31 rad/s = 1.005 Hz`.)

---

## 5. LTI systems in the frequency domain

From Day 8, `y = x * h` and `e^{jωt} → H(jω)e^{jωt}`. In the frequency domain:

```
Y(jω) = X(jω) H(jω),      H(jω) = ∫ h(t) e^{−jωt} dt
A cos(ω₀t + φ)  →  A |H(jω₀)| cos(ω₀t + φ + ∠H(jω₀))        (real h)
energy spectrum:  |Y|² = |H|²|X|²;      random input: S_y(f) = |H(f)|² S_x(f)
```

**Distortion-free transmission.** The output is a scaled, delayed copy, `y(t) = K x(t − t₀)`, exactly when

```
H(jω) = K e^{−jωt₀}:     constant magnitude   AND   linear phase ∠H = −ωt₀
```

For inputs band-limited to `|ω| ≤ α` it is enough that this holds for `|ω| ≤ α`. **Group delay** `τ_g = −d∠H/dω` and **phase delay** `−∠H/ω` are both `t₀` for a distortion-free system; otherwise the frequency components arrive at different times. For `H = 1/(1 + jω)`, `τ_g = 1/(1 + ω²)`, which is 0.5 s at `ω = 1` while the phase delay is 0.785 s. The trap of 2022 Q23: **a flat magnitude alone is not a pure delay**; the phase must be linear too.

**Ideal filters.** The ideal low-pass filter `H = rect(ω/2W)` has `h(t) = sin(Wt)/(πt)`, which is non-zero for `t < 0`: it is **non-causal** and can only be approximated (Day 13). A band-pass filter of the form `h(t) = g(t)cos(ω_c t + θ)`, with `g` a low-pass impulse response of cut-off `W`, has

```
H(jω) = ½[ e^{jθ} G(j(ω − ω_c)) + e^{−jθ} G(j(ω + ω_c)) ]
```

so its pass-bands are `ω_c − W < |ω| < ω_c + W` with **gain ½** (not 1) and phase `θ` at positive frequencies. This is the key to 2023 Q49 and 2024 Q48.

**Ex 5 (RC filter).** `H(jω) = 1/(1 + jω)`. The input `4cos t` comes out as `4|H(j1)|cos(t + ∠H(j1)) = 2.83cos(t − 45°)`.

---

## 6. Modulation, and the bandwidth of combinations

**Modulation.** Multiplying by `cos ω_c t` copies the spectrum to `±ω_c` at half the height. If `X` is confined to `|ω| ≤ B`, the result occupies `ω_c − B ≤ |ω| ≤ ω_c + B`: width `2B`, highest frequency `ω_c + B`.

![a spectrum, its modulated version, and the spectrum of a product](figures/d10_modulation.png)

**Energy of a modulated signal.** Each copy has amplitude `½`, hence energy `¼E`. If the copies do **not overlap** there is no cross term and `m(t)cos ω_c t` has energy `¼E + ¼E =` **`E/2`** (2023 Q27, where `ω_c = 10B`). If `ω_c < B` the copies overlap and the cross term is not zero. The check: `m(t) = sinc²(t)` (band-limited to 1 Hz) gives the energy ratios 0.811, 0.527, 0.500 and 0.500 for `f_c = 0.3, 0.7, 1, 3 Hz`.

**The bandwidth rules** (`B` is the highest frequency, in the same units throughout; Gate-O-Pedia p. 3.66 lists the same rules for sinc signals):

| Signal | Highest frequency |
|---|---|
| `x + y` | `max(B_x, B_y)` |
| `x · y` (product) | `B_x + B_y` (convolution of the spectra adds the widths) |
| `x²` | `2B` |
| `x * h` | `min(B_x, B_h)` (product of the spectra) |
| `x(at)` | `\|a\|B` |
| `x(t − t₀)`, `dx/dt`, `∫x` | `B` (unchanged) |
| `x(t)cos ω_c t` | `ω_c + B` |

**Ex 6.** `x(t)` is band-limited to 10 kHz. `x(1 + t/2) = x((t + 2)/2)` is `x` stretched by 2 (and delayed), so its band is 5 kHz; the delay is irrelevant. The product `x(t)x(1 + t/2)` therefore reaches `10 + 5 = 15 kHz`: this is 2021 Q4.

---

## 7. Sampling

**The model.** Ideal sampling multiplies by an impulse train, `x_s(t) = x(t)Σδ(t − nT) = Σ x(nT)δ(t − nT)`, with `ω_s = 2π/T`. The impulse train's transform is `(2π/T)Σδ(ω − kω_s)` (§2), and the product rule gives

```
X_s(jω) = (1/T) Σ_{k=−∞}^{∞} X(j(ω − kω_s))
```

**Sampling in time makes the spectrum periodic** (the pairing rule of Day 9 §9): copies of `X/T` centred on every multiple of `ω_s`.

![replica spectra for fs = 3B, 2B and 1.4B](figures/d10_sampling_spectra.png)

**The sampling theorem.** Let `x(t)` be band-limited to `B` hertz. If `f_s > 2B` the copies are separated (the gap is `f_s − 2B`), and an ideal low-pass filter with gain `T` and a cut-off between `B` and `f_s − B` returns `x(t)` exactly. The critical value `2B` is called the **Nyquist rate**.

- **The boundary case needs the strict inequality.** At `f_s = 2B` the copies touch, and a component at exactly `B` is lost or distorted: `cos(2πBt + π/2)` is zero at every sample instant `t = n/(2B)`, while `cos(2πBt)` gives the samples `(−1)ⁿ`.
- **Words.** The *Nyquist rate* is `2B`, a property of the signal. The *Nyquist frequency* is usually `f_s/2`, a property of the sampler. GATE is loose: in 2019 Q46 "1.2 times the Nyquist frequency" means 1.2 times the Nyquist **rate**. Read for the meaning.

**Aliasing.** If `f_s < 2B` the copies overlap and a component at `f` is indistinguishable from the components at `f ± kf_s`. Its apparent (alias) frequency in `[0, f_s/2]` is

```
f_alias = | f − f_s · round(f/f_s) |          (fs = 100 Hz: 70 → 30, 130 → 30, 60 → 40, 140 → 40)
```

A cosine keeps its amplitude and its phase changes sign (`cos(2πft + φ)` becomes `cos(2πf_a t − φ)` when `f` lies between `f_s/2` and `f_s`); a sine changes sign. Once two tones share samples, **no later processing can separate them**. The cure is an analog **anti-aliasing filter before the sampler**.

![two tones with one set of samples, and the folding diagram](figures/d10_aliasing.png)

**The procedure for a GATE question.** (1) Find the **highest frequency** in the signal with the rules of §6 (for a modulated signal it is `ω_c + B`). (2) The Nyquist rate is twice that, in the units asked (rad/s or Hz: `32π×10³ rad/s = 16 kHz`). (3) If a sampling rate is given, fold each tone with the alias formula.

**Sampling with a pulse train.** A rectangular pulse train with Fourier-series coefficients `c_n` (Day 9) gives `X_s(ω) = Σ c_n X(ω − nω_s)`: the copies are weighted by `c_n` instead of `1/T`, and the baseband copy by `c₀`, the duty cycle.

---

## 8. Reconstruction

**Ideal reconstruction.** The ideal low-pass filter with gain `T` and cut-off `f_s/2` has `h(t) = T·sin(πt/T)/(πt) = sinc(t/T)`, and gives the **Whittaker–Shannon interpolation**

```
x(t) = Σ_n x(nT) sinc((t − nT)/T),        sinc(u) = sin(πu)/(πu)
```

Every sample contributes one sinc that is 1 at its own instant and 0 at all the others, so the sum passes through every sample.

**Samples at shifted instants (2025 Q38).** If the samples are taken at `t = τ + nT`, the impulse train becomes `p(t − τ)` with transform `e^{−jωτ}(2π/T)Σδ(ω − kω_s) = (2π/T)Σe^{−jkω_sτ}δ(ω − kω_s)`, so

```
Y(jω) = (1/T) Σ_k e^{−jkω_sτ} X(j(ω − kω_s))
```

Only the **images** pick up phases `e^{−jkω_sτ}`. The `k = 0` copy is untouched, so the ideal low-pass filter (gain `T`, cut-off `ω_c`) returns `f(t)`, not `f(t − τ)`, provided `ω_s > 2ω_c`, that is `T < π/ω_c`. The samples are samples of the same signal; only their positions moved.

**Zero-order hold (a real DAC).** Holding each sample for `T` is filtering by `h(t) = rect((t − T/2)/T)`:

```
H_ZOH(jω) = T · sin(ωT/2)/(ωT/2) · e^{−jωT/2}      |H| = T|sinc(f/f_s)|,   a delay of T/2
```

Two defects: a **droop** inside the band (at `f = f_s/2` the gain is `2/π = 0.637`, −3.92 dB) and **images** that are attenuated, with nulls at multiples of `f_s`, but not removed. A smoothing (reconstruction) filter follows, often with a `1/sinc` equaliser; this is the sample-and-hold and DAC of Digital Electronics Day 11.

![sinc interpolation, a zero-order hold, and the hold's frequency response](figures/d10_reconstruction.png)

---

## 9. Band-pass sampling

A band-pass signal occupying `f_L ≤ |f| ≤ f_H`, with `B = f_H − f_L`, can be sampled far below `2f_H`. The shifted copies do not overlap exactly when some integer `k`, `1 ≤ k ≤ ⌊f_H/B⌋`, satisfies

```
2 f_H / k   ≤   f_s   ≤   2 f_L / (k − 1)          (k = 1: no upper limit, the ordinary rule f_s ≥ 2 f_H)
```

The smallest rate is `f_s = 2f_H/⌊f_H/B⌋` (never below `2B`). **Example** (`20–25 MHz`, `B = 5`, `⌊25/5⌋ = 5`): `k = 5` gives exactly 10 MHz; `k = 4` gives 12.5–13.33 MHz; `k = 3`, 16.67–20 MHz; `k = 2`, 25–40 MHz; `k = 1`, at least 50 MHz. A rate of 9 or 10.5 MHz fails. Unless a question asks for band-pass sampling explicitly, "the Nyquist rate" still means **twice the highest frequency** (the handbook also quotes `2f_H`).

---

## 10. Past-year questions (all solved, all consistent with the official keys)

Papers and keys: `02_Previous_Year_Papers/<year>/`. **Try each question from the paper first.**

| # | Question | Marks | Official answer | Concept it tests |
|---|---|---|---|---|
| 1 | 2019 Q46 (NAT) | 2 | 11.80 to 11.82 | Highest frequency of an AM wave; Nyquist rate; bit rate |
| 2 | 2020 Q52 (NAT) | 2 | 58.50 to 58.80 | Parseval: `∫\|X(ω)\|²dω = 2πE` |
| 3 | 2021 Q4 (MCQ) | 1 | B | Bandwidth of a product; time scaling |
| 4 | 2022 Q15 (MCQ) | 1 | A | Transform of `t/(1 + t²)²` (duality, differentiation, symmetry) |
| 5 | 2022 Q23 (MCQ) | 1 | C | A flat magnitude is not a pure delay; PSD through a filter |
| 6 | 2023 Q27 (MCQ) | 1 | B | Energy of a modulated band-limited signal |
| 7 | 2023 Q28 (MCQ) | 1 | C | Transform of `e^{−t²}` |
| 8 | 2023 Q49 (MCQ) | 2 | A | A sinusoid through a band-pass filter given by `h(t)` |
| 9 | 2023 Q50 (MCQ) | 2 | D | Nyquist rate of a sum of modulated signals |
| 10 | 2024 Q44 (MCQ) | 2 | marks to all (derived: B) | Scaling, shift and sign of a drawn signal |
| 11 | 2024 Q48 (MCQ) | 2 | marks to all (derived: A and C) | A sampled sinusoid through a band-pass filter |
| 12 | 2025 Q18 (MCQ) | 1 | A | `\|F(ω)\| ≤ ∫\|f\|dt` |
| 13 | 2025 Q38 (MCQ) | 2 | A | Samples at shifted instants, ideal reconstruction |
| 14 | 2026 Q15 (MCQ) | 1 | D | Aliasing: two tones with identical samples |
| 15 | 2026 Q46 (MCQ) | 2 | B | The 99 % energy bandwidth of `e^{−2t}u(t)` |

Related questions that belong elsewhere: sampling, quantization and modulation questions of the Communications syllabus (2019 Q22, 2020 Q42 and Q47, 2021 Q23, 2022 Q51, 2025 Q28, 2026 Q57), for which this repository has no material yet.

### 2019 Q46: bit rate of a digitised AM signal
A voice signal `m(t)` occupies 5 kHz to 15 kHz. It is amplitude-modulated, `f(t) = A(1 + m(t))cos 2πf_c t` with `f_c = 600 kHz`, and then digitised: sampled at 1.2 times the Nyquist frequency, quantized with a 256-level quantizer and binary coded with the minimum number of bits `K`. Find the bit rate in Mb/s.

The highest frequency of the AM wave is the carrier **plus the sideband**, `600 + 15 = 615 kHz`. The Nyquist rate is `2 × 615 = 1230 kHz`; "1.2 times" that is `1.476 MHz`. A 256-level quantizer needs `K = log₂256 = 8` bits per sample, so

`bit rate = 1.476 × 10⁶ × 8 =` **11.808 Mb/s**.

(The traps: using the carrier alone, `2 × 600 × 1.2 × 8 = 11.52`, or the message band. The lower edge, 5 kHz, is irrelevant because the question says to sample at a multiple of the Nyquist rate; it does not ask for band-pass sampling.)

### 2020 Q52: Parseval for a drawn pulse
`X(ω)` is the Fourier transform of the pulse `x(t)` in the figure. Find `∫|X(ω)|²dω` (two decimal places).

![2020 q52](figures/d10_pyq_2020q52.png)

I read the pulse from the scanned figure as the piecewise-linear curve through `(−1, 0)`, `(0, 1)`, `(1, 3)`, `(2, 1)`, `(3, 0)` (my reading; the result falls inside the official range, which supports it). By Parseval, `∫|X(ω)|²dω = 2π∫x²dt`. A linear segment from `a` to `b` of duration `d` has `∫x² = d(a² + ab + b²)/3`, so the four segments give `1/3 + 13/3 + 13/3 + 1/3 = 28/3`. Then

`∫|X|²dω = 2π × 28/3 =` **58.64**.

(Forgetting the `2π`, which comes from the `ω` convention, gives 9.33.)

### 2021 Q4: Nyquist rate of a product
A real baseband signal `x(t)` is band-limited to 10 kHz. The Nyquist rate of `y(t) = x(t)x(1 + t/2)` is (A) 15 kHz, (B) 30 kHz, (C) 60 kHz, (D) 20 kHz.

`x(1 + t/2)` is `x` stretched by a factor 2 in time, so its bandwidth is 5 kHz (the delay changes nothing). The spectrum of a product is the convolution of the spectra, so the widths add: `10 + 5 = 15 kHz`. The Nyquist rate is `2 × 15 =` **30 kHz**: **option (B)**. (The slips: 15 kHz is the bandwidth of `y`, not the rate; 20 kHz is the Nyquist rate of `x` itself; 60 kHz comes from scaling the wrong way, taking `x(1 + t/2)` as a compression to 20 kHz, so the product would reach 30 kHz.)

### 2022 Q15: the transform of `t/(1 + t²)²`
The Fourier transform of `x(t) = t/(1 + t²)²` is (A) `(π/2j)ω e^{−|ω|}`, (B) `(π/2)ω e^{−|ω|}`, (C) `(π/2j)e^{−|ω|}`, (D) `(π/2)e^{−|ω|}`.

Use duality on `e^{−|t|} ↔ 2/(1 + ω²)` to get `1/(1 + t²) ↔ πe^{−|ω|}`. Since `d/dt(1 + t²)^{−1} = −2t/(1 + t²)²`, we have `x(t) = −½ d/dt[1/(1 + t²)]`, so

`X(jω) = −½ · jω · πe^{−|ω|} = (π/2j) ω e^{−|ω|}` (because `−j = 1/j`): **option (A)**.

A symmetry check gives the same: `x` is real and odd, so `X` must be imaginary and odd. (B) and (D) are real, and (C) has no factor `ω`, so it is even. The verifier inverts all four options numerically.

### 2022 Q23: a flat magnitude is not a pure delay
The magnitude `|H(f)|` of an LTI system is 1 for `−α ≤ f ≤ α` and 0 elsewhere (figure in the paper). **Statement I:** the system is necessarily a pure delay for inputs band-limited to `−α ≤ f ≤ α`. **Statement II:** for any wide-sense stationary input with PSD `S_x(f)`, the output PSD obeys `S_y(f) = S_x(f)` for `−α ≤ f ≤ α`.

![2022 q23](figures/d10_pyq_2022q23.png)

**I is false.** A pure delay needs `|H| = K` **and a linear phase** (§5). The question gives the magnitude only; the phase could be anything, for example `−0.05ω|ω|`, which has the same magnitude but distorts the pulse (centre panel of the figure). **II is true:** `S_y = |H|²S_x = S_x` wherever `|H| = 1`. So I is incorrect and II is correct: **option (C)**.

### 2023 Q27: energy of a modulated signal
`m(t)` is strictly band-limited with bandwidth `B` and energy `E`. With `ω₀ = 10B`, the energy of `m(t)cos ω₀t` is (A) `E/4`, (B) `E/2`, (C) `E`, (D) `2E`.

`m cos ω₀t ↔ ½[M(ω − ω₀) + M(ω + ω₀)]`. Because `ω₀ = 10B > B`, the two copies do not overlap, so there is no cross term. By Parseval the energy is `(1/2π)·(¼)(2πE + 2πE) = E/2`: **option (B)**. (Equivalently `m²cos² = m²/2 + (m²/2)cos 2ω₀t`, and the second term integrates to zero because `m²` has bandwidth `2B < 2ω₀`.)

### 2023 Q28: the transform of `e^{−t²}`
The transform of `x(t) = e^{−t²}` is to be chosen from four options, with the hint `∫e^{−y²}dy = √π`.

`X(ω) = ∫e^{−t²}e^{−jωt}dt`. Complete the square, `−t² − jωt = −(t + jω/2)² − ω²/4`, so `X(ω) = e^{−ω²/4}∫e^{−(t + jω/2)²}dt = √π e^{−ω²/4}`: **option (C)**. (The other options differ in the constant or in the exponent, for instance `e^{−ω²/2}`.)

### 2023 Q49: a sinusoid through a band-pass filter
`x(t) = 10cos(10.5Wt)` is applied to an LTI system with `h(t) = π(sin Wt/(πt))²cos(10Wt)`. The output is (A) `(15W/4)cos(10.5Wt)`, (B) `(15W/2)cos(10.5Wt)`, (C) `(15W/8)cos(10.5Wt)`, (D) `15W cos(10.5Wt)`.

`sin(Wt)/(πt) ↔ rect(ω/2W)`. The transform of its **square** is `(1/2π)` times the convolution of two rectangles, `(2W − |ω|)/(2π)` for `|ω| < 2W`. With the factor `π` in `h`, `g(t) = π(sin Wt/(πt))² ↔ G(ω) = W − |ω|/2`, a triangle of height `W` and half-width `2W`. Then `h = g(t)cos 10Wt` gives `H(ω) = ½[G(ω − 10W) + G(ω + 10W)]`, a band-pass filter centred on `10W`. At the input frequency:

`H(10.5W) = ½G(0.5W) = ½(W − 0.25W) = 3W/8` (real and positive).

The output is `10 × 3W/8 cos(10.5Wt) =` **(15W/4)cos(10.5Wt)**: **option (A)**. (Without the factor `π` the answer would be `15W/4π`, which is not an option; the factor is there.)

### 2023 Q50: Nyquist rate of a sum of modulated signals
`x₁(t)` and `x₂(t)` are band-limited to `B = 4π×10³ rad/s`. In the figure, `x₁` is multiplied by `cos(4π×10³t)`, `x₂` by `cos(12π×10³t)`, and the two products are added to form `y(t)`. Find the Nyquist sampling frequency of `y(t)` in rad/s.

![2023 q50](figures/d10_pyq_2023q50.png)

`x₁cos(4π×10³t)` occupies `0` to `8π×10³`, and `x₂cos(12π×10³t)` occupies `8π×10³` to `16π×10³` rad/s (the carrier plus the bandwidth, §6). A sum reaches the larger of the two, `16π×10³ rad/s`, so the Nyquist rate is `2 × 16π×10³ =` **32π×10³ rad/s**: **option (D)**. (8π×10³ is just `2B`, the Nyquist rate of an unmodulated `x₁`; 40π×10³ and 20π×10³ come from adding `B` a second time to the highest frequency, with and without the final factor 2.)

### 2024 Q44: scaling, shift and sign (marks to all in the official key)
`x(t)` is an inverted triangle on `[−1, 0]` with apex `−1` (the label on the apex is printed as "0.5" with no minus sign, but the apex is drawn halfway between −1 and 0, i.e. at `t = −0.5`). `y(t)` is the triangle on `[−2, 2]` with apex 1. If `X(f)` is the transform of `x(t)`, then `Y(f)` is (A) `−4X(4f)e^{−jπf}`, (B) `−4X(4f)e^{−j4πf}`, (C) `−¼X(f/4)e^{−jπf}`, (D) `−¼X(f/4)e^{−j4πf}`.

![2024 q44](figures/d10_pyq_2024q44.png)

`y` is four times as wide as `x` (the base grows from 1 to 4), so first stretch: `x(t/4)` has base `[−4, 0]` and its apex at `t = −2`. To move the apex to `t = 0` delay by 2: `x((t − 2)/4)` has base `[−2, 2]` and apex `−1` at `t = 0`. It is still inverted, so `y(t) = −x((t − 2)/4)`. With `x(t/4) ↔ 4X(4f)` and a delay of 2 giving `e^{−j2πf·2} = e^{−j4πf}`:

`Y(f) = −4X(4f)e^{−j4πf}`: **option (B)**. (C) and (D) stretch the spectrum in the wrong direction (that is `x(4t)`), and (A) delays by `½` instead of 2.

The official key is **MTA (marks to all)**. The figure as printed is not fully self-consistent (the apex label has lost its minus sign), which is a plausible reason, but the key gives none. My answer is (B), derived from the drawing.

### 2024 Q48: a sampled sinusoid through a band-pass filter (marks to all in the official key)
`x(t) = 2cos(8πt + π/3)` is sampled at 15 Hz. The sampled signal `x_s(t)` is passed through an LTI system with `h(t) = (sin 2πt/(πt))cos(38πt − π/2)`. The output is (A) `15sin(38πt + π/3)`, (B) `15sin(38πt − π/3)`, (C) `15cos(38πt − π/6)`, (D) `15cos(38πt + π/6)`.

![2024 q48](figures/d10_pyq_2024q48.png)

1. `x` has lines at `±4 Hz` with weights `e^{±jπ/3}`. Impulse sampling at 15 Hz repeats them at `±4 + 15m Hz`, each multiplied by `f_s = 15`.
2. `h(t) = g(t)cos(38πt − π/2)` with `g = sin(2πt)/(πt)` (low-pass, cut-off 1 Hz, gain 1). By §5, `H(f) = ½[G(f − 19)e^{−jπ/2} + G(f + 19)e^{jπ/2}]`: pass-bands `18–20 Hz` and `−20…−18 Hz`, gain **½**, and `H(19) = −j/2`.
3. The lines of `x_s` inside the pass-band: `19 = 4 + 15` (weight `15e^{jπ/3}`) and `−19 = −4 − 15`. The output is `2Re{15e^{jπ/3}·(−j/2)·e^{j38πt}} = 15cos(38πt + π/3 − π/2) =` **15cos(38πt − π/6)**: option (C).

Since `sin(38πt + π/3) = cos(38πt + π/3 − π/2) = cos(38πt − π/6)`, **option (A) is the same signal**: two options are correct, which is a likely reason for the marks-to-all key (the key gives none). (B) and (D) are different signals. My answer: (A) and (C).

### 2025 Q18: a bound on the transform
For a real `f(t)` with transform `F(ω)`, which is always true? (A) `|F(ω)| ≤ ∫|f|dt`, (B) `|F(ω)| > ∫|f|dt`, (C) `|F(ω)| ≤ ∫f dt`, (D) `|F(ω)| ≥ ∫f dt`.

**(A) is true** by the bound of §1: `|∫f e^{−jωt}dt| ≤ ∫|f|dt`. **(B) is false:** at `ω = 0` with `f ≥ 0` equality holds (`e^{−t²}`: `F(0) = √π = ∫f`), so it is not strictly greater. **(C) is false:** `f = te^{−t²}` has `∫f dt = 0` but `|F(1)| = 0.69 > 0`. **(D) is false:** for `e^{−t²}`, `|F(2)| = 0.65 < ∫f = 1.77`. **Option (A).**

### 2025 Q38: samples at shifted instants
`f(t)` has a transform that vanishes outside `[−ω_c, ω_c]`. It is sampled as `y(t) = f(t)p(t)` with `p(t) = Σδ(t − τ − nT_s)`, `τ > 0`, and `y` goes through the ideal low-pass filter `h(t) = T_s sin(ω_ct)/(πt)` (cut-off `ω_c`, gain `T_s`). The output is (A) `f(t)` if `T_s < π/ω_c`, (B) `f(t − τ)` if `T_s < π/ω_c`, (C) `f(t − τ)` if `T_s < 2π/ω_c`, (D) `T_sf(t)` if `T_s < 2π/ω_c`.

By §8, `Y(jω) = (1/T_s)Σ_k e^{−jkω_sτ}F(j(ω − kω_s))`. Only the images carry the phases. If `ω_s > 2ω_c` the `k = 0` copy `F(jω)/T_s` is alone inside the filter's pass-band, and the gain `T_s` restores `F(jω)`: the output is **`f(t)`**, with no delay. The condition `ω_s > 2ω_c` is `2π/T_s > 2ω_c`, that is `T_s < π/ω_c`. With `T_s < 2π/ω_c` the rate is only above `ω_c`, so the copies overlap (aliasing), which rules out (C) and (D). **Option (A).**

### 2026 Q15: two tones, one set of samples
`x₁(t) = cos(20πt)` and `x₂(t) = cos(100πt)` (`t ≥ 0`) are sampled at `F_s = 40 Hz`; the first ten samples are compared. Which is true? (A) the first three samples of `x₁` are all greater than those of `x₂`; (B) the last three samples of `x₁` are all greater; (C) all samples of `x₂` are greater than those of `x₁`; (D) the fourth to seventh samples of `x₁` are equal to those of `x₂`.

The tones are 10 Hz and 50 Hz, and `50 − 10 = 40 = F_s`: they **alias onto each other**. Explicitly, `x₂(n/40) = cos(2.5πn) = cos(0.5πn + 2πn) = cos(0.5πn) = x₁(n/40)`: **all ten samples are identical** (1, 0, −1, 0, 1, 0, −1, 0, 1, 0). So (A), (B) and (C), each of which needs a strict inequality, are false, and (D) is true. **Option (D).**

### 2026 Q46: the 99 % energy bandwidth
For the real baseband signal `x(t) = e^{−2t}`, `t ≥ 0`, 99 % of the energy lies within `B` Hz. Which is true? (A) `B > 1 kHz`; (B) `63/π Hz < B < 64/π Hz`; (C) `126/π Hz < B < 128/π Hz`; (D) `B < 1 Hz`.

![2026 q46](figures/d10_pyq_2026q46.png)

`X(jω) = 1/(2 + jω)`, `|X|² = 1/(4 + ω²)`, and the energy is `E = 1/4`. By §4 the fraction inside `|ω| < W` is `(2/π)arctan(W/2)`. Setting it to 0.99 gives `W = 2tan(0.495π) = 2 × 63.66 = 127.3 rad/s`, so

`B = W/2π = 20.26 Hz`, which lies between `63/π = 20.05` and `64/π = 20.37`: **option (B)**. (The common slips: leaving the answer in rad/s, 127.3, which matches none of the options, or dividing `W` by `π` instead of `2π`, which gives 40.5 Hz and lands in option (C).)

---

## 11. Practice (answers at the end of this section)

**P1 · A transform.** `x(t) = e^{−t}u(t) − e^{−3t}u(t)`. Find `X(jω)`, then `|X(j2)|` and `∠X(j2)`.

**P2 · Scaling and shift.** `y(t) = rect(2t − 3)`, where `rect` is 1 for `|t| < ½`. Find `Y(jω)`, `Y(0)`, the first null, and the slope of the phase.

**P3 · Energy bandwidth.** `x(t) = e^{−t}u(t)`. (a) Find the energy. (b) What fraction of it lies in `|f| < 1 Hz`? (c) Find the bandwidth `W` in rad/s that contains 90 %.

**P4 · Bandwidth of combinations.** `x(t) = sinc²(t)` (with `sinc(t) = sin(πt)/(πt)`), whose spectrum is `tri(f)`, band-limited to 1 Hz. (a) Find the Nyquist rate of `y(t) = x(t)cos(2π·10t)`. (b) What fraction of the energy of `x` does `y` have? (c) Find the Nyquist rate of `x²(t)`.

**P5 · Aliasing.** `x(t) = cos(2π·60t) + cos(2π·140t)` is sampled at 100 Hz. (a) Write `x[n]`. (b) An ideal reconstruction filter with cut-off 50 Hz follows: what does it output? (c) If `f_s` were 90 Hz, where would the 60 Hz tone appear?

**P6 · The reconstruction filter.** A signal band-limited to 3 kHz is sampled at 8 kHz. (a) Between which cut-offs must an ideal reconstruction filter lie? (b) An interfering tone at 5.5 kHz and another at 6 kHz arrive at the sampler unfiltered: where do they appear, and what does that say about the anti-aliasing filter?

<details>
<summary><b>Answers</b></summary>

- **P1:** `X = 1/(1 + jω) − 1/(3 + jω) = 2/((1 + jω)(3 + jω))`. At `ω = 2`: `|X| = 2/(√5·√13) = 2/√65 =` **0.248**, and `∠X = −(arctan 2 + arctan(2/3)) = −(63.43° + 33.69°) =` **−97.1°**.
- **P2:** `y(t) = rect(2(t − 1.5))`. Scale: `rect(2t) ↔ ½sin(ω/4)/(ω/4)`; delay 1.5 s: `Y(jω) = ½·sin(ω/4)/(ω/4)·e^{−j1.5ω}`. `Y(0) =` **1/2** (the area), the first null is at `ω/4 = π`, that is **ω = 4π = 12.57 rad/s**, and the phase slope is **−1.5** (a delay of 1.5 s, apart from the `π` jumps at the nulls).
- **P3:** (a) `E = ∫e^{−2t}dt =` **1/2**. (b) `f = 1 Hz` is `ω = 2π`, so the fraction is `(2/π)arctan(2π) =` **0.8995**. (c) `(2/π)arctan W = 0.9` gives `W = tan(0.45π) =` **6.314 rad/s** (1.005 Hz).
- **P4:** (a) `y` occupies `9 ≤ |f| ≤ 11 Hz`; the highest frequency is 11 Hz, so the Nyquist rate is **22 Hz**. (Because `y` is a band-pass signal, a rate such as 4.45 Hz would also work, §9, but "the Nyquist rate" means 22 Hz.) (b) The copies at ±10 Hz do not overlap (`10 ≥ 1`), so the energy is **½** that of `x`. (c) `x²` has spectrum `tri * tri`, which reaches 2 Hz, so the Nyquist rate is **4 Hz**.
- **P5:** (a) `cos(2π·60n/100) = cos(1.2πn) = cos(0.8πn)` and `cos(2π·140n/100) = cos(2.8πn) = cos(0.8πn)`, so `x[n] =` **2cos(0.8πn)**. (b) `0.8π = 2π·40/100`: the filter outputs **2cos(2π·40t)**, a 40 Hz tone of amplitude 2, although neither input tone was at 40 Hz. (c) At 90 Hz, 60 Hz folds to `|60 − 90| =` **30 Hz**.
- **P6:** (a) The copies are centred on multiples of 8 kHz, so the pass-band must contain 0–3 kHz and the stop-band must start below `8 − 3 = 5 kHz`: a cut-off **between 3 kHz and 5 kHz**. (b) 5.5 kHz appears at `|5.5 − 8| =` **2.5 kHz** and 6 kHz at **2 kHz**, both **inside** the signal band, where no later filter can remove them. The anti-aliasing filter must remove everything above about 5 kHz *before* the sampler.
</details>

---

## 12. The mistakes that cost marks (checklist)

1. **Scaling without the `1/|a|`**, or scaling the wrong way (`X(aω)` instead of `X(ω/a)`); using `a` instead of `|a|` when `a < 0`.
2. **Shifting by `b` in `x(at − b)`.** The delay is `b/a`. Scale first, then shift (Ex 1, 2024 Q44).
3. **Losing the `2π`.** `∫|X(ω)|²dω = 2πE` (2020 Q52: 58.64, not 9.33), and `x(0) = (1/2π)∫X dω`. In `f` there is no `2π`.
4. **Taking a flat magnitude for a pure delay.** You also need a linear phase (2022 Q23).
5. **"Nyquist frequency" versus "Nyquist rate".** The rate is `2B`; the frequency is `f_s/2` in most books, but GATE may use the word for the rate (2019 Q46).
6. **Forgetting the sidebands.** The highest frequency of an AM wave is `f_c + B`, not `f_c` (2019 Q46: 615 kHz).
7. **The bandwidth rules.** A **product adds** (2021 Q4), a **sum takes the maximum**, a **square doubles**, a time scaling **multiplies** by `|a|`, and a **delay or a derivative changes nothing**.
8. **Reading `2B` as enough.** The sampling theorem needs `f_s > 2B`; at exactly `2B` a component at `B` can vanish.
9. **Thinking a shifted sampling grid delays the output.** The ideal filter returns `f(t)` (2025 Q38).
10. **A wrong unit for the answer.** A rate in rad/s is `2ω_max` (2023 Q50: `32π×10³ rad/s = 16 kHz`); 2026 Q46 asks for hertz, so divide `W` by `2π`.
11. **Modulation.** The copies are **half** height, not double. The energy is halved only if the copies do not overlap (2023 Q27 has `ω₀ = 10B`).
12. **The two sinc conventions.** `sin(πx)/(πx)` has zeros at the integers; `sin x/x` at multiples of `π`.
13. **Symmetry.** Real and even gives real; real and odd gives imaginary (2022 Q15). `|X|` is always even for a real signal.
14. **Derivative and integral.** `dx/dt` has zero transform at DC; `∫x` needs `X(0) = 0`, otherwise add `πX(0)δ(ω)`.
15. **Aliasing cannot be undone.** The alias is `|f − f_s·round(f/f_s)|`, and the filter that prevents it is analog and **before** the sampler (P6).
16. **A zero-order hold is not ideal.** It droops to `2/π` at `f_s/2` and leaves images.
17. **A band-pass filter has gain ½.** `h = g(t)cos(ω_ct + θ)` gives `H = ½e^{±jθ}G(·)` (2023 Q49, 2024 Q48).
18. **Marks-to-all questions.** 2024 Q44 and Q48 have no official answer letter in the key; the note's answers are my derivations.

---

## 13. One-page formula sheet (copy this)

```
FT          X(jω) = ∫x(t)e^{−jωt}dt;   x(t) = (1/2π)∫X e^{jωt}dω.   In f: X(f) = ∫x e^{−j2πft}dt, x = ∫X e^{j2πft}df (no 2π).   X(0) = ∫x dt;  x(0) = (1/2π)∫X dω = ∫X(f)df.
            Exists if ∫|x| < ∞ (or finite energy; impulses for constants and sinusoids).   |X(jω)| ≤ ∫|x|dt (equality at 0 if x ≥ 0).
PAIRS       δ ↔ 1;  1 ↔ 2πδ(ω);  e^{−at}u ↔ 1/(a+jω);  e^{−a|t|} ↔ 2a/(a²+ω²);  te^{−at}u ↔ 1/(a+jω)²;  rect(t/τ) ↔ τ sin(ωτ/2)/(ωτ/2) (null at 2π/τ);
            sin(Wt)/(πt) ↔ rect(ω/2W);  tri(t) ↔ (sin(ω/2)/(ω/2))²;  e^{−t²} ↔ √π e^{−ω²/4};  sgn ↔ 2/(jω);  u ↔ πδ(ω)+1/(jω);
            e^{jω0t} ↔ 2πδ(ω−ω0);  cos ω0t ↔ π[δ(ω−ω0)+δ(ω+ω0)];  Σδ(t−nT) ↔ (2π/T)Σδ(ω−2πk/T).   sinc(x) = sin(πx)/(πx).
PROPERTIES  shift e^{−jωt0};  modulation x cos ω0t ↔ ½[X(ω−ω0)+X(ω+ω0)];  scaling x(at) ↔ X(ω/a)/|a|;  x(at−b): scale first, shift by b/a;  duality X(t) ↔ 2πx(−ω);
            d/dt ↔ jω;  ∫ ↔ X/(jω) + πX(0)δ;  t·x ↔ j dX/dω;  x*y ↔ XY;  xy ↔ (1/2π)X*Y.
SYMMETRY    real x: X(−ω) = X*(ω), |X|, Re X even, ∠X, Im X odd;  real even ↔ real even;  real odd ↔ imaginary odd.   A shift changes only the phase.
ENERGY      E = ∫|x|² = (1/2π)∫|X|²dω = ∫|X(f)|²df;   ∫|X(ω)|²dω = 2πE.   e^{−at}u: E = 1/2a, fraction in |ω|<W = (2/π)arctan(W/a), 90 %: W = 6.31a, 99 %: W = 63.7a.
LTI         Y = XH;  A cos(ω0t+φ) → A|H(ω0)|cos(ω0t+φ+∠H(ω0));  S_y = |H|²S_x.   Distortion-free: H = Ke^{−jωt0} (flat magnitude AND linear phase);  τ_g = −d∠H/dω.
            h = g(t)cos(ω_ct+θ): H = ½[e^{jθ}G(ω−ω_c) + e^{−jθ}G(ω+ω_c)] (gain ½).   Ideal LPF sin(Wt)/(πt) is non-causal.
BANDWIDTH   x+y: max;  xy: sum;  x²: 2B;  x*h: min;  x(at): |a|B;  shift, d/dt, ∫: B;  x cos ω_ct: ω_c + B.   Nyquist rate = 2 × highest frequency (rad/s: 2ω_max).
SAMPLING    x_s = Σx(nT)δ(t−nT);  X_s(ω) = (1/T)ΣX(ω − kω_s), ω_s = 2π/T (periodic spectrum).   Perfect recovery if f_s > 2B: ideal LPF, gain T, B < f_c < f_s − B.
            Critical rate 2B: not enough (cos(2πBt+π/2) is sampled to zero).   Alias f_a = |f − f_s round(f/f_s)|  (fs=100: 70→30, 140→40).   Anti-alias filter BEFORE the sampler.
RECONSTRUCT x(t) = Σx(nT) sinc((t−nT)/T);  shifted instants τ+nT: output x(t), not x(t−τ);  ZOH: H = T sinc(f/f_s)e^{−jωT/2}, gain 2/π at f_s/2, images remain.
BAND-PASS   2f_H/k ≤ f_s ≤ 2f_L/(k−1), 1 ≤ k ≤ ⌊f_H/B⌋;  min f_s = 2f_H/⌊f_H/B⌋ (20–25 MHz: 10 MHz).   "Nyquist rate" still means 2f_H unless band-pass sampling is asked.
```

---

## 14. Self-test before you move to Day 11

You are ready if you can, **without looking**:

- [ ] write the transform and its inverse in both `ω` and `f`, and say where the `2π` goes
- [ ] write the table of pairs of §2, including the rectangle, triangle, Gaussian, impulse train and sinusoids
- [ ] state shift, modulation, scaling (with `1/|a|`), differentiation, multiplication by `t`, convolution and the product rule, and handle `x(at − b)` correctly
- [ ] say what symmetry of `x(t)` makes `X` real, imaginary or complex
- [ ] use Parseval in the form `∫|X(ω)|²dω = 2πE`, and find the fraction of the energy in a band
- [ ] give the output of an LTI system for a sinusoid from `H(jω)`, and state the two conditions for distortion-free transmission
- [ ] find the highest frequency of a sum, product, square, scaled or modulated signal, and hence the Nyquist rate
- [ ] draw the spectrum of a sampled signal for `f_s > 2B`, `= 2B` and `< 2B`, and compute an alias frequency
- [ ] say what an ideal reconstruction filter does, why sampling instants shifted by `τ` do not delay the output, and what a zero-order hold adds
- [ ] state the band-pass sampling condition
- [ ] score at least 17/20 on `Day10_Conceptual_Questions.md`

**Day 11 preview:** the Laplace transform. Replace `jω` by a complex `s = σ + jω`, so that growing signals (which have no Fourier transform) get one too, provided `σ` is in the **region of convergence**. The Fourier transform is the Laplace transform evaluated on the `jω` axis when that axis lies in the region of convergence. The region of convergence, and not the formula alone, decides causality and stability; poles and zeros give the frequency response `H(jω)` that you used today.

---

## 15. Sources and further reading

**Pages read for this note.** Research passes read the two Wikipedia pages below. Each came back only in part, so I mark what was read and what was not; every statement that matters was also verified numerically in this repository.

- [Wikipedia: Fourier transform](https://en.wikipedia.org/wiki/Fourier_transform). **Read in part:** about 53 % (about 79,900 of 150,111 characters) came back verbatim, through section 4.9 of the page. From that part: the table of conventions (ordinary frequency, angular frequency with `1/√(2π)` on both integrals, and angular frequency with `1/2π` on the inverse only), the time-scaling rule `f(ax) ↔ (1/|a|)f̂(ξ/a)`, differentiation as multiplication by `i2πξ`, multiplication by `x^n`, convolution, the Plancherel identity `∫|f|² = ∫|f̂|²`, the bound `‖f̂‖∞ ≤ ‖f‖₁` with the Riemann–Lebesgue lemma, and the statement that a periodic function has a Dirac comb of its coefficients as its transform. **Not read:** the page's table of transform pairs and its section on the uncertainty principle, so the pairs in §2 are not taken from that page.
- [Wikipedia: Nyquist–Shannon sampling theorem](https://en.wikipedia.org/wiki/Nyquist%E2%80%93Shannon_sampling_theorem). **Read in part:** about 73 % (about 79,800 of 109,769 characters) verbatim. From that part: the statement of the theorem (samples "less than `1/(2B)` seconds apart"), the distinction between the Nyquist rate `2B` and the Nyquist frequency `f_s/2`, the boundary case (the strict inequality is needed, with `cos(2πBt + θ)/cos θ` giving identical samples `(−1)ⁿ`), the anti-aliasing filter, the Whittaker–Shannon interpolation with `sinc((t − nT)/T)`, the band-pass statement, and the zero-order hold. **Not found on the page as read:** a formula for the alias frequency of a sinusoid, so §7's alias formula is mine.
- **Gate-O-Pedia handbook** (`01_Notes/`), pp. 3.34–3.41 and 3.65–3.68. I skimmed the text extraction (Greek letters and some symbols are lost in it) and compared **structure and content**: the list of properties, the symmetry table, the area rules, the table of Nyquist rates of sinc combinations (sum: maximum, product: sum, convolution: minimum), the sampling and reconstruction conditions, and the band-pass formula. It agrees with this note; I took no formula from it without checking it here. It has no section on the alias formula beyond tabulating `f_s ± f_m`.

**Standard results not taken from those pages, so derived and verified in this repository** (`tools/verify_day10.py`): every transform pair of §2 except the impulse parts noted below; the properties of §3 (shift, modulation, scaling for `a = 2, −2, ½`, differentiation, multiplication by `t`, integration, convolution, conjugate symmetry, the area rules, and the composite `x(2t − 4)`); Parseval, the energy-fraction formula and the 90 % bandwidth; the delay/phase example of §5 (an FFT filter with linear and non-linear phase, and the group delay); the modulation energy ratios; the bandwidth of products and squares; Poisson summation (`Σx(nT)e^{−jωnT} = (1/T)ΣX(ω − kω_s)`); the natural-sampling remark of §7; aliasing of cosines and sines; the critical-rate example; the zero-order-hold droop; the band-pass sampling rule (checked against direct overlap tests on a grid of 1160 rates); and every worked example, practice answer, conceptual-question answer and past-year solution.

**Not verified numerically:** the impulse parts of the transforms of `u(t)`, `cos`, `sin` and the impulse train (standard results; the `1/(jω)` part of the step and the windowed-exponential area `2π` are checked, and the impulse train is exercised through Poisson summation); and the theorem that a time-limited signal cannot be band-limited (stated without proof).

**About the answer keys.** The 2022–2026 keys have a text layer and were read directly. The 2019 and 2021 keys are scanned images, so I read them **by eye**, and 2019 Q46 and 2021 Q4 rest on that reading. The questions of 2019, 2020 and 2021 are scanned too: I read them from page images and OCR; the vertices of the 2020 Q52 pulse are my reading of the figure and are consistent with the official range. **2024 Q44 and Q48 are marks-to-all in the official key**, so no answer letter is official for them; the answers in §10 are derived here, and the verifier checks those derivations.

**Recommended practice:** the Gate-O-Pedia notes, pp. 3.34–3.41 and 3.65–3.68, for extra problems, and the Signals and Systems lectures of MIT OCW 6.003 or the NPTEL courses as companions; I did not extract their text for this note.
