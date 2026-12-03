# Digital Day 3 — 20 Conceptual Questions (Karnaugh Maps and Minimization)

**Companion to:** `DE03_Karnaugh_Maps_and_Minimization.md` (read §1–§8 first)
**Time:** 40 minutes, pencil and paper. No calculator is needed. **Draw a K-map for every question that gives a function.**
**Format:** GATE style. Each question tests **one idea**, and the wrong options are the mistakes students actually make.

| Type | How it works | Self-score |
|---|---|---|
| **MCQ** | exactly one correct option | 1 mark if right |
| **MSQ** | one or more correct options; **no partial credit** | 1 mark only if your set is exactly right |
| **NAT** | type a number, no options | 1 mark if right |

Every answer is re-checked by `tools/verify_de03.py`: the group and prime-implicant claims by enumerating all product terms, the minimum costs by an exhaustive search over covers, the equivalence of every expression by comparing it with the function on all inputs, and the hazard answers by a gate-level simulation. Each answer was also derived by hand.

## What is in the set

| # | Type | Concept | Level | Review in the D3 note |
|---|---|---|---|---|
| 1 | NAT | Neighbouring pairs of cells on a 4-variable map | Easy | §1 |
| 2 | MCQ | Why the labels are in Gray order | Easy | §1 |
| 3 | MSQ | Which groups of cells are legal | Medium | §2 |
| 4 | NAT | Literals in a group of 8 cells (six variables) | Easy | §2 |
| 5 | MCQ | Reading the term of a wrap-around group | Medium | §2, §3 |
| 6 | MCQ | Essential prime implicants (2024 Q19 style) | Medium | §2, §9 |
| 7 | MSQ | A prime implicant that is neither essential nor needed | Medium | §2, §3 |
| 8 | MSQ | A cyclic function | Hard | §3, §7 |
| 9 | NAT | Counting the prime implicants of a ring | Hard | §2, §3 |
| 10 | MSQ | Which expressions are valid forms (2026 Q56 style) | Medium | §3, §9 |
| 11 | MSQ | What a don't-care allows | Medium | §4 |
| 12 | NAT | Minimizing with don't-cares | Medium | §4 |
| 13 | MCQ | Minimal product of sums | Medium | §5 |
| 14 | NAT | The parity function on a map | Medium | §3 |
| 15 | NAT | A five-variable map | Medium | §6 |
| 16 | MSQ | Which minterms combine in the tabular method | Medium | §7 |
| 17 | NAT | Petrick's method on a triangle of primes | Medium | §7 |
| 18 | MCQ | Which term removes a static-1 hazard | Medium | §8 |
| 19 | MSQ | True statements about hazards | Medium | §8 |
| 20 | NAT | Counting the legal groups of four cells | Hard | §2 |

---

## Part A: The map, adjacency and groups

### Q1 · NAT
On a four-variable K-map two cells are *neighbours* if their minterm numbers differ in exactly one bit (so the wrap-around edges count). The number of distinct pairs of neighbouring cells is ______.

### Q2 · MCQ
The rows and the columns of a four-variable K-map are labelled `00, 01, 11, 10`. The reason is that:

- (A) cells that are neighbours on the map, including cells on opposite edges, then differ in exactly one variable
- (B) any order of the labels would do, as long as the minterm numbers written in the cells are correct
- (C) with the order `00, 01, 10, 11` the cells under `01` and `10` would still differ in only one variable
- (D) the minterm numbers then increase from left to right in every row

### Q3 · MSQ
Which of the following sets of cells of a four-variable K-map (the numbers are minterm numbers) can be circled as **one** group that stands for a single product term?

- (A) `{0, 2, 8, 10}`
- (B) `{1, 3, 9, 11}`
- (C) `{0, 1, 3, 4, 5, 7}`
- (D) `{0, 1, 4, 12}`

### Q4 · NAT
A product term of a six-variable function covers exactly 8 of the 64 minterms. The product term contains ______ literals.

### Q5 · MCQ
On a four-variable map (rows `AB`, columns `CD`) the four 1-cells `{4, 6, 12, 14}` form one group. The product term it represents is:

