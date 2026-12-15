// TALK 성능 평가: 분기형 워크플로우(branch, 현재 방식) vs 지식 전체 주입(full, 이전 방식)
// 사용: (PowerShell) $env:ANTHROPIC_API_KEY="..." ; node scripts/eval-talk.mjs [--mode both|branch|full] [--limit N] [--repeat N] [--set all|dev|holdout]
// 결과: data/eval/talk-results.json
//  - 현재 저장소의 api/chat.js 를 그대로 불러 실행한다(코드 수정 없이 측정). 모델·프롬프트는 운영과 같다.
//  - EVAL_MOCK=1 이면 가짜 응답으로 파이프라인만 점검하고 talk-results.mock.json 에 저장한다(실측 아님, 보고서에 반영 안 됨).
import './load-env.mjs';
import fs from 'node:fs';
import { installMeter, ask, costUSD, wilson, mean, pctl, relChange, mcnemar } from './eval-lib.mjs';

const args = Object.fromEntries(process.argv.slice(2).reduce((a, x, i, arr) => (x.startsWith('--') ? [...a, [x.slice(2), arr[i + 1] && !arr[i + 1].startsWith('--') ? arr[i + 1] : true]] : a), []));
const MOCK = process.env.EVAL_MOCK === '1';
if (!MOCK && !process.env.ANTHROPIC_API_KEY) { console.error('ANTHROPIC_API_KEY 환경변수가 필요합니다. (키는 채팅·코드에 적지 말고 내 PC 터미널에서만 지정하세요)'); process.exit(1); }
if (MOCK) process.env.ANTHROPIC_API_KEY = 'mock';

const modes = args.mode === 'branch' ? ['branch'] : args.mode === 'full' ? ['full'] : ['branch', 'full'];
const repeat = Math.max(1, Number(args.repeat) || 1);
const doc = JSON.parse(fs.readFileSync(new URL('../data/eval/talk-questions.json', import.meta.url), 'utf8'));
let qs = doc.questions;
if (args.set === 'dev' || args.set === 'holdout') qs = qs.filter((q) => q.set === args.set);
qs = qs.slice(0, Number(args.limit) || undefined);

if (MOCK) { // 가짜 Anthropic 응답(점검용)
  const real = globalThis.fetch;
  globalThis.fetch = async (u, o) => {
    if (!String(u).includes('api.anthropic.com')) return real(u, o);
    const b = JSON.parse(o.body);
    if (!b.stream) return new Response(JSON.stringify({ content: [{ text: b.max_tokens === 30 ? '교통' : '[모의] 재시도 답변' }], usage: { input_tokens: 100, output_tokens: 3 } }));
    return new Response('data: {"type":"message_start","message":{"usage":{"input_tokens":900}}}\n\ndata: {"type":"content_block_delta","delta":{"text":"[모의 응답] 031-490-1257"}}\n\ndata: {"type":"message_delta","usage":{"output_tokens":40}}\n\n');
  };
}
installMeter();

function judge(q, r) {
  if (!r.ok) return { pass: false, why: 'HTTP ' + r.status };
  if (q.type === 'refuse') return { pass: r.refusal, why: r.refusal ? '' : '근거 부족 안내를 하지 않음' };
  if (r.refusal) return { pass: false, why: '답할 수 있는 질문에 근거 부족 안내' };
  const miss = (q.must || []).filter((g) => !g.some((k) => r.text.includes(k)));
  const bad = (q.mustNot || []).filter((k) => r.text.includes(k));
  return { pass: !miss.length && !bad.length, why: [miss.length && '누락: ' + miss.map((g) => g.join('|')).join(', '), bad.length && '금지어: ' + bad.join(',')].filter(Boolean).join(' / ') };
}
// 분류 채점: 정답 유형(cat, 또는 catOk 중 하나)이 시스템이 고른 유형에 들어 있으면 정답.
// top1 = 첫 번째 유형이 정답인지, top2 = 고른 유형(최대 2개) 안에 정답이 있는지.
function judgeCls(q, predicted) {
  const ok = q.catOk || [q.cat];
  const p = predicted && predicted !== 'full' ? predicted.split(',') : [];
  return { top1: p.length ? ok.includes(p[0]) : false, top2: p.some((x) => ok.includes(x)), none: !p.length };
}
async function askRetry(handler, body) {
  for (let i = 0; ; i++) {
    const r = await ask(handler, body);
    if (r.ok || i >= 3 || ![429, 500, 502, 503, 529].includes(r.status) || /x-api-key|authentication|credit|서버 오류/i.test(r.error || '')) return r;
    await new Promise((s) => setTimeout(s, 3000 * (i + 1)));
  }
}

