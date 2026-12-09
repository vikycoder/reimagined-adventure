# Digital Day 8 — Timing Analysis: Delays, Setup and Hold, Maximum Clock Frequency

**Covers:** the delay of a gate (the 50 % points, `t_pLH` and `t_pHL`) · the delay of a chain of gates (it depends on the direction of the input edge) · contamination delay and propagation delay of a block, and the uncertainty window between them · arrival times, required times, slack, the critical path and static timing analysis · false paths (2021 Q31) · loops: the cross-coupled NAND pair (2023 Q34), the multiplexer loop (2024 Q41) and the ring oscillator · flip-flop timing: clock-to-Q, setup, hold, the aperture, recovery and removal · the setup constraint and the maximum clock frequency (2020 Q50, 2025 Q62) · the hold constraint and clock skew · the (period, skew) region in which a circuit works · pipelining, throughput and latency (2023 Q24) · metastability and synchronizers · a real data sheet (SN74HC74) · the six past-year questions 2020 Q50, 2021 Q31, 2023 Q24, 2023 Q34, 2024 Q41 and 2025 Q62
**Matches:** D8 of `03_Study_Plans/Digital_Electronics_13_Day_Plan.md` (Gate-O-Pedia pp. 5.51 – 5.53; **the notes only define the operating characteristics of a flip-flop (propagation delay, set-up time, hold time, clock-pulse width, maximum clock frequency); the delay of a path, contamination delay, arrival times, false paths, skew, the two constraints with their derivations, pipelining and metastability come from Wikipedia and data sheets and are verified here**)
**Time:** about 6 hours in total
**Companion:** `DE08_Conceptual_Questions.md`, 20 GATE-style conceptual questions with solutions
**Needs from earlier days:** D2 (gate-level circuits, the XOR gate), D3 (static hazards: they come from unequal path delays), D5 (the ripple-carry adder: a long chain of gates), D6 (the multiplexer and its select input), D7 (flip-flops: clock-to-Q, the release race of §2.3 and the six-NAND flip-flop of §12.1).

> **Why this day matters.** The GATE 2027 syllabus in this repository (`00_Syllabus/GATE2027_EC_Syllabus.pdf`) names **"propagation delay, setup and hold time, critical path delay"** under sequential circuits, and **"instruction pipelining"** under computer organization. Six past-year questions sit on this day, **10 marks** in all: **2020 Q50** (2 marks: two flip-flops with different delays, setup and hold times and an XOR and a NAND in the data path; the maximum clock frequency is 76 to 77 MHz), **2021 Q31** (2 marks: AND gates, an XOR and two multiplexers; the longest path on the drawing is 8 ns but the true maximum delay is **6 ns**, because the 8 ns path is a *false path*), **2023 Q24** (1 mark: three D flip-flops in series at 1 GHz; throughput 1000 Mbit/s and latency 3 ns), **2023 Q34** (1 mark: two cross-coupled NAND gates of 1 ns each; the "critical path delay" is 2 ns), **2024 Q41** (2 marks: a 10 ns multiplexer whose output feeds its own inputs; a 50 MHz square wave) and **2025 Q62** (2 marks: two flip-flops and an AND gate; 200 MHz). All six are solved by adding the right delays along the right path, and knowing **which flip-flop contributes which number**: the clock-to-Q delay of the flip-flop that *launches* the data and the setup time of the one that *captures* it (§7 – §10). Read §1 – §3 as the vocabulary (what a delay is and why a block has two of them), §4 – §6 as the *method* (arrival times, which paths really matter, loops) and §7 – §11 as the two inequalities that every sequential timing question uses.

Every number in this note is recomputed by `tools/verify_de08.py`, which uses a small **integer-tick transport-delay simulator with direction-dependent gate delays and rising-edge D flip-flops** written for this day (`tools/de08_lib.py`, built on the gate simulators of D5 and D7, `tools/arith_lib.py` and `tools/de07_lib.py`). It checks: the delay of chains of 1 to 8 inverters; the contamination and propagation delay of `y = (a⊕b)·c` on all 64 input changes and on 150 random circuits; the arrival times of the worked example of §4; the circuit of 2021 Q31 on all 1024 input changes (the time of the last output change, and which of its ten input-to-output paths are false); the NAND pair of 2023 Q34 on every change of its inputs from every stable state; the multiplexer loop and a ring oscillator; the clock-to-Q, setup and hold times of the six-NAND flip-flop of D7 for both directions of the data; the maximum clock frequency of 2020 Q50 and 2025 Q62 by exhaustive simulation (all initial states and 64 input sequences each); a grid of 333 (period, skew) pairs against the two inequalities of §8 and §9 (0 disagreements); 160 random synchronous circuits; the shift register of 2023 Q24 over 48 bits; pipelines of 1 to 12 stages; the numbers copied from the SN74HC74 data sheet; and the 20 conceptual questions. Every figure asserts the numbers it draws.

## How to use this note

| Step | What | Time |
|---|---|---|
| 1 | Read §1 – §3 (gate delay, chains of gates, contamination and propagation delay). **Redo the five-inverter chain of §2 and the `y = (a⊕b)·c` window of §3 with the page covered** | 55 min |
| 2 | Read §4 – §6 (arrival times and slack, false paths, loops) | 55 min |
| 3 | Read §7 – §10 (flip-flop parameters, setup, hold and skew, the period–skew region). **Derive both inequalities yourself from a timeline** | 75 min |
| 4 | Read §11 – §13 (pipelining, metastability, a real data sheet) | 35 min |
| 5 | Do §14: the six past-year questions. Try each from the paper first | 50 min |
| 6 | Do §15 practice problems, then read §16 (mistakes) | 45 min |
| 7 | Take the **20 conceptual questions** (timed, then review the ones you missed) | 40 min |
| 8 | Copy §17 onto your Digital formula sheet | 10 min |

---

## 1. The delay of one gate

### 1.1 What is measured

![Figure 1: the delay of one gate](figures/de08_gate_delay.png)

A real gate answers an input change after a short time. The accepted way to measure it (figure 1; Gate-O-Pedia, pp. 5.51 – 5.52, uses the same 50 % points for a flip-flop, with the clock edge as the "input") is **from the 50 % point of the input edge to the 50 % point of the output edge it causes**; Wikipedia's article on propagation delay gives the same definition for a logic gate. Two numbers are needed, because the two output directions usually differ (the pull-up and pull-down networks of D4 are different circuits):

| Symbol | Meaning |
|---|---|
| `t_pLH` | delay when the output goes **low to high** |
| `t_pHL` | delay when the output goes **high to low** |
| `t_pd` | the single "propagation delay" of a GATE question or a data sheet. When a question gives **one** number for a gate, use it for both directions. A data sheet that prints one `t_pd` uses the **larger** of the two (footnote A of the SN74HC74 data sheet: "the maximum between tPLH and tPHL is used for tpd") |
| `t_t` | the **transition time**, 10 % to 90 % of an edge: it says how steep an edge is and is **not** a delay (the orange note in figure 1) |

Gate-O-Pedia's own definition is the one for a flip-flop: the propagation delay is "the time interval required after an input signal has been applied for the resulting output change to occur", with the clock edge as the input (`t_PLH`: clock edge to a low-to-high output; `t_PHL`: clock edge to a high-to-low output; and two more from the preset and clear inputs). The same two letters `LH` and `HL` name the **direction of the output**, not of the input; for an inverter the input moves the other way.

### 1.2 Why this matters: delays add along a path

Along a path of gates the delays **add**, but each gate must be taken **for the direction in which its own output moves on that trip**. That one sentence explains §2, and it explains why the textbook "multiply by the number of gates" is only right when `t_pLH = t_pHL`.

---

## 2. A chain of gates: the delay depends on the direction of the input edge

![Figure 2: five inverters with different rising and falling delays](figures/de08_chain.png)

Take five inverters in series with `t_pLH = 2 ns` and `t_pHL = 3 ns` (figure 2). If the **input rises**, the first inverter's output **falls** (`t_pHL = 3`), the second rises (`t_pLH = 2`), the third falls (3), the fourth rises (2), the fifth falls (3): **3 + 2 + 3 + 2 + 3 = 13 ns**. If the **input falls**, the first output rises, and the sum is **2 + 3 + 2 + 3 + 2 = 12 ns**. The delay of the chain is 13 ns for one direction and 12 ns for the other, and "the delay of the chain" in a question means the **larger** one, **13 ns**, unless it asks for a particular edge. The two tempting shortcuts are both wrong: `5 × t_pHL = 15` (it forgets that the stages alternate) and `5 × (2 + 3)/2 = 12.5` (an average is right only for an even number of stages). I checked both against the simulator: **(13, 12)** for five inverters.

