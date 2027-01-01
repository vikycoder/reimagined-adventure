"""Re-checks every number in DE01_Number_Systems_and_Codes.md and DE01_Conceptual_Questions.md.

Run:  python3 verify_de01.py            (needs numpy)

Number-system claims are tested exhaustively (every 4-bit and 8-bit pattern) wherever that is possible, and the IEEE-754 claims
against the machine's own float32/float64 arithmetic.  Past-year answers are checked against the official keys.
"""
import itertools

import numpy as np

import digital_lib as L


def check(name, got, want, tol=0.0):
    assert got == want if tol == 0 else abs(got - want) <= tol, f'{name}: got {got!r}, expected {want!r}'
    print(f'ok  {name:<84} {got!r}')


# ================================================================================ 1. positional systems and base conversion
check('(101101.11)2 = 45.75', L.from_base('101101.11', 2), 45.75)
check('(101101.11)2 in octal: 101 101 . 110 = 55.6', L.to_base(45, 8) + '.' + L.frac_to_base(0.75, 8, 1), '55.6')
check('(101101.11)2 in hex: 0010 1101 . 1100 = 2D.C', L.to_base(45, 16) + '.' + L.frac_to_base(0.75, 16, 1), '2D.C')
check('Q1: (0.6875)10 = (0.1011)2', L.frac_to_base(0.6875, 2, 4), '1011')
check('   (1011)2 = 11', int('1011', 2), 11)
check('(255.5)10 = (FF.8)16', L.to_base(255, 16) + '.' + L.frac_to_base(0.5, 16, 1), 'FF.8')
check('(0.1)10 does not terminate in binary: first 12 bits', L.frac_to_base(0.1, 2, 12), '000110011001')
check('(0.1)10 does terminate in base 10 and 5 (exact), not in base 2: 0.1 * 2^k is never an integer', all(abs(0.1 * 2 ** k - round(0.1 * 2 ** k)) > 1e-12 for k in range(1, 40)), True)
check('(DEAD)16 = 57005', L.from_base('DEAD', 16), 57005)
check('Q4: (A7)16 + (5E)16 = (105)16', L.to_base(0xA7 + 0x5E, 16), '105')
check('   check in decimal: 167 + 94 = 261', 0xA7 + 0x5E, 261)
for n in range(0, 300):
    assert L.from_base(L.to_base(n, 2), 2) == n and L.from_base(L.to_base(n, 8), 8) == n and L.from_base(L.to_base(n, 16), 16) == n
print('ok  base conversion round-trips for 0..299 (bases 2, 8, 16)')
# Q3: (132)_x = (42)_10
sol = [x for x in range(4, 37) if 1 * x * x + 3 * x + 2 == 42]
check('Q3: (132)x = (42)10 has the single solution x = 5', sol, [5])
# Q5: bits needed for 5000 distinct values
check('Q5: bits for 5000 distinct values = ceil(log2 5000) = 13', int(np.ceil(np.log2(5000))), 13)
check('   2^12 = 4096 < 5000 <= 2^13 = 8192', (2 ** 12 < 5000 <= 2 ** 13), True)
check('n-bit unsigned range is 0 .. 2^n - 1: n = 12', 2 ** 12 - 1, 4095)

# ================================================================================ 2. signed representations (exhaustive for 4 and 8 bits)
for n in (4, 8):
    pats = [format(u, f'0{n}b') for u in range(1 << n)]
    vals_sm = [L.from_sign_magnitude(p) for p in pats]
    vals_1c = [L.from_ones_complement(p) for p in pats]
    vals_2c = [L.from_twos_complement(p) for p in pats]
    check(f'{n}-bit sign-magnitude range', (min(vals_sm), max(vals_sm)), (-(2 ** (n - 1) - 1), 2 ** (n - 1) - 1))
    check(f'{n}-bit 1\'s complement range', (min(vals_1c), max(vals_1c)), (-(2 ** (n - 1) - 1), 2 ** (n - 1) - 1))
    check(f'{n}-bit 2\'s complement range', (min(vals_2c), max(vals_2c)), (-(2 ** (n - 1)), 2 ** (n - 1) - 1))
    check(f'{n}-bit sign-magnitude: number of zero patterns', vals_sm.count(0), 2)
    check(f'{n}-bit 1\'s complement: number of zero patterns', vals_1c.count(0), 2)
    check(f'{n}-bit 2\'s complement: number of zero patterns', vals_2c.count(0), 1)
    check(f'{n}-bit sign-magnitude: distinct values', len(set(vals_sm)), 2 ** n - 1)
    check(f'{n}-bit 1\'s complement: distinct values', len(set(vals_1c)), 2 ** n - 1)
    check(f'{n}-bit 2\'s complement: distinct values', len(set(vals_2c)), 2 ** n)
