# Digital Day 11 — 20 Conceptual Questions (Data Converters)

**Companion to:** `DE11_Data_Converters.md` (read §1–§11 first)
**Time:** 45 minutes, pencil and paper. A calculator for the logarithms is fine (the GATE exam provides one); every other number works out by hand. **Write the table of trial codes, or the count, for every question that describes a converter.**
**Format:** GATE style. Each question tests **one idea**, and the wrong options are the mistakes students actually make.

| Type | How it works | Self-score |
|---|---|---|
| **MCQ** | exactly one correct option | 1 mark if right |
| **MSQ** | one or more correct options; **no partial credit** | 1 mark only if your set is exactly right |
| **NAT** | type a number, no options | 1 mark if right |

Unless a question says otherwise: a converter "calibrated over the full range 0 to V" gives `V` for the all-ones code (the step is `V / (2^n - 1)`); a reference voltage `V_Ref` in a circuit follows the formulas of the note (`2^(n-1)` for the weighted-resistor DAC, `2^n` for the ladders); op-amps, comparators, switches and clocks are ideal; "dB" for a signal-to-noise ratio is `10 log10` of a power ratio; "the magnitude" of an output means the sign is dropped. `Q'` is the complement of `Q`.

Every answer is re-checked by `tools/verify_de11.py`: the weighted-resistor DAC and both ladders are solved by Kirchhoff's current law with an exact solver for every code; the four ADCs are run as algorithms on fine grids of inputs and their clock periods counted; the quantisation noise is measured on up to a million samples; the sampling switch is solved by brute force over every pair of voltages; the key below is parsed from this file and compared with the 20 answers computed there. Each answer was also derived by hand.

## What is in the set

| # | Type | Concept | Level | Review in the D11 note |
|---|---|---|---|---|
| 1 | NAT | The least number of bits for a percentage resolution of 0.05 % | Easy | §1 |
| 2 | MCQ | The output of a DAC calibrated over the full range | Easy | §1.1 |
| 3 | NAT | The full-scale error of an ideal DAC | Easy | §1, §2 |
| 4 | MSQ | Facts about the quantisation noise | Medium | §2 |
| 5 | NAT | The SQNR of a half-amplitude sine in a 14-bit ADC | Medium | §2 |
| 6 | NAT | The output of a weighted-resistor DAC | Medium | §3 |
| 7 | MCQ | The LSB resistor of a weighted-resistor DAC | Easy | §3 |
| 8 | NAT | The unloaded output of a voltage-mode R-2R ladder | Medium | §4.2 |
| 9 | NAT | A current-mode R-2R DAC with gain | Medium | §4.3 |
| 10 | MSQ | The ladders and the currents they draw from the reference | Medium | §3, §4 |
| 11 | MSQ | The counter ADC | Medium | §7 |
| 12 | NAT | The clock frequency of a successive-approximation ADC | Easy | §8 |
| 13 | MCQ | A successive-approximation conversion by hand | Medium | §8 |
| 14 | MCQ | A bubble in a flash ADC | Hard | §9 |
| 15 | NAT | The conversion time of a dual-slope ADC | Medium | §10 |
| 16 | MSQ | What the dual-slope count depends on | Hard | §10 |
| 17 | NAT | The acquisition time to half an LSB | Medium | §6.1 |
| 18 | MCQ | The gate levels of a p-channel sampling switch | Hard | §6.2 |
| 19 | NAT | The effective number of bits from two powers | Medium | §2 |
| 20 | MCQ | The speed order of the four ADCs | Easy | §11 |

---

## Part A: Resolution, calibration and quantisation noise

### Q1 · NAT
The percentage resolution of an `n`-bit converter is `100 / (2^n - 1)` per cent. The least number of bits for which it does not exceed 0.05 % is ______.

### Q2 · MCQ
An 8-bit DAC is calibrated over the full range 0 to 12.75 V (the all-ones code gives 12.75 V). Its output for the input code `11001000` is

- (A) 9.96 V
- (B) 10.00 V
- (C) 10.05 V
- (D) 2.75 V

