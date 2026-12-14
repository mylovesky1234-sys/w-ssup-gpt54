export const config = { runtime: 'edge' };
import { track } from './_track.js';

const ALLOWED = new Set(['pick:industry', 'pick:nl', 'pick:history', 'pick:talk']);

export default async function handler(req) {
  if (req.method !== 'POST') return new Response('Method not allowed', { status: 405 });
  try {
    const { event } = await req.json();
    if (!ALLOWED.has(event)) return new Response(JSON.stringify({ error: 'unknown event' }), { status: 400 });
    await track(['pick', event]);
    return new Response(JSON.stringify({ ok: true }), { headers: { 'Content-Type': 'application/json' } });
  } catch {
    return new Response(JSON.stringify({ error: 'bad request' }), { status: 400 });
  }
}
