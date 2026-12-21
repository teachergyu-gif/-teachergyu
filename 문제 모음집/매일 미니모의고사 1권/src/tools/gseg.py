"""문법 N제: 회별 37~39번 문항 조각"""
import json, re, sys
import numpy as np, pymupdf as fitz
GX = [(44.0, 281.0), (287.0, 522.0)]
QXG = (47.8, 291.1)
GTOP, GBOT = 88.0, 742.0
DPI = 144; SC = DPI / 72
def lines(doc, pg):
    p = doc[pg - 1]
    rd = p.get_text('rawdict')
    out = []
    for b in rd['blocks']:
        for l in b.get('lines', []):
            cs = [c for s in l['spans'] for c in s['chars']]
            if not cs: continue
            sz = l['spans'][0]['size']
            t = ''.join(c['c'] for c in cs)
            x0 = min(c['bbox'][0] for c in cs); y0 = min(c['bbox'][1] for c in cs); y1 = max(c['bbox'][3] for c in cs)
            if y0 < GTOP or y0 > GBOT: continue
            col = 0 if x0 < 285 else 1
            fonts = [s['font'] for s in l['spans']]
            out.append(dict(pg=pg, col=col, x0=x0, y0=y0, y1=y1, t=t, sz=sz, pre=[(c['c'], list(c['bbox']), sz, fonts[0], c['origin'][1]) for c in cs[:6]]))
    return out
def segment(doc, r):
    pgs = [2 + 4 * (r - 1), 3 + 4 * (r - 1)]
    L = []
    for pg in pgs:
        ls = lines(doc, pg)
        L += sorted(ls, key=lambda l: (l['col'], l['y0']))
    starts = []
    for i, l in enumerate(L):
        m = re.match(r'^(3[5-9])\.', l['t'])
        if m and abs(l['x0'] - QXG[l['col']]) < 1.5 and l['sz'] > 9: starts.append((i, int(m.group(1))))
        elif l['t'].startswith('[35～36]'): starts.append((i, 'P'))
    units = {}
    for k, (i, no) in enumerate(starts):
        j = starts[k + 1][0] if k + 1 < len(starts) else len(L)
        ls = L[i:j]
        strips = []
        for l in ls:
            if strips and strips[-1]['pg'] == l['pg'] and strips[-1]['col'] == l['col']:
                s = strips[-1]; s['y0'] = min(s['y0'], l['y0']); s['y1'] = max(s['y1'], l['y1'])
            else:
                strips.append(dict(pg=l['pg'], col=l['col'], y0=l['y0'], y1=l['y1']))
        units[no] = dict(kind='q', strips=strips, label=dict(t=ls[0]['t'], pre=ls[0]['pre'], pg=ls[0]['pg'], col=ls[0]['col']))
    # 잉크로 위아래 끝(상자 선) 넓히기
    for no, u in units.items():
        for s in u['strips']:
            pm = doc[s['pg'] - 1].get_pixmap(dpi=DPI, colorspace=fitz.csGRAY)
            a = np.frombuffer(pm.samples, dtype=np.uint8).reshape(pm.height, pm.width) < 200
            r_ = a[:, int(GX[s['col']][0] * SC):int(GX[s['col']][1] * SC)].any(axis=1)
            y = s['y1']
            while y + 0.5 < min(GBOT, s['y1'] + 14):
                if r_[int((y + 0.5) * SC)]: y += 0.5
                else:
                    k = next((t for t in np.arange(y + 0.5, y + 5, 0.5) if r_[int(t * SC)]), None)
                    if k is None: break
                    y = k
            s['y1'] = round(y + 1.5, 1); s['y0'] = round(s['y0'] - 1.5, 1)
            s['cuts'] = []
    return units
