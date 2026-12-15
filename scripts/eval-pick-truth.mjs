// PICK 추천 성능 평가: Random vs R1(업종·직무 태그 매칭) vs R2(수강이력 코사인) — API 키 불필요
// 사용: node scripts/eval-pick-truth.mjs [--k 5] [--reviewed] [--mock]
// 입력: data/eval/pick/profiles.json(가상 학습자 50명), data/eval/pick/truth-review.csv(정답, keep=Y) 또는 truth.json
// 결과: data/eval/pick-truth-results.json
// 동일 조건: 세 방식 모두 같은 프로필·같은 후보군(업종 규칙 적용 후, 이미 수강한 과정 제외)·같은 K로 평가한다.
import './load-env.mjs';
import fs from 'node:fs';
import vm from 'node:vm';
const args = Object.fromEntries(process.argv.slice(2).reduce((a, x, i, arr) => (x.startsWith('--') ? [...a, [x.slice(2), arr[i + 1] && !arr[i + 1].startsWith('--') ? arr[i + 1] : true]] : a), []));
const K = Number(args.k) || 5, MOCK = !!args.mock;
const ctx = {}; vm.createContext(ctx);
vm.runInContext(fs.readFileSync(new URL('../courses-2026.js', import.meta.url), 'utf8') + '\n' + fs.readFileSync(new URL('../pick-engine.js', import.meta.url), 'utf8'), ctx);
const { SSUPPick, SSUP_ANNUAL } = ctx;
const U = (f) => new URL('../data/eval/pick/' + f, import.meta.url);
const prof = JSON.parse(fs.readFileSync(U('profiles.json'), 'utf8')).profiles;
const tf = MOCK ? 'truth.mock' : 'truth';
if (!fs.existsSync(U(tf + '.json'))) { console.error(`data/eval/pick/${tf}.json 이 없습니다. 먼저 node scripts/pick-label.mjs 로 정답 데이터를 만드세요.`); process.exit(1); }
const truthDoc = JSON.parse(fs.readFileSync(U(tf + '.json'), 'utf8'));
let truth = Object.fromEntries(truthDoc.items.map((x) => [x.id, x.truth]));
let truthSource = 'truth.json(판정 다수결)';
if (fs.existsSync(U(tf + '-review.csv'))) {
  const rows = fs.readFileSync(U(tf + '-review.csv'), 'utf8').replace(/^﻿/, '').trim().split(/\r?\n/).slice(1);
  const t = {};
  for (const line of rows) { const cells = line.match(/("([^"]|"")*"|[^,]*)(,|$)/g).map((c) => c.replace(/,$/, '').replace(/^"|"$/g, '')); const [pid, code, , , keep] = cells; t[pid] ||= []; if (/^y/i.test((keep || '').trim())) t[pid].push(code); }
  truth = Object.fromEntries(prof.map((p) => [p.id, t[p.id] || []]));
  truthSource = `${tf}-review.csv(keep=Y)` + (args.reviewed ? ' · 사람 검수 완료' : ' · 사람 검수 전(판정 다수결 그대로)');
}

const lgC = (n, k) => { if (k < 0 || k > n) return -Infinity; let s = 0; for (let i = 0; i < k; i++) s += Math.log(n - i) - Math.log(i + 1); return s; };
function poolFor(p) { // 세 방식 공통 후보군
  const ind = p.industry && p.industry !== '제조업' ? SSUP_ANNUAL.filter((c) => c.ind === '공통') : SSUP_ANNUAL;
  const ht = p.history.map((h) => SSUP_ANNUAL.find((c) => c.code === h)?.title);
  return ind.filter((c) => !p.history.includes(c.code) && !ht.includes(c.title)).map((c) => c.code);
}
function metrics(list, G) {
  const top = list.slice(0, K), hit = top.filter((c) => G.has(c)).length;
  return { hit: hit > 0 ? 1 : 0, precision: hit / K, recall: G.size ? hit / G.size : 0, returned: top.length };
}
const per = [];
for (const p of prof) {
  const G = new Set(truth[p.id] || []);
  if (!G.size) { per.push({ id: p.id, skipped: '정답 없음' }); continue; }
  const pool = poolFor(p), N = pool.length, g = pool.filter((c) => G.has(c)).length;
  const r1 = SSUPPick.recommendByTags(SSUP_ANNUAL, { industry: p.industry, jobs: p.job === '기타' ? [] : [p.job] }, { n: K, upcomingOnly: false, exclude: p.history }).map((x) => x.course.code);
  const r2 = SSUPPick.recommendByHistory(SSUP_ANNUAL, p.history, { n: K, upcomingOnly: false, industry: p.industry }).map((x) => x.course.code);
  // Random: 후보군에서 K개를 무작위로 뽑을 때의 정확한 기댓값(표본 추출 오차 없음)
  const rnd = { hit: 1 - Math.exp(lgC(N - g, K) - lgC(N, K)), precision: g / N, recall: G.size ? (K / N) * (g / G.size) : 0, returned: K };
  per.push({ id: p.id, job: p.job, industry: p.industry, truthN: G.size, truthInPool: g, poolN: N, Random: rnd, R1: metrics(r1, G), R2: metrics(r2, G), r1, r2 });
}
const ev = per.filter((x) => !x.skipped);
const algs = ['Random', 'R1', 'R2'], keys = ['hit', 'precision', 'recall'];
let seed = 2026; const rand = () => ((seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296);
function boot(f, B = 2000) { const v = []; for (let b = 0; b < B; b++) { let s = 0; for (let i = 0; i < ev.length; i++) s += f(ev[Math.floor(rand() * ev.length)]); v.push(s / ev.length); } v.sort((a, b) => a - b); return [v[Math.floor(0.025 * B)], v[Math.floor(0.975 * B)]]; }
const summary = {};
for (const a of algs) { summary[a] = {}; for (const k of keys) { const m = ev.reduce((s, x) => s + x[a][k], 0) / ev.length; summary[a][k] = { mean: m, ci95: boot((x) => x[a][k]) }; } summary[a].shortLists = ev.filter((x) => x[a].returned < K).length; }
const diff = (a, b, k) => ({ diff: summary[a][k].mean - summary[b][k].mean, ci95: boot((x) => x[a][k] - x[b][k]), ratio: summary[b][k].mean ? summary[a][k].mean / summary[b][k].mean : null });
const compare = {}; for (const [a, b] of [['R1', 'Random'], ['R2', 'Random'], ['R2', 'R1']]) { compare[`${a}_vs_${b}`] = {}; for (const k of keys) compare[`${a}_vs_${b}`][k] = diff(a, b, k); }
const byJob = {}; ev.forEach((x) => { const j = (byJob[x.job] ||= { n: 0, R1: 0, R2: 0, Random: 0 }); j.n++; algs.forEach((a) => (j[a] += x[a].hit)); });
const out = {
  meta: { dataKind: MOCK ? 'mock(실측 아님)' : 'measured(가상 학습자·판정자 정답)', ranAt: new Date().toISOString(), k: K, profiles: prof.length, evaluated: ev.length, courses: SSUP_ANNUAL.length,
    truthSource, judge: truthDoc.meta, avgTruthSize: ev.reduce((s, x) => s + x.truthN, 0) / ev.length, avgTruthInPool: ev.reduce((s, x) => s + x.truthInPool, 0) / ev.length,
    algorithms: { Random: '공통 후보군에서 K개 무작위(정확한 기댓값)', R1: 'PICK 화면 방식: 업종 규칙 + 직무 태그 매칭(|U∩Tc|, 동률은 비율)', R2: '수강이력 태그 벡터와 과정 태그 코사인 유사도' },
    metrics: 'HitRate@K: 상위 K개에 정답이 1개 이상 / Precision@K: 상위 K개 중 정답 비율 / Recall@K: 정답 중 상위 K개에 든 비율. 학습자 평균, 95% 부트스트랩 신뢰구간(2000회).',
    condition: '세 방식 모두 같은 프로필·같은 후보군(업종 규칙 적용, 수강 과정 제외)·같은 K. 개강 일정 필터는 끔(평가 날짜 영향 제거).' },
  summary, compare, byJob, perProfile: per
};
fs.writeFileSync(new URL(MOCK ? '../data/eval/pick-truth-results.mock.json' : '../data/eval/pick-truth-results.json', import.meta.url), JSON.stringify(out, null, 1));
const P = (x) => (x * 100).toFixed(1) + '%';
console.log(`PICK 평가 (가상 학습자 ${ev.length}명, K=${K}, 정답 평균 ${out.meta.avgTruthSize.toFixed(1)}개, ${truthSource})`);
for (const a of algs) console.log(`  ${a.padEnd(6)} HitRate ${P(summary[a].hit.mean)} [${summary[a].hit.ci95.map(P).join('~')}] · Precision ${P(summary[a].precision.mean)} · Recall ${P(summary[a].recall.mean)}`);
for (const [n, c] of Object.entries(compare)) console.log(`  ${n}: HitRate ${(c.hit.diff * 100).toFixed(1)}%p (${c.hit.ratio ? c.hit.ratio.toFixed(2) + '배' : '-'}) · Precision ${(c.precision.diff * 100).toFixed(1)}%p · Recall ${(c.recall.diff * 100).toFixed(1)}%p`);
