import os
import sys
from pptx import Presentation
from pptx.util import Pt
src,dst=sys.argv[1],sys.argv[2]
NS='{http://schemas.openxmlformats.org/drawingml/2006/main}'
P='{http://schemas.openxmlformats.org/presentationml/2006/main}'
G={'2F6BFF':'0C6DF0','12A150':'00A868','14214A':'2B2F36','1B2233':'242424','4A5368':'4B5563',
   'EAF0FF':'E8F1FE','F3EBFF':'F1E9FF','EEE5FF':'F1E9FF','E6F7EE':'E3F8EF','DCE5FB':'D6E6FC',
   'FFC94A':'FFBC0A','F3F5FA':'F5F7FB','B7C6EA':'B6D3FB','C9D2EE':'E8F1FE','0E1430':'1F2329'}
BLUE,DARK,GREY='0C6DF0','242424','5B6472'
def clrs(sh,part):
    for c in sh._element.iter(NS+'srgbClr'):
        intext=any(a.tag==P+'txBody' for a in c.iterancestors())
        if part=='any' or (part=='text')==intext: yield c
def setc(sh,part,new,only=None):
    for c in clrs(sh,part):
        if only is None or c.get('val') in only: c.set('val',new)
p=Presentation(src)
for si,s in enumerate(p.slides,1):
    for c in s._element.iter(NS+'srgbClr'):
        v=c.get('val').upper()
        if v in G: c.set('val',G[v])
    N={}
    for sh in list(s.shapes): N.setdefault(sh.name,[]).append(sh)
    def T(name,new,only=None):
        for sh in N[name]: setc(sh,'text',new,only)
    def F(name,new,only=None):
        for sh in N[name]: setc(sh,'fill',new,only)
    if si==1:
        F('배경',BLUE); F('슬로건-배경','0A58C6')
        for n in ('하단색띠0','하단색띠1','하단색띠2'):
            for sh in N[n]: sh._element.getparent().remove(sh._element)
    else:
        b=N['상단색띠0'][0]; b.width=Pt(960); b.height=Pt(7); F('상단색띠0',BLUE)
        for n in ('상단색띠1','상단색띠2'):
            for sh in N[n]: sh._element.getparent().remove(sh._element)
        T('키커',BLUE); T('제목',DARK); T('부제','4B5563')
    if si==2:
        T('AS-IS-머리',GREY); T('TO-BE-머리',BLUE)
        for k in ('TALK','PICK','VIEW'):
            F(k+'-TO-BE','E8F1FE'); T(k+'-TO-BE제목',BLUE)
        F('목표3-배경','E8F1FE'); T('목표3-제목',BLUE)
        for i in '1234':
            F(f'협력{i}-선',BLUE); T(f'협력{i}-주체',BLUE)
        T('산학협력-실적',BLUE,{'8B3DFF'})
    if si==3:
        T('T-부족','C99A16'); 
        for sh in N['T-a부족']: setc(sh,'any','C99A16')
    if si==4:
        F('S4-T흐름4-도형','D6E6FC')
    if si==5:
        F('S5-다국어-발견표시-배경',GREY); F('S5-다국어-원인표시-배경',GREY)
        for i in '123456':
            F(f'S5-검증{i}-선',BLUE); T(f'S5-검증{i}-수치',BLUE)
    if si==6:
        for i in '123':
            F(f'CASE 0{i}-머리',BLUE); T(f'CASE 0{i}-핵심',DARK)
        F('CASE01-개선전표시-배경',GREY); F('CASE01-개선후표시-배경',BLUE)
        T('한계-제목','2B2F36'); F('맺음말-배경',BLUE)
