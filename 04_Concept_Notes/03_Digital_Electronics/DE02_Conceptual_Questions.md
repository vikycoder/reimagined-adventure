# Digital Day 2 — 20 Conceptual Questions (Boolean Algebra and Logic Gates)

**Companion to:** `DE02_Boolean_Algebra_and_Logic_Gates.md` (read §1–§7 first)
**Time:** 40 minutes, pencil and paper. No calculator is needed.
**Format:** GATE style. Each question tests **one idea**, and the wrong options are the mistakes students actually make.

| Type | How it works | Self-score |
|---|---|---|
| **MCQ** | exactly one correct option | 1 mark if right |
| **MSQ** | one or more correct options; **no partial credit** | 1 mark only if your set is exactly right |
| **NAT** | type a number, no options | 1 mark if right |

Every answer is re-checked by `tools/verify_de02.py`: the identities on every assignment of the variables, the canonical forms by direct enumeration, the gate counts by an exhaustive search over circuits, functional completeness by computing the set of functions a gate set can build. Each answer was also derived by hand.

## What is in the set

| # | Type | Concept | Level | Review in the D2 note |
|---|---|---|---|---|
| 1 | NAT | How many functions of three variables | Easy | §1 |
| 2 | NAT | Symmetric two-input functions | Medium | §1 |
| 3 | MCQ | Simplifying with the consensus theorem | Medium | §2, §3 |
| 4 | NAT | Literals in a minimal SOP | Medium | §2, §3 |
| 5 | MCQ | De Morgan on a nested expression | Easy | §2 |
| 6 | MSQ | Which identities are correct | Medium | §2, §6 |
| 7 | MCQ | The dual of an identity | Medium | §2 |
| 8 | NAT | Minterm numbers and the bit order | Medium | §4 |
| 9 | MCQ | Reading a product of maxterms | Medium | §4 |
| 10 | MCQ | Converting Σ m into Π M | Medium | §4 |
| 11 | NAT | XOR from NAND gates | Medium | §5 |
| 12 | MCQ | Reading a NOR-NOR circuit | Medium | §5 |
| 13 | MSQ | Functional completeness | Hard | §5 |
| 14 | NAT | NAND gates for a two-level circuit | Easy | §5 |
| 15 | NAT | A "strange" gate and the constants (2022 Q49 style) | Hard | §5, §8 |
| 16 | NAT | Counting the ones of a parity function | Easy | §6 |
| 17 | MSQ | XOR identities | Medium | §6 |
| 18 | MCQ | "Exactly two of three" versus "at least two" | Medium | §4, §6, §7 |
| 19 | MCQ | Self-duality and the AND/OR special cases of the majority gate | Medium | §7 |
| 20 | NAT | Counting self-dual functions | Hard | §7 |

---

## Part A: Functions and the laws of Boolean algebra

### Q1 · NAT
The number of distinct Boolean functions of three variables `A, B, C` is ______.

### Q2 · NAT
A two-variable function is *symmetric* if `f(A, B) = f(B, A)` for every input. Among the 16 Boolean functions of `A` and `B`, the number that are symmetric is ______.

### Q3 · MCQ
The expression `(A + B)(A' + C)(B + C)` is equal to:

- (A) `AC + A'B`
- (B) `AB + A'C`
- (C) `AC`
- (D) `A'B + BC`

### Q4 · NAT
The minimum sum-of-products form of `F = AB + A'C + BC` contains a total of ______ literals.

### Q5 · MCQ
The expression `(A + BC')'` is equal to:

- (A) `A'B + A'C'`
- (B) `A'B' + A'C`
- (C) `A'B'C`
- (D) `A' + B'C`

### Q6 · MSQ
Which of the following identities are correct?

- (A) `A + A'B = A + B`
- (B) `A(A' + B) = AB`
- (C) `A + BC = (A + B)C`
- (D) `(A ⊕ B)' = AB + A'B'`

### Q7 · MCQ
The **dual** of the identity `A + A'B = A + B` is:

- (A) `A(A'B) = AB`
- (B) `A' + AB' = A' + B'`
- (C) `A(A' + B) = AB`
- (D) `A + A'B = AB`

---

## Part B: Canonical forms

