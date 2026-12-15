// 실행: node tests/e2e/admin.e2e.cjs [스크린샷 폴더]  — 관리자 화면(시연 모드 / 로그인 / 빈 데이터)을 확인한다.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const ROOT = path.join(__dirname, '..', '..');
const OUT = process.argv[2];
let ok = true;
const check = (n, c, x = '') => { console.log((c ? 'PASS ' : 'FAIL ') + n + (x ? ' | ' + x : '')); if (!c) ok = false; };
const days = (n) => Array.from({ length: n }, (_, i) => ({ date: new Date(Date.UTC(2026, 11, 14 - (n - 1 - i))).toISOString().slice(0, 10), counts: {} }));

async function open(b, url, handler, vp) {
  const p = await b.newPage({ viewport: vp || { width: 1280, height: 900 } });
  const errs = []; p.on('pageerror', (e) => errs.push(e.message));
  await p.route('**/*', async (r) => {
    const u = new URL(r.request().url()); if (u.host !== 'app.test') return r.abort();
    const h = handler && (await handler(u, r)); if (h) return;
    const f = path.join(ROOT, u.pathname); return fs.existsSync(f) ? r.fulfill({ body: fs.readFileSync(f), contentType: f.endsWith('.js') ? 'text/javascript' : 'text/html' }) : r.fulfill({ status: 404, body: '' });
  });
  await p.goto('http://app.test' + url); await p.waitForTimeout(500); p.errs = errs; return p;
}
(async () => {
  const b = await chromium.launch();
  // 1) 시연 모드
  let p = await open(b, '/admin.html?demo=1');
  check('시연 모드: 경고 배너 표시', await p.locator('#demoBanner').isVisible());
  check('시연 모드: 로그인 없이 KPI 표시', (await p.locator('#kpiMain .kpi').count()) === 4);
  check('시연 모드: 범위 라벨이 시연 샘플', (await p.locator('#scope').innerText()) === '시연 샘플');
  if (OUT) await p.screenshot({ path: path.join(OUT, 'admin-overview-demo.png'), fullPage: true });
  await p.click('#nav a[data-v=ai]'); await p.waitForTimeout(200);
  const ai = await p.locator('#kpiAi').innerText();
  check('AI 성능 KPI 8종 표시', (await p.locator('#kpiAi .kpi').count()) === 8 && /평균 응답 완료시간/.test(ai) && /API 오류율/.test(ai) && /대체 처리율/.test(ai));
  if (OUT) await p.screenshot({ path: path.join(OUT, 'admin-ai-demo.png'), fullPage: true });
  check('페이지 오류 없음(시연)', p.errs.length === 0, p.errs.join(';'));
  await p.close();

  // 2) 로그인 → 실제(모의) 데이터, 빈 데이터는 "—"
  let loggedIn = false, summaryCalls = 0;
  p = await open(b, '/admin.html', async (u, r) => {
    if (u.pathname === '/api/admin/login') { const pw = JSON.parse(r.request().postData()).password; if (pw === 'good') { loggedIn = true; await r.fulfill({ json: { token: '9999999999999.sig' } }); } else await r.fulfill({ status: 401, json: { error: '비밀번호가 올바르지 않습니다.' } }); return true; }
    if (u.pathname === '/api/admin/summary') { summaryCalls++; if (r.request().headers().authorization !== 'Bearer 9999999999999.sig') { await r.fulfill({ status: 401, json: {} }); return true; }
      await r.fulfill({ json: { enabled: true, scope: 'production', range: { from: '2026-12-08', to: '2026-12-14' }, total: {}, days: days(7), feedback: [], unresolved: [], reports: [] } }); return true; }
  });
  check('인증 전에는 로그인 화면만 보임', await p.locator('#loginView').isVisible() && !(await p.locator('#appView').isVisible()));
  await p.fill('#pw', 'bad'); await p.click('#loginBtn'); await p.waitForTimeout(300);
  check('잘못된 비밀번호 → 오류 문구', (await p.locator('#loginErr').innerText()).includes('올바르지 않'));
  await p.fill('#pw', 'good'); await p.click('#loginBtn'); await p.waitForTimeout(600);
  check('로그인 성공 → 대시보드, 운영 데이터 표시', loggedIn && await p.locator('#appView').isVisible() && (await p.locator('#scope').innerText()) === '운영 데이터' && summaryCalls >= 1);
  await p.click('#nav a[data-v=ai]'); await p.waitForTimeout(200);
  const kv = await p.locator('#kpiAi .kpi .v').allInnerTexts();
  check('데이터가 없으면 비율·평균은 "—" (임의 숫자 없음)', kv[0] === '—' && kv[1] === '—' && kv[2] === '—' && kv[4] === '—' && kv[5] === '—', JSON.stringify(kv));
  if (OUT) await p.screenshot({ path: path.join(OUT, 'admin-ai-empty.png'), fullPage: true });
  await p.close();

  // 3) 모바일
  p = await open(b, '/admin.html?demo=1', null, { width: 390, height: 844 });
  const overflow = await p.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 2);
  check('모바일: 가로 스크롤 없음', !overflow);
  if (OUT) await p.screenshot({ path: path.join(OUT, 'admin-mobile-demo.png'), fullPage: false });
  await b.close(); process.exit(ok ? 0 : 1);
})();
