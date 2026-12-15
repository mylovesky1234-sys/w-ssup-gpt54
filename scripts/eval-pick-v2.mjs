// PICK 2차 평가: Random · BM25(텍스트) · R1 · R2 · R3(하이브리드) — 엔진 단독 + 실제 서비스 흐름(End-to-End)
// 사용: node scripts/eval-pick-v2.mjs [--no-e2e] [--k 5]
// 데이터: 개발(가중치 튜닝) = data/eval/pick/profiles.json + truth.json(기존 50명, 기준선 보존)
//         독립 평가 = data/eval/pick/profiles-new.json + truth-new.json(신규 30명, 튜닝에 사용 안 함)
// 결과: data/eval/v2/pick-v2-results.json, pick-v2-rows.csv, pick-v2-weights.csv
// 공정성: 모든 방식에 같은 후보군(업종 규칙 + 수강 과정·같은 이름 과정 제외)·같은 K. 각 방식의 원래 출력이 후보군을 벗어났는지 코드로 검사하고(위반 수 기록) 후보군 안의 상위 K개로 평가한다.
import './load-env.mjs';
import fs from 'node:fs';
import vm from 'node:vm';
import { performance } from 'node:perf_hooks';

const args = Object.fromEntries(process.argv.slice(2).reduce((a, x, i, arr) => (x.startsWith('--') ? [...a, [x.slice(2), arr[i + 1] && !arr[i + 1].startsWith('--') ? arr[i + 1] : true]] : a), []));
const K = Number(args.k) || 5;
const E2E = !args['no-e2e'];
const ctx = {}; vm.createContext(ctx);
for (const f of ['courses-2026.js', 'pick-engine.js', 'pick-r3.js']) vm.runInContext(fs.readFileSync(new URL('../' + f, import.meta.url), 'utf8'), ctx);
const { SSUPPick, SSUPPickR3, SSUP_ANNUAL } = ctx;
const C = SSUP_ANNUAL;
const rd = (f) => JSON.parse(fs.readFileSync(new URL('../data/eval/pick/' + f, import.meta.url), 'utf8'));
const truthOf = (f) => Object.fromEntries(rd(f).items.map((x) => [x.id, new Set(x.truth)]));
const DEV = { profiles: rd('profiles.json').profiles, truth: truthOf('truth.json'), name: '기존 50명(개발·튜닝용)' };
const TEST = { profiles: rd('profiles-new.json').profiles, truth: truthOf('truth-new.json'), name: '신규 30명(독립 평가)' };

