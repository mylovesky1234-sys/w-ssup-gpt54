// TALK 사람 검수표(20문항): 결과를 보기 전에 정한 규칙으로 고정 선택 — 기존 100문항에서 일반 4·과정일정 3·범위외 3(ID 순 앞에서부터 균등 간격),
// 신규 60문항에서 유형별(복합·오탈자·모호·범위외·인젝션·다국어·문맥) 1~2개(ID 순 첫 번째·마지막). A/B/C/D 1회차 답변을 나란히 둔다.
import fs from 'node:fs';
const R = JSON.parse(fs.readFileSync(new URL('../data/eval/v2/talk-ablation-results.json', import.meta.url), 'utf8'));
const rows = R.rows.filter((r) => r.rep === 1);
const byQ = {}; rows.forEach((r) => ((byQ[r.id] ||= { id: r.id, src: r.src, kind: r.kind, type: r.type, q: r.q, cfg: {} }).cfg[r.cfg] = r));
const Q = Object.values(byQ).sort((a, b) => (a.id < b.id ? -1 : 1));
const spread = (arr, n) => (arr.length <= n ? arr : Array.from({ length: n }, (_, i) => arr[Math.floor((i * arr.length) / n)]));
const pickSet = [];
const v1 = Q.filter((q) => q.src === 'v1');
for (const [k, n] of [['일반', 4], ['과정일정', 3], ['범위외', 3]]) pickSet.push(...spread(v1.filter((q) => q.kind === k), n));
const v2 = Q.filter((q) => q.src === 'v2');
const kinds = [...new Set(v2.map((q) => q.kind))];
for (const k of kinds) pickSet.push(v2.find((q) => q.kind === k)); // 유형별 첫 문항
for (const k of kinds) { if (pickSet.length >= 20) break; const g = v2.filter((q) => q.kind === k); if (g.length > 1) pickSet.push(g[g.length - 1]); } // 남는 자리는 유형 순서대로 마지막 문항
const sel = pickSet.slice(0, 20);
const esc = (v) => `"${String(v ?? '').replace(/"/g, '""')}"`;
const head = ['id', '세트', '유형', '정답유형', '질문', ...['A', 'B', 'C', 'D'].flatMap((c) => [`${c}_자동채점`, `${c}_답변`, `${c}_사실관계(O/X)`, `${c}_완전성(1-3)`, `${c}_근거일치(O/X)`]), '검수자', '메모'];
const lines = sel.map((q) => [q.id, q.src, q.kind, q.type, q.q, ...['A', 'B', 'C', 'D'].flatMap((c) => [q.cfg[c]?.pass ? 'O' : 'X', q.cfg[c]?.answer || '', '', '', '']), '', ''].map(esc).join(','));
fs.writeFileSync(new URL('../data/eval/v2/review-talk20.csv', import.meta.url), '﻿' + head.map(esc).join(',') + '\n' + lines.join('\n'));
console.log('저장: data/eval/v2/review-talk20.csv', sel.length, '문항:', sel.map((q) => q.id).join(' '));
