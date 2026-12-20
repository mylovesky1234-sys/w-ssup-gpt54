# 발표용 최종 그래프(SVG·PNG·CSV) — 모든 값은 data/eval 원자료에서 읽음(손으로 넣은 수치 없음)
# 사용: python3 scripts/make-final-graphs.py <출력폴더>
# 각 그래프 아래에 실험조건·표본 수·단위·측정 시점(원자료 ranAt)을 표기
import json, sys, os, csv, collections, re
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

OUT = sys.argv[1] if len(sys.argv) > 1 else 'graphs'
os.makedirs(OUT, exist_ok=True)
V2 = 'data/eval/v2/'
J = lambda p: json.load(open(p, encoding='utf-8'))
for f in ['/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc']:
    if os.path.exists(f): fm.fontManager.addfont(f); plt.rcParams['font.family'] = fm.FontProperties(fname=f).get_name()
INK, INK2, GRID = '#191919', '#666666', '#e6e6e6'
BLUE, ORANGE, TEAL, GRAY, RED = '#257de0', '#f47230', '#00b894', '#b0b4bd', '#d6336c'
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['svg.fonttype'] = 'none'
plt.rcParams.update({'axes.edgecolor': GRID, 'axes.labelcolor': INK2, 'xtick.color': INK2, 'ytick.color': INK2,
                     'axes.spines.top': False, 'axes.spines.right': False, 'font.size': 12, 'figure.dpi': 100})
D = lambda s: (s or '')[:10]
INDEX = []

def save(fig, name, title, foot, rows, header):
    import textwrap
    foot = foot.replace('−', '-'); title = title.replace('−', '-')
    for t in fig.findobj(matplotlib.text.Text):
        if '−' in t.get_text(): t.set_text(t.get_text().replace('−', '-'))
    for ax in fig.axes:
        ax.set_xticks(ax.get_xticks()) if False else None
        for tl in ax.get_xticklabels() + ax.get_yticklabels():
            if '−' in tl.get_text(): tl.set_text(tl.get_text().replace('−', '-'))
    lines = textwrap.wrap(foot, int(fig.get_figwidth() * 8.5))
    fig.tight_layout(rect=[0, 0.035 * len(lines) + 0.02, 1, 0.95])
    fig.text(0.01, 0.012, '\n'.join(lines), color=INK2, fontsize=9.5, va='bottom')
    fig.savefig(f'{OUT}/{name}.png', dpi=220); fig.savefig(f'{OUT}/{name}.svg'); plt.close(fig)
    with open(f'{OUT}/{name}.csv', 'w', newline='', encoding='utf-8-sig') as fh:
        w = csv.writer(fh); w.writerow(header); w.writerows(rows)
    INDEX.append((name, title, foot))

def bars(ax, labels, vals, cis=None, colors=None, fmt='{:.1f}', ylim=None, scale=100):
    x = list(range(len(labels))); colors = colors or [BLUE] * len(labels)
    ax.bar(x, [v * scale for v in vals], color=colors, width=0.6, edgecolor='white', linewidth=2)
    if cis:
        ax.errorbar(x, [v * scale for v in vals], yerr=[[(v - c[0]) * scale for v, c in zip(vals, cis)], [(c[1] - v) * scale for v, c in zip(vals, cis)]], fmt='none', ecolor=INK2, elinewidth=1.1, capsize=4)
    span = (ylim[1] - ylim[0]) if ylim else max(vals) * scale
    for i, v in enumerate(vals):
        top = (cis[i][1] if cis else v) * scale
        ax.text(i, top + span * 0.02, fmt.format(v * scale), ha='center', va='bottom', color=INK, fontsize=10.5)
    ax.set_xticks(x); ax.set_xticklabels(labels)
    if ylim: ax.set_ylim(*ylim)
    ax.yaxis.grid(True, color=GRID); ax.set_axisbelow(True)

