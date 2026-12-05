# Digital Day 5 — 20 Conceptual Questions (Arithmetic Circuits and Code Converters)

**Companion to:** `DE05_Arithmetic_Circuits_and_Code_Converters.md` (read §1–§11 first)
**Time:** 40 minutes, pencil and paper. No calculator is needed: every number works out by hand. **Draw the circuit for every question that describes one.**
**Format:** GATE style. Each question tests **one idea**, and the wrong options are the mistakes students actually make.

| Type | How it works | Self-score |
|---|---|---|
| **MCQ** | exactly one correct option | 1 mark if right |
| **MSQ** | one or more correct options; **no partial credit** | 1 mark only if your set is exactly right |
| **NAT** | type a number, no options | 1 mark if right |

Unless a question says otherwise, a **full adder** is built from two half adders (each an XOR gate and an AND gate) and an OR gate, and **gate delays are those the question states**. A half adder has no carry-in.

Every answer is re-checked by `tools/verify_de05.py`: the adders, subtractors, comparators, multipliers and converters as gate-level netlists tested on all inputs, the delays by a longest-path analysis of the netlist (and an event-driven simulation for the ripple adder), the NAND counts by an exhaustive search, the flags on all 65,536 pairs of 8-bit operands, and the counting questions by enumeration. The key below is parsed from this file and compared with those recomputed answers. Each answer was also derived by hand.

## What is in the set

| # | Type | Concept | Level | Review in the D5 note |
|---|---|---|---|---|
| 1 | MSQ | The sum and the carry of a full adder | Easy | §1.2 |
| 2 | NAT | A half adder from two-input NAND gates only | Medium | §1.4 |
| 3 | MCQ | Tying the inputs of a full adder | Easy | §1.3 |
| 4 | MSQ | The equations of the full subtractor | Medium | §2.1 |
| 5 | NAT | Subtracting with an adder: `A + B' + 1` | Easy | §2.2 |
| 6 | NAT | Ripple-carry delay in nanoseconds | Medium | §3.1 |
| 7 | MCQ | Ripple-carry delay in unit gate delays | Medium | §3.1 |
| 8 | MSQ | Worst case and typical behaviour of a ripple adder | Medium | §3.1, §3.2 |
| 9 | NAT | The expanded carry `C4` of a lookahead adder | Medium | §4.1 |
| 10 | MSQ | Generate, propagate and the cost of lookahead | Hard | §4.1 – §4.3 |
| 11 | NAT | A 16-bit adder with two levels of lookahead | Medium | §4.4 |
| 12 | MSQ | Reading the flags after an 8-bit subtraction | Medium | §6.2, §6.3 |
| 13 | MCQ | A variant of 2025 Q24 (the XOR on the other input) | Hard | §1.3, §12 |
| 14 | NAT | Counting the signed overflows of 4-bit addition | Medium | §6.2 |
| 15 | MCQ | What the carry flag says after a subtraction | Easy | §2.2, §6.3 |
| 16 | NAT | How often a BCD digit adder must correct | Hard | §7.1 |
| 17 | NAT | A comparator cascade with the wrong cascade inputs | Hard | §8 |
| 18 | NAT | The number of full adders in an array multiplier | Medium | §9 |
| 19 | MSQ | Gray, BCD and excess-3 converters | Medium | §10 |
| 20 | NAT | What a single parity bit detects | Medium | §11 |

---

## Part A: The half adder, the full adder and the subtractor

### Q1 · MSQ
Which statements about the **full adder** (inputs `A`, `B`, `Cin`; outputs `S`, `Cout`) are correct?

- (A) `S` is 1 exactly when an odd number of the three inputs is 1
- (B) `Cout` is 1 exactly when at least two of the three inputs are 1
- (C) `Cout = A ⊕ B ⊕ Cin`
- (D) Complementing all three inputs complements both outputs

