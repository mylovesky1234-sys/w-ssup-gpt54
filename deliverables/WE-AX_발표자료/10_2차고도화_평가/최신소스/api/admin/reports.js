export const config = { runtime: 'edge' };
import { redis, trackEnabled, key } from '../_track.js';
import { isAdmin } from '../_auth.js';
import { maskText } from '../_pii.js';

const json = (b, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });
const STATUS = ['received', 'progress', 'done'];

// 신고 처리 상태·조치 메모 변경 (관리자 전용)  {id, status?, note?}
export default async function handler(req) {
  if (req.method !== 'POST') return json({ error: 'Method not allowed' }, 405);
  if (!(await isAdmin(req))) return json({ error: '인증이 필요합니다.' }, 401);
  if (!trackEnabled()) return json({ error: '저장소가 연결되지 않았습니다.' }, 503);
  try {
    const raw = await req.text();
    if (raw.length > 3000) return json({ error: '요청이 너무 큽니다.' }, 413);
    const b = JSON.parse(raw);
    if (typeof b.id !== 'string' || !/^[a-z0-9]{6,20}$/.test(b.id)) return json({ error: '신고 번호가 올바르지 않습니다.' }, 400);
    if (b.status !== undefined && !STATUS.includes(b.status)) return json({ error: '상태 값이 올바르지 않습니다.' }, 400);
    const k = key('rep:items');
    const cur = (await redis([['HGET', k, b.id]]))?.[0]?.result;
    if (!cur) return json({ error: '해당 신고를 찾을 수 없습니다.' }, 404);
    const rec = JSON.parse(cur);
    const now = Date.now();
    if (b.status && b.status !== rec.status) {
      rec.status = b.status;
      rec.history = [...(rec.history || []), { s: b.status, t: now }].slice(-10);
      if (b.status === 'done') rec.doneAt = now;
    }
    if (typeof b.note === 'string') rec.note = maskText(b.note, 300);
    rec.updated = now;
    await redis([['HSET', k, b.id, JSON.stringify(rec)]]);
    return json({ ok: true, report: rec });
  } catch {
    return json({ error: '잘못된 요청입니다.' }, 400);
  }
}
