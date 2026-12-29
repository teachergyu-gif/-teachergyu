"""미니모의고사 해설 파트: 원본 월간지 해설(비문학·문학)은 해설 블록을 잘라 번호만 바꿔 붙이고,
문법 N제 해설은 같은 모양(나눔명조 10.1pt, 줄 간격 17.6pt, 내어쓰기)으로 새로 짬.
쪽 틀은 원본 해설 쪽(쪽 번호 · RICH ACADEMY · 이재규T 머리). 회마다 새 쪽에서 시작, 맨 앞에 전체 빠른 정답.
출력: out/a.pdf (+ out/a.pdf.json: 회별 쪽)"""
import os, json, re, sys, os
import numpy as np, pymupdf as fitz
M = '/tmp/claude-0/s/210105667323/scratchpad/mg/'
W, H = 771.0, 1116.84
COLX = [(40.0, 384.0), (388.0, 735.0)]      # 원본 해설 쪽 단(자를 때·놓을 때 같은 x)
TX = [(80.0, 375.0), (396.0, 691.0)]         # 글줄 왼쪽·오른쪽 끝
HANG = 15.7                                   # 내어쓰기
PITCH = 17.6; FS = 10.1
TOP, BOT = 132.0, 1032.0
GAP = 30.0
INK = (0x11 / 255,) * 3
NAVY = (0x29 / 255, 0x33 / 255, 0x4A / 255); BEIGE = (0xBD / 255, 0xA8 / 255, 0x95 / 255)
BEIGE_L = (0xF3 / 255, 0xEE / 255, 0xE9 / 255)
FD = '/usr/share/fonts/truetype/nanum/'
F_MJ = fitz.Font(fontfile=FD + 'NanumMyeongjo.ttf')
F_MJB = fitz.Font(fontfile=FD + 'NanumMyeongjoBold.ttf')
F_GT = fitz.Font(fontfile=FD + 'NanumGothic.ttf')
F_SQ = fitz.Font(fontfile=FD + 'NanumSquareB.ttf')
F_SQEB = fitz.Font(fontfile=FD + 'NanumSquareEB.ttf')
F_NUM = fitz.Font(fontfile='/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf')
# 한자: 나눔명조 옛한글(TrueType, 한자 포함, 본문 나눔명조와 같은 꼴). 마지막에 쓴 글자만 남기므로(subset_fonts) 가벼움
_CJK = '/usr/share/fonts/truetype/nanum/NanumMyeongjo-YetHangul.ttf'
F_CJK = fitz.Font(fontfile=_CJK) if os.path.exists(_CJK) else F_MJ
DOCS = {'B': fitz.open(M + 'in/bimun.pdf'), 'M': fitz.open(M + 'in/munhak.pdf'), 'G': fitz.open(M + 'in/grammar.pdf')}
RL = {'B': json.load(open(M + 'RB.json')), 'M': json.load(open(M + 'RM.json'))}
RANGE = {'B': (126, 268), 'M': (197, 407)}
EG = json.load(open(M + 'E_G.json'))
EX = json.load(open(M + 'ex.json'))
FIX = json.load(open(M + 'exfix.json')) if os.path.exists(M + 'exfix.json') else {}
CIRC = '①②③④⑤'

# ---------- 원본 해설 블록(비문학·문학) ----------
DPI = 144; SC = DPI / 72
_ink = {}
def rows(book, pg, x0, x1):
    k = (book, pg)
    if k not in _ink:
        pm = DOCS[book][pg - 1].get_pixmap(dpi=DPI, colorspace=fitz.csGRAY)
        _ink[k] = np.frombuffer(pm.samples, dtype=np.uint8).reshape(pm.height, pm.width) < 200
    return _ink[k][:, int(x0 * SC):int(x1 * SC)].any(axis=1)

HEAD = re.compile(r'^(\d+)\.\s*([①-⑤])\s*$')
def stream(book):
    p0, p1 = RANGE[book]
    S = []
    for pg in range(p0 + 1, p1 + 1):      # 첫 쪽(p0)은 빠른 정답 표 + 해설
        for l in sorted(RL[book][str(pg)]['lines'], key=lambda l: (l['col'], l['y0'])):
            if l['y0'] < 120 or l['y0'] > 1045: continue
            l = dict(l); l['pg'] = pg; S.append(l)
    # 첫 쪽: 빠른 정답 표 아래 해설만
    first = [dict(l, pg=p0) for l in sorted(RL[book][str(p0)]['lines'], key=lambda l: (l['col'], l['y0'])) if 120 <= l['y0'] <= 1045]
    return first + S

