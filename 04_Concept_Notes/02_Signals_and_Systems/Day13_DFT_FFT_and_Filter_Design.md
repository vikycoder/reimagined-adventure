# Day 13 — Signals and Systems VII: The DFT, the FFT, Circular Convolution and Digital Filter Design

**Covers:** the **N-point DFT** and its inverse (the matrix, the twiddle factor `W_N`, what a bin is) · the DFT as **samples of the DTFT** and as `N` times the Fourier-series coefficients · zero-padding · the **properties** (circular shift, circular convolution, multiplication, conjugate symmetry, Parseval, the DFT of the DFT) · **circular versus linear convolution** and block convolution · **resolution, leakage and windows** · the **FFT** (radix-2 decimation in time and in frequency, operation counts, bit reversal, the six-point `2 × 3` graph) · **FIR filters** (always stable, the four linear-phase types, the zeros) · the **window method** (ideal response, truncation, the windows, Gibbs) · **IIR design** (Butterworth, impulse invariance, the **bilinear transform**, warping and pre-warping) · FIR versus IIR
**Matches:** Day 13 of `03_Study_Plans/20_Day_Plan_Networks_Signals_Control.md` (Gate-O-Pedia pp. 3.69 – 3.76, which cover the DFT and the FFT only: **FIR and IIR design are not in the handbook**)
**Time:** about 6 hours in total, plus the 75-minute timed set
**Companion:** `Day13_Conceptual_Questions.md` (20 GATE-style conceptual questions with solutions) and `Day13_Timed_Signals_PYQ_Set.md` (a timed set of real past-year Signals questions from Days 7–13)
**Needs from earlier days:** Day 8 (convolution), Day 9 (Fourier-series coefficients), Day 10 (sampling and aliasing: **today is Day 10 with the roles of time and frequency swapped**), Day 12 (the DTFT, `H(z)`, pole-zero geometry, the map `z = e^{sT}`, linear-phase systems).

> **Why this day matters.** Five past questions land on the DFT, **9 marks** in all, one from each of five years: **2019 Q28** (a six-point FFT flow graph), **2020 Q29** (the DFT of a sampled cosine), **2021 Q5** (linear versus circular convolution), **2022 Q55** (the DFT of the DFT) and **2024 Q59** (the DFT applied four times). 2023, 2025 and 2026 have none that I could find. Every one of the five is answered by four facts: a bin is a frequency (the DFT samples the DTFT), circular convolution is the **wrapped** linear convolution, `F² = N ×` time reversal, and the butterfly algebra. **FIR and IIR filter design** is named in the syllabus ("FIR and IIR filter design") but I found **no** past question on it in 2019 – 2026 (the 2019 – 2021 papers are scanned and were read by eye, so one could hide). So §6 – §8 teach it at the level of the ideas a concept question would test: linear phase from symmetry, the window trade-off, the bilinear transform and its warping. The handbook has nothing on design, so those sections are built from scratch and every claim in them is checked numerically. The day ends with a timed set of real Signals questions from Days 7 – 13.

Every number in this note is re-checked by `tools/verify_day13.py` (498 checks): the DFT against a direct summation and numpy; every property on random sequences; circular convolution against the wrap-around of the linear convolution; the FFT re-implemented (radix-2 in both directions and the six-point graph) with its operation counts measured; the window spectra, the window-method designs and the Gibbs overshoot measured on fine grids; the bilinear transform tested on random points and against `scipy.signal.butter`; and the answers to the five past-year questions checked against the official keys in `02_Previous_Year_Papers/` (**the scanned 2019 and 2021 keys were read by eye: 2019 Q28 is C and 2021 Q5 is C**).

## How to use this note

| Step | What | Time |
|---|---|---|
| 1 | Read §1–§2 (the DFT, what a bin is, the properties). **Do Ex 1 and Ex 2 with the solution covered** | 50 min |
| 2 | Read §3–§4 (circular convolution, leakage and windows). **Do Ex 3 – Ex 5** | 50 min |
| 3 | Read §5 (the FFT). **Re-derive the butterfly, then do Ex 6** | 40 min |
| 4 | Read §6–§7 (FIR, linear phase, the window method). **Do Ex 7 – Ex 9** | 55 min |
| 5 | Read §8–§9 (IIR design, the bilinear transform). **Do Ex 10 and Ex 11** | 55 min |
| 6 | Do §10: the five past-year questions. Try each one from the paper first | 40 min |
| 7 | Do §11 practice, then read §12 (mistakes) | 35 min |
| 8 | Take the **20 conceptual questions** (timed), then copy §13 onto your Signals formula sheet | 45 min |
| 9 | Take the **timed Signals set** (`Day13_Timed_Signals_PYQ_Set.md`: 24 real questions, 41 marks) | 75 min |

---

## 1. The DFT: definition, matrix, and what a bin is

### 1.1 Definition

For a sequence `x[0], …, x[N − 1]` the **N-point DFT** and its inverse are

`X[k] = Σ_{n=0}^{N−1} x[n] e^{−j2πkn/N} = Σ x[n] W_N^{kn}`,  with **`W_N = e^{−j2π/N}`**,  `k = 0, …, N − 1`

`x[n] = (1/N) Σ_{k=0}^{N−1} X[k] W_N^{−kn}`

The `1/N` sits in the **inverse**. In matrix form `X = F x` with `F_{kn} = W_N^{kn}`. `F` is symmetric and `F F* = N I`, so `F⁻¹ = F*/N` (the handbook prints the definition and the twiddle factor on p. 3.69 and the 2-, 3- and 4-point matrices on p. 3.70). The only arithmetic you need is about powers of `W_N`:

`W_N^N = 1`,  `W_N^{N/2} = −1`,  `W_N^{k+N} = W_N^k`,  `W_N^{k+N/2} = −W_N^k`,  `W_N^2 = W_{N/2}`

and the values `W_4 = −j`, `W_8 = (1 − j)/√2`, `W_6 = ½ − j√3/2`, `W_3 = −½ − j√3/2`. **GATE prints the definition in the question** (2020 Q29 writes `X[k] = Σ x[n]e^{−jπkn/4}`, which is `W_8^{kn}`), so you never need to remember the sign convention, only to recognise `N` from the exponent: `e^{−j2πkn/N}`.

**Ex 1. The four-point DFT of `{1, 2, 3, 4}`.** With `W_4 = −j`:

`X[0] = 1 + 2 + 3 + 4 = 10`
`X[1] = 1 + 2(−j) + 3(−1) + 4(j) = −2 + 2j`
`X[2] = 1 − 2 + 3 − 4 = −2`
`X[3] = 1 + 2(j) + 3(−1) + 4(−j) = −2 − 2j`

so `X = {10, −2 + 2j, −2, −2 − 2j}`. Because `x` is real, `X[3] = X*[1]`. Three quick checks that catch most slips: `X[0] = Σx = 10`; `X[N/2] = X[2] = Σ(−1)ⁿx[n] = −2`; and Parseval, `Σ|x|² = 30 = (1/4)(100 + 8 + 4 + 8)`.

### 1.2 What a bin is

- **`k` is a frequency.** Bin `k` is `Ω_k = 2πk/N` rad/sample, i.e. `f_k = k f_s/N` Hz. The spacing between bins is

  **`Δf = f_s / N = 1/(N T_s)`**, the reciprocal of the record length.

- **The DFT samples the DTFT.** The DFT is the z-transform of the sequence evaluated at the `N` points `z_k = e^{j2πk/N}`, the `N`-th roots of unity, equally spaced on the unit circle. For a sequence of length `≤ N`, **`X[k] = X(e^{jΩ})` at `Ω = 2πk/N`**. (If the sequence is **longer** than `N`, sampling its DTFT at `N` points gives the DFT of the **folded** sequence `x[n] + x[n + N] + …`: the tail wraps onto the front. Sampling in frequency makes time periodic, the mirror of Day 10, where sampling in time made the spectrum periodic. So `N` frequency samples determine `x` only if its length is at most `N`.)
- **Bins `k` and `N − k` are `+Ω` and `−Ω`.** For a real input `X[N − k] = X*[k]`. Bin `N/2` is the Nyquist frequency `f_s/2`, and bins above `N/2` are negative frequencies: bin `N − 3` is "minus three bins".

![The DFT samples X(z) at the N-th roots of unity; zero-padding only adds samples](figures/d13_dft_samples.png)

### 1.3 The transforms to know (length `N`)

| `x[n]` | `X[k]` |
|---|---|
| `δ[n]` | `1` for every `k` |
| `δ[n − n₀]` | `W_N^{kn₀}` |
| `1` (all ones) | `N δ[k]` |
| `e^{j2πmn/N}` | `N δ[k − m]`: **one bin** |
| `cos(2πmn/N)` | `N/2` at `k = m` and at `k = N − m`, zero elsewhere |
| `sin(2πmn/N)` | `−jN/2` at `k = m`, `+jN/2` at `k = N − m` |
| `(−1)ⁿ` | `N δ[k − N/2]` |

A tone that fits a **whole number `m` of cycles** in the record lands on one bin (plus its mirror); anything else leaks (§4).

