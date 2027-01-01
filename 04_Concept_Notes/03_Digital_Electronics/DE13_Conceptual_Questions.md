# Digital Day 13 — 20 Mixed Conceptual Questions (All Twelve Topics)

**Companion to:** `DE13_Digital_Revision.md` (read §1–§6 first) and the twelve day notes named in the last column of the table below
**Time:** 50 minutes, pencil and paper. A calculator is fine (the GATE exam provides one); every number works out by hand. **Draw the circuit, the map, the timing chart or the address map for every question that describes one.**
**Format:** GATE style. The questions come **in a mixed order**, so you must first decide which day's method applies. Each question tests **one idea**, and the wrong options are the mistakes students actually make.

| Type | How it works | Self-score |
|---|---|---|
| **MCQ** | exactly one correct option | 1 mark if right |
| **MSQ** | one or more correct options; **no partial credit** | 1 mark only if your set is exactly right |
| **NAT** | type a number, no options | 1 mark if right |

Unless a question says otherwise: a `K` is 1024; `t_pLH` is the delay of an output going from low to high and `t_pHL` the delay of an output going from high to low; the flip-flops change on the rising edge of the clock; in a 2's complement register of `w` bits the values run from `-2^(w-1)` to `2^(w-1) - 1`; address lines are named `A0` (least significant), `A1`, …; a chip with `c` address lines takes the **low** `c` lines of the CPU; the pipeline is the classic five-stage one.

Every answer is re-checked by `tools/verify_de13.py`: the smallest NOR network for XOR is found by a **search over every circuit**, the functions of one multiplexer by trying **all 64 connections**, the minimum covers by the Quine–McCluskey procedure, the adder tree on **all 32768 inputs**, the rotator on **all 32 shift amounts**, the two-latch wirings by a **time-step simulation**, the flip-flop, register, counter and state machines by running them, the memory map by trying **all 65536 addresses**, the quantiser by **measuring** a simulated sine wave, and the pipeline by an exact fraction and a Monte-Carlo run; the key below is parsed from this file and compared with the 20 answers computed there. Each answer was also derived by hand.

## What is in the set

| # | Type | Concept | Level | Review in the day note |
|---|---|---|---|---|
| 1 | NAT | The width of an accumulator that adds 500 samples | Medium | Day 1 §2.2, §4 |
| 2 | MCQ | The fewest NOR gates for an XOR | Medium | Day 2 §5 |
| 3 | MSQ | Prime implicants and don't-cares | Medium | Day 3 §2, §4 |
| 4 | NAT | The literals of the comparator A > B | Medium | Day 3 §3, Day 5 §8 |
| 5 | NAT | Dynamic power after a change of voltage and frequency | Easy | Day 4 §6.2 |
| 6 | MSQ | The levels delivered by pass transistors | Hard | Day 4 §5.1, §5.2, §7 |
| 7 | NAT | The multiplexers of a 32-bit rotator | Medium | Day 6 §2.1 |
| 8 | MCQ | What one 2:1 multiplexer cannot make | Medium | Day 6 §1.4 |
| 9 | MCQ | Counting the ones of 15 bits with full adders | Hard | Day 5 §1.2, §9 |
| 10 | MSQ | Two latches in series with feedback | Hard | Day 7 §1.3, §11 |
| 11 | MSQ | Two JK flip-flops: sequence, frequency and an unused state | Medium | Day 7 §7.1, Day 10 §4.2 |
| 12 | NAT | The buffers that cure a hold violation | Medium | Day 8 §9 |
| 13 | MCQ | The window of a path with unequal rise and fall delays | Medium | Day 8 §2, §3 |
| 14 | MCQ | The lock-up state of a register with XNOR feedback | Medium | Day 9 §11 |
| 15 | NAT | The RCO frequency of a counter that reloads | Medium | Day 9 §6.3 |
| 16 | MSQ | A serial remainder machine | Hard | Day 10 §3, §7, §9 |
| 17 | NAT | The bit rate of a PCM link | Medium | Day 11 §2, §12.9 |
| 18 | NAT | The conversion time allowed by the droop of a hold capacitor | Medium | Day 11 §6 |
| 19 | MCQ | The speed-up of a pipeline with stalls | Medium | Day 12 §16.3 |
| 20 | MSQ | Two partly decoded chips and their conflict | Hard | Day 12 §4 |

---

## Part A: Numbers, logic, Karnaugh maps and CMOS

