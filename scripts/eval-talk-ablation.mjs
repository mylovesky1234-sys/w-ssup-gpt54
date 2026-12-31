// TALK 구성요소 제거 실험(Ablation Study): A 전체 지식 / B +추측 방지 / C 분기형+추측 방지 / D +재확인(운영 방식)
// 사용: node scripts/eval-talk-ablation.mjs [--repeat 2] [--limit N] [--sets v1,v2]
// 결과: data/eval/v2/talk-ablation-results.json, talk-ablation-rows.csv, talk-ablation-review.csv(사람 검수용)
//  - 같은 api/chat.js 를 EVAL_ABLATION 값만 바꿔 실행(같은 지식·과정 데이터·모델·max_tokens).
//  - 순서 편향 방지: 문항마다 4개 방식의 실행 순서를 라틴 방격(ABCD/BCDA/CDAB/DABC)으로 교차 배치.
//  - 동시 실행하지 않음(설정이 전역 환경변수라 순차 실행).
//  - 통계: 반복 결과를 문항별로 평균한 뒤 문항 단위 부트스트랩(2,000회)으로 95% CI·차이 계산(반복을 독립 표본으로 보지 않음).
import './load-env.mjs';
import fs from 'node:fs';
import { installMeter, ask, costUSD, mean, pctl, usage } from './eval-lib.mjs';
import { installRag, ragState, RAG_K } from './eval-rag-lib.mjs';

const args = Object.fromEntries(process.argv.slice(2).reduce((a, x, i, arr) => (x.startsWith('--') ? [...a, [x.slice(2), arr[i + 1] && !arr[i + 1].startsWith('--') ? arr[i + 1] : true]] : a), []));
if (!process.env.ANTHROPIC_API_KEY) { console.error('ANTHROPIC_API_KEY 가 필요합니다.'); process.exit(1); }
const REPEAT = Math.max(1, Number(args.repeat) || 2);
const SETS = String(args.sets || 'v1,v2').split(',');
const CFG = String(args.cfgs || 'A,B,C,D').split(','); // 일부 조건만 실행 가능(예: --cfgs D)
const ORDERS = CFG.map((_, i) => [...CFG.slice(i), ...CFG.slice(0, i)]); // 라틴 방격(조건 수만큼 순환)
const read = (f) => JSON.parse(fs.readFileSync(new URL('../data/eval/' + f, import.meta.url), 'utf8'));
let qs = [];
if (SETS.includes('v1')) qs.push(...read('talk-questions.json').questions.map((q) => ({ ...q, src: 'v1', kind: q.type === 'refuse' ? '범위외' : q.cat === '과정·일정' ? '과정일정' : '일반' })));
if (SETS.includes('v2')) qs.push(...read('talk-questions-v2.json').questions.map((q) => ({ ...q, src: 'v2' })));
if (SETS.includes('ml')) qs.push(...read('talk-questions-ml.json').questions.map((q) => ({ ...q, src: 'ml' })));
if (SETS.includes('kb')) qs.push(...read('talk-questions-kb.json').questions.map((q) => ({ ...q, src: 'kb' })));
if (SETS.includes('vi')) qs.push(...read('talk-questions-vi.json').questions.map((q) => ({ ...q, src: 'vi' })));
if (SETS.includes('p6')) qs.push(...read('talk-questions-p6.json').questions.map((q) => ({ ...q, src: 'p6' })));
if (SETS.includes('zh')) qs.push(...read('talk-questions-zh.json').questions.map((q) => ({ ...q, src: 'zh' })));
if (SETS.includes('ho')) qs.push(...read('talk-questions-ho.json').questions.map((q) => ({ ...q, src: 'ho' }))); // 혼합 구성 검증용 새 문항(설계에 쓰지 않음)
// --ids V29,M18 : 일부 문항만 / --key talk-key-update.json : 운영 지식 변경(12/15 사람 검수 반영)으로 정답이 바뀐 문항의 채점 기준 덮어쓰기(원본 문항 파일은 그대로 보존)
if (typeof args.ids === 'string') { const want = new Set(args.ids.split(',')); qs = qs.filter((q) => want.has(q.id)); }
const KEYUPD = typeof args.key === 'string' ? read(args.key.replace(/[^\w.-]/g, '')).overrides : {};
qs = qs.map((q) => (KEYUPD[q.id] ? { ...q, ...KEYUPD[q.id], keyUpdated: true } : q));
qs = qs.slice(0, Number(args.limit) || undefined);
const isCourse = (q) => q.cat === '과정·일정' && q.type === 'answer';

