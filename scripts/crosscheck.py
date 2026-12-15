"""교차검증: 원자료(실행 행 단위)에서 주요 지표를 독립적으로 다시 계산하고, 결과 JSON의 요약값·문서(README·요약·결과표·엑셀)와 대조한다.
- 평가 스크립트의 요약 코드를 쓰지 않고 행 데이터에서 새로 계산(독립 구현)
- CI는 같은 방법(문항 단위 부트스트랩 2,000회)이지만 시드가 달라 소수점 수준 차이는 정상
실행: python3 scripts/crosscheck.py  → data/eval/v2/crosscheck.json, 콘솔 요약
"""
import json, os, random, math, re, glob
import openpyxl

ROOT = os.path.join(os.path.dirname(__file__), '..'); V2 = os.path.join(ROOT, 'data', 'eval', 'v2')
DOC = os.path.join(ROOT, 'deliverables', 'WE-AX_발표자료', '10_2차고도화_평가')
J = lambda f: json.load(open(os.path.join(V2, f), encoding='utf-8'))
mean = lambda v: sum(v) / len(v) if v else None
issues, checks = [], []


def boot(v, n=2000, seed=11):
    r = random.Random(seed); m = sorted(mean([v[r.randrange(len(v))] for _ in v]) for _ in range(n)); return [m[int(.025 * n)], m[int(.975 * n) - 1]]


def chk(name, recomputed, reported, tol=0.0005):
    ok = reported is not None and recomputed is not None and abs(recomputed - reported) <= tol
    checks.append({'항목': name, '재계산': recomputed, '보고값': reported, '일치': ok})
    if not ok: issues.append(f'{name}: 재계산 {recomputed} vs 보고 {reported}')


# ---------- TALK ablation ----------
T = J('talk-ablation-results.json'); rows = T['rows']; S = T['summary']
price_in, price_out = 1.0, 5.0  # meta.price: 입력 $1 / 출력 $5 per 1M(추정)
talk = {}
for c in 'ABCD':
    R = [r for r in rows if r['cfg'] == c]
    byq = {}
    for r in R: byq.setdefault(r['id'], []).append(r)
    qacc = {q: mean([1 if x['pass'] else 0 for x in v]) for q, v in byq.items()}
    ref = {q: v for q, v in qacc.items() if byq[q][0]['type'] == 'refuse'}
    ans = [x for x in R if x['type'] != 'refuse']
    fr_q = {}
    for x in ans: fr_q.setdefault(x['id'], []).append(1 if x['falseRefusal'] else 0)
    talk[c] = {'acc': mean(list(qacc.values())), 'qacc': qacc, 'refuse': mean(list(ref.values())), 'fr': mean([mean(v) for v in fr_q.values()]),
               'cost': mean([(x['tokIn'] * price_in + x['tokOut'] * price_out) / 1e6 for x in R]), 'ms': mean([x['ms'] for x in R]), 'runs': len(R), 'errors': sum(1 for x in R if not x['ok'])}
    chk(f'TALK {c} 정확도', talk[c]['acc'], S[c]['accuracy']['mean'])
    chk(f'TALK {c} 범위 밖(완화)', talk[c]['refuse'], S[c]['refuseLenient']['mean'])
    chk(f'TALK {c} 잘못된 거절률', talk[c]['fr'], S[c]['falseRefusalRate']['mean'])
    chk(f'TALK {c} 질문당 비용', talk[c]['cost'], S[c]['avgCostUSD'], 1e-6)
    chk(f'TALK {c} 평균 응답(ms)', talk[c]['ms'], S[c]['avgMs'], 0.5)
    chk(f'TALK {c} 실행 수', talk[c]['runs'], S[c]['runs'], 0)
qs = sorted(talk['A']['qacc'])
d = [talk['D']['qacc'][q] - talk['A']['qacc'][q] for q in qs]
dA = {'mean': mean(d), 'ci95': boot(d)}
refq = [q for q in qs if q in [r['id'] for r in rows if r['type'] == 'refuse']]
dr = [talk['D']['qacc'][q] - talk['A']['qacc'][q] for q in refq]
dR = {'mean': mean(dr), 'ci95': boot(dr), 'nQ': len(refq)}
rep = T['compare']['전체 효과(D−A)']
chk('TALK D−A 정확도 차이', dA['mean'], rep['accuracy']['mean'])
chk('TALK D−A 범위 밖 차이', dR['mean'], rep['refuse']['mean'] if 'refuse' in rep else None)
sig = lambda ci: ci[0] > 0 or ci[1] < 0
talk_note = {'D−A 정확도': dA, 'D−A 정확도 유의': sig(dA['ci95']), 'D−A 범위 밖': dR, 'D−A 범위 밖 유의': sig(dR['ci95']),
             '비용 절감률': 1 - talk['D']['cost'] / talk['A']['cost'], '응답 단축률': 1 - talk['D']['ms'] / talk['A']['ms'],
             '오류(실패 응답) 수': {c: talk[c]['errors'] for c in 'ABCD'}}