### Q2 · NAT
A **half adder** (outputs `S = A ⊕ B` and `C = A·B`) is to be built using **only two-input NAND gates**. The smallest number of NAND gates that produces both outputs is ______.

### Q3 · MCQ
In a full adder the inputs `A` and `B` are both connected to the same signal `X`, and `Cin` is connected to the signal `Y`. The outputs `(S, Cout)` are:

- (A) `(X ⊕ Y, X·Y)`
- (B) `(Y, X)`
- (C) `(X, Y)`
- (D) `(0, X + Y)`

### Q4 · MSQ
A **full subtractor** computes `A − B − Bin` and gives a difference `D` and a borrow `Bout`. Which statements are correct?

- (A) `D = A ⊕ B ⊕ Bin`
- (B) `Bout = AB + A·Bin + B·Bin`
- (C) `Bout = A'B + A'·Bin + B·Bin`
- (D) `Bout` equals the carry output of a full adder whose three inputs are `A'`, `B` and `Bin`

### Q5 · NAT
A 4-bit adder-subtractor computes `A − B` as `A + B' + 1`, where `B'` is the bitwise complement of `B`. For the unsigned operands `A = 5` and `B = 9`, the 4-bit result, read as an unsigned number, is ______.

---

## Part B: Ripple-carry and carry-lookahead adders

### Q6 · NAT
A 6-bit ripple-carry adder is built from full adders, each made of two half adders and an OR gate. The delays are **XOR 2 ns, AND 1.5 ns, OR 1 ns**, and all inputs are applied at `t = 0`. The time after which the **carry out** is guaranteed valid is ______ ns.

### Q7 · MCQ
A ripple-carry adder has `n` stages, each a full adder made of two half adders and an OR gate. Every gate (XOR, AND, OR) has a delay of **1 unit**, the carry-in of the lowest stage is a real input, and all inputs change at `t = 0`. The **carry out** and the **last sum bit** are valid after, respectively:

- (A) `2n + 1` and `2n`
- (B) `3n` and `3n − 1`
- (C) `2n − 1` and `2n − 2`
- (D) `2n` and `2n + 1`

### Q8 · MSQ
Which statements about a ripple-carry adder are correct? (Unit model: every gate has a delay of 1.)

- (A) After the first stage, each stage adds two gate delays to the carry path (an AND gate and an OR gate)
- (B) The delay of `2n + 1` is reached for every change of the inputs
- (C) For a 4-bit adder with `A = 1111`, `B = 0000` and `Cin = 0`, raising `Cin` to 1 makes `C4` settle after 8 gate delays
- (D) The last sum bit is valid one gate delay before the carry out

### Q9 · NAT
A 4-bit carry-lookahead adder uses `G_i = A_i·B_i` and `P_i = A_i ⊕ B_i`. The carry `C4`, written as a two-level sum of products in `G`, `P` and `C0` (every carry expanded fully, no further simplification), contains a total of ______ literals.

### Q10 · MSQ
Which statements about carry-lookahead adders are correct?

- (A) If the propagate is taken as `P = A + B` (OR) instead of `A ⊕ B`, the carries `C_{i+1} = G_i + P_i·C_i` are still correct
- (B) If the propagate is taken as `P = A + B` (OR), the sum `S_i = P_i ⊕ C_i` is still correct
- (C) A one-level lookahead adder for 16 bits needs gates with 17 inputs
- (D) A 4-bit lookahead adder uses fewer gates than a 4-bit ripple-carry adder

### Q11 · NAT
A 16-bit adder is made of four 4-bit carry-lookahead blocks and one lookahead-carry unit that produces the carries into the blocks. Every gate, whatever its number of inputs, has a delay of 1 unit, and all inputs arrive at `t = 0`. The time after which every sum bit and the carry out are valid is ______ units.

---

## Part C: The adder-subtractor, the flags and the past-year question

### Q12 · MSQ
An 8-bit adder-subtractor computes `A − B` as `A + B' + 1` for `A = 0x60` and `B = 0xA0`. The result is `0xC0`, with the flags `C = 0`, `V = 1`, `N = 1`, `Z = 0`. Which statements are correct?

