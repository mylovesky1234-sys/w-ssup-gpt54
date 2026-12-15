export const config = { runtime: 'edge' };
import { track, redis, trackEnabled, key } from './_track.js';
import { maskText } from './_pii.js';
import { guard } from './_guard.js';

const RESEND_API_KEY = process.env.RESEND_API_KEY;
const REPORT_TO_EMAIL = 'report-inbox@example.com';

export default async function handler(req) {
  if (req.method !== 'POST') {
    return new Response('Method not allowed', { status: 405 });
  }

  const blocked = await guard(req, 'report', 10, 60);
  if (blocked) return blocked;

  if (!RESEND_API_KEY) {
    return new Response(JSON.stringify({ error: '이메일 발송 설정이 완료되지 않았습니다.' }), {
      status: 500,
      headers: { 'Content-Type': 'application/json' }
    });
  }

  try {
    const raw = await req.text();
    if (raw.length > 8000) {
      return new Response(JSON.stringify({ error: '신고 내용이 너무 깁니다.' }), { status: 413, headers: { 'Content-Type': 'application/json' } });
    }
    const { category, message } = JSON.parse(raw);

    if (!message || !message.trim()) {
      return new Response(JSON.stringify({ error: '신고 내용이 비어 있습니다.' }), {
        status: 400,
        headers: { 'Content-Type': 'application/json' }
      });
    }

    const kst = new Date(Date.now() + 9 * 60 * 60 * 1000);
    const timestamp = kst.toISOString().replace('T', ' ').slice(0, 19) + ' (KST)';
    // 상태관리용 기록 저장(사진·연락처 등 개인정보는 저장하지 않고, 본문은 마스킹 후 500자까지만)
    const id = Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
    if (trackEnabled()) {
      try {
        const k = key('rep:items');
        const rec = { id, t: Date.now(), category: String(category || '미지정').slice(0, 30), message: maskText(message, 500), status: 'received', note: '' };
        const cnt = await redis([['HLEN', k]]);
        if ((cnt?.[0]?.result || 0) < 1000) await redis([['HSET', k, id, JSON.stringify(rec)], ['EXPIRE', k, 60 * 60 * 24 * 180]]);
      } catch { /* 저장 실패가 신고 접수를 막으면 안 된다 */ }
    }
    const subject = `[W-SSUP 불편신고]${category ? ' ' + category : ''}`;
    const text = `접수번호: ${id}\n분류: ${category || '미지정'}\n접수 시각: ${timestamp}\n\n신고 내용:\n${message}`;

    const upstream = await fetch('https://api.resend.com/emails', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${RESEND_API_KEY}`
      },
      body: JSON.stringify({
        from: 'W-SSUP 불편신고 <onboarding@resend.dev>',
        to: [REPORT_TO_EMAIL],
        subject,
        text
      })
    });

    if (!upstream.ok) {
      const errText = await upstream.text();
      return new Response(JSON.stringify({ error: '이메일 발송에 실패했습니다.', detail: errText }), {
        status: 502,
        headers: { 'Content-Type': 'application/json' }
      });
    }

    await track(['report']);
    return new Response(JSON.stringify({ ok: true }), {
      headers: { 'Content-Type': 'application/json' }
    });
  } catch {
    return new Response(JSON.stringify({ error: '서버 오류가 발생했습니다.' }), {
      status: 500,
      headers: { 'Content-Type': 'application/json' }
    });
  }
}
