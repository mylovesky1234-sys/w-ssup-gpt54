import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
(0, eval)(readFileSync(path.join(root, 'courses-2026.js'), 'utf8').replace(/^var /gm, 'globalThis.'));
(0, eval)(readFileSync(path.join(root, 'pick-engine.js'), 'utf8'));
const P = globalThis.SSUPPick;
const C = globalThis.SSUP_ANNUAL;
const early = new Date(2026, 0, 5);

test('데이터: 모든 과정에 태그가 있고 업종 적합성이 제조/공통 중 하나다', () => {
  assert.ok(C.length > 200);
  for (const c of C) {
    assert.ok(c.tags.length > 0, c.title);
    assert.ok(['제조', '공통'].includes(c.ind), c.title);
  }
});

test('태그 매칭: 일치 태그 수가 많은 과정이 앞에 온다', () => {
  const r = P.recommendByTags(C, { industry: '제조업', jobs: ['생산·품질', 'IT·소프트웨어'] }, { n: 5, today: early });
  assert.equal(r.length, 5);
  for (let i = 1; i < r.length; i++) {
    assert.ok(r[i - 1].score > r[i].score || (r[i - 1].score === r[i].score && r[i - 1].ratio >= r[i].ratio));
  }
  assert.equal(r[0].score, 2);
});

test('업종 조건: 제조업이 아니면 제조 전용 과정은 추천되지 않는다', () => {
  const r = P.recommendByTags(C, { industry: '서비스업', jobs: ['생산·품질', '영업·마케팅', '계층·리더십'] }, { n: 20, today: early });
  assert.ok(r.length > 0);
  assert.ok(r.every((x) => x.course.ind === '공통'));
});

test('직무가 없으면 추천하지 않는다', () => {
  assert.deepEqual(P.recommendByTags(C, { industry: '제조업', jobs: [] }), []);
});

test('수강 이력: 들은 과정과 같은 제목의 과정은 제외하고 유사한 분야를 추천한다', () => {
  const taken = C.filter((c) => c.tags.includes('설비·자동화')).slice(0, 2).map((c) => c.code);
  const r = P.recommendByHistory(C, taken, { n: 5, upcomingOnly: false });
  assert.equal(r.length, 5);
  const titles = taken.map((c) => C.find((x) => x.code === c).title);
  assert.ok(r.every((x) => !taken.includes(x.course.code) && !titles.includes(x.course.title)));
  assert.ok(r[0].fit > 0 && r[0].fit <= 100);
});

test('가상 수강이력: 18명이며 같은 시드면 항상 같고 숨김 과정은 이력과 겹치지 않는다', () => {
  const a = P.makeVirtualLearners(C, globalThis.SSUP_JOB_TAGS, 18, 2026);
  const b = P.makeVirtualLearners(C, globalThis.SSUP_JOB_TAGS, 18, 2026);
  assert.equal(a.length, 18);
  assert.deepEqual(a, b);
  for (const l of a) {
    assert.equal(l.history.length, 2);
    assert.ok(!l.history.includes(l.hidden));
    assert.ok(C.find((c) => c.code === l.hidden).tags.includes(l.job));
  }
});

test('HitRate@5: 두 방식 모두 무작위 추천보다 훨씬 높다', () => {
  const L = P.makeVirtualLearners(C, globalThis.SSUP_JOB_TAGS, 18, 2026);
  const r = P.evaluateVirtual(C, L, 5);
  console.log(`HitRate@5  R1(태그 매칭)=${(r.r1 * 100).toFixed(1)}% (${r.hitsR1}/${r.n})  R2(수강이력)=${(r.r2 * 100).toFixed(1)}% (${r.hitsR2}/${r.n})  무작위=${(r.r0 * 100).toFixed(1)}%`);
  assert.ok(r.r1 > r.r0 * 5);
  assert.ok(r.r2 > r.r0 * 5);
});

test('개강일: 오늘 이후 첫 일정을 고르고 없으면 null', () => {
  const c = { sessions: [[3, 16, 3, 18], [6, 29, 7, 2]] };
  assert.equal(P.nextSession(c, new Date(2026, 3, 1)).label, '6월 29일~7월 2일');
  assert.equal(P.nextSession(c, new Date(2026, 6, 1)), null);
});

