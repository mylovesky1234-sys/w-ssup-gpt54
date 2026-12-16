// 최종 모바일 점검: 6개 폭 × TALK·PICK·VIEW 가로 넘침, 입력창·탭바 겹침, 키보드(화면 높이 축소) 상황 입력창 노출,
// 길찾기·QR·사진 신고 화면 진입, AI 처리정보 패널. 외부 호출 없이 로컬 파일 + 모의 API.
// 실행: node scripts/eval-mobile-final.cjs <스크린샷폴더>  → data/eval/v2/mobile-final.json
const { chromium } = require('playwright');
const fs = require('fs');
const ROOT = __dirname + '/..';
const SHOT = process.argv[2] || '/tmp/mobile-final';
fs.mkdirSync(SHOT, { recursive: true });
const WIDTHS = [320, 360, 375, 390, 412, 430];
const rows = [];
const ok = (w, name, pass, detail = '') => rows.push({ width: w, name, pass: !!pass, detail: String(detail).slice(0, 160) });

async function open(browser, w, h) {
  const ctx = await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 2, hasTouch: true, isMobile: true });
  const p = await ctx.newPage(); const errs = [];
  p.on('pageerror', (e) => errs.push(e.message));
  await p.addInitScript(() => { try { localStorage.setItem('w_onboarded', '1'); } catch (e) {} });
  await p.route((u) => new URL(u).host !== 'app.test', (r) => r.abort());
  await p.route('http://app.test/api/chat', (r) => r.fulfill({ status: 200, contentType: 'text/event-stream', body: 'data: {"type":"content_block_delta","delta":{"text":"모의 응답입니다."}}\n\ndata: [DONE]\n\n' }));
  await p.route('http://app.test/**', (r) => {
    const u = new URL(r.request().url()); if (u.pathname.startsWith('/api/')) return u.pathname === '/api/chat' ? r.fallback() : r.fulfill({ status: 200, contentType: 'application/json', body: '{}' });
    const f = ROOT + (u.pathname === '/' ? '/index.html' : decodeURIComponent(u.pathname));
    fs.existsSync(f) ? r.fulfill({ path: f }) : r.fulfill({ status: 404, body: '' });
  });
  await p.goto('http://app.test/index.html', { waitUntil: 'domcontentloaded' }); await p.waitForTimeout(1200);
  await p.fill('#uname-input', '테스트').catch(() => {}); await p.evaluate(() => { try { startApp(); } catch (e) {} }); await p.waitForTimeout(700);
  return { ctx, p, errs };
}
const go = (p, id) => p.evaluate((id) => { const b = [...document.querySelectorAll('.tab')].find((x) => (x.getAttribute('onclick') || '').includes("'" + id + "'")); go(id, b); }, id);
// 화면 밖으로 잘리는 요소: 가로 스크롤 컨테이너(FAQ 칩 줄) 안의 요소는 의도된 스크롤이므로 제외
const overflow = (p) => p.evaluate(() => {
  const W = document.documentElement.clientWidth;
  const inScroller = (e) => { for (let a = e.parentElement; a; a = a.parentElement) { const s = getComputedStyle(a); if (/(auto|scroll)/.test(s.overflowX) && a.scrollWidth > a.clientWidth) return true; } return false; };
  const bad = [...document.querySelectorAll('.app *')].filter((e) => { const r = e.getBoundingClientRect(); return e.offsetParent && r.width > 0 && r.right > W + 1 && !inScroller(e); });
  return { pageScroll: document.documentElement.scrollWidth - W, bad: bad.slice(0, 4).map((e) => e.tagName + '.' + String(e.className).slice(0, 20)) };
});

