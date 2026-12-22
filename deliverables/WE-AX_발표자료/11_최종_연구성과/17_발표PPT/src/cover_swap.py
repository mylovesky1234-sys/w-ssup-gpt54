import zipfile,re,sys
CUR,DES,OUT=sys.argv[1:4]
K=12192011/18288000
cur=zipfile.ZipFile(CUR); d=zipfile.ZipFile(DES)
s=d.read('ppt/slides/slide1.xml').decode('utf-8')
sc=lambda v:str(int(round(int(v)*K)))
def tag(t,attrs):
    global s
    def f(m):
        x=m.group(0)
        for a in attrs: x=re.sub(r'(\s%s=")(-?\d+)"'%a,lambda mm:mm.group(1)+sc(mm.group(2))+'"',x)
        return x
    s=re.sub(r'<a:%s\b[^>]*>'%t,f,s)
tag('off',['x','y']);tag('ext',['cx','cy']);tag('chOff',['x','y']);tag('chExt',['cx','cy'])
for t in ['rPr','defRPr','endParaRPr']: tag(t,['sz','spc'])
tag('ln',['w']);tag('bodyPr',['lIns','tIns','rIns','bIns'])
tag('outerShdw',['blurRad','dist']);tag('innerShdw',['blurRad','dist']);tag('softEdge',['rad']);tag('glow',['rad'])
tag('spcPts',['val'])
for a,b in [('2026 WE-AX CHALLENGE · FINAL','2026 WE·AX Project · FINAL'),('인하대학교 공학대학원 인공지능융합전공','인하대학교 공학대학원 · 일반대학원'),('>인하대학교 공학대학원<','>인하대학교<')]:
    if a.startswith('>'): assert s.count(a)==1,a; s=s.replace(a,b)
    else: assert s.count('<a:t>%s</a:t>'%a)==1,a; s=s.replace('<a:t>%s</a:t>'%a,'<a:t>%s</a:t>'%b)
r=d.read('ppt/slides/_rels/slide1.xml.rels').decode()
media={}
for tgt in re.findall(r'Target="\.\./media/([^"]+)"',r): media[tgt]='cover-'+tgt
for a,b in media.items(): r=r.replace('../media/'+a,'../media/'+b)
r=r.replace('../slideLayouts/slideLayout1.xml','../slideLayouts/slideLayout7.xml')
curr=cur.read('ppt/slides/_rels/slide1.xml.rels').decode()
nt=re.search(r'notesSlides/(notesSlide\d+\.xml)',curr).group(1); r=re.sub(r'notesSlide\d+\.xml',nt,r)
ct=cur.read('[Content_Types].xml').decode()
for ext,mt in [('jpeg','image/jpeg'),('png','image/png')]:
    if 'Extension="%s"'%ext not in ct: ct=ct.replace('</Types>','<Default Extension="%s" ContentType="%s"/></Types>'%(ext,mt))
o=zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED)
for i in cur.infolist():
    n=i.filename
    data={'ppt/slides/slide1.xml':s.encode(),'ppt/slides/_rels/slide1.xml.rels':r.encode(),'[Content_Types].xml':ct.encode()}.get(n,cur.read(n))
    o.writestr(i,data)
for a,b in media.items(): o.writestr('ppt/media/'+b,d.read('ppt/media/'+a))
o.close(); print('ok',len(media))