**Ex 2. 2020 Q29 in miniature.** `x(t) = cos(200πt)` is sampled at `t = n/400`, `n = 0, …, 7`. The tone is at `100 Hz`, the sampling rate is `400 Hz`, and the bin spacing is `400/8 = 50 Hz`. So the tone sits exactly in bin `100/50 = 2`, its mirror in bin `6`, and

`X[2] = X[6] = N/2 = 4`, every other bin is `0`.

Check by hand: `x[n] = cos(πn/2) = {1, 0, −1, 0, 1, 0, −1, 0}`, and bin `k` sees `Σ x[n] e^{−jπkn/4}`; for `k = 2` each term is `x[n]e^{−jπn/2} = cos²(πn/2) − j sin(πn/2)cos(πn/2) = cos²(πn/2)`, which is `1, 0, 1, 0, 1, 0, 1, 0`, and the sum is `4`.

### 1.4 The DFT and the Fourier series (Day 9)

A sequence that is periodic with period `N` has discrete Fourier-series coefficients `c_k = (1/N) Σ_{n=0}^{N−1} x[n] e^{−j2πkn/N}`. So **`X[k] = N c_k`** (handbook p. 3.73). The DFT treats the `N` samples as **one period of a periodic signal**. That single idea explains why every shift in the DFT is *circular* and why convolution becomes *circular* (§3).

---

## 2. The properties

All shifts and reversals are **modulo `N`**: `x[(n − m) mod N]` moves the last `m` samples to the front, and `x[(−n) mod N]` keeps `x[0]` in place and reverses the rest.

| Property | Time domain | DFT |
|---|---|---|
| Linearity | `ax[n] + by[n]` | `aX[k] + bY[k]` |
| Circular time shift | `x[(n − m) mod N]` | `W_N^{km} X[k]` |
| Circular frequency shift | `e^{j2πln/N} x[n]` | `X[(k − l) mod N]` |
| Circular time reversal | `x[(−n) mod N]` | `X[(−k) mod N]` |
| Conjugation | `x*[n]` | `X*[(−k) mod N]` |
| **Real** `x` | `x[n]` real | `X[N − k] = X*[k]`: `X[0]` and `X[N/2]` real, magnitude even, phase odd |
| Circular convolution | `x ⊛ y` | `X[k] Y[k]` |
| Multiplication | `x[n] y[n]` | `(1/N) (X ⊛ Y)[k]` |
| Parseval | `Σ x y*` | `(1/N) Σ X Y*`, so `Σ\|x\|² = (1/N) Σ\|X\|²` |
| Zero-stuffing (length `2N`) | `x[n/2]` for even `n`, `0` for odd `n` | `X[k mod N]`: the spectrum **repeats** |
| Repetition (length `2N`) | `[x, x]` | `2X[k/2]` at even `k`, `0` at odd `k` |

Two more facts that save time: **`X[0] = Σ x[n]`** (the DC bin is the sum of the samples) and, for even `N`, **`X[N/2] = Σ (−1)ⁿ x[n]`**.

**Symmetry table.** The handbook (p. 3.72) states it with *conjugate-symmetric* (C.S., `x[n] = x*[(−n) mod N]`) and *conjugate-antisymmetric* (C.A.S., `x[n] = −x*[(−n) mod N]`) sequences: **real ↔ C.S., imaginary ↔ C.A.S., C.S. ↔ real, C.A.S. ↔ imaginary.** In terms of even and odd (circularly even means `x[n] = x[(−n) mod N]`) this reads: real and even ↔ real and even; real and odd ↔ imaginary and odd; imaginary and even ↔ imaginary and even; imaginary and odd ↔ real and odd.

### 2.1 The DFT of the DFT

Because the forward kernel is `W^{kn}` and the inverse kernel is `W^{−kn}`, applying the DFT to `X` gives back the **time-reversed** sequence, scaled by `N`:

**`F{F{x}}[n] = N x[(−n) mod N]`,  and so  `F⁴ x = N² x`.**

(The handbook prints the same result on p. 3.71, but the text extraction of that line is garbled, so I rely on the derivation and the numerical check rather than on the printed line.) This is the whole of **2022 Q55** and **2024 Q59**. A side remark that explains the power of four: the matrix `F/√N` has only the eigenvalues `1, −1, j, −j` (for `N = 8` with multiplicities `3, 2, 2, 1`), so its fourth power is the identity.

(Both questions are solved, with a figure, in §10.)

---

## 3. Circular convolution

### 3.1 Definition

The **N-point circular convolution** of two `N`-point sequences is

`(x ⊛ h)[n] = Σ_{m=0}^{N−1} x[m] h[(n − m) mod N]`,  `n = 0, …, N − 1`,

