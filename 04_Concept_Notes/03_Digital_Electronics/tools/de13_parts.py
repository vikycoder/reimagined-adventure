"""The generated parts of DE13_Digital_Revision.md: the map of the 54 questions (from build_de_pyq_map.py), the cold re-solve list, the table of the five
communications questions, and the master formula sheet (from de13_sheet.py).  The note is written around these parts; verify_de13.py rebuilds each part
and checks that the note contains it word for word.
"""
import build_de_pyq_map as M
import de13_data as D
import de13_sheet as S

# the cold re-solve list: (year, question, the skill it tests).  Marks, day and section come from the data.
COLD = [
    (2021, 11, 'an equation in two unknown bases: expand, solve, check the digits'),
    (2024, 19, 'the essential prime implicants of a 4-variable map'),
    (2019, 40, 'threshold drops along chains of pass nMOS devices (a degraded level on a gate)'),
    (2022, 20, 'the steady state of an nMOS and a pMOS charging capacitors'),
    (2020, 10, 'a 4:1 multiplexer with wired data inputs'),
    (2022, 43, 'a JK flip-flop on a counter bit: frequency and duty cycle'),
    (2020, 50, 'maximum clock frequency of a two-flip-flop circuit'),
    (2021, 31, 'the longest true path: a false path'),
    (2019, 25, 'the frequency of Q2 in a two-flip-flop ring'),
    (2023, 63, 'the frequency of Q2 in a two-flip-flop circuit (two answers accepted)'),
    (2020, 39, 'which sequence an overlapping detector recognises'),
    (2023, 31, 'the resolution that gives a stated SNR'),
    (2024, 46, 'ENOB from a measured SINAD'),
    (2026, 42, 'the last address of a memory block (hexadecimal)'),
]


def _rows():
    return {(r[0], r[1]): r for r in D.PYQ}


def map_parts():
    """(year table, topic table, type table, the per-day tables) as the builder writes them"""
    md = M.markdown()
    i = md.index('### Day 1')
    head, days = md[:i].rstrip('\n'), md[i:].rstrip('\n')
    year, topic, typ = head.split('\n\n')
    return year, topic, typ, days


def cold_rows():
    rows = _rows()
    out = []
    for y, q, skill in COLD:
        r = rows[(y, q)]
        out.append((y, q, r[3], skill, r[5], r[6]))
    return out


def cold_table():
    lines = ['| # | Question | Marks | Skill | Solved in |', '|---|---|---|---|---|']
    for n, (y, q, marks, skill, day, sec) in enumerate(cold_rows(), start=1):
        lines.append(f'| {n} | {y} Q{q} | {marks} | {skill} | [Day {day} {sec}]({D.DAYS[day][0]}) |')
    return '\n'.join(lines)


def adjacent_table():
    lines = ['| Question | Marks | Official answer | What it asks | Where it is taught |', '|---|---|---|---|---|']
    for y, q, marks, desc, key in D.ADJACENT:
        lines.append(f'| {y} Q{q} | {marks} | {key} | {desc} | [Day 11 §12.9]({D.DAYS[11][0]}) |')
    return '\n'.join(lines)


def sheet_fenced(d):
    return '```\n' + S.block(d) + '\n```'


if __name__ == '__main__':
    y, t, ty, days = map_parts()
    print(y, '\n', t, '\n', ty, '\n', days[:300], '\n...\n')
    print(cold_table())
    print(sum(r[2] for r in cold_rows()), 'marks', len(COLD), 'questions')
    print()
    print(adjacent_table())
