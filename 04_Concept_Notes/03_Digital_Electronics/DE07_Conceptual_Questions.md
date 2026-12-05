# Digital Day 7 — 20 Conceptual Questions (Latches and Flip-Flops)

**Companion to:** `DE07_Latches_and_Flip_Flops.md` (read §1–§13 first)
**Time:** 40 minutes, pencil and paper. No calculator is needed: every number works out by hand. **Draw the circuit or the waveform for every question that describes one.**
**Format:** GATE style. Each question tests **one idea**, and the wrong options are the mistakes students actually make.

| Type | How it works | Self-score |
|---|---|---|
| **MCQ** | exactly one correct option | 1 mark if right |
| **MSQ** | one or more correct options; **no partial credit** | 1 mark only if your set is exactly right |
| **NAT** | type a number, no options | 1 mark if right |

Unless a question says otherwise, `Q⁺` is the next state, a **latch** is level-sensitive (transparent while its enable is active), a **flip-flop** changes its output only just after its active clock edge, the inputs of a flip-flop are read **just before** that edge, all gates of a circuit have the same delay, and a prime or a bubble on an input (`S'`, `R'`, `PRE'`, `CLR'`) means **active low**.

Every answer is re-checked by `tools/verify_de07.py`: the latches and flip-flops as gate-level netlists run in an event-driven simulator with feedback (transport and inertial delay models), the characteristic and excitation tables and all flip-flop conversions on every input, the race-around and ones-catching behaviour by simulation, the counting questions by enumeration or exhaustive search, and the past-year variant by simulating its circuit. The key below is parsed from this file and compared with those recomputed answers. Each answer was also derived by hand.

## What is in the set

| # | Type | Concept | Level | Review in the D7 note |
|---|---|---|---|---|
| 1 | MSQ | The NOR latch: set, `S = R = 1` and its release | Easy | §2 |
| 2 | MCQ | A NAND latch run that ends with a simultaneous release | Medium | §3.1, §2.3 |
| 3 | NAT | A ring of five inverters | Easy | §1.3 |
| 4 | NAT | Debouncing a bouncing switch | Easy | §3.2 |
| 5 | NAT | Counting the changes of a D latch output | Medium | §4.3 |
| 6 | MSQ | The hazard of the fed-back multiplexer latch | Hard | §5 |
| 7 | MSQ | Characteristic equations | Easy | §7.1 |
| 8 | NAT | Don't-cares in the excitation tables | Easy | §8 |
| 9 | MCQ | A JK flip-flop with `J = K = Q'` | Medium | §7.1 |
| 10 | NAT | A JK flip-flop on eight clock edges | Easy | §7.1 |
| 11 | MSQ | Statements about excitation tables | Medium | §8 |
| 12 | MSQ | Level against edge | Medium | §4.2, §6, §11, §12 |
| 13 | NAT | The toggle count of the race-around condition | Easy | §10 |
| 14 | MCQ | "Ones catching" in a master-slave JK flip-flop | Hard | §11.3 |
| 15 | MSQ | Which devices can race around | Medium | §10, §11, §12.2 |
| 16 | MSQ | A D flip-flop with `D = Q'` and a 30 % duty-cycle clock | Medium | §12.2 |
| 17 | MCQ | An SR flip-flop used as a JK flip-flop | Medium | §9 |
| 18 | NAT | The size of the XOR of a D flip-flop used as a T flip-flop | Hard | §9 |
| 19 | NAT | Asynchronous preset and clear mixed with clock edges | Medium | §13 |
| 20 | MCQ | A variant of 2022 Q43 with the MSB of the counter | Medium | §14 |

---

## Part A: The bistable loop and the latches

### Q1 · MSQ
A latch is built from two cross-coupled NOR gates, `Q = (R + Q')'` and `Q' = (S + Q)'`. Which statements are correct?

- (A) `S = 1, R = 0` sets the latch (`Q = 1`) whatever its old state
- (B) `S = R = 1` makes both outputs 0
- (C) If `S` and `R` are both 1 and then both return to 0 at exactly the same instant, the latch always ends with `Q = 0`
- (D) If `S` and `R` are both 1 and then `S` falls to 0 first and `R` falls to 0 some time later, the latch ends with `Q = 0`

