# Digital Day 8 — 20 Conceptual Questions (Timing Analysis)

**Companion to:** `DE08_Timing_Analysis.md` (read §1–§13 first)
**Time:** 40 minutes, pencil and paper. No calculator is needed: every number works out by hand. **Draw the circuit or a timeline for every question that describes one.**
**Format:** GATE style. Each question tests **one idea**, and the wrong options are the mistakes students actually make.

| Type | How it works | Self-score |
|---|---|---|
| **MCQ** | exactly one correct option | 1 mark if right |
| **MSQ** | one or more correct options; **no partial credit** | 1 mark only if your set is exactly right |
| **NAT** | type a number, no options | 1 mark if right |

Unless a question says otherwise, a gate delay applies to **both** directions of the output, every input arrives at time 0, a flip-flop is **rising-edge triggered**, `t_cq`, `t_su` and `t_h` are as defined in §7 of the note, the skew `δ` is **the capture clock minus the launch clock** (so `δ > 0` means the capture clock is later), the delays given are the worst case and, where a range is given, the largest and the smallest value are both used, and a frequency in MHz is `1000 / (period in ns)`.

Every answer is re-checked by `tools/verify_de08.py`: the inverter chains, the windows and the arrival times by simulating the netlists (an event-driven simulator with direction-dependent gate delays), false paths by simulating every input change and by following every path, the NAND latch and the multiplexer loop by simulation, the flip-flop pairs by simulation on grids of periods and skews, the pipelines by simulation, and the past-year variant by simulating its circuit. The key below is parsed from this file and compared with those recomputed answers. Each answer was also derived by hand.

## What is in the set

| # | Type | Concept | Level | Review in the D8 note |
|---|---|---|---|---|
| 1 | MSQ | Inverter chains, the window `[t_cd, t_pd]` and false paths | Easy | §2, §3, §5 |
| 2 | NAT | The delay of a chain of nine inverters | Easy | §2 |
| 3 | MCQ | The window of `y = (a⊕b)·c` with XOR 5 ns and AND 3 ns | Medium | §3 |
| 4 | NAT | The true maximum delay of a multiplexer circuit with a false path | Hard | §5 |
| 5 | NAT | An arrival time when one input is late | Medium | §4 |
| 6 | NAT | A multiplexer loop with a non-zero inverter delay | Medium | §6.2, §6.3 |
| 7 | MCQ | Which change makes the NAND latch oscillate | Medium | §6.1 |
| 8 | NAT | The settling time of the NAND latch with 2.5 ns gates | Easy | §6.1 |
| 9 | MSQ | The aperture of a flip-flop with `t_su = 2 ns`, `t_h = 0.5 ns` | Medium | §7.1 |
| 10 | MSQ | Statements about static timing analysis | Medium | §4.2, §5, §6.3 |
| 11 | NAT | The maximum clock frequency of two different flip-flops | Medium | §8 |
| 12 | NAT | The largest skew that the hold constraint allows | Medium | §9.1 |
| 13 | MCQ | A capture clock that arrives early | Medium | §9.2 |
| 14 | MSQ | Which fix cures which violation | Medium | §8, §9, §10 |
| 15 | NAT | The smallest period with a late capture clock | Medium | §8 |
| 16 | MCQ | A violation that survives every clock frequency | Easy | §9.1, §10 |
| 17 | NAT | The speed-up of a three-stage pipeline | Medium | §11 |
| 18 | MSQ | Statements about pipelining, throughput and latency | Medium | §11 |
| 19 | NAT | A variant of 2021 Q31 with AND gates of 3 ns | Hard | §5 |
| 20 | MCQ | The latency of an unbalanced pipeline | Medium | §11 |

---

## Part A: Delays, windows, arrival times and false paths

### Q1 · MSQ
Inverters with `t_pLH = 1 ns` and `t_pHL = 4 ns` are connected in series. Which statements are correct?

- (A) A chain of **five** such inverters has the same delay for a rising input and for a falling input
- (B) A chain of **four** such inverters has a delay of 10 ns for a rising input **and** for a falling input
- (C) After the inputs of a combinational block change, every change of its output happens no earlier than its contamination delay and no later than its propagation delay
- (D) The longest path drawn in a circuit is always the maximum delay that the circuit can show

