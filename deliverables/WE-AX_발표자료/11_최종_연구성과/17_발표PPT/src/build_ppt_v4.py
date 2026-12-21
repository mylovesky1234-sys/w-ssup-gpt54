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


# ════════════════════════════════════════════════════════════════════
# v4(2026-12-21): 업체 발표자료(7장) 구성·문구를 그대로 따르되 A0 포스터 디자인 언어로 재구성
#  - 포스터 색: 파랑 #0C6DF0 · 배경 #F2F5FA · 노랑 #FFBC0A · 보라 #8B3DFF
#  - 표지 파란 전면 + 핵심 성과 5칸(포스터 머리와 같음), 본문 파란 제목 띠 + 포스터 장 구분(Ⅰ~Ⅳ)
#  - 4장 막대그래프, 6장 하단 파란 마무리 띠(포스터 마무리 문장)
#  - 문구 수정: 2026 WE·AX Project / 초기 버전(A)·선행연구 태그(R1) / 추천 적합도(NDCG@5)
#    / 「위험신고119」 공식 채택 / 외국어 정답률 50.0%→93.9% / 각주는 텍스트 요소 기여로
# ════════════════════════════════════════════════════════════════════
OUT = os.path.join(ROOT, 'W-SSUP_WE-AX_본선발표_v4.pptx')
B, B2, BD, BLT, PALE2 = '#0C6DF0', '#2E83F4', '#0A57C2', '#E8F1FE', '#CFE2FD'
Y, INK, SUB, LINE, BG = '#FFBC0A', '#242424', '#5B6472', '#E3E8EF', '#F2F5FA'
TALK, PICK, VIEW = B, '#8B3DFF', '#12B76A'
TALK_LT, PICK_LT, VIEW_LT = BLT, '#F3EBFF', '#E7F8EF'
LA = os.path.join(HERE, 'assets')
ROMAN = {2: ('Ⅰ', '연구의 필요성 및 목적'), 3: ('Ⅱ', '연구 내용'), 4: ('Ⅲ', '연구 결과'), 5: ('Ⅲ', '연구 결과'), 6: ('Ⅳ', '논의 및 결론'), 7: ('부록', '질의응답용')}

def frame(no, title_runs, sub, footer=True):
    box(0, 0, W, H, fill=BG, name='배경')
    box(0, 0, W, 33, fill=B, name='제목띠')
    shape(MSO_SHAPE.OVAL, W - 70, -42, 110, 80, B2, name='제목띠-장식')
    rn, rt = ROMAN[no]
    lab = f'{rn}  {rt}'
    cw = tw_mm(lab, 12, F_XB) + 8
    box(W - M - cw, 7.5, cw, 8.5, line=WHITE, lw=0.35, r=4.2, name='장구분-테두리')
    text(W - M - cw, 7.5, cw, 8.5, lab, size=12, font=F_XB, color=WHITE, align='c', anchor='m', check=False, name='장구분')
    text(M, 5.5, W - 2 * M - cw - 6, 14, [title_runs], size=28, font=F_XB, color=WHITE, check=False, name='제목')
    text(M, 20.5, W - 2 * M, 8, sub, size=14, font=F_SEMI, color=PALE2, name='부제')
    if footer:
        text(M, H - 7.5, 200, 5, 'W-SSUP   생성형 AI 기반 교육·연수 통합지원 서비스', size=10, color=SUB, check=False, name='바닥글')
        pg = '부록' if no == 7 else f'{no} / 6'
        text(W - M - 90, H - 7.5, 90, 5, f'2026 WE·AX Project     {pg}', size=10, color=SUB, align='r', check=False, name='쪽번호')

def wcard(x, y, w, h, name, fill=WHITE):
    return box(x, y, w, h, fill=fill, line=LINE, lw=0.3, r=3, name=name)

def takeaway(y, runs, name='핵심문장'):
    shape(MSO_SHAPE.OVAL, M, y + 1.3, 5, 5, PALE2, name=name + '-점1')
    shape(MSO_SHAPE.OVAL, M + 3.6, y + 1.3, 5, 5, B, name=name + '-점2')
    text(M + 11, y, 250, 8, [runs], size=17, font=F_XB, color=INK, anchor='m', check=False, name=name)

def crop_pic(path, x, y, w, h, top=0.0, name=None):
    """위에서 top 비율만큼 자르고, 남은 부분을 상자 비율에 맞춰 아래를 자른다."""
    iw, ih = Image.open(path).size
    p = SH.add_picture(path, Mm(x), Mm(y), Mm(w), Mm(h))
    keep_h = iw * h / w / ih
    if keep_h <= 1 - top:
        p.crop_top = top; p.crop_bottom = 1 - top - keep_h
    else:
        p.crop_top = max(0.0, 1 - keep_h); p.crop_bottom = 0
    return _name(p, name)

