# -*- coding: utf-8 -*-
"""W-SSUP 2026 WE-AX CHALLENGE 본선 발표 PPT(16:9, 6장, 5분) — 편집 가능한 PPTX 생성기.

- 모든 요소는 PowerPoint 기본 도형·텍스트 상자(그래프 포함) → 디자이너가 직접 수정 가능.
- 실험 수치는 08_발표용_그래프/*.csv 원자료에서 읽는다(A0 포스터와 같은 원자료).
- 슬라이드마다 발표 대본(시간 포함)을 '슬라이드 노트'에 넣는다.
- 실행: python3 build_ppt.py → ../W-SSUP_WE-AX_본선발표.pptx
"""
import csv, os
from pptx import Presentation
from pptx.util import Mm, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.dml import MSO_LINE
from pptx.oxml.ns import qn
from lxml import etree
from PIL import ImageFont, Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
G = os.path.join(ROOT, '..', '08_발표용_그래프')
A = os.path.join(ROOT, '..', '16_A0_포스터', '최종통합본', 'assets')
OUT = os.path.join(ROOT, 'W-SSUP_WE-AX_본선발표.pptx')
FONTDIR = os.environ.get('PRETENDARD_DIR', os.path.expanduser('~/.fonts'))

# ───────── 색상·글꼴(A0 포스터와 동일) ─────────
def C(h): return RGBColor.from_string(h.lstrip('#'))
NAVY, INK, SUB, LINE, BG = '#14214A', '#1B2233', '#4A5368', '#DDE2EE', '#F3F5FA'
TALK, PICK, VIEW, GOLD, RED, GREY = '#2F6BFF', '#8B3DFF', '#12A150', '#FFC94A', '#E0245E', '#AEB6C8'
TALK_LT, PICK_LT, VIEW_LT, GOLD_LT, RED_LT = '#EAF0FF', '#F3EBFF', '#E6F7EE', '#FFF6DC', '#FDE8EF'
WHITE, NAVY2, PALE = '#FFFFFF', '#22305E', '#C9D2EE'
F_REG, F_SEMI, F_XB, F_BLK = 'Pretendard', 'Pretendard SemiBold', 'Pretendard ExtraBold', 'Pretendard Black'
FONTFILE = {F_REG: 'Pretendard-Regular.otf', F_SEMI: 'Pretendard-SemiBold.otf', F_XB: 'Pretendard-ExtraBold.otf', F_BLK: 'Pretendard-Black.otf'}
_fc = {}
def tw_mm(t, size, font=F_REG):
    if font not in _fc: _fc[font] = ImageFont.truetype(os.path.join(FONTDIR, FONTFILE[font]), 200)
    return _fc[font].getlength(t) / 200 * size * 25.4 / 72

prs = Presentation()
W, H = 338.667, 190.5
prs.slide_width, prs.slide_height = Mm(W), Mm(H)
M = 12
SH = None; WARN = []; CUR = 0

def new_slide():
    global SH, CUR
    s = prs.slides.add_slide(prs.slide_layouts[6]); SH = s.shapes; CUR += 1
    return s

def _name(s, n):
    if n: s.name = n
    return s

def box(x, y, w, h, fill=None, line=None, lw=0.4, r=0, name=None, dash=False):
    s = SH.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if r else MSO_SHAPE.RECTANGLE, Mm(x), Mm(y), Mm(w), Mm(h))
    if r: s.adjustments[0] = min(0.5, r / min(w, h))
    if fill: s.fill.solid(); s.fill.fore_color.rgb = C(fill)
    else: s.fill.background()
    if line:
        s.line.color.rgb = C(line); s.line.width = Mm(lw)
        if dash: s.line.dash_style = MSO_LINE.DASH
    else: s.line.fill.background()
    s.shadow.inherit = False
    return _name(s, name)

def shape(kind, x, y, w, h, fill, name=None, line=None, lw=0.4):
    s = SH.add_shape(kind, Mm(x), Mm(y), Mm(w), Mm(h))
    s.fill.solid(); s.fill.fore_color.rgb = C(fill)
    if line: s.line.color.rgb = C(line); s.line.width = Mm(lw)
    else: s.line.fill.background()
    s.shadow.inherit = False
    return _name(s, name)

def text(x, y, w, h, paras, size=14, color=INK, font=F_REG, align='l', anchor='t', ls=1.1, name=None, check=True, space_after=0):
    tb = SH.add_textbox(Mm(x), Mm(y), Mm(w), Mm(h)); tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = {'t': MSO_ANCHOR.TOP, 'm': MSO_ANCHOR.MIDDLE, 'b': MSO_ANCHOR.BOTTOM}[anchor]
    bp = tf._txBody.find(qn('a:bodyPr'))
    for a in list(bp): bp.remove(a)
    etree.SubElement(bp, qn('a:noAutofit'))
    if isinstance(paras, str): paras = [paras]
    total = 0
    for i, p in enumerate(paras):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = {'l': PP_ALIGN.LEFT, 'c': PP_ALIGN.CENTER, 'r': PP_ALIGN.RIGHT}[align]
        para.line_spacing = ls
        if space_after: para.space_after = Pt(space_after)
        runs = [(p, {})] if isinstance(p, str) else p
        mx = 0
        for t, o in runs:
            r = para.add_run(); r.text = t; f = r.font; sz = o.get('size', size); f.size = Pt(sz)
            fn = o.get('font', font); f.name = fn; f.bold = False
            rPr = r._r.get_or_add_rPr()
            for tag in ('a:latin', 'a:ea', 'a:cs'):
                el = rPr.find(qn(tag))
                if el is None: el = etree.SubElement(rPr, qn(tag))
                el.set('typeface', fn)
            if o.get('base'): rPr.set('baseline', str(o['base']))
            f.color.rgb = C(o.get('color', color)); mx = max(mx, sz)
        if check:
            lines, cur = 1, 0.0
            for t, o in runs:
                for wd in t.split(' '):
                    ww = tw_mm(wd + ' ', o.get('size', size), o.get('font', font))
                    if cur + ww > w * 0.99 and cur > 0: lines += 1; cur = ww
                    else: cur += ww
            total += lines * mx * 0.3528 * ls * 1.2 + space_after * 0.3528
    if check and total > h + 0.4:
        WARN.append(f'[{CUR}장] 넘침 가능 "{name or str(paras)[:30]}" {total:.1f}>{h:.1f}mm')
    return _name(tb, name)

def arrow(x1, y1, x2, y2, color=SUB, lw=0.5, name=None, head=True, dash=False):
    c = SH.add_connector(MSO_CONNECTOR.STRAIGHT, Mm(x1), Mm(y1), Mm(x2), Mm(y2))
    c.line.color.rgb = C(color); c.line.width = Mm(lw)
    if dash: c.line.dash_style = MSO_LINE.DASH
    if head:
        te = etree.SubElement(c.line._get_or_add_ln(), qn('a:tailEnd')); te.set('type', 'triangle'); te.set('w', 'med'); te.set('len', 'med')
    return _name(c, name)

def picture(path, x, y, w, h, name=None):
    iw, ih = Image.open(path).size
    p = SH.add_picture(path, Mm(x), Mm(y), Mm(w), Mm(h))
    ab, ai = w / h, iw / ih
    if ai > ab: cut = 1 - ab / ai; p.crop_left = p.crop_right = cut / 2
    else: cut = 1 - ai / ab; p.crop_top = p.crop_bottom = cut / 2
    return _name(p, name)

def logo(fn, x, y, w, name):
    iw, ih = Image.open(os.path.join(A, fn)).size
    SH.add_picture(os.path.join(A, fn), Mm(x), Mm(y), Mm(w), Mm(w * ih / iw)).name = name
    return w * ih / iw

def chip(x, y, label, fill, size=11, color=WHITE, h=None, pad=2, name=None, font=F_XB):
    w = tw_mm(label, size, font) + pad * 2; h = h or size * 0.3528 * 1.6
    box(x, y, w, h, fill=fill, r=1.2, name=(name or label) + '-배경')
    text(x, y, w, h, label, size=size, color=color, font=font, align='c', anchor='m', check=False, name=name or label)
    return w

