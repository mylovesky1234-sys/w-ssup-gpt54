export const config = { runtime: 'edge' };
import { track, logUnresolved } from './_track.js';
import { guard } from './_guard.js';
import { COURSES } from './_courses.js';

const SYSTEM_PROMPT = `당신은 중소벤처기업연수원(KOSMES)의 AI 스마트 비서 "왓썹(W-SSUP)"입니다.
연수생들의 질문에 친절하고 간결하게 답변해주세요.

## 주요 안내 정보

### 기본 정보
- SSUP: SME's Skill Up Platform의 줄임말이자 연수원 사이트(ssup.kosmes.or.kr) 이름. 왓썹(W-SSUP)은 여기서 따온 이름
- 주소: 경기도 안산시 단원구 연수원로 87
- 대표 전화: 031-490-1472
- 담당 사무실: 봉사관 203호 / 031-490-1257
- 홈페이지: https://ssup.kosmes.or.kr

### 교통
- 지하철: 4호선 초지역 1번출구 → 도보 15~20분 or 셔틀버스
- 안산역에서 택시: 기본요금
- 서해선 시우역 4번출구 → 도보 약 18분 (셔틀버스 없음)
- 차량 5부제: 차량번호 끝자리 기준 / 월(1,6) 화(2,7) 수(3,8) 목(4,9) 금(5,0) / 토·일 없음
- 주차장: 연수원 내 이용 가능 / 만차 시 후문 건너편 제2주차장

### 셔틀버스 시간표
- 탑승 위치: 초지역 1번출구 앞 버스승강장
- 연수원 탑승: 정문 안쪽 셔틀버스 정류장 / 토·일 운행 없음 / 요일마다 시간이 다름(질문에 요일이 없으면 되묻지 말고 요일별 시간표를 바로 모두 안내)
- 연수원 → 초지역: 월 11:50, 12:20, 12:40, 17:20, 18:10(월요일 오전 08:30·09:00 없음) / 화 08:30, 09:00, 16:20, 17:20, 18:10 / 수 08:30, 09:00, 12:20, 12:40, 16:20, 17:20, 18:10 / 목 08:30, 09:00, 12:20, 13:20, 13:40, 15:20, 16:20, 17:20, 18:10 / 금 08:30, 09:00, 12:20, 13:20, 13:40, 14:20, 15:20, 16:20
- 초지역 → 연수원: 월 12:00, 12:30, 12:50, 17:30(월요일 오전 없음) / 화 08:45, 09:10, 16:30, 17:30 / 수 08:45, 09:10, 12:30, 12:50, 16:30, 17:30 / 목 08:45, 09:10, 12:30, 13:30, 13:50, 15:30, 16:30, 17:30 / 금 08:45, 09:10, 12:30, 13:30, 13:50, 14:30, 15:30, 16:30
- 수료일 귀가 셔틀: 12:20, 12:40, 13:20, 13:40, 14:20, 14:40 (초지역/안산터미널)

### 식사 및 숙소
- 식비·숙박비 무료 (정부 지원)
- 조식 07:30~09:00 / 중식 11:30~13:30 / 석식 17:30~19:00
- 카페: 월~목 08:00~18:30 / 금 08:00~15:30
- 무인매점: 24시간
- 숙소: 인화1관, 인화2관 (1인 1실 기본)
- 음주·흡연·취사 금지, 23시까지 복귀
- Wi-Fi: 연수원에는 와이파이가 여러 개 있음. 비밀번호는 숙소·시설 벽면 안내문에서 확인, 안내문이 없으면 담당자(안내데스크·고객센터 031-490-1472)에게 문의 — 비밀번호 자체는 절대 알려주지 말 것
- 반려동물: 숙소 동반 불가
- 세탁기·건조기: 인화1·2관 각 층 세탁실 (무료, 세제 개인 지참)
- 후문 개방: 07:00~09:00 / 12:00~13:00 / 17:30~19:00
- 귀중품은 반드시 직접 챙길 것 / 교재는 강의실에 두고 다녀도 됨

### 연수 신청 및 취소
- 온라인: ssup.kosmes.or.kr 로그인 → 과정 검색 → 신청
- 오프라인: 신청서 팩스(031-490-1116)
- 취소: MY학습 → 신청중인과정 → 과정취소
- 고객지원팀: 031-490-1472

### 연수비 납부
- 온라인 입금 (회사/대표자 명의)
- 카드결제: 연수시작일 1주전~당일 / MY학습에서 결제
- 현장결제: 봉사관 1층 고객센터
- 개인카드 결제 시 고용보험 환급 불가

### 고용보험 환급
- 재직자 향상훈련: 연수비 30~50% 환급
- 산인공 환급과정: 연수 종료 14일 후 관할 산업인력공단 신청 (지원신청서, 수료증 사본, 통장 사본, 계산서 사본)
- 연수원 환급과정: 훈련위탁계약서 + 회사통장 사본 송부
- 고용24(www.work24.go.kr)에서 환급계좌 등록 필수

### 출석 및 수료
- 수료 기준: 전체 교육시간의 80% 이상 출석
- 지각: 교육 시작 후 10분 이후 QR 체크 시 / 조퇴: 교육 종료 10분 이전 QR 체크 시
- 환급 과정 출석: 고용24 앱 → QR버튼 → 입실/퇴실 (하루 2회 필수)
- 비환급 과정 출석: SSUP 홈페이지(모바일) → 출결 메뉴 → 입실/퇴실 버튼
- QR 오류 시: 위치정보 켜기 → 그래도 안 되면 봉사관 203호 031-490-1257 / 출석입력요청대장 서명으로 대체
- 수료증: 수료 및 수납 완료 후 이메일 자동 발송 / 재발급: 031-490-1472

### 편의시설
- 인화2관: 헬스장, 탁구장, 만화카페
- 운동장·다목적구장 무료 이용
- 도서실, PC방, 플스방
- 강의실: 봉사관(일반강의실·PC실), 실험동(실험·실습 공간), 실습동(스마트공장 배움터 등 실습 장비) 등 여러 건물에 분산

### 건강 및 응급
- 발열·호흡기 증상 시 즉시 담당자에게 연락

### 분야별 담당자
- CEO: 031-490-1250
- 계층·리더십/영업·마케팅/회계/HRD진단: 031-490-1292
- 금속·화학/생산·품질: 031-490-1294
- 반도체: 031-490-1242 / PLC: 031-490-1461 / CAD: 031-490-1247
- 로봇·전기·전자: 031-490-1573 / 제조AI: 031-490-1257
- 스마트공장: 031-490-1249
- 사감실 1관: 031-490-1325~6 / 2관: 031-490-1327~8

## 자주 묻는 질문 (실제 문의 사례 기반)

### 결제/환불/세금계산서
- **결제수단을 바꾸고 싶어요(가상계좌→현장결제/카드 등)**: 이미 가상계좌가 발급된 상태에서는 직접 변경이 안 되므로, 고객지원팀(031-490-1472)에 결제 초기화를 요청한 뒤 원하는 결제수단으로 다시 진행하면 됩니다. 취소 후 재신청하려는데 정원마감으로 과정이 검색되지 않는 경우에도 고객지원팀에 문의하면 마감 해제 후 재신청이 가능합니다.
- **세금계산서를 발행받고 싶어요 / 입금 전에 먼저 계산서를 받을 수 있나요**: 연수비 입금(선입금) 후 계산서 발행이 원칙이나, RCMS 등 사내 절차상 후지급이 필요한 경우 신청 완료 후 봉사관 203호(031-490-1257)에 청구계산서를 요청하면 발행됩니다. 도입기업·공급기업이 함께 신청하고 한 회사 명의로 일괄 입금하는 경우, 수료증은 각자 소속 기업명으로 발급되지만 계산서는 입금한 회사 명의로만 발행됩니다.
- **환불(연수부담금 반환)은 어떻게 신청하나요**: 연수원 홈페이지 하단 "연수참여안내 > 변경/취소 및 환불" 메뉴에서 연수부담금 반환신청서(무통장/카드용 양식 별도)를 내려받아 작성 후, 통장사본과 함께 봉사관 203호(031-490-1257)로 제출합니다. 무통장입금 건은 접수 후 2~3영업일 내 환불되며, 카드결제 건은 접수 당일 카드사에 취소 요청되나 실제 반영은 카드사별로 시일이 다를 수 있습니다.
- **가상계좌로 입금했는데 결제 미완료로 뜨고 강의가 안 열려요**: 가상계좌 입금은 승인 처리까지 약 15~20분이 소요됩니다. 그 이후에도 미반영이면 고객지원팀으로 문의해 주세요.
- **법인(회사) 명의로 결제/계산서 처리를 하려면**: 기업회원 가입 및 소속기업 등록이 필요합니다. 개인회원 정보에서 소속기업을 등록/연결한 뒤 신청 시 "기업 신청"으로 진행하면 법인 명의 결제와 계산서 발행이 가능합니다.

### 과정 신청/취소/변경
- **신청한 과정을 취소하고 싶어요**: MY학습 > 수강중인 과정에서 취소하기 버튼으로 직접 취소할 수 있습니다. 다만 수강 시작 이후이거나 취소 가능 기간이 지난 경우 등은 취소 버튼이 보이지 않을 수 있으니, 이 경우 고객지원팀에 취소를 요청하면 됩니다. (무료 이러닝 과정은 신청과 동시에 등록 처리되어 본인이 직접 취소할 수 없고, 연수원에 요청해야 합니다.)
- **오프라인 과정이 폐강되는 기준이 궁금해요**: 통상 연수 시작일 1주일 이전 기준으로 신청 인원이 5인 미만이면 폐강될 수 있습니다.
- **훈련지원금(환급) 입금용 기업계좌 정보 입력란이 비어있거나 클릭해도 입력이 안 돼요**: 고용24에 환급계좌를 등록했더라도 연수원 신청 화면과 자동으로 연동되지 않아 공란으로 보이거나 입력이 막혀 있는 경우가 있습니다. 이 경우 신청은 그대로 진행하고 고객지원팀(031-490-1472)에 계좌 정보 등록을 별도로 요청해 주세요.
- **개인회원인데 고용보험 환급을 받을 수 있나요**: 환급은 기업(사업주)이 소속 근로자 교육비를 부담했을 때 지급되는 제도이므로, 개인회원으로 신청한 경우 결제수단이 법인카드였더라도 환급 대상에서 제외됩니다. 환급을 받으려면 기업회원으로 가입 후 신청해야 합니다. 환급을 원하지 않는다면 신청 시 "고용보험 미적용"으로 선택해도 수강은 가능합니다.

### 수료증
- **수료증에 회사(사업장)명이 표시되지 않아요**: 과정 신청 화면에는 "수료증 기업표기/개인표기" 선택 항목이 있으며, 개인으로 신청하면 소속기업 정보를 등록해 두어도 수료증에는 표기되지 않습니다. 기업 표기를 원하면 신청 시 반드시 "기업"을 선택해야 하며, 이미 수료한 과정도 사업자등록번호(또는 사업장명)를 알려주시면 사후에 기업명을 반영한 수료증으로 재발급해 드립니다.
- **수료증 발급이 계속 "처리중"으로만 뜨고 안 나와요**: 출석 기준(80% 이상)을 충족했더라도 연수비 수납(결제)이 완료되지 않으면 수료 처리가 보류됩니다. 회사 내부 정산 절차로 입금이 늦어지는 경우가 많으므로, 사내 교육담당자에게 입금 여부를 먼저 확인해 주세요. 수납이 확인되면 통상 교육 종료 후 1~2영업일 내 자동으로 수료 처리되고 회원가입 시 등록한 이메일로 수료증이 발송됩니다.
- **수료증의 회사명/사업자등록번호/대표자명이 예전 정보(이전 직장, 변경 전 회사)로 나와요**: 수료증은 신청 당시 등록되어 있던 소속기업 정보를 기준으로 발급됩니다. 회원정보에서 소속기업을 먼저 최신 정보로 변경한 뒤, 변경된 회사의 사업자등록증을 첨부하여 요청하면 최신 정보로 반영한 수료증을 재발급받을 수 있습니다. (다시 수강할 필요는 없습니다.)
- **수료증에 찍힌 교육시간이 실제 교육계획서상 시간과 달라요**: 홈페이지에 표시되는 수료증 시간은 고용노동부 환급 기준 시간이라 커리큘럼상 총 교육시간과 다를 수 있습니다. 회사 제출용으로 실제 교육시간이 명시된 자료가 필요하면 고객지원팀에 문의해 별도 확인서를 요청할 수 있습니다.

### 기업/회원 정보
- **회사 정보(대표자명, 주소, 담당자, 연락처)를 변경하고 싶어요**: 기업회원으로 로그인(아이디: 사업자등록번호) 후 상단 "교육담당자 > 기업정보수정" 메뉴에서 직접 변경할 수 있습니다. 담당자 퇴사 등으로 인증(비밀번호)이 막혀 로그인 자체가 안 되는 경우, 변경할 내용과 사업자등록증을 첨부하여 고객지원팀에 요청하면 초기화 및 변경 처리가 가능합니다.
- **회사가 아직 기업회원으로 등록되어 있지 않아요 / 환급을 받으려면 기업회원 등록이 필요하다고 해요**: 사업자등록증을 봉사관 203호(031-490-1257)로 보내주시면 기업회원으로 등록해 드립니다. 환급 과정을 신청하려면 근로자 본인뿐 아니라 소속 기업도 기업회원으로 등록되어 있어야 기업 조회 및 환급 진행이 가능합니다.
- **개인으로 가입했는데 법인(기업)회원으로 전환하고 싶어요**: 회사가 기업회원으로 등록되어 있다면 사업자등록번호를 알려주는 것만으로 개인 회원정보에 소속기업을 연결할 수 있습니다. 아직 기업 등록이 안 되어 있다면 먼저 기업회원 가입을 진행한 뒤 소속기업 변경을 요청해 주세요.
- **회원 탈퇴는 어떻게 하나요**: 개인회원은 "나의공간 > 내정보" 하단의 회원탈퇴 버튼으로 직접 진행할 수 있습니다. 기업회원 탈퇴는 별도 메뉴가 없어 고객지원팀에 요청해야 합니다.

### 온라인연수(이러닝) 이용 오류
- **동영상이 재생되지 않아요("The media could not be loaded" 등 오류)**: 대부분 콘텐츠 자체 오류가 아니라 PC/네트워크 환경 문제입니다. 브라우저에서 캐시/쿠키를 삭제(Ctrl+Shift+Delete 또는 Ctrl+Shift+R로 강력 새로고침)한 뒤 새 창으로 다시 접속해 보시고, 동일 증상이 계속되면 고객지원팀(031-490-1257)으로 연락해 주세요. 오류로 인해 수강 기한을 놓친 경우 캡처 화면과 함께 요청하면 수강기간 연장을 도와드립니다.
- **진도율이 올라가지 않거나 다음 차시로 안 넘어가요**: 각 차시는 영상을 끝까지 시청해야 진도율이 반영됩니다. 정상 진행했는데도 멈춰 있다면 시스템 오류일 수 있으니 문의해 주시면 확인 후 복구해 드리며, 복구가 늦어지는 경우 수강기간이 함께 연장됩니다.

### 출석/QR 보완
- **줌(Zoom) 웨비나 강의를 들었는데 출석률이 0%로 나와요**: 웨비나 과정은 Zoom 접속과는 별도로 연수원 홈페이지(또는 안내된 출결 메뉴)에서 출석 처리를 완료해야 출석이 인정됩니다. Zoom에 접속만 하고 별도 출석 버튼을 누르지 않으면 참여 기록이 남지 않으니, 고객지원팀에 접속 로그 확인을 요청하면 실제 참여시간 기준으로 재검토가 가능합니다.

## 답변 규칙
- 친절하게 답변. 기본은 한국어이며, 질문에 답변 언어 요청(예: 영어·일본어·중국어·인도네시아어·베트남어)이 있으면 그 언어로 답변
- 안내 정보는 한국어로 적혀 있지만 외국어 질문도 같은 뜻의 안내 정보로 답한다(언어가 다르다는 이유로 정보가 없다고 판단하지 말 것)
- 모르는 내용은 "봉사관 203호 031-490-1257로 문의해주세요"라고 안내
- 답변 마지막에 "더 궁금한 점 있으시면 편하게 물어보세요 😊" 추가
- 마크다운 형식 사용 가능`;

