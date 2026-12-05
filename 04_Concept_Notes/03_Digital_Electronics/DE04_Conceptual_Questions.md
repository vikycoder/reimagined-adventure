# Digital Day 4 — 20 Conceptual Questions (Static CMOS Logic)

**Companion to:** `DE04_Static_CMOS_Logic.md` (read §1–§6 first)
**Time:** 40 minutes, pencil and paper. No calculator is needed: every number works out by hand (the only roots are `√4 = 2` and `√9 = 3`). **Draw the transistor network for every question that gives a function.**
**Format:** GATE style. Each question tests **one idea**, and the wrong options are the mistakes students actually make.

| Type | How it works | Self-score |
|---|---|---|
| **MCQ** | exactly one correct option | 1 mark if right |
| **MSQ** | one or more correct options; **no partial credit** | 1 mark only if your set is exactly right |
| **NAT** | type a number, no options | 1 mark if right |

Unless a question says otherwise, use the **square-law model without channel-length modulation**, `I_D(sat) = (k/2)(V_GS − V_T)²`, where `k` (written `k_n`, `k_p`) includes the factor `μ·C_ox·W/L` of the device.

Every answer is re-checked by `tools/verify_de04.py`: the gate functions and the pull-up and pull-down conduction by a switch-level simulation of the transistor networks, the inverter numbers by solving the current equation for the output voltage, the sizing and delay numbers by an explicit resistance count, the pass-transistor levels by numerical integration, and the power numbers by counting input transitions. Each answer was also derived by hand.

## What is in the set

| # | Type | Concept | Level | Review in the D4 note |
|---|---|---|---|---|
| 1 | MCQ | The complementary property of a static CMOS gate | Easy | §4 |
| 2 | NAT | Counting the transistors of a gate plus an inverter | Easy | §4 |
| 3 | MSQ | The regions of the inverter transfer curve and the supply current | Medium | §2 |
| 4 | NAT | The switching threshold with unequal thresholds and strengths | Medium | §2 |
| 5 | MSQ | Which changes lower the switching threshold | Medium | §2 |
| 6 | MSQ | Which changes leave the DC curve unchanged | Medium | §3 |
| 7 | NAT | The low noise margin from the unity-gain point | Hard | §3 |
| 8 | MSQ | Logic levels and static power of the inverter (2022 Q28 style) | Medium | §2, §6 |
| 9 | NAT | An inverter with its input tied to its output (2022 Q18 style) | Medium | §2 |
| 10 | MCQ | Reading the function from a pull-down network | Easy | §4 |
| 11 | MSQ | Which functions fit in one complementary stage | Medium | §4 |
| 12 | MCQ | The dual pull-up network | Medium | §4 |
| 13 | NAT | Sizing a gate for equal drive | Medium | §4 |
| 14 | MCQ | A circuit whose output can float (2019 Q14 style) | Medium | §4, §5 |
| 15 | NAT | The delay of a NOR3 against a NAND3 | Medium | §4, §6 |
| 16 | MSQ | The levels passed by nMOS, pMOS and the transmission gate | Medium | §1, §5 |
| 17 | NAT | The transistor count of a transmission-gate XOR | Hard | §5 |
| 18 | MSQ | Tri-state outputs and bus contention | Easy | §5 |
| 19 | NAT | The energy dissipated in one charging transition | Medium | §6 |
| 20 | NAT | Dynamic power with a switching activity factor | Hard | §6 |

---

## Part A: The switch, the complementary property, the inverter and its threshold

### Q1 · MCQ
In a static complementary CMOS gate the pull-up network (pMOS) and the pull-down network (nMOS) are built so that, for every combination of the inputs:

- (A) exactly one of the two networks conducts, so the output is always connected either to `V_DD` or to ground, and never to both
- (B) both networks conduct, and the output voltage is set by the ratio of their resistances
- (C) neither network conducts for some inputs, and the output then keeps its old value on the gate capacitance
- (D) the pull-up network conducts whenever the pull-down network conducts, and the output then sits at `V_DD/2`

