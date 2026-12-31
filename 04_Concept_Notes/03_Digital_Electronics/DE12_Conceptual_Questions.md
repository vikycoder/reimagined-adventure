# Digital Day 12 — 20 Conceptual Questions (Semiconductor Memories and Computer Organization)

**Companion to:** `DE12_Memories_and_Computer_Organization.md` (read §1–§16 first)
**Time:** 50 minutes, pencil and paper. A calculator is fine (the GATE exam provides one); every number works out by hand. **Draw the address map, the stack, or the stage chart for every question that describes one.**
**Format:** GATE style. Each question tests **one idea**, and the wrong options are the mistakes students actually make.

| Type | How it works | Self-score |
|---|---|---|
| **MCQ** | exactly one correct option | 1 mark if right |
| **MSQ** | one or more correct options; **no partial credit** | 1 mark only if your set is exactly right |
| **NAT** | type a number, no options | 1 mark if right |

Unless a question says otherwise: `K = 1024`; address lines are named `A0` (least significant), `A1`, …; a chip with `c` address lines takes the **low** `c` lines of the CPU; when an instruction executes, the PC holds the address of the **next** instruction; an auto-decrement register is decremented **before** the access, by the size of the operand; for the subtraction `A - B`, computed as `A + B' + 1`, the flag `C = 1` means "no borrow", `N` is the sign bit of the result and `V` the signed overflow; the pipeline is the classic five-stage one (IF, ID, EX, MEM, WB) with separate instruction and data memories, a register file that is written in the first half and read in the second half of a cycle, and a cycle count that runs from the first fetch to the last write-back. `Q'` is the complement.

Every answer is re-checked by `tools/verify_de12.py`: the address lines, the decoder gates and the chip counts are computed, the partly decoded chips are found by **trying every CPU address** against the chip selects, the expanding opcodes are counted over **every instruction word**, the addressing modes, the stack, the ALU flags and the one-bus data path are run on small models, and the pipeline questions are answered by **two independent pipeline models**; the key below is parsed from this file and compared with the 20 answers computed there. Each answer was also derived by hand.

## What is in the set

| # | Type | Concept | Level | Review in the D12 note |
|---|---|---|---|---|
| 1 | NAT | The address lines of a 160K × 16 memory | Easy | §1 |
| 2 | NAT | The gates of a row decoder and a column decoder | Medium | §2 |
| 3 | MCQ | The chips and the decoder of a 128K × 16 memory | Medium | §3 |
| 4 | MSQ | A 2K chip with a partial decoder | Medium | §4 |
| 5 | NAT | The copies of a partly decoded 16K chip | Medium | §4 |
| 6 | MSQ | Which ROMs can be rewritten in place | Easy | §5 |
| 7 | MSQ | Facts about SRAM and DRAM | Medium | §6, §7, §8 |
| 8 | NAT | The refresh overhead of a DRAM | Medium | §7 |
| 9 | NAT | The address pins of a multiplexed DRAM | Easy | §7 |
| 10 | NAT | The largest immediate of a 24-bit format | Medium | §10 |
| 11 | NAT | The zero-address opcodes left by expanding opcodes | Hard | §10 |
| 12 | MCQ | Auto-decrement addressing | Medium | §11 |
| 13 | MCQ | A PC-relative branch | Medium | §11 |
| 14 | MCQ | A sequence of PUSH and POP | Medium | §12 |
| 15 | MSQ | The flags of an 8-bit subtraction | Hard | §13 |
| 16 | NAT | The control store saved by vertical micro-instructions | Hard | §15 |
| 17 | MCQ | A legal control step on a one-bus data path | Medium | §14 |
| 18 | NAT | The speed-up of an unbalanced pipeline | Medium | §16.3 |
| 19 | MCQ | The cycles of a program with a load-use hazard | Hard | §16.2 |
| 20 | NAT | The run time of a program from its CPI | Medium | §16.3 |

---

## Part A: Memory sizes, decoding, chips and partial decoding

### Q1 · NAT
A memory has **160K** words of 16 bits each. The number of address lines it needs is ______.

### Q2 · NAT
A `256K × 1` memory array is laid out as a square of 512 rows and 512 columns. The row address goes to a **row decoder** and the column address to a **column decoder**; each decoder has one AND gate for every one of its outputs. The total number of AND gates in the two decoders is ______.

