"""독립 다국어 24문항 · 운영 방식(D) 반복 측정 통합 분석.
입력: ml-after(D 2회), d-repeat3(ml 3회), ml-repeat10(10회) → 문항별 평균 후 문항 단위 부트스트랩 95% CI.
출력: data/eval/v2/ml-repeat-summary.json
"""
import json, random, re, os

BASE = os.path.join(os.path.dirname(__file__), '..', 'data', 'eval', 'v2')
SRC = [('수정 직후(2회)', 'ml-after-results.json'), ('3회 반복', 'd-repeat3-results.json'), ('10회 반복', 'ml-repeat10-results.json')]


def lang(q):
    if re.search(r'[぀-ヿ]', q): return '일본어'
    if re.search(r'[一-鿿]', q): return '중국어'
    if re.search(r'(?i)bahasa|indonesia|apakah|berapa|bagaimana|di mana|jam', q): return '인도네시아어'
    return '영어'


def boot(vals, n=2000, seed=7):
    r = random.Random(seed); m = []
    for _ in range(n):
        s = [vals[r.randrange(len(vals))] for _ in vals]; m.append(sum(s) / len(s))
    m.sort(); return [m[int(0.025 * n)], m[int(0.975 * n) - 1]]


def mean(v): return sum(v) / len(v) if v else None


rows_all = []; batches = []
for name, f in SRC:
    d = json.load(open(os.path.join(BASE, f), encoding='utf-8'))
    rows = [r for r in d['rows'] if r['cfg'] == 'D' and r['src'] == 'ml']
    perq = {}
    for r in rows: perq.setdefault(r['id'], []).append(1 if r['pass'] else 0)
    qm = [mean(v) for v in perq.values()]
    batches.append({'batch': name, 'runs': len(rows), 'nQ': len(perq), 'accuracy': mean(qm), 'ci95': boot(qm),
                    'falseRefusalRate': mean([1 if r['falseRefusal'] else 0 for r in rows if r['type'] == 'answer'])})
    rows_all += rows

perq = {}
for r in rows_all: perq.setdefault(r['id'], {'q': r['q'], 'type': r['type'], 'p': []})['p'].append(1 if r['pass'] else 0)
qm = [mean(v['p']) for v in perq.values()]
bylang = {}
for k, v in perq.items(): bylang.setdefault(lang(v['q']), []).append(mean(v['p']))
weak = sorted([{'id': k, 'q': v['q'], 'type': v['type'], 'pass': sum(v['p']), 'runs': len(v['p'])} for k, v in perq.items() if mean(v['p']) < 1], key=lambda x: x['pass'] / x['runs'])
ans = [r for r in rows_all if r['type'] == 'answer']
out = {'dataKind': 'real-measured', 'note': '독립 다국어 24문항(수정 전 고정), 운영 방식 D, 3개 실행 묶음 통합',
       'batches': batches,
       'pooled': {'runs': len(rows_all), 'nQ': len(perq), 'accuracy': mean(qm), 'ci95': boot(qm),
                  'falseRefusalRate': mean([1 if r['falseRefusal'] else 0 for r in ans]),
                  'allPassQuestions': sum(1 for x in qm if x == 1)},
       'byLanguage': {k: {'nQ': len(v), 'accuracy': mean(v)} for k, v in bylang.items()},
       'weakQuestions': weak}
json.dump(out, open(os.path.join(BASE, 'ml-repeat-summary.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
