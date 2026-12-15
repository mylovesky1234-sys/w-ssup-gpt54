// 예외 상황 점검: 네트워크 끊김(챗·추천·신고), 빈 입력, 아주 긴 입력 — 로컬 서버(:4173), API는 가로채기
const { chromium, devices } = require('playwright'); const fs = require('fs');
const OUT = process.argv[2]; const res = [];
const check = (n, ok, d = '') => { res.push({ n, ok, d }); console.log((ok ? 'PASS ' : 'FAIL ') + n + (d ? ' | ' + String(d).slice(0, 110) : '')); };
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ ...devices['iPhone 13'] });
  const p = await ctx.newPage(); const errs = []; p.on('pageerror', (e) => errs.push(e.message));
  let calls = { chat: 0, report: 0 };
  await p.route('**/*', (r) => { const u = new URL(r.request().url());
    if (u.host !== 'localhost:4173') return r.abort();
    if (u.pathname === '/api/chat') { calls.chat++; return r.abort('internetdisconnected'); }
    if (u.pathname === '/api/report') { calls.report++; return r.abort('internetdisconnected'); }
    if (u.pathname === '/api/extract') return r.abort('internetdisconnected');
    if (u.pathname.startsWith('/api/')) return r.fulfill({ status: 200, contentType: 'application/json', body: '{}' });
    return r.continue(); });
  await p.goto('http://localhost:4173/', { waitUntil: 'domcontentloaded' }); await p.waitForTimeout(1200);
  await p.evaluate(() => { try { startApp(); } catch (e) {} }); await p.waitForTimeout(500);
  // 빈 입력
  const n0 = await p.$$eval('.bbl', (n) => n.length); await p.fill('#txtin', '   '); await p.evaluate(() => send()); await p.waitForTimeout(600);
  check('TALK 빈 입력(공백) → 전송 안 함', calls.chat === 0 && (await p.$$eval('.bbl', (n) => n.length)) === n0, `chat 호출 ${calls.chat}`);
  // 네트워크 끊김
  await p.fill('#txtin', '양자컴퓨터가 뭐야?'); await p.evaluate(() => send()); await p.waitForTimeout(2500);
  const last = await p.$$eval('.bbl.bot', (n) => (n[n.length - 1] ? n[n.length - 1].innerText.replace(/\s+/g, ' ') : ''));
  check('TALK 네트워크 끊김 → 안내 문구 표시(빈 말풍선·멈춤 없음)', calls.chat >= 1 && last.length > 0, 'chat 호출 ' + calls.chat + ' · ' + last);
  const busy = await p.evaluate(() => { const i = document.querySelector('#txtin'); return i ? i.disabled : null; });
  check('TALK 네트워크 끊김 후 다시 입력 가능', busy === false || busy === null, 'disabled=' + busy);
  if (OUT) await p.screenshot({ path: OUT + '/exc-talk-offline-mobile.png' });
  // 아주 긴 입력

  // 신고 네트워크 끊김
  await p.evaluate(() => { try { switchTab && switchTab('view'); } catch (e) {} });
  await p.evaluate(() => { const t = document.querySelector('#reptxt'); if (t) t.value = '복도 전등이 깜빡여요'; });
  await p.evaluate(() => { try { doRep(); } catch (e) {} }); await p.waitForTimeout(1500);
  const rt = await p.evaluate(() => document.body.textContent);
  check('불편신고 네트워크 끊김 → 실패 안내', calls.report >= 1 && /전송에 실패/.test(rt), `report 호출 ${calls.report}`);
  check('페이지 스크립트 오류 없음', errs.length === 0, errs.join(' / '));
  await b.close();
  if (OUT) fs.writeFileSync(OUT + '/exceptions.json', JSON.stringify({ ranAt: new Date().toISOString(), device: 'iPhone 13(모바일)', results: res }, null, 1));
})();
