# Digital Day 6 — 20 Conceptual Questions (Multiplexers, Decoders and Encoders)

**Companion to:** `DE06_Multiplexers_Decoders_and_Encoders.md` (read §1–§11 first)
**Time:** 40 minutes, pencil and paper. No calculator is needed: every number works out by hand. **Draw the circuit for every question that describes one.**
**Format:** GATE style. Each question tests **one idea**, and the wrong options are the mistakes students actually make.

| Type | How it works | Self-score |
|---|---|---|
| **MCQ** | exactly one correct option | 1 mark if right |
| **MSQ** | one or more correct options; **no partial credit** | 1 mark only if your set is exactly right |
| **NAT** | type a number, no options | 1 mark if right |

Unless a question says otherwise, **select lines are binary-weighted with the first-named line (`S1`, `S2`, …) the MSB**, an `n`-input decoder has `2ⁿ` outputs, and logic is realised in its usual two-level (AND-OR) form. A bar or an overbar on an output (`Ȳ`) means **active low**. Where a question uses a 74138-type decoder or a 74148-type encoder, the question describes its pins.

Every answer is re-checked by `tools/verify_de06.py`: the multiplexers, decoders, encoders and priority encoders as gate-level netlists or small functional models tested on all inputs, the residue-method counts by trying every assignment, the 74138 and 74148 from their data-sheet function tables, the hazard by an event-driven simulation, and the counting questions by enumeration. The key below is parsed from this file and compared with those recomputed answers. Each answer was also derived by hand.

## What is in the set

| # | Type | Concept | Level | Review in the D6 note |
|---|---|---|---|---|
| 1 | MSQ | Select lines, the demultiplexer as a decoder, a multiplexer followed by a demultiplexer | Easy | §1.3, §7 |
| 2 | NAT | A 64:1 multiplexer from 4:1 multiplexers | Easy | §2.1 |
| 3 | NAT | A multiplexer tree with its select groups interchanged | Hard | §2.2 |
| 4 | MCQ | Data inputs that make a 4:1 multiplexer a three-variable XOR | Medium | §3.2, §3.4 |
| 5 | NAT | Functions of three variables with no inverter | Hard | §3.3 |
| 6 | MSQ | The static-1 hazard of the AND-OR multiplexer | Hard | §12 |
| 7 | NAT | A 5:32 decoder from smaller decoders | Easy | §4.3 |
| 8 | MSQ | Minterms, maxterms and the complement trick | Medium | §4.1, §4.2, §5.2 |
| 9 | MCQ | The OR of active-low decoder outputs | Medium | §5.3 |
| 10 | NAT | When a 74138-type decoder leaves all outputs high | Medium | §4.4 |
| 11 | NAT | The inverters needed for a 32-line decoder | Medium | §6 |
| 12 | NAT | The OR-gate encoder with two active lines | Easy | §8 |
| 13 | NAT | How many two-line patterns give a third code | Hard | §8 |
| 14 | MCQ | The code bit `B` of a priority encoder | Medium | §9 |
| 15 | NAT | A 256-input priority encoder from 4-input encoders | Medium | §10.1 |
| 16 | MSQ | The enable and group outputs of a 74148-type encoder | Medium | §10.2 |
| 17 | NAT | The size of a multiplier ROM | Easy | §11.1 |
| 18 | NAT | The product terms of the equality comparator | Medium | §11.4 |
| 19 | MSQ | ROM, PLA and PAL | Easy | §11 |
| 20 | MCQ | A variant of 2026 Q48 with the select lines interchanged | Medium | §13, §3.2 |

---

## Part A: Multiplexers and demultiplexers

### Q1 · MSQ
Which statements about multiplexers and demultiplexers are correct?

- (A) A 16:1 multiplexer has 4 select lines
- (B) A 1:8 demultiplexer has 8 select lines
- (C) A 1:4 demultiplexer whose data input is tied to 1 behaves as a 2:4 decoder
- (D) A 4:1 multiplexer followed by a 1:4 demultiplexer, both driven by the same select code, always reproduces all four of its inputs at the four outputs

