# -*- coding: utf-8 -*-
"""W-SSUP 본선 발표 '부록'(질의응답용) 6장 — 업체 발표자료(7장) 디자인 톤에 맞춘 편집 가능한 PPTX.

- 업체 본문과 같은 톤: 옅은 회색 배경, 흰 카드, 파랑 #0C6DF0 강조, 왼쪽 위 제목, 오른쪽 위 큰 숫자, 아래 핵심 문장.
- 수치는 08_발표용_그래프 CSV(포스터와 같은 원자료)와 data/eval 원자료 기준. 새 주장 없음.
- 실행: python3 build_appendix.py → ../W-SSUP_WE-AX_부록_질의응답.pptx
"""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'build_ppt_v4.py'), encoding='utf-8').read()
exec(compile(_src.split('# v4(2026-12-21)')[0].rsplit('# ═', 1)[0], 'build_ppt_v4_helpers', 'exec'))

OUT = os.path.join(ROOT, 'W-SSUP_WE-AX_부록_질의응답.pptx')
B, BLT, GH = '#0C6DF0', '#E8F1FE', '#E4E6EA'
INK, SUB, MUTE, LINE, BG, CARD2 = '#1E1F22', '#5F6672', '#8A909A', '#E6E8EC', '#F6F6F6', '#F3F4F6'
PICK, PICK_LT, VIEW, VIEW_LT, DARK = '#8B3DFF', '#F1E9FF', '#12B76A', '#E5F7EE', '#2B2F36'
N_TOTAL = 6

def frame(no, title_runs, sub):
    box(0, 0, W, H, fill=BG, name='배경')
    text(M, 10, 250, 14, [title_runs], size=28, font=F_XB, color=INK, check=False, name='제목')
    text(M, 24.5, 260, 8, sub, size=14.5, font=F_SEMI, color=SUB, name='부제')
    num = f'{no:02d}'
    text(W - M - 62, 6.5, 62, 6, 'APPENDIX', size=11, font=F_XB, color=MUTE, align='r', check=False, name='부록표시')
    text(W - M - 58, 9.5, 60, 24, num, size=54, font=F_BLK, color=GH, align='r', check=False, name='큰숫자-그림자')
    text(W - M - 62, 8.5, 60, 24, num, size=54, font=F_BLK, color=B, align='r', check=False, name='큰숫자')
    text(W - M - 150, H - 8, 150, 5, f'W-SSUP   생성형 AI 기반 교육·연수 통합지원 서비스    부록 {no}', size=10, color=SUB, align='r', check=False, name='쪽번호')

def wcard(x, y, w, h, name, fill=WHITE):
    return box(x, y, w, h, fill=fill, line=LINE, lw=0.3, r=3, name=name)

def takeaway(runs, name='핵심문장'):
    y = H - 12.5
    shape(MSO_SHAPE.OVAL, M, y + 1.4, 4.6, 4.6, '#C9DDFB', name=name + '-점1')
    shape(MSO_SHAPE.OVAL, M + 3.4, y + 1.4, 4.6, 4.6, B, name=name + '-점2')
    text(M + 10.5, y, 200, 7.5, [runs], size=16, font=F_XB, color=INK, anchor='m', check=False, name=name)

def tag(x, y, label, fill=B, size=12, h=7.5, color=WHITE, name=None):
    w = tw_mm(label, size, F_XB) + 6
    box(x, y, w, h, fill=fill, r=1.8, name=(name or label) + '-배경')
    text(x, y, w, h, label, size=size, font=F_XB, color=color, align='c', anchor='m', check=False, name=name or label)
    return w

def numdot(x, y, n, col=B, d=6):
    shape(MSO_SHAPE.OVAL, x, y, d, d, col, name=f'번호{n}-원')
    text(x, y, d, d, str(n), size=11, font=F_XB, color=WHITE, align='c', anchor='m', check=False, name=f'번호{n}')

def chevron_gap(x, y, name):
    text(x, y, 8, 8, '›', size=24, font=F_XB, color=B, align='c', anchor='m', check=False, name=name)

