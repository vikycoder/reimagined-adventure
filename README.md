# GATE 2027 – Electronics & Communication Engineering (EC)

Study material for GATE 2027 EC (organising institute: IIT Madras).

## Folder layout

```
00_Syllabus/                 Official GATE 2027 EC syllabus
01_Notes/                    Short notes for revision (all subjects)
02_Previous_Year_Papers/
    <year>/                  One folder per exam year (2019–2026)
        GATE<year>_EC_QuestionPaper.pdf
        GATE<year>_EC_AnswerKey.pdf
03_Study_Plans/              Day-by-day study plans
04_Concept_Notes/            Conceptual notes with worked examples, one folder per subject
    tools/                   check_question_file.py, check_tables.py (structure checks), fig_helpers.py, ctl_draw.py (block-diagram and signal-flow-graph drawing)
    01_Network_Theory/       Days 1–6: a note and a 20-question set per day, plus a Day 6 mock test
        figures/             Circuit diagrams and plots used in the notes
        tools/               verify_dayNN.py re-check every number; make_figures_*.py redraw the figures
    02_Signals_and_Systems/  Days 7–13 so far: a note and a 20-question set per day, plus a Day 13 timed set of real Signals questions
        figures/
        tools/               verify_day07.py … verify_day13.py, signals_lib.py (system-property tester), make_timed_set_day13.py
    04_Control_Systems/      Days 14–19 so far: a note and a 20-question set per day
        figures/
        tools/               verify_day14.py, verify_day15.py, verify_day16.py, verify_day17.py, verify_day18.py, verify_day19.py …, vtools.py (the checks shared from Day 15 on: past-year table and question file against the official keys), control_lib.py (block-diagram algebra, signal-flow graphs and Mason's formula checked against a nodal solver; step, impulse and ramp responses and step-response measurements; the Routh array in exact arithmetic with the special cases, and the steady-state error of any loop by simulation; the root locus: closed-loop poles by root finding, the real axis, asymptotes and centroid, break points, angles of departure and arrival and imaginary-axis crossings, all checked on random loops; the frequency response: the response to a sinusoid, exact Bode curves, gain and phase crossovers and margins, the Nyquist contour with its indentations and the winding number of its image, checked against the closed-loop roots on thousands of random loops; state space: the canonical forms, the transition matrix by five routes, the solution of the state equation and the Kalman, Hautus and Gramian tests in exact arithmetic, lead, lag and PID design checks), make_figures_day14.py, make_figures_day15.py, make_figures_day16.py, make_figures_day17.py, make_figures_day18.py, make_figures_day19.py
    03_Digital_Electronics/  Days 1–13: a note and a 20-question set per day, plus a Day 13 revision note and mock test
        pdf/                 the two ready-to-read PDFs (all notes; all question sets with the answers open)
        figures/
        tools/               verify_de01.py … verify_de13.py re-check every number; make_figures_de*.py redraw the figures;
                             shared libraries (digital_lib.py, cmos_lib.py, …); build_de_pyq_map.py, de13_*.py (the map of past questions);
                             build_de_pdfs.py + print_pdf.js (rebuild the two PDFs)
    05_Engineering_Mathematics/  Section 1 of the syllabus, in progress (13-day plan): pdf/, figures/, tools/ (vtools.py, math_pyq_data.py: the 73 mathematics questions of 2019–2026 with official keys, check_math_pyq_data.py)
```

## Contents

