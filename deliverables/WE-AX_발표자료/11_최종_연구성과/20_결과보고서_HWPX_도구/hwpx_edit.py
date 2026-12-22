"""결과보고서 HWPX 보강: 문구 3곳, 빠진 실험·그림 추가 (표 양식은 그대로).
usage: python3 -I hwpx_edit.py <원본 풀린 폴더> <출력 폴더> <그림 폴더> <그래프 폴더>
"""
import sys, os, re, shutil, random
from PIL import Image

src, out, rfig, gdir, g8 = sys.argv[1:6]
ROADMAP = sys.argv[6]                      # 단계별 확산 로드맵 그림
if os.path.exists(out):
    shutil.rmtree(out)
shutil.copytree(src, out)
SEC = os.path.join(out, 'Contents', 'section0.xml')
HPF = os.path.join(out, 'Contents', 'content.hpf')
s = open(SEC, encoding='utf-8').read()

random.seed(20261220)
used = set(re.findall(r'id="(\d+)"', s))
def nid():
    while True:
        v = str(random.randint(1_000_000_000, 2_147_000_000))
        if v not in used:
            used.add(v); return v

def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

# ---------- 1. 문구 3곳 ----------
for a, b in [('"What\'s up?" + SSUP', '"What\'s up" in SSUP'),
             ('점수로 상위 5개', '점수로 상위 3개'),
             ('사람 검수 1인', '사람 검수 2인'),
             ('추천 순위 품질 47.9%', '추천 순위 적합도 47.9%'),
             (' - BM25보다 낫다고 주장하지 않음, 불리한 결과도 그대로 공개', ' - 불리한 결과도 그대로 공개'),
             ('C 10.9% → D 4.3% (재확인으로 줄였으나 0은 아님)', 'C 10.9% → D 4.3%(258건 중 28→11건, 재확인으로 감소)'),
             ('유의하지 않음 → 기여 미확인', '유의하지 않음'),
             # 논리 정리 : 기존 연수원 챗봇(정해진 질문만) ↔ W-SSUP 초기 버전(자료 통째 입력) 구분
             ('전체 자료 입력형 챗봇 : 비용·지연 큼, 자료에 없는 질문도 지어냄',
              'FAQ·키워드 챗봇 : 등록된 질문만 답변, 표현 다르면 인식 못함'),
             ('□ 기존 기술의 한계 (1차 측정 근거)', '□ 생성형 AI 적용 방식의 한계 (1차 측정 근거)'),
             ('◦ 전체 자료 입력형 : 질문당', '◦ 전체 자료 입력(W-SSUP 초기 버전) : 질문당'),
             ('A 전체 자료(기존) /', 'A 전체 자료(초기 버전) /'),
             ('전체 자료 입력(기존)', '전체 자료 입력(초기 버전)'),
             ('◦ 운영 D vs 기존 A :', '◦ 운영 D vs 초기 A :'),
             # PICK '기존' = 선행연구 R1 / 1차 분기형 = 선행연구 방식을 W-SSUP에 적용한 1차 측정
             ('태그 일치 개수만 비교 : 동점 많고 문장형 요구 미반영, 근거 미표시',
              '사이트 키워드 검색 : 문장형 요구 미반영, 추천 근거 미표시'),
             ('R1 태그(기존)', 'R1 태그(선행연구)'),
             ('기존 태그 방식 대비', '선행연구 태그 방식 대비'),
             ('기존 태그(R1) → R3', '선행연구 태그(R1) → R3'),
             ('◦ 선행연구(석사논문) 분기형 :', '◦ 선행연구 방식을 적용한 1차 분기형 :'),
             # 평가자 점검 : 비교 기준(R1→R3) 명시, 중간보고 ③ '환각' 결과 근거 표시
             ('사용자(이력 없음 10명) : 63.0% → 82.5%', '사용자(이력 없음 10명) : R1 63.0% → R3 82.5%'),
             ('1순위 적절 44.4% → 80.0% (표본이 작아 방향 확인 수준)', '1순위 적절 R1 44.4% → R3 80.0% (소표본, 방향 확인 수준)'),
             ('비용 −50.5%, 응답 −34.9%', '응답 −34.9%, 범위 밖 질문 안내 56/56건'),
             ('조감도 길찾기(한·영), QR 안내', '조감도 길찾기(6개 언어), QR 안내'),
             ('한·영 조감도 길찾기, QR 시설 안내', '6개 언어 조감도 길찾기, QR 안내'),
             # 2026-12-21 최종 보완 : 기술적 정확성 · 실험/현장 구분 · 비용 추정 명시
             ('<hp:t>분기형 선별만</hp:t>', '<hp:t>분기형 선별 + 추측 방지</hp:t>'),
             ('/ C 분기형만 /', '/ C 분기형 선별+추측 방지 /'),
             ('핵심 수치 37개 원자료 재계산 일치', '핵심 수치 37개 원자료 기반 교차검증 및 산출 기준 확인'),
             (' - 11건은 온·오프라인 캠페인 전체 실적', ' - 11건은 W-SSUP 연계 위험신고 캠페인 전체 실적'),
             ('◦ 사람 확인 : 운영 담당자 블라인드 채점', '◦ 사람 확인 : 운영 담당자 2인 블라인드 채점'),
             ('□ 현장 적용 성과 (AI 성능 평가와 별개)', '□ 현장 운영 성과 (AI 성능 실험과 별개)'),
             ('핵심 성과 5가지', '핵심 성과 : 실험 성과와 현장 운영 성과'),
             ('계획 7개 항목 구현·검증 완료, 웹 배포·시연 가능', '계획 7개 항목 구현·검증 완료, 중간보고 이슈 6건 대응·개선, 웹 배포'),
             ('비용 −50.5%, 응답 3.03초 → 1.97초', 'API 추정 비용 −50.5%, 응답 3.03초 → 1.97초'),
             ('「위험신고119」 공식 채택, 위험요인 11건 발굴·11건 개선', '「위험신고119」 공식 채택, 위험요인 11건 발굴·개선, AI 연수 6회·56명 수료'),
             ('캠페인 전체 실적(AI 성능과 별개)', '연수원 운영 실적(AI 성능 실험과 별개)'),
             # 같은 말 통일 : '전체 자료 입력'
             ('전체 입력 97.2% vs 분기형 88.9%', '전체 자료 입력 97.2% vs 분기형 88.9%'),
             ('전체 입력 방식의 34%', '전체 자료 입력의 34%'),
             # 2026-12-21 표 안 끝줄 1~2글자 방지 : 줄이거나 단어 바꾸기
             ('분야별 자료만 사용 + 근거 없을 때만 재확인, 모르면 담당자 안내', '분야별 자료만 사용 + 근거 없을 때만 재확인 + 담당자 안내'),
             ('1개 분야 분류 + 모든 질문에 LLM 근거 검증', '단일 분야 분류, 질문마다 LLM 근거 검증'),
             ('VIEW 편의성, 오류 유형 분석', 'VIEW 편의성 측정 및 오류 유형 분석'),
             ('평가용 문항·가상 학습자, 개발/평가 분리', '평가용 문항·가상 학습자 구축, 개발/평가 분리'),
             ('사진 AI 분류 + 사용자 수정 + 자동 전달', '사진 AI 분류 → 사용자 수정 → 담당자 자동 전달'),
             ('검증 체계 구축, 개인정보 자동 가림', '검증 체계 구축, 개인정보 자동 가림 처리'),
             ('직무·업종·경력 자연어 분석 추천', '직무·업종·경력 자연어 분석·추천'),
             # 3칸 들여쓰기 후 한 줄 유지
             ('기준) 분석 결과, 반복', '기준) 분석, 반복')]:
    assert s.count(a) == 1, a
    s = s.replace(a, b)
assert s.count('(중간 ◐ → 완료)') == 2
s = s.replace('(중간 ◐ → 완료)', '(중간◐→완료)')  # 괄호 묶음이 줄 중간에서 끊기지 않게

_i = s.index('핵심 성과 : 실험 성과와 현장 운영 성과'); _j = s.index('□ 계획 대비 달성')
_seg = s[_i:_j]
for _o, _n in (('<hp:t>TALK</hp:t>', '<hp:t>실험 TALK</hp:t>'), ('<hp:t>PICK</hp:t>', '<hp:t>실험 PICK</hp:t>'),
               ('<hp:t>다국어</hp:t>', '<hp:t>실험 다국어</hp:t>'), ('<hp:t>현장 적용</hp:t>', '<hp:t>현장 운영</hp:t>')):
    assert _seg.count(_o) == 1, _o
    _seg = _seg.replace(_o, _n)
s = s[:_i] + _seg + s[_j:]

# ---------- 2. 팀원 표 : 양식 그대로 둠(수정 안 함) ----------

# ---------- 3. 그림 등록 ----------
hpf = open(HPF, encoding='utf-8').read()
bindir = os.path.join(out, 'BinData')
imgs = {}
def add_img(key, path, maxw=2600, jpeg=False):
    n = 4 + len(imgs)
    im = Image.open(path).convert('RGB')
    if im.size[0] > maxw:
        im = im.resize((maxw, round(im.size[1] * maxw / im.size[0])), Image.LANCZOS)
    ext = 'jpg' if jpeg else 'png'
    fn = f'image{n}.{ext}'
    if jpeg: im.save(os.path.join(bindir, fn), 'JPEG', quality=90)
    else: im.save(os.path.join(bindir, fn), 'PNG', optimize=True)
    imgs[key] = (f'image{n}', im.size)
    mt = 'image/jpg' if jpeg else 'image/png'
    return f'<opf:item id="image{n}" href="BinData/{fn}" media-type="{mt}" isEmbeded="1"/>'
items = []
items.append(add_img('system', os.path.join(rfig, 'fig_system.png')))
items.append(add_img('field', os.path.join(rfig, 'fig_field.png'), jpeg=True))
for k, f in [('G1', 'G1_TALK_ABCD_정확도.png'), ('G2', 'G2_TALK_비용_응답시간.png'),
             ('S1', 'S1_6개언어_병렬비교.png'), ('G4', 'G4_PICK_방식비교.png'),
             ('G5', 'G5_R3_구성요소제거.png'), ('G6', 'G6_R3_가중치민감도.png')]:
    items.append(add_img(k, os.path.join(gdir, f)))