prs.slides._sldIdLst.clear() if False else None

# ═════════════ 부록 1. 시스템 아키텍처 ═════════════
s = new_slide()
frame(1, [('시스템 ', {}), ('아키텍처', {'color': B})], '실제 배포 버전 기준 · 화면 → 서버 API → AI·데이터')
COLS = [('01', '사용자 화면', '브라우저 · PC·휴대폰 · 6개 언어', [
            ('TALK · PICK · VIEW 웹앱', 'index.html · 음성 입력 · 6개 언어 화면', None),
            ('브라우저 안 추천 계산', 'R1·R2·R3 점수 · 과정 223개 · AI 호출 없음', PICK_LT),
            ('지도 · QR 안내', '카카오맵 · QR 스캔 · 건물 8곳 고정 경로', VIEW_LT),
            ('관리자 대시보드', '미해결 질문 · 신고 상태 · 이용 통계', None)]),
        ('02', '서버 API', 'Vercel Edge Functions', [
            ('/api/chat', 'TALK 답변(스트리밍) · 사진 유형 분류', BLT),
            ('/api/extract', '자연어 요청 → 업종·직무 조건 추출', PICK_LT),
            ('/api/report · feedback · track', '신고 접수 · 답변 평가 · 이용 기록', None),
            ('/api/admin', '관리자 로그인 · 요약 · 신고 관리 · 삭제', None)]),
        ('03', 'AI · 데이터', '서버에서만 호출', [
            ('Claude Haiku 4.5', '분류 · 답변 · 사진 분석 · 조건 추출', 'DARK'),
            ('Upstash Redis', '통계 · 피드백 · 미해결 질문 · 신고', None),
            ('기상청 날씨 API', '날씨 질문 답변', None),
            ('Resend 메일', '신고 담당자 알림 발송', None)])]
AW = 94; AG = (W - 2 * M - 3 * AW) / 2; Y0, CH = 38, 117
for k, (no, ttl, sub_, items) in enumerate(COLS):
    x = M + k * (AW + AG)
    wcard(x, Y0, AW, CH, f'구성{no}-카드')
    cw = tag(x + 5, Y0 + 5, no, size=12.5, h=7.5, name=f'구성{no}-번호')
    text(x + 5 + cw + 3, Y0 + 5, AW - cw - 12, 7.5, ttl, size=16, font=F_XB, color=INK, anchor='m', check=False, name=f'구성{no}-제목')
    text(x + 5, Y0 + 14.5, AW - 10, 6, sub_, size=11.5, font=F_SEMI, color=SUB, check=False, name=f'구성{no}-부제')
    for j, (a_, b_, f_) in enumerate(items):
        yy = Y0 + 23 + j * 23
        dark = f_ == 'DARK'
        box(x + 5, yy, AW - 10, 20.5, fill=DARK if dark else (f_ or CARD2), r=2, name=f'구성{no}-{j+1}-배경')
        text(x + 9, yy + 3, AW - 18, 7, a_, size=fit(a_, AW - 18, 14, F_XB, 11), font=F_XB, color=WHITE if dark else INK, check=False, name=f'구성{no}-{j+1}')
        text(x + 9, yy + 11, AW - 18, 7, b_, size=fit(b_, AW - 18, 11, F_SEMI, 9), font=F_SEMI, color='#C9CED8' if dark else SUB, check=False, name=f'구성{no}-{j+1}-설명')
    if k < 2:
        xa = x + AW
        text(xa, Y0 + 44, AG, 12, ['HTTPS', '스트리밍'] if k == 0 else ['API 키', '서버 보관'], size=10, font=F_XB, color=SUB, align='c', ls=1.1, check=False, name=f'연결{k+1}-설명')
        chevron_gap(xa + AG / 2 - 4, Y0 + 57, f'연결{k+1}')