### Q2 · NAT
A chain of **nine** inverters has `t_pLH = 0.8 ns` and `t_pHL = 1.2 ns`. The propagation delay of the chain, taken as the **larger** of its delays for a rising input and for a falling input, in ns, is ______.

### Q3 · MCQ
The circuit `y = (a ⊕ b)·c` is built from an XOR gate of delay **5 ns** and an AND gate of delay **3 ns**. The inputs `a`, `b` and `c` can all change at the same instant, at time 0. Which statement is correct?

- (A) `y` is settled for good after 5 ns, whatever changes
- (B) `y` never changes in the first 5 ns
- (C) `y` never changes in the first 3 ns, and may still be changing until 8 ns
- (D) `y` changes exactly 8 ns after every change of the inputs

### Q4 · NAT
`M` is a 2:1 multiplexer with select input `S`: it passes `A ⊕ B` when `S = 0` and `A·B` when `S = 1`. The output is `y = S·M` (an AND gate). Delays: XOR 6 ns, the AND gate that forms `A·B` 2 ns, multiplexer 3 ns, the output AND gate 2 ns. The inputs `A`, `B` and `S` are applied at the same time and held constant. The maximum propagation delay of the circuit, in ns, is ______.

### Q5 · NAT
A circuit has five gates: `g1 = (a·b)'` (NAND, 1 ns), `g2 = (g1 + c)'` (NOR, 2 ns), `g3 = g2 ⊕ d` (XOR, 3 ns), `g4 = g1·g3` (AND, 2 ns) and `o = g4 + g2` (OR, 1 ns). The inputs `a`, `b` and `c` arrive at 0 ns and `d` arrives at **7 ns**. The arrival time of the output `o`, in ns, is ______.

---

## Part B: Loops, the aperture and static timing analysis

### Q6 · NAT
A 2:1 multiplexer with a propagation delay of **4 ns** has its output `Y` connected to input 0 and, through an inverter with a propagation delay of **1 ns**, to input 1. The select input is held at `S = 1`. The output `Y` is a square wave. Its frequency, in MHz, is ______.

### Q7 · MCQ
Two cross-coupled NAND gates of **equal** delay form the latch `Q = (A·Q')'`, `Q' = (B·Q)'` of 2023 Q34. Which change of the inputs `(A, B)`, made at a single instant, makes the outputs oscillate?

- (A) from `1 1` to `0 0`
- (B) from `0 0` to `1 1`
- (C) from `0 1` to `1 1`
- (D) none of these

### Q8 · NAT
Each NAND gate of the cross-coupled pair of 2023 Q34 has a delay of **2.5 ns**. After a single change of `A` or `B` that does settle, the outputs need at most ______ ns to settle.

### Q9 · MSQ
A rising-edge flip-flop has `t_su = 2 ns` and `t_h = 0.5 ns`. Its input `D` rises (0 → 1) at an offset from the active clock edge. Which statements are correct?

- (A) `D` rises exactly 2 ns before the edge: there is no violation and `Q` takes the new value 1 at that edge
- (B) `D` rises 1 ns before the edge: there is no violation, because `D` changes before the edge
- (C) `D` rises exactly 0.5 ns after the edge: there is no violation and `Q` keeps its old value 0 at that edge
- (D) `D` rises 0.2 ns after the edge: there is no violation, because the edge has already passed

### Q10 · MSQ
Which statements about **static timing analysis** (STA) of a combinational block are correct?

- (A) STA needs a set of input vectors that exercise the critical path
- (B) With the delays it is given, STA never reports a delay smaller than the real worst-case delay of the circuit
- (C) STA can report a longest path that no change of the inputs can use
- (D) A combinational loop makes the longest path impossible to define

---

## Part C: Setup, hold and skew

### Q11 · NAT
Flip-flops `A` and `B` share one clock (no skew). `A` has `t_cq = 2 ns` and `t_su = 1 ns`; `B` has `t_cq = 3 ns` and `t_su = 2 ns`. The output of `A` drives the input of `B` through logic of delay 4 ns, and the output of `B` drives the input of `A` through logic of delay 2 ns. The hold times are zero. The maximum clock frequency, in MHz, is ______.

### Q12 · NAT
Flip-flop `A` feeds flip-flop `B` through logic. `t_cq` of `A` is between 1.2 ns and 1.5 ns, the logic delay is between 0.4 ns and 0.9 ns, and `B` has `t_su = 0.5 ns` and `t_h = 0.6 ns`. The clock of `B` arrives later than the clock of `A` by the skew `δ`. The largest `δ`, in ns, for which the hold constraint is still met is ______.

