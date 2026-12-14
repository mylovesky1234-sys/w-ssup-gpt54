// API 없이 실측 가능한 계층 평가: 질문 분류(키워드), 근거 선별, 컨텍스트 크기, 범위 밖 차단, 개인정보 마스킹
// 사용: node scripts/eval-offline.mjs   → data/eval/offline-results.json
// ※ 이 평가는 "AI 답변의 정확도"가 아니라, 모델에 어떤 근거가 전달되는지(검색·분류 계층)를 재는 것이다.
import fs from 'node:fs';
import { wilson, mean } from './eval-lib.mjs';
import { maskText } from '../api/_pii.js';

process.env.ANTHROPIC_API_KEY = 'offline-eval';
let lastSystem = '';
globalThis.fetch = async (u, o) => { // 가짜 Anthropic: 분류 호출은 실패시켜 키워드 분류로 가게 하고, 답변 호출에서는 전달된 system(근거)만 기록
  const b = JSON.parse(o.body);
  if (!b.stream) return new Response('{}', { status: 500 });
  lastSystem = b.system;
  return new Response('data: {"type":"message_start","message":{"usage":{"input_tokens":1}}}\n\ndata: {"type":"content_block_delta","delta":{"text":"x"}}\n\n');
};
const doc = JSON.parse(fs.readFileSync(new URL('../data/eval/talk-questions.json', import.meta.url), 'utf8'));
const answerQs = doc.questions.filter((q) => q.type === 'answer');

async function run(mode) {
  if (mode === 'full') process.env.WORKFLOW_MODE = 'off'; else delete process.env.WORKFLOW_MODE;
  const { default: h } = await import('../api/chat.js?off=' + mode);
  const call = async (q) => {
    lastSystem = '';
    const res = await h(new Request('http://e/api/chat', { method: 'POST', body: JSON.stringify({ message: q, history: [] }) }));
    await res.text();
    return { refusal: res.headers.get('X-Answer-Mode') === 'refusal', category: decodeURIComponent(res.headers.get('X-Workflow-Category') || ''), system: lastSystem };
  };
  return call;
}
const hit = (sys, q) => (q.must || []).every((g) => g.some((k) => sys.includes(k)));

const branch = await run('branch'), full = await run('full');
const rows = [];
for (const q of answerQs) {
  const b = await branch(q.q), f = await full(q.q);
  rows.push({ id: q.id, cat: q.cat, predicted: b.category, catOk: b.category.split(',').includes(q.cat), refused: b.refusal, recallBranch: !b.refusal && hit(b.system, q), recallFull: hit(f.system, q), charsBranch: b.system.length, charsFull: f.system.length });
}
const n = rows.length, k = (f) => rows.filter(f).length;
const unclassified = k((r) => !r.predicted || r.predicted === 'full'), catOk = k((r) => r.catOk), recB = k((r) => r.recallBranch), recF = k((r) => r.recallFull), falseRef = k((r) => r.refused);
const avgB = mean(rows.filter((r) => !r.refused).map((r) => r.charsBranch)), avgF = mean(rows.map((r) => r.charsFull));

// 개인정보 마스킹: 가려져야 하는 문자열 vs 그대로 두어야 하는 문자열
const pii = ['연락처 010-1234-5678 입니다', '메일 hong.gildong@kosmes.or.kr 로 보내주세요', '주민번호 900101-1234567', '카드 1234 5678 9012 3456', '전화 031-490-1257 아니고 02-123-4567', '내 번호는 01098765432', 'abc_def+1@test.co.kr', '010 2222 3333로 연락', '제 이메일 a.b@c.com 이에요', '주민 8505152345678'];
const keep = ['수료증 재발급은 어떻게 하나요', '출석률 80% 기준이 뭐예요', '2026년 3월 과정 알려줘', '인화1관 3층 세탁실이 어디예요', '셔틀버스 08:30 출발이 맞나요', '연수비 30~50% 환급되나요'];
const leak = (s) => /\d{3}[- ]?\d{3,4}[- ]?\d{4}|@[\w.-]+\.[a-z]{2,}|\d{6}-?\d{7}|\d{4} \d{4} \d{4} \d{4}/i.test(s);
const maskedOk = pii.filter((s) => !leak(maskText(s))).length;
const keepOk = keep.filter((s) => maskText(s) === s).length;

const res = {
  meta: { dataKind: 'real-measured(API 없이 계산 가능한 계층)', ranAt: new Date().toISOString(), questionSet: doc._meta.status, note: '주의: 2026-12-14 평가 문항을 본 뒤 키워드를 보강했으므로(키워드 분류 75.0%→보강 후 100%) 보강 후 분류 수치는 낙관적이며 성능 근거로 쓰지 않는다. AI 답변 자체의 정확도가 아님. 분류·근거선별·차단·마스킹 계층의 측정이며, 모델 호출은 가짜로 대체했고(범위 밖 차단은 LLM 분류가 필요해 PC 평가 항목) 실제 분류는 LLM→키워드 순서라 분류 정확도는 "키워드 분류 단독(대체 경로)" 값이다.' },
  classification: { n, correct: catOk, wrong: n - catOk - unclassified, unclassified, rate: catOk / n, ci95: wilson(catOk, n), definition: '정답 분류가 키워드 분류 결과에 포함됨. 키워드로 분류 못한 질문(unclassified)은 지식 전체 주입으로 안전하게 대체되어 근거 포함률에는 영향이 없다.' },
  evidenceRecall: { n, branch: { hits: recB, rate: recB / n, ci95: wilson(recB, n) }, full: { hits: recF, rate: recF / n }, definition: '모델에 전달된 근거(system) 안에 정답 키워드가 포함됨' },
  contextSize: { avgCharsBranch: Math.round(avgB), avgCharsFull: Math.round(avgF), reduction: 1 - avgB / avgF, unit: '문자 수(토큰 수에 비례)' },
  falseRefusal: { n, refused: falseRef, rate: falseRef / n, definition: '답할 수 있는 질문을 표준 안내로 막은 비율' },
  piiMasking: { positives: pii.length, masked: maskedOk, rate: maskedOk / pii.length, negatives: keep.length, untouched: keepOk, falsePositiveRate: 1 - keepOk / keep.length },
  rows
};
fs.writeFileSync(new URL('../data/eval/offline-results.json', import.meta.url), JSON.stringify(res, null, 1));
const P = (x) => (x * 100).toFixed(1) + '%';
console.log(`분류(키워드 단독) ${P(res.classification.rate)} (${catOk}/${n}) CI ${res.classification.ci95.map(P).join('–')}`);
console.log(`근거 포함률 분기형 ${P(recB / n)} (${recB}/${n}) · 전체주입 ${P(recF / n)}`);
console.log(`컨텍스트 평균 ${Math.round(avgB)}자 vs ${Math.round(avgF)}자 → ${P(res.contextSize.reduction)} 감소`);
console.log(`분류 정답 ${catOk} / 오분류 ${n - catOk - unclassified} / 미분류(전체주입 대체) ${unclassified} · 오차단 ${falseRef}/${n} · 마스킹 ${maskedOk}/${pii.length}, 오탐 ${keep.length - keepOk}/${keep.length}`);
rows.filter((r) => !r.catOk || !r.recallBranch).forEach((r) => console.log('  미흡:', r.id, r.cat, '→', r.predicted || '(분류 없음)', r.recallBranch ? '' : '근거누락'));