items.append(add_img('G8', g8))
items.append(add_img('roadmap', ROADMAP))
hpf = hpf.replace('<opf:item id="section0"', ''.join(items) + '<opf:item id="section0"')
open(HPF, 'w', encoding='utf-8').write(hpf)

# ---------- 4. 문단 만들기 ----------
def P(pr, runs):
    r = ''.join(f'<hp:run charPrIDRef="{c}"><hp:t>{esc(t)}</hp:t></hp:run>' for c, t in runs)
    return f'<hp:p id="{nid()}" paraPrIDRef="{pr}" styleIDRef="0" pageBreak="0" columnBreak="0" merged="0">{r}</hp:p>'
def bullet(*runs): return P(24, runs)          # ◦ 줄 (15 보통, 18 굵게)
def sub(t): return P(25, [(15, t)])           # - 줄
def cap(t): return P(26, [(18, f'【 {t} 】')])  # 표·그림 제목
def blank(): return f'<hp:p id="{nid()}" paraPrIDRef="30" styleIDRef="0" pageBreak="0" columnBreak="0" merged="0"><hp:run charPrIDRef="19"/></hp:p>'
SYSW = int(os.environ.get('SYSW', '46000'))
GSCALE = float(os.environ.get('GSCALE', '1.0'))     # 그래프(시스템 구성·현장 사진 제외) 공통 배율
def pic(key, w=46000):
    ref, (px, py) = imgs[key]
    if key not in ('system', 'field'): w = round(w * GSCALE)
    h = round(w * py / px); dw, dh = px * 75, py * 75; pid = nid()
    x = (f'<hp:pic id="{pid}" zOrder="{300 + len(used) % 500}" numberingType="PICTURE" textWrap="TOP_AND_BOTTOM" textFlow="BOTH_SIDES" lock="0" dropcapstyle="None" href="" groupLevel="0" instid="{pid}" reverse="0">'
         f'<hp:offset x="0" y="0"/><hp:orgSz width="{w}" height="{h}"/><hp:curSz width="{w}" height="{h}"/><hp:flip horizontal="0" vertical="0"/>'
         f'<hp:rotationInfo angle="0" centerX="{w // 2}" centerY="{h // 2}" rotateimage="1"/><hp:renderingInfo><hc:transMatrix e1="1" e2="0" e3="0" e4="0" e5="1" e6="0"/>'
         f'<hc:scaMatrix e1="1" e2="0" e3="0" e4="0" e5="1" e6="0"/><hc:rotMatrix e1="1" e2="0" e3="0" e4="0" e5="1" e6="0"/></hp:renderingInfo>'
         f'<hc:img binaryItemIDRef="{ref}" bright="0" contrast="0" effect="REAL_PIC" alpha="0"/>'
         f'<hp:imgRect><hc:pt0 x="0" y="0"/><hc:pt1 x="{w}" y="0"/><hc:pt2 x="{w}" y="{h}"/><hc:pt3 x="0" y="{h}"/></hp:imgRect>'
         f'<hp:imgClip left="0" right="{dw}" top="0" bottom="{dh}"/><hp:inMargin left="0" right="0" top="0" bottom="0"/><hp:imgDim dimwidth="{dw}" dimheight="{dh}"/><hp:effects/>'
         f'<hp:sz width="{w}" widthRelTo="ABSOLUTE" height="{h}" heightRelTo="ABSOLUTE" protect="0"/>'
         f'<hp:pos treatAsChar="1" affectLSpacing="0" flowWithText="1" allowOverlap="0" holdAnchorAndSO="0" vertRelTo="PARA" horzRelTo="PARA" vertAlign="TOP" horzAlign="LEFT" vertOffset="0" horzOffset="0"/>'
         f'<hp:outMargin left="0" right="0" top="0" bottom="0"/></hp:pic>')
    return f'<hp:p id="{nid()}" paraPrIDRef="26" styleIDRef="0" pageBreak="0" columnBreak="0" merged="0"><hp:run charPrIDRef="13">{x}</hp:run><hp:run charPrIDRef="0"><hp:t/></hp:run></hp:p>'

def after(anchor, xml):
    global s
    assert s.count(anchor) == 1, anchor
    k = s.index(anchor); e = s.index('</hp:p>', k) + 7
    s = s[:e] + xml + s[e:]

# 논리 정리 : 불편 ①의 '답변 공백' 이유(기존 챗봇은 등록된 질문만)
after(' - 신청·일정·수료·환급·셔틀·식당·숙소 등', sub(' - 기존 챗봇(FAQ·키워드 방식)은 등록된 질문 외에는 대부분 답하지 못함'))
# 연구개발 내용: 시스템 구성 그림
after(' - 언어 : 6개 언어', cap('그림 1. W-SSUP 시스템 구성과 핵심 알고리즘') + pic('system', w=SYSW))
# TALK 결과 그래프
after(' - 자료 약 3.7배', cap('그림 2. TALK 4개 구성 비교 : 정확도·범위 밖 처리·잘못된 거절률') + pic('G1')
      + cap('그림 3. TALK 4개 구성 비교 : 비용·입력 토큰·응답시간') + pic('G2')
      + cap('그림 4. 사람 2인 채점과 자동 채점 비교') + pic('G8'))
# 다국어: 언어별 결과 + 그래프
after(' - 같은 20문항으로 다시 잰', sub(' - 언어별 최종 정답률 : 한국어·영어·베트남어 100%, 중국어·일본어·인도네시아어 95.0% (언어별 20문항×3회)'.replace(' -  - ', ' - '))
      + cap('그림 5. 6개 언어 비교 : 수정 전(회색)·수정 후(색)') + pic('S1'))
# PICK: 이력 사용자, AI 검수, 가중치 민감도 + 그래프
after('◦ 신규 사용자(이력 없음 10명)', bullet((15, '◦ 이력 있는 사용자(20명) : R1 40.4% → R3 70.4%')))
after('◦ 사람 블라인드 검수(10명)',
      bullet((15, '◦ AI 판정자 검수(현재 서비스, 독립 30명, 3회 다수결) : 1순위 적절 '), (18, 'R1 55.2% → R3 90.0%'))
      + bullet((15, '◦ 가중치 민감도(66개 조합) : 독립 30명에서 '), (18, '98%가 선행연구 태그(R1)보다 높음'), (15, ', 개발 데이터 재표본 1,000회에서 선택 가중치가 가장 자주 1위(24%)'))
      + cap('그림 6. PICK 추천 방식 비교 (독립 가상 학습자 30명, NDCG@5)') + pic('G4')
      + cap('그림 7. R3 구성요소 제거 실험') + pic('G5')
      + cap('그림 8. R3 가중치 민감도') + pic('G6'))
# ----- 심사 관점 보강 : 평가 기준, 비교 방식 풀이, 오류 원인, 종합 고찰 -----
def mk_table(widths, rows):
    """rows[0]은 머리 줄. 양식 안쪽 표와 같은 모양(머리 21, 본문 22)."""
    out = []; hs = []
    for ri, row in enumerate(rows):
        hgt = 1400 if ri == 0 else 1933; hs.append(hgt); tcs = ''
        for ci, txt in enumerate(row):
            head = ri == 0 or ci == 0
            bfid = 21 if ri == 0 else 22
            pr, cpr = (29, 13) if head else (28, 12)
            para = f'<hp:p id="{nid()}" paraPrIDRef="{pr}" styleIDRef="0" pageBreak="0" columnBreak="0" merged="0"><hp:run charPrIDRef="{cpr}"><hp:t>{esc(txt)}</hp:t></hp:run></hp:p>'
            tcs += (f'<hp:tc name="" header="0" hasMargin="1" protect="0" editable="0" dirty="0" borderFillIDRef="{bfid}">'
                    f'<hp:subList id="" textDirection="HORIZONTAL" lineWrap="BREAK" vertAlign="CENTER" linkListIDRef="0" linkListNextIDRef="0" textWidth="0" textHeight="0" hasTextRef="0" hasNumRef="0">{para}</hp:subList>'
                    f'<hp:cellAddr colAddr="{ci}" rowAddr="{ri}"/><hp:cellSpan colSpan="1" rowSpan="1"/><hp:cellSz width="{widths[ci]}" height="{hgt}"/>'
                    f'<hp:cellMargin left="510" right="510" top="141" bottom="141"/></hp:tc>')
        out.append(f'<hp:tr>{tcs}</hp:tr>')
    W_, H_ = sum(widths), sum(hs)
    return (f'<hp:p id="{nid()}" paraPrIDRef="27" styleIDRef="0" pageBreak="0" columnBreak="0" merged="0"><hp:run charPrIDRef="15">'
            f'<hp:tbl id="{nid()}" zOrder="{250 + len(used) % 40}" numberingType="TABLE" textWrap="TOP_AND_BOTTOM" textFlow="BOTH_SIDES" lock="0" dropcapstyle="None" pageBreak="CELL" repeatHeader="0" rowCnt="{len(rows)}" colCnt="{len(widths)}" cellSpacing="0" borderFillIDRef="20" noAdjust="0">'
            f'<hp:sz width="{W_}" widthRelTo="ABSOLUTE" height="{H_}" heightRelTo="ABSOLUTE" protect="0"/>'
            f'<hp:pos treatAsChar="1" affectLSpacing="0" flowWithText="1" allowOverlap="0" holdAnchorAndSO="0" vertRelTo="PARA" horzRelTo="COLUMN" vertAlign="TOP" horzAlign="LEFT" vertOffset="0" horzOffset="0"/>'
            f'<hp:outMargin left="0" right="0" top="0" bottom="0"/><hp:inMargin left="510" right="510" top="141" bottom="141"/>'
            + ''.join(out) + '</hp:tbl></hp:run><hp:run charPrIDRef="15"><hp:t/></hp:run></hp:p>')
def before(anchor, xml):
    global s
    assert s.count(anchor) == 1, anchor
    k = s.rfind('<hp:p ', 0, s.index(anchor))
    s = s[:k] + xml + s[k:]
