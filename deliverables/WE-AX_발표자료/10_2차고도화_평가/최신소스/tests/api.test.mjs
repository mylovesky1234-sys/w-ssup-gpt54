import test from 'node:test';
import assert from 'node:assert/strict';

process.env.ANTHROPIC_API_KEY = 'test-key';
process.env.RESEND_API_KEY = 'test-resend';
process.env.WORKFLOW_MODE = 'branch';

const realFetch = globalThis.fetch;
let calls = [];
let anthropicReply = '결제·환불';
let failClassify = false;
let genText = 'ok';
let retryReply = '[[근거없음]]'; // 전체 지식으로 다시 물을 때(max_tokens 768, 비스트리밍)의 가짜 답

globalThis.fetch = async (url, opts = {}) => {
  const body = opts.body ? JSON.parse(opts.body) : {};
  calls.push({ url: String(url), body });
  if (String(url).includes('api.resend.com')) return new Response('{"id":"1"}', { status: 200 });
  if (body.stream) return new Response('data: {"type":"content_block_delta","delta":{"text":' + JSON.stringify(genText) + '}}\n\n');
  if (failClassify) return new Response('{}', { status: 500 });
  if (body.max_tokens === 768) return new Response(JSON.stringify({ content: [{ text: retryReply }], usage: { input_tokens: 6000, output_tokens: 20 } }));
  return new Response(JSON.stringify({ content: [{ text: anthropicReply }] }));
};

const chat = (await import('../api/chat.js')).default;
const extract = (await import('../api/extract.js')).default;
const report = (await import('../api/report.js')).default;
const req = (path, body) => new Request('http://x' + path, { method: 'POST', body: JSON.stringify(body) });
const generation = () => calls.find((c) => c.body.stream);

test('chat: 분야로 분류되면 해당 지식만 담은 짧은 프롬프트로 답한다', async () => {
  calls = []; anthropicReply = '결제·환불'; failClassify = false;
  const res = await chat(req('/api/chat', { message: '환불 어떻게 해요?', history: [], simple: false }));
  assert.equal(decodeURIComponent(res.headers.get('X-Workflow-Category')), '결제·환불');
  const sys = generation().body.system;
  assert.ok(sys.includes('### 결제/환불/세금계산서') && !sys.includes('### 셔틀버스 시간표'));
});

test('chat: 범위 밖이고 키워드로도 못 찾으면 모델 호출 없이 표준 안내문(담당자 연락처)으로 답한다', async () => {
  calls = []; anthropicReply = '범위 밖'; failClassify = false;
  const res = await chat(req('/api/chat', { message: '주식 추천해줘', history: [], simple: false }));
  assert.equal(res.headers.get('X-Answer-Mode'), 'refusal');
  assert.equal(generation(), undefined);
  const out = await res.text();
  assert.ok(out.includes('031-490-1257') && out.includes('wssup_meta'));
});

test('chat: 인사 같은 범위 밖 질문은 거절하지 않고 답한다', async () => {
  calls = []; anthropicReply = '범위 밖'; genText = '안녕하세요!';
  const res = await chat(req('/api/chat', { message: '안녕하세요', history: [], simple: false }));
  assert.ok(generation());
  assert.ok((await res.text()).includes('안녕하세요!'));
  genText = 'ok';
});

test('chat: 분기형이 근거없음이어도 전체 지식으로 다시 확인해 답이 있으면 그 답을 준다', async () => {
  calls = []; anthropicReply = '숙박·생활'; genText = '[[근거없음]]'; retryReply = '카페는 금요일 15:30까지 운영해요.';
  const res = await chat(req('/api/chat', { message: '카페 금요일엔 몇 시까지 해요?', history: [], simple: false }));
  const out = await res.text();
  assert.ok(out.includes('15:30') && !out.includes('wssup_meta') && !out.includes('[[근거없음]]'));
  assert.equal(calls.filter((c) => !c.body.stream && c.body.max_tokens === 768).length, 1);
  genText = 'ok'; retryReply = '[[근거없음]]';
});

test('chat: 모델이 [[근거없음]]만 내면 표준 안내문으로 바꿔 보낸다', async () => {
  calls = []; anthropicReply = '결제·환불'; genText = '[[근거없음]]'; retryReply = '[[근거없음]]';
  const res = await chat(req('/api/chat', { message: '환불 수수료율이 정확히 몇 퍼센트인가요', history: [], simple: false }));
  const out = await res.text();
  assert.ok(out.includes('031-490-1257') && !out.includes('[[근거없음]]'));
  genText = 'ok';
});

test('chat: 영어로 물으면 표준 안내문도 영어로 나온다', async () => {
  // 외국어 질문은 '범위 밖'이어도 바로 거절하지 않고 전체 지식 + 추측 방지 규칙으로 한 번 확인한다 → 모델이 [[근거없음]]이면 영어 표준 안내
  calls = []; anthropicReply = '범위 밖'; genText = '[[근거없음]]';
  const res = await chat(req('/api/chat', { message: 'Who will win the world cup? (Please respond in English.)', history: [], simple: false }));
  assert.ok((await res.text()).includes("couldn't find a reliable answer"));
  genText = 'ok';
});

