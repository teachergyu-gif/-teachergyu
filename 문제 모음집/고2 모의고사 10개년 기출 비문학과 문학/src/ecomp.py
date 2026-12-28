"""정답 및 해설 쪽 조판: ex.json(해설 글) → 2단, 문제 은행 해설 형식
N. ③ / ③ 정답 해설 / [오답풀이] / ① … (내어쓰기)"""
import pymupdf as fitz, json, sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frame
from renum import newno
from frame import *
G = frame.G
SZ = 11.0            # 해설 글자 크기(842 기준, 춘향전 문제 은행 7.76pt×1.415)
PITCH = 19.1         # 줄 간격
HSZ = 12.0           # 'N. ③' 크기
HPITCH = 24.0
IND = 16.0           # 선지 번호 뒤 내어쓰기
EGAP = 22.0          # 해설 사이 기본 간격
CAPE = 60.0          # 해설 사이에 더할 수 있는 최대
CAPLAST = 18.0       # 회차 마지막 단
TGAP = 2.5 * PITCH   # 빠른 정답표와 첫 해설 사이(고정)
LABEL_H = 33.0; LABEL_GAP = 14.0; ROWH = 22.0
EB_H = 28.4; EB_GAP = 6.0; ERH = 19.7
CIR = '①②③④⑤'
R = json.load(open(G + '/ex.json')); OCC = json.load(open(G + '/occ.json'))
_W = {}
def fk_of(ch, bold=False):
    f = font('myb' if bold else 'my')
    if f.has_glyph(ord(ch)): return 'myb' if bold else 'my'
    return 'serifbk' if bold else 'serif'
def cw(ch, size, bold=False):
    o = ord(ch)
    if o >= 0xF0000:
        k, pn, bb, sz, oy = OCC[o - 0xF0000]
        return (bb[2] - bb[0]) * size / sz
    key = (ch, size, bold)
    if key not in _W: _W[key] = font(fk_of(ch, bold)).text_length(ch, size)
    return _W[key]
def tw(s, size, bold=False): return sum(cw(c, size, bold) for c in s)
def wrap(text, width, size=SZ, bold=False, first_width=None):
    """어절 단위 줄 나눔 → [(어절 목록, 마지막 줄?)]"""
    words = [w for w in text.split(' ') if w]
    sp = cw(' ', size)
    lines = []; cur = []; cw_ = 0.0
    W = first_width or width
    for w in words:
        ww = tw(w, size, bold)
        if cur and cw_ + sp + ww > W:
            lines.append(cur); cur = []; cw_ = 0.0; W = width
        if not cur and ww > W:          # 한 어절이 줄보다 긴 경우(드묾): 글자 단위로
            part = ''
            for ch in w:
                if tw(part + ch, size, bold) > W and part:
                    lines.append([part]); part = ''; W = width
                part += ch
            cur = [part]; cw_ = tw(part, size, bold); continue
        cur.append(w); cw_ += (sp if len(cur) > 1 else 0) + ww
    if cur: lines.append(cur)
    return fill_gaps(lines, W if len(lines) == 1 else width, width, size, bold)
SUF = sorted(set('''으로써 으로서 에서는 에서도 에게서 에게는 이라는 이라고 이므로 으로는 으로 에서 에게 까지 부터 처럼 보다 라는 라고 이며 이고
하여 하고 하는 하며 하였다 했다 한다 하게 하지 하기 했으므로 하였으므로 하므로 된다 되어 되는 되고 되었다 되지 적인 적으로 들의 들이 들은 들을 들과
에는 에도 과의 와의 이다 였다 이었다 있다 없다 않는다 않다 않고 있고 없고 있는 없는 이라 라며 이나 이든 거나 지만 므로 면서 으며 도록 여서 아서 어서'''.split()), key=len, reverse=True)
HAN = re.compile(r'^[\u3131-\u318e\uac00-\ud7a3]+$')
def fill_gaps(lines, W0, width, size, bold):
    """글 간격이 너무 벌어지는 줄은 다음 어절을 어간·어미/조사 경계에서 나눠 채움"""
    sp = cw(' ', size)
    i = 0
    while i < len(lines) - 1:
        W = W0 if i == 0 else width
        ws = lines[i]
        nat = sum(tw(w, size, bold) for w in ws) + sp * (len(ws) - 1)
        if len(ws) > 1 and (W - nat) / (len(ws) - 1) > 0.42 * size:
            nxt = lines[i + 1][0]
            core = nxt.rstrip('.,’”)」』')
            tail = nxt[len(core):]
            done = False
            for sf in SUF:
                if core.endswith(sf) and len(core) - len(sf) >= 2:
                    pre = core[:-len(sf)]
                    if not HAN.match(pre.lstrip('‘“(「『<').rstrip('’”)」』')): continue
                    if nat + sp + tw(pre, size, bold) <= W:
                        lines[i] = ws + [pre]; lines[i + 1][0] = sf + tail
                        done = True
                    break
        i += 1
    return lines