_units = {}
def units(book):
    if book in _units: return _units[book]
    S = stream(book)
    U = {}; cur = None
    for l in S:
        m = HEAD.match(l['t'])
        if m and abs(l['x0'] - TX[l['col']][0]) < 2 and 10.5 < l['sz'] < 11.5:
            cur = dict(no=int(m.group(1)), ans=m.group(2), lines=[l], head=l); U[cur['no']] = cur; continue
        if cur is not None and (l['pg'], l['col']) >= (cur['head']['pg'], cur['head']['col']):
            cur['lines'].append(l)
    # 조각(strip)
    occ = {}
    for u in U.values():
        st = []
        for l in u['lines']:
            if st and st[-1]['pg'] == l['pg'] and st[-1]['col'] == l['col']:
                s = st[-1]; s['y0'] = min(s['y0'], l['y0']); s['y1'] = max(s['y1'], l['y1']); s['ls'].append(l)
            else:
                st.append(dict(pg=l['pg'], col=l['col'], y0=l['y0'], y1=l['y1'], ls=[l]))
        u['strips'] = st
        for s in st: occ.setdefault((s['pg'], s['col']), []).append((s['y0'], s['y1'], u['no']))
    for u in U.values():
        for s in u['strips']:
            x0, x1 = COLX[s['col']]
            r = rows(book, s['pg'], x0, x1)
            others = [o for o in occ[(s['pg'], s['col'])] if o[2] != u['no']]
            lim_dn = min([o[0] for o in others if o[0] >= s['y1'] - 1] + [1045.0])
            lim_up = max([o[1] for o in others if o[1] <= s['y0'] + 1] + [118.0])
            y = s['y1']
            while y + 0.5 < lim_dn - 2:
                yy = y + 0.5
                if r[int(yy * SC)]: y = yy; continue
                k = next((t for t in np.arange(yy, min(lim_dn - 2, yy + 8), 0.5) if r[int(t * SC)]), None)
                if k is None: break
                y = k
            y1 = y
            y = s['y0']
            while y - 0.5 > lim_up + 2:
                yy = y - 0.5
                if r[int(yy * SC)]: y = yy; continue
                k = next((t for t in np.arange(yy, max(lim_up + 2, yy - 8), -0.5) if r[int(t * SC)]), None)
                if k is None: break
                y = k
            s['y0'], s['y1'] = round(y - 2.5, 1), round(y1 + 2.5, 1)
            ri = rows(book, s['pg'], TX[s['col']][0] - 2, TX[s['col']][1] + 2)
            ls = sorted(s['ls'], key=lambda l: l['y0'])
            cuts = []
            for p, q in zip(ls, ls[1:]):
                if q['y0'] - p['y1'] < 1.5: continue
                c = (p['y1'] + q['y0']) / 2
                if not ri[int(c * SC)]: cuts.append(round(c, 1))
            s['cuts'] = cuts
    _units[book] = U
    return U

# ---------- 쪽 ----------
class Comp:
    def __init__(self, p0):
        self.out = fitz.open(); self.p0 = p0; self.page = None; self.col = 1; self.y = TOP
        self.meta = []; self.fixlog = []
        # 단 안 해설 사이 간격 늘이기: 1차로 짜서 단마다 (간격 수, 남는 높이)를 재고(colinfo),
        # 2차에서 간격마다 extra[(쪽, 단)]만큼 더 띄워 그림(배치 판단은 늘이기 전 y로 하므로 1차와 같음)
        self.dy = 0.0; self.ngap = 0; self.gsum = 0.0; self.open = False; self.mark_last = False
        self.colinfo = {}; self.extra = {}; self.after_title = False
    def pno(self): return self.p0 + len(self.out)
    def close_col(self):
        if not self.open: return
        self.colinfo[(self.pno(), self.col)] = dict(n=self.ngap, gsum=self.gsum, slack=BOT - self.y, last=self.mark_last)
        self.open = False; self.mark_last = False
    def start_col(self):
        self.dy = 0.0; self.ngap = 0; self.gsum = 0.0; self.open = True
    def gap(self, g):
        if self.after_title:      # 빠른 정답과 1번 해설 사이: 두 줄 정도로 고정(늘이지 않음)
            self.y += TITLE_GAP; self.after_title = False; return
        self.y += g; self.ngap += 1; self.gsum += g
        self.dy += self.extra.get((self.pno(), self.col), 0.0)
    def new_page(self):
        self.close_col()
        p = self.out.new_page(width=W, height=H)
        n = self.pno()
        src = DOCS['B']
        even = n % 2 == 0
        p.show_pdf_page(fitz.Rect(0, 0, W, 120), src, 127 if even else 126, clip=fitz.Rect(0, 0, W, 120))
        s = str(n); w = F_NUM.text_length(s, 31.1)
        tw = fitz.TextWriter(p.rect, color=(0.2, 0.2, 0.2))
        if even:
            p.draw_rect(fitz.Rect(76, 70, 140, 112.5), color=None, fill=(1, 1, 1)); tw.append((80.7, 103.03), s, font=F_NUM, fontsize=31.1)
        else:
            p.draw_rect(fitz.Rect(630, 70, 695, 112.5), color=None, fill=(1, 1, 1)); tw.append((690.4 - w, 103.03), s, font=F_NUM, fontsize=31.1)
        tw.write_text(p)
        # 머리 가로줄은 쪽 번호 가림 상자와 겹치지 않게, 쪽마다 같은 굵기로 다시 그림(원본 선과 같은 자리·색)
        p.draw_rect(fitz.Rect(76, 113.3, 695, 115.2), color=None, fill=(1, 1, 1))
        p.draw_rect(fitz.Rect(80.7, 113.9, 690.1, 114.6), color=None, fill=(0.4667,) * 3)
        if len(self.out) > 1:   # 단 구분선(원본 문학 해설 쪽과 같음), 빠른 정답 쪽 제외
            p.draw_line((385.5, 128), (385.5, 1034), color=(0.067,) * 3, width=0.8)
        self.page = p; self.col = 0; self.y = TOP; self.start_col()
    def next_col(self):
        if self.col == 0: self.close_col(); self.col = 1; self.y = TOP; self.start_col()
        else: self.new_page()
    def free(self): return BOT - self.y
    def place(self, book, pg, scol, ya, yb):
        x0, x1 = TX[scol][0] - 8, TX[scol][1] + 8; ox = TX[self.col][0] - 8
        y0 = self.y + self.dy
        r = fitz.Rect(ox, y0, ox + (x1 - x0), y0 + (yb - ya))
        self.page.show_pdf_page(r, DOCS[book], pg - 1, clip=fitz.Rect(x0, ya, x1, yb))
        tr = (lambda x, y, ox=ox, x0=x0, y0=y0, ya=ya: (ox + (x - x0), y0 + (y - ya)))
        self.y += yb - ya
        return tr

def relabel(C, tr, head, n, ans):
    """'4. ①' → 'n. ①' (원본과 같은 글꼴·위치)"""
    pre = head['pre']
    x0 = min(c[1][0] for c in pre); x1 = max(c[1][2] for c in pre)
    y0 = min(c[1][1] for c in pre); y1 = max(c[1][3] for c in pre); base = pre[0][4]
    a = tr(x0, y0); b = tr(x1, y1); bl = tr(x0, base)[1]
    C.page.draw_rect(fitz.Rect(a[0] - 0.5, a[1] - 0.3, b[0] + 0.5, b[1] + 0.3), color=None, fill=(1, 1, 1))
    write_head(C.page, a[0], bl, n, ans)