def phone(fn, x, y, h, name):
    w = h * 1170 / 1585
    box(x - 1.2, y - 1.2, w + 2.4, h + 2.4, fill='#0E1430', r=3, name=name + '-테두리')
    picture(os.path.join(A, fn), x, y, w, h, name=name)
    return w

def notes(slide, sec, script):
    slide.notes_slide.notes_text_frame.text = f'[발표 {sec}초]\n' + script

def frame(no, kicker, title, sub=None, kcol=TALK):
    box(0, 0, W, H, fill=BG, name='배경')
    for i, col in enumerate((TALK, PICK, VIEW)): box(W / 3 * i, 0, W / 3, 1.4, fill=col, name=f'상단색띠{i}')
    text(M, 6.5, 200, 6, f'{no:02d}   {kicker}', size=11, font=F_XB, color=kcol, check=False, name='키커')
    text(M, 12, W - 2 * M, 12, title, size=25, font=F_XB, color=NAVY, check=False, name='제목')
    if sub: text(M, 23.5, W - 2 * M, 7, sub, size=13, font=F_SEMI, color=SUB, check=False, name='부제')
    text(M, H - 8, 200, 5, 'W-SSUP  ·  생성형 AI 기반 교육·연수 통합지원 서비스', size=9, color=SUB, check=False, name='바닥글')
    text(W - M - 90, H - 8, 90, 5, f'2026 WE-AX CHALLENGE    {no} / 6', size=9, color=SUB, align='r', check=False, name='쪽번호')

def card(x, y, w, h, name, fill=WHITE):
    return box(x, y, w, h, fill=fill, r=2.5, name=name)

def head(x, y, w, tag, col, title, name):
    cw = chip(x, y, tag, col, size=12, name=name + '-태그')
    text(x + cw + 2.5, y - 0.3, w - cw - 3, 7, title, size=14, font=F_XB, color=INK, anchor='m', check=False, name=name + '-제목')

# ───────── 원자료 ─────────
def rcsv(fn):
    with open(os.path.join(G, fn), encoding='utf-8-sig') as f: return list(csv.DictReader(f))
g1 = {r['config']: r for r in rcsv('G1_TALK_ABCD_정확도.csv')}
g2 = {r['config']: r for r in rcsv('G2_TALK_비용_응답시간.csv')}
g3 = {r['step']: r for r in rcsv('G3_TALK_재확인_기여도.csv')}
g4 = {r['method']: r for r in rcsv('G4_PICK_방식비교.csv') if r['mode'] == 'engine'}
g5 = {r['condition']: r for r in rcsv('G5_R3_구성요소제거.csv')}
s3 = rcsv('S3_VIEW_회귀.csv')
T = {k: dict(acc=float(g1[k]['accuracy']) * 100, oos=float(g1[k]['refuse_ok']) * 100, fr=float(g1[k]['false_refusal']) * 100,
             cost=float(g2[k]['avg_cost_usd']) * 1000, ms=float(g2[k]['avg_ms']) / 1000) for k in 'ABCD'}
cut_AD = (1 - T['D']['cost'] / T['A']['cost']) * 100
cut_AC = (1 - T['C']['cost'] / T['A']['cost']) * 100
dc = g3['재확인 효과(D−C)']
view_p = sum(int(r['pass']) for r in s3 if r['group'] == 'VIEW'); view_t = sum(int(r['total']) for r in s3 if r['group'] == 'VIEW')
reg_p = sum(int(r['pass']) for r in s3 if r['group'] == '회귀'); reg_t = sum(int(r['total']) for r in s3 if r['group'] == '회귀')
assert f'{cut_AD:.1f}' == '50.5' and f'{cut_AC:.1f}' == '69.1' and (view_p, view_t, reg_p, reg_t) == (30, 31, 98, 98)
nd = {k: float(g4[k]['ndcg5']) * 100 for k in g4}
f1 = lambda v: f'{v:.1f}'
mm = lambda v: f'{v:+.1f}'.replace('-', '−')

# ═════════════ SLIDE 01. 표지 ═════════════
s = new_slide()
box(0, 0, W, H, fill=NAVY, name='배경')
for i, col in enumerate((TALK, PICK, VIEW)): box(W / 3 * i, H - 2, W / 3, 2, fill=col, name=f'하단색띠{i}')
text(18, 17, 170, 7, [[('2026 WE-AX CHALLENGE', {'font': F_XB, 'color': GOLD}), ('   |   Work·Education·AX Project', {'color': PALE, 'size': 11})]],
     size=13, check=False, name='행사명')
text(18, 33, 168, 10, '생성형 AI 기반 교육·연수 통합지원 서비스', size=20, font=F_SEMI, color=WHITE, name='연구제목-1')
text(18, 44, 168, 24, [[('「W-SSUP」', {'color': GOLD}), (' 개발', {})]], size=52, font=F_XB, color=WHITE, name='연구제목-2')
text(18, 68, 168, 12, '— 측정 기반 고도화', size=24, font=F_XB, color=WHITE, name='연구제목-부제')
box(18, 88, 168, 15, fill=NAVY2, r=2, name='슬로건-배경'); box(18, 88, 1.6, 15, fill=GOLD, name='슬로건-선')
text(23, 88, 162, 15, [[('고객의 목소리에서 시작된 AX', {'color': GOLD}), (', 측정하며 고친 현장 AI', {'color': WHITE})]],
     size=16, font=F_XB, anchor='m', name='슬로건')
text(18, 114, 168, 20, [[('연구진  ', {'color': PALE}), ('박성수 · 최지훈', {'font': F_XB, 'color': WHITE}),
                          ('      지도교수  ', {'color': PALE}), ('김도국', {'font': F_XB, 'color': WHITE})],
                         [('인하대학교 공학대학원 인공지능융합전공', {'color': PALE})]], size=14, ls=1.35, name='연구진')
box(18, 150, 118, 24, fill=WHITE, r=2.5, name='로고-배경')
lh1 = logo('logo_inha_aicenter.png', 22, 0, 51, '로고1'); lh2 = 0
SH[-1].top = Mm(162 - lh1 / 2)
lh2 = logo('logo_inha_anchor.png', 80, 0, 52, '로고2'); SH[-1].top = Mm(162 - lh2 / 2)
box(77, 155, 0.3, 14, fill=LINE, name='로고-구분선')
# 실제 서비스 화면(최종 배포 버전, 휴대폰)
ph = 100
phone('screen_talk_mobile_crop.png', 196, 46, ph, '표지-TALK화면')
phone('screen_view_mobile_crop.png', 252, 46, ph, '표지-VIEW화면')
phone('screen_pick_mobile_crop.png', 224, 34, ph, '표지-PICK화면')
cy_ = 156
for x_, lab, col in ((198, 'TALK 질의응답', TALK), (232, 'PICK 과정 추천', PICK), (268, 'VIEW 시설 안내·신고', VIEW)):
    chip(x_, cy_, lab, col, size=11, name='표지-' + lab)
text(196, 165, 130, 6, '실제 서비스 화면 · 최종 배포 버전(휴대폰)', size=10, color=PALE, check=False, name='표지-화면설명')
notes(s, 20, '안녕하십니까. 인하대학교 공학대학원 인공지능융합전공 박성수, 최지훈입니다.\n'
      '저희는 연수원에서 교육과정을 직접 개발하고 운영하는 현장 실무자입니다. 연수생들이 반복해서 겪는 불편을 해결하기 위해 이 연구를 시작했습니다.\n'
      '"고객의 목소리에서 시작된 AX, 측정하며 고친 현장 AI" — 생성형 AI 기반 교육·연수 통합지원 서비스, W-SSUP을 소개합니다.')