class Line:
    def __init__(self, h, runs): self.h = h; self.runs = runs   # runs: [(dx, text, size, bold, base_off)]
def para_lines(text, sym=None, size=SZ, bold=False, indent=IND):
    """sym이 있으면 sym을 왼쪽에, 글은 indent부터(내어쓰기)"""
    x0 = indent if sym is not None else 0.0
    width = COLW - x0
    out = []
    ls = wrap(text, width, size, bold)
    sp = cw(' ', size)
    for i, ws in enumerate(ls):
        last = i == len(ls) - 1
        nat = sum(tw(w, size, bold) for w in ws) + sp * (len(ws) - 1)
        extra = 0.0
        if not last and len(ws) > 1: extra = (width - nat) / (len(ws) - 1)
        runs = []
        if i == 0 and sym is not None: runs.append((0.0, sym, size, bold))
        x = x0
        for w in ws:
            runs.append((x, w, size, bold)); x += tw(w, size, bold) + sp + extra
        out.append(Line(PITCH, runs))
    return out
def strip_sym(t):
    if t[:1] in CIR:
        return t[0], t[1:].lstrip()
    return None, t
def block(key, n):
    e = R[key]['ex'].get(str(n)); a = R[key]['ans'][str(n)]
    pieces = []
    nn = newno(key, n)                       # 회차마다 1번부터 새 번호
    head = [Line(HPITCH, [(0.0, f'{nn}. ', HSZ, True), (tw(f'{nn}. ', HSZ, True), a, HSZ, True)])]
    p0 = list(head)
    if e is None:
        p0 += para_lines('(해설 없음)'); return [p0]
    for i, t in enumerate(e['main']):
        s, t2 = strip_sym(t)
        if i == 0:
            if s == a: t = t2
            p0 += para_lines(t, sym=a)
        else:
            p0 += para_lines(t, sym='') if True else None
    pieces.append(p0)
    first = True
    for t in e['items']:
        s, t2 = strip_sym(t)
        ls = para_lines(t2, sym=s or '')
        if first:
            ls = [Line(PITCH, [(0.0, '[오답풀이]', SZ, True)])] + ls; first = False
        pieces.append(ls)
    return pieces
def hsum(ls): return sum(l.h for l in ls)
class Col:
    def __init__(self, top): self.top = top; self.y = top; self.items = []
class EBook:
    def __init__(self, out, first_no):
        self.out = out; self.first_no = first_no; self.pages = []
    def pno(self, i): return self.first_no + i
    def newpage(self, top=TOP):
        self.pages.append(dict(kind='e', cols=[Col(top), Col(top)], label=None, table=None)); self.ci = 0
    @property
    def col(self): return self.pages[-1]['cols'][self.ci]
    def flush(self, c, cap=CAPE):
        n = len(c.items)
        if n < 2 or c.y > BOT: return
        S = BOT - c.y
        e = max(0.0, min(cap, S / n))
        for i, it in enumerate(c.items): it['y'] += e * i
    def nextcol(self):
        self.flush(self.col)
        if self.ci == 0: self.ci = 1
        else: self.newpage()
    def round(self, key, title, nums):
        if self.pages: self.flush(self.col)
        A = R[key]['ans']
        rows = (len(nums) + 4) // 5                 # 미니모의고사 양식: 왼쪽 단에 띠 + 5칸 정답표, 오른쪽 단은 맨 위부터
        top = TOP + EB_H + EB_GAP + rows * ERH + TGAP
        self.newpage(top)
        self.pages[-1]['cols'][1] = Col(TOP)
        self.pages[-1]['label'] = title
        self.pages[-1]['table'] = [(newno(key, n), A[str(n)]) for n in nums]
        start = len(self.pages) - 1
        for n in nums:
            pieces = block(key, n)
            h = sum(hsum(p) for p in pieces)
            c = self.col
            g = EGAP if c.items else 0.0
            if c.y + g + h <= BOT:
                c.items.append(dict(y=c.y + g, lines=[l for p in pieces for l in p])); c.y += g + h; continue
            if h <= BOT - TOP:                       # 다음 단으로 통째로
                self.nextcol(); c = self.col
                c.items.append(dict(y=c.y, lines=[l for p in pieces for l in p])); c.y += h; continue
            # 단보다 긴 해설: 선지 경계에서만 나눔
            k = 0
            while k < len(pieces):
                c = self.col
                g = EGAP if c.items else 0.0
                take = []; hh = 0.0
                while k < len(pieces) and c.y + g + hh + hsum(pieces[k]) <= BOT:
                    take += pieces[k]; hh += hsum(pieces[k]); k += 1
                if not take:
                    if c.items: self.nextcol(); continue
                    take = pieces[k]; hh = hsum(take); k += 1    # 조각 하나가 단보다 큼(없어야 함)
                    print('!! 너무 긴 조각', key, n)
                c.items.append(dict(y=c.y + g, lines=take)); c.y += g + hh
                if k < len(pieces): self.nextcol()
        self.flush(self.col, CAPLAST)
        # 왼쪽 단 마지막 쪽에서 오른쪽 단이 비었으면 그대로 둠
        return start
    def render(self):
        out = self.out
        for P in self.pages:
            pg = out.new_page(width=PW, height=PH); P['page'] = pg.number
            if P['kind'] == 'memo': memo(pg); continue
            divider(pg, 141.8)
            if P['label']:
                L = P['label']
                eband(pg, LX, TOP, L['title'], L.get('sub', ''))
                etable5(pg, LX, TOP + EB_H + EB_GAP, P['table'])
            for ci, c in enumerate(P['cols']):
                X = (LX, RX)[ci]
                for it in c.items:
                    y = it['y']
                    for l in it['lines']:
                        base = y + l.h * 0.5 + 0.36 * max(r[2] for r in l.runs)
                        draw_runs(pg, X, base, l.runs)
                        y += l.h
