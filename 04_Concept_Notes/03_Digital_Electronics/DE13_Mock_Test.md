# Digital Day 13 — Timed Mock Test: Digital Electronics (25 questions, 35 marks, 60 minutes)

**Companion to:** `DE13_Digital_Revision.md` (§7). Take this test **after** reading the PYQ map and the formula sheet, and **before** you open the answer key.

## Rules

| | |
|---|---|
| **Time** | 60 minutes: about 25 for Section A and 35 for Section B. Start a timer. |
| **Allowed** | a pen, paper and a scientific calculator. No notes, no formula sheet. |
| **Marks** | Section A: Q1–Q15, one mark each. Section B: Q16–Q25, two marks each. Total 35. |
| **Negative marking (as in GATE)** | MCQ: −⅓ for a wrong one-mark answer, −⅔ for a wrong two-mark answer. NAT and MSQ: none. |
| **Skipping** | Leave a question blank rather than guess blindly on an MCQ; for a NAT or an MSQ a guess costs nothing (an MSQ still needs exactly the right set). |

Conventions: `K = 1024`, `M = 1024 K`; `t_pLH` and `t_pHL` are the delays of an output going low to high and high to low; a NAT answer is entered as a number with the requested rounding. The mock follows the topic mix of the eight past papers (see the map in the revision note): counters and converters carry the most marks, then CMOS and timing, and the rest is spread over the other eight topics.

| Topic | Questions | Marks |
|---|---|---|
| Number systems and codes (Day 1) | Q1, Q16 | 3 |
| Boolean algebra and gates (Day 2) | Q2, Q3 | 2 |
| Karnaugh maps (Day 3) | Q4 | 1 |
| Static CMOS logic (Day 4) | Q5, Q17, Q18 | 5 |
| Arithmetic circuits (Day 5) | Q6 | 1 |
| Multiplexers, decoders, encoders (Day 6) | Q7, Q19 | 3 |
| Latches and flip-flops (Day 7) | Q8 | 1 |
| Timing analysis (Day 8) | Q9, Q10, Q20 | 4 |
| Counters and shift registers (Day 9) | Q11, Q21, Q22 | 5 |
| Finite state machines (Day 10) | Q12, Q13 | 2 |
| Data converters (Day 11) | Q14, Q23, Q24 | 5 |
| Memories and computer organization (Day 12) | Q15, Q25 | 3 |

Every answer is re-checked by `tools/verify_de13.py`; the key below is parsed from this file and compared with the 25 answers computed there.

---

## Section A: one mark each (Q1–Q15)

### Q1 · MCQ
The 8-bit pattern `A9` (hexadecimal) is read as a 2's complement number. Its decimal value is

- (A) −41
- (B) 87
- (C) 169
- (D) −87

### Q2 · MCQ
Which expression is equal to `F = (A + B)(A' + C)(B + C)`?

- (A) `AB + A'C`
- (B) `AC + A'B`
- (C) `A'B' + AC`
- (D) `AB' + A'C`

### Q3 · MCQ
Only 2-input NOR gates are available, and the only signals are the inputs `A` and `B` (no complemented inputs and no constants). The fewest NOR gates that give `A · B` is

- (A) 1
- (B) 2
- (C) 3
- (D) 4

### Q4 · MCQ
`F(A, B, C, D)` has the minterms 6, 8, 9, 11 and 14 and the don't-care conditions 3, 7 and 10. Its minimum sum of products is

- (A) `AB' + BCD'`
- (B) `AB'C' + AB'D + BCD'`
- (C) `AB' + BC`
- (D) `B'D + BCD'`

### Q5 · MSQ
Which of the following statements about a static CMOS 3-input NOR gate are true?

- (A) Its pull-down network is three nMOS transistors in parallel.
- (B) Its pull-up network is three pMOS transistors in series.
- (C) With equal transistor sizes (and electrons more mobile than holes), its worst-case rising delay is longer than the worst-case falling delay of a NAND3 with the same sizes and the same load.
- (D) When all three inputs are low, exactly one pMOS transistor conducts.

### Q6 · MCQ
A 4-bit adder-subtractor computes `A - B` as `A + B' + 1`. For `A = 0110` and `B = 1001` it gives

- (A) sum `0011`, carry out 0
- (B) sum `0011`, carry out 1
- (C) sum `1101`, carry out 0
- (D) sum `1101`, carry out 1

