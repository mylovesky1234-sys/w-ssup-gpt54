# 결과보고서 HWPX 손질 도구

한글 결과보고서(HWPX)를 다듬는 스크립트예요. **hwp/hwpx·PDF 파일은 개인정보 때문에 저장소에 올리지 않아요.**

- `hwpx_edit.py` : 원본 HWPX(압축 푼 폴더)를 받아 문구 수정, 그림·표 추가, 회사 표 스타일, 쪽번호, 어절 단위 줄 나눔 적용
- `wmodel_snip.py` : 맑은 고딕 글자 폭(한글 PDF에서 실측)과 줄 수 계산
- `sim.py` : 쪽 나눔 예측기
- `rezip.py` : 폴더를 HWPX로 다시 묶기
- `pdf_lines.py` : 한글에서 뽑은 PDF의 줄 위치 추출
- `g8_mk.py` : 그림 4(사람 검수 2인 vs 자동 채점) 그래프(발표용)
- `make_report_graphs.py` : 보고서용 그래프. 원래 그래프 스크립트(`05_평가_스크립트/scripts/make-final-graphs.py`, 원자료에서 값을 읽음)를 그대로 쓰고 모양만 바꿈(회색=비교 대상, 주황=W-SSUP, 큰 제목·긴 설명 제거, 글씨 키움, 비율 유지). Noto Sans KR 글꼴 폴더가 필요해요.

실행 예 (압축 푼 원본 폴더 `in/x`):
```
SYSW=40000 SHOT=1.0 GSCALE=0.95 python3 -I hwpx_edit.py in/x out/x <그림폴더> <08_발표용_그래프> <G8 png>
python3 -I sim.py out/x
python3 -I rezip.py in/report.hwpx out/x "26-2.WE-AX_결과보고서_박성수.hwpx"
```