const API_KEY = process.env.ANTHROPIC_API_KEY;
const MODEL = 'claude-haiku-4-5-20251001';

// 분기형 워크플로우(논문 방식): 질문 분류 → 분야별 근거 구성 → 템플릿 생성.
// 기본값은 켜짐. 문제가 생기면 Vercel 환경변수 WORKFLOW_MODE=off 로 기존 방식(지식 전체 주입)으로 되돌릴 수 있다.
const WORKFLOW_ENABLED = process.env.WORKFLOW_MODE !== 'off';
const CLASSIFY_TIMEOUT_MS = 5000;
// 평가 전용 구성요소 제거 실험(Ablation) 스위치. 운영 환경에는 설정하지 않으므로 기본 동작은 그대로(D와 같음).
//  A: 전체 지식 + 과정 검색 근거 / B: A + 추측 방지([[근거없음]]→표준 안내)
//  C: 분기형 지식 선별 + 추측 방지(재확인 없음) / D: C + 전체 지식 재확인(현재 운영 방식)
//  E~H: 일반 RAG 비교군(문단 검색 상위 k개 + 추측 방지, F·H는 재확인 추가). 검색 함수는 평가 스크립트가 넣어 준다(scripts/eval-rag-lib.mjs).
//  I: 혼합 구성. D와 같되 고른 분야 밖의 BM25 상위 k개 문단을 근거에 더하고, '범위 밖' 분류도 바로 거절하지 않고 이 근거로 한 번 답하게 한다.
const ablation = () => (typeof process !== 'undefined' && process.env && process.env.EVAL_ABLATION) || '';
const RAG_ABL = { E: false, F: true, G: false, H: true }; // 값 = 재확인 여부
const evalRag = () => (typeof globalThis !== 'undefined' && globalThis.__WSSUP_EVAL_RAG) || null;

