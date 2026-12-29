"""문제 파트: 운문 세트 48개를 원본 월간지 판형 2단 쪽에 다시 배치(문항 번호 1~211, 세트 머리 [a～b] 다시 씀)"""
import sys, json
M = '/tmp/claude-0/s/210105667323/scratchpad/mg/'
sys.path.insert(0, M + 'tools'); sys.path.insert(0, M)
import pymupdf as fitz
import compose as C_
C_.UNITS = json.load(open('units_mon.json'))
# 원본 문항 번호 자리에는 흰 상자로 가린 옛 번호(HY 글꼴)가 글자로 남아 있음: 보이는 번호(LiberationSerif) 글자만 남김
NFIX = 0
for U in C_.UNITS.values():
    for u in U[1:]:
        pre = u['label']['pre']
        if any(c[0].isdigit() and 'Liberation' in c[3] for c in pre[:4]):
            tx = min((c[1][0] for c in pre if c[0].strip() and not (c[0].isdigit() or c[0] == '.')), default=999)
            new = [c for c in pre if not ((c[0].isdigit() or c[0] in '. ') and 'Liberation' not in c[3] and c[1][0] < tx)]
            if len(new) != len(pre): NFIX += 1
            u['label']['pre'] = new
print('num fix', NFIX)
ss = json.load(open(M + 'msets.json'))
SRC_M = C_.DOCS['M']
def first_page(C):
    C.flush()
    p = C.out.new_page(width=C_.W, height=C_.H)
    p.show_pdf_page(fitz.Rect(0, 0, C_.W, 186), SRC_M, 0, clip=fitz.Rect(0, 0, C_.W, 186))   # 원본 1쪽 머리('문학 월간지 · 국어 영역 · 이재규T', 쪽 번호 1)
    p.draw_line((C_.DIV_X, 180), (C_.DIV_X, C_.DIV_Y1), color=(0, 0, 0), width=C_.LW)
    C.page = p; C.col = 0; C.top = C_.TOP1; C.y = C.top
C = C_.Composer(off=0)
first_page(C)
n = 1; items = []
for key, U in C_.UNITS.items():
    a0 = int(key[1:]); s = next(x for x in ss if x['a'] == a0); nq = s['b'] - s['a'] + 1
    C_.put_unit(C, 'M', U[0], head=(n, n + nq - 1), gap=C_.GAP_SET, key=None)
    for j, u in enumerate(U[1:]):
        C_.put_unit(C, 'M', u, n=n + j)
        items.append(dict(no=n + j, sq=a0 + j))
    n += nq
C.flush(C_.CAP_LAST)
C.out.save('out/q.pdf', garbage=3, deflate=True)
json.dump(items, open('out/items.json', 'w'))
print('pages', len(C.out), 'q', n - 1, 'hang', C_.HANG_LOG, 'nolay', C_.NOLAY)
