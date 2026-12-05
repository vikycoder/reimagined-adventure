# Digital Day 7 — Latches and Flip-Flops

**Covers:** how a loop of gates remembers a bit (the bistable loop, the metastable point, even and odd rings) · the SR latch from NOR gates (set, reset, hold, `S = R = 1`, the release race) · the `S'R'` latch from NAND gates and switch debouncing · the gated SR latch and the gated D latch (level-sensitive, transparent) · the D latch as a multiplexer with feedback (its hazard, the consensus term, the Earle latch) · latch or flip-flop, level or edge, and how to read the symbols · characteristic tables, characteristic equations, state diagrams and excitation tables of the SR, JK, D and T types · converting one flip-flop into another (all 12 conversions) · the race-around condition · the master-slave flip-flop and "ones catching" · edge-triggered D flip-flops (two latches, and the six-NAND form of the 74'74) · asynchronous preset and clear · the two past-year questions 2026 Q35 and 2022 Q43
**Matches:** D7 of `03_Study_Plans/Digital_Electronics_13_Day_Plan.md` (Gate-O-Pedia pp. 5.43 – 5.51 and 5.54 – 5.55; **the notes give the tables and the symbols but not the timing of the latch circuits, the hazard of the multiplexer latch, "ones catching", the six-NAND flip-flop or the preset and clear behaviour; those come from the data sheets and Wikipedia and are verified here**)
**Time:** about 6 hours in total
**Companion:** `DE07_Conceptual_Questions.md`, 20 GATE-style conceptual questions with solutions
**Needs from earlier days:** D2 (NAND and NOR as universal gates), D3 (static hazards §8 and the consensus term), D4 (transistor counts of NAND and NOT gates), D5 (the XOR gate), D6 (the multiplexer and its hazard, §12: a latch is a multiplexer whose output is fed back).

> **Why this day matters.** Two past-year questions sit directly on this day: **2026 Q35** (1 mark: a negative-edge JK flip-flop with `J = K = 1` and a 10 cycles/s clock; the output frequency is 5) and **2022 Q43** (2 marks: a bit of a 2-bit counter drives `J` and `K` of a JK flip-flop on the same clock; the output is `f₀/4` with a 50 % duty cycle), **3 marks** in all. Both are solved by one idea: *a JK flip-flop with `J = K = x` toggles at every active clock edge that finds `x = 1`* (§14). But the day is worth far more than its 3 marks: every counter and shift-register question of D9, every state-machine question of D10, every timing question of D8 (setup time, hold time, clock-to-Q) and the bit cell of every memory of D12 is built from the parts of this day. The GATE 2027 syllabus in this repository (`00_Syllabus/GATE2027_EC_Syllabus.pdf`) names **"latches and flip-flops"** under sequential circuits. Read §1 – §6 as the *why* (how gates remember, why a latch is transparent, why "edge-triggered" needs more than a latch), §7 – §9 as the *tables you must be able to write in two minutes* (characteristic, excitation, conversions) and §10 – §13 as the *traps* (race-around, ones catching, the asynchronous inputs).

Every number in this note is recomputed by `tools/verify_de07.py`, which uses an event-driven **gate-level simulator with feedback** written for this day (`tools/de07_lib.py`; gates with delays and two delay models: *transport*, in which every pulse passes, and *inertial*, in which a pulse shorter than the gate delay is swallowed). It checks the NOR and NAND latches on every input and state, the release race with equal and unequal delays, the debouncing run, the gated latches on hundreds of random steps, the multiplexer latch on 64 delay combinations in both models, the characteristic and excitation tables, all twelve flip-flop conversions on every input and every state (and their minimal expressions by Quine–McCluskey with don't-cares), race-around for pulse widths of 2 to 60 gate delays, the master-slave and edge-triggered JK flip-flops (including ones catching), the master-slave and six-NAND D flip-flops over 360 clock edges each, the 74'74 function table on all 32 combinations, and the two past-year questions by simulating their circuits. Every figure asserts the numbers it draws.

## How to use this note

| Step | What | Time |
|---|---|---|
| 1 | Read §1 – §3 (the bistable loop, the NOR and NAND latches, debouncing). **Cover the page and redo the set / hold / reset run of §2.2** | 60 min |
| 2 | Read §4 – §6 (gated and D latches, the multiplexer latch and its hazard, the symbols) | 55 min |
| 3 | Read §7 – §9 (characteristic and excitation tables, conversions). **Rebuild the tables of §7 and §8 and two conversions of §9 with the page covered** | 70 min |
| 4 | Read §10 – §13 (race-around, master-slave, edge-triggered D, preset and clear) | 60 min |
| 5 | Do §14: the two past-year questions. Try each from the paper first | 20 min |
| 6 | Do §15 practice problems, then read §16 (mistakes) | 50 min |
| 7 | Take the **20 conceptual questions** (timed, then review the ones you missed) | 40 min |
| 8 | Copy §17 onto your Digital formula sheet | 10 min |

---

## 1. The bistable loop: memory from feedback

### 1.1 Two inverters in a ring

Connect the output of an inverter to the input of a second one, and the output of the second back to the input of the first (panel a of the figure). Call the two nodes `A` and `B`. The loop demands `B = A'` **and** `A = B'` at the same time, and there are exactly two logic solutions:

| State | `A` | `B` | Stored bit |
|---|---|---|---|
| 1 | 0 | 1 | `B = 1` (say "1") |
| 2 | 1 | 0 | `B = 0` (say "0") |

Nothing in the circuit prefers one state to the other, so it **remembers whichever state it was put in**: one bit of memory. This is the whole idea of a latch; everything else in this day is a way of *writing* the bit and of *deciding when* to write it.

![The bistable loop](figures/de07_bistable.png)

### 1.2 Why two states are stable and the third is not

Panel (b) draws the two transfer curves `B = f(A)` and `A = f(B)` of real inverters (a smooth curve whose slope is steep near the middle). The loop is self-consistent where the curves cross. With a gain (slope magnitude) above 1 at the middle there are **three** crossings; I checked gains of 1.5 and 4 (three crossings) and 0.5 (one crossing). The two outer crossings, `(A, B) = (0, 1)` and `(1, 0)`, are **stable**: a small disturbance is made smaller each time it goes round the loop (the loop slope has magnitude below 1 there). The middle crossing, at `A = B = V_DD/2` for a symmetric pair, is **metastable**: the loop slope is above 1, so a tiny disturbance grows until the loop falls into one of the two stable states. A latch released at the wrong moment can therefore sit near mid-level for a while before it decides; D8 comes back to this when it meets setup and hold times.

### 1.3 Even rings remember, odd rings oscillate

The same argument works for any ring of an **even** number of inverting gates; a ring of an **odd** number has **no** consistent logic state. I checked rings of 1 to 6 inverters: the even rings have **2** consistent states, the odd rings **0** (panel c). An odd ring oscillates, with a period of **`2·n·t`** for `n` gates of delay `t`: three gates of 0.1 ns give 0.6 ns, five give 1.0 ns, so **five inverters of 100 ps oscillate at 1 GHz**. An even ring just holds. The two ideas return in §2.3: a latch released from `S = R = 1` starts in the one state its loop forbids (`Q = Q'`), and two equally fast gates then flip that state back and forth.

### 1.4 What is missing: a way to write

A ring of inverters has no input. Replace the two inverters by two NOR (or NAND) gates: the second input of each gate can then **override the loop** and force the stored bit. That is the SR latch.

---

## 2. The SR latch from NOR gates

### 2.1 The circuit and what it does

![The NOR latch](figures/de07_nor_latch.png)

Two NOR gates are cross-coupled (panel a): `Q = (R + Q')'` and `Q' = (S + Q)'`. A NOR gate with one input at 1 is **stuck at 0**; with its other input at 0 it is just an inverter. So:

| `S` | `R` | Next `Q` | Action |
|---|---|---|---|
| 0 | 0 | `Q` | hold (both gates are inverters: the loop of §1) |
| 0 | 1 | 0 | reset: `R = 1` forces `Q = 0`, then `Q' = 1` |
| 1 | 0 | 1 | set: `S = 1` forces `Q' = 0`, then `Q = 1` |
| 1 | 1 | `Q = Q' = 0` | **not allowed**: both outputs 0, so `Q'` is no longer the complement of `Q` |

The next state is **`Q⁺ = S + R'Q`**, valid only when **`S·R = 0`** (the combination `S = R = 1` is the "restricted" or "forbidden" one). I verified the four rows from both old states, and that a set pulse followed by `S = 0` stays set and a reset pulse followed by `R = 0` stays reset.

### 2.2 It remembers

Panel (b) shows a simulated run (each NOR gate takes 0.4 units). A pulse on `S` sets the latch; a second `S` pulse changes **nothing**; a pulse on `R` resets it; a second `R` pulse changes nothing. Only the *first* pulse of each kind does anything, which is exactly what memory means: the output depends on what happened, not on the present input alone. The last event of the run (`S = R = 1`, both outputs 0, then `S` falls first and `R` last) ends in the reset state; §2.3 explains why.

### 2.3 The release race: why `S = R = 1` is dangerous

The trouble is not the state `S = R = 1` itself (both outputs are simply 0) but **leaving it**. When both inputs return to 0, both NOR gates see `(0, 0)` and both try to rise to 1; each output then drives the *other* gate low again. I simulated three ways of leaving the state (figure below, `S = R = 1` until `t = 6`):

![The release race](figures/de07_sr_release.png)

- **(a) Equal delays, both inputs fall at the same instant.** Both outputs rise together, then fall together, and so on: the latch **oscillates** (two inverters in a ring, started in the inconsistent state `Q = Q'`, §1.3). It never settles.
- **(b) Unequal delays, same release.** The **faster gate wins**: its output rises first and holds the other gate low, so the latch settles. I tried delay pairs of 1.0 against 1.5, 2.0 and 3.0 (both ways round) and the faster gate's output always went to 1.
- **(c) One input falls first.** If `S` falls first and `R` later the latch passes through `S R = 01` and ends **reset** (`Q = 0`); if `R` falls first it ends **set** (`Q = 1`). The input that stays at 1 **longest** wins; no race.

So the final state after a simultaneous release is decided by tiny delay differences, not by the inputs: it is **unpredictable** (in a real latch it can even sit near the metastable level of §1.2 for a while, which Wikipedia describes as a race condition). The rule: **never take `S` and `R` from 1 to 0 together**. This is also why the "forbidden" state of a JK or SR flip-flop is a problem of *design*, not a harmless entry in a table.

---

## 3. The S'R' latch from NAND gates, and switch debouncing

### 3.1 Same latch, active-low inputs

![Debouncing a switch](figures/de07_debounce.png)

With two cross-coupled NAND gates, `Q = (S'·Q')'` and `Q' = (R'·Q)'`, a NAND gate with one input at 0 is stuck at 1, so the inputs are **active low**:

| `S'` | `R'` | Next `Q` | Action |
|---|---|---|---|
| 1 | 1 | `Q` | hold |
| 0 | 1 | 1 | set |
| 1 | 0 | 0 | reset |
| 0 | 0 | `Q = Q' = 1` | **not allowed** (both outputs 1) |

It is the NOR latch with `S = (S')'` and `R = (R')'`. I verified all four rows from both old states. The release race of §2.3 appears again when both inputs return to 1 together (with equal delays the outputs oscillate; with unequal delays the faster gate wins). Gate-O-Pedia (p. 5.46) says this latch "is said to be set-dominant" (the sentence is cut off on the page); for the plain two-NAND circuit, `S' = R' = 0` makes **both** outputs 1, which is not a set state, so I do not use the word.

### 3.2 Debouncing a mechanical switch

A mechanical contact **bounces**: when it closes it makes and breaks the connection several times in a millisecond or so. Connect a single-pole, **double-throw** switch to an `S'R'` latch as in panel (a): each contact has a pull-up resistor and the pole is grounded, so the contact the pole touches gives a 0 on its line. Move the pole from the `R'` contact to the `S'` contact (panel b): `S'` bounces three times (**7 transitions** in the run I simulated, with gate delays of 0.01 ms against bounce pulses of 0.5 to 1 ms) but the latch output `Q` makes **exactly one transition**. The first touch of `S'` sets the latch; every later bounce either repeats `S'R' = 01` (set again: no change) or gives `S'R' = 11` (hold). The same happens when the switch is thrown back: `R'` bounces and `Q` still makes exactly one transition. The switch must have **both** contacts: while the pole is in flight both lines are 1 and the latch holds. Gate-O-Pedia (p. 5.47) names switch bouncing as the application of this latch.

---

## 4. The gated SR latch and the gated D latch

### 4.1 Adding an enable

A **gated** (or *clocked*, *level-sensitive*) SR latch puts a gate in front of each input, controlled by an enable `E` (Gate-O-Pedia calls it `C`). With AND gates in front of a NOR latch (the circuit of its Fig. 4.6) the latch sees `S·E` and `R·E`; with NAND gates in front of an `S'R'` latch (its Fig. 4.8) it sees `(S·E)'` and `(R·E)'`. For `E = 0` the latch **holds**; for `E = 1` it behaves as the latch of §2 or §3. I checked the AND-NOR version on 300 random steps: `Q` follows `S` and `R` only while `E = 1` and holds while `E = 0`. With the NAND version `S = R = 1` and `E = 1` gives `Q = Q' = 1` (the last row of the table on p. 5.48, where the columns `S` and `R` are headed `J` and `K`).

### 4.2 The D latch: remove the forbidden state

In the two useful rows of the SR latch (`S R = 10` and `01`) `R` is the complement of `S`. Feed `S = D` and `R = D'` through an enable and the forbidden combination can never occur (panel a of the figure):

![The gated D latch](figures/de07_d_latch.png)

```
S' = (D·E)'          R' = (E·S')' = (E·D')'          Q = (S'·Q')'        Q' = (R'·Q)'
```

It needs **four NAND gates and no inverter** (the second gate takes `S'` instead of `D'`: `E·S' = E·(D' + E') = E·D'`). The function table is panel (b):

| `E` | `D` | Next `Q` | Mode |
|---|---|---|---|
| 0 | X | `Q` | closed: holds |
| 1 | 0 | 0 | transparent |
| 1 | 1 | 1 | transparent |

**`Q⁺ = E·D + E'·Q`.** While `E = 1` the latch is a wire from `D` to `Q`: **it is transparent**, whatever `D` does reaches `Q` (after the gate delays). When `E` falls, the latch keeps the value `D` had. I checked it on 400 random steps (`Q = D` while `E = 1`, `Q` held while `E = 0`, `Q'` equal to the complement of `Q` at every sample). A 2-unit glitch on `D` while the latch is **open** comes out on `Q` as a glitch (two transitions); the same glitch while the latch is **closed** does nothing.

### 4.3 Counting the changes of a latch output

Panel (c): `E` is high in `[0, 10)` and `[20, 30)`, and `D` changes at 2, 4, 6, 12, 15, 18, 24 and 26 ms (it starts at 0 and `Q` starts at 0). `Q` follows `D` at 2, 4 and 6 (three changes). The latch closes at 10 and keeps `Q = 1`: the changes of `D` at 12, 15 and 18 **never reach `Q`**. At 20 the latch **opens** and `Q` jumps to the value `D` has *now*, 0 (a fourth change, although `D` did not move at that instant). Then `Q` follows `D` at 24 and 26. **Six changes** of `Q`, at 2, 4, 6, 20, 24 and 26. A positive-edge-triggered D flip-flop given the same `D` and the same `E` as its clock looks at `D` only at the rising edge at 20 ms, where `D = 0`: **`Q` never changes (0 changes)** (verified). This is the difference between a level and an edge (§6).

### 4.4 Where latches are used

Gate-O-Pedia (p. 5.45) says latches are used to hold data temporarily, for example between an external source and a shared data bus. The Texas Instruments SN74LS75 "4-bit bistable latch" data sheet (page 1, which I viewed) describes exactly the behaviour of §4.2: the information present at a data input is transferred to `Q` when the enable is high and `Q` **follows the data input as long as the enable remains high**; when the enable goes low, the information present at the transition is **retained** until the enable goes high again.

---

## 5. The D latch as a multiplexer with feedback: the hazard of D6 returns

### 5.1 One multiplexer is a latch

![The multiplexer latch and its hazard](figures/de07_mux_latch.png)

`Q⁺ = E·D + E'·Q` is a **2:1 multiplexer** (D6 §1) with select `E`, data inputs `D` (for `E = 1`) and **its own output `Q`** (for `E = 0`): the output is fed back to the data input that is chosen while `E = 0`. Panel (a): an AND gate for `E·D`, an inverter and an AND gate for `E'·Q`, an OR gate, with `Q` fed back. The state is steady exactly when `Q = D` (for `E = 1`) or for any `Q` (for `E = 0`): I checked all 8 combinations of `(E, D, Q)`. A latch is therefore a very small circuit; the question is whether it is a *safe* one.

### 5.2 The hazard

Panel (b) is the Karnaugh map of `Q⁺`. For `D = Q = 1` the cell with `E = 1` is covered by the loop `E·D` and the cell with `E = 0` by the loop `E'·Q`, but **no single loop covers both**: this is the static-1 hazard of D3 §8 and D6 §12. When `E` falls with `D = Q = 1`, the term `E·D` falls after one AND delay but `E'·Q` rises only after the inverter and AND delays, so for a moment both AND outputs are 0 (the width of that interval is the inverter delay) and the OR gate output `Q` **dips to 0** unless the gate swallows a pulse that short. In a multiplexer that is a harmless glitch. In a latch it is **fatal**, because `Q` is fed back: once `Q` has dropped, the term `E'·Q` is 0 as well, and the stored 1 is **lost** (panel c), or the glitch **circulates round the loop** and `Q` oscillates (panel d). I simulated `D = Q = 1` with `E` falling for 64 combinations of delays (inverter, AND and OR gate, each 1 to 4 units):

| Delay model | Result for the plain latch `Q = E·D + E'·Q` |
|---|---|
| Transport (every glitch passes) | 54 oscillate, 10 lose the stored 1, **none** is clean |
| Inertial (glitches shorter than a gate delay are swallowed) | 24 clean, 6 glitch and recover, 30 lose the 1, 4 oscillate |

In the inertial model the stored 1 is disturbed exactly when the **inverter delay is at least the OR-gate delay** (the dip is that wide). With `D = Q = 0` the circuit is never disturbed.

### 5.3 The cure: the consensus term

Add the redundant product `D·Q` (dashed in panels a and b): **`Q⁺ = E·D + E'·Q + D·Q`**. The function is unchanged (checked on all 8 combinations), but with `D = Q = 1` the new term is 1 during the whole change, so `Q` never moves: **64 combinations out of 64 clean, in both delay models** (panel e). This three-term form is the **Earle latch**; Wikipedia states that the Earle latch is hazard-free and that omitting its middle NAND gate (the `D·Q` term) gives the "polarity hold latch", which is "susceptible to logic hazard". The four-NAND D latch of §4.2 does not have this problem: I disturbed it with `E` falling while `D = Q` for 256 delay combinations, both values of `D` and both models, **0 disturbances in 1024 runs** (in this model the enable reaches both enable gates at the same instant; clock skew is outside it).

---

## 6. Latch or flip-flop? Level or edge? Reading the symbols

![Symbols of latches and flip-flops](figures/de07_symbols.png)

| | Latch | Pulse-triggered (master-slave) | Edge-triggered flip-flop |
|---|---|---|---|
| Looks at its inputs | during the whole active level of the enable | during the whole active level of the clock | only at the active clock edge (within the setup and hold times) |
| Output changes | at any time while the enable is active (transparent) | after the pulse ends | just after the active edge |
| Symbol | no triangle; an enable `E` or `C` | the mark at the outputs "postponed until the pulse ends" | a triangle at the clock pin |
| In this note | SR, `S'R'`, gated SR, D latch; the 74'75 | master-slave JK (§11); the 74'73 | the 74'74 (D) and 74'112 (JK) (§12) |

Four rules for reading a symbol: (1) a **triangle** at the clock pin (the *dynamic input indicator*) means the device looks at its inputs only at a clock **edge**; (2) a **bubble before the triangle** means the **falling** edge is the active one, **no bubble** means the rising edge (Gate-O-Pedia, p. 5.48); (3) a bubble on any other pin means that input is **active low** (`S'`, `R'`, `PRE'`, `CLR'`); (4) **no triangle** and an enable `E` mean a **latch**, transparent while `E` is active. Gate-O-Pedia (p. 5.44) states the contrast as latches being level-sensitive and flip-flops edge-sensitive, and that is how GATE uses the words: a **flip-flop is edge-triggered**, a latch is level-sensitive. (Older books call a clocked latch a "level-triggered flip-flop"; that is the circuit of §4 and §10.)

The Texas Instruments data sheet of the SN7473 and SN74LS73A (page 1, which I viewed) shows why the distinction matters: "The '73 … are positive pulse-triggered flip-flops. J-K input is loaded into the master while the clock is high and transferred to the slave on the high-to-low transition. For these devices the J and K inputs must be stable while the clock is high. The 'LS73A contains two independent negative-edge-triggered flip-flops. The J and K inputs must be stable one setup time prior to the high-to-low clock transition for predictable operation." Both change their output at a falling clock edge, yet only the second looks at `J` and `K` *at* that edge (§11.3).

---

## 7. The four flip-flop types: tables, equations, state diagrams

From here on the inputs are read at the **active clock edge** (or, for a latch, while it is open) and `Q⁺` is the next state.

### 7.1 Characteristic tables and equations

| Type | Inputs | Behaviour | Characteristic equation |
|---|---|---|---|
| SR | `S R` | `00` hold, `01` reset (`Q⁺ = 0`), `10` set (`Q⁺ = 1`), `11` not allowed | `Q⁺ = S + R'Q`, with `S·R = 0` |
| JK | `J K` | `00` hold, `01` reset, `10` set, `11` **toggle** (`Q⁺ = Q'`) | `Q⁺ = J·Q' + K'·Q` |
| D | `D` | `Q⁺ = D` (a delay: the output is the input of one clock earlier) | `Q⁺ = D` |
| T | `T` | `0` hold, `1` toggle | `Q⁺ = T ⊕ Q = T·Q' + T'·Q` |

The complete eight-row table of the JK flip-flop (the same as on Gate-O-Pedia p. 5.49), which I checked against the equation on every row:

| `J` | `K` | `Q` | `Q⁺` |
|---|---|---|---|
| 0 | 0 | 0 | 0 |
| 0 | 0 | 1 | 1 |
| 0 | 1 | 0 | 0 |
| 0 | 1 | 1 | 0 |
| 1 | 0 | 0 | 1 |
| 1 | 0 | 1 | 1 |
| 1 | 1 | 0 | 1 |
| 1 | 1 | 1 | 0 |

Facts to remember: the SR equation is `S + R'Q`, **not** `S + RQ` (the bar on `R` is the reset), and it holds only for `S R = 0`; the JK flip-flop is the SR flip-flop with the forbidden state turned into a **toggle** by two feedback loops (`S = J·Q'`, `R = K·Q`, §9); the T flip-flop is a JK flip-flop with `J = K = T`; the D flip-flop is an SR flip-flop with `S = D`, `R = D'` (the forbidden pair never occurs). Gate-O-Pedia (p. 5.54) calls the JK flip-flop the "universal flip-flop", because every other type can be built from it (§9).

### 7.2 State diagrams

![State diagrams](figures/de07_state_diagrams.png)

Each arrow is labelled with the inputs that cause the move, `X` meaning "either value": for the SR flip-flop `0 → 0` needs `S R = 0X`, `0 → 1` needs `10`, `1 → 0` needs `01`, `1 → 1` needs `X0`. A state diagram is the same information as the excitation table of §8, drawn as a picture; it is the form in which flip-flops reappear in D10.

---

## 8. Excitation tables: what inputs give a wanted transition

The characteristic table answers "given the inputs, what is `Q⁺`?". The **excitation table** answers the question a designer asks: "I want to go from `Q` to `Q⁺`: which inputs do I apply?".

| `Q` → `Q⁺` | SR: `S R` | JK: `J K` | D: `D` | T: `T` |
|---|---|---|---|---|
| 0 → 0 | 0 X | 0 X | 0 | 0 |
| 0 → 1 | 1 0 | 1 X | 1 | 1 |
| 1 → 0 | 0 1 | X 1 | 0 | 1 |
| 1 → 1 | X 0 | X 0 | 1 | 0 |

How to rebuild it without memorising: **D**: the input *is* the next state, `D = Q⁺`. **T**: toggle exactly when the state changes, `T = Q ⊕ Q⁺`. **JK**: to *stay at 0* you may apply hold (`J K = 00`) or reset (`01`), so `K` is free (`0 X`); to *go 0 → 1* apply set (`10`) or toggle (`11`), so `K` is free (`1 X`); to *go 1 → 0* apply reset (`01`) or toggle (`11`), so `J` is free (`X 1`); to *stay at 1* apply hold or set, so `J` is free (`X 0`). **SR** has only hold, set and reset (`11` is never used): to *stay at 0* apply hold (`S R = 00`) or reset (`01`), so `S = 0` and `R` is free (`0 X`); to *go 0 → 1* only set (`10`) works; to *go 1 → 0* only reset (`01`) works; to *stay at 1* apply hold (`00`) or set (`10`), so `R = 0` and `S` is free (`X 0`). I counted the don't-cares: **SR 2, JK 4, D 0, T 0, six in all**. The table is the same as Gate-O-Pedia p. 5.51.

---

## 9. Converting one flip-flop into another

### 9.1 The method (Gate-O-Pedia p. 5.55)

You *have* flip-flop A and you *want* flip-flop B. (1) Write the **characteristic table of B** (the next state `Q⁺` for every input of B and every `Q`). (2) Write the **excitation table of A** (§8). (3) For each row, take the input A needs for the transition `Q → Q⁺` of that row: this gives each input of A as a function of the inputs of B and of `Q`. (4) **Minimise** with a K-map, using the don't-cares. (5) Draw the circuit, with `Q` and `Q'` taken from the flip-flop itself.

**Worked example: a JK flip-flop from a T flip-flop.** The rows are `(J, K, Q)`; for each, `T = Q ⊕ Q⁺` with `Q⁺` from the JK table:

| `J K Q` | 000 | 001 | 010 | 011 | 100 | 101 | 110 | 111 |
|---|---|---|---|---|---|---|---|---|
| `Q⁺` | 0 | 1 | 0 | 0 | 1 | 1 | 1 | 0 |
| `T = Q ⊕ Q⁺` | 0 | 0 | 0 | 1 | 1 | 0 | 1 | 1 |

`T = 1` for the rows `011, 100, 110, 111`, that is minterms 3, 4, 6, 7. The K-map groups `{4, 6}` (`J = 1`, `Q = 0`) and `{3, 7}` (`K = 1`, `Q = 1`): **`T = J·Q' + K·Q`**, two AND gates and one OR gate, no inverter.

### 9.2 All twelve conversions

| You want ↓ / you have → | SR | JK | D | T |
|---|---|---|---|---|
| **SR** | — | `J = S`, `K = R` | `D = S + R'Q` | `T = S·Q' + R·Q` |
| **JK** | `S = J·Q'`, `R = K·Q` | — | `D = J·Q' + K'·Q` | `T = J·Q' + K·Q` |
| **D** | `S = D`, `R = D'` | `J = D`, `K = D'` | — | `T = D ⊕ Q` |
| **T** | `S = T·Q'`, `R = T·Q` | `J = K = T` | `D = T ⊕ Q` | — |

![Six of the conversions](figures/de07_conversions.png)

I verified every one of the twelve **exhaustively** (the converted flip-flop gives the right next state for every input and every `Q`, and the SR flip-flop being used never receives the forbidden `S R = 11`), and I checked that the **minimal** expression of each input found by Quine–McCluskey with the don't-cares equals the one printed above. Observations that save time in the exam: JK from anything needs `J·Q' + K·Q`-type logic (the feedback of `Q` and `Q'` is what removes the forbidden state or creates the toggle); D from JK needs only an **inverter** (`K = D'`); T from JK needs **no gate** (`J = K = T`); T from D and D from T are both **one XOR gate**. An SR flip-flop made from a JK flip-flop behaves as an SR flip-flop for the allowed inputs; for `S R = 11` the JK flip-flop would toggle, which is an extra, not a requirement.

---

## 10. The race-around condition

![Race-around in a level-triggered JK latch](figures/de07_race_around.png)

Take a **level-triggered** JK latch: a gated `S'R'` latch whose input gates also receive `Q` and `Q'`, `S' = (J·Q'·C)'` and `R' = (K·Q·C)'` (panel a). With `J = K = 1` and `C = 1` it toggles (§7). But the new `Q` travels back through the input gate to the latch, and **while `C` is still high** it toggles the latch *again*, and again: the output changes several times during a single clock pulse and ends at 0 or 1 depending on the **pulse width compared with the propagation delay**. This is the **race-around condition**.

In my simulation (unit gate delays, `J = K = 1`, `C` high for 10 units, panel b) `Q` changes at **12, 15, 16, 19 and 20**: five changes in one pulse, so `Q` ends complemented. For every even pulse width `W = 2, 4, …, 60` the latch changes **exactly `W/2` times** (the loop through the input gate and the latch gate is two gate delays long); the table in the figure lists `W = 2, 4, 6, 8, 10, 20, 40` giving `1, 2, 3, 4, 5, 10, 20` changes. For an odd `W` the pulse ends in the middle of a loop and the equal-delay latch is left **oscillating** (checked for 30 odd widths). The same race happens in a level-triggered **T latch with `T = 1`** (it changed 8 times in 30 units) and in a D latch whose input is its own `Q'`.

**The exam model:** the number of toggles is `⌊t_W / t_pd⌋`, where `t_W` is the width of the clock pulse and `t_pd` the propagation delay round the loop; if the number is **odd** the output is complemented at the end of the pulse, if **even** it ends where it started (Q13 and P5 of this day use it). **The condition for no race** is `t_W < t_pd` (Gate-O-Pedia, p. 5.54: `T_pulse-width < T_pd < T_clock`): the clock pulse must be shorter than the delay, which a designer cannot guarantee for every gate, temperature and supply. The two real cures: the **master-slave** arrangement (§11) and **edge triggering** (§12).

---

## 11. The master-slave flip-flop

### 11.1 Two latches in series, never open together

![A D flip-flop from two D latches](figures/de07_master_slave.png)

A **master-slave** flip-flop is **two latches in series with opposite enables**: the master is transparent while `CLK = 0`, the slave while `CLK = 1`. They are never open together (I checked the enables: `(master, slave) = (1, 0)` for `CLK = 0` and `(0, 1)` for `CLK = 1`, never `(1, 1)`), so a change can never run straight through. While `CLK = 0` the master follows `D` (`Q_m` in the figure) and the slave holds. At the **rising edge** the master closes (it keeps the value `D` had *just before the edge*) and the slave opens and passes that value to `Q`. So `Q` changes **only just after a rising edge**, and takes the value `D` had **just before** it (panel b: `Q = 1, 0, 1, 0` at the four rising edges). A change of `D` while `CLK = 1` (marked 1) meets a closed master and does nothing; a glitch on `D` while `CLK = 0` (marked 2) reaches the master but not `Q`. I checked both designs, this one and the six-NAND one of §12, over **360 rising edges each**: after every edge `Q` equals the value of `D` just before the edge, `Q'` is its complement, and `Q` never changes except just after a rising edge. (Wikipedia describes the same build: two gated D latches in series with the enable inverted for one of them.)

### 11.2 The master-slave JK flip-flop

Put a gated JK latch (the master, enabled while `CLK = 1`) in front of a gated SR latch (the slave, enabled while `CLK = 0`) and take the feedback `Q`, `Q'` from the **slave** (Gate-O-Pedia, p. 5.54, Fig. 4.22: the clock is inverted for the slave and the outputs are taken from the slave only). During the high phase the master collects `J` and `K` while the slave, and therefore the feedback, is **frozen**: nothing can race. At the **falling edge** the master closes and the slave copies it. With `J = K = 1` the output **toggles exactly once per clock** (verified for clock-high widths of 5, 10, 20, 40 and 100 units: one toggle per clock, 1 to 4 gate delays after the falling edge), however wide the clock pulse is. The race-around is gone. (Gate-O-Pedia describes the master as "level triggered" and the slave as "negative edge triggered"; more exactly both are level-sensitive latches with opposite enables and the output changes when the slave opens.)

### 11.3 The price: "ones catching" (pulse-triggered)

![Ones catching](figures/de07_ones_catching.png)

The master is **open during the whole high phase**, so it can pick up a short pulse on `J` or `K` that is gone before the falling edge. Panel (a): `J = K = 0` at both clock edges, but `J` pulses for 3 units in the middle of the high phase (marked 1). The master is set (`J·Q'·CLK = 1`). A later pulse on `K` (marked 2) **cannot clear it**, because the master's reset input `R' = (K·Q·CLK)'` contains `Q`, and `Q` (the slave) is still 0, so `R'` stays 1. At the falling edge the slave copies the master: **`Q = 1`, although `J = K = 0` at the edge** (marked 3). By symmetry the mirror image (`Q = 1` and a `K` pulse) catches a zero; I simulated the `J` case. An **edge-triggered** JK flip-flop with the same waveforms (panel b) keeps `Q = 0`: only `J` and `K` **at** the active edge count. This is why the TI data sheet of §6 demands that `J` and `K` be "stable while the clock is high" for the pulse-triggered '73 but only "one setup time before the falling edge" for the edge-triggered 'LS73A. A master-slave JK flip-flop is therefore **pulse-triggered**, not edge-triggered.

---

## 12. Edge-triggered flip-flops

### 12.1 The six-NAND positive-edge D flip-flop

![The six-NAND D flip-flop](figures/de07_dff_6nand.png)

The 74'74 is made of **six NAND gates** forming **three cross-coupled pairs** (the circuit below follows the logic diagram of the Texas Instruments SN74S74 data sheet; the node names are mine): the pair `a, b`, the pair `c, e`, and the output latch `Q, Q'` (panel a; `b` is the `S'` input and `c` the `R'` input of the output latch, and the asynchronous inputs `PRE'` and `CLR'` of §13 are extra inputs of the gates). Following the node values of panel (b):

- **`CLK = 0`:** `b = c = 1`, so the output latch **holds**, while the first four gates simply copy the data: `a = D`, `e = D'`.
- **`CLK` rises with `D = 1`:** `b` falls to 0 and **sets** `Q`. Now `b = 0` forces `c = 1` whatever `e` does, so a later change of `D` cannot reach the output latch.
- **`CLK` rises with `D = 0`:** `c` falls to 0 and **resets** `Q`. Now `c = 0` holds `e = 1`, which holds `b = 1`: `D` is locked out.

So after the edge a change of `D` **never** reaches the output latch: `Q` was set or reset by *one* transition of `b` or `c`. Only `D` and `CLK` **around the edge** matter (D8 turns this into the setup and hold times). Counted in unit gate delays the clock-to-`Q` delay is **2 for `Q` rising** (`CLK → b → Q`) and **3 for `Q` falling** (`CLK → c → Q' → Q`); it is not the same for the two directions.

**Size.** With `PRE'` and `CLR'` left out the six-NAND flip-flop has five 2-input and one 3-input NAND gate, **26 transistors** (D4: a NAND-n takes `2n`); the master-slave D flip-flop of §11.1 (two four-NAND latches and one inverter) has 9 gates and **34 transistors**. The edge-triggered design is smaller *and* needs no inverted clock.

### 12.2 Edge-triggered JK and the toggle flip-flop

An **edge-triggered JK flip-flop** is a D flip-flop with `D = J·Q' + K'·Q` in front of it (§9; this is how I built it). With `J = K = 1` it toggles **once per active edge**, however wide the clock pulse: I checked rising- and falling-edge versions with a 150-unit pulse, and a 600-unit pulse in Q15. A **D flip-flop with `D = Q'`** is a toggle flip-flop (the TI SN74HC74 data sheet gives exactly this as its application: "If the data input (D) of the D-type flip-flop is tied to the inverted output, then each clock pulse will cause the value at the output (Q) to toggle"). Either way the output has **half the clock frequency and a 50 % duty cycle, whatever the duty cycle of the clock** (I checked a 30 % duty cycle at 1 MHz: output 500 kHz, 50 %). This is the **divide-by-2** that §14 and D9 use.

---

## 13. Asynchronous preset and clear

`PRE'` (preset) and `CLR'` (clear) are **active low** and act **at once, whatever `CLK` and `D` do**; they override the clock, which is why they are called *asynchronous*. `PRE' = 0` forces `Q = 1`, `CLR' = 0` forces `Q = 0`, and both low is **not a valid combination**: `Q = Q' = 1` (the S'R' latch of §3.1 again), and releasing both at the same instant is the release race of §2.3 (with equal delays the outputs oscillate). The function table of the TI **SN74HC74** (Table 8-1 of the data sheet, which I read as text) is reproduced by the six-NAND flip-flop of §12 on all **32 combinations** of `(PRE', CLR', clock rising or not, D, old Q)`:

| `PRE'` | `CLR'` | `CLK` | `D` | `Q` | `Q'` |
|---|---|---|---|---|---|
| L | H | X | X | H | L |
| H | L | X | X | L | H |
| L | L | X | X | H* | H* |
| H | H | ↑ | H | H | L |
| H | H | ↑ | L | L | H |
| H | H | L | X | `Q₀` | `Q₀'` |

\* not a stable combination: it does not persist when `PRE'` or `CLR'` returns high. In particular `PRE' = 0` beats a clock edge with `D = 0` (`Q` stays 1) and `CLR' = 0` beats a clock edge with `D = 1` (`Q` stays 0) (verified). The same data sheet family has the **negative-edge JK** flip-flop SN74HC112 (Table 7-1): with `PRE'` and `CLR'` high, at a **falling** edge `J K = 00` holds, `10` sets, `01` resets and `11` toggles, and with the clock held high nothing changes. Remember also that an asynchronous input that changes close to a clock edge can upset the flip-flop just like `D` can (D8).

---

## 14. The two past-year questions (all solved, all match the official keys)

![The two past-year questions](figures/de07_pyq_waveforms.png)

I read the question papers and the answer keys in `02_Previous_Year_Papers/` (and looked at the page images of the figures) and **solved both questions by simulating the circuits**; each result equals the official key.

**2026 Q35 (1 mark, numerical).** "The negative edge triggered JK flip-flop in the Figure has `J` and `K` inputs tied to Logic High and a square wave of 10 cycles/second is applied to its clock (`C`) input. The frequency of the output `Q` (in cycles/second) is __ (rounded off to two decimal places)." The figure is a JK flip-flop with a bubble and a triangle at the clock pin.
**Solution.** `J = K = 1`: the flip-flop **toggles at every falling edge** of the clock (§12.2). One falling edge per input period means one toggle per input period, and the output needs **two** toggles for one full period, so `f_Q = 10 / 2 =` **5 cycles/second**, a square wave with a 50 % duty cycle (panel above: `Q` changes at 50, 150, 250, 350 ms). The official key accepts **4.90 to 5.10**.

**2022 Q43 (2 marks).** A 2-bit binary counter and a JK flip-flop (both with a triangle and **no bubble** at the clock, so positive-edge triggered) share the clock, whose frequency is `f₀` and whose duty cycle is 25 %. The **LSB** of the counter drives **both `J` and `K`** of the flip-flop. For the signal at `Q`: (A) frequency `f₀/4` and duty cycle 50 % (B) `f₀/4` and 25 % (C) `f₀/2` and 50 % (D) `f₀` and 25 %.
**Solution.** The LSB toggles at every rising edge, so it has period **2 clock periods** (`f₀/2`, 50 % duty; it is high for one clock period and low for one). The flip-flop has `J = K = Q₀`: at a rising edge it **toggles if `Q₀ = 1` just before the edge**, otherwise it holds. `Q₀ = 1` before every second edge, so the output toggles every second edge: it has period **4 clock periods** (`f₀/4`) and is high for 2 of them: **duty cycle 50 %**. The 25 % duty cycle of the clock does not matter because only the rising edges are used (I simulated duty cycles of 25, 50 and 75 %: always period 4 clocks and duty 50 %). **Answer (A)**; the official key says **A**. (Q20 of the question set uses the **MSB** instead: `Q₁ = 1` before two consecutive edges out of four, so the output is high for one clock period out of four: `f₀/4` and **25 %**.)

**Reading tip for every flip-flop waveform question.** (1) Find the **active edge** from the symbol (triangle, bubble or not). (2) Read the inputs (`J K`, `D`, `T`) **just before** each active edge, not after. (3) Apply the characteristic equation to get `Q⁺`. (4) The output changes **only at the active edges** (for a latch: while the enable is active). (5) For a divider, count the output period in clock periods and the high time in clock periods.

---

## 15. Practice (answers at the end of this section)

**P1 · NOR latch.** A NOR SR latch starts with `Q = 0` and receives `(S, R) = 10, 00, 01, 00, 10, 11, 10, 00`, one after the other, each held until the latch settles. Give the final `(Q, Q')`.

**P2 · A JK flip-flop in disguise.** A JK flip-flop has `J = X'` and `K = X`, where `X` is an external signal. Which flip-flop is this? Give `Q⁺`.

**P3 · A divider chain.** A 12 kHz clock drives a negative-edge JK flip-flop with `J = K = 1`. Its output `Q1` clocks a positive-edge D flip-flop whose `D` input is its own `Q2'`. What are the frequencies at `Q1` and `Q2`?

**P4 · A timing table.** A negative-edge JK flip-flop starts with `Q = 0`. At six falling edges `(J, K) = 10, 00, 11, 11, 01, 00`. Give `Q` after each edge.

**P5 · Race-around count.** A level-triggered JK latch with `J = K = 1` has a loop delay of 7 ns and a clock pulse of 50 ns. How many times does `Q` toggle? Is the final `Q` equal to the initial `Q`?

**P6 · JK from T.** A JK flip-flop is to be built from a T flip-flop. Give `T` and the gates needed.

<details>
<summary><b>Answers</b></summary>

- **P1:** `10` sets (`Q = 1`); `00` holds; `01` resets (`Q = 0`); `00` holds; `10` sets (`Q = 1`); `11` makes `Q = Q' = 0`; then `S` stays 1 and only `R` falls (`10`, safe because exactly one input falls), which sets again (`Q = 1`, `Q' = 0`); the last `00` holds. **Final `(Q, Q') = (1, 0)`.**
- **P2:** `Q⁺ = J·Q' + K'·Q = X'·Q' + X'·Q = X'` for every `Q`: **a D flip-flop with `D = X'`**.
- **P3:** the first flip-flop toggles at every falling edge, so `Q1` has half the clock frequency: **6 kHz**. The D flip-flop with `D = Q2'` toggles at every rising edge of `Q1`, so `Q2` is half of that: **3 kHz** (a divide-by-4 chain).
- **P4:** `10` sets (`Q = 1`); `00` holds (1); `11` toggles (0); `11` toggles (1); `01` resets (0); `00` holds (0): **`Q = 1, 1, 0, 1, 0, 0`**.
- **P5:** `⌊50 / 7⌋ =` **7 toggles**; 7 is **odd**, so the final `Q` is the **complement** of the initial `Q` (and with `t_W < t_pd` there would be at most one toggle).
- **P6:** `T = J·Q' + K·Q` (§9.1): **two AND gates and one OR gate, no inverter**, because `Q'` is available from the flip-flop.

</details>

---

## 16. The mistakes that cost marks (checklist)

1. **`Q⁺ = S + R Q`.** The SR equation is `S + R'Q`, valid only for `S R = 0`. (The bar on `R` is easy to lose when copying from text or from a PDF.)
2. **Treating `S = R = 1` as just another row.** The NOR latch gives `Q = Q' = 0`, the NAND latch `Q = Q' = 1`; the real danger is the **simultaneous release**, which is unpredictable (it oscillates with equal delays).
3. **Active-low confusion.** In the NAND latch `S' = 0` **sets** and `R' = 0` **resets**; `S' = R' = 1` is the hold state.
4. **Thinking a latch ignores `D` while the enable is high.** It is **transparent**: every change of `D` reaches `Q`. And when the enable rises, `Q` jumps to the **current** `D` at once (the sixth change in §4.3).
5. **Counting changes of a latch like those of a flip-flop.** A latch output can change many times in one enable pulse; a positive-edge flip-flop only at the rising edge.
6. **Reading the clock symbol wrongly.** Triangle: edge. Bubble before the triangle: **falling** edge. No bubble: rising edge. A bubble elsewhere: active-low input.
7. **Writing the JK equation as `Q⁺ = JQ + KQ'`** (or forgetting that `J = K = 1` toggles). It is `J·Q' + K'·Q`.
8. **Race-around only on "JK".** It affects any level-sensitive latch whose input depends on its own output (JK with `J = K = 1`, T latch with `T = 1`, D latch with `D = Q'`); count the toggles as `⌊t_W / t_pd⌋` and look at the **parity**.
9. **Master-slave means edge-triggered.** It does not: it is **pulse-triggered**, and `J` or `K` pulses while the clock is high are caught ("ones catching", §11.3).
10. **Excitation-table don't-cares.** SR has **2**, JK **4**, D and T none. `T = Q ⊕ Q⁺` and `D = Q⁺`. A 1 where an `X` belongs gives a bigger circuit.
11. **Conversion upside down.** The inputs of the flip-flop you **have** are the functions you design; "JK from D" means `D = J·Q' + K'·Q`, not the reverse. Use `Q` **and** `Q'` from the flip-flop.
12. **Clock duty cycle.** It does not matter to an edge-triggered flip-flop (2022 Q43: 25 % duty, still `f₀/4`, 50 %); it matters to a latch.
13. **Toggle flip-flop frequency.** `J = K = 1` (or `T = 1`, or `D = Q'`) gives **half** the clock frequency with a **50 %** duty cycle, whatever the clock's duty cycle (2026 Q35: 10 → 5).
14. **A JK flip-flop driven by a counter bit.** It toggles only at the edges where the bit is 1 *before* the edge: the **LSB** gives `f₀/4` with 50 %, the **MSB** `f₀/4` with 25 %.
15. **Asynchronous inputs.** `PRE'` and `CLR'` are active low, **beat the clock**, and `PRE' = CLR' = 0` is invalid (`Q = Q' = 1`).
16. **The output changes at the edge, instantly.** It changes after the **clock-to-Q delay** (2 gate delays for `Q` rising and 3 for `Q` falling in the six-NAND flip-flop), and the inputs must be stable around the edge (D8).
17. **The multiplexer latch.** `Q = E·D + E'·Q` loses a stored 1 when `E` falls with `D = Q = 1`; the cure is the consensus term `D·Q`.

---

## 17. One-page formula sheet (copy this)

```
BISTABLE     Two inverting gates in a ring: 2 stable states + 1 metastable point (V_DD/2).  Even ring: 2 states; odd ring: none, oscillates with period 2 n t
             (5 inverters of 100 ps: 1 GHz).
SR (NOR)     Q = (R + Q')', Q' = (S + Q)'.   S R: 00 hold, 01 reset, 10 set, 11 Q = Q' = 0 (not allowed).   Q+ = S + R'Q  (S R = 0).
             Release of 11: equal delays oscillate; the faster gate wins; if one input falls first, the one that stays 1 longer wins.
S'R' (NAND)  Q = (S'Q')', Q' = (R'Q)'.   11 hold, 01 set, 10 reset, 00: Q = Q' = 1 (not allowed).   Debounce: SPDT switch + S'R' latch: 7 raw transitions -> 1 at Q.
GATED        Gated SR: S E and R E in front of the latch.   D latch (4 NAND): S' = (D E)', R' = (E S')'.   Q+ = E D + E' Q: transparent while E = 1, holds while E = 0.
             Level: Q follows D while E = 1 (and jumps to D when E rises).  Edge flip-flop: looks at D only at the active edge.
MUX LATCH    Q = E D + E' Q: static-1 hazard when D = Q = 1 and E falls (dip = inverter delay): the stored 1 can be lost.  Cure: add D Q (Earle latch).
SYMBOLS      triangle = edge; bubble before the triangle = falling edge; no bubble = rising edge; bubble on S', R', PRE', CLR' = active low; enable and no triangle = latch.
TYPES        SR: Q+ = S + R'Q (SR = 0)    JK: Q+ = J Q' + K' Q (11 toggles)    D: Q+ = D    T: Q+ = T xor Q.
EXCITATION   Q -> Q+ = 00, 01, 10, 11:   SR: 0X, 10, 01, X0   JK: 0X, 1X, X1, X0   D = Q+   T = Q xor Q+.   Don't-cares: SR 2, JK 4, D 0, T 0 (6 in all).
CONVERSIONS  SR from JK: J = S, K = R;  from D: D = S + R'Q;  from T: T = S Q' + R Q.     D from SR: S = D, R = D';  from JK: J = D, K = D';  from T: T = D xor Q.
             T from SR: S = T Q', R = T Q;  from JK: J = K = T;  from D: D = T xor Q.     JK from SR: S = J Q', R = K Q;  from D: D = J Q' + K' Q;  from T: T = J Q' + K Q.
             Method: characteristic table of the NEW flip-flop, excitation table of the one you HAVE, K-map with don't-cares, minimise, draw (Q and Q' available).
RACE-AROUND  Level-triggered, J = K = 1 (T = 1, D = Q'): toggles = floor(t_W / t_pd); odd: Q complemented.  No race if t_W < t_pd.  Cures: master-slave, edge triggering.
             Unit gates: a JK latch changes W/2 times in a pulse of even width W.
MASTER-SLAVE Two latches, opposite enables, never both open.  D: Q = D just before the rising edge.  JK: pulse-triggered, output after the falling edge (once per clock for
             J = K = 1), J and K must be stable while the clock is high; 'ones catching'.   Edge-triggered JK: D flip-flop with D = J Q' + K' Q.
SIX NAND     74'74: three SR latches (a,b), (c,e), (Q,Q').  CLK = 0: b = c = 1, a = D, e = D'.  Rising edge, D = 1: b -> 0 sets; D = 0: c -> 0 resets.  Clock-to-Q:
             2 gate delays (Q up), 3 (Q down).   26 transistors without PRE', CLR' (master-slave D: 34).   D = Q' (or J = K = 1): f/2, 50 % duty, whatever the input duty.
ASYNC        PRE' = 0: Q = 1; CLR' = 0: Q = 0 (they beat the clock); both 0: Q = Q' = 1 (invalid).   74'74: H H up D -> Q = D;  H H L -> hold.   74'112: negative edge.
PYQ          J = K = 1: toggles at every active edge -> f/2 (2026 Q35: 10 cycles/s -> 5).   J = K = LSB of a 2-bit counter: f0/4, 50 % (2022 Q43, key A); MSB: f0/4, 25 %.
```

---

## 18. Self-test before you move to D8

You are ready if you can, **without looking**:

- [ ] explain why two inverters in a ring store a bit, why an odd ring oscillates, and what the metastable point is
- [ ] draw the NOR SR latch, replay a set / hold / reset / hold run, and give the outputs for `S = R = 1`
- [ ] explain why releasing `S = R = 1` is unpredictable, and which input wins if one falls first
- [ ] draw the NAND `S'R'` latch, say which levels are active, and explain debouncing (7 bounces, 1 transition)
- [ ] draw the four-NAND gated D latch, write `Q⁺ = E·D + E'·Q`, and count the changes of `Q` in a waveform where `E` and `D` both change
- [ ] say what hazard the fed-back multiplexer latch has and what term cures it
- [ ] tell a latch from a flip-flop, and read the clock symbol (triangle, bubble)
- [ ] write the characteristic equations of SR, JK, D and T, and the excitation tables with their don't-cares
- [ ] convert one flip-flop into another with the excitation method (JK from T, D from JK, T from D, SR from JK)
- [ ] explain the race-around condition, count the toggles from the pulse width and the delay, and name the two cures
- [ ] explain why a master-slave JK flip-flop is pulse-triggered and what "ones catching" is
- [ ] explain why a master-slave or six-NAND D flip-flop takes `D` only around the edge
- [ ] use `PRE'` and `CLR'` and complete the function table of the 74'74
- [ ] solve 2026 Q35 and 2022 Q43 from the paper
- [ ] score at least 17/20 on `DE07_Conceptual_Questions.md`

**D8 preview:** **timing**: the propagation delay and the contamination delay of gates and of a combinational path (the critical path), and the three numbers that decide whether a flip-flop works: the **setup time** and **hold time** (how long `D` must be stable before and after the active edge, which §12.1 only hinted at: after the edge a change of `D` no longer reaches the output latch) and the **clock-to-Q delay** (2 or 3 gate delays for the six-NAND flip-flop). From them D8 gets the maximum clock frequency `1 / (t_cq + t_logic + t_su)`, clock skew, and the past-year timing questions of 2020 to 2025.

---

## 19. Sources and further reading

**Pages read for this note.** Several pages below lose their figures or their overbars in text extraction, so I mark what I viewed as page images and what I read only as text. Every statement that matters was also checked in this repository.

- **Gate-O-Pedia notes** (`01_Notes/GateOPedia_EC_ShortNotes_PW_2022.pdf`; the page footers read "GATE WALLAH ELECTRONICS & COMMUNICATION HANDBOOK"), pp. 5.43 – 5.51 and pp. 5.54 – 5.55. **Read as text; I also viewed the page images of pp. 5.45, 5.46, 5.47, 5.48, 5.51 and 5.54** (pp. 5.43, 5.44, 5.49, 5.50 and 5.55 as text only). They cover: synchronous and asynchronous sequential circuits (p. 5.43), latch against flip-flop (p. 5.44), the NOR SR latch with its state table and equations, the `S'R'` NAND latch and switch bouncing, the gated SR latch (pp. 5.45 – 5.48), edge-triggered symbols (p. 5.48), the JK, T and D flip-flops with their tables (pp. 5.49 – 5.51), the excitation table (p. 5.51), race-around and the master-slave flip-flop (p. 5.54) and the method of converting one flip-flop into another (p. 5.55). **Things I found wrong or loose on those pages:** (1) the NOR-latch state table on **p. 5.45** shows `Q̄⁺ = 1` for `S R Q = 110`, but `S = R = 1` gives `Q = Q' = 0` for **both** old states (the next row of the same table and the note under it say so, and §2.1 verifies it); (2) the truth table on **p. 5.46** has its input columns garbled (a column headed `S` reads 0, 1, 1, 1 and `R` is missing), although its four meanings (no change, reset, set, forbidden) are right; (3) the gated SR table on **p. 5.48** has the columns headed `J K` for what are `S R`; (4) **p. 5.46** calls the `S'R'` latch "set-dominant" in a sentence that is cut off (§3.1); (5) **p. 5.54** calls the slave "negative edge triggered" and the master "level triggered", which is a loose description of two latches with opposite enables (§11.2); (6) the overbars are **lost in the text extraction** of pp. 5.45, 5.48 and 5.49 (`S + RQ` for `S + R'Q`; the page images of pp. 5.45 and 5.48 show them). The notes have **nothing** on ones catching, on the hazard of the multiplexer latch, on the six-NAND flip-flop or on preset and clear.
- **Texas Instruments data sheets** (`www.ti.com`): **SN74LS73A / SN7473** (SDLS118, "Dual J-K Flip-Flops With Clear") and **SN74LS75 / SN7475** (SDLS120, "4-Bit Bistable Latches"): **page 1 of each viewed as an image** (the descriptions and the function tables; the quotations of §4.4 and §6); the other pages **not studied**. **SN74S74 / SN74LS74A** (SDLS119, "Dual D-Type Positive-Edge-Triggered Flip-Flops With Preset and Clear"): I viewed the **logic diagram** (six NAND gates, three cross-coupled pairs) that §12.1 follows; the rest of that data sheet **not studied**. **SNx4HC74** (SCLS094F, June 2021) and **SNx4HC112** (SCLS099I, September 2024): **read as extracted text, in part** (the overviews, the function tables 8-1 and 7-1, the toggle application of the HC74, and the setup and hold rows); I did **not** study their timing and electrical characteristics. **Failed:** the TI file for the SN7474 alone returned a "not found" page and is **not used**.
- [Wikipedia: Flip-flop (electronics)](https://en.wikipedia.org/wiki/Flip-flop_(electronics)). **Read in part.** (The page *Latch (electronics)* is only a redirect to it, so there is no separate text.) Used for: the history (Eccles–Jordan 1918), `R = S = 1` as the "restricted combination" and its race condition on simultaneous release, the gated D latch built from an `S'R'` latch, the **Earle latch** ("hazard free"; without the middle NAND gate it is the polarity hold latch, "susceptible to logic hazard"), the master-slave D flip-flop (two gated D latches in series with one enable inverted) and the classical positive-edge D flip-flop of three SR latches, and the definition of setup and hold times (for D8). I did not read the sections on the T and JK types, on the dual-edge flip-flop or on metastability in detail.
- **The past-year questions:** the 2022 and 2026 papers (text, and page images of 2022 p. 36 and 2026 p. 32 for the circuits) and the official answer keys in `02_Previous_Year_Papers/` (2022 Q43: key A, 2 marks; 2026 Q35: numerical 4.90 to 5.10, 1 mark).

**Not on those pages, so derived here and verified in this repository** (`tools/verify_de07.py` with `tools/de07_lib.py`, `tools/arith_lib.py` and `tools/digital_lib.py`): the bistable-loop counts (self-consistent points, rings of 1 to 6 inverters, ring periods); the NOR and NAND latch tables from both old states and the three kinds of release; the debouncing run; the gated SR and D latches on random steps and the transparency count; the multiplexer latch on 64 delay combinations in two delay models, the consensus term and the four-NAND latch (1024 runs); the characteristic and excitation tables and the don't-care counts; all twelve conversions with the Quine–McCluskey minimum of each input; the race-around counts for pulse widths of 2 to 60; the master-slave and edge-triggered JK flip-flops and ones catching; the master-slave and six-NAND D flip-flops over 360 edges each with the clock-to-`Q` delays, the gate and transistor counts and the 32-row 74'74 function table; and the solutions of the two past-year questions with their variants.

**Limits.** All **delays and gate counts belong to the netlists and the two delay models stated** (gate delays only; no wire delay, no clock skew, no loading); real propagation delays differ between gates, edges, temperatures and supplies. **Metastability is a physical effect that a logic simulation does not reproduce**: the simulator shows only that a latch *can* oscillate or end in an undetermined state, not how long a real circuit hangs near the middle level. I did **not** state numerical **setup and hold times** for the six-NAND flip-flop: a first scan under the inertial model gave a meaningless answer (very short runt pulses are swallowed by the gates), so the setup and hold analysis is left to D8. The **postponed-output mark** drawn on the symbol of the master-slave JK flip-flop is the IEEE Std 91 convention, drawn from memory; I did not check it against the SN7473 logic symbol. The 74'75, 74'74, 74'73 and 74'112 are modelled by their **function tables** (and, for the 74'74, by its logic diagram), not by their timing. Counters, registers and state machines built from these flip-flops are left to D9 and D10.

**Recommended practice:** M. Morris Mano's *Digital Design* (the chapter on synchronous sequential logic) and an NPTEL digital-circuits course for more flip-flop conversion and waveform problems. I did **not** read those textbooks or courses for this note.
