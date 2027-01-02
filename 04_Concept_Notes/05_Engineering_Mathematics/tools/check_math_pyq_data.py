"""Re-checks math_pyq_data.py against the official papers and answer keys.

    python3 check_math_pyq_data.py

  * type, marks and key of every question of 2020 and 2022 - 2026 (text-layer keys) against the official answer-key PDFs;
  * marks of the 2019 and 2021 questions (scanned keys) against the numbering rule (Q1 - Q25 one mark, Q26 - Q55 two marks);
  * for 2022 - 2026 the page of the question, against the text layer of the question paper; for the other years the page must
    lie inside the file;
  * no question is listed twice, every question belongs to a day of DAYS, and the adjacent questions are not in the main list.
The 19 keys of 2019 and 2021 were read from the page images by eye; nothing here can re-check them.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import math_pyq_data as D  # noqa: E402
import vtools as v  # noqa: E402


def main():
    rows = D.PYQ
    keys = [(r[0], r[1]) for r in rows]
    v.checkt(f'{len(rows)} questions, none listed twice', len(set(keys)) == len(keys))
    v.checkt('every question belongs to a day of DAYS', {r[5] for r in rows} <= set(D.DAYS))
    v.checkt('the adjacent questions are not in the main list', not ({(a[0], a[1]) for a in D.ADJACENT} & set(keys)))
    v.checkt('marks follow the numbering rule (1 mark up to Q25 in 2019 - 2021, up to Q35 in 2022 - 2026)',
             all(v.marks_of(r[0], r[1]) == r[3] for r in rows))
    bad = []
    for (y, q, typ, mk, key, day, pg, concept) in rows:
        if y >= 2022 or y == 2020:
            ktyp, kans, kmk = v.key_table(y)[('EC', q)]
            if (ktyp, kmk) != (typ, mk) or v.norm_answer(kans, typ) != v.norm_answer(key, typ):
                bad.append((y, q, ktyp, kans, kmk))
    v.checkt(f'type, marks and key of the {sum(1 for r in rows if r[0] >= 2022 or r[0] == 2020)} questions with a text-layer key equal the official key PDFs (differences: {bad})', not bad)
    badp = []
    for (y, q, typ, mk, key, day, pg, concept) in rows:
        path = os.path.join(v.PAPERS, str(y), f'GATE{y}_EC_QuestionPaper.pdf')
        pages = v.pdf_pages(path)
        if not 1 <= pg <= len(pages) - (1 if pages and not pages[-1].strip() else 0):
            badp.append((y, q, 'outside the file'))
        elif y >= 2022:
            found = [i + 1 for i, tx in enumerate(pages)
                     if any(not re.search(r'[Cc]arry', ln) for ln in re.findall(r'^\s*Q\.?\s*%d\s+\S.*$' % q, tx, re.M))]
            if found[:1] != [pg]:
                badp.append((y, q, f'text layer says {found[:1]}'))
    v.checkt(f'the page of each question: 2022 - 2026 equal the text layer, the others lie inside the file (problems: {badp})', not badp)
    per_day = {}
    for r in rows:
        per_day.setdefault(r[5], []).append(r)
    for d in sorted(per_day):
        print(f'   day {d:>2}: {len(per_day[d]):>2} questions, {sum(r[3] for r in per_day[d]):>2} marks   {D.DAYS[d][1]}')
    per_year = {}
    for r in rows:
        per_year.setdefault(r[0], []).append(r)
    for y in sorted(per_year):
        print(f'   {y}: {len(per_year[y]):>2} questions, {sum(r[3] for r in per_year[y]):>2} marks')
    print(f'   total: {len(rows)} questions, {sum(r[3] for r in rows)} marks; adjacent (not counted): {len(D.ADJACENT)} questions, {sum(a[2] for a in D.ADJACENT)} marks')
    v.finish()


if __name__ == '__main__':
    main()
