import sys,copy,re
from pptx import Presentation
from pptx.util import Pt
src,dst=sys.argv[1],sys.argv[2]
A='{http://schemas.openxmlformats.org/drawingml/2006/main}'
p=Presentation(src)
def dup(idx):
    s=p.slides[idx]; n=p.slides.add_slide(s.slide_layout)
    for sh in list(n.shapes): sh._element.getparent().remove(sh._element)
    for el in s.shapes._spTree: 
        if el.tag.endswith('}sp') or el.tag.endswith('}cxnSp') or el.tag.endswith('}pic') or el.tag.endswith('}grpSp'):
            n.shapes._spTree.append(copy.deepcopy(el))
    n.notes_slide.notes_text_frame.text=s.notes_slide.notes_text_frame.text if s.has_notes_slide else ''
    return n
def tf(sh,ox,oy,nx,ny,kx,ky,kf):
    l,t,w,h=sh.left/12700,sh.top/12700,sh.width/12700,sh.height/12700
    sh.left=Pt(nx+(l-ox)*kx); sh.top=Pt(ny+(t-oy)*ky); sh.width=Pt(w*kx); sh.height=Pt(h*ky)
    for e in sh._element.iter():
        if e.get('sz') and e.tag.startswith(A): e.set('sz',str(int(round(int(e.get('sz'))*kf/50)*50)))
        if e.tag==A+'bodyPr':
            for k in ('lIns','rIns','tIns','bIns'):
                if e.get(k): e.set(k,str(int(int(e.get(k))*kf)))
def kill(s,pred):
    for sh in list(s.shapes):
        if pred(sh.name): sh._element.getparent().remove(sh._element)
def settext(s,name,txt):
    for sh in s.shapes:
        if sh.name==name:
            r=sh.text_frame.paragraphs[0].runs; r[0].text=txt
            for x in r[1:]: x._r.getparent().remove(x._r)
HEAD=('배경','상단색띠0','키커','제목','부제','바닥글','쪽번호')
s3a=p.slides[2]; s3b=dup(2); s4a=p.slides[3]; s4b=dup(3)
isLayer=lambda n: n.startswith('계층') or n.startswith('서비스-')
# 3a: 계층만
kill(s3a,lambda n: n not in HEAD and not isLayer(n))
for sh in s3a.shapes:
    if isLayer(sh.name):
        if '화살표' in sh.name:
            cy=sh.top/12700+sh.height/12700/2; sh.top=Pt(150+(cy-99)*1.9-sh.height/12700/2)
        else: tf(sh,34,99,34,150,1,1.9,1.2)
# 3b: 흐름 3개
kill(s3b,isLayer)
for sh in s3b.shapes:
    if sh.name in HEAD: continue
    keep=sh.name in('P-합-도형','P-합','T-범례칸')
    w0,h0=sh.width,sh.height
    tf(sh,34,235,34,99,1,1.49,1.15)
    if keep:
        cy=sh.top+sh.height//2; sh.height=h0; sh.top=cy-h0//2
# 4a: TALK
isP=lambda n: n.startswith('S4-P')
kill(s4a,isP)
tiles={'S4-T핵심1':(45,325,0),'S4-T핵심2':(259,325,1),'S4-T핵심3':(45,395,2),'S4-T핵심4':(259,395,3)}
for sh in s4a.shapes:
    n=sh.name
    if n in HEAD: continue
    t=sh.top/12700
    if n=='S4-TALK-카드': sh.width=Pt(892); continue
    hit=[k for k in tiles if n.startswith(k)]
    if hit:
        ox,oy,i=tiles[hit[0]]; tf(sh,ox,oy,660,152+i*88,1.25,1.25,1.25)
    elif n=='S4-TALK-주의': tf(sh,45,483,48,476,1.45,1.0,1.2)
    elif t<147: tf(sh,45,105,48,106,1.3,1.3,1.3)
    elif t<285: tf(sh,45,147,48,160,1.42,1.6,1.45)
    else: tf(sh,45,288,48,392,1.42,1.5,1.4)
# 4b: PICK
kill(s4b,lambda n: n.startswith('S4-') and not isP(n))
for sh in s4b.shapes:
    n=sh.name
    if n in HEAD: continue
    t=sh.top/12700
    if n=='S4-PICK-카드': sh.left=Pt(34); sh.width=Pt(892); continue
    if n.startswith('S4-P핵심1'): tf(sh,498,322,622,152,1.72,1.2,1.25)
    elif n.startswith('S4-P핵심2'): tf(sh,498,404,622,250,1.72,1.2,1.25)
    elif n.startswith('S4-P-제거'): tf(sh,680,322,622,326,1.24,1.2,1.2)
    elif n=='S4-PICK-주의': tf(sh,498,483,48,476,1.3,1.0,1.2)
    elif t<147: tf(sh,498,105,48,106,1.3,1.3,1.3)
    elif t<182: tf(sh,498,150,48,160,1.3,1.4,1.3)
    else: tf(sh,498,187,48,215,1.3,1.75,1.4)
# 순서
lst=p.slides._sldIdLst; ids=list(lst)
order=[ids[0],ids[1],ids[2],ids[6],ids[3],ids[7],ids[4],ids[5]]
for e in ids: lst.remove(e)
for e in order: lst.append(e)
K=[None,'02   PROBLEM & GOAL','03   SYSTEM ARCHITECTURE','04   CORE ALGORITHM','05   EXPERIMENT → IMPROVEMENT · TALK','06   EXPERIMENT → IMPROVEMENT · PICK','07   IMPLEMENTATION & VERIFICATION','08   FIELD APPLICATION & EXPANSION']
for i,s in enumerate(p.slides):
    if i==0: continue
    settext(s,'키커',K[i]); settext(s,'쪽번호',f'2026 WE·AX Project    {i+1} / 8')
s=p.slides
settext(s[2],'제목','시스템 구조'); settext(s[2],'부제','세 서비스가 하나의 AI 계층과 데이터를 공유')
settext(s[3],'제목','핵심 기술'); settext(s[3],'부제','핵심은 분기형 질의응답과 하이브리드 추천')
settext(s[4],'제목','실험으로 발견하고 개선하다 ① TALK'); settext(s[5],'제목','실험으로 발견하고 개선하다 ② PICK')
p.save(dst)