DROP={'바닥글','출처','S4-TALK-주의','S4-PICK-주의','P-주석','T-범례','T-범례칸'}
for s in p.slides:
    for sh in list(s.shapes):
        if sh.name in DROP: sh._element.getparent().remove(sh._element)
        elif sh.name in ('근거1-수치','근거2-수치'):
            for r in list(sh.text_frame.paragraphs[0].runs):
                t=r.text.replace('¹','').replace('²','')
                if t.strip()=='' or r._r.find('{http://schemas.openxmlformats.org/drawingml/2006/main}rPr').get('baseline'): r._r.getparent().remove(r._r)
                else: r.text=t
A=NS
def tf(sh,oy,ny,ky,kf):
    t,h=sh.top/12700,sh.height/12700
    sh.top=Pt(ny+(t-oy)*ky); sh.height=Pt(h*ky)
    for e in sh._element.iter():
        if e.get('sz') and e.tag.startswith(A): e.set('sz',str(int(round(int(e.get('sz'))*kf/50)*50)))
HEADN=('배경','상단색띠0','키커','제목','부제','쪽번호')
for sh in p.slides[1].shapes:
    if sh.name not in HEADN and sh.left/12700<610: tf(sh,98,98,1.09,1.04)
for sh in p.slides[2].shapes:
    n=sh.name; h0=sh.height
    for pre,oy,ky in (('T-',281,1.27),('P-',274,1.33),('V-',272,1.18)):
        if n.startswith(pre):
            tf(sh,oy,oy,ky,1.12)
            if n in ('P-합-도형','P-합'):
                cy=sh.top+sh.height//2; sh.height=h0; sh.top=cy-h0//2
for sh in p.slides[3].shapes:
    n=sh.name
    if n.startswith('S4-') and not n.endswith('-카드'):
        t=sh.top/12700
        if n.startswith('S4-P'):
            if t>=148: tf(sh,150,150,1.136,1.0)
        elif t>=146: tf(sh,147,147,1.14,1.0)
# 2번 장 좌우 줄맞춤
for sh in p.slides[1].shapes:
    n=sh.name
    if n.startswith('연구목표') or n.startswith('목표'): tf(sh,99.2,99.2,(294.0-99.2)/198.4,1.0)
    elif n.startswith('산학협력') or n.startswith('협력'): tf(sh,309.0,306.3,(504.1-306.3)/195.6,1.0)
# 3번 장 VIEW 단계 상자
import copy
from pptx.enum.shapes import MSO_SHAPE
from pptx.dml.color import RGBColor
s3=p.slides[2]; M={sh.name:sh for sh in s3.shapes}
for n in ('V-길찾기-배경','V-길찾기-흐름','V-사진 불편신고-배경','V-사진 불편신고-흐름'):
    M[n]._element.getparent().remove(M[n]._element)
GREEN='00A868'
def clone(src,name,x,y,w,h,cmap,text=None):
    el=copy.deepcopy(M[src]._element); s3.shapes._spTree.append(el)
    sh=s3.shapes[-1]; sh.name=name; sh.left,sh.top,sh.width,sh.height=Pt(x),Pt(y),Pt(w),Pt(h)
    for c in el.iter(NS+'srgbClr'):
        if c.get('val') in cmap: c.set('val',cmap[c.get('val')])
    if text is not None:
        r=sh.text_frame.paragraphs[0].runs; r[0].text=text
        for q in r[1:]: q._r.getparent().remove(q._r)
    return sh
def steps(y0,items):
    for k,t in enumerate(items):
        y=y0+k*32; last=k==len(items)-1
        if last:
            clone('T-분류-상자',f'VN-상자{y}',760,y,155,24,{'0C6DF0':GREEN}); clone('T-분류',f'VN-글{y}',760,y,155,24,{},t)
        else:
            clone('T-선별-상자',f'VN-상자{y}',760,y,155,24,{'0C6DF0':GREEN}); clone('T-선별',f'VN-글{y}',760,y,155,24,{},t)
            a=s3.shapes.add_shape(MSO_SHAPE.ISOSCELES_TRIANGLE,Pt(833),Pt(y+25.5),Pt(9),Pt(5)); a.rotation=180; a.name=f'VN-화살{y}'
            a.fill.solid(); a.fill.fore_color.rgb=RGBColor.from_string(GREEN); a.line.fill.background(); a.shadow.inherit=False
