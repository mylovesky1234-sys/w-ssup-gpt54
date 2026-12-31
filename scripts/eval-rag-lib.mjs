// 평가 전용: 일반 RAG 비교군(E~H)의 문단 나누기·검색.
// api/chat.js 는 EVAL_ABLATION 이 E~H 일 때만 globalThis.__WSSUP_EVAL_RAG(message, parts) 를 불러 근거 본문을 받는다.
//  E: BM25(글자 2-gram) 상위 k개 문단 + 추측 방지        F: E + 전체 지식 재확인
//  G: 벡터 검색(다국어 임베딩) 상위 k개 문단 + 추측 방지  H: G + 전체 지식 재확인
//  I: 혼합. 분기형(D)이 고른 절은 빼고 나머지 문단에서 BM25 상위 k개를 골라 분기형 근거 뒤에 붙인다(exclude = 이미 넣은 절 제목).
// 분기형(D)과 같은 조건이 되도록 '기본 정보' 절은 항상 넣고, 나머지 절을 문단으로 나눠 검색한다.
import fs from 'node:fs';

export const RAG_K = 5;            // 미리 정한 값(조정하지 않음)
const MAX_CHARS = 450;             // 문단 최대 길이(대략 200~300토큰)
const ALWAYS = '기본 정보';

// 절(### 제목)을 빈 줄 기준 문단으로 나누고, 짧은 문단은 이어 붙여 MAX_CHARS 안쪽으로 묶는다. 각 문단 앞에 절 제목을 붙인다.
export function makeChunks(parts) {
  const chunks = [];
  for (const [title, text] of Object.entries(parts.sections)) {
    if (title === ALWAYS) continue;
    const body = text.replace(/^###[^\n]*\n?/, '').trim();
    const paras = body.split(/\n\s*\n/).flatMap((p) => (p.length > MAX_CHARS ? p.split(/\n(?=[-*•]|\d+\.|\|)/) : [p])).map((p) => p.trim()).filter(Boolean);
    let cur = '';
    const push = () => { if (cur.trim()) chunks.push({ title, text: `### ${title}\n${cur.trim()}` }); cur = ''; };
    for (const p of paras) {
      if (cur && cur.length + p.length + 1 > MAX_CHARS) push();
      cur += (cur ? '\n' : '') + p;
    }
    push();
  }
  return chunks.map((c, i) => ({ id: i, ...c }));
}

// ── BM25 (글자 2-gram, 한국어에 맞춘 단순 토큰화) ──
const norm = (t) => String(t).toLowerCase().replace(/[^0-9a-z가-힣]/g, '');
function grams(t) { const s = norm(t); const a = []; for (let i = 0; i < s.length - 1; i++) a.push(s.slice(i, i + 2)); return a; }
export function bm25Index(chunks, k1 = 1.2, b = 0.75) {
  const docs = chunks.map((c) => { const m = new Map(); for (const g of grams(c.text)) m.set(g, (m.get(g) || 0) + 1); return m; });
  const len = docs.map((m) => [...m.values()].reduce((s, v) => s + v, 0));
  const avg = len.reduce((s, v) => s + v, 0) / len.length;
  const df = new Map(); docs.forEach((m) => m.forEach((_, g) => df.set(g, (df.get(g) || 0) + 1)));
  const N = docs.length;
  return (query, k) => {
    const q = [...new Set(grams(query))];
    const sc = docs.map((m, i) => {
      let s = 0;
      for (const g of q) { const f = m.get(g); if (!f) continue; const idf = Math.log(1 + (N - df.get(g) + 0.5) / (df.get(g) + 0.5)); s += idf * (f * (k1 + 1)) / (f + k1 * (1 - b + b * len[i] / avg)); }
      return [i, s];
    });
    return sc.sort((x, y) => y[1] - x[1] || x[0] - y[0]).slice(0, k).map(([i]) => i);
  };
}

// ── 벡터 검색: 미리 계산한 임베딩(정규화된 벡터)으로 코사인 유사도 ──
export function denseIndex(embFile, chunks) {
  const E = JSON.parse(fs.readFileSync(embFile, 'utf8'));
  // 임베딩 파일의 문단이 지금 지식에서 나눈 문단과 똑같은지 확인(지식이 바뀌었으면 다시 계산해야 함)
  if (E.chunks.length !== chunks.length || E.chunks.some((c, i) => c.text !== chunks[i].text)) throw new Error('임베딩 파일의 문단이 현재 지식과 다릅니다. 다시 계산하세요.');
  const qv = new Map(E.queries.map((x) => [x.text, x.vec]));
  return (query, k) => {
    const v = qv.get(query);
    if (!v) throw new Error('질문 임베딩 없음: ' + query.slice(0, 30));
    const sc = E.chunks.map((c, i) => { let s = 0; for (let j = 0; j < v.length; j++) s += v[j] * c.vec[j]; return [i, s]; });
    return sc.sort((x, y) => y[1] - x[1] || x[0] - y[0]).slice(0, k).map(([i]) => i);
  };
}

// 평가 스크립트에서 한 번 부른다. 마지막 검색 결과는 lastPick 에 남겨 결과 행에 기록한다.
export const ragState = { lastPick: [], chunks: null };
export function installRag({ embFile } = {}) {
  let bm25 = null, dense = null;
  globalThis.__WSSUP_EVAL_RAG = (message, parts, exclude) => {
    if (!ragState.chunks) ragState.chunks = makeChunks(parts);
    const cfg = process.env.EVAL_ABLATION;
    let ids;
    if (cfg === 'I') {
      const skip = new Set(exclude || []);
      ids = (bm25 ||= bm25Index(ragState.chunks))(message, ragState.chunks.length).filter((i) => !skip.has(ragState.chunks[i].title)).slice(0, RAG_K);
      ragState.lastPick = ids;
      return ids.map((i) => ragState.chunks[i].text).join('\n\n');
    }
    if (cfg === 'E' || cfg === 'F') ids = (bm25 ||= bm25Index(ragState.chunks))(message, RAG_K);
    else ids = (dense ||= denseIndex(embFile, ragState.chunks))(message, RAG_K);
    ragState.lastPick = ids;
    return [parts.sections[ALWAYS], ...ids.map((i) => ragState.chunks[i].text)].filter(Boolean).join('\n\n');
  };
}
