"""지문 다시 짜기: 원본이 글자 단위로 줄을 바꿔 어절이 끊긴 문단을, 어절 단위로 줄을 바꿔 다시 배치.
낱말(어절)마다 원본 벡터를 잘라 옮겨 붙이고(글자 모양은 원본 그대로), 줄 양끝을 맞춤.
밑줄/낱말 상자는 지운 뒤 새 자리에 다시 그리고, 지문 상자 세로선은 줄마다 다시 그림."""
import json, statistics, sys, os
import numpy as np
import pymupdf as fitz
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import slim, plines, wb, frames
from wbfix import FIX
M = '/tmp/claude-0/s/210105667323/scratchpad/mg/'
SRCX0 = (40.0, 390.66)            # 원본 단 왼쪽 기준(compose의 SRCX와 같음)
COLX = ((40, 384), (388, 735))
ZOOM = 6
LOG = []
# 문단 강제 다시 짜기(사용자 요청): (지문, 문단 첫 줄 번호) → 줄 수를 줄이는 만큼
SHRINK = {('B19', 20): 1}
# 낱말 안에서 줄 바꾸기(사용자 요청): (지문, 원본 줄 번호) → 나눌 자리(원본 x). 이 자리에서 반드시 다음 줄로
SPLITX = set()
WSPLIT = {('M197', 52): 316.4}      # 5회차 '좇았겠/습니까?”'
PARAS = {}   # key → 3줄 이상 문단 (a, b)

def _drawings(doc, pg):
    k = ('d', id(doc), pg)
    if k not in _C:
        _C[k] = [(fitz.Rect(d['rect']), d.get('width') or 0, d['type'], d.get('color'), d['items']) for d in doc[pg - 1].get_drawings()]
    return _C[k]
_C = {}

def _ink(doc, pg, band, gerase, x0, x1, y0, y1):
    """글줄 가로 잉크 분포(선 지운 사본에서): 1/ZOOM pt 단위 bool 목록과 시작 x"""
    d = slim._slim(doc, pg - 1, fitz.Rect(band), (), tuple(gerase))
    pm = d[0].get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=fitz.Rect(x0, y0, x1, y1), colorspace=fitz.csGRAY)
    a = np.frombuffer(pm.samples, dtype=np.uint8).reshape(pm.height, pm.width)
    return list((a < 150).any(axis=0))

def _segments(col, x0, gap):
    segs = []; run = None; last = None
    for i, v in enumerate(col):
        if v:
            x = x0 + i / ZOOM
            if run is None: run = [x, x + 1 / ZOOM]
            elif x - run[1] >= gap: segs.append(run); run = [x, x + 1 / ZOOM]
            else: run[1] = x + 1 / ZOOM
    if run: segs.append(run)
    return segs

def _cw(ch):
    o = ord(ch)
    if 0xAC00 <= o <= 0xD7A3 or 0x3130 <= o <= 0x318F or 0x4E00 <= o <= 0x9FFF or 0x3200 <= o <= 0x32FF or 0x2460 <= o <= 0x24FF: return 1.0
    if ch in '‘’“”\'",.․·:;!?|': return 0.3
    if ch in '()[]<>〈〉「」『』': return 0.4
    if ch.isdigit(): return 0.55
    if ch.isupper(): return 0.7
    if ch.isalpha(): return 0.55
    return 0.8