### Q2 · MCQ
An `S'R'` latch made of two cross-coupled NAND gates starts with `Q = 0`. The input pairs `(S', R')` = `11, 01, 11, 10, 11, 00, 11` are applied one after the other, each held long enough for the outputs to settle. After the **last** pair the latch

- (A) has `Q = 0` and `Q' = 1`
- (B) has `Q = 1` and `Q' = 0`
- (C) ends in a state that **cannot be predicted from the inputs**: it depends on which gate is faster, and with two equal gates the outputs oscillate
- (D) holds `Q = Q' = 1`

### Q3 · NAT
Five identical inverters, each with a propagation delay of 100 ps, are connected in a ring (the output of the fifth drives the input of the first). The frequency of the oscillation, in GHz, is ______.

### Q4 · NAT
A single-pole **double-throw** switch drives an `S'R'` NAND latch: each contact has a pull-up resistor and the pole is grounded, so the contact that the pole touches gives 0. The pole moves from the `R'` contact to the `S'` contact and `S'` **bounces**: it goes `1 → 0 → 1 → 0 → 1 → 0 → 1 → 0` (seven transitions) before it settles at 0, while `R'` stays at 1. The gate delay is much shorter than the bounce pulses. The number of transitions of the output `Q` is ______.

### Q5 · NAT
A D latch (transparent while `E = 1`) starts with `Q = 0` and `D = 0`. `E` is high for `0 ≤ t < 10` ms and for `20 ≤ t < 30` ms and low otherwise. `D` **toggles** (changes to the opposite value) at `t = 2, 4, 6, 12, 15, 18, 24` and `26` ms. The number of times `Q` changes value is ______.

### Q6 · MSQ
A D latch is built as the multiplexer `Q = E·D + E'·Q` (two AND gates, one inverter, one OR gate; `Q` is fed back), with unequal gate delays. Which statements are correct?

- (A) With `D = Q = 1`, a falling `E` can make the latch lose the stored 1
- (B) Adding the product term `D·Q` removes the hazard without changing the function of the latch
- (C) The four-NAND D latch (`S' = (D·E)'`, `R' = (E·S')'`) has the same hazard
- (D) The same hazard exists with `D = Q = 0`

---

## Part B: Flip-flop types, tables and equations

### Q7 · MSQ
Which of the following are correct **characteristic equations** (valid for every allowed input)?

- (A) JK flip-flop: `Q⁺ = J·Q' + K'·Q`
- (B) T flip-flop: `Q⁺ = T ⊕ Q`
- (C) SR flip-flop: `Q⁺ = S + R'·Q`, with `S·R = 0`
- (D) SR flip-flop: `Q⁺ = S + R·Q`, with `S·R = 0`

### Q8 · NAT
The excitation tables of the SR, JK, D and T flip-flops each have four rows (the transitions `0 → 0`, `0 → 1`, `1 → 0`, `1 → 1`). The total number of **don't-care** (`X`) entries in the four tables together is ______.

### Q9 · MCQ
A rising-edge JK flip-flop has both `J` and `K` connected to its own `Q'` output. Its initial value is not known. After several clock edges the output

- (A) toggles at every clock edge
- (B) is 0 after the first edge and stays 0
- (C) is 1 after the first edge and stays 1
- (D) keeps its initial value

### Q10 · NAT
A rising-edge JK flip-flop starts with `Q = 0`. The inputs `(J, K)` at eight successive rising edges are `10, 11, 11, 00, 01, 11, 10, 11`. Reading `Q` once after each edge, the number of these eight values that are equal to 1 is ______.

### Q11 · MSQ
Which statements about excitation tables are correct?

- (A) T flip-flop: the input needed for the transition `Q → Q⁺` is `T = Q ⊕ Q⁺`
- (B) D flip-flop: the input needed is `D = Q⁺`
- (C) JK flip-flop, transition `1 → 0`: `K = 1` and `J` is a don't-care
- (D) SR flip-flop, transition `1 → 1`: `S = 1` and `R = 0` are both required

---

## Part C: Level against edge, race-around and master-slave

### Q12 · MSQ
Which statements are correct?

