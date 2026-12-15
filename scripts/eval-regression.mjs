// 자동 회귀 점검(단위·API 테스트 + 브라우저 e2e)을 실행해 통과 건수를 기록한다.
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
const run = (cmd, args) => spawnSync(cmd, args, { encoding: 'utf8', timeout: 540000 });
const out = { ranAt: new Date().toISOString(), suites: {} };
const t = run('node', ['--test', 'tests/pick-engine.test.mjs', 'tests/pick-r3.test.mjs', 'tests/api.test.mjs', 'tests/admin.test.mjs']).stdout;
out.suites['단위·API 테스트(node --test)'] = { pass: +(t.match(/# pass (\d+)/) || [])[1] || 0, fail: +(t.match(/# fail (\d+)/) || [])[1] || 0 };
for (const [name, f] of [['기능 점검 e2e(TALK·PICK·VIEW)', 'tests/e2e/audit.cjs'], ['피드백·출처 e2e', 'tests/e2e/feedback.e2e.cjs'], ['관리자 대시보드 e2e', 'tests/e2e/admin.e2e.cjs']]) {
  const o = run('node', [f, '/tmp']).stdout || '';
  out.suites[name] = { pass: (o.match(/^PASS/gm) || []).length, fail: (o.match(/^FAIL/gm) || []).length };
}
out.total = Object.values(out.suites).reduce((a, s) => ({ pass: a.pass + s.pass, fail: a.fail + s.fail }), { pass: 0, fail: 0 });
fs.writeFileSync(new URL('../data/eval/regression-results.json', import.meta.url), JSON.stringify(out, null, 1));
console.log(JSON.stringify(out, null, 1));
