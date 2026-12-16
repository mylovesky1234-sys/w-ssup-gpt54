const { chromium } = require('playwright');
const fs = require('fs');
const ROOT = '/home/user/w-ssup-gpt54';
const results = [];
const ok = (name, cond, detail = '') => { results.push({ name, pass: !!cond, detail }); };

async function newPage(browser, opts = {}) {
  const ctx = await browser.newContext({ viewport: { width: 430, height: 1000 } });
  const p = await ctx.newPage();
  const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  p.calls = { chat: [], report: [], extract: [] };
  if (opts.fixedDate) {
    await p.addInitScript((iso) => {
      const Real = Date, off = new Real(iso).getTime() - Real.now();
      class D extends Real { constructor(...a) { if (a.length) super(...a); else super(Real.now() + off); } static now() { return Real.now() + off; } }
      window.Date = D;
    }, opts.fixedDate);
  }
  await p.route(u => new URL(u).host !== 'app.test', r => r.abort());
  await p.route('http://app.test/api/chat', async r => {
    p.calls.chat.push(JSON.parse(r.request().postData() || '{}'));
    if (opts.chat === 500) return r.fulfill({ status: 500, body: '{"error":"x"}' });
    r.fulfill({ status: 200, contentType: 'text/event-stream', body: 'data: {"type":"content_block_delta","delta":{"text":"모의 응답입니다."}}\n\ndata: [DONE]\n\n' });
  });
  await p.route('http://app.test/api/extract', async r => {
    p.calls.extract.push(JSON.parse(r.request().postData() || '{}'));
    if (opts.extract === 500) return r.fulfill({ status: 500, body: '{}' });
    r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ industry: '서비스업', jobs: ['영업·마케팅', '계층·리더십'] }) });
  });
  await p.route('http://app.test/api/report', async r => {
    p.calls.report.push(JSON.parse(r.request().postData() || '{}'));
    r.fulfill({ status: opts.report === 500 ? 500 : 200, contentType: 'application/json', body: '{"ok":true}' });
  });
  await p.route('http://app.test/**', r => {
    const u = new URL(r.request().url());
    if (u.pathname.startsWith('/api/')) return r.fallback();
    const f = ROOT + (u.pathname === '/' ? '/index.html' : decodeURIComponent(u.pathname));
    fs.existsSync(f) ? r.fulfill({ path: f }) : r.fulfill({ status: 404, body: '' });
  });
  await p.goto('http://app.test/index.html', { waitUntil: 'domcontentloaded' });
  await p.waitForTimeout(1200);
  await p.evaluate(() => { try { startApp(); } catch (e) {} });
  await p.waitForTimeout(500);
  return { p, errs };
}

async function ask(p, text) {
  const before = await p.$$eval('.bbl.bot', n => n.length);
  await p.fill('#txtin', text);
  await p.evaluate(() => send());
  await p.waitForFunction(n => document.querySelectorAll('.bbl.bot').length > n, before, { timeout: 8000 }).catch(() => {});
  for (let i = 0; i < 20; i++) { const t = await p.$$eval('.bbl.bot', n => (n[n.length - 1] ? n[n.length - 1].innerText.trim() : '')); if (t) break; await p.waitForTimeout(250); }
  await p.waitForTimeout(400);
  return p.$$eval('.bbl.bot', n => (n[n.length - 1] ? n[n.length - 1].innerText.replace(/\s+/g, ' ') : ''));
}