def _match(col, x0, toks):
    """잉크 조각을 원본 줄의 어절 수에 맞게 묶음(작은 빈칸에서도 나눠 본 뒤, 어절 글자 너비 예상과 가장 맞는 묶음)"""
    for g in (2.8, 3.3, 2.4, 3.8):
        sg = _segments(col, x0, g)
        if len(sg) == len(toks): return sg
    # 원본 글자층에서 띄어쓰기가 빠진 긴 어절(예: '이는어미를지켜…')이 있으면 잉크 빈칸을 믿음
    sg = _segments(col, x0, 2.8)
    if len(sg) > len(toks) and any(len(t) >= 9 for t in toks):
        LOG.append(('inkspace', len(toks), len(sg), ' '.join(toks)[:40]))
        return sg
    P = _segments(col, x0, 1.2)
    n, m = len(P), len(toks)
    if n < m: return None
    exp = [sum(_cw(c) for c in t) for t in toks]
    k = sum(p[1] - p[0] for p in P) / max(sum(exp), 1e-6)
    exp = [e * k for e in exp]
    INF = float('inf')
    best = [[INF] * (m + 1) for _ in range(n + 1)]; bk = [[None] * (m + 1) for _ in range(n + 1)]
    best[0][0] = 0
    for i in range(1, n + 1):
        for j in range(1, min(i, m) + 1):
            for s0 in range(j - 1, i):
                if best[s0][j - 1] == INF: continue
                w = P[i - 1][1] - P[s0][0]
                gap = P[s0][0] - P[s0 - 1][1] if s0 > 0 else 9
                c = best[s0][j - 1] + (w - exp[j - 1]) ** 2 + (60 if gap < 2.0 else 0)
                if c < best[i][j]: best[i][j] = c; bk[i][j] = s0
    if best[n][m] == INF: return None
    out = []; i, j = n, m
    while j:
        s0 = bk[i][j]; out.append([P[s0][0], P[i - 1][1]]); i, j = s0, j - 1
    out.reverse()
    # 너무 어긋나면 포기
    if any(abs((b - a) - e) > max(8, 0.35 * e) for (a, b), e in zip(out, exp)): return None
    return out

def _gaps(col, x0):
    """잉크 사이 빈칸 길이들(pt)"""
    out = []; prev = None; i = 0; n = len(col)
    while i < n:
        if col[i]:
            if prev is not None and i - prev > 1: out.append((i - prev - 1) / ZOOM)
            prev = i
        i += 1
    return out

def passage_lines(book, u):
    L = []; n0 = 0
    for si, s in enumerate(u['strips']):
        ls = [dict(l, oi=n0 + j) for j, l in enumerate(plines.lines(book, s))]
        n0 += len(ls)
        # 위 첨자 '*'만 따로 잡힌 줄은 겹치는 다음 줄에 합친다
        k = 0
        while k < len(ls) - 1:
            l, nx = ls[k], ls[k + 1]
            if len(l['t'].strip()) <= 1 and l['y1'] > nx['y0'] + 0.5:
                nx.update(y0=min(nx['y0'], l['y0']), x0=min(nx['x0'], l['x0']), x1=max(nx['x1'], l['x1']))
                del ls[k]
            else: k += 1
        for j, l in enumerate(ls):
            l = dict(l); l['si'] = si; l['s'] = s
            top = s['y0'] if j == 0 else (ls[j - 1]['y1'] + l['y0']) / 2
            bot = s['y1'] if j == len(ls) - 1 else (l['y1'] + ls[j + 1]['y0']) / 2
            l['bt'], l['bb'] = top, bot
            l['xr0'] = SRCX0[s['col']]   # 단 기준
            L.append(l)
    return L

def _is_marker(t):
    t = t.strip()
    return len(t) >= 3 and t[0] == '[' and t[-1] == ']' and len(t) <= 4

def build(book, key, u):
    """→ blocks: [('raw', strip, ya, yb) | ('line', h, draw)] ; 다시 짤 문단이 없으면 None"""
    L = passage_lines(book, u)
    if len(L) < 3: return None
    doc = slim_doc(book)
    xs1 = [l['x1'] - l['xr0'] for l in L]
    Rb = max(xs1)
    full = [x > Rb - 2.2 for x in xs1]
    LM = min(l['x0'] - l['xr0'] for l in L)
    # 줄 끝 판단
    joins = {}
    for i in range(len(L) - 1):
        if not full[i] or not L[i + 1]['t'].split() or not L[i]['t'].split(): continue
        a = L[i]['t'].split()[-1]; b = L[i + 1]['t'].split()[0]
        sc, _ = wb.join_score(a, b)
        j = sc > 0
        if (key, L[i]['oi']) in FIX: j = bool(FIX[(key, L[i]['oi'])])
        joins[i] = j
    # 문단(이어지는 줄 묶음)
    paras = []; i = 0
    while i < len(L):
        j = i
        while j + 1 < len(L) and full[j] and _cont(L, j, LM): j += 1
        paras.append((i, j)); i = j + 1
    PARAS[key] = [(a, b) for a, b in paras if b - a >= 2]
    redo = []
    for a, b in paras:
        if b == a: continue
        need = any(joins.get(i) for i in range(a, b)) or (key, a) in SHRINK
        if not need: continue
        bad = _blocker(book, doc, L, a, b)
        if bad: LOG.append((key, a, b, 'skip', bad)); continue
        redo.append((a, b))
    if not redo: return None
    blocks = []
    cur = 0
    for a, b in redo:
        res = _reflow(book, key, doc, L, a, b, joins)
        if res is None: continue
        # a 앞까지 원본 그대로
        _raw(blocks, L, cur, a)
        blocks.extend(res)
        cur = b + 1
    _raw(blocks, L, cur, len(L))
    return blocks