### Q3 · MCQ
A `128K × 16` memory (the CPU has 17 address lines, `A16` to `A0`) is built from `16K × 4` chips. The number of chips, and the decoder that picks the row of chips, are

- (A) 32 chips; a 3-to-8 decoder driven by `A16, A15, A14`
- (B) 32 chips; a 5-to-32 decoder, with one output for each chip
- (C) 8 chips; a 3-to-8 decoder driven by `A16, A15, A14`
- (D) 16 chips; a 4-to-16 decoder

### Q4 · MSQ
A CPU has 16 address lines. A `2K × 8` chip is enabled by `A15 A14'` only (`A13`, `A12` and `A11` are not used by the decoder). Which of the following statements are true?

- (A) Each cell of the chip can be reached at eight different addresses.
- (B) The chip answers only to the addresses `8000H` to `87FFH`.
- (C) If a second `2K × 8` chip is enabled by `A15 A14' A13`, the two chips drive the data bus at the same time for the addresses `A000H` to `BFFFH`.
- (D) If the decoder also looked at `A13`, `A12` and `A11`, the chip would need more address lines of its own.

### Q5 · NAT
A CPU has 20 address lines. A `16K × 8` chip is enabled by `A19 A18' A17'` only (the lines `A16`, `A15` and `A14` are not used). Every location of the chip can be reached at ______ different addresses.

---

## Part B: ROM, SRAM and DRAM

### Q6 · MSQ
Which of the following can be erased **and** rewritten electrically while it stays on the circuit board?

- (A) PROM
- (B) EPROM
- (C) EEPROM
- (D) Flash memory

### Q7 · MSQ
Which of the following statements are true?

- (A) An SRAM cell keeps its bit as long as the power is on, without being refreshed.
- (B) Reading a DRAM cell destroys the bit stored in it, so the bit has to be written back.
- (C) A DRAM chip needs more address pins than an SRAM chip of the same capacity (one bit per address).
- (D) An SRAM is slower than a DRAM of the same capacity.

### Q8 · NAT
A DRAM has 4096 rows. Refreshing one row takes 60 ns, and every row must be refreshed once every 32 ms. The percentage of the time that the chip spends refreshing is ______ % (round off to three decimal places).

### Q9 · NAT
A DRAM stores `2^28` bits in a square array and takes the row address and then the column address on the **same** address pins. The number of address pins is ______.

---

## Part C: Instruction formats, addressing modes and the stack

### Q10 · NAT
An instruction word of a processor has 24 bits and the format *opcode, register, register, immediate* (two register fields). The processor has 50 instructions and 12 registers, and the immediate is a signed two's-complement number. The largest positive value of the immediate is ______.

### Q11 · NAT
A 16-bit instruction word has operand fields of 4 bits each, and expanding opcodes are used. The processor needs 12 three-address instructions, 40 two-address instructions and 100 one-address instructions. The number of zero-address instructions that can still be added is ______.

### Q12 · MCQ
Memory holds `M[996] = 58` and `M[1000] = 5` (4-byte items; addresses are in bytes). The register `R1` holds 1000. The instruction `LOAD R0, -(R1)` uses auto-decrement addressing. After it has executed, `R0` and `R1` hold

- (A) `R0 = 58`, `R1 = 996`
- (B) `R0 = 5`, `R1 = 996`
- (C) `R0 = 5`, `R1 = 1000`
- (D) `R0 = 58`, `R1 = 1000`

### Q13 · MCQ
Instructions are 4 bytes long. The instruction at address 2000 is a PC-relative branch with the offset −25. The offset counts **instructions** and is measured from the instruction after the branch. The branch target address is

- (A) 1900
- (B) 1904
- (C) 1975
- (D) 1979

### Q14 · MCQ
The registers `R1`, `R2` and `R3` hold 5, 7 and 9. The instructions `PUSH R1; PUSH R2; POP R3; PUSH R3; PUSH R1; POP R2; POP R1` are executed on an empty stack. Afterwards `R1`, `R2`, `R3` hold

- (A) 7, 5, 7
- (B) 5, 7, 9
- (C) 7, 5, 9
- (D) 5, 5, 7

---

## Part D: The ALU, the data path, the control unit and the pipeline

### Q15 · MSQ
An 8-bit ALU computes `A - B` for `A = 10H` and `B = F0H` as `A + B' + 1`. The flags are `N, Z, C` and `V`, with `C = 1` meaning "no borrow". Which of the following statements are true?