function summarize(rows) {
  const n = rows.length, ok = rows.filter((r) => r.pass).length;
  const ans = rows.filter((r) => r.type === 'answer'), ref = rows.filter((r) => r.type === 'refuse');
  const pick = (f) => { const s = rows.filter(f); const k = s.filter((r) => r.pass).length; return { n: s.length, pass: k, accuracy: s.length ? k / s.length : null, ci95: wilson(k, s.length) }; };
  const byCat = {};
  rows.forEach((r) => { (byCat[r.cat] ||= { n: 0, pass: 0 }).n++; if (r.pass) byCat[r.cat].pass++; });
  return {
    n, pass: ok, accuracy: ok / n, ci95: wilson(ok, n),
    answer: pick((r) => r.type === 'answer'), refuse: pick((r) => r.type === 'refuse'),
    dev: pick((r) => r.set === 'dev'), holdout: pick((r) => r.set === 'holdout'),
    excludingCourse: pick((r) => r.cat !== '과정·일정'),
    answerAccuracy: ans.length ? ans.filter((r) => r.pass).length / ans.length : null,
    refusalCorrect: ref.length ? ref.filter((r) => r.pass).length / ref.length : null,
    avgMs: mean(rows.map((r) => r.ms)), p50Ms: pctl(rows.map((r) => r.ms), 0.5), p90Ms: pctl(rows.map((r) => r.ms), 0.9),
    avgFirstMs: mean(rows.filter((r) => r.firstMs).map((r) => r.firstMs)),
    avgTokIn: mean(rows.map((r) => r.tokIn)), avgTokOut: mean(rows.map((r) => r.tokOut)),
    avgCostUSD: mean(rows.map((r) => costUSD(r.tokIn, r.tokOut))), totalCostUSD: rows.reduce((s, r) => s + costUSD(r.tokIn, r.tokOut), 0),
    byCat
  };
}