def write_head(page, x, bl, n, ans):
    tw = fitz.TextWriter(page.rect, color=INK)
    s = f'{n}. '
    tw.append((x, bl), s, font=F_MJ, fontsize=11.02)
    tw.append((x + F_MJ.text_length(s, 11.02), bl), ans, font=F_GT, fontsize=11.02)
    tw.write_text(page)

def _fnt(ch): return F_GT if ch in CIRC else glyph_font(ch, F_MJ)
def _w(t, sz): return sum(_fnt(ch).text_length(ch, sz) for ch in t)

def resolve_fix(book, u, fixes):
    """원본 해설 글줄 고치기: (old, new) → {줄 번호: 새 글줄}.
    고친 줄이 넘치거나 많이 모자라면 같은 문단·같은 단의 다음 줄들로 낱말을 넘겨 다시 나눔."""
    L = u['lines']; out = {}
    right = lambda l: TX[l['col']][1]
    def is_last(l): return l['x1'] < right(l) - 4
    for old, new in fixes:
        T = [out.get(i, l['t']) for i, l in enumerate(L)]
        hit = next((i for i, t in enumerate(T) if old in t), None)
        span = 1
        if hit is None:
            for i in range(len(T) - 1):
                if L[i]['pg'] == L[i + 1]['pg'] and L[i]['col'] == L[i + 1]['col'] and old in T[i] + ' ' + T[i + 1]:
                    hit, span = i, 2; break
        if hit is None: raise RuntimeError(f'fix not found {book} {old}')
        # 문단 끝(같은 단 안)까지
        end = hit
        while not is_last(L[end]) and end + 1 < len(L) and L[end + 1]['pg'] == L[hit]['pg'] and L[end + 1]['col'] == L[hit]['col'] \
                and abs(L[end + 1]['x0'] - L[hit]['x0'] - (15.7 if abs(L[hit]['x0'] - TX[L[hit]['col']][0]) < 1 else 0)) < 1.5:
            end += 1
        end = max(end, hit + span - 1)
        sz = L[hit]['sz']; sp = F_MJ.text_length(' ', sz)
        if span == 1:
            nt = T[hit].replace(old, new)
            ws_ = [w for w in nt.split(' ') if w]
            if _w(''.join(ws_), sz) + sp * 0.85 * (len(ws_) - 1) <= right(L[hit]) - L[hit]['x0']:
                out[hit] = nt; continue          # 한 줄 안에서 해결(넘치지 않음)
        idx = list(range(hit, end + 1))
        words = ' '.join(T[i] for i in idx).replace(old, new).split(' ')
        sz = L[hit]['sz']; sp = F_MJ.text_length(' ', sz)
        for fac in (1.0, 1.02, 1.04, 1.06, 1.08):    # 마지막 줄이 넘치면 앞줄들을 조금씩 좁혀 담음
            res = {}; k = 0
            for n_, i in enumerate(idx):
                avail = (right(L[i]) - L[i]['x0']) * fac
                if n_ == len(idx) - 1:
                    res[i] = ' '.join(words[k:]); break
                cur = []
                while k < len(words):
                    trial = cur + [words[k]]
                    if _w(''.join(trial), sz) + sp * 0.85 * (len(trial) - 1) <= avail or not cur:
                        cur = trial; k += 1
                    else: break
                res[i] = ' '.join(cur)
                # 남은 낱말이 원래 나머지 줄과 같으면 여기서 멈춤
                rest = ' '.join(words[k:])
                if rest == ' '.join(T[j] for j in idx[n_ + 1:]):
                    break
            li = max(res); lw = [w for w in res[li].split(' ') if w]
            if _w(''.join(lw), sz) + sp * (len(lw) - 1) <= right(L[li]) - L[li]['x0']: break
        ks = sorted(res)
        if len(ks) > 1 and not res[ks[-1]].strip():
            pw = res[ks[-2]].split(' '); res[ks[-2]] = ' '.join(pw[:-1]); res[ks[-1]] = pw[-1]
        out.update(res)
    return out

def retype(C, tr, l, text):
    """원본 글줄을 지우고 같은 글꼴(나눔명조 10.1)·기준선으로 다시 씀. 원래 양쪽 맞춤이던 줄은 맞춤"""
    right = TX[l['col']][1]
    x0 = l['x0']; base = l['pre'][0][4]; sz = l['sz']
    a = tr(x0, l['y0']); b = tr(max(l['x1'], right), l['y1']); bl = tr(x0, base)[1]
    C.page.draw_rect(fitz.Rect(a[0] - 0.6, a[1] - 0.8, b[0] + 0.8, b[1] + 0.8), color=None, fill=(1, 1, 1))
    just = l['x1'] >= right - 4
    ws = [w for w in text.split(' ') if w]
    wl = [_w(w, sz) for w in ws]
    sp = F_MJ.text_length(' ', sz)
    width = right - x0
    gap = (width - sum(wl)) / max(1, len(ws) - 1) if just else sp
    sx = 1.0
    if not just and sum(wl) + sp * (len(ws) - 1) > width: gap = sp * 0.85 - 1e-6
    if gap < sp * 0.85:
        gap = sp * 0.85
        sx = min(1.0, width / (sum(wl) + gap * (len(ws) - 1)))
    # 줄 나눔 규칙: 양쪽 맞춤 줄의 남는 폭은 낱말 사이와 글자 사이에 나눔(낱말 사이가 보통의 1.6배를 넘을 때 글자 사이를 최대 0.35pt 벌림)
    cs = 0.0
    inner = sum(len(w) - 1 for w in ws)
    if just and len(ws) > 1 and inner > 0 and gap > sp * 1.6:
        cs = min(0.35, (gap - sp * 1.6) * (len(ws) - 1) / inner)
        gap = (width - sum(wl) - cs * inner) / (len(ws) - 1)
    tw = fitz.TextWriter(C.page.rect, color=INK)
    cx = a[0]
    for w, ww in zip(ws, wl):
        for j, ch in enumerate(w):
            f = _fnt(ch); tw.append((cx, bl), ch, font=f, fontsize=sz); cx += f.text_length(ch, sz) + (cs if j < len(w) - 1 else 0)
        cx += gap
    if sx < 1: tw.write_text(C.page, morph=(fitz.Point(a[0], bl), fitz.Matrix(sx, 1)))
    else: tw.write_text(C.page)
    C.fixlog.append((C.pno(), l['t'], text, round(sx, 3), round(gap / sp, 2), round(cs, 2)))

