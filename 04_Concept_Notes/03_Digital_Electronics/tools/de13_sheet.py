"""The master formula sheet of Day 13.

Every line of it is copied word for word from the 'One-page formula sheet' of one of the twelve day notes: SELECT says which lines (counted from 0
inside the code block of that sheet).  Nothing is retyped, so a formula cannot change on the way; verify_de13.py rebuilds the sheet from the day notes
and compares it with the code blocks of DE13_Digital_Revision.md.
"""
import glob
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NOTES = os.path.join(HERE, '..')

TITLES = {1: 'Number systems and codes', 2: 'Boolean algebra and gates', 3: 'Karnaugh maps', 4: 'Static CMOS logic', 5: 'Arithmetic circuits',
          6: 'Multiplexers, decoders, encoders', 7: 'Latches and flip-flops', 8: 'Timing analysis', 9: 'Counters and shift registers',
          10: 'Finite state machines', 11: 'Data converters', 12: 'Memories and computer organization'}
LETTER = {d: 'ABCDEFGHIJKL'[d - 1] for d in range(1, 13)}

SELECT = {
    1: [0, 2, 3, 4, 5, 7, 8, 9, 10, 12],
    2: [0, 2, 3, 4, 5, 6, 7, 8, 9, 10],
    3: [0, 2, 4, 5, 6, 7, 8, 11, 13, 14],
    4: [0, 2, 3, 4, 6, 7, 9, 10, 12, 14, 15, 18, 19],
    5: [0, 2, 3, 4, 6, 10, 11, 13, 15, 16],
    6: [0, 1, 2, 3, 4, 6, 9, 10, 16, 18, 21],
    7: [0, 2, 4, 5, 6, 9, 10, 11, 12, 14, 16, 17, 20],
    8: [0, 2, 3, 4, 6, 7, 8, 9, 10, 11, 12],
    9: [0, 1, 4, 5, 6, 7, 8, 12, 13, 15, 16, 17],
    10: [0, 3, 4, 5, 6, 7, 8, 12, 13, 15, 16, 17],
    11: [0, 3, 4, 5, 6, 7, 11, 13, 14, 15, 16, 17],
    12: [0, 1, 3, 4, 5, 12, 13, 14, 15, 17, 18, 22, 23, 24, 25],
}


def day_file(n):
    return [x for x in sorted(glob.glob(os.path.join(NOTES, f'DE{n:02d}_*.md'))) if 'Conceptual' not in x and 'Mock' not in x][0]


def sheet_lines(n):
    """The lines of the formula-sheet code block of day n."""
    t = open(day_file(n), encoding='utf-8').read()
    m = re.search(r'^## \d+\. One-page formula sheet \(copy this\)\n\n```\n(.*?)\n```', t, flags=re.S | re.M)
    return m.group(1).split('\n')


def row_starts(lines):
    """index of the first line of the row that each line belongs to"""
    start, out = 0, []
    for i, l in enumerate(lines):
        if l and not l.startswith(' '):
            start = i
        out.append(start)
    return out


def master():
    """{day: [selected lines]}; a continuation line is allowed only if the first line of its row is selected too."""
    res = {}
    for d, sel in SELECT.items():
        lines = sheet_lines(d)
        starts = row_starts(lines)
        assert sel == sorted(set(sel)) and all(0 <= i < len(lines) for i in sel), d
        for i in sel:
            assert starts[i] in sel, (d, i, 'continuation line without the first line of its row')
        res[d] = [lines[i] for i in sel]
    return res


def block(d):
    return '\n'.join(master()[d])


if __name__ == '__main__':
    tot = 0
    for d, ls in master().items():
        print(f'### {LETTER[d]}. {TITLES[d]} (Day {d})   [{len(ls)} lines]')
        for l in ls:
            print('   ', l)
        tot += len(ls)
    print('total lines', tot)
