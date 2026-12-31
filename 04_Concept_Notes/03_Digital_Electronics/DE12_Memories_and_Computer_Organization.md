# Digital Day 12 — Semiconductor Memories and Computer Organization: Memory Sizes and Address Decoding, Chip Expansion, ROM, SRAM and DRAM, Instruction Formats and Addressing Modes, the Stack, the ALU and its Flags, the Data Path and the Control Unit, Instruction Pipelining

**Covers:** memory arrays: words, address lines and data lines, the capacity `2^n × m` bits, K and M as powers of two, hexadecimal address ranges (`last = first + size - 1`) · address decoding: one `n`-to-`2^n` decoder against a row decoder and a column decoder (gate counts) · memory expansion (chips side by side, chips one above the other, both) and memory maps with a decoder · **partial decoding**: aliases (copies `= 2^(lines ignored)`), holes and bus conflicts · the ROM family (mask ROM, PROM, EPROM, EEPROM, flash) and a ROM as a look-up table (a decoder plus an OR array) · the SRAM cell (two cross-coupled inverters, six transistors, **three states of which two are stable**, no refresh) · the DRAM cell (one transistor and one capacitor, charge sharing `C_s / (C_s + C_BL)`, the destructive read, refresh, row and column addresses on shared pins, RAS and CAS) · SRAM, DRAM and ROM compared · the instruction cycle (fetch, decode, execute; PC, MAR, MDR, IR, accumulator) · instruction formats (field widths round **up**, the immediate gets what is left), 3-, 2-, 1- and 0-address machines, expanding opcodes · ten addressing modes (immediate, direct, indirect, register, register indirect, indexed, base plus displacement, PC-relative, auto-increment, auto-decrement) · the stack (PUSH, POP, the stack pointer, postfix evaluation) · the ALU and its flags N, Z, C and V (C means "no borrow" after a subtraction; signed and unsigned comparisons) · a one-bus data path and its control steps · hardwired against micro-programmed control, horizontal against vertical micro-instructions and the size of a control store · **pipelining**: `n + k - 1` cycles, speed-up, data, control and structural hazards, forwarding, the load-use bubble, branch penalties, the clock set by the slowest stage, CPI · the five past-year questions 2020 Q19, 2021 Q12, 2021 Q32, 2024 Q27 and 2026 Q42 (**7 marks**)
**Matches:** D12 of `03_Study_Plans/Digital_Electronics_13_Day_Plan.md` (Gate-O-Pedia **pp. 10.1 – 10.20**, the short *Computer Organization* chapter: registers, instruction formats, addressing modes, CPI and MIPS, pipelining. **The handbook has nothing on ROM, SRAM or DRAM** (a keyword search of its whole text layer finds memory only in two remarks on decoders), so the memory sections of this note come from Wikipedia pages and from derivation here, all verified by script; §22 says which is which, and **where the handbook differs from this note** (its definition of latency, its MIPS without the `10^6`, a mode it lists but never describes))
**Time:** about 9 hours in total (it is the longest day: two syllabus lines)
**Companion:** `DE12_Conceptual_Questions.md`, 20 GATE-style conceptual questions with solutions
**Needs from earlier days:** D1 (binary, hexadecimal, two's complement), D4 (the CMOS inverter, which is half of an SRAM cell), D5 (the adder, the subtractor and the overflow rule), D6 (decoders, and a ROM as a decoder plus OR gates), D7 (latches), D8 (the clock period, pipeline registers, throughput and latency) and D9 (registers and counters).

> **Why this day matters.** The GATE 2027 syllabus in this repository (`00_Syllabus/GATE2027_EC_Syllabus.pdf`) reads: "Semiconductor Memories: ROM, SRAM, DRAM." and "Computer Organization: Machine instructions and addressing modes, ALU, data-path and control unit, instruction pipelining." Five past-year questions sit on this day, **7 marks** in all: **2020 Q19** (1 mark: the address lines of an 8085 for a 16 Kbyte memory bank; key 14), **2021 Q12** (1 mark: the AND gates of the single decoder of a 32K × 16 memory; key C, `2^15`), **2021 Q32** (2 marks: PUSH and POP of three registers; key A), **2024 Q27** (1 mark: the largest unsigned immediate of a 32-bit instruction format; key 2047) and **2026 Q42** (2 marks: the last address of a 256 KB memory that starts at `2500H`; key C, `424FFH`). They use four routines: **counting address lines and gates** (2020 Q19, 2021 Q12), **adding a size to a start address in hexadecimal** (2026 Q42), **last in, first out** (2021 Q32) and **splitting a word into fields** (2024 Q27). I found **no past-year question on the SRAM or DRAM cell, the ALU, the data path, the control unit or the pipeline** in 2019 – 2026 (§17 says how I looked), but the syllabus names them, and the same arithmetic (powers of two, decoders, cycle counts) comes back in every one of them. Read §1 – §4 and §10 – §12 as the exam skill (address lines, chips, hexadecimal ranges, field widths, stacks), §5 – §9 and §13 – §16 as the part to understand once, and do **every practice problem** of §18: the exam questions on this day are short, but each one is lost to a single slip (`2^14` against `2^16`, a missing `- 1`, `log2 24 = 4.58` rounded down).

Every number in this note is recomputed by `tools/verify_de12.py` (193 checks), which uses a small **library of memory and computer models written for this day** (`tools/de12_lib.py`): sizes and address lines; decoders built gate by gate and tried on every address; chip maps in which **all `2^n` CPU addresses are tried** (copies, holes, conflicts); a ROM; a square-law CMOS inverter whose transfer curve gives the **three states of the SRAM latch** (and whose latch dynamics are integrated to show where each start ends); DRAM charge sharing, retention and refresh; a toy accumulator machine; instruction formats and expanding opcodes **counted over every word**; the addressing modes on a memory snapshot; a stack machine; an ALU whose flags are checked on **every pair of 4-bit and of 8-bit operands**; a one-bus data path that refuses two drivers on the bus; a micro-programmed control unit that runs the same program as the data path; and **two independent pipeline models**, a scheduling recurrence and a cycle-by-cycle simulator, that agree on 3000 random programs under 48 conventions (144000 comparisons). It checks: sizes, address lines and hexadecimal ranges; the decoder gate counts; the chip counts and memory maps of full and partial decoding; the ROM look-up tables; the SRAM states and their stability; the DRAM numbers; the instruction cycle; the field widths, the n-address programs and the expanding opcodes; the effective address, the operand and the memory reads of each addressing mode; the stack; the ALU flags; the control steps, the control-store sizes and the field widths of vertical control words; the pipeline cycle counts, stall tables, CPI and speed-ups; the five past-year questions against their official keys (the keys of 2020, 2024 and 2026 are read from the answer-key PDFs by the script itself, those of 2021 from the key page image); and the 20 conceptual questions and 6 practice problems (every answer computed without looking at the text). Every figure asserts the numbers it draws.

## How to use this note

| Step | What | Time |
|---|---|---|
| 1 | Read §1 – §4 (sizes, address lines, decoders, chips, memory maps, partial decoding). **Work out the last address of the 6 KB block in §1 before reading its answer** | 70 min |
| 2 | Read §5 – §8 (ROM, SRAM, DRAM, and the comparison). **Cover figure 8 and say how many states the cross-coupled inverters have, and which are stable** | 65 min |
| 3 | Read §9 – §11 (the instruction cycle, formats, addressing modes). **Fill the effective-address column of the table in §11 yourself first** | 75 min |
| 4 | Read §12 – §13 (the stack, the ALU and its flags). **Redo the two 4-bit subtractions of figure 16 by hand** | 55 min |
| 5 | Read §14 – §15 (the data path and the control unit). **Write the control steps of `SUB R1, R2` before reading §14** | 55 min |
| 6 | Read §16 (pipelining). **Draw the stage chart of the load-use case of figure 20 before reading it** | 70 min |
| 7 | Do §17: the five past-year questions. Try each from the paper first | 35 min |
| 8 | Do §18 practice problems, then read §19 (mistakes) | 60 min |
| 9 | Take the **20 conceptual questions** (timed, then review the ones you missed) | 45 min |
| 10 | Copy §20 onto your Digital formula sheet | 10 min |

---

## 1. Memory arrays, sizes and hexadecimal ranges

![Figure 1: a memory is a table of words: n address lines pick a row, m data lines show it](figures/de12_01_array.png)

A **memory** is a table of **words**. `n` **address lines** select one of `2^n` words, `m` **data lines** carry the selected word, and the **capacity** is `2^n × m` bits (figure 1). A chip with 11 address lines and 8 data lines holds `2048 × 8 = 16384` bits, which is 2 KB (I checked it). Two words of vocabulary: the **address space** of a processor is the set of all addresses its address lines can form; a **location** is one addressable word.

![Figure 2: sizes in hexadecimal, and the last address of a block](figures/de12_02_ranges.png)

**K, M and G in memory questions are powers of two:** `K = 2^10 = 1024 = 400H`, `M = 2^20 = 100000H`, `G = 2^30`. The table below is the one to know by heart (I checked every row).

| Size | Locations | In hexadecimal | Address lines |
|---|---|---|---|
| 1 K | 1024 | `400H` | 10 |
| 2 K | 2048 | `800H` | 11 |
| 4 K | 4096 | `1000H` | 12 |
| 8 K | 8192 | `2000H` | 13 |
| 16 K | 16384 | `4000H` | 14 |
| 32 K | 32768 | `8000H` | 15 |
| 64 K | 65536 | `10000H` | 16 |
| 256 K | 262144 | `40000H` | 18 |
| 1 M | 1048576 | `100000H` | 20 |

**Address lines.** `2^k` locations need `k` lines; a size that is **not** a power of two **rounds up**: 1000 locations need 10 lines, 1025 need 11, 3 need 2. A memory of 4 M words needs 22 lines. Whether the memory is **word-addressed** or **byte-addressed** changes the answer: 1 M words of 32 bits need 20 lines if each address names a word, and 22 lines if each address names a byte (the same memory is 4 MB). Wikipedia's *Memory address* page notes that most modern computers are byte-addressable, and that a 20-bit address bus (the 8086's) reaches `2^20 = 1048576` locations.

**The last address of a block** is `first + size - 1`, not `first + size` (figure 2). Example: **6 KB starting at `7A00H`**: `6 K = 1800H`, so the last address is `7A00H + 1800H - 1 =` **`91FFH`** (counting the other way: the block has `1800H = 6144` addresses, and its last one is the 6144th after `7A00H`; I checked both). Another: a 48 KB block that starts at `4000H` ends at `FFFFH`, the top of a 16-line address space. Add the two numbers **in hexadecimal** (or convert both to decimal and back); the exam questions of this day (2026 Q42, §17.5) are exactly this.

---

## 2. Decoding an address: one decoder, or a row decoder and a column decoder

![Figure 3: a single decoder, a row and a column decoder, and the number of AND gates each needs](figures/de12_03_decoders.png)

To select one word out of `2^n`, an **address decoder** has one **AND gate** for every word. Each gate has `n` inputs (the address lines, true or complemented) and its output is 1 for exactly one address (figure 3a): a single `n`-to-`2^n` decoder has **`2^n` gates**. I checked it for `n = 1` to 8: for every address exactly one gate is 1, the gate numbered by the address.

For a big memory this is wasteful, so the cells are laid out as a **rectangular array** and the address is cut into a **row part** and a **column part**, each with its own decoder (figure 3b). The cell selected is where the active row line crosses the active column line, and the number of gates drops from `2^n` to about `2 × 2^(n/2)`:

| Address lines `n` | One decoder | Row + column decoders (split) |
|---|---|---|
| 12 | 4096 | 128 (6 + 6) |
| 15 | 32768 | 384 (8 + 7) |
| 16 | 65536 | 512 (8 + 8) |

(I checked that in the split decoders every address selects exactly its own (row, column) cell, for 2 + 2, 3 + 3, 3 + 4 and 4 + 4 bits.) The single decoder of 12 lines has `12 × 4096 = 49152` gate inputs. **2021 Q12 asks for the single decoder of a 32K × 16 memory**, so the answer is `2^15` gates; the 16-bit width only adds data lines (§17.2). The same trick, **rows and columns**, is how the cell array of every real memory chip is built, and it comes back in the DRAM of §7, where the row and the column address are even sent one after the other.

---

## 3. Building a memory from chips

![Figure 4: chips side by side (a wider word), one above the other (more words), and both](figures/de12_04_expansion.png)

A chip rarely has the size or the width a computer needs, so memories are built from several chips (figure 4).

- **Wider words** (figure 4a): put chips **side by side**. All of them get the **same address lines and the same chip select**; each contributes some of the data lines. Two `16K × 4` chips make a `16K × 8` memory.
- **More words** (figure 4b): put chips **one above the other** (in depth). The low address lines go to all of them in parallel; the **high address lines go to a decoder** whose outputs are the chip selects, so **exactly one chip is enabled** and the others keep their data outputs in the high-impedance state (they are **three-state**), so that the shared data lines do not fight. Four `16K × 8` chips with `A15 A14` in a 2-to-4 decoder make a `64K × 8` memory.
- **Both** (figure 4c): the number of chips is `(words wanted / words per chip) × (width wanted / width per chip)` = depth × width.

| Wanted | Chip | Depth × width | Chips |
|---|---|---|---|
| 64K × 16 | 16K × 8 | 4 × 2 | **8** |
| 32K × 8 | 16K × 2 | 2 × 4 | **8** |

(I checked both counts.) **The procedure for a memory map:**

1. The chip's own address lines are `log2(words per chip)`; these are the **low** lines of the CPU, connected to every chip.
2. The remaining CPU lines go to the decoder; the **decoder has `log2(depth)` inputs** (a `2^k`-output decoder for `2^k` rows of chips).
3. The row `j` of chips answers the block of addresses whose high bits equal `j`.

For the four `16K × 8` chips with `A15 A14` in a 2-to-4 decoder (a `64K` space) the four blocks are **`0000H – 3FFFH`, `4000H – 7FFFH`, `8000H – BFFFH` and `C000H – FFFFH`**; I checked that no address is unmapped, none is selected by two chips, and no address has an alias.

---

## 4. Partial decoding: aliases, holes and conflicts

![Figure 5: a chip decoded by too few lines answers at several places; two chips can answer together](figures/de12_05_aliases.png)

A decoder need not look at **every** address line that is left over. To save gates, designers sometimes ignore some of them ("don't care"); the result is called **partial decoding** (or incomplete decoding), and it has three consequences (figure 5).

1. **Aliases (copies).** A chip whose select ignores `k` address lines answers at `2^k` different addresses, and every cell of the chip appears **`2^k` times** in the memory map. Example: a `4K` chip on a 16-line CPU, selected by `A15 A14` only (`A13` and `A12` are ignored, `k = 2`): it answers at `16K` addresses, which are **4 copies** of its 4K cells, starting at `0000H`, `1000H`, `2000H` and `3000H`, and three quarters of the space (`49152` addresses) is not mapped. The general formula, which I checked on this case: **copies = `2^(16 - 12 - 2) = 4`**, that is `2^(CPU lines - chip lines - decoded lines)`. If `A15..A12` are all decoded, the chip has a single copy at `0000H – 0FFFH` (figure 5b).
2. **Holes.** Addresses that no chip answers (the empty part of the bars) read as nothing or as garbage; they are harmless unless a program uses them.
3. **Conflicts.** If two chips are enabled by the same address, **both drive the data lines** and the data is destroyed (a **bus conflict**). Two `8K` chips, one selected by `A15 = 0` and the other by `A14 = 0`, are **both** enabled for every address with `A15 = 0` and `A14 = 0`, that is in `0000H – 3FFFH`: `16384` conflicting addresses (figure 5c). A conflict is a design error; the cure is to make the two selects exclusive (decode more lines).

Figure 5d shows the same rule in an 18-line space: a `16K` chip enabled by `A17 A16' A15'` only has `2^(18 - 14 - 3) = 2` copies inside its `32K` window `20000H – 27FFFH`. **How to count in an exam:** the **window** of addresses for which the select is true has size `2^(CPU lines - decoded lines)`; divide it by the chip size to get the number of copies. Partial decoding is also the reason that "the chip occupies `0000H – 0FFFH`" is incomplete without the words "and nothing else answers there".

---

## 5. The ROM family, and a ROM as a look-up table

![Figure 6: a ROM is a decoder followed by an OR array; the five kinds of ROM](figures/de12_06_rom.png)

A **ROM** (read-only memory) keeps its contents **without power** (it is **non-volatile**) and is read like any memory. Logically it is a **combinational circuit**: the address lines are the inputs, the data lines are the outputs, and each output is a sum of minterms (figure 6a). Inside, a decoder (D6) raises one **word line**; at every programmed cell (a **dot**: a transistor, a diode or an unbroken fuse) the word line pulls its column to 1, and the columns are the data bits. Because of this a ROM can hold **any** truth table; it is used as a **look-up table**. A ROM holding `x²` for a 4-bit `x` has 16 words of 8 bits = 128 bits, every word is right, and 38 of the 128 cells are programmed (the ones of the table; I checked it). A `4 × 4` multiplier as a ROM has `2^8` words of 8 bits = 2048 bits, because **a function of 8 inputs needs 256 words however simple it is**, and all 256 products read back correctly. The cost of a look-up table doubles with every input.

The family differs in **who writes the contents and whether they can be erased** (figure 6b):

| Type | Written by | Erased by | Rewritten in place? |
|---|---|---|---|
| **mask ROM** | the factory (a photomask) | never | no |
| **PROM** | the user, once (fuses are blown with a high voltage) | never | no |
| **EPROM** | the user, electrically | **ultraviolet light**, the whole chip at once | no (the chip must be taken out) |
| **EEPROM** | the user, electrically | **electrically**, byte by byte | **yes** |
| **flash** | the user, electrically | **electrically, in blocks** (sectors) | **yes** |

Flash memory is a kind of EEPROM that erases a whole block at a time and writes by page or byte. Wikipedia's infobox says "Erased in sectors or blocks (typically 4 KB to 4 MB); read/written at the page/byte level"; its two main forms are **NOR** flash (random access, used for program code) and **NAND** flash (page access, high density, used for storage). A "read-only" memory is read-only only in normal use: EEPROM and flash **can** be rewritten by the circuit that holds them, but a write is slow and the number of erase cycles is limited. The exam question is therefore always one of two: "which type can be erased **electrically** and rewritten **in place**?" (EEPROM and flash: Q6 of the conceptual questions) or "what does a ROM compute?" (a look-up table).

---

## 6. SRAM: two inverters that hold each other

![Figure 7: the 6-transistor SRAM cell, and what it does in hold, read and write](figures/de12_07_sram_cell.png)

A **static RAM** (SRAM) cell is a **latch** (D7): two CMOS inverters connected in a ring (the output of each is the input of the other), plus two nMOS **access transistors** that connect the cell to the two bit lines `BL` and `BL'` when the **word line** `WL` is 1 (figure 7a). Each inverter is one pMOS and one nMOS, so the cell has **six transistors**. Wikipedia's SRAM page says the same: a typical cell is a "6T SRAM cell", four transistors forming the cross-coupled inverters and two access transistors.

- **Hold** (`WL = 0`): the access transistors are off; the two inverters keep each other in state **as long as the power is on**. **No refresh is needed** because the loop itself restores the voltage.
- **Read:** both bit lines are pre-charged high and released, `WL` goes to 1, and the side that stores 0 pulls its bit line down a little; a **sense amplifier** compares `BL` with `BL'` and decides. The read does **not** disturb the cell.
- **Write:** the write driver forces `BL` and `BL'` to opposite values (one low) with `WL = 1`; the driver is stronger than the cell's own inverter, so it overpowers it and the latch flips.

Wikipedia states that SRAM is volatile ("data is lost when power is removed"), that it "offers a simple data access model and does not require a refresh circuit", that it is **faster than DRAM** and that, because it needs more transistors per bit, it is "less dense and more expensive than DRAM".

![Figure 8: the butterfly: the transfer curve of one inverter, its mirror image, and the three crossings](figures/de12_08_butterfly.png)

