"""운문 세트 48개를 조각(지문, 문항)으로 나눔 → units_mon.json"""
import sys, json
M = '/tmp/claude-0/s/210105667323/scratchpad/mg/'
sys.path.insert(0, M + 'tools'); sys.path.insert(0, M)
import numpy as np, pymupdf as fitz
from seg import segment, rows, SC, COLX
doc = fitz.open(M + 'in/munhak.pdf'); R = json.load(open(M + 'M.json')); ss = json.load(open(M + 'msets.json'))
K = [1,3,5,7,9,11,13,15,18,19,21,23,25,27,29,31,33,35,37,39,41,43,45,47,50,51,53,55,57,58,61,62,65,67,69,71,73,75,76,79,81,83,85,87,89,91,93,95]
ALL = {}
for k in K:
    s = ss[k]; last = ss[k + 1]['pg'] if k + 1 < len(ss) else 196
    ALL[f"M{s['a']}"] = segment(doc, R, s['pg'], s['a'], s['b'], last)
occ = {}
for key, us in ALL.items():
    for ui, u in enumerate(us):
        for si, s in enumerate(u['strips']): occ.setdefault((s['pg'], s['col']), []).append((s['y0'], s['y1'], key, ui, si))
for (pg, col), L in occ.items():
    L.sort(); r = rows(doc, pg, col, COLX[col][0] + 3, COLX[col][1] - 3)
    for i, (y0, y1, key, ui, si) in enumerate(L):
        nxt = L[i + 1][0] if i + 1 < len(L) else 1044.0
        seg = r[int((y1 + 0.5) * SC):int((nxt - 0.5) * SC)]
        if seg.sum() > 3:
            ys = np.nonzero(seg)[0]
            ALL[key][ui]['strips'][si]['y1'] = round(min(nxt - 0.5, y1 + ys[-1] / SC + 2.5), 1)
            print('extend', key, ui, y1, '->', ALL[key][ui]['strips'][si]['y1'])
json.dump(ALL, open('units_mon.json', 'w'), ensure_ascii=False)
print(len(ALL), sum(len(u) - 1 for u in ALL.values()))