- (A) The result is `20H`, with `N = 0` and `V = 0`.
- (B) `C = 1`.
- (C) Taken as unsigned numbers, `A < B`.
- (D) Taken as signed numbers, `A < B`.

### Q16 · NAT
A micro-programmed control unit has 26 control signals. They fall into groups of mutually exclusive signals of sizes 10, 7, 5, 3 and 1. In a **vertical** micro-instruction each group has its own coded field, and a field can also say "no signal of this group"; a **horizontal** micro-instruction has one bit per signal. The control store has 1024 words. The number of bits that the vertical coding saves in the whole store, compared with the horizontal coding, is ______.

### Q17 · MCQ
The one-bus data path of the note has these rules: the bus carries **one** value at a time; a register can load from the bus only if some register drives it; the loads happen at the end of the step; and `MDR` has two sources, the bus (`MDRin`) and the memory (`Read`). Which of the following control steps is **legal**?

- (A) `R3out, R2out, Zin`
- (B) `R2out, R3in, Yin`
- (C) `Yin, Zin, Add`
- (D) `Read, MDRout, MDRin`

### Q18 · NAT
A processor has a five-stage pipeline with the stage delays 150, 100, 220, 180 and 90 ps. The pipeline registers add 20 ps to the clock period. Without the pipeline, an instruction takes the sum of the stage delays. For a very large number of instructions the speed-up of the pipeline is ______ (round off to three decimal places).

### Q19 · MCQ
The five-stage pipeline has **full forwarding**. The instructions `LW R1, 0(R2); LW R3, 4(R2); ADD R4, R1, R3; SUB R5, R4, R1; SW R5, 8(R2)` are executed. The number of clock cycles from the fetch of the first instruction to the write-back of the last one is

- (A) 9
- (B) 10
- (C) 11
- (D) 15

### Q20 · NAT
In a program 25 % of the instructions are loads, and 40 % of the loads are followed at once by an instruction that needs the loaded value (one bubble each, with forwarding). 20 % of the instructions are branches, 60 % of the branches are taken, and a taken branch costs 3 bubbles. Every other instruction takes one cycle, and the filling of the pipeline is ignored. At a clock frequency of 2.5 GHz, `10^9` instructions take ______ s (round off to three decimal places).

---

## Score yourself

<details>
<summary><b>Answer key (open after you finish all 20)</b></summary>

| Q | Answer | Q | Answer |
|---|---|---|---|
| 1 | 18 (range 18 to 18) | 11 | 4544 (range 4544 to 4544) |
| 2 | 1024 (range 1024 to 1024) | 12 | A |
| 3 | A | 13 | B |
| 4 | A, C | 14 | A |
| 5 | 8 (range 8 to 8) | 15 | A, C |
| 6 | C, D | 16 | 13312 (range 13312 to 13312) |
| 7 | A, B | 17 | B |
| 8 | 0.768 (range 0.767 to 0.769) | 18 | 3.083 (range 3.08 to 3.09) |
| 9 | 14 (range 14 to 14) | 19 | B |
| 10 | 511 (range 511 to 511) | 20 | 0.584 (range 0.58 to 0.59) |

**How to read your score**

| Score | What to do |
|---|---|
| 17–20 | You are ready for D13 (the digital revision and the mock test). |
| 13–16 | Re-read the "Review" section for each question you missed, then redo only those questions tomorrow. |
| 12 or less | Re-read §1–§16 of the D12 note, redo the practice problems P1–P6 and the five past-year questions with the solution covered, then retake this set after 24 hours. |

Keep a note of **why** each miss happened: a counting slip (address lines against locations, bits against words, the `- 1` in a last address), a decoder slip (the gates of a single decoder, the copies `2^k` of an ignored line, the conflict with a neighbouring chip), a memory slip (SRAM refresh, the destructive DRAM read, which ROM can be rewritten, the interval between row refreshes), a field slip (rounding a `log2` down, signed against unsigned, the multiplication at each level of an expanding opcode), an addressing slip (the PC of the next instruction, decrement before the access and by the operand size, the order of a stack), a flag slip (which way `C` points, `N xor V`), a bus slip (two drivers, a load from an idle bus) or a pipeline slip (`n + k - 1`, the slowest stage plus the overhead, the load-use bubble, the fractions in a CPI). Those are eight different habits, and each has its own cure in the note.