def head(t): return P(0, [(18, t)])
# (1) 평가 기준
after('◦ TALK 비교 조건 : A 전체 자료', cap('평가 지표 정의') + mk_table([9000, 40000], [
    ['지표', '정의'],
    ['TALK 정확도', '필수 키워드(숫자 등) 포함 + 금지 표현 없음을 자동 채점'],
    ['범위 밖 처리', '자료에 없는 질문에 지어내지 않고 표준 안내(담당자 문의)로 답한 비율'],
    ['잘못된 거절', "답할 수 있는 질문에 '근거 없음' 안내를 한 비율"],
    ['언어 일치', '질문에 요청한 언어의 글자로 답했는지(자동 판정)'],
]) + cap('실험 구성 요약') + mk_table([9500, 19750, 19750], [
    ['실험', '규모·반복', '비교·측정'],
    ['TALK 구성 비교', '160문항×4개 조건×2회', '정확도·범위 밖 처리·비용·시간'],
    ['다국어', '24문항×15회, 20문항×6개 언어×3회', '수정 전·후 정답률, 언어 일치'],
    ['PICK 방식 비교', '독립 가상 학습자 30명', '무작위·R1·R2·BM25·R3 비교'],
    ['R3 분석', '제거 8조건, 가중치 66개 조합', '요소별 기여, 가중치 안정성'],
    ['사람 검수', '운영 담당자 2인 블라인드 채점', 'TALK 답변·PICK 10명 비교'],
]))
# (2) 일본어 오류의 원인
after('◦ 6개 언어 비교(20문항×6개 언어×3회)', sub(" - 원인 : 일본어 답변에서 내부 '근거 없음' 표시가 번역되어 서버가 인식하지 못함 → 표시 인식 규칙 보완, 일본어 범위 밖 처리 73.3% → 100%(5문항×3회)"))
# (3) 비교 방식 풀이
after(' - Hit@5 : 상위 5개 안에', sub(' - 비교 방식 : R1 태그 일치(선행연구) / R2 수강이력 / BM25 텍스트 검색(일반적 기준 방식) / R3 태그·이력·텍스트 합산(본 연구)')
      + sub(' - 서비스 화면에는 상위 3개를 추천, 성능 평가는 상위 5개 기준으로 측정'))
# (3-2) 산학협력 : 연구개발 내용, 검증 방법 앞 (포스터 '수행 절차·산학협력'과 같은 내용)
before('□ 검증 방법',
       head('□ 산학협력 : 현장 문제 → 대학원 연구 → 현장 적용')
       + bullet((15, '◦ (현장연계) 연수원의 실제 고객 불편과 업무 수요를 연구주제로 발굴'))
       + bullet((15, '◦ (연구지도) 지도교수 정기 Zoom 연구지도 '), (18, '6회'), (15, '(2026.9.22.~11월), 석사논문·AI 서비스 설계 논의'))
       + bullet((15, '◦ (성과환류) 대학원 연구 결과를 연수원 서비스에 적용하고, 현장 의견을 반영해 고도화')))
# (4) 종합 고찰
before('□ 연구의 한계와 보완 계획',
       head('□ 종합 고찰')
       + bullet((15, '◦ (구조 설계) 재확인 없이 분기형 선별만 쓰면(C) 비용은 가장 낮지만 정확도가 90.0%로 하락 → \'근거 없음\'일 때만 재확인하는 조건부 구조로 '), (18, '95.9%까지 회복'), (15, ', 비용·속도·정확도의 균형점 확인'))
       + bullet((15, '◦ (추천 설계) 구성요소 제거 실험에서 텍스트 점수를 빼면 '), (18, '−13.8%p(유의)'), (15, ' → 문장형 요구 반영이 추천 향상의 핵심 요인'))
       + bullet((15, '◦ (개발 방법) 측정 → 원인 분석 → 수정 → 고정 문항 재검증을 반복, 일본어 오류처럼 측정 없이는 드러나지 않는 문제를 발견·해결'))
       + bullet((15, '◦ (현장성) 6개 언어·사진 신고·길찾기를 하나의 서비스로 묶어 휴대폰·PC에서 검증하고 연수원 제도에 적용')))
# 현장 적용: 연수 활용, 체험평가, 사진
after('◦ 제조AI 교육센터 안내로봇에',
      bullet((15, '◦ AI 업무자동화 연수('), (18, '6회 운영·56명 수료'), (15, ')에서 W-SSUP 개발 사례를 "나도 만들 수 있다" 실전 사례로 활용'))
      + bullet((15, '◦ 개발 기간 동안 내부 직원 체험평가 의견을 상시 반영해 기능 개선'))
      + cap('그림 9. 현장 적용 사례') + pic('field'))

# ----- 항목에 맞게 배치 : '불편 → 한계 → 해결' 표는 해결 내용이므로 연구개발 내용 맨 앞으로 -----
capt = '【 연수생 불편 → 기존 방식의 한계 → W-SSUP 해결 】'
assert s.count(capt) == 1
k0 = s.rfind('<hp:p ', 0, s.index(capt)); k1 = s.index('</hp:p>', s.index('</hp:tbl>', k0)) + 7
moved = s[k0:k1]; assert moved.count('<hp:tbl ') == 1
s = s[:k0] + s[k1:]
before('□ 서비스 구성', head('□ 해결 방향 : 불편별 대응 기능') + moved)

# ----- 구현 화면(스크린샷) : 시스템 구성 그림 바로 뒤로 (서비스 구성 → 시스템 → 실제 화면) -----
capt2 = '【 구현 화면 : 웹 배포 완료, 실제 동작 화면 】'
assert s.count(capt2) == 1
k0 = s.rfind('<hp:p ', 0, s.index(capt2)); k1 = s.index('</hp:p>', s.index('</hp:tbl>', k0)) + 7
moved2 = s[k0:k1]; assert moved2.count('<hp:tbl ') == 1 and moved2.count('<hp:pic') == 3
s = s[:k0] + s[k1:]
moved2 = re.sub(r'<hp:linesegarray>.*?</hp:linesegarray>', '', moved2, flags=re.S)
# 구현 화면 표 폭 49167 → 본문 표 폭 49000 (오른쪽으로 삐져나옴 방지, 그림 15874는 칸 안에 그대로 들어감)
assert moved2.count('<hp:sz width="49167"') == 1 and moved2.count('cellSz width="16389"') == 3
moved2 = moved2.replace('<hp:sz width="49167"', '<hp:sz width="49000"')
for _w in ('16333', '16333', '16334'):
    moved2 = moved2.replace('cellSz width="16389"', f'cellSz width="{_w}"', 1)
SHOT = float(os.environ.get('SHOT', '1.0'))            # 스크린샷 3장 표 배율
if SHOT != 1.0:
    def _sc(m): return f'{m.group(1)}{round(int(m.group(2)) * SHOT)}{m.group(3)}{round(int(m.group(4)) * SHOT)}'
    # 사진 크기(가로·세로)와 칸·표 크기를 함께 줄임
    moved2 = re.sub(r'(<hp:(?:sz|curSz) width=")(\d+)(" (?:widthRelTo="ABSOLUTE" )?height=")(\d+)', _sc, moved2)
    moved2 = re.sub(r'(<hp:cellSz width=")(\d+)(" height=")(\d+)', _sc, moved2)
sysref = f'binaryItemIDRef="{imgs["system"][0]}"'
assert s.count(sysref) == 1
e = s.index('</hp:p>', s.index(sysref)) + 7
s = s[:e] + moved2 + s[e:]

# ----- 기대효과·활용방안 : 연구개발 내용(TALK·PICK·VIEW·관리자·검증)과 짝 맞춤 + 로드맵 그림 -----
k0 = s.rfind('<hp:p ', 0, s.index('□ 기대효과'))
kc = s.index('【 단계별 확산 로드맵 】')
k1 = s.index('</hp:p>', s.index('</hp:tbl>', kc)) + 7
old_seg = s[k0:k1]; assert old_seg.count('<hp:tbl ') == 1
new_seg = (head('□ 기대효과')
    + bullet((15, '◦ (과학·기술적 측면)'))
    + sub(' - (TALK) 분기형 선별 + 조건부 재확인 구조로 비용 절감·범위 밖 질문 안내 개선 확인(정확도 저하 관찰 안 됨)')
    + sub(' - (PICK) 세 점수 합산·근거 공개와 구성요소 제거 실험으로 설명 가능한 추천 제시')
    + sub(' - (검증) 개발/평가 분리·고정 문항 재검증·불리한 결과 공개의 공공 AI 검증 절차 확보')
    + bullet((15, '◦ (경제적·산업적 측면)'))
    + sub(' - (TALK) 반복 문의를 시간 제약 없이 6개 언어로 1차 응대, 모르는 질문은 담당자 연결')
    + sub(' - (PICK) 문장 한 줄로 223개 과정 중 맞는 과정과 추천 이유 확인')
    + sub(' - (VIEW) 사진 한 장 신고 + 자동 분류·전달로 신고 문턱 완화, 「위험신고119」 공식 채택')
    + sub(' - (관리자) 답 못한 질문을 모아 자료를 보완하는 선순환으로 응답 범위 지속 확대')
    + sub(' - (비용) 질문당 API 추정 비용 약 절반(공개 단가 기준, 160문항×2회 −50.5%), 자료가 늘수록 절감 확대')
    + blank()
    + head('□ 활용방안')
    + bullet((15, '◦ (적용 중) 「위험신고119」 사진+AI 신고 운영, 제조AI 교육센터 안내로봇에 W-SSUP 설계 모델 적용, AI 업무자동화 연수(6회·56명) 사례로 활용'))
    + bullet((15, '◦ (고도화) 운영 로그로 문의 감소·만족도 측정, 사람 정답셋 확대, 안내 자료 정기 보완'))
    + bullet((15, '◦ (로봇 연동) 안내로봇에 TALK·PICK·VIEW를 직접 연동해 음성 대화·과정 추천·길안내 제공'))
    + bullet((15, '◦ (타 기관 확산) 자료·과정·시설 정보만 바꿔 지방연수원 등에 적용'))
    + cap('그림 10. 단계별 확산 로드맵') + pic('roadmap'))
s = s[:k0] + new_seg + s[k1:]

