#!/usr/bin/env python3
"""Builds the two Digital Electronics study PDFs from the markdown files of this folder.

Run (from this folder):    python3 build_de_pdfs.py [--notes] [--questions] [--keep DIR]

    ../pdf/DE_Concept_Notes_Day01-13.pdf          the twelve day notes and the Day 13 revision note
    ../pdf/DE_Conceptual_Questions_Day01-13.pdf   the thirteen sets of 20 conceptual questions and the Day 13 mock test;
                                                  every answer key and every solution is printed OPEN (nothing is collapsed)

How: pandoc turns each markdown file into HTML (GitHub flavour, tables, task lists, line breaks kept), this script prefixes the
heading ids of each file so that they stay unique in one document, turns links between the files into links inside the PDF,
opens every <details>, puts a caption under every figure, and Chromium (Playwright, print_pdf.js) prints the result to A4.
The contents page holds real page numbers: the document is printed twice, and the second run knows where each part starts.
Figures are embedded as 256-colour copies of the PNGs (identical to the eye; a figure that would lose more than 1.5 grey levels
on average stays lossless). Chromium writes every image as plain RGB, which is three times the size of the PNG, so the images of the
finished PDF that have at most 256 colours are re-encoded as indexed images with PNG prediction (lossless), and the result is
compared with the original page by page.

Needs: pandoc, node with the `playwright` package (Chromium), poppler (`pdftotext`, `pdftoppm`), Pillow, numpy, pypdf.
The script stops with an error if a figure is missing or broken, if a table or code block is wider than the page,
or if a link inside the document has no target.
"""
import argparse
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

import io
import struct

import numpy as np
from PIL import Image
from pypdf import PdfReader, PdfWriter
from pypdf.generic import ArrayObject, ByteStringObject, DictionaryObject, NameObject, NumberObject

HERE = os.path.dirname(os.path.abspath(__file__))
NOTES = os.path.abspath(os.path.join(HERE, '..'))
OUT = os.path.join(NOTES, 'pdf')
sys.path.insert(0, HERE)
import de13_data as D  # noqa: E402

NOTE_FILES = [(d, D.DAYS[d][0], D.DAYS[d][1]) for d in range(1, 13)] + \
    [(13, 'DE13_Digital_Revision.md', 'Revision: map of the past-year questions, master formula sheet, method chooser')]
QUESTION_FILES = [(d, f'DE{d:02d}_Conceptual_Questions.md', D.DAYS[d][1]) for d in range(1, 13)] + \
    [(13, 'DE13_Conceptual_Questions.md', 'Twenty mixed questions on all twelve topics'),
     (13, 'DE13_Mock_Test.md', 'Timed mock test: 25 questions, 35 marks, 60 minutes')]