# ═════════════ SLIDE 02. 현장 문제와 연구목표 ═════════════
s = new_slide()
frame(2, 'PROBLEM & GOAL', '현장 문제와 연구목표', '연수생이 반복해서 겪는 불편을 세 가지 서비스 문제로 정의하고, 선행연구를 운영 서비스로 확장')
LX, LW = M, 198
text(LX + 26, 33, 92, 6, 'AS-IS  현장 문제', size=11, font=F_XB, color=RED, check=False, name='AS-IS-머리')
text(LX + 128, 33, 70, 6, 'TO-BE  W-SSUP', size=11, font=F_XB, color=VIEW, check=False, name='TO-BE-머리')
ROWS = [('TALK', TALK, TALK_LT, '반복 행정문의 · 언어 장벽', '같은 질문의 반복 응대, 업무시간 외 공백, 외국인 연수생 안내 한계',
         '근거 기반 즉시 답변', '출처 표시 · 6개 언어 · 음성 입력'),
        ('PICK', PICK, PICK_LT, '과정 선택의 어려움', '많은 연간과정 중 내 업종·직무에 맞는 과정을 직접 찾아야 함',
         '맞춤 과정 상위 5개 추천', '구성요소별 점수 근거 공개'),
        ('VIEW', VIEW, VIEW_LT, '시설 이용·신고의 불편', '넓은 캠퍼스 길찾기, 불편·위험요인을 말로 설명·분류하는 번거로움',
         '단계별 길찾기 · 사진 신고', '사진 한 장 → 유형 자동 분류')]
for i, (k, col, lt, t1, d1, t2, d2) in enumerate(ROWS):
    ry = 40 + i * 33; rh = 29
    box(LX, ry, 22, rh, fill=col, r=2, name=f'{k}-구분')
    text(LX, ry, 22, rh, k, size=15, font=F_BLK, color=WHITE, align='c', anchor='m', check=False, name=f'{k}-구분글')
    card(LX + 25, ry, 96, rh, f'{k}-AS-IS')
    text(LX + 29, ry + 3, 90, 7, t1, size=14, font=F_XB, color=INK, name=f'{k}-AS-IS제목')
    text(LX + 29, ry + 11.5, 89, 15, d1, size=12, color=SUB, ls=1.1, name=f'{k}-AS-IS설명')
    shape(MSO_SHAPE.RIGHT_ARROW, LX + 122.5, ry + rh / 2 - 3.5, 5, 7, '#B7C6EA', name=f'{k}-화살표')
    box(LX + 128.5, ry, 69.5, rh, fill=lt, r=2, name=f'{k}-TO-BE')
    text(LX + 132, ry + 3, 64, 7, t2, size=14, font=F_XB, color=col, name=f'{k}-TO-BE제목')
    text(LX + 132, ry + 11.5, 64, 15, d2, size=12, color=INK, ls=1.1, name=f'{k}-TO-BE설명')
# 현장 근거 숫자
STATS = [('약 3만 명¹', '연간 이용 연수생'), ('493건²', '과거 문의 이력 → 반복 유형 20개'), ('223개', '2026 연간 교육과정')]
sw_ = (LW - 8) / 3
for i, (n_, d_) in enumerate(STATS):
    sx = LX + i * (sw_ + 4)
    card(sx, 141, sw_, 27, f'근거{i+1}')
    text(sx + 4, 143, sw_ - 8, 12, n_, size=22, font=F_BLK, color=NAVY, check=False, name=f'근거{i+1}-수치')
    text(sx + 4, 156, sw_ - 8, 10, d_, size=11, color=SUB, name=f'근거{i+1}-설명')
text(LX, 170.5, LW, 5, '¹ 2026 사내 AX 챌린지 발표자료(연수원)   ² 석사논문 4-1절(개인정보를 가린 뒤 유형만 참고, 평가에는 미사용)', size=8.5, color=SUB, check=False, name='출처')
# 연구목표
RX = LX + LW + 8; RW = W - M - RX
card(RX, 33, RW, 66, '연구목표-카드')
text(RX + 5, 36, RW - 10, 8, '연구목표', size=15, font=F_XB, color=NAVY, name='연구목표-제목')
GOALS = [[('선행 석사논문', {'font': F_XB}), ('의 질의응답·추천 설계를 ', {}), ('실제 운영 서비스로 확장', {'font': F_XB, 'color': TALK})],
         [('TALK·PICK·VIEW ', {'font': F_XB}), ('교육·연수 통합지원 서비스 구현', {})],
         [('비교실험', {'font': F_XB, 'color': TALK}), ('으로 성능을 검증하고 ', {}), ('기술 고도화', {'font': F_XB})]]
for i, g in enumerate(GOALS):
    gy = 46 + i * 17
    box(RX + 5, gy + 0.6, 7, 7, fill=NAVY, r=3.5, name=f'목표{i+1}-번호배경')
    text(RX + 5, gy + 0.6, 7, 7, str(i + 1), size=12, font=F_XB, color=WHITE, align='c', anchor='m', check=False, name=f'목표{i+1}-번호')
    text(RX + 15, gy, RW - 19, 15, [g], size=13, ls=1.1, name=f'목표{i+1}')
# 산학협력 흐름
card(RX, 103, RW, 72, '산학협력-카드')
text(RX + 5, 106, RW - 10, 8, '산학협력 흐름', size=15, font=F_XB, color=NAVY, name='산학협력-제목')
FLOW = [('산업현장 요구 발굴', '연수원', VIEW), ('대학원 연구 · 지도교수 자문', '인하대학교', PICK), ('AI 기술 설계 · 구현', '연구팀', TALK), ('현장 적용 · 피드백', '연수원', VIEW)]
for i, (t_, who, col) in enumerate(FLOW):
    fy = 116 + i * 10.5
    box(RX + 5, fy, RW - 10, 8.5, fill=BG, r=1.5, name=f'협력{i+1}-배경')
    box(RX + 5, fy, 1.4, 8.5, fill=col, name=f'협력{i+1}-선')
    text(RX + 9, fy, RW - 40, 8.5, f'{i+1}  {t_}', size=12, font=F_SEMI, anchor='m', check=False, name=f'협력{i+1}')
    text(RX + RW - 33, fy, 26, 8.5, who, size=10.5, font=F_XB, color=col, align='r', anchor='m', check=False, name=f'협력{i+1}-주체')
text(RX + 5, 159, RW - 10, 14, [[('지도교수 정기 연구지도 6회', {'font': F_XB, 'color': PICK}), ('(2026.9.22~10.27, Zoom)', {})], '석사논문 지도 · 알고리즘 기술 자문'],
     size=11, ls=1.1, name='산학협력-실적')
notes(s, 40, '연수원은 연간 약 3만 명의 연수생이 이용하는 현장입니다. 현장의 불편을 세 가지로 정리했습니다.\n'
      'TALK — 같은 행정문의가 반복되고, 업무시간 외나 외국인 연수생에게는 안내가 어렵습니다. 과거 문의 이력 493건을 보면 반복 유형이 20개였습니다.\n'
      'PICK — 223개 연간과정 가운데 내 직무에 맞는 과정을 찾기 어렵습니다.\n'
      'VIEW — 넓은 캠퍼스에서 시설을 찾고, 불편이나 위험요인을 신고하는 과정이 번거롭습니다.\n'
      '그래서 선행 석사논문의 질의응답·추천 설계를 실제 운영 서비스로 확장하고, 비교실험으로 검증·고도화하는 것을 목표로 삼았습니다.\n'
      '연구는 연수원의 현장 요구에서 출발해, 지도교수님의 정기 연구지도 6회와 알고리즘 자문을 거쳐 설계했고, 다시 현장에 적용해 피드백을 받았습니다.\n'
      '[확인] 연구지도 6회·기간은 연구진 기록 기준 — 발표 전 날짜 재확인')

# ═════════════ SLIDE 03. 시스템 설계 및 핵심 기술 ═════════════
s = new_slide()
frame(3, 'SYSTEM & ALGORITHM', '시스템 설계 및 핵심 기술', '세 가지 서비스가 하나의 AI 계층과 데이터를 공유 — 핵심은 분기형 질의응답과 하이브리드 추천')
AY, AHh = 33, 44
ARW = '#B7C6EA'
def icon_user(cx, cy, r):
    shape(MSO_SHAPE.OVAL, cx - r, cy - r, 2 * r, 2 * r, NAVY, name='사용자-아이콘')
    shape(MSO_SHAPE.OVAL, cx - r * 0.28, cy - r * 0.55, r * 0.56, r * 0.56, WHITE, name='사용자-아이콘머리')
    shape(MSO_SHAPE.ROUND_2_SAME_RECTANGLE, cx - r * 0.5, cy + r * 0.08, r, r * 0.45, WHITE, name='사용자-아이콘몸')
