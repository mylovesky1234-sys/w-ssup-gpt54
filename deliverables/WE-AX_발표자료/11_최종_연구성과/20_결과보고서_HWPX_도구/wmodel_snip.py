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