For `n` inverters:

```
input rising :   ceil(n/2) · t_pHL  +  floor(n/2) · t_pLH
input falling:   ceil(n/2) · t_pLH  +  floor(n/2) · t_pHL
```

I verified both formulas on chains of **1 to 8 inverters** by simulation. With `t_pLH = 2` and `t_pHL = 3`:

| `n` | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| input rising (ns) | 3 | 5 | 8 | 10 | 13 | 15 | 18 | 20 |
| input falling (ns) | 2 | 5 | 7 | 10 | 12 | 15 | 17 | 20 |

Two rules fall out of the table. **An even number of inverting stages** gives the **same delay for both directions**, `n·(t_pLH + t_pHL)/2` (four inverters: 10 ns either way). **An odd number** gives two different delays, `t_pHL − t_pLH` apart (five inverters: 13 against 12). The same idea applies to any chain of inverting gates (NAND, NOR) and, with the non-inverting gates (AND, OR, buffer), to the sum of the two delays of the gate for the direction in which the output actually moves.

---

## 3. Contamination delay and propagation delay of a block

### 3.1 One block, two delays

![Figure 3: contamination delay and propagation delay](figures/de08_tcd_tpd.png)

A combinational block has many paths from its inputs to its output, of different lengths. After an input changes:

- the output **cannot change before the shortest path has had time to act**: this time is the **contamination delay** `t_cd` (the output is "uncontaminated" until then and still shows its old value);
- the output **is final no later than the longest path**: this time is the **propagation delay** `t_pd`;
- in between, **anything can happen**: the output may change once, several times (glitches, D3 §8) or not at all. The width of this **uncertainty window** is `t_pd − t_cd` (panel b of figure 3).

Example (figure 3): `y = (a ⊕ b)·c`, XOR 4 ns, AND 2 ns. The **longest path** is `a` or `b` → XOR → AND = 4 + 2 = **6 ns = t_pd**; the **shortest** is `c` → AND = **2 ns = t_cd**. I simulated **all 8 × 8 = 64 changes** of `(a, b, c)` (every old value to every new value): in **36** of them `y` does not change at all; in the other 28 `y` changes, and its **last** change is at **2 ns in 12** of them and at **6 ns in 16** of them (panel c). So `y` never changes before 2 ns and is always finished by 6 ns, and both ends of the window are reached. Gate-O-Pedia does not define `t_cd`; Wikipedia's article on propagation delay says that differences between the delays of parallel paths are the main cause of glitches and dynamic hazards, which is exactly this window.

### 3.2 Where each number is used

| Number | Meaning | Used for |
|---|---|---|
| `t_pd` (or `t_logic,max`) | longest path | the **setup** constraint (§8): the data must have arrived *in time* |
| `t_cd` (or `t_logic,min`) | shortest path | the **hold** constraint (§9): the data must not arrive *too early* |

For a **flip-flop** the same pair appears as `t_cq,max` and `t_cq,min` (§7). A block described by one number alone (a single "propagation delay") is being used for both: the question has given you no window.

### 3.3 Random circuits

To see that the window is general I generated **150 random circuits** of 9 gates (AND, OR, NAND, NOR, XOR, NOT, 2:1 MUX) with random gate delays of 1 to 5 ns and applied **every** change of the four inputs to each. In **all 150** every output change fell **between the shortest-path sum and the longest-path sum**. The longest path was really reached in 99 circuits, the shortest in 117; in **34 circuits the longest path is never used by any input change** (§5 explains why) and in 17 the output never changes at all.

---
## 4. Arrival times, the critical path, slack and static timing analysis

### 4.1 The rule

![Figure 4: arrival times and the critical path](figures/de08_arrival.png)

Give every input an **arrival time** (0 unless the question says otherwise: a late input is the whole point of some problems). Then, gate by gate from the inputs to the output:

```
arrival at a gate output  =  (the latest arrival among its inputs)  +  (the delay of the gate)
```

The **critical path** is the path that sets the arrival time of the output; trace it back by following, at every gate, the input that arrived **last**. The **required time** at a node is the latest moment at which the signal may arrive (at a flip-flop input: the next clock edge minus the setup time, §8), and

```
slack  =  required time  −  arrival time
```

Positive slack: the path is fast enough. Zero slack: it just makes it. **Negative slack is a setup violation.**

**Worked example (figure 4).** Inputs `a`, `b`, `d` arrive at 0 ns and `c` arrives at **3 ns**. The gates are `g1 = NAND(a, b)` 1 ns, `g2 = NOR(g1, c)` 2 ns, `g3 = XOR(g2, d)` 3 ns, `g4 = AND(g1, g3)` 2 ns and `o = OR(g4, g2)` 1 ns. Then

```
g1 = 0 + 1 = 1       g2 = max(1, 3) + 2 = 5       g3 = 5 + 3 = 8       g4 = max(1, 8) + 2 = 10       o = max(10, 5) + 1 = 11
```

The critical path is `c → NOR → XOR → AND → OR = 3 + 2 + 3 + 2 + 1 = 11 ns`: it **starts at the late input**, not at the first gate. If `c` also arrived at 0 the output would arrive at **9 ns** (along `a → NAND → NOR → XOR → AND → OR = 1 + 2 + 3 + 2 + 1`), so ignoring the late input would be 2 ns optimistic. With the output required by 12 ns the slack is `12 − 11 = 1 ns`. (Latest arrival at `o` along each input: `a`, `b` 9 ns, `c` 11 ns, `d` 3 + 2 + 1 = 6 ns.) I checked the five arrival times by simulation of the netlist.

### 4.2 Static timing analysis (STA)

**Static** means **input-independent**: STA does not apply input vectors. It computes the worst-case arrival time at every node in one pass over the circuit graph (in the order of the gates, so the time grows only linearly with the number of connections) and compares it with the required time. Wikipedia's article on static timing analysis gives the reason it replaced the older method: engineers used to *guess* the longest paths, write test vectors to exercise them and run chips to see how fast they could go, and the guessed path might not be the real critical path, process variation was hard to account for and hold-time constraints were not verified at all. Two things to remember:

- **STA is never optimistic with the delays it is given**: it reports at least the real worst-case delay, because it considers every path. It can be **pessimistic**: it counts paths that no input can ever use (§5, **false paths**) and, if the delay numbers are the worst case for every gate at once, it assumes that all gates are slow together (Wikipedia, "corners").
- STA keeps **two** numbers at each node, the **latest** arrival (longest path, maximum delays: for setup) and the **earliest** arrival (shortest path, minimum delays: for hold), which is the pair `t_pd` and `t_cd` of §3. The latest one is reported in the exam as "the critical path delay".

---

## 5. False paths: the longest path on the drawing is not always the longest delay

### 5.1 2021 Q31

![Figure 5: a false path](figures/de08_false_path.png)

The delays are XOR 4 ns, AND 2 ns, multiplexer 1 ns, and "all inputs `P, Q, R, S, T` are applied simultaneously and held constant". The question asks for the **maximum propagation delay** of the circuit: (A) 3 ns (B) 5 ns (C) 6 ns (D) 7 ns. The netlist is `g1 = P·Q`, `x = Q ⊕ R`, `g2 = R·S`, `m1 = MUX(T; 0: x, 1: g2)`, `a3 = g1·m1`, `Y = MUX(T; 0: g1, 1: a3)`.

Adding delays along the drawing gives the arrival times `g1 = 2`, `x = 4`, `g2 = 2`, `m1 = 5`, `a3 = 7`, `Y = 8`: the longest path on the drawing is **8 ns**, `Q` or `R → XOR → MUX1 → AND → MUX2` (the red path in figure 5). **8 ns is not among the options**, which is the hint. Both multiplexers are controlled by the **same signal `T`**. To let the XOR output through `MUX1`, `T` must be **0** (the XOR is its input 0); to let `a3` through `MUX2`, `T` must be **1** (`a3` is its input 1). `T` cannot be 0 and 1 at once, so **no change of the inputs can ever send a transition along that path**: it is a **false path**. The longest path that can be used is `R` or `S → AND → MUX1 → AND → MUX2 = 2 + 1 + 2 + 1 =` **6 ns** with `T = 1` at both multiplexers (the green path). **Answer (C)**; the official key says **C**.

I checked this three ways:

1. **Simulation of all 32 × 32 = 1024 changes of the five inputs.** The time of the **last** change of `Y` was: no change at all in 696, 1 ns in 27, 3 ns in 192, 4 ns in 31, 5 ns in 30, **6 ns in 48**; **7 ns and 8 ns never occur**. The true maximum delay is 6 ns, the shortest first response 1 ns (the select `T` straight to `MUX2`).
2. **All ten input-to-output paths**, found by following the netlist, with the question "can some input vector send a transition along the whole path?":

| Path | Delay | Can be used? |
|---|---|---|
| `Q → XOR → MUX1 → AND → MUX2` | 8 ns | **no: false** |
| `R → XOR → MUX1 → AND → MUX2` | 8 ns | **no: false** |
| `R → AND(R,S) → MUX1 → AND → MUX2` | 6 ns | yes |
| `S → AND(R,S) → MUX1 → AND → MUX2` | 6 ns | yes |
| `P → AND(P,Q) → AND → MUX2` | 5 ns | yes |
| `Q → AND(P,Q) → AND → MUX2` | 5 ns | yes |
| `T → MUX1 → AND → MUX2` | 4 ns | yes |
| `P → AND(P,Q) → MUX2` (input 0) | 3 ns | yes |
| `Q → AND(P,Q) → MUX2` (input 0) | 3 ns | yes |
| `T → MUX2` (select) | 1 ns | yes |

3. **The delay from each input** (topological against real, when only that input changes): `P (5, 5)`, `Q (8, 5)`, `R (8, 6)`, `S (6, 6)`, `T (4, 4)`. The two false paths are exactly what separates 8 from 5 and 6.

### 5.2 How to find the true longest path

(1) List the paths from the longest down. (2) For each path ask what the **other** inputs of every gate on it must be for a transition to get through: an **AND** needs its other input at **1**, an **OR** at **0**, an **XOR** passes it whatever the other input is, and a **multiplexer** passes a data input only when its select picks that input. (3) If the required values **contradict each other** (here `T = 0` and `T = 1`), the path is false: go to the next one. (4) The first path whose requirements are consistent gives the true maximum delay. This is a hand method for small circuits (it checks one path at a time and ignores subtle interactions between reconverging paths); the simulation above is the real test. Wikipedia's article on static timing analysis states the principle: not all topological paths are functionally feasible, and false paths have to be excluded, because otherwise they "lead to overestimation of timing delays". **When a GATE question gives one control signal to two multiplexers in series, suspect a false path.**

---

## 6. Loops: when a circuit feeds itself

### 6.1 The cross-coupled NAND pair (2023 Q34)

![Figure 6: the NAND pair and the multiplexer loop](figures/de08_loops.png)

**2023 Q34 (1 mark).** "For the circuit shown below, the propagation delay of each NAND gate is 1 ns. The critical path delay, in ns, is __ (rounded off to the nearest integer)." The circuit is the `S'R'` latch of D7 §3: `Q = (A·Q')'` and `Q' = (B·Q)'`.

A circuit with a loop has paths of **unbounded length** (a signal can go round again), so "the longest path" has to be read as **the time the circuit needs to settle after an input change**. After `A` or `B` changes, one gate output moves after 1 ns, the other gate then reacts after another 1 ns, and the pair is stable: **2 ns** (left of figure 6: `A` falls with `B = 1`, `Q` rises 1 ns later and `Q'` falls 2 ns later). I ran **all 12 changes of `(A, B)` from every stable state of the latch** (15 runs in all) with delays of 1 ns: the largest settling time is **2 ns**. The **one change that never settles** is `A` and `B` rising **together** from `0 0` (the release race of D7 §2.3: with two equal gates the outputs oscillate, so there is no settling time at all); the question does not ask about it. **Answer: 2 ns** (the official key: 2). The settling time is always **two gate delays** (2 × 1 ns here), whatever the delay of one gate is.

### 6.2 A multiplexer feeding itself (2024 Q41)

**2024 Q41 (2 marks).** "The propagation delay of the 2×1 MUX shown in the circuit is 10 ns. Consider the propagation delay of the inverter as 0 ns. If `S` is set to 1 then the output `Y` is: (A) a square wave of frequency 100 MHz (B) a square wave of frequency 50 MHz (C) constant at 0 (D) constant at 1." The output `Y` goes back to input 0 and, through the inverter, to input 1 (right of figure 6).

With `S = 1` the multiplexer passes input 1, so **`Y = Y'`**, a loop with one inversion: whenever `Y` has a value, 10 ns later the multiplexer outputs the opposite. `Y` therefore **changes every 10 ns**, and one full period is **two** changes: **period 2 × 10 = 20 ns, frequency 1/20 ns = 50 MHz**. **Answer (B)**; the key says **B**. The tempting 100 MHz is `1/10 ns`, the frequency of one trip round the loop; one trip only inverts the signal, a second trip is needed to bring it back. I simulated both starting values of `Y` (first change after `S` rises at 10 ns and then every 10 ns). With `S = 0` the multiplexer passes input 0 = `Y` itself: the loop **holds**, like a latch (D7 §5).

### 6.3 The rule for a ring

A loop with total delay `D` round the loop and an **odd number of inversions** gives a square wave of **period `2D`**. For a ring of `n` inverting gates of delay `t` each (`n` odd), `D = n·t`, so **`T = 2·n·t`** and `f = 1/(2·n·t)`: D7 §1.3 gave five 100 ps inverters oscillating at 1 GHz, and practice problem P6 below gives seven gates of 0.15 ns at 2.1 ns, 476.19 MHz. An **even** number of inversions gives a latch, not an oscillator.

A **combinational loop also stops static timing analysis**: with a loop there is no longest path (a path can go round once more), so the method of §4 has nothing to report. Real tools break each loop by a constraint (or reject the design); in an exam question the loop is a latch (2023 Q34) or an oscillator (2024 Q41) and you reason about it as above.

---
## 7. The timing parameters of a flip-flop

### 7.1 Five numbers, all measured from the active clock edge

![Figure 7: clock-to-Q, setup time, hold time and the aperture](figures/de08_ff_params.png)

| Parameter | Meaning | Gate-O-Pedia |
|---|---|---|
| `t_cq` (clock-to-Q) | from the active clock edge (50 % point) to the change of `Q` (50 % point). It has a **maximum** `t_cq,max` (used for setup) and a **minimum** `t_cq,min` (used for hold); for some flip-flops it differs for `Q` rising and `Q` falling | the propagation delays `t_PLH`, `t_PHL` of p. 5.52 |
| `t_su` (setup time) | the minimum time for which the data input must be **stable before** the active edge | §4.6.2, p. 5.53 |
| `t_h` (hold time) | the minimum time for which the data input must **stay stable after** the active edge | §4.6.3, p. 5.53 |
| `t_w` (clock pulse width) | the minimum time for which the clock must stay **high** and must stay **low**; "failure to clock pulse width results in unreliable triggering" | §4.6.4, p. 5.53 |
| `f_max` | the highest rate at which the flip-flop can be reliably operated | §4.6.5, p. 5.53 |

The two together define the **aperture** (or sampling window): `D` must not change between **`t_su` before** and **`t_h` after** the edge, a window of width **`t_su + t_h`**. Figure 7 draws a flip-flop with `t_su = 3 ns`, `t_h = 1 ns`, `t_cq` between 2 and 4 ns and the edge at 10 ns, so the aperture is **4 ns**, from 7 to 11 ns. A change of `D` at 3 ns (7 ns before the edge) is legal; one at 8 ns (2 ns before: it needs at least 3) is a **setup violation**; one at 10.5 ns (0.5 ns after: it needs at least 1) is a **hold violation**; and one at **exactly 11 ns** (`t_h` after the edge) is legal with zero margin. The forbidden window is the **open** interval: a change exactly at either end is allowed, because the data-sheet numbers are *minimum* times that must be met. Inside the window the flip-flop may capture the old value, the new value or neither (§12). `Q` itself changes between `t_cq,min` and `t_cq,max` after the edge (the shaded box), which is why `t_cq` appears with two values in the constraints of §8 and §9.

Data sheets also list a **recovery** and a **removal** time for the asynchronous `PRE'` and `CLR'` inputs (how long before and after a clock edge they must have become inactive); the SN74HC74 sheet gives the first as "setup time before CLK↑, PRE or CLR inactive" (25, 5 and 4 ns at 25 °C for 2, 4.5 and 6 V). GATE has not asked about them.

