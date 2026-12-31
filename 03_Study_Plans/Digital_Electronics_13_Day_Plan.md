# 13-Day Plan: Digital Electronics (GATE 2027 EC, Section 5: Digital Circuits)

This plan covers the whole of **Section 5** of the GATE 2027 EC syllabus (`00_Syllabus/GATE2027_EC_Syllabus.pdf`):

> **Number representations:** binary, integer and floating-point numbers. **Combinatorial circuits:** Boolean algebra, minimization of functions using Boolean identities and Karnaugh map, logic gates and their static CMOS implementations, arithmetic circuits, code converters, multiplexers, decoders. **Sequential circuits:** latches and flip-flops, counters, shift-registers, finite state machines, propagation delay, setup and hold time, critical path delay. **Data converters:** sample and hold circuits, ADCs and DACs. **Semiconductor memories:** ROM, SRAM, DRAM. **Computer organization:** machine instructions and addressing modes, ALU, data-path and control unit, instruction pipelining.

It is meant to be done **after** (or alongside the last days of) the 20-day plan for Networks, Signals and Control, in the same style: a read-and-solve day with a concept note, solved past-year questions and 20 conceptual questions. The topics are mostly independent of Networks, Signals and Control, so it can also be done first.

**Notes** = `01_Notes/GateOPedia_EC_ShortNotes_PW_2022.pdf`, chapter 5 "Digital Electronics" (page numbers as printed in the notes, 5.1 – 5.82) and, for D12 only, chapter 10 "Computer Organization" (10.1 – 10.20). The notes do **not** cover static CMOS gates, hazards, timing analysis (beyond the definitions of setup and hold time), IEEE-754 floating point, memories (ROM, SRAM, DRAM) or ADC details beyond a few lines, and they cover computer organization only in outline (registers, instruction formats, addressing modes, CPI and MIPS, the basic pipelining formulas; nothing on the data path, the control unit or pipeline hazards); those days say so and the concept notes carry the material.
**PYQs** = previous-year questions from `02_Previous_Year_Papers/` (2019–2026): about 48 digital questions in eight papers, solved in the notes with the official answers.

## Daily routine (about 5–6 hours)

| Block | Time | What to do |
|---|---|---|
| 1. Warm-up | 20 min | Re-read yesterday's formula sheet and redo yesterday's wrong questions |
| 2. Concepts | 2 h | Read the day's concept note. **Cover each worked example, solve it, then compare** |
| 3. Problems | 2–2.5 h | Solve the day's past-year questions from the papers first, then read the solutions; then the practice problems |
| 4. Test | 40 min | The day's 20 conceptual questions, timed |
| 5. Wrap-up | 20 min | Add new rules to your one-page sheet; log every mistake and why it happened |

With only 3–4 hours a day, skip the practice problems and keep blocks 3 and 4.

---

## The 13 days

