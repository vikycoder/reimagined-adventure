# Digital Day 10 — 20 Conceptual Questions (Finite State Machines)

**Companion to:** `DE10_Finite_State_Machines.md` (read §1–§12 first)
**Time:** 40 minutes, pencil and paper. No calculator is needed: every number works out by hand. **Write the table of states and outputs, or a timeline, for every question that describes a machine.**
**Format:** GATE style. Each question tests **one idea**, and the wrong options are the mistakes students actually make.

| Type | How it works | Self-score |
|---|---|---|
| **MCQ** | exactly one correct option | 1 mark if right |
| **MSQ** | one or more correct options; **no partial credit** | 1 mark only if your set is exactly right |
| **NAT** | type a number, no options | 1 mark if right |

Unless a question says otherwise: in clock cycle `t` the machine is in state `s_t` and the input is `x_t`; the output **seen in cycle `t`** is `f(s_t, x_t)` for a Mealy machine and `f(s_t)` for a Moore machine; the state changes to `δ(s_t, x_t)` at the clock edge that ends the cycle. `Q'` is the complement of `Q`; D, T, JK and SR flip-flops are rising-edge triggered and ideal in setup and hold unless a time is given. An **overlapping** detector may reuse the last bits of one match as the first bits of the next. For a detector of a pattern, **`S_i`** means that the longest suffix of the input that is a prefix of the pattern has `i` bits.

Every answer is re-checked by `tools/verify_de10.py`: the machines are run as tables under the one time convention above; the detectors are built by the prefix rule and compared with a direct definition; the reductions are done by two independent methods and proved by a search of the product machine; the flip-flop equations are minimised by Quine–McCluskey and run against the machine, unused codes included; the timing questions are simulated gate by gate on the event-driven simulator of D9. The key below is parsed from this file and compared with the 20 answers computed there. Each answer was also derived by hand.

## What is in the set

| # | Type | Concept | Level | Review in the D10 note |
|---|---|---|---|---|
| 1 | NAT | One-hot against binary: the extra flip-flops for 45 states | Easy | §3 |
| 2 | MCQ | The outputs of a Moore machine over six cycles | Medium | §2, §3 |
| 3 | MSQ | Moore against Mealy: what each output can do | Easy | §2, §11, §12 |
| 4 | MCQ | The state diagram of an SR flip-flop | Medium | §3 |
| 5 | NAT | The final state of two D flip-flops after an 8-bit input | Medium | §4 |
| 6 | MCQ | Which input a Mealy table detects | Easy | §5 |
| 7 | MCQ | The arrow after a match in an overlapping detector | Medium | §5.2 |
| 8 | NAT | Overlapping against non-overlapping on one input stream | Medium | §5.1 |
| 9 | NAT | The fall-back state of a seven-bit detector | Hard | §5.2 |
| 10 | MSQ | The sizes of sequence detectors | Medium | §3, §5.2 |
| 11 | MCQ | The equivalent pair in a five-state table | Hard | §7 |
| 12 | NAT | A vending machine: the flip-flops of the Moore version | Medium | §2, §11 |
| 13 | NAT | A seven-state table with no equal rows: the minimal size | Hard | §7 |
| 14 | NAT | Really different assignments of six states to three flip-flops | Hard | §8 |
| 15 | MSQ | Assignments of the 0110 detector: cost and one-hot | Hard | §8 |
| 16 | NAT | The pair construction: Mealy to Moore | Medium | §11 |
| 17 | MCQ | Where an unused state goes in a counter with enable | Hard | §9 |
| 18 | NAT | The width of a Mealy output pulse from the delays | Hard | §12 |
| 19 | MSQ | Glitches: Mealy, Moore and registered outputs | Medium | §12 |
| 20 | NAT | A serial 2's complementer on a byte | Medium | §10 |

---

## Part A: Models, diagrams and analysis

### Q1 · NAT
A finite-state machine has 45 states. A **one-hot** realisation uses one flip-flop per state; a **binary** realisation uses the fewest flip-flops that can hold 45 different codes. The one-hot realisation needs ______ more flip-flops than the binary one.

