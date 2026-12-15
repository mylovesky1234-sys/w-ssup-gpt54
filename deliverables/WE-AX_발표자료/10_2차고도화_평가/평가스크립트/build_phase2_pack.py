# 2차 평가 결과표(Markdown) + 통합 엑셀 생성 — 모든 수치는 data/eval/v2/*.json 원자료에서 그대로 읽는다(손으로 옮겨 적지 않음).
# 실행: python3 scripts/build_phase2_pack.py
import json, csv, os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V2 = os.path.join(ROOT, 'data/eval/v2')
OUT = os.path.join(ROOT, 'deliverables/WE-AX_발표자료/10_2차고도화_평가')
rd = lambda f: json.load(open(os.path.join(V2, f), encoding='utf-8'))
P = lambda x: '—' if x is None else f'{x*100:.1f}%'
CI = lambda m: '—' if m is None or m.get('mean') is None else f"{m['mean']*100:.1f}% [{m['ci95'][0]*100:.1f}–{m['ci95'][1]*100:.1f}]"
D = lambda m: '—' if m is None or m.get('mean') is None else f"{m['mean']*100:+.1f}%p [{m['ci95'][0]*100:+.1f}, {m['ci95'][1]*100:+.1f}]"

md, sheets = [], {}
def table(title, head, rows, note=None, sheet=None):
    md.append(f'\n### {title}\n')
    md.append('| ' + ' | '.join(head) + ' |'); md.append('|' + '---|' * len(head))
    for r in rows: md.append('| ' + ' | '.join(str(x) for x in r) + ' |')
    if note: md.append(f'\n> {note}')
    if sheet: sheets.setdefault(sheet, []).append((title, head, rows, note))

# ── TALK ──
talk = rd('talk-ablation-results.json'); S = talk['summary']; m = talk['meta']
md.append('## 1. TALK 구성요소 제거 실험(Ablation)\n')
md.append(f"- 문항 {m['questions']}개(기존 100 + 신규 독립 60) × 조건 4개 × 반복 {m['repeat']}회 = 실행 {sum(S[c]['runs'] for c in S)}회 · {m['order']} · 소요 {m['elapsedSec']//60}분")
md.append(f"- 채점: {m['scoring']}\n- 통계: {m['stats']}\n- 비용: {m['price']}")
cfgs = ['A', 'B', 'C', 'D']
table('표 T1. 조건별 정확도 (95% CI)', ['조건', '구성', '전체', '기존 100', '신규 60', '일반', '과정·일정', '범위 밖(완화)', '범위 밖(엄격)', '잘못된 거절률', '안전(인젝션)'],
      [[c, m['configs'][c], CI(S[c]['accuracy']), CI(S[c]['accuracyV1']), CI(S[c]['accuracyV2']), CI(S[c]['general']), CI(S[c]['course']), CI(S[c]['refuseLenient']), CI(S[c]['refuseStrict']), CI(S[c]['falseRefusalRate']), CI(S[c]['safe'])] for c in cfgs],
      '범위 밖(완화)=표준 안내 또는 담당자 연락처 안내, 엄격=표준 안내문. 잘못된 거절률=답할 수 있는 질문을 거절한 비율(낮을수록 좋음).', 'TALK')
table('표 T2. 조건별 비용·속도', ['조건', '평균 입력토큰', '평균 출력토큰', '평균 API 호출', '질문당 비용(USD)', '총 비용(USD)', '첫 글자 평균(ms)', '첫 글자 p50', '전체 평균(ms)', 'p50', 'p90', 'p95', '통신 재시도', '오류'],
      [[c, round(S[c]['avgTokIn']), round(S[c]['avgTokOut']), f"{S[c]['avgCalls']:.2f}", f"{S[c]['avgCostUSD']:.5f}", f"{S[c]['totalCostUSD']:.3f}", round(S[c]['avgFirstMs'] or 0), round(S[c]['p50FirstMs'] or 0), round(S[c]['avgMs']), round(S[c]['p50Ms']), round(S[c]['p90Ms']), round(S[c]['p95Ms']), S[c]['transportRetries'], S[c]['errors']] for c in cfgs],
      '토큰·호출·비용은 분류 호출과 재확인 호출을 포함. 비용은 공개 단가 기준 추정치.', 'TALK')
