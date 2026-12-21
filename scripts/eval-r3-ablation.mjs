// R3 구성요소 제거 실험(Ablation, AI 호출 없음)
// 사용: node scripts/eval-r3-ablation.mjs   (보조: K=3 node scripts/eval-r3-ablation.mjs → r3-ablation-k3.json, 서비스 상위 3개 기준)
// - 조건: R3 Full / w/o Tag / w/o History / w/o Text / R1 / R2 / BM25 / Random
//   · w/o 조건은 해당 요소 가중치를 0으로 두고 남은 요소 가중치를 합 1로 비례 재배분(pick-r3.js recommendHybrid 정규화 그대로)
//   · R1·R2·BM25는 서비스·2차 평가와 같은 원래 알고리즘(pick-engine.js / pick-r3.js) — 정규화·동점 처리가 R3 단일 요소와 다르므로
//     보조로 'R3 단일 요소(태그만·이력만·텍스트만)'도 함께 기록
// - 데이터: 독립 평가 30명(profiles-new.json + truth-new.json, 기존 정답 재사용). 개발 50명은 참고로만.
// - 가중치: 2차 평가에서 개발 50명으로 고른 값(pick-v2-results.json meta.weights) 고정. 독립셋으로 다시 맞추지 않음.
// - 후보군·제외조건·K는 2차 평가와 동일(업종 규칙 + 수강 과정·같은 이름 과정 제외, K=5)
// - 통계: 프로필 단위 평균, 부트스트랩 2,000회 95% CI, Full 대비 차이는 같은 프로필끼리 짝지은 paired bootstrap
// 결과: data/eval/v2/r3-ablation.json, r3-ablation-rows.csv
import fs from 'node:fs';
import vm from 'node:vm';

const K = Number(process.env.K || 5);
const ctx = {}; vm.createContext(ctx);
for (const f of ['courses-2026.js', 'pick-engine.js', 'pick-r3.js']) vm.runInContext(fs.readFileSync(new URL('../' + f, import.meta.url), 'utf8'), ctx);
const { SSUPPick, SSUPPickR3, SSUP_ANNUAL: C } = ctx;
const rd = (f) => JSON.parse(fs.readFileSync(new URL('../data/eval/pick/' + f, import.meta.url), 'utf8'));
const truthOf = (f) => Object.fromEntries(rd(f).items.map((x) => [x.id, new Set(x.truth)]));
const SETS = {
  test: { name: '독립 평가 30명', profiles: rd('profiles-new.json').profiles, truth: truthOf('truth-new.json') },
  dev: { name: '개발 50명(참고, 가중치 선택에 쓰인 셋)', profiles: rd('profiles.json').profiles, truth: truthOf('truth.json') }
};
const W = JSON.parse(fs.readFileSync(new URL('../data/eval/v2/pick-v2-results.json', import.meta.url), 'utf8')).meta.weights;

const BIG = 999;
const hyb = (w) => (u) => SSUPPickR3.recommendHybrid(C, u, { n: BIG, weights: w }).map((x) => x.course.code);
const COND = {
  'R3 Full': { f: hyb(W), tag: 'O', hist: 'O', text: 'O' },
  'R3 w/o Tag': { f: hyb({ a: 0, b: W.b, g: W.g }), tag: 'X', hist: 'O', text: 'O' },
  'R3 w/o History': { f: hyb({ a: W.a, b: 0, g: W.g }), tag: 'O', hist: 'X', text: 'O' },
  'R3 w/o Text': { f: hyb({ a: W.a, b: W.b, g: 0 }), tag: 'O', hist: 'O', text: 'X' },
  R1: { f: (u) => SSUPPick.recommendByTags(C, { industry: u.industry, jobs: u.jobs }, { n: BIG, upcomingOnly: false, exclude: u.history }).map((x) => x.course.code), tag: 'O', hist: 'X', text: 'X' },
  R2: { f: (u) => SSUPPick.recommendByHistory(C, u.history, { n: BIG, upcomingOnly: false, industry: u.industry }).map((x) => x.course.code), tag: 'X', hist: 'O', text: 'X' },
  BM25: { f: (u) => SSUPPickR3.recommendByText(C, u, { n: BIG }).map((x) => x.course.code), tag: 'X', hist: 'X', text: 'O' },
  Random: { f: null, tag: '-', hist: '-', text: '-' },
  '(보조) R3 태그만': { f: hyb({ a: 1, b: 0, g: 0 }), tag: 'O', hist: 'X', text: 'X' },
  '(보조) R3 이력만': { f: hyb({ a: 0, b: 1, g: 0 }), tag: 'X', hist: 'O', text: 'X' },
  '(보조) R3 텍스트만': { f: hyb({ a: 0, b: 0, g: 1 }), tag: 'X', hist: 'X', text: 'O' }
};
const MET = ['ndcg', 'hit', 'precision', 'recall', 'mrr'];

