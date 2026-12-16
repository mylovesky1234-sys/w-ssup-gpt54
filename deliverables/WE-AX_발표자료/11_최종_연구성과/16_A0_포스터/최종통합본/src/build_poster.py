# -*- coding: utf-8 -*-
"""W-SSUP A0 연구성과 포스터(최종 통합본) — 편집 가능한 PPTX 생성기.

- 모든 요소는 PowerPoint 기본 도형·텍스트 상자로 만든다(그래프 포함) → 디자이너가 직접 수정 가능.
- 실험 수치는 08_발표용_그래프/*.csv 원자료에서 읽는다(손으로 옮겨 적지 않음).
- 실행: python3 build_poster.py  → ../W-SSUP_A0_최종통합본.pptx
"""
import csv, os, sys
from pptx import Presentation
from pptx.util import Mm, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree
from PIL import ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                      # 최종통합본/
G = os.path.join(ROOT, '..', '..', '08_발표용_그래프')
A = os.path.join(ROOT, 'assets')
OUT = os.path.join(ROOT, 'W-SSUP_A0_최종통합본.pptx')
FONTDIR = os.environ.get('PRETENDARD_DIR', os.path.expanduser('~/.fonts'))

# ───────────────────────── 색상 · 글꼴 ─────────────────────────
def C(h): return RGBColor.from_string(h.lstrip('#'))
NAVY, INK, SUB, LINE, BG = '#14214A', '#1B2233', '#4A5368', '#DDE2EE', '#F3F5FA'
TALK, PICK, VIEW, GOLD, RED, GREY = '#2F6BFF', '#8B3DFF', '#12A150', '#FFC94A', '#E0245E', '#AEB6C8'
TALK_LT, PICK_LT, VIEW_LT, GOLD_LT, RED_LT = '#EAF0FF', '#F3EBFF', '#E6F7EE', '#FFF6DC', '#FDE8EF'
WHITE = '#FFFFFF'
F_REG, F_SEMI, F_BOLD, F_XB, F_BLK = 'Pretendard', 'Pretendard SemiBold', 'Pretendard', 'Pretendard ExtraBold', 'Pretendard Black'
FONTFILE = {('Pretendard', False): 'Pretendard-Regular.otf', ('Pretendard', True): 'Pretendard-Bold.otf',
            ('Pretendard SemiBold', False): 'Pretendard-SemiBold.otf', ('Pretendard ExtraBold', False): 'Pretendard-ExtraBold.otf',
            ('Pretendard Black', False): 'Pretendard-Black.otf'}
_fc = {}
def tw_mm(text, size, font=F_REG, bold=False):
    """글자 폭(mm) 추정 — 넘침 검사용."""
    key = (font, bold if font == 'Pretendard' else False)
    if key not in _fc:
        _fc[key] = ImageFont.truetype(os.path.join(FONTDIR, FONTFILE[key]), 200)
    return _fc[key].getlength(text) / 200 * size * 25.4 / 72

# ───────────────────────── 기본 도형 도우미 ─────────────────────────
prs = Presentation()
prs.slide_width, prs.slide_height = Mm(841), Mm(1189)
slide = prs.slides.add_slide(prs.slide_layouts[6])
SH = slide.shapes
WARN = []

def _name(shape, name):
    if name: shape.name = name
    return shape

def box(x, y, w, h, fill=None, line=None, lw=0.6, r=0, name=None, dash=False, shapes=None):
    shapes = shapes or SH
    kind = MSO_SHAPE.ROUNDED_RECTANGLE if r else MSO_SHAPE.RECTANGLE
    s = shapes.add_shape(kind, Mm(x), Mm(y), Mm(w), Mm(h))
    if r: s.adjustments[0] = min(0.5, r / min(w, h))
    if fill: s.fill.solid(); s.fill.fore_color.rgb = C(fill)
    else: s.fill.background()
    if line:
        s.line.color.rgb = C(line); s.line.width = Mm(lw)
        if dash:
            from pptx.enum.dml import MSO_LINE
            s.line.dash_style = MSO_LINE.DASH
    else: s.line.fill.background()
    s.shadow.inherit = False
    s.text_frame.text = ''
    return _name(s, name)

def shape(kind, x, y, w, h, fill, name=None, rot=0):
    s = SH.add_shape(kind, Mm(x), Mm(y), Mm(w), Mm(h))
    s.fill.solid(); s.fill.fore_color.rgb = C(fill); s.line.fill.background(); s.shadow.inherit = False
    if rot: s.rotation = rot
    return _name(s, name)

