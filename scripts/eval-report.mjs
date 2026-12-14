// 평가 결과(data/eval/*.json)를 읽어 보고서(data/eval/report.html)와 발표용 요약(data/eval/poster-summary.md)을 만든다.
// 결과 파일이 없으면 숫자를 만들지 않고 "미실행"으로 표시한다. 모의 결과(*.mock.json)는 읽지 않는다.
// 사용: node scripts/eval-report.mjs
import fs from 'node:fs';
const MOCKDEMO = process.env.EVAL_REPORT_MOCK === '1'; // 레이아웃 점검용(모의 파일 사용, 출력에 '모의' 워터마크)
const D = (f) => new URL('../data/eval/' + f, import.meta.url);
const load = (f) => { try { return JSON.parse(fs.readFileSync(D(MOCKDEMO ? f.replace('.json', '.mock.json') : f), 'utf8')); } catch { return null; } };
const talk = load('talk-results.json'), pick = load('pick-truth-results.json'), view = load('view-results.json');
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const pc = (x, d = 1) => (x == null || Number.isNaN(x) ? '—' : (x * 100).toFixed(d) + '%');
const pp = (x) => (x == null ? '—' : (x >= 0 ? '+' : '') + (x * 100).toFixed(1) + '%p');
const ci = (c) => (c && c[0] != null ? `${pc(c[0])}–${pc(c[1])}` : '—');
const nf = (x, d = 0) => (x == null ? '—' : Number(x).toLocaleString('ko-KR', { maximumFractionDigits: d, minimumFractionDigits: d }));
const usd = (x) => (x == null ? '—' : '$' + x.toFixed(5));
const krw = (x) => (x == null ? '—' : '약 ' + (x * 1450).toFixed(2) + '원');
const none = (t) => `<div class="empty">${t}</div>`;
const C = { a: '#3b5bdb', b: '#adb5bd', c: '#7048e8', d: '#0ca678', r: '#e8590c' };
function bars(items, max = 1) { // items: [label, value, color, note]
  return '<div class="bars">' + items.map(([l, v, col, note]) => `<div class="b"><div class="bl"><span>${esc(l)}</span><b>${v == null ? '—' : pc(v)}${note ? ' <small>' + esc(note) + '</small>' : ''}</b></div><div class="bt"><i style="width:${v == null ? 0 : Math.max(0, Math.min(100, (v / max) * 100)).toFixed(1)}%;background:${col}"></i></div></div>`).join('') + '</div>';
}
const kpi = (label, val, sub, col = C.a) => `<div class="kpi" style="border-top:4px solid ${col}"><div class="kl">${esc(label)}</div><div class="kv">${val}</div><div class="ks">${sub || ''}</div></div>`;
const summary = []; // poster-summary.md 줄
const lim = [];