# ---------- 5. 연구개발 필요성 맨 위 : 요약 박스 ----------
HDR = os.path.join(out, 'Contents', 'header.xml')
h = open(HDR, encoding='utf-8').read()
bf = re.search(r'<hh:borderFill id="21".*?</hh:borderFill>', h, re.S).group(0)
bf23 = (bf.replace('id="21"', 'id="23"').replace('width="0.15 mm" color="#999999"', 'width="0.3 mm" color="#000000"')
          .replace('faceColor="#E5E5E5"', 'faceColor="#F2F2F2"'))
lastbf = re.findall(r'<hh:borderFill id="\d+".*?</hh:borderFill>', h, re.S)[-1]
assert lastbf.startswith('<hh:borderFill id="22"')
h = h.replace(lastbf, lastbf + bf23).replace('<hh:borderFills itemCnt="22"', '<hh:borderFills itemCnt="23"')
c18 = re.search(r'<hh:charPr id="18".*?</hh:charPr>', h, re.S).group(0)
c15 = re.search(r'<hh:charPr id="15".*?</hh:charPr>', h, re.S).group(0)
c20 = c18.replace('id="18"', 'id="20"').replace('height="1100" textColor="#000000"', 'height="1200" textColor="#000000"')
c21 = c15.replace('id="15"', 'id="21"').replace('height="1100" textColor="#000000"', 'height="950" textColor="#000000"')
last = re.findall(r'<hh:charPr id="\d+".*?</hh:charPr>', h, re.S)[-1]
h = h.replace(last, last + c20 + c21).replace('<hh:charProperties itemCnt="20"', '<hh:charProperties itemCnt="22"')
open(HDR, 'w', encoding='utf-8').write(h)

first = '◦ 연수원 현장의 3대 불편을 AI 스마트비서'
lastt = '"What\'s up" in SSUP(SME Skill Up Platform)'
assert s.count(first) == 1 and s.count(lastt) == 1
a = s.rfind('<hp:p ', 0, s.index(first)); b = s.index('</hp:p>', s.index(lastt)) + 7
old = re.sub(r'<[^>]+>', '', s[a:b])
assert 'ZERO' in old and '추진 배경' not in old, old
def cp(runs): return P(28, runs)
inner = (cp([(20, '연수원 현장의 주요 불편사항을 AI 스마트비서 「W-SSUP」으로 해결 추진')])
         + cp([(15, '◦ (행정) 반복 문의가 많고, 업무시간 외에는 답변 공백')])
         + cp([(15, '◦ (과정) 223개 과정 중 나에게 맞는 과정 찾기 어려움')])
         + cp([(15, '◦ (현장) 넓은 캠퍼스 길찾기, 불편·위험 신고 번거로움')])
         + cp([(15, '◦ (기존) 등록된 질문만 답하고, 표현이 조금만 달라도 못 알아들음')])
         + cp([(15, '◦ (목표) TALK(행정) → PICK(과정) → VIEW(현장) 통합 「W-SSUP」 개발·현장 적용')])
         + cp([(21, '※ W-SSUP(왓썹) = "What\'s up" in SSUP (SME Skill Up Platform)')]))
W, H = 49000, 11800
tid = nid()
box = (f'<hp:p id="{nid()}" paraPrIDRef="27" styleIDRef="0" pageBreak="0" columnBreak="0" merged="0"><hp:run charPrIDRef="15">'
       f'<hp:tbl id="{tid}" zOrder="{200 + len(used) % 50}" numberingType="TABLE" textWrap="TOP_AND_BOTTOM" textFlow="BOTH_SIDES" lock="0" dropcapstyle="None" pageBreak="CELL" repeatHeader="0" rowCnt="1" colCnt="1" cellSpacing="0" borderFillIDRef="23" noAdjust="0">'
       f'<hp:sz width="{W}" widthRelTo="ABSOLUTE" height="{H}" heightRelTo="ABSOLUTE" protect="0"/>'
       f'<hp:pos treatAsChar="1" affectLSpacing="0" flowWithText="1" allowOverlap="0" holdAnchorAndSO="0" vertRelTo="PARA" horzRelTo="COLUMN" vertAlign="TOP" horzAlign="LEFT" vertOffset="0" horzOffset="0"/>'
       f'<hp:outMargin left="0" right="0" top="0" bottom="0"/><hp:inMargin left="1000" right="1000" top="600" bottom="600"/>'
       f'<hp:tr><hp:tc name="" header="0" hasMargin="1" protect="0" editable="0" dirty="0" borderFillIDRef="23">'
       f'<hp:subList id="" textDirection="HORIZONTAL" lineWrap="BREAK" vertAlign="CENTER" linkListIDRef="0" linkListNextIDRef="0" textWidth="0" textHeight="0" hasTextRef="0" hasNumRef="0">{inner}</hp:subList>'
       f'<hp:cellAddr colAddr="0" rowAddr="0"/><hp:cellSpan colSpan="1" rowSpan="1"/><hp:cellSz width="{W}" height="{H}"/>'
       f'<hp:cellMargin left="1000" right="1000" top="600" bottom="600"/></hp:tc></hp:tr></hp:tbl></hp:run><hp:run charPrIDRef="15"><hp:t/></hp:run></hp:p>')
s = s[:a] + box + blank() + s[b:]

# ---------- 6. 안쪽 표 : 회사 표 스타일 (맑은 고딕 11pt, 맨 위 굵은 선, 머리행 아래 이중선, 좌우 바깥 세로선 없음, 머리행 회색) ----------
import math
# ---- 맑은 고딕 글자 폭(em), 한글 PDF에서 실측 ----
_WT = {' ': 0.5, '·': 0.212, ',': 0.22, '.': 0.227, ':': 0.228, "'": 0.231, '(': 0.305, ')': 0.316, '"': 0.393, '/': 0.396,
       '-': 0.411, '–': 0.5, '$': 0.54, '【': 0.52, '】': 0.52, '「': 0.563, '」': 0.563, '~': 0.688, '×': 0.691, '+': 0.703,
       '%': 0.83, '→': 0.961, '−': 0.973, '◦': 0.974, '@': 1.0, '●': 1.0, '◐': 1.0, '□': 1.0, '①': 1.014, '②': 1.014,
       '③': 1.014, '④': 1.014, '⑤': 1.014, '⑥': 1.014, 'I': 0.268, 'i': 0.25, 'l': 0.25, 'j': 0.25, 'f': 0.3, 't': 0.33,
       'r': 0.35, 'W': 1.0, 'M': 0.92, 'm': 0.8, 'w': 0.72}
def wid(t):
    t = t.replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>')
    w = 0
    for ch in t:
        if ch in _WT: w += _WT[ch]
        elif '\uac00' <= ch <= '\ud7a3' or '\u3131' <= ch <= '\u318e': w += 1.0
        elif ch.isdigit(): w += 0.55
        elif 'A' <= ch <= 'Z': w += 0.64
        elif 'a' <= ch <= 'z': w += 0.5
        else: w += 0.6
    return w
def nlines(t, avail, fs=1100, safety=1.03, word=True):
    """한 문단의 줄 수 : 어절(띄어쓰기) 단위로 줄바꿈, 칸보다 긴 어절만 글자 단위로 끊김"""
    sp = wid(' ') * fs * safety
    n, line = 1, 0.0
    for wd in t.split(' '):
        if wd == '':
            line += sp; continue
        w = wid(wd) * fs * safety
        if line > 0 and line + sp + w > avail:
            n += 1; line = 0.0
        elif line > 0:
            line += sp
        if w > avail:
            n += math.ceil((line + w) / avail) - 1; line = (line + w) % avail
        else:
            line += w
    return n
TFS = 1100                       # 표 글자 크기 11pt
CMV = 280                        # 칸 위아래 여백(약 1 mm) : 글자가 선에 붙지 않게
def tbl_spans(s):
    st = [m.start() for m in re.finditer(r'<hp:tbl ', s)][1:]
    return [(a, s.index('</hp:tbl>', a) + 9) for a in st]
# 테두리 정의 9종을 맨 뒤에 차례로 추가
h = open(HDR, encoding='utf-8').read()
def mkbf(bid, top, bottom, left, right, face=None):
    def b(name, spec):
        typ, wdt = spec
        return f'<hh:{name}Border type="{typ}" width="{wdt}" color="#000000"/>'
    fill = f'<hc:fillBrush><hc:winBrush faceColor="{face}" hatchColor="#FF000000" alpha="0"/></hc:fillBrush>' if face else ''
    return (f'<hh:borderFill id="{bid}" threeD="0" shadow="0" centerLine="NONE" breakCellSeparateLine="0">'
            '<hh:slash type="NONE" Crooked="0" isCounter="0"/><hh:backSlash type="NONE" Crooked="0" isCounter="0"/>'
            + b('left', left) + b('right', right) + b('top', top) + b('bottom', bottom) + fill + '</hh:borderFill>')
THICK, THIN, DBL, NO = ('SOLID', '0.4 mm'), ('SOLID', '0.12 mm'), ('DOUBLE_SLIM', '0.5 mm'), ('NONE', '0.1 mm')
BF = {}; nxt = 24; add = ''
for kind, top, bottom, face in (('H', THICK, DBL, '#E5E5E5'), ('F', DBL, THIN, None), ('B', THIN, THIN, None), ('E', THIN, THIN, '#FDEBDD')):
    for pos, left, right in (('first', NO, THIN), ('mid', THIN, THIN), ('last', THIN, NO)):
        BF[(kind, pos)] = nxt; add += mkbf(nxt, top, bottom, left, right, face); nxt += 1
lastbf = re.findall(r'<hh:borderFill id="\d+".*?</hh:borderFill>', h, re.S)[-1]
assert lastbf.startswith('<hh:borderFill id="23"')
h = h.replace(lastbf, lastbf + add).replace('<hh:borderFills itemCnt="23"', f'<hh:borderFills itemCnt="{nxt - 1}"')
# 사진이 든 표는 그대로 두되 선만 검은 가는 선으로
for bid in ('21', '22'):
    bb = re.search(rf'<hh:borderFill id="{bid}".*?</hh:borderFill>', h, re.S).group(0)
    h = h.replace(bb, re.sub(r'width="0.15 mm" color="#999999"', 'width="0.12 mm" color="#000000"', bb))
