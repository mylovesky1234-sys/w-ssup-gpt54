// 사용 이력 저장 (Upstash Redis REST). 환경변수가 없으면 아무 것도 하지 않는다.
// Vercel 마켓플레이스로 Upstash를 연결하면 KV_REST_API_URL / KV_REST_API_TOKEN 이 자동으로 들어온다.
import { maskText } from './_pii.js';

const URL_ = process.env.UPSTASH_REDIS_REST_URL || process.env.KV_REST_API_URL;
const TOKEN = process.env.UPSTASH_REDIS_REST_TOKEN || process.env.KV_REST_API_TOKEN;

// 운영(production)은 접두어 없음(기존 키 그대로), Preview/개발은 접두어를 붙여 운영 데이터와 섞이지 않게 한다.
const PFX = process.env.VERCEL_ENV === 'production' ? '' : process.env.VERCEL_ENV ? 'pv:' : 'dev:';
export const key = (k) => PFX + k;
export const dataScope = () => (PFX === '' ? 'production' : PFX === 'pv:' ? 'preview' : 'dev');

export const trackEnabled = () => !!(URL_ && TOKEN);

export function kstDate(offsetDays = 0) {
  return new Date(Date.now() + 9 * 3600 * 1000 - offsetDays * 86400000).toISOString().slice(0, 10);
}

export async function redis(commands) {
  const res = await fetch(`${URL_}/pipeline`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${TOKEN}`, 'Content-Type': 'application/json' },
    body: JSON.stringify(commands),
    signal: AbortSignal.timeout(3000)
  });
  if (!res.ok) throw new Error('redis ' + res.status);
  return res.json();
}

// fields 예: ['chat', 'chat:교통'] — 전체 누적(stats:all)과 오늘(stats:날짜)에 각각 +1
// 값이 필요하면 [['tok_in:branch', 520], ...] 처럼 [필드, 증가량] 쌍도 쓸 수 있다.
export async function track(fields) {
  if (!trackEnabled()) return;
  try {
    const day = key(`stats:${kstDate()}`);
    const all = key('stats:all');
    const cmds = [];
    for (const f of fields) {
      const [name, n] = Array.isArray(f) ? f : [f, 1];
      cmds.push(['HINCRBY', all, name, n], ['HINCRBY', day, name, n]);
    }
    cmds.push(['EXPIRE', day, 60 * 60 * 24 * 400]);
    await redis(cmds);
  } catch { /* 집계 실패가 서비스에 영향을 주면 안 된다 */ }
}

// 최근 기록 목록(피드백, 미해결 질문, 신고 등). 개인정보는 마스킹하고 90일 뒤 자동 삭제한다.
export async function pushLog(listName, entry, max = 500) {
  if (!trackEnabled()) return;
  try {
    const k = key(listName);
    await redis([
      ['LPUSH', k, JSON.stringify({ t: Date.now(), ...entry })],
      ['LTRIM', k, 0, max - 1],
      ['EXPIRE', k, 60 * 60 * 24 * 90]
    ]);
  } catch { /* 무시 */ }
}

// 답하지 못한 질문 수집 (근거 부족·범위 밖 등). 원문은 마스킹 후 150자까지만 저장한다.
export async function logUnresolved(question, category, why) {
  await track(['unresolved', 'unresolved:' + why]);
  await pushLog('unres:log', { q: maskText(question, 150), cat: category || '', why });
}