SY = Y0 + CH + 4
box(M, SY, W - 2 * M, 12, fill=WHITE, line=LINE, lw=0.3, r=2.5, name='안전장치-배경')
text(M + 5, SY, 24, 12, '안전장치', size=13, font=F_XB, color=B, anchor='m', check=False, name='안전장치-라벨')
SAFE = ['API 키는 서버 환경변수에만', '개인정보 마스킹', '출처 확인 · IP별 요청 제한', '관리자 서명 토큰(8시간)', '신고 사진 원본 미저장']
sz = 11.5
while sum(tw_mm(t, sz, F_SEMI) + 6 for t in SAFE) + 4 * 2.5 > W - 2 * M - 36 and sz > 9: sz -= 0.5
sx = M + 32
for k, t in enumerate(SAFE):
    w_ = tw_mm(t, sz, F_SEMI) + 6
    box(sx, SY + 2.5, w_, 7, fill=CARD2, r=3.5, name=f'안전장치{k+1}-배경')
    text(sx, SY + 2.5, w_, 7, t, size=sz, font=F_SEMI, color=INK, align='c', anchor='m', check=False, name=f'안전장치{k+1}')
    sx += w_ + 2.5
takeaway([('API 키는 서버에만', {'color': B}), (' · AI는 서버 API를 거쳐서만 호출 · 추천 점수는 브라우저에서 계산', {})])
notes(s, 0, '질의응답용. 화면(브라우저) → 서버 API(Vercel Edge Functions) → AI·데이터 3단 구조. '
      'AI 키는 서버 환경변수에만 있고, 브라우저는 자체 서버 API만 호출한다(지도는 카카오맵, QR 스캔은 jsQR 라이브러리를 브라우저에서 불러옴). '
      'PICK 추천 점수 계산은 브라우저 안에서 하며 AI를 쓰지 않는다. AI는 /api/extract의 조건 추출에만 쓴다.')

# ═════════════ 부록 2. TALK 답변 흐름 ═════════════
s = new_slide()
frame(2, [('TALK ', {'color': B}), ('답변은 이렇게 만들어집니다', {})], '분기형 지식 선별 + 조건부 재확인 · 운영 방식(D)')
FLOW = [('분야 분류', 'AI가 11개 분야 중\n최대 2개 선택', '범위 밖이면 → 표준 안내'),
        ('필요한 지식만 선별', '고른 분야의 지식만\n넣어 답변 생성', '근거 있음 → 답변 + 출처'),
        ('근거 없을 때만 재확인', '전체 지식으로\n1회만 다시 확인', '찾으면 → 답변 + 출처'),
        ('그래도 없으면 안내', '지어내지 않고\n표준 안내 + 담당자', '미해결 질문 → 관리자 화면')]
FW, FG, FY, FH = 72, 8, 38, 58
fx0 = M + (W - 2 * M - (4 * FW + 3 * FG)) / 2
for i, (t1, t2, t3) in enumerate(FLOW):
    x = fx0 + i * (FW + FG)
    wcard(x, FY, FW, FH, f'흐름{i+1}-카드')
    numdot(x + 5, FY + 5.5, i + 1)
    text(x + 13.5, FY + 5, FW - 16, 7, t1, size=fit(t1, FW - 16, 15, F_XB, 12), font=F_XB, color=INK, anchor='m', check=False, name=f'흐름{i+1}-제목')
    text(x + 5, FY + 16, FW - 10, 16, t2.split('\n'), size=13, font=F_SEMI, color=SUB, ls=1.2, check=False, name=f'흐름{i+1}-설명')
    box(x + 5, FY + FH - 16, FW - 10, 11, fill=BLT if i < 3 else CARD2, r=2, name=f'흐름{i+1}-결과-배경')
    text(x + 5, FY + FH - 16, FW - 10, 11, t3, size=fit(t3, FW - 14, 12, F_XB, 9.5), font=F_XB, color=B if i < 3 else INK, align='c', anchor='m', check=False, name=f'흐름{i+1}-결과')
    if i < 3: chevron_gap(x + FW, FY + FH / 2 - 4, f'흐름연결{i+1}')
