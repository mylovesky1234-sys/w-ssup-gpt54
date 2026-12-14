export const config = { runtime: 'edge' };
import { redis, trackEnabled, key } from '../_track.js';
import { isAdmin } from '../_auth.js';

const json = (b, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });
const LISTS = { feedback: 'fb:log', unresolved: 'unres:log' };

// 보관 데이터 삭제 (관리자 전용)
//  {target:'feedback'|'unresolved', all:true}      → 목록 전체 삭제
//  {target:'feedback'|'unresolved', item:{...}}     → 항목 1건 삭제
//  {target:'stats', from:'YYYY-MM-DD', to:'...'}    → 해당 기간 일별 통계 삭제
export default async function handler(req) {
  if (req.method !== 'POST') return json({ error: 'Method not allowed' }, 405);
  if (!(await isAdmin(req))) return json({ error: '인증이 필요합니다.' }, 401);
  if (!trackEnabled()) return json({ error: '저장소가 연결되지 않았습니다.' }, 503);
  try {
    const raw = await req.text();
    if (raw.length > 5000) return json({ error: '요청이 너무 큽니다.' }, 413);
    const b = JSON.parse(raw);
    if (LISTS[b.target]) {
      const k = key(LISTS[b.target]);
      if (b.all === true) { await redis([['DEL', k]]); return json({ ok: true, deleted: 'all' }); }
      if (b.item && typeof b.item === 'object') {
        const out = await redis([['LREM', k, 1, JSON.stringify(b.item)]]);
        return json({ ok: true, deleted: out?.[0]?.result ?? 0 });
      }
      return json({ error: 'all 또는 item 이 필요합니다.' }, 400);
    }
    if (b.target === 'reports') {
      const k = key('rep:items');
      if (b.all === true) { await redis([['DEL', k]]); return json({ ok: true, deleted: 'all' }); }
      if (typeof b.id === 'string' && /^[a-z0-9]{6,20}$/.test(b.id)) {
        const out = await redis([['HDEL', k, b.id]]);
        return json({ ok: true, deleted: out?.[0]?.result ?? 0 });
      }
      return json({ error: 'all 또는 id 가 필요합니다.' }, 400);
    }
    if (b.target === 'stats') {
      const ok = (d) => /^\d{4}-\d{2}-\d{2}$/.test(d || '');
      if (!ok(b.from) || !ok(b.to)) return json({ error: '기간이 올바르지 않습니다.' }, 400);
      const cmds = [];
      for (let t = Date.parse(b.from + 'T00:00:00Z'); t <= Date.parse(b.to + 'T00:00:00Z') && cmds.length < 400; t += 86400000) {
        cmds.push(['DEL', key('stats:' + new Date(t).toISOString().slice(0, 10))]);
      }
      if (!cmds.length) return json({ error: '기간이 올바르지 않습니다.' }, 400);
      await redis(cmds);
      return json({ ok: true, deleted: cmds.length });
    }
    return json({ error: '알 수 없는 대상입니다.' }, 400);
  } catch {
    return json({ error: '잘못된 요청입니다.' }, 400);
  }
}
