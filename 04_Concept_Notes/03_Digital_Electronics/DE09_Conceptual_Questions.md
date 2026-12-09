# Digital Day 9 — 20 Conceptual Questions (Counters and Shift Registers)

**Companion to:** `DE09_Counters_and_Shift_Registers.md` (read §1–§12 first)
**Time:** 40 minutes, pencil and paper. No calculator is needed: every number works out by hand. **Write the state sequence or draw a timeline for every question that describes a circuit.**
**Format:** GATE style. Each question tests **one idea**, and the wrong options are the mistakes students actually make.

| Type | How it works | Self-score |
|---|---|---|
| **MCQ** | exactly one correct option | 1 mark if right |
| **MSQ** | one or more correct options; **no partial credit** | 1 mark only if your set is exactly right |
| **NAT** | type a number, no options | 1 mark if right |

Unless a question says otherwise, the flip-flops of a ripple counter are toggle flip-flops that all have the same propagation delay `t_pd`, counters count up, `Q0` is the least significant bit and a state is written `Q_(n-1) … Q0`, `Q'` is the complement of `Q`, D, T and JK flip-flops are rising-edge triggered and ideal in setup and hold unless a time is given, and a frequency in MHz is `1000 / (period in ns)`.

Every answer is re-checked by `tools/verify_de09.py`: the ripple counters, the clear gates, the synchronous counters and the shift registers by simulating the circuit (an event-driven simulator of edge-triggered flip-flops with asynchronous clear and gates with delays); the next-state questions by iterating the equations over every state; the ring, Johnson and LFSR questions by computing the whole state graph. The key below is parsed from this file and compared with those recomputed answers. Each answer was also derived by hand.

## What is in the set

| # | Type | Concept | Level | Review in the D9 note |
|---|---|---|---|---|
| 1 | NAT | The output frequency of the last stage of a 7-stage ripple counter | Easy | §1, §2 |
| 2 | MSQ | Which wirings of toggle flip-flops count down | Medium | §2 |
| 3 | MCQ | The wrong counts of a ripple counter going from `0011` to `0100` | Medium | §3 |
| 4 | NAT | The highest clock frequency of a 6-stage ripple counter read with a strobe | Medium | §3 |
| 5 | MSQ | A MOD-10 counter from an asynchronous clear: glitch, stable counts, gate | Medium | §4 |
| 6 | NAT | BCD against binary: the extra flip-flops for 0 to 999 | Easy | §1, §7 |
| 7 | MCQ | The toggle input of the top stage of a synchronous down counter | Easy | §5, §6 |
| 8 | NAT | The clock limit of a synchronous counter with an AND chain | Medium | §5 |
| 9 | MCQ | The state sequence of two T flip-flops with OR logic, from an unused state | Medium | §6 |
| 10 | MSQ | Excitation forms of the synchronous binary up counter | Medium | §5 |
| 11 | NAT | A cascade of MOD-12, MOD-5 and MOD-8 counters | Easy | §7 |
| 12 | MCQ | Synchronous clear: which state must be decoded for MOD-12 | Medium | §6, §12 |
| 13 | NAT | A byte through a PISO and a SIPO register: clock edges | Medium | §8 |
| 14 | NAT | A 32-stage delay line | Easy | §8 |
| 15 | MCQ | A universal shift register through four operations | Medium | §8 |
| 16 | MSQ | Ring counters against Johnson counters | Medium | §9, §10 |
| 17 | NAT | A Johnson counter that powers up in an unused state | Hard | §10 |
| 18 | NAT | A ring made with a NOR gate: how many states, what frequency | Hard | §9, §13 |
| 19 | MSQ | A 5-bit maximal LFSR: period, balance, runs and the XNOR variant | Medium | §11 |
| 20 | NAT | The number of clocks from `1111` to `0001` in a 4-bit LFSR | Hard | §11, §13 |

---

## Part A: Ripple counters and MOD-N counters

### Q1 · NAT
A binary ripple counter is a chain of seven toggle flip-flops. The clock, 3.2 MHz, goes to the clock input of the first flip-flop, and each later flip-flop is clocked by the output of the one before it. The frequency at the output of the **seventh** flip-flop, in kHz, is ______.

### Q2 · MSQ
Toggle flip-flops are chained so that the first is clocked by the input clock and every later one by an output of the stage before it. Which of the following wirings make a binary **down** counter?

