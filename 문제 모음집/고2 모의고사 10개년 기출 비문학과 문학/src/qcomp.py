"""문제 쪽 조판: units/<key>.json 을 쪽 틀에 잘라 붙임"""
import pymupdf as fitz, json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from frame import *
from qext import src_of
QGAP = 20.0          # 문항 사이 기본 간격
PQGAP = 40.0         # 지문 끝과 바로 아래 문항 사이(2.5줄, 늘이지 않음)
ORPH = 19.0          # 지문 끝 한 줄은 단 아래로 넘쳐도 같은 단에
CAPQ = 90.0          # 문항 사이에 더할 수 있는 최대
CAPLAST = 24.0       # 회차 마지막 단
LABEL_H = 33.0; LABEL_GAP = 18.0
class Slim:
    """잘라 붙일 쪽 사본(잘린 바깥 글자·선 지움) 모음. 원본 하나당 문서 하나(글꼴 공유)"""
    def __init__(self): self.docs = {}; self.n = 0
    def get(self, key, pn, r):
        if key not in self.docs: self.docs[key] = fitz.open(src_of(key))
        T = self.docs[key]
        self.n += 1
        return T, pn                  # 바깥 지우기(redaction)는 원본의 굵은 글씨(획+채움)를 뭉개므로 쓰지 않음
        T.fullcopy_page(pn)
        p = T[-1]; W, H = p.rect.width, p.rect.height
        m = 0.6
        for rr in (fitz.Rect(0, 0, W, r.y0 - m), fitz.Rect(0, r.y1 + m, W, H), fitz.Rect(0, r.y0 - m, r.x0 - m, r.y1 + m), fitz.Rect(r.x1 + m, r.y0 - m, W, r.y1 + m)):
            if rr.width > 0.5 and rr.height > 0.5: p.add_redact_annot(rr, fill=False)
        p.apply_redactions(images=0, graphics=1, text=0)
        self.n += 1
        return T, len(T) - 1
class Col:
    def __init__(self, top): self.top = top; self.y = top; self.items = []
