"""Re-checks every number in DE10_Finite_State_Machines.md and DE10_Conceptual_Questions.md.

Run:  python3 verify_de10.py

Everything is computed from first principles (standard library only):
  * every machine is a table (de10_lib.Machine) run under ONE time convention: in cycle t the machine is in state s_t with input x_t, the output seen in
    that cycle is out(s_t, x_t) for a Mealy machine and out(s_t) for a Moore machine, and the state becomes delta(s_t, x_t) at the clock edge;
  * the sequence detectors (Mealy and Moore, overlapping and not) are built by the "longest matched prefix" rule and compared, on every input string of
    12 bits, with a detector computed directly from the definition; the numbers of states of the MINIMAL machines (n for Mealy, n + 1 for Moore) are
    checked for all 252 cases of the 126 patterns of 1 to 6 bits;
  * state minimisation by partition refinement is compared with an independent implication-table method, and every reduced machine is proved
    equivalent to the original by a search of the product machine (and on every input string up to 12 bits);
  * the Mealy <-> Moore conversions are checked with the one-cycle shift they imply; the state assignments of a 4-state machine are all enumerated;
  * the D and JK flip-flop equations of the designs are minimised by Quine-McCluskey and the resulting logic is run against the machine, unused
    states included; the gate-level circuits (the past-year circuit of 2019 Q39, the Mealy detector with its timing and its glitch) are run on the
    event-driven simulator de09_lib.ESim;
  * the two past-year questions (2019 Q39 and 2020 Q39) are solved from the circuit and from the diagram as read from the page images;
  * the answer key of DE10_Conceptual_Questions.md is parsed from that file and compared with the 20 answers computed here.
"""
import itertools
import math
import os
import random
import re

from de07_lib import jk_next, d_next, t_next, sr_next
from de09_lib import ESim, val, word, clock_wave
from de10_lib import (Machine, machine_from_functions, all_strings, longest_prefix_suffix, border, detector_mealy, detector_moore, detector_reference,
                      equivalent, first_difference, minimise_machine, distinguishable_pairs, classes_from_pairs, moore_to_mealy,
                      moore_to_mealy_same_cycle, mealy_to_moore, compare_shifted, encodings, canonical, distinct_encodings, design_d, eval_design,
                      one_hot, min_bits, bits, design_jk)
from de10_lib import detector_circuits, pulses
from digital_lib import minimise, sop_expr, eval_cover, literals


def check(name, got, want):
    assert got == want, f'{name}: got {got!r}, expected {want!r}'
    print(f'ok  {name:<108} {got!r}')


def close(name, got, want, tol=1e-9):
    assert abs(got - want) <= tol, f'{name}: got {got!r}, expected {want!r}'
    print(f'ok  {name:<108} {got:.6g}')


def letters(d):
    return ''.join(sorted(k for k, v in d.items() if v))


def Q(s, i):
    return (s >> i) & 1


def s2b(xs):
    return ''.join(str(x) for x in xs)


def b2l(s):
    return [int(c) for c in s]


computed = {}                                           # question number -> answer, filled in below

# ====================================================================================== 1 - 3. machines as tables; flip-flops as machines
print('\n== 1 - 3. The number of flip-flops, the diagrams of the D, T and JK flip-flops, the Mealy and the Moore edge detector')
check('binary coding needs ceil(log2 N) flip-flops and one-hot coding N: N = 2, 3, 4, 5, 8, 9, 10, 16, 17, 100',
      [(n_, min_bits(n_), n_) for n_ in (2, 3, 4, 5, 8, 9, 10, 16, 17, 100)],
      [(2, 1, 2), (3, 2, 3), (4, 2, 4), (5, 3, 5), (8, 3, 8), (9, 4, 9), (10, 4, 10), (16, 4, 16), (17, 5, 17), (100, 7, 100)])
check('with k flip-flops there are 2^k codes: the unused codes of a machine with N states in ceil(log2 N) flip-flops, N = 5, 6, 10, 12',
      [(n_, 2 ** min_bits(n_) - n_) for n_ in (5, 6, 10, 12)], [(5, 3), (6, 2), (10, 6), (12, 4)])

dff = machine_from_functions('moore', 1, 1, lambda s, x: x, lambda s: s, 0, 'D flip-flop')
tfm = machine_from_functions('moore', 1, 1, lambda s, x: t_next(x, s), lambda s: s, 0, 'T flip-flop')
jkm = machine_from_functions('moore', 1, 2, lambda s, x: jk_next(x >> 1, x & 1, s), lambda s: s, 0, 'JK flip-flop')    # input number = 2 J + K


def arcs(m, a, b):
    """the input numbers that take the machine from state a to state b"""
    return [x for x in range(m.n_in) if m.delta[(a, x)] == b]


check('D flip-flop diagram: Q = 0 loops on D = 0 and goes to 1 on D = 1; Q = 1 loops on D = 1 and goes to 0 on D = 0 (the next state IS the input)',
      (arcs(dff, 0, 0), arcs(dff, 0, 1), arcs(dff, 1, 1), arcs(dff, 1, 0)), ([0], [1], [1], [0]))
check('T flip-flop diagram: both states loop on T = 0 and swap on T = 1', (arcs(tfm, 0, 0), arcs(tfm, 1, 1), arcs(tfm, 0, 1), arcs(tfm, 1, 0)), ([0], [0], [1], [1]))
check('JK flip-flop diagram: 0 -> 0 on J K = 0 0, 0 1 (J = 0); 0 -> 1 on 1 0, 1 1 (J = 1); 1 -> 1 on 0 0, 1 0 (K = 0); 1 -> 0 on 0 1, 1 1 (K = 1)',
      (arcs(jkm, 0, 0), arcs(jkm, 0, 1), arcs(jkm, 1, 1), arcs(jkm, 1, 0)), ([0, 1], [2, 3], [0, 2], [1, 3]))
check('a flip-flop is a Moore machine with 2 states: the output is the state, and the arrows of any of the three diagrams cover every (state, input) pair exactly once',
      [sum(len(arcs(m_, a_, b_)) for a_ in (0, 1) for b_ in (0, 1)) for m_ in (dff, tfm, jkm)], [4, 4, 8])

# the edge detector: the output is 1 when the input differs from the previous input
edge = Machine('mealy', [0, 1], 2, {(s, x): x for s in (0, 1) for x in (0, 1)}, {(s, x): s ^ x for s in (0, 1) for x in (0, 1)}, 0, 'edge detector (Mealy)')
check('Mealy edge detector: the state is the previous input, Z = state XOR input, so the input 0 1 1 0 1 0 0 gives Z = 0 1 0 1 1 1 0 (the state sequence 0 0 1 1 0 1 0 0)',
      (s2b(edge.run(b2l('0110100'))[0]), s2b(edge.run(b2l('0110100'))[1])), ('0101110', '00110100'))
edge_moore = mealy_to_moore(edge)
check('Moore edge detector by the pair construction: the 4 states (previous input, output): (0, 0) (1, 1) (0, 1) (1, 0), Moore output = second component',
      (sorted(edge_moore.states), len(minimise_machine(edge_moore)[1].states)), ([(0, 0), (0, 1), (1, 0), (1, 1)], 4))
zm_, sm_ = edge_moore.outputs_with_final(b2l('0110100'))
check('the Moore edge detector gives 0 0 1 0 1 1 1 0 in cycles 0 .. 7: the Mealy output of the same input, one cycle later (and one cycle longer)',
      (s2b(zm_), zm_[1:] == edge.run(b2l('0110100'))[0]), ('00101110', True))
check('one behaviour, two machines: Mealy 2 states (1 flip-flop), Moore 4 states (2 flip-flops); the bound N x |Z| = 2 x 2 = 4 is reached',
      (len(edge.states), min_bits(2), len(edge_moore.states), min_bits(4), 2 * 2), (2, 1, 4, 2, 4))
check('the Mealy edge detector is not a Moore machine in the same cycle: in both its states the output depends on the present input', all(edge.out[(s_, 0)] != edge.out[(s_, 1)] for s_ in (0, 1)), True)

# the falling-edge ("10") detector of figure 3
f10_mealy = detector_mealy('10', True)
f10_moore = detector_moore('10', True)
check('falling-edge detector, pattern 1 0: Mealy 2 states, arrows S0 -0/0-> S0, S0 -1/0-> S1, S1 -0/1-> S0, S1 -1/0-> S1',
      (len(f10_mealy.states), [(f10_mealy.delta[(s_, x)], f10_mealy.out[(s_, x)]) for s_ in (0, 1) for x in (0, 1)]), (2, [(0, 0), (1, 0), (0, 1), (1, 0)]))
check('falling-edge detector, pattern 1 0: Moore 3 states (S2 = found, output 1), arrows S0 -0-> S0, S0 -1-> S1, S1 -0-> S2, S1 -1-> S1, S2 -0-> S0, S2 -1-> S1',
      (len(f10_moore.states), [f10_moore.delta[(s_, x)] for s_ in (0, 1, 2) for x in (0, 1)], f10_moore.out), (3, [0, 1, 2, 1, 0, 1], {0: 0, 1: 0, 2: 1}))

# ====================================================================================== 4 and 6. analysis of two circuits, synthesis of the 101 detector
print('\n== 4 and 6. Analysis of two circuits and the design of the 101 detector')
names3 = ['Q1', 'Q0', 'X']


def fmt(cover, names=names3):
    """sum of products with a space between the literals (the notation of the note): '1-0' with names Q1 Q0 X -> "Q1 X'" ; the empty cover is 0, the all-dash term is 1"""
    terms = [' '.join(nm + ("'" if ch == '0' else '') for ch, nm in zip(imp, names) if ch != '-') or '1' for imp in cover]
    return ' + '.join(sorted(terms)) if terms else '0'


# Example A: two D flip-flops, D1 = Q0, D0 = X, Z = Q1 Q0' X   (a 2-bit shift register: the state is the last two inputs)
exA = machine_from_functions('mealy', 2, 1, lambda s, x: (Q(s, 0) << 1) | x, lambda s, x: Q(s, 1) & (1 - Q(s, 0)) & x, 0, 'example A')
check('example A (D1 = Q0, D0 = X, Z = Q1 Q0\' X): the state table (Q1 Q0, X -> Q1+ Q0+, Z): the next state is (Q0, X) and Z = 1 only in 10 with X = 1',
      [(bits(s_, 2), x_, bits(exA.delta[(s_, x_)], 2), exA.out[(s_, x_)]) for s_ in range(4) for x_ in (0, 1)],
      [('00', 0, '00', 0), ('00', 1, '01', 0), ('01', 0, '10', 0), ('01', 1, '11', 0), ('10', 0, '00', 0), ('10', 1, '01', 1), ('11', 0, '10', 0), ('11', 1, '11', 0)])
zA, sA = exA.run(b2l('0101101'))
check('example A on the input 0 1 0 1 1 0 1 from 00: the states 00 00 01 10 01 11 10 01 and Z = 0 0 0 1 0 0 1 (the machine finds 1 0 1, overlapping)',
      ([bits(s_, 2) for s_ in sA], s2b(zA)), (['00', '00', '01', '10', '01', '11', '10', '01'], '0001001'))
clA = classes_from_pairs(exA, distinguishable_pairs(exA))
check('example A: all 4 states are reachable, but 01 and 11 behave alike: the minimal equivalent machine has 3 states, and it is the 101 detector',
      (exA.n_reachable(), clA, len(minimise_machine(exA)[1].states), equivalent(exA, detector_mealy('101', True))), (4, [[0], [1, 3], [2]], 3, True))

# Example B: two JK flip-flops, J1 = X Q0, K1 = X, J0 = X Q1', K0 = X, output Z = Q1 (Moore): a mod-3 counter with enable
def nxtB(s, x):
    q1_, q0_ = Q(s, 1), Q(s, 0)
    return (jk_next(x & q0_, x, q1_) << 1) | jk_next(x & (1 - q1_), x, q0_)


exB = machine_from_functions('moore', 2, 1, nxtB, lambda s: Q(s, 1), 0, 'example B')
check('example B (J1 = X Q0, K1 = X, J0 = X Q1\', K0 = X): next states on X = 0 and X = 1: 00 -> 00, 01; 01 -> 01, 10; 10 -> 10, 00; 11 -> 11, 00 (the unused state goes to 00 on X = 1)',
      [(bits(s_, 2), bits(exB.delta[(s_, 0)], 2), bits(exB.delta[(s_, 1)], 2)) for s_ in range(4)],
      [('00', '00', '01'), ('01', '01', '10'), ('10', '10', '00'), ('11', '11', '00')])
zB, sB = exB.outputs_with_final([1] * 7)
check('example B: seven X = 1 pulses from 00 give the states 00 01 10 00 01 10 00 01 and the Moore output Z = Q1 is high in the cycles after pulses 2 and 5',
      ([bits(s_, 2) for s_ in sB], s2b(zB)), (['00', '01', '10', '00', '01', '10', '00', '01'], '00100100'))
check('example B is a Moore machine with 3 reachable states (the state 11 is never reached from 00): a divide-by-3 of the X = 1 pulses', (exB.n_reachable(), exB.reachable()), (3, [0, 1, 2]))

# the design of the 101 detector (Mealy, overlapping): states A = 00, B = 01, C = 10, 11 unused
d101 = detector_mealy('101', True)
des = design_d(d101, (0, 1, 2), 2)
check("the D design with A = 00, B = 01, C = 10 and 11 as a don't care: D1 = Q0 X', D0 = X, Z = Q1 X (3 terms, 5 literals)",
      (fmt(des['D'][1]), fmt(des['D'][0]), fmt(des['Z']), des['cost']), ("Q0 X'", 'X', 'Q1 X', (3, 5)))
bad = 0
for xs_ in all_strings(2, 12):
    s_, z_ = 0, []
    for x_ in xs_:
        nx_, zz_ = eval_design(des, s_, x_)
        z_.append(zz_)
        s_ = nx_
    bad += int(z_ != d101.run(xs_)[0])
check('the minimised D equations, run gate by gate, give the output of the 101 detector on all 4096 inputs of 12 bits', bad, 0)
check('the unused state 11 of this design leaves at once: on X = 0 it goes to 10 and on X = 1 to 01 (both used states); its output Z = Q1 X equals X there, so it would give a false 1 for one cycle',
      ([bits(eval_design(des, 3, x_)[0], 2) for x_ in (0, 1)], [eval_design(des, 3, x_)[1] for x_ in (0, 1)]), (['10', '01'], [0, 1]))


