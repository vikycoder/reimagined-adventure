"""Regenerate Day13_Timed_Signals_PYQ_Set.md from the past-year tables of the Day 7-13 notes (the answers are copied, not retyped).
Run from anywhere:  python3 tools/make_timed_set_day13.py     (tools/verify_day13.py then re-checks the result independently)."""
import re, os, sys
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOTES = {7: ('Day07_Signals_and_System_Properties.md', 7), 8: ('Day08_Convolution_and_LTI_Systems.md', 7),
         9: ('Day09_Fourier_Series.md', 10), 10: ('Day10_Fourier_Transform_and_Sampling.md', 10),
         11: ('Day11_Laplace_Transform.md', 10), 12: ('Day12_Z_Transform_and_DTFT.md', 10),
         13: ('Day13_DFT_FFT_and_Filter_Design.md', 10)}
TOPIC = {7: 'Signal and system properties', 8: 'Convolution and LTI systems', 9: 'Fourier series', 10: 'Fourier transform and sampling',
         11: 'Laplace transform', 12: 'z-transform and DTFT', 13: 'DFT and FFT'}
# the set: (day, year, question, PDF page).  Pages of 2022-2026 are found from the text layer (verify_day13.py re-finds them);
# 2019-2021 are scanned papers: their pages were read from the OCR of the scan and checked by eye.
SET = [(7, 2019, 21, 14), (8, 2022, 33, 28), (8, 2025, 17, 16), (10, 2021, 4, 9), (10, 2026, 15, 15), (12, 2024, 24, 21), (13, 2021, 5, 10),
       (7, 2022, 46, 39), (7, 2026, 43, 40), (8, 2019, 29, 17), (8, 2023, 48, 34), (9, 2021, 39, 30), (9, 2023, 47, 34), (9, 2026, 37, 34),
       (10, 2020, 52, 17), (10, 2023, 50, 36), (10, 2025, 38, 33), (11, 2020, 49, 16), (12, 2020, 53, 18), (12, 2021, 41, 30),
       (13, 2019, 28, 17), (13, 2020, 29, 10), (13, 2022, 55, 47), (13, 2024, 59, 44)]
SPLIT = re.compile(r'(?<!\\)\|')


def marks_rule(year, q):
    """1 or 2 marks from the printed numbering (2019-2021: EC Q1-25 one mark; 2022-2026: Q11-35 one mark)."""
    if year <= 2021:
        return 1 if q <= 25 else 2
    return 1 if q <= 35 else 2


def table_rows(day):
    fn, sec = NOTES[day]
    lines = open(os.path.join(BASE, fn), encoding='utf-8').read().split('\n')
    i = next(k for k, l in enumerate(lines) if re.match(r'^## %d\. Past-year questions' % sec, l))
    j = next(k for k in range(i, len(lines)) if lines[k].startswith('|'))
    hdr = [c.strip() for c in SPLIT.split(lines[j])[1:-1]]
    rows = {}
    for l in lines[j + 2:]:
        if not l.startswith('|'):
            break
        c = [x.strip() for x in SPLIT.split(l)[1:-1]]
        m = re.match(r'(\d{4}) Q(\d+) \((MCQ|MSQ|NAT)\)', c[1])
        if not m:
            continue
        d = dict(zip(hdr, c))
        ans = d['Official answer'].replace('**', '')
        rows[(int(m.group(1)), int(m.group(2)))] = dict(type=m.group(3), answer=ans, concept=d['Concept it tests'],
                                                       marks=int(d['Marks']) if 'Marks' in d else None)
    return rows


rows = {d: table_rows(d) for d in NOTES}
items = []
for (day, y, q, page) in SET:
    r = rows[day][(y, q)]
    mk = marks_rule(y, q)
    if r['marks'] is not None:
        assert r['marks'] == mk, (y, q, r['marks'], mk)
    items.append(dict(day=day, year=y, q=q, page=page, marks=mk, **{k: r[k] for k in ('type', 'answer', 'concept')}))
A = sorted([it for it in items if it['marks'] == 1], key=lambda it: (it['year'], it['q']))
B = sorted([it for it in items if it['marks'] == 2], key=lambda it: (it['year'], it['q']))
assert len(A) == 7 and len(B) == 17, (len(A), len(B))
total = sum(it['marks'] for it in items)
assert total == 41
N_DISTINCT = len({k for d in rows for k in rows[d]})
assert N_DISTINCT == 51, N_DISTINCT


def esc(s):
    return s.replace('|', '\\|')


def row(n, it):
    pdf = f'{it["year"]}/GATE{it["year"]}_EC_QuestionPaper.pdf'
    return f'| {n} | [{it["year"]}](../../02_Previous_Year_Papers/{pdf}) | Q{it["q"]} | {it["page"]} | {it["type"]} | {it["marks"]} |'