### Q8 · NAT
Let `F(A, B, C) = (A + B)C'`, where `A` is the **most significant** bit of the minterm number. If `F = Σ m(i₁, i₂, …)`, then the sum `i₁ + i₂ + …` of the minterm numbers is ______.

### Q9 · MCQ
For three variables (`A` the most significant bit) `F(A, B, C) = Π M(0, 2, 4, 6)`. Then `F` is equal to:

- (A) `A`
- (B) `C`
- (C) `C'`
- (D) `A'`

### Q10 · MCQ
For three variables, `F = Σ m(0, 2, 4)`. In product-of-maxterms form, `F` equals:

- (A) `Π M(0, 2, 4)`
- (B) `Π M(1, 3, 5)`
- (C) `Π M(1, 3, 5, 6, 7)`
- (D) `Π M(3, 5, 7)`

---

## Part C: Universal gates

### Q11 · NAT
Only the uncomplemented inputs `A` and `B` are available, and only 2-input NAND gates may be used. The minimum number of gates needed to build an **XOR** gate is ______.

### Q12 · MCQ
Three 2-input NOR gates are connected as `G1 = NOR(A, B)`, `G2 = NOR(C, D)` and `G3 = NOR(G1, G2)`. The output `Y = G3` is:

- (A) `(A + B)(C + D)`
- (B) `AB + CD`
- (C) `A + B + C + D`
- (D) `A'B'C'D'`

### Q13 · MSQ
Only the inputs `A` and `B` and the listed gates may be used (**no constant inputs**; any number of gates). Which of the following gate sets can realize **every** Boolean function of `A` and `B`?

- (A) 2-input NOR only
- (B) 2-input AND and 2-input OR
- (C) 2-input XOR and 2-input AND
- (D) 2-input AND and NOT

### Q14 · NAT
Only the uncomplemented inputs `A, B, C, D` are available. The minimum number of 2-input NAND gates needed to realize `F = AB + CD` is ______.

### Q15 · NAT
A gate `E` has the output `E(X, Y) = X' + Y`. The constants `0` and `1` are also available as inputs. The minimum number of `E` gates needed to realize a 2-input NAND, `(AB)'`, is ______.

---

## Part D: XOR, symmetric functions and the majority gate

### Q16 · NAT
`Y = A ⊕ B ⊕ C ⊕ D`. The number of the 16 input combinations for which `Y = 1` is ______.

### Q17 · MSQ
Which of the following identities are correct?

- (A) `A ⊕ AB = AB'`
- (B) `A ⊕ (A + B) = B`
- (C) `A ⊕ B ⊕ AB = A + B`
- (D) `A ⊕ B = A + B`

### Q18 · MCQ
A three-input function `F(A, B, C)` is 1 **exactly when two of the three inputs are 1**, and 0 otherwise. In canonical form (`A` the most significant bit) `F` is:

- (A) `Σ m(3, 5, 6)`
- (B) `Σ m(3, 5, 6, 7)`
- (C) `Σ m(1, 2, 4)`
- (D) `Σ m(1, 2, 4, 7)`

### Q19 · MCQ
For the three-input majority function `F(X, Y, Z) = XY + YZ + ZX`, which statement is **true**?

- (A) `F(X', Y', Z') = [F(X, Y, Z)]'`
- (B) `F(X', Y', Z') = F(X, Y, Z)`
- (C) `F(X, Y, 1) = XY`
- (D) `F(X, Y, 0) = X + Y`

### Q20 · NAT
A function `f(A, B)` is *self-dual* if `f(A', B') = [f(A, B)]'` for every input. The number of self-dual functions among the 16 Boolean functions of two variables is ______.

---

## Score yourself

<details>
<summary><b>Answer key (open after you finish all 20)</b></summary>

| Q | Answer | Q | Answer |
|---|---|---|---|
| 1 | 256 (range 256 to 256) | 11 | 4 (range 4 to 4) |
| 2 | 8 (range 8 to 8) | 12 | A |
| 3 | A | 13 | A, D |
| 4 | 4 (range 4 to 4) | 14 | 3 (range 3 to 3) |
| 5 | B | 15 | 2 (range 2 to 2) |
| 6 | A, B, D | 16 | 8 (range 8 to 8) |
| 7 | C | 17 | A, C |
| 8 | 12 (range 12 to 12) | 18 | A |
| 9 | B | 19 | A |
| 10 | C | 20 | 4 (range 4 to 4) |

