"""Re-checks every number in DE02_Boolean_Algebra_and_Logic_Gates.md and DE02_Conceptual_Questions.md.

Run:  python3 verify_de02.py            (needs numpy; sympy is only used for one cross-check)

Boolean identities are tested on every assignment of the variables.  Minimum gate counts are found by exhaustive
(breadth-first) search over circuits; functional completeness by computing the closure of the available functions.
"""
import itertools

import digital_lib as L


def check(name, got, want):
    assert got == want, f'{name}: got {got!r}, expected {want!r}'
    print(f'ok  {name:<90} {got!r}')


def eq(f, g, n):
    """Do two functions of n bits agree on every assignment?"""
    return all(bool(f(*v)) == bool(g(*v)) for v in itertools.product((0, 1), repeat=n))


N = lambda x: 1 - x          # NOT

# ================================================================================ 1. the 16 two-input functions
funcs2 = {}
for t in range(16):                          # t = truth table, bit (2a + b) is f(a, b)
    funcs2[t] = lambda a, b, t=t: (t >> (2 * a + b)) & 1
check('number of Boolean functions of 2 variables = 2^(2^2)', len(funcs2), 16)
check('number of Boolean functions of 3 variables = 2^(2^3) (all truth tables of 8 rows)', len({tuple((t >> i) & 1 for i in range(8)) for t in range(256)}), 256)
check('Q1: 2^(2^3)', 2 ** (2 ** 3), 256)
check('number of functions of 4 variables = 2^16', 2 ** (2 ** 4), 65536)
sym = [t for t, f in funcs2.items() if all(f(a, b) == f(b, a) for a in (0, 1) for b in (0, 1))]
check('Q2: symmetric two-input functions f(A,B) = f(B,A)', len(sym), 8)
check('   they are 0, AND, OR, NAND, NOR, XOR, XNOR, 1', sorted(sym), sorted([0b0000, 0b0001, 0b0111, 0b1110, 0b1000, 0b0110, 0b1001, 0b1111]))
one_hot = [t for t in range(16) if bin(t).count('1') == 1]
check('two-input functions with exactly one 1 in the truth table (the four minterms)', len(one_hot), 4)
selfdual = [t for t, f in funcs2.items() if all(f(N(a), N(b)) == N(f(a, b)) for a in (0, 1) for b in (0, 1))]
check('Q20: self-dual two-input functions  f(A\', B\') = f(A, B)\'', len(selfdual), 4)
check('   they are A, B, A\' and B\'', sorted(selfdual), sorted([0b1100, 0b1010, 0b0011, 0b0101]))
# standard gates
AND = lambda a, b: a & b; OR = lambda a, b: a | b; NAND = lambda a, b: N(a & b); NOR = lambda a, b: N(a | b); XOR = lambda a, b: a ^ b; XNOR = lambda a, b: N(a ^ b)
tts = {nm: sum(f(a, b) << (2 * a + b) for a in (0, 1) for b in (0, 1)) for nm, f in (('AND', AND), ('OR', OR), ('NAND', NAND), ('NOR', NOR), ('XOR', XOR), ('XNOR', XNOR))}
print('      truth tables (rows AB = 00, 01, 10, 11):', {k: format(v, '04b')[::-1] for k, v in tts.items()})
check('NAND truth table 1,1,1,0', format(tts['NAND'], '04b')[::-1], '1110'); check('NOR truth table 1,0,0,0', format(tts['NOR'], '04b')[::-1], '1000')
check('XOR truth table 0,1,1,0', format(tts['XOR'], '04b')[::-1], '0110'); check('XNOR truth table 1,0,0,1', format(tts['XNOR'], '04b')[::-1], '1001')