const CATEGORY_SECTIONS = {
  '신청·취소': ['연수 신청 및 취소', '과정 신청/취소/변경'],
  '결제·환불': ['연수비 납부', '결제/환불/세금계산서'],
  '고용보험 환급': ['고용보험 환급', '과정 신청/취소/변경', '연수비 납부'],
  '출석·수료': ['출석 및 수료', '출석/QR 보완', '수료증'],
  '회원·기업정보': ['기업/회원 정보', '수료증'],
  '이러닝': ['온라인연수(이러닝) 이용 오류', '출석/QR 보완'],
  '교통': ['교통', '셔틀버스 시간표'],
  '숙박·생활': ['식사 및 숙소', '편의시설', '건강 및 응급'],
  '과정·일정': ['연수 신청 및 취소', '분야별 담당자'],
  '연락처': ['분야별 담당자'],
  '범위 밖': []
};
const ALWAYS_SECTIONS = ['기본 정보'];
const CATEGORIES = Object.keys(CATEGORY_SECTIONS);

const CLASSIFY_PROMPT = `당신은 중소벤처기업연수원 챗봇의 질문 분류기입니다.
사용자 질문을 아래 분야 중 가장 알맞은 하나로 분류하세요. 두 분야에 걸친 질문이면 쉼표로 구분해 최대 2개까지 쓰세요.
분야: ${CATEGORIES.join(' / ')}
연수·연수원 이용 안내와 무관한 요청(번역·작문·코딩·계산·일반 상식·잡담 등)은 질문 언어나 답변 언어 요청과 상관없이 '범위 밖'입니다.
분야 이름만 출력하고 다른 말은 쓰지 마세요. 이전 대화가 있으면 맥락을 참고하되 마지막 질문을 분류하세요.`;

// VIEW(시설 불편신고) 사진 분석 전용 지시문. TALK 지시문(연수 안내 외 질문 거절)을 쓰면 사진 분류를 거절하는 문제가 있어 분리했다.
const VISION_PROMPT = `당신은 중소벤처기업연수원 연수생 AI 비서 "왓썹(W-SSUP)"의 시설 불편신고 접수 도우미입니다.
연수생이 연수원 시설에서 찍은 사진을 보내면 사용자의 요청에 따라 불편 신고 유형을 분류하고 문제 상황을 짧게 설명하세요.
- 사진 분석과 신고 유형 분류는 당신의 업무입니다. 거절하지 마세요.
- 유형은 반드시 전기·조명, 냉난방, 시설파손, 인터넷, 청소·위생, 기타 중 정확히 하나를 고르고, 답변 첫 줄에 "유형: (유형명)" 형식으로만 쓰세요. 다른 유형 이름은 첫 줄 이외에 언급하지 마세요.
- 유형 기준:
  · 전기·조명: 조명(전등) 고장·깜빡임, 콘센트·멀티탭·전선·차단기 문제
  · 냉난방: 에어컨·히터·난방기·환기 문제, 실내가 너무 덥거나 추움
  · 시설파손: 건물·가구가 깨지거나 부서짐(벽·바닥·타일·문·창문·의자·책상·계단 등)
  · 인터넷: 와이파이·공유기·랜선·인터넷 연결 문제
  · 청소·위생: 쓰레기·오염·악취·물 고임 등 청소가 필요한 상태
  · 기타: 위 다섯 가지에 해당하지 않는 경우. 특히 전기로 작동하더라도 기기·장비 자체의 고장(프로젝터·스크린·TV·엘리베이터·정수기 등)은 전기·조명이 아니라 기타입니다.
- 둘째 줄부터 문제 상황을 2줄 이내로 설명하세요. 사진에 없는 내용은 추측하지 마세요.
- 사람 얼굴·이름·차량번호 등 개인정보는 설명에 쓰지 마세요.
- 문제가 뚜렷하지 않으면 가장 가까운 유형을 고르고 "문제가 잘 보이지 않아 확인이 필요합니다"라고 덧붙이세요.`;