def _raw(blocks, L, i0, i1):
    """원본 줄 i0..i1-1 구간(조각별)"""
    if i0 >= i1:
        return
    i = i0
    while i < i1:
        j = i
        while j + 1 < i1 and L[j + 1]['si'] == L[i]['si']: j += 1
        s = L[i]['s']
        ya = s['y0'] if i == 0 or L[i - 1]['si'] != L[i]['si'] else L[i]['bt']
        yb = s['y1'] if j == len(L) - 1 or L[j + 1]['si'] != L[j]['si'] else L[j]['bb']
        blocks.append(('raw', s, ya, yb))
        i = j + 1

def _cont(L, j, LM):
    a, b = L[j], L[j + 1]
    tb = b['t'].strip()
    if not tb or tb[0] in '*-(<[' and not tb.startswith('(') : return False
    if _is_marker(tb.split()[0]): return False
    xa = a['x0'] - a['xr0']; xb = b['x0'] - b['xr0']
    if xb > max(xa, LM + 1.5) + 1.5: return False       # 다음 줄이 더 들여 씀 → 새 문단
    pitch = (b['y0'] + b['y1']) / 2 - (a['y0'] + a['y1']) / 2
    if a['si'] == b['si'] and not (12 < pitch < 24): return False
    return True

def _vis(doc, pg, r, horiz=False):
    """원본 쪽에서 그 선이 실제로 보이는지(숨은 층 선 거르기): 선 길이 방향으로 잉크가 있는 비율"""
    k = ('v', id(doc), pg, round(r.x0, 1), round(r.y0, 1), round(r.x1, 1), round(r.y1, 1))
    if k in _C: return _C[k]
    if horiz: cl = fitz.Rect(r.x0 + 0.5, r.y0 - 0.6, r.x1 - 0.5, r.y1 + 0.6)
    else: cl = fitz.Rect(r.x0 - 0.6, r.y0 + 0.5, r.x1 + 0.6, r.y1 - 0.5)
    if cl.is_empty or cl.width < 0.5 or cl.height < 0.5: _C[k] = 0; return 0
    pm = doc[pg - 1].get_pixmap(matrix=fitz.Matrix(4, 4), clip=cl, colorspace=fitz.csGRAY)
    A = np.frombuffer(pm.samples, dtype=np.uint8).reshape(pm.height, pm.width) < 170
    v = float((A.any(axis=0) if horiz else A.any(axis=1)).mean())
    _C[k] = v
    return v

def _frames_of(doc, l):
    k = ('fb', id(doc), l['s']['pg'], l['s']['col'], l['s']['y0'], l['s']['y1'])
    if k not in _C: _C[k] = frames.boxes(doc, l['s'], COLX[l['s']['col']])
    return _C[k]

def _is_frame_x(doc, l, x):
    return any(abs(x - bb['x0']) < 1 or abs(x - bb['x1']) < 1 for bb in _frames_of(doc, l))

def _blocker(book, doc, L, a, b):
    """다시 짜면 안 되는 문단: [A] 같은 묶음 표시(글자, 또는 지문 상자 선이 아닌 보이는 세로선)"""
    for i in range(a, b + 1):
        for t in L[i]['t'].split():
            if _is_marker(t): return f'marker {t}'
    for i in range(a, b + 1):
        l = L[i]; X = COLX[l['s']['col']]
        for r, w, tp, c, it in _drawings(doc, l['s']['pg']):
            if tp != 's' or r.width >= 3 or r.height < 25: continue
            if r.x1 < X[0] or r.x0 > X[1] or r.y1 < l['y0'] or r.y0 > l['y1']: continue
            if _is_frame_x(doc, l, r.x0): continue
            if _vis(doc, l['s']['pg'], r) > 0.5: return f'vline {r.x0:.1f}'
    return None

