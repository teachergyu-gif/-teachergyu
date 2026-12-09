"""주간지 문제집 조판: 원본 시험지의 줄 띠를 벡터 그대로 A4 2단에 배치, 회별 번호 새로 매김.
사용: python3 compose.py issues.json 출력.pdf [시작회 끝회]"""
import sys, json, os, fitz
from trim import trimmed, prepare
import hset
import reflow
reflow.SQUEEZE += ['부인이 시비로 하여금 양생의 거문고를']   # 한 줄로 조여 작품 제목까지 한 단에(사용자 요청: 구운몽)
import re

H0 = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(H0)
NF = '/usr/share/fonts/truetype/nanum/'
FONT = {k: fitz.Font(fontfile=NF + f) for k, f in dict(
    sq='NanumSquareR.ttf', sqb='NanumSquareB.ttf', sqeb='NanumSquareEB.ttf',
    mj='NanumMyeongjo.ttf', mjb='NanumMyeongjoBold.ttf', mjeb='NanumMyeongjoExtraBold.ttf').items()}
NAVY = (0x29 / 255, 0x33 / 255, 0x4a / 255)
BEIGE = (0xBD / 255, 0xA8 / 255, 0x95 / 255)
GRAY = (.42, .42, .45)
PW, PH = 595.28, 841.89
ML = 28.0; GAP = 17.0
CW = (PW - 2 * ML - GAP) / 2
TOP1, TOP = 112.0, 64.0          # 회 첫 쪽 / 다른 쪽 본문 시작
BOT = 792.0                     # 본문 끝
TAILOVER = 10.0                 # 지문 끝 작품 제목 줄이 단 끝을 넘어도 되는 만큼
CIRC = '①②③④⑤'
EXNAME = lambda e: f"{e[:4]}학년도 {int(e[5:])}월 고2 학력평가"

SRC = {}
UNITS = {}


def qclip(u, s):
    """원본 문제지 띠의 자름 상자(두 단 모두 같은 너비)"""
    l0 = u['colL']['0'] - 3
    sw = s['mid'] - 1.2 - l0
    cx0 = l0 if s['c'] == 0 else u['colL']['1'] - 3
    return fitz.Rect(cx0, s['y0'], cx0 + sw, s['y1'])


def sclip(d, u, s):
    """qclip + 쪽 맨 아래 띠가 원본 쪽 번호 상자의 윗부분까지 물고 들어오면 그 앞에서 자른다(이상한 줄)"""
    c = qclip(u, s)
    fb = footer_box(d, s['p'])
    if fb and c.y0 < fb.y0 < c.y1 < fb.y0 + 4 and c.x0 < fb.x1 and fb.x0 < c.x1:
        c.y1 = fb.y0 - 1.0     # 상자 선 굵기(0.6pt)의 반까지 비켜서
    return c


def fix_caps(d, U):
    """상자(link) 첫 줄 위·끝 줄 아래에 원본 가로선(상자 윗변·밑변)이 띠 밖에 따로 있으면 그 줄 띠를 선까지 늘린다.
    (띠로 뽑히지 않아 지문 상자 윗선·아랫선이 빠지던 것)"""
    for x in U['units']:
        ss = x['strips']
        for i, s in enumerate(ss):
            lk = s.get('link')
            byfr = False
            if (not lk or len(lk) < 2) and s.get('fr') and len(s['fr']) >= 2:
                lk, byfr = s['fr'], True      # 이음은 없고 틀만: 옆선이 그 가로선에서 끝나야(상자가 닫힘) 붙인다
            if not lk or len(lk) < 2 or s.get('hl') or not s['t'].strip():
                continue
            V = vlines(d, s['p'])
            closes = lambda y, top: any(abs(vx - lk[0]) < 1.2 and abs((vy0 if top else vy1) - y) < 1.2 for vx, vy0, vy1 in V)
            pv = ss[i - 1] if i > 0 else None
            nx = ss[i + 1] if i + 1 < len(ss) else None
            span = lambda x0, x1: x0 <= lk[0] + 2 and x1 >= lk[-1] - 2
            if pv is None or (not pv.get('link') and not pv.get('hl')):
                lim = pv['y1'] if pv is not None and pv['p'] == s['p'] else s['y0'] - 8
                c = [y for y, x0, x1 in hlines(d, s['p']) if span(x0, x1) and max(lim, s['y0'] - 8) < y < s['y0']
                     and (not byfr or closes(y, True))]
                if c:
                    y = max(c)
                    for v in s.get('vs') or []:      # 옆선도 윗선까지 늘림(틀로 알아보게)
                        if v[1] <= s['y0'] + .8:
                            v[1] = min(v[1], y)
                    s['y0'] = y - .5
                    s['caps'] = s.get('caps', []) + [y]
            if nx is None or (not nx.get('link') and not nx.get('hl')):
                lim = nx['y0'] if nx is not None and nx['p'] == s['p'] else s['y1'] + 8
                c = [y for y, x0, x1 in hlines(d, s['p']) if span(x0, x1) and s['y1'] < y < min(lim, s['y1'] + (10 if byfr else 8))
                     and (not byfr or closes(y, False))]
                if c:
                    y = min(c)
                    for v in s.get('vs') or []:      # 옆선도 아랫선까지 늘림(틀로 알아보게)
                        if v[2] >= s['y1'] - .8:
                            v[2] = max(v[2], y)
                    s['y1'] = y + .5
                    s['caps'] = s.get('caps', []) + [y]


def fix_gaps(d, U):
    """이웃한 두 띠 사이 빈틈에 걸린 상자 가로선(낱말 상자 윗선 등)은 어느 띠에도 안 들어 지워진다
    → 옆선이 내려가는 윗선은 아래 띠에, 옆선이 올라오는 아랫선은 위 띠에 넣는다."""
    for x in U['units']:
        ss = x['strips']
        for pv, s in zip(ss, ss[1:]):
            if pv['p'] != s['p'] or s['y0'] - pv['y1'] < .05:
                continue
            for y, x0, x1 in hlines(d, s['p']):
                if not (pv['y1'] < y < s['y0']):
                    continue
                ends = [(vy0, vy1) for vx, vy0, vy1 in vlines(d, s['p']) if abs(vx - x0) < 1.2 or abs(vx - x1) < 1.2]
                if any(abs(vy0 - y) < 1.2 and vy1 > y + 2 for vy0, vy1 in ends):
                    y0 = y - .5
                    for v in s.get('vs') or []:
                        if v[1] <= s['y0'] + .8:
                            v[1] = min(v[1], y0)
                    s['y0'] = min(s['y0'], y0)
                elif any(abs(vy1 - y) < 1.2 and vy0 < y - 2 for vy0, vy1 in ends):
                    y1 = y + .5
                    for v in pv.get('vs') or []:
                        if v[2] >= pv['y1'] - .8:
                            v[2] = max(v[2], y1)
                    pv['y1'] = max(pv['y1'], y1)


def fix_longv(d, U):
    """쪽 높이의 40%가 넘는 긴 상자 옆선(긴 <보기> 상자 등)은 추출 때 단 구분선으로 여겨 빠졌다 →
    그 선이 지나는 띠마다 옆선(vs)·틀(fr)·이음(link)으로 다시 넣는다(띠 사이 틈에서 옆선이 끊기지 않게)."""
    LV = {}
    for x in U['units']:
        for s in x['strips']:
            p = s['p']
            if p not in LV:
                pg = d[p]
                H = pg.rect.height
                LV[p] = []
                for dr in pg.get_drawings():
                    r = dr['rect']
                    if r.width < 2 and r.height > H * .4 and len(dr['items']) == 1 and dr['items'][0][0] == 'l' \
                            and abs((r.x0 + r.x1) / 2 - s['mid']) > 2:
                        xv = round((r.x0 + r.x1) / 2, 1)
                        if all(abs(xv - q[0]) > .3 for q in LV[p]):
                            LV[p].append((xv, r.y0, r.y1, round(dr.get('width') or .3, 2),
                                          [round(v, 3) for v in (dr.get('color') or (0, 0, 0))]))
    if not any(LV.values()):
        return
    for x in U['units']:
        prev = None
        for s in x['strips']:
            vl = [v for v in LV.get(s['p'], []) if (v[0] < s['mid']) == (s['c'] == 0)]
            for xv, v0, v1, w, col in vl:
                if v0 < s['y1'] - .3 and v1 > s['y0'] + .3:
                    vs = s.get('vs') or []
                    if not any(abs(q[0] - xv) < .3 for q in vs):
                        vs.append([xv, round(max(v0, s['y0']), 2), round(min(v1, s['y1']), 2), w, col])
                        s['vs'] = sorted(vs)
                    if v0 <= s['y0'] + 3 and v1 >= s['y1'] - 3:
                        s['fr'] = sorted(set((s.get('fr') or []) + [xv]))
                    if prev is not None and prev['p'] == s['p'] and prev['c'] == s['c'] and v0 <= prev['y1'] and v1 >= s['y0']:
                        s['link'] = sorted(set((s.get('link') or []) + [xv]))
            prev = s


COLHEAD = re.compile(r'^(?:[Ⓐ-Ⓩⓐ-ⓩ㉠-㉯㉮-㉻]|\((?:[가-힣]|[A-Za-z])\)|\[[A-Za-z가-힣]\]|[A-Za-z가-힣])$')