def big_pair(x, y, before, after, col, size_b=19, size_a=30, name='수치'):
    """'이전 → 이후' 큰 숫자(이전 회색, 이후 색)."""
    wb = tw_mm(before, size_b, F_XB); wa = tw_mm(after, size_a, F_BLK)
    text(x, y + (size_a - size_b) * 0.3528 * 0.62, wb + 2, size_b * 0.3528 * 1.3, before, size=size_b, font=F_XB, color='#9AA3B2', check=False, name=name + '-전')
    text(x + wb + 2, y + (size_a - size_b) * 0.3528 * 0.55, 9, size_b * 0.3528 * 1.3, '→', size=size_b, font=F_XB, color='#9AA3B2', check=False, name=name + '-화살표')
    text(x + wb + 11, y, wa + 2, size_a * 0.3528 * 1.3, after, size=size_a, font=F_BLK, color=col, check=False, name=name + '-후')
    return wb + 11 + wa

# 다국어(포스터·보고서와 같은 원자료 문서 수치): 고정 24문항, 15회 반복 통합
ML_B, ML_A = '50.0%', '93.9%'

# ═════════════ 1. 표지 ═════════════
s = new_slide()
box(0, 0, W, H, fill=B, name='배경')
shape(MSO_SHAPE.OVAL, 200, -60, 190, 170, B2, name='장식원1')
shape(MSO_SHAPE.OVAL, -40, 150, 120, 90, BD, name='장식원2')
bw = tw_mm('2026 WE·AX Project', 13, F_XB) + 9
box(18, 13, bw, 8.5, fill=WHITE, r=4.2, name='행사명-배경')
text(18, 13, bw, 8.5, '2026 WE·AX Project', size=13, font=F_XB, color=B, align='c', anchor='m', check=False, name='행사명')
text(18, 27, 178, 9, '생성형 AI 기반 교육·연수 통합지원 서비스', size=20, font=F_SEMI, color=WHITE, name='연구제목-1')
text(18, 36, 178, 24, 'W-SSUP 개발', size=58, font=F_BLK, color=WHITE, name='연구제목-2')
text(18, 61, 178, 9, "What's up? SSUP에 궁금한 거, 다 해결해 줄게", size=19, font=F_XB, color=Y, name='슬로건')
text(18, 71, 178, 6, 'SSUP = SME Skill Up Platform', size=12, font=F_SEMI, color=PALE2, name='SSUP풀이')
box(18, 83, 172, 0.4, fill=PALE2, name='구분선')
text(18, 88, 178, 9, '고객의 목소리에서 시작된 AX, 측정하며 고친 현장 AI', size=17, font=F_XB, color=WHITE, name='부제')
text(18, 101, 178, 16, [[('연구진  ', {'color': PALE2, 'size': 13}), ('박성수 · 최지훈', {'font': F_XB}),
                          ('      지도교수  ', {'color': PALE2, 'size': 13}), ('김도국', {'font': F_XB})],
                         [('인하대학교 공학대학원 인공지능융합전공', {'color': PALE2, 'size': 13})]], size=16, color=WHITE, ls=1.3, name='연구진')
for i, fn in enumerate(('logo_white_1.png', 'logo_white_2.png')):
    iw, ih = Image.open(os.path.join(LA, fn)).size; lh = 10
    SH.add_picture(os.path.join(LA, fn), Mm(18 + i * 52), Mm(122), Mm(lh * iw / ih), Mm(lh)).name = f'로고{i+1}'
PH = 92; PW = PH * 1170 / 1585
for fn, x, y, nm in (('screen_talk_mobile_crop.png', 199, 33, 'TALK'), ('screen_view_mobile_crop.png', 262, 33, 'VIEW'), ('screen_pick_mobile_crop.png', 230.5, 22, 'PICK')):
    phone(fn, x, y, PH, '표지-' + nm + '화면')
for lab, sub_, col, cx, cy in (('TALK', '행정문의', TALK, 199 + PW / 2, 128), ('PICK', '과정추천', PICK, 230.5 + PW / 2, 117), ('VIEW', '길찾기·신고', VIEW, 262 + PW / 2, 128)):
    w_ = tw_mm(f'{lab}  {sub_}', 12, F_XB) + 7
    box(cx - w_ / 2, cy, w_, 7.5, fill=col, line=WHITE, lw=0.4, r=3.7, name=f'표지칩-{lab}-배경')
    text(cx - w_ / 2, cy, w_, 7.5, f'{lab}  {sub_}', size=12, font=F_XB, color=WHITE, align='c', anchor='m', check=False, name=f'표지칩-{lab}')
# 핵심 성과 5칸(A0 포스터 머리와 같은 순서·표현)
KP = [('TALK  범위 밖 질문 안내', '35/56건 → 56/56건'), ('TALK  질문당 AI 비용', '50.5% 절감'),
      ('PICK  추천 적합도(NDCG@5)', '47.9% → 74.4%'), ('TALK  외국어 정답률', f'{ML_B} → {ML_A}'), ('VIEW  현장 위험요인', '11건 발굴 → 11건 개선')]