| Folder | File | Notes |
|---|---|---|
| `00_Syllabus` | `GATE2027_EC_Syllabus.pdf` | Official syllabus, IIT Madras |
| `01_Notes` | `GateOPedia_EC_ShortNotes_PW_2022.pdf` | Physics Wallah Gate-O-Pedia, 751 pages, 2022 edition. Some newer syllabus topics are missing (Smith chart, optical fibres, antenna arrays, IIR filter design, group/phase delay, Miller compensation, SRAM/DRAM, setup/hold time, superheterodyne receiver, regression) |
| `02_Previous_Year_Papers/2019` | Question paper + answer key | IIT Madras. Official key is included in the PDF from the GATE archive. Both PDFs are scanned images |
| `02_Previous_Year_Papers/2020` | Question paper + answer key | IIT Delhi. Split from the archive PDF. Mostly images |
| `02_Previous_Year_Papers/2021` | Question paper + answer key | Organised by IIT Bombay. Both PDFs are scanned images |
| `02_Previous_Year_Papers/2022` | Question paper + answer key | IIT Kharagpur |
| `02_Previous_Year_Papers/2023` | Question paper + answer key | IIT Kanpur |
| `02_Previous_Year_Papers/2024` | Question paper + final answer key | IISc Bengaluru |
| `02_Previous_Year_Papers/2025` | Question paper + answer key | IIT Roorkee |
| `02_Previous_Year_Papers/2026` | Question paper + answer key | IIT Guwahati |
| `03_Study_Plans` | `20_Day_Plan_Networks_Signals_Control.md` | 20-day plan with notes page numbers, daily checklists and links to the concept notes below |
| `03_Study_Plans` | `Digital_Electronics_13_Day_Plan.md` | 13-day plan for the whole of Section 5 (Digital Circuits) with notes page numbers and links to the Digital concept notes below |
| `03_Study_Plans` | `Engineering_Mathematics_13_Day_Plan.md` | 13-day plan for the whole of Section 1 (Engineering Mathematics) with notes page numbers; the concept notes are being written, one day at a time |

## Concept notes: Networks, Signals and Control (Days 1–19 so far)

Each day has a **note** (concepts, worked examples, solved past-year questions with the official answers, practice problems, a list of the mistakes that cost marks, a one-page formula sheet, a self-test and a sources section) and a set of **20 GATE-style conceptual questions** (MCQ, MSQ and NAT, each testing one idea, with an answer key and full solutions). Start each day with the note, then take the question set.

