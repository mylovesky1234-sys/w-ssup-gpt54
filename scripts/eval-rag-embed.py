# 평가 전용: 지식 문단과 평가 질문을 다국어 임베딩(intfloat/multilingual-e5-large)으로 미리 계산한다.
# 준비: pip install fastembed   (처음 실행 때 모델 약 2.2GB를 내려받음)
# 사용: python scripts/eval-rag-embed.py → data/eval/v2/rag-emb-e5large.json
import json, glob, pathlib
import numpy as np
from fastembed import TextEmbedding

root = pathlib.Path(__file__).resolve().parent.parent
chunks = json.loads((root / 'data/eval/v2/rag-chunks.json').read_text(encoding='utf-8'))
qtexts = []
for f in sorted(glob.glob(str(root / 'data/eval/talk-questions*.json'))):
    for q in json.loads(pathlib.Path(f).read_text(encoding='utf-8'))['questions']:
        if q['q'] not in qtexts:
            qtexts.append(q['q'])
model = TextEmbedding('intfloat/multilingual-e5-large')

def embed(texts, prefix):  # e5 모델 규칙: 질문은 'query: ', 문단은 'passage: '
    v = np.array(list(model.embed([prefix + t for t in texts], batch_size=16)), dtype=np.float32)
    v /= np.linalg.norm(v, axis=1, keepdims=True)
    return [[round(float(x), 6) for x in r] for r in v]

out = {'model': 'intfloat/multilingual-e5-large',
       'chunks': [{'id': c['id'], 'title': c['title'], 'text': c['text'], 'vec': v} for c, v in zip(chunks, embed([c['text'] for c in chunks], 'passage: '))],
       'queries': [{'text': t, 'vec': v} for t, v in zip(qtexts, embed(qtexts, 'query: '))]}
(root / 'data/eval/v2/rag-emb-e5large.json').write_text(json.dumps(out, ensure_ascii=False), encoding='utf-8')
print(f"문단 {len(out['chunks'])}개, 질문 {len(out['queries'])}개 → data/eval/v2/rag-emb-e5large.json")