def eval_jk(J, K, k_, s_, x_):
    """next code of a JK design: flip-flop i gets jk_next(J_i, K_i, Q_i); the variables are Q(k-1) .. Q0, X"""
    bits_ = [(s_ >> (k_ - 1 - j)) & 1 for j in range(k_)] + [x_]
    nxt = 0
    for i_ in range(k_):
        nxt |= jk_next(eval_cover(J[i_], bits_), eval_cover(K[i_], bits_), (s_ >> i_) & 1) << i_
    return nxt


J_, K_ = design_jk(d101, (0, 1, 2), 2)
check('the JK design of the same detector: J1 = Q0 X\', K1 = 1, J0 = X, K0 = X\'', (fmt(J_[1]), fmt(K_[1]), fmt(J_[0]), fmt(K_[0])), ("Q0 X'", '1', 'X', "X'"))
bad = sum(1 for s_ in (0, 1, 2) for x_ in (0, 1) if eval_jk(J_, K_, 2, s_, x_) != d101.delta[(s_, x_)])
check('and the JK flip-flops, driven by those equations, take every legal state to the next state of the table (6 rows)', bad, 0)

# the Moore 101 detector in binary code S0 .. S3 = 00 .. 11
mo101 = detector_moore('101', True)
desm = design_d(mo101, (0, 1, 2, 3), 2)
check("the Moore detector with S0 .. S3 = 00, 01, 10, 11: D1 = Q0 X' + Q1 Q0' X, D0 = X, Z = Q1 Q0", (fmt(desm['D'][1]), fmt(desm['D'][0]), fmt(desm['Z']), desm['cost']),
      ("Q0 X' + Q1 Q0' X", 'X', 'Q1 Q0', (4, 8)))

# ====================================================================================== 5. sequence detectors
print('\n== 5. Sequence detectors: the prefix rule, the four versions, the sizes')
check('borders (the longest proper prefix that is also a suffix): 101 1, 1101 1, 01010 3, 1010 2, 11011 2, 1111 3, 1000 0, 10101 3',
      {p_: border(p_) for p_ in ('101', '1101', '01010', '1010', '11011', '1111', '1000', '10101')},
      {'101': 1, '1101': 1, '01010': 3, '1010': 2, '11011': 2, '1111': 3, '1000': 0, '10101': 3})
m101 = detector_mealy('101', True)
n101 = detector_mealy('101', False)
mo101 = detector_moore('101', True)
no101 = detector_moore('101', False)
check('the four versions of the 101 detector have 3 (Mealy, both), 3, 4 and 4 (Moore, both) states',
      (len(m101.states), len(n101.states), len(mo101.states), len(no101.states)), (3, 3, 4, 4))
check('Mealy, overlapping: S0 -0/0-> S0, -1/0-> S1; S1 -0/0-> S2, -1/0-> S1; S2 -0/0-> S0, -1/1-> S1 (after a match it goes to the border state S1)',
      [(m101.delta[(s_, x_)], m101.out[(s_, x_)]) for s_ in range(3) for x_ in (0, 1)], [(0, 0), (1, 0), (2, 0), (1, 0), (0, 0), (1, 1)])
check('Mealy, non-overlapping: the same table except S2 -1/1-> S0 (start again from nothing)',
      [(n101.delta[(s_, x_)], n101.out[(s_, x_)]) for s_ in range(3) for x_ in (0, 1)], [(0, 0), (1, 0), (2, 0), (1, 0), (0, 0), (0, 1)])
check('Moore, overlapping: S3 = found (output 1): S3 -0-> S2, -1-> S1 (the border); Moore, non-overlapping: S3 -0-> S0, -1-> S1 (as from S0)',
      ([(mo101.delta[(3, 0)], mo101.delta[(3, 1)]), (no101.delta[(3, 0)], no101.delta[(3, 1)])], mo101.out), ([(2, 1), (0, 1)], {0: 0, 1: 0, 2: 0, 3: 1}))
x51 = b2l('10101101')
outs = {'Mealy overlapping': s2b(m101.run(x51)[0]), 'Mealy non-overlapping': s2b(n101.run(x51)[0]),
        'Moore overlapping': s2b(mo101.outputs_with_final(x51)[0]), 'Moore non-overlapping': s2b(no101.outputs_with_final(x51)[0])}
check('input 1 0 1 0 1 1 0 1: Mealy overlapping 0 0 1 0 1 0 0 1 (matches end in cycles 2, 4, 7), Mealy non-overlapping 0 0 1 0 0 0 0 1 (cycles 2, 7), the Moore outputs the same one cycle later (cycles 3, 5, 8 and 3, 8)',
      outs, {'Mealy overlapping': '00101001', 'Mealy non-overlapping': '00100001', 'Moore overlapping': '000101001', 'Moore non-overlapping': '000100001'})

# the prefix rule agrees with the definition of a match on every input of 12 bits
bad = 0
for p_ in ('101', '1101', '01010', '1010', '11011'):
    for ov_ in (True, False):
        dm, dmo = detector_mealy(p_, ov_), detector_moore(p_, ov_)
        for xs_ in all_strings(2, 12):
            ref = detector_reference(p_, xs_, ov_)
            bad += int(dm.run(xs_)[0] != ref) + int(dmo.outputs_with_final(xs_)[0] != [0] + ref)
check('Mealy and Moore detectors of 101, 1101, 01010, 1010, 11011, overlapping or not, agree with the direct definition of a match on all 4096 inputs of 12 bits (the Moore output one cycle later)', bad, 0)

m1101 = detector_mealy('1101', True)
check('the 1101 detector built by the prefix rule: S0 (0/0, 1/0), S1 (0 -> S0, 1 -> S2), S2 (0 -> S3, 1 -> S2), S3 (0 -> S0, 1 -> S1 with the output 1)',
      [(m1101.delta[(s_, x_)], m1101.out[(s_, x_)]) for s_ in range(4) for x_ in (0, 1)], [(0, 0), (1, 0), (0, 0), (2, 0), (3, 0), (2, 0), (0, 0), (1, 1)])
check('the fall-back arcs of 1101: S1 on 0 (10 is no prefix) to S0; S2 on 1 (111 ends with the prefix 11) to S2; S3 on 0 (1100) to S0',
      [(longest_prefix_suffix('1101', '10'), longest_prefix_suffix('1101', '111'), longest_prefix_suffix('1101', '1100'))], [(0, 2, 0)])
m11011 = detector_mealy('11011', True)
check('11011 has the border 11 (length 2): the match arrow S4 -1/1-> S2 goes to the state of the border, and S4 on 0 (11010 has no suffix that is a prefix) goes to S0',
      (m11011.delta[(4, 1)], m11011.out[(4, 1)], m11011.delta[(4, 0)], m11011.out[(4, 0)]), (2, 1, 0, 0))

# the sizes: n for Mealy, n + 1 for Moore, for every pattern of 1 to 6 bits
okM = okO = 0
for n_ in range(1, 7):
    for pb_ in itertools.product('01', repeat=n_):
        p_ = ''.join(pb_)
        for ov_ in (True, False):
            okM += int(len(minimise_machine(detector_mealy(p_, ov_))[1].states) == n_ and detector_mealy(p_, ov_).n_reachable() == n_)
            okO += int(len(minimise_machine(detector_moore(p_, ov_))[1].states) == n_ + 1 and detector_moore(p_, ov_).n_reachable() == n_ + 1)
check('for all 126 patterns of 1 to 6 bits, overlapping or not (252 detectors): the prefix-rule Mealy detector is minimal with n states and the Moore detector is minimal with n + 1', (okM, okO), (252, 252))
check('flip-flops of the detectors in binary code: Mealy n = 3, 4, 5 -> 2, 2, 3; Moore n + 1 = 4, 5, 6 -> 2, 3, 3', ([min_bits(n_) for n_ in (3, 4, 5)], [min_bits(n_ + 1) for n_ in (3, 4, 5)]), ([2, 2, 3], [2, 3, 3]))

# ====================================================================================== 7. state reduction
print('\n== 7. State reduction: a seven-state machine in two ways, and its proof')
L7 = list('ABCDEFG')
tbl7 = {'A': (('C', 0), ('B', 0)), 'B': (('D', 0), ('A', 0)), 'C': (('E', 0), ('B', 0)), 'D': (('F', 0), ('A', 0)),
        'E': (('F', 0), ('G', 0)), 'F': (('E', 0), ('G', 0)), 'G': (('A', 0), ('D', 1))}
m7 = Machine('mealy', L7, 2, {(s_, x): tbl7[s_][x][0] for s_ in L7 for x in (0, 1)}, {(s_, x): tbl7[s_][x][1] for s_ in L7 for x in (0, 1)}, 'A', 'seven-state machine')
idx7 = {s_: i_ for i_, s_ in enumerate(L7)}
m7i = Machine('mealy', range(7), 2, {(idx7[s_], x): idx7[tbl7[s_][x][0]] for s_ in L7 for x in (0, 1)}, {(idx7[s_], x): tbl7[s_][x][1] for s_ in L7 for x in (0, 1)}, 0, 'seven-state machine (numbered)')


def norm(part):
    return sorted(tuple(sorted(b_)) for b_ in part)


r7, m7min = minimise_machine(m7)
check('the seven-state machine: all 7 states are reachable and the rows (next state, output) of all 7 states are different, so no two rows are equal',
      (m7.n_reachable(), len({tuple(tbl7[s_]) for s_ in L7})), (7, 7))
check('Moore\'s method: round 0 splits by output into ABCDEF | G; round 1 into ABCD | EF | G; round 2 into AB | CD | EF | G; round 3 changes nothing: the machine has 4 states',
      ([norm(p_) for p_ in r7], len(m7min.states)),
      ([[('A', 'B', 'C', 'D', 'E', 'F'), ('G',)], [('A', 'B', 'C', 'D'), ('E', 'F'), ('G',)], [('A', 'B'), ('C', 'D'), ('E', 'F'), ('G',)]], 4))
p7i = distinguishable_pairs(m7i)
check('implication table (the independent method): 21 pairs, 18 distinguishable and 3 equivalent, AB, CD and EF', (len(p7i), 21 - len(p7i), classes_from_pairs(m7i, p7i)), (18, 3, [[0, 1], [2, 3], [4, 5], [6]]))
dist_count = {d_: sum(1 for v_ in p7i.values() if v_ == d_) for d_ in (1, 2, 3)}
check('the distances of the 18 distinguishable pairs: 6 pairs told apart by one input symbol, 8 by two, 4 by three', dist_count, {1: 6, 2: 8, 3: 4})
sep_in, ok_dist = {}, True
for (a_, b_), d_ in sorted(p7i.items()):
    best = next(xs_ for L_ in range(1, 5) for xs_ in all_strings(2, L_) if m7i.run(xs_, a_)[0] != m7i.run(xs_, b_)[0])      # shortest separating input, by search
    sep_in[L7[a_] + L7[b_]] = (d_, s2b(best))
    ok_dist &= (len(best) == d_)
check('the shortest input that tells a pair apart (found by trying all inputs of 1, 2, 3 symbols) is as long as the distance of the implication table, for all 18 pairs', ok_dist, True)
check('examples: A and G are told apart by the input 1 (outputs 0 and 1), A and E by 1 1, A and C by 0 1 1',
      (sep_in['AG'], sep_in['AE'], sep_in['AC']), ((1, '1'), (2, '11'), (3, '011')))
print('   shortest separating input of each distinguishable pair (distance, input):', sep_in)
check('the pairs of equal behaviour: A and B, C and D, E and F go to the same blocks on both inputs (A -> C, B; B -> D, A: C and D are one block, A and B are one block)',
      [(L7[m7i.delta[(a_, 0)]], L7[m7i.delta[(a_, 1)]]) for a_ in (0, 1)] + [(L7[m7i.delta[(c_, 0)]], L7[m7i.delta[(c_, 1)]]) for c_ in (2, 3)] + [(L7[m7i.delta[(e_, 0)]], L7[m7i.delta[(e_, 1)]]) for e_ in (4, 5)],
      [('C', 'B'), ('D', 'A'), ('E', 'B'), ('F', 'A'), ('F', 'G'), ('E', 'G')])
check('proof: the reduced machine (AB, CD, EF, G) is equivalent to the original, by a search of all reachable pairs of the product machine, and by every input of 14 bits',
      (equivalent(m7, m7min), sum(m7.run(xs_)[0] != m7min.run(xs_)[0] for xs_ in all_strings(2, 14))), (True, 0))
check('the saving: 7 states need 3 flip-flops (one code left over), 4 states need 2 (no code left over)', (min_bits(7), min_bits(4)), (3, 2))
red = [(L7[0] + L7[1], 'AB'), ]
tab4 = [(s_, [(m7min.delta[(s_, x)], m7min.out[(s_, x)]) for x in (0, 1)]) for s_ in m7min.states]
check('the reduced table, with P = AB, Q = CD, R = EF, S = G: P: Q/0 P/0; Q: R/0 P/0; R: R/0 S/0; S: P/0 Q/1',
      tab4, [(0, [(1, 0), (0, 0)]), (1, [(2, 0), (0, 0)]), (2, [(2, 0), (3, 0)]), (3, [(0, 0), (1, 1)])])
# a table in which two rows are equal: merge, then look again
tblq = {'P': (('Q', 0), ('R', 0)), 'Q': (('S', 1), ('T', 0)), 'R': (('S', 1), ('T', 0)), 'S': (('P', 0), ('Q', 1)), 'T': (('P', 0), ('R', 1))}
SQ = list('PQRST')
mq = Machine('mealy', SQ, 2, {(s_, x): tblq[s_][x][0] for s_ in SQ for x in (0, 1)}, {(s_, x): tblq[s_][x][1] for s_ in SQ for x in (0, 1)}, 'P', 'five states')


def equal_rows(tbl):
    return [(a_, b_) for a_, b_ in itertools.combinations(sorted(tbl), 2) if tbl[a_] == tbl[b_]]


