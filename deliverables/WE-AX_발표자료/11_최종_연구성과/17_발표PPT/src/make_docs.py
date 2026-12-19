# -*- coding: utf-8 -*-
"""발표 PPT 부속 산출물 생성: 대본(md) · 디자이너 원고(docx) · 핵심메시지/디자인요청(md) · 수치검증표(md).
실행: python3 make_docs.py  (build_ppt.py 실행 후)"""
import csv, os, re
from pptx import Presentation
from docx import Document
from docx.shared import Pt, RGBColor, Mm
from docx.oxml.ns import qn

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
G = os.path.join(ROOT, '..', '08_발표용_그래프')
PPTX = os.path.join(ROOT, 'W-SSUP_WE-AX_본선발표.pptx')
prs = Presentation(PPTX)

def est(body):
    syl = len(re.findall(r'[가-힣]', body)) + len(re.findall(r'[A-Za-z]', body)) * 0.5 + len(re.findall(r'[0-9]', body)) * 1.2
    return syl / 5.5

NOTES = []
for s in prs.slides:
    t = s.notes_slide.notes_text_frame.text
    head, body = t.split('\n', 1)
    NOTES.append((int(re.search(r'\d+', head).group()), body, est(body)))

SPEC = [
    dict(title='고객의 목소리에서 시작된 AX (표지)', kicker='표지',
         purpose='연구 주제와 차별화된 출발점(현장 실무자의 문제의식) 제시',
         message='현장 실무자가 연수생의 반복 불편을 해결하려고 시작한 연구 — W-SSUP',
         graph='없음', photo='실제 서비스 휴대폰 화면 3장(TALK·PICK·VIEW, 최종 배포 버전) 겹쳐 배치 · 공식 로고 2종(인하대 인공지능융합연구센터·혁신대학원 / 인하대 앵커사업본부)',
         numbers='없음(수치 배제)',
         design='네이비 배경, 연구 제목 「W-SSUP」 골드 강조, 슬로건 바(골드 세로선). 화면 목업은 자유롭게 재구성 가능하나 실제 화면만 사용.'),
    dict(title='현장 문제와 연구목표', kicker='PROBLEM & GOAL',
         purpose='연구 필요성 · 목표의 혁신성 · 산학협력 제시',
         message='현장의 세 가지 불편(TALK·PICK·VIEW)을 1:1로 해결 — 선행연구를 실제 운영 서비스로 확장',
         graph='AS-IS → TO-BE 3행 구조, 연구목표 3단 흐름(선행 석사논문 → W-SSUP 운영 서비스 → 비교실험·고도화), 산학협력 4단계 흐름',
         photo='없음',
         numbers='약 3만 명(연간 이용, 연수원 내부 자료) · 493건(석사논문 문의 이력) · 223개(2026 연간과정) · 지도교수 정기 연구지도 6회',
         design='현장 문제와 해결방안의 1:1 연결이 한눈에 보이게. 박스 수를 줄이고 색상(TALK 파랑·PICK 보라·VIEW 초록)으로 구분.'),
    dict(title='시스템 설계 및 핵심 기술', kicker='SYSTEM & ALGORITHM',
         purpose='기술적 전문성과 연구개발 내용 제시',
         message='세 서비스가 하나의 AI 계층과 데이터를 공유 — 핵심은 분기형 질의응답(조건부 재확인)과 R3 하이브리드 추천',
         graph='상단: 4계층 아키텍처(사용자 → 서비스 → AI 처리·추천 알고리즘 → 데이터·운영관리). 하단: TALK 분기형 흐름도(판단 마름모 · 근거 부족 시 1회 재확인 · 범위 밖/그래도 없음 → 문의처 안내), PICK 병렬 3점수 → Σ → 상위 5개, VIEW 2개 흐름',
         photo='없음',
         numbers='안내 지식 11개 분야 · 교육과정 223개 · 직무 태그 14종 · 건물 8곳 · S = 0.3·S_tag + 0.2·S_hist + 0.5·S_text',
         design='흐름도의 분기 구조(충분/부족/찾음/그래도 없음)는 그대로 유지. API 목록·개발환경 나열 금지. LLM 호출 단계는 진한 색으로 구분.'),
    dict(title='실험으로 발견하고 개선하다', kicker='EXPERIMENT → IMPROVEMENT',
         purpose='연구내용의 완성도와 공학적 문제해결 역량 입증(가장 중요한 슬라이드)',
         message='측정 → 부작용 발견 → 알고리즘 개선 → 재검증. 비용은 절반, 정확도는 유지',
         graph='좌: TALK A~D 표 + 개선 흐름(분기형 선별 → 비용 감소 → 거절 증가 발견 → 조건부 재확인 → 정확도 회복) + 핵심 수치 4개. 우: PICK NDCG@5 막대(기존 방식 회색, R3 보라, 선=95% CI) + 구성요소 제거 실험',
         photo='없음',
         numbers='비용 −50.5% · 범위 밖 62.5→100% · 응답 3.03→1.97초 · 재확인 효과 +5.9%p(유의) · A→D 정확도 차이 유의하지 않음 / NDCG@5 R3 74.4% · R1 대비 +26.5%p(유의) · BM25 대비 +4.9%p(유의차 없음) · 텍스트 제거 −13.8%p(유의) · 태그 −2.0%p · 이력 +1.5%p(유의차 없음)',
         design='막대그래프·핵심 수치 중심. 유의하지 않은 결과 문구(각주)는 삭제 금지. NDCG@5를 "정확도"로 표기 금지. 그래프를 더 추가하지 말 것.'),
    dict(title='실제 서비스 구현 및 검증', kicker='IMPLEMENTATION & VERIFICATION',
         purpose='실제 서비스 구현 수준과 검증의 신뢰성 제시',
         message='실제 배포 화면 + 오류를 실험으로 찾아 고치는 검증 체계',
         graph='휴대폰 화면 4장(TALK 답변·출처 → PICK 추천 근거·점수 → VIEW 지도 길찾기 → VIEW 사진 불편신고) + 다국어 오류 개선 사례(일본어) + 검증 수치 6개',
         photo='실제 배포 버전 휴대폰 화면 4장(assets/screen_*_crop.png). 가상·임의 생성 화면 금지',
         numbers='6개 언어 · 다국어 최종 정답률 95~100%(6개 언어 병렬, 20문항×3회) · 일본어 88.3→95.0%, 범위 밖 73.3→100%(같은 문항 재측정) · VIEW 30/31 · 회귀 98/98 · 휴대폰 화면 60/60 · 자동·사람 채점 일치 93.5%(77개 답변, 1인)',
         design='화면 가독성 우선(목업 테두리 최소). 다국어 수치는 "6개 언어 병렬 평가" 한 실험의 값만 사용 — 포스터의 "독립 24문항 50.0→93.9%"와 섞지 말 것.'),
    dict(title='연구실을 넘어 실제 현장으로', kicker='FIELD APPLICATION & EXPANSION',
         purpose='산업현장 적용성과, 확산 가능성, 최종 메시지 전달',
         message='AI를 활용하기 위해 문제를 찾은 것이 아니라, 실제 현장의 문제를 해결하기 위해 AI를 활용했습니다.',
         graph='현장 사례 3개 카드 + 확산(데이터 교체 → 다른 교육기관) + 한계·향후 + 맺음말·QR',
         photo='CASE01 외부계단 단차부 도색 전/후 실제 사진(배치 완료) · CASE02 안내로봇 전체 모습 실제 사진(배치 완료) · CASE03 AI 업무자동화 연수 현장 실제 사진(배치 완료) · (선택) 위험신고 캠페인 포스터',
         numbers='위험요인 11건 발굴 → 11건 개선(온·오프라인 캠페인 전체 성과) · 6회 운영 · 56명 수료(과정 전체 실적, W-SSUP 이용자 수 아님)',
         design='세 사례 균형 배치. 범위 문구(※)는 삭제 금지. 확산은 "설계상 확장 가능성"으로만 표현. QR은 인식 가능한 크기(최소 18mm) 유지.'),
]