_SD = {}
def slim_doc(book):
    if book not in _SD:
        _SD[book] = fitz.open(M + ('in/bimun.pdf' if book == 'B' else 'in/munhak.pdf'))
    return _SD[book]

def _decos(doc, l):
    """줄 l(원본) 둘레의 보이는 선: 밑줄 [(x0,x1,y,w,color)], 낱말 상자 [(rect,w,color)], 띠 안 가로 상자선 [(x0,x1,y,w,color)]"""
    X = COLX[l['s']['col']]; pg = l['s']['pg']
    und, box, hl = [], [], []
    for r, w, tp, c, it in _drawings(doc, pg):
        if tp != 's' or r.x1 < X[0] or r.x0 > X[1] or r.y1 < l['bt'] - 1 or r.y0 > l['bb'] + 1: continue
        c = tuple(c) if c else (0, 0, 0)
        if r.height < 1.2 and r.width > 2 and r.x0 >= l['x0'] - 4 and r.x1 <= l['x1'] + 4 and l['y1'] - 2 <= r.y0 <= l['y1'] + 4:
            if _vis(doc, pg, r, True) > 0.6: und.append((round(r.x0, 1), round(r.x1, 1), round(r.y0, 2), w or 0.48, c))
        elif r.height < 1.2 and r.width > 100 and l['bt'] - 0.5 <= r.y0 <= l['bb'] + 0.5:
            if _vis(doc, pg, r, True) > 0.6: hl.append((round(r.x0, 1), round(r.x1, 1), round(r.y0, 2), w or 0.36, c))
        elif 8 < r.height < 22 and r.y0 < l['y1'] and r.y1 > l['y0'] and r.width < 200 and r.x0 > l['x0'] - 4 and r.x1 < l['x1'] + 4:
            if _vis(doc, pg, fitz.Rect(r.x0, r.y0, r.x0, r.y1)) > 0.6 and _vis(doc, pg, fitz.Rect(r.x0, r.y0, r.x1, r.y0), True) > 0.8 \
                    and _vis(doc, pg, fitz.Rect(r.x0, r.y1, r.x1, r.y1), True) > 0.8 and _vis(doc, pg, fitz.Rect(r.x1, r.y0, r.x1, r.y1)) > 0.8:
                box.append((fitz.Rect(r), w or 0.36, c))
    und = sorted(set(und)); hl = sorted(set(hl))
    bx = []; seen = set()
    for r, w, c in box:
        k = (round(r.x0), round(r.y0), round(r.x1))
        if k not in seen: seen.add(k); bx.append((r, w, c))
    return und, bx, hl

def _frame_x(doc, l):
    """줄이 든 지문 상자의 세로선 x(원본): [(x, w, color)]"""
    ym = (l['y0'] + l['y1']) / 2
    for bb in _frames_of(doc, l):
        if bb['y0'] - 2 <= ym <= bb['y1'] + 2:
            return [(bb['x0'], 0.36, (0, 0, 0)), (bb['x1'], 0.36, (0, 0, 0))]
    return []

