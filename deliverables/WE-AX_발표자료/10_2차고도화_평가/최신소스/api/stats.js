export const config = { runtime: 'edge' };
import { redis, trackEnabled, kstDate, key } from './_track.js';

const toObj = (arr) => {
  const o = {};
  for (let i = 0; i + 1 < (arr || []).length; i += 2) o[arr[i]] = Number(arr[i + 1]);
  return o;
};

export default async function handler() {
  const json = (b, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });
  if (!trackEnabled()) return json({ enabled: false });
  try {
    const days = Array.from({ length: 7 }, (_, i) => kstDate(i));
    const out = await redis([['HGETALL', key('stats:all')], ...days.map((d) => ['HGETALL', key(`stats:${d}`)])]);
    return json({
      enabled: true,
      total: toObj(out[0].result),
      daily: days.map((d, i) => ({ date: d, counts: toObj(out[i + 1].result) }))
    });
  } catch {
    return json({ enabled: true, error: true }, 502);
  }
}