</details>

## Solutions

<details>
<summary><b>Q1 · The address lines of a 160K × 16 memory</b></summary>

**Answer: 18.**

`160K = 160 × 1024 = 163840` words. `2^17 = 131072` is too few and `2^18 = 262144` is enough, so the memory needs **18** address lines (`log2 163840 = 17.32`, rounded **up**). The width of 16 bits gives 16 data lines and does not enter. The wrong answers: 17 (rounding down, which names only 128K words) and 22 (counting the bits, `163840 × 16`, instead of the words).

*Review:* §1.
</details>

<details>
<summary><b>Q2 · The gates of a row decoder and a column decoder</b></summary>

**Answer: 1024.**

`256K = 2^18` cells, so the address has 18 lines: 9 for the row (512 rows) and 9 for the column (512 columns). Each decoder has one AND gate per output, so the two need `512 + 512 =` **1024** gates; a single 18-to-262144 decoder would need 262144. The wrong answers: 512 (only one of the two decoders) and 262144 (the single decoder).

*Review:* §2.
</details>

<details>
<summary><b>Q3 · The chips and the decoder of a 128K × 16 memory</b></summary>

**Answer: A.**

The memory is `128K / 16K = 8` chips deep and `16 / 4 = 4` chips wide: `8 × 4 =` **32 chips**. The chips use the low 14 lines (`16K = 2^14`); the other three of the 17 lines, `A16, A15, A14`, choose one of the 8 rows, so a **3-to-8 decoder** is enough, and each of its outputs enables the **four chips of a row together** (each gives 4 of the 16 data bits). The wrong options: (B) gives every chip its own select, but the chips of a row never work separately; (C) forgets the width (8 chips would be a `128K × 4` memory); (D) is wrong in both the count and the decoder.

*Review:* §3.
</details>

<details>
<summary><b>Q4 · A 2K chip with a partial decoder</b></summary>

**Answer: A, C.**

The chip has 11 address lines (`2K = 2^11`) and is enabled whenever `A15 = 1` and `A14 = 0`; the lines `A13, A12, A11` are ignored, so it answers in all of `8000H – BFFFH` (16K addresses), and each of its cells repeats `2^3 = 8` times. **(A) is true** (`2^(16 - 11 - 2) = 8`; I tried all 65536 addresses). **(B) is false**: `8000H – 87FFH` is only the first copy; the chip answers over the whole of `8000H – BFFFH`. **(C) is true**: the second chip is enabled when `A15 = 1, A14 = 0, A13 = 1`, which holds in `A000H – BFFFH`, and the first chip answers there as well, so two chips drive the bus together. **(D) is false**: decoding more lines changes the **select logic**; the chip keeps its own 11 lines (and with `A13`, `A12`, `A11` decoded it would answer only once, at `8000H – 87FFH`).

*Review:* §4.
</details>

<details>
<summary><b>Q5 · The copies of a partly decoded 16K chip</b></summary>

**Answer: 8.**

The chip has 14 address lines (`16K = 2^14`). Of the other six lines, `A19, A18, A17` are decoded and `A16, A15, A14` are ignored, so every cell appears `2^3 =` **8** times (`2^(20 - 14 - 3) = 8`; the select is true in a window of `2^17 = 128K` addresses and `128K / 16K = 8`; I tried all `2^20` addresses). The wrong answers: 3 (the number of ignored lines, not the number of copies) and 1 (full decoding).

*Review:* §4.
</details>

<details>
<summary><b>Q6 · Which ROMs can be rewritten in place</b></summary>

**Answer: C, D.**

**EEPROM** is erased and rewritten electrically (byte by byte) and **flash memory** is erased electrically (in blocks) and rewritten, so both can stay on the board. A **PROM** can be programmed only once, by blowing fuses. An **EPROM** is erased by **ultraviolet light** through a quartz window, which in practice means taking the chip out of the circuit.

*Review:* §5.
</details>

<details>
<summary><b>Q7 · Facts about SRAM and DRAM</b></summary>

**Answer: A, B.**

(A) is true: the two cross-coupled inverters restore the voltage all the time, so no refresh is needed. (B) is true: when the word line rises, the cell capacitor shares its charge with the bit line and loses its value, so the sense amplifier has to write the bit back after the read. (C) is false: for `2^24` bits the SRAM needs 24 address pins, the DRAM only 12 (plus the strobes RAS and CAS), because the row and the column share the pins. (D) is false: the SRAM is the **faster** memory (and the larger and more expensive one per bit).

