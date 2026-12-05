# Digital Day 5 — Arithmetic Circuits and Code Converters

**Covers:** half and full adder (equations, tying the inputs, NAND and transistor counts, delay) · half and full subtractor and `A − B = A + B' + 1` · the ripple-carry adder and its delay (two unit-delay conventions, the nanosecond model of the Gate-O-Pedia notes, worst case against typical) · carry-lookahead (generate and propagate, the 4-bit adder, two levels for 16 bits) · carry-select and carry-skip adders and the speed-against-hardware trade · the adder-subtractor and the flags `C`, `V`, `N`, `Z` (comparisons after a subtraction) · BCD and excess-3 adders · magnitude comparators · array multipliers · Gray, BCD and excess-3 converters · parity generators and checkers
**Matches:** D5 of `03_Study_Plans/Digital_Electronics_13_Day_Plan.md` (Gate-O-Pedia pp. 5.23 – 5.30 and 5.40 – 5.42; **the notes give only the basics of this day**: the carry-lookahead expansion, the adder-subtractor and flags, the BCD adder, the multiplier and the Gray converter are not in them)
**Time:** about 6 hours in total (the longest day so far)
**Companion:** `DE05_Conceptual_Questions.md`, 20 GATE-style conceptual questions with solutions
**Needs from earlier days:** D1 (two's complement, BCD, excess-3, Gray code, parity, overflow), D2 (XOR, XNOR, NAND as a universal gate), D3 (minimisation with don't-cares), D4 (transistor counts: why an XOR is expensive).

> **Why this day matters.** The plan's past-year list puts **one** question on this day, 2025 Q24 (1 mark): a full adder with an XOR gate on one input that turns out to be a **subtractor** when `Z = 1`. That is a small direct yield, but the syllabus names "arithmetic circuits, code converters" explicitly, the question hides a full-adder identity that you must be able to see through (§1.3), and the ideas of the day are used again: the carry chain of the ripple adder is the first real **critical path** (D8), and the adder-subtractor, the flags and the multiplier come back with the ALU in computer organisation (D12). The day is also where the most "formula-like" mistakes hide: the full-subtractor borrow, the carry flag after a subtraction (it is the **complement** of the borrow), and a ripple delay computed as `n` times a full-adder delay.

Every number in this note is recomputed by `tools/verify_de05.py`, with gate-level netlists written in `tools/arith_lib.py`: every adder, subtractor, comparator, multiplier and converter is tested on **all** inputs (or on all inputs of a smaller width plus random samples), the delays come from a longest-path analysis under an explicit delay model and are cross-checked by an event-driven simulation, the 28-transistor mirror adder is simulated with the switch-level simulator of D4, the NAND counts come from an exhaustive search, the flags are checked on all 65,536 pairs of 8-bit operands, and 2025 Q24 is solved by simulation and compared with the official key.

## How to use this note

| Step | What | Time |
|---|---|---|
| 1 | Read §1–§2 (half and full adder, subtractors). **Write `S` and `Cout` of the full adder in four forms from memory**; do the six input-tying identities of §1.3 with the table covered | 45 min |
| 2 | Read §3 (ripple-carry delay). Compute the 4-bit and 16-bit delays in **both** unit conventions and in the nanosecond model with the page covered | 35 min |
| 3 | Read §4–§5 (carry-lookahead, carry-select, carry-skip). Write the four expanded carries `C1`–`C4` without looking | 50 min |
| 4 | Read §6 (adder-subtractor, flags). Say which flag answers which comparison (§6.3) | 40 min |
| 5 | Read §7–§11 (BCD adder, comparators, multipliers, converters, parity) | 70 min |
| 6 | Do §12: the past-year question. Try it from the paper first | 15 min |
| 7 | Do §13 practice problems, then read §14 (mistakes) | 45 min |
| 8 | Take the **20 conceptual questions** (timed, then review the ones you missed) | 40 min |
| 9 | Copy §15 onto your Digital formula sheet | 10 min |

---

## 1. The half adder and the full adder

### 1.1 The half adder

A **half adder** adds two bits `A` and `B` and gives a sum bit and a carry bit:

```
S = A ⊕ B          C = A·B          (2C + S = A + B)
```

It is two gates (an XOR and an AND). It is called "half" because it has no carry **input**, so it cannot be chained.

### 1.2 The full adder

A **full adder** adds `A`, `B` and a carry-in `Cin`: **`2·Cout + S = A + B + Cin`**.

| `A` | `B` | `Cin` | `S` | `Cout` |
|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 |
| 0 | 0 | 1 | 1 | 0 |
| 0 | 1 | 0 | 1 | 0 |
| 0 | 1 | 1 | 0 | 1 |
| 1 | 0 | 0 | 1 | 0 |
| 1 | 0 | 1 | 0 | 1 |
| 1 | 1 | 0 | 0 | 1 |
| 1 | 1 | 1 | 1 | 1 |

Four facts to know (all checked on the eight rows):

- **`S = A ⊕ B ⊕ Cin`**: `S` is 1 exactly when an **odd** number of the three inputs is 1 (odd parity).
- **`Cout = AB + A·Cin + B·Cin`**: the **majority** function, 1 when at least two inputs are 1.
- With **generate `G = AB`** and **propagate `P = A ⊕ B`**: `Cout = G + P·Cin` (also `= G ⊕ P·Cin`). The same carry is a **multiplexer**: `Cout = (A ⊕ B) ? Cin : A`: if the two bits differ, the carry-in decides, otherwise `A` (which equals `B`) decides.
- `(Cout, S)` is the **binary number of ones** among `A`, `B`, `Cin`: the full adder is a "3-to-2 counter". It is also **self-dual**: complementing all three inputs complements both outputs.

![Half adder and full adder](figures/de05_adders.png)

**Building it from two half adders and an OR** (the circuit of Gate-O-Pedia p. 5.26): the first half adder gives `P = A ⊕ B` and `G = AB`; the second adds `P` and `Cin`, giving `S = P ⊕ Cin` and the second carry `P·Cin`; an OR gate combines the two carries: `Cout = G + P·Cin`. That is **5 gates** (2 XOR, 2 AND, 1 OR). A half adder is two gates; the full adder is not "two half adders" but **two half adders plus an OR**.

### 1.3 Tying the inputs of a full adder (how GATE disguises a circuit)

Wiring some inputs together, to each other, to a constant or to complements gives familiar functions (all six identities checked on every input):

| Wire the inputs as | `S` | `Cout` | So it is |
|---|---|---|---|
| `Cin = 0` | `A ⊕ B` | `A·B` | a half adder |
| `Cin = 1` | `(A ⊕ B)'` | `A + B` | XNOR and OR |
| `A = B = X`, `Cin = Y` | `Y` | `X` | the sum is `Y` and the carry is `X` |
| `A = X`, `B = X'`, `Cin = Y` | `Y'` | `Y` | the carry copies `Y`, the sum inverts it |
| `B = 0`, `Cin = 1` | `A'` | `A` | an inverter (and a copy) |
| `A = B = Cin = X` | `X` | `X` | both outputs copy `X` |

The row `Cin = 1` is the whole of 2025 Q24 (§12): with the other operand inverted by an XOR it computes `A + B' + 1`.

