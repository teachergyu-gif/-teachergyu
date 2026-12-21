import statistics
"""매일 미니모의고사: 원본 월간지(비문학·문학)·문법 N제의 조각을 회별 2단 쪽에 배치(771×1117pt, 원본 월간지 판형)"""
import json, re, sys, os
import pymupdf as fitz
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import slim  # 잘라 붙일 때 바깥 내용 지우기(문제 쪽을 가볍게)
import stem  # 발문 둘째 줄 내어쓰기
M = '/tmp/claude-0/s/210105667323/scratchpad/mg/'
sys.path.insert(0, M); sys.path.insert(0, M + 'tools')
from sel import plan
W, H = 771.0, 1116.84
# 오른쪽 단은 원본 오른쪽 단과 같이 403.1에서 시작(왼쪽 단 원본 조각을 오른쪽에 놓아도, 그 반대여도 지문 상자 테두리 x가 같게)
OUTX = [(40.0, 384.0), (390.66, 734.66)]
SRCX = {'B': [(40.0, 384.0), (390.66, 734.66)], 'M': [(40.0, 384.0), (390.66, 734.66)]}
RIGHT = {'B': (367.92, 718.56), 'M': (367.92, 718.56)}     # 원본 단 글줄 오른쪽 끝
GX = [(44.0, 281.0), (287.0, 522.0)]; GS = 1.4
QNX = (52.4, 403.1)          # 문항 번호 왼쪽 끝(원본 월간지)
TOP1, TOP, BOT = 190.0, 96.0, 1041.0
HLINE_Y, DIV_X, DIV_Y1, LW = 85.08, 385.56, 1041.72, 0.96   # 원본 머리 가로줄·가운데 세로줄
LABEL_GAP = 16.0
FORCE_BREAK = {(2, 3)}   # (회, 문항): 이 문항 앞에서 다음 단으로(사용자 요청: 2회차 3번을 4번과 같은 단에)     # 회차 띠와 첫 지문 사이(한 줄 정도, 늘이지 않음)
GAP_Q, GAP_SET = 24.0, 30.0
FONT_NUM = fitz.Font(fontfile='/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf')
FONT_HD = fitz.Font(fontfile='/usr/share/fonts/truetype/nanum/NanumGothicExtraBold.ttf')
FONT_T = fitz.Font(fontfile='/usr/share/fonts/truetype/nanum/NanumMyeongjoBold.ttf')
FONT_R = fitz.Font(fontfile='/usr/share/fonts/truetype/nanum/NanumSquareB.ttf')
DOCS = {'B': fitz.open(M + 'in/bimun.pdf'), 'M': fitz.open(M + 'in/munhak.pdf'), 'G': fitz.open(M + 'in/grammar.pdf')}
for _p in DOCS['G']:     # 문법 문제의 빨간 글자(1-37 ㉤ 문장, 18-37 '불변어/가변어')를 검정으로
    for _x in _p.get_contents():
        _c = DOCS['G'].xref_stream(_x)
        if b'1 0 0 rg' in _c or b'1 0 0 RG' in _c:
            DOCS['G'].update_stream(_x, _c.replace(b'1 0 0 rg', b'0 0 0 rg').replace(b'1 0 0 RG', b'0 0 0 RG'))
import reflow     # 지문 어절 단위 다시 짜기
UNITS = json.load(open(M + 'units.json'))
GUNITS = json.load(open(M + 'gunits.json'))

TITLE = '국제고 2학년 1월 과제장 - 미니모의고사'
NAVY = (0x29 / 255, 0x33 / 255, 0x4A / 255); BEIGE = (0xBD / 255, 0xA8 / 255, 0x95 / 255)
BEIGE_L = (0xF3 / 255, 0xEE / 255, 0xE9 / 255)
FONT_SQEB = fitz.Font(fontfile='/usr/share/fonts/truetype/nanum/NanumSquareEB.ttf')
CAP, CAP_LAST = 70.0, 26.0     # 단 남는 공간을 문항 사이에 나눌 때 한 간격당 최대

