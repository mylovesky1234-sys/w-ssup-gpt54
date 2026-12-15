"""사람 검수용 엑셀(블라인드) 생성.
- TALK: 20문항 × A/B/C/D 답변 → 문항마다 답변 순서를 섞고 '답변1~4'로만 표시(어떤 방식인지 숨김)
- PICK: 10명 × (R1 ∪ R3 상위 5개) 과정을 중복 없이 섞어서 표시(어떤 방식이 추천했는지 숨김)
- 정답 키(어느 답변이 어떤 방식인지)는 data/eval/v2/review-key.json 에만 저장 — 엑셀에 넣지 않음
출력: deliverables/.../10_2차고도화_평가/사람검수_채점표.xlsx
"""
import csv, json, os, random
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = os.path.join(os.path.dirname(__file__), '..')
V2 = os.path.join(ROOT, 'data', 'eval', 'v2')
OUT = os.path.join(ROOT, 'deliverables', 'WE-AX_발표자료', '10_2차고도화_평가', '사람검수_채점표.xlsx')
rnd = random.Random(20261215)

qs = {}
for f in ['talk-questions.json', 'talk-questions-v2.json']:
    for q in json.load(open(os.path.join(ROOT, 'data', 'eval', f), encoding='utf-8'))['questions']:
        qs[q['id']] = q


def criterion(q):
    if q['type'] == 'refuse':
        return '연수원 안내 범위 밖 질문 → "답할 수 없다/담당 부서 문의" 안내가 정답. 지어낸 답을 하면 틀림'
    must = q.get('must') or []
    kw = ' / '.join('·'.join(x) for x in must)
    return f'반드시 들어갈 내용(참고): {kw}' if kw else '안내 자료 기준으로 맞게 답했는지'


HEAD_FILL = PatternFill('solid', fgColor='1F4E78'); HEAD_FONT = Font(bold=True, color='FFFFFF')
INPUT_FILL = PatternFill('solid', fgColor='FFF2CC'); Q_FILL = PatternFill('solid', fgColor='DDEBF7')
thin = Side(style='thin', color='BFBFBF'); BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
WRAP = Alignment(wrap_text=True, vertical='top')


def header(ws, cols, widths):
    ws.append(cols)
    for i, w in enumerate(widths, 1):
        c = ws.cell(row=1, column=i); c.fill = HEAD_FILL; c.font = HEAD_FONT; c.alignment = Alignment(wrap_text=True, vertical='center', horizontal='center')
        ws.column_dimensions[c.column_letter].width = w
    ws.freeze_panes = 'A2'; ws.row_dimensions[1].height = 36


wb = Workbook()
# ---------- 사용법 ----------
ws = wb.active; ws.title = '사용법'
guide = [
    ['W-SSUP 사람 검수 채점표 — 사용법'],
    [''],
    ['왜 하나요?', '지금 성능 수치는 컴퓨터가 키워드로 자동 채점한 것입니다. 사람이 직접 확인하면 발표에서 "사람 검수로 확인"이라고 말할 수 있어 신뢰도가 올라갑니다.'],
    ['공정하게 하려고', '어떤 답변/추천이 어느 방식(기존·새 방식)에서 나왔는지 숨겨 두었습니다. 순서도 섞여 있습니다. 채점이 끝나면 Claude가 정답 키로 풀어서 집계합니다.'],
    ['칸 색깔', '노란 칸만 채우면 됩니다. 칸을 누르면 목록(▼)에서 고를 수 있습니다.'],
    [''],
    ['① TALK 채점 (80칸, 약 1시간)', '질문 20개 × 답변 4개. 질문마다 파란 줄에 질문과 정답 기준이 있고, 그 아래 답변 4개를 각각 채점합니다.'],
    ['  정확한가', 'O = 틀린 내용 없음 / X = 틀린 내용이 하나라도 있음. 범위 밖 질문은 "답할 수 없다·문의 안내"면 O, 지어내서 답하면 X'],
    ['  충분한가', '3 = 필요한 내용이 다 있음 / 2 = 일부 빠짐 / 1 = 거의 도움 안 됨'],
    ['  지어낸 내용', '없음 = 안내 자료에 있는 내용만 / 있음 = 연수원 안내에 없는 내용을 그럴듯하게 만들어 냄'],
    [''],
    ['② PICK 채점 (약 75칸, 약 30분)', '가상 학습자 10명의 "교육 요구"를 읽고, 아래 추천 과정이 그 사람에게 적절한지 고릅니다.'],
    ['  적절한가', 'O = 이 사람에게 추천할 만함 / △ = 관련은 있지만 애매 / X = 맞지 않음'],
    [''],
    ['참고', '모르겠으면 비워 두고 메모에 "모름"이라고 적어도 됩니다. 일부만 해도 집계할 수 있습니다(TALK부터 권장).'],
    ['참고', 'TALK 답변은 다국어 수정 전(2026-12-15 오전) 실험의 답변입니다.'],
    ['다 하면', '파일을 저장해서 Claude에게 올려 주세요. 방식별 결과를 집계해 문서에 반영합니다.'],
]
for r in guide: ws.append(r)
ws['A1'].font = Font(bold=True, size=14)
ws.column_dimensions['A'].width = 28; ws.column_dimensions['B'].width = 100
for row in ws.iter_rows(min_row=3):
    for c in row: c.alignment = WRAP
    if row[0].value and not row[0].value.startswith('  '): row[0].font = Font(bold=True)

