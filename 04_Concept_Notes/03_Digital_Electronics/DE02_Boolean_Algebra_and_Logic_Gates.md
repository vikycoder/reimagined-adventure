# Digital Day 2 — Boolean Algebra and Logic Gates

**Covers:** logic values and the basic operations · the gates NOT, AND, OR, NAND, NOR, XOR, XNOR · the 16 two-input functions · the laws of Boolean algebra, duality, De Morgan's laws, absorption and consensus · algebraic simplification · minterms, maxterms and the canonical SOP and POS forms · universal gates and functional completeness · NAND-NAND and NOR-NOR two-level forms · bubble pushing · XOR, XNOR and parity · the majority function
**Matches:** D2 of `03_Study_Plans/Digital_Electronics_13_Day_Plan.md` (Gate-O-Pedia pp. 5.1 – 5.16)
**Time:** about 5 hours in total
**Companion:** `DE02_Conceptual_Questions.md`, 20 GATE-style conceptual questions with solutions
**Needs from earlier days:** D1 (binary numbers). Nothing else.

> **Why this day matters.** Only **three** past questions (**4 marks**) sit squarely on this material: 2022 Q27 (which expressions equal `x + yz`), 2022 Q49 (what can be built from a single odd gate: functional completeness) and 2025 Q23 (the three-input majority gate). But Boolean algebra is the language of everything that follows: K-map minimization (D3), CMOS gates (D4), adders (D5), multiplexers and decoders (D6), flip-flop input equations (D7) and state-machine design (D10). A wrong simplification here costs marks in five later days.

Every identity in this note is checked on **every** assignment of the variables by `tools/verify_de02.py`. The minimum gate counts come from an exhaustive search over circuits, functional completeness from computing the closure of the available functions, and all three past-year answers match the official keys in `02_Previous_Year_Papers/`.

## How to use this note

| Step | What | Time |
|---|---|---|
| 1 | Read §1–§2 (gates, laws, duality). **Prove two of the laws by truth table** | 55 min |
| 2 | Read §3–§4 (simplification, canonical forms). Do Ex 1–Ex 3 with the solution covered | 55 min |
| 3 | Read §5 (universal gates). **Build XOR from NANDs on paper** before looking at the figure | 50 min |
| 4 | Read §6–§7 (XOR and parity, the majority function) | 30 min |
| 5 | Do §8: the three past-year questions. Try each one from the paper first | 30 min |
| 6 | Do §9 practice problems, then read §10 (mistakes) | 40 min |
| 7 | Take the **20 conceptual questions** (timed, then review the ones you missed) | 40 min |
| 8 | Copy §11 onto your Digital formula sheet | 10 min |

---

## 1. Logic values and the basic gates

A digital signal takes one of two values, written `0` and `1`. Three operations build all the rest:

| Operation | Written | Output is 1 when |
|---|---|---|
| **NOT** (inverter) | `A'` (also `Ā`, `¬A`) | `A = 0` |
| **AND** | `A·B` or `AB` | **both** inputs are 1 |
| **OR** | `A + B` | **at least one** input is 1 |

Four derived gates complete the standard set:

| Gate | Expression | Output is 1 when |
|---|---|---|
| **NAND** | `(AB)'` | not both inputs are 1 |
| **NOR** | `(A + B)'` | **both** inputs are 0 |
| **XOR** | `A ⊕ B = AB' + A'B` | the inputs **differ** |
| **XNOR** | `(A ⊕ B)' = AB + A'B'` | the inputs are **equal** |

![the standard gates](figures/de02_gates.png)

![truth table of the two-input gates](figures/de02_truth_table.png)

**All 16 two-input functions.** A function of `n` variables is fixed by its truth table of `2ⁿ` rows, each of which can be 0 or 1, so there are **`2^(2ⁿ)`** functions: 16 for `n = 2`, 256 for `n = 3`, 65,536 for `n = 4`. For two inputs, listed by their outputs on the rows `AB = 00, 01, 10, 11`:

| Outputs | Function | Outputs | Function |
|---|---|---|---|
| `0000` | constant `0` | `1000` | NOR: `(A + B)'` |
| `0001` | AND: `AB` | `1001` | XNOR |
| `0010` | `AB'` | `1010` | `B'` |
| `0011` | `A` | `1011` | `A + B'` |
| `0100` | `A'B` | `1100` | `A'` |
| `0101` | `B` | `1101` | `A' + B` |
| `0110` | XOR | `1110` | NAND: `(AB)'` |
| `0111` | OR: `A + B` | `1111` | constant `1` |

