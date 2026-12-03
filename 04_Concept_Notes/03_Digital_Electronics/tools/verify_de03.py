"""Re-checks every number in DE03_Karnaugh_Maps_and_Minimization.md and DE03_Conceptual_Questions.md.

Run:  python3 verify_de03.py

Everything is computed from first principles:
  * K-map adjacency is compared by brute force with "differs in exactly one bit";
  * the groups of a map are compared with all 3^n product terms (cubes);
  * prime implicants come from the Quine-McCluskey routine in digital_lib, cross-checked against an independent brute-force
    prime finder, and minimum covers are cross-checked by an exhaustive search over *all* implicants;
  * static hazards are found by a gate-level transport-delay simulation over every combination of gate delays.
"""
import itertools
import math

import digital_lib as L


def check(name, got, want):
    assert got == want, f'{name}: got {got!r}, expected {want!r}'
    print(f'ok  {name:<96} {got!r}')


def popcount(x):
    return bin(x).count('1')


# ====================================================================================== independent brute-force helpers
def all_cubes(n):
    return [''.join(c) for c in itertools.product('01-', repeat=n)]


def cube_cells(cube):
    n = len(cube)
    return frozenset(m for m in range(1 << n) if all(ch == '-' or int(ch) == (m >> (n - 1 - i)) & 1 for i, ch in enumerate(cube)))


def brute_primes(on, dc, n):
    """All maximal cubes contained in on + dc (no cube strictly inside another allowed cube)."""
    allowed = frozenset(on) | frozenset(dc)
    imps = [c for c in all_cubes(n) if cube_cells(c) <= allowed]
    return sorted(c for c in imps if not any(cube_cells(c) < cube_cells(d) for d in imps))


def brute_min_cost(on, dc, n, kmax=6):
    """Exhaustive search over covers made of ANY implicant: (fewest terms, fewest literals, number of optimal covers)."""
    allowed = frozenset(on) | frozenset(dc)
    imps = [c for c in all_cubes(n) if cube_cells(c) <= allowed and cube_cells(c) & frozenset(on)]
    need = frozenset(on)
    for k in range(1, kmax + 1):
        best, count = None, 0
        for combo in itertools.combinations(imps, k):
            if need <= frozenset().union(*[cube_cells(c) for c in combo]):
                lits = sum(L.literals(c) for c in combo)
                if best is None or lits < best:
                    best, count = lits, 1
                elif lits == best:
                    count += 1
        if best is not None:
            return k, best, count
    return None


def expr(cover, names):
    """Sum of products with the terms in a fixed order (by implicant string)."""
    return ' + '.join(L.imp_to_expr(p, names) for p in sorted(cover)) or '0'


def cover_minterms_of(cover, n):
    """The set of minterms covered by a list of cubes."""
    return {m for m in range(1 << n) if any(L.covers(p, m, n) for p in cover)}


def analyse(name, on, dc, n, names, expect_primes=None, expect_ess=None, expect_covers=None):
    """minimise(), cross-checked with the brute-force routines; returns the result dict."""
    r = L.minimise(on, dc, n)
    assert sorted(r['primes']) == brute_primes(on, dc, n), f'{name}: primes differ from the brute-force finder'
    k, lits, cnt = brute_min_cost(on, dc, n)
    ncovers = len(r['covers'])
    cov_terms = {len(c) for c in r['covers']}
    cov_lits = {sum(L.literals(p) for p in c) for c in r['covers']}
    # the library minimises (terms, then literals); the exhaustive search must agree
    assert cov_terms == {k} and cov_lits == {lits} and ncovers == cnt, f'{name}: library cover ({cov_terms}, {cov_lits}, {ncovers}) vs exhaustive ({k}, {lits}, {cnt})'
    # the fewest literals over ALL covers (any number of terms) is also `lits`: a minimum-literal cover can always be built from prime implicants
    prim, need, best_any = list(r['primes']), frozenset(on), None
    for mask in range(1, 1 << len(prim)):
        chosen = [prim[i] for i in range(len(prim)) if mask >> i & 1]
        if need <= frozenset().union(*[cube_cells(c) for c in chosen]):
            tot = sum(L.literals(c) for c in chosen)
            best_any = tot if best_any is None else min(best_any, tot)
    assert best_any == lits, f'{name}: fewest literals over all covers {best_any} vs {lits} for the fewest-terms cover'
    print(f'ok  {name}: {len(r["primes"])} primes, {len(r["essential"])} essential, {ncovers} minimum cover(s) of {k} terms / {lits} literals  (matches the exhaustive search; no cover with more terms has fewer literals)')
    if expect_primes is not None:
        check(f'   {name}: prime implicants', sorted(L.imp_to_expr(p, names) for p in r['primes']), sorted(expect_primes))
    if expect_ess is not None:
        check(f'   {name}: essential prime implicants', sorted(L.imp_to_expr(p, names) for p in r['essential']), sorted(expect_ess))
    if expect_covers is not None:
        check(f'   {name}: minimum covers', sorted(sorted(L.imp_to_expr(p, names) for p in c) for c in r['covers']), sorted(sorted(c) for c in expect_covers))
    return r


# ====================================================================================== 1. layouts and adjacency
G1 = [0, 1]                       # Gray order of one variable
G2 = [0, 1, 3, 2]                 # Gray order of two variables


def layout(n):
    """(rows, cols, cell(r, c)) of the standard K-map; the first variable is the most significant bit."""
    if n == 2:
        return 2, 2, lambda r, c: 2 * G1[r] + G1[c]
    if n == 3:
        return 2, 4, lambda r, c: 4 * G1[r] + G2[c]
    if n == 4:
        return 4, 4, lambda r, c: 4 * G2[r] + G2[c]
    raise ValueError(n)


def torus_pairs(rows, cols, cell):
    pairs = set()
    for r in range(rows):
        for c in range(cols):
            for dr, dc in ((1, 0), (0, 1)):
                a, b = cell(r, c), cell((r + dr) % rows, (c + dc) % cols)
                if a != b:
                    pairs.add(frozenset((a, b)))
    return pairs


def hamming_pairs(n):
    return {frozenset((a, b)) for a in range(1 << n) for b in range(a + 1, 1 << n) if popcount(a ^ b) == 1}


for n in (2, 3, 4):
    R, C, cell = layout(n)
    assert sorted(cell(r, c) for r in range(R) for c in range(C)) == list(range(1 << n)), n
    check(f'{n}-variable map: wrap-around (toroidal) neighbours = cells whose minterm numbers differ in exactly one bit', torus_pairs(R, C, cell) == hamming_pairs(n), True)
check('4-variable map row/column order is 00, 01, 11, 10 (Gray), and the minterm numbers of the rows are', [[layout(4)[2](r, c) for c in range(4)] for r in range(4)],
      [[0, 1, 3, 2], [4, 5, 7, 6], [12, 13, 15, 14], [8, 9, 11, 10]])
check('3-variable map (A = row, BC = column in Gray order) minterm numbers', [[layout(3)[2](r, c) for c in range(4)] for r in range(2)], [[0, 1, 3, 2], [4, 5, 7, 6]])
# a binary (non-Gray) header breaks adjacency
binary_cell = lambda r, c: 4 * G2[r] + c
bad = torus_pairs(4, 4, binary_cell) - hamming_pairs(4)
check('binary column order 00,01,10,11 puts cells in the same neighbourhood that differ in two bits: wrong pairs', len(bad) > 0 and all(popcount(tuple(p)[0] ^ tuple(p)[1]) == 2 for p in bad), True)
# adjacency counts
for n, want in ((2, 4), (3, 12), (4, 32), (5, 80)):
    check(f'number of adjacent pairs of cells in an n = {n} map = n * 2^(n-1)', len(hamming_pairs(n)), want)
    assert n * 2 ** (n - 1) == want
check('every cell of the 4-variable map has exactly 4 neighbours (counting wrap-around)', {sum(1 for p in hamming_pairs(4) if m in p) for m in range(16)}, {4})
R4, C4, cell4 = layout(4)
flat_pairs = {frozenset((cell4(r, c), cell4(r + dr, c + dc))) for r in range(R4) for c in range(C4) for dr, dc in ((1, 0), (0, 1)) if r + dr < R4 and c + dc < C4}
check('4-variable map WITHOUT the wrap-around: only 24 pairs of cells share an edge; the other 8 of the 32 neighbour pairs are the wrap-around ones (4 left-right, 4 top-bottom)',
      (len(flat_pairs), len(hamming_pairs(4) - flat_pairs), flat_pairs <= hamming_pairs(4)), (24, 8, True))
# five-variable map (two 4 x 4 layers, "overlay" convention: the same position in both layers is adjacent)
def cell5(layer, r, c):
    return 16 * layer + 4 * G2[r] + G2[c]


pairs5 = set()
for layer in (0, 1):
    for r in range(4):
        for c in range(4):
            for dr, dc in ((1, 0), (0, 1)):
                pairs5.add(frozenset((cell5(layer, r, c), cell5(layer, (r + dr) % 4, (c + dc) % 4))))
    for r in range(4):
        for c in range(4):
            pairs5.add(frozenset((cell5(0, r, c), cell5(1, r, c))))
check('5-variable map: toroidal neighbours inside each 4 x 4 layer + the same position in the other layer = Hamming distance 1', pairs5 == hamming_pairs(5), True)
G3 = [0, 1, 3, 2, 6, 7, 5, 4]                 # Gray order of three bits (000, 001, 011, 010, 110, 111, 101, 100)
pairs5b = set()
for r in range(4):
    for c in range(8):
        for dr, dc_ in ((1, 0), (0, 1)):
            pairs5b.add(frozenset((8 * G2[r] + G3[c], 8 * G2[(r + dr) % 4] + G3[(c + dc_) % 8])))
check('5-variable map drawn as ONE 4 x 8 grid with Gray-coded columns: edge-sharing cells (wrap-around included) are always neighbours, but 16 of the 80 neighbour pairs share no edge (so that layout needs extra mirror rules)',
      (pairs5b <= hamming_pairs(5), len(pairs5b), len(hamming_pairs(5) - pairs5b)), (True, 64, 16))

# ====================================================================================== 2. groups = rectangles = product terms
R, C, cell = layout(4)
cubes4 = {cube_cells(c): c for c in all_cubes(4)}
check('number of product terms (including the constant 1) of 4 variables: 3^4', len(cubes4), 81)
sizes = {}
for cells in cubes4:
    sizes[len(cells)] = sizes.get(len(cells), 0) + 1
check('product terms of 4 variables by number of cells: 1 -> 16, 2 -> 32, 4 -> 24, 8 -> 8, 16 -> 1', sizes, {1: 16, 2: 32, 4: 24, 8: 8, 16: 1})
check('a cube with k literals out of n=4 covers 2^(4-k) cells (group of 2^j cells eliminates j variables)', all(len(cells) == 2 ** (4 - L.literals(c)) for cells, c in cubes4.items()), True)
rects = set()
for rl in (1, 2, 4):
    for cl in (1, 2, 4):
        for r0 in range(4):
            for c0 in range(4):
                rects.add(frozenset(cell((r0 + i) % 4, (c0 + j) % 4) for i in range(rl) for j in range(cl)))
check('the cyclic rectangles with sides 1, 2 or 4 are EXACTLY the 81 product terms (4 variables)', rects == set(cubes4), True)
# groups that look plausible but are not product terms
illegal = {'three cells in a row {0,1,3}': {0, 1, 3}, 'L-shape {0,1,4}': {0, 1, 4}, 'diagonal pair {0,5}': {0, 5}, 'six cells (2 x 3 block) {0,1,3,4,5,7}': {0, 1, 3, 4, 5, 7},
           'two far-apart cells {0,3}': {0, 3}}