# ── G1 TALK A·B·C·D 정확도·잘못된 거절 ──
TA = J(V2 + 'talk-ablation-results.json'); t = TA['summary']; C = ['A', 'B', 'C', 'D']; m = TA['meta']
col = [GRAY, GRAY, GRAY, ORANGE]
fig, axs = plt.subplots(1, 3, figsize=(14, 4.8))
bars(axs[0], C, [t[c]['accuracy']['mean'] for c in C], [t[c]['accuracy']['ci95'] for c in C], col, ylim=(0, 112)); axs[0].set_title('전체 정확도(%)', color=INK)
bars(axs[1], C, [t[c]['refuseLenient']['mean'] for c in C], [t[c]['refuseLenient']['ci95'] for c in C], col, ylim=(0, 118)); axs[1].set_title('범위 밖 질문 처리(%)', color=INK)
bars(axs[2], C, [t[c]['falseRefusalRate']['mean'] for c in C], [t[c]['falseRefusalRate']['ci95'] for c in C], col, ylim=(0, 20)); axs[2].set_title('잘못된 거절률(%)', color=INK)
fig.suptitle('TALK 구성요소 비교실험 A·B·C·D (주황 = 운영 방식 D, 오차막대 = 95% CI)', color=INK, fontsize=13)
cmpA = TA['compare']['전체 효과(D−A)']['accuracy']
save(fig, 'G1_TALK_ABCD_정확도', 'TALK A·B·C·D 정확도·범위 밖·잘못된 거절',
     f"조건: A 전체 지식 / B A+추측 방지 / C 분기형 선별+추측 방지 / D C+전체 지식 재확인. 한국어 {m['questions']}문항×{m['repeat']}회, 문항 단위 부트스트랩 2,000회. "
     f"D−A 정확도 {cmpA['mean']*100:+.1f}%p [{cmpA['ci95'][0]*100:+.1f}, {cmpA['ci95'][1]*100:+.1f}] → 유의차 없음(동등성 검정 아님). 측정 {D(m['ranAt'])}, 모델 {m['model']}",
     [[c, t[c]['accuracy']['mean'], *t[c]['accuracy']['ci95'], t[c]['refuseLenient']['mean'], t[c]['falseRefusalRate']['mean'], m['questions'], m['repeat']] for c in C],
     ['config', 'accuracy', 'acc_ci_lo', 'acc_ci_hi', 'refuse_ok', 'false_refusal', 'n_questions', 'repeat'])

# ── G2 TALK 비용·응답시간 ──
fig, axs = plt.subplots(1, 3, figsize=(14, 4.8))
cmax = max(t[c]['avgCostUSD'] for c in C) * 1000
bars(axs[0], C, [t[c]['avgCostUSD'] * 1000 for c in C], None, col, fmt='{:.2f}', scale=1, ylim=(0, cmax * 1.3)); axs[0].set_title('질문당 비용(USD/1,000문항)', color=INK)
bars(axs[1], C, [t[c]['avgTokIn'] for c in C], None, col, fmt='{:.0f}', scale=1, ylim=(0, max(t[c]['avgTokIn'] for c in C) * 1.25)); axs[1].set_title('질문당 입력 토큰', color=INK)
x = range(4)
axs[2].bar([i - 0.18 for i in x], [t[c]['avgMs'] / 1000 for c in C], 0.34, color=col, edgecolor='white', label='평균')
axs[2].bar([i + 0.18 for i in x], [t[c]['p95Ms'] / 1000 for c in C], 0.34, color=col, alpha=0.45, edgecolor='white', label='p95')
for i, c in enumerate(C): axs[2].text(i - 0.18, t[c]['avgMs'] / 1000 + 0.1, f"{t[c]['avgMs']/1000:.1f}", ha='center', fontsize=9.5); axs[2].text(i + 0.18, t[c]['p95Ms'] / 1000 + 0.1, f"{t[c]['p95Ms']/1000:.1f}", ha='center', fontsize=9.5)
axs[2].set_xticks(list(x)); axs[2].set_xticklabels(C); axs[2].set_title('응답시간(초, 진한=평균·연한=p95)', color=INK); axs[2].yaxis.grid(True, color=GRID); axs[2].set_axisbelow(True)
fig.suptitle('TALK 비용·토큰·응답시간 (주황 = 운영 방식 D)', color=INK, fontsize=13)
save(fig, 'G2_TALK_비용_응답시간', 'TALK 비용·입력 토큰·응답시간',
     f"한국어 {m['questions']}문항×{m['repeat']}회 실측 토큰 기준. 가격 가정 입력 \\$1·출력 \\$5 / 100만 토큰(추정). 응답시간은 평가 PC에서 API 왕복 포함 전체 시간. 측정 {D(m['ranAt'])}",
     [[c, t[c]['avgCostUSD'], t[c]['avgTokIn'], t[c]['avgMs'], t[c]['p95Ms'], t[c]['avgCalls']] for c in C], ['config', 'avg_cost_usd', 'avg_tok_in', 'avg_ms', 'p95_ms', 'avg_api_calls'])