# ================================================================================ 2. laws of Boolean algebra and their duals
laws = {
    'identity: A + 0 = A': (lambda a: a | 0, lambda a: a, 1), 'identity: A . 1 = A': (lambda a: a & 1, lambda a: a, 1),
    'null: A + 1 = 1': (lambda a: a | 1, lambda a: 1, 1), 'null: A . 0 = 0': (lambda a: a & 0, lambda a: 0, 1),
    'idempotent: A + A = A': (lambda a: a | a, lambda a: a, 1), 'idempotent: A . A = A': (lambda a: a & a, lambda a: a, 1),
    "complement: A + A' = 1": (lambda a: a | N(a), lambda a: 1, 1), "complement: A . A' = 0": (lambda a: a & N(a), lambda a: 0, 1),
    "involution: (A')' = A": (lambda a: N(N(a)), lambda a: a, 1),
    'commutative +': (lambda a, b: a | b, lambda a, b: b | a, 2), 'commutative .': (lambda a, b: a & b, lambda a, b: b & a, 2),
    'associative +': (lambda a, b, c: (a | b) | c, lambda a, b, c: a | (b | c), 3), 'associative .': (lambda a, b, c: (a & b) & c, lambda a, b, c: a & (b & c), 3),
    'distributive: A(B + C) = AB + AC': (lambda a, b, c: a & (b | c), lambda a, b, c: (a & b) | (a & c), 3),
    'distributive (dual): A + BC = (A + B)(A + C)': (lambda a, b, c: a | (b & c), lambda a, b, c: (a | b) & (a | c), 3),
    'absorption: A + AB = A': (lambda a, b: a | (a & b), lambda a, b: a, 2), 'absorption (dual): A(A + B) = A': (lambda a, b: a & (a | b), lambda a, b: a, 2),
    "A + A'B = A + B": (lambda a, b: a | (N(a) & b), lambda a, b: a | b, 2), "A(A' + B) = AB (the dual)": (lambda a, b: a & (N(a) | b), lambda a, b: a & b, 2),
    "A' + AB' = A' + B'": (lambda a, b: N(a) | (a & N(b)), lambda a, b: N(a) | N(b), 2),
    "De Morgan: (A + B)' = A'B'": (lambda a, b: N(a | b), lambda a, b: N(a) & N(b), 2), "De Morgan: (AB)' = A' + B'": (lambda a, b: N(a & b), lambda a, b: N(a) | N(b), 2),
    "consensus: AB + A'C + BC = AB + A'C": (lambda a, b, c: (a & b) | (N(a) & c) | (b & c), lambda a, b, c: (a & b) | (N(a) & c), 3),
    "consensus (dual): (A + B)(A' + C)(B + C) = (A + B)(A' + C)": (lambda a, b, c: (a | b) & (N(a) | c) & (b | c), lambda a, b, c: (a | b) & (N(a) | c), 3),
}
for nm, (f, g, n) in laws.items():
    assert eq(f, g, n), nm
print(f'ok  {len(laws)} laws (identity, null, idempotent, complement, involution, commutative, associative, distributive both ways, absorption, De Morgan, consensus and duals) hold on every assignment')
# De Morgan for n variables
for n in (3, 4, 5):
    assert eq(lambda *v: N(int(all(v))), lambda *v: int(any(N(x) for x in v)), n) and eq(lambda *v: N(int(any(v))), lambda *v: int(all(N(x) for x in v)), n)
print('ok  De Morgan for 3, 4 and 5 variables')
# Q3: (A + B)(A' + C)(B + C)
q3 = lambda a, b, c: (a | b) & (N(a) | c) & (b | c)
opts3 = {'A': lambda a, b, c: (a & c) | (N(a) & b), 'B': lambda a, b, c: (a & b) | (N(a) & c), 'C': lambda a, b, c: a & c, 'D': lambda a, b, c: (N(a) & b) | (b & c)}
check('Q3: (A + B)(A\' + C)(B + C) = AC + A\'B  [option A only]', {k: eq(q3, f, 3) for k, f in opts3.items()}, {'A': True, 'B': False, 'C': False, 'D': False})
check('   AB + A\'C differs from the answer (it is not the same function)', eq(opts3['A'], opts3['B'], 3), False)
# Q5: (A + BC')' = A'B' + A'C
q5 = lambda a, b, c: N(a | (b & N(c)))
opts5 = {'A': lambda a, b, c: (N(a) & b) | (N(a) & N(c)), 'B': lambda a, b, c: (N(a) & N(b)) | (N(a) & c), 'C': lambda a, b, c: N(a) & N(b) & c, 'D': lambda a, b, c: N(a) | (N(b) & c)}
check("Q5: (A + BC')' = A'B' + A'C  [option B only]", {k: eq(q5, f, 3) for k, f in opts5.items()}, {'A': False, 'B': True, 'C': False, 'D': False})
# Q6 statements
s6 = {'A': eq(lambda a, b: a | (N(a) & b), lambda a, b: a | b, 2), 'B': eq(lambda a, b: a & (N(a) | b), lambda a, b: a & b, 2),
      'C': eq(lambda a, b, c: a | (b & c), lambda a, b, c: (a | b) & c, 3), 'D': eq(lambda a, b: N(a ^ b), lambda a, b: (a & b) | (N(a) & N(b)), 2)}