and **it has `N` points**, not `2N − 1`. The DFT turns it into a product: `x ⊛ h ↔ X[k]H[k]`. As a matrix product it is a **circulant** matrix (each row the previous one shifted circularly) times `x` (the handbook's "column method" and "row method", p. 3.72).

### 3.2 The wrap-around picture

The ordinary (linear) convolution `y = x * h` has `L + M − 1` samples for sequences of **lengths** `L` and `M` (in this section `M` is a length; from §6 on it is the filter *order*). The `N`-point circular convolution is that result **folded**:

**`y_c[n] = Σ_r y[n + rN]`**

the part that hangs past `N` is added back onto the start. This is **time aliasing**, the twin of the frequency aliasing of Day 10.

**Ex 3. `x = {1, 2, 3, 4}`, `h = {1, 1, 1}`.**

- Linear: `y = {1, 3, 6, 9, 7, 4}` (`6 = 4 + 3 − 1` samples).
- `N = 4`: the last two samples wrap onto `n = 0, 1`: `y_c = {1 + 7, 3 + 4, 6, 9} = {8, 7, 6, 9}`. Check with the definition: `y_c[0] = x₀h₀ + x₁h₃ + x₂h₂ + x₃h₁ = 1 + 0 + 3 + 4 = 8`.
- `N = 6`: no wrap, `y_c = y`.

![Linear convolution, its 4-point fold, and the 6-point circular result that equals it](figures/d13_circular.png)

### 3.3 When are they equal?

The `N`-point circular convolution equals the linear convolution **if and only if `N ≥ L + M − 1`** (zero-pad both sequences to at least that length first). This is the rule that lets the FFT compute *linear* convolutions: pad, transform, multiply, invert. Padding to one sample too few brings back the wrap.

### 3.4 Block convolution

A long `x` through a short FIR filter of `M` taps is cut into blocks.

- **Overlap-add:** blocks of `B` samples, each convolved with `h` using an `N = B + M − 1` point FFT; the tails of neighbouring outputs overlap and are added.
- **Overlap-save:** blocks of `N` samples that overlap by `M − 1`; each block is circularly convolved with `h`, and the **first `M − 1` outputs of every block are discarded**, because they contain the wrapped tail. (Verified: for an `N = 16` block and `M = 5` taps, outputs `n = 4 … 15` are exactly the linear convolution and `n = 0 … 3` are wrong.)

**Ex 4. 2021 Q5 in miniature (solved in §10).** Two 16-point sequences have a 31-sample linear convolution. Their 16-point circular convolution is `z[k] = y[k] + y[k + 16]` for `k = 0 … 14` but `z[15] = y[15]`, because `y[31]` does not exist. So `z[k] = y[k]` is guaranteed only at `k = 15`.

---

## 4. Resolution, zero-padding, leakage and windows

### 4.1 Resolution and zero-padding

- The bin spacing is `f_s/N`. Two tones closer than about **one bin** (the half-width of the rectangular window's main lobe) run into each other. Only a **longer record** of real data improves this.
- **Zero-padding** a record from `N` to `N' > N` points adds no information. The padded DFT samples the *same* DTFT on a finer grid (every `(N'/N)`-th sample is the original DFT, verified), which is useful to see the true peak, but the width of the peak does not change.

### 4.2 Leakage

A record of `N` samples is the signal multiplied by a **rectangular window**, so the spectrum you see is the true spectrum convolved with the window's transform (the Dirichlet kernel). A complex tone exactly on bin `m` meets the kernel's nulls on every other bin. A tone between bins does not. For a complex tone at bin `2.5` with `N = 16`:

`|X[k]| = |sin(π(k − m)) / sin(π(k − m)/N)|`  gives  `10.20` at `k = 2, 3`,  `3.44` at `k = 1, 4`,  `2.12` at `k = 0, 5`

and **no bin is zero**: the energy leaks into all sixteen (Parseval still holds, `Σ|X|²/N = 16`). A *real* cosine also leaks through its mirror image at bin `N − m`, which is why its two neighbours differ (`4.77` and `5.44`).

![Leakage: a tone on a bin, between bins, and between bins with a Hann window](figures/d13_leakage.png)

### 4.3 Windows

A **window** multiplies the data before the DFT, tapering the edges so that the truncation is less abrupt. With `n = 0, …, M` (length `M + 1 = N`):

| Window | Formula | Main lobe (null to null) | Peak side lobe |
|---|---|---|---|
| rectangular | `1` | `4π/N` | `−13 dB` |
| Bartlett (triangular) | `1 − \|2n/M − 1\|` | `8π/N` | `−26.5 dB` |
| Hann | `0.5 − 0.5 cos(2πn/M)` | about `8π/N` | `−31.5 dB` |
| Hamming | `0.54 − 0.46 cos(2πn/M)` | about `8π/N` (slightly more) | `−42.5 dB` |
| Blackman | `0.42 − 0.5 cos(2πn/M) + 0.08 cos(4πn/M)` | about `12π/N` | `−58 dB` |

(measured for `N = 64` on a heavily zero-padded DFT; the widths are in units of `π/M` with `M = N − 1`, so `4π/N` and so on are good to about 2 %). **The trade-off: lower side lobes cost a wider main lobe.** For a tone at bin `10.5` of a 64-point record, the leakage `29.5` bins away is about `−33 dB` with the rectangular window and `−123 dB` with a Hann window: the price is a main lobe twice as wide (null to null `8π/N` against `4π/N`, or about `1.7` times at half amplitude), so two close tones merge sooner. The main-lobe width scales as `1/N`; the side-lobe *level* is a property of the window shape and does not change with `N` (checked for `N = 32, 64, 128`).

![The windows and their spectra](figures/d13_windows.png)

**Ex 5. Reading a record.** `f_s = 8 kHz`, `N = 256`: the bin spacing is `8000/256 = 31.25 Hz` and the record lasts `256/8000 = 32 ms` (`1/32 ms = 31.25 Hz`). A `1 kHz` tone is in bin `1000/31.25 = 32`, exactly on a bin, so the DFT shows a single clean line. A `1.01 kHz` tone is in bin `32.32`, between bins, and leaks.

---
## 5. The FFT

### 5.1 Why it exists

The direct DFT needs `N²` complex multiplications and `N(N − 1)` complex additions (a complex multiplication is `4` real multiplications and `2` real additions, so `4N²` real multiplications; handbook p. 3.73). The **FFT** is not a different transform. It is a way to compute the *same* `X[k]` by splitting the sum, using `W_N^{k + N/2} = −W_N^k` and `W_N^2 = W_{N/2}`.

### 5.2 Decimation in time (DIT), radix 2

Split `x` into its even and odd samples, `x[2r]` and `x[2r + 1]`:

`X[k] = Σ_r x[2r] W_{N/2}^{rk} + W_N^k Σ_r x[2r + 1] W_{N/2}^{rk} = E[k] + W_N^k O[k]`

where `E` and `O` are **`N/2`-point DFTs**, periodic in `k` with period `N/2`. The second half of the outputs comes free:

**`X[k] = E[k] + W_N^k O[k]`,  `X[k + N/2] = E[k] − W_N^k O[k]`,  `k = 0, …, N/2 − 1`.**

The pair of equations is the **butterfly**: from `(a, b)` it forms `(a + W b, a − W b)` with **one** complex multiplication and **two** complex additions. Apply the split again to `E` and `O`, and so on down to `2`-point DFTs (each is a butterfly with `W = 1`).

![The eight-point decimation-in-time flow graph](figures/d13_fft_dit8.png)

**Counts** (handbook p. 3.76, verified by instrumenting an implementation for `N = 2, 4, …, 1024`):

| Quantity | Formula | `N = 8` | `N = 1024` |
|---|---|---|---|
| stages | `log₂ N` | `3` | `10` |
| butterflies per stage | `N/2` | `4` | `512` |
| total butterflies = complex multiplications | `(N/2) log₂ N` | `12` | `5,120` |
| complex additions | `N log₂ N` | `24` | `10,240` |
| direct DFT multiplications | `N²` | `64` | `1,048,576` |
| ratio `N² / ((N/2) log₂ N) = 2N/log₂ N` | | `5.3` | `204.8` |

(The count `(N/2) log₂ N` includes the trivial multiplications by `1`, as the handbook does.) For `N = 4096` the figures are `24,576` against `16,777,216`, a factor of `682.7`.

![Direct DFT against FFT: the advantage grows almost linearly with N](figures/d13_fft_counts.png)

### 5.3 Bit reversal and in-place order

Writing the indices in binary and reversing the bits gives the order in which the inputs enter the DIT graph: for `N = 8`, `0, 4, 2, 6, 1, 5, 3, 7` (each of these is the index `0…7` with its three bits reversed; for `N = 16` the order starts `0, 8, 4, 12, 2, 10, 6, 14`).

- **DIT:** input in **bit-reversed** order, output in **natural** order.
- **DIF:** input in **natural** order, output in **bit-reversed** order.

(Both statements checked; feeding the DIT graph a natural-order input does *not* give the DFT.) The whole computation can be done **in place**: each butterfly overwrites its own two inputs.

### 5.4 Decimation in frequency (DIF)

Split instead the *first* half and the *second* half of `x`. With `W_N^{k(n + N/2)} = (−1)^k W_N^{kn}`:

`X[k] = Σ_{n=0}^{N/2−1} [x[n] + (−1)^k x[n + N/2]] W_N^{kn}`

so for **even** `k = 2r`, `X[2r]` is the `N/2`-point DFT of **`x[n] + x[n + N/2]`**, and for **odd** `k = 2r + 1`, `X[2r + 1]` is the `N/2`-point DFT of **`(x[n] − x[n + N/2]) W_N^n`**. The DIF butterfly is `(a, b) → (a + b, (a − b) W)`: the twiddle factor multiplies the *difference*, after it. Each DIF stage is the **transpose** of the DIT stage of the same span (checked for `N = 16`), so the DIF graph is the DIT graph with every arrow reversed; because the DFT matrix is symmetric, that is exactly why one needs bit-reversed input and the other produces bit-reversed output. The operation counts are identical.

The odd-`k` formula is a useful **shortcut** (it is how the handbook writes the 4-point and 6-point `X(1)` on pp. 3.74 – 3.75): for `k = 1`,

`N = 4:`  `X[1] = (x₀ − x₂) + W₄(x₁ − x₃)`

`N = 6:`  `X[1] = (x₀ − x₃) + W₆(x₁ − x₄) + W₆²(x₂ − x₅)`.

### 5.5 Other radices and mixed radix

The handbook's summary (p. 3.75) is: **radix 2 has a symmetric butterfly; for a radix other than 2, use the formula to generate the butterfly.** For `N = 6 = 2 × 3`, do three 2-point DFTs on the pairs `(x[n], x[n + 3])`, then combine them with 3-point DFTs: exactly the graph of **2019 Q28** (§10). The 3-point combination needs `W₃ = W₆²`, which is why `W₆²` appears on the third branch.

**Ex 6. `N = 8` by hand.** `x = {1, 1, 1, 1, 0, 0, 0, 0}`. The even samples `{1, 1, 0, 0}` and the odd samples `{1, 1, 0, 0}` have the same 4-point DFT, `E = O = {2, 1 − j, 0, 1 + j}`. Then

`X[0] = E[0] + O[0] = 4`,  `X[4] = E[0] − O[0] = 0`,
`X[1] = E[1] + W₈ O[1] = (1 − j)(1 + W₈) = 1 − 2.414 j`,  `X[5] = E[1] − W₈ O[1] = 1 + 0.414 j`

and the magnitudes agree with `|sin(πk/2) / sin(πk/8)|`, the transform of a four-sample rectangle (`|X[1]| = 2.613`).

---

## 6. FIR filters

**Notation change.** From here on `M` is the filter **order**: an FIR filter of order `M` has `M + 1` taps `h[0], …, h[M]`.

### 6.1 What an FIR filter is

`y[n] = Σ_{m=0}^{M} h[m] x[n − m]`,  `H(z) = Σ_{m=0}^{M} h[m] z^{−m}`

There is **no feedback**, so `H(z)` has only zeros (and `M` poles at `z = 0`, which do not affect the frequency response). The impulse response has finite length. Consequences:

- **Always BIBO stable**: `|y| ≤ Σ|h|` for `|x| ≤ 1`, and the input `x[n] = sign h[−n]` reaches that bound (verified). No stability test is ever needed.
- **Exactly linear phase is possible** (§6.2). Causal stable IIR filters cannot have exactly linear phase (a standard result, not checked here).
- It often needs **many more taps** than an IIR filter needs coefficients (§8.5).

### 6.2 Linear phase and the four types

If `h` is **symmetric**, `h[n] = h[M − n]`, or **antisymmetric**, `h[n] = −h[M − n]`, then

`H(e^{jΩ}) = e^{−jΩM/2} A(Ω)`  (symmetric),  `H(e^{jΩ}) = j e^{−jΩM/2} A(Ω)`  (antisymmetric),

with `A(Ω)` **real** (it can change sign). The phase is a straight line, so every frequency is delayed by the same **`M/2` samples** (a half-integer if `M` is odd): no phase distortion. The zeros come in **reciprocal** sets `(z₀, 1/z₀)`, and in conjugate pairs for real `h`.

| Type | `h` | `M` | Forced zeros | What it cannot be |
|---|---|---|---|---|
| I | symmetric | even | none | nothing: any filter type |
| II | symmetric | odd | `H(−1) = 0` | high-pass |
| III | antisymmetric | even | `H(1) = H(−1) = 0` | anything but band-pass |
| IV | antisymmetric | odd | `H(1) = 0` | low-pass |

(Each forced zero is checked numerically. The reason is the same in every case: evaluate the symmetry at `z = ±1`. For a symmetric `h` with odd `M`, the terms of `H(−1)` cancel in pairs.)

![The four linear-phase types: impulse response and real amplitude](figures/d13_fir_types.png)

**Ex 7. `h = {1, 2, 3, 2, 1}`.** `M = 4`, symmetric: **Type I**, delay `2`. It is `{1, 1, 1} * {1, 1, 1}` (two three-point sums in cascade), so

`H(e^{jΩ}) = e^{−j2Ω}(3 + 4 cos Ω + 2 cos 2Ω)`.

DC gain `9`; gain at `Ω = π`: `3 − 4 + 2 = 1`; and `H` has a **double zero** at each of `z = e^{±j2π/3}`, where `A = 0` exactly.

**Ex 8. The four-point moving average** `h = ¼{1, 1, 1, 1}`: `M = 3`, symmetric, **Type II**, delay `1.5` samples (not a whole number of samples; verified from the phase derivative). `H(−1) = 0` is forced, and its zeros are `j, −1, −j` (the fourth roots of unity except `1`). **2019 Q29** (Day 8 §7) has `h = {1, 0, 1}`: Type I, delay `1`, zeros at `z = ±j`, `H = 2 cos Ω e^{−jΩ}`.

---

## 7. FIR design by the window method

### 7.1 The recipe

1. Start from the ideal low-pass filter with cutoff `ω_c` (`H_d = 1` for `|Ω| < ω_c`, else `0`). Its impulse response, from the inverse DTFT, is
   **`h_d[n] = sin(ω_c n) / (π n)`**, with `h_d[0] = ω_c/π`: infinite in both directions, so **non-causal** and not realisable.
2. **Delay** it by `M/2` (so that it is symmetric about `n = M/2`) and **truncate** to `n = 0, …, M`: **`h[n] = h_d[n − M/2] · w[n]`**. With `M` even the result is a **Type I** linear-phase filter.
3. The window `w[n]` is one of the functions of §4.3. **Multiplying in time is convolving in frequency** (a *periodic* convolution of the ideal response with `W(e^{jΩ})`, verified numerically), so the window's main lobe **smears** the edge of the ideal response into a transition band, and its side lobes put **ripple** into the passband and the stopband.

![Ideal sinc and its windowed version; stopband level by window; Gibbs overshoot](figures/d13_window_design.png)

### 7.2 What the window decides

| Window | Peak stopband level | Transition width `Ω_s − Ω_p` | Comment |
|---|---|---|---|
| rectangular | `−21 dB` | `1.8π/M` | narrowest transition, worst ripple |
| Hann | `−44 dB` | `6.2π/M` | |
| Hamming | `−53 dB` | `6.6π/M` | |
| Blackman | `−75 dB` | `11.1π/M` | best ripple, widest transition |

(Measured here for `M = 40` and `M = 80` with `ω_c = 0.3π`; the transition width is measured between the edges where the ripple first leaves `±δ`, with `δ` the peak ripple. **Other books use other definitions and print slightly different constants.** The pattern is what matters, and it never changes.) Three facts that GATE-style questions turn on:

- **The stopband level is set by the window, not by `M`.** Doubling `M` from `40` to `80` changes each peak stopband level by under `0.7 dB` (verified). Only a better window lowers it.
- **The transition width is inversely proportional to `M`**: `Ω_s − Ω_p ≈ (constant) π/M`. A narrower transition needs more taps.
- **The gain at the design cutoff is `0.5` (`−6 dB`), not `0.707`.** The window method centres the transition on `ω_c` (measured `0.497` to `0.5000` for the four windows).

(The window's own side-lobe level of §4.3, for instance `−13 dB` for the rectangular window, is not the same number as the filter's stopband level, `−21 dB`: the filter response is the window's transform *integrated* over the passband, which smooths out the lobes.)

### 7.3 Gibbs

With the rectangular window (plain truncation) the passband overshoot is **`8.95 %`, whatever `M` is**: the peak gain is `1.104, 1.094, 1.091, 1.090` for `M = 20, 60, 200, 800`, converging from above to `1 + (1/π)Si(π) − 1/2 = 1.0895`, where `Si` is the sine integral. Longer filters make the ripples narrower, not smaller. Only a taper (a window) removes them.

### 7.4 Choosing `M`

**Ex 9. A Hamming low-pass with `ω_c = 0.3π`, at least `50 dB` of stopband attenuation, transition width at most `0.1π`.**

- The stopband: Hamming gives `−53 dB`, enough. Hann (`−44 dB`) is not enough, and neither is the rectangular window (`−21 dB`), **at any length**.
- The transition: `6.6π/M ≤ 0.1π` gives **`M ≥ 66`**, i.e. 67 taps, delay `33`. This is the textbook rule and the answer a GATE question would expect.
- A direct measurement shows that `M = 66` gives a transition of `0.1005π` (the rule is good to about `0.5 %` but not exact), with a `−52.5 dB` stopband. So if `0.1π` is a hard limit, `M = 68` (69 taps, delay `34`) is safe: `0.0974π`, `−55.5 dB`. `M = 64` would give `0.1051π`, clearly over.

---

## 8. IIR filter design

An **IIR** filter has feedback, poles, and an infinite impulse response. The design starts from a good **analog** filter and maps it to `z`.

### 8.1 The analog prototype: Butterworth

`|H_a(jω)|² = 1 / (1 + (ω/ω_c)^{2N})`

- **Maximally flat** in the passband.
- **`−3.01 dB` at `ω_c`** for every order `N` (`|H|² = ½`); the asymptotic slope is **`−20N dB/decade`** (verified for `N = 1, 2, 3, 4, 6`).
- The `N` poles lie on a **circle of radius `ω_c`** in the **left half-plane**, at the angles `π/2 + (2k + 1)π/(2N)`, `k = 0, …, N − 1`. `H_a(s) = ω_c^N / Π(s − s_k)`.
- **Order from the specification**: attenuation at most `A_p` dB at `ω_p` and at least `A_s` dB at `ω_s`:

  **`N ≥ log[(10^{A_s/10} − 1) / (10^{A_p/10} − 1)] / (2 log(ω_s/ω_p))`**, rounded **up**.

### 8.2 Impulse invariance

Sample the analog impulse response, `h[n] = h_a(nT)`. Each analog pole `s_k` becomes a digital pole **`z_k = e^{s_k T}`**: stable analog poles map inside the unit circle. But the frequency response is the analog one **aliased**:

`H(e^{jΩ}) = (1/T) Σ_k H_a( j(Ω + 2πk)/T )`

(verified for a test response with `h_a(0) = 0`; if `h_a` jumps at `t = 0`, as it does for `1/(s + 1)`, the alias sum corresponds to `h[0] = ½h_a(0⁺)`, so the true response is larger by that constant `½h_a(0⁺)`, also verified). So the method needs `H_a` to be negligible above `f_s/2`: it is fine for a low-pass filter with a steep enough roll-off, useless for a **high-pass** (the aliased tail never dies). **Example:** `H_a = 1/(s + 1)`, `T = 1`, gives `H(z) = 1/(1 − e^{−1}z^{−1})`. Its DC gain is `1.582`, not `1`, and `|H(e^{jπ})| = 0.731` against the analog `|H_a(jπ)| = 0.303`: the aliased tails of the analog response add in.

### 8.3 The bilinear transform

**`s = (2/T) (1 − z^{−1}) / (1 + z^{−1})`**, equivalently **`z = (1 + sT/2) / (1 − sT/2)`**.

**Where it comes from.** An integrator `1/s` done with the **trapezoidal rule** is `y[n] = y[n − 1] + (T/2)(x[n] + x[n − 1])`, i.e. `H(z) = (T/2)(1 + z^{−1})/(1 − z^{−1})`, which is `1/s` with `s` as above (verified: the recursion integrates a ramp exactly). So the bilinear transform replaces *every* integrator of the analog filter by a trapezoidal integrator.

**Properties** (each verified, the first on 2000 random points):

- **`Re s < 0 ⇔ |z| < 1`**: stable analog filters give stable digital filters, for every `T`.
- The **`jω` axis maps onto the unit circle, once**: **no aliasing**. `s = 0 → z = 1` and `s = ∞ → z = −1`. That is why a Butterworth low-pass of order `N` gets **`N` zeros at `z = −1`** (the image of `s = ∞`).
- It **warps the frequency axis**: **`Ω = 2 arctan(ωT/2)`**, equivalently **`ω = (2/T) tan(Ω/2)`**. For `ωT ≪ 1`, `Ω ≈ ωT`; the entire axis `0 ≤ ω < ∞` is squeezed into `0 ≤ Ω < π`.
- The digital response at `Ω` is an **exact sample of the analog response at the warped frequency** `(2/T) tan(Ω/2)`: the *map* only approximates `z = e^{sT}` (the two series agree through the `(sT)²` term and differ by `(sT)³/12`), but the *frequency response it produces* is exactly the analog one, read at a different frequency.

![The bilinear map, the warping curve, and one RC low-pass done two ways](figures/d13_bilinear.png)

**Pre-warping.** Band edges are moved by the warping, so **design the analog filter at the pre-warped edge** `ω = (2/T) tan(Ω/2)`. Without it, a cutoff designed as `ω_c T = 0.2π` lands at `2 arctan(0.1π) = 0.1938π`, a `3.1 %` error. With it, the digital cutoff is exactly where you put it: `|H(e^{jΩ_c})| = 1/√2`. For a piecewise-constant specification (low-pass, high-pass, band-pass, band-stop) the warping is then harmless: the bands keep their flat shapes and only their edges move. What the bilinear transform does **not** preserve is the **phase** (it is not linear) or the shape of a response such as a differentiator's.

**Ex 10. A first-order low-pass.** `H_a = ω_c/(s + ω_c)` with the pre-warped `ω_c = (2/T) tan(Ω_c/2)`. Write `K = tan(Ω_c/2)`. Substituting `s` gives

**`H(z) = b (1 + z^{−1}) / (1 − a z^{−1})`,  `a = (1 − K)/(1 + K)`,  `b = K/(1 + K)`.**

- `Ω_c = π/2`: `K = 1`, `a = 0`, `b = ½`: `H(z) = (1 + z^{−1})/2`, the two-point moving average (`|H(e^{jπ/2})|² = cos²(π/4) = ½`).
- `Ω_c = π/4`: `K = 0.41421`, `a = 0.41421`, `b = 0.29289` (identical to `scipy.signal.butter(1, 0.25)`).

Both have DC gain `1`, a zero at `z = −1` (gain `0` at `Ω = π`), and `|H(e^{jΩ_c})| = 1/√2` exactly.

**Ex 11. What pre-warping prevents.** Take `H_a(s) = 1/(s + 1)` (`−3 dB` at `ω = 1`) and `T = 1` with **no** pre-warping. Substituting `s = 2(1 − z^{−1})/(1 + z^{−1})` gives

`H(z) = (1 + z^{−1}) / (3 − z^{−1})`  (DC gain `1`, zero at `z = −1`).

Its `−3 dB` point is where the warped frequency `2 tan(Ω/2)` equals `1`: **`Ω = 2 arctan(½) = 0.9273 rad = 0.295π`**, not `1 rad`. To put the `−3 dB` point at `Ω = 1` the analog prototype must be designed at `ω_c = 2 tan(½) = 1.0926`. (`|H(e^{jπ/2})| = 1/√5 = 0.4472` is the analog magnitude at the warped frequency `2 tan(π/4) = 2`.)

### 8.4 A complete design

**Specification:** `−1 dB` or better at `Ω ≤ 0.2π`, `−15 dB` or worse at `Ω ≥ 0.3π`, Butterworth, bilinear, `T = 1`.

1. Pre-warp: `ω_p = 2 tan(0.1π) = 0.6498`, `ω_s = 2 tan(0.15π) = 1.0191`.
2. Order: `N = log[(10^{1.5} − 1)/(10^{0.1} − 1)] / (2 log(1.0191/0.6498)) = 5.30`, so **`N = 6`** (`scipy.signal.buttord` agrees).
3. Choose `ω_c` so that the passband is met exactly: `ω_c = ω_p/(10^{0.1} − 1)^{1/12} = 0.7273` (digital `0.2220π`).
4. Map the six poles `s_k` by `z = (1 + s/2)/(1 − s/2)`. The six zeros are all at `z = −1`.

The result equals `scipy.signal.butter`'s and has `−1.000 dB` at `0.2π` and `−17.7 dB` at `0.3π` (the stopband specification is exceeded, because `N` was rounded up). All six poles are inside the unit circle, the DC gain is `1`, the gain at `π` is `0`. Its **group delay is not constant** (over the passband `0` to `0.2π` the largest value is `1.82` times the smallest): the price of the short length.

![The order-6 Butterworth design: magnitude, pole-zero plot, group delay against a linear-phase FIR](figures/d13_iir_design.png)

### 8.5 FIR against IIR

| | FIR | IIR |
|---|---|---|
| Stability | **always** | must be designed in (poles inside the unit circle) |
| Phase | **exactly linear** possible (symmetric `h`) | not linear (group delay varies) |
| Length for a sharp response | **long** | short |
| Design | window method, frequency sampling, optimal (Parks-McClellan) | from an analog filter: impulse invariance, bilinear |
| Structure | feed-forward only | feedback: quantisation and limit-cycle issues |

**One specification, several designs** (*pass* `0.2π` within `1 dB`, *stop* `0.25π` at `40 dB`), with the orders from scipy's estimate functions:

| Design | Order or length |
|---|---|
| Butterworth (bilinear) | order `22` |
| Chebyshev type I | order `9` |
| elliptic | order `5` |
| FIR, equiripple (Parks-McClellan), Kaiser's estimate | about `47` taps |
| FIR, Kaiser window (`kaiserord`; designed for `40 dB` in **both** bands, so conservative) | `91` taps |

(Chebyshev and elliptic filters trade a flat response for a sharper edge; they are named here only for the comparison.) The IIR filters are much shorter, but only the FIR ones can have exactly linear phase. The count of *taps* is not the count of *multiplications*: a symmetric FIR filter needs only about half as many multiplications as it has taps.

---

## 9. How the day fits together

| Object | Time | Frequency | Link |
|---|---|---|---|
| Fourier transform | continuous, aperiodic | continuous, aperiodic | Day 10 |
| Fourier series | continuous, periodic | discrete, aperiodic | Day 9 |
| DTFT | discrete, aperiodic | continuous, **periodic** | Day 12 |
| DTFS / **DFT** | discrete, **periodic** | discrete, **periodic** | today: `X[k] = N c_k` |

**Sampling in one domain makes the other domain periodic.** Sampling in time (Day 10) repeats the spectrum and causes **frequency aliasing**. Sampling in frequency (the DFT) repeats the time sequence and causes **time aliasing**: circular convolution (§3) and the folding of a too-long sequence (§1.2). Every result of the day is one of these two statements, or the consequence of `z = e^{j2πk/N}` being the `N`-th roots of unity.

---
## 10. Past-year questions (all solved, all consistent with the official keys)

Papers and keys: `02_Previous_Year_Papers/<year>/`. **Try each question from the paper first.** The 2019, 2020 and 2021 papers are scanned, and so are the 2019 and 2021 keys: I read the scanned pages by eye, and the options of the figure question (2019 Q28) are described below **as I read the figure**.

| # | Question | Marks | Official answer | Concept it tests |
|---|---|---|---|---|
| 1 | 2019 Q28 (MCQ) | 2 | **C** (scanned key) | Six-point FFT graph: the odd-`k` output takes the *differences* `x[n] − x[n + 3]` with weights `W₆^n` |
| 2 | 2020 Q29 (MCQ) | 2 | **C** | DFT of a sampled cosine: the bin is `f/(f_s/N)` |
| 3 | 2021 Q5 (MCQ) | 1 | **C** (scanned key) | Linear against circular convolution: only the last sample has no alias |
| 4 | 2022 Q55 (NAT) | 2 | 7.9 to 8.1 | `DFT(DFT(x)) = N x[(−n) mod N]` |
| 5 | 2024 Q59 (NAT) | 2 | 112 | `F⁴ = N² I`, and `Y[0]` is the sum of `y` |

Total: **9 marks**. A question from another day that uses this day's tools: **2019 Q29** (a three-tap filter that blocks `e^{±jπn/2}`: the zeros of `H(e^{jΩ})`; answered in Day 8 §7, and §6 here shows why `h = {1, 0, 1}` is a Type I filter with zeros at `±j`). **No past question on FIR or IIR design** turned up in 2019 – 2026 (see §15 for how thoroughly I looked).

### 2019 Q28: a six-point FFT flow graph
Consider a six-point decimation-in-time FFT for which the signal-flow graph corresponding to `X[1]` is shown in the figure. Let `W₆ = exp(−j2π/6)`. What should be the values of the coefficients `a₁, a₂, a₃` in terms of `W₆` so that `X[1]` is obtained correctly? As I read the figure, the inputs enter in the order `x[0], x[3], x[1], x[4], x[2], x[5]` into three 2-point butterflies, each with a `−1` on its lower branch, and `a₁, a₂, a₃` multiply the three **lower** outputs on the way to `X[1]`. (A) `a₁ = −1, a₂ = W₆, a₃ = W₆²`; (B) `a₁ = 1, a₂ = W₆², a₃ = W₆`; (C) `a₁ = 1, a₂ = W₆, a₃ = W₆²`; (D) `a₁ = −1, a₂ = W₆², a₃ = W₆`.

![2019 Q28: only the difference outputs reach X[1]; the six twiddle factors on the unit circle](figures/d13_pyq_2019q28.png)

Each lower output of a butterfly is a **difference**: `x[0] − x[3]`, `x[1] − x[4]`, `x[2] − x[5]` (the `−1` labels belong to the butterflies; they are not the coefficients). Now write `X[1]` from the definition and use `W₆³ = −1`, so `W₆^{n+3} = −W₆^n`:

`X[1] = Σ_{n=0}^{5} x[n]W₆^n = Σ_{n=0}^{2} (x[n] − x[n + 3]) W₆^n = (x₀ − x₃)·1 + (x₁ − x₄) W₆ + (x₂ − x₅) W₆²`.

So **`a₁ = W₆⁰ = 1`, `a₂ = W₆`, `a₃ = W₆²`: option C.** (A) and (D) use `−1` on the first branch (they confuse the butterfly's `−1` with the coefficient); (B) swaps `W₆` and `W₆²`. The same expression is printed in the handbook, p. 3.75. The verifier builds the whole `2 × 3` graph, checks it against numpy for all six outputs, and finds that only option C reproduces `X[1]` on random data.

### 2020 Q29: the DFT of a sampled cosine
A finite-duration discrete-time signal `x[n]` is obtained by sampling `x(t) = cos(200πt)` at `t = n/400`, `n = 0, 1, …, 7`. The 8-point DFT of `x[n]` is defined as `X[k] = Σ_{n=0}^{7} x[n] e^{−jπkn/4}`, `k = 0, …, 7`. Which statement is TRUE? (A) All `X[k]` are non-zero. (B) Only `X[4]` is non-zero. (C) Only `X[2]` and `X[6]` are non-zero. (D) Only `X[3]` and `X[5]` are non-zero.

![2020 Q29: the eight samples and their DFT](figures/d13_pyq_2020q29.png)

`cos(200πt)` is a `100 Hz` tone, the sampling rate is `400 Hz`, and the bin spacing is `400/8 = 50 Hz`. The tone is **exactly** `100/50 = 2` bins up, so the eight samples hold exactly two cycles (`x[n] = cos(πn/2) = {1, 0, −1, 0, 1, 0, −1, 0}`), no leakage, and the only non-zero bins are `k = 2` and its mirror `k = 6`, each equal to `N/2 = 4`: **option C**. The others are what you would see at other frequencies: bin `4` is the Nyquist frequency `200 Hz`, bins `3` and `5` are `150 Hz` and `250 Hz`. (Option A is the leakage picture of §4: it would need a tone between bins.)

### 2021 Q5: linear against circular convolution
Consider two 16-point sequences `x[n]` and `h[n]`. Let the linear convolution of `x[n]` and `h[n]` be denoted by `y[n]`, while `z[n]` denotes the 16-point inverse DFT of the product of the 16-point DFTs of `x[n]` and `h[n]`. The value(s) of `k` for which `z[k] = y[k]` is/are: (A) `k = 0, 1, 2, …, 15`; (B) `k = 0`; (C) `k = 15`; (D) `k = 0` and `k = 15`.

![2021 Q5: the 31-sample linear convolution and its 16-point fold](figures/d13_pyq_2021q5.png)

The IDFT of `X[k]H[k]` is the 16-point **circular** convolution, which is the linear convolution **folded**: `z[k] = y[k] + y[k + 16]`, `k = 0, …, 15`. The linear convolution `y` has `16 + 16 − 1 = 31` samples, `y[0], …, y[30]`. So for `k = 0, …, 14` the second term `y[k + 16]` is a genuine sample (indices `16 … 30`) and `z[k] ≠ y[k]` for generic data, but for `k = 15` the partner `y[31]` **does not exist**, so `z[15] = y[15]`: **option C**. In particular `k = 0` fails, because `z[0] = y[0] + y[16]` (so (B) and (D) are out), and (A) would need `N ≥ 31`. The verifier confirms on random sequences that `z[k] = y[k]` holds at `k = 15` and nowhere else. (If both sequences happened to be zero beyond `n = 7`, the alias would vanish and every `k` would agree: the question asks what is guaranteed for arbitrary sequences.)

### 2022 Q55 and 2024 Q59: the DFT of the DFT
**2022 Q55.** For `x = [x[0], …, x[7]]`, the 8-point DFT is `X[k] = Σ x[n] exp(−j(2π/8)nk)`. If `x = [1, 0, 0, 0, 2, 0, 0, 0]` and `y = DFT(DFT(x))`, the value of `y[0]` is ______ (one decimal place). **2024 Q59.** `y[n] = F{F{F{F{x[n]}}}}` for the `N`-point DFT `F`. For `x[n] = {1, 2, 1, 3}`, the value of `Y[0]` is ______.

![2022 Q55 (top) and 2024 Q59 (bottom): the DFT applied twice and four times](figures/d13_pyq_repeated_dft.png)

Use §2.1: **`F{F{x}}[n] = N x[(−n) mod N]`**, so **`F⁴x = N² x`**.

- **2022 Q55:** `y[0] = 8 · x[0] = 8` (the sample at `n = 0` stays where it is under time reversal). Direct check: `X[k] = 1 + 2e^{−jπk} = 1 + 2(−1)^k = {3, −1, 3, −1, …}`, and `y[0] = Σ_k X[k] = 4·3 − 4 = 8`. (Also `y[4] = 8·x[4] = 16`.) **The tempting wrong answer is `3`**, which is `X[0] = Σx`, the first DFT only. Key **7.9 to 8.1**.
- **2024 Q59:** `y = F⁴x = N² x = 16 x = {16, 32, 16, 48}`. **The trap:** `y[0] = 16`, but the question asks for **`Y[0]`, the DFT of `y` at `k = 0`**, which is the sum of `y`: `16 + 32 + 16 + 48 = 112`. Equivalently `Y[0] = 16 Σ x[n] = 16 · 7 = 112`. Key **112**.

---

## 11. Practice (answers at the end of this section)

**P1.** Find the 4-point DFT of `{3, 1, 0, 2}` and check it with Parseval's relation.

**P2.** `x = {1, 2, 3, 4}`, `h = {1, −1}`. Find the linear convolution, the 4-point circular convolution, and the smallest `N` for which the circular result equals the linear one.

**P3.** `f_s = 16 kHz`, `N = 512`. What is the bin spacing? In which bin is a `3.5 kHz` tone? What is the smallest power-of-two `N` that lets a rectangular window separate two tones `100 Hz` apart?

**P4.** Design a first-order digital low-pass filter with a `1 kHz` cutoff at `f_s = 8 kHz` by the bilinear transform with pre-warping. Give `H(z)` and the analog cutoff you must design at.

**P5.** How many complex multiplications do a direct DFT and a radix-2 FFT need for `N = 4096`? What is the ratio?

**P6.** Classify `h₁ = {1, 3, 3, 1}`, `h₂ = {1, 0, −1}`, `h₃ = {2, 1, −1, −2}` and `h₄ = {1, 2, 3, 2, 1}` as Type I – IV, give each group delay, and say which of `H(1)`, `H(−1)` is forced to zero.

<details><summary><b>Answers</b></summary>

**P1.** `X[0] = 6`, `X[1] = 3 + (1)(−j) + 0 + 2(j) = 3 + j`, `X[2] = 3 − 1 + 0 − 2 = 0`, `X[3] = 3 − j`. So **`X = {6, 3 + j, 0, 3 − j}`**. Parseval: `Σ|x|² = 9 + 1 + 0 + 4 = 14` and `(1/4)(36 + 10 + 0 + 10) = 14` ✓.

**P2.** Linear: `{1, 1, 1, 1, −4}` (five samples). Circular `N = 4`: the fifth sample wraps onto `n = 0`: **`{−3, 1, 1, 1}`**. `N ≥ L + M − 1 = 4 + 2 − 1 = 5` makes them equal.

**P3.** `Δf = 16000/512 = 31.25 Hz`. `3500/31.25 = 112`: **bin 112** exactly. Two tones `100 Hz` apart need `Δf ≤ 100 Hz`, so `N ≥ 16000/100 = 160`: the smallest power of two is **256** (this is the rule of thumb for a rectangular window; a tapered window needs more).

**P4.** `Ω_c = 2π(1000)/8000 = π/4`. `K = tan(Ω_c/2) = tan(π/8) = 0.41421`. `H(z) = b(1 + z^{−1})/(1 − a z^{−1})` with `a = (1 − K)/(1 + K) = 0.41421` and `b = K/(1 + K) = 0.29289`. The analog cutoff to design at is `(2/T) tan(Ω_c/2) = 16000 tan(π/8) = 6627.4 rad/s = 1054.8 Hz`, **not** `1000 Hz`.

**P5.** Direct: `N² = 16,777,216`. FFT: `(N/2) log₂ N = 2048 × 12 = 24,576`. Ratio `2N/log₂N = 8192/12 =` **682.7**.

**P6.** `h₁`: symmetric, `M = 3`: **Type II**, delay `1.5`, `H(−1) = 1 − 3 + 3 − 1 = 0` (forced). `h₂`: antisymmetric, `M = 2`: **Type III**, delay `1`, `H(1) = H(−1) = 0` (forced both). `h₃`: antisymmetric, `M = 3`: **Type IV**, delay `1.5`, `H(1) = 0` forced (`H(−1) = 2`). `h₄`: symmetric, `M = 4`: **Type I**, delay `2`, nothing forced (`H(1) = 9`, `H(−1) = 1`).

</details>

---

## 12. The mistakes that cost marks (checklist)

**The DFT**
- [ ] Putting the `1/N` in the **forward** transform. It is in the inverse; `X[0]` is just `Σx`.
- [ ] Reading the bin number as `f/f_s`. The bin is `k = f/(f_s/N) = fN/f_s`.
- [ ] Forgetting that bins above `N/2` are **negative** frequencies (bin `N − k` is `−k`), and that a real input gives `X[N − k] = X*[k]`.
- [ ] Forgetting the modulo: a circular shift wraps the end to the front, and `x[(−n) mod N]` keeps `x[0]` in place.
- [ ] `F{F{x}} = x[−n]`. It is **`N x[(−n) mod N]`**: forgetting the factor `N` or the reversal.
- [ ] Answering `y[0]` when the question asks for `Y[0]` (2024 Q59): one is a sample, the other is the sum of all samples.
- [ ] Parseval without the `1/N`: `Σ|x|² = (1/N)Σ|X|²`.
- [ ] Expecting a clean single line from a tone that does not fit a whole number of cycles in the record: it **leaks**. Zero-padding does not cure leakage; a window reduces it.
- [ ] Believing zero-padding improves **resolution**. It interpolates; only a longer record separates close tones.

**Circular convolution**
- [ ] Giving the circular convolution `2N − 1` points. It has `N`.
- [ ] Using `N = max(L, M)`. The circular result equals the linear one only for `N ≥ L + M − 1`; one sample short still wraps.
- [ ] Multiplying the DFTs of sequences padded to different lengths.
- [ ] In overlap-save, keeping the corrupted samples: the first `M − 1` outputs of every block are discarded.

**The FFT**
- [ ] `N log₂ N` complex **multiplications**. It is `(N/2) log₂ N` multiplications and `N log₂ N` additions.
- [ ] Mixing the orders: **DIT = bit-reversed in, natural out**; **DIF = natural in, bit-reversed out**.
- [ ] In a flow graph, taking the `−1` on a butterfly branch for the coefficient (2019 Q28). The `−1` makes the *difference*; the coefficient is the twiddle factor `W_N^n`.
- [ ] In the DIF butterfly, multiplying the *sum* by the twiddle factor. The twiddle factor multiplies the **difference**.

**FIR and windows**
- [ ] Taking the group delay as `(M + 1)/2` (or `M`) for a filter of **order** `M`. It is **`M/2`**, and a half-integer for odd `M`.
- [ ] Asking a Type II filter for a high-pass, or a Type III / Type IV filter for a low-pass (the forced zeros of §6.2).
- [ ] Thinking that a longer filter removes **Gibbs ripple**. The overshoot stays `8.95 %`; only a taper lowers it.
- [ ] Thinking that a larger `M` lowers the **stopband level**. It is set by the window; `M` sets the transition width `∝ 1/M`.
- [ ] Expecting `−3 dB` at the design cutoff of a window-method filter. It is `−6 dB` (gain `0.5`).

**IIR**
- [ ] Forgetting to round the Butterworth order **up**.
- [ ] `−3 dB` at the cutoff is true for **every** Butterworth order (not `−1 dB`, not `−6 dB`).
- [ ] Using `Ω = ωT` in the bilinear transform. The map is `Ω = 2 arctan(ωT/2)`; pre-warp the band edges with `ω = (2/T) tan(Ω/2)`.
- [ ] Saying the bilinear transform aliases. It maps the `jω` axis onto the circle **once**: no aliasing, but the axis is warped.
- [ ] Using impulse invariance for a **high-pass** filter (the aliasing never dies), or forgetting that only the **poles** map by `z = e^{sT}`, not the zeros.
- [ ] Forgetting that an FIR filter is **always stable** and that an IIR filter is stable only if its poles are inside `|z| = 1`.

---

## 13. One-page formula sheet (copy this)

```
DFT (N points)        X[k] = sum_{n=0}^{N-1} x[n] W^{kn},   W = W_N = e^{-j 2 pi / N}
inverse               x[n] = (1/N) sum_k X[k] W^{-kn}
twiddle factors       W^N = 1,  W^{N/2} = -1,  W^{k+N/2} = -W^k,  W_N^2 = W_{N/2}
                      W_4 = -j,  W_8 = (1-j)/sqrt2,  W_6 = 1/2 - j sqrt3/2
bins                  bin k  <->  Omega_k = 2 pi k / N,  f_k = k f_s / N,  spacing f_s / N = 1 / (N T_s)
DFT = DTFT samples    X[k] = X(e^{j 2 pi k / N})   (length <= N);  X[k] = N c_k  (Fourier series)
DC, Nyquist           X[0] = sum x[n],   X[N/2] = sum (-1)^n x[n]
pairs                 e^{j 2 pi m n / N} -> N delta[k - m];   cos -> N/2 at k = m and N - m;   delta[n - n0] -> W^{k n0}
real x                X[N-k] = X*[k]
shift                 x[(n-m) mod N] -> W^{km} X[k];   e^{j 2 pi l n / N} x[n] -> X[(k-l) mod N]
reversal, conj        x[(-n) mod N] -> X[(-k) mod N];   x*[n] -> X*[(-k) mod N]
circular convolution  (x (*) h)[n] = sum_m x[m] h[(n-m) mod N]  <->  X[k] H[k];   x[n] y[n] <-> (1/N) X (*) Y
wrap-around           y_c[n] = sum_r y[n + r N]   (linear y has L + M - 1 samples)
                      circular = linear   iff   N >= L + M - 1
Parseval              sum |x|^2 = (1/N) sum |X|^2
DFT of the DFT        F{F{x}}[n] = N x[(-n) mod N],   F^4 x = N^2 x
zero-stuffing         x[n/2] (length 2N) -> X[k mod N];   repeat [x, x] -> 2 X[k/2] (even k), 0 (odd k)
resolution            two tones need a spacing of about f_s / N (rectangular window); zero-padding only interpolates
windows (length N)    main lobe (null to null):  rect 4 pi/N,  Bartlett, Hann, Hamming about 8 pi/N,  Blackman about 12 pi/N
                      peak side lobe:            -13, -26.5, -31.5, -42.5, -58 dB   (side-lobe level independent of N)
FFT (radix 2)         E, O = N/2-point DFTs of even, odd samples
   DIT                X[k] = E[k] + W^k O[k],   X[k + N/2] = E[k] - W^k O[k]     input bit-reversed, output natural
   DIF                X[2r] = DFT_{N/2}{x[n] + x[n+N/2]},  X[2r+1] = DFT_{N/2}{(x[n] - x[n+N/2]) W^n}   input natural, output bit-reversed
   counts             log2 N stages;  N/2 butterflies per stage;  (N/2) log2 N complex multiplications;  N log2 N complex additions
   N even, odd k      X[k] = sum_{n<N/2} (x[n] - x[n+N/2]) W^{kn};   N = 6:  X[1] = (x0-x3) + W6 (x1-x4) + W6^2 (x2-x5)

FIR (order M)         H(z) = sum_{m=0}^{M} h[m] z^-m;  always stable;  group delay M/2 if h[n] = +-h[M-n]
   Type I  II         symmetric,     M even / odd;   II:  H(-1) = 0 (no high-pass)
   Type III  IV       antisymmetric, M even / odd;   III: H(1) = H(-1) = 0;   IV: H(1) = 0 (no low-pass)
window method         h_d[n] = sin(wc n)/(pi n);   h[n] = h_d[n - M/2] w[n], n = 0..M
                      window        stopband      transition (ws - wp)
                      rectangular   -21 dB        1.8 pi / M      Gibbs overshoot 8.95 % for every M
                      Hann          -44 dB        6.2 pi / M
                      Hamming       -53 dB        6.6 pi / M
                      Blackman      -75 dB        11.1 pi / M
                      gain at wc is 0.5 (-6 dB);  stopband set by the window, transition ~ 1/M

Butterworth           |H(jw)|^2 = 1/(1 + (w/wc)^{2N});  -3.01 dB at wc;  slope -20N dB/decade;  poles on |s| = wc, left half
   order              N >= log[(10^{As/10} - 1)/(10^{Ap/10} - 1)] / (2 log(ws/wp)),  round UP
impulse invariance    h[n] = h_a(nT);  pole s_k -> z_k = e^{s_k T};  H(e^{jOm}) = (1/T) sum_k H_a(j(Om + 2 pi k)/T)  (aliasing)
bilinear              s = (2/T)(1 - z^-1)/(1 + z^-1),   z = (1 + sT/2)/(1 - sT/2)
                      Re s < 0  <=>  |z| < 1;  jw axis -> unit circle once;  s = inf -> z = -1
                      Om = 2 arctan(w T / 2),   w = (2/T) tan(Om / 2)     (prewarp the edges)
first-order LP        K = tan(Oc/2);   H(z) = b (1 + z^-1)/(1 - a z^-1),   a = (1-K)/(1+K),   b = K/(1+K)
```

---

## 14. Self-test before you move to Day 14

You are ready if you can, **without looking**:

- [ ] write the `N`-point DFT and its inverse, state where the `1/N` goes, and compute the 4-point DFT of a short sequence by hand
- [ ] say which frequency bin `k` is, give the bin spacing, and place a tone in its bin (2020 Q29)
- [ ] state that the DFT samples the DTFT at the `N`-th roots of unity, and what happens to a sequence longer than `N`
- [ ] write the properties of §2 (circular shift, frequency shift, reversal, conjugate symmetry, convolution, multiplication, Parseval) and the DFT of the DFT (2022 Q55, 2024 Q59)
- [ ] compute a circular convolution, say when it equals the linear one, and use overlap-add and overlap-save (2021 Q5)
- [ ] explain leakage, say what zero-padding does and does not do, and state the window trade-off
- [ ] derive the radix-2 butterfly (DIT and DIF), give the operation counts, and state the input and output orders (2019 Q28)
- [ ] classify an FIR filter into Type I – IV from its taps, give its delay and its forced zeros
- [ ] design a window-method low-pass filter: pick the window from the stopband, `M` from the transition width, and state the gain at the cutoff
- [ ] describe Butterworth filters, find the order from a specification, and explain impulse invariance and its aliasing
- [ ] write the bilinear transform, prove it preserves stability, derive the warping, pre-warp a band edge, and design a first-order filter
- [ ] score at least 17/20 on `Day13_Conceptual_Questions.md`, and then take the timed Signals set

**Day 14 preview: Control Systems begins.** Everything from Day 11 carries over: a **transfer function** `G(s) = Y(s)/U(s)` is the same `H(s)` with its poles and zeros, a **feedback loop** has the closed-loop transfer function `G/(1 + GH)`, and a block diagram or **signal flow graph** is reduced to one transfer function by the rules (or by Mason's gain formula) of the handbook, pp. 4.1 – 4.7. The new habit is to ask "what does feedback do to the poles?", and it is the thread of the whole control block: response (Days 15 – 16), root locus (Day 17), frequency response (Day 18), state space and compensation (Day 19).

---

## 15. Sources and further reading

**Pages read for this note.** Research passes read the Wikipedia pages below through a page-reading tool. I give the coverage of each and mark what came back verbatim; the quoted phrases are as that tool returned them. Every statement that matters was also verified numerically in this repository.

- [Wikipedia: Discrete Fourier transform](https://en.wikipedia.org/wiki/Discrete_Fourier_transform). **Read in part:** about 35 % (39,935 of 114,971 characters) came back verbatim; the rest came back only as a summary, which I did not rely on. From the verbatim part: the definition and the inverse with the `1/N` factor; the DFT as samples of the DTFT; the circular-shift (linear-phase) theorem; Parseval's theorem with the `1/N`; the convolution theorem; and the frequency resolution as the reciprocal of the record length. **Not on the read part:** the conjugate symmetry of a real input, the padded length `L + M − 1`, zero-padding and leakage, and the `N²` against `N log N` operation counts. Those are in the handbook (symmetry, counts) or derived and verified here.
- [Wikipedia: Circular convolution](https://en.wikipedia.org/wiki/Circular_convolution). **Read in full** (about 21,996 characters). It gives the periodic-summation definition, the use of the FFT, and the overlap-save and overlap-add examples (a 1024-point block and a 201-tap filter with 200 edge samples discarded, which agrees with the rule of §3.4: `M − 1` samples are lost). It gives **no** DFT-product theorem and **no** general padding length, so the rule `N ≥ L + M − 1` is derived and verified here.
- [Wikipedia: Bilinear transform](https://en.wikipedia.org/wiki/Bilinear_transform) (about 36,090 characters, read in full), [Wikipedia: Finite impulse response](https://en.wikipedia.org/wiki/Finite_impulse_response) (about 36,575, read in full) and [Wikipedia: Cooley–Tukey FFT algorithm](https://en.wikipedia.org/wiki/Cooley%E2%80%93Tukey_FFT_algorithm) (53,689 characters in all; the first 39,927 came back verbatim and the rest was only references and page footer). From them: the map `s = (2/T)(z − 1)/(z + 1)`, the left half-plane going to the inside of the unit circle and the `jω` axis to the unit circle, the warping `ω_a = (2/T) tan(ω_d T/2)`, "pre-warping" and the absence of aliasing; for the FIR page, finite duration, no feedback, inherent stability, symmetric coefficients giving linear phase with a constant group delay, and the window method as truncation of the sinc; for the FFT page, the radix-2 decimation in time with the even/odd split and butterflies, `O(N log N)` cost, bit reversal, and mixed radix in general. **Defects the reading flagged, none of which I used:** the bilinear page calls the map both an "approximant" and an "exact mapping" (§8.3 separates the two: the *map* approximates `e^{sT}`, the *frequency response* is an exact, warped, sample of the analog one); a garbled pre-warping formula; a range `−π/T < ω_d < +π/T` with `T` in the wrong place; a `<` where `≪` was meant; a sentence tying stability to the transfer function being proper; and inconsistent wording about bit reversal in decimation in time against decimation in frequency (§5.3 is checked by implementation). **Not on the read parts:** the antisymmetric linear-phase types, the Hann, Hamming and Blackman windows and their lobe trade-off, complex-multiplication counts, and a worked six-point example.
- **Gate-O-Pedia handbook** (`01_Notes/`), pp. 3.69 – 3.76. I read the text extraction of those eight pages (Greek letters and some symbols are lost) and compared structure and content: the definition and the twiddle factor (p. 3.69); the matrix method for `N = 2, 3, 4` (p. 3.70); the properties, the conjugate property and the DFT of the DFT (p. 3.71); the symmetry table, and circular convolution by the column and the row methods (p. 3.72); time expansion, the relation `X(K) = N C_K` to the Fourier-series coefficients, and the cost of direct evaluation (p. 3.73); the 4-point and 6-point `X(1)` (pp. 3.74 – 3.75); the radix summary (p. 3.75); and the radix-2 butterfly counts (p. 3.76). **Two loose points:** p. 3.76 is headed "Radix N" but the counts printed there are the radix-2 counts, and p. 3.69 writes "length n" and "length K" where `N` is meant; I found no error of substance. The text extraction of the `F⁴ = N²` line on p. 3.71 is garbled, so that result rests on the derivation and the check here. The handbook has **no** material on FIR or IIR filter design, windows, leakage, or the bilinear transform, so §4, §6, §7 and §8 are built here.

**Standard results not taken from those pages, so derived and verified in this repository** (`tools/verify_day13.py`): the DFT matrix and `F F* = N I`; the DFT as samples of the DTFT and the folding of a longer sequence; every property of §2 on random sequences; `F² = N·(time reversal)`, `F⁴ = N² I` and the eigenvalues; circular convolution as the wrapped linear convolution, `N ≥ L + M − 1`, overlap-add and overlap-save; the leakage numbers of §4.2, the window formulas against numpy, the main-lobe widths and side-lobe levels, and their independence of `N`; the DIT and DIF derivations, the operation counts by instrumented implementations for `N = 2 … 1024`, bit reversal, the in-place orders, the transpose relation between the two graphs, and the six-point `2 × 3` graph; the four linear-phase types, their forced zeros and group delays; the window-method measurements (stopband levels, transition widths, gain `0.5` at the cutoff, the Gibbs overshoot and its limit `1.0895`), and the design of Ex 9; the Butterworth facts, the order formula and the worked design (against `scipy.signal.butter` and `buttord`); the bilinear transform (stability on 2000 random points, the unit circle, the warping, the trapezoidal-rule derivation, Ex 10 – Ex 11, P4); impulse invariance (including the half-sample correction for a jump at `t = 0`); the filter orders of §8.5 (from scipy's estimate functions); every worked example, practice answer, conceptual-question answer and past-year solution; and the timed set `Day13_Timed_Signals_PYQ_Set.md` (its 24 questions: the PDF page of each, and the type, marks and answer of each against the day notes and, for the 17 with a text-layer key, against the official answer-key PDFs).

**Not verified numerically:** the statement that a causal stable IIR filter cannot have exactly linear phase, and the qualitative remarks that impulse invariance cannot give a high-pass and that only a taper removes Gibbs ripple (standard; the windowed designs show the effect but I did not test the general claim); Chebyshev, elliptic, frequency-sampling and Parks-McClellan designs are only named (the filter orders and lengths quoted for them come from scipy's estimate functions and Kaiser's formula, not from designs I built). The window constants of §7.2 were **measured here** with one definition of the transition width; other books print slightly different constants.

**About the answer keys.** The 2020 key and the 2022 – 2024 keys have a text layer and were read directly: 2020 Q29 is C, 2022 Q55 is 7.9 to 8.1, and 2024 Q59 is 112. The 2019 and 2021 keys are scanned images, which I read **by eye**: 2019 Q28 is C and 2021 Q5 is C. The 2019, 2020 and 2021 question papers are scanned too: I read 2019 Q28, 2020 Q29 and 2021 Q5 from the page images, and the figure of 2019 Q28 is described as I read it. **The claim that no past question is on FIR or IIR design** rests on the question map I built from the text layers of 2022 – 2026 and the OCR text of the scanned 2019 – 2021 papers; a question that the OCR garbled could have escaped it.

**Recommended practice:** Gate-O-Pedia pp. 3.69 – 3.76, read after this note and with the cautions above in mind (it covers the DFT and the FFT only); for filter design, a standard DSP text or the NPTEL/MIT OCW digital signal processing lectures (I did not extract their text for this note); and the timed set `Day13_Timed_Signals_PYQ_Set.md` to finish the Signals block.