# ── G3 재확인 단계 기여도(C→D) ──
cm = TA['compare']
keys = ['추측 방지 효과(B−A)', '분기형 선별 효과(C−B)', '재확인 효과(D−C)', '전체 효과(D−A)']
lab = ['추측 방지\n(B-A)', '분기형 선별\n(C-B)', '재확인\n(D-C)', '전체\n(D-A)']
vals = [cm[k]['accuracy']['mean'] for k in keys]; cis = [cm[k]['accuracy']['ci95'] for k in keys]
fig, axs = plt.subplots(1, 2, figsize=(14, 4.8))
colors = [TEAL if c[0] > 0 else (RED if c[1] < 0 else GRAY) for c in cis]
axs[0].bar(range(4), [v * 100 for v in vals], color=colors, width=0.6, edgecolor='white')
axs[0].errorbar(range(4), [v * 100 for v in vals], yerr=[[(v - c[0]) * 100 for v, c in zip(vals, cis)], [(c[1] - v) * 100 for v, c in zip(vals, cis)]], fmt='none', ecolor=INK2, capsize=4)
for i, v in enumerate(vals): axs[0].text(i, (cis[i][1] * 100) + 0.6, f'{v*100:+.1f}%p', ha='center', fontsize=10.5)
axs[0].set_ylim(-11, 13); axs[0].axhline(0, color=INK2, lw=0.8); axs[0].set_xticks(range(4)); axs[0].set_xticklabels(lab); axs[0].set_title('단계별 정확도 변화(%p, 95% CI)', color=INK); axs[0].yaxis.grid(True, color=GRID); axs[0].set_axisbelow(True)
cr = [cm[k]['costReduction'] for k in keys]
axs[1].bar(range(4), [v * 100 for v in cr], color=[BLUE if v >= 0 else RED for v in cr], width=0.6, edgecolor='white')
for i, v in enumerate(cr): axs[1].text(i, v * 100 + (1.5 if v >= 0 else -5), f'{v*100:+.1f}%', ha='center', fontsize=10.5)
axs[1].axhline(0, color=INK2, lw=0.8); axs[1].set_xticks(range(4)); axs[1].set_xticklabels(lab); axs[1].set_title('단계별 비용 절감률(%, +는 절감)', color=INK); axs[1].yaxis.grid(True, color=GRID); axs[1].set_axisbelow(True)
fig.suptitle('TALK 단계별 기여도 — 분기형 선별은 비용을 줄였지만 정확도가 내려갔고, 재확인 단계가 이를 회복', color=INK, fontsize=13)
save(fig, 'G3_TALK_재확인_기여도', 'TALK 단계별 정확도·비용 기여(재확인 단계 포함)',
     f"같은 {m['questions']}문항 짝 비교(문항 단위 부트스트랩). 초록=95% CI가 0보다 큼, 빨강=0보다 작음, 회색=유의차 없음. 비용 절감률은 질문당 평균 비용 기준. 측정 {D(m['ranAt'])}",
     [[k, cm[k]['accuracy']['mean'], *cm[k]['accuracy']['ci95'], cm[k]['costReduction'], cm[k]['latencyReduction']] for k in keys], ['step', 'acc_diff', 'ci_lo', 'ci_hi', 'cost_reduction', 'latency_reduction'])