CSS = r"""
@page { size: A4; margin: 16mm 14mm 17mm 14mm; }
* { box-sizing: border-box; }
html { font-family: 'DejaVu Sans', 'Liberation Sans', sans-serif; font-size: 9.2pt; line-height: 1.43; color: #1b1b1b; }
body { margin: 0; }
h1, h2, h3, h4 { font-family: 'DejaVu Sans', 'Liberation Sans', sans-serif; color: #12355f; break-after: avoid; }
h1 { font-size: 16.5pt; line-height: 1.22; margin: 0 0 9pt; padding-bottom: 4pt; border-bottom: 2px solid #1f4e8c; }
h2 { font-size: 12.8pt; line-height: 1.25; margin: 15pt 0 5pt; padding-bottom: 2pt; border-bottom: 1px solid #c4cfde; }
h3 { font-size: 10.8pt; line-height: 1.3; margin: 11pt 0 4pt; color: #1f4e8c; }
h4 { font-size: 9.8pt; margin: 9pt 0 3pt; }
p { margin: 0 0 5.5pt; orphans: 3; widows: 3; }
ul, ol { margin: 0 0 5.5pt; padding-left: 15pt; }
li { margin: 0 0 2pt; }
li > p { margin-bottom: 2pt; }
ul.options { list-style: none; padding-left: 6pt; }
ul.options li { margin-bottom: 1.5pt; }
ul.task-list { list-style: none; padding-left: 3pt; }
ul.task-list input { margin-right: 4pt; }
blockquote { margin: 6pt 0; padding: 4pt 9pt; border-left: 3px solid #1f4e8c; background: #eef3fa; }
blockquote p:last-child { margin-bottom: 0; }
code { font-family: 'DejaVu Sans Mono', 'Liberation Mono', monospace; font-size: 0.87em; background: #f0f2f5; padding: 0 1.5pt; border-radius: 2px; overflow-wrap: break-word; }
pre { font-family: 'DejaVu Sans Mono', 'Liberation Mono', monospace; font-size: 7.1pt; line-height: 1.32; background: #f5f6f8; border: 1px solid #d9dee6; border-radius: 3px;
      padding: 4pt 6pt; margin: 5pt 0 7pt; white-space: pre-wrap; overflow-wrap: anywhere; }
pre code { background: none; padding: 0; font-size: inherit; border-radius: 0; }
.ln { display: block; }
table { border-collapse: collapse; margin: 5pt 0 8pt; font-size: 8.2pt; line-height: 1.33; max-width: 100%; }
th, td { border: 1px solid #b8c2d0; padding: 2.2pt 4pt; vertical-align: top; text-align: left; overflow-wrap: break-word; }
th { background: #e4ebf5; }
tr { break-inside: avoid; }
thead { display: table-header-group; }
figure { margin: 7pt auto 9pt; text-align: center; break-inside: avoid; }
figure img { max-width: 100%; max-height: 225mm; height: auto; }
figcaption { font-size: 7.8pt; color: #555; font-style: italic; margin-top: 2pt; }
details { margin: 5pt 0 7pt; }
summary { font-weight: bold; list-style: none; margin: 4pt 0 2pt; color: #12355f; }
summary::-webkit-details-marker { display: none; }
hr { border: 0; border-top: 1px solid #c4cfde; margin: 9pt 0; }
a { color: #1a4f9c; text-decoration: none; }
strong { font-weight: 700; }
section.doc { break-before: page; }
section.cover { break-after: page; padding-top: 55mm; }
.cover .kicker { font-size: 10.5pt; letter-spacing: 1.2pt; text-transform: uppercase; color: #506a8c; }
.cover h1.title { font-size: 30pt; border: 0; margin: 6pt 0 2pt; padding: 0; }
.cover .sub { font-size: 13pt; color: #1f4e8c; margin-bottom: 20pt; }
.cover ul { font-size: 10pt; line-height: 1.5; }
.cover .small { font-size: 8pt; color: #666; margin-top: 26pt; }
section.toc { break-after: page; }
section.toc h1 { border: 0; }
table.toc { font-size: 9.4pt; width: 100%; }
table.toc td { padding: 3pt 5pt; }
table.toc td.page { text-align: right; width: 16mm; }
table.toc td.day { width: 17mm; white-space: nowrap; }
"""


# ----------------------------------------------------------------------------------------------------------- helpers
def slug_of(filename):
    return os.path.splitext(filename)[0].lower().replace('_', '-')


def doc_anchor(filename):
    return 'doc-' + slug_of(filename)


def read_first_heading(path):
    with open(path, encoding='utf-8') as f:
        for line in f:
            if line.startswith('# '):
                return line[2:].strip()
    raise ValueError(path)


def pandoc_html(path):
    r = subprocess.run(['pandoc', '-f', 'gfm+hard_line_breaks-emoji', '-t', 'html5', '--wrap=none', '--no-highlight', path],
                       capture_output=True, text=True, check=True)
    return r.stdout


def figure_copy(src, dst):
    """Writes a 256-colour copy of a figure when that is (nearly) lossless, otherwise an optimised RGB copy. Returns the mean error."""
    im = Image.open(src)
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA')
        bg = Image.new('RGB', im.size, 'white')
        bg.paste(im, mask=im.split()[3])
        rgb = bg
    else:
        rgb = im.convert('RGB')
    q = rgb.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    err = float(np.abs(np.asarray(rgb, dtype=np.int16) - np.asarray(q.convert('RGB'), dtype=np.int16)).mean())
    if err <= 1.5:
        q.save(dst, 'PNG', optimize=True)
    else:
        rgb.save(dst, 'PNG', optimize=True)
    return err


