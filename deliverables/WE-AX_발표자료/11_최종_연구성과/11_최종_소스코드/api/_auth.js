// 관리자 인증: 환경변수 ADMIN_PASSWORD 하나로 로그인하고, 서명된 8시간 토큰을 발급한다. (비밀번호는 코드·화면에 없음)
const enc = new TextEncoder();
const b64 = (buf) => btoa(String.fromCharCode(...new Uint8Array(buf))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');

async function sign(payload) {
  const k = await crypto.subtle.importKey('raw', enc.encode('wssup-admin|' + process.env.ADMIN_PASSWORD), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  return b64(await crypto.subtle.sign('HMAC', k, enc.encode(payload)));
}

export const adminConfigured = () => !!process.env.ADMIN_PASSWORD;

export function safeEqual(a, b) {
  const x = enc.encode(String(a)), y = enc.encode(String(b));
  let d = x.length ^ y.length;
  for (let i = 0; i < Math.max(x.length, y.length); i++) d |= (x[i] || 0) ^ (y[i] || 0);
  return d === 0;
}

export async function issueToken(ttlMs = 8 * 3600 * 1000) {
  const exp = String(Date.now() + ttlMs);
  return `${exp}.${await sign(exp)}`;
}

export async function isAdmin(req) {
  if (!adminConfigured()) return false;
  const m = (req.headers.get('authorization') || '').match(/^Bearer (\d+)\.([\w-]+)$/);
  if (!m || Number(m[1]) < Date.now()) return false;
  return safeEqual(m[2], await sign(m[1]));
}