### 1.4 How many gates? NAND counts and transistor counts

I found by **exhaustive search** over circuits of two-input NAND gates (a gate may use one signal twice):

| Function | Minimum number of NAND2 gates |
|---|---|
| AND | 2 |
| XOR | 4 |
| XNOR | 5 |
| half adder (sum and carry together) | **5** (4 are not enough; the XOR and the carry share one NAND) |
| full adder | **9** (the standard nine-NAND circuit, which I built and verified; I did not search for a smaller one) |

With a NAND2 at 4 transistors (D4), the nine-NAND adder costs 36 transistors. The **mirror adder** (a complex gate that computes the inverted carry, a second complex gate that uses that carry for the sum, and two output inverters) needs only **28**: 10 for the carry stage, 14 for the sum stage and 2 + 2 for the inverters. I simulated it at switch level with the D4 simulator: on all eight inputs `S` and `Cout` are full logic levels and correct.

### 1.5 The delay of a full adder

State the **delay model** in every timing answer; two are in use.

| Model | `S` | `Cout` | `Cin → S` | `Cin → Cout` |
|---|---|---|---|---|
| **Unit**: every gate is 1 delay, all inputs at time 0 | 2 | 3 | 1 | 2 |
| **Gate-O-Pedia p. 5.26**: XOR 2 ns, AND 1.5 ns, OR 1 ns | 4 ns | **4.5 ns** | 2 ns | 2.5 ns |

For `A`, `B` the carry path is XOR → AND → OR (3 gates; 2 + 1.5 + 1 = 4.5 ns), but for `Cin` it is only AND → OR (2 gates; 2.5 ns). **That difference between 3 and 2 is the whole story of the ripple adder.** The notes' answer to their example ("the propagation delay of the full adder") is **4.5 ns**, the slowest output.

---

## 2. Subtractors

### 2.1 Half and full subtractor

A subtractor computes `A − B − Bin`; the **borrow** `Bout = 1` means "I had to borrow 2": `A − B − Bin = D − 2·Bout`.

| | Difference | Borrow out |
|---|---|---|
| **Half subtractor** (`A − B`) | `D = A ⊕ B` | `Bout = A'·B` (1 only for `A = 0`, `B = 1`) |
| **Full subtractor** (`A − B − Bin`) | `D = A ⊕ B ⊕ Bin` | `Bout = A'B + A'·Bin + B·Bin = A'B + (A ⊕ B)'·Bin` |

Three things to keep straight (all checked on the eight rows):

- The difference bit is **identical to the adder's sum**: `D = A ⊕ B ⊕ Bin`. Only the borrow differs.
- The borrow is **not** the adder carry `AB + A·Cin + B·Cin`. It is the **majority of `(A', B, Bin)`**: the carry output of a full adder fed with `A` complemented. The sum output of that adder is then `D'`.
- Built from two half subtractors and an OR it is **7 gates** (2 XOR, 2 NOT, 2 AND, 1 OR), against 5 for the full adder: the two extra gates are the inverters.

### 2.2 Subtracting with an adder