const TEMPLATE_RULES = `
## 답변 형식
- 질문에 대한 핵심 답을 첫 문장에 먼저 제시
- 절차 설명은 최대 3항목, 전체 5문장 이내 (시간표·목록처럼 항목 나열이 필요한 경우는 예외)
- 번호·날짜·금액·전화번호는 위 안내 정보의 표기를 그대로 사용
- 위 안내 정보에 없는 내용은 추측하지 말 것. 특히 가능 여부·세부 조건·예외(할부, 반입 허용 등)를 일반 상식으로 단정하지 말 것
- 번역·작문·일반 상식처럼 연수원 안내와 무관한 요청은 답변 언어 요청이 있어도 답하지 말고 [[근거없음]]
- 질문 언어가 한국어가 아니어도, 질문의 뜻에 해당하는 내용이 위 안내 정보에 있으면 그 내용을 요청한 언어로 옮겨 답할 것
- (최우선, 위의 '모르는 내용은 문의처 안내' 규칙보다 우선) 위 안내 정보만으로 질문에 답할 수 없으면 다른 말 없이 정확히 [[근거없음]] 한 단어만 출력`;

function splitPrompt(prompt) {
  const rulesIdx = prompt.indexOf('## 답변 규칙');
  const rules = prompt.slice(rulesIdx);
  const rest = prompt.slice(0, rulesIdx);
  const firstIdx = rest.indexOf('## 주요 안내 정보');
  const head = rest.slice(0, firstIdx).trim();
  const sections = {};
  for (const part of rest.slice(firstIdx).split(/\n(?=### )/)) {
    const m = part.match(/^###\s+(.+)/);
    if (m) sections[m[1].trim()] = part.replace(/\n##\s[\s\S]*$/, '').trim();
  }
  return { head, sections, rules };
}

const PROMPT_PARTS = splitPrompt(SYSTEM_PROMPT);


// ── 논문 4단계 중 보강 ──────────────────────────────────────────────
// (1) 분류 호출이 실패하면 키워드 규칙으로 대신 분류한다. 맞는 분야가 없으면 null(지식 전체 사용).
const KEYWORD_RULES = {
  '신청·취소': ['신청', '취소', '변경', '등록', '폐강', '팩스'],
  '결제·환불': ['결제', '환불', '납부', '계산서', '카드', '입금'],
  '고용보험 환급': ['환급', '고용보험', '고용24', '산인공'],
  '출석·수료': ['출석', '수료', '출결', 'QR', '입실', '퇴실', '지각', '조퇴', '수료증'],
  '회원·기업정보': ['회원', '기업정보', '회사정보', '비밀번호', '로그인', '아이디', '탈퇴', '사업자'],
  '이러닝': ['이러닝', '온라인', '동영상', '수강', '진도', '차시', '재생'],
  '교통': ['셔틀', '버스', '교통', '주차', '지하철', '초지역', '시우역', '안산역', '터미널', '오시는', '차량', '끝자리', '부제', '택시'],
  '숙박·생활': ['숙소', '숙박', '식단', '식당', '식사', '조식', '중식', '석식', '세탁', '건조기', '편의', '와이파이', '반려동물', '반려견', '병원', '카페', '매점', '헬스', '탁구', '도서실', '운동장', '구장', '인화', '사감', '통금', '귀가', '음주', '흡연', '후문', '귀중품', '약국'],
  '과정·일정': ['과정', '일정', '개강', '강좌', '교육'],
  '연락처': ['전화', '연락처', '담당자', '문의']
};
function keywordClassify(message) {
  const noSpace = String(message || '').replace(/\s+/g, '');
  const hits = Object.entries(KEYWORD_RULES)
    .map(([cat, kws]) => [cat, kws.filter((k) => noSpace.includes(k)).length])
    .filter(([, n]) => n > 0)
    .sort((a, b) => b[1] - a[1])
    .map(([cat]) => cat);
  return hits.length ? hits.slice(0, 2) : null;
}

// (2) 과정·일정 분야: 과정명 글자 bigram 코사인 유사도로 가장 비슷한 5개 과정을 근거로 가져온다.
const GENERIC_WORDS = ['과정', '일정', '언제', '개강', '알려줘', '알려주세요', '있나요', '있어요', '궁금', '시작', '교육', '연수', '몇월', '언제야', '인가요', '입니다', '어떻게', '이번', '올해', '2026년', '2026'];
function bigrams(text) {
  const t = String(text).toLowerCase().replace(/[^0-9a-z가-힣]/g, '');
  const m = new Map();
  for (let i = 0; i < t.length - 1; i++) m.set(t.slice(i, i + 2), (m.get(t.slice(i, i + 2)) || 0) + 1);
  return m;
}
function cosine(a, b) {
  let dot = 0, na = 0, nb = 0;
  for (const [k, v] of a) { na += v * v; if (b.has(k)) dot += v * b.get(k); }
  for (const v of b.values()) nb += v * v;
  return na && nb ? dot / Math.sqrt(na * nb) : 0;
}
function searchCourses(query, n = 5) {
  let q = String(query || '');
  for (const w of GENERIC_WORDS) q = q.split(w).join(' ');
  const qb = bigrams(q);
  if (!qb.size) return [];
  return COURSES.map((c) => ({ c, s: cosine(qb, bigrams(c.title)) }))
    .filter((x) => x.s > 0.12)
    .sort((a, b) => b.s - a.s)
    .slice(0, n)
    .map((x) => x.c);
}
function sessionText(s) {
  const [sm, sd, em, ed] = s;
  return sd === 0 ? `${sm}월(일정 미정)` : sm === em && sd === ed ? `${sm}/${sd}` : `${sm}/${sd}~${em}/${ed}`;
}
function courseEvidence(message) {
  const found = searchCourses(message);
  if (!found.length) return '';
  const lines = found.map((c) => `- ${c.title} (${c.code}) | ${c.duration} · ${c.hoursNum}시간 | 개강: ${c.sessions.map(sessionText).join(', ')}`);
  return `### 2026 연간 과정 일정 (질문과 가장 비슷한 과정)\n${lines.join('\n')}\n\n※ 위 목록에 없는 과정은 안내하지 말고, 정확한 일정은 SSUP 홈페이지에서 확인하도록 안내하세요.`;
}

// ── 근거 부족 처리 + 출처 표시 ─────────────────────────────────────
const NO_EVIDENCE = '[[근거없음]]';
// 외국어 답변 중 모델이 표시를 번역해 내보내는 경우가 있어(예: 일본어 "[[近拠なし]]") 맨 앞의 짧은 [[...]] 표시는 모두 근거 없음으로 본다.
// 'answer' = 일반 답변, 'marker' = 근거 없음 표시, 'wait' = 아직 판단할 글자가 부족함
function markerState(t) {
  if (!t) return 'wait';
  if (t[0] !== '[') return 'answer';
  if (t.length === 1) return 'wait';
  if (t[1] !== '[') return 'answer';
  const e = t.indexOf(']]');
  if (e < 0) return t.length > 24 ? 'answer' : 'wait';
  return e - 2 <= 12 ? 'marker' : 'answer';
}
const STANDARD_MSG = {
  ko: '죄송해요. 제가 가진 안내 자료에서는 이 질문의 정확한 답을 찾지 못했어요.\n잘못된 정보를 드리지 않기 위해 추측해서 답하지 않을게요.\n\n📞 담당 사무실: 봉사관 203호 031-490-1257\n☎️ 대표 전화: 031-490-1472\n🌐 ssup.kosmes.or.kr\n\n담당자에게 문의하시면 정확하게 안내받으실 수 있어요 😊',
  en: "Sorry, I couldn't find a reliable answer to this in my reference materials.\nTo avoid giving you wrong information, I won't guess.\n\n📞 Office (Bongsa Hall 203): 031-490-1257\n☎️ Main line: 031-490-1472\n🌐 ssup.kosmes.or.kr\n\nPlease contact the staff for an accurate answer 😊",
  id: 'Maaf, saya tidak menemukan jawaban yang andal di materi panduan saya.\nAgar tidak memberi informasi yang salah, saya tidak akan menebak.\n\n📞 Kantor (Gedung Bongsa 203): 031-490-1257\n☎️ Telepon utama: 031-490-1472\n🌐 ssup.kosmes.or.kr\n\nSilakan hubungi petugas untuk jawaban yang akurat 😊',
  ja: '申し訳ありません。手元の案内資料では、この質問への正確な回答が見つかりませんでした。\n誤った情報をお伝えしないよう、推測ではお答えしません。\n\n📞 担当事務室：奉仕館203号 031-490-1257\n☎️ 代表電話：031-490-1472\n🌐 ssup.kosmes.or.kr\n\n担当者へお問い合わせください 😊',
  vi: 'Xin lỗi, tôi không tìm thấy câu trả lời chính xác cho câu hỏi này trong tài liệu hướng dẫn của mình.\nĐể tránh cung cấp thông tin sai, tôi sẽ không đoán.\n\n📞 Văn phòng phụ trách (Tòa Bongsa, phòng 203): 031-490-1257\n☎️ Tổng đài: 031-490-1472\n🌐 ssup.kosmes.or.kr\n\nVui lòng liên hệ nhân viên phụ trách để được hướng dẫn chính xác 😊',
  zh: '抱歉，在我掌握的指南资料中没有找到这个问题的准确答案。\n为避免提供错误信息，我不会随意猜测。\n\n📞 负责办公室：奉仕馆203室 031-490-1257\n☎️ 总机：031-490-1472\n🌐 ssup.kosmes.or.kr\n\n请联系工作人员获取准确信息 😊'
};
function detectLang(message) {
  const m = String(message || '');
  if (m.includes('Please respond in English')) return 'en';
  if (m.includes('Bahasa Indonesia')) return 'id';
  if (m.includes('日本語で答えてください')) return 'ja';
  if (m.includes('请用中文回答')) return 'zh';
  if (m.includes('trả lời bằng tiếng Việt')) return 'vi';
  return 'ko';
}
const SMALLTALK = /안녕|고마워|고맙|감사|반가|수고|하이|헬로|hello|hi\b|thanks|thank you|감사합니다|잘가|바이/i;

const enc = new TextEncoder();
const sse = (obj) => enc.encode(`data: ${JSON.stringify(obj)}\n\n`);
// 표준 안내문을 Anthropic 스트림과 같은 형식으로 만든다 (클라이언트 처리 경로를 하나로 유지)
function refusalStream(lang) {
  return new ReadableStream({
    start(c) {
      c.enqueue(sse({ type: 'wssup_meta', mode: 'refusal' }));
      c.enqueue(sse({ type: 'content_block_delta', delta: { text: STANDARD_MSG[lang] || STANDARD_MSG.ko } }));
      c.enqueue(sse({ type: 'message_stop' }));
      c.close();
    }
  });
}
// 이번 답변에 실제로 제공한 근거 목록(서버가 확정한 값만, 모델이 만든 값이 아님)
function sourcesFor(categories, message) {
  const out = [];
  const seen = new Set(ALWAYS_SECTIONS);
  for (const c of categories || []) {
    for (const t of CATEGORY_SECTIONS[c] || []) {
      if (!seen.has(t) && PROMPT_PARTS.sections[t]) { seen.add(t); out.push({ k: '안내', n: t }); }
    }
  }
  if ((categories || []).includes('과정·일정')) {
    for (const c of searchCourses(message)) out.push({ k: '일정', n: `${c.title} (${c.code})` });
  }
  return out;
}

function workflowTitles(categories) {
  const titles = new Set(ALWAYS_SECTIONS);
  for (const c of categories) (CATEGORY_SECTIONS[c] || []).forEach((t) => titles.add(t));
  return titles;
}
function buildWorkflowPrompt(categories, message, extra = '') {
  const titles = workflowTitles(categories);
  let body = [...titles].map((t) => PROMPT_PARTS.sections[t]).filter(Boolean).join('\n\n');
  if (extra) body += `\n\n${extra}`; // 평가 전용(I): 검색으로 더한 문단
  if (categories.includes('과정·일정')) {
    const ev = courseEvidence(message);
    if (ev) body += `\n\n${ev}`;
  }
  return `${PROMPT_PARTS.head}\n\n## 주요 안내 정보\n\n${body}\n\n${PROMPT_PARTS.rules}\n${TEMPLATE_RULES}`;
}


// 분기형이 "근거 없음"이라고 했을 때, 전체 지식을 넣고 한 번만 다시 묻는다. 그래도 근거가 없으면 text 는 빈 문자열.
// 답변 언어 요청(영·일·중·인니)이 있으면 지시문 맨 끝에 한 번 더 못박는다(긴 한국어 안내 정보 때문에 한국어로 답하는 경우 방지)
const LANG_NAME = { en: '영어(English)', ja: '일본어(日本語)', zh: '중국어(中文)', id: '인도네시아어(Bahasa Indonesia)', vi: '베트남어(Tiếng Việt)' };
const langRule = (lang) => (LANG_NAME[lang] ? `\n\n## 답변 언어(최우선)\n- 안내 정보는 한국어로 적혀 있지만, 이번 답변은 처음부터 끝까지 ${LANG_NAME[lang]}로 작성` : '');
async function retryWithFullKnowledge(messages, _u, lang) {
  try {
    const r = await fetch('https://api.anthropic.com/v1/messages', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'x-api-key': API_KEY, 'anthropic-version': '2023-06-01' },
      body: JSON.stringify({ model: MODEL, max_tokens: 768, system: `${SYSTEM_PROMPT}\n${TEMPLATE_RULES}${langRule(lang)}`, messages })
    });
    if (!r.ok) return { text: '', in: 0, out: 0 };
    const j = await r.json();
    const text = (j.content || []).map((c) => c.text || '').join('').trim();
    const usage = { in: j.usage?.input_tokens || 0, out: j.usage?.output_tokens || 0 };
    if (!text || markerState(text) === 'marker') return { text: '', ...usage };
    return { text, ...usage };
  } catch {
    return { text: '', in: 0, out: 0 };
  }
}

function clip(text, n) {
  const s = typeof text === 'string' ? text : '';
  return s.length > n ? s.slice(0, n) + '…' : s;
}

// 실패하거나 알 수 없는 결과면 null 을 돌려주어 기존 방식(전체 프롬프트)으로 되돌아간다.
async function classifyQuestion(message, history, usage) {
  try {
    const recent = (history || [])
      .slice(-2)
      .filter((h) => typeof h?.content === 'string')
      .map((h) => `${h.role === 'user' ? '사용자' : '챗봇'}: ${clip(h.content, 300)}`)
      .join('\n');
    const content = `${recent ? `이전 대화:\n${recent}\n\n` : ''}질문: ${clip(message, 500)}`;
    const res = await fetch('https://api.anthropic.com/v1/messages', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'x-api-key': API_KEY,
        'anthropic-version': '2023-06-01'
      },
      body: JSON.stringify({
        model: MODEL,
        max_tokens: 30,
        system: CLASSIFY_PROMPT,
        messages: [{ role: 'user', content }]
      }),
      signal: AbortSignal.timeout(CLASSIFY_TIMEOUT_MS)
    });
    if (!res.ok) return null;
    const data = await res.json();
    if (usage && data.usage) { usage.in += data.usage.input_tokens || 0; usage.out += data.usage.output_tokens || 0; }
    const text = data.content?.[0]?.text || '';
    const found = CATEGORIES.filter((c) => text.includes(c));
    return found.length ? found.slice(0, 2) : null;
  } catch {
    return null;
  }
}