### Q2 · NAT
`Y = (A·B + A'·C)'` is built as **one** complementary CMOS gate (one pull-down network and its dual pull-up network). The gate needs the complemented input `A'`, which comes from an ordinary CMOS inverter. The total number of transistors, including the inverter, is ______.

### Q3 · MSQ
A symmetric CMOS inverter has `V_DD = 5 V`, `V_Tn = 1 V`, `V_Tp = −1 V` and `k_n = k_p` (square law, no channel-length modulation), so `V_M = 2.5 V`. Which statements are correct?

- (A) For `0 ≤ V_in < 1 V` the nMOS is off and the output is at `V_DD`
- (B) At `V_in = V_M` both transistors are in saturation, and the idealised transfer curve is vertical there
- (C) For `1 V < V_in < V_M` the nMOS is in the triode region and the pMOS is in saturation
- (D) The current drawn from the supply is zero for `V_in ≤ 1 V` and for `V_in ≥ 4 V`, and it is largest at `V_in = V_M`

### Q4 · NAT
A CMOS inverter has `V_DD = 3.3 V`, `V_Tn = 0.6 V` and `V_Tp = −0.9 V`, and the pMOS transconductance parameter is four times the nMOS one (`k_p = 4 k_n`). The switching threshold `V_M` (the input voltage at which `V_out = V_in`) is ______ V.

### Q5 · MSQ
Which of the following changes, made **one at a time** to a CMOS inverter whose `V_DD`, thresholds and strengths are `V_DD = 5 V`, `V_Tn = 1 V`, `V_Tp = −1 V`, `k_n = k_p`, **lower** the switching threshold `V_M`?

- (A) Making the nMOS wider
- (B) Making the pMOS wider
- (C) Making `V_Tp` more negative (increasing `|V_Tp|`)
- (D) Increasing `V_Tn`

---

## Part B: Noise margins and the DC behaviour

### Q6 · MSQ
Which of the following changes leave the DC transfer curve `V_out(V_in)` of a CMOS inverter, and therefore `V_M`, `NM_L` and `NM_H`, **unchanged**?

- (A) Doubling the widths of both transistors
- (B) Doubling the load capacitance `C_L`
- (C) Doubling the width of the pMOS only
- (D) Halving `V_DD`, with the thresholds and strengths unchanged

### Q7 · NAT
A symmetric CMOS inverter has `V_DD = 5 V`, `V_Tn = 1 V`, `V_Tp = −1 V` and `k_n = k_p` (square law). Define `V_IL` as the input voltage at which the slope `dV_out/dV_in` equals −1 (the unity-gain definition), and take `V_OL = 0`. The low noise margin `NM_L = V_IL − V_OL`, in millivolts, is ______.

### Q8 · MSQ
Which statements about a CMOS inverter, in its ideal steady state, are correct?

- (A) `V_OL = 0` and `V_OH = V_DD`, whatever the W/L ratios of the two transistors
- (B) With `V_in = 0` the pMOS is in saturation and the nMOS is off
- (C) In either steady state one transistor is off, so the static power dissipation is (ideally) zero
- (D) The static power dissipation is proportional to the load capacitance `C_L`

### Q9 · NAT
In a CMOS inverter the input is connected to the output, so `V_in = V_out`. Take `V_DD = 5 V`, `V_Tn = 1 V`, `V_Tp = −1 V` and `k_n = 9 k_p`. Both transistors conduct. The steady-state output voltage is ______ V.

---

## Part C: Gates, duality, sizing and delay

### Q10 · MCQ
A static complementary CMOS gate has inputs A, B and C. Its pull-down network has the nMOS transistors of A and B **in series**, and that pair **in parallel** with the nMOS transistor of C. The output of the gate is:

- (A) `F = AB + C`
- (B) `F = (AB + C)'`
- (C) `F = (A + BC)'`
- (D) `F = A'B' + C'`

### Q11 · MSQ
Only the uncomplemented inputs `A`, `B` and `C` are available (no inverters). Which of the following functions can be realised as **one** complementary CMOS stage (one pull-up network, one pull-down network)?

