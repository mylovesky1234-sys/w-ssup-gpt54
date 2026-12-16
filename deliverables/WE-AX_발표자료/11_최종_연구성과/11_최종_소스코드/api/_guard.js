// 남용 방지: 같은 출처 확인 + IP별 요청 제한(Redis). 저장소가 없으면 제한 없이 통과한다.
import { redis, trackEnabled, key } from './_track.js';

export function sameOrigin(req) {
  const origin = req.headers.get('origin');
  if (!origin) return true; // 서버 간 호출·같은 출처 GET 등
  try { return new URL(origin).host === new URL(req.url).host || new URL(origin).host === req.headers.get('host'); } catch { return false; }
}

async function ipHash(req) {
  const ip = (req.headers.get('x-forwarded-for') || 'unknown').split(',')[0].trim();
  const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode('wssup|' + ip));
  return [...new Uint8Array(buf)].slice(0, 8).map((b) => b.toString(16).padStart(2, '0')).join('');
}

// 통과하면 null, 막아야 하면 Response 를 돌려준다.
export async function guard(req, name, limit, windowSec = 60) {
  const deny = (status, error) => new Response(JSON.stringify({ error }), { status, headers: { 'Content-Type': 'application/json' } });
  if (!sameOrigin(req)) return deny(403, '허용되지 않은 요청입니다.');
  if (!trackEnabled()) return null;
  try {
    const k = key(`rl:${name}:${await ipHash(req)}:${Math.floor(Date.now() / 1000 / windowSec)}`);
    const out = await redis([['INCR', k], ['EXPIRE', k, windowSec + 5]]);
    if ((out?.[0]?.result ?? 0) > limit) return deny(429, '요청이 너무 많습니다. 잠시 후 다시 시도해주세요.');
  } catch { /* 제한 장치 오류로 서비스를 막지 않는다 */ }
  return null;
}

// 본문이 너무 크면 거절한다 (Content-Length 기준). 통과하면 null.
export function tooLarge(req, max) {
  const n = Number(req.headers.get('content-length') || 0);
  return n > max ? new Response(JSON.stringify({ error: '요청이 너무 큽니다.' }), { status: 413, headers: { 'Content-Type': 'application/json' } }) : null;
}
