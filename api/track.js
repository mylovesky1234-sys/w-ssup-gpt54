export const config = { runtime: 'edge' };
import { track } from './_track.js';
import { guard, tooLarge } from './_guard.js';
import { INDUSTRIES, JOB_TAGS } from './_lists.js';
import { COURSES } from './_courses.js';

const ALLOWED = new Set(['pick:industry', 'pick:nl', 'pick:history', 'pick:talk']);
const USAGE = new Set(['visit', 'tab:talk', 'tab:pick', 'tab:view']);
const CARD = 'talk:card'; // 미리 만든 안내 카드로 답한 질문(서버 호출 없음) — 질문 수에 포함해서 센다
const CODES = new Set(COURSES.map((c) => c.code));

export default async function handler(req) {
  if (req.method !== 'POST') return new Response('Method not allowed', { status: 405 });
  const blocked = await guard(req, 'track', 120, 60);
  if (blocked) return blocked;
  const big = tooLarge(req, 2000);
  if (big) return big;
  try {
    const body = await req.json();
    const { event } = body;
    if (event === 'pick:detail') {
      // 인기 업종·직무·과정 분석용. 허용 목록에 있는 값만 저장한다.
      const fields = [];
      if (INDUSTRIES.includes(body.industry)) fields.push('pickind:' + body.industry);
      for (const j of [].concat(body.jobs || []).slice(0, 3)) if (JOB_TAGS.includes(j)) fields.push('pickjob:' + j);
      for (const c of [].concat(body.codes || []).slice(0, 3)) if (CODES.has(c)) fields.push('pickcourse:' + c);
      await track(fields);
      return new Response(JSON.stringify({ ok: true }), { headers: { 'Content-Type': 'application/json' } });
    }
    if (event === CARD) {
      await track(['chat:card']);
      return new Response(JSON.stringify({ ok: true }), { headers: { 'Content-Type': 'application/json' } });
    }
    if (USAGE.has(event)) {
      await track([event]);
      return new Response(JSON.stringify({ ok: true }), { headers: { 'Content-Type': 'application/json' } });
    }
    if (!ALLOWED.has(event)) return new Response(JSON.stringify({ error: 'unknown event' }), { status: 400 });
    await track(['pick', event]);
    return new Response(JSON.stringify({ ok: true }), { headers: { 'Content-Type': 'application/json' } });
  } catch {
    return new Response(JSON.stringify({ error: 'bad request' }), { status: 400 });
  }
}
