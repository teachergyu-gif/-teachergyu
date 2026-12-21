"""매일 미니모의고사: 원본 월간지(비문학·문학)·문법 N제의 조각을 회별 2단 쪽에 배치(771×1117pt, 원본 월간지 판형)"""
import json, re, sys, os
import pymupdf as fitz
M = '/tmp/claude-0/s/210105667323/scratchpad/mg/'
sys.path.insert(0, M); sys.path.insert(0, M + 'tools')
from sel import plan
W, H = 771.0, 1116.84
OUTX = [(40.0, 384.0), (388.0, 735.0)]
SRCX = {'B': [(40.0, 384.0), (388.0, 735.0)], 'M': [(40.0, 384.0), (388.0, 735.0)]}
GX = [(44.0, 281.0), (287.0, 522.0)]; GS = 1.4
QNX = (52.4, 403.1)          # 문항 번호 왼쪽 끝(원본 월간지)
TOP1, TOP, BOT = 190.0, 96.0, 1041.0
GAP_Q, GAP_SET = 24.0, 30.0
FONT_NUM = fitz.Font(fontfile='/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf')
FONT_HD = fitz.Font(fontfile='/usr/share/fonts/truetype/nanum/NanumGothicExtraBold.ttf')
FONT_T = fitz.Font(fontfile='/usr/share/fonts/truetype/nanum/NanumMyeongjoBold.ttf')
FONT_R = fitz.Font(fontfile='/usr/share/fonts/truetype/nanum/NanumSquareB.ttf')
DOCS = {'B': fitz.open(M + 'in/bimun.pdf'), 'M': fitz.open(M + 'in/munhak.pdf'), 'G': fitz.open(M + 'in/grammar.pdf')}
UNITS = json.load(open(M + 'units.json'))
GUNITS = json.load(open(M + 'gunits.json'))

class Composer:
    def __init__(self):
        self.out = fitz.open(); self.page = None; self.col = 1; self.y = 0; self.top = TOP
        self.pages_meta = []
    def new_page(self, first=False, title=None):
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
            p.draw_line((385.6, 180), (385.6, 1043), color=(0, 0, 0), width=0.9)
        else:
            even = n % 2 == 0
            sp = 1 if even else 2
            p.show_pdf_page(fitz.Rect(0, 0, W, 93), src, sp, clip=fitz.Rect(0, 0, W, 93))
            tw = fitz.TextWriter(p.rect)
            s = str(n); w = FONT_NUM.text_length(s, 33)
            if even:
                p.draw_rect(fitz.Rect(40, 40, 120, 85), color=None, fill=(1, 1, 1)); tw.append((51.1, 76.5), s, font=FONT_NUM, fontsize=33)
            else:
                p.draw_rect(fitz.Rect(650, 40, 735, 85), color=None, fill=(1, 1, 1)); tw.append((720 - w, 76.5), s, font=FONT_NUM, fontsize=33)
            tw.write_text(p)
            self.top = TOP
            p.draw_line((385.6, 92), (385.6, 1043), color=(0, 0, 0), width=0.9)
        self.page = p; self.col = 0; self.y = self.top
    def next_col(self):
        if self.col == 0: self.col = 1; self.y = self.top
        else: self.new_page()
    def free(self): return BOT - self.y
    def place(self, book, s, ya, yb):
        """원본 조각 (s: pg,col) 의 ya~yb 를 현재 단 y 위치에"""
        if book == 'G':
            sx0, sx1 = GX[s['col']]
            off = (47.8 - GX[0][0]) if s['col'] == 0 else (291.1 - GX[1][0])
            ox0 = QNX[self.col] - off * GS
            r = fitz.Rect(ox0, self.y, ox0 + (sx1 - sx0) * GS, self.y + (yb - ya) * GS)
            self.page.show_pdf_page(r, DOCS['G'], s['pg'] - 1, clip=fitz.Rect(sx0, ya, sx1, yb))
            tr = (lambda x, y, ox0=ox0, sx0=sx0, y0=self.y: (ox0 + (x - sx0) * GS, y0 + (y - ya) * GS))
            self.y = r.y1
        else:
            sx0, sx1 = SRCX[book][s['col']]
            ox0 = OUTX[self.col][0]
            r = fitz.Rect(ox0, self.y, ox0 + (sx1 - sx0), self.y + (yb - ya))
            self.page.show_pdf_page(r, DOCS[book], s['pg'] - 1, clip=fitz.Rect(sx0, ya, sx1, yb))
            tr = (lambda x, y, ox0=ox0, sx0=sx0, y0=self.y: (ox0 + (x - sx0), y0 + (y - ya)))
            self.y = r.y1
        return tr
    def relabel_q(self, tr, lab, n, scale):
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
        self.page.draw_rect(fitz.Rect(a[0] - 0.6, a[1] - 0.3, b[0] + 0.4, b[1] + 0.3), color=None, fill=(1, 1, 1))
        right = b[0]
        if nxt is not None: right = min(right, tr(nxt, 0)[0] - 3.6)
        s = f'{n}.'; fs = 13.6
        w = FONT_NUM.text_length(s, fs)
        tw = fitz.TextWriter(self.page.rect); tw.append((right - w, bl), s, font=FONT_NUM, fontsize=fs); tw.write_text(self.page)
    def relabel_head(self, tr, lab, a, b, y0, y1):
        pre = lab['pre']
        base = pre[0][4]
        p0 = tr(52.0 if lab['col'] == 0 else 402.7, y0); p1 = tr(380 if lab['col'] == 0 else 731, y1)
        self.page.draw_rect(fitz.Rect(p0[0], p0[1], p1[0], p1[1]), color=None, fill=(1, 1, 1))
        bl = tr(0, base)[1]
        t = f'[{a}～{b}] 다음 글을 읽고 물음에 답하시오.'
        tw = fitz.TextWriter(self.page.rect); tw.append((p0[0] + 0.4, bl), t, font=FONT_HD, fontsize=11.5); tw.write_text(self.page)