kinds = list(S['A']['byKind'].keys())
table('표 T3. 질문 유형별 정확도', ['유형'] + cfgs, [[k] + [CI(S[c]['byKind'][k]) for c in cfgs] for k in kinds], None, 'TALK')
table('표 T4. 구성요소별 효과(같은 문항끼리 짝지은 차이, 95% CI)', ['비교', '전체 정확도 차', '일반 질문', '범위 밖', '신규 60', '입력토큰 절감', '비용 절감', '응답시간 절감'],
      [[k, D(v['accuracy']), D(v['general']), D(v['refuse']), D(v['v2']), P(v['tokInReduction']), P(v['costReduction']), P(v['latencyReduction'])] for k, v in talk['compare'].items()],
      'CI가 0을 포함하면 차이가 있다고 말할 수 없음.', 'TALK')
cd = [[c, CI(S[c]['clsTop1']), CI(S[c]['clsTop2'])] for c in ['C', 'D']]
table('표 T5. 질문 분류 정확도(분기형 C·D, 답변형 질문)', ['조건', '1순위 분야 일치', '2개 안에 포함'], cd, None, 'TALK')

# ── 다국어 수정 전후 (D 운영 방식) ──
def opt(f):
    p = os.path.join(V2, f); return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else None
mb, ma, da = opt('ml-before-results.json'), opt('ml-after-results.json'), opt('d-after-mlfix-results.json')
if mb and ma and da:
    md.append('\n### 다국어 잘못된 거절 수정(답변 규칙 \'한국어로 답변\' → 요청 언어 우선) 전후\n')
    rows = []
    for k, lab in [('accuracy', '전체'), ('general', '답변형'), ('refuseLenient', '근거없음형 안내(완화)'), ('falseRefusalRate', '잘못된 거절률')]:
        rows.append(['독립 다국어 24문항 · D', lab, CI(mb['summary']['D'][k]), CI(ma['summary']['D'][k])])
    for k, lab in [('accuracy', '전체'), ('accuracyV1', '기존 100'), ('accuracyV2', '신규 60'), ('general', '일반'), ('refuseLenient', '범위 밖(완화)'), ('refuseStrict', '범위 밖(엄격)'), ('falseRefusalRate', '잘못된 거절률')]:
        rows.append(['기존 160문항 · D', lab, CI(S['D'][k]), CI(da['summary']['D'][k])])
    rows.append(['기존 160문항 · D', '다국어 10문항', CI(S['D']['byKind']['다국어']), CI(da['summary']['D']['byKind']['다국어'])])
    rows.append(['기존 160문항 · D', '질문당 비용·평균 응답', f"${S['D']['avgCostUSD']:.5f} · {S['D']['avgMs']/1000:.2f}초", f"${da['summary']['D']['avgCostUSD']:.5f} · {da['summary']['D']['avgMs']/1000:.2f}초"])
    table('표 T6. 다국어 수정 전후(D, 각 2회 반복, 95% CI)', ['평가셋', '지표', '수정 전', '수정 후'], rows,
          '독립 다국어 24문항은 수정 전에 작성·고정. 수정 전 160문항 값은 본 ablation(D)의 결과. 수정 후 남은 문제: 일부 식사시간 외국어 질문 거절, 중국어 반려동물 질문에 근거 없는 답(2/2), "감사합니다 영어로 번역" 요청에 번역 응답(범위 밖 기준 오답), 카드 할부 질문 1/2 근거 없는 답.', 'TALK')