def apply_fixes(C, tr, book, u, s, ya, yb):
    for i, t in u.get('fix', {}).items():
        l = u['lines'][i]
        if l['pg'] == s['pg'] and l['col'] == s['col'] and ya <= l['y0'] and l['y1'] <= yb:
            retype(C, tr, l, t)

def put_src(C, book, sq, n):
    u = units(book)[sq]
    if f'{book}{sq}' in FIX and 'fix' not in u:
        u['fix'] = resolve_fix(book, u, FIX[f'{book}{sq}'])
    first = True
    S = u['strips']
    total = sum(s['y1'] - s['y0'] for s in S)
    items = item_points(u)
    def hb(p, q):       # 위치 p(조각 번호, y)에서 q까지 높이
        if p[0] == q[0]: return q[1] - p[1]
        return S[p[0]]['y1'] - p[1] + sum(S[i]['y1'] - S[i]['y0'] for i in range(p[0] + 1, q[0])) + q[1] - S[q[0]]['y0']
    if C.y > TOP + 1:
        # 한 문항 해설은 한 단에: 남은 자리에 다 안 들어가면 통째로 다음 단.
        # 한 단보다 길면, 선지 해설 경계에서 한 번만 나뉘어 나머지가 다음 단에 다 들어가는 자리까지는 들어가야 이 단에서 시작
        if total <= BOT - TOP: need = total
        else:
            st = (0, S[0]['y0']); hs = [hb(st, q) for q in items if total - hb(st, q) <= BOT - TOP - 2]
            need = min(hs) if hs else max(60, total - (BOT - TOP) + 40)
        if C.free() < GAP + need: C.next_col()
        else: C.gap(GAP)
    def put(p, q):
        nonlocal first
        for si in range(p[0], q[0] + 1):
            s = S[si]; ya = p[1] if si == p[0] else s['y0']; yb = q[1] if si == q[0] else s['y1']
            if yb - ya < 0.5: continue
            tr = C.place(book, s['pg'], s['col'], ya, yb)
            apply_fixes(C, tr, book, u, s, ya, yb)
            if first: relabel(C, tr, u['head'], n, u['ans']); first = False
    pos = (0, S[0]['y0']); end = (len(S) - 1, S[-1]['y1'])
    while True:
        free = C.free()
        if hb(pos, end) <= free + 0.5:
            put(pos, end); break
        # 한 단에 다 안 들어가면: 선지 해설(①~⑤, [오답풀이])이 시작하는 자리에서만 나눔(그 선지 해설은 통째로 다음 단)
        cand = [q for q in items if q > pos and 20 < hb(pos, q) <= free + 0.5]
        kind = 'item'
        if not cand:
            kind = 'line'
            cand = [(si, c) for si in range(pos[0], len(S)) for c in S[si]['cuts'] if (si, c) > pos and 20 < hb(pos, (si, c)) <= free + 0.5]
            cand += [(si, S[si]['y0']) for si in range(pos[0] + 1, len(S)) if 20 < hb(pos, (si, S[si]['y0'])) <= free + 0.5]
        if not cand:
            if C.y > TOP + 1: C.next_col(); continue
            raise RuntimeError(f'cannot split {book}{sq}')
        c = max(cand)
        put(pos, c)
        print('SPLIT', kind, book, sq, n, C.pno()); C.next_col(); pos = c
    return u

ITEM_L = re.compile(r'^\s*(?:[①-⑤]|\[)')
def item_points(u):
    """해설 안에서 선지 해설이 시작하는 자리(조각 번호, y): ①~⑤ 또는 [오답풀이] 줄 바로 위.
    [오답풀이] 바로 다음 ①은 머리와 떨어지지 않게 [오답풀이] 위에서만."""
    pts = []; prev = None
    for si, s in enumerate(u['strips']):
        ls = sorted(s['ls'], key=lambda l: l['y0'])
        for k, q in enumerate(ls):
            hdr_prev = prev is not None and prev['t'].strip().startswith('[')
            if ITEM_L.match(q['t']) and not hdr_prev and not (si == 0 and k == 0):
                if k == 0:
                    pts.append((si, s['y0']))
                else:
                    mid = (ls[k - 1]['y1'] + q['y0']) / 2
                    cs = [c for c in s['cuts'] if abs(c - mid) < 2.6]
                    if cs: pts.append((si, min(cs, key=lambda c: abs(c - mid))))
            prev = q
    return sorted(set(pts))

