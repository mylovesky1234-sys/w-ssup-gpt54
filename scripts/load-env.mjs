// 프로젝트 폴더의 .env 파일(있으면)에서 ANTHROPIC_API_KEY 등을 읽는다.
// .env 는 .gitignore 에 등록되어 저장소에 올라가지 않는다. 이미 터미널에 설정된 값이 있으면 그 값을 우선한다.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const file = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', '.env');
if (fs.existsSync(file)) {
  for (const raw of fs.readFileSync(file, 'utf8').replace(/^﻿/, '').split(/\r?\n/)) {
    const line = raw.trim();
    if (!line || line.startsWith('#')) continue;
    const i = line.indexOf('=');
    if (i < 1) continue;
    const key = line.slice(0, i).trim();
    let val = line.slice(i + 1).trim();
    if ((val.startsWith('"') && val.endsWith('"')) || (val.startsWith("'") && val.endsWith("'"))) val = val.slice(1, -1);
    if (!process.env[key]) process.env[key] = val;
  }
}

// 키 형식 점검: 견본 문구가 그대로 있거나 한글·공백이 섞이면 API 호출이 즉시 실패하므로 미리 알려 준다.
const k = process.env.ANTHROPIC_API_KEY;
if (k && process.env.EVAL_MOCK !== '1') {
  const bad = /[^\x21-\x7e]/.test(k) ? '키에 한글·공백 등 들어갈 수 없는 글자가 섞여 있어요(견본 문구 "여기에_본인_키"가 남아 있지 않은지 확인).'
    : !k.startsWith('sk-ant-') ? '키가 sk-ant- 로 시작하지 않아요.'
    : k.length < 40 ? '키가 너무 짧아요(일부만 복사된 것 같아요).' : '';
  if (bad) {
    console.error(`\n⚠️ ANTHROPIC_API_KEY 형식 오류: ${bad}\n   .env 파일을 열어 'ANTHROPIC_API_KEY=sk-ant-...' 한 줄로 고친 뒤 다시 실행하세요. (키 값은 화면에 출력하지 않습니다)\n`);
    process.exit(1);
  }
}
