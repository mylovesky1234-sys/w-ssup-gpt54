export const config = { runtime: 'edge' };
import { redis, trackEnabled, kstDate, key, dataScope } from '../_track.js';
import { isAdmin } from '../_auth.js';

const json = (b, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });
const toObj = (arr) => {
  const o = {};
  for (let i = 0; i + 1 < (arr || []).length; i += 2) o[arr[i]] = Number(arr[i + 1]);
  return o;
};
const DAY = 86400000;
const parse = (s) => (/^\d{4}-\d{2}-\d{2}$/.test(s || '') ? Date.parse(s + 'T00:00:00Z') : NaN);

export default async function handler(req) {
  if (!(await isAdmin(req))) return json({ error: '인증이 필요합니다.' }, 401);
  if (!trackEnabled()) return json({ enabled: false });
  const url = new URL(req.url);
  const today = parse(kstDate());
  let to = parse(url.searchParams.get('to'));
  let from = parse(url.searchParams.get('from'));
  if (Number.isNaN(to) || to > today) to = today;
  if (Number.isNaN(from)) from = to - 6 * DAY;
  if (from > to) from = to;
  if (to - from > 90 * DAY) from = to - 90 * DAY;
  const dates = [];
  for (let t = from; t <= to; t += DAY) dates.push(new Date(t).toISOString().slice(0, 10));
  try {
    const out = await redis([
      ['HGETALL', key('stats:all')],
      ...dates.map((d) => ['HGETALL', key(`stats:${d}`)]),
      ['LRANGE', key('fb:log'), 0, 49],
      ['LRANGE', key('unres:log'), 0, 49],
      ['HVALS', key('rep:items')]
    ]);
    const n = dates.length;
    const list = (i) => (out[i].result || []).map((s) => { try { return JSON.parse(s); } catch { return null; } }).filter(Boolean);
    return json({
      enabled: true,
      scope: dataScope(),
      range: { from: dates[0], to: dates[n - 1] },
      total: toObj(out[0].result),
      days: dates.map((d, i) => ({ date: d, counts: toObj(out[i + 1].result) })),
      feedback: list(n + 1),
      unresolved: list(n + 2),
      reports: list(n + 3).sort((a, b) => b.t - a.t).slice(0, 200)
    });
  } catch {
    return json({ enabled: true, error: true }, 502);
  }
}