- (A) A D latch passes every change of `D` to `Q` while `E = 1`
- (B) A positive-edge-triggered D flip-flop changes its output only just after rising clock edges
- (C) In a master-slave D flip-flop the master and the slave latches are enabled by the same clock level
- (D) A short glitch on `D` while the clock is high changes the output of a positive-edge-triggered D flip-flop

### Q13 · NAT
A level-triggered JK latch with `J = K = 1` has a propagation delay of 12 ns round its feedback loop and receives a clock pulse 100 ns wide. With the standard model (one toggle per loop delay), the number of times `Q` toggles during the pulse is ______.

### Q14 · MCQ
A master-slave JK flip-flop has `Q = 0`. `J = K = 0` when the clock rises and when it falls. While the clock is high, `J` has a 3 ns positive pulse, and later in the same high phase `K` has a 2 ns positive pulse. After the falling edge of the clock

- (A) `Q = 0`, because `J = K = 0` at the falling edge
- (B) `Q = 1`: the master caught the pulse on `J`, and the later pulse on `K` could not clear it
- (C) `Q = 0`: the pulse on `K` cancels the pulse on `J`
- (D) `Q` is undefined: the flip-flop oscillates

### Q15 · MSQ
Which of the following can show the **race-around** condition (several toggles in one clock pulse) with `J = K = 1`, or `T = 1`, when the clock pulse is very wide?

- (A) a level-triggered JK latch
- (B) a positive-edge-triggered JK flip-flop
- (C) a master-slave JK flip-flop
- (D) a level-triggered T latch

---

## Part D: Edge-triggered flip-flops, conversions, asynchronous inputs and a past-year variant

### Q16 · MSQ
A positive-edge-triggered D flip-flop has its `D` input connected to its own `Q'` output. A 1 MHz clock with a **30 % duty cycle** is applied. Which statements are correct?

- (A) The output `Q` has a frequency of 500 kHz
- (B) The duty cycle of `Q` is 50 %
- (C) The output `Q` has a frequency of 1 MHz
- (D) The duty cycle of `Q` is 30 %

### Q17 · MCQ
An SR flip-flop (the input `S R = 11` is not allowed) is to be used as a JK flip-flop. Which connection works for **every** `J`, `K` and `Q`?

- (A) `S = J·Q`, `R = K·Q'`
- (B) `S = J·Q'`, `R = K·Q`
- (C) `S = J + Q'`, `R = K + Q`
- (D) `S = J'·Q'`, `R = K'·Q`

### Q18 · NAT
A D flip-flop is used as a T flip-flop by feeding `D = T ⊕ Q`. The XOR of the two signals `T` and `Q` is to be built from **2-input NAND gates only**, with `T` and `Q` as the only available signals (no complemented inputs, no constants). The minimum number of NAND gates is ______.

### Q19 · NAT
A positive-edge-triggered D flip-flop has active-low asynchronous inputs `PRE'` and `CLR'` (both high when not in use). Initially `Q = 0`, `D = 0` and `CLK = 0`. The following events occur in this order:

1. `D` becomes 1, then `CLK` rises.
2. `CLK` falls, then `CLR'` goes low for a while and returns high.
3. `CLK` rises (`D` is still 1).
4. `D` falls to 0 while `CLK` is high.
5. `PRE'` goes low for a while and returns high.
6. `CLK` falls and then rises (`D` is still 0).

The number of times `Q` changes value during the six events is ______.

### Q20 · MCQ
In the circuit of 2022 Q43 (§14 of the note: a 2-bit binary counter and a positive-edge JK flip-flop on the same clock), the **MSB** of the counter, instead of the LSB, drives **both `J` and `K`** of the flip-flop. The clock frequency is `f₀` and its duty cycle is 25 %. For the signal at the `Q` output of the flip-flop:

- (A) frequency is `f₀/4` and duty cycle is 50 %
- (B) frequency is `f₀/4` and duty cycle is 25 %
- (C) frequency is `f₀/2` and duty cycle is 50 %
- (D) frequency is `f₀` and duty cycle is 25 %

---

## Score yourself

<details>
<summary><b>Answer key (open after you finish all 20)</b></summary>