### Q2 · MCQ
A Moore machine has four states `A, B, C, D`, starts in `A`, and has the table below. In clock cycles 0 to 5 the input `X` is `1 0 1 1 0 1`. Which sequence of outputs `Z` is seen in cycles 0 to 5?

| State | Next state, `X = 0` | Next state, `X = 1` | Output `Z` |
|---|---|---|---|
| A | B | C | 0 |
| B | C | D | 0 |
| C | D | A | 1 |
| D | A | C | 1 |

- (A) `1 1 1 0 0 1`
- (B) `0 0 1 1 1 0`
- (C) `0 1 1 1 0 0`
- (D) `0 0 1 0 0 1`

### Q3 · MSQ
Which statements are correct?

- (A) The output of a Moore machine depends only on the present state.
- (B) The output of a Mealy machine can change between two clock edges when the input changes.
- (C) For the same behaviour, a Mealy machine always needs strictly fewer states than a Moore machine.
- (D) The output of a Moore machine responds to a change of the input in the same clock cycle.

### Q4 · MCQ
The state diagram of an SR flip-flop has two states, `Q = 0` and `Q = 1`, and its arrows are labelled with the inputs `S R` (the forbidden input `1 1` is not drawn). Which labels does the **self-loop at the state `Q = 1`** carry?

- (A) `0 0` and `0 1`
- (B) `0 0` and `1 0`
- (C) `0 1` and `1 0`
- (D) `0 0` only

### Q5 · NAT
Two D flip-flops are connected as `D1 = Q1 ⊕ Q0` and `D0 = X ⊕ Q1`. The state is `Q1 Q0`, the reset state is `00`, and the eight input bits `1 0 1 0 1 1 0 1` are applied one per clock, in this order. After the eighth clock edge, `Q1 Q0` read as a binary number is ______ (a decimal integer).

---

## Part B: Sequence detectors

### Q6 · MCQ
A Mealy machine starts in `S0` and has the table below (entries are `next state / output`). Which input sequence, applied from `S0`, ends with the output 1?

| State | `X = 0` | `X = 1` |
|---|---|---|
| S0 | S0 / 0 | S1 / 0 |
| S1 | S0 / 0 | S2 / 0 |
| S2 | S3 / 0 | S2 / 0 |
| S3 | S0 / 1 | S1 / 0 |

- (A) `0 0 1 1`
- (B) `1 0 1 0`
- (C) `0 1 1 0`
- (D) `1 1 0 0`

### Q7 · MCQ
An **overlapping** Mealy detector for the pattern `0 0 1 0` has the states `S0 … S3`. The machine is in `S3` and the input is `0`. What are the next state and the output?

- (A) `S1`, output 1
- (B) `S0`, output 1
- (C) `S2`, output 0
- (D) `S1`, output 0

### Q8 · NAT
The 16-bit input `1 0 0 1 0 0 1 0 0 1 0 0 1 0 0 1` is applied, starting in `S0`, to an **overlapping** and to a **non-overlapping** Mealy detector of the pattern `1 0 0 1`. In ______ clock cycles do the two outputs differ?

### Q9 · NAT
The overlapping Mealy detector of the pattern `1 0 1 1 0 1 1` has the states `S0 … S6`. The machine is in `S6` and the input is `0`. The number of the next state, `S_`, is ______.

### Q10 · MSQ
Which statements are correct?

- (A) The minimal Mealy detector of an `n`-bit pattern has `n` states, and the minimal Moore detector has `n + 1`.
- (B) For the same pattern, an overlapping detector needs more states than a non-overlapping detector.
- (C) A detector for a 9-bit pattern that keeps the last 8 input bits in a shift register has 256 states, while the minimal Mealy detector has 9.
- (D) A Moore detector for a 9-bit pattern needs 4 flip-flops in a binary encoding.

---

## Part C: Reduction, conversion and assignment