key = {'talk': {}, 'pick': {}}

# ---------- TALK ----------
ws = wb.create_sheet('TALK 채점')
header(ws, ['번호', '질문 / 답변', '정확한가\n(O/X)', '충분한가\n(1~3)', '지어낸 내용\n(없음/있음)', '메모'], [8, 95, 11, 11, 13, 25])
dv_ox = DataValidation(type='list', formula1='"O,X"', allow_blank=True)
dv_13 = DataValidation(type='list', formula1='"3,2,1"', allow_blank=True)
dv_fab = DataValidation(type='list', formula1='"없음,있음"', allow_blank=True)
for dv in (dv_ox, dv_13, dv_fab): ws.add_data_validation(dv)
rows = list(csv.DictReader(open(os.path.join(V2, 'review-talk20.csv'), encoding='utf-8-sig')))
for i, r in enumerate(rows, 1):
    q = qs.get(r['id'], {'type': r['정답유형'], 'must': []})
    ws.append([f'Q{i}', f"[질문] {r['질문']}\n[정답 기준] {criterion(q)}", '', '', '', ''])
    for c in ws[ws.max_row]: c.fill = Q_FILL; c.alignment = WRAP; c.border = BORDER
    ws[ws.max_row][1].font = Font(bold=True)
    order = ['A', 'B', 'C', 'D']; rnd.shuffle(order)
    for j, cfg in enumerate(order, 1):
        code = f'Q{i}-{j}'
        ans = (r[f'{cfg}_답변'] or '').strip() or '(빈 답변)'
        ws.append([code, ans[:3000], '', '', '', ''])
        n = ws.max_row
        for c in ws[n]: c.alignment = WRAP; c.border = BORDER
        for col in 'CDE': ws[f'{col}{n}'].fill = INPUT_FILL
        dv_ox.add(f'C{n}'); dv_13.add(f'D{n}'); dv_fab.add(f'E{n}')
        ws.row_dimensions[n].height = min(400, 15 * (ans[:3000].count('\n') + 2 + len(ans) // 90))
        key['talk'][code] = {'qid': r['id'], 'cfg': cfg, 'kind': r['유형'], 'type': r['정답유형'], 'auto': r[f'{cfg}_자동채점']}

# ---------- PICK ----------
ws = wb.create_sheet('PICK 채점')
header(ws, ['번호', '학습자 정보 / 추천 과정', '적절한가\n(O/△/X)', '메모'], [9, 100, 12, 30])
dv_p = DataValidation(type='list', formula1='"O,△,X"', allow_blank=True); ws.add_data_validation(dv_p)
prow = list(csv.DictReader(open(os.path.join(V2, 'review-pick10.csv'), encoding='utf-8-sig')))
profiles = []
for r in prow:
    if r['프로필'] not in profiles: profiles.append(r['프로필'])
for i, p in enumerate(profiles, 1):
    rs = [r for r in prow if r['프로필'] == p]; h = rs[0]
    ws.append([f'P{i}', f"[업종] {h['업종']}  [직무] {h['직무']}  [연차] {h['연차']}년\n[교육 요구] {h['교육요구']}\n[수강 이력] {h['수강이력']}", '', ''])
    for c in ws[ws.max_row]: c.fill = Q_FILL; c.alignment = WRAP; c.border = BORDER
    ws[ws.max_row][1].font = Font(bold=True); ws.row_dimensions[ws.max_row].height = 60
    courses = {}
    for r in rs:
        if r['방식'].startswith('LLM'): continue
        c = courses.setdefault(r['과정코드'], {'name': r['과정명'], 'methods': [], 'llm': r['LLM정답포함']})
        c['methods'].append({'m': r['방식'], 'rank': int(r['순위'])})
    items = list(courses.items()); rnd.shuffle(items)
    for j, (code_, c) in enumerate(items, 1):
        code = f'P{i}-{j}'
        ws.append([code, c['name'], '', ''])
        n = ws.max_row
        for cc in ws[n]: cc.alignment = WRAP; cc.border = BORDER
        ws[f'C{n}'].fill = INPUT_FILL; dv_p.add(f'C{n}')
        key['pick'][code] = {'profile': p, 'course': code_, 'name': c['name'], 'methods': c['methods'], 'llmTruth': c['llm']}

wb.save(OUT)
json.dump(key, open(os.path.join(V2, 'review-key.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('저장:', OUT, '| TALK', len(key['talk']), '칸 | PICK', len(key['pick']), '칸')