# 비교실험 표(포스터와 같은 수치)
TY = FY + FH + 6
wcard(M, TY, W - 2 * M, 72, '비교표-카드')
tag(M + 5, TY + 4.5, '비교실험', size=12, h=7.5, name='비교표-태그')
text(M + 31, TY + 4.5, 200, 7.5, '동일 160문항 × 2회 · 4가지 방식 비교', size=12.5, font=F_SEMI, color=SUB, anchor='m', check=False, name='비교표-설명')
HD = ['방식', '전체 정확도', '범위 밖 처리율', '답변 누락률', '비용(1천 질문)', '평균 응답시간']
CW_ = [118, 33, 37, 33, 37, 36]
ROWS = [('A  기존: 전체 지식 입력', 'A'), ('B  전체 지식 + 추측 방지 표시', 'B'), ('C  분기형 선별 + 추측 방지 표시', 'C'), ('D  선별 + 조건부 재확인 (운영)', 'D')]
tx0 = M + 5; ty0 = TY + 15; rh = 9.6
cx = tx0
for j, h_ in enumerate(HD):
    text(cx, ty0, CW_[j], 6, h_, size=11, font=F_XB, color=MUTE, align='l' if j == 0 else 'c', check=False, name=f'표머리{j}')
    cx += CW_[j]
box(tx0, ty0 + 7, sum(CW_), 0.3, fill=LINE, name='표선')
for r, (lab, k) in enumerate(ROWS):
    yy = ty0 + 8.5 + r * rh
    hl = k == 'D'
    if hl: box(tx0 - 1.5, yy - 0.3, sum(CW_) + 3, rh - 0.6, fill=BLT, r=1.8, name='운영행-강조')
    vals = [f1(T[k]['acc']) + '%', f1(T[k]['oos']) + '%', f1(T[k]['fr']) + '%', f'${T[k]["cost"]:.2f}', f'{T[k]["ms"]:.2f}초']
    cx = tx0 + 2
    text(cx, yy, CW_[0] - 2, rh - 1, lab, size=12.5, font=F_XB if hl else F_SEMI, color=B if hl else INK, anchor='m', check=False, name=f'행{k}-방식')
    cx = tx0 + CW_[0]
    for j, v in enumerate(vals):
        text(cx, yy, CW_[j + 1], rh - 1, v, size=13, font=F_XB if hl else F_SEMI, color=B if hl else INK, align='c', anchor='m', check=False, name=f'행{k}-{j}')
        cx += CW_[j + 1]
assert [f1(T[k]['acc']) for k in 'ABCD'] == ['91.9', '95.0', '90.0', '95.9'] and f'{T["D"]["cost"]:.2f}' == '3.70' and f'{T["A"]["cost"]:.2f}' == '7.48'
text(tx0, TY + 64.5, 290, 5, '범위 밖 처리율: 범위 밖 질문을 표준 안내로 처리한 비율 · 답변 누락률: 답할 수 있는 질문을 거절한 비율 · 비용: API 단가 기준 추정',
     size=9.5, color=MUTE, check=False, name='비교표-각주')
takeaway([('필요한 지식만 고르고', {'color': B}), (', 못 찾으면 한 번 더 확인합니다', {})])
notes(s, 0, '질의응답용. 한국어 모드에서는 안내 카드 42종 키워드와 맞으면 AI 호출 없이 바로 답한다. '
      '선별만 하면(C) 비용은 −69.1%지만 답변 누락이 10.9%로 늘었고, 근거 없을 때만 전체 지식으로 1회 재확인(D)해서 답변 누락 4.3%, 정확도 +5.9%p(유의)로 회복했다. '
      'A → D 비용 50.5% 절감, 정확도 91.9% → 95.9%.')