- (A) Falling-edge flip-flops, each clocked from the `Q` output of the previous stage
- (B) Rising-edge flip-flops, each clocked from the `Q'` output of the previous stage
- (C) Falling-edge flip-flops, each clocked from the `Q'` output of the previous stage
- (D) Rising-edge flip-flops, each clocked from the `Q` output of the previous stage

### Q3 · MCQ
A 4-bit binary up counter is made of falling-edge toggle flip-flops, each clocked from the `Q` of the one before, and every flip-flop has the same propagation delay. The outputs show `Q3 Q2 Q1 Q0 = 0011` and a clock pulse arrives. Which sequence of output states is seen after the pulse, ending with the new count?

- (A) `0100` directly, with no other state in between
- (B) `0010`, then `0000`, then `0100`
- (C) `0111`, then `0100`
- (D) `0010`, then `0001`, then `0100`

### Q4 · NAT
A 6-bit ripple counter has flip-flops with a propagation delay of 10 ns each. Its outputs are read with a strobe pulse 20 ns wide, which must fit in the clock period after the outputs have settled. The highest clock frequency at which the counter can be read reliably, in MHz, is ______.

### Q5 · MSQ
A MOD-10 counter is made from a 4-bit binary ripple counter and an AND gate. As soon as the gate output is 1 it clears all the flip-flops through their asynchronous clear inputs (active high). The gate decodes the first count that must not stay. Which statements are correct?

- (A) The state `1010` appears at the outputs for a very short time in every cycle
- (B) The counts that stay on the outputs for a whole clock period are 0 to 9
- (C) The gate needs four inputs
- (D) The clear pulse lasts as long as one clock period

### Q6 · NAT
A counter has to count from 0 to 999. A natural binary counter needs a certain number of flip-flops. A three-digit BCD counter (three decade counters in cascade, four flip-flops each) needs this many flip-flops **more**: ______.

---

## Part B: Synchronous counters

### Q7 · MCQ
A 4-bit synchronous counter uses toggle flip-flops with `T0 = 1`, `T1 = Q0'` and `T2 = Q1'·Q0'`. Which expression for `T3` makes it count **down** (`15, 14, …, 1, 0, 15, …`)?

- (A) `Q2·Q1·Q0`
- (B) `Q2'·Q1'·Q0'`
- (C) `Q2' + Q1' + Q0'`
- (D) `Q2 + Q1 + Q0`

### Q8 · NAT
A 5-bit synchronous binary counter uses toggle flip-flops with `t_cq = 12 ns` and `t_su = 4 ns`. The toggle input of each stage is the AND of all the lower outputs, built as a **chain** of two-input AND gates (`T2 = Q0·Q1`, `T3 = T2·Q2`, `T4 = T3·Q3`), each with a delay of 8 ns; `T1 = Q0` needs no gate. The highest clock frequency, in MHz, is ______.

### Q9 · MCQ
Two T flip-flops `Q1` and `Q0` share one clock and have `T1 = Q1 + Q0` and `T0 = Q1'`. A state is written `Q1 Q0`. The circuit starts in `11`. Which sequence of states, from the start through the next four clock pulses, is correct?

- (A) `11 → 01 → 10 → 00 → 01`
- (B) `11 → 10 → 01 → 00 → 10`
- (C) `11 → 10 → 11 → 10 → 11`
- (D) `11 → 00 → 01 → 10 → 00`

### Q10 · MSQ
In a 4-bit synchronous binary **up** counter (`Q3` is the most significant bit) the flip-flops are driven as follows. Which statements are correct?

- (A) T flip-flop: `T2 = Q1·Q0`
- (B) D flip-flop: `D3 = Q3 ⊕ (Q2·Q1·Q0)`
- (C) JK flip-flop: `J2 = K2 = Q1 + Q0`
- (D) JK flip-flop: `J1 = K1 = Q0`

### Q11 · NAT
A 4.8 MHz clock drives a MOD-12 counter. The carry of each counter clocks the next one: a MOD-12 counter, then a MOD-5 counter, then a MOD-8 counter. The frequency at the output of the last counter, in kHz, is ______.

### Q12 · MCQ
A 4-bit binary counter has a **synchronous** clear: when the clear input is active, the next clock edge sets the counter to `0000`. A gate decodes one state of the counter and drives the clear input, to make a MOD-12 counter (states 0 to 11). Which state must the gate decode?