after = {s_: tuple(('Q' if n_ == 'R' else n_, z_) for n_, z_ in tblq[s_]) for s_ in 'PQST'}          # R merged into Q
rq, mqm = minimise_machine(mq)
check('five states P .. T: only Q and R have equal rows; after R is replaced by Q the rows of S (P/0 Q/1) and T (P/0 Q/1) are equal too; the merged table has no equal rows left: 3 states',
      (equal_rows(tblq), equal_rows(after), len(mqm.states)), ([('Q', 'R')], [('S', 'T')], 3))
check('Moore\'s method on the same table: round 0 already gives P | QR | ST, and round 1 changes nothing; the quotient machine is equivalent to the original',
      ([norm(p_) for p_ in rq], equivalent(mq, mqm)), ([[('P',), ('Q', 'R'), ('S', 'T')]], True))

# ====================================================================================== 8. state assignment
print('\n== 8. State assignment: the 1101 detector under all 24 assignments, and one-hot')
m1101 = detector_mealy('1101', True)
cost1101 = {a_: design_d(m1101, a_, 2)['cost'] for a_ in encodings(4, 2)}
best1101 = min(cost1101.values())
worst1101 = max(cost1101.values())
check('the 24 assignments of the four states of the 1101 detector to two flip-flops: the cheapest costs 4 terms and 7 literals and the dearest 8 terms and 18 literals',
      (len(cost1101), best1101, worst1101), (24, (4, 7), (8, 18)))
groups1101 = {}
for a_ in encodings(4, 2):
    groups1101.setdefault(canonical(a_, 2), []).append(a_)
check('the 24 assignments fall into 3 groups of 8 that differ only by renaming and complementing code bits: the groups are the three cyclic orders (S0 S1 S2 S3 as a loop of codes), distinguished by which two states are opposite (differ in both bits)',
      (len(groups1101), sorted(len(v_) for v_ in groups1101.values())), (3, [8, 8, 8]))
def opposite(a_):
    """the pairs of states whose codes differ in both bits"""
    return frozenset(frozenset((i_, j_)) for i_ in range(4) for j_ in range(i_ + 1, 4) if bin(a_[i_] ^ a_[j_]).count('1') == 2)


def bit_changes(m_, a_):
    """the number of code bits that change, added over the arrows between different states"""
    return sum(bin(a_[s_] ^ a_[m_.delta[(s_, x_)]]).count('1') for s_ in m_.states for x_ in range(m_.n_in) if m_.delta[(s_, x_)] != s_)


grp = {}
for k_, v_ in groups1101.items():
    grp[tuple(sorted(tuple(sorted(p_)) for p_ in opposite(v_[0])))] = (sorted({cost1101[a_] for a_ in v_}), {bit_changes(m1101, a_) for a_ in v_}, {opposite(a_) for a_ in v_} == {opposite(v_[0])})
check('the groups are told apart by which two pairs of states are opposite (codes differ in both bits); the cost is NOT the same inside a group, because complementing a code bit changes the sum of products',
      {k_: v_[0] for k_, v_ in grp.items()},
      {((0, 2), (1, 3)): [(4, 7), (4, 8)], ((0, 1), (2, 3)): [(4, 9), (5, 10)], ((0, 3), (1, 2)): [(6, 17), (7, 17), (7, 18), (8, 18)]})
check('the bit changes along the six arrows between different states are the same for the 8 members of a group: 7 for the Gray cycle (S0 S1 S2 S3 = 00 01 11 10), 9 for the group of opposite S0 S1, and 8 for the natural binary group; the rule "give neighbours adjacent codes" picks the best group here but does not rank the other two correctly',
      {k_: sorted(v_[1]) for k_, v_ in grp.items()}, {((0, 2), (1, 3)): [7], ((0, 1), (2, 3)): [9], ((0, 3), (1, 2)): [8]})
d_best = design_d(m1101, (1, 3, 2, 0), 2)
check("cheapest assignment S0 S1 S2 S3 = 01 11 10 00: D1 = X, D0 = Q0 X' + Q1', Z = Q1' Q0' X (4 terms, 7 literals)",
      (fmt(d_best['D'][1]), fmt(d_best['D'][0]), fmt(d_best['Z']), d_best['cost']), ('X', "Q0 X' + Q1'", "Q1' Q0' X", (4, 7)))
d_gray = design_d(m1101, (0, 1, 3, 2), 2)
check('Gray order S0 S1 S2 S3 = 00 01 11 10: D1 = Q0 X + Q1 Q0, D0 = X, Z = Q1 Q0\' X (4 terms, 8 literals)',
      (fmt(d_gray['D'][1]), fmt(d_gray['D'][0]), fmt(d_gray['Z']), d_gray['cost']), ('Q0 X + Q1 Q0', 'X', "Q1 Q0' X", (4, 8)))
d_nat = design_d(m1101, (0, 1, 2, 3), 2)
check("natural binary S0 S1 S2 S3 = 00 01 10 11: D1 = Q1 Q0' + Q1' Q0 X, D0 = Q1 Q0 X + Q1 Q0' X' + Q1' Q0' X, Z = Q1 Q0 X (6 terms, 17 literals)",
      (fmt(d_nat['D'][1]), fmt(d_nat['D'][0]), fmt(d_nat['Z']), d_nat['cost']),
      ("Q1 Q0' + Q1' Q0 X", "Q1 Q0 X + Q1 Q0' X' + Q1' Q0' X", 'Q1 Q0 X', (6, 17)))
bad = 0
for a_ in encodings(4, 2):
    des_ = design_d(m1101, a_, 2)
    for xs_ in all_strings(2, 10):
        s_, z_ = a_[0], []
        for x_ in xs_:
            nx_, zz_ = eval_design(des_, s_, x_)
            z_.append(zz_)
            s_ = nx_
        bad += int(z_ != m1101.run(xs_)[0])
check('every one of the 24 designs, run gate by gate from its start code, gives the output of the 1101 detector on all 1024 inputs of 10 bits', bad, 0)
oh = design_d(m1101, tuple(1 << i for i in range(4)), 4, unused='dc')
check("one-hot (Q3 Q2 Q1 Q0 = S3 .. S0) with the 12 unused codes as don't cares: D0 = Q2' X', D1 = Q2' Q1' X, D2 = Q3' Q0' X, D3 = Q2 X', Z = Q3 X (5 terms, 12 literals)",
      ([fmt(c_, ['Q3', 'Q2', 'Q1', 'Q0', 'X']) for c_ in oh['D']], fmt(oh['Z'], ['Q3', 'Q2', 'Q1', 'Q0', 'X']), oh['cost']),
      (["Q2' X'", "Q2' Q1' X", "Q3' Q0' X", "Q2 X'"], 'Q3 X', (5, 12)))


def one_hot_direct(m_):
    """the one-hot circuit read off the diagram: one product term (one state flip-flop and one input literal) for every arrow; D_t = sum of the terms of the arrows that enter t"""
    n_ = len(m_.states)
    D_, Z_ = [[] for _ in range(n_)], []
    for s_ in m_.states:
        for x_ in (0, 1):
            imp = ['-'] * n_ + [str(x_)]
            imp[n_ - 1 - s_] = '1'
            imp = ''.join(imp)
            D_[m_.delta[(s_, x_)]].append(imp)
            if m_.out[(s_, x_)]:
                Z_.append(imp)
    return D_, Z_


Dd, Zd = one_hot_direct(m1101)
names5 = ['Q3', 'Q2', 'Q1', 'Q0', 'X']
bad = 0
for xs_ in all_strings(2, 10):
    st_, z_ = [1, 0, 0, 0], []                                              # Q0 Q1 Q2 Q3 = S0 one-hot
    for x_ in xs_:
        bv_ = [st_[3], st_[2], st_[1], st_[0], x_]
        z_.append(eval_cover(Zd, bv_))
        st_ = [eval_cover(Dd[j_], bv_) for j_ in range(4)]
    bad += int(z_ != m1101.run(xs_)[0])
check('one-hot read off the diagram, one term per arrow: D0 = Q0 X\' + Q1 X\' + Q3 X\', D1 = Q0 X + Q3 X, D2 = Q1 X + Q2 X, D3 = Q2 X\', Z = Q3 X: 9 terms and 18 literals, and it runs as the machine on all 1024 inputs of 10 bits',
      ([fmt(c_, names5) for c_ in Dd], fmt(Zd, names5), (sum(len(c_) for c_ in Dd) + len(Zd), sum(literals(p_) for c_ in Dd + [Zd] for p_ in c_)), bad),
      (["Q0 X' + Q1 X' + Q3 X'", 'Q0 X + Q3 X', 'Q1 X + Q2 X', "Q2 X'"], 'Q3 X', (9, 18), 0))
check('the one-hot invariant (exactly one flip-flop is 1) is what lets the minimiser use the 12 unused codes: with them as don\'t cares the same machine needs 5 terms and 12 literals instead of 9 and 18', (oh['cost'], (9, 18)), ((5, 12), (9, 18)))

# ====================================================================================== 9. unused states and the lock-up
print('\n== 9. Unused states: the 01010 detector in three flip-flops, the lock-up, and the remedy')
names4 = ['Q2', 'Q1', 'Q0', 'X']
m01010 = detector_mealy('01010', True)
check('01010 (border 010, length 3): S0: 0 -> S1, 1 -> S0; S1: 0 -> S1, 1 -> S2; S2: 0 -> S3, 1 -> S0; S3: 0 -> S1, 1 -> S4; S4: 0 -> S3 with the output 1 (the border state), 1 -> S0',
      m01010.table(), [(0, [(1, 0), (0, 0)]), (1, [(1, 0), (2, 0)]), (2, [(3, 0), (0, 0)]), (3, [(1, 0), (4, 0)]), (4, [(3, 1), (0, 0)])])
check('five states need 3 flip-flops and leave 3 codes unused', (min_bits(5), 8 - 5), (3, 3))


def unused_report(des_, assign_):
    """for every unused code: (code, [(next code, output) for X = 0, 1]) and the set of unused codes that can never reach a used code"""
    used = set(assign_)
    unused = [c_ for c_ in range(1 << des_['k']) if c_ not in used]
    nxt = {c_: [eval_design(des_, c_, x_) for x_ in (0, 1)] for c_ in unused}
    ok = {c_ for c_ in unused if any(n_ in used for n_, _ in nxt[c_])}
    grow = True
    while grow:
        grow = False
        for c_ in unused:
            if c_ not in ok and any(n_ in ok for n_, _ in nxt[c_]):
                ok.add(c_)
                grow = True
    return nxt, sorted(set(unused) - ok)


nat5 = (0, 1, 2, 3, 4)
dn = design_d(m01010, nat5, 3)
check("natural binary S0 .. S4 = 000 .. 100: D2 = Q1 Q0 X, D1 = Q1 Q0' X' + Q1' Q0 X + Q2 X', D0 = X', Z = Q2 X' (6 terms, 14 literals)",
      (fmt(dn['D'][2], names4), fmt(dn['D'][1], names4), fmt(dn['D'][0], names4), fmt(dn['Z'], names4), dn['cost']),
      ('Q1 Q0 X', "Q1 Q0' X' + Q1' Q0 X + Q2 X'", "X'", "Q2 X'", (6, 14)))


def run_design(des_, assign_, m_, nbits, start=None):
    bad_ = 0
    for xs_ in all_strings(2, nbits):
        s_, z_ = assign_[m_.init] if start is None else start, []
        for x_ in xs_:
            nx_, zz_ = eval_design(des_, s_, x_)
            z_.append(zz_)
            s_ = nx_
        bad_ += int(z_ != m_.run(xs_)[0])
    return bad_


check('run gate by gate from S0 = 000, it gives the output of the 01010 detector on all 4096 inputs of 12 bits', run_design(dn, nat5, m01010, 12), 0)
nxt_n, stuck_n = unused_report(dn, nat5)
check('the unused codes of the natural assignment: 101 -> 011 (X = 0) or 010 (X = 1); 110 -> 011 or 000; 111 -> 011 or 100: each leaves at once for a used state, and Z = Q2 X\' is 1 whenever X = 0 in any of them (a false output)',
      ({bits(c_, 3): [(bits(n_, 3), z_) for n_, z_ in v_] for c_, v_ in nxt_n.items()}, stuck_n),
      ({'101': [('011', 1), ('010', 0)], '110': [('011', 1), ('000', 0)], '111': [('011', 1), ('100', 0)]}, []))

a2 = (1, 2, 3, 5, 6)
d2 = design_d(m01010, a2, 3)
check("assignment S0 .. S4 = 001 010 011 101 110: D2 = Q1 Q0 X' + Q2 Q0 X + Q2 Q0' X', D1 = Q1' X' + Q2 Q0 + Q2' Q0', D0 = Q1 Q0 + Q2 Q0' + Q2' X, Z = Q2 Q0' X' (10 terms, 24 literals)",
      (fmt(d2['D'][2], names4), fmt(d2['D'][1], names4), fmt(d2['D'][0], names4), fmt(d2['Z'], names4), d2['cost']),
      ("Q1 Q0 X' + Q2 Q0 X + Q2 Q0' X'", "Q1' X' + Q2 Q0 + Q2' Q0'", "Q1 Q0 + Q2 Q0' + Q2' X", "Q2 Q0' X'", (10, 24)))
check('and it also runs as the detector from its start code on all 4096 inputs of 12 bits: a design can be right on every used row and still be wrong in the unused rows', run_design(d2, a2, m01010, 12), 0)
nxt_2, stuck_2 = unused_report(d2, a2)
check('the unused codes of that assignment: 000 -> 010 or 011; 100 -> 111 or 001; 111 -> 111 on both inputs: the state 111 is a LOCK-UP (a trap that no input can leave) and 100 enters it',
      ({bits(c_, 3): [(bits(n_, 3), z_) for n_, z_ in v_] for c_, v_ in nxt_2.items()}, stuck_2),
      ({'000': [('010', 0), ('011', 0)], '100': [('111', 1), ('001', 0)], '111': [('111', 0), ('111', 0)]}, [7]))
count_lock, cheap = 0, {}
for a_ in encodings(5, 3):
    d_ = design_d(m01010, a_, 3)
    cheap[a_] = d_['cost']
    count_lock += int(bool(unused_report(d_, a_)[1]))
best5 = min(cheap.values())
check('over all 6720 assignments of 5 states to 3 flip-flops (each minimised with the unused codes as don\'t cares), 12 designs contain a lock-up in this minimiser (the number depends on how the minimiser breaks ties between equal covers)',
      (len(cheap), count_lock), (6720, 12))
