# -*- coding: utf-8 -*-
"""PPTX → 인쇄용 PDF (LibreOffice UNO).
LibreOffice의 '한글-영문 사이 자동 간격'을 끄고(PowerPoint와 같은 글자 간격) PDF로 내보낸다.
사용: python3 export_pdf.py 입력.pptx 출력.pdf"""
import sys, os, time, subprocess, uno
from com.sun.star.beans import PropertyValue
def P(n, v):
    p = PropertyValue(); p.Name = n; p.Value = v; return p
src, dst = map(os.path.abspath, sys.argv[1:3])
proc = subprocess.Popen(['soffice', '--headless', '--norestore', '--accept=socket,host=127.0.0.1,port=2093;urp;'],
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
ctx = None
for _ in range(60):
    try:
        local = uno.getComponentContext()
        res = local.ServiceManager.createInstanceWithContext('com.sun.star.bridge.UnoUrlResolver', local)
        ctx = res.resolve('uno:socket,host=127.0.0.1,port=2093;urp;StarOffice.ComponentContext'); break
    except Exception: time.sleep(1)
desk = ctx.ServiceManager.createInstanceWithContext('com.sun.star.frame.Desktop', ctx)
doc = desk.loadComponentFromURL(uno.systemPathToFileUrl(src), '_blank', 0, (P('Hidden', True),))
def walk(shapes):
    for i in range(shapes.getCount()):
        sh = shapes.getByIndex(i)
        if sh.supportsService('com.sun.star.drawing.GroupShape'): walk(sh); continue
        try: txt = sh.getText()
        except Exception: continue
        en = txt.createEnumeration()
        while en.hasMoreElements():
            par = en.nextElement()
            try: par.ParaIsCharacterDistance = False
            except Exception: pass
n = 0
pages = doc.getDrawPages()
for k in range(pages.getCount()): walk(pages.getByIndex(k)); n += 1
doc.storeToURL(uno.systemPathToFileUrl(dst), (P('FilterName', 'impress_pdf_Export'),
               P('FilterData', uno.Any('[]com.sun.star.beans.PropertyValue', (P('UseLosslessCompression', True), P('Quality', 100), P('ReduceImageResolution', False), P('EmbedStandardFonts', True))))))
doc.close(True)
try: desk.terminate()
except Exception: pass
proc.wait(timeout=30)
print('pdf', dst, 'pages', n)
