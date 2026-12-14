// PICK 추천 방식 비교실험 (사용자 PC·서버 어디서나 실행 가능, API 키 불필요)
// 사용법: node scripts/eval-pick.mjs [학습자수=200] [K=5]
// 결과: data/eval/pick-results.json
//  - 데이터는 모두 "가상 수강이력"이다. 실제 이용자 성능이 아니라 알고리즘 비교용 참고 실험이다.
//  - 정답(숨김 과정) 기준을 2가지로 달리해 평가 기준이 특정 알고리즘에 유리한지 함께 드러낸다.
import fs from 'node:fs';
import vm from 'node:vm';
const N = Number(process.argv[2] || 200), K = Number(process.argv[3] || 5);
const ctx = {}; vm.createContext(ctx);
vm.runInContext(fs.readFileSync(new URL('../courses-2026.js', import.meta.url), 'utf8') + '\n' + fs.readFileSync(new URL('../pick-engine.js', import.meta.url), 'utf8'), ctx);
const { SSUPPick, SSUP_ANNUAL, SSUP_JOB_TAGS } = ctx;

const matrix = SSUPPick.evaluateMatrix(SSUP_ANNUAL, SSUP_JOB_TAGS, { k: K, n: N, seed: 2026 });
const paper = SSUPPick.evaluateVirtual(SSUP_ANNUAL, SSUPPick.makeVirtualLearners(SSUP_ANNUAL, SSUP_JOB_TAGS, 18, 2026), K);
const out = {
  generatedAt: new Date().toISOString(),
  dataKind: 'virtual',
  note: '가상 수강이력 기반 비교실험이며 실제 운영 데이터가 아님. 태그는 과정명에서 자동 부여된 초안.',
  courses: SSUP_ANNUAL.length,
  method: {
    k: K, seed: 2026, learnersPerTruth: N,
    metric: 'HitRate@K (숨겨둔 과정이 상위 K개 추천에 포함된 비율), Wilson 95% 신뢰구간',
    algorithms: { R0: '무작위 K개(기댓값)', R1: '태그 매칭(이력 과정의 태그 합집합을 조건으로 사용)', R2: '수강이력 태그 코사인 유사도', B1: '과정명 bigram 유사도(태그 미사용 비교 기준)' },
    truths: { tag: '같은 직무 태그 풀에서 숨김 과정 추출(태그 기반 알고리즘에 유리)', title: '과정명이 비슷한 과정을 숨김 과정으로 추출(과정명 유사도 알고리즘에 유리, 태그 미사용)' }
  },
  matrix,
  paperStyle18: { n: paper.n, k: paper.k, R1_job: paper.r1, R2: paper.r2, R0: paper.r0, hitsR1: paper.hitsR1, hitsR2: paper.hitsR2,
    ci: { R1: SSUPPick.wilson(paper.hitsR1, paper.n), R2: SSUPPick.wilson(paper.hitsR2, paper.n) } }
};
fs.mkdirSync(new URL('../data/eval/', import.meta.url), { recursive: true });
fs.writeFileSync(new URL('../data/eval/pick-results.json', import.meta.url), JSON.stringify(out, null, 2));
const pc = (x) => (100 * x).toFixed(1) + '%';
console.log(`PICK 비교실험 (가상 데이터, K=${K}, 학습자 ${N}명/기준)`);
for (const t of ['tag', 'title']) {
  const r = matrix.truths[t];
  console.log(`\n[정답 기준: ${t === 'tag' ? '태그형' : '제목 유사형'}] n=${r.n}`);
  console.log(`  R0 무작위 ${pc(r.R0.rate)} | R1 태그 ${pc(r.R1.rate)} [${r.R1.ci.map(pc).join('~')}] | R2 이력 ${pc(r.R2.rate)} [${r.R2.ci.map(pc).join('~')}] | B1 제목유사 ${pc(r.B1.rate)} [${r.B1.ci.map(pc).join('~')}]`);
}
console.log(`\n논문 방식 18명(직무 조건 R1): R1 ${pc(paper.r1)} (${paper.hitsR1}/${paper.n}), R2 ${pc(paper.r2)} (${paper.hitsR2}/${paper.n}), 무작위 ${pc(paper.r0)}`);
console.log('\n→ data/eval/pick-results.json 저장');