def align_cols(blocks):
    """'Ⓐ Ⓑ' 같은 머리 줄 아래 ①~⑤ 선지가 칸으로 나뉜 것: 각 칸을 머리 기호 아래 가운데로 옮긴다."""
    def tlines(b, gapmin):
        """띠 안 글줄마다 [y0, y1, 토막들]: 토막 = [x0, x1, 글자]"""
        sd, _ = src(b.e)
        td, tp = trimmed(sd, b.p, b.clip)
        cs = []
        for bl in td[tp].get_text('rawdict', clip=b.clip)['blocks']:
            for l in bl.get('lines', []):
                for sp in l['spans']:
                    for c in sp['chars']:
                        r = fitz.Rect(c['bbox'])
                        if c['c'].strip() and b.clip.x0 <= (r.x0 + r.x1) / 2 <= b.clip.x1 and b.clip.y0 <= (r.y0 + r.y1) / 2 <= b.clip.y1:
                            cs.append((r, c['c']))
        lines = []
        for r, ch in sorted(cs, key=lambda q: (q[0].y0 + q[0].y1) / 2):
            m = (r.y0 + r.y1) / 2
            if lines and abs(m - lines[-1][3]) < 4:
                lines[-1][2].append((r.x0, r.x1, ch)); lines[-1][0] = min(lines[-1][0], r.y0); lines[-1][1] = max(lines[-1][1], r.y1)
            else:
                lines.append([r.y0, r.y1, [(r.x0, r.x1, ch)], m])
        out = []
        for y0, y1, cc, _ in lines:
            tk = []
            for x0, x1, ch in sorted(cc):
                if tk and x0 - tk[-1][1] < gapmin:
                    tk[-1] = [tk[-1][0], max(tk[-1][1], x1), tk[-1][2] + ch]
                else:
                    tk.append([x0, x1, ch])
            out.append([y0, y1, tk])
        return out
    i = 0
    while i < len(blocks):
        h = blocks[i]
        if not (isinstance(h, Strip) and h.chunks is None and h.t.strip() and not h.vs and len(h.t.replace(' ', '')) <= 12):
            i += 1
            continue
        hl_ = tlines(h, 4)
        ht = hl_[0][2] if len(hl_) == 1 else []
        if not (2 <= len(ht) <= 4 and all(COLHEAD.match(t[2]) for t in ht)):
            i += 1
            continue
        hc = [(t[0] + t[1]) / 2 for t in ht]
        rows, j = [], i + 1
        while j < len(blocks) and isinstance(blocks[j], Strip) and blocks[j].chunks is None and \
                blocks[j].t.lstrip()[:1] in '①②③④⑤' and blocks[j].clip.x0 == h.clip.x0:
            tl = tlines(blocks[j], 9)
            if not tl or any(len(tk) != len(ht) + 1 or tk[0][2][:1] not in '①②③④⑤' for _, _, tk in tl):
                break
            rows.append((blocks[j], tl))
            j += 1
        if len(rows) >= 2 and sum(len(tl) for _, tl in rows) >= 3:
            plan, allok = [], True
            for b, tl in rows:
                for y0, y1, tk in tl:
                    cells = tk[1:]
                    dest = [c - (t[1] - t[0]) / 2 for c, t in zip(hc, cells)]
                    ok = dest[0] > tk[0][1] + 4 and all(dest[q] + cells[q][1] - cells[q][0] + 6 < dest[q + 1] for q in range(len(cells) - 1)) \
                        and dest[-1] + cells[-1][1] - cells[-1][0] < b.clip.x1 - 1
                    allok = allok and ok
            if allok:
                for b, tl in rows:
                    c = b.clip
                    ch = []
                    for li, (y0, y1, tk) in enumerate(tl):
                        ya = c.y0 if li == 0 else (tl[li - 1][1] + y0) / 2
                        yz = c.y1 if li == len(tl) - 1 else (y1 + tl[li + 1][0]) / 2
                        cells = tk[1:]
                        dest = [cc - (t[1] - t[0]) / 2 for cc, t in zip(hc, cells)]
                        ch.append((b.p, fitz.Rect(c.x0, ya, tk[1][0] - 1.5, yz), c.x0, ya - c.y0, b))
                        for t, x in zip(cells, dest):
                            ch.append((b.p, fitz.Rect(t[0] - 1.5, ya, t[1] + 1.5, yz), x - 1.5, ya - c.y0, b))
                    b.chunks = ch
            i = j
        else:
            i += 1


def fix_thin(d, U):
    """두 글줄 사이의 글자 없는 얇은 가로선 띠가 이웃 줄 낱말 상자의 윗선(옆선이 다음 줄 안에서 끝남)이나
    아랫선(옆선이 앞 줄 안에서 시작)뿐이면 그 줄 띠에 합친다(문단이 끊기거나 상자 선이 조각나지 않게)."""
    for x in U['units']:
        ss, out = x['strips'], []
        i = 0
        while i < len(ss):
            s = ss[i]
            pv = out[-1] if out else None
            nx = ss[i + 1] if i + 1 < len(ss) else None
            if s.get('hl') and not s['t'].strip() and pv is not None and nx is not None and \
                    pv['t'].strip() and nx['t'].strip() and pv['p'] == s['p'] == nx['p'] and \
                    abs(s['y0'] - pv['y1']) < .6 and abs(nx['y0'] - s['y1']) < .6:
                hs = [(y, x0, x1) for y, x0, x1, w in reflow.page_draw(d, s['p'])[0] if s['y0'] - .3 <= y <= s['y1'] + .3]
                V = vlines(d, s['p'])
                def ends(y, x0, x1):
                    return [(vy0, vy1) for vx, vy0, vy1 in V if (abs(vx - x0) < 1.2 or abs(vx - x1) < 1.2)
                            and (abs(vy0 - y) < 1.2 or abs(vy1 - y) < 1.2)]
                tops = hs and all(any(abs(a - y) < 1.2 and y + 2 < b <= nx['y1'] + 1 for a, b in ends(y, x0, x1)) for y, x0, x1 in hs)
                bots = hs and all(any(abs(b - y) < 1.2 and pv['y0'] - 1 <= a < y - 2 for a, b in ends(y, x0, x1)) for y, x0, x1 in hs)
                if tops:
                    for v in nx.get('vs') or []:
                        if v[1] <= nx['y0'] + .8:
                            v[1] = min(v[1], s['y0'])
                    nx['y0'] = s['y0']
                    i += 1
                    continue
                if bots:
                    for v in pv.get('vs') or []:
                        if v[2] >= pv['y1'] - .8:
                            v[2] = max(v[2], s['y1'])
                    pv['y1'] = s['y1']
                    i += 1
                    continue
            out.append(s)
            i += 1
        x['strips'] = out


def src(e):
    if e not in SRC:
        SRC[e] = fitz.open(f'{ROOT}/raw/{e}.pdf')
        UNITS[e] = json.load(open(f'{H0}/units/{e}.json'))
        fix_longv(SRC[e], UNITS[e])
        fix_caps(SRC[e], UNITS[e])
        fix_gaps(SRC[e], UNITS[e])
        fix_thin(SRC[e], UNITS[e])
        os.makedirs(f'{H0}/trim', exist_ok=True)
        prepare(f'{H0}/trim/{e}.pdf', SRC[e], [(s['p'], sclip(SRC[e], UNITS[e], s)) for x in UNITS[e]['units'] for s in x['strips']])
    return SRC[e], UNITS[e]


def text(page, x, y, s, f='sq', size=9, color=(0, 0, 0), align='l', spacing=0):
    F = FONT[f]
    w = F.text_length(s, size) + spacing * max(0, len(s) - 1)
    if align == 'c': x -= w / 2
    elif align == 'r': x -= w
    tw = fitz.TextWriter(page.rect, color=color)
    if spacing:
        for ch in s:
            tw.append((x, y), ch, font=F, fontsize=size); x += F.text_length(ch, size) + spacing
    else:
        tw.append((x, y), s, font=F, fontsize=size)
    tw.write_text(page)
    return w


_XR, _REG = {}, set()


def lw(w):
    """원본 곧은 선 굵기 → 맞춘 굵기(trim.LW와 같게)"""
    import trim
    return trim.LW if 0 < w <= trim.LWMAX else w


def chunk_ops(page, td, tp, items):
    """원본 쪽(td[tp]) 조각 여러 개를 한 XObject로 그린다(조각마다 잘림 상자 + 옮김). show_pdf_page를 조각마다
    부르면 너무 느려서, 원본 쪽 XObject는 한 번만 만들고 내용 흐름에 직접 쓴다. items = [(원본 Rect, 놓을 Rect, 배율)]"""
    doc = page.parent
    key = (id(doc), id(td), tp)
    if key not in _XR:
        _XR[key] = page.show_pdf_page(fitz.Rect(0, 0, .5, .5), td, tp, clip=fitz.Rect(0, 0, .01, .01))
    xr = _XR[key]
    nm = f'RF{xr}'
    if (id(doc), page.number, xr) not in _REG:
        res = doc.xref_get_key(page.xref, 'Resources')
        if res[0] == 'xref':
            doc.xref_set_key(int(res[1].split()[0]), 'XObject/' + nm, f'{xr} 0 R')
        else:
            doc.xref_set_key(page.xref, 'Resources/XObject/' + nm, f'{xr} 0 R')
        _REG.add((id(doc), page.number, xr))
    SH = td[tp].mediabox.height
    PHp = page.mediabox.height
    ops = []
    for rc, D, k in items:
        e = D.x0 - k * rc.x0
        f = PHp - D.y0 - k * SH + k * rc.y0
        ops.append(f'q {D.x0:.3f} {PHp - D.y1:.3f} {D.width:.3f} {D.height:.3f} re W n {k:.5f} 0 0 {k:.5f} {e:.3f} {f:.3f} cm /{nm} Do Q')
    fitz.TOOLS._insert_contents(page, ('\n'.join(ops) + '\n').encode(), 1)


_HL = {}
_NB = {}


def hlines(d, p):
    """원본 쪽의 가로선 [(y, x0, x1)]"""
    k = (id(d), p)
    if k not in _HL:
        out = []
        for dr in d[p].get_drawings():
            for it in dr['items']:
                if it[0] == 'l' and abs(it[1].y - it[2].y) < .3 and abs(it[1].x - it[2].x) > 15:
                    out.append(((it[1].y + it[2].y) / 2, min(it[1].x, it[2].x), max(it[1].x, it[2].x)))
                elif it[0] == 're' and it[1].height < 1.2 and it[1].width > 15:
                    out.append(((it[1].y0 + it[1].y1) / 2, it[1].x0, it[1].x1))
        _HL[k] = out
    return _HL[k]


_VL = {}


def vlines(d, p):
    """원본 쪽의 세로선 [(x, y0, y1)]"""
    k = (id(d), p)
    if k not in _VL:
        out = []
        for dr in d[p].get_drawings():
            for it in dr['items']:
                if it[0] == 'l' and abs(it[1].x - it[2].x) < .3 and abs(it[1].y - it[2].y) > 1:
                    out.append(((it[1].x + it[2].x) / 2, min(it[1].y, it[2].y), max(it[1].y, it[2].y)))
                elif it[0] == 're' and it[1].width < 1.2 and it[1].height > 1:
                    out.append(((it[1].x0 + it[1].x1) / 2, it[1].y0, it[1].y1))
        _VL[k] = out
    return _VL[k]


_FT = {}


def footer_box(d, p):
    """원본 쪽 아래 가운데의 쪽 번호 상자 Rect(없으면 None)"""
    k = (id(d), p)
    if k not in _FT:
        pg = d[p]; W, H = pg.rect.width, pg.rect.height
        rs = [dr['rect'] for dr in pg.get_drawings()
              if dr['rect'].y0 > H * .88 and dr['rect'].height > 4 and 15 < dr['rect'].width < W * .3]
        _FT[k] = fitz.Rect(min(r.x0 for r in rs), min(r.y0 for r in rs), max(r.x1 for r in rs), max(r.y1 for r in rs)) if rs else None
    return _FT[k]


