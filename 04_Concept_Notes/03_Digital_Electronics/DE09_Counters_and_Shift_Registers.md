# Digital Day 9 — Counters and Shift Registers: Ripple and Synchronous Counters, Ring and Johnson Counters, LFSRs

**Covers:** the modulus of a counter, the number of flip-flops and the division of frequency · asynchronous (ripple) counters and their four wirings, up and down · the price of rippling: settling time, wrong intermediate counts and the maximum clock frequency (the strobe formula of Gate-O-Pedia) · MOD-N counters by asynchronous clear and the glitch they make · synchronous counters: the toggle rule `T_i = Q_0 Q_1 … Q_(i-1)`, the carry chain against look-ahead, up/down counting · the design procedure (state table, excitation, K-map, unused states) on a MOD-6 counter · synchronous clear against asynchronous clear · decade (BCD) counters and cascading · shift registers (SISO, SIPO, PISO, PIPO, the delay line, the universal register, shifting as multiplication by 2) · ring counters and why a plain ring does not start by itself · Johnson (twisted-ring) counters · linear-feedback shift registers (maximal length, lock-up, XOR against XNOR, pseudo-random sequences) · real parts (SN74HC4040, SN74HC161, HC163, HC193) · the seven past-year questions 2019 Q25, 2021 Q46, 2023 Q63, 2024 Q42, 2025 Q45, 2026 Q27 and 2026 Q49
**Matches:** D9 of `03_Study_Plans/Digital_Electronics_13_Day_Plan.md` (Gate-O-Pedia pp. 5.55 – 5.66; **the notes give the four shift-register types with their clock counts, the universal register, the delay line, the ripple counter with its maximum-frequency formula, the BCD ripple counter and the synchronous-counter design procedure with two worked examples; the four wirings of a ripple counter, the MOD-N counters and their glitch, synchronous against asynchronous clear, the ring, Johnson and LFSR counters and the data sheets come from Wikipedia and Texas Instruments and are verified here**)
**Time:** about 7 hours in total
**Companion:** `DE09_Conceptual_Questions.md`, 20 GATE-style conceptual questions with solutions
**Needs from earlier days:** D7 (the T, D and JK flip-flops and their excitation tables; toggling), D8 (clock-to-Q, the setup constraint `T ≥ t_cq + t_logic + t_su`, and the shift register of 2023 Q24), D3 (K-maps with don't-cares), D2 (XOR and XNOR), D6 (the multiplexer: a universal shift register is a multiplexer in front of every flip-flop).

> **Why this day matters.** The GATE 2027 syllabus in this repository (`00_Syllabus/GATE2027_EC_Syllabus.pdf`) names **"counters, shift-registers"** under sequential circuits. Seven past-year questions sit on this day, **12 marks** in all: **2019 Q25** (1 mark: two D flip-flops and an AND gate; the output runs at 12 kHz / 3 = 4 kHz), **2021 Q46** (2 marks: a three-bit shift register with an XOR in the feedback and a slow XOR gate; 5 clock edges), **2023 Q63** (2 marks: two D flip-flops wired crosswise; a divide-by-4 counter, 250 kHz, though the key also accepts 500), **2024 Q42** (2 marks: two T flip-flops with OR gates; the state sequence `11 → 00 → 10 → 01 → 00`), **2025 Q45** (2 marks: two flip-flops with multiplexers and an XOR; the output sequence 1011), **2026 Q27** (1 mark: how many flip-flops count from 0 to 64: 7) and **2026 Q49** (2 marks: a shift register with a D flip-flop and an XOR in the feedback; 00011111). All seven are solved by the same four moves: read the **next-state equations** off the drawing, **iterate** them from the given state, find the **cycle**, and read off the frequency or the sequence (§13). Read §1 – §4 as the vocabulary of ripple counters, §5 – §7 as the design of synchronous counters and §8 – §11 as shift registers and the counters built from them.

Every number in this note is recomputed by `tools/verify_de09.py`, which uses a small **integer-tick transport-delay simulator with edge-triggered D flip-flops, asynchronous clear and gates with delays** written for this day (`tools/de09_lib.py`, built on the simulators of D5, D7 and D8). It checks: the number of flip-flops for 11 moduli; the frequency and duty cycle of every output of a ripple counter; the four wirings; the settling time after every edge of a full count and the staircase of wrong intermediate counts for all 16 transitions; the highest clock frequency of a ripple counter; MOD-2 … MOD-15 by asynchronous clear (the stable states, one clear pulse per cycle) and the width of the glitch; 4- and 5-bit synchronous counters with an AND chain and with flat ANDs (the latest data change, and a clock that is too fast); up/down counting for 3 – 5 bits; the K-map design of the MOD-6 counter and where its unused states go; synchronous against asynchronous clear; the BCD counter and its six unused states; cascades; the four shift-register types, a delay line of 4 and 32 stages and the universal register; the plain and the self-starting ring (all 16 states), the Johnson counters of 3 – 6 bits (cycles, unused states, decoding with two inputs); the number of maximal LFSRs for 2 – 8 bits, the sequences and run lengths, XOR against XNOR, a non-primitive polynomial and the Galois form for 3 – 8 bits; the numbers copied from the data sheets; the seven past-year questions (and how 2021 Q46 depends on the clock phase); Gate-O-Pedia's Fig. 4.33 as I read it; and the 20 conceptual questions. Every figure asserts the numbers it draws.

## How to use this note

| Step | What | Time |
|---|---|---|
| 1 | Read §1 – §3 (counters, ripple counters, settling). **Redo the staircase of §3 with the page covered** | 60 min |
| 2 | Read §4 (MOD-N by asynchronous clear and its glitch) | 35 min |
| 3 | Read §5 – §7 (synchronous counters, design, decade counters). **Design the MOD-6 counter of §6 yourself before you read the K-maps** | 80 min |
| 4 | Read §8 – §11 (shift registers, ring, Johnson, LFSR) | 80 min |
| 5 | Read §12 (real parts) | 15 min |
| 6 | Do §13: the seven past-year questions. Try each from the paper first | 55 min |
| 7 | Do §14 practice problems, then read §15 (mistakes) | 45 min |
| 8 | Take the **20 conceptual questions** (timed, then review the ones you missed) | 40 min |
| 9 | Copy §16 onto your Digital formula sheet | 10 min |

---

## 1. What a counter is: the modulus, the flip-flops, the division of frequency

![Figure 1: a 3-bit ripple counter](figures/de09_ripple_counter.png)

A **counter** is a sequential circuit whose state goes round a fixed cycle, one step per clock pulse, and whose flip-flop outputs show the state as a number. The **modulus** is the number of states in the cycle: a **MOD-N** counter counts `0, 1, …, N-1` and returns to `0`. Gate-O-Pedia (p. 5.59) says: "Counter is referred to as modulo-N (or divide by N), where the word modulo indicates the number of states in the counter." Wikipedia's article on digital counters gives the same definition and adds that a counter may leave some of its states out.

**How many flip-flops.** `n` flip-flops have `2^n` states, so a MOD-N counter needs `n = ⌈log2 N⌉`: N = 2 needs 1, N = 3 or 4 needs 2, N = 5 … 8 needs 3, N = 9 … 16 needs 4, N = 100 needs 7. A counter that counts from `0` **to** `M` has `M + 1` states, not `M` (this is the trap of 2026 Q27, §13.6). The `2^n - N` states that a MOD-N counter does not use are its **unused** (or illegal) states; what the counter does if it ever lands in one is a design question (§6.2, §9, §10).

**Division of frequency.** A flip-flop that toggles at every active edge of its clock input halves the frequency: a T flip-flop with `T = 1`, or a D flip-flop with `D = Q'`. In a chain the output of stage `i` runs at `f / 2^(i+1)` and its duty cycle is **exactly 50 %**, because it is high for exactly half of its period (I measured the period and the high time of every output of a 4-bit counter). A 10 MHz clock through a 4-stage binary counter gives 5, 2.5, 1.25 and 0.625 MHz at `Q0 … Q3`; I measured these. In any MOD-N counter the whole state repeats every `N` clock periods, so a bit that is high for part of each cycle runs at `f / N`; for `N` not a power of 2 its duty cycle is **not** 50 % (the top bit of a MOD-6 counter is high for 2 of its 6 clocks).

**Two ways to build one.** In an **asynchronous (ripple) counter** each flip-flop is clocked by the output of the one before it (figure 1: the stages are toggle flip-flops, the bubble at each clock input means "active on the falling edge", and `Q0` clocks stage 1, `Q1` clocks stage 2). In a **synchronous counter** every flip-flop gets the same clock and gates in front of the inputs decide which ones toggle (§5). The first is simple and slow, the second needs gates and is fast.

---

## 2. Ripple counters and the four wirings

![Figure 2: four ways to chain toggle flip-flops](figures/de09_four_wirings.png)

Only stage 0 sees the clock; every other stage is clocked by the output of the stage before it, so the change **ripples** along the chain. Every stage toggles (`T = 1`, or a D flip-flop with `D = Q'`). The only decision is which **edge of which output** clocks the next stage, and the binary code decides it. Counting **up**, bit `i+1` must toggle exactly when bit `i` goes from 1 to 0 (the carry: `0111 + 1 = 1000`). Counting **down**, bit `i+1` must toggle when bit `i` goes from 0 to 1 (the borrow: `1000 - 1 = 0111`). So:

| Flip-flops active on | The next stage is clocked from | The next stage sees an active edge when `Q_i` | The counter counts |
|---|---|---|---|
| falling edge | `Q` | falls (1 to 0): a **carry** | **up** |
| falling edge | `Q'` | rises (0 to 1): a **borrow** | **down** |
| rising edge | `Q` | rises (0 to 1): a **borrow** | **down** |
| rising edge | `Q'` | falls (1 to 0): a **carry** | **up** |

Figure 2 shows all four, each simulated from `000`. The rule to remember: **the next stage must see an active edge when the previous bit carries (up) or borrows (down)**. Change the edge **or** the output and the direction reverses; change both and it is the same again. A counter that can go either way puts a 2:1 multiplexer in every clock line to choose between `Q` and `Q'`.

Two reading tips. First, in a drawing a **bubble at a clock input** means "active on the falling edge" (no bubble: the rising edge), and the complement output is written `Q̄` or drawn with a bubble at the output pin. A question that shows a ripple counter without telling you its direction can only be answered by **counting the inversions** along each clock line: the edge polarity and the `Q` / `Q'` choice. Second, the count that you read from the outputs is correct only **after the ripple has finished** (§3).

---

## 3. The price of rippling: wrong intermediate counts and the highest clock frequency

![Figure 3: the settling of a ripple counter](figures/de09_ripple_settle.png)

Each stage reacts `t_pd` after the edge that clocks it, so the change at stage 0 reaches stage `k` only after `k` delays. After a clock edge the stages that change are **the trailing 1s of the old count plus the next bit**, one after the other from the bottom. This is the **staircase rule** (I checked it on all 16 transitions of a 4-bit counter): *the outputs clear the trailing 1s one at a time from the bottom, one `t_pd` per step, and then set the next bit* (nothing is set after `1111`).

- `0111 → 1000` takes four steps: `0110, 0100, 0000, 1000`. In figure 3 (4 stages, `t_pd = 50 ns`) the right count appears 200 ns after the edge, and in between the outputs show **6, 4 and 0**: counts that do not belong to the sequence.
- `1111 → 0000` also takes four: `1110, 1100, 1000, 0000`.
- `0101 → 0110` takes two: `0101 → 0100 → 0110`. An **even** count has no trailing 1, so the next count appears after a single `t_pd`.

The **settling time** after an edge is `(number of trailing 1s of the old count + 1) · t_pd`, at most `n · t_pd` (the bar chart of figure 3, simulated for all 16 counts). The worst cases are `0111 → 1000` and `1111 → 0000`.

**What this costs.**

1. **False counts.** Anything that decodes the outputs while the counter is rippling sees counts that never occur: the ripple counter makes **glitches** in a decoder, and its outputs cannot be used as clocks for other circuits in a synchronous design (Wikipedia: "the ripple effect" makes them unsuitable where a fast settling time is needed).
2. **A strobe.** Gate-O-Pedia (p. 5.60) fixes this by looking at the count only during a **strobe pulse** of width `t_s`, which must fit after the counter has settled. So the clock period must hold the ripple and the strobe:

```
T  ≥  n · t_pd  +  t_s          f_max  =  1 / (n · t_pd + t_s)
```

3. **A speed limit that grows with `n`.** Gate-O-Pedia's example: 4 stages, `t_pd = 50 ns`, strobe 30 ns, so `T = 4 × 50 + 30 = 230 ns` and `f_max = 1000 / 230 = 4.348 MHz`. This is the example of figure 3. I simulated a full count: the worst settling is `4 × 50 = 200 ns`, and the count is valid for the last 30 ns. A 12-stage counter built from the same flip-flops would need `12 × 50 + 30 = 630 ns`.

When the counter feeds a **register** instead of a strobe, the register's setup time plays the part of `t_s`: `T ≥ n · t_pd + t_su`, which is the setup constraint of D8 with the whole ripple chain as the logic path.

Gate-O-Pedia lists the disadvantages in three lines (p. 5.60): only **sequential** counts can be built (no arbitrary sequence), **glitches** appear, and the speed is low. The advantage is simplicity and low power: only flip-flops, no gates, and only stage 0 has to run at the full clock rate, since stage `k` runs at `f / 2^k`. That is why real parts such as the 12-stage SN74HC4040 (§12) are ripple counters.

---

## 4. MOD-N from a binary ripple counter: the asynchronous clear and its glitch

![Figure 4: a MOD-6 counter made from a 3-bit ripple counter](figures/de09_mod_n_clear.png)

A binary counter of `n` stages has `2^n` states. To get a MOD-N counter for another `N`, **clear every stage the moment the count reaches `N`**: a gate looks at the outputs and drives the asynchronous clear (CLR) of all the flip-flops.

**Which outputs does the gate need?** Only the ones that are **1 in the binary code of `N`**. `N` is the *first* count in which all of its 1-bits are 1 together (any count that has those bits set is at least `N`), so an AND of the 1-bits fires at `N` and at no smaller count. I checked this for every `N` from 2 to 15: the stable states are `0 … N-1` and CLR fires once per cycle. Some examples:

| N | N in binary | The gate (AND of the 1-bits) | Stable states |
|---|---|---|---|
| 3 | 011 | `Q1 · Q0` | 0, 1, 2 |
| 5 | 101 | `Q2 · Q0` | 0 … 4 |
| 6 | 110 | `Q2 · Q1` | 0 … 5 (figure 4) |
| 7 | 111 | `Q2 · Q1 · Q0` | 0 … 6 |
| 9 | 1001 | `Q3 · Q0` | 0 … 8 |
| 14 | 1110 | `Q3 · Q2 · Q1` | 0 … 13 |

Use a NAND when CLR is active low. A modulus that is a power of 2 needs no gate at all.

**The glitch.** State `N` is seen, decoded and cleared, so it exists only for `t_dec + t_clr`: the delay of the gate plus the delay from CLR to the outputs. Figure 4 (every stage `t_pd = 10 ns`, gate 5 ns, clear 5 ns, clock period 60 ns) follows the edge that ends count 5. The stages show `100` for 10 ns (the ripple: stage 0 has fallen), then `110` = 6 for **10 ns**, then `000`. The six stable states are 0 … 5; the 6 is a **spike** on `Q1`, on the CLR line and on the decoded output. Two things follow.

1. **Anything that decodes this counter sees a false 6.** A MOD-N counter made by asynchronous clear is not glitch-free (Gate-O-Pedia, p. 5.60, lists the glitch among the disadvantages of asynchronous counters).
2. **The CLR pulse is only a few gate delays wide.** A real flip-flop needs a **minimum clear pulse width** (the HC4040 data sheet asks for CLR high for at least 14 ns at 25 °C and 18 ns over temperature, §12), and the first flip-flop to clear removes the decoded condition. My simulator is a transport-delay model with no minimum pulse width, so it **cannot show this problem**; a real design must check it. This is one more reason to prefer a synchronous clear (§6.3).

The same trick works on any counter that has an asynchronous clear, synchronous or not.

---

## 5. Synchronous counters: one clock for every flip-flop

![Figure 5: a synchronous 4-bit counter](figures/de09_sync_counter.png)

In a **synchronous counter** every flip-flop has the same clock. Whether a flip-flop toggles at an edge is decided **before** the edge, by gates that look at the present state. For binary counting:

- bit 0 toggles at every edge: **`T_0 = 1`**;
- bit `i` toggles when **all the lower bits are 1** (that is when a carry reaches it): **`T_i = Q_0 · Q_1 · … · Q_(i-1)`**.

Gate-O-Pedia (p. 5.62) derives it for three bits: "Q0 changes at every clock pulse … T0 = 1 … Q1 changes when Q0 = 1 … Q2 changes whenever Q1 and Q0 are both 1, so T2 = Q1·Q0". (The page misprints one sentence: it says "The output Q0 changes whenever Q0 changes from 1 to 0", which should read Q1.) For a **down** counter use the complements: `T_i = Q_0' · Q_1' · … · Q_(i-1)'`. One expression covers both, with a mode input `M` (0 = up, 1 = down):

```
T_i  =  (Q_0 ⊕ M) · (Q_1 ⊕ M) · … · (Q_(i-1) ⊕ M)
```

I checked it for 3, 4 and 5 bits, every state, both directions. For three bits the down counter has `T_2 = Q_1' · Q_0'`.

**With other flip-flops.** A **D** flip-flop needs `D_i = Q_i ⊕ T_i` (the XOR turns a D flip-flop into a toggle flip-flop): for three bits `D_0 = Q_0'`, `D_1 = Q_1 ⊕ Q_0`, `D_2 = Q_2 ⊕ Q_1 Q_0`. Gate-O-Pedia's D-flip-flop design (pp. 5.64 – 5.66) reaches the same three equations with K-maps. A **JK** flip-flop needs `J_i = K_i = T_i` (J = K = 1 toggles). The same `T_i` is used in all three forms.

**Timing.** All the outputs change together, `t_cq` after the edge: there are **no wrong intermediate counts** (I checked the 4- and 5-bit counters: every output change after an edge happens at one and the same instant). What limits the clock is the **setup constraint of D8**, along the path from a flip-flop through the counting logic to the D input of another:

```
T  ≥  t_cq  +  (delay of the AND logic)  +  t_xor  +  t_su
```

How long the AND logic is depends on how it is built:

| Build | Gates in the longest path to the last stage | Does it grow with `n`? |
|---|---|---|
| AND **chain** (each AND uses the output of the one before: `T_3 = (Q_0 Q_1) · Q_2`) | `n - 2` two-input ANDs | **yes** |
| **Look-ahead** (every stage has its own wide AND of the lower bits) | one AND | no (if a wide AND is as fast as a narrow one) |

Figure 5 shows a 4-bit counter with `t_cq = 10 ns`, AND 5 ns, XOR 4 ns and `t_su = 1 ns`. After `0110 → 0111` the signal `T_3 = Q_0 Q_1 Q_2` rises **two AND delays** after `Q_0` rises, and the chain counter needs `T ≥ 10 + 2 × 5 + 5 = 25 ns`. I simulated a full count: it works at 25 ns and **fails at 24 ns**; with one 3-input AND per stage it works down to `10 + 5 + 5 = 20 ns`. For `n` bits the chain needs `t_cq + (n-2) · t_and + t_xor + t_su`; the look-ahead version stays at `t_cq + t_and + t_xor + t_su`.

So a synchronous counter is faster than a ripple counter of the same length, whose period is about `n · t_pd` (§3), at the price of gates. In practice a wide AND is slower than a narrow one, so real chips use look-ahead inside a 4-bit block and a carry between blocks (the SN74HC161 of §12, whose cascading limit comes from exactly that carry).

---

## 6. Designing a synchronous counter: the MOD-6 example, unused states, clear against load

![Figure 6: designing a MOD-6 counter with T flip-flops](figures/de09_mod6_design.png)

### 6.1 The procedure

Gate-O-Pedia (p. 5.62) gives six steps: (1) find the number of flip-flops; (2) write the count sequence as a table; (3) find the flip-flop inputs needed for each step from the **excitation table**; (4) draw a K-map for every input; (5) simplify; (6) draw the circuit. The excitation of the three flip-flops (D7):

| Flip-flop | Input needed to go from `Q` to `Q⁺` |
|---|---|
| D | `D = Q⁺` |
| T | `T = Q ⊕ Q⁺` (toggle exactly when the bit changes) |
| JK | `Q = 0`: `J = Q⁺`, `K` don't-care; `Q = 1`: `K = Q⁺'`, `J` don't-care (the excitation table of D7; Gate-O-Pedia, p. 5.51) |

### 6.2 A MOD-6 counter with T flip-flops

Three flip-flops, states 0 … 5, and **two unused states, 6 and 7**. Figure 6 (left) lists, for every present state, the next state and `T = Q ⊕ Q⁺`; rows 6 and 7 are **don't-cares** (X) because the counter should never be there. The K-maps (middle) use the X cells as 1s wherever that makes a loop bigger:

```
T_0 = 1          T_1 = Q_2' · Q_0          T_2 = Q_1 · Q_0 + Q_2 · Q_0 = Q_0 (Q_1 + Q_2)
```

I checked that these are the minimal covers. The don't-cares made the logic small, **but they also decided where the unused states go.** With these equations the next states of 0 … 7 are `1, 2, 3, 4, 5, 0, 7, 2`: state 6 goes to 7 and 7 goes to 2, so the counter **corrects itself within two clocks** (figure 6, right). It need not be so: had the don't-care row of state 6 been filled with `T = 000`, state 6 would stay at 6 for ever. **Always check where the unused states go after minimising**; the same question comes back for ring counters (§9) and Johnson counters (§10).

### 6.3 Clear and load, asynchronous or synchronous

A MOD-N counter can also be made from a **binary counter that has a clear or a load input** and one gate. What differs is **when** the control acts:

| | **Asynchronous** clear (or load) | **Synchronous** clear (or load) |
|---|---|---|
| It acts | at once, whatever the clock does | only at the **next active clock edge** |
| The gate decodes | the first state to **remove**: `N` | the last state to **keep**: `N - 1` |
| State `N` on the outputs | a short **glitch** (§4) | **never appears** |
| Example parts | HC161 (clear), HC4040 (clear), HC193 (load and clear) | HC163 (clear and load), HC161 (load) |

The same gate shows the difference. Take a 3-bit counter and a gate that decodes `110` (`Q_2 · Q_1`). With an **asynchronous** clear the counter reaches 6, clears at once and counts `0 … 5`: **MOD-6**. With a **synchronous** clear it reaches 6 and **stays there for a whole clock period**; the next edge clears it, so it counts `0 … 6`: **MOD-7**. I simulated both. The Texas Instruments data sheet of the SN74HC163 says it in one sentence: "This synchronous clear allows the count length to be modified easily by decoding the Q outputs for the maximum count desired." A presettable counter gives a second way to a MOD-N: **load** `2^n - N` and count up to the terminal count `2^n - 1`, then load again (that is `N` states).

---

## 7. Decade (BCD) counters and counters in cascade

![Figure 7: a decade counter](figures/de09_bcd_counter.png)

A **decade (BCD) counter** is a MOD-10 counter that counts 0 … 9 in binary and returns to 0 after `1001`; Gate-O-Pedia (p. 5.61) says that "a decimal counter is similar to a binary counter, except that the state after 1001 is 0000". It needs four flip-flops (`2^3 = 8 < 10 ≤ 16 = 2^4`) and leaves **six states unused** (10 to 15, the dashed states of figure 7).

**A synchronous design with JK flip-flops** (figure 7, right):

```
J_0 = K_0 = 1      J_1 = Q_3' · Q_0,  K_1 = Q_0      J_2 = K_2 = Q_1 · Q_0      J_3 = Q_2 · Q_1 · Q_0,  K_3 = Q_0
```

It is the binary counter with only **two changes**. `J_1` is blocked while `Q_3 = 1`, so the step `1001 → 1010` cannot set `Q_1`; and `K_3 = Q_0`, so `Q_3` resets on the clock that leaves 1001 (where `Q_0 = 1`). Together they turn `1001 → 1010` into `1001 → 0000`. The six unused states return to the cycle by themselves, in one or two clocks: `10 → 11 → 4`, `12 → 13 → 4`, `14 → 15 → 0` (I computed the next state of every one from these equations). The ripple form of a decade counter is a 4-bit ripple counter with an asynchronous clear (§4); Gate-O-Pedia's own figure 4.35 of it is hard to follow (see §18).

**Cascading.** The carry of a counter (the clock edge that takes a decade from 9 to 0) clocks the next counter, so **the moduli multiply**. Two decades make a MOD-100 counter; a MOD-10 followed by a MOD-6 counter divides 60 Hz to 1 Hz, because the output repeats after `10 × 6 = 60` clock edges (checked). To divide by 1000 use three decades.

**BCD against binary.** A BCD counter spends **more flip-flops**: a counter that counts 0 … 99 needs `2 × 4 = 8` in BCD but only 7 in binary (`2^7 = 128 ≥ 100`). What it buys is that **every digit is a decimal digit** on its own four lines, ready for a decoder and a display. In a **synchronous** cascade the carry of one stage enables the next (the ENT input and RCO output of the SN74HC161, §12); the carry then has to travel through all the stages, which limits the clock (§12).

---

## 8. Shift registers: SISO, SIPO, PISO, PIPO, the delay line and the universal register

![Figure 8: the four basic shift registers and the SISO timeline](figures/de09_shift_registers.png)

A **shift register** is a chain of D flip-flops, all on the same clock, in which the output of each one is the input of the next. At every active edge **every bit moves one place along the chain at the same time**; a new bit enters at one end and one bit leaves at the other. (It works because each flip-flop samples its input before its neighbour's output has had time to change: the hold constraint of D8, with `t_cq` larger than the hold time.) The four basic types differ in how the word goes in and comes out; Gate-O-Pedia (pp. 5.55 – 5.58) and Wikipedia describe them the same way:

| Type | Word in | Word out | Clocks to load `n` bits | Clocks to read them out | Typical use |
|---|---|---|---|---|---|
| **SISO** serial in, serial out | one bit per clock | one bit per clock | `n` | `n - 1` more (the first bit is at the output after the `n`-th clock) | **delay line** |
| **SIPO** serial in, parallel out | one bit per clock | all at once | `n` | 0 | serial to parallel conversion |
| **PISO** parallel in, serial out | all at once (a multiplexer in front of every flip-flop: LOAD = 1 loads, LOAD = 0 shifts) | one bit per clock | 1 | `n - 1` more | parallel to serial conversion |
| **PIPO** parallel in, parallel out | all at once | all at once | 1 | 0 | a plain storage register |

Figure 8 (bottom) feeds the word `1 0 1 1` into a cleared 4-bit SISO register, first bit first. After the fourth clock **the first bit sits in the last flip-flop** (`Q3 Q2 Q1 Q0 = 1 0 1 1`, so a word sent most significant bit first ends up in the right order), and the next three clocks bring `1, 0, 1, 1` out at `Q3` (edges 4 to 7). I simulated this: after `n` clocks the register holds the word, and the serial output then repeats it one bit per clock. *Which way is "right"?* Figure 8 draws the first stage on the left, so the bits move left to right, toward `Q3`. Figure 9 below writes the word in number order `Q3 Q2 Q1 Q0` and calls the move toward `Q0` (the division by 2) a shift right. **Look at the arrows and the number order in the question**, not at the word "left" or "right" alone.

**Serial links.** A PISO at one end and a SIPO at the other carry a whole word over **one wire**; the SIPO in front of an output register is how a microcontroller drives many pins from one (Wikipedia describes both uses). The price is time: one clock per bit instead of one wire per bit.

**The delay line.** A SISO register of `N` stages delays a signal by **exactly `N` clock periods**: every change at the input appears at the output `N / f_clk` later (I checked this on registers of 4 and of 32 stages). Gate-O-Pedia (p. 5.58) writes this as `Δt = N × 1 / f_c`. So `N = 20` stages at `f_clk = 5 MHz` give `20 / 5 MHz = 4 µs`. The delay is an integer number of clock periods, so a smaller clock gives a longer delay from the same chain, and the delay can be changed by changing the clock.

### 8.1 The universal shift register

![Figure 9: the universal shift register](figures/de09_universal_sr.png)

A **universal** register does everything: it holds, shifts right, shifts left and loads in parallel. A **4:1 multiplexer** in front of each D input (D6) chooses what the next clock edge will do, and the two select lines `S1 S0` are common to all the stages:

| `S1 S0` | Action at the next clock edge | `D_i` = |
|---|---|---|
| 0 0 | hold | `Q_i` |
| 0 1 | shift right (the serial input `SR` enters at `Q3`) | `Q_(i+1)` |
| 1 0 | shift left (the serial input `SL` enters at `Q0`) | `Q_(i-1)` |
| 1 1 | parallel load | `P_i` |

The two end stages use the serial inputs where the middle stages use a neighbour. The register is a **finite-state machine whose next state is chosen by the control inputs**, so the way to follow it is the way you follow any state machine: **one line per clock edge**, writing the new content of `Q3 Q2 Q1 Q0`. The run of figure 9 starts from `0000`: load `1000`; shift right with `SR = 0` gives `0100`; shift right with `SR = 1` gives `1010`; shift left with `SL = 1` gives `0101`; hold keeps `0101`; shift left with `SL = 0` gives `1010`. I simulated the run. Two habits avoid the usual errors. First, **write down which bit enters** (`SR` or `SL`) before each shift; the bit that falls off the other end is lost. Second, a register that **holds** (`S1 S0 = 00`) is not a register that is idle: at every edge it still reloads its own `Q`.

Gate-O-Pedia describes the universal register on pp. 5.57 – 5.58 (Figs. 4.29 and 4.30) and gives the same four modes (p. 5.58). A stray caption, "Fig. 4.28. Second form of serial adder", interrupts a sentence of the text on p. 5.57: a misprint that has nothing to do with the register.

### 8.2 Shifting is multiplying and dividing by 2

Moving every bit of a binary number one place **toward the most significant end**, and feeding in a 0 at the other end, doubles the number, provided the bit that falls off is 0: `00010111` (23) becomes `00101110` (46), then `01011100` (92). Moving it one place **toward the least significant end** halves it (dropping the remainder). For a **signed** two's-complement number the bit that enters at the top must be a copy of the sign bit (an **arithmetic** shift right): `11110100` (−12) becomes `11111010` (−6). Feeding in a 0 instead (a **logical** shift right) would give `01111010` = 122, which is wrong for a signed number. This is the link between D1 (number representations) and this day: a shift register with a mode input is the datapath of multiplication and division by powers of 2.

---

## 9. Ring counters

![Figure 10: a ring counter and a Johnson counter](figures/de09_ring_johnson.png)

A **ring counter** is a shift register whose **last output is fed back to the first input**: `D_0 = Q_(n-1)` (figure 10, top). Start it with a single 1 in it (`0001`) and **the 1 goes round and round**: `0001 → 0010 → 0100 → 1000 → 0001 …`. This is a **one-hot** counter:

- It has **`n` states** from `n` flip-flops, so it needs more flip-flops than any other counter: 8 states need 8 flip-flops, where a binary counter needs 3 (§10).
- Each output is high for **one clock in `n`**: frequency `f / n`, duty cycle `1 / n` (checked for `n = 4` and 6). The outputs are **the decoded states for free**: no gate is needed to find out that the counter is in state 3.
- The delay from the clock to any output is the delay of one flip-flop, **whatever `n` is**; Wikipedia points out that this lets a ring counter run at a higher clock rate than a binary counter, whose delays grow with the number of bits.
- Each clock moves the 1, so **two** bits change (one falls, one rises).
- It is used where a **one-hot** signal is wanted: a sequence controller that enables one action per state of a cycle (Wikipedia).

**The catch: a ring counter does not start by itself.**

![Figure 11: the state graphs of the ring and Johnson counters](figures/de09_state_graphs.png)

Of the 16 states of a 4-bit ring only the four with a single 1 belong to the wanted cycle. The other 12 are **unused states** (`2^n - n` of them), and **the plain ring cannot leave them**: I computed the whole graph and the 16 states fall into **six separate cycles**, of lengths 1, 1, 2, 4, 4 and 4. `0000` and `1111` are stuck for ever (a 1 or a 0 is fed back to the same place), `0101 ↔ 1010` swap, and two more 4-cycles (`0011 …` and `0111 …`) circulate the wrong number of 1s. A counter that powers up, or is disturbed by noise, in any of them **never returns to the one-hot cycle**. (The reason: the next-state map of a plain ring only shifts the bits, so it is one-to-one, and a one-to-one map has no state that leads *into* a cycle from outside it.) Two remedies:

1. **Preset it** at power-up: set one flip-flop and clear the others. Wikipedia describes this first. It does not repair a counter that is disturbed later.
2. **Make it self-correcting**: feed the first flip-flop with the AND of the **complements of all the outputs but the last**, `D_0 = Q_0' · Q_1' · … · Q_(n-2)' = NOR(Q_0, …, Q_(n-2))` (Wikipedia gives the same circuit). A new 1 is injected whenever there is no 1 in the first `n - 1` stages; the 1 in the last stage still goes round. I checked all 16 states of the 4-bit version: it has **one** cycle only, `0001 → 0010 → 0100 → 1000`; `0000` joins it after one clock and the longest wait is `n - 1 = 3` clocks (figure 11, bottom left). The cost is one `(n-1)`-input gate.

**Counting the states of a feedback shift register.** Never assume that `n` flip-flops with a feedback gate make a counter of `n` states, or of any other number you have in mind. Write the next-state equations, **iterate from the stated state until a state repeats**, and count the distinct states in the cycle; the modulus is the length of that cycle and the output frequency is `f` divided by it (this is the method of every past-year question of §13).

---

## 10. Johnson (twisted-ring) counters

A **Johnson counter** (also called a twisted-ring, switch-tail, walking-ring or Möbius counter) feeds back the **complement** of the last output: `D_0 = Q_(n-1)'` (figure 10, bottom). Starting from `0000` the register fills up with 1s from one end and then empties from the same end:

```
0000 → 0001 → 0011 → 0111 → 1111 → 1110 → 1100 → 1000 → 0000 …
```

| Property | Johnson counter of `n` flip-flops |
|---|---|
| States in the main cycle | **`2n`** (twice as many as a ring) |
| Output frequency | `f / 2n` at every output |
| Duty cycle of each output | **50 %** (high for `n` clocks of `2n`) |
| Bits changing per clock | **exactly one** (a Gray-like code: no glitches when decoded, safe to sample asynchronously, as Wikipedia notes) |
| Decoding one state | **one two-input AND** of two adjacent bits, whatever `n` is |
| Unused states | `2^n - 2n` |
| Self-starting? | **no**, from `n = 3` on |

**Decoding** (I checked it for `n` = 3 to 6): a state is recognised by the place **where the 1s meet the 0s**. For `n = 4`:

| State `Q3 Q2 Q1 Q0` | Decoded by | State `Q3 Q2 Q1 Q0` | Decoded by |
|---|---|---|---|
| `0000` | `Q3' · Q0'` | `1111` | `Q3 · Q0` |
| `0001` | `Q1' · Q0` | `1110` | `Q1 · Q0'` |
| `0011` | `Q2' · Q1` | `1100` | `Q2 · Q1'` |
| `0111` | `Q3' · Q2` | `1000` | `Q3 · Q2'` |

Each product is 1 in its own state and in no other state of the cycle. The decoders are small (a ring needs none, a binary counter needs an `n`-input gate per state) and, because one bit changes per clock, **free of glitches**.

**Flip-flops for a given number of states** (8 states): a ring counter needs 8, a Johnson counter 4, a binary counter 3. **Johnson against ring against binary:**

| | Binary | Ring | Johnson |
|---|---|---|---|
| States from `n` flip-flops | `2^n` | `n` | `2n` |
| Output frequency | `f / 2^(i+1)` (stage `i`) | `f / n` | `f / 2n` |
| Output duty | 50 % (full modulus) | `1 / n` | 50 % |
| Decoding a state | `n`-input gate | none | 2-input gate |
| Bits changing per clock | many | 2 | 1 |
| Starts by itself | yes (every state is used) | no (preset, or the NOR feedback of §9) | no for `n ≥ 3` (clear it at power-up) |

**Unused states.** For `n = 2` the counter uses all four states (`00 → 01 → 11 → 10`) and starts by itself; this is the circuit of 2023 Q63 (§13.3). For `n ≥ 3` some states form **separate cycles that the counter can never leave** (figure 11, bottom): a 3-bit counter has a 6-state main cycle and a separate 2-state cycle; a 4-bit counter has two cycles of 8 states, the main one and an unused one (`0100 → 1001 → 0010 → 0101 → 1011 → 0110 → 1101 → 1010 → 0100`); and a 5-bit counter has cycles of 10, 10, 10 and 2 states. I computed these graphs for `n` = 3, 4, 5. The same reasoning as for the ring applies: shifting and complementing is one-to-one, so a state outside the main cycle can never join it. **Which cycle the counter runs in is decided by the state at power-up.** Wikipedia says a Johnson counter "is able to self-initialize from the all-zeros state": clear the register at power-up, or add a gate that corrects the illegal states.

---

## 11. Linear-feedback shift registers (LFSRs)

![Figure 12: a 3-bit LFSR and the output of a 4-bit LFSR](figures/de09_lfsr.png)

A **linear-feedback shift register** is a shift register whose input bit is the **XOR of some of its own bits** (the **taps**). Everything is "linear" because XOR is addition modulo 2. The form used here (the **Fibonacci** form, also called external-XOR) is: `Q_(n-1)` receives the XOR of the tapped bits, every other bit moves one place to the right (`Q_i ← Q_(i+1)`), and the output is `Q0`. The **feedback polynomial** has one term for each tap and the term `x^n`: a tap at `Q_t` gives `x^t`, so a 3-bit register with `D2 = Q2 ⊕ Q0` has `x^3 + x^2 + 1`.

**Figure 12 (a), (b)** is the 3-bit register `D2 = Q2 ⊕ Q0`, `D1 = Q2`, `D0 = Q1`. From the seed `111` the states are `111, 011, 101, 010, 001, 100, 110`, and then `111` again. **All seven non-zero states appear once: the period is `2^3 - 1 = 7`**, and the output stream is `1 1 1 0 1 0 0`. The eighth state, `000`, feeds back a 0 and stays at `000` for ever: this is the **lock-up state** of an XOR feedback, and the register must be started from a non-zero **seed**.

**Maximal length.** An `n`-bit LFSR can have at most `2^n - 1` states in its cycle (all except the lock-up). It reaches that when its feedback polynomial is **primitive**; Wikipedia states this and lists the polynomials. I counted the tap sets that give a maximal cycle for `n = 2` to 8: **1, 2, 2, 6, 6, 18, 16**, which is `φ(2^n - 1) / n`. For `n = 3` they are `x^3 + x + 1` and `x^3 + x^2 + 1`; for `n = 4` there are two, mirror images of each other (every tap strictly between 0 and `n` changes from `t` to `n - t`); one of them is `x^4 + x + 1`, the register of figure 12 (c), whose seed `1111` visits all 15 non-zero states and has period **15**. A polynomial that is **not** primitive splits the non-zero states into several shorter cycles: `x^4 + x^2 + 1` gives cycles of 6, 6 and 3 states, and the lock-up. In a drawing you cannot tell by looking: **iterate**.

**The output stream of a maximal LFSR** (checked for `n = 3` to 7, and in figure 12 (c) for `n = 4`: `1 1 1 1 0 0 0 1 0 0 1 1 0 1 0`):

| Property | Value | `n = 4` |
|---|---|---|
| Period | `2^n - 1` | 15 |
| Ones and zeros per period | `2^(n-1)` ones, `2^(n-1) - 1` zeros | 8 and 7 |
| Number of runs (maximal blocks of equal bits) | `2^(n-1)`: half of length 1, a quarter of length 2, … | 8 runs: four of length 1, two of length 2, one of 3 and one of 4 |
| Longest run | `n` ones and `n - 1` zeros | 4 ones, 3 zeros |

The stream looks random but is **completely determined** by the taps and the seed: it is called **pseudo-random** (Wikipedia notes that the next state can be predicted when the state and the taps are known). The same register is used for test patterns and signatures in built-in self-test, for scrambling ("whitening") of data, for spread-spectrum codes, for fast counters (Wikipedia: the feedback logic is simpler than that of a binary counter, so the clock can be faster; the count is **not** in binary order) and, in the closely related CRC form, for error checks.

**XNOR instead of XOR.** Feeding back the **XNOR** of the taps gives the complementary behaviour: the **all-ones** state is now the lock-up and the all-zeros state is a legal state inside the cycle. For `x^4 + x + 1` I found one cycle of 15 states (it contains `0000`) and the lock-up `1111`. A register that is **cleared** at power-up is therefore started correctly by an XNOR feedback and not by an XOR feedback.

**The Galois form.** Moving the XOR gates **between** the stages (internal XORs, Wikipedia's "one-to-many" form) puts one XOR delay, instead of a chain of them, in every path. For every primitive polynomial with `n` = 3 to 8 I checked that the Galois register also has period `2^n - 1`, and that its **state sequence differs** from the Fibonacci register's. Wikipedia adds that with the taps in the counterpart (mirror) order the output stream is the same apart from a shift in time (I did not check this). When a question draws XOR gates between the flip-flops, you are looking at the Galois form: read the next-state equation of each flip-flop from the drawing.

**Question-solving routine.** (1) Write `Q_i⁺` for every flip-flop from the drawing. (2) Start from the stated state. (3) Write the successive states in a column until the target appears or the state repeats. (4) Count the clocks.

---

## 12. Real parts: what the data sheets say (Texas Instruments, 4.5 V)

Two chips show the two families. I read the **timing and switching tables** and the **description paragraphs** of the Texas Instruments data sheets (as extracted text) and quote the rows at `V_CC = 4.5 V`. The column **SN74** is the commercial range, −40 °C to 85 °C; the column "25 °C" is the typical room-temperature limit.

**SN74HC4040: a 12-stage binary ripple counter** (data sheet SCLS160E). "The count is advanced on a high-to-low transition at the clock (CLK) input"; "a high level at the clear (CLR) input asynchronously clears the counter and resets all outputs low". It is the falling-edge, `Q`-to-clock wiring of §2.

| Quantity | 25 °C | SN74 |
|---|---|---|
| Clock frequency `f_CLK`, maximum | 28 MHz | 22 MHz |
| Pulse width `t_w`, CLK high or low, minimum | 18 ns | 23 ns |
| Pulse width, CLR high, minimum | 14 ns | 18 ns |
| `t_pd`, CLK to `Q_A` (the first stage) | typ 16, max 30 ns | max 38 ns |
| `t_PHL`, CLR to any `Q` | typ 17, max 28 ns | max 35 ns |

**SN74HC161: a synchronous 4-bit binary counter with look-ahead carry** (data sheet SCLS297D; the same sheet covers the decade version, the HC160). "Both ENP and ENT must be high to count, and ENT is fed forward to enable RCO": the ripple-carry output `RCO` goes high while the count is the maximum (15) and `ENT` is high, so it can enable the next chip. The **clear is asynchronous** (a low level on CLR clears at once) and the **load is synchronous** ("presetting is synchronous": the outputs take the data after the next clock pulse).

| Quantity | 25 °C | SN74 |
|---|---|---|
| Clock frequency `f_clock`, maximum | 31 MHz | 25 MHz |
| Pulse width `t_w`, CLK high or low, minimum | 16 ns | 20 ns |
| Setup time of ENP, ENT before CLK↑, minimum | 34 ns | 43 ns |
| Hold time of every synchronous input after CLK↑ | 0 | 0 |
| `t_pd`, CLK to any `Q` | typ 25, max 41 ns | max 51 ns |
| `t_pd`, CLK to RCO | typ 24, max 43 ns | max 54 ns |
| **More than two chips in cascade:** `f_clock`, maximum | **18 MHz** | **14 MHz** |
| ... and `t_w`, minimum | 28 ns | 36 ns |

What to take from the tables:

1. **The data-sheet clock frequency is a pulse-width limit**, `f = 1 / (2 t_w)`: `1000 / (2 × 18) = 27.8`, listed 28; `1000 / (2 × 23) = 21.7`, listed 22; `1000 / (2 × 16) = 31.25`, listed 31; `1000 / (2 × 20) = 25`; cascaded `1000 / (2 × 28) = 17.9` and `1000 / (2 × 36) = 13.9`, listed 18 and 14 (I checked all six). It is **not** the highest frequency at which a circuit built from the chip counts correctly (the same lesson as the HC74 of D8 §13). For the ripple counter it says nothing about the settling of §3: the sheet gives the delay to the **first** stage only, and every later stage adds a delay of the same order.
2. **The cascade limit is the carry chain of §5.** Texas Instruments explains that with more than two HC161 chips a **glitch of about 7 – 12 ns** appears on the `RCO` of the second and of every later chip; it harms the next chip if it is still there at the next rising clock edge. So the clock period must exceed the clock-to-RCO delay plus the glitch: `f_max = 1 / (t_pd CLK-to-RCO + t_g) = 1 / (43 ns + 12 ns) = 18.18 MHz`, which the sheet lists as **18 MHz** (I recomputed it). The look-ahead logic inside one chip is fast; **a carry that has to cross several chips is the slow path**.
3. **Setup, hold and the toggle logic.** `t_su = 34 ns` for ENP and ENT is large (my reading: the enables pass through the look-ahead gates before they reach the flip-flops); `t_h = 0` means the enables may change right at the clock edge (the boundary convention of D8 §7.1).
4. **Clear and load, synchronous or not (§6.3).** The **SN74HC163** is the HC161 with a **synchronous clear**: "This synchronous clear allows the count length to be modified easily by decoding the Q outputs for the maximum count desired. The active-low output of the gate used for decoding is connected to CLR to synchronously clear the counter to 0000." The **SN74HC193** is a "synchronous, reversible, up/down binary counter" whose outputs change on the low-to-high transition of either count input (**UP** or **DOWN**: one clock input for each direction); it has an **asynchronous parallel load** ("modulo-N dividers") and an asynchronous clear.

I could **not** use two other parts: the extracted text of the **CD4017B** (a decade counter with ten decoded outputs, a Johnson counter inside) was garbled, and the **SN74HC194** (a 4-bit universal shift register) failed to download, so no number of either is quoted here.

---

## 13. The seven past-year questions (all solved, all match the official keys)

I read the question papers and the answer keys in `02_Previous_Year_Papers/`. The 2019 – 2021 papers have no text layer, so I found **2019 Q25 and 2021 Q46 on page images** (the crops below), and I read the 2023 – 2026 questions from text and page crops. I **solved every question by simulating its circuit** (`tools/verify_de09.py`); each result equals the official key. Marks: 1 + 2 + 2 + 2 + 2 + 1 + 2 = **12**. The four moves are the same every time: **(1)** write the next-state equation of every flip-flop from the drawing; **(2)** iterate from the stated state; **(3)** find the cycle (and the unused states); **(4)** divide the clock by the cycle length, or read the output just **after** each edge.

### 13.1 2019 Q25 (1 mark, numerical, key 4)

![2019 Q25](figures/de09_pyq_2019q25.png)

"In the circuit shown, the clock frequency, i.e., the frequency of the Clk signal, is 12 kHz. The frequency of the signal at `Q2` is __ kHz." Two D flip-flops on one clock: `D2 = Q1`, and `D1` is the AND of the two complement outputs, `D1 = Q1' · Q2'`.

**Solution.** The states `(Q2 Q1)` go `00 → 01` (`D1 = 1 · 1 = 1`, `D2 = 0`), `01 → 10` (`D1 = 0`, `D2 = 1`), `10 → 00` (`D1 = 0`, `D2 = 0`) and `11 → 10`. The cycle is **`00 → 01 → 10 → 00`: a MOD-3 counter**, and the unused state `11` joins it after one clock. The state repeats every 3 clocks, and `Q2` is high in exactly one of the 3 states, so `f(Q2) = 12 kHz / 3 =` **4 kHz**. The key says **4**. (The drawing is small; I read the connections from the page image, and the key confirms the reading.)

### 13.2 2021 Q46 (2 marks, numerical, key 5)

![2021 Q46](figures/de09_pyq_2021q46.png)

"The propagation delay of the exclusive-OR (XOR) gate in the circuit in the figure is 3 ns. The propagation delay of all the flip-flops is assumed to be zero. The clock (Clk) frequency provided to the circuit is 500 MHz. Starting from the initial value of the flip-flop outputs `Q2 Q1 Q0 = 111` with `D2 = 1`, the minimum number of triggering clock edges after which the flip-flop outputs `Q2 Q1 Q0` becomes `100` (in integer) is __." The equations are `D2 = Q2 ⊕ Q0`, `D1 = Q2`, `D0 = Q1`: this is exactly the **3-bit LFSR of §11** (figure 12 (a)).

**Solution.** With **ideal gates** the states are the ones listed in §11, `111 → 011 → 101 → 010 → 001 → 100`: `100` is the **5th** state after the seed, so **5 edges**. The question adds a 3 ns XOR and a clock period of 2 ns, and says "with `D2 = 1`": at the first edge `D2` is still 1, and the value computed from `111` (which is 0) reaches `D2` only 3 ns, i.e. 1.5 periods, later. I simulated this with a transport delay: after edges 1 … 6 the register holds `111, 111, 011, 001, 100, 110`, so **`100` is reached after the 5th edge** again. The question does not say **when the first edge comes**: I took it 0 to 1 ns after the start. If it came 1.25 to 1.75 ns after the start, the same simulation reaches `100` after **4** edges. The official key is **5** and so is the zero-delay analysis, so take **5**. Of the three published answers that I compared, two give 5 and one prints 4 with no working.

### 13.3 2023 Q63 (2 marks, numerical, key "250 to 250 or 500 to 500")

![2023 Q63](figures/de09_pyq_2023q63.png)

"In a given sequential circuit, initial states are `Q1 = 1` and `Q2 = 0`. For a clock frequency of 1 MHz, the frequency of signal `Q2` in kHz is __ (rounded off to the nearest integer)." Two D flip-flops: `D1 = Q2` (the wire along the top) and `D2 =` the diagonal wire, which I read as leaving the **`Q̄1` bubble**.

**Solution.** `D1 = Q2`, `D2 = Q1'`: the states `(Q1 Q2)` go `10 → 00 → 01 → 11 → 10` (checked: each step by the two equations). This is the **2-bit Johnson counter** of §10: 4 states from 2 flip-flops, and `Q2` is high in 2 of the 4 states, so `f(Q2) = 1 MHz / 4 =` **250 kHz**. If the diagonal wire came from `Q1` instead (a ring counter), `D2 = Q1` gives `10 → 01 → 10 → …`, `Q2` toggles at every clock and the frequency is **500 kHz**. The official key **accepts both 250 and 500**, because the stub of the `Q1` output and the line from the `Q̄1` bubble are close together in the drawing: this question is ambiguous as drawn. I read the wire as leaving the bubble and answer 250.

### 13.4 2024 Q42 (2 marks, MCQ, key B)

![2024 Q42](figures/de09_pyq_2024q42.png)

"The sequence of states `(Q1 Q0)` of the given synchronous sequential circuit is __": (A) `00 → 10 → 11 → 00` (B) `11 → 00 → 10 → 01 → 00` (C) `01 → 10 → 11 → 00 → 01` (D) `00 → 01 → 10 → 00`. Two T flip-flops, `T1 = Q1 + Q0'` and `T0 = Q1 + Q0` (OR gates).

**Solution.** A T flip-flop toggles when `T = 1`.

| `Q1 Q0` | `T1 = Q1 + Q0'` | `T0 = Q1 + Q0` | Next state |
|---|---|---|---|
| 00 | 1 | 0 | 10 |
| 01 | 0 | 1 | 00 |
| 10 | 1 | 1 | 01 |
| 11 | 1 | 1 | 00 |

The cycle is `00 → 10 → 01 → 00` (MOD-3) and the unused state `11` goes to `00`: the sequence **`11 → 00 → 10 → 01 → 00`**, option **(B)**; the key says **B**. (A) and (C) contain a step the circuit never makes (`10 → 11`, `01 → 10`), and (D) is the true cycle with the **two bits written in the wrong order** (`Q0 Q1`).

### 13.5 2025 Q45 (2 marks, MCQ, key A)

![2025 Q45](figures/de09_pyq_2025q45.png)

"A positive-edge-triggered sequential circuit is shown below. There are no timing violations in the circuit. Input `P0` is set to logic '0' and `P1` is set to logic '1' at all times. The timing diagram of the inputs `SEL` and `S` are also shown below. The sequence of output `Y` from time `T0` to `T3` is __": (A) 1011 (B) 0100 (C) 0010 (D) 1101. Flip-flop 1 has a multiplexer in front of `D1` (`S` when `SEL = 1`, `P0` when `SEL = 0`) and flip-flop 2 has one in front of `D2` (`Q1` when `SEL = 1`, `P1` when `SEL = 0`); the output is `Y = Q1' ⊕ Q2'`. The dashed lines `T0 … T3` mark the four rising clock edges.

**Solution.** Read `SEL` and `S` **at each edge** from the waveforms: `SEL = 0, 1, 1, 0` and `S = 0, 0, 1, 1` at `T0 … T3`.

| Edge | `SEL` | `S` | FF1 loads | FF2 loads | `Q1 Q2` after the edge | `Y = Q1' ⊕ Q2'` |
|---|---|---|---|---|---|---|
| `T0` | 0 | 0 | `P0 = 0` | `P1 = 1` | 0 1 | 1 |
| `T1` | 1 | 0 | `S = 0` | old `Q1 = 0` | 0 0 | 0 |
| `T2` | 1 | 1 | `S = 1` | old `Q1 = 0` | 1 0 | 1 |
| `T3` | 0 | 1 | `P0 = 0` | `P1 = 1` | 0 1 | 1 |

`Y = 1, 0, 1, 1`: option **(A)**; the key says **A**. **Reading tip:** the key is the value of `Y` **just after** each edge. If you read `Y` just **before** each edge (and assume `SEL` was low for ever before `T0`), you get `1, 1, 0, 1`, which is the trap option **(D)**.

### 13.6 2026 Q27 (1 mark, MSQ with one correct option, key B)

![2026 Q27](figures/de09_pyq_2026q27.png)

"A binary ripple counter is designed to count `(0)10` to `(64)10`. Which of the following is/are the number of flip-flops required to design the counter?" (A) 6 (B) 7 (C) 4 (D) 5.

**Solution.** Counting from 0 **to** 64 is **65 states**, not 64 (§1). `n` flip-flops give `2^n` states: `2^6 = 64 < 65 ≤ 128 = 2^7`, so **7** flip-flops, option **(B)**; the key says **B**. Six flip-flops would reach 63 and wrap to 0 before 64. The trap is to count `64 = 2^6` and answer 6.

### 13.7 2026 Q49 (2 marks, MCQ, key A)

![2026 Q49](figures/de09_pyq_2026q49.png)

"A shift-left Shift Register (SR) and a D flip-flop are connected to a synchronized clock as shown in the Figure. Assume that the SR and D flip-flops are initially cleared and the XOR gate has no propagation delay. Which of the following options gives the correct binary representation `(b7 b6 b5 b4 b3 b2 b1 b0)` of the content of the shift register immediately after the 5th clock transition (positive edge)?" (A) 00011111 (B) 10111111 (C) 00111111 (D) 11000011. The figure: `b7` feeds the D input of the flip-flop; the flip-flop output `Q` goes to an XOR whose other input is the constant 1 (so the XOR gives `Q'`), and the XOR output is the serial input of `b0`.

**Solution.** At every edge the register shifts left and `b0 ← Q'`, while the flip-flop samples `b7` (the old value). Both start at 0.

| After edge | `b7 … b0` | `Q` of the flip-flop |
|---|---|---|
| 0 | 00000000 | 0 |
| 1 | 00000001 | 0 |
| 2 | 00000011 | 0 |
| 3 | 00000111 | 0 |
| 4 | 00001111 | 0 |
| 5 | **00011111** | 0 |
| 6 | 00111111 | 0 |
| 7 | 01111111 | 0 |
| 8 | 11111111 | 0 |

The flip-flop delays `b7` by one clock, and `b7` stays 0 for the first seven edges, so `Q' = 1` is shifted in at every edge and **the register fills with ones from the right**. After the 5th edge it is `00011111`: option **(A)**; the key says **A**. (C) is the register after the **6th** edge; (B) and (D) would need a 0 inside a block of ones, which this circuit cannot make in 5 edges. (`Q` first becomes 1 after the 9th edge, and then the input `Q'` is 0.)

**Reading tip for every counter or shift-register question.** (1) Write the next-state equation of every flip-flop from the drawing, **reading each wire to its source** (a bubble means the complement output). (2) Write the successive states in a column. (3) Stop when a state repeats: that is the cycle; the states that lead into it are the unused states. (4) The output frequency is `f / (cycle length)` and its duty cycle is the fraction of the states in which it is high. (5) State the **time** at which the output is read: just **after** the edge, unless the question says otherwise.

---

## 14. Practice (answers at the end of this section)

**P1 · A ten-stage ripple counter.** A 10-stage binary ripple counter (falling-edge flip-flops, each clocked from the `Q` of the one before) has `t_pd = 8 ns` per stage and is read with a strobe 20 ns wide. (a) How long after a clock edge is the count surely settled? (b) What is the highest clock frequency? (c) What is the frequency at the last output for a 1 MHz clock? (d) What count, in binary, is shown after 1000 clock pulses from `0000000000`?

**P2 · MOD-13 by clear.** A MOD-13 counter is made from a 4-bit ripple counter and an asynchronous clear (active high). Which outputs does the decoding gate use, and how many inputs does it need? Which counts are stable? The gate has a delay of 5 ns and the clear acts 5 ns later: which unwanted state appears, and for how long?

**P3 · A MOD-5 counter with D flip-flops.** Design a synchronous counter that counts `0, 1, 2, 3, 4, 0, …` with three D flip-flops. Use the unused states 5, 6 and 7 as don't-cares. Give `D2`, `D1` and `D0` and say where each unused state goes.

**P4 · Multiplying by shifting.** An 8-bit register holds `00010011`. It shifts left and a 0 enters at the right. What does it hold after one, two and three shifts (in decimal)? After which shift is a 1 lost?

**P5 · A MOD-12 counter, three ways.** Compare a 4-bit binary counter, a 6-bit Johnson counter and a ring counter, each used as a MOD-12 counter: the number of flip-flops and the size of the gate that decodes one state.

**P6 · A six-bit LFSR.** Six flip-flops `Q5 … Q0`; `Q5` receives `Q1 ⊕ Q0` and every other bit moves one place to the right; the output is `Q0` (the polynomial is `x^6 + x + 1`). The clock is 1 MHz. (a) What is the period of the sequence? (b) How many ones and zeros are there in one period? (c) How many runs, and what are the longest runs of ones and of zeros? (d) What state follows `100000`?

<details>
<summary><b>Answers</b></summary>

- **P1:** (a) `10 × 8 =` **80 ns**. (b) `T = 80 + 20 = 100 ns`, so **10 MHz**. (c) `1 MHz / 2^10 =` **976.5625 Hz**. (d) `1000 =` **`1111101000`** (it is less than 1024, so the counter has not wrapped).
- **P2:** `13 = 1101`, so the gate is an AND of the 1-bits, `Q3 · Q2 · Q0` (a NAND for an active-low clear): **three inputs**. The stable states are **0 … 12**. The state `1101` appears for `5 + 5 =` **10 ns** and is cleared to `0000`; this is a glitch, not a count (I simulated it).
- **P3:** **`D2 = Q1 · Q0`**, **`D1 = Q1 ⊕ Q0`**, **`D0 = Q2' · Q0'`** (minimal covers with the don't-cares 5, 6, 7). The next states of `0 … 7` are `1, 2, 3, 4, 0, 2, 2, 4`: the unused states go **`5 → 2`, `6 → 2`, `7 → 4`**, so each of them joins the cycle after **one** clock (the counter is self-starting).
- **P4:** after one, two, three shifts: `00100110 =` **38**, `01001100 =` **76**, `10011000 =` **152** (the number is multiplied by 2 each time). The **4th** shift loses the leading 1: `00110000 = 48` instead of 304. Three shifts are safe.
- **P5:** **binary:** 4 flip-flops, but a state is decoded by a gate of **up to 4 inputs** (3 for states 4 … 11 when the unused states are don't-cares; 4 for states 0 … 3), and several bits change at once, so the decoded outputs can **glitch**. **Johnson:** 6 flip-flops (12 states = 2 × 6), every state decoded by a **2-input AND** and free of glitches, each output 50 % high. **Ring:** **12** flip-flops and **no** decoding gate (one output per state, duty 1/12). More flip-flops buy simpler decoding.
- **P6:** (a) the polynomial is primitive, so the period is `2^6 - 1 = 63` clocks: **63 µs**. (b) **32 ones and 31 zeros** (`2^(n-1)` and `2^(n-1) - 1`). (c) `2^(n-1) =` **32 runs**; the longest run is **6 ones** and **5 zeros**. (d) `Q5 ← Q1 ⊕ Q0 = 0 ⊕ 0 = 0` and the rest shifts right, so `100000` is followed by **`010000`** (all checked by simulation).

</details>

---

## 15. The mistakes that cost marks (checklist)

1. **Reading the count while the ripple is still running.** The outputs of a ripple counter pass through wrong counts (`0111 → 0110 → 0100 → 0000 → 1000`); read them after `n · t_pd`, or use a strobe (§3).
2. **Treating the highest clock frequency of a ripple counter as `1 / t_pd`.** It is `1 / (n · t_pd + t_s)`, and it **falls** as stages are added (§3).
3. **Going the wrong way round a ripple counter.** Count the **inversions** along each clock line: edge polarity and `Q` against `Q'`. Change one and the direction reverses; change both and it is the same (§2).
4. **"Counting from 0 to M" is `M` states.** It is `M + 1` (2026 Q27: 65 states, 7 flip-flops, not 6).
5. **Using `f / 2^i` for the output of stage `i`.** Stage 0 already halves the clock: stage `i` runs at `f / 2^(i+1)` (§1).
6. **Decoding the wrong count for a MOD-N clear.** An **asynchronous** clear decodes **`N`** and shows it as a glitch; a **synchronous** clear decodes **`N - 1`** and never shows `N` (§6.3).
7. **Using all the outputs in the clear gate.** Only the **1-bits of `N`** are needed (§4).
8. **Forgetting that a clear by gate is a glitch generator.** The decoded state exists for `t_dec + t_clr`; anything that decodes the outputs sees it (§4).
9. **A synchronous counter toggles bit `i` when only the previous bit is 1.** It needs **all** the lower bits equal to 1 (`T_i = Q_0 Q_1 … Q_(i-1)`), and for a down counter all the lower bits equal to 0 (§5).
10. **Believing that a synchronous counter has no delay problem.** The AND chain is a path from clock to `D`: `T ≥ t_cq + (n - 2) t_and + t_xor + t_su` (§5).
11. **Minimising with don't-cares and not looking at where they go.** Check the next state of every unused state: it may join the cycle (the MOD-6 counter of §6.2) or it may not (§6.2, §9, §10).
12. **Adding moduli in a cascade.** They **multiply**: `10 × 6 = 60`, not 16 (§7).
13. **Mixing the clock counts of the shift registers.** SISO `n` and `n - 1`; SIPO `n` and 0; PISO 1 and `n - 1`; PIPO 1 and 0 (§8).
14. **The direction of "right" and "left".** Follow the arrows and the number order of the drawing; the serial input of a right shift enters at the **most significant** end (§8, figures 8 and 9).
15. **Forgetting the bit that enters.** A shift needs `SR` or `SL`; the bit that leaves at the other end is lost (§8.1).
16. **Confusing a ring with a Johnson counter.** Ring: `D_0 = Q_(n-1)`, `n` states, `f / n`, duty `1 / n`. Johnson: `D_0 = Q_(n-1)'`, `2n` states, `f / 2n`, duty 50 % (§9, §10).
17. **Taking a plain ring or a Johnson counter for self-starting.** From a wrong state they never reach the wanted cycle; they need a preset, a clear or a correcting gate (§9, §10).
18. **Assuming that `n` flip-flops and a feedback gate make `n` states.** Write the next-state equations and **iterate**; count the states of the cycle (§9).
19. **LFSR lock-up.** An XOR register must not start at all-zeros; an XNOR register must not start at all-ones. The period is `2^n - 1` only for a **primitive** polynomial (`x^4 + x^2 + 1` gives cycles of 6, 6 and 3; §11).
20. **Reading an output at the wrong instant.** A synchronous output changes **after** the active edge: the value that a question wants is the one just after it unless it says otherwise (2025 Q45: 1011, not 1101).
21. **Ignoring a gate delay that the question gives, or using it where it does not matter.** Compare the ideal answer with the delayed one, and when they agree (2021 Q46) the key follows the ideal one.
22. **Taking the data-sheet `f_clock` as the speed of a counter built from the chip.** It is a pulse-width limit; a cascade of more than two HC161 chips is limited to `1 / (t_pd CLK-to-RCO + t_g)` (§12).

---

## 16. One-page formula sheet (copy this)

```
MODULUS       MOD-N: n = ceil(log2 N) flip-flops, states 0 .. N-1, f_out = f / N.  Counting from 0 TO M is M+1 states (0 to 64: 65 states, 7 flip-flops).
RIPPLE        Stage i runs at f / 2^(i+1), duty 50 %.  UP: falling-edge FFs clocked from Q, or rising-edge FFs from Q'.  DOWN: falling-edge from Q', or rising-edge from Q.
SETTLING      After an edge the outputs clear the trailing 1s from the bottom (one t_pd each) and then set the next bit.  Settle = (trailing 1s + 1) t_pd, worst n t_pd.
STROBE        f_max = 1 / (n t_pd + t_s).   4 stages, 50 ns, strobe 30 ns: T = 230 ns, 4.348 MHz.   Feeding a register: n t_pd + t_su.
MOD-N CLEAR   ASYNC clear: decode N (AND of the 1-bits of N); state N is a glitch of t_dec + t_clr.   SYNC clear or load: decode N-1; state N never appears.
              Same gate on 3 bits, Q2 Q1 = 110: async gives MOD-6, sync gives MOD-7.   Load 2^n - N and count to 2^n - 1 gives N states.
SYNC COUNTER  T0 = 1, Ti = Q0 Q1 ... Q(i-1) up, complements for down, general Ti = AND over j<i of (Qj xor M).   D: Di = Qi xor Ti.   JK: J = K = T.
              Chain: T >= t_cq + (n-2) t_and + t_xor + t_su.   Look-ahead (one wide AND per stage): T >= t_cq + t_and + t_xor + t_su.
EXCITATION    D = Q+.   T = Q xor Q+.   JK: 0 to 0 J=0 K=X, 0 to 1 J=1 K=X, 1 to 0 J=X K=1, 1 to 1 J=X K=0.   Unused states: check where they go.
BCD (JK)      J0 = K0 = 1, J1 = Q3' Q0, K1 = Q0, J2 = K2 = Q1 Q0, J3 = Q2 Q1 Q0, K3 = Q0.   Cascades multiply the moduli: 10 x 6 = 60.   0..99: 8 BCD flip-flops, 7 binary.
SHIFT REG     Clocks to load / to read out: SISO n, n-1;  SIPO n, 0;  PISO 1, n-1;  PIPO 1, 0.   Delay line: N / f_clk (20 stages, 5 MHz: 4 us).
UNIVERSAL     S1 S0 = 00 hold, 01 shift right (SR enters at Q3), 10 shift left (SL enters at Q0), 11 parallel load.   Shift left x2, shift right /2 (arithmetic: copy the sign).
RING          D0 = Q(n-1): n states, f/n, duty 1/n, one-hot, no decoding gate, NOT self-starting (2^n - n unused states).  Self-starting: D0 = NOR(Q0 .. Q(n-2)).
JOHNSON       D0 = Q(n-1)': 2n states, f/2n, duty 50 %, one bit changes per clock, 2-input AND decodes any state, NOT self-starting for n >= 3 (clear it).  n = 2: all 4 states used.
              Flip-flops for 8 states: binary 3, Johnson 4, ring 8.
LFSR          Q(n-1) <- XOR of the taps, shift right, output Q0.  Polynomial x^n + sum of x^t.  Maximal (primitive): period 2^n - 1, 2^(n-1) ones, 2^(n-1) - 1 zeros,
              2^(n-1) runs, longest run n ones and n-1 zeros.  XOR: lock-up 00..0.  XNOR: lock-up 11..1.  Maximal tap sets, n = 2..8: 1, 2, 2, 6, 6, 18, 16.
ROUTINE       Next-state equations from the drawing, iterate from the stated state, find the cycle and the unused states, divide the clock by the cycle length, read the output just AFTER the edge.
HC161 4.5 V   t_su(ENP, ENT) 34 ns, t_h 0, f_clock 31 MHz = 1/(2 t_w);  cascaded: 1 / (43 + 12 ns) = 18.18 MHz.   HC4040: f_CLK 28 MHz, t_w 18 ns, CLR high 14 ns.
PYQ           2019 Q25: 4.   2021 Q46: 5.   2023 Q63: 250 (500 also accepted).   2024 Q42: B.   2025 Q45: A (1011).   2026 Q27: B (7 flip-flops).   2026 Q49: A (00011111).
```

---

## 17. Self-test before you move to D10

You are ready if you can, **without looking**:

- [ ] give the modulus, the number of flip-flops and the output frequency of a counter, and avoid the "0 to M" trap
- [ ] wire a ripple counter to count up and to count down, in all four ways, and say which flip-flop edge clocks which
- [ ] write the staircase of wrong counts after any clock edge, and compute the settling time and the highest clock frequency
- [ ] build a MOD-N counter from a clear, say which outputs the gate needs, and explain the glitch
- [ ] tell an asynchronous clear from a synchronous one: which state the gate decodes in each
- [ ] write `T_i` for an up, a down and an up/down synchronous counter, and the D and JK forms
- [ ] find the clock limit of a synchronous counter with an AND chain and with look-ahead
- [ ] design a MOD-N synchronous counter (state table, excitation, K-maps with don't-cares) and say where the unused states go
- [ ] draw a decade counter, say where its unused states go and give the modulus of a cascade
- [ ] give the clock counts of SISO, SIPO, PISO and PIPO, the delay of a delay line and the modes of a universal register
- [ ] describe a ring and a Johnson counter, and say why neither starts by itself and how to repair each
- [ ] decode any state of a Johnson counter with two inputs
- [ ] write the sequence of a 3- or 4-bit LFSR, find its period, and say what the lock-up state is for XOR and for XNOR
- [ ] solve 2019 Q25, 2021 Q46, 2023 Q63, 2024 Q42, 2025 Q45, 2026 Q27 and 2026 Q49 from the paper
- [ ] score at least 17/20 on `DE09_Conceptual_Questions.md`

**D10 preview: finite state machines.** Every circuit of this day is a **state machine**: a set of flip-flops, a next-state function and an output function. A counter is a state machine with no input; a shift register with feedback is one too. D10 adds **inputs** and **outputs** and gives the two standard models: the **Moore** machine (the output depends only on the state) and the **Mealy** machine (the output also depends on the input). You will read a **state diagram** and a **state table**, **analyse** a given circuit (the "iterate from the stated state" routine of §13 is exactly that), **design** a machine for a **sequence detector** with overlap, and reduce and encode its states. The past-year questions on state machines are the next set.

---

## 18. Sources and further reading

**Pages read for this note.** Several pages lose their figures in text extraction, so I mark what I viewed as page images and what I read only as text. Every statement that matters was also checked in this repository.

- **Gate-O-Pedia notes** (`01_Notes/GateOPedia_EC_ShortNotes_PW_2022.pdf`; footer "GATE WALLAH ELECTRONICS & COMMUNICATION HANDBOOK"), **pp. 5.55 – 5.66** (PDF pages 355 – 366), **all twelve viewed as page images** and as text; the strobe formula on p. 5.60 and Fig. 4.33 were also viewed enlarged. They contain: the four shift-register types, the universal register with its mode table, the delay line `Δt = N × 1/f_c` and the serial link (pp. 5.55 – 5.58); the asynchronous (ripple) counter, the strobe formula and the three disadvantages (pp. 5.59 – 5.60); the "modulo-6" down counter, Fig. 4.33 (p. 5.60); the BCD ripple counter (p. 5.61); the synchronous counter, its six design steps and two worked designs with K-maps, one with JK and one with D flip-flops (pp. 5.62 – 5.66). **Things found wrong or loose on those pages:** (1) on **p. 5.55** the text says "temporal code … parallel form is called **special** code", which should be *spatial* code; (2) on **p. 5.57** a stray caption "Fig. 4.28. Second form of serial adder" interrupts a sentence of the universal-register text; (3) on **p. 5.60** the **formula** `f_max` is a picture, not text, so the extracted text lacks it (the worked example confirms `1 / (n · t_pd + t_s)`); (4) **p. 5.60, §4.11.2 "Modulo-6 Asynchronous Down Counter", Fig. 4.33**: as I read the page image (the three `Q̄` outputs go into the NAND that drives the preset), the counter has the stable states **7 … 1**, a **MOD-7 down counter** with `000` as a spike; decoding `001` instead would give six states. I verified this reading by simulation, but it is my reading of a small drawing; (5) on **p. 5.61** the sentences on the BCD ripple counter and its Fig. 4.35 are hard to follow, and I derived the behaviour of a decade counter by simulation instead (§7); (6) on **p. 5.62** the sentence "The output Q0 … changes whenever Q0 changes from 1 to 0" should name `Q1`; (7) **p. 5.59** lists the ring, twisted-ring and sequence counters among the kinds of counter, but **no page up to 5.66 treats them**, and the notes have **nothing** on LFSRs, on the four wirings of a ripple counter, on MOD-N counters by clear, on synchronous against asynchronous clear, or on real parts.
- **Wikipedia, read as text extracts, in part:** *Counter (digital)*, *Shift register*, *Linear-feedback shift register* (the taps, the Fibonacci and Galois forms, XNOR, maximal length, the run properties, the applications) and *Ring counter* (the article that the *Johnson counter* page leads to: the one-hot ring, the self-initializing circuit, the Johnson counter, the constant propagation delay, the uses). **Failed:** the separate fetch of *Ring counter* returned nothing, so I used the extract that came with the Johnson counter page.
- **Texas Instruments data sheets,** read as **extracted text** (the timing and switching tables and the description paragraphs only): **SN74HC4040** (SCLS160E, March 2022), **SN74HC161** (SCLS297D, September 2003), **SN74HC163** (SCLS298D, October 2003) and **SN74HC193**. **Not usable:** the extracted text of the **CD4017B** was garbled, and the **SN74HC194** download failed; nothing in this note rests on either. In the HC4040 switching table the extracted `f_max` row shows the unit "ns", which is a unit typo of the sheet or of the extraction; I used the `f_CLK` row of the timing table (MHz).
- **The past-year questions:** the question papers and the answer keys in `02_Previous_Year_Papers/` for 2019, 2021, 2023, 2024, 2025 and 2026. The 2019 – 2021 papers have **no text layer**: I found **2019 Q25 and 2021 Q46 on page images**, so **a counter or shift-register question in those years may have been missed**. Keys: 2019 Q25 **4** (1 mark), 2021 Q46 **5** (2), 2023 Q63 **250 to 250 or 500 to 500** (2), 2024 Q42 **B** (2), 2025 Q45 **A** (2), 2026 Q27 **B** (1), 2026 Q49 **A** (2). Three published solutions of 2021 Q46 were compared: two print 5 and one prints 4 without working.

**Not on those pages, so derived here and verified in this repository** (`tools/verify_de09.py` with `tools/de09_lib.py`, built on `tools/de07_lib.py`, `tools/de08_lib.py` and `tools/arith_lib.py`; figures by `tools/make_figures_de09.py`): the number of flip-flops for 11 moduli; the frequency and duty of every output of a ripple counter; the four wirings; the settling time and the staircase for all 16 transitions; the highest clock frequency; MOD-2 … MOD-15 by clear and the glitch; synchronous counters of 3 – 5 bits with a chain and with look-ahead, up and down; the MOD-6 and the decade designs with their unused states; synchronous against asynchronous clear; the four shift-register types, delay lines of 4 and 32 stages and the universal register; the ring (all 16 states, plain and self-starting) and the Johnson counters of 2 – 6 bits; the maximal LFSRs of 2 – 8 bits, the sequences and run lengths, XOR against XNOR, a non-primitive polynomial and the Galois form; the numbers of the data sheets; the seven past-year questions (and the dependence of 2021 Q46 on the clock phase); Gate-O-Pedia's Fig. 4.33 as I read it; and the 20 conceptual questions and 6 practice problems.

**Limits.** All the simulations use an **integer-tick transport-delay model** (every pulse passes; there is **no minimum pulse width**, no swallowing of short pulses, no wire delay, no loading and **no metastability**). Therefore the **real hazard of a clear by gate**, that the first flip-flop to clear removes the decoded condition before the others have cleared (and the minimum clear pulse the HC4040 asks for), is **stated from general knowledge and the data sheet, not simulated**. The setup limits of §5 hold in the model for the delays stated, with a change exactly at `t_su` before the edge counted as legal. The Galois and Fibonacci registers were checked for **period and for a different state sequence**; the statement that the Galois register with mirrored taps gives the same output stream apart from a time shift is **Wikipedia's, not checked here**. 2021 Q46 depends on the unstated phase of the clock (5 edges for a first edge at 0 to 1 ns, 4 for 1.25 to 1.75 ns) and **2023 Q63 is ambiguous as drawn** (the key accepts two answers). The data-sheet numbers are those of the rows quoted, at 4.5 V and 50 pF, and the HC193 and HC163 were read only for the sentences quoted. **I did not read a textbook for this note.**

**Recommended practice:** the counters and registers chapters of M. Morris Mano, *Digital Design*, and of J. F. Wakerly, *Digital Design: Principles and Practices*, and an NPTEL digital-circuits course for more counter-design, shift-register and LFSR problems; I did **not** read them for this note.