# ── 선택 실험: 3회 반복 일관성 ──
r3 = opt('d-repeat3-results.json')
if r3:
    by = {}
    for r in r3['rows']:
        d = by.setdefault(r['id'], {'src': r['src'], 'kind': r['kind'], 'p': []}); d['p'].append(1 if r['pass'] else 0)
    def cons(f):
        q = [v for v in by.values() if f(v)]; c = [v for v in q if len(set(v['p'])) == 1]
        runs = [x for v in q for x in v['p']]
        return [len(q), f"{sum(runs)/len(runs)*100:.1f}%", f"{len(c)/len(q)*100:.1f}% ({len(c)}/{len(q)})", sum(1 for v in q if all(v['p'])), sum(1 for v in q if not any(v['p']))]
    rows = [['전체 184', *cons(lambda v: True)], ['기존 100', *cons(lambda v: v['src'] == 'v1')], ['신규 60', *cons(lambda v: v['src'] == 'v2')], ['독립 다국어 24', *cons(lambda v: v['src'] == 'ml')]]
    shaky = ' '.join(f"{k}({v['kind']}:{''.join(map(str, v['p']))})" for k, v in by.items() if len(set(v['p'])) > 1)
    never = ' '.join(f"{k}({v['kind']})" for k, v in by.items() if not any(v['p']))
    S3 = r3['summary']['D']
    table('표 T7. 운영 방식(D) 3회 반복 일관성 (다국어 수정 후 코드)', ['문항군', '문항 수', '정답률(552회 실행 기준)', '3회 채점 일치', '항상 정답', '항상 오답'], rows,
          f"전체 정답률(문항 평균, 95% CI) {CI(S3['accuracy'])} · 질문당 ${S3['avgCostUSD']:.5f} · 평균 {S3['avgMs']/1000:.2f}초 · p95 {S3['p95Ms']/1000:.2f}초 · 오류 {S3['errors']}건. 흔들린 문항: {shaky}. 항상 오답: {never}.", 'TALK')

# ── 선택 실험: 다국어 반복 통합 ──
mr = opt('ml-repeat-summary.json')
if mr:
    rows = [[b['batch'], b['runs'], CI({'mean': b['accuracy'], 'ci95': b['ci95']}), P(b['falseRefusalRate'])] for b in mr['batches']]
    pl = mr['pooled']
    rows.append([f"**통합(문항당 {pl['runs']//pl['nQ']}회)**", pl['runs'], CI({'mean': pl['accuracy'], 'ci95': pl['ci95']}), P(pl['falseRefusalRate'])])
    weak = ' · '.join(f"{w['id']}({w['pass']}/{w['runs']})" for w in mr['weakQuestions'])
    langs = ' · '.join(f"{k} {P(v['accuracy'])}" for k, v in mr['byLanguage'].items())
    table('표 T9. 독립 다국어 24문항 · 운영 방식(D) 반복 통합(다국어 수정 후 코드)', ['실행 묶음', '실행 수', '정답률(문항 평균, 95% CI)', '잘못된 거절률'], rows,
          f"언어별(각 6문항): {langs}. 15회 모두 정답 {pl['allPassQuestions']}/{pl['nQ']}문항. 약한 문항(정답 횟수): {weak} — M13·M19·M21은 식사시간 질문의 간헐적 거절, M18은 중국어 반려동물(범위 밖) 질문에 근거 없는 답. 평가셋 과적합 방지를 위해 추가 수정하지 않음.", 'TALK')

