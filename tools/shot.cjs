// node tools/shot.cjs out.png "/viewer.html?..." [w] [h] [js to eval] [wait ms]
const { chromium } = require('playwright'); const [, , out, url, w = 1400, h = 900, js, wait = 0] = process.argv;
(async () => { const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }); const p = await b.newPage({ viewport: { width: +w, height: +h } });
  p.on('console', (m) => { if (!/GPU stall|\[vite\]|Automatic fallback/.test(m.text())) console.log(m.type(), m.text().slice(0, 600)); }); p.on('pageerror', (e) => console.log('ERR', e.stack.slice(0, 900)));
  await p.goto('http://localhost:5199' + url); await p.waitForFunction('window.READY', null, { timeout: 50000 }); if (js) console.log(JSON.stringify(await p.evaluate(js))); await p.waitForTimeout(+wait); await p.screenshot({ path: out }); await b.close(); })().catch((e) => { console.log('FAIL', e.message.slice(0, 400)); process.exit(1); });