// ── TALK ──────────────────────────────────────────────
let talkHtml = '', talkN = '—';
if (!talk || !talk.modes.branch) talkHtml = none('아직 실행하지 않았어요. 내 PC에서 <code>node scripts/eval-talk.mjs</code> 실행 후 다시 만들어 주세요.');
else {
  const b = talk.modes.branch, f = talk.modes.full, cp = talk.compare, cls = b.classification;
  talkN = `${talk.meta.n}문항${talk.meta.repeat > 1 ? ' × ' + talk.meta.repeat + '회' : ''}`;
  talkHtml += `<p class="meta">${talk.meta.dataKind === 'real-measured' ? '실측' : '<b style="color:#e03131">모의(실측 아님)</b>'} · ${esc(talk.meta.ranAt.slice(0, 10))} · ${talkN} · 모델 ${esc(talk.meta.model)} · ${esc(talk.meta.pricing)}</p>`;
  talkHtml += '<div class="kpis">' +
    kpi('최종 답변 정확도(분기형)', pc(b.accuracy), `${b.pass}/${b.n} · 95% CI ${ci(b.ci95)}`) +
    kpi('미사용 문항(holdout) 정확도', pc(b.holdout.accuracy), `${b.holdout.pass}/${b.holdout.n} · 개선 이후 새로 만든 문항`, C.c) +
    (cls ? kpi('질문 유형 분류 정확도', pc(cls.top2), `근거 선택 기준(top-2) · top-1 ${pc(cls.top1)} · n=${cls.n}`, C.d) : '') +
    (cp ? kpi('입력 토큰 절감', pc(cp.inputTokenReduction), `${nf(f.avgTokIn)} → ${nf(b.avgTokIn)} tok/건`, C.r) + kpi('API 비용 절감', pc(cp.costReduction), `${usd(f.avgCostUSD)} → ${usd(b.avgCostUSD)} /건`, C.r) : '') +
    kpi('평균 응답시간', nf(b.avgMs / 1000, 2) + '초', `p90 ${nf(b.p90Ms / 1000, 2)}초${f ? ' · 전체주입 ' + nf(f.avgMs / 1000, 2) + '초' : ''}`, C.b) + '</div>';
  if (f) {
    const row = (l, g, fmt = pc) => `<tr><td>${l}</td><td>${fmt(g(b))}</td><td>${fmt(g(f))}</td></tr>`;
    talkHtml += `<h3>분기형 워크플로우 vs 지식 전체 주입 (같은 문항·같은 모델)</h3><table><tr><th>항목</th><th>분기형(현재)</th><th>전체 주입(이전)</th></tr>
      ${row('전체 정확도', (m) => m.accuracy)}${row('답변형 정확도', (m) => m.answer.accuracy)}${row('근거 없는 질문 거절 정확도', (m) => m.refuse.accuracy)}
      ${row('holdout 정확도', (m) => m.holdout.accuracy)}${row('과정·일정 제외 정확도', (m) => m.excludingCourse.accuracy)}
      ${row('평균 응답시간(ms)', (m) => m.avgMs, (x) => nf(x))}${row('p90 응답시간(ms)', (m) => m.p90Ms, (x) => nf(x))}${row('첫 글자까지(ms)', (m) => m.avgFirstMs, (x) => nf(x))}
      ${row('평균 입력 토큰', (m) => m.avgTokIn, (x) => nf(x))}${row('평균 출력 토큰', (m) => m.avgTokOut, (x) => nf(x))}${row('1건당 API 비용', (m) => m.avgCostUSD, usd)}${row('1,000건당 비용', (m) => m.avgCostUSD * 1000, (x) => '$' + x.toFixed(2))}</table>`;
    talkHtml += `<div class="two"><div><h4>정확도</h4>${bars([['분기형 전체', b.accuracy, C.a], ['전체 주입 전체', f.accuracy, C.b], ['분기형 답변형', b.answer.accuracy, C.a], ['전체 주입 답변형', f.answer.accuracy, C.b], ['분기형 거절형', b.refuse.accuracy, C.a], ['전체 주입 거절형', f.refuse.accuracy, C.b]])}</div>
      <div><h4>1건당 입력 토큰 (전체 주입 = 100%)</h4>${bars([['전체 주입', 1, C.b, nf(f.avgTokIn) + ' tok'], ['분기형', b.avgTokIn / f.avgTokIn, C.a, nf(b.avgTokIn) + ' tok']])}
      <p class="note">정확도 차이 ${pp(cp.accuracyDiffPt)} (상대 ${pc(cp.accuracyRel)}) · 답변형 ${pp(cp.answerDiffPt)} · 거절형 ${pp(cp.refuseDiffPt)} · 과정·일정 제외 ${pp(cp.exCourseDiffPt)}<br>정답 여부가 갈린 문항: 분기형만 정답 ${cp.discordant.branchOnlyPass}개 / 전체 주입만 정답 ${cp.discordant.fullOnlyPass}개 · McNemar p=${cp.discordant.mcnemarP.toFixed(3)} ${cp.discordant.mcnemarP < 0.05 ? '(유의)' : '(통계적으로 유의하지 않음)'}</p></div></div>`;
    summary.push(`- TALK 최종 답변 정확도: 분기형 ${pc(b.accuracy)} (${b.pass}/${b.n}) vs 전체 주입 ${pc(f.accuracy)} (${f.pass}/${f.n}), 차이 ${pp(cp.accuracyDiffPt)}, McNemar p=${cp.discordant.mcnemarP.toFixed(3)}`);
    summary.push(`- TALK 답변형 ${pc(b.answer.accuracy)} vs ${pc(f.answer.accuracy)} / 거절형 ${pc(b.refuse.accuracy)} vs ${pc(f.refuse.accuracy)} / holdout(미사용 ${b.holdout.n}문항) ${pc(b.holdout.accuracy)}`);
    summary.push(`- TALK 1건당 입력 토큰 ${nf(f.avgTokIn)} → ${nf(b.avgTokIn)} (${pc(cp.inputTokenReduction)} 절감), 비용 ${usd(f.avgCostUSD)} → ${usd(b.avgCostUSD)} (${pc(cp.costReduction)} 절감), 평균 응답 ${nf(f.avgMs)}ms → ${nf(b.avgMs)}ms (${pc(cp.latencyReduction)} 단축)`);
  } else summary.push(`- TALK 최종 답변 정확도(분기형): ${pc(b.accuracy)} (${b.pass}/${b.n}) — 전체 주입 비교는 미실행`);
  if (cls) {
    summary.push(`- TALK 질문 유형 분류 정확도: ${pc(cls.top2)} (근거 선택 top-2, n=${cls.n}) / top-1 ${pc(cls.top1)} / 분류 방식 ${Object.entries(cls.source).map(([k, v]) => `${k} ${v}`).join(', ')}`);
    const cats = Object.keys(cls.byCat);
    talkHtml += `<h3>질문 유형 분류 정확도</h3><p class="note">${esc(cls.note)} 분류 방식: ${Object.entries(cls.source).map(([k, v]) => `${k === 'llm' ? 'LLM 분류' : k === 'keyword' ? '키워드 보정' : k} ${v}건`).join(' · ')}</p>
      <div class="two"><div>${bars(cats.map((c) => [c + ` (${cls.byCat[c].top2}/${cls.byCat[c].n})`, cls.byCat[c].top2 / cls.byCat[c].n, C.d]))}</div>
      <div><h4>혼동행렬 (행=정답 유형, 열=시스템이 첫 번째로 고른 유형)</h4>${matrixHtml(cls.matrixTop1)}</div></div>`;
  }
  const cats = Object.keys(b.byCat);
  talkHtml += `<h3>유형별 최종 답변 정확도</h3><table><tr><th>유형</th><th>문항</th><th>분기형</th>${f ? '<th>전체 주입</th>' : ''}</tr>${cats.map((c) => `<tr><td>${esc(c)}</td><td>${b.byCat[c].n}</td><td>${pc(b.byCat[c].pass / b.byCat[c].n)}</td>${f ? `<td>${f.byCat[c] ? pc(f.byCat[c].pass / f.byCat[c].n) : '—'}</td>` : ''}</tr>`).join('')}</table>`;
  const fails = b.rows.filter((r) => !r.pass);
  talkHtml += `<h3>분기형 오답 문항 (${fails.length}개)</h3>` + (fails.length ? `<table><tr><th>ID</th><th>유형</th><th>질문</th><th>사유</th></tr>${fails.map((r) => `<tr><td>${r.id}</td><td>${esc(r.cat)}</td><td>${esc(r.q)}</td><td>${esc(r.why)}</td></tr>`).join('')}</table>` : '<p>없음</p>');
  lim.push(`TALK 정답은 연수원 안내 지식(api/chat.js)에서 뽑은 키워드 포함 여부로 자동 채점했어요(키워드가 맞아도 설명이 어색한 경우는 잡지 못함). 문항은 초안이며 연수원 담당자 검수 전이에요.`);
  lim.push(`TALK T01~T42는 이전 측정 후 오답 원인 분석에 쓰인 문항이라 낙관적일 수 있어요. 일반화 성능은 holdout(T43~) 결과를 기준으로 봐야 해요.`);
  if (f) lim.push('지식 전체 주입 방식에는 과정 일정 DB 검색이 없어 과정·일정 문항에서 불리해요. 그래서 "과정·일정 제외" 정확도도 함께 표시했어요.');
  lim.push('응답시간은 측정한 PC의 네트워크·시간대에 따라 달라지고, 비용은 공개 단가 기준 추정치예요(실제 청구액과 다를 수 있음).');
}
function matrixHtml(m) {
  const rows = Object.keys(m), cols = Object.keys(m[rows[0]] || {}).filter((c) => rows.some((r) => m[r][c]));
  const max = Math.max(1, ...rows.flatMap((r) => cols.map((c) => m[r][c])));
  return `<div class="mx"><table class="mxt"><tr><th></th>${cols.map((c) => `<th>${esc(c)}</th>`).join('')}</tr>${rows.filter((r) => cols.some((c) => m[r][c])).map((r) => `<tr><th>${esc(r)}</th>${cols.map((c) => { const v = m[r][c]; const a = v / max; return `<td style="background:${r === c ? `rgba(12,166,120,${0.12 + a * 0.75})` : v ? `rgba(232,89,12,${0.12 + a * 0.6})` : '#fff'}">${v || ''}</td>`; }).join('')}</tr>`).join('')}</table></div>`;
}