def text(x, y, w, h, paras, size=24, color=INK, font=F_REG, bold=False, align='l', anchor='t',
         ls=1.12, name=None, check=True, space_after=0):
    """paras: str | list[str | list[(text, opts)]]  opts: size,color,font,bold"""
    tb = SH.add_textbox(Mm(x), Mm(y), Mm(w), Mm(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = {'t': MSO_ANCHOR.TOP, 'm': MSO_ANCHOR.MIDDLE, 'b': MSO_ANCHOR.BOTTOM}[anchor]
    bodyPr = tf._txBody.find(qn('a:bodyPr'))
    for a in list(bodyPr): bodyPr.remove(a)
    etree.SubElement(bodyPr, qn('a:noAutofit'))
    if isinstance(paras, str): paras = [paras]
    total_h = 0
    for i, p in enumerate(paras):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = {'l': PP_ALIGN.LEFT, 'c': PP_ALIGN.CENTER, 'r': PP_ALIGN.RIGHT}[align]
        para.line_spacing = ls
        if space_after: para.space_after = Pt(space_after)
        runs = [(p, {})] if isinstance(p, str) else p
        maxsz, linetext = 0, ''
        for t, o in runs:
            r = para.add_run(); r.text = t
            f = r.font; sz = o.get('size', size); f.size = Pt(sz)
            fn = o.get('font', font); f.name = fn; f.bold = o.get('bold', bold)
            rPr = r._r.get_or_add_rPr()
            for tag in ('a:latin', 'a:ea', 'a:cs'):
                el = rPr.find(qn(tag))
                if el is None: el = etree.SubElement(rPr, qn(tag))
                el.set('typeface', fn)
            f.color.rgb = C(o.get('color', color))
            maxsz = max(maxsz, sz)
        # 넘침 검사(단어 단위 줄바꿈 추정)
        if check:
            width = sum(tw_mm(t, o.get('size', size), o.get('font', font), o.get('bold', bold)) for t, o in runs)
            lines = 1
            if width > w * 0.985:
                # 단어 단위로 다시 계산
                words, cur, lines = [], 0.0, 1
                for t, o in runs:
                    for wd in t.replace('\n', ' ').split(' '):
                        words.append((wd + ' ', o))
                for wd, o in words:
                    ww = tw_mm(wd, o.get('size', size), o.get('font', font), o.get('bold', bold))
                    if cur + ww > w * 0.985 and cur > 0: lines += 1; cur = ww
                    else: cur += ww
            total_h += lines * maxsz * 0.3528 * ls * 1.2 + space_after * 0.3528
    if check and total_h > h + 0.5:
        WARN.append(f'넘침 가능: "{name or str(paras)[:40]}" 필요 {total_h:.1f}mm > 상자 {h:.1f}mm')
    return _name(tb, name)

def arrow(x1, y1, x2, y2, color=SUB, lw=0.9, name=None, head=True):
    c = SH.add_connector(MSO_CONNECTOR.STRAIGHT, Mm(x1), Mm(y1), Mm(x2), Mm(y2))
    c.line.color.rgb = C(color); c.line.width = Mm(lw)
    if head:
        ln = c.line._get_or_add_ln()
        te = etree.SubElement(ln, qn('a:tailEnd')); te.set('type', 'triangle'); te.set('w', 'med'); te.set('len', 'med')
    return _name(c, name)

def picture(path, x, y, w, h, name=None, align='c'):
    """상자를 꽉 채우도록 가운데 기준 자르기."""
    from PIL import Image
    iw, ih = Image.open(path).size
    p = SH.add_picture(path, Mm(x), Mm(y), Mm(w), Mm(h))
    ar_box, ar_img = w / h, iw / ih
    if ar_img > ar_box:      # 이미지가 더 넓음 → 좌우 자르기
        cut = (1 - ar_box / ar_img); p.crop_left = cut / 2; p.crop_right = cut / 2
    else:
        cut = (1 - ar_img / ar_box)
        if align == 't': p.crop_bottom = cut
        else: p.crop_top = cut / 2; p.crop_bottom = cut / 2
    dpi = iw / (w / 25.4 * (1 - (p.crop_left + p.crop_right)) if False else w / 25.4)
    return _name(p, name), round(iw * (1 - p.crop_left - p.crop_right) / (w / 25.4))

def chip(x, y, label, fill, size=20, color=WHITE, h=None, pad=2.4, name=None, font=F_XB):
    w = tw_mm(label, size, font) + pad * 2
    h = h or size * 0.3528 * 1.55
    box(x, y, w, h, fill=fill, r=1.6, name=(name or 'chip') + '-bg')
    text(x, y, w, h, label, size=size, color=color, font=font, align='c', anchor='m', check=False, name=(name or 'chip') + '-text')
    return w

# ───────────────────────── 원자료 읽기 ─────────────────────────
def rcsv(fn):
    with open(os.path.join(G, fn), encoding='utf-8-sig') as f: return list(csv.DictReader(f))
g1 = {r['config']: r for r in rcsv('G1_TALK_ABCD_정확도.csv')}
g2 = {r['config']: r for r in rcsv('G2_TALK_비용_응답시간.csv')}
g3 = {r['step']: r for r in rcsv('G3_TALK_재확인_기여도.csv')}
g4 = {r['method']: r for r in rcsv('G4_PICK_방식비교.csv') if r['mode'] == 'engine'}
g5 = {r['condition']: r for r in rcsv('G5_R3_구성요소제거.csv')}
s1 = {r['lang']: r for r in rcsv('S1_6개언어_병렬비교.csv')}
s3 = rcsv('S3_VIEW_회귀.csv')
pct = lambda v, d=1: f'{float(v) * 100:.{d}f}'
TALK_ROWS = []
for k in 'ABCD':
    TALK_ROWS.append(dict(k=k, acc=float(g1[k]['accuracy']) * 100, oos=float(g1[k]['refuse_ok']) * 100,
                          fr=float(g1[k]['false_refusal']) * 100, cost=float(g2[k]['avg_cost_usd']) * 1000,
                          ms=float(g2[k]['avg_ms']) / 1000))
cost_cut_AD = (1 - TALK_ROWS[3]['cost'] / TALK_ROWS[0]['cost']) * 100
cost_cut_AC = (1 - TALK_ROWS[2]['cost'] / TALK_ROWS[0]['cost']) * 100
cd = g3['재확인 효과(D−C)']; ad = g3['전체 효과(D−A)']
view_pass = sum(int(r['pass']) for r in s3 if r['group'] == 'VIEW'); view_tot = sum(int(r['total']) for r in s3 if r['group'] == 'VIEW')
reg_pass = sum(int(r['pass']) for r in s3 if r['group'] == '회귀'); reg_tot = sum(int(r['total']) for r in s3 if r['group'] == '회귀')
assert (view_pass, view_tot, reg_pass, reg_tot) == (30, 31, 98, 98), (view_pass, view_tot, reg_pass, reg_tot)
assert f'{cost_cut_AD:.1f}' == '50.5'

# ───────────────────────── 레이아웃 상수 ─────────────────────────
W, H, M = 841, 1189, 26
CW = W - 2 * M
box(0, 0, W, H, fill=BG, name='배경')

# ═════════════════════════ 머리글 ═════════════════════════
HH = 128
box(0, 0, W, HH, fill=NAVY, name='머리글-배경')
for i, col in enumerate((TALK, PICK, VIEW)):
    box(W / 3 * i, HH - 2.6, W / 3, 2.6, fill=col, name=f'머리글-색띠-{i}')
text(M, 9, 560, 10, [[('2026 WE-AX CHALLENGE  연구성과 포스터', {'font': F_XB, 'color': GOLD}),
                       ('   |   인하대학교 공학대학원 인공지능융합전공', {'color': '#C9D2EE'})]], size=22, name='머리글-행사·소속')
text(M, 21, 655, 62, ['생성형 AI 기반 교육·연수 통합지원 서비스',
                      [('「W-SSUP」', {'color': GOLD}), (' 개발 — 측정 기반 고도화', {})]],
     size=74, font=F_XB, color=WHITE, ls=1.0, name='머리글-연구제목')
box(M, 86, 655, 19, fill='#22305E', r=2, name='머리글-핵심메시지-배경')
box(M, 86, 2.2, 19, fill=GOLD, name='머리글-핵심메시지-선')
text(M + 7, 86, 645, 19, [[('고객의 목소리에서 시작된 AX', {'color': GOLD}), (', 측정하며 고친 현장 AI', {'color': WHITE})]],
     size=40, font=F_XB, anchor='m', name='머리글-핵심메시지')
text(M, 110, 655, 13, [[('연구진 ', {}), ('박성수 · 최지훈', {'font': F_XB, 'color': WHITE}), ('   지도교수 ', {}),
                        ('김도국', {'font': F_XB, 'color': WHITE})]], size=26, color='#C9D2EE', name='머리글-연구진')
text(M + 330, 111, 330, 11, 'W-SSUP(왓썹) · 중소벤처기업연수원 AI 비서', size=22, color='#9FAEDB', align='r', name='머리글-서비스설명')
# 로고 자리(공식 로고 파일 받으면 교체)
for j, lg in enumerate(['인하대학교\n로고 자리', '앵커사업본부\n로고 자리']):
    lx_ = 596 + j * 60
    box(lx_, 22, 55, 24, fill=None, line='#9FAEDB', lw=0.6, r=2, dash=True, name=f'로고자리{j+1}')
    text(lx_, 22, 55, 24, lg.split('\n'), size=17, color='#C9D2EE', align='c', anchor='m', ls=1.0, check=False, name=f'로고자리{j+1}-글')
# QR
QX, QW = W - M - 100, 100
box(QX, 9, QW, 116, fill=WHITE, r=3, name='QR-카드')
SH.add_picture(os.path.join(A, 'qr_w-ssup.png'), Mm(QX + 12), Mm(13), Mm(76), Mm(76)).name = 'QR-코드'
text(QX, 89, QW, 14, '지금 써보기', size=30, font=F_XB, color=NAVY, align='c', name='QR-제목')
text(QX, 103, QW, 9, 'w-ssup-gpt54.vercel.app', size=20, color=SUB, align='c', name='QR-주소')
text(QX, 112, QW, 9, ['PC·휴대폰 · 6개 언어'], size=18, color=SUB, align='c', name='QR-설명')

# ═════════════════════════ 핵심 성과 5 ═════════════════════════
KY, KH = HH + 5, 56
gap = 6
kw = (CW - gap * 4) / 5
KPIS = [
    ('실험', '범위 밖 질문 처리율', [('62.5', {}), ('%', {'size': 30}), (' → ', {'size': 40}), ('100', {}), ('%', {'size': 30})], TALK,
     '동일 문항 4조건 비교 · 범위 밖 28문항×2회'),
    ('실험', '질문당 비용', [('50.5', {}), ('% 절감', {'size': 30})], TALK,
     '기존(A) → 운영(D) · 정확도 차이는 유의하지 않음'),
    ('실험', '추천 NDCG@5', [('47.9', {}), ('%', {'size': 30}), (' → ', {'size': 40}), ('74.4', {}), ('%', {'size': 30})], PICK,
     '독립 평가 · 가상 학습자 30명 · R1 → R3'),
    ('실험', '다국어 정답률', [('50.0', {}), ('%', {'size': 30}), (' → ', {'size': 40}), ('93.9', {}), ('%', {'size': 30})], TALK,
     '독립 평가 · 수정 전 고정 24문항 · 15회 반복'),
    ('현장', '현장 위험요인', [('11', {}), ('건 발굴', {'size': 30}), (' → ', {'size': 40}), ('11', {}), ('건 개선', {'size': 30})], VIEW,
     '온·오프라인 캠페인 전체 · 연수원 내부 보고'),
]
for i, (tag, label, num, col, cond) in enumerate(KPIS):
    x = M + i * (kw + gap)
    field = tag == '현장'
    box(x, KY, kw, KH, fill=('#FFFBEF' if field else WHITE), line=(GOLD if field else None), lw=1.2, r=3, name=f'KPI{i+1}-카드')
    box(x, KY, kw, 2.2, fill=col, name=f'KPI{i+1}-윗선')
    cw_ = chip(x + 5, KY + 6, '현장 성과' if field else '실험 성과', GOLD if field else NAVY, size=18,
               color=(NAVY if field else WHITE), name=f'KPI{i+1}-구분')
    text(x + 5 + cw_ + 3, KY + 5.6, kw - cw_ - 12, 11, label, size=24, font=F_XB, color=col, name=f'KPI{i+1}-항목')
    text(x + 5, KY + 16, kw - 8, 21, [[(t, dict(o, color=o.get('color', INK))) for t, o in num]], size=54, font=F_BLK,
         anchor='m', name=f'KPI{i+1}-수치', check=False)
    text(x + 5, KY + 38, kw - 9, 16, cond, size=20, color=SUB, ls=1.05, name=f'KPI{i+1}-조건')

# ═════════════════════════ 대분류 띠 ═════════════════════════
def section(y, num, title, eng, ratio_note=None):
    box(M, y, CW, 16, fill=NAVY, r=2.5, name=f'{num}-대분류띠')
    box(M + 4, y + 2.5, 17, 11, fill=GOLD, r=1.6, name=f'{num}-번호배경')
    text(M + 4, y + 0.5, 17, 15, num, size=30, font=F_BLK, color=NAVY, align='c', anchor='m', check=False, name=f'{num}-번호')
    text(M + 26, y - 4, 500, 24, [[(title, {}), ('   ' + eng, {'size': 22, 'color': '#9FAEDB', 'font': F_SEMI})]], size=42,
         font=F_XB, color=WHITE, anchor='m', name=f'{num}-대분류제목', check=False)
    return y + 16

def subhead(x, y, w, title, col=NAVY, note=None, name=None):
    box(x, y + 1.5, 2.2, 10, fill=col, name=(name or title) + '-선')
    runs = [(title, {})]
    if note: runs.append(('   ' + note, {'size': 22, 'font': F_REG, 'color': SUB}))
    text(x + 5, y, w - 5, 13, [runs], size=34, font=F_XB, color=INK, anchor='t', name=(name or title) + '-소분류', check=False)
    return y + 15  # subhead

def card(x, y, w, h, name, fill=WHITE, line=None):
    return box(x, y, w, h, fill=fill, line=line, lw=0.5, r=3, name=name)

# ═════════════════════════ Ⅰ. 연구의 필요성 및 목적 ═════════════════════════
y = KY + KH + 4
y = section(y, 'Ⅰ', '연구의 필요성 및 목적', 'WHY') + 3
I_H = 70
lw_ = 470
card(M, y, lw_, I_H, 'Ⅰ-연구배경-카드')
yy = subhead(M + 6, y + 4, lw_ - 12, '연구 배경', note='연간 약 3만 명¹ 연수생이 겪는 4가지 현장 문제')
PROB = [
    (TALK, TALK_LT, 'TALK', '반복 행정문의', '과거 문의 이력 493건²에서 반복 유형 20개 확인'),
    (PICK, PICK_LT, 'PICK', '과정 선택', '연간과정 223개 중 내 직무에 맞는 과정 찾기'),
    (VIEW, VIEW_LT, 'VIEW', '현장 안내·불편신고', '캠퍼스 길찾기, 불편·위험 설명·분류의 번거로움'),
    (TALK, TALK_LT, '6개 언어', '외국인 연수생 언어 장벽', '한국어 안내만으로는 이해가 어려움'),
]
pw, ph = (lw_ - 12 - 5) / 2, 24
for i, (col, lt, tag, t, d) in enumerate(PROB):
    px, py = M + 6 + (i % 2) * (pw + 5), yy + (i // 2) * (ph + 3)
    box(px, py, pw, ph, fill=lt, r=2.5, name=f'Ⅰ-문제{i+1}-배경')
    box(px, py, 1.8, ph, fill=col, name=f'Ⅰ-문제{i+1}-선')
    cw_ = chip(px + 5, py + 3.2, tag, col, size=20, name=f'Ⅰ-문제{i+1}-태그')
    text(px + 5 + cw_ + 3, py + 1.6, pw - cw_ - 12, 12, t, size=26, font=F_XB, color=col, name=f'Ⅰ-문제{i+1}-제목')
    text(px + 5, py + 12.5, pw - 9, 11, d, size=24, color=INK, ls=1.05, name=f'Ⅰ-문제{i+1}-설명')
rx = M + lw_ + 7; rw = CW - lw_ - 7
card(rx, y, rw, I_H, 'Ⅰ-연구목적-카드')
yy = subhead(rx + 6, y + 5, rw - 12, '연구 목적')
GOALS = [
    [('선행 석사논문', {'font': F_XB}), ('의 설계를 ', {}), ('실제 운영 서비스', {'font': F_XB, 'color': TALK}), ('로 확장', {})],
    [('측정', {'font': F_XB, 'color': TALK}), ('으로 약점을 찾고, 고쳐서 ', {}), ('독립 문항으로 재검증', {'font': F_XB})],
    [('TALK·PICK·VIEW를 하나의 ', {}), ('연수원 AI 비서', {'font': F_XB}), ('로 통합', {})],
]
for i, g in enumerate(GOALS):
    gy = yy + 1 + i * 16.5
    box(rx + 6, gy + 1, 8.5, 8.5, fill=NAVY, r=4.2, name=f'Ⅰ-목적{i+1}-번호배경')
    text(rx + 6, gy + 1, 8.5, 8.5, str(i + 1), size=20, font=F_XB, color=WHITE, align='c', anchor='m', check=False, name=f'Ⅰ-목적{i+1}-번호')
    text(rx + 18, gy, rw - 26, 12, [g], size=24, ls=1.08, name=f'Ⅰ-목적{i+1}')
y += I_H + 4

# ═════════════════════════ Ⅱ. 연구 내용 ═════════════════════════
y = section(y, 'Ⅱ', '연구 내용', 'HOW') + 3
# ── 연구 대상 및 데이터 + 수행 절차
RA_H = 84
dw = 300
card(M, y, dw, RA_H, 'Ⅱ-대상데이터-카드')
yy = subhead(M + 6, y + 5, dw - 12, '연구 대상 및 데이터')
DATA = [('지식', '안내 지식 11개 분야 · 안내 카드 42종', TALK),
        ('과정', '2026 연간과정 223개 · 직무 태그 14종', PICK),
        ('시설', '건물 8곳 고정 도보 경로 · 6개 신고 유형', VIEW),
        ('평가', '평가용 가상 질문(TALK 160문항×2회 등)', NAVY),
        ('', '가상 학습자 프로필(개발 50명 / 독립 30명)', NAVY)]
for i, (k, v, col) in enumerate(DATA):
    ry = yy + i * 10.9
    if k:
        box(M + 6, ry + 0.8, 17, 9.5, fill=col, r=1.5, name=f'Ⅱ-데이터{i+1}-구분배경')
        text(M + 6, ry + 0.8, 17, 9.5, k, size=20, font=F_XB, color=WHITE, align='c', anchor='m', check=False, name=f'Ⅱ-데이터{i+1}-구분')
    text(M + 27, ry, dw - 33, 11, v, size=24, name=f'Ⅱ-데이터{i+1}')
text(M + 6, y + RA_H - 10.5, dw - 12, 9, '※ 개인정보 보호를 위해 실제 이용자 문의·이력은 평가에 쓰지 않음', size=18, color=SUB, name='Ⅱ-데이터-주석')

px = M + dw + 7; pw2 = CW - dw - 7
card(px, y, pw2, RA_H, 'Ⅱ-수행절차-카드')
yy = subhead(px + 6, y + 5, pw2 - 12, '수행 절차', note='산학협력 기반 연구 흐름')
ROLE = {'연수원(산업현장)': ('#0E7A3E', VIEW_LT), '지도교수 연구지도': (PICK, PICK_LT), '연구팀': (TALK, TALK_LT)}
STEPS = [('현장 문제·요구 발굴', '연수원(산업현장)'), ('연구목표·석사논문(선행연구)', '지도교수 연구지도'), ('초기 시스템 설계', '연구팀'),
         ('실험·문제 발견', '연구팀'), ('알고리즘 고도화', '연구팀'), ('비교실험·재검증', '연구팀'),
         ('실제 현장 적용', '연수원(산업현장)'), ('피드백 반영·확산 검토', '연수원(산업현장)')]
sw, sh_, sg = (pw2 - 12 - 3 * 7) / 4, 25, 7
for i, (t, role) in enumerate(STEPS):
    r_, c_ = i // 4, i % 4
    sx = px + 6 + c_ * (sw + sg); sy = yy + r_ * (sh_ + 3.5)
    fg, lt = ROLE[role]
    box(sx, sy, sw, sh_, fill=lt, r=2.5, name=f'Ⅱ-절차{i+1}-배경')
    text(sx + 3, sy + 2, 10, 10, f'{i+1}', size=26, font=F_BLK, color=fg, check=False, name=f'Ⅱ-절차{i+1}-번호')
    text(sx + 11, sy + 2.2, sw - 13, 15, t, size=22, font=F_XB, ls=1.0, name=f'Ⅱ-절차{i+1}-제목')
    text(sx + 3, sy + sh_ - 9, sw - 6, 9, role, size=18, font=F_SEMI, color=fg, name=f'Ⅱ-절차{i+1}-주체')
    if c_ < 3: arrow(sx + sw + 0.8, sy + sh_ / 2, sx + sw + sg - 0.8, sy + sh_ / 2, color=SUB, lw=0.8, name=f'Ⅱ-절차{i+1}-화살표')
text(px + 6, y + RA_H - 10.5, pw2 - 12, 9,
     [[('산학협력  ', {'font': F_XB, 'color': PICK}), ('지도교수 정기 연구지도 6회(2026.9.22~10.27, Zoom) · 석사논문 지도 · 알고리즘 기술 자문', {})]], size=19, color=INK, name='Ⅱ-절차-산학협력')
y += RA_H + 5

# ── 분석·구현 방법
MB_TOP = y
MB_H = 212
card(M, y, CW, MB_H, 'Ⅱ-분석구현-카드')
yy = subhead(M + 6, y + 5, CW - 12, '분석·구현 방법', note='시스템 구조와 핵심 알고리즘')
# 시스템 구조(레인)
ay = yy + 1; AH = 84
ux, uw = M + 6, 92
box(ux, ay, uw, AH, fill=NAVY, r=3, name='구조-사용자-배경')
text(ux + 4, ay + 5, uw - 8, AH - 10, [[('사용자', {'size': 28, 'font': F_XB, 'color': GOLD})],
                                      '연수생', 'PC·휴대폰 웹', '6개 언어', '음성 입력(STT)'],
     size=22, color=WHITE, ls=1.12, align='c', anchor='m', name='구조-사용자')
adx_w = 96; adx = M + CW - 6 - adx_w
box(adx, ay, adx_w, AH, fill='#3A4560', r=3, name='구조-관리자-배경')
text(adx + 4, ay + 5, adx_w - 8, AH - 10, [[('관리자·운영', {'size': 28, 'font': F_XB, 'color': GOLD})],
                                          '운영 대시보드', '미해결 질문 수집', '위험신고 상태관리', '개인정보 마스킹'],
     size=22, color=WHITE, ls=1.12, align='c', anchor='m', name='구조-관리자')
lx0 = ux + uw + 9; lx1 = adx - 9
lg = 6; lw3 = (lx1 - lx0 - 2 * lg) / 3
SCREENS = {'TALK': ('screen_talk_mobile_crop.png', '답변 + 참고 자료 표시'), 'PICK': ('screen_pick_mobile_crop.png', '추천 + 점수 산출 근거'),
           'VIEW': ('screen_view_mobile_crop.png', '정문 기준 단계별 길찾기')}
LANES = [('TALK', '질의응답', TALK, TALK_LT, '분야 분류\n→ 선별 지식 답변\n→ 필요 시 재확인', '안내 지식 11개 분야\n안내 카드 42종'),
         ('PICK', '과정 추천', PICK, PICK_LT, '자연어 조건 추출\n→ R3 하이브리드\n점수 계산', '2026 연간과정 223개\n직무 태그 14종'),
         ('VIEW', '시설 안내·신고', VIEW, VIEW_LT, '고정 경로 길찾기\n+ 사진 유형 분류\n(멀티모달 LLM)', '건물 8곳 경로\n신고 유형 6개')]
for i, (k, t, col, lt, ai, data) in enumerate(LANES):
    lx = lx0 + i * (lw3 + lg)
    box(lx, ay, lw3, 13, fill=col, r=2, name=f'구조-{k}-서비스배경')
    text(lx, ay, lw3, 13, [[(k + ' ', {'font': F_BLK}), (t, {'font': F_SEMI, 'size': 24})]], size=28, color=WHITE, align='c', anchor='m', check=False, name=f'구조-{k}-서비스')
    SCH = AH - 15; SCW = SCH * 1170 / 1585
    sx_ = lx + lw3 - SCW
    box(sx_ - 0.6, ay + 14.4, SCW + 1.2, SCH + 1.2, fill='#1D2333', r=2.2, name=f'구조-{k}-화면테두리')
    picture(os.path.join(A, SCREENS[k][0]), sx_, ay + 15, SCW, SCH, name=f'구조-{k}-실제화면')
    lw_in = lw3 - SCW - 3
    box(lx, ay + 15, lw_in, 30, fill=lt, r=2, name=f'구조-{k}-AI배경')
    text(lx + 2, ay + 15, lw_in - 4, 30, ai.split('\n'), size=21, font=F_SEMI, align='c', anchor='m', ls=1.05, name=f'구조-{k}-AI')
    text(lx + 1, ay + 47, lw_in - 2, 16, data.split('\n'), size=19, color=SUB, align='c', anchor='m', ls=1.05, name=f'구조-{k}-데이터')
    text(lx + 1, ay + 62, lw_in - 2, 18, [[('실제 화면 ▶', {'font': F_XB, 'color': col})], SCREENS[k][1]], size=19, align='c', anchor='m', ls=1.05, name=f'구조-{k}-화면설명')
# 층 이름(레인 왼쪽 세로 라벨 대신 가운데 위 작은 표시)
arrow(ux + uw + 0.8, ay + 7, lx0 - 0.8, ay + 7, color=NAVY, lw=1.0, name='구조-화살표-사용자')
arrow(lx1 + 0.5, ay + 30, adx - 0.8, ay + 30, color=NAVY, lw=1.0, name='구조-화살표-관리자')
text(lx0, ay + AH + 2, lx1 - lx0, 9, 'LLM(Claude Haiku 4.5)은 서버에서만 호출 · 분류·답변·사진 분석·조건 추출 공통 · 추천 점수 계산은 브라우저에서(AI 호출 없음)',
     size=18, color=SUB, align='c', name='구조-공통기반')

# 세부 알고리즘 3개 패널
my = ay + AH + 12; MH = MB_TOP + MB_H - 5 - my
tw_ = 318; pkw = 262; vw = CW - 12 - tw_ - pkw - 2 * 6
# ─ TALK 분기 흐름도
tx = M + 6
box(tx, my, tw_, MH, fill=TALK_LT, r=3, name='TALK흐름-배경')
text(tx + 5, my + 3, tw_ - 10, 12, [[('TALK ', {'font': F_BLK, 'color': TALK}), ('분기형 지식 선별 + 조건부 재확인', {})]], size=26, font=F_XB, name='TALK흐름-제목')
def node(x, y, w, h, label, fill=WHITE, line=TALK, size=20, bold=False, color=INK, name=None, r=2):
    box(x, y, w, h, fill=fill, line=line, lw=0.6, r=r, name=(name or label) + '-상자')
    text(x + 1.5, y, w - 3, h, label.split('\n'), size=size, font=(F_XB if bold else F_SEMI), color=color, align='c', anchor='m', ls=1.0, name=(name or label) + '-글')
fy = my + 17; nh = 16
n1w = 50
node(tx + 5, fy, n1w, nh, '질문', name='TALK흐름-질문')
arrow(tx + 5 + n1w, fy + nh / 2, tx + 5 + n1w + 7, fy + nh / 2, color=TALK, name='TALK흐름-a1')
node(tx + 5 + n1w + 7, fy, 100, nh, '분야 분류\n(11개 중 최대 2개)', name='TALK흐름-분류')
arrow(tx + 5 + n1w + 107, fy + nh / 2, tx + 5 + n1w + 114, fy + nh / 2, color=TALK, name='TALK흐름-a2')
w3 = tw_ - 10 - n1w - 114
node(tx + 5 + n1w + 114, fy, w3, nh, '선별 지식으로\n답변 생성', name='TALK흐름-선별답변')
dy = fy + nh + 6; dwid, dh = 112, 22
dcx = tx + 5 + n1w + 114 + w3 / 2; dxx = dcx - dwid / 2
arrow(dcx, fy + nh, dcx, dy, color=TALK, name='TALK흐름-a3')
d = shape(MSO_SHAPE.DIAMOND, dxx, dy, dwid, dh, WHITE, name='TALK흐름-판단-도형'); d.line.color.rgb = C(TALK); d.line.width = Mm(0.6)
text(dxx, dy, dwid, dh, '근거가 있나?', size=20, font=F_XB, color=TALK, align='c', anchor='m', check=False, name='TALK흐름-판단')
yesx = tx + 5; yw = 100
node(yesx, dy + 3, yw, 16, '답변 + 출처 표시', fill=TALK, line=TALK, color=WHITE, bold=True, name='TALK흐름-답변')
arrow(dxx, dy + dh / 2, yesx + yw, dy + dh / 2, color=TALK, name='TALK흐름-a4')
text(yesx + yw + 2, dy + dh / 2 - 8.5, 40, 8, '있음', size=18, font=F_XB, color=TALK, check=False, name='TALK흐름-있음')
ry_ = dy + dh + 9
text(dcx + 2.5, dy + dh + 0.5, 90, 8, '없음 [[근거없음]]', size=18, font=F_XB, color=RED, check=False, name='TALK흐름-없음1')
node(dcx - 62, ry_, 124, 16, '전체 지식으로 1회 재확인', fill=GOLD_LT, line='#C99A16', bold=True, name='TALK흐름-재확인')
arrow(dcx, dy + dh, dcx, ry_, color=RED, name='TALK흐름-a5')
arrow(dcx - 62, ry_ + 2, yesx + yw - 6, dy + 19, color=TALK, name='TALK흐름-a6')
text(yesx + yw + 4, dy + 19.5, 40, 8, '찾음', size=18, font=F_XB, color=TALK, check=False, name='TALK흐름-찾음')
node(yesx, ry_, yw - 14, 16, '표준 안내 + 담당자', fill=WHITE, line=SUB, name='TALK흐름-표준안내')
arrow(dcx - 62, ry_ + 11, yesx + yw - 14, ry_ + 11, color=SUB, name='TALK흐름-a7')
text(yesx + yw - 12, ry_ + 2.5, 40, 8, '그래도 없음', size=17, font=F_SEMI, color=SUB, check=False, name='TALK흐름-없음2')
text(tx + 5, ry_ + 18, tw_ - 10, 9, '※ 재확인은 근거가 없을 때만 실행 — 모든 질문이 거치는 단계가 아님', size=18, color=SUB, name='TALK흐름-주석')
# ─ PICK R3
kx = tx + tw_ + 6
box(kx, my, pkw, MH, fill=PICK_LT, r=3, name='PICK구조-배경')
text(kx + 5, my + 3, pkw - 10, 12, [[('PICK ', {'font': F_BLK, 'color': PICK}), ('R3 하이브리드 추천', {})]], size=26, font=F_XB, name='PICK구조-제목')
comps = [('태그 (R1)', '업종·직무 태그 일치', '0.3'), ('이력 (R2)', '수강이력 유사도', '0.2'), ('텍스트 (BM25)', '자연어 요구 ↔ 과정 설명', '0.5')]
cy0 = my + 17
for i, (t, dsc, wgt) in enumerate(comps):
    cy = cy0 + i * 15
    box(kx + 5, cy, 152, 14, fill=WHITE, r=2, name=f'PICK구조-요소{i+1}-상자')
    text(kx + 8, cy, 146, 14, [[(t + '  ', {'font': F_XB, 'color': PICK}), (dsc, {'size': 18})]], size=20, anchor='m', name=f'PICK구조-요소{i+1}')
    text(kx + 158, cy, 25, 14, '×' + wgt, size=22, font=F_XB, color=PICK, anchor='m', check=False, name=f'PICK구조-가중치{i+1}')
    arrow(kx + 184, cy + 7, kx + 196, cy0 + 23, color=PICK, lw=0.7, name=f'PICK구조-a{i+1}')
o = shape(MSO_SHAPE.OVAL, kx + 196, cy0 + 14, 18, 18, PICK, name='PICK구조-합-도형')
text(kx + 196, cy0 + 14, 18, 18, 'Σ', size=30, font=F_BLK, color=WHITE, align='c', anchor='m', check=False, name='PICK구조-합')
arrow(kx + 214, cy0 + 23, kx + 220, cy0 + 23, color=PICK, name='PICK구조-a4')
text(kx + 220, cy0 + 9, pkw - 223, 28, ['상위', '5개', '추천'], size=20, font=F_XB, color=PICK, align='c', anchor='m', ls=0.95, check=False, name='PICK구조-결과')
fy2 = cy0 + 45
box(kx + 5, fy2, pkw - 10, 17, fill=WHITE, r=2, name='PICK구조-수식배경')
text(kx + 5, fy2, pkw - 10, 17, [[('S = 0.3·S', {}), ('태그', {'size': 20}), (' + 0.2·S', {}), ('이력', {'size': 20}), (' + 0.5·S', {}), ('텍스트', {'size': 20})]],
     size=30, font=F_XB, color=PICK, align='c', anchor='m', check=False, name='PICK구조-수식')
text(kx + 5, fy2 + 17.5, pkw - 10, 16, ['가중치: 개발 학습자 50명으로 결정 → 독립 30명으로 평가',
                                     '이력이 없으면 태그·텍스트만 재정규화 · 요소별 점수 공개'],
     size=18, color=SUB, ls=1.0, space_after=0, name='PICK구조-주석')
# ─ VIEW
vx = kx + pkw + 6
box(vx, my, vw, MH, fill=VIEW_LT, r=3, name='VIEW구조-배경')
text(vx + 5, my + 3, vw - 10, 12, [[('VIEW ', {'font': F_BLK, 'color': VIEW}), ('두 가지 기능', {})]], size=26, font=F_XB, name='VIEW구조-제목')
for i, (t, chain) in enumerate([('길찾기', '건물 선택 → 정문 기준 고정 경로 → 지도·단계 안내'),
                                ('사진 불편신고', '사진 → 멀티모달 LLM 유형 분류 → 확인·수정 → 담당자')]):
    vy = my + 16 + i * 31
    text(vx + 5, vy, vw - 10, 10, t, size=24, font=F_XB, color=VIEW, check=False, name=f'VIEW구조-{t}-제목')
    box(vx + 5, vy + 10.5, vw - 10, 18, fill=WHITE, r=1.5, name=f'VIEW구조-{t}-상자')
    text(vx + 8, vy + 10.5, vw - 16, 18, chain, size=20, font=F_SEMI, anchor='m', ls=1.02, name=f'VIEW구조-{t}-흐름')
text(vx + 5, my + 16 + 62 + 1, vw - 10, 16, ['건물 8곳 · 최단경로 탐색 아님', '유형 6개 · 사진은 저장 안 함'], size=17, color=SUB, ls=1.05, name='VIEW구조-주석')
y = MB_TOP + MB_H + 5

# ═════════════════════════ Ⅲ. 연구 결과 ═════════════════════════
y = section(y, 'Ⅲ', '연구 결과', 'RESULTS') + 3
R_TOP = y
# ── TALK A·B·C·D
T_H = 103
card(M, y, CW, T_H, 'Ⅲ-TALK-카드')
yy = subhead(M + 6, y + 5, CW - 12, '핵심 연구 결과 ①  TALK 비교실험(A·B·C·D)', col=TALK,
             note='동일 160문항(기존 100 + 독립 60) × 2회, 4조건 비교')
labw = 170
mets = [('전체 정확도', 'acc', 100, '%', '{:.1f}%'), ('범위 밖 처리율', 'oos', 100, '%', '{:.1f}%'),
        ('잘못된 거절률', 'fr', 12, '%', '{:.1f}%'), ('비용(1천 질문)', 'cost', 8, '$', '${:.2f}'), ('평균 응답시간', 'ms', 3.2, 's', '{:.2f}초')]
storyw = 214
tbw = CW - 12 - storyw - 7
mw = (tbw - labw) / 5
th = yy + 1
for j, (mn, *_r) in enumerate(mets):
    text(M + 6 + labw + j * mw, th, mw - 4, 10, mn, size=22, font=F_XB, color=SUB, name=f'TALK표-열{j+1}')
LAB = {'A': ('A', '기존: 전체 지식 입력'), 'B': ('B', '전체 지식 + 추측 방지 표시'),
       'C': ('C', '분기형 지식 선별만'), 'D': ('D', '선별 + 조건부 재확인 (운영)')}
rh = 14.5
for i, rw_ in enumerate(TALK_ROWS):
    ry = th + 10.5 + i * (rh + 1.5)
    isD = rw_['k'] == 'D'
    if isD: box(M + 6, ry - 0.8, tbw, rh + 1.6, fill=TALK_LT, r=2, name='TALK표-D행강조')
    k, lab = LAB[rw_['k']]
    box(M + 8, ry + 3.5, 10, 10, fill=(TALK if isD else NAVY if k != 'C' else '#6B7390'), r=1.5, name=f'TALK표-{k}-기호배경')
    text(M + 8, ry + 3.5, 10, 10, k, size=22, font=F_BLK, color=WHITE, align='c', anchor='m', check=False, name=f'TALK표-{k}-기호')
    text(M + 21, ry, labw - 17, rh, lab, size=21, font=(F_XB if isD else F_SEMI), anchor='m', ls=1.0, name=f'TALK표-{k}-조건')
    for j, (mn, key, mx, unit, fmt) in enumerate(mets):
        v = rw_[key]
        cx = M + 6 + labw + j * mw
        bw = mw - 38
        box(cx, ry + 5.5, bw, 6, fill='#E6E9F2', name=f'TALK표-{k}-{key}-바탕')
        colr = TALK if isD else GREY
        if key == 'fr' and k == 'C': colr = RED
        bwid = max(0.6, bw * min(v, mx) / mx)
        box(cx, ry + 5.5, bwid, 6, fill=colr, name=f'TALK표-{k}-{key}-막대')
        hot = isD or (key == 'fr' and k == 'C')
        text(cx + bw + 1.5, ry, 36, rh, fmt.format(v), size=22, font=(F_XB if hot else F_SEMI),
             color=(RED if key == 'fr' and k == 'C' else TALK if isD else INK), anchor='m', check=False, name=f'TALK표-{k}-{key}-값')
text(M + 6, y + T_H - 9, tbw, 8, '잘못된 거절률: 답변 가능한 질문을 거절한 비율 · 범위 밖: 28문항×2회 · 키워드 채점 · 측정 2026-12-15(평가 코드)',
     size=17, color=SUB, name='TALK표-주석')
# 이야기 상자
sx = M + 6 + tbw + 7
box(sx, yy - 1, storyw, T_H - (yy - y) - 4, fill=NAVY, r=3, name='TALK해석-배경')
STORY = [
    [('① 선별(C)', {'font': F_XB, 'color': GOLD}), (f' 비용 −{cost_cut_AC:.1f}%', {'font': F_XB}), (' 그러나 ', {}), ('잘못된 거절 10.9%', {'font': F_XB, 'color': '#FF8FB0'})],
    [('② 재확인(D)', {'font': F_XB, 'color': GOLD}), (' 잘못된 거절 4.3%, 정확도 ', {}),
     (f'+{float(cd["acc_diff"])*100:.1f}%p(유의)', {'font': F_XB}), (f' [{float(cd["ci_lo"])*100:.1f}, {float(cd["ci_hi"])*100:.1f}]', {'size': 19})],
    [('③ 기존(A) → 운영(D)', {'font': F_XB, 'color': GOLD}), (' 비용 50.5% 절감', {'font': F_XB}), (', 범위 밖 +37.5%p(유의) · 전체 정확도 차이는 통계적으로 유의하지 않음', {})],
]
text(sx + 6, yy + 2, storyw - 12, T_H - (yy - y) - 8, STORY, size=24, color=WHITE, ls=1.05, space_after=5, name='TALK해석')
y += T_H + 5

# ── PICK 비교 + 구성요소 제거
P_H = 100
pw_l = 430
card(M, y, pw_l, P_H, 'Ⅲ-PICK-카드')
yy = subhead(M + 6, y + 5, pw_l - 12, '핵심 연구 결과 ②  PICK 추천 비교', col=PICK, note='독립 가상 학습자 30명')
text(M + 11, yy - 1, pw_l - 20, 10, 'NDCG@5: 상위 5개 추천의 순위 가중 적합도(정답은 LLM 판정자 다수결)', size=19, color=SUB, name='PICK차트-설명')
order = [('Random', '무작위', GREY), ('R2', 'R2 이력', GREY), ('R1', 'R1 태그(기존)', '#6B7390'), ('BM25', 'BM25 텍스트', GREY), ('R3', 'R3 하이브리드', PICK)]
bx0 = M + 6 + 108; bwmax = pw_l - 12 - 108 - 46
for i, (k, lab, col) in enumerate(order):
    r = g4[k]; v = float(r['ndcg5']) * 100; lo = float(r['ci_lo']) * 100; hi = float(r['ci_hi']) * 100
    by = yy + 10 + i * 12
    text(M + 8, by, 104, 11, lab, size=21, font=(F_XB if k == 'R3' else F_SEMI), color=(PICK if k == 'R3' else INK), anchor='m', align='r', name=f'PICK차트-{k}-이름')
    box(bx0, by + 2, bwmax, 7, fill='#EEF0F5', name=f'PICK차트-{k}-바탕')
    box(bx0, by + 2, bwmax * v / 100, 7, fill=col, name=f'PICK차트-{k}-막대')
    # 95% 신뢰구간
    c1 = SH.add_connector(MSO_CONNECTOR.STRAIGHT, Mm(bx0 + bwmax * lo / 100), Mm(by + 5.5), Mm(bx0 + bwmax * hi / 100), Mm(by + 5.5))
    c1.line.color.rgb = C(INK); c1.line.width = Mm(0.35); c1.name = f'PICK차트-{k}-신뢰구간'
    text(bx0 + bwmax + 2, by, 44, 11, f'{v:.1f}%', size=22, font=(F_XB if k == 'R3' else F_SEMI), color=(PICK if k == 'R3' else INK), anchor='m', check=False, name=f'PICK차트-{k}-값')
r3v, r1v, bmv = float(g4['R3']['ndcg5']) * 100, float(g4['R1']['ndcg5']) * 100, float(g4['BM25']['ndcg5']) * 100
text(M + 8, yy + 10 + 5 * 12 + 0.5, pw_l - 16, 10,
     [[('R3 vs R1(기존) ', {}), (f'+{r3v - r1v:.1f}%p 유의', {'font': F_XB, 'color': PICK}), ('  ·  R3 vs BM25 ', {}), (f'+{r3v - bmv:.1f}%p 유의차 없음', {'font': F_XB})]],
     size=24, ls=1.05, name='PICK차트-해석')
# 구성요소 제거
ax_ = M + pw_l + 7; aw = CW - pw_l - 7
card(ax_, y, aw, P_H, 'Ⅲ-구성요소제거-카드')
yy = subhead(ax_ + 6, y + 5, aw - 12, '③ R3 구성요소 제거 실험', col=PICK, note='전체 R3 대비 변화')
ABL = [('텍스트 제거', 'R3 w/o Text'), ('태그 제거', 'R3 w/o Tag'), ('이력 제거', 'R3 w/o History')]
zx = ax_ + 6 + 118 + 120  # 0 위치
scale = 120 / 15            # 15%p = 120mm
c0 = SH.add_connector(MSO_CONNECTOR.STRAIGHT, Mm(zx), Mm(yy + 6), Mm(zx), Mm(yy + 6 + 3 * 15))
c0.line.color.rgb = C(INK); c0.line.width = Mm(0.5); c0.name = '제거차트-0선'
text(zx - 10, yy + 0.5, 20, 6, '0', size=17, color=SUB, align='c', check=False, name='제거차트-0표시')
for i, (lab, key) in enumerate(ABL):
    dv = float(g5[key]['diff_vs_full']) * 100; sig = g5[key]['significant'] == 'True'
    by = yy + 8 + i * 15
    text(ax_ + 6, by, 112, 13, lab, size=22, font=F_XB, anchor='m', name=f'제거차트-{lab}-이름')
    col = RED if sig else GREY
    if dv < 0: box(zx + dv * scale, by + 2.5, -dv * scale, 8, fill=col, name=f'제거차트-{lab}-막대')
    else: box(zx, by + 2.5, dv * scale, 8, fill=col, name=f'제거차트-{lab}-막대')
    lbl = f'{dv:+.1f}%p'.replace('-', '−') + (' 유의' if sig else ' 유의차 없음')
    if dv < 0:
        text(zx + 3, by, 110, 13, lbl, size=21, font=F_XB, color=(RED if sig else SUB), anchor='m', check=False, name=f'제거차트-{lab}-값')
    else:
        text(zx + dv * scale + 3, by, 110, 13, lbl, size=21, font=F_XB, color=SUB, anchor='m', check=False, name=f'제거차트-{lab}-값')
text(ax_ + 6, yy + 8 + 3 * 15 + 2, aw - 12, 24,
     [[('텍스트 요소만 기여가 유의, ', {}), ('태그·이력의 독립적 기여는 확인되지 않음', {'font': F_XB})]],
     size=24, ls=1.05, name='제거차트-해석')
y += P_H + 5

# ── 다국어 + 보조 검증
L_H = 90
lw2 = 430
card(M, y, lw2, L_H, 'Ⅲ-다국어-카드')
yy = subhead(M + 6, y + 5, lw2 - 12, '④ 다국어: 실험으로 찾은 일본어 오류', col=TALK)
flow = [('발견', '6개 언어 병렬(20문항×3회)에서 일본어만 낮음 — 한국어 대비 −11.7%p(유의)'),
        ('원인', '번역된 "근거 없음" 표시를 인식하지 못함'),
        ('수정', '번역된 표시도 인식하도록 수정 후 재검증')]
for i, (k, v) in enumerate(flow):
    fy3 = yy + i * 11.5
    box(M + 6, fy3 + 1.2, 16, 9.5, fill=TALK, r=1.5, name=f'다국어-{k}-배경')
    text(M + 6, fy3 + 1.2, 16, 9.5, k, size=19, font=F_XB, color=WHITE, align='c', anchor='m', check=False, name=f'다국어-{k}-라벨')
    text(M + 25, fy3, lw2 - 34, 12, v, size=24, anchor='m', name=f'다국어-{k}')
ja = s1['ja']
bb = yy + 35
for i, (lab, b, a) in enumerate([('일본어 정답률 (동일 문항 재측정)', float(ja['acc_before']) * 100, float(ja['acc_after']) * 100),
                                 ('일본어 범위 밖 처리 (동일 문항)', float(ja['refuse_before']) * 100, float(ja['refuse_after']) * 100)]):
    bx = M + 6 + i * ((lw2 - 12) / 2)
    text(bx, bb, (lw2 - 12) / 2 - 4, 9, lab, size=20, font=F_XB, color=SUB, name=f'다국어-지표{i+1}-이름')
    text(bx, bb + 8, (lw2 - 12) / 2 - 4, 15, [[(f'{b:.1f}', {'color': SUB}), (' → ', {'size': 26}), (f'{a:.1f}%', {'color': TALK})]], size=40, font=F_BLK, anchor='m', check=False, name=f'다국어-지표{i+1}-값')
text(M + 6, y + L_H - 10, lw2 - 12, 8, '독립 평가는 수정 전 고정한 다국어 24문항: 50.0% → 93.9%(15회 반복) · 다른 5개 언어 정답률 변화 없음',
     size=17, color=SUB, name='다국어-주석')
# 보조 검증
vx2 = M + lw2 + 7; vw2 = CW - lw2 - 7
card(vx2, y, vw2, L_H, 'Ⅲ-보조검증-카드')
yy = subhead(vx2 + 6, y + 5, vw2 - 12, '⑤ 보조 검증', col=VIEW)
TILES = [(f'{view_pass}/{view_tot}', 'VIEW 기능 검증', '길찾기 20/20 포함', VIEW),
         (f'{reg_pass}/{reg_tot}', '회귀 테스트', '단위·API 49 + 화면 49', TALK),
         ('60/60', '휴대폰 화면 점검', '6개 폭 × 10개 점검', TALK),
         ('93.5%', '자동·사람 채점 일치', '77개 답변(사람 1인)', PICK)]
tw2 = (vw2 - 12 - 5) / 2; th2 = (L_H - (yy - y) - 6 - 4) / 2
for i, (num, t, sub_, col) in enumerate(TILES):
    tx2 = vx2 + 6 + (i % 2) * (tw2 + 5); ty2 = yy + (i // 2) * (th2 + 4)
    box(tx2, ty2, tw2, th2, fill=BG, r=2, name=f'보조-{t}-배경')
    box(tx2, ty2, 1.6, th2, fill=col, name=f'보조-{t}-선')
    text(tx2 + 5, ty2, 64, th2, num, size=40, font=F_BLK, color=col, anchor='m', check=False, name=f'보조-{t}-수치')
    text(tx2 + 70, ty2 + 2, tw2 - 72, th2 - 4, [[(t, {'font': F_XB})], [(sub_, {'size': 20, 'color': SUB})]], size=24, anchor='m', ls=1.05, name=f'보조-{t}-설명')
y += L_H + 5

# ── 결과 해석 및 성과
I2_H = 34
card(M, y, CW, I2_H, 'Ⅲ-결과해석-카드', fill='#FFFDF5', line=GOLD)
yy = subhead(M + 6, y + 3, CW - 12, '결과 해석 및 성과', col=GOLD)
INTERP = [(TALK, 'TALK', [('선별의 부작용을 ', {}), ('조건부 재확인', {'font': F_XB}), ('으로 보완', {})]),
          (PICK, 'PICK', [('R3 효과의 핵심은 ', {}), ('텍스트 요소', {'font': F_XB}), ('', {})]),
          (VIEW, '검증', [('측정 → 수정 → ', {}), ('독립 평가', {'font': F_XB}), ('로 재검증', {})])]
iw = (CW - 12 - 2 * 6) / 3
for i, (col, tag, runs) in enumerate(INTERP):
    ix = M + 6 + i * (iw + 6)
    cw_ = chip(ix, yy + 1.5, tag, col, size=19, name=f'해석{i+1}-태그')
    text(ix + cw_ + 3, yy, iw - cw_ - 4, I2_H - (yy - y) - 3, [runs], size=24, ls=1.05, name=f'해석{i+1}')
y += I2_H + 5

# ═════════════════════════ Ⅳ. 논의 및 결론 ═════════════════════════
y = section(y, 'Ⅳ', '논의 및 결론', 'IMPACT') + 3
# 핵심 결론 + 현장 적용(3사례)
CON_W = 232
CASE_H = 116
card(M, y, CON_W, CASE_H, 'Ⅳ-핵심결론-카드', fill=NAVY, line=NAVY)
text(M + 6, y + 5, CON_W - 12, 13, '핵심 결론', size=34, font=F_XB, color=GOLD, name='핵심결론-소분류')
CONC = [[('① 효율성 확보', {'font': F_XB, 'color': WHITE, 'size': 26})], [('분기형 지식 선별 및 조건부 재확인을 통한 질의응답 비용 절감', {})],
        [('② 추천 고도화', {'font': F_XB, 'color': WHITE, 'size': 26})], [('하이브리드 추천 및 구성요소 분석을 통한 추천 적합도 향상', {})],
        [('③ 현장 적용', {'font': F_XB, 'color': WHITE, 'size': 26})], [('교육·연수 통합지원 서비스 구현 및 산업현장 활용 가능성 확인', {})]]
text(M + 6, y + 21, CON_W - 12, CASE_H - 25, CONC, size=24, color='#C9D2EE', ls=1.04, space_after=2, name='핵심결론-본문')

cx0 = M + CON_W + 7; cwid = CW - CON_W - 7
card(cx0, y, cwid, CASE_H, 'Ⅳ-현장적용-카드')
yy = subhead(cx0 + 6, y + 5, cwid - 12, '현장 적용 및 기대효과', col=VIEW, note='AI 성능 지표와 별개 · 연수원 내부 보고 기준')
cg = 6; cw3 = (cwid - 12 - 2 * cg) / 3
PH_H = 48
DPI = {}
CASES = [
    ('CASE 01', '현장 안전관리', VIEW, '11건 발굴 → 11건 개선', 'W-SSUP 사진 신고를 활용한 캠페인 (온·오프라인 전체 성과)'),
    ('CASE 02', '피지컬 AI', TALK, '서비스 설계 모델 적용', '제조AI 교육센터 안내로봇에 적용 (직접 연동·로봇 개발 아님)'),
    ('CASE 03', 'AI 인력양성', PICK, '6회 운영 · 56명 수료', '개발사례를 연수 교육에 활용 (과정 전체 실적 · 이용자 수 아님)'),
]
for i, (cno, ttl, col, keynum, cap) in enumerate(CASES):
    cx = cx0 + 6 + i * (cw3 + cg); cy = yy + 1
    box(cx, cy, cw3, 11, fill=col, r=2, name=f'{cno}-제목배경')
    text(cx + 3, cy, cw3 - 6, 11, [[(cno + '  ', {'font': F_BLK, 'size': 20}), (ttl, {})]], size=24, font=F_XB, color=WHITE, anchor='m', check=False, name=f'{cno}-제목')
    py_ = cy + 12.5
    if i == 0:
        _, dpi = picture(os.path.join(A, 'case1_wssup_photo_report_screen.png'), cx, py_, cw3 * 0.56, PH_H, name='CASE01-사진-W-SSUP신고화면'); DPI['CASE01 W-SSUP 신고 화면'] = dpi
        bw_ = cw3 * 0.44 - 2; bh_ = (PH_H - 2) / 2
        _, dpi = picture(os.path.join(A, 'field-plug-before.png'), cx + cw3 * 0.56 + 2, py_, bw_, bh_, name='CASE01-사진-개선전'); DPI['CASE01 멀티탭 개선 전'] = dpi
        _, dpi = picture(os.path.join(A, 'field-plug-after.png'), cx + cw3 * 0.56 + 2, py_ + bh_ + 2, bw_, bh_, name='CASE01-사진-개선후'); DPI['CASE01 멀티탭 개선 후'] = dpi
        for k_, yy_ in (('개선 전', py_), ('개선 후', py_ + bh_ + 2)):
            chip(cx + cw3 * 0.56 + 3, yy_ + 1, k_, RED if k_ == '개선 전' else VIEW, size=17, name=f'CASE01-{k_}-표시')
        chip(cx + 1, py_ + 1, 'W-SSUP 사진 신고 화면(시연)', NAVY, size=17, name='CASE01-화면-표시')
    elif i == 1:
        _, dpi = picture(os.path.join(A, 'field-robot.png'), cx, py_, cw3, PH_H, name='CASE02-사진-안내로봇'); DPI['CASE02 안내로봇'] = dpi
        chip(cx + 1, py_ + 1, '교체 필요: 안내로봇 전체 모습 사진', GOLD, size=17, color=NAVY, name='CASE02-교체권장')
    else:
        box(cx, py_, cw3, PH_H, fill='#F7F2FF', line=PICK, lw=0.6, r=2, dash=True, name='CASE03-사진자리')
        text(cx + 4, py_, cw3 - 8, PH_H, [[('사진 삽입 위치', {'font': F_XB, 'size': 22, 'color': PICK})], '실제 AI 업무자동화 연수 현장', '(강의 장면 · 실습 화면)'],
             size=18, color=SUB, align='c', anchor='m', ls=1.1, name='CASE03-사진자리-안내')
    text(cx, py_ + PH_H + 1, cw3, 12, keynum, size=30, font=F_BLK, color=col, name=f'{cno}-핵심수치')
    text(cx, py_ + PH_H + 13, cw3, 9, cap, size=20, color=INK, ls=1.05, name=f'{cno}-설명')
text(cx0 + 6, y + CASE_H - 11, cwid - 12, 10,
     [[('기대효과(설계상·미측정)  ', {'font': F_XB, 'color': VIEW}), ('반복 문의 부담 완화 · 외국인 정보 접근성 · 다른 기관 확장', {})]],
     size=24, font=F_SEMI, color=INK, name='기대효과')
y += CASE_H + 5

# 한계 및 향후 과제 + 맺음말
LM_H = 50
lmw = 500
card(M, y, lmw, LM_H, 'Ⅳ-한계-카드')
yy = subhead(M + 6, y + 4, lmw - 12, '한계 및 향후 과제', col=RED)
LIMS = [[('한계 ', {'font': F_XB, 'color': RED}), ('가상 질문·학습자 평가 · AI 판정자 · 사람 검수 1인 · 배포 전 코드로 측정', {})],
        [('미측정 ', {'font': F_XB, 'color': RED}), ('실제 문의 감소·만족도 · 다른 기관 적용(설계상 가능성만)', {})],
        [('향후 ', {'font': F_XB, 'color': VIEW}), ('실제 연수생 사용 평가 · 검수 인원 확대 · 음성 출력 추가', {})]]
text(M + 6, yy + 0.5, lmw - 12, LM_H - (yy - y) - 2, LIMS, size=24, ls=1.0, space_after=0, name='한계-본문')
qx = M + lmw + 7; qw = CW - lmw - 7
box(qx, y, qw, LM_H, fill=NAVY, r=3, name='맺음말-배경')
box(qx, y, 2.6, LM_H, fill=GOLD, name='맺음말-선')
text(qx + 9, y + 4, qw - 15, LM_H - 8,
     [[('AI를 활용하기 위해 문제를 찾은 것이 아니라,', {'color': WHITE})], [('실제 현장의 문제를 해결하기 위해 AI를 활용했습니다.', {'color': GOLD})]],
     size=27, font=F_XB, anchor='m', ls=1.15, name='맺음말')
y += LM_H + 4

# ═════════════════════════ 바닥글 ═════════════════════════
FY = y
box(0, FY, W, H - FY, fill=NAVY, name='바닥글-배경')
text(M, FY + 2.5, CW, H - FY - 3,
     [[('통계 ', {'font': F_XB, 'color': WHITE}), ('부트스트랩 95% 신뢰구간, "유의" = 구간이 0을 포함하지 않음, "유의차 없음"은 같다는 뜻이 아님  ', {}),
       ('채점 ', {'font': F_XB, 'color': WHITE}), ('TALK 키워드 채점, PICK 정답 LLM 판정자 다수결', {})],
      [('버전 ', {'font': F_XB, 'color': WHITE}), ('주요 수치는 2026-12-15~16 평가 코드 측정, 운영 배포 e41310b(12-16) 회귀 98/98  ', {}),
       ('출처 ', {'font': F_XB, 'color': WHITE}), ('¹ 2026 사내 AX 챌린지 발표자료(연수원)  ² 석사논문(2027.2) 4-1절', {})]],
     size=17, color='#C9D2EE', ls=1.1, name='바닥글')

print('바닥글 시작 y =', round(FY, 1), 'mm / 남은 높이', round(H - FY, 1), 'mm')
for w_ in WARN: print('⚠', w_)
print('사진 해상도(인쇄 dpi 추정):', DPI)
prs.core_properties.title = 'W-SSUP A0 연구성과 포스터 (최종 통합본)'
prs.core_properties.author = 'W-SSUP 연구진'
prs.save(OUT)
print('saved', OUT)