| Day | Note | 20 questions | What it covers |
|---|---|---|---|
| 1 | [`Day01_Circuit_Analysis_Fundamentals.md`](04_Concept_Notes/01_Network_Theory/Day01_Circuit_Analysis_Fundamentals.md) | [`Day01_Conceptual_Questions.md`](04_Concept_Notes/01_Network_Theory/Day01_Conceptual_Questions.md) | KCL/KVL, nodal, mesh, supernode/supermesh, dependent sources, source transformation, star–delta |
| 2 | [`Day02_Network_Theorems.md`](04_Concept_Notes/01_Network_Theory/Day02_Network_Theorems.md) | [`Day02_Conceptual_Questions.md`](04_Concept_Notes/01_Network_Theory/Day02_Conceptual_Questions.md) | Superposition, Thevenin, Norton (with dependent sources), Millman, maximum power transfer, reciprocity |
| 3 | [`Day03_Transient_Analysis.md`](04_Concept_Notes/01_Network_Theory/Day03_Transient_Analysis.md) | [`Day03_Conceptual_Questions.md`](04_Concept_Notes/01_Network_Theory/Day03_Conceptual_Questions.md) | Initial and final conditions, RC, RL and RLC circuits, state equations, Laplace-domain analysis |
| 4 | [`Day04_Sinusoidal_Steady_State_and_Resonance.md`](04_Concept_Notes/01_Network_Theory/Day04_Sinusoidal_Steady_State_and_Resonance.md) | [`Day04_Conceptual_Questions.md`](04_Concept_Notes/01_Network_Theory/Day04_Conceptual_Questions.md) | Phasors, complex power, power-factor correction, AC maximum power, series and parallel resonance, the tank circuit |
| 5 | [`Day05_Two_Port_Networks.md`](04_Concept_Notes/01_Network_Theory/Day05_Two_Port_Networks.md) | [`Day05_Conceptual_Questions.md`](04_Concept_Notes/01_Network_Theory/Day05_Conceptual_Questions.md) | Z, Y, h, g and ABCD parameters, conversions, interconnections, terminated two-ports. **Coupled inductors and the ideal transformer are not in the GATE 2027 syllabus**; they are kept in a short optional section |
| 6 | [`Day06_Networks_Revision.md`](04_Concept_Notes/01_Network_Theory/Day06_Networks_Revision.md) | [`Day06_Conceptual_Questions.md`](04_Concept_Notes/01_Network_Theory/Day06_Conceptual_Questions.md) | Map of all 43 Networks questions of 2019–2026, master formula sheet, method chooser, 20 mixed questions, and a timed 25-question mock test: [`Day06_Mock_Test.md`](04_Concept_Notes/01_Network_Theory/Day06_Mock_Test.md) |
| 7 | [`Day07_Signals_and_System_Properties.md`](04_Concept_Notes/02_Signals_and_Systems/Day07_Signals_and_System_Properties.md) | [`Day07_Conceptual_Questions.md`](04_Concept_Notes/02_Signals_and_Systems/Day07_Conceptual_Questions.md) | Periodicity, even/odd, energy and power, step/impulse, time-axis operations, system properties (memory, causality, linearity, time invariance, stability) |
| 8 | [`Day08_Convolution_and_LTI_Systems.md`](04_Concept_Notes/02_Signals_and_Systems/Day08_Convolution_and_LTI_Systems.md) | [`Day08_Conceptual_Questions.md`](04_Concept_Notes/02_Signals_and_Systems/Day08_Conceptual_Questions.md) | Convolution (DT and CT), its properties, step response, causality and BIBO stability from h, cascade and parallel, which interconnections are LTI, frequency response |
| 9 | [`Day09_Fourier_Series.md`](04_Concept_Notes/02_Signals_and_Systems/Day09_Fourier_Series.md) | [`Day09_Conceptual_Questions.md`](04_Concept_Notes/02_Signals_and_Systems/Day09_Conceptual_Questions.md) | Continuous-time Fourier series: orthogonality, forms, standard waveforms, symmetry, properties, Parseval, Gibbs, periodic input to an LTI system, spectrum types |
| 10 | [`Day10_Fourier_Transform_and_Sampling.md`](04_Concept_Notes/02_Signals_and_Systems/Day10_Fourier_Transform_and_Sampling.md) | [`Day10_Conceptual_Questions.md`](04_Concept_Notes/02_Signals_and_Systems/Day10_Conceptual_Questions.md) | The Fourier transform and its standard pairs, properties, symmetry, energy and Parseval, distortion-free transmission and group delay, modulation, bandwidth of sums and products, impulse-train sampling, aliasing, ideal and zero-order-hold reconstruction, band-pass sampling |
| 11 | [`Day11_Laplace_Transform.md`](04_Concept_Notes/02_Signals_and_Systems/Day11_Laplace_Transform.md) | [`Day11_Conceptual_Questions.md`](04_Concept_Notes/02_Signals_and_Systems/Day11_Conceptual_Questions.md) | The Laplace transform (bilateral and unilateral), the region of convergence, pairs and properties, inverse transforms, initial- and final-value theorems, `H(s)` and initial conditions, poles, zeros, causality and stability, minimum-phase and all-pass systems, frequency response, phase delay and group delay |
| 12 | [`Day12_Z_Transform_and_DTFT.md`](04_Concept_Notes/02_Signals_and_Systems/Day12_Z_Transform_and_DTFT.md) | [`Day12_Conceptual_Questions.md`](04_Concept_Notes/02_Signals_and_Systems/Day12_Conceptual_Questions.md) | The z-transform and its region of convergence (a ring), pairs and properties, inverse transforms, initial- and final-value theorems, `H(z)`, causality and stability (the unit circle, the second-order triangle), the unilateral transform and initial conditions, the DTFT (existence, pairs, properties, Parseval), frequency response from the pole-zero plot, all-pass, minimum-phase and linear-phase systems, periodicity of discrete-time sinusoids |
| 13 | [`Day13_DFT_FFT_and_Filter_Design.md`](04_Concept_Notes/02_Signals_and_Systems/Day13_DFT_FFT_and_Filter_Design.md) | [`Day13_Conceptual_Questions.md`](04_Concept_Notes/02_Signals_and_Systems/Day13_Conceptual_Questions.md) | The N-point DFT (matrix, bins, properties, the DFT of the DFT), circular against linear convolution and block convolution, resolution, zero-padding, leakage and windows, the FFT (radix-2 decimation in time and in frequency, operation counts, bit reversal, the six-point graph), FIR filters (the four linear-phase types), the window method, IIR design (Butterworth, impulse invariance, the bilinear transform and pre-warping). **Not in the handbook: the FIR and IIR design sections are built and numerically checked here.** Also a timed set of 24 real Signals questions from Days 7–13 (41 marks, 75 minutes): [`Day13_Timed_Signals_PYQ_Set.md`](04_Concept_Notes/02_Signals_and_Systems/Day13_Timed_Signals_PYQ_Set.md) |
| 14 | [`Day14_Transfer_Functions_Block_Diagrams_and_SFG.md`](04_Concept_Notes/04_Control_Systems/Day14_Transfer_Functions_Block_Diagrams_and_SFG.md) | [`Day14_Conceptual_Questions.md`](04_Concept_Notes/04_Control_Systems/Day14_Conceptual_Questions.md) | Control Systems I: the components of a control loop, open against closed loop and the feedback principle, the transfer function (zero initial conditions, poles and zeros, the force–voltage and force–current analogies, the armature-controlled DC motor), block-diagram algebra (series, parallel, positive and negative feedback, moving summers and take-off points, the loading caveat), disturbances and MIMO, what feedback does (sensitivity, the gain–bandwidth trade, rate feedback), signal-flow graphs and Mason's gain formula with its special cases. **All 5 past questions on these tools (8 marks: 2019 Q32, 2021 Q13, 2023 Q42, 2025 Q56, 2026 Q19) are solved with the official answers.** The handbook's rule that a unity self-loop on an intermediate node "can be ignored" is flagged as a convention, not mathematics |
| 15 | [`Day15_Time_Response_of_First_and_Second_Order_Systems.md`](04_Concept_Notes/04_Control_Systems/Day15_Time_Response_of_First_and_Second_Order_Systems.md) | [`Day15_Conceptual_Questions.md`](04_Concept_Notes/04_Control_Systems/Day15_Conceptual_Questions.md) | Control Systems II: the test signals and the pole ↔ mode map, first-order systems (time constant, rise, delay and settling time, the ramp lag, how feedback changes the time constant), the standard second-order system (`ζ`, `ω_n`, pole geometry in the s-plane, the damping cases), the step-response specifications (peak time, overshoot, rise time, settling time, decay ratio) and how to read `ζ` and `ω_n` off a plot, the critically damped, overdamped and undamped cases, the impulse and ramp responses, the effect of gain, rate feedback and PD control, the effect of a zero or an extra pole, the dominant-pole rule, and stability of a second-order polynomial. **All 3 past questions on these tools (6 marks: 2019 Q31, 2022 Q50, 2025 Q36) are solved with the official answers.** For 2019 Q31 the key (B) is a scanned image read by eye, and the exact time (4.52 s) is not one of the options, so the official answer is the nearest option (4.50). The handbook's rise-time conventions and its impulse-response extrema are flagged where they differ from what the formulas mean |
| 16 | [`Day16_Steady_State_Error_and_Routh_Hurwitz_Stability.md`](04_Concept_Notes/04_Control_Systems/Day16_Steady_State_Error_and_Routh_Hurwitz_Stability.md) | [`Day16_Conceptual_Questions.md`](04_Concept_Notes/04_Control_Systems/Day16_Conceptual_Questions.md) | Control Systems III: the error `e = r − c` and the final-value theorem (and when it fails), system type, the error constants `K_p`, `K_v`, `K_a` and the type table (a combined input, the effect of a zero), non-unity feedback (which error: `r − c`, `r − Hc`, or `r/H(0) − c`), the error caused by a disturbance (where the integrator must sit), stability (poles and modes, BIBO against marginal stability, the coefficient conditions), the Routh array and the order-2, 3 and 4 rules, the two special cases (a zero first element with `ε`, and a row of zeros with the auxiliary polynomial), gain ranges, the marginal gain and its oscillation frequency, conditional stability, relative stability by shifting the axis, and where Routh stops (a delay, and the limits of the `ε` rule, measured on 12,000 polynomials). **Not in the handbook: the `ε` rule's failure when the polynomial has axis roots and no zero row, the reversed-polynomial check, and the measured corpus.** |
| 17 | [`Day17_Root_Locus.md`](04_Concept_Notes/04_Control_Systems/Day17_Root_Locus.md) | [`Day17_Conceptual_Questions.md`](04_Concept_Notes/04_Control_Systems/Day17_Conceptual_Questions.md) | Control Systems IV: the closed-loop poles as the gain moves (`1 + K F(s) = 0` with `F` monic, the monic gain against the DC gain, the closed-loop zeros that do not move), the angle and magnitude conditions and which locus is which (direct and complementary, the feedback-sign table), the branches, the real-axis rule, the asymptotes and the centroid, break-away and break-in points (`D N′ − D′ N = 0`, keeping only the roots on the locus, maximum and minimum of `K`), the circle law and the handbook's five circles, the angles of departure and arrival (and at a multiple pole), the `jω` crossing by Routh, the gain at a point, a given damping ratio, the effect of an added pole or zero, a locus in a parameter other than the gain, the complementary locus and positive feedback, conditional stability. **All 5 past questions on the root locus (8 marks: 2020 Q40, 2022 Q22, 2024 Q38, 2025 Q26, 2026 Q40)**, three of them solved by matching the characteristic polynomial or by one angle test. **Not in the handbook: the rule that the closed-loop poles keep a constant sum, the circle law, the departure angles at a multiple pole and the full complementary-locus rules; two of the handbook's five circle results (p. 4.44, items 1 and 5) are misprinted and are corrected here.** |
| 18 | [`Day18_Frequency_Response_Bode_and_Nyquist.md`](04_Concept_Notes/04_Control_Systems/Day18_Frequency_Response_Bode_and_Nyquist.md) | [`Day18_Conceptual_Questions.md`](04_Concept_Notes/04_Control_Systems/Day18_Conceptual_Questions.md) | Control Systems V: the steady-state response to a sinusoid and the frequency response, Bode plots (decibels, decades and octaves, the building blocks and how good the straight lines are, the procedure, the initial line and the error constants, reading a transfer function off a plot), the second-order factor (resonant peak and frequency, bandwidth, the link between `ζ`, `M_r` and the phase margin), minimum-phase, non-minimum-phase, all-pass and delay, the polar plot (start and end, the type-1 asymptote), the principle of the argument and the Nyquist criterion (the contour piece by piece, indentations, poles on the imaginary axis, open-loop unstable loops), gain, phase and delay margin, the sign rule and when it fails (conditional stability). **All 9 past questions on the frequency response (11 marks: 2019 Q6, 2020 Q11, 2021 Q14, 2022 Q21, 2022 Q42, 2023 Q25, 2023 Q57, 2024 Q12, 2025 Q16)**, solved; the official key of 2021 Q14 (D) follows only if every arrow of the figure is read reversed (§10 of the note). **Not in the handbook pages (text search of pp. 4.46 – 4.67): the `ζ ↔ PM` link, the crossing-count shortcut and the tests of the sign rule; the handbook's misprints and errors on these pages (including a Type B row of its sign table that did not hold on the two loops tested) are listed and corrected in §15.** |
| 19 | [`Day19_State_Space_Compensators_and_PID.md`](04_Concept_Notes/04_Control_Systems/Day19_State_Space_Compensators_and_PID.md) | [`Day19_Conceptual_Questions.md`](04_Concept_Notes/04_Control_Systems/Day19_Conceptual_Questions.md) | Control Systems VI: the state model `ẋ = Ax + Bu`, `y = Cx + Du` (states of a circuit, order), the controllable, observable, diagonal and Jordan forms of a transfer function and the signal-flow graph of the canonical form, `T(s) = C(sI − A)⁻¹B + D` (the `2 × 2` shortcut, poles against eigenvalues, similarity transformations), the state-transition matrix (five ways to find it, its properties), the solution of the state equation (zero-input and zero-state parts, the modal form, stability from the eigenvalues, BIBO against internal stability), controllability and observability (Kalman, Hautus and Gramian tests, Gilbert's diagonal test and where it fails, Jordan blocks, pole–zero cancellation and minimal realisations, state feedback and Ackermann's formula), the lead, lag and lag–lead compensators (the networks, maximum phase, a worked design of each on a Bode plot) and the P, I, D, PI, PD and PID controllers, and the mass–spring–damper with its two electrical analogies. **All 7 past questions on state space (13 marks: 2019 Q33, 2021 Q33, 2023 Q43, 2024 Q53, 2025 Q53, 2026 Q11, 2026 Q41)** are solved with the official answers (the 2019 and 2021 papers and keys are scans, read by eye). **No past question on lead, lag or PID turned up in 2019 – 2026.** **The handbook's misprints and errors on pp. 4.68 – 4.81 (for example a controllable canonical form with `B = 0`, a "Jordan block" printed as a diagonal matrix, a controllability test that compares with the rank of `A`, and an inconsistent lead formula) are listed and corrected in §15.** |

