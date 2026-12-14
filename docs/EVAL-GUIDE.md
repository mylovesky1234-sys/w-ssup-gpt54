# W-SSUP 성능 평가 실행 가이드 (내 PC에서)

> 이 컨테이너에서는 Anthropic API에 접속할 수 없어서, **AI 답변의 실제 정확도·응답시간·토큰·비용**은 내 PC에서 아래 순서로 측정합니다.
> API 키는 채팅·코드·깃에 적지 말고 **내 PC 터미널에서만** 지정하세요.

## 0. 준비 (한 번만)
1. Node.js 18 이상 설치 (https://nodejs.org)
2. 저장소 받기: `git clone https://github.com/mylovesky1234-sys/w-ssup-gpt54.git` → `cd w-ssup-gpt54` → `git checkout dev/advanced`

## 1. TALK 평가 (분기형 vs 지식 전체 주입)
```
# Windows PowerShell
$env:ANTHROPIC_API_KEY="여기에_내_키"
node scripts/eval-talk.mjs
# 문항 42개 × 2방식, 약 5~10분, 비용은 대략 수십 원 수준(Haiku 4.5)
```
- 결과: `data/eval/talk-results.json` (정확도·95% 신뢰구간·응답시간·토큰·비용·실패 문항)
- 문항 파일: `data/eval/talk-questions.json` — **현재는 초안**입니다. 담당자와 함께 문항/정답 키워드를 검수하고, 실제 연수생이 자주 묻는 질문으로 바꾸거나 추가하세요. (정답은 알고리즘이 아니라 연수원 안내 사실 기준으로 적어야 객관적이에요)
- 반복 측정: `--repeat 3` (같은 문항 3회, 응답시간 편차 확인)

## 2. VIEW 사진 평가
1. `data/eval/view/README.md` 안내대로 사진을 넣고 `labels.csv` 작성 (정답은 사람이 직접)
2. `node scripts/eval-view.mjs` → `data/eval/view-results.json`
3. 유형당 5장 이상, 총 30장 이상이면 "참고용" 표시가 사라져요.

## 3. 보고서 만들기
```
node scripts/eval-offline.mjs     # API 없이 계산되는 계층 (이미 결과 포함)
node scripts/eval-regression.mjs  # 테스트 통과 현황 (Playwright 필요)
node scripts/eval-report.mjs      # → data/eval/report.html (브라우저로 열기)
```
`report.html`을 브라우저로 열어 캡처하면 PPT/포스터에 바로 쓸 수 있어요.

## 해석 시 주의
- 결과가 없는 항목은 보고서에 숫자 없이 "미실행"으로 나옵니다.
- PICK의 가상 학습자 실험은 **참고용**입니다. 실제 추천 성능은 운영 중 👍/👎 평가로 확인하세요.
- 모의(mock) 실행(`EVAL_MOCK=1`)의 결과는 실측이 아니며 보고서에 반영되지 않습니다.
