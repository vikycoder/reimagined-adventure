# Digital Day 13 — Digital Electronics Revision: The Map of All 54 Past-Year Questions, a Cold Re-solve List, the Master Formula Sheet, a Method Chooser, Exam-Hall Rules and a Timed Mock Test

**Covers:** everything from Days 1–12, tied together: what eight years of papers actually ask · the map of all 54 digital questions · a cold re-solve list · one master formula sheet · a method chooser and a map of which day leans on which · exam-hall rules · the mixed concept check and the timed mock test
**Matches:** D13 of `03_Study_Plans/Digital_Electronics_13_Day_Plan.md` ("Revision + test …"). There is **no new theory** on this day.
**Time:** about 5 hours
**Companions:** `DE13_Conceptual_Questions.md` (20 mixed questions) and `DE13_Mock_Test.md` (25 questions, 35 marks, 60 minutes)
**Needs from earlier days:** all of D1 to D12. Read this note **after** you have done the twelve day notes, not instead of them.

> **Why this day matters.** The twelve day notes teach the topics one at a time. The paper does not: a 100-mark GATE EC paper carries about ten digital marks, they come as six to eight questions from different corners of the syllabus, and you have to recognise which day's method a question needs before you can use it. Day 13 trains that recognition. You see which topics have paid marks over eight years (the four heaviest days hold more than half of them), you redo the fourteen questions that are easiest to get wrong **without the notes**, you copy the formulas that you cannot yet write from memory, and you find out under a clock whether you pick the right method. The 54 questions below are **80 marks** in all.

Every number in this note is re-checked by `tools/verify_de13.py` (166 checks). The totals by year, topic, type and day come from `tools/de13_data.py` (the same 54 rows that `tools/build_de_pyq_map.py` compares with the official answer keys and with the twelve day notes); the **20 + 25 answers** of the two question files come from searches, simulations and state-by-state runs, not from the closed forms in the solutions; and the **master formula sheet is not retyped**: `tools/de13_sheet.py` copies its lines word for word from the twelve day sheets, and the verifier rebuilds the sheet and compares it with the code blocks of §4.

## How to use Day 13

| Step | What | Time |
|---|---|---|
| 1 | Read §1 and §2: what the papers ask, and the map of all 54 questions | 20 min |
| 2 | **Cold re-solve** the 14 questions of §3 against the clock (no notes). Whatever you cannot finish in time goes on the error list | 45 min |
| 3 | Copy the parts of the master formula sheet (§4) that you cannot yet write from memory, **by hand**. Copying by hand is the revision | 30 min |
| 4 | Read §5 (method chooser and the map of which day leans on which) and §6 (exam-hall rules) | 20 min |
| 5 | Take the 20 mixed conceptual questions, timed | 50 min |
| 6 | Take the **timed mock test** (60 minutes, closed book) | 60 min |
| 7 | Mark it, fill the error log, redo every miss with the solution covered | 45 min |
| 8 | Skim the "mistakes that cost marks" checklist at the end of each of the Day 1 to Day 12 notes | 20 min |

---

## 1. What eight years of papers say

I read all eight papers (2019–2026) and kept the questions that belong to the digital-circuits section of the syllabus: number representations, combinational circuits (including static CMOS gates), sequential circuits and timing, data converters, memories and computer organization. Questions from other subjects that merely contain a digital block are **not** counted. The one exception to mention is a group of five quantiser and PCM questions in the communications papers, which Day 11 teaches (§12.9) and which are listed at the end of §2 but **not counted** (9 marks).

| Year | Digital questions (number, marks) | Questions | Marks |
|---|---|---|---|
| 2019 | Q13 (1), Q14 (1), Q15 (1), Q25 (1), Q39 (2), Q40 (2), Q53 (2) | 7 | 10 |
| 2020 | Q10 (1), Q19 (1), Q20 (1), Q36 (2), Q38 (2), Q39 (2), Q50 (2) | 7 | 11 |
| 2021 | Q11 (1), Q12 (1), Q20 (1), Q31 (2), Q32 (2), Q46 (2) | 6 | 9 |
| 2022 | Q18 (1), Q19 (1), Q20 (1), Q27 (1), Q28 (1), Q43 (2), Q49 (2) | 7 | 9 |
| 2023 | Q23 (1), Q24 (1), Q31 (1), Q34 (1), Q62 (2), Q63 (2) | 6 | 8 |
| 2024 | Q19 (1), Q27 (1), Q29 (1), Q40 (2), Q41 (2), Q42 (2), Q46 (2) | 7 | 11 |
| 2025 | Q23 (1), Q24 (1), Q35 (1), Q44 (2), Q45 (2), Q62 (2) | 6 | 9 |
| 2026 | Q20 (1), Q27 (1), Q35 (1), Q42 (2), Q45 (2), Q48 (2), Q49 (2), Q56 (2) | 8 | 13 |
| **Total** | | **54** | **80** |

| Topic (day) | Questions | Marks | Share of the marks |
|---|---|---|---|
| Number systems and codes (Day 1) | 4 | 6 | 8 % |
| Boolean algebra and gates (Day 2) | 3 | 4 | 5 % |
| Karnaugh maps (Day 3) | 2 | 3 | 4 % |
| Static CMOS logic (Day 4) | 9 | 11 | 14 % |
| Arithmetic circuits (Day 5) | 1 | 1 | 1 % |
| Multiplexers, decoders, encoders (Day 6) | 5 | 7 | 9 % |
| Latches and flip-flops (Day 7) | 2 | 3 | 4 % |
| Timing analysis (Day 8) | 6 | 10 | 12 % |
| Counters and shift registers (Day 9) | 7 | 12 | 15 % |
| Finite state machines (Day 10) | 2 | 4 | 5 % |
| Data converters (Day 11) | 8 | 12 | 15 % |
| Memories and computer organization (Day 12) | 5 | 7 | 9 % |
| **Total** | **54** | **80** | 100 % |

| Type | Questions | Marks |
|---|---|---|
| MCQ | 33 | 51 |
| NAT | 16 | 22 |
| MSQ | 5 | 7 |

![Figure 1: The marks of the 54 digital questions by topic (left) and, stacked by group of topics, by year (right)](figures/de13_marks_by_topic.png)

What the numbers say:

- **6 to 8 digital questions per paper, 8 to 13 marks** (mean 10.0 marks, about a tenth of the paper; the smallest is 2023 with 8 marks, the largest 2026 with 13). Every one is worth one or two marks: **28 questions are one-mark and 26 are two-mark** (the two-mark ones carry 52 of the 80 marks). There is no three-mark digital question.
- **Four topics carry 45 of the 80 marks (56 %):** counters and shift registers (12), data converters (12), static CMOS (11) and timing analysis (10). If you have to prioritise, this is where.
- **CMOS or timing is in every paper** (CMOS in 2019, 2022 and 2026, timing in the other five), and **counters or converters are in 7 of the 8 papers** (all but 2022). Timing analysis, when it appears, is worth exactly 2 marks (2020, 2021, 2023, 2024 and 2025). Eight papers are a small sample, so read these as habits, not rules.
- **Combinational topics (Days 1–6) are 32 marks (40 %); latches, timing, counters and machines (Days 7–10) are 29 marks (36 %); converters and memories (Days 11–12) are 19 marks (24 %).**
- **33 MCQ, 16 NAT and 5 MSQ** (61 %, 30 % and 9 % of the questions). All five MSQs are in 2022 (three) and 2026 (two). 2023 is the NAT year: four of its six digital questions have a typed answer. A NAT answer has no options to check against, so unit and rounding discipline matters (§6).
- **Light in the papers is not light in the prerequisites.** Boolean algebra (4 marks), Karnaugh maps (3), latches (3) and arithmetic circuits (1) carry only 11 marks between them, but Boolean algebra is essential for five later days and latches for four (figure 2 in §5).
- **The syllabus lists topics that these eight papers did not ask.** In my sweep I found no question on the counter-type, successive-approximation, flash or dual-slope ADC, the SRAM or DRAM cell, the ROM types, the ALU flags, the data path, the control unit or instruction pipelining (the Sources sections of Days 11 and 12 say so). The notes teach them because the syllabus names them, and the concept questions test them; they carry no marks in the table above.

---

## 2. The map of all 54 questions

One table per day: the official answer, the concept, and where the solution is (the link goes to the section of the day note). Use it as an index: when a topic feels weak, solve its questions from the paper first and read the solution afterwards.

### Day 1: Number systems and codes