def numbox_right(d, p, nb):
    """문항 번호를 지울 흰 상자의 오른끝: 번호 끝 '.'의 실제 잉크 끝(뒤 글자·상자 선을 덮지 않게)"""
    k = (id(d), p, tuple(nb))
    if k not in _NB:
        r = nb[2] + .8
        try:
            rd = d[p].get_text('rawdict', clip=fitz.Rect(nb[0] - 1, nb[1] - 1, nb[2] + 1, nb[3] + 1))
            cs = [c for b in rd['blocks'] for l in b.get('lines', []) for sp in l['spans'] for c in sp['chars']]
            dots = [c for c in cs if c['c'] == '.']
            if dots:
                c = dots[-1]
                r = min(r, c['bbox'][0] + (c['bbox'][3] - c['bbox'][1]) * .36)
        except Exception:
            pass
        _NB[k] = r
    return _NB[k]


class Strip:
    """원본 띠 하나 → 배치 블록"""
    def __init__(self, e, s, numbox=None, newno=None, gapbefore=0):
        d, u = src(e)
        self.e, self.p = e, s['p']
        self.clip = sclip(d, u, s)
        self.k = CW / self.clip.width
        self.h = self.clip.height * self.k
        self.numbox, self.newno = numbox, newno
        self.gap = gapbefore
        self.t = s.get('t', '')
        self.hl = s.get('hl')
        self.bridges = []
        self.chunks = None          # 발문 줄바꿈 다듬기(stemfix): 낱말 조각을 옮겨 그림
        self.link = s.get('link')
        self.fr = s.get('fr')
        self.caps = s.get('caps') or []    # 원본에서 띠 끝에 덧붙인 상자 윗선·아랫선 y
        self.vs = [[x, a, min(b, self.clip.y1), w, c] for x, a, b, w, c in (s.get('vs') or [])
                   if self.clip.x0 - .5 <= x <= self.clip.x1 + .5 and a < self.clip.y1]
        if s.get('hl') and self.vs:
            self.vs = self._clamp_vs(d, s)
        if self.vs:
            self.vs = self._real_vs(d)
        self.refs = s.get('refs') or []
        self.renum = {}
        self.sh = 0.0
        self.wx1 = numbox_right(d, self.p, numbox) if numbox else None

    def _clamp_vs(self, d, s):
        """글자 없는 가로선 띠: 세로선이 상자 가로선 너머로 삐져나오지 않게 가로선에서 끊는다"""
        hs = [h for h in hlines(d, self.p) if self.clip.y0 - .5 <= h[0] <= self.clip.y1 + .5]
        out = []
        for v in self.vs:
            x, a, b, w, col = v
            h = [y for y, x0, x1 in hs if x0 - 1.5 <= x <= x1 + 1.5]
            # 원본 세로선이 가로선 너머로 실제로 이어지면(표의 행 구분선) 자르지 않는다
            real = lambda y0, y1: any(abs(vx - x) < 1.0 and vy0 <= y0 and vy1 >= y1 for vx, vy0, vy1 in vlines(d, self.p))
            if h:
                if a <= self.clip.y0 + .8 and b > max(h) + .3 and not real(max(h) + .8, max(h) + 1.6):   # 상자 아랫선
                    b = max(h) + w / 2
                elif b >= self.clip.y1 - .8 and a < min(h) - .3 and not real(min(h) - 1.6, min(h) - .8):  # 상자 윗선
                    a = min(h) - w / 2
            out.append([x, a, b, w, col])
        return out

    def _real_vs(self, d):
        """세로 선분을 원본의 실제 세로선 범위로 줄인다(낱말 네모 상자의 옆선이 띠 위·아래끝까지 늘어나 상자 밖으로 삐져나오지 않게)"""
        vl = vlines(d, self.p)
        out = []
        for v in self.vs:
            x, a, b, w, col = v
            seg = [(y0, y1) for vx, y0, y1 in vl if abs(vx - x) < 1.0 and y1 > a + .3 and y0 < b - .3]
            if seg:
                ra, rb = min(y for y, _ in seg), max(y for _, y in seg)
                # 띠 안에서 닫히는 작은 상자(낱말 네모)만: 지문 상자 옆선(띠 끝에 닿아 앞뒤 띠로 이어짐)은 그대로
                if ra > self.clip.y0 + 1.0 and rb < self.clip.y1 - 1.0 and \
                        min(x - self.clip.x0, self.clip.x1 - x) > 6:    # 띠 양 끝 옆선(지문 상자)은 그대로
                    a, b = max(a, ra), min(b, rb)
            out.append([x, a, b, w, col])
        return out

    def xs(self, x):
        return [x + (sx - self.clip.x0) * self.k for sx in (self.fr or [])]

    def segs(self, end):
        """띠 위끝(end=0)·아래끝(end=1)까지 닿는 세로 선분: [(배치 x 오프셋, 굵기, 색)]"""
        out = []
        for sx, a, b, w, col in self.vs:
            if (end == 0 and a <= self.clip.y0 + .8) or (end == 1 and b >= self.clip.y1 - .8):
                out.append(((sx - self.clip.x0) * self.k, lw(w) * self.k, tuple(col) if len(col) == 3 else (col[0],) * 3))
        return out

    def draw(self, page, x, y):
        d, _ = src(self.e)
        r = fitz.Rect(x, y, x + self.clip.width * self.k, y + self.h)
        if self.chunks is not None:
            k = self.k
            groups = {}
            for p, rc, dest, dy, srcs in self.chunks:
                groups.setdefault(id(srcs), (srcs, []))[1].append((rc, dest, dy))
            for srcs, its in groups.values():
                sd, _ = src(srcs.e)
                td, tp = trimmed(sd, srcs.p, srcs.clip)
                items = []
                for rc, dest, dy in its:
                    X0 = x + (dest - self.clip.x0) * k
                    items.append((rc, fitz.Rect(X0, y + dy * k, X0 + rc.width * k, y + dy * k + rc.height * k), k))
                chunk_ops(page, td, tp, items)
            for x0, x1, yd, w in self.bridges:      # 줄이 바뀌어 한 줄에 모인 밑줄 사이 잇기(밑줄은 원본 굵기 그대로)
                page.draw_line((x + (x0 - self.clip.x0) * k, y + yd * k), (x + (x1 - self.clip.x0) * k, y + yd * k),
                               color=(0, 0, 0), width=w * k)
        else:
            td, tp = trimmed(d, self.p, self.clip)
            page.show_pdf_page(r, td, tp, clip=self.clip)
        # 세로 선분(상자 옆선·괄호선)은 다시 그린다: 원본에서 단 경계에 걸려 안 보이던 선도 살린다
        for sx, a, b, w, col in self.vs:
            if self.chunks is not None:
                # 발문 줄바꿈 다듬기로 옮긴 띠: 낱말 상자 옆선도 그 낱말 조각과 같이 옮긴다
                m = [dest - rc.x0 for p, rc, dest, dy, srcs in self.chunks if srcs is self and rc.x0 - .5 <= sx <= rc.x1 + .5]
                if not m:
                    continue
                sx = sx + m[0]
            X = x + (sx - self.clip.x0) * self.k
            page.draw_line((X, y + (a - self.clip.y0) * self.k), (X, y + (b - self.clip.y0) * self.k),
                           color=tuple(col) if len(col) == 3 else (col[0],) * 3, width=lw(w) * self.k)
        for n, a, b_, c_, d_ in self.refs:
            if n in self.renum:
                k = self.k
                rx0 = x + (a - self.clip.x0) * k; ry0 = y + (b_ - self.clip.y0) * k
                rx1 = x + (c_ - self.clip.x0) * k; ry1 = y + (d_ - self.clip.y0) * k
                page.draw_rect(fitz.Rect(rx0 - .3, ry0 - .2, rx1 + .3, ry1 + .2), color=None, fill=(1, 1, 1))
                fs = (ry1 - ry0)
                s = str(self.renum[n]); w = FONT['sqb'].text_length(s, fs * .95)
                text(page, rx1 - w, ry1 - fs * .16, s, 'sqb', fs * .95)
        if self.numbox:
            b = self.numbox; k = self.k
            bx0 = x + (b[0] - self.clip.x0) * k; by0 = y + (b[1] - self.clip.y0) * k
            bx1 = x + (b[2] - self.clip.x0) * k; by1 = y + (b[3] - self.clip.y0) * k
            wx1 = x + (self.wx1 - self.clip.x0) * k
            page.draw_rect(fitz.Rect(bx0 - .6, by0 - .4, wx1, by1 + .4), color=None, fill=(1, 1, 1))
            fs = (by1 - by0) * 1.0
            # 새 번호는 원본 번호의 끝('.')에 오른쪽을 맞춘다: 두 자리 → 한 자리로 바뀌어도 발문과 사이가 벌어지지 않게
            s = f'{self.newno}.'
            w = FONT['mjeb'].text_length(s, fs)
            nx = max(bx0, min(bx1, wx1 + .6) - w)
            text(page, nx, by1 - fs * .17, s, 'mjeb', fs)


HK = 1.1   # 해설 원본 확대 비율(원본 8.6pt → 약 9.5pt)


class HStrip(Strip):
    """해설 원본(3단) 띠"""
    def __init__(self, hd, e, s, numbox=None, newtxt=None, gapbefore=0, font='mjeb'):
        self.e, self.p = e, s['p']
        self.doc = hd
        self.clip = fitz.Rect(s['cx'][0], s['y0'], s['cx'][1], s['y1'])
        self.k = min(HK * 841 / hd[0].rect.width, CW / self.clip.width)
        self.h = (s['y1'] - s['y0']) * self.k
        self.numbox, self.newtxt, self.font = numbox, newtxt, font
        self.gap = gapbefore
        self.link = s.get('link'); self.fr = s.get('fr'); self.vs = []

    def draw(self, page, x, y):
        w = self.clip.width * self.k
        td, tp = trimmed(self.doc, self.p, self.clip)
        page.show_pdf_page(fitz.Rect(x, y, x + w, y + self.h), td, tp, clip=self.clip)
        if self.numbox:
            b = self.numbox; k = self.k
            bx0 = x + (b[0] - self.clip.x0) * k; by0 = y + (b[1] - self.clip.y0) * k
            bx1 = x + (b[2] - self.clip.x0) * k; by1 = y + (b[3] - self.clip.y0) * k
            page.draw_rect(fitz.Rect(bx0 - .6, by0 - .4, bx1 + .8, by1 + .4), color=None, fill=(1, 1, 1))
            fs = (by1 - by0) * .95
            text(page, bx0, by1 - fs * .2, self.newtxt, self.font, fs)