### Q1 · NAT
A data logger adds 500 successive samples in one accumulator. Every sample is a 10-bit 2's complement number. The smallest width of the accumulator, in bits, that can hold every possible sum without ever overflowing is ______.

### Q2 · MCQ
Only 2-input NOR gates are available, and the only signals are the inputs `A` and `B`: there are **no constants and no complemented inputs**. The smallest number of NOR gates that realises `A ⊕ B` is

- (A) 3
- (B) 4
- (C) 5
- (D) 6

### Q3 · MSQ
A function `F(A, B, C, D)` has the minterms 3, 5, 7, 8, 9, 11, 13 and 14, and the don't-care conditions 0, 1 and 10. Which of the following statements are true?

- (A) `F` has exactly six prime implicants.
- (B) The prime implicant `B'D` is essential.
- (C) In the minimum sum of products, the don't-care minterms 1 and 10 are used as ones and the don't-care minterm 0 is not.
- (D) If all three don't-cares were treated as 0, the minimum sum of products would still have 9 literals.

### Q4 · NAT
Two 2-bit unsigned numbers `A = A1 A0` and `B = B1 B0` are compared. The output `F` is 1 exactly when `A > B`. The minimum sum-of-products expression of `F` has ______ literals.

### Q5 · NAT
A processor runs at `V_DD = 1.2 V` and 2.0 GHz. To save power, the supply is lowered to 0.9 V and the clock frequency is lowered **in the same proportion as the supply** (`f` proportional to `V_DD`). The switched capacitance and the activity factor do not change, and leakage is ignored. The dynamic power after the change, as a percentage of the old dynamic power, is ______ (round off to one decimal place).

### Q6 · MSQ
Every transistor below has `abs(V_T) = 0.7 V`, the supply is `V_DD = 3.3 V`, the body effect is ignored, and each circuit has settled with its input held at 3.3 V. The output drives only a capacitor. Which circuits deliver the full 3.3 V at the output?

- (A) One nMOS pass transistor: gate at 3.3 V, drain at the input, output at the source.
- (B) One pMOS pass transistor: gate at 0 V, source at the input, output at the drain.
- (C) Two nMOS transistors `T1` and `T2`. `T1` has its gate at 3.3 V, its drain at the input, and its source connected to the **gate** of `T2`. `T2` has its drain at the input, and its source is the output.
- (D) A transmission gate: an nMOS with its gate at 3.3 V in parallel with a pMOS with its gate at 0 V.

---

## Part B: Combinational blocks

### Q7 · NAT
A 32-bit word must be rotated to the right by any number of places from 0 to 31, the amount being given as a 5-bit binary number. The rotator is a chain of stages; each stage either rotates its input by a fixed number of places or passes it unchanged, and every stage uses **only 2:1 multiplexers**. The total number of 2:1 multiplexers is ______.

### Q8 · MCQ
The three pins of a single 2:1 multiplexer (the select `S` and the data inputs `I0` and `I1`) are each connected to one of the four signals `0`, `1`, `A` and `B`. Which of the following functions of `A` and `B` **cannot** be produced by any such connection?

- (A) `A'B`
- (B) `(AB)'`
- (C) `A + B'`
- (D) `AB'`

### Q9 · MCQ
A circuit must count the ones among 15 input bits and give the count as a 4-bit binary number. It may use **full adders only** (no half adders and no other gates). The smallest number of full adders is

- (A) 7
- (B) 11
- (C) 10
- (D) 14

---

## Part C: Latches, counters, state machines and timing

### Q10 · MSQ
Two D latches `L1` and `L2` are cascaded. The input of `L1` is the **complement of the final output** `Q`, `L1` drives `L2`, and `Q` is the output of `L2`. A latch is transparent (it passes its input after its own delay) while its enable is high, and it holds its value while its enable is low. Three wirings of the enables are tried with a clock `CLK`:

- **X:** `L1` is enabled by `CLK`, `L2` by `CLK'`.
- **Y:** both latches are enabled by `CLK`.
- **Z:** `L1` is enabled by `CLK'`, `L2` by `CLK`.

Which of the following statements are true?

- (A) In X, `Q` changes once per clock period, at the falling edge of `CLK`.
- (B) In Y, `Q` keeps changing while `CLK` is high, with a period equal to twice the sum of the two latch delays.
- (C) In Z, `Q` changes once per clock period, at the rising edge of `CLK`.
- (D) In X, if the clock has a 30 % duty cycle, `Q` has a 30 % duty cycle.