# ---------- 문법 해설 새로 짜기 ----------
PUA = re.compile('[\ue000-\uf8ff]')
def pua_runs(r):
    """문법 N제 회 r 해설 쪽에서 PUA 옛한글이 든 낱말 조각: 글자열 → (쪽, 사각형, 기준선, 크기)"""
    out = {}
    d = DOCS['G']
    for p in (3 + 4 * (r - 1), 4 + 4 * (r - 1)):
        for b in d[p].get_text('rawdict')['blocks']:
            for l in b.get('lines', []):
                cs = [c for s in l['spans'] for c in s['chars']]
                szs = [s['size'] for s in l['spans'] for c in s['chars']]
                org = [s['origin'][1] for s in l['spans'] for c in s['chars']]
                i = 0
                while i < len(cs):
                    if PUA.match(cs[i]['c']):
                        a = i
                        while a > 0 and re.match('[가-힣ᄀ-ᇿㄱ-ㆎ\ue000-\uf8ff]', cs[a - 1]['c']): a -= 1
                        e = i
                        while e + 1 < len(cs) and re.match('[가-힣ᄀ-ᇿㄱ-ㆎ\ue000-\uf8ff]', cs[e + 1]['c']): e += 1
                        t = ''.join(c['c'] for c in cs[a:e + 1])
                        x0 = cs[a]['bbox'][0]; x1 = cs[e]['bbox'][2]
                        sz = szs[i]; bl = org[i]
                        out[t] = (p, (x0, bl - sz * 0.92, x1, bl + sz * 0.28), bl, sz)
                        i = e + 1
                    else: i += 1
    return out

def glyph_font(ch, base):
    if base.has_glyph(ord(ch)): return base
    for f in ((F_CJK, F_GT) if "\u3400" <= ch <= "\u9fff" or "\uf900" <= ch <= "\ufaff" else (F_GT, F_CJK)):
        if f.has_glyph(ord(ch)): return f
    return base

class Tok:
    __slots__ = ('kind', 't', 'w', 'run')
    def __init__(self, kind, t, w, run=None): self.kind, self.t, self.w, self.run = kind, t, w, run

def tw_len(t, base=None):
    w = 0
    for ch in t:
        f = glyph_font(ch, base or F_MJ)
        w += f.text_length(ch, FS)
    return w

def words(text, runs):
    """낱말(띄어쓰기 단위) 목록: 각 낱말은 조각 목록 [('t', 글자열) | ('img', run)]"""
    keys = sorted(runs, key=len, reverse=True)
    out = []
    for w in text.split(' '):
        if not w: continue
        parts = [('t', w)]
        for k in keys:
            np_ = []
            for kind, s in parts:
                if kind != 't' or k not in s: np_.append((kind, s)); continue
                bits = s.split(k)
                for j, bt in enumerate(bits):
                    if bt: np_.append(('t', bt))
                    if j < len(bits) - 1: np_.append(('img', k))
            parts = np_
        out.append(parts)
    return out

def part_w(kind, s, runs, first_font=None):
    if kind == 't': return tw_len(s)
    p, r, bl, sz = runs[s]
    return (r[2] - r[0]) * FS / sz

def split_word(word, room, runs):
    """낱말 앞쪽을 room 너비 안에서 글자 단위로 떼어 냄(두 글자 이상, 뒤도 두 글자 이상) → (앞, 뒤) 또는 (None, word)"""
    chars = []
    for k, s in word:
        if k == 't': chars += [('t', ch) for ch in s]
        else: chars.append((k, s))
    w = 0; cut = 0
    for i, (k, c) in enumerate(chars):
        w += part_w(k, c, runs)
        if w > room: break
        cut = i + 1
    # 반응식 덩어리는 '+' 또는 '→' 바로 뒤에서만 나눔(보통 낱말은 나누지 않음)
    while cut > 0 and not (chars[cut - 1][0] == 't' and chars[cut - 1][1] in '+→'): cut -= 1
    if cut < 2 or len(chars) - cut < 2: return None, word
    def pack(cs):
        out = []
        for k, c in cs:
            if k == 't' and out and out[-1][0] == 't': out[-1] = ('t', out[-1][1] + c)
            else: out.append((k, c))
        return out
    return pack(chars[:cut]), pack(chars[cut:])

def para_lines(text, runs, x0, x1, first_indent):
    """문단 → 줄(낱말 목록) 나누기. 줄 첫머리 x: 첫 줄 x0+first_indent? (여기서는 first_x, rest_x)"""
    ws = words(text, runs)
    sp = F_MJ.text_length(' ', FS)
    lines = []; cur = []; cw = 0
    def width_of(word): return sum(part_w(k, s, runs) for k, s in word)
    for word in ws:
        avail = (x1 - x0[0]) if not lines else (x1 - x0[1])
        ww = width_of(word)
        need = ww if not cur else cw + sp + ww
        if need <= avail + 0.01 or not cur:
            cur.append(word); cw = need
        else:
            # 이 줄이 양쪽 맞춤으로 너무 벌어지면(띄어쓰기 2.2칸 넘게) 다음 낱말(긴 인용 등)을 글자 단위로 나눠 채움
            slack = avail - cw
            gw = float('inf') if len(cur) == 1 else sp + slack / (len(cur) - 1)
            plain = ''.join(x for k_, x in word if k_ == 't')
            long_tok = any(c in plain for c in '+→‘’') or len(plain) >= 8      # 반응식·긴 인용 덩어리
            wide = gw > sp * 2.2 and any(c in plain for c in '+→')
            head, rest = split_word(word, avail - cw - sp, runs) if wide else (None, word)
            if head:
                cur.append(head); lines.append(cur); cur = [rest]; cw = width_of(rest)
            else:
                lines.append(cur); cur = [word]; cw = ww
    if cur: lines.append(cur)
    return lines

def draw_line(page, words_, x, y_bl, width, justify, runs, prefix_font=None):
    sp = F_MJ.text_length(' ', FS)
    ww = [sum(part_w(k, s, runs) for k, s in w) for w in words_]
    gap = sp
    if justify and len(words_) > 1:
        gap = (width - sum(ww)) / (len(words_) - 1)
        gap = min(gap, sp * 3.2)
    tw = fitz.TextWriter(page.rect, color=INK)
    cx = x
    for wi, w in enumerate(words_):
        for k, s in w:
            if k == 't':
                for ch in s:
                    f = glyph_font(ch, F_GT if ch in CIRC else F_MJ)
                    if ch in CIRC: f = F_GT
                    tw.append((cx, y_bl), ch, font=f, fontsize=FS)
                    cx += f.text_length(ch, FS)
            else:
                p, r, bl, sz = runs[s]
                k_ = FS / sz
                rr = fitz.Rect(cx, y_bl - (bl - r[1]) * k_, cx + (r[2] - r[0]) * k_, y_bl + (r[3] - bl) * k_)
                page.show_pdf_page(rr, DOCS['G'], p, clip=fitz.Rect(*r))
                cx = rr.x1
        cx += gap
    tw.write_text(page)

