# 최종 연구성과 묶음(11_최종_연구성과) 조립 + ZIP
# - 원자료·스크립트·소스·스크린샷을 복사하고(개인 이메일·계정명 가림), 통합 엑셀을 원자료에서 생성
# 실행: python3 scripts/build_final_pack.py
import os, shutil, glob, json, csv, re, zipfile
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ROOT, 'deliverables/WE-AX_발표자료')
OUT = os.path.join(BASE, '11_최종_연구성과')
P2 = os.path.join(BASE, '10_2차고도화_평가')
MASK = [(re.compile(r'[A-Za-z0-9._%+-]+@gmail\.com'), 'report-inbox@example.com'), (re.compile('my' + 'lovesky1234-sys'), 'OWNER')]

def masked_copy(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.splitext(src)[1].lower() in ('.js', '.mjs', '.cjs', '.py', '.html', '.md', '.json', '.csv', '.txt', '.example'):
        t = open(src, encoding='utf-8', errors='surrogateescape').read()
        for r, s in MASK: t = r.sub(s, t)
        open(dst, 'w', encoding='utf-8', errors='surrogateescape').write(t)
    else:
        shutil.copy2(src, dst)

def fresh(d):
    p = os.path.join(OUT, d)
    if os.path.isdir(p): shutil.rmtree(p)
    os.makedirs(p); return p

# 04 원자료
d = fresh('04_실험_원자료')
for f in glob.glob(os.path.join(ROOT, 'data/eval/**/*'), recursive=True):
    if os.path.isfile(f): masked_copy(f, os.path.join(d, os.path.relpath(f, os.path.join(ROOT, 'data/eval'))))
# 05 평가 스크립트
d = fresh('05_평가_스크립트')
for f in glob.glob(os.path.join(ROOT, 'scripts/*')) + glob.glob(os.path.join(ROOT, 'tests/**/*'), recursive=True):
    if os.path.isfile(f): masked_copy(f, os.path.join(d, os.path.relpath(f, ROOT)))
# 11 최종 소스
d = fresh('11_최종_소스코드')
for f in ['index.html', 'admin.html', 'stats.html', 'pick-engine.js', 'pick-r3.js', 'courses-2026.js', 'package.json', 'vercel.env.local.example'] + [os.path.relpath(x, ROOT) for x in glob.glob(os.path.join(ROOT, 'api/**/*.js'), recursive=True)]:
    if os.path.exists(os.path.join(ROOT, f)): masked_copy(os.path.join(ROOT, f), os.path.join(d, f))
# 09 PC 스크린샷(2차) 추가 — 모바일_6개폭은 유지
pc = os.path.join(OUT, '09_PC_모바일_스크린샷/2차_PC_모바일_화면')
if os.path.isdir(pc): shutil.rmtree(pc)
if os.path.isdir(os.path.join(P2, '스크린샷')): shutil.copytree(os.path.join(P2, '스크린샷'), pc)

# 03 통합 엑셀(원자료에서 생성)
d = fresh('03_통합_성능평가_엑셀')
wb = Workbook(); wb.remove(wb.active)
def sheet(name, header, rows, note=''):
    ws = wb.create_sheet(name[:31])
    if note: ws.append([note]); ws['A1'].font = Font(italic=True, color='666666')
    ws.append(header)
    for c in ws[ws.max_row]: c.font = Font(bold=True); c.fill = PatternFill('solid', fgColor='E8F0FE')
    for r in rows: ws.append(r)
    for col in ws.columns: ws.column_dimensions[col[0].column_letter].width = 16
G = os.path.join(OUT, '08_발표용_그래프')
for f in sorted(glob.glob(os.path.join(G, '*.csv'))):
    rows = list(csv.reader(open(f, encoding='utf-8-sig')))
    conv = [[(float(x) if re.fullmatch(r'-?\d+(\.\d+)?(e-?\d+)?', x or '') else x) for x in r] for r in rows[1:]]
    sheet(os.path.basename(f)[:-4], rows[0], conv, '그래프 원자료 값(08_발표용_그래프 README의 조건 참고)')
V2 = os.path.join(ROOT, 'data/eval/v2')
for tag, f in [('6개언어_수정전', 'p6-by-lang.json'), ('6개언어_수정후', 'p6-after-by-lang.json')]:
    p = os.path.join(V2, f)
    if os.path.exists(p):
        pl = json.load(open(p, encoding='utf-8'))['perLang']
        sheet(tag, ['언어', '정답률', 'CI 하한', 'CI 상한', '답변 문항', '범위 밖', '잘못된 거절', '언어 일치'],
              [[l, v['accuracy'], *v['ci95'], v['answerAcc'], v['refuseAcc'], f"{v['falseRefusal'][0]}/{v['falseRefusal'][1]}", f"{v['langMatch'][0]}/{v['langMatch'][1]}"] for l, v in pl.items()], '20문항×3회, 문항 단위 부트스트랩')
mf = json.load(open(os.path.join(V2, 'mobile-final.json'), encoding='utf-8'))
sheet('모바일_6개폭', ['폭', '점검', '통과', '상세'], [[r['width'], r['name'], 'PASS' if r['pass'] else 'FAIL', r['detail']] for r in mf['rows']], f"측정 {mf['ranAt'][:16]} · {mf['pass']}/{mf['total']}")
rg = json.load(open(os.path.join(ROOT, 'data/eval/regression-results.json'), encoding='utf-8'))
sheet('회귀테스트', ['묶음', '통과', '실패'], [[k, v['pass'], v['fail']] for k, v in rg['suites'].items()], f"측정 {rg['ranAt'][:16]}")
rows = list(csv.reader(open(os.path.join(V2, 'r3-ablation-rows.csv'), encoding='utf-8-sig')))
sheet('R3_구성요소제거_행', rows[0], rows[1:], '프로필×조건 단위 원자료')
wb.save(os.path.join(d, '최종_성능평가_통합.xlsx'))
if os.path.exists(os.path.join(P2, '2차평가_결과_통합.xlsx')): shutil.copy2(os.path.join(P2, '2차평가_결과_통합.xlsx'), d)
if os.path.exists(os.path.join(P2, '사람검수_채점표.xlsx')): shutil.copy2(os.path.join(P2, '사람검수_채점표.xlsx'), d)

# ZIP + 비밀정보 검사
z = os.path.join(BASE, '11_최종_연구성과.zip')
if os.path.exists(z): os.remove(z)
bad = re.compile(rb'sk-ant-[A-Za-z0-9_-]{20,}|' + b'my' + b'lovesky')
hits = []
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
    for f in sorted(glob.glob(os.path.join(OUT, '**/*'), recursive=True)):
        if os.path.isfile(f) and '/node_modules/' not in f:
            data = open(f, 'rb').read()
            if bad.search(data): hits.append(os.path.relpath(f, OUT))
            zf.write(f, os.path.join('11_최종_연구성과', os.path.relpath(f, OUT)))
print('ZIP', z, round(os.path.getsize(z) / 1e6, 1), 'MB', '비밀정보 검사:', '0건' if not hits else hits)
