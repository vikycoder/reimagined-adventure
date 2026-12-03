# Digital Day 1 — 20 Conceptual Questions (Number Systems and Codes)

**Companion to:** `DE01_Number_Systems_and_Codes.md` (read §1–§6 first)
**Time:** 40 minutes, pencil and paper. No calculator is needed.
**Format:** GATE style. Each question tests **one idea**, and the wrong options are the mistakes students actually make.

| Type | How it works | Self-score |
|---|---|---|
| **MCQ** | exactly one correct option | 1 mark if right |
| **MSQ** | one or more correct options; **no partial credit** | 1 mark only if your set is exactly right |
| **NAT** | type a number, no options | 1 mark if right |

Every number in the solutions is re-checked by `tools/verify_de01.py` (conversions, complements and codes by direct computation, the signed-number rules exhaustively over all 4-bit and 8-bit patterns, IEEE-754 against the machine's float32), and each answer was also derived by hand.

## What is in the set

| # | Type | Concept | Level | Review in the D1 note |
|---|---|---|---|---|
| 1 | NAT | Converting a binary fraction | Easy | §1 |
| 2 | MCQ | Binary to octal with a fraction | Easy | §1 |
| 3 | NAT | Finding an unknown base | Easy | §1 |
| 4 | MCQ | Hexadecimal addition | Easy | §1 |
| 5 | NAT | Bits needed for `N` items | Easy | §1 |
| 6 | MCQ | 2's complement of a negative number | Easy | §2.2 |
| 7 | NAT | Distinct values of sign-magnitude | Medium | §2.1 |
| 8 | MSQ | Properties of 2's complement | Medium | §2, §4 |
| 9 | MCQ | Sign extension | Medium | §2.2 |
| 10 | NAT | Bits for a symmetric range | Medium | §2.2 |
| 11 | MCQ | Overflow of an 8-bit addition | Medium | §4 |
| 12 | NAT | The 10's complement | Easy | §3 |
| 13 | MCQ | 1's complement addition and the end-around carry | Medium | §3 |
| 14 | MCQ | BCD addition | Medium | §5.1 |
| 15 | MCQ | Self-complementing codes | Medium | §5.1 |
| 16 | NAT | Binary to Gray code | Easy | §5.2 |
| 17 | MSQ | Properties of the Gray code | Medium | §5.2 |
| 18 | NAT | Decoding an IEEE-754 word | Medium | §6 |
| 19 | MCQ | Encoding a number in IEEE-754 | Medium | §6 |
| 20 | NAT | Spacing of floating-point numbers | Hard | §6 |

---

## Part A: Bases and counting

### Q1 · NAT
`(0.6875)₁₀ = (0.b₁b₂b₃b₄)₂`. The value of the 4-bit integer `(b₁b₂b₃b₄)₂`, written in decimal, is ______.

### Q2 · MCQ
The binary number `(101101.11)₂` written in octal is:

- (A) `2D.C`
- (B) `55.3`
- (C) `55.6`
- (D) `45.75`

### Q3 · NAT
`(132)ₓ = (42)₁₀`. The base `x` is ______.

### Q4 · MCQ
`(A7)₁₆ + (5E)₁₆` equals:

- (A) `(105)₁₆`
- (B) `(F5)₁₆`
- (C) `(115)₁₆`
- (D) `(261)₁₆`

### Q5 · NAT
The minimum number of bits needed to give a distinct binary code to each of 5000 items is ______.

---

## Part B: Signed representations

### Q6 · MCQ
The 8-bit 2's complement representation of `−37` is:

- (A) `10100101`
- (B) `11011011`
- (C) `11011010`
- (D) `00100101`

### Q7 · NAT
An 8-bit sign-magnitude number system can represent ______ distinct numerical values.

### Q8 · MSQ
Select **all** true statements about an `n`-bit 2's complement number system.

- (A) The representable range is `−2ⁿ⁻¹ … 2ⁿ⁻¹ − 1`.
- (B) Zero has two representations.
- (C) The same binary adder circuit adds unsigned numbers and 2's complement numbers; only the interpretation of the result flags differs.
- (D) Signed overflow occurs exactly when there is a carry out of the most significant bit.

### Q9 · MCQ
The 5-bit 2's complement number `10110` is sign-extended to 8 bits. The result, in hexadecimal, is:

- (A) `16`
- (B) `76`
- (C) `E6`
- (D) `F6`

### Q10 · NAT
The minimum number of bits needed to represent every integer from `−300` to `+300` in 2's complement is ______.

---

## Part C: Complement arithmetic and overflow

### Q11 · MCQ
The 8-bit 2's complement numbers `01101001` and `01011100` are added. The 8-bit sum and the signed overflow flag `V` are:

- (A) `11000101`, `V = 1`
- (B) `11000101`, `V = 0`
- (C) `00111011`, `V = 1`
- (D) `00111011`, `V = 0`

### Q12 · NAT
The 10's complement of the 4-digit decimal number `0450` is ______.

### Q13 · MCQ
In 4-bit 1's complement arithmetic, `+7` (`0111`) is added to `−3` (`1100`). After the end-around carry, the result is:

- (A) `0011`
- (B) `1011`
- (C) `0110`
- (D) `0100`

---

## Part D: Codes

### Q14 · MCQ
The BCD digits `0111` (7) and `0101` (5) are added in a BCD adder. The correct BCD result is:

- (A) `1100`
- (B) `0001 0010`
- (C) `0001 0100`
- (D) `0001 0001`

### Q15 · MCQ
Which of the following codes is **self-complementing** (the 9's complement of a decimal digit is obtained by inverting its four bits)?

- (A) 8421 BCD
- (B) Gray code
- (C) excess-3
- (D) ASCII

### Q16 · NAT
The 4-bit Gray code of the decimal number 11, read as an ordinary binary number, has the decimal value ______.

### Q17 · MSQ
Select **all** true statements about the 4-bit reflected Gray code.

- (A) Successive code words differ in exactly one bit.
- (B) The most significant bit of the Gray code word equals the most significant bit of the binary number.
- (C) It is a weighted code.
- (D) The code word of decimal 15 differs from the code word of decimal 0 in exactly one bit.

---

## Part E: IEEE-754 floating point

### Q18 · NAT
The IEEE-754 single-precision word `0x40A00000` represents the decimal number ______.

### Q19 · MCQ
The IEEE-754 single-precision representation of `−6.625` is:

- (A) `0x40D40000`
- (B) `0xC0D40000`
- (C) `0xC1540000`
- (D) `0xC0A80000`

### Q20 · NAT
In IEEE-754 single precision, the gap between `1.0` and the next larger representable number is `2⁻ᵏ`. The value of `k` is ______.

---

## Score yourself

<details>
<summary><b>Answer key (open after you finish all 20)</b></summary>

| Q | Answer | Q | Answer |
|---|---|---|---|
| 1 | 11 (range 11 to 11) | 11 | A |
| 2 | C | 12 | 9550 (range 9550 to 9550) |
| 3 | 5 (range 5 to 5) | 13 | D |
| 4 | A | 14 | B |
| 5 | 13 (range 13 to 13) | 15 | C |
| 6 | B | 16 | 14 (range 14 to 14) |
| 7 | 255 (range 255 to 255) | 17 | A, B, D |
| 8 | A, C | 18 | 5 (range 5 to 5) |
| 9 | D | 19 | B |
| 10 | 10 (range 10 to 10) | 20 | 23 (range 23 to 23) |

**How to read your score**

| Score | What to do |
|---|---|
| 17–20 | You are ready for D2 (Boolean algebra and logic gates). |
| 13–16 | Re-read the "Review" section for each question you missed, then redo only those questions tomorrow. |
| 12 or less | Re-read §1–§5 of the D1 note, redo the worked examples with the solution covered, then retake this set after 24 hours. |

Keep a note of **why** each miss happened: a conversion slip (division versus multiplication, grouping), a signed-number rule (the `+ 1`, the extra negative number, sign extension), a flag confusion (carry versus overflow), or a code property. Those are four different fixes.

</details>

## Solutions

<details>
<summary><b>Q1 · Converting a binary fraction</b></summary>

**Answer: 11.**

Use repeated multiplication by 2 and read the integer parts first to last: `0.6875 × 2 = 1.375 → 1`, `0.375 × 2 = 0.75 → 0`, `0.75 × 2 = 1.5 → 1`, `0.5 × 2 = 1.0 → 1`. So `0.6875 = 0.1011₂` and `(1011)₂ =` **11**. (Check: `0.6875 = 11/16`.)

*Review:* §1.
</details>

<details>
<summary><b>Q2 · Binary to octal with a fraction</b></summary>

**Answer: C.**

Group the bits in threes **outward from the radix point**: `101 101 . 110`, which is `5 5 . 6`, so **`55.6`**. (A) is the hexadecimal value (`0010 1101 . 1100`); (B) pads the fraction on the wrong side (`011 → 3`); (D) is the decimal value.

*Review:* §1.
</details>

<details>
<summary><b>Q3 · Finding an unknown base</b></summary>

**Answer: 5.**

`(132)ₓ = x² + 3x + 2 = 42`, so `x² + 3x − 40 = 0`, which factors as `(x + 8)(x − 5) = 0`. A base must be positive, so **`x = 5`** (check: `25 + 15 + 2 = 42`; the digits 1, 3, 2 are valid in base 5).

*Review:* §1.
</details>

<details>
<summary><b>Q4 · Hexadecimal addition</b></summary>

**Answer: A.**

Units: `7 + E = 7 + 14 = 21 = 0x15`: write 5, carry 1. Next: `A + 5 + 1 = 16 = 0x10`: write 0, carry 1. Result **`105`** (decimal check: `167 + 94 = 261 = 0x105`). (B) drops the carry from the units; (C) counts a carry twice; (D) is the decimal sum read as hex.

*Review:* §1.
</details>

<details>
<summary><b>Q5 · Bits needed for N items</b></summary>

**Answer: 13.**

`n` bits give `2ⁿ` codes. `2¹² = 4096 < 5000 ≤ 2¹³ = 8192`, so `⌈log₂ 5000⌉ =` **13** bits (not 12: the logarithm must be rounded **up**).

*Review:* §1.
</details>

<details>
<summary><b>Q6 · 2's complement of a negative number</b></summary>

**Answer: B.**

`37 = 00100101`. Invert: `11011010`. Add 1: `11011011` = **`11011011`**. (A) is the sign-magnitude form (`1 0100101`), (C) is the 1's complement form (the `+ 1` was forgotten) and (D) is `+37`.

*Review:* §2.2.
</details>

<details>
<summary><b>Q7 · Distinct values of sign-magnitude</b></summary>

**Answer: 255.**

There are `2⁸ = 256` bit patterns, but `00000000` (`+0`) and `10000000` (`−0`) are the same number, so only **255** distinct values (`−127 … +127`) exist. (2's complement has all 256: `−128 … +127`.)

*Review:* §2.1.
</details>

<details>
<summary><b>Q8 · Properties of 2's complement</b></summary>

**Answer: A, C.**

(A) is the definition of the range. (B) is false: zero has **one** representation (sign-magnitude and 1's complement have two). (C) is true: addition is bit-for-bit the same; the carry flag is the unsigned flag and `C_in(MSB) ⊕ C_out(MSB)` is the signed overflow flag. (D) is false: the carry out is the *unsigned* overflow flag; signed overflow is the XOR of the carries into and out of the MSB (for example `0111 + 0001` overflows with no carry out, and `1111 + 0001` has a carry out but no overflow).

*Review:* §2, §4.
</details>

<details>
<summary><b>Q9 · Sign extension</b></summary>

**Answer: D.**

`10110` is `−10` in 5-bit 2's complement. Sign extension repeats the sign bit: `111 10110 = 11110110 =` **`F6`** (still −10 in 8 bits). (A) is zero extension (`00010110`, which is +22), and (B) and (C) are other wrong paddings.

*Review:* §2.2.
</details>

<details>
<summary><b>Q10 · Bits for a symmetric range</b></summary>

**Answer: 10.**

`n` bits of 2's complement cover `−2ⁿ⁻¹ … 2ⁿ⁻¹ − 1`. With `n = 9` the range is `−256 … +255`, which is too small; with `n =` **10** it is `−512 … +511`, which holds `−300 … +300`.

*Review:* §2.2.
</details>

<details>
<summary><b>Q11 · Overflow of an 8-bit addition</b></summary>

**Answer: A.**

`01101001 + 01011100 = 11000101` (`105 + 92 = 197`). Both operands are positive and the stored result is negative (it reads as −59), so there is **signed overflow, `V = 1`**: the true sum 197 does not fit in `−128 … 127`. (The carry out is 0; carry into the MSB is 1 and carry out is 0, so `V = 1 ⊕ 0 = 1`.)

*Review:* §4.
</details>

<details>
<summary><b>Q12 · The 10's complement</b></summary>

**Answer: 9550.**

For a 4-digit number the 10's complement is `10⁴ − 450 =` **9550** (equivalently the 9's complement `9549` plus 1). The width matters: as a 3-digit number the answer would be `550`.

*Review:* §3.
</details>

<details>
<summary><b>Q13 · 1's complement addition and the end-around carry</b></summary>

**Answer: D.**

`0111 + 1100 = 1 0011`. In 1's complement the carry out is added back at the least significant end: `0011 + 1 = 0100 =` **+4** (correct: `7 + (−3) = 4`). (A) is the result **without** the end-around carry; (B) and (C) are other slips.

*Review:* §3.
</details>

<details>
<summary><b>Q14 · BCD addition</b></summary>

**Answer: B.**

`0111 + 0101 = 1100`, which is an invalid BCD digit (above 9), so add `0110`: `1100 + 0110 = 1 0010`, a digit 2 with a carry of 1. The BCD result is **`0001 0010`** = 12. (A) has no correction; (C) and (D) are 14 and 11.

*Review:* §5.1.
</details>

<details>
<summary><b>Q15 · Self-complementing codes</b></summary>

**Answer: C.**

In **excess-3** the digit pairs 0/9, 1/8, 2/7, 3/6, 4/5 are bitwise complements (for example 4 = `0111` and 5 = `1000`), so inverting the bits gives the 9's complement. 8421 is not self-complementing (the complement of `0100` is `1011`, not a valid digit); Gray code and ASCII are not decimal codes of this kind.

*Review:* §5.1.
</details>

<details>
<summary><b>Q16 · Binary to Gray code</b></summary>

**Answer: 14.**

`11 = 1011₂`. `g = b ⊕ (b >> 1) = 1011 ⊕ 0101 = 1110`, which read as a binary number is **14**. (Reading the 4-bit Gray sequence `0000, 0001, 0011, 0010, 0110, 0111, 0101, 0100, 1100, 1101, 1111, 1110, …`, the word for 11 is the 12th entry, `1110`.)

*Review:* §5.2.
</details>

<details>
<summary><b>Q17 · Properties of the Gray code</b></summary>

**Answer: A, B, D.**

(A) is the defining property. (B) is true: `g_{n−1} = b_{n−1}`. (C) is false: no set of weights reproduces the numbers 0 to 15 (Gray code is not weighted). (D) is true: the code is **cyclic**, `15 → 1000` and `0 → 0000` differ in one bit.

*Review:* §5.2.
</details>

<details>
<summary><b>Q18 · Decoding an IEEE-754 word</b></summary>

**Answer: 5.**

`0x40A00000 = 0100 0000 1010 0000 …`: sign `0`; exponent `10000001 = 129`, so the power is `129 − 127 = 2`; fraction `01000…0 = 0.25`, so the significand is `1.25`. Value `1.25 × 2² =` **5**.

*Review:* §6.
</details>

<details>
<summary><b>Q19 · Encoding a number in IEEE-754</b></summary>

**Answer: B.**

`6.625 = 110.101₂ = 1.10101₂ × 2²`. Sign `1`; exponent `127 + 2 = 129 = 10000001`; fraction `10101000…0`. The word is `1 10000001 10101000…0 =` **`0xC0D40000`**. (A) has the sign bit missing (`+6.625`); (C) is `−13.25` (exponent too large by one); (D) is `−5.25` (wrong fraction).

*Review:* §6.
</details>

<details>
<summary><b>Q20 · Spacing of floating-point numbers</b></summary>

**Answer: 23.**

The next number above `1.0` is `1.00…01₂` (the last fraction bit set), that is `1 + 2⁻²³`, because the fraction field has 23 bits. The gap is **`2⁻²³`** (about `1.19 × 10⁻⁷`): the machine epsilon of single precision. In double precision it is `2⁻⁵²`.

*Review:* §6.
</details>