check('the cheapest of the 6720 costs 4 terms and 10 literals (12 assignments), the natural order costs 6 terms and 14 literals, and the lock-up design above costs 10 terms and 24 literals',
      (best5, sum(1 for v_ in cheap.values() if v_ == best5), cheap[nat5], cheap[a2]), ((4, 10), 12, (6, 14), (10, 24)))
cheaper = sum(1 for v_ in cheap.values() if v_ < cheap[nat5])
print('   assignments cheaper than the natural order (terms first, then literals):', cheaper, 'of 6720')
# the remedy: write the unused rows into the table (next state S0, output 0) and minimise the completed table
full = Machine('mealy', range(8), 2, {**{(s_, x_): m01010.delta[(s_, x_)] for s_ in range(5) for x_ in (0, 1)}, **{(s_, x_): 0 for s_ in range(5, 8) for x_ in (0, 1)}},
               {**{(s_, x_): m01010.out[(s_, x_)] for s_ in range(5) for x_ in (0, 1)}, **{(s_, x_): 0 for s_ in range(5, 8) for x_ in (0, 1)}}, 0, 'completed table')
# the full machine's states 5, 6, 7 get the three unused codes of the assignment
a2_full = tuple(a2) + tuple(c_ for c_ in range(8) if c_ not in a2)
d2f = design_d(full, a2_full, 3)
nxt_f, stuck_f = unused_report(d2f, a2)
check('remedy: write the three unused rows into the table (next state S0, output 0) and minimise again: no lock-up, no false output (the three rows of the unused codes go to 001 with Z = 0), at a cost of more literals',
      ({bits(c_, 3): [(bits(n_, 3), z_) for n_, z_ in v_] for c_, v_ in nxt_f.items()}, stuck_f, run_design(d2f, a2, m01010, 12), d2f['cost']),
      ({'000': [('001', 0), ('001', 0)], '100': [('001', 0), ('001', 0)], '111': [('001', 0), ('001', 0)]}, [], 0, d2f['cost']))
print('   cost after the remedy:', d2f['cost'], '(before: (10, 24))')

# example B (JK counter with enable) and Q17's lock-up are checked in the part for the questions; here the general rule: the unused row of a JK counter
check('example B again: its unused state 11 holds on X = 0 and goes to 00 on X = 1, so one X = 1 pulse frees it (a counter that counts pulses starts correctly after at most one pulse)',
      ([bits(exB.delta[(3, x_)], 2) for x_ in (0, 1)], exB.reachable(3)), (['11', '00'], [3, 0, 1, 2]))

# ====================================================================================== 10. four classic machines
print('\n== 10. Four classic machines: serial adder, serial 2\'s complementer, modulo-3 recogniser, parity')
# serial adder: the input number is (a << 1) | b, the state is the carry, the output is the sum bit
add_d = {(c_, ab_): ((((ab_ >> 1) & 1) + (ab_ & 1) + c_) >> 1) for c_ in (0, 1) for ab_ in range(4)}
add_o = {(c_, ab_): (((ab_ >> 1) & 1) ^ (ab_ & 1) ^ c_) for c_ in (0, 1) for ab_ in range(4)}
add_m = Machine('mealy', [0, 1], 4, add_d, add_o, 0, 'serial adder')


def lsb(v_, n_=8):
    return [(v_ >> i_) & 1 for i_ in range(n_)]


def from_lsb(bs_):
    return sum(b_ << i_ for i_, b_ in enumerate(bs_))


a_in, b_in = lsb(45), lsb(27)
z_add, st_add = add_m.run([(a_ << 1) | b_ for a_, b_ in zip(a_in, b_in)])
check('serial adder, least significant bit first: 45 + 27 = 72: the sum bits (LSB first) are 0 0 0 1 0 0 1 0 and the carries (the states) 0 1 1 1 1 1 1 0 0',
      (s2b(z_add), ''.join(map(str, st_add)), from_lsb(z_add)), ('00010010', '011111100', 72))