### Q7 · MCQ
An 8-to-3 priority encoder gives priority to the **highest-numbered** input. Its inputs are `I7 I6 I5 I4 I3 I2 I1 I0 = 0 1 0 1 0 1 0 0`. The 3-bit output `Y2 Y1 Y0` is

- (A) `100`
- (B) `010`
- (C) `110`
- (D) `101`

### Q8 · MCQ
A negative-edge-triggered JK flip-flop starts with `Q = 1`. At six successive falling clock edges the inputs `(J, K)` are (0, 1), (1, 1), (0, 0), (1, 0), (1, 1) and (0, 1). The values of `Q` after the six edges are

- (A) 0 1 0 1 0 0
- (B) 0 1 1 1 0 0
- (C) 0 0 1 1 0 1
- (D) 1 1 1 1 0 0

### Q9 · NAT
In a synchronous path, the launching flip-flop has `t_cq = 0.6 ns`, the logic between the two flip-flops has a worst-case delay of 3.4 ns, and the capturing flip-flop has `t_su = 0.3 ns`. The clock skew is zero. The maximum clock frequency is ______ MHz (round off to one decimal place).

### Q10 · MCQ
The clock of the capturing flip-flop arrives 0.3 ns **later** than the clock of the launching flip-flop. Compared with zero skew, this

- (A) tightens both the setup and the hold constraint, each by 0.3 ns
- (B) relaxes both the setup and the hold constraint, each by 0.3 ns
- (C) tightens the setup constraint and relaxes the hold constraint, each by 0.3 ns
- (D) relaxes the setup constraint and tightens the hold constraint, each by 0.3 ns

### Q11 · NAT
A 4-bit synchronous binary up counter is in the state 0110. After 53 clock pulses, its content read as a decimal number is ______.

### Q12 · MSQ
Which of the following statements about finite state machines are true?

- (A) The output of a Mealy machine can change when the input changes, without waiting for a clock edge.
- (B) An overlapping detector for the sequence 101 needs 3 states as a Mealy machine and 4 states as a Moore machine.
- (C) No two states of a Moore machine can have the same output.
- (D) For the same behaviour, a Mealy machine never needs fewer states than a Moore machine.

### Q13 · NAT
A Mealy machine detects the **overlapping** sequence 11 on a serial input: its output is 1 at the clock pulse on which the second 1 of a pair arrives. The input stream is `0 1 1 0 1 1 1 0 1 1 1 1` (first bit on the left). The output is 1 at ______ clock pulses.

### Q14 · NAT
An 8-bit DAC gives `V_out = V_ref × (input code) / 256`, with `V_ref = 5.12 V`. For the input code `10110100` the output is ______ V (round off to two decimal places).

### Q15 · MCQ
A memory has 20 address lines and stores 16 bits at each address. Its capacity is

- (A) 1 MB
- (B) 2 MB
- (C) 16 MB
- (D) 20 MB

---

## Section B: two marks each (Q16–Q25)

### Q16 · NAT
The 10-bit binary number `11 1010 0111` (`3A7` in hexadecimal) is converted to its Gray code. The number of 1s in the Gray code is ______.

### Q17 · NAT
A CMOS inverter has `V_DD = 1.2 V`, `V_Tn = 0.3 V` and `V_Tp = -0.3 V`, and the transconductance of the pMOS is nine times that of the nMOS (`k_p = 9 k_n`). The switching threshold `V_M` (the input voltage at which both transistors are saturated and carry the same current) is ______ V (round off to two decimal places).

### Q18 · MCQ
In a static CMOS gate, the pull-up network is the pMOS transistors of `A` and `B` in **series**, and that branch in **parallel** with the pMOS transistor of `C`. The pull-down network is the dual. The output function is

- (A) `(AB + C)'`
- (B) `(A + B + C)'`
- (C) `A'B' + C`
- (D) `(C(A + B))'`

### Q19 · MCQ
A 4:1 multiplexer has `S1 = A`, `S0 = B` and the data inputs `I0 = C`, `I1 = C'`, `I2 = 1`, `I3 = D`. For how many of the 16 combinations of `A, B, C, D` is the output 1?

- (A) 8
- (B) 9
- (C) 10
- (D) 11