### Q11 · MSQ
Two positive-edge-triggered JK flip-flops share one clock of frequency `f`. Their inputs are `J1 = Q2'`, `K1 = 1`, `J2 = Q1` and `K2 = 1`. Both flip-flops are cleared to `Q1 Q2 = 00` at the start. Which of the following statements are true?

- (A) The state sequence is `00 → 10 → 01 → 00 → …`.
- (B) The output `Q1` has the frequency `f/3`.
- (C) The output `Q1` has a 50 % duty cycle.
- (D) The state `11` is a lock-up state: once the circuit has entered it, it stays there.

### Q12 · NAT
A launching flip-flop feeds a capturing flip-flop through a shortest path of only 0.04 ns. The launching flip-flop has a minimum clock-to-output delay of 0.15 ns. The capturing flip-flop has a hold time of 0.20 ns, and its clock arrives 0.22 ns **later** than the launching clock. To repair the hold violation, delay buffers of 0.07 ns each are inserted in the short path only. The smallest number of buffers that removes the violation is ______.

### Q13 · MCQ
Three inverting gates are in series on one path: a NAND2, a NOR2 and an inverter (the other inputs of the NAND2 and the NOR2 are at their non-controlling values, so each gate passes the edge). Their delays, in ns, are

| Gate | `t_pLH` | `t_pHL` |
|---|---|---|
| NAND2 | 0.9 | 1.3 |
| NOR2 | 1.7 | 0.8 |
| inverter | 0.7 | 0.4 |

The input of the path may rise or fall. The width of the window between the contamination delay and the propagation delay of the path, `t_pd - t_cd`, is

- (A) 1.0 ns
- (B) 1.6 ns
- (C) 2.4 ns
- (D) 3.4 ns

### Q14 · MCQ
A 4-bit shift register `Q3 Q2 Q1 Q0` shifts left at every clock pulse: `Q3 ← Q2`, `Q2 ← Q1`, `Q1 ← Q0`, and `Q0` receives the **XNOR** of the old `Q3` and `Q2`. The register is started at 0000. After how many clock pulses does 0000 appear again, and which state, once entered, can never be left?

- (A) 16 pulses; 1111
- (B) 15 pulses; 0000
- (C) 16 pulses; there is no such state
- (D) 15 pulses; 1111

### Q15 · NAT
A 4-bit synchronous binary up counter has an active-high **synchronous** parallel-load input `LD` and an output `RCO` that is high only while the count is 1111. The data inputs are wired to 0101, and `RCO` is connected to `LD`. The clock frequency is 3.3 MHz. The frequency of the signal `RCO` is ______ kHz.

### Q16 · MSQ
A serial machine reads a binary number, **most significant bit first**, one bit per clock. Its state is the remainder `r` of the number read so far, modulo 5 (`r = 0` at the start). The next state is `(2r + x) mod 5` for the input bit `x`, and the Moore output `Z` is 1 when `r = 0`. Which of the following statements are true?

- (A) The machine needs exactly 5 states.
- (B) After the input 101011 (the number 43) the state is `r = 3`.
- (C) The input 11011 (the number 27) gives `Z = 1`.
- (D) The states can be encoded with 3 flip-flops, and 3 of the 8 codes are then unused.

---

## Part D: Converters, memories and computer organization

### Q17 · NAT
An audio signal band-limited to 15 kHz is sampled at a rate **20 % above the Nyquist rate** and then uniformly quantised with the smallest number of bits for which the signal-to-quantisation-noise ratio of a full-scale sine wave is at least 70 dB (use `SQNR = 6.02 n + 1.76` dB). The bit rate of the resulting PCM stream is ______ kbit/s.

### Q18 · NAT
A sample-and-hold circuit keeps the sample on a 1 nF capacitor, from which a total leakage current of 100 pA flows. A 10-bit ADC with a full-scale range of 2.048 V (one step = 2.048 V / 1024) follows it. The droop of the held voltage must stay below **half of one step** during the conversion. The longest allowed conversion time is ______ ms.

### Q19 · MCQ
A single-cycle machine takes 5.0 ns per instruction. A five-stage pipelined version of the same machine has a clock period of 1.2 ns (1.0 ns of logic and 0.2 ns of register overhead). In the program, 25 % of the instructions are loads, and 40 % of the loads are followed at once by an instruction that uses the loaded value, which costs one stall cycle (forwarding is used). 20 % of the instructions are branches, 60 % of the branches are taken, and a taken branch costs two stall cycles. There are no other stalls. The speed-up of the pipelined machine over the single-cycle machine is

