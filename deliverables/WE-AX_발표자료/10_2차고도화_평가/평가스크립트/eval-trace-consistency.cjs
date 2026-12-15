// AI 처리정보 패널 = 서버가 실제로 보낸 값(헤더·wssup_trace)과 일치하는지 (로컬 서버 + 실제 API, 3문항)
const { chromium } = require('playwright'); const fs = require('fs');
const OUT = process.argv[2]; const res = [];
const check = (n, ok, d = '') => { res.push({ n, ok, d }); console.log((ok ? 'PASS ' : 'FAIL ') + n + (d ? ' | ' + String(d).slice(0, 160) : '')); };
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 420, height: 900 } });
  const errs = []; p.on('pageerror', (e) => errs.push(e.message));
  let last = null;
  p.on('response', async (r) => { if (new URL(r.url()).pathname === '/api/chat') { const h = r.headers(); let body = ''; try { body = await r.text(); } catch (e) {}
    const tr = body.split('\n').filter((l) => l.startsWith('data:')).map((l) => { try { return JSON.parse(l.slice(5)); } catch (e) { return {}; } }).find((j) => j.type === 'wssup_trace');
    last = { cat: decodeURIComponent(h['x-workflow-category'] || ''), cls: h['x-classify-source'] || '', src: h['x-sources'] ? JSON.parse(decodeURIComponent(h['x-sources'])) : [], tr }; } });
  await p.route('**/*', (r) => (new URL(r.request().url()).host === 'localhost:4173' ? r.continue() : r.abort()));
  await p.goto('http://localhost:4173/', { waitUntil: 'domcontentloaded' }); await p.waitForTimeout(1200);
  await p.evaluate(() => { try { startApp(); } catch (e) {} }); await p.waitForTimeout(500);
  for (const [label, q] of [['분야 분류(한국어)', '진도율이 안 올라가요'], ['범위 밖', '감사합니다 영어로 번역해줘'], ['외국어(중국어)', '咖啡厅星期五几点关门？ (请用中文回答。)']]) {
    last = null; const n = await p.$$eval('details.ai-trace', (x) => x.length);
    await p.fill('#txtin', q); await p.evaluate(() => send());
    await p.waitForFunction((k) => document.querySelectorAll('details.ai-trace').length > k, n, { timeout: 30000 }).catch(() => {});
    await p.waitForTimeout(800);
    const panel = await p.$$eval('details.ai-trace', (x) => { const d = x[x.length - 1]; if (!d) return ''; d.open = true; return d.textContent.replace(/\s+/g, ' '); });
    if (!last) { const bt = await p.$$eval('.bbl.bot', (n) => (n[n.length - 1] ? n[n.length - 1].innerText.replace(/\s+/g, ' ') : '')); check(label + ': 서버 응답 수집', false, 'API 호출 없음(화면 내장 답변) · ' + bt); continue; }
    const cats = last.cat && last.cat !== 'full' && last.cat !== '범위 밖' ? last.cat.split(',') : [];
    const catOk = cats.length ? cats.every((c) => panel.includes(c)) : true;
    const clsTxt = last.cls === 'llm' ? 'AI 분류' : last.cls === 'keyword' ? '키워드 규칙' : last.cls === 'full' ? '분류 불확실' : '';
    const clsOk = !clsTxt || panel.includes(clsTxt);
    const routeOk = last.cat === '범위 밖' ? true : last.tr && (last.tr.route === 'branch' ? panel.includes('분야별 지식만 선별') : panel.includes('안내 자료 전체'));
    const srcOk = last.src.every((s) => panel.includes(s.n));
    const chkOk = !last.tr || (last.tr.refused ? /근거 부족|표준 안내/.test(panel) : true);
    check(`${label}: 패널 = 서버 실제값`, catOk && clsOk && routeOk && srcOk && chkOk, `서버[분류=${last.cat}, 방식=${last.cls || '-'}, 경로=${last.tr ? last.tr.route : '-'}, 거절=${last.tr ? last.tr.refused : '-'}, 출처=${last.src.map((s) => s.n).join('/')}] · 패널: ${panel.slice(0, 200)}`);
  }
  check('페이지 오류 없음', errs.length === 0, errs.join(' / '));
  if (OUT) { await p.screenshot({ path: OUT + '/trace-panel.png', fullPage: false }); fs.writeFileSync(OUT + '/trace-consistency.json', JSON.stringify({ ranAt: new Date().toISOString(), results: res }, null, 1)); }
  await b.close();
})();