*Review:* §6, §7, §8.
</details>

<details>
<summary><b>Q8 · The refresh overhead of a DRAM</b></summary>

**Answer: 0.768.**

All 4096 rows are refreshed once in 32 ms: `4096 × 60 ns = 245.76 µs`, and `245.76 µs / 32 ms = 0.00768 =` **0.768 %**. (The same through the interval: one row every `32 ms / 4096 = 7.8125 µs`, and `60 ns / 7.8125 µs = 0.768 %`.) The wrong answers: 7.68 % and 0.0768 % (a slip in the powers of ten: 60 ns is `0.06 µs`).

*Review:* §7.
</details>

<details>
<summary><b>Q9 · The address pins of a multiplexed DRAM</b></summary>

**Answer: 14.**

`2^28` bits need a 28-bit address, which is sent in two halves, the row address (14 bits) and then the column address (14 bits), on the **same 14 pins**. (The strobes RAS and CAS are control pins, not address pins.) The wrong answers: 28 (no multiplexing) and 15 (counting a strobe).

*Review:* §7.
</details>

<details>
<summary><b>Q10 · The largest immediate of a 24-bit format</b></summary>

**Answer: 511.**

The opcode: 50 instructions need `ceil(log2 50) = 6` bits (5 bits name only 32). Each register field: 12 registers need `ceil(log2 12) = 4` bits (`log2 12 = 3.58`), and there are two of them, 8 bits. The immediate gets `24 - 6 - 8 =` **10 bits**; as a signed number it runs from −512 to **+511**. The wrong answers: 1023 (an unsigned immediate, or a signed one with 11 bits) and 2047 (registers of 3 bits).

*Review:* §10.
</details>

<details>
<summary><b>Q11 · The zero-address opcodes left by expanding opcodes</b></summary>

**Answer: 4544.**

The three-address opcode field has `16 - 3 × 4 = 4` bits: 16 patterns, 12 used, **4 free**. Each free pattern is extended by a 4-bit field into 16 patterns of the two-address class: `4 × 16 = 64`, 40 used, **24 free**; then `24 × 16 = 384`, 100 used, **284 free**; each of these is extended once more: `284 × 16 =` **4544** zero-address instructions (I classified all 65536 words of the format and counted them). The wrong answer: 284 (stopping one level early, at the one-address class).

*Review:* §10.
</details>

<details>
<summary><b>Q12 · Auto-decrement addressing</b></summary>

**Answer: A.**

Auto-decrement subtracts **first**, and by the **size of the operand** (4 bytes): `R1 = 1000 - 4 = 996`, the effective address is 996 and `R0 = M[996] = 58`. The wrong options: (B) decrements **after** the access (reading at 1000), which is not the mode; (C) leaves `R1` unchanged and reads at 1000, which is register indirect addressing; (D) reads the right word but forgets to update `R1`.

*Review:* §11.
</details>

<details>
<summary><b>Q13 · A PC-relative branch</b></summary>

**Answer: B.**

When the branch executes, the PC holds the address of the **next** instruction, `2004`. The offset counts **instructions** of 4 bytes, so it is `-25 × 4 = -100` bytes: `2004 - 100 =` **1904**. The wrong options: (A) 1900 measures from the branch itself (`2000 - 100`); (C) 1975 and (D) 1979 forget that the offset counts instructions and subtract 25 bytes (from the branch, `2000 - 25`, and from the next instruction, `2004 - 25`).

*Review:* §11.
</details>

<details>
<summary><b>Q14 · A sequence of PUSH and POP</b></summary>

**Answer: A.**

Follow the stack, bottom first: `PUSH R1`: [5]; `PUSH R2`: [5, 7]; `POP R3`: `R3 = 7`, [5]; `PUSH R3`: [5, 7]; `PUSH R1`: [5, 7, 5]; `POP R2`: `R2 = 5`, [5, 7]; `POP R1`: `R1 = 7`, [5]. So `R1, R2, R3 = 7, 5, 7`, and one item (the 5) is left on the stack (I ran it). The wrong options: (B) is the starting state; (C) forgets that the first `POP` overwrote `R3`; (D) leaves `R1` unchanged.

*Review:* §12.
</details>