| Question | Marks | Official answer | Concept it tests | Solved in |
|---|---|---|---|---|
| 2020 Q38 (MCQ) | 2 | A | One bit pattern read in three signed systems, then a 6-bit 2's complement | [Day 1 §7](DE01_Number_Systems_and_Codes.md) |
| 2021 Q11 (MCQ) | 1 | B | An equation in two unknown bases | [Day 1 §7](DE01_Number_Systems_and_Codes.md) |
| 2024 Q29 (NAT) | 1 | 11 | A quadratic whose numerals are written in the unknown base | [Day 1 §7](DE01_Number_Systems_and_Codes.md) |
| 2026 Q45 (MCQ) | 2 | B | The 10's complement of a 2-digit number | [Day 1 §7](DE01_Number_Systems_and_Codes.md) |

### Day 2: Boolean algebra and gates

| Question | Marks | Official answer | Concept it tests | Solved in |
|---|---|---|---|---|
| 2022 Q27 (MSQ) | 1 | B, C | Equivalent expressions of x + yz (distributive and absorption laws) | [Day 2 §8](DE02_Boolean_Algebra_and_Logic_Gates.md) |
| 2022 Q49 (MSQ) | 2 | A, C | What can be built from the single gate Y = A + B' and the constants 0 and 1 | [Day 2 §8](DE02_Boolean_Algebra_and_Logic_Gates.md) |
| 2025 Q23 (MCQ) | 1 | A | The expression of a 3-input majority gate | [Day 2 §8](DE02_Boolean_Algebra_and_Logic_Gates.md) |

### Day 3: Karnaugh maps

| Question | Marks | Official answer | Concept it tests | Solved in |
|---|---|---|---|---|
| 2024 Q19 (MCQ) | 1 | A | The essential prime implicants of a 4-variable function | [Day 3 §9](DE03_Karnaugh_Maps_and_Minimization.md) |
| 2026 Q56 (MSQ) | 2 | A, D | Which expressions are valid forms of a 4-variable function | [Day 3 §9](DE03_Karnaugh_Maps_and_Minimization.md) |

### Day 4: Static CMOS logic

| Question | Marks | Official answer | Concept it tests | Solved in |
|---|---|---|---|---|
| 2019 Q13 (MCQ) | 1 | A | Noise margins when the pMOS is widened | [Day 4 §7](DE04_Static_CMOS_Logic.md) |
| 2019 Q14 (MCQ) | 1 | B | A tri-state buffer built from a NAND, an inverter and a NOR | [Day 4 §7](DE04_Static_CMOS_Logic.md) |
| 2019 Q15 (MCQ) | 1 | B | A circuit with pass nMOS devices: an XNOR | [Day 4 §7](DE04_Static_CMOS_Logic.md) |
| 2019 Q40 (MCQ) | 2 | C | Threshold drops along two chains of pass nMOS devices | [Day 4 §7](DE04_Static_CMOS_Logic.md) |
| 2019 Q53 (NAT) | 2 | 0.210 to 0.230 | The width ratio that puts the switching threshold at V_DD/2 | [Day 4 §7](DE04_Static_CMOS_Logic.md) |
| 2022 Q18 (MCQ) | 1 | C | An inverter with its gates tied to its output | [Day 4 §7](DE04_Static_CMOS_Logic.md) |
| 2022 Q20 (MCQ) | 1 | C | Steady state of an nMOS and a pMOS charging capacitors | [Day 4 §7](DE04_Static_CMOS_Logic.md) |
| 2022 Q28 (MSQ) | 1 | C | True statements about a CMOS NOT gate | [Day 4 §7](DE04_Static_CMOS_Logic.md) |
| 2026 Q20 (MCQ) | 1 | A | Which gate a circuit with arrow-symbol MOSFETs realises | [Day 4 §7](DE04_Static_CMOS_Logic.md) |

### Day 5: Arithmetic circuits

| Question | Marks | Official answer | Concept it tests | Solved in |
|---|---|---|---|---|
| 2025 Q24 (MCQ) | 1 | B | A full adder with an XOR on one input: a subtractor when Z = 1 | [Day 5 §12](DE05_Arithmetic_Circuits_and_Code_Converters.md) |

### Day 6: Multiplexers, decoders, encoders

| Question | Marks | Official answer | Concept it tests | Solved in |
|---|---|---|---|---|
| 2020 Q10 (MCQ) | 1 | A | A 4:1 multiplexer with data R, 0, R, 1 | [Day 6 §13](DE06_Multiplexers_Decoders_and_Encoders.md) |
| 2022 Q19 (MCQ) | 1 | C | The data inputs of a 4:1 multiplexer that make C xor D | [Day 6 §13](DE06_Multiplexers_Decoders_and_Encoders.md) |
| 2023 Q23 (MCQ) | 1 | A | A 2:1 multiplexer with one data input tied to 0: an AND gate | [Day 6 §13](DE06_Multiplexers_Decoders_and_Encoders.md) |
| 2024 Q40 (MCQ) | 2 | B | An output bit of a 4-bit priority encoder | [Day 6 §13](DE06_Multiplexers_Decoders_and_Encoders.md) |
| 2026 Q48 (MCQ) | 2 | C | The function of a 4:1 multiplexer with a wire that does not connect | [Day 6 §13](DE06_Multiplexers_Decoders_and_Encoders.md) |

### Day 7: Latches and flip-flops

| Question | Marks | Official answer | Concept it tests | Solved in |
|---|---|---|---|---|
| 2022 Q43 (MCQ) | 2 | A | A JK flip-flop driven by the LSB of a counter: frequency and duty cycle | [Day 7 §14](DE07_Latches_and_Flip_Flops.md) |
| 2026 Q35 (NAT) | 1 | 4.90 to 5.10 | A JK flip-flop with J = K = 1: the output frequency | [Day 7 §14](DE07_Latches_and_Flip_Flops.md) |

### Day 8: Timing analysis

| Question | Marks | Official answer | Concept it tests | Solved in |
|---|---|---|---|---|
| 2020 Q50 (NAT) | 2 | 76 to 77 | Maximum clock frequency of a two-flip-flop circuit | [Day 8 §14.1](DE08_Timing_Analysis.md) |
| 2021 Q31 (MCQ) | 2 | C | The longest usable path of a multiplexer circuit (a false path) | [Day 8 §14.2](DE08_Timing_Analysis.md) |
| 2023 Q24 (MCQ) | 1 | A | Throughput and latency of three flip-flops in series | [Day 8 §14.3](DE08_Timing_Analysis.md) |
| 2023 Q34 (NAT) | 1 | 2 | The settling time of two cross-coupled NAND gates | [Day 8 §14.4](DE08_Timing_Analysis.md) |
| 2024 Q41 (MCQ) | 2 | B | A multiplexer with feedback: the frequency of the output | [Day 8 §14.5](DE08_Timing_Analysis.md) |
| 2025 Q62 (NAT) | 2 | 200 | Maximum clock frequency with an AND gate between flip-flops | [Day 8 §14.6](DE08_Timing_Analysis.md) |

### Day 9: Counters and shift registers

| Question | Marks | Official answer | Concept it tests | Solved in |
|---|---|---|---|---|
| 2019 Q25 (NAT) | 1 | 4 | The frequency of Q2 in a two-flip-flop ring (12 kHz clock) | [Day 9 §13.1](DE09_Counters_and_Shift_Registers.md) |
| 2021 Q46 (NAT) | 2 | 5 | Clock edges until a shift register with XOR feedback returns to its start | [Day 9 §13.2](DE09_Counters_and_Shift_Registers.md) |
| 2023 Q63 (NAT) | 2 | 250 or 500 | The frequency of Q2 in a two-flip-flop circuit (1 MHz clock) | [Day 9 §13.3](DE09_Counters_and_Shift_Registers.md) |
| 2024 Q42 (MCQ) | 2 | B | The state sequence of two T flip-flops | [Day 9 §13.4](DE09_Counters_and_Shift_Registers.md) |
| 2025 Q45 (MCQ) | 2 | A | The output sequence of a sequential circuit with a multiplexer | [Day 9 §13.5](DE09_Counters_and_Shift_Registers.md) |
| 2026 Q27 (MSQ) | 1 | B | Flip-flops needed by a ripple counter that counts from 0 to 64 | [Day 9 §13.6](DE09_Counters_and_Shift_Registers.md) |
| 2026 Q49 (MCQ) | 2 | A | The content of a shift register with XOR feedback after five clocks | [Day 9 §13.7](DE09_Counters_and_Shift_Registers.md) |

### Day 10: Finite state machines

| Question | Marks | Official answer | Concept it tests | Solved in |
|---|---|---|---|---|
| 2019 Q39 (MCQ) | 2 | C | The state transition diagram of a D flip-flop circuit | [Day 10 §13.1](DE10_Finite_State_Machines.md) |
| 2020 Q39 (MCQ) | 2 | A | Which sequence an overlapping detector recognises | [Day 10 §13.2](DE10_Finite_State_Machines.md) |

