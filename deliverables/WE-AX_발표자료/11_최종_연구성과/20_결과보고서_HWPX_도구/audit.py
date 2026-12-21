import re, sys
d = sys.argv[1]
s = open(d + '/Contents/section0.xml', encoding='utf-8').read()
h = open(d + '/Contents/header.xml', encoding='utf-8').read()
ns = {}
import math; ns["math"] = math
exec(open('/tmp/claude-0/s/608267489123/scratchpad/hwp_tool/wmodel_snip.py', encoding='utf-8').read(), ns)
nl = ns['nlines']
# charPr heights
cph = {m.group(1): int(m.group(2)) for m in re.finditer(r'<hh:charPr id="(\d+)" height="(\d+)"', h)}
cpb = {m.group(1): ('<hh:bold' in m.group(2)) for m in re.finditer(r'<hh:charPr id="(\d+)".*?>(.*?)</hh:charPr>', h, flags=re.S)}
# find all tables with spans (nesting)
tags = [(m.start(), m.group(0)[1:4] == '/hp', m.end()) for m in re.finditer(r'<hp:tbl |</hp:tbl>', s)]
stack = []; tbls = []
for pos, close, end in tags:
    if not close: stack.append(pos)
    else:
        st = stack.pop(); tbls.append((st, end, len(stack)))
tbls.sort()
probs = 0
for k, (a, b, depth) in enumerate(tbls):
    if depth == 0: continue
    t = s[a:b]
    if '<hp:tbl ' in t[8:]: continue
    tw = int(re.search(r'<hp:sz width="(\d+)"', t).group(1))
    rows = t.split('</hp:tr>')[:-1]
    first = ''.join(re.findall(r'<hp:t>([^<]*)', rows[0]))[:30] if rows else ''
    # caption = previous paragraph text
    pp = s.rfind('【', 0, a); cap = s[pp:pp+40].split('】')[0] if pp > a - 3000 and pp >= 0 else ''
    out = []
    bfs = set(); hdrbold = True
    for ri, tr in enumerate(rows):
        cells = re.findall(r'<hp:tc [^>]*>.*?</hp:tc>', tr, flags=re.S)
        wsum = 0
        for c in cells:
            bf = re.search(r'borderFillIDRef="(\d+)"', c).group(1); bfs.add(int(bf))
            cw, ch = map(int, re.search(r'cellSz width="(\d+)" height="(\d+)"', c).groups())
            cs = int(re.search(r'colSpan="(\d+)"', c).group(1))
            wsum += cw
            mg = re.search(r'<hp:cellMargin left="(\d+)" right="(\d+)" top="(\d+)" bottom="(\d+)"', c)
            l, r, tp, bt = map(int, mg.groups()) if mg else (510, 510, 141, 141)
            avail = cw - l - r
            tot = 0
            for p in re.findall(r'<hp:p [^>]*>.*?</hp:p>', c, flags=re.S):
                txt = ''.join(re.findall(r'<hp:t>([^<]*)', p)).replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>')
                cps = re.findall(r'charPrIDRef="(\d+)"><hp:t>', p)
                fs = cph.get(cps[0], 1100) if cps else 1100
                if ri == 0 and cps and not cpb.get(cps[0], False) and txt.strip(): hdrbold = False
                pic = re.search(r'<hp:pic .*?<hp:sz width="(\d+)"', p, flags=re.S)
                if pic and int(pic.group(1)) > avail:
                    out.append(f'  !! 그림이 칸보다 넓음 r{ri} {pic.group(1)}>{avail}'); probs += 1
                if txt.strip():
                    n = nl(txt, avail, fs)
                    tot += n
                    longest = max((ns['wid'](w) * fs for w in txt.split(' ')), default=0)
                    if longest * 1.03 > avail:
                        out.append(f'  !! 한 단어가 칸보다 김 r{ri} [{txt[:30]}]'); probs += 1
            # wasted 2-line? report lines
            if tot >= 3: out.append(f'  · r{ri} 3줄 이상({tot}) [{"".join(re.findall(r"<hp:t>([^<]*)", c))[:28]}]')
        if wsum != tw:
            out.append(f'  !! 행 너비 합 {wsum} != 표 {tw} (r{ri})'); probs += 1
    style = 'OK' if bfs <= set(range(24, 36)) else f'다른 테두리 {sorted(bfs - set(range(24,36)))}'
    print(f'[{cap or first}] 폭 {tw} 행 {len(rows)} 테두리 {style} 머리행굵게 {hdrbold}')
    for o in out: print(o)
print('문제', probs)