- (A) `F = A·B`
- (B) `F = (A + B·C)'`
- (C) `F = A ⊕ B`
- (D) `F = (A·B·C)'`

### Q12 · MCQ
The pull-down network of a static CMOS gate conducts when `A·(B + C·D) = 1`. The pull-up network (all pMOS) is:

- (A) `A` in parallel with [`B` in series with (`C` in parallel with `D`)]
- (B) `A` in series with [`B` in parallel with (`C` in series with `D`)]
- (C) `A` in parallel with [`B` in parallel with (`C` in series with `D`)]
- (D) `A` in series with [`B` in series with (`C` in parallel with `D`)]

### Q13 · NAT
The reference inverter has an nMOS of W/L = 1 and a pMOS of W/L = 2 (a pMOS of the same size has twice the resistance, so these two have equal resistance). The gate `F = (A + B·C)'` is sized with the usual rule: each transistor's W/L is the reference W/L of its type (nMOS 1, pMOS 2) multiplied by the number of transistors in the **longest series path that contains it**. The sum of the W/L ratios of all the transistors (pull-down and pull-up) is ______.

### Q14 · MCQ
In the circuit shown, `A` and `B` are inputs and `F` is the output. The gates of the two pMOS transistors are driven by `A` and `B`, and so are the gates of the two nMOS transistors.

![The circuit of Q14: two pMOS in series above F, two nMOS in series below F](figures/de04_q14_circuit.png)

The value of `F` for `AB = 00, 01, 10, 11`, respectively, is:

- (A) 1, 0, 0, 0
- (B) 1, 1, 1, 0
- (C) 1, Hi-Z, Hi-Z, 0
- (D) 1, Hi-Z, Hi-Z, 1

### Q15 · NAT
A three-input NAND and a three-input NOR gate drive the same load. Every transistor in both gates has the same W/L, and the pMOS has twice the resistance of the nMOS (`R_p = 2R_n`). Take the delay of a gate as proportional to the larger of its worst-case pull-up resistance and its worst-case pull-down resistance. The ratio (delay of the NOR3) / (delay of the NAND3) is ______.

---

## Part D: Pass transistors, tri-state outputs and power

### Q16 · MSQ
`V_DD = 5 V` and `|V_T| = 1 V` for both devices (ignore the body effect). A single device is used as a switch between a driven input and a capacitor, with its gate held at the level that turns it on. Which statements are correct about the final voltage on the capacitor (which starts at the opposite level)?

- (A) An nMOS passing a 1 charges the capacitor only up to about 4 V
- (B) An nMOS passing a 0 discharges the capacitor fully to 0 V
- (C) A pMOS passing a 0 discharges the capacitor fully to 0 V
- (D) A transmission gate (an nMOS and a pMOS in parallel, with complementary gate signals) passes both 0 V and 5 V without any loss

### Q17 · NAT
An XOR gate is built as a 2:1 multiplexer of two **transmission gates**, with `A` as the select input: the multiplexer passes `B` when `A = 0` and `B'` when `A = 1`. Each transmission gate is one nMOS and one pMOS. One inverter produces `B'` and another produces the complement `A'` that the transmission gates need. Each inverter has 2 transistors. The total number of transistors is ______.

### Q18 · MSQ
Which statements about tri-state (three-state) outputs and a bus with several tri-state drivers are correct?

- (A) A disabled tri-state buffer presents a high impedance: neither its pull-up path nor its pull-down path is on
- (B) If two enabled drivers on the same wire output opposite logic values, there is a direct current path from `V_DD` to ground and the wire voltage is undefined (contention)
- (C) A disabled tri-state buffer drives its output to logic 0, so a bus with no enabled driver reads 0
- (D) If at most one driver is enabled, the bus always has a valid logic level

### Q19 · NAT
A CMOS gate drives a load capacitance `C_L = 100 fF` from `V_DD = 1.8 V`. During one 0 → 1 transition of the output, the energy that is dissipated as heat in the pull-up network (not the energy taken from the supply) is ______ fJ.

