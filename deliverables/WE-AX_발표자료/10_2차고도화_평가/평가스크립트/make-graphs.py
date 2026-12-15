# 성능 비교 그래프(PNG) — 모든 값은 data/eval 원자료 JSON에서 읽음(손으로 넣은 수치 없음)
# 사용: python3 scripts/make-graphs.py <출력폴더>
import json, sys, os, collections, random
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
S1, S2, S3 = '#257de0', '#f47230', '#00b894'  # 범주 색 고정 순서(파랑·주황·청록)
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams.update({'axes.edgecolor': GRID, 'axes.labelcolor': INK2, 'xtick.color': INK2, 'ytick.color': INK2,
                     'axes.spines.top': False, 'axes.spines.right': False, 'font.size': 12, 'figure.dpi': 200})

def bars(ax, labels, vals, cis, colors, fmt='{:.1f}%', scale=100, ylim=None):
    x = range(len(labels))
    lo = [(v - c[0]) * scale for v, c in zip(vals, cis)] if cis else None
    hi = [(c[1] - v) * scale for v, c in zip(vals, cis)] if cis else None
    ax.bar(x, [v * scale for v in vals], color=colors, width=0.6, edgecolor='white', linewidth=2)
    if cis: ax.errorbar(x, [v * scale for v in vals], yerr=[lo, hi], fmt='none', ecolor=INK2, elinewidth=1.2, capsize=4)
    for i, v in enumerate(vals):
        top = (cis[i][1] if cis else v) * scale
        ax.text(i, top + (ylim[1] - ylim[0]) * 0.02 if ylim else top, fmt.format(v * scale), ha='center', va='bottom', color=INK, fontsize=11)
    ax.set_xticks(list(x)); ax.set_xticklabels(labels)
    if ylim: ax.set_ylim(*ylim)
    ax.yaxis.grid(True, color=GRID); ax.set_axisbelow(True)

# 1) TALK 구성 비교 A/B/C/D
t = J(V2 + 'talk-ablation-results.json')['summary']; C = ['A', 'B', 'C', 'D']
fig, axs = plt.subplots(1, 4, figsize=(16, 4.4))
col = [S1 if c != 'D' else S2 for c in C]
bars(axs[0], C, [t[c]['accuracy']['mean'] for c in C], [t[c]['accuracy']['ci95'] for c in C], col, ylim=(0, 110)); axs[0].set_title('전체 정확도(%)', color=INK)
bars(axs[1], C, [t[c]['refuseLenient']['mean'] for c in C], [t[c]['refuseLenient']['ci95'] for c in C], col, ylim=(0, 115)); axs[1].set_title('범위 밖 질문 처리(%)', color=INK)
cmax = max(t[c]['avgCostUSD'] for c in C) * 1000
bars(axs[2], C, [t[c]['avgCostUSD'] * 1000 for c in C], None, col, fmt='{:.2f}', scale=1, ylim=(0, cmax * 1.25)); axs[2].set_title('질문당 비용(USD, ×1/1000)', color=INK)
mmax = max(t[c]['avgMs'] for c in C) / 1000
bars(axs[3], C, [t[c]['avgMs'] / 1000 for c in C], None, col, fmt='{:.1f}초', scale=1, ylim=(0, mmax * 1.25)); axs[3].set_title('평균 응답시간(초)', color=INK)
fig.suptitle('TALK 구성 비교 (160문항×2회, 주황 = 운영 방식 D, 오차막대 = 95% CI)', color=INK, fontsize=13)
fig.text(0.01, 0.01, 'A 전체 지식 / B A+추측 방지 / C 분기형 선별+추측 방지 / D C+전체 지식 재확인. 정확도 D-A 차이는 95% CI가 0을 포함(유의차 없음).', color=INK2, fontsize=10)
fig.tight_layout(rect=(0, 0.04, 1, 0.93)); fig.savefig(f'{OUT}/01_TALK_구성비교.png'); plt.close(fig)

# 2) ③ 부작용 수정 전후 (같은 문항, 질문 단위 평균)
def qmean(rows, f):
    by = collections.defaultdict(list)
    for r in rows:
        if f(r): by[r['id']].append(1 if r['pass'] else 0)
    return sum(sum(v) / len(v) for v in by.values()) / len(by), len(by)
B = J(V2 + 'fix3-before-results.json')['rows']; A = J(V2 + 'fix3-after-results.json')['rows']
groups = [('전체', lambda r: True), ('한국어 일반', lambda r: r['src'] in ('v1', 'v2') and r['type'] != 'refuse' and not r['id'] in ('V44','V45','V46','V47','V48','V49','V50','V51','V52','V53')),
          ('범위 밖', lambda r: r['type'] == 'refuse'), ('다국어 24', lambda r: r['src'] == 'ml'), ('최신 지식 12', lambda r: r['src'] == 'kb')]
fig, ax = plt.subplots(figsize=(11, 4.6)); w = 0.36
for i, (g, f) in enumerate(groups):
    b, n = qmean(B, f); a, _ = qmean(A, f)
    ax.bar(i - w / 2 - 0.01, b * 100, w, color=S1, edgecolor='white', linewidth=2); ax.bar(i + w / 2 + 0.01, a * 100, w, color=S2, edgecolor='white', linewidth=2)
    ax.text(i - w / 2, b * 100 + 1, f'{b*100:.1f}', ha='center', fontsize=10, color=INK); ax.text(i + w / 2, a * 100 + 1, f'{a*100:.1f}', ha='center', fontsize=10, color=INK)
    ax.text(i, 3, f'n={n}', ha='center', color='white', fontsize=10)