Eight of the 16 are **symmetric** (`f(A, B) = f(B, A)`): `0`, `1`, AND, OR, NAND, NOR, XOR, XNOR. AND, OR and XOR are also associative, so a many-input version is unambiguous. **NAND and NOR are commutative but not associative**: `NAND(NAND(A, B), C) ≠ NAND(A, NAND(B, C))`, so a three-input NAND means `(ABC)'`.

---

## 2. Laws of Boolean algebra and duality

Every law below has a **dual**, obtained by swapping AND with OR and `0` with `1`. If an identity is true, its dual is true.

| Law | AND form | OR form (the dual) |
|---|---|---|
| Identity | `A·1 = A` | `A + 0 = A` |
| Null (annihilator) | `A·0 = 0` | `A + 1 = 1` |
| Idempotent | `A·A = A` | `A + A = A` |
| Complement | `A·A' = 0` | `A + A' = 1` |
| Involution | `(A')' = A` | (self-dual) |
| Commutative | `AB = BA` | `A + B = B + A` |
| Associative | `(AB)C = A(BC)` | `(A + B) + C = A + (B + C)` |
| Distributive | `A(B + C) = AB + AC` | `A + BC = (A + B)(A + C)` |
| Absorption | `A(A + B) = A` | `A + AB = A` |
| De Morgan | `(AB)' = A' + B'` | `(A + B)' = A'B'` |
| Consensus | `(A + B)(A' + C)(B + C) = (A + B)(A' + C)` | `AB + A'C + BC = AB + A'C` |

Three consequences are used constantly:

```
A + A'B = A + B            its dual:   A(A' + B) = AB
A' + AB = A' + B
AB + A'C + BC = AB + A'C   (the consensus term BC is redundant)
```

**The OR-over-AND distributive law is the one students forget.** `A + BC = (A + B)(A + C)`, which is **not** `(A + B)C`.

**De Morgan's laws generalise** to any number of variables: `(A₁ + A₂ + … + Aₙ)' = A₁'A₂'…Aₙ'` and `(A₁A₂…Aₙ)' = A₁' + A₂' + … + Aₙ'` (I checked `n = 3, 4, 5`). The working rule is *break the line, change the sign*: to complement an expression, complement every variable **and** swap AND with OR (and `0` with `1`). `(A + BC')' = A'(B' + C) = A'B' + A'C`.

**Dual versus complement.** The dual swaps AND/OR and `0`/`1` but leaves the variables alone; the complement of a function is its dual **with every variable complemented**. They are different unless the function is self-dual (§7).

**The consensus theorem.** For two terms that contain a variable and its complement (`AB` and `A'C`), the **consensus term** `BC` (the rest of both terms joined) is redundant: `AB + A'C + BC = AB + A'C`. The proof: `BC = BC(A + A') = ABC + A'BC`, and `ABC` is absorbed by `AB` while `A'BC` is absorbed by `A'C`. Consensus terms are removed to simplify a circuit, but **added** deliberately to remove glitches (D3).

---

## 3. Algebraic simplification

The tools, in the order to try them: absorption (`A + AB = A`), `A + A'B = A + B`, consensus, the distributive laws, and (for POS forms) the dual distributive law. For four or fewer variables a K-map (D3) is faster and safer. To **prove** that two expressions are equal, compare truth tables, or reduce both to the same simplest form.

**Ex 1.** `F = AB + A'C + BCD`. The terms `AB` and `A'C` have the consensus term `BC`, and `BCD` is covered by `BC`, so it is redundant: **`F = AB + A'C`**.

**Ex 2.** `F = (A + B)(A' + C)(B + C)`. By the dual consensus law, `(B + C)` is redundant, so `F = (A + B)(A' + C) = AC + A'B + BC = AC + A'B` (the consensus term `BC` goes again). **`F = AC + A'B`**.

**Ex 3 (2022 Q27).** Which of `x + z + xy`, `(x + y)(x + z)`, `x + xy + yz`, `x + xz + xy` equal `x + yz`?