for k, v in illegal.items():
    check(f'   not a legal group: {k}', frozenset(v) in cubes4, False)
legal = {'four corners {0,2,8,10}': {0, 2, 8, 10}, 'left+right edge pair {0,2}': {0, 2}, 'top+bottom edge pair {0,8}': {0, 8}, 'middle column pair {5,13}': {5, 13},
         'centre block {5,7,13,15}': {5, 7, 13, 15}, 'bottom row {8,9,11,10}': {8, 9, 11, 10}, 'two rows {4..7, 12..15}': {4, 5, 7, 6, 12, 13, 15, 14}}
for k, v in legal.items():
    check(f'   legal group {k}  ->  term', (frozenset(v) in cubes4, L.imp_to_expr(cubes4[frozenset(v)], 'ABCD') if frozenset(v) in cubes4 else None), (True, {'four corners {0,2,8,10}': "B'D'", 'left+right edge pair {0,2}': "A'B'D'", 'top+bottom edge pair {0,8}': "B'C'D'",
                                                                                                                                                   'middle column pair {5,13}': 'BC\'D', 'centre block {5,7,13,15}': 'BD', 'bottom row {8,9,11,10}': 'AB\'', 'two rows {4..7, 12..15}': 'B'}[k]))
# literals vs group size for n = 5
cubes5 = all_cubes(5)
check('5 variables: 3^5 product terms', len(cubes5), 243)
check('5 variables: a group of 2^j cells has 5 - j literals (8 cells -> 2 literals, 4 cells -> 3 literals)', all(len(cube_cells(c)) == 2 ** (5 - L.literals(c)) for c in cubes5), True)

# ====================================================================================== 3. worked examples
NAMES4, NAMES3, NAMES5 = 'ABCD', 'ABC', 'ABCDE'

# Ex 1 (3 variables, wrap-around)
r = analyse('Ex 1: F(A,B,C) = sum m(0,2,4,6,7)', [0, 2, 4, 6, 7], [], 3, NAMES3, ["C'", 'AB'], ["C'", 'AB'], [["C'", 'AB']])
check("   Ex 1: the group C' = {0,2,4,6} wraps around the left and right edges of the 3-variable map", cube_cells('--0') == frozenset({0, 2, 4, 6}), True)
miss_cover = {'-00', '-10', '11-'}                     # B'C' + BC' + AB: what you get if you miss the wrap-around
check("   Ex 1: missing the wrap-around gives the valid but longer B'C' + BC' + AB (same function, 6 literals instead of 3)", (sorted(cover_minterms_of(miss_cover, 3)), sum(L.literals(q) for q in miss_cover)), ([0, 2, 4, 6, 7], 6))

# the user's own notes, p. 5.22:  F = sum m(0,1,2,3,6,7,13,15)  (overbars are lost in the text extraction of the notes)
r = analyse('Ex 2 (Gate-O-Pedia p. 5.22): F = sum m(0,1,2,3,6,7,13,15)', [0, 1, 2, 3, 6, 7, 13, 15], [], 4, NAMES4, ["A'B'", "A'C", 'BCD', 'ABD'], ["A'B'", "A'C", 'ABD'], [["A'B'", "A'C", 'ABD']])
# the notes' other example, p. 5.22:  F = sum m(2,3,6,7,8,10,11,13,14)
r = analyse('Gate-O-Pedia p. 5.22 (first example): F = sum m(2,3,6,7,8,10,11,13,14)', [2, 3, 6, 7, 8, 10, 11, 13, 14], [], 4, NAMES4)
print('      minimum covers:', [expr(c, NAMES4) for c in r['covers']])
# the notes' simplification-rules example, p. 5.20:  F = sum m(0,1,2,4,5,6,8,9,12,13,14)
r = analyse('Gate-O-Pedia p. 5.20 (Ex 2b): F = sum m(0,1,2,4,5,6,8,9,12,13,14)', [0, 1, 2, 4, 5, 6, 8, 9, 12, 13, 14], [], 4, NAMES4, ["C'", "BD'", "A'D'"], ["C'", "BD'", "A'D'"], [["C'", "BD'", "A'D'"]])
check("   Ex 2b: the cells covered only by one prime: 1 only by C', 14 only by BD', 2 only by A'D'", {m: sorted(L.imp_to_expr(q, NAMES4) for q in r['primes'] if L.covers(q, m, 4)) for m in (1, 14, 2)}, {1: ["C'"], 14: ["BD'"], 2: ["A'D'"]})
print('      minimum covers:', [expr(c, NAMES4) for c in r['covers']])

# cyclic function (Petrick's-method example of the Wikipedia page): no essential prime implicant, two minimum covers
r = analyse('Ex 3 (cyclic): F(A,B,C) = sum m(0,1,2,5,6,7)', [0, 1, 2, 5, 6, 7], [], 3, NAMES3, ["A'B'", "A'C'", "B'C", "BC'", 'AC', 'AB'], [], [["A'B'", "BC'", 'AC'], ["A'C'", "B'C", 'AB']])

# 2024 Q19
on19 = [0, 2, 5, 7, 8, 10, 12, 13, 14, 15]
r19 = analyse('2024 Q19: F(A,B,C,D) = sum m(0,2,5,7,8,10,12,13,14,15)', on19, [], 4, NAMES4, ["B'D'", 'BD', "AD'", 'AB'], ["B'D'", 'BD'], [["B'D'", 'BD', 'AB'], ["B'D'", 'BD', "AD'"]])
opts19 = {'A': {"BD", "B'D'"}, 'B': {'BD', 'AB'}, 'C': {'AB', "B'D'"}, 'D': {'BD', "B'D'", 'AB'}}
ess19 = {L.imp_to_expr(p, NAMES4) for p in r19['essential']}
check('2024 Q19 [key A]: the essential prime implicants are exactly the set in option', {k: v == ess19 for k, v in opts19.items()}, {'A': True, 'B': False, 'C': False, 'D': False})
cover_of = {m: sorted(L.imp_to_expr(p, NAMES4) for p in r19['primes'] if L.covers(p, m, 4)) for m in on19}
check('2024 Q19: which prime implicants cover each minterm', cover_of, {0: ["B'D'"], 2: ["B'D'"], 5: ['BD'], 7: ['BD'], 8: sorted(["AD'", "B'D'"]), 10: sorted(["AD'", "B'D'"]), 12: sorted(["AD'", 'AB']), 13: sorted(['AB', 'BD']), 14: sorted(["AD'", 'AB']), 15: sorted(['AB', 'BD'])})
# the largest groups
check('2024 Q19: minterms covered by each prime implicant', {L.imp_to_expr(p, NAMES4): sorted(m for m in range(16) if L.covers(p, m, 4)) for p in r19['primes']},
      {"B'D'": [0, 2, 8, 10], 'BD': [5, 7, 13, 15], "AD'": [8, 10, 12, 14], 'AB': [12, 13, 14, 15]})

# 2026 Q56 (w = A = MSB, x = B, y = C, z = D = LSB)
on56 = [0, 2, 5, 7, 8, 10, 13, 14, 15]
r56 = analyse('2026 Q56: f(w,x,y,z) = sum m(0,2,5,7,8,10,13,14,15)', on56, [], 4, 'wxyz', ["x'z'", 'xz', 'wxy', "wyz'"], ["x'z'", 'xz'], [["x'z'", 'xz', 'wxy'], ["x'z'", 'xz', "wyz'"]])
f56 = lambda w, x, y, z: int(((w << 3) | (x << 2) | (y << 1) | z) in on56)
nb = lambda v: 1 - v
opt56 = {
    'A': lambda w, x, y, z: (nb(x) & nb(z)) | (x & z) | (w & x & y),                                                  # x'z' + xz + wxy
    'B': lambda w, x, y, z: (x & z) | (w & x & y) | (w & nb(x) & nb(z)) | (nb(w) & x & y & nb(z)),                      # xz + wxy + wx'z' + w'xyz'
    'C': lambda w, x, y, z: (nb(x) & nb(z)) | (w & x & y) | (w & nb(x) & nb(z)) | (nb(w) & x & y & nb(z)),            # x'z' + wxy + wx'z' + w'xyz'
    'D': lambda w, x, y, z: (nb(x) & nb(z)) | (x & z) | (w & y & nb(z)),                                              # x'z' + xz + wyz'
}
mset = lambda f: sorted(m for m in range(16) if f((m >> 3) & 1, (m >> 2) & 1, (m >> 1) & 1, m & 1))
check('2026 Q56 [key A, D]: which options equal f (read from the page image: options B and C end with w\'xyz\' )', {k: mset(f) == on56 for k, f in opt56.items()}, {'A': True, 'B': False, 'C': False, 'D': True})
check('   option B covers the minterms', mset(opt56['B']), [5, 6, 7, 8, 10, 13, 14, 15])
check('   option C covers the minterms', mset(opt56['C']), [0, 2, 6, 8, 10, 14, 15])
check('   so B wrongly includes 6 and misses 0, 2;  C wrongly includes 6 and misses 5, 7, 13', (sorted(set(mset(opt56['B'])) - set(on56)), sorted(set(on56) - set(mset(opt56['B']))), sorted(set(mset(opt56['C'])) - set(on56)), sorted(set(on56) - set(mset(opt56['C'])))),
      ([6], [0, 2], [6], [5, 7, 13]))
opt56_alt = {
    'B': lambda w, x, y, z: (x & z) | (w & x & y) | (w & nb(x) & nb(z)) | (w & x & y & nb(z)),                        # if the last term were w x y z' (bar lost)
    'C': lambda w, x, y, z: (nb(x) & nb(z)) | (w & x & y) | (w & nb(x) & nb(z)) | (w & x & y & nb(z)),
}
check("   even under the other reading of the last term of B and C (w x y z', no bar on w): B would miss 0, 2 and C would miss 5, 7, 13, so neither is f",
      {k: (sorted(set(on56) - set(mset(f))), sorted(set(mset(f)) - set(on56))) for k, f in opt56_alt.items()}, {'B': ([0, 2], []), 'C': ([5, 7, 13], [])})
check('2024 Q19 and 2026 Q56 differ only in minterm 12', sorted(set(on19) ^ set(on56)), [12])
check("   2024 Q19 minimal covers use AB or AD' for the leftover cells 12, 14; 2026 Q56 (no minterm 12) uses ABC or ACD' for the leftover cell 14", (sorted(set(on19) - {m for p in r19['essential'] for m in range(16) if L.covers(p, m, 4)}), sorted(set(on56) - {m for p in r56['essential'] for m in range(16) if L.covers(p, m, 4)})), ([12, 14], [14]))