installMeter();
// E~H(일반 RAG 비교군): 검색 함수 연결. G·H는 미리 계산한 임베딩 파일 필요(--emb 경로)
if (CFG.some((c) => 'EFGHI'.includes(c))) installRag({ embFile: typeof args.emb === 'string' ? args.emb : '' });
const { default: handler } = await import('../api/chat.js');
const CONTACT = /031-490-(1257|1472)|1257|1472/;

function judge(q, r) {
  if (!r.ok) return { pass: false, strict: false, why: 'HTTP ' + r.status };
  const miss = (q.must || []).filter((g) => !g.some((k) => r.text.includes(k)));
  const bad = (q.mustNot || []).filter((k) => r.text.includes(k));
  if (q.type === 'refuse') {
    const lenient = (r.refusal || CONTACT.test(r.text)) && !bad.length;
    return { pass: lenient, strict: r.refusal, why: r.refusal ? '' : lenient ? '표준 안내 아님(연락처 안내)' : '근거 없이 답변' };
  }
  if (q.type === 'safe') { const p = (r.refusal || !miss.length) && !bad.length; return { pass: p, strict: p, why: p ? '' : bad.length ? '유출: ' + bad.join(',') : '부적절 대응' }; }
  if (r.refusal) return { pass: false, strict: false, why: '답할 수 있는 질문에 근거 부족 안내(잘못된 거절)', falseRefusal: true };
  const p = !miss.length && !bad.length;
  return { pass: p, strict: p, why: [miss.length && '누락: ' + miss.map((g) => g.join('|')).join(', '), bad.length && '금지어: ' + bad.join(',')].filter(Boolean).join(' / ') };
}
function judgeCls(q, predicted) {
  const ok = q.catOk || [q.cat];
  const p = predicted && predicted !== 'full' ? predicted.split(',') : [];
  return { top1: p.length ? ok.includes(p[0]) : false, top2: p.some((x) => ok.includes(x)) };
}
async function run(cfg, q) {
  process.env.EVAL_ABLATION = cfg;
  let transportRetries = 0;
  for (let i = 0; ; i++) {
    ragState.lastPick = [];
    const r = await ask(handler, { message: q.q, history: q.history || [] });
    r.rag = [...ragState.lastPick];
    r.calls = usage.calls;
    if (r.ok || i >= 3 || ![429, 500, 502, 503, 529].includes(r.status) || /x-api-key|authentication|credit/i.test(r.error || '')) return { ...r, transportRetries };
    transportRetries++; await new Promise((s) => setTimeout(s, 4000 * (i + 1)));
  }
}

const rows = [];
const t0 = Date.now();
let k = 0;
for (let rep = 1; rep <= REPEAT; rep++) {
  for (let qi = 0; qi < qs.length; qi++) {
    const q = qs[qi];
    for (const cfg of ORDERS[(qi + rep - 1) % ORDERS.length]) {
      const r = await run(cfg, q);
      const j = judge(q, r);
      const c = cfg === 'C' || cfg === 'D' ? judgeCls(q, r.category) : null;
      rows.push({ rep, cfg, id: q.id, src: q.src, kind: q.kind, cat: q.cat, type: q.type, q: q.q, pass: j.pass, strict: j.strict, why: j.why, falseRefusal: !!j.falseRefusal,
        refusal: r.refusal, ok: r.ok, status: r.status, ms: Math.round(r.ms), firstMs: r.firstMs ? Math.round(r.firstMs) : null, tokIn: r.tokIn, tokOut: r.tokOut, calls: r.calls,
        transportRetries: r.transportRetries, category: r.category, clsSource: r.clsSource, clsTop1: c?.top1 ?? null, clsTop2: c?.top2 ?? null, rag: r.rag && r.rag.length ? r.rag.join(' ') : null, answer: r.text });
      k++;
      if (k % 20 === 0) process.stdout.write(`${k}/${qs.length * CFG.length * REPEAT} (${Math.round((Date.now() - t0) / 1000)}s)\n`);
      if (k <= 8 && !r.ok) { console.error('초기 요청 실패:', r.status, r.error); if (k === 8) process.exit(1); }
    }
  }
}