- `(x + y)(x + z) = x + yz` (the OR-over-AND law): **equal**.
- `x + xy + yz = x + yz` (absorption of `xy`): **equal**.
- `x + z + xy = x + z`, which differs from `x + yz` on the row `x = 0, y = 0, z = 1`: **not equal**.
- `x + xz + xy = x(1 + z + y) = x`, which differs on the row `x = 0, y = 1, z = 1`: **not equal**.

**Ex 4.** `(A + B + C)(A + B + C')(A + B') = ?` The first two factors give `A + B` (`(A + B) + CC'`), and then `(A + B)(A + B') = A + BB' = A`. **The result is `A`.**

---

## 4. Canonical forms: minterms and maxterms

A **minterm** is a product that contains **every** variable exactly once, complemented or not; it is 1 on exactly one row of the truth table. A **maxterm** is the analogous sum; it is 0 on exactly one row. They are numbered by the row they belong to, with the **first variable as the most significant bit**: for three variables `A, B, C`, `m₆ = ABC'` (row `110`) and `M₆ = A' + B' + C`.

```
m_i and M_i are complements:      M_i = (m_i)'              (5th row: m5 = AB'C,  M5 = A' + B + C)
canonical SOP:  F = Σ m(rows where F = 1)
canonical POS:  F = Π M(rows where F = 0)
the two lists together contain every row number exactly once
```

| Number of | for `n` variables |
|---|---|
| minterms (and maxterms) | `2ⁿ` |
| functions | `2^(2ⁿ)` |
| minterms in a function | between 0 and `2ⁿ` |

**To expand an expression into minterms**, multiply each missing variable in by `(x + x')`. **Ex 5.** `F = A'B + AC`: `A'B = A'BC' + A'BC` (rows 2 and 3) and `AC = AB'C + ABC` (rows 5 and 7), so **`F = Σ m(2, 3, 5, 7) = Π M(0, 1, 4, 6)`**.

**Ex 6.** `F = Σ m(1, 3, 5, 7)` for `A, B, C` (`A` the MSB): every odd row has `C = 1`, and every row with `C = 1` is odd, so `F = C`. And `Σ m(0, 2, 4) = Π M(1, 3, 5, 6, 7)`.

**Counting.** "`F` is 1 for exactly the rows where two of three inputs are 1" has the minterms `m₃, m₅, m₆` (the rows `011, 101, 110`); the majority function (§7) adds `m₇`.

---

## 5. Universal gates and functional completeness

A set of gates is **functionally complete** if every Boolean function can be built from it. `{AND, OR, NOT}` is complete (that is what the canonical forms say), and so are `{AND, NOT}` and `{OR, NOT}` (De Morgan turns one into the other). The remarkable fact is that **NAND alone** and **NOR alone** are complete: they are the **universal gates**. Among the 16 two-input functions, **only NAND and NOR** are universal on their own (I checked all 16).

![NOT, AND, OR and XOR from NAND gates](figures/de02_nand_universal.png)

**NAND-only constructions** (gates counted as circuits, with shared gates counted once; each count is the minimum, found by exhaustive search):

| Function | Construction | NAND gates | NOR gates |
|---|---|---|---|
| NOT | `NAND(A, A)` | 1 | 1 |
| AND | `NAND(A, B)` then NOT | 2 | 3 |
| OR | `NAND(A', B')` (De Morgan) | 3 | 2 |
| NOR | OR, then NOT | 4 | 1 |
| NAND | | 1 | 4 |
| XOR | `NAND( NAND(A, NAND(A,B)), NAND(B, NAND(A,B)) )` | **4** | 5 |
| XNOR | XOR then NOT (or the NOR mirror) | 5 | **4** |

The NOR column is the mirror image (swap AND/OR and `0`/`1` in every construction). A formula that contains `n` NAND *operations* may need fewer *gates*: `AND = NAND(NAND(A,B), NAND(A,B))` is two gates because `NAND(A,B)` is shared.

**How to test completeness.** Can the set make a NOT (or a constant plus an inverting function) **and** an AND or OR? Then it is complete. Quick tests:

| Set | Complete? | Why |
|---|---|---|
| `{NAND}`, `{NOR}`, `{AND, NOT}`, `{OR, NOT}` | yes | NOT and AND (or OR) can be built |
| `{AND, OR}` | **no** | every function it builds is **monotone**; NOT is out of reach (only `A`, `B`, `AB`, `A + B` appear) |
| `{XOR}` | no | only parity functions |
| `{XOR, AND}` | **no**, unless the constant `1` is available | `A'` needs `A ⊕ 1`; with the constants `0` and `1` every function is a XOR of AND terms |