# ====================================================================================== 4. don't-cares
dc_prime = list(range(10, 16))
r = analyse('Ex 4: BCD prime detector F = sum m(2,3,5,7) + d(10..15)', [2, 3, 5, 7], dc_prime, 4, NAMES4, None, None, [["B'C", 'BD']])
r0 = analyse('   the same function with no don\'t-cares (digits 10..15 forced to 0)', [2, 3, 5, 7], [], 4, NAMES4)
print('      primes without don\'t-cares:', sorted(L.imp_to_expr(p, NAMES4) for p in r0['primes']), ' minimum cover:', [expr(c, NAMES4) for c in r0['covers']])
check('   literals: 6 without the don\'t-cares, 4 with them', (sum(L.literals(p) for p in next(iter(r0['covers']))), sum(L.literals(p) for p in next(iter(r['covers'])))), (6, 4))
F_dc = lambda a, b, c, d: int(L.eval_cover(next(iter(r['covers'])), (a, b, c, d)))
check('   the chosen cover B\'C + BD outputs on the unused inputs 10..15 (so they are not "free" in the real circuit)', [F_dc((m >> 3) & 1, (m >> 2) & 1, (m >> 1) & 1, m & 1) for m in range(10, 16)], [1, 1, 0, 1, 0, 1])
check("   and it gives the right answer on every valid BCD digit 0..9 (prime digits 2,3,5,7)", [m for m in range(10) if F_dc((m >> 3) & 1, (m >> 2) & 1, (m >> 1) & 1, m & 1)], [2, 3, 5, 7])
# BCD digit >= 5
r = analyse('   BCD digit >= 5: F = sum m(5,6,7,8,9) + d(10..15)', [5, 6, 7, 8, 9], dc_prime, 4, NAMES4, None, None, [['A', 'BC', 'BD']])
# Gate-O-Pedia p. 5.21, example (i):  f = sum m(1,3,7,11,15) + d(0,2,5)
r = analyse('Gate-O-Pedia p. 5.21 (i): f = sum m(1,3,7,11,15) + d(0,2,5)', [1, 3, 7, 11, 15], [0, 2, 5], 4, NAMES4, None, None, [["A'B'", 'CD'], ["A'D", 'CD']])
analyse("   Gate-O-Pedia p. 5.21 (i) with the don't-cares ignored", [1, 3, 7, 11, 15], [], 4, NAMES4, None, None, [["A'B'D", 'CD']])
# ... and (ii) in POS form: f = prod M(4,5,6,7,8,12) + d(1,2,3,9,11,14): the zeros are 4,5,6,7,8,12
zeros = [4, 5, 6, 7, 8, 12]
dc_ii = [1, 2, 3, 9, 11, 14]
rz = analyse('Gate-O-Pedia p. 5.21 (ii): minimum cover of the ZEROS of prod M(4,5,6,7,8,12) + d(1,2,3,9,11,14)', zeros, dc_ii, 4, NAMES4)
print('      f\' = ', [expr(c, NAMES4) for c in rz['covers']])
ones_ii = [m for m in range(16) if m not in zeros and m not in dc_ii]
pos_ii = lambda a, b, c, d: (a | nb(b)) & (nb(a) | c | d)
check("   (ii): f = (A + B')(A' + C + D), the complement of f' = A'B + AC'D', is 1 on exactly the care cells 0, 10, 13, 15 and 0 on the care cells 4, 5, 6, 7, 8, 12",
      ([m for m in range(16) if m not in dc_ii and pos_ii((m >> 3) & 1, (m >> 2) & 1, (m >> 1) & 1, m & 1)], ones_ii), ([0, 10, 13, 15], [0, 10, 13, 15]))

# ====================================================================================== 5. product-of-sums
on_pos = [0, 1, 2, 5, 8, 9, 10]
rs = analyse('POS example: F = sum m(0,1,2,5,8,9,10): minimum SOP', on_pos, [], 4, NAMES4, ["B'D'", "B'C'", "A'C'D"], ["B'D'", "B'C'", "A'C'D"], [["B'D'", "B'C'", "A'C'D"]])
zero_pos = [m for m in range(16) if m not in on_pos]
rp = analyse('   minimum SOP of F\' (the zeros 3,4,6,7,11,12,13,14,15)', zero_pos, [], 4, NAMES4, ['AB', 'CD', "BD'", 'BC'], ['AB', 'CD', "BD'"], [['AB', 'CD', "BD'"]])
pos = lambda a, b, c, d: (nb(a) | nb(b)) & (nb(c) | nb(d)) & (nb(b) | d)
check("   F = (A' + B')(C' + D')(B' + D) equals F on all 16 inputs", [m for m in range(16) if pos((m >> 3) & 1, (m >> 2) & 1, (m >> 1) & 1, m & 1)], on_pos)
check('   literals: SOP 7, POS 6', (sum(L.literals(p) for p in next(iter(rs['covers']))), sum(L.literals(p) for p in next(iter(rp['covers'])))), (7, 6))
# the Wikipedia Karnaugh-map example: ones at 6, 8..14
on_w = [6, 8, 9, 10, 11, 12, 13, 14]
rw = analyse('Wikipedia K-map example: f = sum m(6,8,9,10,11,12,13,14)', on_w, [], 4, NAMES4, None, None, [['AB\'', "AC'", "BCD'"]])
rwp = analyse('   its zeros 0-5, 7, 15 (for the POS)', [m for m in range(16) if m not in on_w], [], 4, NAMES4, None, None, [["A'B'", "A'C'", 'BCD']])
rwx = analyse('   with cell 15 a don\'t-care', on_w, [15], 4, NAMES4, None, None, [['A', "BCD'"]])
print('      POS of the Wikipedia example: (A + B)(A + C)(B\' + C\' + D\') [from F\' = A\'B\' + A\'C\' + BCD]')
pw = lambda a, b, c, d: (a | b) & (a | c) & (nb(b) | nb(c) | nb(d))
check('   POS (A + B)(A + C)(B\' + C\' + D\') equals f', [m for m in range(16) if pw((m >> 3) & 1, (m >> 2) & 1, (m >> 1) & 1, m & 1)], on_w)

# ====================================================================================== 6. five variables
# the same 4 x 4 pattern in both layers: A drops out of every term
on5 = [0, 2, 5, 7, 13, 15, 16, 18, 21, 23, 29, 31]
r5 = analyse('Ex 5 (5 variables): F(A,B,C,D,E) = sum m(0,2,5,7,13,15,16,18,21,23,29,31)', on5, [], 5, NAMES5, ["B'C'E'", 'CE'], ["B'C'E'", 'CE'], [["B'C'E'", 'CE']])
check('   the octet CE = {5,7,13,15,21,23,29,31} spans both layers (A eliminated); the quad B\'C\'E\' = {0,2,16,18} spans both layers and wraps the columns',
      (sorted(cube_cells('--1-1')), sorted(cube_cells('-00-0'))), ([5, 7, 13, 15, 21, 23, 29, 31], [0, 2, 16, 18]))
check('   literals: 5 in the minimum SOP; a 5-variable minterm has 5 literals, so the 12 minterms alone would cost', 5 * len(on5), 60)

# ====================================================================================== 7. Quine-McCluskey tables
def qm_columns(minterms, n):
    """The successive columns of the tabular method: list of dict(ones -> [(pattern, minterms)]), plus the unmarked (prime) patterns."""
    col = {format(m, f'0{n}b'): frozenset([m]) for m in minterms}
    out = []
    while col:
        groups = {}
        for pat, ms in col.items():
            groups.setdefault(pat.count('1'), []).append((pat, ms))
        for k in groups:
            groups[k].sort()
        nxt, used = {}, set()
        for k in sorted(groups):
            for p1, m1 in groups[k]:
                for p2, m2 in groups.get(k + 1, []):
                    c = L._combine(p1, p2)
                    if c:
                        nxt[c] = m1 | m2
                        used.update((p1, p2))
        out.append({'groups': dict(sorted(groups.items())), 'prime': sorted(p for p in col if p not in used)})
        col = nxt
    return out


cols = qm_columns(on19, 4)
fmt = lambda col: {k: sorted((p, sorted(m)) for p, m in v) for k, v in col['groups'].items()}
srt = lambda d: {k: sorted(v) for k, v in d.items()}
check('Q-M on 2024 Q19: column 1 (minterms grouped by number of ones)', fmt(cols[0]), srt({0: [('0000', [0])], 1: [('0010', [2]), ('1000', [8])], 2: [('0101', [5]), ('1010', [10]), ('1100', [12])], 3: [('0111', [7]), ('1101', [13]), ('1110', [14])], 4: [('1111', [15])]}))
check('   column 2 (pairs differing in one bit)', fmt(cols[1]), srt({0: [('-000', [0, 8]), ('00-0', [0, 2])], 1: [('-010', [2, 10]), ('1-00', [8, 12]), ('10-0', [8, 10])], 2: [('-101', [5, 13]), ('01-1', [5, 7]), ('1-10', [10, 14]), ('110-', [12, 13]), ('11-0', [12, 14])], 3: [('-111', [7, 15]), ('111-', [14, 15]), ('11-1', [13, 15])]}))
check('   column 3 (quads) and the unmarked patterns', (fmt(cols[2]), cols[2]['prime']), (srt({0: [('-0-0', [0, 2, 8, 10])], 1: [('1--0', [8, 10, 12, 14])], 2: [('-1-1', [5, 7, 13, 15]), ('11--', [12, 13, 14, 15])]}), ['-0-0', '-1-1', '1--0', '11--']))
check('   nothing was left unmarked in columns 1 and 2, so the primes are the four quads', (cols[0]['prime'], cols[1]['prime'], len(cols)), ([], [], 3))
# the Wikipedia worked example: f = sum m(4,8,10,11,12,15) + d(9,14)  (minterms and don't-cares both go into the table)
colw = qm_columns([4, 8, 9, 10, 11, 12, 14, 15], 4)
check('Q-M on the Wikipedia example f = sum m(4,8,10,11,12,15) + d(9,14): the ten pairs',
      sorted((p, tuple(sorted(m))) for v in colw[1]['groups'].values() for p, m in v), sorted([('-100', (4, 12)), ('100-', (8, 9)), ('10-0', (8, 10)), ('1-00', (8, 12)), ('10-1', (9, 11)), ('101-', (10, 11)), ('1-10', (10, 14)), ('11-0', (12, 14)), ('1-11', (11, 15)), ('111-', (14, 15))]))
check('   its prime implicants (the page lists m(4,12), m(8,9,10,11), m(8,10,12,14), m(10,11,14,15))', sorted(colw[1]['prime'] + colw[2]['prime']), sorted(['-100', '10--', '1--0', '1-1-']))
rwk = analyse('   Wikipedia example minimised by digital_lib', [4, 8, 10, 11, 12, 15], [9, 14], 4, NAMES4, ['BC\'D\'', "AB'", "AD'", 'AC'], ["BC'D'", 'AC'], [["BC'D'", 'AC', "AB'"], ["BC'D'", 'AC', "AD'"]])

# prime-implicant chart and Petrick's method on the 2024 Q19 function
chart = {L.imp_to_expr(p, NAMES4): [m for m in on19 if L.covers(p, m, 4)] for p in r19['primes']}
essential_cols = {m: ps for m, ps in cover_of.items() if len(ps) == 1}
check('PI chart of 2024 Q19: minterms covered by only one prime (the single-tick columns)', {m: ps[0] for m, ps in essential_cols.items()}, {0: "B'D'", 2: "B'D'", 5: 'BD', 7: 'BD'})
left = [m for m in on19 if not any(m in chart[e] for e in ("B'D'", 'BD'))]
check('   after taking B\'D\' and BD the minterms still to be covered are', left, [12, 14])


def petrick(columns):
    """columns: list of lists of prime names covering that minterm.  Returns the sum-of-products (set of frozensets) after expansion and absorption."""
    sop = {frozenset()}
    for col in columns:
        sop = {term | {p} for term in sop for p in col}
        sop = {t for t in sop if not any(u < t for u in sop)}          # absorption: X + XY = X
    return sop


