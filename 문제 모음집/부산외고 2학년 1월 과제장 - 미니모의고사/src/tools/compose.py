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
FORCE_BREAK = {(2, 3), (8, 3), (10, 3), (13, 3)}   # (회, 문항): 이 문항 앞에서 다음 단으로(사용자 요청: 2회차 3번을 4번과 같은 단에)     # 회차 띠와 첫 지문 사이(한 줄 정도, 늘이지 않음)
GAP_Q, GAP_SET = 24.0, 30.0
FS_NUM, NUM_SP = 12.14, 3.4      # 문항 번호 글자 크기(모두 같게), 번호 뒤 띄어쓰기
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

TITLE = '부산외고 2학년 1월 과제장 - 미니모의고사'
COVER = 0      # 첫 장(목차)이 1쪽(표지 없음, 사용자 요청)
NAVY = (0x29 / 255, 0x33 / 255, 0x4A / 255); BEIGE = (0xBD / 255, 0xA8 / 255, 0x95 / 255)
BEIGE_L = (0xF3 / 255, 0xEE / 255, 0xE9 / 255)
FONT_MEMO = fitz.Font(fontfile='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
FONT_SQEB = fitz.Font(fontfile='/usr/share/fonts/truetype/nanum/NanumSquareEB.ttf')
CAP, CAP_LAST = 70.0, 26.0     # 단 남는 공간을 문항 사이에 나눌 때 한 간격당 최대

class Composer:
    """그리기를 단마다 모아 두었다가 단을 닫을 때 남는 공간을 문항 사이 간격에 나눠 그린다"""
    def __init__(self, off=0):
        self.off = off      # 쪽 번호 = 이 문서 안 쪽 순서 + off
        self.out = fitz.open(); self.page = None; self.col = 1; self.y = 0; self.top = TOP
        self.ops = []; self.seg = 0; self.nstretch = 0; self.last_cap = CAP; self.gsum = 0.0
        self.after_label = False; self.snug = False; self.fixed_next = None
    def flush(self, cap=CAP):
        if self.page is None: return
        slack = BOT - self.y
        # 남는 공간: 문항 사이 간격과 단 아래 여백이 같아지게(간격 = 기본 간격 + e, 아래 = slack - n*e)
        n = self.nstretch
        e = max(0.0, (slack - self.gsum / n) / (n + 1)) if n else 0.0
        if self.snug: e = min(e, SNUG_E); self.snug = False      # 이 단은 조금만 늘임(문항을 위로 붙이고 아래 여백은 남김)
        for seg, fn in self.ops: fn(self.page, seg * e)
        self.ops = []; self.seg = 0; self.nstretch = 0; self.gsum = 0.0
    def op(self, fn): self.ops.append((self.seg, fn))
    def gap(self, g):
        if self.fixed_next is not None:      # 이 간격은 늘이지 않고 정한 만큼만(다른 간격은 단 아래 여백과 같게 늘임)
            self.y += g + self.fixed_next; self.fixed_next = None; return
        self.y += g; self.seg += 1; self.nstretch += 1; self.gsum += g
    def new_page(self, first=False, title=None, cap=CAP, memo=False):
        self.flush(cap)
        p = self.out.new_page(width=W, height=H)
        n = len(self.out) + self.off
        src = DOCS['B']
        if first:
            p.show_pdf_page(fitz.Rect(0, 0, W, 186), src, 0, clip=fitz.Rect(0, 0, W, 186))
            p.draw_rect(fitz.Rect(300, 36, 470, 66), color=None, fill=(1, 1, 1))       # '비문학 월간지'
            p.draw_rect(fitz.Rect(690, 38, 730, 82), color=None, fill=(1, 1, 1))       # 쪽 번호
            tw = fitz.TextWriter(p.rect)
            w = FONT_T.text_length(title, 15.6); tw.append(((W - w) / 2, 58.5), title, font=FONT_T, fontsize=15.6)
            s = str(n); w = FONT_NUM.text_length(s, 27.6)
            tw.append((51.1 if n % 2 == 0 else 720 - w, 69.3), s, font=FONT_NUM, fontsize=27.6)   # 짝수 쪽은 왼쪽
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
            if not memo: p.draw_line((DIV_X, HLINE_Y), (DIV_X, DIV_Y1), color=(0, 0, 0), width=LW)
        self.page = p; self.col = 0; self.y = self.top
    def memo_page(self):
        """회차가 짝수 쪽에서 시작하도록 앞에 넣는 MEMO 쪽: 원래 쓰던 양식(굵은 테두리 네모 상자 + 위쪽 가운데 'MEMO').
        머리말·쪽 번호는 없음(쪽수에는 셈). 자리·크기는 원래 A4 양식(842×1191)을 이 판형에 맞춰 줄임"""
        self.flush()
        p = self.out.new_page(width=W, height=H)
        sx, sy = W / 841.92, H / 1191.12
        p.draw_rect(fitz.Rect(88.9 * sx, 80.6 * sy, 752.6 * sx, 1110.4 * sy), color=(0.0667,) * 3, width=2.25 * sx)
        fs = 18 * sx; t = 'MEMO'; sp = 2.6 * sx
        w = sum(FONT_MEMO.text_length(c, fs) for c in t) + sp * (len(t) - 1)
        x = (W - w) / 2; yb = 118.6 * sy
        tw = fitz.TextWriter(p.rect, color=(0.0667,) * 3)
        for c in t:
            tw.append((x, yb), c, font=FONT_MEMO, fontsize=fs); x += FONT_MEMO.text_length(c, fs) + sp
        tw.write_text(p)
        self.page = p; self.col = 0; self.top = TOP; self.y = BOT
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
    def place_x(self, book, s, ya, yb, xa, xb, out_x, fx, gs):
        """원본 [xa,xb]×[ya,yb] 를 출력 x=out_x 에(가로 fx배)"""
        sc = gs if book == 'G' else 1.0
        y0 = self.y
        r = fitz.Rect(out_x, y0, out_x + (xb - xa) * fx * sc, y0 + (yb - ya) * sc)
        clip = fitz.Rect(xa, ya, xb, yb); doc = DOCS[book]; pg = s['pg'] - 1
        self.op(lambda page, dy, r=r, clip=clip, doc=doc, pg=pg:
                page.show_pdf_page(r + (0, dy, 0, dy), doc, pg, clip=clip, keep_proportion=False))
        self.y = y0 + (yb - ya) * sc
    def place_stem(self, book, s, u, lay, n, gs):
        """문항 번호는 단마다 같은 자리(QNX)·같은 크기, 발문은 번호 뒤 한 칸에 붙여(둘째 줄부터는 첫 글자 아래)"""
        import frames
        sc = gs if book == 'G' else 1.0
        if book == 'G':
            sx0, sx1 = GX[s['col']]; Rsrc = stem.gright(s)
            off = (47.8 - GX[0][0]) if s['col'] == 0 else (291.1 - GX[1][0])
            ox0 = QNX[self.col] - off * gs
        else:
            sx0, sx1 = SRCX[book][s['col']]; Rsrc = RIGHT[book][s['col']]; ox0 = OUTX[self.col][0]
        out = lambda x: ox0 + (x - sx0) * sc
        outR = out(Rsrc)
        t = f'{n}.'; w = FONT_NUM.text_length(t, FS_NUM); qx = QNX[self.col]
        ny0, ny1 = lay['yl']
        vs = [r.x0 for r, wd, tp in frames.drawings(DOCS[book], s['pg']) if (r.width < 1.5 or tp == 's') and 4 < r.height < 40
              and r.y0 < ny1 and r.y1 > ny0 and lay['xn1'] - 1.0 <= r.x0 < lay['tx'] + 1]
        anchor = min(vs) if vs else lay['tx']
        new_a = qx + w + NUM_SP + (1.0 if vs else 0.0)          # 출력에서 발문(또는 상자) 시작
        new_tx = new_a + (lay['tx'] - anchor) * sc
        ya, yb = lay['first']; xa = lay['xn1'] + 0.6
        if vs: xa = min(xa, anchor - 0.5)      # 상자 왼쪽 선까지 포함
        ytop = self.y
        self.place_x(book, s, ya, yb, xa, sx1, new_a - (anchor - xa) * sc, 1.0, gs)
        bl = ytop + (lay['base'] - ya) * sc
        def fn(page, dy):
            tw = fitz.TextWriter(page.rect); tw.append((qx, bl + dy), t, font=FONT_NUM, fontsize=FS_NUM); tw.write_text(page)
        self.op(fn)
        last = yb
        for ca, cb, x0, x1 in lay['conts']:
            wid = (x1 - x0) * sc
            fx = 1.0 if new_tx + wid <= outR + 0.3 else (outR - new_tx) / wid
            if fx < 1: HANG_LOG.append((book, u['label']['t'][:20], round(fx, 3)))
            xb = sx1 if fx == 1.0 else x1 + 1.0
            self.place_x(book, s, ca, cb, x0 - 1.5, xb, new_tx - 1.5 * sc * fx, fx, gs)
            last = cb
        if s['y1'] > last + 0.1:
            self.place(book, s, last, s['y1'], gs)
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
        fs = FS_NUM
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
    if u['kind'] == 'passage':
        global START
        START = (len(C.out) + C.off, C.col, C.y <= C.top + LABEL_GAP + 1)
    if u['kind'] != 'passage':
        lay = stem.layout(book, u) if n is not None else None
        for si, s in enumerate(strips):
            h = (s['y1'] - s['y0']) * scale
            if C.free() < h - 0.5 and C.y > C.top + 1: C.next_col()
            if si == 0 and n is not None and lay:
                C.place_stem(book, s, u, lay, n, gs)
            elif si == 0 and n is not None:
                NOLAY.append((book, u['label']['t'][:20]))
                er = C.num_erase(u['label'])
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
    FT = FrameTrack(C, book)
    def nc():
        FT.close(more=True); C.next_col(); FT.open()
    FT.open(first=True)
    for bi, bl in enumerate(blocks):
        if bl[0] == 'line':
            h, fn = bl[1], bl[2]
            if C.free() < h - 0.5: nc()
            ox = OUTX[C.col][0]; y0 = C.y
            C.op(lambda page, dy, fn=fn, ox=ox, y0=y0, h=h: fn(page, ox, y0 + dy, h))
            for xr in (bl[3] if len(bl) > 3 else []): FT.seg(ox + xr, y0, y0 + h)
            C.y += h
            continue
        _, s, ya, yend = bl
        while True:
            free = C.free()
            er = C.head_erase(u['label']) if first and head else ()
            # 지문 끝 한 줄(각주 등)만 넘어가면 아래 여백을 조금 써서 같은 단에 둔다
            orphan = bi == len(blocks) - 1 and 0 < yend - ya - free <= 22 and C.y > C.top + 1 and key not in NO_ORPHAN
            if yend - ya <= free + 0.5 or orphan:
                if orphan: FIT_LOG.append((key, 'orphan', round(yend - ya - free, 1)))
                seam_fix(C, book, s, ya)
                PIECES.append((len(C.out), C.col, C.y, C.y + yend - ya, book, s['pg'], s['col'], ya, yend))
                tr = C.place(book, s, ya, yend, erase=er)
                FT.raw(s, ya, yend, tr)
                if first and head: C.relabel_head(tr, u['label'], head[0], head[1], *head_y(u))
                first = False
                break
            cand = [c for c in set(s['cuts']) | line_cuts(book, s) if c > ya + 12 and c - ya <= free and c < yend - 5]
            if not cand:
                if C.y > C.top + 1:
                    nc(); continue
                raise RuntimeError('cannot split')
            c = max(cand)
            seam_fix(C, book, s, ya)
            PIECES.append((len(C.out), C.col, C.y, C.y + c - ya, book, s['pg'], s['col'], ya, c))
            tr = C.place(book, s, ya, c, erase=er)
            FT.raw(s, ya, c, tr)
            if first and head: C.relabel_head(tr, u['label'], head[0], head[1], *head_y(u))
            first = False
            nc(); ya = c
    FT.close(more=False)

_lc = {}
def line_cuts(book, s):
    """조각 안 글줄 사이(줄 간격이 보통인 곳)의 가운데: 지문을 단 끝에서 나눌 수 있는 자리"""
    k = (book, s['pg'], s['col'], s['y0'], s['y1'])
    if k not in _lc:
        import plines
        ls = sorted(plines.lines(book, s), key=lambda l: l['y0'])
        _lc[k] = {round((a['y1'] + b['y0']) / 2, 2) for a, b in zip(ls, ls[1:]) if 0 < b['y0'] - a['y1'] < 10}
    return _lc[k]

class FrameTrack:
    """지문 상자 세로 테두리 잇기: 단마다 놓인 조각의 테두리 토막을 모아, 조각 이음매와 단 위/아래의 끊긴 곳을 채움"""
    def __init__(self, C, book):
        self.C = C; self.book = book; self.firstcol = True
    def open(self, first=False):
        self.top = self.C.y; self.segs = []; self.firstcol = first
    def seg(self, x, y0, y1, rt=False, rb=False):
        self.segs.append((x, y0, y1, rt, rb))
    def raw(self, s, ya, yb, tr):
        import frames
        X = ((40, 384), (388, 735))[s['col']]
        bs = frames.boxes(DOCS[self.book], s, X)
        if not any(min(b['y1'], yb) - max(b['y0'], ya) >= 2 for b in bs):
            bs = self._fallback(s, ya, yb, X)
        for b in bs:
            a0, a1 = max(b['y0'], ya), min(b['y1'], yb)
            if a1 - a0 < 2: continue
            rt = b['top'] and b['y0'] >= ya - 0.5; rb = b['bot'] and b['y1'] <= yb + 0.5
            for x in (b['x0'], b['x1']):
                self.seg(tr(x, 0)[0], tr(0, a0)[1], tr(0, a1)[1], rt, rb)
    def _fallback(self, s, ya, yb, X):
        # 짧은 조각: 조각과 겹치는 세로 테두리(길이 무관)를 왼쪽/오른쪽 한 쌍으로 찾는다
        import frames
        D = frames.drawings(DOCS[self.book], s['pg'])
        V = [r for r, w, t in D if r.width < 1 and r.height > 3 and r.y0 < yb - 1 and r.y1 > ya + 1]
        L = [r for r in V if X[0] <= r.x0 <= X[0] + 30]; R = [r for r in V if X[1] - 30 <= r.x0 <= X[1]]
        if not L or not R: return []
        xl = min(round(r.x0, 1) for r in L); xr = max(round(r.x0, 1) for r in R)
        sl = [r for r in L if abs(r.x0 - xl) < 0.3]; sr = [r for r in R if abs(r.x0 - xr) < 0.3]
        y0 = max(min(r.y0 for r in sl), min(r.y0 for r in sr)); y1 = min(max(r.y1 for r in sl), max(r.y1 for r in sr))
        if y1 - y0 < 2: return []
        H = [r for r, w, t in D if r.height < 1 and r.width > 100 and r.x0 <= xl + 2 and r.x1 >= xr - 2]
        top = any(abs(r.y0 - y0) < 2.5 for r in H); bot = any(abs(r.y0 - y1) < 2.5 for r in H)
        return [dict(x0=xl, x1=xr, y0=y0, y1=y1, top=top, bot=bot)]
    def close(self, more):
        C = self.C; bot = C.y; top = self.top
        if os.environ.get('FTDBG'): print('FT', len(C.out), C.col, round(top,1), round(bot,1), [tuple(round(v,1) if isinstance(v,float) else v for v in t) for t in self.segs])
        cl = []
        for sg in sorted(self.segs):
            if cl and abs(sg[0] - cl[-1][0][0]) < 1.0: cl[-1].append(sg)
            else: cl.append([sg])
        fills = []
        for g in cl:
            if sum(b - a for _, a, b, _, _ in g) < 30: continue
            g.sort(key=lambda t: t[1]); x = g[0][0]
            runs = []
            for _, a, b, rt, rb in g:
                if runs and a <= runs[-1][1] + 0.6:
                    if b >= runs[-1][1]: runs[-1][1] = b; runs[-1][3] = rb
                else: runs.append([a, b, rt, rb])
            for r0, r1 in zip(runs, runs[1:]):
                if not r0[3] and not r1[2] and r1[0] - r0[1] < 120: fills.append((x, r0[1], r1[0]))
            if not self.firstcol and not runs[0][2] and runs[0][0] - top > 0.5: fills.append((x, top, runs[0][0]))
            if more and not runs[-1][3] and bot - runs[-1][1] > 0.5: fills.append((x, runs[-1][1], bot))
        if fills:
            FILL_LOG.append((len(C.out), C.col, [(round(x, 1), round(a, 1), round(b, 1)) for x, a, b in fills]))
            def fn(page, dy, fills=fills):
                for x, a, b in fills: page.draw_line((x, a + dy), (x, b + dy), color=(0, 0, 0), width=0.36)
            C.op(fn)
FILL_LOG = []
# 원본 쪽이 바뀌는 이음매에서 끊기는 [A] 괄호 세로줄: (앞 조각 원본, 뒤 조각 원본) → [출력 x]
SEAM_LINES = {(('M', 86, 1), ('M', 87, 0)): [416.65]}     # 4회차 엄마의 말뚝 [A]
def seam_fix(C, book, s, ya):
    if not PIECES: return
    q = PIECES[-1]
    if q[0] != len(C.out) or q[1] != C.col or abs(q[3] - C.y) > 0.5: return
    for x in SEAM_LINES.get(((q[4], q[5], q[6]), (book, s['pg'], s['col'])), []):
        y = C.y
        C.op(lambda page, dy, x=x, y=y: page.draw_line((x, y - 2.6 + dy), (x, y + 2.6 + dy), color=(0, 0, 0), width=0.36))
        FILL_LOG.append((len(C.out), C.col, [('seam', x, round(y, 1))]))
HANG_LOG = []
NOLAY = []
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
    for gs in (GS,):
        res[gs] = min((sim(p, gs), p) for p in itertools.permutations(keys))
    return list(res[GS][1]), GS     # 문법도 늘 같은 크기(1.4배)

# ---------- 펼침면 규칙(2회차부터) ----------
# 책으로 펼치면 짝수 쪽이 왼쪽, 홀수 쪽이 오른쪽. 지문 세트(지문 + 그 문항)는 지문이 시작한 펼침면 안에서 끝나야 한다
# (오른쪽 쪽에서 시작한 지문의 문항이 다음 장으로 넘어가면 지문을 보려고 앞 장으로 넘겨야 하므로).
# 넘어가면: 앞 세트의 문항을 펼침면 끝(오른쪽 쪽 오른쪽 단)까지 나눠 채우고, 이 세트는 다음 짝수 쪽 왼쪽 단에서 시작.
START = None
SPREAD_LOG = []
# 사용자 요청(2, 4, 6, 8, 10회차 5번): 이 세트 첫 문항이 든 단은 늘이지 않음(지문 바로 아래에 붙임, 아래 여백 많아도 됨)
SNUG = {(4, 1), (6, 1), (8, 1), (10, 1)}
FIX_FIRST = {(2, 1)}     # 2회차: 5번 위 간격만 고정(24 + SNUG_E), 5, 6번 사이는 단 아래 여백과 같게 넓힘       # (회, 세트 번호: 0 비문학, 1 운문, 2 산문)
SNUG_E = 16.0                      # 그 단 간격에 더하는 최대(기본 24pt → 40pt)
BRK_OVERRIDE = {(2, 1): {7}}       # 2회차: 5, 6번 같은 단, 7번은 다음 단(그다음 단은 비움)
NO_ORPHAN = {'M134'}               # 10회차 5~7번 지문: 끝 줄을 아래 여백에 넣지 않고 다음 단으로
def snap(C):
    st = {k: (list(v) if isinstance(v, list) else v) for k, v in C.__dict__.items() if k not in ('out', 'page')}
    return dict(b=C.out.tobytes(), st=st, logs=[len(L) for L in (PIECES, FILL_LOG, FIT_LOG, HANG_LOG, NOLAY)])
def restore(C, S):
    C.out = fitz.open('pdf', S['b']); C.page = C.out[-1] if len(C.out) else None
    for k, v in S['st'].items(): setattr(C, k, list(v) if isinstance(v, list) else v)
    for L, k in zip((PIECES, FILL_LOG, FIT_LOG, HANG_LOG, NOLAY), S['logs']): del L[k:]
def to_even(C):
    C.next_col()
    while not ((len(C.out) + C.off) % 2 == 0 and C.col == 0): C.next_col()
def plan_breaks(C, S, T):
    """앞 세트 문항을 지금 자리부터 T쪽 오른쪽 단까지의 단에 나눔: 뒤 단마다 한 문항 이상, 앞 단에 되도록 많이(넘기는 문항을 가장 적게)"""
    P = len(C.out) + C.off
    cols = [(P, C.col)]
    while cols[-1] != (T, 1):
        pg, c = cols[-1]; cols.append((pg, 1) if c == 0 else (pg + 1, 0))
        if len(cols) > 8: return None
    hs = [sum(x['y1'] - x['y0'] for x in u['strips']) for u in S['U'][1:]]
    m, K = len(hs), len(cols)
    def fits(grp, y0, top):
        if not grp: return True
        y = y0
        for h in grp:
            if y > top + 1: y += GAP_Q
            y += h
        return y <= BOT + 0.5
    best = None
    import itertools
    for cuts in itertools.combinations(range(0, m + 1), K - 1):      # 단 경계(앞 단 끝 문항 수)
        if list(cuts) != sorted(cuts): continue
        b = [0] + list(cuts) + [m]
        grps = [hs[b[k]:b[k + 1]] for k in range(K)]
        if any(not g for g in grps[1:]) and m >= K - 1: continue
        if not fits(grps[0], C.y, C.top) or not all(fits(g, TOP, TOP) for g in grps[1:]): continue
        key = tuple(len(g) for g in grps)
        if best is None or key > best[0]: best = (key, b)
    if os.environ.get('SPDBG'): print('PLAN', P, C.col, round(C.y, 1), T, cols, [round(h, 1) for h in hs], best)
    if best is None: return None
    return {S['n0'] + best[1][k] for k in range(1, K) if best[1][k] < m}
def place_sets(C, rno, sets):
    i = 0; skip = False; defer = set(); qb = {}; snapQ = {}; starts = {}
    while i < len(sets):
        S = sets[i]
        if not skip:
            if i in defer: to_even(C)
            put_unit(C, S['bk'], S['U'][0], head=(S['n0'], S['n0'] + S['nqs'] - 1), gap=GAP_SET, key=f"{S['bk']}{S['a']}")
            starts[i] = START
            snapQ[i] = snap(C)
        skip = False
        brk = BRK_OVERRIDE.get((rno, i)) or (qb[i] if i in qb else {q for (rr, q) in FORCE_BREAK if rr == rno})
        for j, u in enumerate(S['U'][1:]):
            q = S['n0'] + j
            if q in brk and C.y > C.top + 1: C.next_col(cap=(BOT - C.y) / 2)
            if j == 0 and (rno, i) in FIX_FIRST: C.fixed_next = SNUG_E
            put_unit(C, S['bk'], u, n=q)
            C.fixed_next = None
            if j == 0 and (rno, i) in SNUG: C.snug = True
        sp, scol, stop = starts[i]; ep = len(C.out) + C.off
        if rno != 1 and i > 0 and i not in defer and sp // 2 != ep // 2 and not (sp % 2 == 0 and scol == 0 and stop):
            psp = starts[i - 1][0]
            restore(C, snapQ[i - 1])
            T = psp // 2 * 2 + 1
            bk = plan_breaks(C, sets[i - 1], T)
            SPREAD_LOG.append((rno, sets[i]['n0'], 'defer', sp, ep, 'prev breaks', sorted(bk) if bk is not None else None))
            if (rno, i - 1) in BRK_OVERRIDE: bk = BRK_OVERRIDE[(rno, i - 1)]
            if bk is not None: qb[i - 1] = bk
            defer.add(i); i -= 1; skip = True
            continue
        if rno != 1 and sp // 2 != ep // 2: SPREAD_LOG.append((rno, S['n0'], 'still crosses', sp, ep))
        i += 1

def build(only=None, part=False):
    """part: 목차 없이 이 회차(들)만, 첫 쪽을 짝수(2쪽)로 짬 — par.py가 회차별로 동시에 짜서 합침"""
    C = Composer(off=1 if part else COVER); meta = []     # part: 첫 쪽을 짝수(2쪽)로
    if not part: C.new_page(first=True, title=TITLE)        # 1쪽: 목차(뒤에 toc.py로 채움)
    for r in plan():
        if only and r['no'] not in only: continue
        n = 1; items = []
        if r['no'] != 1 and (len(C.out) + C.off + 1) % 2 == 1:   # 2회차부터는 짝수 쪽에서 시작(앞에 MEMO 쪽)
            C.memo_page()
        C.new_page(cap=CAP_LAST)
        p_start = len(C.out) + C.off
        nq = sum(b - a + 1 for k in ('bi', 'po', 'pr') for a, b in [r[k][1]]) + 3
        C.round_label(r['no'], nq)
        sets = []
        for key in ('bi', 'po', 'pr'):
            bk, (a, b), gen = r[key]
            sets.append(dict(bk=bk, a=a, gen=gen, U=UNITS[f'{bk}{a}'], n0=n, nqs=b - a + 1)); n += b - a + 1
        place_sets(C, r['no'], sets)
        for S in sets:
            for i in range(S['nqs']):
                items.append(dict(no=S['n0'] + i, src=S['bk'], sq=S['a'] + i, gen=S['gen']))
        order, gs = g_order(C, r['g'])
        for gi, (k, unit) in enumerate(order):
            rr, q = k.split('-')
            u = GUNITS[rr][q]
            put_unit(C, 'G', u, n=n, gap=GAP_SET, gs=gs, last=gi == len(order) - 1)
            items.append(dict(no=n, src='G', sq=k, gen='문법', unit=unit, gs=gs)); n += 1
        meta.append(dict(no=r['no'], pages=[p_start, len(C.out) + C.off], items=items, plan=r))
    C.flush(CAP_LAST)
    return C, meta
if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    only = [int(x) for x in args[1].split(',')] if len(args) > 1 else None
    C, meta = build(only, part='--part' in sys.argv)
    C.out.save(args[0], garbage=3, deflate=True)
    json.dump(meta, open(args[0] + '.json', 'w'), ensure_ascii=False, indent=1)
    print('pages', len(C.out), [ (m['no'], m['pages']) for m in meta])
    json.dump(PIECES, open(args[0] + '.pieces.json', 'w'))
    print('fit', FIT_LOG)
    json.dump(FILL_LOG, open(args[0] + '.fill.json', 'w'))
    print('hang', HANG_LOG, 'nolay', NOLAY)
    print('spread', SPREAD_LOG)