steps(295,['건물 선택','정문 기준 경로','지도·단계 안내'])
steps(412,['사진 → AI 유형 분류','확인·수정 후 접수','관리자 상태관리'])
# 5번 장 재배치
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
s5=p.slides[4]; M5={sh.name:sh for sh in s5.shapes}
def geo(n,x,y,w,h):
    sh=M5[n]; sh.left,sh.top,sh.width,sh.height=Pt(x),Pt(y),Pt(w),Pt(h); return sh
def fs(n,scale=None,sizes=None):
    k=0
    for pp in M5[n].text_frame.paragraphs:
        for r in pp.runs:
            r.font.size=Pt(sizes[k]) if sizes else Pt(round(r.font.size.pt*scale*2)/2); k+=1
def rm(n):
    M5[n]._element.getparent().remove(M5[n]._element)
FW=188; FH=254; GAP=(892-4*FW)/3
for i in range(1,5):
    x=34+(i-1)*(FW+GAP)
    geo(f'S5-화면{i}-테두리',x,99,FW,FH)
    geo(f'S5-화면{i}',x+3,102,FW-6,FH-6)
    w=M5[f'S5-화면{i}-이름'].width/12700
    for n in (f'S5-화면{i}-이름-배경',f'S5-화면{i}-이름'): geo(n,x+(FW-w)/2,99+FH+5,w,20)
Y=99+FH+34; H=512-Y
geo('S5-다국어-카드',34,Y,300,H)
geo('S5-다국어-제목',46,Y+8,150,22); fs('S5-다국어-제목',sizes=[15])
for k,t in enumerate(('발견','원인','개선')):
    y=Y+40+k*27
    geo(f'S5-다국어-{t}표시-배경',46,y,32,18); geo(f'S5-다국어-{t}표시',46,y,32,18); fs(f'S5-다국어-{t}표시',sizes=[11])
    geo(f'S5-다국어-{t}',84,y-2,112,22); fs(f'S5-다국어-{t}',sizes=[12.5])
geo('S5-일본어-이름',204,Y+10,126,16); fs('S5-일본어-이름',sizes=[11.5])
geo('S5-일본어-값',204,Y+26,126,28); fs('S5-일본어-값',sizes=[15,12,19])
geo('S5-일본어-범위밖이름',204,Y+64,126,16); fs('S5-일본어-범위밖이름',sizes=[11.5])
geo('S5-일본어-범위밖',204,Y+80,126,28); fs('S5-일본어-범위밖',sizes=[15,12,19])
rm('S5-다국어-주석')
TW=(892-300-8-2*8)/3; TH=(H-8)/2
for i in range(1,7):
    c=(i-1)%3; r=(i-1)//3; x=342+c*(TW+8); y=Y+r*(TH+8)
    geo(f'S5-검증{i}',x,y,TW,TH); geo(f'S5-검증{i}-선',x,y,TW,4)
    a=geo(f'S5-검증{i}-수치',x,y+7,TW,TH-30); a.text_frame.vertical_anchor=MSO_ANCHOR.MIDDLE
    b=geo(f'S5-검증{i}-이름',x,y+TH-25,TW,20); b.text_frame.vertical_anchor=MSO_ANCHOR.MIDDLE
    rm(f'S5-검증{i}-설명')
# 표지 로고: 포스터와 같은 흰색 로고, 흰 상자 없이
import os
s1=p.slides[0]
for sh in list(s1.shapes):
    if sh.name in ('로고-배경','로고-구분선','로고1','로고2'): sh._element.getparent().remove(sh._element)
