# Digital Day 3 — Karnaugh Maps and Minimization

**Covers:** the K-map as a redrawn truth table · Gray-code layout and wrap-around adjacency · groups, implicants, prime and essential prime implicants · minimal sum of products · don't-care conditions · minimal product of sums · five-variable maps · the Quine–McCluskey tabular method and Petrick's method · static hazards and the consensus term
**Matches:** D3 of `03_Study_Plans/Digital_Electronics_13_Day_Plan.md` (Gate-O-Pedia pp. 5.16 – 5.22)
**Time:** about 5 hours in total
**Companion:** `DE03_Conceptual_Questions.md`, 20 GATE-style conceptual questions with solutions
**Needs from earlier days:** D1 (Gray code), D2 (minterms and maxterms, the consensus theorem, De Morgan's laws).

> **Why this day matters.** Two past questions (**3 marks**) sit squarely on this material: 2024 Q19 (the essential prime implicants of a four-variable function) and 2026 Q56 (which expressions are valid forms of a four-variable function). They test the same skill: find the prime implicants on a map and know which of them are essential. Minimization is also the tool for the later days: the flip-flop input equations (D7) and the next-state and output equations of counters and state machines (D9, D10) are all reduced on a K-map, so a wrong grouping here costs marks in four more days.

Every example, practice answer and past-year answer in this note is recomputed by `tools/verify_de03.py`. Adjacency is tested against "differs in exactly one bit"; prime implicants come from two independent methods (a Quine–McCluskey routine and a brute-force search over all product terms); minimum covers are confirmed by an exhaustive search over every implicant; and the hazards are found by a gate-level simulation over many combinations of gate delays. Both past-year answers match the official keys in `02_Previous_Year_Papers/`.

## How to use this note

| Step | What | Time |
|---|---|---|
| 1 | Read §1–§2 (layout, adjacency, groups). **Draw a blank 4-variable map from memory and write in the 16 cell numbers** | 45 min |
| 2 | Read §3 (the minimal SOP procedure). Do Ex 1–Ex 3 with the solution covered | 50 min |
| 3 | Read §4–§5 (don't-cares, product of sums) | 40 min |
| 4 | Read §6–§7 (five variables, the tabular method, Petrick) | 40 min |
| 5 | Read §8 (static hazards) | 30 min |
| 6 | Do §9: the two past-year questions. Try each one from the paper first | 25 min |
| 7 | Do §10 practice problems, then read §11 (mistakes) | 40 min |
| 8 | Take the **20 conceptual questions** (timed, then review the ones you missed) | 40 min |
| 9 | Copy §12 onto your Digital formula sheet | 10 min |

---

## 1. The Karnaugh map: layout and adjacency

A **Karnaugh map** (K-map) is a truth table redrawn as a grid, one cell per row of the table. It exists to make one identity visible, `XY + XY' = X`: two cells that differ in **exactly one variable** are **neighbours**, so two neighbouring 1s merge into one product term in which that variable has disappeared.

![K-map layouts](figures/de03_layouts.png)

| Variables | Grid | Rows labelled by | Columns labelled by | Cells |
|---|---|---|---|---|
| 2 | 2 × 2 | `A` | `B` | 4 |
| 3 | 2 × 4 | `A` | `BC` | 8 |
| 4 | 4 × 4 | `AB` | `CD` | 16 |

Four rules make the map work:

1. **Gray-code labels.** Row and column labels run `00, 01, 11, 10`, **not** in binary order. Neighbouring labels then differ in one bit (the Gray code of D1).
2. **Cell numbers.** The number of a cell is its row label followed by its column label, read as one binary number with the **first variable as the most significant bit**. The four rows of the 4-variable map read `0 1 3 2`, `4 5 7 6`, `12 13 15 14` and `8 9 11 10`; the cell in row `11`, column `01` is `1101 = 13`. Do **not** number the cells 0, 1, 2, 3, … in reading order.
3. **The map wraps around.** The left edge touches the right edge and the top edge touches the bottom edge (the map is a torus). Cell 0 touches 1 and 4 on the page and 2 and 8 across the edges. I checked by program, for 2, 3 and 4 variables, that "neighbours on the wrapped map" and "minterm numbers that differ in exactly one bit" are the **same** relation.
4. **Counting.** Every cell has exactly `n` neighbours, one per variable, so the map has `n · 2^(n−1)` neighbouring pairs: **4, 12, 32, 80** for `n = 2, 3, 4, 5`. In the 4-variable map only 24 of the 32 pairs share an edge on the page; the other 8 are the wrap-around pairs that students forget.

**Why Gray labels?** With the labels `00, 01, 10, 11` the cells under `01` and `10` would look like neighbours although they differ in two variables, while the cells under `00` and `10` (one variable apart) would be separated. The program finds wrong pairs for that order, so a binary header gives wrong groups.

**Filling a map.** From a truth table, put each row's output in the cell with that minterm number. From `Σ m(...)`, write 1 in those cells. From a product expression, remember that a term with `k` literals fills `2^(n−k)` cells: `AB + A'C` on the 3-variable map fills `{6, 7}` and `{1, 3}`, so `F = Σ m(1, 3, 6, 7)`.

---

## 2. Groups, implicants and prime implicants

| Term | Meaning | On the map |
|---|---|---|
| **Implicant** | a product term that implies `F`: it is 1 only where `F` is 1 (or a don't-care) | any legal group of 1s |
| **Prime implicant (PI)** | an implicant that cannot lose a literal and still be an implicant | a legal group of 1s that is **not inside a larger** legal group |
| **Essential prime implicant (EPI)** | a PI that covers at least one 1 that **no other PI** covers | the **only** group that contains some 1 |
| **Cover** | a set of implicants that together contain every 1 of `F` | |
| **Minimum cover** | a cover with the fewest terms and, among those, the fewest literals | the answer to "minimal SOP" |

A **legal group** is a rectangle of `1, 2, 4, 8` or `16` cells, with sides of 1, 2 or 4 cells, that may **wrap around the edges**. A group of `2^j` cells **removes `j` variables**: a variable that is constant over the group stays (uncomplemented if it is 1, complemented if it is 0) and a variable that changes is dropped. The reason is simple: a product term fixes some variables and leaves `j` others free, so it covers all `2^j` combinations of the free ones, and on a Gray-labelled map those cells always form a (wrapped) rectangle.

![legal and illegal groups](figures/de03_groups.png)

What I verified about groups on the 4-variable map:

- The wrapped rectangles with sides 1, 2 or 4 are **exactly** the `3⁴ = 81` product terms (each variable is present as `X`, present as `X'`, or absent).
- By size: **16** single cells (4 literals), **32** pairs (3 literals), **24** quads (2 literals), **8** octets (1 literal) and **1** whole map (the constant 1).
- Every cell lies in exactly **16** legal groups: 1 of size 1, 4 of size 2, 6 of size 4, 4 of size 8 and 1 of size 16.
- **Not legal:** three cells in a row, an L shape, a diagonal pair, a 2 × 3 block of six cells. Their sizes are not powers of two or they are not rectangles, and none of them is a product term.
- Legal but easy to miss: the four corners `{0, 2, 8, 10}` form `B'D'`; the pair `{0, 2}` wraps left to right (`A'B'D'`); the pair `{0, 8}` wraps top to bottom (`B'C'D'`); `{8, 10, 12, 14}` wraps left to right (`AD'`).

**Finding the prime implicants.** For every 1, find each group that contains it and cannot be doubled. The distinct groups you find are the prime implicants. **Finding the essential ones:** look for a 1 that is enclosed by only one prime implicant; that group is essential, and **every minimum cover contains every essential prime implicant**. Two warnings: a prime implicant need not be essential, and a prime implicant need not be needed at all (Ex 2 below has one the minimum cover leaves out).

---

## 3. Minimal sum of products: the procedure

1. **Fill the map** (1 for each minterm, 0 elsewhere).
2. **List the prime implicants**: octets first, then quads, then pairs; an isolated 1 is a prime implicant by itself.
3. **Take every essential prime implicant** (a loop that is the only one containing some 1).
4. **Cover the remaining 1s** with as few loops as possible, preferring larger loops. When two choices tie on the number of loops, count literals.
5. **Check:** every 1 is in a loop; no loop is redundant (all of its 1s are already in the other loops); no loop could be enlarged.
6. **Read each loop:** a variable that is 1 over the whole loop appears uncomplemented, one that is 0 appears complemented, one that changes is dropped. OR the terms together.

The Gate-O-Pedia notes (p. 5.20) give the same recipe as six rules: loop the isolated 1s; loop each pair that contains a 1 with only one neighbouring 1; loop the octets; loop the quads that contain a not-yet-looped 1, with as few loops as possible; OR the terms. The common idea is to start with the cells that have the fewest choices.

![three-variable examples](figures/de03_three_var.png)

**Ex 1 (wrap-around, panel a).** `F(A, B, C) = Σ m(0, 2, 4, 6, 7)`. The four cells with `C = 0` are `{0, 2, 4, 6}`: they wrap around the left and right edges and form `C'`. Cell 7 pairs with cell 6 as `AB`. Both loops are essential: **`F = C' + AB`** (3 literals). If you miss the wrap-around you get the valid but longer `B'C' + BC' + AB` (6 literals).

**Ex 2 (Gate-O-Pedia p. 5.22).** `F(A, B, C, D) = Σ m(0, 1, 2, 3, 6, 7, 13, 15)`.

| `AB \ CD` | 00 | 01 | 11 | 10 |
|---|---|---|---|---|
| 00 | 1 | 1 | 1 | 1 |
| 01 | 0 | 0 | 1 | 1 |
| 11 | 0 | 1 | 1 | 0 |
| 10 | 0 | 0 | 0 | 0 |

The prime implicants are `A'B' = {0, 1, 2, 3}`, `A'C = {2, 3, 6, 7}`, `ABD = {13, 15}` and `BCD = {7, 15}`. `A'B'` is essential (only it covers 0 and 1), `A'C` is essential (only it covers 6) and `ABD` is essential (only it covers 13). `BCD` is prime but **neither essential nor needed**: its cells 7 and 15 are already covered. **`F = A'B' + A'C + ABD`** (7 literals).

**Ex 2b (Gate-O-Pedia p. 5.20).** `F = Σ m(0, 1, 2, 4, 5, 6, 8, 9, 12, 13, 14)`. The eight cells with `C = 0` form the octet `C'`; the quads `BD' = {4, 6, 12, 14}` and `A'D' = {0, 2, 4, 6}` both wrap left to right. Cell 1 is covered only by `C'`, cell 14 only by `BD'` and cell 2 only by `A'D'`, so all three are essential: **`F = C' + BD' + A'D'`** (5 literals).

**Ex 3 (a cyclic function: no essential prime implicant, panels b and c).** `F(A, B, C) = Σ m(0, 1, 2, 5, 6, 7)`. Every 1 has two neighbouring 1s, so there are six prime implicants (the six pairs `A'B', A'C', B'C, BC', AC, AB`), every 1 lies in exactly two of them, and **none is essential**. The minimum covers are `A'B' + BC' + AC` and `A'C' + B'C + AB`, each with three terms and 6 literals. Two different answers are equally minimal.

**Valid versus minimal.** A *valid form* of `F` is any expression equal to `F`: the sum of all its minterms, the sum of all its prime implicants, any cover at all. A *minimal* form is a valid form of least cost, and it need **not be unique**: 2024 Q19, 2026 Q56 and Ex 3 each have two minimum covers. For "which expressions are valid forms" questions, list the minterms each option covers and compare (§9).

**Cost.** The cost of a two-level circuit is counted in literals (gate inputs): fewest terms first, then fewest literals. For every function in this note I checked by exhaustive search that no cover with more terms has fewer literals, so the two ways of counting agree.

**When the map cannot help: parity.** If no two 1s are neighbours there are no groups larger than one cell, and the minimal SOP is just the list of minterms. The odd-parity (XOR) function is the standard case: its map is a checkerboard, so `A ⊕ B ⊕ C ⊕ D` has 8 minterms, all prime and all essential, costing `8 × 4 =` **32** literals. In general an `n`-input parity function costs `n · 2^(n−1)` literals (4, 12, 32, 80 for `n = 2, 3, 4, 5`). This is why parity trees are built from XOR gates (D2), not from AND-OR planes.

---

## 4. Don't-care conditions

A **don't-care** (written `X` or `d`) is an input combination for which the output is not specified: either it **never occurs** (the BCD codes `1010` to `1111`) or the output is **not used** there. On the map, mark it `X`.

- Treat each `X` as **1 if (and only if) that lets you form a larger loop**; otherwise treat it as 0. Each `X` is decided independently.
- You do **not** have to cover the `X`s.
- Never draw a loop that contains only `X`s: it adds a term and covers nothing.
- With don't-cares allowed the minimum cost can only **fall or stay the same**, never rise, because every cover that is valid without them is still valid.

![don't-care example](figures/de03_dontcare.png)

**Ex 4 (BCD prime-digit detector).** `F = 1` for the digits 2, 3, 5, 7: `F = Σ m(2, 3, 5, 7) + d(10, 11, 12, 13, 14, 15)`. Treating 10–15 as 0 gives `A'B'C + A'BD` (6 literals). Using the don't-cares, the loop `{2, 3, 10, 11}` is `B'C` (it wraps top to bottom) and `{5, 7, 13, 15}` is `BD`: **`F = B'C + BD`** (4 literals).

**The don't-care is not free in the real circuit.** The gates must output *something* for the unused codes. `B'C + BD` outputs `1, 1, 0, 1, 0, 1` for the inputs 10 to 15, and the right answer on every digit 0 to 9. That is fine if codes 10–15 can never arrive, and an accident of the minimization if they can.

More examples, all checked:

- **BCD digit ≥ 5:** `Σ m(5, 6, 7, 8, 9) + d(10..15)` gives `A + BC + BD` (3 essential prime implicants, 5 literals).
- **Gate-O-Pedia p. 5.21 (i):** `f = Σ m(1, 3, 7, 11, 15) + d(0, 2, 5)`. The prime implicants are `A'B' = {0, 1, 2, 3}`, `A'D = {1, 3, 5, 7}` and `CD = {3, 7, 11, 15}`; only `CD` is essential. The don't-cares make two answers **tie**: `A'B' + CD` and `A'D + CD` (4 literals each). Without the don't-cares the answer is `A'B'D + CD` (5 literals).
- **One don't-care can change a lot.** On the Karnaugh-map page's example, `f = Σ m(6, 8, 9, 10, 11, 12, 13, 14)` has the minimal form `AB' + AC' + BCD'` (7 literals). Make cell 15 a don't-care and the octet `{8, ..., 15}` becomes legal: **`f = A + BCD'`** (4 literals).
- **Gate-O-Pedia p. 5.21 (ii)** gives the function as `Π M(4, 5, 6, 7, 8, 12) + d(1, 2, 3, 9, 11, 14)`: the *zeros* are the listed maxterms and the don't-cares are marked. Group the zeros (using the `X`s): `f' = A'B + AC'D'`, so **`f = (A + B')(A' + C + D)`** (5 literals; it is 1 on the care cells 0, 10, 13, 15 and 0 on 4, 5, 6, 7, 8, 12).

---

## 5. Product-of-sums minimization

To get a minimal **product of sums**, group the **0s** instead of the 1s. Each loop of 0s is a product term of `F'`, so you obtain `F'` as a sum of products and complement it with De Morgan's laws.

**Shortcut:** read a loop of 0s directly as a **sum** term of `F`, with the opposite polarity: a variable that is **0** over the loop appears as `X`, a variable that is **1** over the loop appears as `X'`.

![POS example](figures/de03_pos.png)

**Ex.** `F = Σ m(0, 1, 2, 5, 8, 9, 10)`. Grouping the 1s gives `B'D' + B'C' + A'C'D` (7 literals). The zeros are `{3, 4, 6, 7, 11, 12, 13, 14, 15}`; the loops `AB = {12, 13, 14, 15}`, `CD = {3, 7, 11, 15}` and `BD' = {4, 6, 12, 14}` give `F' = AB + CD + BD'`, so

**`F = (A' + B')(C' + D')(B' + D)`** (6 literals). I confirmed that it equals `F` on all 16 inputs.

Neither form is always cheaper: compute both when the question asks for the cheapest. Practice P4 below is a case where the product of sums costs 7 literals and the sum of products 10. **Do not confuse** the *minimal POS* (grouping the 0s) with the *canonical POS* `Π M(...)` of D2.

---

## 6. Five-variable maps

A five-variable map is two 4 × 4 maps, one for `A = 0` (minterms 0 to 15) and one for `A = 1` (minterms 16 to 31), drawn side by side (Gate-O-Pedia p. 5.19 draws it this way). Inside each layer the usual rules and the wrap-around apply. In addition, **the cell at the same position in the other layer is a neighbour**, because the two numbers differ only in `A`. I checked that these two rules together give exactly the pairs whose numbers differ in one bit (every cell has 5 neighbours, 80 pairs in all).

So a loop drawn at the same place in both layers is **one** group in which `A` has dropped out. Group sizes for five variables: 1 cell is 5 literals, 2 cells 4, 4 cells 3, **8 cells 2**, 16 cells 1.

![five-variable map](figures/de03_five_var.png)

**Ex 5.** `F = Σ m(0, 2, 5, 7, 13, 15, 16, 18, 21, 23, 29, 31)`. The same 2 × 2 block (`BC = 01, 11`, `DE = 01, 11`) is filled in both layers, giving the octet `{5, 7, 13, 15, 21, 23, 29, 31}`: `CE`. The corner pair `{0, 2}` and its twin `{16, 18}` form the quad `{0, 2, 16, 18}`: `B'C'E'` (it also wraps left to right). **`F = B'C'E' + CE`** (5 literals, against 60 for the twelve minterms).

**Warnings.** Some books draw the five-variable map as **one** 4 × 8 grid with Gray-coded columns. Then 16 of the 80 neighbour pairs do not share an edge on the page (I counted them), so that layout needs extra "mirror image" rules. The safe test for any layout is the definition: **two cells are neighbours exactly when their minterm numbers differ in one bit.** GATE questions almost always use four variables or fewer; beyond five variables use the tabular method of §7.

---

## 7. The tabular method (Quine–McCluskey) and Petrick's method

The K-map does by eye what a computer does by **tabulation**: first find *all* prime implicants, then solve the covering problem.

1. **Tabulate.** Write the minterms (and don't-cares) in binary and group them by the number of 1s.
2. **Combine.** Compare each term with the terms in the **next** group; two terms that differ in exactly one bit combine into a new term with a dash (`-`) in that bit. Tick both terms.
3. **Repeat** on the new column (the dashes must be in the same places) until nothing combines. The terms that were **never ticked** are the prime implicants.
4. **Prime-implicant chart.** Rows are the primes, columns are the minterms (not the don't-cares). A column with a **single** tick makes its row an essential prime implicant.
5. **Cover the rest** by inspection, or with Petrick's method.

**Worked example: 2024 Q19**, `F = Σ m(0, 2, 5, 7, 8, 10, 12, 13, 14, 15)`.

| Ones | Column 1 | `ABCD` |
|---|---|---|
| 0 | 0 | `0000` |
| 1 | 2 | `0010` |
| 1 | 8 | `1000` |
| 2 | 5 | `0101` |
| 2 | 10 | `1010` |
| 2 | 12 | `1100` |
| 3 | 7 | `0111` |
| 3 | 13 | `1101` |
| 3 | 14 | `1110` |
| 4 | 15 | `1111` |

Column 2 has **13** pairs: `(0,2) 00-0`, `(0,8) -000`, `(2,10) -010`, `(8,10) 10-0`, `(8,12) 1-00`, `(5,7) 01-1`, `(5,13) -101`, `(10,14) 1-10`, `(12,13) 110-`, `(12,14) 11-0`, `(7,15) -111`, `(13,15) 11-1`, `(14,15) 111-`. Column 3 has four quads: `-0-0 = (0, 2, 8, 10) = B'D'`, `1--0 = (8, 10, 12, 14) = AD'`, `-1-1 = (5, 7, 13, 15) = BD` and `11-- = (12, 13, 14, 15) = AB`. Every term of columns 1 and 2 was ticked, so **the four quads are the only prime implicants**.

| Prime | 0 | 2 | 5 | 7 | 8 | 10 | 12 | 13 | 14 | 15 |
|---|---|---|---|---|---|---|---|---|---|---|
| `B'D'` | ✓ | ✓ | | | ✓ | ✓ | | | | |
| `BD` | | | ✓ | ✓ | | | | ✓ | | ✓ |
| `AD'` | | | | | ✓ | ✓ | ✓ | | ✓ | |
| `AB` | | | | | | | ✓ | ✓ | ✓ | ✓ |

The columns 0 and 2 have a single tick (`B'D'`), and so do 5 and 7 (`BD`): **`B'D'` and `BD` are essential**. After taking them, only 12 and 14 remain, and each is covered by `AD'` or `AB`.

**Petrick's method** handles what is left. For every uncovered minterm write the OR of the primes that cover it, AND these sums together, and multiply out using `X + XY = X` and `XX = X`. Every product that remains is a cover; take the one with the fewest primes (then the fewest literals). Here the product is `(AD' + AB)(AD' + AB) = AD' + AB`, so either prime finishes the job, and the two minimum covers are `B'D' + BD + AB` and `B'D' + BD + AD'`, as the K-map showed.

**The cyclic function again** (Ex 3). Name the primes `P1 = A'B'`, `P2 = A'C'`, `P3 = B'C`, `P4 = BC'`, `P5 = AC`, `P6 = AB`. The minterms are covered by `0: P1 + P2`, `1: P1 + P3`, `2: P2 + P4`, `5: P3 + P5`, `6: P4 + P6`, `7: P5 + P6`. Multiplying out leaves **five** irredundant covers: `P1 P4 P5` and `P2 P3 P6` (three primes each: the two minimum covers) and three covers of four primes (`P1 P2 P5 P6`, `P1 P3 P4 P6`, `P2 P3 P4 P5`).

**Don't-cares in the tabular method.** Put the don't-cares **in the table** (they help to form bigger primes), but **not in the chart**: they need not be covered. On the Wikipedia example `f = Σ m(4, 8, 10, 11, 12, 15) + d(9, 14)` my program reproduces the page's ten pairs and its four prime implicants `AB'`, `AC`, `AD'`, `BC'D'`; two are essential (`AC`, `BC'D'`) and either `AB'` or `AD'` completes the cover.

| Situation | Method |
|---|---|
| 2–4 variables, by hand | K-map |
| 5 variables | two-layer map (carefully) or the tabular method |
| 6 or more variables | tabular method for small cases; computer tools for real designs |
| "Is expression X equal to `F`?" | compare the minterm lists |

---

## 8. Static hazards

A **hazard** is a possible glitch in a combinational circuit, caused by unequal path delays. A **static-1 hazard**: the output should stay at 1 when one input changes, but it momentarily drops to 0. A **static-0 hazard**: the output should stay at 0 but momentarily pulses to 1. (A *dynamic hazard* is an output that should change once but changes three or more times; a *function hazard* comes from two or more inputs changing at the same time and cannot be removed by changing the circuit, so this note treats only a single input change.)

![static-1 hazard](figures/de03_hazard.png)

**The standard example.** `F = AB + A'C` with `B = C = 1`: `F = A + A' = 1` whatever `A` does. Let `A` fall. `AB` falls one gate delay later, but `A'C` rises only after the inverter **and** the AND gate (two delays). For one gate delay both terms are 0, and the OR output dips to 0. With all gate delays equal to 1 my simulation gives `F(t) = 1, 1, 0, 1, 1, 1, 1` for `t = 0 … 6`. The dip is the glitch.

**The map shows why.** Cells 7 (`111`) and 3 (`011`) are neighbours (only `A` differs), but 7 lies in the loop `AB` and 3 in the loop `A'C`; **no loop contains both**. A change from one cell to the other hands the output from one product term to another, and if the first term lets go before the second takes over, the output falls for a moment.

**The rule (verified by simulation).** A two-level AND-OR circuit built from a cover has a static-1 hazard **exactly for each pair of adjacent 1-cells that no single product term contains** (one input changing; terms that never contain both `X` and `X'`). I tested this on the covers of this section and of P6, with all combinations of gate delays 1 and 3, and the pairs found by the rule were exactly the pairs that could glitch.

**The cure:** add a loop that contains both cells, the **consensus term** (D2). Here `BC` covers cells 3 and 7: `F = AB + A'C + BC` has no glitch in the simulation. `BC` is redundant for the logic function and **necessary** for glitch-free operation. The sum of **all** prime implicants is always free of static-1 hazards, because every pair of adjacent 1s is itself a legal group and so lies inside some prime implicant.

**The price: a minimum cover is usually not hazard-free.** The two minimum covers of 2024 Q19 both have hazards. `B'D' + BD + AB` has the uncovered pairs `(8, 12)` and `(10, 14)`; `B'D' + BD + AD'` has `(12, 13)` and `(14, 15)`. Adding the missing prime (`AD'` or `AB`) gives the all-primes cover, which is hazard-free but has four terms. The Wikipedia example `AB' + AC' + BCD'` has the uncovered pairs `(10, 14)` and `(12, 14)` and needs `AD'` added.

**The dual cases.**

- A two-level AND-OR circuit has **no static-0 hazard** for a single input change: a product term that is 0 before and after the change cannot be 1 in between, since every input of the term changes at most once. (I confirmed this by simulation on the 2024 Q19 cover and on random functions.)
- A two-level **OR-AND** (product-of-sums) circuit is the mirror image: it can have **static-0** hazards, for adjacent 0-cells that no single sum term contains, and no static-1 hazards. The cure is a redundant **sum** term. Example: `F = (A + B)(A' + C)` glitches high when `A` changes with `B = C = 0`; adding `(B + C)` fixes it (simulation: `F(t) = 0, 0, 1, 0, 0, 0, 0` before the fix).

**Why it matters.** A glitch on a clock, set, reset or latch-enable input can store a wrong state, so hazard-free logic is needed there and in asynchronous circuits. In a synchronous design, a glitch on a data input is harmless if it dies out before the setup time of the next clock edge (D8).

---

## 9. Past-year questions (all solved, all match the official keys)

Papers and keys: `02_Previous_Year_Papers/<year>/`. **Try each question from the paper first.**

| # | Question | Marks | Official answer | Concept it tests |
|---|---|---|---|---|
| 1 | 2024 Q19 (MCQ) | 1 | A | The essential prime implicants of a 4-variable function |
| 2 | 2026 Q56 (MSQ) | 2 | A, D | Which expressions are valid forms of a 4-variable function |

### 2024 Q19: the essential prime implicants
![2024 Q19](figures/de03_pyq_2024q19.png)

`F(A, B, C, D) = Σ m(0, 2, 5, 7, 8, 10, 12, 13, 14, 15)`. The essential prime implicants are: (A) `BD, B'D'`; (B) `BD, AB`; (C) `AB, B'D'`; (D) `BD, B'D', AB`.

The prime implicants are the four loops in the figure: `B'D'` (the four corners), `BD` (the centre block), `AD'` and `AB`. Minterms 0 and 2 are covered **only** by `B'D'`, and minterms 5 and 7 **only** by `BD`, so those two are essential. `AD'` and `AB` are prime but **not** essential: every cell of `AD'` is also in `B'D'` or `AB`, and every cell of `AB` is also in `BD` or `AD'`. The tabular method of §7 gives the same four primes and the same two essential ones. **Option (A).** Options (B), (C) and (D) name `AB`, which is not essential; (D) is the **minimum cover** `B'D' + BD + AB`, which is a different set (the answer asks for the essential primes, not for the cover).

### 2026 Q56: valid forms
![2026 Q56](figures/de03_pyq_2026q56.png)

`f(w, x, y, z) = Σ m(0, 2, 5, 7, 8, 10, 13, 14, 15)` with `w` the MSB. Which expressions are valid forms of `f`? (A) `x'z' + xz + wxy`; (B) `xz + wxy + wx'z' + w'xyz'`; (C) `x'z' + wxy + wx'z' + w'xyz'`; (D) `x'z' + xz + wyz'`.

The prime implicants are `x'z' = {0, 2, 8, 10}`, `xz = {5, 7, 13, 15}`, `wxy = {14, 15}` and `wyz' = {10, 14}`. `x'z'` and `xz` are essential. The only 1 left is cell 14, and either `wxy` or `wyz'` covers it, so there are two minimum covers, and they are options **(A)** and **(D)**. Options (B) and (C) contain the term `w'xyz'`, which is minterm **6**, and `f(6) = 0`, so both are wrong. (B) also misses minterms 0 and 2, and (C) misses 5, 7 and 13 (right panel of the figure: red cells disagree with `f`). **Options (A) and (D).**

*A note on reading the paper.* The text extracted from the question paper loses the bar over `w` in the last term of (B) and (C), so I re-read the page image to confirm `w'xyz'`. The answer does not depend on it: even if that term were `wxyz'`, (B) would still miss 0 and 2 and (C) would still miss 5, 7 and 13 (checked).

**The two questions are almost the same function.** 2026 Q56 is 2024 Q19 with minterm 12 removed. With 12 present, the cells 12–15 form the bigger loop `AB` and `{8, 10, 12, 14}` becomes `AD'`; without it, only the smaller loops `wxy` and `wyz'` exist.

---

## 10. Practice (answers at the end of this section)

**P1 · Wrap-around.** Minimize `F(A, B, C) = Σ m(0, 2, 4, 5, 6)`.

**P2 · The zeros are easier.** `F(A, B, C, D) = Σ m(0, 1, 2, 3, 5, 7, 8, 9, 10, 11, 13, 15)`. Find the minimal SOP, then the minimal POS.

**P3 · Don't-cares.** `F = Σ m(1, 3, 5, 7, 9) + d(6, 12, 13, 14, 15)`. Find the minimal SOP, and compare with the answer if the don't-cares are ignored.

**P4 · SOP or POS?** `F = Σ m(0, 1, 2, 3, 6, 7, 8, 14)`. Find the minimal SOP and the minimal POS, and say which is cheaper.

**P5 · Counting groups.** (a) How many legal groups of each size (1, 2, 4, 8, 16 cells) does the 4-variable map have? (b) How many legal groups contain a given cell?

**P6 · Hazard.** `F = AB' + BC`. Find the static-1 hazard and remove it.

<details>
<summary><b>Answers</b></summary>

- **P1:** `C' = {0, 2, 4, 6}` (wraps left to right) and `AB' = {4, 5}`: **`F = C' + AB'`** (3 literals; both essential).
- **P2:** grouping the 1s, the octet `B'` (rows 00 and 10, eight cells) and the octet `D` (columns 01 and 11, eight cells) overlap in cells 1, 3, 9, 11 and together cover all twelve 1s: **`F = B' + D`** (2 literals). The quick route is the zeros: they are `{4, 6, 12, 14} = BD'`, so `F = (BD')' = B' + D`. A single sum term is also the minimal POS, `(B' + D)`.
- **P3:** with the don't-cares, `A'D = {1, 3, 5, 7}` and `C'D = {1, 5, 9, 13}`: **`F = A'D + C'D`** (4 literals). Ignoring them, cell 9 needs `B'C'D`, giving `A'D + B'C'D` (5 literals).
- **P4:** the SOP is `A'B' + A'C + B'C'D' + BCD'` (10 literals; all four primes essential). The zeros are `{4, 5, 9, 10, 11, 12, 13, 15}`; `F' = AD + BC' + AB'C`, so **`F = (A' + D')(B' + C)(A' + B + C')`** (7 literals). **The POS is cheaper.**
- **P5:** (a) **16, 32, 24, 8, 1** (81 = `3⁴` in all; `C(4, j) · 2^(4−j)` groups of `2^j` cells). (b) **16** (`2⁴`): 1 + 4 + 6 + 4 + 1 by size.
- **P6:** the 1-cells are `{3, 4, 5, 7}`. Cells 5 (`101`) and 7 (`111`) are neighbours (only `B` changes) but lie in different loops (`AB'` and `BC`). The hazard is **`B` changing with `A = C = 1`**; add the consensus term `AC`: **`F = AB' + BC + AC`**. (Simulation with unit delays: `B` falls and `F` goes `1, 1, 0, 1, …` without `AC`.)
</details>

---

## 11. The mistakes that cost marks (checklist)

1. **A group whose size is not a power of two** (3, 5 or 6 cells), or one that is **not a rectangle** (an L, a diagonal pair, even four cells that are not a 2 × 2 block or a line).
2. **Forgetting the wrap-around**: the four corners are one quad, and the left and right columns are neighbours.
3. **A binary header** (`00, 01, 10, 11`) or cell numbers written in reading order.
4. **Stopping at a cover instead of the minimum:** loops that could still be enlarged, or a redundant loop whose 1s are all covered elsewhere.
5. **Reading a term wrongly:** a variable that is **1** over the loop is uncomplemented, **0** is complemented, **changing** is dropped (and the opposite polarity for a POS read from 0s).
6. **Essential versus chosen.** The terms of a minimum cover are not all essential: in 2024 Q19 the minimum cover contains `AB` (or `AD'`), which is prime but not essential.
7. **Believing the minimal form is unique.** The cyclic function, 2024 Q19 and 2026 Q56 each have two; "which is a valid form" can have several correct options.
8. **Treating don't-cares as cells that must be covered**, or drawing a loop made only of don't-cares.
9. **Grouping the 1s when asked for a POS** (or forgetting the complement): group the 0s, read `F'`, then complement.
10. **Dual instead of complement in the POS.** `F' = B' + AC'` gives `F = B(A' + C)`, not `B'(A + C')`.
11. **Thinking a minimum SOP is hazard-free.** It usually is not; the consensus term is redundant for the function but needed for the glitch.
12. **Trusting a text-only copy of a paper.** Overbars are lost in extracted text (this happened with 2026 Q56): check the page image.

---

## 12. One-page formula sheet (copy this)

```
K-MAP        Gray labels 00 01 11 10; cell number = row bits then column bits (first variable = MSB); the map WRAPS (left-right, top-bottom).
             Every cell has n neighbours; n·2^(n-1) neighbouring pairs: 4, 12, 32, 80 for n = 2..5 (4 variables: 24 on the page + 8 wrap-around).
GROUPS       legal = rectangle of 2^j cells, sides 1, 2 or 4, wrap-around allowed; 2^j cells remove j variables (n - j literals).  NOT legal: 3 in a row, L, diagonal, 2x3.
             4 variables: 16 cells (4 literals), 32 pairs (3), 24 quads (2), 8 octets (1), 1 whole map (0): 81 = 3^4 product terms; each cell is in 2^4 = 16 groups.
TERMS        implicant: product term implied by F.  Prime implicant: cannot lose a literal (largest group).  Essential PI: covers a 1 that no other PI covers.
             Every minimum cover contains all EPIs; the minimum cover (fewest terms, then literals) need not be unique and may have no EPI (cyclic function).
SOP          group the 1s: a variable that is 1 over the group is X, 0 is X', changing is dropped.   Valid form = any expression equal to F (list its minterms).
POS          group the 0s -> F' as SOP -> complement by De Morgan.  Reading a loop of 0s as a sum: variable 0 -> X, variable 1 -> X'.
DON'T-CARE   X = 1 if it enlarges a loop, else 0; never loop X's alone; X's need not be covered; the real circuit still outputs something on them.  Cost never rises.
5 VARIABLES  two 4x4 layers (A = 0: 0-15, A = 1: 16-31); the same position in the other layer is a neighbour; 8 cells = 2 literals.   Cell neighbours <=> numbers differ in one bit.
PARITY       odd/even parity of n variables: checkerboard, no adjacent 1s -> 2^(n-1) minterms, n·2^(n-1) literals (32 for n = 4).
TABULAR      group by number of 1s; combine terms differing in one bit (dash); never-ticked terms are the primes; chart: a single-tick column marks an EPI.
             Petrick: for each leftover minterm OR the primes covering it, AND these, multiply out with X + XY = X; shortest product = minimum cover.
HAZARDS      static-1: output should stay 1 but dips to 0.  AND-OR: one hazard per adjacent pair of 1s with no common term; cure = add the consensus term (a redundant loop).
             Sum of ALL primes is hazard-free.  AND-OR has no static-0 hazard; OR-AND has static-0 hazards (adjacent 0s with no common sum term) and no static-1.
```

---

## 13. Self-test before you move to D4

You are ready if you can, **without looking**:

- [ ] draw the 2-, 3- and 4-variable maps with the Gray-code labels and the cell numbers, and say why the labels are not in binary order
- [ ] say which groups are legal, find the four corners and other wrap-around groups, and read the product term of any group
- [ ] define implicant, prime implicant and essential prime implicant, and find them on a map (2024 Q19)
- [ ] minimize a four-variable function to a minimal SOP, say when the minimum cover is not unique, and decide which expressions are valid forms (2026 Q56)
- [ ] use don't-cares correctly, and explain why the circuit still outputs something on them
- [ ] get a minimal POS from the 0s, and decide whether SOP or POS is cheaper
- [ ] group a five-variable map across its two layers
- [ ] run the tabular method with a prime-implicant chart and use Petrick's method on what is left
- [ ] find a static-1 hazard on a map, add the consensus term, and say why a minimum cover is usually not hazard-free
- [ ] score at least 17/20 on `DE03_Conceptual_Questions.md`

**D4 preview:** static CMOS logic. A CMOS gate is a pull-down network of NMOS transistors (a series connection is an AND, a parallel connection an OR) and a pull-up network of PMOS transistors that is its **dual**. You will read a transistor-level circuit and write the Boolean function it computes (2019 Q13–Q15, 2022 Q18 and Q28, 2026 Q20), see why NAND and NOR are the natural gates and why a single CMOS stage is always inverting, and count transistors. The laws of D2 and the minimal forms of this day tell you which gate structure is cheapest.

---

## 14. Sources and further reading

**Pages read for this note.** Research passes read the six Wikipedia pages below, and I also re-read pp. 5.16–5.22 of the Gate-O-Pedia notes. Several pages came back only in part, so I mark what was read and what was not; every statement that matters was also checked in this repository.

- [Wikipedia: Karnaugh map](https://en.wikipedia.org/wiki/Karnaugh_map). **Read in part:** about 62 % of the page verbatim, the rest only as a summary. I used its account of the Gray-code layout and wrap-around adjacency, the grouping rules and the reading of SOP and POS forms, and its worked example with 1s at minterms 6 and 8 to 14 (reproduced in §4–§5 with its minimal SOP, its POS, and the effect of a don't-care at cell 15).
- [Wikipedia: Quine–McCluskey algorithm](https://en.wikipedia.org/wiki/Quine%E2%80%93McCluskey_algorithm). **Read in part:** about 58 % verbatim. I used the tabular procedure (grouping by the number of 1s, combining terms that differ in one bit, the prime-implicant chart and essential primes) and its worked example `Σ m(4, 8, 10, 11, 12, 15) + d(9, 14)`, whose pairs and four prime implicants my program reproduces exactly.
- [Wikipedia: Petrick's method](https://en.wikipedia.org/wiki/Petrick%27s_method). **Read in full:** the product-of-sums method and its cyclic example with six prime implicants and two covers of three primes. The page labels the primes differently from my `P1` to `P6`.
- [Wikipedia: Hazard (logic)](https://en.wikipedia.org/wiki/Hazard_(logic)). **Article body read in full:** the definitions of static, dynamic and function hazards, and the removal of a static hazard by adding a redundant (consensus) term.
- [Wikipedia: Implicant](https://en.wikipedia.org/wiki/Implicant). **Read in full:** the definitions of implicant, prime implicant and essential prime implicant that §2 uses.
- [Wikipedia: Don't-care term](https://en.wikipedia.org/wiki/Don%27t-care_term). **Read in part:** about 80 % verbatim: the definition (an input combination for which the output does not matter, for instance because it can never occur), the `X` notation and the use on a Karnaugh map. My BCD examples are my own.
- **Gate-O-Pedia notes, pp. 5.16–5.22** (`01_Notes/`). Read as **extracted text**: the overbars (complement bars) are lost and the K-map figures are not in the text, so the notes' worked examples were **re-derived here** and checked: `Σ m(0, 1, 2, 4, 5, 6, 8, 9, 12, 13, 14)` (p. 5.20), the two don't-care examples (p. 5.21) and `Σ m(2, 3, 6, 7, 8, 10, 11, 13, 14)` and `Σ m(0, 1, 2, 3, 6, 7, 13, 15)` with its essential prime implicants and the extra prime `BCD` (p. 5.22). The expressions printed in this note are my own solutions. On p. 5.22 the printed answers have the same number of terms and the same literal counts as mine (the bars are lost, so I compared the shapes); the solutions on pp. 5.20 and 5.21 are figures that are not in the text. The last example on p. 5.22 depends on a figure that is not in the text, so I did not use it.

**Not on those pages, so derived and verified in this repository** (`tools/verify_de03.py`): that wrapped-map adjacency equals "differs in one bit" for 2, 3 and 4 variables and for the two-layer five-variable map; the 24 + 8 split of the 32 neighbour pairs; the identification of the legal groups with the 81 product terms and the count of groups by size and per cell; the minimum covers of every example (two independent prime finders, an exhaustive cover search, and the check that no cover with more terms has fewer literals); the parity counts; the full Quine–McCluskey columns of 2024 Q19, its chart and Petrick's product; the five irredundant covers of the cyclic function; the gate-level simulations of the hazards (the one-gate-delay glitch, the "adjacent 1s with no common term" rule on five covers, the consensus fixes, the absence of static-0 hazards in AND-OR networks, the OR-AND dual and the hazard-freeness of the all-primes cover); and both past-year solutions with their official answers.

**Recommended practice:** the Gate-O-Pedia notes, pp. 5.16–5.22, for extra problems. M. Morris Mano's *Digital Design* and the NPTEL digital-circuits courses are the usual companions, but I did not extract their text for this note.