### Q3 · NAT
A 10-bit DAC is calibrated over the full range 0 to 10.23 V. The largest full-scale error that an **ideal** converter of this kind can have (half a step) is ______ mV.

### Q4 · MSQ
An ideal rounding ADC has the step `Δ`. Which of the following statements are correct?

- (A) For inputs inside its range the quantisation error lies between `-Δ/2` and `+Δ/2`.
- (B) For an input that wanders over many steps the mean-square quantisation error is `Δ² / 12`.
- (C) Each additional bit of resolution lowers the quantisation noise **power** by about 3 dB.
- (D) Making the input signal smaller increases the quantisation noise power.

### Q5 · NAT
An ideal 14-bit ADC is driven by a sine wave whose amplitude is **half** of the full-scale amplitude. Its signal-to-quantisation-noise ratio is ______ dB (one decimal place).

---

## Part B: Digital-to-analogue converters

### Q6 · NAT
A 5-bit weighted-resistor DAC (an inverting summing amplifier) has the input resistors `5 kΩ, 10 kΩ, 20 kΩ, 40 kΩ, 80 kΩ` from the MSB to the LSB, a feedback resistor `R_f = 10 kΩ` and `V_Ref = 4 V`. The **magnitude** of the output voltage for the code `10011` is ______ V.

### Q7 · MCQ
An 8-bit weighted-resistor DAC has a 2 kΩ resistor on its MSB. The resistor on its LSB is

- (A) 16 kΩ
- (B) 256 kΩ
- (C) 510 kΩ
- (D) 512 kΩ

### Q8 · NAT
A 6-bit R-2R ladder in **voltage mode** has `V_Ref = 6.4 V` and no load. The output voltage for the code `101010` is ______ V.

### Q9 · NAT
An 8-bit R-2R ladder in **current mode** feeds an inverting summing amplifier. The ladder has `R = 10 kΩ`, the feedback resistor is `R_f = 20 kΩ` and `V_Ref = 5 V`. The **magnitude** of the output voltage for the input code `A0` (hexadecimal) is ______ V.

### Q10 · MSQ
Which of the following statements are correct?

- (A) An R-2R ladder DAC needs only two different resistor values, `R` and `2R`, whatever the number of bits.
- (B) A weighted-resistor DAC draws the same current from `V_Ref` for every input code.
- (C) A current-mode R-2R DAC draws the same current from `V_Ref` for every input code.
- (D) The unloaded output of a voltage-mode R-2R ladder keeps its value when a load resistor of value `R` is connected to it.

---

## Part C: Analogue-to-digital converters

### Q11 · MSQ
A counter-type (ramp) ADC with `n` bits converts inputs between 0 and its full-scale value. Which of the following statements are correct?

- (A) The conversion time is proportional to the input voltage.
- (B) A full-scale input needs `2^n - 1` clock periods.
- (C) The conversion takes the same time for every input.
- (D) At the end of the conversion the DAC level is never below the input and exceeds it by less than one step.

### Q12 · NAT
A 12-bit successive-approximation ADC must convert 500 000 samples per second. It uses **one clock period per bit** and nothing else (the time of sampling and of the control logic is ignored). The least clock frequency is ______ MHz.

### Q13 · MCQ
A 4-bit successive-approximation ADC has `V_ref = 8 V`, so its step is `8 / 16 = 0.5 V`, and its DAC level for the trial code `D` is `0.5 D` volts. The input is 5.3 V. The output code is

- (A) `1001`
- (B) `1010`
- (C) `1011`
- (D) `1100`

### Q14 · MCQ
A 3-bit flash ADC has `V_ref = 4 V`; comparator `C_k` (`k = 1 … 7`) is on when the input is at least `k × 0.5 V`. A priority encoder gives, in binary, the number of the **highest** comparator that is on. Because of an offset in `C3`, the comparator outputs `C1 … C7` read `1 1 0 1 0 0 0`. The encoder output is

- (A) `010`
- (B) `011`
- (C) `100`
- (D) `111`

