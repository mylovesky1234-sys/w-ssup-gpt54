# W-SSUP 성능평가 실행 가이드 (내 PC, PowerShell)

> 이 평가는 **현재 저장소의 소스코드 그대로**(api/chat.js, pick-engine.js, courses-2026.js, index.html 규칙)를 실행해서 측정합니다. 논문 실험 결과는 쓰지 않아요.
> API 키는 채팅·코드·깃에 적지 말고 **내 PC 터미널에서만** 지정하세요.
> 실행하지 않은 항목은 보고서에 숫자 없이 "미실행"으로 나옵니다.

## 0. 준비 (한 번만)
```powershell
cd 원하는폴더
git clone https://github.com/mylovesky1234-sys/w-ssup-gpt54.git w-ssup-eval
cd w-ssup-eval
# 이미 받아 둔 폴더가 있으면: git checkout master ; git pull
```

**API 키는 한 번만 설정**: 프로젝트 폴더에 `.env` 파일을 만들고 한 줄 적어 두면 모든 평가 스크립트가 자동으로 읽어요(`.env` 는 git에 올라가지 않아요).
```powershell
Copy-Item .env.example .env
notepad .env      # ANTHROPIC_API_KEY=sk-ant-... 로 고치고 저장
```

## 1. TALK — 100문항 (분기형 vs 지식 전체 주입)
```powershell
node scripts/eval-talk.mjs
```
- 측정: 최종 답변 정확도, **질문 유형 분류 정확도**, 평균/p90 응답시간, 입력·출력 토큰, API 비용, 정확도 차이·토큰/비용 절감률, McNemar 검정
- 문항: `data/eval/talk-questions.json` (T01~T42 = 이전 개선에 쓰인 dev, **T43~T100 = 새로 만든 holdout**)
- 예상: 약 10~15분 · 비용 대략 $1~2 (Claude Haiku 4.5 단가 기준 추정)
- 결과: `data/eval/talk-results.json`

## 2. PICK — 가상 학습자 50명 (Random / R1 / R2)
```powershell
# (1) 정답 만들기: 추천 코드와 무관한 판정자가 과정명만 보고 적합 과정을 3번 골라 다수결
node scripts/pick-label.mjs
# (2) (권장) data/eval/pick/truth-review.csv 를 엑셀로 열어 keep 열(Y/N)을 검토·수정 후 저장
# (3) 평가 (API 키 불필요, 몇 초)
node scripts/eval-pick-truth.mjs            # 검수 안 했을 때
node scripts/eval-pick-truth.mjs --reviewed # keep 열을 사람이 검수했을 때
```
- 프로필: `data/eval/pick/profiles.json` (업종·직무·연차·교육요구·수강이력)
- 측정: HitRate@5, Precision@5, Recall@5 (95% 부트스트랩 신뢰구간), 무작위 대비 배수, 직무별 결과
- (1)의 예상: 판정 150회, 약 20~40분 · 비용 대략 $8~12 (Claude Opus 5.5 단가 기준 추정). 비용을 줄이려면 `--runs 1` (다수결 없이 1회)
- 결과: `data/eval/pick/truth.json`, `truth-review.csv`, `data/eval/pick-truth-results.json`

## 3. VIEW — 사진 60장 내외 (6개 유형 × 10장)
1. `data/eval/view/README.md` 대로 사진과 `labels.csv` 준비 (정답은 사람이 직접)
2. 실행
```powershell
node scripts/eval-view.mjs
```
- 측정: 전체 정확도, 유형별 정확도(재현율)·정밀도·F1, 혼동행렬, 평균/p90 분석시간, 1장당 비용
- 운영 화면과 같은 프롬프트와 유형 자동선택 규칙으로 채점해요.
- 예상: 60장 약 3~5분 · 비용 $0.5 미만(추정)
- 결과: `data/eval/view-results.json`

## 4. 보고서·발표용 요약 만들기
```powershell
node scripts/eval-report.mjs
start data/eval/report.html
```
- `report.html`: 실험환경·평가방법·데이터 수·알고리즘 비교표·그래프·혼동행렬·한계 (브라우저로 열어 캡처 → PPT/포스터)
- `data/eval/poster-summary.md`: 포스터·발표에 넣을 핵심 수치 문장 (실측 파일에서 자동 생성)
- **poster-summary.md 내용을 채팅에 붙여 주시면** 포스터 문구·슬라이드로 정리해 드려요.

## 해석 시 주의
- 모의 실행(`EVAL_MOCK=1`) 결과는 실측이 아니며 보고서에 반영되지 않아요.
- TALK 채점은 정답 키워드 포함 여부 자동 채점이라, 답이 맞아도 표현이 다르면 오답이 될 수 있어요. 오답 목록을 꼭 눈으로 확인하세요.
- PICK은 가상 학습자 실험이에요. 실제 이용자 만족도는 운영 중 👍/👎 기록으로 따로 봐야 해요.