check('Q7: 8-bit sign-magnitude has 255 distinct values (two zero patterns)', len({L.from_sign_magnitude(format(u, '08b')) for u in range(256)}), 255)
# table of the 16 four-bit patterns
print('      pattern  unsigned  sign-mag  1\'s comp  2\'s comp  excess-8')
for u in range(16):
    p = format(u, '04b')
    print(f'      {p}     {u:>6}   {L.from_sign_magnitude(p):>6}   {L.from_ones_complement(p):>6}   {L.from_twos_complement(p):>6}   {u - 8:>6}')
check('4-bit pattern 1100: sign-magnitude -4', L.from_sign_magnitude('1100'), -4)
check('4-bit pattern 1100: 1\'s complement -3', L.from_ones_complement('1100'), -3)
check('4-bit pattern 1100: 2\'s complement -4', L.from_twos_complement('1100'), -4)
# negation rules
for n in (4, 8):
    for v in range(-(1 << (n - 1)) + 1, 1 << (n - 1)):
        b = L.twos_complement(v, n)
        inv_plus_1 = L.to_bits(int(''.join('1' if c == '0' else '0' for c in b), 2) + 1, n)
        assert inv_plus_1 == L.twos_complement(-v, n)
print('ok  2\'s complement negation = invert all bits and add 1 (all 4-bit and 8-bit values except the most negative)')
check('the most negative 8-bit number has no positive counterpart: -(-128) wraps to -128', L.from_twos_complement(L.to_bits(-(-128), 8)), -128)
check('Q6: 8-bit 2\'s complement of -37 = 11011011', L.twos_complement(-37, 8), '11011011')
check('   37 = 00100101, invert 11011010, add 1 = 11011011', L.to_bits(int('11011010', 2) + 1, 8), '11011011')
check('excess-8 pattern 0101 represents 5 - 8 = -3', int('0101', 2) - 8, -3)
# range needed for -300 .. +300 (Q10)
need = next(n for n in range(1, 40) if -(1 << (n - 1)) <= -300 and 300 <= (1 << (n - 1)) - 1)
check('Q10: bits for -300..+300 in 2\'s complement', need, 10)
check('   9 bits give only -256..255', (-(1 << 8), (1 << 8) - 1), (-256, 255))
# sign extension (Q9)
for u in range(32):
    b5 = format(u, '05b')
    b8 = b5[0] * 3 + b5
    assert L.from_twos_complement(b5) == L.from_twos_complement(b8)
print('ok  sign extension keeps the value for every 5-bit pattern')
check('Q9: 10110 (-10) sign-extended to 8 bits = 11110110 = 0xF6', hex(int('1' * 3 + '10110', 2)).upper(), '0XF6')
check('   value of 10110 as 5-bit 2\'s complement', L.from_twos_complement('10110'), -10)

