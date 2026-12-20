import sys, re, subprocess, html
pdf = sys.argv[1]
x = subprocess.run(['pdftotext', '-bbox', pdf, '-'], capture_output=True, text=True).stdout
pages = x.split('<page ')[1:]
out = []
for pi, pg in enumerate(pages, 1):
    words = [(float(m.group(2)), float(m.group(1)), float(m.group(4)), html.unescape(m.group(5)))
             for m in re.finditer(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', pg)]
    words.sort()
    lines = []
    for y, x0, y1, w in words:
        if lines and abs(lines[-1][0] - y) < 3: lines[-1][2].append((x0, w)); lines[-1][1] = max(lines[-1][1], y1)
        else: lines.append([y, y1, [(x0, w)]])
    for y, y1, ws in lines:
        ws.sort(); out.append((pi, round(y, 1), round(y1, 1), round(ws[0][0], 1), ' '.join(w for _, w in ws)))
for o in out: print(*o, sep='\t')
