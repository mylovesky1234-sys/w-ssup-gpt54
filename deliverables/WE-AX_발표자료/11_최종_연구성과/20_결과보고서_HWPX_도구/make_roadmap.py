import sys, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import Polygon, FancyBboxPatch
fdir, out = sys.argv[1:3]
for f in ('NotoSansKR-Regular.ttf', 'NotoSansKR-Bold.ttf'): fm.fontManager.addfont(f'{fdir}/{f}')
plt.rcParams['font.family'] = 'Noto Sans KR'
OR, LOR, INK, G, LG = '#F47230', '#FDEBDD', '#222222', '#6B7078', '#EEF0F3'
steps = [
    ('STEP 1', '현장 적용', '완료', ['「위험신고119」 채택', '안내로봇 설계 적용', '연수 사례 활용', '(6회·56명)']),
    ('STEP 2', '고도화', '다음 단계', ['운영 로그 효과 측정', '(문의 감소·만족도)', '사람 정답셋 확대', '안내 자료 정기 보완']),
    ('STEP 3', '로봇 연동', '다음 단계', ['3개 기능 로봇 연동', '(TALK·PICK·VIEW)', '음성 대화·과정 추천', '길안내 대면 제공']),
    ('STEP 4', '타 기관 확산', '다음 단계', ['자료·시설 정보만 교체', '지방연수원 등 적용']),
]
texts = []
fig, ax = plt.subplots(figsize=(12, 4.3)); ax.set_xlim(0, 12); ax.set_ylim(0, 4.3); ax.axis('off')
w, gap, tip, y0, hh = 2.85, 0.13, 0.32, 3.0, 1.05
for i, (st, ttl, tag, items) in enumerate(steps):
    x = 0.12 + i * (w + gap)
    done = i == 0
    pts = [(x, y0), (x + w - tip, y0), (x + w, y0 + hh / 2), (x + w - tip, y0 + hh), (x, y0 + hh)]
    if i: pts.insert(5, (x + tip, y0 + hh / 2))
    pts = pts if not i else [(x, y0), (x + w - tip, y0), (x + w, y0 + hh / 2), (x + w - tip, y0 + hh), (x, y0 + hh), (x + tip, y0 + hh / 2)]
    ax.add_patch(Polygon(pts, closed=True, fc=OR if done else '#FFFFFF', ec=OR if done else G, lw=1.6))
    cx = x + w / 2 + (0.08 if i else -0.05)
    ax.text(cx, y0 + hh * 0.68, st, ha='center', va='center', fontsize=12, color='#FFFFFF' if done else G, fontweight='bold')
    ax.text(cx, y0 + hh * 0.30, ttl, ha='center', va='center', fontsize=16, color='#FFFFFF' if done else INK, fontweight='bold')
    # 본문 칸
    bx, by, bw, bh = x + 0.06, 0.18, w - 0.32, 2.55
    ax.add_patch(FancyBboxPatch((bx, by), bw, bh, boxstyle='round,pad=0.02,rounding_size=0.08', fc=LOR if done else LG, ec='none'))
    ax.text(bx + bw / 2, by + bh - 0.28, tag, ha='center', va='center', fontsize=11.5, color=OR if done else G, fontweight='bold')
    yy = by + bh - 0.78
    for it in items:
        cont = it.startswith('(')
        tx = ax.text(bx + 0.16, yy, ('   ' if cont else '· ') + it, ha='left', va='center', fontsize=12.5, color=INK); texts.append((tx, bx, bx + bw))
        yy -= 0.44
fig.canvas.draw(); r = fig.canvas.get_renderer()
for tx, x0, x1 in texts:
    e = tx.get_window_extent(r).transformed(ax.transData.inverted())
    assert e.x1 < x1 - 0.05, (tx.get_text(), e.x1, x1)
fig.savefig(out, dpi=260, bbox_inches='tight', pad_inches=0.05, facecolor='white')
print('saved', out)