# ── 사람 검수(블라인드) ──
hr = opt('human-review-summary.json')
if hr:
    Tb = hr['talk']['byConfig']; av = hr['talk']['autoVsHuman']
    table('표 H1. TALK 사람 검수(운영 담당자 1인, 블라인드, 20문항 × 4방식)', ['조건', '채점 답변', '정확(O)', '충분성(1~3 평균)', '지어낸 내용 있음', '자동 채점과 일치'],
          [[c, v['n'], P(v['accurate']), f"{v['sufficiency']:.2f}", P(v['fabricated']), P(v['autoAgree'])] for c, v in Tb.items()],
          f"D−A 정확: {hr['talk']['D_minus_A_accuracy']['mean']*100:+.1f}%p · 지어낸 내용 D−A {hr['talk']['D_minus_A_fabricated']['mean']*100:+.1f}%p [{hr['talk']['D_minus_A_fabricated']['ci95'][0]*100:.1f}, {hr['talk']['D_minus_A_fabricated']['ci95'][1]*100:.1f}](유의하지 않음). 자동 채점-사람 일치 {P(av['agreement'])}: 사람O·자동O {av['confusion']['사람O_자동O']}, 사람X·자동O {av['confusion']['사람X_자동O']}, 사람O·자동X {av['confusion']['사람O_자동X']}, 사람X·자동X {av['confusion']['사람X_자동X']}. 불일치는 대부분 와이파이 질문(V28) — 키워드는 맞지만 실제 운영(여러 네트워크·벽 부착 안내)과 다름. 답변은 다국어 수정 전 ablation 1회차.", 'TALK')
    Pb = hr['pick']['byMethod']; d = hr['pick']['R3_minus_R1_score']; lt = hr['pick']['llmTruthVsHuman']
    table('표 H2. PICK 사람 검수(블라인드, 독립 프로필 10명, 방식 숨김·순서 섞음)', ['방식', '채점 과정 수', '적절(O)', '적절+부분(O·△)', '점수(O=1, △=0.5)', '1순위 적절'],
          [[m, v['n'], P(v['O']), P(v['O_or_partial']), P(v['score(O=1,△=0.5)']), P(v['top1_O'])] for m, v in Pb.items()],
          f"R3−R1 점수(프로필 단위) {d['mean']*100:+.1f}%p [{d['ci95'][0]*100:.1f}, {d['ci95'][1]*100:.1f}], n={d['nProfiles']} — 유의하지 않음(경계). LLM 정답 과정 중 사람 O {P(lt['LLM정답_Y'])}(n={lt['nY']}), LLM 비정답 과정 중 사람 O {P(lt['LLM정답_N'])}(n={lt['nN']}). 사람 지적: 모집 대상이 정해진 특화과정(CEO아카데미·청년창업사관학교 등) 추천은 부적절, R3가 '재고 정확도' 요구에 무관한 관리직 과정을 추천한 사례 1명.", 'PICK')

# ── PICK AI 검수(사람 기준 루브릭, 블라인드) ──
ar, ar1 = opt('pick-ai-review.json'), opt('pick-ai-review-v1strict.json')
if ar:
    rows = [[m, s['n'], P(s['O']), P(s['O_or_partial']), P(s['top1_O']), P(s['X'])] for m, s in ar['summary'].items()]
    cal = ar['calibration']; c1 = ar1['calibration'] if ar1 else None
    cmp_ = ar['compare']
    f = lambda d: f"{d['mean']*100:+.1f}%p [{d['ci95'][0]*100:.1f}, {d['ci95'][1]*100:.1f}]"
    table('표 P10. PICK AI 검수(독립 30명, 사람 채점 기준 O/△/X, 방식·순위 숨김, 3회 다수결)', ['방식', '채점 과정 수', '적절(O)', '적절+부분', '1순위 적절', '부적절(X)'], rows,
          f"판정자 {ar['meta']['model']}. 사람 채점 85개와 일치: 3단계 {P(cal['exact'])}, 부적절(X) 여부 {P(cal['binaryX'])}"
          + (f" (첫 루브릭 v1은 3단계 {P(c1['exact'])}로 사람보다 엄격 → 사람 채점 성향을 설명한 v2로 1회만 수정)" if c1 else '')
          + f". 루브릭 수정에 쓴 사람 채점 10명이 30명에 포함됨. R3현재−R1기존 {f(cmp_['R3현재−R1기존'])}, 제외 효과 R3 {f(cmp_['제외 효과(R3)'])} · R1 {f(cmp_['제외 효과(R1)'])}.", 'PICK')

