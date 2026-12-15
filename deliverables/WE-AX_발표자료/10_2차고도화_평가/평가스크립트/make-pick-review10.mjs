// PICK 사람 검수표(10명): 독립 평가 30명 중 수강이력 없음 4명 + 있음 6명을 ID 순서로 고정 선택(결과를 보고 고르지 않음)
// 각 프로필의 LLM 판정 정답, R1(서비스 기존)·R3(하이브리드) 상위 5개와 실제 점수 기반 추천 이유를 나란히 보여 준다.
import fs from 'node:fs'; import vm from 'node:vm';
const ctx = {}; vm.createContext(ctx);
for (const f of ['courses-2026.js', 'pick-engine.js', 'pick-r3.js']) vm.runInContext(fs.readFileSync(new URL('../' + f, import.meta.url), 'utf8'), ctx);
const { SSUPPick, SSUPPickR3, SSUP_ANNUAL: C } = ctx;
const rd = (f) => JSON.parse(fs.readFileSync(new URL('../data/eval/pick/' + f, import.meta.url), 'utf8'));
const prof = rd('profiles-new.json').profiles; const truth = Object.fromEntries(rd('truth-new.json').items.map((x) => [x.id, new Set(x.truth)]));
const W = JSON.parse(fs.readFileSync(new URL('../data/eval/v2/pick-v2-results.json', import.meta.url), 'utf8')).meta.weights;
const title = Object.fromEntries(C.map((c) => [c.code, c.title]));
const pick = [...prof.filter((p) => !p.history.length).slice(0, 4), ...prof.filter((p) => p.history.length).slice(0, 6)];
const q = (s) => '"' + String(s ?? '').replace(/"/g, '""') + '"';
const rows = [['프로필', '업종', '직무', '연차', '교육요구', '수강이력', '방식', '순위', '과정코드', '과정명', 'LLM정답포함', '점수(0~100, 확률 아님)', '추천이유(실제 점수 기반)', '검수_적절함(O/X)', '검수_이유타당(1-3)', '메모']];
for (const p of pick) {
  const pool = new Set(SSUPPickR3.candidates(C, { industry: p.industry, history: p.history }).map((c) => c.code));
  const jobs = p.job === '기타' ? [] : [p.job];
  const r1 = SSUPPick.recommendByTags(C, { industry: p.industry, jobs }, { n: 50, upcomingOnly: false, exclude: p.history }).filter((x) => pool.has(x.course.code)).slice(0, 5);
  const r3 = SSUPPickR3.recommendHybrid(C, { industry: p.industry, jobs, history: p.history, need: p.need }, { n: 50, weights: W }).filter((x) => pool.has(x.course.code)).slice(0, 5);
  const base = [p.id, p.industry, p.job, p.years, p.need, p.history.map((h) => title[h]).join(' / ') || '없음'];
  r1.forEach((x, i) => rows.push([...base, 'R1(기존)', i + 1, x.course.code, x.course.title, truth[p.id].has(x.course.code) ? 'Y' : 'N', x.fit, '일치 태그: ' + x.matched.join(', '), '', '', '']));
  r3.forEach((x, i) => rows.push([...base, 'R3(하이브리드)', i + 1, x.course.code, x.course.title, truth[p.id].has(x.course.code) ? 'Y' : 'N', x.fit, SSUPPickR3.reason(x), '', '', '']));
  rows.push([...base, 'LLM정답 전체', '', [...truth[p.id]].join(' '), [...truth[p.id]].map((c) => title[c]).join(' / '), '', '', '', '정답 자체가 적절한가(O/X)', '', '']);
}
fs.writeFileSync(new URL('../data/eval/v2/review-pick10.csv', import.meta.url), '﻿' + rows.map((r) => r.map(q).join(',')).join('\n'));
console.log('저장: data/eval/v2/review-pick10.csv', pick.map((p) => p.id).join(' '), rows.length - 1, '행');