// ── PICK ──────────────────────────────────────────────
let pickHtml = '';
if (!pick) pickHtml = none('아직 실행하지 않았어요. <code>node scripts/pick-label.mjs</code>(정답 만들기, 내 PC) → <code>node scripts/eval-pick-truth.mjs</code> 실행 후 다시 만들어 주세요.');
else {
  const s = pick.summary, m = pick.meta, cp = pick.compare;
  pickHtml += `<p class="meta">${esc(m.dataKind)} · ${esc(m.ranAt.slice(0, 10))} · 가상 학습자 ${m.evaluated}명 · 과정 ${m.courses}개 · K=${m.k} · 정답 평균 ${nf(m.avgTruthSize, 1)}개/명 · 정답: ${esc(m.truthSource)} · 판정자 ${esc(m.judge?.judgeModel)} ${m.judge?.runs}회 다수결(판정 일치도 ${pc(m.judge?.meanAgreementJaccard)})</p>`;
  pickHtml += `<table><tr><th>방식</th><th>HitRate@${m.k}</th><th>Precision@${m.k}</th><th>Recall@${m.k}</th></tr>${['Random', 'R1', 'R2'].map((a) => `<tr><td><b>${a}</b> <small>${esc(m.algorithms[a])}</small></td>${['hit', 'precision', 'recall'].map((k) => `<td>${pc(s[a][k].mean)}<br><small>${ci(s[a][k].ci95)}</small></td>`).join('')}</tr>`).join('')}</table>`;
  pickHtml += '<div class="three">' + ['hit', 'precision', 'recall'].map((k) => `<div><h4>${{ hit: 'HitRate', precision: 'Precision', recall: 'Recall' }[k]}@${m.k}</h4>${bars([['Random', s.Random[k].mean, C.b], ['R1 업종·직무', s.R1[k].mean, C.a], ['R2 수강이력', s.R2[k].mean, C.c]], Math.max(s.R1[k].mean, s.R2[k].mean, s.Random[k].mean, 0.01))}</div>`).join('') + '</div>';
  const cmp = (n, l) => { const c = cp[n]; return `<tr><td>${l}</td>${['hit', 'precision', 'recall'].map((k) => `<td>${pp(c[k].diff)} <small>(${c[k].ratio ? c[k].ratio.toFixed(1) + '배' : '—'}) CI ${ci(c[k].ci95).replace(/%/g, '')}</small></td>`).join('')}</tr>`; };
  pickHtml += `<h3>개선 효과 (차이 %p, 배수, 차이의 95% CI)</h3><table><tr><th>비교</th><th>HitRate</th><th>Precision</th><th>Recall</th></tr>${cmp('R1_vs_Random', 'R1 vs Random')}${cmp('R2_vs_Random', 'R2 vs Random')}${cmp('R2_vs_R1', 'R2 vs R1')}</table>`;
  pickHtml += `<h3>직무별 HitRate@${m.k}</h3><table><tr><th>직무</th><th>명</th><th>Random</th><th>R1</th><th>R2</th></tr>${Object.entries(pick.byJob).map(([j, v]) => `<tr><td>${esc(j)}</td><td>${v.n}</td><td>${pc(v.Random / v.n)}</td><td>${pc(v.R1 / v.n)}</td><td>${pc(v.R2 / v.n)}</td></tr>`).join('')}</table>`;
  summary.push(`- PICK(가상 학습자 ${m.evaluated}명, K=${m.k}) HitRate@${m.k}: Random ${pc(s.Random.hit.mean)} / R1 ${pc(s.R1.hit.mean)} / R2 ${pc(s.R2.hit.mean)}`);
  summary.push(`- PICK Precision@${m.k}: Random ${pc(s.Random.precision.mean)} / R1 ${pc(s.R1.precision.mean)} / R2 ${pc(s.R2.precision.mean)} · Recall@${m.k}: ${pc(s.Random.recall.mean)} / ${pc(s.R1.recall.mean)} / ${pc(s.R2.recall.mean)}`);
  summary.push(`- PICK 무작위 대비 HitRate: R1 ${cp.R1_vs_Random.hit.ratio ? cp.R1_vs_Random.hit.ratio.toFixed(1) + '배' : '—'}, R2 ${cp.R2_vs_Random.hit.ratio ? cp.R2_vs_Random.hit.ratio.toFixed(1) + '배' : '—'}`);
  lim.push(`PICK 학습자는 실제 개인이 아닌 가상 프로필 ${m.profiles}명이에요. 정답은 추천 코드·과정 태그를 보지 않는 별도 판정자(${esc(m.judge?.judgeModel)})가 과정명만 보고 ${m.judge?.runs}회 독립 판정한 다수결이며, ${/검수 완료/.test(m.truthSource) ? '사람이 한 번 더 검수했어요' : '사람 검수 전이에요'}. 과정 정보가 과정명뿐이라 판정에 한계가 있어요.`);
  lim.push('R1·R2는 동점이 많을 때 과정 코드 순으로 순위를 정해서, 같은 태그를 가진 과정이 많으면 상위 5개가 요구와 무관하게 정해질 수 있어요(개선 과제).');
}

