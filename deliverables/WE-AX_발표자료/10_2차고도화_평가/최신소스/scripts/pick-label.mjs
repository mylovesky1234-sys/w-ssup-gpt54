// PICK 정답(적합 과정) 데이터 만들기 — 추천 알고리즘과 독립된 판정자(LLM)가 과정명만 보고 고른다.
// 사용: (PowerShell) $env:ANTHROPIC_API_KEY="..." ; node scripts/pick-label.mjs [--runs 3] [--concurrency 4] [--model claude-opus-5-5]
// 결과: data/eval/pick/truth.json (판정 원본·다수결) + data/eval/pick/truth-review.csv (사람 검수용, keep 열 수정 가능)
// 독립성: 판정자에게는 학습자 프로필과 "과정명 목록"만 준다. 과정 태그·업종구분·추천 결과·추천 코드는 주지 않는다.
// EVAL_MOCK=1 이면 무작위 가짜 판정으로 파이프라인만 점검한다(실측 아님, truth.mock.json 에 저장).
import './load-env.mjs';
import fs from 'node:fs';
import vm from 'node:vm';

const args = Object.fromEntries(process.argv.slice(2).reduce((a, x, i, arr) => (x.startsWith('--') ? [...a, [x.slice(2), arr[i + 1] && !arr[i + 1].startsWith('--') ? arr[i + 1] : true]] : a), []));
const MOCK = process.env.EVAL_MOCK === '1';
const RUNS = Math.max(1, Number(args.runs) || 3);
const MODEL = args.model || 'claude-opus-5-5';
if (!MOCK && !process.env.ANTHROPIC_API_KEY) { console.error('ANTHROPIC_API_KEY 환경변수가 필요합니다. (키는 채팅·코드에 적지 말고 내 PC 터미널에서만 지정하세요)'); process.exit(1); }

const ctx = {}; vm.createContext(ctx);
vm.runInContext(fs.readFileSync(new URL('../courses-2026.js', import.meta.url), 'utf8'), ctx);
const COURSES = ctx.SSUP_ANNUAL.map((c) => ({ code: c.code, title: c.title }));
const titleOf = Object.fromEntries(COURSES.map((c) => [c.code, c.title]));
// --profiles profiles-new.json --out truth-new : 다른 프로필 묶음(예: R3 독립 평가용)을 판정해 별도 파일로 저장
const PFILE = typeof args.profiles === 'string' ? args.profiles.replace(/[^\w.-]/g, '') : 'profiles.json';
const prof = JSON.parse(fs.readFileSync(new URL('../data/eval/pick/' + PFILE, import.meta.url), 'utf8')).profiles;
const limit = Number(args.limit) || prof.length;

const SYSTEM = `당신은 중소벤처기업연수원의 교육 상담 전문가입니다. 학습자 프로필을 보고, 주어진 2026년 과정 목록에서 이 학습자가 다음에 수강하기에 적합한 과정을 모두 고릅니다.
기준:
- 학습자의 업종·직무·연차·교육 요구에 실제로 도움이 되는 과정만 고른다.
- 이미 수강한 과정은 고르지 않는다.
- 업종이 제조업이 아니면 제조 현장 전용 과정(설비·공정·금형 등)은 직무상 꼭 필요할 때만 고른다.
- 보통 5~15개 사이가 되지만, 적합한 과정 수에 맞춰 판단한다. 억지로 개수를 채우지 않는다.
출력은 JSON 한 줄만: {"relevant":["SSUP-001", ...]}`;
const LIST = COURSES.map((c) => `${c.code} ${c.title}`).join('\n');

async function judge(p) {
  const user = `[학습자]\n- 업종: ${p.industry}\n- 직무: ${p.job}\n- 연차: ${p.years}년\n- 교육 요구: ${p.need}\n- 이미 수강한 과정: ${p.history.length ? p.history.map((h) => titleOf[h]).join(' / ') : '없음'}\n\n[2026 과정 목록]\n${LIST}`;
  if (MOCK) { const r = COURSES.filter(() => Math.random() < 0.04).map((c) => c.code); return { codes: r, in: 0, out: 0 }; }
  for (let i = 0; ; i++) {
    const res = await fetch('https://api.anthropic.com/v1/messages', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'x-api-key': process.env.ANTHROPIC_API_KEY, 'anthropic-version': '2023-06-01', 'anthropic-beta': 'server-side-fallback-2026-07-01' },
      body: JSON.stringify({ model: MODEL, max_tokens: 16000, output_config: { effort: 'high' }, fallbacks: 'default', system: SYSTEM, messages: [{ role: 'user', content: user }] })
    });
    if (!res.ok) {
      if (i < 4 && [429, 500, 502, 503, 529].includes(res.status)) { await new Promise((s) => setTimeout(s, 4000 * (i + 1))); continue; }
      throw new Error(`API ${res.status}: ${(await res.text()).slice(0, 300)}`);
    }
    const j = await res.json();
    if (j.stop_reason === 'refusal') throw new Error('모델이 판정을 거절함: ' + p.id);
    const text = (j.content || []).filter((b) => b.type === 'text').map((b) => b.text).join('');
    const m = text.match(/\{[\s\S]*\}/);
    let codes = [];
    try { codes = JSON.parse(m[0]).relevant || []; } catch { if (i < 2) continue; throw new Error('JSON 파싱 실패: ' + p.id + ' / ' + text.slice(0, 200)); }
    codes = [...new Set(codes.filter((c) => titleOf[c] && !p.history.includes(c)))];
    return { codes, in: j.usage?.input_tokens || 0, out: j.usage?.output_tokens || 0, model: j.model };
  }
}