**Why two stable states and no more** (figure 8). Let one inverter have the transfer curve `V_out = f(V_in)`. In the ring `Q' = f(Q)` and `Q = f(Q')`, so a state of the latch is a solution of `Q = f(f(Q))`. Plot `Q' = f(Q)` and its mirror image `Q = f(Q')` on the same axes: the two curves cross where the latch can rest, and they look like the wings of a butterfly. For my square-law model (`V_DD = 1.8 V`, `V_T = 0.5 V`, symmetric inverter, channel-length modulation `λ = 0.1`) the ring has **exactly three states**: `Q = 0 V`, `0.9 V` and `1.8 V`. The outer two are **stable**: there the inverter's gain is almost 0, a small disturbance dies out. The middle one (`Q = Q' = V_DD / 2`, where the curve crosses the diagonal in its steep part) is **unstable**: the loop gain there is far above 1 (about 2970 in my model; the number is model-dependent, only "far above 1" matters), so any difference grows until the latch falls to one of the outer states. I checked this by integrating the equations of the latch from two starts 50 mV either side of the middle state (`Q = 0.95 V` and `0.85 V`, `Q' = 0.90 V`): they end at **opposite rails**, `(Q, Q') = (1.8 V, 0)` and `(0, 1.8 V)`. I also checked 128 random inverters (`V_DD` from 1.2 to 3.3 V, `V_T` from 0.3 to 0.6 V, strength ratios 0.5 to 4, `λ` from 0.02 to 0.2): every one has the pattern **stable, unstable, stable**. The two stable states are the stored 0 and 1: `(Q, Q') = (0, V_DD)` and `(V_DD, 0)`. The same picture explains **why the SRAM cell can be written**: the driver pushes the latch past the middle state, and positive feedback does the rest.

---

## 7. DRAM: one transistor, one capacitor, and the price in refresh

![Figure 9: the one-transistor one-capacitor cell, and a read by charge sharing](figures/de12_09_dram_cell.png)

A **dynamic RAM** (DRAM) cell stores a bit as the **charge on a small capacitor** `C_s`, with a **single access transistor** that connects `C_s` to the bit line when `WL = 1` (figure 9a): one transistor and one capacitor per bit, which makes DRAM much **denser and cheaper per bit** than SRAM. The price is paid in three ways.

1. **Leakage and refresh.** The charge leaks away, so every cell must be **rewritten (refreshed)** within a fixed time. Wikipedia's DRAM page (read at summary level) says each row must be refreshed every 64 ms or less. For `8192` rows in `64 ms` one row has to be refreshed every `64 ms / 8192 = 7.8125 µs`, and if one row refresh takes `50 ns` the memory spends `8192 × 50 ns / 64 ms =` **0.64 %** of its time refreshing (I checked both). As an **illustration of the scale** (not a data-sheet value): a `25 fF` cell that may lose `0.3 V` at a leakage of `100 fA` lasts `C ΔV / I = 75 ms`.
2. **The read destroys the bit** (the read is **destructive**). When the word line rises, `C_s` is connected to the **bit line**, which has a much larger capacitance `C_BL` (about 10 times `C_s`) and was **pre-charged to `V_DD / 2`**. The two capacitors **share charge** (figure 9b) and the bit line moves by only
   `ΔV = (V_DD / 2) × C_s / (C_s + C_BL)`.
   For `C_s = 25 fF`, `C_BL = 250 fF` and `V_DD = 1.2 V` this is `0.6 V × 25 / 275 =` **54.5 mV** up for a stored 1 and 54.5 mV down for a stored 0; the exact value is `3/55 V`, which is `1/11` of `V_DD / 2` (with `C_BL = 100 C_s` it would be `1/101`). Such a small swing needs a **sense amplifier**, which amplifies it to a full 0 or 1 and, because it drives the bit line to the rail, **writes the value back into the cell**: the restoring of a destroyed bit is part of every read. A sense amplifier sits at the bottom of every column, so one access reads **a whole row**, and that is also how a **refresh** works: read a row and write it back.
3. **Row and column addresses share the pins** (figure 10).

![Figure 10: a DRAM with 22 address bits on 11 pins, the RAS and CAS timing, and the refresh interval](figures/de12_10_dram_addressing.png)

A DRAM chip has so many cells that the address has many bits, and the package would need many pins. The array is **square** (as many rows as columns), so the chip takes the address in **two halves on the same pins**: first the **row address**, latched when **RAS'** (row address strobe) falls, then the **column address**, latched when **CAS'** falls (figure 10b). A `16 Mbit` chip organised as `4 M × 4` has `22` address bits, sent as `11 + 11` on **11 pins** (plus the two strobes): the address `16A9C4H` is row `2D5H`, column `1C4H` (figure 10a). **The rule: `n` address bits need `ceil(n / 2)` address pins**, and an SRAM of the same size needs all `n` (for `2^24` bits: 24 pins against 12 plus RAS and CAS; I checked). The split is a bijection: all 65536 addresses of an `8 + 8` split give distinct (row, column) pairs, and 100000 random 22-bit addresses rebuild exactly from an `11 + 11` split.

---

## 8. SRAM, DRAM and ROM at a glance

| | **SRAM** | **DRAM** | **ROM** (mask) | **Flash** |
|---|---|---|---|---|
| Cell | six transistors (latch plus two access transistors) | one transistor and one capacitor | one transistor, diode or nothing per bit | one floating-gate transistor |
| Keeps data without power? | no (volatile) | no (volatile) | **yes** | **yes** |
| Needs refresh? | **no** | **yes**, about every 64 ms | no | no |
| Read | does not disturb | **destroys** the bit; the sense amplifier restores it | does not disturb | does not disturb |
| Speed | the fastest | slower | read like a memory | reads fast, writes and erases slowly |
| Density and cost per bit | lowest density, highest cost | high density, low cost | high | high (NAND the highest) |
| Address pins on the chip | all `n` bits at once | `n / 2` (row, then column) | all `n` bits | depends on the type |
| Usual use (general knowledge) | caches, registers, small fast memories | main memory | fixed programs, look-up tables | program storage, removable storage |

Everything in the first six rows except the pin counts is the standard textbook comparison and agrees with the Wikipedia statements quoted above (the ROM and flash pages were read only at summary level, §22). The last row is general knowledge and was not checked.

---

## 9. The instruction cycle

![Figure 11: the fetch-decode-execute cycle on a small accumulator machine, and a run of five instructions](figures/de12_11_instruction_cycle.png)

A **stored-program computer** keeps instructions and data in the **same memory**. The processor has a **program counter** `PC` (the address of the next instruction), a **memory address register** `MAR` (the address sent to memory), a **memory data register** `MDR` (the word that comes from or goes to memory), an **instruction register** `IR`, an **accumulator** `ACC` (or a file of general registers), an **ALU** and a **control unit**. It repeats one loop, the **instruction cycle** (figure 11b):

1. **Fetch:** `MAR ← PC`, `MDR ← M[MAR]`, `IR ← MDR`, `PC ← PC + 1`. One memory access. **The PC is already incremented when the instruction is decoded**, so during the execution it points at the **next** instruction (this is why PC-relative addressing in §11 is measured from the next instruction).
2. **Decode:** the control unit reads the opcode (and the addressing mode) in `IR` and chooses the control signals.
3. **Execute:** the operation itself, for example `ADD 11`: `MAR ← 11`, `MDR ← M[MAR]`, `ACC ← ACC + MDR` (one more memory access, for the operand). `JMP` and `JZ` **replace the PC** during the execute step; `HALT` stops the loop.

Gate-O-Pedia (pp. 10.11 – 10.12) lists the same loop as **six steps**: instruction fetch, instruction decode, effective-address calculation, operand fetch, execution and write-back of the result, and calls the first step the *fetch cycle* and the other five the *execution cycle*. My step 3 merges its last four (the address calculation and the operand fetch are the `MAR ← 11`, `MDR ← M[MAR]` above; the write-back is the `ACC ←` or the `STORE`). The loop is the same; **count the steps the question counts**.

A run on a word-addressed toy machine (program at addresses 0 – 4: `LOAD 10`, `ADD 11`, `SUB 12`, `STORE 13`, `HALT`; data `M[10] = 30`, `M[11] = 12`, `M[12] = 5`): the accumulator after each instruction is **30, 42, 37, 37, 37** (`30 + 12 = 42`, `42 - 5 = 37`), the PC after each instruction cycle is 1, 2, 3, 4, 5, the memory accesses per instruction cycle are 2, 2, 2, 2 and 1 (fetch plus operand; the second access of `STORE` is a **write**; `HALT` needs only its fetch), so the five instruction cycles use **nine** memory accesses and leave `M[13] = 37` (I ran the machine). Later sections open the black boxes: §10 – §11 are about the **instruction word**, §12 – §13 about the **stack** and the **ALU**, §14 – §15 about **what the control unit does in each step**, §16 about **overlapping** the cycles of different instructions.

---

## 10. Instruction formats: fields, n-address machines and expanding opcodes

![Figure 12: a 16-bit word cut into fields, and one expression on four kinds of machine](figures/de12_12_formats.png)

An **instruction** is an **opcode** (what to do) and zero or more **operand specifiers**: registers, memory addresses or literal data (Wikipedia's *Instruction set architecture* page). Instructions are either **fixed length** (usually the word size; most RISC machines) or **variable length** (multiples of a byte or of a half-word). The word is cut into **fields** (figure 12a).

**Field widths round up.** A field that must tell `k` things apart needs `ceil(log2 k)` bits: 30 and 32 instructions need 5 bits, 33 need 6; 8 registers need 3 bits, 12 need 4 and **24 need 5** (`log2 24 = 4.58`, and 4 bits would name only 16). **The immediate gets whatever bits are left.** Example: a 16-bit word with 30 instructions and 8 registers, in the format opcode + two registers + immediate: opcode 5 bits, registers 3 + 3 bits, so the immediate has `16 - 5 - 3 - 3 = 5` bits: **0 to 31 unsigned, or −16 to 15 signed** (figure 12a; I checked the widths and the ranges). A **signed** field of `w` bits runs from `-2^(w-1)` to `2^(w-1) - 1`, an **unsigned** one from 0 to `2^w - 1`: the largest value is one less than a power of two. 2024 Q27 (§17.4) is exactly this.

Gate-O-Pedia (pp. 10.8 – 10.10) gives the same classification by **operands**: 3-address (`R1 ← R3 + R2`, three register fields), 2-address (one operand is both source and destination), **1-address (it "supports AC based architecture")** and **0-address ("both operands are taken from the stack")**; its example is an 8-bit instruction of a **3-bit opcode and 5 bits of operand information, so at most `2^3 = 8` instructions**. It does not cover expanding opcodes or the immediate field.

**n-address machines** (figure 12b). The number of operands an instruction names decides how long the program is:

| Machine | Program for `X = (A + B) × (C - D)` | Instructions |
|---|---|---|
| **3-address** | `ADD X, A, B` · `SUB T, C, D` · `MUL X, X, T` | **3** |
| **2-address** (the destination is also a source) | `MOV X, A` · `ADD X, B` · `MOV T, C` · `SUB T, D` · `MUL X, T` | **5** |
| **1-address** (accumulator) | `LOAD A` · `ADD B` · `STORE T` · `LOAD C` · `SUB D` · `MUL T` · `STORE X` | **7** |
| **0-address** (stack) | `PUSH A` · `PUSH B` · `ADD` · `PUSH C` · `PUSH D` · `SUB` · `MUL` · `POP X` | **8** |

`T` is a temporary location. I ran all four programs with `A, B, C, D = 6, 2, 9, 4`: each leaves `X = 40`. Wikipedia's *Instruction set architecture* page gives the small case `C = A + B`: a stack machine needs four instructions (push, push, add, pop), an accumulator machine three (load, add, store); I ran both and they agree. The trade-off is the usual one: **more addresses per instruction give shorter programs and longer instructions** (and more memory accesses in each one); fewer addresses give short instructions and long programs. A **0-address** instruction names no operands: it uses the **top of the stack** (§12).

![Figure 13: expanding opcodes: the codes left over at one level become the prefix of the next](figures/de12_13_expanding_opcodes.png)

**Expanding opcodes.** To fit instructions with different numbers of addresses in one word length, the **opcode is made longer for instructions with fewer addresses**: the bits of the address fields that are not needed become opcode bits (figure 13). Example: a **12-bit word with 3-bit address fields**, with **5 three-address, 20 two-address and 30 one-address** instructions. How many zero-address instructions can still be added?

1. Three-address instructions: opcode 3 bits, `2^3 = 8` codes, **5 used, 3 left over**.
2. The 3 spare codes are the **prefix** of the next class, followed by one more 3-bit field, so the two-address opcode has 6 bits and there are `3 × 8 = 24` codes; **20 used, 4 left**.
3. One-address: opcode 9 bits, `4 × 8 = 32` codes; **30 used, 2 left**.
4. Zero-address: opcode 12 bits (the whole word), `2 × 8 =` **16** codes.

In one line: `(((8 - 5) × 8 - 20) × 8 - 30) × 8 = 16`. I **counted all 4096 words** of the 12-bit format, classified each by its leading bits, and found 5, 20 and 30 opcode patterns used and 16 left for zero-address instructions, equal to the formula. The rule for any case: **the codes left at a level, times `2^(field width)`, are the codes available at the next level**.

---

## 11. Addressing modes

![Figure 14: ten addressing modes on one memory snapshot](figures/de12_14_addressing_modes.png)

The **addressing mode** says **how the operand is found** from the address field of the instruction. The **effective address** (EA) is the memory address where the operand lives. Gate-O-Pedia (pp. 10.11 – 10.16) describes **implied, immediate, direct, indirect, register, register indirect, auto-increment and auto-decrement, indexed and PC-relative**, and sorts them into modes whose effective address needs **a computation** (auto-increment and auto-decrement, indexed, base register, PC-relative) and modes that need none; its chart lists a *base register* mode that its pages never describe (the ten below include it). The ten modes of figure 14 are all computed below on **one snapshot**: the instruction's address field is `200`; `R1 = 250`, `R2 = 17`, the index register `RX = 8`, the base register `RB = 400`; the PC (the address of the **next** instruction) is `120`; and the memory holds `M[200] = 300`, `M[300] = 77`, `M[250] = 13`, `M[208] = 41`, `M[600] = 6`, `M[320] = 90`, `M[249] = 5`.

| Mode | Written | Effective address | Operand | Memory reads |
|---|---|---|---|---|
| **Immediate** | `#200` | none | **200**, inside the instruction | 0 |
| **Direct** (absolute) | `200` | 200 | `M[200] =` **300** | 1 |
| **Memory indirect** | `@200` | `M[200] = 300` | `M[300] =` **77** | **2** |
| **Register** | `R2` | none | `R2 =` **17** | 0 |
| **Register indirect** | `(R1)` | `R1 = 250` | `M[250] =` **13** | 1 |
| **Indexed** | `200(RX)` | `200 + RX = 208` | `M[208] =` **41** | 1 |
| **Base + displacement** | `200(RB)` | `RB + 200 = 600` | `M[600] =` **6** | 1 |
| **PC-relative** | `200(PC)` | `PC + 200 = 320` | `M[320] =` **90** | 1 |
| **Auto-increment** | `(R1)+` | `R1 = 250`, then `R1` becomes **251** | `M[250] =` **13** | 1 |
| **Auto-decrement** | `-(R1)` | `R1` becomes **249** first; `EA = 249` | `M[249] =` **5** | 1 |

(I computed the effective addresses, the operands, the memory reads and the final `R1` with a small model of the modes and checked every entry.) Points that exams ask about:

- **Immediate and register modes have no effective address**, and they are the two modes that need **no memory access for the operand**; but an immediate value is limited by the width of the field (§10).
- **Indirection costs an extra memory access**: the memory-indirect mode needs two reads. Wikipedia's *Addressing mode* page notes this "performance penalty due to the extra memory access".
- **Indexed against base:** in the indexed mode the **field** is the start of an array and the **register** is the changing index; in the base mode the **register** holds the start (so a program can be **relocated** by changing it) and the **field** is a small displacement. The two formulas have the same shape; they differ in which part is the constant.
- **PC-relative:** the offset is added to the address of the **next** instruction (the PC has already been incremented) and may be negative; code that uses it works wherever it is loaded. If the offset counts **instructions** rather than bytes, scale it by the instruction length: a branch at address 600, with 2-byte instructions and an offset of +10 instructions, goes to `602 + 2 × 10 = 622` (I checked it).
- **Implied mode** (Gate-O-Pedia p. 10.12): the opcode itself names the operand, so there is **no address field**: `INCA` (increment the accumulator), `PUSH` and `POP` (the stack pointer is understood), and every instruction of a zero-address machine. Figure 14 leaves it out because there is nothing to compute.
- **Auto-increment and auto-decrement** change the register by the **size of the operand** (here the step is 1; with 4-byte operands it is 4). Auto-decrement subtracts **first**, auto-increment adds **after** the access. Together they make the **stack**: a PUSH stores with auto-decrement, a POP loads with auto-increment (Wikipedia's page says that pre-decrement is used for push and post-increment for pop).

---

## 12. The stack: PUSH, POP, calls and postfix

![Figure 15: PUSH and POP step by step, and the evaluation of a postfix expression](figures/de12_15_stack.png)

A **stack** is a **last-in, first-out** (LIFO) store kept in memory and addressed by a register, the **stack pointer** `SP`. `PUSH` stores a register at the top of the stack and moves `SP`; `POP` reads the top item into a register and moves `SP` back. The convention of this note (a **full descending** stack, word addressed, as in figure 15a) is:

- `PUSH R`: `SP ← SP - 1`, then `M[SP] ← R`
- `POP R`: `R ← M[SP]`, then `SP ← SP + 1`

Other machines use other conventions (an ascending stack, a stack pointer that points at the first free place, 2- or 4-byte items), so **read how the question moves SP**; the Intel 8085 page gives the 16-bit register-pair version: `PUSH` is `SP ← SP - 2, (SP) ← RP` and `POP` is `RP ← (SP), SP ← SP + 2`. With 4-byte items on a byte-addressed stack that starts at `1000H`, three `PUSH`es leave `SP = 0FF4H` (I checked it).

**Example** (figure 15a): `R1, R2, R3 = 11H, 22H, 33H`, `SP = 100`. `PUSH R1; PUSH R2; PUSH R3` puts `11H, 22H, 33H` at 99, 98, 97 and leaves `SP = 97`. Then `POP R2; POP R3; POP R1` gives `R2 = 33H` (the **last** item pushed comes out first), `R3 = 22H`, `R1 = 11H`, and `SP` is back at 100: the sequence **exchanges R2 and R3** (I checked the whole run, `SP = 100, 99, 98, 97, 98, 99, 100`). A popped item is not erased: it stays in memory (grey in the figure) until it is overwritten. **The order out is the reverse of the order in**, whichever registers are named: this is all that 2021 Q32 (§17.3) tests.

The stack also holds **return addresses**. The 8085 page gives `CALL` as `SP ← SP - 2, (SP) ← PC, PC ← address` and `RET` as `PC ← (SP), SP ← SP + 2`: the call saves the address of the next instruction, the return pops it back into the PC, and this is why calls can be **nested**.

**Postfix (reverse Polish) evaluation** (figure 15b) is what a 0-address machine does (§10): read the tokens from the left; a **number is pushed**; an **operator pops two values** (the top one is the **right** operand), applies itself and pushes the result. `6 2 + 9 4 - *` pushes 6, 2; `+` replaces them by 8; pushes 9, 4; `-` replaces them by 5; `*` multiplies 8 and 5 and leaves **40**; the deepest the stack gets is **3** items (I ran it). No brackets and no precedence rules are needed: they are built into the order of the tokens.

---

## 13. The ALU and its flags

![Figure 16: the ALU and its flags; four subtractions of 4-bit numbers; the comparison table](figures/de12_16_alu_flags.png)

The **ALU** (arithmetic logic unit) is a **combinational circuit** (Wikipedia: "a combinational digital circuit that performs arithmetic and bitwise operations on integer binary numbers"): `n`-bit inputs `A` and `B`, an **operation select** from the control unit, an `n`-bit result and a few **status flags** (figure 16a). Its typical operations are add, subtract (add the two's complement, `A + B' + 1`), increment, decrement, AND, OR, XOR, NOT, shifts and rotates and "pass `B`". Its outputs change as soon as its inputs do; the clock enters only in the registers around it. The adder and subtractor of D5 are the heart of it.

| Flag | Name | Set when |
|---|---|---|
| `N` | negative | the most significant bit of the result is 1 |
| `Z` | zero | every bit of the result is 0 |
| `C` | carry | there is a carry out of the most significant bit |
| `V` | overflow | the **signed** result does not fit in `n` bits |

**Overflow** is the D5 rule: for an addition it occurs when two numbers of the same sign give a result of the other sign, equivalently when the **carry into** the sign bit differs from the **carry out of** it; I checked that the two definitions agree on every pair. **For a subtraction `A - B`, computed as `A + B' + 1`, `C = 1` means "no borrow"**, that is `A ≥ B` as unsigned numbers (`C = 0` is a borrow). Some processors (the x86 is an example, general knowledge, not checked here) store the **borrow** itself in the carry flag, which is the complement: **use the definition the question gives**.

**Four subtractions on 4 bits** (figure 16b, all computed and checked):

| `A` | `B` | `A - B` | `N` | `Z` | `C` | `V` | What it means |
|---|---|---|---|---|---|---|---|
| `0111` | `1000` | `1111` | 1 | 0 | 0 | 1 | signed `7 - (-8) = 15` does not fit: overflow, and the sign `N` is wrong; unsigned `7 < 8`: a borrow |
| `1000` | `0111` | `0001` | 0 | 0 | 1 | 1 | signed `-8 - 7 = -15` does not fit: overflow; unsigned `8 ≥ 7`: no borrow |
| `0101` | `0011` | `0010` | 0 | 0 | 1 | 0 | fits, no borrow |
| `0110` | `0110` | `0000` | 0 | 1 | 1 | 0 | equal operands: `Z = 1` |

**Comparisons** (figure 16c). After `A - B`, **equal** is `Z`. For **unsigned** numbers, `A < B` is **not `C`**, `A ≤ B` is `not C or Z`, `A > B` is `C and not Z`, `A ≥ B` is `C`. For **signed** numbers, `A < B` is **`N xor V`** (the sign of the result corrected for overflow), `A ≤ B` is `Z or (N xor V)`, `A > B` is `not Z and (N = V)`, `A ≥ B` is `N = V`. I checked all of these on **all 256 pairs of 4-bit numbers** and the three basic ones (`Z`, `not C`, `N xor V`) on **all 65536 pairs of 8-bit numbers**. Two facts follow at once: **the signed and the unsigned comparison of the same bits can disagree** (the first row above: unsigned `7 < 8`, signed `7 > -8`), and **`N` alone is not the sign of the true difference when `V = 1`**. Also, `x - x` always gives `Z = 1, C = 1, V = 0, N = 0` (I checked it).

---

## 14. A one-bus data path and its control steps

![Figure 17: a one-bus data path, the fetch steps and the execute steps of ADD R1, R2](figures/de12_17_data_path.png)

The **data path** is the set of registers, the ALU and the buses that connect them; the **control unit** opens and closes its gates with **control signals**. In the **single-bus** organisation of figure 17 every register can put its content on the **internal bus** (signal `Rout`) and can load from it (`Rin`), and the **bus carries one value at a time**:

- **In one control step at most one register may drive the bus**, but any number of registers may load from it (`R1out, R2in, R3in` is a legal step; `R1out, R2out` is a **bus conflict**). A register can load from the bus only if something is **driving** it.
- The ALU has two inputs: `A` comes from the temporary register **`Y`** (or from the constant `1`, chosen by the multiplexer signal `Select1`), and `B` is the **bus**. The result waits in the register **`Z`** (loaded with `Zin`), because the bus is busy delivering the second operand: this is why every addition needs a `Y` and a `Z`.
- All loads happen at the **end** of a step, so a register can be read and loaded again in the same step. The memory has its own registers: `MAR` (the address; `MARin` puts the bus value there) and `MDR` (the data; `Read` fills it from `M[MAR]` and `Write` stores it). `MDR` has **two sources**, the bus (`MDRin`) and the memory (`Read`), and a step cannot use both.

**The fetch is the same for every instruction** (three steps):

1. `PCout, MARin, Select1, Add, Zin`: the address goes to the memory, and the ALU computes `PC + 1` into `Z`;
2. `Zout, PCin, Read`: the new PC is stored and the memory read starts;
3. `MDRout, IRin`: the instruction arrives in `IR`.

**Execute `ADD R1, R2`** (`R1 ← R1 + R2`) takes three more steps: `R1out, Yin` · `R2out, Add, Zin` · `Zout, R1in`, so the whole instruction needs **six control steps** (I ran a five-instruction program, with `MOV R1,R2`, `ADD R1,R3`, `STORE R1,(R0)`, `LOAD R2,(R0)` and `ADDM R2,(R0)`, and counted **4, 6, 6, 6 and 7** steps; the registers and memory come out right: `R1 = 12`, `R2 = 24`, `M[50] = 12` from `R0 = 50`, `R2 = 7`, `R3 = 5`). The number of steps is a property of **one design**: `ADDM R1,(R2)` (add a memory operand) takes 4 execute steps when independent actions share a step (`Read` runs while `R1out, Yin` runs) and 5 when they do not, and both orders give the same result (I ran both). A **three-bus** data path (two source buses and one destination bus) can do `ADD R1, R2, R3` in **one** execute step, instead of three, because the two operands travel at the same time (I checked it). **A question gives its own data path: count the steps from it.**

---

## 15. Control units: hardwired and micro-programmed

![Figure 18: a hardwired control unit, a micro-programmed control unit, and horizontal and vertical control words](figures/de12_18_control_units.png)

The **control unit** produces, step by step, the control signals of §14. There are two classical designs (figure 18a, b).

- **Hardwired control.** The opcode in `IR` and a **step counter** are decoded; **gates** (an AND-OR network) combine the decoded instruction, the step and the flags into the control signals. It uses only gate delays, so it is **fast** (Wikipedia: hardwired control units "are faster than microprogrammed control units"), but **changing an instruction, or adding one, means redesigning the circuit**, and a large instruction set overwhelms an ad hoc gate design.
- **Micro-programmed control.** Each instruction is a **micro-program**: a sequence of **micro-instructions** stored in a **control store** (a ROM, §5). A **micro-program counter** `µPC` steps through it; a starting-address generator loads the `µPC` from the opcode, and branch logic uses the flags. It costs a **ROM read per step**, so it is **slower**, but its structure is simple and it is **easy to change and extend**, like software (Wikipedia's *Control unit* and *Microcode* pages). A micro-instruction holds the control signals of one step (plus information about the next one).

I ran the same five instructions as in §14 on a **micro-programmed machine** (a control store walked by a micro-program counter): it gives the same registers and memory, and the **number of micro-cycles equals the number of control steps** (`29 = 4 + 6 + 6 + 6 + 7`). Its store has 17 words (3 for the fetch and 14 for the executes) using 19 distinct control signals: **a horizontal store of `17 × 19 = 323` bits**, plus the next-address information.

**Horizontal and vertical micro-instructions** (figure 18c). A **horizontal** micro-instruction has **one bit per control signal**: it can switch many signals at once, needs **no decoding** and is fast, but it is **wide** (Wikipedia: "often wider than 50 bits"). A **vertical** one **groups the signals that are never active together** into fields and **encodes** each field: it is narrower and the store is smaller, but every field needs a **decoder**, which costs time ("requires smaller instruction lengths and less storage, but requires more time to decode, resulting in a slower CPU clock"). **A field for a group of `k` mutually exclusive signals needs `ceil(log2(k + 1))` bits**: the `+ 1` is the code for "none of this group is active". Example (figure 18c): 24 control signals in groups of **8, 6, 5, 3 and 2** need fields of `ceil(log2 9) = 4`, `ceil(log2 7) = 3`, `ceil(log2 6) = 3`, `ceil(log2 4) = 2` and `ceil(log2 3) = 2` bits, so the vertical word has **14 bits** against **24** for the horizontal word. A control store of 512 words then holds `512 × 14 = 7168` bits instead of `512 × 24 = 12288` (I checked all of these). **The number of different valid words** is `9 × 7 × 6 × 4 × 3 = 4536`, so even a perfect encoding would need `ceil(log2 4536) = 13` bits: separate fields (14 bits) are almost, but not quite, the minimum, and I confirmed the principle by brute force on the small groups `(3, 2)`: `4 × 3 = 12` valid words, 4 bits either way.

---

## 16. Instruction pipelining

### 16.1 The idea and the ideal timing

![Figure 19: five independent instructions through a five-stage pipeline, with and without overlap](figures/de12_19_ideal_pipeline.png)

**Instruction pipelining** overlaps the execution of consecutive instructions: "a technique for implementing instruction-level parallelism within a single processor" (Wikipedia). The classic **five stages** are **IF** (instruction fetch), **ID** (decode and read the registers), **EX** (execute, or compute an address), **MEM** (memory access) and **WB** (write the result back to a register), separated by **pipeline registers** (D8, §11). While one instruction is in EX, the next is in ID and the one after is in IF, so after the pipeline has filled, **one instruction finishes every cycle**.

For `n` instructions through `k` stages, with no stalls:

- **pipelined:** the first instruction needs `k` cycles, each later one adds 1: **`n + k - 1` cycles**;
- **not pipelined:** every instruction takes `k` cycles: **`n k` cycles**;
- **speed-up** `= n k / (n + k - 1)`, which is **always below `k`** and tends to `k` only for very many instructions.

Figure 19: 5 independent instructions, 5 stages: `5 + 5 - 1 = 9` cycles against `25`, a speed-up of `25 / 9 = 2.78`. For `n = 100` it is `500 / 104 = 4.81` (figure 21a), and for a million instructions it is still below 5 (I checked all of this, and that the scheduler **and** a cycle-by-cycle simulator give `n + 4` cycles for `n = 1 … 30`). **Throughput** (instructions per cycle) improves; the **latency** of a single instruction does **not**: it still takes `k` cycles, and it can get longer (§16.3). Wikipedia: pipelining gives "more CPU throughput than a multicycle computer at a given clock rate, but may increase latency".

### 16.2 Hazards: when the next instruction cannot go

![Figure 20: forwarding, the load-use bubble, no forwarding, and a taken branch](figures/de12_20_hazards.png)

A **hazard** is a situation that stops the next instruction from proceeding in the next cycle. There are three kinds; the cost of each is the number of **stall cycles** (**bubbles**) it inserts. The counts below depend on **conventions** that a question states or takes from its textbook (is there forwarding? is the register file written in the first half of a cycle and read in the second? in which stage is a branch decided?): **read them from the question**.

**1. Data hazards (read after write, RAW).** An instruction needs a value that an earlier one has not yet written. **Stalling** until the value is written is the slow cure; **forwarding** (also called **bypassing**) is the fast one: the result is taken from the output of the EX or MEM stage and fed straight to the input of EX (figure 20a). The stalls for a consumer **1, 2 or 3 instructions after** its producer are:

| | Consumer 1 after | 2 after | 3 after |
|---|---|---|---|
| forwarding, ALU result | 0 | 0 | 0 |
| forwarding, **loaded value** (load-use) | **1** | 0 | 0 |
| no forwarding, register file written in the first half of WB and read in the second half | 2 | 1 | 0 |
| no forwarding, a value written in WB can be read only in the **next** cycle | 3 | 2 | 1 |

The **load-use** hazard (figure 20b) remains even with forwarding, because a loaded value exists only at the **end of MEM**, one stage after an ALU result. The Classic RISC page of Wikipedia describes the same: the cure is "to delay the AND instruction by one cycle", and, with no forwarding, "stalling the first stage by three cycles until write-back is achieved", which is the last row. (I checked every entry of this table with two independent models, and that a load as producer gives the same numbers as an ALU instruction when there is no forwarding.)

**2. Control hazards (branches).** The instruction after a branch is fetched **before the branch is decided**. If the processor guesses "not taken" and the branch **is taken**, the instructions fetched after it are **wrong and are thrown away** (figure 20d). The cost is the number of stages the branch needs to be resolved: a taken branch resolved in **ID, EX or MEM** costs **1, 2 or 3 bubbles**, and a branch that is **not** taken costs nothing under "predict not taken". A pipeline that simply **stalls at every branch** pays the same bubbles for **every** branch, taken or not (I checked both, with both models). Wikipedia's Classic RISC page: a branch resolved in decode costs one cycle per taken branch.

**3. Structural hazards.** Two instructions need the **same hardware in the same cycle**. The usual case is a **single memory port** shared by the instruction fetch and the `MEM` stage of a load or store: a load followed by three independent instructions then takes **9 cycles instead of 8** (I checked it, with both models). The cure is more hardware (separate instruction and data memories, or caches).

**A worked example.** Four instructions, five stages: `LW R1, 0(R2)` · `ADD R3, R1, R4` · `SUB R5, R3, R6` · `AND R7, R8, R9`. **Ideal:** `4 + 4 = 8` cycles. **With forwarding:** the `ADD` needs `R1` right after the load, so one bubble: **9** cycles (the four instructions are in EX in cycles 3, 5, 6 and 7); `SUB` gets `R3` by forwarding with no stall. **Without forwarding** (register file written in the first half of a cycle, read in the second): `ADD` waits for the load's WB, `SUB` waits for the `ADD`'s WB: **12** cycles; if a value written in WB can be read only in the next cycle: **14**. A longer program mixes the effects: a block of **82 instructions with 10 load-use pairs and 6 taken branches** (resolved in EX, 2 bubbles each) takes `82 + 4 + 10 × 1 + 6 × 2 =` **108** cycles, and the simulator agrees. And I checked **3000 random programs under 48 conventions** (forwarding or not, a split register file or not, a branch resolved in ID, EX or MEM, predict-not-taken or stall at every branch, a shared memory port or not: `2 × 2 × 3 × 2 × 2 = 48`): the scheduling formula and the cycle-by-cycle simulator gave the **same entry cycle in every stage** in all 144000 comparisons. That shows my two models agree with each other; it does **not** show that any one convention is "the" right one, which is why a question must give its own.

### 16.3 Performance: CPI, the clock and the slowest stage

![Figure 21: the speed-up curve, a pipeline with unequal stages, and an effective CPI](figures/de12_21_pipeline_performance.png)

**CPI.** The **cycles per instruction** is `CPI = Σ (instructions of class i × cycles of class i) / Σ (instructions)`; the program time is **`CPI × (instruction count) × (clock period)`** and `MIPS = f / (CPI × 10^6)`. Gate-O-Pedia (pp. 10.15 – 10.16) has the same three formulas, `time = n × CPI_avg / clock rate` and `MIPS = clock rate / CPI_avg`, **but it leaves out the `10^6`** (as printed, "MIPS" is instructions per second); it adds that MIPS "does not provide correct result always", which is fair, because instructions of different machines do different amounts of work. Two examples from Wikipedia's *Cycles per instruction* page (I recomputed both): loads (5 cycles, 50 %), stores (4 cycles, 25 %), R-type (4 cycles, 15 %), branches (3 cycles, 8 %), jumps (3 cycles, 2 %) give `CPI = 4.4`; and a 400 MHz machine with 45000 instructions of 1 cycle and 55000 of 2 cycles has `CPI = 1.55`, `258.065` MIPS and a time of `1.55 × 100000 / 400 MHz = 0.3875 ms` for 100000 instructions.

For a pipeline that starts one instruction per cycle, **`CPI = 1 + (average stall cycles per instruction)`** (plus a fill of `4 / n` for a short program). **Example** (figure 21c): loads are 20 % of the instructions and **half** of them are followed by a dependent instruction (1 bubble each); branches are 15 % and 40 % of them are taken (2 bubbles each); the rest never stall:

`CPI = 1 + 0.20 × 0.5 × 1 + 0.15 × 0.4 × 2 = 1 + 0.10 + 0.12 = 1.22`

(or `0.65 × 1 + 0.20 × 1.5 + 0.15 × 1.8 = 1.22` as a weighted average; I checked both ways and the 61/50 exactly). A good habit: **write the sum as `1 + Σ (fraction × probability × bubbles)`** and check each factor against the statement.

**The clock.** All stages share **one clock**, so the **clock period must be at least the delay of the slowest stage plus the register overhead** (setup time and clock-to-Q delay of the pipeline registers, D8). Example (figure 21b): stage delays 180, 120, 150, 210 and 140 ps with a 20 ps overhead give a clock period of `210 + 20 = ` **230 ps**. Without a pipeline one instruction takes the **sum**, 800 ps (the overhead is not needed), so the speed-up for many instructions is `800 / 230 =` **3.48, not 5**, because the stages are not balanced and the fast stages idle most of the cycle. And the **latency** of one instruction through the pipeline grows to `5 × 230 = 1150 ps`. (**Latency** here is the time **one** instruction needs from entering to leaving the pipeline, the meaning of D8 §11. Gate-O-Pedia p. 10.20 uses the word for "the time after which the machine takes the next input", `t_n` without a pipeline and `t_p` with one; that is the **interval between inputs**, 230 ps here. If a question gives the handbook's definition, use it; the throughput formulas agree in both books: `n / ((k + n - 1) t_p)`, and `1 / t_p` for many instructions.) Balancing the stages (splitting the slowest one) is what raises the speed-up; adding stages beyond the point where the register overhead dominates does not.

**Summary of the formulas.** `n + k - 1` cycles and `n k / (n + k - 1)` for the ideal pipeline; add the stall cycles of every hazard to the cycle count (or to the CPI); the clock is `max(stage delay) + overhead`; time `= cycles × clock period`. Gate-O-Pedia pp. 10.17 – 10.20 has the cycle count **`(k + n - 1) t_p`**, the speed-up **`n t_n / ((k + n - 1) t_p)`** with its limit **`t_n / t_p`** (which is `k` when the stages are equal), and the clock rule **`t_p = max(segment delay) + register delay`**; its example (p. 10.19) has segments of 10, 12, 8 and 9 ns and a 2 ns register: `t_p = 12 + 2 = 14 ns`, `t_n = 10 + 12 + 8 + 9 = 39 ns`, at most `39 / 14 = 2.79` (I checked these and the cycle counts of its table on p. 10.18). The handbook has **nothing on hazards, stalls or CPI with stalls**. The pages of Wikipedia that I read give the stage names, the hazard kinds, forwarding, the load-use bubble, the branch penalty and CPI; **they do not give the speed-up formula or the rule "clock = slowest stage plus overhead"**, which the handbook does give (and which I also checked here).

---

## 17. The past-year questions (the five of this day, all solved and all inside the official keys)

![Figure 22: three of the five past-year questions drawn: the fields of the 32-bit word, the 256 KB block on the address axis and the stack of the six PUSH and POP instructions](figures/de12_22_pyq.png)

**How I looked.** I read the question papers and answer keys in `02_Previous_Year_Papers/`. The 2022 – 2026 papers have a text layer: I searched every question for *memory, memories, SRAM, DRAM, ROM, RAM, EPROM, EEPROM, flash, address, addressing, opcode, instruction, pipeline, stack, ALU, 8085, 8086, microprocessor, microcontroller, cache, interrupt, processor, program counter, CPU, register, byte, kilo, PUSH, POP, latency, throughput, hazard, stall*, and read every question that matched. The 2019 – 2021 papers have **no text layer**: I ran **OCR** on every page and searched the OCR text with the same words, then looked at the **page images**. The five questions of this day are **2020 Q19** (page 8 of the 2020 paper), **2021 Q12** (page 15), **2021 Q32** (page 25), **2024 Q27** and **2026 Q42**; I **viewed the images** of the first three, and the OCR text agreed with them. The other matches are about something else: **2019 Q15** (a CMOS circuit; "SRAM cell" is only a wrong option, D4), **2023 Q24** (the throughput of a shift register used as a pipeline, D8), **2026 Q49** (a shift register, D9) and **2023 Q8** (a passage of English text). The keys of 2020, 2024 and 2026 have a text layer and `tools/verify_de12.py` reads them itself; the 2021 key is an image, which I read (the two answers are constants in the script). OCR can miss words, so **a memory or computer-organization question in 2019 – 2021 may have been missed**. **Not found anywhere in 2019 – 2026: a question on the SRAM or DRAM cell, the ROM types, the ALU flags, the data path, the control unit or instruction pipelining.** The five questions carry 1 + 1 + 2 + 1 + 2 = **7 marks**.

| Question | Marks | Topic | Key | Section |
|---|---|---|---|---|
| 2020 Q19 | 1 | address lines of an 8085 for a 16 K byte memory bank | 14 | §17.1 |
| 2021 Q12 | 1 | AND gates of the single decoder of a 32K × 16 memory | C | §17.2 |
| 2021 Q32 | 2 | three PUSH and three POP instructions | A | §17.3 |
| 2024 Q27 | 1 | largest unsigned immediate of a 32-bit format | 2047 | §17.4 |
| 2026 Q42 | 2 | last address of a 256 KB memory that starts at 2500H | C | §17.5 |

### 17.1 2020 Q19 (1 mark, NAT, key 14)

"In an 8085 microprocessor, the number of address lines required to access a 16 K byte memory bank is ____."

**Solution.** `16 K bytes = 16 × 1024 = 2^14` bytes, and `n` address lines select `2^n` locations, so `n =` **14**. The 8085 has a **16-bit address** (Wikipedia's infobox: "Address width 16 bits"), which is `2^16 = 65536` bytes, so **14 of its 16 address lines go to the bank and 2 are left over** (`A15` and `A14`) to choose one of four such banks with a 2-to-4 decoder (§3). The question asks for the lines the **bank** needs, not for the lines the processor has: answering 16 is the slip (I checked `2^14 = 16384` and `65536 / 16384 = 4` banks). **Reading tip:** `K = 1024`, so the number of lines is `log2` of the number of bytes.

### 17.2 2021 Q12 (1 mark, MCQ, key C)

"Addressing of a 32K × 16 memory is realized using a single decoder. The minimum number of AND gates required for the decoder is (A) `2^8` (B) `2^32` (C) `2^15` (D) `2^19`."

**Solution.** The memory has `32K = 2^15` words. A **single** decoder has **one AND gate per word** (§2), each looking at the 15 address lines: **`2^15` gates, option C**. The width of 16 bits does not matter, because the decoder picks a **word** and all 16 bits of it move together; the width only adds 16 data lines. Option D, `2^19`, is the number of **bits** (`2^15 × 16`): counting bits instead of words is the trap. A **split** row and column decoder would need only `2^8 + 2^7 = 384` gates (§2), but the question says **a single decoder** (I built both and counted).

### 17.3 2021 Q32 (2 marks, MCQ, key A)

"The content of the registers are R1 = 25H, R2 = 30H and R3 = 40H. The following machine instructions are executed. PUSH{R1} PUSH{R2} PUSH{R3} POP{R1} POP{R2} POP{R3}. After execution, the content of registers R1, R2, R3 are (A) 40H, 30H, 25H (B) 25H, 30H, 40H (C) 30H, 40H, 25H (D) 40H, 25H, 30H."

**Solution.** A stack is **last in, first out** (§12). The three pushes leave `25H, 30H, 40H` from the bottom to the top, with `40H` on **top**. `POP {R1}` takes the top, `40H`; `POP {R2}` takes `30H`; `POP {R3}` takes `25H`. So `R1 = 40H, R2 = 30H, R3 = 25H`: **option A**; the pushes and pops in the **same register order reverse** the values (`R1` and `R3` swap, `R2` keeps its value). I ran the six instructions on a stack machine (the decimal values come out as 64, 48, 37) and the stack pointer ends where it started. Option B is what a **queue** (first in, first out) would give, that is "nothing changes"; C and D each swap one pair of the right answer. **Reading tip:** write the stack as a column, bottom to top, after each instruction.

### 17.4 2024 Q27 (1 mark, NAT, key 2047)

"A machine has a 32-bit architecture with 1-word long instructions. It has 24 registers and supports an instruction set of size 40. Each instruction has five distinct fields, namely opcode, two source register identifiers, one destination register identifier, and an immediate value. Assuming that the immediate operand is an unsigned integer, its maximum value is ____."

**Solution** (figure 22a). One instruction is one word, **32 bits**. The **opcode** must tell 40 instructions apart: `ceil(log2 40) = 6` bits (5 bits name only 32). A **register identifier** must tell 24 registers apart: `ceil(log2 24) = 5` bits (`log2 24 = 4.58`, and 4 bits name only 16), and there are **three** of them (two sources and one destination): 15 bits. The **immediate gets what is left**: `32 - 6 - 15 = 11` bits. Unsigned, its largest value is `2^11 - 1 =` **2047** (I checked the widths and the sum `6 + 15 + 11 = 32`). Each common slip gives a different number: taking `log2 24` as 4 leaves 14 bits (**16383**); using 5 opcode bits leaves 12 bits (**4095**); a signed immediate has a largest value of `2^10 - 1 =` **1023** (I checked all three).

### 17.5 2026 Q42 (2 marks, MCQ, key C)

"The address of the first location of a 256 kilo byte (KB) memory is (2500)H. Choose the correct address of the last location of the memory. (A) (2FFF)H (B) (124FF)H (C) (424FF)H (D) (324FF)H."

**Solution** (figure 22b). `256 KB = 256 × 1024 = 2^18` bytes `= 40000H` (`1 K = 400H`, so `256 K = 100H × 400H = 40000H`). The **last address is the first plus the size minus one**:

`2500H + 40000H - 1 = 42500H - 1 =` **`424FFH`**, option C.

(I checked it.) The wrong options are the answers to other questions: B, `124FFH`, is the end of a **64 KB** block (`2500H + FFFFH`) and D, `324FFH`, the end of a **192 KB** block (`2500H + 2FFFFH`); A, `2FFFH`, is the end of a block of only `B00H = 2816` bytes. **Reading tip:** subtract the 1 from the **start** first (`2500H - 1 = 24FFH`) and then add the size (`24FFH + 40000H = 424FFH`): there is no borrow to make across the digits.

---

## 18. Practice (answers at the end of this section)

**P1 · Sizes, hexadecimal and chips.** A CPU has 24 address lines and addresses bytes. (a) How large is its address space? (b) A block of 96 KB starts at `3A000H`: what is its last address? (c) How many `8K × 8` chips fill the whole address space? (d) How many address lines are left over for the decoder that picks one of those chips?

**P2 · A memory map.** A 16-line CPU has two `16K × 8` ROMs and two `8K × 8` RAMs. The chip selects are `A15' A14'` for ROM1, `A15' A14` for ROM2, `A15 A14' A13'` for RAM1 and `A15 A14' A13` for RAM2. (a) Write the address range of each chip. (b) Which addresses does no chip answer? (c) The select of RAM1 is changed to `A15 A14'` only (`A13` is no longer used). How many times does RAM1 appear in the map, and where do two chips now answer together?

**P3 · A DRAM.** A `64M × 1` DRAM has a square array and shares its pins between the row and the column address. (a) How many address pins does it need? (b) How many rows does it have? (c) Every cell must be refreshed within 16 ms; one row is refreshed after the other at an even pace. What is the time between two row refreshes? (d) A row refresh takes 30 ns: what fraction of the time is spent refreshing? (e) With `C_s = 30 fF`, `C_BL = 270 fF` and `V_DD = 1.5 V` (the bit line is pre-charged to `V_DD / 2`), by how much does the bit line move when a stored 1 is read?

**P4 · Instruction formats.** (a) A 24-bit instruction word has the fields opcode, destination register, source register and immediate. There are 90 instructions and 28 registers. How many bits does each field get, and what is the range of the immediate, unsigned and signed? (b) An 8-bit word has operand fields of 2 bits and must hold 2 three-address, 5 two-address and 10 one-address instructions with expanding opcodes. How many zero-address instructions can still be added?

**P5 · Addressing modes and a stack.** The address field of an instruction is 40, `R1 = 500`, the index register `RX = 20`, and the PC (the address of the **next** instruction) is 300. The memory holds `M[40] = 500`, `M[500] = 61`, `M[60] = 8`, `M[340] = 29` and `M[498] = 4`. Find the effective address and the operand for: (a) direct, (b) memory indirect, (c) register indirect with `R1`, (d) indexed `40(RX)`, (e) PC-relative, (f) auto-decrement on `R1` with 2-byte operands. (g) How many memory reads do (a), (b) and (c) need for the operand? (h) The registers `A, B, C` hold 9, 4, 6 and the instructions `PUSH A; PUSH B; PUSH C; POP A; POP C; PUSH A; POP B` are executed: what are `A, B, C` afterwards, and how many items are left on the stack?

**P6 · Pipelines.** (a) A 4-stage pipeline has the stage delays 100, 140, 90 and 120 ps and a register overhead of 15 ps. What is the clock period? How long do 200 instructions take with and without the pipeline (without it, an instruction takes the sum of the stage delays), what is the speed-up, and what is its limit for very many instructions? (b) On the 5-stage pipeline of §16 (register file written in the first half and read in the second half of a cycle), how many cycles do `ADD R1,R2,R3; SUB R4,R1,R5; AND R6,R4,R1` need with forwarding and without it? (c) In a program 18 % of the instructions are branches, 55 % of them are taken and a taken branch costs 2 bubbles; every other instruction takes one cycle. What is the CPI, and how long do `5 × 10^8` instructions take on a 2 GHz clock?

<details>
<summary><b>Answers</b></summary>

- **P1:** (a) `2^24 = 16 M` bytes, **16 MB**. (b) `96 K = 60H × 400H = 18000H`, so the last address is `3A000H + 18000H - 1 =` **`51FFFH`**. (c) `2^24 / 2^13 =` **2048** chips (16 MB divided by 8 KB). (d) Each chip uses 13 lines, so `24 - 13 =` **11** lines go to the decoder (an 11-to-2048 decoder).
- **P2:** (a) ROM1 **`0000H – 3FFFH`**, ROM2 **`4000H – 7FFFH`**, RAM1 **`8000H – 9FFFH`**, RAM2 **`A000H – BFFFH`**. (b) **`C000H – FFFFH`** (`A15 A14 = 11`, 16 K addresses). (c) The select `A15 A14'` is true for `8000H – BFFFH` (16 K addresses) and the chip has 8 K cells, so RAM1 appears **twice**: at `8000H – 9FFFH` and at `A000H – BFFFH`. The second copy is where RAM2 sits, so both chips drive the bus together over **`A000H – BFFFH`** (8192 addresses): a bus conflict.
- **P3:** (a) `64 M = 2^26` cells, so 26 address bits on `26 / 2 =` **13 pins**. (b) `2^13 =` **8192 rows**. (c) `16 ms / 8192 =` **1.953125 µs**. (d) `30 ns / 1.953125 µs =` **1.536 %**. (e) `ΔV = (1.5 / 2) × 30 / (30 + 270) = 0.75 × 0.1 =` **75 mV**.
- **P4:** (a) Opcode `ceil(log2 90) = 7` bits (64 is too few); each register `ceil(log2 28) = 5` bits (16 is too few); the immediate gets `24 - 7 - 5 - 5 =` **7 bits**: unsigned **0 to 127**, signed **−64 to 63**. (b) The three-address opcode field has `8 - 3 × 2 = 2` bits, so 4 patterns; 2 are used, 2 are left; `2 × 4 = 8` patterns for the next level, 5 are used, 3 are left; `3 × 4 = 12`, 10 are used, 2 are left; `2 × 4 =` **8** zero-address instructions (I counted them over all 256 words).
- **P5:** (a) EA 40, operand `M[40] =` **500**. (b) EA `M[40] = 500`, operand `M[500] =` **61**. (c) EA `R1 = 500`, operand **61**. (d) EA `40 + 20 = 60`, operand **8**. (e) EA `300 + 40 = 340`, operand **29**. (f) `R1` becomes `500 - 2 = 498` first, so EA 498 and operand **4**. (g) **1, 2 and 1** reads. (h) The stack after the pushes holds 9, 4, 6 (6 on top). `POP A` gives `A = 6`, `POP C` gives `C = 4`, `PUSH A` puts 6 back, `POP B` gives `B = 6`: **`A = 6, B = 6, C = 4`**, and **one** item (the 9) is left.
- **P6:** (a) The clock period is `140 + 15 =` **155 ps**. Pipelined: `(200 + 4 - 1) × 155 =` **31465 ps**; not pipelined: `200 × 450 =` **90000 ps**; the speed-up is `90000 / 31465 =` **2.86**, and its limit is `450 / 155 =` **2.90**, well below 4 because the stages are unbalanced and the registers cost 15 ps. (b) With forwarding there is no stall: `3 + 5 - 1 =` **7** cycles. Without it, the `SUB` waits for the write-back of `R1` (2 bubbles) and the `AND` waits for that of `R4` (2 more): **11** cycles. (c) `CPI = 1 + 0.18 × 0.55 × 2 =` **1.198**, and the time is `1.198 × 5 × 10^8 / (2 × 10^9) =` **0.2995 s**.

(`tools/verify_de12.py` recomputes all six from the models of this day and compares the results with the values above.)

</details>

---

## 19. The mistakes that cost marks (checklist)

1. **Taking the number of address lines for the number of locations.** `n` lines give `2^n` locations: 16 K bytes need **14** lines, not 16 (§1, 2020 Q19).
2. **Forgetting the `- 1` in the last address** (`last = first + size - 1`), or adding a size written in decimal to an address written in hexadecimal (§1, 2026 Q42).
3. **Reading K as 1000.** In memory questions `K = 1024 = 400H` and `M = 100000H` (§1).
4. **Counting the data width in a decoder.** The single decoder of a `32K × 16` memory has `2^15` gates, not `2^19`; a split decoder has about `2 × 2^(n/2)` (§2, 2021 Q12).
5. **Counting the chips by bits only.** The chip count is depth × width, and the decoder has `log2(depth)` inputs (§3).
6. **Partial decoding: forgetting that every ignored line doubles the copies** (`2^k`), or missing the **conflict** when another chip is selected by the line that was ignored (§4).
7. **Saying that SRAM needs refresh, or that a DRAM read leaves the bit intact.** The SRAM loop restores itself; the DRAM read is destructive and the sense amplifier writes the bit back; and the latch has **three** states of which **two** are stable (§6, §7).
8. **Using the refresh period as the interval between row refreshes.** The interval is the period divided by the number of rows (`64 ms / 8192 = 7.8125 µs`); and a DRAM needs only **half** the address pins (§7).
9. **Rounding a field width down.** `log2 24 = 4.58` needs **5** bits; the immediate is **what is left**; unsigned and signed ranges differ by a factor of 2 (§10, 2024 Q27).
10. **Expanding opcodes: subtracting before multiplying.** At each level the free patterns are multiplied by `2^(operand field)` first and the instructions of the level are subtracted after (§10).
11. **PC-relative from the wrong address.** The offset is added to the address of the **next** instruction, and it counts bytes or instructions as the question says (§11).
12. **Auto-increment and auto-decrement in the wrong order, or with the wrong step.** Decrement **first**, increment **after**; the step is the operand size (§11).
13. **Stack order and step.** The **last** item pushed comes out first; and `SP` moves by 1, 2 or 4 as the item size says (§12, 2021 Q32).
14. **Flags: mixing the carry with the overflow, or the borrow with the carry.** `C` after `A - B` computed as `A + B' + 1` is **1 for no borrow**; check the question's convention; unsigned comparisons use `C` and `Z`, signed ones use `N xor V` (§13).
15. **Two drivers on the one bus in the same control step**, or a load from a bus that nobody drives (§14).
16. **Pipeline arithmetic.** `n + k - 1` cycles, not `n k`; the speed-up is below `k`; the clock is the slowest stage **plus** the register overhead; the non-pipelined time has **no** overhead (§16).
17. **Stall counts without stating the conventions** (forwarding? split register file? where is the branch decided?), and forgetting that the **load-use bubble remains** even with forwarding (§16.2).
18. **CPI: forgetting the fractions or the probabilities** (`1 + Σ fraction × probability × bubbles`), and quoting MIPS without the `10^6`; Gate-O-Pedia's MIPS lacks it and its "latency" means the interval between inputs, so **use the definition the question gives** (§16.3).

---

## 20. One-page formula sheet (copy this)

```
SIZES        n address lines -> 2^n words; capacity 2^n x m bits.  K = 2^10 = 400H, M = 2^20 = 100000H, 64K = 10000H, 256K = 40000H.
             lines = ceil(log2 locations); byte-addressed or word-addressed? read the question.  last = first + size - 1 (subtract the 1 from the start first).
DECODERS     single n-to-2^n decoder: 2^n AND gates (the width m does not matter).  Row + column decoders (n/2 + n/2): about 2 x 2^(n/2) gates.
CHIPS        chips = (words wanted / words per chip) x (width wanted / width per chip).  A chip of c lines takes the c LOW CPU lines; the others go to the
             decoder (log2(depth) inputs).  N CPU lines, chip of c lines selected by d lines: window 2^(N-d) addresses, copies 2^(N-c-d); two chips enabled
             by the same address = bus conflict.
ROM          mask (factory), PROM (once), EPROM (UV, whole chip), EEPROM (electric, byte), flash (electric, block); non-volatile; = decoder + OR array.
SRAM         6T: two cross-coupled inverters + two access transistors; 3 states of the loop (low, middle, high), 2 stable; no refresh; read does not disturb.
DRAM         1T1C; read destroys the bit (sense amplifier restores it); refresh interval = period / rows; fraction = rows x t_row / period;
             charge sharing dV = (V_DD/2) x C_s / (C_s + C_BL); the address comes in two halves on n/2 pins: row (RAS), then column (CAS).
FORMATS      field bits = ceil(log2 count); immediate = word - opcode - all register fields; unsigned 0 .. 2^w - 1, signed -2^(w-1) .. 2^(w-1) - 1.
             expanding opcodes (operand field a bits): free_next = free x 2^a - used; zero-address count = last free x 2^a.
ADDRESSING   immediate: operand in the instruction.  direct: EA = field.  indirect: EA = M[field] (2 reads).  register: operand = R.
             register indirect: EA = R.  indexed: EA = field + index register.  base: EA = base register + displacement.
             PC-relative: EA = (address of the NEXT instruction) + offset.  auto-increment: EA = R, then R += size.  auto-decrement: R -= size, then EA = R.
STACK        PUSH: SP <- SP - size, M[SP] <- R.  POP: R <- M[SP], SP <- SP + size.  Last in, first out.
             Postfix: number -> push; operator -> pop two (the top is the right operand), push the result.
ALU FLAGS    A - B = A + B' + 1: C = 1 means no borrow (A >= B unsigned).  V = carry into the sign bit xor carry out of it.
             Unsigned:  A<B = C',  A<=B = C' + Z,  A>B = C Z',  A>=B = C.     Signed:  A<B = N xor V,  A<=B = Z + (N xor V),  A>B = Z'(N = V),  A>=B = (N = V).
DATA PATH    one bus: one driver per step (Rout), any number of loads (Rin); ALU inputs Y and the bus, result in Z; fetch = 3 steps; ADD R1,R2 = 3 + 3 = 6.
CONTROL      hardwired = gates: fast, rigid.  Micro-programmed = control store (ROM) + micro-PC: flexible, slower.  Control store = words x word width;
             horizontal = one bit per signal (wide, no decoding); vertical = encoded fields (narrow, needs decoders, slower).
PIPELINE     n instructions, k stages, no stalls: n + k - 1 cycles; speed-up n k / (n + k - 1) < k.  Clock = max(stage delay) + register overhead.
             Not pipelined: sum of the stage delays.  S_max = t_n / t_p.  Throughput 1 / t_p; latency of ONE instruction = k t_p (handbook: "latency" = t_p).
             Hazards: data (forwarding cures all but the load-use bubble = 1), control (penalty = stages before the branch is decided), structural (one memory port).
             CPI = 1 + sum(fraction x probability x bubbles);  time = n x CPI x clock period;  MIPS = f / (CPI x 10^6).
```

---

## 21. Self-test before you move to D13

You are ready if you can, **without looking**:

- [ ] give the number of address lines, the capacity in bytes and the last address of a block from its size and its start, in hexadecimal
- [ ] count the AND gates of a single decoder and of a row-and-column pair
- [ ] find the number of chips of a memory and write the address map of chips that a decoder selects
- [ ] count the copies and the conflicts of a partly decoded chip
- [ ] order the ROM, PROM, EPROM, EEPROM and flash by how they are written and erased
- [ ] draw the 6-transistor SRAM cell, name the three states of its loop and say which two are stable
- [ ] explain the DRAM read by charge sharing, compute the swing, the refresh interval and the refresh overhead, and say why the address pins are shared
- [ ] cut an instruction word into fields, give the largest immediate and count the opcodes of an expanding scheme
- [ ] compute the effective address, the operand and the memory reads of each addressing mode, and trace PUSH and POP
- [ ] subtract with the flags `N, Z, C, V` and read the signed and unsigned comparisons from them
- [ ] write the control steps of `ADD R1, R2` on a one-bus data path, and compare hardwired with micro-programmed control (including the size of a control store)
- [ ] count the cycles of a short program on the 5-stage pipeline under stated conventions, and compute CPI, the clock and the speed-up
- [ ] solve the five past-year questions of §17 from the paper
- [ ] score at least 17/20 on `DE12_Conceptual_Questions.md`

**D13 preview: digital revision and a mock test.** Day 13 pulls the whole Digital Electronics part together: a **map of every past-year digital question (2019 – 2026)** to the day and section that teaches it, a **master formula sheet**, a **method chooser** ("which technique for which kind of question"), 20 mixed conceptual questions and a **25-question timed mock test** (`DE13_Digital_Revision.md`, `DE13_Conceptual_Questions.md`, `DE13_Mock_Test.md`). Bring the formula sheets of D1 – D12.

---

## 22. Sources and further reading

**Pages read for this note.**

- **Gate-O-Pedia notes** (`01_Notes/GateOPedia_EC_ShortNotes_PW_2022.pdf`; footer "GATE WALLAH ELECTRONICS & COMMUNICATION HANDBOOK"), the **Computer Organization** chapter, **pp. 10.1 – 10.20** (PDF pages 701 – 720): **all twenty pages viewed as page images**, and pp. 10.2 – 10.11 also read as text. They contain: architecture against organization, the Von Neumann machine and floating-point numbers with a biased exponent (pp. 10.1 – 10.3; **not used**, they are number representation and outside the syllabus lines of this day); the CPU, memory, I/O and buses, the registers (accumulator, status register, instruction register, program counter, stack pointer, address and data registers) and the accumulator-based, register-based, register-or-memory and stack-based machines (pp. 10.4 – 10.7); the kinds of instruction and the 3-, 2-, 1- and 0-address formats with an 8-bit example (pp. 10.8 – 10.10); the instruction cycle and the **addressing modes** with a worked example of eight of them (pp. 10.11 – 10.15); CPI, execution time, MIPS, one line each on the ALU and the control unit, parallel processing and Flynn's classification (pp. 10.15 – 10.16); and **pipelining**: the `A_i × B_i + C_i` example in three segments, the cycle count `(k + n - 1) t_p`, the speed-up and its limit, the synchronous pipeline with register delays, latency and throughput (pp. 10.17 – 10.20). **The handbook has nothing on ROM, SRAM, DRAM or the other memory types**: a keyword search of the text layer of the whole 751-page file (SRAM, DRAM, ROM, RAM, EPROM, EEPROM, flash memory, random access, memory chip, memory bank) finds memory only in two remarks about decoders (p. 5.35: enable signals for "selecting different banks of memory" and "enabling different rows of memory chips depending on address"; p. 5.37: decoders "activate a particular memory location"), in the "memory elements" of flip-flops and in the list "Memory: primary memory, secondary memory" of the chapter above. So **ROM, SRAM, DRAM, the ALU flags, the data path, the control unit and the stack come from Wikipedia and from derivation here**. **Things found wrong or loose on those pages:** (1) **latency** (p. 10.20) is defined as "the time after which the machine takes next input", `t_n` without a pipeline and `t_p` with one: that is the **interval between inputs**, not the time one input needs to get through (`k t_p`), which is the meaning of D8 and of this note (§16.3); the throughput formulas agree; (2) the **MIPS** formulas (p. 10.16) have no `10^6`, so as printed they give instructions per second; (3) the box on p. 10.19 reads "`t_n` = sum of all reg delay" but adds the four **segment** delays (10 + 12 + 8 + 9 = 39 ns), as the text under 5.4 says; (4) the chart of p. 10.11 lists a **base register** mode that no page describes; (5) in the example table of p. 10.15 the effective address of the **immediate** mode is given as 201 (where the operand sits; strictly there is none) and the operand of the **PC-relative** row is left as "-" although the snapshot holds 325 at address 702 (the rest of the example I ran, and it agrees with §11: the check is in the script); (6) on p. 10.9 the opcode list ends "1 1 1 → ADD" after "0 0 0 → ADD"; (7) typing slips: "Mamtissa", "memory white" for "memory write", "Used t store", "add dield", "Bug" for "Bus" in the bus figure (p. 10.4), and an unfinished excess-8 table (p. 10.2). Flynn's classification (p. 10.16) is not on this day's syllabus lines; I did not use it and did not check it. The page examples that I did use (the 8-bit format, the eight modes, the 3-segment table, the 10, 12, 8, 9 ns pipeline) agree with my models.
- **Wikipedia, read as text extracts by a web-fetch assistant** (a model read each page for me; **it returned the page text verbatim for roughly the first 40,000 characters and a machine summary for the rest**). *Addressing mode*, *Arithmetic logic unit*, *Control unit*, *Microcode* and *Instruction set architecture*: **article bodies verbatim**. *Instruction pipelining* (89.6 k characters), *Classic RISC pipeline* (70.5 k), *Hazard (computer architecture)* (56.6 k), *Cycles per instruction* (48.8 k) and *Memory address* (52.1 k): the **first 40,000 characters verbatim** (the assistant reported that this holds the article body and that the rest is references and navigation; I could not check that). **For *Read-only memory*, *Static random-access memory*, *Dynamic random-access memory* and *Flash memory* the verbatim part was mostly navigation, infobox and contents, so I have only a machine summary of their bodies**; the facts that I took from them (the 6-transistor SRAM cell; the 1-transistor, 1-capacitor DRAM cell and its destructive read; refresh every 64 ms or less, or one row about every 7.8 µs; RAS and CAS; the ROM family and flash erasing in blocks) are **summary-level**, and each is also a standard textbook fact that I checked by script where it is a number. The ROM page says that flash was "invented 1984" while the flash page's infobox says "Released 1980"; **I could not resolve it** and the note gives no date. *Intel 8085*: the first 39,951 of 95,432 characters verbatim (the 16-bit address width and 8-bit data width, the registers, and the rules `PUSH: SP <- SP - 2`, `POP: SP <- SP + 2`, `CALL` and `RET`); the machine summary of the rest contradicted the verbatim text and **was not used**. The page does **not** give the size of the address space (`2^16 = 65536` bytes is my arithmetic) and does not say that the stack "grows downward" (that is the usual convention, which I applied). The pipelining pages give the stage names, the hazard kinds, forwarding, the load-use bubble, the branch penalty and CPI, but **no speed-up formula and no rule "clock = slowest stage plus overhead"**; the handbook gives both (pp. 10.18 – 10.19). The *Memory address* page says that the IBM 7090 had "2^15 36-bit words, approximately 128 kilobytes", which does not match the arithmetic (147456 bytes); the reader noticed it, I did **not** re-check it and did not use it. Several of these pages carry maintenance banners ("needs more citations") or inline tags (`[citation needed]`, `[dubious]`, `[failed verification]`): I used them for definitions and for facts that I could also check by script.
- **The past-year questions:** the question papers and answer keys in `02_Previous_Year_Papers/` (§17 says how I searched them). The 2019 – 2021 papers have **no text layer**: I used OCR and viewed the page images of the three questions of those years, so a question may have been missed there. **Not found anywhere in 2019 – 2026: a question on the SRAM or DRAM cell, the ROM types, the ALU flags, the data path, the control unit or instruction pipelining.**

**Not on those pages, so derived here and verified in this repository** (`tools/verify_de12.py` with `tools/de12_lib.py`; figures by `tools/make_figures_de12.py` with `tools/mem_draw.py`): the decoder gate counts, with decoders built gate by gate and tried on every address; the chip maps, with all `2^n` CPU addresses tried against the chip selects (copies, holes and conflicts); the ROM look-up tables; the SRAM latch from two square-law CMOS inverters (the three states, their loop gain, 128 parameter sets, and the latch dynamics); the DRAM charge sharing, retention and refresh numbers; the instruction cycle on a toy accumulator machine; the field widths and the expanding opcodes counted over every word; the addressing modes on a snapshot; the stack machine; the ALU flags on every pair of 4-bit and of 8-bit operands; the one-bus data path and a micro-programmed machine that runs the same program; the **two pipeline models** (a scheduling recurrence and a cycle-by-cycle simulator) compared on 3000 random programs under 48 conventions; the handbook's own examples; the five past-year questions; and the 20 conceptual questions and 6 practice problems.

**Limits.** The **cell models are idealised**: the SRAM inverter is a square-law model with the parameters stated in §6, and the numbers of the DRAM examples (`C_s = 25 fF`, `C_BL = 250 fF`, a retention time of 75 ms) are **round numbers chosen for the examples, not datasheet values**; **only the 54.5 mV and the three states of the latch are computed**, and the shapes of the DRAM waveforms in figure 9 and the time scale of the latch in figure 8 are illustrative. The remarks that EEPROM erases byte by byte, the practical design remarks about SRAM (the sense amplifier, a write driver stronger than the cell, the pre-charge), the typical refresh and leakage figures, the "usual use" row of §8 and the remark that x86 processors set their carry flag on a **borrow** (the opposite convention to the `C` of §13) are the usual textbook statements; **I did not check them against the pages above or compute them**. **Pipeline stall counts depend on the conventions of §16.2** (forwarding, split register file, where a branch is decided, one memory port); my two models agree with each other, which shows that each implements the stated conventions, **not** that an exam uses the same ones, so state your conventions in every answer. The data path and the control unit are the textbook single-bus design, not a real processor, and the 8085 appears only through its address width and its stack rules. **Not covered:** caches, virtual memory, interrupts, I/O, floating-point arithmetic and multiplication or division hardware (the syllabus lines of this day do not name them, and the past-year search found none). The Gate-O-Pedia errors above are my reading of the page images. The 2019 – 2021 papers are image-only (see above), and **D12 has only five past-year questions, 7 marks**: the day teaches more than the exam has asked so far. **I did not read a textbook for this note.**

**Recommended practice:** the memory and computer-organization chapters of a digital-design text (for example M. Morris Mano, *Digital Logic and Computer Design*, and Mano and Kime, *Logic and Computer Design Fundamentals*), the pipelining chapter of Hennessy and Patterson, *Computer Organization and Design*, and an NPTEL course on computer organization; I did **not** read them for this note.