| Q | Answer | Q | Answer |
|---|---|---|---|
| 1 | A, B, D | 11 | A, B, C |
| 2 | C | 12 | A, B |
| 3 | 1 (range 0.99 to 1.01) | 13 | 8 (range 8 to 8) |
| 4 | 1 (range 1 to 1) | 14 | B |
| 5 | 6 (range 6 to 6) | 15 | A, D |
| 6 | A, B | 16 | A, B |
| 7 | A, B, C | 17 | B |
| 8 | 6 (range 6 to 6) | 18 | 4 (range 4 to 4) |
| 9 | C | 19 | 4 (range 4 to 4) |
| 10 | 5 (range 5 to 5) | 20 | B |

**How to read your score**

| Score | What to do |
|---|---|
| 17–20 | You are ready for D8 (timing analysis). |
| 13–16 | Re-read the "Review" section for each question you missed, then redo only those questions tomorrow. |
| 12 or less | Re-read §1–§13 of the D7 note, redo the practice problems P1–P6 and the two past-year questions with the solution covered, then retake this set after 24 hours. |

Keep a note of **why** each miss happened: a latch-behaviour slip (transparency, the release race, active-low inputs), a table slip (the characteristic equation, a don't-care, which input to apply for a transition), a timing slip (level against edge, race-around, ones catching, the duty cycle) or a counting slip (toggles, output transitions, gate counts). Those are four different fixes.

</details>

## Solutions

<details>
<summary><b>Q1 · The NOR latch: set, S = R = 1 and its release</b></summary>

**Answer: A, B, D.**

(A) is true: `S = 1` forces `Q' = 0`, and with `R = 0` the other gate makes `Q = 1`, from either old state (I checked both). (B) is true: a NOR gate with an input at 1 outputs 0, so `S = R = 1` gives `Q = Q' = 0`. (C) is false: when both inputs return to 0 at the same instant both gates see `(0, 0)` and both outputs try to rise; with two equal gates they **oscillate** and never settle, and with unequal delays the **faster gate wins**, so the end state depends on which gate is faster and can be either `Q = 1` or `Q = 0`. (D) is true: if `S` falls first the latch spends the interval with `S R = 01` and **resets**, and when `R` falls it holds `Q = 0`; the input that stays at 1 longer wins.

*Review:* §2.
</details>

<details>
<summary><b>Q2 · A NAND latch run that ends with a simultaneous release</b></summary>

**Answer: C.**

The first five pairs give `Q = 0, 1, 1, 0, 0`: `11` holds `Q = 0`, `01` (`S' = 0`) sets, `11` holds, `10` (`R' = 0`) resets, `11` holds. The sixth pair `00` forces `Q = Q' = 1`, which is not a valid pair. The last pair `11` releases **both** inputs at the same instant: both gates now see `(1, 1)` on the inputs and both outputs try to fall. With equal gate delays the outputs **oscillate**; with unequal delays the **faster gate's output falls first** and holds the other at 1 (I simulated both orders: `Q = 0` if the `Q` gate is faster, `Q = 1` if the `Q'` gate is faster). So the final state depends on the delays, not on the inputs: (C). (A) and (B) each happen for one assignment of delays only; (D) is not a state the latch can hold: with `S' = R' = 1` each gate is an inverter of the other gate's output, so `Q = Q' = 1` is not self-consistent.

*Review:* §3.1, §2.3.
</details>

<details>
<summary><b>Q3 · A ring of five inverters</b></summary>

**Answer: 1.**

A transition needs `n·t = 5 × 100 ps = 500 ps` to go once round the ring, and after one trip the loop has inverted the signal (the ring is odd), so a second trip is needed to return to the starting value: the period is `2·n·t = 1 ns` and the frequency is **1 GHz**. The usual wrong answers are 2 GHz (`1/(n·t)`, one trip) and 5 GHz (`1/(2t)`). I simulated rings of three and five gates and got periods of `2·n·t` (0.6 ns and 1.0 ns for 0.1 ns gates); a ring of an even number of inverters does not oscillate at all.

*Review:* §1.3.
</details>

<details>
<summary><b>Q4 · Debouncing a bouncing switch</b></summary>

**Answer: 1.**

Only the **first** touch of `S'` matters: the first `S' = 0` sets the latch (`Q`: 0 → 1). Every later bounce either repeats `S' R' = 01` (set again: no change) or gives `S' R' = 11` (hold). `R'` stays at 1 the whole time, so `Q` cannot be reset. The raw `S'` line makes **7** transitions (I simulated it), the output **one**. This works only because the switch has both contacts and the pole does not bounce back to `R'`; with a single contact the latch would have no hold state while the pole is in flight.

*Review:* §3.2.
</details>

<details>
<summary><b>Q5 · Counting the changes of a D latch output</b></summary>

**Answer: 6.**

`D` is 1 during `[2, 4)`, `[6, 12)`, `[15, 18)` and `[24, 26)` and 0 otherwise. While the latch is open in `[0, 10)`, `Q` follows `D`: it changes at 2 (to 1), 4 (to 0) and 6 (to 1), three changes. The latch closes at 10 with `Q = 1` and **holds**: the changes of `D` at 12, 15 and 18 never reach `Q`. At 20 the latch **opens** and `Q` takes the value `D` has at that instant, which is 0 (`D` fell at 18): a fourth change. Then `Q` follows `D` at 24 (to 1) and 26 (to 0): six changes in all. A positive-edge-triggered D flip-flop clocked by `E` would look at `D` only at the rising edge at 20 ms (`D = 0`) and never change (verified). Wrong answers: 5 (forgetting the jump at 20) and 8 (counting all the changes of `D`).

*Review:* §4.3.
</details>

<details>
<summary><b>Q6 · The hazard of the fed-back multiplexer latch</b></summary>

**Answer: A, B.**

(A) is true: with `D = Q = 1` the cell `E = 1` lies in the loop `E·D` and the cell `E = 0` in the loop `E'·Q`, and no loop covers both, so a falling `E` makes `E·D` fall before `E'·Q` rises; the OR output dips and, since `Q` is fed back, the dip can erase the stored 1 or circulate. I simulated 64 combinations of delays (each gate 1 to 4 units): in the transport model **54 oscillated and 10 lost the 1**; in the inertial model 24 were clean, 6 glitched and recovered, 30 lost the 1 and 4 oscillated (the 1 is disturbed exactly when the inverter delay is at least the OR delay). (B) is true: the consensus term `D·Q` is 1 throughout the change, so `Q` never moved in **64 of 64** combinations, in both models, and the function is unchanged (the Earle latch). (C) is false: the four-NAND latch was **never** disturbed (0 of 1024 runs): when `E` falls each of its two enable gates makes at most one transition, from 0 up to 1, and a NAND latch holds when both inputs are 1 (in a model without clock skew). (D) is false: with `D = Q = 0` both product terms are 0 throughout, so there is nothing to glitch.

*Review:* §5.
</details>

<details>
<summary><b>Q7 · Characteristic equations</b></summary>

**Answer: A, B, C.**

(A), (B) and (C) reproduce their characteristic tables on every row (I checked all 8 rows of the JK flip-flop, all 4 of the T flip-flop and all allowed inputs of the SR flip-flop). (D) is wrong because of the bar: with `S R = 01` (reset) and `Q = 1` it gives `Q⁺ = 1`, but a reset must give `Q⁺ = 0`. The latch keeps its old value only when `R = 0`, so the term is `R'·Q`.

*Review:* §7.1.
</details>

<details>
<summary><b>Q8 · Don't-cares in the excitation tables</b></summary>

**Answer: 6.**

SR: `0 → 0` is `S R = 0 X`, `1 → 1` is `X 0`, so **2**. JK: `0 X`, `1 X`, `X 1`, `X 0`, so **4**. D (`D = Q⁺`) and T (`T = Q ⊕ Q⁺`) have none. Total `2 + 4 = 6`. (Counting the forbidden pair `S R = 11` as a don't-care row is a different thing: it is an input *combination*, not an entry of the table.)

*Review:* §8.
</details>

<details>
<summary><b>Q9 · A JK flip-flop with J = K = Q'</b></summary>

**Answer: C.**

`Q⁺ = J·Q' + K'·Q` with `J = K = Q'` gives `Q⁺ = Q'·Q' + Q·Q = Q' + Q = 1`. From `Q = 0` the flip-flop sees `J = K = 1` and toggles to 1; from `Q = 1` it sees `J = K = 0` and holds. So after the first edge `Q = 1` and it stays 1: (C). (A) would need `J = K = 1` all the time, (B) is the opposite of what happens and (D) is true only if the initial value was already 1. I checked six edges from both initial values.

*Review:* §7.1.
</details>

<details>
<summary><b>Q10 · A JK flip-flop on eight clock edges</b></summary>

**Answer: 5.**

`10` sets: `Q = 1`. `11` toggles: 0. `11` toggles: 1. `00` holds: 1. `01` resets: 0. `11` toggles: 1. `10` sets: 1 (already 1). `11` toggles: 0. The sequence is `1, 0, 1, 1, 0, 1, 1, 0`, which contains **five** ones. I checked it with the characteristic equation and with a gate-level flip-flop; they agree.

*Review:* §7.1.
</details>

<details>
<summary><b>Q11 · Statements about excitation tables</b></summary>

**Answer: A, B, C.**

(A) is true: a T flip-flop must toggle exactly when the state changes, `T = Q ⊕ Q⁺`. (B) is true: `Q⁺ = D`, so `D = Q⁺`. (C) is true: to go from 1 to 0 apply reset (`J K = 01`) or toggle (`11`), so `K = 1` and `J` is free (`X 1`). (D) is false: to stay at 1 apply hold (`00`) or set (`10`), so `R = 0` is required but `S` is a **don't-care** (`X 0`).

*Review:* §8.
</details>

<details>
<summary><b>Q12 · Level against edge</b></summary>

**Answer: A, B.**

(A) is true: a latch is **transparent** while its enable is active, so every change (and every glitch) of `D` reaches `Q`. (B) is true: I checked a positive-edge D flip-flop over 360 rising edges: `Q` equalled the value of `D` just before the edge and never changed except just after a rising edge. (C) is false: the two latches are enabled by **opposite** levels (master while the clock is low, slave while it is high), so they are never open together (checked: the enables are `(1, 0)` or `(0, 1)`, never `(1, 1)`). (D) is false: after the rising edge the master (or the locked-out gates of the six-NAND flip-flop) no longer sees `D`, and I checked that a 3-unit glitch on `D` while the clock is high changes nothing at `Q`.

*Review:* §4.2, §6, §11.1, §12.1.
</details>

<details>
<summary><b>Q13 · The toggle count of the race-around condition</b></summary>

**Answer: 8.**

With one toggle per loop delay the count is `⌊100 / 12⌋ = ⌊8.33⌋ =` **8** (a ninth toggle would need 108 ns). The count is even, so `Q` ends where it started. The usual wrong answers are 9 (rounding up) and 8.33 (not an integer).

*Review:* §10.
</details>

<details>
<summary><b>Q14 · "Ones catching" in a master-slave JK flip-flop</b></summary>

**Answer: B.**

The master is open during the **whole** high phase of the clock. The 3 ns pulse on `J` sets it (`J·Q'·CLK = 1`). The later pulse on `K` cannot clear it, because the master's reset input is `R' = (K·Q·CLK)'` and `Q`, taken from the **slave**, is still 0, so `R'` stays 1. At the falling edge the slave copies the master: **`Q = 1`**, although `J = K = 0` at both edges (I simulated exactly this: `Q = 0` until the falling edge, `Q = 1` after). (A) describes an **edge-triggered** JK flip-flop, which looks only at `J` and `K` at the active edge (I checked: it stays at 0 with the same waveforms). (C) forgets that the slave's `Q = 0` blocks the reset. (D) is not what happens.

*Review:* §11.3.
</details>

<details>
<summary><b>Q15 · Which devices can race around</b></summary>

**Answer: A, D.**

(A) is true: a level-triggered JK latch with `J = K = 1` toggles again and again while the clock is high (5 changes in a pulse of 10 gate delays). (B) is false: an edge-triggered JK flip-flop looks at its inputs only at the edge, so it toggles **once** per edge even with a 600-unit-wide clock pulse (checked). (C) is false: the master-slave flip-flop feeds back from the **slave**, which is frozen while the master is open, so it toggles once per clock. (D) is true: a T latch with `T = 1` is a gated D latch whose input is `T ⊕ Q = Q'`, and it toggles repeatedly while `E` is high (8 changes in 30 units).

*Review:* §10, §11.2, §12.2.
</details>

<details>
<summary><b>Q16 · A D flip-flop with D = Q' and a 30 % duty-cycle clock</b></summary>

**Answer: A, B.**

With `D = Q'` the flip-flop toggles at **every rising edge** (it takes the complement of its own output). `Q` therefore has a period of two clock periods: **500 kHz** (A). The toggles are one clock period apart, so `Q` is high for one clock period and low for one: a **50 %** duty cycle (B), whatever the duty cycle of the clock, because only the rising edges are used. (C) is the frequency of the clock and (D) is its duty cycle. I simulated a 1 MHz clock with 30 % duty: `Q` was 500 kHz with a 50 % duty cycle.

*Review:* §12.2.
</details>

<details>
<summary><b>Q17 · An SR flip-flop used as a JK flip-flop</b></summary>

**Answer: B.**

`S = J·Q'`, `R = K·Q`. For `J K = 00`: `S R = 00`, hold. For `01`: `S = 0`, `R = Q`, so a stored 1 is reset and a 0 is held. For `10`: `S = Q'`, `R = 0`, so a stored 0 is set and a 1 is held. For `11`: `S = Q'`, `R = Q`, exactly one of them is 1, so the forbidden `S R = 11` **never** occurs and the flip-flop **toggles**. (A) gives `S R = Q Q'` for `J K = 11`, which sets a stored 1 and resets a stored 0, so it **holds** instead of toggling. (C) makes `S = 1` whenever `Q = 0`, even for `J = 0`, and can produce `S R = 11`. (D) gives `S R = Q' Q` for `J K = 00`, which **toggles** the flip-flop instead of holding it. I checked all four options on every `(J, K, Q)`: only (B) gives the JK next state without the forbidden pair.

*Review:* §9.
</details>

<details>
<summary><b>Q18 · The size of the XOR of a D flip-flop used as a T flip-flop</b></summary>

**Answer: 4.**

The classic four-gate network is `g1 = (T·Q)'`, `g2 = (T·g1)' = (T·Q')'`, `g3 = (Q·g1)' = (Q·T')'` and `T ⊕ Q = (g2·g3)' = T·Q' + T'·Q`. I searched **all** networks of 1, 2 and 3 NAND gates (each gate taking any two earlier signals, or one signal twice, which is an inverter) and none gives the XOR, so **four** is the minimum. Using the flip-flop's `Q'` output or an XOR gate would change the question.

*Review:* §9.
</details>

<details>
<summary><b>Q19 · Asynchronous preset and clear mixed with clock edges</b></summary>

**Answer: 4.**

Event 1: the rising edge with `D = 1` sets `Q = 1` (change 1). Event 2: the pulse on `CLR'` forces `Q = 0` whatever the clock does (change 2). Event 3: the rising edge with `D = 1` sets `Q = 1` (change 3). Event 4: `D` falls while the clock is high: **no effect**, the flip-flop does not look at `D` between edges. Event 5: `PRE'` pulses low while `Q` is already 1: `Q` stays 1, **no change**. Event 6: the rising edge with `D = 0` resets `Q = 0` (change 4). The values of `Q` after the events are `1, 0, 1, 1, 1, 0`; four changes. The usual wrong answers are 5 (treating the preset pulse as a change) and 6 (every event).

*Review:* §13.
</details>

<details>
<summary><b>Q20 · A variant of 2022 Q43 with the MSB of the counter</b></summary>

**Answer: B.**

The counter runs `00 → 01 → 10 → 11 → 00`. The MSB is 1 before the two edges that leave `10` and `11`, so at those **two consecutive edges** the flip-flop (`J = K = MSB`) toggles and at the other two it holds. `Q` rises at the first of them and falls at the second: it is high for **one** clock period out of four, so the frequency is `f₀/4` and the duty cycle is `1/4 =` **25 %**. I simulated clock duty cycles of 25 % and 50 % and got `f₀/4` and 25 % both times. With the **LSB** (the real 2022 Q43) the flip-flop toggles at every second edge and the answer is (A), `f₀/4` and 50 %. Whichever bit is used, the 25 % duty cycle of the clock does not matter, because only the rising edges are used.

*Review:* §14.
</details>
