# Day 13 — 20 Conceptual Questions (The DFT, the FFT, Circular Convolution and Digital Filter Design)

**Companion to:** `Day13_DFT_FFT_and_Filter_Design.md` (read §1–§9 first)
**Time:** 40 minutes, pencil and paper. A calculator helps for Q18 and Q19.
**Format:** GATE style. Each question tests **one idea**, and the wrong options are the mistakes students actually make.

| Type | How it works | Self-score |
|---|---|---|
| **MCQ** | exactly one correct option | 1 mark if right |
| **MSQ** | one or more correct options; **no partial credit** | 1 mark only if your set is exactly right |
| **NAT** | type a number, no options | 1 mark if right |

Every number in the solutions is re-checked by `tools/verify_day13.py` (the DFT against a direct summation and numpy, circular convolution against the wrapped linear convolution, the FFT by an instrumented implementation, the FIR types by their values at `z = ±1`, the window and filter designs by measurement, the bilinear transform against `scipy.signal`), and each answer was also derived by hand. `W_N = e^{−j2π/N}`, the DFT is `X[k] = Σ x[n]W_N^{kn}`, `Ω` is in radians per sample, and `M` is the **order** of an FIR filter (`M + 1` taps) in Part D.

## What is in the set

| # | Type | Concept | Level | Review in the Day 13 note |
|---|---|---|---|---|
| 1 | NAT | One DFT bin by hand, and the sign convention | Easy | §1 |
| 2 | NAT | The bin of a tone and of its mirror image | Medium | §1 |
| 3 | MCQ | Conjugate symmetry of the DFT of a real sequence | Medium | §2 |
| 4 | MSQ | Facts about bins, padding and the DTFT | Medium | §1, §4 |
| 5 | NAT | Parseval's relation for the DFT | Easy | §2 |
| 6 | NAT | One sample of a circular convolution | Easy | §3 |
| 7 | MCQ | The length that makes circular equal to linear | Medium | §3 |
| 8 | MCQ | Which output samples wrap around | Medium | §3 |
| 9 | MSQ | Circular and block convolution | Hard | §3 |
| 10 | NAT | How many overlap-save outputs are good | Hard | §3 |
| 11 | NAT | The FFT operation count | Easy | §5 |
| 12 | NAT | Where a sample enters a bit-reversed graph | Medium | §5 |
| 13 | MCQ | The decimation-in-frequency butterfly | Medium | §5 |
| 14 | MSQ | Facts about the FFT | Medium | §5 |
| 15 | MCQ | Rectangular against Hamming in the window method | Medium | §7 |
| 16 | MCQ | Which FIR taps cannot make a high-pass filter | Hard | §6 |
| 17 | NAT | The order from the window rule | Medium | §7 |
| 18 | NAT | Pre-warping a cutoff | Medium | §8 |
| 19 | NAT | The Butterworth order from an attenuation | Medium | §8 |
| 20 | MSQ | Facts about IIR and FIR filters | Hard | §6, §8 |

---

## Part A: The DFT, its bins and its properties

### Q1 · NAT
`x[n] = {2, 3, 1, 4}` for `n = 0, 1, 2, 3`. With `X[k] = Σ_{n=0}^{3} x[n] e^{−j2πkn/4}`, the **imaginary part** of `X[1]` is ______ (round off to two decimal places).

### Q2 · NAT
A real tone of `3.75 kHz` is sampled at `f_s = 20 kHz` and a `160`-point DFT of the samples is taken. Exactly two bins are non-zero (there is no leakage). The **larger** of their two indices is ______.

### Q3 · MCQ
A **real** sequence of length 8 has `X[1] = 2 − j`, `X[2] = 3j` and `X[3] = −1 + 4j`. Then `X[5]` and `X[6]` are

- (A) `X[5] = −1 + 4j`, `X[6] = 3j`
- (B) `X[5] = 1 − 4j`, `X[6] = −3j`
- (C) `X[5] = −1 − 4j`, `X[6] = −3j`
- (D) `X[5] = −1 − 4j`, `X[6] = 3j`

### Q4 · MSQ
Which statements are true?