// ── VIEW ──────────────────────────────────────────────
let viewHtml = '';
if (!view) viewHtml = none('아직 실행하지 않았어요. 사진과 labels.csv를 준비한 뒤 <code>node scripts/eval-view.mjs</code> 실행 후 다시 만들어 주세요.');
else {
  viewHtml += `<p class="meta">실측 · ${esc(view.meta.ranAt.slice(0, 10))} · 사진 ${view.meta.images}장 · 모델 ${esc(view.meta.model)} · 정답: ${esc(view.meta.truth)} · ${esc(view.meta.rule)} ${view.meta.note ? '· <b>' + esc(view.meta.note) + '</b>' : ''}</p>`;
  viewHtml += '<div class="kpis">' + kpi('자동분류 정확도', pc(view.accuracy), `${view.rows.filter((r) => r.pass).length}/${view.meta.n} · 95% CI ${ci(view.ci95)}`) + kpi('Macro-F1', pc(view.macroF1), '6개 유형 평균', C.c) + kpi('평균 분석시간', nf(view.avgMs / 1000, 2) + '초', `p90 ${nf(view.p90Ms / 1000, 2)}초`, C.b) + kpi('1장당 비용', usd(view.avgCostUSD), krw(view.avgCostUSD), C.r) + '</div>';
  viewHtml += `<div class="two"><div><h4>유형별 정확도(재현율)</h4>${bars(view.perClass.map((c) => [`${c.label} (${c.correct}/${c.n})`, c.recall, C.d]))}<table><tr><th>유형</th><th>장</th><th>재현율</th><th>정밀도</th><th>F1</th></tr>${view.perClass.map((c) => `<tr><td>${esc(c.label)}</td><td>${c.n}</td><td>${pc(c.recall)}</td><td>${pc(c.precision)}</td><td>${pc(c.f1)}</td></tr>`).join('')}</table></div><div><h4>혼동행렬 (행=정답, 열=AI 분류)</h4>${matrixHtml(view.matrix)}</div></div>`;
  summary.push(`- VIEW 사진 ${view.meta.n}장 자동분류 정확도 ${pc(view.accuracy)} (Macro-F1 ${pc(view.macroF1)}), 평균 분석시간 ${nf(view.avgMs / 1000, 2)}초`);
  summary.push(`- VIEW 유형별: ${view.perClass.map((c) => `${c.label} ${c.correct}/${c.n}`).join(', ')}`);
  lim.push('VIEW 정답은 사람이 사진을 보고 붙인 라벨이에요. 사진 수가 유형당 10장 내외라 유형별 정확도의 오차 범위가 커요.');
}

