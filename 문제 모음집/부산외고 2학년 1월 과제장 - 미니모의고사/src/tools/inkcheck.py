"""다시 짠 문단의 줄 사본(slim)이 원본 줄의 글자를 잃지 않았는지: 줄마다 잉크 양 비교"""
import sys, json, numpy as np
sys.path.insert(0, '/tmp/claude-0/s/210105667323/scratchpad/mg/tools'); sys.path.insert(0, '/tmp/claude-0/s/210105667323/scratchpad/mg')
import pymupdf as fitz, reflow, slim
from sel import plan
U = json.load(open('/tmp/claude-0/s/210105667323/scratchpad/mg/units.json'))
REC = []
o = reflow._reflow
def spy(book, key, doc, L, a, b, joins):
    REC.append((book, key, doc, L[a:b + 1]))
    return o(book, key, doc, L, a, b, joins)
reflow._reflow = spy
def ink(page, r):
    pm = page.get_pixmap(matrix=fitz.Matrix(3, 3), clip=r, colorspace=fitz.csGRAY)
    return int((np.frombuffer(pm.samples, np.uint8) < 128).sum())
bad = []
for r in plan():
    for k in ('bi', 'po', 'pr'):
        bk, (a, b), gen = r[k]; key = f'{bk}{a}'
        REC.clear(); reflow.build(bk, key, U[key][0])
        for book, key_, doc, lines in REC:
            for l in lines:
                pg = l['s']['pg'] - 1
                col = reflow.COLX[l['s']['col']]
                band = fitz.Rect(col[0], l['bt'], col[1], l['bb'])
                A, n = slim._slim_acc(doc, pg, band, ())
                rr = fitz.Rect(l['x0'] - 1, l['y0'], l['x1'] + 1, l['y1'])
                i0 = ink(doc[pg], rr); i1 = ink(A[n], rr)
                if i0 and i1 < 0.93 * i0: bad.append((r['no'], k, key, l['oi'], round(i1 / i0, 2), l['t'][:40]))
for x in bad: print('LOSS', x)
print('done', len(bad))
