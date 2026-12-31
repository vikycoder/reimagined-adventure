"""Models for Day 12 (semiconductor memories and computer organisation).  verify_de12.py and make_figures_de12.py both import this file, so a figure
and a check can never disagree.

    1  sizes and addresses       size_of, addr_lines, last_address, hexs
    2  decoders                  Decoder (2^n AND gates), Decoder2D (row x column)
    3  chip-select logic         Chip, memory_map (enumerates every CPU address), chips_needed
    4  ROM                       Rom (contents, size, number of programmed cells)
    5  SRAM cell                 Cmos (square-law inverter), latch_states (the three crossings of the two transfer curves)
    6  DRAM                      charge_share, retention, refresh_fraction, dram_split
    7  instruction formats       field_bits, layout, expanding_opcodes (brute force over every instruction word)
    8  addressing modes          Mem (counts reads), operand;  Toy (an accumulator machine that counts its memory accesses)
    9  stack                     Stack, run_stack, rpn
    10 ALU and flags             alu_add, alu_sub, overflow_by_carries
    11 data path                 OneBus (one internal bus), ThreeBus, the step lists FETCH / EXEC
    12 control unit              MicroMachine (a control store walked by a micro-program counter), control_word_bits
    13 pipelining                Ins, schedule (recurrence), cycle_sim (cycle-by-cycle), closed forms, CPI

Everything is plain Python (integers and Fractions); nothing is taken from a formula unless the matching check compares it with a simulation.
"""
import itertools
import math
import random
from fractions import Fraction as Fr

# ------------------------------------------------------------------------------------------------------------------ 1. sizes and addresses

PREFIX = {'': 1, 'K': 1 << 10, 'M': 1 << 20, 'G': 1 << 30}


def size_of(text):
    """'256K' -> 262144, '16 K' -> 16384, '4M' -> 4194304 (K = 2^10, as in every GATE question)"""
    t = text.replace(' ', '').upper()
    if t[-1] in 'KMG':
        return int(t[:-1]) * PREFIX[t[-1]]
    return int(t)


def addr_lines(n_locations):
    """the smallest n with 2^n >= n_locations: the number of address lines of a memory with n_locations words"""
    assert n_locations >= 1
    return (n_locations - 1).bit_length()


def last_address(first, n_locations):
    return first + n_locations - 1


def hexs(v, digits=None):
    s = format(v, 'X')
    return (s.zfill(digits) if digits else s) + 'H'


# ------------------------------------------------------------------------------------------------------------------ 2. decoders

class Decoder:
    """An n-to-2^n decoder built as 2^n AND gates.  Gate k has n inputs: A_i for the bits of k that are 1 and A_i' for those that are 0."""

    def __init__(self, n):
        self.n = n
        self.gates = [tuple((i, (k >> i) & 1) for i in range(n)) for k in range(1 << n)]      # (address bit, required value)

    @property
    def n_gates(self):
        return len(self.gates)

    @property
    def n_gate_inputs(self):
        return sum(len(g) for g in self.gates)

    def outputs(self, addr):
        bits = [(addr >> i) & 1 for i in range(self.n)]
        return [int(all(bits[i] == v for i, v in g)) for g in self.gates]


class Decoder2D:
    """A row decoder on the high r bits and a column decoder on the low c bits; the cell (row, col) is selected where its row line and column line
    are both 1.  `n_gates` counts the gates of the two decoders only (the cross-point of every cell is part of the cell array)."""

    def __init__(self, r, c):
        self.r, self.c = r, c
        self.row, self.col = Decoder(r), Decoder(c)

    @property
    def n_gates(self):
        return self.row.n_gates + self.col.n_gates

    def selected_cells(self, addr):
        rows = self.row.outputs(addr >> self.c)
        cols = self.col.outputs(addr & ((1 << self.c) - 1))
        return [(i, j) for i, a in enumerate(rows) if a for j, b in enumerate(cols) if b]


# ------------------------------------------------------------------------------------------------------------------ 3. chip select and memory maps

