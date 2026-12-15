// VIEW 이미지 자동분류 평가: 사람이 붙인 정답 라벨 vs 현재 W-SSUP 분류 결과
// 사용: (PowerShell) $env:ANTHROPIC_API_KEY="..." ; node scripts/eval-view.mjs [--repeat 1]
// 사진: data/eval/view/ (유형당 10장 내외 권장), 정답: data/eval/view/labels.csv (file,label)
// 운영과 동일하게 측정: index.html 의 프롬프트·요청 형식(simple+image)·유형 자동선택 규칙(catMap)을 그대로 쓴다.
import './load-env.mjs';
import fs from 'node:fs';
import path from 'node:path';
import { installMeter, ask, costUSD, wilson, mean, pctl } from './eval-lib.mjs';

const args = Object.fromEntries(process.argv.slice(2).reduce((a, x, i, arr) => (x.startsWith('--') ? [...a, [x.slice(2), arr[i + 1] && !arr[i + 1].startsWith('--') ? arr[i + 1] : true]] : a), []));
// --set holdout → data/eval/view/holdout/ 의 새 사진만 평가(결과: view-results-holdout.json)
const SET = typeof args.set === 'string' ? args.set.replace(/[^\w-]/g, '') : '';
const DIR = new URL('../data/eval/view/' + (SET ? SET + '/' : ''), import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, '$1');
const LABELS = ['전기·조명', '냉난방', '시설파손', '인터넷', '청소·위생', '기타'];
if (!process.env.ANTHROPIC_API_KEY) { console.error('ANTHROPIC_API_KEY 환경변수가 필요합니다.'); process.exit(1); }
if (!fs.existsSync(path.join(DIR, 'labels.csv'))) { console.error('data/eval/view/labels.csv 가 없습니다. data/eval/view/README.md 를 먼저 읽어 주세요.'); process.exit(1); }
const rows = fs.readFileSync(path.join(DIR, 'labels.csv'), 'utf8').replace(/^﻿/, '').trim().split(/\r?\n/).slice(1).map((l) => l.split(',').map((x) => x.trim())).filter((r) => r[0]);
const bad = rows.filter((r) => !LABELS.includes(r[1]));
if (bad.length) { console.error('라벨이 올바르지 않은 줄:', bad.map((r) => r.join(',')).join(' | ')); process.exit(1); }
const MT = { '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png', '.webp': 'image/webp' };
const repeat = Math.max(1, Number(args.repeat) || 1);

installMeter();
const { default: handler } = await import('../api/chat.js');
const PROMPT = '이 이미지를 보고 불편 신고 유형을 분류해주세요. (전기·조명/냉난방/시설파손/인터넷/청소·위생/기타 중 하나) 그리고 문제 상황을 2줄로 설명해주세요.'; // index.html analyzeImg 와 동일(한국어)
// index.html 의 catMap 규칙 그대로: 아래 순서대로 처음 맞는 키워드 묶음의 유형을 자동 선택
const CATMAP = [['전기', '조명'], ['냉난방'], ['파손'], ['인터넷'], ['청소', '위생'], ['기타']];
const predict = (t) => { const ty = (t.match(/유형\s*[:：]\s*([^\n]+)/) || [])[1] || t; const i = CATMAP.findIndex((ks) => ks.some((k) => ty.includes(k))); return i >= 0 ? LABELS[i] : '판별불가'; };

const out = [];
for (const [file, label] of rows) {
  const p = path.join(DIR, file);
  if (!fs.existsSync(p)) { console.warn('없는 파일:', file); continue; }
  const buf = fs.readFileSync(p);
  if (buf.length > 3.7 * 1024 * 1024) { console.warn(`건너뜀(용량 3.7MB 초과, API 이미지 한도): ${file}`); continue; }
  for (let k = 0; k < repeat; k++) {
    let r;
    for (let i = 0; i < 4; i++) { r = await ask(handler, { message: PROMPT, history: [], simple: true, image: { data: buf.toString('base64'), media_type: MT[path.extname(file).toLowerCase()] || 'image/jpeg' } }); if (r.ok || ![429, 500, 502, 503, 529].includes(r.status)) break; await new Promise((s) => setTimeout(s, 3000 * (i + 1))); }
    const pred = r.ok ? predict(r.text) : '오류';
    out.push({ file, label, pred, pass: pred === label, ms: Math.round(r.ms), firstMs: r.firstMs && Math.round(r.firstMs), tokIn: r.tokIn, tokOut: r.tokOut, answer: r.text.slice(0, 300) });
    console.log(`${file}: 정답 ${label} / AI ${pred} ${pred === label ? 'PASS' : 'FAIL'} ${Math.round(r.ms)}ms`);
  }
}
const n = out.length, ok = out.filter((x) => x.pass).length;
const cols = [...LABELS, '판별불가', '오류'];
const matrix = {}; LABELS.forEach((a) => { matrix[a] = {}; cols.forEach((b) => (matrix[a][b] = 0)); });
out.forEach((x) => matrix[x.label][x.pred]++);
const perClass = LABELS.map((l) => {
  const tp = out.filter((x) => x.label === l && x.pred === l).length, support = out.filter((x) => x.label === l).length, predN = out.filter((x) => x.pred === l).length;
  const recall = support ? tp / support : null, precision = predN ? tp / predN : null;
  return { label: l, n: support, correct: tp, accuracy: recall, recall, precision, f1: recall != null && precision != null && recall + precision ? (2 * recall * precision) / (recall + precision) : null };
});
const valid = perClass.filter((c) => c.n);
const res = {
  meta: { dataKind: 'real-measured', ranAt: new Date().toISOString(), model: 'claude-haiku-4-5-20251001', n, images: rows.length, repeat, note: n < 30 ? '표본이 30건 미만이라 참고용' : '',
    truth: '사람이 사진을 보고 직접 붙인 라벨(labels.csv)', rule: '운영 화면과 같은 프롬프트·유형 자동선택 규칙(catMap) 사용', node: process.version, platform: process.platform },
  accuracy: n ? ok / n : null, ci95: wilson(ok, n), macroF1: valid.length ? mean(valid.map((c) => c.f1 || 0)) : null, macroRecall: valid.length ? mean(valid.map((c) => c.recall || 0)) : null,
  avgMs: mean(out.map((x) => x.ms)), p50Ms: pctl(out.map((x) => x.ms), 0.5), p90Ms: pctl(out.map((x) => x.ms), 0.9), avgFirstMs: mean(out.filter((x) => x.firstMs).map((x) => x.firstMs)),
  avgTokIn: mean(out.map((x) => x.tokIn)), avgTokOut: mean(out.map((x) => x.tokOut)), avgCostUSD: mean(out.map((x) => costUSD(x.tokIn, x.tokOut))),
  perClass, matrix, rows: out
};
fs.writeFileSync(new URL('../data/eval/view-results' + (SET ? '-' + SET : '') + '.json', import.meta.url), JSON.stringify(res, null, 1));
const P = (x) => (x == null ? '—' : (x * 100).toFixed(1) + '%');
console.log(`\n정확도 ${P(res.accuracy)} (${ok}/${n}) CI95 ${res.ci95.map(P).join('–')} · Macro-F1 ${P(res.macroF1)} · 평균 ${Math.round(res.avgMs || 0)}ms (p90 ${res.p90Ms}ms)`);
perClass.forEach((c) => console.log(`  ${c.label}: ${c.correct}/${c.n} (재현율 ${P(c.recall)}, 정밀도 ${P(c.precision)})`));
console.log('→ data/eval/view-results' + (SET ? '-' + SET : '') + '.json');