kx, kw, kg = 12, (W - 24 - 4 * 3.5) / 5, 3.5
for i, (lab, val) in enumerate(KP):
    x = kx + i * (kw + kg)
    box(x, 145, kw, 31, fill=BD, r=2.5, name=f'성과{i+1}-배경')
    text(x + 4, 149, kw - 8, 6, lab, size=11, font=F_SEMI, color=PALE2, check=False, name=f'성과{i+1}-이름')
    text(x + 4, 157, kw - 8, 14, val, size=fit(val, kw - 8, 19, F_BLK, 12), font=F_BLK, color=WHITE if i != 1 else Y, anchor='m', check=False, name=f'성과{i+1}-값')
text(12, 180, W - 24, 5, '※ 성능 수치는 고정 평가 문항 기준이며, 위험요인 11건은 AI 성능평가와 별개인 연수원 현장 실적입니다.', size=10, color=PALE2, check=False, name='표지-주석')

# ═════════════ 2. 왜 W-SSUP인가 ═════════════
s = new_slide()
frame(2, [('왜 ', {}), ('W-SSUP', {'color': Y}), ('인가', {})], '연간 약 3만 명 연수생이 겪는 세 가지 불편에서 출발했습니다')
CW = (W - 24 - 12) / 3
COL = [('TALK', TALK, TALK_LT, '반복 행정문의 · 언어 장벽', '"수료 기준이 어떻게 되나요?"', 'screen_talk_mobile.png', 0.165,
        [('493', '건', '분석한 문의 이력'), ('6', '개 언어', '다국어 안내')]),
       ('PICK', PICK, PICK_LT, '223개 과정 중 맞는 과정 찾기', '"품질 역량을 키우고 싶어요"', 'screen_pick_mobile.png', 0.135,
        [('223', '개', '2026 연간과정에서 추천')]),
       ('VIEW', VIEW, VIEW_LT, '넓은 캠퍼스 길찾기 · 위험요인 신고', '"멀티탭이 너무 더러워요"', 'screen_view_report_mobile.png', 0.12,
        [('8', '곳', '건물 길찾기 · 사진 한 장 신고')])]
for i, (tag, col, lt, prob, q, scr, top, nums) in enumerate(COL):
    x, y = 12 + i * (CW + 6), 40
    wcard(x, y, CW, 128, f'{tag}-카드')
    cw_ = chip(x + 6, y + 6, tag, col, size=14, h=8.5, pad=3, name=f'{tag}-태그')
    text(x + 6 + cw_ + 3, y + 6, CW - cw_ - 15, 8.5, prob, size=fit(prob, CW - cw_ - 15, 15, F_XB, 12), font=F_XB, color=INK, anchor='m', check=False, name=f'{tag}-불편')
    box(x + 6, y + 18.5, CW - 12, 11, fill=lt, r=5.5, name=f'{tag}-질문-배경')
    text(x + 6, y + 18.5, CW - 12, 11, q, size=14, font=F_XB, color=col, align='c', anchor='m', check=False, name=f'{tag}-질문')
    box(x + 6, y + 33, CW - 12, 60, fill='#FFFFFF', line=LINE, lw=0.3, name=f'{tag}-화면-테두리')
    crop_pic(os.path.join(A, scr), x + 6.3, y + 33.3, CW - 12.6, 59.4, top=top, name=f'{tag}-화면')
    nx = x + 6
    for big, unit, lab in nums:
        wb_ = tw_mm(big, 34, F_BLK); wu = tw_mm(unit, 15, F_XB)
        text(nx, y + 96, wb_ + 1, 15, big, size=34, font=F_BLK, color=col, check=False, name=f'{tag}-숫자{big}')
        text(nx + wb_ + 0.8, y + 102.5, wu + 2, 7, unit, size=15, font=F_XB, color=col, check=False, name=f'{tag}-단위{big}')
        text(nx, y + 113, x + CW - 6 - nx, 6, lab, size=12, font=F_SEMI, color=SUB, check=False, name=f'{tag}-설명{big}')
        nx += max(wb_ + wu + 4, tw_mm(lab, 12, F_SEMI)) + 10
takeaway(172, [('연수생의 불편이 ', {}), ('기능', {'color': B}), ('이 됐다', {})])

# ═════════════ 3. 어떻게 구현했는가 ═════════════
s = new_slide()
frame(3, [('어떻게 ', {'color': Y}), ('구현했는가', {})], '실제 질문 하나가 지나가는 길로 보는 TALK · PICK · VIEW 핵심 설계')
COL3 = [('TALK', TALK, TALK_LT, '지어내지 않는 질의응답', '"수료 기준이 어떻게 되나요?"',
         [('유형 분류', '11개 분야 중 질문 분야 판단'), ('필요한 지식만 선별', '근거 있으면 바로 답변 + 출처'),
          ('근거 부족할 때만 재확인', '전체 지식으로 한 번만'), ('없으면 문의처 안내', '지어내지 않음')], ['비용 절감 · 빠른 응답', '지어내지 않음']),
        ('PICK', PICK, PICK_LT, '근거를 공개하는 추천', '"품질 역량을 키우고 싶어요"',
         [('자연어 요청', '원하는 것을 말로 입력'), ('조건 추출', 'AI가 업종·직무 추출'),
          ('세 점수 합산', '가중 합산으로 순위 결정'), ('추천 근거 공개', '점수 구성을 화면에 표시')], None),
        ('VIEW', VIEW, VIEW_LT, '사람이 확인하는 신고', '"멀티탭이 너무 더러워요"',
         [('길찾기', '건물 8곳 고정 경로, 6개 언어'), ('사진 한 장', '불편한 곳을 찍어 신고'),
          ('AI 유형 분류', '멀티모달 AI가 자동 분류'), ('확인·수정 후 접수', '최종 판단은 사람이')], ['AI가 틀려도', '사람이 바로 고칠 수 있게'])]