def icon_db(cx, cy, r):
    shape(MSO_SHAPE.OVAL, cx - r, cy - r, 2 * r, 2 * r, NAVY, name='데이터-아이콘')
    shape(MSO_SHAPE.CAN, cx - r * 0.42, cy - r * 0.55, r * 0.84, r * 1.1, WHITE, name='데이터-아이콘통')
uw = 40
icon_user(M + uw / 2, AY + 6.5, 6)
text(M, AY + 13.5, uw, 6, '사용자', size=13, font=F_XB, color=NAVY, align='c', check=False, name='사용자-제목')
box(M, AY + 20.5, uw, AHh - 20.5, fill='#E6EAF3', r=2, name='사용자-설명배경')
text(M + 1, AY + 20.5, uw - 2, AHh - 20.5, ['연수생', 'PC·모바일 웹', '6개 언어·음성'], size=11, align='c', anchor='m', ls=1.1, name='사용자-설명')
dw = 58; dx = W - M - dw
icon_db(dx + dw / 2, AY + 6.5, 6)
text(dx, AY + 13.5, dw, 6, '데이터', size=13, font=F_XB, color=NAVY, align='c', check=False, name='데이터-제목')
box(dx, AY + 20.5, dw, AHh - 20.5, fill='#E6EAF3', r=2, name='데이터-설명배경')
text(dx + 1, AY + 20.5, dw - 2, AHh - 20.5, ['안내 지식 11개 분야', '교육과정 223개', '직무 태그 14종 · 건물 8곳'], size=11, align='c', anchor='m', ls=1.1, name='데이터-설명')
mx0 = M + uw + 9; mx1 = dx - 9; mg = 4; mw = (mx1 - mx0 - 2 * mg) / 3
shape(MSO_SHAPE.RIGHT_ARROW, M + uw + 2, AY + 19, 5, 6, ARW, name='화살표-사용자')
shape(MSO_SHAPE.LEFT_ARROW, mx1 + 2, AY + 19, 5, 6, ARW, name='화살표-데이터')
MODS = [('TALK', '질의응답', TALK, TALK_LT, ['질문 유형 분류 → 지식 선별', '근거 기반 답변 + 출처', '근거 부족 시 조건부 재확인']),
        ('PICK', '과정 추천', PICK, PICK_LT, ['자연어 조건 추출', 'R3 하이브리드 점수', '상위 5개 + 점수 근거']),
        ('VIEW', '시설 안내·신고', VIEW, VIEW_LT, ['지도 기반 길찾기', '사진 불편신고(멀티모달 LLM)', '확인·수정 → 관리자 상태관리'])]
for i, (k, t, col, lt, lines) in enumerate(MODS):
    x_ = mx0 + i * (mw + mg)
    box(x_, AY, mw, AHh, fill=lt, r=2.5, name=f'{k}-모듈')
    box(x_, AY, mw, 9, fill=col, r=2.5, name=f'{k}-모듈머리')
    text(x_, AY, mw, 9, [[(k + ' ', {'font': F_BLK}), (t, {'font': F_SEMI, 'size': 11.5})]], size=14, color=WHITE, align='c', anchor='m', check=False, name=f'{k}-모듈이름')
    text(x_ + 3, AY + 11, mw - 6, AHh - 13, [[('· ' + l, {})] for l in lines], size=11.5, ls=1.1, space_after=2, name=f'{k}-모듈기능')
# 공통 계층
by_ = AY + AHh + 2.5; bh_ = 9
box(M, by_, W - 2 * M, bh_, fill=NAVY, r=2, name='공통계층-배경')
text(M + 4, by_, 30, bh_, '공통 계층', size=12, font=F_XB, color=GOLD, anchor='m', check=False, name='공통계층-제목')
bw1 = 152; bx1 = M + 34
box(bx1, by_ + 1.5, bw1, bh_ - 3, fill=WHITE, r=1.2, name='AI처리-배경')
text(bx1 + 2.5, by_ + 1.5, bw1 - 5, bh_ - 3, [[('AI 처리  ', {'font': F_XB, 'color': NAVY}), ('Claude Haiku 4.5(서버 호출) · 분류·답변·사진 분석·조건 추출', {})]], size=10.5, anchor='m', name='AI처리')
bx2 = bx1 + bw1 + 3; bw2 = W - M - 2 - bx2
box(bx2, by_ + 1.5, bw2, bh_ - 3, fill=WHITE, r=1.2, name='운영관리-배경')
text(bx2 + 2.5, by_ + 1.5, bw2 - 5, bh_ - 3, [[('운영관리  ', {'font': F_XB, 'color': NAVY}), ('관리자 대시보드 · 미해결 질문 · 신고 상태관리 · 개인정보 마스킹', {})]], size=10.5, anchor='m', name='운영관리')
# 알고리즘 패널
PY = by_ + bh_ + 4; PH = H - 11 - PY
tw = 136; pw = 108; vw = W - 2 * M - tw - pw - 8
# TALK 분기 흐름도
tx = M
card(tx, PY, tw, PH, 'TALK흐름-카드', fill=WHITE)
head(tx + 4, PY + 3, tw - 8, 'TALK', TALK, '분기형 지식 선별 + 조건부 재확인', 'TALK흐름')
def node(x, y, w, h, lab, fill=WHITE, line=TALK, color=INK, size=12, font=F_SEMI, name=None, dash=False):
    box(x, y, w, h, fill=fill, line=line, lw=0.4, r=1.5, name=name + '-상자', dash=dash)
    text(x + 0.5, y, w - 1, h, lab, size=size, font=font, color=color, align='c', anchor='m', check=False, name=name)
