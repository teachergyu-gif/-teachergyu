"""지문 상자 테두리 찾기: 원본 조각(strip) 안의 세로 테두리(줄마다 끊어 그린 짧은 세로선) 쌍 → 상자 목록"""
import pymupdf as fitz
from collections import Counter
_dr = {}
def drawings(doc, pg):
    k = (id(doc), pg)
    if k not in _dr:
        out = []
        for d in doc[pg - 1].get_drawings():
            r = d['rect']
            out.append((r, d.get('width') or 0, d['type']))
        _dr[k] = out
    return _dr[k]
def boxes(doc, s, X):
    """s: strip(pg,col,y0,y1), X: 원본 단 x 범위 → [dict(x0,x1,y0,y1,top,bot)]"""
    D = drawings(doc, s['pg'])
    V = [r for r, w, t in D if r.width < 1 and 3 < r.height < 60 and X[0] - 2 <= r.x0 <= X[1] + 2 and s['y0'] - 2 <= r.y0 and r.y1 <= s['y1'] + 2]
    c = Counter(round(r.x0, 1) for r in V)
    L = [x for x, n in c.items() if n >= 3 and X[0] <= x <= X[0] + 30]
    R = [x for x, n in c.items() if n >= 3 and X[1] - 30 <= x <= X[1]]
    if not L or not R: return []
    xl, xr = min(L), max(R)
    segs = sorted([r for r in V if abs(r.x0 - xl) < 0.3], key=lambda r: r.y0)
    segr = [r for r in V if abs(r.x0 - xr) < 0.3]
    runs = []
    for r in segs:
        if runs and r.y0 - runs[-1][1] < 8: runs[-1][1] = max(runs[-1][1], r.y1)
        else: runs.append([r.y0, r.y1])
    out = []
    for y0, y1 in runs:
        if y1 - y0 < 15: continue
        # 오른쪽 테두리도 같은 범위에 있어야 상자
        if not any(r.y0 < y1 and r.y1 > y0 for r in segr): continue
        H = [r for r, w, t in D if r.height < 1 and r.width > 100 and r.x0 <= xl + 2 and r.x1 >= xr - 2]
        top = any(abs(r.y0 - y0) < 2.5 for r in H)
        bot = any(abs(r.y0 - y1) < 2.5 for r in H)
        out.append(dict(x0=xl, x1=xr, y0=y0, y1=y1, top=top, bot=bot))
    return out