### Q11 · MCQ
A Mealy machine has the table below (entries are `next state / output`). Which pair of states is **equivalent** (no input string tells them apart)?

| State | `X = 0` | `X = 1` |
|---|---|---|
| A | D / 1 | D / 1 |
| B | A / 1 | B / 0 |
| C | A / 1 | C / 0 |
| D | E / 1 | C / 1 |
| E | B / 1 | B / 0 |

- (A) `A` and `D`
- (B) `B` and `E`
- (C) `B` and `C`
- (D) `C` and `E`

### Q12 · NAT
A vending machine takes one coin per clock cycle: the input `X = 0` is a coin of 5 units and `X = 1` a coin of 10 units. When the total reaches **20 or more** the machine gives the item (no change is returned) and starts again from 0. It is built as a **Moore** machine whose output is 1 in the cycle **after** the coin that completes the price, and 0 otherwise. With a binary state encoding, the smallest such machine needs ______ flip-flops.

### Q13 · NAT
The Mealy machine below starts in `A`, and all seven states are reachable (entries are `next state / output`). The minimal equivalent machine has ______ states.

| State | `X = 0` | `X = 1` |
|---|---|---|
| A | A / 0 | B / 1 |
| B | C / 0 | C / 0 |
| C | D / 0 | E / 1 |
| D | D / 0 | A / 1 |
| E | E / 0 | F / 1 |
| F | G / 0 | G / 0 |
| G | C / 0 | A / 1 |

### Q14 · NAT
Six states are to be given distinct codes in three flip-flops. Two assignments count as **the same** if one becomes the other by renaming the flip-flops (permuting the code bits) and/or by complementing some of the code bits. The number of really different assignments is ______.

### Q15 · MSQ
The overlapping Mealy detector of `0 1 1 0` (4 states) is built with D flip-flops. Each of the 24 assignments of its states to two flip-flops is tried, and `D1`, `D0` and `Z` are each minimised (fewest product terms, then fewest literals; no sharing between functions). A **one-hot** version with four flip-flops, with the 12 unused codes as don't-cares, is built too. Which statements are correct?

- (A) The cheapest of the 24 assignments needs 4 product terms and 8 literals in all.
- (B) The natural binary assignment `S0 S1 S2 S3 = 00 01 10 11` is the cheapest of the 24.
- (C) The one-hot version needs fewer product terms than the cheapest two-flip-flop version.
- (D) In the one-hot version, every arrow between two different states changes exactly two flip-flops.

### Q16 · NAT
A Mealy machine has three states `A, B, C`, starts in `A`, and has the table below (entries are `next state / output`). It is converted into a Moore machine by the **pair construction**: every pair (state entered, output on the arrow that entered it) becomes a state, the start state is `(A, 0)`, and only reachable pairs are kept. The Moore machine has ______ states.

| State | `X = 0` | `X = 1` |
|---|---|---|
| A | A / 0 | B / 0 |
| B | A / 1 | C / 0 |
| C | B / 1 | C / 1 |

---

## Part D: Unused states, timing and classic machines

### Q17 · MCQ
A modulo-3 counter with enable has the states `00, 01, 10` (`Q1 Q0`): it goes `00 → 01 → 10 → 00` while `X = 1` and holds while `X = 0`, and its Moore output is `Z = Q1`. It is built with D flip-flops, `D1 = Q0 X + Q1 X'` and `D0 = Q1' Q0' X + Q0 X' + Q1 Q0`. The flip-flops power up in the **unused** state `11`. What does the circuit do?

- (A) It goes to `00` for either value of `X`.
- (B) It stays in `11` for either value of `X`.
- (C) It stays in `11` while `X = 0` and goes to `10` when `X = 1`.
- (D) It goes to `10` when `X = 0` and to `00` when `X = 1`.

### Q18 · NAT
The overlapping 101 Mealy detector `Z = Q1 · X` is built from gates (`Q1 = 1` when the last two inputs were `1 0`). The clock period is 25 ns. The input `X` changes **6 ns after each rising clock edge**, every gate has a delay of 2 ns and every flip-flop a clock-to-Q delay of 3 ns. The input is `0 1 0 1 1 0 1`, one bit per clock cycle. The **first pulse of `Z`** is ______ ns wide.