### Day 11: Data converters

| Question | Marks | Official answer | Concept it tests | Solved in |
|---|---|---|---|---|
| 2020 Q20 (NAT) | 1 | 3.050 to 3.080 | The output of a 10-bit DAC for code 13A | [Day 11 §12.1](DE11_Data_Converters.md) |
| 2020 Q36 (MCQ) | 2 | C | The gate levels of a MOSFET sample-and-hold | [Day 11 §12.2](DE11_Data_Converters.md) |
| 2021 Q20 (NAT) | 1 | 4.5 | The output of an 8-bit DAC on a 0 to 7.68 V range | [Day 11 §12.3](DE11_Data_Converters.md) |
| 2023 Q31 (NAT) | 1 | 10 | The resolution that gives an SNR of 61.96 dB | [Day 11 §12.4](DE11_Data_Converters.md) |
| 2023 Q62 (NAT) | 2 | 8.30 to 8.34 | The charging time of a sample-and-hold for 12-bit accuracy | [Day 11 §12.5](DE11_Data_Converters.md) |
| 2024 Q46 (MCQ) | 2 | B | The effective number of bits from a measured SINAD | [Day 11 §12.6](DE11_Data_Converters.md) |
| 2025 Q35 (NAT) | 1 | 250 | The output change of a weighted-resistor DAC | [Day 11 §12.7](DE11_Data_Converters.md) |
| 2025 Q44 (MCQ) | 2 | A | The maximum SNR and the data rate of an ADC | [Day 11 §12.8](DE11_Data_Converters.md) |

### Day 12: Memories and computer organization

| Question | Marks | Official answer | Concept it tests | Solved in |
|---|---|---|---|---|
| 2020 Q19 (NAT) | 1 | 14 | The address lines of an 8085 for a 16 K byte memory bank | [Day 12 §17.1](DE12_Memories_and_Computer_Organization.md) |
| 2021 Q12 (MCQ) | 1 | C | The AND gates of the single decoder of a 32K x 16 memory | [Day 12 §17.2](DE12_Memories_and_Computer_Organization.md) |
| 2021 Q32 (MCQ) | 2 | A | The stack pointer after three PUSH and three POP instructions | [Day 12 §17.3](DE12_Memories_and_Computer_Organization.md) |
| 2024 Q27 (NAT) | 1 | 2047 | The largest unsigned immediate of a 32-bit instruction format | [Day 12 §17.4](DE12_Memories_and_Computer_Organization.md) |
| 2026 Q42 (MCQ) | 2 | C | The last address of a 256 KB memory that starts at 2500H | [Day 12 §17.5](DE12_Memories_and_Computer_Organization.md) |

### Five more questions: the quantiser and PCM questions of the communications papers

These sit in the communications papers, not in the digital section, so the totals above do not include them. Day 11 teaches what they need (quantisation, SQNR, bit rate), and they are good practice for it.

| Question | Marks | Official answer | What it asks | Where it is taught |
|---|---|---|---|---|
| 2019 Q46 | 2 | 11.80 to 11.82 | bit rate of a sampled and 256-level quantised AM signal | [Day 11 §12.9](DE11_Data_Converters.md) |
| 2021 Q23 | 1 | 9.24 to 9.28 | least bandwidth for an 8-bit PCM speech signal on an AWGN channel of 26 dB | [Day 11 §12.9](DE11_Data_Converters.md) |
| 2021 Q52 | 2 | 30.00 to 34.00 | maximum signal to quantisation noise ratio of a PCM system on a 50 kbit/s channel | [Day 11 §12.9](DE11_Data_Converters.md) |
| 2022 Q64 | 2 | 1.15 to 1.18 | the optimal levels of a one-bit quantiser (centroids) | [Day 11 §12.9](DE11_Data_Converters.md) |
| 2024 Q57 | 2 | 45.00 to 45.30 | signal to quantisation noise ratio of an 8-bit quantiser for a random-phase cosine | [Day 11 §12.9](DE11_Data_Converters.md) |

---

## 3. Cold re-solve list (22 marks, 40 minutes)

At GATE's pace (180 minutes for 100 marks, that is 1.8 minutes per mark) these 14 questions take about 40 minutes. Do them **without looking at the notes**. They are the ones that cost marks for a reason other than hard arithmetic: a trap, a convention, a rare method. Days 2 and 5 are left out because they carry 5 marks between them in eight papers; their questions are in §2 if you want a quick redo.

| # | Question | Marks | Skill | Solved in |
|---|---|---|---|---|
| 1 | 2021 Q11 | 1 | an equation in two unknown bases: expand, solve, check the digits | [Day 1 §7](DE01_Number_Systems_and_Codes.md) |
| 2 | 2024 Q19 | 1 | the essential prime implicants of a 4-variable map | [Day 3 §9](DE03_Karnaugh_Maps_and_Minimization.md) |
| 3 | 2019 Q40 | 2 | threshold drops along chains of pass nMOS devices (a degraded level on a gate) | [Day 4 §7](DE04_Static_CMOS_Logic.md) |
| 4 | 2022 Q20 | 1 | the steady state of an nMOS and a pMOS charging capacitors | [Day 4 §7](DE04_Static_CMOS_Logic.md) |
| 5 | 2020 Q10 | 1 | a 4:1 multiplexer with wired data inputs | [Day 6 §13](DE06_Multiplexers_Decoders_and_Encoders.md) |
| 6 | 2022 Q43 | 2 | a JK flip-flop on a counter bit: frequency and duty cycle | [Day 7 §14](DE07_Latches_and_Flip_Flops.md) |
| 7 | 2020 Q50 | 2 | maximum clock frequency of a two-flip-flop circuit | [Day 8 §14.1](DE08_Timing_Analysis.md) |
| 8 | 2021 Q31 | 2 | the longest true path: a false path | [Day 8 §14.2](DE08_Timing_Analysis.md) |
| 9 | 2019 Q25 | 1 | the frequency of Q2 in a two-flip-flop ring | [Day 9 §13.1](DE09_Counters_and_Shift_Registers.md) |
| 10 | 2023 Q63 | 2 | the frequency of Q2 in a two-flip-flop circuit (two answers accepted) | [Day 9 §13.3](DE09_Counters_and_Shift_Registers.md) |
| 11 | 2020 Q39 | 2 | which sequence an overlapping detector recognises | [Day 10 §13.2](DE10_Finite_State_Machines.md) |
| 12 | 2023 Q31 | 1 | the resolution that gives a stated SNR | [Day 11 §12.4](DE11_Data_Converters.md) |
| 13 | 2024 Q46 | 2 | ENOB from a measured SINAD | [Day 11 §12.6](DE11_Data_Converters.md) |
| 14 | 2026 Q42 | 2 | the last address of a memory block (hexadecimal) | [Day 12 §17.5](DE12_Memories_and_Computer_Organization.md) |

For each one you could not finish in the time: write the **reason** (idea missing, formula forgotten, a bit or unit slip, a misread circuit, arithmetic) in the error log of the mock test.

---

## 4. The master formula sheet (copy this by hand)

Twelve blocks, one for each day, **copied word for word from the one-page formula sheet of that day** (I kept the lines that a question is most likely to need and dropped the examples, the data-sheet numbers and the past-year answers). Nothing is retyped, so no formula changed on the way; `tools/verify_de13.py` rebuilds every block from the day notes and compares it with this file. The full sheet of a day is at the end of its note, and it is the place to look for a line that is not here.

### A. Number systems and codes (Day 1)

```
VALUE          Σ d_i r^i.   Integer → base r: repeated ÷ (remainders last→first).  Fraction: repeated × (digits first→last).   Group bits in 3 (octal) / 4 (hex) from the radix point.
BITS           n bits = 2^n patterns;  unsigned 0 … 2^n − 1;  N values need ⌈log2 N⌉ bits.
SIGNED n-BIT   sign-mag and 1's compl: −(2^(n−1) − 1) … +(2^(n−1) − 1), two zeros, 2^n − 1 values;   2's compl: −2^(n−1) … 2^(n−1) − 1, one zero;   excess-K: unsigned − K.
2's COMPL      −x = (invert all bits) + 1;  MSB weight is −2^(n−1);  sign extension repeats the sign bit;  −(−2^(n−1)) = −2^(n−1).
COMPLEMENTS    r's = r^n − N;  (r−1)'s = (r^n − 1) − N;  r's = (r−1)'s + 1  (state the number of digits).   A − B = A + comp(B): carry out ⇒ result ≥ 0, discard carry; no carry ⇒ negative, in complement form.
FLAGS          unsigned overflow = carry out C;   signed overflow V = C_in(MSB) ⊕ C_out(MSB) = (same-sign operands, different-sign result).   Opposite-sign operands never overflow.
CODES          BCD 8421: digit → 4 bits, 1010–1111 invalid;  BCD add: +0110 if digit sum > 9 or carry.   Excess-3 = BCD + 3 (self-complementing);  2421 self-complementing.
GRAY           g = b ⊕ (b >> 1);  b_i = b_(i+1) ⊕ g_i (running XOR);  neighbours (and last/first) differ in one bit;  not weighted.
PARITY         even parity bit makes the number of 1s even;  detects any odd number of bit errors, no even number;   d_min = 2 for one parity bit;  detect d−1, correct ⌊(d−1)/2⌋.
IEEE-754       value = (−1)^s · 1.f · 2^(e − bias);  single 1/8/23, bias 127;  double 1/11/52, bias 1023;  e = 0: zero/subnormal;  e = all 1s: ∞/NaN.
```