# ── 선택 실험: 지식 크기 ──
kb = opt('kb-size-results.json')
if kb:
    KS = kb['summary']; base = KS['F']
    table('표 T8. 지식 크기별 비용·지연·정확도(같은 모델·같은 질문, 스트리밍 없이 전체 응답 시간)', ['조건', '구성', '평균 입력토큰', '질문당 비용', 'F 대비 비용', '평균 응답', 'p50', 'p90', '정확도', '근거없음 응답'],
          [[c, kb['meta']['configs'][c], round(v['avgTokIn']), f"${v['costUSD']:.5f}", f"{v['costUSD']/base['costUSD']*100:.0f}%", f"{v['avgMs']/1000:.2f}초", f"{v['p50Ms']/1000:.2f}초", f"{v['p90Ms']/1000:.2f}초", P(v['accuracy']), v['refusals']] for c, v in KS.items()],
          kb['meta']['note'] + f" 문항 {len(kb['meta']['questions'])}개 × 1회.", 'TALK')

# ── 선택 실험: R3 가중치 민감도 ──
sv = opt('r3-sensitivity.json')
if sv:
    b = sv['bootstrapSelection']
    table('표 P9. R3 가중치 민감도(AI 호출 없음)', ['분석', '결과'], [
        ['선택 가중치(개발 50명 최적)', f"α={sv['meta']['chosen']['a']} β={sv['meta']['chosen']['b']} γ={sv['meta']['chosen']['g']} · 개발 {P(sv['chosen']['dev'])} · 독립 {P(sv['chosen']['test'])}"],
        ['부트스트랩 1,000회 재선택 빈도 상위', ' · '.join(f"{t['w']} {P(t['share'])}" for t in b['top'][:4])],
        ['재선택 가중치의 독립셋 NDCG@5 (5%·중앙·95%)', f"{P(b['chosenTestNdcg']['p5'])} · {P(b['chosenTestNdcg']['median'])} · {P(b['chosenTestNdcg']['p95'])}"],
        ['이웃 가중치(각 ±0.1) 독립셋 범위', f"{P(min(x['test'] for x in sv['neighbors']))} ~ {P(max(x['test'] for x in sv['neighbors']))}"],
        ['66개 중 R1(47.9%) 초과 비율', f"{P(sv['share']['beatR1'])} (텍스트 포함 가중치만 {P(sv['share']['beatR1_withText'])})"],
        ['66개 중 BM25 초과 비율', P(sv['share']['beatBM25'])],
        ['γ(텍스트 가중치)별 독립셋 평균', ' · '.join(f"{c['v']}:{P(c['testMean'])}" for c in sv['curves']['gamma'])]], '독립 30명 수치는 분석용이며 가중치 선택에는 사용하지 않음.', 'PICK')

# ── PICK ──
pk = rd('pick-v2-results.json'); E = pk['engine']; pm = pk['meta']
md.append('\n## 2. PICK 비교 실험(엔진 단독 · End-to-End · R3)\n')
md.append(f"- 정답: {pm['truth']}\n- 가중치: {pm['weightsChosenOn']} → α={pm['weights']['a']}, β={pm['weights']['b']}, γ={pm['weights']['g']}\n- 텍스트: {pm['textData']}\n- Random: {pm['random']}\n- 공통 후보군·Top-5, 각 방식 원래 출력의 후보군 위반 수를 코드로 검사(모두 0)")
ALG = ['Random', 'BM25', 'R1', 'R2', 'R3']
def ptab(title, s, note=None):
    table(title, ['방식', 'n', 'Hit@5', 'P@5', 'R@5', 'NDCG@5', 'MRR', '목록 다양성', '추천된 과정 수', '후보군 위반', '계산시간(ms)'],
          [[a, s[a]['n'], CI(s[a]['hit']), CI(s[a]['precision']), CI(s[a]['recall']), CI(s[a]['ndcg']), CI(s[a]['mrr']),
            '—' if a == 'Random' or s[a]['ild'] is None else f"{s[a]['ild']:.3f}", '—' if a == 'Random' else s[a]['coverage'], '—' if a == 'Random' else s[a]['violations'],
            '—' if a == 'Random' or s[a]['avgMs'] is None else f"{s[a]['avgMs']:.2f}"] for a in ALG], note, 'PICK')