- (A) As **unsigned** numbers, `A < B`
- (B) Read as **signed** numbers, the subtraction overflowed
- (C) Because `N = 1`, as signed numbers `A < B`
- (D) As **signed** numbers, `A ≥ B`

### Q13 · MCQ
A full adder and an XOR gate form a circuit with inputs `X`, `Y`, `Z` and a 2-bit output `F = {Cout, S}`. The XOR gate has inputs `X` and `Z`; its output goes to the first data input of the full adder, `Y` goes to the second data input, and `Z` also drives the carry-in. When `Z = 1`, the output `F`, read as a 2-bit number, equals:

- (A) `X + Y`
- (B) `X − Y + 2`
- (C) `Y − X + 2`
- (D) `X·Y`

### Q14 · NAT
Among the 256 ordered pairs `(A, B)` of 4-bit two's-complement numbers, the number of pairs for which the addition `A + B` **overflows** (the true sum is outside −8 to 7) is ______.

### Q15 · MCQ
An 8-bit ALU computes `A − B` as `A + B' + 1`, and afterwards the carry flag `C` is 1. Which conclusion is always correct?

- (A) `A ≥ B`, when both are read as unsigned numbers
- (B) `A < B`, when both are read as unsigned numbers
- (C) The signed result overflowed
- (D) `A = B`

---

## Part D: BCD adder, comparators, multipliers, converters and parity

### Q16 · NAT
A one-digit BCD adder adds two BCD digits `a` and `b` (each 0 to 9) and a carry-in `c` (0 or 1): 200 combinations in all. The number of combinations for which the correction `0110` must be added (that is, `K = 1`) is ______.

### Q17 · NAT
Two 4-bit magnitude comparators are cascaded to compare 8-bit numbers: the low stage handles bits 3–0, the high stage bits 7–4. Each stage outputs `(A>B, A=B, A<B)`, and its cascade inputs are used only when its own four bit pairs are all equal. By mistake, **all three cascade inputs of the low stage are tied to 0**. Among the 65,536 pairs `(A, B)` of 8-bit numbers, the number of pairs for which **none** of the three final outputs is 1 is ______.

### Q18 · NAT
An array multiplier multiplies a 6-bit unsigned multiplicand by a 5-bit unsigned multiplier. It is built only from AND gates (for the partial products), half adders and full adders, and its 11 product bits come directly from these cells. The number of **full adders** in it is ______.

### Q19 · MSQ
Which statements about code converters are correct?

- (A) Converting an `n`-bit binary number to Gray code needs `n − 1` XOR gates, all working in parallel (one gate delay)
- (B) Converting Gray code to binary with a chain of `n − 1` XOR gates has a depth of one gate delay
- (C) In the 4-bit binary-to-BCD converter, the units bit `B0` equals the input bit `D`
- (D) The BCD code is self-complementing: the bitwise complement of the code of the digit `d` is the code of `9 − d`

### Q20 · NAT
A single even-parity bit is appended to a 4-bit data word, giving a 5-bit code word. Errors are modelled as non-zero XOR patterns on the 5-bit word: there are 31 of them, each equally possible. The number of these patterns that an even-parity checker (the XOR of all five received bits) **detects** is ______.

---

## Score yourself

<details>
<summary><b>Answer key (open after you finish all 20)</b></summary>

| Q | Answer | Q | Answer |
|---|---|---|---|
| 1 | A, B, D | 11 | 8 (range 8 to 8) |
| 2 | 5 (range 5 to 5) | 12 | A, B, D |
| 3 | B | 13 | C |
| 4 | A, C, D | 14 | 64 (range 64 to 64) |
| 5 | 12 (range 12 to 12) | 15 | A |
| 6 | 17 (range 17 to 17) | 16 | 100 (range 100 to 100) |
| 7 | A | 17 | 256 (range 256 to 256) |
| 8 | A, C, D | 18 | 19 (range 19 to 19) |
| 9 | 15 (range 15 to 15) | 19 | A, C |
| 10 | A, C | 20 | 16 (range 16 to 16) |

