// 평가 결과 파일(data/eval/*.json)을 읽어 한 장짜리 보고서(data/eval/report.html)로 만든다.
// 결과 파일이 없으면 숫자를 만들지 않고 "미실행"으로 표시한다. (모의 결과 *.mock.json 은 읽지 않는다)
import fs from 'node:fs';
const D = (f) => new URL('../data/eval/' + f, import.meta.url);
const load = (f) => { try { return JSON.parse(fs.readFileSync(D(f), 'utf8')); } catch { return null; } };
const off = load('offline-results.json'), reg = load('regression-results.json');
const talk = load('talk-results.json'), view = load('view-results.json'), pick = load('pick-results.json');
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const pc = (x, d = 1) => (x == null ? '—' : (x * 100).toFixed(d) + '%');
const ci = (c) => (c && c[0] != null ? `${pc(c[0])}–${pc(c[1])}` : '—');
const bar = (label, v, color, extra = '') => `<div class="b"><div class="bl"><span>${esc(label)}</span><span>${v == null ? '—' : pc(v)}${extra ? ' <small>' + esc(extra) + '</small>' : ''}</span></div><div class="bt"><i style="width:${v == null ? 0 : (v * 100).toFixed(1)}%;background:${color}"></i></div></div>`;
const none = (t) => `<div class="empty">${t}</div>`;

let talkHtml;
if (!talk) talkHtml = none('아직 실행하지 않았어요. <code>node scripts/eval-talk.mjs</code> 실행 후 다시 만들어 주세요.');
else {
  const ms = talk.modes, names = { branch: '분기형 워크플로우(현재 방식)', full: '지식 전체 주입(이전 방식)' }, colors = { branch: '#3b82f6', full: '#94a3b8' };
  const keys = Object.keys(ms);
  const row = (k, f) => `<td>${f(ms[k])}</td>`;
  talkHtml = `<p class="meta">실측 · ${esc(talk.meta.ranAt.slice(0, 10))} · 문항 ${talk.meta.n}개 × ${talk.meta.repeat}회 · 모델 ${esc(talk.meta.model)} · 문항 상태: ${esc(talk.meta.questionSet)}</p>
  ${keys.map((k) => bar(names[k] + ' — 정확도', ms[k].accuracy, colors[k], `${ms[k].pass}/${ms[k].n} · 95% CI ${ci(ms[k].ci95)}`)).join('')}
  <table><tr><th>지표</th>${keys.map((k) => `<th>${names[k]}</th>`).join('')}</tr>
  <tr><td>답변 가능 문항 정확도</td>${keys.map((k) => row(k, (m) => pc(m.answerAccuracy))).join('')}</tr>
  <tr><td>근거 부족 문항 정확 안내율</td>${keys.map((k) => row(k, (m) => pc(m.refusalCorrect))).join('')}</tr>
  <tr><td>평균 응답 완료 시간</td>${keys.map((k) => row(k, (m) => Math.round(m.avgMs) + ' ms')).join('')}</tr>
  <tr><td>90백분위 응답 시간</td>${keys.map((k) => row(k, (m) => Math.round(m.p90Ms) + ' ms')).join('')}</tr>
  <tr><td>평균 입력 토큰</td>${keys.map((k) => row(k, (m) => Math.round(m.avgTokIn))).join('')}</tr>
  <tr><td>평균 출력 토큰</td>${keys.map((k) => row(k, (m) => Math.round(m.avgTokOut))).join('')}</tr>
  <tr><td>질문 1건당 추정 비용</td>${keys.map((k) => row(k, (m) => '$' + m.avgCostUSD.toFixed(5))).join('')}</tr></table>
  <h4>분류별 정확도(${names[keys[0]]})</h4>${Object.entries(ms[keys[0]].byCat).map(([c, v]) => bar(c, v.pass / v.n, '#3b82f6', `${v.pass}/${v.n}`)).join('')}
  <h4>실패 문항(${names[keys[0]]})</h4>${ms[keys[0]].rows.filter((r) => !r.pass).map((r) => `<div class="f"><b>${esc(r.id)}</b> ${esc(r.q)}<br><small>${esc(r.why)}</small></div>`).join('') || none('실패 문항 없음')}`;
}