# 원본 해설에서 빠진 오답 풀이 보충(이재규T 자료 검토)
SUPP = {
    ('2021_09', 28): "③ ㉡(‘A는 A이다’)에 의거한 주장은 과거의 A를 기억하고 있어야 가능하다. 즉 ㉠이 있어야 ㉡에 의거한 주장이 성립하는 것이지, ㉡이 성립해야만 ㉠이 성립하는 것은 아니다.",
    ('2021_09', 30): "② ‘건강한 삶을 살아갈 수 없듯이’의 ‘살아가다’는 ‘삶을 꾸려 나가다’의 의미로 쓰였으므로 ‘영위(營爲)할’과 바꿔 쓸 수 있다.",
}


def wrap(s, w, f, size):
    out, cur = [], ''
    for tok in s.split(' '):
        t = (cur + ' ' + tok).strip()
        if FONT[f].text_length(t, size) <= w:
            cur = t
        else:
            out.append(cur); cur = tok
    out.append(cur)
    return out


def supp_block(s, fs):
    size = fs * .92; lh = size * 1.6
    lines = wrap(s, CW - 40, 'mj', size)
    h = lh * len(lines) + 8

    def fn(p, x, y):
        p.draw_rect(fitz.Rect(x, y + 2, x + CW, y + h - 1), color=None, fill=(.95, .95, .97))
        p.draw_line((x, y + 2), (x, y + h - 1), color=NAVY, width=1.6)
        text(p, x + 5, y + 4 + size * 1.05, '보충', 'sqb', size * .9, NAVY)
        for i, l in enumerate(lines):
            text(p, x + 30, y + 4 + size * 1.05 + i * lh, l, 'mj', size)
    return Gen(h, fn, 3)


HSRC = {}
HT = {}        # 해설 원본 → (글자 단위, 본문 왼·오른 끝, 본문 크기)


def patch_clip(g):
    """옮겨 붙일 원본 글리프 자리"""
    return fitz.Rect(g['x'] - .3, g['y'] - g['sz'] * 1.02, g['x'] + g['adv'] + .3, g['y'] + g['sz'] * .3)


def fig_clip(hd, s):
    """그림 띠: 원본 단 구분선은 빼고 자른다"""
    import ext_h
    dv = ext_h.dividers(hd[s['p']])
    x1 = s['cx'][1]
    if dv:
        for dx in dv[0]:
            if s['cx'][0] < dx < x1 + 1:
                x1 = min(x1, dx - 1.6)
    return fitz.Rect(s['cx'][0], s['y0'], x1, s['y1'])


def hsrc(e):
    if e not in HSRC:
        import copy
        from collections import Counter
        import htext
        h = json.load(open(f'{H0}/hunits/{e}.json'))
        hd = fitz.open(f'{ROOT}/해설원본/{e}.pdf')
        HSRC[e] = (hd, h)
        us = htext.unit_text(e, hd, copy.deepcopy(h))
        L, R = hset.col_stats(us)
        base = Counter(round(g['sz'], 1) for u in us for k, x in u['seq'] if k == 'line' for g in x['gs'] if g['c'] != ' ').most_common(1)[0][0]
        HT[e] = (us, L, R, base)
        clips = []
        for u in us:
            for k, x in u['seq']:
                if k == 'fig':
                    clips.append((x['p'], fig_clip(hd, x)))
                else:
                    for g in x['gs']:
                        if g['patch'] or (g['c'] != ' ' and hset.fontkey(g['c'], g['b']) is None):
                            clips.append((g['p'], patch_clip(g)))
        os.makedirs(f'{H0}/trim', exist_ok=True)
        prepare(f'{H0}/trim/h2_{e}.pdf', hd, clips)
    return HSRC[e]


class FigStrip(HStrip):
    """해설 속 그림(원본 띠 그대로)"""
    def __init__(self, hd, e, s, gapbefore=0):
        self.e, self.p, self.doc = e, s['p'], hd
        self.clip = fig_clip(hd, s)
        self.k = min(HK * 841 / hd[0].rect.width, (CW - 10) / self.clip.width)
        self.h = self.clip.height * self.k
        self.numbox = None; self.gap = gapbefore
        self.link = None; self.fr = None; self.vs = []


def patcher(e):
    hd = HSRC[e][0]

    def fn(page, x, by, at):
        g = at['patch']; c = patch_clip(g); sc = at['sz'] / g['sz']
        r = fitz.Rect(x + (c.x0 - g['x']) * sc, by + at.get('dy', 0) + (c.y0 - g['y']) * sc,
                      x + (c.x1 - g['x']) * sc, by + at.get('dy', 0) + (c.y1 - g['y']) * sc)
        td, tp = trimmed(hd, g['p'], c)
        k = (e, g['p'], tuple(c))
        if k not in PRAST:      # 다듬은 사본에서 글자가 지워졌으면(글꼴 상자가 큰 글꼴) 원본을 고해상도 그림으로
            ink = lambda pm: any(v < 200 for v in pm.samples)
            blank = not ink(td[tp].get_pixmap(dpi=300, clip=c, colorspace=fitz.csGRAY))
            PRAST[k] = hd[g['p']].get_pixmap(dpi=1200, clip=c, alpha=True) if blank and ink(hd[g['p']].get_pixmap(dpi=300, clip=c, colorspace=fitz.csGRAY)) else None
        if PRAST[k] is not None:
            page.insert_image(r, pixmap=PRAST[k])
        else:
            page.show_pdf_page(r, td, tp, clip=c)
    return fn


PRAST = {}


def line_blocks(rows, e, gap_first, color=(0, 0, 0)):
    pf = patcher(e)
    out = []
    for i, row in enumerate(rows):
        out.append(Gen(hset.LH, lambda p, x, y, row=row: hset.draw_row(p, x, y, row, color, pf), gap_first if i == 0 else 0))
    if out:
        out[0].para = True          # 문단 첫 줄(단보다 긴 해설은 문단 사이에서만 나눔)
    return out


BI = hset.FS * 1.0          # 본문 들여 놓기(머리 줄 기준)
PGAP = 1.6                  # 문단 사이


def hunit_blocks(e, kind, rng=None, no=None, num0=1):
    """해설: 세트(머리 + 문항별) 또는 단독 문항. 반환 [(kind, blocks)], 다음 번호, [(새 번호, 정답)]
    원본 띠를 옮기지 않고 글자를 뽑아 새로 조판한다(오답 번호마다 새 줄·내어쓰기, [오답풀이] 표시, 외톨이 글자 없애기)."""
    hd, h = hsrc(e)
    us, L, R, base = HT[e]
    fs = 8.6 * HK
    W = CW - BI
    out, ans = [], []
    n = num0
    TA = hset.text_atoms
    T = lambda gs: ''.join(g['c'] for g in gs)

    def item_atoms(a):
        """번호 뒤에 빈칸 하나를 두고, 내어쓰기 폭 = 번호 + 빈칸"""
        a = [x for x in a]
        k = 1
        while k < len(a) and a[k]['c'] in ', ①②③④⑤':      # '③, ④ …' 처럼 번호 둘
            k += 1
        head = [x for x in a[:k] if True]
        while head and head[-1]['c'] == ' ':
            head.pop()
        rest = a[k:]
        while rest and rest[0]['c'] == ' ':
            rest = rest[1:]
        sp = dict(TA(' ')[0], fix=True)
        hang = sum(x['w'] for x in head) + sp['w'] if k == 1 else hset.F['mj'].text_length('① ', hset.FS)
        return head + [sp] + rest, hang

    HANG = hset.F['mj'].text_length('① ', hset.FS)

    def qblocks(q, n):
        a = h['ans'][str(q['no'])]
        lab = Gen(fs * 1.45, lambda p, x, y, n=n, a=a: (
            p.draw_rect(fitz.Rect(x, y + .5, x + fs * 4.6, y + fs * 1.3), color=None, fill=NAVY, radius=.3),
            text(p, x + fs * 2.3, y + fs * 1.03, f'정답 {CIRC[a - 1]}', 'sqb', fs * .8, (1, 1, 1), 'c')), 0)
        bl = [lab]
        u = [x for x in us if x['kind'] == 'q' and x['no'] == q['no']][0]
        st = hset.structure(u, L, R)
        body = list(st['body'])
        # 정답 번호로 시작하는 첫 문단은 정답 해설
        if body and body[0][0] == 'item' and body[0][2] == a:
            body[0] = ('text', body[0][1], None)
        # 보충 오답 풀이(원본 누락분) → 번호 순서대로 끼움
        if (e, q['no']) in SUPP:
            sg = SUPP[(e, q['no'])]
            num = CIRC.index(sg[0]) + 1
            fake = [dict(c=c, b=False, patch=False, sz=base, p=0, x=0, y=0, adv=0) for c in sg]
            pos = next((i for i, x in enumerate(body) if x[0] == 'item' and x[2] > num), len(body))
            body.insert(pos, ('item', fake, num))
        # 머리: 새 번호 + [출제의도] …
        hg = st['head'] or []
        m = __import__('re').match(r'\s*\d{1,2}\s*\.\s*', T(hg))
        hg = hg[m.end():] if m else hg
        num = TA(f'{n}. ', 'mjb')
        hang = sum(x['w'] for x in num)
        rows = hset.set_lines(num + hset.atoms_of(hg, base, bold=True), CW, CW - hang, 0, hang)
        bl += line_blocks(rows, e, 0)
        labeled = False
        for kind_, part, num_ in body:
            if kind_ == 'fig':
                bl.append(FigStrip(hd, e, part, 2)); continue
            at = hset.atoms_of(part, base)
            if kind_ == 'text':
                rows = hset.set_lines(at, W, W, BI, BI)
                bl += line_blocks(rows, e, PGAP if len(bl) > 1 + 1 else 1.2)
            elif kind_ == 'item':
                if not labeled:
                    bl += line_blocks([[(x, BI + sum(y['w'] for y in TA('[오답풀이]', 'mjb')[:i])) for i, x in enumerate(TA('[오답풀이]', 'mjb'))]], e, 2.4)
                    bl[-1].ohead = True
                    labeled = True
                at, hg2 = item_atoms(at)
                rows = hset.set_lines(at, W, W - hg2, BI, BI + hg2)
                bl += line_blocks(rows, e, PGAP)
            else:   # cont: 앞 번호에 이어지는 문단
                rows = hset.set_lines(at, W - HANG, W - HANG, BI + HANG, BI + HANG)
                bl += line_blocks(rows, e, PGAP)
        ans.append((n, a))
        return bl

    def introblocks(it, new_a, new_b):
        u = [x for x in us if x is not None and x['kind'] == 'intro' and x.get('next') == it['next'] and x.get('set') == it.get('set')][0]
        bl = []
        ps = []
        for typ, gs, *_ in hset.paragraphs(u, L, R):
            # 작품 제목(「…」, 『…』)이 원본에서 줄이 끊겨 문단이 갈린 것은 잇는다
            if typ != 'fig' and ps and ps[-1][0] != 'fig':
                t0 = T(ps[-1][1])
                if t0.count('「') > t0.count('」') or t0.count('『') > t0.count('』'):
                    ps[-1] = (typ, ps[-1][1] + [dict(gs[0], c=' ', b=False, patch=False)] + gs)
                    continue
            ps.append((typ, gs))
        for k, (typ, gs) in enumerate(ps):
            if typ == 'fig':
                bl.append(FigStrip(hd, e, gs, 2)); continue
            t = T(gs)
            pre = []
            if k == 0:
                m = __import__('re').match(r'\s*\[\s*\d{1,2}\s*[^\d\]]{1,3}\s*\d{1,2}\s*\]\s*', t)
                if m:
                    gs = gs[m.end():]
                pre = TA(f'[{new_a}∼{new_b}] ', 'mjb')
            at = pre + hset.atoms_of(gs, base)
            x0 = 0 if (k == 0 or all(g['b'] for g in gs if g['c'] != ' ')) else BI
            rows = hset.set_lines(at, CW - x0, CW - x0, x0, x0)
            bl += line_blocks(rows, e, 0 if k == 0 else PGAP)
        return bl

    if kind == 'set':
        a, b = rng
        qs = [x for x in h['units'] if x['kind'] == 'q' and a <= x['no'] <= b]
        new_a, new_b = n, n + len(qs) - 1
        intro = [x for x in h['units'] if x['kind'] == 'intro' and x.get('next') == a]
        blk = []
        if intro and a >= 16:
            blk = introblocks(intro[-1], new_a, new_b)
            if blk:
                sp = Gen(3.5, lambda p, x, y: None, 0)
                sp.intro_end = True          # 출전·개관 끝(단보다 긴 해설만 여기서 나눔)
                blk.append(sp)
        for i, q in enumerate(qs):
            out.append(('q', (blk if i == 0 else []) + qblocks(q, n))); n += 1
    else:
        q = [x for x in h['units'] if x['kind'] == 'q' and x['no'] == no][0]
        out.append(('q', qblocks(q, n))); n += 1
    return out, n, ans