**Two-level forms.** A sum of products is an AND-OR circuit; replacing every gate by a NAND gives the same function (**NAND-NAND**), because `AB + CD = ((AB)'(CD)')'` (De Morgan). Dually **OR-AND = NOR-NOR**.

![AND-OR = NAND-NAND and OR-AND = NOR-NOR](figures/de02_two_level.png)

**Bubble pushing.** Moving an inversion bubble across a gate **swaps AND with OR**: a NAND is an OR with bubbles on its inputs, a NOR is an AND with bubbles on its inputs, and so on. This is De Morgan's law in drawing form, and it is the way to read mixed-gate circuits.

![bubble pushing](figures/de02_demorgan.png)

---

## 6. XOR, XNOR and parity

`A ⊕ B = AB' + A'B = (A + B)(AB)'`, and `(A ⊕ B)' = AB + A'B' = A ⊕ B' = A' ⊕ B`. The identities to know:

```
A ⊕ 0 = A     A ⊕ 1 = A'     A ⊕ A = 0     A ⊕ A' = 1
commutative and associative:     A ⊕ B ⊕ A = B      (equal terms cancel)
A ⊕ AB = AB'        A ⊕ (A + B) = A'B        A ⊕ B ⊕ AB = A + B
```

**XOR is not OR.** They differ exactly when `A = B = 1`; `A ⊕ B ⊕ AB = A + B` is the repair.

**Parity.** An `n`-input XOR is 1 exactly when an **odd** number of its inputs are 1: it is the **odd-parity function**, and it is 1 for `2ⁿ⁻¹` of the `2ⁿ` input combinations (8 of 16 for four inputs, 16 of 32 for five). XNOR (the complement) is the even-parity function for an even number of inputs. For two inputs, XNOR is the **equality** detector. Uses: the controlled inverter `A ⊕ C` (C = 1 inverts), the sum bit of an adder and parity generators (D5), and the binary-to-Gray converter of D1 (`g = b ⊕ (b >> 1)`).

---

## 7. Majority and threshold functions

The **majority** function of three variables is 1 when two or more inputs are 1:

```
F = XY + YZ + ZX = Σ m(3, 5, 6, 7)
```

![the majority gate](figures/de02_pyq_2025q23.png)

- **AND and OR are special cases:** `maj(X, Y, 0) = XY` and `maj(X, Y, 1) = X + Y`.
- It is **self-dual**: `F(X', Y', Z') = F(X, Y, Z)'`. That is what the second sentence of 2025 Q23 says ("`F` is 0 if two or more inputs are 0"). Among the 16 two-input functions only `A`, `B`, `A'` and `B'` are self-dual (4 functions).
- The **carry-out of a full adder** is the majority of its three inputs (D5).
- It is *not* the XOR of the three inputs (that is 1 when an **odd** number of inputs are 1) and not their OR or AND.

A **threshold** (`k`-out-of-`n`) function generalises this: "at least 3 of 4 inputs are 1" has 5 minterms (the four rows with exactly three 1s and the row `1111`) and the minimal SOP `ABC + ABD + ACD + BCD`.

---

## 8. Past-year questions (all solved, all match the official keys)

Papers and keys: `02_Previous_Year_Papers/<year>/`. **Try each question from the paper first.**

| # | Question | Marks | Official answer | Concept it tests |
|---|---|---|---|---|
| 1 | 2022 Q27 (MSQ) | 1 | B, C | Equivalent expressions of `x + yz`: distributive and absorption laws |
| 2 | 2022 Q49 (MSQ) | 2 | A, C | What can be built from the single gate `Y = A + B'` and the constants 0 and 1 |
| 3 | 2025 Q23 (MCQ) | 1 | A | The expression of a three-input majority gate |

### 2022 Q27: expressions equal to `x + yz`
![2022 q27](figures/de02_pyq_2022q27.png)

Select the Boolean functions equivalent to `x + yz`: (A) `x + z + xy`; (B) `(x + y)(x + z)`; (C) `x + xy + yz`; (D) `x + xz + xy`.

This is Ex 3. (B) is the OR-over-AND distributive law, (C) is `x + yz` after absorbing `xy` into `x`; (A) reduces to `x + z` and (D) to `x`, and the table shows the rows where they differ (red cells). **Options (B) and (C).**

