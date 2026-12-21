import sys, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch, Circle
fdir, out = sys.argv[1:3]
for f in ('NotoSansKR-Regular.ttf', 'NotoSansKR-Bold.ttf'): fm.fontManager.addfont(f'{fdir}/{f}')
plt.rcParams['font.family'] = 'Noto Sans KR'
OR, LOR, INK, G, LG, LINE = '#F47230', '#FEF1E8', '#222222', '#6B7078', '#F4F5F7', '#D5D8DE'
steps = [
    ('STEP 1', '현장 적용', True, ['「위험신고119」채택', '안내로봇 설계 반영', 'AI 연수 6회·56명']),
    ('STEP 2', '고도화', False, ['문의 감소 효과 측정', '사람 정답셋 확대', '안내 자료 정기 보완']),
    ('STEP 3', '로봇 연동', False, ['3대 기능 연동', '음성 대화·과정 추천', '대면 길안내']),
    ('STEP 4', '타 기관 확산', False, ['자료·시설 정보 교체', '지방연수원 등 적용']),
]
W_, H_ = 10.4, 3.7
fig, ax = plt.subplots(figsize=(W_, H_)); ax.set_xlim(0, W_); ax.set_ylim(0, H_); ax.axis('off')
n = len(steps); cw, gap = 2.47, 0.12; x0 = (W_ - n * cw - (n - 1) * gap) / 2
ly = 3.3                                   # 타임라인 높이
cxs = [x0 + i * (cw + gap) + cw / 2 for i in range(n)]
ax.plot([cxs[0], cxs[1]], [ly, ly], color=OR, lw=3, solid_capstyle='round', zorder=1)
ax.plot([cxs[1], cxs[-1]], [ly, ly], color=LINE, lw=3, ls=(0, (2, 1.6)), zorder=1)
texts = []
for i, (st, ttl, done, items) in enumerate(steps):
    cx = cxs[i]; x = cx - cw / 2
    ax.add_patch(Circle((cx, ly), 0.2, fc=OR if done else 'white', ec=OR if done else G, lw=2, zorder=3))
    ax.text(cx, ly, str(i + 1), ha='center', va='center', fontsize=12, fontweight='bold', color='white' if done else G, zorder=4)
    # 카드
    by, bh = 0.08, 2.78
    ax.add_patch(FancyBboxPatch((x, by), cw, bh, boxstyle='round,pad=0,rounding_size=0.12',
                                fc=LOR if done else 'white', ec=OR if done else LINE, lw=1.6 if done else 1.2, zorder=2))
    ax.text(x + 0.22, by + bh - 0.36, st, ha='left', va='center', fontsize=11, fontweight='bold', color=OR if done else G, zorder=4)
    # 상태 표시
    lab = '완료' if done else '다음 단계'
    pw = 0.6 if done else 0.92
    ax.add_patch(FancyBboxPatch((x + cw - 0.2 - pw, by + bh - 0.53), pw, 0.34, boxstyle='round,pad=0,rounding_size=0.17',
                                fc=OR if done else LG, ec='none', zorder=3))
    ax.text(x + cw - 0.2 - pw / 2, by + bh - 0.36, lab, ha='center', va='center', fontsize=10, fontweight='bold', color='white' if done else G, zorder=4)
    ax.text(x + 0.22, by + bh - 0.92, ttl, ha='left', va='center', fontsize=16, fontweight='bold', color=INK, zorder=4)
    ax.plot([x + 0.22, x + cw - 0.22], [by + bh - 1.28] * 2, color=OR if done else LINE, lw=1, zorder=3)
    yy = by + bh - 1.66
    for it in items:
        ax.add_patch(Circle((x + 0.27, yy), 0.045, fc=OR if done else G, ec='none', zorder=4))
        tx = ax.text(x + 0.4, yy, it, ha='left', va='center', fontsize=11.5, color=INK, zorder=4); texts.append((tx, x + cw - 0.08))
        yy -= 0.42
fig.canvas.draw(); r = fig.canvas.get_renderer()
for tx, x1 in texts:
    e = tx.get_window_extent(r).transformed(ax.transData.inverted())
    assert e.x1 < x1, (tx.get_text(), e.x1, x1)
fig.savefig(out, dpi=260, bbox_inches='tight', pad_inches=0.05, facecolor='white')
print('saved', out)