const jac = (a, b) => { const A = new Set(a), B = new Set(b); const i = [...A].filter((x) => B.has(x)).length; const u = new Set([...A, ...B]).size; return u ? i / u : 1; };
const CONC = Math.max(1, Number(args.concurrency) || 4);
const items = []; let tin = 0, tout = 0;
async function labelOne(p) {
  const runs = [];
  for (let r = 0; r < RUNS; r++) { const x = await judge(p); runs.push(x.codes); tin += x.in; tout += x.out; }
  const votes = {}; runs.flat().forEach((c) => (votes[c] = (votes[c] || 0) + 1));
  const need = Math.floor(RUNS / 2) + 1;
  const truth = Object.keys(votes).filter((c) => votes[c] >= need).sort();
  const pair = []; for (let a = 0; a < runs.length; a++) for (let b = a + 1; b < runs.length; b++) pair.push(jac(runs[a], runs[b]));
  const it = { id: p.id, truth, votes, runs, agreement: pair.length ? pair.reduce((s, x) => s + x, 0) / pair.length : null };
  console.log(`${p.id} ${p.job}: 정답 ${truth.length}개 (판정 ${runs.map((r) => r.length).join('/')}개, 일치도 ${it.agreement == null ? '-' : (it.agreement * 100).toFixed(0) + '%'})`);
  return it;
}
const queue = prof.slice(0, limit); const done = {};
await Promise.all(Array.from({ length: CONC }, async () => { while (queue.length) { const p = queue.shift(); done[p.id] = await labelOne(p); } }));
prof.slice(0, limit).forEach((p) => items.push(done[p.id]));
const ag = items.filter((x) => x.agreement != null).map((x) => x.agreement);
const out = {
  meta: { dataKind: MOCK ? 'mock(실측 아님)' : 'llm-judge', ranAt: new Date().toISOString(), judgeModel: MODEL, runs: RUNS, rule: `${RUNS}회 독립 판정 중 과반(${Math.floor(RUNS / 2) + 1}회 이상) 선택된 과정을 정답으로 함`,
    independence: '판정자는 프로필과 과정명 목록만 봄. 과정 태그·업종구분·추천 알고리즘 결과는 사용하지 않음.',
    meanAgreementJaccard: ag.length ? ag.reduce((s, x) => s + x, 0) / ag.length : null, tokens: { in: tin, out: tout }, reviewed: false },
  items
};
const base = MOCK ? 'truth.mock' : typeof args.out === 'string' ? args.out.replace(/[^\w-]/g, '') : 'truth';
fs.writeFileSync(new URL(`../data/eval/pick/${base}.json`, import.meta.url), JSON.stringify(out, null, 1));
const csv = ['profile,code,title,votes,keep'];
for (const it of items) for (const [c, v] of Object.entries(it.votes).sort((a, b) => b[1] - a[1])) csv.push([it.id, c, '"' + titleOf[c].replace(/"/g, "'") + '"', `${v}/${RUNS}`, it.truth.includes(c) ? 'Y' : 'N'].join(','));
fs.writeFileSync(new URL(`../data/eval/pick/${base}-review.csv`, import.meta.url), '﻿' + csv.join('\n'));
console.log(`\n저장: data/eval/pick/${base}.json, ${base}-review.csv · 평균 판정 일치도(Jaccard) ${out.meta.meanAgreementJaccard == null ? '-' : (out.meta.meanAgreementJaccard * 100).toFixed(1) + '%'} · 토큰 입력 ${tin} / 출력 ${tout}`);
console.log('검수: truth-review.csv 의 keep 열(Y/N)을 고친 뒤 node scripts/eval-pick-truth.mjs --reviewed 로 평가하세요.');