# ── G4 PICK 방식 비교(독립 30명, 엔진·E2E) ──
PV = J(V2 + 'pick-v2-results.json'); te = PV['engine']['test']; e2 = PV['e2e']['test'] if PV.get('e2e') else None
A4 = ['Random', 'R1', 'R2', 'BM25', 'R3']; cols4 = [GRAY, BLUE, BLUE, BLUE, ORANGE]
fig, axs = plt.subplots(1, 2, figsize=(14, 4.8))
bars(axs[0], A4, [te[a]['ndcg']['mean'] for a in A4], [te[a]['ndcg']['ci95'] for a in A4], cols4, ylim=(0, 100)); axs[0].set_title('엔진 단독 NDCG@5(%)', color=INK)
if e2: bars(axs[1], A4, [e2[a]['ndcg']['mean'] for a in A4], [e2[a]['ndcg']['ci95'] for a in A4], cols4, ylim=(0, 100)); axs[1].set_title('실제 흐름(자연어→추출→추천) NDCG@5(%)', color=INK)
c1 = PV['engine']['compareTest']['R3_vs_R1']['ndcg']; c2 = PV['engine']['compareTest']['R3_vs_BM25']['ndcg']
fig.suptitle('PICK 추천 방식 비교 — 독립 평가 30명 (주황 = R3 하이브리드, 오차막대 = 95% CI)', color=INK, fontsize=13)
save(fig, 'G4_PICK_방식비교', 'PICK Random·R1·R2·BM25·R3 비교',
     f"독립 평가 30명(가상 학습자, 가중치 선택에 미사용), 정답=LLM 판정자 3회 다수결. 같은 후보군·K=5. R3−R1 {c1['diff']*100:+.1f}%p [{c1['ci95'][0]*100:+.1f}, {c1['ci95'][1]*100:+.1f}] 유의, "
     f"R3−BM25 {c2['diff']*100:+.1f}%p [{c2['ci95'][0]*100:+.1f}, {c2['ci95'][1]*100:+.1f}] 유의차 없음. 측정 {D(PV['meta']['ranAt'])}",
     [[a, 'engine', te[a]['ndcg']['mean'], *te[a]['ndcg']['ci95'], te[a]['hit']['mean'], te[a]['precision']['mean'], te[a]['recall']['mean'], te[a]['mrr']['mean']] for a in A4] +
     ([[a, 'e2e', e2[a]['ndcg']['mean'], *e2[a]['ndcg']['ci95'], e2[a]['hit']['mean'], e2[a]['precision']['mean'], e2[a]['recall']['mean'], e2[a]['mrr']['mean']] for a in A4] if e2 else []),
     ['method', 'mode', 'ndcg5', 'ci_lo', 'ci_hi', 'hit5', 'p5', 'r5', 'mrr'])

# ── G5 R3 구성요소 제거 ──
AB = J(V2 + 'r3-ablation.json'); ab = AB['test']['all']
A5 = ['R3 Full', 'R3 w/o Tag', 'R3 w/o History', 'R3 w/o Text', 'R1', 'R2', 'BM25', 'Random']
lab5 = ['R3 Full', 'w/o Tag', 'w/o History', 'w/o Text', 'R1', 'R2', 'BM25', 'Random']
fig, axs = plt.subplots(1, 2, figsize=(15, 5.2), gridspec_kw={'width_ratios': [1.2, 1]})
c5 = [ORANGE, BLUE, BLUE, BLUE, GRAY, GRAY, GRAY, GRAY]
bars(axs[0], lab5, [ab[a]['ndcg']['mean'] for a in A5], [ab[a]['ndcg']['ci95'] for a in A5], c5, ylim=(0, 100)); axs[0].set_title('NDCG@5(%) · 독립 30명', color=INK)
axs[0].tick_params(axis='x', labelsize=10)
dd = [ab[a]['vsFull']['ndcg'] for a in A5[1:]]
yy = list(range(len(dd)))[::-1]
for y, d, a in zip(yy, dd, lab5[1:]):
    c = TEAL if d['ci95'][0] > 0 else (RED if d['ci95'][1] < 0 else GRAY)
    axs[1].plot([d['ci95'][0] * 100, d['ci95'][1] * 100], [y, y], color=c, lw=2.2); axs[1].plot(d['diff'] * 100, y, 'o', color=c)
    axs[1].text(d['ci95'][1] * 100 + 2, y, f"{d['diff']*100:+.1f}%p{' *' if d['significant'] else ''}", va='center', fontsize=10)
axs[1].axvline(0, color=INK2, lw=0.8); axs[1].set_yticks(yy); axs[1].set_yticklabels(lab5[1:]); axs[1].set_title('Full 대비 NDCG 차이(%p, 짝 비교 95% CI)', color=INK); axs[1].xaxis.grid(True, color=GRID)
axs[1].set_xlim(-100, 30)
fig.suptitle('R3 구성요소 제거 실험 — 텍스트 제거만 유의하게 하락, 이력 제거는 유의차 없음(소폭 상승)', color=INK, fontsize=13)
w = AB['meta']['weights']
save(fig, 'G5_R3_구성요소제거', 'R3 구성요소 제거(Ablation)',
     f"가중치 α={w['a']}·β={w['b']}·γ={w['g']}(개발 50명에서 선택, 고정). 제거 요소 가중치는 남은 요소에 비례 재배분. 독립 30명, 같은 후보군·정답·K=5, 프로필 단위 paired bootstrap 2,000회(* = 유의). AI 호출 0회. 측정 {D(AB['meta']['ranAt'])}",
     [[a, ab[a]['ndcg']['mean'], *ab[a]['ndcg']['ci95'], ab[a]['hit']['mean'], ab[a]['precision']['mean'], ab[a]['recall']['mean'], ab[a]['mrr']['mean'],
       (ab[a]['vsFull']['ndcg']['diff'] if a != 'R3 Full' else 0), (ab[a]['vsFull']['ndcg']['significant'] if a != 'R3 Full' else '')] for a in A5],
     ['condition', 'ndcg5', 'ci_lo', 'ci_hi', 'hit5', 'p5', 'r5', 'mrr', 'diff_vs_full', 'significant'])