- (A) `1011`
- (B) `1100`
- (C) `1010`
- (D) `1101`

---

## Part C: Shift registers, ring counters and Johnson counters

### Q13 · NAT
An 8-bit PISO register and an 8-bit SIPO register share one clock. The serial output of the PISO is the serial input of the SIPO. A byte is loaded into the PISO in parallel at clock edge 1, and at every later edge the PISO shifts; the SIPO shifts at every edge. Counting the loading edge as edge 1, the SIPO holds the complete byte for the first time after edge number ______.

### Q14 · NAT
A delay line is a 32-stage serial-in serial-out shift register clocked at 4 MHz. A signal applied at its input appears at its output after a delay of ______ µs.

### Q15 · MCQ
A 4-bit universal shift register `Q3 Q2 Q1 Q0` has four modes: hold, parallel load, **shift left** (`Q0` receives `SL` and the old `Q3` is lost) and **shift right** (`Q3` receives `SR` and the old `Q0` is lost). It holds `1001`. At four successive clock edges it is made to (1) load `P3 P2 P1 P0 = 0110`, (2) shift left with `SL = 1`, (3) shift right with `SR = 1`, (4) hold. What does it hold after the fourth edge?

- (A) `1110`
- (B) `1101`
- (C) `0111`
- (D) `0110`

### Q16 · MSQ
Which statements about ring counters and Johnson (twisted-ring) counters made of `n` flip-flops are correct?

- (A) The main cycle of a 5-bit Johnson counter has 10 states
- (B) Every output of a ring counter is high for `1/n` of the time, and every output of a Johnson counter for `1/2` of the time
- (C) Decoding one state of an `n`-bit Johnson counter needs an `n`-input gate
- (D) Both a plain ring counter and a Johnson counter start by themselves from any state

### Q17 · NAT
A 5-bit Johnson counter (`Q4 Q3 Q2 Q1 Q0`: `D0 = Q4'`, and every other bit takes the value of the bit below it, `Q_i ← Q_(i-1)`) powers up in the state `01010`; the state at power-up is not controlled. The number of **different** states that it visits as the clock runs, counting `01010`, is ______.

---

## Part D: Self-starting rings and LFSRs

### Q18 · NAT
Three D flip-flops share a rising-edge clock of 20 kHz. `D1 = NOR(Q1, Q2, Q3)`, `D2 = Q1` and `D3 = Q2`. After a few clocks the circuit is in its steady cycle. The frequency of `Q3`, in kHz, is ______.

### Q19 · MSQ
A 5-bit LFSR has `Q4 ← Q2 ⊕ Q0`, every other bit moves one place to the right (`Q_i ← Q_(i+1)`), and the output is `Q0`. It starts from a non-zero state. Which statements are correct?

- (A) The output repeats every 31 clock pulses
- (B) In one period the output has 16 ones and 15 zeros
- (C) The output contains a run of five consecutive 0s
- (D) If the XOR is replaced by an XNOR, the all-ones state becomes a lock-up state and `00000` becomes a state of the 31-state cycle

### Q20 · NAT
A 4-bit LFSR has `Q3 ← Q3 ⊕ Q0` and every other bit moves one place to the right (`Q_i ← Q_(i+1)`). It starts in `Q3 Q2 Q1 Q0 = 1111`. The number of clock pulses after which it first holds `0001` is ______.

---

## Score yourself

<details>
<summary><b>Answer key (open after you finish all 20)</b></summary>

| Q | Answer | Q | Answer |
|---|---|---|---|
| 1 | 25 (range 24.99 to 25.01) | 11 | 10 (range 9.99 to 10.01) |
| 2 | C, D | 12 | A |
| 3 | B | 13 | 9 (range 9 to 9) |
| 4 | 12.5 (range 12.49 to 12.51) | 14 | 8 (range 7.99 to 8.01) |
| 5 | A, B | 15 | A |
| 6 | 2 (range 2 to 2) | 16 | A, B |
| 7 | B | 17 | 2 (range 2 to 2) |
| 8 | 25 (range 24.99 to 25.01) | 18 | 5 (range 4.99 to 5.01) |
| 9 | A | 19 | A, B, D |
| 10 | A, B, D | 20 | 11 (range 11 to 11) |

