"""보고서용 그래프: 원래 발표용 그래프 스크립트(원자료에서 값을 읽음)를 그대로 쓰고 모양만 바꿈.
- 색 통일 : 회색 = 비교 대상, 주황 = W-SSUP(최종)
- 그래프 안 큰 제목·긴 설명 제거(보고서 그림 제목과 중복) → 한 줄 범례만
- 글씨 크게(보고서에 줄여 넣었을 때 약 8~10pt), 그림 비율은 그대로
usage: python3 -I make_report_graphs.py <원래 스크립트> <출력 폴더> <글꼴 폴더>   (저장소 맨 위 폴더에서 실행)
"""
import sys, re, os
src, OUT, FD = sys.argv[1:4]
code = open(src, encoding='utf-8').read()
ORANGE, GRAY, LORANGE, DGRAY = '#F47230', '#B9BDC5', '#F8B990', '#6B7078'
# 1) 글꼴
code = code.replace("for f in ['/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc']:",
                    f"for f in ['{FD}/NotoSansKR-Bold.ttf', '{FD}/NotoSansKR-Regular.ttf']:")
# 1-2) 그림 3 축 제목 : 비용이 추정치임을 밝힘(공개 단가 기준)
assert "'질문당 비용(USD/1,000문항)'" in code
code = code.replace("'질문당 비용(USD/1,000문항)'", "'질문 1,000건당 추정 비용(USD)'")
# 2) 색
code = code.replace("BLUE, ORANGE, TEAL, GRAY, RED = '#257de0', '#f47230', '#00b894', '#b0b4bd', '#d6336c'",
                    f"BLUE, ORANGE, TEAL, GRAY, RED = '{GRAY}', '{ORANGE}', '{ORANGE}', '{GRAY}', '{ORANGE}'\nLORANGE, DGRAY = '{LORANGE}', '{DGRAY}'")
code = code.replace("c5 = [ORANGE, BLUE, BLUE, BLUE, GRAY, GRAY, GRAY, GRAY]", "c5 = [ORANGE, LORANGE, LORANGE, LORANGE, GRAY, GRAY, GRAY, GRAY]")
code = code.replace("color=ORANGE if l == 'ja' else BLUE", "color=ORANGE")
code = code.replace("cmap='Blues'", "cmap='Greys'")
code = code.replace("edgecolors=ORANGE, linewidths=2.5", "edgecolors=ORANGE, linewidths=3.5")
code = code.replace("color=BLUE, label='같은 γ 격자 평균'", "color=ORANGE, lw=2.5, label='같은 γ 격자 평균'")
code = code.replace("color=RED, lw=1, ls=':'", "color=DGRAY, lw=1.5, ls=':'").replace("color=TEAL, lw=1, ls=':'", "color=DGRAY, lw=1.5, ls='-.'")
code = code.replace("color=[TEAL, GRAY, RED, GRAY]", "color=[ORANGE, GRAY, GRAY, ORANGE]")
# 3) 글씨 크기
code = code.replace("'font.size': 12", "'font.size': 14, 'axes.titlesize': 15, 'axes.titleweight': 'bold', 'xtick.labelsize': 13, 'ytick.labelsize': 12, 'axes.labelsize': 13")
for a, b in (('fontsize=10.5', 'fontsize=13'), ('fontsize=9.5', 'fontsize=12'), ("fontsize=9, loc", "fontsize=12, loc"),
             ("fontsize=9)", "fontsize=12)"), ("fontsize=10)", "fontsize=12.5)"), ("labelsize=10)", "labelsize=12)")):
    code = code.replace(a, b)
code = code.replace("'axes.edgecolor': GRID", "'axes.edgecolor': '#BBBBBB'")
# 4) 그림 크기 : 가로 10인치, 비율 그대로
code = re.sub(r'figsize=\((\d+(?:\.\d+)?), (\d+(?:\.\d+)?)\)', lambda m: f'figsize=(10, {10 * float(m.group(2)) / float(m.group(1)):.4f})', code)
# 5) 큰 제목 → 한 줄 범례, 긴 설명 제거
code = code.replace("def save(fig, name, title, foot, rows, header):",
                    "def save(fig, name, title, foot, rows, header):\n    return save_report(fig, name)")