### B. Boolean algebra and gates (Day 2)

```
GATES        NAND (AB)'; NOR (A+B)'; XOR A⊕B = AB' + A'B = (A+B)(AB)'; XNOR (A⊕B)' = AB + A'B' (equality).   n variables: 2^(2^n) functions; 2-input: 16.
LAWS         A+0 = A, A·1 = A;  A+1 = 1, A·0 = 0;  A+A = A, AA = A;  A+A' = 1, AA' = 0;  (A')' = A;  A+AB = A, A(A+B) = A;
             A + BC = (A+B)(A+C);  A + A'B = A + B;  A(A'+B) = AB;  consensus: AB + A'C + BC = AB + A'C, (A+B)(A'+C)(B+C) = (A+B)(A'+C).
DUALITY      swap AND/OR and 0/1.  Complement = dual with every variable complemented.   De Morgan: (A1+...+An)' = A1'...An',  (A1...An)' = A1'+...+An'.
CANONICAL    minterm m_i: product with every variable once (first variable = MSB; m6 = ABC' for 3 variables); maxterm M_i = (m_i)' = sum with every variable once.
             F = Σm(rows where F = 1) = ΠM(rows where F = 0);  2^n minterms.   To expand: multiply a missing variable in by (x + x').
UNIVERSAL    NAND: NOT = NAND(A,A);  AND = 2 gates;  OR = NAND(A',B') = 3;  NOR = 4;  XOR = 4;  XNOR = 5.   NOR mirror: NOT 1, OR 2, AND 3, NAND 4, XNOR 4, XOR 5.
             Complete: {NAND}, {NOR}, {AND,NOT}, {OR,NOT}.  NOT complete: {AND,OR} (monotone), {XOR}, {XOR,AND} without the constant 1.   AND-OR = NAND-NAND;  OR-AND = NOR-NOR.
XOR          A⊕0 = A, A⊕1 = A', A⊕A = 0, A⊕A' = 1, A⊕B⊕A = B;  A⊕AB = AB';  A⊕B⊕AB = A+B;  n-input XOR = odd parity: 1 for 2^(n−1) of the 2^n rows.
MAJORITY     F = XY + YZ + ZX = Σm(3,5,6,7); self-dual; maj(X,Y,0) = XY; maj(X,Y,1) = X+Y; the full-adder carry-out.   Self-dual 2-input functions: A, B, A', B'.
```

### C. Karnaugh maps (Day 3)

```
K-MAP        Gray labels 00 01 11 10; cell number = row bits then column bits (first variable = MSB); the map WRAPS (left-right, top-bottom).
GROUPS       legal = rectangle of 2^j cells, sides 1, 2 or 4, wrap-around allowed; 2^j cells remove j variables (n - j literals).  NOT legal: 3 in a row, L, diagonal, 2x3.
TERMS        implicant: product term implied by F.  Prime implicant: cannot lose a literal (largest group).  Essential PI: covers a 1 that no other PI covers.
             Every minimum cover contains all EPIs; the minimum cover (fewest terms, then literals) need not be unique and may have no EPI (cyclic function).
SOP          group the 1s: a variable that is 1 over the group is X, 0 is X', changing is dropped.   Valid form = any expression equal to F (list its minterms).
POS          group the 0s -> F' as SOP -> complement by De Morgan.  Reading a loop of 0s as a sum: variable 0 -> X, variable 1 -> X'.
DON'T-CARE   X = 1 if it enlarges a loop, else 0; never loop X's alone; X's need not be covered; the real circuit still outputs something on them.  Cost never rises.
TABULAR      group by number of 1s; combine terms differing in one bit (dash); never-ticked terms are the primes; chart: a single-tick column marks an EPI.
HAZARDS      static-1: output should stay 1 but dips to 0.  AND-OR: one hazard per adjacent pair of 1s with no common term; cure = add the consensus term (a redundant loop).
             Sum of ALL primes is hazard-free.  AND-OR has no static-0 hazard; OR-AND has static-0 hazards (adjacent 0s with no common sum term) and no static-1.
```

### D. Static CMOS logic (Day 4)

```
SWITCH       nMOS ON when gate = 1, pMOS ON when gate = 0.   nMOS: strong 0, weak 1 (V_DD - V_Tn).   pMOS: strong 1, weak 0 (|V_Tp|).
SQUARE LAW   cutoff V_GS <= V_T: I = 0.   triode V_DS < V_GS - V_T: I = k[(V_GS - V_T) V_DS - V_DS^2/2].   saturation: I = (k/2)(V_GS - V_T)^2.   k = mu C_ox W/L.   (pMOS: V_SG, V_SD, |V_Tp|)
INVERTER     V_OH = V_DD, V_OL = 0 for any sizes; one device always off, no static current.   Regions (nMOS/pMOS): A cutoff/triode, B sat/triode, C sat/sat at V_M, D triode/sat, E triode/cutoff.
V_M          V_M = (V_Tn + r (V_DD - |V_Tp|)) / (1 + r),   r = sqrt(k_p/k_n).   Symmetric (k_n = k_p, V_Tn = |V_Tp|): V_DD/2.
             wider pMOS or larger V_Tn: V_M up.   wider nMOS or larger |V_Tp|: V_M down.   Gates tied to the output (diode-connected): V_out = V_M.   Peak supply current (k_n/2)(V_M - V_Tn)^2 at V_M.
NOISE        V_IL, V_IH = points where dV_out/dV_in = -1.   NM_L = V_IL - V_OL,  NM_H = V_OH - V_IH.   Symmetric: V_IL = (3V_DD + 2V_T)/8, V_IH = (5V_DD - 2V_T)/8, NM_L = NM_H = (3V_DD + 2V_T)/8  (V_DD = 5, V_T = 1: 2.125 V).
GATES        PDN (nMOS): series = AND, parallel = OR, conducts when F = 0.   PUN (pMOS) = DUAL network (swap series and parallel), conducts when F = 1.   F = (PDN function)'.
             transistors = 2 x literals: INV 2, NAND2 4, NOR2 4, NAND3/NOR3/AOI21/OAI21 6, AOI22/OAI22 8.   One stage is negative unate: AND/OR = 6, AB + CD = 10, static XOR from true inputs = 12, static MUX = 12.
SIZING       reference inverter nMOS 1, pMOS 2 (R_p = 2R_n).   W/L = reference x (longest series path through the device).   NAND_n: nMOS n, pMOS 2.   NOR_n: nMOS 1, pMOS 2n.
PASS LOGIC   TG mux 6 transistors (static 12, nMOS-only 4 with weak 1s), TG XOR 8.   Level restorer = weak pMOS from V_DD controlled by the next inverter.
             nMOS source stops at min(V_in, V_G - V_T); drops add only when a gate is driven by a degraded level (3 V gates: 3 devices in series still give 2.4 V, but a device gated by a 2.4 V node gives 1.8 V).   pMOS passing a 1 reaches V_DD.
POWER        P_dyn = alpha C V_DD^2 f;  alpha = probability of a 0 -> 1 transition per cycle (clock 1; random inputs: NAND2 and NOR2 3/16, XOR2 1/4, INV 1/4).   Short-circuit power grows with the rise time.   Static power ~ 0.
DELAY        t_p = 0.69 R C (R of the ON path).   t_p ~ C_L / k_n ~ C_L / (mu_n W/L).   NAND2 rising: 0.69 (R_p/2) C both inputs low, 0.69 R_p C one; falling: 0.69 (2 R_n) C.
```

### E. Arithmetic circuits (Day 5)

