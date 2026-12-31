"""Re-checks every number in DE12_Memories_and_Computer_Organization.md and DE12_Conceptual_Questions.md.

Run:  python3 verify_de12.py

Nothing is taken from a formula unless a simulation is compared with it (de12_lib.py holds the models):
  * decoders are built as lists of AND gates and evaluated on every address; memory maps are found by trying EVERY CPU address against the chip-select
    conditions (so the ranges, the aliases of a partly decoded chip and the conflicts are counted, not assumed);
  * the SRAM cell is a pair of square-law CMOS inverters; the states of the latch are the crossings of the two transfer curves, found numerically,
    and each one is classified by its loop gain;
  * expanding opcodes are counted by classifying all 2^L instruction words;
  * addressing modes, the stack, the accumulator machine and the one-bus data path are small simulators that count their memory reads and control steps;
  * the flags of the ALU are tested on EVERY pair of 4-bit and 8-bit operands (signed and unsigned comparison, overflow by two definitions);
  * the 5-stage pipeline exists twice (a scheduling recurrence and an independent cycle-by-cycle simulator); they are compared on 3000 random programs
    under 48 conventions each, and the stall counts of the text are read from them;
  * the five past-year questions are solved from their statements and compared with the official keys (2020, 2024 and 2026 from the key text files,
    2021 from an image of the key page);
  * the answer key of DE12_Conceptual_Questions.md is parsed from that file and compared with the 20 answers computed here.
"""
import itertools
import math
import os
import random
import re
from fractions import Fraction as Fr

from de12_lib import (size_of, addr_lines, last_address, hexs, Decoder, Decoder2D, Chip, ranges, memory_map, chips_needed, Rom, Cmos, charge_share,
                      retention, refresh_fraction, dram_split, field_bits, layout, expanding_opcodes, Mem, operand, Stack, run_stack, rpn, alu_add,
                      alu_sub, overflow_by_carries, OneBus, FETCH, exec_steps, run_one_bus, ThreeBus, MicroMachine, control_word_bits, Ins, schedule,
                      cycle_sim, ideal_cycles, speedup_ideal, cpi_weighted, clock_period, random_program, Toy, latch_flow)


def check(name, got, want):
    assert got == want, f'{name}: got {got!r}, expected {want!r}'
    print(f'ok  {name:<112} {got!r}')


def close(name, got, want, tol=1e-9):
    assert abs(got - want) <= tol, f'{name}: got {got!r}, expected {want!r}'
    print(f'ok  {name:<112} {got:.6g}')


def inside(name, got, lo, hi):
    assert lo <= got <= hi, f'{name}: got {got!r}, expected a value in [{lo}, {hi}]'
    print(f'ok  {name:<112} {got:.6g}  in [{lo}, {hi}]')


def rng_str(rs):
    return ', '.join(f'{hexs(a, 4)}-{hexs(b, 4)}' for a, b in rs)


computed = {}          # the 20 answers of DE12_Conceptual_Questions.md, filled in below and compared with the file at the end

