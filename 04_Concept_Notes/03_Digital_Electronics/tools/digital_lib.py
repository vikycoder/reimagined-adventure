"""Helpers shared by the verify_deNN.py scripts of the Digital Electronics notes.

Sections: number representations, Boolean functions and the Quine-McCluskey minimiser, K-map layout.
(Later sections are added by the days that need them: gate-level timing, flip-flops, counters, FSMs, converters, memories.)
"""
import itertools
import struct

# ============================================================================================ number representations


def to_base(n, base, width=0):
    """Non-negative integer -> digit string in `base` (2..36), padded with zeros to `width`."""
    digs = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    if n == 0:
        s = '0'
    else:
        s = ''
        while n:
            s = digs[n % base] + s
            n //= base
    return s.zfill(width)


def from_base(s, base):
    """Digit string (optionally with a fractional part after '.') -> float/int value."""
    s = s.strip().upper()
    if '.' in s:
        ip, fp = s.split('.')
    else:
        ip, fp = s, ''
    v = int(ip, base) if ip else 0
    for k, ch in enumerate(fp, 1):
        v += int(ch, base) / base ** k
    return v


def frac_to_base(x, base, digits):
    """Fraction 0 <= x < 1 -> first `digits` base-`base` digits (repeated multiplication)."""
    out = ''
    for _ in range(digits):
        x *= base
        d = int(x)
        out += '0123456789ABCDEF'[d]
        x -= d
    return out


def to_bits(u, bits):
    return format(u & ((1 << bits) - 1), f'0{bits}b')


def sign_magnitude(value, bits):
    s = 1 if value < 0 else 0
    assert abs(value) < (1 << (bits - 1))
    return str(s) + format(abs(value), f'0{bits - 1}b')


def ones_complement(value, bits):
    assert -(1 << (bits - 1)) < value < (1 << (bits - 1))
    return to_bits(value if value >= 0 else ~(-value), bits)


def twos_complement(value, bits):
    assert -(1 << (bits - 1)) <= value < (1 << (bits - 1)), 'out of range'
    return to_bits(value, bits)


def from_sign_magnitude(b):
    v = int(b[1:], 2)
    return -v if b[0] == '1' else v


def from_ones_complement(b):
    n = len(b)
    u = int(b, 2)
    return u if b[0] == '0' else -((~u) & ((1 << n) - 1))


def from_twos_complement(b):
    n = len(b)
    u = int(b, 2)
    return u - (1 << n) if b[0] == '1' else u


def add_flags(a_bits, b_bits, cin=0):
    """n-bit binary addition of two bit strings: (sum bits, carry out, signed overflow)."""
    n = len(a_bits)
    a, b = int(a_bits, 2), int(b_bits, 2)
    tot = a + b + cin
    s = format(tot & ((1 << n) - 1), f'0{n}b')
    cout = tot >> n
    ovf = int(a_bits[0] == b_bits[0] and s[0] != a_bits[0])
    return s, cout, ovf


def radix_complement(x, base, digits):
    """r's complement of x in `digits` digits (e.g. the 10's complement)."""
    return (base ** digits - x) % base ** digits


def diminished_radix_complement(x, base, digits):
    """(r-1)'s complement (e.g. the 9's or 1's complement)."""
    return base ** digits - 1 - x


def f32_bits(x):
    return format(struct.unpack('>I', struct.pack('>f', x))[0], '032b')


def f64_bits(x):
    return format(struct.unpack('>Q', struct.pack('>d', x))[0], '064b')


def f32_from_bits(b):
    return struct.unpack('>f', struct.pack('>I', int(b, 2)))[0]


def f64_from_bits(b):
    return struct.unpack('>d', struct.pack('>Q', int(b, 2)))[0]


def gray_encode(n):
    return n ^ (n >> 1)


def gray_decode(g):
    n = 0
    while g:
        n ^= g
        g >>= 1
    return n


def bcd_encode(n, digits=None):
    s = ''.join(format(int(d), '04b') for d in str(n))
    return s.zfill(4 * digits) if digits else s


