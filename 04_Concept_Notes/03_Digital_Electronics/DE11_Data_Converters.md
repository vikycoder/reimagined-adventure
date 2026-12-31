# Digital Day 11 — Data Converters: Resolution and the Two Step Conventions, Quantisation Noise, SNR and ENOB, DACs (Weighted-Resistor and R-2R), Sample-and-Hold, ADCs (Counter, Successive-Approximation, Flash, Dual-Slope)

**Covers:** the chain sample → hold → quantise → encode and the vocabulary (resolution, LSB, full scale, % resolution `100 / (2^n - 1)`, dynamic range) · the **two conventions for the size of one step** (`V_FS / (2^n - 1)` and `V_R / 2^n`), how far apart they are and which one a question means · quantisation: the staircase, the error limits, the noise power `Δ² / 12`, `SQNR = 6.02 N + 1.76 dB`, the `6.02 N` of an input that fills the range, a smaller signal, `ENOB = (SINAD - 1.76) / 6.02`, aliasing and the data rate · the weighted-resistor DAC (formula, step, resistor spread, the current it draws) · the R-2R ladder in voltage mode and in current mode (why every leg is `2R`, the Thevenin equivalent, a solved ladder, the constant current of the current mode) · DAC errors: DNL, INL, monotonicity, the major carry and the accuracy of the MSB branch · the sample-and-hold circuit: the capacitor, the MOSFET switch and the gate levels it needs, the acquisition time `N ln 2 τ`, droop · the counter ADC · the successive-approximation ADC (n trials, the page example under both conventions) · the flash ADC (`2^n - 1` comparators, the priority encoder, a bubble) · the dual-slope ADC (count `2^n V_a / V_ref`, independence of R, C and the clock, mains rejection) · the speed order of the four ADCs · the eight past-year questions 2020 Q20, 2020 Q36, 2021 Q20, 2023 Q31, 2023 Q62, 2024 Q46, 2025 Q35 and 2025 Q44 (**12 marks**) and five related quantiser and PCM questions of the communications papers (2019 Q46, 2021 Q23, 2021 Q52, 2022 Q64 and 2024 Q57; 9 more marks)
**Matches:** D11 of `03_Study_Plans/Digital_Electronics_13_Day_Plan.md` (Gate-O-Pedia pp. 5.76 – 5.82; **the notes give the weighted-resistor and R-2R DACs, the four ADCs (counter, successive approximation, flash, dual slope) and a speed comparison, with several printed errors (§17); the sample-and-hold circuit, quantisation noise, SNR and ENOB, aliasing, DAC errors and the mains rejection of the dual slope are NOT in the notes: they come from Wikipedia and from derivation here, all verified by script**)
**Time:** about 8 hours in total
**Companion:** `DE11_Conceptual_Questions.md`, 20 GATE-style conceptual questions with solutions
**Needs from earlier days:** D1 (n bits give `2^n` codes; binary weights), D6 (the priority encoder), D9 (counters and registers), D8 (clock period and conversion time), the Network days (the RC charging curve `v = V (1 - e^(-t/τ))`) and one fact about op-amps: with negative feedback the inverting input of an ideal op-amp is a **virtual ground** (0 V) that takes whatever current arrives, so an inverting amplifier gives `V_o = -(R_f / R) V_in`.

> **Why this day matters.** The GATE 2027 syllabus in this repository (`00_Syllabus/GATE2027_EC_Syllabus.pdf`) reads: "Data Converters: Sample and hold circuits, ADCs and DACs." Eight past-year questions sit on this day, **12 marks** in all: **2020 Q20** (1 mark: the output of a 10-bit DAC calibrated 0 to 10 V for the code `13A`; key 3.050 to 3.080), **2020 Q36** (2 marks: the gate levels that make a MOSFET sample-and-hold switch work; key C), **2021 Q20** (1 mark: an 8-bit DAC over 0 to 7.68 V; key 4.5), **2023 Q31** (1 mark: the resolution of an ADC from its SNR of 61.96 dB; key 10), **2023 Q62** (2 marks: the time to charge a sample-and-hold capacitor to 12-bit accuracy; key 8.30 to 8.34), **2024 Q46** (2 marks: the effective number of bits from the powers of signal and noise; key B), **2025 Q35** (1 mark: the change of a weighted-resistor DAC when the code goes from 1110 to 1101; key 250 mV) and **2025 Q44** (2 marks: maximum SNR and data rate of a 10-bit ADC; key A). Three routines cover all eight: **step size times code** (2020 Q20, 2021 Q20, 2025 Q35), **the rule `6.02 N + 1.76 dB` and its inverse** (2023 Q31, 2024 Q46, 2025 Q44) and **the RC settling time `N ln 2 τ` and the gate-level argument** (2023 Q62, 2020 Q36). Five more questions, in the **communications** papers, use the quantisation formulas of §2: **2019 Q46, 2021 Q23, 2021 Q52, 2022 Q64 and 2024 Q57** (9 marks, §12.9). I found no question on the four ADC types themselves in 2019 – 2026 (§12 says how I looked), so §7 – §11 are here because the syllabus names "ADCs", because Gate-O-Pedia treats them, and because the same ideas (a DAC inside a loop, a counter, a comparator) come back in the DAC questions. Read §1 – §2 as the vocabulary, §3 – §6 as the exam skill and §7 – §11 as the part to understand once.