**How to read your score**

| Score | What to do |
|---|---|
| 17–20 | You are ready for D3 (Karnaugh maps). |
| 13–16 | Re-read the "Review" section for each question you missed, then redo only those questions tomorrow. |
| 12 or less | Re-read §1–§6 of the D2 note, redo the worked examples with the solution covered, then retake this set after 24 hours. |

Keep a note of **why** each miss happened: a law mix-up (De Morgan, dual versus complement, the OR-over-AND distributive law), a numbering slip (the minterm bit order, `Σ m` versus `Π M`), a universal-gate slip (counting gates, forgetting a constant) or a parity and majority property. Those are four different fixes.

</details>

## Solutions

<details>
<summary><b>Q1 · How many functions of three variables</b></summary>

**Answer: 256.**

A function of three variables is fixed by its truth table, which has `2³ = 8` rows, and each row can independently be 0 or 1. So there are `2⁸ =` **256** functions (in general `2^(2ⁿ)`: 16 for `n = 2`, 65,536 for `n = 4`). Common wrong answers are 8 (that is the number of rows) and 9 (`3²`); the count is the number of ways to fill in the rows.

*Review:* §1.
</details>

<details>
<summary><b>Q2 · Symmetric two-input functions</b></summary>

**Answer: 8.**

Symmetry only forces the rows `AB = 01` and `AB = 10` to carry the same value. The truth table then has **three** independent entries: `f(0,0)`, the common value `f(0,1) = f(1,0)`, and `f(1,1)`. That gives `2³ =` **8** symmetric functions: `0`, AND, OR, NAND, NOR, XOR, XNOR and `1`. The other eight (`A`, `B`, `A'`, `B'`, `AB'`, `A'B`, `A + B'`, `A' + B`) treat the two inputs differently.

*Review:* §1.
</details>

<details>
<summary><b>Q3 · Simplifying with the consensus theorem</b></summary>

**Answer: A.**

`(A + B)(A' + C) = AA' + AC + A'B + BC = AC + A'B + BC`. The term `BC` is the **consensus** of `AC` and `A'B` (the rest of the two terms joined, with `A` and `A'` removed), so it is redundant: **`AC + A'B`**. (Equivalently, the dual consensus theorem says the factor `(B + C)` is redundant.) (B) is the same expression with `A` and `A'` swapped; it differs on `A = B = 1, C = 0`. (C) loses the term `A'B`. (D) keeps the redundant consensus term and loses `AC`; it differs on `A = 1, B = 0, C = 1`.

*Review:* §2, §3 (Ex 2).
</details>

<details>
<summary><b>Q4 · Literals in a minimal SOP</b></summary>

**Answer: 4.**

`BC` is the consensus term of `AB` and `A'C`, so `F = AB + A'C + BC = AB + A'C`. This has `2 + 2 =` **4** literals, against 6 in the original. Nothing more can be removed: each remaining term is needed (`AB` covers the rows `110, 111`, `A'C` covers `001, 011`).

*Review:* §2 (consensus), §3.
</details>

<details>
<summary><b>Q5 · De Morgan on a nested expression</b></summary>

**Answer: B.**

Complement the whole bracket first: `(A + BC')' = A'·(BC')' = A'(B' + C) = A'B' + A'C`. (A) breaks the bar but forgets to complement the variables inside (`B + C'` instead of `B' + C`). (C) applies De Morgan to the OR but not to the AND inside (`(BC')' ≠ B'C`). (D) complements the variables but keeps the OR; the outer OR must turn into an AND.

*Review:* §2.
</details>

<details>
<summary><b>Q6 · Which identities are correct</b></summary>

**Answer: A, B, D.**

(A) `A + A'B = (A + A')(A + B) = A + B`. (B) is the dual of (A), and directly `A(A' + B) = AA' + AB = AB`. (C) is **false**: the OR-over-AND law is `A + BC = (A + B)(A + C)`. For `A = 1, B = 0, C = 0` the expression `A + BC` is 1 but `(A + B)C` is 0. (D) is the definition of XNOR as equality: `(A ⊕ B)' = AB + A'B'`.