| Day | Topics | Notes pages | Concept note and questions | Done |
|---|---|---|---|---|
| D1 | Number systems and codes: radix conversion, complements, sign-magnitude, 1's and 2's complement, overflow, BCD, excess-3, Gray code, parity, fixed point and IEEE-754 floating point | 5.68 – 5.75 (IEEE-754 is not in the notes) | [`DE01_Number_Systems_and_Codes.md`](../04_Concept_Notes/03_Digital_Electronics/DE01_Number_Systems_and_Codes.md) and [`DE01_Conceptual_Questions.md`](../04_Concept_Notes/03_Digital_Electronics/DE01_Conceptual_Questions.md) | ☐ |
| D2 | Boolean algebra and logic gates: laws, duality, De Morgan, consensus, universal gates, XOR/XNOR, SOP and POS, canonical forms, functional completeness | 5.1 – 5.16 | [`DE02_Boolean_Algebra_and_Logic_Gates.md`](../04_Concept_Notes/03_Digital_Electronics/DE02_Boolean_Algebra_and_Logic_Gates.md) and [`DE02_Conceptual_Questions.md`](../04_Concept_Notes/03_Digital_Electronics/DE02_Conceptual_Questions.md) | ☐ |
| D3 | Minimization: Karnaugh maps (2 to 5 variables), don't-cares, prime and essential prime implicants, POS minimization, Quine–McCluskey, static hazards | 5.16 – 5.22 (hazards and Quine–McCluskey are not in the notes) | [`DE03_Karnaugh_Maps_and_Minimization.md`](../04_Concept_Notes/03_Digital_Electronics/DE03_Karnaugh_Maps_and_Minimization.md) and [`DE03_Conceptual_Questions.md`](../04_Concept_Notes/03_Digital_Electronics/DE03_Conceptual_Questions.md) | ☐ |
| D4 | Static CMOS logic: the inverter and its noise margins, pull-up and pull-down networks, NAND, NOR and complex gates, transmission gates and tri-state buffers, delay and power | not in the notes | [`DE04_Static_CMOS_Logic.md`](../04_Concept_Notes/03_Digital_Electronics/DE04_Static_CMOS_Logic.md) and [`DE04_Conceptual_Questions.md`](../04_Concept_Notes/03_Digital_Electronics/DE04_Conceptual_Questions.md) | ☐ |
| D5 | Arithmetic circuits and code converters: half and full adder and subtractor, ripple-carry and carry-lookahead adders, adder-subtractor, overflow detection, comparators, BCD adder, multiplier, binary–Gray converters, parity generators | 5.23 – 5.30, 5.40 – 5.42 | [`DE05_Arithmetic_Circuits_and_Code_Converters.md`](../04_Concept_Notes/03_Digital_Electronics/DE05_Arithmetic_Circuits_and_Code_Converters.md) and [`DE05_Conceptual_Questions.md`](../04_Concept_Notes/03_Digital_Electronics/DE05_Conceptual_Questions.md) | ☐ |
| D6 | Multiplexers, demultiplexers, decoders, encoders, priority encoders; implementing functions with MUXes, decoders, ROMs and PLAs | 5.31 – 5.40 | [`DE06_Multiplexers_Decoders_and_Encoders.md`](../04_Concept_Notes/03_Digital_Electronics/DE06_Multiplexers_Decoders_and_Encoders.md) and [`DE06_Conceptual_Questions.md`](../04_Concept_Notes/03_Digital_Electronics/DE06_Conceptual_Questions.md) | ☐ |
| D7 | Latches and flip-flops: SR, D, JK, T; characteristic and excitation tables; conversions; race-around; master–slave; level versus edge triggering; asynchronous preset and clear | 5.43 – 5.51, 5.54 – 5.55 | [`DE07_Latches_and_Flip_Flops.md`](../04_Concept_Notes/03_Digital_Electronics/DE07_Latches_and_Flip_Flops.md) and [`DE07_Conceptual_Questions.md`](../04_Concept_Notes/03_Digital_Electronics/DE07_Conceptual_Questions.md) | ☐ |
| D8 | Timing: propagation and contamination delay, critical path of a combinational block, setup and hold time, clock-to-Q, maximum clock frequency, clock skew, throughput and latency | 5.51 – 5.53 (critical path and skew are not in the notes) | [`DE08_Timing_Analysis.md`](../04_Concept_Notes/03_Digital_Electronics/DE08_Timing_Analysis.md) and [`DE08_Conceptual_Questions.md`](../04_Concept_Notes/03_Digital_Electronics/DE08_Conceptual_Questions.md) | ☐ |
| D9 | Counters and shift registers: ripple and synchronous counters, modulo-N, up/down, ring and Johnson counters, SISO/SIPO/PISO/PIPO and universal shift registers, LFSRs | 5.55 – 5.66 | [`DE09_Counters_and_Shift_Registers.md`](../04_Concept_Notes/03_Digital_Electronics/DE09_Counters_and_Shift_Registers.md) and [`DE09_Conceptual_Questions.md`](../04_Concept_Notes/03_Digital_Electronics/DE09_Conceptual_Questions.md) | ☐ |
| D10 | Finite state machines: Moore and Mealy, state diagrams and tables, analysis, synthesis, sequence detectors, state minimization and assignment | 5.66 – 5.67 (FSM models and state diagrams; synthesis, sequence detectors, minimization and assignment are not in the notes) | [`DE10_Finite_State_Machines.md`](../04_Concept_Notes/03_Digital_Electronics/DE10_Finite_State_Machines.md) and [`DE10_Conceptual_Questions.md`](../04_Concept_Notes/03_Digital_Electronics/DE10_Conceptual_Questions.md) | ☐ |
| D11 | Data converters: sample and hold, weighted-resistor and R-2R DACs, flash, counter, successive-approximation and dual-slope ADCs, resolution, quantization error, SNR, conversion time | 5.76 – 5.82 (the DACs and the four ADCs; the sample-and-hold circuit, quantization noise, SNR, ENOB and DAC errors are not in the notes) | [`DE11_Data_Converters.md`](../04_Concept_Notes/03_Digital_Electronics/DE11_Data_Converters.md) and [`DE11_Conceptual_Questions.md`](../04_Concept_Notes/03_Digital_Electronics/DE11_Conceptual_Questions.md) | ☐ |
| D12 | Semiconductor memories (ROM family, SRAM, DRAM, organization, address decoding, expansion) and computer organization (instruction formats, addressing modes, ALU, data-path and control unit, instruction pipelining) | 10.1 – 10.20 (computer organization in outline: registers, instruction formats, addressing modes, CPI and MIPS, basic pipelining; the memories ROM, SRAM and DRAM, the ALU flags, the data path, the control unit and hazards are not in the notes) | [`DE12_Memories_and_Computer_Organization.md`](../04_Concept_Notes/03_Digital_Electronics/DE12_Memories_and_Computer_Organization.md) and [`DE12_Conceptual_Questions.md`](../04_Concept_Notes/03_Digital_Electronics/DE12_Conceptual_Questions.md) | ☐ |
| D13 | **Revision + test:** the map of all digital PYQs 2019–2026, the master formula sheet, a method chooser, 20 mixed conceptual questions and a timed 25-question mock test | — | [`DE13_Digital_Revision.md`](../04_Concept_Notes/03_Digital_Electronics/DE13_Digital_Revision.md), [`DE13_Conceptual_Questions.md`](../04_Concept_Notes/03_Digital_Electronics/DE13_Conceptual_Questions.md) and [`DE13_Mock_Test.md`](../04_Concept_Notes/03_Digital_Electronics/DE13_Mock_Test.md) | ☐ |

**High-frequency PYQ areas:** timing (critical path, maximum clock frequency), counters and shift-register circuits read from a diagram, MUX and priority-encoder function questions, K-map prime implicants, data-converter numbers (resolution, SNR, step size), and memory address arithmetic.

## Rules that keep the plan on track

- **Behind schedule?** Don't skip days to catch up. Cut the practice problems and keep the PYQs and the 20 questions.
- **Days marked "not in the notes"** (D4, D8 in part, D12) need the concept note as the main source; one lecture or textbook chapter on the topic is a useful extra.
- **Read the circuit before the options.** Most digital PYQs are circuit-reading questions: write the truth table, the state table or the timing chart first, then look at the options.
- **Keep one formula sheet** for Digital: the master sheet of D13 is the one to copy.