check("Q6: A + A'B = A + B (true), A(A' + B) = AB (true), A + BC = (A + B)C (false), (A xor B)' = AB + A'B' (true)", s6, {'A': True, 'B': True, 'C': False, 'D': True})
# Q7 duals
check("Q7: dual of A + A'B = A + B is A(A' + B) = AB", eq(lambda a, b: a & (N(a) | b), lambda a, b: a & b, 2), True)
q7 = {'A': eq(lambda a, b: a & (N(a) & b), lambda a, b: a & b, 2), 'B': eq(lambda a, b: N(a) | (a & N(b)), lambda a, b: N(a) | N(b), 2),
      'C': eq(lambda a, b: a & (N(a) | b), lambda a, b: a & b, 2), 'D': eq(lambda a, b: a | (N(a) & b), lambda a, b: a & b, 2)}
check('   option statements true/false (only C is the dual; B is a true identity but not the dual)', q7, {'A': False, 'B': True, 'C': True, 'D': False})

# ================================================================================ 3. canonical forms
fn = lambda a, b, c: (a | b) & N(c)
mt8 = L.minterms_of(fn, 3)
check("Q8: minterms of (A + B)C' (3 variables, A = MSB)", mt8, [2, 4, 6]); check('Q8: the sum of the minterm numbers', sum(mt8), 12)
rev8 = sorted(4 * c + 2 * b + a for a, b, c in itertools.product((0, 1), repeat=3) if fn(a, b, c))
check('   trap: reading C as the most significant bit gives the numbers 1, 2, 3 and the sum', (rev8, sum(rev8)), ([1, 2, 3], 6))
check('   trap: counting the minterms instead of adding their numbers gives', len(mt8), 3)
idx = lambda a, b, c: (a << 2) | (b << 1) | c                       # A is the most significant bit
check('Ex 6 (note): sum m(1,3,5,7) is the function C (every odd row has C = 1 and vice versa)', (eq(lambda a, b, c: int(idx(a, b, c) in (1, 3, 5, 7)), lambda a, b, c: c, 3)), True)
F9 = lambda a, b, c: int(idx(a, b, c) not in (0, 2, 4, 6))            # a product of maxterms is 0 exactly on its listed rows
o9 = {'A': lambda a, b, c: a, 'B': lambda a, b, c: c, 'C': lambda a, b, c: N(c), 'D': lambda a, b, c: N(a)}
check('Q9 [key B]: F = product M(0,2,4,6) is 0 on every even row, i.e. whenever C = 0, so F = C', {k: eq(F9, f, 3) for k, f in o9.items()}, {'A': False, 'B': True, 'C': False, 'D': False})
check("   trap (C): reading M(0,2,4,6) as the rows where F = 1 gives C'", eq(lambda a, b, c: int(idx(a, b, c) in (0, 2, 4, 6)), o9['C'], 3), True)
check('   trap (A): reversing the bit order (A as the LSB) gives A', eq(lambda a, b, c: int(idx(c, b, a) not in (0, 2, 4, 6)), o9['A'], 3), True)
check("   trap (D): both errors together give A'", eq(lambda a, b, c: int(idx(c, b, a) in (0, 2, 4, 6)), o9['D'], 3), True)
m024 = [0, 2, 4]
maxt = [m for m in range(8) if m not in m024]
check('Q10: F = sum m(0,2,4) = product M(1,3,5,6,7)', maxt, [1, 3, 5, 6, 7])
fm = lambda a, b, c: int(((a << 2) | (b << 1) | c) in m024)
fM = lambda a, b, c: int(all(((a << 2) | (b << 1) | c) != k for k in maxt))
check('   the product of maxterms equals the sum of minterms on every row', eq(fm, fM, 3), True)
prodM = lambda lst: (lambda a, b, c: int(all(idx(a, b, c) != k for k in lst)))
o10 = {'A': [0, 2, 4], 'B': [1, 3, 5], 'C': [1, 3, 5, 6, 7], 'D': [3, 5, 7]}
check('Q10 [key C]: which product of maxterms equals sum m(0,2,4)', {k: eq(fm, prodM(v), 3) for k, v in o10.items()}, {'A': False, 'B': False, 'C': True, 'D': False})
m5 = lambda a, b, c: int((a, b, c) == (1, 0, 1))                      # minterm AB'C = 1 only on row 5
M5 = lambda a, b, c: int(N(a) | b | N(c))                                # maxterm A' + B + C = 0 only on row 5
check("   the maxterm M_i is the complement of the minterm m_i (i = 5: A' + B + C = (AB'C)')", eq(M5, lambda a, b, c: N(m5(a, b, c)), 3), True)
check('number of minterms of an n-variable function: 2^n (n = 3)', 2 ** 3, 8)
# Q18: exactly two ones
two = [m for m in range(8) if bin(m).count('1') == 2]
check('Q18: minterms of "exactly two of three inputs are 1"', two, [3, 5, 6])
sets18 = {'A': two, 'B': [m for m in range(8) if bin(m).count('1') >= 2], 'C': [m for m in range(8) if bin(m).count('1') == 1], 'D': [m for m in range(8) if bin(m).count('1') % 2 == 1]}
check('Q18 [key A]: "exactly two" = 3,5,6; "at least two" = 3,5,6,7; "exactly one" = 1,2,4; "odd number" = 1,2,4,7', sets18, {'A': [3, 5, 6], 'B': [3, 5, 6, 7], 'C': [1, 2, 4], 'D': [1, 2, 4, 7]})
# P2: F = A'B + AC
fp2 = lambda a, b, c: (N(a) & b) | (a & c)
check("P2: A'B + AC = sum m(2,3,5,7) = product M(0,1,4,6)", (L.minterms_of(fp2, 3), [m for m in range(8) if m not in L.minterms_of(fp2, 3)]), ([2, 3, 5, 7], [0, 1, 4, 6]))
# P1
check("P1 (a): AB + A'C + BCD = AB + A'C", eq(lambda a, b, c, d: (a & b) | (N(a) & c) | (b & c & d), lambda a, b, c, d: (a & b) | (N(a) & c), 4), True)
check('P1 (b): (A + B + C)(A + B + C\')(A + B\') = A', eq(lambda a, b, c: (a | b | c) & (a | b | N(c)) & (a | N(b)), lambda a, b, c: a, 3), True)
check("   and the first two factors alone give A + B", eq(lambda a, b, c: (a | b | c) & (a | b | N(c)), lambda a, b, c: a | b, 3), True)

