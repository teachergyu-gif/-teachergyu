"""문항 발문이 두 줄 이상일 때 둘째 줄부터를 내어쓰기(첫 줄 발문 첫 글자 아래)로 옮길 범위(원본 좌표)"""
import json
M = '/tmp/claude-0/s/210105667323/scratchpad/mg/'
_L = {'B': json.load(open(M + 'B.json')), 'M': json.load(open(M + 'M.json'))}
_G = json.load(open(M + 'grammar.json'))
GX = [(44.0, 281.0), (287.0, 522.0)]
STOP = set('①②③④⑤<〈[［(（ㄱ㉠㉡㉢㉣㉤ⓐⓑⓒⓓⓔⓕ*※')
def _raw(book, s):
    if book == 'G':
        x0, x1 = GX[s['col']]
        return [(w['y0'], w['y1'], w['x0'], w['x1'], w['t']) for w in _G[s['pg'] - 1]
                if x0 <= w['x0'] < x1 and s['y0'] - 1 <= w['y0'] and w['y1'] <= s['y1'] + 1]
    x0, x1 = (40, 384) if s['col'] == 0 else (388, 735)
    return [(l['y0'], l['y1'], l['x0'], l['x1'], ''.join(c[0] for c in l['pre'])) for l in _L[book][str(s['pg'])]['lines']
            if x0 <= l['x0'] < x1 and s['y0'] - 1 <= l['y0'] and l['y1'] <= s['y1'] + 1]
def _lines(book, s):
    """같은 높이 조각을 한 줄로: (y0, y1, x0, x1, text)"""
    out = []
    for w in sorted(_raw(book, s), key=lambda w: ((w[0] + w[1]) / 2, w[2])):
        if out and abs((w[0] + w[1]) / 2 - (out[-1][0] + out[-1][1]) / 2) < 3:
            o = out[-1]
            out[-1] = (min(o[0], w[0]), max(o[1], w[1]), min(o[2], w[2]), max(o[3], w[3]), o[4] + w[4] if w[2] >= o[2] else w[4] + o[4])
        else: out.append(w)
    return out
def gright(s):
    """문법 원본 단의 글줄 오른쪽 끝"""
    x0, x1 = GX[s['col']]
    xs = sorted(w['x1'] for p in _G for w in p if x0 <= w['x0'] < x1 and w['x1'] < x1 + 5)
    return xs[int(len(xs) * 0.98)]
_gr = {}
def gright(s, _f=gright):
    if s['col'] not in _gr: _gr[s['col']] = _f(s)
    return _gr[s['col']]
def hang(book, u):
    """→ (ya, yb, nx, dx, bx1): 원본 ya~yb 의 줄들을 오른쪽으로 dx(번호 왼쪽 nx 기준) 옮기면 발문 첫 글자 아래. 없으면 None"""
    s = u['strips'][0]; pre = u['label']['pre']
    nx = pre[0][1][0]
    tx = min((c[1][0] for c in pre if c[0].strip() and not c[0].isdigit() and c[0] != '.' and c[1][0] > nx + 5), default=None)
    if tx is None: return None
    L = _lines(book, s)
    yl = (pre[0][1][1] + pre[0][1][3]) / 2
    i0 = min(range(len(L)), key=lambda i: abs((L[i][0] + L[i][1]) / 2 - yl))
    gapmax = 7.0 if book == 'G' else 10.0
    J = []; prev = L[i0]
    for l in L[i0 + 1:]:
        t = l[4].lstrip()
        if not t or t[0] in STOP or l[2] > tx - 1.5 or l[2] < nx - 2 or l[0] - prev[1] > gapmax: break
        J.append(l); prev = l
    if not J: return None
    nxt = L[i0 + 1 + len(J)] if i0 + 1 + len(J) < len(L) else None
    ya = (L[i0][1] + J[0][0]) / 2
    yb = (J[-1][1] + nxt[0]) / 2 if nxt else min(J[-1][1] + 3, s['y1'])
    return (ya, yb, J[0][2], tx - J[0][2], max(l[3] for l in J))

def layout(book, u):
    """번호를 고정 자리에 두고 발문을 당겨 붙이기 위한 원본 정보.
    → dict(nx, xn1, tx, base, first=(y0, y1), conts=[(ya, yb, x0, x1)], nxt) 또는 None"""
    s = u['strips'][0]; pre = u['label']['pre']
    k = 0
    while k < len(pre) and (pre[k][0].isdigit() or pre[k][0] in '. '): k += 1
    cs = [c for c in pre[:k] if c[0].strip()]
    if not cs or k >= len(pre): return None
    nx = min(c[1][0] for c in cs); xn1 = max(c[1][2] for c in cs)
    tx = min((c[1][0] for c in pre[k:] if c[0].strip()), default=None)
    if tx is None: return None
    L = _lines(book, s)
    if not L: return None
    yl = (cs[0][1][1] + cs[0][1][3]) / 2
    i0 = min(range(len(L)), key=lambda i: abs((L[i][0] + L[i][1]) / 2 - yl))
    gapmax = 7.0 if book == 'G' else 10.0
    J = []; prev = L[i0]
    for l in L[i0 + 1:]:
        t = l[4].lstrip()
        if not t or t[0] in STOP or l[2] > tx + 3 or l[2] < nx - 2 or l[0] - prev[1] > gapmax: break
        J.append(l); prev = l
    seq = [L[i0]] + J
    nxt = L[i0 + len(seq)] if i0 + len(seq) < len(L) else None
    bands = []
    for j, l in enumerate(seq):
        top = s['y0'] if j == 0 else (seq[j - 1][1] + l[0]) / 2
        if j < len(seq) - 1: bot = (l[1] + seq[j + 1][0]) / 2
        else: bot = (l[1] + nxt[0]) / 2 if nxt else min(l[1] + 3, s['y1'])
        bands.append((top, bot, l[2], l[3]))
    return dict(nx=nx, xn1=xn1, tx=tx, base=cs[0][4], first=bands[0][:2], conts=bands[1:], yl=(cs[0][1][1], cs[0][1][3]))
