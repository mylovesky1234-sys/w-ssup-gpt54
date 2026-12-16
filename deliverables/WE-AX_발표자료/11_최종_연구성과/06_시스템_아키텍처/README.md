# 06 시스템 아키텍처 그림

W-SSUP(TALK 질의응답 · PICK 과정추천 · VIEW 시설안내/불편신고 · ADMIN 대시보드)의 구조 그림 8종입니다. 실제로 구현된 기능만 그렸고, 기준 코드는 브랜치 `dev/phase2`의 커밋 `c3d6712`(2026-12-16)입니다.

각 그림은 같은 이름의 파일 3개로 되어 있습니다.

- `.mmd`: Mermaid 원본. 고칠 때는 이 파일을 수정합니다.
- `.png`: 2배율(deviceScaleFactor 2)로 렌더링한 이미지. **PPT에는 PNG를 쓰는 것을 권장합니다.**
- `.svg`: 벡터 이미지. 사용된 Noto Sans KR 글꼴 조각(woff2)을 파일 안에 넣어 두어 글꼴이 없는 PC에서도 글자가 잘리지 않습니다. 다만 Mermaid가 글자를 `foreignObject`로 넣기 때문에 PowerPoint 등 일부 프로그램에서는 글자가 보이지 않을 수 있습니다.

모든 PNG는 렌더링 후 눈으로 확인했습니다(글자 잘림·겹침 없음).

## 그림 목록

| # | 파일 | 설명 | 반영한 코드 |
|---|---|---|---|
| 01 | `01_전체_시스템_아키텍처` | 사용자 브라우저(정적 웹앱, 브라우저 안 추천 계산) → Vercel Edge Functions(`api/`) → 외부 서비스(Claude Haiku 4.5, 기상청 API, Resend 메일, Upstash Redis)의 3단 구조입니다. API 키는 서버 환경변수에만 있고, 브라우저는 HTTPS/SSE로 자체 API만 호출합니다. | `index.html`, `admin.html`, `stats.html`, `pick-engine.js`, `pick-r3.js`, `courses-2026.js`, `api/chat.js`, `api/extract.js`, `api/report.js`, `api/feedback.js`, `api/track.js`, `api/stats.js`, `api/admin/*.js`, `api/_guard.js`, `api/_pii.js`, `api/_track.js`, `api/_auth.js` |
| 02 | `02_TALK_분기형_워크플로우_재확인` | TALK 질문이 화면 분기(과정 추천 → PICK, 안내 카드 42종)를 거쳐 서버의 분류(AI, 실패 시 키워드) → '범위 밖' 키워드 재확인 → 근거 구성 → 템플릿 생성 → 근거없음 표시 판정(`markerState`, 번역된 표시 포함) → 전체 지식 1회 재확인 → 표준 안내로 이어지는 흐름입니다. | `api/chat.js`(`classifyQuestion`, `keywordClassify`, `buildWorkflowPrompt`, `searchCourses`, `markerState`, `retryWithFullKnowledge`, `refusalStream`, `STANDARD_MSG`), `index.html`(`send`, `TALK_PICK_RE`, `talkPick`, `RAG`) |
| 03 | `03_PICK_R1_R2_R3_알고리즘` | 공통 후보 조건(업종 규칙, 수강·같은 이름 과정 제외, 특화과정 제외)과 R1 태그 매칭 · R2 수강이력 코사인 · R3 하이브리드의 입력 → 계산 → 정렬 → 추천 카드 3개 흐름을 나란히 보여 줍니다. | `pick-engine.js`(`filterIndustry`, `recommendByTags`, `recommendByHistory`, `preferUpcoming`), `pick-r3.js`(`recommendHybrid`), `api/extract.js`, `index.html`(`doPick`, `doPick2`, `doNLPick`, `nlExtract`, `r3Recommend`, `pickAllow`) |
| 04 | `04_R3_하이브리드_점수_계산` | R3 점수 S = α·S_tag + β·S_history + γ·S_text 의 계산 구조입니다. 세 요소(태그 코사인, 이력 코사인, 과정명 BM25를 후보 중 최댓값으로 나눈 값), 쓸 수 없는 요소를 뺀 가중치 재정규화, 동점 처리 순서를 담았습니다. | `pick-r3.js`(`tokens`, `index`, `bm25`, `candidates`, `components`, `recommendHybrid`), `index.html`(`R3_WEIGHTS`, `pickAllow`, 점수 막대) |
| 05 | `05_VIEW_시설안내_멀티모달_신고` | 시설 안내(QR 해독 jsQR, 건물 길찾기 `ROUTE_DATA`, AI 건물 검색, 카카오 지도)와 사진 불편신고(사진 → Claude Vision 유형 분류 → 신고서 → `/api/report` → 메일 · Redis 저장)의 두 갈래입니다. | `index.html`(`openQR`, `aiWayFind`, `wfGo`, `ROUTE_DATA`, `ROUTE_TR`, `analyzeImg`, `doRep`), `api/chat.js`(`VISION_PROMPT`), `api/report.js`, `api/_pii.js` |
| 06 | `06_ADMIN_운영_모니터링` | 서비스 이용 중 자동 기록(`track`·`pushLog`·`HSET`, 개인정보 마스킹) → Upstash Redis → 서명 토큰 인증 관리자 API → `admin.html` 대시보드(AI Ops 지표, 분야별 건수, PICK 통계, 답변 평가, 신고 관리, 시연 모드)의 4단 구조입니다. | `api/_track.js`, `api/track.js`, `api/feedback.js`, `api/report.js`, `api/chat.js`(`logUnresolved`), `api/_auth.js`, `api/_lists.js`, `api/admin/login.js`, `api/admin/summary.js`, `api/admin/reports.js`, `api/admin/purge.js`, `admin.html` |
| 07 | `07_다국어_처리_구조` | 6개 언어 화면 문구 교체(i18n 사전)와, 외국어 질문에 답변 언어 접미어를 붙여 서버에서 `detectLang` → `langRule`로 답변 언어를 고정하는 구조입니다. foreignFull 경로, 번역된 근거없음 표시 인식, 언어별 표준 안내, 말풍선 번역 버튼도 포함합니다. | `index.html`(`setLang`, `UI_STRINGS` 등 i18n 사전, `getLangPrompt`, `send`, `doLang`), `api/chat.js`(`detectLang`, `LANG_NAME`, `langRule`, `markerState`, `STANDARD_MSG`) |
| 08 | `08_연구_발전_과정` | 선행연구(석사논문 실험)부터 1차 웹 서비스 → 알고리즘 이식 → 운영 고도화 → 1차 평가·VIEW 개선 → 2차 고도화 → 최종 검증까지 단계별 변화를 정리했습니다. | git 커밋 기록(`git log`), `deliverables/WE-AX_발표자료/` 안의 기존 문서(05_선행연구대비고도화, 10_2차고도화_평가) |