### Q15 · NAT
A 10-bit dual-slope ADC has `V_ref = 5 V` and a 1 MHz clock. It converts the input `V_a = 3.75 V`. The total conversion time (both phases) is ______ ms (three decimal places).

### Q16 · MSQ
A dual-slope ADC converts a fixed input `V_a`. Which of the following changes leave the output count **unchanged**? (Each changed quantity stays constant during a conversion and is the same in both phases.)

- (A) The integrator resistor `R` is increased by 20 %.
- (B) The integrator capacitor `C` is decreased by 30 %.
- (C) The clock frequency is changed (the counter still counts `2^n` periods in the first phase).
- (D) The reference voltage `V_ref` is increased by 10 %.

---

## Part D: Sample-and-hold, effective bits and speed

### Q17 · NAT
A sample-and-hold circuit has the time constant `τ = R_on C = 0.5 µs`. The input may jump from one end of the range of a 10-bit ADC to the other. The least time for which the switch must stay closed, so that the capacitor voltage is within **half an LSB** of the input, is ______ µs (two decimal places).

### Q18 · MCQ
The switch of a sample-and-hold circuit is a p-channel enhancement MOSFET with `V_T = -2 V`. The input and the capacitor voltages stay within ±5 V, the substrate is connected to the most positive voltage, and the body effect is ignored. To sample, the gate must be driven to at most `V_G1`, so that the switch conducts for every input; to hold, to at least `V_G2`, so that it is off for every pair of voltages. `(V_G1, V_G2)` is

- (A) (−7 V, 3 V)
- (B) (−3 V, 7 V)
- (C) (3 V, −7 V)
- (D) (−5 V, 5 V)

### Q19 · NAT
A full-scale sine is applied to a 12-bit ADC. The fundamental component in the output has a normalised power of 0.5 W, and the total noise and distortion has a normalised power of 2 µW. The effective number of bits is ______ (two decimal places).

### Q20 · MCQ
For a 10-bit converter, the four ADC types in order of **decreasing speed** (fastest first) are

- (A) flash, successive approximation, counter, dual slope
- (B) successive approximation, flash, counter, dual slope
- (C) flash, dual slope, successive approximation, counter
- (D) flash, counter, successive approximation, dual slope

---

## Score yourself

<details>
<summary><b>Answer key (open after you finish all 20)</b></summary>

| Q | Answer | Q | Answer |
|---|---|---|---|
| 1 | 11 (range 11 to 11) | 11 | A, B, D |
| 2 | B | 12 | 6 (range 6 to 6) |
| 3 | 5 (range 5 to 5) | 13 | B |
| 4 | A, B | 14 | C |
| 5 | 80.0 (range 79.9 to 80.1) | 15 | 1.792 (range 1.791 to 1.793) |
| 6 | 9.5 (range 9.5 to 9.5) | 16 | A, B, C |
| 7 | B | 17 | 3.81 (range 3.80 to 3.82) |
| 8 | 4.2 (range 4.2 to 4.2) | 18 | A |
| 9 | 6.25 (range 6.25 to 6.25) | 19 | 8.67 (range 8.66 to 8.68) |
| 10 | A, C | 20 | A |

**How to read your score**

| Score | What to do |
|---|---|
| 17–20 | You are ready for D12 (memories and computer organisation). |
| 13–16 | Re-read the "Review" section for each question you missed, then redo only those questions tomorrow. |
| 12 or less | Re-read §1–§11 of the D11 note, redo the practice problems P1–P6 and the eight past-year questions with the solution covered, then retake this set after 24 hours. |

Keep a note of **why** each miss happened: a convention slip (which step size, `V / (2^n - 1)` or `V / 2^n`), a formula slip (`2^n` against `2^(n-1)`, the minus sign, which resistor carries which weight), a noise slip (3 dB per bit, the 1.76, a signal below full scale, the noise power depending on the signal), a time slip (`N ln 2 τ` against `(N + 1) ln 2 τ`, the clock periods of each ADC, which phase of the dual slope), a switch slip (the sign of `V_T` for a p-channel switch, which end of the range decides) or a counting slip (comparators `2^n - 1`, the codes of a bubble). Those are six different habits, and each has its own cure in the note.