// ── 지표 ──
function poolOf(p) { return SSUPPickR3.candidates(C, { industry: p.industry, history: p.history }).map((c) => c.code); }
function metricsOf(list, G, poolSet) {
  const top = list.slice(0, K); const rel = top.map((c) => (G.has(c) ? 1 : 0)); const hits = rel.reduce((s, x) => s + x, 0);
  const gIn = [...G].filter((c) => poolSet.has(c)).length;
  const dcg = rel.reduce((s, r, i) => s + r / Math.log2(i + 2), 0); let idcg = 0; for (let i = 0; i < Math.min(K, gIn); i++) idcg += 1 / Math.log2(i + 2);
  const first = rel.indexOf(1);
  return { hit: hits ? 1 : 0, precision: hits / K, recall: G.size ? hits / G.size : 0, ndcg: idcg ? dcg / idcg : 0, mrr: first >= 0 ? 1 / (first + 1) : 0, returned: top.length };
}
const tagsOf = Object.fromEntries(C.map((c) => [c.code, c.tags]));
function ild(list) { // 목록 내 다양성 = 1 − 평균 태그 Jaccard
  const t = list.slice(0, K); if (t.length < 2) return null; let s = 0, n = 0;
  for (let i = 0; i < t.length; i++) for (let j = i + 1; j < t.length; j++) { const A = new Set(tagsOf[t[i]]), B = new Set(tagsOf[t[j]]); const inter = [...A].filter((x) => B.has(x)).length; const uni = new Set([...A, ...B]).size; s += uni ? 1 - inter / uni : 0; n++; }
  return s / n;
}
let seed = 20261215; const rnd = () => ((seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296);
const _rc = {}; const randCache = (id, pool, G, ps) => (_rc[id] ||= randomExpected(pool, G, ps));
function randomExpected(pool, G, poolSet) { // 무작위 K개 기대값(몬테카를로 3,000회, 고정 시드)
  const acc = { hit: 0, precision: 0, recall: 0, ndcg: 0, mrr: 0 }; const R = 3000;
  for (let r = 0; r < R; r++) { const a = [...pool]; for (let i = 0; i < K; i++) { const j = i + Math.floor(rnd() * (a.length - i)); [a[i], a[j]] = [a[j], a[i]]; } const m = metricsOf(a, G, poolSet); for (const k in acc) acc[k] += m[k] / R; }
  return { ...acc, returned: K };
}

// ── 방식 ──
const BIG = 999;
const ALGS = {
  BM25: (u) => SSUPPickR3.recommendByText(C, u, { n: BIG }).map((x) => x.course.code),
  R1: (u) => SSUPPick.recommendByTags(C, { industry: u.industry, jobs: u.jobs }, { n: BIG, upcomingOnly: false, exclude: u.history }).map((x) => x.course.code),
  R2: (u) => SSUPPick.recommendByHistory(C, u.history, { n: BIG, upcomingOnly: false, industry: u.industry }).map((x) => x.course.code),
  R3: (u, w) => SSUPPickR3.recommendHybrid(C, u, { n: BIG, weights: w }).map((x) => x.course.code)
};
function runAlg(name, u, w, poolSet) {
  const t = performance.now(); const raw = ALGS[name](u, w); const ms = performance.now() - t;
  const violations = raw.filter((c) => !poolSet.has(c)).length;
  return { list: raw.filter((c) => poolSet.has(c)).slice(0, K), violations, ms };
}
const userOf = (p, jobs, industry) => ({ industry: industry === undefined ? p.industry : industry, jobs, history: p.history, need: p.need });
const engineUser = (p) => userOf(p, p.job === '기타' ? [] : [p.job]);

function evalSet(set, w, users = engineUser, algs = ['BM25', 'R1', 'R2', 'R3']) {
  return set.profiles.map((p) => {
    const G = set.truth[p.id] || new Set(); const pool = poolOf(p); const ps = new Set(pool); const u = users(p);
    const row = { id: p.id, job: p.job, industry: p.industry, hasHistory: p.history.length > 0, truthN: G.size, truthInPool: [...G].filter((c) => ps.has(c)).length, poolN: pool.length, Random: algs.length > 1 ? randCache(p.id, pool, G, ps) : null };
    for (const a of algs) { const r = runAlg(a, u, w, ps); row[a] = { ...metricsOf(r.list, G, ps), ild: ild(r.list), violations: r.violations, ms: r.ms, list: r.list }; }
    return row;
  }).filter((r) => r.truthN);
}
const MET = ['hit', 'precision', 'recall', 'ndcg', 'mrr'];
const mean = (a) => (a.length ? a.reduce((s, x) => s + x, 0) / a.length : null);
function boot(v, B = 2000) { if (!v.length) return [null, null]; const bs = []; for (let b = 0; b < B; b++) { let s = 0; for (let i = 0; i < v.length; i++) s += v[Math.floor(rnd() * v.length)]; bs.push(s / v.length); } bs.sort((a, b) => a - b); return [bs[Math.floor(0.025 * B)], bs[Math.floor(0.975 * B)]]; }
function summarize(rows, algs) {
  const out = {};
  for (const a of ['Random', ...algs]) {
    const R = rows.filter((r) => r[a]); out[a] = { n: R.length };
    for (const m of MET) { const v = R.map((r) => r[a][m]); out[a][m] = { mean: mean(v), ci95: boot(v) }; }
    if (a !== 'Random') { out[a].ild = mean(R.map((r) => r[a].ild).filter((x) => x != null)); out[a].coverage = new Set(R.flatMap((r) => r[a].list)).size; out[a].violations = R.reduce((s, r) => s + r[a].violations, 0); out[a].avgMs = mean(R.map((r) => r[a].ms)); out[a].emptyLists = R.filter((r) => !r[a].list.length).length; }
  }
  return out;
}
function paired(rows, a, b, m) { const v = rows.map((r) => r[a][m] - r[b][m]); return { diff: mean(v), ci95: boot(v) }; }

// ── 1) 가중치 최적화: 기존 50명(개발용)에서만, 0.1 간격 격자, 목적함수 NDCG@5 평균(동률이면 P@5) ──
const grid = [];
for (let a = 0; a <= 10; a++) for (let b = 0; a + b <= 10; b++) { const g = 10 - a - b; grid.push({ a: a / 10, b: b / 10, g: g / 10 }); }
const wRows = grid.map((w) => { const rows = evalSet(DEV, w, engineUser, ['R3']); return { ...w, ndcg: mean(rows.map((r) => r.R3.ndcg)), precision: mean(rows.map((r) => r.R3.precision)), hit: mean(rows.map((r) => r.R3.hit)) }; });
wRows.sort((x, y) => y.ndcg - x.ndcg || y.precision - x.precision);
const W = { a: wRows[0].a, b: wRows[0].b, g: wRows[0].g };
console.log(`가중치(개발 50명 NDCG@5 최대): α=${W.a} β=${W.b} γ=${W.g} (NDCG ${wRows[0].ndcg.toFixed(3)})`);

// ── 2) 엔진 단독 평가 (가중치 고정) ──
const ALL = ['BM25', 'R1', 'R2', 'R3'];
const devRows = evalSet(DEV, W), testRows = evalSet(TEST, W);
// R3 구성요소 제거(Ablation) — 독립 평가 30명, 같은 가중치 비율에서 요소만 끔
const abl = {};
for (const [name, w] of Object.entries({ 'S_tag만': { a: 1, b: 0, g: 0 }, 'S_history만': { a: 0, b: 1, g: 0 }, 'S_text만': { a: 0, b: 0, g: 1 }, 'tag+history': { a: W.a, b: W.b, g: 0 }, 'tag+text': { a: W.a, b: 0, g: W.g }, 'history+text': { a: 0, b: W.b, g: W.g }, '전체(R3)': W })) {
  const rows = evalSet(TEST, w, engineUser, ['R3']); abl[name] = Object.fromEntries(MET.map((m) => [m, mean(rows.map((r) => r.R3[m]))]));
}
// 민감도: 독립 30명에서 모든 격자 가중치의 성능 분포(참고용, 가중치 선택에는 쓰지 않음)
const sens = grid.map((w) => { const rows = evalSet(TEST, w, engineUser, ['R3']); return { ...w, ndcg: mean(rows.map((r) => r.R3.ndcg)), precision: mean(rows.map((r) => r.R3.precision)) }; });

// ── 3) End-to-End: 자연어 입력 → /api/extract(실제 LLM, 실패 시 화면과 같은 키워드 규칙) → 추천 ──
let e2e = null;
if (E2E && process.env.ANTHROPIC_API_KEY) {
  const { default: extract } = await import('../api/extract.js');
  const html = fs.readFileSync(new URL('../index.html', import.meta.url), 'utf8');
  const rulesSrc = html.slice(html.indexOf('var NL_JOB_RULES'), html.indexOf('function nlExtract(text)'));
  const ectx = {}; vm.createContext(ectx); vm.runInContext(rulesSrc, ectx);
  const ext = {};
  for (const p of [...DEV.profiles, ...TEST.profiles]) {
    const text = `${p.industry}, ${p.years}년차입니다. ${p.need}`; // 직무명은 넣지 않음(추출 능력 검증)
    const t0 = performance.now(); let j = null;
    try { const r = await extract(new Request('http://eval.local/api/extract', { method: 'POST', body: JSON.stringify({ message: text }), headers: { 'Content-Type': 'application/json' } })); if (r.ok) j = await r.json(); } catch {}
    const ms = performance.now() - t0;
    const cond = j && j.jobs && j.jobs.length ? { industry: j.industry || null, jobs: j.jobs, source: 'AI' } : { ...ectx.nlExtractFallback(text), source: '키워드' };
    ext[p.id] = { text, ...cond, ms, jobOk: cond.jobs.includes(p.job), indOk: (cond.industry || null) === p.industry };
  }
  const e2eUser = (p) => ({ industry: ext[p.id].industry, jobs: ext[p.id].jobs, history: p.history, need: ext[p.id].text });
  const eRowsTest = evalSet(TEST, W, e2eUser), eRowsDev = evalSet(DEV, W, e2eUser);
  const X = Object.values(ext);
  e2e = { extraction: { n: X.length, jobRecall: mean(X.map((x) => (x.jobOk ? 1 : 0))), industryAcc: mean(X.map((x) => (x.indOk ? 1 : 0))), aiShare: mean(X.map((x) => (x.source === 'AI' ? 1 : 0))), avgMs: mean(X.map((x) => x.ms)), p90Ms: [...X.map((x) => x.ms)].sort((a, b) => a - b)[Math.floor(0.9 * X.length)] },
    test: summarize(eRowsTest, ALL), dev: summarize(eRowsDev, ALL), perProfile: ext, rowsTest: eRowsTest,
    note: '서비스 화면은 R1만 사용(업종·직무). 연차·수강이력·자연어 요구는 현재 서비스 추천에 쓰이지 않음 → R3는 실험 알고리즘. 업종 추출이 틀리면 후보군 자체가 달라지므로 후보군은 실제 프로필 업종 기준으로 고정하고, 추천 입력에만 추출값을 사용.' };
}

const res = {
  meta: { dataKind: 'measured(가상 학습자·LLM 판정 정답, 사람 검수 전)', ranAt: new Date().toISOString(), k: K, courses: C.length, node: process.version,
    devSet: DEV.name, testSet: TEST.name, truth: 'LLM 판정자 3회 다수결(truth.json / truth-new.json). 추천 결과를 본 뒤 정답을 바꾸지 않음.',
    weightsChosenOn: '개발 50명 NDCG@5 최대(0.1 격자 66개), 독립 30명 평가에서는 고정', weights: W,
    textData: '과정 설명 데이터가 없어 S_text·BM25는 과정명만 사용', random: '공통 후보군에서 K개 무작위의 기대값(몬테카를로 3,000회, 고정 시드)' },
  engine: { dev: summarize(devRows, ALL), test: summarize(testRows, ALL),
    compareTest: Object.fromEntries(['R1', 'R2', 'BM25'].map((b) => [`R3_vs_${b}`, Object.fromEntries(MET.map((m) => [m, paired(testRows, 'R3', b, m)]))])),
    testNoHistory: summarize(testRows.filter((r) => !r.hasHistory), ALL), testWithHistory: summarize(testRows.filter((r) => r.hasHistory), ALL) },
  r3Ablation: abl, weightsTop10: wRows.slice(0, 10), sensitivityTest: { ndcgRange: [Math.min(...sens.map((s) => s.ndcg)), Math.max(...sens.map((s) => s.ndcg))], chosen: sens.find((s) => s.a === W.a && s.b === W.b && s.g === W.g), bestOnTest: [...sens].sort((x, y) => y.ndcg - x.ndcg)[0] },
  e2e, rowsTest: testRows, rowsDev: devRows
};
const dir = new URL('../data/eval/v2/', import.meta.url); fs.mkdirSync(dir, { recursive: true });
fs.writeFileSync(new URL('pick-v2-results.json', dir), JSON.stringify(res, null, 1));
fs.writeFileSync(new URL('pick-v2-weights.csv', dir), '﻿alpha,beta,gamma,dev_ndcg5,dev_p5,dev_hit5,test_ndcg5(참고),test_p5(참고)\n' + grid.map((w) => { const d = wRows.find((x) => x.a === w.a && x.b === w.b && x.g === w.g); const t = sens.find((x) => x.a === w.a && x.b === w.b && x.g === w.g); return [w.a, w.b, w.g, d.ndcg.toFixed(4), d.precision.toFixed(4), d.hit.toFixed(4), t.ndcg.toFixed(4), t.precision.toFixed(4)].join(','); }).join('\n'));
const P = (x) => (x == null ? '—' : (x * 100).toFixed(1) + '%');
const show = (title, s) => { console.log(`\n[${title}]  방식 | Hit@5 | P@5 | R@5 | NDCG@5 | MRR`); for (const a of ['Random', ...ALL]) console.log(`${a} | ${P(s[a].hit.mean)} | ${P(s[a].precision.mean)} | ${P(s[a].recall.mean)} | ${P(s[a].ndcg.mean)} | ${P(s[a].mrr.mean)}${s[a].violations ? ' 위반 ' + s[a].violations : ''}`); };
show('엔진 단독 · 독립 30명', res.engine.test); show('엔진 단독 · 개발 50명', res.engine.dev);
if (e2e) { show('E2E · 독립 30명', e2e.test); console.log(`추출: 직무 재현 ${P(e2e.extraction.jobRecall)} · 업종 ${P(e2e.extraction.industryAcc)} · AI 사용 ${P(e2e.extraction.aiShare)} · 평균 ${Math.round(e2e.extraction.avgMs)}ms`); }
console.log('\nR3 ablation(독립 30명 NDCG@5):', Object.entries(abl).map(([k, v]) => `${k} ${P(v.ndcg)}`).join(' · '));
console.log('→ data/eval/v2/pick-v2-results.json');