### 2022 Q49: a gate built from a gate
![2022 q49](figures/de02_pyq_2022q49.png)

A Boolean gate D has the output `Y = A + B'` (OR with the second input inverted). The inputs `0` and `1` are also available. Using only instances of D and the constants, which statements are correct? (A) NAND logic can be implemented; (B) OR logic cannot be implemented; (C) NOR logic can be implemented; (D) AND logic cannot be implemented.

- **NOT:** `D(0, B) = 0 + B' = B'`.
- **OR:** `D(A, D(0, B)) = A + (B')' = A + B`. So **(B) is false**.
- **NOR:** the complement of OR, `D(0, A + B) = (A + B)'`. So **(C) is true**.
- **NAND:** `D(D(0, A), B) = A' + B' = (AB)'`. So **(A) is true**.
- **AND:** `D(0, NAND) = AB`. So **(D) is false**.

With NOT and OR available, the gate is functionally complete (I confirmed that all 16 two-input functions are reachable). **The constant `0` is essential:** on the input `A = B = 1` the gate returns its first input (`x + y' = x + 0`), so without a 0 every circuit outputs 1 there, a NOT is impossible and only 6 of the 16 functions can be built. The constant `1` is not needed, because `D(A, A) = A + A' = 1` supplies it. **Options (A) and (C).**

### 2025 Q23: the majority gate
A 3-input majority gate has inputs `X, Y, Z`. The output `F` is 1 if two or more inputs are 1, and 0 if two or more inputs are 0. Which is a Boolean expression of `F`? (A) `XY + YZ + ZX`; (B) `X ⊕ Y ⊕ Z`; (C) `X + Y + Z`; (D) `XYZ`.

The function is 1 for the rows `011, 101, 110, 111`: `F = Σ m(3, 5, 6, 7) = XY + YZ + ZX`: **option (A)**. (B) is the odd-parity function (it is 0 for `110`); (C) is 1 for `100`, where two inputs are 0; (D) is 0 for `110`.

---

## 9. Practice (answers at the end of this section)

**P1 · Simplify.** (a) `F = AB + A'C + BCD`. (b) `G = (A + B + C)(A + B + C')(A + B')`.

**P2 · Canonical forms.** Write `F = A'B + AC` as a sum of minterms and as a product of maxterms.

**P3 · NAND-only.** Realize `F = AB + C'D` with 2-input NAND gates only, assuming only the uncomplemented inputs `A, B, C, D` are available. How many gates are needed?

**P4 · Threshold.** A four-input function is 1 when **at least three** inputs are 1. How many minterms does it have, and what is its minimal SOP?

**P5 · Parity.** For how many of the 32 input combinations is `A ⊕ B ⊕ C ⊕ D ⊕ E = 1`? Simplify `A ⊕ B ⊕ AB`.

**P6 · NOR-only.** How many 2-input NOR gates are needed for a XOR? For an XNOR?

<details>
<summary><b>Answers</b></summary>

- **P1:** (a) `BC` is the consensus of `AB` and `A'C`, and `BCD` is covered by it: **`F = AB + A'C`**. (b) The first two factors give `A + B`, then `(A + B)(A + B') = A`: **`G = A`**.
- **P2:** **`F = Σ m(2, 3, 5, 7) = Π M(0, 1, 4, 6)`**.
- **P3:** `F = NAND( NAND(A, B), NAND(NAND(C, C), D) )`: **4 gates** (the extra gate makes `C'` from `C`; with `C'` supplied it would be 3).
- **P4:** the rows with exactly three 1s (`0111, 1011, 1101, 1110`) plus `1111`: **5 minterms**; the minimal SOP is **`ABC + ABD + ACD + BCD`**.
- **P5:** a 5-input XOR is the odd-parity function: it is 1 for **16** of the 32 combinations. `A ⊕ B ⊕ AB = A + B`.
- **P6:** an XOR needs **5** NOR gates and an XNOR needs **4** (the exact mirror of the NAND counts 4 and 5).
</details>

---

## 10. The mistakes that cost marks (checklist)