### Q2 · NAT
A 64:1 multiplexer is built as a tree using **only 4:1 multiplexers**. The number of 4:1 multiplexers needed is ______.

### Q3 · NAT
A 16:1 multiplexer is built from five 4:1 multiplexers: four first-level multiplexers, the `j`-th of which has the data inputs `D_{4j}` to `D_{4j+3}`, and a last multiplexer that selects among their four outputs. The **correct** wiring sends `S1 S0` to the four first-level multiplexers and `S3 S2` to the last one, so that the output is `D_k`, where `k` is the binary number `S3 S2 S1 S0`. By mistake the two select pairs are **interchanged** (`S3 S2` to the first level, `S1 S0` to the last one). For how many of the 16 select codes does the output still equal `D_k` **for every possible** data input? ______

### Q4 · MCQ
A 4:1 multiplexer has select inputs `S1 = A` (MSB) and `S0 = B`. Which assignment of the data inputs `(I0, I1, I2, I3)` makes the output equal to `A ⊕ B ⊕ C`?

- (A) `(C, C', C', C)`
- (B) `(C', C, C, C')`
- (C) `(C, C, C', C')`
- (D) `(0, C, C, 1)`

### Q5 · NAT
A 4:1 multiplexer has select inputs `S1 = A` and `S0 = B`. Each of its four data inputs may be connected only to the constant 0, the constant 1 or the signal `C`; **no inverter is available**. Of the 256 Boolean functions of `A, B, C`, the number that can be realised in this way is ______.

### Q6 · MSQ
A 2:1 multiplexer is built as an AND-OR circuit, `Y = S'·D0 + S·D1`, from one inverter, two AND gates and one OR gate. Every gate, including the inverter, has the same **non-zero** delay, and only one input changes at a time. Which statements are correct?

- (A) With `D0 = D1 = 1`, the output `Y` can glitch to 0 for a short time when `S` falls from 1 to 0
- (B) Adding the extra AND term `D0·D1` (and an OR gate with three inputs) removes the glitch of (A) and leaves the function unchanged
- (C) With `D0 = D1 = 0`, the output `Y` can glitch to 1 when `S` changes
- (D) With `D0 = 1` and `D1 = 0`, the output `Y` glitches when `S` changes, in addition to its intended change

---

## Part B: Decoders

### Q7 · NAT
A 5:32 decoder is built from decoders with an enable input: one 2:4 decoder decodes the two high-order bits and its four outputs enable several 3:8 decoders, which all receive the three low-order bits. The total number of decoders (2:4 and 3:8 together) is ______.

### Q8 · MSQ
Which statements about a 3:8 decoder with active-high outputs `Y0 … Y7` are correct?

- (A) Output `Y_k` is the minterm `m_k` of the three inputs
- (B) If the outputs were active low, output `Ȳ_k` would be the maxterm `M_k = m_k'`
- (C) Any function of three variables with exactly six minterms can be realised with this decoder and a single two-input NOR gate
- (D) For some input codes, two outputs are 1 at the same time

### Q9 · MCQ
A 3:8 decoder has **active-low** outputs `Ȳ0 … Ȳ7`: output `Ȳ_k` is 0 only when the input code is `k`. The output of a three-input OR gate fed by `Ȳ1`, `Ȳ4` and `Ȳ6` is

- (A) `Σm(1, 4, 6)`
- (B) `Σm(0, 2, 3, 5, 7)`
- (C) the constant 1
- (D) the constant 0

### Q10 · NAT
A 74138-type decoder has select inputs `C B A`, an **active-high** enable `G1`, two **active-low** enables `G2A` and `G2B`, and **active-low** outputs `Y0 … Y7`. It is enabled only when `G1 = 1`, `G2A = 0` and `G2B = 0`; then the output selected by `C B A` is 0 and all the others are 1. Among the 64 combinations of the six input values `(G1, G2A, G2B, C, B, A)`, the number for which **all eight outputs are 1** is ______.