# ═════════════ 부록 3. PICK 추천 계산 ═════════════
s = new_slide()
frame(3, [('PICK ', {'color': PICK}), ('추천 점수는 이렇게 계산합니다', {})], 'R3 하이브리드 · 점수 근거를 화면에 함께 표시 · 서비스는 상위 3개 추천(평가는 상위 5개)')
LW = 150; LY = 38
wcard(M, LY, LW, 117, '계산-카드')
tag(M + 5, LY + 5, '계산 순서', fill=PICK, size=12, h=7.5, name='계산-태그')
STEPS = [('자연어 요청', '"품질 역량을 키우고 싶어요"'), ('조건 추출 (AI)', '/api/extract → 업종·직무 조건'),
         ('세 점수 합산 (브라우저)', '과정 223개 점수 계산 · AI 호출 없음'), ('상위 3개 추천 + 근거', '점수 구성을 막대로 함께 표시')]
for i, (a_, b_) in enumerate(STEPS):
    yy = LY + 17 + i * 13.5
    numdot(M + 6, yy + 1, i + 1, col=PICK)
    text(M + 15, yy, LW - 20, 6.5, a_, size=14, font=F_XB, color=INK, check=False, name=f'계산{i+1}')
    text(M + 15, yy + 6.3, LW - 20, 5.5, b_, size=11, font=F_SEMI, color=SUB, check=False, name=f'계산{i+1}-설명')
# 수식 상자
FY2 = LY + 75
box(M + 5, FY2, LW - 10, 37, fill=PICK_LT, r=2.5, name='수식-배경')
text(M + 9, FY2 + 3, LW - 18, 7, [[('S = ', {}), ('0.3', {'color': PICK}), ('·태그 + ', {}), ('0.2', {'color': PICK}), ('·이력 + ', {}), ('0.5', {'color': PICK}), ('·텍스트', {})]],
     size=17, font=F_XB, color=INK, check=False, name='수식')
COMP = [('태그 R1', '업종·직무 태그 일치', '×0.3'), ('이력 R2', '수강이력 유사도', '×0.2'), ('텍스트 BM25', '자연어 요구 ↔ 과정명', '×0.5')]
for i, (a_, b_, c_) in enumerate(COMP):
    yy = FY2 + 12 + i * 7.6
    text(M + 9, yy, 34, 6.5, a_, size=12, font=F_XB, color=PICK, anchor='m', check=False, name=f'요소{i+1}')
    text(M + 43, yy, 80, 6.5, b_, size=12, font=F_SEMI, color=INK, anchor='m', check=False, name=f'요소{i+1}-설명')
    text(M + LW - 30, yy, 20, 6.5, c_, size=12.5, font=F_XB, color=INK, align='r', anchor='m', check=False, name=f'요소{i+1}-가중치')
# 오른쪽: 방식 비교 막대 + 가중치 결정
RX = M + LW + 6; RW = W - M - RX
wcard(RX, LY, RW, 70, '비교-카드')
tag(RX + 5, LY + 5, '추천 적합도(NDCG@5)', fill=PICK, size=12, h=7.5, name='비교-태그')
text(RX + 5, LY + 13.5, RW - 10, 6, '독립 가상 학습자 30명 · 상위 5개 추천의 순위 적합도', size=11, font=F_SEMI, color=SUB, check=False, name='비교-설명')
BARS = [('무작위', 'Random', '#C4C8CF'), ('R2 이력', 'R2', '#C4C8CF'), ('R1 태그(기존)', 'R1', '#9AA1AC'), ('BM25 텍스트', 'BM25', '#B89AF5'), ('R3 하이브리드', 'R3', PICK)]
bx0, bmax = RX + 38, RW - 38 - 22
for i, (lab, k, col) in enumerate(BARS):
    yy = LY + 22 + i * 9.2
    v = nd[k]
    text(RX + 5, yy, 32, 7, lab, size=11.5, font=F_XB if k == 'R3' else F_SEMI, color=INK, anchor='m', check=False, name=f'막대{k}-라벨')
    box(bx0, yy + 1, max(1.5, bmax * v / 80), 5, fill=col, r=1, name=f'막대{k}')
    text(bx0 + bmax * v / 80 + 2, yy, 20, 7, f1(v) + '%', size=12, font=F_XB, color=PICK if k == 'R3' else INK, anchor='m', check=False, name=f'막대{k}-값')