# ================================================================================ 3. complements and complement arithmetic
check('2026 Q45: 10\'s complement of 47 (2 digits) = 53', L.radix_complement(47, 10, 2), 53)
check('   9\'s complement of 47 = 52 (and 10\'s = 9\'s + 1)', L.diminished_radix_complement(47, 10, 2) + 1, 53)
check('Q12: 10\'s complement of the 4-digit number 0450 = 9550', L.radix_complement(450, 10, 4), 9550)
check('   9\'s complement of 0450 = 9549', L.diminished_radix_complement(450, 10, 4), 9549)
check('subtraction by 10\'s complement: 72532 - 3250 = 72532 + 96750 - 100000', (72532 + L.radix_complement(3250, 10, 5)) % 100000, 69282)
check('   the carry out signals a non-negative result', (72532 + L.radix_complement(3250, 10, 5)) >= 100000, True)
check('   3250 - 72532: no carry, result is the 10\'s complement of the magnitude', (3250 + L.radix_complement(72532, 10, 5)) % 100000, L.radix_complement(69282, 10, 5))
# Q13: 4-bit 1's complement addition with end-around carry
a, b = '0111', '1100'
s, c, _ = L.add_flags(a, b)
check('Q13: 0111 + 1100 (+7 + (-3)) gives sum 0011 with carry 1', (s, c), ('0011', 1))
s2, c2, _ = L.add_flags(s, '0000', cin=c)
check('   end-around carry: 0011 + 1 = 0100 (+4)', (s2, L.from_ones_complement(s2)), ('0100', 4))
# end-around carry works for every pair of 4-bit 1's complement numbers
bad = 0
for x, y in itertools.product(range(-7, 8), repeat=2):
    if not -7 <= x + y <= 7:
        continue
    s, c, _ = L.add_flags(L.ones_complement(x, 4), L.ones_complement(y, 4))
    s, c2, _ = L.add_flags(s, '0000', cin=c)
    if L.from_ones_complement(s) != x + y and not (x + y == 0):
        bad += 1
check('1\'s complement addition with end-around carry is right for all 4-bit pairs (non-overflowing)', bad, 0)
# overflow rule, exhaustively for 8-bit 2's complement addition
mism = 0
for x in range(256):
    for y in range(256):
        a, b = format(x, '08b'), format(y, '08b')
        s, cout, ovf = L.add_flags(a, b)
        true_sum = L.from_twos_complement(a) + L.from_twos_complement(b)
        true_ovf = int(not -128 <= true_sum <= 127)
        cin_msb = ((x & 0x7F) + (y & 0x7F)) >> 7
        if ovf != true_ovf or ovf != (cin_msb ^ cout):
            mism += 1
check('overflow = (sign rule) = (true sum out of range) = (carry into MSB XOR carry out of MSB), all 65536 pairs', mism, 0)
s, cout, ovf = L.add_flags('01101001', '01011100')
check('Q11: 01101001 (105) + 01011100 (92): sum bits', s, '11000101')
check('   signed overflow flag', ovf, 1); check('   carry out of the MSB', cout, 0)
check('   the stored result read as 2\'s complement is -59 (wrong, because 197 > 127)', L.from_twos_complement(s), -59)
check('unsigned addition is flagged by the carry out, signed by the overflow: 0xFF + 0x01', L.add_flags('11111111', '00000001'), ('00000000', 1, 0))
check('   0x7F + 0x01 overflows as signed but has no carry out', L.add_flags('01111111', '00000001'), ('10000000', 0, 1))
# 2020 Q38
P, Q, R = L.from_sign_magnitude('1100'), L.from_ones_complement('1100'), L.from_twos_complement('1100')
check('2020 Q38: P, Q, R = -4, -3, -4', (P, Q, R), (-4, -3, -4))
check('2020 Q38 [key A]: 6-bit 2\'s complement of P + Q + R = -11', L.twos_complement(P + Q + R, 6), '110101')
for lab, opt in (('A', '110101'), ('B', '110010'), ('C', '111101'), ('D', '111001')):
    print(f'      option ({lab}) {opt} = {L.from_twos_complement(opt)}')
# 2021 Q11
sols = [(x, y) for x in range(6, 17) for y in range(4, 17) if int('1235', x) == int('3033', y)]
check('2021 Q11: (1235)x = (3033)y has the single solution (x, y) = (8, 6)', sols, [(8, 6)])
check('   value 669 = (1235)8 = (3033)6', (int('1235', 8), int('3033', 6)), (669, 669))
for lab, (x, y) in (('A', (7, 5)), ('B', (8, 6)), ('C', (6, 4)), ('D', (9, 7))):
    try:
        ok = int('1235', x) == int('3033', y)
    except ValueError:
        ok = False
    print(f'      option ({lab}) x = {x}, y = {y}: {ok}')

# 2024 Q29 : x^2 - 12x + 37 = 0 in base r has x = 8 as a solution; the numerals 12 and 37 are read in base r
def numeral(digits, r):
    """Value of a digit list read in base r (int() stops at base 36, so do it by hand)."""
    v = 0
    for d in digits:
        assert d < r, 'digit out of range for the base'
        v = v * r + d
    return v