### Q11 · NAT
Four 74138-type decoders (enable pins as in Q10) make a 32-line decoder with address bits `A4 … A0`. The bits `A2 A1 A0` go to the select inputs `C B A` of every chip, and the bits `A4 A3` (and, if you add inverters, their complements) are wired to the enable pins so that each chip is enabled for exactly one value of `A4 A3`. Any enable pin may also be tied to the constant 0 or 1. The smallest number of external inverters needed is ______.

---

## Part C: Encoders and priority encoders

### Q12 · NAT
An 8-input OR-gate encoder has inputs `D0 … D7` and outputs `A = D4 + D5 + D6 + D7`, `B = D2 + D3 + D6 + D7`, `C = D1 + D3 + D5 + D7` (`D0` is not connected). The inputs `D3` and `D5` are active at the same time and all the others are 0. The output `A B C`, read as a decimal number, is ______.

### Q13 · NAT
For the encoder of Q12, consider the 28 input patterns in which **exactly two** of the eight inputs are active (the code of input `i` is the binary number `i`, so `D0` has the code 000). The number of these patterns for which the output is the code of **neither** of the two active inputs is ______.

### Q14 · MCQ
A 4-input priority encoder has inputs `D3, D2, D1, D0`, with `D3` the highest priority. Its two-bit output `A B` is the binary number of the index of the highest-priority active input, so `D3` gives `11`, `D2` gives `10`, `D1` gives `01` and `D0` gives `00`. The expression for `B` is

- (A) `D3 + D1`
- (B) `D3 + D2'·D1`
- (C) `D3'·D2'·D1`
- (D) `D3 + D2`

### Q15 · NAT
A 256-input priority encoder is built as a **tree of 4-input priority encoders** (4:2): the first level has one encoder for every four inputs, the next level one encoder for every four first-level encoders (it looks at their valid outputs), and so on up to a single encoder at the top. The multiplexers that pass the lower code bits are **not** counted. The number of 4:2 priority encoders in the tree is ______.

### Q16 · MSQ
A 74148-type 8-to-3 priority encoder has **active-low** inputs `0 … 7` (input 7 has the highest priority), an **active-low** enable input `EI`, **active-low** code outputs `A2 A1 A0`, a group signal `GS` and an enable output `EO` (both active low). Which statements are correct?

- (A) With `EI` high (disabled), all five outputs `A2 A1 A0`, `GS` and `EO` are high
- (B) With `EI` low, `GS` is low exactly when at least one input is low
- (C) `EO` is low only when `EI` is low and **no** input is low
- (D) The three code outputs alone are enough to tell "input 0 is low and all the others are high" from "all inputs are high"

---

## Part D: ROM, PLA, PAL and a past-year variant

### Q17 · NAT
A ROM implements the product of two unsigned 4-bit numbers: the two numbers together are the address, and the ROM word is the complete product. The number of bits stored in the ROM is ______.

### Q18 · NAT
The function `E(A3, A2, A1, A0, B3, B2, B1, B0)` is 1 exactly when the 4-bit numbers `A` and `B` are equal. Written as a **minimum sum of products**, `E` has ______ product terms.

### Q19 · MSQ
Which statements about ROM, PLA and PAL are correct?

- (A) A ROM has a fixed AND plane that generates all `2ⁿ` minterms of its `n` address inputs, and a programmable OR plane
- (B) A PAL has a programmable AND plane and a fixed OR plane
- (C) In a PLA, one product term can be used by several outputs
- (D) One output of a PAL that can sum 8 product terms can realise the 5-input XOR function