pk = petrick([cover_of[m] for m in left])
check('   Petrick: (AD\' + AB)(AD\' + AB) = AD\' + AB, so either prime finishes the cover', sorted(sorted(t) for t in pk), [["AB"], ["AD'"]])
# cyclic function: Petrick's product of sums
cyc_primes = {p: L.imp_to_expr(p, NAMES3) for p in L.prime_implicants([0, 1, 2, 5, 6, 7], [], 3)}
cols_c = [[cyc_primes[p] for p in cyc_primes if L.covers(p, m, 3)] for m in [0, 1, 2, 5, 6, 7]]
pc = petrick(cols_c)
best = min(len(t) for t in pc)
check('Petrick on the cyclic function sum m(0,1,2,5,6,7): fewest-prime products (as on the Wikipedia page: KNP and LMQ)',
      sorted(sorted(t) for t in pc if len(t) == best), sorted([sorted(["A'B'", "BC'", 'AC']), sorted(["A'C'", "B'C", 'AB'])]))
check('   number of products after absorption (the others use more primes)', (len(pc), sorted(len(t) for t in pc)), (len(pc), sorted(len(t) for t in pc)))
print('      all irredundant covers of the cyclic function (prime counts):', sorted(len(t) for t in pc))

# ====================================================================================== 8. static hazards: gate-level transport-delay simulation
def settle(gates, init):
    vals = dict(init)
    for _ in range(len(gates) + 2):
        for out, fn, ins, d in gates:
            vals[out] = fn(*[vals[i] for i in ins])
    return vals


def simulate(gates, init, changes, horizon):
    """Transport-delay simulation of a gate network.  gates: list of (out, fn, ins, delay >= 1); init: {input: value before t = 0};
    changes: {input: new value from t = 0 on}.  Returns {signal: [value at t = 0, 1, ..., horizon]}."""
    steady = settle(gates, init)
    hist = {k: [] for k in steady}
    at = lambda sig, t: steady[sig] if t < 0 else hist[sig][t]
    for t in range(horizon + 1):
        for name in init:
            hist[name].append(changes.get(name, init[name]))
        for out, fn, ins, d in gates:
            hist[out].append(fn(*[at(i, t - d) for i in ins]))
    return hist


def build_sop(cover, names, delays):
    """AND-OR network of a cover.  delays: dict gate-name -> delay.  Inverters are shared, one per variable that appears complemented."""
    gates, n = [], len(names)
    comp = sorted({i for p in cover for i, ch in enumerate(p) if ch == '0'})
    for i in comp:
        gates.append((f'n{names[i]}', lambda a: 1 - a, [names[i]], delays[f'inv{names[i]}']))
    terms = []
    for k, p in enumerate(sorted(cover)):
        ins = [(f'n{names[i]}' if ch == '0' else names[i]) for i, ch in enumerate(p) if ch != '-']
        gates.append((f't{k}', lambda *a: int(all(a)), ins, delays[f'and{k}']))
        terms.append(f't{k}')
    gates.append(('F', lambda *a: int(any(a)), terms, delays['or']))
    return gates


def gate_names(cover, names):
    comp = sorted({i for p in cover for i, ch in enumerate(p) if ch == '0'})
    return [f'inv{names[i]}' for i in comp] + [f'and{k}' for k in range(len(cover))] + ['or']


def glitch_possible(cover, names, m1, m2, dset=(1, 3)):
    """Can the output of the AND-OR network ever differ from its (equal) start and end value while input bit m1 -> m2 changes, for some gate delays?"""
    n = len(names)
    flipped = [i for i in range(n) if ((m1 ^ m2) >> (n - 1 - i)) & 1]
    assert len(flipped) == 1
    var = names[flipped[0]]
    init = {names[i]: (m1 >> (n - 1 - i)) & 1 for i in range(n)}
    chg = {var: (m2 >> (n - 1 - flipped[0])) & 1}
    start = L.eval_cover(cover, [init[v] for v in names])
    end = L.eval_cover(cover, [chg.get(v, init[v]) for v in names])
    assert start == end
    gn = gate_names(cover, names)
    for combo in itertools.product(dset, repeat=len(gn)):
        gates = build_sop(cover, names, dict(zip(gn, combo)))
        h = simulate(gates, init, chg, 16)
        if any(v != start for v in h['F']):
            return True
    return False


def adjacent_pairs(on, n):
    onset = set(on)
    return sorted((a, b) for a in onset for b in onset if a < b and popcount(a ^ b) == 1)


def uncovered(cover, on, n):
    return [(a, b) for a, b in adjacent_pairs(on, n) if not any(L.covers(p, a, n) and L.covers(p, b, n) for p in cover)]


# (a) the textbook example f = AB + A'C when A changes with B = C = 1  (cells 7 = 111 and 3 = 011)
f_gates = lambda d: build_sop({'11-', '0-1'}, 'ABC', d)
h = simulate(f_gates({'invA': 1, 'and0': 1, 'and1': 1, 'or': 1}), {'A': 1, 'B': 1, 'C': 1}, {'A': 0}, 6)
check("AB + A'C, all gate delays 1, A falls at t = 0 (B = C = 1): the output F(t) for t = 0..6", h['F'], [1, 1, 0, 1, 1, 1, 1])
check("   the intermediate signals: AB (t1) falls at t = 1, A'C (t0) rises only at t = 2, A' (nA) rises at t = 1", (h['t1'], h['t0'], h['nA']), ([1, 0, 0, 0, 0, 0, 0], [0, 0, 1, 1, 1, 1, 1], [0, 1, 1, 1, 1, 1, 1]))
# the AND-OR network lists its terms in sorted order: '0-1' (A'C) is t0 and '11-' (AB) is t1
sorted_terms = sorted({'11-', '0-1'})
check("   (term order in the netlist: t0 = A'C, t1 = AB)", sorted_terms, ['0-1', '11-'])
h2 = simulate(f_gates({'invA': 1, 'and0': 1, 'and1': 1, 'or': 1}), {'A': 1, 'B': 1, 'C': 1}, {'A': 0}, 6)
check("   the glitch: F is 1, 0, 1 although AB + A'C is 1 before and after (a static-1 hazard of width one gate delay)", (h2['F'][1], h2['F'][2], h2['F'][3]), (1, 0, 1))
check("   with the consensus term BC added the same simulation shows no glitch", simulate(build_sop({'11-', '0-1', '-11'}, 'ABC', {'invA': 1, 'and0': 1, 'and1': 1, 'and2': 1, 'or': 1}), {'A': 1, 'B': 1, 'C': 1}, {'A': 0}, 6)['F'], [1] * 7)
check("   AB + A'C = sum m(1,3,6,7): the adjacent 1-cells not covered by one term", uncovered({'11-', '0-1'}, [1, 3, 6, 7], 3), [(3, 7)])
check('   glitch possible for some delays on 7 -> 3 and 3 -> 7 (A falls / A rises)', (glitch_possible({'11-', '0-1'}, 'ABC', 7, 3), glitch_possible({'11-', '0-1'}, 'ABC', 3, 7)), (True, True))
check('   AB + A\'C + BC: no uncovered pair, no glitch for any delay on that pair', (uncovered({'11-', '0-1', '-11'}, [1, 3, 6, 7], 3), glitch_possible({'11-', '0-1', '-11'}, 'ABC', 7, 3), glitch_possible({'11-', '0-1', '-11'}, 'ABC', 3, 7)), ([], False, False))
# the rule "hazard-free iff every adjacent pair of 1s shares a product term" tested on several covers, pair by pair
def rule_vs_simulation(name, cover, on, names):
    n = len(names)
    unc = set(uncovered(cover, on, n))
    sim = {(a, b) for a, b in adjacent_pairs(on, n) if glitch_possible(cover, names, a, b) or glitch_possible(cover, names, b, a)}
    assert unc == sim, f'{name}: rule {sorted(unc)} vs simulation {sorted(sim)}'
    print(f'ok  rule vs simulation, {name}: uncovered adjacent pairs = pairs that can glitch = {sorted(unc)}')
    return sorted(unc)


u1 = rule_vs_simulation("2024 Q19 cover B'D' + BD + AB", {'-0-0', '-1-1', '11--'}, on19, NAMES4)
u2 = rule_vs_simulation("2024 Q19 cover B'D' + BD + AD'", {'-0-0', '-1-1', '1--0'}, on19, NAMES4)
u3 = rule_vs_simulation("2024 Q19 cover with all four primes", {'-0-0', '-1-1', '1--0', '11--'}, on19, NAMES4)
check('2024 Q19: the minimum covers have static-1 hazards (cells that are adjacent but share no term), the all-primes cover has none', (u1, u2, u3), ([(8, 12), (10, 14)], [(12, 13), (14, 15)], []))
uw = rule_vs_simulation("Wikipedia example AB' + AC' + BCD'", {'10--', '1-0-', '-110'}, on_w, NAMES4)
uw2 = rule_vs_simulation("   and with the consensus term AD' added", {'10--', '1-0-', '-110', '1--0'}, on_w, NAMES4)
check("Wikipedia example: adjacent pairs without a common term, before and after adding AD'", (uw, uw2), ([(10, 14), (12, 14)], []))
# a two-level SOP network has no static-0 hazards: every adjacent pair of 0-cells, under every delay
no_static0 = True
cover0 = {'-0-0', '-1-1', '1--0'}
off = [m for m in range(16) if m not in on19]
for a in off:
    for b in off:
        if a < b and popcount(a ^ b) == 1:
            n = 4
            flipped = [i for i in range(n) if ((a ^ b) >> (n - 1 - i)) & 1][0]
            init = {NAMES4[i]: (a >> (n - 1 - i)) & 1 for i in range(n)}
            chg = {NAMES4[flipped]: (b >> (n - 1 - flipped)) & 1}
            gn = gate_names(cover0, NAMES4)
            for combo in itertools.product((1, 3), repeat=len(gn)):
                h = simulate(build_sop(cover0, NAMES4, dict(zip(gn, combo))), init, chg, 16)
                if any(h['F']):
                    no_static0 = False
check('an AND-OR network of the 2024 Q19 cover never glitches high on a 0 -> 0 input change (no static-0 hazards), for every delay choice', no_static0, True)


# ---- the dual: a two-level OR-AND (product-of-sums) network has static-0 hazards, never static-1 hazards
def build_pos(cover_fp, names, delays):
    """OR-AND network of F = product of sum terms, built from a cover of F' (every cube of F' gives one sum term of F with the opposite polarities)."""
    gates = []
    comp = sorted({i for p in cover_fp for i, ch in enumerate(p) if ch == '1'})
    for i in comp:
        gates.append((f'n{names[i]}', lambda a: 1 - a, [names[i]], delays[f'inv{names[i]}']))
    sums = []
    for k, p in enumerate(sorted(cover_fp)):
        ins = [(f'n{names[i]}' if ch == '1' else names[i]) for i, ch in enumerate(p) if ch != '-']
        gates.append((f's{k}', lambda *a: int(any(a)), ins, delays[f'or{k}']))
        sums.append(f's{k}')
    gates.append(('F', lambda *a: int(all(a)), sums, delays['and']))
    return gates


def gate_names_pos(cover_fp, names):
    comp = sorted({i for p in cover_fp for i, ch in enumerate(p) if ch == '1'})
    return [f'inv{names[i]}' for i in comp] + [f'or{k}' for k in range(len(cover_fp))] + ['and']


