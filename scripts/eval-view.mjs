// VIEW 이미지 분류 평가: 사람이 붙인 정답 라벨 vs AI 분류
// 사용: ANTHROPIC_API_KEY=... node scripts/eval-view.mjs   (사진: data/eval/view/, 정답: labels.csv)
import fs from 'node:fs';
import path from 'node:path';
import { installMeter, ask, costUSD, wilson, mean } from './eval-lib.mjs';

const DIR = new URL('../data/eval/view/', import.meta.url).pathname;
const LABELS = ['전기·조명', '냉난방', '시설파손', '인터넷', '청소·위생', '기타'];
if (!process.env.ANTHROPIC_API_KEY) { console.error('ANTHROPIC_API_KEY 환경변수가 필요합니다.'); process.exit(1); }
if (!fs.existsSync(DIR + 'labels.csv')) { console.error('data/eval/view/labels.csv 가 없습니다. data/eval/view/README.md 를 먼저 읽어 주세요.'); process.exit(1); }
const rows = fs.readFileSync(DIR + 'labels.csv', 'utf8').trim().split(/\r?\n/).slice(1).map((l) => l.split(',').map((x) => x.trim())).filter((r) => r[0]);
const bad = rows.filter((r) => !LABELS.includes(r[1]));
if (bad.length) { console.error('라벨이 올바르지 않은 줄:', bad.map((r) => r.join(',')).join(' | ')); process.exit(1); }
const MT = { '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png', '.webp': 'image/webp' };

installMeter();
const { default: handler } = await import('../api/chat.js');
const PROMPT = '이 이미지를 보고 불편 신고 유형을 분류해주세요. (전기·조명/냉난방/시설파손/인터넷/청소·위생/기타 중 하나) 그리고 문제 상황을 2줄로 설명해주세요.'; // index.html 과 동일
const predict = (t) => { let best = null, at = 1e9; for (const l of LABELS) { const i = t.indexOf(l); if (i >= 0 && i < at) { at = i; best = l; } } return best || '판별불가'; };

const out = [];
for (const [file, label] of rows) {
  const p = DIR + file;
  if (!fs.existsSync(p)) { console.warn('없는 파일:', file); continue; }
  const r = await ask(handler, { message: PROMPT, history: [], simple: true, image: { data: fs.readFileSync(p).toString('base64'), media_type: MT[path.extname(file).toLowerCase()] || 'image/jpeg' } });
  const pred = predict(r.text);
  out.push({ file, label, pred, pass: pred === label, ms: Math.round(r.ms), tokIn: r.tokIn, tokOut: r.tokOut });
  console.log(`${file}: 정답 ${label} / AI ${pred} ${pred === label ? 'PASS' : 'FAIL'}`);
}
const n = out.length, ok = out.filter((x) => x.pass).length;
const labelsUsed = [...LABELS, '판별불가'];
const matrix = {}; LABELS.forEach((a) => { matrix[a] = {}; labelsUsed.forEach((b) => (matrix[a][b] = 0)); });
out.forEach((x) => matrix[x.label][x.pred]++);
const perClass = LABELS.map((l) => { const t = out.filter((x) => x.label === l); return { label: l, n: t.length, correct: t.filter((x) => x.pass).length }; });
const res = { meta: { dataKind: 'real-measured', ranAt: new Date().toISOString(), model: 'claude-haiku-4-5-20251001', n, note: n < 30 ? '표본이 30장 미만이라 참고용' : '', truth: '사람이 사진을 보고 직접 붙인 라벨(labels.csv)' }, accuracy: n ? ok / n : null, ci95: wilson(ok, n), avgMs: mean(out.map((x) => x.ms)), avgTokIn: mean(out.map((x) => x.tokIn)), avgTokOut: mean(out.map((x) => x.tokOut)), avgCostUSD: mean(out.map((x) => costUSD(x.tokIn, x.tokOut))), perClass, matrix, rows: out };
fs.writeFileSync(new URL('../data/eval/view-results.json', import.meta.url), JSON.stringify(res, null, 1));
console.log(`\n정확도 ${(res.accuracy * 100).toFixed(1)}% (${ok}/${n}) CI95 ${res.ci95.map((x) => (x * 100).toFixed(1)).join('–')}  → data/eval/view-results.json`);