rs = [r for r in range(9, 200) if 8 * 8 - numeral([1, 2], r) * 8 + numeral([3, 7], r) == 0]
check('2024 Q29 [key 11]: the only base r (9 to 199) in which x = 8 solves x^2 - 12x + 37 = 0 (numerals 12 and 37 read in base r)', rs, [11])
check('   in base 11 the numerals are 12 -> 13 and 37 -> 40, and the roots of x^2 - 13x + 40 are 5 and 8',
      (numeral([1, 2], 11), numeral([3, 7], 11), [x for x in range(0, 40) if x * x - 13 * x + 40 == 0]), (13, 40, [5, 8]))
check('   Vieta: roots 8 and s give 8 + s = r + 2 and 8 s = 3r + 7, so s = r - 6 and 5r = 55', [(r, r - 6) for r in range(9, 200) if 8 * (r - 6) == 3 * r + 7], [(11, 5)])
check('   read as a decimal equation (r = 10) the same polynomial gives 64 - 96 + 37 = 5, not 0', 8 * 8 - 12 * 8 + 37, 5)
print('      value of x^2 - 12x + 37 at x = 8 for r = 9, 10, 11, 12, 13:', [8 * 8 - numeral([1, 2], r) * 8 + numeral([3, 7], r) for r in (9, 10, 11, 12, 13)])

# ================================================================================ 4. codes
# BCD addition with the +6 correction, exhaustive over two-digit BCD operands
bad = 0
for x in range(100):
    for y in range(100):
        bx, by = L.bcd_encode(x, 2), L.bcd_encode(y, 2)
        carry, digits = 0, ''
        for i in (1, 0):
            dx, dy = int(bx[4 * i:4 * i + 4], 2), int(by[4 * i:4 * i + 4], 2)
            t = dx + dy + carry
            if t > 9:
                t += 6
            carry = t >> 4
            digits = format(t & 15, '04b') + digits
        res = ('0001' if carry else '') + digits
        if L.bcd_decode(res.zfill(12)) != x + y:
            bad += 1
check('BCD addition with +6 correction when the digit sum exceeds 9 (all 10000 two-digit pairs)', bad, 0)
check('Q14: 7 + 5 in BCD: binary sum 1100 is invalid, add 0110 -> 0001 0010', (format(7 + 5, '04b'), format(7 + 5 + 6, '08b').zfill(8)), ('1100', '00010010'))
check('   BCD of 12', L.bcd_encode(12), '00010010')
check('BCD of 47', L.bcd_encode(47), '01000111')
# excess-3, 2421 and 8421: which are self-complementing (9's complement = bit complement)?
codes = {'8421': [format(d, '04b') for d in range(10)],
         'excess-3': [format(d + 3, '04b') for d in range(10)],
         '2421': ['0000', '0001', '0010', '0011', '0100', '1011', '1100', '1101', '1110', '1111']}
comp = lambda b: ''.join('1' if c == '0' else '0' for c in b)
for nm, cs in codes.items():
    sc = all(comp(cs[d]) == cs[9 - d] for d in range(10))
    print(f'      {nm}: self-complementing = {sc}')
    check(f'{nm} self-complementing', sc, nm != '8421')
check('excess-3 of 6 is 1001', codes['excess-3'][6], '1001')
check('excess-3 of 47', ''.join(codes['excess-3'][int(d)] for d in '47'), '01111010')
check('8421 uses 10 of the 16 patterns; 6 are invalid', 16 - 10, 6)
# Gray code
for n in (3, 4, 8):
    g = [L.gray_encode(i) for i in range(1 << n)]
    adj = all(bin(g[i] ^ g[(i + 1) % (1 << n)]).count('1') == 1 for i in range(1 << n))
    assert adj and len(set(g)) == 1 << n and all(L.gray_decode(L.gray_encode(i)) == i for i in range(1 << n))
    assert all((L.gray_encode(i) >> (n - 1)) == (i >> (n - 1)) for i in range(1 << n))