*Review:* §2, §6.
</details>

<details>
<summary><b>Q7 · The dual of an identity</b></summary>

**Answer: C.**

The dual swaps every AND with OR (and `0` with `1`) and leaves the variables and their complements alone: `A + (A'·B) = A + B` becomes **`A·(A' + B) = A·B`**. (A) swaps only the outer operator and keeps the inner AND. (D) dualizes only the right-hand side. (B) is a **true** identity, but it is the original with `A → A'` and `B → B'`, which is a different transformation, not the dual. A true identity is not necessarily the dual.

*Review:* §2.
</details>

<details>
<summary><b>Q8 · Minterm numbers and the bit order</b></summary>

**Answer: 12.**

`F = (A + B)C'` is 1 when `C = 0` and `(A, B) ≠ (0, 0)`: the rows `ABC = 010, 100, 110`, i.e. `m₂, m₄, m₆`. The sum is `2 + 4 + 6 =` **12**. The traps: counting the minterms gives 3, and reading `C` as the most significant bit renumbers the rows as 2, 1, 3, so the sum is 6.

*Review:* §4.
</details>

<details>
<summary><b>Q9 · Reading a product of maxterms</b></summary>

**Answer: B.**

A product of maxterms is 0 **exactly on the listed rows**: `M₀, M₂, M₄, M₆` are the rows `000, 010, 100, 110`, and all of them have `C = 0`. The unlisted rows (1, 3, 5, 7) are the rows with `C = 1`, where `F = 1`. So **`F = C`**. (C) reads the list as the rows where `F = 1`. (A) reverses the bit order: with `A` as the least significant bit, the rows 0, 2, 4, 6 are the rows with `A = 0`, so `F = A`. (D) makes both mistakes.

*Review:* §4.
</details>

<details>
<summary><b>Q10 · Converting Σ m into Π M</b></summary>

**Answer: C.**

`F = 0` on every row that is not a minterm, i.e. on the rows `{1, 3, 5, 6, 7}`, and the product of maxterms lists exactly those rows: **`Π M(1, 3, 5, 6, 7)`**. (A) copies the minterm list, which gives the complement of `F`. (B) lists only the odd rows and forgets 6 and 7. (D) uses the mirrored numbers `7 − i`, a mistake from thinking that maxterm numbers count downwards.

*Review:* §4.
</details>

<details>
<summary><b>Q11 · XOR from NAND gates</b></summary>

**Answer: 4.**

Let `x = NAND(A, B)`. Then `XOR = NAND( NAND(A, x), NAND(B, x) )`. The first gate `x` is shared, so the count is `1 + 2 + 1 =` **4** gates. Check: `NAND(A, x) = (A(A' + B'))' = (AB')'` and `NAND(B, x) = (A'B)'`, so the output is `((AB')'(A'B)')' = AB' + A'B`. No circuit with 3 gates exists (an exhaustive search over all of them finds none). The "obvious" NAND-NAND realization of `AB' + A'B` needs 5 gates, because two more are needed to make `A'` and `B'`.

*Review:* §5.
</details>

<details>
<summary><b>Q12 · Reading a NOR-NOR circuit</b></summary>

**Answer: A.**

`G1 = (A + B)'`, `G2 = (C + D)'`, so `Y = (G1 + G2)' = G1'·G2' =` **`(A + B)(C + D)`**. A NOR-NOR circuit is the OR-AND (product-of-sums) form, just as NAND-NAND is the AND-OR form. (B) is what the NAND-NAND circuit would give. (C) and (D) are a single 4-input OR and a single 4-input NOR.

*Review:* §5.
</details>

<details>
<summary><b>Q13 · Functional completeness</b></summary>

**Answer: A, D.**