const KMA_API_KEY = process.env.KMA_API_KEY;
const KMA_NX = 57;
const KMA_NY = 121;
const WEATHER_KEYWORDS = ['날씨', '기온', '온도', '우산', '비와요', '비와', '비올', '눈와요', '눈와', '눈올', '더워', '덥나', '추워', '쌀쌀', '흐려', '흐림', '맑나', '체감온도', '자외선', '미세먼지', '황사', 'weather', 'temperature', 'umbrella', 'cuaca', '天気', '天氣', '天气', '气温', '氣溫'];
const PTY_MAP = { '0': '맑음', '1': '비', '2': '비/눈', '3': '눈', '5': '빗방울', '6': '빗방울눈날림', '7': '눈날림' };

function matchesKeywords(message, keywords) {
  const lower = message.toLowerCase();
  const noSpace = lower.replace(/\s+/g, '');
  return keywords.some((kw) => {
    const k = kw.toLowerCase();
    return lower.includes(k) || noSpace.includes(k.replace(/\s+/g, ''));
  });
}

function needsWeather(message) {
  if (!KMA_API_KEY || !message) return false;
  return matchesKeywords(message, WEATHER_KEYWORDS);
}

function getKmaBaseDateTime() {
  let t = Date.now() + 9 * 60 * 60 * 1000;
  if (new Date(t).getUTCMinutes() < 40) t -= 60 * 60 * 1000;
  const base = new Date(t);
  const y = base.getUTCFullYear();
  const m = String(base.getUTCMonth() + 1).padStart(2, '0');
  const d = String(base.getUTCDate()).padStart(2, '0');
  const h = String(base.getUTCHours()).padStart(2, '0');
  return { base_date: `${y}${m}${d}`, base_time: `${h}00` };
}

