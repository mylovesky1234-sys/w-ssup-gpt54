# -*- coding: utf-8 -*-
"""W-SSUP 본선 발표 본문 2~6장 수정안 — 업체 발표자료 디자인 톤 그대로, 포스터 문구·요소 반영.

- 표지(1장)는 디자이너가 수정 → 이 파일 1장은 업체 표지 그림을 자리표시로만 넣음(scratchpad 원본이 있을 때).
- 2~6장: 업체 구성·톤(옅은 회색 배경, 흰 카드, 파랑 강조, 오른쪽 위 큰 숫자) + A0 포스터 문구 12곳 반영.
- 수치는 08_발표용_그래프 CSV(포스터와 같은 원자료)에서 읽고 assert로 확인.
- 실행: python3 build_body.py → ../W-SSUP_WE-AX_본선발표_본문수정안.pptx
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'build_ppt_v4.py'), encoding='utf-8').read()
exec(compile(_src.split('# ═════════════ 1. 표지')[0], 'build_ppt_v4_head', 'exec'))

OUT = os.path.join(ROOT, 'W-SSUP_WE-AX_본선발표_본문수정안.pptx')
B, BLT, GH, B2 = '#0C6DF0', '#E8F1FE', '#E4E6EA', '#3D8BF5'
INK, SUB, MUTE, LINE, BG, CARD2 = '#1E1F22', '#5F6672', '#8A909A', '#E6E8EC', '#F6F6F6', '#F3F4F6'
TALK, TALK_LT = B, BLT
PICK, PICK_LT, VIEW, VIEW_LT, DARK, RED = '#8B3DFF', '#F1E9FF', '#12B76A', '#E5F7EE', '#2B2F36', '#E0245E'
COVER = os.environ.get('COVER_PNG', '')

def frame(no, title_runs, sub, footer=True):
    box(0, 0, W, H, fill=BG, name='배경')
    text(M, 10, 250, 14, [title_runs], size=28, font=F_XB, color=INK, check=False, name='제목')
    text(M, 24.5, 260, 8, sub, size=14.5, font=F_SEMI, color=SUB, name='부제')
    num = f'{no - 1:02d}'
    text(W - M - 58, 6.5, 60, 24, num, size=54, font=F_BLK, color=GH, align='r', check=False, name='큰숫자-그림자')
    text(W - M - 62, 5.5, 60, 24, num, size=54, font=F_BLK, color=B, align='r', check=False, name='큰숫자')
    if footer:
        text(W - M - 150, H - 8, 150, 5, f'W-SSUP   생성형 AI 기반 교육·연수 통합지원 서비스    {no} / 6', size=10, color=SUB, align='r', check=False, name='쪽번호')

def wcard(x, y, w, h, name, fill=WHITE):
    return box(x, y, w, h, fill=fill, line=LINE, lw=0.3, r=3, name=name)

def takeaway(y, runs, name='핵심문장'):
    shape(MSO_SHAPE.OVAL, M, y + 1.4, 4.6, 4.6, '#C9DDFB', name=name + '-점1')
    shape(MSO_SHAPE.OVAL, M + 3.4, y + 1.4, 4.6, 4.6, B, name=name + '-점2')
    text(M + 10.5, y, 220, 7.5, [runs], size=17, font=F_XB, color=INK, anchor='m', check=False, name=name)

def tag(x, y, label, fill=B, size=12, h=7.5, color=WHITE, name=None, pad=3):
    w = tw_mm(label, size, F_XB) + pad * 2
    box(x, y, w, h, fill=fill, r=1.8, name=(name or label) + '-배경')
    text(x, y, w, h, label, size=size, font=F_XB, color=color, align='c', anchor='m', check=False, name=name or label)
    return w

def numdot(x, y, n, col, d=6.5, name='번호'):
    shape(MSO_SHAPE.OVAL, x, y, d, d, col, name=f'{name}{n}-원')
    text(x, y, d, d, str(n), size=11.5, font=F_XB, color=WHITE, align='c', anchor='m', check=False, name=f'{name}{n}')

# ═════════════ 1. 표지 (디자이너 수정 예정 → 자리표시) ═════════════
s = new_slide()
if COVER and os.path.exists(COVER):
    SH.add_picture(COVER, 0, 0, Mm(W), Mm(H)).name = '표지-자리표시(업체 표지)'
else:
    box(0, 0, W, H, fill=BG, name='배경')
    text(0, 80, W, 20, '표지 : 디자이너 수정본으로 교체', size=24, font=F_XB, color=MUTE, align='c', check=False, name='표지-자리표시')
notes(s, 20, '표지는 디자이너 수정본으로 교체합니다.')

# ═════════════ 2. 왜 W-SSUP인가 ═════════════
s = new_slide()
frame(2, [('왜 ', {}), ('W-SSUP', {'color': B}), ('인가', {})], '연간 약 3만 명 연수생이 겪는 세 가지 불편에서 출발했습니다')
CW = (W - 2 * M - 12) / 3
COL = [('TALK', TALK, TALK_LT, '반복 행정문의 · 언어 장벽', '"수료 기준이 어떻게 되나요?"', 'screen_talk_mobile.png', 0.165,
        [('493', '건', '문의 이력 · 반복 유형 20개'), ('6', '개 언어', '기존 안내는 한국어만')]),
       ('PICK', PICK, PICK_LT, '223개 과정 중 맞는 과정 찾기', '"품질 역량을 키우고 싶어요"', 'screen_pick_mobile.png', 0.135,
        [('223', '개', '2026 연간과정 · 직무 태그 14종')]),
       ('VIEW', VIEW, VIEW_LT, '넓은 캠퍼스 길찾기 · 위험요인 신고', '"멀티탭이 너무 더러워요"', 'screen_view_report_mobile.png', 0.12,
        [('8', '곳', '건물 길찾기 · 사진 한 장 신고')])]
for i, (tg, col, lt, prob, q, scr, top, nums) in enumerate(COL):
    x, y = M + i * (CW + 6), 38
    wcard(x, y, CW, 128, f'{tg}-카드')
    cw_ = tag(x + 6, y + 6, tg, col, size=14, h=8.5, name=f'{tg}-태그')
    text(x + 6 + cw_ + 3, y + 6, CW - cw_ - 15, 8.5, prob, size=fit(prob, CW - cw_ - 15, 15, F_XB, 12), font=F_XB, color=INK, anchor='m', check=False, name=f'{tg}-불편')
    box(x + 6, y + 18.5, CW - 12, 11, fill=lt, r=5.5, name=f'{tg}-질문-배경')
    text(x + 6, y + 18.5, CW - 12, 11, q, size=14, font=F_XB, color=col, align='c', anchor='m', check=False, name=f'{tg}-질문')
    box(x + 6, y + 33, CW - 12, 60, fill=WHITE, line=LINE, lw=0.3, r=2, name=f'{tg}-화면-테두리')
    crop_pic(os.path.join(A, scr), x + 6.4, y + 33.4, CW - 12.8, 59.2, top=top, name=f'{tg}-화면')
    nx = x + 6
    for big, unit, lab in nums:
        wb_ = tw_mm(big, 34, F_BLK); wu = tw_mm(unit, 15, F_XB)
        text(nx, y + 96, wb_ + 1, 15, big, size=34, font=F_BLK, color=col, check=False, name=f'{tg}-숫자{big}')
        text(nx + wb_ + 0.8, y + 102.5, wu + 2, 7, unit, size=15, font=F_XB, color=col, check=False, name=f'{tg}-단위{big}')
        lw_ = fit(lab, (CW - 12) / len(nums) - 2, 12, F_SEMI, 10)
        text(nx, y + 113, (CW - 12) / len(nums), 6, lab, size=lw_, font=F_SEMI, color=SUB, check=False, name=f'{tg}-설명{big}')
        nx += (CW - 12) / len(nums)
takeaway(176, [('연수생의 불편이 ', {}), ('기능', {'color': B}), ('이 됐다', {})])
notes(s, 50, '연수원에는 연간 약 3만 명이 옵니다. 반복 행정문의, 223개 과정 중 맞는 과정 찾기, 넓은 캠퍼스 길찾기와 위험요인 신고. 이 세 가지 불편이 각각 TALK, PICK, VIEW가 됐습니다.')

# ═════════════ 3. 어떻게 구현했는가 ═════════════
s = new_slide()
frame(3, [('어떻게 ', {'color': B}), ('구현했는가', {})], '실제 질문 하나가 지나가는 길로 보는 TALK · PICK · VIEW 핵심 설계')
COL3 = [('TALK', TALK, TALK_LT, '지어내지 않는 질의응답', '"수료 기준이 어떻게 되나요?"',
         [('분야 분류', '11개 분야 중 최대 2개 · 범위 밖은 표준 안내'), ('필요한 지식만 선별', '근거 있으면 답변 + 출처'),
          ('근거 없을 때만 재확인', '전체 지식으로 1회만'), ('없으면 문의처 안내', '지어내지 않음')], ['비용 절감 · 빠른 응답', '지어내지 않음']),
        ('PICK', PICK, PICK_LT, '근거를 공개하는 추천', '"품질 역량을 키우고 싶어요"',
         [('자연어 요청', '원하는 것을 말로 입력'), ('조건 추출', 'AI가 업종·직무 추출'),
          ('세 점수 합산', '가중 합산으로 상위 3개 추천'), ('추천 근거 공개', '점수 구성을 화면에 표시')], None),
        ('VIEW', VIEW, VIEW_LT, '사람이 확인하는 신고', '"멀티탭이 너무 더러워요"',
         [('길찾기', '건물 8곳 고정 경로, 6개 언어'), ('사진 한 장', '불편한 곳을 찍어 신고'),
          ('AI 유형 분류', '멀티모달 AI가 유형 제안'), ('확인·수정 후 접수', '최종 판단은 사람이')], ['AI가 틀려도', '사람이 바로 고칠 수 있게'])]
for i, (tg, col, lt, ttl, q, steps, why) in enumerate(COL3):
    x, y = M + i * (CW + 6), 38
    wcard(x, y, CW, 114, f'{tg}-카드')
    cw_ = tag(x + 6, y + 6, tg, col, size=14, h=8.5, name=f'{tg}-태그')
    text(x + 6 + cw_ + 3, y + 6, CW - cw_ - 15, 8.5, ttl, size=16, font=F_XB, color=INK, anchor='m', check=False, name=f'{tg}-제목')
    box(x + 6, y + 18.5, CW - 12, 10, fill=lt, r=5, name=f'{tg}-질문-배경')
    text(x + 6, y + 18.5, CW - 12, 10, q, size=13, font=F_XB, color=col, align='c', anchor='m', check=False, name=f'{tg}-질문')
    for k, (st, de) in enumerate(steps):
        yy = y + 33 + k * 13.2
        numdot(x + 7, yy + 0.8, k + 1, col, name=f'{tg}-단계')
        text(x + 17, yy - 0.3, CW - 23, 6.5, st, size=14.5, font=F_XB, color=INK, check=False, name=f'{tg}-단계{k+1}')
        text(x + 17, yy + 5.8, CW - 23, 5.5, de, size=fit(de, CW - 23, 11.5, F_SEMI, 9.5), font=F_SEMI, color=SUB, check=False, name=f'{tg}-단계{k+1}-설명')
        if k < 3: arrow(x + 17, yy + 12.2, x + CW - 6, yy + 12.2, color=LINE, lw=0.25, head=False, dash=True, name=f'{tg}-단계{k+1}-선')
    yb = y + 88.5
    box(x + 6, yb, CW - 12, 20, fill=CARD2, r=2, name=f'{tg}-하단-배경')
    if why:
        text(x + 10, yb, 18, 20, ['설계', '이유'], size=13, font=F_XB, color=col, anchor='m', ls=1.15, check=False, name=f'{tg}-설계이유-라벨')
        text(x + 30, yb, CW - 40, 20, why, size=14, font=F_XB, color=INK, anchor='m', ls=1.2, check=False, name=f'{tg}-설계이유')
    else:
        bx, bw_ = x + 11, CW - 22
        for (lab, wt, c_) in (('태그', 0.3, '#9AA3B2'), ('이력', 0.2, '#5B6472'), ('텍스트', 0.5, PICK)):
            box(bx, yb + 3.5, bw_ * wt - 0.4, 5.5, fill=c_, name=f'PICK-가중치-{lab}'); bx += bw_ * wt
        text(x + 11, yb + 11, CW - 22, 7, [[('태그 0.3', {'color': '#7B8494'}), (' + 이력 0.2', {'color': '#4B5563'}), (' + 텍스트 0.5', {'color': PICK})]],
             size=14, font=F_XB, align='c', check=False, name='PICK-가중치')
# 수행 절차 · 산학협력 (포스터 '수행 절차'와 같은 내용)
ya = 156
box(M, ya, W - 2 * M, 15, fill=WHITE, line=LINE, lw=0.3, r=2.5, name='절차-배경')
text(M + 5, ya, 26, 15, ['수행 절차', '산학협력'], size=11.5, font=F_XB, color=B, anchor='m', ls=1.15, check=False, name='절차-라벨')
STEPS = [('현장 요구 발굴', '연수원'), ('연구지도 정기 6회', '지도교수'), ('설계→실험→재검증', '연구팀'), ('현장 적용·피드백', '연수원')]
sx0 = M + 33; sw = (W - M - 4 - sx0 - 3 * 6) / 4
for k, (a_, b_) in enumerate(STEPS):
    x = sx0 + k * (sw + 6)
    box(x, ya + 2.5, sw, 10, fill=CARD2 if k % 3 else BLT, r=1.8, name=f'절차{k+1}-배경')
    text(x + 3, ya + 2.5, 15, 10, f'0{k+1}', size=12, font=F_BLK, color=B, anchor='m', check=False, name=f'절차{k+1}-번호')
    text(x + 13, ya + 2.5, sw - 15, 10, [[(a_, {'font': F_XB, 'color': INK}), (f'  {b_}', {'font': F_SEMI, 'color': SUB, 'size': 10.5})]],
         size=fit(a_ + '  ' + b_, sw - 16, 12, F_XB, 9.5), anchor='m', check=False, name=f'절차{k+1}')
    if k < 3: text(x + sw, ya + 2.5, 6, 10, '›', size=16, font=F_XB, color=B, align='c', anchor='m', check=False, name=f'절차화살표{k+1}')
takeaway(176, [('필요한 지식만 고르고', {'color': B}), (', 추천은 근거를 보여 주고, 판단은 사람이', {})])
notes(s, 60, 'TALK는 질문 분야를 먼저 나누고 필요한 지식만으로 답합니다. 근거가 없을 때만 전체 지식으로 한 번 더 확인하고, 그래도 없으면 지어내지 않고 문의처를 안내합니다. '
      'PICK은 태그·이력·텍스트 세 점수를 합산해 추천하고 근거를 보여 줍니다. VIEW는 사진 한 장으로 신고하면 AI가 유형을 제안하고 사람이 확인합니다. '
      '연구는 연수원 현장 요구에서 시작해 지도교수 정기 연구지도 6회를 거쳐 다시 현장에 적용했습니다. 세부 아키텍처는 부록에 있습니다.')

# ═════════════ 4. 측정하고, 발견하고, 개선하다 ═════════════
s = new_slide()
frame(4, [('측정하고, 발견하고, ', {}), ('개선하다', {'color': B})], '부작용까지 측정해서 고쳤습니다 · 세부 통계는 A0 포스터')
LX, LY, LW, LH = M, 38, 156, 98
wcard(LX, LY, LW, LH, '비용-카드')
tag(LX + 6, LY + 6, 'TALK', TALK, size=13, h=8, name='비용-태그')
text(LX + 27, LY + 6, 100, 8, '질문당 비용', size=16, font=F_XB, color=INK, anchor='m', check=False, name='비용-제목')
nw = tw_mm('−50.5', 70, F_BLK)
text(LX + 5, LY + 15, nw + 2, 32, '−50.5', size=70, font=F_BLK, color=B, check=False, name='비용-큰숫자')
text(LX + 6 + nw, LY + 26, 20, 18, '%', size=36, font=F_BLK, color=B, check=False, name='비용-퍼센트')
text(LX + 6 + nw + 19, LY + 25, LW - nw - 31, 20, ['기존 → 운영 방식', '1천 질문 기준'], size=12.5, font=F_SEMI, color=SUB, ls=1.3, check=False, name='비용-비교')
ca, cd = T['A']['cost'], T['D']['cost']
bx0, bwmax = LX + 33, LW - 60
for k, (lab, v, c_) in enumerate((('기존(A)', ca, '#B8C0CC'), ('운영(D)', cd, B))):
    yy = LY + 53 + k * 12
    text(LX + 6, yy, 26, 9, lab, size=12.5, font=F_XB, color=INK, anchor='m', check=False, name=f'비용막대{k+1}-이름')
    box(bx0, yy + 0.8, bwmax * v / ca, 7.4, fill=c_, r=1, name=f'비용막대{k+1}')
    text(bx0 + bwmax * v / ca + 2, yy, 24, 9, f'${v:.2f}', size=14, font=F_BLK, color=c_ if k else SUB, anchor='m', check=False, name=f'비용막대{k+1}-값')
text(LX + 6, LY + 80, LW - 12, 12, [[('정확도 ', {}), (f'{T["A"]["acc"]:.1f}% → {T["D"]["acc"]:.1f}%', {'font': F_XB, 'color': INK}),
                                     ('  ·  응답 ', {}), (f'{T["A"]["ms"]:.2f}초 → {T["D"]["ms"]:.2f}초', {'font': F_XB, 'color': INK})]],
     size=13, font=F_SEMI, color=SUB, anchor='m', check=False, name='비용-정확도')
assert f'{ca:.2f}' == '7.48' and f'{cd:.2f}' == '3.70'
RX = LX + LW + 6; RW = W - M - RX
RC = [('TALK', TALK, '범위 밖 질문 처리', '35/56건', '56/56건', '기존 → 현재 운영 방식 (28문항×2회)', None),
      ('PICK', PICK, '추천 적합도(NDCG@5)', f'{nd["R1"]:.1f}%', f'{nd["R3"]:.1f}%', '기존 태그 → 하이브리드 · 가상 학습자 30명', f'+{nd["R3"]-nd["R1"]:.1f}%p 유의')]
for k, (tg, col, ttl, bef, aft, cap, badge) in enumerate(RC):
    y = LY + k * 51
    wcard(RX, y, RW, 47, f'성과{k+1}-카드')
    cw_ = tag(RX + 6, y + 6, tg, col, size=13, h=8, name=f'성과{k+1}-태그')
    text(RX + 6 + cw_ + 3, y + 6, 100, 8, ttl, size=16, font=F_XB, color=INK, anchor='m', check=False, name=f'성과{k+1}-제목')
    big_pair(RX + 6, y + 17, bef, aft, col, size_b=22, size_a=36, name=f'성과{k+1}')
    text(RX + 6, y + 36.5, RW - 12, 6, cap, size=11.5, font=F_SEMI, color=SUB, check=False, name=f'성과{k+1}-설명')
    if badge:
        bw2 = tw_mm(badge, 11.5, F_XB) + 6
        box(RX + RW - 6 - bw2, y + 6.5, bw2, 7, fill=PICK_LT, r=3.5, name=f'성과{k+1}-유의-배경')
        text(RX + RW - 6 - bw2, y + 6.5, bw2, 7, badge, size=11.5, font=F_XB, color=PICK, align='c', anchor='m', check=False, name=f'성과{k+1}-유의')
assert f1(nd['R1']) == '47.9' and f1(nd['R3']) == '74.4'
# 측정 → 발견 → 개선
SY = 141
STP = [('측정', B, '필요한 지식만 선별해', f'비용 −{cut_AC:.1f}%'), ('발견', RED, '그러나', f'답변 누락이 {T["C"]["fr"]:.1f}%로 증가'),
       ('개선', VIEW, '조건부 재확인으로', f'답변 누락 {T["D"]["fr"]:.1f}%, 정확도 +5.9%p(유의)')]
assert (f'{cut_AC:.1f}', f'{T["C"]["fr"]:.1f}', f'{T["D"]["fr"]:.1f}') == ('69.1', '10.9', '4.3')
SW = (W - 2 * M - 2 * 8) / 3
for k, (lab, col, pre, main) in enumerate(STP):
    x = M + k * (SW + 8)
    wcard(x, SY, SW, 21, f'흐름{k+1}-카드')
    box(x + 4, SY + 6, 16, 9, fill=col, r=4.5, name=f'흐름{k+1}-라벨배경')
    text(x + 4, SY + 6, 16, 9, lab, size=12.5, font=F_XB, color=WHITE, align='c', anchor='m', check=False, name=f'흐름{k+1}-라벨')
    text(x + 24, SY + 2, SW - 27, 17, [[(pre, {'size': 11.5, 'font': F_SEMI, 'color': SUB})], [(main, {})]], size=fit(main, SW - 27, 14, F_XB, 10.5),
         font=F_XB, color=INK, anchor='m', ls=1.2, check=False, name=f'흐름{k+1}-내용')
    if k < 2: text(x + SW, SY, 8, 21, '›', size=22, font=F_XB, color=B, align='c', anchor='m', check=False, name=f'흐름화살표{k+1}')
text(M, 165, W - 2 * M, 5.5, '* 추천 효과의 핵심은 텍스트(자연어 요구) 요소 (제거 시 −13.8%p, 통계적 유의)  ·  비용은 API 공개 단가 기준 추정',
     size=10.5, font=F_SEMI, color=MUTE, check=False, name='각주')
takeaway(176, [('비용은 절반', {'color': B}), (', 정확도는 유지', {})])
notes(s, 70, '비용은 기존 방식 대비 50.5% 줄었습니다. 1천 질문 기준 $7.48에서 $3.70입니다. 정확도는 91.9%에서 95.9%입니다. '
      '범위 밖 질문은 35/56건에서 56/56건 모두 표준 안내로 처리했고, 추천 적합도는 47.9%에서 74.4%로 올랐습니다. '
      '필요한 지식만 선별하자 비용이 69.1% 줄었지만 답변 누락이 10.9%로 늘었고, 조건부 재확인으로 4.3%까지 낮추고 정확도도 5.9%p 회복했습니다.')

# ═════════════ 5. 실제 작동하는 W-SSUP ═════════════
s = new_slide()
frame(5, [('실제 작동하는 ', {'color': B}), ('W-SSUP', {})], '지금 배포되어 있는 휴대폰 화면입니다')
PH5 = 84; PW5 = PH5 * 1170 / 1585; G5 = 6.2
SCR5 = [('TALK', '답변 · 출처', TALK, 'screen_talk_mobile_crop.png'), ('PICK', '추천 근거', PICK, 'screen_pick_mobile_crop.png'),
        ('VIEW', '지도 길찾기', VIEW, 'screen_view_mobile_crop.png'), ('VIEW', '사진 불편신고', VIEW, 'screen_view_report_mobile_crop.png')]
for k, (tg, lab, col, fn) in enumerate(SCR5):
    x = 13.2 + k * (PW5 + G5)
    cw_ = tag(x - 1.2, 37, tg, col, size=12.5, h=7.5, name=f'화면{k+1}-태그', pad=2.5)
    text(x - 1.2 + cw_ + 2, 37, PW5 - cw_, 7.5, lab, size=14, font=F_XB, color=INK, anchor='m', check=False, name=f'화면{k+1}-이름')
    phone(fn, x, 48, PH5, f'화면{k+1}')
QX = 13.2 + 4 * (PW5 + G5) - 1.2
QW = W - M - QX
wcard(QX, 37, QW, 96.5, 'QR-카드')
text(QX, 42, QW, 6, 'LIVE 시연', size=12, font=F_XB, color=B, align='c', check=False, name='QR-라벨')
text(QX, 49, QW, 15, ['지금 바로', '시연합니다'], size=16, font=F_XB, color=INK, align='c', ls=1.15, check=False, name='QR-제목')
qs = min(QW - 10, 33)
SH.add_picture(os.path.join(A, 'qr_w-ssup.png'), Mm(QX + (QW - qs) / 2), Mm(67), Mm(qs), Mm(qs)).name = 'QR'
text(QX, 67 + qs + 2, QW, 6, '휴대폰으로 써보기', size=12, font=F_SEMI, color=SUB, align='c', check=False, name='QR-안내')
text(QX, 67 + qs + 9, QW, 6, 'w-ssup-gpt54.vercel.app', size=fit('w-ssup-gpt54.vercel.app', QW - 4, 11, F_SEMI, 8), font=F_SEMI, color=B, align='c', check=False, name='QR-주소')
VY = 138
box(M, VY, W - 2 * M, 31, fill=WHITE, line=LINE, lw=0.3, r=3, name='검증-배경')
tag(M + 5, VY + 11.5, '검증', B, size=13, h=8, name='검증-라벨')
VV = [('98', '/98', '자동 회귀 테스트', '단위·API 49 + 화면 49', INK), ('30', '/31', 'VIEW 기능 검증', '길찾기 20/20 포함', VIEW),
      ('60', '/60', '휴대폰 화면 점검', '화면 폭 6종 × 10개 항목', INK)]
vx = M + 27; vw = 63
for k, (a_, b_, lab, sub_, col) in enumerate(VV):
    x = vx + k * vw
    wa = tw_mm(a_, 36, F_BLK); wb_ = tw_mm(b_, 18, F_XB)
    text(x, VY + 3, wa + 1, 18, a_, size=36, font=F_BLK, color=col, anchor='m', check=False, name=f'검증{k+1}-값')
    text(x + wa + 0.5, VY + 6, wb_ + 2, 14, b_, size=18, font=F_XB, color=col, anchor='m', check=False, name=f'검증{k+1}-분모')
    text(x, VY + 20.5, vw - 4, 5.5, lab, size=12.5, font=F_XB, color=INK, check=False, name=f'검증{k+1}-이름')
    text(x, VY + 25.5, vw - 4, 5, sub_, size=10, font=F_SEMI, color=MUTE, check=False, name=f'검증{k+1}-설명')
# 다국어 (포스터 실험 성과)
mx = vx + 3 * vw + 1
box(mx, VY + 3.5, W - M - 4 - mx, 24, fill=BLT, r=2.5, name='다국어-배경')
text(mx + 5, VY + 5.5, 60, 6, '다국어 정답률', size=12.5, font=F_XB, color=INK, check=False, name='다국어-이름')
big_pair(mx + 5, VY + 11, ML_B, ML_A, B, size_b=17, size_a=27, name='다국어')
text(mx + 5, VY + 21.8, W - M - 10 - mx, 5, '외국어 오답 수정 전 → 후 (별도 24문항)', size=10, font=F_SEMI, color=SUB, check=False, name='다국어-설명')
takeaway(176, [('지금 ', {}), ('진짜 돌아간다', {'color': B})])
notes(s, 50, '지금 배포되어 있는 실제 휴대폰 화면입니다. QR로 바로 써보실 수 있습니다. 자동 회귀 테스트 98/98, VIEW 기능 30/31, 휴대폰 화면 60/60을 통과했고, '
      '외국어로 물으면 모른다고 답하던 오류를 고쳐 다국어 정답률을 50.0%에서 93.9%로 올렸습니다.')

# ═════════════ 6. 연구실을 넘어 실제 현장으로 ═════════════
s = new_slide()
frame(6, [('연구실을 넘어 ', {}), ('실제 현장으로', {'color': B})], '현장 성과는 AI 성능평가와 별개인 연수원 운영 실적입니다', footer=False)
wcard(M, 37, W - 2 * M, 62, '현장1-카드')
for k, (fn, lab) in enumerate((('field-plug-before.png', '개선 전'), ('field-plug-after.png', '개선 후'))):
    x = 17 + k * 58
    picture(os.path.join(A, fn), x, 42, 55, 52, name=f'현장1-{lab}')
    w_ = tw_mm(lab, 11, F_XB) + 6
    box(x + 2.5, 44.5, w_, 6.5, fill=DARK if k == 0 else B, r=3.2, name=f'현장1-{lab}-배경')
    text(x + 2.5, 44.5, w_, 6.5, lab, size=11, font=F_XB, color=WHITE, align='c', anchor='m', check=False, name=f'현장1-{lab}-글')
cx0 = 142
numdot(cx0, 43.5, 1, B, name='현장1-번호')
text(cx0 + 8.5, 43, 100, 7.5, '현장 안전관리', size=14, font=F_XB, color=B, anchor='m', check=False, name='현장1-태그')
text(cx0, 54, 120, 7, '위험요인', size=16, font=F_XB, color=INK, check=False, name='현장1-라벨')
text(cx0, 61, 185, 22, [[('11', {'size': 54, 'font': F_BLK, 'color': INK}), ('건 발굴', {'size': 20}), ('   ›   ', {'size': 24, 'color': B}),
                         ('11', {'size': 54, 'font': F_BLK, 'color': B}), ('건 개선', {'size': 20, 'color': B})]], size=20, font=F_XB, color=INK, anchor='m', check=False, name='현장1-숫자')
text(cx0, 85, 182, 8, [[('W-SSUP 연계 위험신고 캠페인', {'color': SUB, 'font': F_SEMI}), (' · ', {'color': SUB}), ('「위험신고119」 공식 채택', {'color': B})]],
     size=14, font=F_XB, anchor='m', check=False, name='현장1-설명')
CW6 = (W - 2 * M - 6) / 2
for k, (fn, no_, tg, ttl, cap) in enumerate((('field-robot.png', 2, '피지컬 AI', '안내로봇에 설계 방식 적용', '제조AI 교육센터 안내로봇에 W-SSUP 안내 서비스 설계 반영'),
                                             ('field-training.jpg', 3, 'AI 인력양성', '6회 운영 · 56명 수료', 'AI 업무자동화 연수에서 활용한 "나도 만들 수 있다" 실전 사례'))):
    x = M + k * (CW6 + 6)
    wcard(x, 103, CW6, 36, f'현장{k+2}-카드')
    picture(os.path.join(A, fn), x + 4, 107, 48, 28, name=f'현장{k+2}-사진')
    numdot(x + 57, 107.5, no_, B, name=f'현장{k+2}-번호')
    text(x + 65.5, 107, 60, 7.5, tg, size=13, font=F_XB, color=B, anchor='m', check=False, name=f'현장{k+2}-태그')
    text(x + 57, 116.5, CW6 - 61, 8, ttl, size=fit(ttl, CW6 - 61, 17, F_XB, 13), font=F_XB, color=INK, anchor='m', check=False, name=f'현장{k+2}-제목')
    text(x + 57, 125.5, CW6 - 61, 10, cap, size=fit(cap, CW6 - 61, 11.5, F_SEMI, 9.5), font=F_SEMI, color=SUB, name=f'현장{k+2}-설명')
text(M, 143, W - 2 * M, 15, [[('AI를 활용하기 위해 문제를 찾은 것이 아니라,', {'color': SUB, 'font': F_SEMI})],
                            [('실제 현장의 문제를 해결하기 위해 ', {}), ('AI를 활용했습니다', {'color': B})]], size=16, font=F_XB, color=INK, ls=1.2, check=False, name='결론문장')
# 포스터 하단과 같은 마무리 띠(둥근 파란 띠)
box(M, 162, W - 2 * M, 18, fill=B, r=4, name='마무리띠')
text(M + 8, 162, 230, 18, [[('연수원 현장의 문제를 연구로 풀었습니다. ', {'color': WHITE}), ('이것이 W-SSUP의 AX입니다.', {'color': '#FFD34D'})]],
     size=18, font=F_XB, anchor='m', check=False, name='마무리문장')
qs6 = 15
box(W - M - 4 - qs6 - 1, 163.5, qs6 + 2, qs6 + 2, fill=WHITE, r=1.5, name='QR6-배경')
SH.add_picture(os.path.join(A, 'qr_w-ssup.png'), Mm(W - M - 4 - qs6), Mm(164.5), Mm(qs6), Mm(qs6)).name = 'QR6'
text(W - M - 4 - qs6 - 32, 162, 28, 18, ['지금', '써보기'], size=12, font=F_XB, color=WHITE, align='r', anchor='m', ls=1.1, check=False, name='QR6-안내')
text(W - M - 150, H - 8.5, 150, 5, 'W-SSUP   생성형 AI 기반 교육·연수 통합지원 서비스    6 / 6', size=10, color=SUB, align='r', check=False, name='쪽번호')
notes(s, 50, '현장 성과는 AI 성능평가와 별개인 연수원 운영 실적입니다. W-SSUP 연계 위험신고 캠페인으로 위험요인 11건을 발굴해 11건 모두 개선했고, 「위험신고119」 시행계획에 공식 채택됐습니다. '
      '제조AI 교육센터 안내로봇에 W-SSUP 안내 서비스 설계를 반영했고, AI 업무자동화 연수 6회·56명 과정에서 "나도 만들 수 있다" 실전 사례로 활용했습니다. '
      '연수원 현장의 문제를 연구로 풀었습니다. 이것이 W-SSUP의 AX입니다.')

prs.save(OUT)
print('saved', OUT, 'slides', len(prs.slides))
for w_ in WARN: print('⚠', w_)
