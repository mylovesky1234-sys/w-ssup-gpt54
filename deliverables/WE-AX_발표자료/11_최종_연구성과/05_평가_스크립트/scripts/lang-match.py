# 답변 언어 일치율: 질문의 답변 언어 요청(영·일·중·인니)과 실제 답변 언어가 같은지 (키워드 채점과 별도)
import json, re, sys, collections
def want(q):
    if 'Please respond in English' in q: return 'en'
    if 'Bahasa Indonesia' in q: return 'id'
    if '日本語で答えてください' in q: return 'ja'
    if '请用中文回答' in q: return 'zh'
    return None
def got(t):
    t = re.sub(r'031-490-\d+|\d', '', t)
    h = len(re.findall(r'[가-힣]', t)); k = len(re.findall(r'[぀-ヿ]', t)); c = len(re.findall(r'[一-鿿]', t)); l = len(re.findall(r'[A-Za-z]', t))
    if k >= 3 and k + c > h: return 'ja'
    if c > h: return 'zh'
    if l > 3 * h: return 'en/id'
    return 'ko'
def ok(w, g): return g == w or (w in ('en', 'id') and g == 'en/id')
for f in sys.argv[1:]:
    d = json.load(open(f)); n = m = 0; bad = collections.Counter(); per = collections.defaultdict(lambda: [0, 0])
    for r in d['rows']:
        w = want(r['q'])
        if not w: continue
        g = got(r.get('answer') or ''); n += 1; per[w][1] += 1
        if ok(w, g): m += 1; per[w][0] += 1
        else: bad[r['id']] += 1
    print(f.split('/')[-1], f'언어 일치 {m}/{n} = {m/n:.1%}' if n else '해당 없음', dict((k, f'{a}/{b}') for k, (a, b) in per.items()), '불일치:', dict(bad))