def put_unit(C, book, u, n=None, head=None, gap=GAP_Q):
    scale = GS if book == 'G' else 1.0
    strips = u['strips']
    total = sum(s['y1'] - s['y0'] for s in strips) * scale
    if C.y > C.top + 1:
        if C.free() < gap + total and u['kind'] != 'passage':
            C.next_col()
        else:
            C.y += gap
    if u['kind'] != 'passage':
        for si, s in enumerate(strips):
            h = (s['y1'] - s['y0']) * scale
            if C.free() < h - 0.5 and C.y > C.top + 1: C.next_col()
            tr = C.place(book, s, s['y0'], s['y1'])
            if si == 0 and n is not None: C.relabel_q(tr, u['label'], n, scale)
        return
    # 지문: 줄 사이에서 끊어 다음 단으로
    first = True
    for s in strips:
        ya = s['y0']
        while True:
            free = C.free()
            if s['y1'] - ya <= free + 0.5:
                tr = C.place(book, s, ya, s['y1'])
                if first and head: C.relabel_head(tr, u['label'], head[0], head[1], *head_y(u)); first = False
                break
            cand = [c for c in s['cuts'] if c > ya + 40 and c - ya <= free]
            if not cand:
                if C.y > C.top + 1 or first is False and False:
                    C.next_col(); continue
                raise RuntimeError('cannot split')
            c = max(cand)
            tr = C.place(book, s, ya, c)
            if first and head: C.relabel_head(tr, u['label'], head[0], head[1], *head_y(u)); first = False
            C.next_col(); ya = c
def head_y(u):
    pre = u['label']['pre']
    return min(c[1][1] for c in pre) - 1.2, max(c[1][3] for c in pre) + 1.2

def build(only=None):
    C = Composer(); meta = []
    for r in plan():
        if only and r['no'] not in only: continue
        n = 1; items = []
        C.new_page(first=True, title=f'매일 미니모의고사 제{r["no"]}회')
        p_start = len(C.out)
        for key in ('bi', 'po', 'pr'):
            bk, (a, b), gen = r[key]
            U = UNITS[f'{bk}{a}']
            nq = b - a + 1
            put_unit(C, bk, U[0], head=(n, n + nq - 1), gap=GAP_SET)
            for i, u in enumerate(U[1:]):
                put_unit(C, bk, u, n=n + i)
                items.append(dict(no=n + i, src=bk, sq=a + i, gen=gen))
            n += nq
        for q in ('37', '38', '39'):
            u = GUNITS[str(r['g'])][q]
            put_unit(C, 'G', u, n=n, gap=GAP_SET if q == '37' else GAP_Q)
            items.append(dict(no=n, src='G', sq=f"{r['g']}-{q}", gen='문법')); n += 1
        meta.append(dict(no=r['no'], pages=[p_start, len(C.out)], items=items, plan=r))
    return C, meta
if __name__ == '__main__':
    only = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else None
    C, meta = build(only)
    C.out.save(sys.argv[1], garbage=3, deflate=True)
    json.dump(meta, open(sys.argv[1] + '.json', 'w'), ensure_ascii=False, indent=1)
    print('pages', len(C.out), [ (m['no'], m['pages']) for m in meta])