# ================================================================================ 4. universal gates: minimum number of gates (exhaustive search)
A_, B_ = 0b1100, 0b1010                                    # truth tables of A and B (bit 2a+b)
M4 = 0xF


def min_gates(target, gate, base, maxg=8):
    start = frozenset(base)
    frontier, seen = {start}, {start}
    for g in range(maxg + 1):
        if any(target in s for s in frontier):
            return g
        nxt = set()
        for s in frontier:
            for x in s:
                for y in s:
                    v = gate(x, y)
                    if v not in s:
                        t = s | {v}
                        if t not in seen:
                            seen.add(t)
                            nxt.add(t)
        frontier = nxt
    return None


nand = lambda x, y: ~(x & y) & M4
nor = lambda x, y: ~(x | y) & M4
T = {'NOT A': (~A_) & M4, 'AND': A_ & B_, 'OR': A_ | B_, 'NAND': nand(A_, B_), 'NOR': nor(A_, B_), 'XOR': A_ ^ B_, 'XNOR': (~(A_ ^ B_)) & M4}
res_nand = {k: min_gates(v, nand, {A_, B_}) for k, v in T.items()}
res_nor = {k: min_gates(v, nor, {A_, B_}) for k, v in T.items()}
check('minimum number of 2-input NAND gates (inputs A, B only): NOT 1, AND 2, OR 3, NAND 1, NOR 4, XOR 4, XNOR 5', res_nand, {'NOT A': 1, 'AND': 2, 'OR': 3, 'NAND': 1, 'NOR': 4, 'XOR': 4, 'XNOR': 5})
check('minimum number of 2-input NOR gates: NOT 1, OR 2, AND 3, NOR 1, NAND 4, XNOR 4, XOR 5', res_nor, {'NOT A': 1, 'AND': 3, 'OR': 2, 'NAND': 4, 'NOR': 1, 'XOR': 5, 'XNOR': 4})
check('Q11: XOR from NAND gates needs 4', res_nand['XOR'], 4); check('AND from NOR gates needs 3 (note section 5 table)', res_nor['AND'], 3)
nx = lambda a, b: N(a & b)
xor_nand = lambda a, b: nx(nx(a, nx(a, b)), nx(b, nx(a, b)))
check('the 4-NAND XOR:  NAND(NAND(A, NAND(A,B)), NAND(B, NAND(A,B)))', eq(xor_nand, XOR, 2), True)
nr = lambda a, b: N(a | b)
check('the 4-NOR XNOR:  NOR(NOR(A, NOR(A,B)), NOR(B, NOR(A,B)))', eq(lambda a, b: nr(nr(a, nr(a, b)), nr(b, nr(a, b))), XNOR, 2), True)
check('NAND-only: NOT = NAND(A, A); AND = NOT NAND; OR = NAND(A\', B\')', (eq(lambda a, b: nx(a, a), lambda a, b: N(a), 2), eq(lambda a, b: nx(nx(a, b), nx(a, b)), AND, 2), eq(lambda a, b: nx(nx(a, a), nx(b, b)), OR, 2)), (True, True, True))
# two-level realisations
check('NAND-NAND = AND-OR: AB + CD = NAND(NAND(A,B), NAND(C,D))', eq(lambda a, b, c, d: nx(nx(a, b), nx(c, d)), lambda a, b, c, d: (a & b) | (c & d), 4), True)
check('NOR-NOR = OR-AND: (A + B)(C + D) = NOR(NOR(A,B), NOR(C,D))', eq(lambda a, b, c, d: nr(nr(a, b), nr(c, d)), lambda a, b, c, d: (a | b) & (c | d), 4), True)
o12 = {'A': lambda a, b, c, d: (a | b) & (c | d), 'B': lambda a, b, c, d: (a & b) | (c & d), 'C': lambda a, b, c, d: a | b | c | d, 'D': lambda a, b, c, d: N(a | b | c | d)}
check('Q12 [key A]: two NORs feeding a third NOR give (A + B)(C + D)', {k: eq(lambda a, b, c, d: nr(nr(a, b), nr(c, d)), f, 4) for k, f in o12.items()}, {'A': True, 'B': False, 'C': False, 'D': False})
M16 = 0xFFFF
nand16 = lambda x, y: ~(x & y) & M16
A4, B4, C4, D4 = 0xFF00, 0xF0F0, 0xCCCC, 0xAAAA                      # truth tables of A, B, C, D over 16 rows
check('Q14: AB + CD needs 3 two-input NAND gates (exhaustive search over circuits on 4 inputs)', min_gates((A4 & B4) | (C4 & D4), nand16, {A4, B4, C4, D4}), 3)
# P3: F = AB + C'D from NANDs with uncomplemented inputs only
p3 = lambda a, b, c, d: (a & b) | (N(c) & d)
check("P3: AB + C'D = NAND(NAND(A,B), NAND(NAND(C,C), D)): 4 gates", eq(lambda a, b, c, d: nx(nx(a, b), nx(nx(c, c), d)), p3, 4), True)