### Q19 · MSQ
Which statements are correct?

- (A) A short glitch on `X` that is over before the clock edge can appear on a Mealy output without changing the state of the machine.
- (B) A Moore output is always free of glitches.
- (C) A flip-flop that registers a Mealy output removes its glitches and delays the output by one cycle.
- (D) A Mealy output pulse is always exactly one clock period wide.

### Q20 · NAT
A serial 2's complementer receives its input **least significant bit first**: the 8 bits `0 0 1 1 0 1 0 0`, in this order. The 8 output bits appear in the same order. Read as an unsigned binary number, with the first bit as the least significant, the output is ______ (a decimal integer).

---

## Score yourself

<details>
<summary><b>Answer key (open after you finish all 20)</b></summary>

| Q | Answer | Q | Answer |
|---|---|---|---|
| 1 | 39 (range 39 to 39) | 11 | C |
| 2 | C | 12 | 3 (range 3 to 3) |
| 3 | A, B | 13 | 3 (range 3 to 3) |
| 4 | B | 14 | 420 (range 420 to 420) |
| 5 | 2 (range 2 to 2) | 15 | A, D |
| 6 | D | 16 | 6 (range 6 to 6) |
| 7 | A | 17 | B |
| 8 | 2 (range 2 to 2) | 18 | 22 (range 21.99 to 22.01) |
| 9 | 2 (range 2 to 2) | 19 | A, C |
| 10 | A, C, D | 20 | 212 (range 212 to 212) |

**How to read your score**

| Score | What to do |
|---|---|
| 17–20 | You are ready for D11 (data converters). |
| 13–16 | Re-read the "Review" section for each question you missed, then redo only those questions tomorrow. |
| 12 or less | Re-read §1–§12 of the D10 note, redo the practice problems P1–P6 and the two past-year questions with the solution covered, then retake this set after 24 hours. |

Keep a note of **why** each miss happened: a model slip (Moore against Mealy, which cycle the output is seen in), a counting slip (flip-flops, unused codes, the number of assignments), a detector slip (the prefix rule, the border, overlapping against not), a reduction slip (stopping after round 0, or merging only equal rows), a design slip (the unused states, a lock-up, the excitation), a conversion slip (which way the output shifts), a timing slip (the width of a Mealy pulse, which outputs glitch) or a serial-machine slip (which end comes first, the initial state). Those are eight different habits, and each has its own cure in the note.

</details>

## Solutions

<details>
<summary><b>Q1 · One-hot against binary: the extra flip-flops for 45 states</b></summary>

**Answer: 39.**

A binary encoding needs `⌈log2 45⌉` flip-flops: `2^5 = 32 < 45 ≤ 64 = 2^6`, so **6** (19 of the 64 codes stay unused). A one-hot encoding needs one flip-flop per state, **45**. The difference is `45 - 6 =` **39**. The wrong answers: 40 (five flip-flops for the binary machine, which can hold only 32 states) and 45 (not subtracting the binary count).

*Review:* §3.
</details>

<details>
<summary><b>Q2 · The outputs of a Moore machine over six cycles</b></summary>

**Answer: C.**

The output is a function of the **state**, so first find the state in each cycle: from `A` with `X = 1` the machine goes to `C`; then `X = 0` gives `D`; `X = 1` gives `C`; `X = 1` gives `A`; `X = 0` gives `B`. The states in cycles 0 to 5 are `A, C, D, C, A, B`, so `Z = 0, 1, 1, 1, 0, 0` (I ran the table). The wrong options are the three usual slips. (A) is the output of cycles 1 to 6: it reads each output a cycle **early**, the habit of a Mealy machine; the sixth input leads to `D`, which is shown only in cycle 6. (B) is the right sequence delayed by one cycle. (D) is the output you get with every input bit complemented.

*Review:* §2, §3.
</details>

