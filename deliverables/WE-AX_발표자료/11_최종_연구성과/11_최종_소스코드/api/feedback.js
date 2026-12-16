export const config = { runtime: 'edge' };
import { track, pushLog } from './_track.js';
import { guard, tooLarge } from './_guard.js';
import { maskText } from './_pii.js';
import { FEEDBACK_SOURCES, FEEDBACK_REASONS } from './_lists.js';

const json = (b, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { 'Content-Type': 'application/json' } });

export default async function handler(req) {
  if (req.method !== 'POST') return json({ error: 'Method not allowed' }, 405);
  const blocked = await guard(req, 'feedback', 60, 60);
  if (blocked) return blocked;
  const big = tooLarge(req, 4000);
  if (big) return big;
  try {
    const { vote, reason, comment, q, cat } = await req.json();
    if (vote !== 'up' && vote !== 'down') return json({ error: 'invalid vote' }, 400);
    const source = FEEDBACK_SOURCES.includes(cat) ? cat : 'full';
    const fields = ['fb:' + vote, `fb:${vote}:${source}`];
    if (vote === 'down') {
      const why = FEEDBACK_REASONS.includes(reason) ? reason : '기타';
      fields.push('fb:reason:' + why);
      // 질문·의견 원문은 부정 평가일 때만, 마스킹해서 짧게 저장한다.
      await pushLog('fb:log', { v: 'down', cat: source, reason: why, comment: maskText(comment, 200), q: maskText(q, 150) });
    }
    await track(fields);
    return json({ ok: true });
  } catch {
    return json({ error: 'bad request' }, 400);
  }
}