Two's complement gives `−B = B' + 1`, so

```
A − B = A + B' + 1
```

Add the bitwise complement of `B` with a carry-in of 1. The **carry out** of this addition is the **complement of the borrow**: it is 1 exactly when **`A ≥ B`** (no borrow). I checked both statements for all 256 pairs of 4-bit operands. Example, 4 bits, `6 − 7`: `0110 + 1000 + 1 = 1111`, carry out 0 (a borrow occurred); `1111` is `−1` in two's complement, which is correct.

---

## 3. The ripple-carry adder

Chain `n` full adders: the carry out of stage `i` is the carry in of stage `i + 1`. Each stage has `C_{i+1} = G_i + P_i·C_i` and `S_i = P_i ⊕ C_i`. It is the smallest adder (`n` full adders, 5 gates each in the 5-gate version) and the slowest, because stage `i` must wait for the carry of stage `i − 1`.

![A 4-bit ripple-carry adder](figures/de05_ripple_chain.png)

### 3.1 The delay: three answers, all correct under their own rules

The worst path starts at an input of stage 0 and follows the carry through every stage. I computed the delays by longest-path analysis of the netlist.

| Model | Last sum bit | Carry out | `n = 4` | `n = 8` | `n = 16` | `n = 32` |
|---|---|---|---|---|---|---|
| Unit gates, **full adder in stage 0** | `2n` | `2n + 1` | 9 | 17 | 33 | 65 |
| Unit gates, **half adder in stage 0** (`Cin = 0`) | `2n − 2` | `2n − 1` | 7 | 15 | 31 | 63 |
| Gate-O-Pedia ns model (XOR 2, AND 1.5, OR 1 ns) | `1.5 + 2.5n` | `2 + 2.5n` (`= 4.5 + 2.5(n − 1)`) | 12 ns | 22 ns | **42 ns** | 82 ns |

(In the unit rows the "n = 4" column is the time at which **all** outputs are valid, i.e. the carry out; the last sum bit is one gate earlier. In the ns row the last sum bit is 0.5 ns earlier than the carry out: 11.5, 21.5, 41.5 ns.)

Reading the table:

- The first stage costs the full 3 gates (4.5 ns) from `A` and `B`; every further stage adds only the **carry path `Cin → Cout`: 2 gates (2.5 ns)**. That is why the 4-bit delay is `4.5 + 3 × 2.5 = 12` ns and **not** `4 × 4.5 = 18` ns, the most common wrong answer.
- Wikipedia uses **both** unit conventions: "3 + 31 × 2 = 65 gate delays" for 32 bits (full adder first) on the Adder page, and "16 × 2 − 1 = 31" for 16 bits (half adder first) on the carry-lookahead page. They are not in conflict.
- The sum bit of the last stage is ready only one XOR after its carry: `S_{n−1} = P_{n−1} ⊕ C_{n−1}`.

### 3.2 Worst case against typical

The longest path is a **real** path for the ripple adder: an event-driven simulation (transport delays) over **all** input changes of 2-bit and 3-bit adders gives a slowest settling time of exactly `2n + 1`. But it needs a rare input change. For the 4-bit adder, 6,000 random input changes settle on average after only **4.67** gate delays, against the worst case of 9.

![A carry rippling through a 4-bit adder](figures/de05_ripple_waves.png)

The figure follows `A = 1111`, `B = 0000`, `Cin` going 0 → 1: the carries `C1`–`C4` rise at times 2, 4, 6, 8 (two gate delays per stage) and the sums `S0`–`S3` fall at 1, 3, 5, 7, each net making a single clean transition. Starting from `A = 1111`, `B = 0000`, `Cin = 0`, a single input change moves `C4` at these times:

| Change | `Cin` 0 → 1 | `B0` 0 → 1 | `B1` 0 → 1 | `B2` 0 → 1 | `B3` 0 → 1 | `A3` 1 → 0 or `A0` 1 → 0 |
|---|---|---|---|---|---|---|
| `C4` settles at | 8 | 8 | 6 | 4 | 2 | never changes |

The slowest change of all (9, not 8) enters through `A0` or `B0` of stage 0, which costs 3 gates to the first carry, not the 2 of the `Cin` path. **A fast adder must shorten this chain**, which is what §4 and §5 do.

---

## 4. The carry-lookahead adder

### 4.1 Generate and propagate

Look at one bit position `i` (inputs `A_i`, `B_i`, carry-in `C_i`):

- **Generate** `G_i = A_i·B_i`: this bit makes a carry **by itself**, whatever `C_i` is.
- **Propagate** `P_i = A_i ⊕ B_i`: this bit **passes** an incoming carry on (it adds to 1, so a carry-in of 1 gives a carry-out of 1).

```
C_{i+1} = G_i + P_i·C_i            S_i = P_i ⊕ C_i
```

With the XOR propagate, `G_i` and `P_i` are **never 1 together** (a bit generates, propagates or kills; I checked it). Expanding the recurrence gives every carry as a **two-level AND-OR** function of `G`, `P` and `C0` only, with no dependence on the other carries:

```
C1 = G0 + P0·C0
C2 = G1 + P1·G0 + P1·P0·C0
C3 = G2 + P2·G1 + P2·P1·G0 + P2·P1·P0·C0
C4 = G3 + P3·G2 + P3·P2·G1 + P3·P2·P1·G0 + P3·P2·P1·P0·C0
```

`C4` is a sum of **5 products with `1 + 2 + 3 + 4 + 5 = 15` literals**; the widest AND and the widest OR gates have 5 inputs. I verified the four equations on all 512 inputs of a 4-bit adder.

**Which propagate?** The carries come out right with `P = A + B` (OR) as well, because `G` covers the case `A = B = 1`. But the sum `S = P ⊕ C` is wrong with the OR propagate (first failure: `A = 0001`, `B = 0001`, `Cin = 0`, where `P0 = 1` gives `S0 = 1` instead of 0). Gate-O-Pedia and KFUPM use the XOR; the LSU notes use `p = a + b` **and** compute the sum as the three-input `a ⊕ b ⊕ c`, which is also correct.

![A 4-bit carry-lookahead adder](figures/de05_cla4.png)

### 4.2 Delay and cost of the 4-bit adder

Unit gate delays: all `P` and `G` at **1**; every carry `C1`–`C4` at **3** (AND, then OR); the sums at **4** (`S0` needs only `C0`, so it is ready at 2). The whole adder is valid after **4** gate delays, against **9** for the 4-bit ripple adder. **The price is hardware: 26 gates** (8 XOR, 14 AND, 4 OR) **against 20**. In the delay model of the LSU notes (XOR 2 units, every other gate 1) their version of the adder (`p = a + b`, and the sum as a three-input XOR of `a`, `b` and the carry) takes **5** units, although the same netlist takes 4 in the unit model: always read which model a question uses.

**Worked example, `7 + 1` with `Cin = 0`:** `A = 0111`, `B = 0001`: `P = 0110`, `G = 0001`, so `C1 = G0 = 1`, `C2 = P1·C1 = 1`, `C3 = P2·C2 = 1`, `C4 = G3 + P3·C3 = 0`; `S = P ⊕ (C3 C2 C1 C0) = 0110 ⊕ 0111 = 1000`. Unsigned `7 + 1 = 8` is right with no carry out; as signed 4-bit numbers `V = C3 ⊕ C4 = 1`: the result `1000` reads as `−8`, an overflow (§6).

### 4.3 Why one level is not enough: the fan-in

A one-level `n`-bit lookahead adder has the same four-gate-delay structure for every `n`, but its carry `C_n` needs a product of `n + 1` terms, so the widest gate has **`n + 1` inputs: 5, 9 and 17 for `n = 4, 8, 16`**. Real gates have a limited fan-in, so large adders use **two levels**.

### 4.4 Two levels: block generate and propagate

Group the bits in blocks of 4 and give each block a **group propagate** `P* = P3·P2·P1·P0` and **group generate** `G* = G3 + P3·G2 + P3·P2·G1 + P3·P2·P1·G0`. The blocks behave like bits: `C_{in of block k+1} = G*_k + P*_k·C_{in of block k}`, and a **lookahead-carry unit (LCU)** computes all the block carries at once. For a 16-bit adder made of four 4-bit blocks and an LCU (unit gate delays):

- the carry out `C16` is ready at **5**;
- the carries into the four blocks are ready at 0, 4, 5 and 5 (block 1 needs only two terms);
- the sums of the four blocks are ready by 4, 7, 8, 8, so the **whole adder is ready after 8 gate delays** (Wikipedia: 8), against 33 (31 with a half adder first) for the ripple adder.

---

## 5. Carry-select and carry-skip adders, and the cost of speed

### 5.1 Carry-select

Compute each block **twice**, once assuming a carry-in of 0 and once a carry-in of 1, and let a **multiplexer** pick the right result as soon as the real carry arrives. The first block, whose carry-in is known, is an ordinary ripple adder. For 16 bits with 4-bit blocks: one ripple block and three select blocks (two ripple adders and five 2:1 multiplexers each). With a multiplexer counted as 2 units and every other gate as 1 unit the adder is ready at **15** = 9 (the first block) + 3 × 2 (three multiplexers). Wikipedia's count is the same structure: "four full adder delays plus three MUX delays". The cost is **about twice the adders**: 155 gates in my netlist (which does not simplify the constant carry-ins).

### 5.2 Carry-skip (carry-bypass)

If **every** bit of a block propagates (`P* = P3·P2·P1·P0 = 1`), the block's carry-in will come out unchanged, so a multiplexer **skips** the carry over the block. It adds almost no hardware, but the gain depends on the data: "speed improvement is only probabilistic" (Wikipedia). One consequence for timing analysis: the **longest topological path** of my 16-bit carry-skip netlist (4-bit blocks, multiplexer 2 units) is 41, but that path is a **false path**: a carry can ripple through all four stages of a block only if all four bits propagate, but then the block's skip multiplexer selects the bypass and the ripple path never reaches the output. For the all-propagate input `A = FFFF`, `B = 0001` the netlist settles at **21**. I did not search for the true worst case of this netlist, so I make no claim about it.

### 5.3 Comparison of the four 16-bit adders

![Speed and hardware of four 16-bit adders](figures/de05_adder_speed.png)

| 16-bit adder (my netlists) | Gates | Longest path | Widest AND/OR gate | Delay model |
|---|---|---|---|---|
| Ripple-carry | 80 | 33 | 2 inputs | every gate 1 |
| Carry-select, 4-bit blocks | 155 | 15 | 2 inputs | gate 1, 2:1 multiplexer 2 |
| Carry-lookahead, two levels (4-bit blocks and an LCU) | 154 | 8 | 5 inputs | every gate 1 |
| Carry-lookahead, one level | 200 | 4 | **17 inputs** | every gate 1 |

The gate counts and delays belong to **these netlists and models**, not to the adders in general (a wide gate counts as one gate here, so read the "widest gate" column too). What is general: **speed is bought with hardware**, and the one-level lookahead adder's 4 delays hide a 17-input gate.

---

## 6. The adder-subtractor and the flags `C`, `V`, `N`, `Z`

### 6.1 The circuit

Put an **XOR gate on every `B` input** and use the control `M` as the **carry-in** of the lowest stage:

```
Y_i = B_i ⊕ M          Cin = M
M = 0:  A + B          M = 1:  A + B' + 1 = A − B
```

![A 4-bit adder-subtractor with flags](figures/de05_addsub.png)

The 4-bit circuit is 4 XOR (on `B`) + 4 full adders + 1 XOR (for `V`): 13 XOR, 8 AND and 4 OR gates in my netlist. I verified the sum, the carry out and `V` on all 512 inputs.

### 6.2 The four flags

| Flag | Definition | Meaning |
|---|---|---|
| `C` | the carry out of the most significant stage, `C_n` | **unsigned** overflow after an addition; **no borrow** after a subtraction (`C = 1` means `A ≥ B`) |
| `V` | `C_{n−1} ⊕ C_n` (the carry into the sign position XOR the carry out) | **signed** (two's-complement) overflow |
| `N` | the sign bit of the result, `S_{n−1}` | sign of the result **if it did not overflow** |
| `Z` | `NOR` of all result bits | the result is zero |

The same four bits are read **as unsigned and as signed numbers**, so `C` and `V` answer different questions and are independent:

![The same bits read as unsigned and as signed](figures/de05_number_circle.png)

**Overflow rules** (Wikipedia, "Overflow flag", and verified on all 65,536 pairs of 8-bit operands): in an **addition** the signed result overflows when both operands have the **same sign and the result has the other sign**; it never overflows when the signs differ. In a **subtraction** `A − B` it overflows when the operands have **different signs and the result's sign differs from `A`'s**. Both rules agree with `V = C_{n−1} ⊕ C_n`.

Counts worth knowing: of the 256 ordered pairs of 4-bit numbers, **64 overflow** as signed additions (28 positive + positive, 36 negative + negative) and 120 give a carry out as unsigned additions; for 8 bits, 16,384 of the 65,536 pairs (25 %) overflow as signed additions.

### 6.3 Which flag answers which comparison (after `A − B`)

| Relation | Unsigned operands | Signed operands |
|---|---|---|
| `A = B` | `Z = 1` | `Z = 1` |
| `A ≥ B` | `C = 1` | `N ⊕ V = 0` |
| `A < B` | `C = 0` | `N ⊕ V = 1` |
| `A > B` | `C = 1` and `Z = 0` | `N ⊕ V = 0` and `Z = 0` |

I verified the unsigned column and `N ⊕ V` on all 65,536 pairs of 8-bit operands. **`N` alone is not the signed "less than" flag**: it is wrong exactly when `V = 1`, which happens for 16,384 of the 65,536 pairs. Two examples: `0x80 − 0x01` gives `(N, V) = (0, 1)` although `−128 < 1`, and `0x7F − 0xFF` gives `(N, V) = (1, 1)` although `127 > −1`.

---

## 7. The BCD adder and the excess-3 adder

### 7.1 BCD addition

Two BCD digits (0–9) and a carry-in add to **0–19** (`9 + 9 + 1`). A 4-bit binary adder gives the right digit if the sum is at most 9. Binary wraps at 16 but decimal at 10, and the six unused codes `1010`–`1111` are the difference: for sums **10 to 15** the four bits hold the sum itself (not a digit), and for **16 to 19** the adder has wrapped (carry out 1) but its four bits are `sum − 16` instead of `sum − 10`. In both cases the four bits are wrong by 6 modulo 16, so the cure is the same: **add `0110`** and take a decimal carry.

The detector is

```
K = CO + Z3·Z2 + Z3·Z1          (CO = carry out of the binary adder, Z = its 4-bit sum)
```

`Z3·Z2` is 1 for 12–15 and `Z3·Z1` for 10, 11, 14, 15, so together they flag 10–15, and `CO` flags 16–19. **`K` is the decimal carry out** and, applied as `0 K K 0`, it drives a second 4-bit adder that adds `0110` when `K = 1`.

![A one-digit BCD adder](figures/de05_bcd_adder.png)

What I verified, all 200 combinations of two digits and a carry-in:

- the digit and `K` are right in every case, and the correction is needed in **45 of the 100** cases with `Cin = 0` and **55 of the 100** with `Cin = 1`;
- the carry out of the **correcting** adder is 1 exactly when the binary sum is 10–15, and it is **never** 1 together with `CO`; it is not used, because `K = CO` OR (that carry);
- two digit adders in a chain add two-digit BCD numbers correctly on all 10,000 pairs.

**Example, `75 + 58`:** units `5 + 8 = 1101` (13: no carry out, but `Z3·Z2 = 1`), so `K = 1` and `1101 + 0110 = 1 0011`: digit 3, carry 1. Tens `7 + 5 + 1 = 1101`: again `K = 1`, `1101 + 0110 = 1 0011`: digit 3, carry 1. Result `1 0011 0011` = **133**.

### 7.2 Excess-3 addition

Excess-3 stores the digit `d` as `d + 3`. Adding two excess-3 digits in binary gives `d1 + d2 + 6`:

- if there is a **carry out** (the true sum is 10 or more), the four bits are `sum − 10`, which needs `+ 3` to become excess-3: **add `0011`**;
- if there is **no carry**, the four bits are `sum + 6` and must be `sum + 3`: **add `1101`** (`= −3` modulo 16).

Checked for all 200 digit pairs with carry-in. Excess-3 is **self-complementing**: the bitwise complement of the code of `d` is the code of `9 − d`, so the 9's complement is one row of inverters (BCD does not have this property). That is why it was used for decimal subtraction.

---

## 8. Magnitude comparators

**1 bit:** `A > B` is `A·B'`, `A = B` is the XNOR `A ⊙ B`, `A < B` is `A'·B`; exactly one is 1. Also `A ≥ B = A + B'` (the complement of `A'B`).

**4 bits:** let `x_i = A_i ⊙ B_i` (1 when the two bits are equal). Then

```
A = B :  x3·x2·x1·x0
A > B :  A3·B3' + x3·A2·B2' + x3·x2·A1·B1' + x3·x2·x1·A0·B0'
A < B :  A3'·B3 + x3·A2'·B2 + x3·x2·A1'·B1 + x3·x2·x1·A0'·B0
```

Reading: look at the most significant bit pair; if it differs, it decides; if it is equal, look at the next one. (I verified Wikipedia's expression for `A > B` on all 256 pairs.) The equality alone costs **7 gates**: 4 XNOR and a tree of 3 two-input ANDs.

![A 4-bit comparator and a two-stage cascade](figures/de05_comparator.png)

**Cascading** (7485 style): each stage has three **cascade inputs** `I(A>B)`, `I(A=B)`, `I(A<B)` that decide the output **only when its own four bit pairs are equal**. The lowest stage must be fed `I(A>B) = 0`, `I(A=B) = 1`, `I(A<B) = 0`. If it is fed `(0, 0, 0)`, two **equal** 8-bit numbers produce **none** of the three outputs (all 256 equal pairs, checked). A comparison can also be made by subtracting (§6.3).

---

## 9. Multipliers

An unsigned multiplication is **shift and add**: the multiplicand `A` is ANDed with each multiplier bit `B_j` to give a **partial product row** (`A` or 0), shifted left by `j`, and the rows are added.

**Example, `13 × 11`** (`1101 × 1011`): the rows are `13`, `26`, `0` (the bit `B2` is 0) and `104`, which add to `143 = 1000 1111`.

An **array multiplier** is that picture wired in hardware. For an `M`-bit multiplicand and an `N`-bit multiplier (the arrangement of my netlist):

| Part | Count |
|---|---|
| AND gates for the partial products | `N·M` |
| half adders | `N` |
| full adders | `N·M − N − M` |

![A 4 × 4 array multiplier](figures/de05_array_multiplier.png)

- **Why the full-adder count is fixed:** the array starts with `N·M` partial-product bits and ends with `N + M` product bits; a full adder takes in 3 bits and returns 2 (it removes one bit), a half adder takes in 2 and returns 2 (it removes none). So **any** array made only of full and half adders has exactly `N·M − N − M` full adders; the half-adder count depends on the arrangement. (I checked the counts for all `M`, `N` from 2 to 8.)
- **4 × 4:** 16 partial-product ANDs, 8 full adders, 4 half adders: **64 gates** (36 AND, 20 XOR, 8 OR, since `16 + 4 × 2 + 8 × 5 = 64`).
- **Delay:** the longest path of this arrangement is **16** unit gate delays for 4 × 4 and `6n − 8` for an `n × n` array (`n = 3 … 12`): it grows **linearly** with the width.
- **Product width:** an `n × n` multiplier needs **`2n` bits**, unsigned (`(2^n − 1)² ≥ 2^{2n−1}`) **and** two's complement (`(−2^{n−1})² = 2^{2n−2}` does not fit in `2n − 1` signed bits; brute force for `n = 2 … 8`).

(Booth, Wallace-tree and signed array multipliers are **not** covered here.)

---

## 10. Code converters

### 10.1 Binary and Gray

```
binary → Gray :  g_{n−1} = b_{n−1},   g_i = b_i ⊕ b_{i+1}     (n − 1 XOR gates, depth 1)
Gray → binary :  b_{n−1} = g_{n−1},   b_i = b_{i+1} ⊕ g_i     (n − 1 XOR gates in a chain, depth n − 1)
```

The first Gray codes are `000, 001, 011, 010, 110, 111, 101, 100`: successive codes (and the last and the first) differ in **one** bit. `g = b ⊕ (b shifted right by one)`. Binary → Gray is **one XOR per bit, all in parallel**; Gray → binary is a **chain** because `b_i` is the XOR of **all** the Gray bits from `g_i` upwards. Computing every `b_i` from its own balanced XOR tree needs `n(n − 1)/2` gates and depth `⌈log₂ n⌉` (e.g. 28 gates and depth 3 for `n = 8`, against 7 gates and depth 7 for the chain).

![Binary to Gray and Gray to binary](figures/de05_gray.png)

**Examples:** `10110101` → Gray `11101111`; Gray `11011010` → binary `10010011` (= 147).

### 10.2 Binary (0–15) to BCD

For a 4-bit binary `A B C D` (`A` is the MSB) the BCD result is a tens digit `B4` (0 or 1) and a units digit `B3 B2 B1 B0`. The minimised equations of Gate-O-Pedia p. 5.41 are

```
B4 = AB + AC       B3 = AB'C'       B2 = A'B + BC       B1 = A'C + ABC'       B0 = D
```

I reproduced the table of p. 5.40 with them for all 16 inputs, and the Quine–McCluskey minimiser of D3 gives the same single minimal cover for each of `B4`, `B3`, `B2`, `B1`. `B0 = D` because `n` and `n − 10` have the same parity. Example: `1111` (15) gives `B4 B3 B2 B1 B0 = 1 0101`.

### 10.3 BCD and excess-3

BCD → excess-3 is "add 3". With the don't-cares 10–15 (the inputs `A B C D`, the outputs `W X Y Z`):

```
W = A + BC + BD     X = B'C + B'D + BC'D'     Y = CD + C'D'     Z = D'
```

Excess-3 → BCD is "subtract 3". With the don't-cares 0, 1, 2, 13, 14, 15 (the inputs `W X Y Z`, the outputs `A B C D`):

```
A = WX + WYZ     B = X'Y' + X'Z' + XYZ     C = YZ' + Y'Z     D = Z'
```

I checked both sets on all ten valid codes, and the minimiser returns exactly these single minimal covers. With a 4-bit adder the same conversions are "add `0011`" and "add `1101`" (discard the carry).

---

## 11. Parity generators and checkers

An **even-parity bit** makes the total number of ones even: it is the XOR of the data bits, **`P = D_{n−1} ⊕ … ⊕ D_0`** (Gate-O-Pedia p. 5.42 writes `P = A ⊕ B ⊕ C ⊕ D` for four bits; the **odd**-parity bit is its complement). The receiver XORs all `n + 1` received bits: **1 means an error**.

- **Cost:** `n − 1` two-input XOR gates, either as a **balanced tree** (depth `⌈log₂ n⌉`, 3 for 8 bits) or as a **chain** (depth `n − 1`, 7 for 8 bits). I checked `n = 2 … 16`.
- **Power:** one parity bit detects **any odd number** of flipped bits and misses any even number; it cannot say **which** bit flipped, so it cannot correct.
- **Example, 4 data bits + an even-parity bit:** of the 31 nonzero error patterns on the 5-bit word, **16** are detected (by the number of flipped bits 1, 2, 3, 4, 5: 5, 0, 10, 0, 1) and **15** are not (those with 2 or 4 flipped bits).

![A parity generator: tree against chain](figures/de05_parity.png)

---

## 12. The past-year question (2025 Q24)

**2025 Q24 (1 mark).** A full adder and an XOR gate form a circuit with inputs `X`, `Y`, `Z` and a 2-bit output `F`. `X` goes to one data input of the full adder; `Y` and `Z` go to the XOR gate, whose output goes to the other data input; `Z` also drives the carry-in. If `Z = 1`, the circuit functions as ______ with `X` and `Y` as inputs. (A) an adder (B) a subtractor (C) a multiplier (D) a binary-to-Gray converter.

**Solution.** With `Z = 1`: the XOR gives `Y ⊕ 1 = Y'` and the carry-in is 1, so the full adder computes `X + Y' + 1`, which is **`X − Y`** in two's complement (§2.2). The outputs: `S = X ⊕ Y' ⊕ 1 = X ⊕ Y` (the **difference**) and `Cout = X + Y' = (X'Y)'` (the **complement of the borrow** `X'Y`). So it is a half subtractor with an inverted borrow. As a 2-bit number `F = {Cout, S}`:

| `X Y` | 00 | 01 | 10 | 11 |
|---|---|---|---|---|
| `F` for `Z = 1` | 10 | 01 | 11 | 10 |

which equals `X − Y + 2` (the 2 is the weight of the carry). The other options fail: for **`Z = 0`** the circuit is an **adder** (`S = X ⊕ Y`, `Cout = XY`), so (A) describes the wrong value of `Z`; a multiplier would give `F = XY` (1 only for `XY = 11`); a binary-to-Gray converter would give `F = 2X + (X ⊕ Y)`, which is `00` for `XY = 00`, not `10`. **Answer: (B) a subtractor**, and the official key says **B**.

(Variant for practice: with the XOR on `X` instead of `Y`, `Z = 1` gives `F = Y − X + 2`: it subtracts the other way round.)

**Reading tip.** Questions of this kind are solved by writing `S` and `Cout` for the two values of the control input and recognising each as a known circuit; the tying table of §1.3 and the `A + B' + 1` rule are all you need.

---

## 13. Practice (answers at the end of this section)

**P1 · Ripple delay.** A 16-bit ripple-carry adder is built from full adders made of two half adders and an OR gate. XOR 2 ns, AND 1.5 ns, OR 1 ns. Find the time at which (a) the carry out and (b) the last sum bit are valid. (c) In the unit-delay model, with a full adder in stage 0, how many gate delays?

**P2 · Flags.** Give the result and the flags `C`, `V`, `N`, `Z` of 8-bit (a) `0x7A + 0x3C`, (b) `0x50 − 0xB0`, (c) `0x80 − 0x01`, computed as an adder-subtractor does (subtraction as `A + B' + 1`). In (b) say whether `A < B` as unsigned and as signed numbers.

**P3 · BCD.** Add `487` and `659` in BCD, digit by digit. For each digit give the binary sum before the correction, `K` and the corrected digit.

**P4 · Carry-lookahead.** For `A = 1011`, `B = 0110`, `Cin = 1` give `P`, `G`, `C1`–`C4` and the sum. How many gate delays does the 4-bit lookahead adder need (unit model)?

**P5 · Multiplier.** (a) Count the AND gates, half adders and full adders of a 4 × 4 array multiplier. (b) Write the partial-product rows and the product of `13 × 11`. (c) How many bits does the product of two 8-bit unsigned numbers need?

**P6 · Gray and parity.** (a) Convert `10110101` to Gray. (b) Convert the Gray number `11011010` to binary. (c) Give the even-parity bit of `1011001` and of `1011101`; of the received 8-bit words `10110100` and `10110110`, which does an even-parity checker flag?

<details>
<summary><b>Answers</b></summary>

- **P1:** (a) the first stage costs `4.5 ns`, each of the other 15 adds `2.5 ns` (AND 1.5 + OR 1): **carry out at `4.5 + 15 × 2.5 = 42 ns`**. (b) the last sum bit is one XOR after `C15`, which is at `39.5 ns`: **41.5 ns**. (`16 × 4.5 = 72 ns` is the wrong answer.) (c) **33** gate delays (`2n + 1`); with a half adder in stage 0 it would be 31.
- **P2:** (a) `0x7A + 0x3C = 0xB6`: **`C = 0`, `V = 1`, `N = 1`, `Z = 0`** (122 + 60 = 182 does not fit in 8 signed bits: two positives gave a "negative"). (b) `0x50 + 0x4F + 1 = 0xA0`: **`C = 0`, `V = 1`, `N = 1`, `Z = 0`**. Unsigned, `C = 0` means a borrow: `80 < 176`, so **`A < B`**. Signed, `N ⊕ V = 0`: `A ≥ B` (`80 ≥ −80`); the subtraction overflowed (`80 − (−80) = 160`), so the two readings of the same bits disagree. (c) `0x80 + 0xFE + 1 = 0x17F`: result **`0x7F`**, **`C = 1`, `V = 1`, `N = 0`, `Z = 0`**: unsigned `128 − 1 = 127` is right (no borrow); signed `−128 − 1` overflows, and `N ⊕ V = 1` correctly says `−128 < 1`.
- **P3:** units `7 + 9 = 16 = 1 0000`: `CO = 1`, `K = 1`, `0000 + 0110 = 0110`: **digit 6**, carry 1. Tens `8 + 5 + 1 = 14 = 0 1110`: `Z3·Z2 = 1`, `K = 1`, `1110 + 0110 = 1 0100`: **digit 4**, carry 1. Hundreds `4 + 6 + 1 = 11 = 0 1011`: `Z3·Z1 = 1`, `K = 1`, `1011 + 0110 = 1 0001`: **digit 1**, carry 1 into the thousands. **1146** (`= 487 + 659`).
- **P4:** `P = A ⊕ B = 1101`, `G = A·B = 0010`. With `C0 = 1`: `C1 = G0 + P0·C0 = 1`, `C2 = G1 + P1·C1 = 1`, `C3 = G2 + P2·C2 = 1`, `C4 = G3 + P3·C3 = 1`. `S = P ⊕ (C3 C2 C1 C0) = 1101 ⊕ 1111 = 0010`, with `C4 = 1`: `11 + 6 + 1 = 18 = 1 0010`. The 4-bit lookahead adder needs **4** gate delays (`P`, `G` at 1; carries at 3; sums at 4).
- **P5:** (a) **16 AND** gates for the partial products, **4 half adders** and **8 full adders** (`N·M − N − M = 8`); 64 gates in all. (b) the rows are `13`, `26`, `0`, `104` (the bit `B2` of 11 is 0), and **`13 × 11 = 143 = 1000 1111`**. (c) **16 bits** (`255 × 255 = 65,025` needs 16 bits).
- **P6:** (a) `g7 = 1`, then `b6⊕b7 = 1`, `b5⊕b6 = 1`, `b4⊕b5 = 0`, `b3⊕b4 = 1`, `b2⊕b3 = 1`, `b1⊕b2 = 1`, `b0⊕b1 = 1`: **`11101111`**. (b) `b7 = 1`, `b6 = 1 ⊕ 1 = 0`, `b5 = 0 ⊕ 0 = 0`, `b4 = 0 ⊕ 1 = 1`, `b3 = 1 ⊕ 1 = 0`, `b2 = 0 ⊕ 0 = 0`, `b1 = 0 ⊕ 1 = 1`, `b0 = 1 ⊕ 0 = 1`: **`10010011` = 147**. (c) `1011001` has four ones, so the even-parity bit is **0**; `1011101` has five, so it is **1**. The received word `10110100` has four ones (even: accepted); **`10110110`** has five (odd: **flagged**).
</details>

---

## 14. The mistakes that cost marks (checklist)

1. **Writing the full-subtractor borrow as the adder carry.** `Bout = A'B + A'·Bin + B·Bin`: the first operand is **complemented**. The difference `D = A ⊕ B ⊕ Bin` is the same as the sum.
2. **Reading the carry out of `A + B' + 1` as a borrow.** `C = 1` means **no borrow** (`A ≥ B`); `C = 0` means a borrow (`A < B`).
3. **The ripple delay as `n` times a full-adder delay.** Only stage 0 costs the full 4.5 ns (3 gates); every other stage adds the carry path 2.5 ns (2 gates). `4 × 4.5 = 18 ns` is wrong for 4 bits (the answer is 12 ns).
4. **Mixing delay conventions.** `2n + 1` (full adder first), `2n − 1` (half adder first) and the ns model all appear; **say which one you use**, and use the model the question gives.
5. **The OR propagate in `S = P ⊕ C`.** With `P = A + B` the carries are right but the sum is not (`A = B = 0001`).
6. **"The lookahead adder's delay does not depend on `n`."** In one level the gates grow to `n + 1` inputs; real adders use two levels (8 gate delays for 16 bits) and still cost more gates than the ripple adder.
7. **`V` is not the carry out.** `V = C_{n−1} ⊕ C_n`; use **`C` for unsigned** numbers and **`V` for signed** numbers; `N` alone is not "less than" (it is wrong whenever `V = 1`).
8. **Signed overflow can never happen when the operands have different signs (addition)**, or the same sign (subtraction).
9. **BCD adder: forgetting the `CO` term in `K`** (sums 16–19) or adding `1010` instead of `0110`. The decimal carry is **`K`**, not the carry of the correcting adder.
10. **Excess-3 adder: the wrong correction.** Carry out: add `0011`; no carry out: add `1101`.
11. **Cascading comparators with the equality input at 0.** The lowest stage needs `I(A=B) = 1`, otherwise equal numbers give no output.
12. **The multiplier:** the product needs `2n` bits; the full-adder count `N·M − N − M` is fixed but the half-adder count is not; the delay grows with the width.
13. **Gray code:** `g_{n−1} = b_{n−1}` (no XOR for the MSB); binary → Gray is parallel, Gray → binary is a chain (or `n(n − 1)/2` gates); the first Gray codes are `000 001 011 010 110 111 101 100`.
14. **Parity:** one parity bit detects an **odd** number of errors only and cannot locate them; `n − 1` XOR gates, tree depth `⌈log₂ n⌉`.
15. **NAND counts:** XOR 4, XNOR 5, half adder 5 (not 4), full adder 9.

---

## 15. One-page formula sheet (copy this)

```
FULL ADDER    S = A ^ B ^ Cin (odd parity of the inputs);  Cout = AB + A Cin + B Cin (majority) = G + P Cin = (A^B ? Cin : A).   G = AB, P = A ^ B.   (Cout,S) = number of ones.
              5 gates = 2 half adders + OR.   NAND2 counts: AND 2, XOR 4, XNOR 5, half adder 5, full adder 9.   Mirror adder 28 transistors.
              Tying: Cin = 0 half adder;  Cin = 1: S = XNOR, Cout = A + B;  A = B = X, Cin = Y: S = Y, Cout = X;  A = X, B = X', Cin = Y: S = Y', Cout = Y.
SUBTRACTOR    HS: D = A ^ B, Bout = A'B.   FS: D = A ^ B ^ Bin, Bout = A'B + A'Bin + B Bin = majority(A', B, Bin).   7 gates from 2 HS + OR.   A - B = A + B' + 1; carry out = 1 iff A >= B.
RIPPLE        unit gates (full adder first): last sum 2n, carry out 2n + 1 (4: 9, 8: 17, 16: 33, 32: 65).  Half adder first: 2n - 2, 2n - 1 (16: 31).
              ns model XOR 2, AND 1.5, OR 1: carry out 4.5 + 2.5 (n - 1) (4 bit 12 ns, 16 bit 42 ns), NOT n x 4.5.   Worst case needs a rare input change (4-bit random average 4.67 against 9).
LOOKAHEAD     G = AB, P = A^B (XOR needed for S = P ^ C).  C_{i+1} = G_i + P_i C_i.   C4 = G3 + P3G2 + P3P2G1 + P3P2P1G0 + P3P2P1P0 C0 (5 terms, 15 literals).
              4-bit: P, G at 1, carries at 3, sums at 4 (ripple 9); 26 gates against 20.   One level needs (n+1)-input gates.   16 bit, two levels: 8 delays (ripple 33 or 31).
SPEED-UP      16 bit (my netlists): ripple 80 gates / 33;  carry-select 155 / 15 (MUX 2);  CLA two levels 154 / 8, widest gate 5;  CLA one level 200 / 4, widest gate 17.
              Carry-select: two ripple blocks + MUX.   Carry-skip: block P* = P3P2P1P0 bypasses the block, data-dependent (topological longest path can be false).
ADD-SUB       Y = B ^ M, Cin = M.   C = carry out (unsigned overflow; NOT borrow after a subtraction).   V = C_{n-1} ^ C_n (signed overflow).   N = sign bit.   Z = NOR of the result.
              After A - B:  A = B: Z;  A >= B unsigned: C = 1;  A < B unsigned: C = 0;  A < B signed: N ^ V = 1.   N alone is wrong whenever V = 1.
              Add overflows if the operands have the same sign and the result the other; subtract if the operands differ in sign and the result differs from A.   4-bit: 64 of 256 pairs overflow.
BCD / EX-3    BCD digit adder: binary add, K = CO + Z3Z2 + Z3Z1, add 0110 when K = 1, K is the decimal carry.   Sums 0..19.   Excess-3: add; carry out: + 0011; no carry: + 1101.
              Excess-3 is self-complementing (9's complement = invert), BCD is not.
COMPARATOR    x_i = A_i xnor B_i.   A = B: x3x2x1x0.   A > B: A3B3' + x3 A2B2' + x3x2 A1B1' + x3x2x1 A0B0'.   Equality from 4 XNOR + 3 AND = 7 gates.   Cascade: lowest stage I(A=B) = 1.
MULTIPLIER    N x M array: N M ANDs, N half adders, N M - N - M full adders (FA count fixed, HA design-dependent).   4 x 4: 16 AND, 4 HA, 8 FA, 64 gates, longest path 16 (6n - 8).   Product: 2n bits.
GRAY          g_{n-1} = b_{n-1}, g_i = b_i ^ b_{i+1} (n - 1 XOR, depth 1).   b_{n-1} = g_{n-1}, b_i = b_{i+1} ^ g_i (chain, depth n - 1; or n(n-1)/2 XOR, depth log2 n).
BINARY -> BCD B4 = AB + AC, B3 = AB'C', B2 = A'B + BC, B1 = A'C + ABC', B0 = D.   BCD -> EX-3: W = A + BC + BD, X = B'C + B'D + BC'D', Y = CD + C'D', Z = D'.
              EX-3 -> BCD: A = WX + WYZ, B = X'Y' + X'Z' + XYZ, C = YZ' + Y'Z, D = Z'.
PARITY        even-parity bit = XOR of the data bits (odd parity: complement).   n - 1 XOR2, tree depth ceil(log2 n), chain n - 1.   Detects an ODD number of bit errors, cannot locate or correct.
              4 data + 1 parity: 16 of 31 error patterns detected (5, 0, 10, 0, 1 by weight 1..5).
```

---

## 16. Self-test before you move to D6

You are ready if you can, **without looking**:

- [ ] write `S` and `Cout` of the full adder in four forms and build it from two half adders and an OR (5 gates)
- [ ] say what a full adder becomes when `Cin = 0`, when `Cin = 1`, and when `A = B` (2025 Q24 is one of these)
- [ ] write the half and full subtractor equations and explain why the borrow is **not** the adder carry
- [ ] compute the delay of an `n`-bit ripple adder in the unit model (two conventions) **and** in the ns model, and avoid `n × 4.5`
- [ ] write `C1`–`C4` of a carry-lookahead adder from `G` and `P`, and say why the sum needs the XOR propagate
- [ ] compare ripple, carry-select, carry-skip and lookahead adders (speed, hardware, the fan-in problem)
- [ ] draw the adder-subtractor and say which of `C`, `V`, `N`, `Z` decides each comparison, signed and unsigned
- [ ] add two BCD digits with the `K` detector and the `0110` correction, and an excess-3 pair with `0011` or `1101`
- [ ] write the 4-bit comparator equations and cascade two stages correctly
- [ ] count the gates of an array multiplier and give the product width
- [ ] convert binary ↔ Gray and write the gate counts and depths
- [ ] explain what a single parity bit detects and misses
- [ ] score at least 17/20 on `DE05_Conceptual_Questions.md`

**D6 preview:** multiplexers, demultiplexers, decoders, encoders and priority encoders, and **implementing functions with MUXes, decoders, ROMs and PLAs** (five past-year questions). You have already met the 2:1 multiplexer three times: as the carry equation `Cout = (A ⊕ B) ? Cin : A`, in the carry-select adder and in the transmission-gate multiplexer of D4. D6 turns it into a general function generator.

---

## 17. Sources and further reading

**Pages read for this note.** The pages below were downloaded as text; several are slide decks whose figures are not in the extracted text, and the longer pages I read only in part, so I mark what was read and what was not. Every statement that matters was also checked in this repository.

- **Gate-O-Pedia notes** (`01_Notes/GateOPedia_EC_ShortNotes_PW_2022.pdf`), pp. 5.23 – 5.30 and 5.40 – 5.42. **Read as text, with the pictures re-read on the page images** where the text loses them (the solution of the delay example on p. 5.26: sum 4 ns, carry 4.5 ns; the minimised equations of p. 5.41). They cover the half and full adder with truth tables and K-map results, the half and full subtractor, one paragraph on the ripple ("parallel") adder, the carry-lookahead definitions (`G = AB`, `P = A ⊕ B`, `S = P ⊕ C`, `C_{n+1} = G + PC`) **without** the expanded carries, the 1-bit comparator, the 4-bit binary-to-BCD table and equations, and the even and odd parity generators. They do **not** contain the lookahead expansion and delays, carry-select and carry-skip, the adder-subtractor and flags, the BCD and excess-3 adders, the 4-bit comparator, multipliers, Gray code, or the excess-3 converters: those come from the sources below and from this repository's checks.
- [Wikipedia: Adder (electronics)](https://en.wikipedia.org/wiki/Adder_(electronics)). **Read in part** (the full-adder and ripple-carry sections): the two-half-adder construction, the critical path through both XOR gates, and "3 + 31 × 2 = 65 gate delays" for a 32-bit ripple adder. *Ripple-carry adder* is a redirect to this page (the two downloaded texts are identical).
- [Wikipedia: Carry-lookahead adder](https://en.wikipedia.org/wiki/Carry-lookahead_adder). **Read in part:** the group generate and propagate, the layered lookahead units, and the 16-bit adder made of four lookahead adders and one lookahead unit with **8** gate delays against **31** (`16 × 2 − 1`) for the ripple adder.
- [Wikipedia: Carry-select adder](https://en.wikipedia.org/wiki/Carry-select_adder), [Carry-skip adder](https://en.wikipedia.org/wiki/Carry-skip_adder), [Digital comparator](https://en.wikipedia.org/wiki/Digital_comparator), [Overflow flag](https://en.wikipedia.org/wiki/Overflow_flag) and [Subtractor](https://en.wikipedia.org/wiki/Subtractor). **Read in full** (short pages): the structure of the select adder ("four full adder delays plus three MUX delays" for 16 bits with 4-bit blocks), the skip adder ("speed improvement is only probabilistic"), the comparator equations (`x_i`, `A > B`, `A < B`), the overflow rules and the XOR of the carry into and out of the sign bit, and `A − B = A + B̄ + 1` with the subtractor equations.
- [Wikipedia: Binary multiplier](https://en.wikipedia.org/wiki/Binary_multiplier), [Gray code](https://en.wikipedia.org/wiki/Gray_code), [Parity bit](https://en.wikipedia.org/wiki/Parity_bit) and [Parity function](https://en.wikipedia.org/wiki/Parity_function). **Read in part, for definitions only:** partial products shifted and added; neighbouring Gray codes differ in one bit and the n-th Gray code is a shift and an XOR; a parity bit detects an odd number of bit errors and cannot correct. The numbers for these topics come from this repository's checks.
- **LSU EE 3755 lecture notes on carry-lookahead adders.** **Read as extracted text, in part:** the carry-lookahead cell, the model with `p = a + b`, and the two delay models (the "unrealistic" one with an XOR of 2 units, other gates 1). **KFUPM course notes on carry-lookahead adders** (a lesson with the same title). **Read as extracted text, in part:** `P_i = A_i ⊕ B_i`, `G_i = A_iB_i`, "whenever `P_i = 1`, `G_i = 0`", and the headings on the parallel adder-subtractor, the BCD adder and the multiplier. **UCSD CS 140, lecture 14** (slides by C.-K. Cheng). **Read as extracted text, in part:** the overview of adder types only.
- **The past-year question:** the 2025 paper (text and page image) and the official answer key in `02_Previous_Year_Papers/2025/` (Q24: **B**).

**Sources that did not work:** a multiplier lecture PDF from Iowa State (request rejected by the server) and a lookahead-adder PDF from UMD (403 Forbidden). Neither is used.

**Not on those pages, so derived here and verified in this repository** (`tools/verify_de05.py` with `tools/arith_lib.py`): every truth table, the six input-tying identities, the exhaustive NAND counts (AND 2, XOR 4, XNOR 5, half adder 5), the 28-transistor mirror adder at switch level, all the delay figures (unit models, the ns model, the LSU model, the event-driven worst case, the 4.67 average and the waveform times), the expanded carries and the OR-propagate failure, the 4-bit and two-level lookahead netlists and the fan-in growth, the carry-select and carry-skip netlists (including the false-path remark), the four-adder comparison table, the adder-subtractor netlist and the flag relations on all 65,536 8-bit pairs, the overflow counts, the BCD and excess-3 adders (all 200 digit cases and all 10,000 two-digit pairs), the comparator cascade, the array-multiplier counts and the `6n − 8` path length, the product-width argument, the Gray converters, the four converter equation sets (checked against the minimiser), the parity counts, and the solution of 2025 Q24 with its official answer.

**Limits.** All gate counts and delays belong to the **netlists and delay models stated** (the sources use different models: Wikipedia counts both `2n + 1` and `2n − 1`, the notes use nanoseconds, LSU makes the XOR 2 units); do not mix them. Carry-save and prefix adders, Booth and Wallace multipliers, signed array multipliers, division and floating point are **not covered**, and the real worst case of the carry-skip netlist was not determined. The 17-input gate of the one-level 16-bit lookahead adder is a model, not a realistic design.

**Recommended practice:** M. Morris Mano's *Digital Design* (the chapters on combinational logic and arithmetic circuits) and an NPTEL digital-circuits course for more adder and code-converter problems. I did **not** read those textbooks or courses for this note.