for i, (tag, col, lt, ttl, q, steps, why) in enumerate(COL3):
    x, y = 12 + i * (CW + 6), 40
    wcard(x, y, CW, 116, f'{tag}-카드')
    cw_ = chip(x + 6, y + 6, tag, col, size=14, h=8.5, pad=3, name=f'{tag}-태그')
    text(x + 6 + cw_ + 3, y + 6, CW - cw_ - 15, 8.5, ttl, size=16, font=F_XB, color=INK, anchor='m', check=False, name=f'{tag}-제목')
    box(x + 6, y + 18.5, CW - 12, 10, fill=lt, r=5, name=f'{tag}-질문-배경')
    text(x + 6, y + 18.5, CW - 12, 10, q, size=13, font=F_XB, color=col, align='c', anchor='m', check=False, name=f'{tag}-질문')
    for k, (st, de) in enumerate(steps):
        yy = y + 33 + k * 13.5
        shape(MSO_SHAPE.OVAL, x + 7, yy + 1, 7, 7, col, name=f'{tag}-단계{k+1}-원')
        text(x + 7, yy + 1, 7, 7, str(k + 1), size=12, font=F_XB, color=WHITE, align='c', anchor='m', check=False, name=f'{tag}-단계{k+1}-번호')
        text(x + 17, yy - 0.3, CW - 23, 6.5, st, size=14.5, font=F_XB, color=INK, check=False, name=f'{tag}-단계{k+1}')
        text(x + 17, yy + 5.8, CW - 23, 5.5, de, size=11.5, font=F_SEMI, color=SUB, name=f'{tag}-단계{k+1}-설명')
        if k < 3: box(x + 17, yy + 12.4, CW - 23, 0.25, fill=LINE, name=f'{tag}-단계{k+1}-선')
    yb = y + 90
    box(x + 6, yb, CW - 12, 20, fill='#F4F6F9', r=2, name=f'{tag}-하단-배경')
    if why:
        text(x + 10, yb, 18, 20, ['설계', '이유'], size=13, font=F_XB, color=col, anchor='m', ls=1.15, check=False, name=f'{tag}-설계이유-라벨')
        text(x + 30, yb, CW - 40, 20, why, size=14, font=F_XB, color=INK, anchor='m', ls=1.2, check=False, name=f'{tag}-설계이유')
    else:
        bx, bw_ = x + 11, CW - 22
        for (lab, wt, c_) in (('태그', 0.3, '#9AA3B2'), ('이력', 0.2, '#5B6472'), ('텍스트', 0.5, PICK)):
            box(bx, yb + 3.5, bw_ * wt - 0.4, 5.5, fill=c_, name=f'PICK-가중치-{lab}'); bx += bw_ * wt
        text(x + 11, yb + 11, CW - 22, 7, [[('태그 0.3', {'color': '#7B8494'}), (' + 이력 0.2', {'color': '#4B5563'}), (' + 텍스트 0.5', {'color': PICK})]],
             size=14, font=F_XB, align='c', check=False, name='PICK-가중치')
ya = 161
box(12, ya, W - 24, 12, fill=WHITE, line=LINE, lw=0.3, r=2.5, name='아키텍처-배경')
text(18, ya, 30, 12, '전체 아키텍처', size=13, font=F_XB, color=INK, anchor='m', check=False, name='아키텍처-라벨')
ax = 52
for k, (lab, f_, c_) in enumerate((('사용자', '#EEF1F5', INK), ('Vercel Edge Functions', '#EEF1F5', INK), ('Claude Haiku 4.5 · Upstash Redis · BM25', '#2B2F36', WHITE))):
    w_ = tw_mm(lab, 13, F_XB) + 12
    box(ax, ya + 2, w_, 8, fill=f_, r=1.5, name=f'아키텍처{k+1}-배경')
    text(ax, ya + 2, w_, 8, lab, size=13, font=F_XB, color=c_, align='c', anchor='m', check=False, name=f'아키텍처{k+1}')
    ax += w_
    if k < 2:
        text(ax, ya + 2, 9, 8, '»', size=16, font=F_XB, color=SUB, align='c', anchor='m', check=False, name=f'아키텍처화살표{k+1}'); ax += 9
text(W - 12 - 45, ya, 39, 12, '세부 API는 부록', size=11, font=F_SEMI, color=SUB, align='r', anchor='m', check=False, name='아키텍처-부록')