```
FULL ADDER    S = A ^ B ^ Cin (odd parity of the inputs);  Cout = AB + A Cin + B Cin (majority) = G + P Cin = (A^B ? Cin : A).   G = AB, P = A ^ B.   (Cout,S) = number of ones.
              Tying: Cin = 0 half adder;  Cin = 1: S = XNOR, Cout = A + B;  A = B = X, Cin = Y: S = Y, Cout = X;  A = X, B = X', Cin = Y: S = Y', Cout = Y.
SUBTRACTOR    HS: D = A ^ B, Bout = A'B.   FS: D = A ^ B ^ Bin, Bout = A'B + A'Bin + B Bin = majority(A', B, Bin).   7 gates from 2 HS + OR.   A - B = A + B' + 1; carry out = 1 iff A >= B.
RIPPLE        unit gates (full adder first): last sum 2n, carry out 2n + 1 (4: 9, 8: 17, 16: 33, 32: 65).  Half adder first: 2n - 2, 2n - 1 (16: 31).
LOOKAHEAD     G = AB, P = A^B (XOR needed for S = P ^ C).  C_{i+1} = G_i + P_i C_i.   C4 = G3 + P3G2 + P3P2G1 + P3P2P1G0 + P3P2P1P0 C0 (5 terms, 15 literals).
ADD-SUB       Y = B ^ M, Cin = M.   C = carry out (unsigned overflow; NOT borrow after a subtraction).   V = C_{n-1} ^ C_n (signed overflow).   N = sign bit.   Z = NOR of the result.
              After A - B:  A = B: Z;  A >= B unsigned: C = 1;  A < B unsigned: C = 0;  A < B signed: N ^ V = 1.   N alone is wrong whenever V = 1.
BCD / EX-3    BCD digit adder: binary add, K = CO + Z3Z2 + Z3Z1, add 0110 when K = 1, K is the decimal carry.   Sums 0..19.   Excess-3: add; carry out: + 0011; no carry: + 1101.
COMPARATOR    x_i = A_i xnor B_i.   A = B: x3x2x1x0.   A > B: A3B3' + x3 A2B2' + x3x2 A1B1' + x3x2x1 A0B0'.   Equality from 4 XNOR + 3 AND = 7 gates.   Cascade: lowest stage I(A=B) = 1.
MULTIPLIER    N x M array: N M ANDs, N half adders, N M - N - M full adders (FA count fixed, HA design-dependent).   4 x 4: 16 AND, 4 HA, 8 FA, 64 gates, longest path 16 (6n - 8).   Product: 2n bits.
```

### F. Multiplexers, decoders, encoders (Day 6)

```
MUX          2:1: Y = S'D0 + S D1 (2 AND2, OR2, NOT: 20 T; NAND-NAND 14 T; transmission gates 6 T; nMOS pass 4 T, degraded 1).
             4:1: Y = S1'S0' I0 + S1'S0 I1 + S1 S0' I2 + S1 S0 I3 (4 AND3, OR4, 2 NOT = 7 gates, 18 gate inputs).   N inputs need ceil(log2 N) selects.
             MUX(x; 1, 0) = x';  MUX(x; 0, y) = xy;  MUX(x; y, 1) = x + y;  MUX(x; y, y') = x xor y.   Shannon: f = x' f(x=0) + x f(x=1) = MUX(x; f0, f1).
TREES        N:1 from m:1: (N - 1)/(m - 1) multiplexers (sum of (m_i - 1) = N - 1 for any mix).   8:1 from 2:1 = 7, 16:1 from 4:1 = 5, 64:1 from 4:1 = 21, 256:1 from 4:1 = 85,
             64:1 from 8:1 = 9, 128:1 from 8:1 and 2:1 = 18 + 1 = 19.   Low select bits on the FIRST level, high bits on the LAST (swapped groups: only S_hi = S_lo codes work, 4 of 16).
FUNCTIONS    n variables on a 2^(n-1):1 MUX: each pair of rows (x = 0, x = 1): (0,0) -> 0, (1,1) -> 1, (0,1) -> x, (1,0) -> x'.   Selects = the other variables, MSB first.
DECODER      n:2^n, output k = minterm m_k, exactly one 1.   AND form: 2:4 = 10 gate inputs, 3:8 = 27, 4:16 = 68, 5:32 = 165 (n 2^n + n).   Enable: Y_k = E m_k;  active low: NAND.
             f = Sum m(T): OR of the lines in T (active high), NAND of the lines in T (active low); NOR / AND of the lines NOT in T.  min(k, 2^n - k) inputs.
ENCODER      octal: A = D4+D5+D6+D7, B = D2+D3+D6+D7, C = D1+D3+D5+D7 (D0 unwired; zero input = D0 = 000).   Two lines: OR of the two codes (D3, D5 -> 7).
PRIORITY     4 inputs, D3 highest, AB = index of the highest active input: A = D3 + D2, B = D3 + D2'D1, V = D3 + D2 + D1 + D0 (5 gates).   D0 alone and none: both AB = 00, V tells apart.
ROM/PLA/PAL  ROM: 2^n x m bits (fixed AND of all minterms, programmable OR).   PLA: both planes programmable, products shared, crosspoints (2n + m) p.   PAL: programmable AND, fixed OR.
```

### G. Latches and flip-flops (Day 7)

```
BISTABLE     Two inverting gates in a ring: 2 stable states + 1 metastable point (V_DD/2).  Even ring: 2 states; odd ring: none, oscillates with period 2 n t
SR (NOR)     Q = (R + Q')', Q' = (S + Q)'.   S R: 00 hold, 01 reset, 10 set, 11 Q = Q' = 0 (not allowed).   Q+ = S + R'Q  (S R = 0).
S'R' (NAND)  Q = (S'Q')', Q' = (R'Q)'.   11 hold, 01 set, 10 reset, 00: Q = Q' = 1 (not allowed).   Debounce: SPDT switch + S'R' latch: 7 raw transitions -> 1 at Q.
GATED        Gated SR: S E and R E in front of the latch.   D latch (4 NAND): S' = (D E)', R' = (E S')'.   Q+ = E D + E' Q: transparent while E = 1, holds while E = 0.
             Level: Q follows D while E = 1 (and jumps to D when E rises).  Edge flip-flop: looks at D only at the active edge.
TYPES        SR: Q+ = S + R'Q (SR = 0)    JK: Q+ = J Q' + K' Q (11 toggles)    D: Q+ = D    T: Q+ = T xor Q.
EXCITATION   Q -> Q+ = 00, 01, 10, 11:   SR: 0X, 10, 01, X0   JK: 0X, 1X, X1, X0   D = Q+   T = Q xor Q+.   Don't-cares: SR 2, JK 4, D 0, T 0 (6 in all).
CONVERSIONS  SR from JK: J = S, K = R;  from D: D = S + R'Q;  from T: T = S Q' + R Q.     D from SR: S = D, R = D';  from JK: J = D, K = D';  from T: T = D xor Q.
             T from SR: S = T Q', R = T Q;  from JK: J = K = T;  from D: D = T xor Q.     JK from SR: S = J Q', R = K Q;  from D: D = J Q' + K' Q;  from T: T = J Q' + K Q.
RACE-AROUND  Level-triggered, J = K = 1 (T = 1, D = Q'): toggles = floor(t_W / t_pd); odd: Q complemented.  No race if t_W < t_pd.  Cures: master-slave, edge triggering.
MASTER-SLAVE Two latches, opposite enables, never both open.  D: Q = D just before the rising edge.  JK: pulse-triggered, output after the falling edge (once per clock for
             J = K = 1), J and K must be stable while the clock is high; 'ones catching'.   Edge-triggered JK: D flip-flop with D = J Q' + K' Q.
ASYNC        PRE' = 0: Q = 1; CLR' = 0: Q = 0 (they beat the clock); both 0: Q = Q' = 1 (invalid).   74'74: H H up D -> Q = D;  H H L -> hold.   74'112: negative edge.
```

### H. Timing analysis (Day 8)

