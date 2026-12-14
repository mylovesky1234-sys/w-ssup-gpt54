// courses-2026.js (브라우저용) → api/_courses.js (Edge 함수용 ESM) 로 변환한다.
import fs from 'node:fs';
import vm from 'node:vm';
const ctx = {};
vm.runInNewContext(fs.readFileSync(new URL('../courses-2026.js', import.meta.url), 'utf8'), ctx);
const slim = ctx.SSUP_ANNUAL.map((c) => ({ code: c.code, title: c.title, duration: c.duration, hoursNum: c.hoursNum, sessions: c.sessions }));
fs.writeFileSync(new URL('../api/_courses.js', import.meta.url),
  `// scripts/build_api_courses.mjs 로 생성. 직접 수정하지 마세요.\nexport const COURSES = ${JSON.stringify(slim)};\n`);
console.log('courses', slim.length);
