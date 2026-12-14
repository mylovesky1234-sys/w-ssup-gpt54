// 서버 전반에서 쓰는 허용 목록(화이트리스트). 클라이언트가 보낸 값은 반드시 여기에 있는 것만 저장한다.
export const INDUSTRIES = ['제조업', 'IT·소프트웨어', '유통·물류', '서비스업', '건설·부동산', '바이오·헬스케어', '식품·외식', '금융·핀테크', '기타'];
export const JOB_TAGS = [
  '경영·전략', '영업·마케팅', 'HR·교육', '회계·재무', '연구·개발(R&D)', '생산·품질', 'IT·소프트웨어',
  '계층·리더십', '설비·자동화', '스마트공장·제조AI', '안전·환경', '구매·물류', '전기·전자', '기계·금형'
];
export const QUESTION_CATEGORIES = ['신청·취소', '결제·환불', '고용보험 환급', '출석·수료', '회원·기업정보', '이러닝', '교통', '숙박·생활', '과정·일정', '연락처', '범위 밖'];
// 피드백이 붙는 답변의 출처 구분: 카드(즉답), PICK(추천), full(지식 전체), image(VIEW)
export const FEEDBACK_SOURCES = [...QUESTION_CATEGORIES, 'card', 'pick', 'full', 'image', 'refusal'];
export const FEEDBACK_REASONS = ['부정확함', '오래된 정보', '질문과 무관', '너무 길거나 어려움', '기타'];
