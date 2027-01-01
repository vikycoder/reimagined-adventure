"""The digital past-year questions of GATE EC 2019-2026, as used by the Day 13 revision note.

One row per question: (year, question number, type, marks, official key, day, section in that day's note, concept).
The keys follow the official answer keys in 02_Previous_Year_Papers/.  For 2020 and 2022-2026 the keys have a text layer and
build_de_pyq_map.py re-checks type, marks and key against it; the 2019 and 2021 keys are scanned pages, so those 13 rows
were read from the page images by eye and only their marks can be re-derived (the 55-question layout: Q1-Q25 one mark,
Q26-Q55 two marks).

The rows were collected from the twelve day notes and then completed by a sweep of all eight papers (see the Day 13 note,
section 1).  The sweep found 4 questions that the first versions of the Day 1 and Day 4 notes had missed.
"""

# (year, q, type, marks, key, day, section, concept)
PYQ = [
    # ---- Day 1: number systems and codes
    (2020, 38, 'MCQ', 2, 'A', 1, '§7', 'One bit pattern read in three signed systems, then a 6-bit 2\'s complement'),
    (2021, 11, 'MCQ', 1, 'B', 1, '§7', 'An equation in two unknown bases'),
    (2024, 29, 'NAT', 1, '11', 1, '§7', 'A quadratic whose numerals are written in the unknown base'),
    (2026, 45, 'MCQ', 2, 'B', 1, '§7', 'The 10\'s complement of a 2-digit number'),
    # ---- Day 2: Boolean algebra and gates
    (2022, 27, 'MSQ', 1, 'B, C', 2, '§8', 'Equivalent expressions of x + yz (distributive and absorption laws)'),
    (2022, 49, 'MSQ', 2, 'A, C', 2, '§8', 'What can be built from the single gate Y = A + B\' and the constants 0 and 1'),
    (2025, 23, 'MCQ', 1, 'A', 2, '§8', 'The expression of a 3-input majority gate'),
    # ---- Day 3: Karnaugh maps
    (2024, 19, 'MCQ', 1, 'A', 3, '§9', 'The essential prime implicants of a 4-variable function'),
    (2026, 56, 'MSQ', 2, 'A, D', 3, '§9', 'Which expressions are valid forms of a 4-variable function'),
    # ---- Day 4: static CMOS logic
    (2019, 13, 'MCQ', 1, 'A', 4, '§7', 'Noise margins when the pMOS is widened'),
    (2019, 14, 'MCQ', 1, 'B', 4, '§7', 'A tri-state buffer built from a NAND, an inverter and a NOR'),
    (2019, 15, 'MCQ', 1, 'B', 4, '§7', 'A circuit with pass nMOS devices: an XNOR'),
    (2019, 40, 'MCQ', 2, 'C', 4, '§7', 'Threshold drops along two chains of pass nMOS devices'),
    (2019, 53, 'NAT', 2, '0.210 to 0.230', 4, '§7', 'The width ratio that puts the switching threshold at V_DD/2'),
    (2022, 18, 'MCQ', 1, 'C', 4, '§7', 'An inverter with its gates tied to its output'),
    (2022, 20, 'MCQ', 1, 'C', 4, '§7', 'Steady state of an nMOS and a pMOS charging capacitors'),
    (2022, 28, 'MSQ', 1, 'C', 4, '§7', 'True statements about a CMOS NOT gate'),
    (2026, 20, 'MCQ', 1, 'A', 4, '§7', 'Which gate a circuit with arrow-symbol MOSFETs realises'),
    # ---- Day 5: arithmetic circuits
    (2025, 24, 'MCQ', 1, 'B', 5, '§12', 'A full adder with an XOR on one input: a subtractor when Z = 1'),
    # ---- Day 6: multiplexers, decoders, encoders
    (2020, 10, 'MCQ', 1, 'A', 6, '§13', 'A 4:1 multiplexer with data R, 0, R, 1'),
    (2022, 19, 'MCQ', 1, 'C', 6, '§13', 'The data inputs of a 4:1 multiplexer that make C xor D'),
    (2023, 23, 'MCQ', 1, 'A', 6, '§13', 'A 2:1 multiplexer with one data input tied to 0: an AND gate'),
    (2024, 40, 'MCQ', 2, 'B', 6, '§13', 'An output bit of a 4-bit priority encoder'),
    (2026, 48, 'MCQ', 2, 'C', 6, '§13', 'The function of a 4:1 multiplexer with a wire that does not connect'),
    # ---- Day 7: latches and flip-flops
    (2022, 43, 'MCQ', 2, 'A', 7, '§14', 'A JK flip-flop driven by the LSB of a counter: frequency and duty cycle'),
    (2026, 35, 'NAT', 1, '4.90 to 5.10', 7, '§14', 'A JK flip-flop with J = K = 1: the output frequency'),
    # ---- Day 8: timing analysis
    (2020, 50, 'NAT', 2, '76 to 77', 8, '§14.1', 'Maximum clock frequency of a two-flip-flop circuit'),
    (2021, 31, 'MCQ', 2, 'C', 8, '§14.2', 'The longest usable path of a multiplexer circuit (a false path)'),
    (2023, 24, 'MCQ', 1, 'A', 8, '§14.3', 'Throughput and latency of three flip-flops in series'),
    (2023, 34, 'NAT', 1, '2', 8, '§14.4', 'The settling time of two cross-coupled NAND gates'),
    (2024, 41, 'MCQ', 2, 'B', 8, '§14.5', 'A multiplexer with feedback: the frequency of the output'),
    (2025, 62, 'NAT', 2, '200', 8, '§14.6', 'Maximum clock frequency with an AND gate between flip-flops'),
    # ---- Day 9: counters and shift registers
    (2019, 25, 'NAT', 1, '4', 9, '§13.1', 'The frequency of Q2 in a two-flip-flop ring (12 kHz clock)'),
    (2021, 46, 'NAT', 2, '5', 9, '§13.2', 'Clock edges until a shift register with XOR feedback returns to its start'),
    (2023, 63, 'NAT', 2, '250 or 500', 9, '§13.3', 'The frequency of Q2 in a two-flip-flop circuit (1 MHz clock)'),
    (2024, 42, 'MCQ', 2, 'B', 9, '§13.4', 'The state sequence of two T flip-flops'),
    (2025, 45, 'MCQ', 2, 'A', 9, '§13.5', 'The output sequence of a sequential circuit with a multiplexer'),
    (2026, 27, 'MSQ', 1, 'B', 9, '§13.6', 'Flip-flops needed by a ripple counter that counts from 0 to 64'),
    (2026, 49, 'MCQ', 2, 'A', 9, '§13.7', 'The content of a shift register with XOR feedback after five clocks'),
    # ---- Day 10: finite state machines
    (2019, 39, 'MCQ', 2, 'C', 10, '§13.1', 'The state transition diagram of a D flip-flop circuit'),
    (2020, 39, 'MCQ', 2, 'A', 10, '§13.2', 'Which sequence an overlapping detector recognises'),
    # ---- Day 11: data converters
    (2020, 20, 'NAT', 1, '3.050 to 3.080', 11, '§12.1', 'The output of a 10-bit DAC for code 13A'),
    (2020, 36, 'MCQ', 2, 'C', 11, '§12.2', 'The gate levels of a MOSFET sample-and-hold'),
    (2021, 20, 'NAT', 1, '4.5', 11, '§12.3', 'The output of an 8-bit DAC on a 0 to 7.68 V range'),
    (2023, 31, 'NAT', 1, '10', 11, '§12.4', 'The resolution that gives an SNR of 61.96 dB'),
    (2023, 62, 'NAT', 2, '8.30 to 8.34', 11, '§12.5', 'The charging time of a sample-and-hold for 12-bit accuracy'),
    (2024, 46, 'MCQ', 2, 'B', 11, '§12.6', 'The effective number of bits from a measured SINAD'),
    (2025, 35, 'NAT', 1, '250', 11, '§12.7', 'The output change of a weighted-resistor DAC'),
    (2025, 44, 'MCQ', 2, 'A', 11, '§12.8', 'The maximum SNR and the data rate of an ADC'),
    # ---- Day 12: memories and computer organization
    (2020, 19, 'NAT', 1, '14', 12, '§17.1', 'The address lines of an 8085 for a 16 K byte memory bank'),
    (2021, 12, 'MCQ', 1, 'C', 12, '§17.2', 'The AND gates of the single decoder of a 32K x 16 memory'),
    (2021, 32, 'MCQ', 2, 'A', 12, '§17.3', 'The stack pointer after three PUSH and three POP instructions'),
    (2024, 27, 'NAT', 1, '2047', 12, '§17.4', 'The largest unsigned immediate of a 32-bit instruction format'),
    (2026, 42, 'MCQ', 2, 'C', 12, '§17.5', 'The last address of a 256 KB memory that starts at 2500H'),
]

