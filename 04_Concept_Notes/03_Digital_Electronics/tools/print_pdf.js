// Prints one HTML file to an A4 PDF with Chromium (Playwright) and reports what it saw.
//
//   node print_pdf.js <in.html> <out.pdf> <footer text> [<diagnostics.json>]
//
// Used by build_de_pdfs.py.  The layout width is set to the printable width of an A4 page (210 mm - 2 x 14 mm = 688 px at 96 dpi),
// so the diagnostics can tell when a table, a code block or a figure is wider than the page and would be cut off.
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

(async () => {
  const [, , input, output, footer, diagPath] = process.argv;
  if (!input || !output) {
    console.error('usage: node print_pdf.js in.html out.pdf [footer] [diagnostics.json]');
    process.exit(2);
  }
  const browser = await chromium.launch();
  const context = await browser.newContext({ viewport: { width: 688, height: 1000 } });
  const page = await context.newPage();
  const problems = [];
  page.on('requestfailed', (r) => problems.push('request failed: ' + r.url()));
  page.on('pageerror', (e) => problems.push('page error: ' + e.message));
  await page.goto('file://' + path.resolve(input), { waitUntil: 'load' });
  await page.emulateMedia({ media: 'print' });
  await page.evaluate(() => document.fonts.ready);

  const diag = await page.evaluate(() => {
    const width = document.documentElement.clientWidth;
    const imgs = Array.from(document.images);
    const broken = imgs.filter((i) => !(i.complete && i.naturalWidth > 0)).map((i) => i.getAttribute('src'));
    const wide = [];
    for (const el of document.querySelectorAll('pre, table, img, figure, .note-body > *, details > *')) {
      const r = el.getBoundingClientRect();
      if (r.right > width + 1 || r.left < -1) {
        wide.push(el.tagName.toLowerCase() + ' right=' + Math.round(r.right) + ' "' + el.textContent.trim().slice(0, 50).replace(/\s+/g, ' ') + '"');
      }
    }
    const clipped = [];
    for (const el of document.querySelectorAll('td, th, pre, li, p')) {
      if (el.scrollWidth > el.clientWidth + 1) clipped.push(el.tagName.toLowerCase() + ' "' + el.textContent.trim().slice(0, 50).replace(/\s+/g, ' ') + '"');
    }
    const ids = new Set(Array.from(document.querySelectorAll('[id]')).map((e) => e.id));
    const deadLinks = Array.from(document.querySelectorAll('a[href^="#"]'))
      .map((a) => a.getAttribute('href').slice(1))
      .filter((h) => h && !ids.has(h));
    const details = document.querySelectorAll('details');
    return {
      layoutWidth: width,
      images: imgs.length,
      brokenImages: broken,
      tooWide: wide.slice(0, 40),
      nTooWide: wide.length,
      clipped: clipped.slice(0, 40),
      nClipped: clipped.length,
      details: details.length,
      closedDetails: Array.from(details).filter((d) => !d.open).length,
      tables: document.querySelectorAll('table').length,
      deadLinks: Array.from(new Set(deadLinks)).slice(0, 40),
      nDeadLinks: new Set(deadLinks).size,
      headings: document.querySelectorAll('h1, h2, h3').length,
    };
  });
  diag.problems = problems;

  const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
  const footerTemplate =
    '<div style="width:100%;font-size:7.5px;color:#667;text-align:center;font-family:\'DejaVu Sans\',sans-serif;">' +
    esc(footer || '') + ' &nbsp;·&nbsp; page <span class="pageNumber"></span> of <span class="totalPages"></span></div>';
  await page.pdf({
    path: output,
    format: 'A4',
    printBackground: true,
    displayHeaderFooter: true,
    headerTemplate: '<span></span>',
    footerTemplate,
    margin: { top: '16mm', bottom: '17mm', left: '14mm', right: '14mm' },
    outline: true,
    tagged: process.env.PDF_TAGGED === '1',   // tagging adds about 6 MB for 270 pages and nothing that a reader sees
  });
  await browser.close();
  const text = JSON.stringify(diag, null, 1);
  if (diagPath) fs.writeFileSync(diagPath, text);
  console.log(text);
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