open(HDR, 'w', encoding='utf-8').write(h)
# 표 안 문구 보완(13단계와 같은 취지) : 칸 너비 계산 전에 바꿔야 줄바꿈 계산이 맞음
for a_, b_ in [
    ('160문항×2회 (범위 밖 28문항×2회), 유의', '160문항×2회 (범위 밖 28문항×2회), 범위 밖 안내 유의(비용·응답은 평균 비교)'),
    ('사진 한 장 AI 분류', '사진 기반 AI 분류'),
    ('답 못한 질문을 모아 자료 보완(선순환)', '미응답 질의를 모아 자료 보완(선순환)'),
    ('자료에 없는 질문에 지어내지 않고 표준 안내(담당자 문의)로 답한 비율', '자료에 없는 질문에 임의 답변 없이 표준 안내·담당자 연결로 답한 비율'),
    ('범위 밖 질문 표준 안내 35/56건 → 56/56건', '범위 밖 질문 안내(표준 안내·담당자 연결) 35/56건 → 56/56건'),
    ('분야별 자료 선별(RAG)', '분야 분류 기반 자료 선별(RAG 방식)'),
    # 2026-12-22 재검토 : 99.6%는 24문항×15회가 아니라 245건 기준 / 사람 검수는 2인 채점
    ('외국어 질문 정답률 50.0% → 93.9%, 질문 언어로 답변 99.6%', '외국어 질문 정답률 50.0% → 93.9%, 질문 언어로 답변 99.6%(244/245건)'),
    ('사람 검수 2인, PICK 30명 등 소표본', '사람 2인 채점, PICK 30명 등 소표본'),
]:
    assert s.count(a_) == 1, a_
    s = s.replace(a_, b_)
report = []; nemph = 0
def _orphan1(t, avail, fs, safety):
    sp = wid(' ') * fs * safety; cur = 0.0; last = ''; n = 1
    for wd in t.split(' '):
        w = wid(wd) * fs * safety
        if cur > 0 and cur + sp + w > avail: n += 1; cur = 0.0; last = ''
        cur += (sp if cur > 0 else 0) + w; last = (last + ' ' + wd).strip()
    return n > 1 and wid(last) < min(5.5, 0.4 * avail / (fs * safety))
def _orphan(t, avail, fs=1100):
    # 한글 실제 글자 폭 오차(±5%)를 감안해 세 가지 폭으로 모두 확인
    return sum(_orphan1(t, avail, fs, sf) for sf in (0.98, 1.03, 1.08))