### Q20 · MCQ
In GATE 2026 Q48, a 4:1 multiplexer has `S1 = x`, `S0 = z` and the data inputs `I0 = 1`, `I1 = 0`, `I2 = 1` and `I3 = y`. Suppose instead that the select lines are **interchanged**, `S1 = z` and `S0 = x`, with the data inputs unchanged. The function `f(x, y, z)` is

- (A) `xy + z'`
- (B) `x' + yz`
- (C) `xz + y`
- (D) `x'y + z'`

---

## Score yourself

<details>
<summary><b>Answer key (open after you finish all 20)</b></summary>

| Q | Answer | Q | Answer |
|---|---|---|---|
| 1 | A, C | 11 | 1 (range 1 to 1) |
| 2 | 21 (range 21 to 21) | 12 | 7 (range 7 to 7) |
| 3 | 4 (range 4 to 4) | 13 | 9 (range 9 to 9) |
| 4 | A | 14 | B |
| 5 | 81 (range 81 to 81) | 15 | 85 (range 85 to 85) |
| 6 | A, B | 16 | A, B, C |
| 7 | 5 (range 5 to 5) | 17 | 2048 (range 2048 to 2048) |
| 8 | A, B, C | 18 | 16 (range 16 to 16) |
| 9 | C | 19 | A, B, C |
| 10 | 56 (range 56 to 56) | 20 | B |

**How to read your score**

| Score | What to do |
|---|---|
| 17–20 | You are ready for D7 (latches and flip-flops). |
| 13–16 | Re-read the "Review" section for each question you missed, then redo only those questions tomorrow. |
| 12 or less | Re-read §1–§11 of the D6 note, redo the practice problems P1–P6 and the five past-year questions with the solution covered, then retake this set after 24 hours. |

Keep a note of **why** each miss happened: a counting slip (select lines, the tree formula, the decoder cost, the `2ⁿ` of a ROM), a method slip (the residue pairs, the enable polarity, `S1` against `S0`), a polarity slip (active-low outputs, NAND against OR, the 74138 enables) or a convention slip (the code of the priority encoder, the valid output, which plane of a ROM, PLA or PAL is fixed). Those are four different fixes.

</details>

## Solutions

<details>
<summary><b>Q1 · Select lines, the demultiplexer as a decoder, a multiplexer followed by a demultiplexer</b></summary>

**Answer: A, C.**

(A) is true: `⌈log₂ 16⌉ = 4`. (B) is false: a 1:8 demultiplexer has 8 **outputs** but only **3** select lines (the same count as an 8:1 multiplexer). (C) is true: `Y_k = D · [S = k]`, so with `D = 1` output `k` is 1 exactly when the code is `k`, which is the 2:4 decoder (I checked this for 1, 2 and 3 select lines). (D) is false: the multiplexer passes only the selected input, and the demultiplexer puts it on the selected output and 0 on the other three, so the outputs equal all four inputs only when the three **unselected** inputs happen to be 0. That is true in just **8 of the 64** combinations of (select code, four input bits).

*Review:* §1.3, §7.
</details>

<details>
<summary><b>Q2 · A 64:1 multiplexer from 4:1 multiplexers</b></summary>

**Answer: 21.**

The first level has `64/4 = 16` multiplexers, the second `16/4 = 4` and the last `4/4 = 1`: `16 + 4 + 1 = 21`, which is `(64 − 1)/(4 − 1)`. Every 4:1 multiplexer removes 3 lines and the tree must remove `64 − 1 = 63`. The usual wrong answer is **63**, the count for 2:1 multiplexers; 16 forgets the upper levels.

*Review:* §2.1.
</details>

<details>
<summary><b>Q3 · A multiplexer tree with its select groups interchanged</b></summary>

**Answer: 4.**