- (A) 3.73
- (B) 4.17
- (C) 5.00
- (D) 3.11

### Q20 · MSQ
A CPU has 16 address lines `A15 … A0`. Chip `P` is a `4K × 8` RAM that uses `A11 … A0`, and its chip select is `CS_P = A15' · A14`. Chip `Q` is a `2K × 8` RAM that uses `A10 … A0`, and its chip select is `CS_Q = A15' · A13 · A12`. Which of the following statements are true?

- (A) Chip `P` is selected for 8K different addresses.
- (B) The cell of chip `P` at offset `123H` can be reached at exactly two different addresses.
- (C) At the address `3000H` only chip `Q` is selected.
- (D) The two chips are selected together at every address from `7000H` to `7FFFH`.

---

## Score yourself

<details>
<summary><b>Answer key (open after you finish all 20)</b></summary>

| Q | Answer | Q | Answer |
|---|---|---|---|
| 1 | 19 (range 19 to 19) | 11 | A, B |
| 2 | C | 12 | 4 (range 4 to 4) |
| 3 | A, C | 13 | A |
| 4 | 8 (range 8 to 8) | 14 | D |
| 5 | 42.2 (range 42.1 to 42.3) | 15 | 300 (range 300 to 300) |
| 6 | B, D | 16 | A, B, D |
| 7 | 160 (range 160 to 160) | 17 | 432 (range 432 to 432) |
| 8 | B | 18 | 10 (range 10 to 10) |
| 9 | B | 19 | D |
| 10 | A, B, C | 20 | C, D |

**How to read your score**

| Score | What to do |
|---|---|
| 17–20 | You are ready for the timed mock test, `DE13_Mock_Test.md`. |
| 13–16 | Re-read the "Review" section for each question you missed (the last column of the table at the top), then redo only those questions tomorrow. |
| 12 or less | Re-read the day notes named in the Review column for every miss, redo the practice problems and the past-year questions of those days with the solution covered, then retake this set after 24 hours. |