# ── 1) 대본
tot = sum(e for _, _, e in NOTES)
L = ['# W-SSUP 2026 WE-AX CHALLENGE 본선 발표 대본 (5분)', '',
     f'- 예상 발화 시간: 약 {int(tot//60)}분 {int(tot%60)}초(분당 330음절 기준) + 슬라이드 전환·호흡 ≈ 4분 40~50초',
     '- 슬라이드 노트(PPTX)에도 같은 대본이 들어 있습니다.', '']
for i, ((sec, body, e), sp) in enumerate(zip(NOTES, SPEC), 1):
    L += [f'## {i}. {sp["title"]}  —  목표 {sec}초 / 예상 {e:.0f}초', '', body.replace('\n', '\n\n'), '']
open(os.path.join(ROOT, 'W-SSUP_본선발표_대본.md'), 'w', encoding='utf-8').write('\n'.join(L))

# ── 2) 슬라이드별 핵심 메시지·디자인 요청(md)
L = ['# 슬라이드별 핵심 메시지 및 디자인 요청사항', '',
     '공통: 16:9 · 네이비/화이트 기본 · TALK 파랑(#2F6BFF) · PICK 보라(#8B3DFF) · VIEW 초록(#12A150) · 강조 골드(#FFC94A) · 글꼴 Pretendard(OFL)',
     '제목 30pt 이상 · 본문 18~24pt · 그래프·표 14~20pt · 핵심 수치 30pt 이상 · A0 포스터와 같은 색·수치 · 모든 요소는 편집 가능한 도형/텍스트', '',
     '**수치·범위 문구(※ 각주 포함)는 변경·삭제하지 말아 주세요.** 레이아웃·박스·여백은 자유롭게 개선해 주세요.', '']