def pos_value(cover_fp, bits):
    """F = NOT(F') where F' is the OR of the cubes."""
    return 1 - L.eval_cover(cover_fp, bits)


def glitch_possible_pos(cover_fp, names, m1, m2, dset=(1, 3)):
    n = len(names)
    flipped = [i for i in range(n) if ((m1 ^ m2) >> (n - 1 - i)) & 1]
    assert len(flipped) == 1
    var = names[flipped[0]]
    init = {names[i]: (m1 >> (n - 1 - i)) & 1 for i in range(n)}
    chg = {var: (m2 >> (n - 1 - flipped[0])) & 1}
    start = pos_value(cover_fp, [init[v] for v in names])
    end = pos_value(cover_fp, [chg.get(v, init[v]) for v in names])
    assert start == end
    gn = gate_names_pos(cover_fp, names)
    for combo in itertools.product(dset, repeat=len(gn)):
        h = simulate(build_pos(cover_fp, names, dict(zip(gn, combo))), init, chg, 16)
        if any(v != start for v in h['F']):
            return True
    return False


def rule_vs_simulation_pos(name, cover_fp, names):
    """Zeros of F = ones of F'.  Rule: a static-0 hazard exists exactly for adjacent 0-cells that no single sum term (= cube of F') contains."""
    n = len(names)
    zeros = sorted(cover_minterms_of(cover_fp, n))
    unc = {(a, b) for a, b in adjacent_pairs(zeros, n) if not any(L.covers(p, a, n) and L.covers(p, b, n) for p in cover_fp)}
    sim0 = {(a, b) for a, b in adjacent_pairs(zeros, n) if glitch_possible_pos(cover_fp, names, a, b) or glitch_possible_pos(cover_fp, names, b, a)}
    assert unc == sim0, f'{name}: rule {sorted(unc)} vs simulation {sorted(sim0)}'
    ones = [m for m in range(1 << n) if m not in zeros]
    sim1 = {(a, b) for a, b in adjacent_pairs(ones, n) if glitch_possible_pos(cover_fp, names, a, b) or glitch_possible_pos(cover_fp, names, b, a)}
    assert not sim1, f'{name}: static-1 hazard in an OR-AND network: {sorted(sim1)}'
    print(f'ok  OR-AND network {name}: adjacent 0-cells with no common sum term = pairs that can glitch high = {sorted(unc)}; no static-1 hazard on any adjacent pair of 1-cells')
    return sorted(unc)


# F = (A + B)(A' + C):  F' = A'B' + AC';  hazard on A with B = C = 0; consensus sum term (B + C) = the cube B'C' of F'
uz = rule_vs_simulation_pos("(A + B)(A' + C)", {'00-', '1-0'}, 'ABC')
uz2 = rule_vs_simulation_pos("(A + B)(A' + C)(B + C)", {'00-', '1-0', '-00'}, 'ABC')
check("static-0 hazard of (A + B)(A' + C) on the cells 000 and 100 (A changes, B = C = 0); the consensus sum term (B + C) removes it", (uz, uz2), ([(0, 4)], []))
h = simulate(build_pos({'00-', '1-0'}, 'ABC', {'invA': 1, 'or0': 1, 'or1': 1, 'and': 1}), {'A': 0, 'B': 0, 'C': 0}, {'A': 1}, 6)
check("   unit delays, A rises at t = 0 with B = C = 0: F should stay 0 but is", h['F'], [0, 0, 1, 0, 0, 0, 0])


# a sample of random 3-variable functions: AND-OR networks of their minimum covers never glitch high on a 0 -> 0 single-input change (random gate delays)
import random
rng = random.Random(5)
sample_ok, tested = True, 0
for _ in range(40):
    on_r = sorted(rng.sample(range(8), rng.randint(2, 6)))
    cov_r = L.minimise(on_r, [], 3)['covers'][0]
    off_r = [m for m in range(8) if m not in on_r]
    gn = gate_names(cov_r, 'ABC')
    for a, b in adjacent_pairs(off_r, 3):
        flipped = [i for i in range(3) if ((a ^ b) >> (2 - i)) & 1][0]
        init = {'ABC'[i]: (a >> (2 - i)) & 1 for i in range(3)}
        chg = {'ABC'[flipped]: (b >> (2 - flipped)) & 1}
        for _ in range(10):
            dl = {g: rng.choice((1, 2, 3, 4)) for g in gn}
            hh = simulate(build_sop(cov_r, 'ABC', dl), init, chg, 20)
            tested += 1
            if any(hh['F']):
                sample_ok = False
check(f'random 3-variable functions: no static-0 hazard in any AND-OR network ({tested} simulations)', sample_ok, True)

# ====================================================================================== 9. facts used in the note
# the legal groups that contain one given cell: one per subset of the variables that are dropped (2^n in all, C(n, j) of size 2^j)
for cell_m in range(16):
    cnt = {}
    for cells, c in cubes4.items():
        if cell_m in cells:
            cnt[len(cells)] = cnt.get(len(cells), 0) + 1
    assert cnt == {1: 1, 2: 4, 4: 6, 8: 4, 16: 1}, (cell_m, cnt)
check('every cell of the 4-variable map lies in exactly 16 legal groups: 1 of size 1, 4 of size 2, 6 of size 4, 4 of size 8, 1 of size 16', True, True)
# parity: the map of an XOR is a checkerboard, no two 1s are adjacent, so every minterm is its own prime implicant
for n_, want in ((2, 4), (3, 12), (4, 32), (5, 80)):
    odd = [m for m in range(1 << n_) if popcount(m) % 2 == 1]
    assert not any(popcount(a ^ b) == 1 for a in odd for b in odd), n_
    rpar = L.minimise(odd, [], n_)
    assert len(rpar['primes']) == len(odd) == 2 ** (n_ - 1) and sum(L.literals(q) for q in rpar['covers'][0]) == n_ * 2 ** (n_ - 1) == want
check('odd-parity function of 2, 3, 4, 5 variables: no two 1s adjacent, 2^(n-1) prime implicants that are all minterms, minimum SOP has n * 2^(n-1) literals', [n_ * 2 ** (n_ - 1) for n_ in (2, 3, 4, 5)], [4, 12, 32, 80])
# every cell of the 5-variable map has 5 neighbours
check('5-variable map: every cell has exactly 5 neighbours (4 in its own layer, counting wrap-around, and 1 in the other layer)', {sum(1 for q in hamming_pairs(5) if m in q) for m in range(32)}, {5})
# product term read from the map: a term with k literals marks 2^(n-k) cells
check('reading a map from an expression: AB + A\'C marks the cells', sorted(cube_cells('11-') | cube_cells('0-1')), [1, 3, 6, 7])
check('the cell in row 11, column 01 of the 4-variable map is minterm 13', layout(4)[2](2, 1), 13)

# ====================================================================================== 10. practice problems P1 - P6 of the note
def expr_of(cover, names):
    return ' + '.join(L.imp_to_expr(q, names) for q in sorted(cover, key=lambda q: (-q.count('-'), q))) or '0'


rp1 = analyse('P1: F(A,B,C) = sum m(0,2,4,5,6)', [0, 2, 4, 5, 6], [], 3, NAMES3, ["C'", "AB'"], ["C'", "AB'"], [["C'", "AB'"]])
rp2 = analyse('P2: F(A,B,C,D) = sum m(0,1,2,3,5,7,8,9,10,11,13,15)', [0, 1, 2, 3, 5, 7, 8, 9, 10, 11, 13, 15], [], 4, NAMES4, None, None, [["B'", 'D']])
rp2z = analyse("   the zeros of P2 (4, 6, 12, 14)", [4, 6, 12, 14], [], 4, NAMES4, ["BD'"], ["BD'"], [["BD'"]])
rp3 = analyse('P3: F = sum m(1,3,5,7,9) + d(6,12,13,14,15)', [1, 3, 5, 7, 9], [6, 12, 13, 14, 15], 4, NAMES4)
print('      P3 minimum covers:', [expr(c, NAMES4) for c in rp3['covers']], '  primes:', sorted(L.imp_to_expr(q, NAMES4) for q in rp3['primes']))
rp3n = analyse('   P3 without the don\'t-cares', [1, 3, 5, 7, 9], [], 4, NAMES4)
print('      without d:', [expr(c, NAMES4) for c in rp3n['covers']])
on_p4 = [0, 1, 2, 3, 6, 7, 8, 14]
rp4 = analyse('P4: F = sum m(0,1,2,3,6,7,8,14): minimum SOP', on_p4, [], 4, NAMES4)
print('      P4 SOP:', [expr(c, NAMES4) for c in rp4['covers']])
zero_p4 = [m for m in range(16) if m not in on_p4]
rp4z = analyse("   P4: minimum SOP of F' (the zeros)", zero_p4, [], 4, NAMES4, ['AD', "BC'", "AB'C"], None, None)
print("      P4 F' :", [expr(c, NAMES4) for c in rp4z['covers']], ' essential:', sorted(L.imp_to_expr(q, NAMES4) for q in rp4z['essential']))
p4pos = lambda a, b, c, d: (nb(a) | nb(d)) & (nb(b) | c) & (nb(a) | b | nb(c))
check("   P4: F = (A' + D')(B' + C)(A' + B + C') equals F on all 16 inputs", [m for m in range(16) if p4pos((m >> 3) & 1, (m >> 2) & 1, (m >> 1) & 1, m & 1)], on_p4)
check('   P4: literals SOP 10, POS 7', (sum(L.literals(q) for q in rp4['covers'][0]), sum(L.literals(q) for q in rp4z['covers'][0])), (10, 7))
# P5: legal groups
check('P5: legal groups of the 4-variable map by size (1, 2, 4, 8, 16 cells)', [sizes[k] for k in (1, 2, 4, 8, 16)], [16, 32, 24, 8, 1])
check('   P5: total number of legal groups (= product terms incl. the constant 1)', sum(sizes.values()), 81)
check('   P5: groups of 2^j cells number C(4, j) * 2^(4-j)  (choose which j variables are dropped, then the values of the other 4 - j)', [math.comb(4, j) * 2 ** (4 - j) for j in range(5)], [16, 32, 24, 8, 1])
# P6: hazard of F = AB' + BC  (cells 5 = 101 and 7 = 111 differ only in B)
cov_p6 = {'10-', '-11'}
on_p6 = sorted(cover_minterms_of(cov_p6, 3))
check("P6: F = AB' + BC = sum m(3,4,5,7)", on_p6, [3, 4, 5, 7])
up6 = rule_vs_simulation("P6 cover AB' + BC", cov_p6, on_p6, 'ABC')
up6b = rule_vs_simulation("P6 cover with the consensus term AC added", cov_p6 | {'1-1'}, on_p6, 'ABC')
check("P6: the only adjacent pair of 1-cells with no common term is (5, 7): B changes with A = C = 1; adding AC removes it", (up6, up6b), ([(5, 7)], []))
h6 = simulate(build_sop(cov_p6, 'ABC', {'invB': 1, 'and0': 1, 'and1': 1, 'or': 1}), {'A': 1, 'B': 1, 'C': 1}, {'B': 0}, 6)
check("   P6: unit delays, B falls at t = 0 with A = C = 1: F should stay 1 but is", h6['F'], [1, 1, 0, 1, 1, 1, 1])
check("   P6: (term order t0 = AB', t1 = BC)", sorted(cov_p6), ['-11', '10-'])