### Q13 · MCQ
The clock of the capturing flip-flop arrives **0.4 ns earlier** than the clock of the launching flip-flop (compared with zero skew). Which statement is correct?

- (A) Both the setup margin and the hold margin improve
- (B) The setup margin improves and the hold margin shrinks
- (C) Both margins shrink
- (D) The setup margin shrinks and the hold margin improves

### Q14 · MSQ
Which statements about curing timing violations in a pair of flip-flops are correct?

- (A) A hold violation can be cured by lowering the clock frequency
- (B) A setup violation can be cured by lowering the clock frequency
- (C) A hold violation can be cured by adding delay in the data path
- (D) Adding delay in the data path can never create a setup violation

### Q15 · NAT
Flip-flop `A` launches data to flip-flop `B` through logic. `t_cq = 1.2 ns`, the logic delay is 3.1 ns and `t_su = 0.7 ns`. The clock of `B` arrives 0.6 ns **after** the clock of `A`. The smallest clock period, in ns, is ______.

### Q16 · MCQ
Two flip-flops in a row, with no logic between them, share one clock and capture wrong data. The fault is present at **every** clock period tried, from 100 ns down to 2 ns, and does not go away when the clock is slowed down. It is most likely

- (A) a hold violation: the second clock arrives too late after the first
- (B) a setup violation: the clock-to-Q delay of the first flip-flop is too long
- (C) a setup violation: the clock period is shorter than `t_su + t_h`
- (D) a clock pulse that is narrower than the minimum pulse width

---

## Part D: Pipelining and a past-year variant

### Q17 · NAT
A combinational circuit has 18 ns of logic and is registered at its output; the register overhead `t_cq + t_su` is 2 ns. The logic is then cut into **3 equal stages** by registers with the same overhead. The ratio of the clock period of the unpipelined version to that of the pipelined version is ______.

### Q18 · MSQ
Which statements about pipelining are correct?

- (A) The speed-up of the clock frequency of a `k`-stage pipeline over the unpipelined circuit is less than `k`
- (B) The latency of the pipelined circuit is larger than that of the unpipelined circuit (same registers)
- (C) Pipelining reduces the latency of a single result
- (D) `n` D flip-flops in series on a clock of frequency `f` give a throughput of `f` and a latency of `n/f`

### Q19 · NAT
The circuit of **2021 Q31** (§5.1 of the note: `g1 = P·Q`, `x = Q ⊕ R`, `g2 = R·S`, `m1 = MUX(T; 0: x, 1: g2)`, `a3 = g1·m1`, `Y = MUX(T; 0: g1, 1: a3)`) is rebuilt with **all AND gates of 3 ns**, the XOR gate 4 ns and the multiplexers 1 ns. All inputs are applied at once and held constant. The maximum propagation delay of the circuit, in ns, is ______.

### Q20 · MCQ
Registers `R0`, `R1`, `R2` and `R3` (`R0` at the input, `R3` at the output) are separated by three stages of logic with delays of **3 ns, 5 ns and 4 ns**. Each register has `t_cq + t_su = 1 ns`, and all share one clock whose period is the smallest that works. A data item is captured by `R0` at a clock edge. The time until its result is captured by `R3` (the latency) is

- (A) 12 ns
- (B) 18 ns
- (C) 15 ns
- (D) 6 ns

---

## Score yourself

<details>
<summary><b>Answer key (open after you finish all 20)</b></summary>

| Q | Answer | Q | Answer |
|---|---|---|---|
| 1 | B, C | 11 | 125 (range 125 to 125) |
| 2 | 9.2 (range 9.19 to 9.21) | 12 | 1 (range 0.99 to 1.01) |
| 3 | C | 13 | D |
| 4 | 7 (range 7 to 7) | 14 | B, C |
| 5 | 13 (range 13 to 13) | 15 | 4.4 (range 4.39 to 4.41) |
| 6 | 100 (range 100 to 100) | 16 | A |
| 7 | B | 17 | 2.5 (range 2.49 to 2.51) |
| 8 | 5 (range 5 to 5) | 18 | A, B, D |
| 9 | A, C | 19 | 8 (range 8 to 8) |
| 10 | B, C, D | 20 | B |