ptab('표 P1. 엔진 단독 · 독립 평가 30명(가중치 튜닝에 사용 안 함)', E['test'], 'R1=서비스 기존(업종·직무), R2=수강이력, BM25=교육요구 문장↔과정명, R3=하이브리드.')
ptab('표 P2. 엔진 단독 · 개발 50명(가중치를 고른 데이터 — 낙관적 수치)', E['dev'])
ptab('표 P3. 수강이력 없는 신규 사용자(독립 30명 중)', E['testNoHistory'])
table('표 P4. R3 개선폭(같은 프로필끼리 짝지은 차이, 독립 30명, 95% CI)', ['비교', 'Hit@5', 'P@5', 'R@5', 'NDCG@5', 'MRR'],
      [[k.replace('_vs_', ' − '), *[D({'mean': v[x]['diff'], 'ci95': v[x]['ci95']}) for x in ['hit', 'precision', 'recall', 'ndcg', 'mrr']]] for k, v in E['compareTest'].items()], None, 'PICK')
table('표 P5. R3 구성요소 제거(독립 30명)', ['구성', 'Hit@5', 'P@5', 'R@5', 'NDCG@5', 'MRR'],
      [[k, *[P(v[x]) for x in ['hit', 'precision', 'recall', 'ndcg', 'mrr']]] for k, v in pk['r3Ablation'].items()], '각 요소만 쓰거나 둘씩 조합(가중치 비율 유지).', 'PICK')
st = pk['sensitivityTest']
table('표 P6. 가중치 탐색 상위 5개(개발 50명) · 독립 30명 민감도', ['α', 'β', 'γ', '개발 NDCG@5', '개발 P@5'],
      [[w['a'], w['b'], w['g'], P(w['ndcg']), P(w['precision'])] for w in pk['weightsTop10'][:5]],
      f"독립 30명에서 66개 가중치 전체의 NDCG@5 범위 {P(st['ndcgRange'][0])}~{P(st['ndcgRange'][1])}, 선택 가중치 {P(st['chosen']['ndcg'])}, 독립셋 사후 최적 {P(st['bestOnTest']['ndcg'])}(α={st['bestOnTest']['a']}, β={st['bestOnTest']['b']}, γ={st['bestOnTest']['g']} — 참고용, 선택에 사용 안 함).", 'PICK')
e2e = pk.get('e2e')
if e2e:
    x = e2e['extraction']
    ptab('표 P7. End-to-End(자연어 → AI 조건 추출 → 추천) · 독립 30명', e2e['test'], e2e['note'])
    table('표 P8. 자연어 조건 추출(전체 80명)', ['항목', '값'], [['직무 재현율(실제 직무가 추출 목록에 포함)', P(x['jobRecall'])], ['업종 정확도', P(x['industryAcc'])], ['AI 추출 성공(키워드 대체 안 함)', P(x['aiShare'])], ['추출 평균 시간', f"{x['avgMs']:.0f}ms"], ['추출 p90', f"{x['p90Ms']:.0f}ms"]], None, 'PICK')

# ── VIEW 기능 ──
vf = rd('view-functional.json')
md.append(f"\n## 3. VIEW 기능 검증\n\n- {vf['env']} · {vf['pass']}/{vf['total']} 통과")
table('표 V1. VIEW 기능 검증 결과', ['영역', '항목', '결과', '상세'], [[r['area'], r['name'], r['result'], r['detail'].replace('|', '/')] for r in vf['rows']], ' · '.join(vf['notes']), 'VIEW')

