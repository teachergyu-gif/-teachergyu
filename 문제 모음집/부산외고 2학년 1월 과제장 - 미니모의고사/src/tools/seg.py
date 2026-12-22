"""원본 월간지(비문학·문학)에서 세트 하나를 조각(지문·문항)으로 나누기"""
import json, re, sys
import numpy as np, pymupdf as fitz
sys.path.insert(0, '/tmp/claude-0/s/210105667323/scratchpad/mg/tools')
from stream import hdr
COLX = [(40.0, 384.0), (388.0, 735.0)]
QX = (52.4, 403.1)
TOP, BOT = 88.0, 1045.0
DPI = 144; SC = DPI / 72
_ink = {}
def ink(doc, pg):
    k = (id(doc), pg)
    if k not in _ink:
        pm = doc[pg - 1].get_pixmap(dpi=DPI, colorspace=fitz.csGRAY)
        a = np.frombuffer(pm.samples, dtype=np.uint8).reshape(pm.height, pm.width)
        _ink[k] = (a < 200)
    return _ink[k]
def rows(doc, pg, col, x0=None, x1=None):
    a = ink(doc, pg)
    cx0, cx1 = COLX[col]
    x0 = cx0 if x0 is None else x0; x1 = cx1 if x1 is None else x1
    return a[:, int(x0 * SC):int(x1 * SC)].any(axis=1)
def body_lines(R, pg):
    out = []
    for l in R[str(pg)]['lines']:
        if l['y0'] < TOP or l['y0'] > BOT or l['sz'] > 16: continue
        if l['t'] in ('RICH ACADEMY', '이재규T'): continue
        l = dict(l); l['pg'] = pg; out.append(l)
    return out
def is_q(l):
    return abs(l['x0'] - QX[l['col']]) < 1.5 and re.match(r'^\d+\s*\.', l['t']) and l['sz'] > 11.5
def stream(R, p0, p1):
    S = []
    for pg in range(p0, p1 + 1):
        S += body_lines(R, pg)
    return S
def segment(doc, R, start_pg, a, b, last_pg):
    S = stream(R, start_pg, last_pg)
    i0 = next(i for i, l in enumerate(S) if hdr(l['t']) == (a, b))
    i1 = next((i for i in range(i0 + 1, len(S)) if hdr(S[i]['t']) and abs(S[i]['x0'] - QX[S[i]['col']]) < 1.5), len(S))
    L = S[i0:i1]
    units = []; cur = None
    for l in L:
        if l is L[0]:
            cur = dict(kind='passage', lines=[l]); units.append(cur); continue
        if is_q(l):
            cur = dict(kind='q', lines=[l]); units.append(cur); continue
        cur['lines'].append(l)
    nq = sum(1 for u in units if u['kind'] == 'q')
    assert nq == b - a + 1, (a, b, nq, [u['lines'][0]['t'][:20] for u in units])
    # 조각별 strip: (pg, col)이 같은 연속 줄 묶음
    for ui, u in enumerate(units):
        strips = []
        for l in u['lines']:
            if strips and strips[-1]['pg'] == l['pg'] and strips[-1]['col'] == l['col']:
                s = strips[-1]; s['y0'] = min(s['y0'], l['y0']); s['y1'] = max(s['y1'], l['y1']); s['ls'].append(l)
            else:
                strips.append(dict(pg=l['pg'], col=l['col'], y0=l['y0'], y1=l['y1'], ls=[l]))
        u['strips'] = strips
    # 모든 조각의 글줄 범위(다른 조각 침범 방지)
    occ = {}
    for ui, u in enumerate(units):
        for s in u['strips']:
            occ.setdefault((s['pg'], s['col']), []).append((s['y0'], s['y1'], ui))
    for ui, u in enumerate(units):
        for s in u['strips']:
            r = rows(doc, s['pg'], s['col'])
            others = [o for o in occ[(s['pg'], s['col'])] if o[2] != ui]
            lim_up = max([o[1] for o in others if o[1] <= s['y0'] + 1] + [93.5])
            lim_dn = min([o[0] for o in others if o[0] >= s['y1'] - 1] + [1044.0])
            y0, y1 = s['y0'], s['y1']
            # 위로: 잉크가 이어지는 동안(상자 윗선 등) 최대 16pt
            y = y0
            while y - 0.5 > max(lim_up, y0 - 16):
                yy = y - 0.5
                if r[int(yy * SC)]: y = yy
                else:
                    # 빈 줄 3pt 안에 또 잉크가 있으면 계속(상자 위 여백)
                    k = next((t for t in np.arange(yy, max(lim_up, yy - 6), -0.5) if r[int(t * SC)]), None)
                    if k is None: break
                    y = k
            y0 = y
            y = y1
            while y + 0.5 < min(lim_dn, y1 + 16):
                yy = y + 0.5
                if r[int(yy * SC)]: y = yy
                else:
                    k = next((t for t in np.arange(yy, min(lim_dn, yy + 6), 0.5) if r[int(t * SC)]), None)
                    if k is None: break
                    y = k
            y1 = y
            s['y0'], s['y1'] = round(y0 - 1.5, 1), round(y1 + 1.5, 1)
            # 지문을 끊을 수 있는 자리: 이웃한 두 줄 사이, 안쪽 영역에 잉크가 없는 곳
            cuts = []
            if u['kind'] == 'passage':
                ri = rows(doc, s['pg'], s['col'], COLX[s['col']][0] + 25, COLX[s['col']][1] - 20)
                ls = sorted(s['ls'], key=lambda l: l['y0'])
                for p, q in zip(ls, ls[1:]):
                    if q['y0'] - p['y1'] < 1.5: continue
                    c = (p['y1'] + q['y0']) / 2
                    if not ri[int(c * SC)]: cuts.append(round(c, 1))
            s['cuts'] = cuts
            s['lines_y'] = [(round(l['y0'], 1), round(l['y1'], 1)) for l in s['ls']]
        lab = u['lines'][0]
        u['label'] = dict(t=lab['t'], pre=lab['pre'], pg=lab['pg'], col=lab['col'])
        for s in u['strips']: del s['ls']
        del u['lines']
    return units