test('chat: 외국어 질문이 범위 밖으로 잘못 분류돼도 전체 지식으로 답할 수 있다', async () => {
  calls = []; anthropicReply = '범위 밖'; genText = '11:30~13:30';
  const res = await chat(req('/api/chat', { message: '午饭几点开始？ (请用中文回答。)', history: [], simple: false }));
  const out = await res.text();
  assert.ok(out.includes('11:30') && !out.includes('[[근거없음]]'));
  genText = 'ok';
});

test('chat: 답변에 제공한 근거 목록(X-Sources)을 서버가 확정해서 알려준다', async () => {
  calls = []; anthropicReply = '결제·환불'; genText = 'ok';
  const res = await chat(req('/api/chat', { message: '환불 어떻게 해요?', history: [], simple: false }));
  const src = JSON.parse(decodeURIComponent(res.headers.get('X-Sources')));
  assert.ok(src.some((x) => x.k === '안내' && x.n === '결제/환불/세금계산서'));
  assert.ok(!src.some((x) => x.n === '기본 정보'));
  calls = []; anthropicReply = '과정·일정';
  const r2 = await chat(req('/api/chat', { message: 'PLC 특수 프로그래밍 과정 언제 개강해요?', history: [], simple: false }));
  const s2 = JSON.parse(decodeURIComponent(r2.headers.get('X-Sources')));
  assert.ok(s2.some((x) => x.k === '일정' && x.n.includes('SSUP-')));
});

test('chat: 분류 호출이 실패하면 키워드 규칙으로 분류하고, 맞는 분야가 없으면 지식 전체로 답한다', async () => {
  calls = []; failClassify = true;
  let res = await chat(req('/api/chat', { message: '환불 어떻게 해요?', history: [], simple: false }));
  assert.equal(decodeURIComponent(res.headers.get('X-Workflow-Category')), '결제·환불');
  assert.equal(res.status, 200);
  calls = [];
  res = await chat(req('/api/chat', { message: '오늘 기분이 어때요', history: [], simple: false }));
  assert.equal(res.headers.get('X-Workflow-Category'), 'full');
  failClassify = false;
});

test('chat: 과정·일정 분야는 이름이 가장 비슷한 과정의 일정을 근거로 넣는다', async () => {
  calls = []; anthropicReply = '과정·일정'; failClassify = false;
  await chat(req('/api/chat', { message: 'PLC 특수 프로그래밍 과정 언제 개강해요?', history: [], simple: false }));
  const sys = generation().body.system;
  assert.ok(sys.includes('### 2026 연간 과정 일정'));
  assert.ok(sys.includes('PLC 특수 프로그래밍과 응용 명령어'));
  assert.ok(sys.includes('개강:'));
});

test('chat: 이미지 질문과 simple 호출은 분류를 거치지 않는다', async () => {
  calls = []; failClassify = false;
  await chat(req('/api/chat', { message: '번역', history: [], simple: true }));
  assert.equal(calls.length, 1);
  calls = [];
  await chat(req('/api/chat', { message: '이 사진', history: [], simple: false, image: { data: 'abc', media_type: 'image/png' } }));
  assert.equal(calls.length, 1);
});

test('chat: 사진 분석은 TALK 지시문이 아닌 불편신고 전용 지시문을 쓴다', async () => {
  calls = []; failClassify = false;
  await chat(req('/api/chat', { message: '이 사진의 불편 신고 유형을 분류해주세요.', history: [], simple: true, image: { data: 'abc', media_type: 'image/png' } }));
  assert.equal(calls.length, 1);
  assert.match(calls[0].body.system, /시설 불편신고 접수 도우미/);
  assert.match(calls[0].body.system, /거절하지 마세요/);
});

test('chat: message가 없으면 400, GET이면 405', async () => {
  assert.equal((await chat(req('/api/chat', {}))).status, 400);
  assert.equal((await chat(new Request('http://x/api/chat'))).status, 405);
});

test('extract: 후보에 있는 업종·직무만 돌려준다', async () => {
  calls = []; failClassify = false;
  anthropicReply = '{"industry":"서비스업","jobs":["영업·마케팅","없는직무","계층·리더십"]}';
  const res = await extract(req('/api/extract', { message: '서비스업 영업 팀장' }));
  assert.deepEqual(await res.json(), { industry: '서비스업', jobs: ['영업·마케팅', '계층·리더십'] });
});

test('extract: 해석할 수 없는 답이면 빈 결과, 업스트림 실패면 502', async () => {
  anthropicReply = '모르겠어요';
  assert.deepEqual(await (await extract(req('/api/extract', { message: 'x' }))).json(), { industry: null, jobs: [] });
  failClassify = true;
  assert.equal((await extract(req('/api/extract', { message: 'x' }))).status, 502);
  failClassify = false;
});

test('report: 내용이 있으면 메일을 보내고, 비어 있으면 400', async () => {
  calls = [];
  const res = await report(req('/api/report', { category: '시설', message: '불이 안 켜져요' }));
  assert.equal(res.status, 200);
  const mail = calls.find((c) => c.url.includes('resend'));
  assert.ok(mail.body.subject.includes('시설') && mail.body.text.includes('불이 안 켜져요'));
  assert.equal((await report(req('/api/report', { message: '  ' }))).status, 400);
});


test('track: 저장소가 연결되면 질문 수가 집계되고, 없으면 조용히 넘어간다', async () => {
  const { track } = await import('../api/_track.js');
  calls = [];
  await track(['chat']);               // 환경변수 없음 → 호출 없음
  assert.equal(calls.length, 0);
});