out = []
P = out.append
P('# Day 13 — Timed Signals Set: 24 real past-year questions, 41 marks, 75 minutes')
P('')
P('**Companion to:** the Signals notes of Days 7–13 (`Day07_…` to `Day13_…`). Take this set **after** the Day 13 conceptual questions and **before** you open the answer key.')
P('**What it is:** the questions are **real GATE EC questions**, so they are not reproduced here. This file lists which question to open in which paper (the PDFs are in `02_Previous_Year_Papers/`), the marks and the type. Work from the PDF exactly as you would in the exam.')
P('')
P('## Rules')
P('')
P('| | |')
P('|---|---|')
P('| **Time** | 75 minutes (GATE pace, 1.8 minutes per mark): about 12 for Section A and 63 for Section B. Start a timer. |')
P('| **Allowed** | a pen, paper and a scientific calculator. No notes, no formula sheet, and **do not open the Day notes**. |')
P('| **Marks** | Section A: 7 questions, one mark each. Section B: 17 questions, two marks each. Total **41**. |')
P('| **Negative marking (as in GATE)** | MCQ: `−⅓` for a wrong one-mark answer and `−⅔` for a wrong two-mark answer. MSQ and NAT: none. |')
P('| **MSQ** | all the correct options and nothing else; no partial credit. |')
P('| **NAT** | the official key accepts a range, printed in the answer key below. |')
P('')
P(f'**An honest warning.** Every question here is one you have already met in the "past-year questions" section of a day note: the seven notes of Days 7 – 13 collect {N_DISTINCT} Signals questions from the 2019 – 2026 papers, and this set uses {len(items)} of them. So it measures **retention and speed**, not novelty. Three questions with an unusual official key are left out on purpose: 2019 Q5 (the key accepts two answers) and 2024 Q44 and Q48 (marks to all). The other {N_DISTINCT - len(items) - 3} are unused; keep them for a second attempt. The 2019 and 2021 keys are scanned images and were read by eye.')
P('')
P('The questions are listed in paper order, **not** grouped by topic, as in the exam. The topic mix is below; which question belongs to which day is in the answer key.')
P('')
P('| Topic | Questions | Marks |')
P('|---|---|---|')
for d in sorted(TOPIC):
    sel = [it for it in items if it['day'] == d]
    P(f'| Day {d}: {TOPIC[d]} | {len(sel)} | {sum(it["marks"] for it in sel)} |')
P(f'| **Total** | **{len(items)}** | **{total}** |')
P('')
P('The page numbers are **PDF page numbers** of the question paper file. For the scanned papers (2019, 2020, 2021) they come from my reading of the scan; for 2022 – 2026 they are found from the text layer, and `tools/verify_day13.py` re-checks them.')
P('')
P('---')
P('')
P('## Section A: one mark each (7 questions, 7 marks)')
P('')
P('| # | Paper | Question | PDF page | Type | Marks |')
P('|---|---|---|---|---|---|')
n = 1
for it in A:
    P(row(n, it)); n += 1
P('')
P('## Section B: two marks each (17 questions, 34 marks)')
P('')
P('| # | Paper | Question | PDF page | Type | Marks |')
P('|---|---|---|---|---|---|')
for it in B:
    P(row(n, it)); n += 1
P('')
P('---')
P('')
P('## Score yourself')
P('')
P('<details>')
P('<summary><b>Answer key (open after the 75 minutes are up)</b></summary>')
P('')
P('The answers are the **official** ones (for a NAT question, the range the official key accepts). The last column says where the question is solved.')
P('')
P('| # | Paper and question | Marks | Official answer | Concept it tests | Solved in |')
P('|---|---|---|---|---|---|')
n = 1
for it in A + B:
    fn, sec = NOTES[it['day']]
    P(f'| {n} | {it["year"]} Q{it["q"]} ({it["type"]}) | {it["marks"]} | **{esc(it["answer"])}** | {esc(it["concept"])} | `{fn}` §{sec} |')
    n += 1
P('')
P('**How to read your score** (out of 41, after the negative marking)')
P('')
P('| Score | What to do |')
P('|---|---|')
P('| 33 – 41 | The Signals block is solid. Move on to Control Systems (Day 14). |')
P('| 25 – 32 | Use the table below: re-read the "past-year questions" section of every day where you lost marks, then redo those questions from the paper after 24 hours. |')
P('| 24 or less | Re-read the notes of your two weakest days (worked examples with the solution covered), redo their conceptual questions, and retake this set a week later. |')
P('')
P('**Where did the marks go?** Fill in the marks you scored for each day:')
P('')
P('| Day | Topic | Marks available | Your marks |')
P('|---|---|---|---|')
for d in sorted(TOPIC):
    P(f'| {d} | {TOPIC[d]} | {sum(it["marks"] for it in items if it["day"] == d)} | |')
P('')
P('Keep a note of **why** each miss happened: a concept you did not know, a concept you knew but did not recognise in the question, an arithmetic slip, or the clock. The first two are cured by the notes; the third by checking your answer once; the fourth by doing the one-mark questions first (as the layout above does).')
P('')
P('</details>')
P('')
open(os.path.join(BASE, 'Day13_Timed_Signals_PYQ_Set.md'), 'w', encoding='utf-8').write('\n'.join(out))
print('written', len(out), 'lines;', len(items), 'questions,', total, 'marks')
for it in items:
    print(it['day'], it['year'], it['q'], it['type'], it['marks'], '|', it['answer'])