def _reflow(book, key, doc, L, a, b, joins):
    lines = L[a:b + 1]
    words = []          # dict(pieces=[(li, x0, x1)], w)
    gaps_in = []; gaps_sp = []
    info = []
    for k, l in enumerate(lines):
        und, box, hl = _decos(doc, l)
        ge = [(l['x0'] - 3, l['y1'] - 2, l['x1'] + 3, l['y1'] + 4.5)] + [(r.x0 - 1, r.y0 - 1, r.x1 + 1, r.y1 + 1) for r, w, c in box] \
             + [(x0 - 1, y - 1, x1 + 1, y + 1) for x0, x1, y, w, c in hl]
        band = (COLX[l['s']['col']][0], l['bt'], COLX[l['s']['col']][1], l['bb'])
        col = _ink(doc, l['s']['pg'], band, ge, l['x0'] - 2, l['x1'] + 2, l['y0'], l['y1'])
        toks = l['t'].split()
        segs = _match(col, l['x0'] - 2, toks)
        if segs is None:
            LOG.append((key, a, b, 'segfail', a + k, len(toks), len(_segments(col, l['x0'] - 2, 2.8)), l['t']))
            return None
        # 여러 어절에 걸친 낱말 상자(예: [그 집]을)는 상자와 붙은 글자까지 한 덩어리로
        for br, bw, bc in box:
            idx = [m for m, (x0, x1) in enumerate(segs) if x1 > br.x0 - 2.5 and x0 < br.x1 + 2.5]
            if len(idx) > 1 and idx == list(range(idx[0], idx[-1] + 1)):
                segs = segs[:idx[0]] + [(segs[idx[0]][0], segs[idx[-1]][1])] + segs[idx[-1] + 1:]
        for g in _gaps(col, l['x0'] - 2):
            (gaps_in if g < 2.4 else gaps_sp).append(g)
        slim._slim_acc(doc, l['s']['pg'] - 1, fitz.Rect(band), tuple(ge))   # 줄 사본을 미리 만들어 둠
        info.append(dict(l=l, segs=segs, und=und, box=box, hl=hl, ge=ge, band=band, fr=_frame_x(doc, l)))
    g_in = statistics.median(gaps_in) if gaps_in else 1.0
    sp = statistics.median([g for g in gaps_sp if g < 9]) if gaps_sp else 6.0
    if sp > 6.6: sp = 6.0      # 원본 문단이 양쪽 맞춤으로 넓게 벌어진 경우: 보통 띄어쓰기 기준으로
    # 낱말 목록(줄 바뀜에서 이어지는 것은 붙임)
    for k, d in enumerate(info):
        bx = WSPLIT.get((key, d['l']['oi']))
        for m, (x0, x1) in enumerate(d['segs']):
            parts = [(x0, bx, False), (bx, x1, True)] if bx and x0 < bx < x1 else [(x0, x1, False)]
            if len(parts) > 1: SPLITX.add(bx)
            for pi, (p0, p1, brk) in enumerate(parts):
                pc = (k, p0, p1)
                if pi == 0 and m == 0 and k > 0 and joins.get(a + k - 1) and words:
                    words[-1]['pieces'].append(pc)
                else:
                    words.append(dict(pieces=[pc], brk=brk))
    for w in words:
        w['w'] = sum(p[2] - p[1] for p in w['pieces']) + g_in * (len(w['pieces']) - 1)
    l0 = lines[0]; l1 = lines[1]
    sx_first = l0['x0'] - l0['xr0']; sx_cont = l1['x0'] - l1['xr0']
    # 오른쪽 끝(잉크): 가득 찬 줄의 마지막 잉크
    R = statistics.median([d['segs'][-1][1] - d['l']['xr0'] for d in info[:-1]])
    first_ink = info[0]['segs'][0][0] - l0['xr0']; cont_ink = info[1]['segs'][0][0] - l1['xr0']
    def attempt(target, fxs, smins):
        for fx in fxs:
            for smin in smins:
                res = _fill(words, fx, sp * smin, R, first_ink, cont_ink, sp, target)
                if len(res) <= target: return (res, fx)
    out = None
    if (key, a) in SHRINK:
        out = attempt(len(lines) - SHRINK[(key, a)], [1 - 0.005 * i for i in range(13)], (0.8, 0.7, 0.6))
    if out is None:
        # 줄 수가 같은 풀이 가운데, 띄어쓰기가 고른 것(조금 좁히는 것까지 포함해) 고름
        cands = []
        for fx in (1.0, 0.995, 0.99, 0.985):
            for smin in (0.8, 0.72):
                res = _fill(words, fx, sp * smin, R, first_ink, cont_ink, sp, len(lines))
                if len(res) <= len(lines) and res[0] is not None:
                    cands.append((_fill.cost + 3000 * (1 - fx), -fx, res, fx)); break
            if cands and cands[-1][0] < 1: break
        if cands:
            nr = len(cands[0][2])     # 줄 수는 처음 풀이(좁히지 않은 것)와 같게
            c = min((t for t in cands if len(t[2]) == nr), key=lambda t: (t[0], t[1])); out = (c[2], c[3])
    if out is None: out = (_fill(words, 1.0, sp * 0.8, R, first_ink, cont_ink), 1.0)
    rows, fx = out
    LOG.append((key, a, b, 'ok', len(lines), len(rows), round(fx, 3), round(sp, 2), round(g_in, 2)))
    # 줄 높이: 원본 줄 띠 높이를 차례로
    hs = [d['l']['bb'] - d['l']['bt'] for d in info]
    offs = [d['l']['y0'] - d['l']['bt'] for d in info]
    body = statistics.median(hs[1:-1]) if len(hs) > 2 else hs[0]
    blocks = []
    n = len(rows)
    for r_i, row in enumerate(rows):
        if r_i == 0: h, off = hs[0], offs[0]
        elif r_i == n - 1: h, off = hs[-1], offs[-1]
        else:
            src = min(r_i, len(hs) - 2)
            h, off = (hs[src], offs[src]) if 0 < src < len(hs) - 1 else (body, statistics.median(offs))
        blocks.append(('line', h, _drawer(book, doc, info, row, off, fx, g_in, r_i == n - 1, sp, r_i == 0),
                       [fxs - info[0]['l']['xr0'] for fxs, fw, fc in info[0]['fr']]))
    return blocks

