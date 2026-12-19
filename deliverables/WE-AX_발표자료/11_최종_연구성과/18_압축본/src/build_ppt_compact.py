# -*- coding: utf-8 -*-
"""W-SSUP 본선 발표 PPT 압축본(16:9, 6장, 5분) — 편집 가능한 PPTX 생성기.

- 상세본(17_발표PPT/src/build_ppt.py)은 그대로 두고, 그 파일의 도형 함수·원자료 읽기 부분만 불러와 쓴다.
- 슬라이드마다 핵심 메시지 1개. 전체 비교표·세부 통계는 A0 포스터로 넘긴다.
- 실험 수치는 상세본과 같은 08_발표용_그래프/*.csv 에서 읽는다(값을 손으로 적지 않는다).
- 실행: python3 build_ppt_compact.py → ../W-SSUP_WE-AX_본선발표_압축본.pptx, ../W-SSUP_본선발표_압축대본.md
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, '..', '..', '17_발표PPT', 'src')
_src = open(os.path.join(BASE, 'build_ppt.py'), encoding='utf-8').read().split('# ═════════════ SLIDE 01')[0]
__file__ = os.path.join(BASE, 'build_ppt.py')          # 상세본과 같은 그래프·사진 경로를 쓰도록
exec(_src)
HERE = os.path.dirname(os.path.abspath(sys.argv[0]))      # 이 파일이 있는 폴더(압축본 src)
OUT = os.path.join(HERE, '..', 'W-SSUP_WE-AX_본선발표_압축본.pptx')
SCRIPT_MD = os.path.join(HERE, '..', 'W-SSUP_본선발표_압축대본.md')
sys.path.insert(0, BASE)
from photo_fit import fit_blur

NOTES = []
def say(slide, sec, title, body, alt=None):
    """발표 대본을 슬라이드 노트와 대본 파일에 함께 넣는다. alt = 영상 없이 발표할 때의 대체 문구."""
    txt = f'[발표 {sec}초]\n' + body + (('\n\n[영상 없이 발표할 때]\n' + alt) if alt else '')
    slide.notes_slide.notes_text_frame.text = txt
    NOTES.append((sec, title, body, alt))

fr = {k: T[k]['fr'] for k in 'ABCD'}
acc_dc = float(dc['acc_diff']) * 100
acc_da = float(g3['전체 효과(D−A)']['acc_diff']) * 100
txt_drop = float(g5['R3 w/o Text']['diff_vs_full']) * 100
assert (f1(fr['C']), f1(fr['D']), f1(acc_dc), f1(acc_da), f1(txt_drop), f1(nd['R1'])) == ('10.9', '4.3', '5.9', '4.1', '-13.8', '47.9')
assert g5['R3 w/o Text']['significant'] == 'True' and g5['R3 w/o Tag']['significant'] == 'False' and g5['R3 w/o History']['significant'] == 'False'

# ═════════════ SLIDE 01. 표지 ═════════════
s = new_slide()
box(0, 0, W, H, fill=NAVY, name='배경')
for i, col in enumerate((TALK, PICK, VIEW)): box(W / 3 * i, H - 2, W / 3, 2, fill=col, name=f'하단색띠{i}')
text(18, 18, 175, 8, '2026 WE-AX CHALLENGE', size=15, font=F_XB, color=GOLD, check=False, name='행사명')
text(18, 34, 172, 11, '생성형 AI 기반 교육·연수 통합지원 서비스', size=22, font=F_SEMI, color=WHITE, name='연구제목-1')
text(18, 46, 172, 24, [[('「W-SSUP」', {'color': GOLD}), (' 개발', {})]], size=54, font=F_XB, color=WHITE, check=False, name='연구제목-2')
text(18, 72, 172, 12, '— 측정 기반 고도화', size=26, font=F_XB, color=WHITE, name='연구제목-부제')
box(18, 94, 1.6, 14, fill=GOLD, name='슬로건-선')
text(23, 94, 166, 14, '고객의 목소리에서 시작된 AX', size=22, font=F_XB, color=GOLD, anchor='m', name='슬로건')
text(18, 119, 172, 22, [[('연구진  ', {'color': PALE}), ('박성수 · 최지훈', {'font': F_XB, 'color': WHITE}),
                          ('      지도교수  ', {'color': PALE}), ('김도국', {'font': F_XB, 'color': WHITE})],
                         [('인하대학교 공학대학원 인공지능융합전공', {'color': PALE})]], size=16, ls=1.35, name='연구진')
box(18, 152, 118, 24, fill=WHITE, r=2.5, name='로고-배경')
lh1 = logo('logo_inha_aicenter.png', 22, 0, 51, '로고1'); SH[-1].top = Mm(164 - lh1 / 2)
lh2 = logo('logo_inha_anchor.png', 80, 0, 52, '로고2'); SH[-1].top = Mm(164 - lh2 / 2)
box(77, 157, 0.3, 14, fill=LINE, name='로고-구분선')
ph = 112
phone('screen_talk_mobile_crop.png', 196, 42, ph, '표지-TALK화면')
phone('screen_view_mobile_crop.png', 244, 42, ph, '표지-VIEW화면')
phone('screen_pick_mobile_crop.png', 220, 28, ph, '표지-PICK화면')
for x_, lab, col in ((199, 'TALK', TALK), (253, 'PICK', PICK), (306, 'VIEW', VIEW)):
    chip(x_, 162, lab, col, size=13, name='표지-' + lab)
say(s, 15, '표지 — 고객의 목소리에서 시작된 AX',
    '안녕하십니까. 인하대학교 공학대학원 박성수, 최지훈입니다.\n'
    '저희는 연수원 현장 실무자로서, 연수생이 반복해서 겪는 불편을 AI로 풀고자 했습니다.\n'
    '고객의 목소리에서 시작된 AX, W-SSUP을 소개합니다.')

# ═════════════ SLIDE 02. 왜 W-SSUP인가 ═════════════
s = new_slide()
frame(2, 'WHY', '왜 W-SSUP인가', '연수생이 반복해서 겪는 세 가지 불편에서 출발했습니다')
STATS = [('약 3만 명', '해마다 연수원을 찾는 연수생'), ('493건', '분석한 과거 문의 이력'), ('223개', '2026 연간 교육과정')]
sw_ = (W - 2 * M - 10) / 3
for i, (n_, d_) in enumerate(STATS):
    sx = M + i * (sw_ + 5)
    card(sx, 35, sw_, 30, f'근거{i+1}')
    nw = tw_mm(n_, 40, F_BLK)
    text(sx + 6, 37, nw + 2, 26, n_, size=40, font=F_BLK, color=NAVY, anchor='m', check=False, name=f'근거{i+1}-수치')
    text(sx + nw + 11, 37, sw_ - nw - 15, 26, d_, size=14, font=F_SEMI, color=SUB, anchor='m', ls=1.05, name=f'근거{i+1}-설명')
ROWS = [('TALK', TALK, TALK_LT, '반복 문의 · 언어 장벽', '출처를 보여주는 즉시 답변 · 6개 언어'),
        ('PICK', PICK, PICK_LT, '223개 과정 중 맞는 과정 찾기', '맞춤 과정 5개 추천 · 추천 근거 공개'),
        ('VIEW', VIEW, VIEW_LT, '시설 찾기 · 위험요인 신고', '지도 길찾기 · 사진 한 장으로 신고')]
text(M + 30, 68.5, 120, 6, '현장 문제', size=13, font=F_XB, color=RED, check=False, name='문제-머리')
text(M + 168, 68.5, 120, 6, 'W-SSUP의 해결', size=13, font=F_XB, color=VIEW, check=False, name='해결-머리')
for i, (k, col, lt, t1, t2) in enumerate(ROWS):
    ry = 76 + i * 21.5; rh = 18
    box(M, ry, 26, rh, fill=col, r=2, name=f'{k}-구분')
    text(M, ry, 26, rh, k, size=18, font=F_BLK, color=WHITE, align='c', anchor='m', check=False, name=f'{k}-구분글')
    card(M + 30, ry, 126, rh, f'{k}-문제')
    text(M + 36, ry, 118, rh, t1, size=20, font=F_XB, color=INK, anchor='m', name=f'{k}-문제글')
    shape(MSO_SHAPE.RIGHT_ARROW, M + 158.5, ry + rh / 2 - 4, 7, 8, '#B7C6EA', name=f'{k}-화살표')
    box(M + 168, ry, W - 2 * M - 168, rh, fill=lt, r=2, name=f'{k}-해결')
    text(M + 174, ry, W - 2 * M - 180, rh, t2, size=20, font=F_XB, color=col, anchor='m', name=f'{k}-해결글')
BY = 143; BH = H - 10 - BY; bw2 = (W - 2 * M - 5) / 2
card(M, BY, bw2, BH, '연구흐름-카드')
text(M + 5, BY + 3, bw2 - 10, 7, '연구 흐름', size=15, font=F_XB, color=NAVY, check=False, name='연구흐름-제목')
chevrons(M + 5, BY + 13, bw2 - 10, 15, [('선행 석사논문', '#EEF0F5', NAVY), ('운영 서비스 구현', TALK_LT, NAVY), ('실험 기반 고도화', PICK, WHITE)], '연구흐름', size=14)
rx2 = M + bw2 + 5
card(rx2, BY, bw2, BH, '산학협력-카드')
text(rx2 + 5, BY + 3, bw2 - 10, 7, [[('산학협력', {}), ('     지도교수 정기 연구지도 6회 (2026.9.22~11월)', {'size': 12, 'font': F_SEMI, 'color': PICK})]],
     size=15, font=F_XB, color=NAVY, check=False, name='산학협력-제목')
chevrons(rx2 + 5, BY + 13, bw2 - 10, 15, [('현장 요구', VIEW_LT, NAVY), ('대학원 연구·교수 자문', PICK_LT, NAVY), ('기술 구현', TALK_LT, NAVY), ('현장 적용', VIEW, WHITE)], '산학협력', size=11)
say(s, 35, '연구배경 — 왜 W-SSUP인가',
    '연수원은 해마다 약 3만 명이 찾는 현장입니다. 과거 문의 493건을 분석해 보니 불편은 세 가지였습니다.\n'
    '같은 문의가 반복되고, 외국인 연수생은 언어 장벽을 겪습니다. 223개 과정 중 내게 맞는 과정을 고르기 어렵습니다. 넓은 캠퍼스에서 길을 찾고 위험요인을 신고하기도 번거롭습니다.\n'
    '그래서 선행 석사논문의 설계를 TALK, PICK, VIEW 운영 서비스로 구현하고, 실험으로 검증하며 고도화했습니다.\n'
    '현장 요구에서 출발해 지도교수님의 정기 연구지도를 받으며 설계했고, 다시 현장에 적용했습니다.')

# ═════════════ SLIDE 03. 어떻게 구현했는가 ═════════════
s = new_slide()
frame(3, 'HOW', '어떻게 구현했는가', '필요한 지식만 골라 답하고, 세 점수를 합쳐 추천합니다')
ARCH = [('사용자', 'PC·휴대폰 웹 · 6개 언어', '#EEF0F5', NAVY), ('서비스', 'TALK · PICK · VIEW', '#DCE5FB', NAVY),
        ('AI 처리', 'LLM + 추천 알고리즘', NAVY, WHITE), ('데이터·운영관리', '지식 · 과정 · 시설', '#EEF0F5', NAVY)]
chevrons(M, 35, W - 2 * M, 16, [([[(a, {'font': F_XB, 'size': 14})], [(b, {'font': F_REG, 'size': 11.5})]], f, c) for a, b, f, c in ARCH], '구조', size=14)
PY = 55; PH = H - 10 - PY
tw = 140; pw = 104; vw = W - 2 * M - tw - pw - 8
tx = M
card(tx, PY, tw, PH, 'TALK흐름-카드')
head(tx + 4, PY + 4, tw - 8, 'TALK', TALK, '분기형 지식 선별 + 조건부 재확인', 'TALK흐름', size=16)
def node(x, y, w, h, lab, fill=WHITE, line=TALK, color=INK, size=14, font=F_SEMI, name=None, dash=False):
    box(x, y, w, h, fill=fill, line=line, lw=0.4, r=1.5, name=name + '-상자', dash=dash)
    text(x + 0.5, y, w - 1, h, lab, size=size, font=font, color=color, align='c', anchor='m', ls=1.0, name=name)
r1 = PY + 18; nh = 13
xq = tx + 4; x1 = xq + 14 + 4; x2 = x1 + 29 + 4; x3 = x2 + 29 + 4
node(xq, r1, 14, nh, '질문', name='T-질문')
node(x1, r1, 29, nh, '① 유형 분류', fill=TALK, color=WHITE, font=F_XB, name='T-분류')
node(x2, r1, 29, nh, '② 지식 선별', name='T-선별')
node(x3, r1, 46, nh, '③ 근거 기반 답변', fill=TALK, color=WHITE, font=F_XB, name='T-답변생성')
for a, b in ((xq + 14, x1), (x1 + 29, x2), (x2 + 29, x3)): arrow(a + 0.3, r1 + nh / 2, b - 0.3, r1 + nh / 2, color=TALK, name='T-화살표')
dcx = x3 + 23; dy = r1 + nh + 6; dW, dH = 44, 17
arrow(dcx, r1 + nh, dcx, dy, color=TALK, name='T-a판단')
shape(MSO_SHAPE.DIAMOND, dcx - dW / 2, dy, dW, dH, WHITE, name='T-판단-도형', line=TALK, lw=0.5)
text(dcx - dW / 2, dy, dW, dH, '근거 충분?', size=14, font=F_XB, color=TALK, align='c', anchor='m', check=False, name='T-판단')
aw_ = 34; ax_ = dcx - dW / 2 - 9 - aw_
node(ax_, dy + 2, aw_, nh, '답변 + 출처', fill=NAVY, line=NAVY, color=WHITE, font=F_XB, name='T-최종답변')
arrow(dcx - dW / 2, dy + dH / 2, ax_ + aw_, dy + dH / 2, color=TALK, name='T-a충분')
text(ax_ + aw_ + 0.5, dy + 1.5, 9, 5, '충분', size=11.5, font=F_XB, color=TALK, check=False, name='T-충분')
ry = dy + dH + 8; rw_ = 44
node(dcx - rw_ / 2, ry, rw_, 16, ['④ 전체 지식', '1회 재확인'], fill=GOLD_LT, line='#C99A16', font=F_XB, name='T-재확인')
arrow(dcx, dy + dH, dcx, ry, color=RED, name='T-a부족')
text(dcx + 1.5, dy + dH + 1, 12, 5, '부족', size=11.5, font=F_XB, color=RED, check=False, name='T-부족')
fx = ax_ + aw_ / 2
arrow(dcx - rw_ / 2, ry + 8, fx, ry + 8, color=TALK, head=False, name='T-찾음선')
arrow(fx, ry + 8, fx, dy + 2 + nh, color=TALK, name='T-a찾음')
text(fx + 1.5, ry + 2, 12, 5, '찾음', size=11.5, font=F_XB, color=TALK, check=False, name='T-찾음')
cxg = xq; cwg = 31
node(cxg, ry + 1.5, cwg, nh, '문의처 안내', line=SUB, name='T-문의처')
c1 = x1 + 9
arrow(c1, r1 + nh, c1, ry + 1.5, color=SUB, dash=True, name='T-a범위밖')
text(c1 + 1.2, r1 + nh + 1.5, 20, 5, '범위 밖', size=11.5, font=F_XB, color=SUB, check=False, name='T-범위밖')
yb = ry + 16 + 5
arrow(dcx, ry + 16, dcx, yb, color=SUB, head=False, name='T-없음선1')
arrow(dcx, yb, cxg + cwg / 2, yb, color=SUB, head=False, name='T-없음선2')
arrow(cxg + cwg / 2, yb, cxg + cwg / 2, ry + 1.5 + nh, color=SUB, name='T-a없음')
text(dcx - 34, yb + 0.6, 31, 5, '그래도 없음', size=11.5, color=SUB, align='r', check=False, name='T-없음')
text(tx + 4, PY + PH - 18, tw - 8, 14, [[('근거가 부족할 때만 ', {}), ('한 번 더 확인', {'color': TALK})]],
     size=14, font=F_XB, color=INK, anchor='m', align='c', name='TALK-요점')
# PICK
px = tx + tw + 4
card(px, PY, pw, PH, 'PICK구조-카드')
head(px + 4, PY + 4, pw - 8, 'PICK', PICK, 'R3 하이브리드 추천', 'PICK구조', size=16)
node(px + 4, PY + 18, pw - 8, 11, '자연어 요청 → 조건 추출(LLM)', fill=PICK_LT, line=PICK_LT, size=13.5, name='P-입력')
COMPS = [('tag', '태그 일치', '0.3'), ('hist', '수강이력', '0.2'), ('text', 'BM25 텍스트', '0.5')]
bus = px + 7; c0 = PY + 35; gap = 14.5
arrow(bus, PY + 29, bus, c0 + 2 * gap + 5.5, color=PICK, head=False, name='P-분기선')
for i, (sub_, lab, wt) in enumerate(COMPS):
    cy = c0 + i * gap
    arrow(bus, cy + 5.5, px + 11, cy + 5.5, color=PICK, name=f'P-a{i}')
    box(px + 11, cy, 54, 11, fill=WHITE, line=PICK, lw=0.4, r=1.5, name=f'P-요소{i}-상자')
    text(px + 13, cy, 51, 11, [[('S', {'font': F_XB, 'color': PICK}), (sub_, {'font': F_XB, 'color': PICK, 'size': 10.5, 'base': -25}), ('  ' + lab, {})]], size=14, anchor='m', check=False, name=f'P-요소{i}')
    text(px + 66.5, cy, 16, 11, '×' + wt, size=16, font=F_BLK, color=PICK, anchor='m', check=False, name=f'P-가중치{i}')
    arrow(px + 82, cy + 5.5, px + 85.5, c0 + gap + 5.5, color=PICK, name=f'P-합a{i}')
shape(MSO_SHAPE.OVAL, px + 85.5, c0 + gap - 0.5, 12, 12, PICK, name='P-합-도형')
text(px + 85.5, c0 + gap - 0.5, 12, 12, 'Σ', size=18, font=F_BLK, color=WHITE, align='c', anchor='m', check=False, name='P-합')
arrow(px + 91.5, c0 + gap + 11.5, px + 91.5, c0 + gap + 17, color=PICK, name='P-a결과')
text(px + 79, c0 + gap + 17.5, 25, 6, '상위 5개', size=13, font=F_XB, color=PICK, align='c', check=False, name='P-결과')
box(px + 4, PY + 84, pw - 8, 13, fill=PICK_LT, r=1.5, name='P-수식배경')
text(px + 4, PY + 84, pw - 8, 13, [[('S = 0.3·S', {}), ('tag', {'size': 10.5, 'base': -25}), (' + 0.2·S', {}), ('hist', {'size': 10.5, 'base': -25}),
                                    (' + 0.5·S', {}), ('text', {'size': 10.5, 'base': -25})]], size=16, font=F_XB, color=PICK, align='c', anchor='m', check=False, name='P-수식')
text(px + 4, PY + PH - 18, pw - 8, 14, [[('세 점수를 ', {}), ('병렬 계산', {'color': PICK}), ('해 합산', {})]], size=14, font=F_XB, color=INK, anchor='m', align='c', name='PICK-요점')
# VIEW
vx = px + pw + 4
card(vx, PY, vw, PH, 'VIEW구조-카드')
head(vx + 4, PY + 4, vw - 8, 'VIEW', VIEW, '안내·신고', 'VIEW구조', size=16)
for i, (t, steps) in enumerate([('지도 기반 길찾기', ['건물 선택', '경로·단계 안내']), ('사진 불편신고', ['사진 한 장', 'AI가 유형 분류', '확인 후 접수'])]):
    vy = PY + 18 + i * 44
    text(vx + 4, vy, vw - 8, 7, t, size=14, font=F_XB, color=VIEW, check=False, name=f'V-{t}')
    box(vx + 4, vy + 8.5, vw - 8, 31, fill=VIEW_LT, r=1.5, name=f'V-{t}-배경')
    text(vx + 5, vy + 8.5, vw - 10, 31, [s_ if j == 0 else '↓ ' + s_ for j, s_ in enumerate(steps)], size=14, ls=1.15, anchor='m', align='c', name=f'V-{t}-흐름')
text(vx + 4, PY + PH - 18, vw - 8, 14, [[('멀티모달 LLM', {'color': VIEW})]], size=14, font=F_XB, anchor='m', align='c', name='VIEW-요점')
say(s, 45, '핵심기술 — 어떻게 구현했는가',
    '핵심 기술은 두 가지입니다.\n'
    '먼저 TALK입니다. 질문 유형을 분류해 필요한 지식만 골라 답하고, 근거가 부족할 때만 전체 지식으로 한 번 더 확인합니다. 그래도 근거가 없으면 지어내지 않고 문의처를 안내합니다.\n'
    '다음은 PICK입니다. 태그, 수강이력, BM25 텍스트 점수를 병렬로 계산해 0.3, 0.2, 0.5 가중치로 합치는 R3 하이브리드 추천입니다. 가중치는 평가와 분리된 개발용 데이터로만 정했습니다.\n'
    'VIEW는 지도 기반 길찾기와, 사진 한 장으로 불편 유형을 분류하는 멀티모달 신고를 제공합니다.')

# ═════════════ SLIDE 04. 측정하고, 발견하고, 개선하다 ═════════════
s = new_slide()
frame(4, 'RESULT', '측정하고, 발견하고, 개선하다', '부작용까지 측정해서 고쳤습니다  ·  세부 통계는 A0 포스터')
CW2 = (W - 2 * M - 5) / 2; CY, CH = 34, H - 10 - 34
lx = M; iw = CW2 - 10
card(lx, CY, CW2, CH, 'S4-TALK-카드')
head(lx + 5, CY + 4, iw, 'TALK', TALK, '분기형 질의응답', 'S4-TALK', size=17)
text(lx + 5, CY + 4, iw, 7.5, '가상 질문 160개 · 4방식 · 2회', size=12, color=SUB, align='r', anchor='m', check=False, name='S4-TALK-조건')
chevrons(lx + 5, CY + 16, iw, 12, [('분기형 선별', '#DCE5FB', NAVY), ('비용 감소', '#DCE5FB', NAVY), ('거절 증가 발견', RED, WHITE),
                                   ('조건부 재확인', GOLD, NAVY), ('성능 개선', TALK, WHITE)], 'S4-T흐름', size=12.5)
hy = CY + 33; hh = 46
box(lx + 5, hy, iw, hh, fill=TALK_LT, r=2.5, name='S4-T대표-배경')
text(lx + 10, hy + 3, iw - 10, 7, '잘못된 거절률  (답할 수 있는 질문을 거절)', size=13.5, font=F_SEMI, color=INK, check=False, name='S4-T대표-이름')
text(lx + 10, hy + 10.5, iw - 10, 22, [[(f'{fr["C"]:.1f}%', {'color': RED}), ('  →  ', {'color': SUB, 'size': 30}), (f'{fr["D"]:.1f}%', {'color': TALK})]],
     size=48, font=F_BLK, anchor='m', check=False, name='S4-T대표-수치')
text(lx + 10, hy + 34.5, iw - 10, 8, f'방식별  A {fr["A"]:.0f}%  ·  B {fr["B"]:.1f}%  ·  C 분기형 선별 {fr["C"]:.1f}%  ·  D 조건부 재확인 {fr["D"]:.1f}%',
     size=12, color=SUB, anchor='m', name='S4-T대표-방식별')
KT = [(f'−{cut_AD:.1f}%', ['질문당 비용', '기존(A) 대비']), (f'{T["A"]["oos"]:.1f}→{T["D"]["oos"]:.0f}%', ['범위 밖 질문', '처리율']),
      (f'+{acc_dc:.1f}%p', ['재확인 후 정확도', 'C→D · 유의'])]
ty4 = hy + hh + 4; th4 = 36; ktw = (iw - 8) / 3
for i, (num, lab) in enumerate(KT):
    kx = lx + 5 + i * (ktw + 4)
    box(kx, ty4, ktw, th4, fill=BG, r=2, name=f'S4-T핵심{i+1}-배경')
    text(kx + 2, ty4 + 3, ktw - 4, 13, num, size=fit(num, ktw - 5, 28), font=F_BLK, color=TALK, align='c', anchor='m', check=False, name=f'S4-T핵심{i+1}-수치')
    text(kx + 2, ty4 + 18, ktw - 4, 15, lab, size=13, font=F_SEMI, color=INK, align='c', ls=1.1, name=f'S4-T핵심{i+1}-설명')
text(lx + 5, CY + CH - 22, iw, 18, [[('※ ', {}), ('기존(A) 대비 전체 정확도 차이(+' + f'{acc_da:.1f}' + '%p)는 통계적으로 유의하지 않음', {'font': F_XB, 'color': INK})],
                                     '→ 정확도를 유지하며 비용 절감'], size=12.5, color=SUB, anchor='m', ls=1.15, name='S4-TALK-주의')
# PICK
rx = M + CW2 + 5
card(rx, CY, CW2, CH, 'S4-PICK-카드')
head(rx + 5, CY + 4, iw, 'PICK', PICK, 'R3 하이브리드 추천', 'S4-PICK', size=17)
text(rx + 5, CY + 4, iw, 7.5, '독립 가상 학습자 30명 · 5가지 방식', size=12, color=SUB, align='r', anchor='m', check=False, name='S4-PICK-조건')
text(rx + 5, CY + 14.5, iw, 6, 'NDCG@5 = 상위 5개 추천의 순위 적합도 (정확도가 아님)', size=12, font=F_SEMI, color=SUB, check=False, name='S4-PICK-지표')
ORDER = [('Random', '무작위', GREY), ('R2', 'R2 이력', GREY), ('R1', 'R1 태그(기존)', '#6B7390'), ('BM25', 'BM25 텍스트', GREY), ('R3', 'R3 하이브리드', PICK)]
bx0 = rx + 44; bwm = iw - 39 - 22
for i, (k, lab, col) in enumerate(ORDER):
    by = CY + 23 + i * 10.6; v = nd[k]; big = k == 'R3'
    text(rx + 5, by, 37, 9, lab, size=14, font=(F_XB if big else F_SEMI), color=(PICK if big else INK), align='r', anchor='m', check=False, name=f'S4-P-{k}-이름')
    box(bx0, by + 1.2, bwm, 6.6, fill='#EEF0F5', name=f'S4-P-{k}-바탕')
    box(bx0, by + 1.2, bwm * v / 100, 6.6, fill=col, name=f'S4-P-{k}-막대')
    lo, hi = float(g4[k]['ci_lo']) * 100, float(g4[k]['ci_hi']) * 100
    arrow(bx0 + bwm * lo / 100, by + 4.5, bx0 + bwm * hi / 100, by + 4.5, color=INK, lw=0.25, head=False, name=f'S4-P-{k}-신뢰구간')
    text(bx0 + bwm + 2, by, 20, 9, f'{v:.1f}%', size=(16 if big else 14), font=(F_BLK if big else F_SEMI), color=(PICK if big else INK), anchor='m', check=False, name=f'S4-P-{k}-값')
py4 = CY + 23 + 5 * 10.6 + 3; ph4 = CY + CH - 24 - py4; w1 = iw * 0.58
box(rx + 5, py4, w1, ph4, fill=PICK_LT, r=2.5, name='S4-P대표-배경')
text(rx + 10, py4 + 2, w1 - 10, 20, f'+{nd["R3"]-nd["R1"]:.1f}%p', size=44, font=F_BLK, color=PICK, anchor='m', check=False, name='S4-P대표-수치')
text(rx + 10, py4 + 23, w1 - 10, ph4 - 25, [f'기존 태그(R1) {nd["R1"]:.1f}% → R3 {nd["R3"]:.1f}%', [('통계적으로 유의', {'font': F_XB, 'color': PICK})]],
     size=13, font=F_SEMI, ls=1.15, name='S4-P대표-설명')
w2 = iw - w1 - 4; x2_ = rx + 5 + w1 + 4
box(x2_, py4, w2, ph4, fill=BG, r=2.5, name='S4-P제거-배경')
text(x2_ + 4, py4 + 2, w2 - 8, 14, f'{mm(txt_drop)}%p', size=fit(f'{mm(txt_drop)}%p', w2 - 9, 28), font=F_BLK, color=RED, anchor='m', check=False, name='S4-P제거-수치')
text(x2_ + 4, py4 + 17, w2 - 8, ph4 - 18, ['텍스트 요소를 빼면', [('(유의) → 핵심은 텍스트', {'font': F_XB})]], size=12.5, font=F_SEMI, ls=1.15, name='S4-P제거-설명')
text(rx + 5, CY + CH - 22, iw, 18, [[('※ ', {}), (f'BM25 단독 대비 우위(+{nd["R3"]-nd["BM25"]:.1f}%p)와 태그·이력의 독립적 기여는', {'font': F_XB, 'color': INK})],
                                     [('통계적으로 유의하지 않음', {'font': F_XB, 'color': INK}), ('  ·  막대의 선은 95% 신뢰구간', {})]], size=12.5, color=SUB, anchor='m', ls=1.15, name='S4-PICK-주의')
say(s, 80, '연구성과 — 측정하고, 발견하고, 개선하다',
    '오늘 발표의 핵심입니다. 저희는 측정하고, 문제를 발견하고, 고친 뒤 다시 검증했습니다.\n'
    f'TALK는 가상 질문 160개를 네 가지 방식으로 비교했습니다. 필요한 지식만 고르는 분기형 선별은 비용을 크게 줄였지만, 답할 수 있는 질문을 거절하는 비율이 {fr["C"]:.1f}퍼센트까지 늘어나는 부작용이 드러났습니다.\n'
    f'그래서 근거가 부족할 때만 다시 확인하는 조건부 재확인을 넣었고, 잘못된 거절은 {fr["D"]:.1f}퍼센트로 줄고 정확도는 {acc_dc:.1f}퍼센트포인트 유의하게 올랐습니다.\n'
    f'최종 방식은 기존보다 질문당 비용을 {cut_AD:.1f}퍼센트 줄였고, 범위 밖 질문 처리율은 {T["A"]["oos"]:.1f}에서 100퍼센트가 됐습니다. 다만 기존 대비 전체 정확도 차이는 통계적으로 유의하지 않아, 정확도를 유지하면서 비용을 줄였다고 말씀드립니다.\n'
    f'PICK은 독립 가상 학습자 30명으로 다섯 가지 방식을 비교했습니다. 추천 순위 적합도인 NDCG@5가 기존 태그 방식 {nd["R1"]:.1f}에서 R3 {nd["R3"]:.1f}퍼센트로, {nd["R3"]-nd["R1"]:.1f}퍼센트포인트 유의하게 높아졌습니다.\n'
    f'텍스트 요소를 빼면 {abs(txt_drop):.1f}퍼센트포인트 떨어져, 핵심은 텍스트였습니다. 반면 BM25 단독 대비 우위와 태그·이력의 독립적 기여는 유의하지 않았고, 이 한계도 그대로 보고합니다.')

# ═════════════ SLIDE 05. 실제 작동하는 W-SSUP ═════════════
s = new_slide()
frame(5, 'SERVICE', '실제 작동하는 W-SSUP', '지금 배포되어 있는 휴대폰 화면입니다', kcol=VIEW)
PHH = 98; PHW = PHH * 1170 / 1585; pg = 7
SCR = [('screen_talk_mobile_crop.png', 'TALK  답변 · 출처', TALK), ('screen_pick_mobile_crop.png', 'PICK  추천 근거 · 점수', PICK),
       ('screen_view_mobile_crop.png', 'VIEW  길찾기 · 사진 신고', VIEW)]
for i, (fn, lab, col) in enumerate(SCR):          # 이 세 화면 자리는 서비스 소개 영상(30초)으로 바꿔 넣을 수 있는 영역
    x_ = M + 1.5 + i * (PHW + pg)
    phone(fn, x_, 37, PHH, f'S5-영상대체영역-화면{i+1}')
    w_ = tw_mm(lab, 13, F_XB) + 5
    chip(x_ + PHW / 2 - w_ / 2, 37 + PHH + 3.5, lab, col, size=13, name=f'S5-화면{i+1}-이름')
jx = M + 1.5 + 3 * (PHW + pg) + 1; jw = W - M - jx
card(jx, 35, jw, 46, 'S5-언어-카드')
text(jx + 5, 37, jw - 10, 24, [[('6', {}), ('개 언어', {'size': 22, 'font': F_XB})]], size=56, font=F_BLK, color=TALK, anchor='m', check=False, name='S5-언어-수치')
text(jx + 5, 63, jw - 10, 14, ['한국어 · 영어 · 중국어', '일본어 · 인도네시아어 · 베트남어'], size=12.5, font=F_SEMI, color=SUB, ls=1.1, name='S5-언어-목록')
card(jx, 85, jw, 62, 'S5-일본어-카드')
text(jx + 5, 88, jw - 10, 8, '일본어 오류 발견 → 개선', size=15, font=F_XB, color=NAVY, check=False, name='S5-일본어-제목')
text(jx + 5, 98, jw - 10, 17, [[(f'{ja_b:.1f}', {'color': SUB, 'size': 19}), (' → ', {'size': 16, 'color': SUB}), (f'{ja_a:.1f}%', {})]], size=29, font=F_BLK, color=TALK, anchor='m', check=False, name='S5-일본어-수치')
text(jx + 5, 117, jw - 10, 28, ['일본어 정답률 · 6개 언어 병렬 평가', '같은 문항 재측정(독립 검증 아님)'], size=11.5, color=SUB, ls=1.15, name='S5-일본어-설명')
VB = [(f'{view_p}/{view_t}', 'VIEW 기능검증', VIEW), (f'{reg_p}/{reg_t}', '자동 회귀 테스트', NAVY), ('60/60', '휴대폰 화면 점검', NAVY)]
by5 = 152; bh5 = H - 10 - by5
card(M, by5, W - 2 * M, bh5, 'S5-검증-띠')
text(M + 6, by5, 30, bh5, '검증', size=15, font=F_XB, color=NAVY, anchor='m', check=False, name='S5-검증-제목')
vw5 = (W - 2 * M - 40) / 3
for i, (num, lab, col) in enumerate(VB):
    x_ = M + 36 + i * vw5
    nw = tw_mm(num, 28, F_BLK)
    text(x_, by5, nw + 2, bh5, num, size=28, font=F_BLK, color=col, anchor='m', check=False, name=f'S5-검증{i+1}-수치')
    text(x_ + nw + 5, by5, vw5 - nw - 8, bh5, lab, size=14.5, font=F_SEMI, color=INK, anchor='m', name=f'S5-검증{i+1}-이름')
say(s, 45, '서비스 구현 — 실제 작동하는 W-SSUP',
    '(영상 재생 전) 실제 서비스가 작동하는 모습을 보시겠습니다.\n'
    '(영상 30초 동안) TALK는 답변과 함께 출처를 보여주고, 여섯 개 언어를 지원합니다. PICK은 추천 이유와 점수를 함께 보여줍니다. VIEW는 길을 안내하고, 사진 한 장으로 불편을 신고합니다.\n'
    f'(영상 뒤) 여섯 개 언어 평가에서 일본어만 낮게 나온 오류를 찾아 고쳤고, 일본어 정답률은 {ja_b:.1f}에서 {ja_a:.0f}퍼센트가 됐습니다. 기능검증과 자동 테스트도 통과했습니다.',
    alt='실제 배포 중인 휴대폰 화면입니다. TALK는 답변과 출처를, PICK은 추천 이유와 점수를, VIEW는 길찾기와 사진 불편신고를 제공합니다.\n'
        '여섯 개 언어를 지원하는데, 병렬 평가에서 일본어만 낮게 나온 오류를 발견했습니다. 번역된 근거 없음 표시를 인식하지 못한 것이 원인이었고, '
        f'고친 뒤 같은 문항으로 다시 측정해 일본어 정답률이 {ja_b:.1f}에서 {ja_a:.0f}퍼센트로 올랐습니다.\n'
        f'VIEW 기능검증은 {view_t}개 중 {view_p}개, 자동 회귀 테스트 {reg_t}개와 휴대폰 화면 점검 60개는 모두 통과했습니다.')

# ═════════════ SLIDE 06. 연구실을 넘어 실제 현장으로 ═════════════
s = new_slide()
frame(6, 'FIELD', '연구실을 넘어 실제 현장으로', '현장 성과는 AI 성능평가와 별개인 연수원 운영 실적입니다', kcol=VIEW)
cg = 5; cw3 = (W - 2 * M - 2 * cg) / 3; CY6, CH6 = 34, 100; PH6 = 66
CASES = [('CASE 01', '현장 안전관리', VIEW, '위험요인 11건 발굴 → 11건 개선', 'W-SSUP 활용 위험신고 캠페인 · 온·오프라인 전체 성과'),
         ('CASE 02', '피지컬 AI', TALK, '안내로봇에 서비스 설계 모델 적용', '제조AI 교육센터 · 로봇 개발·직접 연동은 아님'),
         ('CASE 03', 'AI 인력양성', PICK, '6회 운영 · 56명 수료', 'AI 업무자동화 연수에 개발사례 활용 · 과정 전체 실적')]
for i, (cno, ttl, col, key, scope) in enumerate(CASES):
    cx = M + i * (cw3 + cg)
    card(cx, CY6, cw3, CH6, f'{cno}-카드')
    box(cx, CY6, cw3, 10, fill=col, r=2.5, name=f'{cno}-머리')
    text(cx + 4, CY6, cw3 - 8, 10, [[(cno + '   ', {'font': F_BLK, 'size': 12}), (ttl, {})]], size=15, font=F_XB, color=WHITE, anchor='m', check=False, name=f'{cno}-제목')
    py_ = CY6 + 10; pxw = cw3; px_ = cx
    if i == 0:
        bw_ = (pxw - 1.5) / 2
        picture(os.path.join(A, 'field-stair-before.png'), px_, py_, bw_, PH6, name='CASE01-개선전')
        picture(os.path.join(A, 'field-stair-after.png'), px_ + bw_ + 1.5, py_, bw_, PH6, name='CASE01-개선후')
        chip(px_ + 2, py_ + 2, '개선 전', RED, size=12, name='CASE01-개선전표시')
        chip(px_ + bw_ + 3.5, py_ + 2, '개선 후', VIEW, size=12, name='CASE01-개선후표시')
    elif i == 1:
        rp = fit_blur(os.path.join(A, 'field-robot-crop.jpg'), pxw / PH6, os.path.join(HERE, '_robot_fit_ppt.png'), inset=0, scale=1.0)
        picture(rp, px_, py_, pxw, PH6, name='CASE02-안내로봇')
    else:
        picture(os.path.join(A, 'field-training.jpg'), px_, py_, pxw, PH6, name='CASE03-연수현장')
    text(cx + 5, py_ + PH6 + 3, cw3 - 10, 10, key, size=fit(key, cw3 - 11, 19, F_BLK), font=F_BLK, color=col, anchor='m', check=False, name=f'{cno}-핵심')
    text(cx + 5, py_ + PH6 + 14, cw3 - 10, 7, scope, size=11.5, color=SUB, anchor='m', name=f'{cno}-범위')
RY6 = CY6 + CH6 + 3.5; RH6 = 15
hw = (W - 2 * M - 5) / 2
card(M, RY6, hw, RH6, '확산-카드')
cwx = chip(M + 4, RY6 + 3.5, '확산 가능성', NAVY, size=12, h=8, name='확산-표시')
text(M + 4 + cwx + 4, RY6, hw - cwx - 12, RH6, '기관별 데이터만 바꾸면 다른 교육기관에 적용 가능 (설계상 · 미검증)', size=12.5, font=F_SEMI, anchor='m', ls=1.05, name='확산-본문')
lx6 = M + hw + 5
card(lx6, RY6, hw, RH6, '한계-카드')
cwx = chip(lx6 + 4, RY6 + 3.5, '연구 한계', RED, size=12, h=8, name='한계-표시')
text(lx6 + 4 + cwx + 4, RY6, hw - cwx - 12, RH6, '가상 데이터·AI 판정자 기반 평가 → 실제 이용자 대상 검증 필요', size=12.5, font=F_SEMI, anchor='m', ls=1.05, name='한계-본문')
QY = RY6 + RH6 + 3.5; QH = H - 9.5 - QY
box(M, QY, W - 2 * M, QH, fill=NAVY, r=2.5, name='맺음말-배경'); box(M, QY, 1.8, QH, fill=GOLD, name='맺음말-선')
text(M + 8, QY, 240, QH, [[('AI를 활용하기 위해 문제를 찾은 것이 아니라,', {'color': WHITE})], [('실제 현장의 문제를 해결하기 위해 AI를 활용했습니다.', {'color': GOLD})]],
     size=16.5, font=F_XB, anchor='m', ls=1.15, name='맺음말')
qs = QH - 3
qx = W - M - 4 - qs - 34
box(qx, QY + 1.5, qs, qs, fill=WHITE, r=1, name='QR-배경')
SH.add_picture(os.path.join(A, 'qr_w-ssup.png'), Mm(qx + 0.8), Mm(QY + 2.3), Mm(qs - 1.6), Mm(qs - 1.6)).name = 'QR'
text(qx + qs + 2.5, QY, 34, QH, [[('지금 써보기', {'font': F_XB, 'color': GOLD, 'size': 13})], 'w-ssup-gpt54', '.vercel.app'], size=10, color=PALE, anchor='m', ls=1.05, check=False, name='QR-설명')
say(s, 60, '현장 적용 — 연구실을 넘어 실제 현장으로',
    'W-SSUP은 연구실을 넘어 세 가지 현장에 쓰였습니다.\n'
    '첫째, W-SSUP을 활용한 위험신고 캠페인에서 온·오프라인을 합쳐 위험요인 11건을 찾아 모두 개선했습니다.\n'
    '둘째, 제조AI 교육센터 안내로봇에 W-SSUP의 서비스 설계 모델을 적용했습니다. 로봇을 개발하거나 직접 연동한 것은 아닙니다.\n'
    '셋째, AI 업무자동화 연수에서 개발사례를 교육에 활용했고, 이 과정은 6회 운영되어 56명이 수료했습니다.\n'
    '이 구조는 기관별 데이터만 바꾸면 다른 교육기관에도 적용할 수 있게 설계했습니다. 다만 가상 데이터와 AI 판정자로 평가했다는 한계가 있어, 실제 이용자를 대상으로 한 검증을 이어가겠습니다.\n'
    'AI를 활용하기 위해 문제를 찾은 것이 아니라, 실제 현장의 문제를 해결하기 위해 AI를 활용했습니다. 감사합니다.')

prs.save(OUT)
print('saved', OUT)
for w_ in WARN: print('⚠', w_)

# ───────── 압축 대본(.md) ─────────
def secs(t):
    t = re.sub(r'\([^)]*\)', '', t)                      # (영상 재생 전) 같은 지시문은 읽지 않음
    n = len(re.findall(r'[가-힣]', t)) + sum(len(d) * 1.6 for d in re.findall(r'\d+', t)) + len(re.findall(r'[A-Za-z]+', t)) * 2.5
    return n / 5.5                                        # 분당 330음절
L = ['# W-SSUP 2026 WE-AX CHALLENGE 본선 발표 압축 대본 (5분 이내)', '',
     '- 압축본 PPT(W-SSUP_WE-AX_본선발표_압축본.pptx)에 맞춘 대본입니다. 슬라이드 노트에도 같은 내용이 들어 있습니다.',
     '- 목표 280초(4분 40초) + 여유 20초. 예상 시간은 분당 330음절 기준 추정이며, 실제로 소리 내어 읽으며 맞춰 주세요.',
     '- 5장은 서비스 소개 영상(30초, 별도 제작 예정)이 있을 때와 없을 때 문구를 나눴습니다.', '']
tot = 0
for i, (sec, title, body, alt) in enumerate(NOTES, 1):
    if alt:
        vid = 30; est_v = vid + secs(re.sub(r'\(영상 30초 동안\)[^\n]*', '', body)); est = secs(alt)
        L += [f'## {i}. {title}  —  목표 {sec}초 (영상 30초 포함)', '', '### 영상이 있을 때', '']
        L += [p for para in body.split('\n') for p in (para, '')]
        L += [f'> 예상: 말 {est_v - vid:.0f}초 + 영상 30초 = {est_v:.0f}초. "(영상 30초 동안)" 문구는 영상에 소리가 없을 때만 설명으로 읽습니다.', '',
              '### 영상 없이 발표할 때', '']
        L += [p for para in alt.split('\n') for p in (para, '')]
        L += [f'> 예상: {est:.0f}초', '']
        tot += max(est, est_v)
    else:
        est = secs(body); tot += est
        L += [f'## {i}. {title}  —  목표 {sec}초 / 예상 {est:.0f}초', '']
        L += [p for para in body.split('\n') for p in (para, '')]
L += ['---', '', f'**합계: 목표 {sum(n[0] for n in NOTES)}초 / 예상 약 {tot:.0f}초** (슬라이드 전환·호흡 포함 시 5분 이내)', '',
      '## 말할 때 꼭 지킬 표현', '',
      '- NDCG@5는 "정확도"가 아니라 "추천 순위 적합도"라고 말합니다.',
      '- TALK 전체 정확도는 "기존 대비 유의한 차이 없음 — 정확도를 유지하면서 비용을 줄였다"고 말합니다.',
      '- 잘못된 거절률 10.9% → 4.3%는 분기형 선별(C)에서 조건부 재확인(D)으로 고친 결과입니다(전체 지식 입력 A는 0%).',
      '- 위험요인 11건은 온·오프라인 캠페인 전체 성과, 56명은 연수과정 전체 수료 실적, 안내로봇은 설계 모델 적용(개발·직접 연동 아님)입니다.',
      '- 일본어 88.3% → 95.0%는 같은 문항을 다시 잰 결과입니다(독립 검증 아님). 다른 다국어 실험 수치와 섞어 말하지 않습니다.', '']
open(SCRIPT_MD, 'w', encoding='utf-8').write('\n'.join(L))
print('대본 예상', round(tot), '초', [round(secs(n[3] or n[2])) for n in NOTES])