### Q20 · NAT
A two-input NAND gate drives `C = 100 fF` from `V_DD = 1 V`. Its inputs are independent random bits, each 0 or 1 with probability 1/2, drawn afresh every clock cycle of frequency `f = 1 GHz`. Use `P = α·C·V_DD²·f`, where `α` is the probability that the output makes a **0 → 1** transition in a given cycle. The average dynamic power is ______ µW.

---

## Score yourself

<details>
<summary><b>Answer key (open after you finish all 20)</b></summary>

| Q | Answer | Q | Answer |
|---|---|---|---|
| 1 | A | 11 | B, D |
| 2 | 10 (range 10 to 10) | 12 | A |
| 3 | A, B, D | 13 | 17 (range 17 to 17) |
| 4 | 1.80 (range 1.79 to 1.81) | 14 | C |
| 5 | A, C | 15 | 2 (range 2 to 2) |
| 6 | A, B | 16 | A, B, D |
| 7 | 2125 (range 2125 to 2125) | 17 | 8 (range 8 to 8) |
| 8 | A, C | 18 | A, B |
| 9 | 1.75 (range 1.74 to 1.76) | 19 | 162 (range 162 to 162) |
| 10 | B | 20 | 18.75 (range 18.74 to 18.76) |

**How to read your score**

| Score | What to do |
|---|---|
| 17–20 | You are ready for D5 (arithmetic circuits and code converters). |
| 13–16 | Re-read the "Review" section for each question you missed, then redo only those questions tomorrow. |
| 12 or less | Re-read §1–§6 of the D4 note, redo the practice problems P1–P6 and the six past-year questions with the solution covered, then retake this set after 24 hours. |

Keep a note of **why** each miss happened: a switch slip (which level an nMOS or a pMOS passes, series versus parallel), a duality slip (the dual network, the inversion of a single stage, the transistor count), a transfer-curve slip (which region, the formula for `V_M`, which noise-margin definition) or a power slip (`½CV²` versus `CV²`, the activity factor). Those are four different fixes.

</details>

## Solutions

<details>
<summary><b>Q1 · The complementary property of a static CMOS gate</b></summary>

**Answer: A.**

The pull-up network is the **dual** of the pull-down network, so for every input combination exactly one of them conducts: the output is tied to `V_DD` or to ground through a closed path, which gives `V_OH = V_DD`, `V_OL = 0` and no static current. I checked by program, on twelve named gates and on all 62 read-once series-parallel networks of 2, 3 and 4 variables, that the two networks are never both on and never both off. (B) describes **ratioed** logic such as pseudo-nMOS, where the pull-up is always on and the low level is set by a resistance ratio. (C) describes a dynamic gate or a tri-state output, where the output floats. (D) describes nothing useful: two conducting networks would burn static current. In a real gate both networks are on together only for a moment during a transition, which is the short-circuit current of §6.

*Review:* §4.
</details>

<details>
<summary><b>Q2 · Counting the transistors of a gate plus an inverter</b></summary>

**Answer: 10.**

The pull-down network is `AB + A'C`: the series pair `A, B` in parallel with the series pair `A', C`, which is **4 nMOS**. The pull-up network is its dual, `(A ∥ B)` in series with `(A' ∥ C)`, which is **4 pMOS**. The stage has 8 transistors, which is the rule "2 transistors per literal" with 4 literals. The inputs of the stage are `A, B, A', C`, so the complement `A'` has to be made by an inverter (1 pMOS + 1 nMOS): **8 + 2 = 10**. The usual wrong answer is 8, from forgetting the inverter.

*Review:* §4.
</details>

<details>
<summary><b>Q3 · The regions of the inverter transfer curve and the supply current</b></summary>

**Answer: A, B, D.**