</details>

## Solutions

<details>
<summary><b>Q1 · The least number of bits for a percentage resolution of 0.05 %</b></summary>

**Answer: 11.**

With 10 bits the percentage resolution is `100 / 1023 = 0.0978 %`, twice too coarse; with 11 bits it is `100 / 2047 = 0.0489 %`, which is below 0.05 %. (The reference convention `100 / 2^n` gives the same answer: 0.0977 % and 0.0488 %.) The wrong answers: 10 (the "round" 0.1 %) and 12 or more (more bits than needed: 12 bits give 0.0244 %).

*Review:* §1.
</details>

<details>
<summary><b>Q2 · The output of a DAC calibrated over the full range</b></summary>

**Answer: B.**

"Calibrated over the full range 0 to 12.75 V" puts 12.75 V on the all-ones code, so the step is `12.75 / 255 = 0.05 V`. The code `11001000 = 128 + 64 + 8 = 200`, and `200 × 0.05 =` **10 V**. The wrong options: (A) divides by 256 instead of 255 (9.96 V); (C) uses the code plus one, 201 (10.05 V); (D) is the output for the **complemented** code `00110111 = 55` (2.75 V).

*Review:* §1.1.
</details>

<details>
<summary><b>Q3 · The full-scale error of an ideal DAC</b></summary>

**Answer: 5.**

The step is `10.23 V / 1023 = 10 mV`. The output of an ideal converter can differ from the exact value by at most **half a step** (Gate-O-Pedia: "% full-scale error = ½ × % resolution"): 5 mV, which is 0.049 % of 10.23 V. The wrong answers: 10 (a whole step) and 2.5 (a quarter of a step).

*Review:* §1, §2.
</details>

<details>
<summary><b>Q4 · Facts about the quantisation noise</b></summary>

**Answer: A, B.**

(A) is correct: a rounding quantiser puts the level nearest to the input, so the error is within half a step (the famous "±½ LSB"). (B) is correct: for an error spread evenly over `-Δ/2 … +Δ/2` the mean square is `Δ² / 12`. (C) is wrong: one more bit halves `Δ`, so `Δ² / 12` falls to a **quarter**, which is **6.02 dB**, not 3 dB. (D) is wrong: the noise power `Δ² / 12` does not depend on the signal at all; a smaller signal lowers the **ratio** because the signal power falls (I measured the noise power of an input ten times smaller and got the same value to within 2 %).

*Review:* §2.
</details>

<details>
<summary><b>Q5 · The SQNR of a half-amplitude sine in a 14-bit ADC</b></summary>

**Answer: 80.0.**

A full-scale sine gives `6.02 × 14 + 1.76 = 86.04 dB`. Half the amplitude is a **quarter of the signal power** while the noise power is unchanged, so the ratio falls by `20 log10 2 = 6.02 dB`: `86.04 - 6.02 = 80.02 ≈` **80.0 dB** (measured on a simulated quantiser: 80.0). The wrong answers: 86.0 (no correction for the amplitude), 83.0 (`-3 dB`, treating half the amplitude as half the power) and 74.0 (`-12 dB`, a quarter of the amplitude).

*Review:* §2.
</details>

<details>
<summary><b>Q6 · The output of a weighted-resistor DAC</b></summary>

**Answer: 9.5.**

With the MSB resistor `R = 5 kΩ` the step is `V_Ref R_f / (R 2^(n-1)) = 4 × 10 / (5 × 16) = 0.5 V`. The code `10011 = 16 + 2 + 1 = 19`, so the magnitude of the output is `19 × 0.5 =` **9.5 V** (the actual output is −9.5 V, because the summing amplifier inverts). The wrong answers: 4.75 V (dividing by `2^n = 32` instead of `2^(n-1) = 16`) and 9.0 V (using the code 18).

*Review:* §3.
</details>

<details>
<summary><b>Q7 · The LSB resistor of a weighted-resistor DAC</b></summary>

**Answer: B.**

