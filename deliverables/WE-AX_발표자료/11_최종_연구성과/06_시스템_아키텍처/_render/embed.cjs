// SVG 안에 실제 쓰인 글자를 포함하는 Noto Sans KR 서브셋(woff2)만 base64로 넣는다.
const fs = require('fs'), path = require('path');
const FD = path.join(__dirname, 'node_modules/@fontsource/noto-sans-kr');
function faces(weight) {
  const css = fs.readFileSync(path.join(FD, weight + '.css'), 'utf8');
  return [...css.matchAll(/@font-face\s*{([^}]*)}/g)].map(m => {
    const b = m[1]; const file = b.match(/url\(\.\/(files\/[^)]+\.woff2)\)/)[1];
    const ranges = b.match(/unicode-range:\s*([^;]+);/)[1].split(',').map(r => { r = r.trim().replace(/^U\+/i, ''); const [a, z] = r.split('-'); return [parseInt(a, 16), parseInt(z || a, 16)]; });
    return { weight, file, ranges };
  });
}
const ALL = [...faces(400), ...faces(700)];
module.exports = function embed(svg) {
  const text = svg.replace(/<style[\s\S]*?<\/style>/g, '').replace(/<[^>]+>/g, ' ');
  const cps = new Set([...text].map(c => c.codePointAt(0)));
  const bold = /<b>|<strong>|font-weight:\s*(bold|700)/.test(svg);
  const used = ALL.filter(f => (f.weight === 400 || bold) && f.ranges.some(([a, z]) => [...cps].some(c => c >= a && c <= z)));
  const css = used.map(f => `@font-face{font-family:'Noto Sans KR';font-style:normal;font-weight:${f.weight};src:url(data:font/woff2;base64,${fs.readFileSync(path.join(FD, f.file)).toString('base64')}) format('woff2');unicode-range:${f.ranges.map(([a, z]) => 'U+' + a.toString(16) + (z !== a ? '-' + z.toString(16) : '')).join(',')};}`).join('');
  return { svg: svg.replace(/(<svg[^>]*>)/, `$1<style>${css}</style>`), n: used.length };
};