def hang_pre(m):
    """Code block -> one block per line; a long line that wraps gets a hanging indent at the column where its text starts
    (the label column of a formula sheet), so the wrapped part stays under the text and not under the label."""
    attrs_pre, attrs_code, content = m.groups()
    lines = html.unescape(content).split('\n')
    if lines and lines[-1] == '':
        lines.pop()
    out = []
    for line in lines:
        n = 0
        if len(line) > 100:
            lead = len(line) - len(line.lstrip(' '))
            if lead >= 4:
                n = lead
            else:
                mm = re.match(r'^(\S(?:.*?\S)?) {2,}(?=\S)', line)
                n = mm.end() if mm else 0
            if n > 40:
                n = 0
        style = f' style="padding-left:{n}ch;text-indent:-{n}ch"' if n else ''
        out.append(f'<span class="ln"{style}>{html.escape(line, quote=False) or "&nbsp;"}</span>')
    return f'<pre{attrs_pre}><code{attrs_code}>' + ''.join(out) + '</code></pre>'


def convert_file(filename, included, build, used_figures, headings):
    """Markdown file -> HTML section body, ids prefixed, links and figures fixed."""
    path = os.path.join(NOTES, filename)
    body = pandoc_html(path)
    slug = slug_of(filename)
    ids = set(re.findall(r'\bid="([^"]+)"', body))
    body = re.sub(r'\bid="([^"]+)"', lambda m: f'id="{slug}--{m.group(1)}"', body)

    def link(m):
        href, text = m.group(1), m.group(2)
        if href.startswith('#'):
            target = href[1:]
            return f'<a href="#{slug}--{target}">{text}</a>' if target in ids else text
        if re.match(r'^(https?:|mailto:)', href):
            return m.group(0)
        name = href.split('#')[0]
        base = os.path.basename(name)
        if base in included:
            return f'<a href="#{doc_anchor(base)}">{text}</a>'
        return text  # a link to a file that is not part of this PDF: keep the words, drop the link

    body = re.sub(r'<a href="([^"]*)"[^>]*>(.*?)</a>', link, body, flags=re.S)
    body = re.sub(r'<colgroup>.*?</colgroup>\s*', '', body, flags=re.S)
    body = body.replace('<details>', '<details open>')
    body = re.sub(r'<ul>(\s*<li>(?:<p>)?\(A\))', r'<ul class="options">\1', body)   # the options of a question need no bullets
    body = re.sub(r'<pre([^>]*)><code([^>]*)>(.*?)</code></pre>', hang_pre, body, flags=re.S)
    body = re.sub(r'<td([^>]*)>(\d+(?:[–-]\d+)?) (min|h|hours?|minutes?)</td>', r'<td\1>\2&nbsp;\3</td>', body)
    body = re.sub(r'\bDay (\d+) §', r'Day \1&nbsp;§', body)                                   # a reference stays on one line
    body = re.sub(r'(\b\d{4} Q\d+) \((MCQ|NAT|MSQ)\)', r'\1&nbsp;(\2)', body)

    def figure(m):
        src, alt = m.group(1), html.unescape(m.group(2))
        used_figures.add(src)
        cap = f'<figcaption>{html.escape(alt)}</figcaption>' if alt.strip() else ''
        return f'<figure><img src="{src}" alt="{html.escape(alt)}">{cap}</figure>'

    body = re.sub(r'<p><img src="([^"]+)" alt="([^"]*)"[^>]*/></p>', figure, body)
    headings[filename] = [(int(m.group(1)), html.unescape(re.sub(r'<[^>]+>', '', m.group(2))).strip())
                          for m in re.finditer(r'<h([12]) [^>]*>(.*?)</h\1>', body, flags=re.S)]
    for m in re.finditer(r'<img src="([^"]+)"', body):  # inline images that are not alone in a paragraph
        used_figures.add(m.group(1))
    return body