- (A) For a sequence of length at most `N`, the `N`-point DFT `X[k]` is the DTFT sampled at `Ω = 2πk/N`
- (B) Zero-padding a 64-sample record to 256 points lets a rectangular-window DFT resolve two tones that were half a bin apart in the 64-point record
- (C) For a real sequence of even length `N`, `X[N/2]` is real
- (D) `X[0]` is the average of the samples

### Q5 · NAT
`x[n] = {1, −1, 2, 0, 0, 3, 1, 0}` (`N = 8`). The value of `Σ_{k=0}^{7} |X[k]|²` is ______.

---

## Part B: Circular convolution

### Q6 · NAT
`x[n] = {1, 2, 3, 4}` and `h[n] = {2, 0, 1, 1}`. Their 4-point circular convolution is `y_c[n]`. The value of `y_c[1]` is ______.

### Q7 · MCQ
`x[n]` has 12 samples and `h[n]` has 7 samples. The **smallest** `N` for which the `N`-point circular convolution equals the linear convolution for all data is

- (A) 12
- (B) 18
- (C) 19
- (D) 32

### Q8 · MCQ
`x[n]` has 5 samples and `h[n]` has 4 samples. Their linear convolution `y[n]` has 8 samples. The 6-point circular convolution differs from the first six samples of `y[n]` (for generic data) at

- (A) `n = 4` and `n = 5`
- (B) all six samples
- (C) no sample, because `6 ≥ max(5, 4)`
- (D) `n = 0` and `n = 1`

### Q9 · MSQ
Which statements are true?

- (A) The `N`-point circular convolution of two `N`-point sequences has `2N − 1` samples
- (B) In overlap-save with an `M`-tap filter, the first `M − 1` outputs of every block are discarded
- (C) The circular convolution of `x[n]` with `δ[n − m]` is `x[(n − m) mod N]`
- (D) `x ⊛ h = h ⊛ x`

### Q10 · NAT
A 20-sample sequence `x[n]` is circularly convolved with a 5-tap `h[n]` using `N = 20`. For arbitrary data, the number of output samples `n` (from `0` to `19`) that are **guaranteed** to equal the linear convolution is ______.

---

## Part C: The FFT

### Q11 · NAT
A 64-point radix-2 FFT needs ______ complex multiplications (counting one per butterfly).

### Q12 · NAT
In a 16-point radix-2 decimation-in-time FFT, the input is fed in bit-reversed order. The sample `x[3]` enters at position ______ (positions numbered `0` to `15`).

### Q13 · MCQ
In a radix-2 **decimation-in-frequency** FFT, the butterfly that combines `a` and `b` (twiddle factor `W`) produces

- (A) `(a + b, (a − b)W)`
- (B) `(a + Wb, a − Wb)`
- (C) `((a + b)W, a − b)`
- (D) `(a + b, a − b)`, with all twiddle factors applied after the last stage

### Q14 · MSQ
Which statements are true?

- (A) For `N = 1024` a radix-2 FFT needs about 200 times fewer complex multiplications than the direct DFT
- (B) The FFT computes an approximation of the DFT and trades accuracy for speed
- (C) A radix-2 FFT needs `(N/2) log₂ N` complex additions
- (D) A decimation-in-time FFT with bit-reversed input produces its output in natural order

---

## Part D: FIR and IIR filters

### Q15 · MCQ
A low-pass FIR filter of fixed order `M` is designed by the window method. Replacing the rectangular window by a Hamming window

- (A) improves both the stopband attenuation and the transition width
- (B) narrows the transition band and worsens the stopband attenuation
- (C) improves the stopband attenuation (about `−21 dB` to `−53 dB`) and widens the transition band
- (D) changes only the gain at the cutoff, from `0.5` to `0.707`

### Q16 · MCQ
Which of the following impulse responses **cannot** be the impulse response of a high-pass filter?

- (A) `{1, −2, 1}`
- (B) `{1, −1}`
- (C) `{−1, −2, 6, −2, −1}`
- (D) `{1, 2, 2, 1}`

