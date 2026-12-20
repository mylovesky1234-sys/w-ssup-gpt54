"""HWPX 쪽 나눔 예측기 (한글 PDF로 보정). usage: python3 -I sim.py <풀린 폴더> [-v]"""
import sys, re, math
import xml.etree.ElementTree as ET
d = sys.argv[1]; V = '-v' in sys.argv
SC = {}; PICN = [0]
NS = {'hp': 'http://www.hancom.co.kr/hwpml/2011/paragraph', 'hh': 'http://www.hancom.co.kr/hwpml/2011/head', 'hc': 'http://www.hancom.co.kr/hwpml/2011/core'}
HP = '{%s}' % NS['hp']
head = open(d + '/Contents/header.xml', encoding='utf-8').read()
CH = {m.group(1): int(m.group(2)) for m in re.finditer(r'<hh:charPr id="(\d+)" height="(\d+)"', head)}
PP = {}
for m in re.finditer(r'<hh:paraPr id="(\d+)".*?</hh:paraPr>', head, re.S):
    b = m.group(0)
    ls = int(re.search(r'<hh:lineSpacing type="PERCENT" value="(\d+)"', b).group(1)) if 'type="PERCENT"' in b else 160
    g = lambda k: int(re.search(rf'<hc:{k} value="(-?\d+)"', b).group(1))
    PP[m.group(1)] = dict(ls=ls, intent=g('intent'), left=g('left'), right=g('right'), prev=g('prev'), next=g('next'),
                          keep='keepWithNext="1"' in b)
root = ET.parse(d + '/Contents/section0.xml').getroot()
sec = re.search(r'<hp:pagePr[^>]*height="(\d+)".*?top="(\d+)" bottom="(\d+)"', open(d + '/Contents/section0.xml', encoding='utf-8').read(), re.S)
PAGE = int(sec.group(1)) - int(sec.group(2)) - int(sec.group(3))

def wid(t):
    w = 0
    for ch in t:
        if '\uac00' <= ch <= '\ud7a3' or ch in '·→①②③④⑤⑥「」◐●○×−【】□◦☑※': w += 1.0
        elif ch == ' ': w += 0.5
        else: w += 0.55
    return w
TW = {'re': re, 'math': math}
exec(open('/tmp/claude-0/s/608267489123/scratchpad/hwp_tool/wmodel_snip.py', encoding='utf-8').read(), TW)
def ptext(p): return ''.join(t.text or '' for t in p.iter(HP + 't'))
def pfs(p):
    hs = [CH.get(r.get('charPrIDRef'), 1000) for r in p.findall(HP + 'run')]
    return max(hs) if hs else 1000
def cell_h(tc):
    """안쪽 표 칸 높이: 저장된 높이와 내용 높이 중 큰 값"""
    sz = tc.find(HP + 'cellSz'); mg = tc.find(HP + 'cellMargin')
    w = int(sz.get('width')) - int(mg.get('left')) - int(mg.get('right'))
    tot = 0
    for p in tc.find(HP + 'subList').findall(HP + 'p'):
        pic = p.find('.//' + HP + 'pic')
        fs = pfs(p); pr = PP[p.get('paraPrIDRef')]
        if pic is not None:
            tot += int(pic.find(HP + 'sz').get('height')) + fs * (pr['ls'] - 100) / 100
        else:
            n = TW['nlines'](ptext(p), w, fs)
            tot += fs * pr['ls'] / 100 * n
    fs0 = pfs(tc.find(HP + 'subList').find(HP + 'p'))
    tot -= fs0 * 0.4
    return max(int(sz.get('height')), tot + int(mg.get('top')) + int(mg.get('bottom')))
def tbl_h(tbl):
    h = 0
    for tr in tbl.findall(HP + 'tr'):
        h += max(cell_h(tc) for tc in tr.findall(HP + 'tc'))
    return h