class Gen:
    """새로 쓰는 줄(세트 머리, 출처)"""
    link = None

    def __init__(self, h, fn, gap=0):
        self.h, self.fn, self.gap = h, fn, gap

    def draw(self, page, x, y):
        self.fn(page, x, y)


STEMFIX = []
REFLOW = []
DRAWN = []          # 점검용: 조각을 옮겨 그린 띠 자리


def fix_stem(d, sb):
    """발문(물음표가 있는 줄까지)에서 줄 끝에 갈라진 낱말을 잇는다(stemfix)"""
    import stemfix
    st = []
    for b in sb[:5]:
        if not isinstance(b, Strip) or b.refs or b.t.strip().startswith(('①', '<', '〈', '＜')):
            return
        # 세로선은 줄 안 낱말 상자의 옆선만 허용(상자째 옮김) — 상자·괄호선이 띠 가장자리에 있으면 손대지 않음
        if any(not (b.clip.x0 + 6 < v[0] < b.clip.x1 - 6) for v in b.vs):
            return
        st.append(b)
        if '?' in b.t or '？' in b.t:
            break
    else:
        return
    # 발문 바로 밑의 글자 없는 얇은 띠(‘않은’ 밑줄이 여기 걸림): 발문과 같이 옮긴다
    tail = None
    j = len(st)
    if j < len(sb) and isinstance(sb[j], Strip) and not sb[j].t.strip() and sb[j].h < 8 * sb[j].k \
            and sb[j].p == st[-1].p and abs(sb[j].clip.y0 - st[-1].clip.y1) < .6 and not sb[j].vs:
        tail = sb[j]
    if len(st) >= 2:
        k = stemfix.plan(d, st, True, tail)
        if k:
            STEMFIX.append((st[0].e, st[0].newno, k))


def unit_blocks(e, kind, rng=None, no=None, num0=1):
    """세트 또는 단독 문항 → [(블록 목록, 통째로 둘지)] 와 새 번호 매김"""
    d, u = src(e)
    us = u['units']
    out = []
    n = num0
    k = CW / (u['colL']['0'] - 3 and (us[0]['strips'][0]['mid'] - 1.2 - (u['colL']['0'] - 3)))
    fs = 11.2 * k * (d[0].rect.width / 841)   # 원본 본문 크기 환산
    tag = f"{EXNAME(e)}  {rng[0]}～{rng[1]}번" if kind == 'set' else f"{EXNAME(e)}  {no}번"

    def tagline(gap):
        return Gen(fs * 1.25, lambda p, x, y: text(p, x + CW, y + fs * .95, tag, 'sq', fs * .78, GRAY, 'r'), gap)

    def strips(unit, first_gap):
        bl = []
        ss = unit['strips']
        pc = lambda s: (s['p'], s['c'])
        # 원본 단 경계에서 상자를 닫던 가로선(글자 없는 얇은 띠)은 버린다 — 이어 붙이면 지문 가운데 선이 생김
        # (다음 단 첫 띠가 상자 틀을 이어받을 때만: 상자가 단 끝에서 실제로 닫히면 아랫선을 둔다)
        boxy = lambda t: bool(t.get('fr') or t.get('vs') or t.get('link'))
        keep = [s for i, s in enumerate(ss) if not (s.get('hl') and 0 < i < len(ss) - 1 and
                ((pc(ss[i + 1]) != pc(s) and boxy(ss[i + 1])) or (pc(ss[i - 1]) != pc(s) and boxy(ss[i - 1]))))]
        # 끝에 붙은 글자 없는 띠: 문항 뒤 = 다음 상자 윗선('확인 사항' 상자 등)·빈 자리 → 버림
        # 지문 뒤 = 상자 아랫선이면 둔다(옆선으로 이어진 것), 빈 자리만 버림
        while len(keep) > 1 and not keep[-1]['t'].strip() and not keep[-1].get('link') and \
                (unit['kind'] == 'q' or not keep[-1].get('hl')):
            keep.pop()
        unit = dict(unit, strips=keep)
        for i, s in enumerate(unit['strips']):
            g = first_gap if i == 0 else (min((s['y0'] - unit['strips'][i - 1]['y1']) * CW / 330, 12) if s.get('gap') is not None and s['c'] == unit['strips'][i - 1]['c'] and s['p'] == unit['strips'][i - 1]['p'] else 0)
            st = Strip(e, s, gapbefore=max(0, g))
            if i == 0:
                st.link = None
            bl.append(st)
        return bl

    if kind == 'set':
        a, b = rng
        head = [x for x in us if x['kind'] == 'sethead' and x['set'] == [a, b]][0]
        psg = [x for x in us if x['kind'] == 'passage' and x['set'] == [a, b]][0]
        qs = [x for x in us if x['kind'] == 'q' and a <= x['no'] <= b]
        new_a, new_b = n, n + len(qs) - 1
        rmap = {q['no']: n + i for i, q in enumerate(qs)}
        rest = head['text'].split(']', 1)[1].strip()
        hs = f'[{new_a}∼{new_b}] {rest}'
        blk = [tagline(0), Gen(fs * 1.55, lambda p, x, y: text(p, x, y + fs * 1.05, hs, 'mj', fs), 0)]
        pb = strips(psg, 2)
        REFLOW.append(reflow.reflow_blocks(d, pb, Strip))
        pb = [b for b in pb if not getattr(b, 'gone', False)]
        blk += pb
        out.append(('passage', blk))
        carry = None
        for q in qs:
            # 문항 끝에 붙은 '※ … N번과 M번의 물음에 답하시오'와 딸린 <보기>는 다음 문항 앞으로(그 문항과 같은 단에)
            ss = q['strips']
            k = next((i for i, x in enumerate(ss) if i > 0 and x['t'].lstrip().startswith('※') and
                      '물음에 답' in ''.join(y['t'] for y in ss[i:i + 3])), None)
            if k is not None and q is not qs[-1]:
                q, tail = dict(q, strips=ss[:k]), dict(q, strips=ss[k:])
            else:
                tail = None
            sb = strips(q, 0)
            sb[0] = Strip(e, q['strips'][0], q['numbox'], n); sb[0].link = None
            REFLOW.append(reflow.reflow_blocks(d, sb, Strip))
            align_cols(sb)
            if carry:
                sb[0].gap = 7
                sb = carry + sb
            carry = None
            if tail:
                carry = strips(tail, 0)
                REFLOW.append(reflow.reflow_blocks(d, carry, Strip))
            out.append(('q', sb)); n += 1
        for _, bl in out:
            for b in bl:
                if isinstance(b, Strip):
                    b.renum = rmap
    else:
        q = [x for x in us if x['kind'] == 'q' and x['no'] == no][0]
        sb = strips(q, 0)
        sb[0] = Strip(e, q['strips'][0], q['numbox'], n); sb[0].link = None
        REFLOW.append(reflow.reflow_blocks(d, sb, Strip))
        align_cols(sb)
        out.append(('q', [tagline(0)] + sb)); n += 1
    return out, n