def draw_runs(pg, X, base, runs):
    T = {}
    for dx, s, size, bold in runs:
        x = X + dx; buf = ''; bk = None; bx = x
        for ch in s:
            o = ord(ch)
            if o >= 0xF0000:
                if buf: T.setdefault(bk, []).append((bx, buf, size)); buf = ''
                k, pn, bb, sz, oy = OCC[o - 0xF0000]
                sc = size / sz
                put_glyph(pg, k, pn, bb, fitz.Rect(x, base - (oy - bb[1]) * sc, x + (bb[2] - bb[0]) * sc, base + (bb[3] - oy) * sc))
                x += (bb[2] - bb[0]) * sc; bx = x; bk = None; continue
            fk = fk_of(ch, bold)
            if fk != bk:
                if buf: T.setdefault(bk, []).append((bx, buf, size))
                buf = ''; bk = fk; bx = x
            buf += ch; x += cw(ch, size, bold)
        if buf: T.setdefault(bk, []).append((bx, buf, size))
    w = fitz.TextWriter(pg.rect, color=(0.0667,) * 3)
    for fk, L in T.items():
        f = font(fk)
        for x, s, size in L: w.append((x, base), s, font=f, fontsize=size)
    w.write_text(pg)
_GL = {}
def put_glyph(pg, key, pn, bb, dest):
    k = (key, pn, tuple(bb))
    if k not in _GL:
        d = fitz.open(G + f'/hs/{key}.pdf')
        _GL[k] = d[pn].get_pixmap(dpi=600, clip=fitz.Rect(bb), colorspace=fitz.csGRAY).tobytes('png')
    pg.insert_image(dest, stream=_GL[k])
def draw_table(pg, y, tab):
    x0 = LX; W = RX + COLW - LX; pw = W / 10; nw = 28.0
    gray = (0.533,) * 3
    for i, (n, a) in enumerate(tab):
        r, c = divmod(i, 10)
        x = x0 + c * pw; yy = y + r * ROWH
        rn = fitz.Rect(x, yy, x + nw, yy + ROWH); ra = fitz.Rect(x + nw, yy, x + pw, yy + ROWH)
        pg.draw_rect(rn, color=gray, fill=(0.933, 0.941, 0.957), width=0.6)
        pg.draw_rect(ra, color=gray, width=0.6)
        text(pg, rn.x0 + nw / 2, yy + 15.2, str(n), 'sansb', 10, (0.0667,) * 3, 'c')
        text(pg, ra.x0 + ra.width / 2, yy + 15.8, a, 'my', 12.5, (0.0667,) * 3, 'c')
def need_chars():
    s = set()
    for v in R.values():
        for e in v['ex'].values():
            for t in e['main'] + e['items']: s |= set(t)
    return {c for c in s if ord(c) < 0xF0000}
def nums_of(key):
    y = int(key[:4])
    return [n for n in range(1, 46) if (16 <= n <= 45 if y <= 2025 else (11 <= n <= 23 or 31 <= n <= 45))]
if __name__ == '__main__':
    frame.CHARS |= need_chars() | set('리치아카데미 | 고2 이재규T 전국연합학력평가정답및해설년월 0123456789')
    out = fitz.open()
    B = EBook(out, 1)
    for k in sys.argv[2:]:
        y, m = k.split('_')
        B.round(k, f'{y}년 {int(m)}월 고2 정답 및 해설', nums_of(k))
    B.render()
    for i, pg in enumerate(out):
        header(pg, B.pno(i), '리치아카데미 | 고2'); footer(pg, B.pno(i), 999, '고2 모의고사 10개년 기출 비문학과 문학 1권')
    out.subset_fonts()
    out.save(sys.argv[1], garbage=3, deflate=True)
    print('pages', len(out), os.path.getsize(sys.argv[1]) // 1024, 'KB')