**How to read your score**

| Score | What to do |
|---|---|
| 17–20 | You are ready for D10 (finite state machines). |
| 13–16 | Re-read the "Review" section for each question you missed, then redo only those questions tomorrow. |
| 12 or less | Re-read §1–§12 of the D9 note, redo the practice problems P1–P6 and the seven past-year questions with the solution covered, then retake this set after 24 hours. |

Keep a note of **why** each miss happened: a counting slip (the modulus, "0 to M", `f / 2^(i+1)`, the number of flip-flops), a wiring slip (the direction, the edge polarity, `Q` against `Q'`), a timing slip (the settling, the strobe, a chain against look-ahead, the glitch), a design slip (the excitation, the unused states, an asynchronous against a synchronous clear), a shift-register slip (the clock counts, the direction, the bit that enters) or a feedback slip (a ring against a Johnson counter, self-starting, the states of a cycle, the taps and the lock-up of an LFSR). Those are six different habits, and each has its own cure in the note.

</details>

## Solutions

<details>
<summary><b>Q1 · The output frequency of the last stage of a 7-stage ripple counter</b></summary>

**Answer: 25.**

Every toggle flip-flop changes state once per active edge of its clock, so it **halves** the frequency of its clock. The first flip-flop is clocked by the 3.2 MHz clock, so its output runs at 1.6 MHz; each later stage halves again, and the seventh runs at `3.2 MHz / 2^7 = 3200 kHz / 128 = 25 kHz` (I measured the period of the last output of a 7-stage chain: 128 clock periods, with a 50 % duty cycle). The wrong answers: 50 kHz (`/ 2^6`, which forgets that the **first** flip-flop already halves the clock) and 457 kHz (`/ 7`, dividing by the number of stages instead of multiplying the divisions: the stages divide in **cascade**).

*Review:* §1, §2.
</details>

<details>
<summary><b>Q2 · Which wirings of toggle flip-flops count down</b></summary>

**Answer: C, D.**

The next stage must see an active edge **when the previous bit borrows** (goes 0 → 1) if the counter is to count down, and when it carries (goes 1 → 0) if it is to count up. (A) A falling edge of `Q` is the carry: **up**. (B) A rising edge of `Q'` happens when `Q` falls, again the carry: **up**. (C) A falling edge of `Q'` happens when `Q` **rises**, the borrow: **down**. (D) A rising edge of `Q` is the borrow: **down**. Change the edge or the output and the direction reverses; change both and it is the same. I simulated all four wirings from `000`: (A) and (B) count `0, 1, 2, …` and (C) and (D) count `0, 7, 6, …`.

*Review:* §2.
</details>

<details>
<summary><b>Q3 · The wrong counts of a ripple counter going from 0011 to 0100</b></summary>

**Answer: B.**

The staircase rule (§3): after a clock edge the outputs **clear the trailing 1s one at a time from the bottom, one `t_pd` each, and then set the next bit**. Here: `Q0` falls first (`0010`), its falling edge clocks stage 1, which falls a `t_pd` later (`0000`), and that falling edge clocks stage 2, which **rises** a `t_pd` later (`0100`); a rising output does not clock the next falling-edge stage, so the ripple ends. I simulated it with `t_pd = 10 ns`: `0010` at 10 ns, `0000` at 20 ns and `0100` at 30 ns. (A) is the count of an ideal counter whose bits change together, a synchronous counter. (C) and (D) show states that the ripple never produces: nothing sets `Q0` or `Q1` again before the count is finished.

*Review:* §3.
</details>

<details>
<summary><b>Q4 · The highest clock frequency of a 6-stage ripple counter read with a strobe</b></summary>

**Answer: 12.5.**