print('ok  Gray code: 1-bit steps (cyclic, including 2^n - 1 -> 0), bijection, MSB equal to the binary MSB, decode(encode(i)) = i  (n = 3, 4, 8)')
check('Q16: Gray code of 11 = 1011 xor 0101 = 1110 = 14', L.gray_encode(11), 14)
check('   4-bit Gray sequence', [format(L.gray_encode(i), '04b') for i in range(16)], ['0000', '0001', '0011', '0010', '0110', '0111', '0101', '0100', '1100', '1101', '1111', '1110', '1010', '1011', '1001', '1000'])
check('   Gray(2^n - 1) = 100...0, one bit away from Gray(0) = 0', (format(L.gray_encode(15), '04b'), bin(L.gray_encode(15) ^ L.gray_encode(0)).count('1')), ('1000', 1))
check('Gray -> binary by prefix XOR: 1110 -> 1011', ''.join(str(int(c)) for c in itertools.accumulate((int(x) for x in '1110'), lambda a, b: a ^ b)), '1011')
gray_words = [[int(c) for c in format(L.gray_encode(i), '04b')] for i in range(16)]
weighted = [w for w in itertools.product(range(-16, 17), repeat=4) if all(sum(b * x for b, x in zip(gray_words[i], w)) == i for i in range(16))]
check('Gray code is not a weighted code: no integer weights in -16..16 reproduce the decimal values 0..15', weighted, [])
bin_words = [[int(c) for c in format(i, '04b')] for i in range(16)]
check('   (the control: binary is weighted, with weights 8, 4, 2, 1)', [w for w in itertools.product(range(-16, 17), repeat=4) if all(sum(b * x for b, x in zip(bin_words[i], w)) == i for i in range(16))], [(8, 4, 2, 1)])
# parity
def parity_bit(word, even=True):
    p = word.count('1') % 2
    return p if even else 1 - p
check('even parity bit for 1011001 is 0 (four ones)', parity_bit('1011001'), 0); check('odd parity bit for 1011001 is 1', parity_bit('1011001', even=False), 1)
w = '1011001' + str(parity_bit('1011001'))
flip = lambda s, i: s[:i] + ('1' if s[i] == '0' else '0') + s[i + 1:]
check('single-bit errors always change the parity (detected), all 8 positions', all(flip(w, i).count('1') % 2 == 1 for i in range(8)), True)
check('double-bit errors never change the parity (undetected)', all(flip(flip(w, i), j).count('1') % 2 == 0 for i in range(8) for j in range(i + 1, 8)), True)

