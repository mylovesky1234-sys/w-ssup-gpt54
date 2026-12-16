// 알고리즘_및_수식.md 의 PICK 처리 예시를 다시 계산하는 스크립트 (AI 호출 없음, 네트워크 없음)
// 사용: 저장소 루트에서  node "deliverables/WE-AX_발표자료/11_최종_연구성과/07_알고리즘_및_수식/예시_계산.mjs"
// scripts/eval-r3-ablation.mjs 와 같은 방식으로 courses-2026.js · pick-engine.js · pick-r3.js 를 node:vm 에 불러온다.
import fs from 'node:fs'; import vm from 'node:vm';
const root = new URL('../../../../', import.meta.url);
const ctx = {}; vm.createContext(ctx);
for (const f of ['courses-2026.js', 'pick-engine.js', 'pick-r3.js']) vm.runInContext(fs.readFileSync(new URL(f, root), 'utf8'), ctx);
const { SSUPPick: P, SSUPPickR3: R3, SSUP_ANNUAL: C } = ctx;
const W = JSON.parse(fs.readFileSync(new URL('data/eval/v2/pick-v2-results.json', root), 'utf8')).meta.weights;
const prof = JSON.parse(fs.readFileSync(new URL('data/eval/pick/profiles-new.json', root), 'utf8')).profiles;
const byCode = Object.fromEntries(C.map((c) => [c.code, c]));
const r4 = (x) => (x == null ? null : Math.round(x * 10000) / 10000);
console.log('과정 수', C.length, '가중치', W);
for (const id of ['N01', 'N02']) {
  const p = prof.find((x) => x.id === id);
  const u = { industry: p.industry, jobs: [p.job], history: p.history, need: p.need };
  console.log('\n=====', id, JSON.stringify(p));
  p.history.forEach((h) => console.log(' 수강이력', h, byCode[h].title, byCode[h].tags));
  console.log(' 질의 토큰', JSON.stringify(R3.tokens(p.need, true)));
  console.log(' 후보 수', R3.candidates(C, u, {}).length);
  R3.recommendHybrid(C, u, { n: 5, weights: W }).forEach((x, i) => console.log(' R3 #' + (i + 1), x.course.code, x.course.title, JSON.stringify(x.course.tags), 'S', r4(x.score), 'w', JSON.stringify({ a: r4(x.basis.weights.a), b: r4(x.basis.weights.b), g: r4(x.basis.weights.g) }), 'tag', r4(x.basis.tag), 'hist', r4(x.basis.hist), 'text', r4(x.basis.text), JSON.stringify(x.basis.terms)));
  const r1 = P.recommendByTags(C, { industry: p.industry, jobs: [p.job] }, { n: 999, upcomingOnly: false, exclude: p.history });
  r1.slice(0, 5).forEach((x, i) => console.log(' R1 #' + (i + 1), x.course.code, x.course.title, 'score', x.score, 'ratio', r4(x.ratio), 'fit', x.fit));
  console.log(' R1 1위 동점 수', r1.filter((x) => x.score === r1[0].score && x.ratio === r1[0].ratio).length, '/ 전체', r1.length);
  const r2 = P.recommendByHistory(C, p.history, { n: 999, upcomingOnly: false, industry: p.industry });
  r2.slice(0, 5).forEach((x, i) => console.log(' R2 #' + (i + 1), x.course.code, x.course.title, 'cos', r4(x.score), 'dot', x.basis.dot, 'norm', r4(x.basis.norm), '|Tc|', x.basis.nTc));
  if (r2.length) console.log(' R2 cos=1 동점 수', r2.filter((x) => x.score === 1).length, '/ 전체', r2.length);
  R3.recommendByText(C, u, { n: 3 }).forEach((x, i) => console.log(' BM25 #' + (i + 1), x.course.code, x.course.title, 's', r4(x.score), JSON.stringify(x.basis.terms)));
}
// N01 1위 과정의 BM25 항별 계산
const p = prof.find((x) => x.id === 'N01'); const u = { industry: p.industry, jobs: [p.job], history: p.history, need: p.need };
const q = [...new Set(R3.tokens(p.need, true))]; const docs = C.map((c) => R3.tokens(c.title)); const N = C.length; const avg = docs.reduce((s, d) => s + d.length, 0) / N;
const df = {}; docs.forEach((d) => [...new Set(d)].forEach((t) => (df[t] = (df[t] || 0) + 1)));
const top = R3.recommendHybrid(C, u, { n: 1, weights: W })[0].course; const dt = R3.tokens(top.title);
console.log('\nBM25 상세: N', N, 'avgdl', avg, '문서', top.code, top.title, JSON.stringify(dt), '|c|', dt.length);
let s = 0;
for (const t of q) { const f = dt.filter((x) => x === t).length; if (!f) continue; const idf = Math.log(1 + (N - df[t] + 0.5) / (df[t] + 0.5)); const term = idf * f * 2.2 / (f + 1.2 * (1 - 0.75 + 0.75 * dt.length / avg)); s += term; console.log(' 토큰', t, 'f', f, 'n_t', df[t], 'IDF', r4(idf), '기여', r4(term)); }
console.log(' BM25 합', r4(s));