chk('TALK 비용 절감률(보고 50.5%)', round(talk_note['비용 절감률'], 3), 0.505, 0.0006)
chk('TALK 응답 단축률(보고 34.9%)', round(talk_note['응답 단축률'], 3), 0.349, 0.0006)

# ---------- TALK 3회 반복 · 다국어 통합 ----------
R3x = J('d-repeat3-results.json'); byq = {}
for r in R3x['rows']: byq.setdefault(r['id'], []).append(1 if r['pass'] else 0)
chk('TALK 3회 반복 정답률', mean([mean(v) for v in byq.values()]), R3x['summary']['D']['accuracy']['mean'])
chk('TALK 3회 일관 문항 비율(보고 98.4%)', round(mean([1 if len(set(v)) == 1 else 0 for v in byq.values()]), 3), 0.984, 0.0006)
chk('TALK 3회 반복 문항 수', len(byq), 184, 0)
ML = J('ml-repeat-summary.json'); allrows = []
for f in ['ml-after-results.json', 'd-repeat3-results.json', 'ml-repeat10-results.json']:
    allrows += [r for r in J(f)['rows'] if r['cfg'] == 'D' and r['src'] == 'ml']
byq = {}
for r in allrows: byq.setdefault(r['id'], []).append(1 if r['pass'] else 0)
chk('다국어 통합 정답률(15회)', mean([mean(v) for v in byq.values()]), ML['pooled']['accuracy'])
chk('다국어 통합 실행 수', len(allrows), 360, 0)

# ---------- 지식 크기 ----------
KB = J('kb-size-results.json')
for c, v in KB['summary'].items():
    rr = [r for r in KB['rows'] if r['cond'] == c] if 'rows' in KB and KB['rows'] and 'cond' in KB['rows'][0] else None
    if rr: chk(f'지식 크기 {c} 정확도', mean([1 if r['pass'] else 0 for r in rr]), v['accuracy'])

# ---------- PICK ----------
P = J('pick-v2-results.json'); truth = {t['id']: set(t['truth']) for t in json.load(open(os.path.join(ROOT, 'data', 'eval', 'pick', 'truth-new.json'), encoding='utf-8'))['items']}
K = 5
def ndcg(lst, G, gin):
    rel = [1 if c in G else 0 for c in lst[:K]]; dcg = sum(r / math.log2(i + 2) for i, r in enumerate(rel))
    idcg = sum(1 / math.log2(i + 2) for i in range(min(K, gin))); return dcg / idcg if idcg else 0
pick = {}; denom = {}
for m in ['BM25', 'R1', 'R2', 'R3']:
    vals, short = [], 0
    for r in P['rowsTest']:
        lst = r[m].get('list', []); vals.append(ndcg(lst, truth[r['id']], r['truthInPool']))
        if len(lst) < K: short += 1
    pick[m] = {'ndcg': mean(vals), 'perP': vals, 'n': len(vals), '5개 미만 반환 프로필': short}
    chk(f'PICK {m} NDCG@5(독립 30명)', pick[m]['ndcg'], P['engine']['test'][m]['ndcg']['mean'])
    denom[m] = {'프로필': len(vals), '5개 미만 반환': short, '반환 0개': sum(1 for r in P['rowsTest'] if not r[m].get('list'))}
dd = [a - b for a, b in zip(pick['R3']['perP'], pick['R1']['perP'])]; db = [a - b for a, b in zip(pick['R3']['perP'], pick['BM25']['perP'])]
pick_note = {'R3−R1': {'mean': mean(dd), 'ci95': boot(dd), '유의': sig(boot(dd))}, 'R3−BM25': {'mean': mean(db), 'ci95': boot(db), '유의': sig(boot(db))}, '분모': denom,
             '개발·독립 프로필 겹침': len(set(r['id'] for r in P['rowsDev']) & set(r['id'] for r in P['rowsTest']))}