def prepare_figures(used_figures, build):
    os.makedirs(os.path.join(build, 'figures'), exist_ok=True)
    errs = {}
    for src in sorted(used_figures):
        assert src.startswith('figures/'), src
        s = os.path.join(NOTES, src)
        assert os.path.exists(s), f'missing figure {src}'
        errs[src] = figure_copy(s, os.path.join(build, src))
    big = [k for k, v in errs.items() if v > 1.5]
    return errs, big


def cover_and_toc(kind, entries, pages, n_figures):
    if kind == 'notes':
        title, sub = 'Digital Electronics', 'Concept notes · Days 1–13'
        bullets = [
            'GATE 2027 EC, Section 5 (Digital Circuits): number systems and codes, Boolean algebra, Karnaugh maps, static CMOS logic, arithmetic circuits, '
            'multiplexers and decoders, latches and flip-flops, timing analysis, counters and shift registers, finite state machines, data converters, '
            'memories and computer organization, and a revision day.',
            'Every note has worked examples, the <b>solved past-year questions with the official answers</b> (all 54 digital questions of 2019–2026, 80 marks, '
            'are solved in these notes), practice problems, a list of the mistakes that cost marks, a one-page formula sheet, a self-test and a Sources section '
            'that says what was read, what is wrong in the sources, and what was derived and verified here.',
            f'{n_figures} figures. Every number in the notes is recomputed by a script (<code>tools/verify_de01.py … verify_de13.py</code> in the repository).',
            'Day 13 is the revision note: the map of all 54 questions, a cold re-solve list, the master formula sheet, a method chooser and the exam-hall rules.',
            'Use: read a day, then take its 20 conceptual questions (the second PDF, <i>Conceptual questions and mock test</i>). Bookmarks and the links inside the text are clickable.',
        ]
        toc_title, col = 'Contents', 'Note'
    else:
        title, sub = 'Digital Electronics', 'Conceptual questions and mock test · Days 1–13'
        bullets = [
            'Thirteen sets of <b>20 GATE-style conceptual questions</b> (MCQ, MSQ and NAT, each testing one idea, the wrong options are the mistakes students actually make), '
            'one for each day, and the <b>timed mock test</b> of Day 13 (25 questions, 35 marks, 60 minutes).',
            'Each set is printed as: instructions, the questions, the answer key, then a full solution for every question. '
            '<b>Here the answer key and the solutions are printed open</b>: cover them while you work, and write your answers before you look.',
            'Each solution ends with a “Review” line that names the section of the day note to re-read.',
            'Every answer was re-checked by a script (<code>tools/verify_de01.py … verify_de13.py</code> in the repository): searches, simulations, or a model of the circuit, not only the closed-form answer.',
            'Bookmarks and the links inside the text are clickable.',
        ]
        toc_title, col = 'Contents', 'Set'
    cover = (f'<section class="cover"><div class="kicker">GATE 2027 · Electronics and Communication Engineering</div>'
             f'<h1 class="title">{title}</h1><div class="sub">{sub}</div><ul>' + ''.join(f'<li>{b}</li>' for b in bullets) + '</ul>'
             '<div class="small">Generated from the markdown files of the study repository by tools/build_de_pdfs.py. '
             'Figures are 256-colour copies of the PNG files.</div></section>')
    rows = []
    for (d, filename, label) in entries:
        pg = pages.get(filename) if pages else None
        rows.append(f'<tr><td class="day"><a href="#{doc_anchor(filename)}">Day {d}</a></td><td><a href="#{doc_anchor(filename)}">{html.escape(label)}</a></td>'
                    f'<td class="page">{pg if pg else "…"}</td></tr>')
    toc = (f'<section class="toc"><h1>{toc_title}</h1><table class="toc"><thead><tr><th>{col}</th><th>Topic</th><th>Page</th></tr></thead><tbody>'
           + ''.join(rows) + '</tbody></table></section>')
    return cover, toc