const env = `<table><tr><th>항목</th><th>내용</th></tr>
<tr><td>평가 대상</td><td>현재 W-SSUP 저장소 소스코드 그대로(api/chat.js, pick-engine.js, courses-2026.js, index.html 규칙). 논문 실험 결과는 사용하지 않음</td></tr>
<tr><td>답변 모델</td><td>${esc(talk?.meta.model || view?.meta.model || 'claude-haiku-4-5-20251001')} (운영과 동일)</td></tr>
<tr><td>실행 환경</td><td>${esc([talk?.meta.platform, talk?.meta.node || view?.meta.node].filter(Boolean).join(' · ') || '—')} · 운영 서버가 아닌 평가 PC에서 같은 코드를 직접 실행</td></tr>
<tr><td>TALK 데이터</td><td>${talk ? `평가 문항 ${talk.meta.n}개 (답변형·근거 없음 거절형, 11개 유형) · 정답 키워드 자동 채점` : '미실행'}</td></tr>
<tr><td>PICK 데이터</td><td>${pick ? `가상 학습자 ${pick.meta.profiles}명 · 2026 과정 ${pick.meta.courses}개 · 독립 판정자 정답` : '미실행'}</td></tr>
<tr><td>VIEW 데이터</td><td>${view ? `사진 ${view.meta.images}장 (6개 유형) · 사람 라벨` : '미실행'}</td></tr>
<tr><td>통계</td><td>정확도 95% 신뢰구간(Wilson), PICK은 부트스트랩 2000회, TALK 방식 비교는 McNemar 검정</td></tr></table>`;