# ================================================================================ 5. functional completeness (closure under the available gates)
def closure(gates, base, n=2):
    size = 1 << (2 ** n)
    sigs = set(base)
    changed = True
    while changed:
        changed = False
        for g in gates:
            for x in list(sigs):
                for y in list(sigs):
                    v = g(x, y) & (size - 1)
                    if v not in sigs:
                        sigs.add(v)
                        changed = True
    return sigs


def complete(gates, consts=False):
    base = {A_, B_} | ({0, M4} if consts else set())
    cl = closure(gates, base)
    return len(cl) == 16, len(cl)


and_ = lambda x, y: x & y; or_ = lambda x, y: x | y; xor_ = lambda x, y: x ^ y
not_g = lambda x, y: ~x
check('functional completeness of {NAND}', complete([nand]), (True, 16)); check('functional completeness of {NOR}', complete([nor]), (True, 16))
check('{AND, OR} is NOT complete: only A, B, AB, A+B can be built (monotone functions)', complete([and_, or_]), (False, 4))
check('{AND, NOT} is complete', complete([and_, not_g]), (True, 16)); check('{OR, NOT} is complete', complete([or_, not_g]), (True, 16))
check('{XOR, AND} without the constant 1 is NOT complete (NOT A is out of reach)', complete([xor_, and_])[0], False)
check('{XOR, AND} with the constants 0 and 1 is complete (every function is a polynomial over GF(2))', complete([xor_, and_], consts=True), (True, 16))
check('{XOR} alone is not complete', complete([xor_], consts=True)[0], False)
cl_xa = closure([xor_, and_], {A_, B_})
check("   {XOR, AND} from A and B alone: the closure has 8 functions, all with f(0,0) = 0, so A' and NAND are out of reach", (len(cl_xa), all((t & 1) == 0 for t in cl_xa)), (8, True))
check('Q13 [key A, D]: {NOR} complete, {AND, OR} not, {XOR, AND} (no constants) not, {AND, NOT} complete', (complete([nor])[0], complete([and_, or_])[0], complete([xor_, and_])[0], complete([and_, not_g])[0]), (True, False, False, True))
# 2022 Q49: the gate D(A, B) = A + B'
D = lambda x, y: (x | (~y)) & M4
cl = closure([D], {A_, B_, 0, M4})
check('2022 Q49: with D(A,B) = A + B\' and the constants 0 and 1 every one of the 16 functions can be built', len(cl), 16)
checks49 = {'NOT B = D(0, B)': D(0, B_) == ((~B_) & M4)}
orab = D(A_, D(0, B_))
checks49['OR = D(A, D(0, B))'] = orab == (A_ | B_)
checks49['NOR = D(0, OR)'] = D(0, orab) == nor(A_, B_)
checks49['NAND = D(D(0, A), B)'] = D(D(0, A_), B_) == nand(A_, B_)
checks49['AND = D(0, NAND)'] = D(0, D(D(0, A_), B_)) == (A_ & B_)
for k, v in checks49.items():
    check(f'   {k}', v, True)