class Layout:
    """단 채우기. dry=True면 그리지 않고 자리만 셈(배치 계획용).
    force: 이 단위 앞에서 단을 넘김 / extra: 이 단위 앞 간격을 더 띄움(단 아래 여백 고르기)"""
    def __init__(self, doc, dry=False):
        self.doc = doc
        self.dry = dry
        self.pages = []
        self.npage = 0
        self.last = None          # 이 단에서 바로 앞에 놓은 원본 띠(세로선 잇기용)
        self.force, self.extra = set(), {}
        self.uid = 0; self.log = []; self.rec = None
        self.off = 0              # 앞쪽(표지·차례) 쪽수: 쪽 번호에 포함

    def new_page(self, first=False, issue=None):
        self.npage += 1
        if self.dry:
            p = None
        else:
            p = self.doc.new_page(width=PW, height=PH)
            self.pages.append(p)
            header(p, len(self.doc) + self.off, first, issue)
        self.page, self.col, self.first = p, 0, first
        self.y = TOP1 if first else TOP
        self.top = self.y
        self.last = None
        return p

    def next_col(self):
        self.last = None
        if self.col == 0:
            self.col = 1; self.y = self.top
        else:
            self.new_page(False, self.issue)

    @property
    def x(self):
        return ML + self.col * (CW + GAP)

    def room(self):
        return BOT - self.y

    def at_top(self):
        return self.y <= self.top + .1

    def begin(self, kind, ugap):
        """단위 시작: 계획에 따라 단 넘김·간격 더하기 → 쓸 간격"""
        self.uid += 1
        self.rec = dict(uid=self.uid, kind=kind, ug=ugap, segs=[], g0=None)
        self.log.append(self.rec)
        if self.uid in self.force and not self.at_top():
            self.next_col()
        return ugap + self.extra.get(self.uid, 0)

    def put(self, b, gap):
        top = self.at_top()
        if not top:
            self.y += gap
        rulestrip = isinstance(b, Strip) and b.hl and not b.t.strip()
        if self.y + b.h > BOT + (b.h / 2 + 1.3 if rulestrip else 2.6) + (TAILOVER if getattr(self, 'tail_over', False) else 0):
            print('  !! 넘침', self.issue, self.npage, round(self.y + b.h - BOT, 1), 'pt')
        if self.rec is not None:
            ck = (self.npage, self.col)
            if not self.rec['segs'] or self.rec['segs'][-1][0] != ck:
                self.rec['segs'].append([ck, self.y, self.y + b.h, top])
                if len(self.rec['segs']) == 1:
                    self.rec['g0'] = None if top else gap
            else:
                self.rec['segs'][-1][2] = self.y + b.h
        if isinstance(b, Strip):
            b.sh = 0.0
            if b.vs and self.last is not None:
                # 앞 띠와 같은 상자(옆선이 이어지는 것)면 옆선 자리를 앞 띠에 맞춘다(원본 단이 바뀌면 0.4pt쯤 어긋남)
                pv, py = self.last
                bot = [d2 + pv.sh for d2, _, _ in pv.segs(1)]
                ds = [min(bot, key=lambda t: abs(t - dx)) - dx for dx, _, _ in b.segs(0) if bot]
                ds = [t for t in ds if abs(t) < 1.2]
                if ds:
                    b.sh = sum(ds) / len(ds)
        if not self.dry:
            b.draw(self.page, self.x + (b.sh if isinstance(b, Strip) else 0), self.y)
            # 앞 띠와 사이(원본에서 잘라 낸 빈칸·띄운 간격)에 상자 옆선을 잇는다
            if isinstance(b, Strip) and b.vs and self.last is not None:
                pv, py = self.last
                if self.y - py > .05:
                    for dx, w, col in b.segs(0):
                        if any(abs(dx + b.sh - dx2 - pv.sh) < 1.2 for dx2, _, _ in pv.segs(1)):
                            X = self.x + dx + b.sh
                            self.page.draw_line((X, py - .1), (X, self.y + .1), color=col, width=w)
        self.y += b.h
        self.last = (b, self.y) if isinstance(b, Strip) and not isinstance(b, HStrip) else None

    def line(self, *a, **k):
        if not self.dry:
            self.page.draw_line(*a, **k)

    def place_h(self, kind, blocks, ugap):
        """해설 배치(새로 조판한 줄 단위): 해설 하나(출전·개관이 붙은 것은 출전부터)는 나누지 않는다.
        이 단에 다 안 들어가면 통째로 다음 단으로. 단 하나보다 긴 것만 나누되 끝 줄 하나만 넘어가지 않게"""
        ugap = self.begin(kind, ugap)
        self.last = None
        self.tail_over = False
        hh = [b.h + (ugap if i == 0 else b.gap) for i, b in enumerate(blocks)]
        total = sum(hh)
        full = BOT - TOP
        k = next((j for j, b in enumerate(blocks) if getattr(b, 'intro_end', False)), None)
        lines = [b for b in blocks if isinstance(b, Gen) and abs(b.h - hset.LH) < .01]
        if full < total and (k is None or sum(hh[k + 1:]) > full) and lines and \
                (total - full + 1) / len(lines) <= hset.LH * .07:
            # 단보다 조금(줄 간격 7% 안쪽) 긴 해설: 줄 간격을 살짝 줄여 한 단에 넣는다
            d = (total - full + 1) / len(lines)
            for b in lines:
                b.h -= d
            hh = [b.h + (ugap if i == 0 else b.gap) for i, b in enumerate(blocks)]
            total = sum(hh)
        if total > full and k is not None and sum(hh[k + 1:]) <= full:
            # 출전·개관 + 해설이 단 하나보다 길면: 출전·개관은 이 단 끝(안 들어가면 다음 단), 해설은 통째로 다음 단
            if not self.at_top() and self.room() < sum(hh[:k + 1]):
                self.next_col()
            for j in range(k + 1):
                self.put(blocks[j], ugap if j == 0 else blocks[j].gap)
            self.next_col()
            self.rec['isplit'] = True
            for j in range(k + 1, len(blocks)):
                self.put(blocks[j], blocks[j].gap)
            return
        if total > full:
            # 단보다 긴 해설: 이 단 아래 여백에 [오답풀이] 앞까지(안 들어가면 그 앞 문단 끝까지) 넣고,
            # 나머지([오답풀이]부터 또는 다음 문단부터)는 다음 단 첫머리에서 시작한다
            jo = next((j for j, b in enumerate(blocks) if getattr(b, 'ohead', False)), len(blocks))
            cut = None
            for j in range(jo, 1, -1):
                if not (getattr(blocks[j], 'para', False) or getattr(blocks[j], 'ohead', False)) or j == len(blocks):
                    continue
                if isinstance(blocks[j - 1], Gen) and getattr(blocks[j - 1], 'ohead', False):
                    continue
                pre = sum(hh[:j]) - (ugap if self.at_top() else 0)
                if pre <= self.room() + .3 and sum(hh[j:]) - blocks[j].gap <= full:
                    cut = j; break
            if cut is None and not self.at_top():
                self.next_col()       # 이 단에 안 들어가면 다음 단 첫머리에서 다시 찾음
                for j in range(jo, 1, -1):
                    if j < len(blocks) and (getattr(blocks[j], 'para', False) or getattr(blocks[j], 'ohead', False)) and \
                            sum(hh[:j]) - ugap <= self.room() + .3 and sum(hh[j:]) - blocks[j].gap <= full:
                        cut = j; break
            if cut is not None:
                for j in range(cut):
                    self.put(blocks[j], ugap if j == 0 else blocks[j].gap)
                self.next_col()
                for j in range(cut, len(blocks)):
                    self.put(blocks[j], blocks[j].gap)
                self.rec['psplit'] = True
                return
        if not self.at_top() and self.room() < total:
            self.next_col()
        while self.room() < total <= full and self.top != TOP:     # 회 첫 쪽(머리 아래라 단이 짧음)에 안 들어가면 다음 쪽
            self.next_col()
        if total > self.room() + .5 and not self.dry:
            print('  * 단보다 긴 해설이라 나눔', self.issue, self.npage, round(total - self.room()), 'pt')
        i, n = 0, len(blocks)
        while i < n:
            b = blocks[i]
            g = ugap if i == 0 else b.gap
            if not self.at_top() and self.room() < b.h + g:
                self.next_col()
                continue
            if i + 2 == n and not self.at_top() and self.room() < b.h + g + blocks[i + 1].h + blocks[i + 1].gap and \
                    blocks[i + 1].h == hset.LH and b.h == hset.LH and i > 4:
                self.next_col()       # 끝 줄 하나만 다음 단으로 가지 않게
            self.put(b, g)
            i += 1

    def place_unit(self, kind, blocks, ugap):
        """kind: 'passage'(지문, 늘 단 첫머리에서 시작) / 'q'(문항, 단에 다 들어가면 통째로)"""
        ugap = self.begin(kind, ugap)
        self.last = None
        self.tail_over = False
        colh = BOT - self.top
        if kind == 'passage' and not self.at_top():
            self.next_col()
            colh = BOT - self.top
        total = sum(b.h + b.gap for b in blocks)
        whole = kind == 'q' and total <= BOT - TOP
        if whole:
            if not self.at_top() and self.room() < total + ugap:
                self.next_col()
            for t, b in enumerate(blocks):
                self.put(b, ugap if t == 0 else b.gap)
            return
        # 나눠야 하는 것(긴 지문·단보다 긴 문항): 띠를 차례로 채우고 단이 차면 다음 단으로 잇는다.
        # 지문 상자가 다음 단으로 이어지면 닫는 선·여는 선은 긋지 않는다(이어지는 느낌).
        # 단 끝에 새 묶음(상자·문단)의 첫 줄만 홀로 남지 않게 그 줄부터 다음 단으로.
        n = len(blocks)
        for t, b in enumerate(blocks):
            g = ugap if t == 0 else b.gap
            # 지문 끝 작품 제목 줄(- 작가, 「작품」 -)만 다음 단으로 넘어가지 않게: 제목과 닫는 선은 단 끝을 TAILOVER까지 넘겨도 둔다
            if kind == 'passage' and not self.at_top() and isinstance(b, Strip) and re.match(r'^\s*[-–—―]', b.t) and t > 0 and \
                    all(isinstance(x, Strip) and not x.t.strip() for x in blocks[t + 1:]):
                tail = b.h + sum(x.h for x in blocks[t + 1:])
                if self.room() < tail + g and self.room() >= tail + min(g, 1.0) - TAILOVER:
                    g = max(min(g, 1.0), min(g, self.room() - tail))
                    self.tail_over = True
                    self.put(b, g)
                    continue
            if self.tail_over:
                self.put(b, 0 if self.room() < b.h + g else g)
                continue
            if not self.at_top():
                # 상자를 닫는 끝 가로선 띠(선은 띠 가운데)는 앞 줄과 같은 단에 둔다(간격을 줄이고 띠 아래 여백은 단 끝을 살짝 넘겨서라도)
                rule_end = t == n - 1 and isinstance(b, Strip) and not b.t.strip() and getattr(b, 'hl', False)
                if rule_end and self.room() < b.h + g and self.room() >= b.h / 2 - 1.2:
                    g = max(0.0, min(g, self.room() - b.h))
                if self.room() < b.h + g and not (rule_end and self.room() >= b.h / 2 - 1.2):
                    self.next_col()
                elif t + 1 < n and blocks[t + 1].link and not b.link and \
                        self.room() < b.h + g + blocks[t + 1].h + blocks[t + 1].gap:
                    self.next_col()
            self.put(b, g)


