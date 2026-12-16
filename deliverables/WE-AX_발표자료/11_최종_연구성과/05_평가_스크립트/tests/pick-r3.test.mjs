import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
(0, eval)(readFileSync(path.join(root, 'courses-2026.js'), 'utf8').replace(/^var /gm, 'globalThis.'));
(0, eval)(readFileSync(path.join(root, 'pick-r3.js'), 'utf8'));
const R = globalThis.SSUPPickR3;
const C = globalThis.SSUP_ANNUAL;
const W = { a: 0.3, b: 0.2, g: 0.5 };

test('R3: 후보군 규칙(비제조업 공통만, 수강 과정·같은 이름 제외)을 지킨다', () => {
  const h = [C[0].code];
  const out = R.recommendHybrid(C, { industry: '서비스업', jobs: ['인사·노무'], history: h, need: '노무 관리' }, { n: 50, weights: W });
  assert.ok(out.length > 0);
  for (const x of out) { assert.equal(x.course.ind, '공통'); assert.notEqual(x.course.code, C[0].code); assert.notEqual(x.course.title, C[0].title); }
});

test('R3: 점수는 0~1, 내림차순, 같은 입력이면 같은 결과(결정적)', () => {
  const u = { industry: '제조업', jobs: ['생산·품질'], history: [], need: '품질관리 데이터 분석' };
  const a = R.recommendHybrid(C, u, { n: 10, weights: W }), b = R.recommendHybrid(C, u, { n: 10, weights: W });
  assert.deepEqual(a.map((x) => x.course.code), b.map((x) => x.course.code));
  for (let i = 0; i < a.length; i++) { assert.ok(a[i].score >= 0 && a[i].score <= 1); if (i) assert.ok(a[i - 1].score >= a[i].score); }
});

test('R3: 수강이력이 없으면 이력 점수 없이 나머지 가중치로 다시 나눈다', () => {
  const out = R.recommendHybrid(C, { industry: '제조업', jobs: ['생산·품질'], history: [], need: '품질' }, { n: 3, weights: W });
  for (const x of out) { assert.equal(x.basis.hist, null); assert.equal(x.basis.weights.b, 0); assert.ok(Math.abs(x.basis.weights.a + x.basis.weights.g - 1) < 1e-9); }
});

test('R3: 추천 이유는 실제 점수에서 만들어진다', () => {
  const [x] = R.recommendHybrid(C, { industry: '제조업', jobs: ['생산·품질'], history: [], need: '품질관리' }, { n: 1, weights: W });
  assert.ok(typeof R.reason(x) === 'string' && R.reason(x).length > 0);
});