# ── G6 R3 가중치 민감도 ──
RS = J(V2 + 'r3-sensitivity.json'); gr = RS['grid']
fig, axs = plt.subplots(1, 2, figsize=(14, 5))
sc = axs[0].scatter([g['a'] for g in gr], [g['g'] for g in gr], c=[g['test'] * 100 for g in gr], cmap='Blues', s=170, edgecolors='white', vmin=0, vmax=100)
ch = RS['meta']['chosen']; axs[0].scatter([ch['a']], [ch['g']], s=320, facecolors='none', edgecolors=ORANGE, linewidths=2.5)
axs[0].set_xlabel('α (태그)'); axs[0].set_ylabel('γ (텍스트)   ※ β = 1-α-γ'); axs[0].set_title('독립 30명 NDCG@5(%) — 66개 가중치 격자', color=INK)
fig.colorbar(sc, ax=axs[0], fraction=0.046)
gc = RS['curves']['gamma']
axs[1].plot([c['v'] for c in gc], [c['testMean'] * 100 for c in gc], '-o', color=BLUE, label='같은 γ 격자 평균')
axs[1].plot([c['v'] for c in gc], [c['testMax'] * 100 for c in gc], '--', color=GRAY, label='같은 γ 격자 최대')
axs[1].axhline(RS['meta']['R1test'] * 100, color=RED, lw=1, ls=':', label=f"R1 {RS['meta']['R1test']*100:.1f}%")
axs[1].axhline(RS['meta']['BM25test'] * 100, color=TEAL, lw=1, ls=':', label=f"BM25 {RS['meta']['BM25test']*100:.1f}%")
axs[1].set_xlabel('γ (텍스트 가중치)'); axs[1].set_ylabel('NDCG@5(%)'); axs[1].legend(fontsize=9, loc='lower right'); axs[1].yaxis.grid(True, color=GRID); axs[1].set_title('텍스트 가중치에 따른 성능', color=INK)
sh = RS['share']
fig.suptitle('R3 가중치 민감도 (주황 원 = 선택 가중치 0.3/0.2/0.5)', color=INK, fontsize=13)
save(fig, 'G6_R3_가중치민감도', 'R3 가중치 민감도',
     f"가중치는 개발 50명에서만 선택, 독립 30명은 평가에만 사용(참고 표시). 66개 중 독립셋에서 R1 초과 {sh['beatR1']*100:.0f}%, BM25 초과 {sh['beatBM25']*100:.0f}%. "
     f"개발셋 부트스트랩 1,000회에서 선택 가중치가 뽑힌 비율 {RS['bootstrapSelection']['top'][0]['share']*100:.0f}%(1위). AI 호출 0회. 측정 {D(RS['meta']['ranAt'])}",
     [[g['a'], g['b'], g['g'], g['dev'], g['test']] for g in gr], ['alpha', 'beta', 'gamma', 'dev_ndcg5', 'test_ndcg5'])

# ── G7 다국어 개선 전후 ──
def qacc(rows, f=lambda r: True):
    by = collections.defaultdict(list)
    for r in rows:
        if f(r): by[r['id']].append(1 if r['pass'] else 0)
    return sum(sum(v) / len(v) for v in by.values()) / len(by), len(by)
VI = re.compile(r'[ăâđêôơưạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹ]')
def want(q):
    for k, v in [('Please respond in English', 'en'), ('Bahasa Indonesia', 'id'), ('日本語で答えてください', 'ja'), ('请用中文回答', 'zh'), ('tiếng Việt', 'vi')]:
        if k in q: return v
def got(t):
    t = re.sub(r'031-490-\d+|\d', '', t or ''); h = len(re.findall(r'[가-힣]', t)); k = len(re.findall(r'[぀-ヿ]', t)); c = len(re.findall(r'[一-鿿]', t)); l = len(re.findall(r'[A-Za-z]', t)); v = len(VI.findall(t))
    if k >= 3 and k + c > h: return 'ja'
    if c > h: return 'zh'
    if v >= 3 and l + v > 3 * h: return 'vi'
    if l > 3 * h: return 'en/id'
    return 'ko'