```
GATE DELAY    Measured from the 50 % point of the input to the 50 % point of the output.  t_pLH: output rises, t_pHL: output falls.  Data-sheet t_pd = max(t_pLH, t_pHL).
CHAIN         n inverters, input rising = ceil(n/2) t_pHL + floor(n/2) t_pLH; input falling = the mirror.  Even n: equal.  (t_pLH 2, t_pHL 3: 5 inverters 13 / 12 ns, 4 inverters 10 / 10.)
BLOCK         t_cd = shortest path (the output cannot change before), t_pd = longest path (the output is final after); uncertainty window t_pd - t_cd.   y = (a xor b) c, XOR 4, AND 2: 2 and 6.
ARRIVAL       arrival at a gate output = latest input arrival + gate delay.   slack = required - arrival (negative: setup violation).   The critical path starts at the LATE input.
FALSE PATH    A transition passes AND if the other input is 1, OR if it is 0, XOR always, MUX if the select picks it.  Contradictory requirements (T = 0 and T = 1): false.  2021 Q31: 8 ns drawn, 6 ns real.
LOOPS         Loop delay D with an odd number of inversions: period 2D, f = 1/(2D).  Ring of n gates: 2 n t.  NAND pair: settles after 2 gate delays (2023 Q34: 2 ns).  2024 Q41: 10 ns -> 50 MHz.
FLIP-FLOP     t_cq (clock to Q; max for setup, min for hold), t_su before the edge, t_h after.  Aperture = t_su + t_h, an OPEN window.  t_w = minimum clock pulse width.  Data-sheet f_clock = 1/(2 t_w).
SETUP         T >= t_cq,max(launch) + t_logic,max + t_su(capture) - delta.      f_max = 1/T_min.      Several paths: the largest.      A feedback path: the same flip-flop at both ends.
HOLD          t_cq,min(launch) + t_logic,min >= t_h(capture) + delta   i.e.   delta <= t_cq,min + t_logic,min - t_h.      No T: a slower clock does NOT cure hold.      Hold slack = left - right.
SKEW          delta = capture clock - launch clock.  delta > 0 (capture late): helps setup, hurts hold.  delta < 0: hurts setup, helps hold.  Zero skew: T >= t_su + t_h.
PIPELINE      k equal stages: T = t_cq + L/k + t_su, throughput 1/T, latency k T, speed-up < k and < (L + overhead)/overhead.   n flip-flops in series: throughput = f_clk, latency = n / f_clk.
```

### I. Counters and shift registers (Day 9)

```
MODULUS       MOD-N: n = ceil(log2 N) flip-flops, states 0 .. N-1, f_out = f / N.  Counting from 0 TO M is M+1 states (0 to 64: 65 states, 7 flip-flops).
RIPPLE        Stage i runs at f / 2^(i+1), duty 50 %.  UP: falling-edge FFs clocked from Q, or rising-edge FFs from Q'.  DOWN: falling-edge from Q', or rising-edge from Q.
MOD-N CLEAR   ASYNC clear: decode N (AND of the 1-bits of N); state N is a glitch of t_dec + t_clr.   SYNC clear or load: decode N-1; state N never appears.
              Same gate on 3 bits, Q2 Q1 = 110: async gives MOD-6, sync gives MOD-7.   Load 2^n - N and count to 2^n - 1 gives N states.
SYNC COUNTER  T0 = 1, Ti = Q0 Q1 ... Q(i-1) up, complements for down, general Ti = AND over j<i of (Qj xor M).   D: Di = Qi xor Ti.   JK: J = K = T.
              Chain: T >= t_cq + (n-2) t_and + t_xor + t_su.   Look-ahead (one wide AND per stage): T >= t_cq + t_and + t_xor + t_su.
EXCITATION    D = Q+.   T = Q xor Q+.   JK: 0 to 0 J=0 K=X, 0 to 1 J=1 K=X, 1 to 0 J=X K=1, 1 to 1 J=X K=0.   Unused states: check where they go.
RING          D0 = Q(n-1): n states, f/n, duty 1/n, one-hot, no decoding gate, NOT self-starting (2^n - n unused states).  Self-starting: D0 = NOR(Q0 .. Q(n-2)).
JOHNSON       D0 = Q(n-1)': 2n states, f/2n, duty 50 %, one bit changes per clock, 2-input AND decodes any state, NOT self-starting for n >= 3 (clear it).  n = 2: all 4 states used.
LFSR          Q(n-1) <- XOR of the taps, shift right, output Q0.  Polynomial x^n + sum of x^t.  Maximal (primitive): period 2^n - 1, 2^(n-1) ones, 2^(n-1) - 1 zeros,
              2^(n-1) runs, longest run n ones and n-1 zeros.  XOR: lock-up 00..0.  XNOR: lock-up 11..1.  Maximal tap sets, n = 2..8: 1, 2, 2, 6, 6, 18, 16.
ROUTINE       Next-state equations from the drawing, iterate from the stated state, find the cycle and the unused states, divide the clock by the cycle length, read the output just AFTER the edge.
```

### J. Finite state machines (Day 10)

```
MODEL        Moore: z = f(s).  Mealy: z = f(s, x).  Next state s+ = d(s, x), loaded at the clock edge ending the cycle.  Cycle t: state s_t, input x_t.
SIZE         Binary: ceil(log2 N) flip-flops, 2^k - N unused codes.  One-hot: N flip-flops, 2^N - N unused codes.   N = 5: 3 binary, 5 one-hot.
DETECTOR     n-bit pattern: Mealy n states (minimal), Moore n + 1.  S_k = longest prefix of the pattern that is a suffix of the input.  Fall back to the longest such prefix.
             Overlapping: after a match go to the border state (longest proper prefix that is also a suffix); non-overlapping: S0.   Borders: 101 1, 1101 1, 01010 3, 11011 2.
ANALYSIS     Equations -> characteristic equation for every (state, input) -> table -> diagram -> run an input -> merge states that behave alike.
SYNTHESIS    Words -> diagram -> table -> reduce -> assign codes -> excitation -> minimise with don't-cares -> circuit -> CHECK THE UNUSED ROWS.
REDUCTION    Equal rows => equivalent (not conversely).  Moore: split by outputs, then split blocks whose members go to different blocks, until nothing changes.
LOCK-UP      An unused code that no input leaves (and that other unused codes may enter).  After minimising with don't-cares evaluate the unused rows; remedy: write them (to the reset state, output 0).
CLASSIC      Serial adder (LSB first): D = A B + A Q + B Q, Z = A xor B xor Q.   2's complementer (LSB first): D = Q + X, Z = X xor Q: copy to the first 1, then invert.
CONVERSION   Mealy -> Moore: states (state, output), at most N x (number of outputs); Moore output = Mealy output one cycle later.
             Moore -> Mealy: destination rule (output one cycle earlier, same states, may reduce); source rule (same cycle, same states).
TIMING       Mealy pulse width = T - x_d + t_cq (x_d >= t_cq; x_d = input delay after the edge; gate delays cancel).  Moore output: a full cycle, t_cq + one gate after the edge.
```

### K. Data converters (Day 11)

```
STEP          A (full scale V_FS): step = V_FS / (2^n - 1), all ones gives V_FS.   B (reference V_R): step = V_R / 2^n, all ones gives V_R (1 - 2^-n).
QUANTISER     Rounding error in -step/2 .. +step/2; truncating error in 0 .. +step.   Noise power = step^2 / 12 (independent of the signal).
SNR           Full-scale sine: SQNR = 6.02 N + 1.76 dB.   Uniform input: 6.02 N.   Smaller signal: minus the dB below full scale.   +6.02 dB per bit.
ENOB          ENOB = (SINAD - 1.76) / 6.02;   SINAD = 10 log10 (signal power / (noise + distortion power)).   Data rate = N f_s.   Alias: abs(f - k f_s) in 0 .. f_s/2.
WEIGHTED DAC  R, 2R, ..., 2^(n-1) R;  V_o = - V_Ref (R_f / R) D / 2^(n-1);  step = V_Ref R_f / (R 2^(n-1));  current from V_Ref proportional to the code.
R-2R VOLTAGE  Only R and 2R;  V_out = V_Ref D / 2^n (unloaded), output resistance R (load R_L gives V_out R_L / (R + R_L)); buffer it.   Resistance to the right of any node: R.
S/H           tau = R_on C;  N-bit accuracy: t = N ln 2 tau;  half an LSB: (N + 1) ln 2 tau;  droop = I_leak / C.
COUNTER ADC   code = ceil(V_a / step), time = code periods, up to 2^n - 1, proportional to the input;  average (2^n - 1) / 2;  error 0 .. +1 step.
SAR ADC       n trials, MSB first, keep a bit if V_DAC <= V_a;  time n T_clk for every input;  result truncates;  one comparator, one DAC.
FLASH ADC     2^n - 1 comparators, 2^n resistors, priority encoder;  one clock period;  fastest;  impractical above about 8 bits.
DUAL SLOPE    T_1 = 2^n T_clk;  N_2 = 2^n V_a / V_ref;  total 2^n (1 + V_a / V_ref) T_clk, from 2^n to 2^(n+1) periods;  independent of R, C, f_clk;  follows V_ref;  rejects mains.
SPEED         flash (1 period) > SAR (n) > counter (up to 2^n - 1) > dual slope (2^n to 2^(n+1)).
```

### L. Memories and computer organization (Day 12)