Let `a = S3 S2` and `b = S1 S0`, each a number from 0 to 3. The correct output is `D_{4a + b}`. In the mistaken tree the first-level multiplexer number `j` (inputs `D_{4j}` … `D_{4j+3}`) is selected by `a`, and gives `D_{4j + a}`; the last multiplexer selects `j = b`, so the output is `D_{4b + a}`. The two indices `4a + b` and `4b + a` are equal exactly when `a = b`, so the output is right for every data input only for the **4** codes with `S3 S2 = S1 S0` (`0000`, `0101`, `1010`, `1111`). For the other 12 codes some data patterns expose the error (the inputs behave like a 4 × 4 grid read the wrong way round). I confirmed it by comparing the interchanged tree with the correct multiplexer, with random data, for all 16 codes.

*Review:* §2.2.
</details>

<details>
<summary><b>Q4 · Data inputs that make a 4:1 multiplexer a three-variable XOR</b></summary>

**Answer: A.**

For `AB = 00` the function `A ⊕ B ⊕ C` is `C`; for `01` it is `C'`; for `10` it is `C'`; for `11` it is `C`. So the data inputs are `(C, C', C', C)`, which is (A). (B) is the complement, the even-parity function `(A ⊕ B ⊕ C)'`. (C) is `A ⊕ C` (it does not depend on `B`). (D) is the majority function. I compared all four assignments with the truth tables.

*Review:* §3.2, §3.4.
</details>

<details>
<summary><b>Q5 · Functions of three variables with no inverter</b></summary>

**Answer: 81.**

Each of the four data inputs has three possible connections (0, 1, `C`), so there are `3⁴ = 81` assignments. Different assignments realise different functions (the data input needed for each pair of rows is fixed by the function: 0, 1, `C` or `C'`), so exactly **81** of the 256 functions can be realised; the other 175 need a `C'` at some data input. The wrong answer 256 assumes `C'` is available (`4⁴` assignments give all 256). The count would be 155 if you were free to choose which of `A`, `B`, `C` is the data variable, but this question fixes `C`.

*Review:* §3.3.
</details>

<details>
<summary><b>Q6 · The static-1 hazard of the AND-OR multiplexer</b></summary>

**Answer: A, B.**

With `D0 = D1 = 1` the output should stay 1 when `S` falls. The term `D1·S` falls one gate delay after `S`, but `D0·S'` rises only after the inverter **and** an AND delay, so there is an interval, as long as the inverter delay, in which both terms are 0 and `Y` dips to 0: (A) is true. (B) is true: `D0·D1` is 1 during the whole change, and it is the consensus of the other two terms, so the function does not change (I simulated both circuits). (C) is false: with `D0 = D1 = 0` both AND terms are 0 all the time, so `Y` stays 0. (D) is false: with `D0 ≠ D1` the output changes once, cleanly. Of the 24 single-input changes of this circuit **only one**, `S` falling with `D0 = D1 = 1`, glitches.

*Review:* §12.
</details>

<details>
<summary><b>Q7 · A 5:32 decoder from smaller decoders</b></summary>

**Answer: 5.**

The 2:4 decoder on `A4 A3` makes four enables; each enables one 3:8 decoder (8 lines each, `4 × 8 = 32`), and all four 3:8 decoders receive `A2 A1 A0`. That is `1 + 4 = 5` decoders (I checked all 32 codes). The usual wrong answer is 4, which forgets the decoder that makes the enables.

*Review:* §4.3.
</details>

<details>
<summary><b>Q8 · Minterms, maxterms and the complement trick</b></summary>

**Answer: A, B, C.**

(A) is true: output `Y_k` is 1 only for the input code `k`, the minterm `m_k`. (B) is true: an active-low output `Ȳ_k = m_k'` is 0 only at code `k`, which is the maxterm `M_k` (I checked all 8 maxterms against all 8 codes). (C) is true: a function with six minterms has a complement with two minterms `k1` and `k2`, so `f = (Y_k1 + Y_k2)'`, a single NOR2 (checked for all 28 such functions). (D) is false: exactly one output is 1 for every input code.

*Review:* §4.1, §4.2, §5.2.
</details>

<details>
<summary><b>Q9 · The OR of active-low decoder outputs</b></summary>

**Answer: C.**

