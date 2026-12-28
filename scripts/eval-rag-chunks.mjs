// 평가 전용: 벡터 RAG(G·H)용 지식 문단을 파일로 내보낸다(API 호출 없음).
// 사용: node scripts/eval-rag-chunks.mjs → data/eval/v2/rag-chunks.json
import fs from 'node:fs';
import { makeChunks } from './eval-rag-lib.mjs';
process.env.ANTHROPIC_API_KEY ||= 'not-used';
process.env.EVAL_ABLATION = 'G';
let parts = null;
globalThis.__WSSUP_EVAL_RAG = (_m, p) => { parts = p; throw new Error('stop'); }; // 문단만 받고 멈춤
const { default: handler } = await import('../api/chat.js');
await handler(new Request('http://eval.local/api/chat', { method: 'POST', body: JSON.stringify({ message: '셔틀버스 시간 알려줘' }), headers: { 'Content-Type': 'application/json' } }));
if (!parts) { console.error('지식 문단을 받지 못했습니다.'); process.exit(1); }
const chunks = makeChunks(parts).map(({ id, title, text }) => ({ id, title, text }));
fs.writeFileSync(new URL('../data/eval/v2/rag-chunks.json', import.meta.url), JSON.stringify(chunks, null, 1));
console.log(`문단 ${chunks.length}개 → data/eval/v2/rag-chunks.json`);