r1 = PY + 16; nh = 11
xq, x1, x2, x3 = tx + 4, tx + 22, tx + 52, tx + 82
node(xq, r1, 15, nh, '질문', name='T-질문')
node(x1, r1, 27, nh, '① 유형 분류', fill=TALK, color=WHITE, font=F_XB, name='T-분류')
node(x2, r1, 27, nh, '② 지식 선별', fill=WHITE, name='T-선별')
node(x3, r1, 50, nh, '③ 근거 기반 답변', fill=TALK, color=WHITE, font=F_XB, name='T-답변생성')
for a, b in ((xq + 15, x1), (x1 + 27, x2), (x2 + 27, x3)): arrow(a + 0.3, r1 + nh / 2, b - 0.3, r1 + nh / 2, color=TALK, name='T-화살표')
dcx = x3 + 25; dy = r1 + nh + 5; dW, dH = 42, 14
arrow(dcx, r1 + nh, dcx, dy, color=TALK, name='T-a판단')
d = shape(MSO_SHAPE.DIAMOND, dcx - dW / 2, dy, dW, dH, WHITE, name='T-판단-도형', line=TALK, lw=0.5)
text(dcx - dW / 2, dy, dW, dH, '근거 충분?', size=12, font=F_XB, color=TALK, align='c', anchor='m', check=False, name='T-판단')
ax_ = tx + 44; aw_ = 30
node(ax_, dy + 1.5, aw_, nh, '답변 + 출처', fill=NAVY, line=NAVY, color=WHITE, font=F_XB, name='T-최종답변')
arrow(dcx - dW / 2, dy + dH / 2, ax_ + aw_, dy + dH / 2, color=TALK, name='T-a충분')
text(ax_ + aw_ + 1, dy + 0.3, 14, 5, '충분', size=9.5, font=F_XB, color=TALK, check=False, name='T-충분')
ry = dy + dH + 7
node(dcx - 26, ry, 52, nh, '④ 전체 지식 1회 재확인', fill=GOLD_LT, line='#C99A16', font=F_XB, name='T-재확인')
arrow(dcx, dy + dH, dcx, ry, color=RED, name='T-a부족')
text(dcx + 1.5, dy + dH + 0.3, 16, 5, '부족', size=9.5, font=F_XB, color=RED, check=False, name='T-부족')
fx = ax_ + aw_ / 2
arrow(dcx - 26, ry + nh / 2, fx, ry + nh / 2, color=TALK, head=False, name='T-찾음선')
arrow(fx, ry + nh / 2, fx, dy + 1.5 + nh, color=TALK, name='T-a찾음')
text(fx + 1.5, ry + nh / 2 - 5, 14, 5, '찾음', size=9.5, font=F_XB, color=TALK, check=False, name='T-찾음')
cxg = xq; cwg = 30
node(cxg, ry, cwg, nh, '문의처 안내', fill=WHITE, line=SUB, name='T-문의처')
c1 = x1 + 13.5
arrow(c1, r1 + nh, c1, ry, color=SUB, dash=True, name='T-a범위밖')
text(c1 + 1.2, r1 + nh + 1, 22, 5, '범위 밖', size=9.5, font=F_XB, color=SUB, check=False, name='T-범위밖')
yb = ry + nh + 5
arrow(dcx, ry + nh, dcx, yb, color=SUB, head=False, name='T-없음선1')
arrow(dcx, yb, cxg + cwg / 2, yb, color=SUB, head=False, name='T-없음선2')
arrow(cxg + cwg / 2, yb, cxg + cwg / 2, ry + nh, color=SUB, name='T-a없음')
text(dcx - 22, yb + 0.8, 20, 5, '그래도 없음', size=9.5, color=SUB, align='r', check=False, name='T-없음')
box(tx + tw - 41, PY + PH - 7, 3.2, 3.2, fill=TALK, name='T-범례칸')
text(tx + tw - 37, PY + PH - 8.2, 34, 5, 'LLM 호출 단계', size=9, color=SUB, check=False, name='T-범례')
# PICK R3
px = tx + tw + 4
card(px, PY, pw, PH, 'PICK구조-카드')
head(px + 4, PY + 3, pw - 8, 'PICK', PICK, 'R3 하이브리드 추천', 'PICK구조')
node(px + 4, PY + 13, pw - 8, 9, '자연어 요청 → 업종·직무·요구 추출 (LLM)', fill=PICK_LT, line=PICK_LT, size=10.5, name='P-입력')
COMPS = [('S', 'tag', '태그 일치', '0.3'), ('S', 'hist', '수강이력 유사도', '0.2'), ('S', 'text', 'BM25 텍스트', '0.5')]
bus = px + 7
arrow(bus, PY + 22, bus, PY + 26 + 2 * 13 + 5, color=PICK, head=False, name='P-분기선')
for i, (S_, sub_, lab, wt) in enumerate(COMPS):
    cy = PY + 26 + i * 13
    arrow(bus, cy + 5, px + 11, cy + 5, color=PICK, name=f'P-a{i}')
    box(px + 11, cy, 58, 10, fill=WHITE, line=PICK, lw=0.4, r=1.5, name=f'P-요소{i}-상자')
    text(px + 13, cy, 54, 10, [[(S_, {'font': F_XB, 'color': PICK}), (sub_, {'font': F_XB, 'color': PICK, 'size': 9, 'base': -25}), ('  ' + lab, {})]], size=12, anchor='m', check=False, name=f'P-요소{i}')
    text(px + 70, cy, 13, 10, '×' + wt, size=12.5, font=F_XB, color=PICK, anchor='m', check=False, name=f'P-가중치{i}')
    arrow(px + 83, cy + 5, px + 87, PY + 44, color=PICK, name=f'P-합a{i}')
shape(MSO_SHAPE.OVAL, px + 87, PY + 39, 10, 10, PICK, name='P-합-도형')
text(px + 87, PY + 39, 10, 10, 'Σ', size=15, font=F_BLK, color=WHITE, align='c', anchor='m', check=False, name='P-합')
arrow(px + 97, PY + 44, px + 99.5, PY + 44, color=PICK, name='P-a결과')
text(px + 99.5, PY + 35, 7.5, 18, ['상위', '5개'], size=9.5, font=F_XB, color=PICK, align='c', anchor='m', ls=1.0, check=False, name='P-결과')
box(px + 4, PY + 66, pw - 8, 10, fill=PICK_LT, r=1.5, name='P-수식배경')
text(px + 4, PY + 66, pw - 8, 10, [[('S = 0.3·S', {}), ('tag', {'size': 9, 'base': -25}), (' + 0.2·S', {}), ('hist', {'size': 9, 'base': -25}),
                                    (' + 0.5·S', {}), ('text', {'size': 9, 'base': -25})]], size=14, font=F_XB, color=PICK, align='c', anchor='m', check=False, name='P-수식')
text(px + 4, PY + 77.5, pw - 8, 6, ['구성요소별 점수를 화면에 막대로 공개 · 이력 없으면 태그·텍스트 재정규화'], size=9.5, color=SUB, ls=1.05, name='P-주석')
# VIEW
vx = px + pw + 4
card(vx, PY, vw, PH, 'VIEW구조-카드')
head(vx + 4, PY + 3, vw - 8, 'VIEW', VIEW, '현장 안내·신고', 'VIEW구조')
for i, (t, steps) in enumerate([('길찾기', ['건물 선택', '정문 기준 경로', '지도·단계 안내']),
                                ('사진 불편신고', ['사진 → 멀티모달 LLM', '유형 분류 → 확인·수정', '관리자 상태관리'])]):
    vy = PY + 14 + i * 35
    text(vx + 4, vy, vw - 8, 6, t, size=13, font=F_XB, color=VIEW, check=False, name=f'V-{t}')
    box(vx + 4, vy + 7, vw - 8, 25, fill=VIEW_LT, r=1.5, name=f'V-{t}-배경')
    text(vx + 6, vy + 7, vw - 12, 25, [s_ if j == 0 else '↓ ' + s_ for j, s_ in enumerate(steps)], size=11.5, ls=1.12, anchor='m', align='c', name=f'V-{t}-흐름')
notes(s, 50, '시스템은 사용자 화면, 세 가지 서비스, 공통 AI 계층과 데이터로 구성됩니다. PC와 휴대폰 웹에서 6개 언어와 음성 입력을 지원합니다.\n'
      'TALK의 핵심은 분기형 구조입니다. 질문 유형을 먼저 분류해 필요한 지식만 골라 답하고, 근거가 부족할 때만 전체 지식으로 한 번 더 확인합니다. 범위 밖 질문과 끝내 근거가 없는 질문은 지어내지 않고 문의처를 안내합니다.\n'
      'PICK은 태그, 수강이력, BM25 텍스트 점수를 각각 계산해 0.3, 0.2, 0.5 가중치로 합치는 R3 하이브리드 추천입니다. 구성요소별 점수를 화면에 그대로 보여줘 추천 근거를 설명합니다.\n'
      'VIEW는 지도 기반 길찾기와, 사진 한 장으로 불편 유형을 분류해 주는 멀티모달 신고 기능이며, 관리자는 대시보드에서 미해결 질문과 신고 상태를 관리합니다.')

# ═════════════ SLIDE 04. 실험으로 발견하고 개선하다 ═════════════
s = new_slide()
frame(4, 'EXPERIMENT → IMPROVEMENT', '실험으로 발견하고 개선하다', '측정 → 문제 발견 → 알고리즘 개선 → 독립 재검증 (부트스트랩 95% 신뢰구간, 유의 = 구간이 0을 포함하지 않음)')
CW2 = (W - 2 * M - 5) / 2; CY, CH = 33, 113
# TALK
lx = M
card(lx, CY, CW2, CH, 'S4-TALK-카드')
head(lx + 4, CY + 3, CW2 - 8, 'TALK', TALK, '선별의 부작용을 발견하고, 조건부 재확인으로 보완', 'S4-TALK')
text(lx + 4, CY + 11, CW2 - 8, 5, '동일 160문항(기존 100 + 독립 60) × 2회, 4가지 조건 비교', size=10, color=SUB, check=False, name='S4-TALK-조건')
cols = [('정확도', 'acc', '%'), ('범위 밖\n처리', 'oos', '%'), ('잘못된\n거절', 'fr', '%'), ('비용\n(1천 질문)', 'cost', '$')]
LBL = {'A': '기존: 전체 지식 입력', 'B': 'A + 추측 방지', 'C': '분기형 지식 선별', 'D': '선별 + 조건부 재확인(운영)'}
tx0 = lx + 4; lab_w = 62; cw_ = (CW2 - 8 - lab_w) / 4; ty0 = CY + 18
for j, (h_, key, u) in enumerate(cols):
    text(tx0 + lab_w + j * cw_, ty0, cw_, 9, h_.split('\n'), size=9.5, font=F_SEMI, color=SUB, align='c', anchor='b', ls=0.95, check=False, name=f'S4-표머리{j}')
