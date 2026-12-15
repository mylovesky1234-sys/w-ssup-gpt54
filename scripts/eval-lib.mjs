// 평가 스크립트 공통 도구: 실제 API 호출 시간·토큰 측정, 스트림 파싱, 신뢰구간
export const PRICE = { in: 1, out: 5 }; // USD / 1M tokens (Claude Haiku 4.5 공개 단가, 추정치)
// 2개 비율의 상대 변화율(%)
export const relChange = (a, b) => (a == null || b == null || !b ? null : (a - b) / b);
// 짝지은 이진 결과(같은 문항)의 McNemar 정확검정 p값 (양측)
export function mcnemar(b, c) {
  const n = b + c; if (!n) return 1;
  const k = Math.min(b, c); let p = 0;
  const lf = (x) => { let s = 0; for (let i = 2; i <= x; i++) s += Math.log(i); return s; };
  for (let i = 0; i <= k; i++) p += Math.exp(lf(n) - lf(i) - lf(n - i) - n * Math.LN2);
  return Math.min(1, 2 * p);
}

// Anthropic 호출을 가로채 토큰 사용량을 센다 (api/chat.js 코드는 수정하지 않고 측정만 한다).
export const usage = { in: 0, out: 0, calls: 0 };
export function installMeter(realFetch = globalThis.fetch) {
  globalThis.fetch = async (url, opts) => {
    const res = await realFetch(url, opts);
    if (!String(url).includes('api.anthropic.com')) return res;
    usage.calls++;
    const copy = res.clone();
    (async () => {
      try {
        const t = await copy.text();
        if (t.trimStart().startsWith('{')) {
          const j = JSON.parse(t);
          usage.in += j.usage?.input_tokens || 0; usage.out += j.usage?.output_tokens || 0;
        } else {
          for (const line of t.split('\n')) {
            if (!line.startsWith('data:')) continue;
            try {
              const j = JSON.parse(line.slice(5));
              if (j.type === 'message_start') usage.in += j.message?.usage?.input_tokens || 0;
              if (j.type === 'message_delta') usage.out += j.usage?.output_tokens || 0;
            } catch {}
          }
        }
      } catch {}
    })();
    return res;
  };
}
export const resetUsage = () => { usage.in = 0; usage.out = 0; usage.calls = 0; };
export const costUSD = (i, o) => (i * PRICE.in + o * PRICE.out) / 1e6;

// /api/chat 핸들러를 호출해 답변 전체와 지연시간을 얻는다.
export async function ask(handler, body) {
  resetUsage();
  const t0 = performance.now();
  const res = await handler(new Request('http://eval.local/api/chat', { method: 'POST', body: JSON.stringify(body), headers: { 'Content-Type': 'application/json' } }));
  let first = null, text = '', refusal = res.headers.get('X-Answer-Mode') === 'refusal';
  if (!res.ok) { let error = ''; try { error = (await res.text()).slice(0, 200); } catch {} return { ok: false, status: res.status, error, ms: performance.now() - t0, text: '', refusal: false, tokIn: 0, tokOut: 0, category: '' }; }
  const reader = res.body.getReader(), dec = new TextDecoder();
  let buf = '';
  for (;;) {
    const { value, done } = await reader.read();
    if (done) break;
    buf += dec.decode(value, { stream: true });
    let i;
    while ((i = buf.indexOf('\n')) >= 0) {
      const line = buf.slice(0, i); buf = buf.slice(i + 1);
      if (!line.startsWith('data:')) continue;
      try {
        const j = JSON.parse(line.slice(5));
        if (j.type === 'wssup_meta' && j.mode === 'refusal') refusal = true;
        if (j.type === 'content_block_delta' && j.delta?.text) { if (first === null) first = performance.now() - t0; text += j.delta.text; }
      } catch {}
    }
  }
  const ms = performance.now() - t0;
  await new Promise((r) => setTimeout(r, 30)); // 토큰 집계 마무리 대기
  return { ok: true, status: 200, ms, firstMs: first, text, refusal, tokIn: usage.in, tokOut: usage.out, category: decodeURIComponent(res.headers.get('X-Workflow-Category') || ''), clsSource: res.headers.get('X-Classify-Source') || '' };
}

export function wilson(k, n, z = 1.96) {
  if (!n) return [null, null];
  const p = k / n, d = 1 + z * z / n, c = p + z * z / (2 * n), m = z * Math.sqrt(p * (1 - p) / n + z * z / (4 * n * n));
  return [Math.max(0, (c - m) / d), Math.min(1, (c + m) / d)];
}
export const mean = (a) => (a.length ? a.reduce((s, x) => s + x, 0) / a.length : null);
export const pctl = (a, p) => { if (!a.length) return null; const s = [...a].sort((x, y) => x - y); return s[Math.min(s.length - 1, Math.floor(p * s.length))]; };
