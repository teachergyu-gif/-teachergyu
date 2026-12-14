const { chromium } = require('playwright'); const path = require('path');
(async () => { const b = await chromium.launch({ args: ['--allow-file-access-from-files'] }); const p = await b.newPage();
await p.goto('file://' + path.join(__dirname, '안내.html'), { waitUntil: 'networkidle' }); await p.evaluate(() => document.fonts.ready);
await p.pdf({ path: path.join(__dirname, '안내.pdf'), preferCSSPageSize: true, printBackground: true }); await b.close(); })();