WF = 1.0
def blocks(tc):
    """바깥 칸의 문단들을 (높이, 나눌 수 있는 줄 수, 다음과 붙임, 설명) 목록으로"""
    sz = tc.find(HP + 'cellSz'); mg = tc.find(HP + 'cellMargin')
    W = int(sz.get('width')) - int(mg.get('left')) - int(mg.get('right'))
    out = []
    for p in tc.find(HP + 'subList').findall(HP + 'p'):
        pr = PP[p.get('paraPrIDRef')]; fs = pfs(p); extra = pr['prev'] + pr['next']
        tbl = p.find(HP + 'run/' + HP + 'tbl'); pic = p.find(HP + 'run/' + HP + 'pic')
        if tbl is not None:
            out.append((tbl_h(tbl) + fs * (pr['ls'] - 100) / 100 + extra, 1, pr['keep'], 'TABLE ' + ptext(tbl)[:14]))
        elif pic is not None:
            k = PICN[0]; PICN[0] += 1
            out.append((int(pic.find(HP + 'sz').get('height')) * SC.get(k, 1.0) + fs * (pr['ls'] - 100) / 100 + extra, 1, pr['keep'], 'PIC%d' % k))
        else:
            t = ptext(p); lh = fs * pr['ls'] / 100
            w1 = W - pr['left'] - pr['right'] - max(0, pr['intent']); w2 = W - pr['left'] - pr['right'] - max(0, -pr['intent'])
            need = wid(t) * fs * WF
            n = 1 if need <= w1 else 1 + math.ceil((need - w1) / w2)
            out.append((lh * n + extra, n, pr['keep'], t[:30]))
    return out
outer = root.find(HP + 'p/' + HP + 'run/' + HP + 'tbl')
def run(scales=None):
    global SC
    SC = scales or {}; PICN[0] = 0
    st = dict(page=1, y=0); log = []
    def newpage_(why):
        log.append((st['page'], round(st['y'] / PAGE * 100), why)); st['page'] += 1; st['y'] = 0
    page = None
    # 표 앞 문단(안내문 등)은 무시: 바깥 표가 첫 쪽 맨 위에서 시작
    for tr in outer.findall(HP + 'tr'):
        tcs = tr.findall(HP + 'tc')
        if len(tcs) > 1 or tcs[0].find(HP + 'subList').find(HP + 'p/' + HP + 'run/' + HP + 'tbl') is None and len(tcs[0].find(HP + 'subList').findall(HP + 'p')) <= 8 and int(tcs[0].find(HP + 'cellSz').get('height')) < 12000 and len(blocks(tcs[0])) <= 8 and sum(b[0] for b in blocks(tcs[0])) < 12000:
            h = max(int(tc.find(HP + 'cellSz').get('height')) for tc in tcs)   # 작은 양식 줄: 저장 높이
            if st['y'] + h > PAGE: newpage_('row')
            st['y'] += h; continue
        tc = tcs[0]; mg = tc.find(HP + 'cellMargin'); st['y'] += int(mg.get('top'))
        bl = blocks(tc); i = 0
        while i < len(bl):
            j = i
            while bl[j][2] and j + 1 < len(bl): j += 1          # 다음 문단과 붙임
            grp = bl[i:j + 1]; gh = sum(b[0] for b in grp)
            last = grp[-1]
            if len(grp) == 1 and last[1] > 1:                    # 여러 줄 글 문단: 줄 단위로 나뉨
                lh = last[0] / last[1]
                for k in range(last[1]):
                    if st['y'] + lh > PAGE: newpage_('줄: ' + last[3])
                    st['y'] += lh
            else:
                if st['y'] + gh > PAGE: newpage_(grp[0][3])
                st['y'] += gh
            if V: print(st['page'], round(st['y'] / PAGE * 100), grp[0][3], round(gh))
            i = j + 1
        st['y'] += int(mg.get('bottom'))
    log.append((st['page'], round(st['y'] / PAGE * 100), '끝'))
    return log
if __name__ == '__main__':
    for l in run(): print(l)