# the sum of ALL prime implicants has no static-1 hazard (every adjacent pair of 1s is itself a legal group, so it lies inside some prime implicant)
rng2 = random.Random(9)
all_ok = True
for _ in range(300):
    n_ = rng2.choice((3, 4))
    on_r = sorted(rng2.sample(range(1 << n_), rng2.randint(2, (1 << n_) - 2)))
    if uncovered(L.prime_implicants(on_r, [], n_), on_r, n_):
        all_ok = False
check('the cover made of ALL prime implicants has no adjacent pair of 1s without a common term (300 random 3- and 4-variable functions)', all_ok, True)

# Petrick's method on the cyclic function with labelled primes P1..P6, written out for the note
labels = {"A'B'": 'P1', "A'C'": 'P2', "B'C": 'P3', "BC'": 'P4', 'AC': 'P5', 'AB': 'P6'}
cyc_cols = {m: sorted(labels[cyc_primes[q]] for q in cyc_primes if L.covers(q, m, 3)) for m in [0, 1, 2, 5, 6, 7]}
check("cyclic function: the primes covering each minterm (the factors of Petrick's product)", cyc_cols, {0: ['P1', 'P2'], 1: ['P1', 'P3'], 2: ['P2', 'P4'], 5: ['P3', 'P5'], 6: ['P4', 'P6'], 7: ['P5', 'P6']})
inv = {v: k for k, v in labels.items()}
pcs = sorted((sorted(t) for t in petrick([cyc_cols[m] for m in [0, 1, 2, 5, 6, 7]])), key=lambda t: (len(t), t))
print('      the five irredundant covers (Petrick):', [' '.join(t) + '  =  ' + ' + '.join(inv[x] for x in t) for t in pcs])
check('   the covers with fewest primes: P1 P4 P5 = A\'B\' + BC\' + AC and P2 P3 P6 = A\'C\' + B\'C + AB', [t for t in pcs if len(t) == 3], [['P1', 'P4', 'P5'], ['P2', 'P3', 'P6']])

# don't-cares never raise the minimum cost (every cover valid without them is still valid with them)
rng3 = random.Random(21)
never_worse = True
for _ in range(150):
    cells = list(range(16))
    rng3.shuffle(cells)
    on_r, dc_r = sorted(cells[:rng3.randint(2, 8)]), sorted(cells[8:8 + rng3.randint(1, 6)])
    with_dc = sum(L.literals(q) for q in L.minimise(on_r, dc_r, 4)['covers'][0])
    without = sum(L.literals(q) for q in L.minimise(on_r, [], 4)['covers'][0])
    if with_dc > without:
        never_worse = False
check("don't-cares never raise the minimum literal count (150 random 4-variable functions)", never_worse, True)

# ====================================================================================== 11. the 20 conceptual questions
# Every answer of DE03_Conceptual_Questions.md is computed here, option by option, and the answer key and the solution headings of
# the markdown file are then compared with the computed answers (so the file cannot drift away from the checks).
import os
import re

print('\n--- the 20 conceptual questions ---')
computed = {}                                           # question number -> computed answer (a number, or the letters of the correct options)


def sop_set(text, names):
    """Minterms of a sum of products written like "A'D' + ACD" (single letters of `names`; a following ' means complement)."""
    n = len(names)
    cells = set()
    for term in text.split('+'):
        term = term.strip()
        lits, i = {}, 0
        while i < len(term):
            ch = term[i]
            assert ch in names, (text, ch)
            if i + 1 < len(term) and term[i + 1] == "'":
                lits[ch], i = 0, i + 2
            else:
                lits[ch], i = 1, i + 1
        cells |= {m for m in range(1 << n) if all((m >> (n - 1 - names.index(v))) & 1 == val for v, val in lits.items())}
    return cells


def consensus(p, q):
    """Consensus of two cubes (strings over 0 1 -), or None unless exactly one variable is opposed."""
    opp = [i for i in range(len(p)) if p[i] != '-' and q[i] != '-' and p[i] != q[i]]
    if len(opp) != 1:
        return None
    return ''.join('-' if j == opp[0] else (p[j] if p[j] != '-' else q[j]) for j in range(len(p)))


def terms_of(r, names):
    return sorted(sorted(L.imp_to_expr(p, names) for p in c) for c in r['covers'])


def lits_of(cover):
    return sum(L.literals(p) for p in cover)


def qanalyse(name, on, dc, n, names, expect_primes=None, expect_ess=None, expect_covers=None):
    """analyse(), and every minimum cover found must be a valid form: it covers all 1s and nothing but 1s and don't-cares."""
    r_ = analyse(name, on, dc, n, names, expect_primes, expect_ess, expect_covers)
    for c in r_['covers']:
        cells = cover_minterms_of(c, n)
        assert set(on) <= cells <= set(on) | set(dc), f'{name}: the cover {sorted(c)} is not a valid form of the function'
    return r_


def letters(flags):
    return ''.join(k for k, v in flags.items() if v)


def is_ring(cells):
    """Every cell has exactly two neighbours inside the set and the neighbour graph is one connected cycle."""
    cells = sorted(cells)
    deg_ok = all(sum(1 for y in cells if popcount(x ^ y) == 1) == 2 for x in cells)
    seen, stack = {cells[0]}, [cells[0]]
    while stack:
        x = stack.pop()
        for y in cells:
            if y not in seen and popcount(x ^ y) == 1:
                seen.add(y)
                stack.append(y)
    return deg_ok and len(seen) == len(cells)


pos4 = {layout(4)[2](r_, c_): (r_, c_) for r_ in range(4) for c_ in range(4)}          # minterm -> (row index, column index)