Day 20 (the combined test) has **no concept note yet**; the plan points to the Gate-O-Pedia pages and the earlier notes for it.

## Concept notes: Digital Electronics (Days 1–13)

The 13-day plan is [`03_Study_Plans/Digital_Electronics_13_Day_Plan.md`](03_Study_Plans/Digital_Electronics_13_Day_Plan.md). Every day has the same two files as above (a note and a set of 20 conceptual questions), and **all 54 digital questions of 2019–2026 (80 marks) are solved in the notes with the official answers**. Day 13 adds a revision note (the map of all 54 questions, a cold re-solve list, a master formula sheet, a method chooser, exam-hall rules) and a **timed mock test** (25 questions, 35 marks, 60 minutes).

**Two PDFs** of the whole Digital course are in [`04_Concept_Notes/03_Digital_Electronics/pdf/`](04_Concept_Notes/03_Digital_Electronics/pdf/): [`DE_Concept_Notes_Day01-13.pdf`](04_Concept_Notes/03_Digital_Electronics/pdf/DE_Concept_Notes_Day01-13.pdf) (the 13 notes with all their figures, a contents page and bookmarks) and [`DE_Conceptual_Questions_Day01-13.pdf`](04_Concept_Notes/03_Digital_Electronics/pdf/DE_Conceptual_Questions_Day01-13.pdf) (the 13 sets of 20 questions and the mock test; **the answer keys and all solutions are printed open**, so cover them while you work). They are built from the markdown files by `python3 04_Concept_Notes/03_Digital_Electronics/tools/build_de_pdfs.py` (needs `pandoc`, Node with Playwright, `pdftotext`, Pillow, NumPy and pypdf); rebuild them after you edit a note.

