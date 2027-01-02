"""vtools.py: helpers shared by the Engineering Mathematics verifiers: counted checks, and the two sections every day repeats
(the table of past-year questions in the note, and the answer key of the question file).
A copy of 04_Control_Systems/tools/vtools.py (same API) with one addition: the answer MTA ("marks to all") of the official key.

Usage in a verifier:
    import vtools as v
    v.check('name', got, want, tol)          # numeric, counted
    v.checkt('name', cond)                   # boolean, counted
    v.sym_eq('name', a, b)                   # symbolic identity, counted
    ...
    v.finish()                               # prints the total
"""
import os
import re
import shutil
import subprocess

import sympy as sp

N_OK = 0
N_SKIP = 0
SOFT = bool(os.environ.get('VSOFT'))           # development aid: VSOFT=1 lists every failing check instead of stopping at the first
FAILS = []
HERE = os.path.dirname(os.path.abspath(__file__))
NOTE_DIR = os.path.dirname(HERE)                                   # .../05_Engineering_Mathematics
PAPERS = os.path.join(os.path.dirname(os.path.dirname(NOTE_DIR)), '02_Previous_Year_Papers')


def _count():
    global N_OK
    N_OK += 1


def _fail(msg):
    if SOFT:
        FAILS.append(msg)
        print('FAIL', msg)
        return
    raise AssertionError(msg)


def check(name, got, want, tol=1e-9):
    if not abs(got - want) <= tol:
        return _fail(f'{name}: got {got}, expected {want}')
    _count()
    print(f'ok  {name:<96} {got:.6g}')


def checkt(name, cond):
    if not cond:
        return _fail(name)
    _count()
    print(f'ok  {name}')


def sym_eq(name, a, b):
    """Symbolic identity: a - b simplifies to zero."""
    d = sp.simplify(sp.cancel(sp.together(a - b)))
    if d != 0:
        return _fail(f'{name}: difference {d}')
    _count()
    print(f'ok  {name}')


def key_in(name, got, lo, hi, what='official key'):
    if not lo <= got <= hi:
        return _fail(f'{name}: got {got}, range in the {what} {lo} to {hi}')
    _count()
    print(f'ok  {name:<80} {got:.6g}  in [{lo}, {hi}]  ({what})')


def skipped(msg):
    global N_SKIP
    N_SKIP += 1
    print('SKIPPED:', msg)


def finish():
    if FAILS:
        print(f'\n{len(FAILS)} CHECKS FAILED:')
        for f in FAILS:
            print('  -', f)
        raise SystemExit(1)
    print(f'\nALL CHECKS PASSED  ({N_OK} checks' + (f', {N_SKIP} group skipped' if N_SKIP else '') + ')')


# ------------------------------------------------------------------------------------------------ question file answers
class Answers:
    """The answers a verifier derived for the 20 conceptual questions."""

    def __init__(self):
        self.d = {}

    def reg(self, qn, ans):
        """Register the answer for question qn: a letter, a frozenset of letters (MSQ) or a number (NAT)."""
        assert qn not in self.d, qn
        self.d[qn] = ans


def check_question_file(path, answers, nat=10, mcq=6, msq=4):
    """Parse the answer key of the question file and compare it with the registered answers; also checks the composition."""
    lines = open(path, encoding='utf-8').read().split('\n')
    kstart = next(k for k, ln in enumerate(lines) if ln.startswith('<summary><b>Answer key'))
    keyrow = re.compile(r'^\| (\d+) \| ([^|]+) \| (\d+) \| ([^|]+) \|$')
    qkey = {}
    for ln in lines[kstart:kstart + 40]:
        m = keyrow.match(ln)
        if m:
            qkey[int(m.group(1))] = m.group(2).strip()
            qkey[int(m.group(3))] = m.group(4).strip()
    checkt('the key table has 20 rows', sorted(qkey) == list(range(1, 21)))
    types = {}
    for ln in lines:
        m = re.match(r'^### Q(\d+) · (MCQ|MSQ|NAT)$', ln)
        if m:
            types[int(m.group(1))] = m.group(2)
    tv = list(types.values())
    checkt(f'composition: {nat} NAT, {mcq} MCQ, {msq} MSQ', (tv.count('NAT'), tv.count('MCQ'), tv.count('MSQ')) == (nat, mcq, msq))
    bad = []
    for qn, ans in answers.d.items():
        typ, kt = types[qn], qkey[qn]
        if typ == 'NAT':
            lo, hi = (float(x) for x in re.search(r'range (-?[\d.]+) to (-?[\d.]+)', kt).groups())
            ok = lo <= float(ans) <= hi and abs(float(kt.split()[0]) - float(ans)) < 0.0051 + (abs(hi - lo) if hi != lo else 0)
        elif typ == 'MSQ':
            ok = isinstance(ans, frozenset) and frozenset(re.findall(r'[A-D]', kt)) == ans
        else:
            ok = isinstance(ans, str) and kt.strip() == ans
        if not ok:
            bad.append((qn, typ, kt, ans))
    checkt(f'all 20 keys (letters, sets and NAT values inside the printed range) equal the answers the verifier derived (differences: {bad})',
           not bad and len(answers.d) == 20)
    return qkey, types


# ------------------------------------------------------------------------------------------------ past-year questions
UNESC_PIPE = re.compile(r'(?<!\\)\|')


def cells(line):
    return [c.strip() for c in UNESC_PIPE.split(line)[1:-1]]


