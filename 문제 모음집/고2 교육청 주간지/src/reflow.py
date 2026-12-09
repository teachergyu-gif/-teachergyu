"""지문·선지·발문 다시 흘리기: 원본 줄이 낱말 중간에서 끊긴 문단을 낱말 사이에서만 끊기게 다시 짠다.
원본 글자 모양(벡터)은 그대로 두고 낱말 조각을 옮긴다. 문단의 줄 수·줄마다 왼끝·오른끝은 원본과 같게 하고
(양쪽 맞춤), 띄어쓰기 폭이 원본 띄어쓰기와 가장 덜 달라지도록 줄 나눔을 고른다(동적 계획법).
- 밑줄·낱말 상자 안의 띄어쓰기는 폭을 바꾸지 않는다(밑줄 끊김·상자 벌어짐 방지)
- 원본 줄 끝에서 갈라진 낱말은 한 낱말로 붙인다
- 글자가 아닌 그림(옛 글자 그림 등)이 걸친 띄어쓰기는 끊지도 늘이지도 않는다"""
import math
import re
import os
import fitz

H = lambda c: '가' <= c <= '힣'
SENT = '.,?!;:…'
LSTART = re.compile(r'^([①-⑩]|\d{1,2}\.|[◦•○▪※*＊])')      # 번호가 다음 낱말과 붙어 뽑힌 경우


def label_of(ln):
    """줄 첫머리 번호·기호 → 그 뒤 글자가 시작하는 x (없으면 None)"""
    t = ln.words[0]['t']
    if LABEL.match(t):
        return ((ln.words[1]['x0'] if len(ln.words) > 1 else ln.words[0]['x1'], ln.words[0]['x1']), ln.words[0]['x1'])
    m = LSTART.match(t)
    if m and m.end() >= len(t):
        return ((ln.words[1]['x0'] if len(ln.words) > 1 else ln.words[0]['x1'], ln.words[0]['x1']), ln.words[0]['x1'])
    if m:
        return ((ln.words[0]['cx'][m.end()], ln.words[0]['cx1'][m.end() - 1]), ln.words[0]['cx1'][m.end() - 1])
    return None
LABEL = re.compile(r'^(\d{1,2}\.|[①-⑩]|[ㄱ-ㅎ]\.|[ⓐ-ⓩ]|[㉠-㉯]|[A-Ea-e]\.|\(\d\)|[-•○◦▪※]|\[[A-Z가-힣]\]|\([가-하]\)|[가-힣A-Za-z]{1,6}\s?:)$')

_PC, _PD = {}, {}


def page_chars(d, p):
    k = (id(d), p)
    if k not in _PC:
        cs = []
        for b in d[p].get_text('rawdict')['blocks']:
            for l in b.get('lines', []):
                for sp in l['spans']:
                    for c in sp['chars']:
                        x0, y0, x1, y1 = c['bbox']
                        cs.append(dict(c=c['c'], x0=x0, y0=y0, x1=x1, y1=y1, o=c['origin'][0], oy=c['origin'][1], sz=sp['size']))
        _PC[k] = cs
    return _PC[k]


_PV = {}


def page_vl(d, p):
    """쪽의 세로선 [(x, y0, y1)] (가는 사각형 포함)"""
    k = (id(d), p)
    if k not in _PV:
        out = []
        for dr in d[p].get_drawings():
            for it in dr['items']:
                if it[0] == 'l':
                    a, b = it[1], it[2]
                    if abs(a.x - b.x) < .3 and abs(a.y - b.y) > 1:
                        out.append(((a.x + b.x) / 2, min(a.y, b.y), max(a.y, b.y)))
                elif it[0] in ('re', 'qu'):
                    rr = it[1].rect if it[0] == 'qu' else it[1]
                    if rr.width < 1.2 and rr.height > 1:
                        out.append(((rr.x0 + rr.x1) / 2, rr.y0, rr.y1))
        _PV[k] = out
    return _PV[k]


MARK = re.compile(r'\[[A-Za-z가-힣]{1,2}\]')


_PWD = {}


def page_words(d, p):
    k = (id(d), p)
    if k not in _PWD:
        _PWD[k] = [w[:4] for w in d[p].get_text('words')]
    return _PWD[k]


def page_draw(d, p):
    """쪽의 그림: (가로선 [(y, x0, x1, w)], 상자 [Rect], 그 밖의 잉크 [Rect])"""
    k = (id(d), p)
    if k not in _PD:
        hl, bx, ink = [], [], []
        for dr in d[p].get_drawings():
            r = dr['rect']
            if dr.get('type') == 'f' and dr.get('fill') and min(dr['fill']) > .95:
                continue                   # 흰 바탕 칠(글줄 뒤에 깔린 것): 보이지 않음
            for it in dr['items']:
                if it[0] == 'l':
                    a, b = it[1], it[2]
                    if abs(a.y - b.y) < .3 and abs(a.x - b.x) > 2:
                        hl.append(((a.y + b.y) / 2, min(a.x, b.x), max(a.x, b.x), dr.get('width') or .5))
                    elif abs(a.x - b.x) < .3:
                        pass               # 세로선: 상자 옆선·틀(따로 다룸)
                    else:
                        ink.append(fitz.Rect(min(a.x, b.x), min(a.y, b.y), max(a.x, b.x), max(a.y, b.y)))
                elif it[0] in ('re', 'qu'):
                    rr = it[1].rect if it[0] == 'qu' else it[1]
                    if rr.height < 1.2:
                        hl.append(((rr.y0 + rr.y1) / 2, rr.x0, rr.x1, rr.height))
                    elif rr.width < 1.2:
                        pass
                    else:
                        bx.append(fitz.Rect(rr))
                else:
                    ink.append(fitz.Rect(r))
        for im in d[p].get_image_info():
            ink.append(fitz.Rect(im['bbox']))
        _PD[k] = (hl, bx, ink)
    return _PD[k]