for a, b in reversed(tbl_spans(s)):
    tb = s[a:b]
    if '<hp:pic' in tb or 'borderFillIDRef="23"' in tb: continue
    tcs = re.findall(r'<hp:tc\b.*?</hp:tc>', tb, re.S)
    info = []
    for tc in tcs:
        c, r = map(int, re.search(r'colAddr="(\d+)" rowAddr="(\d+)"', tc).groups())
        cs, rs = map(int, re.search(r'colSpan="(\d+)" rowSpan="(\d+)"', tc).groups())
        w, hh_ = map(int, re.search(r'cellSz width="(\d+)" height="(\d+)"', tc).groups())
        ml, mr = map(int, re.search(r'cellMargin left="(\d+)" right="(\d+)"', tc).groups())
        paras = [''.join(re.findall(r'<hp:t>([^<]*)</hp:t>', q)) for q in re.findall(r'<hp:p .*?</hp:p>', tc, re.S)]
        info.append(dict(tc=tc, c=c, r=r, w=w, m=ml + mr, paras=paras))
        assert cs == 1 and rs == 1
    ncol = max(x['c'] for x in info) + 1; nrow = max(x['r'] for x in info) + 1
    W0 = [next(x['w'] for x in info if x['c'] == k) for k in range(ncol)]
    def lines(x, W):
        avail = W[x['c']] - x['m']
        return sum(nlines(p, avail) for p in x['paras'])
    def cost(W):
        rows = sum(max(lines(x, W) for x in info if x['r'] == r) for r in range(nrow))
        hdr = sum(lines(x, W) - len(x['paras']) for x in info if x['r'] == 0 or x['c'] == 0)   # 머리 칸·첫 칸이 끊기는 것이 가장 나쁨
        over = sum(1 for x in info for p_ in x['paras'] for wd in p_.split(' ') if wid(wd) * 1100 * 1.03 > W[x['c']] - x['m'])   # 칸보다 긴 어절(글자 단위로 끊김) 금지
        orph = sum(1 for x in info for p_ in x['paras'] if _orphan(p_, W[x['c']] - x['m']))   # 마지막 줄에 1~2글자만 남는 경우
        return (hdr, over, rows, sum(lines(x, W) for x in info), orph)
    # 머리 칸(과 첫 칸)이 한 줄에 들어가는 최소 폭부터 잡고 남는 폭을 나눔
    def need(x):
        w = 3500
        while any(nlines(p_, w - x['m']) > 1 for p_ in x['paras']) and w < 30000: w += 100
        return w
    minw = [max([3500] + [need(x) for x in info if x['c'] == c and (x['r'] == 0 or c == 0)]) for c in range(ncol)]
    TOT = sum(W0)
    if sum(minw) <= TOT:
        extra = [max(0, W0[c] - minw[c]) for c in range(ncol)]; rest = TOT - sum(minw); se = sum(extra) or 1
        Wst = [minw[c] + rest * extra[c] // se for c in range(ncol)]; Wst[-1] += TOT - sum(Wst)
    else:
        minw = [3500] * ncol; Wst = W0[:]
    def climb(W):
        best = cost(W); improved = True
        while improved:
            improved = False
            for i in range(ncol):
                for j in range(ncol):
                    if i == j: continue
                    for k in (2000, 1000, 500, 250, 100):
                        Vv = W[:]; Vv[i] += k; Vv[j] -= k
                        if Vv[j] < minw[j]: continue
                        cv = cost(Vv)
                        if cv < best: W, best, improved = Vv, cv, True
        return W, best
    W, best = min((climb(W0[:]), climb(Wst[:])), key=lambda t: t[1])   # 두 출발점에서 각각 다듬고 더 나은 쪽
    # 줄 수는 그대로(전체 +1줄까지) 두고, 마지막 줄에 1~2글자만 남는 칸을 줄이는 폭 조정
    improved = True
    while improved and best[4] > 0:
        improved = False
        for i in range(ncol):
            for j in range(ncol):
                if i == j: continue
                for k in range(100, 4100, 100):
                    Vv = W[:]; Vv[i] += k; Vv[j] -= k
                    if Vv[j] < minw[j]: continue
                    cv = cost(Vv)
                    if cv[:3] <= best[:3] and cv[3] <= best[3] + 1 and cv[4] < best[4]:
                        W, best, improved = Vv, cv, True
    # W-SSUP 최종 줄 강조(연한 주황 바탕 + 굵게) : 그래프의 '주황 = W-SSUP'과 맞춤
    EMPH = {('조건', 'D'), ('방식', 'R3 하이브리드(최종)')}
    head0 = next(x['paras'][0] for x in info if x['r'] == 0 and x['c'] == 0)
    emph_rows = {x['r'] for x in info if x['c'] == 0 and x['r'] > 0 and (head0, x['paras'][0]) in EMPH}
    nemph += len(emph_rows)
    newh = {}
    for r in range(nrow):
        L = max(lines(x, W) for x in info if x['r'] == r)
        newh[r] = max(1700 if r == 0 else 1900, round(TFS + TFS * 1.4 * (L - 1) + 2 * CMV + 40))
    nt = tb
    for x in info:
        kind = 'H' if x['r'] == 0 else ('F' if x['r'] == 1 else 'B')
        if x['r'] in emph_rows: kind = 'E'
        pos = 'first' if x['c'] == 0 else ('last' if x['c'] == ncol - 1 else 'mid')
        tc2 = re.sub(r'cellSz width="\d+" height="\d+"', f'cellSz width="{W[x["c"]]}" height="{newh[x["r"]]}"', x['tc'])
        tc2 = re.sub(r'<hp:linesegarray>.*?</hp:linesegarray>', '', tc2, flags=re.S)
        tc2 = re.sub(r'(<hp:tc [^>]*borderFillIDRef=")\d+(")', rf'\g<1>{BF[(kind, pos)]}\2', tc2, count=1)
        tc2 = re.sub(r'(<hp:cellMargin left="\d+" right="\d+" top=")\d+(" bottom=")\d+', rf'\g<1>{CMV}\g<2>{CMV}', tc2)
        tc2 = tc2.replace('charPrIDRef="12"', 'charPrIDRef="15"').replace('charPrIDRef="13"', 'charPrIDRef="18"')
        if x['r'] in emph_rows: tc2 = tc2.replace('charPrIDRef="15"', 'charPrIDRef="18"')
        assert x['tc'] in nt
        nt = nt.replace(x['tc'], tc2, 1)
    nt = re.sub(r'(<hp:sz width="\d+" widthRelTo="\w+" height=")\d+(")', lambda m: m.group(1) + str(sum(newh.values())) + m.group(2), nt, count=1)
    s = s[:a] + nt + s[b:]
    report.append((info[0]['paras'][0][:8], W0, W, cost(W0), best))
for r in reversed(report): print('표', r)
print('강조 줄', nemph)
assert nemph == 2

# ---------- 7. 쪽번호 + 제목·그림 제목이 페이지 끝에 혼자 남지 않게 ----------
colpr = '<hp:ctrl><hp:colPr id="" type="NEWSPAPER" layout="LEFT" colCount="1" sameSz="1" sameGap="0"/></hp:ctrl>'
assert s.count(colpr) == 1 and 'pageNum' not in s
s = s.replace(colpr, colpr + '<hp:ctrl><hp:pageNum pos="BOTTOM_CENTER" formatType="DIGIT" sideChar="-"/></hp:ctrl>')
h = open(HDR, encoding='utf-8').read()
newpp = ''
for src_id, new_id in (('0', '31'), ('26', '32')):
    pp = re.search(rf'<hh:paraPr id="{src_id}".*?</hh:paraPr>', h, re.S).group(0)
    np_ = pp.replace(f'id="{src_id}"', f'id="{new_id}"', 1).replace('keepWithNext="0"', 'keepWithNext="1"').replace('keepLines="0"', 'keepLines="1"')
    assert 'keepWithNext="1"' in np_
    newpp += np_
lastpp = re.findall(r'<hh:paraPr id="\d+".*?</hh:paraPr>', h, re.S)[-1]
assert 'id="30"' in lastpp[:20]
h = h.replace(lastpp, lastpp + newpp).replace('<hh:paraProperties itemCnt="31"', '<hh:paraProperties itemCnt="33"')
open(HDR, 'w', encoding='utf-8').write(h)
def keep(m):
    body = m.group(0)
    t_ = ''.join(re.findall(r'<hp:t>([^<]*)</hp:t>', body))
    if m.group(1) == '0' and t_.startswith('□'): return body.replace('paraPrIDRef="0"', 'paraPrIDRef="31"', 1)
    if m.group(1) == '26' and t_.startswith('【'): return body.replace('paraPrIDRef="26"', 'paraPrIDRef="32"', 1)
    return body
s = re.sub(r'<hp:p [^>]*paraPrIDRef="(0|26)"[^>]*>(?:(?!<hp:p ).)*?</hp:p>', keep, s, flags=re.S)
print('keep: 제목', s.count('paraPrIDRef="31"'), '그림·표 제목', s.count('paraPrIDRef="32"'))
# 짧은 묶음(□ 제목 + 아래 글 9줄 이하)은 쪽이 바뀌어도 갈라지지 않게 서로 붙임
h = open(HDR, encoding='utf-8').read(); newpp = ''
for src_id, new_id in (('24', '33'), ('25', '34')):
    pp = re.search(rf'<hh:paraPr id="{src_id}".*?</hh:paraPr>', h, re.S).group(0)
    newpp += pp.replace(f'id="{src_id}"', f'id="{new_id}"', 1).replace('keepWithNext="0"', 'keepWithNext="1"').replace('keepLines="0"', 'keepLines="1"')
lastpp = re.findall(r'<hh:paraPr id="\d+".*?</hh:paraPr>', h, re.S)[-1]
assert 'id="32"' in lastpp[:20]
h = h.replace(lastpp, lastpp + newpp).replace('<hh:paraProperties itemCnt="33"', '<hh:paraProperties itemCnt="35"')
open(HDR, 'w', encoding='utf-8').write(h)
ngrp = 0; pos = 0
while True:
    m = re.search(r'<hp:p [^>]*paraPrIDRef="31"[^>]*>.*?</hp:p>', s[pos:], re.S)
    if not m: break
    k = pos + m.end(); items = []
    while True:
        m2 = re.match(r'<hp:p [^>]*paraPrIDRef="(\d+)"[^>]*>.*?</hp:p>', s[k:], re.S)
        if not m2 or m2.group(1) not in ('24', '25') or '<hp:tbl' in m2.group(0) or '<hp:pic' in m2.group(0): break
        items.append((k, k + m2.end(), m2.group(1))); k += m2.end()
    if 2 <= len(items) <= 9:
        for a_, b_, pid in reversed(items[:-1]):      # 마지막 줄은 붙이지 않음
            s = s[:a_] + s[a_:b_].replace(f'paraPrIDRef="{pid}"', f'paraPrIDRef="{33 if pid == "24" else 34}"', 1) + s[b_:]
        ngrp += 1
    pos = k
print('한 쪽에 묶은 묶음', ngrp)


# ---------- 8. 바깥 내용 칸 4개 : 예전에 저장된 높이가 최소 높이로 남아 빈 공간이 생김 → 내용에 맞춰 늘도록 ----------
for row in (8, 10, 12, 14):
    pat = rf'(<hp:cellAddr colAddr="0" rowAddr="{row}"/><hp:cellSpan colSpan="\d+" rowSpan="1"/><hp:cellSz width="\d+" height=")(\d+)(")'
    assert len(re.findall(pat, s)) == 1, row
    s = re.sub(pat, r'\g<1>2000\g<3>', s)

# ---------- 9. 안쪽 표·요약 박스 : 어절(단어) 단위 줄 나눔 (한글에서 KEEP_WORD=글자, BREAK_WORD=어절) ----------
h = open(HDR, encoding='utf-8').read(); newpp = ''
for src_id, new_id in (('28', '35'), ('29', '36')):
    pp = re.search(rf'<hh:paraPr id="{src_id}".*?</hh:paraPr>', h, re.S).group(0)
    np_ = pp.replace(f'id="{src_id}"', f'id="{new_id}"', 1).replace('breakNonLatinWord="KEEP_WORD"', 'breakNonLatinWord="BREAK_WORD"')
    assert 'BREAK_WORD' in np_
    newpp += np_
lastpp = re.findall(r'<hh:paraPr id="\d+".*?</hh:paraPr>', h, re.S)[-1]
assert 'id="34"' in lastpp[:20]
h = h.replace(lastpp, lastpp + newpp).replace('<hh:paraProperties itemCnt="35"', '<hh:paraProperties itemCnt="37"')
open(HDR, 'w', encoding='utf-8').write(h)
nchg = 0
for a, b in reversed(tbl_spans(s)):
    tb = s[a:b]
    if '<hp:pic' in tb: continue
    nt = tb.replace('paraPrIDRef="28"', 'paraPrIDRef="35"').replace('paraPrIDRef="29"', 'paraPrIDRef="36"')
    nchg += tb.count('paraPrIDRef="28"') + tb.count('paraPrIDRef="29"')
    s = s[:a] + nt + s[b:]
print('어절 단위로 바꾼 표 문단', nchg)

# ---------- 10. 소제목(□) 12pt 굵게 : 새 글자 모양 22를 맨 뒤에 추가해 제목 문단에만 적용 ----------
h = open(HDR, encoding='utf-8').read()
c18 = re.search(r'<hh:charPr id="18".*?</hh:charPr>', h, re.S).group(0)
c22 = c18.replace('id="18"', 'id="22"', 1).replace('height="1100"', 'height="1200"', 1)
assert 'height="1200"' in c22
lastc = re.findall(r'<hh:charPr id="\d+".*?</hh:charPr>', h, re.S)[-1]
assert lastc.startswith('<hh:charPr id="21"')
h = h.replace(lastc, lastc + c22).replace('<hh:charProperties itemCnt="22"', '<hh:charProperties itemCnt="23"')
open(HDR, 'w', encoding='utf-8').write(h)
def big(m):
    t_ = ''.join(re.findall(r'<hp:t>([^<]*)</hp:t>', m.group(0)))
    return m.group(0).replace('charPrIDRef="18"', 'charPrIDRef="22"') if t_.startswith('□') else m.group(0)
s = re.sub(r'<hp:p [^>]*paraPrIDRef="31"[^>]*>(?:(?!<hp:p ).)*?</hp:p>', big, s, flags=re.S)
print('12pt 소제목', s.count('charPrIDRef="22"'))

# ---------- 11. 회사 보고서 글머리 체계 : □ → ' ◦'(1칸) → '   -'(3칸), 내어쓰기도 기호 뒤에 맞춤 ----------
IND = {'24': 2020, '33': 2020, '25': 2780, '34': 2780}   # ◦ 줄 / - 줄 내어쓰기(HWPUNIT, 11pt 기준)
nb = {'o': 0, 'd': 0}
def lead(m):
    p_ = m.group(0)
    i_ = p_.find('<hp:t>') + 6
    if p_[i_:].startswith('◦'):
        nb['o'] += 1; return p_[:i_] + ' ' + p_[i_:]
    if p_[i_:].startswith(' - '):
        nb['d'] += 1; return p_[:i_] + '  ' + p_[i_:]
    return p_
s = re.sub(r'<hp:p [^>]*paraPrIDRef="(?:24|25|33|34)"[^>]*>(?:(?!<hp:p ).)*?</hp:p>', lead, s, flags=re.S)
h = open(HDR, encoding='utf-8').read()
for pid, v in IND.items():
    blk = re.search(rf'<hh:paraPr id="{pid}".*?</hh:paraPr>', h, re.S).group(0)
    nbk = re.sub(r'<hc:intent value="-?\d+"', f'<hc:intent value="-{v}"', blk)
    assert nbk != blk or f'value="-{v}"' in blk
    h = h.replace(blk, nbk)
open(HDR, 'w', encoding='utf-8').write(h)
print('글머리 들여쓰기 ◦', nb['o'], '-', nb['d'])

# ---------- 11-2. 표 정렬 : 회사 보고서 방식 (짧은 이름·숫자·판단 = 가운데, 문장 = 양쪽 정렬), 머리행은 가운데 ----------
# 회사 보고서(제조AI 인력양성 추진계획) 표 안 정렬 분석 : 머리행·첫 열·짧은 단어 = 가운데, 문장·글머리 설명 = 양쪽 정렬
h = open(HDR, encoding='utf-8').read()
pp35 = re.search(r'<hh:paraPr id="35".*?</hh:paraPr>', h, re.S).group(0)
pp37 = pp35.replace('id="35"', 'id="37"', 1).replace('<hh:align horizontal="LEFT"', '<hh:align horizontal="JUSTIFY"', 1)
assert 'JUSTIFY' in pp37
lastpp = re.findall(r'<hh:paraPr id="\d+".*?</hh:paraPr>', h, re.S)[-1]
assert 'id="36"' in lastpp[:20]
h = h.replace(lastpp, lastpp + pp37).replace('<hh:paraProperties itemCnt="37"', '<hh:paraProperties itemCnt="38"')
open(HDR, 'w', encoding='utf-8').write(h)
LONG = 16   # 이 글자 수를 넘는 칸이 있는 열은 문장 열(양쪽 정렬)
nal = 0; decided = []
for m_ in list(re.finditer(r'【 ([^】]*?) 】', s)):
    ta = s.find('<hp:tbl ', m_.end())
    if ta < 0 or ta - m_.end() > 600: continue          # 제목 바로 뒤에 표가 있는 경우만(그림 제외)
    tb_ = s.index('</hp:tbl>', ta) + 9
    t_ = s[ta:tb_]
    if '<hp:pic' in t_ or '<hp:tbl ' in t_[8:]: continue
    cells = []
    for c in re.findall(r'<hp:tc .*?</hp:tc>', t_, re.S):
        col, row = map(int, re.search(r'colAddr="(\d+)" rowAddr="(\d+)"', c).groups())
        tx = ''.join(re.findall(r'<hp:t>([^<]*)</hp:t>', c))
        cells.append((col, row, tx))
    ncol = max(c for c, r, x in cells) + 1
    mode = {c: ('J' if any(len(x) > (24 if c == 0 else LONG) for cc, r, x in cells if cc == c and r > 0) else 'C') for c in range(ncol)}   # 첫 열(항목명)은 더 길어야 문장으로 봄
    if m_.group(1).startswith('TALK 4개 구성 비교'): mode[1] = 'C'   # 구성 이름 열
    decided.append((m_.group(1)[:16], ''.join(mode[c] for c in range(ncol))))
    def fix(m):
        global nal
        c = m.group(0)
        col, row = map(int, re.search(r'colAddr="(\d+)" rowAddr="(\d+)"', c).groups())
        want = '36' if row == 0 or mode[col] == 'C' else '37'
        n_ = re.sub(r'paraPrIDRef="(?:28|29|35|36|37)"', f'paraPrIDRef="{want}"', c)
        nal += n_ != c
        return n_
    t_ = re.sub(r'<hp:tc .*?</hp:tc>', fix, t_, flags=re.S)
    s = s[:ta] + t_ + s[tb_:]
print('정렬을 바꾼 칸', nal)
for d_ in decided: print('   ', d_)

# ---------- 12. 핵심 수치 굵게 (본문 ◦·- 문단만, 표 제외) ----------
BOLD = ['88.3% → 95.0%', '73.3% → 100%', 'R1 63.0% → R3 82.5%', 'R1 40.4% → R3 70.4%']   # 나머지 핵심 수치는 원문에서 이미 굵게
nbold = 0
for t_ in BOLD:
    pat = re.compile(r'(<hp:p [^>]*paraPrIDRef="(?:24|25|33|34)"[^>]*>(?:(?!<hp:p ).)*?)<hp:run charPrIDRef="15"><hp:t>([^<]*?)' + re.escape(t_) + r'([^<]*)</hp:t></hp:run>', re.S)
    m = pat.search(s)
    assert m, t_
    rep = m.group(1) + (f'<hp:run charPrIDRef="15"><hp:t>{m.group(2)}</hp:t></hp:run>' if m.group(2) else '') \
        + f'<hp:run charPrIDRef="18"><hp:t>{t_}</hp:t></hp:run>' + (f'<hp:run charPrIDRef="15"><hp:t>{m.group(3)}</hp:t></hp:run>' if m.group(3) else '')
    s = s[:m.start()] + rep + s[m.end():]; nbold += 1
print('굵게 처리한 핵심 수치', nbold)

# ---------- 13. 2026-12-21 최종 보완(GPT 검토 반영, 원자료 대조) : 문체 정제·기준 명시·선정 근거 ----------
def R(t): return f'<hp:t>{t}</hp:t>'
POL = [
    # 문체 : 구어체 → 보고서 문체
    (R('◦ (기존) 등록된 질문만 답하고, 표현이 조금만 달라도 못 알아들음'), R('◦ (기존) 등록된 질문만 답하고, 질문 표현이 달라지면 인식하지 못함')),
    ('모르는 질문은 지어내지 않기', '근거 부족 시 임의 답변 방지'),
    ('사진 한 장으로 끝나는 불편·위험 신고', '사진 기반 불편·위험 간편 신고'),
    ('□ TALK 성능 : 비용·시간 절감, 모르는 질문은 지어내지 않음', '□ TALK 성능 : 비용·시간 절감, 근거 없는 질문은 임의 답변 대신 안내'),
    ('□ 다국어 성능 : 측정으로 문제를 찾아 해결', '□ 다국어 성능 : 성능 측정 기반 오류 분석 및 개선'),
    ('재검증·불리한 결과 공개의 공공 AI 검증 절차 확보', '재검증·연구 한계를 명시한 공공 AI 검증 절차 마련'),
    (R(' ◦ 외국어 질문 잘못된 거절 해결 : 정답률 '), R(' ◦ 외국어 질의 오거절 개선 : 정답률 ')),
    (R(" ◦ 수정 후 생긴 '한국어로 답하는' 부작용도 해결 : 질문 언어 답변 "), R(' ◦ 수정 후 생긴 언어 불일치 현상 개선 : 질문 언어 답변 ')),
    ('<hp:run charPrIDRef="18"><hp:t>85.0% → 99.6%</hp:t></hp:run>', '<hp:run charPrIDRef="18"><hp:t>85.0% → 99.6%</hp:t></hp:run><hp:run charPrIDRef="15"><hp:t>(245건 중 244건)</hp:t></hp:run>'),
    ('(VIEW) 사진 한 장 신고 + 자동', '(VIEW) 사진 기반 간편 신고 + 자동'),
    ('(관리자) 답 못한 질문을 모아', '(관리자) 미응답 질의를 모아'),
    # 정확성 : 범위 밖 판정 기준(표준 안내 또는 담당자 연결), 일반화 범위, RAG 구조
    (" ◦ 통계 : 부트스트랩 2,000회 95% 신뢰구간, 구간이 0을 포함하지 않으면 '유의'", " ◦ 통계 : 문항 단위 부트스트랩 2,000회(반복 측정은 문항별 묶음) 95% 신뢰구간, 0 미포함 시 '유의'"),
    (R(' ◦ 운영 D vs 초기 A : 범위 밖 질문 표준 안내 '), R(' ◦ 운영 D vs 초기 A : 범위 밖 질문 안내 ')),
    ('자료가 늘수록 절감 확대', '자료 규모 확대 시 절감 폭 증가 경향(4단계 실험 범위)'),
    # 분모 병기 (원자료 : 사람 검수 R1은 추천 결과가 있는 9명, AI 판정 R1은 29명)
    ('1순위 적절 R1 44.4% → R3 80.0% (소표본, 방향 확인 수준)', '1순위 적절 R1 44.4%(4/9명) → R3 80.0%(8/10명) (소표본, 방향 확인 수준)'),
    (R('R1 55.2% → R3 90.0%'), R('R1 55.2%(16/29명) → R3 90.0%(27/30명)')),
    # 현장 성과 : 기여 범위 구분
    (R(' ◦ 연수원 「위험신고119」 시행계획(2026.10.26.)에 W-SSUP 사진+AI 신고 방식 '), R(' ◦ (직접 적용) 연수원 「위험신고119」 시행계획(2026.10.26.)에 W-SSUP 사진+AI 신고 방식 ')),
    (R(' ◦ 위험요인 '), R(' ◦ (연계 성과) 위험요인 ')),
    ('◦ 제조AI 교육센터 안내로봇에 W-SSUP 서비스 설계 모델 적용(코드 연동 아님)', '◦ (기술 확산) 제조AI 교육센터 안내로봇에 W-SSUP 서비스 설계 모델 반영(코드 연동 아님)'),
    (R(' ◦ AI 업무자동화 연수('), R(' ◦ (교육 확산) AI 업무자동화 연수(')),
]
for a_, b_ in POL:
    assert s.count(a_) == 1, a_
    s = s.replace(a_, b_)
def ins_after(anchor, xml):
    global s
    assert s.count(anchor) == 1, anchor
    k = s.index(anchor); e = s.index('</hp:p>', k) + 7
    s = s[:e] + xml + s[e:]
def sub2(t): return P(25, [(15, '   - ' + t)])
def bul2(*runs): return P(24, [(runs[0][0], ' ' + runs[0][1])] + list(runs[1:]))
# 통계 : 반복 측정 처리
# TALK : B 대비 D 선정 근거 (D−B 정확도 차이는 검정하지 않음)
ins_after('C는 가장 저렴하지만', sub2('B 대비 D : 추정 비용 −48%, 응답 +0.13초 → 운영 방식으로 선정(정확도 차이 미검정)'))
# (상위 3개 보조 지표 r3-ablation-k3.json 은 포스터와 맞추기 위해 보고서에는 넣지 않고 발표 질의응답용으로 둠)
# PICK : 이력 가중치 유지 근거 — r3-ablation.json (개발 50명·평가 30명)
ins_after('98%가 선행연구 태그(R1)보다 높음', bul2((15, '◦ 이력 점수 유지 : 개발 50명에서 정한 가중치를 평가에 고정 적용, 이력 제거 효과는 개발 −1.3%p·평가 +1.5%p로 모두 유의하지 않음 → 실제 수강이력으로 추가 검증')))
_m = re.search(r'<hp:p [^>]*>(?:(?!<hp:p ).)*?<hp:t>   - 불리한 결과도 그대로 공개</hp:t>.*?</hp:p>', s, re.S)
assert _m and s.count('불리한 결과도 그대로 공개') == 1
s = s[:_m.start()] + s[_m.end():]   # 메타 문구 삭제(GPT 최종 교정)
print('최종 보완', len(POL), '곳 + 3줄 추가 + 1줄 삭제')

# ---------- 14. 2026-12-21 회사 보고서 글 양식 : ◦ 줄은 '(키워드) 내용', 정의·기준·출처는 '*' 작은 글씨 주석 ----------
# 회사 보고서 분석 : ◦ 94줄 중 90줄이 '(키워드)'로 시작, 정의·출처는 '* …' 본문의 약 80% 크기(맑은 고딕)
KW = [
    ('전체 자료 입력(W-SSUP 초기 버전) : ', '(전체 자료 입력) W-SSUP 초기 버전, '),
    ('선행연구 방식을 적용한 1차 분기형 : ', '(1차 분기형) 선행연구 방식 적용, '),
    ('PC·휴대폰 겸용', '(구성) PC·휴대폰 겸용'),
    ('필요한 분야 자료만', '(분기형 선별) 필요한 분야 자료만'),
    ('분류 실패로 인한', '(조건부 재확인) 분류 실패로 인한'),
    ('2026 연간과정 223개', '(과정 DB) 2026 연간과정 223개'),
    ('점수식 : ', '(점수식) '),
    ('가중치 : ', '(가중치) '),
    ('조감도 위 건물별', '(길찾기) 조감도 위 건물별'),
    ('사진 신고 : ', '(사진 신고) '),
    ('실제 연수생 데이터 대신', '(평가 데이터) 실제 연수생 대신'),
    ('공정성 : ', '(공정성) '),
    ('통계 : ', '(통계) '),
    ('사람 확인 : ', '(사람 확인) '),
    ('TALK 비교 조건 : ', '(TALK 비교 조건) '),
    ('운영 D vs 초기 A : ', '(운영 D vs 초기 A) '),
    ('추가 검증</hp:t>', '(추가 검증) 사람 채점·부작용 수정·자료 확대 실험</hp:t>'),
    ('외국어 질의 오거절 개선 : 정답률 ', '(오거절 개선) 외국어 질의 정답률 '),
    ('수정 후 생긴 언어 불일치 현상 개선 : 질문 언어 답변 ', '(언어 불일치 개선) 질문 언어로 답변 '),
    ('6개 언어 비교(20문항×6개 언어×3회) : ', '(6개 언어 비교) 20문항×6개 언어×3회, '),
    ('베트남어 추가 : ', '(베트남어 추가) '),
    ('신규 사용자(이력 없음 10명) : ', '(신규 사용자) 이력 없음 10명, '),
    ('이력 있는 사용자(20명) : ', '(이력 있는 사용자) 20명, '),
    ('사람 블라인드 검수(10명) : ', '(사람 블라인드 검수) 10명, '),
    ('AI 판정자 검수(현재 서비스, 독립 30명, 3회 다수결) : ', '(AI 판정자 검수) 현재 서비스, 독립 30명·3회 다수결, '),
    ('가중치 민감도(66개 조합) : 독립 30명에서 ', '(가중치 민감도) 66개 조합 중 독립 30명에서 '),
    ('이력 점수 유지 : ', '(이력 점수 유지) '),
    ('VIEW 기능 점검 ', '(VIEW 기능) 점검 '),
    ('자동 회귀 테스트 ', '(안정성) 자동 회귀 테스트 '),
    ('실제 API 키 노출 0건', '(보안·검증) 실제 API 키 노출 0건'),
    ('개발 기간 동안 내부 직원 체험평가 의견을', '(내부 체험평가) 개발 기간 동안 직원 의견을'),
]
for a_, b_ in KW:
    a2 = '<hp:t> ◦ ' + a_
    assert s.count(a2) == 1, a_
    s = s.replace(a2, '<hp:t> ◦ ' + b_)
# 본문 줄 끝 1~2글자 방지(글자 단위 줄바꿈, 폭 모델 0.98/1.03/1.08) : 뜻은 그대로, 단어만 줄여 한 줄 또는 넉넉한 두 줄로
FIT = [
    ('직무 태그 14종 부여 (중간 58개 → 전체)', '직무 태그 14종 부여(중간 58개 → 전체)'),
    ('평가용 문항·가상 학습자 사용 (개인정보 보호)', '평가용 문항·가상 학습자 사용(개인정보 보호)'),
    ("(통계) 문항 단위 부트스트랩 2,000회(반복 측정은 문항별 묶음) 95% 신뢰구간", "(통계) 문항별 부트스트랩 2,000회(반복 측정 묶음) 95% 신뢰구간"),
    ('(연구지도) 지도교수 정기 Zoom 연구지도 ', '(연구지도) 지도교수 Zoom 지도 '),
    ('(사람 블라인드 검수) 10명, 1순위 적절 R1 44.4%(4/9명) → R3 80.0%(8/10명) (소표본, 방향 확인 수준)', '(사람 블라인드 검수) 10명, 1순위 적절 R1 44.4%(4/9명) → R3 80.0%(8/10명), 소표본'),
    ('(보안·검증) 실제 API 키 노출 0건, 핵심 수치 37개 원자료 기반 교차검증 및 산출 기준 확인', '(보안·검증) 실제 API 키 노출 0건, 핵심 수치 37개 원자료 교차검증·산출 기준 확인'),
    ('(직접 적용) 연수원 「위험신고119」 시행계획(2026.10.26.)에 W-SSUP 사진+AI 신고 방식 ', '(직접 적용) 「위험신고119」 시행계획(2026.10.26.)에 W-SSUP 사진+AI 신고 '),
    ('자동–사람 채점 일치 93.5%(77개 중 72개)', '자동–사람 일치 93.5%(72/77개)'),
    ("(구조 설계) 재확인 없이 분기형 선별만 쓰면(C) 비용은 가장 낮지만 정확도가 90.0%로 하락", "(구조 설계) 분기형 선별만 쓰면(C) 비용은 최저지만 정확도 90.0%로 하락"),
    (', 비용·속도·정확도의 균형점 확인', ', 비용·속도·정확도 균형 확인'),
    ('(VIEW) 사진 기반 간편 신고 + 자동 분류·전달로 신고 문턱 완화', '(VIEW) 사진 기반 간편 신고·자동 분류로 신고 문턱 완화'),
    # 2026-12-22 원자료 재대조 : 34%는 기본 자료 기준, 3.7배 확대 시 10%(kb-size-results.json) / 160문항에 외국어 10문항 포함 / 언어 일치 전후 분모가 다름(zh-after 51/60, langfix-after 244/245)
    ('자료 약 3.7배 확대 시 분기형 비용은 전체 자료 입력의 34% → 확장할수록 유리', '자료 약 3.7배 확대 시 분기형 비용은 전체 자료 입력 대비 34% → 10%로 감소'),
    ('(한국어 160문항×4개 조건×2회 = 1,280회)', '(160문항×4개 조건×2회 = 1,280회)'),
    ('<hp:t>85.0% → 99.6%</hp:t>', '<hp:t>85.0%(60건 중 51건) → 99.6%</hp:t>'),
]
for a_, b_ in FIT:
    assert s.count(a_) == 1, a_
    s = s.replace(a_, b_)
# 2026-12-22 업무보고(기획관리이사 소관) 벤치마킹 : □ 제목은 결론 문장, 시사점은 '▶' 줄
HEADS = [
    ('□ 서비스 구성', '□ 서비스 구성 : 웹 1개에 TALK·PICK·VIEW·관리자 통합'),
    ('□ 검증 방법', '□ 검증 방법 : 개발/평가 분리·통계 검정·사람 검수로 공정성 확보'),
    ('□ 핵심 성과 요약', '□ 핵심 성과 요약 : 실험 3개 분야 개선, 현장 제도 공식 채택'),
    ('□ VIEW·서비스 안정성', '□ VIEW·서비스 안정성 : 기능 점검 30/31, 회귀 테스트 98/98 통과'),
    ('□ 현장 운영 성과 (AI 성능 실험과 별개)', '□ 현장 운영 성과 : 「위험신고119」 공식 채택 (AI 성능 실험과 별개)'),
    ('□ 중간보고 이슈 해결 결과', '□ 중간보고 이슈 해결 : 6건 모두 대응·개선'),
    ('□ 종합 고찰', '□ 종합 고찰 : 조건부 구조와 문장형 요구 반영이 성능 향상의 핵심'),
]
for a_, b_ in HEADS:
    assert s.count(f'<hp:t>{a_}</hp:t>') == 1, a_
    s = s.replace(f'<hp:t>{a_}</hp:t>', f'<hp:t>{b_}</hp:t>')
_m = re.search(r'<hp:t> ◦ </hp:t></hp:run><hp:run charPrIDRef="\d+"><hp:t>\(의미\)</hp:t></hp:run>', s)
assert _m and s.count('<hp:t>(의미)</hp:t>') == 1
s = s[:_m.start()] + '<hp:t> ▶</hp:t></hp:run>' + s[_m.end():]
print('업무보고 벤치마킹 : □ 결론형 제목', len(HEADS), '곳, ▶ 시사점 1줄')
NOTE = ['Hit@5 : 상위', '비교 방식 : R1', '서비스 화면에는 상위 3개', 'NDCG@5 : 상위 5개 추천에서', '비용은 공개 단가 기준',
        '11건은 W-SSUP 연계', '같은 20문항으로 다시', '사용자 만족도는 실제 운영', '평가 사진에 맞춘 수정']
h = open(HDR, encoding='utf-8').read()
c15 = re.search(r'<hh:charPr id="15".*?</hh:charPr>', h, re.S).group(0)
c23 = c15.replace('id="15"', 'id="23"', 1).replace('height="1100"', 'height="900"', 1)   # 9pt (회사 보고서 주석 비율 약 0.8)
lastc = re.findall(r'<hh:charPr id="\d+".*?</hh:charPr>', h, re.S)[-1]
assert lastc.startswith('<hh:charPr id="22"')
h = h.replace(lastc, lastc + c23).replace('<hh:charProperties itemCnt="23"', '<hh:charProperties itemCnt="24"')
NI = 2920   # '    * ' 9pt 폭에 맞춘 내어쓰기
lastpp = re.findall(r'<hh:paraPr id="\d+".*?</hh:paraPr>', h, re.S)[-1]
assert 'id="37"' in lastpp[:20]
addpp = ''
for src, dst in (('25', '38'), ('34', '39')):
    b = re.search(rf'<hh:paraPr id="{src}".*?</hh:paraPr>', h, re.S).group(0)
    b = b.replace(f'id="{src}"', f'id="{dst}"', 1).replace('<hc:intent value="-2780"', f'<hc:intent value="-{NI}"')
    assert f'value="-{NI}"' in b
    addpp += b
h = h.replace(lastpp, lastpp + addpp).replace('<hh:paraProperties itemCnt="38"', '<hh:paraProperties itemCnt="40"')
open(HDR, 'w', encoding='utf-8').write(h)
for k_ in NOTE:
    ms = [m for m in re.finditer(r'<hp:p [^>]*>(?:(?!<hp:p ).)*?</hp:p>', s, re.S) if '<hp:t>   - ' + k_ in m.group(0)]
    assert len(ms) == 1, k_
    p_ = ms[0].group(0)
    assert p_.count('<hp:run ') == 1 and 'charPrIDRef="15"' in p_, k_
    q_ = p_.replace('<hp:t>   - ' + k_, '<hp:t>    * ' + k_).replace('charPrIDRef="15"', 'charPrIDRef="23"')
    q_ = re.sub(r'paraPrIDRef="(25|34)"', lambda m: 'paraPrIDRef="%s"' % {'25': '38', '34': '39'}[m.group(1)], q_, count=1)
    s = s[:ms[0].start()] + q_ + s[ms[0].end():]
print('회사 글 양식 : (키워드)', len(KW), '줄, * 주석', len(NOTE), '줄')

open(SEC, 'w', encoding='utf-8').write(s)
print('ok', len(imgs), 'images')