### Q17 · NAT
A Hamming-window low-pass FIR filter must have a transition width of at most `0.05π`. Use the rule transition width `= 6.6π/M`. The minimum order `M` is ______.

### Q18 · NAT
A digital low-pass filter with a cutoff of `2 kHz` is to be designed for `f_s = 10 kHz` by the bilinear transform, with pre-warping. The cutoff of the **analog prototype** is ______ Hz (round off to one decimal place).

### Q19 · NAT
A Butterworth low-pass filter has `|H(jω)|² = 1/(1 + (ω/ω_c)^{2N})` and its attenuation at `ω = 2ω_c` is `36.1 dB`. The order `N` is ______.

### Q20 · MSQ
Which statements are true?

- (A) Under impulse invariance an analog pole at `s_k` becomes a digital pole at `e^{s_k T}`
- (B) A Butterworth low-pass filter is `3.01 dB` down at its cutoff frequency, whatever its order
- (C) The bilinear transform can alias, which is why impulse invariance is preferred for high-pass filters
- (D) An FIR filter is always stable, but an IIR filter is stable only if its poles are inside the unit circle

---

## Score yourself

<details>
<summary><b>Answer key (open after you finish all 20)</b></summary>

| Q | Answer | Q | Answer |
|---|---|---|---|
| 1 | 1.00 (range 1.00 to 1.00) | 11 | 192 (range 192 to 192) |
| 2 | 130 (range 130 to 130) | 12 | 12 (range 12 to 12) |
| 3 | C | 13 | A |
| 4 | A, C | 14 | A, D |
| 5 | 128 (range 128 to 128) | 15 | C |
| 6 | 11 (range 11 to 11) | 16 | D |
| 7 | B | 17 | 132 (range 132 to 132) |
| 8 | D | 18 | 2312.7 (range 2310.0 to 2315.0) |
| 9 | B, C, D | 19 | 6 (range 6 to 6) |
| 10 | 16 (range 16 to 16) | 20 | A, B, D |

**How to read your score**

| Score | What to do |
|---|---|
| 17–20 | You are ready for the timed Signals set, and then for Day 14 (Control Systems). |
| 13–16 | Re-read the "Review" section for each question you missed, then redo only those questions tomorrow. |
| 12 or less | Re-read §1–§9 of the Day 13 note, redo the worked examples with the solution covered, then retake this set after 24 hours. |

Keep a note of **why** each miss happened: the sign in `W_N`, a circular shift without the modulo, `max(L, M)` in place of `L + M − 1`, the wrong end of the sequence wrapping, the order of the decimation-in-time and decimation-in-frequency graphs, the forced zeros of the four FIR types, the window table, or pre-warping.

</details>

## Solutions

<details>
<summary><b>Q1 · One DFT bin by hand, and the sign convention</b></summary>

**Answer: 1.00.**

With `N = 4`, `W₄ = e^{−jπ/2} = −j`, so `W₄² = −1` and `W₄³ = +j`:

`X[1] = 2 + 3(−j) + 1(−1) + 4(+j) = (2 − 1) + j(−3 + 4) = 1 + j`.

The imaginary part is **`+1.00`**. The shortcut for odd `k` gives the same: `X[1] = (x₀ − x₂) + W₄(x₁ − x₃) = 1 + (−j)(−1) = 1 + j`. A student who uses `W₄ = +j` (the inverse-transform kernel) gets `1 − j` and the answer `−1`: the magnitude `√2` would not reveal the slip, which is why the question asks for the imaginary part. The whole DFT is `{10, 1 + j, −4, 1 − j}`, and Parseval holds: `100 + 2 + 16 + 2 = 120 = 4 · 30`.

*Review:* §1.
</details>

<details>
<summary><b>Q2 · The bin of a tone and of its mirror image</b></summary>

**Answer: 130.**

The bin spacing is `f_s/N = 20000/160 = 125 Hz`, so the tone is at bin `3750/125 = 30` exactly (which is why there is no leakage). A **real** tone is a pair of complex exponentials at `±3.75 kHz`, and the negative frequency lives in bin `N − 30 = 130`. The non-zero bins are `30` and `130`, and the larger is **130**. Answering `30` forgets the mirror image; `50 = 80 − 30` reflects about the Nyquist bin `N/2 = 80`, which is the rule for a tone *above* Nyquist folding back, not for the negative-frequency image.