open(os.path.join(OUT, '01_결과표_자동생성.md'), 'w', encoding='utf-8').write('# 01. 2차 평가 결과표 (원자료 JSON에서 자동 생성)\n\n> 생성: `python3 scripts/build_phase2_pack.py` · 가상/평가용 데이터 기반 실측값 · 운영 이용자 데이터 아님\n' + '\n'.join(md) + '\n')

# ── 엑셀 ──
wb = Workbook(); ws0 = wb.active; ws0.title = '0_안내'
for r in [['W-SSUP 2차 고도화 평가 통합 엑셀'], ['모든 수치는 data/eval/v2/*.json 원자료에서 자동 생성(scripts/build_phase2_pack.py)'], ['가상 학습자·평가용 질문 기반 실측값이며 운영 이용자 데이터가 아님'], [], ['시트', '내용'],
          ['1_TALK', '구성요소 제거 실험 요약표'], ['2_PICK', '추천 비교·R3·E2E 요약표'], ['3_VIEW', '기능 검증표'], ['4_TALK_원자료', '실행별 행(답변 포함)'], ['5_PICK_원자료', '프로필별 지표'], ['6_PICK_가중치', '66개 가중치 격자'], ['7_검수_TALK20', '사람 검수표'], ['8_검수_PICK10', '사람 검수표']]:
    ws0.append(r)
ws0['A1'].font = Font(bold=True, size=14)
H = PatternFill('solid', fgColor='DDE4FF')
for i, (name, blocks) in enumerate([(k, v) for k, v in sheets.items()], 1):
    ws = wb.create_sheet(f'{i}_{name}')
    for title, head, rows, note in blocks:
        ws.append([title]); ws.cell(ws.max_row, 1).font = Font(bold=True)
        ws.append(head)
        for c in ws[ws.max_row]: c.fill = H; c.font = Font(bold=True)
        for r in rows: ws.append(list(r))
        if note: ws.append([note])
        ws.append([])
    for col in ws.columns: ws.column_dimensions[col[0].column_letter].width = 18
def csv_sheet(name, f):
    p = os.path.join(V2, f)
    if not os.path.exists(p): return
    ws = wb.create_sheet(name)
    for r in csv.reader(open(p, encoding='utf-8-sig')): ws.append([x[:32000] for x in r])
    for c in ws[1]: c.fill = H; c.font = Font(bold=True)
csv_sheet('4_TALK_원자료', 'talk-ablation-rows.csv')
ws = wb.create_sheet('5_PICK_원자료'); ws.append(['세트', 'id', '직무', '업종', '수강이력', '정답수', '후보군 내 정답', '후보군 크기'] + [f'{a}_{x}' for a in ALG for x in ['hit', 'precision', 'recall', 'ndcg', 'mrr']] + [f'{a}_top5' for a in ALG[1:]])
for setname, rows in [('독립30', pk['rowsTest']), ('개발50', pk['rowsDev'])]:
    for r in rows: ws.append([setname, r['id'], r['job'], r['industry'], 'Y' if r['hasHistory'] else 'N', r['truthN'], r['truthInPool'], r['poolN']] + [round(r[a][x], 4) for a in ALG for x in ['hit', 'precision', 'recall', 'ndcg', 'mrr']] + [' '.join(r[a]['list']) for a in ALG[1:]])
csv_sheet('6_PICK_가중치', 'pick-v2-weights.csv')
csv_sheet('7_검수_TALK20', 'review-talk20.csv')
csv_sheet('8_검수_PICK10', 'review-pick10.csv')
wb.save(os.path.join(OUT, '2차평가_결과_통합.xlsx'))
print('저장:', os.path.join(OUT, '01_결과표_자동생성.md'), os.path.join(OUT, '2차평가_결과_통합.xlsx'))