**How to read your score**

| Score | What to do |
|---|---|
| 17–20 | You are ready for D6 (multiplexers, decoders, encoders and ROM/PLA logic). |
| 13–16 | Re-read the "Review" section for each question you missed, then redo only those questions tomorrow. |
| 12 or less | Re-read §1–§11 of the D5 note, redo the practice problems P1–P6 and the past-year question with the solution covered, then retake this set after 24 hours. |

Keep a note of **why** each miss happened: an identity slip (the sum and carry equations, the borrow versus the carry, the tying table), a delay-model slip (the first stage costs 3 gates, `n × 4.5`, the two unit conventions), a flag slip (carry versus borrow, `C` versus `V`, `N` alone) or a code slip (the BCD correction, the Gray chain, what parity detects). Those are four different fixes.

</details>

## Solutions

<details>
<summary><b>Q1 · The sum and the carry of a full adder</b></summary>

**Answer: A, B, D.**

The truth table of §1.2 has `S = 1` in the four rows with one or three ones, so (A) is true, and `Cout = 1` in the four rows with two or three ones, so (B) is true: `Cout` is the **majority** function. (C) is false: `A ⊕ B ⊕ Cin` is the **sum** `S`, not the carry. (D) is true: the full adder is **self-dual**, so complementing all inputs complements both outputs (I checked all eight rows). That property is why the borrow of a subtractor turns out to be the majority of `(A', B, Bin)` (Q4).

*Review:* §1.2.
</details>

<details>
<summary><b>Q2 · A half adder from two-input NAND gates only</b></summary>

**Answer: 5.**

Let `n1 = NAND(A, B)`. Then `S = NAND(NAND(A, n1), NAND(B, n1))`, which is the XOR in **4** gates (`n1`, two more, and the output gate), and the carry `A·B = n1'` needs **one more** NAND used as an inverter: `NAND(n1, n1)`. That is **5** gates, because the carry shares `n1` with the XOR. I searched **exhaustively** over all circuits of four or fewer two-input NAND gates and none produces both outputs, so 5 is the minimum. The usual wrong answers are 4 (the XOR alone needs 4, and the carry is forgotten) and 6 (building the XOR with 4 gates and the AND with 2 separately).

*Review:* §1.4.
</details>

<details>
<summary><b>Q3 · Tying the inputs of a full adder</b></summary>

**Answer: B.**

With `A = B = X`: `S = X ⊕ X ⊕ Y = 0 ⊕ Y = Y`, and `Cout` is the majority of `(X, X, Y)`, which is `X` (two equal inputs decide the majority). So `(S, Cout) = (Y, X)`, which I confirmed on all four combinations of `X` and `Y`. (A) is the half adder of `X` and `Y`, which you would get with `A = X`, `B = Y`, `Cin = 0`. (C) swaps the outputs. (D) matches neither output. The same trick with `B = X'` gives `S = Y'`, `Cout = Y`.

*Review:* §1.3.
</details>

<details>
<summary><b>Q4 · The equations of the full subtractor</b></summary>

**Answer: A, C, D.**

The difference `D = A ⊕ B ⊕ Bin` is identical to the adder's sum, so (A) is true. The borrow is `Bout = A'B + A'·Bin + B·Bin`: (C) is true and (B) is false, because (B) is the adder's **carry** with all literals uncomplemented. Compare the two on the rows `A = 0, B = 1, Bin = 0` (a borrow is needed: `Bout = 1`, but the carry `AB + A·Cin + B·Cin` is 0). (D) is true: `Bout` is the majority of `(A', B, Bin)`, i.e. the carry output of a full adder fed with `A` complemented (I checked all eight rows); the sum output of that adder is `D'`.