for i, k in enumerate('ABCD'):
    ry = ty0 + 10 + i * 9.5
    if k == 'D': box(tx0 - 1, ry - 0.5, CW2 - 6, 9, fill=TALK_LT, r=1.2, name='S4-D행-강조')
    box(tx0, ry + 1, 6.5, 6.5, fill=(TALK if k == 'D' else NAVY), r=1, name=f'S4-{k}-칸')
    text(tx0, ry + 1, 6.5, 6.5, k, size=10.5, font=F_XB, color=WHITE, align='c', anchor='m', check=False, name=f'S4-{k}-글')
    text(tx0 + 8.5, ry, lab_w - 9, 8, LBL[k], size=11, font=(F_XB if k == 'D' else F_REG), anchor='m', check=False, name=f'S4-{k}-이름')
    for j, (h_, key, u) in enumerate(cols):
        v = T[k][key]; cx = tx0 + lab_w + j * cw_
        hot = (k == 'C' and key == 'fr')
        if hot: box(cx + 1.5, ry + 0.5, cw_ - 3, 7, fill=RED_LT, r=1, name='S4-C거절-강조')
        sval = (f'{v:.1f}%' if u == '%' else f'${v:.2f}')
        text(cx, ry, cw_, 8, sval, size=11.5, font=(F_XB if (k == 'D' or hot) else F_SEMI), color=(RED if hot else (TALK if k == 'D' else INK)),
             align='c', anchor='m', check=False, name=f'S4-{k}-{key}')
cy0 = ty0 + 10 + 4 * 9.5 + 3
STEP = [('발견', RED, RED_LT, [('선별(C)만 하면 비용 ', {}), (f'−{cut_AC:.1f}%', {'font': F_XB}), (', 그러나 잘못된 거절 ', {}), (f'{T["C"]["fr"]:.1f}%', {'font': F_XB, 'color': RED})]),
        ('개선', '#B07D00', GOLD_LT, [('근거 부족 시에만 전체 지식 재확인(D) → 정확도 ', {}), (f'+{float(dc["acc_diff"])*100:.1f}%p 유의', {'font': F_XB}),
                                      (f' [{float(dc["ci_lo"])*100:.1f}, {float(dc["ci_hi"])*100:.1f}]', {'size': 9.5, 'color': SUB})]),
        ('결과', TALK, TALK_LT, [('A → D  비용 ', {}), (f'−{cut_AD:.1f}%', {'font': F_XB, 'color': TALK}), (' · 범위 밖 처리 ', {}),
                               (f'{T["A"]["oos"]:.1f}% → {T["D"]["oos"]:.0f}%', {'font': F_XB, 'color': TALK}), (' (28문항×2회, 유의)', {'size': 9.5, 'color': SUB})])]
for i, (k, col, lt, runs) in enumerate(STEP):
    sy = cy0 + i * 10.5
    box(tx0, sy, CW2 - 8, 9, fill=lt, r=1.5, name=f'S4-{k}-배경')
    chip(tx0 + 1.5, sy + 1.5, k, col, size=10, h=6, name=f'S4-{k}-표시')
    text(tx0 + 15, sy, CW2 - 25, 9, [runs], size=11, anchor='m', name=f'S4-{k}')
text(tx0, cy0 + 31.5, CW2 - 8, 6, f'※ 전체 정확도({T["A"]["acc"]:.1f}% → {T["D"]["acc"]:.1f}%) 차이는 통계적으로 유의하지 않음 — "정확도 저하 없이 비용 절감"',
     size=9.5, color=SUB, check=False, name='S4-TALK-주의')
# PICK
rx = M + CW2 + 5
card(rx, CY, CW2, CH, 'S4-PICK-카드')
head(rx + 4, CY + 3, CW2 - 8, 'PICK', PICK, '비교실험으로 R3를 설계하고, 구성요소 분석으로 검증', 'S4-PICK')
text(rx + 4, CY + 11, CW2 - 8, 5, '독립 가상 학습자 30명 · NDCG@5(상위 5개 순위 적합도) · 가중치는 개발용 50명으로만 결정', size=10, color=SUB, check=False, name='S4-PICK-조건')
ORDER = [('Random', '무작위', GREY), ('R2', 'R2 이력', GREY), ('R1', 'R1 태그(기존)', '#6B7390'), ('BM25', 'BM25 텍스트', GREY), ('R3', 'R3 하이브리드', PICK)]
bx0 = rx + 34; bwm = CW2 - 34 - 22
for i, (k, lab, col) in enumerate(ORDER):
    by = CY + 19 + i * 8.5; v = nd[k]
    text(rx + 4, by, 29, 7, lab, size=10.5, font=(F_XB if k == 'R3' else F_SEMI), color=(PICK if k == 'R3' else INK), align='r', anchor='m', check=False, name=f'S4-P-{k}-이름')
    box(bx0, by + 1, bwm, 5, fill='#EEF0F5', name=f'S4-P-{k}-바탕')
    box(bx0, by + 1, bwm * v / 100, 5, fill=col, name=f'S4-P-{k}-막대')
    lo, hi = float(g4[k]['ci_lo']) * 100, float(g4[k]['ci_hi']) * 100
    arrow(bx0 + bwm * lo / 100, by + 3.5, bx0 + bwm * hi / 100, by + 3.5, color=INK, lw=0.25, head=False, name=f'S4-P-{k}-신뢰구간')
    text(bx0 + bwm + 1.5, by, 20, 7, f'{v:.1f}%', size=11, font=(F_XB if k == 'R3' else F_SEMI), color=(PICK if k == 'R3' else INK), anchor='m', check=False, name=f'S4-P-{k}-값')
yy = CY + 19 + 5 * 8.5 + 1
text(rx + 4, yy, CW2 - 8, 6, [[('R3 vs R1(기존) ', {}), (f'+{nd["R3"]-nd["R1"]:.1f}%p 유의', {'font': F_XB, 'color': PICK}),
                                ('   ·   R3 vs BM25 ', {}), (f'+{nd["R3"]-nd["BM25"]:.1f}%p 유의차 없음', {'font': F_XB})]], size=11, check=False, name='S4-P-해석')
ay0 = yy + 8
box(rx + 4, ay0, CW2 - 8, 37, fill=PICK_LT, r=1.5, name='S4-P-제거-배경')
text(rx + 7, ay0 + 1.5, CW2 - 14, 6, '구성요소 제거 실험 (전체 R3 대비 NDCG@5 변화)', size=11, font=F_XB, color=PICK, check=False, name='S4-P-제거-제목')
zx = rx + 4 + 30 + 52; sc = 52 / 15
arrow(zx, ay0 + 8.5, zx, ay0 + 8.5 + 3 * 6.5, color=INK, lw=0.35, head=False, name='S4-P-제거-0선')
for i, (lab, key) in enumerate([('텍스트 제거', 'R3 w/o Text'), ('태그 제거', 'R3 w/o Tag'), ('이력 제거', 'R3 w/o History')]):
    dv = float(g5[key]['diff_vs_full']) * 100; sig = g5[key]['significant'] == 'True'; by = ay0 + 8.5 + i * 6.5
    text(rx + 7, by, 27, 7, lab, size=10.5, font=F_SEMI, anchor='m', check=False, name=f'S4-P-제거-{lab}')
    col = RED if sig else GREY
    if dv < 0: box(zx + dv * sc, by + 1.5, -dv * sc, 4, fill=col, name=f'S4-P-제거-{lab}-막대')
    else: box(zx, by + 1.5, dv * sc, 4, fill=col, name=f'S4-P-제거-{lab}-막대')
    text((zx + 2 + max(dv, 0) * sc), by, 50, 7, f'{mm(dv)}%p ' + ('유의' if sig else '유의차 없음'), size=10.5, font=F_XB, color=(RED if sig else SUB), anchor='m', check=False, name=f'S4-P-제거-{lab}-값')