1. **Confusing the dual with the complement.** The complement also complements every variable.
2. **Applying De Morgan to part of an expression.** `(A + BC')' = A'(B' + C)`, not `A'B' + C`. Complement the *whole* bracket, then work inward.
3. **Treating NAND and NOR as associative.** A three-input NAND is `(ABC)'`.
4. **`A + BC = (A + B)C`.** The OR-over-AND law is `A + BC = (A + B)(A + C)`.
5. **A wrong absorption.** `A + AB = A`, but `A + A'B = A + B` (not `A`).
6. **Minterm numbers in the wrong bit order.** The first variable is the most significant bit.
7. **Swapping the SOP and POS lists.** `Σ m` lists the rows where `F = 1`; `Π M` lists the rows where `F = 0`.
8. **XOR versus OR.** They differ on `11`. An `n`-input XOR is the parity function (1 for an *odd* number of ones), not "exactly one".
9. **Counting functions as `2ⁿ`.** There are `2^(2ⁿ)` functions of `n` variables (256 for three).
10. **Thinking `{AND, OR}` is complete.** It cannot make a NOT.
11. **Forgetting the constants.** The gate in 2022 Q49 is complete only because the constant `0` is available (`D(0, B) = B'` is the only route to a NOT). The constant `1` is free (`D(A, A) = 1`), but a 0 can never be made from `A`, `B` and `D` alone.
12. **Majority versus OR/XOR.** Check the specification row by row: "two or more are 1".
13. **Bubble errors.** Moving a bubble across a gate swaps AND and OR.

---

## 11. One-page formula sheet (copy this)

```
GATES        NAND (AB)'; NOR (A+B)'; XOR A⊕B = AB' + A'B = (A+B)(AB)'; XNOR (A⊕B)' = AB + A'B' (equality).   n variables: 2^(2^n) functions; 2-input: 16.
             AND, OR, XOR: commutative + associative.   NAND, NOR: commutative, NOT associative.
LAWS         A+0 = A, A·1 = A;  A+1 = 1, A·0 = 0;  A+A = A, AA = A;  A+A' = 1, AA' = 0;  (A')' = A;  A+AB = A, A(A+B) = A;
             A + BC = (A+B)(A+C);  A + A'B = A + B;  A(A'+B) = AB;  consensus: AB + A'C + BC = AB + A'C, (A+B)(A'+C)(B+C) = (A+B)(A'+C).
DUALITY      swap AND/OR and 0/1.  Complement = dual with every variable complemented.   De Morgan: (A1+...+An)' = A1'...An',  (A1...An)' = A1'+...+An'.
CANONICAL    minterm m_i: product with every variable once (first variable = MSB; m6 = ABC' for 3 variables); maxterm M_i = (m_i)' = sum with every variable once.
             F = Σm(rows where F = 1) = ΠM(rows where F = 0);  2^n minterms.   To expand: multiply a missing variable in by (x + x').
UNIVERSAL    NAND: NOT = NAND(A,A);  AND = 2 gates;  OR = NAND(A',B') = 3;  NOR = 4;  XOR = 4;  XNOR = 5.   NOR mirror: NOT 1, OR 2, AND 3, NAND 4, XNOR 4, XOR 5.
             Complete: {NAND}, {NOR}, {AND,NOT}, {OR,NOT}.  NOT complete: {AND,OR} (monotone), {XOR}, {XOR,AND} without the constant 1.   AND-OR = NAND-NAND;  OR-AND = NOR-NOR.
XOR          A⊕0 = A, A⊕1 = A', A⊕A = 0, A⊕A' = 1, A⊕B⊕A = B;  A⊕AB = AB';  A⊕B⊕AB = A+B;  n-input XOR = odd parity: 1 for 2^(n−1) of the 2^n rows.
MAJORITY     F = XY + YZ + ZX = Σm(3,5,6,7); self-dual; maj(X,Y,0) = XY; maj(X,Y,1) = X+Y; the full-adder carry-out.   Self-dual 2-input functions: A, B, A', B'.
```

---

## 12. Self-test before you move to D3

You are ready if you can, **without looking**:

- [ ] write the truth table of NAND, NOR, XOR and XNOR, and say how many Boolean functions there are of `n` variables
- [ ] state the laws of Boolean algebra with their duals, and apply De Morgan to a nested expression
- [ ] use absorption, `A + A'B = A + B` and the consensus theorem to simplify an expression
- [ ] write a function as `Σ m(...)` and as `Π M(...)`, and convert between the two
- [ ] build NOT, AND, OR and XOR from NAND gates (and from NOR gates) and give the gate counts
- [ ] decide whether a given set of gates is functionally complete, and show how a strange gate (like 2022 Q49) builds NOT, OR, NAND and NOR
- [ ] explain why `AND-OR = NAND-NAND`, and use bubble pushing on a circuit
- [ ] state the XOR identities, and the parity and majority properties
- [ ] score at least 17/20 on `DE02_Conceptual_Questions.md`