bad = 0
for a_ in range(256):
    for b_ in range(256):
        z_, st_ = add_m.run([(x_ << 1) | y_ for x_, y_ in zip(lsb(a_), lsb(b_))])
        bad += int(from_lsb(z_) != (a_ + b_) % 256 or st_[-1] != (a_ + b_) // 256)
check('the 2-state serial adder gives (a + b) mod 256 and, in the final state, the carry out, for all 65536 pairs of bytes', bad, 0)
check('the serial adder is minimal (2 states, both reachable, 1 flip-flop): the carry; its equations are D = A B + A C + B C (the carry out) and Z = A xor B xor C (a full adder and one flip-flop)',
      (len(minimise_machine(add_m)[1].states), add_m.n_reachable(),
       all(add_d[(c_, ab_)] == int(((ab_ >> 1) & (ab_ & 1)) | (((ab_ >> 1) | (ab_ & 1)) & c_)) for c_ in (0, 1) for ab_ in range(4))), (2, 2, True))
# serial 2's complementer: state 0 = no 1 seen yet, state 1 = a 1 has been seen
tc = Machine('mealy', [0, 1], 2, {(0, 0): 0, (0, 1): 1, (1, 0): 1, (1, 1): 1}, {(0, 0): 0, (0, 1): 1, (1, 0): 1, (1, 1): 0}, 0, "serial 2's complementer")
z_tc, st_tc = tc.run(lsb(108))
check("serial 2's complementer: 108 = 0110 1100 (LSB first 0 0 1 1 0 1 1 0) gives 0 0 1 0 1 0 0 1 = 148 = 256 - 108 (copy up to and including the first 1, then invert)",
      (s2b(lsb(108)), s2b(z_tc), from_lsb(z_tc), ''.join(map(str, st_tc))), ('00110110', '00101001', 148, '000111111'))
check("the machine gives 256 - v (mod 256) for all 256 bytes, in 2 states (1 flip-flop); the input 0 is its own complement",
      (sum(from_lsb(tc.run(lsb(v_))[0]) != (-v_) % 256 for v_ in range(256)), len(minimise_machine(tc)[1].states)), (0, 2))
check("the complementer's equations: state = 'a 1 has been seen' (D = Q + X), output Z = X xor Q: 1 flip-flop and one XOR gate and one OR gate",
      all(tc.delta[(q_, x_)] == (q_ | x_) and tc.out[(q_, x_)] == (q_ ^ x_) for q_ in (0, 1) for x_ in (0, 1)), True)
# modulo-3 recogniser: the state is the remainder of the number read so far (most significant bit first)
mod3 = Machine('moore', [0, 1, 2], 2, {(r_, b_): (2 * r_ + b_) % 3 for r_ in range(3) for b_ in (0, 1)}, {r_: int(r_ == 0) for r_ in range(3)}, 0, 'mod-3 recogniser')
bits107 = [int(c_) for c_ in format(107, 'b')]
z_m3, st_m3 = mod3.outputs_with_final(bits107)
check('modulo-3 recogniser: delta(r, b) = (2 r + b) mod 3; the number 107 = 1101011 read MSB first takes the machine through the states 0 1 0 0 1 2 2 2', ''.join(map(str, st_m3)), '01001222')
print('   states for 107 =', format(107, 'b'), ':', st_m3, ' output', z_m3)
check('the final state is the remainder: 107 = 3 x 35 + 2, so the machine ends in state 2 (not a multiple of 3, output 0)', (st_m3[-1], 107 % 3, z_m3[-1]), (2, 2, 0))
check('for every number of 1 to 12 bits (MSB first) the final state is the number mod 3, and the output (a Moore output, one cycle late) is 1 exactly for the multiples of 3',
      sum(1 for n_ in range(0, 4096) if mod3.outputs_with_final([int(c_) for c_ in format(n_, 'b')])[1][-1] != n_ % 3
          or mod3.outputs_with_final([int(c_) for c_ in format(n_, 'b')])[0][-1] != int(n_ % 3 == 0)), 0)
check('minimal: 3 states (2 flip-flops, one code unused), all three reachable', (len(minimise_machine(mod3)[1].states), mod3.n_reachable()), (3, 3))
# parity: a T flip-flop with T = X, Moore output = state
par = Machine('moore', [0, 1], 2, {(s_, x_): s_ ^ x_ for s_ in (0, 1) for x_ in (0, 1)}, {0: 0, 1: 1}, 0, 'parity (T flip-flop)')
check('parity: the state is the parity of the number of 1s so far; T = X (a T flip-flop) is the whole circuit; the input 1 1 0 1 0 1 1 1 (six 1s) gives the states 0 1 0 0 1 1 0 1 0', s2b(par.run(b2l('11010111'))[1]), '010011010')
print('   parity states for 1 1 0 1 0 1 1 1:', par.run(b2l('11010111'))[1])
check('the parity machine is minimal (2 states) and its state after any 12-bit input is the number of 1s mod 2', (len(minimise_machine(par)[1].states), sum(par.run(xs_)[1][-1] != sum(xs_) % 2 for xs_ in all_strings(2, 12))), (2, 0))
print('all classic machines checked')

# ====================================================================================== 11. converting between Mealy and Moore
print('\n== 11. Converting between Mealy and Moore: the 101 detector both ways')
pair101 = mealy_to_moore(m101)
check('pair construction on the Mealy 101 detector (3 states): the reachable pairs (state, output) are (S0, 0) (S1, 0) (S2, 0) (S1, 1): 4 states, and the machine is the Moore 101 detector (product-machine test)',
      (sorted(pair101.states), equivalent(pair101, mo101), len(minimise_machine(pair101)[1].states)), ([(0, 0), (1, 0), (1, 1), (2, 0)], True, 4))
check('the pair (S1, 1) is the "found" state S3: it is entered on the arrow S2 -1/1-> S1 and its Moore output is 1', (pair101.out[(1, 1)], [s_ for s_ in pair101.states if pair101.delta[(s_, 1)] == (1, 1)]), (1, [(2, 0)]))
dest101 = moore_to_mealy(mo101)
check('destination rule on the Moore detector: the Mealy machine with the same 4 states has the output 1 on the arrows that enter S3, and it equals the Mealy detector after reduction: 4 -> 3 states; its output comes one cycle EARLIER than the Moore output',
      (len(dest101.states), len(minimise_machine(dest101)[1].states), equivalent(minimise_machine(dest101)[1], m101), compare_shifted(dest101, mo101, 12)), (4, 3, True, 0))
same101 = moore_to_mealy_same_cycle(mo101)
check('source rule: output of a state put on every arrow that LEAVES it: the Mealy machine gives the Moore output stream in the same cycles (all inputs of 12 bits) and keeps all 4 states',
      (sum(same101.run(xs_)[0] != mo101.run(xs_)[0] for xs_ in all_strings(2, 12)), len(minimise_machine(same101)[1].states)), (0, 4))
print('all conversions checked')

# ====================================================================================== 12. timing: when does an output change, and can it glitch?
print('\n== 12. Timing of the Mealy, registered-Mealy and Moore outputs')
wv, t_end_ = detector_circuits([0, 1, 0, 1, 1, 0, 1])
check('X rises at 14, 54, 114 ns and falls at 34, 94, 134 ns (it changes 4 ns after a clock edge, edges at 10 + 20 k)', [t_ for t_, v_ in wv['X'] if t_ > 0], [14, 34, 54, 94, 114, 134])
check('Mealy output Z = Q1 X: pulses (55, 73) and (115, 133) ns, each 18 ns wide = T - x_d + t_cq (20 - 4 + 2), starting 1 ns (one gate) after X rises and ending 1 ns after Q1 falls',
      (pulses(wv['Zm']), [b_ - a_ for a_, b_ in pulses(wv['Zm'])]), ([(55, 73), (115, 133)], [18, 18]))
check('registered Mealy output (one more flip-flop on Z): pulses (72, 92) and (132, 152) ns, a full 20 ns wide, one cycle after the Mealy pulses and a full period long',
      (pulses(wv['Zreg']), [b_ - a_ for a_, b_ in pulses(wv['Zreg'])]), ([(72, 92), (132, 152)], [20, 20]))
check('Moore output Z = Q1 Q0: pulses (73, 93) and (133, 153) ns, a full 20 ns wide, changing only 3 ns (t_cq + one gate) after a clock edge (70, 90, 130, 150)',
      (pulses(wv['Zo']), [b_ - a_ for a_, b_ in pulses(wv['Zo'])]), ([(73, 93), (133, 153)], [20, 20]))
check('cycle k lies between the clock edges at 10 + 20 (k - 1) and 10 + 20 k: the Mealy pulses start in the cycles 3 and 6 (the cycles of the last 1 of each match), the Moore pulses in the cycles 4 and 7, one cycle later',
      ([(t_ - 10) // 20 + 1 for t_, _ in pulses(wv['Zm'])], [(t_ - 10) // 20 + 1 for t_, _ in pulses(wv['Zo'])]), ([3, 6], [4, 7]))
wgl, _ = detector_circuits([0, 1, 0, 0, 0, 0, 0], glitch=(60, 62))
check('figure 15a: X = 0 1 0 0 0 0 0 with an extra 2 ns pulse on X at 60 .. 62 ns (while Q1 = 1, X = 0): the Mealy output has a false 1 at 61 .. 63 ns, the registered output ignores it, and the states stay A B C A A',
      (pulses(wgl['Zm']), pulses(wgl['Zreg']), [word(wgl, ['M0', 'M1'], 20 + 20 * k_) for k_ in range(5)]), ([(61, 63)], [], [0, 1, 2, 0, 0]))
wdc, _ = detector_circuits([0, 1, 0, 0, 0, 0, 0], tcq_o=(2, 3))
check('figure 15b: the Moore output Q1 Q0 of the same input with the low state flip-flop 1 ns slower (t_cq = 2 for Q1, 3 for Q0): the state goes 01 -> 10 at the edge at 50 ns, passes through 11 for 1 ns, and Z = Q1 Q0 shows a 1 ns pulse (53, 54)',
      (pulses(wdc['Zo']), [(t_, word(wdc, ['N0', 'N1'], t_ + 0.5)) for t_ in (51, 52, 53, 54)]), ([(53, 54)], [(51, 1), (52, 3), (53, 2), (54, 2)]))
check('with equal clock-to-Q times (2, 2) the same input gives no pulse: the glitch needs different delays', pulses(detector_circuits([0, 1, 0, 0, 0, 0, 0], tcq_o=(2, 2))[0]['Zo']), [])


def transient_exposed(m_, assign_, k_, zfun):
    """True if some arrow of the Moore machine can pass through a code whose decoded output differs from both ends (a possible glitch when the bits change at different times)"""
    for s_ in m_.states:
        for x_ in range(m_.n_in):
            t_ = m_.delta[(s_, x_)]
            a_, b_ = assign_[s_], assign_[t_]
            if a_ == b_ or zfun(a_) != zfun(b_):
                continue
            diff = a_ ^ b_
            for sub in range(1 << k_):
                if sub & ~diff:
                    continue
                c_ = a_ ^ sub                      # some of the differing bits have changed
                if c_ not in (a_, b_) and zfun(c_) != zfun(a_):
                    return True
    return False


exp2 = 0
for a_ in encodings(4, 2):
    code3 = a_[3]
    exp2 += int(transient_exposed(mo101, a_, 2, lambda c_, code3=code3: int(c_ == code3)))
check('Remedy check 1: with two flip-flops, every one of the 24 assignments of the Moore 101 detector has an arrow whose two-bit change can pass through the code of the output state S3 (the three states S0 S1 S2 form a triangle on a square)', exp2, 24)
free3 = sum(1 for a_ in encodings(4, 3) if not transient_exposed(mo101, a_, 3, lambda c_, code3=a_[3]: int(c_ == code3)))
check('Remedy check 2: with three flip-flops, an output decoded as "the code of S3" and 0 elsewhere (unused codes included) can be made safe: of the 1680 assignments, this many have no arrow that can pass through the code of S3',
      (free3 > 0, free3), (True, free3))
print('   glitch-free assignments with three flip-flops:', free3, 'of 1680')
oh_codes = tuple(1 << i for i in range(4))
check('Remedy check 3: in the one-hot code the output is one flip-flop (Q3), so no multi-bit change can make it glitch', transient_exposed(mo101, oh_codes, 4, lambda c_: (c_ >> 3) & 1), False)
print('all timing numbers of the note checked')

# ====================================================================================== 13. the two past-year questions
print('\n== 13. Past-year questions: 2019 Q39 (key C) and 2020 Q39 (key A)')
# ---- 2019 Q39: D flip-flop, D = NAND(Q, MUX(A; 1 -> Q, 0 -> Qbar))
def next_2019(q_, a_):
    mux = q_ if a_ else 1 - q_
    return 1 - (q_ & mux)


tab19 = {(q_, a_): next_2019(q_, a_) for q_ in (0, 1) for a_ in (0, 1)}
check('2019 Q39: D = NAND(Q, MUX): with A = 1 the mux passes Q and D = Q\'; with A = 0 it passes Q\' and D = 1; the table (Q, A) -> next Q is (0, 0) 1, (0, 1) 1, (1, 0) 1, (1, 1) 0, which is D = A\' + Q\' = (A Q)\'',
      (tab19, all(tab19[(q_, a_)] == int(not (a_ and q_)) for q_ in (0, 1) for a_ in (0, 1))), ({(0, 0): 1, (0, 1): 1, (1, 0): 1, (1, 1): 0}, True))
options19 = {'A': lambda q_, a_: q_ ^ a_,                        # both states loop on A = 0 and swap on A = 1
             'B': lambda q_, a_: a_ & (1 - q_),                  # Q = 0: loop on A = 0, to 1 on A = 1; Q = 1: to 0 on both
             'C': lambda q_, a_: 1 if (q_ == 0 or a_ == 0) else 0,   # Q = 0: to 1 on both; Q = 1: loop on A = 0, to 0 on A = 1
             'D': lambda q_, a_: 1 - a_}                         # Q = 0: loop on A = 1, to 1 on A = 0; Q = 1: loop on A = 0, to 0 on A = 1
agree19 = [k_ for k_, f_ in options19.items() if all(f_(q_, a_) == tab19[(q_, a_)] for q_ in (0, 1) for a_ in (0, 1))]
check('the four diagrams of 2019 Q39 as next-state tables: only (C) agrees with the circuit (A is Q xor A, B is A Q\', D is A\', which does not depend on Q)', (agree19, [tuple(options19[k_](q_, a_) for q_ in (0, 1) for a_ in (0, 1)) for k_ in 'ABCD']),
      (['C'], [(0, 1, 1, 0), (0, 1, 0, 0), (1, 1, 1, 0), (1, 0, 1, 0)]))   # the order of the tuples is (Q, A) = 00, 01, 10, 11
# the circuit itself on the event simulator: one clock from every (Q, A)
res19 = {}
for q0_ in (0, 1):
    for a_ in (0, 1):
        sim = ESim()
        sim.drive('A', [], init=a_)
        sim.drive('CLK', [(30, 1), (40, 0)], init=0)
        sim.gate('MUX', lambda a, q, qn: q if a else qn, ['A', 'Q', 'QN'], 1)
        sim.gate('D', lambda q, m: 1 - (q & m), ['Q', 'MUX'], 1)
        sim.ff('Q', 'D', 'CLK', tcq=2, qbar='QN')
        w_ = sim.run(60, init={'Q': q0_})
        res19[(q0_, a_)] = val(w_, 'Q', 50)
check('the circuit itself on the event simulator (mux, NAND and flip-flop, one clock from each (Q, A)) gives the same four next states', res19, tab19)
seq19 = {}
for a_ in (1, 0):
    sim = ESim()
    sim.drive('A', [], init=a_)
    sim.drive('CLK', [(30 + 20 * k_ + 10 * j_, 1 - j_) for k_ in range(6) for j_ in (0, 1)], init=0)
    sim.gate('MUX', lambda a, q, qn: q if a else qn, ['A', 'Q', 'QN'], 1)
    sim.gate('D', lambda q, m: 1 - (q & m), ['Q', 'MUX'], 1)
    sim.ff('Q', 'D', 'CLK', tcq=2, qbar='QN')
    w_ = sim.run(30 + 20 * 6 + 10, init={'Q': 0})
    seq19[a_] = [val(w_, 'Q', 20)] + [val(w_, 'Q', 30 + 20 * k_ + 10) for k_ in range(5)]
check('from Q = 0 with A held at 1 the output goes 0 1 0 1 0 1 (it toggles); with A held at 0 it goes 0 1 1 1 1 1 (it sets and stays)', seq19, {1: [0, 1, 0, 1, 0, 1], 0: [0, 1, 1, 1, 1, 1]})
# ---- 2020 Q39: the diagram, read as a table
d2020 = {0: ((1, 0), (0, 0)), 1: ((1, 0), (2, 0)), 2: ((3, 0), (0, 0)), 3: ((1, 0), (4, 0)), 4: ((3, 1), (0, 0))}      # state: (next/out on 0, next/out on 1)
m2020 = Machine('mealy', range(5), 2, {(s_, x_): d2020[s_][x_][0] for s_ in range(5) for x_ in (0, 1)}, {(s_, x_): d2020[s_][x_][1] for s_ in range(5) for x_ in (0, 1)}, 0, '2020 Q39')
check('2020 Q39: the diagram read as a table (S0: 0/0 to S1, 1/0 to S0; S1: 0/0 to S1, 1/0 to S2; S2: 0/0 to S3, 1/0 to S0; S3: 0/0 to S1, 1/0 to S4; S4: 0/1 to S3, 1/0 to S0) equals the overlapping Mealy detector of 01010 built by the prefix rule',
      (m2020.table() == detector_mealy('01010', True).table(), equivalent(m2020, detector_mealy('01010', True)), m2020.n_reachable(), len(minimise_machine(m2020)[1].states)), (True, True, 5, 5))
ones5 = [s2b(xs_) for xs_ in all_strings(2, 5) if m2020.run(xs_)[0][-1] == 1]
check('of all 32 inputs of 5 bits applied from S0 only 0 1 0 1 0 ends with an output 1', ones5, ['01010'])
check('the other three options give no 1 at any bit: 0 1 0 1 1, 0 1 1 1 0 and 0 1 0 0 1 each produce the output 0 0 0 0 0',
      {o_: s2b(m2020.run(b2l(o_))[0]) for o_ in ('01011', '01110', '01001')}, {'01011': '00000', '01110': '00000', '01001': '00000'})
check('the only arrow with the output 1 is S4 -0/1-> S3 (the main path S0 -0-> S1 -1-> S2 -0-> S3 -1-> S4 spells 0 1 0 1; the output arrow adds the last 0)',
      ([(s_, x_) for s_ in range(5) for x_ in (0, 1) if m2020.out[(s_, x_)]], [m2020.run(b2l('0101'))[1]]), ([(4, 0)], [[0, 1, 2, 3, 4]]))
check('a five-bit Mealy detector has 5 states and 3 flip-flops; the Moore detector has 6 states and the same 3 flip-flops', (len(m2020.states), min_bits(5), len(detector_moore('01010', True).states), min_bits(6)), (5, 3, 6, 3))
print('both past-year questions verified')

# ====================================================================================== 14. numbers of the note that no earlier part checks
print('\n== 14. Further numbers of the note')
# ---- section 2: the waveform of figure 2
x_edge = b2l('0110100')
check('figure 2: the input 0 1 1 0 1 0 0 gives the Mealy edge-detector output 0 1 0 1 1 1 0 and the Moore output (cycles 0 .. 7) 0 0 1 0 1 1 1 0',
      (s2b(edge.run(x_edge)[0]), s2b(edge_moore.outputs_with_final(x_edge)[0])), ('0101110', '00101110'))
# ---- section 3: figure 3 shows the machines of the pattern 10
m10 = detector_mealy('10', True)
check('figure 3a: the Mealy detector of the pattern 10: S0 -0/0-> S0, S0 -1/0-> S1, S1 -0/1-> S0, S1 -1/0-> S1 (the output 1 is on S1 -0->: a falling edge)',
      [(m10.delta[(s_, x)], m10.out[(s_, x)]) for s_ in (0, 1) for x in (0, 1)], [(0, 0), (1, 0), (0, 1), (1, 0)])
mo10 = detector_moore('10', True)
check('figure 3b: the Moore detector of 10 has 3 states and the output 1 only in the found state', (len(mo10.states), sorted(s_ for s_ in mo10.states if mo10.out[s_])), (3, [2]))
# ---- section 4.1: example A on the input 0 1 0 1 1 0 1
zsA, ssA = exA.run(b2l('0101101'))
check('example A on 0 1 0 1 1 0 1 from 00: the states 00 00 01 10 01 11 10 01 and the output 0 0 0 1 0 0 1, which is the output of the 101 detector',
      ([bits(s_, 2) for s_ in ssA], s2b(zsA), s2b(m101.run(b2l('0101101'))[0])), (['00', '00', '01', '10', '01', '11', '10', '01'], '0001001', '0001001'))


# ---- section 6: the Moore 101 detector from its equations
def moore_eq_next(s_, x):
    q1, q0 = (s_ >> 1) & 1, s_ & 1
    return (((q0 & (1 - x)) | (q1 & (1 - q0) & x)) << 1) | x


def moore_eq_out(s_):
    return ((s_ >> 1) & 1) & (s_ & 1)


bad = sum(1 for s_ in range(4) for x in (0, 1) if moore_eq_next(s_, x) != mo101.delta[(s_, x)]) + sum(1 for s_ in range(4) if moore_eq_out(s_) != mo101.out[s_])
check("Moore 101 detector with S0 .. S3 = 00, 01, 10, 11: D0 = X, D1 = Q0 X' + Q1 Q0' X, Z = Q1 Q0 reproduce all 8 rows of its table and its 4 outputs", bad, 0)
meq = machine_from_functions('moore', 2, 1, moore_eq_next, moore_eq_out, 0, 'Moore 101 from its equations')
check('and the machine made of those equations is equivalent to the Moore 101 detector (product-machine search; 4 states, all reachable)', (equivalent(meq, mo101), meq.n_reachable()), (True, 4))


# ---- section 5.2: the window (shift-register) detector
def window_detector(p):
    n = len(p)
    k = n - 1
    states = list(range(1 << k))                          # the last n - 1 inputs, the oldest in the highest bit
    delta = {(w, x): ((w << 1) | x) & ((1 << k) - 1) for w in states for x in (0, 1)}
    out = {(w, x): int(format((w << 1) | x, f'0{n}b') == p) for w in states for x in (0, 1)}
    return Machine('mealy', states, 2, delta, out, 0, f'window detector of {p}')


win = {p_: window_detector(p_) for p_ in ('101', '1101')}
check('window (shift-register) detectors keep the last n - 1 inputs: 4 states for 101 and 8 for 1101, all reachable, equivalent to the minimal detectors, which have 3 and 4 states',
      [(len(win[p_].states), win[p_].n_reachable(), equivalent(win[p_], detector_mealy(p_, True)), len(minimise_machine(win[p_])[1].states)) for p_ in ('101', '1101')],
      [(4, 4, True, 3), (8, 8, True, 4)])


# ---- section 7: a pair at distance d is separated in round d - 1
def block_of(part, s_):
    for i_, b_ in enumerate(part):
        if s_ in b_:
            return i_


sep = {}
for (a_, b_), d_ in p7i.items():
    A_, B_ = L7[a_], L7[b_]
    j_ = next(j for j, part in enumerate(r7) if block_of(part, A_) != block_of(part, B_))
    sep[(A_, B_)] = (d_, j_)
check('seven-state machine: each of the 21 - 3 = 18 distinguishable pairs, at distance d (the shortest input string that tells them apart), is first separated in round d - 1',
      (len(sep), all(j_ == d_ - 1 for d_, j_ in sep.values()), sorted({d_ for d_, _ in sep.values()})), (18, True, [1, 2, 3]))

# ---- section 8: counting the really different assignments
res = {}
for N_, k_ in ((2, 2), (3, 2), (4, 2), (4, 3), (5, 3), (6, 3), (7, 3), (8, 3)):
    P_ = math.perm(1 << k_, N_)
    res[(N_, k_)] = (P_, len(distinct_encodings(N_, k_)), P_ / (math.factorial(k_) * (1 << k_)))
check('enumeration of the groups: (3, 2) 3, (4, 2) 3, (5, 3) 140, (6, 3) 420, (7, 3) 840, (8, 3) 840: all equal P / (k! 2^k)',
      [(k_, res[k_][1], res[k_][1] == res[k_][2]) for k_ in ((3, 2), (4, 2), (5, 3), (6, 3), (7, 3), (8, 3))],
      [((3, 2), 3, True), ((4, 2), 3, True), ((5, 3), 140, True), ((6, 3), 420, True), ((7, 3), 840, True), ((8, 3), 840, True)])
check('but for 4 states in 3 flip-flops the quotient 1680 / 48 = 35 is not the number of groups, which is 38; for 2 states in 2 flip-flops 12 / 8 is not even an integer (2 groups)',
      (res[(4, 3)][0], res[(4, 3)][2], res[(4, 3)][1], res[(2, 2)][1]), (1680, 35.0, 38, 2))


def max_fixed_codes(k):
    """the largest number of codes that a renaming of the code bits and/or complementing of some of them (not the identity) leaves in place"""
    best = 0
    for perm in itertools.permutations(range(k)):
        for flip in range(1 << k):
            if list(perm) == list(range(k)) and flip == 0:
                continue
            fixed = 0
            for c in range(1 << k):
                r = 0
                for newpos, oldpos in enumerate(perm):
                    r |= ((c >> oldpos) & 1) << newpos
                fixed += int((r ^ flip) == c)
            best = max(best, fixed)
    return best


check('why: a swap of two code bits leaves 2 of the 4 codes of two flip-flops and 4 of the 8 codes of three flip-flops in place, so an assignment is fixed by a symmetry only if N <= 2 (k = 2) or N <= 4 (k = 3)',
      (max_fixed_codes(2), max_fixed_codes(3)), (2, 4))

# ---- section 11: minimal Mealy <= minimal Moore, for the 252 detectors
cases, bad = 0, 0
for n_ in range(1, 7):
    for pb in itertools.product('01', repeat=n_):
        p_ = ''.join(pb)
        for ov in (True, False):
            mo_ = detector_moore(p_, ov)
            conv = moore_to_mealy(mo_)
            mn_ = minimise_machine(conv)[1]
            cases += 1
            if not (len(mo_.states) == n_ + 1 and len(minimise_machine(mo_)[1].states) == n_ + 1 and conv.n_reachable() == n_ + 1
                    and len(mn_.states) == n_ and equivalent(mn_, detector_mealy(p_, ov))):
                bad += 1
check('for all 252 detectors: the Moore detector is minimal with n + 1 states, the destination-rule Mealy machine made from it has n + 1 (all reachable) before and n after minimisation, and then equals the Mealy detector',
      (cases, bad), (252, 0))
# the parity checker: 2 states as a Moore machine and 2 as a Mealy machine (question 3)
par_mealy = Machine('mealy', [0, 1], 2, {(s_, x): s_ ^ x for s_ in (0, 1) for x in (0, 1)}, {(s_, x): s_ ^ x for s_ in (0, 1) for x in (0, 1)}, 0, 'parity (Mealy)')
check('parity checker: 2 states as a Moore machine and 2 as a Mealy machine whose output includes the present input, outputs one cycle apart on all inputs of 12 bits',
      (len(minimise_machine(par)[1].states), len(minimise_machine(par_mealy)[1].states), compare_shifted(par_mealy, par, 12)), (2, 2, 0))

# ---- section 12: the width of a Mealy pulse
bad, n_comb, ex_min = [], 0, None
for T_ in (20, 25, 40, 50):
    for xd_ in (2, 4, 6, 12):
        for tq_ in (1, 2, 3, 5):
            for gd_ in (1, 2, 3):
                wv_, _ = detector_circuits([0, 1, 0, 1, 1, 0, 1], tcq_m=(tq_, tq_), tcq_o=(tq_, tq_), gd=gd_, T=T_, xd=xd_)
                p1_, p2_ = pulses(wv_['Zm'])[:2]
                n_comb += 1
                # first match (the next input is 1): starts when both Q1 and X are 1, ends when Q1 falls
                w1 = (10 + 2 * T_ + max(xd_, tq_) + gd_, 10 + 3 * T_ + tq_ + gd_)
                # second match (the next input is 0): ends when the earlier of Q1 and X falls
                w2 = (10 + 5 * T_ + max(xd_, tq_) + gd_, 10 + 6 * T_ + min(xd_, tq_) + gd_)
                if (p1_, p2_) != (w1, w2):
                    bad.append((T_, xd_, tq_, gd_, p1_, w1, p2_, w2))
                if xd_ >= tq_ and (p1_[1] - p1_[0]) != T_ - xd_ + tq_:
                    bad.append(('formula', T_, xd_, tq_, gd_))
                if xd_ >= tq_ and (p2_[1] - p2_[0]) != T_ - xd_ + tq_:
                    bad.append(('formula 2', T_, xd_, tq_, gd_))
check(f'width of a Mealy pulse = T - x_d + t_cq when x_d >= t_cq (the input arrives after the state has changed), the gate delay cancelling: {n_comb} combinations of T, x_d, t_cq and gate delay; the start and end times follow the general rule (max / min of the two signals)',
      bad, [])
check('and when x_d < t_cq the pulse starts when Q1 rises instead: for T = 20, x_d = 2, t_cq = 5 the first pulse is a full period wide (20 ns)',
      (lambda p_: p_[1] - p_[0])(pulses(detector_circuits([0, 1, 0, 1, 1, 0, 1], tcq_m=(5, 5), tcq_o=(5, 5), gd=1, T=20, xd=2)[0]['Zm'])[0]), 20)
print('\nall note numbers of part 14 hold')

# ====================================================================================== 15. the 20 conceptual questions
print('\n== 15. The 20 conceptual questions: every answer computed here, without looking at the text')
from de07_lib import sr_next


def options_of(opts, want):
    """the letters of the options whose value equals `want`"""
    return ''.join(sorted(l_ for l_, v_ in opts.items() if v_ == want))


# ---- Q1: 45 states, one-hot against binary
k1 = next(k_ for k_ in range(1, 20) if 2 ** k_ >= 45)
check('Q1: 45 states need 6 binary flip-flops (2^5 = 32 < 45 <= 64 = 2^6) and 45 one-hot flip-flops: 39 more; with 5 binary flip-flops it would be 40',
      (k1, 2 ** (k1 - 1), min_bits(45), 45 - k1, 45 - (k1 - 1)), (6, 32, 6, 39, 40))
computed[1] = 45 - k1

# ---- Q2: a Moore machine over six cycles
t2 = {'A': ('B', 'C', 0), 'B': ('C', 'D', 0), 'C': ('D', 'A', 1), 'D': ('A', 'C', 1)}
m2 = Machine('moore', list('ABCD'), 2, {(s_, x_): t2[s_][x_] for s_ in 'ABCD' for x_ in (0, 1)}, {s_: t2[s_][2] for s_ in 'ABCD'}, 'A', 'Q2')
z2, st2 = m2.run(b2l('101101'))
opts2 = {'A': '111001', 'B': '001110', 'C': '011100', 'D': '001001'}
check('Q2: the states in cycles 0 .. 5 are A C D C A B, so Z = 0 1 1 1 0 0: option C', (''.join(st2[:6]), s2b(z2), options_of(opts2, s2b(z2))), ('ACDCAB', '011100', 'C'))
check('Q2: the wrong options are the outputs of cycles 1 .. 6 (A: read a cycle early), the right ones delayed by a cycle (B) and the answer for the complemented input (D)',
      (s2b(m2.outputs_with_final(b2l('101101'))[0][1:]), '0' + s2b(z2)[:5], s2b(m2.run(b2l('010010'))[0])), (opts2['A'], opts2['B'], opts2['D']))
computed[2] = options_of(opts2, s2b(z2))

# ---- Q3: Moore against Mealy
wv3, _ = detector_circuits([0, 1, 0, 1, 1, 0, 1])
moore_set = [mo101, exB, par, edge_moore, detector_moore('0110', True), detector_moore('1101', False)]
tA = all(m_.z(s_, 0) == m_.z(s_, 1) for m_ in moore_set for s_ in m_.states)
tB = any((t_ - 10) % 20 != 0 for t_, _t in pulses(wv3['Zm']))
tC = len(minimise_machine(par_mealy)[1].states) < len(minimise_machine(par)[1].states)
tD = any((t_ - 10) % 20 != 3 for p_ in pulses(wv3['Zo']) for t_ in p_)
check('Q3: (A) a Moore output ignores the present input in all 6 machines tried; (B) the Mealy output of the gate circuit rises at 55 ns, between the clock edges (10 + 20 k); '
      '(C) the parity checker needs 2 states as a Moore machine and 2 as a Mealy machine, not fewer; '
      '(D) the Moore output of the gate circuit changes only 3 ns after a clock edge (73, 93, 133, 153 ns)',
      (tA, tB, tC, tD, pulses(wv3['Zm'])[0][0], [t_ for p_ in pulses(wv3['Zo']) for t_ in p_]), (True, True, False, False, 55, [73, 93, 133, 153]))
computed[3] = ''.join(l_ for l_, t_ in zip('ABCD', (tA, tB, tC, tD)) if t_)

# ---- Q4: the state diagram of an SR flip-flop, from the characteristic equation of D7
arcs4 = {}
for q_ in (0, 1):
    for S_ in (0, 1):
        for R_ in (0, 1):
            if S_ and R_:
                continue
            arcs4.setdefault((q_, sr_next(S_, R_, q_)), []).append(f'{S_}{R_}')
opts4 = {'A': ['00', '01'], 'B': ['00', '10'], 'C': ['01', '10'], 'D': ['00']}
check('Q4: SR diagram: loop at Q = 1 carries 00 and 10, the arrow 1 -> 0 carries 01, the loop at Q = 0 carries 00 and 01, the arrow 0 -> 1 carries 10',
      (sorted(arcs4[(1, 1)]), sorted(arcs4[(1, 0)]), sorted(arcs4[(0, 0)]), sorted(arcs4[(0, 1)])), (['00', '10'], ['01'], ['00', '01'], ['10']))
check('Q4: option C is the pair of the two arrows and option A the loop at Q = 0', (sorted(arcs4[(1, 0)] + arcs4[(0, 1)]), sorted(arcs4[(0, 0)])), (opts4['C'], opts4['A']))
computed[4] = options_of(opts4, sorted(arcs4[(1, 1)]))


# ---- Q5: two D flip-flops after eight inputs
def q5_next(s_, x_):
    q1_, q0_ = (s_ >> 1) & 1, s_ & 1
    return ((q1_ ^ q0_) << 1) | (x_ ^ q1_)


def gf2_rem(bl, poly=0b111):
    """remainder of the bit string (first bit = highest power) modulo x^2 + x + 1 over GF(2)"""
    r_ = 0
    for b_ in bl:
        r_ = (r_ << 1) | b_
        if r_ & 0b100:
            r_ ^= poly
    return r_


s5, seq5 = 0, ['00']
for x_ in b2l('10101101'):
    s5 = q5_next(s5, x_)
    seq5.append(bits(s5, 2))
bad5 = 0
for v_ in range(256):
    bl_ = [(v_ >> (7 - i_)) & 1 for i_ in range(8)]
    st_ = 0
    for x_ in bl_:
        st_ = q5_next(st_, x_)
    bad5 += int(st_ != gf2_rem(bl_))
st5b = 0
for x_ in b2l('10110011'):
    st5b = q5_next(st5b, x_)
check('Q5: the states 00 01 10 10 11 00 01 10 10 and the final state 10 = 2 (read as Q0 Q1 it would be 1)', (seq5, s5, int(seq5[-1][::-1], 2)),
      (['00', '01', '10', '10', '11', '00', '01', '10', '10'], 2, 1))
check('Q5: the final state is the remainder modulo x^2 + x + 1 on all 256 inputs of 8 bits (0 mismatches), and the input 1 0 1 1 0 0 1 1 has remainder 0 and leaves 00',
      (bad5, gf2_rem(b2l('10110011')), st5b), (0, 0, 0))
computed[5] = s5

# ---- Q6: which input a Mealy table detects
t6 = {'S0': (('S0', 0), ('S1', 0)), 'S1': (('S0', 0), ('S2', 0)), 'S2': (('S3', 0), ('S2', 0)), 'S3': (('S0', 1), ('S1', 0))}
m6 = Machine('mealy', list(t6), 2, {(s_, x_): t6[s_][x_][0] for s_ in t6 for x_ in (0, 1)}, {(s_, x_): t6[s_][x_][1] for s_ in t6 for x_ in (0, 1)}, 'S0', 'Q6')
opts6 = {'A': '0011', 'B': '1010', 'C': '0110', 'D': '1100'}
ends1 = {l_: m6.run(b2l(o_))[0][-1] for l_, o_ in opts6.items()}
only6 = [s2b(xs_) for xs_ in all_strings(2, 4) if m6.run(xs_)[0][-1] == 1]
check('Q6: of the 16 inputs of 4 bits only 1 1 0 0 ends with the output 1; the table is the overlapping detector of 1100 (product-machine search)',
      (only6, ends1, equivalent(m6, detector_mealy('1100', True))), (['1100'], {'A': 0, 'B': 0, 'C': 0, 'D': 1}, True))
computed[6] = options_of(opts6, '1100') if only6 == ['1100'] else None

# ---- Q7: the arrow after a match
d7 = detector_mealy('0010', True)
opts7 = {'A': (1, 1), 'B': (0, 1), 'C': (2, 0), 'D': (1, 0)}
check('Q7: in the overlapping detector of 0010 the arrow S3 -0-> goes to S1 with the output 1 (the border of 0010 is 1)', ((d7.delta[(3, 0)], d7.out[(3, 0)]), border('0010')), ((1, 1), 1))
computed[7] = options_of(opts7, (d7.delta[(3, 0)], d7.out[(3, 0)]))

# ---- Q8: overlapping against non-overlapping
x8 = b2l('1001001001001001')
zo8, zn8 = detector_mealy('1001', True).run(x8)[0], detector_mealy('1001', False).run(x8)[0]
check('Q8: the overlapping detector gives 1s in cycles 3 6 9 12 15, the non-overlapping one in 3 9 15, and they differ in cycles 6 and 12',
      ([t_ for t_ in range(16) if zo8[t_]], [t_ for t_ in range(16) if zn8[t_]], [t_ for t_ in range(16) if zo8[t_] != zn8[t_]]), ([3, 6, 9, 12, 15], [3, 9, 15], [6, 12]))
check('Q8: both detectors agree with the direct definition of a match', (zo8 == detector_reference('1001', x8, True), zn8 == detector_reference('1001', x8, False)), (True, True))
computed[8] = sum(1 for t_ in range(16) if zo8[t_] != zn8[t_])

# ---- Q9: the fall-back state of a seven-bit detector
d9 = detector_mealy('1011011', True)
check('Q9: the detector of 1011011 has 7 states; S6 goes to S2 on 0 (the suffix 10 of 1011010) and to S4 with the output 1 on 1 (the border of the pattern is 1011)',
      (len(d9.states), d9.delta[(6, 0)], d9.delta[(6, 1)], d9.out[(6, 1)], border('1011011')), (7, 2, 4, 1, 4))
check('Q9: the suffixes of 1 0 1 1 0 1 0 of lengths 4, 3 and 2 against the prefixes of the pattern', [('1011011'[:k_], ('1011010')[-k_:]) for k_ in (4, 3, 2)],
      [('1011', '1010'), ('101', '010'), ('10', '10')])
computed[9] = d9.delta[(6, 0)]

# ---- Q10: the sizes of sequence detectors
okA10, okB10 = True, True
for n_ in range(1, 7):
    for pb_ in itertools.product('01', repeat=n_):
        p_ = ''.join(pb_)
        sz = {ov_: (len(minimise_machine(detector_mealy(p_, ov_))[1].states), len(minimise_machine(detector_moore(p_, ov_))[1].states)) for ov_ in (True, False)}
        okA10 = okA10 and sz[True] == (n_, n_ + 1) and sz[False] == (n_, n_ + 1)
        okB10 = okB10 and sz[True][0] > sz[False][0]
pat9 = '110100110'
win9 = window_detector(pat9)
tC10 = len(win9.states) == 256 and win9.n_reachable() == 256 and len(minimise_machine(win9)[1].states) == 9 and equivalent(win9, detector_mealy(pat9, True))
mo9 = detector_moore(pat9, True)
tD10 = len(mo9.states) == 10 and min_bits(len(mo9.states)) == 4
check('Q10: (A) the minimal Mealy detector has n states and the minimal Moore detector n + 1 for all 126 patterns of 1 to 6 bits, overlapping or not; (B) overlapping never needs more states than non-overlapping, so it is false; '
      '(C) for a 9-bit pattern the 8-bit shift-register machine has 256 reachable states and reduces to the 9 states of the detector; (D) the Moore detector has 10 states and needs 4 flip-flops',
      (okA10, okB10, tC10, tD10), (True, False, True, True))
computed[10] = ''.join(l_ for l_, t_ in zip('ABCD', (okA10, okB10, tC10, tD10)) if t_)

# ---- Q11: the equivalent pair in a five-state table
t11 = {'A': (('D', 1), ('D', 1)), 'B': (('A', 1), ('B', 0)), 'C': (('A', 1), ('C', 0)), 'D': (('E', 1), ('C', 1)), 'E': (('B', 1), ('B', 0))}
m11 = Machine('mealy', list('ABCDE'), 2, {(s_, x_): t11[s_][x_][0] for s_ in t11 for x_ in (0, 1)}, {(s_, x_): t11[s_][x_][1] for s_ in t11 for x_ in (0, 1)}, 'A', 'Q11')
r11, mn11 = minimise_machine(m11)
dist11 = distinguishable_pairs(m11)
cl11 = classes_from_pairs(m11, dist11)
check('Q11: the equivalence classes are {A} {B, C} {D} {E} by refinement and by the implication table; the minimal machine has 4 states and is equivalent',
      (sorted(sorted(b_) for b_ in r11[-1]), cl11, len(mn11.states), equivalent(m11, mn11)), ([['A'], ['B', 'C'], ['D'], ['E']],) * 2 + (4, True))
check('Q11: A, D have equal outputs on both inputs (1 1), as have B, C, E (1 0); the pairs (A, D), (B, E), (C, E) are separated by 2 inputs (0 1), the pair (B, C) by none',
      (r11[0], dist11[('A', 'D')], dist11[('B', 'E')], dist11[('C', 'E')], ('B', 'C') in dist11), ([['A', 'D'], ['B', 'C', 'E']], 2, 2, 2, False))
opts11 = {'A': ('A', 'D'), 'B': ('B', 'E'), 'C': ('B', 'C'), 'D': ('C', 'E')}
computed[11] = ''.join(l_ for l_, pr_ in opts11.items() if pr_ not in dist11)


# ---- Q12: a vending machine, the Moore version
def vending(price):
    states_ = list(range(0, price, 5))
    delta_, out_ = {}, {}
    for t_ in states_:
        for x_, c_ in enumerate((5, 10)):
            if t_ + c_ >= price:
                delta_[(t_, x_)], out_[(t_, x_)] = 0, 1
            else:
                delta_[(t_, x_)], out_[(t_, x_)] = t_ + c_, 0
    return Machine('mealy', states_, 2, delta_, out_, 0, f'vending machine {price}')


mv = vending(20)
mvo = mealy_to_moore(mv)
mv_min, mvo_min = minimise_machine(mv)[1], minimise_machine(mvo)[1]
check('Q12: the Mealy vending machine has 4 states (0, 5, 10, 15; 2 flip-flops), the Moore machine made from it 5 (the extra one is (0, 1): item given; 3 flip-flops), both minimal',
      (len(mv.states), len(mv_min.states), min_bits(len(mv_min.states)), len(mvo.states), len(mvo_min.states), min_bits(len(mvo_min.states)), sorted(mvo.states)),
      (4, 4, 2, 5, 5, 3, [(0, 0), (0, 1), (5, 0), (10, 0), (15, 0)]))
check('Q12: the Moore output is the Mealy output one cycle later on all 4096 inputs of 12 bits', compare_shifted(mv, mvo, 12), 0)
computed[12] = min_bits(len(mvo_min.states))

# ---- Q13: seven states, no equal rows
t13 = {'A': (('A', 0), ('B', 1)), 'B': (('C', 0), ('C', 0)), 'C': (('D', 0), ('E', 1)), 'D': (('D', 0), ('A', 1)), 'E': (('E', 0), ('F', 1)), 'F': (('G', 0), ('G', 0)), 'G': (('C', 0), ('A', 1))}
m13 = Machine('mealy', list('ABCDEFG'), 2, {(s_, x_): t13[s_][x_][0] for s_ in t13 for x_ in (0, 1)}, {(s_, x_): t13[s_][x_][1] for s_ in t13 for x_ in (0, 1)}, 'A', 'Q13')
r13, mn13 = minimise_machine(m13)
cl13 = classes_from_pairs(m13, distinguishable_pairs(m13))
check('Q13: all 7 states reachable, 7 different rows; round 0 gives {B, F} and {A, C, D, E, G}; round 1 gives {A, E} {B, F} {C, D, G} and nothing changes after that',
      (m13.n_reachable(), len({tuple(v_) for v_ in t13.values()}), r13), (7, 7, [[['A', 'C', 'D', 'E', 'G'], ['B', 'F']], [['A', 'E'], ['B', 'F'], ['C', 'D', 'G']]]))
check('Q13: the implication table gives the same 3 classes, the minimal machine has 3 states and is equivalent; 7 states need 3 flip-flops, 3 states need 2',
      (cl13, len(mn13.states), equivalent(m13, mn13), min_bits(7), min_bits(3)), ([['A', 'E'], ['B', 'F'], ['C', 'D', 'G']], 3, True, 3, 2))
computed[13] = len(mn13.states)

# ---- Q14: really different assignments of six states to three flip-flops
raw14 = encodings(6, 3)
members14 = {}
for a_ in raw14:
    members14[canonical(a_, 3)] = members14.get(canonical(a_, 3), 0) + 1
check('Q14: 8 * 7 * 6 * 5 * 4 * 3 = 20160 assignments fall into 420 groups, every group has 3! * 2^3 = 48 members (no assignment is left unchanged by a renaming or complementing), and 20160 / 6 = 3360',
      (len(raw14), len(members14), sorted(set(members14.values())), 20160 // 48, 20160 // 6), (20160, 420, [48], 420, 3360))
computed[14] = len(members14)

# ---- Q15: the 0110 detector: cost of the 24 assignments and the one-hot version
m15 = detector_mealy('0110', True)


def bf_cubes(n_vars):
    return list(itertools.product((0, 1, None), repeat=n_vars))


def bf_cover_set(cube, n_vars):
    return frozenset(m_ for m_ in range(1 << n_vars) if all(c_ is None or ((m_ >> (n_vars - 1 - j_)) & 1) == c_ for j_, c_ in enumerate(cube)))


def bf_cost(on, dc, n_vars):
    """cheapest sum of products (fewest terms, then fewest literals) by brute force: every cube inside on + dc is an implicant, the maximal ones are the primes,
    and every subset of primes of increasing size is tried (independent of the Quine-McCluskey routine of digital_lib)"""
    on, dc = set(on), set(dc)
    if not on:
        return (0, 0)
    cubes = [(c_, bf_cover_set(c_, n_vars)) for c_ in bf_cubes(n_vars)]
    imps = [(c_, ms_) for c_, ms_ in cubes if ms_ <= on | dc and ms_ & on]
    primes = [(c_, ms_) for c_, ms_ in imps if not any(ms_ < ms2 for _c, ms2 in imps)]
    for k_ in range(1, len(primes) + 1):
        best = None
        for sub in itertools.combinations(primes, k_):
            if on <= set().union(*(ms_ for _c, ms_ in sub)):
                lit = sum(sum(1 for v_ in c_ if v_ is not None) for c_, _ms in sub)
                best = lit if best is None else min(best, lit)
        if best is not None:
            return (k_, best)
    raise AssertionError('no cover')


def bf_design_cost(m_, assign, k_):
    """(terms, literals) of D_{k-1} .. D_0 and Z for a Mealy machine, by brute force, with the unused codes as don't cares; variables Q_{k-1} .. Q_0, X"""
    n_vars = k_ + 1
    used = set(assign)
    dc_ = [(c_ << 1) | x_ for c_ in range(1 << k_) if c_ not in used for x_ in (0, 1)]
    funcs = []
    for i_ in range(k_):
        funcs.append([(assign[s_] << 1) | x_ for s_ in m_.states for x_ in (0, 1) if (assign[m_.delta[(s_, x_)]] >> i_) & 1])
    funcs.append([(assign[s_] << 1) | x_ for s_ in m_.states for x_ in (0, 1) if m_.out[(s_, x_)]])
    tot = [bf_cost(f_, dc_, n_vars) for f_ in funcs]
    return (sum(t_[0] for t_ in tot), sum(t_[1] for t_ in tot))


costs15 = {a_: design_d(m15, a_, 2)['cost'] for a_ in encodings(4, 2)}
bf15 = {a_: bf_design_cost(m15, a_, 2) for a_ in encodings(4, 2)}
check('Q15: for all 24 assignments of the 0110 detector the cost found by the minimiser (QM) equals the cost found by the brute-force search over all implicants', costs15 == bf15, True)
cheapest15 = sorted(a_ for a_, c_ in costs15.items() if c_ == (4, 8))
gray_group = sorted(a_ for a_ in costs15 if canonical(a_, 2) == canonical((0, 1, 3, 2), 2))
check('Q15: the cheapest cost is 4 terms and 8 literals (it has both the fewest terms and the fewest literals) and it is reached by exactly two assignments, 00 01 11 10 and 00 10 11 01 (two of the 8 members of the Gray-cycle group: complementing a code bit changes the cost)',
      (min(costs15.values()), min(c_[0] for c_ in costs15.values()), min(c_[1] for c_ in costs15.values()), cheapest15, len(gray_group), set(cheapest15) <= set(gray_group)),
      ((4, 8), 4, 8, [(0, 1, 3, 2), (0, 2, 3, 1)], 8, True))
hist15 = sorted({c_: sum(1 for v_ in costs15.values() if v_ == c_) for c_ in set(costs15.values())}.items())
print('      cost histogram (terms, literals): count =', hist15)
check('Q15: the costs run from (4, 8) to (6, 12); the largest literal count is 13, with 5 terms; the natural binary order costs 5 terms and 12 literals',
      (min(costs15.values()), max(costs15.values()), max(c_[1] for c_ in costs15.values()), sorted({c_[0] for c_ in costs15.values() if c_[1] == 13}), costs15[(0, 1, 2, 3)]),
      ((4, 8), (6, 12), 13, [5], (5, 12)))
oh15, koh15 = one_hot(m15)
des_oh = design_d(m15, oh15, koh15)
dcs15 = [(c_ << 1) | x_ for c_ in range(1 << koh15) if c_ not in set(oh15) for x_ in (0, 1)]
bf_oh = bf_design_cost(m15, oh15, koh15)
flips15 = sorted(bin(oh15[s_] ^ oh15[m15.delta[(s_, x_)]]).count('1') for s_ in m15.states for x_ in (0, 1) if m15.delta[(s_, x_)] != s_)
check('Q15: the one-hot version (4 flip-flops, 12 unused codes as don\'t cares) costs 5 terms and 10 literals by the minimiser and by brute force; each of the 6 arrows between different states flips exactly 2 bits',
      (des_oh['cost'], bf_oh, flips15), ((5, 10), (5, 10), [2] * 6))
tA15 = min(costs15.values()) == (4, 8)
tB15 = costs15[(0, 1, 2, 3)] == min(costs15.values())
tC15 = des_oh['cost'][0] < min(c_[0] for c_ in costs15.values())
tD15 = all(f_ == 2 for f_ in flips15)
computed[15] = ''.join(l_ for l_, t_ in zip('ABCD', (tA15, tB15, tC15, tD15)) if t_)

# ---- Q16: the pair construction
t16 = {'A': (('A', 0), ('B', 0)), 'B': (('A', 1), ('C', 0)), 'C': (('B', 1), ('C', 1))}
m16 = Machine('mealy', list('ABC'), 2, {(s_, x_): t16[s_][x_][0] for s_ in t16 for x_ in (0, 1)}, {(s_, x_): t16[s_][x_][1] for s_ in t16 for x_ in (0, 1)}, 'A', 'Q16')
mo16 = mealy_to_moore(m16)
check('Q16: the pairs (A,0) (B,0) (A,1) (C,0) (B,1) (C,1) are reachable: 6 states, the largest possible 3 x 2; the Moore machine is minimal and its outputs are the Mealy outputs one cycle later (12-bit inputs)',
      (mo16.states, len(minimise_machine(mo16)[1].states), len(minimise_machine(m16)[1].states), compare_shifted(m16, mo16, 12)),
      ([('A', 0), ('B', 0), ('A', 1), ('C', 0), ('B', 1), ('C', 1)], 6, 3, 0))
computed[16] = len(mo16.states)


# ---- Q17: the unused state of a counter with enable
def q17_next(s_, x_):
    q1_, q0_ = (s_ >> 1) & 1, s_ & 1
    d1_ = (q0_ & x_) | (q1_ & (1 - x_))
    d0_ = ((1 - q1_) & (1 - q0_) & x_) | (q0_ & (1 - x_)) | (q1_ & q0_)
    return (d1_ << 1) | d0_


mod3_en = Machine('moore', [0, 1, 2], 2, {(0, 0): 0, (0, 1): 1, (1, 0): 1, (1, 1): 2, (2, 0): 2, (2, 1): 0}, {0: 0, 1: 0, 2: 1}, 0, 'enable mod 3')
check('Q17: the given equations reproduce the 6 rows of the used states (00, 01, 10 with X = 0 and 1)', all(q17_next(s_, x_) == mod3_en.delta[(s_, x_)] for s_ in (0, 1, 2) for x_ in (0, 1)), True)
nx17 = (q17_next(3, 0), q17_next(3, 1))
opts17 = {'A': (0, 0), 'B': (3, 3), 'C': (3, 2), 'D': (2, 0)}
des17 = design_d(mod3_en, (0, 1, 2), 2)
check('Q17: from 11 the given equations go to 11 for X = 0 and for X = 1 (a lock-up); the minimiser\'s equations (5 terms, 10 literals) go to 11 for X = 0 and to 10 for X = 1',
      (nx17, des17['cost'], (eval_design(des17, 3, 0)[0], eval_design(des17, 3, 1)[0])), ((3, 3), (5, 10), (3, 2)))
computed[17] = options_of(opts17, nx17)

# ---- Q18: the width of a Mealy output pulse
wv18, _ = detector_circuits([0, 1, 0, 1, 1, 0, 1], tcq_m=(3, 3), tcq_o=(3, 3), gd=2, T=25, xd=6)
pm18, po18 = pulses(wv18['Zm']), pulses(wv18['Zo'])
check('Q18: T = 25, x_d = 6, gate 2, t_cq = 3: the first Mealy pulse runs from 68 to 90 ns (width 22 = T - x_d + t_cq), the first Moore pulse from 90 to 115 ns (a full 25)',
      (pm18[0], pm18[0][1] - pm18[0][0], po18[0], po18[0][1] - po18[0][0], 25 - 6, 25 - 6 + 3), ((68, 90), 22, (90, 115), 25, 19, 22))
computed[18] = float(pm18[0][1] - pm18[0][0])

# ---- Q19: glitches
wg19, _ = detector_circuits([0, 1, 0, 0, 0, 0, 0], glitch=(60, 62))
wd19, _ = detector_circuits([0, 1, 0, 0, 0, 0, 0], tcq_o=(2, 3))
tA19 = len(pulses(wg19['Zm'])) == 1 and [word(wg19, ['M0', 'M1'], 10 + 20 * k_ + 10) for k_ in range(5)] == [0, 1, 2, 0, 0]
tB19 = len(pulses(wd19['Zo'])) == 0
tC19 = len(pulses(wg19['Zreg'])) == 0 and pulses(wv3['Zreg']) == [(72, 92), (132, 152)] and pulses(wv3['Zm']) == [(55, 73), (115, 133)]
tD19 = all(b_ - a_ == 20 for a_, b_ in pulses(wv3['Zm']))
check('Q19: (A) a 2 ns glitch on X gives a 2 ns pulse (61 .. 63 ns) on the Mealy output and the states stay A B C A A; (B) a Moore output decoded from two bits glitches for 1 ns (53 .. 54 ns) when the bits change 1 ns apart; '
      '(C) the registered Mealy output ignores the glitch and is the Mealy pulse one cycle later (72 .. 92, 132 .. 152 ns); (D) the Mealy pulses are 18 ns wide, not 20',
      (pulses(wg19['Zm']), pulses(wd19['Zo']), pulses(wg19['Zreg']), [b_ - a_ for a_, b_ in pulses(wv3['Zm'])], (tA19, tB19, tC19, tD19)),
      ([(61, 63)], [(53, 54)], [], [18, 18], (True, False, True, False)))
computed[19] = ''.join(l_ for l_, t_ in zip('ABCD', (tA19, tB19, tC19, tD19)) if t_)

# ---- Q20: a serial 2's complementer on a byte
x20 = b2l('00110100')
z20 = tc.run(x20)[0]
val20 = sum(z_ << i_ for i_, z_ in enumerate(z20))
bad20 = 0
for v_ in range(256):
    zz = tc.run([(v_ >> i_) & 1 for i_ in range(8)])[0]
    bad20 += int(sum(z_ << i_ for i_, z_ in enumerate(zz)) != (-v_) % 256)
check('Q20: the input (LSB first) 0 0 1 1 0 1 0 0 is 44; the output 0 0 1 0 1 0 1 1 is 212 = 256 - 44; the machine gives 256 - v for all 256 bytes; the wrong answers are 44, 211 (255 - 44) and 43 (output read MSB first)',
      (sum(b_ << i_ for i_, b_ in enumerate(x20)), s2b(z20), val20, bad20, 255 - 44, int(s2b(z20), 2)), (44, '00101011', 212, 0, 211, 43))
computed[20] = val20

# ====================================================================================== 16. practice problems P1 .. P6
print('\n== 16. The practice problems P1 .. P6 and their answers')


def p1_next(s_, x_):
    q1_, q0_ = (s_ >> 1) & 1, s_ & 1
    return ((q1_ ^ (x_ & q0_)) << 1) | (q0_ ^ x_)


p1 = Machine('mealy', range(4), 2, {(s_, x_): p1_next(s_, x_) for s_ in range(4) for x_ in (0, 1)}, {(s_, x_): x_ & ((s_ >> 1) & 1) & (s_ & 1) for s_ in range(4) for x_ in (0, 1)}, 0, 'P1')
xp1 = b2l('11011111011')
zp1, sp1 = p1.run(xp1)
check('P1: T0 = X, T1 = X Q0, Z = X Q1 Q0: the states 00 01 10 10 11 00 01 10 11 11 00 01 and Z = 0 0 0 0 1 0 0 0 0 1 0 for the input 1 1 0 1 1 1 1 1 0 1 1 (nine 1s: two pulses); 4 states are needed',
      ([bits(s_, 2) for s_ in sp1], s2b(zp1), sum(xp1), len(minimise_machine(p1)[1].states)), (['00', '01', '10', '10', '11', '00', '01', '10', '11', '11', '00', '01'], '00001000010', 9, 4))
check('P1: the table of 8 rows: the state counts the 1s on X modulo 4 and Z marks the arrow 11 -1-> 00',
      [(bits(s_, 2), x_, bits(p1.delta[(s_, x_)], 2), p1.out[(s_, x_)]) for s_ in range(4) for x_ in (0, 1)],
      [('00', 0, '00', 0), ('00', 1, '01', 0), ('01', 0, '01', 0), ('01', 1, '10', 0), ('10', 0, '10', 0), ('10', 1, '11', 0), ('11', 0, '11', 0), ('11', 1, '00', 1)])

mp2 = detector_moore('0100', True)
zp2 = mp2.outputs_with_final(b2l('0100100'))[0]
check('P2: the Moore detector of 0100 has 5 states and 3 flip-flops (the Mealy detector 4 and 2); the found state S4 goes to S1 on 0 and to S2 on 1 (border 1)',
      (len(mp2.states), min_bits(len(mp2.states)), len(detector_mealy('0100').states), min_bits(4), mp2.delta[(4, 0)], mp2.delta[(4, 1)], border('0100')), (5, 3, 4, 2, 1, 2, 1))
check('P2: the Moore output over cycles 0 .. 7 is 0 0 0 0 1 0 0 1 and the Mealy output over cycles 0 .. 6 is 0 0 0 1 0 0 1', (s2b(zp2), s2b(detector_mealy('0100').run(b2l('0100100'))[0])), ('00001001', '0001001'))

tp3 = {'A': (('E', 0), ('C', 1)), 'B': (('F', 1), ('A', 0)), 'C': (('D', 1), ('D', 0)), 'D': (('A', 0), ('E', 1)), 'E': (('F', 1), ('F', 0)), 'F': (('B', 0), ('C', 1))}
mp3 = Machine('mealy', list('ABCDEF'), 2, {(s_, x_): tp3[s_][x_][0] for s_ in tp3 for x_ in (0, 1)}, {(s_, x_): tp3[s_][x_][1] for s_ in tp3 for x_ in (0, 1)}, 'A', 'P3')
rp3, mnp3 = minimise_machine(mp3)
dp3 = distinguishable_pairs(mp3)
check('P3: all 6 rows differ; the rounds are {A D F} {B C E}, then {A F} {B C E} {D}, then {A F} {B E} {C} {D}, and the next round changes nothing; 4 states, 2 flip-flops (6 states need 3)',
      (len({tuple(v_) for v_ in tp3.values()}), rp3, len(mnp3.states), min_bits(len(mnp3.states)), min_bits(6), equivalent(mp3, mnp3)),
      (6, [[['A', 'D', 'F'], ['B', 'C', 'E']], [['A', 'F'], ['B', 'C', 'E'], ['D']], [['A', 'F'], ['B', 'E'], ['C'], ['D']]], 4, 2, 3, True))
check('P3: A, F and B, E imply each other (A on 0 -> E, F on 0 -> B; B on 1 -> A, E on 1 -> F); the distances are 2 for (A, D) and (D, F), 3 for (B, C) and (C, E) and 1 for every other distinguishable pair; the classes by the implication table are the same',
      ((mp3.delta[('A', 0)], mp3.delta[('F', 0)]), (mp3.delta[('B', 1)], mp3.delta[('E', 1)]), {k_: v_ for k_, v_ in dp3.items() if v_ != 1}, sorted(set(dp3.values())), classes_from_pairs(mp3, dp3)),
      (('E', 'B'), ('A', 'F'), {('A', 'D'): 2, ('D', 'F'): 2, ('B', 'C'): 3, ('C', 'E'): 3}, [1, 2, 3], [['A', 'F'], ['B', 'E'], ['C'], ['D']]))

gray = (0, 1, 3, 2)
cand4 = {'i': '10 11 01 00', 'ii': '00 10 11 01', 'iii': '00 01 10 11', 'iv': '00 11 01 10'}
same4 = {k_: canonical(tuple(int(c_, 2) for c_ in v_.split()), 2) == canonical(gray, 2) for k_, v_ in cand4.items()}
check('P4: 8 * 7 * 6 * 5 * 4 * 3 * 2 = 40320 assignments of 7 states in 3 flip-flops, 840 groups (by enumeration, equal to 40320 / 48); one-hot: 7 flip-flops and 128 - 7 = 121 unused codes',
      (len(encodings(7, 3)), len(distinct_encodings(7, 3)), 40320 // 48, 7, 2 ** 7 - 7), (40320, 840, 840, 7, 121))
check('P4: of the assignments (i) 10 11 01 00, (ii) 00 10 11 01, (iii) 00 01 10 11, (iv) 00 11 01 10 only (i) and (ii) are the same as 00 01 11 10', same4, {'i': True, 'ii': True, 'iii': False, 'iv': False})


def pulse_data(**kw):
    wv_, _ = detector_circuits([0, 1, 0, 1, 1, 0, 1], tcq_m=(5, 5), tcq_o=(5, 5), gd=3, T=50, **kw)
    return pulses(wv_['Zm'])[0], pulses(wv_['Zo'])[0]


pm12, po12 = pulse_data(xd=12)
pm20, po20 = pulse_data(xd=20)
check('P5: T = 50, x_d = 12, t_cq = 5, gate 3: the first Mealy pulse is 125 .. 168 ns (43 = 50 - 12 + 5), the first Moore pulse 168 .. 218 ns (50); with x_d = 20 the Mealy pulse is 133 .. 168 ns (35)',
      (pm12, pm12[1] - pm12[0], po12, po12[1] - po12[0], pm20, pm20[1] - pm20[0]), ((125, 168), 43, (168, 218), 50, (133, 168), 35))


def serial_sub(A_, B_, n_=7):
    xs_ = [(((A_ >> i_) & 1) << 1) | (1 - ((B_ >> i_) & 1)) for i_ in range(n_)]
    zs_, ss_ = add_m.run(xs_, s0=1)
    return s2b(zs_), sum(z_ << i_ for i_, z_ in enumerate(zs_)), ss_[-1]


check('P6: 77 - 29 with the carry flip-flop set to 1: the bits (LSB first) 0 0 0 0 1 1 0 = 48 with final carry 1; 29 - 77 gives 0 0 0 0 1 0 1 = 80 = 128 - 48 with final carry 0; 50 - 50 gives 0 with carry 1',
      (serial_sub(77, 29), serial_sub(29, 77), serial_sub(50, 50)), (('0000110', 48, 1), ('0000101', 80, 0), ('0000000', 0, 1)))
bad6 = sum(1 for A_ in range(128) for B_ in range(128) if serial_sub(A_, B_)[1:] != ((A_ - B_) % 128, int(A_ >= B_)))
check('P6: for all 128 * 128 pairs of 7-bit numbers the value is (A - B) mod 128 and the final carry is 1 exactly when A >= B', bad6, 0)

# ====================================================================================== the markdown file
here = os.path.dirname(os.path.abspath(__file__))
qpath = os.path.join(here, '..', 'DE10_Conceptual_Questions.md')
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


key_norm = {q: normalise(key[q]) for q in range(1, 21)}
check('the answer key of DE10_Conceptual_Questions.md has 20 rows', sorted(key), list(range(1, 21)))
bad = [q for q in range(1, 21) if not agrees(key_norm[q], computed[q])]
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

print('\nall DE10 checks passed')