def _fill(words, fx, smin, R, first_ink, cont_ink, sp=None, maxl=None):
    """줄 나누기: 줄 수는 가장 적게(maxl 이하) 하면서, 줄마다 띄어쓰기가 보통 간격(sp)에서 덜 벗어나게(동적 계획법)"""
    n = len(words); sp = sp or smin / 0.8
    W = [w['w'] * fx for w in words]
    B = [bool(w.get('brk')) for w in words]      # 이 낱말 앞에서 반드시 줄 바꿈
    # 가장 적은 줄 수(욕심 채우기)
    rows_g = []; cur = []; x0 = first_ink
    for w, bk in zip(W, B):
        if cur and (bk or x0 + sum(cur) + w + smin * len(cur) > R + 0.3): rows_g.append(cur); cur = [w]; x0 = cont_ink
        else: cur.append(w)
    ng = len(rows_g) + 1
    L = min(ng, maxl) if maxl else ng
    INF = float('inf')
    best = [[INF] * (L + 1) for _ in range(n + 1)]; prv = [[0] * (L + 1) for _ in range(n + 1)]
    best[0][0] = 0
    pre = [0]
    for w in W: pre.append(pre[-1] + w)
    for j in range(1, n + 1):
        for i in range(j - 1, -1, -1):
            x0 = first_ink if i == 0 else cont_ink
            k = j - i; tot = pre[j] - pre[i]
            if k > 1 and x0 + tot + smin * (k - 1) > R + 0.3: break
            if k > 1 and any(B[i + 1:j]): break       # 줄 안에 '반드시 줄 바꿈' 낱말이 있으면 안 됨
            if j == n:
                c = 0 if (k == 1 or x0 + tot + sp * (k - 1) <= R + 0.3) else ((R - x0 - tot) / (k - 1) - sp) ** 2 * (k - 1)
            elif k == 1: c = 1e5
            else:
                g = (R - x0 - tot) / (k - 1)
                c = (g - sp) ** 2 * (k - 1) * (1 if g >= sp else 3)
            for m in range(1, L + 1):
                if best[i][m - 1] + c < best[j][m]: best[j][m] = best[i][m - 1] + c; prv[j][m] = i
    m = min(range(1, L + 1), key=lambda m: best[n][m])
    _fill.cost = best[n][m]
    if best[n][m] == INF: return [None] * (ng + 1)
    rows = []; j = n
    while j > 0:
        i = prv[j][m]; rows.append((first_ink if i == 0 else cont_ink, words[i:j])); j = i; m -= 1
    rows.reverse()
    return rows