### 7.2 What the numbers are for the six-NAND flip-flop (measured)

![Figure 8: where D may change, measured on the six-NAND flip-flop](figures/de08_aperture.png)

D7 §12.1 built a positive-edge D flip-flop from six NAND gates and counted its clock-to-`Q` delay as 2 gate delays for `Q` rising and 3 for `Q` falling. I now measured its setup and hold times on the same netlist (every NAND gate delay `d`, divided into 20 steps; a change of `D` was moved across the clock edge in steps of `d/20`; **transport** delays, in which every pulse passes). Result, in gate delays:

| `D` moves | setup time `t_su` | hold time `t_h` | window in which a change of `D` is unresolved |
|---|---|---|---|
| **rising** | 1 `d` | 1 `d` | from 1 `d` before to 1 `d` after the edge |
| **falling** | 2 `d` | 0 | from 2 `d` before the edge up to the edge |

The aperture is **2 `d` wide in both cases, but it sits in a different place**: the setup and hold times depend on the **direction** of the data, because the data goes through different gates inside the flip-flop. A data sheet prints the **worst** of each: **`t_su = 2 d`, `t_h = 1 d`** and `t_cq` = 2 `d` (`Q` rising) or 3 `d` (`Q` falling). For comparison, the SN74HC74 data sheet of §13 lists `t_su = 20 ns` and `t_h = 0` at 4.5 V and 25 °C: a hold time of **0**, like the one measured above for a falling `D`, appears in a real data sheet too (I do not claim that the HC74 contains this particular circuit).

Inside the unresolved window **this idealised model keeps oscillating for ever** (runt pulses chase each other round the cross-coupled gates); a real flip-flop hangs near the middle level for a while and then drops to 0 or 1: **metastability** (§12).

---

## 8. The setup constraint and the maximum clock frequency

![Figure 9: the setup constraint](figures/de08_setup.png)

Two flip-flops with combinational logic between them (figure 9): **A launches** new data at a clock edge, **B captures** it at the **next** edge, one period `T` later. After the launch edge the new data appears at `Q_A` after `t_cq`, goes through the logic (at most `t_logic,max`) and must be **stable at `D_B` at least `t_su` before** the capture edge:

```
t_cq,max (A)  +  t_logic,max  +  t_su (B)   ≤   T            (setup, no skew)
```

With `t_cq = 2 ns`, logic 3 ns and `t_su = 1 ns` (figure 9), `T ≥ 2 + 3 + 1 = 6 ns`, so **`f_max = 1/6 ns = 166.67 MHz`**. At `T = 8 ns` the **slack** is `+2 ns` (the data waits for the edge), at `T = 6 ns` it is 0 (the fastest clock that works) and at `T = 5 ns` it is `−1 ns`: a **setup violation**, the data arrives 1 ns too late.

**The rule that decides most exam questions: the launching flip-flop contributes its `t_cq`, the capturing flip-flop contributes its `t_su`.** A flip-flop's own `t_su` does not add to its own `t_cq` unless the path starts *and* ends at it (a feedback path). The wrong answers of the questions of §14 are almost all this mistake (2020 Q50: using FF1's numbers for both terms, `3 + 5 + 4 = 12 ns`). The hold time of the capturing flip-flop plays **no** part in the setup constraint.

**Several paths.** Write the constraint for **every** pair of flip-flops and every path between them; the clock period must satisfy all of them, so `T_min` is the **largest** of the individual requirements, and **`f_max = 1/T_min`**. Two special cases: a flip-flop whose output goes back to its own input through logic (a counter bit, a state register) is both launcher and capturer, so `T ≥ t_cq + t_logic + t_su` with its own numbers; a toggle flip-flop (`D = Q'`, no logic) needs `T ≥ t_cq + t_su`. A path from an **input** pin that arrives `t_in` after the clock edge gives `T ≥ t_in + t_logic + t_su` (2020 Q50 uses this for the input `IN`).

**Skew.** If the capturing flip-flop's clock arrives `δ` later than the launching one (`δ = capture clock − launch clock`, §9), the capture edge is `T + δ` after the launch edge and the constraint becomes

```
T   ≥   t_cq,max  +  t_logic,max  +  t_su  −  δ            (setup)
```

