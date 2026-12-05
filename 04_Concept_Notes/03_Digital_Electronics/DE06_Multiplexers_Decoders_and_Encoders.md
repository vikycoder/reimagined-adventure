# Digital Day 6 — Multiplexers, Decoders and Encoders

**Covers:** the 2:1 and 4:1 multiplexer (equations, gate and transistor counts, select lines) · multiplexer trees and the count `(N − 1)/(m − 1)` · implementing functions with multiplexers (Shannon expansion, the residue method, any 3-variable function on a 4:1 multiplexer, any 4-variable function on an 8:1) · decoders (minterm generators, gate counts, enable and active-low outputs, the 74138) · functions from decoders · cascading decoders · demultiplexers · encoders and what goes wrong when two lines are active · priority encoders (the 4-input table, a 16-line tree, the 74148) · ROM, PLA and PAL as function generators · the static-1 hazard of the AND-OR multiplexer
**Matches:** D6 of `03_Study_Plans/Digital_Electronics_13_Day_Plan.md` (Gate-O-Pedia pp. 5.31 – 5.40; **the notes cover the multiplexer, demultiplexer, decoder, encoder and priority encoder; they have no ROM, PLA or PAL**, which come from Wikipedia and are verified here)
**Time:** about 6 hours in total
**Companion:** `DE06_Conceptual_Questions.md`, 20 GATE-style conceptual questions with solutions
**Needs from earlier days:** D2 (minterms and canonical forms §4, NAND as a universal gate §5), D3 (minterm lists, don't-cares §4, static hazards §8), D4 (gate transistor counts, pass transistors and transmission gates §5), D5 (the carry as a multiplexer, `Cout = (A ⊕ B) ? Cin : A`).

> **Why this day matters.** The plan's past-year list puts **five** questions on this day: 2020 Q10, 2022 Q19 and 2023 Q23 (1 mark each) and 2024 Q40 and 2026 Q48 (2 marks each), **7 marks** in all. Four of the five are one skill: read a multiplexer whose data inputs are tied to constants or variables and write the function (§3, §13). The fifth, 2024 Q40, is a **priority encoder** whose output bit has to be minimised with a don't-care (§9). The GATE 2027 syllabus in this repository (`00_Syllabus/GATE2027_EC_Syllabus.pdf`) names **"multiplexers, decoders"** under combinatorial circuits; it does **not** name encoders or PLAs (ROM appears under semiconductor memories, D12). So **§1–§7 are the core** of the day, §8–§10 are a short and safe extension (2024 did ask a priority encoder), and §11 (ROM, PLA, PAL) and §12 (a hazard) are lower priority. The day is also machinery for later days: the multiplexer is the Shannon expansion in hardware, the decoder is the address decoder of every memory (D12), and a latch is a multiplexer with its output fed back (D7).

Every number in this note is recomputed by `tools/verify_de06.py`: the multiplexers, decoders, encoders and priority encoders are gate-level netlists (written with `tools/arith_lib.py`) or small functional models, tested on **all** inputs (or on all inputs of a smaller size plus random samples); the transmission-gate multiplexer is solved with the switch-level simulator of D4; "every function of 3 variables fits a 4:1 multiplexer and every function of 4 variables an 8:1" is checked on **all 256 and all 65,536 functions**; the 74138 decoder and the 74148 priority encoder are modelled from the function tables of the Texas Instruments data sheets and cascaded; the hazard is found by an event-driven simulation; and the five past-year questions are solved by simulation and compared with the official answer keys.

## How to use this note

| Step | What | Time |
|---|---|---|
| 1 | Read §1–§3 (multiplexers, trees, functions). **Redo the residue method of §3.2 on a function of your own** with the page covered | 70 min |
| 2 | Read §4–§6 (decoders, functions from decoders, cascading) | 60 min |
| 3 | Read §7–§10 (demultiplexers, encoders, priority encoders) | 50 min |
| 4 | Read §11–§12 (ROM, PLA, PAL; the multiplexer hazard). Lower priority | 30 min |
| 5 | Do §13: the five past-year questions. Try each from the paper first | 30 min |
| 6 | Do §14 practice problems, then read §15 (mistakes) | 50 min |
| 7 | Take the **20 conceptual questions** (timed, then review the ones you missed) | 40 min |
| 8 | Copy §16 onto your Digital formula sheet | 10 min |

---

## 1. The multiplexer

### 1.1 The 2:1 multiplexer

A **multiplexer** (MUX, "data selector") connects **one of several data inputs** to a single output. The **select** inputs, read as a binary number, say which one. The smallest, the 2:1, has data inputs `D0`, `D1`, one select `S`, and

```
Y = S'·D0 + S·D1          (S = 0 selects D0, S = 1 selects D1)
```

It is a two-position switch (panel c of the figure), built as an AND-OR circuit (panel b): two AND gates, one OR gate and one inverter.

![Multiplexer basics](figures/de06_mux_basics.png)

### 1.2 Four ways to build it

| Construction | Parts | Transistors | Output levels |
|---|---|---|---|
| AND-OR | 2 AND2, 1 OR2, 1 NOT | 20 (6 + 6 + 6 + 2) | full 0 and 1 |
| NAND-NAND | 3 NAND2, 1 NOT | 14 (3 × 4 + 2) | full 0 and 1 |
| Transmission gates | 2 transmission gates, 1 NOT | 6 | full 0 and 1 |
| nMOS pass transistors | 2 nMOS, 1 NOT | 4 | a 1 is degraded to `V_DD − V_Tn` |

The first two are what you draw in an exam, the transmission-gate form is what a CMOS library uses (D4 §5.2), and the nMOS version shows why a lone pass transistor is not enough (D4 §5.1). I solved both transistor circuits with the switch-level simulator of D4 on all 8 input combinations: the transmission-gate multiplexer gives a full level for every input, the nMOS-only one a weak 1.

### 1.3 The 4:1 multiplexer and the number of select lines

```
Y = S1'S0'·I0 + S1'S0·I1 + S1S0'·I2 + S1S0·I3
```

Built as an AND-OR circuit it is four AND3 gates, one OR4 and two inverters: **7 gates, 18 gate inputs** (2 + 12 + 4). The select lines are **binary-weighted**: `S1` is the MSB, so `S1 S0 = 10` selects `I2`. `N` data inputs need `⌈log₂ N⌉` select lines:

| Data inputs `N` | 2 | 3 – 4 | 5 – 8 | 9 – 16 | 17 – 32 |
|---|---|---|---|---|---|
| Select lines | 1 | 2 | 3 | 4 | 5 |

Standard parts exist for the common sizes; for example the SN74HC151 is an 8:1 multiplexer with an **active-low strobe** `G` (a high strobe forces the output `Y` low) and two complementary outputs `Y` and `W`. A multiplexer with an enable (strobe) pin is the building block of §2.3.

### 1.4 One multiplexer can replace any gate

Write `MUX(s; d0, d1)` for a 2:1 multiplexer with select `s` (it outputs `d0` when `s = 0` and `d1` when `s = 1`). With the constants 0 and 1 on the data inputs:

| Function | As a 2:1 multiplexer | Why |
|---|---|---|
| `x'` | `MUX(x; 1, 0)` | `x = 0` gives 1, `x = 1` gives 0 |
| `x·y` | `MUX(x; 0, y)` | `x = 0` gives 0, `x = 1` passes `y` |
| `x + y` | `MUX(x; y, 1)` | `x = 0` passes `y`, `x = 1` gives 1 |
| `x ⊕ y` | `MUX(x; y, y')` | `x = 0` passes `y`, `x = 1` passes `y'` |
| `(x ⊕ y)'` | `MUX(x; y', y)` | the two data inputs swapped |
| `(xy)'` | `MUX(MUX(x; 0, y); 1, 0)` | AND, then NOT: two multiplexers |

So **one 2:1 multiplexer plus the constants 0 and 1 is a functionally complete set** (all six rows checked on every input). That is the practical content of the next idea.

### 1.5 The multiplexer is the Shannon expansion

Any function can be split on one variable `x`: `f = x'·f(x=0) + x·f(x=1)`. This is **exactly** a 2:1 multiplexer with select `x` whose data inputs are the two **cofactors** `f(x=0)` and `f(x=1)` (Boole's expansion theorem, also called the Shannon expansion). I checked it for all 256 functions of three variables and for each of the three variables. Splitting again on a second variable gives a 4:1 multiplexer, and so on. §3 turns this into a method. You have met it before: the carry of the full adder is a multiplexer, `Cout = (A ⊕ B) ? Cin : A` (D5 §1.2), and the carry-select adder of D5 is a row of multiplexers.

---

## 2. Larger multiplexers from smaller ones

### 2.1 How many multiplexers? `(N − 1)/(m − 1)`

![Multiplexer trees](figures/de06_mux_tree.png)

A **tree** of `m:1` multiplexers makes an `N:1` multiplexer when `N = m^k`: the first level has `N/m` multiplexers, the next `N/m²`, and so on down to one. The total is a geometric series:

| Target | Built from | Count |
|---|---|---|
| 8:1 | 2:1 | 4 + 2 + 1 = **7** |
| 16:1 | 2:1 | 8 + 4 + 2 + 1 = **15** |
| 32:1 | 2:1 | 16 + 8 + 4 + 2 + 1 = **31** (the example of Gate-O-Pedia p. 5.33) |
| 64:1 | 2:1 | **63** |
| 16:1 | 4:1 | 4 + 1 = **5** |
| 64:1 | 4:1 | 16 + 4 + 1 = **21** |
| 256:1 | 4:1 | 64 + 16 + 4 + 1 = **85** |
| 64:1 | 8:1 | 8 + 1 = **9** |
| 512:1 | 8:1 | 64 + 8 + 1 = **73** |

**The rule:** `(N − 1)/(m − 1)`. There is a one-line reason, which also works for **mixed** trees: every `m:1` multiplexer turns `m` lines into one, so it removes `m − 1` lines, and a tree must reduce `N` lines to 1; hence `Σ (mᵢ − 1) = N − 1`. A check on the mixed cases: an 8:1 from two 4:1 and one 2:1 (as on Wikipedia) has `2 × 3 + 1 = 7 = 8 − 1`; a **128:1 from 8:1 and 2:1** multiplexers needs 16 + 2 = 18 eight-to-one and one 2:1 (first level 128/8, second level 16/8, last level 2/2): `18 × 7 + 1 = 127`.

### 2.2 Which select bits go where

The **low-order** select bits drive the **first** level (the multiplexers next to the data inputs) and the **high-order** bits the **last** level. For a 16:1 multiplexer from five 4:1: `S1 S0` go to the four first-level multiplexers and `S3 S2` to the last one; I tested the tree against the flat 16:1 multiplexer for every select code with random data (and the same for six other trees).

What if the two pairs are **interchanged**? The tree then selects input number `4·(S1 S0) + (S3 S2)` instead of `4·(S3 S2) + (S1 S0)`: the data inputs behave like a 4 × 4 grid read the wrong way round (a transpose). The two numbers agree only on the diagonal, `S3 S2 = S1 S0`, so **only 4 of the 16 select codes** (0, 5, 10 and 15) still give the right output. A second consequence of the tree: the **high-order selects have the shortest path** to the output. In an 8:1 tree of 2:1 multiplexers (7 of them) the path from `D0` or `S0` crosses 3 multiplexers, from `S1` 2, from `S2` only 1.

### 2.3 The enable method (Gate-O-Pedia p. 5.33)

A multiplexer with an **enable** `E` outputs `E · D(S)`. An 8:1 multiplexer can be made from **two 4:1 multiplexers with enable**, an inverter and an OR gate: `S2'` enables the first, `S2` the second, both get `S1 S0`, and the OR of the two outputs is the result (the disabled one outputs 0). I checked all 2048 inputs. The same idea scales to any size: the high select bits are decoded (§4) into the enables of the lower-order multiplexers, and the outputs are ORed.

---

## 3. Implementing functions with multiplexers

![Implementing functions with multiplexers](figures/de06_mux_function.png)

### 3.1 The direct method

A function of `n` variables fits a **`2ⁿ : 1` multiplexer**: the variables go to the select lines, and data input `k` is tied to the truth-table value `f(k)`, a constant 0 or 1. It always works and needs no thinking; this is also how a look-up table works (a multiplexer whose data inputs are stored bits). The saving comes from the next idea.

### 3.2 The residue method: `n` variables on a `2ⁿ⁻¹ : 1` multiplexer

Put `n − 1` of the variables on the select lines and use the remaining variable `x` as the **data variable**.

1. Write the truth table so that the rows with the **same select values** are paired: the two rows differ only in `x`.
2. For each pair read `(f at x = 0, f at x = 1)` and apply the rule of panel (b):

| `f` at `x = 0` | `f` at `x = 1` | Data input |
|---|---|---|
| 0 | 0 | `0` |
| 1 | 1 | `1` |
| 0 | 1 | `x` |
| 1 | 0 | `x'` |

3. Connect those four possible signals (the constants, `x` and `x'`) to the data inputs, in the order of the select code.

**Example (panel a):** `f = Σm(1, 2, 6, 7)` with selects `A` (`S1`) and `B` (`S0`) and data variable `C`. The pairs of rows are `AB = 00`: `f(C = 0) = 0`, `f(C = 1) = 1`, so `C`; `AB = 01`: `1, 0`, so `C'`; `AB = 10`: `0, 0`, so `0`; `AB = 11`: `1, 1`, so `1`. The data inputs are **`(C, C', 0, 1)`**.

Because each pair is one of the four patterns, this works for **every** function: a 4:1 multiplexer with data inputs from `{0, 1, C, C'}` gives `4⁴ = 256` assignments, and they are exactly the 256 different functions of three variables, **each once**; an 8:1 multiplexer with data inputs from `{0, 1, D, D'}` gives `4⁸ = 65,536` assignments, exactly all the functions of four variables. (I generated every assignment and compared the truth tables.) The only extra part you may need is **one inverter** for `x'`.

### 3.3 The choice of the data variable

Any variable can play the data role; the data inputs change. The same `f = Σm(1, 2, 6, 7)` (panel c):

| Data variable | Selects (MSB first) | `I0` | `I1` | `I2` | `I3` |
|---|---|---|---|---|---|
| `C` | `A`, `B` | `C` | `C'` | `0` | `1` |
| `B` | `A`, `C` | `B` | `B'` | `B` | `B` |
| `A` | `B`, `C` | `0` | `A'` | `1` | `A` |

All three realise `f`. If you want to avoid the inverter, try the other variables: with `C` as the data variable only `3⁴ = 81` of the 256 functions of three variables (those whose data inputs are all in `{0, 1, C}`) are inverter-free, but if you may choose which of `A`, `B`, `C` is the data variable, **155** of the 256 are.

### 3.4 Two classic examples

- **Majority** of `A, B, C` with selects `A, B`: `AB = 00` gives 0 (at most one input is 1), `AB = 11` gives 1, and `AB = 01` or `10` is decided by `C`. Data inputs **`(0, C, C, 1)`**, no inverter.
- **`A ⊕ B ⊕ C`** with selects `A, B`: `AB = 00` gives `C`, `01` gives `C'`, `10` gives `C'`, `11` gives `C`. Data inputs **`(C, C', C', C)`**, one inverter.

### 3.5 Four variables on an 8:1 multiplexer (panel d)

`F = Σm(1, 3, 4, 11, 12, 13, 14, 15)` of `A B C D`, with selects `A B C` (`S2 S1 S0`) and data variable `D`. The pairs `(F at D = 0, F at D = 1)` are `ABC = 000`: `(0, 1)` so `D`; `001`: `(0, 1)` so `D`; `010`: `(1, 0)` so `D'`; `011`: `(0, 0)` so `0`; `100`: `(0, 0)` so `0`; `101`: `(0, 1)` so `D`; `110`: `(1, 1)` so `1`; `111`: `(1, 1)` so `1`. The data inputs `I0` to `I7` are **`(D, D, D', 0, 0, D, 1, 1)`**: one multiplexer and one inverter for a four-variable function.

---

## 4. Decoders

### 4.1 The decoder and its cost

![Decoders](figures/de06_decoder.png)

An **`n`-to-`2ⁿ` decoder** has `n` inputs and `2ⁿ` outputs; output `k` is the **minterm** `m_k` of the inputs, so for every input code **exactly one output is 1**. It is a row of AND gates fed by the true and complemented inputs:

| Decoder | Gates (AND form) | Gate inputs |
|---|---|---|
| 2:4 | 4 AND2 + 2 NOT | 10 |
| 3:8 | 8 AND3 + 3 NOT | 27 |
| 4:16 | 16 AND4 + 4 NOT | 68 |
| 5:32 | 32 AND5 + 5 NOT | 165 |

(`n·2ⁿ + n` gate inputs.) A multiplexer selects one **input** by a code, a decoder points at one **output** by the same code; a decoder with its outputs ANDed with data is a multiplexer's selection logic (the AND gates of §1.3).

### 4.2 Enable and active-low outputs

With an **enable** `E` each output is `Y_k = E · m_k`: when `E = 0` all outputs are 0. Many real decoders have **active-low outputs**: output `k` is **0** for the selected code and 1 otherwise, `Ȳ_k = (E · m_k)'`, so every output is a **NAND** (a 3:8 decoder with enable and active-low outputs is 8 NAND4 and 3 NOT). When the decoder is disabled all outputs are 1. A bar or a small circle on a pin means active low.

### 4.3 Predecoding and decoders from decoders

A 4:16 decoder can be built from **two 2:4 decoders** (one on `A3 A2`, one on `A1 A0`) and **16 AND2 gates**: 24 AND2 + 4 NOT = 28 gates, 52 gate inputs, and no gate larger than 2 inputs, against 20 gates, 68 gate inputs and AND4 gates in the single stage. Fewer, smaller gates, but an extra level.

Decoders with an enable can also be **stacked**: the high-order input bits go to a first decoder whose outputs are the enables of second-level decoders, and the low-order bits go to all of them in parallel:

| Target | Built from | Number of decoders |
|---|---|---|
| 4:16 | one 2:4 + four 2:4 | 1 + 4 = 5 |
| 5:32 | one 2:4 + four 3:8 | 1 + 4 = **5** |
| 6:64 | one 3:8 + eight 3:8 | 1 + 8 = 9 |

I checked all codes of each. This is the memory-address decoding of D12.

### 4.4 The 74138

The SN74HC138 is a widely used 3:8 decoder. Its pins:

| Pin | Meaning |
|---|---|
| `A`, `B`, `C` | select inputs (`C` is the MSB) |
| `G1` | enable, **active high** |
| `G2A`, `G2B` | enables, **active low** |
| `Y0` … `Y7` | outputs, **active low** |

The chip is enabled only when **`G1 = 1`, `G2A = 0` and `G2B = 0`**; then output `Y_k` goes low for `CBA = k`. In every other case all eight outputs are high. Of the `2⁶ = 64` combinations of `(G1, G2A, G2B, C, B, A)`, exactly **8** make an output low and the other **56** leave all eight outputs high. My model reproduces all 11 rows of the function table of the Texas Instruments data sheet (the 3 disabled rows with every don't-care value and the 8 enabled rows). The data sheet says that the three enables "reduce the requirement for external gates or inverters when expanding": §6.

---

## 5. Implementing functions with decoders

![Functions from decoders](figures/de06_decoder_function.png)

### 5.1 A decoder and an OR gate

Every output of the decoder is a minterm, so **any function is the OR of the lines of its minterms**, and many functions can share one decoder. The **full adder** (panel a): `Sum = Σm(1, 2, 4, 7)` and `Cout = Σm(3, 5, 6, 7)` need one 3:8 decoder and two OR4 gates: 8 AND3 + 3 NOT + 2 OR4 = **13 gates, 35 gate inputs**, against 5 gates for the two-half-adder circuit of D5. A decoder pays only when **many** functions share its minterms: this is exactly a ROM (§11).

### 5.2 Use the complement when the function has many ones

If `f` has `k` of the 8 minterms, `f'` has `8 − k`. You can OR the lines of `f` **or** NOR the lines of `f'`: you never need more than **`min(k, 8 − k)` inputs** (checked for all 256 functions of three variables). A function with six minterms is a single **NOR2** of the two missing lines.

### 5.3 Active-low outputs: NAND

With **active-low** outputs the line of minterm `k` is 0 when the code is `k`. Therefore, for the set `T` of the minterms of `f`:

| Outputs | To get `f = Σm(T)` | Gate |
|---|---|---|
| active high | the lines `Y_k`, `k` in `T` | OR |
| active high | the lines with `k` not in `T` (this gives `f'`, so NOR gives `f`) | NOR |
| active low | the lines `Ȳ_k`, `k` in `T` | **NAND** |
| active low | the lines with `k` not in `T` | **AND** |

Panel (b): `F = Σm(1, 2, 4, 7) = NAND(Ȳ1, Ȳ2, Ȳ4, Ȳ7)`, and `h = Σm(0, 1, 2, 4, 5, 6, 7)` is simply the single line `Ȳ3` (it is zero only at minterm 3), with no gate at all.

> **The trap.** The **OR of two or more different active-low outputs is the constant 1**: the minterms are mutually exclusive, so at most one of the lines is low, and the OR is 1 for every code. It looks like a function and is not.

---

## 6. Cascading decoders

![Cascading 74138 decoders](figures/de06_decoder_cascade.png)

To make a **32-line decoder** from four 74138 chips, the two upper address bits `S4 S3` must enable exactly one chip, and `A, B, C` of every chip are wired to the three low address bits. A chip is enabled when `G1 = 1`, `G2A = 0`, `G2B = 0`. So a signal that must be **1** can go to `G1`, a signal that must be **0** can go to `G2A` or `G2B`, and an unused enable is tied to the constant that enables it:

| Chip | `G1` | `G2A` | `G2B` | Enabled when |
|---|---|---|---|---|
| 0 (lines 0 – 7) | 1 | `S4` | `S3` | `S4 = 0` and `S3 = 0` |
| 1 (lines 8 – 15) | `S3` | `S4` | 0 | `S4 = 0` and `S3 = 1` |
| 2 (lines 16 – 23) | `S4` | 0 | `S3` | `S4 = 1` and `S3 = 0` |
| 3 (lines 24 – 31) | `S4` | `S3'` | 0 | `S4 = 1` and `S3 = 1` (**needs the inverter**) |

Chip 3 needs both `S4 = 1` and `S3 = 1`, but only one enable (`G1`) takes a true signal; the other must be an active-low pin, so `S3` has to be inverted. Hence **24 lines (three chips) need no inverter, and 32 lines need exactly one**, which is also what the data sheet says. I did not rely on that: I searched **all** wirings in which every enable pin takes 1, 0, `S4`, `S3` or a complement, and simulated the four chips as wired above on all 32 codes (exactly the selected line is low; with `S4 S3 = 11` the first three chips alone leave all 24 outputs high).

---

## 7. Demultiplexers

![Demultiplexers](figures/de06_demux.png)

A **demultiplexer** (DEMUX) does the opposite of a multiplexer: **one data input `D` is routed to one of `2ⁿ` outputs** chosen by `n` select lines; the other outputs stay inactive:

```
Y_k = D when the select code is k, and 0 otherwise        (1:4: Y0 = D·S1'S0', Y1 = D·S1'S0, Y2 = D·S1S0', Y3 = D·S1S0)
```

That is **a decoder whose enable is the data input**. With `D` tied to 1 the demultiplexer is the decoder (and a decoder with an enable is a demultiplexer): I checked this for `n = 1, 2, 3`. A 1:8 demultiplexer has **3** select lines (not 8), a 1:16 has 4.

**With the 74138.** The data sheet says an enable pin can serve as a data input. The outputs are active low and unselected outputs stay **high**, so: with the data on **`G2A`** (and `G1 = 1`, `G2B = 0`) the selected output equals `D`; with the data on **`G1`** (and `G2A = G2B = 0`) the selected output equals `D'`. I checked both on all 16 combinations of code and data.

**A multiplexer and a demultiplexer sharing one line** (panel c) form a data link: with the same select code `k`, the output `Z_k` equals `X_k` and the other three outputs are 0. The pair reproduces **all four** inputs in only **8 of the 64** (select, input) cases, namely when the three unselected inputs happen to be 0. So the select lines are stepped by a counter and each output is held between its turns; that is **time-division multiplexing**.

---

## 8. Encoders

![Encoders](figures/de06_encoder.png)

An **encoder** is the dual of a decoder: `2ⁿ` input lines, of which **at most one is active**, give the `n`-bit **code of the active line**. The octal-to-binary encoder of Gate-O-Pedia (p. 5.38) is three OR gates:

```
A = D4 + D5 + D6 + D7        B = D2 + D3 + D6 + D7        C = D1 + D3 + D5 + D7        (D0 is not connected)
```

Each output bit is the OR of the lines whose code has that bit set. (A decoder followed by this encoder returns the original 3-bit code for all eight codes.) The decimal-to-BCD encoder (p. 5.39) is the same idea with weights 8, 4, 2, 1: `A = D8 + D9`, `B = D4 + D5 + D6 + D7`, `C = D2 + D3 + D6 + D7`, `D = D1 + D3 + D5 + D7 + D9`, with 2 + 4 + 4 + 5 = 15 OR-gate inputs; it is correct for every single active line.

**Two weaknesses** of the simple encoder:

1. **The all-zero input and `D0` alone both give `000`**, because `D0` is not wired: the code cannot tell "input 0" from "no input".
2. **Two active lines give the OR of the two codes.** For example `D3` and `D5` give `011 OR 101 = 111 = 7`, which names neither line. Of the 28 possible pairs, **19** give the code of the **higher** of the two lines (the lower code is a bit-subset of the higher) and **9** give a third code:

| Pair | `(1,2)` | `(1,4)` | `(1,6)` | `(2,4)` | `(2,5)` | `(3,4)` | `(3,5)` | `(3,6)` | `(5,6)` |
|---|---|---|---|---|---|---|---|---|---|
| Output | 3 | 5 | 7 | 6 | 7 | 7 | 7 | 7 | 7 |

Counting all `2⁸ = 256` input patterns of the 8-line encoder: **8** have a single active line (the only legal ones), **1** has none and **247** have two or more. A simple encoder is cheaper than a priority encoder and is correct **only if the circuit guarantees at most one active line**.

---

## 9. Priority encoders

![The priority encoder](figures/de06_priority.png)

A **priority encoder** accepts any input pattern and encodes the **highest-priority active input**. The 4-input encoder of Gate-O-Pedia (p. 5.40), with `D3` the highest, gives the **index** of the highest active input on `A B`, plus a **valid** output `V`:

| `D3` | `D2` | `D1` | `D0` | `A` | `B` | `V` |
|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 0 | 0 | 0 | 1 | 0 | 0 | 1 |
| 0 | 0 | 1 | x | 0 | 1 | 1 |
| 0 | 1 | x | x | 1 | 0 | 1 |
| 1 | x | x | x | 1 | 1 | 1 |

The `x` entries are don't-cares: **a higher active input makes the lower ones irrelevant**, which is what keeps the equations short. `A = 1` when the highest active input is `D3` or `D2`; `B = 1` when it is `D3` or `D1` (that is `D3` or `D3'D2'D1`, which reduces to `D3 + D2'D1`):

```
A = D3 + D2        B = D3 + D2'·D1        V = D3 + D2 + D1 + D0        (5 gates: 3 OR, 1 AND, 1 NOT)
```

I tested all 15 non-zero inputs against the table. The valid bit matters: **`D0` alone and the all-zero input both give `A B = 00`**, and only `V` tells them apart (`V = 1` against `V = 0`).

> **Convention warning.** The Gate-O-Pedia table numbers the code by the **index** (`D3` gives `11`). **GATE 2024 Q40 numbers it the other way round**: `A B = 00, 01, 10, 11` for `D3, D2, D1, D0`. Same priority order, different code, so a different `B` (§13). Always read the code table in the question.

---

## 10. Larger priority encoders

![Larger priority encoders](figures/de06_priority_cascade.png)

### 10.1 A 16-input encoder from 4-input encoders

Group the 16 inputs in four groups of four. **Four** 4:2 priority encoders find the highest active input of each group (each gives a 2-bit code `Q` and a valid bit `V`). A **fifth** encoder looks at the four valid bits and finds the highest group `G`, which is the top two bits `A3 A2` of the answer; a **2-bit-wide 4:1 multiplexer** (two ordinary 4:1 multiplexers) passes the code `Q` of that winning group as `A1 A0`. The output is correct for **all 65,536** input patterns (I tested every one). It uses **five** encoders and two multiplexers; for larger sizes the same grouping repeats: 64 inputs need `16 + 4 + 1 = 21` encoders and **256 inputs `64 + 16 + 4 + 1 = 85`** (the count of a multiplexer tree, §2.1; I simulated the construction for 16 inputs and take the larger counts from the same recursion).

### 10.2 The 74148 (8-to-3 priority encoder)

The SN74HC148 has **active-low** inputs `0` … `7` (input 7 has the highest priority), an enable input `EI`, **active-low** code outputs `A2 A1 A0`, a **group signal** `GS` and an enable output `EO`:

| `EI` | Inputs | `A2 A1 A0` | `GS` | `EO` |
|---|---|---|---|---|
| H | any | H H H | H | H |
| L | none low | H H H | H | **L** |
| L | some low | code of the highest low input (active low) | **L** | H |

So `GS = L` means "some input is active" (with `EI = L`), and `EO = L` means "enabled and **no** input active", the signal that lets the next chip take over. As in §9, **input 0 low alone and no input low give the same code `H H H`**: only `GS` tells them apart. I modelled all 10 rows of the data-sheet function table.

**Two chips for 16 lines** (panel b): the **high** chip gets inputs 8 – 15 with `EI = L`; its `EO` drives the `EI` of the **low** chip (the low chip is enabled only if no high input is active). `A3` is the `GS` of the high chip; `A2 A1 A0` are the **AND** of the two chips' outputs (an idle chip outputs `H H H`, and everything is active low); the overall `GS` is the AND of the two `GS`. I simulated all 65,536 input patterns.

---

## 11. ROM, PLA and PAL as function generators

> *Lower priority.* The 2027 syllabus does not name PLAs; ROM belongs to semiconductor memories (D12). Read this section for the counting ideas, which are short.

![ROM, PLA and PAL](figures/de06_rom_pla_pal.png)

All three implement several functions as **sums of products** with an **AND plane** (it makes product terms) followed by an **OR plane**. They differ in which plane the user can program (panel for each, and the table at the bottom of the figure):

| Device | AND plane | OR plane | Product terms |
|---|---|---|---|
| **ROM** | fixed: all `2ⁿ` minterms (a full decoder) | programmable | `2ⁿ`, however simple the function |
| **PLA** | programmable | programmable | as many as the chip has, **shared** by the outputs |
| **PAL** | programmable | fixed | a fixed number **per output**, not shared |

### 11.1 ROM

A ROM with `n` address inputs and `m` output bits stores `2ⁿ × m` bits. Examples: a full adder `2³ × 2 = 16` bits; a 4-bit + 4-bit adder without carry-in `2⁸ × 5 = 1280` bits (with carry-in `2⁹ × 5 = 2560`); a **4 × 4 multiplier `2⁸ × 8 = 2048` bits** (the largest product is `15 × 15 = 225`, which needs 8 bits); a 3 × 3 multiplier `2⁶ × 6 = 384`; an 8 × 8 multiplier `2¹⁶ × 16 = 1,048,576`. With 3 inputs and 2 outputs there are `2^(2 × 8) = 65,536` different ROM contents, one for each pair of functions.

### 11.2 PLA

A PLA programs both planes, so the product terms can be **minimised and shared**. Counting convention used here: an AND plane has `2n` input lines (each variable and its complement), an OR plane has `m` output lines, and a PLA with `p` product lines has **`(2n + m)·p` crosspoints**. The example of the figure: `F1 = Σm(0, 1, 2, 4)` and `F2 = Σm(0, 5, 6, 7)`. With the output polarity of `F1` programmable (the PLA outputs `F1'` and inverts it), `F1' = AB + AC + BC` and `F2 = AB + AC + A'B'C'`, so **4 product lines** (`AB`, `AC`, `BC`, `A'B'C'`) serve both outputs, with `(6 + 2) × 4 = 32` crosspoints (24 in the AND plane, 8 in the OR plane), of which 15 are used, against the 16 bits of the ROM. (For the four combinations of output polarities the fewest product lines are 6, 4, 4 and 6 for `(F1, F2)`, `(F1', F2)`, `(F1, F2')` and `(F1', F2')`.)

### 11.3 PAL

Each output of a PAL has its own **fixed** number of product lines; nothing is shared, and the OR plane is not programmable. The same `F1 = A'B' + A'C' + B'C'` and `F2 = AB + AC + A'B'C'` need 3 product lines each, 6 in all, `2n × p = 6 × 6 = 36` programmable crosspoints of which 13 are used. A function with **more products than the output has lines does not fit**.

### 11.4 When the number of products explodes

- An `n`-bit **equality comparator** `A = B` has **`2ⁿ` products** (every minterm of `n` equal pairs is a prime implicant, no two are adjacent): 16 for 4 bits, so on a PLA with 8 inputs and one output `(16 + 1) × 16 = 272` crosspoints, against `2⁸ × 1 = 256` bits for a ROM; for 8 bits the PLA needs `(32 + 1) × 256 = 8448` crosspoints against `2¹⁶ = 65,536` bits.
- An `n`-input **XOR (parity)** has `2ⁿ⁻¹` products: all its prime implicants are minterms. A PAL output that sums **8 products holds the 4-input XOR but not the 5-input XOR** (16 products).

---

## 12. A hazard in the AND-OR multiplexer

![The multiplexer hazard](figures/de06_hazard.png)

The AND-OR 2:1 multiplexer `Y = S'D0 + SD1` has the same **static-1 hazard** as any two-level circuit with an uncovered adjacent pair of minterms (D3 §8). Take `D0 = D1 = 1`: `Y` should stay 1 whatever `S` does. Use the unit-delay model: when `S` falls at time 0, the term `D1·S` falls at time 1, but `S'` rises at 1 and `D0·S'` rises only at 2, so **both terms are 0 between 2 and 3** and `Y` dips to 0 for the width of one gate delay (panel a). The width equals the delay of the inverter that makes `S'`: none for a zero-delay inverter, and 0.5, 1, 2 and 3 units for inverter delays of 0.5, 1, 2 and 3 (panel c).

Of the 24 single-input changes of this circuit, **exactly one** glitches: `S` falling with `D0 = D1 = 1`. (There is no glitch with `D0 = D1 = 0`, and none with `D0 ≠ D1`, where the output really changes.) The cure is the **consensus term** `D0·D1` (a third AND gate, OR3): it is 1 during the whole change, so `Y` never moves (panel b), and the function is unchanged. Remember this in D7: a latch is a multiplexer whose output is fed back to `D0`, and exactly this glitch could erase a stored 1.

---

## 13. The five past-year questions (all solved, all match the official keys)

![The four multiplexer questions](figures/de06_pyq_mux.png)

I read the question papers and the answer keys in `02_Previous_Year_Papers/` (the 2020 paper is a scan; I read it from the page image) and **solved each question by simulation**; every result equals the official key.

**2020 Q10 (1 mark).** A 4:1 multiplexer has an **active-low enable tied to 0** (so it is enabled), data inputs `I0 = R`, `I1 = 0`, `I2 = R`, `I3 = 1` and selects `S1 = P`, `S0 = Q`. Find `F`. (A) `PQ + Q'R` (B) `P + QR'` (C) `PQ'R + P'Q` (D) `Q' + PR`.
**Solution.** `F = P'Q'·R + P'Q·0 + PQ'·R + PQ·1 = Q'R(P' + P) + PQ = Q'R + PQ`. The table is `PQ = 00: R`, `01: 0`, `10: R`, `11: 1`. Test one row against each wrong option: `P = 1, Q = 0, R = 0` gives `F = 0` but (B) gives 1; `P = 0, Q = 1, R = 0` gives `F = 0` but (C) (`P'Q`) gives 1; `P = Q = R = 0` gives `F = 0` but (D) (`Q'`) gives 1. **Answer (A)**, the official key says **A**.

**2022 Q19 (1 mark).** A 4:1 multiplexer ("2-bit multiplexer") has data inputs `A0` … `A3` on inputs 0 … 3 and selects `S1 = C`, `S0 = D`. For `OUTPUT = C ⊕ D`, the values of `A0 A1 A2 A3` are (A) `0011` (B) `1010` (C) `0110` (D) `1100`.
**Solution.** `OUTPUT = A[2C + D]`, and `C ⊕ D` is 0, 1, 1, 0 for `CD = 00, 01, 10, 11`, so `A0 A1 A2 A3 = 0110`. The other options give `C` (A), `D'` (B) and `C'` (D). **Answer (C)**; the key says **C**.

**2023 Q23 (1 mark).** A 2:1 multiplexer has `I0` tied to ground (0), `I1 = P` and select `Q`. The function is (A) `Y = PQ` (B) `Y = P + Q` (C) `Y = (PQ)'` (D) `Y = (P + Q)'`.
**Solution.** `Y = Q'·0 + Q·P = PQ`: for `Q = 0` the output is 0, for `Q = 1` it is `P`; it is an AND gate. **Answer (A)**; the key says **A**. (This is the AND row of §1.4.)

**2024 Q40 (2 marks).** A 4-bit priority encoder has inputs `D3, D2, D1, D0` in descending order of priority. The two-bit output `A B` is generated as `00, 01, 10, 11` for `D3, D2, D1, D0` respectively. The Boolean expression of `B` is (A) `D3'D2'` (B) `D3'D2 + D3'D1'` (C) `D3D2' + D3'D1` (D) `D3'D1'`.
**Solution.** `B = 1` when the highest active input is `D2` (code `01`) or `D0` (code `11`); it is 0 for `D3` (`00`) and `D1` (`10`). So `B = 1` for `D3'D2` (with `D1`, `D0` arbitrary) and for `D3'D2'D1'D0`. The all-zero input has no code, a **don't-care**, which lets the second term lose `D0`: `B = D3'D2 + D3'D1'` (K-map in panel (c) of the figure of §9; this minimum is **unique**). Checks on the other options: (A) is the expression for `A`; (C) is 0 at `D3D2D1D0 = 0001` where `B` must be 1; (D) is 0 at `0110` where `B` must be 1. **Answer (B)**; the key says **B**. (For the all-zero input these expressions give `A B = 11`, the same as `D0` alone: a valid output `V` is needed to tell them apart, §9.)

**2026 Q48 (2 marks).** `f(x, y, z)`, with `x` the MSB, is realised by a 4:1 multiplexer with `S1 = x`, `S0 = z` and data inputs `I0 = 1`, `I1 = 0`, `I2 = 1` (tied to the 1 wire) and `I3 = y`; the wire for `I1` hops over the vertical wire, so there is **no connection** there. (A) `xz + y` (B) `xy' + z` (C) `xy + z'` (D) `x'y + z'`.
**Solution.** `f = x'z'·1 + x'z·0 + xz'·1 + xz·y = z'(x' + x) + xyz = z' + xyz = z' + xy`. The table is `xz = 00: 1`, `01: 0`, `10: 1`, `11: y`. Test one row per wrong option: `x = y = z = 0` gives `f = 1`, but (A) and (B) give 0; `x = y = z = 1` gives `f = 1` but (D) gives 0. **Answer (C)**; the key says **C**. (If the selects are taken the wrong way round, `S1 = z`, `S0 = x`, the function is `x' + yz`, which is **none** of the four options, a signal that something is wrong.)

**Reading tip.** For every "what does this multiplexer compute" question: (1) which pin is the MSB select; (2) what the enable does and its polarity; (3) write the data input for each select code (a wire that only crosses another is not connected); (4) write `f = Σ (select minterm) × (data input)` and simplify; (5) test one row against each wrong option.

---

## 14. Practice (answers at the end of this section)

**P1 · Residue method.** Realise `f(A, B, C) = Σm(0, 2, 3, 6, 7)` on a 4:1 multiplexer with selects `A` (MSB) and `B`, and give a simple SOP for `f`.

**P2 · Four variables.** Realise `F(A, B, C, D) = Σm(0, 1, 5, 7, 8, 10, 11, 15)` on an 8:1 multiplexer with selects `A, B, C` (`A` the MSB) and data variable `D`. How many inverters are needed?

**P3 · A tree.** A 128:1 multiplexer is built from 8:1 and 2:1 multiplexers. (a) How many of each? (b) How many select lines, and which go to which level? (c) How many multiplexers would a tree of 2:1 multiplexers need?

**P4 · An active-low decoder.** A 3:8 decoder has active-low outputs `Ȳ0 … Ȳ7`. With one gate for each, realise (a) `f = Σm(3, 5, 6, 7)` and (b) `g = Σm(0, 1, 2, 4, 7)`. (c) What does an OR gate on `Ȳ1` and `Ȳ2` give?

**P5 · Priority encoder.** For the 4-input priority encoder of §9 (`D3` highest, `A B` = index of the highest active input) give `A B V` for `D3 D2 D1 D0 =` (a) `0110`, (b) `1011`, (c) `0001`, (d) `0000`. Which output tells (c) and (d) apart?

**P6 · Sizes.** (a) How many bits has a ROM that multiplies two unsigned 3-bit numbers? (b) A PLA has 8 inputs, 3 outputs and 12 product lines: how many crosspoints with the convention of §11.2? (c) A PAL output can sum 4 product terms: does the 3-input XOR fit? The 4-input XOR?

<details>
<summary><b>Answers</b></summary>

- **P1:** the pairs `(f at C = 0, f at C = 1)` are `AB = 00`: `(1, 0)` so `C'`; `01`: `(1, 1)` so `1`; `10`: `(0, 0)` so `0`; `11`: `(1, 1)` so `1`. **Data inputs `(C', 1, 0, 1)`**, and `f = A'B'·C' + A'B + AB = B + A'C'`.
- **P2:** the pairs `(F at D = 0, F at D = 1)` are `ABC = 000`: `(1, 1)` so `1`; `001`: `(0, 0)` so `0`; `010`: `(0, 1)` so `D`; `011`: `(0, 1)` so `D`; `100`: `(1, 0)` so `D'`; `101`: `(1, 1)` so `1`; `110`: `(0, 0)` so `0`; `111`: `(0, 1)` so `D`. **Data inputs `(1, 0, D, D, D', 1, 0, D)`**: **one** inverter (only `I4` needs `D'`).
- **P3:** (a) the first level has `128/8 = 16` eight-to-one multiplexers, the second `16/8 = 2` eight-to-one and the last one 2:1: **18 eight-to-one and one 2:1, 19 in all**. (b) **7 select lines**: `S2 S1 S0` go to the 16 first-level multiplexers, `S5 S4 S3` to the two second-level ones and `S6` to the 2:1. (c) `128 − 1 =` **127** multiplexers.
- **P4:** (a) `f = NAND(Ȳ3, Ȳ5, Ȳ6, Ȳ7)` (a NAND4). (b) `g` has five minterms, so use the lines **not** in `T`: `g = AND(Ȳ3, Ȳ5, Ȳ6)` (an AND3; the NAND of the five lines also works but needs 5 inputs). (c) **The constant 1**: at most one active-low line is 0, so `Ȳ1 + Ȳ2 = 1` for every code (checked on all 8 codes).
- **P5:** (a) the highest active input is `D2`: **`A B = 10`, `V = 1`**. (b) `D3` wins: **`A B = 11`, `V = 1`**. (c) only `D0`: **`A B = 00`, `V = 1`**. (d) no input: **`A B = 00`, `V = 0`**. The valid output **`V`** tells (c) and (d) apart.
- **P6:** (a) the product is at most `7 × 7 = 49`, which needs 6 bits, and there are `2⁶ = 64` input combinations: **`64 × 6 = 384` bits**. (b) `(2n + m)·p = (16 + 3) × 12 =` **228** crosspoints. (c) The 3-input XOR needs `2² = 4` products: **it fits**. The 4-input XOR needs `2³ = 8`: **it does not fit**.
</details>

---

## 15. The mistakes that cost marks (checklist)

1. **Counting select lines wrongly.** `N` data inputs need `⌈log₂ N⌉` selects: a 16:1 multiplexer has **4** and a 1:8 demultiplexer has **3** (not 8).
2. **Counting a multiplexer tree as `N − 1` whatever the size.** It is `(N − 1)/(m − 1)`: 21 for a 64:1 from 4:1 (not 63) and 5 for a 16:1 from 4:1.
3. **Interchanging the select groups of a tree.** The low-order bits go to the **first** level, the high-order bits to the last; interchanged, only 4 of 16 codes work.
4. **Ignoring the polarity of an enable.** A bubble on the enable means active low; tied to 0 it **enables** the multiplexer (2020 Q10).
5. **Mixing up `S1` and `S0`.** `S1` is the MSB. With `S1` and `S0` interchanged, 2026 Q48 gives `x' + yz`, which is not even among the options.
6. **Pairing the wrong rows in the residue method.** The two rows of a pair differ **only in the data variable**. With data variable `C` they are neighbours; with data variable `A` they are `m` and `m + 4`.
7. **Treating `C'` as free.** The residue `C'` needs an inverter; only 81 of the 256 three-variable functions avoid it when `C` is the data variable.
8. **Decoder gate counts without the inverters** (the `n` NOT gates), or an active-low output built as an AND instead of a NAND.
9. **ORing active-low outputs.** The OR of two or more different active-low lines is the constant 1: use a **NAND** of the lines of `f`, or an AND of the lines not in `T`.
10. **The 74138 enables.** `G1` is active **high**, `G2A` and `G2B` active **low**; a 24-line decoder needs no inverter and the fourth chip of a 32-line decoder needs **one**.
11. **Demultiplexer = decoder with the enable as data.** `n` select bits give `2ⁿ` outputs; the unselected outputs are **0** (1 if the outputs are active low), not "unchanged".
12. **Encoder with two active lines.** The simple encoder gives the **OR** of the two codes (`D3` and `D5` give 7), not the higher line; and the all-zero input looks like `D0`.
13. **Priority-encoder conventions.** Read which input has priority and how the code is numbered: Gate-O-Pedia's table gives `D3` the code `11`, GATE 2024 Q40 gives it `00` (`B = D3'D2 + D3'D1'`).
14. **No valid output.** `D0` alone and "no input" give the same `A B = 00` (74148: the same `H H H`); only `V` (or `GS`) tells them apart.
15. **Memory sizes and plane types.** A ROM has `2ⁿ × m` bits (not `n × m`); ROM = fixed AND, programmable OR; PAL = programmable AND, fixed OR; PLA = both programmable, with shared products. Comparators need `2ⁿ` products, an `n`-input XOR `2ⁿ⁻¹`.
16. **The hazard.** The AND-OR multiplexer glitches only when `S` changes with `D0 = D1 = 1` (a static-1 hazard); the consensus term `D0·D1` removes it.

---

## 16. One-page formula sheet (copy this)

```
MUX          2:1: Y = S'D0 + S D1 (2 AND2, OR2, NOT: 20 T; NAND-NAND 14 T; transmission gates 6 T; nMOS pass 4 T, degraded 1).
             4:1: Y = S1'S0' I0 + S1'S0 I1 + S1 S0' I2 + S1 S0 I3 (4 AND3, OR4, 2 NOT = 7 gates, 18 gate inputs).   N inputs need ceil(log2 N) selects.
             MUX(x; 1, 0) = x';  MUX(x; 0, y) = xy;  MUX(x; y, 1) = x + y;  MUX(x; y, y') = x xor y.   Shannon: f = x' f(x=0) + x f(x=1) = MUX(x; f0, f1).
TREES        N:1 from m:1: (N - 1)/(m - 1) multiplexers (sum of (m_i - 1) = N - 1 for any mix).   8:1 from 2:1 = 7, 16:1 from 4:1 = 5, 64:1 from 4:1 = 21, 256:1 from 4:1 = 85,
             64:1 from 8:1 = 9, 128:1 from 8:1 and 2:1 = 18 + 1 = 19.   Low select bits on the FIRST level, high bits on the LAST (swapped groups: only S_hi = S_lo codes work, 4 of 16).
             Enable method: 8:1 = two 4:1 with enable, S2' and S2 as enables, NOT, OR.
FUNCTIONS    n variables on a 2^(n-1):1 MUX: each pair of rows (x = 0, x = 1): (0,0) -> 0, (1,1) -> 1, (0,1) -> x, (1,0) -> x'.   Selects = the other variables, MSB first.
             3 variables: 4^4 = 256 = all functions;  4 variables: 4^8 = 65,536 = all.   Inverter-free with data from 0, 1, C: 3^4 = 81 of 256 (155 if you may pick the data variable).
             Majority (0, C, C, 1);  A xor B xor C (C, C', C', C);  direct method: 2^n:1 with the truth table on the data inputs.
DECODER      n:2^n, output k = minterm m_k, exactly one 1.   AND form: 2:4 = 10 gate inputs, 3:8 = 27, 4:16 = 68, 5:32 = 165 (n 2^n + n).   Enable: Y_k = E m_k;  active low: NAND.
             f = Sum m(T): OR of the lines in T (active high), NAND of the lines in T (active low); NOR / AND of the lines NOT in T.  min(k, 2^n - k) inputs.
             OR of two or more different active-low lines = constant 1.   Full adder: 3:8 + 2 OR4 = 13 gates, 35 gate inputs (5 gates the usual way).
             Decoders from decoders: 5:32 = one 2:4 + four 3:8 (5), 6:64 = 1 + 8 (3:8), 4:16 = 1 + 4 (2:4);  predecoded 4:16: 28 gates, 52 gate inputs.
74138        A B C selects (C MSB), G1 active high, G2A and G2B active low, Y0..Y7 active low.  Enabled: G1 G2A G2B = 1 0 0.   8 of 64 combinations make an output low.
             24 lines (3 chips): no inverter;  32 lines (4 chips): one inverter.   As a DEMUX: data on G2A gives Y_k = D, data on G1 gives Y_k = D'.
DEMUX        1:2^n = decoder with E = data: Y_k = D if S = k, else 0.   n select bits.   MUX + DEMUX with one select code: all inputs reproduced in only 8 of 64 cases.
ENCODER      octal: A = D4+D5+D6+D7, B = D2+D3+D6+D7, C = D1+D3+D5+D7 (D0 unwired; zero input = D0 = 000).   Two lines: OR of the two codes (D3, D5 -> 7).
             28 pairs: 19 give the higher line, 9 a third code.   256 patterns: 8 single, 1 none, 247 multiple.   BCD encoder: A = D8+D9, B = D4..D7, C = D2+D3+D6+D7, D = D1+D3+D5+D7+D9.
PRIORITY     4 inputs, D3 highest, AB = index of the highest active input: A = D3 + D2, B = D3 + D2'D1, V = D3 + D2 + D1 + D0 (5 gates).   D0 alone and none: both AB = 00, V tells apart.
             2024 Q40 (AB = 00, 01, 10, 11 for D3, D2, D1, D0): B = D3'D2 + D3'D1'.   16:4 = five 4:2 PEs + a 2-bit 4:1 MUX;  N inputs of 4:2 PEs: (N - 1)/3 (64: 21, 256: 85).
             74148: inputs and outputs active low; EI = H: all outputs H;  GS = L iff (EI = L and some input low);  EO = L iff (EI = L and no input low).   16 lines: EO(high) -> EI(low), AND the codes.
ROM/PLA/PAL  ROM: 2^n x m bits (fixed AND of all minterms, programmable OR).   PLA: both planes programmable, products shared, crosspoints (2n + m) p.   PAL: programmable AND, fixed OR.
             Equality of n bits: 2^n products;  n-input XOR: 2^(n-1) products (an 8-product PAL output holds a 4-input XOR, not a 5-input XOR).
HAZARD       AND-OR 2:1 MUX: static-1 glitch when S changes with D0 = D1 = 1 (width = inverter delay); cure: the term D0 D1.
```

---

## 17. Self-test before you move to D7

You are ready if you can, **without looking**:

- [ ] write the 2:1 and 4:1 multiplexer equations, say how many select lines `N` inputs need, and give the gate count of the 4:1
- [ ] build `NOT`, `AND`, `OR` and `XOR` from one 2:1 multiplexer and the constants 0 and 1
- [ ] count the multiplexers of any tree with `(N − 1)/(m − 1)` and say which select bits go to which level
- [ ] realise any three-variable function on a 4:1 multiplexer with the residue method, and any four-variable function on an 8:1
- [ ] write the minterm outputs of a 3:8 decoder (active high and active low) and realise a function with an OR, a NOR, a NAND or an AND
- [ ] explain why the OR of active-low decoder outputs is useless
- [ ] wire the enables of four 74138 chips for 32 lines and say where the inverter goes
- [ ] explain why a demultiplexer is a decoder with the enable as data
- [ ] say what an OR-gate encoder does with two active lines, and why a priority encoder needs the valid output `V`
- [ ] write `A`, `B`, `V` of the 4-input priority encoder and `B` of 2024 Q40 (with its different code)
- [ ] compute the size of a ROM, and the crosspoints of a PLA
- [ ] solve the five past-year questions of §13 from the paper
- [ ] score at least 17/20 on `DE06_Conceptual_Questions.md`

**D7 preview:** **latches and flip-flops**: the SR latch from cross-coupled gates, the gated D latch, edge-triggered D, JK and T flip-flops, characteristic and excitation tables, master-slave and the race-around condition, and the 2026 Q35 question. You have already met the idea behind the **D latch** in this day: it is a 2:1 multiplexer whose output is fed back to the `D0` input, `Q⁺ = E·D + E'·Q`, and the hazard of §12 is exactly the problem of that feedback. D7 checks it by simulation.

---

## 18. Sources and further reading

**Pages read for this note.** The pages below were downloaded as text; several slide-like pages lose their figures in the extraction, and I read the longer pages only in part, so I mark what was read and what was not. Every statement that matters was also checked in this repository.

- **Gate-O-Pedia notes** (`01_Notes/GateOPedia_EC_ShortNotes_PW_2022.pdf`; the page footers read "GATE WALLAH ELECTRONICS & COMMUNICATION HANDBOOK"), pp. 5.31 – 5.40. **Read as text; I did not view every figure on the page images.** They cover the multiplexer and trees (the 32:1-from-2:1 example of p. 5.33 and the method with enables), the demultiplexer, the decoder, the octal encoder (p. 5.38), the decimal-to-BCD encoder (p. 5.39) and the 4-input priority encoder (p. 5.40). **There is no ROM, PLA or PAL** in these pages. The heading of the priority encoder there says "Taking LSB as priority", but its table gives `D3` the **highest** priority; I followed the table, which is also what 2024 Q40 means.
- **Texas Instruments data sheets** (`www.ti.com`): **SN74HC138** (3-line to 8-line decoder/demultiplexer), **SN74HC148** (8-line to 3-line priority encoder) and **SN74HC151** (8-line to 1-line multiplexer). **Read as extracted text, in part:** the overviews, the pin tables, the function tables (Table 8-1 of the 138 and 148, Table 7-1 of the 151) and the 16-bit cascade figure of the 148. I did **not** study the timing and electrical characteristics. The statements "a 24-line decoder can be implemented without external inverters, and a 32-line decoder requires only one inverter" and "an enable input can be used as a data input" are the data sheet's; §6 and §7 check them independently by simulation. (The Nexperia versions of the same data sheets were refused with HTTP 403 and are **not** used.)
- [Wikipedia: Multiplexer](https://en.wikipedia.org/wiki/Multiplexer). **Read in part.** The page *Demultiplexer* is a redirect to this page (the two downloaded texts are identical). Used for: `⌈log₂ n⌉` selects, the 4:1 equation, "an 8:1 multiplexer can be made with two 4:1 multiplexers and one 2:1 multiplexer", "if the demultiplexer's input is always true, the demultiplexer acts as a binary decoder" and time-division multiplexing.
- [Wikipedia: Binary decoder](https://en.wikipedia.org/wiki/Binary_decoder), [Encoder (digital)](https://en.wikipedia.org/wiki/Encoder_(digital)), [Priority encoder](https://en.wikipedia.org/wiki/Priority_encoder), [Boole's expansion theorem](https://en.wikipedia.org/wiki/Boole%27s_expansion_theorem) and [Lookup table](https://en.wikipedia.org/wiki/Lookup_table). **Read in part, for definitions** (the encoder is "the dual of a binary decoder", a simple encoder is wrong when more than one input is active, `F = x·Fx + x'·Fx'`, a look-up table can be a multiplexer whose inputs are stored values). Wikipedia's *Priority encoder* page describes a 16-to-4 encoder made of **six** 4-to-2 priority encoders; I did **not** reproduce that diagram. The construction in §10.1 (five 4:2 encoders and two 4:1 multiplexers) is my own, derived and simulated on all 65,536 inputs.
- [Wikipedia: Programmable logic array](https://en.wikipedia.org/wiki/Programmable_logic_array), [Programmable Array Logic](https://en.wikipedia.org/wiki/Programmable_Array_Logic) and [Read-only memory](https://en.wikipedia.org/wiki/Read-only_memory). **Read in part, for definitions** (which planes are programmable). The PLA page's statement that a PLA has "`2^N` AND gates for `N` input variables" is a **generic upper bound**; a minimised PLA uses far fewer (the example of §11.2 uses 4). The ROM page was read only for the idea of a fixed table; the cell details belong to D12.
- **The past-year questions:** the 2020, 2022, 2023, 2024 and 2026 papers (text, and page images for the 2020 scan and for the circuits) and the official answer keys in `02_Previous_Year_Papers/`.

**Not on those pages, so derived here and verified in this repository** (`tools/verify_de06.py` with `tools/de06_lib.py`, `tools/arith_lib.py`, `tools/cmos_lib.py` and `tools/digital_lib.py`): every multiplexer, decoder, encoder and priority-encoder netlist on all inputs; the count rule and the swapped-select experiment; the residue method on all 256 and 65,536 functions and the 81 / 155 counts; the gate counts of the decoders; the exhaustive search for the 74138 enable wirings; the 28-pair table of the encoder; the sizes and crosspoint counts of §11 with the minimum product-term searches; the event-driven simulation of the hazard; and the five past-year solutions.

**Limits.** All **gate counts and delays belong to the netlists and models stated** (I count a multiplexer tree and a decoder in gates, not in transistors, except where the text says so). The 74138 and 74148 are models of the **function tables**, not of the timing. I did not check the figures of the Gate-O-Pedia notes against my drawings pixel by pixel. Sequential uses of decoders and multiplexers (memories, address decoding, the ALU) are left to D12; programmable-logic details beyond the three planes of §11 (GALs, FPGAs, macro-cells) are not covered.

**Recommended practice:** M. Morris Mano's *Digital Design* (the chapters on combinational logic and on memory and programmable logic) and an NPTEL digital-circuits course for more multiplexer, decoder and ROM/PLA problems. I did **not** read those textbooks or courses for this note.