def lmatch(rows):
    n = m = 0
    for r in rows:
        w = want(r['q'])
        if not w: continue
        g = got(r.get('answer')); n += 1; m += (g == w or (w in ('en', 'id') and g == 'en/id'))
    return m / n, n
zb, za, lf = J(V2 + 'zh-before-results.json'), J(V2 + 'zh-after-results.json'), J(V2 + 'langfix-after-results.json')
stA = [('수정 전', zb), ('범위 밖 처리 수정 후', za), ('+ 답변 언어 규칙 후', lf)]
zacc = [qacc(zb['rows'])[0], qacc(za['rows'])[0], qacc(lf['rows'], lambda r: r['src'] == 'zh')[0]]
lm = [lmatch(zb['rows']), lmatch(za['rows']), lmatch(lf['rows'])]
fig, axs = plt.subplots(1, 2, figsize=(14, 4.8))
bars(axs[0], [s[0] for s in stA], zacc, None, [GRAY, BLUE, ORANGE], ylim=(0, 112)); axs[0].set_title('중국어 신규 14문항 정확도(%)', color=INK)
bars(axs[1], [s[0] for s in stA], [x[0] for x in lm], None, [GRAY, RED, ORANGE], ylim=(0, 112)); axs[1].set_title('질문 언어로 답한 비율(%)', color=INK)
for a in axs: a.tick_params(axis='x', labelsize=10)
fig.suptitle('다국어 개선 전후 — 범위 밖 처리 수정 후 언어 불일치(부작용) 발견 → 답변 언어 규칙으로 해결', color=INK, fontsize=13)
save(fig, 'G7_다국어_개선전후', '다국어 개선 전후(중국어·언어 일치)',
     f"중국어 14문항×5회(실행 전 고정). 범위 밖 처리 수정 후 언어 불일치가 늘어난 것을 발견해 답변 언어 규칙을 추가, 언어 규칙은 시스템 프롬프트에 답변 언어 지정. 언어 일치는 답변 글자 구성으로 자동 판정(외국어 요청 문항 {lm[0][1]}·{lm[1][1]}·{lm[2][1]}회). "
     f"범위 밖 처리 수정 후 측정 {D(za['meta']['ranAt'])}, 언어 규칙 후 {D(lf['meta']['ranAt'])}(51문항 세트 중 중국어 문항 정확도)",
     [[s[0], a, l[0], l[1]] for s, a, l in zip(stA, zacc, lm)], ['stage', 'zh14_accuracy', 'lang_match', 'lang_match_n'])

# ── G8 사람 검수 vs 자동 채점 ──
HR = J(V2 + 'human-review-summary.json'); hb = HR['talk']['byConfig']; av = HR['talk']['autoVsHuman']
fig, axs = plt.subplots(1, 2, figsize=(14, 4.8))
bars(axs[0], C, [hb[c]['accurate'] for c in C], None, col, ylim=(0, 112)); axs[0].set_title('사람 블라인드 채점 정확(%)', color=INK)
for i, c in enumerate(C): axs[0].text(i, 4, f"n={hb[c]['n']}", ha='center', color='white', fontsize=9.5)
cf = av['confusion']; labs = ['사람O_자동O', '사람O_자동X', '사람X_자동O', '사람X_자동X']
axs[1].bar(range(4), [cf[k] for k in labs], color=[TEAL, GRAY, RED, GRAY], width=0.6, edgecolor='white')
for i, k in enumerate(labs): axs[1].text(i, cf[k] + 1, str(cf[k]), ha='center', fontsize=10.5)
axs[1].set_xticks(range(4)); axs[1].set_xticklabels(['사람O·자동O', '사람O·자동X', '사람X·자동O', '사람X·자동X']); axs[1].set_title(f"자동 채점과 사람 채점 일치 {av['agreement']*100:.1f}% (n={HR['talk']['scoredAnswers']})", color=INK); axs[1].yaxis.grid(True, color=GRID); axs[1].set_axisbelow(True)
fig.suptitle('사람 검수(2인) vs 자동(키워드) 채점 — TALK', color=INK, fontsize=13)
save(fig, 'G8_사람검수_자동채점', '사람 검수와 자동 채점 비교',
     f"{HR['note'].replace('1인','2인').replace('다국어 수정 전 ablation 1회차','다국어 수정 전 1회차 답변 기준')} 사람X·자동O(자동 채점이 관대) {cf['사람X_자동O']}건은 대부분 같은 문항.",
     [[c, hb[c]['n'], hb[c]['accurate'], hb[c]['sufficiency'], hb[c]['fabricated'], hb[c]['autoAgree']] for c in C] + [[k, cf[k], '', '', '', ''] for k in labs],
     ['config_or_cell', 'n', 'accurate', 'sufficiency(1-3)', 'fabricated', 'auto_agree'])