AD=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets')
a=s1.shapes.add_picture(os.path.join(AD,'logo_white_1.png'),Pt(51),Pt(452),height=Pt(30)); a.name='로고1'
b=s1.shapes.add_picture(os.path.join(AD,'logo_white_2.png'),Pt(51)+a.width+Pt(22),Pt(451),height=Pt(32)); b.name='로고2'
# 3번 장 위 상자 머리: 어두운 띠 -> 옅은 파랑 띠 + 파란 글씨
for sh in p.slides[2].shapes:
    if sh.name.startswith('계층') and sh.name.endswith('-머리'): setc(sh,'fill','E8F1FE')
    if sh.name.startswith('계층') and sh.name.endswith('-제목'): setc(sh,'text',BLUE)
# 5번 장 하단 상자: 옅은 파랑 바탕 + 파란 숫자 (차분하게), 화면 테두리도 옅게
for i in range(1,7):
    setc(M5[f'S5-검증{i}'],'fill','E8F1FE'); setc(M5[f'S5-검증{i}-선'],'fill',BLUE)
    setc(M5[f'S5-검증{i}-수치'],'text',BLUE); setc(M5[f'S5-검증{i}-이름'],'text',DARK)
    fs(f'S5-검증{i}-수치',sizes=[25]); fs(f'S5-검증{i}-이름',sizes=[12.5])
for i in range(1,5): setc(M5[f'S5-화면{i}-테두리'],'fill','C9D1DC')
# 6번 장 한계 글 줄이기
for sh in p.slides[5].shapes:
    if sh.name=='한계-본문':
        ps=sh.text_frame.paragraphs
        for pp,t in zip(ps,('한계   가상 질문·학습자 평가 · 사람 검수 2인','향후   연수생 평가 확대 · 효과 측정 · 타기관 적용')):
            r=pp.runs; r[0].text=t; r[0].font.size=Pt(15)
            for q in r[1:]: q._r.getparent().remove(q._r)
        for pp in ps[2:]: pp._p.getparent().remove(pp._p)
# 3번 장 위 상자 글 줄이기
SHORT={'계층1-내용':('PC · 휴대폰 웹','6개 언어 · 음성 입력'),'계층3-내용':('LLM 분류·답변·사진 분석','R3 하이브리드 추천'),'계층4-내용':('지식 11분야 · 과정 223개','대시보드 · 신고 관리')}
for sh in list(p.slides[2].shapes):
    if sh.name=='계층3-모델': sh._element.getparent().remove(sh._element)
    elif sh.name in SHORT:
        ps=sh.text_frame.paragraphs
        for pp,t in zip(ps,SHORT[sh.name]):
            r=pp.runs; r[0].text=t; r[0].font.size=Pt(r[0].font.size.pt+2)
            for q in r[1:]: q._r.getparent().remove(q._r)
        for pp in ps[2:]: pp._p.getparent().remove(pp._p)
        sh.text_frame.vertical_anchor=MSO_ANCHOR.MIDDLE
# 포스터처럼 깔끔하게: 그림자 제거, 흰 카드에 얇은 테두리, 굵은 글꼴 한 단계 낮춤, 흰 배경
from lxml import etree
for si,sl in enumerate(p.slides,1):
    for e in list(sl._element.iter(NS+'effectLst')):
        for c in list(e): e.remove(c)
    if si==1: continue
    for e in sl._element.iter():
        if e.get('typeface') in ('Pretendard Black','Pretendard ExtraBold'): e.set('typeface','Pretendard SemiBold')
    for sh in sl.shapes:
        if sh.name=='배경': setc(sh,'fill','FFFFFF')
        elif sh.shape_type==1 and sh.name!='상단색띠0':
            try:
                if sh.fill.type==1 and str(sh.fill.fore_color.rgb)=='FFFFFF' and sh.line.fill.type!=1:
                    sh.line.color.rgb=RGBColor.from_string('DDE3EC'); sh.line.width=Pt(0.75)
            except Exception: pass
# 그림자 완전 제거(테마에서 물려받는 그림자까지)
PN='{http://schemas.openxmlformats.org/presentationml/2006/main}'
for sl in p.slides:
    for sp in sl._element.iter(PN+'spPr'):
        if sp.find(NS+'effectLst') is None:
            e=etree.SubElement(sp,NS+'effectLst')
            ln=sp.find(NS+'ln')
            if ln is not None: ln.addnext(e)