let viewHtml;
if (!view) viewHtml = none('아직 실행하지 않았어요. 사진과 정답표(labels.csv)를 준비한 뒤 <code>node scripts/eval-view.mjs</code> 를 실행해 주세요.');
else viewHtml = `<p class="meta">실측 · ${esc(view.meta.ranAt.slice(0, 10))} · 사진 ${view.meta.n}장 · 정답: ${esc(view.meta.truth)}${view.meta.note ? ' · <b>' + esc(view.meta.note) + '</b>' : ''}</p>
  ${bar('전체 정확도', view.accuracy, '#10b981', `95% CI ${ci(view.ci95)}`)}
  ${view.perClass.map((c) => bar(c.label, c.n ? c.correct / c.n : null, '#10b981', `${c.correct}/${c.n}`)).join('')}
  <p class="meta">평균 응답 ${Math.round(view.avgMs)}ms · 입력 ${Math.round(view.avgTokIn)} / 출력 ${Math.round(view.avgTokOut)} 토큰 · 건당 $${view.avgCostUSD.toFixed(5)}</p>`;

let pickHtml;
if (!pick) pickHtml = none('결과 파일 없음 (<code>node scripts/eval-pick.mjs</code>)');
else {
  const t = pick.matrix.truths || pick.matrix, tr = pick.paperStyle18.truths || null;
  const blk = (name, o) => `<h4>${name} (가상 학습자 ${o.n}명, K=${pick.method.k})</h4>` + [['R0', '무작위(기댓값)', '#cbd5e1'], ['R1', 'R1 태그 매칭', '#8b5cf6'], ['R2', 'R2 이력 유사도', '#6366f1'], ['B1', 'B1 과정명 유사도(비교 기준)', '#a78bfa']].map(([k, l, c]) => bar(l, o[k].rate, c, o[k].ci ? `CI ${ci(o[k].ci)}` : '')).join('');
  pickHtml = `<p class="meta warn">⚠️ 가상 학습자 실험입니다. 실제 추천 성능이 아니며, 정답 기준마다 유리한 알고리즘이 달라 우열을 주장할 수 없어요. 실제 효과는 운영 중 👍/👎 평가로 확인합니다.</p>${blk('정답 기준 ① 태그형', t.tag)}${blk('정답 기준 ② 과정명 유사형(태그와 무관하게 생성)', t.title)}`;
}


let offHtml = none('아직 실행하지 않았어요. <code>node scripts/eval-offline.mjs</code>');
if (off) offHtml = `<p class="meta">실측 · ${esc(off.meta.ranAt.slice(0, 10))} · 문항 ${off.classification.n}개(답변 가능 문항) · ${esc(off.meta.note)}</p>
  ${bar('질문 분류 정확도(키워드 대체 경로)', off.classification.rate, '#3b82f6', `${off.classification.correct}/${off.classification.n} · 오분류 ${off.classification.wrong} · 미분류 ${off.classification.unclassified}(전체 지식으로 대체) · CI ${ci(off.classification.ci95)}`)}
  ${bar('근거 포함률 — 분기형', off.evidenceRecall.branch.rate, '#3b82f6', `${off.evidenceRecall.branch.hits}/${off.evidenceRecall.n}`)}
  ${bar('근거 포함률 — 전체 주입', off.evidenceRecall.full.rate, '#94a3b8', '기준선')}
  <table><tr><th>지표</th><th>값</th></tr>
  <tr><td>모델에 전달되는 근거 평균 크기(분기형)</td><td>${off.contextSize.avgCharsBranch.toLocaleString()}자</td></tr>
  <tr><td>모델에 전달되는 근거 평균 크기(전체 주입)</td><td>${off.contextSize.avgCharsFull.toLocaleString()}자</td></tr>
  <tr><td>컨텍스트 감소율</td><td><b>${pc(off.contextSize.reduction)}</b> (입력 토큰·비용에 비례)</td></tr>
  <tr><td>답할 수 있는 질문을 잘못 막은 비율</td><td>${off.falseRefusal.refused}/${off.falseRefusal.n}</td></tr>
  <tr><td>개인정보 마스킹 검출 / 오탐</td><td>${off.piiMasking.masked}/${off.piiMasking.positives} 검출 · 일반 문장 ${off.piiMasking.negatives - off.piiMasking.untouched}/${off.piiMasking.negatives} 훼손</td></tr></table>`;