# ═════════════ 4. 측정하고, 발견하고, 개선하다 ═════════════
s = new_slide()
frame(4, [('측정하고, 발견하고, ', {}), ('개선하다', {'color': Y})], '부작용까지 측정해서 고쳤습니다 · 세부 통계는 A0 포스터')
LX, LY, LW, LH = 12, 40, 150, 95
wcard(LX, LY, LW, LH, '비용-카드')
chip(LX + 6, LY + 6, 'TALK', TALK, size=13, h=8, pad=3, name='비용-태그')
text(LX + 25, LY + 6, 100, 8, '질문당 AI 비용', size=16, font=F_XB, color=INK, anchor='m', check=False, name='비용-제목')
nw = tw_mm('−50.5', 72, F_BLK)
text(LX + 5, LY + 15, nw + 2, 32, '−50.5', size=72, font=F_BLK, color=B, check=False, name='비용-큰숫자')
text(LX + 6 + nw, LY + 26.5, 20, 18, '%', size=36, font=F_BLK, color=B, check=False, name='비용-퍼센트')
text(LX + 6 + nw + 18, LY + 26, LW - nw - 30, 18, ['초기 버전(A)', '→ 운영 방식(D)'], size=12.5, font=F_SEMI, color=SUB, ls=1.25, check=False, name='비용-비교')
# 막대그래프(1천 질문 기준 비용) — 편집 가능한 도형
ca, cd = T['A']['cost'], T['D']['cost']
bx0, bwmax = LX + 40, LW - 66
for k, (lab, v, c_) in enumerate((('초기 버전(A)', ca, '#B8C0CC'), ('운영 방식(D)', cd, B))):
    yy = LY + 52 + k * 12
    text(LX + 6, yy, 33, 9, lab, size=12.5, font=F_XB, color=INK, anchor='m', check=False, name=f'비용막대{k+1}-이름')
    box(bx0, yy + 0.8, bwmax * v / ca, 7.4, fill=c_, r=1, name=f'비용막대{k+1}')
    text(bx0 + bwmax * v / ca + 2, yy, 24, 9, f'${v:.2f}', size=14, font=F_BLK, color=c_ if k else SUB, anchor='m', check=False, name=f'비용막대{k+1}-값')
text(LX + 6, LY + 78, LW - 12, 12, [[('1천 질문 기준 비용 · 정확도 ', {}), (f'{T["A"]["acc"]:.1f}% → {T["D"]["acc"]:.1f}%', {'font': F_XB, 'color': INK}), (' 그대로 유지', {})]],
     size=13, font=F_SEMI, color=SUB, anchor='m', check=False, name='비용-정확도')
# 오른쪽 성과 3칸
RX, RW = 168, W - 12 - 168
RC = [('TALK', TALK, '범위 밖 질문 안내', '35/56건', '56/56건', '범위 밖 28문항 × 2회 · 초기 버전 → 운영 방식', None),
      ('PICK', PICK, '추천 적합도(NDCG@5)', f'{nd["R1"]:.1f}%', f'{nd["R3"]:.1f}%', '선행연구 태그(R1) → 하이브리드(R3) · 가상 학습자 30명', f'+{nd["R3"]-nd["R1"]:.1f}%p 유의'),
      ('TALK', TALK, '외국어 정답률', ML_B, ML_A, '외국어 오답 수정 전 → 후 · 고정 24문항, 15회 반복', None)]
for k, (tag, col, ttl, bef, aft, cap, badge) in enumerate(RC):
    y = 40 + k * 32.5
    wcard(RX, y, RW, 29.5, f'성과{k+1}-카드')
    cw_ = chip(RX + 5, y + 4.5, tag, col, size=12, h=7, pad=2.5, name=f'성과{k+1}-태그')
    text(RX + 5 + cw_ + 2.5, y + 4.5, 80, 7, ttl, size=14.5, font=F_XB, color=INK, anchor='m', check=False, name=f'성과{k+1}-제목')
    text(RX + 5, y + 21, RW - 10, 6, cap, size=11, font=F_SEMI, color=SUB, check=False, name=f'성과{k+1}-설명')
    pw = tw_mm(bef, 17, F_XB) + 11 + tw_mm(aft, 27, F_BLK)
    big_pair(RX + RW - 6 - pw - 1, y + 4.5, bef, aft, col, size_b=17, size_a=27, name=f'성과{k+1}')
    if badge:
        bw2 = tw_mm(badge, 11, F_XB) + 5
        box(RX + 5, y + 13.2, bw2, 6, fill=PICK_LT, r=3, name=f'성과{k+1}-유의-배경')
        text(RX + 5, y + 13.2, bw2, 6, badge, size=11, font=F_XB, color=PICK, align='c', anchor='m', check=False, name=f'성과{k+1}-유의')
