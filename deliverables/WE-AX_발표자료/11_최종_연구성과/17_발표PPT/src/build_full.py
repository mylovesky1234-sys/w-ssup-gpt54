# -*- coding: utf-8 -*-
"""본선 발표 전체(표지 자리표시 + 본문 2~6장 + 부록 6장) 한 파일로 — build_body.py + build_appendix.py 결합.
실행: COVER_PNG=<업체 표지 그림> python3 build_full.py → ../W-SSUP_WE-AX_본선발표_최종안(본문+부록).pptx
"""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
body = open(os.path.join(HERE, 'build_body.py'), encoding='utf-8').read().split('prs.save(OUT)')[0]
exec(compile(body, 'build_body', 'exec'))
apx = open(os.path.join(HERE, 'build_appendix.py'), encoding='utf-8').read()
apx = apx.split("exec(compile(_src.split('# v4(2026-12-21)')[0].rsplit('# ═', 1)[0], 'build_ppt_v4_helpers', 'exec'))")[1]
apx = apx.replace("OUT = os.path.join(ROOT, 'W-SSUP_WE-AX_부록_질의응답.pptx')", "OUT = os.path.join(ROOT, 'W-SSUP_WE-AX_본선발표_최종안(본문+부록).pptx')")
exec(compile(apx, 'build_appendix', 'exec'))