### Q20 · NAT
A five-stage pipeline has stage delays of 1.2, 1.8, 2.2, 1.5 and 1.3 ns. Every stage register adds 0.4 ns (clock-to-output plus set-up), and the clock period is set by the slowest stage. The time needed to process 1000 successive inputs, from the first input entering to the last result leaving, is ______ ns (round off to one decimal place).

### Q21 · NAT
A 5-stage Johnson (twisted-ring) counter `Q4 Q3 Q2 Q1 Q0` starts at `00000`. At every clock pulse it shifts left, `Q4 ← Q3`, `Q3 ← Q2`, `Q2 ← Q1`, `Q1 ← Q0`, and `Q0` receives the complement of the old `Q4`. After 37 clock pulses the register, read as a binary number, has the decimal value ______.

### Q22 · MCQ
Two positive-edge-triggered D flip-flops `A` and `B` have `D_A = A ⊕ B` and `D_B = A'`. Both start at 0. The values of `B` after each of the first six clock pulses are

- (A) 0 1 1 0 1 1
- (B) 1 0 1 1 0 1
- (C) 1 1 1 0 0 0
- (D) 1 1 0 1 1 0

### Q23 · MCQ
A 12-bit successive-approximation ADC needs one clock period for each bit, and two more clock periods for the sampling and for the end of the conversion. The clock is 2.8 MHz. The highest sampling rate is

- (A) 233 kS/s
- (B) 200 kS/s
- (C) 175 kS/s
- (D) 2.8 MS/s

### Q24 · MSQ
Which of the following statements about ADCs are true?

- (A) An n-bit flash ADC needs `2^n` comparators.
- (B) An n-bit successive-approximation ADC always takes n clock cycles for the conversion itself, whatever the input.
- (C) The result of a dual-slope ADC depends on the values of the integrator's `R` and `C`.
- (D) The conversion time of a counter (ramp) ADC depends on the input voltage.

### Q25 · MCQ
A 512 KB block of memory starts at the address `0A4000H`. The last address of the block is

- (A) `123FFFH`
- (B) `124000H`
- (C) `0E3FFFH`
- (D) `1A3FFFH`

---

## Score yourself

<details>
<summary><b>Answer key (open only after you stop the timer)</b></summary>

| Q | Answer | Q | Answer |
|---|---|---|---|
| 1 | D | 13 | 6 (range 6 to 6) |
| 2 | B | 14 | 3.6 (range 3.59 to 3.61) |
| 3 | C | 15 | B |
| 4 | A | 16 | 5 (range 5 to 5) |
| 5 | A, B, C | 17 | 0.75 (range 0.74 to 0.76) |
| 6 | C | 18 | D |
| 7 | C | 19 | C |
| 8 | B | 20 | 2610.4 (range 2610 to 2611) |
| 9 | 232.6 (range 232 to 233) | 21 | 28 (range 28 to 28) |
| 10 | D | 22 | D |
| 11 | 11 (range 11 to 11) | 23 | B |
| 12 | A, B | 24 | B, D |
| 25 | A |

**Marks:** Section A: 1 per correct answer (−⅓ per wrong MCQ). Section B: 2 per correct answer (−⅔ per wrong MCQ). Maximum 35.

| Score | What it means | What to do |
|---|---|---|
| 28 – 35 | Strong. You are exam-ready on Digital Electronics. | Keep the formula sheet fresh; redo the past-year questions of the three heaviest days in a month. |
| 21 – 27 | Good, with gaps. | List every miss in the error log; redo those days' practice problems and conceptual questions. |
| 14 – 20 | Needs one more pass. | Re-read the day notes for the topics you missed, then retake Section B after two days. |
| below 14 | Concepts not yet secure. | Redo each day's worked examples with the solutions covered, then retake the full test. |

**Error log (fill in for every lost mark):** question number · topic · cause (concept gap, formula forgotten, unit or bit-count slip, rounding, arithmetic, misread, ran out of time). Count each cause: two or more of the same cause is your next study target.

</details>

## Solutions

<details>
<summary><b>Q1 · A byte read in 2's complement</b></summary>

**Answer: D.**

`A9 = 1010 1001`. The leading 1 makes the number negative: `169 - 256 = -87` (or invert and add one: `0101 0110 + 1 = 0101 0111 = 87`, so the value is `-87`). The wrong options: (A) −41 reads the pattern as sign-magnitude (`-0101001`), (B) 87 forgets the sign, and (C) 169 reads it as unsigned.

*Review:* Day 1 §2.
</details>