*Review:* §2.1.
</details>

<details>
<summary><b>Q5 · Subtracting with an adder: A + B' + 1</b></summary>

**Answer: 12.**

`B = 9 = 1001`, so `B' = 0110 = 6`. Then `A + B' + 1 = 0101 + 0110 + 1 = 1100 = 12`, with carry out 0 (a borrow, since `5 < 9`). This is `5 − 9 = −4` taken modulo 16: `16 − 4 = 12`. The usual wrong answers are **4** (taking `|A − B|`) and **11** (forgetting the carry-in of 1: `0101 + 0110 = 1011`).

*Review:* §2.2.
</details>

<details>
<summary><b>Q6 · Ripple-carry delay in nanoseconds</b></summary>

**Answer: 17.**

Stage 0 costs the full path from `A` or `B`: XOR 2 + AND 1.5 + OR 1 = **4.5 ns**. Each of the 5 further stages adds only the path `Cin → Cout`: AND 1.5 + OR 1 = **2.5 ns**. So the carry out is valid at `4.5 + 5 × 2.5 = 17 ns` (in general `2 + 2.5n`). The usual wrong answer is `6 × 4.5 = 27 ns`, which charges every stage the full-adder delay. I checked by a longest-path analysis of the 6-bit netlist.

*Review:* §3.1.
</details>

<details>
<summary><b>Q7 · Ripple-carry delay in unit gate delays</b></summary>

**Answer: A.**

In stage 0 the carry comes out after three gates (XOR, AND, OR), and every further stage adds the two gates of the carry path (AND, OR), so the carry out is valid at `3 + 2(n − 1) = 2n + 1`. The last sum bit is one XOR after the carry into the last stage, `(2n − 1) + 1 = 2n`. (B) charges three gates to every stage. (C) is right only when stage 0 is a **half adder** (no carry-in): then the values are `2n − 1` and `2n − 2`. (D) puts the two values the wrong way round. For `n = 4` the answer is 9 and 8, for `n = 16` it is 33 and 32 (I computed these on the netlists).

*Review:* §3.1.
</details>

<details>
<summary><b>Q8 · Worst case and typical behaviour of a ripple adder</b></summary>

**Answer: A, C, D.**

(A) is true: from `Cin` to `Cout` of a stage there is an AND and an OR. (B) is false: `2n + 1` is the worst case and needs a rare input change; an event-driven simulation of random input changes of the 4-bit adder gave an average settling time of only 4.67 gate delays, against 9. (C) is true: with `A = 1111`, `B = 0000`, raising `Cin` makes `C1`–`C4` rise at times 2, 4, 6, 8. (D) is true: `S_{n−1} = P_{n−1} ⊕ C_{n−1}` is one gate after `C_{n−1}`, while `C_n` is two gates after it, so the last sum bit is valid one gate delay before the carry out (`2n` against `2n + 1`).

*Review:* §3.1, §3.2.
</details>

<details>
<summary><b>Q9 · The expanded carry C4 of a lookahead adder</b></summary>

**Answer: 15.**

`C4 = G3 + P3·G2 + P3·P2·G1 + P3·P2·P1·G0 + P3·P2·P1·P0·C0`. The five products have `1 + 2 + 3 + 4 + 5 = 15` literals (the same count is obtained by counting the inputs of the AND gates of the netlist). The usual wrong answers are 5 (counting terms) and 10.

*Review:* §4.1.
</details>

<details>
<summary><b>Q10 · Generate, propagate and the cost of lookahead</b></summary>

**Answer: A, C.**

