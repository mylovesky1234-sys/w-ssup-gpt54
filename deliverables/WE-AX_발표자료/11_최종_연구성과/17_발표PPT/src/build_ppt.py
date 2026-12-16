# -*- coding: utf-8 -*-
"""W-SSUP 2026 WE-AX CHALLENGE 본선 발표 PPT(16:9, 6장, 5분) — 편집 가능한 PPTX 생성기.

- 모든 요소는 PowerPoint 기본 도형·텍스트 상자(그래프 포함) → 디자이너가 직접 수정 가능.
- 실험 수치는 08_발표용_그래프/*.csv 원자료에서 읽는다(A0 포스터와 같은 원자료).
- 슬라이드마다 발표 대본(시간 포함)을 '슬라이드 노트'에 넣는다.
- v2(2026-12-16): 최종 요청서 기준 재구성(5장 서비스·검증 / 6장 현장 적용·결론, 제목 30pt·본문 확대)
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
    text(M, 5.5, 220, 6, f'{no:02d}   {kicker}', size=12, font=F_XB, color=kcol, check=False, name='키커')
    text(M, 10.5, W - 2 * M, 13, title, size=30, font=F_XB, color=NAVY, check=False, name='제목')
    if sub: text(M, 24.5, W - 2 * M, 7, sub, size=15, font=F_SEMI, color=SUB, name='부제')
    text(M, H - 7, 200, 5, 'W-SSUP  ·  생성형 AI 기반 교육·연수 통합지원 서비스', size=10, color=SUB, check=False, name='바닥글')
    text(W - M - 90, H - 7, 90, 5, f'2026 WE-AX CHALLENGE    {no} / 6', size=10, color=SUB, align='r', check=False, name='쪽번호')

def card(x, y, w, h, name, fill=WHITE):
    return box(x, y, w, h, fill=fill, r=2.5, name=name)

def head(x, y, w, tag, col, title, name, size=16):
    cw = chip(x, y, tag, col, size=12, h=7.5, name=name + '-태그')
    text(x + cw + 2.5, y, w - cw - 3, 7.5, title, size=size, font=F_XB, color=INK, anchor='m', check=False, name=name + '-제목')

# ───────── 원자료 ─────────
def rcsv(fn):
    with open(os.path.join(G, fn), encoding='utf-8-sig') as f: return list(csv.DictReader(f))
g1 = {r['config']: r for r in rcsv('G1_TALK_ABCD_정확도.csv')}
g2 = {r['config']: r for r in rcsv('G2_TALK_비용_응답시간.csv')}
g3 = {r['step']: r for r in rcsv('G3_TALK_재확인_기여도.csv')}
g4 = {r['method']: r for r in rcsv('G4_PICK_방식비교.csv') if r['mode'] == 'engine'}
g5 = {r['condition']: r for r in rcsv('G5_R3_구성요소제거.csv')}
s3 = rcsv('S3_VIEW_회귀.csv')
s1 = {r['lang']: r for r in rcsv('S1_6개언어_병렬비교.csv')}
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
ja = s1['ja']
ja_b, ja_a = float(ja['acc_before']) * 100, float(ja['acc_after']) * 100
ja_rb, ja_ra = float(ja['refuse_before']) * 100, float(ja['refuse_after']) * 100
ml_lo = min(float(r['acc_after']) for r in s1.values()) * 100
ml_hi = max(float(r['acc_after']) for r in s1.values()) * 100
assert (f1(ja_b), f1(ja_a), f'{ml_lo:.0f}', f'{ml_hi:.0f}') == ('88.3', '95.0', '95', '100')
assert (f1(T['A']['ms']), f'{T["D"]["ms"]:.2f}', f'{T["A"]["ms"]:.2f}') == ('3.0', '1.97', '3.03')
assert f1(nd['R3']) == '74.4' and f1(nd['R3'] - nd['R1']) == '26.5'

def fit(t, maxw, size, font=F_BLK, lo=16):
    while size > lo and tw_mm(t, size, font) > maxw: size -= 1
    return size

def chevrons(x, y, w, h, items, name, size=12.5):
    """items: [(라벨, 채움색, 글자색)] — 왼쪽→오른쪽 흐름(편집 가능한 갈매기 도형)."""
    n = len(items); cw = (w + (n - 1) * 1.2) / n
    for i, (lab, fill, col) in enumerate(items):
        k = MSO_SHAPE.PENTAGON if i == 0 else MSO_SHAPE.CHEVRON
        sh = shape(k, x + i * (cw - 1.2), y, cw, h, fill, name=f'{name}{i+1}-도형')
        try: sh.adjustments[0] = 0.28
        except Exception: pass
        text(x + i * (cw - 1.2) + (1.5 if i == 0 else 3.2), y, cw - 5.5, h, lab, size=size, font=F_XB, color=col, align='c', anchor='m', check=False, name=f'{name}{i+1}')

# ═════════════ SLIDE 01. 표지 ═════════════
s = new_slide()
box(0, 0, W, H, fill=NAVY, name='배경')
for i, col in enumerate((TALK, PICK, VIEW)): box(W / 3 * i, H - 2, W / 3, 2, fill=col, name=f'하단색띠{i}')
text(18, 16, 175, 8, [[('2026 WE-AX CHALLENGE', {'font': F_XB, 'color': GOLD}), ('   |   Work·Education·AX Project', {'color': PALE, 'size': 12})]],
     size=15, check=False, name='행사명')
text(18, 32, 172, 11, '생성형 AI 기반 교육·연수 통합지원 서비스', size=22, font=F_SEMI, color=WHITE, name='연구제목-1')
text(18, 44, 172, 24, [[('「W-SSUP」', {'color': GOLD}), (' 개발', {})]], size=54, font=F_XB, color=WHITE, name='연구제목-2')
text(18, 69, 172, 12, '— 측정 기반 고도화', size=26, font=F_XB, color=WHITE, name='연구제목-부제')
box(18, 88, 172, 16, fill=NAVY2, r=2, name='슬로건-배경'); box(18, 88, 1.6, 16, fill=GOLD, name='슬로건-선')
text(23, 88, 166, 16, [[('고객의 목소리에서 시작된 AX', {'color': GOLD}), (', 측정하며 고친 현장 AI', {'color': WHITE})]],
     size=18, font=F_XB, anchor='m', name='슬로건')
text(18, 113, 172, 22, [[('연구진  ', {'color': PALE}), ('박성수 · 최지훈', {'font': F_XB, 'color': WHITE}),
                          ('      지도교수  ', {'color': PALE}), ('김도국', {'font': F_XB, 'color': WHITE})],
                         [('인하대학교 공학대학원 인공지능융합전공', {'color': PALE})]], size=16, ls=1.35, name='연구진')
box(18, 150, 118, 24, fill=WHITE, r=2.5, name='로고-배경')
lh1 = logo('logo_inha_aicenter.png', 22, 0, 51, '로고1'); SH[-1].top = Mm(162 - lh1 / 2)
lh2 = logo('logo_inha_anchor.png', 80, 0, 52, '로고2'); SH[-1].top = Mm(162 - lh2 / 2)
box(77, 155, 0.3, 14, fill=LINE, name='로고-구분선')
ph = 100
phone('screen_talk_mobile_crop.png', 198, 46, ph, '표지-TALK화면')
phone('screen_view_mobile_crop.png', 254, 46, ph, '표지-VIEW화면')
phone('screen_pick_mobile_crop.png', 226, 34, ph, '표지-PICK화면')
for x_, lab, col in ((199, 'TALK', TALK), (238, 'PICK', PICK), (277, 'VIEW', VIEW)):
    chip(x_, 156, lab, col, size=12, name='표지-' + lab)
text(198, 166, 130, 6, '실제 서비스 화면 · 최종 배포 버전(휴대폰)', size=11, color=PALE, check=False, name='표지-화면설명')
notes(s, 20, '안녕하십니까. 인하대학교 공학대학원 인공지능융합전공 박성수, 최지훈입니다.\n'
      '저희는 연수원에서 교육과정을 개발하고 운영하는 현장 실무자로서, 연수생이 반복해서 겪는 불편을 해결하기 위해 이 연구를 시작했습니다.\n'
      '고객의 목소리에서 시작된 AX, 측정하며 고친 현장 AI, W-SSUP을 소개합니다.')

# ═════════════ SLIDE 02. 현장 문제와 연구목표 ═════════════
s = new_slide()
frame(2, 'PROBLEM & GOAL', '현장 문제와 연구목표', '연수생이 반복해서 겪는 불편에서 출발해, 선행연구를 실제 운영 서비스로 확장')
LX, LW = M, 198
text(LX + 25, 34.5, 92, 6, 'AS-IS   현장 문제', size=13, font=F_XB, color=RED, check=False, name='AS-IS-머리')
text(LX + 128.5, 34.5, 70, 6, 'TO-BE   W-SSUP', size=13, font=F_XB, color=VIEW, check=False, name='TO-BE-머리')
ROWS = [('TALK', TALK, TALK_LT, '반복 문의 · 언어 장벽', '업무시간 외 공백 · 외국인 안내 한계', '근거 기반 즉시 답변', '출처 표시 · 6개 언어'),
        ('PICK', PICK, PICK_LT, '과정 선택의 어려움', '223개 과정 중 맞는 과정 찾기', '맞춤 과정 5개 추천', '구성요소별 점수 근거'),
        ('VIEW', VIEW, VIEW_LT, '시설 찾기 · 신고 불편', '넓은 캠퍼스 · 위험요인 신고', '길찾기 · 사진 신고', 'AI가 사진 유형 분류')]
for i, (k, col, lt, t1, d1, t2, d2) in enumerate(ROWS):
    ry = 42 + i * 30; rh = 26
    box(LX, ry, 22, rh, fill=col, r=2, name=f'{k}-구분')
    text(LX, ry, 22, rh, k, size=17, font=F_BLK, color=WHITE, align='c', anchor='m', check=False, name=f'{k}-구분글')
    card(LX + 25, ry, 96, rh, f'{k}-AS-IS')
    text(LX + 29, ry + 3, 90, 9, t1, size=19, font=F_XB, color=INK, name=f'{k}-AS-IS제목')
    text(LX + 29, ry + 14, 90, 9, d1, size=14, color=SUB, name=f'{k}-AS-IS설명')
    shape(MSO_SHAPE.RIGHT_ARROW, LX + 122.3, ry + rh / 2 - 3.5, 5.2, 7, '#B7C6EA', name=f'{k}-화살표')
    box(LX + 128.5, ry, 69.5, rh, fill=lt, r=2, name=f'{k}-TO-BE')
    text(LX + 132, ry + 3, 65, 9, t2, size=19, font=F_XB, color=col, name=f'{k}-TO-BE제목')
    text(LX + 132, ry + 14, 65, 9, d2, size=14, color=INK, name=f'{k}-TO-BE설명')
STATS = [('약 3만 명¹', '연간 이용 연수생'), ('493건²', '과거 문의 이력 분석'), ('223개', '2026 연간 교육과정')]
sw_ = (LW - 8) / 3
for i, (n_, d_) in enumerate(STATS):
    sx = LX + i * (sw_ + 4)
    card(sx, 134, sw_, 32, f'근거{i+1}')
    text(sx + 4, 136, sw_ - 8, 15, n_, size=32, font=F_BLK, color=NAVY, check=False, name=f'근거{i+1}-수치')
    text(sx + 4, 153, sw_ - 8, 9, d_, size=14, color=SUB, name=f'근거{i+1}-설명')
text(LX, 168.5, LW, 5, '¹ 연수원 내부 자료(2026 사내 AX 챌린지 발표) — 집계 기준연도 확인 필요   ² 석사논문 4-1절 문의 이력(개인정보 가림, 평가에는 미사용)',
     size=10.5, color=SUB, name='출처')
RX = LX + LW + 8; RW = W - M - RX
card(RX, 35, RW, 70, '연구목표-카드')
text(RX + 5, 37.5, RW - 10, 9, '연구목표', size=20, font=F_XB, color=NAVY, name='연구목표-제목')
GOALS = [('선행 석사논문', '질의응답·추천 설계(선행연구)', SUB, '#EEF0F5'),
         ('W-SSUP 운영 서비스', 'TALK·PICK·VIEW 통합 구현', TALK, TALK_LT),
         ('비교실험 · 고도화', '측정 → 개선 → 재검증', PICK, PICK_LT)]
for i, (t_, d_, col, lt) in enumerate(GOALS):
    gy = 48.5 + i * 18.5
    box(RX + 5, gy, RW - 10, 14.5, fill=lt, r=1.8, name=f'목표{i+1}-배경')
    text(RX + 9, gy + 0.5, RW - 18, 7.5, t_, size=16, font=F_XB, color=(INK if i == 0 else col), name=f'목표{i+1}-제목')
    text(RX + 9, gy + 7.8, RW - 18, 6.5, d_, size=13, color=INK, name=f'목표{i+1}-설명')
    if i < 2: shape(MSO_SHAPE.DOWN_ARROW, RX + RW / 2 - 2.5, gy + 14.7, 5, 3.6, '#B7C6EA', name=f'목표{i+1}-화살표')
card(RX, 109, RW, 69, '산학협력-카드')
text(RX + 5, 111.5, RW - 10, 9, '산학협력', size=20, font=F_XB, color=NAVY, name='산학협력-제목')
FLOW = [('현장 요구 발굴', '연수원', VIEW), ('대학원 연구·교수 자문', '인하대', PICK), ('AI 기술 설계·구현', '연구팀', TALK), ('현장 적용·피드백', '연수원', VIEW)]
for i, (t_, who, col) in enumerate(FLOW):
    fy = 122 + i * 9.6
    box(RX + 5, fy, RW - 10, 8, fill=BG, r=1.5, name=f'협력{i+1}-배경')
    box(RX + 5, fy, 1.4, 8, fill=col, name=f'협력{i+1}-선')
    text(RX + 9, fy, RW - 36, 8, f'{i+1}  {t_}', size=15, font=F_SEMI, anchor='m', name=f'협력{i+1}')
    text(RX + RW - 27, fy, 20, 8, who, size=12, font=F_XB, color=col, align='r', anchor='m', check=False, name=f'협력{i+1}-주체')
text(RX + 5, 161, RW - 10, 15, [[('지도교수 정기 연구지도 6회', {'font': F_XB, 'color': PICK})], [('2026.9.22~10.27 · Zoom · 논문 지도·기술 자문', {'size': 12, 'color': SUB})]],
     size=15, ls=1.1, name='산학협력-실적')
notes(s, 40, '연수원은 연간 약 3만 명이 이용하는 현장입니다. 현장의 불편은 세 가지였습니다.\n'
      '반복되는 행정문의와 업무시간 외 공백, 외국인 연수생의 언어 장벽. 223개 과정 중 나에게 맞는 과정 찾기. 그리고 넓은 캠퍼스에서의 길찾기와 위험요인 신고입니다.\n'
      '그래서 선행 석사논문의 질의응답·추천 설계를 TALK·PICK·VIEW 운영 서비스로 확장하고, 비교실험으로 검증하며 고도화하는 것을 목표로 삼았습니다.\n'
      '연수원의 현장 요구에서 출발해 지도교수님의 정기 연구지도 여섯 차례와 기술 자문을 거쳐 설계했고, 다시 현장에 적용했습니다.')

# ═════════════ SLIDE 03. 시스템 설계 및 핵심 기술 ═════════════
s = new_slide()
frame(3, 'SYSTEM & ALGORITHM', '시스템 설계 및 핵심 기술', '세 서비스가 하나의 AI 계층과 데이터를 공유 — 핵심은 분기형 질의응답과 하이브리드 추천')
AY, AH3 = 35, 44
cg3 = 7; cw4 = (W - 2 * M - 3 * cg3) / 4
LAYERS = [('① 사용자 인터페이스', NAVY, ['연수생 · 운영자', 'PC · 휴대폰 웹', '6개 언어 · 음성 입력']),
          ('② 서비스', NAVY, None),
          ('③ AI 처리 · 추천 알고리즘', NAVY, ['LLM: 분류·답변·사진 분석', 'R3 하이브리드 추천 점수', '근거 확인 · 조건부 재확인']),
          ('④ 데이터 · 운영관리', NAVY, ['지식 11분야 · 과정 223개', '직무 태그 14종 · 건물 8곳', '대시보드 · 미해결·신고 관리'])]
for i, (t_, col, lines) in enumerate(LAYERS):
    x_ = M + i * (cw4 + cg3)
    box(x_, AY, cw4, AH3, fill=WHITE, r=2.5, name=f'계층{i+1}-카드')
    box(x_, AY, cw4, 9, fill=col, r=2.5, name=f'계층{i+1}-머리')
    text(x_, AY, cw4, 9, t_, size=14, font=F_XB, color=WHITE, align='c', anchor='m', name=f'계층{i+1}-제목')
    if lines:
        text(x_ + 3, AY + 11, cw4 - 6, 27, lines, size=14, align='c', anchor='m', ls=1.15, space_after=1.5, name=f'계층{i+1}-내용')
    else:
        for j, (k, lab, c_) in enumerate((('TALK', '질의응답', TALK), ('PICK', '과정 추천', PICK), ('VIEW', '시설 안내·신고', VIEW))):
            box(x_ + 4, AY + 12 + j * 10.3, cw4 - 8, 8.6, fill=c_, r=1.5, name=f'서비스-{k}-배경')
            text(x_ + 4, AY + 12 + j * 10.3, cw4 - 8, 8.6, [[(k + '  ', {'font': F_BLK}), (lab, {'font': F_SEMI})]], size=14, color=WHITE, align='c', anchor='m', name=f'서비스-{k}')
    if i < 3: shape(MSO_SHAPE.RIGHT_ARROW, x_ + cw4 + 1, AY + AH3 / 2 - 3, 5, 6, '#B7C6EA', name=f'계층{i+1}-화살표')
text(M + 2 * (cw4 + cg3), AY + AH3 - 6.5, cw4, 5, '모델: Claude Haiku 4.5 (서버 호출)', size=10.5, color=SUB, align='c', check=False, name='계층3-모델')
PY = AY + AH3 + 4; PH = H - 10 - PY
tw = 140; pw = 104; vw = W - 2 * M - tw - pw - 8
tx = M
card(tx, PY, tw, PH, 'TALK흐름-카드')
head(tx + 4, PY + 3, tw - 8, 'TALK', TALK, '분기형 지식 선별 + 조건부 재확인', 'TALK흐름', size=15)
def node(x, y, w, h, lab, fill=WHITE, line=TALK, color=INK, size=13, font=F_SEMI, name=None, dash=False):
    box(x, y, w, h, fill=fill, line=line, lw=0.4, r=1.5, name=name + '-상자', dash=dash)
    text(x + 0.5, y, w - 1, h, lab, size=size, font=font, color=color, align='c', anchor='m', ls=1.0, name=name)
r1 = PY + 16; nh = 11
xq = tx + 4; x1 = xq + 14 + 4; x2 = x1 + 29 + 4; x3 = x2 + 29 + 4
node(xq, r1, 14, nh, '질문', name='T-질문')
node(x1, r1, 29, nh, '① 유형 분류', fill=TALK, color=WHITE, font=F_XB, name='T-분류')
node(x2, r1, 29, nh, '② 지식 선별', name='T-선별')
node(x3, r1, 46, nh, '③ 근거 기반 답변', fill=TALK, color=WHITE, font=F_XB, name='T-답변생성')
for a, b in ((xq + 14, x1), (x1 + 29, x2), (x2 + 29, x3)): arrow(a + 0.3, r1 + nh / 2, b - 0.3, r1 + nh / 2, color=TALK, name='T-화살표')
dcx = x3 + 23; dy = r1 + nh + 4.5; dW, dH = 42, 15
arrow(dcx, r1 + nh, dcx, dy, color=TALK, name='T-a판단')
shape(MSO_SHAPE.DIAMOND, dcx - dW / 2, dy, dW, dH, WHITE, name='T-판단-도형', line=TALK, lw=0.5)
text(dcx - dW / 2, dy, dW, dH, '근거 충분?', size=13, font=F_XB, color=TALK, align='c', anchor='m', check=False, name='T-판단')
aw_ = 32; ax_ = dcx - dW / 2 - 8 - aw_
node(ax_, dy + 2, aw_, nh, '답변 + 출처', fill=NAVY, line=NAVY, color=WHITE, font=F_XB, name='T-최종답변')
arrow(dcx - dW / 2, dy + dH / 2, ax_ + aw_, dy + dH / 2, color=TALK, name='T-a충분')
text(ax_ + aw_ + 0.5, dy + 1.2, 9, 5, '충분', size=11, font=F_XB, color=TALK, check=False, name='T-충분')
ry = dy + dH + 6; rw_ = 40
node(dcx - rw_ / 2, ry, rw_, 14, ['④ 전체 지식', '1회 재확인'], fill=GOLD_LT, line='#C99A16', font=F_XB, name='T-재확인')
arrow(dcx, dy + dH, dcx, ry, color=RED, name='T-a부족')
text(dcx + 1.5, dy + dH + 0.3, 12, 5, '부족', size=11, font=F_XB, color=RED, check=False, name='T-부족')
fx = ax_ + aw_ / 2
arrow(dcx - rw_ / 2, ry + 7, fx, ry + 7, color=TALK, head=False, name='T-찾음선')
arrow(fx, ry + 7, fx, dy + 2 + nh, color=TALK, name='T-a찾음')
text(fx + 1.5, ry + 1.3, 12, 5, '찾음', size=11, font=F_XB, color=TALK, check=False, name='T-찾음')
cxg = xq; cwg = 30
node(cxg, ry + 1.5, cwg, nh, '문의처 안내', line=SUB, name='T-문의처')
c1 = x1 + 9
arrow(c1, r1 + nh, c1, ry + 1.5, color=SUB, dash=True, name='T-a범위밖')
text(c1 + 1.2, r1 + nh + 1, 20, 5, '범위 밖', size=11, font=F_XB, color=SUB, check=False, name='T-범위밖')
yb = ry + 14 + 4.5
arrow(dcx, ry + 14, dcx, yb, color=SUB, head=False, name='T-없음선1')
arrow(dcx, yb, cxg + cwg / 2, yb, color=SUB, head=False, name='T-없음선2')
arrow(cxg + cwg / 2, yb, cxg + cwg / 2, ry + 1.5 + nh, color=SUB, name='T-a없음')
text(dcx - 34, yb + 0.6, 31, 5, '그래도 없음', size=11, color=SUB, align='r', check=False, name='T-없음')
box(tx + tw - 38, PY + PH - 6, 3.2, 3.2, fill=TALK, name='T-범례칸')
text(tx + tw - 34, PY + PH - 7.2, 32, 5, 'LLM 호출 단계', size=10.5, color=SUB, check=False, name='T-범례')
# PICK
px = tx + tw + 4
card(px, PY, pw, PH, 'PICK구조-카드')
head(px + 4, PY + 3, pw - 8, 'PICK', PICK, 'R3 하이브리드 추천', 'PICK구조', size=15)
node(px + 4, PY + 13.5, pw - 8, 9, '자연어 요청 → 조건 추출(LLM)', fill=PICK_LT, line=PICK_LT, size=12.5, name='P-입력')
COMPS = [('tag', '태그 일치', '0.3'), ('hist', '수강이력', '0.2'), ('text', 'BM25 텍스트', '0.5')]
bus = px + 7; c0 = PY + 26
arrow(bus, PY + 22.5, bus, c0 + 2 * 11.5 + 4.5, color=PICK, head=False, name='P-분기선')
for i, (sub_, lab, wt) in enumerate(COMPS):
    cy = c0 + i * 11.5
    arrow(bus, cy + 4.5, px + 11, cy + 4.5, color=PICK, name=f'P-a{i}')
    box(px + 11, cy, 56, 9, fill=WHITE, line=PICK, lw=0.4, r=1.5, name=f'P-요소{i}-상자')
    text(px + 13, cy, 53, 9, [[('S', {'font': F_XB, 'color': PICK}), (sub_, {'font': F_XB, 'color': PICK, 'size': 10, 'base': -25}), ('  ' + lab, {})]], size=13, anchor='m', check=False, name=f'P-요소{i}')
    text(px + 68, cy, 14, 9, '×' + wt, size=13, font=F_XB, color=PICK, anchor='m', check=False, name=f'P-가중치{i}')
    arrow(px + 82, cy + 4.5, px + 85.5, c0 + 16, color=PICK, name=f'P-합a{i}')
shape(MSO_SHAPE.OVAL, px + 85.5, c0 + 11, 10, 10, PICK, name='P-합-도형')
text(px + 85.5, c0 + 11, 10, 10, 'Σ', size=16, font=F_BLK, color=WHITE, align='c', anchor='m', check=False, name='P-합')
arrow(px + 90.5, c0 + 21, px + 90.5, c0 + 26.5, color=PICK, name='P-a결과')
text(px + 78, c0 + 27, 25, 6, '상위 5개', size=12, font=F_XB, color=PICK, align='c', check=False, name='P-결과')
box(px + 4, PY + 62, pw - 8, 11, fill=PICK_LT, r=1.5, name='P-수식배경')
text(px + 4, PY + 62, pw - 8, 11, [[('S = 0.3·S', {}), ('tag', {'size': 10, 'base': -25}), (' + 0.2·S', {}), ('hist', {'size': 10, 'base': -25}),
                                    (' + 0.5·S', {}), ('text', {'size': 10, 'base': -25})]], size=15, font=F_XB, color=PICK, align='c', anchor='m', check=False, name='P-수식')
text(px + 4, PY + 75, pw - 8, 10, ['세 점수를 병렬 계산 · 구성요소별 점수를 화면에 공개'], size=11, color=SUB, name='P-주석')
# VIEW
vx = px + pw + 4
card(vx, PY, vw, PH, 'VIEW구조-카드')
head(vx + 4, PY + 3, vw - 8, 'VIEW', VIEW, '현장 안내·신고', 'VIEW구조', size=15)
for i, (t, steps) in enumerate([('길찾기', ['건물 선택', '정문 기준 경로', '지도·단계 안내']),
                                ('사진 불편신고', ['사진 → AI 유형 분류', '확인·수정 후 접수', '관리자 상태관리'])]):
    vy = PY + 13 + i * 35
    text(vx + 4, vy, vw - 8, 6.5, t, size=14, font=F_XB, color=VIEW, check=False, name=f'V-{t}')
    box(vx + 4, vy + 7.5, vw - 8, 25, fill=VIEW_LT, r=1.5, name=f'V-{t}-배경')
    text(vx + 5, vy + 7.5, vw - 10, 25, [s_ if j == 0 else '↓ ' + s_ for j, s_ in enumerate(steps)], size=12.5, ls=1.1, anchor='m', align='c', name=f'V-{t}-흐름')
notes(s, 50, '시스템은 사용자 화면, 세 가지 서비스, AI 처리 계층, 데이터와 운영관리로 구성됩니다.\n'
      'TALK는 질문 유형을 먼저 분류해 필요한 지식만 골라 답하고, 근거가 부족할 때만 전체 지식으로 한 번 더 확인합니다. 범위 밖이거나 끝내 근거가 없으면 지어내지 않고 문의처를 안내합니다.\n'
      'PICK은 태그, 수강이력, BM25 텍스트 점수를 병렬로 계산해 0.3, 0.2, 0.5 가중치로 합친 R3 하이브리드 추천입니다. 가중치는 평가와 분리된 개발용 데이터로만 정했고, 상위 5개 과정과 구성요소별 점수를 함께 보여줍니다.\n'
      'VIEW는 지도 기반 길찾기와 사진 한 장으로 불편 유형을 분류하는 멀티모달 신고를 제공하고, 관리자는 대시보드에서 미해결 질문과 신고 상태를 관리합니다.')

# ═════════════ SLIDE 04. 실험으로 발견하고 개선하다 ═════════════
s = new_slide()
frame(4, 'EXPERIMENT → IMPROVEMENT', '실험으로 발견하고 개선하다', '측정 → 문제 발견 → 알고리즘 개선 → 재검증')
CW2 = (W - 2 * M - 5) / 2; CY, CH = 34, H - 10 - 34
lx = M
card(lx, CY, CW2, CH, 'S4-TALK-카드')
head(lx + 4, CY + 3, CW2 - 8, 'RESEARCH 01', TALK, 'TALK 분기형 질의응답 고도화', 'S4-TALK', size=17)
text(lx + 4, CY + 11.5, CW2 - 8, 5.5, '평가용 가상 질문 160개 × 조건별 2회 반복 비교', size=12, color=SUB, check=False, name='S4-TALK-조건')
cols = [('전체\n정확도', 'acc', '%'), ('범위 밖\n처리율', 'oos', '%'), ('1천 건당\n비용', 'cost', '$'), ('잘못된\n거절률', 'fr', '%')]
LBL = {'A': '전체 지식 입력', 'B': '추측 방지 추가', 'C': '분기형 지식 선별', 'D': '조건부 재확인(최종)'}
tx0 = lx + 4; lab_w = 58; cw_ = (CW2 - 8 - lab_w) / 4; ty0 = CY + 18
for j, (h_, key, u) in enumerate(cols):
    text(tx0 + lab_w + j * cw_, ty0, cw_, 10, h_.split('\n'), size=12, font=F_SEMI, color=SUB, align='c', anchor='b', ls=0.95, check=False, name=f'S4-표머리{j}')
for i, k in enumerate('ABCD'):
    ry = ty0 + 11 + i * 9
    if k == 'D': box(tx0 - 1, ry - 0.3, CW2 - 6, 8.6, fill=TALK_LT, r=1.2, name='S4-D행-강조')
    box(tx0, ry + 0.9, 6.5, 6.5, fill=(TALK if k == 'D' else GREY), r=1, name=f'S4-{k}-칸')
    text(tx0, ry + 0.9, 6.5, 6.5, k, size=11.5, font=F_XB, color=WHITE, align='c', anchor='m', check=False, name=f'S4-{k}-글')
    text(tx0 + 8.5, ry, lab_w - 9, 8.3, LBL[k], size=14, font=(F_XB if k == 'D' else F_REG), color=(TALK if k == 'D' else INK), anchor='m', name=f'S4-{k}-이름')
    for j, (h_, key, u) in enumerate(cols):
        v = T[k][key]; cx = tx0 + lab_w + j * cw_
        hot = (k == 'C' and key == 'fr')
        if hot: box(cx + 1.5, ry + 0.6, cw_ - 3, 7.2, fill=RED_LT, r=1, name='S4-C거절-강조')
        sval = ((f'{v:.0f}%' if v in (0, 100) else f'{v:.1f}%') if u == '%' else f'${v:.2f}')
        text(cx, ry, cw_, 8.3, sval, size=14, font=(F_XB if (k == 'D' or hot) else F_SEMI), color=(RED if hot else (TALK if k == 'D' else INK)),
             align='c', anchor='m', check=False, name=f'S4-{k}-{key}')
fy4 = ty0 + 11 + 4 * 9 + 2.5
chevrons(tx0, fy4, CW2 - 8, 10, [('분기형 선별', '#DCE5FB', NAVY), ('비용 감소', '#DCE5FB', NAVY), ('거절 증가 발견', RED, WHITE),
                                  ('조건부 재확인', GOLD, NAVY), ('정확도 회복', TALK, WHITE)], 'S4-T흐름', size=12)
KT = [(f'−{cut_AD:.1f}%', '질문당 비용 절감 (A→D)'), (f'{T["A"]["oos"]:.1f}→{T["D"]["oos"]:.0f}%', '범위 밖 질문 처리율'),
      (f'{T["A"]["ms"]:.2f}→{T["D"]["ms"]:.2f}초', '평균 응답시간'), (f'+{float(dc["acc_diff"])*100:.1f}%p', '재확인 효과 정확도 (C→D, 유의)')]
ktw = (CW2 - 8 - 4) / 2; kth = 22
for i, (num, lab) in enumerate(KT):
    kx = tx0 + (i % 2) * (ktw + 4); ky = fy4 + 13 + (i // 2) * (kth + 3)
    box(kx, ky, ktw, kth, fill=TALK_LT, r=2, name=f'S4-T핵심{i+1}-배경')
    text(kx + 4, ky + 1.2, ktw - 8, 12, num, size=fit(num, ktw - 8, 30), font=F_BLK, color=TALK, check=False, name=f'S4-T핵심{i+1}-수치')
    text(kx + 4, ky + 14, ktw - 8, 7, lab, size=13, font=F_SEMI, color=INK, name=f'S4-T핵심{i+1}-설명')
text(tx0, CY + CH - 10, CW2 - 8, 9, f'※ A→D 전체 정확도 차이(+{float(g3["전체 효과(D−A)"]["acc_diff"])*100:.1f}%p)는 통계적으로 유의하지 않음 · 95% 부트스트랩 CI · 응답 모델 Claude Haiku 4.5',
     size=10.5, color=SUB, name='S4-TALK-주의')
# PICK
rx = M + CW2 + 5
card(rx, CY, CW2, CH, 'S4-PICK-카드')
head(rx + 4, CY + 3, CW2 - 8, 'RESEARCH 02', PICK, 'PICK 하이브리드 추천 고도화', 'S4-PICK', size=17)
text(rx + 4, CY + 11.5, CW2 - 8, 5.5, '독립 가상 학습자 프로필 30개 · NDCG@5 = 상위 5개 추천의 순위 적합도', size=12, color=SUB, check=False, name='S4-PICK-조건')
chevrons(rx + 4, CY + 19, CW2 - 8, 10, [('태그 기반', '#EEE5FF', NAVY), ('+텍스트·이력', '#EEE5FF', NAVY), ('R3 설계', '#EEE5FF', NAVY),
                                        ('비교실험', PICK_LT, NAVY), ('기여도 분석', PICK, WHITE)], 'S4-P흐름', size=12)
ORDER = [('Random', 'Random', GREY), ('R2', 'R2 이력', GREY), ('R1', 'R1 태그(기존)', '#6B7390'), ('BM25', 'BM25 텍스트', GREY), ('R3', 'R3 하이브리드', PICK)]
bx0 = rx + 40; bwm = CW2 - 40 - 22
for i, (k, lab, col) in enumerate(ORDER):
    by = CY + 32 + i * 9; v = nd[k]
    text(rx + 4, by, 34, 8, lab, size=13.5, font=(F_XB if k == 'R3' else F_SEMI), color=(PICK if k == 'R3' else INK), align='r', anchor='m', check=False, name=f'S4-P-{k}-이름')
    box(bx0, by + 1.2, bwm, 5.6, fill='#EEF0F5', name=f'S4-P-{k}-바탕')
    box(bx0, by + 1.2, bwm * v / 100, 5.6, fill=col, name=f'S4-P-{k}-막대')
    lo, hi = float(g4[k]['ci_lo']) * 100, float(g4[k]['ci_hi']) * 100
    arrow(bx0 + bwm * lo / 100, by + 4, bx0 + bwm * hi / 100, by + 4, color=INK, lw=0.25, head=False, name=f'S4-P-{k}-신뢰구간')
    text(bx0 + bwm + 1.5, by, 20, 8, f'{v:.1f}%', size=14, font=(F_XB if k == 'R3' else F_SEMI), color=(PICK if k == 'R3' else INK), anchor='m', check=False, name=f'S4-P-{k}-값')
yb4 = CY + 32 + 5 * 9 + 2.5
tlw = 60
box(rx + 4, yb4, tlw, 26, fill=PICK_LT, r=2, name='S4-P핵심1-배경')
text(rx + 8, yb4 + 1.5, tlw - 8, 14, f'+{nd["R3"]-nd["R1"]:.1f}%p', size=32, font=F_BLK, color=PICK, check=False, name='S4-P핵심1-수치')
text(rx + 8, yb4 + 16, tlw - 8, 9, '기존 태그(R1) 대비 · 유의', size=13, font=F_SEMI, name='S4-P핵심1-설명')
box(rx + 4, yb4 + 29, tlw, 19, fill='#EEF0F5', r=2, name='S4-P핵심2-배경')
text(rx + 8, yb4 + 30, tlw - 8, 9, f'+{nd["R3"]-nd["BM25"]:.1f}%p', size=20, font=F_BLK, color='#6B7390', check=False, name='S4-P핵심2-수치')
text(rx + 8, yb4 + 39.5, tlw - 8, 7, 'BM25 대비 · 유의차 없음', size=12.5, font=F_SEMI, color=SUB, name='S4-P핵심2-설명')
ax0 = rx + 4 + tlw + 4; aw0 = CW2 - 8 - tlw - 4
box(ax0, yb4, aw0, 48, fill=WHITE, line=LINE, lw=0.4, r=2, name='S4-P-제거-배경')
text(ax0 + 3, yb4 + 2, aw0 - 6, 7, '구성요소 제거 실험 (R3 대비)', size=13.5, font=F_XB, color=PICK, check=False, name='S4-P-제거-제목')
zx = ax0 + 24 + 28; sc = 28 / 15
arrow(zx, yb4 + 10, zx, yb4 + 10 + 3 * 8, color=INK, lw=0.35, head=False, name='S4-P-제거-0선')
for i, (lab, key) in enumerate([('텍스트', 'R3 w/o Text'), ('태그', 'R3 w/o Tag'), ('이력', 'R3 w/o History')]):
    dv = float(g5[key]['diff_vs_full']) * 100; sig = g5[key]['significant'] == 'True'; by = yb4 + 10 + i * 8
    text(ax0 + 3, by, 23, 8, lab + ' 제거', size=12.5, font=F_SEMI, anchor='m', check=False, name=f'S4-P-제거-{lab}')
    col = RED if sig else GREY
    if dv < 0: box(zx + dv * sc, by + 1.8, -dv * sc, 4.4, fill=col, name=f'S4-P-제거-{lab}-막대')
    else: box(zx, by + 1.8, dv * sc, 4.4, fill=col, name=f'S4-P-제거-{lab}-막대')
    text(zx + 2 + max(dv, 0) * sc, by, 30, 8, f'{mm(dv)}%p' + (' 유의' if sig else ''), size=12.5, font=F_XB, color=(RED if sig else SUB), anchor='m', check=False, name=f'S4-P-제거-{lab}-값')
text(ax0 + 3, yb4 + 36, aw0 - 6, 11, '→ R3 성능의 핵심은 텍스트(BM25) 요소', size=12.5, font=F_XB, color=INK, name='S4-P-제거-해석')
text(rx + 4, CY + CH - 10, CW2 - 8, 9, '※ 태그·이력 제거 효과는 유의하지 않음(독립적 기여 미입증) · 막대의 선은 95% 신뢰구간 · NDCG@5는 정확도가 아님',
     size=10.5, color=SUB, name='S4-PICK-주의')
notes(s, 90, '가장 중요한 부분입니다. 저희는 측정하고, 문제를 발견하고, 고친 뒤 다시 검증했습니다.\n'
      f'TALK는 평가용 가상 질문 160개를 네 가지 조건으로 두 번씩 비교했습니다. 필요한 지식만 고르는 분기형 선별은 비용을 크게 줄였지만, 답할 수 있는 질문을 거절하는 비율이 {T["C"]["fr"]:.1f}퍼센트로 늘어나는 부작용을 발견했습니다.\n'
      f'그래서 근거가 부족할 때만 전체 지식을 다시 확인하는 조건부 재확인을 도입했고, 정확도가 {float(dc["acc_diff"])*100:.1f}퍼센트포인트 유의하게 회복됐습니다.\n'
      f'최종 방식은 기존 대비 질문당 비용 {cut_AD:.1f}퍼센트 절감, 범위 밖 질문 처리율 {T["A"]["oos"]:.1f}에서 100퍼센트, 평균 응답시간 {T["A"]["ms"]:.2f}초에서 {T["D"]["ms"]:.2f}초입니다. 다만 전체 정확도 차이는 통계적으로 유의하지 않아, 정확도를 유지하면서 비용을 줄였다고 말씀드립니다.\n'
      f'PICK은 독립 가상 학습자 30명으로 다섯 가지 방식을 비교했습니다. R3는 NDCG@5 {nd["R3"]:.1f}퍼센트로 기존 태그 방식보다 {nd["R3"]-nd["R1"]:.1f}퍼센트포인트 유의하게 높았습니다.\n'
      '구성요소 제거 실험에서는 텍스트를 빼면 13.8퍼센트포인트 떨어져 텍스트 요소의 기여가 유의했습니다. 반면 BM25 대비 우위와 태그·이력의 독립적 기여는 유의하지 않아, 이 한계까지 그대로 보고합니다.')

# ═════════════ SLIDE 05. 실제 서비스 구현 및 검증 ═════════════
s = new_slide()
frame(5, 'IMPLEMENTATION & VERIFICATION', '실제 서비스 구현 및 검증', '최종 배포 버전 휴대폰 화면 — 오류를 실험으로 찾아 고치는 검증 체계까지 구축', kcol=VIEW)
PHH = 80; PHW = PHH * 1170 / 1585; pg = 5
SCR = [('screen_talk_mobile_crop.png', 'TALK  답변 · 출처', TALK), ('screen_pick_mobile_crop.png', 'PICK  추천 근거 · 점수', PICK),
       ('screen_view_mobile_crop.png', 'VIEW  지도 길찾기', VIEW), ('screen_view_report_mobile_crop.png', 'VIEW  사진 불편신고', VIEW)]
for i, (fn, lab, col) in enumerate(SCR):
    x_ = M + 1.5 + i * (PHW + pg)
    phone(fn, x_, 36, PHH, f'S5-화면{i+1}')
    w_ = tw_mm(lab, 12.5, F_XB) + 5
    chip(x_ + PHW / 2 - w_ / 2, 36 + PHH + 3, lab, col, size=12.5, name=f'S5-화면{i+1}-이름')
jx = M + 1.5 + 4 * (PHW + pg) - 1; jw = W - M - jx
card(jx, 35, jw, 93, 'S5-다국어-카드')
text(jx + 4, 37.5, jw - 8, 8, '다국어 오류 개선', size=15, font=F_XB, color=TALK, name='S5-다국어-제목')
JF = [('발견', RED, '일본어만 낮음'), ('원인', '#B07D00', '번역 표시 미인식'), ('개선', TALK, '수정 후 재측정')]
for i, (k, col, t_) in enumerate(JF):
    jy = 47 + i * 9
    chip(jx + 4, jy + 0.5, k, col, size=11, h=6.5, name=f'S5-다국어-{k}표시')
    text(jx + 17, jy, jw - 20, 7.5, t_, size=12.5, font=F_SEMI, anchor='m', name=f'S5-다국어-{k}')
text(jx + 4, 76, jw - 8, 6, '일본어 정답률', size=12, font=F_SEMI, color=SUB, check=False, name='S5-일본어-이름')
text(jx + 4, 82, jw - 8, 11, [[(f'{ja_b:.1f}', {'color': SUB, 'size': 17}), (' → ', {'size': 14}), (f'{ja_a:.1f}%', {})]], size=21, font=F_BLK, color=TALK, check=False, name='S5-일본어-값')
text(jx + 4, 95, jw - 8, 6, '범위 밖 질문 처리', size=12, font=F_SEMI, color=SUB, check=False, name='S5-일본어-범위밖이름')
text(jx + 4, 101, jw - 8, 9, [[(f'{ja_rb:.1f}', {'color': SUB, 'size': 15}), (' → ', {'size': 13}), (f'{ja_ra:.0f}%', {})]], size=18, font=F_BLK, color=TALK, check=False, name='S5-일본어-범위밖')
text(jx + 4, 114, jw - 8, 14, ['20문항×3회 · 같은 문항', '재측정(독립 검증 아님)'], size=10.5, color=SUB, ls=1.05, name='S5-다국어-주석')
TILES = [('6개', '지원 언어', '한·영·중·일·인니·베트남', TALK), (f'{ml_lo:.0f}~{ml_hi:.0f}%', '다국어 최종 정답률', '6개 언어 병렬 평가', TALK),
         (f'{view_p}/{view_t}', 'VIEW 기능 검증', '길찾기 20/20 포함', VIEW), (f'{reg_p}/{reg_t}', '자동 회귀 테스트', '단위·API 49 + 화면 49', NAVY),
         ('60/60', '휴대폰 화면 점검', '6개 폭 × 10개 항목', NAVY), ('93.5%', '자동·사람 채점 일치', '77개 답변 · 검수자 1인', PICK)]
ty5 = 133; th5 = H - 10 - ty5; tg = 4; tw5 = (W - 2 * M - 5 * tg) / 6
for i, (num, lab, sub_, col) in enumerate(TILES):
    x_ = M + i * (tw5 + tg)
    card(x_, ty5, tw5, th5, f'S5-검증{i+1}')
    box(x_, ty5, tw5, 1.6, fill=col, name=f'S5-검증{i+1}-선')
    text(x_ + 3, ty5 + 7, tw5 - 6, 14, num, size=fit(num, tw5 - 6, 30), font=F_BLK, color=col, align='c', check=False, name=f'S5-검증{i+1}-수치')
    text(x_ + 2, ty5 + 23, tw5 - 4, 7, lab, size=13.5, font=F_XB, color=INK, align='c', name=f'S5-검증{i+1}-이름')
    text(x_ + 2, ty5 + 31, tw5 - 4, 7, sub_, size=11, color=SUB, align='c', name=f'S5-검증{i+1}-설명')
notes(s, 40, '실제 배포 중인 휴대폰 화면입니다. TALK는 답변과 함께 출처를, PICK은 추천 근거와 구성요소별 점수를, VIEW는 길찾기와 사진 불편신고를 제공합니다.\n'
      '6개 언어 병렬 평가에서 일본어만 낮게 나온 오류를 발견해, 번역된 근거 없음 표시를 인식하도록 고친 뒤 다시 측정했고, 최종 정답률은 언어별 95에서 100퍼센트였습니다.\n'
      '이 밖에 VIEW 기능검증 31개 중 30개, 자동 회귀 테스트 98개, 휴대폰 화면 점검 60개를 모두 통과했고, 자동 채점과 사람 채점은 93.5퍼센트 일치했습니다.')

# ═════════════ SLIDE 06. 연구실을 넘어 실제 현장으로 ═════════════
s = new_slide()
frame(6, 'FIELD APPLICATION & EXPANSION', '연구실을 넘어 실제 현장으로', '현장 적용 성과는 AI 성능평가와 별개인 연수원 운영 실적', kcol=VIEW)
cg = 5; cw3 = (W - 2 * M - 2 * cg) / 3; CY6, CH6 = 34, 84; PH6 = 44
CASES = [('CASE 01', '현장 안전관리', VIEW, '위험요인 11건 발굴 → 11건 개선', 'W-SSUP 활용 위험신고 캠페인', '온·오프라인 캠페인 전체 성과'),
         ('CASE 02', '피지컬 AI', TALK, '안내로봇에 설계 모델 적용', '제조AI 교육센터 안내로봇', '로봇 개발·직접 연동 아님'),
         ('CASE 03', 'AI 인력양성', PICK, '6회 운영 · 56명 수료', 'AI 업무자동화 연수에 개발사례 활용', '과정 전체 실적 · 이용자 수 아님')]
for i, (cno, ttl, col, key, cap, scope) in enumerate(CASES):
    cx = M + i * (cw3 + cg)
    card(cx, CY6, cw3, CH6, f'{cno}-카드')
    box(cx, CY6, cw3, 10, fill=col, r=2.5, name=f'{cno}-머리')
    text(cx + 4, CY6, cw3 - 8, 10, [[(cno + '   ', {'font': F_BLK, 'size': 12}), (ttl, {})]], size=15, font=F_XB, color=WHITE, anchor='m', check=False, name=f'{cno}-제목')
    py_ = CY6 + 12.5; pxw = cw3 - 8; px_ = cx + 4
    if i == 0:
        bw_ = (pxw - 2) / 2
        picture(os.path.join(A, 'field-plug-before.png'), px_, py_, bw_, PH6, name='CASE01-개선전')
        picture(os.path.join(A, 'field-plug-after.png'), px_ + bw_ + 2, py_, bw_, PH6, name='CASE01-개선후')
        chip(px_ + 1, py_ + 1, '개선 전', RED, size=11, name='CASE01-개선전표시')
        chip(px_ + bw_ + 3, py_ + 1, '개선 후', VIEW, size=11, name='CASE01-개선후표시')
    elif i == 1:
        import sys; sys.path.insert(0, HERE); from photo_fit import fit_blur
        rp = fit_blur(os.path.join(A, 'field-robot-crop.jpg'), pxw / PH6, os.path.join(HERE, '_robot_fit_ppt.png'), inset=0, scale=1.0)
        picture(rp, px_, py_, pxw, PH6, name='CASE02-안내로봇')
        chip(px_ + 1, py_ + 1, '제조AI 교육센터 안내로봇', NAVY, size=10.5, name='CASE02-사진설명')
    else:
        box(px_, py_, pxw, PH6, fill='#F7F2FF', line=PICK, lw=0.4, r=2, dash=True, name='CASE03-사진자리')
        text(px_ + 3, py_, pxw - 6, PH6, [[('사진 삽입 위치', {'font': F_XB, 'size': 14, 'color': PICK})], 'AI 업무자동화 연수 현장'],
             size=12, color=SUB, align='c', anchor='m', ls=1.2, name='CASE03-사진자리안내')
    text(cx + 4, py_ + PH6 + 2.5, cw3 - 8, 10, key, size=18, font=F_BLK, color=col, name=f'{cno}-핵심')
    text(cx + 4, py_ + PH6 + 12.5, cw3 - 8, 7, cap, size=13, font=F_SEMI, name=f'{cno}-설명')
    text(cx + 4, py_ + PH6 + 19.5, cw3 - 8, 6, '※ ' + scope, size=11, color=SUB, name=f'{cno}-범위')
RY6 = CY6 + CH6 + 4; RH6 = 31
hw = (W - 2 * M - 5) / 2
card(M, RY6, hw, RH6, '확산-카드')
text(M + 5, RY6 + 2.5, hw - 10, 8, [[('확산 가능성', {}), ('   설계상 확장 가능성 · 미검증', {'size': 12, 'font': F_REG, 'color': SUB})]], size=16, font=F_XB, color=NAVY, check=False, name='확산-제목')
for j, (lab, col, lt) in enumerate((('안내 지식', TALK, TALK_LT), ('교육과정', PICK, PICK_LT), ('시설 데이터', VIEW, VIEW_LT))):
    box(M + 5 + j * 31, RY6 + 13, 28, 9, fill=lt, r=1.5, name=f'확산-데이터{j+1}-배경')
    text(M + 5 + j * 31, RY6 + 13, 28, 9, lab, size=13, font=F_XB, color=col, align='c', anchor='m', name=f'확산-데이터{j+1}')
text(M + 5 + 93, RY6 + 13, 8, 9, '교체', size=11, font=F_SEMI, color=SUB, anchor='m', check=False, name='확산-교체')
shape(MSO_SHAPE.RIGHT_ARROW, M + 5 + 102, RY6 + 14.5, 6, 6, '#B7C6EA', name='확산-화살표')
text(M + 5 + 110, RY6 + 11, hw - 120, 13, ['다른 교육기관에', '같은 구조로 적용'], size=13, font=F_XB, color=NAVY, anchor='m', ls=1.05, name='확산-결과')
text(M + 5, RY6 + 24, hw - 10, 6, '서비스 구조는 그대로, 기관별 데이터만 바꾸도록 설계', size=11.5, color=SUB, name='확산-설명')
lx6 = M + hw + 5
card(lx6, RY6, hw, RH6, '한계-카드')
text(lx6 + 5, RY6 + 2.5, hw - 10, 8, '연구 한계 및 향후 과제', size=16, font=F_XB, color=RED, check=False, name='한계-제목')
text(lx6 + 5, RY6 + 11.5, hw - 10, 18, ['· 평가용 가상 데이터 · AI 판정자 활용의 한계', '· 실제 이용자 대상 효과 검증 필요', '· 운영 데이터 축적 · 사람 검수 확대'],
     size=13, ls=1.12, name='한계-본문')
QY = RY6 + RH6 + 3.5; QH = H - 9.5 - QY
box(M, QY, W - 2 * M, QH, fill=NAVY, r=2.5, name='맺음말-배경'); box(M, QY, 1.8, QH, fill=GOLD, name='맺음말-선')
text(M + 8, QY, 240, QH, [[('AI를 활용하기 위해 문제를 찾은 것이 아니라,', {'color': WHITE})], [('실제 현장의 문제를 해결하기 위해 AI를 활용했습니다.', {'color': GOLD})]],
     size=16, font=F_XB, anchor='m', ls=1.15, name='맺음말')
qs = QH - 3
qx = W - M - 4 - qs - 34
box(qx, QY + 1.5, qs, qs, fill=WHITE, r=1, name='QR-배경')
SH.add_picture(os.path.join(A, 'qr_w-ssup.png'), Mm(qx + 0.8), Mm(QY + 2.3), Mm(qs - 1.6), Mm(qs - 1.6)).name = 'QR'
text(qx + qs + 2.5, QY, 34, QH, [[('지금 써보기', {'font': F_XB, 'color': GOLD, 'size': 13})], 'w-ssup-gpt54', '.vercel.app'], size=10, color=PALE, anchor='m', ls=1.05, check=False, name='QR-설명')
notes(s, 60, 'W-SSUP은 연구실을 넘어 현장 안전관리, 피지컬 AI, 인력양성 세 영역에 적용했습니다.\n'
      '첫째, W-SSUP을 활용한 위험신고 캠페인에서 온·오프라인 합계 위험요인 11건을 발굴해 모두 개선했습니다.\n'
      '둘째, 제조AI 교육센터 안내로봇에 W-SSUP의 서비스 설계 모델을 적용했습니다.\n'
      '셋째, AI 업무자동화 연수에서 W-SSUP 개발사례를 교육에 활용했고, 해당 과정은 6회 운영되어 56명이 수료했습니다.\n'
      '이 구조는 기관별 지식과 과정, 시설 데이터만 바꾸면 다른 교육기관에도 적용할 수 있도록 설계했습니다. 다만 가상 데이터와 AI 판정자 기반 평가라는 한계가 있어, 운영 데이터를 쌓고 사람 검수를 늘려 실제 이용자 대상 효과 검증으로 이어가겠습니다.\n'
      'AI를 활용하기 위해 문제를 찾은 것이 아니라, 실제 현장의 문제를 해결하기 위해 AI를 활용했습니다. 감사합니다.')

prs.save(OUT)
print('saved', OUT)
for w_ in WARN: print('⚠', w_)