class Composer:
    """그리기를 단마다 모아 두었다가 단을 닫을 때 남는 공간을 문항 사이 간격에 나눠 그린다"""
    def __init__(self):
        self.out = fitz.open(); self.page = None; self.col = 1; self.y = 0; self.top = TOP
        self.ops = []; self.seg = 0; self.nstretch = 0; self.last_cap = CAP
        self.after_label = False
    def flush(self, cap=CAP):
        if self.page is None: return
        slack = BOT - self.y
        e = min(cap, slack / self.nstretch) if self.nstretch and slack > 0 else 0.0
        for seg, fn in self.ops: fn(self.page, seg * e)
        self.ops = []; self.seg = 0; self.nstretch = 0
    def op(self, fn): self.ops.append((self.seg, fn))
    def gap(self, g):
        self.y += g; self.seg += 1; self.nstretch += 1
    def new_page(self, first=False, title=None, cap=CAP):
        self.flush(cap)
        p = self.out.new_page(width=W, height=H)
        n = len(self.out)
        src = DOCS['B']
        if first:
            p.show_pdf_page(fitz.Rect(0, 0, W, 186), src, 0, clip=fitz.Rect(0, 0, W, 186))
            p.draw_rect(fitz.Rect(300, 36, 470, 66), color=None, fill=(1, 1, 1))       # '비문학 월간지'
            p.draw_rect(fitz.Rect(690, 38, 730, 82), color=None, fill=(1, 1, 1))       # 쪽 번호
            tw = fitz.TextWriter(p.rect)
            w = FONT_T.text_length(title, 15.6); tw.append(((W - w) / 2, 58.5), title, font=FONT_T, fontsize=15.6)
            s = str(n); w = FONT_NUM.text_length(s, 27.6); tw.append((720 - w, 69.3), s, font=FONT_NUM, fontsize=27.6)
            tw.write_text(p)
            self.top = TOP1
            p.draw_line((DIV_X, 180), (DIV_X, DIV_Y1), color=(0, 0, 0), width=LW)
        else:
            even = n % 2 == 0
            sp = 1 if even else 2
            # 머리(쪽 번호·'국어 영역')만 원본에서 가져오고, 가로줄·세로줄은 모든 쪽에 같은 자리로 새로 그림
            p.show_pdf_page(fitz.Rect(0, 0, W, 84.2), src, sp, clip=fitz.Rect(0, 0, W, 84.2))
            tw = fitz.TextWriter(p.rect)
            s = str(n); w = FONT_NUM.text_length(s, 33)
            if even:
                p.draw_rect(fitz.Rect(40, 40, 120, 84.2), color=None, fill=(1, 1, 1)); tw.append((51.1, 76.5), s, font=FONT_NUM, fontsize=33)
            else:
                p.draw_rect(fitz.Rect(650, 40, 735, 84.2), color=None, fill=(1, 1, 1)); tw.append((720 - w, 76.5), s, font=FONT_NUM, fontsize=33)
            tw.write_text(p)
            self.top = TOP
            p.draw_line((52.44, HLINE_Y), (718.56, HLINE_Y), color=(0, 0, 0), width=LW)
            p.draw_line((DIV_X, HLINE_Y), (DIV_X, DIV_Y1), color=(0, 0, 0), width=LW)
        self.page = p; self.col = 0; self.y = self.top
    def next_col(self, cap=CAP):
        if self.col == 0:
            self.flush(cap); self.col = 1; self.y = self.top
        else: self.new_page(cap=cap)
    def free(self): return BOT - self.y
    def round_label(self, no, nq):
        """회 첫머리: 남색 'n회차' + 베이지 테 '제한 시간 25분 / 학습일 / 맞힌 개수'"""
        p = self.page; x0, x1 = 52.0, 380.0; y0 = self.y + 4; h = 32.0
        p.draw_rect(fitz.Rect(x0, y0, x1, y0 + h), color=BEIGE, fill=BEIGE_L, width=0.8)
        p.draw_rect(fitz.Rect(x0, y0, x0 + 92, y0 + h), color=None, fill=NAVY)
        tw = fitz.TextWriter(p.rect, color=(1, 1, 1))
        t = f'{no}회차'; w = FONT_SQEB.text_length(t, 17); tw.append((x0 + 46 - w / 2, y0 + 22.5), t, font=FONT_SQEB, fontsize=17)
        tw.write_text(p)
        tw = fitz.TextWriter(p.rect, color=NAVY)
        tw.append((x0 + 102, y0 + 20.5), '[25분]', font=FONT_SQEB, fontsize=11.5)
        t = f'학습일      월      일    맞힌 개수      / {nq}'
        w = FONT_R.text_length(t, 10); tw.append((x1 - 10 - w, y0 + 20.3), t, font=FONT_R, fontsize=10)
        tw.write_text(p)
        self.y = y0 + h; self.after_label = True
    def place(self, book, s, ya, yb, gs=GS, erase=(), hx=None):
        """원본 조각 (s: pg,col) 의 ya~yb 를 현재 단 y 위치에. 반환 tr은 (원본 x,y) → (출력 x, 기준 y)"""
        if book == 'G':
            sx0, sx1 = GX[s['col']]
            off = (47.8 - GX[0][0]) if s['col'] == 0 else (291.1 - GX[1][0])
            ox0 = QNX[self.col] - off * gs
            y0 = self.y; sc = gs
            r = fitz.Rect(ox0, y0, ox0 + (sx1 - sx0) * gs, y0 + (yb - ya) * gs)
        else:
            sx0, sx1 = SRCX[book][s['col']]
            ox0 = OUTX[self.col][0]; y0 = self.y; sc = 1.0
            r = fitz.Rect(ox0, y0, ox0 + (sx1 - sx0), y0 + (yb - ya))
        clip = fitz.Rect(sx0, ya, sx1, yb); doc = DOCS[book]; pg = s['pg'] - 1
        kp = True
        if hx:   # 발문 둘째 줄부터: 번호 왼쪽 끝 nx ~ 글줄 끝 R 을 오른쪽으로 dx 옮겨 nx+dx ~ (넘치면 R까지 가로로 줄임)
            nx, dx, fx, R = hx
            clip = fitz.Rect(nx - 1.5, ya, R + 1.5, yb)
            mx = lambda x: ox0 + (nx + dx + (x - nx) * fx - sx0) * sc
            r = fitz.Rect(mx(nx - 1.5), y0, mx(R + 1.5), y0 + (yb - ya) * sc); kp = False
        self.op(lambda page, dy, r=r, clip=clip, doc=doc, pg=pg, e=tuple(erase), kp=kp:
                page.show_pdf_page(r + (0, dy, 0, dy), doc, pg, clip=clip, erase=e, keep_proportion=kp))
        self.y = y0 + (yb - ya) * sc
        return (lambda x, y, ox0=ox0, sx0=sx0, y0=y0, sc=sc: (ox0 + (x - sx0) * sc, y0 + (y - ya) * sc))
    @staticmethod
    def num_erase(lab):
        """원본 문항 번호(숫자와 점) 글자만 지울 영역(원본 좌표): 글자 가운데끼리만 덮어 옆 글자(㉠ 등)·상자 선은 건드리지 않음"""
        pre = lab['pre']; k = 0
        while k < len(pre) and (pre[k][0].isdigit() or pre[k][0] in '. '): k += 1
        cs = [c for c in pre[:k] if c[0].strip()]
        x0 = min((c[1][0] + c[1][2]) / 2 for c in cs) - 1; x1 = max((c[1][0] + c[1][2]) / 2 for c in cs) + 0.5
        yc = sum((c[1][1] + c[1][3]) / 2 for c in cs) / len(cs)
        return [(x0, yc - 2, x1, yc + 2)]
    @staticmethod
    def head_erase(lab):
        cs = [c for c in lab['pre'] if c[0].strip()]
        x0 = min((c[1][0] + c[1][2]) / 2 for c in cs) - 1; x1 = 368.0 if lab['col'] == 0 else 719.0   # 그 줄 끝까지
        yc = sum((c[1][1] + c[1][3]) / 2 for c in cs) / len(cs)
        return [(x0, yc - 2, x1, yc + 2)]
    def relabel_q(self, tr, lab, n, scale, book=None, st=None):
        pre = lab['pre']; k = 0
        while k < len(pre) and (pre[k][0].isdigit() or pre[k][0] in '. '):
            k += 1
        while k and pre[k - 1][0] == ' ': k -= 1
        cs = pre[:k]
        nxt = pre[k][1][0] if k < len(pre) else None
        x0 = min(c[1][0] for c in cs); x1 = max(c[1][2] for c in cs)
        y0 = min(c[1][1] for c in cs); y1 = max(c[1][3] for c in cs)
        base = cs[0][4]
        a = tr(x0, y0); b = tr(x1, y1); bl = tr(x0, base)[1]
        # 새 번호: 발문 첫 글자 앞에 띄어쓰기 한 칸 정도만 두고 오른쪽 맞춤(원본 번호 크기)
        szs = sorted(c[2] for c in cs if c[0].isdigit()) or [11.87]
        fs = szs[len(szs) // 2] * scale
        tx = min((c[1][0] for c in pre[k:] if c[0].strip()), default=x1 + 5)
        right = tr(tx, 0)[0] - 0.34 * fs
        if st is not None:   # 발문 첫머리가 네모 상자면 상자 왼쪽 선과 띄움
            import frames
            vs = [r.x0 for r, wd, t in frames.drawings(DOCS[book], st['pg']) if (r.width < 1.5 or t == 's') and 4 < r.height < 40
                  and r.y0 < y1 and r.y1 > y0 and x0 + 3 < r.x0 < tx + 1]
            if vs: right = min(right, tr(min(vs), 0)[0] - 3.0)
        s = f'{n}.'
        w = FONT_NUM.text_length(s, fs)
        def fn(page, dy):
            tw = fitz.TextWriter(page.rect); tw.append((right - w, bl + dy), s, font=FONT_NUM, fontsize=fs); tw.write_text(page)
        self.op(fn)
    def relabel_head(self, tr, lab, a, b, y0, y1):
        pre = lab['pre']
        base = pre[0][4]
        p0 = tr(52.0 if lab['col'] == 0 else 402.7, y0); p1 = tr(380 if lab['col'] == 0 else 731, y1)
        bl = tr(0, base)[1]
        t = f'[{a}～{b}] 다음 글을 읽고 물음에 답하시오.'
        def fn(page, dy):
            tw = fitz.TextWriter(page.rect); tw.append((p0[0] + 0.4, bl + dy), t, font=FONT_HD, fontsize=11.5); tw.write_text(page)
        self.op(fn)

def put_unit(C, book, u, n=None, head=None, gap=GAP_Q, gs=GS, key=None, last=False):
    scale = gs if book == 'G' else 1.0
    strips = u['strips']
    total = sum(s['y1'] - s['y0'] for s in strips) * scale
    if last and C.col == 0 and C.y > C.top + 1:
        C.next_col(cap=CAP_LAST)   # 회 마지막 쪽이 왼쪽 단만 쓰게 되면 마지막 문항은 오른쪽 단으로
    elif C.after_label:          # 회차 띠 바로 다음: 한 줄 정도만 띄움
        C.y += LABEL_GAP; C.after_label = False
    elif C.y > C.top + 1:
        if u['kind'] == 'passage' or C.free() < gap + total:
            C.next_col()       # 지문은 언제나 단 맨 위에서 시작
        else:
            C.gap(gap)
    if u['kind'] != 'passage':
        hg = stem.hang(book, u) if n is not None else None
        for si, s in enumerate(strips):
            h = (s['y1'] - s['y0']) * scale
            if C.free() < h - 0.5 and C.y > C.top + 1: C.next_col()
            if si == 0 and n is not None:
                er = C.num_erase(u['label'])
                if hg:
                    ya, yb, nx, dx, bx1 = hg
                    R = RIGHT[book][s['col']] if book != 'G' else stem.gright(s)
                    fx = 1.0 if bx1 + dx <= R + 0.3 else (R - nx - dx) / (bx1 - nx)
                    tr = C.place(book, s, s['y0'], ya, gs, erase=er)
                    C.place(book, s, ya, yb, gs, hx=(nx, dx, fx, R))
                    C.place(book, s, yb, s['y1'], gs)
                    HANG_LOG.append((book, u['label']['t'][:20], round(dx, 1), round(fx, 3)))
                else:
                    tr = C.place(book, s, s['y0'], s['y1'], gs, erase=er)
                C.relabel_q(tr, u['label'], n, scale, book, s)
            else:
                C.place(book, s, s['y0'], s['y1'], gs)
        return
    # 지문: 어절이 끊긴 문단은 다시 짠 줄(line), 나머지는 원본 그대로(raw, 줄 사이에서 끊어 다음 단으로)
    blocks = reflow.build(book, key, u) if key else None
    if blocks is None: blocks = [('raw', s, s['y0'], s['y1']) for s in strips]
    if key:
        blocks = fit_passage(C, book, key, u, blocks)
    first = True
    for bl in blocks:
        if bl[0] == 'line':
            h, fn = bl[1], bl[2]
            if C.free() < h - 0.5: C.next_col()
            ox = OUTX[C.col][0]; y0 = C.y
            C.op(lambda page, dy, fn=fn, ox=ox, y0=y0, h=h: fn(page, ox, y0 + dy, h))
            C.y += h
            continue
        _, s, ya, yend = bl
        while True:
            free = C.free()
            er = C.head_erase(u['label']) if first and head else ()
            if yend - ya <= free + 0.5:
                PIECES.append((len(C.out), C.col, C.y, C.y + yend - ya, book, s['pg'], s['col'], ya, yend))
                tr = C.place(book, s, ya, yend, erase=er)
                if first and head: C.relabel_head(tr, u['label'], head[0], head[1], *head_y(u))
                first = False
                break
            cand = [c for c in s['cuts'] if c > ya + 12 and c - ya <= free and c < yend - 5]
            if not cand:
                if C.y > C.top + 1:
                    C.next_col(); continue
                raise RuntimeError('cannot split')
            c = max(cand)
            PIECES.append((len(C.out), C.col, C.y, C.y + c - ya, book, s['pg'], s['col'], ya, c))
            tr = C.place(book, s, ya, c, erase=er)
            if first and head: C.relabel_head(tr, u['label'], head[0], head[1], *head_y(u))
            first = False
            C.next_col(); ya = c
HANG_LOG = []
PIECES = []
FIT_LOG = []
def _bh(blocks):
    return sum(b[1] if b[0] == 'line' else b[3] - b[2] for b in blocks)
def fit_passage(C, book, key, u, blocks):
    """지문 끝 몇 줄(3줄 이하)만 다음 단으로 넘어가면 긴 문단부터 한 줄씩 자간을 줄여 단 안에 넣는다"""
    lh = [b[1] for b in blocks if b[0] == 'line']
    LH = statistics.median(lh) if lh else 19.0
    colH = BOT - TOP
    free0 = C.free(); H = _bh(blocks)
    rem = H - free0
    while rem > colH: rem -= colH
    if rem <= 0.5: return blocks
    if rem > 5 * LH + 1:
        FIT_LOG.append((key, round(rem, 1), [], 'skip')); return blocks
    goal = H - rem - 2
    # 문단마다 한(두) 줄 줄이기가 되는지, 얼마나 줄여야 하는지(fx) 먼저 본다
    ok = []
    for a, b in reflow.PARAS.get(key, []):
        if (key, a) in reflow.SHRINK: continue
        for n in ((1, 2) if b - a + 1 >= 10 else (1,)):
            reflow.SHRINK[(key, a)] = n; reflow.LOG.clear()
            reflow.build(book, key, u)
            del reflow.SHRINK[(key, a)]
            r = [l for l in reflow.LOG if l[1] == a and l[3] == 'ok']
            if r and r[0][5] <= r[0][4] - n: ok.append((-r[0][6], n, a))
    ok.sort()
    added = []; saved = 0
    for _, n, a in ok:
        if (key, a) in reflow.SHRINK: continue
        reflow.SHRINK[(key, a)] = n; added.append((a, n)); saved += n
        if saved * LH < rem - 1: continue
        nb = reflow.build(book, key, u)
        if nb and _bh(nb) <= goal:
            FIT_LOG.append((key, round(rem, 1), added[:], 'ok'))
            return nb
    for a, n in added: del reflow.SHRINK[(key, a)]
    FIT_LOG.append((key, round(rem, 1), added, 'fail'))
    return blocks
def head_y(u):
    pre = u['label']['pre']
    return min(c[1][1] for c in pre) - 1.2, max(c[1][3] for c in pre) + 1.2

def g_order(C, keys):
    """문법 3문항: 남은 단 공간에 가장 알맞게 들어가는 순서와 배율.
    기본 1.4배(본문과 같은 11.2pt); 1.3배로 줄여야 단 하나를 아낄 수 있을 때만 줄인다"""
    import itertools
    raw = {k: sum(s['y1'] - s['y0'] for s in GUNITS[k.split('-')[0]][k.split('-')[1]]['strips']) for k, _ in keys}
    def sim(perm, gs):
        y, top, cols = C.y, C.top, 0
        for k, _ in perm:
            h = raw[k] * gs
            if y > top + 1:
                if BOT - y < GAP_SET + h: cols += 1; y = TOP; top = TOP
                else: y += GAP_SET
            y += h
        return (cols, y)
    res = {}
    for gs in (GS, 1.3):
        res[gs] = min((sim(p, gs), p) for p in itertools.permutations(keys))
    if res[1.3][0][0] < res[GS][0][0]: return list(res[1.3][1]), 1.3
    return list(res[GS][1]), GS

def build(only=None):
    C = Composer(); meta = []
    C.new_page(first=True, title=TITLE)        # 1쪽: 목차(뒤에 toc.py로 채움)
    for r in plan():
        if only and r['no'] not in only: continue
        n = 1; items = []
        C.new_page(cap=CAP_LAST)
        p_start = len(C.out)
        nq = sum(b - a + 1 for k in ('bi', 'po', 'pr') for a, b in [r[k][1]]) + 3
        C.round_label(r['no'], nq)
        for key in ('bi', 'po', 'pr'):
            bk, (a, b), gen = r[key]
            U = UNITS[f'{bk}{a}']
            nqs = b - a + 1
            put_unit(C, bk, U[0], head=(n, n + nqs - 1), gap=GAP_SET, key=f'{bk}{a}')
            for i, u in enumerate(U[1:]):
                if (r['no'], n + i) in FORCE_BREAK:   # 남는 공간은 앞 문항 사이에 고르게(아래와 위가 비슷하게)
                    C.next_col(cap=(BOT - C.y) / 2)
                put_unit(C, bk, u, n=n + i)
                items.append(dict(no=n + i, src=bk, sq=a + i, gen=gen))
            n += nqs
        order, gs = g_order(C, r['g'])
        for gi, (k, unit) in enumerate(order):
            rr, q = k.split('-')
            u = GUNITS[rr][q]
            put_unit(C, 'G', u, n=n, gap=GAP_SET, gs=gs, last=gi == len(order) - 1)
            items.append(dict(no=n, src='G', sq=k, gen='문법', unit=unit, gs=gs)); n += 1
        meta.append(dict(no=r['no'], pages=[p_start, len(C.out)], items=items, plan=r))
    C.flush(CAP_LAST)
    return C, meta
if __name__ == '__main__':
    only = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else None
    C, meta = build(only)
    C.out.save(sys.argv[1], garbage=3, deflate=True)
    json.dump(meta, open(sys.argv[1] + '.json', 'w'), ensure_ascii=False, indent=1)
    print('pages', len(C.out), [ (m['no'], m['pages']) for m in meta])
    json.dump(PIECES, open(sys.argv[1] + '.pieces.json', 'w'))
    print('fit', FIT_LOG)
    print('hang', len(HANG_LOG), [h for h in HANG_LOG if h[3] < 1])