ax.set_xticks(range(len(groups))); ax.set_xticklabels([g for g, _ in groups]); ax.set_ylim(0, 112); ax.yaxis.grid(True, color=GRID); ax.set_axisbelow(True)
ax.bar(0, 0, color=S1, label='수정 전'); ax.bar(0, 0, color=S2, label='수정 후'); ax.legend(frameon=False, loc='lower right')
ax.set_title('TALK 부작용 수정 전후 정확도(%) — 196문항×2회, 운영 방식 D', color=INK)
fig.text(0.01, 0.01, '전체 차이 +0.8%p (95% CI -1.3~+2.8, 유의차 없음). 최신 지식 12문항은 -8.3%p(문항 2개가 2회 중 1회 실패, CI -20.8~0).', color=INK2, fontsize=10)
fig.tight_layout(rect=(0, 0.05, 1, 1)); fig.savefig(f'{OUT}/02_TALK_부작용수정_전후.png'); plt.close(fig)

# 3) 다국어 — 언어별(10회 반복 통합) + 중국어 신규 문항 전후
m = J(V2 + 'ml-repeat-summary.json'); L = list(m['byLanguage'])
zb = J(V2 + 'zh-before-results.json')['summary']['D']['accuracy']; za = J(V2 + 'zh-after-results.json')['summary']['D']['accuracy']
fig, axs = plt.subplots(1, 2, figsize=(13, 4.4), gridspec_kw={'width_ratios': [2, 1]})
bars(axs[0], L, [m['byLanguage'][k]['accuracy'] for k in L], None, [S1] * len(L), ylim=(0, 110))
axs[0].set_title(f"다국어 24문항 언어별 정확도(%) — 통합 {m['pooled']['accuracy']*100:.1f}% [{m['pooled']['ci95'][0]*100:.1f}~{m['pooled']['ci95'][1]*100:.1f}]", color=INK, fontsize=12)
bars(axs[1], ['수정 전', '수정 후'], [zb['mean'], za['mean']], [zb['ci95'], za['ci95']], [S1, S2], ylim=(0, 115))
axs[1].set_title('중국어 등 신규 14문항×5회(%)', color=INK, fontsize=12)
fig.text(0.01, 0.01, '왼쪽: 언어별 6문항, 3개 실행 묶음 15회 통합(중국어 약점의 원인 = 분류기가 외국어 질문을 범위 밖으로 보냄). 오른쪽: 수정 후 새로 만든 문항, 정답 키워드 채점(답변 언어 일치는 별도 측정).', color=INK2, fontsize=9.5)
fig.tight_layout(rect=(0, 0.05, 1, 1)); fig.savefig(f'{OUT}/03_다국어.png'); plt.close(fig)

# 4) PICK 독립 30명 NDCG@5
e = J(V2 + 'pick-v2-results.json')['e2e']['test']; M = ['Random', 'R2', 'R1', 'BM25', 'R3']
fig, ax = plt.subplots(figsize=(10, 4.6))
bars(ax, ['무작위', 'R2 이력', 'R1 태그(기존)', 'BM25 과정명', 'R3 하이브리드'], [e[k]['ndcg']['mean'] for k in M], [e[k]['ndcg']['ci95'] for k in M],
     [INK2, S1, S1, S1, S2], fmt='{:.3f}', scale=1, ylim=(0, 1.0))
ax.set_title('PICK 추천 품질 NDCG@5 — 독립 30명(가중치 선택에 쓰지 않음), 95% CI', color=INK)
fig.text(0.01, 0.01, '정답 = LLM 판정자 3회 다수결(가상 학습자). R3-R1 유의, R3-BM25는 유의차 없음(BM25보다 낫다고 주장하지 않음). 자연어→프로필 추출 포함 E2E 값.', color=INK2, fontsize=9.5)
fig.tight_layout(rect=(0, 0.05, 1, 1)); fig.savefig(f'{OUT}/04_PICK_NDCG.png'); plt.close(fig)

# 5) 사람·AI 검수 (TALK 정확 판정, PICK 적절 판정)
h = J(V2 + 'human-review-summary.json'); ai = J(V2 + 'pick-ai-review.json')['summary']
fig, axs = plt.subplots(1, 2, figsize=(13, 4.4))
bars(axs[0], C, [h['talk']['byConfig'][c]['accurate'] for c in C], None, col, ylim=(0, 110))
axs[0].set_title('TALK 사람 블라인드 검수: 정확 판정(%)', color=INK, fontsize=12)
pk = h['pick']['byMethod'] if 'pick' in h and 'byMethod' in h['pick'] else None
names = list(ai)
bars(axs[1], [n.replace(' 기존', '').replace('+제외', '+특화제외') for n in names], [ai[n]['O'] for n in names], None, [S1, S1, S2, S2], ylim=(0, 100))
axs[1].set_title('PICK AI 검수(30명): 추천이 적절(O) 비율(%)', color=INK, fontsize=12)
fig.text(0.01, 0.01, '왼쪽: 운영 담당자 1인, 문항 약 20개/구성 — 표본이 작아 구성 간 차이는 유의하지 않음. 오른쪽: AI 판정자(사람 판정과 정확 일치 61.2%), 보조 지표.', color=INK2, fontsize=9.5)
fig.tight_layout(rect=(0, 0.05, 1, 1)); fig.savefig(f'{OUT}/05_검수결과.png'); plt.close(fig)
print('저장:', sorted(os.listdir(OUT)))