The longest ripple takes `n · t_pd = 6 × 10 = 60 ns` (after `011111 → 100000` or `111111 → 000000`), and the strobe needs 20 ns more once the outputs have settled: `T ≥ 60 + 20 = 80 ns`, so `f_max = 1000 / 80 =` **12.5 MHz** (Gate-O-Pedia's formula `1 / (n · t_pd + t_s)`; I checked the settling time `n · t_pd` by simulating a full count of a 4-stage counter). The wrong answers: 33.3 MHz (`1 / (10 + 20)`, one stage only) and 16.7 MHz (`1 / 60 ns`, no strobe).

*Review:* §3.
</details>

<details>
<summary><b>Q5 · A MOD-10 counter from an asynchronous clear</b></summary>

**Answer: A, B.**

The gate decodes `10 = 1010`. (A) is true: the state `1010` is seen, decoded and cleared, so it exists only for `t_dec + t_clr`, the delay of the gate plus the delay of the clear (10 ns with 5 ns + 5 ns, against a clock period of 400 ns in my simulation): a glitch. (B) is true: the counts `0 … 9` each last a whole clock period (I simulated every MOD-N from 2 to 15 and checked MOD-10: stable counts 0 to 9, one clear pulse per cycle). (C) is false: only the **1-bits** of `1010` are needed, `Q3` and `Q1`, a **two**-input AND; the first count in which both are 1 is 10 itself (clearing on `Q3` alone would give MOD-8 and on `Q1` alone MOD-2, so both are needed, but no more). (D) is false: the pulse is only as long as the delays in the clear loop, not a clock period.

*Review:* §4.
</details>

<details>
<summary><b>Q6 · BCD against binary: the extra flip-flops for 0 to 999</b></summary>

**Answer: 2.**

The counts 0 … 999 are 1000 states, and `2^10 = 1024 ≥ 1000 > 512 = 2^9`, so a binary counter needs **10** flip-flops. A BCD counter uses four flip-flops for each decimal digit, `3 × 4 = 12`, and leaves six of the sixteen states of every digit unused: `12 - 10 =` **2** more. What BCD buys is a decimal digit on each group of four lines, ready for a decoder and a display.

*Review:* §1, §7.
</details>

<details>
<summary><b>Q7 · The toggle input of the top stage of a synchronous down counter</b></summary>

**Answer: B.**

A down counter toggles bit `i` when **all the lower bits are 0** (the borrow), the pattern of the given `T1 = Q0'` and `T2 = Q1'·Q0'`: `T3 = Q2'·Q1'·Q0'`. (A) is the `T3` of the **up** counter. (C) is 1 in every state except `111`, so `Q3` would toggle at almost every clock. (D) is 1 in every state except `000`. I simulated all 16 states with each option: only (B) gives `15, 14, …, 0, 15`.

*Review:* §5, §6.
</details>

<details>
<summary><b>Q8 · The clock limit of a synchronous counter with an AND chain</b></summary>

**Answer: 25.**

The slowest toggle input is `T4`, at the end of a chain of three AND gates. It settles `t_cq + 3 × 8 = 12 + 24 = 36 ns` after an edge, and it must be there `t_su = 4 ns` before the next edge: `T ≥ 36 + 4 = 40 ns`, so `f_max = 1000 / 40 =` **25 MHz** (in general `t_cq + (n - 2) · t_and + t_su` for toggle flip-flops, §5). I simulated the counter: the last toggle input settles 36 ns after the edge; a clock period of 44 ns counts correctly and a period of 30 ns does not. The wrong answers: 41.7 MHz is the limit when each stage has **one wide AND** instead of a chain (`12 + 8 + 4 = 24 ns`), and 83.3 MHz (`1 / 12 ns`) ignores all the logic: a synchronous counter has no ripple, but its toggle logic is still on the path.

*Review:* §5.
</details>

<details>
<summary><b>Q9 · The state sequence of two T flip-flops with OR logic</b></summary>

**Answer: A.**

A T flip-flop toggles when `T = 1` and holds when `T = 0`. From `11`: `T1 = 1 + 1 = 1` and `T0 = Q1' = 0`, so only `Q1` toggles: `01`. From `01`: `T1 = 0 + 1 = 1` and `T0 = 1`, both toggle: `10`. From `10`: `T1 = 1` and `T0 = 0`: `00`. From `00`: `T1 = 0` and `T0 = 1`: `01`. The sequence is `11 → 01 → 10 → 00 → 01`: a MOD-3 counter (`00 → 01 → 10 → 00`) that the unused state `11` enters after one clock. (B) is (A) with the two bits written the wrong way round (`Q0 Q1`). (C) is what flip-flops that toggle when `T = 0` would do. (D) has the right cycle but the wrong first step (`11 → 00` instead of `11 → 01`). I iterated the equations and checked that the four options are four different sequences.

*Review:* §6.
</details>

<details>
<summary><b>Q10 · Excitation forms of the synchronous binary up counter</b></summary>

**Answer: A, B, D.**

An up counter toggles bit `i` when all the lower bits are 1 (§5), and the three flip-flops turn that condition `T` into their inputs differently. (A) is true: `T2 = Q1·Q0`. (B) is true: a D flip-flop needs `D = Q ⊕ T`, so `D3 = Q3 ⊕ Q2·Q1·Q0`. (D) is true: a JK flip-flop toggles when `J = K = 1`, so `J = K = T`, and `T1 = Q0`. (C) is false: `J2 = K2 = Q1 + Q0` is 1 when **either** lower bit is 1, so `Q2` would toggle at `0001`, `0010`, `0101`, … (I compared it with the up counter in all 16 states and it is wrong in 8 of them) instead of only when **both** are 1.

*Review:* §5.
</details>

<details>
<summary><b>Q11 · A cascade of MOD-12, MOD-5 and MOD-8 counters</b></summary>

**Answer: 10.**

In a cascade the carry of one counter clocks the next, so the moduli **multiply**: the last output repeats every `12 × 5 × 8 = 480` clock periods, and `4.8 MHz / 480 = 10 kHz`. Adding the moduli (`12 + 5 + 8 = 25`, giving 192 kHz) is the usual slip.

*Review:* §7.
</details>

<details>
<summary><b>Q12 · Synchronous clear: which state must be decoded for MOD-12</b></summary>

**Answer: A.**

A synchronous clear acts only at the **next** clock edge, so the decoded state is still **on the outputs for a whole clock period**: if the gate decodes state `k`, the counter counts `0 … k` and has `k + 1` states. MOD-12 means `0 … 11`, so the gate must decode `11 = 1011` (A). (B) `1100` is what an **asynchronous** clear decodes (state 12 is a glitch and is cleared at once); with a synchronous clear it gives `0 … 12`, MOD-13 (I simulated both). (C) `1010` would give MOD-11 and (D) `1101` MOD-14. The data sheet of the SN74HC163 says the same: "This synchronous clear allows the count length to be modified easily by decoding the Q outputs for the maximum count desired."

*Review:* §6.3, §12.
</details>

<details>
<summary><b>Q13 · A byte through a PISO and a SIPO register</b></summary>

**Answer: 9.**

Edge 1 loads the PISO (all 8 bits at once), and its first bit is on the serial output right after that edge. At edges 2 … 9 the PISO shifts and the SIPO takes **one bit per edge at the same time**: the SIPO has taken all 8 bits after edge 9, so `1 + 8 = 9`. (8 forgets the load edge; 16 adds the `1 + 7` clocks of the PISO to the 8 of the SIPO as if the two registers worked one after the other, but they use the same clock edges.) I simulated the pair: the SIPO first holds the byte after edge 9.

*Review:* §8.
</details>

<details>
<summary><b>Q14 · A 32-stage delay line</b></summary>

**Answer: 8.**

A serial-in serial-out register of `N` stages delays a signal by **exactly `N` clock periods**: `Δt = N / f_c = 32 / 4 MHz = 8 µs` (Gate-O-Pedia, p. 5.58). I simulated delay lines of 4 and 32 stages: every change at the input reappears at the output exactly `N` clock periods later. The usual slips are `N - 1` periods (7.75 µs, from the `n - 1` clocks of reading out) and a product, `32 × 4 = 128`.

*Review:* §8.
</details>

<details>
<summary><b>Q15 · A universal shift register through four operations</b></summary>

**Answer: A.**

Follow the register one edge at a time (`Q3 Q2 Q1 Q0`): `1001`, **load** `0110`; **shift left** with `SL = 1` (`Q3 ← Q2`, `Q2 ← Q1`, `Q1 ← Q0`, `Q0 ← SL`) gives `1101`; **shift right** with `SR = 1` (`Q3 ← SR`, `Q2 ← Q3`, `Q1 ← Q2`, `Q0 ← Q1`) gives `1110`; **hold** keeps `1110`. (B) `1101` is the register after the second edge, (D) `0110` the register after the load, and (C) `0111` is what you get when the two shifts are done in the wrong order (right first, then left: `0110 → 1011 → 0111`). I simulated the four operations: `1001, 0110, 1101, 1110, 1110`.

*Review:* §8.
</details>

<details>
<summary><b>Q16 · Ring counters against Johnson counters</b></summary>

**Answer: A, B.**

(A) is true: a Johnson counter of `n` flip-flops has `2n` states in its main cycle, 10 for `n = 5`. (B) is true: every output of a ring counter is high for 1 clock in `n`, and every output of a Johnson counter for `n` clocks in `2n`, one half. (C) is false: a Johnson state is recognised by **two adjacent bits**, a two-input AND, whatever `n` is (I checked every state for `n` = 3 to 6); an `n`-input gate is what a binary counter needs. (D) is false: **neither starts by itself**. A plain 4-bit ring has 12 unused states in five separate cycles, and a Johnson counter has unused cycles from `n = 3` on (2 of the 8 states for `n = 3`, 8 of the 16 for `n = 4`); both need a preset or clear at power-up, or a correcting gate.

*Review:* §9, §10.
</details>

<details>
<summary><b>Q17 · A Johnson counter that powers up in an unused state</b></summary>

**Answer: 2.**

`D0 = Q4'` and the other bits shift one place: from `01010` (`Q4 Q3 Q2 Q1 Q0`) `Q4 ← Q3 = 1`, `Q3 ← Q2 = 0`, `Q2 ← Q1 = 1`, `Q1 ← Q0 = 0` and `Q0 ← Q4' = 1`, so the next state is `10101`; the same rule takes `10101` back to `01010`. The counter swaps between these **two** states for ever. They form the 2-state cycle among the unused states of the 5-bit counter (its state graph has cycles of 10, 10, 10 and 2 states): a Johnson counter does not start by itself, and one that powers up here never reaches its 10-state main cycle. I simulated it.

*Review:* §10.
</details>

<details>
<summary><b>Q18 · A ring made with a NOR gate</b></summary>

**Answer: 5.**

From `Q1 Q2 Q3 = 000`: `D1 = NOR(0, 0, 0) = 1`, so the next state is `100`; then `010`; then `001`; then `D1 = NOR(0, 0, 1) = 0` and the state is `000` again. The cycle `000 → 100 → 010 → 001 → 000` has **four** states from three flip-flops: because the NOR looks at **all three** outputs, the all-zero state is part of the cycle, and a new 1 is injected only after the old one has left `Q3`. The other four states (`011`, `101`, `110`, `111`) lead into the cycle within two clocks. `Q3` is high in one state of the four, so `f(Q3) = 20 kHz / 4 =` **5 kHz**. The usual slip is to answer for a three-state ring, `20 / 3 = 6.67 kHz`. I simulated it: `Q3` repeats every 4 clock periods.

*Review:* §9, §13.
</details>

<details>
<summary><b>Q19 · A 5-bit maximal LFSR</b></summary>

**Answer: A, B, D.**

The polynomial is `x^5 + x^2 + 1`, which is primitive, so the register goes through all `2^5 - 1 = 31` non-zero states. (A) is true: the period is 31. (B) is true: a maximal stream has `2^(n-1) = 16` ones and `2^(n-1) - 1 = 15` zeros per period. (C) is false: the longest run of zeros is `n - 1 = 4` (and the longest run of ones is 5); I computed the whole period: 16 ones, 15 zeros, longest runs 5 ones and 4 zeros. (D) is true: with an XNOR the all-**ones** state maps to itself, so the register must not start there, and `00000` becomes a legal state inside the single cycle of 31 states (I found cycles of 1 and 31 states).

*Review:* §11.
</details>

<details>
<summary><b>Q20 · The number of clocks from 1111 to 0001 in a 4-bit LFSR</b></summary>

**Answer: 11.**

Write the states (`Q3 Q2 Q1 Q0`, `Q3 ← Q3 ⊕ Q0`, the rest shifts right) from `1111`: `1111, 0111, 1011, 0101, 1010, 1101, 0110, 0011, 1001, 0100, 0010, 0001`. The state `0001` is the 12th of them, so it is reached after **11** clock pulses (the register goes round a cycle of 15 states). A student who uses the register of figure 12 (c) of the note (`Q3 ← Q1 ⊕ Q0`) reaches `0001` after only 3 clocks: the number of clocks depends on the taps that the question gives, so **read the feedback equation from the question, not from memory**. I simulated both registers.

*Review:* §11, §13.
</details>