- (A) `BD'`
- (B) `B'D`
- (C) `AC`
- (D) `BD`

---

## Part B: Prime implicants, essential prime implicants and minimal SOP

### Q6 · MCQ
For the function `F(A, B, C, D) = Σ m(1, 3, 4, 6, 9, 10, 11, 14)` the essential prime implicants are:

- (A) `B'D` and `A'BD'`
- (B) `B'D`, `A'BD'` and `ACD'`
- (C) `A'BD'`, `BCD'`, `ACD'` and `AB'C`
- (D) `B'D` and `ACD'`

### Q7 · MSQ
`F(A, B, C, D) = Σ m(0, 1, 3, 7, 8, 9, 11, 15)`. Which statements are correct?

- (A) `B'D` is a prime implicant of `F`
- (B) `B'D` is an essential prime implicant of `F`
- (C) The minimum sum-of-products expression of `F` is `B'C' + CD`
- (D) `F` has exactly two prime implicants

### Q8 · MSQ
`F(A, B, C) = Σ m(0, 1, 3, 4, 6, 7)`. Which statements are correct?

- (A) `F` has six prime implicants
- (B) `F` has exactly two essential prime implicants
- (C) `F` has two different minimum sum-of-products expressions
- (D) Every minimum sum-of-products expression of `F` contains 6 literals

### Q9 · NAT
The function `F(A, B, C, D) = Σ m(1, 2, 3, 6, 8, 9, 12, 14)` has ______ prime implicants.

### Q10 · MSQ
`F(A, B, C, D) = Σ m(0, 1, 2, 3, 4, 6, 8, 9, 11, 15)`. Which of the following expressions are valid forms of `F` (that is, equal to `F` for every input)?

- (A) `A'D' + ACD + B'C' + B'D`
- (B) `A'B' + A'D' + ACD + B'C'`
- (C) `A'D' + ACD + B'C'`
- (D) `A'B' + A'D' + ACD + B'C' + B'D`

---

## Part C: Don't-cares, product of sums, parity and five variables

### Q11 · MSQ
Which statements about don't-care cells in K-map minimization are correct?

- (A) Each don't-care may independently be treated as 0 or as 1, whichever gives the simpler expression
- (B) Every don't-care cell must be included in some group
- (C) A group made up only of don't-care cells should be drawn, because it can only help
- (D) Allowing don't-cares can never increase the minimum number of literals

### Q12 · NAT
`F(A, B, C, D) = Σ m(1, 5, 6, 7, 11, 12, 13, 15) + d(3, 9, 14)`. The minimum sum-of-products form of `F` has a total of ______ literals.

### Q13 · MCQ
`F(A, B, C) = Π M(0, 1, 4, 5, 6)`, with `A` the most significant bit. The minimal product-of-sums form of `F` is:

- (A) `B(A' + C)`
- (B) `B'(A + C')`
- (C) `B' + AC'`
- (D) `(A' + B)(B + C)`

### Q14 · NAT
The minimum sum-of-products form of `Y = A ⊕ B ⊕ C ⊕ D` has a total of ______ literals.

### Q15 · NAT
`F(A, B, C, D, E) = Σ m(2, 3, 5, 10, 11, 18, 19, 21, 26, 27)`. The minimum sum-of-products form of `F` has a total of ______ literals.

---

## Part D: The tabular method and static hazards

### Q16 · MSQ
In the first step of the tabular (Quine–McCluskey) method for a function of four variables, which of the following pairs of minterms combine into one term?

- (A) `m3` and `m4`
- (B) `m5` and `m13`
- (C) `m3` and `m5`
- (D) `m10` and `m14`

### Q17 · NAT
In Petrick's method, after the essential prime implicants are removed, three minterms remain. The first is covered by `P1` or `P2`, the second by `P2` or `P3`, the third by `P3` or `P1`. The product `(P1 + P2)(P2 + P3)(P3 + P1)` is multiplied out and simplified. The number of different covers that use the **smallest possible number of prime implicants** is ______.

