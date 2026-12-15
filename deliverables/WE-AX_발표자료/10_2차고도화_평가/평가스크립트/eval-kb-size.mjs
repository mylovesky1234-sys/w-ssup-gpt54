// 지식 크기별 비용·지연·정확도(선택 실험). 운영 코드는 바꾸지 않고, 운영과 같은 지식·규칙 문자열을 읽어 시스템 프롬프트 크기만 달리해 같은 모델에 직접 묻는다.
// 조건: S=분기형 선별(기본정보 + 정답 분야 섹션 — 분류 오류 영향 제거) / F=전체 안내 지식(현재 전체 주입) /
//       F+L=전체 + 2026 과정 목록 223개(과정명·시간·개강월) / F+L+D=F+L + 과정별 전체 회차 일정
// 질문: 기존 100문항 중 답변형·과정일정 제외 앞 20문항(ID 순 고정). 각 조건 1회, 문항마다 조건 순서 회전.
import './load-env.mjs';
import fs from 'node:fs'; import vm from 'node:vm';
const src = fs.readFileSync(new URL('../api/chat.js', import.meta.url), 'utf8');
const lit = (name, open, close) => { const i = src.indexOf(`const ${name} = ${open}`) + `const ${name} = ${open}`.length; return src.slice(i, src.indexOf(close, i)); };
const SYSTEM_PROMPT = lit('SYSTEM_PROMPT', '`', '`;'), TEMPLATE_RULES = lit('TEMPLATE_RULES', '`', '`;');
const CATEGORY_SECTIONS = vm.runInNewContext('(' + '{' + lit('CATEGORY_SECTIONS', '{', '};') + '})');
const MODEL = lit('MODEL', "'", "'");
// 운영 splitPrompt 와 같은 방식으로 섹션 분리
const ri = SYSTEM_PROMPT.indexOf('## 답변 규칙'), rules = SYSTEM_PROMPT.slice(ri), rest = SYSTEM_PROMPT.slice(0, ri), fi = rest.indexOf('## 주요 안내 정보');
const head = rest.slice(0, fi).trim(), sections = {};
for (const part of rest.slice(fi).split(/\n(?=### )/)) { const m = part.match(/^###\s+(.+)/); if (m) sections[m[1].trim()] = part.replace(/\n##\s[\s\S]*$/, '').trim(); }
const ctx = {}; vm.createContext(ctx); vm.runInContext(fs.readFileSync(new URL('../courses-2026.js', import.meta.url), 'utf8'), ctx);
const C = ctx.SSUP_ANNUAL;
const L = '\n\n## 2026 연간 과정 목록\n' + C.map((c) => `- ${c.code} ${c.title} (${c.hoursNum}시간, ${c.duration}, 개강 ${[...new Set(c.sessions.map((s) => s[0]))].join('·')}월)`).join('\n');
const Dt = '\n\n## 과정별 회차 일정\n' + C.map((c) => `- ${c.code}: ` + c.sessions.map((s) => `${s[0]}/${s[1]}~${s[2]}/${s[3]}`).join(', ')).join('\n');
const sys = {
  S: (q) => `${head}\n\n## 주요 안내 정보\n\n${['기본 정보', ...(CATEGORY_SECTIONS[q.cat] || [])].map((t) => sections[t]).filter(Boolean).join('\n\n')}\n\n${rules}\n${TEMPLATE_RULES}`,
  F: () => `${SYSTEM_PROMPT}\n${TEMPLATE_RULES}`,
  'F+L': () => `${SYSTEM_PROMPT}${L}\n${TEMPLATE_RULES}`,
  'F+L+D': () => `${SYSTEM_PROMPT}${L}${Dt}\n${TEMPLATE_RULES}`
};
const CFG = Object.keys(sys);
const qs = JSON.parse(fs.readFileSync(new URL('../data/eval/talk-questions.json', import.meta.url), 'utf8')).questions.filter((q) => q.type === 'answer' && q.cat !== '과정·일정').slice(0, Number((process.argv.find((a) => a.startsWith('--n=')) || '--n=20').slice(4)));
const rows = [];
for (const [qi, q] of qs.entries()) {
  for (const cfg of CFG.map((_, i) => CFG[(i + qi) % CFG.length])) {
    const t0 = Date.now(); let j = null;
    for (let a = 0; a < 3 && !j; a++) { const r = await fetch('https://api.anthropic.com/v1/messages', { method: 'POST', headers: { 'Content-Type': 'application/json', 'x-api-key': process.env.ANTHROPIC_API_KEY, 'anthropic-version': '2023-06-01' }, body: JSON.stringify({ model: MODEL, max_tokens: 768, system: sys[cfg](q), messages: [{ role: 'user', content: q.q }] }) }); if (r.ok) j = await r.json(); else await new Promise((s) => setTimeout(s, 2000)); }
    const ms = Date.now() - t0, text = (j?.content || []).map((c) => c.text || '').join('');
    const refused = text.trim().startsWith('[[근거없음]]');
    const pass = !refused && (q.must || []).every((g) => g.some((k) => text.includes(k))) && !(q.mustNot || []).some((k) => text.includes(k));
    rows.push({ cfg, id: q.id, cat: q.cat, pass, refused, ms, tokIn: j?.usage?.input_tokens || 0, tokOut: j?.usage?.output_tokens || 0 });
  }
  process.stdout.write(`${qi + 1}/${qs.length}\r`);
}
const mean = (v) => v.reduce((s, x) => s + x, 0) / v.length;
const pct = (v, p) => { const s = [...v].sort((a, b) => a - b); return s[Math.min(s.length - 1, Math.floor(p * s.length))]; };
const summary = Object.fromEntries(CFG.map((c) => { const R = rows.filter((r) => r.cfg === c); const tin = mean(R.map((r) => r.tokIn)), tout = mean(R.map((r) => r.tokOut));
  return [c, { n: R.length, accuracy: mean(R.map((r) => (r.pass ? 1 : 0))), refusals: R.filter((r) => r.refused).length, avgTokIn: tin, avgTokOut: tout, costUSD: (tin * 1 + tout * 5) / 1e6, avgMs: mean(R.map((r) => r.ms)), p50Ms: pct(R.map((r) => r.ms), 0.5), p90Ms: pct(R.map((r) => r.ms), 0.9) }]; }));
const out = { meta: { ranAt: new Date().toISOString(), model: MODEL, questions: qs.map((q) => q.id), note: '응답은 스트리밍 없이 한 번에 받은 전체 시간. 분기형(S)은 정답 분야를 그대로 써서 분류 호출 비용·오류를 뺀 순수 지식 크기 효과. 비용은 입력 $1/출력 $5 per 1M(추정).', configs: { S: '분기형 선별', F: '전체 안내 지식', 'F+L': '전체 + 과정 목록 223개', 'F+L+D': '전체 + 과정 목록 + 회차 일정' } }, summary, rows };
fs.writeFileSync(new URL('../data/eval/v2/kb-size-results.json', import.meta.url), JSON.stringify(out, null, 1));
console.log('\n조건 | 입력토큰 | 비용/질문 | 평균ms | p90 | 정확도 | 근거없음');
for (const c of CFG) { const s = summary[c]; console.log(`${c} | ${Math.round(s.avgTokIn)} | $${s.costUSD.toFixed(5)} | ${Math.round(s.avgMs)} | ${s.p90Ms} | ${(s.accuracy * 100).toFixed(0)}% | ${s.refusals}`); }