| Day | Note | 20 questions | What it covers |
|---|---|---|---|
| 1 | [`DE01_Number_Systems_and_Codes.md`](04_Concept_Notes/03_Digital_Electronics/DE01_Number_Systems_and_Codes.md) | [`DE01_Conceptual_Questions.md`](04_Concept_Notes/03_Digital_Electronics/DE01_Conceptual_Questions.md) | Positional systems and base conversion, unsigned ranges, sign-magnitude, 1's and 2's complement, excess-K, carry against overflow, BCD, excess-3, Gray code, parity, fixed-point and IEEE-754 |
| 2 | [`DE02_Boolean_Algebra_and_Logic_Gates.md`](04_Concept_Notes/03_Digital_Electronics/DE02_Boolean_Algebra_and_Logic_Gates.md) | [`DE02_Conceptual_Questions.md`](04_Concept_Notes/03_Digital_Electronics/DE02_Conceptual_Questions.md) | Gates and the 16 two-input functions, Boolean laws, De Morgan, absorption, consensus, canonical SOP and POS, universal gates and functional completeness, XOR and parity |
| 3 | [`DE03_Karnaugh_Maps_and_Minimization.md`](04_Concept_Notes/03_Digital_Electronics/DE03_Karnaugh_Maps_and_Minimization.md) | [`DE03_Conceptual_Questions.md`](04_Concept_Notes/03_Digital_Electronics/DE03_Conceptual_Questions.md) | K-maps up to five variables, prime and essential prime implicants, minimal SOP and POS, don't-cares, Quine–McCluskey and Petrick, static hazards |
| 4 | [`DE04_Static_CMOS_Logic.md`](04_Concept_Notes/03_Digital_Electronics/DE04_Static_CMOS_Logic.md) | [`DE04_Conceptual_Questions.md`](04_Concept_Notes/03_Digital_Electronics/DE04_Conceptual_Questions.md) | The MOSFET as a switch, the CMOS inverter and noise margins, pull-up and pull-down networks (NAND, NOR, AOI, OAI), pass transistors and transmission gates, tri-state outputs, delay and power |
| 5 | [`DE05_Arithmetic_Circuits_and_Code_Converters.md`](04_Concept_Notes/03_Digital_Electronics/DE05_Arithmetic_Circuits_and_Code_Converters.md) | [`DE05_Conceptual_Questions.md`](04_Concept_Notes/03_Digital_Electronics/DE05_Conceptual_Questions.md) | Half and full adders and subtractors, ripple and carry-lookahead adders, the adder-subtractor and the flags, BCD adders, comparators, multipliers, code converters, parity circuits |
| 6 | [`DE06_Multiplexers_Decoders_and_Encoders.md`](04_Concept_Notes/03_Digital_Electronics/DE06_Multiplexers_Decoders_and_Encoders.md) | [`DE06_Conceptual_Questions.md`](04_Concept_Notes/03_Digital_Electronics/DE06_Conceptual_Questions.md) | Multiplexers, decoders, encoders and priority encoders, functions built from multiplexers and decoders, ROM, PLA and PAL |
| 7 | [`DE07_Latches_and_Flip_Flops.md`](04_Concept_Notes/03_Digital_Electronics/DE07_Latches_and_Flip_Flops.md) | [`DE07_Conceptual_Questions.md`](04_Concept_Notes/03_Digital_Electronics/DE07_Conceptual_Questions.md) | SR, D, JK and T latches and flip-flops, characteristic and excitation tables, conversions, race-around, master–slave, edge-triggered D, asynchronous preset and clear |
| 8 | [`DE08_Timing_Analysis.md`](04_Concept_Notes/03_Digital_Electronics/DE08_Timing_Analysis.md) | [`DE08_Conceptual_Questions.md`](04_Concept_Notes/03_Digital_Electronics/DE08_Conceptual_Questions.md) | Propagation and contamination delay, critical and false paths, setup, hold and skew, maximum clock frequency, pipelining, metastability |
| 9 | [`DE09_Counters_and_Shift_Registers.md`](04_Concept_Notes/03_Digital_Electronics/DE09_Counters_and_Shift_Registers.md) | [`DE09_Conceptual_Questions.md`](04_Concept_Notes/03_Digital_Electronics/DE09_Conceptual_Questions.md) | Ripple and synchronous counters, MOD-N, up/down, ring and Johnson counters, shift registers, LFSRs |
| 10 | [`DE10_Finite_State_Machines.md`](04_Concept_Notes/03_Digital_Electronics/DE10_Finite_State_Machines.md) | [`DE10_Conceptual_Questions.md`](04_Concept_Notes/03_Digital_Electronics/DE10_Conceptual_Questions.md) | Moore and Mealy machines, state diagrams and tables, analysis, sequence detectors, synthesis, state reduction and assignment, unused states |
| 11 | [`DE11_Data_Converters.md`](04_Concept_Notes/03_Digital_Electronics/DE11_Data_Converters.md) | [`DE11_Conceptual_Questions.md`](04_Concept_Notes/03_Digital_Electronics/DE11_Conceptual_Questions.md) | Resolution and the two step conventions, quantisation noise, SNR and ENOB, weighted-resistor and R-2R DACs, sample-and-hold, counter, successive-approximation, flash and dual-slope ADCs |
| 12 | [`DE12_Memories_and_Computer_Organization.md`](04_Concept_Notes/03_Digital_Electronics/DE12_Memories_and_Computer_Organization.md) | [`DE12_Conceptual_Questions.md`](04_Concept_Notes/03_Digital_Electronics/DE12_Conceptual_Questions.md) | Memory sizes and address decoding, chip expansion and memory maps, ROM, SRAM and DRAM, instruction formats and addressing modes, the stack, ALU flags, data path, control unit, pipelining and CPI |
| 13 | [`DE13_Digital_Revision.md`](04_Concept_Notes/03_Digital_Electronics/DE13_Digital_Revision.md) | [`DE13_Conceptual_Questions.md`](04_Concept_Notes/03_Digital_Electronics/DE13_Conceptual_Questions.md) | Map of all 54 digital questions of 2019–2026, a cold re-solve list, master formula sheet, method chooser, exam-hall rules, 20 mixed questions, and a timed 25-question mock test: [`DE13_Mock_Test.md`](04_Concept_Notes/03_Digital_Electronics/DE13_Mock_Test.md) |