<details>
<summary><b>Q2 · A product of sums</b></summary>

**Answer: B.**

`(A + B)(A' + C) = AC + A'B + BC` (since `AA' = 0`), and `BC` is the consensus of `AC` and `A'B`, so it is redundant: `F = AC + A'B`, a 2:1 multiplexer with select `A`. The factor `B + C` changes nothing. I checked all eight input combinations, and only option (B) matches.

*Review:* Day 2 §3.
</details>

<details>
<summary><b>Q3 · An AND gate from NOR gates</b></summary>

**Answer: C.**

`A · B = (A' + B')'`. The complements need two NOR gates used as inverters, `A' = NOR(A, A)` and `B' = NOR(B, B)`, and a third gate gives `NOR(A', B')`: **three** gates. The search over all NOR circuits confirms that two gates cannot make an AND. (It takes two gates for an OR: a NOR and an inverter.)

*Review:* Day 2 §5.
</details>

<details>
<summary><b>Q4 · A map with don't-cares</b></summary>

**Answer: A.**

On the map the cells 8, 9, 10 and 11 (`AB'`) form one group, and the cell 10 is a don't-care that the group uses. The cells 6 and 14 form `BCD'`. Together they cover all five minterms, with 5 literals. Option (B) is the correct cover found when the don't-cares are taken as 0: it is valid but has 9 literals and is not minimal. Option (C) contains the cell 15, which is a zero of `F`; option (D) contains the cell 1, which is also a zero. I tested each option on all 16 cells.

*Review:* Day 3 §4.
</details>

<details>
<summary><b>Q5 · A CMOS NOR3</b></summary>

**Answer: A, B, C.**

The NOR3 conducts to ground when **any** input is high (three nMOS in parallel) and to the supply when **all** inputs are low (three pMOS in series): **(A) and (B) are true**. The worst-case rise goes through the series chain of three pMOS, which is `3 R_p`; the worst-case fall of a NAND3 goes through three series nMOS, `3 R_n`, and with equal sizes `R_p > R_n` because holes are less mobile: **(C) is true**. With all inputs low, all three pMOS conduct, in series, not just one: **(D) is false**.

*Review:* Day 4 §4.1 and §4.6.
</details>

<details>
<summary><b>Q6 · An adder-subtractor</b></summary>

**Answer: C.**

`0110 - 1001 = 0110 + 0110 + 1 = 1101` (the complement of `1001` is `0110`), and the sum is below 16, so the carry out is 0. In 2's complement `1101 = -3 = 6 - 9`; the carry out of 0 means "a borrow occurred", because `A < B` as unsigned numbers. Options (A) and (B) give `3 = 9 - 6`, the subtraction in the other order.

*Review:* Day 5 §2.2.
</details>

<details>
<summary><b>Q7 · A priority encoder</b></summary>

**Answer: C.**

The active inputs are `I6`, `I4` and `I2`. The highest-numbered one is `I6`, so the output is `110`. Option (B) `010` is the code of `I2` (the lowest active input, for an encoder with the opposite priority), (A) `100` is `I4`, and (D) `101` is the code of `I5`, which is not active.

*Review:* Day 6 §9.
</details>

<details>
<summary><b>Q8 · A JK flip-flop on six edges</b></summary>

**Answer: B.**

With `Q+ = J Q' + K' Q`: (0, 1) resets, so `Q = 0`; (1, 1) toggles, so `Q = 1`; (0, 0) holds, so `Q = 1`; (1, 0) sets, so `Q = 1`; (1, 1) toggles, so `Q = 0`; (0, 1) resets, so `Q = 0`. The sequence is 0 1 1 1 0 0.

*Review:* Day 7 §7.1.
</details>

<details>
<summary><b>Q9 · The maximum clock frequency</b></summary>

**Answer: 232.6.**

`T_min = t_cq + t_logic + t_su = 0.6 + 3.4 + 0.3 = 4.3 ns`, so `f_max = 1 / 4.3 ns = 232.6 MHz`.

*Review:* Day 8 §8.
</details>

<details>
<summary><b>Q10 · A late capture clock</b></summary>

**Answer: D.**

If the capture clock is late by `δ`, the data have `δ` more time to arrive: the setup condition `T ≥ t_cq + t_logic + t_su - δ` is **relaxed** by 0.3 ns. The data launched at the same edge also reach the capturing flip-flop that much closer to the edge that it is still holding: the hold condition `t_cq,min + t_logic,min ≥ t_h + δ` is **tightened** by 0.3 ns. I computed both slacks with and without the skew: +0.3 ns and −0.3 ns.

*Review:* Day 8 §9.2.
</details>

<details>
<summary><b>Q11 · A synchronous counter after many pulses</b></summary>

**Answer: 11.**

A 4-bit counter repeats every 16 pulses, so the content after 53 pulses is `(6 + 53) mod 16 = 59 - 48 =` **11** (`1011`).

*Review:* Day 9 §1 and §5.
</details>

<details>
<summary><b>Q12 · Mealy and Moore machines</b></summary>

**Answer: A, B.**

**(A) is true**: a Mealy output is a function of the state **and** the input, so it follows a change of the input at once. **(B) is true**: the Mealy detector needs the states "no progress", "seen 1" and "seen 10" (the output is 1 on the arrow that completes 101); the equivalent Moore machine needs a fourth state, "seen 101", that carries the output. I checked the three-state machine on every input string of up to 12 bits, and built the Moore machine by the pair construction and reduced it: 4 states. **(C) is false**: three of those four Moore states have the output 0, and a Moore machine may repeat an output as often as it likes. **(D) is false**: here the Mealy machine is **smaller** (3 against 4), and it never needs more states than the Moore machine of the same behaviour.

*Review:* Day 10 §2 and §5.
</details>

<details>
<summary><b>Q13 · Counting the detections of an overlapping 11</b></summary>

**Answer: 6.**

The output is 1 when the present bit is 1 and the previous bit was 1 (the overlap lets one 1 serve two pairs). In `0 1 1 0 1 1 1 0 1 1 1 1` that happens at the 3rd, 6th, 7th, 10th, 11th and 12th pulses: **6**. A non-overlapping detector would restart after every detection and would give only 4 here (pulses 3, 6, 10 and 12: the 7th bit, which follows a detection, is followed by a 0 and finds no partner); I ran the machine and also counted the pairs directly.

*Review:* Day 10 §5.
</details>

<details>
<summary><b>Q14 · An 8-bit DAC</b></summary>

**Answer: 3.6.**

`10110100 = 128 + 32 + 16 + 4 = 180`. One step is `5.12 V / 256 = 20 mV`, so `V_out = 180 × 20 mV =` **3.60 V**.

*Review:* Day 11 §4.
</details>

<details>
<summary><b>Q15 · The capacity of a memory</b></summary>

**Answer: B.**

`2^20` addresses × 16 bits = `2^20 × 2` bytes = **2 MB**. The wrong options: (A) 1 MB counts bytes per address as 1, (C) 16 MB counts the 16 bits as 16 bytes, (D) 20 MB uses the number of address lines as the size.

*Review:* Day 12 §1.
</details>

<details>
<summary><b>Q16 · The Gray code of a 10-bit number</b></summary>

**Answer: 5.**

`3A7 = 11 1010 0111`, that is the bits `b9 … b0 = 1 1 1 0 1 0 0 1 1 1`. The Gray code is `g9 = b9` and `g_i = b_(i+1) ⊕ b_i`: `1, 0, 0, 1, 1, 1, 0, 1, 0, 0`, which is `10 0111 0100` (`274H`). It has **five** 1s. (I also undid the conversion by the running XOR and got `3A7` back.)

*Review:* Day 1 §5.2.
</details>

<details>
<summary><b>Q17 · The switching threshold of an inverter</b></summary>

**Answer: 0.75.**

At `V_in = V_out = V_M` both transistors are saturated and carry the same current: `k_n (V_M - V_Tn)² = k_p (V_DD - V_M - abs(V_Tp))²`. With `k_p = 9 k_n` the square root gives `V_M - 0.3 = 3 (1.2 - V_M - 0.3)`, so `4 V_M = 0.3 + 2.7` and `V_M =` **0.75 V**. (The threshold is above `V_DD/2 = 0.6 V` because the pMOS is the stronger device.) I also found the crossing numerically.

*Review:* Day 4 §2.2.
</details>

<details>
<summary><b>Q18 · The function of a CMOS gate from its pull-up network</b></summary>

**Answer: D.**

A pMOS conducts when its gate is **low**. The pull-up network `(A series B) parallel C` conducts when `A'B' + C' = 1`, and then the output is 1: `F = A'B' + C'`. By De Morgan `F = (C(A + B))'`, which is also what the dual pull-down network gives: `C` in series with (`A` in parallel with `B`). I checked all eight inputs: the two networks never conduct together and never both fail. The wrong options: (A) `(AB + C)'` has the networks the wrong way round (series and parallel exchanged), (B) is the NOR3, and (C) has `C` in the true form.

*Review:* Day 4 §4.
</details>

<details>
<summary><b>Q19 · The ones of a multiplexer function</b></summary>

**Answer: C.**

The output is `F = A'B' C + A'B C' + A B' + A B D`. Count the input combinations of `A, B, C, D`: `A'B'C` has 2 (`D` free), `A'BC'` has 2, `AB'` has 4 (`C` and `D` free) and `ABD` has 2 (`C` free): `2 + 2 + 4 + 2 =` **10**. I tried all 16 inputs.

*Review:* Day 6 §3.
</details>

<details>
<summary><b>Q20 · The time taken by a pipeline</b></summary>

**Answer: 2610.4.**

The clock period is the slowest stage plus the register overhead: `2.2 + 0.4 = 2.6 ns`. The first result leaves after 5 periods, and one more result leaves in each of the next 999 periods, so the time is `(5 + 999) × 2.6 ns = 1004 × 2.6 =` **2610.4 ns**. (The ideal `1000 × 5` stages would be wrong: the pipeline overlaps the inputs.)

*Review:* Day 8 §11.
</details>

<details>
<summary><b>Q21 · A Johnson counter after 37 pulses</b></summary>

**Answer: 28.**

A 5-stage Johnson counter has 10 states: `00000, 00001, 00011, 00111, 01111, 11111, 11110, 11100, 11000, 10000`, and then it repeats. After 37 pulses the state is number `37 mod 10 = 7`: `11100 =` **28**. I ran all 37 steps.

*Review:* Day 9 §10.
</details>

<details>
<summary><b>Q22 · Two D flip-flops with feedback</b></summary>

**Answer: D.**

`A+ = A ⊕ B` and `B+ = A'`. From `AB = 00`: `A+ = 0`, `B+ = 1`, so 01 and `B = 1`; from 01: `A+ = 1`, `B+ = 1`, so 11 and `B = 1`; from 11: `A+ = 0`, `B+ = 0`, so 00 and `B = 0`. The cycle `00 → 01 → 11 → 00` has period 3, and `B` after each of the first six pulses is **1 1 0 1 1 0**. The options (A) and (B) are the same pattern shifted in time, and (C) has a period of 6, not 3.