Every number in this note is recomputed by `tools/verify_de11.py` (218 checks), which uses a small **library of converter models written for this day** (`tools/de11_lib.py`: exact-fraction DACs and ADCs; an exact linear solver that solves the weighted-resistor DAC and both R-2R ladders by **Kirchhoff's current law** instead of trusting a formula; the counter, successive-approximation, flash and dual-slope converters run as algorithms and their clock periods counted; and measuring quantisers for the noise). It checks: the number of levels and steps; both step conventions and the 2^n / (2^n - 1) gap; the DAC formulas against the solved circuits for every code (n = 2 to 8); the Thevenin resistance of the ladder for every code and several loads; the node voltages of a solved ladder with a residual check; the current drawn from the reference in each DAC; the effect of an error in the MSB (steps, missing codes, a falling output, the tolerance); the RC settling time against a time-stepping simulation; the switch gate levels of an n-channel and a p-channel switch by **brute force over every pair of input and capacitor voltages**; the quantisation noise, measured on up to a million samples and compared with `Δ² / 12` and `6.02 N + 1.76 dB`; ENOB; aliasing; the four converters on fine grids of inputs (the result against the definition of an ideal converter, the number of clock periods counted); the page example of the successive-approximation ADC under both conventions; the independence of the dual-slope count from R, C and the clock (200 random draws), and the mains rejection; the speed order for n = 3 to 20; the eight past-year questions against their official keys, and the five quantiser and PCM questions of §12.9 (2024 Q57 also by Monte Carlo, 2022 Q64 also by a numerical search); and the 20 conceptual questions and 6 practice problems (every answer computed without looking at the text). Every figure asserts the numbers it draws.

## How to use this note

| Step | What | Time |
|---|---|---|
| 1 | Read §1 – §2 (the chain, the two step conventions, quantisation noise, SNR and ENOB). **Work out the step and the code-100 output of the 8-bit DAC in the table of §1 under both conventions** | 70 min |
| 2 | Read §3 – §5 (the weighted DAC, the two R-2R ladders, DAC errors). **Cover figure 7 and predict the current drawn from the reference** | 75 min |
| 3 | Read §6 (sample-and-hold, acquisition time, gate levels). **Do the p-channel row of figure 11 yourself first** | 55 min |
| 4 | Read §7 – §9 (counter, successive-approximation and flash ADCs). **Run the page example of §8 by hand under both conventions** | 65 min |
| 5 | Read §10 – §11 (dual slope; the four ADCs compared) | 45 min |
| 6 | Do §12: the eight past-year questions. Try each from the paper first | 55 min |
| 7 | Do §13 practice problems, then read §14 (mistakes) | 60 min |
| 8 | Take the **20 conceptual questions** (timed, then review the ones you missed) | 45 min |
| 9 | Copy §15 onto your Digital formula sheet | 10 min |

---

## 1. The chain, the vocabulary and the two step conventions

![Figure 1: the data-conversion chain, and what sampling, quantising and encoding each do](figures/de11_01_chain.png)

A **data converter** connects the analogue world to the digital one. An **ADC** (analogue-to-digital converter) turns a voltage into an `n`-bit word; a **DAC** (digital-to-analogue converter) turns an `n`-bit word into a voltage. In a signal-processing chain (figure 1) an **anti-alias filter** removes everything above half the sampling rate, a **sample-and-hold** circuit freezes the input while the ADC works, the ADC does its three jobs (**sample**, **quantise**, **encode**), the processor works on the words, and a DAC and a **reconstruction filter** turn the words back into a signal. Day 11 follows the order of the syllabus line "sample and hold circuits, ADCs and DACs", but I take the DACs first, because the ADCs of §7 – §8 contain one.

**Vocabulary** (an `n`-bit converter):

- It has `2^n` different codes and therefore `2^n` output levels (DAC) or `2^n` ranges of input (ADC), and **`2^n - 1` steps** between the lowest level and the highest.
- One step is **one LSB** (the change of the output when the code changes by 1). The **MSB** is worth `2^(n-1)` steps.
- **Full scale** is the range of the converter. **Resolution** is the smallest change it can tell: `n` bits, or one step in volts, or as a fraction of full scale. Gate-O-Pedia (p. 5.76) gives the **percentage resolution** `100 / (2^n - 1)`: 6.67 % for 4 bits, 1.59 % for 6 bits, 0.392 % for 8 bits, 0.098 % for 10 bits, 0.024 % for 12 bits, and the rule "analog output = step size × decimal value of the input code" (with the tip: to find the step, put the LSB = 1 and the other bits 0 and read the output).
- **Dynamic range** `20 log10(2^n) = 6.02 n` dB: 48.2 dB for 8 bits, 60.2 dB for 10, 72.2 dB for 12, 96.3 dB for 16.
- **Unipolar** converters work between 0 and a positive full scale (2021 Q20 says so); bipolar converters need a sign convention and are not asked.

### 1.1 Two conventions for the size of one step (figure 2)

![Figure 2: the same 3-bit DAC under the two conventions, and how far apart they are for 3 to 12 bits](figures/de11_02_conventions.png)

Everything on this day depends on **what "full scale" means**, and two meanings are in use.

| | **Convention A: full scale** | **Convention B: reference** |
|---|---|---|
| The number given is | `V_FS`, the value of the **all-ones** code | `V_R`, the reference voltage |
| One step | `V_FS / (2^n - 1)` | `V_R / 2^n` |
| All-ones code gives | `V_FS` exactly | `V_R (1 - 2^(-n))`: one step **short** of `V_R` |
| Where you meet it | Gate-O-Pedia (the formula `100 / (2^n - 1)`), "calibrated over the full range 0 to V" (2020 Q20) | the ladder formulas `V_o = V_Ref D / 2^n` of §4 (Wikipedia's resistor-ladder page uses exactly this form) |

The two differ by the factor **`2^n / (2^n - 1)`**, that is by **`100 / (2^n - 1)` per cent**: 14.3 % for 3 bits, 6.7 % for 4, 1.6 % for 6, **0.39 % for 8**, 0.098 % for 10 (right panel of figure 2). A 3-bit DAC with a 1 V step has `V_FS = 7 V` under A and `V_R = 8 V` under B, and the two descriptions are the same converter. For the 8-bit DAC with the number 5 V:

| | Step (A) | Step (B) | Code 100 (A) | Code 100 (B) |
|---|---|---|---|---|
| 8 bits, 5 V | 19.608 mV | 19.531 mV | 1.9608 V | 1.9531 V |
| 4 bits, 5 V | 333.33 mV | 312.5 mV | | |

**What to do in an exam.** Use the convention the **statement** uses. A **"full-scale voltage range 0 to V"** or "calibrated over the full range" means A (the top code is `V`). A **reference voltage** `V_Ref` in a circuit means the ladder formulas of §3 – §4, which are written with `2^n` or `2^(n-1)`; they are exact for the circuit, there is nothing to choose. The two past-year DAC questions that give a full-scale range (2020 Q20 and 2021 Q20, §12) are **safe either way**: I checked that both conventions land inside the official key. The stems of the conceptual questions that go with this note say which convention they mean.

---

## 2. Quantisation: the error, its power, SNR and ENOB

![Figure 3: an ideal 3-bit ADC (truncating and rounding) and its quantisation error](figures/de11_03_quantiser.png)

An ADC cannot give every voltage its own code, so it **quantises**: all the inputs in a range of one step share one code. Two ideal quantisers (figure 3):

- **Truncating** (floor): `code = floor(V / Δ)`; the error `input - level` lies between **0 and +Δ** (mean `Δ / 2`). The counter and successive-approximation ADCs of §7 – §8 behave like this: the result never exceeds the input.
- **Rounding**: `code = round(V / Δ)`; the error lies between **`-Δ/2` and `+Δ/2`**: the famous **"±½ LSB" quantisation error**. (An 8-code rounding ADC overloads for inputs above 7.5 steps: the grey band of figure 3.) A DAC's **maximum full-scale error** is the same half step (Gate-O-Pedia p. 5.76: "% full-scale error = ½ × % resolution"): for a 12-bit DAC with `V_FS = 4.095 V` the step is 1 mV and the ideal error is at most 0.5 mV.

**Noise power.** For an input that wanders over many steps the rounding error is spread evenly over a width `Δ`, so its mean-square value is

`N_q = (1 / Δ) ∫ e² de` from `-Δ/2` to `+Δ/2` `= Δ² / 12`.

I measured it on a million samples and got 0.9998 of `Δ² / 12`. Two consequences that questions use:

1. **The noise power does not depend on the signal.** Make the input ten times smaller and the noise power stays the same (measured ratio 0.985; with the signal 20 dB down, the SNR drops by 19.9 dB).
2. **Each extra bit halves `Δ`**, so the noise **power** falls to a quarter: **6.02 dB per bit** (not 3 dB).

![Figure 4: the measured SQNR against 6.02 N + 1.76 dB, and against the signal level](figures/de11_04_snr.png)

**SQNR of a full-scale sine.** A sine of amplitude `A = 2^n Δ / 2` has power `A² / 2 = 2^(2n) Δ² / 8`. Divide by `Δ² / 12`:

`SQNR = (3 / 2) 2^(2n)`, that is **`SQNR = 6.02 N + 1.76 dB`** (`10 log10 1.5 = 1.76`, `20 log10 2 = 6.02`).

Figure 4 (left) puts it to the test: I quantised full-scale sines of random frequency and phase with an ideal quantiser of `N` = 6, 8, 10, 12 and 14 bits and the measured values (37.6, 49.8, 61.9, 74.0 and 86.0 dB) agree with 37.88, 49.92, 61.96, 74.00 and 86.04 dB to within 0.3 dB; the gap shrinks as `N` grows (0.27 dB at 6 bits, 0.01 dB at 14), because for a few bits the error is not yet white noise. **The rule is an excellent approximation, not an identity.**

Three variations of the same calculation:

- **Input uniform over the whole range** (a "full-scale" random input rather than a sine): signal power `(2^n Δ)² / 12`, so `SQNR = 6.02 N` dB with **no 1.76** (measured 36.1, 48.2, 60.2 dB for 6, 8, 10 bits).
- **A smaller signal.** The noise is the same, the signal power falls, so the **SQNR falls by 1 dB for every dB of amplitude** (figure 4, right). A sine of **one quarter** of the full-scale amplitude on a 12-bit ADC gives `74.00 - 12.04 = 61.96 dB` (measured 61.9 dB), the same as a full-scale sine on a 10-bit ADC: the quarter-amplitude signal wastes **two bits**. The rule needs the signal to cover many steps: at 40 dB below full scale of a 10-bit range the amplitude is only 5.1 steps and the measured SQNR is already 0.7 dB below the line.
- **Effective number of bits.** A real converter has noise and distortion on top of the quantisation noise. The measured **SINAD** (signal over noise plus distortion, in dB) is turned into the number of bits an ideal converter would need:

`ENOB = (SINAD - 1.76) / 6.02`.

For an ideal `N`-bit converter with a full-scale sine `SINAD = 6.02 N + 1.76`, so `ENOB = N`. A 12-bit ADC with a measured SINAD of 70.0 dB has `ENOB = (70.0 - 1.76) / 6.02 = 11.34` bits: it behaves like an ideal 11.3-bit converter. **ENOB is not rounded unless the question says so**, and the 1.76 is subtracted before dividing (forgetting it gives `70 / 6.02 = 11.63`, a classic wrong answer).

**Sampling, aliasing and the data rate** (the other half of "what an ADC does"). A tone of frequency `f` sampled at `f_s` appears at `abs(f - k f_s)` for the integer `k` that brings it into `0 … f_s / 2`: **7 kHz sampled at 10 kS/s appears at 3 kHz** (so do 13 kHz and 17 kHz), while 4 kHz and 5 kHz are safe. To avoid the fold-back a signal must be band-limited below `f_s / 2` (the anti-alias filter of figure 1). The ADC then delivers `N` bits per sample, a **data rate** of `N f_s`: a 4 kHz-band signal sampled at the Nyquist rate of 8 kS/s with 8 bits gives **64 kbit/s**.

---

## 3. The weighted-resistor DAC

![Figure 5: the weighted-resistor DAC, its formula and a table of outputs](figures/de11_05_weighted.png)

The **weighted-resistor DAC** (Gate-O-Pedia p. 5.77, Fig. 6.3) is an **inverting summing amplifier**. There is one input resistor per bit, with the values `R, 2R, 4R, …, 2^(n-1) R` from the MSB to the LSB. The bit's switch connects the far end of its resistor to the reference `V_Ref` when the bit is 1, and to 0 V (or just opens it, as in 2025 Q35) when the bit is 0: a 0 bit adds no current in either case.

**Derivation.** The inverting input of the op-amp is a virtual ground, so bit `k` (weight `2^k`, resistor `R 2^(n-1-k)`) delivers the current `b_k V_Ref / (R 2^(n-1-k))`, and **all of it flows through `R_f`**:

`V_o = - R_f Σ b_k V_Ref / (R 2^(n-1-k)) = - V_Ref (R_f / R) D / 2^(n-1)`,

where `D` is the decimal value of the code. So the **step** (the output for the code 1) is `V_Ref R_f / (R 2^(n-1))` and `V_o = - step × D`; the all-ones output is `- step (2^n - 1)`, which is the "full-scale voltage" formula of Gate-O-Pedia p. 5.77. I checked the formula against the circuit **solved by Kirchhoff's current law** for `n` = 2 … 8, every code and random resistor values: they agree exactly.

**Worked example (figure 5).** 4 bits, `R = 10 k`, `R_f = 5 k`, `V_Ref = 5 V`: the step is `5 × 0.5 / 8 = 0.3125 V`; the code 1011 (= 11) gives **−3.4375 V** and 1111 (= 15) gives **−4.6875 V**.

**What to notice**

1. **The sign.** The output is negative for a positive reference. Questions that ask for "the magnitude" (2025 Q35) are removing the sign for you.
2. **The exponent is `n - 1`, not `n`**, because the MSB resistor is `R`, not `2R`. The ladder of §4.3 has `2^n`. Mixing the two is a factor-of-2 error (and the wrong options of the questions are built from it).
3. **The resistor spread is `2^(n-1)`:** 8 : 1 for 4 bits, 128 : 1 for 8 bits, 2048 : 1 for 12 bits. Making resistors with such different values *and* the accuracy of §5 is hard; that is the reason for the R-2R ladder.
4. **The current drawn from `V_Ref` depends on the code.** In the example it is `5 V (1/10 k + 1/20 k + 1/40 k + 1/80 k) = 0.9375 mA` for the code 1111, and the 16 codes give 16 different values (it is proportional to the code). A reference with some output resistance would therefore move with the code (an extra error that I did not compute).
5. **A printed error.** Gate-O-Pedia p. 5.77 writes `V_out = (V_Ref / 2^(n-1)) × Resolution × (R_f / R) × D` with `Resolution = (V_Ref / 2^(n-1)) (R_f / R)`. As I read it the step appears **twice** (the result is a voltage times a step, not a voltage), and the minus sign is missing, although the page's own full-scale formula has it. Use the formula above. The same extra `Resolution` appears in the page's formulas for the other DACs (p. 5.78 and p. 5.79).

---

## 4. The R-2R ladder DACs

The weighted DAC needs resistors in the ratio `2^(n-1) : 1`. The **R-2R ladder** gets the same binary weighting from only **two values, `R` and `2R`**, at any number of bits, and ratios of 2 : 1 are easy to match on a chip. Gate-O-Pedia p. 5.77 – 5.79 shows three versions; two of them are used (the third, an "inverting configuration", is not usable as drawn, §17).

### 4.1 The one fact behind the ladder

![Figure 6: the voltage-mode R-2R ladder](figures/de11_06_r2r_voltage.png)

**Look to the right from any node of the ladder, counting that node's own `2R` leg: the resistance you see is `R`.** At the far end the termination `2R` is in parallel with the last leg `2R`: that is `R`. Add the next series `R` and you have `2R`, in parallel with the next leg `2R`: `R` again, and so on to the top. So, seen from the next node **up**, everything to the right of the series `R` is a source behind `R + R = 2R`, and that `2R` meets the node's own `2R` leg: two equal resistors, so the node takes the **average** of the two voltages and the resistance seen is again `R` (red and blue arrows of figure 6). **The voltage halves at every step.** I checked the resistance `R` for every node of 4-bit and 6-bit ladders.

### 4.2 Voltage mode (Gate-O-Pedia Fig. 6.4)

Each `2R` leg is switched between `V_Ref` (bit 1) and **ground** (bit 0), and the output is taken at the **MSB end** of the ladder. Work from the LSB end with Thevenin's theorem. At the last node the leg `2R` (to `b_0 V_Ref`) and the termination `2R` (to ground) form a source `b_0 V_Ref / 2` behind `R`; the next series `R` makes it `b_0 V_Ref / 2` behind `2R`. At the next node that `2R` meets the leg `2R` of bit 1: the node settles at the **average** of `b_1 V_Ref` and the voltage coming from below, again behind `R`. So every node **halves everything that came from below and adds half of its own bit**, and at the top:

`V_out = V_Ref (b_(n-1)/2 + b_(n-2)/4 + … + b_0/2^n) = V_Ref D / 2^n` (unloaded).

The ladder is a **voltage source with the output resistance `R`** for every code and every load (checked for `n` = 3, 5, 6 and loads of R/2 to 10R). A load `R_L` therefore gives `V_out R_L / (R + R_L)`: with `R_L = R` the output is **halved**. In practice the ladder is followed by a **buffer**: with a non-inverting amplifier `V_o = (1 + R_f/R_1) V_Ref D / 2^n` (no current flows into the `+` input, so the ladder stays unloaded; this is the Gate-O-Pedia "non-inverting configuration").

**Worked example.** 4 bits, `V_Ref = 10 V`, code 1011. I solved the ladder by Kirchhoff's current law: the node voltages, **from the LSB end to the MSB end**, are 5.703125, 6.40625, 5.3125 and **6.875 V**, and the four residual currents of the equations are all exactly 0. Only the **output node** is `V_Ref D / 2^n = 10 × 11 / 16 = 6.875 V`; the inner nodes are *not* simple fractions of `V_Ref` (they carry the effect of the lower bits). The codes 0110 and 1001 give 3.75 V and 5.625 V. The current drawn from `V_Ref` **changes with the code** in this mode (nine different values for the 16 codes of 4 bits).

### 4.3 Current mode (Gate-O-Pedia Fig. 6.6)

![Figure 7: the current-mode R-2R ladder with a summing amplifier](figures/de11_07_r2r_current.png)

Now each `2R` leg is switched between **ground** (bit 0) and the **virtual ground** of an op-amp (bit 1). Both are at 0 V, so **every leg has 0 V at its far end whatever the code**: the voltages and currents in the ladder never change, only the place where each leg's current goes. The nodes sit at `V_Ref, V_Ref/2, V_Ref/4, …` and the legs carry `V_Ref/(2R), V_Ref/(4R), …, V_Ref/(2^n R)`, the termination the same as the LSB leg (checked for 5 bits). Their sum is `V_Ref / R`: **the ladder draws the same current `V_Ref / R` from the reference for every code**. The op-amp collects the legs whose bit is 1:

`I = V_Ref D / (R 2^n)`,   `V_o = - R_f I = - (R_f / R) V_Ref D / 2^n`.

**Worked example (figure 7).** 4 bits, `R = 5 k`, `R_f = 15 k`, `V_Ref = 2 V`, code 0101 (= 5): `I = 2 × 5 / (5 k × 16) = 0.125 mA` and `V_o = - 15 k × 0.125 mA = -1.875 V`. The reference supplies `2 V / 5 k = 0.4 mA` for this code and for every other.

**Compared with the weighted DAC.** With the same `R`, `R_f` and `V_Ref` the weighted DAC has **twice the step** (`2^(n-1)` against `2^n` in the denominator): its MSB resistor is `R`, the ladder's MSB leg is `2R`. Gate-O-Pedia's tip for this circuit is the right one: find the current `I` that reaches the op-amp by KCL and current division, then `V_o = - I R_f`.

### 4.4 The three DACs side by side

| | Weighted-resistor | R-2R, voltage mode | R-2R, current mode |
|---|---|---|---|
| Resistor values | `R, 2R, …, 2^(n-1) R` (spread `2^(n-1)`) | `R` and `2R` | `R` and `2R` |
| Output | `- (R_f/R) V_Ref D / 2^(n-1)` | `V_Ref D / 2^n` (unloaded) | `- (R_f/R) V_Ref D / 2^n` |
| Seen from the output | op-amp output | a source with resistance `R`: **needs a buffer** | op-amp output |
| Current drawn from `V_Ref` | proportional to the code | changes with the code | **constant**, `V_Ref / R` |
| Where the exam asks it | 2025 Q35 | (formula only) | (formula only) |

---

## 5. DAC errors: DNL, INL, monotonicity and the accuracy of the MSB

![Figure 8: a 4-bit weighted DAC with an error in the MSB weight, the step at the major carry, and the tolerance of the MSB branch](figures/de11_08_dac_errors.png)

An ideal DAC has equal steps. Real ones do not, and the standard measures (not in the Gate-O-Pedia chapter, which only gives the **full-scale error** as a percentage and the **offset voltage**, the output at zero input, p. 5.76) are:

- **DNL (differential non-linearity)** of a step: `(actual step - 1 LSB) / 1 LSB`. It is 0 for an ideal DAC; **−1** means the step is zero (two codes give the same output: a **missing code**); **below −1** the step is negative.
- **INL (integral non-linearity)** of a code: the distance of the output from the ideal straight line, in LSB (it is the running sum of the DNLs).
- **Monotonic:** the output never falls when the code rises. A DAC with a DNL below −1 somewhere is **not** monotonic.

(There are two ways to measure "1 LSB": the **nominal** step used here and the **end-point** step, the span of the real output divided by `2^n - 1`; the numbers differ slightly when the errors are large.)

**The major carry.** In a binary-weighted DAC the code changes most at **0111…1 → 1000…0**: the MSB switches on and *all* the other bits switch off, so the step is the **small difference of two large weights**. Let the MSB weight be `2^(n-1) + e` nominal LSB. The step at the carry is then **`1 + e` LSB**, that is **DNL = e**. For a 4-bit DAC (left and middle panels of figure 8):

| MSB weight error `e` | +1.5 | +0.5 | −0.5 | −1 | −1.5 |
|---|---|---|---|---|---|
| Step at 0111 → 1000 (LSB) | 2.5 | 1.5 | 0.5 | **0** | **−0.5** |
| What happens | a large jump | a large step | a small step | the code 1000 repeats the output of 0111 | **the output falls** (6, 7, then 6.5, 7.5 around the carry) |

The DAC stays monotonic as long as `e > -1`. With `e = +1.5` and the **end-point** LSB (16.5 span over 15 steps = 1.1 nominal LSB) the DNL at the carry is `2.5 / 1.1 - 1 = 1.27`, against 1.5 with the nominal LSB: the two definitions differ.

**How accurate must the MSB branch be?** An error of ½ LSB in the MSB weight (the usual limit) is a fraction `(1/2) / 2^(n-1) = 1/2^n` of the weight. So the MSB resistor must be right to about **1/2^n of its value**: 0.39 % for 8 bits, 0.098 % for 10 bits and 0.024 % for 12 bits (right panel of figure 8; for a resistor that is too high by exactly `100 / (2^n - 1)` per cent the output at the top moves by exactly ½ LSB, which I checked for 8, 10 and 12 bits). That is the real limit of the weighted DAC: the **largest** weights need the **best** resistors.

---

## 6. Sample and hold

![Figure 9: a MOSFET switch and a capacitor, and the waveforms of the sampling window](figures/de11_09_sample_hold.png)

An ADC needs time. The counter ADC of §7 needs up to `2^n - 1` clock periods, the successive-approximation ADC `n` periods, and during all of it the input must **not move**. A **sample-and-hold (S/H)** circuit freezes it. The core is a **switch and a capacitor** (figure 9, left). While the gate drive keeps the switch **on** (the *sample* or *track* mode), the capacitor charges through the switch's on-resistance `R_on` and the output follows the input with the time constant `τ = R_on C`. When the drive turns the switch **off**, the capacitor keeps its charge: the voltage at that instant is the **sample**, and it is **held**. Leakage makes it **droop**, at the rate `I_leak / C` (20 pA into 100 pF: 0.2 mV per ms). Practical circuits add op-amp buffers on both sides; no past-year question that I found asks for them.

The waveforms (right) come from a step-by-step simulation of exactly this circuit. In each window the output moves onto the input (1), the value at the **instant the switch opens** is the sample (2), and after that the output is flat apart from the small droop (3). If the input is still moving, the output **lags** it by about `τ` times the slope (I checked: a ramp of 0.1 V per `τ` gives a steady lag of 0.1 V): the window has to be several time constants long.

### 6.1 Acquisition time (figure 10)

![Figure 10: the error left after t/τ time constants, with the N-bit settling times marked](figures/de11_10_settling.png)

Charging through `R_on` is the RC curve of the Network days: the part of the step still **missing** after the time `t` is `e^(-t/τ)`. For **N-bit accuracy** the leftover must not exceed `2^(-N)` of the full-scale step, which a worst-case jump from one end of the range to the other can be:

`e^(-t/τ) = 2^(-N)`,   so   **`t = N ln 2 · τ = 0.693 N τ`**.

**Each extra bit costs `0.693 τ`.** To be within **half an LSB** you need one more bit: `(N + 1) ln 2 · τ`.

| `N` | 8 | 10 | 12 | 16 |
|---|---|---|---|---|
| `t / τ` for an error below 1 LSB | 5.55 | 6.93 | 8.32 | 11.09 |
| `t / τ` for an error below ½ LSB | 6.24 | 7.62 | 9.01 | 11.78 |

**Worked example.** `τ = 2 µs`: 8-bit accuracy needs `8 ln 2 × 2 µs = 11.09 µs`, and half an LSB of 8 bits needs `9 ln 2 × 2 µs = 12.48 µs`. I checked the formula against a time-stepping simulation of the RC charge (it reproduces the `N ln 2 τ` of 12 bits to four digits).

### 6.2 The MOSFET switch and the gate levels it needs (figure 11)

![Figure 11: the gate levels for sampling and holding, for an n-channel and for a p-channel switch](figures/de11_11_switch_levels.png)

The switch is a MOSFET with the **input and the capacitor on its two channel terminals** and the pulse source on its **gate**. A switch has no fixed source and drain: the **source** is whichever channel terminal is **lower** (n-channel) or **higher** (p-channel) at the moment. The body effect is ignored, as in the question, and the substrate goes to the most negative voltage (n-channel) or the most positive voltage (p-channel) so that no junction ever conducts. Let the input and the capacitor stay within `-V_m … +V_m`.

**n-channel**, threshold `V_T > 0`: the switch is on when `V_G - V_source ≥ V_T`.

- **Sample** (on for *every* pair of voltages): the worst case is the source at the **top**, `+V_m`, so **`V_G ≥ V_m + V_T`**.
- **Hold** (off for *every* pair): the worst case is the source at the **bottom**, `-V_m`, so **`V_G ≤ -V_m + V_T`**.

**p-channel**, threshold `V_T < 0`: on when `V_source - V_G ≥ abs(V_T)` with the source the **higher** terminal, so the picture is mirrored: **sample with `V_G ≤ -V_m + V_T`** (the worst case is the source at `-V_m`) and **hold with `V_G ≥ V_m + V_T`**.

**Worked example.** n-channel, `V_T = 1 V`, inputs within ±4 V: sample with `V_G ≥ 5 V`, hold with `V_G ≤ -3 V`. The p-channel row of figure 11 (`V_T = -1.5 V`, ±4 V) gives sample `V_G ≤ -5.5 V` and hold `V_G ≥ 2.5 V`. The upper row of the figure is the numbers of **2020 Q36** (`V_T = 3 V`, ±10 V: 13 V and −7 V, §12.2). I checked all of this by **brute force**: every pair of input and capacitor voltage on a 0.5 V grid, the switch modelled as "on when the gate-to-source voltage reaches the threshold", and the lowest sampling level and the highest holding level read off (the hold limit as the edge between the grid levels that hold and the first one that conducts).

The two numbers are **limit values**: exactly at them the gate-to-source voltage equals the threshold (zero overdrive), the edge between a channel and no channel, and the exam asks for these limits (a real design samples well above its limit, to keep `R_on` small). Two remarks. First, the gate swing is **exactly as wide as the signal swing, shifted by `V_T`**: for an n-channel switch the hold level is the bottom of the signal range plus `V_T` and the sample level is the top plus `V_T` (−3 V to +5 V for ±4 V and `V_T = 1 V`; −7 V to 13 V for 2020 Q36). Second, real switches have other errors (charge injected by the gate, feedthrough, timing jitter of the instant of opening); they are not asked in GATE and I did not compute them.

---

## 7. The counter (ramp) ADC

![Figure 12: the counter ADC and the clock periods it needs for two inputs](figures/de11_12_counter.png)

Gate-O-Pedia p. 5.79 – 5.80 (Fig. 6.7) calls it the "counter-type" or "ramp-type" ADC. It is a **DAC inside a feedback loop** (figure 12):

1. The up-counter is cleared, so the DAC output is 0.
2. While `V_a > V_DAC` the comparator output is 1, the AND gate passes the clock and the counter counts up: the DAC output climbs **one step per clock period**, a staircase (a "ramp").
3. When `V_DAC` reaches `V_a` the comparator output falls, the AND gate blocks the clock, and the count is **latched** as the result.

**Properties** (all checked by running the converter on fine grids of inputs for 3, 4 and 6 bits):

- The count is **`ceil(V_a / step)`** clock periods: the DAC level is never below the input and exceeds it by **less than one step**, so the **error is 0 to +1 step** (the page: "round-up count is greater than actual count; error in quantised output is positive").
- **The conversion time is proportional to the input** (the page: `V_a1 / V_a2 = T_1 / T_2`). The full-scale input needs `2^n - 1` clock periods (7, 15, 63, 255 for 3, 4, 6, 8 bits), the smallest non-zero input one. For all codes equally likely the **average** is `(2^n - 1) / 2` periods (31.5 for 6 bits).
- **A printed error:** p. 5.79 gives "maximum conversion time = `2^(n-1) T_CLK`" and "average conversion time = `2^(n-1) T_CLK`": the same expression twice. The average is about `2^(n-1)`; the **maximum is `2^n - 1`** periods.
- Doubling the clock frequency halves the time; the number of periods does not change.

**Worked example.** 6 bits, `f_clk = 100 kHz` (`T = 10 µs`), calibrated 0 to 6.3 V (step 0.1 V): the longest conversion takes `63 × 10 µs = 630 µs`, and an input of 0.4 V needs 4 periods, **40 µs**. Figure 12 uses a 4-bit converter with a 1 V step: 6.3 V takes 7 clock periods (the DAC overshoots to 7 V, error +0.7 V) and 12.6 V takes 13.

---

## 8. The successive-approximation (SAR) ADC

![Figure 13: the SAR ADC and the page example of Gate-O-Pedia under the two step conventions](figures/de11_13_sar.png)

Gate-O-Pedia p. 5.80, Fig. 6.8. The ADC searches for the code by **bisection** with one comparator and one DAC (figure 13). The **SAR register** tries one bit per clock period, **MSB first**:

1. Set the bit under test (the lower bits are 0) and send the trial code to the DAC.
2. Compare: **keep** the bit if `V_DAC ≤ V_a`, **clear** it otherwise.
3. Go to the next bit. After `n` periods the register holds the result (the page's EOC, "end of conversion").

**Properties** (checked for 4, 6 and 8 bits on 800 inputs each):

- **Exactly `n` trials, whatever the input:** the conversion time is `n T_clk` (the page: independent of the input, proportional to the number of bits). An 8-bit SAR at 1 MHz needs 8 µs; a counter ADC of the same size up to 255 µs.
- The result is the input **truncated** to a whole number of steps (`floor(V_a / step)`), so the DAC level is never above the input.
- The input must be **held** during the `n` trials (a sample-and-hold is needed).

**The page example, under both conventions.** `V_a = 3.5 V`, `V_FS = 5 V`, 4 bits. Convention A (the page's: step `5/15 = 1/3 V`):

| Clock | Trial code | `V_DAC` | Compare | Bit |
|---|---|---|---|---|
| 1 | 1000 | 2.67 V | below `V_a` | kept |
| 2 | 1100 | 4.00 V | above | cleared |
| 3 | 1010 | 3.33 V | below | kept |
| 4 | 1011 | 3.67 V | above | cleared |

**The result is 1010.** With the step `5/16 V` (convention B) the same four trials give 2.5, 3.75, 3.125 and 3.4375 V: the **last bit is kept** and the result is **1011**. The input 3.5 V is 10.5 steps of 1/3 V but 11.2 steps of 5/16 V, so the two conventions give **different codes** for the same input: always use the step the question gives.

---

## 9. The flash (parallel) ADC

![Figure 14: a 3-bit flash ADC with its eight outputs, and a bubble in the thermometer code](figures/de11_14_flash.png)

Gate-O-Pedia p. 5.81, Fig. 6.9. A chain of **`2^n` equal resistors** between `V_ref` and ground makes the thresholds `V_ref / 2^n, 2 V_ref / 2^n, …`. **`2^n - 1` comparators** compare the input with each threshold at the same time; the comparators below the input are on and the rest are off, a **thermometer code**, and a **priority encoder** turns the position of the highest 1 into `n` bits. There is **no DAC and no search**: the conversion takes **one clock period** (the page: `T_CLK + Δt_pd`, the clock plus the propagation delay of the combinational logic). It is the **fastest** ADC, and the one with the **most hardware**:

| `n` | 3 | 4 | 6 | 8 | 10 |
|---|---|---|---|---|---|
| Comparators `2^n - 1` | 7 | 15 | 63 | 255 | 1023 |
| Resistors `2^n` | 8 | 16 | 64 | 256 | 1024 |

One more bit doubles the number of comparators (and adds one). Wikipedia's page on the flash ADC calls resolutions above about 8 bits impractical.

**Worked example (figure 14).** 3 bits, `V_ref = 4 V`: the thresholds are 0.5, 1.0, …, 3.5 V. The input 2.3 V switches on the comparators of 0.5, 1.0, 1.5 and 2.0 V: the thermometer code `C1 … C7 = 1 1 1 1 0 0 0` and the encoder output **100** (= 4).

**A bubble.** A comparator with an offset (or noise) can disagree with its neighbours: the code `1 1 1 0 1 0 0` for an input that really lies between 1.5 V and 2.0 V (true code 3). A **priority encoder** reads the highest 1, C5, and gives **101** (error +2); an encoder that **counts the ones** gives 4 (error +1). Designers add logic to catch such bubbles before the encoder (I did not look for a source for the details).

**A printed error.** p. 5.81 says "No. of registers required = `2^n`". The output register holds `n` bits; what grows as `2^n` is the number of **resistors**, and the comparators number `2^n - 1`, as the next line of the page says.

---

## 10. The dual-slope integrating ADC

![Figure 15: the dual-slope ADC, and its integrator output for two inputs](figures/de11_15_dual_slope.png)

Gate-O-Pedia p. 5.81 – 5.82, Fig. 6.10 and 6.11. An integrator, a comparator, a counter and a switch that can connect the integrator input to `V_a` or to `-V_ref` (figure 15, left). Two phases:

1. **Phase 1, a fixed time `T_1 = 2^n T_clk`.** The switch connects `V_a`; the integrator output ramps **down**: `v(T_1) = - V_a T_1 / (RC)`. The counter counts from 0 to its overflow at `2^n` periods; the overflow flips the switch (the page does it with a T flip-flop).
2. **Phase 2.** The switch connects `-V_ref`; the output ramps **up** at the **fixed** rate `V_ref / (RC)` until it crosses 0 (the comparator stops the counter). The count `N_2` is the result:

`V_ref N_2 T_clk / (RC) = V_a T_1 / (RC)`   so   **`N_2 = 2^n V_a / V_ref`**.

`R`, `C` and `T_clk` have **cancelled**: the result does not depend on their values, nor on the clock frequency, as long as they stay constant during the conversion (I checked 200 random draws of R, C and the clock period with exact arithmetic: the count never changed). It **does** depend on the reference: with `V_ref = 4 V` instead of 5 V the count for 2.5 V in a 4-bit converter changes from 8 to 10. In the right panel the second slope is the **same** for both inputs, and the time it takes is **proportional to the input** (counts 4 and 8 for 1.25 V and 2.5 V).

**Conversion time.** `T = (2^n + N_2) T_clk = 2^n (1 + V_a / V_ref) T_clk` (p. 5.82): between `2^n` periods (input 0) and `2^(n+1)` (input `V_ref`); the condition for a valid result is `V_a ≤ V_ref`. In the example of figure 15 (4 bits, `V_ref = 5 V`, `V_a = 2.5 V`) `T_1 = 16` periods, `N_2 = 8` and the total is 24.

**Mains rejection.** Phase 1 **averages** the input over `T_1`. A sinusoidal interference whose period divides `T_1` exactly averages to **zero**: a 50 Hz tone integrated over 100 ms (five whole periods) gives exactly 0, over 95 ms (4.75 periods) it does not (checked). That is why such converters choose `T_1` as a whole number of mains periods (the point of Wikipedia's page on integrating ADCs). The price is speed: the dual-slope converter is the **slowest** type, and the page calls it the most accurate.

---

## 11. The four ADCs compared

![Figure 16: conversion time in clock periods against the number of bits, and in microseconds at 1 MHz](figures/de11_16_speed.png)

| | Counter (ramp) | Successive approximation | Flash | Dual slope |
|---|---|---|---|---|
| Comparators | 1 | 1 | `2^n - 1` | 1 |
| DAC inside | yes | yes | no | no (an integrator and a reference) |
| Clock periods | up to `2^n - 1`, proportional to the input | exactly `n`, any input | 1 (plus the delay of the logic) | `2^n` to `2^(n+1)`: `2^n (1 + V_a / V_ref)` |
| Result needs | the input held for the whole count | the input held for `n` trials | all comparators at once | `R`, `C` and the clock only constant over one conversion |
| Notes | error 0 to +1 step | result truncated | many comparators, so few bits | rejects mains interference; slowest |

**The order of speed, fastest first: flash, SAR, counter, dual slope.** For `n = 10` the worst cases are 1, 10, 1023 and 1024 to 2048 clock periods. I checked that the order of the worst cases holds for every `n` from 3 to 20: the counter's maximum `2^n - 1` is already below the dual slope's minimum `2^n`. For 10 bits: 1023 comparators in the flash ADC and one in each of the others; DACs in the counter and SAR types only.

**A printed error.** p. 5.82 ends with "speed of ADCs: Flash-type `<` SAR-type `>` Dual slope". The inequality signs are garbled; the speed order is the one above (p. 5.81 itself calls the flash ADC "the fastest" and p. 5.82 the dual slope "the slowest"). The page's last remark, "speed of ramp-type ADC depends on the analog input", is right (§7).

---

## 12. The past-year questions (the eight of this day, all solved and all inside the official keys)

**How I looked.** I read the question papers and answer keys in `02_Previous_Year_Papers/`. The 2022 – 2026 papers have a text layer: I searched every question for *ADC, DAC, A/D, D/A, analog-to-digital, digital-to-analog, converter, sample and hold, sample, hold, quantiz-, resolution, LSB, MSB, full scale, SNR, SINAD, ENOB, data rate, Nyquist, comparator, ladder, weighted, successive, flash, ramp, dual, integrator, binary, bit*, and read every question that matched. The converter questions are **2023 Q31, 2023 Q62, 2024 Q46, 2025 Q35 and 2025 Q44**, plus the quantiser questions of the communications papers (§12.9). The other matches are about something else (Nyquist plots, the Nyquist sampling theorem and the ISI condition, FM pre-emphasis, the steady-state error for a ramp input, threshold voltages, the hold time of flip-flops, the sampling of signals, entropy and codes, multiplexers, counters). The 2019 – 2021 papers have **no text layer**: I ran **OCR** on every page and searched the OCR text with the same words, then looked at the **page images**: the hits are **2020 Q20** (page 8), **2020 Q36** (page 12) and **2021 Q20** (page 19), and the PCM questions of §12.9. I **viewed the images** of 2020 Q20, 2020 Q36, 2021 Q20, 2021 Q52 and 2022 Q64, of the 2025 Q35 figure and of the answer keys of 2019 and 2021 (the 2020 key and the 2022 – 2026 keys have a text layer). OCR can miss words, so **a converter question in 2019 – 2021 may have been missed**. Marks of the eight: 1 + 2 + 1 + 1 + 2 + 2 + 1 + 2 = **12**.

| Question | Marks | Topic | Key | Section |
|---|---|---|---|---|
| 2020 Q20 | 1 | 10-bit DAC output, code 13A, range 0 to 10 V | 3.050 to 3.080 | §12.1 |
| 2020 Q36 | 2 | MOSFET sample-and-hold, gate levels | C | §12.2 |
| 2021 Q20 | 1 | 8-bit DAC output, range 0 to 7.68 V | 4.5 | §12.3 |
| 2023 Q31 | 1 | resolution from an SNR of 61.96 dB | 10 | §12.4 |
| 2023 Q62 | 2 | S/H charging time for 12-bit accuracy | 8.30 to 8.34 | §12.5 |
| 2024 Q46 | 2 | effective number of bits | B | §12.6 |
| 2025 Q35 | 1 | change of a weighted-resistor DAC | 250 | §12.7 |
| 2025 Q44 | 2 | maximum SNR and data rate of an ADC | A | §12.8 |

### 12.1 2020 Q20 (1 mark, NAT, key 3.050 to 3.080)

"A 10-bit D/A converter is calibrated over the full range from 0 to 10 V. If the input to the D/A converter is 13A (in hex), the output (rounded off to three decimal places) is ____ V."

**Solution.** `13A` (hex) `= 1 × 256 + 3 × 16 + 10 = 314`. "Calibrated over the full range from 0 to 10 V" means that the all-ones code gives 10 V (convention A of §1.1): the step is `10 / 1023` and `V = 314 × 10 / 1023 =` **3.069 V**. With the reference convention (step `10 / 1024`) the answer would be 3.066 V. **Both lie inside the key 3.050 to 3.080**, which is why the range is that wide (I checked both). **Reading tip:** convert the hex code to decimal first (`13A` is 314, not 13 or 130); then use `V_FS / (2^n - 1)`.

### 12.2 2020 Q36 (2 marks, MCQ, key C)

![Figure 17: the question 2020 Q36 as printed in the paper](figures/de11_pyq_2020q36.png)

"An enhancement MOSFET of threshold voltage 3 V is being used in the sample and hold circuit given below. Assume that the substrate of the MOS device is connected to −10 V. If the input voltage `V_I` lies between ±10 V, the minimum and the maximum values of `V_G` required for proper sampling and holding respectively, are": **(A)** 3 V and −3 V, **(B)** 10 V and −10 V, **(C)** 13 V and −7 V, **(D)** 10 V and −13 V. The circuit is an n-channel MOSFET between `V_I` and the capacitor (at `V_o`), driven at the gate by a pulse source `V_G`.

**Solution.** The arrow of the drawn transistor is on the `V_o` side, but a switch has **no fixed source**: for an n-channel device the source is the **lower** of the two channel terminals (the substrate at −10 V is below both, so no junction conducts; the question gives the threshold as 3 V, so the body effect is not asked). The switch conducts when `V_G - V_source ≥ 3 V`.

- **Sampling.** It must conduct for **every** input up to the top of the range: with the source at +10 V, `V_G ≥ 10 + 3 =` **13 V**: that is the *minimum* `V_G` for sampling.
- **Holding.** It must be **off for every pair** of input and capacitor voltage, down to the bottom of the range: with the source at −10 V, `V_G ≤ -10 + 3 =` **−7 V**: that is the *maximum* `V_G` for holding.

The answer is **13 V and −7 V: (C)**, as the key says. The brute-force check of §6.2 (every pair of voltages on a 0.5 V grid) gives the same two limits. The wrong options: (A) `±V_T` alone forgets the signal range; (B) `±10 V` forgets the threshold; (D) takes `V_T` with the opposite sign at the bottom (−10 − 3) and forgets it at the top. **Reading tip:** the two levels are "top of the signal plus `V_T`" and "bottom of the signal plus `V_T`" for an n-channel switch, and the mirror image (with `V_T` negative) for a p-channel switch (Q18 of the conceptual questions).

### 12.3 2021 Q20 (1 mark, NAT, key 4.5)

"An 8-bit unipolar (all analog output values are positive) digital-to-analog converter (DAC) has a full-scale voltage range from 0 V to 7.68 V. If the digital input code is 10010110 (the leftmost bit is MSB), then the analog output voltage of the DAC (rounded off to one decimal place) is ____ V."

**Solution.** `10010110 = 128 + 16 + 4 + 2 = 150`. With a full-scale range of 0 to 7.68 V (convention A) `V = 150 × 7.68 / 255 = 4.5176 V`, which rounds to **4.5 V**; with the step `7.68 / 256 = 30 mV` (convention B) `V = 150 × 30 mV = 4.5 V` exactly. **Both round to 4.5**, and the key reads 4.5 to 4.5 (I read the key row on the page image). The number 7.68 is `256 × 30 mV`, so **I suspect** that the setter had the step `7.68 / 256` in mind; that is my inference, not something the paper says. **Reading tip:** the question asks for one decimal place, so the 0.4 % difference of the two conventions does not matter here; in a question with more decimals it would.

### 12.4 2023 Q31 (1 mark, NAT, key 10)

"The signal-to-noise ratio (SNR) of an ADC with a full-scale sinusoidal input is given to be 61.96 dB. The resolution of the ADC is ____ bits (rounded off to the nearest integer)."

**Solution.** `SNR = 6.02 N + 1.76` gives `N = (61.96 - 1.76) / 6.02 = 60.20 / 6.02 =` **10**. The number 61.96 is exactly the rule's value for `N = 10`; 9 and 11 bits would give 55.94 and 67.98 dB. **Reading tip:** subtract 1.76 first; dividing 61.96 by 6.02 gives 10.29, which also rounds to 10 here, but in other questions it does not.

### 12.5 2023 Q62 (2 marks, NAT, key 8.30 to 8.34)

"A sample and hold circuit is implemented using a resistive switch and a capacitor with a time constant of 1 µs. The time for the sampling switch to stay closed to charge a capacitor adequately to a full scale voltage of 1 V with 12-bit accuracy is ____ µs (rounded off to two decimal places)."

**Solution.** The error left after `t` is `V e^(-t/τ)`; "12-bit accuracy" means it must not exceed `V / 2^12`, so `t = τ ln(2^12) = 12 ln 2 × 1 µs =` **8.32 µs** (8.318). The key reads 8.30 to 8.34. A reading with **half an LSB** (13 bits' worth, `13 ln 2 = 9.01 µs`) lies outside the key: the question means the error of **one LSB**, `V / 2^N`. I checked the formula against a time-stepping simulation of the charging. **Reading tip:** `t = N ln 2 · τ`; each bit costs 0.69 τ.

### 12.6 2024 Q46 (2 marks, MCQ, key B)

"A full scale sinusoidal signal is applied to a 10-bit ADC. The fundamental signal component in the ADC output has a normalized power of 1 W, and the total noise and distortion normalized power is 10 µW. The effective number of bits (rounded off to the nearest integer) of the ADC is ____." **(A)** 7 **(B)** 8 **(C)** 9 **(D)** 10.

**Solution.** `SINAD = 10 log10(1 W / 10 µW) = 10 log10(10^5) = 50 dB`, and `ENOB = (50 - 1.76) / 6.02 = 8.01`, which rounds to **8: (B)**. The ADC is called 10-bit, but its noise and distortion cost it about two bits (an ideal 10-bit converter would have `SINAD = 61.96 dB`). **Reading tip:** the nominal resolution is a distractor; ENOB comes from the measured SINAD. Forgetting the 1.76 (`50 / 6.02 = 8.31`) would give the same option here, so the slip is invisible in this question; Q19 of the conceptual questions is built so that it is not.

### 12.7 2025 Q35 (1 mark, NAT, key 250)

![Figure 18: the question 2025 Q35 as printed in the paper](figures/de11_pyq_2025q35.png)

"A 4-bit weighted-resistor DAC with inputs `b3, b2, b1` and `b0` (MSB to LSB) is designed using an ideal opamp, as shown below. The switches are closed when the corresponding input bits are logic '1' and open otherwise. When the input `b3 b2 b1 b0` changes from 1110 to 1101, the magnitude of the change in the output voltage `V_O` (in mV, rounded off to the nearest integer) is ____." The figure: `V_REF = 2 V`, branches `R, 2R, 4R, 8R` (MSB first), feedback resistor `R`.

**Solution.** The summing amplifier of §3 has `R_f = R`, so `V_o = - V_Ref (b3 + b2/2 + b1/4 + b0/8)`. For 1110: `- 2 × 14/8 = -3.5 V`; for 1101: `- 2 × 13/8 = -3.25 V`. The magnitude of the change is **0.25 V = 250 mV**, which is also **one step** `V_Ref R_f / (R 2^(n-1)) = 2 / 8 = 0.25 V`, because the code changes by `14 - 13 = 1`. **Reading tip:** the net change of the code is **one count** (bit 1 goes off, **−2**; bit 0 goes on, **+1**): adding the two weights (3 steps, 750 mV) or dividing by `2^n` (125 mV) are the two classic slips.

### 12.8 2025 Q44 (2 marks, MCQ, key A)

"A 10-bit analog-to-digital converter (ADC) has a sampling frequency of 1 MHz and a full scale voltage of 3.3 V. For an input sinusoidal signal with frequency 500 kHz, the maximum SNR (in dB, rounded off to two decimal places) and the data rate (in Mbps) at the output of the ADC are ____, respectively." **(A)** 61.96 and 10 **(B)** 61.96 and 5 **(C)** 33.36 and 10 **(D)** 33.36 and 5.

**Solution.** The **maximum** SNR is that of a full-scale sine: `6.02 × 10 + 1.76 =` **61.96 dB**; it depends neither on the 3.3 V (the step scales with it, so does the signal) nor on the input frequency (500 kHz is at the edge of the band, `f_s / 2`, which the question treats as allowed). The data rate is `10 bits × 1 MHz =` **10 Mbps**. That is **(A)**, and the key says A. I read options B and D as the rate `10 bits × 500 kHz`, the **input** frequency used in place of the sampling frequency. **I could not reproduce 33.36 dB** from a simple slip (it is not `6.02 × 5 + 1.76`, and not the value for a uniform input), so I cannot say what error the setter had in mind. **Reading tip:** SNR from `N`, rate from `N f_s`; ignore the voltage and the input frequency.

### 12.9 Five quantiser and PCM questions in the communications papers (9 more marks; not counted in the 12)

Day 11's quantisation ideas are also used in the **communications** papers (pulse-code modulation). They belong to that subject, but each is solved by the formulas of §2, so here they are. The wording of 2019 Q46 and 2021 Q23 is from OCR and its numbers are confirmed by the keys (my results fall inside the official ranges).

| Question | Marks | Statement in short | Solution | Key |
|---|---|---|---|---|
| 2019 Q46 | 2 | A voice signal occupies 5 to 15 kHz; it amplitude-modulates a 600 kHz carrier; the AM signal is sampled at 1.2 times the Nyquist frequency, quantised in 256 levels and binary coded: the bit rate in Mbps | highest frequency `600 + 15 = 615 kHz`, Nyquist rate 1230 kHz, sampling rate `1.2 × 1230 = 1476 kHz`; 256 levels need 8 bits; rate `8 × 1.476 =` **11.81 Mbps** | 11.80 to 11.82 |
| 2021 Q23 | 1 | speech limited to 4 kHz, sampled at 1.25 times the Nyquist rate, 8-bit uniform quantiser, transmitted over an AWGN channel with SNR 26 dB: the least bandwidth for reliable transmission | sampling rate `1.25 × 8 = 10 kHz`, bit rate 80 kbit/s; `SNR = 10^2.6 = 398.1`; Shannon: `B log2(1 + 398.1) ≥ 80 kbit/s`, so `B ≥ 80 / 8.64 =` **9.26 kHz** | 9.24 to 9.28 |
| 2021 Q52 | 2 | a message of 2 V peak to peak, rms 0.1 V and bandwidth 5 kHz goes to a PCM system with a uniform quantiser on a channel of at most 50 kbit/s: the maximum signal to quantisation noise ratio | sampling at 10 kHz allows 5 bits per sample, 32 levels, `Δ = 2/32 = 1/16 V`; noise `Δ² / 12`; signal power `0.1² = 0.01`; ratio `0.01 × 12 × 1024 / 4 =` **30.72** (14.87 dB) | 30.00 to 34.00 |
| 2022 Q64 | 2 | a source with a given density `f(x)`; a one-bit quantiser sends positive samples to `α` and the others to `β`; `α* - β*` for the least mean-square error | the best level of a region is its **centroid** (the mean of the density there). The density rises linearly from 0 at −2 to `h` at 0 and stays at `h` up to 1, so `2h = 1` and `h = 1/2`; `α* = 1/2`, `β* = -2/3`; the difference is `7/6 =` **1.17** | 1.15 to 1.18 |
| 2024 Q57 | 2 | `X(t) = A cos(2π f0 t + θ)` with `A` uniform on −2 to 2, `θ` uniform on 0 to 2π and `R_X(τ) = (2/3) cos(2π f0 τ)`, fed to an 8-bit uniform mid-rise quantiser: the signal to quantisation noise ratio in dB | power `R_X(0) = 2/3`; range −2 to 2, `Δ = 4/256 = 1/64`; noise `Δ² / 12`; ratio `(2/3) × 12 × 4096 = 2^15`; **45.15 dB** | 45.00 to 45.30 |

I checked all five (the last also by a Monte-Carlo run of two million samples). Three remarks. In 2021 Q52 the key is the **linear ratio** 30.72, not the 14.87 dB (the range 30 to 34 would not contain it). In 2022 Q64 the optimal levels come from the **centroid condition**, which is not on any page of the notes: I derived it here (and found the minimum by a numerical search over `(α, β)`). In 2024 Q57 the answer is **not** the rule `6.02 N + 1.76 = 49.92 dB`, which needs a **full-scale sine** (power 2 for the range ±2): the power here is 2/3, one third of that, which is 4.77 dB less, and `49.92 - 4.77 = 45.15 dB`.

---

## 13. Practice (answers at the end of this section)

**P1 · A 6-bit DAC.** A 6-bit DAC is calibrated over the full range 0 to 6.3 V (convention A). (a) What is the step? (b) What is the percentage resolution? (c) What is the output for the code `100101`? (d) What is the largest error of an ideal converter (the full-scale error)? (e) What code gives 2.4 V?

**P2 · A small weighted DAC.** A 3-bit weighted-resistor DAC has the resistors `4 k, 8 k, 16 k` (MSB first), `R_f = 4 k` and `V_Ref = 4 V`. (a) Find the step and the outputs for the codes `011` and `111`. (b) Which `R_f` makes the step 0.5 V? (c) What is the largest current drawn from `V_Ref`?

**P3 · A current-mode ladder.** A 5-bit current-mode R-2R DAC has `R = 12 k`, `R_f = 18 k` and `V_Ref = 3.2 V`. (a) Find `V_o` for the code `11000`. (b) What is the step? (c) What is `V_o` for `11111`? (d) What current does the ladder draw from `V_Ref` for `11000` and for `00001`?

**P4 · One input, two ADCs.** A 6-bit ADC has `V_Ref = 6.4 V` (a step of 0.1 V) and the input `V_a = 3.77 V`. (a) Write the trial codes, the DAC levels and the decisions of the **successive-approximation** ADC, and its result. (b) How many clock periods does it take? (c) What does the **counter** ADC give and after how many periods? Why do the two results differ?

**P5 · A dual-slope ADC.** An 8-bit dual-slope ADC has `V_ref = 2.56 V` and a 100 kHz clock; the input is `V_a = 1.6 V`. (a) How long does the first phase last? (b) What is the count of the second phase and how long does it last? (c) What is the total conversion time? (d) What are the largest and smallest total times over all inputs? (e) What happens to the count if the clock is changed to 200 kHz?

**P6 · A sample-and-hold circuit.** The capacitor is 100 pF and the switch has `R_on = 500 Ω`; the converter is 12-bit with a 4.096 V range (a step of 1 mV); the capacitor leaks 20 pA while the switch is open. (a) Find the time constant. (b) How long must the switch stay closed to reach half an LSB? (c) What is the droop rate and the droop during a 10 µs hold? (d) Compare it with half an LSB.

<details>
<summary><b>Answers</b></summary>

- **P1:** (a) `6.3 / 63 =` **0.1 V**. (b) `100 / 63 =` **1.587 %**. (c) `100101 = 37`, so **3.7 V**. (d) Half a step: **50 mV**. (e) `2.4 / 0.1 = 24`, the code **011000**.
- **P2:** (a) The step is `V_Ref R_f / (R 2^(n-1)) = 4 × 4 / (4 × 4) =` **1 V**; `011` (3) gives **−3 V** and `111` (7) gives **−7 V**. (b) **`R_f = 2 k`** (the step is proportional to `R_f`). (c) The all-ones code: `4 V × (1/4 k + 1/8 k + 1/16 k) = 4 × 0.4375 mS =` **1.75 mA**.
- **P3:** (a) `V_o = -(18 / 12) × 3.2 × 24 / 32 =` **−3.6 V**. (b) `1.5 × 3.2 / 32 =` **0.15 V**. (c) `-0.15 × 31 =` **−4.65 V**. (d) `V_Ref / R = 3.2 V / 12 k =` **0.2667 mA for both codes** (and for every code): the legs always end at 0 V.
- **P4:** (a) The trials and the DAC levels are `100000` (3.2 V, keep), `110000` (4.8 V, reject), `101000` (4.0 V, reject), `100100` (3.6 V, keep), `100110` (3.8 V, reject) and `100101` (3.7 V, keep): the result is **`100101` = 37** (3.7 V), an error of 0.07 V (less than one step). (b) **6 periods**, whatever the input. (c) The counter ADC counts until the DAC level reaches the input: the level 3.7 V is still below 3.77 V, so it goes on to **38** (3.8 V) after **38 periods**. The SAR result **truncates** (never above the input) and the counter result **rounds up** (never below it): the two differ by one code.
- **P5:** (a) `T_1 = 2^8 × 10 µs =` **2.56 ms**. (b) `N_2 = 256 × 1.6 / 2.56 =` **160** counts, **1.6 ms**. (c) **4.16 ms**. (d) The largest is `2^9 × 10 µs =` **5.12 ms** (`V_a = V_ref`) and the smallest `2^8 × 10 µs =` **2.56 ms** (`V_a` near 0). (e) The count is **unchanged (160)**; the times are halved.
- **P6:** (a) `τ = 500 × 100 pF =` **50 ns**. (b) `13 ln 2 × 50 ns =` **450.5 ns** (half an LSB of 12 bits needs 13 bits' worth). (c) `I / C = 20 pA / 100 pF = 0.2 V/s =` **0.2 mV per ms**, so **2 µV** in 10 µs. (d) Half an LSB is 0.5 mV: the droop is **250 times smaller**, so the hold is no problem for such a short time.

</details>

---

## 14. The mistakes that cost marks (checklist)

1. **Using one step convention when the question uses the other.** "Full range 0 to V" means `V / (2^n - 1)`; a reference voltage in a circuit means the formulas of §3 – §4 (§1.1).
2. **Dividing by `2^n` in the weighted DAC, or by `2^(n-1)` in the ladder.** The weighted DAC has `2^(n-1)` (its MSB resistor is `R`); the ladders have `2^n` (§3, §4).
3. **Dropping the minus sign of the inverting converter**, or quoting the sign when the question asks for the magnitude (§3, §12.7).
4. **Adding the weights of the bits that change instead of subtracting them.** From 1110 to 1101 the net change is one count, not three (§12.7).
5. **Using the printed Gate-O-Pedia formulas with the extra `Resolution` factor** (p. 5.77 – 5.79): they have the step twice (§3).
6. **Believing that the voltage-mode ladder keeps its output under load.** It is a source with the output resistance `R` (§4.2).
7. **Saying that the weighted DAC draws a constant current.** It is proportional to the code; only the **current-mode** ladder draws `V_Ref / R` for every code (§4.4).
8. **Mixing up the resistor counts.** The weighted DAC has `n` resistors of `n` different values (spread `2^(n-1) : 1`); the ladder has `2n` resistors of only **two** values (`n - 1` of `R` and `n + 1` of `2R`, the termination included) (§3, §4).
9. **Saying that every extra bit gives 3 dB.** The noise **power** falls to a quarter: 6.02 dB per bit (§2).
10. **Forgetting `+ 1.76` in `SQNR`, or `- 1.76` in ENOB.** The rule is for a full-scale **sine**; a uniform input has no 1.76 (§2).
11. **Using `6.02 N + 1.76` for a signal that does not fill the range.** The SQNR falls 1 dB per dB of amplitude (§2).
12. **Thinking that the quantisation noise depends on the signal.** `Δ² / 12` depends on the step only (§2).
13. **Rounding when the question does not ask for it, or not when it does.** 2024 Q46 wants the nearest integer; Q19 of the conceptual questions wants decimals (§12.6).
14. **Using `N ln 2 τ` for half an LSB.** One LSB: `N ln 2 τ`; half an LSB: `(N + 1) ln 2 τ`. Read which one the question means (§6.1, §12.5).
15. **Taking the S/H gate levels from the threshold alone or from the signal range alone.** An n-channel switch needs `V_m + V_T` to sample and `-V_m + V_T` to hold (§6.2, §12.2).
16. **Copying the n-channel levels for a p-channel switch.** The signs change (Q18 of the conceptual questions; figure 11).
17. **Writing the maximum conversion time of the counter ADC as `2^(n-1) T_CLK`** (the printed error of p. 5.79). It is `2^n - 1` periods (§7).
18. **Saying that the SAR time depends on the input, or that the counter time does not.** SAR: always `n` periods; counter: proportional to the input (§7, §8).
19. **Using the wrong step convention in a SAR trial.** The page example gives 1010 under one convention and 1011 under the other (§8).
20. **Counting `2^n` comparators in a flash converter.** It has `2^n - 1` comparators and `2^n` resistors; the output register has `n` bits (§9).
21. **Thinking that the dual-slope count depends on `R`, `C` and the clock, or that it does not depend on `V_ref`.** The first three cancel; the reference does not (§10).
22. **Ordering the speeds wrongly.** Flash, SAR, counter, dual slope, fastest first (§11).
23. **Calling a DAC monotonic because its MSB error is "small".** A binary-weighted DAC is monotonic exactly when **every weight is larger than the sum of all the lower weights**, that is when every carry step is positive; for an MSB error `e` that is `e > -1` (§5).
24. **Mixing up the SAR result and the counter result.** SAR truncates; the counter rounds up (P4).

---

## 15. One-page formula sheet (copy this)

```
STEP          A (full scale V_FS): step = V_FS / (2^n - 1), all ones gives V_FS.   B (reference V_R): step = V_R / 2^n, all ones gives V_R (1 - 2^-n).
              They differ by 2^n / (2^n - 1): 14.3 % (3 bits), 1.6 % (6), 0.39 % (8), 0.098 % (10).   Use the one the question states.
VOCABULARY    2^n codes, 2^n - 1 steps, % resolution = 100 / (2^n - 1), full-scale error = half a step, dynamic range 6.02 n dB.
QUANTISER     Rounding error in -step/2 .. +step/2; truncating error in 0 .. +step.   Noise power = step^2 / 12 (independent of the signal).
SNR           Full-scale sine: SQNR = 6.02 N + 1.76 dB.   Uniform input: 6.02 N.   Smaller signal: minus the dB below full scale.   +6.02 dB per bit.
ENOB          ENOB = (SINAD - 1.76) / 6.02;   SINAD = 10 log10 (signal power / (noise + distortion power)).   Data rate = N f_s.   Alias: abs(f - k f_s) in 0 .. f_s/2.
WEIGHTED DAC  R, 2R, ..., 2^(n-1) R;  V_o = - V_Ref (R_f / R) D / 2^(n-1);  step = V_Ref R_f / (R 2^(n-1));  current from V_Ref proportional to the code.
R-2R VOLTAGE  Only R and 2R;  V_out = V_Ref D / 2^n (unloaded), output resistance R (load R_L gives V_out R_L / (R + R_L)); buffer it.   Resistance to the right of any node: R.
R-2R CURRENT  Legs to ground or virtual ground;  I = V_Ref D / (R 2^n);  V_o = - R_f I;  current from V_Ref = V_Ref / R for every code.   Same R, R_f, V_Ref: half the weighted step.
DAC ERRORS    DNL = step - 1 LSB;  INL = distance from the line;  carry step 0111.. -> 1000.. is 1 + e (MSB weight 2^(n-1) + e);  e = -1: missing code;  e < -1: output falls.
              MSB tolerance about 1 / 2^n of the weight (0.39 % for 8 bits, 0.098 % for 10, 0.024 % for 12).
S/H           tau = R_on C;  N-bit accuracy: t = N ln 2 tau;  half an LSB: (N + 1) ln 2 tau;  droop = I_leak / C.
              n-channel (V_T > 0): sample V_G >= V_m + V_T, hold V_G <= -V_m + V_T.   p-channel (V_T < 0): sample V_G <= -V_m + V_T, hold V_G >= V_m + V_T.
COUNTER ADC   code = ceil(V_a / step), time = code periods, up to 2^n - 1, proportional to the input;  average (2^n - 1) / 2;  error 0 .. +1 step.
SAR ADC       n trials, MSB first, keep a bit if V_DAC <= V_a;  time n T_clk for every input;  result truncates;  one comparator, one DAC.
FLASH ADC     2^n - 1 comparators, 2^n resistors, priority encoder;  one clock period;  fastest;  impractical above about 8 bits.
DUAL SLOPE    T_1 = 2^n T_clk;  N_2 = 2^n V_a / V_ref;  total 2^n (1 + V_a / V_ref) T_clk, from 2^n to 2^(n+1) periods;  independent of R, C, f_clk;  follows V_ref;  rejects mains.
SPEED         flash (1 period) > SAR (n) > counter (up to 2^n - 1) > dual slope (2^n to 2^(n+1)).
PYQ           2020 Q20: 3.069 V.  2020 Q36: C (13 V, -7 V).  2021 Q20: 4.5 V.  2023 Q31: 10 bits.  2023 Q62: 8.32 us.  2024 Q46: B (ENOB 8.01).  2025 Q35: 250 mV.  2025 Q44: A (61.96 dB, 10 Mbps).
```

---

## 16. Self-test before you move to D12

You are ready if you can, **without looking**:

- [ ] write the step, the all-ones output and the percentage resolution under **both conventions**, and say which one a question means
- [ ] derive `Δ² / 12` and `6.02 N + 1.76 dB`, and adjust it for a smaller signal or a uniform input
- [ ] compute ENOB from SINAD, and find the alias of a tone
- [ ] derive the weighted-DAC formula from the virtual ground and state its step, its resistor spread and the current it draws
- [ ] explain **why** the ladder has only `R` and `2R` (the resistance to the right of a node is `R`) and compute a voltage-mode and a current-mode output
- [ ] say which DAC draws a constant current and which needs a buffer
- [ ] state the carry step `1 + e`, say when a DAC loses a code or stops being monotonic, and give the tolerance of the MSB branch
- [ ] draw the S/H circuit, derive `t = N ln 2 τ`, and find the gate levels of an n-channel and a p-channel switch
- [ ] run the counter, SAR, flash and dual-slope converters by hand, give the clock periods of each and the count of the dual slope
- [ ] order the four ADCs by speed and give the number of comparators of the flash converter
- [ ] solve the eight past-year questions of §12 from the paper
- [ ] score at least 17/20 on `DE11_Conceptual_Questions.md`

**D12 preview: memories and computer organisation.** Day 12 goes from converters to **memory**: the ROM family (ROM, PROM, EPROM, EEPROM, flash), the SRAM and DRAM cells, how a chip is organised into rows and columns, and how a decoder (D6) and several chips make a larger memory (address lines, chip counts). It then turns to the **organisation of a small computer**: instruction formats, addressing modes, the data path and pipelining. The techniques are those of this course so far: powers of two, decoders and registers. The questions ask for address lines, memory sizes, chip counts, the size of instruction fields and the cycles of a pipeline.

---

## 17. Sources and further reading

**Pages read for this note.**

- **Gate-O-Pedia notes** (`01_Notes/GateOPedia_EC_ShortNotes_PW_2022.pdf`; footer "GATE WALLAH ELECTRONICS & COMMUNICATION HANDBOOK"), **pp. 5.76 – 5.82** (PDF pages 376 – 382), **all viewed as page images** and read as text. They contain: the resolution and percentage resolution, the analog output as step times code, the full-scale error and the offset voltage (p. 5.76); the weighted-resistor DAC (Fig. 6.3) and the R-2R ladder (Fig. 6.4) (p. 5.77); its non-inverting and inverting circuits (Fig. 6.5, p. 5.78) and the current-switched ladder (Fig. 6.6, p. 5.78 – 5.79); the counter-type ADC (Fig. 6.7, p. 5.79 – 5.80), the successive-approximation ADC with its worked example (Fig. 6.8, p. 5.80), the flash ADC (Fig. 6.9, p. 5.81) and the dual-slope ADC (Fig. 6.10 and 6.11, p. 5.81 – 5.82). The handbook's Digital Electronics part **ends on p. 5.82**: p. 5.83 is an advertisement and p. 5.84 the cover of "Electronic Devices". **It has no sample-and-hold circuit, no quantisation noise, SNR or ENOB, no aliasing, no DAC errors, and no memories (the handbook's separate *Computer Organization* chapter, pp. 10.1 – 10.20, is used on D12).** **Things found wrong or loose on those pages:** (1) the weighted DAC's `V_out` (p. 5.77) contains the step **twice** and has **no minus sign** (its full-scale formula is right); (2) the heading "Accuracy R-2R ladder network (a) Non-inverting" is a mislabel, and Fig. 6.4 labels its legs B1, B2, B2, B3; (3) the non-inverting formula (p. 5.78) and the current-mode formula (p. 5.79) carry the same extra `Resolution` factor; (4) the **inverting** circuit of Fig. 6.5 is drawn with `R_1` on the `+` input and in the feedback, and its formula `-(V_Ref / 2^n) Resolution (1 + R_f / (R + R_1))` is garbled, so **I did not use it**; (5) the counter ADC (p. 5.79) has a stray sentence about a capacitor, prints "maximum conversion time = `2^(n-1) T_CLK`" and "average conversion time = `2^(n-1) T_CLK`" (the maximum is `2^n - 1` periods), and calls the DAC output `V_Ref` in its working; (6) the second bullet of the SAR algorithm (p. 5.80) repeats "`V_a > V_Ref`" (a typo); (7) the flash ADC "No. of registers required = `2^n`" (p. 5.81) is wrong (the comparators number `2^n - 1`, the resistors `2^n`); (8) the speed note on p. 5.82, "Flash-type `<` SAR-type `>` Dual slope", has garbled signs. The claims that the dual-slope converter is the "most accurate" and the "slowest" are the page's: I checked the speed (§11), **not the accuracy**.
- **Wikipedia, read as text extracts by a web-fetch assistant.** *Resistor ladder*, *Sample and hold*, *Successive-approximation ADC*, *Integrating ADC*, *Flash ADC* and *Effective number of bits* **in full**; *Analog-to-digital converter*, *Digital-to-analog converter* and *Quantization (signal processing)* **in part**. What I took: the ladder with two resistor values and `V_out = V_Ref D / 2^n` in voltage and current mode; the S/H circuit as a capacitor, a switch and a buffer, and the droop (**the page has no acquisition-time formula**: §6.1 is derived here); that the SAR ADC needs one clock period per bit; for the integrating ADC `V_in = -V_ref t_d / t_u`, the independence of `R` and `C` and the choice of an integration time that is a whole number of mains periods; for the flash ADC `2^n - 1` comparators and that resolutions above about 8 bits are impractical; the formula `ENOB = (SINAD - 1.76) / 6.02`; `Q = E_FSR / 2^M`, the `±½ LSB` error, `Δ² / 12`, mid-rise and mid-tread quantisers and `6.02 M + 1.76 dB`; aliasing. **Things I could not verify from those pages:** the types and relative speeds of the ADCs on the ADC page (I took the speed order from Gate-O-Pedia and checked it by counting clock periods), and the DNL and INL definitions on the DAC page (§5 gives the standard definitions and checks them by script). Several of these pages carry maintenance tags (`[citation needed]`, `[dubious]`, "multiple issues"): I used them for definitions and for facts that I could also check by script.
- **The past-year questions:** the question papers and answer keys in `02_Previous_Year_Papers/` (§12 says how I searched them). The 2019 – 2021 papers have **no text layer**: I used OCR and viewed the page images, so a converter question may have been missed there. For 2022 – 2026 I searched the text. **Not found anywhere in 2019 – 2026: a question on the counter, successive-approximation, flash or dual-slope ADC.**

**Not on those pages, so derived here and verified in this repository** (`tools/verify_de11.py` with `tools/de11_lib.py`; figures by `tools/make_figures_de11.py` with `tools/conv_draw.py`): the two step conventions and their gap; the weighted-resistor DAC and both ladders solved by Kirchhoff's current law for every code (the Thevenin resistance of the ladder, a solved ladder with a residual check, the reference currents); the DNL, INL and monotonicity examples and the tolerance of the MSB; the RC acquisition time against a time-stepping simulation, the tracking lag, and the gate levels of n-channel and p-channel switches by brute force; the quantisation noise, SQNR, the effect of a smaller signal, ENOB and aliasing, measured on up to a million samples; the four converters run as algorithms on fine grids of inputs, the flash bubble example and the dual-slope independence and mains rejection; the speed order; the eight past-year questions and the five of §12.9; and the 20 conceptual questions and 6 practice problems.

**Limits.** The converters are **ideal**: no offset, gain or linearity errors in the ADCs, no comparator offset (except in the one bubble example), no clock jitter and no thermal noise; the DAC resistors are exact except in the DNL examples. The S/H circuit is an ideal switch with `R_on` and a capacitor: **no charge injection, no clock feedthrough, no aperture jitter, no body effect** (the question ignores it too); and I did not compute how a real reference with an output resistance moves with the code. The SQNR rule is an approximation: it agrees with the measured values within 0.3 dB for 6 bits or more and the gap shrinks as `N` grows (§2). The statements about practical matching of the ladder, and about which ADC suits which application, are the usual textbook design remarks and were **not computed here**. The Gate-O-Pedia errors above are my reading of the page images. **I could not find the origin of the 33.36 dB of 2025 Q44's options C and D.** That the setter of 2021 Q20 had the step `7.68 / 256` in mind is **my inference**. 2021 Q23 uses the Shannon capacity formula `C = B log2(1 + S/N)`, which I took as known and did not derive. The 2019 – 2021 papers are image-only (see above). **I did not read a textbook for this note.**

**Recommended practice:** the data-converter sections of a digital-electronics text (for example the chapter on interfacing with the analog world in T. L. Floyd, *Digital Fundamentals*), the data-converter chapters of Millman and Halkias, *Integrated Electronics*, and an NPTEL course on data converters; I did **not** read them for this note.