## How the concept notes are checked

- **Numbers.** Every number in a note is re-derived by a script, `tools/verify_dayNN.py` in the subject folder: circuits by a solver (`mna.py`), signals and systems by numerical integration, FFT-based coefficients and a numerical system-property tester (`signals_lib.py`). The past-year answers in the notes are checked against the official keys.
  For Digital Electronics the scripts are `tools/verify_de01.py … verify_de13.py` in `03_Digital_Electronics`: truth-table enumeration and exhaustive searches over circuits, a Quine–McCluskey minimiser, state-by-state simulation of flip-flops, counters and state machines, a MOSFET current model, quantiser and converter models, and sweeps of whole address maps. `tools/build_de_pyq_map.py` compares the 54 digital past-year questions with the official answer keys and with the twelve day notes, and `verify_de13.py` also rebuilds the tables and the master formula sheet of the Day 13 note from the day notes and checks them word for word.
- **Structure.** `04_Concept_Notes/tools/check_question_file.py` checks each question file (20 questions, 20 solutions, 20 key rows, answer shapes, images). `check_tables.py` checks that markdown tables render on GitHub (an unescaped `|` inside a table cell splits the cell).
- **Sources.** Each note ends with a sources section that separates what was read from web pages (and says when a page was only partly read) from what was derived and verified in this repository.
- **Coverage limit.** The 2019 and 2021 papers and keys are scanned images, and 2020 is mostly images, so the maps of past questions for those years were made by reading the pages by eye. A missed question is possible. For Digital Electronics, the keys of the 13 questions of 2019 and 2021 were **read from the scanned key images by eye** (the other 41 are compared with the text layer of the official keys by script), and a late completeness sweep found four digital questions that the first pass had missed (they are now in Days 1 and 4), so a question that is only a figure could still be missing.