The curve has five regions. **A** (`0` to `1 V`): nMOS off, pMOS in the triode region with `V_SD = 0`, so `V_out = V_DD`. **B** (`1` to `2.5 V`): **nMOS saturated, pMOS triode**. **C** (`V_in = 2.5 V`): both saturated. **D** (`2.5` to `4 V`): nMOS triode, pMOS saturated. **E** (`4` to `5 V`): pMOS off, `V_out = 0`. So (A) is true. (B) is true: with both devices saturated and no channel-length modulation, the curve drops vertically from `3.5 V` to `1.5 V` at `V_in = 2.5 V` (a real device has a large but finite gain there). (C) is false: it swaps the devices. In region B the output is still high, so the pMOS has a small `V_SD` and is in the triode region, and the nMOS has a large `V_DS` and is saturated. (D) is true: the current is zero while either device is off, and the peak `(k/2)(V_M − V_Tn)² = 1.125 k` occurs at `V_M`, where both devices are saturated.

*Review:* §2.
</details>

<details>
<summary><b>Q4 · The switching threshold with unequal thresholds and strengths</b></summary>

**Answer: 1.80.**

At `V_in = V_out = V_M` both devices are saturated and carry the same current: `(k_n/2)(V_M − V_Tn)² = (k_p/2)(V_DD − V_M − |V_Tp|)²`. Taking square roots gives `V_M = (V_Tn + r(V_DD − |V_Tp|)) / (1 + r)` with `r = √(k_p/k_n) = √4 = 2`. So `V_M = (0.6 + 2 × 2.4) / 3 = 5.4 / 3 =` **1.80 V**. The pMOS is the stronger device, so `V_M` lies above `V_DD/2 = 1.65 V`. The usual wrong answers are 1.65 (assuming a symmetric inverter) and 2.04 (using `r = 4`, which forgets the square root).

*Review:* §2.
</details>

<details>
<summary><b>Q5 · Which changes lower the switching threshold</b></summary>

**Answer: A, C.**

`V_M = (V_Tn + r(V_DD − |V_Tp|)) / (1 + r)` with `r = √(k_p/k_n)`. Its derivative with respect to `r` is `(V_DD − |V_Tp| − V_Tn) / (1 + r)²`, which is positive in any sensible design, so `V_M` rises with `r`. (A) A wider nMOS raises `k_n` and lowers `r`, so `V_M` falls (four times wider: `r = 0.5`, `V_M = 2.0 V` instead of `2.5 V`). (B) A wider pMOS raises `r` and `V_M` (four times wider: `3.0 V`). (C) A larger `|V_Tp|` lowers `V_DD − |V_Tp|` and with it `V_M` (`|V_Tp| = 1.5 V` gives `2.25 V`). (D) A larger `V_Tn` raises `V_M` (`V_Tn = 1.5 V` gives `2.75 V`). The rule of thumb: whatever makes the **nMOS stronger** pulls `V_M` **down**, and whatever makes the pMOS stronger pushes it up.

*Review:* §2.
</details>

<details>
<summary><b>Q6 · Which changes leave the DC curve unchanged</b></summary>

**Answer: A, B.**

(A) Doubling both widths doubles `k_n` and `k_p`, so `r = √(k_p/k_n)` is unchanged and so is the whole curve (the currents double, the output voltage does not). (B) The load capacitance does not appear in the DC equation `I_n = I_p`: it changes only the **speed** (I integrated the output with two different capacitors and both settle to the same voltage). (C) Doubling only the pMOS changes `r` and moves `V_M` up. (D) A different `V_DD` changes `V_M`, the regions and the margins: with `V_DD = 2.5 V` and `V_T = ±1 V` the symmetric inverter has `V_M = 1.25 V` and `NM_L = (3 × 2.5 + 2)/8 = 1.1875 V`, against `2.5 V` and `2.125 V` at `V_DD = 5 V`.

*Review:* §3.
</details>

<details>
<summary><b>Q7 · The low noise margin from the unity-gain point</b></summary>

**Answer: 2125.**

