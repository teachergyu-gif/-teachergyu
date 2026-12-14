// node render.js  → 시안*.html 을 PDF로 (playwright 필요)
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
(async () => {
  const D = __dirname;
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage();
  for (const f of fs.readdirSync(D).filter(f => /\.html$/.test(f) && (process.argv.length < 3 || process.argv.slice(2).some(a => f.includes(a))))) {
    await p.goto('file://' + path.join(D, f), { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    const squeezed = await p.evaluate(() => window.__balance ? window.__balance() : 0);
    const spread = await p.evaluate(() => window.__spread ? window.__spread() : []);
    // 넘침 검사: 본문이 쪽 밖으로 나가면 알림
    const over = await p.evaluate(() => [...document.querySelectorAll('.page')].map((pg, i) => {
      const r = pg.getBoundingClientRect(); const bad = [];
      pg.querySelectorAll('.body > *, .body .q, .body .ex, .wing').forEach(e => { const q = e.getBoundingClientRect(); if (q.bottom > r.bottom - 18 * 3.78) bad.push((e.className || e.tagName) + ':' + Math.round((q.bottom - r.top) / 3.78) + 'mm'); });
      return bad.length ? `p${i + 1} ` + bad.join(', ') : '';
    }).filter(Boolean));
    console.log(f, 'squeezed', squeezed, 'spread(mm)', JSON.stringify(spread), over.length ? 'OVER ' + over.join(' | ') : 'fit');
    await p.pdf({ path: path.join(D, f.replace('.html', '.pdf')), preferCSSPageSize: true, printBackground: true });
  }
  await b.close();
})();
