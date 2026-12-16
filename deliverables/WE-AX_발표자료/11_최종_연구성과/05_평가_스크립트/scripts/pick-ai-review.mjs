// PICK 추천 AI 검수(사람 검수 대체) — 사람 채점 기준(O/△/X)을 그대로 쓴 AI 판정자가 블라인드로 채점한다.
// 1) 보정: 사람이 채점한 10명 85개 과정을 같은 방식으로 채점 → 사람과 일치율 확인
// 2) 본 검수: 독립 30명 × (R1·R3, 특화과정 제외 전·후) 상위 5개 합집합을 채점 → 방식별 적절 비율
// 판정자는 과정 코드·추천 방식·순위를 보지 않는다(과정명만, 순서 섞음). 3회 판정 다수결(동률이면 △).
// 사용: node scripts/pick-ai-review.mjs [--runs 3] [--concurrency 4] [--model claude-opus-5-5]
import './load-env.mjs';
import fs from 'node:fs';
import vm from 'node:vm';

const args = Object.fromEntries(process.argv.slice(2).reduce((a, x, i, arr) => (x.startsWith('--') ? [...a, [x.slice(2), arr[i + 1] && !arr[i + 1].startsWith('--') ? arr[i + 1] : true]] : a), []));
const RUNS = Math.max(1, Number(args.runs) || 3), MODEL = args.model || 'claude-opus-5-5', CONC = Math.max(1, Number(args.concurrency) || 4);
if (!process.env.ANTHROPIC_API_KEY) { console.error('ANTHROPIC_API_KEY 가 필요합니다.'); process.exit(1); }
const R = (f) => JSON.parse(fs.readFileSync(new URL('../' + f, import.meta.url), 'utf8'));
const ctx = { console }; ctx.globalThis = ctx; ctx.window = ctx; vm.createContext(ctx);
for (const f of ['courses-2026.js', 'pick-engine.js', 'pick-r3.js']) vm.runInContext(fs.readFileSync(new URL('../' + f, import.meta.url), 'utf8'), ctx);
const C = ctx.SSUP_ANNUAL, E = ctx.SSUPPick, R3 = ctx.SSUPPickR3, byCode = Object.fromEntries(C.map((c) => [c.code, c]));
// 서비스(index.html)와 같은 제외 규칙
const EXCL = new Set(['SSUP-001', 'SSUP-008', 'SSUP-009', 'SSUP-024', 'SSUP-080']);
const ONLY_IF = { 'SSUP-152': /식품|HACCP|해썹/i };
const allow = (text) => (c) => !EXCL.has(c.code) && (!ONLY_IF[c.code] || ONLY_IF[c.code].test(text || ''));
const W = { a: 0.3, b: 0.2, g: 0.5 };
const top5 = {
  'R1 기존': (p) => E.recommendByTags(C, { industry: p.industry, jobs: [p.job] }, { n: 5, upcomingOnly: false, exclude: p.history }).map((x) => x.course.code),
  'R1 기존+제외': (p) => E.recommendByTags(C, { industry: p.industry, jobs: [p.job] }, { n: 5, upcomingOnly: false, exclude: p.history, allow: allow('') }).map((x) => x.course.code),
  'R3 하이브리드': (p) => R3.recommendHybrid(C, { industry: p.industry, jobs: [p.job], history: p.history, need: p.need }, { n: 5, weights: W }).map((x) => x.course.code),
  'R3 하이브리드+제외(현재 서비스)': (p) => R3.recommendHybrid(C, { industry: p.industry, jobs: [p.job], history: p.history, need: p.need }, { n: 5, weights: W, allow: allow(p.need) }).map((x) => x.course.code)
};

// 루브릭 버전: v1(엄격) → 사람 채점과 일치 43.5%로 낮아, 사람 채점 성향을 설명하는 v2로 1회만 수정(이후 추가 수정 없음).
const RUBRIC = args.rubric === 'v1' ? 'v1' : 'v2';
const SYSTEM = RUBRIC === 'v1' ? `당신은 중소벤처기업연수원의 교육 운영 담당자입니다. 학습자 정보를 읽고, 아래 과정 각각이 이 학습자에게 추천하기에 적절한지 채점합니다.
채점 기준(연수원 담당자 기준):
- O: 이 학습자가 신청하면 실제로 도움이 되는 과정(직무·교육 요구와 직접 관련)
- △: 관련은 있지만 요구와 거리가 있거나, 난이도·대상이 다소 맞지 않아 애매함
- X: 교육 요구와 관련이 없음 / 모집 대상이 따로 정해진 특화과정(특정 기수 모집, CEO 아카데미, 창업사관학교, 지원사업 행사형, 특정 대학 연계반 등)이라 일반 추천에 맞지 않음 / 다른 업종 전용 과정
각 과정을 독립적으로 판단하고, 개수를 맞추려 하지 마세요.
출력은 JSON 한 줄만: {"grades":{"1":"O","2":"△",...}}` : `당신은 중소벤처기업연수원의 교육 운영 담당자입니다. 학습자 정보를 읽고, 아래 과정 각각을 이 학습자에게 추천해도 되는지 채점합니다.
채점 기준(연수원 담당자 기준):
- O: 학습자의 직무·업종·교육 요구와 관련이 있어, 이 사람이 신청해도 괜찮은 과정. 교육 요구 문장과 완전히 같지 않아도 같은 직무 분야에서 도움이 되면 O
- △: 관련은 있지만 난이도(예: 고급·심화)나 범위가 학습자와 다소 맞지 않아 애매한 과정
- X: 학습자의 직무·교육 요구와 관련이 없는 과정 / 모집 대상이 따로 정해진 특화과정(특정 기수 모집, CEO 아카데미, 창업사관학교, 지원사업 행사형, 특정 대학 연계반 등) / 다른 업종 전용 과정
각 과정을 독립적으로 판단하고, 개수를 맞추려 하지 마세요.
출력은 JSON 한 줄만: {"grades":{"1":"O","2":"△",...}}`;