let regHtml = none('아직 실행하지 않았어요. <code>node scripts/eval-regression.mjs</code>');
if (reg) regHtml = `<p class="meta">실측 · ${esc(reg.ranAt.slice(0, 10))}</p>${Object.entries(reg.suites).map(([k, v]) => bar(k, v.pass / Math.max(1, v.pass + v.fail), '#10b981', `${v.pass}/${v.pass + v.fail} 통과`)).join('')}<p><b>합계 ${reg.total.pass}/${reg.total.pass + reg.total.fail} 통과</b></p>`;

const html = `<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>W-SSUP 성능 평가 보고서</title>
<style>:root{--bg:#f5f6fa;--card:#fff;--tx:#0f172a;--mu:#64748b;--bd:#e2e8f0}@media(prefers-color-scheme:dark){:root{--bg:#0b1020;--card:#151b2e;--tx:#e5e9f5;--mu:#94a3b8;--bd:#263150}}
body{margin:0;background:var(--bg);color:var(--tx);font:15px/1.55 system-ui,'Pretendard',sans-serif;padding:24px 16px}main{max-width:860px;margin:auto}h1{font-size:24px}h2{font-size:18px;margin:0 0 8px}h4{margin:18px 0 6px;font-size:14px;color:var(--mu)}
.c{background:var(--card);border:1px solid var(--bd);border-radius:14px;padding:18px;margin:16px 0}.meta{color:var(--mu);font-size:13px}.warn{background:#fff7e6;color:#8a5a00;padding:8px 10px;border-radius:8px}
.b{margin:8px 0}.bl{display:flex;justify-content:space-between;gap:8px;font-size:14px}.bt{height:10px;background:var(--bd);border-radius:6px;overflow:hidden}.bt i{display:block;height:100%;border-radius:6px}
table{width:100%;border-collapse:collapse;margin:12px 0;font-size:14px}th,td{border-bottom:1px solid var(--bd);padding:6px 8px;text-align:left}.empty{color:var(--mu);padding:10px;background:var(--bg);border-radius:8px}.f{padding:6px 0;border-bottom:1px solid var(--bd);font-size:13px}code{background:var(--bg);padding:1px 5px;border-radius:4px}small{color:var(--mu)}</style></head><body><main>
<h1>W-SSUP 성능 평가 보고서</h1><p class="meta">생성 ${new Date().toISOString().slice(0, 16).replace('T', ' ')} UTC · 모든 수치는 평가 스크립트가 실제로 측정해 저장한 값이며, 결과가 없는 항목은 숫자를 표시하지 않습니다.</p>
<section class="c"><h2>🧱 AI 근거 선별·보호 계층 (API 없이 실측)</h2>${offHtml}</section>
<section class="c"><h2>✅ 자동 회귀 점검</h2>${regHtml}</section>
<section class="c"><h2>💬 TALK — 분기형 워크플로우 vs 지식 전체 주입</h2>${talkHtml}</section>
<section class="c"><h2>🖼️ VIEW — 사진 불편신고 유형 분류</h2>${viewHtml}</section>
<section class="c"><h2>🎯 PICK — 가상 학습자 실험(참고용)</h2>${pickHtml}</section></main></body></html>`;
fs.writeFileSync(D('report.html'), html);
console.log('생성: data/eval/report.html (TALK ' + (talk ? '있음' : '없음') + ', VIEW ' + (view ? '있음' : '없음') + ', PICK ' + (pick ? '있음' : '없음') + ')');