(Wikipedia's clock-skew article gives `T ≥ reg + path_max + J + S − (s_d − s_s)`, the same with a jitter term `J` that this note leaves at 0.) A late capture clock gives the data **more** time: `δ = +1 ns` brings the example to `T ≥ 5 ns`, 200 MHz; an early capture clock (`δ = −2 ns`) needs `T ≥ 8 ns`, 125 MHz.

---

## 9. The hold constraint and clock skew

### 9.1 The inequality

![Figure 10: the hold constraint and skew](figures/de08_hold_skew.png)

Setup asks that the new data arrive **early enough** for the **next** edge. Hold asks that it **not arrive too early** for the **same** edge. The edge that launches new data from A is also an edge at which B must still capture the **old** data. B needs its input stable until `t_h` after *its* clock edge, which is `δ` after the launch edge; the new data cannot arrive earlier than `t_cq,min + t_logic,min`. So

```
t_cq,min (A)  +  t_logic,min   ≥   t_h (B)  +  δ        ⟺        δ  ≤  t_cq,min + t_logic,min − t_h        (hold)
```

**The period `T` does not appear.** A hold violation is checked at **one** edge and **cannot be cured by slowing the clock** (Wikipedia: a hold violation "is more serious than a setup violation because it cannot be fixed by increasing the clock period"). The cures are more delay in the data path (a buffer, which also lengthens the setup path) or less skew. The **hold slack** is `t_cq,min + t_logic,min − t_h − δ`.

Left of figure 10: `t_cq = 2 ns`, logic 3 ns, `t_h = 1 ns`, so new data arrives at `D_B` 5 ns after the launch edge. With `δ = 0` the hold window of B ends 1 ns after the edge: margin `5 − (0 + 1) = 4 ns`. With `δ = 4 ns` the window ends at 5 ns, exactly when the data arrives: margin **0**, still legal. With `δ = 6 ns` the window runs 6 to 7 ns, past the arrival at 5 ns: margin `5 − 7 = −2 ns`, a **hold violation**; the maximum skew is **4 ns**.

### 9.2 The sign of the skew

| | capture clock **later** than launch clock (`δ > 0`) | capture clock **earlier** (`δ < 0`) |
|---|---|---|
| setup (`T ≥ … − δ`) | **helped**: more time | **hurt** |
| hold (`δ ≤ …`) | **hurt**: closer to the limit | **helped** |

This is Wikipedia's statement too: "positive clock skews are good for fixing setup violations, but can cause hold violations; negative clock skew can guard against a hold violation, but can cause a setup violation". **Sign convention warning:** that article defines the skew as `T_skew = T_Ci − T_Cj` (source minus destination) but then calls the skew *positive* when the receiving register's clock is *later*, which is the opposite sign; its inequalities use `s_d − s_s` (destination minus source), as this note does. In a question, take the sign from the **words** ("the clock of FF2 is delayed by 1 ns"), not from a formula.

**Useful skew.** Delaying the clock of one flip-flop relaxes the **setup** constraint of the path that **ends** there by the added delay (and tightens that path's hold constraint), while for the path that **starts** there it tightens setup and relaxes hold; Wikipedia gives the example of a short shift-register path that is close to a hold violation being rescued by adding a clock delay in front of its **launching** flip-flop.

### 9.3 Measured on two six-NAND flip-flops

Right of figure 10: two six-NAND flip-flops of D7 in a row (the first one's `Q` goes straight to the second one's `D`), the second clock `δ` late. Data **rising**: the second flip-flop shifts correctly for `δ` up to **1 `d`**, its result is unresolved between 1 and 3 `d`, and for `δ ≥ 3 d` the data **races through**: the second flip-flop captures the new data launched by the **same** edge, so the data skips a stage. Data **falling**: correct up to **3 `d`**, unresolved between 3 and 5 `d`, race-through from **5 `d`**. The formula `δ ≤ t_cq,min − t_h` gives **`2 − 1 = 1 d`** for rising data and **`3 − 0 = 3 d`** for falling data, exactly the measured limits (the `t_cq` is that of the output that carries the data, 2 `d` for `Q` rising and 3 `d` for `Q` falling, and `t_h` is that of the data direction, §7.2); the worst case of both is `1 d`. A shift register built from edge-triggered flip-flops is therefore a **hold-critical** circuit: there is **no logic** between the stages (`t_logic,min = 0`), so the only protection is `t_cq,min > t_h + δ`.

---

## 10. The region in which a circuit works: period against skew

![Figure 11: the (period, skew) region](figures/de08_period_skew.png)

Take the circuit of figure 9 (`t_cq 2`, logic 3, `t_su 1`, `t_h 1 ns`, one value for each delay). Figure 11 is a map: **every square is one simulation** of the pair with a clock period `T` (3 to 12 ns) and a skew `δ` (−3 to +6 ns), in steps of 0.5 ns, running 10 data bits and reporting setup and hold violations **and** whether the second flip-flop captured the right bit. Squares with `δ ≥ T` were not simulated (333 squares, **201 work**). **Every square agrees with the two inequalities** (I compared all 333): the circuit works exactly when

```
T  ≥  6 − δ          and          δ  ≤  4
```

Read the map: the dashed **setup limit** `T = 6 − δ` is a diagonal (a longer period cures setup), the dashed **hold limit** `δ = 4 ns` is a vertical line that no period can cross. Marked points: **A** `δ = 0`, `T = 6 ns`, 166.67 MHz; **B** `δ = +1`, `T = 5`, 200 MHz (a late capture clock lets the clock run faster); **C** `δ = +4 ns`, the hold limit (zero margin, still works); **D** `δ = −2`, `T = 8`, 125 MHz.

Four facts the map shows:

1. **A longer period cures a setup violation and never a hold violation.** (I also simulated 160 random synchronous circuits of 2 to 3 flip-flops with random gate delays, setup and hold times and skews: 116 met the hold condition, and all 116 ran without a setup or a hold violation at the period given by the two inequalities; one tick **below** that period a setup violation appeared in 63 of them, and in the rest the longest path is never used by the input sequences tried.)
2. **At zero skew the period can never be shorter than the aperture:** `T ≥ t_cq,max + t_logic,max + t_su ≥ t_cq,min + t_logic,min + t_su ≥ t_h + t_su`, the last step being the hold condition at `δ = 0`. In all 43 zero-skew random circuits `T_min ≥ t_su + t_h`.
3. **Skew trades one constraint for the other**: moving right along a row (more positive `δ`) helps setup and brings the hold limit closer.
4. A circuit with `t_cq,min + t_logic,min < t_h` fails hold even at `δ = 0`: **no clock frequency works**.

**Exam recipe (three lines).** (1) For every launching → capturing pair list the longest and the shortest path. (2) Setup: `T_min = t_cq,max(launcher) + t_logic,max + t_su(capturer) − δ`, then the largest over all pairs. (3) Hold: `t_cq,min(launcher) + t_logic,min ≥ t_h(capturer) + δ` for every pair: if it fails, no clock frequency helps; if the question gives no skew, `δ = 0`.

---
## 11. Pipelining, throughput and latency

![Figure 12: pipelining, and the shift register of 2023 Q24](figures/de08_pipeline.png)

**Throughput** is the number of results per second (a new bit, word or instruction completed every clock period gives a throughput of `1/T`); **latency** is the time one item needs to get from the input to the output. **Pipelining** cuts a long combinational path into `k` stages with registers between them: each stage has a shorter path, so the clock can be faster, and `k` items are in the circuit at the same time. Wikipedia's article on pipelines makes the key point with a car factory: pipelining "does not decrease the latency … It does, however, increase the system's throughput".

For `L` ns of logic cut into `k` **equal** stages, with the register overhead `t_cq + t_su` paid in **every** stage:

```
T = t_cq + L/k + t_su        throughput = 1/T        latency = k · T        speed-up = T(1)/T(k)
```

Figure 12 (top) shows `L = 12 ns`, `t_cq = 1 ns`, `t_su = 0.5 ns`, every period measured by simulation:

| `k` | period `T` (ns) | clock (MHz) | latency `k·T` (ns) | speed-up |
|---|---|---|---|---|
| 1 | 13.5 | 74.07 | 13.5 | 1.00 |
| 2 | 7.5 | 133.33 | 15 | 1.80 |
| 3 | 5.5 | 181.82 | 16.5 | 2.45 |
| 4 | 4.5 | 222.22 | 18 | 3.00 |
| 6 | 3.5 | 285.71 | 21 | 3.86 |
| 12 | 2.5 | 400.00 | 30 | 5.40 |

Three lessons. The **clock rate rises with `k`**, but the **speed-up is always below `k`** (the overhead of 1.5 ns is paid in every stage) and below `(12 + 1.5)/1.5 = 9` however many stages are used: `k = 12` gives only 5.4. The **latency grows** with `k` (13.5 to 30 ns): pipelining raises the **throughput**, not the speed of one result. And the stages must be **balanced**: the period is set by the **slowest** stage, `T = t_cq + max(stage delays) + t_su`, so a stage that is longer than the others wastes the speed of the rest.

**A shift register is the simplest pipeline** (no logic at all). **2023 Q24 (1 mark).** "The synchronous sequential circuit shown below works at a clock frequency of 1 GHz. The throughput, in Mbits/s, and the latency, in ns, respectively, are (A) 1000, 3 (B) 333.33, 1 (C) 2000, 3 (D) 333.33, 3." The circuit is three D flip-flops in series on one clock. At every rising edge **every** flip-flop takes the value at its input, so a new bit enters and a bit leaves at **every** edge: the **throughput is one bit per clock period = 1 bit/1 ns = 1000 Mbit/s**. A bit spends one period in each flip-flop, so the **latency is 3 periods = 3 ns** (figure 12, bottom: bit `b3` is captured by the first flip-flop at edge 4 and by the circuit that reads the output at edge 7). **Answer (A)**; the key says **A**. (B) and (D) divide the throughput by 3, as if the three flip-flops were a single 3 ns stage that handles one bit at a time; (C) would need both clock edges. I simulated the three flip-flops (`t_cq 0.3`, `t_su 0.2`, `t_h 0.1 ns`, 1 GHz) on 48 bits: no setup or hold violation, every bit reaches the output after the same 3 edges, none lost or repeated.

---

## 12. Metastability and synchronizers

This section is **sourced, not simulated**: a logic simulation cannot reproduce it (§7.2), and no past-year question of this list asks for it.

- **What it is.** Wikipedia defines metastability as the ability of a digital system "to persist for an unbounded time in an unstable equilibrium": a signal stuck in the forbidden middle range between 0 and 1, so that the circuit "may be unable to settle into a stable '0' or '1' logic level within the time required for proper circuit operation". It is the middle crossing of the transfer curves of D7 §1.2, and the first example Wikipedia gives is the NOR latch of D7 §2.3 released from `S = R = 1` (both inputs falling at about the same time).
- **When it happens.** A flip-flop whose data changes **inside its aperture** (§7.1) may capture 0, capture 1 or hang in between. The probability that it is still undecided after a time `t` **falls exponentially with `t`** (Wikipedia) but is never zero.
- **How to avoid it.** "Metastable states are avoidable in fully synchronous systems when the input setup and hold time requirements on flip-flops are satisfied" (Wikipedia): this is the whole purpose of the two constraints of §8 and §9. It is **not** avoidable for an input that is **asynchronous** to the clock (a push-button, a signal from another clock domain): it can change at any moment, so sooner or later it changes inside the aperture.
- **What is done about it.** A **synchronizer**: a cascade of D flip-flops (a shift register, §11) clocked by the receiving clock. Wikipedia: "each flip-flop stage adds an additional clock cycle of latency to the input data stream, each stage provides an opportunity to resolve metastability", which brings the failure rate down to a tolerable value. Wikipedia adds that the possibility cannot be removed entirely, only made improbable.

---

## 13. A real data sheet: the SN74HC74

Texas Instruments' **SN74HC74** (SCLS094F, "dual D-type positive-edge-triggered flip-flop with preset and clear", the part used for the toggle application of D7 §12.2). I read its timing tables as text; the numbers below are copied from them (the sheet lists typical and maximum values of `t_pd` and no minimum).

| | 2 V, 25 °C | 4.5 V, 25 °C | 6 V, 25 °C | 2 V, −40 to 85 °C | 4.5 V, −40 to 85 °C | 6 V, −40 to 85 °C |
|---|---|---|---|---|---|---|
| `t_w` clock high or low (ns) | 80 | 16 | 14 | 100 | 20 | 17 |
| `f_clock` (MHz) | 6 | 31 | 36 | 5 | 25 | 29 |
| `t_su` data before CLK↑ (ns) | 100 | 20 | 17 | 125 | 25 | 21 |
| `t_h` data after CLK↑ (ns) | 0 | 0 | 0 | 0 | 0 | 0 |
| `t_pd` CLK → Q, maximum (ns) | 175 | 35 | 30 | 220 | 44 | 39 |
| a loop `Q → D`: `1000 / (t_pd + t_su)` (MHz) | 3.64 | 18.18 | 21.28 | 2.90 | 14.49 | 16.67 |

What to see in it:

1. **`f_clock` is a pulse-width limit.** In all six columns the listed frequency equals `1/(2·t_w)` rounded (`1000/(2·16) = 31.25 → 31`): the clock must stay high for at least `t_w` and low for at least `t_w`. It is the limit of the flip-flop's clock input, **not** of a circuit built from it.
2. **A circuit's limit is lower.** A flip-flop whose `Q` feeds its own `D` (a divide-by-2 toggle, or any state register) needs `T ≥ t_pd + t_su`: at 4.5 V and 25 °C the period `1000/31 = 32.3 ns` allowed by `f_clock` is shorter than `t_pd + t_su = 35 + 20 = 55 ns`, so the real limit is **18.18 MHz**, not 31. The last row is below the listed `f_clock` in all six columns.
3. **Every time in the table grows** as the supply falls from 6 V to 2 V and when the temperature range widens from 25 °C to −40 to 85 °C (and `f_clock` falls). A design must use the **worst-case** column.
4. **`t_h = 0`** in every column: the hold time of this flip-flop is zero, so a chain of these flip-flops on one clock is safe against hold as long as the skew is smaller than the clock-to-Q **minimum**, which this table does not give (hold margin cannot be computed from it).

---

## 14. The six past-year questions (all solved, all match the official keys)

I read the question papers and the answer keys in `02_Previous_Year_Papers/`. The 2019 – 2021 papers have no text layer, so for 2020 Q50 and 2021 Q31 I worked from page images (the crops below). I **solved every question by simulating its circuit** (§5, §6, §8, §11); each result equals the official key. Marks: 2 + 2 + 1 + 1 + 2 + 2 = **10**.

### 14.1 2020 Q50 (2 marks, numerical, key 76 to 77)

![2020 Q50](figures/de08_pyq_2020q50.png)

"For the components in the sequential circuit shown below, `t_pd` is the propagation delay, `t_setup` is the setup time, and `t_hold` is the hold time. The maximum clock frequency (rounded off to the nearest integer), at which the given circuit can operate reliably, is __ MHz." **FF1:** `t_pd = 3`, `t_setup = 5`, `t_hold = 1` ns. **FF2:** `t_pd = 8`, `t_setup = 4`, `t_hold = 3` ns. XOR and NAND: 2 ns each. The input of FF1 is the output of FF2; the input of FF2 is `NAND(XOR(Q1, IN), IN)`.

**Solution.** `t_pd` here is the **clock-to-output** delay of the flip-flop. Two setup paths:

- **FF2 → FF1** (no logic): `T ≥ t_pd(FF2) + t_setup(FF1) = 8 + 5 = 13 ns`.
- **FF1 → XOR → NAND → FF2**: `T ≥ t_pd(FF1) + 2 + 2 + t_setup(FF2) = 3 + 4 + 4 = 11 ns`.

The larger decides: `T = 13 ns`, `f_max = 1000/13 = 76.92 MHz`, **77 MHz** to the nearest integer (the key accepts **76 to 77**, i.e. both the truncated and the rounded value). The question gives no timing for the input `IN`; for any arrival of `IN` between 1 and 5 ns after the clock edge the result is the same (and hold is met), which I checked. **Hold** (not asked): FF1 gets new data at the earliest 8 ns after the edge against `t_hold = 1`: slack 7 ns; FF2 gets it after at least 3 + 2 + 2 = 7 ns from FF1 and `t_IN + 2` ns from `IN`, against `t_hold = 3`, so `IN` must not change earlier than 1 ns after the edge. **The common wrong answer is 12 ns (83 MHz):** `3 + 5 + 4` takes FF1's own `t_pd` and `t_setup` and the 4 ns of logic, or `8 + 4` takes FF2's `t_pd` with FF2's `t_setup`; the path from FF2 ends at **FF1**, whose setup time is 5. I confirmed `T = 13` by exhaustive simulation (all 4 initial states and 64 input sequences): 13 works, 12 fails.

### 14.2 2021 Q31 (2 marks, MCQ, key C)

![2021 Q31](figures/de08_pyq_2021q31.png)

The XOR, AND and multiplexer delays are 4, 2 and 1 ns, the inputs are held constant, and the maximum propagation delay is asked: (A) 3 (B) 5 (C) **6** (D) 7 ns. **Solved in §5.1:** the longest path on the drawing (8 ns, through the XOR) is a **false path** because both multiplexers share the select `T`; the longest usable path is `R` or `S → AND → MUX → AND → MUX = 6 ns`. **Answer (C)**; the key says **C**.

### 14.3 2023 Q24 (1 mark, MCQ, key A)

![2023 Q24](figures/de08_pyq_2023q24.png)

Three D flip-flops in series at 1 GHz; throughput and latency. **Solved in §11:** 1 bit per period = **1000 Mbit/s**, 3 periods = **3 ns**. **Answer (A)**; the key says **A**.

### 14.4 2023 Q34 (1 mark, numerical, key 2)

![2023 Q34](figures/de08_pyq_2023q34.png)

Two cross-coupled NAND gates of 1 ns: the critical path delay. **Solved in §6.1:** the pair settles after **two gate delays**, **2 ns** (largest settling time over all 12 input changes from every stable state, 15 runs). The key says **2**.

### 14.5 2024 Q41 (2 marks, MCQ, key B)

![2024 Q41](figures/de08_pyq_2024q41.png)

A 10 ns multiplexer whose output feeds input 0 directly and input 1 through a 0 ns inverter, with `S = 1`. **Solved in §6.2:** `Y = Y'` every 10 ns, **period 20 ns, 50 MHz square wave**. **Answer (B)**; the key says **B**.

### 14.6 2025 Q62 (2 marks, numerical, key 200)

![2025 Q62](figures/de08_pyq_2025q62.png)

"In the circuit shown below, the AND gate has a propagation delay of 1 ns. The edge-triggered flip-flops have a set-up time of 2 ns, a hold-time of 0 ns, and a clock-to-Q delay of 2 ns. The maximum clock frequency (in MHz, rounded off to the nearest integer) such that there are no setup violations is __." The first flip-flop's input is `AND(Q2, X)` (`Q2` is the output of the second flip-flop, `X` an external signal); the second flip-flop's input is `Q1` directly.

**Solution.** Two setup paths:

- **FF2 → AND → FF1**: `T ≥ t_cq + t_AND + t_su = 2 + 1 + 2 = 5 ns`.
- **FF1 → FF2** (no logic): `T ≥ t_cq + t_su = 2 + 2 = 4 ns`.

The larger decides: `T = 5 ns`, **`f_max = 1000/5 = 200 MHz`**. The question gives no timing for `X`; an arrival up to 2 ns after the edge does not change the result (`2 + 1 + 2 = 5`), which I took (the question asks only for setup violations; the hold slacks are 3 ns and 2 ns with `t_h = 0`). I confirmed 5 ns by exhaustive simulation (4 initial states, 64 input sequences): 5 ns works, 4 ns fails. The key says **200**.

**Reading tip for every timing question.** (1) Mark each flip-flop's **clock-to-Q**, **setup** and **hold**. (2) List every **launch → capture** pair, including paths from inputs and the feedback path of a flip-flop to itself. (3) Setup per pair: `t_cq(launcher) + logic + t_su(capturer)`; take the **largest**. (4) `f = 1/T`, rounded as the question says; if it gives a range in the key, it accepts the truncated and the rounded value. (5) Only when hold is asked: `t_cq,min + logic,min` against `t_h`.

---
## 15. Practice (answers at the end of this section)

**P1 · A chain.** Seven inverters in series have `t_pLH = 1.5 ns` and `t_pHL = 2.5 ns`. Give the delay of the chain for a rising and for a falling input. Is `7 × 2 = 14 ns` right for either?

**P2 · The window.** `y = a·b + (c ⊕ d)` with AND 1.5 ns, XOR 3 ns and OR 1 ns. Give `t_cd` and `t_pd` of the block.

**P3 · Arrival times and slack.** `g1 = a·b` (AND, 2 ns), `g2 = c ⊕ d` (XOR, 3 ns), `g3 = g1 + g2` (OR, 1 ns), `g4 = (g3·b)'` (NAND, 1 ns). All inputs arrive at 0. Give the arrival time at every gate output, and the slack of the path from each input to `g4` when `g4` is required by 7 ns.

**P4 · Setup, hold and skew.** Flip-flop A feeds flip-flop B through logic. `t_cq` of A is between 0.8 and 1.2 ns, the logic delay between 0.4 and 2.2 ns, `t_su` of B is 0.6 ns and `t_h` of B is 0.3 ns. B's clock arrives 0.5 ns after A's. Give the smallest clock period and the maximum frequency, the hold slack, and the largest skew that still meets hold.

**P5 · A pipeline.** A computation takes 24 ns of logic. It is cut into **4 equal stages** with registers whose `t_cq + t_su = 2 ns`. Give the clock period, the clock frequency, the latency, the period and frequency of the unpipelined version (the same registers at its output) and the speed-up.

**P6 · A ring.** Seven inverting gates of 0.15 ns each are connected in a ring. Give the period and the frequency.

<details>
<summary><b>Answers</b></summary>

- **P1:** the input rises: four inverters have a falling output (`t_pHL`) and three a rising output (`t_pLH`): `4 × 2.5 + 3 × 1.5 =` **14.5 ns**. The input falls: `4 × 1.5 + 3 × 2.5 =` **13.5 ns**. `7 × 2 = 14` (using the average) is **wrong for both** (an odd number of stages gives two different delays).
- **P2:** the paths are `a` or `b` → AND → OR = `1.5 + 1 = 2.5 ns` and `c` or `d` → XOR → OR = `3 + 1 = 4 ns`: **`t_cd = 2.5 ns`, `t_pd = 4 ns`** (the uncertainty window is 1.5 ns wide; both ends are reached).
- **P3:** `g1 = 2`, `g2 = 3`, `g3 = max(2, 3) + 1 = 4`, `g4 = max(4, 0) + 1 = 5`. Longest path to `g4` from `a` and `b`: `2 + 1 + 1 = 4 ns`, from `c` and `d`: `3 + 1 + 1 = 5 ns`. Slack against 7 ns: **`a` 3 ns, `b` 3 ns, `c` 2 ns, `d` 2 ns** (the critical paths are `c` and `d`, with the smallest slack).
- **P4:** setup, **maximum** values: `T ≥ 1.2 + 2.2 + 0.6 − 0.5 =` **3.5 ns**, `f_max = 1000/3.5 =` **285.71 MHz**. Hold, **minimum** values: slack `= 0.8 + 0.4 − 0.3 − 0.5 =` **0.4 ns** (met); the largest skew is `0.8 + 0.4 − 0.3 =` **0.9 ns** (checked by simulation: it works at 0.9 ns of skew and fails at 1.0 ns; at `T = 3.4 ns` the pair fails).
- **P5:** each stage has 6 ns of logic: `T = 6 + 2 =` **8 ns**, **125 MHz**, latency `4 × 8 =` **32 ns**. Unpipelined: `24 + 2 = 26 ns`, **38.46 MHz**. Speed-up `26/8 =` **3.25** (below 4, the number of stages).
- **P6:** `T = 2 · n · t = 2 × 7 × 0.15 =` **2.1 ns**, `f = 1000/2.1 =` **476.19 MHz** (verified on the ring).

</details>

---

## 16. The mistakes that cost marks (checklist)

1. **Using one average delay for a chain with an odd number of inverting stages.** The delay depends on the direction of the input edge; even chains are symmetric, odd chains are not (§2).
2. **Reading "maximum propagation delay" as the longest path on the drawing.** If two multiplexers in series share a select, the longest drawn path may be a **false path** (2021 Q31: 8 ns drawn, 6 ns real).
3. **Starting the critical path at the first gate.** It starts at the **latest** input (§4).
4. **Adding a flip-flop's `t_su` to its own `t_cq`.** The **launching** flip-flop contributes `t_cq`, the **capturing** one `t_su` (2020 Q50: 12 ns instead of 13).
5. **Mixing the minimum and the maximum.** Setup uses `t_cq,max` and the **longest** path; hold uses `t_cq,min` and the **shortest** path.
6. **Believing that a slower clock cures a hold violation.** Hold does not contain `T`; setup does.
7. **Taking the data-sheet `f_clock` as the circuit's maximum frequency.** It is a pulse-width limit; a circuit with `Q` fed back to `D` needs `T ≥ t_pd + t_su` (§13).
8. **The sign of skew.** A **late capture clock** helps setup and hurts hold; an **early** one does the opposite. Take the sign from the words, not from a formula (§9.2).
9. **Forgetting that only the worst pair counts.** The period must satisfy **every** launch → capture pair; take the largest requirement (§8).
10. **Pipelining lowers the latency.** It does not: it raises the throughput; latency grows with the register overhead of every stage, and the speed-up stays **below `k`** (§11).
11. **Dividing the throughput of a shift register by the number of flip-flops.** One bit enters and leaves at every clock edge: throughput = clock frequency; latency = number of flip-flops × period (2023 Q24).
12. **The frequency of a loop oscillator.** One trip round the loop only inverts the signal: `period = 2 × loop delay`, not 1 × (2024 Q41: 50 MHz, not 100).
13. **The "critical path" of a latch.** A loop has no longest path; the number asked is the **settling time**, two gate delays for the NAND pair (2023 Q34: 2 ns).
14. **The aperture is a closed window.** Data that changes exactly `t_su` before or `t_h` after the edge is **legal**; the forbidden window is open (§7.1). Its width is `t_su + t_h`.
15. **Calling the 10 % – 90 % time a delay.** A delay is measured between the **50 %** points; the transition time is a different quantity (§1).
16. **A data-sheet `t_pd`.** It is the **larger** of `t_pLH` and `t_pHL`; when a question gives one number, use it for both directions.
17. **Forgetting the late input or the input's own timing.** An input that arrives `t_in` after the edge adds `t_in + logic + t_su` to the setup constraint; if no timing is given, assume it is not limiting.
18. **Rounding.** "Rounded off to the nearest integer": `76.92 → 77` (the key of 2020 Q50 accepts 76 to 77); don't give `76.923`.
19. **Metastability.** It cannot be removed for an asynchronous input, only made improbable by a synchronizer; it can be **avoided** in a synchronous circuit that meets setup and hold (§12).

---

## 17. One-page formula sheet (copy this)

```
GATE DELAY    Measured from the 50 % point of the input to the 50 % point of the output.  t_pLH: output rises, t_pHL: output falls.  Data-sheet t_pd = max(t_pLH, t_pHL).
              The 10 % - 90 % transition time is NOT a delay.  A question that gives one number for a gate: use it for both directions.
CHAIN         n inverters, input rising = ceil(n/2) t_pHL + floor(n/2) t_pLH; input falling = the mirror.  Even n: equal.  (t_pLH 2, t_pHL 3: 5 inverters 13 / 12 ns, 4 inverters 10 / 10.)
BLOCK         t_cd = shortest path (the output cannot change before), t_pd = longest path (the output is final after); uncertainty window t_pd - t_cd.   y = (a xor b) c, XOR 4, AND 2: 2 and 6.
ARRIVAL       arrival at a gate output = latest input arrival + gate delay.   slack = required - arrival (negative: setup violation).   The critical path starts at the LATE input.
STA           Static = input-independent.  Never optimistic with the delays given, can be pessimistic (false paths).  Keeps (earliest, latest) at every node.  A loop: no longest path.
FALSE PATH    A transition passes AND if the other input is 1, OR if it is 0, XOR always, MUX if the select picks it.  Contradictory requirements (T = 0 and T = 1): false.  2021 Q31: 8 ns drawn, 6 ns real.
LOOPS         Loop delay D with an odd number of inversions: period 2D, f = 1/(2D).  Ring of n gates: 2 n t.  NAND pair: settles after 2 gate delays (2023 Q34: 2 ns).  2024 Q41: 10 ns -> 50 MHz.
FLIP-FLOP     t_cq (clock to Q; max for setup, min for hold), t_su before the edge, t_h after.  Aperture = t_su + t_h, an OPEN window.  t_w = minimum clock pulse width.  Data-sheet f_clock = 1/(2 t_w).
SETUP         T >= t_cq,max(launch) + t_logic,max + t_su(capture) - delta.      f_max = 1/T_min.      Several paths: the largest.      A feedback path: the same flip-flop at both ends.
HOLD          t_cq,min(launch) + t_logic,min >= t_h(capture) + delta   i.e.   delta <= t_cq,min + t_logic,min - t_h.      No T: a slower clock does NOT cure hold.      Hold slack = left - right.
SKEW          delta = capture clock - launch clock.  delta > 0 (capture late): helps setup, hurts hold.  delta < 0: hurts setup, helps hold.  Zero skew: T >= t_su + t_h.
PIPELINE      k equal stages: T = t_cq + L/k + t_su, throughput 1/T, latency k T, speed-up < k and < (L + overhead)/overhead.   n flip-flops in series: throughput = f_clk, latency = n / f_clk.
METASTABLE    Data inside the aperture: Q may hang near mid-level for an unbounded time.  Avoided if setup and hold are met; an asynchronous input needs a synchronizer (cascade of D flip-flops).
HC74 (4.5 V)  t_su 20 ns, t_h 0, t_pd 35 ns max, f_clock 31 MHz (pulse width); a Q -> D loop: 1000 / (35 + 20) = 18.18 MHz.
PYQ           2020 Q50: 8 + 5 = 13 ns -> 76.92 -> 77 MHz (key 76 to 77).   2021 Q31: C, 6 ns.   2023 Q24: A, 1000 Mbit/s and 3 ns.   2023 Q34: 2 ns.   2024 Q41: B, 50 MHz.   2025 Q62: 5 ns -> 200 MHz.
```

---

## 18. Self-test before you move to D9

You are ready if you can, **without looking**:

- [ ] define the delay of a gate from the 50 % points, and tell `t_pLH` from `t_pHL`
- [ ] compute the delay of a chain of inverters for a rising and for a falling input, and say when the two are equal
- [ ] find the contamination and propagation delay of a block from its shortest and longest paths
- [ ] compute arrival times when one input is late, name the critical path and compute a slack
- [ ] recognise a false path (one select on two multiplexers) and find the true longest delay
- [ ] find the frequency of a loop oscillator and the settling time of the NAND latch
- [ ] define `t_cq`, `t_su`, `t_h` and the aperture, and say which changes of `D` are legal
- [ ] derive `T ≥ t_cq,max + t_logic,max + t_su − δ` from a timeline and say which flip-flop contributes which term
- [ ] derive the hold inequality and explain why a slower clock cannot cure a hold violation
- [ ] give the effect of the sign of the skew on setup and on hold
- [ ] compute the throughput, latency and speed-up of a pipeline and of a shift register
- [ ] explain when metastability can occur, when it is avoided and what a synchronizer does
- [ ] solve 2020 Q50, 2021 Q31, 2023 Q24, 2023 Q34, 2024 Q41 and 2025 Q62 from the paper
- [ ] score at least 17/20 on `DE08_Conceptual_Questions.md`

**D9 preview:** **counters and shift registers**: a **ripple (asynchronous) counter** clocks each flip-flop from the previous one, so the clock-to-Q delays **add up** along the chain (the timing of this day again: its maximum frequency and its glitches), a **synchronous counter** clocks every flip-flop together and the setup constraint of §8 limits the clock, modulo-N and up/down counters, ring and Johnson counters, shift registers (2023 Q24 was one) and the hold problem of §9.3, and the past-year questions on counters and shift registers.

---

## 19. Sources and further reading

**Pages read for this note.** Several pages lose their figures in text extraction, so I mark what I viewed as page images and what I read only as text. Every statement that matters was also checked in this repository.

- **Gate-O-Pedia notes** (`01_Notes/GateOPedia_EC_ShortNotes_PW_2022.pdf`; footer "GATE WALLAH ELECTRONICS & COMMUNICATION HANDBOOK"), pp. 5.51 – 5.53, **all three viewed as page images** (and as text). They contain the excitation table (top of p. 5.51, D7 §8) and §4.6 "Operating characteristics of flip-flops": the propagation delay (four kinds, with Figs. 4.16 – 4.19 and the 50 % points), set-up time (Fig. 4.20), hold time, clock-pulse width and maximum clock frequency. **Things found wrong or loose on those pages:** (1) on **p. 5.52** heading **B** reads "t_PHL" but its figure (Fig. 4.17) is labelled "t_FLH"; (2) heading **C** reads "t_PHL" although its text ("leading edge of the PRESET input to the LOW-to-HIGH transition of the output") and Fig. 4.18 say t_PLH; (3) the setup and hold times are **defined but never used**: the notes have **nothing** on the delay of a path, contamination delay, arrival times, false paths, the setup and hold **constraints**, clock skew, pipelining or the maximum frequency of a circuit.
- **Wikipedia, read as text extracts, in part:** *Static timing analysis* (the reasons for STA, the false-path problem, "input-independent", corners), *Clock skew* (the definition, the two inequalities, the statements about the sign of the skew, useful skew), *Propagation delay* (the 50 % definition, `t_PHL` and `t_PLH`, critical path), *Pipeline (computing)* (the sentence about latency and throughput), *Metastability (electronics)* (the definition, the NOR-latch example, synchronizers). I looked at the articles *Throughput* and *Latency (engineering)* but **did not use** them for any number. **Failed:** the extracts of *False path* and *Setup and hold time* were **empty**, so nothing in this note rests on them. **Found inconsistent:** the *Clock skew* article defines `T_skew = T_Ci − T_Cj` but calls the skew positive when the receiving clock is later, the opposite sign (§9.2).
- **Texas Instruments SN74HC74 / SN54HC74** (SCLS094F, June 2021): the **timing requirements** and **switching characteristics** tables and footnote A on `t_pd`, **read as extracted text** (§13). I did not study its other sections.
- **The past-year questions:** the question papers and the answer keys in `02_Previous_Year_Papers/` for 2020, 2021, 2023, 2024 and 2025. The 2020 and 2021 papers have **no text layer**: I read 2020 Q50 and 2021 Q31 and the 2021 answer key from **page images**; the other four from text and page crops. Keys: 2020 Q50 **76 to 77** (2 marks), 2021 Q31 **C** (2), 2023 Q24 **A** (1), 2023 Q34 **2** (1), 2024 Q41 **B** (2), 2025 Q62 **200** (2).

**Not on those pages, so derived here and verified in this repository** (`tools/verify_de08.py` with `tools/de08_lib.py`, `tools/de07_lib.py` and `tools/arith_lib.py`; figures by `tools/make_figures_de08.py`): the delay of chains of 1 to 8 inverters; `t_cd` and `t_pd` of `y = (a⊕b)·c` on 64 changes and of 150 random circuits; the arrival times of §4; the 2021 Q31 circuit on 1024 changes with its ten paths and two false paths; the NAND pair on 12 changes from every stable state; the multiplexer loop and the ring; the clock-to-Q, setup and hold times of the six-NAND flip-flop for both directions of the data and the skew limits of two of them in a row; the maximum clock frequency of 2020 Q50 and 2025 Q62 by exhaustive simulation; the (period, skew) grid of 333 points; 160 random synchronous circuits; the shift register of 2023 Q24; the pipelines of 1 to 12 stages; the numbers of the HC74 table; and the 20 conceptual questions and 6 practice problems.

**Limits.** All delays, setup and hold times and skew limits of the simulations belong to **the netlists and the delay model stated**: a **transport** model with direction-dependent gate delays, in which every pulse passes (real gates swallow very short pulses), no wire delay and no loading. The **six-NAND numbers** (`t_cq` 2 and 3 `d`, `t_su` and `t_h` of 1 and 1, or 2 and 0 `d`) are those of that **idealised netlist**, not of a real 74'74. The **unresolved window** of §7.2 oscillates for ever in the model; **metastability is not reproduced** by a logic simulation, so §12 rests on Wikipedia alone. At the boundary of the aperture I treat a change **exactly** at `t_su` before or `t_h` after the edge as **legal**; in the random circuits `t_h ≥ 1` tick so that this boundary does not arise. The terms **recovery** and **removal** (§7.1) are used from general knowledge and I did **not** check them in a source. The **HC74** sheet was read only for the rows of §13, and gives no minimum clock-to-Q. The 2019 – 2021 papers have no text layer, so I found their timing questions by **viewing page images**: one could have been missed. I did **not** read any textbook or course for this note. Counters and shift registers (D9) and finite state machines (D10) are left to those days.

**Recommended practice:** the sequential-timing chapter of a digital design textbook (M. Morris Mano's *Digital Design*, or J. F. Wakerly's *Digital Design: Principles and Practices*) and an NPTEL digital-circuits course for more setup, hold and skew problems; I did **not** read them for this note.