### Q18 · MCQ
A two-level AND-OR circuit realizes `F(A, B, C, D) = B'D' + BD + AB`, which is `Σ m(0, 2, 5, 7, 8, 10, 12, 13, 14, 15)`. To make the circuit free of static-1 hazards for every single-input change, the **one** product term that must be added is:

- (A) `AD'`
- (B) `A'D`
- (C) `BD'`
- (D) `AC`

### Q19 · MSQ
Which statements about static hazards are correct? (Assume that no product term contains both a variable and its complement.)

- (A) A static-1 hazard in a two-level AND-OR circuit can be removed by adding a redundant product term
- (B) A minimum-cost sum-of-products circuit is always free of static hazards
- (C) A two-level AND-OR circuit has no static-0 hazard when a single input changes
- (D) Static hazards arise only when two or more inputs change at the same time

### Q20 · NAT
The number of different groups of **exactly four cells** that can legally be circled on a four-variable K-map (wrap-around allowed) is ______.

---

## Score yourself

<details>
<summary><b>Answer key (open after you finish all 20)</b></summary>

| Q | Answer | Q | Answer |
|---|---|---|---|
| 1 | 32 (range 32 to 32) | 11 | A, D |
| 2 | A | 12 | 5 (range 5 to 5) |
| 3 | A, B | 13 | A |
| 4 | 3 (range 3 to 3) | 14 | 32 (range 32 to 32) |
| 5 | A | 15 | 6 (range 6 to 6) |
| 6 | A | 16 | B, D |
| 7 | A, C | 17 | 3 (range 3 to 3) |
| 8 | A, C, D | 18 | A |
| 9 | 8 (range 8 to 8) | 19 | A, C |
| 10 | A, B, D | 20 | 24 (range 24 to 24) |

**How to read your score**

| Score | What to do |
|---|---|
| 17–20 | You are ready for D4 (static CMOS logic). |
| 13–16 | Re-read the "Review" section for each question you missed, then redo only those questions tomorrow. |
| 12 or less | Re-read §1–§6 of the D3 note, redo Ex 1–Ex 3 and the two past-year questions with the solution covered, then retake this set after 24 hours. |