**D3 preview:** Karnaugh maps. Algebraic simplification works, but it relies on spotting the right law. A K-map arranges the truth table in **Gray-code order** (D1), so that cells next to each other differ in one variable and the laws `AB + AB' = A` appear as simple groups of cells. You will minimize functions with up to five variables, with don't-cares, and find prime and essential prime implicants (2024 Q19 and 2026 Q56).

---

## 13. Sources and further reading

**Pages read for this note.** Research passes read the six Wikipedia pages below. Several came back only in part, so I mark what was read and what was not; every statement that matters was also checked on all input assignments in this repository.

- [Wikipedia: Boolean algebra](https://en.wikipedia.org/wiki/Boolean_algebra). **Read in part:** about 25 % of the page (about 39,900 of 159,700 characters) verbatim, and the rest only as a summary or not at all. From the verbatim part: the three basic operations and their truth tables, the alternative notations, De Morgan's identities, the laws (commutativity, associativity, both distributive laws, identities, annihilators, idempotence, both absorption laws, complementation, double negation), the definitions of XOR, XNOR and implication, and the remark that in circuit engineering "switching algebra" and "Boolean algebra" are used interchangeably. **Not found on the part I received:** the duality principle, the canonical forms, the count `2^(2ⁿ)`, functional completeness and the NAND and NOR definitions; I derived and checked these.
- [Wikipedia: De Morgan's laws](https://en.wikipedia.org/wiki/De_Morgan%27s_laws). **Read in part:** about 58 % verbatim: both laws in logic, Boolean, set and engineering notation, the generalisation to `n` terms and the mnemonic "break the line, change the sign". No explicit inverter-level (bubble) statement was in the part I received.
- [Wikipedia: Consensus theorem](https://en.wikipedia.org/wiki/Consensus_theorem). **Read in full** (about 16,500 characters): the identity `xy ∨ x̄z ∨ yz = xy ∨ x̄z`, its conjunctive dual, the proof, the definition of the consensus term and the statement that adding a consensus term to a circuit can eliminate race hazards.
- [Wikipedia: Logic gate](https://en.wikipedia.org/wiki/Logic_gate). **Read in part:** about 42 % verbatim: the seven basic gates with their truth tables (the buffer in the symbols table), XOR as "true only when the inputs differ", the symbol standards (ANSI/IEEE 91, IEC 60617-12) and that most gates are now built from MOSFETs. The universal-gate statement, propagation delay and fan-in were not in the part I received.
- [Wikipedia: NAND logic](https://en.wikipedia.org/wiki/NAND_logic). **Read in full** (about 26,800 characters): the NAND-only constructions of NOT, AND, OR, NOR, XOR (four gates) and XNOR (five gates), and the statement that NAND is functionally complete. The page counts NAND *operations* in a formula; the gate counts in §5 (circuits with shared gates) are my exhaustive-search results.
- [Wikipedia: Canonical normal form](https://en.wikipedia.org/wiki/Canonical_normal_form). **Read in part:** about 75 % verbatim: the definitions of minterm and maxterm, the canonical SOP and POS forms with a full-adder example, the numbering (`abc'` is `m₆` with `a` the most significant bit), the counts `2ⁿ`, and the fact that a maxterm is the complement of the minterm with the same index.

**Not on those pages, so derived and verified in this repository** (`tools/verify_de02.py`): every law and its dual on all assignments; the 16-function table and the counts of symmetric and self-dual functions; the minimum NAND and NOR gate counts for NOT, AND, OR, NOR, NAND, XOR and XNOR (breadth-first search); functional completeness of each listed set (closure computation); the reachability argument for the gate of 2022 Q49 and the two-gate NAND of gate `A' + B`; the XOR identities and the parity count; the majority function's properties; and every worked example, practice answer and past-year solution (with the three official answers).

**Recommended practice:** the Gate-O-Pedia notes (`01_Notes/`), pp. 5.1–5.16, for extra problems. M. Morris Mano's *Digital Design* and the NPTEL digital-circuits courses are the usual companions, but I did not extract their text for this note.