for i, sp in enumerate(SPEC, 1):
    L += [f'## {i}. {sp["title"]}  ({NOTES[i-1][0]}초)', f'- **핵심 메시지**: {sp["message"]}', f'- **목적**: {sp["purpose"]}',
          f'- **그래프·도식**: {sp["graph"]}', f'- **사진·화면**: {sp["photo"]}', f'- **연구 수치**: {sp["numbers"]}', f'- **디자인 요청**: {sp["design"]}', '']
open(os.path.join(ROOT, '슬라이드별_핵심메시지_디자인요청.md'), 'w', encoding='utf-8').write('\n'.join(L))

# ── 3) 디자이너 Word 원고
doc = Document()
st = doc.styles['Normal']; st.font.name = 'Pretendard'; st.font.size = Pt(10.5)
st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Pretendard')
for sec_ in doc.sections: sec_.left_margin = sec_.right_margin = Mm(18); sec_.top_margin = sec_.bottom_margin = Mm(16)
def H(t, lv=1): doc.add_heading(t, lv)
def P(t, b=False, c=None, size=None):
    p = doc.add_paragraph(); r = p.add_run(t); r.bold = b
    if c: r.font.color.rgb = RGBColor.from_string(c)
    if size: r.font.size = Pt(size)
    return p
def table(rows, widths=None):
    t = doc.add_table(rows=len(rows), cols=len(rows[0])); t.style = 'Table Grid'
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            cell = t.cell(i, j); cell.text = str(v)
            for p in cell.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(9.5); r.bold = (i == 0)
    if widths:
        for j, w in enumerate(widths):
            for c in t.columns[j].cells: c.width = Mm(w)
    return t
doc.add_heading('W-SSUP 2026 WE-AX CHALLENGE 본선 발표자료 — 디자이너 상세 원고', 0)
P('발표 5분 · 표지 포함 6장 · 16:9 · 실시간 시연 없음 · 심사위원: 인공지능융합 분야 교수·연구성과 평가위원', b=True)
P('제출 파일: W-SSUP_WE-AX_본선발표.pptx(편집 가능 초안) · PDF · 미리보기 PNG · 원본소스 ZIP(그래프·도식·사진·화면·로고·QR)')
H('공통 디자인 가이드')
for t in ['학술 연구발표 + 기업 기술 IR 스타일, A0 포스터와 같은 색·글꼴·수치',
          '색: 네이비 #14214A · 화이트 · TALK #2F6BFF · PICK #8B3DFF · VIEW #12A150 · 강조 골드 #FFC94A · 경고 #E0245E',
          '글꼴: Pretendard(무료 OFL) — 제목 30pt 이상, 본문 18~24pt, 그래프·표 14~20pt, 핵심 수치 30pt 이상, 각주 10~12pt',
          '슬라이드마다 핵심 메시지 1개 · 박스·테두리 최소화 · 충분한 여백 · 상세 설명은 발표자 노트로',
          '수치와 범위 문구(※ 각주, "유의하지 않음", "과정 전체 실적" 등)는 변경·삭제 금지',
          '가상 화면·임의 생성 이미지·인터넷 사진 사용 금지 — 제공한 실제 화면·현장 사진만 사용',
          '최종본은 편집 가능한 PPTX(텍스트·도형·그래프가 개체 상태)로 납품']:
    doc.add_paragraph(t, style='List Bullet')
for i, (sp, (sec, body, e)) in enumerate(zip(SPEC, NOTES), 1):
    doc.add_page_break()
    H(f'SLIDE {i:02d}. {sp["title"]}  ({sec}초)')
    table([['항목', '내용'], ['제작 목적', sp['purpose']], ['제목', sp['title'] if i > 1 else '「W-SSUP」 개발 — 측정 기반 고도화'],
           ['핵심 메시지', sp['message']], ['그래프·도식', sp['graph']], ['사진·화면 배치', sp['photo']],
           ['연구 수치', sp['numbers']], ['디자인 요청', sp['design']]], widths=[32, 140])
    H('실제 삽입 문구(초안 슬라이드의 텍스트 그대로)', 2)
    slide = prs.slides[i - 1]
    seen = []
    for shp in slide.shapes:
        if shp.has_text_frame and shp.text_frame.text.strip():
            t = shp.text_frame.text.strip().replace('\n', ' / ')
            if t in seen or shp.name in ('바닥글', '쪽번호'): continue
            seen.append(t)
            p = doc.add_paragraph(style='List Bullet'); r = p.add_run(f'[{shp.name}] '); r.font.color.rgb = RGBColor(0x88, 0x88, 0x99); r.font.size = Pt(8.5)
            r2 = p.add_run(t); r2.font.size = Pt(10)
    H('발표 대본(노트)', 2)
    P(body, size=10)
doc.add_page_break()
H('확인 필요 사항 · 수치 검증')
P('별도 파일 "수치검증표_및_확인필요사항.md"를 함께 확인해 주세요. 현장 사진 3종(CASE01~03)은 모두 연구진이 제공한 실제 사진으로 배치했습니다.')
doc.save(os.path.join(ROOT, 'W-SSUP_발표PPT_디자이너원고.docx'))
print('대본·원고·디자인요청 생성 완료. 예상 발화', round(tot), '초')