To re-run the checks (needs `numpy`, `scipy`, `matplotlib`; the circuit figures also need `schemdraw`, and the Digital scripts that read the official keys need `pdftotext` from poppler-utils):

```bash
cd 04_Concept_Notes/02_Signals_and_Systems/tools && python3 verify_day13.py
cd ../.. && python3 tools/check_question_file.py 02_Signals_and_Systems/Day13_Conceptual_Questions.md
python3 tools/check_tables.py 01_Network_Theory/*.md 02_Signals_and_Systems/*.md
```

```bash
cd 04_Concept_Notes/04_Control_Systems/tools && python3 verify_day14.py
cd ../.. && python3 tools/check_question_file.py 04_Control_Systems/Day14_Conceptual_Questions.md
python3 tools/check_tables.py 04_Control_Systems/*.md
```

```bash
cd 04_Concept_Notes/04_Control_Systems/tools && python3 verify_day15.py
cd ../.. && python3 tools/check_question_file.py 04_Control_Systems/Day15_Conceptual_Questions.md
python3 tools/check_tables.py 04_Control_Systems/*.md
```

```bash
cd 04_Concept_Notes/04_Control_Systems/tools && python3 verify_day16.py
cd ../.. && python3 tools/check_question_file.py 04_Control_Systems/Day16_Conceptual_Questions.md
python3 tools/check_tables.py 04_Control_Systems/*.md
```