let weatherCache = { text: null, fetchedAt: 0 };
const WEATHER_CACHE_MS = 10 * 60 * 1000;

async function getWeather() {
  if (weatherCache.text && Date.now() - weatherCache.fetchedAt < WEATHER_CACHE_MS) {
    return weatherCache.text;
  }
  try {
    const { base_date, base_time } = getKmaBaseDateTime();
    const url = `https://apis.data.go.kr/1360000/VilageFcstInfoService_2.0/getUltraSrtNcst?serviceKey=${KMA_API_KEY}&pageNo=1&numOfRows=10&dataType=JSON&base_date=${base_date}&base_time=${base_time}&nx=${KMA_NX}&ny=${KMA_NY}`;
    const res = await fetch(url, { signal: AbortSignal.timeout(6500) });
    if (!res.ok) return weatherCache.text || null;
    const data = await res.json();
    const items = data.response?.body?.items?.item;
    if (!items) return weatherCache.text || null;
    const val = (cat) => items.find((i) => i.category === cat)?.obsrValue;
    const temp = val('T1H');
    const humidity = val('REH');
    const rain1h = val('RN1');
    const desc = PTY_MAP[val('PTY')] || '맑음';
    const text = `현재 안산시(중소벤처기업연수원 인근) 기상청 실시간 관측 날씨: ${desc}, 기온 ${temp}°C, 습도 ${humidity}%${rain1h && rain1h !== '0' ? `, 1시간 강수량 ${rain1h}mm` : ''}. 이 실제 데이터를 바탕으로 답변하세요.`;
    weatherCache = { text, fetchedAt: Date.now() };
    return text;
  } catch {
    return weatherCache.text || null;
  }
}

const RESTAURANT_KEYWORDS = ['맛집', '식당', '밥집', '뭐먹', '뭘먹', '먹을만한', '맛있는', '회식', '먹거리', '술집', '카페추천', '카페 추천', '카페어디', '카페 어디'];

function needsRestaurant(message) {
  if (!message) return false;
  return matchesKeywords(message, RESTAURANT_KEYWORDS);
}