# 측정 → 발견 → 개선
SY = 140
STP = [('측정', B), ('발견', '#E0245E'), ('개선', VIEW)]
SW = (W - 24 - 2 * 9) / 3
for k, (lab, col) in enumerate(STP):
    x = 12 + k * (SW + 9)
    wcard(x, SY, SW, 21, f'흐름{k+1}-카드')
    box(x, SY, 19, 21, fill=col, name=f'흐름{k+1}-라벨배경')
    text(x, SY, 19, 21, lab, size=14, font=F_XB, color=WHITE, align='c', anchor='m', check=False, name=f'흐름{k+1}-라벨')
    pre = ['필요한 지식만 선별해', '그러나', '조건부 재확인으로'][k]
    main = ['비용 −69.1%', '잘못된 거절 10.9%로 증가', '거절 4.3% · 정확도 +5.9%p(유의)'][k]
    text(x + 23, SY + 2.5, SW - 26, 16, [[(pre, {'size': 11.5, 'font': F_SEMI, 'color': SUB})], [(main, {})]], size=fit(main, SW - 26, 14.5, F_XB, 11), font=F_XB, color=INK, anchor='m', ls=1.2, check=False, name=f'흐름{k+1}-내용')
    if k < 2: text(x + SW, SY, 9, 21, '›', size=22, font=F_XB, color=SUB, align='c', anchor='m', check=False, name=f'흐름화살표{k+1}')
text(12, 164, W - 24, 5.5, '* 추천 효과의 핵심은 텍스트 요소(제거 시 −13.8%p, 통계적으로 유의)', size=11, font=F_SEMI, color=SUB, check=False, name='각주')
takeaway(172, [('비용은 ', {}), ('절반', {'color': B}), (', 정확도는 ', {}), ('유지', {'color': B})])

# ═════════════ 5. 실제 작동하는 W-SSUP ═════════════
s = new_slide()
frame(5, [('실제 작동하는 ', {'color': Y}), ('W-SSUP', {})], '지금 배포되어 있는 휴대폰 화면입니다')
PH5 = 86; PW5 = PH5 * 1170 / 1585; G5 = 6.2
SCR5 = [('TALK', '답변 · 출처', TALK, 'screen_talk_mobile_crop.png'), ('PICK', '추천 근거', PICK, 'screen_pick_mobile_crop.png'),
        ('VIEW', '지도 길찾기', VIEW, 'screen_view_mobile_crop.png'), ('VIEW', '사진 불편신고', VIEW, 'screen_view_report_mobile_crop.png')]
for k, (tag, lab, col, fn) in enumerate(SCR5):
    x = 13.2 + k * (PW5 + G5)
    cw_ = chip(x - 1.2, 38.5, tag, col, size=12.5, h=7.5, pad=2.5, name=f'화면{k+1}-태그')
    text(x - 1.2 + cw_ + 2, 38.5, PW5 - cw_, 7.5, lab, size=14, font=F_XB, color=INK, anchor='m', check=False, name=f'화면{k+1}-이름')
    phone(fn, x, 49.5, PH5, f'화면{k+1}')
QX = 13.2 + 4 * (PW5 + G5) - 1.2
QW = W - 12 - QX
wcard(QX, 38.5, QW, 98.5, 'QR-카드')
text(QX, 43, QW, 6, 'LIVE 시연', size=12, font=F_XB, color=B, align='c', check=False, name='QR-라벨')
text(QX, 50, QW, 15, ['지금 바로', '시연합니다'], size=16, font=F_XB, color=INK, align='c', ls=1.15, check=False, name='QR-제목')
qs = min(QW - 10, 34)
SH.add_picture(os.path.join(A, 'qr_w-ssup.png'), Mm(QX + (QW - qs) / 2), Mm(69), Mm(qs), Mm(qs)).name = 'QR'
text(QX, 69 + qs + 2, QW, 6, '휴대폰으로 써보기', size=12, font=F_SEMI, color=SUB, align='c', check=False, name='QR-안내')
text(QX, 69 + qs + 9, QW, 6, 'w-ssup-gpt54.vercel.app', size=fit('w-ssup-gpt54.vercel.app', QW - 4, 11, F_SEMI, 8), font=F_SEMI, color=B, align='c', check=False, name='QR-주소')
VY = 142
box(12, VY, W - 24, 24, fill=WHITE, line=LINE, lw=0.3, r=3, name='검증-배경')
chip(18, VY + 8, '검증', B, size=13, h=8, pad=3, name='검증-라벨')
VV = [('98', '/98', '자동 회귀 테스트', INK), ('30', '/31', 'VIEW 기능 검증', VIEW), ('60', '/60', '휴대폰 화면 점검', INK)]
vx, vw = 42, (W - 12 - 42) / 3
for k, (a_, b_, lab, col) in enumerate(VV):
    x = vx + k * vw
    wa = tw_mm(a_, 40, F_BLK); wb_ = tw_mm(b_, 20, F_XB)
    text(x, VY + 1.5, wa + 1, 21, a_, size=40, font=F_BLK, color=col, anchor='m', check=False, name=f'검증{k+1}-값')
    text(x + wa + 0.5, VY + 5, wb_ + 2, 17, b_, size=20, font=F_XB, color=col, anchor='m', check=False, name=f'검증{k+1}-분모')
    text(x + wa + wb_ + 4, VY + 5, vw - wa - wb_ - 6, 17, lab, size=14.5, font=F_XB, color=INK, anchor='m', check=False, name=f'검증{k+1}-이름')