Keep a note of **why** each miss happened: a width slip (forgetting that a sum grows by one bit per doubling of the number of terms, rounding a `log2` down), a minimisation slip (treating a don't-care as 0, stopping at a non-prime term, missing a shared term), a CMOS slip (the source-follower level `V_G - V_T`, a degraded level on the **gate** of the next device, the cubic law of voltage scaling), a block slip (counting multiplexers per output bit, counting signals instead of adders, forgetting that one multiplexer cannot complement), a latch slip (which phase of the clock is open, what a loop of odd inversions does), a timing slip (rounding the buffers **down**, adding the slower delay of every gate without following the edge, mixing the setup and hold conditions), a counter slip (the modulus of a reload is `2^n` minus the loaded value, the lock-up state of an XNOR register is all ones), a converter slip (rounding the bits down, a full step instead of half a step) or a system slip (the clock period inside the speed-up, the `2^k` copies of an ignored address line, the overlap of two chips). Those are nine different habits, and each has its own cure in the day notes.

</details>

## Solutions

<details>
<summary><b>Q1 · The width of an accumulator that adds 500 samples</b></summary>

**Answer: 19.**

A 10-bit 2's complement sample lies between `-512` and `+511`. In the worst cases all 500 samples are `-512` (the sum is `-256000`) or all are `+511` (the sum is `255500`). A `w`-bit 2's complement register holds `-2^(w-1)` to `2^(w-1) - 1`: 18 bits hold only `-131072` to `131071`, and 19 bits hold `-262144` to `262143`, which covers both limits. So the accumulator needs **19** bits. The rule `n + ⌈log2 N⌉ = 10 + ⌈log2 500⌉ = 10 + 9 = 19` says the same: each doubling of the number of terms costs one more bit. The wrong answers: 18 (rounding `log2 500 = 8.97` down), 10 (keeping the sample width, which is exactly the overflow) and 20 (adding another sign bit to a width that already has one).

*Review:* Day 1 §2.2 and §4.
</details>

<details>
<summary><b>Q2 · The fewest NOR gates for an XOR</b></summary>

**Answer: C.**

XNOR takes **four** NOR gates: `N1 = (A + B)'`, `N2 = (A + N1)' = A'B`, `N3 = (B + N1)' = AB'`, and `N4 = (N2 + N3)' = A ⊙ B`. The XOR is the complement of that, so a fifth gate `N5 = (N4 + N4)'` (a NOR used as an inverter) gives `A ⊕ B`: **five** gates. I searched **every** NOR circuit that starts from `A` and `B` only, with one gate, then two, and so on: no circuit of four gates gives an XOR, and the first that does has five (XNOR first appears at four gates, AND at three, OR at two). It is the mirror image of the NAND result, where XOR takes four gates and XNOR five. The wrong answers: 4 (the NAND count for XOR, or the NOR count for XNOR) and 3 (the NOR count for an AND gate).

*Review:* Day 2 §5.
</details>

<details>
<summary><b>Q3 · Prime implicants and don't-cares</b></summary>

**Answer: A, C.**

On the map, with the don't-cares counted as ones, the prime implicants are `A'D` (cells 1, 3, 5, 7), `C'D` (1, 5, 9, 13), `B'D` (1, 3, 9, 11), `B'C'` (0, 1, 8, 9), `AB'` (8, 9, 10, 11) and `ACD'` (10, 14): six. **(A) is true.** Cell 7 is in `A'D` only, cell 13 in `C'D` only and cell 14 in `ACD'` only, so those three are essential; `B'D` is not. **(B) is false.** The three essential terms cover 3, 5, 7, 9, 13 and 14 and leave 8 and 11, and a single term, `AB'`, covers both. The unique minimum cover is `A'D + C'D + ACD' + AB'` (9 literals). It covers the minterms 1, 3, 5, 7, 8, 9, 10, 11, 13 and 14: the don't-cares 1 and 10 are used as ones, and the don't-care 0 is not (it lies only in `B'C'`, which is not chosen). **(C) is true.** **(D) is false**: with all three don't-cares taken as 0, I found that the minimum sum of products needs five terms and **16** literals (and it has four different minimum covers); don't-cares are worth seven literals here.

*Review:* Day 3 §2 and §4.
</details>

<details>
<summary><b>Q4 · The literals of the comparator A > B</b></summary>

**Answer: 8.**

With the variables in the order `A1 A0 B1 B0`, `F = 1` for the six pairs `(A, B) = (1, 0), (2, 0), (2, 1), (3, 0), (3, 1), (3, 2)`, that is the minterms 4, 8, 9, 12, 13 and 14. The map has three groups: `A1 B1'` (cells 8, 9, 12, 13), `A1 A0 B0'` (cells 12, 14) and `A0 B1' B0'` (cells 4, 12). So `F = A1 B1' + A1 A0 B0' + A0 B1' B0'`, and the literals are `2 + 3 + 3 =` **8**. The naive route, "the high bit wins, or the high bits are equal and the low bit wins", gives `A1 B1' + (A1 ⊙ B1) A0 B0'`, which expands into three terms of 2, 4 and 4 literals, **10** in all; the map finds two terms that absorb the cases of the XNOR. The wrong answers: 10 (the naive expansion) and 6 (counting the six minterms).

*Review:* Day 3 §3; the comparator is in Day 5 §8.
</details>

<details>
<summary><b>Q5 · Dynamic power after a change of voltage and frequency</b></summary>

**Answer: 42.2.**

`P = α C V² f`. Both `V` and `f` fall by the factor `0.9 / 1.2 = 0.75`, so `P_new / P_old = 0.75² × 0.75 = 0.75³ = 27/64 = 0.421875`, that is **42.2 %**. The energy per operation, `α C V²`, falls only by `0.75² = 56.25 %`; it is the **frequency** that makes the power fall faster than the energy (the "cubic law" of voltage scaling). The wrong answers: 56.3 (the `V²` factor only) and 75.0 (the frequency only).

*Review:* Day 4 §6.2.
</details>

<details>
<summary><b>Q6 · The levels delivered by pass transistors</b></summary>

**Answer: B, D.**

An nMOS pass transistor can raise its source only until `V_GS = V_T`: the output stops at `V_G - V_T`. **(A)** gives `3.3 - 0.7 = 2.6 V`, not 3.3 V: false. **(B)** A pMOS passes a high level without loss (its source is the input, and `V_SG = 3.3 V` stays above 0.7 V), so the output reaches 3.3 V: true. **(C)** The source of `T1` stops at 2.6 V, and that node is the **gate** of `T2`. Now `T2` can raise its source only to `2.6 - 0.7 = 1.9 V`: the drops **add** because the second transistor's gate was degraded by the first (the rule of 2019 Q40): false. **(D)** In the transmission gate the nMOS stops at 2.6 V, but the pMOS carries the output to 3.3 V: true. I computed each circuit with a steady-state model in which the output node rises until the transistor's channel turns off.

*Review:* Day 4 §5.1, §5.2 and the 2019 Q40 solution in §7.
</details>

<details>
<summary><b>Q7 · The multiplexers of a 32-bit rotator</b></summary>

**Answer: 160.**

Use **one stage for each bit of the amount**: stage `k` rotates by `2^k` places (1, 2, 4, 8 or 16) when bit `k` of the amount is 1, and passes the word unchanged otherwise. Each stage has 32 output bits, and each bit is chosen by **one 2:1 multiplexer** between "the bit that is already in place" and "the bit that is `2^k` places away". That is `32 × 5 =` **160** multiplexers. I built this rotator and compared it with a direct rotation for all 32 amounts on 44 test words. The wrong answers: 992 (a 32:1 multiplexer for every output bit, which is 31 multiplexers of size 2:1, `32 × 31`) and 1024 (`32 × 32`). The staged structure costs `n log2 n`, the direct one `n²`.

*Review:* Day 6 §2.1 (the count of multiplexers of a tree).
</details>

<details>
<summary><b>Q8 · What one 2:1 multiplexer cannot make</b></summary>

**Answer: B.**

The multiplexer computes `F = S' I0 + S I1`. Then `A'B` comes from `S = A, I0 = B, I1 = 0`; `A + B'` from `S = B, I0 = 1, I1 = A`; and `AB'` from `S = B, I0 = A, I1 = 0`. The NAND, `A' + B'`, would need `S = A, I0 = 1, I1 = B'`, and `B'` is not one of the four signals: one multiplexer cannot complement a data input. I tried all `4³ = 64` connections: **12 of the 16** functions of two variables appear, and the four that never do are NAND, NOR, XOR and XNOR, every one of which needs a complemented input inside the multiplexer (two multiplexers are enough). **(B) is the answer.**

*Review:* Day 6 §1.4.
</details>

<details>
<summary><b>Q9 · Counting the ones of 15 bits with full adders</b></summary>

**Answer: B.**

A full adder takes three signals of the same weight and produces two (a sum of that weight and a carry of twice the weight). It therefore **removes exactly one signal** from the pool. The circuit starts with 15 signals and must end with 4 (the bits of weight 1, 2, 4 and 8), so it needs `15 - 4 =` **11** full adders, and a tree of 11 does it. I built the tree (groups of three signals of equal weight, again and again) and tested all 32768 inputs: it counted the ones correctly with 11 full adders and four output signals (and a 7-bit counter takes 4, a 3-bit counter 1). A full adder that throws a signal away would lose part of the count, so no other total is possible: 14 (one adder for every input but the first) forgets that a full adder absorbs **three** signals at once, and 7 and 10 do not match the bookkeeping at all.

*Review:* Day 5 §1.2 and §9 (the same count gives the full adders of an array multiplier).
</details>

<details>
<summary><b>Q10 · Two latches in series with feedback</b></summary>

**Answer: A, B, C.**

I simulated the three wirings with latch delays of 1 and 2 time steps and a clock of 100 steps with 30 high. **X** (the first latch open while `CLK = 1`, the second while `CLK = 0`) is a master-slave pair: the second latch takes the value that the first held at the **falling** edge, and the loop `Q → inverter → L1 → L2 → Q` closes only through a latch that is shut, so `Q` changes exactly at the falling edges, once per period. **(A) is true.** **Y** has both latches open together while `CLK = 1`: `Q` is the complement of itself after `d1 + d2` steps, so it keeps inverting every `d1 + d2` steps (I measured 3) and the period is `2 (d1 + d2)`; this is the odd-ring oscillator of Day 7 §1.3. **(B) is true.** **Z** is X with the phases swapped, so `Q` changes at the rising edges. **(C) is true.** **(D) is false**: in X `Q` toggles once per period, so it is high for one whole period and low for the next, a 50 % duty cycle whatever the duty cycle of the clock (I measured 0.50).

*Review:* Day 7 §1.3, §6 and §11.1.
</details>

<details>
<summary><b>Q11 · Two JK flip-flops: sequence, frequency and an unused state</b></summary>

**Answer: A, B.**

The characteristic equation is `Q+ = J Q' + K' Q`. With `K = 1` it becomes `Q+ = J Q'`. So `Q1+ = Q2' Q1'` and `Q2+ = Q1 Q2'`. From 00: `Q1+ = 1`, `Q2+ = 0`, so 10; from 10: `Q1+ = 0`, `Q2+ = 1`, so 01; from 01: `Q1+ = 0`, `Q2+ = 0`, so 00. The cycle is `00 → 10 → 01 → 00`: **(A) is true**. `Q1` is 1 in one state of three, so it has **one pulse every three clock periods**: the frequency is `f/3` and **(B) is true**, but the duty cycle is `1/3` (33 %), so **(C) is false**. The unused state 11 gives `Q1+ = 0`, `Q2+ = 0`: it goes to 00 at the first clock and joins the cycle, so the counter is self-correcting and **(D) is false**. I ran all four states.

*Review:* Day 7 §7.1 (the characteristic equation) and Day 10 §4.2 (an analysis with an unused state).
</details>

<details>
<summary><b>Q12 · The buffers that cure a hold violation</b></summary>

**Answer: 4.**

The hold condition is `t_cq,min + t_logic,min ≥ t_h + skew`, where the skew is the amount by which the capture clock is **late**. The slack is `0.15 + 0.04 - (0.20 + 0.22) = -0.23 ns`. Each buffer adds 0.07 ns to the short path: three buffers leave `-0.23 + 0.21 = -0.02 ns` (still failing) and four give `+0.05 ns`. So **4**: the quotient `0.23 / 0.07 = 3.29` must be rounded **up**. The clock period does not appear in the hold condition, so slowing the clock would not help. The wrong answer is 3 (rounding down).

*Review:* Day 8 §9.
</details>

<details>
<summary><b>Q13 · The window of a path with unequal rise and fall delays</b></summary>

**Answer: A.**

The edge alternates along the path because every gate inverts. **Input rising:** the NAND2 output falls (`t_pHL = 1.3`), the NOR2 output rises (`t_pLH = 1.7`), the inverter output falls (`t_pHL = 0.4`): `1.3 + 1.7 + 0.4 = 3.4 ns`. **Input falling:** `0.9 + 0.8 + 0.7 = 2.4 ns`. The propagation delay of the path is the slower edge, `t_pd = 3.4 ns`; the contamination delay is the faster edge, `t_cd = 2.4 ns`; the window is `3.4 - 2.4 =` **1.0 ns**. Option (B), 1.6 ns, comes from adding the slower delay of every gate (`1.3 + 1.7 + 0.7 = 3.7`) and the faster delay of every gate (`0.9 + 0.8 + 0.4 = 2.1`); that is wrong because the edge at each gate is **fixed** by the edge at the input of the path, so the slow delays cannot all be picked at once. Options (C) and (D) are `t_cd` and `t_pd` themselves.

*Review:* Day 8 §2 and §3.1.
</details>

<details>
<summary><b>Q14 · The lock-up state of a register with XNOR feedback</b></summary>

**Answer: D.**

I ran the register. Starting from 0000 it visits 15 different states and returns to 0000 after **15** clock pulses (the maximal length `2^4 - 1`: the taps on `Q3` and `Q2` are a primitive pair). The only state that maps to itself is **1111**: there `Q3 = Q2 = 1`, the XNOR is 1, and a 1 is shifted in. With XOR feedback the roles are swapped and 0000 is the lock-up state; XNOR makes all ones the state to avoid. The wrong options: (A) and (C) say 16 (a register fed by a single XOR or XNOR gate always has one lock-up state, so the period cannot exceed 15), and (B) is the XOR answer.

*Review:* Day 9 §11.
</details>

<details>
<summary><b>Q15 · The RCO frequency of a counter that reloads</b></summary>

**Answer: 300.**

The counter runs 5, 6, 7, …, 15. In state 15 the output `RCO` is high, so `LD = 1`, and the **next** clock edge loads 0101 instead of counting to 0. The cycle is therefore 11 states long (`16 - 5 = 11`; I ran it), and `RCO` is high in one state of the 11: its frequency is `3.3 MHz / 11 =` **300 kHz**. The wrong answers: 206.25 kHz (`3.3 MHz / 16`, ignoring the load) and 330 kHz (dividing by 10, the number of steps from 5 to 15, instead of the 11 states).

*Review:* Day 9 §6.3.
</details>

<details>
<summary><b>Q16 · A serial remainder machine</b></summary>

**Answer: A, B, D.**

Reading a bit `x` turns the number `N` into `2N + x`, so the remainder goes from `r` to `(2r + x) mod 5`. The five remainders are pairwise distinguishable (the output separates 0 from the rest, and one more bit separates the others: I ran the partition refinement), so 5 states are needed and enough. **(A) is true.** `43 = 8 × 5 + 3`, so after 101011 the state is `r = 3`: **(B) is true**. `27 = 5 × 5 + 2`, so after 11011 the state is `r = 2` and `Z = 0`: **(C) is false**. `⌈log2 5⌉ = 3` flip-flops encode the five states, and `2^3 - 5 = 3` codes are unused: **(D) is true**.

*Review:* Day 10 §3 (states and flip-flops), §7 (state reduction) and §9 (unused states).
</details>

<details>
<summary><b>Q17 · The bit rate of a PCM link</b></summary>

**Answer: 432.**

The sampling rate is `1.2 × 2 × 15 kHz = 36 kHz`. The condition `6.02 n + 1.76 ≥ 70` gives `n ≥ 11.34`, so **12 bits**. The bit rate is `36 kHz × 12 =` **432 kbit/s**. As a check I quantised a simulated full-scale sine wave: the measured SQNR was 67.95 dB with 11 bits (short of 70 dB) and 73.95 dB with 12 bits. The wrong answers: 396 (11 bits, rounding `n` down) and 360 (`30 kHz × 12`, forgetting the 20 % above the Nyquist rate).

*Review:* Day 11 §2 and §12.9.
</details>

<details>
<summary><b>Q18 · The conversion time allowed by the droop of a hold capacitor</b></summary>

**Answer: 10.**

The leakage discharges the capacitor at `I / C = 100 pA / 1 nF = 0.1 V/s`, which is `0.1 mV` per millisecond. One step of the converter is `2.048 V / 1024 = 2 mV`, and half of it is `1 mV`. The droop reaches 1 mV after `1 mV / (0.1 mV/ms) =` **10 ms**. The wrong answers: 20 ms (a full step, 2 mV, instead of half a step) and 0.01 ms (a slip of 1000 in the units of the leakage).

*Review:* Day 11 §6.
</details>

<details>
<summary><b>Q19 · The speed-up of a pipeline with stalls</b></summary>

**Answer: D.**

The average number of cycles per instruction is `CPI = 1 + 0.25 × 0.4 × 1 + 0.2 × 0.6 × 2 = 1 + 0.10 + 0.24 = 1.34`. One instruction then takes `1.34 × 1.2 ns = 1.608 ns`, and the speed-up over the single-cycle machine is `5.0 / 1.608 =` **3.11**. I also ran 10^6 random instructions with these fractions and measured a CPI of 1.339. The wrong options: (A) 3.73 is `5.0 / 1.34`, which takes the clock as 1.0 ns and forgets the 0.2 ns of register overhead; (B) 4.17 is `5.0 / 1.2`, which forgets the stalls; (C) 5.00 is the ideal speed-up of five stages, which has neither.

*Review:* Day 12 §16.3.
</details>

<details>
<summary><b>Q20 · Two partly decoded chips and their conflict</b></summary>

**Answer: C, D.**

I tried all 65536 addresses. Chip `P` is selected when `A15 = 0` and `A14 = 1`, with `A13` and `A12` ignored: that is `4000H` to `7FFFH`, **16K** addresses, four copies of the 4K chip at `4000H`, `5000H`, `6000H` and `7000H`. **(A) is false** (16K, not 8K) and **(B) is false** (the cell at offset `123H` is reached at `4123H`, `5123H`, `6123H` and `7123H`: four addresses). Chip `Q` is selected when `A15 = 0` and `A13 = A12 = 1`, with `A14` and `A11` free: 8K addresses in four copies. At `3000H` the lines are `A15 = 0, A14 = 0, A13 = 1, A12 = 1`, so `Q` is selected and `P` is not: **(C) is true**. In `7000H` to `7FFFH` we have `A15 = 0, A14 = 1, A13 = 1, A12 = 1`, so **both** chips are selected at every one of the 4096 addresses and two drivers fight for the data bus: **(D) is true**.

*Review:* Day 12 §4.
</details>