<details>
<summary><b>Q3 · Moore against Mealy: what each output can do</b></summary>

**Answer: A, B.**

(A) is true: it is the definition of a Moore machine. (B) is true: the output logic of a Mealy machine sees the input itself, so the output follows a change of `X` in the middle of a cycle (figure 14 of the note: the Mealy pulse starts 1 ns after `X` rises, not at a clock edge). (C) is false: a Mealy machine **never needs more** states for the same behaviour, but it does not always need fewer. The parity checker (the state is the parity of the 1s seen so far) needs 2 states as a Moore machine and 2 states as a Mealy machine whose output is the parity including the present input, and the two outputs differ by exactly one cycle (I checked both machines by minimisation and on all inputs of 12 bits). (D) is false: a Moore output changes only after the next clock edge, so it responds one cycle later.

*Review:* §2, §11, §12.
</details>

<details>
<summary><b>Q4 · The state diagram of an SR flip-flop</b></summary>

**Answer: B.**

The characteristic equation is `Q⁺ = S + R' Q` (with `S R = 11` not allowed). At `Q = 1` the next state is 1 whenever `R = 0`: for `S R = 00` (hold) and `S R = 10` (set); `S R = 01` resets. So the **loop at `Q = 1`** carries `00` and `10`, and the arrow `1 → 0` carries `01`. Option (A) lists the loop at `Q = 0` (`00` and `01`), whose arrow to `Q = 1` carries `10`. Option (C) is the pair of the two **arrows**. Option (D) forgets that `S = 1` also keeps a flip-flop that is already set. I derived all four arrows from the equation and compared them with the labels (the same method as for the D and JK diagrams of the note).

*Review:* §3.
</details>

<details>
<summary><b>Q5 · The final state of two D flip-flops after an 8-bit input</b></summary>

**Answer: 2.**

The next state is `(Q1⁺, Q0⁺) = (Q1 ⊕ Q0, X ⊕ Q1)`. From `00` the inputs `1 0 1 0 1 1 0 1` give `00 → 01 → 10 → 10 → 11 → 00 → 01 → 10 → 10`: after the eighth edge the state is `10`, which is **2** (I ran it). The usual mistake is to read the final state as `Q0 Q1` and answer 1. This circuit is a small divider: the state is the **remainder** when the input, read as a polynomial over GF(2) with the first bit as the highest power, is divided by `x^2 + x + 1`, so an input with remainder 0 (for example `1 0 1 1 0 0 1 1`) leaves `00` (I checked all 256 inputs of 8 bits). It is the same idea as the shift registers with feedback of D9.

*Review:* §4.
</details>

<details>
<summary><b>Q6 · Which input a Mealy table detects</b></summary>

**Answer: D.**

Only **one arrow** has the output 1: `S3` on `X = 0`. To reach `S3` the machine must have gone `S0 -1→ S1 -1→ S2 -0→ S3`, so the sequence is `1 1 0` followed by the output arrow `0`: **`1 1 0 0`**. The other options never end with a 1: `0 0 1 1` ends in `S2`; `1 0 1 0` goes `S0, S1, S0, S1, S0`; `0 1 1 0` reaches `S3` but the output arrow needs one more `0`. The table is the overlapping detector of `1100` built by the prefix rule; after a match it goes to `S0` because the pattern has no border. I checked that of the 16 inputs of 4 bits only `1 1 0 0` gives an output 1 at the last bit.

*Review:* §5.
</details>

<details>
<summary><b>Q7 · The arrow after a match in an overlapping detector</b></summary>

**Answer: A.**

`S3` means that the last three inputs were `0 0 1`. A `0` completes `0 0 1 0`: **the output is 1**. For an overlapping detector the next state is the **border** of the pattern: the longest proper prefix of `0 0 1 0` that is also a suffix is `0` (length 1), so the machine goes to **`S1`**: the last `0` may start the next match. (B) is the arrow of a non-overlapping detector (`S0`) with the output 1. (C) and (D) lose the match or the output. I built the detector by the prefix rule and read the arrow from its table: `S3 -0/1→ S1`.

