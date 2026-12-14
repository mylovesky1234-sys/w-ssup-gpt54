// TALK 성능 평가: 분기형 워크플로우(branch) vs 지식 전체 주입(full)
// 사용: ANTHROPIC_API_KEY=... node scripts/eval-talk.mjs [--mode both|branch|full] [--limit N] [--repeat N]
// 결과: data/eval/talk-results.json  (EVAL_MOCK=1 이면 가짜 응답으로 파이프라인만 점검하고 talk-results.mock.json 에 저장, 실측값이 아님)
import fs from 'node:fs';
import { installMeter, ask, costUSD, wilson, mean, pctl } from './eval-lib.mjs';

const args = Object.fromEntries(process.argv.slice(2).reduce((a, x, i, arr) => (x.startsWith('--') ? [...a, [x.slice(2), arr[i + 1] && !arr[i + 1].startsWith('--') ? arr[i + 1] : true]] : a), []));
const MOCK = process.env.EVAL_MOCK === '1';
if (!MOCK && !process.env.ANTHROPIC_API_KEY) { console.error('ANTHROPIC_API_KEY 환경변수가 필요합니다. (키는 채팅·코드에 적지 말고 내 PC 터미널에서만 지정하세요)'); process.exit(1); }
if (MOCK) process.env.ANTHROPIC_API_KEY = 'mock';

const modes = args.mode === 'branch' ? ['branch'] : args.mode === 'full' ? ['full'] : ['branch', 'full'];
const repeat = Math.max(1, Number(args.repeat) || 1);
const doc = JSON.parse(fs.readFileSync(new URL('../data/eval/talk-questions.json', import.meta.url), 'utf8'));
const qs = doc.questions.slice(0, Number(args.limit) || undefined);

if (MOCK) { // 가짜 Anthropic 응답(점검용)
  const real = globalThis.fetch;
  globalThis.fetch = async (u, o) => {
    if (!String(u).includes('api.anthropic.com')) return real(u, o);
    const b = JSON.parse(o.body);
    if (!b.stream) return new Response(JSON.stringify({ content: [{ text: '교통' }], usage: { input_tokens: 100, output_tokens: 3 } }));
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

const out = { meta: { dataKind: MOCK ? 'mock(실측 아님)' : 'real-measured', ranAt: new Date().toISOString(), model: 'claude-haiku-4-5-20251001', questionSet: doc._meta.status, n: qs.length, repeat, pricing: 'input $1 / output $5 per 1M tokens (추정)', method: doc._meta.how }, modes: {} };
for (const mode of modes) {
  if (mode === 'full') process.env.WORKFLOW_MODE = 'off'; else delete process.env.WORKFLOW_MODE;
  const { default: handler } = await import('../api/chat.js?mode=' + mode);
  const rows = [];
  for (const q of qs) for (let k = 0; k < repeat; k++) {
    const r = await ask(handler, { message: q.q, history: [] });
    const j = judge(q, r);
    rows.push({ id: q.id, cat: q.cat, type: q.type, q: q.q, pass: j.pass, why: j.why, refusal: r.refusal, ms: Math.round(r.ms), firstMs: r.firstMs && Math.round(r.firstMs), tokIn: r.tokIn, tokOut: r.tokOut, workflowCategory: r.category, answer: r.text.slice(0, 400) });
    process.stdout.write(`[${mode}] ${q.id} ${j.pass ? 'PASS' : 'FAIL'} ${Math.round(r.ms)}ms\n`);
  }
  const n = rows.length, ok = rows.filter((r) => r.pass).length;
  const ans = rows.filter((r) => r.type === 'answer'), ref = rows.filter((r) => r.type === 'refuse');
  const byCat = {};
  rows.forEach((r) => { (byCat[r.cat] ||= { n: 0, pass: 0 }).n++; if (r.pass) byCat[r.cat].pass++; });
  out.modes[mode] = {
    n, pass: ok, accuracy: ok / n, ci95: wilson(ok, n),
    answerAccuracy: ans.length ? ans.filter((r) => r.pass).length / ans.length : null,
    refusalCorrect: ref.length ? ref.filter((r) => r.pass).length / ref.length : null,
    avgMs: mean(rows.map((r) => r.ms)), p90Ms: pctl(rows.map((r) => r.ms), 0.9), avgFirstMs: mean(rows.filter((r) => r.firstMs).map((r) => r.firstMs)),
    avgTokIn: mean(rows.map((r) => r.tokIn)), avgTokOut: mean(rows.map((r) => r.tokOut)),
    avgCostUSD: mean(rows.map((r) => costUSD(r.tokIn, r.tokOut))), byCat, rows
  };
}
const file = new URL(MOCK ? '../data/eval/talk-results.mock.json' : '../data/eval/talk-results.json', import.meta.url);
fs.writeFileSync(file, JSON.stringify(out, null, 1));
for (const m of modes) { const s = out.modes[m]; console.log(`\n${m}: 정확도 ${(s.accuracy * 100).toFixed(1)}% (${s.pass}/${s.n}) CI95 ${s.ci95.map((x) => (x * 100).toFixed(1)).join('–')} · 평균 ${Math.round(s.avgMs)}ms · 입력 ${Math.round(s.avgTokIn)} / 출력 ${Math.round(s.avgTokOut)} tok`); }
console.log('저장:', file.pathname);