*Review:* §1.
</details>

<details>
<summary><b>Q3 · Conjugate symmetry of the DFT of a real sequence</b></summary>

**Answer: C.**

For a **real** sequence `X[N − k] = X*[k]`. With `N = 8`: `X[5] = X*[3] = −1 − 4j` and `X[6] = X*[2] = −3j`. (`X[1]` pairs with `X[7]`, so it is not needed.) (A) forgets the conjugation (it copies `X[3]` and `X[2]`); (B) conjugates and also negates; (D) conjugates `X[3]` but not `X[2]`. The values given are consistent with a real sequence (take `X[0]` and `X[4]` real, as they must be).

*Review:* §2.
</details>

<details>
<summary><b>Q4 · Facts about bins, padding and the DTFT</b></summary>

**Answer: A, C.**

**(A) True:** the DFT is the z-transform on the `N`-th roots of unity, `z = e^{j2πk/N}`, for a sequence of at most `N` samples. **(B) False:** padding samples the *same* DTFT on a finer grid; two tones half a bin apart still lie inside one main lobe, so the padded spectrum still shows one peak (tested). Only a longer *record* separates them. **(C) True:** `X[N/2] = Σ(−1)ⁿx[n]` is a sum of real numbers. **(D) False:** `X[0] = Σx[n]` is the **sum**; the average is `X[0]/N`.

*Review:* §1, §4.
</details>

<details>
<summary><b>Q5 · Parseval's relation for the DFT</b></summary>

**Answer: 128.**

`Σ|x[n]|² = 1 + 1 + 4 + 0 + 0 + 9 + 1 + 0 = 16`. Parseval for the DFT is `Σ|x|² = (1/N)Σ|X|²`, so `Σ|X|² = N Σ|x|² = 8 · 16 =` **128**. The common slips are `16` (forgetting the `N`) and `2` (dividing instead of multiplying).

*Review:* §2.
</details>

<details>
<summary><b>Q6 · One sample of a circular convolution</b></summary>

**Answer: 11.**

`y_c[1] = Σ_m x[m] h[(1 − m) mod 4] = x₀h₁ + x₁h₀ + x₂h₃ + x₃h₂ = 0 + 4 + 3 + 4 =` **11**. The linear convolution has only `y[1] = x₀h₁ + x₁h₀ = 4`; the other `7 = x₂h₃ + x₃h₂` is the sample `y[5]` of the 7-sample linear convolution, wrapped onto `n = 1` (`y_c[1] = y[1] + y[5]`).

*Review:* §3.
</details>

<details>
<summary><b>Q7 · The length that makes circular equal to linear</b></summary>

**Answer: B.**

The linear convolution has `12 + 7 − 1 = 18` samples. The `N`-point circular convolution equals it exactly when `N ≥ 18`; with `N = 17` the sample `y[17]` wraps onto `y[0]`. (A) `12 = max(L, M)` is the common slip. (C) `19 = L + M` is one too many. (D) `32` is the smallest **power of two** that works, which is the size an FFT implementation would use, but it is not the smallest `N` that works.

*Review:* §3.
</details>

<details>
<summary><b>Q8 · Which output samples wrap around</b></summary>

**Answer: D.**

The circular result is the linear one **folded**: `y_c[n] = y[n] + y[n + 6]`. The linear output has indices `0 … 7`, so `y[6]` and `y[7]` land on **`n = 0` and `n = 1`**; the samples `n = 2 … 5` are untouched. For example `x = {1,1,1,1,1}`, `h = {1,1,1,1}` gives `y = {1,2,3,4,4,3,2,1}` and `y_c = {3,3,3,4,4,3}`. (A) picks the wrong end (it is the *tail* that wraps onto the *front*); (B) forgets that only the overflow is folded; (C) uses `N ≥ max(L, M)`, which is not the condition (`N ≥ L + M − 1`).

*Review:* §3.
</details>

