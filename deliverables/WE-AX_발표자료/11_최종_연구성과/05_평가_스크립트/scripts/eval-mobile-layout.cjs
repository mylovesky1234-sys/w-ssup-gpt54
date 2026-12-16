const { chromium, devices } = require('playwright');
const OUT = '/tmp/claude-0/s/608267489123/scratchpad/mob';
(async () => {
  const b = await chromium.launch();
  for (const dn of ['iPhone SE', 'iPhone 13', 'Galaxy S9+', 'Pixel 7']) {
    const ctx = await b.newContext({ ...devices[dn], deviceScaleFactor: 1 }); const p = await ctx.newPage();
    await p.addInitScript(() => { try { localStorage.setItem('w_onboarded', '1'); } catch (e) {} });
    await p.route('**/*', (r) => (new URL(r.request().url()).host === 'w-ssup-gpt54.vercel.app' || true ? r.continue() : r.abort()));
    await p.goto('http://localhost:4173/', { waitUntil: 'domcontentloaded' }); await p.waitForTimeout(1200);
    await p.fill('#uname-input', '테스트').catch(() => {}); await p.evaluate(() => { try { startApp(); } catch (e) {} }); await p.waitForTimeout(800);
    const tag = dn.replace(/\W+/g, '');
    for (const t of ['talk', 'pick', 'view']) {
      await p.evaluate((id) => { const b = [...document.querySelectorAll('.tab')].find((x) => (x.getAttribute('onclick') || '').includes("'" + id + "'")); go(id, b); }, t);
      await p.waitForTimeout(600);
      const info = await p.evaluate(() => { const W = document.documentElement.clientWidth;
        return [...document.querySelectorAll('body *')].filter((e) => { const r = e.getBoundingClientRect(); return e.offsetParent && r.width > 0 && r.right > W + 1; }).slice(0, 6).map((e) => `${e.tagName}${e.id ? '#' + e.id : ''}.${String(e.className).slice(0, 18)} r=${Math.round(e.getBoundingClientRect().right)}`); });
      console.log(dn, t, info.join(' ; ') || '넘침 없음');
      await p.screenshot({ path: `${OUT}/${tag}-fix-${t}.png`, fullPage: t === 'view' });
    }
    await ctx.close();
  }
  await b.close();
})();