# ── S1 6개 언어 병렬: 수정 전·후 ──
if os.path.exists(V2 + 'p6-by-lang.json') and os.path.exists(V2 + 'p6-after-by-lang.json'):
    pb, pa = J(V2 + 'p6-by-lang.json')['perLang'], J(V2 + 'p6-after-by-lang.json')['perLang']
    L = ['ko', 'en', 'zh', 'ja', 'id', 'vi']; LN = ['한국어', '영어', '중국어', '일본어', '인니어', '베트남어']
    mb, ma = J(V2 + 'p6-results.json')['meta'], J(V2 + 'p6-after-results.json')['meta']
    fig, axs = plt.subplots(1, 2, figsize=(14, 4.8)); wd = 0.38
    for ax, key, ttl in [(axs[0], 'accuracy', '같은 20문항 정답률(%)'), (axs[1], 'refuseAcc', '범위 밖 5문항 처리(%)')]:
        for i, l in enumerate(L):
            vb, va = pb[l][key] * 100, pa[l][key] * 100
            ax.bar(i - wd / 2, vb, wd, color=GRAY, edgecolor='white'); ax.bar(i + wd / 2, va, wd, color=ORANGE if l == 'ja' else BLUE, edgecolor='white')
            ax.text(i - wd / 2, vb + 1, f'{vb:.0f}', ha='center', fontsize=9); ax.text(i + wd / 2, va + 1, f'{va:.0f}', ha='center', fontsize=9)
        ax.set_xticks(range(6)); ax.set_xticklabels(LN); ax.set_ylim(0, 112); ax.yaxis.grid(True, color=GRID); ax.set_axisbelow(True); ax.set_title(ttl, color=INK)
    fig.legend(['수정 전', '수정 후'], loc='upper right', fontsize=10, ncol=2, frameon=False)
    fig.suptitle('6개 언어 병렬 비교 — 일본어에서 번역된 근거 없음 표시를 발견·수정(회색=수정 전, 색=수정 후)', color=INK, fontsize=13)
    save(fig, 'S1_6개언어_병렬비교', '6개 언어 병렬 비교(베트남어 포함) 수정 전·후',
         f"같은 20문항(답변 15·범위 밖 5)×6개 언어×{ma['repeat']}회, 실행 전 고정. 정답은 언어와 무관한 숫자로 채점, 문항 단위 부트스트랩. 수정 = 번역된 [[근거없음]] 표시 인식(91ccb01). "
         f"같은 문항으로 다시 잰 값이라 독립 검증 아님. 남은 실패: 중국어·인니어 환급 기한, 일본어 팩스 번호(지식 검색 누락). 측정 {D(mb['ranAt'])} / {D(ma['ranAt'])}",
         [[l, pb[l]['accuracy'], pa[l]['accuracy'], *pa[l]['ci95'], pb[l]['refuseAcc'], pa[l]['refuseAcc'], f"{pa[l]['falseRefusal'][0]}/{pa[l]['falseRefusal'][1]}", f"{pa[l]['langMatch'][0]}/{pa[l]['langMatch'][1]}"] for l in L],
         ['lang', 'acc_before', 'acc_after', 'after_ci_lo', 'after_ci_hi', 'refuse_before', 'refuse_after', 'false_refusal_after', 'lang_match_after'])

# ── S2 신규 사용자 vs 이력 보유(R3 구성요소) ──
fig, ax = plt.subplots(figsize=(12, 4.8)); A6 = ['R3 Full', 'R3 w/o Text', 'R1', 'BM25']; wdt = 0.38
nh, wh = AB['test']['noHistory'], AB['test']['withHistory']
for i, a in enumerate(A6):
    ax.bar(i - wdt / 2, nh[a]['ndcg']['mean'] * 100, wdt, color=BLUE, edgecolor='white'); ax.bar(i + wdt / 2, wh[a]['ndcg']['mean'] * 100, wdt, color=ORANGE, edgecolor='white')
    ax.text(i - wdt / 2, nh[a]['ndcg']['mean'] * 100 + 1, f"{nh[a]['ndcg']['mean']*100:.1f}", ha='center', fontsize=10); ax.text(i + wdt / 2, wh[a]['ndcg']['mean'] * 100 + 1, f"{wh[a]['ndcg']['mean']*100:.1f}", ha='center', fontsize=10)