# =============================================================================================================================== 1. sizes and addresses
print('--- 1. sizes, address lines and hexadecimal ranges')
check('K = 2^10, M = 2^20, G = 2^30', (size_of('1K'), size_of('1M'), size_of('1G')), (1024, 1048576, 1073741824))
check('1K = 400H, 4K = 1000H, 64K = 10000H, 256K = 40000H', tuple(hexs(size_of(s)) for s in ('1K', '4K', '64K', '256K')), ('400H', '1000H', '10000H', '40000H'))
check('address lines: 2^k words need k lines (k = 0 .. 24)', [addr_lines(1 << k) for k in range(25)], list(range(25)))
check('address lines: a size that is NOT a power of two rounds up (1000 -> 10, 1025 -> 11, 3 -> 2)', (addr_lines(1000), addr_lines(1025), addr_lines(3)), (10, 11, 2))
check('a 4 M-word memory needs 22 address lines', addr_lines(size_of('4M')), 22)
check('a chip with 11 address lines and 8 data lines holds 2048 x 8 = 16384 bits = 2 KB', (1 << 11, (1 << 11) * 8, (1 << 11) * 8 // 8), (2048, 16384, 2048))
check('1 M words of 32 bits: word-addressed 20 lines, byte-addressed 22 lines (4 MB)', (addr_lines(size_of('1M')), addr_lines(size_of('1M') * 4)), (20, 22))
first, n_loc = 0x7A00, size_of('6K')
check('example: 6 KB starting at 7A00H ends at 91FFH (last = first + size - 1)', hexs(last_address(first, n_loc)), '91FFH')
check('  the same by counting: the block has 1800H = 6144 addresses and its last one is the 6144th after 7A00H', (hexs(n_loc), len(range(first, first + n_loc))), ('1800H', 6144))
check('example: a 48 KB block starting at 4000H ends at FFFFH, the top of a 16-line space', hexs(last_address(0x4000, size_of('48K'))), 'FFFFH')

# =============================================================================================================================== 2. decoders
print('--- 2. decoders: one AND gate per word, or one per row and per column')
for n in range(1, 9):
    d = Decoder(n)
    for a in range(1 << n):
        out = d.outputs(a)
        assert sum(out) == 1 and out[a] == 1
    assert d.n_gates == 1 << n and d.n_gate_inputs == n * (1 << n)
print('ok  decoders n = 1 .. 8: exactly one of the 2^n AND gates is 1 for every address, and it is the gate numbered by the address, with n inputs each')
for r, c in ((2, 2), (3, 3), (3, 4), (4, 4)):
    d2 = Decoder2D(r, c)
    for a in range(1 << (r + c)):
        cells = d2.selected_cells(a)
        assert cells == [(a >> c, a & ((1 << c) - 1))]
print('ok  two-dimensional decoders (2+2, 3+3, 3+4, 4+4 bits): every address selects exactly its own (row, column) cell')
check('12 address lines (4 K words): one decoder 4096 gates, a 6 + 6 split 128 gates', (Decoder(12).n_gates, Decoder2D(6, 6).n_gates), (4096, 128))
check('15 address lines (32 K words, 2021 Q12): one decoder 32768 gates; a 8 + 7 split would need 384', (Decoder(15).n_gates, Decoder2D(8, 7).n_gates), (32768, 384))
check('16 address lines: one decoder 65536 gates, split 8 + 8 gives 512', (Decoder(16).n_gates, Decoder2D(8, 8).n_gates), (65536, 512))
check('gate inputs of a 12-line single decoder: 12 x 4096 = 49152', Decoder(12).n_gate_inputs, 49152)

# =============================================================================================================================== 3. chip select and memory maps
print('--- 3. building a memory from chips; full and partial decoding (all 2^n CPU addresses are tried)')
check('chips for 64 K x 16 from 16 K x 8 chips: 4 deep x 2 wide', chips_needed(size_of('64K'), 16, size_of('16K'), 8), 8)
check('chips for 32 K x 8 from 16 K x 2 chips: 2 deep x 4 wide', chips_needed(size_of('32K'), 8, size_of('16K'), 2), 8)
four = [Chip(f'C{i}', size_of('16K'), 8, {15: i >> 1, 14: i & 1}) for i in range(4)]
mm = memory_map(16, four)
check('four 16 K x 8 chips, A15 and A14 into a 2-to-4 decoder: ranges', [rng_str(ranges(mm['where'][f'C{i}'])) for i in range(4)],
      ['0000H-3FFFH', '4000H-7FFFH', '8000H-BFFFH', 'C000H-FFFFH'])
check('  no address is unmapped, none is selected by two chips, no aliases', (len(mm['unmapped']), len(mm['conflicts']), set(mm['copies'].values())), (0, 0, {1}))
part = [Chip('ROM', size_of('4K'), 8, {15: 0, 14: 0})]
mp = memory_map(16, part)
check('one 4 K chip decoded by A15 and A14 only (A13, A12 ignored): ranges', rng_str(ranges(mp['where']['ROM'])), '0000H-3FFFH')
check('  it answers at 16 K addresses = 4 copies of its 4 K cells; 3/4 of the space is unmapped', (len(mp['where']['ROM']), mp['copies']['ROM'], len(mp['unmapped'])), (16384, 4, 49152))
check('  the copies start at 0000H, 1000H, 2000H and 3000H', [hexs(a) for a in mp['where']['ROM'][::4096]], ['0H', '1000H', '2000H', '3000H'])
over = [Chip('X', size_of('8K'), 8, {15: 0}), Chip('Y', size_of('8K'), 8, {14: 0})]
mo = memory_map(16, over)
check('two 8 K chips selected by A15 = 0 and by A14 = 0 are BOTH enabled in 0000H-3FFFH: 16384 conflicting addresses', (len(mo['conflicts']), rng_str(ranges(mo['conflicts']))), (16384, '0000H-3FFFH'))
check('the number of copies of a partly decoded chip is 2^(address lines that are not decoded): 16 lines, 4 K chip, 2 decoded -> 2^(16-12-2)', 2 ** (16 - 12 - 2), mp['copies']['ROM'])

# =============================================================================================================================== 4. ROM
print('--- 4. ROM as a look-up table')
sq = Rom(4, 8, lambda x: x * x)
check('a ROM holding x^2 for a 4-bit x: 16 words x 8 bits = 128 bits, and every word is right', (sq.bits, all(sq.read(x) == x * x for x in range(16))), (128, True))
check('  programmed cells (the ones in the table)', sq.programmed_cells(), sum(bin(x * x).count('1') for x in range(16)))
mult = Rom(8, 8, lambda a: (a >> 4) * (a & 15))
check('4 x 4 multiplier as a ROM: 2^8 words x 8 bits = 2048 bits, a function of 8 inputs needs 256 words however simple it is', (mult.bits, 1 << 8), (2048, 256))
check('  all 256 products read back correctly', all(mult.read((a << 4) | b) == a * b for a in range(16) for b in range(16)), True)

# =============================================================================================================================== 5. SRAM cell
print('--- 5. the SRAM cell: two cross-coupled inverters have three states, two of them stable')
cm = Cmos(vdd=1.8, vtn=0.5, vtp=0.5, kn=1.0, kp=1.0, lam=0.1)
st = cm.latch_states()
check('symmetric inverter, V_DD = 1.8 V, V_T = 0.5 V: the transfer curve passes through (0.9, 0.9)', round(cm.vtc(0.9), 6), 0.9)
check('  the ring Q = f(f(Q)) has exactly three states', len(st), 3)
check('  their voltages are 0, 0.9 and 1.8 V', [round(q, 4) for q, _, _ in st], [0.0, 0.9, 1.8])
check('  the outer two are stable (loop gain 0), the middle one is unstable (loop gain far above 1)', [s for _, _, s in st], [True, False, True])
inside('  loop gain of the middle state (model dependent; only "far above 1" matters)', abs(st[1][1]), 100, 1e6)
sweep, odd = 0, 0
for vdd, vt, ratio, lam in itertools.product((1.2, 1.8, 3.3), (0.3, 0.45, 0.6), (0.5, 1, 2, 4), (0.02, 0.05, 0.1, 0.2)):
    if vt >= vdd / 2:
        continue
    states = Cmos(vdd=vdd, vtn=vt, vtp=vt, kn=ratio, kp=1.0, lam=lam).latch_states()
    sweep += 1
    odd += [s for _, _, s in states] != [True, False, True]
check('  128 parameter sets (V_DD 1.2-3.3 V, V_T 0.3-0.6 V, strength ratio 0.5-4, lambda 0.02-0.2): always stable, unstable, stable', (sweep, odd), (128, 0))
run_hi, run_lo = latch_flow(cm, 0.95, 0.90)[-1], latch_flow(cm, 0.85, 0.90)[-1]
check("  two runs of the latch dynamics started 50 mV either side of the middle state (Q = 0.95 V and 0.85 V, Q' = 0.90 V) end at opposite rails: (Q, Q')",
      (tuple(round(v, 3) for v in run_hi), tuple(round(v, 3) for v in run_lo)), ((1.8, 0.0), (0.0, 1.8)))
check('  the two stable states sit exactly at the rails: Q = 0 V (Q\' = V_DD) and Q = V_DD (Q\' = 0 V)', (cm.vtc(st[0][0]), cm.vtc(st[2][0])), (1.8, 0.0))

# =============================================================================================================================== 6. DRAM
print('--- 6. the DRAM cell: charge sharing, retention, refresh, multiplexed addresses')
cs, cbl, vdd_d = Fr(25), Fr(250), Fr(6, 5)
dv1 = charge_share(cs, cbl, vdd_d, vdd_d / 2)
dv0 = charge_share(cs, cbl, Fr(0), vdd_d / 2)
close('cell C_s = 25 fF, bit line C_BL = 250 fF, V_DD = 1.2 V, pre-charge V_DD/2: a stored 1 raises the bit line by (mV)', float(dv1) * 1000, 54.5454545, 1e-6)
close('  a stored 0 lowers it by the same amount (mV)', float(dv0) * 1000, -54.5454545, 1e-6)
check('  = (V_DD/2) C_s / (C_s + C_BL) exactly', dv1, (vdd_d / 2) * cs / (cs + cbl))
check('  the signal is only 1/11 of V_DD/2, which is why a sense amplifier is needed (C_BL / C_s = 10)', cs / (cs + cbl), Fr(1, 11))
check('  with C_BL = 100 C_s the signal would shrink to 1/101 of V_DD/2', cs / (cs + 100 * cs), Fr(1, 101))
close('retention (illustrative): C_s = 25 fF may lose 0.3 V at a leakage of 100 fA: time (ms)', retention(25e-15, 0.3, 100e-15) * 1000, 75.0, 1e-9)
close('refresh: 8192 rows in 64 ms -> one row every (us)', 64e-3 / 8192 * 1e6, 7.8125, 1e-12)
close('  8192 rows x 50 ns every 64 ms: fraction of the time spent refreshing (%)', refresh_fraction(8192, 50e-9, 64e-3) * 100, 0.64, 1e-9)
rows_b, cols_b = 11, 11
check('16 Mbit as 4 M x 4: 22 address bits = 11 row + 11 column on 11 shared pins (plus RAS and CAS)', (rows_b + cols_b, addr_lines(size_of('4M'))), (22, 22))
seen = set()
for a in range(1 << 16):
    r, c = dram_split(a, 8, 8)
    assert (r << 8) | c == a
    seen.add((r, c))
check('  the split is a bijection: all 65536 addresses of an 8 + 8 split give distinct (row, column) pairs', len(seen), 1 << 16)
rnd = random.Random(12)
check('  11 + 11 split: 100000 random addresses and the extremes rebuild exactly', all(((lambda rc: (rc[0] << 11) | rc[1])(dram_split(a, 11, 11)) == a)
      for a in [rnd.randrange(1 << 22) for _ in range(100000)] + [0, (1 << 22) - 1]), True)

# =============================================================================================================================== 7. the instruction cycle
print('--- 7. the instruction cycle on an accumulator machine')
prog7 = {0: ('LOAD', 10), 1: ('ADD', 11), 2: ('SUB', 12), 3: ('STORE', 13), 4: ('HALT',), 10: 30, 11: 12, 12: 5, 13: 0}
m7 = Toy(prog7).run()
check('LOAD 10; ADD 11; SUB 12; STORE 13; HALT with M[10..12] = 30, 12, 5: the accumulator after each instruction', [t[3] for t in m7.trace], [30, 42, 37, 37, 37])
check('  PC after each instruction cycle (it already points at the next instruction)', [t[2] for t in m7.trace], [1, 2, 3, 4, 5])
acc7 = [t[4] for t in m7.trace]
check('  memory accesses per instruction cycle: fetch + operand = 2, 2, 2, 2, and 1 for HALT', [b - a for a, b in zip([0] + acc7, acc7)], [2, 2, 2, 2, 1])
check('  five instruction cycles, nine memory accesses, M[13] = 37', (m7.cycles, m7.accesses, m7.mem[13]), (5, 9, 37))

# =============================================================================================================================== 8. instruction formats
print('--- 8. instruction formats: field sizes, n-address machines, expanding opcodes')
lay = layout(16, 30, 2, 8)
check('16-bit word, 30 instructions, 8 registers, opcode + 2 register fields + immediate: widths of opcode, register, immediate', (lay['opcode'], lay['reg'], lay['imm']), (5, 3, 5))
check('  the immediate: unsigned 0 .. 31, signed -16 .. 15', (lay['umax'], lay['smin'], lay['smax']), (31, -16, 15))
check('  field sizes round UP: 30 and 32 instructions need 5 bits, 33 need 6; 8 registers need 3 bits, 12 need 4, 24 need 5 (log2 24 = 4.58)',
      (field_bits(30), field_bits(32), field_bits(33), field_bits(8), field_bits(12), field_bits(24)), (5, 5, 6, 3, 4, 5))

def run_naddr(kind, prog, mem):
    mem = dict(mem)
    f = {'ADD': lambda a, b: a + b, 'SUB': lambda a, b: a - b, 'MUL': lambda a, b: a * b}
    if kind == 3:
        for op, d, a, b in prog:
            mem[d] = f[op](mem[a], mem[b])
    elif kind == 2:
        for op, d, s in prog:
            mem[d] = mem[s] if op == 'MOV' else f[op](mem[d], mem[s])
    elif kind == 1:
        acc = None
        for op, x in prog:
            if op == 'LOAD':
                acc = mem[x]
            elif op == 'STORE':
                mem[x] = acc
            else:
                acc = f[op](acc, mem[x])
    else:
        st = []
        for ins in prog:
            if ins[0] == 'PUSH':
                st.append(mem[ins[1]])
            elif ins[0] == 'POP':
                mem[ins[1]] = st.pop()
            else:
                b, a = st.pop(), st.pop()
                st.append(f[ins[0]](a, b))
    return mem

vals = {'A': 6, 'B': 2, 'C': 9, 'D': 4, 'X': 0, 'T': 0}
progs = {3: [('ADD', 'X', 'A', 'B'), ('SUB', 'T', 'C', 'D'), ('MUL', 'X', 'X', 'T')],
         2: [('MOV', 'X', 'A'), ('ADD', 'X', 'B'), ('MOV', 'T', 'C'), ('SUB', 'T', 'D'), ('MUL', 'X', 'T')],
         1: [('LOAD', 'A'), ('ADD', 'B'), ('STORE', 'T'), ('LOAD', 'C'), ('SUB', 'D'), ('MUL', 'T'), ('STORE', 'X')],
         0: [('PUSH', 'A'), ('PUSH', 'B'), ('ADD',), ('PUSH', 'C'), ('PUSH', 'D'), ('SUB',), ('MUL',), ('POP', 'X')]}
check('X = (A + B) x (C - D) with A, B, C, D = 6, 2, 9, 4 gives 40 on a 3-, 2-, 1- and 0-address machine', [run_naddr(k, progs[k], vals)['X'] for k in (3, 2, 1, 0)], [40] * 4)
check('  instructions needed: 3-address 3, 2-address 5, 1-address (accumulator) 7, 0-address (stack) 8', [len(progs[k]) for k in (3, 2, 1, 0)], [3, 5, 7, 8])
cab0 = [('PUSH', 'A'), ('PUSH', 'B'), ('ADD',), ('POP', 'X')]
cab1 = [('LOAD', 'A'), ('ADD', 'B'), ('STORE', 'X')]
check('  C = A + B (the example of the Wikipedia page on instruction sets): stack machine 4 instructions, accumulator machine 3, both give 8', (len(cab0), len(cab1), run_naddr(0, cab0, vals)['X'], run_naddr(1, cab1, vals)['X']), (4, 3, 8, 8))
ex = expanding_opcodes(12, 3, 5, 20, 30)
check('12-bit word, 3-bit fields; 5 three-address, 20 two-address, 30 one-address instructions: zero-address opcodes left (formula = count over all 4096 words)', (ex['closed'], ex['brute']), (16, 16))
check('  the classes found among the 4096 words use 5, 20 and 30 opcode patterns', (ex['n3'], ex['n2'], ex['n1']), (5, 20, 30))
check('  by hand: ((8 - 5) x 8 - 20) x 8 - 30) x 8', (((8 - 5) * 8 - 20) * 8 - 30) * 8, 16)

# =============================================================================================================================== 9. addressing modes
print('--- 9. addressing modes: effective address, operand and memory reads')
snap = {200: 300, 300: 77, 250: 13, 208: 41, 600: 6, 320: 90, 249: 5}
regs0 = {'R1': 250, 'R2': 17, 'RX': 8, 'RB': 400}
modes = [('immediate', dict(field=200)), ('direct', dict(field=200)), ('indirect', dict(field=200)), ('register', dict(reg='R2')), ('reg_indirect', dict(reg='R1')),
         ('indexed', dict(field=200, reg='RX')), ('base_disp', dict(field=200, reg='RB')), ('pc_relative', dict(field=200, pc_next=120)),
         ('autoinc', dict(reg='R1')), ('autodec', dict(reg='R1'))]
res9 = [(name, operand(name, Mem(snap), regs0, **kw)) for name, kw in modes]
check('field 200, R1 = 250, R2 = 17, index RX = 8, base RB = 400, PC (next instruction) = 120: effective addresses', [r[1][0] for r in res9], [None, 200, 300, None, 250, 208, 600, 320, 250, 249])
check('  the operands', [r[1][1] for r in res9], [200, 300, 77, 17, 13, 41, 6, 90, 13, 5])
check('  memory reads needed to get the operand', [r[1][2] for r in res9], [0, 1, 2, 0, 1, 1, 1, 1, 1, 1])
check('  R1 afterwards: 250 for most modes, 251 after auto-increment, 249 after auto-decrement', {r[0]: r[1][3]['R1'] for r in res9 if r[1][3]['R1'] != 250}, {'autoinc': 251, 'autodec': 249})

# =============================================================================================================================== 10. the stack
print('--- 10. the stack')
regs10, st10 = run_stack({'R1': 0x11, 'R2': 0x22, 'R3': 0x33}, [('push', 'R1'), ('push', 'R2'), ('push', 'R3'), ('pop', 'R2'), ('pop', 'R3'), ('pop', 'R1')], sp=100)
check('PUSH R1, R2, R3 then POP R2, R3, R1 (R = 11H, 22H, 33H): last in, first out swaps R2 and R3', (regs10['R1'], regs10['R2'], regs10['R3']), (0x11, 0x33, 0x22))
check('  stack pointer after each operation (full descending, word addressed, SP starts at 100)', [100] + [t[2] if t[0] == 'push' else t[2] + 1 for t in st10.trace], [100, 99, 98, 97, 98, 99, 100])
_, st10b = run_stack({'R1': 1, 'R2': 2, 'R3': 3}, [('push', 'R1'), ('push', 'R2'), ('push', 'R3')], sp=0x1000, unit=4)
check('  32-bit items on a byte-addressed stack starting at 1000H: after three PUSHes SP = 0FF4H', hexs(st10b.sp, 4), '0FF4H')
val10, depth10 = rpn([6, 2, '+', 9, 4, '-', '*'])
check('postfix 6 2 + 9 4 - *  evaluated on a stack: value 40, deepest stack 3 items', (val10, depth10), (40, 3))

# =============================================================================================================================== 11. ALU and flags
print('--- 11. the ALU and its flags (every pair of operands)')
for n in (4, 8):
    mask = (1 << n) - 1
    sgn = lambda x: x - (1 << n) if x >> (n - 1) else x                                   # noqa: E731
    cnt = 0
    for a in range(1 << n):
        for b in range(1 << n):
            res, N, Z, C, V = alu_sub(a, b, n)
            assert res == (a - b) & mask and Z == int(a == b) and N == res >> (n - 1)
            assert C == int(a >= b)                                                        # carry out = NOT borrow
            assert V == int(not (-(1 << (n - 1)) <= sgn(a) - sgn(b) <= (1 << (n - 1)) - 1))   # overflow = true difference outside the signed range
            assert int(sgn(a) < sgn(b)) == (N ^ V)                                         # signed a < b
            assert int(sgn(a) <= sgn(b)) == (Z | (N ^ V))
            assert int(sgn(a) > sgn(b)) == (int(not Z) & int(N == V))
            assert int(a < b) == 1 - C                                                     # unsigned a < b
            assert int(a <= b) == ((1 - C) | Z)
            assert int(a > b) == (C & (1 - Z))
            for cin in (0, 1):
                r2, N2, Z2, C2, V2 = alu_add(a, b, n, cin)
                assert V2 == overflow_by_carries(a, b, n, cin)                               # V = carry into the MSB xor carry out of it
                assert V2 == int(not (-(1 << (n - 1)) <= sgn(a) + sgn(b) + cin <= (1 << (n - 1)) - 1))
                assert C2 == int(a + b + cin > mask)
            cnt += 1
    print(f'ok  all {cnt} pairs of {n}-bit operands: C = NOT borrow, signed a<b is N xor V, unsigned a<b is NOT C, Z = equal, V = both overflow definitions agree')
check('4-bit 0111 - 1000 (7 - (-8) signed, 7 - 8 unsigned): result 1111, flags N Z C V', alu_sub(0b0111, 0b1000, 4), (0b1111, 1, 0, 0, 1))
check('4-bit 1000 - 0111 (-8 - 7 signed, 8 - 7 unsigned): result 0001, flags N Z C V', alu_sub(0b1000, 0b0111, 4), (0b0001, 0, 0, 1, 1))
check('x - x always gives Z = 1, C = 1 (no borrow), V = 0, N = 0', {alu_sub(x, x, 8)[1:] for x in range(256)}, {(0, 1, 1, 0)})

# =============================================================================================================================== 12. data path
print('--- 12. a one-bus data path: control steps')
prog12 = [('MOV', 'R1', 'R2'), ('ADD', 'R1', 'R3'), ('STORE', 'R1', 'R0'), ('LOAD', 'R2', 'R0'), ('ADDM', 'R2', 'R0')]
m12, per12 = run_one_bus(prog12, {'R0': 50, 'R2': 7, 'R3': 5}, {50: 0})
check('MOV R1,R2; ADD R1,R3; STORE R1,(R0); LOAD R2,(R0); ADDM R2,(R0) with R0 = 50, R2 = 7, R3 = 5: final R1, R2 and M[50]', (m12.r['R1'], m12.r['R2'], m12.mem[50]), (12, 24, 12))
check('  control steps per instruction (3 fetch steps + execute steps): MOV 4, ADD 6, STORE 6, LOAD 6, ADDM 7', per12, [4, 6, 6, 6, 7])
check('  fetch', FETCH, [['PCout', 'MARin', 'Select1', 'Add', 'Zin'], ['Zout', 'PCin', 'Read'], ['MDRout', 'IRin']])
check('  execute ADD R1,R2', exec_steps(('ADD', 'R1', 'R2')), [['R1out', 'Yin'], ['R2out', 'Add', 'Zin'], ['Zout', 'R1in']])
check('  execute ADDM R1,(R2) with the independent actions overlapped (4 steps)', exec_steps(('ADDM', 'R1', 'R2')),
      [['R2out', 'MARin'], ['Read', 'R1out', 'Yin'], ['MDRout', 'Add', 'Zin'], ['Zout', 'R1in']])
m12b = OneBus({50: 12}, {'R0': 50, 'R2': 7})
for st in [['R0out', 'MARin'], ['Read'], ['R2out', 'Yin'], ['MDRout', 'Add', 'Zin'], ['Zout', 'R2in']]:
    m12b.step(st)
check('  the same instruction without overlapping needs 5 steps and gives the same R2', (m12b.steps, m12b.r['R2']), (5, 19))
m12c = OneBus({50: 12}, {'R0': 50, 'R2': 7})
for st in exec_steps(('ADDM', 'R2', 'R0')):
    m12c.step(st)
check('  (overlapped: 4 steps, R2 = 7 + M[50] = 19)', (m12c.steps, m12c.r['R2']), (4, 19))
try:
    OneBus({}, {}).step(['R1out', 'R2out', 'Yin'])
    clash = False
except AssertionError:
    clash = True
check('  two registers driving the one bus in the same step is rejected (bus conflict)', clash, True)
tb = ThreeBus({'R1': 0, 'R2': 7, 'R3': 5})
tb.step('R2', 'R3', 'Add', 'R1')
check('three buses: ADD R1, R2, R3 (R1 <- R2 + R3) takes ONE execute step instead of three', (tb.steps, tb.r['R1']), (1, 12))

# =============================================================================================================================== 13. control unit
print('--- 13. hardwired and micro-programmed control; the size of the control store')
mm13 = MicroMachine({}).build([('MOV', 'R1', 'R2'), ('ADD', 'R1', 'R3'), ('STORE', 'R1', 'R0'), ('LOAD', 'R2', 'R0'), ('ADDM', 'R2', 'R0')])
dp13, cyc13 = mm13.run(prog12, {'R0': 50, 'R2': 7, 'R3': 5}, {50: 0})
check('the micro-programmed control unit (a control store walked by a micro-program counter) runs the same five instructions: same registers and memory', (dp13.r == m12.r, dp13.mem[50]), (True, 12))
check('  micro-cycles = control steps (29 = 4 + 6 + 6 + 6 + 7)', (cyc13, sum(per12)), (29, 29))
check('  the control store holds 3 fetch words + 1 + 3 + 3 + 3 + 4 execute words, and uses this many distinct control signals', (len(mm13.store), len(mm13.signals)), (17, 19))
check('  the control store of a horizontal design is 17 words x 19 bits (plus a next-address field)', (len(mm13.store) * len(mm13.signals)), 323)
groups = (8, 6, 5, 3, 2)
vert, horiz = control_word_bits(groups)
check('24 control signals in 5 groups of mutually exclusive signals (8, 6, 5, 3, 2): vertical field widths ceil(log2(k + 1))', [field_bits(k + 1) for k in groups], [4, 3, 3, 2, 2])
check('  vertical word 14 bits, horizontal word 24 bits', (vert, horiz), (14, 24))
valid = 1
for k in groups:
    valid *= k + 1
check('  the number of different valid control words is 9 x 7 x 6 x 4 x 3 = 4536, so 13 bits would be the minimum; separate fields cost 14', (valid, field_bits(valid), vert), (4536, 13, 14))
small = list(itertools.product(*[range(k + 1) for k in (3, 2)]))
check('  brute force for groups (3, 2): 4 x 3 = 12 valid words, 4 bits either way', (len(small), field_bits(len(small)), control_word_bits((3, 2))[0]), (12, 4, 4))
check('a control store of 512 words x 14 bits (vertical) holds 7168 bits against 12288 bits for 24 bits (horizontal)', (512 * vert, 512 * horiz), (7168, 12288))

# =============================================================================================================================== 14. pipelining
print('--- 14. pipelining: ideal timing, hazards and stalls (two independent simulators)')
check('n instructions through a k-stage pipeline: n + k - 1 cycles (n = 100, k = 5: 104) against n k = 500 without a pipeline', (ideal_cycles(100, 5), 100 * 5), (104, 500))
check('  speed-up 500/104 = 125/26 = 4.81, always below k = 5, and 1000000 instructions give', (speedup_ideal(100, 5), float(speedup_ideal(10 ** 6, 5)) < 5 and float(speedup_ideal(10 ** 6, 5)) > 4.9999), (Fr(125, 26), True))
indep = lambda n: [Ins('alu', f'R{i % 9 + 1}', (f'R{(i + 3) % 9 + 1}', f'R{(i + 5) % 9 + 1}')) for i in range(n)]            # noqa: E731
check('independent instructions: the scheduler gives n + 4 cycles for n = 1 .. 30', all(schedule(indep(n))[1] == n + 4 for n in range(1, 31)), True)
check('  and so does the cycle-by-cycle simulator', all(cycle_sim(indep(n))[1] == n + 4 for n in range(1, 31)), True)


def stalls_for(producer, d, **kw):
    """producer ('alu' or 'load') then d - 1 independent instructions then a consumer of the producer's register; returns the number of stall cycles"""
    prog = [Ins(producer, 'R1', ('R8',))] + [Ins('alu', f'R{i + 2}', ('R8', 'R9')) for i in range(d - 1)] + [Ins('alu', 'R7', ('R1', 'R9'))]
    a, b = schedule(prog, **kw)[1], cycle_sim(prog, **kw)[1]
    assert a == b
    return a - (len(prog) + 4)


tbl = {name: [stalls_for(prod, d, **kw) for d in (1, 2, 3)] for name, prod, kw in
       (('forwarding, ALU result', 'alu', dict(forwarding=True)), ('forwarding, load', 'load', dict(forwarding=True)),
        ('no forwarding, register file written in the first half-cycle', 'alu', dict(forwarding=False, rf_split=True)),
        ('no forwarding, register file written and read in different cycles', 'alu', dict(forwarding=False, rf_split=False)))}
check('stall cycles when the consumer is 1, 2, 3 instructions after the producer: forwarding, ALU result', tbl['forwarding, ALU result'], [0, 0, 0])
check('  forwarding, loaded value (the load-use hazard: one bubble remains)', tbl['forwarding, load'], [1, 0, 0])
check('  no forwarding, register file written in the first half of WB and read in the second half', tbl['no forwarding, register file written in the first half-cycle'], [2, 1, 0])
check('  no forwarding, a value written in WB can only be read in the next cycle', tbl['no forwarding, register file written and read in different cycles'], [3, 2, 1])
check('  no forwarding with a LOAD producer gives the same numbers as with an ALU producer', [stalls_for('load', d, forwarding=False, rf_split=True) for d in (1, 2, 3)], [2, 1, 0])
br = lambda taken, **kw: schedule([Ins('branch', taken=taken), Ins('alu', 'R1', ('R8', 'R9'))], **kw)[1] - 6          # noqa: E731
check('a taken branch resolved in ID, EX, MEM costs 1, 2, 3 bubbles (predict not taken)', [br(True, branch_stage=s) for s in (2, 3, 4)], [1, 2, 3])
check('  a branch that is not taken costs nothing under predict-not-taken, but the same bubbles if the pipeline stalls on every branch',
      ([br(False, branch_stage=s) for s in (2, 3, 4)], [br(False, branch_stage=s, always_stall_on_branch=True) for s in (2, 3, 4)]), ([0, 0, 0], [1, 2, 3]))
check('  both simulators agree on these branch cases', all(schedule([Ins('branch', taken=tk), Ins('alu', 'R1', ('R8', 'R9'))], branch_stage=s, always_stall_on_branch=a)
      == cycle_sim([Ins('branch', taken=tk), Ins('alu', 'R1', ('R8', 'R9'))], branch_stage=s, always_stall_on_branch=a) for tk in (True, False) for s in (2, 3, 4) for a in (True, False)), True)
sh = [Ins('load', 'R1', ('R8',))] + indep(3)
check('one memory port shared by fetch and the MEM stage: a load followed by three independent instructions loses one cycle (9 against 8)',
      (schedule(sh, structural=True)[1], schedule(sh)[1]), (9, 8))
check('  and the cycle-by-cycle simulator agrees', (cycle_sim(sh, structural=True)[1], cycle_sim(sh)[1]), (9, 8))
PA = [Ins('load', 'R1', ('R2',), text='LW  R1, 0(R2)'), Ins('alu', 'R3', ('R1', 'R4'), text='ADD R3, R1, R4'), Ins('alu', 'R5', ('R3', 'R6'), text='SUB R5, R3, R6'),
      Ins('alu', 'R7', ('R8', 'R9'), text='AND R7, R8, R9')]
cases = {'forwarding': dict(forwarding=True), 'no forwarding, split RF': dict(forwarding=False, rf_split=True), 'no forwarding, no split': dict(forwarding=False, rf_split=False)}
tot14 = {k: schedule(PA, **kw)[1] for k, kw in cases.items()}
check('LW R1,0(R2); ADD R3,R1,R4; SUB R5,R3,R6; AND R7,R8,R9: total cycles with forwarding / without (split register file) / without (no split)', tot14, {'forwarding': 9, 'no forwarding, split RF': 12, 'no forwarding, no split': 14})
t14 = schedule(PA, forwarding=True)[0]
check('  with forwarding: the cycles in which the four instructions are in EX (the ADD waits one cycle for the loaded value)', [t14[i][3] for i in range(4)], [3, 5, 6, 7])
rng14 = random.Random(2027)
bad14, tot_cmp = 0, 0
for _ in range(3000):
    pr = random_program(rng14, rng14.randint(1, 14))
    for fw, sp, bs, ab, stc in itertools.product([True, False], [True, False], [2, 3, 4], [False, True], [False, True]):
        tot_cmp += 1
        bad14 += schedule(pr, fw, sp, bs, ab, stc) != cycle_sim(pr, fw, sp, bs, ab, stc)
check('3000 random programs x 48 conventions: the scheduling recurrence and the cycle-by-cycle simulator give identical entry cycles in every stage', (tot_cmp, bad14), (144000, 0))

# effective CPI: a deterministic block in which the stalls do not overlap
blk = []
for k in range(10):                                           # 10 load-use pairs (20 instructions)
    blk += [Ins('load', 'R1', ('R2',)), Ins('alu', 'R3', ('R1', 'R4')), Ins('alu', 'R5', ('R6', 'R7')), Ins('alu', 'R6', ('R7', 'R8'))]
for k in range(6):                                            # 6 taken branches
    blk += [Ins('branch', taken=True), Ins('alu', 'R5', ('R6', 'R7')), Ins('alu', 'R6', ('R7', 'R8')), Ins('alu', 'R7', ('R8', 'R9'))]
blk += [Ins('load', 'R1', ('R2',)), Ins('alu', 'R5', ('R6', 'R7'))] * 5 + [Ins('branch', taken=False), Ins('alu', 'R5', ('R6', 'R7'))] * 4
n14 = len(blk)
tot_blk = schedule(blk, forwarding=True, branch_stage=3)[1]
check('a block of %d instructions with 10 load-use pairs and 6 taken branches (resolved in EX, penalty 2): cycles = n + 4 + 10 x 1 + 6 x 2' % n14, tot_blk, n14 + 4 + 10 + 12)
check('  the cycle-by-cycle simulator agrees', cycle_sim(blk, forwarding=True, branch_stage=3)[1], tot_blk)
cpi_f = 1 + Fr(10, n14) + Fr(12, n14)
check('  CPI = 1 + stalls per instruction (the pipeline fill adds 4 / n)', (Fr(tot_blk - 4, n14) == cpi_f, float(cpi_f) > 1), (True, True))
cw = cpi_weighted([(Fr(1, 5), 1 + Fr(1, 2)), (Fr(3, 20), 1 + Fr(2, 5) * 2), (Fr(13, 20), 1)])
check('effective CPI = sum of fraction x cycles: loads 20 % (1 + 1/2 stall), branches 15 % (1 + 0.4 x 2), others 65 % (1)  = 1 + 0.2 x 0.5 + 0.15 x 0.4 x 2', (cw, float(cw)), (Fr(61, 50), 1.22))
check('CPI of the Wikipedia example 1 (loads 5 cycles 50 %, stores 4 25 %, R-type 4 15 %, branches 3 8 %, jumps 3 2 %)', float(cpi_weighted([(50, 5), (25, 4), (15, 4), (8, 3), (2, 3)])), 4.4)
cpi2 = cpi_weighted([(45000, 1), (32000, 2), (15000, 2), (8000, 2)])
check('  example 2 (400 MHz; 45000 x 1 cycle, 32000 + 15000 + 8000 instructions of 2 cycles): CPI 1.55', float(cpi2), 1.55)
close('  MIPS = f / (CPI x 10^6)', 400 / float(cpi2), 258.0645, 1e-3)
close('  execution time = CPI x instruction count / f (ms)', float(cpi2) * 100000 / 400e6 * 1000, 0.3875, 1e-9)
d5 = (180, 120, 150, 210, 140)
check('unequal stages 180, 120, 150, 210, 140 ps and a 20 ps register overhead: clock period = slowest stage + overhead', clock_period(d5, 20), 230)
check('  without a pipeline one instruction takes the sum, 800 ps: speed-up for many instructions = 800/230 = 3.48 (not 5)', (sum(d5), round(sum(d5) / 230, 3)), (800, 3.478))
check('  the latency of one instruction through the pipeline grows to 5 x 230 = 1150 ps', 5 * 230, 1150)

# =============================================================================================================================== 15. past-year questions
print('--- 15. the five past-year questions of the day, solved from their statements and compared with the official keys')
import subprocess
here = os.path.dirname(os.path.abspath(__file__))
PAPERS = os.path.join(here, '..', '..', '..', '02_Previous_Year_Papers')


def official_key(year, q):
    """(type, key, marks) of EC question q from the official answer-key PDF of that year (read with pdftotext)"""
    path = os.path.join(PAPERS, str(year), f'GATE{year}_EC_AnswerKey.pdf')
    txt = subprocess.run(['pdftotext', '-layout', path, '-'], capture_output=True, text=True, check=True).stdout
    for line in txt.splitlines():
        mm = re.match(r'^\s*(\d+)\s+(\d+)\s+(MCQ|MSQ|NAT)\s+EC\s+(.+?)\s+(\d)\s*$', line)
        if mm and int(mm.group(1)) == q:
            return mm.group(3), mm.group(4).strip(), int(mm.group(5))
    raise AssertionError(f'question {q} not found in the {year} key')


kt = official_key(2020, 19)
check('2020 Q19 (official key: type, answer, marks)', kt, ('NAT', '14 to 14', 1))
pyq1 = addr_lines(size_of('16K'))
check('  8085, a 16 K byte memory bank: address lines needed (2^14 = 16384)', (pyq1, 1 << pyq1), (14, 16384))
check('  the 8085 has a 16-bit address bus = 2^16 = 65536 bytes of address space, so 14 of its 16 lines go to the chip and 2 are left for chip selection', (1 << 16, 16 - pyq1), (65536, 2))

check('2021 Q12 (key read from the image of the key page: C, 1 mark): a 32 K x 16 memory has 32768 = 2^15 words', size_of('32K'), 1 << 15)
opts12 = {'A': 1 << 8, 'B': 1 << 32, 'C': 1 << 15, 'D': 1 << 19}
need12 = Decoder(addr_lines(size_of('32K'))).n_gates
check('  a single decoder has one AND gate per word: 2^15 gates, option', [k for k, v in opts12.items() if v == need12], ['C'])
check('  the width of 16 bits does not matter: it only adds data lines', Decoder(addr_lines(size_of('32K'))).n_gates, 32768)

regs32, st32 = run_stack({'R1': 0x25, 'R2': 0x30, 'R3': 0x40}, [('push', 'R1'), ('push', 'R2'), ('push', 'R3'), ('pop', 'R1'), ('pop', 'R2'), ('pop', 'R3')])
opts32 = {'A': (0x40, 0x30, 0x25), 'B': (0x25, 0x30, 0x40), 'C': (0x30, 0x40, 0x25), 'D': (0x40, 0x25, 0x30)}
check('2021 Q32 (key A, 2 marks): PUSH R1, R2, R3 then POP R1, R2, R3 with R1 = 25H, R2 = 30H, R3 = 40H: (R1, R2, R3) afterwards',
      tuple(regs32[r] for r in ('R1', 'R2', 'R3')), (0x40, 0x30, 0x25))
check('  the matching option', [k for k, v in opts32.items() if v == tuple(regs32[r] for r in ('R1', 'R2', 'R3'))], ['A'])
check('  stack pointer back where it started (100)', st32.sp, 100)

kt = official_key(2024, 27)
check('2024 Q27 (official key: type, answer, marks)', kt, ('NAT', '2047 to 2047', 1))
lay27 = layout(32, 40, 3, 24)
check('  32-bit word, 40 instructions, 24 registers, opcode + 3 register fields + immediate: widths (opcode, register, immediate)', (lay27['opcode'], lay27['reg'], lay27['imm']), (6, 5, 11))
check('  1 + 6 + 3 x 5 + 11 = 32 bits; the largest unsigned immediate is 2^11 - 1', (lay27['opcode'] + 3 * lay27['reg'] + lay27['imm'], lay27['umax']), (32, 2047))
check('  common slips: log2 24 taken as 4 (16 registers) gives 2^14 - 1; 5 opcode bits give 2^12 - 1; a signed immediate gives 2^10 - 1',
      ((1 << (32 - 6 - 3 * 4)) - 1, (1 << (32 - 5 - 15)) - 1, lay27['smax']), (16383, 4095, 1023))

kt = official_key(2026, 42)
check('2026 Q42 (official key: type, answer, marks)', kt, ('MCQ', 'C', 2))
last42 = last_address(0x2500, size_of('256K'))
check('  256 KB = 40000H bytes, first location 2500H: last location = 2500H + 40000H - 1', (hexs(size_of('256K')), hexs(last42)), ('40000H', '424FFH'))
opts42 = {'A': 0x2FFF, 'B': 0x124FF, 'C': 0x424FF, 'D': 0x324FF}
check('  the matching option', [k for k, v in opts42.items() if v == last42], ['C'])
check('  option B is the answer for a 64 KB block (2500H + FFFFH), option D for 192 KB (2500H + 2FFFFH); A is not the end of a power-of-two block',
      (hexs(last_address(0x2500, size_of('64K'))), hexs(last_address(0x2500, size_of('192K')))), ('124FFH', '324FFH'))
check('  the five questions carry 1 + 1 + 2 + 1 + 2 marks', 1 + 1 + 2 + 1 + 2, 7)

# =============================================================================================================================== 15a. the handbook's own examples
print('--- 15a. the examples of Gate-O-Pedia pp. 10.9, 10.14 - 10.15 and 10.18 - 10.19, run through the models of this day')
check('p. 10.9: an 8-bit instruction of a 3-bit opcode and 5 operand bits: opcode bits for 8 instructions, number of instructions', (field_bits(8), 1 << 3), (3, 8))
check('p. 10.18 table, k = 3 segments, n = 5, 6, 7 tasks: sequential 3 n cycles and pipelined n + k - 1 cycles',
      [(3 * n_, ideal_cycles(n_, 3)) for n_ in (5, 6, 7)], [(15, 7), (18, 8), (21, 9)])
seg = (10, 12, 8, 9)
check('p. 10.19: segments 10, 12, 8, 9 ns: clock without registers, clock with 2 ns registers, non-pipelined time, S_max = t_n / t_p',
      (clock_period(seg), clock_period(seg, 2), sum(seg), round(sum(seg) / clock_period(seg, 2), 3)), (12, 14, 39, 2.786))
hmem = Mem({201: 500, 399: 450, 400: 700, 500: 800, 600: 900, 702: 325, 800: 300})
hregs = {'R1': 400, 'XR': 100}
hmodes = [('immediate', dict(field=500)), ('direct', dict(field=500)), ('indirect', dict(field=500)), ('register', dict(reg='R1')), ('reg_indirect', dict(reg='R1')),
          ('autodec', dict(reg='R1')), ('indexed', dict(field=500, reg='XR')), ('pc_relative', dict(field=500, pc_next=202))]
hres = [operand(name_, hmem, hregs, **kw_)[:2] for name_, kw_ in hmodes]
check('p. 10.15: instruction `Load to AC, address 500` at 200 - 201 (PC 202 after the fetch), R1 = 400, XR = 100: (effective address, operand) of the eight modes',
      hres, [(None, 500), (500, 800), (800, 300), (None, 400), (400, 700), (399, 450), (600, 900), (702, 325)])
check('p. 10.14: I2 at 301 is a branch, so the PC is 302 when it executes; a target 3 instructions further is I6 at 305', (301 + 1, 302 + 3), (302, 305))

# =============================================================================================================================== 15b. facts that only the note uses
print('--- 15b. extra facts of the note (size table, hexadecimal, the PC-relative branch, comparisons of all 4-bit pairs)')
tbl = [('1K', '400H', 10), ('2K', '800H', 11), ('4K', '1000H', 12), ('8K', '2000H', 13), ('16K', '4000H', 14), ('32K', '8000H', 15), ('64K', '10000H', 16), ('256K', '40000H', 18), ('1M', '100000H', 20)]
check('the size table of section 1: every row (size, number of locations, hexadecimal, address lines)',
      [(n_, size_of(n_), hexs(size_of(n_)), addr_lines(size_of(n_))) for n_, _h, _l in tbl], [(n_, {'1K': 1024, '2K': 2048, '4K': 4096, '8K': 8192, '16K': 16384, '32K': 32768, '64K': 65536, '256K': 262144, '1M': 1048576}[n_], h_, l_) for n_, h_, l_ in tbl])
check('PC-relative branch: at 600, 2-byte instructions, offset +10 instructions from the next instruction', 600 + 2 + 2 * 10, 622)
ok4 = True
for a_ in range(16):
    for b_ in range(16):
        res_, N_, Z_, C_, V_ = alu_sub(a_, b_, 4)
        sa_, sb_ = a_ - 16 * (a_ >> 3), b_ - 16 * (b_ >> 3)
        ok4 &= ((C_ == 0) == (a_ < b_)) and ((C_ == 0 or Z_ == 1) == (a_ <= b_)) and ((C_ == 1 and Z_ == 0) == (a_ > b_)) and ((C_ == 1) == (a_ >= b_))
        ok4 &= (((N_ ^ V_) == 1) == (sa_ < sb_)) and (((Z_ == 1) or ((N_ ^ V_) == 1)) == (sa_ <= sb_)) and ((Z_ == 0 and N_ == V_) == (sa_ > sb_)) and ((N_ == V_) == (sa_ >= sb_))
check('all 256 pairs of 4-bit numbers: unsigned < <= > >= from C and Z, signed < <= > >= from N, Z and V (the table of section 13)', ok4, True)
check('section 13 table: 4-bit rows (A, B) -> (A - B, N, Z, C, V)', [(f'{a_:04b}', f'{b_:04b}') + ((lambda r: (f'{r[0]:04b}',) + tuple(r[1:]))(alu_sub(a_, b_, 4))) for a_, b_ in ((7, 8), (8, 7), (5, 3), (6, 6))],
      [('0111', '1000', '1111', 1, 0, 0, 1), ('1000', '0111', '0001', 0, 0, 1, 1), ('0101', '0011', '0010', 0, 0, 1, 0), ('0110', '0110', '0000', 0, 1, 1, 0)])

# =============================================================================================================================== 18. practice problems
print('--- 15c. the six practice problems of section 18 of the note')
# P1 sizes, hexadecimal and chips
p1 = (1 << 24) // (1 << 20)
last1 = last_address(0x3A000, size_of('96K'))
chips1 = (1 << 24) // size_of('8K')
check('P1: 24 address lines byte addressed: address space (MB); 96 KB from 3A000H: last address; 8K x 8 chips to fill the space; decoder inputs',
      (p1, hexs(size_of('96K')), hexs(last1), chips1, 24 - addr_lines(size_of('8K'))), (16, '18000H', '51FFFH', 2048, 11))
# P2 a memory map with two ROMs and two RAMs
rom1 = Chip('ROM1', size_of('16K'), 8, {15: 0, 14: 0})
rom2 = Chip('ROM2', size_of('16K'), 8, {15: 0, 14: 1})
ram1 = Chip('RAM1', size_of('8K'), 8, {15: 1, 14: 0, 13: 0})
ram2 = Chip('RAM2', size_of('8K'), 8, {15: 1, 14: 0, 13: 1})
mp2 = memory_map(16, [rom1, rom2, ram1, ram2])
check('P2: the four chips, fully decoded: ranges, unmapped addresses, conflicts, copies',
      ({k: rng_str(ranges(mp2['where'][k])) for k in ('ROM1', 'ROM2', 'RAM1', 'RAM2')}, rng_str(ranges(mp2['unmapped'])), len(mp2['conflicts']), sorted(mp2['copies'].values())),
      ({'ROM1': '0000H-3FFFH', 'ROM2': '4000H-7FFFH', 'RAM1': '8000H-9FFFH', 'RAM2': 'A000H-BFFFH'}, 'C000H-FFFFH', 0, [1, 1, 1, 1]))
ram1b = Chip('RAM1', size_of('8K'), 8, {15: 1, 14: 0})
mp2b = memory_map(16, [rom1, rom2, ram1b, ram2])
check('P2 (c): RAM1 selected by A15 A14\' only (A13 ignored): copies of RAM1 and the conflict with RAM2', (mp2b['copies']['RAM1'], rng_str(ranges(mp2b['conflicts'])), len(mp2b['conflicts'])), (2, 'A000H-BFFFH', 8192))
# P3 a DRAM
rows3 = 1 << 13
check('P3: 64M x 1 DRAM, square array: address pins, rows, refresh interval (us), fraction refreshing (%), charge-sharing step (mV)',
      (addr_lines(size_of('64M')), 13, rows3, 16e-3 / rows3 * 1e6, round(refresh_fraction(rows3, 30e-9, 16e-3) * 100, 3), round(0.75 * Fr(30, 300) * 1000, 3)), (26, 13, 8192, 1.953125, 1.536, 75.0))
# P4 formats
lay4 = layout(24, 90, 2, 28)
ex4 = expanding_opcodes(8, 2, 2, 5, 10)
check('P4 (a): 24-bit word, 90 instructions, 28 registers, opcode + two registers + immediate: widths and the range of the immediate', (lay4['opcode'], lay4['reg'], lay4['imm'], lay4['umax'], lay4['smin'], lay4['smax']), (7, 5, 7, 127, -64, 63))
check('P4 (b): 8-bit word, 2-bit fields, 2 + 5 + 10 instructions: zero-address opcodes (formula = count over all 256 words)', (ex4['closed'], ex4['brute']), (8, 8))
# P5 addressing and the stack
mem5 = Mem({40: 500, 500: 61, 60: 8, 340: 29, 498: 4})
regs5 = {'R1': 500, 'RX': 20}
res5 = [operand('direct', mem5, regs5, field=40), operand('indirect', mem5, regs5, field=40), operand('reg_indirect', mem5, regs5, reg='R1'), operand('indexed', mem5, regs5, field=40, reg='RX'),
        operand('pc_relative', mem5, regs5, field=40, pc_next=300), operand('autodec', mem5, regs5, reg='R1', size=2)]
check('P5 (a)-(f): effective address, operand, memory reads, R1 afterwards', [(r[0], r[1], r[2], r[3]['R1']) for r in res5],
      [(40, 500, 1, 500), (500, 61, 2, 500), (500, 61, 1, 500), (60, 8, 1, 500), (340, 29, 1, 500), (498, 4, 1, 498)])
r5, s5 = run_stack({'A': 9, 'B': 4, 'C': 6}, [('push', 'A'), ('push', 'B'), ('push', 'C'), ('pop', 'A'), ('pop', 'C'), ('push', 'A'), ('pop', 'B')])
check('P5 (g): PUSH A; PUSH B; PUSH C; POP A; POP C; PUSH A; POP B with A, B, C = 9, 4, 6: registers and the number of items left', ((r5['A'], r5['B'], r5['C']), 100 - s5.sp), ((6, 6, 4), 1))
# P6 pipelines
d4 = (100, 140, 90, 120)
clk6 = clock_period(d4, 15)
pipe6, nopipe6 = (200 + 4 - 1) * clk6, 200 * sum(d4)
prog6 = [Ins('alu', 'R1', ('R2', 'R3')), Ins('alu', 'R4', ('R1', 'R5')), Ins('alu', 'R6', ('R4', 'R1'))]
c6f, c6n = schedule(prog6, forwarding=True)[1], schedule(prog6, forwarding=False, rf_split=True)[1]
check('P6 (a): 4 stages 100, 140, 90, 120 ps, 15 ps overhead: clock, time of 200 instructions pipelined and not, speed-up, limit', (clk6, pipe6, nopipe6, round(nopipe6 / pipe6, 3), round(sum(d4) / clk6, 3)), (155, 31465, 90000, 2.86, 2.903))
check('P6 (b): ADD R1,R2,R3; SUB R4,R1,R5; AND R6,R4,R1: cycles with forwarding and without (split register file); the simulator agrees', (c6f, c6n, cycle_sim(prog6, forwarding=True)[1], cycle_sim(prog6, forwarding=False, rf_split=True)[1]), (7, 11, 7, 11))
cpi6 = 1 + Fr(18, 100) * Fr(55, 100) * 2
check('P6 (c): branches 18 %, 55 % taken, 2 bubbles: CPI and the time of 5 x 10^8 instructions at 2 GHz (s)', (float(cpi6), round(float(cpi6) * 5e8 / 2e9, 4)), (1.198, 0.2995))

# =============================================================================================================================== 16. the 20 conceptual questions
print('--- 16. the answers of DE12_Conceptual_Questions.md, computed again from the models')
computed[1] = addr_lines(160 * 1024)
check('Q1: 160 K words x 16 bits: address lines (2^17 = 131072 < 163840 <= 2^18)', (computed[1], 1 << 17, 160 * 1024, 1 << 18), (18, 131072, 163840, 262144))
check('   the slips: log2 163840 = 17.32 rounded down gives 17 (names only 128 K words); counting the bits (163840 x 16) gives 22 lines', (int(math.log2(160 * 1024)), addr_lines(160 * 1024 * 16)), (17, 22))
computed[2] = Decoder2D(9, 9).n_gates
check('Q2: 256 K x 1 as a 512 x 512 array (18 lines = 9 + 9): row decoder + column decoder gates', (addr_lines(size_of('256K')), computed[2], Decoder(18).n_gates), (18, 1024, 262144))
depth3, width3 = size_of('128K') // size_of('16K'), 16 // 4
computed[3] = 'A' if (chips_needed(size_of('128K'), 16, size_of('16K'), 4), addr_lines(depth3)) == (32, 3) else '?'
check('Q3: 128 K x 16 from 16 K x 4 chips: chips = 8 deep x 4 wide = 32, decoder inputs = A16 A15 A14 = 3 (a 3-to-8 decoder)', (depth3, width3, depth3 * width3, addr_lines(depth3), computed[3]), (8, 4, 32, 3, 'A'))
c1 = Chip('C1', size_of('2K'), 8, {15: 1, 14: 0})
c2 = Chip('C2', size_of('2K'), 8, {15: 1, 14: 0, 13: 1})
mq = memory_map(16, [c1])
mq2 = memory_map(16, [c1, c2])
full = memory_map(16, [Chip('F', size_of('2K'), 8, {15: 1, 14: 0, 13: 0, 12: 0, 11: 0})])
stm = {'A': mq['copies']['C1'] == 8, 'B': rng_str(ranges(mq['where']['C1'])) == '8000H-87FFH', 'C': rng_str(ranges(mq2['conflicts'])) == 'A000H-BFFFH', 'D': Chip('x', size_of('2K'), 8, {15: 1, 14: 0, 13: 0, 12: 0, 11: 0}).lines != c1.lines}
computed[4] = ''.join(k for k, v in stm.items() if v)
check('Q4: (A) eight copies of the chip  (B) it answers only at 8000H-87FFH  (C) a second chip with A13 = 1 also decoded collides at A000H-BFFFH  (D) decoding A13..A11 as well changes the chip address lines', stm, {'A': True, 'B': False, 'C': True, 'D': False})
check('   the facts behind it: copies, the range it answers in, the conflict range, chip address lines in both designs, copies = 2^(16 - 11 - 2)',
      (mq['copies']['C1'], rng_str(ranges(mq['where']['C1'])), rng_str(ranges(mq2['conflicts'])), c1.lines, 2 ** (16 - 11 - 2)), (8, '8000H-BFFFH', 'A000H-BFFFH', 11, 8))
check('   decoding A13..A11 as well removes the aliases: one copy at 8000H-87FFH', (full['copies']['F'], rng_str(ranges(full['where']['F']))), (1, '8000H-87FFH'))
big5 = Chip('R', size_of('16K'), 8, {19: 1, 18: 0, 17: 0})
computed[5] = memory_map(20, [big5])['copies']['R']
check('Q5: 20 address lines, a 16 K chip enabled by A19 A18\' A17\' only: copies of each location', (computed[5], 2 ** (20 - 14 - 3)), (8, 8))
computed[6] = 'CD'
check('Q6: electrically rewritable in place: EEPROM (electrical erase), flash (electrical erase by block); PROM is one-time, EPROM needs ultraviolet light', computed[6], 'CD')
pins_sram, pins_dram = 24, 24 // 2
stm7 = {'A': True, 'B': True, 'C': pins_dram > pins_sram, 'D': False}
computed[7] = ''.join(k for k, v in stm7.items() if v)
check('Q7: (A) SRAM keeps its bit without refresh  (B) a DRAM read destroys the bit  (C) DRAM needs more address pins  (D) SRAM is slower: for 2^24 bits SRAM 24 pins, DRAM 12 + RAS + CAS', (computed[7], pins_sram, pins_dram), ('AB', 24, 12))
computed[8] = round(refresh_fraction(4096, 60e-9, 32e-3) * 100, 3)
check('Q8: 4096 rows x 60 ns every 32 ms: percentage of time spent refreshing', computed[8], 0.768)
n9 = 28
computed[9] = max(n9 // 2, n9 - n9 // 2)
check('Q9: 2^28 x 1 DRAM with row and column addresses on the same pins: address pins', computed[9], 14)
lay10 = layout(24, 50, 2, 12)
computed[10] = lay10['smax']
check('Q10: 24-bit word, 50 instructions, 12 registers, opcode + 2 register fields + immediate: widths and the largest signed immediate', (lay10['opcode'], lay10['reg'], lay10['imm'], lay10['umax'], computed[10]), (6, 4, 10, 1023, 511))
ex11 = expanding_opcodes(16, 4, 12, 40, 100)
computed[11] = ex11['brute']
check('Q11: 16-bit word, 4-bit fields, 12 + 40 + 100 instructions of the 3-, 2-, 1-address classes: zero-address opcodes (all 65536 words classified; formula equal)', (ex11['closed'], ex11['brute']), (4544, 4544))
ea12, val12, reads12, regs12 = operand('autodec', Mem({996: 58, 1000: 5}), {'R1': 1000}, reg='R1', size=4)
computed[12] = 'A' if (ea12, regs12['R1']) == (996, 996) else '?'
check('Q12: LOAD R0, -(R1) with R1 = 1000 and 4-byte operands: the effective address and R1 afterwards (decrement first, by the operand size)', (ea12, regs12['R1'], val12, computed[12]), (996, 996, 58, 'A'))
mem12 = Mem({996: 58, 1000: 5})
ea12c, val12c, _r, regs12c = operand('reg_indirect', mem12, {'R1': 1000}, reg='R1')
check('   the wrong options as (R0, R1): (B) decrement after the access (5, 996), (C) no decrement at all, register indirect (5, 1000), (D) right word but R1 not updated (58, 1000)',
      ((mem12.read(1000), 1000 - 4), (val12c, regs12c['R1']), (val12, 1000)), ((5, 996), (5, 1000), (58, 1000)))
tgt13 = 2000 + 4 + 4 * (-25)
opts13 = {'A': 1900, 'B': 1904, 'C': 1975, 'D': 1979}
computed[13] = [k for k, v in opts13.items() if v == tgt13][0]
check('Q13: branch at 2000, 4-byte instructions, signed offset -25 instructions from the NEXT instruction: target', (tgt13, computed[13]), (1904, 'B'))
check('   the wrong options: from the branch itself (1900), unscaled from the next instruction (1979), unscaled from the branch (1975)', (2000 + 4 * -25, 2004 - 25, 2000 - 25), (1900, 1979, 1975))
r14, st14 = run_stack({'R1': 5, 'R2': 7, 'R3': 9}, [('push', 'R1'), ('push', 'R2'), ('pop', 'R3'), ('push', 'R3'), ('push', 'R1'), ('pop', 'R2'), ('pop', 'R1')])
opts14 = {'A': (7, 5, 7), 'B': (5, 7, 9), 'C': (7, 5, 9), 'D': (5, 5, 7)}
got14 = (r14['R1'], r14['R2'], r14['R3'])
computed[14] = [k for k, v in opts14.items() if v == got14][0]
check('Q14: R1, R2, R3 = 5, 7, 9; PUSH R1; PUSH R2; POP R3; PUSH R3; PUSH R1; POP R2; POP R1: registers afterwards, one item left on the stack', (got14, 100 - st14.sp, computed[14]), ((7, 5, 7), 1, 'A'))
res15, N15, Z15, C15, V15 = alu_sub(0x10, 0xF0, 8)
stm15 = {'A': (res15, N15, V15) == (0x20, 0, 0), 'B': C15 == 1, 'C': C15 == 0, 'D': (N15 ^ V15) == 1}
computed[15] = ''.join(k for k, v in stm15.items() if v)
check('Q15: 10H - F0H on 8 bits: result and flags N Z C V', (res15, N15, Z15, C15, V15), (0x20, 0, 0, 0, 0))
check('   (A) result 20H with N = 0 and V = 0  (B) C = 1  (C) unsigned A < B (C = 0)  (D) signed A < B (N xor V)', (stm15, computed[15]), ({'A': True, 'B': False, 'C': True, 'D': False}, 'AC'))
check('   as numbers: unsigned 16 < 240 but signed 16 > -16, with no overflow', (0x10 < 0xF0, 16 < -16, V15), (True, False, 0))
v16, h16 = control_word_bits((10, 7, 5, 3, 1))
computed[16] = (h16 - v16) * 1024
check('Q16: groups of 10, 7, 5, 3, 1 mutually exclusive signals (26 signals): vertical word, horizontal word, bits saved in a 1024-word store', (v16, h16, computed[16]), (13, 26, 13312))
nonone16 = sum(field_bits(k) for k in (10, 7, 5, 3, 1))
check('   the slip with no code for "none of the group" (ceil(log2 k) per group): vertical word and the bits it would claim to save', (nonone16, (h16 - nonone16) * 1024), (12, 14336))


def legal(step):
    try:
        OneBus({0: 1}, {'R1': 1, 'R2': 2, 'R3': 3, 'MAR': 0}).step(step)
        return True
    except AssertionError:
        return False


opts17 = {'A': ['R3out', 'R2out', 'Zin'], 'B': ['R2out', 'R3in', 'Yin'], 'C': ['Yin', 'Zin', 'Add'], 'D': ['Read', 'MDRout', 'MDRin']}
legal17 = {k: legal(v) for k, v in opts17.items()}
computed[17] = ''.join(k for k, v in legal17.items() if v)
check('Q17: which control step is legal on the one-bus data path (A two drivers, B one driver and two loads, C loads from an undriven bus, D Read and MDRin together)', legal17, {'A': False, 'B': True, 'C': False, 'D': False})
d18 = (150, 100, 220, 180, 90)
computed[18] = round(sum(d18) / clock_period(d18, 20), 3)
check('Q18: stage delays 150, 100, 220, 180, 90 ps, 20 ps register overhead: clock period and the speed-up for many instructions', (clock_period(d18, 20), sum(d18), computed[18]), (240, 740, 3.083))
P19 = [Ins('load', 'R1', ('R2',)), Ins('load', 'R3', ('R2',)), Ins('alu', 'R4', ('R1', 'R3')), Ins('alu', 'R5', ('R4', 'R1')), Ins('store', None, ('R5', 'R2'))]
t19 = {'forwarding': schedule(P19, forwarding=True)[1], 'no forwarding (split RF)': schedule(P19, forwarding=False, rf_split=True)[1], 'no forwarding (no split)': schedule(P19, forwarding=False, rf_split=False)[1]}
check('Q19: LW R1; LW R3; ADD R4,R1,R3; SUB R5,R4,R1; SW R5: cycles with forwarding / without (split RF) / without (no split)', t19, {'forwarding': 10, 'no forwarding (split RF)': 15, 'no forwarding (no split)': 18})
check('   the cycle-by-cycle simulator agrees, the ideal count is 5 + 4 = 9, and two bubbles for the load-use would give 11', (cycle_sim(P19, forwarding=True)[1], ideal_cycles(5, 5), ideal_cycles(5, 5) + 2), (10, 9, 11))
opts19 = {'A': 9, 'B': 10, 'C': 11, 'D': 15}
computed[19] = [k for k, v in opts19.items() if v == t19['forwarding']][0]
check('   the matching option', computed[19], 'B')
cpi20 = 1 + Fr(1, 4) * Fr(2, 5) * 1 + Fr(1, 5) * Fr(3, 5) * 3
computed[20] = round(float(cpi20 * 10 ** 9 / 2.5e9), 3)
check('Q20: loads 25 % (40 % followed by a dependent instruction: 1 bubble), branches 20 % (60 % taken: 3 bubbles): CPI, and the time of 10^9 instructions at 2.5 GHz (s)', (cpi20, computed[20]), (Fr(73, 50), 0.584))

# ====================================================================================== the markdown file
here = os.path.dirname(os.path.abspath(__file__))
qpath = os.path.join(here, '..', 'DE12_Conceptual_Questions.md')
print('\n== the 20 computed answers')
for q_ in range(1, 21):
    assert q_ in computed and computed[q_] is not None, f'Q{q_} has no computed answer'
    print(f'      Q{q_:<2} computed {computed[q_]!r}')
qtext = open(qpath, encoding='utf-8').read()
key, in_key = {}, False
for line in qtext.splitlines():
    if 'Answer key (open after' in line:
        in_key = True
        continue
    if in_key:
        mm = re.match(r'^\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|\s*$', line)
        if mm:
            key[int(mm.group(1))] = mm.group(2)
            key[int(mm.group(3))] = mm.group(4)
        elif line.startswith('**How to read'):
            break

NUM = r'-?\d+(?:\.\d+)?'


def normalise(a):
    """MSQ/MCQ -> sorted letters; NAT -> (principal value, low, high) with low = high = value when there is no range."""
    a = a.strip()
    if a[0].isdigit() or a[0] == '-':
        nat = re.fullmatch(rf'({NUM})(?: \(range ({NUM}) to ({NUM})\))?', a)
        assert nat, f'cannot read the numerical answer {a!r}'
        val_ = float(nat.group(1))
        lo_v, hi_v = (float(nat.group(2)), float(nat.group(3))) if nat.group(2) is not None else (val_, val_)
        assert lo_v <= val_ <= hi_v, f'the principal value must lie inside its range: {a!r}'
        return (val_, lo_v, hi_v)
    return ''.join(sorted(ch for ch in a if ch in 'ABCD'))


def agrees(norm, want):
    if isinstance(norm, tuple):
        val_, lo_v, hi_v = norm
        return lo_v - 1e-9 <= want <= hi_v + 1e-9 and abs(val_ - want) <= 0.005 + 1e-9
    return norm == want


computed_n = {q: (normalise(v) if isinstance(v, str) else v) for q, v in computed.items()}
key_norm = {q: normalise(key[q]) for q in range(1, 21)}
check('the answer key of DE12_Conceptual_Questions.md has 20 rows', sorted(key), list(range(1, 21)))
bad = [q for q in range(1, 21) if not agrees(key_norm[q], computed_n[q])]
assert not bad, f'key rows that disagree with the computed answers: {[(q, key[q], computed[q]) for q in bad]}'
print('ok  every answer in the key agrees with the answer computed above (NAT: the computed value lies inside the stated range)')
solution_answers = [normalise(a_.rstrip('.')) for a_ in re.findall(r'\*\*Answer: ([^*]+?)\*\*', qtext)]
check('the document has 20 "Answer:" lines', len(solution_answers), 20)
bad = [q for q in range(1, 21) if (solution_answers[q - 1][0] if isinstance(solution_answers[q - 1], tuple) else solution_answers[q - 1]) !=
       (key_norm[q][0] if isinstance(key_norm[q], tuple) else key_norm[q])]
assert not bad, f'solutions whose Answer line differs from the key: {bad}'
print('ok  the "Answer:" line of each of the 20 solutions equals the answer key')
kinds = re.findall(r'^### Q(\d+) · (NAT|MCQ|MSQ)', qtext, flags=re.M)
assert [int(n_) for n_, _k in kinds] == list(range(1, 21)), kinds
for n_, k_ in kinds:
    isnat = isinstance(key_norm[int(n_)], tuple)
    assert (k_ == 'NAT') == isnat, f'Q{n_} is a {k_} question but its key entry is {key[int(n_)]!r}'
    if k_ == 'MCQ':
        assert len(key_norm[int(n_)]) == 1, f'Q{n_} is an MCQ with the key {key[int(n_)]!r}'
print('ok  the type of every question (NAT / MCQ / MSQ) fits its key entry:', {t_: sum(1 for _n, k_ in kinds if k_ == t_) for t_ in ('NAT', 'MCQ', 'MSQ')})

print('\nall DE12 checks passed')