*Review:* §5.2.
</details>

<details>
<summary><b>Q8 · Overlapping against non-overlapping on one input stream</b></summary>

**Answer: 2.**

The pattern `1 0 0 1` occurs in the input ending at cycles 3, 6, 9, 12 and 15 (each occurrence starts with the last 1 of the previous one). The **overlapping** detector gives an output 1 in all five cycles. The **non-overlapping** detector must not reuse the last bit of a match: after the match in cycle 3 it starts again from `S0`, so it misses the occurrence ending in cycle 6, finds the one in cycle 9, misses 12 and finds 15: outputs in cycles 3, 9 and 15 (three 1s). They differ in cycles **6 and 12**: **2** (I ran both detectors). The wrong answers are 5 and 3 (the counts of the two detectors) and 1.

*Review:* §5.1.
</details>

<details>
<summary><b>Q9 · The fall-back state of a seven-bit detector</b></summary>

**Answer: 2.**

`S6` stands for the prefix `1 0 1 1 0 1`. The next input `0` gives `1 0 1 1 0 1 0`, and the next state is the length of the longest suffix of this string that is a prefix of the pattern `1 0 1 1 0 1 1`. The suffix of length 4 is `1 0 1 0` (not the prefix `1 0 1 1`), of length 3 is `0 1 0` (not `1 0 1`), and of length 2 it is **`1 0`**, which is a prefix: the next state is **`S2`**. Going back to `S0` or `S1` is the usual mistake of restarting. (The match arrow of the same state, on `1`, goes to the border state `S4`, since the longest proper prefix of the pattern that is also a suffix is `1 0 1 1`.) I checked it on the detector built by the prefix rule, which also has exactly 7 states.

*Review:* §5.2.
</details>

<details>
<summary><b>Q10 · The sizes of sequence detectors</b></summary>

**Answer: A, C, D.**

(A) is true: I checked all 126 patterns of 1 to 6 bits, overlapping or not (252 cases): `n` states for the Mealy detector and `n + 1` for the Moore detector (the extra "found" state). (B) is false: both need `n` states; they differ only in where the arrow after a match goes. (C) is true: `2^8 = 256` states against 9. (D) is true: the Moore detector has `9 + 1 = 10` states, and `⌈log2 10⌉ = 4` flip-flops (`2^3 = 8 < 10 ≤ 16`).

*Review:* §3, §5.2.
</details>

<details>
<summary><b>Q11 · The equivalent pair in a five-state table</b></summary>

**Answer: C.**

Compare the outputs first: `A` and `D` give `1 1`; `B`, `C` and `E` give `1 0`. So the candidates are `(A, D)`, `(B, C)`, `(B, E)` and `(C, E)`. **`(B, C)`**: on `X = 0` both go to `A` (the same state), on `X = 1` `B` goes to `B` and `C` goes to `C`: the pair depends only on itself, so **nothing can ever separate them**: they are equivalent. The others fail after two inputs. `(A, D)`: on `X = 0` they go to `D` and `E`, which differ in their output on `X = 1`, so the input `0 1` separates them. `(B, E)` and `(C, E)`: on `X = 0` both pairs go to the pair `(A, B)`, and `A` and `B` differ in their output on `X = 1` (1 against 0): again the input `0 1` separates them. All four candidate pairs have equal outputs, so round 0 alone cannot tell them apart. I computed the equivalence classes by two methods: `{B, C}` is the only pair.

*Review:* §7.
</details>

<details>
<summary><b>Q12 · A vending machine: the flip-flops of the Moore version</b></summary>

**Answer: 3.**

