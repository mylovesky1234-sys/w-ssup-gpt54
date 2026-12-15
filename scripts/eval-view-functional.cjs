// VIEW 기능 검증(길찾기 8개 건물 · 건물 검색 · QR 스캔 · 불편신고 텍스트/사진)
// 준비: 로컬 서버(정적 파일 + /api/* Edge 핸들러)가 http://localhost:4173 에서 실행 중이어야 함.
//       QR_DIR 에 qrcode·jsqr(1.4.0) 설치 + qr.y4m(가짜 카메라 영상) 준비. 신고 메일(/api/report)은 가로채서 실제 발송하지 않음.
// 실행: QR_DIR=/path node scripts/eval-view-functional.cjs [--shots 출력폴더]
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const ROOT = path.join(__dirname, '..');
const QR_DIR = process.env.QR_DIR; const SHOTS = process.argv.includes('--shots') ? process.argv[process.argv.indexOf('--shots') + 1] : null;
const rows = []; const t0 = Date.now();
const check = (area, name, ok, detail = '') => { rows.push({ area, name, result: ok ? 'PASS' : 'FAIL', detail: String(detail).slice(0, 160) }); console.log((ok ? 'PASS ' : 'FAIL ') + area + ' · ' + name + (detail ? ' | ' + String(detail).slice(0, 100) : '')); };
(async () => {
  const b = await chromium.launch({ args: ['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', '--use-file-for-fake-video-capture=' + path.join(QR_DIR, 'qr.y4m')] });
  const ctx = await b.newContext({ viewport: { width: 430, height: 932 }, deviceScaleFactor: SHOTS ? 2 : 1, permissions: ['camera'] });
  const p = await ctx.newPage(); const errs = []; p.on('pageerror', (e) => errs.push(e.message));
  const reports = [];
  await p.addInitScript(() => { try { localStorage.setItem('w_onboarded', '1'); localStorage.setItem('w_username', '홍길동'); } catch (e) {} });
  await p.route('**/*', async (r) => {
    const u = new URL(r.request().url());
    if (u.host === 'cdn.jsdelivr.net' && u.pathname.includes('jsqr')) return r.fulfill({ body: fs.readFileSync(path.join(QR_DIR, 'node_modules/jsqr/dist/jsQR.js')), contentType: 'text/javascript' });
    if (u.host !== 'localhost:4173') return r.abort();
    if (u.pathname === '/api/report') { reports.push(JSON.parse(r.request().postData() || '{}')); return r.fulfill({ json: { ok: true } }); }
    return r.continue();
  });
  await p.goto('http://localhost:4173/', { waitUntil: 'domcontentloaded' }); await p.waitForTimeout(1500);
  await p.evaluate(() => { ['onboard-overlay', 'splash'].forEach((id) => { const e = document.getElementById(id); if (e) e.remove(); }); });
  await p.click('#tab-view'); await p.waitForTimeout(600);

  // 1) 길찾기: 8개 건물 × 한국어/영어
  const keys = await p.evaluate(() => Array.from(document.querySelectorAll('.wf-dest-btn')).map((b) => b.getAttribute('data-wf')));
  check('길찾기', '목적지 버튼 8개', keys.length === 8, keys.join(','));
  for (const lang of ['ko', 'en']) {
    if (lang === 'en') await p.evaluate(() => { const bt = Array.from(document.querySelectorAll('.lang-tab')).find((x) => (x.getAttribute('onclick') || '').includes("'en'")); setLang('en', bt); });
    for (const k of keys) {
      await p.evaluate((k) => { resetWayfind(); wfGo(k); }, k); await p.waitForTimeout(150);
      const info = await p.evaluate(() => { const r = document.getElementById('wf-result'); return { shown: r && r.style.display !== 'none', steps: r ? r.querySelectorAll('.wf-step-row').length : 0, text: r ? r.innerText.slice(0, 80) : '', active: !!document.querySelector('.wf-dest-btn.active') }; });
      check('길찾기', `${lang} · ${k} 경로 단계 표시`, info.shown && info.steps >= 2 && info.active, `${info.steps}단계 · ${info.text.replace(/\n/g, ' ')}`);
      if (SHOTS && lang === 'ko' && k === '대강당') { await p.locator('#wf-result').scrollIntoViewIfNeeded(); await p.screenshot({ path: path.join(SHOTS, 'view-wayfind.png') }); }
    }
    await p.evaluate(() => { wfGo('대강당'); wfGo('대강당'); });
    check('길찾기', `${lang} · 같은 건물 다시 누르면 닫힘`, await p.evaluate(() => document.getElementById('wf-result').style.display === 'none'));
  }
  await p.evaluate(() => { const bt = Array.from(document.querySelectorAll('.lang-tab')).find((x) => (x.getAttribute('onclick') || '').includes("'ko'")); setLang('ko', bt); });
  await p.evaluate(() => { wfGo('없는건물'); });
  check('길찾기', '경로 데이터가 없는 목적지 → 안내 문구', (await p.locator('#wf-result').innerText()).length > 0, await p.locator('#wf-result').innerText());

  // 2) 건물 이름 검색(AI 안내 + 해당 건물 경로 강조) — 실제 /api/chat 호출
  await p.fill('#wf-input', '대강당'); await p.evaluate(() => aiWayFind());
  await p.waitForFunction(() => { const r = document.getElementById('ai-wf-result'); return r && !/경로 안내 중|Finding/.test(r.innerText) && r.innerText.length > 20; }, null, { timeout: 30000 }).catch(() => {});
  await p.waitForTimeout(500);
  const ai = await p.evaluate(() => ({ text: document.getElementById('ai-wf-result').innerText, active: (document.querySelector('.wf-dest-btn.active') || {}).dataset?.wf }));
  check('건물 검색', '"대강당" 입력 → AI 안내 문장 + 대강당 경로 강조', ai.text.length > 20 && ai.active === '대강당', ai.text.replace(/\n/g, ' ').slice(0, 90));

  // 3) QR: 가짜 카메라 영상(연수원 링크 QR)을 실제 jsQR로 해독
  await p.evaluate(() => { window.confirm = () => false; openQR(); });
  await p.waitForFunction(() => /인식 완료/.test((document.getElementById('qr-status') || {}).innerText || ''), null, { timeout: 15000 }).catch(() => {});
  const qs = await p.evaluate(() => document.getElementById('qr-status').innerText);
  check('QR', '카메라 영상에서 QR 해독 → 인식 결과 표시', /인식 완료/.test(qs) && qs.includes('w-ssup-gpt54.vercel.app'), qs);
  if (SHOTS) await p.screenshot({ path: path.join(SHOTS, 'view-qr.png') });
  await p.evaluate(() => { stopQR(); });
  check('QR', '닫으면 카메라 스트림 종료', await p.evaluate(() => _qrStream === null));

  // 4) 불편신고(텍스트): 유형 선택 + 내용 → /api/report 전송 내용 확인(실제 발송은 가로챔)
  await p.evaluate(() => { const t = document.getElementById('reptxt'); t.value = ''; doRep(); });
  await p.waitForTimeout(200);
  check('불편신고', '내용 없이 보내기 → 안내 문구, 전송 안 함', reports.length === 0 && (await p.locator('#repok').innerText()).length > 0, await p.locator('#repok').innerText());
  await p.locator('.repty', { hasText: '냉난방' }).click();
  await p.fill('#reptxt', '인화1관 302호 에어컨에서 물이 떨어져요');
  await p.evaluate(() => doRep()); await p.waitForTimeout(500);
  check('불편신고', '유형·내용이 그대로 전송', reports.length === 1 && reports[0].category.includes('냉난방') && reports[0].message.includes('302호'), JSON.stringify(reports[0]));
  check('불편신고', '전송 후 입력창 초기화·완료 안내', (await p.inputValue('#reptxt')) === '' && (await p.locator('#repok').innerText()).length > 0, await p.locator('#repok').innerText());

  // 5) 사진 신고: 실제 사진 → /api/chat(이미지 분석, 실제 호출) → 유형 버튼 자동 선택
  for (const [f, want] of [['site_trash_bag.jpg', '청소'], ['report_multitap.jpg', '전기'], ['report_stairs.jpg', '파손']]) {
    const fp = path.join(ROOT, 'data/eval/view', f); if (!fs.existsSync(fp)) { check('사진 신고', f + ' (사진 없음, 건너뜀)', false, '평가 사진은 저장소에 포함되지 않음'); continue; }
    await p.evaluate(() => document.querySelectorAll('.repty').forEach((b) => b.classList.remove('sel')));
    const inp = await p.evaluateHandle(() => document.getElementById("pf"));
    const st = Date.now();
    await p.evaluate(() => { const v = document.getElementById('vision-result'); v.innerHTML = ''; });
    await inp.asElement().setInputFiles(fp);
    await p.waitForFunction(() => /분석 중/.test(document.getElementById('vision-result').innerText), null, { timeout: 5000 }).catch(() => {});
    await p.waitForFunction(() => { const v = document.getElementById('vision-result'); return v && !/분석 중/.test(v.innerText); }, null, { timeout: 40000 }).catch(() => {});
    const ms = Date.now() - st;
    const sel = await p.evaluate(() => (document.querySelector('.repty.sel') || {}).textContent || '');
    const vr = await p.locator('#vision-result').innerText();
    check('사진 신고', `${f} → 유형 자동 선택(기대: ${want})`, sel.includes(want), `선택=${sel.trim() || '없음'} · ${ms}ms · ${vr.replace(/\n/g, ' ').slice(0, 70)}`);
    if (SHOTS && f === 'report_multitap.jpg') { await p.locator('#vision-result').scrollIntoViewIfNeeded(); await p.screenshot({ path: path.join(SHOTS, 'view-photo-report.png') }); }
  }
  // 6) AI가 고른 유형이 틀렸을 때 사용자가 직접 바꿀 수 있는지(마지막 사진 분석 직후 상태에서)
  {
    const before = await p.evaluate(() => (document.querySelector('.repty.sel') || {}).textContent || '');
    await p.locator('.repty', { hasText: '시설 파손' }).click();
    const after = await p.evaluate(() => Array.from(document.querySelectorAll('.repty.sel')).map((b) => b.textContent.trim()));
    if (!(await p.inputValue('#reptxt'))) await p.fill('#reptxt', '계단 타일이 들떠 있어요');
    const n0 = reports.length; await p.evaluate(() => doRep()); await p.waitForTimeout(500);
    const sent = reports[n0] || {};
    check('사진 신고', 'AI 자동 선택 후 사용자가 유형을 직접 변경 → 변경한 유형으로 전송', after.length === 1 && after[0].includes('파손') && String(sent.category || '').includes('파손'), `AI 선택=${before.trim() || '없음'} → 변경=${after.join(',')} · 전송 유형=${sent.category || '없음'}`);
  }
  check('공통', '페이지 오류 없음', errs.length === 0, errs.join(' / '));
  await b.close();
  const out = { ranAt: new Date().toISOString(), env: '로컬 서버(운영과 같은 코드) + 실제 AI 호출, 신고 메일 발송만 가로챔', seconds: Math.round((Date.now() - t0) / 1000), pass: rows.filter((r) => r.result === 'PASS').length, total: rows.length, rows,
    notes: ['길찾기는 정문 기준 고정 경로 데이터(8개 건물)를 보여 주는 방식이며 최단경로 계산(그래프)은 없음', 'QR은 크롬 가짜 카메라 영상으로 검증(실제 휴대폰 카메라 검증은 별도)', '카카오 지도·외부 CDN은 이 환경에서 차단되어 지도 그림은 검증하지 않음'] };
  fs.mkdirSync(path.join(ROOT, 'data/eval/v2'), { recursive: true });
  fs.writeFileSync(path.join(ROOT, 'data/eval/v2/view-functional.json'), JSON.stringify(out, null, 1));
  console.log(`\n${out.pass}/${out.total} PASS → data/eval/v2/view-functional.json`);
})();