**How to read your score**

| Score | What to do |
|---|---|
| 17–20 | You are ready for D9 (counters and shift registers). |
| 13–16 | Re-read the "Review" section for each question you missed, then redo only those questions tomorrow. |
| 12 or less | Re-read §1–§13 of the D8 note, redo the practice problems P1–P6 and the six past-year questions with the solution covered, then retake this set after 24 hours. |

Keep a note of **why** each miss happened: a delay-arithmetic slip (the direction of the edge, a late input, the minimum against the maximum), a path slip (a false path, the wrong flip-flop's `t_cq` or `t_su`, a path you did not list), a constraint slip (setup against hold, the sign of the skew, what a slower clock does and does not cure) or a pipeline slip (throughput against latency, the speed-up). Those are four different fixes.

</details>

## Solutions

<details>
<summary><b>Q1 · Inverter chains, the window and false paths</b></summary>

**Answer: B, C.**

(A) is false: the output of the first inverter falls when the input rises, so for a rising input three outputs fall (`t_pHL = 4`) and two rise (`t_pLH = 1`): `3 × 4 + 2 × 1 = 14 ns`; for a falling input `3 × 1 + 2 × 4 = 11 ns`. An odd chain has two different delays. (B) is true: four inverters have two falling and two rising outputs for either input edge, `2 × 4 + 2 × 1 = 10 ns` both ways (I simulated both chains: (14, 11) and (10, 10)). (C) is true: the shortest path sets the contamination delay and the longest the propagation delay; for `y = (a⊕b)·c` with XOR 4 ns and AND 2 ns I applied all 64 changes of the inputs and every output change lay between 2 and 6 ns, reaching both ends. (D) is false: a path drawn in the circuit may be a **false path** that no input can use; in 2021 Q31 the longest drawn path is 8 ns but the largest delay over all 1024 input changes is 6 ns.

*Review:* §2, §3, §5.
</details>

<details>
<summary><b>Q2 · The delay of a chain of nine inverters</b></summary>

**Answer: 9.2.**

For a **rising** input the first inverter's output falls, and the outputs alternate: inverters 1, 3, 5, 7 and 9 have falling outputs (five times `t_pHL = 1.2 ns`) and inverters 2, 4, 6 and 8 have rising outputs (four times `t_pLH = 0.8 ns`): `5 × 1.2 + 4 × 0.8 = 6.0 + 3.2 = 9.2 ns`. For a **falling** input it is `5 × 0.8 + 4 × 1.2 = 4.0 + 4.8 = 8.8 ns`. The larger is **9.2 ns**. The wrong answers are `9 × 1.2 = 10.8` (every stage taken at its slower delay) and `9 × (0.8 + 1.2)/2 = 9.0` (the average, which is right only for an even number of stages). I simulated the chain: (9.2, 8.8).

*Review:* §2.
</details>

<details>
<summary><b>Q3 · The window of y = (a⊕b)·c with XOR 5 ns and AND 3 ns</b></summary>

**Answer: C.**

The shortest path is `c → AND = 3 ns` (the contamination delay) and the longest is `a` or `b → XOR → AND = 5 + 3 = 8 ns` (the propagation delay), so `y` cannot change before 3 ns and is final after 8 ns: (C). (A) uses the XOR delay alone as if it were the whole circuit; (B) takes the XOR delay as the contamination delay, although `c` reaches the AND gate in 3 ns; (D) is false because most changes do not use the longest path: of the 64 changes of `(a, b, c)` I simulated, `y` does not change at all in 36, makes its last change at 3 ns in 12 and at 8 ns in only 16.

*Review:* §3.
</details>

<details>
<summary><b>Q4 · The true maximum delay of a multiplexer circuit with a false path</b></summary>

**Answer: 7.**

The longest path on the drawing is `A` or `B → XOR → MUX → AND = 6 + 3 + 2 = 11 ns`. But for a transition to pass the **output AND gate** the other input, `S`, must be **1**, and with `S = 1` the multiplexer selects its input 1 (`A·B`), **not** the XOR output (selected by `S = 0`): the two requirements contradict each other, so the XOR path is a **false path**. The longest usable path is `A` or `B → AND → MUX → AND = 2 + 3 + 2 =` **7 ns** (the select path `S → MUX → AND` is only 5 ns). In fact `y = S·MUX(S, A⊕B, A·B) = S·A·B` (checked on all inputs), and simulating all 64 changes of `(A, B, S)` the last change of `y` never comes later than 7 ns. Wrong answers: 11 (the drawn path) and 5 (the select path).

*Review:* §5.
</details>

<details>
<summary><b>Q5 · An arrival time when one input is late</b></summary>

**Answer: 13.**

`g1 = 0 + 1 = 1`; `g2 = max(1, 0) + 2 = 3`; `g3 = max(3, 7) + 3 = 10` (the late input `d` decides); `g4 = max(1, 10) + 2 = 12`; `o = max(12, 3) + 1 =` **13 ns**. The critical path is `d → XOR → AND → OR = 7 + 3 + 2 + 1`: it starts at the **late input**. The two wrong answers are 9, the arrival time when every input arrives at 0 (path `a → NAND → NOR → XOR → AND → OR = 1 + 2 + 3 + 2 + 1`, which ignores that `d` is late), and 16, `7 + 9`, which adds the arrival time of `d` to the delay of a path that `d` does not travel (`d` enters in the middle of the circuit). I checked the five arrival times by simulation: (1, 3, 10, 12, 13).

*Review:* §4.
</details>

<details>
<summary><b>Q6 · A multiplexer loop with a non-zero inverter delay</b></summary>

**Answer: 100.**

With `S = 1` the multiplexer passes input 1, so `Y` follows `Y'`: the loop through the multiplexer (4 ns) **and** the inverter (1 ns) takes `D = 5 ns`, and one trip round the loop inverts the signal, so `Y` **changes every 5 ns**. A full period is two changes: `T = 2 × 5 = 10 ns`, `f = 1000/10 =` **100 MHz** (simulated: loop delay 5 ns, period 10 ns). The usual mistakes are `1/5 ns = 200 MHz` (one trip instead of two) and `1/(2 × 4 ns) = 125 MHz` (forgetting the inverter, as in 2024 Q41, where it had a zero delay). With `S = 0` the loop would just hold.

*Review:* §6.2, §6.3.
</details>

<details>
<summary><b>Q7 · Which change makes the NAND latch oscillate</b></summary>

**Answer: B.**

With `A = B = 0` both NAND gates output 1 (the invalid `Q = Q' = 1`). When **both inputs rise at the same instant** both gates see `(1, 1)` and both outputs try to fall; each falling output then lets the other gate rise again, and with equal delays the pair **oscillates**, the release race of D7 §2.3 and §3.1 (B). (A) `1 1 → 0 0` forces both outputs to 1 and holds them there: it is the invalid state, but a **steady** one. (C) `0 1 → 1 1`: `B` is already 1, only `A` rises, the latch is at `Q = 1`, `Q' = 0` and holds. I ran **all 12 changes** of `(A, B)` from every stable state with equal delays: only `0 0 → 1 1` never settles.

*Review:* §6.1.
</details>

<details>
<summary><b>Q8 · The settling time of the NAND latch with 2.5 ns gates</b></summary>

**Answer: 5.**

After a change of `A` or `B` one gate output moves, the other gate then reacts, and the pair is stable: **two gate delays**, `2 × 2.5 =` **5 ns**. I simulated all 12 changes of `(A, B)` from every stable state with delays of 2.5 ns: the largest settling time is 5.0 ns, and the only change that never settles is `0 0 → 1 1` (both inputs rising together), which the question excludes. The answers 2.5 (one gate) and 7.5 (three gates) forget that the second gate must react to the first.

*Review:* §6.1.
</details>

<details>
<summary><b>Q9 · The aperture of a flip-flop with t_su = 2 ns, t_h = 0.5 ns</b></summary>

**Answer: A, C.**

The forbidden window is the **open** interval from 2 ns before to 0.5 ns after the edge, `t_su + t_h = 2.5 ns` wide; a change exactly at either end is legal. (A) is true: `D` has been stable for exactly `t_su` before the edge, and the new value 1 is captured. (B) is false: a change 1 ns before the edge is **inside** the window (setup needs 2 ns): "before the edge" is not enough. (C) is true: the change is exactly `t_h` after the edge, which is legal, and since it comes after the edge the **old** value 0 is the one captured. (D) is false: 0.2 ns after the edge is still **inside** the window (hold needs 0.5 ns): "the edge has already passed" is the usual wrong reasoning. I simulated offsets in steps of 0.1 ns: the offsets that report a violation are exactly −1.9 to +0.4 ns.

*Review:* §7.1.
</details>

<details>
<summary><b>Q10 · Statements about static timing analysis</b></summary>

**Answer: B, C, D.**

(A) is false: *static* means **input-independent**; STA adds delays along every path and needs no input vectors (that is what replaced guessing the critical path and writing test vectors for it). (B) is true: STA considers every path, so with the delays it is given it is never smaller than the real worst case; in 150 random circuits every simulated output change lay within the longest-path sum. (C) is true: it also counts **false paths**: for 2021 Q31 it reports 8 ns while the largest real delay over all 1024 input changes is 6 ns. (D) is true: with a loop a path can go round once more, so there is no longest path; my arrival-time routine stops with an error on an AND gate fed by an inverter of its own output.

*Review:* §4.2, §5, §6.3.
</details>

<details>
<summary><b>Q11 · The maximum clock frequency of two different flip-flops</b></summary>

**Answer: 125.**

Each path is launched by one flip-flop and captured by the other. **`A` → `B`:** `T ≥ t_cq(A) + 4 + t_su(B) = 2 + 4 + 2 = 8 ns`. **`B` → `A`:** `T ≥ t_cq(B) + 2 + t_su(A) = 3 + 2 + 1 = 6 ns`. The clock must satisfy both, so `T = 8 ns` and `f_max = 1000/8 =` **125 MHz** (simulation of all four initial states: 8 ns works, 7 ns fails). The wrong answer 111.11 MHz (9 ns) takes the worst `t_cq` (3), the worst logic (4) and the worst `t_su` (2) from **different** paths, or uses `B`'s `t_cq` and `t_su` together for the path that ends at `B`.

*Review:* §8.
</details>

<details>
<summary><b>Q12 · The largest skew that the hold constraint allows</b></summary>

**Answer: 1.**

Hold uses the **minimum** delays: `δ ≤ t_cq,min + t_logic,min − t_h = 1.2 + 0.4 − 0.6 =` **1.0 ns**. The setup time (0.5 ns) and the maximum delays do not enter, and neither does the clock period: I simulated the pair at periods of 3, 6, 15 and 40 ns and the largest working skew was 1.0 ns every time. The wrong answers are 1.6 ns (forgetting the hold time of `B`: `1.2 + 0.4`) and 0.6 ns (forgetting the logic: `1.2 − 0.6`).

*Review:* §9.1.
</details>

<details>
<summary><b>Q13 · A capture clock that arrives early</b></summary>

**Answer: D.**

An early capture clock means `δ = −0.4 ns`. Setup: `T ≥ t_cq,max + t_logic,max + t_su − δ`: the minus sign makes the right-hand side **larger** by 0.4 ns, so the setup margin **shrinks**. Hold: `δ ≤ t_cq,min + t_logic,min − t_h`: with `δ` smaller there is **more room**, so the hold margin **improves**: (D). I simulated a pair (`t_cq` 1.2 to 1.5 ns, logic 0.4 to 2.2 ns, `t_su 0.6 ns`, `t_h 0.3 ns`): the smallest period rose from 4.3 ns at zero skew to 4.7 ns at `δ = −0.4 ns`, and the room before a hold violation grew from 1.3 ns to 1.7 ns. (B) is what a **late** capture clock does; (A) and (C) cannot come from skew alone, because skew moves the two margins in **opposite** directions.

*Review:* §9.2.
</details>

<details>
<summary><b>Q14 · Which fix cures which violation</b></summary>

**Answer: B, C.**

(A) is false: the hold inequality does not contain the period. A pair with a skew of 1.1 ns against a hold limit of 1.0 ns fails at **every** period I tried, from 2 ns to 100 ns. (B) is true: a pair whose smallest period is `1.5 + 2.0 + 0.5 = 4.0 ns` fails at 2.0, 3.0 and 3.9 ns and works at 4.0 ns and at every larger period (checked up to 15 ns). (C) is true: adding 0.3 ns to the data path raises the hold limit from 1.0 to 1.3 ns, so a skew of 1.1 ns is then legal. (D) is false: the same 0.3 ns also lengthens the setup path: the smallest period of that pair rose from 2.9 ns to 3.2 ns, so 2.9 ns, which worked before, now violates setup. Delay in the data path trades setup margin for hold margin.

*Review:* §8, §9, §10.
</details>

<details>
<summary><b>Q15 · The smallest period with a late capture clock</b></summary>

**Answer: 4.4.**

`T ≥ t_cq + t_logic + t_su − δ = 1.2 + 3.1 + 0.7 − 0.6 =` **4.4 ns** (simulated in steps of 0.1 ns: 4.4 works, 4.3 fails). The late capture clock gives the data 0.6 ns **more** time. The wrong answers are 5.0 ns (forgetting the skew) and 3.8 ns (subtracting it twice, `5.0 − 1.2`).

*Review:* §8.
</details>

<details>
<summary><b>Q16 · A violation that survives every clock frequency</b></summary>

**Answer: A.**

Setup problems and pulse-width problems depend on the period and **disappear when the clock is slow enough**: (B), (C) and (D) all go away at 100 ns (a setup-limited pair with a smallest period of 4.0 ns works from 4.0 ns upward and fails below it). A **hold** violation does not contain the period at all: the new data reaches the second flip-flop too soon after the **same** edge, however slow the clock (A). In the simulation a skew of 1.1 ns against a hold limit of 1.0 ns fails at every period from 2 ns to 100 ns.

*Review:* §9.1, §10.
</details>

<details>
<summary><b>Q17 · The speed-up of a three-stage pipeline</b></summary>

**Answer: 2.5.**

Unpipelined: `T = 18 + 2 = 20 ns`. Pipelined: each stage has `18/3 = 6 ns` of logic, so `T = 6 + 2 = 8 ns`. The ratio is `20/8 =` **2.5** (simulated: periods 8.0 and 20.0). It is below 3, the number of stages, because the overhead of 2 ns is paid in every stage; the limit for any number of stages would be `(18 + 2)/2 = 10`.

*Review:* §11.
</details>

<details>
<summary><b>Q18 · Statements about pipelining, throughput and latency</b></summary>

**Answer: A, B, D.**

(A) is true: the speed-up is `(L + o)/(L/k + o)`, where `o = t_cq + t_su`, which is below `k` as long as `o > 0` (the table of §11: `k = 12` gives only 5.4). (B) is true: the latency of the pipeline is `k·T = L + k·o`, which grows with `k` (13.5 ns for `k = 1` against 30 ns for `k = 12` in the table). (C) is false: pipelining raises the **throughput**, not the speed of a single result. (D) is true: every flip-flop takes a new value at every edge, so a bit enters and leaves at every period (`f`), and it spends one period in each flip-flop (`n/f`): three flip-flops at 1 GHz give 1000 Mbit/s and 3 ns (2023 Q24).

*Review:* §11.
</details>

<details>
<summary><b>Q19 · A variant of 2021 Q31 with AND gates of 3 ns</b></summary>

**Answer: 8.**

The arrival times on the drawing are `g1 = 3`, `x = 4`, `m1 = 5`, `a3 = max(3, 5) + 3 = 8`, `Y = 8 + 1 = 9`: the drawn longest path `Q` or `R → XOR → MUX1 → AND → MUX2` is **9 ns**, but it is a **false path** (it needs `T = 0` at the first multiplexer and `T = 1` at the second). The longest path that can be used is `R` or `S → AND → MUX1 → AND → MUX2 = 3 + 1 + 3 + 1 =` **8 ns**; the others are `P → AND → AND → MUX2 = 7 ns` and `T → MUX1 → AND → MUX2 = 5 ns`. I confirmed 8 ns by simulating all 1024 input changes. Answer 9 would be the topological longest path.

*Review:* §5.
</details>

<details>
<summary><b>Q20 · The latency of an unbalanced pipeline</b></summary>

**Answer: B.**

The period is set by the **slowest** stage: `T = 5 + 1 = 6 ns`. Every stage then takes one **whole period**, so the result of an item captured by `R0` at edge `m` is captured by `R3` at edge `m + 3`: the latency is `3 × 6 =` **18 ns** (simulated). (A) `3 + 5 + 4 = 12 ns` adds the logic delays as if the stages did not wait for the clock; (C) `12 + 3 = 15 ns` adds the register overheads to that; (D) is one period, the **throughput** period, not the latency.

*Review:* §11.
</details>