(A) NOR is universal: `NOT = NOR(A, A)`, `OR = NOT(NOR(A, B))`, and `AND = NOR(A', B')`. (D) `AND` and `NOT` are enough (De Morgan gives the OR). (B) `{AND, OR}` builds only **monotone** functions: starting from `A` and `B` it reaches just `A`, `B`, `AB` and `A + B`, never a NOT. (C) `{XOR, AND}` builds only polynomials with no constant term, so every output is 0 when `A = B = 0`; `A'` and NAND (which are 1 there) are out of reach. With the constant 1 available (`A' = A ⊕ 1`) the set would be complete, which is why the question says no constants.

*Review:* §5.
</details>

<details>
<summary><b>Q14 · NAND gates for a two-level circuit</b></summary>

**Answer: 3.**

`AB + CD = NAND( NAND(A, B), NAND(C, D) )`, since `((AB)'(CD)')' = AB + CD` (De Morgan): **3** gates. Two gates are not enough: a circuit of two 2-input gates can depend on at most three inputs, and `F` depends on four.

*Review:* §5.
</details>

<details>
<summary><b>Q15 · A "strange" gate and the constants</b></summary>

**Answer: 2.**

`E(B, 0) = B' + 0 = B'`, then `E(A, B') = A' + B' = (AB)'`: **2** gates. One gate cannot do it: with inputs from `{A, B, 0, 1}` a single `E` gives only `A' + B`, `B' + A`, `A'`, `B'`, `A`, `B`, `0` and `1` (using `E(1, y) = y`, `E(x, 0) = x'`, `E(0, y) = E(x, 1) = 1`), and none of these is `A' + B'`. This is the same style of argument as 2022 Q49.

*Review:* §5, §8.
</details>

<details>
<summary><b>Q16 · Counting the ones of a parity function</b></summary>

**Answer: 8.**

A 4-input XOR is 1 exactly when an **odd** number of inputs are 1: one input (`C(4,1) = 4` ways) or three (`C(4,3) = 4` ways), so `4 + 4 =` **8**, which is half of the 16 combinations (`2ⁿ⁻¹` for `n` inputs).

*Review:* §6.
</details>

<details>
<summary><b>Q17 · XOR identities</b></summary>

**Answer: A, C.**

(A) `A ⊕ AB = A(AB)' + A'(AB) = A(A' + B') = AB'`. (B) is false: `A ⊕ (A + B) = A'B`, and for `A = B = 1` the left side is `1 ⊕ 1 = 0` while `B = 1`. (C) when `AB = 1` both sides equal 1 (`1 ⊕ 1 ⊕ 1 = 1`), and otherwise `A ⊕ B = A + B`. (D) differs on `A = B = 1`.

*Review:* §6.
</details>

<details>
<summary><b>Q18 · "Exactly two of three" versus "at least two"</b></summary>

**Answer: A.**

Exactly two inputs equal to 1: the rows `011, 101, 110` = **`Σ m(3, 5, 6)`**. (B) adds the row `111`: that is "at least two", the majority function. (C) is "exactly one" (`001, 010, 100`). (D) is the odd-parity function `A ⊕ B ⊕ C` (one or three ones).

*Review:* §4, §6, §7.
</details>

<details>
<summary><b>Q19 · Self-duality of the majority gate</b></summary>

**Answer: A.**

Complementing all inputs turns "two or more inputs are 1" into "two or more inputs are 0", which is exactly the complement of `F`: the majority function is **self-dual**, `F(X', Y', Z') = F(X, Y, Z)'` (this is why 2025 Q23 can state the 0-condition as a mirror of the 1-condition). (B) is false for the same reason. For (C) and (D) the roles are swapped: `F(X, Y, 1) = XY + Y + X = X + Y` (an OR) and `F(X, Y, 0) = XY` (an AND).

*Review:* §7.
</details>

<details>
<summary><b>Q20 · Counting self-dual functions</b></summary>

**Answer: 4.**

Self-duality links the truth-table rows in pairs: `f(1,1) = f(0,0)'` and `f(1,0) = f(0,1)'`. So `f(0,0)` and `f(0,1)` can be chosen freely and the other two entries follow: `2² =` **4** self-dual functions, namely `A`, `B`, `A'` and `B'`. Functions such as AND, OR, NAND, NOR, XOR and XNOR are not self-dual (for XOR, `f(0,0) = f(1,1) = 0` breaks the first pairing).

*Review:* §7.
</details>