check('2022 Q49 [key A, C]: (A) NAND implementable True, (B) "OR cannot" False, (C) NOR implementable True, (D) "AND cannot" False', (True, not checks49['OR = D(A, D(0, B))'], True, not checks49['AND = D(0, NAND)']), (True, False, True, False))
check('   D alone, with no constants, still makes the constant 1: D(A, A) = A + A\' = 1', D(A_, A_), M4)
cl_none, cl_one, cl_zero = closure([D], {A_, B_}), closure([D], {A_, B_, M4}), closure([D], {A_, B_, 0})
check('   without a constant 0 (none, or only the constant 1) just 6 functions are reachable, every one equal to 1 on A = B = 1', (len(cl_none), len(cl_one), all((t >> 3) & 1 for t in cl_none)), (6, 6, True))
check('   with only the constant 0 the gate is already functionally complete (the 1 comes free as D(A, A))', len(cl_zero), 16)
# Q15: gate E(A, B) = A' + B, constants available
E = lambda x, y: ((~x) | y) & M4
check("Q15: NAND from E(A, B) = A' + B with constants available needs 2 gates", min_gates(nand(A_, B_), E, {A_, B_, 0, M4}), 2)
check('   NAND(A,B) = E(A, E(B, 0)) = A\' + (B\' + 0)', E(A_, E(B_, 0)) == nand(A_, B_), True)
check('   and E is functionally complete with the constants', len(closure([E], {A_, B_, 0, M4})), 16)

