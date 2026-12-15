"""사람 검수(블라인드) 채점 결과 집계: 채점된 엑셀 + review-key.json → 방식별 결과.
실행: python3 scripts/tally-human-review.py data/eval/v2/human-review-filled.xlsx
출력: data/eval/v2/human-review-summary.json (콘솔에도 출력)
"""
import json, os, sys, random
import openpyxl

ROOT = os.path.join(os.path.dirname(__file__), '..'); V2 = os.path.join(ROOT, 'data', 'eval', 'v2')
key = json.load(open(os.path.join(V2, 'review-key.json'), encoding='utf-8'))
wb = openpyxl.load_workbook(sys.argv[1], data_only=True)


def mean(v): return sum(v) / len(v) if v else None


def boot_diff(pairs, n=2000, seed=7):  # 문항 단위 대응 차이 CI
    r = random.Random(seed); m = []
    for _ in range(n):
        s = [pairs[r.randrange(len(pairs))] for _ in pairs]; m.append(mean(s))
    m.sort(); return [m[int(.025 * n)], m[int(.975 * n) - 1]]


# ---------- TALK ----------
talk = {}; memos = []
for row in wb['TALK 채점'].iter_rows(min_row=2, values_only=True):
    code = row[0]
    if code in key['talk']:
        k = key['talk'][code]; acc, suf, fab, memo = row[2], row[3], row[4], row[5]
        if memo: memos.append({'code': code, 'qid': k['qid'], 'cfg': k['cfg'], 'memo': memo})
        if acc in ('O', 'X'):
            talk[code] = {**k, 'acc': 1 if acc == 'O' else 0, 'suf': int(suf) if suf not in (None, '') else None, 'fab': None if fab in (None, '') else (1 if fab == '있음' else 0)}
T = {}
for cfg in 'ABCD':
    rs = [v for v in talk.values() if v['cfg'] == cfg]
    T[cfg] = {'n': len(rs), 'accurate': mean([r['acc'] for r in rs]), 'sufficiency': mean([r['suf'] for r in rs if r['suf']]),
              'fabricated': mean([r['fab'] for r in rs if r['fab'] is not None]),
              'autoAgree': mean([1 if (r['acc'] == 1) == (r['auto'] == 'O') else 0 for r in rs])}
byq = {}
for v in talk.values(): byq.setdefault(v['qid'], {})[v['cfg']] = v
pairs = [q['D']['acc'] - q['A']['acc'] for q in byq.values() if 'A' in q and 'D' in q]
pairsF = [q['D']['fab'] - q['A']['fab'] for q in byq.values() if 'A' in q and 'D' in q and q['A']['fab'] is not None and q['D']['fab'] is not None]
allr = list(talk.values())
conf = {'사람O_자동O': 0, '사람O_자동X': 0, '사람X_자동O': 0, '사람X_자동X': 0}
for r in allr: conf[f"사람{'O' if r['acc'] else 'X'}_자동{r['auto']}"] += 1
disagree = [{'code': c, 'qid': r['qid'], 'cfg': r['cfg'], 'human': 'O' if r['acc'] else 'X', 'auto': r['auto']} for c, r in talk.items() if (r['acc'] == 1) != (r['auto'] == 'O')]

# ---------- PICK ----------
pick = {}
pmemo = []
for row in wb['PICK 채점'].iter_rows(min_row=2, values_only=True):
    code = row[0]
    if code in key['pick'] and row[2] in ('O', '△', 'X'):
        pick[code] = {**key['pick'][code], 'g': row[2]}
        if row[3]: pmemo.append({'code': code, 'course': key['pick'][code]['name'], 'memo': row[3]})
P = {}
for m in ['R1(기존)', 'R3(하이브리드)']:
    items = [(v, x['rank']) for v in pick.values() for x in v['methods'] if x['m'] == m]
    P[m] = {'n': len(items), 'O': mean([1 if v['g'] == 'O' else 0 for v, _ in items]),
            'O_or_partial': mean([1 if v['g'] != 'X' else 0 for v, _ in items]),
            'score(O=1,△=0.5)': mean([{'O': 1, '△': .5, 'X': 0}[v['g']] for v, _ in items]),
            'top1_O': mean([1 if v['g'] == 'O' else 0 for v, rk in items if rk == 1])}
pp = {}
for v in pick.values():
    for x in v['methods']: pp.setdefault(v['profile'], {}).setdefault(x['m'], []).append({'O': 1, '△': .5, 'X': 0}[v['g']])
pdiff = [mean(d['R3(하이브리드)']) - mean(d['R1(기존)']) for d in pp.values() if 'R1(기존)' in d and 'R3(하이브리드)' in d]
llm = [v for v in pick.values()]
llmAgree = {'LLM정답_Y': mean([1 if v['g'] == 'O' else 0 for v in llm if v['llmTruth'] == 'Y']),
            'LLM정답_N': mean([1 if v['g'] == 'O' else 0 for v in llm if v['llmTruth'] != 'Y']),
            'nY': sum(1 for v in llm if v['llmTruth'] == 'Y'), 'nN': sum(1 for v in llm if v['llmTruth'] != 'Y')}

out = {'dataKind': 'human-review(blind)', 'note': '운영 담당자 1인 블라인드 채점. TALK 답변은 다국어 수정 전 ablation 1회차. PICK은 독립 30명 중 10명.',
       'talk': {'byConfig': T, 'scoredAnswers': len(talk), 'D_minus_A_accuracy': {'mean': mean(pairs), 'ci95': boot_diff(pairs), 'nQ': len(pairs)},
                'D_minus_A_fabricated': {'mean': mean(pairsF), 'ci95': boot_diff(pairsF), 'nQ': len(pairsF)},
                'autoVsHuman': {'agreement': mean([1 if (r['acc'] == 1) == (r['auto'] == 'O') else 0 for r in allr]), 'confusion': conf, 'disagreements': disagree},
                'memos': memos},
       'pick': {'byMethod': P, 'scoredCourses': len(pick), 'R3_minus_R1_score': {'mean': mean(pdiff), 'ci95': boot_diff(pdiff), 'nProfiles': len(pdiff)},
                'llmTruthVsHuman': llmAgree, 'memos': pmemo}}
json.dump(out, open(os.path.join(V2, 'human-review-summary.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in out.items()}, ensure_ascii=False, indent=1)[:6000])