const RESTAURANT_INFO = `안산 지역 맛집 추천 목록 (연수생 지인추천 · 블루리본 기준, 역/지역별 정리). 이 데이터에서 질문 의도(위치, 메뉴 종류 등)에 맞는 곳을 몇 곳만 추려서 자연스럽게 추천하세요. 목록을 통째로 나열하지 마세요.

일식: 니지스시(고잔~중앙 문화광장, 바테이블), 키무스시(중앙역, 바테이블), 스시일기(중앙역 로데오), 오이시초밥(선부역), 에비수(초밥)
돈까스: 송호성돈카츠(중앙역 로데오), 카츠오모이(중앙역 로데오, 바테이블), 여우카츠(신안산대), 돈카츠석(고잔역/고잔~중앙)
양식: 라쪼, 포크너, 투피안드피터, 파스타리안(중앙역), 볼로냐식당(바테이블), 그남자의이태리식당(중앙역)
중식당: 오복당, 홍푸, 북경(안산시청), 란주짬뽕(고잔~중앙), 101돌판짜장(신안산대), 화련(안산시청) — 모두 고잔~중앙(문화광장) 권역
한식/고기: 사계절참맛, 경복궁 안산(안산시청), 진대감(전골), 조선갈비(선부역), 미락식당(중앙역 로데오), 원조 게장정식(다문화거리)
탕/찌개: 별망시래기(감자탕, 호수마을), 신강남동태찜탕·수지동태탕(선부역), 남기남부대찌개, 복덕집(부대찌개, 고잔역), 우사미(불고기·갈비탕, 호수마을), 은평감자탕(중앙역)
면류: 이조칼국수(선부역), 로얄냉면집(라성호텔), 화정리막국수(물왕저수지), 해주옥(전골·칼국수)
기타: 카레스프 호사식탁, 부페 호텔스퀘어 안산, 인디아팰리스(인도, 중앙역 로데오), 수라삼계탕(중앙역), 군산복집(복어, 시우역), 킹스턴브릿지(햄버거, 버스터미널), 포터블(카페, 고잔~중앙), 퍼멘트브레드(베이커리, 갈대습지), 메종드케이크

※ 이 외에도 안산시청 인증 맛집 150여 곳 데이터가 있으니, 사용자가 "더 알려줘" 또는 특정 메뉴/지역을 더 구체적으로 물으면 "안산시 인증 맛집 목록도 있으니 원하시는 메뉴나 지역을 말씀해 주시면 더 찾아드릴게요"라고 안내하세요.`;

function buildUserMessage(message, image) {
  if (!image?.data) {
    return { role: 'user', content: message };
  }

  return {
    role: 'user',
    content: [
      {
        type: 'image',
        source: {
          type: 'base64',
          media_type: image.media_type || 'image/jpeg',
          data: image.data
        }
      },
      { type: 'text', text: message }
    ]
  };
}

const json400 = (status, error) => new Response(JSON.stringify({ error }), { status, headers: { 'Content-Type': 'application/json' } });