def frames(b):
    """띠 위아래를 꿰는 세로선(같은 x 토막을 합쳐 봄)의 x 목록"""
    c = b.clip
    byx = {}
    for v in b.vs:
        byx.setdefault(round(v[0], 1), []).append((v[1], v[2]))
    out = []
    for x, segs in byx.items():
        segs.sort()
        y = c.y0 + .8
        for a, z in segs:
            if a <= y + .6:
                y = max(y, z)
        if y >= c.y1 - .8:
            out.append(x)
    return out


class Line:
    """원본 한 줄(Strip 하나)의 낱말 분석"""
    def __init__(self, d, b, ext=None):
        self.b = b
        c = b.clip
        ey1 = ext.clip.y1 if ext is not None else c.y1
        cs = [x for x in page_chars(d, b.p) if c.x0 - 1 <= (x['x0'] + x['x1']) / 2 <= c.x1 + 1 and c.y0 - .5 <= x['oy'] <= c.y1 + .5]
        cs.sort(key=lambda x: x['o'])
        ink_ch = [x for x in cs if x['c'].strip()]
        self.ok = bool(ink_ch)
        if not self.ok:
            return
        szs = sorted(x['sz'] for x in ink_ch)
        self.sz = szs[len(szs) // 2]
        bl = sorted(x['oy'] for x in ink_ch if x['sz'] > self.sz * .8)
        self.base = bl[len(bl) // 2]
        # 한 줄짜리인지(표·여러 줄 띠는 다루지 않음)
        if any(abs(x['oy'] - self.base) > self.sz * .45 for x in ink_ch if x['sz'] > self.sz * .8):
            self.ok = False
            return
        # 틀(띠 위아래를 꿰는 세로선): 글자가 가장 많은 칸을 본문 칸으로
        fr = sorted(frames(b))
        edges = [c.x0 - 1] + fr + [c.x1 + 1]
        best = max(range(len(edges) - 1), key=lambda i: sum(edges[i] < (x['x0'] + x['x1']) / 2 < edges[i + 1] for x in ink_ch))
        self.L0, self.R0 = edges[best], edges[best + 1]
        self.SL, self.SR = self.L0 + .6, self.R0 - .6      # 제자리에 둘 왼쪽·오른쪽 끝(틀·범위 기호·괄호선)
        self.marks = []
        mid = lambda x: (x['x0'] + x['x1']) / 2
        inner = sorted((x for x in cs if self.L0 < mid(x) < self.R0 and x['c'].strip()), key=mid)
        if inner:
            # 띠 안팎 ±15의 세로선(범위 기호의 괄호선은 기호 줄에서 끊기기도 함)
            V = [(x, y0, y1) for x, y0, y1 in page_vl(d, b.p) if self.L0 + .5 < x < self.R0 - .5]
            vx = [x for x, y0, y1 in V if y1 > c.y0 - 15 and y0 < c.y1 + 15]
            vin = [x for x, y0, y1 in V if y1 > c.y0 + .5 and y0 < c.y1 - .5]
            # 왼쪽: [A] 같은 범위 기호(옆에 괄호선이 있을 때만) 또는 글자 앞의 괄호선
            n = 0
            m = MARK.match(''.join(x['c'] for x in inner[:4]))
            if m and len(inner) > len(m.group()):
                k = len(m.group())
                if any(inner[0]['x0'] - 4 <= x <= inner[k]['x0'] + .5 for x in vx):
                    n = k
            if m and not n and os.environ.get('RFMARK'):
                print('  MARKMISS-L', b.e, b.p, round(c.y0), ''.join(x['c'] for x in inner[:12]))
            elif n and os.environ.get('RFMARK'):
                print('  MARK-L', b.e, b.p, round(c.y0), ''.join(x['c'] for x in inner[:12]))
            first = inner[n] if n < len(inner) else None
            if first is not None:
                lv = [x for x in vin if x < first['x0'] - 3]
                if n or lv:
                    self.marks += inner[:n]
                    if lv:
                        self.L0 = max(self.L0, max(lv))
                    self.SL = first['x0'] - .8
            # 오른쪽
            n = 0
            tail = inner[-4:]
            m = re.search(MARK.pattern + '$', ''.join(x['c'] for x in tail))
            if m and len(inner) > len(m.group()):
                k = len(m.group())
                if any(inner[-k]['x0'] - .5 <= x <= inner[-1]['x1'] + 4 for x in vx):
                    n = k
            if m and not n and os.environ.get('RFMARK'):
                print('  MARKMISS-R', b.e, b.p, round(c.y0), ''.join(x['c'] for x in inner[-12:]))
            elif n and os.environ.get('RFMARK'):
                print('  MARK-R', b.e, b.p, round(c.y0), ''.join(x['c'] for x in inner[-12:]))
            last = inner[-1 - n] if n < len(inner) else None
            if last is not None:
                rv = [x for x in vin if x > last['x1'] + 3]
                if n or rv:
                    self.marks += inner[len(inner) - n:]
                    if rv:
                        self.R0 = min(self.R0, min(rv))
                    self.SR = last['x1'] + .8
        mk = set(id(x) for x in self.marks)
        cs = [x for x in cs if self.L0 < mid(x) < self.R0 and id(x) not in mk and self.SL - .3 < mid(x) < self.SR + .3]
        hl, bx, ink = page_draw(d, b.p)
        top = min(x['y0'] for x in cs if x['c'].strip()) if any(x['c'].strip() for x in cs) else c.y0
        # 밑줄(글자 아래 가로선)·상자(글자 위에도 선, 또는 사각형) 범위
        self.ul, self.box, self.ink = [], [], []
        self.cuts, self.xtop = [], []    # 아래 것(다음 줄 낱말 상자·표)의 윗선 / 윗띠에 윗선이 있는 이 줄의 낱말 상자
        VL = page_vl(d, b.p)
        for y, x0, x1, w in hl:
            if not (c.y0 - .3 <= y <= ey1 + .3) or x1 < self.L0 or x0 > self.R0 or (x1 - x0) > (self.R0 - self.L0) * .97:
                continue
            ends = [(vy0, vy1) for vx, vy0, vy1 in VL if (abs(vx - x0) < 1.2 or abs(vx - x1) < 1.2)]
            down = [vy1 for vy0, vy1 in ends if abs(vy0 - y) < 1.2 and vy1 > y + 2]
            up = [vy0 for vy0, vy1 in ends if abs(vy1 - y) < 1.2 and vy0 < y - 2]
            if down and max(down) > ey1 + 1:
                self.cuts.append((x0, x1, y))
                continue
            if up and min(up) < c.y0 - 1:
                self.box.append((x0, x1))
                self.xtop.append((x0, x1, min(up)))
                continue
            if y > self.base - self.sz * .15:
                # 사본(trim)에서 글자 바닥 위의 밑줄은 글자 바로 밑으로 내렸다 → 잇는 선도 같은 높이로
                bt = [r[3] for r in page_words(d, b.p) if r[2] > x0 + 1 and r[0] < x1 - 1 and r[3] - 3.5 <= y <= r[3] + 3.5 and r[1] < y]
                if bt and y < max(bt) + .3 and not any(a_ - 1.2 <= y <= b_ + 1.2 for a_, b_ in ends):
                    y = max(bt) + .5
                self.ul.append((x0, x1, y, w))
            else:
                self.box.append((x0, x1))
        for r in bx:
            if r.y1 > c.y0 and r.y0 < c.y1 and r.x1 > self.L0 and r.x0 < self.R0 and r.height < (c.y1 - c.y0) * 1.5:
                self.box.append((r.x0, r.x1))
        for r in ink:
            if r.y1 > c.y0 + .5 and r.y0 < c.y1 - .5 and r.x1 > self.L0 and r.x0 < self.R0:
                self.ink.append((r.x0, r.x1))
        # 낱말
        ws, cur = [], []
        for x in cs:
            if x['c'] in ' 　\xa0':
                if cur:
                    ws.append(cur); cur = []
            else:
                cur.append(x)
        if cur:
            ws.append(cur)
        self.words = [dict(x0=min(min(x['x0'], x['o']) for x in w), x1=max(x['x1'] for x in w), t=''.join(x['c'] for x in w), cx=[min(x['x0'], x['o']) for x in w], cx1=[x['x1'] for x in w]) for w in ws]
        for a, z in self.box:             # 여러 낱말을 두른 상자: 첫·끝 낱말을 상자 변까지 넓힘(옆선이 이웃 낱말에 딸려 가지 않게)
            ov = [w for w in self.words if w['x1'] > a and w['x0'] < z]
            if ov and z - a < (self.R0 - self.L0) * .9:
                ov[0]['x0'] = min(ov[0]['x0'], a - .3)
                ov[-1]['x1'] = max(ov[-1]['x1'], z + .3)
        for w in self.words:              # 낱말에 걸친 상자·잉크만큼 넓힘
            for a, z in self.box + self.ink:
                if a < w['x1'] and z > w['x0'] and (z - a) < (w['x1'] - w['x0']) + 12:
                    w['x0'] = min(w['x0'], a - .3); w['x1'] = max(w['x1'], z + .3)
        self.first_c = cs[0]['c'] if cs else ' '
        self.last_c = cs[-1]['c'] if cs else ' '
        # 낱말 사이 칸 종류
        self.gaps = []
        for i in range(len(self.words) - 1):
            a, z = self.words[i]['x1'], self.words[i + 1]['x0']
            m = (a + z) / 2
            g = z - a
            if any(x0 <= m <= x1 for x0, x1 in self.box) or any(x0 < z and x1 > a for x0, x1 in self.ink) or g < 0:
                t = 'glue'
            elif any(x0 <= m <= x1 for x0, x1, _, _ in self.ul):
                t = 'ul'
            else:
                t = 'sp'
            self.gaps.append((t, g))
        if self.words and LABEL.match(self.words[0]['t']) and self.gaps:
            self.gaps[0] = ('glue', self.gaps[0][1])       # 번호·기호 뒤 칸은 그대로
        self.underlined = lambda w: any(x0 <= (w['x0'] + w['x1']) / 2 <= x1 for x0, x1, _, _ in self.ul)
        self.left = self.words[0]['x0'] if self.words else self.L0
        self.right = self.words[-1]['x1'] if self.words else self.R0


SMIN, SMAX = float(os.environ.get('SMIN', .55)), float(os.environ.get('SMAX', 2.7))
WHY = [None]
FAILS = []
CSP = []
OKS = []


def mid_word(lc, fc):
    if lc in ' 　\xa0' or fc in ' 　\xa0':
        return False
    if lc in SENT:
        return False
    if lc in ')]’”」』' and fc in '([‘“「『':
        return False
    return True


def paragraphs(lines):
    """줄 목록(Line, 연이은 띠) → 문단 [줄 번호 목록]"""
    paras, cur = [], []
    # 묶음(원본 쪽·단·틀)마다 오른끝·왼끝 기준
    grp = {}
    for i, ln in enumerate(lines):
        if ln is None or isinstance(ln, str) or not ln.words:
            continue
        k = (ln.b.p, round(ln.b.clip.x0), round(ln.R0))
        g = grp.setdefault(k, dict(R=0, L=1e9))
        g['R'] = max(g['R'], ln.right)
        if label_of(ln) is None:
            g['L'] = min(g['L'], ln.left)
    gkey = lambda ln: (ln.b.p, round(ln.b.clip.x0), round(ln.R0))
    # 양끝 맞춤으로 오른끝에 닿은 줄 수(시처럼 한 줄만 우연히 긴 묶음은 문단으로 잇지 않음)
    rs = {}
    for ln in lines:
        if isinstance(ln, Line) and ln.words:
            rs.setdefault(gkey(ln), []).append(ln.right)
    for k, v in rs.items():
        top = max(sum(abs(x - r) < .8 for x in v) for r in v)      # 오른끝이 같은 줄의 가장 큰 무리
        ok = (top >= 3 and top >= .25 * len(v)) or (top >= 2 and len(v) <= 5) or len(v) <= 2
        grp[k]['nfull'] = top if ok else 0
    hang = None
    for i, ln in enumerate(lines):
        if isinstance(ln, str):
            continue
        if ln is None or not ln.words:
            if cur:
                paras.append(cur); cur = []
            continue
        g = grp[gkey(ln)]
        start = True
        if cur:
            pv = lines[cur[-1]]
            pg = grp[gkey(pv)]
            full = pv.right >= pg['R'] - 2.0 and pv.R0 - pg['R'] < pv.sz * 2.5 and not re.search(r'[·…]{3}', pv.words[-1]['t'])
            lab = label_of(ln) is not None or ln.b.numbox
            near = abs(ln.left - g['L']) < 1.6 or abs(ln.left - pv.left) < 1.0 or (hang is not None and min(abs(ln.left - hx - (g['L'] - hang[1])) for hx in hang[0]) < 1.6) \
                or (len(cur) > 1 and abs(ln.left - lines[cur[-1]].left) < 1.6 and lines[cur[-1]].left - pg['L'] == ln.left - g['L'])
            # 가까운 줄(앞뒤 4줄)에도 오른끝에 닿은 줄이 있어야 산문(시 사이 한 줄만 긴 경우 제외)
            near_ln = [x for x in lines[max(0, cur[-1] - 6):cur[-1] + 7] if isinstance(x, Line) and x.words and gkey(x) == gkey(pv)]
            loc = sum(abs(x.right - pv.right) < .8 for x in near_ln)
            prose = (pg.get('nfull', 0) > 0 and (loc >= 2 or len(near_ln) <= 2)) or hang is not None or os.environ.get('NOPROSE')
            # 틀(범위 기호 괄호선 등) 안팎이 바뀌는 곳은 문단을 나눈다: 낱말이 범위 밖으로 넘나들지 않게
            samebox = ln.b.p != pv.b.p or round(ln.b.clip.x0) != round(pv.b.clip.x0) or \
                (abs(ln.L0 - pv.L0) < 1.0 and abs(ln.R0 - pv.R0) < 1.0)
            if full and not lab and near and prose and ln.b.gap < pv.sz * 1.6:
                if samebox:
                    start = False
                elif pv.last_c not in SENT + '”’」』)':
                    pv.cont = True               # 문단 끝이 아니므로 끝줄도 양끝 맞춤
        if start:
            if cur:
                paras.append(cur)
            cur = [i]
            hx = label_of(ln)
            hang = (hx[0], g['L']) if hx is not None else None
        else:
            cur.append(i)
    if cur:
        paras.append(cur)
    return paras


CIRC = '①②③④⑤⑥⑦⑧⑨⑩'
SUB = re.compile(r'^([㉠-㉯ⓐ-ⓩ]|\([가-하]\)|\(\d\)|[A-Ea-e]\s?:|[ㄱ-ㅎ]\.)')


def hang_fix(L):
    """선지(① 글…)의 둘째 줄부터가 글 시작에 딱 맞춰 들어가 있으면 → 번호 오른끝 x (아니면 None).
    ① 뒤에 ㉠·ⓐ 같은 둘째 기호가 오는 선지는 그 기호에 맞춘 지금 내어쓰기를 둔다."""
    a = L[0]
    if not a.words or not a.words[0]['t'] or a.words[0]['t'][0] not in CIRC:
        return None
    if any(ln.b.p != a.b.p or round(ln.b.clip.x0) != round(a.b.clip.x0) for ln in L):
        return None
    w0 = a.words[0]
    if len(w0['t']) > 1:
        body, tx = w0['t'][1:], w0['cx'][1]
    elif len(a.words) > 1:
        body, tx = a.words[1]['t'], a.words[1]['x0']
    else:
        return None
    if SUB.match(body):
        return None
    hx = w0['cx1'][0] - .4
    if tx - hx < 1.8:
        return None
    if not any(abs(ln.left - tx) < 1.2 for ln in L[1:]):
        return None
    return hx


SQUEEZE = []      # 이 글로 시작하는 문단은 한 줄 줄여 짠다(끝 줄 짧은 낱말을 앞 줄로 당김: 단 넘김 막기)


def plan_para(lines, idx):
    """문단 하나: 갈라진 낱말이 있으면 다시 짜서 각 줄 Strip.chunks를 만든다 → 고쳤으면 True"""
    L = [lines[i] for i in idx]
    if len(L) < 2:
        return False
    brk = [mid_word(a.last_c, b.first_c) for a, b in zip(L, L[1:])]
    hx = hang_fix(L)
    ptxt = ''.join(w['t'] for ln in L for w in ln.words)
    squeeze = any(ptxt.startswith(k.replace(' ', '')) for k in SQUEEZE)
    if not any(brk) and hx is None and not squeeze:
        return False
    sps = [g for ln in L for t, g in ln.gaps if t == 'sp']
    s0 = sorted(sps)[len(sps) // 2] if sps else L[0].sz * .3
    s0 = max(s0, L[0].sz * .18)
    sz = L[0].sz
    if any(t == 'sp' and g > s0 * 3.2 for ln in L for t, g in ln.gaps):
        WHY[0] = 'widegap'; return False                     # 칸 띄움(표처럼 벌린 줄)이 있는 문단은 손대지 않음

    def plain(ln, w):
        """자간을 벌리거나 좁혀도 되는 맨 낱말(밑줄·상자·잉크 없음)"""
        if len(w['cx']) != len(w['t']) or len(w['t']) < 1 or ln.underlined(w):
            return False
        if any(x0 < w['x1'] and x1 > w['x0'] for x0, x1 in ln.box + ln.ink):
            return False
        return all(b > a for a, b in zip(w['cx'], w['cx'][1:]))

    # 토막(token): 조각 [(줄, 낱말 번호)] + 뒤 칸 (종류, 폭)
    toks = []
    for j, ln in enumerate(L):
        for wi, w in enumerate(ln.words):
            if j > 0 and wi == 0 and brk[j - 1]:
                toks[-1]['pieces'].append((j, wi))
            else:
                toks.append(dict(pieces=[(j, wi)]))
            if wi < len(ln.words) - 1:
                toks[-1]['gap'] = ln.gaps[wi]
            elif j < len(L) - 1 and not brk[j]:
                nw = L[j + 1].words[0]
                if ln.underlined(ln.words[wi]) and L[j + 1].underlined(nw):
                    toks[-1]['gap'] = ('ulx', s0)
                else:
                    toks[-1]['gap'] = ('sp', s0)
    toks[-1]['gap'] = ('end', 0)
    for t in toks:
        ws = [(L[j], L[j].words[wi]) for j, wi in t['pieces']]
        t['w'] = sum(w['x1'] - w['x0'] for _, w in ws)
        t['plain'] = all(plain(ln, w) for ln, w in ws)
        t['nc'] = sum(len(w['t']) for _, w in ws) - 1 if t['plain'] else 0
    N, n = len(toks), len(L) - (1 if squeeze else 0)
    for a_, b_ in zip(L, L[1:]):
        if a_.cuts and any(abs(xt[0] - ct[0]) < 1.2 and abs(xt[1] - ct[1]) < 1.2 for xt in b_.xtop for ct in a_.cuts):
            a_.cut_owned = True
            b_.ext_ok = True
    lefts = [ln.left for ln in L]
    if hx is not None:                                   # 선지 둘째 줄부터: 번호 오른끝에 맞춰 내어쓰기
        lefts = [lefts[0]] + [hx if lf > hx + 1.5 else lf for lf in lefts[1:]]
    gk = lambda ln: (ln.b.p, round(ln.b.clip.x0), round(ln.R0))
    RG = {}
    for ln in L[:-1]:
        RG[gk(ln)] = max(RG.get(gk(ln), 0), ln.right)
    for ln in L:
        RG.setdefault(gk(ln), ln.right)
    rights = [ln.right if ln.right > RG[gk(ln)] - 2.5 else RG[gk(ln)] for ln in L[:-1]] + [RG[gk(L[-1])]]
    if gk(L[-1]) not in {gk(ln) for ln in L[:-1]}:     # 마지막 줄만 다음 단에 넘어간 경우: 그 단의 오른끝까지 씀
        rights[-1] = max(rights[-1], L[-1].R0 - min(ln.R0 - RG[gk(ln)] for ln in L[:-1]))
    INF = float('inf')
    CMIN, CMAX = -.08 * sz, .1 * sz

    def cost(j, a, b):
        sw = sum(toks[i]['w'] for i in range(a, b))
        nch = sum(toks[i]['nc'] for i in range(a, b))
        fixed, nst = 0.0, 0
        for i in range(a, b - 1):
            t, g = toks[i]['gap']
            if t in ('sp', 'ul', 'ulx'):
                nst += 1
            else:
                fixed += g
        if b < N and toks[b - 1]['gap'][0] not in ('sp', 'ul', 'ulx'):
            return INF, None
        room = rights[j] - lefts[j]
        if j < n - 1 or (getattr(L[-1], 'cont', False) and not squeeze):
            slack = room - sw - fixed
            if nst == 0:
                if nch and CMIN <= slack / nch <= CMAX:
                    c = slack / nch
                    return 30 * (c / sz) ** 2, (s0, c)
                return (0.0, (s0, 0.0)) if abs(slack) < 1.0 else (INF, None)
            s = slack / nst
            c = 0.0
            if s < s0 * SMIN or s > s0 * SMAX:
                s = min(max(s, s0 * SMIN), s0 * SMAX)
                if not nch:
                    return INF, None
                c = (slack - nst * s) / nch
                if not CMIN <= c <= CMAX:
                    return INF, None
            return math.log(s / s0) ** 2 + 30 * (c / sz) ** 2 + (.05 if c else 0), (s, c)
        # 마지막 줄: 본디 칸, 넘치면 칸·자간을 조금 좁힘
        need = sw + fixed + nst * s0 - room - .3
        if need <= 0:
            return 0.0, (s0, 0.0)
        s = max(s0 * SMIN, s0 - need / nst) if nst else s0
        rest = need - nst * (s0 - s)
        if rest <= 0:
            return math.log(s / s0) ** 2, (s, 0.0)
        if not nch or -rest / nch < CMIN * (1.4 if squeeze else 1):
            return INF, None
        c = -rest / nch
        return math.log(s / s0) ** 2 + 30 * (c / sz) ** 2 + .05, (s, c)

    best = [[INF] * (N + 1) for _ in range(n + 1)]
    back = [[None] * (N + 1) for _ in range(n + 1)]
    best[0][0] = 0.0
    MAXT = 40
    for j in range(n):
        for a in range(N):
            if best[j][a] == INF:
                continue
            for b in range(a + 1, min(N, a + MAXT) + 1):
                if j < n - 1 and b == N:
                    break
                c, sc = cost(j, a, b)
                if c == INF:
                    continue
                v = best[j][a] + c
                if v < best[j + 1][b]:
                    best[j + 1][b] = v
                    back[j + 1][b] = (a, sc)
    if best[n][N] == INF:
        WHY[0] = 'dp'
        if os.environ.get('RFDEBUG') == '3':
            print('DP', n, N, s0, [round(x, 1) for x in lefts], [round(x, 1) for x in rights])
            for j, ln in enumerate(L):
                print('   ', j, round(ln.left, 1), round(ln.right, 1), round(ln.L0, 1), round(ln.R0, 1), [(t[0], round(g, 1)) for t, g in ln.gaps if t != 'sp'], ' '.join(w['t'] for w in ln.words))
            for bb in range(1, 12):
                print('    c0', bb, cost(0, 0, bb), toks[bb - 1]['gap'], round(toks[bb - 1]['w'], 1), toks[bb - 1]['nc'], toks[bb - 1]['pieces'])
            reach = [max([b for b in range(N + 1) if best[j][b] < INF] or [-1]) for j in range(n + 1)]
            print('    reach', reach)
        return False
    cuts = []
    b = N
    for j in range(n, 0, -1):
        a, sc = back[j][b]
        cuts.insert(0, (a, b, sc))
        b = a
    if os.environ.get('RFDEBUG'):
        for j, (a, b, (s_, c_)) in enumerate(cuts):
            if c_:
                CSP.append((L[j].b.e if hasattr(L[j].b, 'e') else '', L[j].b.p, round(L[j].b.clip.y0), round(s_ / s0, 2), round(c_ / sz, 3)))
    # 줄마다 조각 배치
    for j, (a, b, (s, cc)) in enumerate(cuts):
        tgt = L[j]
        items = []          # dict(sj, wi, k, a, z, x): 원본 줄·낱말·글자(None=낱말 통째)·원본 x 범위·놓을 x
        x = lefts[j]
        bridges = []
        for i in range(a, b):
            t = toks[i]
            for pi, (sj, wi) in enumerate(t['pieces']):
                w = L[sj].words[wi]
                if cc and t['plain']:
                    cx = w['cx']
                    m = len(cx)
                    for k in range(m):
                        ca = w['x0'] if k == 0 else cx[k]
                        cz = cx[k + 1] if k + 1 < m else w['x1']
                        items.append(dict(sj=sj, wi=wi, k=k, last=k == m - 1, a=ca, z=cz, x=x))
                        x += cz - ca
                        if k + 1 < m or pi + 1 < len(t['pieces']):
                            x += cc
                else:
                    items.append(dict(sj=sj, wi=wi, k=None, last=True, a=w['x0'], z=w['x1'], x=x))
                    x += w['x1'] - w['x0']
            if i < b - 1:
                tp, g = t['gap']
                gw = s if tp in ('sp', 'ul', 'ulx') else g
                if tp in ('ul', 'ulx'):
                    j0, w0 = t['pieces'][-1]
                    u = [q for q in L[j0].ul if q[0] <= L[j0].words[w0]['x1'] + .5 and q[1] >= L[j0].words[w0]['x1'] - .5]
                    if u:
                        bridges.append((x - .3, x + gw + .3, (tgt.base - tgt.b.clip.y0) + (u[0][2] - L[j0].base), u[0][3]))
                x += gw
        tgt.b.chunks = make_chunks(L, j, items)
        tgt.b.bridges = bridges
    if squeeze:
        L[-1].b.chunks, L[-1].b.gone = [], True          # 비게 된 끝 줄 띠: 조판에서 뺌
    for ln in L:
        # 틀(띠를 꿰는 세로선)만 다시 긋고, 줄 안 낱말 상자 옆선은 옮긴 조각에 원본째 들어 있음
        ln.b.vs = [v for v in ln.b.vs if not (ln.L0 + .5 < v[0] < ln.R0 - .5)]
    return True


def make_chunks(L, j, items):
    """줄 j에 놓을 조각들 → [(쪽, 원본 자름 상자, 놓을 x, dy, 출처 띠)]"""
    tgt = L[j]
    c = tgt.b.clip
    out = []
    # 본문 칸 밖(틀 밖 [A] 표시 등)은 제자리
    if tgt.SL > c.x0 + 1.1:
        out.append((tgt.b.p, fitz.Rect(c.x0, c.y0, tgt.SL, c.y1), c.x0, 0, tgt.b))
    if tgt.SR < c.x1 - 1.1:
        out.append((tgt.b.p, fitz.Rect(tgt.SR, c.y0, c.x1, c.y1), tgt.SR, 0, tgt.b))
    # 아래 것의 윗선(다음 줄이 함께 옮겨 그리지 않을 때): 제자리
    for x0, x1, y in tgt.cuts:
        if not getattr(tgt, 'cut_owned', False) or y < tgt.base:
            out.append((tgt.b.p, fitz.Rect(x0 - .6, y - .6, x1 + .6, y + .6), x0 - .6, y - .6 - c.y0, tgt.b))
    # 띠 끝에 덧붙인 상자 윗선·아랫선은 제자리(낱말 조각으로 잘리지 않게 통째로)
    for y in getattr(tgt.b, 'caps', []):
        y0, y1 = max(c.y0, y - .6), min(c.y1, y + .6)
        out.append((tgt.b.p, fitz.Rect(tgt.L0 - .6, y0, tgt.R0 + .6, y1), tgt.L0 - .6, y0 - c.y0, tgt.b))
    # 같은 원본 줄에서 이어진 조각이 같은 거리만큼 옮겨지면 한 조각으로
    runs = []
    for it in items:
        dx = it['x'] - it['a']
        if runs:
            r = runs[-1]
            pv = r['end']
            cont = r['sj'] == it['sj'] and (
                (pv['wi'] == it['wi'] and pv['k'] is not None and it['k'] == pv['k'] + 1) or
                (it['wi'] == pv['wi'] + 1 and pv['last'] and it['k'] in (None, 0)))
            if cont and abs(r['dx'] - dx) < .02:
                r['end'] = it
                continue
        runs.append(dict(sj=it['sj'], dx=dx, start=it, end=it))
    for q, r in enumerate(runs):
        src = L[r['sj']]
        ws = src.words
        st, en = r['start'], r['end']
        x0, x1 = st['a'], en['z']
        # 낱말 가운데서 끊긴 곳은 글자 경계에서 딱 자르고, 낱말 끝은 이웃 칸의 반만큼 여유
        if st['k'] not in (None, 0):
            a = x0
        else:
            gl_src = (x0 - ws[st['wi'] - 1]['x1']) if st['wi'] > 0 else 1.2
            if q > 0:
                pe = runs[q - 1]['end']
                gl_new = (x0 + r['dx']) - (pe['z'] + runs[q - 1]['dx'])
            else:
                gl_new = 1.2
            a = x0 - max(.15, min(gl_src, gl_new) / 2)
        if not en['last']:
            z = x1
        else:
            gr_src = (ws[en['wi'] + 1]['x0'] - x1) if en['wi'] + 1 < len(ws) else 1.2
            if q + 1 < len(runs):
                ns = runs[q + 1]['start']
                gr_new = (ns['a'] + runs[q + 1]['dx']) - (x1 + r['dx'])
            else:
                gr_new = 1.2
            z = x1 + max(.15, min(gr_src, gr_new) / 2)
        a, z = max(a, src.SL), min(z, src.SR)
        dy = (tgt.base - tgt.b.clip.y0) - (src.base - src.b.clip.y0)
        # 띠 끝에 덧붙인 상자 윗선·아랫선은 낱말 조각에 넣지 않는다(옮긴 낱말에 선 토막이 따라가지 않게)
        ya, yz = src.b.clip.y0, src.b.clip.y1
        for x0c, x1c, y in src.cuts:                     # 아래 것의 윗선은 낱말 조각에서 뺌
            if x0c < z and x1c > a and y > src.base:
                yz = min(yz, y - .6)
        if getattr(src, 'ext_ok', False):                # 윗띠에 걸친 이 줄 낱말 상자: 윗선까지 같이 옮김
            for x0c, x1c, yt in src.xtop:
                if x0c < z and x1c > a:
                    ya = min(ya, yt - .6)
        for y in getattr(src.b, 'caps', []):
            if y > src.base:
                yz = min(yz, y - .6)
            else:
                ya = max(ya, y + .6)
        out.append((src.b.p, fitz.Rect(a, ya, z, yz), a + r['dx'], dy + (ya - src.b.clip.y0), src.b))
    return out


def reflow_blocks(d, blocks, Strip):
    """한 단위(지문·문항)의 블록 목록에서 문단마다 다시 흘리기 → 고친 문단 수"""
    lines, att = [], {}
    thin = lambda tb, last: isinstance(tb, Strip) and not tb.t.strip() and not tb.refs and tb.p == last.p and \
        abs(tb.clip.y0 - last.clip.y1) < .6 and tb.clip.height < 8 and abs(tb.clip.x0 - last.clip.x0) < .6 and abs(tb.clip.x1 - last.clip.x1) < .6

    def rule(tb, ln):
        """얇은 띠에 글줄 폭 거의 전부를 가로지르는 선(표 칸막이·틀 밑변)이 있으면 문단 경계"""
        hl, _, _ = page_draw(d, tb.p)
        if any(tb.clip.y0 - .3 <= y <= tb.clip.y1 + .3 and x0 <= ln.L0 + 1.5 and x1 >= ln.R0 - 1.5
               for y, x0, x1, w in hl):
            return True
        # 아래로 옆선이 내려가는 가로선 = 아래 상자(표·자료 상자)의 윗선: 밑줄 띠가 아님
        VL = page_vl(d, tb.p)
        return any(tb.clip.y0 - .3 <= y <= tb.clip.y1 + .3 and
                   any((abs(vx - x0) < 1.2 or abs(vx - x1) < 1.2) and abs(vy0 - y) < 1.2 and vy1 > tb.clip.y1 + 2
                       for vx, vy0, vy1 in VL)
                   for y, x0, x1, w in hl)

    for i, b in enumerate(blocks):
        # 글줄 바로 밑의 글자 없는 얇은 띠(그 줄 밑줄만 따로 잘린 것): 윗줄에 딸린 것으로 보고 문단을 끊지 않음
        if lines and isinstance(lines[-1], Line) and thin(b, lines[-1].b) and not rule(b, lines[-1]):
            att[i - 1] = b
            lines[-1] = Line(d, lines[-1].b, b)
            if not (lines[-1].ok and lines[-1].words):
                lines[-1] = None
            lines.append('skip')
            continue
        if isinstance(b, Strip) and not getattr(b, 'hl', False) and not b.refs and b.t.strip():
            ln = Line(d, b)
            lines.append(ln if ln.ok and ln.words else None)
        else:
            lines.append(None)
    # 다음 띠가 다시 흘리지 못하는 글줄(두 줄 띠 등)로 이어지면: 끝줄도 양끝 맞춤(문단 끝이 아님)
    gr = {}
    for ln in lines:
        if isinstance(ln, Line) and ln.words:
            k = (ln.b.p, round(ln.b.clip.x0), round(ln.R0))
            gr[k] = max(gr.get(k, 0), ln.right)
    for i, ln in enumerate(lines):
        if isinstance(ln, Line) and ln.words and i + 1 < len(blocks) and lines[i + 1] is None:
            nb = blocks[i + 1]
            if isinstance(nb, Strip) and nb.t.strip() and not getattr(nb, 'hl', False) and nb.p == ln.b.p and \
                    abs(nb.clip.y0 - ln.b.clip.y1) < 1.0 and ln.last_c not in SENT + '”’」』)' and \
                    ln.right >= gr[(ln.b.p, round(ln.b.clip.x0), round(ln.R0))] - 2.5:
                ln.cont = True
    n = 0
    if os.environ.get('RFDEBUG') == '2':
        for i, ln in enumerate(lines):
            print('  L', i, ln if isinstance(ln, str) else (type(blocks[i]).__name__, getattr(blocks[i], 'clip', None), repr(getattr(blocks[i], 't', ''))[:30], getattr(blocks[i], 'hl', None)) if ln is None else (label_of(ln), round(ln.sz,1), round(ln.left, 1), round(ln.right, 1), round(ln.L0, 1), round(ln.R0, 1), round(ln.b.clip.x0), ''.join(w['t'] for w in ln.words)[:25]))
        print('  P', paragraphs(lines))
    for para in paragraphs(lines):
        WHY[0] = None
        ok = plan_para(lines, para)
        if not ok and WHY[0]:
            FAILS.append((WHY[0], blocks[para[0]].e if hasattr(blocks[para[0]], 'e') else '', ' / '.join(''.join(w['t'] for w in lines[i].words)[:30] for i in para)))
        if not ok:
            continue
        n += 1
        OKS.append(' / '.join(''.join(w['t'] for w in lines[i].words)[:20] for i in para))
        # 줄에 딸린 얇은 띠(밑줄)도 그 줄 낱말 조각과 같은 자리로 옮긴다. 틀(본문 칸 밖)은 얇은 띠 제자리에
        for i in para:
            tb = att.get(i)
            if tb is None:
                continue
            last = lines[i].b
            lc = last.clip
            for j in para:
                b = lines[j].b
                add = [(tb.p, fitz.Rect(rc.x0, tb.clip.y0, rc.x1, tb.clip.y1), dest, dy + (tb.clip.y0 - lc.y0), tb)
                       for p, rc, dest, dy, srcs in b.chunks
                       if srcs is last and not (abs(rc.x0 - lc.x0) < .01 or abs(rc.x1 - lc.x1) < .01)]
                b.chunks = b.chunks + add
            L0, R0 = lines[i].L0, lines[i].R0
            c = tb.clip
            tb.chunks = []
            if L0 > c.x0 + .5:
                tb.chunks.append((tb.p, fitz.Rect(c.x0, c.y0, L0 + .6, c.y1), c.x0, 0, tb))
            if R0 < c.x1 - .5:
                tb.chunks.append((tb.p, fitz.Rect(R0 - .6, c.y0, c.x1, c.y1), R0 - .6, 0, tb))
            tb.vs = [v for v in tb.vs if not (L0 + .5 < v[0] < R0 - .5)]
    return n