<details>
<summary><b>Q9 · Circular and block convolution</b></summary>

**Answer: B, C, D.**

**(A) False:** the circular convolution of two `N`-point sequences has **`N`** samples; `2N − 1` is the length of the *linear* convolution. **(B) True:** in overlap-save the first `M − 1` outputs of each block contain the wrapped tail and are thrown away (verified: outputs `M − 1 … N − 1` are exact, `0 … M − 2` are not). **(C) True:** `δ[n − m]` has DFT `W_N^{km}`, so multiplying by it shifts circularly. **(D) True:** `X[k]H[k]` is commutative, so `x ⊛ h = h ⊛ x`.

*Review:* §3.
</details>

<details>
<summary><b>Q10 · How many overlap-save outputs are good</b></summary>

**Answer: 16.**

The linear convolution of 20 samples with 5 taps has `20 + 5 − 1 = 24` samples, indices `0 … 23`. The 20-point circular result adds `y[n + 20]` to `y[n]`, and `y[n + 20]` exists for `n + 20 ≤ 23`, that is `n = 0, 1, 2, 3`. So **`n = 4 … 19`** are exact: `16 = N − (M − 1) = 20 − 4` samples. This is the count of good (valid) outputs per block in overlap-save.

*Review:* §3.
</details>

<details>
<summary><b>Q11 · The FFT operation count</b></summary>

**Answer: 192.**

`(N/2) log₂ N = 32 × 6 =` **192** complex multiplications (one per butterfly: 6 stages of 32 butterflies). `384 = N log₂ N` is the number of complex **additions**, and `4096 = N²` is what the direct DFT needs.

*Review:* §5.
</details>

<details>
<summary><b>Q12 · Where a sample enters a bit-reversed graph</b></summary>

**Answer: 12.**

In the decimation-in-time graph the sample `x[n]` is fed at position `bitrev(n)`, the index with its bits reversed. With four bits, `3 = 0011₂` reversed is `1100₂ =` **12**. The 16 inputs enter in the order `x₀, x₈, x₄, x₁₂, x₂, x₁₀, x₆, x₁₄, x₁, x₉, x₅, x₁₃, x₃, x₁₁, x₇, x₁₅`, and `x₃` is the thirteenth, at position 12.

*Review:* §5.
</details>

<details>
<summary><b>Q13 · The decimation-in-frequency butterfly</b></summary>

**Answer: A.**

DIF splits the sequence into its first and second half: the even-numbered outputs are the DFT of the **sum** `x[n] + x[n + N/2]` and the odd-numbered ones the DFT of the **difference multiplied by `W_N^n`**. So the butterfly is `(a, b) → (a + b, (a − b)W)`: the twiddle factor multiplies the *difference*, **after** the subtraction. (B) is the **decimation-in-time** butterfly (twiddle applied to `b` *before* the add and subtract). (C) multiplies the sum, which gives no valid decomposition. (D) defers all the twiddle factors to the end, but the twiddle factor of a stage has to be applied *between* that stage and the next, so it does not give the DFT (for `N = 2` every twiddle factor is `1`, and there is nothing to defer). (Each DIF stage is the transpose of the DIT stage of the same span.)

*Review:* §5.
</details>

<details>
<summary><b>Q14 · Facts about the FFT</b></summary>

**Answer: A, D.**

**(A) True:** `N²/((N/2) log₂N) = 2N/log₂N = 2048/10 = 204.8`. **(B) False:** the FFT is an **exact** algorithm for the same DFT (it agrees with the direct sum to rounding error). **(C) False:** `(N/2) log₂ N` is the number of complex **multiplications**; the number of complex additions is `N log₂ N`. **(D) True:** decimation in time takes bit-reversed input and gives natural-order output.

*Review:* §5.
</details>

<details>
<summary><b>Q15 · Rectangular against Hamming in the window method</b></summary>

**Answer: C.**