# ================================================================================ 5. IEEE-754
check('Q19: -6.625 in single precision', hex(int(L.f32_bits(-6.625), 2)).upper(), '0XC0D40000')
check('   sign, exponent, fraction fields', (L.f32_bits(-6.625)[0], L.f32_bits(-6.625)[1:9], L.f32_bits(-6.625)[9:]), ('1', '10000001', '10101000000000000000000'))
check('   6.625 = 110.101 = 1.10101 x 2^2: biased exponent 127 + 2', 127 + 2, 129)
check('Q18: 0x40A00000 is 5.0', L.f32_from_bits(format(0x40A00000, '032b')), 5.0)
check('   fields: sign 0, exponent 10000001 (129), fraction 0100...0 -> 1.25 x 2^2', (format(0x40A00000, '032b')[0], int(format(0x40A00000, '032b')[1:9], 2), int(format(0x40A00000, '032b')[9:], 2) / 2 ** 23), ('0', 129, 0.25))
check('1.0 in single precision is 0x3F800000', hex(int(L.f32_bits(1.0), 2)).upper(), '0X3F800000')
check('0.1 in single precision is 0x3DCCCCCD (rounded)', hex(int(L.f32_bits(0.1), 2)).upper(), '0X3DCCCCCD')
check('-0.15625 = -1.25 x 2^-3 in single precision', hex(int(L.f32_bits(-0.15625), 2)).upper(), '0XBE200000')
check('single precision: smallest positive normal number = 2^-126', float(np.finfo(np.float32).tiny), 2.0 ** -126)
check('single precision: largest finite number = (2 - 2^-23) 2^127 = 3.4028235e38', float(np.finfo(np.float32).max), (2 - 2.0 ** -23) * 2.0 ** 127)
check('single precision: spacing just above 1.0 is 2^-23 (machine epsilon)', float(np.spacing(np.float32(1.0))), 2.0 ** -23)
check('Q20: k = 23', int(-np.log2(float(np.spacing(np.float32(1.0))))), 23)
check('double precision: spacing just above 1.0 is 2^-52', float(np.spacing(np.float64(1.0))), 2.0 ** -52)
check('single precision: smallest positive subnormal = 2^-149', float(np.nextafter(np.float32(0), np.float32(1))), 2.0 ** -149)
check('number of single-precision numbers in [1, 2) = 2^23', 2 ** 23, 8388608)
check('count them: bit patterns from 0x3F800000 up to (not including) 0x40000000', 0x40000000 - 0x3F800000, 2 ** 23)
check('single precision spacing in [2, 4) is 2^-22 (the spacing doubles with every power of two)', float(np.spacing(np.float32(2.0))), 2.0 ** -22)
check('2^24 + 1 is not representable in single precision (24 significant bits)', float(np.float32(2 ** 24) + np.float32(1)), 2.0 ** 24)
check('0.1 + 0.2 != 0.3 in double precision', 0.1 + 0.2 == 0.3, False)
check('exponent field range of normal numbers: 1 .. 254 -> unbiased -126 .. +127', (1 - 127, 254 - 127), (-126, 127))
check('all-ones exponent: infinity (fraction 0) / NaN (fraction != 0)', (np.isinf(L.f32_from_bits('0' + '1' * 8 + '0' * 23)), np.isnan(L.f32_from_bits('0' + '1' * 8 + '1' + '0' * 22))), (True, True))
check('number of single-precision NaN bit patterns: 2 (sign) x (2^23 - 1) fractions', 2 * (2 ** 23 - 1), 16777214)
check('double precision fields 1 + 11 + 52 = 64, bias 1023', (1 + 11 + 52, 2 ** 10 - 1), (64, 1023))
check('1.5 in double precision is 0x3FF8000000000000', hex(int(L.f64_bits(1.5), 2)).upper(), '0X3FF8000000000000')
# floating-point addition by alignment: 1.5 x 2^3 + 1.25 x 2^1  = 12 + 2.5 = 14.5
check('FP addition: shift the smaller number right by the exponent difference: 12 + 2.5 = 14.5', float(np.float32(12) + np.float32(2.5)), 14.5)
check('   14.5 = 1.8125 x 2^3: biased exponent 130, fraction .1101', (L.f32_bits(14.5)[1:9], L.f32_bits(14.5)[9:13]), ('10000010', '1101'))
# fixed point (Q format) used in the practice problems
check('fixed point with 4 integer and 4 fraction bits (unsigned): resolution 1/16 = 0.0625, max 15.9375', (1 / 16, 15 + 15 / 16), (0.0625, 15.9375))
check('fixed point 1 sign + 3 integer + 4 fraction bits (2\'s complement): range -8 .. 7.9375', (-8, 7 + 15 / 16), (-8, 7.9375))