(async () => {
  const browser = await chromium.launch();

  // ── 평일(월) TALK
  { const { p, errs } = await newPage(browser, { fixedDate: '2026-12-14T10:00:00+09:00' });
    let a = await ask(p, '셔틀버스 시간표 알려줘'); ok('TALK 셔틀 카드', /08:30/.test(a) && /09:10|초지역/.test(a), a.slice(0, 60));
    a = await ask(p, '와이파이 비밀번호 알려줘'); ok('TALK 와이파이 비밀번호 비공개(문의 안내)', !/1234512345/.test(a) && /안내데스크|031-490-1472/.test(a), a.slice(0, 60));
    a = await ask(p, '식단표 알려줘'); ok('TALK 식단(평일) 월요일 식단', /월요일 식단/.test(a) && !/주말/.test(a), a.slice(0, 70));
    const nChat = p.calls.chat.length;
    a = await ask(p, '양자컴퓨터가 뭐야?'); ok('TALK 모르는 질문 → /api/chat 호출·응답 표시', /모의 응답입니다/.test(a) && p.calls.chat.length === nChat + 1, a.slice(0, 60));
    const last = p.calls.chat[p.calls.chat.length - 1];
    ok('TALK 요청 형식(message/history/simple=false)', last && typeof last.message === 'string' && Array.isArray(last.history) && last.simple === false);
    ok('TALK 페이지 오류 없음', errs.length === 0, errs.join('|')); }

  // ── 주말(토) 식단
  { const { p, errs } = await newPage(browser, { fixedDate: '2026-12-19T12:00:00+09:00' });
    const a = await ask(p, '식단표 알려줘'); ok('TALK 식단(토요일) → 주말 안내+다음 주 월요일', /다음 주 월요일 식단/.test(a) && /주말/.test(a) && !/토요일 식단/.test(a), a.slice(0, 90));
    ok('주말 페이지 오류 없음', errs.length === 0, errs.join('|')); }
  { const { p } = await newPage(browser, { fixedDate: '2026-12-20T12:00:00+09:00' });
    const a = await ask(p, '식단 알려줘'); ok('TALK 식단(일요일) → 다음 주 월요일', /다음 주 월요일 식단/.test(a), a.slice(0, 60)); }

  // ── 챗봇 서버 오류
  { const { p } = await newPage(browser, { chat: 500 });
    const a = await ask(p, '양자컴퓨터가 뭐야?'); ok('TALK 서버 500 → 오류 안내 표시(화면 안 깨짐)', a.length > 5, a.slice(0, 80)); }

  // ── PICK
  { const { p, errs } = await newPage(browser, { fixedDate: '2026-12-14T10:00:00+09:00' });
    await p.evaluate(() => { const t = [...document.querySelectorAll('button')].find(b => /PICK/.test(b.textContent)); if (t) t.click(); });
    await p.waitForTimeout(300);
    const jobOpts = await p.$$eval('#job option', x => x.map(o => o.value));
    const tags14 = ['경영·전략','영업·마케팅','HR·교육','회계·재무','연구·개발(R&D)','생산·품질','IT·소프트웨어','계층·리더십','설비·자동화','스마트공장·제조AI','안전·환경','구매·물류','전기·전자','기계·금형'];
    const missing = tags14.filter(t => !jobOpts.includes(t));
    ok('PICK 직무 선택지에 14개 태그가 모두 있음', missing.length === 0, '없는 항목: ' + missing.join(', '));
    await p.selectOption('#ind', '제조업'); await p.selectOption('#job', '설비·자동화');
    await p.evaluate(() => doPick());
    await p.waitForFunction(() => document.querySelectorAll('#pres .ccard').length >= 1, null, { timeout: 8000 }).catch(() => {});
    let n = await p.$$eval('#pres .ccard', x => x.length);
    ok('PICK 업종·직무 선택 → 카드 3장', n === 3, `cards=${n}`);
    const t1 = await p.$eval('#pres', x => x.innerText.replace(/\s+/g, ' '));
    ok('PICK 카드에 과정 정보·개강 표시', /과정 정보/.test(t1) && /개강/.test(t1), t1.slice(100, 200));
    ok('PICK 연말: 개강 표시가 비정상(undefined/NaN) 아님', !/undefined|NaN|null/.test(t1));
    await p.selectOption('#ind', '서비스업'); await p.selectOption('#job', '생산·품질');
    await p.evaluate(() => doPick());
    await p.waitForTimeout(2500);
    const t2 = await p.$eval('#pres', x => x.innerText.replace(/\s+/g, ' '));
    const titles2 = await p.$$eval('#pres .ccard', x => x.map(c => c.innerText.split('\n').find(l => l.startsWith('SSUP-')) || ''));
    ok('PICK 서비스업은 제조 전용 과정 제외(결과 있거나 안내문)', /일치 태그|찾지 못했어요/.test(t2), t2.slice(80, 190));
    // 자연어 (AI 성공)
    await p.fill('#nl-input', '서비스업 영업 팀장입니다. 영업과 리더십 과정 추천해주세요');
    await p.evaluate(() => doNLPick());
    await p.waitForFunction(() => document.querySelectorAll('#nl-result .ccard').length >= 1, null, { timeout: 12000 }).catch(() => {});
    const nl1 = await p.$eval('#nl-result', x => x.innerText.replace(/\s+/g, ' '));
    ok('PICK 자연어(AI 추출 성공) → 조건 표시 + 카드', /인식한 조건\(AI\)/.test(nl1) && (await p.$$eval('#nl-result .ccard', x => x.length)) >= 1, nl1.slice(0, 90));
    ok('PICK 자연어 /api/extract 호출됨', p.calls.extract.length === 1);
    ok('PICK 페이지 오류 없음', errs.length === 0, errs.join('|')); }
  { const { p } = await newPage(browser, { extract: 500 });
    await p.evaluate(() => { const t = [...document.querySelectorAll('button')].find(b => /PICK/.test(b.textContent)); if (t) t.click(); });
    await p.fill('#nl-input', '저는 제조업 품질 담당자입니다');
    await p.evaluate(() => doNLPick());
    await p.waitForFunction(() => document.querySelectorAll('#nl-result .ccard').length >= 1, null, { timeout: 15000 }).catch(() => {});
    const nl2 = await p.$eval('#nl-result', x => x.innerText.replace(/\s+/g, ' '));
    ok('PICK 자연어(AI 실패) → 키워드 대체로 결과 표시', /인식한 조건\(키워드\)/.test(nl2) && /생산·품질/.test(nl2), nl2.slice(0, 90)); }
  { const { p } = await newPage(browser, { fixedDate: '2026-12-14T10:00:00+09:00' });
    await p.evaluate(() => { const t = [...document.querySelectorAll('button')].find(b => /PICK/.test(b.textContent)); if (t) t.click(); });
    await p.evaluate(() => swUser('ex', document.getElementById('utab-ex')));
    const opts = await p.$$eval('#vl option', x => x.length);
    ok('PICK 기존 연수생: 가상 연수생 18명 목록', opts === 19, `options=${opts}`);
    let allOk = 0, hits = 0;
    for (let i = 1; i <= 18; i++) {
      await p.selectOption('#vl', String(i));
      await p.evaluate(() => doPick2());
      await p.waitForFunction(() => document.querySelectorAll('#pres2 .ccard').length >= 1, null, { timeout: 8000 }).catch(() => {});
      const t = await p.$eval('#pres2', x => x.innerText.replace(/\s+/g, ' '));
      if (/수강 이력/.test(t) && /검증/.test(t) && !/undefined|NaN/.test(t)) allOk++;
      if (/포함됩니다/.test(t)) hits++;
    }
    ok('PICK 가상 연수생 18명 모두 화면 정상', allOk === 18, `ok=${allOk}/18`);
    ok('PICK 가상 연수생 숨김과정 적중(HitRate@5 화면표시)', hits === 8, `hits=${hits}/18`); }

  // ── 불편신고
  { const { p } = await newPage(browser);
    await p.evaluate(() => { document.getElementById('reptxt').value = '3층 화장실 불이 안 켜져요'; });
    await p.evaluate(() => doRep());
    await p.waitForTimeout(600);
    const okTxt = await p.$eval('#repok', x => x.textContent);
    ok('불편신고 전송 성공 → /api/report 호출·완료 메시지', p.calls.report.length === 1 && p.calls.report[0].message.includes('화장실') && okTxt.length > 0, okTxt);
    await p.evaluate(() => { document.getElementById('reptxt').value = ''; });
    await p.evaluate(() => doRep());
    ok('불편신고 빈 내용 → 전송 안 함', p.calls.report.length === 1); }
  { const { p } = await newPage(browser, { report: 500 });
    await p.evaluate(() => { document.getElementById('reptxt').value = '테스트'; });
    await p.evaluate(() => doRep());
    await p.waitForTimeout(600);
    const t = await p.$eval('#repok', x => x.textContent);
    ok('불편신고 서버 오류 → 실패 안내', /실패/.test(t), t); }

  await browser.close();
  let fail = 0;
  for (const r of results) { if (!r.pass) fail++; console.log((r.pass ? 'PASS' : 'FAIL') + '  ' + r.name + (r.detail ? '  | ' + String(r.detail).slice(0, 110) : '')); }
  console.log(`\n${results.length - fail}/${results.length} passed`);
})();