const html = `<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>W-SSUP 성능평가 결과</title>
<style>body{font-family:-apple-system,"Malgun Gothic","Apple SD Gothic Neo",sans-serif;margin:0;background:#f4f6fb;color:#1f2430}main{max-width:1180px;margin:0 auto;padding:28px 18px 60px}h1{font-size:28px;margin:0 0 4px}h2{font-size:22px;margin:34px 0 10px;padding-left:10px;border-left:6px solid #3b5bdb}h3{font-size:17px;margin:22px 0 8px}h4{font-size:14px;margin:6px 0;color:#495057}.meta{color:#5c677d;font-size:13px}.card{background:#fff;border-radius:14px;padding:18px 20px;box-shadow:0 1px 3px rgba(0,0,0,.06)}.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin:12px 0}.kpi{background:#fff;border-radius:12px;padding:12px 14px;box-shadow:0 1px 3px rgba(0,0,0,.07)}.kl{font-size:12.5px;color:#5c677d}.kv{font-size:28px;font-weight:800;margin:4px 0}.ks{font-size:12px;color:#6c757d}table{border-collapse:collapse;width:100%;background:#fff;font-size:13.5px;margin:6px 0}th,td{border:1px solid #e3e7ef;padding:6px 8px;text-align:left;vertical-align:top}th{background:#f1f3f9}.bars .b{margin:7px 0}.bl{display:flex;justify-content:space-between;font-size:13px}.bt{height:12px;background:#e9ecf3;border-radius:6px;overflow:hidden}.bt i{display:block;height:100%;border-radius:6px}.two{display:grid;grid-template-columns:1fr 1fr;gap:18px}.three{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-top:10px}.note{font-size:12.5px;color:#5c677d}.empty{background:#fff;border:1px dashed #adb5bd;border-radius:12px;padding:18px;color:#6c757d}.mx{overflow-x:auto}.mxt td{text-align:center;min-width:34px}.mxt th{font-size:12px}ul{font-size:14px;line-height:1.7}code{background:#eef1f8;padding:1px 5px;border-radius:4px}.wm{color:#e03131;font-weight:800}@media(max-width:760px){.two,.three{grid-template-columns:1fr}}</style></head><body><main>
<h1>W-SSUP AI 성능평가 결과 ${MOCKDEMO ? '<span class="wm">[모의 데이터 — 레이아웃 점검용, 실측 아님]</span>' : ''}</h1><p class="meta">생성 ${new Date().toISOString().slice(0, 16).replace('T', ' ')} UTC · 측정하지 않은 항목은 숫자 없이 "미실행"으로 표시</p>
<h2>1. 실험 환경 및 평가 방법</h2>${env}
<h2>2. TALK — 질의응답 (분기형 워크플로우)</h2>${talkHtml}
<h2>3. PICK — 맞춤 과정 추천</h2>${pickHtml}
<h2>4. VIEW — 불편신고 사진 자동분류</h2>${viewHtml}
<h2>5. 실험의 한계</h2><ul>${lim.map((l) => `<li>${esc(l)}</li>`).join('') || '<li>실행된 평가가 없어요.</li>'}</ul>
</main></body></html>`;
const outHtml = MOCKDEMO ? new URL('../data/eval/report.mock.html', import.meta.url) : D('report.html');
fs.writeFileSync(outHtml, html);
const md = `# W-SSUP 성능평가 핵심 수치 (포스터·발표용)${MOCKDEMO ? '\n\n**[모의 데이터 — 실측 아님]**' : ''}\n\n생성: ${new Date().toISOString().slice(0, 10)} · 출처: data/eval/*-results.json (실측 파일만 사용)\n\n${summary.join('\n') || '- 아직 실행된 평가가 없어요.'}\n\n## 한계 (포스터 하단 각주용)\n${lim.map((l) => '- ' + l).join('\n')}\n`;
fs.writeFileSync(MOCKDEMO ? new URL('../data/eval/poster-summary.mock.md', import.meta.url) : D('poster-summary.md'), md);
console.log('저장:', outHtml.pathname, '/ poster-summary' + (MOCKDEMO ? '.mock' : '') + '.md');
console.log(md);