text(rx + 7, ay0 + 30, CW2 - 14, 5, '→ R3 효과의 핵심은 텍스트 요소, 태그·이력의 독립적 기여는 확인되지 않음', size=10, font=F_SEMI, color=INK, check=False, name='S4-P-제거-해석')
# 하단: 다국어 + 신뢰성
BY = CY + CH + 4; BH = H - 11 - BY
card(M, BY, CW2, BH, 'S4-다국어-카드')
chip(M + 4, BY + BH / 2 - 3, '다국어', TALK, size=10.5, name='S4-다국어-태그')
text(M + 22, BY + 1.5, CW2 - 26, BH - 3, [[('6개 언어 병렬실험에서 ', {}), ('일본어 오류 발견', {'font': F_XB}), (' → 원인(번역된 "근거 없음" 표시 미인식) 수정 → ', {}),
                                          ('수정 전 고정한 독립 24문항 50.0% → 93.9%', {'font': F_XB, 'color': TALK}), (' (15회 반복)', {'size': 9.5, 'color': SUB})]],
     size=11, ls=1.1, anchor='m', name='S4-다국어')
card(rx, BY, CW2, BH, 'S4-신뢰성-카드')
chip(rx + 4, BY + BH / 2 - 3, '신뢰성', NAVY, size=10.5, name='S4-신뢰성-태그')
text(rx + 22, BY + 1.5, CW2 - 26, BH - 3, [[('회귀 테스트 ', {}), (f'{reg_p}/{reg_t}', {'font': F_XB}), (' · VIEW 기능 ', {}), (f'{view_p}/{view_t}', {'font': F_XB}),
                                         (' · 휴대폰 화면 ', {}), ('60/60', {'font': F_XB}), (' · 자동–사람 채점 일치 ', {}), ('93.5%', {'font': F_XB}), (' (77개 답변, 1인)', {'size': 9.5, 'color': SUB})]],
     size=11, ls=1.1, anchor='m', name='S4-신뢰성')
notes(s, 90, '이 연구의 핵심은 측정하고, 문제를 발견하고, 고친 뒤 다시 검증한 과정입니다.\n'
      f'TALK는 같은 160문항을 네 가지 조건으로 비교했습니다. 필요한 지식만 고르는 분기형 선별(C)은 비용을 {cut_AC:.1f}% 줄였지만, 답할 수 있는 질문을 거절하는 비율이 {T["C"]["fr"]:.1f}%로 늘어나는 부작용을 발견했습니다.\n'
      f'그래서 근거가 부족할 때만 전체 지식으로 다시 확인하는 단계를 추가했고, 정확도가 {float(dc["acc_diff"])*100:.1f}%p 유의하게 회복됐습니다. 최종 운영 방식은 기존 대비 비용 {cut_AD:.1f}% 절감, 범위 밖 질문 처리 {T["A"]["oos"]:.1f}%에서 {T["D"]["oos"]:.0f}%로 개선됐고, 전체 정확도 차이는 유의하지 않아 정확도를 떨어뜨리지 않고 비용을 줄였다고 말씀드릴 수 있습니다.\n'
      f'PICK은 무작위, 이력, 기존 태그, BM25, R3 다섯 방식을 독립 가상 학습자 30명으로 비교했습니다. R3는 NDCG@5 {nd["R3"]:.1f}%로 기존 태그 방식보다 {nd["R3"]-nd["R1"]:.1f}%p 유의하게 높았습니다. 다만 BM25와의 차이는 유의하지 않았고, 구성요소 제거 실험에서 텍스트 요소만 기여가 유의해, R3 효과의 핵심이 텍스트 요소임을 확인했습니다.\n'
      '다국어 실험에서도 일본어 오류를 발견해 원인을 고친 뒤, 수정 전에 고정해 둔 독립 문항으로 50.0%에서 93.9%로 개선을 재검증했습니다. 회귀 테스트 98/98로 기존 기능이 깨지지 않았음도 확인했습니다.')

# ═════════════ SLIDE 05. 현장 적용 ═════════════
s = new_slide()
frame(5, 'FIELD APPLICATION', '프로토타입을 넘어 실제 산업현장에 적용', '연수원 현장에서 서비스와 설계 모델을 활용 — 아래 성과는 AI 성능 지표와 별개인 연수원 내부 보고 기준', kcol=VIEW)
cg = 5; cw3 = (W - 2 * M - 2 * cg) / 3; CY5, CH5 = 33, 128
CASES = [('CASE 01', '현장 안전관리', VIEW, '11건 발굴 → 11건 개선', 'W-SSUP 사진 신고를 활용한 위험신고 캠페인', '온·오프라인 캠페인 전체 성과'),
         ('CASE 02', '피지컬 AI', TALK, '서비스 설계 모델 적용', '제조AI 교육센터 안내로봇에 W-SSUP 서비스 설계 모델 적용', '직접 연동·로봇 개발은 아님'),
         ('CASE 03', 'AI 인력양성', PICK, '6회 운영 · 56명 수료', 'AI 업무자동화 연수에서 W-SSUP 개발사례를 교육에 활용', '과정 전체 실적 · 서비스 이용자 수 아님')]
PH5 = 80
for i, (cno, ttl, col, key, cap, scope) in enumerate(CASES):
    cx = M + i * (cw3 + cg)
    card(cx, CY5, cw3, CH5, f'{cno}-카드')
    box(cx, CY5, cw3, 10, fill=col, r=2.5, name=f'{cno}-머리')
    text(cx + 4, CY5, cw3 - 8, 10, [[(cno + '   ', {'font': F_BLK, 'size': 11}), (ttl, {})]], size=14, font=F_XB, color=WHITE, anchor='m', check=False, name=f'{cno}-제목')
    py_ = CY5 + 13; pxw = cw3 - 8; px_ = cx + 4
    if i == 0:
        sh_ = 44
        picture(os.path.join(A, 'case1_wssup_photo_report_screen.png'), px_, py_, pxw, sh_, name='CASE01-신고화면')
        bw_ = (pxw - 2) / 2; bh_ = PH5 - sh_ - 2
        picture(os.path.join(A, 'field-plug-before.png'), px_, py_ + sh_ + 2, bw_, bh_, name='CASE01-개선전')
        picture(os.path.join(A, 'field-plug-after.png'), px_ + bw_ + 2, py_ + sh_ + 2, bw_, bh_, name='CASE01-개선후')
        chip(px_ + 1, py_ + sh_ + 3, '개선 전', RED, size=9, name='CASE01-개선전표시')
        chip(px_ + bw_ + 3, py_ + sh_ + 3, '개선 후', VIEW, size=9, name='CASE01-개선후표시')
        chip(px_ + 1, py_ + 1, 'W-SSUP 사진 신고 화면', NAVY, size=9, name='CASE01-화면표시')
    elif i == 1:
        picture(os.path.join(A, 'field-robot.png'), px_, py_, pxw, PH5, name='CASE02-안내로봇')
        chip(px_ + 1, py_ + 1, '교체 필요: 안내로봇 전체 모습 사진', GOLD, size=9, color=NAVY, name='CASE02-교체필요')
    else:
        box(px_, py_, pxw, PH5, fill='#F7F2FF', line=PICK, lw=0.4, r=2, dash=True, name='CASE03-사진자리')
        text(px_ + 3, py_, pxw - 6, PH5, [[('사진 삽입 위치', {'font': F_XB, 'size': 13, 'color': PICK})], '실제 AI 업무자동화 연수 현장', '(강의 장면 · 실습 화면)'],
             size=11, color=SUB, align='c', anchor='m', ls=1.2, name='CASE03-사진자리안내')
    text(cx + 4, py_ + PH5 + 3, cw3 - 8, 11, key, size=20, font=F_BLK, color=col, check=False, name=f'{cno}-핵심수치')
    text(cx + 4, py_ + PH5 + 15, cw3 - 8, 18, [cap, [(scope, {'color': SUB, 'size': 10})]], size=11.5, ls=1.15, name=f'{cno}-설명')