ITEM = re.compile(r'^(?:[①-⑤]|[ㄱ-ㅎ]\.)\s')
def g_paras(key, ans):
    e = EG[key]
    ps = list(e['text'])
    fix = FIX.get('G' + key)
    if fix:
        for a, b in fix: ps = [p.replace(a, b) for p in ps]
    out = []
    first = True
    for p in ps:
        if p == '[오답풀이]': out.append(('wr', p)); first = False; continue
        # 문단 안의 ㄱ.~ㄹ. 항목을 나눔
        bits = [b for b in re.split(r'(?<=[.다])\s*(?=[ㄱ-ㅎ]\.\s)', p) if b.strip()]
        if not first:   # 오답풀이에서 붙어 있는 ②~⑤ 항목을 나눔(원본에 번호 뒤 띄어쓰기가 없는 경우)
            bits = [x for b in bits for x in re.split(r'(?<=\.)\s*(?=[①-⑤])', b) if x.strip()]
            bits = [re.sub(r'^([①-⑤])(?=\S)', r'\1 ', b) for b in bits]
        for b in bits:
            if first:
                if not ITEM.match(b): b = f'{ans} {b}'
                else: out.append(('p', ans)); 
                first = False
            out.append(('p', b))
    return out

def g_height(paras, runs, col):
    x0, x1 = TX[col]
    h = 0
    for kind, t in paras:
        if kind == 'wr': h += PITCH; continue
        h += PITCH * len(para_lines(t, runs, (x0, x0 + HANG), x1, 0))
    return h

def put_g(C, key, n, ans, paras=None):
    if paras is None:
        r = int(key.split('-')[0])
        runs = pua_runs(r) if EG[key]['pua'] else {}
        paras = g_paras(key, ans)
    else: runs = {}
    # 문단 → 줄 목록
    L = []   # (kind, words, first_line_of_para, last_line_of_para)
    for kind, t in paras:
        if kind == 'wr': L.append(('wr', t, True, True)); continue
        x0, x1 = TX[0]
        if kind == 's':      # 선지 해설 안의 딸린 문단: 첫 줄도 내어쓴 자리에서
            ls = para_lines(t, runs, (x0 + HANG, x0 + HANG), x1, 0)
            for i, wl in enumerate(ls): L.append(('s', wl, False, i == len(ls) - 1))
            continue
        ls = para_lines(t, runs, (x0, x0 + HANG), x1, 0)
        if len(ls) == 1 and ls[0] and len(ls[0]) == 1 and ls[0][0] == [('t', t)] and t in CIRC:
            L.append(('ans', ls[0], True, True)); continue
        for i, wl in enumerate(ls): L.append(('p', wl, i == 0, i == len(ls) - 1))
    head_h = 21.3
    if C.y > TOP + 1:
        tot = 2.5 + head_h + PITCH * len(L)
        need = tot if tot <= BOT - TOP else head_h + PITCH * 2
        if C.free() < GAP + need: C.next_col()
        else: C.gap(GAP)
    # 머리
    y = C.y + 2.5
    write_head(C.page, TX[C.col][0], y + C.dy + 8.8, n, ans)
    C.y = y + head_h
    # 선지 해설(①~⑤, [오답풀이]) 시작 줄과 그 길이(줄 수): 한 단에 안 들어가면 통째로 다음 단
    def is_item(i):
        kind, wl, f, _ = L[i]
        if kind == 'wr': return True
        return f and kind in ('p', 'ans') and wl and wl[0] and wl[0][0][0] == 't' and wl[0][0][1][:1] in CIRC
    starts = [i for i in range(len(L)) if is_item(i) and not (i > 0 and L[i - 1][0] == 'wr')]
    ilen = {a: (b - a) for a, b in zip(starts, starts[1:] + [len(L)])}
    for i, (kind, wl, f, last) in enumerate(L):
        if i in ilen and i > 0 and C.free() < PITCH * ilen[i] and PITCH * ilen[i] <= BOT - TOP and C.y > TOP + 1:
            print('SPLIT G item', key, n, C.pno()); C.next_col()
        if C.free() < PITCH: print('SPLIT G', key, n, C.pno()); C.next_col()
        x0, x1 = TX[C.col]
        bl = C.y + C.dy + 8.0
        if kind == 'wr':
            tw = fitz.TextWriter(C.page.rect, color=INK); tw.append((x0, bl), wl, font=F_MJB, fontsize=FS); tw.write_text(C.page)
        else:
            lx = x0 if f else x0 + HANG
            draw_line(C.page, wl, lx, bl, x1 - lx, not last, runs)
        C.y += PITCH