def assemble(kind, entries, bodies, pages, n_figures, title):
    cover, toc = cover_and_toc(kind, entries, pages, n_figures)
    sections = ''.join(f'<section class="doc" id="{doc_anchor(fn)}"><div class="note-body">{bodies[fn]}</div></section>' for (_d, fn, _l) in entries)
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{html.escape(title)}</title><style>{CSS}</style></head>'
            f'<body>{cover}{toc}{sections}</body></html>')


def norm(s):
    return re.sub(r'[^a-z0-9]+', '', s.lower())


def page_texts(pdf):
    out = subprocess.run(['pdftotext', '-layout', pdf, '-'], capture_output=True, text=True, check=True).stdout
    pages = out.split('\f')
    if pages and not pages[-1].strip():
        pages.pop()
    return pages


def start_pages(pdf, entries, headings, first_page_index):
    texts = [norm(t) for t in page_texts(pdf)]
    result, i = {}, first_page_index
    for (_d, fn, _l) in entries:
        key = norm(headings[fn])[:45]
        while i < len(texts) and not texts[i].startswith(key):
            i += 1
        assert i < len(texts), f'cannot find the first page of {fn}'
        result[fn] = i + 1
        i += 1
    return result, len(texts)


def _png_idat(png_bytes):
    """The concatenated IDAT data of a PNG file: a zlib stream of filtered scan lines, exactly what /Predictor 15 expects."""
    assert png_bytes[:8] == b'\x89PNG\r\n\x1a\n'
    i, out = 8, []
    while i < len(png_bytes):
        (n,) = struct.unpack('>I', png_bytes[i:i + 4])
        kind = png_bytes[i + 4:i + 8]
        if kind == b'IDAT':
            out.append(png_bytes[i + 8:i + 8 + n])
        i += 12 + n
    return b''.join(out)


def make_outline(entries, doc_headings, texts, start):
    """Bookmarks: (level, title, page index) for every h1 and h2, found by searching the text of the pages in order."""
    items = [(1, 'Contents', 1)]
    bounds = [start[fn] - 1 for (_d, fn, _l) in entries] + [len(texts)]
    for k, (_d, fn, _l) in enumerate(entries):
        lo, hi, cur = bounds[k], bounds[k + 1], bounds[k]
        for level, title in doc_headings[fn]:
            if level == 1:
                items.append((1, title, lo))
                continue
            key = norm(title)[:40]
            if not key:
                continue
            pg = next((i for i in range(cur, hi) if key in texts[i]), None)
            assert pg is not None, f'heading not found in the PDF text: {fn}: {title!r}'
            cur = pg
            items.append((2, title, pg))
    return items


