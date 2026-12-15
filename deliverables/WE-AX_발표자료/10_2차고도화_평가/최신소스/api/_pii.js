// 개인정보·민감정보 저장 최소화: 저장 전에 마스킹하고 길이를 제한한다.
export function maskText(text, max = 200) {
  let s = String(text ?? '').replace(/\s+/g, ' ').trim();
  s = s.replace(/[\w.+-]+@[\w-]+(\.[\w-]+)+/g, '[이메일]');
  s = s.replace(/\b\d{6}[-\s]?[1-4]\d{6}\b/g, '[주민번호]');
  s = s.replace(/\b0\d{1,2}[-.\s]?\d{3,4}[-.\s]?\d{4}\b/g, '[전화번호]');
  s = s.replace(/\b(?:\d[-\s]?){13,19}\b/g, '[카드번호]');
  s = s.replace(/\d{6,}/g, '[숫자]');
  return s.length > max ? s.slice(0, max) + '…' : s;
}