class QBook:
    def __init__(self, out, first_no):
        self.out = out; self.first_no = first_no     # 첫 내용 쪽의 책 쪽 번호
        self.pages = []                              # [{'kind':'q'|'memo', 'cols':[Col,Col], 'label':..}]
        self.slim = Slim()
    def pno(self, i): return self.first_no + i
    def patches(self, key):
        if not hasattr(self, '_pt'): self._pt = {}
        if key not in self._pt:
            f = os.path.join(G, 'patches', key + '.json')
            self._pt[key] = json.load(open(f)) if os.path.exists(f) else []
        return self._pt[key]
    def newpage(self, top=TOP):
        self.pages.append(dict(kind='q', cols=[Col(top), Col(TOP)], label=None))
        self.ci = 0
    @property
    def col(self): return self.pages[-1]['cols'][self.ci]
    def nextcol(self):
        self.flush(self.col)
        if self.ci == 0: self.ci = 1
        else: self.newpage()
    def flush(self, c, cap=CAPQ):
        st = [i for i, it in enumerate(c.items) if it.get('stretch')]
        if not st or c.y > BOT: return
        S = BOT - c.y
        e = max(0.0, min(cap, (S - QGAP) / (len(st) + 1)))
        dy = 0.0
        for i, it in enumerate(c.items):
            if it.get('stretch'): dy += e
            it['y'] += dy
    def add(self, it):
        self.col.items.append(it); self.col.y = it['y'] + it['h']
    def round(self, key, title):
        U = json.load(open(f'units/{key}.json'))
        s = U['scale']; cols = U['cols']
        # 회차 시작: 1회차가 아니면 짝수 쪽
        if self.pages:
            self.flush(self.col)
            nxt = self.pno(len(self.pages))
            if nxt % 2 == 1:
                self.pages.append(dict(kind='memo'))
        self.newpage(TOP + LABEL_H + LABEL_GAP)
        self.pages[-1]['label'] = title
        start_page = len(self.pages) - 1
        def clip(seg, ya, yb):
            x0, x1 = cols[seg['col']]
            return dict(key=key, pn=seg['pn'], r=(x0, ya, x1, yb), s=s, xoff=(0, 1)[seg['col']], h=(yb - ya) * s)
        for S in U['sets']:
            if self.col.y > self.col.top + 1: self.nextcol()
            rows = []
            for seg in S['passage']:
                b = [seg['y0']] + seg.get('br', []) + [seg['y1']]
                for ya, yb in zip(b, b[1:]): rows.append((seg, ya, yb))
            for ri, (seg, ya, yb) in enumerate(rows):
                h = (yb - ya) * s
                last = ri == len(rows) - 1
                if self.col.y + h > BOT and not (last and self.col.y + h <= BOT + ORPH and self.col.y > self.col.top + 1):
                    self.nextcol()
                c = self.col
                prev = c.items[-1] if c.items else None
                if prev and prev.get('kind') == 'p' and prev['seg'] is seg and abs(prev['r'][3] - ya) < 0.01:
                    r = prev['r']; prev['r'] = (r[0], r[1], r[2], yb); prev['h'] += h; c.y += h
                else:
                    it = clip(seg, ya, yb); it.update(kind='p', seg=seg, y=c.y); self.add(it)
            after_p = True
            for q in S['qs']:
                parts = [clip(g, g['y0'], g['y1']) for g in q['segs']]
                h = sum(p['h'] for p in parts)
                if h > BOT - TOP: print('!! 문항이 단보다 큼', key, q['n'], round(h))
                c = self.col
                prev = c.items[-1] if c.items else None
                g = 0.0 if not prev else (PQGAP if prev.get('kind') == 'p' else QGAP)
                if c.y + g + h > BOT and c.items:
                    self.nextcol(); c = self.col; g = 0.0; prev = None
                y = c.y + g
                for k, p in enumerate(parts):
                    p.update(kind='q', n=q['n'], y=y, stretch=(k == 0 and prev is not None and prev.get('kind') == 'q'))
                    self.add(p); y += p['h']
        self.flush(self.col, CAPLAST)
        return start_page
    def render(self):
        out = self.out
        for i, P in enumerate(self.pages):
            pg = out.new_page(width=PW, height=PH)
            P['page'] = pg.number
            if P['kind'] == 'memo':
                memo(pg); continue
            if P['label']:
                L = P['label']
                if isinstance(L, dict): qband(pg, LX, TOP - 1, L['no'], L['tag'], L['nq'])
                else: label(pg, LX, TOP, L)
            divider_q(pg)
            for ci, c in enumerate(P['cols']):
                X = (LX, RX)[ci]
                for it in c.items:
                    T, j = self.slim.get(it['key'], it['pn'], fitz.Rect(it['r']))
                    r = fitz.Rect(it['r'])
                    dest = fitz.Rect(X - 3 * it['s'], it['y'], X - 3 * it['s'] + r.width * it['s'], it['y'] + it['h'])
                    pg.show_pdf_page(dest, T, j, clip=r)
                    for pt in self.patches(it['key']):          # 문항 번호 새로 매김
                        if pt['pn'] != it['pn']: continue
                        R = fitz.Rect(pt['rect'])
                        if not (r.x0 - 1 <= (R.x0 + R.x1) / 2 <= r.x1 + 1 and r.y0 <= (R.y0 + R.y1) / 2 <= r.y1): continue
                        s = it['s']; ox = X - 3 * s
                        mp = lambda x, y: (ox + (x - r.x0) * s, it['y'] + (y - r.y0) * s)
                        a0 = mp(R.x0, R.y0); a1 = mp(R.x1, R.y1)
                        pg.draw_rect(fitz.Rect(a0, a1), color=None, fill=(1, 1, 1), overlay=True)
                        size = pt['size'] * s * 0.98
                        if pt.get('fit'):
                            wmax = (pt['x1'] - pt['x']) * s
                            w = font(pt['font']).text_length(pt['text'], size)
                            if w > wmax: size *= wmax / w
                        bx, by = mp(pt['x'], pt['base'])
                        if pt['align'] == 'c':
                            bx = (mp(pt['x'], 0)[0] + mp(pt['x1'], 0)[0]) / 2; al = 'c'
                        else: al = 'l'
                        text(pg, bx, by, pt['text'], pt['font'], size, (0, 0, 0), al)
if __name__ == '__main__':
    import frame
    frame.CHARS |= set('리치아카데미 | 고2 이재규T 전국연합학력평가년월 모의고사 10개년 기출 비문학과 문학 1권 2권 MEMO 0123456789')
    out = fitz.open()
    B = QBook(out, 3)
    for k in sys.argv[2:]:
        y, m = k.split('_')
        B.round(k, f'{y}년 {int(m)}월 고2 전국연합학력평가')
    B.render()
    for i, pg in enumerate(out):
        n = B.pno(i)
        if B.pages[i]['kind'] != 'memo':
            header(pg, n, '리치아카데미 | 고2'); footer(pg, n, 999, '고2 모의고사 10개년 기출 비문학과 문학 1권')
    out.subset_fonts()
    out.save(sys.argv[1], garbage=3, deflate=True)
    print('pages', len(out), 'clips', B.slim.n, os.path.getsize(sys.argv[1]) // 1024, 'KB')