Keep a note of **why** each miss happened: a layout slip (the Gray labels, the wrap-around, the cell numbers), a grouping slip (an illegal group, a group that is not prime, essential versus chosen), a reading slip (the polarity of a term, SOP versus POS, don't-cares) or a tabular and hazard slip. Those are four different fixes.

</details>

## Solutions

<details>
<summary><b>Q1 · Neighbouring pairs of cells on a 4-variable map</b></summary>

**Answer: 32.**

Two cells are neighbours when their numbers differ in one bit, so each of the 16 cells has exactly 4 neighbours (one for each variable). Counting the neighbours of every cell gives `16 × 4 = 64`, which counts each pair twice, so there are `64 / 2 =` **32** pairs (in general `n · 2^(n−1)`). Of these, 24 share an edge on the page and 8 are the wrap-around pairs. The usual wrong answers are 24 (forgetting the wrap-around) and 64 (counting every pair twice).

*Review:* §1.
</details>

<details>
<summary><b>Q2 · Why the labels are in Gray order</b></summary>

**Answer: A.**

The order `00, 01, 11, 10` makes every pair of neighbouring labels, including the last and the first, differ in one bit, so neighbouring cells differ in one variable. That is exactly what lets a group of cells stand for a product term. (B) is false: with another order the groups would be wrong. (C) is false: `01` and `10` differ in **two** bits, and `00` and `10`, which differ in one, would be separated. (D) is false: the first row reads `0 1 3 2`.

*Review:* §1.
</details>

<details>
<summary><b>Q3 · Which groups of cells are legal</b></summary>

**Answer: A, B.**

A legal group is a **rectangle** of `2^j` cells on the wrapped map. (A) The four corners form a 2 × 2 block across the edges: `B'D'`. (B) Columns `01` and `11` of rows `00` and `10` (the rows touch across the top and bottom edges) form a 2 × 2 block: `B'D`. (C) has six cells, not a power of two, and no product term covers exactly those cells. (D) has four cells, but they form an L: `1` (`0001`) and `12` (`1100`) differ in three bits, so no product term with two free variables contains all four. A power-of-two count is necessary, but the shape has to be a rectangle too.

*Review:* §2.
</details>

<details>
<summary><b>Q4 · Literals in a group of 8 cells (six variables)</b></summary>

**Answer: 3.**

A product term with `k` literals out of `n` variables covers `2^(n−k)` minterms. Here `2^(6−k) = 8`, so `6 − k = 3` and `k =` **3**. (A group of `2^j` cells removes `j` variables.) Wrong answers are 8 (the number of cells) and 5.

*Review:* §2.
</details>

<details>
<summary><b>Q5 · Reading the term of a wrap-around group</b></summary>

**Answer: A.**

The cells `4, 6, 12, 14` are `0100, 0110, 1100, 1110`. In all four, `B = 1` and `D = 0`; `A` and `C` take both values, so they drop out. The term is `BD'`. The group is the two middle rows of columns `00` and `10`, so it wraps across the left and right edges. (B) reverses both polarities, (C) writes down the variables that change, and (D) forgets to complement `D`.

*Review:* §2, §3.
</details>

<details>
<summary><b>Q6 · Essential prime implicants (2024 Q19 style)</b></summary>

**Answer: A.**

The prime implicants are `B'D = {1, 3, 9, 11}`, `A'BD' = {4, 6}`, `BCD' = {6, 14}`, `ACD' = {10, 14}` and `AB'C = {10, 11}`. Minterms 1, 3 and 9 lie **only** in `B'D`, and minterm 4 lies **only** in `A'BD'`, so these two are essential. Each of the cells 6, 10, 11 and 14 lies in two prime implicants, so nothing else is essential. The minimum cover `B'D + A'BD' + ACD'` needs one more loop for the cells 10 and 14, and `ACD'` covers both, but it is **chosen**, not essential. That is the trap in (B).

*Review:* §2, §9.
</details>

<details>
<summary><b>Q7 · A prime implicant that is neither essential nor needed</b></summary>

**Answer: A, C.**

The loops are `B'C' = {0, 1, 8, 9}`, `B'D = {1, 3, 9, 11}` and `CD = {3, 7, 11, 15}`, so `F` has **three** prime implicants and (D) is false. `B'D` cannot be enlarged (`B'` and `D` each contain a 0), so it is prime (A is true). But its cells are all covered by the other two: 1 and 9 by `B'C'`, 3 and 11 by `CD`. So it is **not essential** (B is false), and the minimum SOP is `B'C' + CD` (C is true; 4 literals). The term `B'D` is the consensus of `B'C'` and `CD`: the circuit does not need it for the logic, but it is what removes the static-1 hazard between the neighbouring cells 1 and 3 (and 9 and 11).

*Review:* §2, §3, §8.
</details>

<details>
<summary><b>Q8 · A cyclic function</b></summary>

**Answer: A, C, D.**

The 1s `0, 1, 3, 7, 6, 4` form a ring in which each cell is a neighbour of the next (and `4` is a neighbour of `0`). Every 1 therefore has exactly two neighbouring 1s: the six pairs `A'B' = {0, 1}`, `A'C = {1, 3}`, `BC = {3, 7}`, `AB = {6, 7}`, `AC' = {4, 6}` and `B'C' = {0, 4}` are all the prime implicants (A is true), and each 1 lies in exactly two of them, so **none is essential** (B is false). Three disjoint pairs cover the ring, in two ways: `A'B' + BC + AC'` and `A'C + AB + B'C'`. Both have three terms and 6 literals (C and D are true).

*Review:* §3, §7.
</details>

<details>
<summary><b>Q9 · Counting the prime implicants of a ring</b></summary>

**Answer: 8.**

List the neighbouring pairs among the eight 1s `{1, 2, 3, 6, 8, 9, 12, 14}`: `1–3`, `3–2`, `2–6`, `6–14`, `14–12`, `12–8`, `8–9` and `9–1`. These eight pairs form a closed ring of eight cells, and there are no other neighbouring pairs among them. There is no group of four (a quad would need a four-cell cycle), so no pair can be enlarged: every pair is prime. A ring is also a cyclic function: each cell lies in two pairs, so none is essential, and the two ways of choosing four disjoint pairs give two minimum covers. The answer is **8**. Two of the pairs, `12–14` and `1–9`, are wrap-around pairs, so the usual wrong answers are 6 (missing those two) and 4 (the size of a minimum cover).

*Review:* §2, §3.
</details>

<details>
<summary><b>Q10 · Which expressions are valid forms (2026 Q56 style)</b></summary>

**Answer: A, B, D.**

The prime implicants are `A'B' = {0, 1, 2, 3}`, `A'D' = {0, 2, 4, 6}`, `ACD = {11, 15}`, `B'C' = {0, 1, 8, 9}` and `B'D = {1, 3, 9, 11}`. The cells 4 and 6 force `A'D'`, cell 15 forces `ACD` and cell 8 forces `B'C'`: these three are essential. After them only cell 3 is left, and `A'B'` or `B'D` covers it, so there are **two minimum covers**, (A) and (B). Option (C) is just the three essential primes: it gives 0 for the input `0011` (cell 3), where `F = 1`, so it is not equal to `F`. Option (D) is the sum of all five prime implicants: it is equal to `F`, so it is a **valid form**, although not a minimal one.

*Review:* §3, §9.
</details>

<details>
<summary><b>Q11 · What a don't-care allows</b></summary>

**Answer: A, D.**

(A) is the rule: each `X` is treated as 1 only if that makes a loop larger. (B) is false: a don't-care need not be covered. Take the BCD prime detector of §4, `F = Σ m(2, 3, 5, 7) + d(10, …, 15)`: its minimum cover `B'C + BD` leaves the don't-cares 12 and 14 uncovered. (C) is false: a loop of don't-cares alone adds a term and covers no required 1. In the same example `AB = {12, 13, 14, 15}` is a prime implicant made only of don't-cares, and it is not in the minimum cover (adding it would raise the cost from 4 literals to 6). (D) is true: every cover that is valid without the don't-cares is still valid with them, so the minimum cost cannot rise.

*Review:* §4.
</details>

<details>
<summary><b>Q12 · Minimizing with don't-cares</b></summary>

**Answer: 5.**

The column `D` (cells 1, 3, 5, 7, 9, 11, 13, 15) covers the 1s 1, 5, 7, 11, 13, 15 when the don't-cares 3 and 9 are used as 1s. The cell 6 needs `BC = {6, 7, 14, 15}` (using the don't-care 14) and the cell 12 needs `AB = {12, 13, 14, 15}` (using 14 again). So **`F = D + BC + AB`**, a total of `1 + 2 + 2 =` **5** literals. Ignoring the don't-cares the minimum is `A'BC + A'C'D + ABC' + ACD` with **12** literals, which is the usual wrong answer.

*Review:* §4.
</details>

<details>
<summary><b>Q13 · Minimal product of sums</b></summary>

**Answer: A.**

The zeros of `F` are the listed maxterms `{0, 1, 4, 5, 6}`, so `F' = Σ m(0, 1, 4, 5, 6)`. On the 3-variable map the four cells with `B = 0` form `B'` and cells 4 and 6 form `AC'`: `F' = B' + AC'`. Complementing, **`F = B(A' + C)`**. (B) is the **dual** of `F'` (the complement needs every variable complemented, too), (C) is `F'` itself, and (D) is the sum of products `A'B + BC` with AND and OR swapped: it equals `B + A'C`, which is 1 for the inputs `001` and `110`, where `F = 0`.

*Review:* §5.
</details>

<details>
<summary><b>Q14 · The parity function on a map</b></summary>

**Answer: 32.**

`A ⊕ B ⊕ C ⊕ D` is 1 when an **odd** number of inputs is 1. Two minterms with an odd number of 1s differ in an even number of bits, so no two are neighbours: the map is a checkerboard and no group is larger than one cell. All 8 minterms are prime implicants (and essential), and each has 4 literals: `8 × 4 =` **32** literals (in general `n · 2^(n−1)`).

*Review:* §3.
</details>

<details>
<summary><b>Q15 · A five-variable map</b></summary>

**Answer: 6.**

The cells `{2, 3, 10, 11}` in the layer `A = 0` and `{18, 19, 26, 27}` in the layer `A = 1` sit at the same positions, so they form one octet in which `A` and `B` drop out: `C'D` (2 literals). The cell 5 and its twin 21 are neighbours across the layers (they differ only in `A`) and form the pair `B'CD'E` (4 literals). So **`F = C'D + B'CD'E`**: `2 + 4 =` **6** literals. Treating the two layers separately would give four terms (`A'C'D`, `AC'D`, and the two minterms 5 and 21) and 16 literals.

*Review:* §6.
</details>

<details>
<summary><b>Q16 · Which minterms combine in the tabular method</b></summary>

**Answer: B, D.**

Two minterms combine only if their binary codes differ in **exactly one bit**. (A) `m3 = 0011` and `m4 = 0100` differ in three bits: consecutive numbers are not necessarily neighbours. (B) `0101` and `1101` differ in one bit, so they combine into `-101`. (C) `0011` and `0101` differ in two bits: their numbers differ by 2, a power of two, which is **necessary but not sufficient**. (D) `1010` and `1110` differ in one bit: `1-10`.

*Review:* §7.
</details>

<details>
<summary><b>Q17 · Petrick's method on a triangle of primes</b></summary>

**Answer: 3.**

`(P1 + P2)(P2 + P3) = P2 + P1P3` (the terms `P1P2` and `P2P3` are absorbed by `P2`). Multiplying by `(P3 + P1)` gives `P2P3 + P1P2 + P1P3 + P1P3`, that is `P1P2 + P2P3 + P1P3`: the majority function (D2 §7). Every product has two primes, and no single prime covers all three minterms. So there are **3** covers with the smallest number of primes: `{P1, P2}`, `{P2, P3}` and `{P1, P3}`.

*Review:* §7.
</details>

<details>
<summary><b>Q18 · Which term removes a static-1 hazard</b></summary>

**Answer: A.**

The adjacent pairs of 1-cells that no term of `B'D' + BD + AB` contains are `(8, 12)` and `(10, 14)` (8 and 10 lie in `B'D'`, but 12 and 14 lie in `AB`). The single term that contains both pairs is `AD' = {8, 10, 12, 14}`, which is a prime implicant of `F`. The other options are not implicants: `A'D = {1, 3, 5, 7}` contains the 0s at 1 and 3, `BD' = {4, 6, 12, 14}` contains 4 and 6, and `AC = {10, 11, 14, 15}` contains 11, so adding any of them would change the function. With `AD'` added the cover is the sum of all prime implicants, which is hazard-free.

*Review:* §8.
</details>

<details>
<summary><b>Q19 · True statements about hazards</b></summary>

**Answer: A, C.**

(A) is true: the redundant consensus term holds the output at 1 while the other terms hand over. (B) is false: the minimum covers of 2024 Q19 have static-1 hazards (adjacent 1-cells with no common term). (C) is true: with a single input changing, a product term that is 0 before and after cannot be 1 in between, because each of its inputs changes at most once. (D) is false: static hazards occur when **one** input changes; two or more inputs changing together cause function hazards.

*Review:* §8.
</details>

<details>
<summary><b>Q20 · Counting the legal groups of four cells</b></summary>

**Answer: 24.**

A group of four cells is a product term with `4 − 2 = 2` literals: choose the two variables that stay (`C(4, 2) = 6` ways) and their values (`2² = 4` ways): `6 × 4 =` **24**. The same total by shape: 16 squares of 2 × 2 (the top-left corner can be any of the 16 cells, because the map wraps around), 4 rows of four cells and 4 columns of four cells. The usual mistake is to count only what you can see without wrapping: the 4 + 4 lines and the 9 squares, which is 17.

*Review:* §2.
</details>