The states remember the total so far: `0, 5, 10, 15` (a total of 20 or more is never kept: the machine starts again). A **Mealy** machine puts the output 1 on the arrows that reach 20 or more (from `10` on a coin of 10, from `15` on either coin), so 4 states are enough: 2 flip-flops. A **Moore** machine cannot put an output on an arrow, so it needs one more state, "item given", which has the output 1 and goes on exactly like the start state `0`: **5 states**, and `⌈log2 5⌉ =` **3** flip-flops. This is the pair construction of §11 at work (the pair `(0, 1)` is the new state). I built both machines and minimised them: 4 states for the Mealy machine, 5 for the Moore machine. The wrong answers are 2 (the Mealy count) and 5 (one flip-flop per state).

*Review:* §2, §11.
</details>

<details>
<summary><b>Q13 · A seven-state table with no equal rows: the minimal size</b></summary>

**Answer: 3.**

All seven rows are different, so looking for equal rows finds nothing, and sorting by outputs alone (round 0) gives **two** blocks: `{B, F}` (outputs `0 0`) and `{A, C, D, E, G}` (outputs `0 1`). **Round 1:** in the big block, `A` and `E` go to `{B, F}` on `X = 1` (to `B` and `F`) while `C`, `D` and `G` go into the big block (to `E`, `A`, `A`): the blocks become `{A, E}`, `{C, D, G}` and `{B, F}`. **Round 2:** every state keeps its block, so the process stops: **3** states. The implication-table method gives the same three classes, and the reduced machine is equivalent to the original (a search of the product machine), so the 3 flip-flops that 7 states need become the 2 flip-flops that 3 states need. The wrong answers: 7 (no equal rows) and 2 (stopping after round 0).

*Review:* §7.
</details>

<details>
<summary><b>Q14 · Really different assignments of six states to three flip-flops</b></summary>

**Answer: 420.**

There are `8 · 7 · 6 · 5 · 4 · 3 = 20160` ways to give six states different codes among the 8 codes of three flip-flops. Renaming the flip-flops (`3! = 6` permutations of the code bits) and complementing some of them (`2^3 = 8` choices) give `6 · 8 = 48` assignments that are the same hardware, and **no** assignment of six states is left unchanged by any of these changes (I checked it by enumerating all 20160), so all the groups have 48 members: `20160 / 48 =` **420**. (The same division does not always work: for **4** states in 3 flip-flops it gives `1680 / 48 = 35`, but a few assignments are left unchanged by a swap of two bits, and there are 38 groups; §8.) The wrong answers: 20160 (counting every assignment) and 3360 (dividing by 6 only).

*Review:* §8.
</details>

<details>
<summary><b>Q15 · Assignments of the 0110 detector: cost and one-hot</b></summary>

**Answer: A, D.**

I minimised `D1`, `D0` and `Z` for all 24 assignments of the 0110 detector (the same experiment as the 1101 detector of §8). The costs run from **4 terms and 8 literals** to 6 terms and 12 literals (the largest literal count is 13, with 5 terms). (A) is true: the cheapest are the Gray-cycle assignments `S0 S1 S2 S3 = 00 01 11 10` and `00 10 11 01`. (B) is false: the natural binary order costs 5 terms and 12 literals. (C) is false: the one-hot version, even with the 12 unused codes as don't-cares, costs **5 terms and 10 literals**, more terms than the best 2-flip-flop assignment (4). (D) is true: in one-hot one flip-flop falls and one rises on every arrow between different states; the six such arrows of this machine all change exactly two bits. I also re-minimised every function by a brute-force search over all implicants and got the same costs, so the numbers do not depend on the minimiser.

*Review:* §8.
</details>

<details>
<summary><b>Q16 · The pair construction: Mealy to Moore</b></summary>

**Answer: 6.**

Every state of the Mealy machine is entered with output 0 on some arrow and with output 1 on another: `A` is entered on `A -0/0→ A` and on `B -0/1→ A`; `B` on `A -1/0→ B` and on `C -0/1→ B`; `C` on `B -1/0→ C` and on `C -1/1→ C`. So the reachable pairs are `(A, 0)`, `(B, 0)`, `(A, 1)`, `(C, 0)`, `(B, 1)` and `(C, 1)`, **6** states, the largest possible number, `3 × 2` (states times output values). The Moore machine cannot be reduced: its six states are pairwise distinguishable (I built it, minimised it, and checked that its outputs are the Mealy outputs one cycle later on all inputs of 12 bits). The wrong answers: 3 (the Mealy count) and 4 or 5 (counting only some of the pairs).

