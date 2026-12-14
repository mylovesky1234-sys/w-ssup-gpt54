// 사용 횟수 집계 (Upstash Redis REST). 환경변수가 없으면 아무 것도 하지 않는다.
// Vercel 마켓플레이스로 Upstash를 연결하면 KV_REST_API_URL / KV_REST_API_TOKEN 이 자동으로 들어온다.
const URL_ = process.env.UPSTASH_REDIS_REST_URL || process.env.KV_REST_API_URL;
const TOKEN = process.env.UPSTASH_REDIS_REST_TOKEN || process.env.KV_REST_API_TOKEN;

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
export async function track(fields) {
  if (!trackEnabled()) return;
  try {
    const day = `stats:${kstDate()}`;
    const cmds = [];
    for (const f of fields) {
      cmds.push(['HINCRBY', 'stats:all', f, 1], ['HINCRBY', day, f, 1]);
    }
    cmds.push(['EXPIRE', day, 60 * 60 * 24 * 120]);
    await redis(cmds);
  } catch { /* 집계 실패가 서비스에 영향을 주면 안 된다 */ }
}