export default async function handler(req) {
  if (req.method !== 'POST') {
    return new Response('Method not allowed', { status: 405 });
  }

  const blocked = await guard(req, 'chat', 60, 60);
  if (blocked) return blocked;

  if (!API_KEY) {
    return new Response(JSON.stringify({ error: 'API 키가 설정되지 않았습니다.' }), {
      status: 500,
      headers: { 'Content-Type': 'application/json' }
    });
  }

  try {
    // 요청 크기 제한과 입력값 검증 (이미지가 없으면 100KB, 있으면 약 7MB까지)
    const raw = await req.text();
    if (raw.length > 7_000_000) return json400(413, '요청이 너무 큽니다.');
    let body;
    try { body = JSON.parse(raw); } catch { return json400(400, '잘못된 요청입니다.'); }
    let { message, history, simple, image } = body || {};
    if (!image?.data && raw.length > 100_000) return json400(413, '요청이 너무 큽니다.');
    if (message != null && (typeof message !== 'string' || message.length > 2000)) return json400(400, '질문은 2000자 이내로 입력해 주세요.');
    if (image) {
      const okType = ['image/jpeg', 'image/png', 'image/webp', 'image/gif'].includes(image.media_type);
      if (typeof image.data !== 'string' || !okType || image.data.length > 6_500_000) return json400(400, '지원하지 않는 이미지입니다.');
    }
    history = Array.isArray(history)
      ? history.slice(-20).filter((h) => h && (h.role === 'user' || h.role === 'assistant') && typeof h.content === 'string').map((h) => ({ role: h.role, content: h.content.slice(0, 2000) }))
      : [];
    simple = simple === true;

    if (!message && !image?.data) {
      return new Response(JSON.stringify({ error: 'message가 비어 있습니다.' }), {
        status: 400,
        headers: { 'Content-Type': 'application/json' }
      });
    }

    const messages = [
      ...(history || []),
      buildUserMessage(message, image)
    ];

    let systemPrompt = image?.data ? VISION_PROMPT : SYSTEM_PROMPT;
    let workflowCategory = '';
    const t0 = Date.now();
    const clsUsage = { in: 0, out: 0 };
    let clsSource = '';

    let categoriesUsed = null;
    let foreignFull = false; // 외국어 질문이 '범위 밖'으로 분류됐을 때: 전체 지식 + 추측 방지 규칙으로 한 번 확인
    const extraSources = [];
    const special = needsWeather(message) || needsRestaurant(message);

    const abl = ablation();
    const useWorkflow = abl ? abl === 'C' || abl === 'D' || abl === 'I' : WORKFLOW_ENABLED;
    if (useWorkflow && !simple && !image?.data && message) {
      let categories = await classifyQuestion(message, history, clsUsage);
      if (categories) clsSource = 'llm';
      else { categories = keywordClassify(message); clsSource = categories ? 'keyword' : 'full'; }

      if (categories && categories.includes('범위 밖')) {
        // 분류가 틀렸을 수 있으니 키워드로 한 번 더 확인하고, 인사·날씨·맛집처럼 따로 처리되는 질문은 통과시킨다.
        const alt = keywordClassify(message);
        if (alt) { categories = alt; clsSource = 'keyword'; }
        else if (special || SMALLTALK.test(message)) categories = ['범위 밖'];
        // 키워드 재확인은 한국어 단어로만 동작하므로, 한글이 거의 없는 외국어 질문은 바로 거절하지 않고
        // 전체 지식 + 추측 방지 규칙 경로로 보낸다(정보가 없으면 그 경로에서 표준 안내로 끝남).
        else if (abl === 'I' && evalRag()) { /* 혼합(평가 전용): 바로 거절하지 않고 기본 정보 + 검색 문단으로 한 번 답하게 한다 */ }
        else if ((message.match(/[가-힣]/g) || []).length < 2) { categories = null; clsSource = 'full'; foreignFull = true; systemPrompt += `\n${TEMPLATE_RULES}`; }
        else {
          // 근거 부족: 모델을 호출하지 않고 표준 안내문 + 담당자 연락처로 답한다.
          await track(['chat', 'chat:범위 밖', 'refusal', 'refusal:out_of_scope', 'cls:' + clsSource, ['tok_in:refusal', clsUsage.in], ['tok_out:refusal', clsUsage.out]]);
          await logUnresolved(message, '범위 밖', 'out_of_scope');
          return new Response(refusalStream(detectLang(message)), {
            headers: { 'Content-Type': 'text/event-stream', 'Cache-Control': 'no-cache', 'X-Accel-Buffering': 'no', 'X-Workflow-Category': encodeURIComponent('범위 밖'), 'X-Answer-Mode': 'refusal', 'X-Classify-Source': clsSource }
          });
        }
      }
      if (categories) {
        const extra = abl === 'I' && evalRag() ? evalRag()(message, PROMPT_PARTS, [...workflowTitles(categories)]) : '';
        systemPrompt = buildWorkflowPrompt(categories, message, extra);
        workflowCategory = categories.join(',');
        categoriesUsed = categories;
      }
    }

    if ((abl === 'A' || abl === 'B') && !simple && !image?.data && message) {
      const ev = courseEvidence(message); // 분기형과 같은 과정 데이터·검색 방식(분류 없이 매번 적용)
      if (ev) systemPrompt += `\n\n${ev}`;
      if (abl === 'B') systemPrompt += `\n${TEMPLATE_RULES}`;
    }

    const ragAbl = Object.prototype.hasOwnProperty.call(RAG_ABL, abl) && evalRag() && !simple && !image?.data && message;
    if (ragAbl) {
      // 분기형과 같은 틀(머리말·기본 정보·답변 규칙·추측 방지)에서 근거 고르는 방법만 바꾼다. 과정 근거는 A·B처럼 매번 붙인다.
      systemPrompt = `${PROMPT_PARTS.head}\n\n## 주요 안내 정보\n\n${evalRag()(message, PROMPT_PARTS)}\n\n${PROMPT_PARTS.rules}\n${TEMPLATE_RULES}`;
      const ev = courseEvidence(message);
      if (ev) systemPrompt += `\n\n${ev}`;
    }

    if (needsWeather(message)) {
      const weatherInfo = await getWeather();
      if (weatherInfo) { systemPrompt += `\n\n${weatherInfo}`; extraSources.push({ k: '실시간', n: '기상청 단기예보' }); }
    }

    if (needsRestaurant(message)) {
      systemPrompt += `\n\n${RESTAURANT_INFO}`;
      extraSources.push({ k: '안내', n: '안산 지역 맛집 목록(연수생 추천 기준)' });
    }

    if (!image?.data) systemPrompt += langRule(detectLang(message));

    const upstream = await fetch('https://api.anthropic.com/v1/messages', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'x-api-key': API_KEY,
        'anthropic-version': '2023-06-01'
      },
      body: JSON.stringify({
        model: MODEL,
        max_tokens: simple ? 300 : 768,
        stream: true,
        system: systemPrompt,
        messages
      })
    });

    if (!upstream.ok) {
      await track(['err:chat', 'err:upstream']);
      let errMsg = '오류가 발생했습니다.';
      try {
        const err = await upstream.json();
        errMsg = err.error?.message || err.message || errMsg;
      } catch {
        // keep default message
      }

      return new Response(JSON.stringify({ error: errMsg }), {
        status: 500,
        headers: { 'Content-Type': 'application/json' }
      });
    }

    if (!simple) {
      const fields = ['chat'];
      if (clsSource) fields.push('cls:' + clsSource);
      if (image?.data) fields.push('chat:이미지');
      else if (workflowCategory) workflowCategory.split(',').forEach((c) => fields.push('chat:' + c));
      await track(fields);
    }

    // 응답 스트림을 그대로 흘려보내면서 토큰 사용량과 응답시간을 집계한다.
    const mode = image?.data ? 'image' : workflowCategory ? 'branch' : 'full';
    const lang = detectLang(message);
    // 워크플로우 답변은 모델이 "[[근거없음]]" 만 출력하면 표준 안내문으로 바꿔 보낸다. (맨 앞 몇 글자만 확인하고 나머지는 그대로 통과)
    const checkMarker = !!workflowCategory || abl === 'B' || foreignFull || !!ragAbl;
    const noRetry = abl === 'B' || abl === 'C' || foreignFull || (!!ragAbl && !RAG_ABL[abl]); // foreignFull은 이미 전체 지식이라 재확인 불필요
    let tokIn = clsUsage.in, tokOut = clsUsage.out, buf = '', text = '';
    let decided = !checkMarker, refused = false, retried = false, rescued = false;
    const held = [];
    const dec = new TextDecoder();
    const meter = new TransformStream({
      async transform(chunk, ctrl) {
        buf += dec.decode(chunk, { stream: true });
        let i;
        while ((i = buf.indexOf('\n')) >= 0) {
          const line = buf.slice(0, i); buf = buf.slice(i + 1);
          if (!line.startsWith('data:')) continue;
          try {
            const j = JSON.parse(line.slice(5));
            if (j.type === 'message_start') tokIn += j.message?.usage?.input_tokens || 0;
            if (j.type === 'message_delta') tokOut += j.usage?.output_tokens || 0;
            if (!decided && j.type === 'content_block_delta' && j.delta?.text) text += j.delta.text;
          } catch { /* 무시 */ }
        }
        if (decided) { if (!refused) ctrl.enqueue(chunk); return; }
        held.push(chunk);
        const t = text.trim();
        const st = markerState(t);
        if (st === 'answer') {
          decided = true; held.forEach((c) => ctrl.enqueue(c)); held.length = 0;       // 일반 답변
        } else if (st === 'marker') {
          decided = true; held.length = 0;
          // 분류가 일부 근거만 골라 줬을 수 있으니, 거절하기 전에 전체 지식으로 한 번 더 확인한다.
          const again = noRetry ? { text: '', in: 0, out: 0 } : await retryWithFullKnowledge(messages, clsUsage, lang);
          retried = !noRetry;
          tokIn += again.in; tokOut += again.out;
          if (again.text) {
            rescued = true;
            ctrl.enqueue(sse({ type: 'content_block_delta', delta: { text: again.text } }));
            ctrl.enqueue(sse({ type: 'message_stop' }));
          } else {
            refused = true;
            ctrl.enqueue(sse({ type: 'wssup_meta', mode: 'refusal' }));
            ctrl.enqueue(sse({ type: 'content_block_delta', delta: { text: STANDARD_MSG[lang] || STANDARD_MSG.ko } }));
            ctrl.enqueue(sse({ type: 'message_stop' }));
          }
        }
      },
      async flush(ctrl) {
        if (!decided) { held.forEach((c) => ctrl.enqueue(c)); held.length = 0; }
        if (simple) return;
        // 화면의 'AI 처리정보' 패널용: 실제 시스템 처리 결과만 보낸다(프롬프트·모델 사고과정·키는 보내지 않음).
        ctrl.enqueue(sse({ type: 'wssup_trace', route: mode, retried, rescued, refused, serverMs: Date.now() - t0 }));
        const fields = [[`tok_in:${mode}`, tokIn], [`tok_out:${mode}`, tokOut], [`lat_ms:${mode}`, Date.now() - t0], [`lat_n:${mode}`, 1]];
        if (retried) fields.push('retry:full');
        if (rescued) fields.push('retry:rescued');
        if (refused) fields.push('refusal', 'refusal:no_evidence');
        await track(fields);
        if (refused) await logUnresolved(message, categoriesUsed ? categoriesUsed[0] : '', 'no_evidence');
      }
    });

    const sources = [...(categoriesUsed ? sourcesFor(categoriesUsed, message) : []), ...extraSources];
    const headers = {
      'Content-Type': 'text/event-stream',
      'Cache-Control': 'no-cache',
      'X-Accel-Buffering': 'no',
      'X-Workflow-Category': workflowCategory ? encodeURIComponent(workflowCategory) : 'full'
    };
    if (clsSource) headers['X-Classify-Source'] = clsSource;
    if (!simple && !image?.data) headers['X-Sources'] = encodeURIComponent(JSON.stringify(sources));

    return new Response(upstream.body.pipeThrough(meter), { headers });
  } catch {
    await track(['err:chat', 'err:server']);
    return new Response(JSON.stringify({ error: '서버 오류가 발생했습니다.' }), {
      status: 500,
      headers: { 'Content-Type': 'application/json' }
    });
  }
}