```bash
cd 04_Concept_Notes/04_Control_Systems/tools && python3 verify_day17.py
cd ../.. && python3 tools/check_question_file.py 04_Control_Systems/Day17_Conceptual_Questions.md
python3 tools/check_tables.py 04_Control_Systems/*.md
```

```bash
cd 04_Concept_Notes/04_Control_Systems/tools && python3 verify_day18.py
cd ../.. && python3 tools/check_question_file.py 04_Control_Systems/Day18_Conceptual_Questions.md
python3 tools/check_tables.py 04_Control_Systems/*.md
```

```bash
cd 04_Concept_Notes/04_Control_Systems/tools && python3 verify_day19.py
cd ../.. && python3 tools/check_question_file.py 04_Control_Systems/Day19_Conceptual_Questions.md
python3 tools/check_tables.py 04_Control_Systems/*.md
```

```bash
cd 04_Concept_Notes/03_Digital_Electronics/tools && python3 verify_de13.py
cd ../.. && python3 tools/check_question_file.py 03_Digital_Electronics/DE13_Conceptual_Questions.md
python3 tools/check_question_file.py 03_Digital_Electronics/DE13_Mock_Test.md
python3 tools/check_tables.py 03_Digital_Electronics/*.md
```

## How to use the answer keys

- Key question numbers follow the order of the **master question paper** in the same folder.
- **MCQ**: one correct option. Wrong answer costs 1/3 mark (1-mark questions) or 2/3 mark (2-mark questions).
- **MSQ**: all correct options and no wrong ones are needed. No partial marks, no negative marks.
- **NAT**: your answer must fall inside the range given in the key. No negative marks.
- **MTA** (Marks To All): the question was dropped and everyone got the marks.

## Sources

All question papers and answer keys are the official files published by the GATE organising institutes:

- 2019–2024 papers and 2021–2024 keys: GATE 2026 archive, <https://gate2026.iitg.ac.in/download.html> (the 2019 and 2020 files already contain their answer keys on the last pages)
- 2025 paper and key: <https://gate2025.iitr.ac.in/question-papers.html>
- 2026 paper and key: <https://gate2026.iitg.ac.in/QPs-answer-keys.html>