def columns(log):
    """배치 기록 → 단 순서, 단마다 [항목]: 항목 = 단위 하나가 그 단에 놓인 부분"""
    cols = {}
    for rec in log:
        for i, (ck, y0, y1, top) in enumerate(rec['segs']):
            cols.setdefault(ck, []).append(dict(rec=rec, y0=y0, y1=y1, top=top, start=i == 0, end=i == len(rec['segs']) - 1))
    return sorted(cols), cols


def rebalance(log, top_of):
    """빽빽한 단 바로 뒤 단이 많이 비면 앞 단 끝 문항을 뒤 단으로 옮긴다 → 옮길 첫 문항 uid 목록"""
    order, cols = columns(log)
    if order:                                  # 빈 단(회 마지막 쪽 오른쪽 단, 해설 첫 쪽 오른쪽 단 등)도 후보
        order = [(p, c) for p in range(order[0][0], order[-1][0] + 1) for c in (0, 1)]
        for ck in order:
            cols.setdefault(ck, [])
    mv = []
    for A, B in zip(order, order[1:]):
        if A[0] == 1 and MODE == 'q':         # 문제지 회 첫 쪽(문법)은 정해진 배치
            continue
        ea, eb = cols[A], cols[B]
        if not ea or not ea[-1]['end'] or (eb and (not eb[-1]['end'] or not eb[0]['start'] or eb[0]['rec']['kind'] != 'q')):
            continue
        T = []
        for en in reversed(ea[1:]):
            if en['start'] and en['end'] and en['rec']['kind'] == 'q':
                T.insert(0, en)
            else:
                break
        if not T:
            continue
        tb = top_of(B)
        usedB = (eb[-1]['y1'] - tb) if eb else 0
        freeA = BOT - ea[-1]['y1']; freeB = BOT - tb - usedB
        if freeB - freeA < 80:
            continue
        best = None
        for k in range(1, len(T) + 1):
            m = T[-k:]
            hm = m[-1]['y1'] - m[0]['y0']
            newB = hm + ((eb[0]['rec']['ug'] + usedB) if eb else 0)
            if tb + newB > BOT - 2:
                break
            prevA = ea[ea.index(m[0]) - 1]['y1']
            sc = abs((BOT - prevA) - (BOT - tb - newB))
            if best is None or sc < best[0]:
                best = (sc, m[0]['rec']['uid'])
        if best and best[0] < abs(freeA - freeB) - 30:
            mv.append(best[1])
    return mv


def spread(log, top_of, mode):
    """단 아래 여백이 남으면 단위 사이 간격을 넓혀 '사이 간격 = 남은 여백'이 되게 → {uid: 더할 간격}"""
    order, cols = columns(log)
    ex = {}
    for ck in order:
        es = cols[ck]
        if not es or not es[-1]['end']:
            continue
        exp = [en for en in es if en['start'] and not en['top'] and en['rec']['g0'] is not None]
        if not exp:
            continue
        free = BOT - es[-1]['y1'] - 1.0
        if free <= 1:
            continue
        gs = [en['rec']['g0'] for en in exp]
        G = (sum(gs) + free) / (len(gs) + 1)
        for _ in range(5):          # 이미 G보다 큰 간격은 그대로
            keep = [g for g in gs if g > G]
            G = (sum(g for g in gs if g <= G) + free) / (len(gs) - len(keep) + 1)
        if mode == 'a':
            G = min(G, HGAPMAX)      # 해설지: 사이 간격은 너무 벌리지 않는다(남는 여백은 단 아래에)
        for en, g in zip(exp, gs):
            if G > g:
                ex[en['rec']['uid']] = ex.get(en['rec']['uid'], 0) + G - g
    return ex


HGAPMAX = 60          # 해설지 단위 사이 최대 간격(pt): 빠른 정답 표 아래 ≈ 빨간 선 자리


MODE = 'q'


def short(x):
    if x['kind'] == 'q':
        return f"{x['exam'][2:4]}.{int(x['exam'][5:])}월 {x['no']}번"
    return f"{x['exam'][2:4]}.{int(x['exam'][5:])}월 {x['rng'][0]}～{x['rng'][1]}번"


def toc(front, issues):
    """차례: 회마다 문법·독서·문학 구성과 시작 쪽"""
    rows = []
    for it in issues:
        g = ' · '.join(x.get('cat') or '/'.join(dict.fromkeys(x['cats'])) for x in it['grammar'])
        rd = it['reading']
        fld = {'주제통합(과학+사회)': '주제 통합'}.get(rd['field'], rd['field'])
        lit = ' / '.join(x['works'][0].split(', ', 1)[1] + (' 외' if len(x['works']) > 1 else '') for x in it['lit'])
        rows.append((it['no'], g, f"{fld} – {rd['topic'].split('(')[0]}", lit, it['_start']))
    per = 48
    for k in range(0, len(rows), per):
        p = front.new_page(width=PW, height=PH)
        text(p, ML, 62, 'CONTENTS', 'sqeb', 22, NAVY, spacing=1.5)
        text(p, PW - ML, 62, '고2 교육청 기출 주간지' + (' · 정답 및 해설' if MODE == 'a' else ''), 'sqb', 10, NAVY, 'r')
        p.draw_line((ML, 72), (PW - ML, 72), color=NAVY, width=1.6)
        y = 92
        cols = [ML, ML + 40, ML + 128, ML + 300, PW - ML]
        for t, x in zip(['회', '문법', '독서', '문학', '쪽'], cols):
            text(p, x if t != '쪽' else x, y, t, 'sqb', 8.5, GRAY, 'r' if t == '쪽' else 'l')
        y += 6
        p.draw_line((ML, y), (PW - ML, y), color=(.6, .6, .65), width=.4)
        rh = (PH - 70 - y) / per
        for n, g, rd, lit, pg in rows[k:k + per]:
            y += rh
            text(p, cols[0], y - 4, f'제 {n}회', 'sqb', 8.4, NAVY)
            text(p, cols[1], y - 4, g, 'sq', 7.6)
            def fit(s, w, f, size):
                while FONT[f].text_length(s, size) > w and len(s) > 4:
                    s = s[:-2] + '…' if not s.endswith('…') else s[:-3] + '…'
                return s
            text(p, cols[2], y - 4, fit(rd, 166, 'sq', 7.6), 'sq', 7.6)
            text(p, cols[3], y - 4, fit(lit, 205, 'mj', 7.6), 'mj', 7.6)
            text(p, cols[4], y - 4, str(pg), 'sqb', 8.4, (0, 0, 0), 'r')
            p.draw_line((ML, y), (PW - ML, y), color=(.85, .85, .88), width=.3)


def quick_table(allans):
    """빠른 정답: 한 줄에 5문항씩 표"""
    rows = [allans[i:i + 5] for i in range(0, len(allans), 5)]
    rh, th = 15.0, 16.0
    h = th + rh * len(rows) + 4

    def fn(p, x, y):
        p.draw_rect(fitz.Rect(x, y, x + CW, y + th), color=None, fill=NAVY)
        text(p, x + 8, y + 11.3, '빠른 정답', 'sqb', 9, (1, 1, 1))
        cw = CW / 5
        for r, row in enumerate(rows):
            yy = y + th + r * rh
            for j, (n, a) in enumerate(row):
                xx = x + j * cw
                p.draw_rect(fitz.Rect(xx, yy, xx + cw * .42, yy + rh), color=(.55, .55, .6), fill=(.93, .94, .96), width=.4)
                p.draw_rect(fitz.Rect(xx + cw * .42, yy, xx + cw, yy + rh), color=(.55, .55, .6), width=.4)
                text(p, xx + cw * .21, yy + 10.6, str(n), 'sqb', 8.6, (0, 0, 0), 'c')
                text(p, xx + cw * .71, yy + 10.8, CIRC[a - 1], 'mj', 9.6, (0, 0, 0), 'c')
    return Gen(h, fn, 0)


def header(p, pno, first, issue, divider=True):
    if first:
        text(p, PW / 2, 44, f'고2 교육청 기출 주간지', 'sqb', 12.5, NAVY, 'c')
        text(p, PW / 2, 76, '국어 영역' if MODE == 'q' else '정답 및 해설', 'sqeb', 25, (0, 0, 0), 'c')
        # 회차 표시(남색 상자, 베이지 글씨)
        r = fitz.Rect(ML, 46, ML + 66, 76)
        p.draw_rect(r, color=None, fill=NAVY)
        text(p, r.x0 + 33, 59, 'WEEKLY', 'sqb', 6.5, BEIGE, 'c', 1.2)
        text(p, r.x0 + 33, 72.5, f'제 {issue}회', 'sqeb', 12, (1, 1, 1), 'c')
        bx = fitz.Rect(PW - ML - 50, 60, PW - ML, 77)
        p.draw_rect(bx, color=(0, 0, 0), width=1.1, radius=.18)
        text(p, bx.x0 + 25, 72.6, '이재규T', 'sqeb', 10.5, (0, 0, 0), 'c')
        text(p, PW - ML, 40, str(pno), 'mjeb', 22, (0, 0, 0), 'r')
        p.draw_line((ML, 88), (PW - ML, 88), color=(0, 0, 0), width=1.9)
    else:
        if pno % 2 == 0:
            text(p, ML, 44, str(pno), 'mjeb', 22, (0, 0, 0), 'l')
        else:
            text(p, PW - ML, 44, str(pno), 'mjeb', 22, (0, 0, 0), 'r')
        text(p, PW / 2, 41, 'RICH ACADEMY', 'sq', 12, NAVY, 'c', 2.2)
        bx = fitz.Rect(PW - ML - 50, 28, PW - ML, 44) if pno % 2 == 0 else fitz.Rect(ML, 28, ML + 50, 44)
        p.draw_rect(bx, color=(0, 0, 0), width=1.1, radius=.18)
        text(p, bx.x0 + 25, 40, '이재규T', 'sqeb', 10, (0, 0, 0), 'c')
        p.draw_line((ML, 51), (PW - ML, 51), color=(0, 0, 0), width=1.2)
    # 단 구분선
    if divider:
        top = (TOP1 if first else TOP) - 4
        p.draw_line((PW / 2, top), (PW / 2, BOT + 2), color=(0, 0, 0), width=.45)


def memo_page(doc, pno, issue):
    """메모 쪽(다음 회가 짝수 쪽에서 시작하도록 끼우는 쪽): 본문 자리 전체에 MEMO 글상자"""
    p = doc.new_page(width=PW, height=PH)
    header(p, pno, False, issue, divider=False)
    r = fitz.Rect(ML + 2, TOP + 10, PW - ML - 2, BOT - 6)
    p.draw_rect(r, color=NAVY, width=1.0, radius=.015)
    tab = fitz.Rect(r.x0 + 16, r.y0 - 9, r.x0 + 86, r.y0 + 9)
    p.draw_rect(tab, color=NAVY, fill=NAVY, radius=.5)
    text(p, tab.x0 + tab.width / 2, tab.y0 + 12.6, 'MEMO', 'sqeb', 10, (1, 1, 1), 'c', spacing=1.5)


