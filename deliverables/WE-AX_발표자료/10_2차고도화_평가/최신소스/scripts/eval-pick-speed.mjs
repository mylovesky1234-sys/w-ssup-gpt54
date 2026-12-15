// PICK 추천 처리시간·시스템 적합도 점수 측정 (API 키 불필요)
// 사용: node scripts/eval-pick-speed.mjs [반복=200]
// 결과: data/eval/pick-speed-results.json
// 실제 서비스에서 R1·R2는 사용자 브라우저(pick-engine.js)에서 실행된다. 여기서는 같은 코드를 Node로 실행해 연산 시간만 잰다(화면 표시·애니메이션 제외).
import fs from 'node:fs';
import os from 'node:os';
import vm from 'node:vm';
const REP = Number(process.argv[2]) || 200, K = 5;
const ctx = {}; vm.createContext(ctx);
vm.runInContext(fs.readFileSync(new URL('../courses-2026.js', import.meta.url), 'utf8') + '\n' + fs.readFileSync(new URL('../pick-engine.js', import.meta.url), 'utf8'), ctx);
const { SSUPPick, SSUP_ANNUAL } = ctx;
const prof = JSON.parse(fs.readFileSync(new URL('../data/eval/pick/profiles.json', import.meta.url), 'utf8')).profiles;
const r1 = (p) => SSUPPick.recommendByTags(SSUP_ANNUAL, { industry: p.industry, jobs: [p.job] }, { n: K, upcomingOnly: false, exclude: p.history });
const r2 = (p) => SSUPPick.recommendByHistory(SSUP_ANNUAL, p.history, { n: K, upcomingOnly: false, industry: p.industry });
function bench(f) {
  for (let i = 0; i < 20; i++) prof.forEach(f); // 워밍업
  const t = [];
  for (let r = 0; r < REP; r++) for (const p of prof) { const s = process.hrtime.bigint(); f(p); t.push(Number(process.hrtime.bigint() - s) / 1e6); }
  t.sort((a, b) => a - b);
  return { n: t.length, meanMs: t.reduce((a, b) => a + b, 0) / t.length, p50Ms: t[Math.floor(t.length * 0.5)], p95Ms: t[Math.floor(t.length * 0.95)], maxMs: t[t.length - 1] };
}
const fit = (f) => { const v = prof.flatMap((p) => f(p).map((x) => x.fit)); return { meanTop5Fit: v.reduce((a, b) => a + b, 0) / v.length, items: v.length, profilesWithLessThan5: prof.filter((p) => f(p).length < K).length }; };
const out = {
  meta: { dataKind: 'real-measured(로컬 연산)', ranAt: new Date().toISOString(), node: process.version, platform: `${os.platform()} ${os.arch()}`, cpu: os.cpus()[0]?.model, profiles: prof.length, repeat: REP, k: K, courses: SSUP_ANNUAL.length,
    note: '추천 연산 시간만 측정(브라우저 렌더링 제외). fit 은 시스템이 화면에 보여주는 "적합도" 점수(R1=일치 태그 수/사용자 태그 수×100, R2=코사인×100)로, 정답 대비 정확도가 아님.' },
  R1: { time: bench(r1), fit: fit(r1) }, R2: { time: bench(r2), fit: fit(r2) }
};
fs.writeFileSync(new URL('../data/eval/pick-speed-results.json', import.meta.url), JSON.stringify(out, null, 1));
for (const a of ['R1', 'R2']) console.log(`${a}: 평균 ${out[a].time.meanMs.toFixed(3)}ms · p95 ${out[a].time.p95Ms.toFixed(3)}ms · 최대 ${out[a].time.maxMs.toFixed(2)}ms (n=${out[a].time.n}) · 상위5 평균 적합도 ${out[a].fit.meanTop5Fit.toFixed(1)}점 · 5개 미만 ${out[a].fit.profilesWithLessThan5}명`);
console.log(out.meta.platform, out.meta.cpu, out.meta.node);