*Review:* Day 10 §4.
</details>

<details>
<summary><b>Q23 · The throughput of a successive-approximation ADC</b></summary>

**Answer: B.**

A conversion takes `12 + 2 = 14` clock periods, so the highest sampling rate is `2.8 MHz / 14 =` **200 kS/s**. The wrong options: (A) 233 kS/s is `2.8 MHz / 12` (no overhead), (C) 175 kS/s is `2.8 MHz / 16`, and (D) 2.8 MS/s is the clock rate itself.

*Review:* Day 11 §8.
</details>

<details>
<summary><b>Q24 · Facts about ADCs</b></summary>

**Answer: B, D.**

**(A) is false**: an `n`-bit flash ADC has `2^n - 1` comparators (63 for `n = 6`), one for each threshold between the `2^n` codes. **(B) is true**: the successive-approximation register makes one decision for each bit, so `n` cycles for every input (I ran it on inputs from 0 to full scale). **(C) is false**: in the dual-slope ADC `R` and `C` appear in both integration phases and cancel: the count is `N1 × V_in / V_ref` (I changed `R` and `C` and got the same count). **(D) is true**: the counter ADC counts up until the ramp reaches the input, so a small input converts quickly and a large one slowly.

*Review:* Day 11 §7–§11.
</details>

<details>
<summary><b>Q25 · The last address of a memory block</b></summary>

**Answer: A.**

`512 KB = 0x80000` bytes. The last address is `start + size - 1 = 0A4000H + 80000H - 1 = 124000H - 1 =` **123FFFH**. The wrong options: (B) 124000H is the address **after** the block (the `- 1` is forgotten), (C) 0E3FFFH is the end of a 256 KB block (0A4000H + 40000H - 1), and (D) 1A3FFFH the end of a 1 MB block.

*Review:* Day 12 §1.
</details>