# ================================================================================ 6. XOR / XNOR
for n in (2, 3, 4, 5):
    ones = sum(1 for v in itertools.product((0, 1), repeat=n) if (sum(v) % 2) == 1)
    assert ones == 2 ** (n - 1)
print('ok  an n-input XOR is 1 for 2^(n-1) of the 2^n input combinations (n = 2..5): the odd-parity function')
check('Q16: 4-input XOR is 1 for 8 input combinations', sum(1 for v in itertools.product((0, 1), repeat=4) if sum(v) % 2), 8)
check('P5: XOR of five inputs is 1 for 16 of the 32 combinations', sum(1 for v in itertools.product((0, 1), repeat=5) if sum(v) % 2), 16)
x_ids = {
    'A xor 0 = A': eq(lambda a: a ^ 0, lambda a: a, 1), "A xor 1 = A'": eq(lambda a: a ^ 1, lambda a: N(a), 1), 'A xor A = 0': eq(lambda a: a ^ a, lambda a: 0, 1), "A xor A' = 1": eq(lambda a: a ^ N(a), lambda a: 1, 1),
    "A xor B = AB' + A'B": eq(lambda a, b: a ^ b, lambda a, b: (a & N(b)) | (N(a) & b), 2), "(A xor B)' = A xor B' = AB + A'B'": eq(lambda a, b: N(a ^ b), lambda a, b: a ^ N(b), 2) and eq(lambda a, b: N(a ^ b), lambda a, b: (a & b) | (N(a) & N(b)), 2),
    'associative': eq(lambda a, b, c: (a ^ b) ^ c, lambda a, b, c: a ^ (b ^ c), 3), 'A xor B xor A = B': eq(lambda a, b: a ^ b ^ a, lambda a, b: b, 2),
    'A xor AB = AB\'': eq(lambda a, b: a ^ (a & b), lambda a, b: a & N(b), 2), 'A xor B xor AB = A + B': eq(lambda a, b: a ^ b ^ (a & b), lambda a, b: a | b, 2),
    "A xor (A + B) = A'B": eq(lambda a, b: a ^ (a | b), lambda a, b: N(a) & b, 2), 'A xor B = A + B only when not both 1': not eq(lambda a, b: a ^ b, lambda a, b: a | b, 2),
    'A xor B = (A + B)(AB)\'': eq(lambda a, b: a ^ b, lambda a, b: (a | b) & N(a & b), 2),
}
for k, v in x_ids.items():
    assert v, k
print(f'ok  {len(x_ids)} XOR identities')
q17 = {'A': eq(lambda a, b: a ^ (a & b), lambda a, b: a & N(b), 2), 'B': eq(lambda a, b: a ^ (a | b), lambda a, b: b, 2),
       'C': eq(lambda a, b: a ^ b ^ (a & b), lambda a, b: a | b, 2), 'D': eq(lambda a, b: a ^ b, lambda a, b: a | b, 2)}
check("Q17: A xor AB = AB' (true), A xor (A + B) = B (false: it is A'B), A xor B xor AB = A + B (true), A xor B = A + B (false)", q17, {'A': True, 'B': False, 'C': True, 'D': False})

# ================================================================================ 7. majority gate (2025 Q23)
maj = lambda x, y, z: (x & y) | (y & z) | (z & x)
spec = lambda x, y, z: 1 if x + y + z >= 2 else 0
check('2025 Q23: XY + YZ + ZX is 1 exactly when two or more inputs are 1 (and 0 when two or more are 0)', eq(maj, spec, 3), True)
opts23 = {'A': maj, 'B': lambda x, y, z: x ^ y ^ z, 'C': lambda x, y, z: x | y | z, 'D': lambda x, y, z: x & y & z}
check('2025 Q23 [key A]: which option matches the majority specification', {k: eq(f, spec, 3) for k, f in opts23.items()}, {'A': True, 'B': False, 'C': False, 'D': False})
check('   minterms of the majority function are 3, 5, 6, 7 (four of them)', L.minterms_of(maj, 3), [3, 5, 6, 7])
o19 = {'A': eq(lambda x, y, z: maj(N(x), N(y), N(z)), lambda x, y, z: N(maj(x, y, z)), 3), 'B': eq(lambda x, y, z: maj(N(x), N(y), N(z)), maj, 3),
       'C': eq(lambda x, y: maj(x, y, 1), lambda x, y: x & y, 2), 'D': eq(lambda x, y: maj(x, y, 0), lambda x, y: x | y, 2)}
