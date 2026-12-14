// Draws Mermaid diagrams as SVG, for scripts/build_docs.py. No network is used.
//
//   node scripts/mermaid_svg.js MERMAID_MIN_JS IN.json OUT.json
//
// IN.json is a list of {id, code}. OUT.json is a list of {id, svg} or {id, error}.
// It needs the `playwright` package with its browser, and a local copy of mermaid.min.js
// (`npm pack mermaid` and unpack it: the file is package/dist/mermaid.min.js).
const { chromium } = require('playwright');
const fs = require('fs');

(async () => {
  const [lib, src, dst] = process.argv.slice(2);
  const items = JSON.parse(fs.readFileSync(src, 'utf8'));
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1100, height: 900 } });
  await page.setContent('<html><body style="background:#fff"><div id="out"></div></body></html>');
  await page.addScriptTag({ path: lib });
  // Arial is named so that the widths measured here hold in the reader's browser.
  await page.evaluate(() => mermaid.initialize({
    startOnLoad: false, securityLevel: 'strict', theme: 'default',
    fontFamily: 'Arial, Helvetica, sans-serif',
  }));
  const out = [];
  for (const it of items) {
    const r = await page.evaluate(async ([id, code]) => {
      try {
        const { svg } = await mermaid.render(id, code);
        return { id, svg };
      } catch (e) {
        return { id, error: (e.message || String(e)).slice(0, 300) };
      }
    }, [it.id, it.code]);
    out.push(r);
  }
  await browser.close();
  fs.writeFileSync(dst, JSON.stringify(out));
  const bad = out.filter(o => o.error);
  for (const b of bad) console.error('failed:', b.id, b.error);
  console.log(`${out.length - bad.length} of ${out.length} diagrams drawn`);
  process.exit(bad.length ? 1 : 0);
})();