def bcd_decode(b):
    assert len(b) % 4 == 0
    return int(''.join(str(int(b[i:i + 4], 2)) for i in range(0, len(b), 4)))


# ============================================================================================ Boolean functions
def minterms_of(f, n):
    """Minterm numbers m (variable 0 = MSB) for which f(*bits) == 1."""
    return [m for m in range(1 << n) if f(*[(m >> (n - 1 - i)) & 1 for i in range(n)])]


def truth_table(f, n):
    return [int(bool(f(*[(m >> (n - 1 - i) ) & 1 for i in range(n)]))) for m in range(1 << n)]


def _combine(a, b):
    diff = [i for i in range(len(a)) if a[i] != b[i]]
    if len(diff) == 1 and a[diff[0]] != '-' and b[diff[0]] != '-':
        i = diff[0]
        return a[:i] + '-' + a[i + 1:]
    return None


def prime_implicants(minterms, dontcares, n):
    """All prime implicants (strings over 0/1/-, MSB first) by the Quine-McCluskey tabulation."""
    current = {format(m, f'0{n}b') for m in set(minterms) | set(dontcares)}
    primes = set()
    while current:
        nxt, used = set(), set()
        cl = sorted(current)
        for i in range(len(cl)):
            for j in range(i + 1, len(cl)):
                c = _combine(cl[i], cl[j])
                if c:
                    nxt.add(c)
                    used.add(cl[i])
                    used.add(cl[j])
        primes |= current - used
        current = nxt
    return sorted(primes)


def covers(imp, m, n):
    bits = format(m, f'0{n}b')
    return all(i == '-' or i == b for i, b in zip(imp, bits))


def literals(imp):
    return sum(ch != '-' for ch in imp)


def minimise(minterms, dontcares=(), n=None):
    """Quine-McCluskey + exhaustive cover search.

    Returns dict(primes, essential, covers) where `covers` lists *all* minimum covers (fewest terms, then fewest literals)
    as frozensets of implicant strings.  A function that is constant 0 has the single empty cover.
    """
    minterms = sorted(set(minterms))
    if n is None:
        n = max(list(minterms) + list(dontcares) + [1]).bit_length()
    primes = prime_implicants(minterms, dontcares, n)
    cover_of = {m: [p for p in primes if covers(p, m, n)] for m in minterms}
    essential = sorted({ps[0] for m, ps in cover_of.items() if len(ps) == 1})
    remaining = [m for m in minterms if not any(covers(p, m, n) for p in essential)]
    others = [p for p in primes if p not in essential]
    best = None
    found = []
    if not remaining:
        found = [frozenset(essential)]
    else:
        for k in range(1, len(others) + 1):
            for combo in itertools.combinations(others, k):
                if all(any(covers(p, m, n) for p in combo) for m in remaining):
                    found.append(frozenset(essential) | frozenset(combo))
            if found:
                break
    if found:
        best = min(sum(literals(p) for p in c) for c in found)
        found = [c for c in found if sum(literals(p) for p in c) == best]
    return {'primes': primes, 'essential': essential, 'covers': found, 'n': n}


def imp_to_expr(imp, names, complement='\''):
    """'1-0-' with names 'ABCD' -> "AC'" ; the all-dash implicant is '1'."""
    out = ''.join(nm + (complement if ch == '0' else '') for ch, nm in zip(imp, names) if ch != '-')
    return out or '1'


def sop_expr(cover, names):
    return ' + '.join(sorted(imp_to_expr(p, names) for p in cover)) if cover else '0'


def eval_cover(cover, bits):
    return int(any(all(i == '-' or int(i) == b for i, b in zip(imp, bits)) for imp in cover))


def cover_minterms(cover, n):
    return sorted(m for m in range(1 << n) if any(covers(p, m, n) for p in cover))


def gray_order(k):
    """Gray-code order of k bits (the row/column order of a Karnaugh map)."""
    return [gray_encode(i) for i in range(1 << k)]