function metricsOf(list, G, poolSet) {
  const top = list.slice(0, K); const rel = top.map((c) => (G.has(c) ? 1 : 0)); const hits = rel.reduce((s, x) => s + x, 0);
  const gIn = [...G].filter((c) => poolSet.has(c)).length;
  const dcg = rel.reduce((s, r, i) => s + r / Math.log2(i + 2), 0); let idcg = 0; for (let i = 0; i < Math.min(K, gIn); i++) idcg += 1 / Math.log2(i + 2);
  const first = rel.indexOf(1);
  return { hit: hits ? 1 : 0, precision: hits / K, recall: G.size ? hits / G.size : 0, ndcg: idcg ? dcg / idcg : 0, mrr: first >= 0 ? 1 / (first + 1) : 0 };
}
let seed = 20261216; const rnd = () => ((seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296);
function randomExpected(pool, G, ps) {
  const acc = { hit: 0, precision: 0, recall: 0, ndcg: 0, mrr: 0 }; const R = 3000;
  for (let r = 0; r < R; r++) { const a = [...pool]; for (let i = 0; i < Math.min(K, a.length); i++) { const j = i + Math.floor(rnd() * (a.length - i)); [a[i], a[j]] = [a[j], a[i]]; } const m = metricsOf(a, G, ps); for (const k in acc) acc[k] += m[k] / R; }
  return acc;
}
const mean = (a) => (a.length ? a.reduce((s, x) => s + x, 0) / a.length : null);
function boot(v, B = 2000) { if (!v.length) return [null, null]; const bs = []; for (let b = 0; b < B; b++) { let s = 0; for (let i = 0; i < v.length; i++) s += v[Math.floor(rnd() * v.length)]; bs.push(s / v.length); } bs.sort((a, b) => a - b); return [bs[Math.floor(0.025 * B)], bs[Math.floor(0.975 * B) - 1]]; }

function evalSet(set) {
  return set.profiles.filter((p) => set.truth[p.id] && set.truth[p.id].size).map((p) => {
    const G = set.truth[p.id]; const pool = SSUPPickR3.candidates(C, { industry: p.industry, history: p.history }).map((c) => c.code); const ps = new Set(pool);
    const u = { industry: p.industry, jobs: p.job === '기타' ? [] : [p.job], history: p.history, need: p.need };
    const row = { id: p.id, hasHistory: p.history.length > 0, truthN: G.size, poolN: pool.length, m: {}, lists: {} };
    for (const [name, c] of Object.entries(COND)) {
      if (!c.f) { row.m[name] = randomExpected(pool, G, ps); continue; }
      const list = c.f(u).filter((x) => ps.has(x)).slice(0, K); row.lists[name] = list; row.m[name] = metricsOf(list, G, ps);
    }
    return row;
  });
}
function summarize(rows) {
  const out = {};
  for (const name of Object.keys(COND)) {
    out[name] = { n: rows.length };
    for (const m of MET) { const v = rows.map((r) => r.m[name][m]); out[name][m] = { mean: mean(v), ci95: boot(v) }; }
    if (name !== 'R3 Full') {
      out[name].vsFull = {};
      for (const m of MET) { const d = rows.map((r) => r.m[name][m] - r.m['R3 Full'][m]); const ci = boot(d); out[name].vsFull[m] = { diff: mean(d), ci95: ci, significant: ci[0] > 0 || ci[1] < 0 }; }
    }
  }
  return out;
}

const res = {
  meta: { ranAt: new Date().toISOString(), aiCalls: 0, k: K, weights: W, weightsSource: '2차 평가 개발 50명 NDCG@5 최대(고정, 독립셋 재튜닝 없음)',
    reweight: '제거한 요소 가중치는 남은 요소에 비례 재배분(예: w/o History → α=0.3/0.8, γ=0.5/0.8)',
    note: 'R1·R2·BM25는 원래 알고리즘. R3 단일 요소 변형은 보조로 기록. 정답: LLM 판정자 3회 다수결(기존 truth-new.json 재사용). 가상 학습자 프로필.',
    stats: '프로필 단위 평균, 부트스트랩 2,000회 95% CI, Full 대비 차이는 같은 프로필 짝 비교(paired bootstrap)' },
  conditions: Object.fromEntries(Object.entries(COND).map(([k, c]) => [k, { tag: c.tag, history: c.hist, text: c.text }]))
};
for (const [key, set] of Object.entries(SETS)) {
  const rows = evalSet(set);
  res[key] = { name: set.name, all: summarize(rows), noHistory: summarize(rows.filter((r) => !r.hasHistory)), withHistory: summarize(rows.filter((r) => r.hasHistory)), nNoHistory: rows.filter((r) => !r.hasHistory).length, nWithHistory: rows.filter((r) => r.hasHistory).length };
  if (key === 'test') res.rowsTest = rows;
}
const dir = new URL('../data/eval/v2/', import.meta.url);
fs.writeFileSync(new URL(K === 5 ? 'r3-ablation.json' : `r3-ablation-k${K}.json`, dir), JSON.stringify(res, null, 1));
const cols = ['id', 'hasHistory', 'truthN', 'poolN', ...Object.keys(COND).flatMap((n) => MET.map((m) => `${n}:${m}`))];
fs.writeFileSync(new URL(K === 5 ? 'r3-ablation-rows.csv' : `r3-ablation-k${K}-rows.csv`, dir), '﻿' + cols.join(',') + '\n' + res.rowsTest.map((r) => [r.id, r.hasHistory, r.truthN, r.poolN, ...Object.keys(COND).flatMap((n) => MET.map((m) => r.m[n][m].toFixed(4)))].join(',')).join('\n'));

const P = (x) => (x == null ? '—' : (x * 100).toFixed(1) + '%');
const S = (x) => (x == null ? '—' : (x >= 0 ? '+' : '') + (x * 100).toFixed(1));
for (const [title, s, n] of [['독립 30명 전체', res.test.all, res.test.all['R3 Full'].n], [`독립 · 수강이력 없음`, res.test.noHistory, res.test.nNoHistory], [`독립 · 수강이력 있음`, res.test.withHistory, res.test.nWithHistory]]) {
  console.log(`\n[${title}, n=${n}] 조건 | NDCG@5 [95% CI] | Hit@5 | P@5 | R@5 | MRR | Full 대비 NDCG 차이 [paired 95% CI]`);
  for (const k of Object.keys(COND)) { const x = s[k]; const v = x.vsFull && x.vsFull.ndcg; console.log(`${k} | ${P(x.ndcg.mean)} [${P(x.ndcg.ci95[0])}, ${P(x.ndcg.ci95[1])}] | ${P(x.hit.mean)} | ${P(x.precision.mean)} | ${P(x.recall.mean)} | ${P(x.mrr.mean)} | ${v ? `${S(v.diff)}p [${S(v.ci95[0])}, ${S(v.ci95[1])}]${v.significant ? ' *' : ''}` : '기준'}`); }
}
console.log('\n→ data/eval/v2/r3-ablation.json');