(A) is true: with `P = A + B` the term `P_i·C_i` also covers the case `A_i = B_i = 1` that `G_i` already handles, so the carry is unchanged (I checked all 512 inputs of a 4-bit adder). (B) is false: the sum needs `A ⊕ B ⊕ C`, and with the OR propagate `P ⊕ C` is wrong whenever `A = B = 1` (first failing input: `A = 0001`, `B = 0001`, `Cin = 0`, which gives `S0 = 1` instead of 0). (C) is true: `C16` has a product of 17 factors (`P15 … P0·C0`), which is why large adders use two levels. (D) is false: the 4-bit lookahead adder has 26 gates (8 XOR, 14 AND, 4 OR) against 20 for the ripple adder: speed is bought with hardware.

*Review:* §4.1 – §4.3.
</details>

<details>
<summary><b>Q11 · A 16-bit adder with two levels of lookahead</b></summary>

**Answer: 8.**

All `P` and `G` are ready at 1. The lookahead-carry unit produces the carries into the blocks: the carry out `C16` is ready at 5, and the carries into the last two blocks at 5 as well (into block 1 at 4). Inside the last blocks the carries need two more gate delays and the sum XOR one more: `5 + 2 + 1 = 8`. The four blocks are ready at 4, 7, 8, 8. (A one-level lookahead adder would be ready at 4, but needs 17-input gates; the ripple adder needs 33, or 31 with a half adder first. Wikipedia gives the same 8.) I computed the 8 on the netlist.

*Review:* §4.4.
</details>

<details>
<summary><b>Q12 · Reading the flags after an 8-bit subtraction</b></summary>

**Answer: A, B, D.**

`0x60 = 96` and `0xA0 = 160` unsigned (`−96` signed). The addition `0x60 + 0x5F + 1 = 0xC0` has carry out `C = 0`, which after a subtraction means a **borrow**: unsigned `96 < 160`, so (A) is true. Read as signed numbers, `96 − (−96) = 192` does not fit in 8 signed bits, so the subtraction overflowed and `V = 1`: (B) is true. (C) is false: `N = 1` is the sign of the **wrapped** result, which is wrong whenever `V = 1`. The correct signed test is `N ⊕ V = 1 ⊕ 1 = 0`, which says `A ≥ B`: (D) is true (`96 ≥ −96`). I checked the flag relations on all 65,536 pairs.

*Review:* §6.2, §6.3.
</details>

<details>
<summary><b>Q13 · A variant of 2025 Q24 (the XOR on the other input)</b></summary>

**Answer: C.**

With `Z = 1` the XOR gives `X ⊕ 1 = X'`, so the full adder computes `X' + Y + 1`, which is `Y − X` in two's complement. The outputs: `S = X' ⊕ Y ⊕ 1 = X ⊕ Y` and `Cout = X' + Y` (the complement of the borrow `X·Y'`). As a 2-bit number `F`: for `XY = 00, 01, 10, 11` it is `10, 11, 01, 10`, that is `2, 3, 1, 2 = Y − X + 2` (the 2 is the weight of the carry). (A) is the behaviour for `Z = 0` (a half adder). (B) is the answer to the **original** question, where the XOR sits on `Y`: the trap for anyone who pattern-matches. (D) would give 1 only for `XY = 11`. I simulated both circuits on all eight inputs.

*Review:* §1.3, §12.
</details>

<details>
<summary><b>Q14 · Counting the signed overflows of 4-bit addition</b></summary>

**Answer: 64.**

A positive plus a negative number never overflows. **Positive + positive** overflows when the sum is 8 or more: for the operands 0 to 7 that is `1 + 2 + … + 7 = 28` ordered pairs. **Negative + negative** overflows when the sum is below −8: for the operands −8 to −1 that is `8 + 7 + … + 1 = 36` ordered pairs. `28 + 36 = 64`, a quarter of the 256 pairs (for 8 bits it is also 25 %: 16,384 of 65,536). The usual wrong answers are 120 (the number of pairs with a **carry out** in unsigned addition) and 28 or 36 (counting one sign only).

*Review:* §6.2.
</details>

<details>
<summary><b>Q15 · What the carry flag says after a subtraction</b></summary>

**Answer: A.**

After `A + B' + 1` the carry out is the **complement of the borrow**: `C = 1` exactly when `A ≥ B` as unsigned numbers (checked on all 65,536 pairs of 8-bit operands), so (A) is correct and (B) is the opposite. (C) does not follow: `C` and `V` are independent (for example `5 − 3` has `C = 1, V = 0`, and `0x80 − 0x01` has `C = 1, V = 1`). (D) does not follow either: `C = 1` also holds for every `A > B`, so equality needs `Z = 1`.

