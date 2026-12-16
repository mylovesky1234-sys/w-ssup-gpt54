const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const embed = require('./embed.cjs');
const DIR = process.argv[2]; const only = process.argv[3];
(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ deviceScaleFactor: 2, viewport: { width: 1600, height: 1200 } });
  const page = await ctx.newPage();
  page.on('console', m => { if (m.type() === 'error') console.log('console:', m.text()); });
  await page.goto('file://' + path.resolve(__dirname, 'page.html'));
  const files = fs.readdirSync(DIR).filter(f => f.endsWith('.mmd') && (!only || f.startsWith(only))).sort();
  for (const f of files) {
    const src = fs.readFileSync(path.join(DIR, f), 'utf8');
    const svg = await page.evaluate(async (src) => {
      await document.fonts.load('16px "Noto Sans KR"', src.replace(/<[^>]+>/g, ''));
      await document.fonts.load('bold 16px "Noto Sans KR"', src.replace(/<[^>]+>/g, ''));
      await document.fonts.ready;
      mermaid.initialize({ startOnLoad: false, securityLevel: 'loose', theme: 'base',
        fontFamily: "'Noto Sans KR', 'Malgun Gothic', 'Apple SD Gothic Neo', sans-serif",
        themeVariables: { fontFamily: "'Noto Sans KR', 'Malgun Gothic', 'Apple SD Gothic Neo', sans-serif", fontSize: '15px',
          primaryColor: '#EEF2FF', primaryBorderColor: '#4C6EF5', primaryTextColor: '#1f2937', lineColor: '#475569',
          clusterBkg: '#F8FAFC', clusterBorder: '#94A3B8', edgeLabelBackground: '#FFFFFF' },
        flowchart: { htmlLabels: true, curve: 'basis', nodeSpacing: 40, rankSpacing: 50, padding: 14, wrappingWidth: 400 } });
      const { svg } = await mermaid.render('g' + Math.random().toString(36).slice(2), src);
      const c = document.getElementById('c'); c.innerHTML = svg;
      const el = c.querySelector('svg'); const vb = el.viewBox.baseVal;
      el.setAttribute('width', Math.ceil(vb.width)); el.setAttribute('height', Math.ceil(vb.height)); el.style.maxWidth = 'none';
      await new Promise(r => setTimeout(r, 200));
      return new XMLSerializer().serializeToString(el);
    }, src);
    const base = f.replace(/\.mmd$/, '');
    // standalone svg: add white background + xml header
    let out = svg.replace(/^<svg /, '<svg xmlns:xlink="http://www.w3.org/1999/xlink" ');
    if (!/xmlns="http:\/\/www.w3.org\/2000\/svg"/.test(out)) out = out.replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" ');
    out = out.replace(/(<svg[^>]*>)/, '$1<rect width="100%" height="100%" fill="#ffffff"/>');
    const em = embed(out); fs.writeFileSync(path.join(DIR, base + '.svg'), '<?xml version="1.0" encoding="UTF-8"?>\n' + em.svg); console.log('  font subsets', em.n);
    const el = await page.$('#c');
    await el.screenshot({ path: path.join(DIR, base + '.png') });
    const bb = await el.boundingBox();
    console.log('ok', f, Math.round(bb.width), 'x', Math.round(bb.height));
  }
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