for sl in p.slides:
    for e in sl._element.iter(NS+'effectRef'): e.set('idx','0')
# 맺음말 한 줄
for sh in p.slides[5].shapes:
    if sh.name=='맺음말':
        ps=sh.text_frame.paragraphs
        if len(ps)>1:
            first=True
            for r in list(ps[1].runs):
                if first: r.text=' '+r.text; first=False
                ps[0]._p.append(r._r)
            ps[1]._p.getparent().remove(ps[1]._p)
# 6번 장 맺음말 띠 낮추기 + 위 카드 늘리기
M6={sh.name:sh for sh in p.slides[5].shapes}
def g6(n,x,y,w,h):
    sh=M6[n]; sh.left,sh.top,sh.width,sh.height=Pt(x),Pt(y),Pt(w),Pt(h)
g6('맺음말-배경',34,464,892,48); g6('맺음말-선',34,464,5,48); g6('맺음말',57,464,680,48)
g6('QR-배경',776,467,42,42); g6('QR',778,469,38,38); g6('QR-설명',825,464,96,48)
for sh in p.slides[5].shapes:
    if sh.name.startswith('확산') or sh.name.startswith('한계'): tf(sh,346,346,1.22,1.08)
# 전체 가독성: 작은 글씨 1pt 키우고, 옅은 회색 글씨는 한 단계 진하게
from pptx.dml.color import RGBColor as _RGB
for si in range(1,6):
    for sh in p.slides[si].shapes:
        if not sh.has_text_frame or sh.name=='쪽번호': continue
        keep=sh.name.startswith(('S4-T흐름','S4-P흐름')) or sh.name in ('S4-P-제거-텍스트-값','S4-P-제거-해석','S4-T핵심4-설명','QR-설명')
        for para in sh.text_frame.paragraphs:
            for r in para.runs:
                z=r.font.size.pt if r.font.size else None
                if z and 10<=z<=14.5 and not keep: r.font.size=Pt(z+1)
                try: c=str(r.font.color.rgb)
                except Exception: c=None
                if c in ('4B5563','5B6472','6B7390'): r.font.color.rgb=_RGB.from_string('333A45')
# 키커(장 번호)를 오른쪽 위로, 제목·부제는 위로 당김
from pptx.enum.text import PP_ALIGN as _AL
for si in range(1,6):
    for sh in p.slides[si].shapes:
        if sh.name=='키커':
            sh.left,sh.top,sh.width,sh.height=Pt(560),Pt(30),Pt(366),Pt(20)
            for pa in sh.text_frame.paragraphs: pa.alignment=_AL.RIGHT
        elif sh.name=='제목': sh.top=Pt(20)
        elif sh.name=='부제': sh.top=Pt(61)
# 키커 한글로
KR={1:'Ⅰ   연구의 필요성 및 목적',2:'Ⅱ   연구 내용',3:'Ⅲ   연구 결과',4:'Ⅲ   연구 결과',5:'Ⅳ   논의 및 결론'}
for si,t in KR.items():
    for sh in p.slides[si].shapes:
        if sh.name=='키커':
            rs=[r for pa in sh.text_frame.paragraphs for r in pa.runs]
            rs[0].text=t
            for r in rs[1:]: r.text=''
# 5번 장 아래 칸: 기능 이름이 먼저, 큰 숫자로 성과 강조
from pptx.enum.text import PP_ALIGN as _AL5, MSO_ANCHOR as _AN5
T5={1:('다국어 지원',[('6개',1),(' 언어',0)]),
    2:('다국어 정답률',[('95~100%',1)]),
    3:('길찾기·신고 기능',[('31개 중 ',0),('30개',1),(' 통과',0)]),
    4:('안정적 운영',[('자동 테스트 ',0),('98/98',1)]),
    5:('휴대폰 최적화',[('화면 점검 ',0),('60/60',1)]),
    6:('사진 신고 AI 분류',[('6개',1),(' 유형',0)])}