*Review:* §2.2, §6.3.
</details>

<details>
<summary><b>Q16 · How often a BCD digit adder must correct</b></summary>

**Answer: 100.**

The correction is needed exactly when the binary sum `a + b + c` is 10 or more. With `c = 0` the pairs with `a + b ≥ 10` number `1 + 2 + … + 9 = 45`; with `c = 1` the pairs with `a + b ≥ 9` number `45 + 10 = 55` (the ten pairs with `a + b = 9` are added). So `45 + 55 = 100`, exactly half of the 200 combinations. The usual wrong answers are 45 (forgetting the carry-in) and 55 (only the cases with a carry-in).

*Review:* §7.1.
</details>

<details>
<summary><b>Q17 · A comparator cascade with the wrong cascade inputs</b></summary>

**Answer: 256.**

If the two operands differ in the high nibble, the high stage decides without looking at its cascade inputs. If the high nibbles are equal but the low nibbles differ, the low stage decides, and its result passes through the high stage as a cascade input. Only when **all** eight bit pairs are equal does the answer depend on the cascade inputs: the low stage then outputs its own cascade inputs `(0, 0, 0)`, and so does the high stage. So exactly the **256 pairs with `A = B`** produce no output. The fix is `I(A=B) = 1` on the low stage, which makes the equal pairs report `A = B`. I enumerated all 65,536 pairs.

*Review:* §8.
</details>

<details>
<summary><b>Q18 · The number of full adders in an array multiplier</b></summary>

**Answer: 19.**

The array starts with `6 × 5 = 30` partial-product bits and must end with `11` product bits. A full adder takes in 3 bits and returns 2 (it removes one bit); a half adder takes in 2 and returns 2 (it removes none). So **any** array of full and half adders has `30 − 11 = 19` full adders; the number of half adders depends on the arrangement (5 in the arrangement of the note). I built the arrays for `M`, `N` from 2 to 8 and the count `N·M − N − M` held every time. The usual wrong answer is 30 (the number of AND gates).

*Review:* §9.
</details>

<details>
<summary><b>Q19 · Gray, BCD and excess-3 converters</b></summary>

**Answer: A, C.**

(A) is true: `g_{n−1} = b_{n−1}` and `g_i = b_i ⊕ b_{i+1}` need `n − 1` XOR gates working in parallel. (B) is false: in the chain `b_i = b_{i+1} ⊕ g_i`, each bit waits for the one above, so the depth is `n − 1`. (An independent XOR tree per bit has depth `⌈log₂ n⌉` but needs `n(n − 1)/2` gates.) (C) is true: `n` and `n − 10` have the same parity, so the least significant bit of the BCD units digit is the least significant bit of the input (I confirmed it on the table of all 16 inputs). (D) is false: it is the **excess-3** code that is self-complementing, not BCD (BCD: the complement of 0 = `0000` is `1111`, which is not a BCD digit).

*Review:* §10.
</details>

<details>
<summary><b>Q20 · What a single parity bit detects</b></summary>

**Answer: 16.**

An error pattern is detected exactly when it flips an **odd** number of bits (the checker's XOR changes). On 5 bits that is `C(5,1) + C(5,3) + C(5,5) = 5 + 10 + 1 = 16` of the 31 non-zero patterns; the 15 patterns that flip 2 or 4 bits (10 + 5) go unnoticed. I enumerated all 31 patterns against all 16 code words. A single parity bit also cannot say **which** bit flipped, so it cannot correct anything.

*Review:* §11.
</details>
