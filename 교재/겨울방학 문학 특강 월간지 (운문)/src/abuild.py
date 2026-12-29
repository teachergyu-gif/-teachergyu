"""해설 파트: 원본 해설 블록을 잘라 번호만 바꿔 붙임. 첫 쪽 위에 전체 빠른 정답 표, 그 아래부터 1번 해설"""
import sys, json
M = '/tmp/claude-0/s/210105667323/scratchpad/mg/'
sys.path.insert(0, M + 'tools'); sys.path.insert(0, M)
import pymupdf as fitz
import excomp as E
items = json.load(open('out/items.json'))
QA = json.load(open(M + 'Q_M.json'))
p0 = int(sys.argv[1])
class Comp(E.Comp):
    top2 = None
    def next_col(self):
        if self.col == 0 and self.top2 is not None and len(self.out) == 1:
            self.close_col(); self.col = 1; self.y = self.top2; self.start_col()
        else: super().next_col()
def quick(C):
    p = C.page; x0, x1 = 60.0, 711.0; y = E.TOP + 4
    p.draw_rect(fitz.Rect(x0, y, x1, y + 28), color=None, fill=E.NAVY)
    tw = fitz.TextWriter(p.rect, color=(1, 1, 1)); tw.append((x0 + 12, y + 20), '빠른 정답', font=E.F_SQEB, fontsize=15); tw.write_text(p)
    y += 38
    per = 15; cw = (x1 - x0) / per; rh = 19.0; nw = 23.0
    for i, it in enumerate(items):
        r, c = divmod(i, per); cx, cy = x0 + c * cw, y + r * rh
        p.draw_rect(fitz.Rect(cx, cy, cx + nw, cy + rh), color=E.BEIGE, fill=E.BEIGE_L, width=0.6)
        p.draw_rect(fitz.Rect(cx + nw, cy, cx + cw, cy + rh), color=E.BEIGE, fill=None, width=0.6)
        tw = fitz.TextWriter(p.rect, color=E.NAVY); s = str(it['no']); w = E.F_SQ.text_length(s, 9)
        tw.append((cx + nw / 2 - w / 2, cy + 12.8), s, font=E.F_SQ, fontsize=9); tw.write_text(p)
        a = QA[str(it['sq'])]; tw = fitz.TextWriter(p.rect, color=E.INK); w = E.F_GT.text_length(a, 11)
        tw.append((cx + nw + (cw - nw - w) / 2, cy + 13.6), a, font=E.F_GT, fontsize=11); tw.write_text(p)
    rows = (len(items) + per - 1) // per
    return y + rows * rh
def build(extra=None):
    C = Comp(p0); C.extra = extra or {}
    C.new_page()
    yb = quick(C)
    C.top2 = yb + E.TITLE_GAP
    C.page.draw_line((385.5, yb + 14), (385.5, 1034), color=(0.067,) * 3, width=0.8)
    C.y = yb; C.after_title = True
    for it in items:
        u = E.put_src(C, 'M', it['sq'], it['no'])
        assert u['ans'] == QA[str(it['sq'])], it
    C.mark_last = True; C.close_col()
    return C
C1 = build()
C = build(E.extras(C1.colinfo))
C.out.save('out/a.pdf', garbage=3, deflate=True)
for f in C.fixlog: print('FIX', f)
print('pages', len(C.out))