# ================================================================================ 6. checks quoted in the note (sections 1, 2.2, 3, 5.3) and the practice problems
check('347 = 101011011 in binary', L.to_base(347, 2), '101011011')
check('zero-extending the 5-bit pattern 10110 to 8 bits would give +22, not -10', int('000' + '10110', 2), 22)
check('P1 (a): 347.625 = 101011011.101', L.to_base(347, 2) + '.' + L.frac_to_base(0.625, 2, 3), '101011011.101')
check('   in hex 15B.A', L.to_base(347, 16) + '.' + L.frac_to_base(0.625, 16, 1), '15B.A')
check('P1 (b): (3A.8C)16 = 111010.10001100 in binary', format(0x3A, 'b') + '.' + format(0x8C, '08b'), '111010.10001100')
check('   = 58.546875', L.from_base('3A.8C', 16), 58.546875)
check('P2: 5 x 5 = 31 in base x -> x = 8', [x for x in range(6, 17) if 25 == 3 * x + 1], [8])
check('P3: -45 in sign-magnitude (8 bits)', L.sign_magnitude(-45, 8), '10101101')
check("P3: -45 in 1's complement (8 bits)", L.ones_complement(-45, 8), '11010010')
check("P3: -45 in 2's complement (8 bits) and its hex value", (L.twos_complement(-45, 8), hex(int(L.twos_complement(-45, 8), 2)).upper()), ('11010011', '0XD3'))
check("P3: 12-bit 2's complement range", (-(1 << 11), (1 << 11) - 1), (-2048, 2047))
s4, c4, v4 = L.add_flags('10011100', '10110101')
check('P4: 0x9C = -100, 0xB5 = -75', (L.from_twos_complement('10011100'), L.from_twos_complement('10110101')), (-100, -75))
check('P4: stored result 0x51 = +81', (hex(int(s4, 2)).upper(), L.from_twos_complement(s4)), ('0X51', 81))
check('P4: carry out 1 and overflow 1', (c4, v4), (1, 1))
check('P4: true sum -175 is outside -128..127', (-100 + -75, not -128 <= -175 <= 127), (-175, True))
# P5
d_units = 0b1000 + 0b0111
check('P5 (a): units digit 8 + 7 = 15 > 9: 1111 + 0110 = 1 0101', (format(d_units, '04b'), format(d_units + 6, '05b')), ('1111', '10101'))
d_tens = 5 + 4 + 1
check('   tens digit 5 + 4 + 1 = 10 > 9: 1010 + 0110 = 1 0000', (format(d_tens, '04b'), format(d_tens + 6, '05b')), ('1010', '10000'))
check('   result 0001 0000 0101 = 105', L.bcd_decode('000100000101'), 105)
check('P5 (b): excess-3 code of 85', ''.join(format(int(d) + 3, '04b') for d in '85'), '10111000')
check('P5 (c): Gray code of 13', format(L.gray_encode(13), '04b'), '1011')
# P6
check('P6 (a): 0.15625 in single precision', hex(int(L.f32_bits(0.15625), 2)).upper(), '0X3E200000')
check('P6 (b): 0xC1480000 = -12.5', L.f32_from_bits(format(0xC1480000, '032b')), -12.5)
check('P6 (b): fields: exponent 130, fraction .1001', (int(format(0xC1480000, '032b')[1:9], 2), format(0xC1480000, '032b')[9:13]), (130, '1001'))
check('P6 (c): single-precision numbers in [4, 8): bit patterns 0x40800000 .. 0x40FFFFFF', 0x41000000 - 0x40800000, 2 ** 23)
# ASCII
check("ASCII '0'..'9' = 30h..39h", (ord('0'), ord('9')), (0x30, 0x39)); check("ASCII 'A'..'Z' = 41h..5Ah", (ord('A'), ord('Z')), (0x41, 0x5A))
check("ASCII 'a' = 'A' + 20h = 61h", (ord('a'), ord('A') + 0x20), (0x61, 0x61))
# complement statements of the note
check('10\'s complement of the 3-digit number 047 is 953', L.radix_complement(47, 10, 3), 953)
check('3250 - 72532 = 3250 + 27468 = 30718 (no carry)', (3250 + L.radix_complement(72532, 10, 5), 3250 + L.radix_complement(72532, 10, 5) < 100000), (30718, True))
check("2's complement value of 1100 as -8 + 4", -8 + 4, -4)

# distractors quoted in the solutions of Q19, Q15 and Q16
check('Q19 option (A) 0x40D40000 is +6.625 (sign bit missing)', L.f32_from_bits(format(0x40D40000, '032b')), 6.625)
check('Q19 option (C) 0xC1540000 is -13.25 (exponent one too large)', L.f32_from_bits(format(0xC1540000, '032b')), -13.25)
check('Q19 option (D) 0xC0A80000 is -5.25', L.f32_from_bits(format(0xC0A80000, '032b')), -5.25)
check('Q15: the complement of the 8421 code of 4 (0100) is 1011, which is not a valid BCD digit', int('1011', 2) > 9, True)
check('Q16: Gray(11) is the 12th entry of the 4-bit sequence', format(L.gray_encode(11), '04b'), '1110')
check('Q8 (D): 0111 + 0001 overflows with no carry out; 1111 + 0001 has a carry out but no overflow', (L.add_flags('0111', '0001')[1:], L.add_flags('1111', '0001')[1:]), ((0, 1), (1, 0)))
check('Q12: as a 3-digit number the 10\'s complement of 450 is 550', L.radix_complement(450, 10, 3), 550)
check('Q4 distractors: drop the units carry -> F5; decimal sum read as hex -> 261', (0xA + 0x5, 0xA7 + 0x5E), (15, 261))

print('\nall DE1 checks passed')