At most one active-low output is 0 at a time, and the codes 1, 4 and 6 are different, so at least two of the three lines are 1 for every input code: the OR is the **constant 1**. (A) `Σm(1, 4, 6)` is what the **NAND** of the three lines gives (or the OR of the active-**high** outputs), and (B) is the **AND** of the three lines (0 for codes 1, 4 and 6). (D) never happens. The OR of two or more different active-low outputs is useless as a function.

*Review:* §5.3.
</details>

<details>
<summary><b>Q10 · When a 74138-type decoder leaves all outputs high</b></summary>

**Answer: 56.**

Only `G1 G2A G2B = 1 0 0` enables the chip; then each of the 8 values of `C B A` pulls one output low. For the other `2³ − 1 = 7` enable combinations the outputs are all 1 whatever `C B A` is: `7 × 8 = 56` combinations. So 8 of the 64 combinations make an output low and **56** leave all eight high. The wrong answers 7 (counting only the enable combinations) and 8 (counting the enabled ones) are the usual slips.

*Review:* §4.4.
</details>

<details>
<summary><b>Q11 · The inverters needed for a 32-line decoder</b></summary>

**Answer: 1.**

A chip is enabled when `G1 = 1`, `G2A = 0`, `G2B = 0`. Chip 0 (`A4 A3 = 00`): `G1 = 1`, `G2A = A4`, `G2B = A3`. Chip 1 (`01`): `G1 = A3`, `G2A = A4`, `G2B = 0`. Chip 2 (`10`): `G1 = A4`, `G2A = 0`, `G2B = A3`. Chip 3 (`11`) needs `A4 = 1` **and** `A3 = 1`, but only `G1` accepts a true signal as an enabling 1; the second signal must go to an active-low pin, so it needs **one** inverter (for example `G1 = A4`, `G2A = A3'`, `G2B = 0`). Zero is impossible: I searched all wirings in which each enable pin takes 1, 0, `A4`, `A3` or a complement, and simulated the winner on all 32 codes. With three chips (24 lines) no inverter is needed, which is also what the data sheet says.

*Review:* §6.
</details>

<details>
<summary><b>Q12 · The OR-gate encoder with two active lines</b></summary>

**Answer: 7.**

`D3` feeds the gates for `B` and `C` (its code is `011`), and `D5` feeds `A` and `C` (its code is `101`). Each output is an OR gate, so with both active the outputs are the bit-wise OR of the two codes: `A = 1`, `B = 1`, `C = 1`, that is `011 OR 101 = 111 = 7`. This is the code of **neither** line. The usual wrong answers are 3 or 5 (the code of one line) and 8 (adding the codes).

*Review:* §8.
</details>

<details>
<summary><b>Q13 · How many two-line patterns give a third code</b></summary>

**Answer: 9.**

The OR of two codes equals the code of the higher line unless the lower code has a bit set that the higher code lacks. I enumerated all 28 pairs: **19** give the code of the higher line (including the 7 pairs with `D0`, whose code 000 adds nothing), and **9** give a third code: `(1,2) → 3`, `(1,4) → 5`, `(1,6) → 7`, `(2,4) → 6`, `(2,5) → 7`, `(3,4) → 7`, `(3,5) → 7`, `(3,6) → 7`, `(5,6) → 7`.

*Review:* §8.
</details>

<details>
<summary><b>Q14 · The code bit B of a priority encoder</b></summary>

**Answer: B.**

`B = 1` when the highest active input is `D3` (code `11`) or `D1` (code `01`), and `B = 0` for `D2` (`10`) and `D0` (`00`). So `B = 1` if `D3 = 1`, or if `D3 = D2 = 0` and `D1 = 1`: `B = D3 + D3'·D2'·D1 = D3 + D2'·D1`. (A) fails for `D3 D2 D1 D0 = 0110`: the highest input is `D2`, so `B = 0`, but (A) gives 1. (C) leaves out the case `D3 = 1`, where `B` must be 1. (D) is the expression for `A`, the **other** code bit. I checked all 15 non-zero input patterns.