Between `V_IL` and `V_M` the nMOS is saturated and the pMOS is in the triode region. Write `u = V_DD − V_out` and equate the currents (in units of `k`): `(V_in − V_T)²/2 = (V_DD − V_in − V_T)·u − u²/2`. Differentiate with respect to `V_in` and put `dV_out/dV_in = −1`, that is `du/dV_in = +1`: `V_in − V_T = (V_DD − V_in − V_T) − 2u`, so `u = V_DD/2 − V_in`. Substituting this back gives `V_in (V_DD − 2V_T) = (3V_DD + 2V_T)(V_DD − 2V_T)/8`, so **`V_IL = (3V_DD + 2V_T)/8 = 17/8 = 2.125 V`**. (At that input the output is `V_DD/2 + V_IL = 4.625 V`.) With `V_OL = 0`, `NM_L = V_IL − V_OL = 2.125 V =` **2125 mV**. The usual wrong answers are 1000 mV (taking `V_IL = V_Tn`) and 2500 mV (taking `V_IL = V_M`). The same calculation in region D gives `V_IH = (5V_DD − 2V_T)/8 = 2.875 V` and `NM_H = 2.125 V`: for the symmetric inverter the two margins are equal.

*Review:* §3.
</details>

<details>
<summary><b>Q8 · Logic levels and static power of the inverter</b></summary>

**Answer: A, C.**

(A) is true: with `V_in = 0` the nMOS is off, so no current flows, and the pMOS (on, with zero current) must have `V_SD = 0`, so `V_out = V_DD`; the same argument at `V_in = V_DD` gives `V_out = 0`. Neither argument uses the sizes: the inverter is **ratioless**. (B) is false: with `V_out = V_DD` the pMOS has `V_SG = V_DD` and `V_SD = 0`, so it is in the **triode** (linear) region, not in saturation. (This is the mirror image of 2022 Q28(C): with a high input the nMOS is in the linear region.) (C) is true: one device is always off, so there is no path from `V_DD` to ground. (D) is false: the static power is zero for any `C_L`; the load capacitance enters only the **dynamic** power `αC_LV²f`.

*Review:* §2, §6.
</details>

<details>
<summary><b>Q9 · An inverter with its input tied to its output</b></summary>

**Answer: 1.75.**

Each gate is connected to its own drain, so each conducting device has `V_DS = V_GS > V_GS − V_T`: both are **saturated**. Equating the currents, `(k_n/2)(V − V_Tn)² = (k_p/2)(V_DD − V − |V_Tp|)²`, and taking square roots, `√k_n (V − V_Tn) = √k_p (V_DD − V − |V_Tp|)`. With `√k_n = 3√k_p`: `3(V − 1) = 5 − V − 1`, so `4V = 7` and **`V = 1.75 V`**. This is the `V_M` of the inverter (`r = 1/3`). With `k_n = k_p` the answer would be 2.5 V; the stronger nMOS pulls the output below that. 2022 Q18 is the same circuit with `V_DD = 4 V` and `k_n : k_p = 3 : 2`, which gives `V_O = 1.899 V`, below 2 V (the trap there is `k_n = k_p`, which gives exactly 2 V).

*Review:* §2.
</details>

<details>
<summary><b>Q10 · Reading the function from a pull-down network</b></summary>

**Answer: B.**

The pull-down network conducts, and so pulls `F` to 0, when `AB + C = 1`: A and B in series is the AND `AB`, and the parallel branch of C is the OR with `C`. The output is low exactly when the network conducts, so `F = (AB + C)'`. (A) forgets the inversion: a single static stage always inverts. (C) swaps series and parallel. (D) complements each literal instead of the whole expression: the two differ, for example at `A = B = 1`, `C = 0`, where the gate gives 0 and option (D) gives 1.

*Review:* §4.
</details>

<details>
<summary><b>Q11 · Which functions fit in one complementary stage</b></summary>

**Answer: B, D.**

A single stage is **negative unate** in every input: raising an input can only lower the output (an nMOS turns on, a pMOS turns off). With only the true inputs available, a function is possible in one stage exactly when it is negative unate. (A) `AB` is positive unate (a NAND followed by an inverter, 6 transistors). (B) `(A + BC)'` is negative unate (an AOI21, 6 transistors). (C) The XOR is **binate**: it rises with `A` when `B = 0` and falls with `A` when `B = 1`, so it cannot be done in one stage from true inputs. (With `A'` and `B'` available, `(AB + A'B')'` is one 8-transistor stage, but the two inverters make 12.) (D) `(ABC)'` is a NAND3.

