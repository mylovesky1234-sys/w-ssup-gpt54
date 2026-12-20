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
FW=216; GAP=(892-4*FW)/3
for i in range(1,5):
    x=34+(i-1)*(FW+GAP)
    geo(f'S5-화면{i}-테두리',x,99,FW,292)
    geo(f'S5-화면{i}',x+3.5,102.5,209,285)
    w=M5[f'S5-화면{i}-이름'].width/12700
    for n in (f'S5-화면{i}-이름-배경',f'S5-화면{i}-이름'): geo(n,x+(FW-w)/2,396,w,20)
Y=424; H=88
geo('S5-다국어-카드',34,Y,300,H)
geo('S5-다국어-제목',44,Y+5,150,18); fs('S5-다국어-제목',sizes=[12.5])
for k,t in enumerate(('발견','원인','개선')):
    y=Y+27+k*19.5
    geo(f'S5-다국어-{t}표시-배경',44,y,28,15); geo(f'S5-다국어-{t}표시',44,y,28,15); fs(f'S5-다국어-{t}표시',sizes=[9.5])
    geo(f'S5-다국어-{t}',77,y-2,112,19); fs(f'S5-다국어-{t}',sizes=[11])
geo('S5-일본어-이름',196,Y+5,132,13); fs('S5-일본어-이름',sizes=[9.5])
geo('S5-일본어-값',196,Y+16,132,22); fs('S5-일본어-값',sizes=[13,11,16])
geo('S5-일본어-범위밖이름',196,Y+45,132,13); fs('S5-일본어-범위밖이름',sizes=[9.5])
geo('S5-일본어-범위밖',196,Y+56,132,22); fs('S5-일본어-범위밖',sizes=[13,11,16])
rm('S5-다국어-주석')
TW=(892-300-8-2*8)/3; TH=(H-8)/2
for i in range(1,7):
    c=(i-1)%3; r=(i-1)//3; x=342+c*(TW+8); y=Y+r*(TH+8)
    geo(f'S5-검증{i}',x,y,TW,TH); geo(f'S5-검증{i}-선',x,y,4,TH)
    a=geo(f'S5-검증{i}-수치',x+8,y,88,TH); a.text_frame.vertical_anchor=MSO_ANCHOR.MIDDLE; fs(f'S5-검증{i}-수치',sizes=[15.5 if i==2 else 19])
    b=geo(f'S5-검증{i}-이름',x+96,y,TW-100,TH); b.text_frame.vertical_anchor=MSO_ANCHOR.MIDDLE; b.text_frame.paragraphs[0].alignment=PP_ALIGN.LEFT; fs(f'S5-검증{i}-이름',sizes=[11])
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
    fs(f'S5-검증{i}-수치',sizes=[17 if i==2 else 21]); fs(f'S5-검증{i}-이름',sizes=[11.5])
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
# 마지막 장: 시연 영상(누르면 재생)
VID=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','18_압축본','W-SSUP_서비스소개_전체기능_29초_음악.mp4')
sv=p.slides.add_slide(p.slides[0].slide_layout)
for sh in list(sv.shapes): sh._element.getparent().remove(sh._element)
bg=sv.shapes.add_shape(MSO_SHAPE.RECTANGLE,0,0,Pt(960),Pt(540)); bg.fill.solid(); bg.fill.fore_color.rgb=RGBColor(0,0,0); bg.line.fill.background(); bg.name='배경'
mv=sv.shapes.add_movie(VID,0,0,Pt(960),Pt(540),poster_frame_image=os.path.join(AD,'video_poster.png'),mime_type='video/mp4'); mv.name='시연영상'
p.save(dst)