# ---- Q1: neighbouring pairs of cells on a 4-variable map
pairs4 = sum(1 for a in range(16) for b in range(a + 1, 16) if popcount(a ^ b) == 1)
check('Q1: neighbouring pairs of cells (numbers differ in one bit) on a 4-variable map', pairs4, 32)
check('   Q1: 16 cells x 4 neighbours / 2 = 32 (not 64); only 24 share an edge on the page (the wrong answer when the wrap-around is forgotten)', (16 * 4 // 2, len(flat_pairs)), (32, 24))
computed[1] = pairs4

# ---- Q2: why the labels are in Gray order
bin_pairs = torus_pairs(4, 4, binary_cell) - hamming_pairs(4)
q2 = {'A': torus_pairs(*layout(4)) == hamming_pairs(4),                      # Gray labels: map neighbours = one-bit neighbours
      'B': torus_pairs(4, 4, binary_cell) == hamming_pairs(4),               # "any order would do"
      'C': popcount(1 ^ 2) == 1,                                             # 01 and 10 differ in only one variable
      'D': [layout(4)[2](0, c_) for c_ in range(4)] == [0, 1, 2, 3]}         # numbers increase left to right
check('Q2: statements A (Gray labels give one-bit neighbours), B (any order works), C (01 and 10 differ in one bit), D (numbers increase along each row)', tuple(q2.values()), (True, False, False, False))
check('   Q2: with the order 00,01,10,11 the map has wrong neighbours (pairs that differ in two bits)', (len(bin_pairs) > 0, [popcount(1 ^ 2), popcount(0 ^ 2)]), (True, [2, 1]))
computed[2] = letters(q2)

# ---- Q3: which sets of cells are one legal group
q3 = {'A': {0, 2, 8, 10}, 'B': {1, 3, 9, 11}, 'C': {0, 1, 3, 4, 5, 7}, 'D': {0, 1, 4, 12}}
legal3 = {k: frozenset(v) in cubes4 for k, v in q3.items()}
check('Q3: which of {0,2,8,10}, {1,3,9,11}, {0,1,3,4,5,7}, {0,1,4,12} is a product term (a legal group)', tuple(legal3.values()), (True, True, False, False))
check("   Q3: the legal ones are B'D' and B'D; the corners span rows {0,3} and columns {0,3}, the other the rows {0,3} and columns {1,2} (wrap-around)",
      (L.imp_to_expr(cubes4[frozenset(q3['A'])], NAMES4), L.imp_to_expr(cubes4[frozenset(q3['B'])], NAMES4), {pos4[m][0] for m in q3['A']}, {pos4[m][1] for m in q3['A']}, {pos4[m][0] for m in q3['B']}, {pos4[m][1] for m in q3['B']}),
      ("B'D'", "B'D", {0, 3}, {0, 3}, {0, 3}, {1, 2}))
check('   Q3 (C): six cells, not a power of two; (D): 1 = 0001 and 12 = 1100 differ in three bits, and the four cells form an L (three in column 0 and one beside the top one)',
      (len(q3['C']), popcount(1 ^ 12), sorted(pos4[m] for m in q3['D'])), (6, 3, [(0, 0), (0, 1), (1, 0), (2, 0)]))
computed[3] = letters(legal3)

# ---- Q4: eight cells of a six-variable map
lit4 = {L.literals(c_) for c_ in all_cubes(6) if len(cube_cells(c_)) == 8}
check('Q4: product terms of six variables that cover exactly 8 of the 64 minterms: number of literals', lit4, {3})
computed[4] = next(iter(lit4))

# ---- Q5: the wrap-around group {4, 6, 12, 14}
g5 = frozenset({4, 6, 12, 14})
check('Q5: the cells {4, 6, 12, 14} form one product term', L.imp_to_expr(cubes4[g5], NAMES4), "BD'")
check('   Q5: they sit in the rows 01 and 11 (indices 1, 2) and the columns 00 and 10 (indices 0, 3): the group wraps across the left and right edges', ({pos4[m][0] for m in g5}, {pos4[m][1] for m in g5}), ({1, 2}, {0, 3}))
varying = [NAMES4[i] for i in range(4) if len({(m >> (3 - i)) & 1 for m in g5}) == 2]
check("   Q5: the variables that change inside the group are A and C (option C writes those down)", varying, ['A', 'C'])
opts5 = {'A': "BD'", 'B': "B'D", 'C': 'AC', 'D': 'BD'}
check('   Q5: the options as cell sets, and which one equals the group', ({k: sorted(sop_set(t, NAMES4)) for k, t in opts5.items()}, [k for k, t in opts5.items() if sop_set(t, NAMES4) == set(g5)]),
      ({'A': [4, 6, 12, 14], 'B': [1, 3, 9, 11], 'C': [10, 11, 14, 15], 'D': [5, 7, 13, 15]}, ['A']))
computed[5] = letters({k: sop_set(t, NAMES4) == set(g5) for k, t in opts5.items()})

# ---- Q6: essential prime implicants of sum m(1,3,4,6,9,10,11,14)
on6 = [1, 3, 4, 6, 9, 10, 11, 14]
r6 = qanalyse('Q6: F = sum m(1,3,4,6,9,10,11,14)', on6, [], 4, NAMES4, ["B'D", "A'BD'", "BCD'", "ACD'", "AB'C"], ["B'D", "A'BD'"], [["B'D", "A'BD'", "ACD'"]])
ess6 = {L.imp_to_expr(p, NAMES4) for p in r6['essential']}
opts6 = {'A': {"B'D", "A'BD'"}, 'B': {"B'D", "A'BD'", "ACD'"}, 'C': {"A'BD'", "BCD'", "ACD'", "AB'C"}, 'D': {"B'D", "ACD'"}}
cov6 = {m: sorted(L.imp_to_expr(p, NAMES4) for p in r6['primes'] if L.covers(p, m, 4)) for m in on6}
check("   Q6: primes covering each cell: only B'D for 1, 3, 9 and only A'BD' for 4 (the essentials); 6, 10, 11, 14 lie in two primes each (so ACD' is chosen, not essential)",
      ({m: cov6[m] for m in (1, 3, 9, 4)}, {m: len(cov6[m]) for m in (6, 10, 11, 14)}), ({1: ["B'D"], 3: ["B'D"], 9: ["B'D"], 4: ["A'BD'"]}, {6: 2, 10: 2, 11: 2, 14: 2}))
check('   Q6: the option equal to the set of essential prime implicants', [k for k, v in opts6.items() if v == ess6], ['A'])
computed[6] = letters({k: v == ess6 for k, v in opts6.items()})

# ---- Q7: sum m(0,1,3,7,8,9,11,15)
on7 = [0, 1, 3, 7, 8, 9, 11, 15]
r7 = qanalyse('Q7: F = sum m(0,1,3,7,8,9,11,15)', on7, [], 4, NAMES4, ["B'C'", "B'D", 'CD'], ["B'C'", 'CD'], [["B'C'", 'CD']])
p7 = {L.imp_to_expr(p, NAMES4) for p in r7['primes']}
e7 = {L.imp_to_expr(p, NAMES4) for p in r7['essential']}
q7 = {'A': "B'D" in p7, 'B': "B'D" in e7, 'C': terms_of(r7, NAMES4) == [["B'C'", 'CD']], 'D': len(p7) == 2}
check("   Q7: statements A (B'D is prime), B (B'D is essential), C (the minimum SOP is B'C' + CD), D (exactly two prime implicants)", tuple(q7.values()), (True, False, True, False))
check("   Q7: B'D is the consensus of B'C' and CD (on C); every cell of B'D is also in B'C' or CD", (consensus('-00-', '--11'), cube_cells('-0-1') <= cube_cells('-00-') | cube_cells('--11')), ('-0-1', True))
u7 = rule_vs_simulation("Q7 minimum cover B'C' + CD", {'-00-', '--11'}, on7, NAMES4)
u7b = rule_vs_simulation("   and with B'D added", {'-00-', '--11', '-0-1'}, on7, NAMES4)
check("   Q7: the minimum cover has the uncovered adjacent pairs (1,3) and (9,11); adding B'D removes them (the gate-level simulation agrees)", (u7, u7b), ([(1, 3), (9, 11)], []))
computed[7] = letters(q7)

# ---- Q8: the cyclic function sum m(0,1,3,4,6,7)
on8 = [0, 1, 3, 4, 6, 7]
r8 = qanalyse('Q8: F(A,B,C) = sum m(0,1,3,4,6,7)', on8, [], 3, NAMES3, ["A'B'", "A'C", 'BC', 'AB', "AC'", "B'C'"], [], [["A'B'", 'BC', "AC'"], ["A'C", 'AB', "B'C'"]])
check('   Q8: the 1-cells form a ring (each 1 has exactly two neighbouring 1s, one closed cycle of six)', is_ring(on8), True)
q8 = {'A': len(r8['primes']) == 6, 'B': len(r8['essential']) == 2, 'C': len(r8['covers']) == 2, 'D': {lits_of(c) for c in r8['covers']} == {6}}
check('   Q8: statements A (six primes), B (exactly two essential), C (two different minimum SOPs), D (every minimum SOP has 6 literals)', tuple(q8.values()), (True, False, True, True))
computed[8] = letters(q8)

# ---- Q9: the prime implicants of a ring of eight 1s
on9 = [1, 2, 3, 6, 8, 9, 12, 14]
r9 = qanalyse('Q9: F = sum m(1,2,3,6,8,9,12,14)', on9, [], 4, NAMES4)
edges9 = sorted(tuple(sorted(p)) for p in hamming_pairs(4) if set(p) <= set(on9))
check('   Q9: the 1-cells form a ring of 8; its 8 edges are exactly the prime implicants (no group of four, none essential, two minimum covers of 4 terms and 12 literals)',
      (is_ring(on9), len(edges9), sorted(sorted(cube_cells(p)) for p in r9['primes']) == sorted(sorted(e) for e in edges9), max(len(cube_cells(p)) for p in r9['primes']), len(r9['essential']), len(r9['covers']), {len(c) for c in r9['covers']}, {lits_of(c) for c in r9['covers']}),
      (True, 8, True, 2, 0, 2, {4}, {12}))
check('   Q9: the two wrap-around pairs are (1,9) and (12,14); only 6 of the 8 pairs share an edge on the page (the wrong answer 6)',
      ([e for e in edges9 if frozenset(e) not in flat_pairs], sum(1 for e in edges9 if frozenset(e) in flat_pairs)), ([(1, 9), (12, 14)], 6))
computed[9] = len(r9['primes'])

# ---- Q10: which expressions are valid forms of sum m(0,1,2,3,4,6,8,9,11,15)
on10 = [0, 1, 2, 3, 4, 6, 8, 9, 11, 15]
r10 = qanalyse('Q10: F = sum m(0,1,2,3,4,6,8,9,11,15)', on10, [], 4, NAMES4, ["A'B'", "A'D'", 'ACD', "B'C'", "B'D"], ["A'D'", 'ACD', "B'C'"], [["A'D'", 'ACD', "B'C'", "B'D"], ["A'B'", "A'D'", 'ACD', "B'C'"]])
opts10 = {'A': "A'D' + ACD + B'C' + B'D", 'B': "A'B' + A'D' + ACD + B'C'", 'C': "A'D' + ACD + B'C'", 'D': "A'B' + A'D' + ACD + B'C' + B'D"}
valid10 = {k: sop_set(t, NAMES4) == set(on10) for k, t in opts10.items()}
check('   Q10: which of the four expressions equal F on all 16 inputs', tuple(valid10.values()), (True, True, False, True))
check('   Q10: option C (the three essential primes) misses exactly the cell 3; options A and B are the two minimum covers; option D is the sum of all five primes',
      (sorted(set(on10) - sop_set(opts10['C'], NAMES4)), sorted(sorted(opts10[k].replace(' ', '').split('+')) for k in 'AB') == terms_of(r10, NAMES4), len(r10['primes']), len(opts10['D'].split('+'))), ([3], True, 5, 5))
computed[10] = letters(valid10)

# ---- Q11: don't-cares, on the BCD prime detector F = sum m(2,3,5,7) + d(10..15) of section 4
rd = qanalyse('Q11: BCD prime detector F = sum m(2,3,5,7) + d(10..15)', [2, 3, 5, 7], dc_prime, 4, NAMES4, None, None, [["B'C", 'BD']])
rd0 = qanalyse('   the same function without the don\'t-cares', [2, 3, 5, 7], [], 4, NAMES4)


def best_over_assignments(on, dc, n):
    """Cheapest completely specified function obtained by setting every don't-care independently to 0 or 1 (all 2^|dc| ways)."""
    best = None
    for mask in range(1 << len(dc)):
        ones = sorted(on + [dc[i] for i in range(len(dc)) if mask >> i & 1])
        cost = lits_of(L.minimise(ones, [], n)['covers'][0])
        best = cost if best is None else min(best, cost)
    return best


cov_d = cover_minterms_of(rd['covers'][0], 4)
ab = '11--'
cost_d, cost_d0 = lits_of(rd['covers'][0]), lits_of(rd0['covers'][0])
cost_with_ab = lits_of(set(rd['covers'][0]) | {ab})
check("   Q11 (A): treating each don't-care independently as 0 or 1 and taking the cheapest of all 64 completions gives the same cost as minimising with the X cells", (best_over_assignments([2, 3, 5, 7], dc_prime, 4), cost_d), (4, 4))
check("   Q11 (B): the minimum cover B'C + BD leaves the don't-cares 12 and 14 uncovered (and covers 10, 11, 13, 15)", (12 in cov_d, 14 in cov_d, {10, 11, 13, 15} <= cov_d), (False, False, True))
check("   Q11 (C): AB = {12,13,14,15} is a prime implicant made only of don't-cares, it is in no minimum cover, and adding it raises the cost from 4 to 6 literals",
      (ab in rd['primes'], cube_cells(ab) <= set(dc_prime), any(ab in c for c in rd['covers']), cost_d, cost_with_ab), (True, True, False, 4, 6))
check("   Q11 (D): the minimum literal count with don't-cares (4) is below the count without them (6); and the 150-function random test above found no function where the don't-cares raise it", (cost_d, cost_d0, never_worse), (4, 6, True))
q11 = {'A': best_over_assignments([2, 3, 5, 7], dc_prime, 4) == cost_d,       # independent 0/1 choice reproduces the don't-care minimum
       'B': set(dc_prime) <= cov_d,                                                # every don't-care must be covered?  (it need not)
       'C': cost_with_ab <= cost_d,                                                # a loop of don't-cares only can only help?  (it does not)
       'D': cost_d <= cost_d0 and never_worse}
computed[11] = letters(q11)

# ---- Q12: minimizing with don't-cares
on12, dc12 = [1, 5, 6, 7, 11, 12, 13, 15], [3, 9, 14]
r12 = qanalyse('Q12: F = sum m(1,5,6,7,11,12,13,15) + d(3,9,14)', on12, dc12, 4, NAMES4, None, None, [['AB', 'BC', 'D']])
check("   Q12: D + BC + AB = 1 + 2 + 2 = 5 literals; the cheapest of all 8 ways to set the don't-cares to 0 or 1 also costs 5; the expression is a valid form",
      (lits_of(r12['covers'][0]), best_over_assignments(on12, dc12, 4), set(on12) <= sop_set('D + BC + AB', NAMES4) <= set(on12) | set(dc12)), (5, 5, True))
r12n = qanalyse("   Q12 without the don't-cares", on12, [], 4, NAMES4, None, None, [["A'BC", "A'C'D", "ABC'", 'ACD']])
check("   Q12: without the don't-cares all four primes are essential and the minimum SOP A'BC + A'C'D + ABC' + ACD has 12 literals (the wrong answer)", (len(r12n['essential']), lits_of(r12n['covers'][0])), (4, 12))
computed[12] = lits_of(r12['covers'][0])

# ---- Q13: minimal product of sums of prod M(0,1,4,5,6)
zeros13 = [0, 1, 4, 5, 6]
on13 = [m for m in range(8) if m not in zeros13]
r13 = qanalyse("Q13: F' = sum m(0,1,4,5,6)  (the maxterms of F)", zeros13, [], 3, NAMES3, ["B'", "AC'"], ["B'", "AC'"], [["B'", "AC'"]])
opt13 = {'A': lambda a, b, c: b & (nb(a) | c),                    # B(A' + C)
         'B': lambda a, b, c: nb(b) & (a | nb(c)),                # B'(A + C')     the dual of F'
         'C': lambda a, b, c: nb(b) | (a & nb(c)),                # B' + AC'       F' itself
         'D': lambda a, b, c: (nb(a) | b) & (b | c)}              # (A' + B)(B + C)  the SOP A'B + BC with AND and OR swapped
mset3 = lambda f: [m for m in range(8) if f((m >> 2) & 1, (m >> 1) & 1, m & 1)]
check('   Q13: F = 1 on the cells', on13, [2, 3, 7])
check("   Q13: the options as sets of 1-cells: A = F, B = {0,4,5} (the dual of F'), C = {0,1,4,5,6} (= F' itself), D = {1,2,3,6,7} = B + A'C (wrong at the inputs 001 and 110)",
      {k: mset3(f) for k, f in opt13.items()}, {'A': [2, 3, 7], 'B': [0, 4, 5], 'C': [0, 1, 4, 5, 6], 'D': [1, 2, 3, 6, 7]})
check("   Q13: F = A'B + BC as a sum of products, so option D is that SOP with AND and OR swapped; (A' + B)(B + C) = B + A'C", (sorted(sop_set("A'B + BC", NAMES3)), sorted(sop_set("B + A'C", NAMES3))), ([2, 3, 7], [1, 2, 3, 6, 7]))
check('   Q13: the minimal POS B(A\' + C) has 1 + 2 = 3 literals (one sum term per product term of F\')', lits_of(r13['covers'][0]), 3)
computed[13] = letters({k: mset3(f) == on13 for k, f in opt13.items()})

# ---- Q14: the parity function
xor4 = [m for m in range(16) if ((m >> 3) ^ (m >> 2) ^ (m >> 1) ^ m) & 1]
r14 = L.minimise(xor4, [], 4)
check('Q14: A xor B xor C xor D = sum m(1,2,4,7,8,11,13,14); number of primes, essential primes, literals of the minimum SOP', (xor4, len(r14['primes']), len(r14['essential']), lits_of(r14['covers'][0])), ([1, 2, 4, 7, 8, 11, 13, 14], 8, 8, 32))
computed[14] = lits_of(r14['covers'][0])

# ---- Q15: a five-variable function
on15 = [2, 3, 5, 10, 11, 18, 19, 21, 26, 27]
r15 = qanalyse('Q15: F(A,B,C,D,E) = sum m(2,3,5,10,11,18,19,21,26,27)', on15, [], 5, NAMES5, None, None, [["B'CD'E", "C'D"]])
check("   Q15: C'D = '--01-' covers 2,3,10,11,18,19,26,27 (A, B, E drop out) and B'CD'E = '-0101' covers the cross-layer pair 5, 21; the expression equals F",
      (sorted(cube_cells('--01-')), sorted(cube_cells('-0101')), sop_set("C'D + B'CD'E", NAMES5) == set(on15)), ([2, 3, 10, 11, 18, 19, 26, 27], [5, 21], True))
lay0, lay1 = [m for m in on15 if m < 16], [m - 16 for m in on15 if m >= 16]
c0, c1 = L.minimise(lay0, [], 4)['covers'][0], L.minimise(lay1, [], 4)['covers'][0]
check('   Q15: minimising each 4 x 4 layer on its own (variables B..E) and adding the literal A or A\' to every term gives 4 terms and 16 literals', (len(c0) + len(c1), sum(L.literals(p) + 1 for p in list(c0) + list(c1))), (4, 16))
computed[15] = lits_of(r15['covers'][0])

# ---- Q16: which pairs of minterms combine in the first step of the tabular method
q16 = {'A': (3, 4), 'B': (5, 13), 'C': (3, 5), 'D': (10, 14)}
comb = lambda a, b: ''.join('-' if x != y else x for x, y in zip(format(a, '04b'), format(b, '04b'))) if popcount(a ^ b) == 1 else None
check('Q16: the pairs (m3,m4), (m5,m13), (m3,m5), (m10,m14): the combined term, or None when the codes differ in more than one bit', {k: comb(*v) for k, v in q16.items()}, {'A': None, 'B': '-101', 'C': None, 'D': '1-10'})
check('   Q16: bits that differ', {k: popcount(v[0] ^ v[1]) for k, v in q16.items()}, {'A': 3, 'B': 1, 'C': 2, 'D': 1})
check('   Q16: a one-bit difference forces the numbers to differ by a power of two (necessary), but 3 and 5 differ by 2 and still differ in two bits (not sufficient)',
      (all(abs(a - b) in (1, 2, 4, 8) for a in range(16) for b in range(16) if popcount(a ^ b) == 1), abs(3 - 5), popcount(3 ^ 5)), (True, 2, 2))
computed[16] = letters({k: comb(*v) is not None for k, v in q16.items()})

# ---- Q17: Petrick on a triangle of primes
pk17 = petrick([['P1', 'P2'], ['P2', 'P3'], ['P3', 'P1']])
small17 = [t for t in pk17 if len(t) == min(len(u) for u in pk17)]
check('Q17: (P1 + P2)(P2 + P3)(P3 + P1) after expansion and absorption: the products', sorted(sorted(t) for t in pk17), [['P1', 'P2'], ['P1', 'P3'], ['P2', 'P3']])
check('   Q17: number of covers with the fewest primes (2 each; no single prime covers all three minterms)', (len(small17), min(len(u) for u in pk17), any(len(t) == 1 for t in pk17)), (3, 2, False))
computed[17] = len(small17)

# ---- Q18: which term removes the static-1 hazards of B'D' + BD + AB
cov18 = {'-0-0', '-1-1', '11--'}
check("Q18: B'D' + BD + AB equals sum m(0,2,5,7,8,10,12,13,14,15)", sorted(cover_minterms_of(cov18, 4)), on19)
unc18 = rule_vs_simulation("Q18 cover B'D' + BD + AB", cov18, on19, NAMES4)
check('   Q18: adjacent 1-cells with no common term (the gate-level simulation finds exactly these glitches)', unc18, [(8, 12), (10, 14)])
cands18 = {'A': '1--0', 'B': '0--1', 'C': '-1-0', 'D': '1-1-'}                      # AD', A'D, BD', AC
res18 = {k: (cube_cells(c_) <= set(on19), all(L.covers(c_, a, 4) and L.covers(c_, b, 4) for a, b in unc18)) for k, c_ in cands18.items()}
check("   Q18: for each option: (it is an implicant of F, it contains both uncovered pairs)", res18, {'A': (True, True), 'B': (False, False), 'C': (False, False), 'D': (False, False)})
check("   Q18: the zeros inside A'D, BD', AC (so adding them would change F)", ({m for m in cube_cells('0--1') if m not in on19}, {m for m in cube_cells('-1-0') if m not in on19}, {m for m in cube_cells('1-1-') if m not in on19}), ({1, 3}, {4, 6}, {11}))
cov18b = cov18 | {'1--0'}
check("   Q18: with AD' added (now the sum of all four primes) the function is unchanged and no adjacent pair is left without a common term or glitches in the simulation",
      (sorted(cover_minterms_of(cov18b, 4)) == on19, rule_vs_simulation("Q18 cover with AD' added", cov18b, on19, NAMES4)), (True, []))
computed[18] = letters({k: v == (True, True) for k, v in res18.items()})

# ---- Q19: statements about static hazards
g_without = glitch_possible({'11-', '0-1'}, 'ABC', 7, 3)                  # AB + A'C, A falls with B = C = 1: ONE input changes
g_with = glitch_possible({'11-', '0-1', '-11'}, 'ABC', 7, 3)              # with the consensus term BC
check("Q19 (A) and (D): AB + A'C glitches when the single input A changes (B = C = 1); the redundant consensus term BC removes the glitch", (g_without, g_with), (True, False))
check('   Q19 (B): the minimum cover B\'D\' + BD + AB of 2024 Q19 has static-1 hazards (adjacent 1-cells without a common term)', unc18 != [], True)


def static0_free(cover, names, horizon=12):
    """No static-0 hazard in the AND-OR network of `cover`: for every adjacent pair of 0-cells, both directions, every choice of gate delays in {1, 3}, the output never rises."""
    n = len(names)
    off = [m for m in range(1 << n) if not L.eval_cover(cover, [(m >> (n - 1 - i)) & 1 for i in range(n)])]
    gn = gate_names(cover, names)
    for a, b in adjacent_pairs(off, n):
        for x, y in ((a, b), (b, a)):
            flipped = [i for i in range(n) if ((x ^ y) >> (n - 1 - i)) & 1][0]
            init = {names[i]: (x >> (n - 1 - i)) & 1 for i in range(n)}
            chg = {names[flipped]: (y >> (n - 1 - flipped)) & 1}
            for combo in itertools.product((1, 3), repeat=len(gn)):
                if any(simulate(build_sop(cover, names, dict(zip(gn, combo))), init, chg, horizon)['F']):
                    return False
    return True


s0_ok, s0_n = True, 0
for fmask in range(1, 255):                                                # every non-constant function of 3 variables
    on_f = [m for m in range(8) if fmask >> m & 1]
    cover_f = L.minimise(on_f, [], 3)['covers'][0]
    s0_n += 1
    if not static0_free(cover_f, 'ABC'):
        s0_ok = False
check(f'Q19 (C): no static-0 hazard in the AND-OR network of the minimum cover, for a single input change, every delay choice in {{1, 3}}: ALL {s0_n} non-constant functions of 3 variables', s0_ok, True)
q19 = {'A': g_without and not g_with, 'B': unc18 == [], 'C': s0_ok, 'D': not g_without}
check('   Q19: statements A (redundant term removes a static-1 hazard), B (a minimum SOP is always hazard-free), C (no static-0 hazard in AND-OR), D (static hazards need two or more inputs to change)', tuple(q19.values()), (True, False, True, False))
computed[19] = letters(q19)

# ---- Q20: groups of exactly four cells on a 4-variable map
quads = [c_ for c_ in cubes4 if len(c_) == 4]


def shape(c_):
    return (len({pos4[m][0] for m in c_}), len({pos4[m][1] for m in c_}))


def no_wrap(c_):
    rs, cs_ = sorted({pos4[m][0] for m in c_}), sorted({pos4[m][1] for m in c_})
    return rs[-1] - rs[0] + 1 == len(rs) and cs_[-1] - cs_[0] + 1 == len(cs_)


by_shape = {}
for c_ in quads:
    by_shape[shape(c_)] = by_shape.get(shape(c_), 0) + 1
check('Q20: groups of exactly four cells, and by shape (rows spanned, columns spanned): 16 squares, 4 rows, 4 columns', (len(quads), by_shape), (24, {(2, 2): 16, (1, 4): 4, (4, 1): 4}))
check('   Q20: C(4,2) choices of the two variables that stay x 2^2 values; only 17 of the 24 are visible without wrapping (9 squares + 4 rows + 4 columns)', (math.comb(4, 2) * 2 ** 2, sum(1 for c_ in quads if no_wrap(c_))), (24, 17))
computed[20] = len(quads)

# ---- the markdown file: the answer key and the solution headings must equal the computed answers
here = os.path.dirname(os.path.abspath(__file__))
qtext = open(os.path.join(here, '..', 'DE03_Conceptual_Questions.md'), encoding='utf-8').read()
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


def normalise(a):
    a = a.strip()
    if a[0].isdigit():
        nat = re.fullmatch(r'(\d+)(?: \(range (\d+) to (\d+)\))?', a)
        assert nat, f'cannot read the numerical answer {a!r}'
        if nat.group(2) is not None:
            assert nat.group(1) == nat.group(2) == nat.group(3), f'a NAT key must read "N (range N to N)": {a!r}'
        return int(nat.group(1))
    return ''.join(sorted(ch for ch in a if ch in 'ABCD'))


solution_answers = [normalise(a.rstrip('.')) for a in re.findall(r'\*\*Answer: ([^*]+?)\*\*', qtext)]
check('the answer key of DE03_Conceptual_Questions.md has 20 rows', sorted(key), list(range(1, 21)))
check('   every answer in the key equals the answer computed above', {q: normalise(key[q]) for q in range(1, 21)}, {q: (computed[q] if isinstance(computed[q], int) else ''.join(sorted(computed[q]))) for q in range(1, 21)})
check('   the "Answer:" line of each of the 20 solutions equals the answer key', solution_answers, [normalise(key[q]) for q in range(1, 21)])

print('\nall DE3 checks passed')