The resistors are `R, 2R, 4R, …, 2^(n-1) R` from the MSB to the LSB: with `R = 2 kΩ` and `n = 8` the LSB resistor is `2 kΩ × 2^7 =` **256 kΩ**. The wrong options: (A) 16 kΩ is `2 × 8` (the number of bits instead of the power of two); (C) 510 kΩ is `2 × 255`; (D) 512 kΩ is `2 × 2^8`, one power too many.

*Review:* §3.
</details>

<details>
<summary><b>Q8 · The unloaded output of a voltage-mode R-2R ladder</b></summary>

**Answer: 4.2.**

In voltage mode the unloaded output is `V_Ref D / 2^n`. The code `101010 = 32 + 8 + 2 = 42`, so `V = 6.4 × 42 / 64 =` **4.2 V**. The wrong answers: 4.27 V (dividing by `2^n - 1 = 63`) and 8.4 V (dividing by `2^(n-1) = 32`, the weighted-DAC denominator).

*Review:* §4.2.
</details>

<details>
<summary><b>Q9 · A current-mode R-2R DAC with gain</b></summary>

**Answer: 6.25.**

In current mode `I = V_Ref D / (R 2^n)` reaches the summing node and `V_o = - R_f I = -(R_f / R) V_Ref D / 2^n`. The code `A0` (hexadecimal) is `160`, so `abs(V_o) = 2 × 5 × 160 / 256 =` **6.25 V**. The wrong answers: 12.5 V (using `2^(n-1) = 128`) and 3.125 V (forgetting the gain `R_f / R = 2`).

*Review:* §4.3.
</details>

<details>
<summary><b>Q10 · The ladders and the currents they draw from the reference</b></summary>

**Answer: A, C.**

(A) is correct: the ladder uses `R` and `2R` for any number of bits. (B) is wrong: the weighted DAC draws a current proportional to the code (it is zero for the code 0). (C) is correct: in current mode every leg ends at 0 V (ground or the virtual ground), so the ladder draws `V_Ref / R` for every code. (D) is wrong: the voltage-mode ladder is a source with the **output resistance `R`**, so a load `R` halves the output.

*Review:* §3, §4.
</details>

<details>
<summary><b>Q11 · The counter ADC</b></summary>

**Answer: A, B, D.**

The counter ADC counts up until the DAC level reaches the input: the number of clock periods is `ceil(V_a / step)`. (A) is correct: the time is proportional to the input. (B) is correct: the full-scale input needs `2^n - 1` periods. (C) is wrong, because of (A). (D) is correct: the count stops at the first DAC level that is not below the input, so the final level is at most one step above it (I ran the converter on fine grids of inputs for 3, 4 and 6 bits).

*Review:* §7.
</details>

<details>
<summary><b>Q12 · The clock frequency of a successive-approximation ADC</b></summary>

**Answer: 6.**

A successive-approximation ADC makes **one trial per bit**, MSB first, so a 12-bit conversion takes 12 clock periods whatever the input. At 500 kS/s it must finish in 2 µs, so the clock is at least `12 × 500 kHz =` **6 MHz**. The wrong answers: 41.7 kHz (`500 kHz / 12`, dividing instead of multiplying) and 2048 MHz (`2^12 × 500 kHz`, the clock of a counter ADC that needs the full count).

*Review:* §8.
</details>

<details>
<summary><b>Q13 · A successive-approximation conversion by hand</b></summary>

**Answer: B.**

The trials, MSB first, with the DAC level `0.5 D`: `1000` gives 4.0 V (not above 5.3 V: keep the bit); `1100` gives 6.0 V (above: clear it); `1010` gives 5.0 V (keep); `1011` gives 5.5 V (above: clear it). The result is **`1010`** (5.0 V). The wrong options: (C) `1011` is the **rounded** value (`5.3 / 0.5 = 10.6` rounds to 11), but the SAR result is truncated; (D) `1100` is the first trial that overshoots; (A) `1001` would need the third trial (5.0 V) to be rejected.

*Review:* §8.
</details>

<details>
<summary><b>Q14 · A bubble in a flash ADC</b></summary>

**Answer: C.**