assert [f1(nd[k]) for k in ('Random', 'R2', 'R1', 'BM25', 'R3')] == ['7.3', '24.2', '47.9', '69.5', '74.4']
GY = LY + 74
wcard(RX, GY, RW, 43, '가중치-카드')
tag(RX + 5, GY + 5, '가중치는 이렇게 정했습니다', fill=DARK, size=12, h=7.5, name='가중치-태그')
GS = [('개발 50명', '66개 조합 비교로 가중치 결정'), ('독립 30명', '가중치 고정 후 한 번만 평가'), ('66개 조합 중 98.5%', '기존(R1)보다 높음 → 특정 값에 기대지 않음')]
for i, (a_, b_) in enumerate(GS):
    yy = GY + 16 + i * 8.5
    text(RX + 6, yy, 48, 7, a_, size=13, font=F_XB, color=PICK, anchor='m', check=False, name=f'가중치{i+1}')
    text(RX + 54, yy, RW - 58, 7, b_, size=fit(b_, RW - 58, 12, F_SEMI, 9.5), font=F_SEMI, color=INK, anchor='m', check=False, name=f'가중치{i+1}-설명')
takeaway([('기존 47.9% → 74.4%', {'color': PICK}), (' · 효과의 핵심은 텍스트(자연어 요구) 요소', {})])
notes(s, 0, '질의응답용. 이력이 없는 신규 사용자는 남은 요소의 가중치를 비례 재배분한다. '
      '가중치는 개발 50명에서만 66개 조합을 비교해 정했고, 독립 30명에는 고정해 한 번만 평가했다(66개 중 98.5%가 R1보다 높음). '
      '구성요소 제거 실험에서 텍스트를 빼면 −13.8%p(통계적 유의).')

