// 시안 A 작품 정리 쪽을 주석 색만 바꿔 PNG로 찍기: node glossvar.js html out.png gv ge
const { chromium } = require('playwright');
const [html, out, gv, ge] = process.argv.slice(2);
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ deviceScaleFactor: 200 / 96, viewport: { width: 800, height: 1200 } });
  await p.goto('file://' + require('path').resolve(html));
  await p.addStyleTag({ content: `:root{--gv:${gv};--ge:${ge}}` });
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(500);
  await p.evaluate(() => window.__balance && window.__balance());
  await (await p.$$('.page'))[1].screenshot({ path: out });
  await b.close();
})();