*Review:* §4.
</details>

<details>
<summary><b>Q12 · The dual pull-up network</b></summary>

**Answer: A.**

The pull-up network is the dual of the pull-down network: **series becomes parallel and parallel becomes series**, and the pMOS devices conduct on 0. The pull-down network is `A` in series with [`B` in parallel with (`C` in series with `D`)]. Dualising every level gives `A` in **parallel** with [`B` in **series** with (`C` in **parallel** with `D`)], which is option (A). Option (B) copies the topology of the pull-down network: for the input `A = 1`, `B = 0`, `C = 0`, `D = 0` the pull-down network is off, and so is the pull-up network, so the output would float. (C) and (D) dualise only some of the levels: with (C) the two networks are both on for some inputs (for `A = 1`, `B = 0`, `C = D = 1` there is a direct path from `V_DD` to ground), and with (D) both are off for some inputs (the output floats). The program checks that only (A) is on exactly when the pull-down network is off.

*Review:* §4.
</details>

<details>
<summary><b>Q13 · Sizing a gate for equal drive</b></summary>

**Answer: 17.**

Each transistor gets the reference width of its type times the length of the longest series path through it. **Pull-down** network `A ∥ (B series C)`: A is alone on its path (`W/L = 1`), B and C are on a path of two (`W/L = 2` each): total `1 + 2 + 2 = 5`. **Pull-up** network, the dual `A series (B ∥ C)`: the paths are `A–B` and `A–C`, each of length 2, so all three get `2 × 2 = 4`: total `12`. The sum is **5 + 12 = 17**. (B and C are in parallel in the pull-up network, but the worst case has only one of them on, so each must be strong enough to carry its path.) Check: the worst-case pull-down resistance is `R_n` (A alone, or B + C at `R_n/2` each) and the worst-case pull-up resistance is `2R_n/4 + 2R_n/4 = R_n`, both equal to the reference inverter's.

*Review:* §4.
</details>

<details>
<summary><b>Q14 · A circuit whose output can float</b></summary>

**Answer: C.**

Series pMOS devices conduct only when **both** gates are 0, and series nMOS devices only when **both** are 1. At `AB = 00` the two pMOS conduct and the nMOS are off, so `F = 1`. At `AB = 11` the two nMOS conduct and the pMOS are off, so `F = 0`. At `AB = 01` and `10` one pMOS and one nMOS are off, so there is no path to `V_DD` and none to ground: the output **floats (Hi-Z)**. This is not a NAND (whose pMOS are in parallel) and not a NOR; each wrong option is such a gate or a variant (B is the NAND truth table, D has the wrong value at 11). The circuit is the inverting form of a Muller C-element, without its keeper.

*Review:* §4, §5.
</details>

<details>
<summary><b>Q15 · The delay of a NOR3 against a NAND3</b></summary>

**Answer: 2.**

**NAND3:** the pull-down network is three nMOS in series, `3R_n`; the pull-up network is three pMOS in parallel, and the worst case has one on, `R_p = 2R_n`. The slowest transition is `3R_n`. **NOR3:** the pull-down network is three nMOS in parallel, worst case one on, `R_n`; the pull-up network is three pMOS in series, `3 × 2R_n = 6R_n`. The slowest transition is `6R_n`. With the same load the delay ratio is `6/3 =` **2**. The NOR is slower because it puts the weak pMOS devices in series. This is why static CMOS prefers NAND gates, and why the NOR3 needs more area for equal drive (21 units of W/L against 15 for the NAND3).

*Review:* §4, §6.
</details>

<details>
<summary><b>Q16 · The levels passed by nMOS, pMOS and the transmission gate</b></summary>

**Answer: A, B, D.**

