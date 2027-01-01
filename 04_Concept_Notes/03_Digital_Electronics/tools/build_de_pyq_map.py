"""Builds the digital past-year-question map (GATE EC 2019-2026) for DE13_Digital_Revision.md and re-checks it.

    python3 build_de_pyq_map.py            prints the markdown tables (stdout) and the checks (stderr)

Data: de13_data.py (54 questions).  Checks, run by verify_de13.py as well:
  * type, marks and key of every question with a text-layer key (2020 and 2022-2026: 41 questions) against the official
    answer-key PDFs in 02_Previous_Year_Papers/ (read with pdftotext);
  * marks of the 13 questions of 2019 and 2021, whose keys are scanned pages, against the 55-question layout (Q1-Q25 one
    mark, Q26-Q55 two marks), which reproduces the 2020 key exactly;
  * every question is mentioned in the note of its day.
The 13 keys of 2019 and 2021 themselves were read from the page images by eye; nothing here can re-check them.
"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import de13_data as D  # noqa: E402

NOTES = os.path.abspath(os.path.join(HERE, '..'))
PAPERS = os.path.abspath(os.path.join(HERE, '..', '..', '..', '02_Previous_Year_Papers'))
TEXT_KEY_YEARS = (2020, 2022, 2023, 2024, 2025, 2026)
SCANNED_KEY_YEARS = (2019, 2021)


def official_keys(year):
    """{question number: (type, marks, key text)} from the text layer of the official answer key."""
    txt = subprocess.run(['pdftotext', '-layout', os.path.join(PAPERS, str(year), f'GATE{year}_EC_AnswerKey.pdf'), '-'],
                         capture_output=True, text=True).stdout
    out = {}
    for line in txt.splitlines():
        m = re.match(r'^\s*(\d+)\s+(\d+)\s+(MCQ|MSQ|NAT)\s+(\S+)\s+(.+?)\s+(\d)\s*$', line)
        if m:
            out[int(m.group(1))] = (m.group(3), int(m.group(6)), m.group(5).strip())
    return out


def normal_key(k):
    """Official key text -> the form used in de13_data.py (for example '14 to 14' -> '14', 'B,C' -> 'B, C')."""
    k = k.strip()
    if re.fullmatch(r'[A-D]([,;][A-D])*', k):
        return ', '.join(k.replace(';', ',').split(','))

    def one(part):
        m = re.fullmatch(r'([\d.]+)\s+to\s+([\d.]+)', part.strip())
        if not m:
            return part.strip()
        a, b = m.group(1), m.group(2)
        if float(a) == float(b):
            return str(float(a)).rstrip('0').rstrip('.') if '.' in a else str(int(a))
        return f'{a} to {b}'
    return ' or '.join(one(p) for p in re.split(r'\s+OR\s+', k))


def rows():
    return [dict(year=y, q=q, type=t, marks=m, key=k, day=d, sec=s, concept=c) for (y, q, t, m, k, d, s, c) in D.PYQ]


def checks():
    """Returns a list of (label, got, expected) triples for verify_de13.py."""
    out = []
    okeys = {y: official_keys(y) for y in TEXT_KEY_YEARS}
    text_rows = [r for r in rows() if r['year'] in TEXT_KEY_YEARS]
    bad = []
    for r in text_rows:
        o = okeys[r['year']].get(r['q'])
        if o is None or (o[0], o[1], normal_key(o[2])) != (r['type'], r['marks'], r['key']):
            bad.append((r['year'], r['q'], o, (r['type'], r['marks'], r['key'])))
    out.append((f'type, marks and key of the {len(text_rows)} questions of 2020 and 2022-2026 equal the official text-layer keys', bad, []))
    scanned = [r for r in rows() if r['year'] in SCANNED_KEY_YEARS]
    bad = [(r['year'], r['q']) for r in scanned if r['marks'] != (1 if r['q'] <= 25 else 2)]
    out.append((f'marks of the {len(scanned)} questions of 2019 and 2021 follow the 55-question layout (Q1-Q25 one mark, Q26-Q55 two)', bad, []))
    # the same layout rule reproduces the 2020 key exactly (it is what justifies using it for 2019 and 2021)
    k20 = okeys[2020]
    out.append(('the layout rule reproduces every mark of the 2020 key (55 questions)', [q for q, (t, m, k) in k20.items() if m != (1 if q <= 25 else 2)], []))
    # every question is mentioned in the note of its day
    missing = []
    for r in rows():
        txt = open(os.path.join(NOTES, D.DAYS[r['day']][0]), encoding='utf-8').read()
        if f"{r['year']} Q{r['q']}" not in txt:
            missing.append((r['year'], r['q'], r['day']))
    out.append(('every question is mentioned in the note of its day', missing, []))
    out.append(('no question appears twice', len(rows()) - len({(r['year'], r['q']) for r in rows()}), 0))
    return out


def by_year():
    res = {}
    for r in rows():
        res.setdefault(r['year'], []).append(r)
    return res


def markdown():
    rs = rows()
    tot_marks = sum(r['marks'] for r in rs)
    out = []
    out.append('| Year | Digital questions (number, marks) | Questions | Marks |')
    out.append('|---|---|---|---|')
    for y, lst in sorted(by_year().items()):
        lst = sorted(lst, key=lambda r: r['q'])
        out.append(f'| {y} | ' + ', '.join(f"Q{r['q']} ({r['marks']})" for r in lst) + f' | {len(lst)} | {sum(r["marks"] for r in lst)} |')
    out.append(f'| **Total** | | **{len(rs)}** | **{tot_marks}** |')
    out.append('')
    out.append('| Topic (day) | Questions | Marks | Share of the marks |')
    out.append('|---|---|---|---|')
    for d, (fn, name) in D.DAYS.items():
        sel = [r for r in rs if r['day'] == d]
        mk = sum(r['marks'] for r in sel)
        out.append(f'| {name} (Day {d}) | {len(sel)} | {mk} | {100 * mk / tot_marks:.0f} % |')
    out.append(f'| **Total** | **{len(rs)}** | **{tot_marks}** | 100 % |')
    out.append('')
    out.append('| Type | Questions | Marks |')
    out.append('|---|---|---|')
    for t in ('MCQ', 'NAT', 'MSQ'):
        sel = [r for r in rs if r['type'] == t]
        out.append(f'| {t} | {len(sel)} | {sum(r["marks"] for r in sel)} |')
    out.append('')
    for d, (fn, name) in D.DAYS.items():
        sel = sorted((r for r in rs if r['day'] == d), key=lambda r: (r['year'], r['q']))
        out.append(f'### Day {d}: {name}')
        out.append('')
        out.append('| Question | Marks | Official answer | Concept it tests | Solved in |')
        out.append('|---|---|---|---|---|')
        for r in sel:
            out.append(f"| {r['year']} Q{r['q']} ({r['type']}) | {r['marks']} | {r['key']} | {r['concept']} | [Day {d} {r['sec']}]({fn}) |")
        out.append('')
    return '\n'.join(out)


if __name__ == '__main__':
    sys.stdout.write(markdown() + '\n')
    for label, got, exp in checks():
        sys.stderr.write(('ok   ' if got == exp else 'FAIL ') + label + ('' if got == exp else f'   got {got!r}') + '\n')