check("Q19 [key A]: F(X',Y',Z') = F' is true; F(X',Y',Z') = F, F(X,Y,1) = XY and F(X,Y,0) = X + Y are false", o19, {'A': True, 'B': False, 'C': False, 'D': False})
check('   self-dual: F(X\', Y\', Z\') = F(X, Y, Z)\' (the 0-condition mirrors the 1-condition)', eq(lambda x, y, z: maj(N(x), N(y), N(z)), lambda x, y, z: N(maj(x, y, z)), 3), True)
check('   maj(X, Y, 0) = XY and maj(X, Y, 1) = X + Y (AND and OR are special cases)', (eq(lambda x, y: maj(x, y, 0), lambda x, y: x & y, 2), eq(lambda x, y: maj(x, y, 1), lambda x, y: x | y, 2)), (True, True))
check('   the full-adder carry-out is the majority function: carry(a, b, c) = ab + bc + ca', all(((a + b + c) >> 1) == maj(a, b, c) for a, b, c in itertools.product((0, 1), repeat=3)), True)
# P4: at least three of four inputs
at3 = lambda a, b, c, d: 1 if a + b + c + d >= 3 else 0
mt = L.minterms_of(at3, 4)
r = L.minimise(mt, (), 4)
check('P4: "at least 3 of 4 inputs are 1" has 5 minterms', len(mt), 5)
check('   minimal SOP = ABC + ABD + ACD + BCD', sorted(L.imp_to_expr(p, 'ABCD') for p in r['covers'][0]), sorted(['ABC', 'ABD', 'ACD', 'BCD']))
# Q18 distractors, Q4 (literals of the minimal SOP of AB + A'C + BC)
r4 = L.minimise(L.minterms_of(lambda a, b, c: (a & b) | (N(a) & c) | (b & c), 3), (), 3)
check("Q4: minimal SOP of AB + A'C + BC is AB + A'C: 4 literals", (L.sop_expr(r4['covers'][0], 'ABC'), sum(L.literals(p) for p in r4['covers'][0])), ("A'C + AB", 4))

# ================================================================================ 8. past-year questions
# 2022 Q27
x_yz = lambda x, y, z: x | (y & z)
o27 = {'A': lambda x, y, z: x | z | (x & y), 'B': lambda x, y, z: (x | y) & (x | z), 'C': lambda x, y, z: x | (x & y) | (y & z), 'D': lambda x, y, z: x | (x & z) | (x & y)}
check('2022 Q27 [key B, C]: which options equal x + yz', {k: eq(f, x_yz, 3) for k, f in o27.items()}, {'A': False, 'B': True, 'C': True, 'D': False})
check('   (A) x + z + xy = x + z; (D) x + xz + xy = x', (eq(o27['A'], lambda x, y, z: x | z, 3), eq(o27['D'], lambda x, y, z: x, 3)), (True, True))
print('      row where (A) fails: x = 0, y = 0, z = 1  ->  (A) = 1 but x + yz = 0;   row where (D) fails: x = 0, y = 1, z = 1 -> (D) = 0 but x + yz = 1')
# 2025 Q23 handled above

# ================================================================================ 9. extra numbers quoted in the note
univ = [t for t in range(16) if len(closure([lambda x, y, t=t: sum((((t >> (2 * ((x >> k) & 1) + ((y >> k) & 1))) & 1) << k) for k in range(4))], {A_, B_})) == 16]
check('only two of the 16 two-input functions are universal by themselves: NAND and NOR', sorted(univ), sorted([tts['NAND'], tts['NOR']]))
check('n-input NAND is not associative: NAND(NAND(A,B),C) != NAND(A,NAND(B,C))', eq(lambda a, b, c: nx(nx(a, b), c), lambda a, b, c: nx(a, nx(b, c)), 3), False)

print('\nall DE2 checks passed')
