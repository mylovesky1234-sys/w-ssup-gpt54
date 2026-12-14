// 실행: node tests/e2e/feedback.e2e.cjs  (Playwright 필요, 외부 API는 모두 가짜 응답으로 대체)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const ROOT = path.join(__dirname, '..', '..');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 430, height: 900 } });
  const fb = [], tr = [], errs = []; let ok = true;
  const check = (name, cond, extra = '') => { console.log((cond ? 'PASS ' : 'FAIL ') + name + (extra ? ' | ' + extra : '')); if (!cond) ok = false; };
  await p.addInitScript(() => { try { localStorage.setItem('w_onboarded', '1'); localStorage.setItem('w_username', '테스터'); } catch (e) {} });
  p.on('pageerror', (e) => errs.push(e.message));
  await p.route('**/*', async (r) => {
    const u = new URL(r.request().url()); if (u.host !== 'app.test') return r.abort();
    const body = () => JSON.parse(r.request().postData() || '{}');
    if (u.pathname === '/api/feedback') { fb.push(body()); return r.fulfill({ json: { ok: true } }); }
    if (u.pathname === '/api/track') { tr.push(body()); return r.fulfill({ json: { ok: true } }); }
    if (u.pathname === '/api/chat') {
      if (/근거없는/.test(body().message)) return r.fulfill({ status: 200, headers: { 'Content-Type': 'text/event-stream', 'X-Workflow-Category': encodeURIComponent('범위 밖'), 'X-Answer-Mode': 'refusal' }, body: 'data: {"type":"wssup_meta","mode":"refusal"}\n\ndata: {"type":"content_block_delta","delta":{"text":"죄송해요. 담당 사무실 031-490-1257"}}\n\n' });
      return r.fulfill({ status: 200, headers: { 'Content-Type': 'text/event-stream', 'X-Workflow-Category': encodeURIComponent('결제·환불'), 'X-Sources': encodeURIComponent(JSON.stringify([{ k: '안내', n: '결제/환불/세금계산서' }, { k: '일정', n: 'ISO 45001 실무 (SSUP-056)' }])) }, body: 'data: {"type":"content_block_delta","delta":{"text":"환불은 가능해요."}}\n\n' });
    }
    if (u.pathname.startsWith('/api/')) return r.fulfill({ status: 200, body: '{}' });
    const f = path.join(ROOT, u.pathname === '/' ? 'index.html' : u.pathname);
    return fs.existsSync(f) ? r.fulfill({ body: fs.readFileSync(f), contentType: f.endsWith('.js') ? 'text/javascript' : 'text/html' }) : r.fulfill({ status: 404, body: '' });
  });
  await p.goto('http://app.test/'); await p.waitForTimeout(1200);
  await p.evaluate(() => { ['onboard-overlay', 'splash'].forEach((id) => { const e = document.getElementById(id); if (e) e.remove(); }); });
  const ask = async (q) => { await p.evaluate((q) => { document.getElementById('txtin').value = q; send(); }, q); await p.waitForTimeout(1800); };

  await ask('오늘 기분이 좋은데 노래 하나 알려줄래요 010-1234-5678');
  const lastText = await p.locator('#msgs .bbl.bot').last().innerText();
  check('AI 답변 표시', lastText.includes('환불은 가능해요'), lastText.slice(0, 60));
  const srcText = await p.locator('#msgs .src-row').last().innerText();
  check('답변 아래 참고 출처(안내·일정) 표시', srcText.includes('결제/환불/세금계산서') && srcText.includes('SSUP-056'), srcText);
  await p.locator('.msg-fb button').first().click({ timeout: 5000 });            // 👍
  await p.waitForTimeout(300);
  check('👍 → /api/feedback up + 분야', fb.length === 1 && fb[0].vote === 'up' && fb[0].cat === '결제·환불', JSON.stringify(fb[0]));

  await ask('내일 날씨 말고 재미있는 이야기 하나 해주세요');
  await p.locator('.msg-fb button').nth(1).click();             // 👎
  check('👎 → 사유 선택 폼 표시', await p.locator('.msg-fb input[type=radio]').count() === 5);
  await p.locator('.msg-fb label', { hasText: '오래된 정보' }).first().click();
  await p.locator('.msg-fb textarea').first().fill('주소가 달라요');
  await p.locator('.msg-fb button', { hasText: '보내기' }).first().click();
  await p.waitForTimeout(300);
  const down = fb.find((x) => x.vote === 'down');
  check('👎 제출 → 사유·의견·질문·분야 전송', down && down.reason === '오래된 정보' && down.comment === '주소가 달라요' && /이야기/.test(down.q) && down.cat === '결제·환불', JSON.stringify(down));

  await ask('근거없는 질문입니다');
  const rb = await p.locator('#msgs .bbl.bot').last().innerText();
  const rowAfter = await p.locator('#msgs .mrow').last().locator('.src-row').count();
  check('근거 부족 → 표준 안내(담당자 연락처), 출처 칩 없음', rb.includes('031-490-1257') && rowAfter === 0, rb.slice(0, 40));
  await p.locator('.msg-fb button').nth(0).click({ timeout: 5000 });
  await p.waitForTimeout(200);
  check('근거 부족 답변 평가는 분야 refusal 로 구분', fb.some((x) => x.vote === 'up' && x.cat === 'refusal'), JSON.stringify(fb.slice(-1)));
  await ask('셔틀버스 시간 알려줘');
  const cardSrc = await p.locator('#msgs .src-row').last().innerText();
  check('고정 안내 카드에도 출처 표시', cardSrc.includes('연수원 운영 안내 카드'), cardSrc);
  await ask('와이파이 비밀번호 알려줘');
  const wifi = await p.locator('#msgs .bbl.bot').last().innerText();
  check('와이파이 비밀번호 비공개 + 문의처 안내', !wifi.includes('1234512345') && wifi.includes('031-490-1472'), wifi.slice(0, 60));
  await p.click('#tab-pick');
  await p.waitForTimeout(300);
  await p.evaluate(() => { window.ssupLoading = function (a, b, c, cb) { cb && cb(); }; document.getElementById('ind').selectedIndex = 1; document.getElementById('job').selectedIndex = 1; doPick(); });
  await p.waitForTimeout(300);
  const det = tr.find((x) => x.event === 'pick:detail');
  check('PICK → pick:detail(업종·직무·상위 과정코드) 전송', det && det.industry && det.jobs.length && det.codes.length > 0 && det.codes.every((c) => /^SSUP-\d+$/.test(c)), JSON.stringify(det));
  const hasBasis = await p.locator('#pres details summary', { hasText: '추천 산출 근거' }).count();
  check('PICK 카드마다 산출 근거 패널 표시', hasBasis >= 1, 'cards=' + hasBasis);
  await p.locator('#pres details summary').first().click();
  const basisTxt = await p.locator('#pres details').first().innerText();
  check('산출 근거에 일치 태그·점수 공식·적합도 표시', /내 조건 태그/.test(basisTxt) && /점수 = \|내 조건/.test(basisTxt) && /적합도 =/.test(basisTxt), basisTxt.slice(0, 50).replace(/\n/g, ' '));
  if (process.argv[2]) { await p.locator('#pres').scrollIntoViewIfNeeded(); await p.screenshot({ path: process.argv[2] + '/pick-basis.png' }); }
  await p.locator('#pres .pick-fb button').first().click();
  await p.waitForTimeout(200);
  check('PICK 추천 평가 👍 → feedback cat=pick', fb.some((x) => x.cat === 'pick' && x.vote === 'up'), JSON.stringify(fb.slice(-1)));
  check('페이지 오류 없음', errs.length === 0, errs.join(';'));
  await b.close(); process.exit(ok ? 0 : 1);
})();