*Review:* §11.
</details>

<details>
<summary><b>Q17 · Where an unused state goes in a counter with enable</b></summary>

**Answer: B.**

Evaluate the equations in `Q1 Q0 = 11`: `D1 = Q0 X + Q1 X' = X + X' = 1` and `D0 = Q1' Q0' X + Q0 X' + Q1 Q0 = 0 + X' + 1 = 1`. The next state is `11` **whatever `X` is**: the circuit is **locked up** in `11` (and `Z = Q1 = 1` for ever); only a reset can free it. The equations are correct on the three used states (I ran all six rows), so the counter works from reset, but the unused row was filled in the worst way. (C) is what the equations of the Quine–McCluskey minimiser do for the same counter (5 terms, 10 literals): they hold in `11` while `X = 0` and leave to `10` at the first `X = 1`, so there is no lock-up. (A) and (D) are the two other ways an unused state can behave. The lesson of §9: after minimising with don't-cares, **always evaluate the unused rows**.

*Review:* §9.
</details>

<details>
<summary><b>Q18 · The width of a Mealy output pulse from the delays</b></summary>

**Answer: 22.**

The pulse is the cycle in which `Q1 = 1` and `X = 1`: the third input bit `1` of the first match `1 0 1`, followed by another `1`. It **starts** when `X` rises, 6 ns after the edge that opens the cycle, plus the gate delay: `6 + 2 = 8 ns` after that edge. It **ends** when the state changes at the edge that closes the cycle: `Q1` falls `3 ns` after the edge and the gate adds 2 ns, `3 + 2 = 5 ns` after it (the next input bit is again 1, so `X` itself does not fall first). The width is `25 - 8 + 5 =` **22 ns**: `T - x_d + t_cq`, in which the gate delay cancels. I simulated the circuit: the pulse runs from 68 to 90 ns. The Moore detector's pulse, by contrast, is a full 25 ns. The wrong answers: 25 (a full period) and 19 (`T - x_d`: forgetting that the pulse lasts `t_cq` into the next cycle).

*Review:* §12.
</details>

<details>
<summary><b>Q19 · Glitches: Mealy, Moore and registered outputs</b></summary>

**Answer: A, C.**

(A) is true: the Mealy output passes the glitch of `X` (figure 15a: a 2 ns glitch gives a 2 ns false 1), but the flip-flops sample `X` only at the clock edge, so the state sequence is unchanged. (B) is false: a Moore output decoded from several state bits can glitch when the bits change at slightly different times (figure 15b: a 1 ns pulse in the simulation); only an output taken from one flip-flop is free of this. (C) is true: the flip-flop samples the Mealy output at the clock edge, so it passes only what is settled then, and the result is one cycle later (I simulated both). (D) is false: the Mealy pulse starts when the input arrives and ends at a clock edge, so its width is `T - x_d + t_cq`, not `T` (18 ns against 20 ns in the note's example).

*Review:* §12.
</details>

<details>
<summary><b>Q20 · A serial 2's complementer on a byte</b></summary>

**Answer: 212.**

The rule, read from the **least significant** bit: **copy the bits up to and including the first 1, then invert every later bit**. The input `0 0 1 1 0 1 0 0` (LSB first) is the number `00101100 = 44`. The bits up to and including the first 1 are `0 0 1` (copied); the remaining five bits `1 0 1 0 0` are inverted to `0 1 0 1 1`. The output is `0 0 1 0 1 0 1 1` (LSB first), which is `11010100` with the most significant bit first: `128 + 64 + 16 + 4 =` **212 = 256 - 44**. I checked the 2-state machine on all 256 bytes. The wrong answers: 44 (no change), 211 (the 1's complement, `255 - 44`) and 43 (reading the output bits in the wrong order, first bit as the most significant).

*Review:* §10.
</details>