EY = CY5 + CH5 + 3.5
box(M, EY, W - 2 * M, H - 11 - EY, fill=VIEW_LT, r=2, name='기대효과-배경')
text(M + 5, EY, W - 2 * M - 10, H - 11 - EY, [[('기대효과(설계상·미측정)   ', {'font': F_XB, 'color': VIEW}), ('반복 문의 응대 부담 완화  ·  외국인 연수생 정보 접근성 향상  ·  다른 연수·교육기관으로 확장', {})]],
     size=12.5, font=F_SEMI, anchor='m', name='기대효과')
notes(s, 60, 'W-SSUP은 프로토타입에 그치지 않고 실제 현장에서 활용했습니다.\n'
      '첫째, 현장 안전관리입니다. W-SSUP의 사진 신고 기능을 활용한 위험신고 캠페인을 운영해, 캠페인 전체에서 위험요인 11건을 발굴하고 11건을 모두 개선했습니다. 화면처럼 멀티탭 같은 위험요인을 사진으로 신고하고, 개선 전후를 확인했습니다.\n'
      '둘째, 피지컬 AI입니다. 제조AI 교육센터의 안내로봇에 W-SSUP의 서비스 설계 모델을 적용했습니다. 로봇과 직접 연동한 것은 아니고, 안내 서비스 구조를 적용한 사례입니다.\n'
      '셋째, AI 인력양성입니다. AI 업무자동화 연수에서 W-SSUP 개발 사례를 교육 내용으로 활용했고, 해당 과정은 6회 운영되어 56명이 수료했습니다.\n'
      '이 성과는 AI 성능 지표와는 별개인 연수원 내부 보고 기준이며, 반복 문의 부담 완화와 다른 기관 확장은 설계상 기대효과입니다.\n'
      '[사진] CASE02 로봇 전체 모습, CASE03 연수 현장 사진은 실제 사진으로 교체 필요')

# ═════════════ SLIDE 06. 결론 및 확산 ═════════════
s = new_slide()
frame(6, 'CONCLUSION & EXPANSION', '결론 및 확산 가능성', '현장 문제 → 연구 → 실험 기반 고도화 → 현장 적용의 순환을 확인')
CY6, CH6 = 33, 98
c1w, c2w = 120, 108; c3w = W - 2 * M - c1w - c2w - 8
box(M, CY6, c1w, CH6, fill=NAVY, r=2.5, name='결론-카드')
text(M + 5, CY6 + 3, c1w - 10, 8, '핵심 결론', size=15, font=F_XB, color=GOLD, name='결론-제목')
CONC = [('① 효율성 확보', '분기형 지식 선별 및 조건부 재확인을 통한 질의응답 비용 절감', f'비용 −{cut_AD:.1f}% · 정확도 차이 유의하지 않음'),
        ('② 추천 고도화', '하이브리드 추천 및 구성요소 분석을 통한 추천 적합도 향상', f'NDCG@5 {nd["R1"]:.1f}% → {nd["R3"]:.1f}% (독립 30명, 유의)'),
        ('③ 현장 적용', '교육·연수 통합지원 서비스 구현 및 산업현장 활용 가능성 확인', '위험요인 11건 개선 · 안내로봇 · 연수 교육')]
for i, (t, d, ev) in enumerate(CONC):
    yy = CY6 + 14 + i * 27.5
    text(M + 5, yy, c1w - 10, 7, t, size=14, font=F_XB, color=WHITE, check=False, name=f'결론{i+1}-제목')
    text(M + 5, yy + 7.5, c1w - 10, 11, d, size=11.5, color=PALE, ls=1.1, name=f'결론{i+1}-설명')
    text(M + 5, yy + 19, c1w - 10, 6, ev, size=10, font=F_SEMI, color=GOLD, check=False, name=f'결론{i+1}-근거')
x2 = M + c1w + 4
card(x2, CY6, c2w, CH6, '확산-카드')
text(x2 + 5, CY6 + 3, c2w - 10, 8, [[('확산 가능성', {}), ('  (설계상 · 미검증)', {'size': 10, 'font': F_REG, 'color': SUB})]], size=15, font=F_XB, color=NAVY, check=False, name='확산-제목')
EXP = [(TALK, '다른 연수·교육기관', '지식·과정 데이터만 바꾸면 같은 구조로 적용'),
       (VIEW, '피지컬 AI', '안내로봇 등 현장 기기로 서비스 모델 확장'),
       (PICK, '운영 데이터 기반 고도화', '미해결 질문·신고 데이터로 지식을 계속 보완')]
for i, (col, t, d) in enumerate(EXP):
    yy = CY6 + 14 + i * 27.5
    box(x2 + 5, yy, c2w - 10, 23, fill=BG, r=1.8, name=f'확산{i+1}-배경'); box(x2 + 5, yy, 1.5, 23, fill=col, name=f'확산{i+1}-선')
    text(x2 + 10, yy + 2.5, c2w - 18, 7, t, size=13, font=F_XB, color=col, check=False, name=f'확산{i+1}-제목')
    text(x2 + 10, yy + 10.5, c2w - 18, 11, d, size=11.5, ls=1.1, name=f'확산{i+1}-설명')
x3 = x2 + c2w + 4
card(x3, CY6, c3w, CH6, '한계-카드')
text(x3 + 5, CY6 + 3, c3w - 10, 8, '한계 및 향후 과제', size=15, font=F_XB, color=RED, name='한계-제목')
text(x3 + 5, CY6 + 14, c3w - 10, 38, [[('한계', {'font': F_XB, 'color': RED})], '가상 질문·학습자 기반 평가', 'AI 판정자 · 사람 검수 1인', '실제 문의 감소·만족도 미측정'],
     size=11.5, ls=1.2, name='한계-본문')
text(x3 + 5, CY6 + 56, c3w - 10, 38, [[('향후', {'font': F_XB, 'color': VIEW})], '실제 연수생 사용 평가', '사람 정답셋·검수 인원 확대', '음성 출력 등 기능 확장'],
     size=11.5, ls=1.2, name='향후-본문')
QY = CY6 + CH6 + 4; QH = H - 11 - QY
box(M, QY, W - 2 * M, QH, fill=NAVY, r=2.5, name='맺음말-배경'); box(M, QY, 1.8, QH, fill=GOLD, name='맺음말-선')
text(M + 8, QY, 200, QH, [[('AI를 활용하기 위해 문제를 찾은 것이 아니라,', {'color': WHITE})], [('실제 현장의 문제를 해결하기 위해 AI를 활용했습니다.', {'color': GOLD})]],
     size=15, font=F_XB, anchor='m', ls=1.25, name='맺음말')
qx = W - M - 70
box(qx, QY + 3, QH - 6, QH - 6, fill=WHITE, r=1.5, name='QR-배경')
SH.add_picture(os.path.join(A, 'qr_w-ssup.png'), Mm(qx + 1.5), Mm(QY + 4.5), Mm(QH - 9), Mm(QH - 9)).name = 'QR'
text(qx + QH - 3, QY + 3, 70 - QH, QH - 6, [[('지금 써보기', {'font': F_XB, 'color': GOLD, 'size': 13})], 'w-ssup-gpt54', '.vercel.app'], size=10, color=PALE, anchor='m', ls=1.15, name='QR-설명')
notes(s, 40, '정리하겠습니다. 첫째, 분기형 지식 선별과 조건부 재확인으로 정확도를 떨어뜨리지 않으면서 질의응답 비용을 절반 수준으로 줄였습니다. 둘째, 하이브리드 추천과 구성요소 분석으로 추천 적합도를 높이고 그 원인을 확인했습니다. 셋째, 교육·연수 통합지원 서비스를 구현해 실제 현장에서 활용했습니다.\n'
      '이 구조는 지식과 과정 데이터만 바꾸면 다른 연수·교육기관에도 적용할 수 있도록 설계했습니다. 다만 아직은 가상 데이터 기반 평가라는 한계가 있어, 실제 연수생 사용 평가로 이어가겠습니다.\n'
      'AI를 활용하기 위해 문제를 찾은 것이 아니라, 실제 현장의 문제를 해결하기 위해 AI를 활용했습니다. 감사합니다.')

prs.save(OUT)
print('saved', OUT)
for w_ in WARN: print('⚠', w_)