# 원본 해설 그림 대신 글로 새로 짜는 해설(사용자 요청: 줄이 너무 벌어지지 않게): (회, 문항) → 문단 목록
# 원본 오류 고침: ④ [ⓐ의 과정]의 끼어든 조각 '아산화질소+산소 원자→일산화질소,' 뺌, 띄어쓰기('라디칼, 일산화염소', '재생되어 염소', '[ⓐ의 과정] 아산화질소는', '라디칼+산소원자')
RETYPE = {(14, 3): [
 ('p', '④ ⓐ에서는 일산화질소가 오존과 반응하여 이산화질소와 산소 분자가 생성되는 과정을 거친다. ⓑ에서는 염소 라디칼이 오존과 반응하여 산소 분자가 생성되는 과정을 거친다. ⓐ와 ⓑ는 모두 오존과의 반응을 통해 산소 분자가 생성되는 과정을 거친다.'),
 ('s', '[ⓐ의 과정] 아산화질소는 산소 원자와의 반응 등을 거쳐 일산화질소가 생성된다.'),
 ('s', '일산화질소+오존→이산화질소, 산소 분자, 이산화질소+산소 원자→일산화질소, 산소의 반응에서 일산화질소가 재생되어 다시 일산화질소+오존→이산화질소, 산소 분자, 이산화질소+산소 원자→일산화질소, 산소의 반응에서 일산화질소가 재생되어 위의 과정이 계속 반복되므로 오존층이 파괴되는 것이다.'),
 ('s', '[ⓑ의 과정] CFC(자외선 흡수)→염소 라디칼, 염소 라디칼+오존→산소 분자, 일산화염소 라디칼, 일산화염소 라디칼+산소원자→염소 라디칼의 반응에서 염소 라디칼이 재생되어 염소 라디칼+오존→산소 분자, 일산화염소 라디칼, 일산화염소 라디칼+산소원자→염소 라디칼의 반응에서 염소 라디칼이 재생되어 위의 과정이 계속 반복되므로 오존층이 파괴되는 것이다.'),
 ('wr', '[오답풀이]'),
 ('p', '① ⓐ에서 산소 원자와 이산화질소가 반응하여 일산화질소와 산소 분자를 만드는데, 여기서 일산화질소가 오존을 분해하는 촉매이다. ⓑ에서 산소 원자와 일산화염소 라디칼이 반응하여 염소 라디칼을 생성하는데, 여기서 염소 라디칼이 촉매이다.'),
 ('p', '② ⓐ에서는 아산화질소가 산소 원자와의 반응 등을 거쳐 일산화질소를 생성한 뒤, ‘일산화질소+오존→이산화질소, 산소 분자’, ‘이산화질소+산소 원자→일산화질소, 산소’의 반응이 일어난다. 일산화질소가 재생되어 ‘일산화질소+오존→이산화질소, 산소 분자’, ‘이산화질소+산소 원자→일산화질소, 산소’의 반응이 또 일어날 것이다. 그리고 일산화질소가 다시 재생이 되었으므로 ⓐ가 계속 반복될 것이다. ⓑ에서는 ‘CFC(자외선 흡수)→염소 라디칼’, ‘염소 라디칼+오존→산소 분자, 일산화염소 라디칼’, ‘일산화염소 라디칼+산소원자→염소 라디칼’의 반응이 일어난다. 염소 라디칼이 재생되어 ‘염소 라디칼+오존→산소 분자, 일산화염소 라디칼’, ‘일산화염소 라디칼+산소원자→염소 라디칼’의 반응이 다시 일어났으므로 ⓑ가 계속 반복될 것이다. ⓐ와 ⓑ 모두 오존과 반응하는 물질인 일산화질소, 염소 라디칼이 계속 재생됨으로써 반응이 반복된다.'),
 ('p', '③ 오존의 분해를 촉진하는 촉매가 관여하면 오존량이 감소할 수 있다. ⓐ에서는 촉매인 일산화질소가 재생되면서, ⓑ에서는 촉매인 염소 라디칼이 재생되면서 ⓐ, ⓑ가 계속 반복되어 오존량이 적정 수준에서 유지되는 것을 막는다.'),
 ('p', '⑤ ⓐ에서는 토양 미생물 활동 등으로 생성된 아산화질소의 일부가 성층권으로 이동한 뒤 성층권에 있는 산소 원자와 반응을 거쳐 일산화질소로 전환되고, 일산화질소는 오존과 반응하여 이산화질소와 산소 분자를 만들고, 이렇게 생성된 이산화질소는 다시 산소 원자와 반응하여 일산화질소를 생성한다. 여기에는 물질이 자외선을 흡수하는 과정이 없다. 이와 달리 ⓑ에서는 성층권으로 이동한 CFC가 파장이 짧고 강한 자외선을 흡수하여 CFC의 염소와 탄소 등의 결합이 끊어져 오존 분해를 촉진하는 염소 라디칼 촉매를 생성한다. 따라서 ⓑ는 ⓐ와 달리 성층권으로 이동한 물질이 자외선을 흡수함으로써 촉발되는 반응이다.'),
]}

# ---------- 회 머리 · 빠른 정답 ----------
FORCE_PAGE = {(10, 11)}     # (회, 문항): 이 해설은 다음 쪽에서 시작(사용자 요청)
def round_title(C, h):
    """회 해설 첫머리: 남색 띠 '제n회 정답 및 해설' + 그 회 빠른 정답(5칸 × 3줄)"""
    x0, x1 = COLX[C.col][0] + 40, COLX[C.col][1] - 9
    y = C.y
    C.page.draw_rect(fitz.Rect(x0, y, x1, y + 26), color=None, fill=NAVY)
    t = f'{h["no"]}회차 정답 및 해설'
    tw = fitz.TextWriter(C.page.rect, color=(1, 1, 1)); tw.append((x0 + 10, y + 18), t, font=F_SQEB, fontsize=13); tw.write_text(C.page)
    y += 32
    cw = (x1 - x0) / 5; rh = 18
    for i, it in enumerate(h['items']):
        r, c = divmod(i, 5)
        cx, cy = x0 + c * cw, y + r * rh
        C.page.draw_rect(fitz.Rect(cx, cy, cx + 22, cy + rh), color=BEIGE, fill=BEIGE_L, width=0.6)
        C.page.draw_rect(fitz.Rect(cx + 22, cy, cx + cw, cy + rh), color=BEIGE, fill=None, width=0.6)
        tw = fitz.TextWriter(C.page.rect, color=NAVY)
        s = str(it['no']); w = F_SQ.text_length(s, 9.5); tw.append((cx + 11 - w / 2, cy + 12.6), s, font=F_SQ, fontsize=9.5)
        tw.write_text(C.page)
        tw = fitz.TextWriter(C.page.rect, color=INK)
        w = F_GT.text_length(it['ans'], 11); tw.append((cx + 22 + (cw - 22 - w) / 2, cy + 13.2), it['ans'], font=F_GT, fontsize=11)
        tw.write_text(C.page)
    C.y = y + 3 * rh + 6