M5b={sh.name:sh for sh in p.slides[4].shapes}
for i,(title,val) in T5.items():
    box=M5b[f'S5-검증{i}']; x,y,w,h=box.left,box.top,box.width,box.height
    nm=M5b[f'S5-검증{i}-이름']; nu=M5b[f'S5-검증{i}-수치']
    nm.left,nm.top,nm.width,nm.height=x,y+Pt(5),w,Pt(18)
    nu.left,nu.top,nu.width,nu.height=x,y+Pt(21),w,h-Pt(22)
    for sh,runs in ((nm,[(title,2)]),(nu,val)):
        tf=sh.text_frame; tf.vertical_anchor=_AN5.MIDDLE; tf.word_wrap=False
        for m in ('margin_left','margin_right','margin_top','margin_bottom'): setattr(tf,m,0)
        para=tf.paragraphs[0]; para.alignment=_AL5.CENTER
        old=para.runs
        for r in old[1:]: r._r.getparent().remove(r._r)
        base=old[0]
        for k,(t,big) in enumerate(runs):
            r=base if k==0 else para.add_run()
            r.text=t; r.font.name='Pretendard SemiBold'; r.font.bold=False
            if big==2: r.font.size=Pt(14); r.font.color.rgb=RGBColor.from_string('242424')
            elif big==1: r.font.size=Pt(31); r.font.color.rgb=RGBColor.from_string('0C6DF0')
            else: r.font.size=Pt(15); r.font.color.rgb=RGBColor.from_string('0C6DF0')
# 평가 반영: 4장 중복 칸 제거, 5장 '일본어' 명시, 6장 로봇 사진 밝게, '가능성' 중복 제거
import io as _io
from PIL import Image as _Im, ImageEnhance as _En
M4c={sh.name:sh for sh in p.slides[3].shapes}
for n in ('S4-P핵심2-배경','S4-P핵심2-수치','S4-P핵심2-설명'): M4c[n]._element.getparent().remove(M4c[n]._element)
bg=M4c['S4-P핵심1-배경']; bg.top=Pt(345); bg.height=Pt(154)
M4c['S4-P핵심1-수치'].top=Pt(372); M4c['S4-P핵심1-수치'].height=Pt(50)
M4c['S4-P핵심1-설명'].top=Pt(426); M4c['S4-P핵심1-설명'].height=Pt(29)
M5c={sh.name:sh for sh in p.slides[4].shapes}
r=M5c['S5-일본어-범위밖이름'].text_frame.paragraphs[0].runs
r[0].text='일본어 범위 밖 처리'
for x in r[1:]: x.text=''
S6c=p.slides[5]; M6c={sh.name:sh for sh in S6c.shapes}
pic=M6c['CASE02-안내로봇']
rid=pic._element.blipFill.blip.rEmbed; part=S6c.part.related_part(rid)
im=_Im.open(_io.BytesIO(part.blob)).convert('RGB')
im=_En.Brightness(im).enhance(1.45); im=_En.Contrast(im).enhance(1.05)
buf=_io.BytesIO(); im.save(buf,'JPEG' if part.content_type.endswith('jpeg') else 'PNG',quality=92); part._blob=buf.getvalue()
rr=M6c['확산-제목'].text_frame.paragraphs[0].runs
rr[0].text='확산 가능성'
for x in rr[1:]: x._r.getparent().remove(x._r)
# 오른쪽 위 장 이름 크게
for si in range(1,6):
    for sh in p.slides[si].shapes:
        if sh.name=='키커':
            sh.left,sh.top,sh.width,sh.height=Pt(500),Pt(26),Pt(426),Pt(26)
            sh.text_frame.word_wrap=False
            for pa in sh.text_frame.paragraphs:
                for r in pa.runs: r.font.size=Pt(18)
p.save(dst)