class Chip:
    """`words` x `width` chip whose address pins are the low addr_lines(words) bits of the CPU address.  `select` = {address bit: required value}:
    the chip is enabled when every listed bit has its required value (an AND of address bits and complements, i.e. one output of a decoder)."""

    def __init__(self, name, words, width, select):
        self.name, self.words, self.width, self.select = name, words, width, dict(select)
        self.lines = addr_lines(words)
        assert all(b >= self.lines for b in self.select), 'chip-select bits must lie above the chip\'s own address lines'

    def enabled(self, addr):
        return all(((addr >> b) & 1) == v for b, v in self.select.items())


def ranges(addrs):
    """[3, 4, 5, 9, 10] -> [(3, 5), (9, 10)]"""
    out = []
    for a in sorted(addrs):
        if out and a == out[-1][1] + 1:
            out[-1] = (out[-1][0], a)
        else:
            out.append((a, a))
    return out


def memory_map(n_addr, chips):
    """Enumerate all 2^n_addr CPU addresses.  Returns {'where': {name: [addresses]}, 'unmapped': [...], 'conflicts': [...], 'copies': {name: int}}
    `copies` = how many CPU addresses reach the same chip location (1 = no aliases)."""
    where = {c.name: [] for c in chips}
    unmapped, conflicts = [], []
    for a in range(1 << n_addr):
        hit = [c for c in chips if c.enabled(a)]
        for c in hit:
            where[c.name].append(a)
        if not hit:
            unmapped.append(a)
        elif len(hit) > 1:
            conflicts.append(a)
    copies = {}
    for c in chips:
        n = len(where[c.name])
        assert n % c.words == 0
        copies[c.name] = n // c.words
    return {'where': where, 'unmapped': unmapped, 'conflicts': conflicts, 'copies': copies}