takeaway(172, [('지금 ', {}), ('진짜 돌아간다', {'color': B})])

# ═════════════ 6. 연구실을 넘어 실제 현장으로 ═════════════
s = new_slide()
frame(6, [('연구실을 넘어 ', {}), ('실제 현장으로', {'color': Y})], '현장 성과는 AI 성능평가와 별개인 연수원 운영 실적입니다', footer=False)
wcard(12, 39, W - 24, 62, '현장1-카드')
for k, (fn, lab) in enumerate((('field-plug-before.png', '개선 전'), ('field-plug-after.png', '개선 후'))):
    x = 17 + k * 58
    picture(os.path.join(A, fn), x, 44, 55, 52, name=f'현장1-{lab}')
    w_ = tw_mm(lab, 11, F_XB) + 5
    box(x + 2.5, 46.5, w_, 6.5, fill='#2B2F36', r=3.2, name=f'현장1-{lab}-배경')
    text(x + 2.5, 46.5, w_, 6.5, lab, size=11, font=F_XB, color=WHITE, align='c', anchor='m', check=False, name=f'현장1-{lab}-글')
cx0 = 142
cw_ = chip(cx0, 45, '① 현장 안전관리', B, size=13, h=8, pad=3, name='현장1-태그')
text(cx0, 56, 120, 7, '위험요인', size=16, font=F_XB, color=INK, check=False, name='현장1-라벨')
text(cx0, 63, 185, 22, [[('11', {'size': 54, 'font': F_BLK, 'color': INK}), ('건 발굴', {'size': 20}), ('   →   ', {'size': 22, 'color': '#9AA3B2'}),
                         ('11', {'size': 54, 'font': F_BLK, 'color': B}), ('건 개선', {'size': 20, 'color': B})]], size=20, font=F_XB, color=INK, anchor='m', check=False, name='현장1-숫자')
text(cx0, 87, 182, 8, [[('「위험신고119」 공식 채택', {'color': B}), (' · W-SSUP 연계 위험신고 캠페인 성과', {'color': SUB, 'font': F_SEMI})]], size=14, font=F_XB, anchor='m', check=False, name='현장1-설명')
CW6 = (W - 24 - 6) / 2
for k, (fn, tag, ttl, cap) in enumerate((('field-robot.png', '② 피지컬 AI', '안내로봇에 서비스 설계 모델 적용', '제조AI 교육센터 · 로봇 개발·직접 연동은 아님'),
                                         ('field-training.jpg', '③ AI 인력양성', '6회 운영 · 56명 수료', 'AI 업무자동화 연수에 개발 사례 활용 · 과정 전체 실적'))):
    x = 12 + k * (CW6 + 6)
    wcard(x, 105, CW6, 36, f'현장{k+2}-카드')
    picture(os.path.join(A, fn), x + 4, 109, 48, 28, name=f'현장{k+2}-사진')
    chip(x + 57, 109.5, tag, B, size=12, h=7, pad=2.5, name=f'현장{k+2}-태그')
    text(x + 57, 118.5, CW6 - 61, 8, ttl, size=fit(ttl, CW6 - 61, 17, F_XB, 13), font=F_XB, color=INK, anchor='m', check=False, name=f'현장{k+2}-제목')
    text(x + 57, 127.5, CW6 - 61, 8, cap, size=11.5, font=F_SEMI, color=SUB, name=f'현장{k+2}-설명')
text(12, 145, W - 24, 15, [[('AI를 활용하기 위해 문제를 찾은 것이 아니라,', {'color': SUB, 'font': F_SEMI})],
                          [('실제 현장의 문제를 해결하기 위해 ', {}), ('AI를 활용했습니다', {'color': B})]], size=16, font=F_XB, color=INK, ls=1.2, check=False, name='결론문장')
box(0, 163, W, H - 163, fill=B, name='마무리띠')
shape(MSO_SHAPE.OVAL, W - 95, 150, 140, 70, B2, name='마무리띠-장식')
text(18, 166, 250, 12, [[('연수원 현장의 문제를 연구로 풀었습니다. ', {'color': WHITE}), ('이것이 W-SSUP의 AX입니다.', {'color': Y})]], size=19, font=F_XB, anchor='m', check=False, name='마무리문장')
text(18, 180, 200, 5, 'W-SSUP   생성형 AI 기반 교육·연수 통합지원 서비스', size=10, color=PALE2, check=False, name='바닥글')
qs6 = 19
box(W - 12 - qs6 - 2, 166, qs6 + 2, qs6 + 2, fill=WHITE, r=1.5, name='QR6-배경')
SH.add_picture(os.path.join(A, 'qr_w-ssup.png'), Mm(W - 12 - qs6 - 1), Mm(167), Mm(qs6), Mm(qs6)).name = 'QR6'
text(W - 12 - qs6 - 40, 166, 35, 10, ['지금', '써보기'], size=12, font=F_XB, color=WHITE, align='r', anchor='m', ls=1.1, check=False, name='QR6-안내')
text(W - 12 - 120, 180, 83, 5, '2026 WE·AX Project     6 / 6', size=10, color=PALE2, align='r', check=False, name='쪽번호')