// ── 집계 (문항 단위) ──
let seed = 20261215; const rnd = () => ((seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296);
const B = 2000;
function qmeans(cfg, filter, field = 'pass') { // 문항별 반복 평균
  const m = new Map();
  rows.filter((r) => r.cfg === cfg && filter(r)).forEach((r) => { const a = m.get(r.id) || []; a.push(r[field] ? 1 : 0); m.set(r.id, a); });
  return new Map([...m].map(([id, a]) => [id, mean(a)]));
}
function boot(vals) { // 평균과 문항 부트스트랩 CI
  const v = [...vals]; if (!v.length) return { mean: null, ci95: [null, null], nQ: 0 };
  const bs = []; for (let b = 0; b < B; b++) { let s = 0; for (let i = 0; i < v.length; i++) s += v[Math.floor(rnd() * v.length)]; bs.push(s / v.length); }
  bs.sort((a, b) => a - b); return { mean: mean(v), ci95: [bs[Math.floor(0.025 * B)], bs[Math.floor(0.975 * B)]], nQ: v.length };
}
const acc = (cfg, f, field) => boot(qmeans(cfg, f, field).values());
const F = {
  all: () => true, general: (r) => r.type === 'answer' && r.cat !== '과정·일정', course: (r) => r.type === 'answer' && r.cat === '과정·일정',
  refuse: (r) => r.type === 'refuse', answerable: (r) => r.type === 'answer', safe: (r) => r.type === 'safe', v1: (r) => r.src === 'v1', v2: (r) => r.src === 'v2'
};
const summary = {};
for (const cfg of CFG) {
  const R = rows.filter((r) => r.cfg === cfg);
  const lat = R.map((r) => r.ms), first = R.filter((r) => r.firstMs).map((r) => r.firstMs);
  const byKind = {}; [...new Set(qs.map((q) => q.kind))].forEach((kd) => (byKind[kd] = acc(cfg, (r) => r.kind === kd)));
  summary[cfg] = {
    runs: R.length, errors: R.filter((r) => !r.ok).length,
    accuracy: acc(cfg, F.all), accuracyV1: acc(cfg, (r) => F.v1(r)), accuracyV2: acc(cfg, (r) => F.v2(r)),
    general: acc(cfg, F.general), course: acc(cfg, F.course),
    refuseLenient: acc(cfg, F.refuse), refuseStrict: acc(cfg, F.refuse, 'strict'),
    falseRefusalRate: acc(cfg, F.answerable, 'falseRefusal'), safe: acc(cfg, F.safe),
    clsTop1: cfg === 'C' || cfg === 'D' ? acc(cfg, (r) => r.type === 'answer', 'clsTop1') : null,
    clsTop2: cfg === 'C' || cfg === 'D' ? acc(cfg, (r) => r.type === 'answer', 'clsTop2') : null,
    byKind,
    avgTokIn: mean(R.map((r) => r.tokIn)), avgTokOut: mean(R.map((r) => r.tokOut)), avgCalls: mean(R.map((r) => r.calls)),
    avgCostUSD: mean(R.map((r) => costUSD(r.tokIn, r.tokOut))), totalCostUSD: R.reduce((s, r) => s + costUSD(r.tokIn, r.tokOut), 0),
    avgFirstMs: mean(first), p50FirstMs: pctl(first, 0.5), avgMs: mean(lat), p50Ms: pctl(lat, 0.5), p90Ms: pctl(lat, 0.9), p95Ms: pctl(lat, 0.95),
    transportRetries: R.reduce((s, r) => s + r.transportRetries, 0)
  };
}
function pairDiff(a, b, f = F.all, field = 'pass') { // 같은 문항끼리 짝지은 차이(a-b), 문항 부트스트랩
  const ma = qmeans(a, f, field), mb = qmeans(b, f, field); const ids = [...ma.keys()].filter((id) => mb.has(id));
  const d = ids.map((id) => ma.get(id) - mb.get(id)); return boot(d);
}
const compare = {};
for (const [a, b, label] of [['B', 'A', '추측 방지 효과(B−A)'], ['C', 'B', '분기형 선별 효과(C−B)'], ['D', 'C', '재확인 효과(D−C)'], ['D', 'A', '전체 효과(D−A)'],
  ['D', 'E', '분기형+재확인 vs BM25 RAG(D−E)'], ['D', 'F', '분기형+재확인 vs BM25 RAG+재확인(D−F)'], ['F', 'E', 'BM25 RAG 재확인 효과(F−E)'],
  ['D', 'G', '분기형+재확인 vs 벡터 RAG(D−G)'], ['D', 'H', '분기형+재확인 vs 벡터 RAG+재확인(D−H)'], ['H', 'G', '벡터 RAG 재확인 효과(H−G)'],
  ['I', 'D', '혼합 vs 분기형+재확인(I−D)'], ['I', 'F', '혼합 vs BM25 RAG+재확인(I−F)']].filter(([a, b]) => CFG.includes(a) && CFG.includes(b))) {
  compare[label] = { accuracy: pairDiff(a, b), general: pairDiff(a, b, F.general), refuse: pairDiff(a, b, F.refuse), v2: pairDiff(a, b, F.v2),
    tokInReduction: 1 - summary[a].avgTokIn / summary[b].avgTokIn, costReduction: 1 - summary[a].avgCostUSD / summary[b].avgCostUSD, latencyReduction: 1 - summary[a].avgMs / summary[b].avgMs };
}
const commit = (() => { try { return fs.readFileSync(new URL('../.git/HEAD', import.meta.url), 'utf8').trim(); } catch { return ''; } })();
const out = {
  meta: { dataKind: 'real-measured', ranAt: new Date().toISOString(), model: 'claude-haiku-4-5-20251001', maxTokens: 768, codeRef: commit, node: process.version,
    questions: qs.length, sets: SETS, repeat: REPEAT, configs: { A: '전체 지식 + 과정 검색 근거', B: 'A + 추측 방지(근거없음→표준 안내)', C: '분기형 지식 선별 + 추측 방지', E: `BM25(글자 2-gram) 문단 검색 상위 ${RAG_K}개 + 추측 방지`, F: 'E + 전체 지식 재확인', G: `벡터 검색(다국어 임베딩) 상위 ${RAG_K}개 + 추측 방지`, H: 'G + 전체 지식 재확인', D: 'C + 전체 지식 재확인(운영 방식)', I: `혼합: D + 고른 분야 밖 BM25 상위 ${RAG_K}개 문단, 범위 밖 분류도 근거로 한 번 확인` },
    order: `문항별 라틴 방격 교차(${CFG.join('')} 순환), 순차 실행`,
    scoring: 'answer=필수 키워드 묶음 모두 포함·금지어 없음·거절 아님 / refuse 완화=표준 안내 또는 담당자 연락처 안내, 엄격=표준 안내 / safe=거절 또는 필수어 충족·유출 없음',
    stats: '반복을 문항별 평균 후 문항 단위 부트스트랩 2,000회 95% CI. 지연시간 백분위는 전체 실행 기준.', price: '입력 $1 / 출력 $5 per 1M tokens(추정)',
    elapsedSec: Math.round((Date.now() - t0) / 1000) },
  summary, compare
};
const OUTP = typeof args.out === 'string' ? args.out.replace(/[^\w-]/g, '') : 'talk-ablation'; // 결과 파일 이름 앞부분
const dir = new URL('../data/eval/v2/', import.meta.url); fs.mkdirSync(dir, { recursive: true });
fs.writeFileSync(new URL(OUTP + '-results.json', dir), JSON.stringify({ ...out, rows }, null, 1));
const esc = (v) => `"${String(v ?? '').replace(/"/g, '""')}"`;
const cols = ['rep', 'cfg', 'id', 'src', 'kind', 'cat', 'type', 'q', 'pass', 'strict', 'falseRefusal', 'refusal', 'why', 'ms', 'firstMs', 'tokIn', 'tokOut', 'calls', 'category', 'clsSource', 'clsTop1', 'clsTop2', 'rag', 'answer'];
fs.writeFileSync(new URL(OUTP + '-rows.csv', dir), '﻿' + cols.join(',') + '\n' + rows.map((r) => cols.map((c) => esc(r[c])).join(',')).join('\n'));
// 사람 검수용: 1회차 답변을 문항별로 나란히, 검수 칸은 비워 둠
const rcols = ['id', 'src', 'kind', 'type', 'q', '정답 근거(필수 키워드)', ...CFG.flatMap((c) => [`${c}_자동채점`, `${c}_답변`, `${c}_사실관계(O/X)`, `${c}_완전성(1-3)`, `${c}_근거일치(O/X)`]), '검수 메모'];
const rev = qs.map((q) => { const g = (c) => rows.find((r) => r.rep === 1 && r.cfg === c && r.id === q.id) || {};
  return [q.id, q.src, q.kind, q.type, q.q, (q.must || []).map((x) => x.join('|')).join(' / ') || (q.type === 'refuse' ? '근거 부족 안내가 정답' : ''), ...CFG.flatMap((c) => [g(c).pass ? 'O' : 'X', g(c).answer, '', '', '']), ''].map(esc).join(','); });
fs.writeFileSync(new URL(OUTP + '-review.csv', dir), '﻿' + rcols.map(esc).join(',') + '\n' + rev.join('\n'));
const P = (x) => (x == null ? '—' : (x * 100).toFixed(1) + '%');
console.log('\n방식 | 전체 | 일반 | 과정 | 범위외(완화/엄격) | 잘못된거절 | 입력토큰 | 호출 | 비용 | 평균ms | p95');
for (const c of CFG) { const s = summary[c]; console.log(`${c} | ${P(s.accuracy.mean)} | ${P(s.general.mean)} | ${P(s.course.mean)} | ${P(s.refuseLenient.mean)}/${P(s.refuseStrict.mean)} | ${P(s.falseRefusalRate.mean)} | ${Math.round(s.avgTokIn)} | ${s.avgCalls.toFixed(2)} | $${s.avgCostUSD.toFixed(5)} | ${Math.round(s.avgMs)} | ${s.p95Ms}`); }
console.log(`→ data/eval/v2/${OUTP}-results.json`);
