# Digital Day 1 — Number Systems, Codes and Computer Arithmetic

**Covers:** positional number systems and base conversion · unsigned ranges · sign-magnitude, 1's complement, 2's complement and excess-K representations · complements and subtraction · carry versus overflow · sign extension and shifts · BCD, excess-3, 2421 and Gray codes · parity · fixed-point and IEEE-754 floating-point numbers
**Matches:** D1 of `03_Study_Plans/Digital_Electronics_13_Day_Plan.md` (Gate-O-Pedia pp. 5.68 – 5.75; IEEE-754 is not in the notes)
**Time:** about 5 hours in total
**Companion:** `DE01_Conceptual_Questions.md`, 20 GATE-style conceptual questions with solutions
**Needs from earlier days:** nothing. This is where the Digital course starts.

> **Why this day matters.** Only **four** past questions (**6 marks**) are purely about number systems: 2020 Q38 (one bit pattern read in three signed systems), 2021 Q11 (an unknown-base equation), 2024 Q29 (a quadratic equation whose numerals are in an unknown base) and 2026 Q45 (the 10's complement). But the material is assumed everywhere else: 2's complement is the language of adders and ALUs (D5, D12), Gray code labels K-maps (D3) and counters (D9), BCD appears in counters and displays (D9), the output code of an ADC is a binary number (D11), and floating point returns in computer organization (D12). A wrong sign convention here costs marks in six later days.

Every number in this note is re-checked by `tools/verify_de01.py`. The signed-number rules are tested **exhaustively** (every 4-bit and 8-bit pattern, and all 65,536 pairs of 8-bit operands for the overflow rule), the BCD correction on all 10,000 two-digit sums, and the IEEE-754 claims against the machine's own float32 and float64 arithmetic. All four past-year answers match the official keys in `02_Previous_Year_Papers/`.

## How to use this note

| Step | What | Time |
|---|---|---|
| 1 | Read §1–§2 (bases, signed representations). **Cover the table of §2.1 and rebuild it for 4 bits yourself** | 60 min |
| 2 | Read §3–§4 (complements, carry and overflow). Do the three overflow examples before reading the answers | 50 min |
| 3 | Read §5 (codes) and §6 (fixed and floating point) | 60 min |
| 4 | Do §7: the four past-year questions. Try each one first | 30 min |
| 5 | Do §8 practice problems, then read §9 (mistakes) | 40 min |
| 6 | Take the **20 conceptual questions** (timed, then review the ones you missed) | 40 min |
| 7 | Copy §10 onto your Digital formula sheet | 15 min |

---

## 1. Positional number systems and base conversion

A number in base (radix) `r` is a string of digits `dₙ…d₁d₀ . d₋₁d₋₂…`, each digit in `0 … r − 1`, with value

```
value = Σ dᵢ · rⁱ          (i = n … 0 for the integer part, i = −1, −2, … for the fraction)
```

| Base | Name | Digits | One digit equals |
|---|---|---|---|
| 2 | binary | 0, 1 | 1 bit |
| 8 | octal | 0 – 7 | 3 bits |
| 10 | decimal | 0 – 9 | about 3.32 bits |
| 16 | hexadecimal | 0 – 9, A – F (A = 10 … F = 15) | 4 bits |

**To decimal:** multiply each digit by its weight and add. `(101101.11)₂ = 32 + 8 + 4 + 1 + ½ + ¼ = 45.75`.

**From decimal.** Treat the two parts separately:

- **Integer part: repeated division** by `r`; the remainders, read **last to first**, are the digits. `347 → 101011011₂`.
- **Fraction part: repeated multiplication** by `r`; the integer parts that fall out, read **first to last**, are the digits. `0.6875 × 2 = 1.375 → 1`, `0.375 × 2 = 0.75 → 0`, `0.75 × 2 = 1.5 → 1`, `0.5 × 2 = 1.0 → 1`, so `0.6875 = 0.1011₂`.

A fraction terminates in binary only if its denominator (in lowest terms) is a power of 2. `0.5`, `0.625` and `0.6875` terminate; **`0.1` does not** (`0.0001100110011…₂`), which is why `0.1` cannot be stored exactly in a binary computer (§6).

**Binary ↔ octal ↔ hex by grouping.** Group the bits in threes (octal) or fours (hex) **outward from the radix point**, padding with zeros at the two ends:

`101101.11₂ = 101 101 . 110 = 55.6₈ = 0010 1101 . 1100 = 2D.C₁₆`.

**Unknown-base equations.** Expand both sides in the unknown base(s) and solve. In 2021 Q11 (§7), `(1235)ₓ = (3033)ᵧ` has digits up to 5 and 3, so `x ≥ 6` and `y ≥ 4`, and only `x = 8`, `y = 6` works (both sides equal 669). A product such as `5 × 5 = 31` in base `x` means `25 = 3x + 1`, so `x = 8`. If the **coefficients** of an equation are numerals too, read them in the unknown base as well: in 2024 Q29 (§7), `x² − 12x + 37 = 0` with the root `x = 8` becomes `64 − 8(r + 2) + (3r + 7) = 0`, so `r = 11`.

**Counting bits.** `n` bits give `2ⁿ` patterns: an unsigned `n`-bit number lies in `0 … 2ⁿ − 1` (12 bits: `0 … 4095`). To distinguish `N` things you need `⌈log₂ N⌉` bits: 5000 values need 13 bits (`2¹² = 4096 < 5000 ≤ 8192`).

---

## 2. Unsigned and signed binary representations

### 2.1 Four ways to give a bit pattern a value

For an `n`-bit pattern `b_{n−1} … b₀`:

| Representation | Value of the pattern | Range | Zeros |
|---|---|---|---|
| **unsigned** | `Σ bᵢ2ⁱ` | `0 … 2ⁿ − 1` | one |
| **sign-magnitude** | `(−1)^{b_{n−1}} × Σ_{i<n−1} bᵢ2ⁱ` | `−(2ⁿ⁻¹ − 1) … +(2ⁿ⁻¹ − 1)` | **two** (`+0`, `−0`) |
| **1's complement** | negative numbers are the bitwise complement of the positive ones | `−(2ⁿ⁻¹ − 1) … +(2ⁿ⁻¹ − 1)` | **two** (all-zeros, all-ones) |
| **2's complement** | `−b_{n−1}·2ⁿ⁻¹ + Σ_{i<n−1} bᵢ2ⁱ` | `−2ⁿ⁻¹ … +(2ⁿ⁻¹ − 1)` | **one** |
| **excess-K** (biased) | `(unsigned value) − K` | `−K … 2ⁿ − 1 − K` | one |

![all 16 four-bit patterns](figures/de01_codes_table.png)

Things to see in the table:

- The **non-negative** numbers look the same in the three signed systems; only the negative half differs.
- Sign-magnitude and 1's complement waste a pattern on a second zero, so an 8-bit system holds only **255 distinct values**, against 256 for 2's complement.
- The 2's complement range is **asymmetric**: there is one more negative number than positive. `−2ⁿ⁻¹` has no positive counterpart: negating `−128` in 8 bits gives `−128` again.
- Excess-8 is the unsigned code with the bias subtracted; it is the form used for the **exponent** of IEEE-754 (§6).

### 2.2 2's complement in practice

![the 2's complement wheel](figures/de01_twos_wheel.png)

The wheel shows why 2's complement is the language of computers: the patterns form a **circle**, adding 1 is one step clockwise, and the same adder works for signed and unsigned numbers. The only difference is where you declare the "seam": for unsigned numbers it is between `1111` and `0000`, for signed numbers between `0111` and `1000`.

- **Negation:** invert every bit and add 1. `37 = 00100101 → 11011010 + 1 = 11011011 = −37`. A hand shortcut: copy the bits from the right up to **and including** the first 1, then invert all the bits to its left.
- **Why it works:** the weight of the MSB is `−2ⁿ⁻¹`, and inverting all bits of `x` gives `−x − 1`.
- **Sign extension:** to widen a number, **repeat the sign bit**. `10110` (5 bits, −10) becomes `11110110` (8 bits, still −10); padding with zeros would give `00010110 = +22`. For sign-magnitude, instead keep the sign at the left end and pad zeros next to it.
- **Range check:** to hold `−300 … +300` you need `2ⁿ⁻¹ ≥ 301`, so `n = 10` (9 bits stop at −256 … +255).

---

## 3. Complements and subtraction

For an `n`-digit number `N` in base `r`:

```
radix complement          (r's complement)      =  rⁿ − N                  10's complement, 2's complement
diminished radix compl.   ((r−1)'s complement)  =  (rⁿ − 1) − N            9's complement,  1's complement
r's complement = (r−1)'s complement + 1
```

The (r−1)'s complement needs **no borrow**: each digit is `(r − 1) − digit`. For binary this is just inverting every bit, which is why the 1's complement is so cheap in hardware.

**Always state the number of digits.** The 10's complement of `47` as a 2-digit number is `100 − 47 = 53` (2026 Q45); as a 3-digit number it is `1000 − 47 = 953`. For the 4-digit number `0450` it is `9550`.

**Subtraction by adding a complement.** `A − B = A + (r's complement of B) − rⁿ`:

- If the addition **produces a carry out** of the `n` digits, the result is **non-negative**: discard the carry. `72532 − 3250 = 72532 + 96750 = 169282 → 69282`.
- If there is **no carry**, the result is **negative** and the sum is the r's complement of its magnitude. `3250 − 72532 = 3250 + 27468 = 30718`, which is the 10's complement of `69282`.

**In binary:**

- **2's complement:** `A − B = A + (−B)`; just add the complement and **ignore the carry**. This is why modern ALUs have no separate subtractor.
- **1's complement:** add the complement of `B`; if there is a carry out, **add it back at the least significant end** (the *end-around carry*). Example (4 bits): `0111 + 1100` (+7 and −3) `= 1 0011`, and `0011 + 1 = 0100` = +4.

---

## 4. Addition, carry and overflow

Binary addition is the same for unsigned and 2's complement operands; only the **interpretation of the flags** differs.

| Flag | Meaning | Condition |
|---|---|---|
| **carry out** `C` | unsigned result does not fit in `n` bits | carry out of the MSB position is 1 |
| **overflow** `V` | signed result does not fit | `V = C_in(MSB) ⊕ C_out(MSB)` |

**The overflow rule in words:** adding two numbers of the **same sign** and getting a result of the **opposite sign** means overflow. Adding numbers of opposite signs **never** overflows. Both descriptions agree with the carry rule; I checked them against the true sum for all 65,536 pairs of 8-bit operands.

![three additions and their carries](figures/de01_overflow.png)

**Ex 1.** `01101001 + 01011100` (105 + 92 in 8 bits) gives `11000101`, which reads as −59. Both operands are positive and the result is negative: **overflow** (the true sum 197 exceeds 127). The carry out is 0, so an unsigned reading would show no carry (the unsigned sum 197 fits in 8 bits).

**Ex 2.** `0xFF + 0x01` gives `0x00` with carry out 1 and **no** overflow (`−1 + 1 = 0` is fine as signed; as unsigned `255 + 1` does not fit). `0x7F + 0x01` has no carry out but **overflows** as signed (`127 + 1`).

**Shifts.** Shifting left by `k` multiplies by `2ᵏ` (watch for overflow); shifting right by `k` divides by `2ᵏ`, rounding toward −∞. For a signed number the right shift must be **arithmetic**: it repeats the sign bit on the left.

**Width of results.** Adding two `n`-bit numbers needs `n + 1` bits to be safe; multiplying them needs `2n`.

---

## 5. Binary codes

### 5.1 BCD (8421) and other decimal codes

**BCD** gives each decimal digit its own 4-bit binary value: `47 → 0100 0111`. Ten of the 16 patterns are used; **`1010 … 1111` are invalid**. BCD is wasteful (3.32 bits are needed per digit) and its arithmetic is not binary arithmetic.

**BCD addition.** Add each digit pair in binary; if the digit sum is **greater than 9** or produced a carry, **add 0110** (6, the 6 unused patterns) and carry into the next digit. `7 + 5`: `0111 + 0101 = 1100` (invalid) `+ 0110 = 1 0010`, i.e. `0001 0010` = 12. I checked the rule on all 10,000 pairs of two-digit BCD numbers.

| Digit | 8421 | excess-3 | 2421 |
|---|---|---|---|
| 0 | 0000 | 0011 | 0000 |
| 1 | 0001 | 0100 | 0001 |
| 2 | 0010 | 0101 | 0010 |
| 3 | 0011 | 0110 | 0011 |
| 4 | 0100 | 0111 | 0100 |
| 5 | 0101 | 1000 | 1011 |
| 6 | 0110 | 1001 | 1100 |
| 7 | 0111 | 1010 | 1101 |
| 8 | 1000 | 1011 | 1110 |
| 9 | 1001 | 1100 | 1111 |

**Excess-3** is BCD plus 3; **2421** is a weighted code with weights 2, 4, 2, 1. Both are **self-complementing**: the 9's complement of a digit is obtained by inverting its four bits (the pairs 0/9, 1/8, 2/7, 3/6, 4/5 are bitwise complements). 8421 is **not** self-complementing, which is why excess-3 was used for decimal subtraction.

### 5.2 Gray code

![reflected Gray code](figures/de01_gray.png)

A **Gray code** is an ordering of the binary numbers in which **successive values differ in exactly one bit**, and the last code also differs from the first in one bit (it is **cyclic**). It is **not weighted**: no assignment of weights to the bit positions reproduces the numbers 0 to 15 (I searched all integer weights from −16 to 16).

```
binary → Gray:   g = b ⊕ (b >> 1)           g_{n−1} = b_{n−1},   g_i = b_{i+1} ⊕ b_i
Gray → binary:   b_{n−1} = g_{n−1},          b_i = b_{i+1} ⊕ g_i     (a running XOR from the MSB)
```

`11 = 1011₂ → 1011 ⊕ 0101 = 1110`, so the Gray code of 11 is `1110` (decimal 14 if you misread it as binary). The 4-bit sequence is `0000, 0001, 0011, 0010, 0110, 0111, 0101, 0100, 1100, 1101, 1111, 1110, 1010, 1011, 1001, 1000`. The **reflected** construction (the figure) builds the `n`-bit code from the `(n−1)`-bit code by writing it twice, the second time in reverse, with a leading 0 and a leading 1. Gray code labels the axes of Karnaugh maps (D3) and is used for position encoders and for counters whose output must change one bit at a time (D9).

### 5.3 Parity and error detection

An **even-parity** bit is chosen so that the total number of 1s (data and parity) is even; **odd parity** makes it odd. `1011001` has four 1s, so the even-parity bit is 0 and the odd-parity bit is 1. A parity bit **detects every single-bit error** (the parity flips) but **no double-bit error** (the parity is unchanged), and it cannot say where the error is. In general, a code with minimum Hamming distance `d` detects `d − 1` errors and corrects `⌊(d − 1)/2⌋`; a single parity bit gives `d = 2`.

**ASCII** is a 7-bit character code: `'0' … '9'` are `30h … 39h`, `'A' … 'Z'` are `41h … 5Ah`, and `'a'` is `61h` (an upper-case letter plus `20h`).

---

## 6. Fixed-point and floating-point numbers

**Fixed point.** The binary point is at a fixed place. With `m` integer and `f` fraction bits (unsigned) the **resolution** is `2⁻ᶠ` and the range `0 … 2ᵐ − 2⁻ᶠ`: 4 + 4 bits give a step of `0.0625` and a maximum of `15.9375`. For a 2's complement number with 1 sign, 3 integer and 4 fraction bits the range is `−8 … +7.9375`.

**Floating point (IEEE-754).** A number is stored as a sign, a biased exponent and a fraction, and a normal number has an **implied leading 1**:

```
value = (−1)^s × 1.f × 2^(e − bias)

single (binary32):  1 sign + 8 exponent + 23 fraction = 32 bits,   bias 127
double (binary64):  1 sign + 11 exponent + 52 fraction = 64 bits,   bias 1023
```

![IEEE-754 layout and a worked decode](figures/de01_ieee754.png)

| Exponent field `e` | Fraction | Meaning |
|---|---|---|
| `0` | `0` | zero (`+0` and `−0`) |
| `0` | `≠ 0` | **subnormal**: `(−1)^s × 0.f × 2^(1 − bias)` (no hidden 1) |
| `1 … 254` (single) | any | normal number |
| all ones | `0` | `±∞` |
| all ones | `≠ 0` | NaN |

**Worked encodings.** `−6.625 = −110.101₂ = −1.10101₂ × 2²`: sign 1, exponent `127 + 2 = 129 = 10000001`, fraction `10101000…0`, so the word is `0xC0D40000`. Decoding `0x40A00000`: sign 0, exponent `10000001 = 129` so the power is `2²`, fraction `.01 → 1.25`, value `1.25 × 4 =` **5.0**.

**Range and precision of single precision** (all checked against numpy's `float32`):

- largest finite number `(2 − 2⁻²³) × 2¹²⁷ ≈ 3.4 × 10³⁸`; smallest positive normal `2⁻¹²⁶ ≈ 1.18 × 10⁻³⁸`; smallest positive subnormal `2⁻¹⁴⁹ ≈ 1.4 × 10⁻⁴⁵`.
- The gap between consecutive numbers just above 1.0 is `2⁻²³ ≈ 1.19 × 10⁻⁷` (about 7 decimal digits). There are exactly `2²³ = 8,388,608` single-precision numbers in `[1, 2)`, and the **gap doubles in every next interval**: `2⁻²²` in `[2, 4)`.
- Not every decimal fraction is exact: `0.1` is stored as `0x3DCCCCCD`, and in double precision `0.1 + 0.2 ≠ 0.3`. Integers above `2²⁴ = 16,777,216` are no longer all representable in single precision (`2²⁴ + 1` rounds back to `2²⁴`).
- **Addition** aligns the exponents (the smaller number is shifted right), adds the significands, normalizes and rounds (the default rounding is *to nearest, ties to even*). `12 + 2.5 = 14.5 = 1.8125 × 2³`.

For double precision the same rules hold with the spacing `2⁻⁵²` above 1.0 and a bias of 1023.

---

## 7. Past-year questions (all solved, all match the official keys)

Papers and keys: `02_Previous_Year_Papers/<year>/`. **Try each question from the paper first.**

| # | Question | Marks | Official answer | Concept it tests |
|---|---|---|---|---|
| 1 | 2020 Q38 (MCQ) | 2 | A | One pattern, three signed representations, then 6-bit 2's complement |
| 2 | 2021 Q11 (MCQ) | 1 | B | An equation in two unknown bases |
| 3 | 2024 Q29 (NAT) | 1 | 11 | A quadratic whose numerals are written in the unknown base |
| 4 | 2026 Q45 (MCQ) | 2 | B | The 10's complement of a 2-digit number |

### 2020 Q38: one pattern, three signed systems
![2020 q38](figures/de01_pyq_2020q38.png)

`P`, `Q` and `R` are the decimal integers corresponding to the 4-bit binary number `1100` considered in signed magnitude, 1's complement and 2's complement representations, respectively. The 6-bit 2's complement representation of `P + Q + R` is: (A) `110101`, (B) `110010`, (C) `111101`, (D) `111001`.

- **Sign-magnitude:** the sign bit is 1 (negative) and the magnitude `100₂ = 4`, so `P = −4`.
- **1's complement:** the MSB is 1 (negative); invert the bits, `1100 → 0011 = 3`, so `Q = −3`.
- **2's complement:** invert and add 1, `0011 + 1 = 0100 = 4`, so `R = −4` (equivalently `−8 + 4`).

`P + Q + R = −4 − 3 − 4 = −11`. In 6 bits, `2⁶ − 11 = 64 − 11 = 53 = 110101`: **option (A)**. (The other options are −14, −3 and −7.)

### 2021 Q11: unknown bases
`(1235)ₓ = (3033)ᵧ`, where `x` and `y` are the bases. Options: (A) `x = 7, y = 5`; (B) `x = 8, y = 6`; (C) `x = 6, y = 4`; (D) `x = 9, y = 7`.

The digits 5 and 3 force `x ≥ 6` and `y ≥ 4`. Test the options by expanding: for `x = 8`, `(1235)₈ = 512 + 2·64 + 3·8 + 5 = 669`; for `y = 6`, `(3033)₆ = 3·216 + 0 + 3·6 + 3 = 669`. They are equal: **option (B)**. (The other options give unequal values; a search over all bases confirms that `(8, 6)` is the only solution.)

### 2024 Q29: a quadratic in an unknown base

In a number system of base `r`, the equation `x² − 12x + 37 = 0` has `x = 8` as one of its solutions. The value of `r` is ____. (NAT; the official answer is 11.)

The numerals `12` and `37` are written in base `r`, so `12ᵣ = r + 2` and `37ᵣ = 3r + 7`. (The digit 7 forces `r ≥ 8` and the digit 8 of the root forces `r ≥ 9`; the numeral 8 is the number 8 in every base above 8.) Substitute `x = 8`:

```
64 − 8(r + 2) + (3r + 7) = 0    →    55 − 5r = 0    →    r = 11
```

**Answer: 11.** Check: in base 11 the equation reads `x² − 13x + 40 = 0` (`12₁₁ = 13`, `37₁₁ = 40`), which factors as `(x − 5)(x − 8)`, so 8 is a root and the other root is 5. The sum-and-product route gives the same value without substituting: the roots `8` and `s` satisfy `8 + s = r + 2` and `8s = 3r + 7`, so `s = r − 6` and `8(r − 6) = 3r + 7`, that is `5r = 55`. The trap is to read the equation as a decimal one: `64 − 96 + 37 = 5`, not 0, so `r = 10` fails.

### 2026 Q45: the 10's complement
What is the 10's complement of `(47)₁₀`? (A) 52, (B) 53, (C) 54, (D) 55.

For the 2-digit number 47, the 10's complement is `10² − 47 = 53`: **option (B)**. (52 is the **9's** complement; 54 and 55 are distractors.)

---

## 8. Practice (answers at the end of this section)

**P1 · Conversions.** (a) Convert `(347.625)₁₀` to binary and hexadecimal. (b) Convert `(3A.8C)₁₆` to binary and to decimal.

**P2 · Unknown base.** In which base `x` is `5 × 5 = 31`?

**P3 · Signed representations.** Write `−45` as an 8-bit number in sign-magnitude, 1's complement and 2's complement, and give the hexadecimal value of the 2's complement result. What is the 2's complement range of 12 bits?

**P4 · Overflow.** Add the 8-bit 2's complement numbers `0x9C` and `0xB5`. Give the stored result, the carry out and the overflow flag, and the true sum.

**P5 · Codes.** (a) Add the BCD numbers `0101 1000` (58) and `0100 0111` (47). (b) Write 85 in excess-3. (c) Find the Gray code of 13.

**P6 · Floating point.** (a) Encode `0.15625` in single precision. (b) Decode `0xC1480000`. (c) How many single-precision numbers lie in `[4, 8)`?

<details>
<summary><b>Answers</b></summary>

- **P1:** (a) `347 = 101011011₂` and `0.625 = 0.101₂`, so `101011011.101₂`; in hex `0001 0101 1011 . 1010 =` **15B.A**. (b) `3A.8C = 0011 1010 . 1000 1100 =` **111010.10001100₂**; decimal `3·16 + 10 + 8/16 + 12/256 =` **58.546875**.
- **P2:** `5 × 5 = 25 = 3x + 1`, so **x = 8** (`25 = 3·8 + 1`).
- **P3:** `45 = 00101101`. Sign-magnitude: **10101101**. 1's complement: **11010010**. 2's complement: **11010011 = 0xD3**. The 12-bit range is **−2048 … +2047**.
- **P4:** `0x9C = −100` and `0xB5 = −75`, so the true sum is **−175**, outside −128 … 127. The 8-bit result is **`0x51` (= +81)** with **carry out 1** and **overflow 1** (two negative operands, positive result; carry into the MSB is 0 and carry out is 1).
- **P5:** (a) Units: `8 + 7 = 15 > 9`, so `1111 + 0110 = 1 0101`: digit 5, carry 1. Tens: `5 + 4 + 1 = 10 > 9`, so `1010 + 0110 = 1 0000`: digit 0, carry 1. Result `0001 0000 0101 =` **105**. (b) `8 → 1011`, `5 → 1000`: **1011 1000**. (c) `13 = 1101`; `1101 ⊕ 0110 =` **1011**.
- **P6:** (a) `0.15625 = 1.25 × 2⁻³`: sign 0, exponent `127 − 3 = 124 = 01111100`, fraction `01000…0`: **`0x3E200000`**. (b) `0xC1480000`: sign 1, exponent `10000010 = 130`, so `2³`, fraction `.1001 = 0.5625`; value `−1.5625 × 8 =` **−12.5**. (c) Every interval `[2ᵏ, 2ᵏ⁺¹)` holds `2²³ =` **8,388,608** numbers.
</details>

---

## 9. The mistakes that cost marks (checklist)

1. **Assuming one pattern means one number.** `1100` is `−4` in sign-magnitude, `−3` in 1's complement, `−4` in 2's complement, `12` unsigned and `4` in excess-8 (2020 Q38).
2. **Forgetting the `+ 1`** when negating in 2's complement, or adding it in 1's complement.
3. **Calling the carry out "overflow" for signed numbers.** The carry is the unsigned flag; signed overflow is `C_in(MSB) ⊕ C_out(MSB)`.
4. **Forgetting the extra negative number.** `−2ⁿ⁻¹` has no positive twin; `|−128|` does not fit in 8 bits.
5. **Zero-extending a negative number.** Sign extension repeats the sign bit.
6. **Counting 2ⁿ values for sign-magnitude or 1's complement.** They have two zeros: `2ⁿ − 1` distinct numbers.
7. **Mixing up the two fraction conversions.** Integers use repeated *division* (read remainders last to first); fractions use repeated *multiplication* (read digits first to last).
8. **Grouping bits from the wrong end.** Octal and hex groups start at the radix point and go outward, with zero padding at the ends.
9. **Leaving out the BCD correction.** Add `0110` when a digit sum exceeds 9 or carries out.
10. **Treating a Gray code as a weighted or arithmetic code.** Gray of 11 is `1110`; you cannot add Gray codes directly.
11. **A complement without a width.** The 10's complement of 47 is 53 (2 digits) or 953 (3 digits).
12. **IEEE-754 slips.** Forgetting the hidden 1; using bias 127 for doubles; reading an all-zero exponent as `2⁻¹²⁷` (it means zero or subnormal) or an all-one exponent as a number (it is ∞ or NaN); expecting `0.1` to be exact.
13. **`⌊log₂ N⌋` instead of `⌈log₂ N⌉`.** 5000 values need 13 bits, not 12.
14. **Mixing the decimal codes.** Excess-3 is BCD plus 3, not BCD.

---

## 10. One-page formula sheet (copy this)

```
VALUE          Σ d_i r^i.   Integer → base r: repeated ÷ (remainders last→first).  Fraction: repeated × (digits first→last).   Group bits in 3 (octal) / 4 (hex) from the radix point.
               Unknown base: expand every numeral in base r (digits give r ≥ max digit + 1), equate, solve;  coefficients of an equation are numerals too.
BITS           n bits = 2^n patterns;  unsigned 0 … 2^n − 1;  N values need ⌈log2 N⌉ bits.
SIGNED n-BIT   sign-mag and 1's compl: −(2^(n−1) − 1) … +(2^(n−1) − 1), two zeros, 2^n − 1 values;   2's compl: −2^(n−1) … 2^(n−1) − 1, one zero;   excess-K: unsigned − K.
2's COMPL      −x = (invert all bits) + 1;  MSB weight is −2^(n−1);  sign extension repeats the sign bit;  −(−2^(n−1)) = −2^(n−1).
COMPLEMENTS    r's = r^n − N;  (r−1)'s = (r^n − 1) − N;  r's = (r−1)'s + 1  (state the number of digits).   A − B = A + comp(B): carry out ⇒ result ≥ 0, discard carry; no carry ⇒ negative, in complement form.
               1's complement adder: end-around carry.   2's complement adder: ignore the carry.
FLAGS          unsigned overflow = carry out C;   signed overflow V = C_in(MSB) ⊕ C_out(MSB) = (same-sign operands, different-sign result).   Opposite-sign operands never overflow.
CODES          BCD 8421: digit → 4 bits, 1010–1111 invalid;  BCD add: +0110 if digit sum > 9 or carry.   Excess-3 = BCD + 3 (self-complementing);  2421 self-complementing.
GRAY           g = b ⊕ (b >> 1);  b_i = b_(i+1) ⊕ g_i (running XOR);  neighbours (and last/first) differ in one bit;  not weighted.
PARITY         even parity bit makes the number of 1s even;  detects any odd number of bit errors, no even number;   d_min = 2 for one parity bit;  detect d−1, correct ⌊(d−1)/2⌋.
FIXED POINT    m integer + f fraction bits: resolution 2^(−f), unsigned range 0 … 2^m − 2^(−f).
IEEE-754       value = (−1)^s · 1.f · 2^(e − bias);  single 1/8/23, bias 127;  double 1/11/52, bias 1023;  e = 0: zero/subnormal;  e = all 1s: ∞/NaN.
               single: max (2 − 2^−23)·2^127 ≈ 3.4e38, min normal 2^−126, spacing above 1.0 = 2^−23 (2^23 numbers per binade, spacing doubles each binade);  double: spacing 2^−52.
```

---

## 11. Self-test before you move to D2

You are ready if you can, **without looking**:

- [ ] convert between binary, octal, hex and decimal, including fractions, and solve an unknown-base equation (2021 Q11, 2024 Q29)
- [ ] write the 4-bit table of sign-magnitude, 1's complement, 2's complement and excess-8 from memory
- [ ] state the range and the number of zeros of each signed system for `n` bits
- [ ] negate a 2's complement number two ways, and sign-extend one
- [ ] subtract by complement addition in decimal and in binary, and say what the carry means
- [ ] decide **carry** and **overflow** for an addition, and explain why they differ
- [ ] add two BCD numbers with the `+0110` correction
- [ ] convert between binary and Gray code in both directions
- [ ] encode and decode a single-precision number, and state its range and the spacing near 1.0
- [ ] score at least 17/20 on `DE01_Conceptual_Questions.md`

**D2 preview:** Boolean algebra and logic gates. Everything that follows (adders, multiplexers, flip-flops, state machines) is built from the AND, OR and NOT operations. You will learn the laws of Boolean algebra, De Morgan's theorem, the universal NAND and NOR gates, and the standard SOP and POS forms, and you will see why the XOR gate is the arithmetic heart of the adder (D5) and of the Gray-code converter above.

---

## 12. Sources and further reading

**Pages read for this note.** Research passes read the five Wikipedia pages below. Each came back in part or with flattened formulas (superscripts and symbols), so I mark what was read and what was not; every statement that matters was also checked numerically in this repository.

- [Wikipedia: Signed number representations](https://en.wikipedia.org/wiki/Signed_number_representations). **Read in full** (about 42,800 characters, verbatim): sign-magnitude (the sign bit, two zeros, the range `−127 … +127` for 8 bits), 1's complement (two zeros, the end-around carry), excess-K / offset binary (with the `excess-128` example), the comparison table of the 4-bit patterns (it agrees with the table of §2.1) and the practical notes (biased representations are used for floating-point exponents; excess-3 was used for BCD).
- [Wikipedia: Two's complement](https://en.wikipedia.org/wiki/Two%27s_complement). **Read in part:** about 60 % (about 39,900 of 65,700 characters) verbatim. From the verbatim part: the definition with the negative MSB weight, negation by invert-and-add-1 (and by `2ᴺ − x`, and by copying up to the first 1), the range of 4 bits (`−8 … +7`), addition and subtraction as for unsigned numbers with the overflow discarded, sign extension by repeating the MSB, the single zero and the extra negative number, and worked 4-bit and 8-bit examples. The *general* overflow rule (the two leftmost carries differ) came only from a summary; I verified it myself on all 65,536 pairs of 8-bit operands.
- [Wikipedia: IEEE 754](https://en.wikipedia.org/wiki/IEEE_754). **Read in part:** about 30 % (about 40,000 of 133,000 characters) verbatim: the precisions and exponent limits of binary32 (`p = 24`, `emin = −126`, `emax = 127`) and binary64 (`p = 53`), normal numbers with an implicit leading 1, subnormals, signed zeros, infinities and NaNs (an all-ones exponent), the binary32 range (about `3.40 × 10³⁸`, `1.18 × 10⁻³⁸`, `1.40 × 10⁻⁴⁵`), the precision (7.22 and 15.95 decimal digits) and the default rounding (to nearest, ties to even). **Not found on the part I received:** the numeric bias values, the explicit binary formula with the bias, the bit pattern for zero, the machine epsilon and the spacing near 1.0, and bit-level examples. I derived these and checked them against numpy's float32 and float64.
- [Wikipedia: Binary-coded decimal](https://en.wikipedia.org/wiki/Binary-coded_decimal). **Read in part:** about 29 % verbatim: the 8421 digit table, packed and unpacked forms, the excess-3 and 2421 (Aiken) tables, and four bits per digit with 10 of 16 patterns used. **Not found on the part I received:** the BCD addition correction (`+6`) and the term "self-complementing"; both were derived and verified here (all 10,000 two-digit sums; the complement pairs of the tables).
- [Wikipedia: Gray code](https://en.wikipedia.org/wiki/Gray_code). **Read in part:** about 31 % verbatim: the definition (successive values differ in one bit), the naming from a reflection process, the cyclic property (15 rolls over to 0 in one bit change), the applications (Karnaugh-map axes, encoders) and the 4-bit table, which agrees with §5.2. **Not found on the part I received:** the conversion formulas and the recursive construction, which I derived and verified.

**Not on those pages, so derived and verified in this repository** (`tools/verify_de01.py`): the radix conversions and grouping rules; the ranges and zero counts of the four signed representations (every 4-bit and 8-bit pattern); negation, sign extension and the extra negative number; complement subtraction in decimal and binary (including the end-around carry); the carry and overflow rules; the Gray-code properties and the non-weighted proof by search; parity detection; the number of floats in `[1, 2)` and the doubling of the spacing; and every worked example, practice answer and past-year solution (with the four official answers).

**The past-year questions.** The papers and official keys are in `02_Previous_Year_Papers/`. **2024 Q29 was not in the first version of this note:** my first pass over the papers missed it, and a later completeness sweep of all eight papers (keywords and question openings, with OCR for the scanned 2019 to 2021 papers) found it. Its wording comes from the text layer of the 2024 paper and its key (11) from the text layer of the 2024 answer key.

**Recommended practice:** the Gate-O-Pedia notes (`01_Notes/`), pp. 5.68–5.75, for extra problems. M. Morris Mano's *Digital Design* and the NPTEL digital-circuits courses are the usual companions, but I did not extract their text for this note.