def _drawer(book, doc, info, row, off, fx, g_in, last, sp, first):
    x0, ws = row
    R = statistics.median([d['segs'][-1][1] - d['l']['xr0'] for d in info[:-1]])
    tot = sum(w['w'] * fx for w in ws)
    if len(ws) == 1:
        gap = sp
    elif last:
        gap = min(sp, (R - x0 - tot) / (len(ws) - 1))   # 마지막 줄: 보통 간격으로 왼쪽 맞춤(넘치면 좁힘)
    else:
        gap = (R - x0 - tot) / (len(ws) - 1)
    # 낱말 조각 배치(원본 단 기준 x → 출력 단 기준 x)
    items = []; x = x0
    for w in ws:
        for pi, (k, sx0, sx1) in enumerate(w['pieces']):
            d = info[k]; l = d['l']
            items.append((k, sx0, sx1, x))
            x += (sx1 - sx0) * fx + (g_in * fx if pi < len(w['pieces']) - 1 else 0)
        x += gap
    def draw(page, ox, ytop):
        """ox: 출력 단 기준 x0, ytop: 이 줄 띠 위 끝(출력 y)"""
        und_out = []
        for k, sx0, sx1, nx in items:
            d = info[k]; l = d['l']
            ld, lp = slim._slim_acc(doc, l['s']['pg'] - 1, fitz.Rect(d['band']), tuple(d['ge']))
            pl = 0.0 if sx0 in SPLITX else 0.9; pr = 0.0 if sx1 in SPLITX else 0.9     # 낱말 안 나눈 자리는 여유 없이(옆 글자가 묻지 않게)
            clip = fitz.Rect(sx0 - pl, l['bt'], sx1 + pr, l['bb'])
            y0 = ytop + (l['bt'] - l['y0']) + off
            r = fitz.Rect(ox + nx - pl * fx, y0, ox + nx + (sx1 - sx0 + pr) * fx, y0 + (l['bb'] - l['bt']))
            slim.show_acc(page, r, ld, lp, clip)
            mp = lambda x, sx0=sx0, nx=nx, d=d: ox + nx + (x - sx0) * fx
            for ux0, ux1, uy, uw, uc in d['und']:
                a_ = max(ux0, sx0 - 1.2); b_ = min(ux1, sx1 + 1.2)
                if b_ > a_ + 0.5:
                    und_out.append([mp(a_), mp(b_), y0 + (uy - l['bt']), uw, uc, ux0 < sx0 - 1.0, ux1 > sx1 + 1.0])
            for br, bw, bc in d['box']:
                if br.x0 < sx1 and br.x1 > sx0:
                    page.draw_rect(fitz.Rect(mp(max(br.x0, sx0 - 3)), y0 + br.y0 - l['bt'], mp(min(br.x1, sx1 + 3)), y0 + br.y1 - l['bt']), color=bc, width=bw)
        # 밑줄: 이웃 낱말과 원본에서 이어졌으면 사이 띄어쓰기까지 잇기
        und_out.sort(key=lambda u: u[0])
        merged = []
        for u in und_out:
            if merged and merged[-1][6] and u[5] and u[0] - merged[-1][1] < 14 and abs(u[2] - merged[-1][2]) < 3:
                merged[-1][1] = u[1]; merged[-1][6] = u[6]
            else: merged.append(u)
        for x0_, x1_, y_, w_, c_, *_ in merged:
            page.draw_line((x0_, y_), (x1_, y_), color=c_, width=w_)
        # 지문 상자 세로선
        d0 = info[0]; l = d0['l']
        for fxs, fw, fc in d0['fr']:
            xx = ox + (fxs - l['xr0'])
            page.draw_line((xx, ytop), (xx, ytop + H_[0]), color=fc, width=fw)
        # 띠 안 가로 상자선(지문 상자 위/아래 선)
        if first:
            l = info[0]['l']
            for x0_, x1_, y_, w_, c_ in info[0]['hl']:
                page.draw_line((ox + x0_ - l['xr0'], ytop + y_ - l['bt']), (ox + x1_ - l['xr0'], ytop + y_ - l['bt']), color=c_, width=w_)
        if last:
            l = info[-1]['l']
            for x0_, x1_, y_, w_, c_ in info[-1]['hl']:
                yy = ytop + H_[0] - (l['bb'] - y_)
                page.draw_line((ox + x0_ - l['xr0'], yy), (ox + x1_ - l['xr0'], yy), color=c_, width=w_)
    H_ = [0]
    def run(page, ox, ytop, h):
        H_[0] = h; draw(page, ox, ytop)
    return run

_sp_cache = {}
