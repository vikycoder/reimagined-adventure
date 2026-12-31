# Digital Day 10 — Finite State Machines: Moore and Mealy, State Diagrams and Tables, Analysis, Sequence Detectors, Synthesis, State Reduction and Assignment, Unused States, Timing of the Outputs

**Covers:** the finite state machine as a state register with two combinational blocks, and the one time convention used throughout (cycle `t`: state `s_t`, input `x_t`; Mealy output `f(s_t, x_t)`, Moore output `f(s_t)`, next state `δ(s_t, x_t)` loaded at the clock edge) · Moore against Mealy: one behaviour, two machines, and why the Moore machine needs more states · state diagrams, state tables, the flip-flops as two-state machines (D, T, JK), the number of flip-flops (binary, one-hot) and the unused codes · analysis of a circuit in four steps (two worked examples) · sequence detectors: the 101 detector in four versions, the prefix rule (borders) that builds any detector without guessing, the shift-register detector · synthesis in seven steps · state reduction (Moore's partition refinement and the implication table on a seven-state machine) · state assignment (all 24 assignments of the 1101 detector in three groups, one-hot, counting the really different assignments) · unused states and the lock-up (the 01010 detector in three flip-flops) · four classic machines (serial adder, serial 2's complementer, modulo-3 recogniser, parity) · converting between Mealy and Moore · timing: when does an output change, the width of a Mealy pulse, glitches and registered outputs · the two past-year questions 2019 Q39 and 2020 Q39
**Matches:** D10 of `03_Study_Plans/Digital_Electronics_13_Day_Plan.md` (Gate-O-Pedia pp. 5.66 – 5.67; **the notes give only the Mealy and Moore models (one block diagram, the Moore one), the idea of a state diagram, and the state diagrams of the D and JK flip-flops: two pages, and the sentences about the two models contain errors (§18); synthesis, sequence detectors, state minimisation, state assignment, unused states, the classic machines, the conversion between the models and the timing of the outputs are NOT in the notes: they come from Wikipedia and from derivation here, all verified by script**)
**Time:** about 8 hours in total
**Companion:** `DE10_Conceptual_Questions.md`, 20 GATE-style conceptual questions with solutions
**Needs from earlier days:** D7 (the D, T and JK flip-flops, their characteristic equations and excitation tables), D8 (clock-to-Q time and the setup constraint `T ≥ t_cq + t_logic + t_su`), D9 (counters and shift registers are state machines; the routine "next-state equations, then iterate"), D3 (K-maps and minimisation with don't-cares), D2 (XOR).

> **Why this day matters.** The GATE 2027 syllabus in this repository (`00_Syllabus/GATE2027_EC_Syllabus.pdf`) reads: "Sequential Circuits: Latches and flip-flops, counters, shift-registers, **finite state machines**, propagation delay, setup and hold time, critical path delay." Two past-year questions sit on this day, **4 marks** in all: **2019 Q39** (2 marks: which state diagram belongs to a circuit made of a D flip-flop, a multiplexer and a NAND gate; key C) and **2020 Q39** (2 marks: which input a five-state Mealy diagram detects; key A). Both give a drawing and both are solved by the same routine: **tabulate every (state, input) pair, then compare with the options** (§13). I found no other finite-state-machine question in 2019 – 2026 (§13 says exactly how I looked), and none on state reduction or state assignment, so the design theory of §5 – §9 is here because the syllabus names the topic, because it explains why a diagram has the shape it has, and because every counter, shift register and flip-flop circuit of D7 – D9 is a state machine in disguise. Read §1 – §3 as the vocabulary, §4 as the exam skill (read a circuit or a diagram), §5 – §9 as the design method and §10 – §12 as the places where models and real circuits differ.

Every number in this note is recomputed by `tools/verify_de10.py` (171 checks), which uses a small **finite-state-machine library written for this day** (`tools/de10_lib.py`: machines as tables; running them; reachability; equivalence by a search of the product machine; Moore's partition refinement and the implication table; the two conversions between Mealy and Moore; the detectors of the prefix rule; the state-assignment experiments with the exact Quine–McCluskey minimiser of `tools/digital_lib.py`; and a gate-level detector on the event-driven simulator of D9, `tools/de09_lib.py`). It checks: the number of flip-flops and unused codes for many sizes; the D, T and JK diagrams; the Mealy and Moore edge detectors; the two worked analyses; the synthesis of the 101 detector (run gate by gate on all 4096 inputs of 12 bits); the borders and the four versions of the detector, and the prefix-rule machines against the direct definition of a match on all 4096 inputs of 12 bits; the minimal sizes of all 252 detectors of 1 – 6 bits; the seven-state reduction by two independent methods and a proof by the product machine; all 24 state assignments of the 1101 detector and the one-hot design, each run on all 1024 inputs of 10 bits; the 01010 detector in three flip-flops, its lock-up and all 6720 assignments; the four classic machines against arithmetic on every input of their size; the conversions in both directions for all 252 detectors; the timing of the Mealy, registered-Mealy and Moore outputs, both glitches and the remedies; the two past-year questions; and the 20 conceptual questions and 6 practice problems (every answer computed without looking at the text). Every figure asserts the numbers it draws.

## How to use this note

| Step | What | Time |
|---|---|---|
| 1 | Read §1 – §3 (the model, Moore against Mealy, diagrams and tables). **Redo the edge detector of §2 with the page covered** | 55 min |
| 2 | Read §4 (analysis). **Fill in the table of example A yourself before you read it** | 40 min |
| 3 | Read §5 – §6 (detectors, the prefix rule, synthesis). **Build the 1101 detector from the rule before you look at figure 7** | 80 min |
| 4 | Read §7 (state reduction). **Try Moore's rounds on the seven-state table first** | 45 min |
| 5 | Read §8 – §9 (state assignment; unused states and the lock-up) | 55 min |
| 6 | Read §10 – §11 (four classic machines; converting between the models) | 35 min |
| 7 | Read §12 (timing and glitches) | 40 min |
| 8 | Do §13: the two past-year questions. Try each from the paper first | 25 min |
| 9 | Do §14 practice problems, then read §15 (mistakes) | 50 min |
| 10 | Take the **20 conceptual questions** (timed, then review the ones you missed) | 40 min |
| 11 | Copy §16 onto your Digital formula sheet | 10 min |

---

## 1. What a finite state machine is, and the time convention

![Figure 1: the three blocks of a state machine, and the time convention](figures/de10_mealy_moore_blocks.png)

A **finite state machine (FSM)** is a circuit whose output depends on the present input **and on what happened before**, where "what happened before" has been boiled down to one **state** out of a finite set. A synchronous FSM has three parts (figure 1): a **state register** (flip-flops on one common clock), **next-state logic** (a combinational circuit from the present state and the input to the state that the register loads at the next clock edge) and **output logic** (a combinational circuit that makes the outputs). Gate-O-Pedia (p. 5.66) introduces it as "a general block diagram of clocked sequential circuit". The counters and shift registers of D9 are FSMs **without an input** (the state is the output); a flip-flop is an FSM with two states (§3).

**The time convention.** I use the same one in every figure, table and question of this day, and you should write it at the top of every exam answer about a machine:

- In **cycle `t`** the machine is in state `s_t` and sees the input `x_t`.
- The **next state** `s_(t+1) = δ(s_t, x_t)` is loaded at the clock edge that **ends** cycle `t`.
- A **Moore** output seen in cycle `t` is `f(s_t)`; a **Mealy** output seen in cycle `t` is `f(s_t, x_t)`.
- Cycle `k` lies between clock edge `k - 1` and clock edge `k` (in §12 the edges are at `10 + 20 k` ns).

So a Mealy machine reacts to an input in the **same** cycle (and, as §12 shows, it may even change in the middle of the cycle), while a Moore machine reacts only in the **next** cycle, after the state has changed. A machine is completely given by its states, the input and output symbols, the functions `δ` and `f`, and a **reset state**; without a reset the first behaviour depends on whatever code the flip-flops wake up in (§9).

**Three jobs** come up again and again. **Analysis:** given a circuit, find the state table and the diagram (§4). **Synthesis:** given a sentence ("detect 1 0 1"), find a circuit (§5 – §9). **Reduction:** given a machine, find a smaller machine with the same behaviour (§7). The routine of D9, "write the next-state equations, then iterate", is analysis.

---

## 2. Moore against Mealy: one behaviour, two machines

![Figure 2: an edge detector as a Mealy and as a Moore machine](figures/de10_edge_waveforms.png)

In a **Moore** machine the output depends on the **state only**, `z = f(s)`. In a **Mealy** machine it depends on the **state and the present input**, `z = f(s, x)`. Gate-O-Pedia (p. 5.66) says the same in two short sentences that are both garbled (§18) and shows **one** block diagram, Fig. 4.41, captioned only "Fig. 4.41." and labelled as the Moore model: the external input goes into the next-state logic only and the output logic is fed by the memory elements only. A Mealy block diagram has one more arrow, from the input to the output logic (figure 1).

| | Moore | Mealy |
|---|---|---|
| Output function | `z = f(s)` | `z = f(s, x)` |
| Written in the state diagram | **inside the circle**: `S2 / 1`; the arrows carry only the input | **on the arrow**: `x / z`; the circle carries only the name |
| When the output changes | only just after a clock edge (after `t_cq` and the output gates) | whenever the input changes, **also in the middle of a cycle** |
| Reaction to an input | in the next cycle | in the same cycle |
| States for the same behaviour (the Moore output one cycle later) | more, never fewer (§11) | fewer |
| A glitch on the input | cannot reach the output | passes to the output (§12, figure 15a) |

**Worked example: the edge detector.** The output is 1 for one cycle whenever the input differs from the previous input. As a **Mealy** machine it has **two** states: the state is the previous input, and `Z = state XOR input`. For the input `0 1 1 0 1 0 0` the states in cycles 0 … 7 are `0 0 1 1 0 1 0 0` and the output is `Z = 0 1 0 1 1 1 0`. As a **Moore** machine it needs **four** states, written `(previous input, output)`: `(0, 0)`, `(0, 1)`, `(1, 0)` and `(1, 1)`, with the output equal to the second component; for the same input its output in cycles 0 … 7 is `0 0 1 0 1 1 1 0`: **the Mealy output one cycle later, and one cycle longer** (it has an output in cycle 0 before any input has been read). The Mealy machine is **not** a Moore machine of the same cycle count: in both of its states the output depends on the present input. The number of Moore states is at most the number of Mealy states times the number of output values, `2 × 2 = 4` here, and the bound is reached (the construction is the pair construction of §11).

![Figure 3: the detector of the pattern 1 0 in the two models](figures/de10_pattern10.png)

**A second example, drawn in figure 3: the detector of the pattern `1 0`** (a falling edge). Mealy, 2 states: `S0 -0/0→ S0`, `S0 -1/0→ S1`, `S1 -0/1→ S0`, `S1 -1/0→ S1`; the output 1 sits on the arrow that reads the `0` after a `1`. Moore, 3 states: `S0 -0→ S0`, `S0 -1→ S1`, `S1 -0→ S2`, `S1 -1→ S1`, `S2 -0→ S0`, `S2 -1→ S1`, and the output is 1 **only** in `S2`, the "found" state.

**Which model to use.** The Mealy machine needs fewer states and answers at once, but its output follows the input, so it inherits the input's timing and glitches. The Moore machine has more states but a clean, registered-looking output. Wikipedia's *Mealy machine* article says the same in an uncited comparison section (Mealy machines "tend to have fewer states", Moore outputs change at the clock edge "always one cycle later"); §11 and §12 prove both statements for the machines of this day. **In an exam, the diagram tells you which model it is: look where the outputs are written.**

---

## 3. State diagrams, state tables and the number of flip-flops

![Figure 4: the D, T and JK flip-flops drawn as two-state machines](figures/de10_flipflop_diagrams.png)

A **state diagram** is a directed graph (Gate-O-Pedia, §4.12.3): every **state** is a node (a circle with the name of the state), every **transition** is a directed arc. For a machine with `m` input bits every state has **exactly one arrow for each of the `2^m` input values**; when several inputs lead the same way they share one arrow with all the labels written on it. A **state table** says the same in rows: one row per present state, one column per input value, and in each cell the next state (and, for a Mealy machine, the output). Always check completeness: `states × 2^m` entries.

**The flip-flops are two-state machines** (figure 4), and the output of each is its state, so each is a Moore machine. Gate-O-Pedia draws two of them (Fig. 4.42 and 4.43), and its drawings are right:

- **D flip-flop:** `Q = 0` loops on `D = 0` and goes to 1 on `D = 1`; `Q = 1` loops on `D = 1` and goes to 0 on `D = 0`. **The next state is the input.**
- **T flip-flop** (not on the pages): both states loop on `T = 0` and swap on `T = 1`.
- **JK flip-flop:** `Q = 0` loops on `J K = 00` and `01` (`J = 0`) and goes to 1 on `10` and `11` (`J = 1`); `Q = 1` loops on `00` and `10` (`K = 0`) and goes to 0 on `01` and `11` (`K = 1`).

I derived all of these arrows from the characteristic equations (`Q+ = D`, `Q+ = T ⊕ Q`, `Q+ = J Q' + K' Q`) and checked that the arrows of each diagram cover every (state, input) pair exactly once (4, 4 and 8 pairs). **The method for any flip-flop diagram:** take each state and each input combination, compute `Q+` from the characteristic equation, and see whether the arrow with that label is in the picture.

**How many flip-flops.** With **binary** coding `k` flip-flops give `2^k` codes, so a machine with `N` states needs `k = ⌈log2 N⌉` of them, and `2^k - N` codes are left **unused**. With **one-hot** coding (one flip-flop per state, exactly one of them 1) it needs `N` flip-flops.

| States `N` | 2 | 3 | 4 | 5 | 8 | 9 | 10 | 16 | 17 | 100 |
|---|---|---|---|---|---|---|---|---|---|---|
| Binary flip-flops `⌈log2 N⌉` | 1 | 2 | 2 | 3 | 3 | 4 | 4 | 4 | 5 | 7 |
| One-hot flip-flops `N` | 2 | 3 | 4 | 5 | 8 | 9 | 10 | 16 | 17 | 100 |

The unused codes for `N = 5, 6, 10, 12` are `3, 2, 6, 4` (in `3, 3, 4, 4` flip-flops). What a machine does when it lands in an unused code is a design question (§6, §9); one-hot coding has `2^N - N` of them, which is also what lets a minimiser simplify its logic (§8). Wikipedia's *One-hot* article says a one-hot state machine "does not need a decoder": the machine is in state `n` exactly when bit `n` is high.

---

## 4. Analysis: from the circuit to the state diagram in four steps

![Figure 5: two circuits analysed: example A (Mealy) and example B (Moore)](figures/de10_analysis_examples.png)

1. **Write the equations** of every flip-flop input and of every output.
2. **Substitute into the characteristic equation** (D: `Q+ = D`; T: `Q+ = T ⊕ Q`; JK: `Q+ = J Q' + K' Q`) for **every** present state and input: this is the **state table**. Do not trace one input at a time; fill the whole table (this is the whole of 2019 Q39, §13.1).
3. **Draw the diagram** from the table, and list the states that are never reached and the **unused codes** (§9).
4. **Run an input** from the reset state and say in words what the machine does; then ask whether two states behave alike (§7).

### 4.1 Example A: two D flip-flops and an AND gate (Mealy)

`D1 = Q0`, `D0 = X`, `Z = Q1 Q0' X`; the state is `Q1 Q0`. Because `Q1+ = Q0` and `Q0+ = X`, the next state is simply `(Q0, X)`. The table, with the cell `next state, Z`:

| Present `Q1 Q0` | `X = 0` | `X = 1` |
|---|---|---|
| 00 | 00, 0 | 01, 0 |
| 01 | 10, 0 | 11, 0 |
| 10 | 00, 0 | 01, 1 |
| 11 | 10, 0 | 11, 0 |

`Z = 1` only in state `10` with `X = 1`. From `00` the input `0 1 0 1 1 0 1` gives the states `00 00 01 10 01 11 10 01` and the output `Z = 0 0 0 1 0 0 1`: the register holds the last two inputs (`Q0` is the previous input and `Q1` the one before), and `Z` says "`1`, then `0`, then `1`": **it finds `1 0 1`, with overlap**. All four states are reachable, but `01` and `11` behave alike (both have `Q0 = 1`, so `Z = 0` in them whatever `X` is, and both go to `1 X`: their rows are equal): the machine reduces from 4 states to **3**, and the 3-state machine is the 101 detector of §5.1. I checked the table, the run, the merge and the equivalence by script.

### 4.2 Example B: two JK flip-flops with a Moore output, and a state that is not used

`J1 = X Q0`, `K1 = X`, `J0 = X Q1'`, `K0 = X`, `Z = Q1`. With `X = 0` all four inputs are 0 and both flip-flops hold. With `X = 1`: `Q1+ = Q0 Q1'` and `Q0+ = Q1' Q0'` (here `K = 1` removes the `K' Q` term).

| Present `Q1 Q0` | `X = 0` | `X = 1` | `Z = Q1` |
|---|---|---|---|
| 00 | 00 | 01 | 0 |
| 01 | 01 | 10 | 0 |
| 10 | 10 | 00 | 1 |
| 11 | 11 | 00 | 1 |

Seven pulses `X = 1` give the states `00 01 10 00 01 10 00 01` and the output `Z = 0 0 1 0 0 1 0 0`: a **divide-by-3 counter of the `X = 1` pulses**, with `X` as the enable. It is a **Moore** machine (`Z` depends on `Q1` only) with **3 reachable states**; the state `11` is never reached from `00`: it holds on `X = 0` and goes to `00` on `X = 1`, so one pulse frees it (§9 comes back to this).

---

## 5. Sequence detectors: the prefix rule

A **sequence detector** is a machine whose output is 1 exactly when the last bits received are a given **pattern**. It is the standard design exercise, and it can be built **without guessing** (§5.2). Two decisions have to be made: **Mealy or Moore** (§2), and **overlapping or not**.

### 5.1 The 101 detector in four versions (figure 6)

![Figure 6: the detector of 1 0 1 in four versions](figures/de10_detector_101_four.png)

**Overlapping** means that the last bits of one match may be the first bits of the next: in `1 0 1 0 1` the middle `1` belongs to two matches. **Non-overlapping** means that after a match the detector starts again from nothing.

- **Mealy, overlapping (3 states):** `S0 -0/0→ S0`, `S0 -1/0→ S1`; `S1 -0/0→ S2`, `S1 -1/0→ S1`; `S2 -0/0→ S0`, **`S2 -1/1→ S1`** (after a match it goes to the state of the border `1`).
- **Mealy, non-overlapping (3 states):** the same table except **`S2 -1/1→ S0`**.
- **Moore, overlapping (4 states):** `S2 -1→ S3`, the other arrows as in the Mealy machine; `S3` is "found" (output 1) and `S3 -0→ S2`, `S3 -1→ S1`.
- **Moore, non-overlapping (4 states):** `S3 -0→ S0`, `S3 -1→ S1` (the arrows of `S0`).

| Version | States | Output for the input `1 0 1 0 1 1 0 1` (cycles 0, 1, …) | Cycles with `Z = 1` |
|---|---|---|---|
| Mealy, overlapping | 3 | 0 0 1 0 1 0 0 1 | 2, 4, 7 |
| Mealy, non-overlapping | 3 | 0 0 1 0 0 0 0 1 | 2, 7 |
| Moore, overlapping | 4 | 0 0 0 1 0 1 0 0 1 | 3, 5, 8 |
| Moore, non-overlapping | 4 | 0 0 0 1 0 0 0 0 1 | 3, 8 |

The Moore outputs are the Mealy outputs **one cycle later** (nine values for eight inputs). I checked that all four machines agree with the direct definition of a match on every input of 12 bits.

### 5.2 The prefix rule: how to build any detector without guessing

![Figure 7: the 1101 detector built by the prefix rule](figures/de10_prefix_rule.png)

Let the pattern be `p1 p2 … pn`. The state `S_k` means: **the longest prefix of the pattern that is a suffix of the input so far has length `k`**. Then:

1. **Main path:** `S_k -p(k+1)→ S(k+1)`; the arrow from `S(n-1)` that reads `pn` is the **match arrow** and carries the output 1 (Mealy).
2. **Fall-back:** on any other bit `b`, `S_k` goes to the state whose index is the length of the **longest prefix of the pattern that is a suffix of `p1 … pk b`**.
3. **After a match, overlapping:** continue from the **border** of the pattern: the length of the longest **proper** prefix that is also a suffix. The Mealy match arrow goes to `S_border`; the Moore "found" state `S_n` has the arrows of `S_border`. **Non-overlapping:** the match arrow goes to `S0`; `S_n` has the arrows of `S0`.

| Pattern | 101 | 1101 | 01010 | 1010 | 11011 | 1111 | 1000 | 10101 |
|---|---|---|---|---|---|---|---|---|
| Border (length) | 1 | 1 | 3 | 2 | 2 | 3 | 0 | 3 |

**The 1101 detector** (figure 7, Mealy, overlapping, 4 states): `S0` (`0/0` to `S0`, `1/0` to `S1`); `S1` (`0` to `S0`, `1` to `S2`); `S2` (`0` to `S3`, `1` to `S2`); `S3` (`0` to `S0`, **`1` to `S1` with the output 1**). The three fall-backs, each by the rule: `S1` on `0` reads `10`, which is no prefix, so `S0`; `S2` on `1` reads `111`, which ends with the prefix `11`, so it **stays in `S2`**; `S3` on `0` reads `1100`, so `S0`. For **`11011`** the border is `11`, so the match arrow is `S4 -1/1→ S2`, and `S4` on `0` (`11010`: no suffix is a prefix) goes to `S0`.

**Sizes.** The prefix-rule Mealy detector of an `n`-bit pattern has **`n` states** and the Moore detector **`n + 1`**, and **both are minimal**: I checked this by minimising all **252 detectors** (the 126 patterns of 1 – 6 bits, each overlapping or not). In binary code the Mealy detectors of `n = 3, 4, 5` need `2, 2, 3` flip-flops and the Moore detectors (`n + 1 = 4, 5, 6`) need `2, 3, 3`. The **shift-register detector** of example A (keep the last `n - 1` inputs) is wasteful: 4 states for `101` and 8 for `1101`, which reduce to the minimal 3 and 4 (I checked the equivalence). The border is the same idea as the **failure function** (the "partial match table") of the Knuth–Morris–Pratt string-matching algorithm, which Wikipedia defines entry by entry as the length of the longest proper initial segment of the pattern that is also a segment of the substring ending just before that position.

---

## 6. Synthesis: from words to gates in seven steps

![Figure 8: the 101 detector, from table to circuit](figures/de10_synthesis_101.png)

| Step | What you do | The overlapping Mealy 101 detector |
|---|---|---|
| 1 | Words to a state diagram (the prefix rule, §5.2) | `S0, S1, S2` = A, B, C |
| 2 | Write the state table | 6 rows, 3 states |
| 3 | Reduce the number of states (§7) | already minimal |
| 4 | Assign binary codes (§8) | `A = 00`, `B = 01`, `C = 10`; `11` unused |
| 5 | Choose the flip-flops and write the excitation (D: `D = Q+`) | `D1`, `D0` = the next-state bits |
| 6 | Minimise `D` and `Z` with the unused codes as **don't-cares** (D3) | below |
| 7 | Draw the circuit and **check it**, **including the unused rows** (§9) | below |

The coded table (the cell is `Q1+ Q0+, Z`):

| `Q1 Q0` | `X = 0` | `X = 1` |
|---|---|---|
| 00 (A) | 00, 0 | 01, 0 |
| 01 (B) | 10, 0 | 01, 0 |
| 10 (C) | 00, 0 | 01, 1 |
| 11 | don't care | don't care |

The minimal equations are **`D1 = Q0 X'`**, **`D0 = X`** and **`Z = Q1 X`**: 3 terms and 5 literals. I ran the gates, from `00`, on all 4096 inputs of 12 bits and they give the output of the 101 detector every time. **With JK flip-flops** the excitation gives `J1 = Q0 X'`, `K1 = 1`, `J0 = X`, `K0 = X'` (I checked that these take every legal state to the table's next state). **The Moore detector** with `S0 … S3 = 00, 01, 10, 11` needs `D1 = Q0 X' + Q1 Q0' X`, `D0 = X` and `Z = Q1 Q0`: 4 terms, 8 literals; the output is simpler (a plain AND of the flip-flops), the next-state logic is bigger.

**Step 7 is not optional.** The unused code `11` of the Mealy design does something: on `X = 0` it goes to `10`, on `X = 1` to `01` (both used states), and there `Z = Q1 X = X`, which would be a **false 1 for one cycle**. The machine is right from the reset state and wrong only if it ever starts in `11`; §9 shows that an unused code can also be a trap.

---

## 7. State reduction: fewer states, fewer flip-flops

![Figure 9: reducing a seven-state machine](figures/de10_reduction_7state.png)

Two states are **equivalent** if, started in either of them, **every** input sequence gives the same output sequence. Equivalent states can be merged without changing the behaviour, and a machine with no equivalent states (all reachable) is **minimal**. Fewer states may mean fewer flip-flops: 7 states need 3, 4 states need 2.

**Equal rows are not enough.** Two states with the same row of next states and outputs are equivalent, but the converse is false. The machine below has **seven different rows** (all seven states are reachable from `A`), and yet it reduces to four states. Each cell is `next state / output`.

| State | `X = 0` | `X = 1` |
|---|---|---|
| A | C / 0 | B / 0 |
| B | D / 0 | A / 0 |
| C | E / 0 | B / 0 |
| D | F / 0 | A / 0 |
| E | F / 0 | G / 0 |
| F | E / 0 | G / 0 |
| G | A / 0 | D / 1 |

**Moore's method (partition refinement).** Round 0: put states in one block when their **outputs** agree. Round `r + 1`: two states of one block stay together only if, **for every input, their successors lie in the same block of round `r`**. Stop when a round changes nothing; the blocks are the equivalence classes.

| Round | Blocks | Why |
|---|---|---|
| 0 | {A B C D E F} {G} | only `G` has an output 1 (on `X = 1`) |
| 1 | {A B C D} {E F} {G} | `E` and `F` go to `G` on `X = 1`; `A`, `B`, `C`, `D` never do |
| 2 | {A B} {C D} {E F} {G} | on `X = 0`, `C` and `D` go to {E F}, while `A` and `B` go into {A B C D} |
| 3 | no change | the machine has **4** states |

**The implication table** (the second method) asks the question pair by pair: a pair of states is **distinguishable** if some input gives different outputs, or leads to a pair that is distinguishable; the **distance** is the length of the shortest such input. Of the 21 pairs, **18 are distinguishable and 3 are equivalent: A B, C D and E F.** The distances are 1 for 6 pairs, 2 for 8 pairs and 3 for 4 pairs: `A` and `G` are told apart by the input `1` (outputs 0 and 1), `A` and `E` by `1 1`, `A` and `C` by `0 1 1`. A pair at distance `d` is first separated in **round `d - 1`** of Moore's method (I checked this for all 18 pairs). The two methods give the same classes.

**The reduced machine** (`P = A B`, `Q = C D`, `R = E F`, `S = G`):

| State | `X = 0` | `X = 1` |
|---|---|---|
| P | Q / 0 | P / 0 |
| Q | R / 0 | P / 0 |
| R | R / 0 | S / 0 |
| S | P / 0 | Q / 1 |

I proved that it is equivalent to the original, by a search of all reachable pairs of the product machine and by running every input of 14 bits; **3 flip-flops become 2, and no code is left over.**

**Merging can expose new equal rows.** In the five-state table below only `Q` and `R` have equal rows. Replace `R` by `Q` everywhere and the rows of `S` and `T` become equal too (`P / 0` and `Q / 1`): the machine has **3 states** at the end. Moore's method finds all of it at once: round 0 already gives {P} {Q R} {S T}, and round 1 changes nothing.

| State | `X = 0` | `X = 1` |
|---|---|---|
| P | Q / 0 | R / 0 |
| Q | S / 1 | T / 0 |
| R | S / 1 | T / 0 |
| S | P / 0 | Q / 1 |
| T | P / 0 | R / 1 |

**Limits.** This is the method for **completely specified** machines, where every next state and output is given. A machine with don't-care next states or outputs needs "compatibility" instead of equivalence, which is not an equivalence relation, and the problem is harder; I did not treat it and GATE does not ask for it. Wikipedia's *DFA minimization* article describes Moore's algorithm as needing at most `n` steps for `n` states, because every step but the last splits at least one block; I only checked the machines of this note against it.

---

## 8. State assignment: the same machine, 7 to 18 literals

![Figure 10: the 24 assignments of the 1101 detector, in three groups of eight](figures/de10_assignment_groups.png)

The **state assignment** gives each state a code. The machine does not change, but the logic that implements it does. For the 1101 detector of §5.2 (4 states, 2 flip-flops) there are `4 × 3 × 2 × 1 = 24` assignments. I minimised the three equations `D1`, `D0` and `Z` for **all 24** (exact Quine–McCluskey, the unused codes as don't-cares; there are none here) and ran each design gate by gate on all 1024 inputs of 10 bits: every one is a correct 1101 detector. The cost, **in (terms, literals)**, runs from **(4, 7) to (8, 18)**.

**The 24 fall into three groups of eight.** Renaming the flip-flops (swapping `Q1` and `Q0`) and complementing a code bit do not change the picture of the codes on the square, so the 24 assignments are 3 shapes times 8 relabellings. The shapes differ in **which two pairs of states are opposite** (their codes differ in both bits):

| Group | Opposite pairs | Bit changes along the six arrows | The costs of its 8 assignments |
|---|---|---|---|
| 1 (a Gray cycle `S0 S1 S2 S3`) | {S0, S2} and {S1, S3} | 7 | (4, 7) four times, (4, 8) four times |
| 2 | {S0, S1} and {S2, S3} | 9 | (4, 9) four times, (5, 10) four times |
| 3 (natural binary) | {S0, S3} and {S1, S2} | 8 | (6, 17), (7, 17), (7, 18), (8, 18), twice each |

**The cost is not the same inside a group**, because complementing a code bit replaces `D_i` by its complement, and a function and its complement do not have equally cheap covers. **"Give neighbouring states adjacent codes"** (fewest bit changes) finds the best group here, but it does **not** rank the other two correctly: group 3 has fewer bit changes (8) than group 2 (9), and it is **much more expensive**. It is a rule of thumb, not a theorem.

![Figure 11: the costs of the 24 assignments, and four designs](figures/de10_assignment_costs.png)

| Design | Codes | Equations | (terms, literals) |
|---|---|---|---|
| Cheapest | `S0 … S3 = 01, 11, 10, 00` | `D1 = X`, `D0 = Q0 X' + Q1'`, `Z = Q1' Q0' X` | (4, 7) |
| Gray order | `00, 01, 11, 10` | `D1 = Q0 X + Q1 Q0`, `D0 = X`, `Z = Q1 Q0' X` | (4, 8) |
| Natural binary | `00, 01, 10, 11` | `D1 = Q1 Q0' + Q1' Q0 X`, `D0 = Q1 Q0 X + Q1 Q0' X' + Q1' Q0' X`, `Z = Q1 Q0 X` | (6, 17) |
| One-hot, 12 unused codes as don't-cares (`Q3 Q2 Q1 Q0 = S3 … S0`) | 4 flip-flops | `D0 = Q2' X'`, `D1 = Q2' Q1' X`, `D2 = Q3' Q0' X`, `D3 = Q2 X'`, `Z = Q3 X` | (5, 12) |
| One-hot, one term per arrow | 4 flip-flops | `D0 = Q0 X' + Q1 X' + Q3 X'`, `D1 = Q0 X + Q3 X`, `D2 = Q1 X + Q2 X`, `D3 = Q2 X'`, `Z = Q3 X` | (9, 18) |

The one-hot design is read off the diagram at once (one term per arrow), but it is **not automatically cheaper**: the best two-flip-flop code (4, 7) beats the one-hot logic (5, 12) even after the unused codes are used. What the don't-cares buy is real: the **one-hot invariant** (exactly one flip-flop is 1) lets the minimiser use the 12 unused codes and shrink 9 terms and 18 literals to 5 and 12. What one-hot always gives is simple logic per flip-flop, no decoder for the outputs and an output taken from a single flip-flop (§12).

**How many really different assignments?** `N` states in `k` flip-flops can be coded in `2^k (2^k - 1) … (2^k - N + 1)` ways. A group has `k! 2^k` members (the `k!` renamings and the `2^k` complementings): **8** for `k = 2` and **48** for `k = 3`. So when no assignment is left unchanged by a renaming or complementing, the number of groups is the number of assignments divided by `k! 2^k`: `24 / 8 = 3` (above), and for 5 states in 3 flip-flops `8 · 7 · 6 · 5 · 4 = 6720` assignments make `6720 / 48 =` **140 groups** (I counted by enumeration: 3 groups for 3 states and for 4 states in 2 flip-flops, and 140 for 5 states in 3). **The division is not always exact.** For 4 states in 3 flip-flops it gives `1680 / 48 = 35`, but there are **38** groups, and for 2 states in 2 flip-flops `12 / 8` is not even an integer (there are 2 groups). The reason: a swap of two code bits leaves 2 of the 4 codes of two flip-flops (and 4 of the 8 codes of three flip-flops) where they are, so an assignment can be fixed by a symmetry only if `N ≤ 2` (two flip-flops) or `N ≤ 4` (three).

---

## 9. Unused states and the lock-up

![Figure 12: the 01010 detector in three flip-flops: what the unused codes do](figures/de10_lockup.png)

Five states need 3 flip-flops and leave **3 codes unused**. Minimising with the unused codes as don't-cares is legitimate (they should never occur), but it **decides, silently, what the machine does if it ever starts in one of them**. The example is the overlapping detector of `0 1 0 1 0` (border `010`); its table (`next state / output`) is

| State | `X = 0` | `X = 1` |
|---|---|---|
| S0 | S1 / 0 | S0 / 0 |
| S1 | S1 / 0 | S2 / 0 |
| S2 | S3 / 0 | S0 / 0 |
| S3 | S1 / 0 | S4 / 0 |
| S4 | S3 / 1 | S0 / 0 |

**Design 1, natural binary** (`S0 … S4 = 000 … 100`): `D2 = Q1 Q0 X`, `D1 = Q1 Q0' X' + Q1' Q0 X + Q2 X'`, `D0 = X'`, `Z = Q2 X'` (6 terms, 14 literals). It is a correct detector from `000` on all 4096 inputs of 12 bits, and it is **self-starting**: each unused code leaves at once for a used state.

| Unused code | `X = 0`: next, `Z` | `X = 1`: next, `Z` |
|---|---|---|
| 101 | 011, 1 | 010, 0 |
| 110 | 011, 1 | 000, 0 |
| 111 | 011, 1 | 100, 0 |

Each of them gives a **false output** (`Z = Q2 X' = 1` when `X = 0`) for one cycle: harmless if the machine is always reset, wrong if it starts there.

**Design 2, the assignment `S0 … S4 = 001, 010, 011, 101, 110`:** `D2 = Q1 Q0 X' + Q2 Q0 X + Q2 Q0' X'`, `D1 = Q1' X' + Q2 Q0 + Q2' Q0'`, `D0 = Q1 Q0 + Q2 Q0' + Q2' X`, `Z = Q2 Q0' X'` (10 terms, 24 literals). It also runs correctly **from its start code** on all 4096 inputs: a design can be right on every used row and still be wrong in the unused ones. Its unused rows are

| Unused code | `X = 0`: next, `Z` | `X = 1`: next, `Z` |
|---|---|---|
| 000 | 010, 0 | 011, 0 |
| 100 | 111, 1 | 001, 0 |
| 111 | 111, 0 | 111, 0 |

The code `111` goes to **itself on both inputs**: it is a **lock-up** (a trap: no input ever leaves it), and `100` **enters** it. A machine that wakes up in `111` or `100` never works again until it is reset.

**What I found over all 6720 assignments** of five states to three flip-flops (each minimised with the unused codes as don't-cares): **12 designs contain a lock-up in my minimiser** (the number depends on how the minimiser breaks ties between equal covers, so do not quote it as a law); the cheapest design costs **(4, 10)** (12 assignments); the natural order costs (6, 14) and **834 of the 6720** assignments are cheaper than it. **The remedy** is to write the unused rows into the table (next state `S0`, output 0) and minimise again: Design 2 then has no lock-up and no false output (its three unused codes all go to `001` with `Z = 0`), at a higher cost, **(11, 33)** instead of (10, 24).

**The lesson:** after minimising with don't-cares, **always evaluate the unused rows**, and decide whether a reset is enough. (Example B of §4.2 is the mild case: its unused state `11` holds on `X = 0` and goes to `00` on `X = 1`, so a counter of pulses starts correctly after at most one pulse.) A ring counter's failure to start by itself, in D9, was this problem in a different dress.

---

## 10. Four classic machines

![Figure 13: four classic machines](figures/de10_classic_machines.png)

Each of these is a state machine whose **state is exactly what the future needs to know**. When you must design one, ask first: *what does the machine have to remember?*

**Serial adder (2 states, Mealy).** The two numbers arrive **least significant bit first**, one bit of each per clock, and the **carry** is the state `Q` (one flip-flop): `D = A B + A Q + B Q` (the carry out of a full adder) and `Z = A ⊕ B ⊕ Q` (the sum bit). For `45 + 27 = 72` the carries (the states) are `0 1 1 1 1 1 1 0 0` and the sum bits, least significant first, `0 0 0 1 0 0 1 0`. For **all 65536 pairs of bytes** the machine gives `(a + b) mod 256` and ends in the carry out. It is minimal: 2 states, a full adder and one flip-flop.

**Serial 2's complementer (2 states, Mealy).** Rule, least significant bit first: **copy the bits up to and including the first 1, then invert the rest.** The state is "a 1 has been seen": `D = Q + X` and `Z = X ⊕ Q`. For `108 = 0110 1100` (LSB first `0 0 1 1 0 1 1 0`) the output is `0 0 1 0 1 0 0 1` = `148 = 256 - 108`, and the states are `0 0 0 1 1 1 1 1 1`. It gives `256 - v` (mod 256) for all 256 bytes, in 2 states.

**Modulo-3 recogniser (3 states).** A number arrives **most significant bit first**; the state is the **remainder so far**. Appending a bit `b` to a number with remainder `r` gives the remainder `(2 r + b) mod 3`, so `δ(r, b) = (2 r + b) mod 3`. For `107 = 1 1 0 1 0 1 1` the states are `0 1 0 0 1 2 2 2`, and the final state `2` is the remainder (`107 = 3 × 35 + 2`). For every number of 1 – 12 bits the final state equals the number mod 3, and the Moore output (1 in state 0) is 1 exactly for the multiples of 3, one cycle after the last bit. It is minimal: 3 states, 2 flip-flops, one code unused.

**Parity (2 states).** The state is the parity of the number of 1s so far: a **T flip-flop with `T = X`** is the whole circuit. The input `1 1 0 1 0 1 1 1` (six 1s) gives the states `0 1 0 0 1 1 0 1 0`. It is minimal (2 states), and after any 12-bit input the state is the number of 1s mod 2.

---

## 11. Converting between Mealy and Moore

A Moore machine **cannot** answer in the same cycle as a Mealy machine (its output ignores the present input), so a conversion is exact only up to **one cycle of delay**. Wikipedia's *Moore machine* article says the same: not every Mealy machine can be converted to an equivalent Moore machine, and some only to an "almost equivalent" one whose outputs are shifted in time. Three constructions, all checked by script:

| Rule | Construction | Result for the 101 detector |
|---|---|---|
| **Pair construction** (Mealy to Moore) | a Moore state for every reachable pair (Mealy state, the output of the arrow that entered it); the Moore output is the second component | 3 states become 4: `(S0, 0)`, `(S1, 0)`, `(S2, 0)`, `(S1, 1)`, which **is** the Moore detector (product-machine test); the pair `(S1, 1)` is the found state, entered on `S2 -1/1→ S1`. The Moore output is the Mealy output **one cycle later** |
| **Destination rule** (Moore to Mealy) | put on every arrow the output of the state it **enters** | the same 4 states; the output comes one cycle **earlier** than the Moore output; after reduction 4 states become 3 and the machine **is** the Mealy detector |
| **Source rule** (Moore to Mealy) | put on every arrow the output of the state it **leaves** | the same 4 states and the **same** output in the **same** cycles (checked on all inputs of 12 bits): a Moore machine is a Mealy machine whose output ignores `x` |

**Consequences.** The pair construction gives at most `N` times (the number of output values) states: the Moore edge detector of §2 has `2 × 2 = 4`. The destination rule gives a Mealy machine with **as many states as the Moore machine**, so a Mealy machine never needs more states than a Moore machine for the same behaviour (the Moore output one cycle later), and sometimes needs fewer. For **all 252 detectors** of §5.2 the Moore machine is minimal with `n + 1` states, and the Mealy machine made from it by the destination rule has `n + 1` states before and `n` after minimisation, equal to the Mealy detector. Not every machine grows: the **parity checker** has 2 states as a Moore machine and 2 as a Mealy machine (whose output includes the present input), with outputs one cycle apart on every input of 12 bits.

---

## 12. Timing: when does an output change, and can it glitch?

![Figure 14: the Mealy, registered Mealy and Moore outputs of the 101 detector](figures/de10_timing.png)

I built the 101 detector from gates on the event-driven simulator of D9 and measured it. The numbers: clock period `T = 20 ns`, rising edges at `10 + 20 k` ns, flip-flop clock-to-Q `t_cq = 2 ns`, every gate 1 ns, and the input `X` changes **`x_d = 4 ns`** after an edge (`X` is not synchronised to the clock). The input `0 1 0 1 1 0 1` makes `X` rise at 14, 54 and 114 ns and fall at 34, 94 and 134 ns. Cycle `k` lies between the edges at `10 + 20 (k - 1)` and `10 + 20 k`.

| Output | Pulses (ns) | Width | Starts in cycle |
|---|---|---|---|
| **Mealy** `Z = Q1 X` | 55 to 73 and 115 to 133 | **18 ns** | 3 and 6 |
| **Mealy, registered** (one more flip-flop on `Z`) | 72 to 92 and 132 to 152 | 20 ns | 4 and 7 |
| **Moore** `Z = Q1 Q0` | 73 to 93 and 133 to 153 | 20 ns | 4 and 7 |

The **Mealy** pulse starts 1 ns (one gate) after `X` rises, **in the middle of the cycle**, and ends 1 ns after `Q1` falls at the next edge. Its width is **`T - x_d + t_cq = 20 - 4 + 2 = 18 ns`**, not `T`: the later the input arrives in the cycle, the narrower the pulse. I checked the formula over **192 combinations** of period, input delay, clock-to-Q and gate delay (the gate delay cancels); it holds when `x_d ≥ t_cq`, and when `x_d < t_cq` the pulse starts when `Q1` rises instead, so for `T = 20`, `x_d = 2`, `t_cq = 5` it is a full 20 ns. The **Moore** pulse changes only 3 ns (`t_cq` plus one gate) after a clock edge and lasts a full period. The **registered** Mealy output is the Mealy pulse delayed by a cycle and made a full period wide: you pay a cycle of latency for a clean output.

![Figure 15: two kinds of false pulse (a: on the Mealy output; b: on a Moore output)](figures/de10_glitches.png)

**Glitches.** A combinational output can show a false pulse in two ways.

- **Figure 15a, a glitch on the input reaches a Mealy output.** For the input `0 1 0 0 0 0 0` I added a 2 ns pulse on `X` from 60 to 62 ns (the machine is in `C`, so `Q1 = 1`, and `X = 0`). The Mealy output shows a **false 1 from 61 to 63 ns**. The **registered** output ignores it, because the flip-flop samples `Z` only at the clock edge and the glitch has gone by then, and the **states stay `A B C A A`**: a glitch that is not at a clock edge does not change the state.
- **Figure 15b, a Moore output decoded from two flip-flops.** Let the low flip-flop be 1 ns slower (`t_cq = 2` for `Q1`, `3` for `Q0`). At the edge at 50 ns the state goes `01` to `10`; `Q1` rises first, the state is `11` for 1 ns, and `Z = Q1 Q0` shows a **1 ns pulse from 53 to 54 ns**. With equal clock-to-Q times (2 and 2) the same input gives **no** pulse: the glitch needs different delays, and real flip-flops always have some.

**Remedies, and what I checked.** (1) **Register the output**: one more flip-flop, one cycle later, as above. (2) **Take the output from one flip-flop**: a one-hot machine or an extra output flip-flop; in the one-hot code of the Moore detector the output is the single flip-flop of the found state, so no multi-bit change can make it glitch. (3) **Choose the code** so that no multi-bit change can pass through the code of the output state. With **two** flip-flops this is impossible for the Moore 101 detector: the three states `S0 S1 S2` form a triangle on the square, so in **all 24** assignments an arrow changes both bits and can pass through the code of `S3`. With **three** flip-flops, **624 of the 1680** assignments are safe (counting the unused codes as outputs 0). Wikipedia's *Hazard (logic)* article defines a static hazard as "a change of a signal state twice in a row when the signal is expected to stay constant" and says that in synchronous designs it is standard practice to register the output (a sentence the page marks as lacking a citation).

**Limits of these numbers.** The simulator is a **transport-delay** model with whole nanoseconds: every pulse passes. A real gate has an **inertial** delay and swallows pulses shorter than its own delay, so some of the 1 ns glitches above would not appear on silicon, and others would be wider; the sweep proves the width formula **for the model**. The setup rule of D8 still limits the clock: the next-state logic must settle in `T ≥ t_cq + t_logic + t_su`, and a Mealy output that feeds another register adds a path from the input through the output logic (a D8 rule, not simulated here).

---

## 13. The two past-year questions (both solved, both match the official keys)

I read the question papers and the answer keys in `02_Previous_Year_Papers/`. The 2019 – 2021 papers have no text layer, so I found both questions on **page images** (the crops below); the 2019 key is an image too (I read **C** on the key page) and the 2020 key has a text layer (**A**). I searched the text of the 2022 – 2026 papers for "state diagram", "state transition", "Mealy", "Moore", "sequence detector", "finite state", "FSM", "state machine", "next state" and "present state". **The only hit is 2022 Q48**, the Markov-chain question (a probability question about a state diagram, not about a machine). The sequential-circuit questions of those years (2022 Q43, 2023 Q24 and Q63, 2024 Q42, 2025 Q45 and Q62, 2026 Q27, Q35 and Q49) are questions on flip-flops, counters, shift registers and timing, which belong to D7 – D9; I read the texts of 2022 Q43, 2023 Q24, 2025 Q62, 2026 Q27 and 2026 Q35, and none is a finite-state-machine question, and the others are solved in the D9 note. So I found **no finite-state-machine question in 2022 – 2026**; a question in the image-only papers of 2019 – 2021 other than the two below may have been missed. Marks: 2 + 2 = **4**. The routine is the same both times: **tabulate every (state, input) pair, then compare with the options**.

### 13.1 2019 Q39 (2 marks, MCQ, key C)

![2019 Q39](figures/de10_pyq_2019q39.png)

"The state transition diagram for the circuit shown is": a rising-edge **D flip-flop** with outputs `Q` and `Q'`; a **2:1 multiplexer** whose select input is `A`, whose data input 1 is `Q` and whose data input 0 is `Q'`; and a **NAND gate** (drawn pointing left) whose inputs are `Q` and the multiplexer output and whose output drives `D`. The options, as I read them: **(A)** both states loop on `A = 0` and swap on `A = 1`; **(B)** `Q = 0` loops on `A = 0` and goes to 1 on `A = 1`, while `Q = 1` goes to 0 on both inputs; **(C)** `Q = 0` goes to 1 on both inputs, `Q = 1` loops on `A = 0` and goes to 0 on `A = 1`; **(D)** `Q = 0` loops on `A = 1` and goes to 1 on `A = 0`, `Q = 1` loops on `A = 0` and goes to 0 on `A = 1`.

**Solution.** With `A = 1` the multiplexer passes `Q`, so `D = NAND(Q, Q) = Q'`: the flip-flop **toggles**. With `A = 0` it passes `Q'`, so `D = NAND(Q, Q') = 1`: the flip-flop goes to **1** whatever `Q` was. Together `D = (A Q)' = A' + Q'`, and the table of `(Q, A)` to the next `Q` is

| `Q` | `A` | next `Q` |
|---|---|---|
| 0 | 0 | 1 |
| 0 | 1 | 1 |
| 1 | 0 | 1 |
| 1 | 1 | 0 |

From `Q = 0` both inputs lead to `Q = 1`; from `Q = 1` the input `A = 0` keeps `Q = 1` (a self-loop) and `A = 1` leads to `Q = 0`. That is option **(C)**, and the key says **C**. The others are the other one-flip-flop functions: (A) is `Q ⊕ A`, (B) is `A Q'` and (D) is `A'` (the next state does not depend on the present one). I checked it twice: the four options, written as next-state tables, against the table above (only (C) agrees), and the circuit itself, with the multiplexer, the NAND and the flip-flop on the simulator, for all four `(Q, A)`. From `Q = 0` with `A` held at 1 the output goes `0 1 0 1 0 1` (it toggles); with `A` held at 0 it goes `0 1 1 1 1 1` (it sets and stays). **Reading tip:** a diagram for one flip-flop is two circles and four arrows, so fill in the 2 × 2 table of next states first and then compare; do not trace one input at a time.

### 13.2 2020 Q39 (2 marks, MCQ, key A)

![2020 Q39](figures/de10_pyq_2020q39.png)

"The state diagram of a sequence detector is shown below. State S0 is the initial state of the sequence detector. If the output is 1, then" (A) the sequence `01010` is detected, (B) `01011`, (C) `01110`, (D) `01001`. The diagram has five states and every arrow is labelled `input/output`: `S0`: `0/0` to `S1`, `1/0` back to itself; `S1`: `1/0` to `S2`, `0/0` back to itself; `S2`: `0/0` to `S3`, `1/0` to `S0`; `S3`: `1/0` to `S4`, `0/0` back to `S1`; `S4`: **`0/1`** to `S3`, `1/0` to `S0`. Only **one** arrow has the output 1.

**Solution.** Follow the **main path** from the reset state: `S0 -0→ S1 -1→ S2 -0→ S3 -1→ S4`, and then the output arrow `S4 -0/1→`: the input that produces the 1 is `0 1 0 1 0`. The other arrows are the fall-backs of the prefix rule of §5.2: `S1` stands for the prefix `0`, `S2` for `01`, `S3` for `010` and `S4` for `0101`, so `S0 -1→ S0` (`1` is no prefix), `S1 -0→ S1` (`00` ends in `0`), `S2 -1→ S0` (`011` has no prefix as a suffix), `S3 -0→ S1` (`0100` ends in `0`), `S4 -1→ S0` (`01011`) and, after the match, **`S4 -0/1→ S3`**: the end `010` of `01010` is a prefix, so the matches **overlap**. I checked that the diagram, read as a table, equals the overlapping Mealy detector of `01010` that the prefix rule builds, that of all 32 inputs of 5 bits applied from `S0` only `01010` ends with an output 1, and that `01011`, `01110` and `01001` never give a 1. The key says **A**. **Reading tip:** the arrow with the output 1 carries the **last** bit of the pattern, so the pattern is the labels of the main path **plus** the label of that arrow (the path alone spells `0101`). Each wrong option differs from the truth in a bit or two, so one has to trace the diagram, not guess. A five-bit Mealy detector has 5 states and `⌈log2 5⌉ = 3` flip-flops; the Moore detector would need 6 states and the same 3 flip-flops.

---

## 14. Practice (answers at the end of this section)

**P1 · An analysis with T flip-flops.** A circuit has two T flip-flops, `T0 = X` and `T1 = X · Q0`, and the output `Z = X · Q1 · Q0`; the state is `Q1 Q0` and the reset state is `00`. (a) Is it a Moore or a Mealy machine? (b) Write the state table (8 rows). (c) Run the input `1 1 0 1 1 1 1 1 0 1 1` from `00`: write the states and the output. (d) What does the machine do, and how many states does the smallest equivalent machine have?

**P2 · A Moore detector.** Design the **overlapping Moore** detector of `0100`. (a) How many states and flip-flops does it need, and how many does the Mealy detector need? (b) Where does the machine go from the "found" state on `0` and on `1`? (c) Write the Moore output over cycles 0 … 7 for the input `0 1 0 0 1 0 0` (seven bits) and compare it with the Mealy output.

**P3 · A six-state table to reduce.** The Mealy machine below starts in `A`; the entries are `next state / output`.

| State | `X = 0` | `X = 1` |
|---|---|---|
| A | E / 0 | C / 1 |
| B | F / 1 | A / 0 |
| C | D / 1 | D / 0 |
| D | A / 0 | E / 1 |
| E | F / 1 | F / 0 |
| F | B / 0 | C / 1 |

(a) Show that no two rows are equal. (b) Reduce the machine by partition refinement: write the blocks after every round. (c) How many states and flip-flops remain (six states need 3)? (d) How are the pairs `(A, F)` and `(B, E)` related?

**P4 · Counting assignments.** (a) In how many ways can 7 states be assigned distinct codes in 3 flip-flops? (b) How many of these are really different (renaming the flip-flops and complementing bits do not count)? (c) How many flip-flops and how many unused codes does a one-hot machine with 7 states have? (d) Which of the following assignments of `S0 S1 S2 S3` to two flip-flops are really the same as `00 01 11 10`? (i) `10 11 01 00` (ii) `00 10 11 01` (iii) `00 01 10 11` (iv) `00 11 01 10`.

**P5 · Timing of the outputs.** The Mealy 101 detector `Z = Q1 · X` and the Moore detector `Z = Q1 · Q0` of §12 are built with gates of 3 ns and flip-flops with `t_cq = 5 ns`. The clock period is 50 ns, the rising edges are at `10 + 50 k` ns, and the input bit `b_k` is on `X` from 12 ns after edge `k - 1` to 12 ns after edge `k`. The input is `0 1 0 1 1 0 1`. (a) Start, end and width of the first Mealy pulse. (b) Start, end and width of the first Moore pulse. (c) What would the Mealy width be if the input changed 20 ns after each edge?

**P6 · Subtracting serially.** Use the serial adder of §10 to compute `77 - 29` with 7-bit numbers: feed `A = 77` and the **complement** of `B = 29`, least significant bit first, and **start with the carry flip-flop set to 1**. (a) Give the output bits in the order they appear. (b) What are the value and the final carry? (c) What is the final carry for `29 - 77`, and what does it tell you?

<details>
<summary><b>Answers</b></summary>

- **P1:** (a) **Mealy**: `Z` contains `X`. (b) `00 -0→ 00`, `00 -1→ 01`, `01 -0→ 01`, `01 -1→ 10`, `10 -0→ 10`, `10 -1→ 11`, `11 -0→ 11`, `11 -1→ 00`, and `Z = 1` only on the last arrow (`11` with `X = 1`). (c) The states are `00 01 10 10 11 00 01 10 11 11 00 01` and `Z = 0 0 0 0 1 0 0 0 0 1 0`: two pulses (the input has nine 1s). (d) A **modulo-4 counter of the 1s on `X`** with `X` as the enable, and `Z` is its carry-out, one pulse per four 1s; the four states are all needed, so the smallest machine has **4 states** (I checked by minimisation).
- **P2:** (a) The Moore detector needs `4 + 1 =` **5 states and 3 flip-flops**; the Mealy detector **4 states and 2 flip-flops**. (b) The border of `0100` is 1 (the string `0`), so from the found state `S4`: on `0` to **`S1`**, on `1` to **`S2`** (the end `01` is a prefix). (c) The Moore output over cycles 0 … 7 is **`0 0 0 0 1 0 0 1`** and the Mealy output over cycles 0 … 6 is `0 0 0 1 0 0 1`: the same two matches (bits 0 – 3 and 3 – 6, sharing the `0` at bit 3), the Moore 1s one cycle later.
- **P3:** (a) All six rows are different. (b) Round 0 (outputs): `{A D F}` (`0 1`) and `{B C E}` (`1 0`). Round 1: `A` and `F` go to `{B C E}` on both inputs while `D` goes to `{A D F}` on `X = 0`: `{A F}`, `{D}`, `{B C E}`. Round 2: `C` goes to `D` on both inputs while `B` and `E` go to `{A F}`: `{A F}`, `{B E}`, `{C}`, `{D}`. Round 3 changes nothing. (c) **4 states** and **2 flip-flops** instead of 3. (d) They **imply each other**: `A ≡ F` needs `E ≡ B` (their successors on `X = 0`) and `B ≡ E` needs `A ≡ F` (their successors on `X = 1`). A circle of implications is no problem, because nothing ever separates them: equivalence is the largest relation that is consistent (the implication chart gives the distances: `(A, D)` and `(D, F)` 2, `(B, C)` and `(C, E)` 3, all other distinguishable pairs 1; I checked by two methods and by a search of the product machine).
- **P4:** (a) `8 · 7 · 6 · 5 · 4 · 3 · 2 =` **40320**. (b) `40320 / (3! · 2^3) = 40320 / 48 =` **840** (I counted by enumeration: 840 groups, so the rule is exact here). (c) **7 flip-flops** and `2^7 - 7 =` **121** unused codes. (d) **(i) and (ii)**: (i) is the given assignment with the first bit complemented, (ii) is it with the two bits swapped. (iii) is the natural binary order and (iv) has `S0` and `S1` on opposite corners of the square (the "diagonal" group of §8), so neither is the same.
- **P5:** (a) `X` rises at `10 + 2 · 50 + 12 = 122 ns` and the AND gate adds 3 ns: the pulse starts at **125 ns**; it ends when `Q1` falls after the edge at 160 ns: `160 + 5 + 3 =` **168 ns**; the width is **43 ns** `= 50 - 12 + 5`. (b) The Moore pulse starts at `160 + 5 + 3 = 168 ns` and ends at `210 + 5 + 3 =` **218 ns**: **50 ns**, one full period, starting when the Mealy pulse ends. (c) `50 - 20 + 5 =` **35 ns** (`133 … 168 ns`); the later the input arrives in the cycle, the narrower the Mealy pulse (all four numbers by simulation).
- **P6:** (a) The sum bits, LSB first, are **`0 0 0 0 1 1 0`**. (b) That is `0110000 =` **48**, and the final carry is **1**. (c) `29 - 77` gives `0 0 0 0 1 0 1` (LSB first), i.e. `1010000 = 80 = 128 - 48`, the 7-bit 2's complement of `-48`, with final carry **0**. **The final carry is 1 exactly when `A ≥ B`**: no borrow; a 0 says that the result is negative (checked for these and for `50 - 50`: carry 1, result 0).

</details>

---

## 15. The mistakes that cost marks (checklist)

1. **Reading a Mealy diagram as a Moore diagram.** An output written on the arrow (`x/z`) is Mealy; an output written in the circle is Moore (§2).
2. **Saying that a Mealy output changes only at the clock edge.** It follows the input, can change in the middle of a cycle, and passes glitches of the input (§12).
3. **Forgetting the one-cycle lag of a Moore output.** The Moore detector answers one cycle after the Mealy detector; count the cycles with the time convention of §1 (§2, §5.1).
4. **Drawing or reading a diagram with a missing arrow.** Every state needs one arrow for every input value: `states × 2^m` entries (§3).
5. **Using the wrong characteristic equation for a flip-flop diagram.** D: `Q+ = D`; T: `Q+ = T ⊕ Q`; JK: `Q+ = J Q' + K' Q`, so `J = K = 1` toggles (§3).
6. **Tracing a circuit one input at a time instead of filling the whole table.** Tabulate every `(state, input)` pair, then compare with the options (§4; 2019 Q39).
7. **Using `⌈log2 N⌉` for a one-hot machine, or `N` for a binary one.** Binary needs `⌈log2 N⌉` flip-flops and leaves `2^k - N` codes unused; one-hot needs `N` (§3).
8. **Reading the pattern from the main path only.** The arrow with the output 1 carries the last bit of the pattern (2020 Q39, §13.2).
9. **Returning to `S0` after a match in an overlapping detector.** Go to the border state (§5.2).
10. **Falling back to `S0` after every wrong bit.** Go to the longest prefix of the pattern that is a suffix of the input: `1 1 1` after `1 1` keeps the 1101 detector in `S2` (§5.2).
11. **Counting `n` states for an `n`-bit Moore detector.** It needs `n + 1`; the Mealy detector needs `n` (§5.2).
12. **Thinking that different rows mean different behaviour.** Equal rows are sufficient for equivalence, not necessary: the seven-state machine has seven different rows and four classes (§7).
13. **Stopping Moore's method too early, or comparing the names of the successors instead of their blocks.** Repeat until a round changes nothing (§7).
14. **Merging states with equal outputs only.** Their successors must also lie in the same block, for every input (§7).
15. **Believing that every machine can be reduced.** A minimal machine, such as the 101 detector, cannot (§5.2, §7).
16. **Counting state assignments without dividing by `k! 2^k`, or dividing when the division is not exact.** For 4 states in 3 flip-flops the quotient is 35 and the number of groups is 38 (§8).
17. **Assuming the cost is the same inside a group, or that "adjacent codes" always gives the cheapest design.** Complementing a code bit changes the cost, and the rule ranked the other two groups wrongly (§8).
18. **Assuming that one-hot is always cheaper, or that the fewest flip-flops is always cheapest.** For the 1101 detector the best two-flip-flop code (4, 7) beats one-hot (5, 12) (§8).
19. **Minimising with don't-cares and never evaluating the unused rows.** A lock-up can hide there (§9).
20. **Calling a design correct because all the used rows work.** The lock-up design of §9 runs correctly from its start code on every input (§9).
21. **Feeding a serial adder or complementer most significant bit first, or forgetting the initial carry of a subtraction.** Both machines work least significant bit first; a subtraction starts with the carry set to 1 (§10, P6).
22. **Expecting a Moore machine to match a Mealy machine in the same cycle.** It matches one cycle later, usually with more states (§11).
23. **Taking the width of a Mealy pulse as a full clock period.** It is `T - x_d + t_cq` when `x_d ≥ t_cq` (§12).
24. **Trusting a Moore output that is decoded from several flip-flops to be glitch-free.** Register the output, take it from one flip-flop, or choose the code (§12).

---

## 16. One-page formula sheet (copy this)

```
MODEL        Moore: z = f(s).  Mealy: z = f(s, x).  Next state s+ = d(s, x), loaded at the clock edge ending the cycle.  Cycle t: state s_t, input x_t.
DIAGRAM      Moore: state/output in the circle, input on the arrow.  Mealy: input/output on the arrow.  One arrow per (state, input): states x 2^m entries.
FLIP-FLOPS   D: Q+ = D.  T: Q+ = T xor Q.  JK: Q+ = J Q' + K' Q.   Each is a 2-state Moore machine (state = output).
SIZE         Binary: ceil(log2 N) flip-flops, 2^k - N unused codes.  One-hot: N flip-flops, 2^N - N unused codes.   N = 5: 3 binary, 5 one-hot.
DETECTOR     n-bit pattern: Mealy n states (minimal), Moore n + 1.  S_k = longest prefix of the pattern that is a suffix of the input.  Fall back to the longest such prefix.
             Overlapping: after a match go to the border state (longest proper prefix that is also a suffix); non-overlapping: S0.   Borders: 101 1, 1101 1, 01010 3, 11011 2.
ANALYSIS     Equations -> characteristic equation for every (state, input) -> table -> diagram -> run an input -> merge states that behave alike.
SYNTHESIS    Words -> diagram -> table -> reduce -> assign codes -> excitation -> minimise with don't-cares -> circuit -> CHECK THE UNUSED ROWS.
REDUCTION    Equal rows => equivalent (not conversely).  Moore: split by outputs, then split blocks whose members go to different blocks, until nothing changes.
             Pair at distance d is separated in round d - 1.   7 states -> 4 means 3 flip-flops -> 2.
ASSIGNMENT   N states in k flip-flops: 2^k (2^k - 1) ... (2^k - N + 1) assignments; k! 2^k per group (8 for k = 2, 48 for k = 3); the division is not always exact (4 in 3: 38, not 35).
             Cost differs inside a group.  "Adjacent codes" is a heuristic.  One-hot: simple logic per flip-flop, no output decoder, N flip-flops.
LOCK-UP      An unused code that no input leaves (and that other unused codes may enter).  After minimising with don't-cares evaluate the unused rows; remedy: write them (to the reset state, output 0).
CLASSIC      Serial adder (LSB first): D = A B + A Q + B Q, Z = A xor B xor Q.   2's complementer (LSB first): D = Q + X, Z = X xor Q: copy to the first 1, then invert.
             Mod 3 (MSB first): d(r, b) = (2 r + b) mod 3.   Parity: T flip-flop with T = X.
CONVERSION   Mealy -> Moore: states (state, output), at most N x (number of outputs); Moore output = Mealy output one cycle later.
             Moore -> Mealy: destination rule (output one cycle earlier, same states, may reduce); source rule (same cycle, same states).
TIMING       Mealy pulse width = T - x_d + t_cq (x_d >= t_cq; x_d = input delay after the edge; gate delays cancel).  Moore output: a full cycle, t_cq + one gate after the edge.
             Registered Mealy output: one cycle later, a full cycle wide.   Cycle k lies between edge k - 1 and edge k.
GLITCH       A Mealy output passes input glitches.  A Moore output decoded from several flip-flops can glitch when the bits change at different times.
             Cures: register the output; take it from one flip-flop (one-hot); choose a code with no multi-bit change through the output state (impossible with 2 flip-flops here).
PYQ          2019 Q39: C  (D = (A Q)', next Q: 00 -> 1, 01 -> 1, 10 -> 1, 11 -> 0).   2020 Q39: A  (the overlapping 01010 detector).
```

---

## 17. Self-test before you move to D11

You are ready if you can, **without looking**:

- [ ] state the time convention, and say when a Mealy and when a Moore output changes
- [ ] tell Moore from Mealy in a diagram, and draw the D, T and JK flip-flop diagrams from their characteristic equations
- [ ] give the number of flip-flops (binary and one-hot) and the number of unused codes for any `N`
- [ ] analyse a circuit: equations, state table, diagram, a run of an input, and the merge of states that behave alike
- [ ] build a sequence detector (Mealy or Moore, overlapping or not) from the prefix rule, with borders and fall-backs, and give its size
- [ ] synthesise a small machine in the seven steps and **evaluate the unused rows**
- [ ] reduce a machine by Moore's method and by the implication table
- [ ] count state assignments, and say why the cost depends on the assignment and why "adjacent codes" is only a heuristic
- [ ] find a lock-up in a table and cure it
- [ ] design the serial adder, the serial complementer, the modulo-3 recogniser and the parity checker
- [ ] convert Mealy to Moore and back, and say what shifts by one cycle
- [ ] compute the width of a Mealy output pulse, and say when a Moore output can glitch and what the remedies are
- [ ] solve 2019 Q39 and 2020 Q39 from the paper
- [ ] score at least 17/20 on `DE10_Conceptual_Questions.md`

**D11 preview: data converters.** Day 11 leaves the purely digital world. A **sample-and-hold** circuit freezes an analogue voltage; a **DAC** turns a binary word into a voltage (weighted resistors, the R-2R ladder); an **ADC** turns a voltage into a word (flash, counter, successive-approximation and dual-slope types). The counter and successive-approximation converters contain a small state machine of exactly this day's kind: a counter or a register that steps through states while a comparator answers "too high" or "too low". The questions ask for the resolution, the quantisation error, the output code for a given input and the conversion time.

---

## 18. Sources and further reading

**Pages read for this note.**

- **Gate-O-Pedia notes** (`01_Notes/GateOPedia_EC_ShortNotes_PW_2022.pdf`; footer "GATE WALLAH ELECTRONICS & COMMUNICATION HANDBOOK"), **pp. 5.66 – 5.67** (PDF pages 366 – 367), **both viewed as page images** and read as text. They contain: the end of the synchronous counter design (the D-flip-flop equations and Fig. 4.40, which belong to D9); §4.12.2 "Synchronous Sequential Circuit Models" (a sentence on each of the Mealy and Moore models, one block diagram, Fig. 4.41, and a sentence on the algorithmic state machine); §4.12.3 "State Diagram" (nodes and directed arcs) and the state diagrams of the D flip-flop (Fig. 4.42) and of the JK flip-flop (Fig. 4.43). **That is all: two pages.** **Things found wrong or loose on them:** (1) "finite **stable** machine (FSM)" should read finite **state** machine; (2) the Mealy sentence "the next of the function depends on present state as well as present inputs" has lost the word **output**; (3) the Moore sentence "In more model, the next state depends on the present state" says **next state** where it must say **output** (and "more" for Moore): as printed it describes every machine; (4) "**algorithms** state machine (ASM)" should be algorithmic; (5) "directed **are** between the nodes" is a typo for arcs, and the sentence "we use each (/) for representing present state and the next state" is garbled (I read it as the slash that separates the input from the output on a Mealy arrow); (6) there is **no Mealy block diagram**: Fig. 4.41 is captioned only "Fig. 4.41."; (7) the caption of Fig. 4.40 says "8-bit Synchronous Counter Circuit" while the drawing, as I read it, has three flip-flops, FF0, FF1 and FF2. The two flip-flop diagrams (Fig. 4.42 and 4.43) are correct as I derived them (§3). **Not on the pages at all:** sequence detectors, synthesis, state reduction, state assignment, unused states, the classic machines, the conversion between the models and the timing and glitches of the outputs.
- **Wikipedia, read as text extracts.** *Moore machine*, *Mealy machine*, *Hazard (logic)*, *DFA minimization* and *One-hot* **in full**; *Finite-state machine* and *Knuth–Morris–Pratt algorithm* **in part** (for the first, the first part of the article as text and the rest only as a summary, so I take **nothing** from the part I did not read; for the second, the partial-match table, but not an automaton view of the algorithm). What I took: the definitions of the two models (state only, against state and input), the statement that Mealy machines "tend to have fewer states" and that Moore outputs change at the clock edge "always one cycle later" (the page marks that comparison as lacking sources, so I rely on §11 and §12, which prove them for the machines of this day), that not every Mealy machine converts exactly to a Moore machine (the output shifts in time), that a one-hot machine needs no decoder, the definitions of static and dynamic hazards, the practice of registering outputs, Moore's partition refinement and its bound of `n` steps, and the definition of the partial-match (failure) table. **Loose spots on those pages:** the *Mealy machine* comparison section is uncited, the *Moore machine* page carries a "needs more citations" banner, the register-the-output sentence of the *Hazard* page is tagged "citation needed", and the *Finite-state machine* extract has template placeholders in its event table.
- **The past-year questions:** the question papers and answer keys in `02_Previous_Year_Papers/`. The 2019 – 2021 papers have **no text layer**: I found **2019 Q39 and 2020 Q39 on page images**, the 2019 key is an image too (I read **C**), and the 2020 key has a text layer (**A**). So **a state-machine question in 2019 – 2021 may have been missed**. For 2022 – 2026 I searched the text (§13): the only hit was the Markov-chain question 2022 Q48.

**Not on those pages, so derived here and verified in this repository** (`tools/verify_de10.py` with `tools/de10_lib.py`, built on `tools/digital_lib.py` and `tools/de09_lib.py`; figures by `tools/make_figures_de10.py` with `tools/fsm_draw.py`): the number of flip-flops and unused codes; the D, T and JK diagrams; the Mealy and Moore edge detectors and the detector of `1 0`; the two analysed circuits; the synthesis of the 101 detector in D and JK form, and the Moore version; the borders, the four versions of the 101 detector and the prefix-rule machines (against the direct definition on all inputs of 12 bits) and the minimal sizes of all 252 detectors; the seven-state reduction by two methods with its proof, and the five-state merge; all 24 assignments of the 1101 detector, the one-hot designs and the orbit counts; the 01010 detector in three flip-flops, its lock-up, all 6720 assignments and the remedy; the four classic machines against arithmetic; the conversions in both directions for all 252 detectors; the timing, the width formula over 192 combinations, the two glitches and the remedy checks; the two past-year questions; and the 20 conceptual questions and 6 practice problems.

**Limits.** All the simulations use an **integer-nanosecond transport-delay model**: every pulse passes, there is **no inertial delay** (real gates swallow pulses shorter than their own delay), no wire delay, no loading, no setup or hold violation and **no metastability**; an input that changes 4 ns after the clock is assumed to be synchronous with it. The glitch results therefore say what **can** happen in the model, not what **will** on silicon. The count of **12 lock-up designs** among the 6720 assignments depends on how my minimiser breaks ties between equal covers. I treated **completely specified, clocked (synchronous)** machines only: no machines with don't-care next states or outputs, no **asynchronous** (fundamental-mode) sequential circuits, no hazard-free covers. The statements that a Mealy machine never needs more states than a Moore machine, and that the conversions are exact up to one cycle, rest on the constructions of §11 and were **checked on the machines of this note and on all 252 detectors**, not on arbitrary machines. The 2019 – 2021 papers are image-only (see above). **I did not read a textbook for this note.**

**Recommended practice:** the finite-state-machine chapters of M. Morris Mano, *Digital Design*, and of J. F. Wakerly, *Digital Design: Principles and Practices* (state diagrams, sequence detectors, state reduction and assignment), and an NPTEL digital-circuits course for more design problems; I did **not** read them for this note.