# ═════════════ 7. 부록 · 상세 시스템 아키텍처 ═════════════
s = new_slide()
frame(7, [('부록 · ', {'color': Y}), ('상세 시스템 아키텍처', {})], '질의응답용 · 실제 배포 버전 기준')
AC = [('01', '사용자 브라우저', 'PC · 휴대폰 · 6개 언어', TALK_LT, B,
       [('index.html 정적 웹앱', 'TALK · PICK · VIEW 화면 · 지도 길찾기', None), ('브라우저 안 추천 계산', 'R1·R2·R3(BM25) · 과정 223개 · AI 호출 없음', PICK_LT),
        ('관리자 대시보드', 'admin.html · 미해결 질문 · 신고 상태', None)]),
      ('02', 'Vercel Edge Functions', '서버 API (api/)', TALK_LT, B,
       [('/api/chat', 'TALK 답변 · 사진 유형 분류 · 지식 11개 분야', TALK_LT), ('/api/extract', '자연어 요청 → 업종·직무 조건', PICK_LT),
        ('/api/report · feedback · track', '신고 접수 · 답변 평가 · 이용 기록', None)]),
      ('03', 'AI · 데이터', '서버에서만 호출', TALK_LT, B,
       [('Claude Haiku 4.5', '분류 · 답변 · Vision · 조건 추출', 'DARK'), ('Upstash Redis', '통계 · 피드백 · 미해결 질문 · 신고', None),
        ('기상청 API · Resend 메일', '날씨 질문 · 신고 담당자 발송', None)])]
AW, AG = 92, (W - 24 - 3 * 92) / 2
for k, (no, ttl, sub_, lt, col, items) in enumerate(AC):
    x, y = 12 + k * (AW + AG), 39
    wcard(x, y, AW, 104, f'구성{no}-카드')
    chip(x + 5, y + 5, no, col, size=13, h=8, pad=2.5, name=f'구성{no}-번호')
    text(x + 17, y + 5, AW - 20, 8, ttl, size=15.5, font=F_XB, color=INK, anchor='m', check=False, name=f'구성{no}-제목')
    text(x + 5, y + 14.5, AW - 10, 6, sub_, size=11.5, font=F_SEMI, color=SUB, check=False, name=f'구성{no}-부제')
    for j, (a_, b_, f_) in enumerate(items):
        yy = y + 23 + j * 26.5
        fill = '#2B2F36' if f_ == 'DARK' else (f_ or '#F4F6F9')
        box(x + 5, yy, AW - 10, 23, fill=fill, r=2, name=f'구성{no}-{j+1}-배경')
        text(x + 9, yy + 3, AW - 18, 7, a_, size=fit(a_, AW - 18, 14, F_XB, 11), font=F_XB, color=WHITE if f_ == 'DARK' else INK, check=False, name=f'구성{no}-{j+1}')
        text(x + 9, yy + 11.5, AW - 18, 10, b_, size=11, font=F_SEMI, color=PALE2 if f_ == 'DARK' else SUB, ls=1.15, name=f'구성{no}-{j+1}-설명')
    if k < 2:
        xa = x + AW
        text(xa, 80, AG, 12, ['HTTPS', 'SSE'] if k == 0 else ['API 키', '서버 보관'], size=10.5, font=F_XB, color=SUB, align='c', ls=1.1, check=False, name=f'연결{k+1}-설명')
        arrow(xa + 2, 95, xa + AG - 2, 95, color=B, lw=0.8, name=f'연결{k+1}')
SY7 = 148
box(12, SY7, W - 24, 13, fill=WHITE, line=LINE, lw=0.3, r=2.5, name='안전장치-배경')
text(17, SY7, 24, 13, '안전장치', size=13, font=F_XB, color=INK, anchor='m', check=False, name='안전장치-라벨')
SAFE = ['개인정보 마스킹(_pii)', 'API 키는 서버 환경변수에만', '출처 확인 · IP별 요청 제한', '관리자 서명 토큰 인증', '근거 없으면 지어내지 않고 안내']
sz = 11.5
while sum(tw_mm(t, sz, F_SEMI) + 6 for t in SAFE) + 4 * 2.5 > W - 24 - 40 and sz > 9: sz -= 0.5
sx = 44
for k, t in enumerate(SAFE):
    w_ = tw_mm(t, sz, F_SEMI) + 6
    box(sx, SY7 + 3, w_, 7, fill='#F4F6F9', line=LINE, lw=0.25, r=3.5, name=f'안전장치{k+1}-배경')
    text(sx, SY7 + 3, w_, 7, t, size=sz, font=F_SEMI, color=INK, align='c', anchor='m', check=False, name=f'안전장치{k+1}')
    sx += w_ + 2.5
takeaway(168, [('API 키는 서버에만', {'color': B}), (' · AI·데이터는 자체 서버 API로만 호출 · 추천 계산은 브라우저 안에서', {})])

prs.save(OUT)
print('saved', OUT, 'slides', len(prs.slides))
for w_ in WARN: print('⚠', w_)