```
SIZES        n address lines -> 2^n words; capacity 2^n x m bits.  K = 2^10 = 400H, M = 2^20 = 100000H, 64K = 10000H, 256K = 40000H.
             lines = ceil(log2 locations); byte-addressed or word-addressed? read the question.  last = first + size - 1 (subtract the 1 from the start first).
CHIPS        chips = (words wanted / words per chip) x (width wanted / width per chip).  A chip of c lines takes the c LOW CPU lines; the others go to the
             decoder (log2(depth) inputs).  N CPU lines, chip of c lines selected by d lines: window 2^(N-d) addresses, copies 2^(N-c-d); two chips enabled
             by the same address = bus conflict.
ADDRESSING   immediate: operand in the instruction.  direct: EA = field.  indirect: EA = M[field] (2 reads).  register: operand = R.
             register indirect: EA = R.  indexed: EA = field + index register.  base: EA = base register + displacement.
             PC-relative: EA = (address of the NEXT instruction) + offset.  auto-increment: EA = R, then R += size.  auto-decrement: R -= size, then EA = R.
STACK        PUSH: SP <- SP - size, M[SP] <- R.  POP: R <- M[SP], SP <- SP + size.  Last in, first out.
ALU FLAGS    A - B = A + B' + 1: C = 1 means no borrow (A >= B unsigned).  V = carry into the sign bit xor carry out of it.
             Unsigned:  A<B = C',  A<=B = C' + Z,  A>B = C Z',  A>=B = C.     Signed:  A<B = N xor V,  A<=B = Z + (N xor V),  A>B = Z'(N = V),  A>=B = (N = V).
PIPELINE     n instructions, k stages, no stalls: n + k - 1 cycles; speed-up n k / (n + k - 1) < k.  Clock = max(stage delay) + register overhead.
             Not pipelined: sum of the stage delays.  S_max = t_n / t_p.  Throughput 1 / t_p; latency of ONE instruction = k t_p (handbook: "latency" = t_p).
             Hazards: data (forwarding cures all but the load-use bubble = 1), control (penalty = stages before the branch is decided), structural (one memory port).
             CPI = 1 + sum(fraction x probability x bubbles);  time = n x CPI x clock period;  MIPS = f / (CPI x 10^6).
```

### M. Links between the topics

```
GATES ↔ CMOS        one static stage inverts: NAND2, NOR2 4 transistors, AND2 and OR2 6, a static XOR 12.   NAND_n: nMOS n, pMOS 2.   NOR_n: nMOS 1, pMOS 2n.   So NAND is the cheaper universal gate.
K-MAP ↔ HAZARD      a static-1 hazard sits between two adjacent 1s that no loop covers together; the consensus term (an extra loop) removes it.   2:1 multiplexer with D0 = D1 = 1: the term D0 D1.
ADDER ↔ FLAGS       A − B = A + B' + 1;  C = 1 means no borrow (A ≥ B unsigned);  signed A < B is N xor V.   The same carry chain sets the ripple delay: carry out after 2n + 1 unit gates.
MUX ↔ DECODER ↔ ROM any function of n variables = a 2^n:1 multiplexer with its truth table on the data inputs = a decoder and an OR of its minterm lines = a ROM of 2^n words.
LATCH ↔ TIMING      flip-flop = two latches with opposite enables;  setup: T ≥ t_cq + t_logic + t_su − δ;  hold: t_cq,min + t_logic,min ≥ t_h + δ, and there is no T in the hold condition.
COUNTER ↔ FSM       a counter is a state machine with no input; a ring or Johnson counter is a shift register with feedback; an LFSR is a shift register with XOR feedback (lock-up 0…0), XNOR gives 1…1.
COUNTER ↔ CONVERTER counter ADC: up to 2^n − 1 periods;  SAR: n;  dual slope: 2^n to 2^(n+1) and independent of R and C;  flash: one period, 2^n − 1 comparators.
FSM ↔ MEMORY        the next-state and output logic of a machine can be a ROM; a micro-programmed control unit is a control store plus a micro-program counter.
POWER ↔ SPEED       P = α C V² f;  with f proportional to V the power goes as V³ (halve both: one eighth).   The delay t_p = 0.69 R C grows as C_L grows.
SNR ↔ BITS ↔ RATE   SQNR = 6.02 N + 1.76 dB;  bit rate = N f_s;  f_s ≥ 2 f_max.   Round the number of bits UP.
CLOCK ↔ SPEED-UP    clock period = slowest stage + register overhead;  time per instruction = CPI × clock period;  speed-up = old time / new time (not the number of stages).
ADDRESS ↔ CHIP      n lines → 2^n words;  a chip with c lines takes the LOW c CPU lines;  N CPU lines, d of them decoded: copies 2^(N−c−d);  two chips on one address: conflict.
```

---

## 5. Method chooser: which tool for which question

| You see | Do this | Day |
|---|---|---|
| a numeral in a base that is not given, "find the base" | expand every numeral in base `r`, equate, solve; check that every digit is below `r` | 1 |
| a bit pattern and "signed", "2's complement", "sign-magnitude" | decide the system first; in 2's complement the MSB weighs `−2^(n−1)`, and `−x` is invert and add 1 | 1 |
| an addition with "overflow", "carry", "flags" | unsigned overflow is the carry out `C`; signed overflow `V = C_in(MSB) ⊕ C_out(MSB)`; `A − B = A + B' + 1` and `C = 1` means no borrow | 1, 5, 12 |
| "Gray", "BCD", "excess-3", "parity", "IEEE-754" | `g = b ⊕ (b >> 1)`; BCD add: `+0110` when the digit sum is above 9; even parity bit = XOR of the data bits; `(−1)^s · 1.f · 2^(e − bias)` | 1, 5 |
| "simplify", "equivalent expressions", "how many gates" | absorption, consensus, De Morgan; or write every row of the truth table and compare | 2 |
| "only NAND" or "only NOR", "universal" | the gate counts of Day 2 §5 (NAND: XOR 4; NOR: XOR 5, AND 3) | 2 |
| a 4-variable function, "minimum SOP or POS", "essential prime implicant" | K-map: loop the 1s (the 0s for POS), let the don't-cares enlarge loops, take the essential primes first | 3 |
| "hazard", "glitch" | static-1: adjacent 1s with no common loop; add the consensus term | 3, 6 |
| a CMOS circuit with pass transistors or tied gates | an nMOS passes a strong 0 and a weak 1 (`V_G − V_T`); a degraded level that drives a gate adds a second drop | 4 |
| "switching threshold", "noise margin", "width ratio" | `V_M = (V_Tn + r (V_DD − abs(V_Tp))) / (1 + r)` with `r = sqrt(k_p/k_n)`; a wider pMOS raises `V_M` | 4 |
| a static gate drawn as a pull-up or pull-down network | series is AND, parallel is OR, `F = (PDN)'`, and the other network is the dual | 4 |
| "dynamic power", "activity", "scaling the supply" | `P = α C V² f`; with `f` proportional to `V` the power goes as `V³` | 4 |
| an adder or subtractor with extra gates or tied inputs | tabulate `S` and `Cout` for the tied inputs; ripple delay `2n + 1` unit gates; lookahead `G`, `P` | 5 |
| a multiplexer with wired data inputs, or a function to build | truth table against the select lines; Shannon; `(N − 1)/(m − 1)` multiplexers in a tree | 6 |
| "priority encoder", "decoder", "ROM" | index of the highest active input; decoder = minterm generator; ROM = decoder + OR array | 6 |
| a latch or flip-flop circuit, "transparent", "edge" | level or edge? write `Q+` from the characteristic equation; a D latch is transparent while `E = 1` | 7 |
| "frequency of Q", one or two flip-flops in a loop | write the next-state equations and iterate; `J = K = 1` or `D = Q'` divides by 2 | 7, 9 |
| "maximum clock frequency", "setup", "hold", "skew" | `T ≥ t_cq + t_logic + t_su − δ`; hold: `t_cq,min + t_logic,min ≥ t_h + δ` (no `T` in it) | 8 |
| "longest path" through multiplexers or gates | check that every gate on the path can pass the edge; a contradictory path is false | 8 |
| "pipeline", "throughput", "latency" | `T = t_cq + L/k + t_su` for equal stages; latency `k T`; the speed-up stays below `k` | 8, 12 |
| "counter", "MOD-N", "divide by" | `⌈log2 N⌉` flip-flops; an asynchronous clear decodes `N`, a synchronous clear or load decodes `N − 1` | 9 |
| a shift register with feedback, "after k clocks" | iterate from the start state, find the cycle, take `k` modulo the cycle; XOR locks at 0…0, XNOR at 1…1 | 9 |
| "state diagram", "sequence detector", "Mealy", "Moore" | the prefix rule (longest prefix that is a suffix); Mealy `n` states, Moore `n + 1` | 10 |
| "reduce the states", "flip-flops needed" | merge equivalent states; `⌈log2 N⌉` flip-flops; check the unused codes for a lock-up | 10 |
| "DAC output", "step", "resolution" | use the step that the question defines: `V_FS/(2^n − 1)` or `V_R/2^n` | 11 |
| "SNR", "ENOB", "how many bits" | `SQNR = 6.02 N + 1.76` dB; `ENOB = (SINAD − 1.76)/6.02`; round the bits up | 11 |
| "sample and hold", "droop", "acquisition" | `τ = R_on C`; `N`-bit accuracy `t = N ln 2 τ`; droop `= I_leak/C` | 11 |
| "conversion time", "SAR", "flash", "dual slope" | counter ADC up to `2^n − 1` periods, SAR `n`, flash 1, dual slope `2^n` to `2^(n+1)` and independent of `R` and `C` | 11 |
| "address lines", "last address", "capacity" | `2^n` words; last = first + size − 1 (in hexadecimal) | 12 |
| "chip select", "which addresses", "conflict" | write the chip select as a condition on the address lines; window `2^(N−d)`, copies `2^(N−c−d)`; two chips on one address conflict | 12 |
| "addressing mode", "stack pointer", "flags" | the effective-address formulas; PUSH: `SP ← SP − size`, then store; the flags after `A − B` | 12 |
| "CPI", "stalls", "speed-up" | `CPI = 1 + Σ fraction × probability × bubbles`; time = `n × CPI ×` clock period | 12 |

