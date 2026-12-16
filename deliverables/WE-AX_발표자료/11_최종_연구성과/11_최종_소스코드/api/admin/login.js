export const config = { runtime: 'edge' };
import { adminConfigured, safeEqual, issueToken } from '../_auth.js';
import { guard, tooLarge } from '../_guard.js';

const json = (b, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });

export default async function handler(req) {
  if (req.method !== 'POST') return json({ error: 'Method not allowed' }, 405);
  if (!adminConfigured()) return json({ error: '관리자 비밀번호가 아직 설정되지 않았습니다.' }, 503);
  const blocked = await guard(req, 'login', 6, 60);
  if (blocked) return blocked;
  const big = tooLarge(req, 500);
  if (big) return big;
  try {
    const { password } = await req.json();
    if (typeof password !== 'string' || !safeEqual(password, process.env.ADMIN_PASSWORD)) return json({ error: '비밀번호가 올바르지 않습니다.' }, 401);
    return json({ token: await issueToken() });
  } catch {
    return json({ error: '잘못된 요청입니다.' }, 400);
  }
}