NOTE = {'G1_TALK_ABCD_정확도': '주황 = W-SSUP 운영(D)   |   오차막대 = 95% 신뢰구간',
        'G2_TALK_비용_응답시간': '주황 = W-SSUP 운영(D)   |   응답시간 : 진한 색 = 평균, 연한 색 = p95',
        'G4_PICK_방식비교': '주황 = R3 하이브리드(본 연구)   |   오차막대 = 95% 신뢰구간',
        'G5_R3_구성요소제거': '주황 = R3(본 연구)   |   오른쪽 : 주황 = 유의한 차이(*), 회색 = 유의하지 않음',
        'G6_R3_가중치민감도': '진한 점일수록 높음   |   주황 원 = 선택한 가중치(태그 0.3·이력 0.2·텍스트 0.5)',
        'G8_사람검수_자동채점': '왼쪽 주황 = W-SSUP 운영(D)   |   오른쪽 주황 = 사람·자동 채점이 일치한 답변',
        'S1_6개언어_병렬비교': '회색 = 수정 전   |   주황 = 수정 후'}
pre = f'''
NOTE = {NOTE!r}
def save_report(fig, name):
    for t in fig.texts[:]:
        t.remove()                                   # 범례(fig.legend)는 남기고 글 상자만 제거
    if fig._suptitle is not None:
        fig._suptitle.remove(); fig._suptitle = None
    for lg in fig.legends[:]:
        lg.remove()
    fig.tight_layout(rect=[0, 0, 1, 0.9])
    if name in NOTE:
        fig.text(0.99, 0.965, NOTE[name], ha='right', va='center', fontsize=12.5, color='#444444')
    fig.savefig(f'{{OUT}}/{{name}}.png', dpi=260, facecolor='white'); plt.close(fig)
'''
code = code.replace("def bars(ax,", pre + "\ndef bars(ax,", 1)
code = code[:code.index("with open(f'{OUT}/README.md'")]
# 6) 겹침 정리
for a, b in (("f'{vb:.0f}', ha='center', fontsize=12)", "f'{vb:.0f}', ha='center', fontsize=10)"),
             ("f'{va:.0f}', ha='center', fontsize=12)", "f'{va:.0f}', ha='center', fontsize=10)"),
             ("lab5 = ['R3 Full', 'w/o Tag', 'w/o History', 'w/o Text', 'R1', 'R2', 'BM25', 'Random']",
              "lab5 = ['R3\\n전체', '태그\\n제거', '이력\\n제거', '텍스트\\n제거', 'R1', 'R2', 'BM25', '무작위']"),
             ("axs[1].set_yticklabels(lab5[1:])", "axs[1].set_yticklabels([l.replace(chr(10), ' ') for l in lab5[1:]])"),
             ("'Full 대비 NDCG 차이(%p, 짝 비교 95% CI)'", "'R3 전체 대비 차이(%p, 95% 신뢰구간)'"),
             ("'응답시간(초, 진한=평균·연한=p95)'", "'응답시간(초)'"),
             ("axs[1].set_xticks(range(4)); axs[1].set_xticklabels(['사람O·자동O'", "axs[1].set_ylim(0, 84); axs[1].set_xticks(range(4)); axs[1].set_xticklabels(['사람O·자동O'")):
    assert a in code, a
    code = code.replace(a, b)
code = code.replace("axs[2].set_xticks(list(x)); axs[2].set_xticklabels(C);", "axs[2].set_ylim(0, max(t[c]['p95Ms'] for c in C) / 1000 * 1.18); axs[2].set_xticks(list(x)); axs[2].set_xticklabels(C);")
sys.argv = [src, OUT]
exec(compile(code, 'report_graphs', 'exec'), {'__name__': '__main__'})
print('ok')