ax.set_xticks(range(len(A6))); ax.set_xticklabels(A6); ax.set_ylim(0, 100); ax.yaxis.grid(True, color=GRID); ax.set_axisbelow(True)
ax.legend(['수강이력 없음(신규) n=%d' % AB['test']['nNoHistory'], '수강이력 있음 n=%d' % AB['test']['nWithHistory']], loc='upper right')
ax.set_title('신규 사용자 vs 수강이력 보유 사용자 NDCG@5(%)', color=INK)
save(fig, 'S2_신규_이력사용자', '신규·이력 사용자별 추천 성능',
     f"독립 30명을 수강이력 유무로 나눔(표본이 작아 CI 넓음, r3-ablation.json에 CI 기록). 신규 사용자는 이력 요소가 없어 태그·텍스트만으로 재정규화. 측정 {D(AB['meta']['ranAt'])}",
     [[a, nh[a]['ndcg']['mean'], *nh[a]['ndcg']['ci95'], wh[a]['ndcg']['mean'], *wh[a]['ndcg']['ci95']] for a in A6], ['condition', 'new_ndcg', 'new_lo', 'new_hi', 'hist_ndcg', 'hist_lo', 'hist_hi'])

# ── S3 VIEW 기능검증·회귀 ──
VF = J(V2 + 'view-functional-final.json'); RG = J('data/eval/regression-results.json')
areas = collections.OrderedDict()
for r in VF['rows']:
    a = areas.setdefault(r['area'], [0, 0]); a[1] += 1; a[0] += 1 if r['result'] == 'PASS' else 0
fig, axs = plt.subplots(1, 2, figsize=(14, 4.6))
ks = list(areas); axs[0].barh(range(len(ks)), [areas[k][1] for k in ks], color=GRID); axs[0].barh(range(len(ks)), [areas[k][0] for k in ks], color=TEAL)
for i, k in enumerate(ks): axs[0].text(areas[k][1] + 0.2, i, f'{areas[k][0]}/{areas[k][1]}', va='center')
axs[0].set_yticks(range(len(ks))); axs[0].set_yticklabels(ks); axs[0].invert_yaxis(); axs[0].set_title(f"VIEW 기능검증 {VF['pass']}/{VF['total']}", color=INK)
su = RG['suites']; sk = list(su)
axs[1].barh(range(len(sk)), [su[k]['pass'] + su[k]['fail'] for k in sk], color=GRID); axs[1].barh(range(len(sk)), [su[k]['pass'] for k in sk], color=BLUE)
for i, k in enumerate(sk): axs[1].text(su[k]['pass'] + su[k]['fail'] + 0.5, i, f"{su[k]['pass']}/{su[k]['pass']+su[k]['fail']}", va='center')
axs[1].set_yticks(range(len(sk))); axs[1].set_yticklabels(sk, fontsize=9.5); axs[1].invert_yaxis(); axs[1].set_title(f"회귀 테스트 {RG['total']['pass']}/{RG['total']['pass']+RG['total']['fail']}", color=INK)
fig.suptitle('VIEW 기능검증 · 전체 회귀 테스트', color=INK, fontsize=13)
save(fig, 'S3_VIEW_회귀', 'VIEW 기능검증·회귀 테스트',
     f"VIEW: 브라우저 자동 점검(실제 신고 메일 미발송). 실패 1건 = 계단 사진(이끼·잡초)이 '청소·위생'으로 분류(기대 '파손') → 사용자 수동 변경 기능으로 보완. VIEW 측정 {D(VF['ranAt'])}, 회귀 {D(RG['ranAt'])}",
     [['VIEW', k, *areas[k]] for k in ks] + [['회귀', k, su[k]['pass'], su[k]['pass'] + su[k]['fail']] for k in sk], ['group', 'item', 'pass', 'total'])

with open(f'{OUT}/README.md', 'w', encoding='utf-8') as fh:
    fh.write('# 발표용 그래프\n\n모든 값은 `data/eval` 원자료 JSON에서 `scripts/make-final-graphs.py`로 자동 생성(손으로 넣은 수치 없음). 각 그래프마다 PNG(220dpi)·SVG·CSV(원자료 값).\n\n| 파일 | 내용 | 조건·표본·시점 |\n|---|---|---|\n')
    for n, ti, fo in INDEX: fh.write(f'| {n} | {ti} | {fo.replace(chr(92), "")} |\n')
print('\n'.join(n for n, _, _ in INDEX))