test('날짜 미정(월만 있는 일정)은 월로만 표시된다', () => {
  const c = { sessions: [[12, 0, 12, 0]] };
  assert.equal(P.nextSession(c, new Date(2026, 10, 21)).label, '12월 (일정 미정)');
  const tbd = C.filter((x) => x.sessions.some((s) => s[1] === 0));
  assert.equal(tbd.length, 4);
});

test('근거: R1 결과에 일치 태그·점수·보조값이 담겨 화면의 산출 근거와 일치한다', () => {
  const r = P.recommendByTags(C, { industry: '제조업', jobs: ['생산·품질', '설비·자동화'] }, { n: 3, today: early });
  for (const x of r) {
    const b = x.basis;
    assert.equal(b.method, 'R1');
    assert.equal(b.score, x.score);
    assert.equal(b.score, b.matched.length);
    assert.deepEqual(b.matched, b.userTags.filter((t) => b.courseTags.includes(t)));
    assert.ok(Math.abs(b.ratio - b.matched.length / b.courseTags.length) < 1e-12);
    assert.equal(x.fit, Math.round((100 * b.matched.length) / b.userTags.length));
  }
});

test('근거: R2 코사인 유사도는 벡터·과정 태그로 다시 계산한 값과 같다', () => {
  const taken = C.filter((c) => c.tags.includes('생산·품질')).slice(0, 2).map((c) => c.code);
  const r = P.recommendByHistory(C, taken, { industry: '제조업', n: 3, upcomingOnly: false });
  assert.ok(r.length);
  for (const x of r) {
    const b = x.basis;
    let dot = 0;
    for (const t of b.courseTags) dot += b.vec[t] || 0;
    const norm = Math.sqrt(Object.values(b.vec).reduce((s, v) => s + v * v, 0));
    assert.ok(Math.abs(b.cos - dot / (norm * Math.sqrt(b.courseTags.length))) < 1e-12);
    assert.equal(b.dot, dot);
  }
});

test('업종: 제조업이 아니면 근거에 "공통 과정만" 규칙이 표시된다', () => {
  const r = P.recommendByTags(C, { industry: '서비스업', jobs: ['영업·마케팅'] }, { n: 3, today: early });
  assert.ok(r.length && r.every((x) => x.course.ind === '공통' && x.basis.industryRule));
});

test('평가 독립성: 제목 유사형 정답은 태그를 바꿔도(섞어도) 똑같이 만들어진다', () => {
  const a = P.makeLearnersTitleTruth(C, 50, 7);
  const tags = C.map((c) => c.tags);
  const shuffled = C.map((c, i) => ({ ...c, tags: tags[(i * 7 + 3) % tags.length] }));
  const b = P.makeLearnersTitleTruth(shuffled, 50, 7);
  assert.deepEqual(a, b);
  // 반대로 태그형 정답은 태그에 의존한다(그래서 두 기준을 함께 보고한다)
  const t1 = P.makeLearnersTagTruth(C, globalThis.SSUP_JOB_TAGS, 30, 7);
  const t2 = P.makeLearnersTagTruth(shuffled, globalThis.SSUP_JOB_TAGS, 30, 7);
  assert.notDeepEqual(t1, t2);
});

test('교차 평가: 같은 시드면 결과가 같고, 모든 방식이 무작위보다 높으며, 기준마다 유리한 방식이 다르다', () => {
  const m1 = P.evaluateMatrix(C, globalThis.SSUP_JOB_TAGS, { k: 5, n: 120, seed: 11 });
  const m2 = P.evaluateMatrix(C, globalThis.SSUP_JOB_TAGS, { k: 5, n: 120, seed: 11 });
  assert.deepEqual(m1, m2);
  for (const t of ['tag', 'title']) {
    const r = m1.truths[t];
    for (const a of ['R1', 'R2', 'B1']) {
      assert.ok(r[a].rate > r.R0.rate, `${t}/${a}`);
      assert.ok(r[a].ci[0] <= r[a].rate && r[a].rate <= r[a].ci[1]);
    }
  }
  assert.ok(m1.truths.title.B1.rate > m1.truths.title.R1.rate);   // 제목 기준에서는 제목 유사도가 유리
  assert.ok(m1.truths.tag.R2.rate > m1.truths.tag.B1.rate);       // 태그 기준에서는 태그 기반이 유리
});

test('Wilson 구간: 경계 값 처리', () => {
  assert.deepEqual(P.wilson(0, 0), [0, 0]);
  const [lo, hi] = P.wilson(8, 18);
  assert.ok(lo > 0.2 && hi < 0.7 && lo < 8 / 18 && hi > 8 / 18);
});