# ---------- 사람 검수(PICK) 분모 ----------
key = J('review-key.json')['pick']; wb = openpyxl.load_workbook(os.path.join(V2, 'human-review-filled.xlsx'), data_only=True)
g = {r[0]: r[2] for r in wb['PICK 채점'].iter_rows(min_row=2, values_only=True) if r[0] in key}
human_denom = {}
for m in ['R1(기존)', 'R3(하이브리드)']:
    prof = {}
    for c, v in key.items():
        for x in v['methods']:
            if x['m'] == m: prof.setdefault(v['profile'], 0); prof[v['profile']] += 1
    human_denom[m] = {'프로필 수': len(prof), '과정 수': sum(prof.values()), '5개 미만 프로필': {p: n for p, n in prof.items() if n < 5}}
allp = sorted(set(v['profile'] for v in key.values()))
human_denom['채점 대상 프로필'] = allp
human_denom['R1 추천 없는 프로필'] = [p for p in allp if p not in {v['profile'] for v in key.values() for x in v['methods'] if x['m'] == 'R1(기존)'}]
human_denom['빈칸'] = sum(1 for c in key if g.get(c) not in ('O', '△', 'X'))
wt = {r[0]: r[2] for r in wb['TALK 채점'].iter_rows(min_row=2, values_only=True) if r[0] and '-' in str(r[0])}
human_denom['TALK 빈칸'] = [c for c, v in wt.items() if v not in ('O', 'X')]

# ---------- 문서 수치 일치 ----------
docs = {os.path.basename(f): open(f, encoding='utf-8').read() for f in [os.path.join(DOC, '00_README_2차고도화_평가.md'), os.path.join(DOC, '01_결과표_자동생성.md'), os.path.join(DOC, '04_챗GPT_공유용_요약.md')]}
xl = openpyxl.load_workbook(os.path.join(DOC, '2차평가_결과_통합.xlsx'), data_only=True)
docs['2차평가_결과_통합.xlsx'] = ' '.join(str(c) for ws in xl.worksheets[:4] for row in ws.iter_rows(values_only=True) for c in row if c is not None)
pct = lambda x: f'{x * 100:.1f}%'
KEY = {'TALK D 정확도': pct(talk['D']['acc']), 'TALK A 정확도': pct(talk['A']['acc']), 'TALK A 범위 밖': pct(talk['A']['refuse']), 'TALK D 비용': f"${talk['D']['cost']:.5f}",
       'TALK A 비용': f"${talk['A']['cost']:.5f}", 'PICK R3 NDCG': pct(pick['R3']['ndcg']), 'PICK R1 NDCG': pct(pick['R1']['ndcg']), 'PICK BM25 NDCG': pct(pick['BM25']['ndcg']),
       'PICK Random NDCG': pct(P['engine']['test']['Random']['ndcg']['mean']), '다국어 통합': pct(ML['pooled']['accuracy']), '3회 반복': pct(R3x['summary']['D']['accuracy']['mean'])}
doc_tab = {k: {d: (v in txt) for d, txt in docs.items()} for k, v in KEY.items()}
for k, m in doc_tab.items():
    for d, ok in m.items():
        if not ok and not (d == '2차평가_결과_통합.xlsx'): issues.append(f'문서 누락: {k}({KEY[k]}) 가 {d}에 없음')
# 문서에 남은 오래된 수치(예: 다국어 87.5%를 최종값처럼 쓴 경우) 탐지
stale = []
for d, txt in docs.items():
    for line in txt.splitlines():
        if '87.5%' in line and '50.0%' in line and '93.9' not in line: stale.append(f'{d}: {line.strip()[:120]}')
        if re.search(r'(?<![\d.])100%(?![\d])', line) and ('단독' not in line and '|' not in line and '→' not in line and '금지' not in line and 'CI' not in line): stale.append(f'{d}(100% 단독 표기 의심): {line.strip()[:120]}')

out = {'issues': issues, 'checks': checks, 'talk': talk_note, 'pick': pick_note, 'humanDenominators': human_denom, 'docNumbers': {k: {'값': KEY[k], **v} for k, v in doc_tab.items()}, 'staleOrRisky': stale}
json.dump(out, open(os.path.join(V2, 'crosscheck.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
print(f'점검 {len(checks)}개 · 불일치 {len(issues)}개'); [print(' -', i) for i in issues]
print(json.dumps({'talk': talk_note, 'pick': {k: v for k, v in pick_note.items()}, 'human': human_denom}, ensure_ascii=False, indent=1, default=str)[:3500])
print('주의 문구:'); [print(' -', s) for s in stale]