DAYS = {
    1: ('DE01_Number_Systems_and_Codes.md', 'Number systems and codes'),
    2: ('DE02_Boolean_Algebra_and_Logic_Gates.md', 'Boolean algebra and gates'),
    3: ('DE03_Karnaugh_Maps_and_Minimization.md', 'Karnaugh maps'),
    4: ('DE04_Static_CMOS_Logic.md', 'Static CMOS logic'),
    5: ('DE05_Arithmetic_Circuits_and_Code_Converters.md', 'Arithmetic circuits'),
    6: ('DE06_Multiplexers_Decoders_and_Encoders.md', 'Multiplexers, decoders, encoders'),
    7: ('DE07_Latches_and_Flip_Flops.md', 'Latches and flip-flops'),
    8: ('DE08_Timing_Analysis.md', 'Timing analysis'),
    9: ('DE09_Counters_and_Shift_Registers.md', 'Counters and shift registers'),
    10: ('DE10_Finite_State_Machines.md', 'Finite state machines'),
    11: ('DE11_Data_Converters.md', 'Data converters'),
    12: ('DE12_Memories_and_Computer_Organization.md', 'Memories and computer organization'),
}

# Communications questions that use the quantisation ideas of Day 11 (DE11 section 12.9).  They belong to Communications, not to
# Digital Electronics, and are NOT counted in the totals; they are listed in the Day 13 note so that you know where they are.
# (year, question, marks, what the question asks, key)
ADJACENT = [
    (2019, 46, 2, 'bit rate of a sampled and 256-level quantised AM signal', '11.80 to 11.82'),
    (2021, 23, 1, 'least bandwidth for an 8-bit PCM speech signal on an AWGN channel of 26 dB', '9.24 to 9.28'),
    (2021, 52, 2, 'maximum signal to quantisation noise ratio of a PCM system on a 50 kbit/s channel', '30.00 to 34.00'),
    (2022, 64, 2, 'the optimal levels of a one-bit quantiser (centroids)', '1.15 to 1.18'),
    (2024, 57, 2, 'signal to quantisation noise ratio of an 8-bit quantiser for a random-phase cosine', '45.00 to 45.30'),
]