(async () => {
  const b = await chromium.launch();
  for (const w of WIDTHS) {
    const { ctx, p, errs } = await open(b, w, 780);
    for (const t of ['talk', 'pick', 'view']) {
      await go(p, t); await p.waitForTimeout(500);
      const o = await overflow(p);
      ok(w, `${t.toUpperCase()} 가로 넘침 없음`, o.pageScroll <= 0 && o.bad.length === 0, JSON.stringify(o));
      await p.screenshot({ path: `${SHOT}/${w}-${t}.png` });
    }
    await go(p, 'talk'); await p.waitForTimeout(300);
    const geo = await p.evaluate(() => { const i = document.querySelector('#txtin').getBoundingClientRect(); const tb = document.querySelector('.tabs, .tab-bar, nav'); const t = tb ? tb.getBoundingClientRect() : { top: innerHeight }; return { inBottom: Math.round(i.bottom), tabTop: Math.round(t.top), vh: innerHeight }; });
    ok(w, 'TALK 입력창이 탭바에 가리지 않음', geo.inBottom <= geo.tabTop + 1, JSON.stringify(geo));
    // 키보드 상황: 화면 높이를 절반 가까이 줄인 뒤 입력창 포커스
    await p.setViewportSize({ width: w, height: 430 }); await p.focus('#txtin'); await p.waitForTimeout(400);
    const kb = await p.evaluate(() => { const r = document.querySelector('#txtin').getBoundingClientRect(); return { top: Math.round(r.top), bottom: Math.round(r.bottom), vh: innerHeight }; });
    ok(w, '키보드(높이 430) 상황에서 입력창 화면 안에 보임', kb.top >= 0 && kb.bottom <= kb.vh, JSON.stringify(kb));
    await p.screenshot({ path: `${SHOT}/${w}-keyboard.png` });
    await p.setViewportSize({ width: w, height: 780 }); await p.waitForTimeout(300);
    // 챗봇 응답(모의) + AI 처리정보 패널
    await p.fill('#txtin', '양자컴퓨터가 뭐야?'); await p.evaluate(() => send());
    for (let i = 0; i < 30; i++) { const t = await p.$$eval('.bbl.bot', (n) => (n[n.length - 1] ? n[n.length - 1].innerText : '')); if (/모의 응답/.test(t)) break; await p.waitForTimeout(250); }
    const chat = await p.evaluate(() => { const n = document.querySelectorAll('.bbl.bot'); const l = n[n.length - 1]; return { txt: l ? l.innerText.slice(0, 40) : '', w: l ? Math.round(l.getBoundingClientRect().right) : 0, W: document.documentElement.clientWidth }; });
    ok(w, 'TALK 응답 말풍선 화면 안에 표시', /모의 응답/.test(chat.txt) && chat.w <= chat.W, JSON.stringify(chat));
    await p.screenshot({ path: `${SHOT}/${w}-chat.png` });
    // VIEW: 길찾기 목적지 → 경로 표시, 사진 신고, QR 영역 존재
    await go(p, 'view'); await p.waitForTimeout(400);
    const v = await p.evaluate(() => ({ dest: document.querySelectorAll('.wf-dest-btn').length, qr: /QR/.test(document.querySelector('#p-view') ? document.querySelector('#p-view').innerText : ''), photo: !!document.querySelector('#p-view input[type=file]') }));
    ok(w, 'VIEW 길찾기 목적지 버튼 표시', v.dest > 0, JSON.stringify(v));
    ok(w, 'VIEW QR·사진 신고 진입 요소 존재', v.qr && v.photo, JSON.stringify(v));
    const clicked = await p.evaluate(() => { const b = document.querySelector('.wf-dest-btn'); if (!b) return false; b.click(); return true; }); await p.waitForTimeout(700);
    const o2 = await overflow(p);
    ok(w, 'VIEW 경로 화면 가로 넘침 없음', clicked && o2.pageScroll <= 0 && o2.bad.length === 0, JSON.stringify(o2));
    await p.screenshot({ path: `${SHOT}/${w}-route.png` });
    ok(w, '페이지 오류 없음', errs.length === 0, errs.join('|'));
    await ctx.close();
  }
  await b.close();
  const pass = rows.filter((r) => r.pass).length;
  const out = { ranAt: new Date().toISOString(), widths: WIDTHS, pass, total: rows.length, rows };
  fs.writeFileSync(ROOT + '/data/eval/v2/mobile-final.json', JSON.stringify(out, null, 1));
  for (const r of rows.filter((r) => !r.pass)) console.log('FAIL', r.width, r.name, r.detail);
  console.log(`모바일 최종 점검 ${pass}/${rows.length}`);
})();