# ═════════════ 부록 4~6. 예상 질문과 답변 ═════════════
QA = [
    (4, [('예상 질문 ', {}), ('① 실험과 평가', {'color': B})], '방법과 결과의 근거', [
        ('ChatGPT에 연수원 자료를 넣은 것과 무엇이 다른가요?',
         ['필요한 지식만 골라 넣어 질문당 비용을 50.5% 줄였습니다.', '근거가 없으면 지어내지 않고 재확인 후 표준 안내로 보냅니다(범위 밖 35/56건 → 56/56건).', '이 효과를 4가지 방식 비교실험(A·B·C·D)으로 측정했습니다.']),
        ('정확도가 좋아졌다고 볼 수 있나요?',
         ['91.9% → 95.9%였지만, 차이는 통계적으로 유의하지 않아 "향상"으로 보지 않습니다.', '정확도를 떨어뜨리지 않고 비용을 절반으로 줄인 것이 핵심입니다. 선별 때 늘어난 답변 누락(10.9%)은 재확인으로 4.3%까지 낮췄습니다.']),
        ('자동 채점을 믿을 수 있나요?',
         ['숫자 등 필수 키워드와 금지 표현으로 자동 채점했습니다.', '사람이 답변 77개를 블라인드로 채점해, 자동 채점과 93.5% 일치함을 확인했습니다.']),
        ('실제 이용자 데이터로 평가했나요?',
         ['평가용 가상 질문과 가상 학습자로 평가했습니다. 개인정보는 쓰지 않았습니다.', '다음 단계로 직원 체험평가 → 연수생 평가로 넓혀 갈 계획입니다.'])],
     [('같은 문항', {'color': B}), ('으로 방식만 바꿔 비교했습니다', {})]),
    (5, [('예상 질문 ', {}), ('② 추천과 운영', {'color': B})], '추천 방식 · 비용 · 속도 · 보안', [
        ('추천 가중치(0.3·0.2·0.5)는 어떻게 정했나요?',
         ['개발용 50명에서만 66개 조합을 비교해 정했고, 독립 30명에는 고정해 한 번만 평가했습니다.', '66개 조합 중 98.5%가 기존(R1)보다 높아, 특정 값에 기댄 결과가 아닙니다.']),
        ('텍스트 검색(BM25)만 써도 되지 않나요?',
         ['맞습니다, 효과의 핵심은 텍스트 요소입니다(빼면 −13.8%p, 통계적 유의).', '하이브리드는 태그·이력 점수를 함께 보여 줘 "왜 이 과정인지" 추천 근거를 설명할 수 있습니다.']),
        ('운영 비용과 응답 속도는 어느 정도인가요?',
         ['질문 1천 개당 약 $3.70입니다(API 단가 기준 추정, 기존 $7.48).', '평균 응답시간은 1.97초로, 기존 3.03초보다 빨라졌습니다.']),
        ('개인정보와 보안은 어떻게 지키나요?',
         ['API 키는 서버에만 두고, 브라우저는 자체 서버 API만 호출합니다.', '개인정보 마스킹, IP별 요청 제한, 관리자 서명 토큰, 신고 사진 원본 미저장을 적용했습니다.'])],
     [('비용은 절반', {'color': B}), (', 응답은 더 빠르게 · 키는 서버에만', {})]),
    (6, [('예상 질문 ', {}), ('③ 현장 적용과 확장', {'color': B})], '현장 성과 · 다국어 · 다음 단계', [
        ('위험요인 11건은 W-SSUP 신고만 센 건가요?',
         ['W-SSUP 연계 위험신고 캠페인 전체 실적입니다(연수원 내부 보고서 기준).', '이 캠페인은 「위험신고119」 시행계획(2026.10.26.)에 공식 채택되었습니다.']),
        ('다국어 답변은 어떻게 검증했나요?',
         ['외국어로 물으면 "모른다"고 답하던 오류를 찾아, 별도 24문항을 고정하고 수정 전후를 비교했습니다(50.0% → 93.9%).', f'6개 언어 비교에서 낮게 나온 일본어도 원인을 고쳐 {f1(ja_b)}% → {f1(ja_a)}%로 올렸습니다.']),
        ('안내로봇과는 어떻게 연결되나요?',
         ['제조AI 교육센터 안내로봇에 W-SSUP 안내 서비스의 설계 방식을 반영했습니다.', '로봇과 코드로 직접 연동한 것이 아니라, 서비스 설계를 적용한 사례입니다.']),
        ('다른 연수원이나 기관에도 쓸 수 있나요?',
         ['지방연수원·타기관 적용 검증을 다음 과제로 계획하고 있습니다.', '함께 문의 감소·만족도 같은 실제 효과도 측정할 예정입니다.'])],
     [('연수원 현장', {'color': B}), ('에서 시작해 현장으로 돌아갑니다', {})]),
]
QW = (W - 2 * M - 6) / 2; QH = 62
for no, ttl, sub_, items, tk in QA:
    s = new_slide()
    frame(no, ttl, sub_)
    for i, (q, ans) in enumerate(items):
        x = M + (i % 2) * (QW + 6); y = 38 + (i // 2) * (QH + 5)
        wcard(x, y, QW, QH, f'질문{i+1}-카드')
        tag(x + 5, y + 5, 'Q', size=13, h=8, name=f'질문{i+1}-Q')
        text(x + 17, y + 5, QW - 22, 8, q, size=fit(q, QW - 22, 15, F_XB, 12), font=F_XB, color=INK, anchor='m', check=False, name=f'질문{i+1}')
        arrow(x + 5, y + 16.5, x + QW - 5, y + 16.5, color=LINE, lw=0.3, head=False, name=f'질문{i+1}-선')
        paras = [[('· ', {'color': B, 'font': F_XB}), (a, {})] for a in ans]
        text(x + 6, y + 20, QW - 12, QH - 23, paras, size=14, font=F_SEMI, color='#3A3F47', ls=1.3, space_after=5, name=f'질문{i+1}-답')
    takeaway(tk)
    notes(s, 0, '질의응답용. 답변의 수치는 모두 A0 포스터·결과보고서와 같은 원자료(data/eval, 08_발표용_그래프) 기준.')

prs.save(OUT)
print('saved', OUT, 'slides', len(prs.slides))
for w_ in WARN: print('⚠', w_)