def chips_needed(words, width, chip_words, chip_width):
    assert words % chip_words == 0 and width % chip_width == 0
    return (words // chip_words) * (width // chip_width)


# ------------------------------------------------------------------------------------------------------------------ 4. ROM

class Rom:
    """A ROM with n_in address lines and n_out data lines that stores the table of f: it is a decoder (2^n_in minterms) followed by an OR array."""

    def __init__(self, n_in, n_out, f):
        self.n_in, self.n_out = n_in, n_out
        self.words = [f(a) for a in range(1 << n_in)]
        assert all(0 <= w < (1 << n_out) for w in self.words)

    @property
    def bits(self):
        return (1 << self.n_in) * self.n_out

    def read(self, a):
        return self.words[a]

    def programmed_cells(self):
        return sum(bin(w).count('1') for w in self.words)


# ------------------------------------------------------------------------------------------------------------------ 5. SRAM cell: two cross-coupled inverters

class Cmos:
    """CMOS inverter with square-law transistors (triode and saturation, channel-length modulation `lam`); `vtc(vin)` is solved by bisection on I_n = I_p."""

    def __init__(self, vdd=1.8, vtn=0.5, vtp=0.5, kn=1.0, kp=1.0, lam=0.1):
        self.vdd, self.vtn, self.vtp, self.kn, self.kp, self.lam = vdd, vtn, vtp, kn, kp, lam

    def _i(self, k, vgs, vds, vt):
        vov = vgs - vt
        if vov <= 0 or vds <= 0:
            return 0.0
        base = k * (vov * vds - vds * vds / 2) if vds < vov else k / 2 * vov * vov
        return base * (1 + self.lam * vds)

    def vtc(self, vin):
        if vin <= self.vtn:
            return self.vdd
        if vin >= self.vdd - self.vtp:
            return 0.0
        lo, hi = 0.0, self.vdd
        for _ in range(90):
            mid = (lo + hi) / 2
            g = self._i(self.kn, vin, mid, self.vtn) - self._i(self.kp, self.vdd - vin, self.vdd - mid, self.vtp)
            if g > 0:
                hi = mid
            else:
                lo = mid
        return (lo + hi) / 2

    def slope(self, v, d=1e-5):
        return (self.vtc(v + d) - self.vtc(v - d)) / (2 * d)

    def latch_states(self, n=3601):
        """The points where Q = f(f(Q)) for two identical inverters in a ring: returns [(Q, loop_gain, stable)], sorted by Q.  loop_gain = f'(f(Q)) f'(Q);
        a state is stable when abs(loop_gain) < 1."""
        f = self.vtc

        def h(q):
            return f(f(q)) - q

        roots = []
        if abs(h(0.0)) < 1e-12:
            roots.append(0.0)
        xs = [self.vdd * i / (n - 1) for i in range(n)]
        for a, b in zip(xs[:-1], xs[1:]):
            ha, hb = h(a), h(b)
            if a > 0 and ha == 0.0:
                roots.append(a)
            elif ha * hb < 0:
                lo, hi = a, b
                for _ in range(80):
                    mid = (lo + hi) / 2
                    if h(lo) * h(mid) <= 0:
                        hi = mid
                    else:
                        lo = mid
                roots.append((lo + hi) / 2)
        if abs(h(self.vdd)) < 1e-12:
            roots.append(self.vdd)
        out = []
        for q in roots:
            if q <= 1e-9 or q >= self.vdd - 1e-9:
                gain = 0.0                                # the inverter is cut off at both ends: slope exactly 0
            else:
                gain = self.slope(f(q)) * self.slope(q)
            out.append((q, gain, abs(gain) < 1))
        return out


def latch_flow(cm, q, qb, dt=0.01, steps=1500):
    """The two inverters of the latch as a first-order system (each output follows the other inverter's transfer curve with one time constant):
    dQ/dt = f(Q') - Q and dQ'/dt = f(Q) - Q' (time in units of that time constant).  Explicit Euler; returns the list of (Q, Q') points."""
    path = [(q, qb)]
    for _ in range(steps):
        q, qb = q + dt * (cm.vtc(qb) - q), qb + dt * (cm.vtc(q) - qb)
        path.append((q, qb))
    return path


# ------------------------------------------------------------------------------------------------------------------ 6. DRAM

def charge_share(cs, cbl, vcell, vpre):
    """bit-line voltage change when the access transistor connects a cell (cs, vcell) to a pre-charged bit line (cbl, vpre): the total charge is shared"""
    return (cs * vcell + cbl * vpre) / (cs + cbl) - vpre


def retention(cs, dv, ileak):
    """time for a leakage current ileak to remove the charge cs*dv (constant-current approximation)"""
    return cs * dv / ileak


def refresh_fraction(rows, t_row, t_ref):
    """fraction of the time spent refreshing when every one of `rows` rows needs `t_row` seconds every `t_ref` seconds"""
    return rows * t_row / t_ref


def dram_split(addr, row_bits, col_bits):
    """the multiplexed address: the row half is latched on RAS, the column half on CAS"""
    assert 0 <= addr < (1 << (row_bits + col_bits))
    return addr >> col_bits, addr & ((1 << col_bits) - 1)


# ------------------------------------------------------------------------------------------------------------------ 7. instruction formats

def field_bits(n):
    """bits needed to give n different things (opcodes, registers) a code each"""
    return addr_lines(n)


def layout(total, opcode_n, reg_fields, reg_n):
    """fixed-length format: opcode + reg_fields register fields + one immediate; returns the widths and the immediate range"""
    op, rb = field_bits(opcode_n), field_bits(reg_n)
    imm = total - op - reg_fields * rb
    assert imm >= 1
    return {'opcode': op, 'reg': rb, 'imm': imm, 'umax': (1 << imm) - 1, 'smin': -(1 << (imm - 1)), 'smax': (1 << (imm - 1)) - 1}


def expanding_opcodes(L, a, x3, x2, x1):
    """Instruction word of L bits; operand fields are a bits wide.  3-address instructions use the top L-3a bits as opcode and keep x3 of the 2^(L-3a)
    patterns; the remaining patterns are extended by one operand field (a bits) to give opcodes of the 2-address class, and so on.
    Returns the number of free 0-address opcodes found by BRUTE FORCE over every one of the 2^L instruction words, and the closed form."""
    o3 = L - 3 * a
    assert o3 >= 1
    # closed form
    e3 = (1 << o3) - x3
    e2 = e3 * (1 << a) - x2
    e1 = e2 * (1 << a) - x1
    closed = e1 * (1 << a)
    # brute force: classify every word by its prefix
    pat3 = set()
    pat2 = set()
    pat1 = set()
    pat0 = set()
    esc3 = []                                         # the escape prefixes of the top level are the patterns >= x3
    for word in range(1 << L):
        p3 = word >> (L - o3)
        if p3 < x3:
            pat3.add(p3)                              # a 3-address instruction
            continue
        p2 = word >> (L - o3 - a)                     # the escape prefix extended by one operand field
        idx2 = (p3 - x3) * (1 << a) + (p2 & ((1 << a) - 1))
        if idx2 < x2:
            pat2.add(p2)
            continue
        p1 = word >> (L - o3 - 2 * a)
        idx1 = (idx2 - x2) * (1 << a) + (p1 & ((1 << a) - 1))
        if idx1 < x1:
            pat1.add(p1)
            continue
        pat0.add(word >> (L - o3 - 3 * a) if L - o3 - 3 * a >= 0 else word)
    # the 0-address class: the opcode is the whole word minus nothing (o3 + 3a == L)
    assert o3 + 3 * a == L
    return {'closed': closed, 'brute': len(pat0), 'n3': len(pat3), 'n2': len(pat2), 'n1': len(pat1)}


# ------------------------------------------------------------------------------------------------------------------ 8. addressing modes

class Mem:
    """memory that counts its reads"""

    def __init__(self, contents):
        self.m = dict(contents)
        self.reads = 0

    def read(self, a):
        self.reads += 1
        return self.m[a]


def operand(mode, mem, regs, field=None, reg=None, pc_next=None, size=1):
    """Fetch the operand of one instruction.  Returns (effective address or None, value, memory reads for the operand, registers after).
    regs is changed only by auto-increment / auto-decrement (on a copy)."""
    regs = dict(regs)
    r0 = mem.reads
    ea = None
    if mode == 'immediate':
        val = field
    elif mode == 'direct':
        ea = field
        val = mem.read(ea)
    elif mode == 'indirect':
        ea = mem.read(field)
        val = mem.read(ea)
    elif mode == 'register':
        val = regs[reg]
    elif mode == 'reg_indirect':
        ea = regs[reg]
        val = mem.read(ea)
    elif mode in ('indexed', 'base_disp'):
        ea = field + regs[reg]
        val = mem.read(ea)
    elif mode == 'pc_relative':
        ea = pc_next + field
        val = mem.read(ea)
    elif mode == 'autoinc':
        ea = regs[reg]
        val = mem.read(ea)
        regs[reg] += size
    elif mode == 'autodec':
        regs[reg] -= size
        ea = regs[reg]
        val = mem.read(ea)
    else:
        raise ValueError(mode)
    return ea, val, mem.reads - r0, regs


# ------------------------------------------------------------------------------------------------------------------ 8b. the instruction cycle

class Toy:
    """A word-addressed accumulator machine with direct addressing.  An instruction is a tuple (op, address) stored in memory.  Every instruction cycle
    fetches (MAR <- PC; MDR <- M[MAR]; IR <- MDR; PC <- PC + 1) and then executes; `accesses` counts the memory reads and writes."""

    def __init__(self, mem):
        self.mem = dict(mem)
        self.pc = 0
        self.acc = 0
        self.accesses = 0
        self.cycles = 0
        self.halted = False
        self.trace = []

    def _read(self, a):
        self.accesses += 1
        return self.mem[a]

    def step(self):
        ir = self._read(self.pc)
        self.pc += 1
        op = ir[0]
        a = ir[1] if len(ir) > 1 else None
        if op == 'LOAD':
            self.acc = self._read(a)
        elif op == 'ADD':
            self.acc += self._read(a)
        elif op == 'SUB':
            self.acc -= self._read(a)
        elif op == 'STORE':
            self.accesses += 1
            self.mem[a] = self.acc
        elif op == 'JMP':
            self.pc = a
        elif op == 'JZ':
            if self.acc == 0:
                self.pc = a
        elif op == 'HALT':
            self.halted = True
        else:
            raise ValueError(op)
        self.cycles += 1
        self.trace.append((self.cycles, ir, self.pc, self.acc, self.accesses))

    def run(self, limit=100000):
        while not self.halted and self.cycles < limit:
            self.step()
        return self


# ------------------------------------------------------------------------------------------------------------------ 9. stack

class Stack:
    """full-descending stack in word-addressed memory: SP points at the top item; PUSH: SP <- SP - 1, then store; POP: load, then SP <- SP + 1"""

    def __init__(self, sp, unit=1):
        self.mem = {}
        self.sp = sp
        self.unit = unit                  # the size of one stack item in address units (1 for a word-addressed memory, 4 for 32-bit words in bytes)
        self.trace = []

    def push(self, v):
        self.sp -= self.unit
        self.mem[self.sp] = v
        self.trace.append(('push', v, self.sp))

    def pop(self):
        v = self.mem[self.sp]
        self.trace.append(('pop', v, self.sp))
        self.sp += self.unit
        return v


def run_stack(regs, prog, sp=100, unit=1):
    """prog = [('push', 'R1'), ('pop', 'R2'), ...]; returns (registers, Stack)"""
    regs = dict(regs)
    st = Stack(sp, unit)
    for op, r in prog:
        if op == 'push':
            st.push(regs[r])
        else:
            regs[r] = st.pop()
    return regs, st


def rpn(tokens):
    """evaluate a postfix expression on a stack; returns (value, maximum stack depth)"""
    st, depth = [], 0
    for t in tokens:
        if t in ('+', '-', '*', '/'):
            b, a = st.pop(), st.pop()
            st.append({'+': a + b, '-': a - b, '*': a * b, '/': Fr(a, b) if isinstance(a, int) and isinstance(b, int) else a / b}[t])
        else:
            st.append(t)
        depth = max(depth, len(st))
    assert len(st) == 1
    return st[0], depth


# ------------------------------------------------------------------------------------------------------------------ 10. ALU and flags

def alu_add(a, b, n, cin=0):
    """returns (result, N, Z, C, V); C = carry out of the adder"""
    mask = (1 << n) - 1
    total = a + b + cin
    res = total & mask
    sa, sb, sr = a >> (n - 1), b >> (n - 1), res >> (n - 1)
    return res, sr, int(res == 0), total >> n, int(sa == sb and sr != sa)


def alu_sub(a, b, n):
    """a - b computed as a + b' + 1 (what the adder-subtractor of Day 5 does); C = carry out = 1 when there is NO borrow"""
    mask = (1 << n) - 1
    total = a + ((~b) & mask) + 1
    res = total & mask
    sa, sb, sr = a >> (n - 1), b >> (n - 1), res >> (n - 1)
    return res, sr, int(res == 0), total >> n, int(sa != sb and sr != sa)


def overflow_by_carries(a, b, n, cin=0):
    """V = (carry into the MSB) XOR (carry out of the MSB)"""
    low = (1 << (n - 1)) - 1
    c_in = ((a & low) + (b & low) + cin) >> (n - 1)
    c_out = (a + b + cin) >> n
    return c_in ^ c_out


# ------------------------------------------------------------------------------------------------------------------ 11. data path: one internal bus

class OneBus:
    """One internal bus.  Registers PC MAR MDR IR R0..R3 Y Z.  ALU: A input = Y (or the constant 1 when Select1), B input = the bus, result -> Z.
    A step is a set of signals:  Xout (X drives the bus)  Xin (X loads from the bus at the END of the step)  Add / Sub (Z <- A + B or A - B, loaded
    with Zin)  Select1  Read (MDR <- M[MAR] at the end of the step; MAR was loaded in an earlier step)  Write (M[MAR] <- MDR at the end of the step)."""
    REGS = ('PC', 'MAR', 'MDR', 'IR', 'R0', 'R1', 'R2', 'R3', 'Y', 'Z')

    def __init__(self, mem, regs=None):
        self.mem = dict(mem)
        self.r = {k: 0 for k in self.REGS}
        self.r.update(regs or {})
        self.steps = 0

    def step(self, signals):
        sig = set(signals)
        drivers = [s[:-3] for s in sig if s.endswith('out') and s[:-3] in self.REGS]
        assert len(drivers) <= 1, f'two registers drive the bus in one step: {drivers}'
        loads = [s[:-2] for s in sig if s.endswith('in') and s[:-2] in self.REGS]
        bus = self.r[drivers[0]] if drivers else None
        assert bus is not None or not (loads and set(loads) - {'Z'}) or 'Read' in sig, f'a register loads from an undriven bus: {sorted(sig)}'
        new = {}
        for ld in loads:
            if ld == 'Z':
                continue
            assert bus is not None, f'{ld}in with nothing on the bus'
            new[ld] = bus
        if 'Zin' in sig:
            a = 1 if 'Select1' in sig else self.r['Y']
            assert bus is not None
            assert ('Add' in sig) != ('Sub' in sig)
            new['Z'] = a + bus if 'Add' in sig else a - bus
        if 'Read' in sig:
            assert 'MDRin' not in sig
            new['MDR'] = self.mem[self.r['MAR']]
        if 'Write' in sig:
            self.mem[self.r['MAR']] = self.r['MDR']
        self.r.update(new)
        self.steps += 1


FETCH = [['PCout', 'MARin', 'Select1', 'Add', 'Zin'],
         ['Zout', 'PCin', 'Read'],
         ['MDRout', 'IRin']]


def exec_steps(ins):
    """control steps of the execute phase of a register-register or register-memory instruction (one particular design; a question gives its own)"""
    op = ins[0]
    if op == 'MOV':                       # MOV Rd, Rs
        d, s = ins[1], ins[2]
        return [[f'{s}out', f'{d}in']]
    if op in ('ADD', 'SUB'):              # ADD Rd, Rs   Rd <- Rd + Rs
        d, s = ins[1], ins[2]
        return [[f'{d}out', 'Yin'], [f'{s}out', op.capitalize(), 'Zin'], ['Zout', f'{d}in']]
    if op == 'LOAD':                      # LOAD Rd, (Rs)   Rd <- M[Rs]
        d, s = ins[1], ins[2]
        return [[f'{s}out', 'MARin'], ['Read'], ['MDRout', f'{d}in']]
    if op == 'STORE':                     # STORE Rs, (Rd)   M[Rd] <- Rs
        s, d = ins[1], ins[2]
        return [[f'{d}out', 'MARin'], [f'{s}out', 'MDRin'], ['Write']]
    if op == 'ADDM':                      # ADDM Rd, (Rs)   Rd <- Rd + M[Rs], with the independent actions overlapped
        d, s = ins[1], ins[2]
        return [[f'{s}out', 'MARin'], ['Read', f'{d}out', 'Yin'], ['MDRout', 'Add', 'Zin'], ['Zout', f'{d}in']]
    raise ValueError(op)


def run_one_bus(prog, regs, mem):
    """fetch + execute every instruction of prog (a list of tuples); the instruction words live in memory at addresses 0, 1, 2, ...
    returns (machine, steps per instruction)"""
    code = {i: ins for i, ins in enumerate(prog)}
    m = OneBus({**code, **mem}, {**regs, 'PC': 0})
    per = []
    for _ in prog:
        s0 = m.steps
        for st in FETCH:
            m.step(st)
        for st in exec_steps(m.r['IR']):
            m.step(st)
        per.append(m.steps - s0)
    return m, per


class ThreeBus:
    """buses A and B feed the ALU, bus C carries the result back: a register-register ALU instruction executes in ONE step"""

    def __init__(self, regs):
        self.r = dict(regs)
        self.steps = 0

    def step(self, a_src, b_src, op, c_dst):
        a, b = self.r[a_src], self.r[b_src]
        self.r[c_dst] = {'Add': a + b, 'Sub': a - b}[op]
        self.steps += 1


# ------------------------------------------------------------------------------------------------------------------ 12. control unit

class MicroMachine:
    """A micro-programmed control unit for the one-bus data path: the control store holds one control word (a set of signals) per micro-instruction;
    a micro-program counter walks it; the opcode selects the start of the execute routine through a mapping table; every routine ends by jumping to 0."""

    def __init__(self, programs):
        # programs: {opcode: [steps]}
        self.store = []                                  # list of (signals, next) ; next = None means 'increment', 0 means 'return to fetch'
        for st in FETCH:
            self.store.append([list(st), None])
        self.start = {}
        self.fetch_len = len(FETCH)
        self.rom_bits = 0
        self.programs = programs

    def build(self, instructions):
        """instructions: the list of distinct (opcode, d, s) shapes to compile"""
        for ins in instructions:
            self.start[ins] = len(self.store)
            for k, st in enumerate(exec_steps(ins)):
                self.store.append([list(st), 0 if k == len(exec_steps(ins)) - 1 else None])
        # the last fetch word dispatches on the opcode
        self.store[self.fetch_len - 1][1] = 'dispatch'
        return self

    @property
    def signals(self):
        return sorted({s for w, _ in self.store for s in w})

    def run(self, prog, regs, mem):
        code = {i: ins for i, ins in enumerate(prog)}
        dp = OneBus({**code, **mem}, {**regs, 'PC': 0})
        upc, done, cycles = 0, 0, 0
        while done < len(prog):
            word, nxt = self.store[upc]
            dp.step(word)
            cycles += 1
            if nxt == 'dispatch':
                upc = self.start[dp.r['IR']]
            elif nxt == 0:
                upc = 0
                done += 1
            else:
                upc += 1
        return dp, cycles


def control_word_bits(groups, horizontal_signals=None):
    """vertical (encoded) microinstruction: a group of k mutually exclusive signals needs ceil(log2(k + 1)) bits (the +1 is 'no signal of this group');
    horizontal: one bit per signal.  groups = list of group sizes.  Returns (vertical bits, horizontal bits)"""
    return sum(field_bits(k + 1) for k in groups), (horizontal_signals if horizontal_signals is not None else sum(groups))


# ------------------------------------------------------------------------------------------------------------------ 13. pipelining

class Ins:
    """op: 'alu' | 'load' | 'store' | 'branch'; dst = register written (alu, load); src = registers read; taken = a branch that is taken"""
    __slots__ = ('op', 'dst', 'src', 'taken', 'text')

    def __init__(self, op, dst=None, src=(), taken=False, text=''):
        self.op, self.dst, self.src, self.taken, self.text = op, dst, tuple(src), taken, text

    def __repr__(self):
        return self.text or f'{self.op} {self.dst} <- {self.src}'


def _last_writer(prog, i, r):
    for p in range(i - 1, -1, -1):
        if prog[p].dst == r:
            return p
    return None


def schedule(prog, forwarding=True, rf_split=True, branch_stage=2, always_stall_on_branch=False, structural=False):
    """Five stages IF ID EX MEM WB (numbered 1..5), one cycle each unless held.  Returns (t, total): t[i][s] = the cycle in which instruction i ENTERS
    stage s (cycles are numbered from 1), total = the cycle in which the last instruction is in WB.

    forwarding: ALU results are forwarded from the end of EX, loaded data from the end of MEM, to the start of EX of a later instruction.
                without forwarding the consumer reads its registers in ID and must see the value written by the producer: with rf_split the register
                file is written in the first half and read in the second half of the same cycle (the producer's WB cycle is enough), without it the
                consumer's last ID cycle must come after the producer's WB cycle.
    branch_stage: the stage in whose cycle a branch is resolved (2 = ID, 3 = EX, 4 = MEM); the next correct-path instruction is fetched in the cycle after.
                Only taken branches delay the fetch (predict-not-taken) unless always_stall_on_branch.  Branches read no registers here.
    structural: one memory port shared by instruction fetch and the MEM stage of loads and stores (the load or store wins)."""
    t = []
    fetch_ready = 1
    mem_busy = set()
    for i, ins in enumerate(prog):
        ti = {}
        e = fetch_ready
        if i > 0:
            e = max(e, t[i - 1][2])
        if structural:
            while e in mem_busy:
                e += 1
        ti[1] = e
        ti[2] = max(ti[1] + 1, t[i - 1][3] if i > 0 else 0)
        lb = max(ti[2] + 1, t[i - 1][4] if i > 0 else 0)
        for r in ins.src:
            p = _last_writer(prog, i, r)
            if p is None:
                continue
            P = t[p]
            if forwarding:
                lb = max(lb, (P[4] + 1) if prog[p].op == 'load' else (P[3] + 1))
            else:
                last_id = P[5] if rf_split else P[5] + 1
                lb = max(lb, last_id + 1)
        ti[3] = lb
        ti[4] = max(ti[3] + 1, t[i - 1][5] if i > 0 else 0)
        ti[5] = max(ti[4] + 1, (t[i - 1][5] + 1) if i > 0 else 0)
        if ins.op in ('load', 'store'):
            mem_busy.add(ti[4])
        if ins.op == 'branch' and (ins.taken or always_stall_on_branch):
            fetch_ready = max(fetch_ready, ti[branch_stage + 1])
        t.append(ti)
    return t, t[-1][5]


def cycle_sim(prog, forwarding=True, rf_split=True, branch_stage=2, always_stall_on_branch=False, structural=False, limit=100000):
    """The same pipeline simulated one clock cycle at a time (stage registers, a hazard check in ID, a fetch gate).  Independent of `schedule`."""
    n = len(prog)
    S = 5
    entry = [dict() for _ in range(n)]
    slot = [None] * (S + 2)
    slot[1] = 0
    entry[0][1] = 1
    nxt, c, retired = 1, 1, 0

    def stage_of(p):
        for s in range(1, S + 1):
            if slot[s] == p:
                return s
        return None

    def can_issue(j):
        for r in prog[j].src:
            p = _last_writer(prog, j, r)
            if p is None:
                continue
            sp = stage_of(p)
            if sp is None:
                continue                                    # already retired
            if forwarding:
                if prog[p].op == 'load':
                    if sp <= 3:
                        return False
                elif sp <= 2:
                    return False
            else:
                if sp <= 4 or (sp == 5 and not rf_split):
                    return False
        return True

    while retired < n and c < limit:
        j = slot[2]
        moves = j is None or can_issue(j)
        new = [None] * (S + 2)
        if slot[5] is not None:
            retired += 1
        new[5], new[4] = slot[4], slot[3]
        if moves:
            new[3] = j
            new[2] = slot[1]
            if_empty = True
        else:
            new[3] = None
            new[2] = j
            new[1] = slot[1]
            if_empty = slot[1] is None                       # IF can take a new instruction only if it holds none (it may be empty after a gated fetch)
        # may a new instruction be fetched into IF for cycle c + 1?
        if if_empty and nxt < n:
            blocked = False
            for b in range(nxt):
                if prog[b].op != 'branch' or not (prog[b].taken or always_stall_on_branch):
                    continue
                sb = stage_of(b)
                if sb is None:
                    continue                                 # resolved long ago
                if sb < branch_stage or (sb == branch_stage and branch_stage == 2 and not moves):
                    blocked = True
            if structural and slot[3] is not None and prog[slot[3]].op in ('load', 'store'):
                blocked = True
            if not blocked:
                new[1] = nxt
                entry[nxt][1] = c + 1
                nxt += 1
        elif if_empty:
            new[1] = None
        slot = new
        c += 1
        for s in range(1, S + 1):
            if slot[s] is not None and s not in entry[slot[s]]:
                entry[slot[s]][s] = c
    return entry, c - 1


def ideal_cycles(n, k):
    """n instructions through a k-stage pipeline, one cycle per stage, no stalls"""
    return n + k - 1


def speedup_ideal(n, k):
    return Fr(n * k, n + k - 1)


def cpi_weighted(mix):
    """mix = [(fraction or count, cycles)]"""
    tot = sum(f for f, _ in mix)
    return sum(Fr(f) * c for f, c in mix) / tot


def clock_period(stage_delays, overhead=0):
    return max(stage_delays) + overhead


def random_program(rng, n, regs=('R1', 'R2', 'R3', 'R4', 'R5'), p_load=0.25, p_store=0.1, p_branch=0.1, p_taken=0.5):
    prog = []
    for _ in range(n):
        u = rng.random()
        pick = lambda: rng.choice(regs)                                      # noqa: E731
        if u < p_load:
            prog.append(Ins('load', pick(), (pick(),)))
        elif u < p_load + p_store:
            prog.append(Ins('store', None, (pick(), pick())))
        elif u < p_load + p_store + p_branch:
            prog.append(Ins('branch', None, (), taken=rng.random() < p_taken))
        else:
            prog.append(Ins('alu', pick(), (pick(), pick())))
    return prog