### When a question goes wrong: which earlier day to re-read

A wrong answer is often a gap **one or two days earlier** than the day of the question: a counter question missed because the flip-flop equation was shaky, a converter question missed because binary weights were. Figure 2 shows which earlier days each day leans on. Find the day of the question you missed, read along its row, and re-read the day with a **filled dot** first (the day is not followable without it), then the one with an open dot.

![Figure 2: Which earlier days each day leans on (filled dot: essential, open dot: helpful), with the marks of each day on the right](figures/de13_prerequisites.png)

The dots are my own reading of the twelve notes, not data; the marks on the right are counted from the eight papers.

---

## 6. Exam-hall rules for Digital Electronics

1. **Bits, bases and units first.** Write the number of bits and the base next to every number (`8 bits`, `A9H`, `0.6 ns`, `MHz`). A unit slip costs a NAT mark; a bit-count slip costs an MCQ.
2. **Draw before you compute.** For a circuit in words: draw it. For a circuit in a picture: label every internal node. For a counter or machine: write the state table. For a memory: write the address map in hexadecimal.
3. **Iterate, do not guess.** "Frequency of Q2", "after k clocks", "which sequence": start from the stated state, write out the states, find the cycle, and take `k` modulo the cycle length. Read an output just **after** the clock edge.
4. **Timing: pick the right delay.** The slowest delays go into the setup condition and the fastest into the hold condition; the sign of the skew (capture clock late or early) helps one and hurts the other; a slower clock never cures a hold violation.
5. **Read the definition in the question.** The DAC step (`V_FS/(2^n − 1)` or `V_R/2^n`), "count from 0 to M" (M + 1 states), byte or word addressing, whether the pipeline stalls are counted, whether the signal is a full-scale sine.
6. **Round the right way.** Bits, flip-flops, address lines and buffers are integers, and they round **up**. Do not round an intermediate value; round the last one, to the digits that the question asks for (GATE keys give a range).
7. **Sanity-check every NAT answer** with a limiting case: a counter's modulus is at most `2^n`, a voltage lies between 0 and the supply, a speed-up is below the number of stages, the last address is the start plus the size **minus one**.
8. **Look for the cheap trick:** an input tied to 0 or 1, a multiplexer whose data input is a wire to the output, a gate that cannot pass the edge (a false path), an XOR with a constant.
9. **MCQs carry a penalty:** −⅓ for one mark and −⅔ for two. When two options remain, compute rather than guess. **NAT and MSQ carry no penalty**, so never leave them blank; an MSQ needs the whole set right.
10. **Quick marks first.** A formula-recall question (a `V_M`, a modulus, an address range) takes under a minute; do those before the long circuit and state-machine questions. A two-mark question that does not start working in a minute is probably the wrong method: skip it and come back.

---

## 7. The concept check and the mock test

1. **`DE13_Conceptual_Questions.md`**: 20 mixed questions (8 NAT, 6 MCQ, 6 MSQ) across all twelve days, in a mixed order and with one idea each. Score 17 or more before the mock test.
2. **`DE13_Mock_Test.md`**: 25 questions, 35 marks, 60 minutes, closed book. The topic mix follows §1: converters and counters five marks each, CMOS five, timing four, and the rest spread over the other eight days (its table says where each mark sits).

The mock test has a scoring table and an **error log**. Count the causes of the lost marks; a cause that appears twice or more is your next study target.

---

## 8. Self-test before you leave Digital Electronics

You are ready if you can, **without looking**:

- [ ] write the formula block of §4 from memory for at least three topics (take the three you like least)
- [ ] pick the right method for each row of §5 without reading the "Do this" column
- [ ] solve the 14 cold questions of §3 within 45 minutes
- [ ] score at least 17/20 on the mixed questions and at least 24/35 on the mock test
- [ ] name, for a question that you miss, the earlier day whose dot is filled in figure 2

**What next.** Digital Electronics now has a full set of notes. The repository's other plan, the 20-day plan for Networks, Signals and Control, has notes for Days 1–9 and continues with Day 10 (the Fourier transform and sampling), for which the plan points to the Gate-O-Pedia pages. A revision routine for the digital material: redo your error log after two days; redo the cold list (§3) after a week; retake the whole mock test after two weeks; and copy the formula blocks again from memory about a month before the exam.

---

## 9. Sources

**This note has no new theory.** Its parts are:

- **The map (§1 and §2)** is built by `tools/build_de_pyq_map.py` from `tools/de13_data.py`, which holds the 54 questions with their type, marks, official answer, day, section and a one-line concept. The builder checks the data against the **official answer keys** in `02_Previous_Year_Papers/` and against the twelve day notes: for the 41 questions of 2020 and 2022–2026, the type, marks and key are compared with the **text layer** of the official key by script; the 2019 and 2021 keys are **scanned images with no text layer**, so the 13 questions of those two years were checked by reading the key pages **by eye** and their marks follow the **55-question layout** (Q1–Q25 one mark, Q26–Q55 two marks), which the same script shows to reproduce all 55 marks of the 2020 key. **I cannot re-check those 13 keys automatically.** Every question is also required to be mentioned in the note of its day.
- **What counts as a digital question is my own reading** of the eight papers. The 2022–2026 papers have a text layer and were searched by keyword; the 2019–2021 papers have none (2020 is mostly images), so there I used OCR keyword and question-stem scans **and** viewed page images. That is a sweep, not a proof: a question that is only a figure could still be missing. **A late completeness sweep did find four that the first day notes had missed** (2019 Q40, 2019 Q53, 2022 Q20 and 2024 Q29); they were added to Days 1 and 4, and the totals above (54 questions, 80 marks) include them. The five quantiser and PCM questions of the communications papers are listed separately and not counted, and another reader might classify a borderline question differently, which would move the totals slightly but not the conclusions.
- **The master formula sheet (§4)** is a selection of lines of the twelve day sheets, copied by `tools/de13_sheet.py`; the sources of those formulas are listed at the end of each day note (Gate-O-Pedia pages, Wikipedia extracts, derivations verified in this repository). The lines of §4.M, the method chooser (§5), the rules (§6) and the prerequisite dots (figure 2) are **my own summary and judgement**, built from the twelve notes; the facts in them are the ones stated in those notes.
- **The 20 mixed questions and the 25 mock questions** are **original items**. Their answers were computed by models, searches and simulations in `tools/verify_de13.py` (an exhaustive search for the smallest NOR network of an XOR, the functions of one multiplexer over all 64 connections, a compressor tree tested on all 32768 inputs, a rotator on all 32 shift amounts, a time-step simulation of two latches, a full 65536-address sweep of a memory map, a measured quantiser, a Monte-Carlo pipeline, and state-by-state runs of the counters and machines), and each was also derived by hand; none is taken from a paper, a book or a web page. I chose them so that none repeats a question of the twelve day sets or one of the 54 past-year questions.
- **No web page was read for this day.**

**Limits.** The **classification and the totals depend on my sweep** of the scanned papers (see above). The "cold list" and the mock topic mix are my judgement of what is worth practising, not a prediction of the next paper: eight papers are a small sample, and a topic with few marks so far (arithmetic circuits, latches, Karnaugh maps) can still be asked. The dots of figure 2 are an opinion. The scores in the tables of the question files (17 of 20, 24 of 35) are study targets that I chose, not GATE cut-offs.