def quick_all(C, X):
    """전체 빠른 정답(회 × 1~15번) 한 쪽"""
    p = C.page
    x0, x1 = 60.0, 711.0
    y = TOP + 8
    p.draw_rect(fitz.Rect(x0, y, x1, y + 30), color=None, fill=NAVY)
    t = '빠른 정답'
    tw = fitz.TextWriter(p.rect, color=(1, 1, 1)); tw.append((x0 + 12, y + 21), t, font=F_SQEB, fontsize=15); tw.write_text(p)
    s = os.environ.get('MG_TITLE', '부산외고 2학년 1월 과제장 - 미니모의고사') + ' 1회차 ~ 15회차'
    tw = fitz.TextWriter(p.rect, color=BEIGE); w = F_SQ.text_length(s, 10.5); tw.append((x1 - 12 - w, y + 19.5), s, font=F_SQ, fontsize=10.5); tw.write_text(p)
    y += 44
    c0 = 66.0; cw = (x1 - x0 - c0) / 15; rh = 33.0
    # 머리 줄
    p.draw_rect(fitz.Rect(x0, y, x1, y + 24), color=BEIGE, fill=BEIGE_L, width=0.7)
    tw = fitz.TextWriter(p.rect, color=NAVY)
    for j in range(15):
        s = str(j + 1); w = F_SQ.text_length(s, 10.5); tw.append((x0 + c0 + j * cw + (cw - w) / 2, y + 16), s, font=F_SQ, fontsize=10.5)
    s = '회차'; w = F_SQ.text_length(s, 10.5); tw.append((x0 + (c0 - w) / 2, y + 16), s, font=F_SQ, fontsize=10.5)
    tw.write_text(p)
    # 구역 표시(비문학 1~4, 문학 5~12, 문법 13~15)
    y += 24
    for i, h in enumerate(X):
        cy = y + i * rh
        p.draw_rect(fitz.Rect(x0, cy, x1, cy + rh), color=BEIGE, fill=None, width=0.6)
        p.draw_rect(fitz.Rect(x0, cy, x0 + c0, cy + rh), color=BEIGE, fill=BEIGE_L, width=0.6)
        tw = fitz.TextWriter(p.rect, color=NAVY)
        s = f'{h["no"]}회차'; w = F_SQ.text_length(s, 10.5); tw.append((x0 + (c0 - w) / 2, cy + 21), s, font=F_SQ, fontsize=10.5)
        tw.write_text(p)
        tw = fitz.TextWriter(p.rect, color=INK)
        for it in h['items']:
            j = it['no'] - 1
            w = F_GT.text_length(it['ans'], 13); tw.append((x0 + c0 + j * cw + (cw - w) / 2, cy + 21.5), it['ans'], font=F_GT, fontsize=13)
        tw.write_text(p)
        if len(h['items']) < 15:
            for j in range(len(h['items']), 15):
                p.draw_line((x0 + c0 + j * cw + cw / 2 - 5, cy + rh / 2), (x0 + c0 + j * cw + cw / 2 + 5, cy + rh / 2), color=BEIGE, width=0.8)

LAST_CAP = 24.0
TITLE_GAP = 2.5 * PITCH      # 회 마지막 단은 간격을 너무 벌리지 않음
def extras(info):
    ex = {}
    for k, v in info.items():
        if not v['n']: continue
        e = max(0.0, (v['slack'] - v['gsum'] / v['n']) / (v['n'] + 1))
        if v['last']: e = min(e, LAST_CAP)
        ex[k] = e
    return ex

def build(p0, extra=None):
    X = EX
    C = Comp(p0); C.extra = extra or {}
    C.new_page(); quick_all(C, X)
    meta = []
    global GAP
    for h in X:
        # 회 해설 마지막 쪽에 몇 줄만 넘어가면 문항 사이 간격을 줄여 다시 짠다
        for gap in (30.0, 20.0, 14.0, 10.0):
            GAP = gap
            n0 = len(C.out); f0 = len(C.fixlog)
            C.mark_last = True       # 앞 회의 마지막 단
            C.new_page()
            start = C.pno()
            round_title(C, h)
            C.after_title = True
            for it in h['items']:
                src = it['src']
                if (h['no'], it['no']) in FORCE_PAGE and C.y > TOP + 1: C.after_title = False; C.new_page()
                if (h['no'], it['no']) in RETYPE:
                    put_g(C, None, it['no'], it['ans'], paras=RETYPE[(h['no'], it['no'])])
                elif src[0] in 'BM':
                    u = put_src(C, src[0], int(src[1:]), it['no'])
                    assert u['ans'] == it['ans'], (h['no'], it)
                else:
                    put_g(C, src[1:], it['no'], it['ans'])
            short = C.col == 0 and C.y < TOP + 150 and C.pno() > start
            if not short or gap == 10.0: break
            print('retry', h['no'], 'gap', gap, 'y', round(C.y))
            C.out.delete_pages(range(n0, len(C.out))); del C.fixlog[f0:]
            C.page = C.out[-1] if len(C.out) else None; C.open = False
        GAP = 30.0
        meta.append(dict(no=h['no'], pages=[start, C.pno()]))
    C.mark_last = True; C.close_col()
    if extra is None: return C, meta
    C.out.save(M + 'out/a.pdf', garbage=3, deflate=True)
    json.dump(C.fixlog, open(M + 'out/fixlog.json', 'w'), ensure_ascii=False, indent=0)
    for f in C.fixlog: print('FIX', f)
    json.dump(meta, open(M + 'out/a.pdf.json', 'w'))
    print('pages', len(C.out), meta[:3])

if __name__ == '__main__':
    p0 = int(sys.argv[1]) if len(sys.argv) > 1 else 116
    C1, _ = build(p0)                       # 1차: 단마다 남는 높이 재기
    build(p0, extras(C1.colinfo))           # 2차: 해설 사이 간격 = 단 아래 남는 여백(되도록)