<details>
<summary><b>Q15 · The flags of an 8-bit subtraction</b></summary>

**Answer: A, C.**

`10H - F0H = 10H + 0FH + 1 = 20H`: the result is `0010 0000`, so `N = 0` and `Z = 0`. There is **no carry out** of the top bit, so `C = 0`, which means a **borrow** (`16 < 240` as unsigned numbers). As signed numbers `10H = +16` and `F0H = -16`, so `16 - (-16) = 32` fits in 8 bits and `V = 0`. **(A) is true. (B) is false** (`C = 0`). **(C) is true**: `C = 0` means `A < B` for unsigned numbers. **(D) is false**: as signed numbers `+16 > -16`, and `N xor V = 0` says so. The same two bytes are the smaller number or the larger one, depending on how you read them. (I checked the flags with the model, and the comparison rules on all 65536 pairs of 8-bit numbers.)

*Review:* §13.
</details>

<details>
<summary><b>Q16 · The control store saved by vertical micro-instructions</b></summary>

**Answer: 13312.**

Horizontal: one bit per signal, `10 + 7 + 5 + 3 + 1 = 26` bits. Vertical: a group of `k` exclusive signals needs `ceil(log2(k + 1))` bits (the `+ 1` is "none of this group"): the groups of 10, 7, 5, 3 and 1 need `4, 3, 3, 2` and `1` bits, **13 bits** in all. The saving is `26 - 13 = 13` bits per word, and `13 × 1024 =` **13312** bits for the whole store (26624 bits against 13312 bits). The wrong answers: 13 (the saving per word, not for the store) and 14336 (coding each group with `ceil(log2 k)` bits, which leaves no code for "none").

*Review:* §15.
</details>

<details>
<summary><b>Q17 · A legal control step on a one-bus data path</b></summary>

**Answer: B.**

(A) puts **two** drivers, `R3out` and `R2out`, on the bus. (B) has one driver, `R2out`, and two loads, `R3in` and `Yin`: any number of registers may load the same value at the end of the step, so it is legal. (C) loads `Y` and `Z` from a bus that **nobody drives**. (D) loads `MDR` from two sources at once, the memory (`Read`) and the bus (`MDRin`). (I ran the four steps on the model: only B is accepted.)

*Review:* §14.
</details>

<details>
<summary><b>Q18 · The speed-up of an unbalanced pipeline</b></summary>

**Answer: 3.083.**

The clock period is the slowest stage plus the register overhead: `220 + 20 = 240 ps`. Without the pipeline an instruction takes the sum, `150 + 100 + 220 + 180 + 90 = 740 ps` (no pipeline registers). For a very large number of instructions the speed-up is `740 / 240 =` **3.083**, well below the 5 of a perfect five-stage pipeline, because the stages are unbalanced and the registers cost time. The wrong answers: 5 (the number of stages) and 3.364 (forgetting the register overhead: `740 / 220`).

*Review:* §16.3.
</details>

<details>
<summary><b>Q19 · The cycles of a program with a load-use hazard</b></summary>

**Answer: B.**

Five instructions in five stages take `5 + 5 - 1 = 9` cycles when nothing stalls. With full forwarding the only stall is the **load-use bubble**: `ADD R4, R1, R3` needs `R3`, which the **instruction just before it** loads, and a loaded value exists only at the end of MEM, so the `ADD` waits one cycle. `R1` comes from a load two instructions earlier (no stall), the `SUB` gets `R4` from the `ADD` by forwarding, and the `SW` gets `R5` from the `SUB`. The total is `9 + 1 =` **10** cycles (both of my pipeline models give 10). The wrong options: (A) 9 ignores the load-use bubble; (C) 11 charges two bubbles; (D) 15 is the count **without forwarding**, which the question excludes (and without the split register file it would be 18).

*Review:* §16.2.
</details>

<details>
<summary><b>Q20 · The run time of a program from its CPI</b></summary>

**Answer: 0.584.**

`CPI = 1 + 0.25 × 0.4 × 1 + 0.20 × 0.6 × 3 = 1 + 0.10 + 0.36 = 1.46`. The time is `1.46 × 10^9 / (2.5 × 10^9) =` **0.584 s**. The wrong answers: 0.644 (treating every load as followed by a dependent instruction: `CPI = 1.61`) and 0.680 (treating every branch as taken: `CPI = 1.70`).

*Review:* §16.3.
</details>