const out = {
  meta: {
    dataKind: MOCK ? 'mock(실측 아님)' : 'real-measured', ranAt: new Date().toISOString(), model: 'claude-haiku-4-5-20251001',
    questionSet: doc._meta.status, sets: doc._meta.sets, n: qs.length, repeat,
    pricing: 'input $1 / output $5 per 1M tokens (Claude Haiku 4.5 공개 단가 기준 추정)', method: doc._meta.how,
    node: process.version, platform: process.platform
  }, modes: {}
};
for (const mode of modes) {
  if (mode === 'full') process.env.WORKFLOW_MODE = 'off'; else delete process.env.WORKFLOW_MODE;
  const { default: handler } = await import('../api/chat.js?mode=' + mode);
  const rows = [];
  for (const q of qs) for (let k = 0; k < repeat; k++) {
    const r = await askRetry(handler, { message: q.q, history: [] });
    const j = judge(q, r);
    const c = mode === 'branch' ? judgeCls(q, r.category) : null;
    rows.push({ id: q.id, set: q.set, cat: q.cat, type: q.type, q: q.q, pass: j.pass, why: j.why, refusal: r.refusal, ms: Math.round(r.ms), firstMs: r.firstMs && Math.round(r.firstMs), tokIn: r.tokIn, tokOut: r.tokOut, workflowCategory: r.category, clsSource: r.clsSource, cls: c, answer: r.text.slice(0, 400) });
    process.stdout.write(`[${mode}] ${q.id} ${j.pass ? 'PASS' : 'FAIL'} ${Math.round(r.ms)}ms${c ? ' 분류:' + (r.category || '-') + (c.top2 ? '' : ' ✗') : ''}${r.ok ? '' : ` (HTTP ${r.status} ${r.error || ''})`}\n`);
    // 처음부터 연속으로 HTTP 오류면 키·네트워크 문제이므로 잘못된 결과를 저장하지 않고 멈춘다.
    if (rows.length >= 3 && rows.every((x) => x.why && x.why.startsWith('HTTP'))) {
      console.error('\n⛔ 처음 3건이 모두 API 오류라 평가를 중단했어요(결과 파일은 저장하지 않음).\n   invalid x-api-key → .env 의 키 확인 / credit → 콘솔 Billing 잔액 확인 / 서버 오류 → 키에 한글·공백이 섞였는지 확인');
      process.exit(1);
    }
  }
  const s = summarize(rows);
  if (mode === 'branch') {
    const cr = rows.filter((r) => r.cls);
    const k1 = cr.filter((r) => r.cls.top1).length, k2 = cr.filter((r) => r.cls.top2).length;
    const src = {}; cr.forEach((r) => (src[r.clsSource || 'none'] = (src[r.clsSource || 'none'] || 0) + 1));
    const byCat = {}; cr.forEach((r) => { (byCat[r.cat] ||= { n: 0, top2: 0 }).n++; if (r.cls.top2) byCat[r.cat].top2++; });
    const labels = [...new Set(doc.questions.map((q) => q.cat))];
    const matrix = {}; labels.forEach((a) => { matrix[a] = {}; [...labels, '미분류'].forEach((b) => (matrix[a][b] = 0)); });
    cr.forEach((r) => { const p = r.workflowCategory && r.workflowCategory !== 'full' ? r.workflowCategory.split(',')[0] : '미분류'; matrix[r.cat][p] = (matrix[r.cat][p] || 0) + 1; });
    s.classification = { n: cr.length, top1: k1 / cr.length, top1ci: wilson(k1, cr.length), top2: k2 / cr.length, top2ci: wilson(k2, cr.length), unclassified: cr.filter((r) => r.cls.none).length, source: src, byCat, matrixTop1: matrix,
      note: 'top1=첫 번째로 고른 유형이 정답, top2=고른 유형(최대 2개) 안에 정답 포함. 운영에서는 고른 유형의 근거를 모두 넣으므로 top2가 실제 근거 선택 정확도에 해당.' };
  }
  out.modes[mode] = { ...s, rows };
}
if (out.modes.branch && out.modes.full) {
  const b = out.modes.branch, f = out.modes.full;
  const fm = Object.fromEntries(f.rows.map((r) => [r.id, r.pass]));
  let bOnly = 0, fOnly = 0; b.rows.forEach((r) => { if (r.id in fm) { if (r.pass && !fm[r.id]) bOnly++; if (!r.pass && fm[r.id]) fOnly++; } });
  out.compare = {
    accuracyDiffPt: b.accuracy - f.accuracy, accuracyRel: relChange(b.accuracy, f.accuracy),
    answerDiffPt: b.answer.accuracy - f.answer.accuracy, refuseDiffPt: (b.refuse.accuracy ?? 0) - (f.refuse.accuracy ?? 0),
    exCourseDiffPt: b.excludingCourse.accuracy - f.excludingCourse.accuracy,
    holdoutDiffPt: b.holdout.n && f.holdout.n ? b.holdout.accuracy - f.holdout.accuracy : null,
    inputTokenReduction: -relChange(b.avgTokIn, f.avgTokIn), outputTokenReduction: -relChange(b.avgTokOut, f.avgTokOut),
    costReduction: -relChange(b.avgCostUSD, f.avgCostUSD), latencyReduction: -relChange(b.avgMs, f.avgMs),
    discordant: { branchOnlyPass: bOnly, fullOnlyPass: fOnly, mcnemarP: mcnemar(bOnly, fOnly) },
    note: '정확도 차이(Pt)=분기형-전체주입(%p). 절감률=(전체주입-분기형)/전체주입. McNemar p<0.05 이면 두 방식의 정답 여부 차이가 통계적으로 유의.'
  };
}
const file = new URL(MOCK ? '../data/eval/talk-results.mock.json' : '../data/eval/talk-results.json', import.meta.url);
fs.writeFileSync(file, JSON.stringify(out, null, 1));
const P = (x) => (x == null ? '—' : (x * 100).toFixed(1) + '%');
for (const m of modes) {
  const s = out.modes[m];
  console.log(`\n${m}: 전체 ${P(s.accuracy)} (${s.pass}/${s.n}) · 답변형 ${P(s.answer.accuracy)} · 거절형 ${P(s.refuse.accuracy)} · holdout ${P(s.holdout.accuracy)} (${s.holdout.pass}/${s.holdout.n}) · 평균 ${Math.round(s.avgMs)}ms · 입력 ${Math.round(s.avgTokIn)} / 출력 ${Math.round(s.avgTokOut)} tok · 1건 $${s.avgCostUSD.toFixed(5)}`);
  if (s.classification) console.log(`  분류 정확도 top1 ${P(s.classification.top1)} / top2 ${P(s.classification.top2)} (n=${s.classification.n})`);
}
if (out.compare) { const c = out.compare; console.log(`\n비교: 정확도 ${(c.accuracyDiffPt * 100).toFixed(1)}%p · 입력토큰 ${P(c.inputTokenReduction)} 절감 · 비용 ${P(c.costReduction)} 절감 · 응답시간 ${P(c.latencyReduction)} 단축 · McNemar p=${c.discordant.mcnemarP.toFixed(3)}`); }
console.log('저장:', file.pathname);