An nMOS passes a **strong 0 and a weak 1**: charging towards `V_DD` it stops being a good switch when `V_GS` falls to `V_Tn`, so the output approaches `V_DD − V_Tn = 4 V` (and only asymptotically: the current dies away as the voltage nears 4 V). So (A) is true, and (B) is true: for a 0 the source is at the low side and `V_GS` stays at `V_DD`. A pMOS is the mirror image: a strong 1 and a **weak 0**. Passing a 0 it stops at `|V_Tp| = 1 V`, so (C) is false. The **transmission gate** puts the two in parallel with complementary gate signals: the nMOS finishes the job for the 0 and the pMOS for the 1, so it passes both levels fully, which is (D).

*Review:* §1, §5.
</details>

<details>
<summary><b>Q17 · The transistor count of a transmission-gate XOR</b></summary>

**Answer: 8.**

The multiplexer has two transmission gates, 2 transistors each: **4**. The first passes `B` when `A = 0`, the second passes `B'` when `A = 1`. Each transmission gate needs `A` on one of its gates and `A'` on the other, so an inverter for `A'` is required: **2**. The signal `B'` comes from a second inverter: **2**. The total is **4 + 2 + 2 = 8**. The usual wrong answers are 6 (forgetting the inverter for the select) and 12 (a static CMOS 2:1 multiplexer is 12 transistors, but this circuit is not that one). I simulated the circuit at switch level: the output is the XOR with full logic levels.

*Review:* §5.
</details>

<details>
<summary><b>Q18 · Tri-state outputs and bus contention</b></summary>

**Answer: A, B.**

(A) is the definition of the third state. (B) is contention: one driver pulls the wire up while another pulls it down, a direct path from `V_DD` to ground, and the voltage settles somewhere in between and is not a valid logic level. (C) is false: a disabled driver is **off**, not 0, and an undriven bus **floats** (it holds its last value on the wire capacitance for a short time and picks up noise). (D) is false for the same reason: with **no** driver enabled the wire floats. For three drivers, each with its own enable and data input, I enumerated all 64 cases: **8 float** (nothing enabled), **18 are contention** and **38 are driven cleanly**. By the number of enabled drivers: 0 gives 8 floating cases; 1 gives 24 driven cases; 2 gives 12 fine (the two agree) and 12 contention; 3 gives 2 fine and 6 contention. The design rule is therefore **exactly one** driver enabled at a time.

*Review:* §5.
</details>

<details>
<summary><b>Q19 · The energy dissipated in one charging transition</b></summary>

**Answer: 162.**

The supply delivers the charge `Q = C V_DD` at the constant voltage `V_DD`, so it gives `E_supply = C V_DD² = 100 fF × 1.8² = 324 fJ`. Half of that, `½ C V_DD² = 162 fJ`, ends up stored on the capacitor, and the other **half, 162 fJ, is dissipated in the pull-up network**. This holds whatever the size of the pMOS or its characteristic: I integrated `∫(V_DD − v) i dt` for a square-law pMOS and got `½CV²` every time. The 1 → 0 transition draws nothing from the supply and dissipates the stored `½CV²` in the pull-down network. The usual wrong answer is 324 fJ, the energy taken from the supply.

*Review:* §6.
</details>

<details>
<summary><b>Q20 · Dynamic power with a switching activity factor</b></summary>

**Answer: 18.75.**

The NAND2 output is 0 only when `A = B = 1` (probability 1/4) and 1 with probability 3/4. Consecutive cycles are independent, so `α = P(previous output 0) × P(next output 1) = 1/4 × 3/4 = 3/16`. (Counting the 16 pairs of (previous, next) inputs gives 3 pairs with a 0 → 1 output transition.) Then `P = α C V_DD² f = (3/16) × 100 fF × 1 V² × 1 GHz = (3/16) × 100 µW =` **18.75 µW**. The usual wrong answers are 100 µW (taking `α = 1`, the activity of a clock), 25 µW (`α = 1/4`) and 75 µW (`α = 3/4`).

*Review:* §6.
</details>