def norm_answer(text, typ):
    tt = text.replace('**', '').replace('\u2212', '-').replace('(scanned key)', '').strip()
    if re.search(r'\bMTA\b', tt):                                    # 'marks to all': the official key gives every candidate the marks
        return 'MTA'
    if typ == 'NAT':
        nums = [float(x) for x in re.findall(r'-?\d+(?:\.\d+)?', tt)]
        return (nums[0], nums[0]) if len(nums) == 1 else (nums[0], nums[1])
    letters = re.findall(r'[A-D]', tt)
    return frozenset(letters) if typ == 'MSQ' else letters[0]


def marks_of(year, q):
    return (1 if q <= 25 else 2) if year <= 2021 else (1 if q <= 35 else 2)


def pdf_pages(path):
    return subprocess.run(['pdftotext', '-layout', path, '-'], capture_output=True, text=True).stdout.split('\f')


def key_table(year):
    """{('EC', q): (type, answer text, marks)} from the text layer of the official key (2020 and 2022 - 2026)."""
    txt = subprocess.run(['pdftotext', '-layout', os.path.join(PAPERS, str(year), f'GATE{year}_EC_AnswerKey.pdf'), '-'],
                         capture_output=True, text=True).stdout
    out = {}
    for ln in txt.split('\n'):
        m = re.match(r'^\s*(\d{1,2})\s+(?:\d+\s+)?(MCQ|MSQ|NAT)\s+(GA|EC)\s+(.+?)\s+(\d)\s*$', ln)
        if m:
            out[(m.group(3), int(m.group(1)))] = (m.group(2), m.group(4).strip(), int(m.group(5)))
    return out


def check_pyq(note_path, heading_regex, PYQ, scanned_keys=()):
    """PYQ = {(year, q): (type, marks, answer, pdf_page)}.  Checks, against the note's past-year table and sub-headings,
    the paper text layers (2022 +) and the official key PDFs (text-layer years), the type, marks, answer and page of every question.
    scanned_keys: the (year, q) whose key is a scanned image (read by eye), so not compared with a PDF."""
    note_lines = open(note_path, encoding='utf-8').read().split('\n')
    i0 = next(k for k, ln in enumerate(note_lines) if re.match(heading_regex, ln))
    j0 = next(k for k in range(i0, len(note_lines)) if note_lines[k].startswith('|'))
    hdr = cells(note_lines[j0])
    note_pyq = {}
    for ln in note_lines[j0 + 2:]:
        if not ln.startswith('|'):
            break
        c = dict(zip(hdr, cells(ln)))
        m = re.match(r'(\d{4}) Q(\d+) \((MCQ|MSQ|NAT)\)', c['Question'])
        note_pyq[(int(m.group(1)), int(m.group(2)))] = (m.group(3), int(c['Marks']), norm_answer(c['Official answer'], m.group(3)))
    checkt(f'the PYQ table of the note lists the questions {sorted(note_pyq)}', sorted(note_pyq) == sorted(PYQ))
    badn = [k for k, x in PYQ.items() if note_pyq[k] != (x[0], x[1], norm_answer(x[2], x[0]))]
    checkt(f'type, marks and answer in the note equal the verifier\'s record (differences: {badn})', not badn)
    note_pages = {}
    for k in PYQ:
        hi_ = next(n for n, ln in enumerate(note_lines) if re.match(r'^### %d Q%d ' % k, ln))
        mp = re.search(r'PDF page (\d+)', '\n'.join(note_lines[hi_:hi_ + 8]))
        note_pages[k] = int(mp.group(1)) if mp else None
    want_pages = {k: x[3] for k, x in PYQ.items()}
    checkt(f'the PDF page quoted in each subsection of the note is {want_pages}', note_pages == want_pages)
    checkt('marks follow the numbering rule (1 mark up to Q25 in 2019 - 2021, up to Q35 in 2022 - 2026)', all(marks_of(y, q) == x[1] for (y, q), x in PYQ.items()))
    if shutil.which('pdftotext') is None or shutil.which('pdfinfo') is None:
        skipped('pdftotext/pdfinfo not installed, so the page numbers and the text-layer keys are not re-checked here')
        return
    badp, badk = [], []
    for (y, q), (typ, mk, ans, pg) in PYQ.items():
        path = os.path.join(PAPERS, str(y), f'GATE{y}_EC_QuestionPaper.pdf')
        npages = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', path], capture_output=True, text=True).stdout).group(1))
        if not 1 <= pg <= npages:
            badp.append((y, q, 'outside the file'))
        if y >= 2022:
            found = [i + 1 for i, tx in enumerate(pdf_pages(path))
                     if any(not re.search(r'[Cc]arry', ln) for ln in re.findall(r'^\s*Q\.?\s*%d\s+\S.*$' % q, tx, re.M))]
            if found[:1] != [pg]:
                badp.append((y, q, f'text layer says {found[:1]}'))
        if y >= 2022 or y == 2020:
            ktyp, kans, kmk = key_table(y)[('EC', q)]
            if (ktyp, kmk) != (typ, mk) or norm_answer(kans, typ) != norm_answer(ans, typ):
                badk.append((y, q, ktyp, kans, kmk))
    checkt(f'PDF pages: the text-layer questions are on the stated page, the scanned ones are in range (problems: {badp})', not badp)
    checkt(f'type, marks and answer of the text-layer questions equal the official answer-key PDFs (differences: {badk})', not badk)
    sc = sorted(k for k in PYQ if k[0] in (2019, 2021))
    if sc:
        print('   scanned keys, read by eye:', ', '.join(f'{y} Q{q} (key {PYQ[(y, q)][2]})' for y, q in sc))