*Review:* §9.
</details>

<details>
<summary><b>Q15 · A 256-input priority encoder from 4-input encoders</b></summary>

**Answer: 85.**

Level 1: `256/4 = 64` encoders; level 2: `64/4 = 16`; level 3: `16/4 = 4`; level 4: `4/4 = 1`. The total is `64 + 16 + 4 + 1 = 85 = (256 − 1)/3`, the same count as a tree of 4:1 multiplexers. The usual wrong answers are 64 (only the first level) and 255 (the count for 2-input groups). I simulated the construction for 16 inputs on all 65,536 patterns (five encoders and two multiplexers); the count for 256 inputs follows from the same grouping.

*Review:* §10.1.
</details>

<details>
<summary><b>Q16 · The enable and group outputs of a 74148-type encoder</b></summary>

**Answer: A, B, C.**

(A) is true: a high `EI` disables the chip and forces every output high. (B) is true: with `EI` low, `GS` is low when at least one input is low and high otherwise. (C) is true: `EO` is the "enable out" for the next chip; it goes low only when the chip is enabled and **no** input is active, so that the next chip may take over. (D) is false: "input 0 low alone" and "no input low" both give `A2 A1 A0 = H H H`; only `GS` (low against high) tells them apart. I modelled all 10 rows of the data-sheet function table and checked every statement on all input patterns.

*Review:* §10.2.
</details>

<details>
<summary><b>Q17 · The size of a multiplier ROM</b></summary>

**Answer: 2048.**

The two 4-bit numbers give 8 address bits, so there are `2⁸ = 256` words. The largest product is `15 × 15 = 225`, which needs 8 bits, so each word has 8 bits: `256 × 8 = 2048` bits. The usual wrong answers are 32 (`n × m`, a table of address and word widths, not of words) and 1024 (a word of only 4 bits).

*Review:* §11.1.
</details>

<details>
<summary><b>Q18 · The product terms of the equality comparator</b></summary>

**Answer: 16.**

`E = 1` exactly when `A_i = B_i` for all four `i`, which is `2⁴ = 16` input combinations (minterms). Two of them differ in at least **two** bit positions (if `A_i` changes, `B_i` must change as well to stay equal), so no two of them are adjacent on a K-map and no product term can cover two of them. Every prime implicant is a single minterm, and the minimum sum of products has all **16** terms, each with 8 literals. I computed the prime implicants for 1 to 4 bits (2, 4, 8 and 16 products).

*Review:* §11.4.
</details>

<details>
<summary><b>Q19 · ROM, PLA and PAL</b></summary>

**Answer: A, B, C.**

(A) is true: a ROM is a full decoder (all `2ⁿ` minterms, fixed) followed by a programmable OR plane. (B) is true: a PAL has programmable AND gates and fixed OR gates. (C) is true: in a PLA the product terms are shared (in the example of the note, `AB` and `AC` serve both outputs). (D) is false: the 5-input XOR needs `2⁴ = 16` product terms, because all its prime implicants are minterms; an output that sums 8 products holds the 4-input XOR but not the 5-input one.

*Review:* §11.
</details>

<details>
<summary><b>Q20 · A variant of 2026 Q48 with the select lines interchanged</b></summary>

**Answer: B.**

The selected input is now `I_(2z + x)`: `z x = 00` selects `I0 = 1`, `01` selects `I1 = 0`, `10` selects `I2 = 1` and `11` selects `I3 = y`. For `x = 0` the output is 1 for both values of `z`; for `x = 1` it is `z·y`. So `f = x' + yz`, option (B). Option (A) is the answer of the real question (`xy + z'`, with `S1 = x` and `S0 = z`), and (C) and (D) are other wrong options of that question. I checked all four options on all 8 input combinations.

*Review:* §13, §3.2.
</details>