async function judge(p, titles) {
  const user = `[학습자]\n- 업종: ${p.industry}\n- 직무: ${p.job}\n- 연차: ${p.years}년\n- 교육 요구: ${p.need}\n- 이미 수강한 과정: ${p.history.length ? p.history.map((h) => byCode[h]?.title || h).join(' / ') : '없음'}\n\n[채점할 과정]\n${titles.map((t, i) => `${i + 1}. ${t}`).join('\n')}`;
  for (let i = 0; ; i++) {
    const res = await fetch('https://api.anthropic.com/v1/messages', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'x-api-key': process.env.ANTHROPIC_API_KEY, 'anthropic-version': '2023-06-01' },
      body: JSON.stringify({ model: MODEL, max_tokens: 8000, output_config: { effort: 'medium' }, system: SYSTEM, messages: [{ role: 'user', content: user }] })
    });
    if (!res.ok) { if (i < 4 && [429, 500, 502, 503, 529].includes(res.status)) { await new Promise((s) => setTimeout(s, 4000 * (i + 1))); continue; } throw new Error(`API ${res.status}: ${(await res.text()).slice(0, 200)}`); }
    const j = await res.json(); usage.in += j.usage?.input_tokens || 0; usage.out += j.usage?.output_tokens || 0;
    const text = (j.content || []).filter((b) => b.type === 'text').map((b) => b.text).join('');
    try { const g = JSON.parse(text.match(/\{[\s\S]*\}/)[0]).grades; const out = titles.map((_, k) => g[String(k + 1)]); if (out.every((x) => ['O', '△', 'X'].includes(x))) return out; } catch {}
    if (i >= 2) throw new Error('JSON 파싱 실패 ' + p.id);
  }
}
const usage = { in: 0, out: 0 };
let seed = 20261216; const rnd = () => ((seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648);
const shuffle = (a) => { a = [...a]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
async function gradeProfile(p, codes) {
  const order = shuffle(codes), titles = order.map((c) => byCode[c].title), runs = [];
  for (let r = 0; r < RUNS; r++) runs.push(await judge(p, titles));
  const out = {};
  order.forEach((c, k) => { const v = runs.map((x) => x[k]); const cnt = { O: 0, '△': 0, X: 0 }; v.forEach((x) => cnt[x]++); const top = Object.entries(cnt).sort((a, b) => b[1] - a[1]); out[c] = { grade: top[0][1] > RUNS / 2 ? top[0][0] : '△', votes: v.join('') }; });
  return out;
}
async function pool(items, fn) { const res = new Array(items.length); let k = 0; await Promise.all(Array.from({ length: CONC }, async () => { while (k < items.length) { const i = k++; res[i] = await fn(items[i]); } })); return res; }
const mean = (v) => (v.length ? v.reduce((s, x) => s + x, 0) / v.length : null);
const t0 = Date.now();

// 1) 보정: 사람 채점과 비교
const key = R('data/eval/v2/review-key.json').pick, human = R('data/eval/v2/human-review-summary.json');
const hx = await import('node:child_process').then((m) => m.execFileSync('python3', ['-I', '-c', `import openpyxl,json,sys
wb=openpyxl.load_workbook(sys.argv[1],data_only=True)
print(json.dumps({r[0]:r[2] for r in wb['PICK 채점'].iter_rows(min_row=2,values_only=True) if r[0] and r[2] in ('O','△','X')},ensure_ascii=False))`, new URL('../data/eval/v2/human-review-filled.xlsx', import.meta.url).pathname], { encoding: 'utf8' }));
const hgrade = JSON.parse(hx);
const profs = R('data/eval/pick/profiles-new.json').profiles, pById = Object.fromEntries(profs.map((p) => [p.id, p]));
const calibSets = {};
for (const [code, v] of Object.entries(key)) if (hgrade[code]) (calibSets[v.profile] ||= []).push({ code, course: v.course, h: hgrade[code] });
const calibIds = Object.keys(calibSets);
const calibRes = await pool(calibIds, (id) => gradeProfile(pById[id], calibSets[id].map((x) => x.course)));
const pairs = []; calibIds.forEach((id, i) => calibSets[id].forEach((x) => pairs.push({ h: x.h, a: calibRes[i][x.course].grade })));
const exact = mean(pairs.map((x) => (x.h === x.a ? 1 : 0)));
const binO = mean(pairs.map((x) => ((x.h === 'O') === (x.a === 'O') ? 1 : 0)));
const binX = mean(pairs.map((x) => ((x.h === 'X') === (x.a === 'X') ? 1 : 0)));
const conf = {}; pairs.forEach((x) => (conf[`사람${x.h}_AI${x.a}`] = (conf[`사람${x.h}_AI${x.a}`] || 0) + 1));
console.log(`보정(사람 ${pairs.length}개): 3단계 일치 ${(exact * 100).toFixed(1)}% · O 여부 일치 ${(binO * 100).toFixed(1)}% · X 여부 일치 ${(binX * 100).toFixed(1)}%`, conf);

// 2) 본 검수: 독립 30명
const recs = profs.map((p) => Object.fromEntries(Object.entries(top5).map(([m, f]) => [m, f(p)])));
const mainRes = await pool(profs.map((p, i) => i), (i) => gradeProfile(profs[i], [...new Set(Object.values(recs[i]).flat())]));
const S = (g) => ({ O: 1, '△': 0.5, X: 0 }[g]);
const summary = {};
for (const m of Object.keys(top5)) {
  const items = profs.flatMap((p, i) => recs[i][m].map((c, rk) => ({ g: mainRes[i][c].grade, rk, noHist: !p.history.length })));
  const perP = profs.map((p, i) => mean(recs[i][m].map((c) => S(mainRes[i][c].grade))));
  summary[m] = { n: items.length, O: mean(items.map((x) => (x.g === 'O' ? 1 : 0))), O_or_partial: mean(items.map((x) => (x.g !== 'X' ? 1 : 0))), score: mean(items.map((x) => S(x.g))), top1_O: mean(items.filter((x) => x.rk === 0).map((x) => (x.g === 'O' ? 1 : 0))), X: mean(items.map((x) => (x.g === 'X' ? 1 : 0))), perProfile: perP };
}
const boot = (d, n = 2000) => { let s = 7; const r = () => ((s = (s * 1103515245 + 12345) % 2147483648) / 2147483648); const m = []; for (let b = 0; b < n; b++) { let t = 0; for (let k = 0; k < d.length; k++) t += d[Math.floor(r() * d.length)]; m.push(t / d.length); } m.sort((a, b) => a - b); return [m[Math.floor(0.025 * n)], m[Math.floor(0.975 * n) - 1]]; };
const diff = (a, b) => { const d = summary[a].perProfile.map((x, i) => x - summary[b].perProfile[i]); return { mean: mean(d), ci95: boot(d) }; };
const compare = { 'R3현재−R1기존': diff('R3 하이브리드+제외(현재 서비스)', 'R1 기존'), '제외 효과(R3)': diff('R3 하이브리드+제외(현재 서비스)', 'R3 하이브리드'), '제외 효과(R1)': diff('R1 기존+제외', 'R1 기존') };
const costUSD = null; // 토큰 수만 기록(단가는 계정 요금표 기준으로 별도 계산)
const out = { meta: { dataKind: 'ai-review(blind, human-rubric)', rubric: RUBRIC, ranAt: new Date().toISOString(), model: MODEL, runs: RUNS, profiles: 'profiles-new.json(독립 30명)', note: '사람 채점 기준(O/△/X)을 쓴 AI 판정자. 과정명만 보고 순서 섞어 채점(방식·순위 숨김). 3회 다수결, 동률은 △.', usage, seconds: Math.round((Date.now() - t0) / 1000) },
  calibration: { n: pairs.length, exact, binaryO: binO, binaryX: binX, confusion: conf }, summary, compare,
  rows: profs.map((p, i) => ({ id: p.id, need: p.need, recs: recs[i], grades: mainRes[i] })) };
fs.writeFileSync(new URL('../data/eval/v2/pick-ai-review' + (RUBRIC === 'v1' ? '-v1strict' : '') + '.json', import.meta.url), JSON.stringify(out, null, 1));
for (const [m, s] of Object.entries(summary)) console.log(`${m}: 적절 ${(s.O * 100).toFixed(1)}% · 적절+부분 ${(s.O_or_partial * 100).toFixed(1)}% · 1순위 적절 ${(s.top1_O * 100).toFixed(1)}% · 부적절 ${(s.X * 100).toFixed(1)}%`);
console.log(compare, `토큰 입력 ${usage.in} · 출력 ${usage.out} · ${out.meta.seconds}s`);
