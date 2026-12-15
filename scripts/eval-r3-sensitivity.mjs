// R3 가중치 민감도(선택 실험, AI 호출 없음)
// ① 66개 가중치(0.1 간격) 전부에 대해 개발 50명·독립 30명 NDCG@5
// ② 선택 안정성: 개발 50명을 부트스트랩 1,000회 재표집 → 매번 NDCG 최대 가중치를 고르고 분포·그 가중치의 독립셋 성능 기록
// ③ 이웃 강건성: 선택 가중치(0.3,0.2,0.5)에서 각 값 ±0.1 범위 이웃의 독립셋 성능
// ④ 66개 중 독립셋에서 R1(47.9%)·BM25를 넘는 비율, α·β·γ 값별 평균 곡선
import fs from 'node:fs'; import vm from 'node:vm';
const ctx = {}; vm.createContext(ctx);
for (const f of ['courses-2026.js', 'pick-engine.js', 'pick-r3.js']) vm.runInContext(fs.readFileSync(new URL('../' + f, import.meta.url), 'utf8'), ctx);
const { SSUPPickR3, SSUP_ANNUAL: C } = ctx; const K = 5;
const rd = (f) => JSON.parse(fs.readFileSync(new URL('../data/eval/pick/' + f, import.meta.url), 'utf8'));
const tr = (f) => Object.fromEntries(rd(f).items.map((x) => [x.id, new Set(x.truth)]));
const sets = { dev: { P: rd('profiles.json').profiles, T: tr('truth.json') }, test: { P: rd('profiles-new.json').profiles, T: tr('truth-new.json') } };
const base = JSON.parse(fs.readFileSync(new URL('../data/eval/v2/pick-v2-results.json', import.meta.url), 'utf8'));
const W0 = base.meta.weights, R1test = base.engine.test.R1.ndcg.mean, BM25test = base.engine.test.BM25.ndcg.mean;
function ndcg(list, G, pool) {
  const rel = list.slice(0, K).map((c) => (G.has(c) ? 1 : 0)); const gIn = [...G].filter((c) => pool.has(c)).length;
  let dcg = 0, idcg = 0; rel.forEach((r, i) => (dcg += r / Math.log2(i + 2))); for (let i = 0; i < Math.min(K, gIn); i++) idcg += 1 / Math.log2(i + 2);
  return idcg ? dcg / idcg : 0;
}
const grid = []; for (let a = 0; a <= 10; a++) for (let b = 0; a + b <= 10; b++) grid.push({ a: a / 10, b: b / 10, g: (10 - a - b) / 10 });
const per = {}; // per[set][wi] = [ndcg per profile]
for (const [s, { P, T }] of Object.entries(sets)) {
  const prof = P.filter((p) => T[p.id] && T[p.id].size);
  per[s] = grid.map((w) => prof.map((p) => {
    const pool = new Set(SSUPPickR3.candidates(C, { industry: p.industry, history: p.history }).map((c) => c.code));
    const list = SSUPPickR3.recommendHybrid(C, { industry: p.industry, jobs: p.job === '기타' ? [] : [p.job], history: p.history, need: p.need }, { n: 999, weights: w }).map((x) => x.course.code).filter((c) => pool.has(c));
    return ndcg(list, T[p.id], pool);
  }));
}
const mean = (v) => v.reduce((s, x) => s + x, 0) / v.length;
const devM = per.dev.map(mean), testM = per.test.map(mean);
const key = (w) => `${w.a}/${w.b}/${w.g}`; const i0 = grid.findIndex((w) => key(w) === key(W0));
// ② 부트스트랩 선택 안정성
let seed = 7; const rnd = () => ((seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296);
const nDev = per.dev[0].length, picks = {}, pickedTest = [];
for (let b = 0; b < 1000; b++) {
  const idx = Array.from({ length: nDev }, () => Math.floor(rnd() * nDev));
  let best = 0, bv = -1; per.dev.forEach((v, wi) => { const m = mean(idx.map((i) => v[i])); if (m > bv + 1e-12) { bv = m; best = wi; } });
  picks[key(grid[best])] = (picks[key(grid[best])] || 0) + 1; pickedTest.push(testM[best]);
}
pickedTest.sort((x, y) => x - y);
// ③ 이웃
const nb = grid.map((w, i) => ({ ...w, i })).filter((w) => Math.abs(w.a - W0.a) <= 0.1001 && Math.abs(w.b - W0.b) <= 0.1001 && Math.abs(w.g - W0.g) <= 0.1001).map((w) => ({ w: key(w), dev: devM[w.i], test: testM[w.i] }));
// ④ 곡선
const curve = (f) => [...new Set(grid.map(f))].sort().map((v) => { const ix = grid.map((w, i) => (f(w) === v ? i : -1)).filter((i) => i >= 0); return { v, n: ix.length, testMean: mean(ix.map((i) => testM[i])), testMax: Math.max(...ix.map((i) => testM[i])) }; });
const out = {
  meta: { ranAt: new Date().toISOString(), note: 'AI 호출 없음. 가중치 선택은 개발 50명에서만, 독립 30명은 평가용(선택에 사용 안 함)', chosen: W0, R1test, BM25test },
  chosen: { dev: devM[i0], test: testM[i0] },
  bootstrapSelection: { B: 1000, top: Object.entries(picks).sort((a, b) => b[1] - a[1]).slice(0, 8).map(([w, n]) => ({ w, share: n / 1000 })), chosenTestNdcg: { p5: pickedTest[50], median: pickedTest[500], p95: pickedTest[950] } },
  neighbors: nb,
  share: { beatR1: testM.filter((x) => x > R1test).length / grid.length, beatBM25: testM.filter((x) => x > BM25test).length / grid.length, n: grid.length, beatR1_withText: grid.filter((w, i) => w.g > 0 && testM[i] > R1test).length / grid.filter((w) => w.g > 0).length },
  curves: { alpha: curve((w) => w.a), beta: curve((w) => w.b), gamma: curve((w) => w.g) },
  grid: grid.map((w, i) => ({ ...w, dev: devM[i], test: testM[i] }))
};
fs.writeFileSync(new URL('../data/eval/v2/r3-sensitivity.json', import.meta.url), JSON.stringify(out, null, 1));
const P = (x) => (x * 100).toFixed(1) + '%';
console.log('선택 가중치', key(W0), '개발', P(devM[i0]), '독립', P(testM[i0]));
console.log('부트스트랩 선택 상위:', out.bootstrapSelection.top.map((t) => `${t.w} ${P(t.share)}`).join(' · '));
console.log('부트스트랩으로 고른 가중치의 독립셋 NDCG: 5%', P(pickedTest[50]), '중앙', P(pickedTest[500]), '95%', P(pickedTest[950]));
console.log('이웃(±0.1):', nb.map((x) => `${x.w}=${P(x.test)}`).join(' '));
console.log('독립셋에서 R1 초과', P(out.share.beatR1), '(텍스트 포함 가중치만', P(out.share.beatR1_withText) + ')', 'BM25 초과', P(out.share.beatBM25));
console.log('γ 곡선(독립 평균/최대):', out.curves.gamma.map((c) => `${c.v}:${P(c.testMean)}/${P(c.testMax)}`).join(' '));
