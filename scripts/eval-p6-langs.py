# 6개 언어 병렬 문항(talk-questions-p6.json) 결과를 언어별로 나눠 집계
# 사용: python3 scripts/eval-p6-langs.py data/eval/v2/p6-results.json
#  - 정답률: 반복을 문항별로 평균한 뒤 언어별 평균, 문항 단위 부트스트랩 2,000회 95% CI
#  - 언어 일치: 답변 글자 구성으로 판정(키워드 채점과 별도). 숫자·전화번호는 제외하고 셈
import json, re, sys, random, collections

VI = re.compile(r'[ăâđêôơưạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹĂÂĐÊÔƠƯ]')
def got(t):
    t = re.sub(r'031-490-\d+|\d', '', t or '')
    h = len(re.findall(r'[가-힣]', t)); k = len(re.findall(r'[぀-ヿ]', t)); c = len(re.findall(r'[一-鿿]', t))
    l = len(re.findall(r'[A-Za-z]', t)); v = len(VI.findall(t))
    if k >= 3 and k + c > h: return 'ja'
    if c > h: return 'zh'
    if v >= 3 and l + v > 3 * h: return 'vi'
    if l > 3 * h: return 'en/id'
    return 'ko'
def lang_ok(w, g): return g == w or (w in ('en', 'id') and g == 'en/id')

def boot(vals, n=2000, seed=7):
    if not vals: return (None, None)
    rnd = random.Random(seed); m = []
    for _ in range(n):
        s = [vals[rnd.randrange(len(vals))] for _ in vals]; m.append(sum(s) / len(s))
    m.sort(); return (m[int(.025 * n)], m[int(.975 * n) - 1])

d = json.load(open(sys.argv[1]))
qmeta = {q['id']: q for q in json.load(open('data/eval/talk-questions-p6.json'))['questions']}
per = collections.defaultdict(list)
for r in d['rows']:
    per[r['id']].append(r)
LANGS = ['ko', 'en', 'zh', 'ja', 'id', 'vi']
out = {}
print('언어 | 전체 정답률 [95% CI] | 답변 문항(15) | 범위 밖(5) | 잘못된 거절 | 언어 일치')
for L in LANGS:
    ids = [i for i in per if qmeta[i]['lang'] == L]
    acc = [sum(r['pass'] for r in per[i]) / len(per[i]) for i in ids]
    ans = [a for i, a in zip(ids, acc) if qmeta[i]['type'] == 'answer']
    ref = [a for i, a in zip(ids, acc) if qmeta[i]['type'] == 'refuse']
    rows = [r for i in ids for r in per[i]]
    fr = sum(1 for r in rows if r.get('falseRefusal'))
    nans = sum(1 for r in rows if qmeta[r['id']]['type'] == 'answer')
    lm = [lang_ok(L, got(r.get('answer'))) for r in rows if qmeta[r['id']]['type'] == 'answer']
    fails = collections.Counter(r['id'] for r in rows if not r['pass'])
    lo, hi = boot(acc)
    out[L] = {'questions': len(ids), 'runs': len(rows), 'accuracy': sum(acc) / len(acc), 'ci95': [lo, hi],
              'answerAcc': sum(ans) / len(ans), 'refuseAcc': sum(ref) / len(ref), 'falseRefusal': [fr, nans],
              'langMatch': [sum(lm), len(lm)], 'failedRuns': dict(fails)}
    print(f"{L} | {out[L]['accuracy']:.1%} [{lo:.1%}, {hi:.1%}] | {out[L]['answerAcc']:.1%} | {out[L]['refuseAcc']:.1%} | {fr}/{nans} | {sum(lm)}/{len(lm)}  실패:{dict(fails)}")
# 언어 간 차이: 같은 문항(base)끼리 짝지어 한국어 대비 차이(부트스트랩)
bases = sorted({q['base'] for q in qmeta.values()})
def accb(b, L):
    rs = per.get(f'{b}-{L}', []); return sum(r['pass'] for r in rs) / len(rs) if rs else None
diff = {}
for L in LANGS[1:]:
    ds = [accb(b, L) - accb(b, 'ko') for b in bases if accb(b, L) is not None and accb(b, 'ko') is not None]
    lo, hi = boot(ds); diff[L] = {'mean': sum(ds) / len(ds), 'ci95': [lo, hi]}
    print(f'{L} - ko: {diff[L]["mean"]:+.1%} [{lo:+.1%}, {hi:+.1%}]')
json.dump({'meta': {'source': sys.argv[1], 'method': '문항별 반복 평균 → 언어별 평균, 문항 단위 부트스트랩 2,000회. 차이는 같은 문항 짝(한국어 대비)'}, 'perLang': out, 'diffVsKo': diff},
          open(sys.argv[1].replace('-results.json', '-by-lang.json'), 'w'), ensure_ascii=False, indent=1)