The window method is a **trade-off**. The rectangular window gives the narrowest transition (`1.8π/M`) but the worst stopband (`−21 dB`, and an overshoot of `8.95 %` in the passband); the Hamming window gives `−53 dB` but a transition about `3.7` times wider (`6.6π/M`). (A) and (B) deny the trade-off. (D) is false: the gain at the design cutoff is `0.5` (`−6 dB`) for **every** window, and neither of the two numbers is `0.707`.

*Review:* §7.
</details>

<details>
<summary><b>Q16 · Which FIR taps cannot make a high-pass filter</b></summary>

**Answer: D.**

A filter with a **forced zero at `z = −1`** has `H(e^{jπ}) = 0`, so it cannot pass the highest frequencies. `{1, 2, 2, 1}` is symmetric with `M = 3` (odd): Type II, and `H(−1) = 1 − 2 + 2 − 1 = 0`: it cannot be high-pass. (A) `{1, −2, 1}`: Type I, `H(1) = 0`, `H(−1) = 4`: a high-pass. (B) `{1, −1}`: Type IV, `H(1) = 0`, `H(−1) = 2`: a high-pass (a Type IV filter is not forced to zero at `z = −1`). (C) `{−1, −2, 6, −2, −1}`: Type I, `H(1) = 0`, `H(−1) = 8`, real amplitude `8 − 4cosΩ − 4cos²Ω`: rejects DC and passes the top of the band, a high-pass. (Only the *forced* zero at `z = −1` of the Type II and Type III filters rules a filter out; the other three here are free to have a large gain at `Ω = π`.)

*Review:* §6.
</details>

<details>
<summary><b>Q17 · The order from the window rule</b></summary>

**Answer: 132.**

`6.6π/M ≤ 0.05π` gives `M ≥ 6.6/0.05 =` **132** (133 taps, delay 66 samples). Using the rectangular constant `1.8` would give `36`, and the Blackman constant `11.1` would give `222`. (The rule is an approximation: measured on the design itself, with the band edges taken where the error first reaches the peak ripple, the `M = 132` Hamming filter has a transition of `0.0504π`, which is `0.8 %` wider than the `0.05π` the rule promises. An engineer would add a tap or two of margin; the question says to use the rule, so the answer is `132`.)

*Review:* §7.
</details>

<details>
<summary><b>Q18 · Pre-warping a cutoff</b></summary>

**Answer: 2312.7.**

The digital cutoff is `Ω_c = 2πf_c/f_s = 0.4π`. The analog prototype must be designed at the pre-warped frequency `ω_a = (2/T) tan(Ω_c/2) = 2f_s tan(0.2π) = 20000 × 0.72654 = 14531 rad/s`, which is `14531/(2π) =` **2312.7 Hz**. Designing the prototype at `2000 Hz` (no pre-warping) would put the digital cutoff at `2 arctan(π·2000/10000) = 0.3571π`, i.e. `1785.7 Hz`: about `11 %` too low.

*Review:* §8.
</details>

<details>
<summary><b>Q19 · The Butterworth order from an attenuation</b></summary>

**Answer: 6.**

The attenuation at `ω = 2ω_c` is `10 log₁₀(1 + 2^{2N})` dB. For `N = 6`: `10 log₁₀(4097) = 36.12 dB` ✓. (`N = 5` gives `30.1 dB` and `N = 7` gives `42.1 dB`.) The rule of thumb agrees: the asymptotic slope is `6N dB` per octave, and `6 × 6 = 36`.

*Review:* §8.
</details>

<details>
<summary><b>Q20 · Facts about IIR and FIR filters</b></summary>

**Answer: A, B, D.**

**(A) True:** impulse invariance samples `h_a(t)`, and a pole at `s_k` becomes `z_k = e^{s_kT}`. **(B) True:** `|H(jω_c)|² = 1/2` for every order, which is `−3.01 dB`. **(C) False:** it is the other way round. **Impulse invariance** aliases (the analog response is folded), so it is useless for a high-pass filter; the **bilinear transform** maps the `jω` axis onto the unit circle *once*, so it does **not** alias: it only warps the frequency axis. **(D) True:** an FIR filter has no poles other than at `z = 0`, so it is always stable; a causal IIR filter is stable only if all its poles are inside `|z| = 1`.

*Review:* §6, §8.
</details>