def shrink_images(pdf_path, outline=None):
    """Re-encodes every RGB image of the PDF that has at most 256 colours as an indexed image (lossless). Returns (before, after, done, skipped)."""
    before = os.path.getsize(pdf_path)
    reader = PdfReader(pdf_path)
    writer = PdfWriter(clone_from=reader)
    done = skipped = 0
    seen = set()
    for page in writer.pages:
        res = page.get('/Resources')
        xo = res.get_object().get('/XObject') if res else None
        if not xo:
            continue
        for _name, ref in xo.get_object().items():
            obj = ref.get_object()
            if obj.get('/Subtype') != '/Image' or ref.idnum in seen:
                continue
            seen.add(ref.idnum)
            cs = obj.get('/ColorSpace')
            ok = (obj.get('/Filter') == '/FlateDecode' and obj.get('/BitsPerComponent') == 8 and '/SMask' not in obj and '/Mask' not in obj
                  and isinstance(cs, ArrayObject) and cs[0] == '/ICCBased' and cs[1].get_object().get('/N') == 3)
            if not ok:
                skipped += 1
                continue
            w, h = int(obj['/Width']), int(obj['/Height'])
            raw = obj.get_data()
            if len(raw) != w * h * 3:
                skipped += 1
                continue
            a = np.frombuffer(raw, dtype=np.uint8).reshape(h, w, 3).astype(np.uint32)
            packed = (a[..., 0] << 16) | (a[..., 1] << 8) | a[..., 2]
            uniq, inverse = np.unique(packed, return_inverse=True)
            if len(uniq) > 256:
                skipped += 1
                continue
            palette = bytes(b for u in uniq for b in ((int(u) >> 16) & 255, (int(u) >> 8) & 255, int(u) & 255))
            im = Image.frombytes('P', (w, h), inverse.reshape(h, w).astype(np.uint8).tobytes())
            im.putpalette(palette)
            buf = io.BytesIO()
            im.save(buf, 'PNG', optimize=True)
            data = _png_idat(buf.getvalue())
            if len(data) >= len(obj._data):
                skipped += 1
                continue
            obj._data = data
            obj.decoded_self = None
            obj[NameObject('/ColorSpace')] = ArrayObject([NameObject('/Indexed'), cs, NumberObject(len(uniq) - 1), ByteStringObject(palette)])
            obj[NameObject('/DecodeParms')] = DictionaryObject({NameObject('/Predictor'): NumberObject(15), NameObject('/Colors'): NumberObject(1),
                                                                NameObject('/BitsPerComponent'): NumberObject(8), NameObject('/Columns'): NumberObject(w)})
            done += 1
    if outline:
        parent = None
        for level, title, pg in outline:
            title = title if len(title) <= 120 else title[:117] + '...'
            if level == 1:
                parent = writer.add_outline_item(title, pg)
            else:
                writer.add_outline_item(title, pg, parent=parent)
        writer.page_mode = '/UseOutlines'
    tmp = pdf_path + '.tmp'
    with open(tmp, 'wb') as f:
        writer.write(f)
    os.replace(tmp, pdf_path)
    return before, os.path.getsize(pdf_path), done, skipped


def render(pdf, page, dpi, png_prefix):
    subprocess.run(['pdftoppm', '-r', str(dpi), '-f', str(page), '-l', str(page), '-png', pdf, png_prefix], check=True)
    hits = [f for f in os.listdir(os.path.dirname(png_prefix)) if f.startswith(os.path.basename(png_prefix)) and f.endswith('.png')]
    assert len(hits) == 1, hits
    path = os.path.join(os.path.dirname(png_prefix), hits[0])
    arr = np.asarray(Image.open(path).convert('RGB'), dtype=np.int16)
    os.remove(path)
    return arr


def print_pdf(html_path, pdf_path, footer, diag_path):
    r = subprocess.run(['node', os.path.join(HERE, 'print_pdf.js'), html_path, pdf_path, footer, diag_path], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr or r.stdout)
    return json.load(open(diag_path))