## 참고·주의

- 08의 첫 웹 서비스 단계는 저장소 기록(얕은 복제, 2026-07-28부터)과 기존 문서를 바탕으로 했습니다. 그 이전 이력은 문서에 적힌 내용만 반영했습니다.
- 화면 문구 사전 `UI_STRINGS`의 vi(베트남어) 항목은 선언부 밖에서 추가됩니다(브라우저에서 키 ko·en·id·ja·zh·vi 확인). 베트남어 모드에서 보이는 화면의 한글 문구 0개를 자동 점검으로 확인했습니다.
- 함수 이름과 수식의 자세한 코드 위치(file:line)는 `../07_알고리즘_및_수식/알고리즘_및_수식.md`에 있습니다.

## 다시 렌더링하는 방법

`_render/` 폴더에 렌더링 도구(`render.cjs`, `embed.cjs`, `page.html`, `package.json`)가 있습니다.

```bash
cd _render
npm install                    # mermaid 11.17.2, @fontsource/noto-sans-kr 5.3.2, playwright 1.63.0
npx playwright install chromium
node render.cjs ..             # .mmd 전체 → .svg/.png
node render.cjs .. 02          # 파일 이름이 02로 시작하는 그림만
```

`render.cjs`는 Chromium에서 Mermaid로 그린 뒤 PNG를 2배율로 저장하고, SVG에는 실제로 사용된 글꼴 조각만 base64로 넣습니다. 외부 API는 호출하지 않습니다.