def footer(doc, off=0):
    total = len(doc) + off
    for i, p in enumerate(doc):
        if p.number == 0 and getattr(doc, '_cover', False):
            continue
        bw, bh = 36.5, 16.0
        x0, y0 = PW / 2 - bw / 2, 806
        p.draw_rect(fitz.Rect(x0, y0, x0 + bw, y0 + bh), color=(0, 0, 0), width=.6)
        p.draw_line((x0, y0 + bh), (x0 + bw, y0), color=(0, 0, 0), width=.4)
        text(p, x0 + 3.2, y0 + 7.6, str(i + 1 + off), 'mj', 8.4)
        text(p, x0 + bw - 3.2, y0 + bh - 2.2, str(total), 'mj', 8.4, align='r')


def issue_ops(it):
    """회 하나의 배치 순서: [('u', 방식, kind, 블록, 간격) | ('col',) ]"""
    ops = []
    n = 1
    if MODE == 'a':
        allans = []; plan = []
        for sec in [it['grammar'], [it['reading']], it['lit']]:
            for x in sec:
                us, n, an = hunit_blocks(x['exam'], x['kind'], rng=x.get('rng'), no=x.get('no'), num0=n)
                allans += an; plan.append(us)
        ops.append(('u', 'h', 'q', [quick_table(allans)], 0))
        for us in plan:
            for j, (kind, bl) in enumerate(us):
                ops.append(('u', 'h', kind, bl, 16 if j == 0 else 11))
        return ops
    # 첫 쪽 = 문법만: 지문 있으면 왼쪽 단 지문·오른쪽 단 두 문항, 없으면 왼쪽 1번·오른쪽 2번
    gr = it['grammar']
    if gr[0]['kind'] == 'set':
        us, n = unit_blocks(gr[0]['exam'], 'set', rng=gr[0]['rng'], num0=n)
        parts = [[us[0]], us[1:]]
    else:
        parts = []
        for x in gr:
            us, n = unit_blocks(x['exam'], 'q', no=x['no'], num0=n)
            parts.append(us)
    for c, part in enumerate(parts):
        # 한 단에 다 안 들어가면(13회 오른쪽 단 등) 그 단만 조금 줄인다
        need = sum(sum(b.h + b.gap for b in bl) - bl[0].gap + (14 if j else 0) for j, (_, bl) in enumerate(part))
        if need > BOT - TOP1:
            fixed = 14 * (len(part) - 1)          # 문항 사이 띄움은 그대로
            sc = (BOT - TOP1 - 3 - fixed) / (need - fixed)
            print(f'  * {it["no"]}회 첫 쪽 {"오른" if c else "왼"}쪽 단 {sc:.0%}로 줄임')
            for _, bl in part:
                for b in bl:
                    b.h *= sc; b.gap *= sc
                    if isinstance(b, Strip):
                        b.k *= sc
        if c == 1:
            ops.append(('col',))
        for j, (kind, bl) in enumerate(part):
            ops.append(('u', 'q', kind, bl, 0 if j == 0 else 14))
    ops.append(('page',))
    for sec in [[it['reading']], it['lit']]:
        for x in sec:
            us, n = unit_blocks(x['exam'], 'set', rng=x['rng'], num0=n)
            for j, (kind, bl) in enumerate(us):
                ug = 16 if j == 0 else (14 if kind == 'q' and us[j - 1][0] == 'passage' else 13)
                ops.append(('u', 'q', kind, bl, ug))
    return ops


def run_ops(L, it, ops):
    L.issue = it['no']
    L.uid = 0; L.log = []
    L.new_page(True, it['no'])
    p0 = L.npage
    for op in ops:
        if op[0] == 'col':
            if L.col == 0:
                L.next_col()
            else:
                print('  !! 문법이 왼쪽 단을 넘침', it['no'])
        elif op[0] == 'page':
            if L.npage != p0:
                print('  !! 문법이 첫 쪽을 넘침', it['no'])
            L.new_page(False, it['no'])
        else:
            _, how, kind, bl, ug = op
            (L.place_h if how == 'h' else L.place_unit)(kind, bl, ug)
    L.rec = None
    return [(r['uid'], [sg[0] for sg in r['segs']]) for r in L.log]


def plan_issue(it, ops):
    """미리 놓아 보기 → 빽빽한 단 풀기(문제지) → 단 아래 여백만큼 사이 간격 넓히기"""
    top_of = lambda ck: TOP1 if ck[0] == 1 else TOP

    def dry(force):
        D = Layout(None, dry=True); D.force = set(force)
        run_ops(D, it, ops)
        return D, D.npage

    force = set()
    D, np0 = dry(force)
    for _ in range(6):
        mv = rebalance(D.log, top_of)
        mv = [m for m in mv if m not in force]
        ok = None
        for m in mv:                      # 하나씩 옮겨 보고, 쪽 수가 늘지 않는 것만 받아들인다
            D2, np2 = dry(force | {m})
            if np2 <= np0:
                ok = (m, D2); break
        if not ok:
            break
        force.add(ok[0]); D = ok[1]
    ex = spread(D.log, top_of, MODE)
    D2 = Layout(None, dry=True); D2.force = set(force); D2.extra = ex
    want = run_ops(D2, it, ops)
    return force, ex, want


def bad_xobjects(d):
    """쪽 Resources의 XObject 가운데 Form·Image가 아닌 것(깨진 참조) 수"""
    n = 0
    for pg in d:
        r = d.xref_get_key(pg.xref, 'Resources')
        xo = d.xref_get_key(int(r[1].split()[0]), 'XObject') if r[0] == 'xref' else d.xref_get_key(pg.xref, 'Resources/XObject')
        for m in re.finditer(r'/(\S+?) (\d+) 0 R', xo[1]):
            if d.xref_get_key(int(m.group(2)), 'Subtype')[1] not in ('/Form', '/Image'):
                n += 1
    return n


def build(issues, out, lo=1, hi=48):
    doc = fitz.open()
    L = Layout(doc)
    cv = fitz.open(os.environ['COVER']) if os.environ.get('COVER') else None
    sel = [it for it in issues if lo <= it['no'] <= hi]
    # 표지·차례도 쪽수에 넣고 1회는 그 다음 쪽부터. 문제지는 2회부터 늘 짝수 쪽에서 시작(남는 홀수 쪽은 메모 쪽)
    OFF = (len(cv) if cv else 0) + (len(sel) + 47) // 48
    L.off = OFF
    memos = 0
    for it in issues:
        if not lo <= it['no'] <= hi:
            continue
        if MODE == 'q' and len(doc) and (len(doc) + OFF + 1) % 2 == 1:
            memo_page(doc, len(doc) + OFF + 1, it['no'] - 1)
            L.npage += 1; memos += 1
        ops = issue_ops(it)
        force, ex, want = plan_issue(it, ops)
        L.force, L.extra = force, ex
        base = L.npage
        it['_start'] = len(doc) + 1 + OFF
        got = run_ops(L, it, ops)
        got = [(u, [(ck[0] - base, ck[1]) for ck in cs]) for u, cs in got]
        if got != want:
            print('  !! 계획과 다른 배치', it['no'])
        if force:
            print(f'  {it["no"]}회: 문항 {len(force)}곳 다음 단으로 옮김')
        if MODE == 'a':
            pp = [r['uid'] for r in L.log if r.get('psplit')]
            if pp:
                print(f'  * {it["no"]}회: 단보다 긴 해설을 문단 사이에서 나눔 {len(pp)}개')
            sp = [r['uid'] for r in L.log if len(r['segs']) > 1 and not r.get('isplit') and not r.get('psplit')]
            ip = [r['uid'] for r in L.log if r.get('isplit')]
            if sp:
                print(f'  !! {it["no"]}회: 단을 넘어 나뉜 해설 {len(sp)}개')
            if ip:
                print(f'  * {it["no"]}회: 출전·개관과 해설을 다른 단에 둠 {len(ip)}개')
        it['_pages'] = len(doc)
    if MODE == 'a' and hi == 48:
        memo_page(doc, len(doc) + OFF + 1, sel[-1]['no'])     # 해설지 맨 끝 = 메모 쪽(199쪽)
        memos += 1
    footer(doc, OFF)
    if memos:
        print('  메모 쪽', memos)
    if REFLOW:
        print('  낱말 단위로 다시 흘린 문단', sum(REFLOW), '/ 못 고친 문단', len(reflow.FAILS))
        if os.environ.get('RFDEBUG'):
            for f in reflow.FAILS:
                print('   ', f)
            if os.environ.get('RFDEBUG') == '4':
                for f in reflow.OKS:
                    print('    OK', f)
            for f in reflow.CSP:
                print('    자간', f)
    front = fitz.open()
    if cv:
        front.insert_pdf(cv)
    toc(front, sel)
    if len(front) != OFF:
        print('  !! 앞쪽 수가 다름', len(front), OFF)
    doc.insert_pdf(front, start_at=0)
    doc.subset_fonts()
    # MuPDF가 객체 번호를 다시 매기며(garbage≥2) XObject 참조를 엉뚱한 객체로 잇는 경우가 있어
    # 번호 그대로(garbage=1) 먼저 저장하고, 다시 매긴 판이 깨끗할 때만 그것으로 바꾼다
    doc.save(out, garbage=1, deflate=True)
    nb0 = bad_xobjects(fitz.open(out))
    d2 = fitz.open(out)
    d2.save(out + '.g3', garbage=3, deflate=True)
    d2.close()
    nb = bad_xobjects(fitz.open(out + '.g3'))
    if nb == 0:
        os.replace(out + '.g3', out)
    else:
        os.remove(out + '.g3')
        print('  * 번호 그대로 저장(다시 매기면 엉키는 참조 %d개)' % nb)
    if nb0:
        print('  !! 깨진 XObject 참조', nb0)
    print('ok', out, len(doc), 'pages', os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__':
    if os.environ.get('MODE') == 'a':
        MODE = 'a'
    iss = json.load(open(sys.argv[1]))
    a = sys.argv[3:5]
    build(iss, sys.argv[2], *(int(x) for x in a))
    if os.environ.get('DRAWNLOG'):
        json.dump(DRAWN, open(os.environ['DRAWNLOG'], 'w'))