def build(kind, keep):
    entries = NOTE_FILES if kind == 'notes' else QUESTION_FILES
    included = {fn for (_d, fn, _l) in entries}
    outname = 'DE_Concept_Notes_Day01-13.pdf' if kind == 'notes' else 'DE_Conceptual_Questions_Day01-13.pdf'
    footer = ('Digital Electronics · concept notes' if kind == 'notes' else 'Digital Electronics · conceptual questions and mock test')
    build_dir = keep or tempfile.mkdtemp(prefix=f'de_pdf_{kind}_')
    os.makedirs(build_dir, exist_ok=True)
    used = set()
    doc_headings = {}
    bodies = {fn: convert_file(fn, included, build_dir, used, doc_headings) for (_d, fn, _l) in entries}
    errs, lossless = prepare_figures(used, build_dir)
    headings = {fn: read_first_heading(os.path.join(NOTES, fn)) for (_d, fn, _l) in entries}
    n_fig = len(used)
    title = 'Digital Electronics: ' + ('concept notes' if kind == 'notes' else 'conceptual questions and mock test')

    html1 = os.path.join(build_dir, 'pass1.html')
    open(html1, 'w', encoding='utf-8').write(assemble(kind, entries, bodies, None, n_fig, title))
    pdf1 = os.path.join(build_dir, 'pass1.pdf')
    print_pdf(html1, pdf1, footer, os.path.join(build_dir, 'diag1.json'))
    pages1, total1 = start_pages(pdf1, entries, headings, 2)

    html2 = os.path.join(build_dir, 'pass2.html')
    open(html2, 'w', encoding='utf-8').write(assemble(kind, entries, bodies, pages1, n_fig, title))
    os.makedirs(OUT, exist_ok=True)
    pdf2 = os.path.join(OUT, outname)
    diag = print_pdf(html2, pdf2, footer, os.path.join(build_dir, 'diag2.json'))
    pages2, total2 = start_pages(pdf2, entries, headings, 2)
    assert pages1 == pages2, f'page numbers moved between the two passes: {pages1} against {pages2}'

    # the images of the PDF are written by Chromium as plain RGB: re-encode them as indexed images and prove that no page changed
    unshrunk = os.path.join(build_dir, 'unshrunk.pdf')
    shutil.copy(pdf2, unshrunk)
    texts = [norm(t) for t in page_texts(pdf2)]
    outline = make_outline(entries, doc_headings, texts, pages2)
    before, after, n_done, n_skipped = shrink_images(pdf2, outline)
    check_pages = sorted({1, 2, 3} | {max(1, round(total2 * f)) for f in (0.08, 0.2, 0.33, 0.47, 0.6, 0.73, 0.86, 0.97)})
    worst = 0
    for pg in check_pages:
        a = render(unshrunk, pg, 45, os.path.join(build_dir, 'ra'))
        b = render(pdf2, pg, 45, os.path.join(build_dir, 'rb'))
        assert a.shape == b.shape, (pg, a.shape, b.shape)
        worst = max(worst, int(np.abs(a - b).max()))
    assert worst <= 2, f're-encoding the images changed a page (largest difference {worst} grey levels)'
    pages3, total3 = start_pages(pdf2, entries, headings, 2)
    assert (pages3, total3) == (pages2, total2)

    print(f'{outname}: {total2} pages, {os.path.getsize(pdf2) / 1e6:.1f} MB ({before / 1e6:.1f} MB before the images were re-encoded: {n_done} images re-encoded, '
          f'{n_skipped} left as they were; {len(check_pages)} pages compared, largest difference {worst} of 255), {n_fig} figures '
          f'({sum(os.path.getsize(os.path.join(build_dir, f)) for f in used) / 1e6:.1f} MB as PNG; {len(lossless)} kept lossless), '
          f'{diag["tables"]} tables, {diag["details"]} details blocks ({diag["closedDetails"]} closed), {len(outline)} bookmarks')
    for fn in [fn for (_d, fn, _l) in entries]:
        print(f'   page {pages2[fn]:>4}  {fn}')
    bad = []
    if diag['brokenImages']:
        bad.append(f'broken images: {diag["brokenImages"]}')
    if diag['closedDetails']:
        bad.append(f'{diag["closedDetails"]} details blocks are closed')
    if diag['nTooWide']:
        bad.append(f'{diag["nTooWide"]} elements are wider than the page: {diag["tooWide"][:8]}')
    if diag['nDeadLinks']:
        bad.append(f'links without a target: {diag["deadLinks"]}')
    if diag['problems']:
        bad.append(f'browser problems: {diag["problems"][:5]}')
    if diag['nClipped']:
        print(f'   note: {diag["nClipped"]} elements have content that overflows their own box, for example {diag["clipped"][:4]}')
    if not keep:
        shutil.rmtree(build_dir, ignore_errors=True)
    if bad:
        raise SystemExit('PROBLEMS in ' + outname + ':\n  ' + '\n  '.join(bad))
    return pdf2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--notes', action='store_true')
    ap.add_argument('--questions', action='store_true')
    ap.add_argument('--keep', help='build directory to keep (HTML, diagnostics, figure copies)')
    a = ap.parse_args()
    kinds = [k for k, flag in (('notes', a.notes), ('questions', a.questions)) if flag] or ['notes', 'questions']
    for k in kinds:
        build(k, os.path.join(a.keep, k) if a.keep else None)


if __name__ == '__main__':
    main()