The encoder looks for the **highest** comparator that is on. In `C1 … C7 = 1 1 0 1 0 0 0` that is `C4`, so the output is `4 = 100`. The zero at `C3` is a "hole below the highest one" and a priority encoder ignores it (the true code for an input between 2.0 V and 2.5 V is 4 as well). The wrong options each count something else: (A) `010` is the run of ones from the bottom (`C1` and `C2`); (B) `011` is the **number of ones**; (D) `111` is the number of comparators.

*Review:* §9.
</details>

<details>
<summary><b>Q15 · The conversion time of a dual-slope ADC</b></summary>

**Answer: 1.792.**

The first phase lasts `2^10 = 1024` clock periods. The second phase counts `N_2 = 2^n V_a / V_ref = 1024 × 3.75 / 5 = 768` periods. The total is `1024 + 768 = 1792` periods, which at 1 MHz is **1.792 ms**. The wrong answers: 1.024 ms (the first phase only), 0.768 ms (the second phase only) and 2.048 ms (the maximum, `2^(n+1)` periods, for an input equal to `V_ref`).

*Review:* §10.
</details>

<details>
<summary><b>Q16 · What the dual-slope count depends on</b></summary>

**Answer: A, B, C.**

The count is `N_2 = 2^n V_a / V_ref`: the integrator resistor and capacitor and the clock period appear in both phases and **cancel**, so (A), (B) and (C) leave it unchanged (I checked with exact arithmetic for random values of `R`, `C` and the clock period). (D) changes it: the reference sets the slope of the second phase, and a reference 10 % higher gives a count about 9 % lower.

*Review:* §10.
</details>

<details>
<summary><b>Q17 · The acquisition time to half an LSB</b></summary>

**Answer: 3.81.**

The error left after the time `t` is `e^(-t/τ)` of the jump. Half an LSB of a 10-bit converter is `2^(-11)` of the full range, so `t = 11 ln 2 × τ = 11 × 0.693 × 0.5 µs =` **3.81 µs**. The wrong answers: 3.47 µs (`10 ln 2 τ`, one LSB instead of half an LSB), 5.0 µs (ten time constants) and 5.5 µs (eleven time constants).

*Review:* §6.1.
</details>

<details>
<summary><b>Q18 · The gate levels of a p-channel sampling switch</b></summary>

**Answer: A.**

For a p-channel switch the source is the **higher** channel terminal, and the switch conducts when `V_source - V_G ≥ abs(V_T) = 2 V`. **Sampling** must work for every input: the worst case is the source at the bottom of the range, −5 V, so `V_G ≤ -5 - 2 =` **−7 V**. **Holding** needs the switch off for every pair of voltages: the worst case is the source at the top, +5 V, so `V_G ≥ 5 - 2 =` **3 V**. The pair is **(−7 V, 3 V)**; I confirmed it by brute force over every pair of input and capacitor voltage. The wrong options: (B) `(-3, 7)` adds `abs(V_T)` instead of subtracting it; (C) swaps the two levels; (D) ignores the threshold.

*Review:* §6.2.
</details>

<details>
<summary><b>Q19 · The effective number of bits from two powers</b></summary>

**Answer: 8.67.**

`SINAD = 10 log10(0.5 W / 2 µW) = 10 log10(250 000) = 53.98 dB`, and `ENOB = (53.98 - 1.76) / 6.02 =` **8.67**. The wrong answers: 8.97 (forgetting to subtract 1.76: `53.98 / 6.02`), 9 (rounding to a whole number of bits, which the question does not ask) and 12 (the nominal resolution).

*Review:* §2.
</details>

<details>
<summary><b>Q20 · The speed order of the four ADCs</b></summary>

**Answer: A.**

Count the clock periods of a 10-bit conversion: the flash ADC takes **1**, the successive-approximation ADC **10**, the counter ADC up to **1023** and the dual-slope ADC **1024 to 2048**. The fastest first is **flash, SAR, counter, dual slope**. The wrong options: (B) swaps the first two; (C) puts the dual slope second; (D) puts the counter before the SAR (the counter ADC is slower for every `n ≥ 3`).

*Review:* §11.
</details>
