"""문제 1쪽에 목차(회차별 문제·해설 쪽) + 안내 + 학습 기록표를 그린다: out/q.pdf → out/q2.pdf"""
import json, sys
import pymupdf as fitz
M = '/tmp/claude-0/s/210105667323/scratchpad/mg/'
FD = '/usr/share/fonts/truetype/nanum/'
F_SQEB = fitz.Font(fontfile=FD + 'NanumSquareEB.ttf'); F_SQ = fitz.Font(fontfile=FD + 'NanumSquareB.ttf')
F_GT = fitz.Font(fontfile=FD + 'NanumGothic.ttf'); F_GTB = fitz.Font(fontfile=FD + 'NanumGothicBold.ttf')
F_NUM = fitz.Font(fontfile='/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf')
NAVY = (0x29 / 255, 0x33 / 255, 0x4A / 255); BEIGE = (0xBD / 255, 0xA8 / 255, 0x95 / 255)
BEIGE_L = (0xF3 / 255, 0xEE / 255, 0xE9 / 255); INK = (0.07, 0.07, 0.07); GREY = (0.35, 0.35, 0.35)
Q = json.load(open(M + 'out/q.pdf.json')); A = json.load(open(M + 'out/a.pdf.json'))
d = fitz.open(M + 'out/q.pdf'); p = d[0]
def text(x, y, s, font, fs, color=INK, right=False, center=False):
    w = font.text_length(s, fs)
    if right: x -= w
    if center: x -= w / 2
    tw = fitz.TextWriter(p.rect, color=color); tw.append((x, y), s, font=font, fontsize=fs); tw.write_text(p)
    return w
def boxtitle(x0, x1, y, s):
    w = F_SQEB.text_length(s, 12.5)
    cx = (x0 + x1) / 2
    p.draw_rect(fitz.Rect(cx - w / 2 - 10, y - 9, cx + w / 2 + 10, y + 9), color=None, fill=(1, 1, 1))
    text(cx, y + 4.5, s, F_SQEB, 12.5, NAVY, center=True)
def leader(x0, x1, y):
    x = x0
    while x < x1:
        p.draw_circle((x, y), 0.45, color=None, fill=GREY); x += 3.2
# ----- 왼쪽: 목차 -----
L0, L1, T, B = 52.0, 380.0, 206.0, 1030.0
p.draw_rect(fitz.Rect(L0, T, L1, B), color=BEIGE, width=1.0)
boxtitle(L0, L1, T, '<목  차>')
rows = len(Q) + 1
rh = (B - T - 28) / rows
y = T + 22
X_S1 = L1 - 12 - max(F_SQ.text_length(f"해설 p. {x['pages'][0]}", 9.2) for x in A) - 14
for h in Q:
    r = h['plan']
    gen = f"비문학 {r['bi'][2]}  |  문학 {r['po'][2]}, {r['pr'][2]}"
    a = next(x for x in A if x['no'] == h['no'])
    bl = y + rh / 2 + 1
    w = text(L0 + 12, bl, f"[{h['no']}회차]", F_SQEB, 11.5, NAVY)
    text(L0 + 14 + 52, bl - 0.2, gen, F_SQ, 8.6, GREY)
    gw = F_SQ.text_length(gen, 8.6)
    s2 = f"해설 p. {a['pages'][0]}"; s1 = f"p. {h['pages'][0]}"
    text(L1 - 12, bl, s2, F_SQ, 9.2, NAVY, right=True)
    x_s1 = X_S1
    text(x_s1, bl, s1, F_NUM, 11, INK, right=True)
    leader(L0 + 66 + gw + 6, x_s1 - F_NUM.text_length(s1, 11) - 5, bl - 3)
    y += rh
bl = y + rh / 2 + 1
text(L0 + 12, bl, '[빠른 정답]', F_SQEB, 11.5, NAVY)
s1 = f"p. {A[0]['pages'][0] - 1}"
text(X_S1, bl, s1, F_NUM, 11, INK, right=True)
leader(L0 + 12 + F_SQEB.text_length('[빠른 정답]', 11.5) + 8, X_S1 - F_NUM.text_length(s1, 11) - 5, bl - 3)
# ----- 오른쪽: 안내 -----
R0, R1 = 402.0, 731.0
NOTES = [
    '이 과제장은 하루에 1회차씩 풀 수 있도록 비문학 1지문, 문학 2지문(운문 1, 산문 1), 문법 3문항으로 구성한 미니모의고사 15회분입니다.',
    '회차마다 25분을 재고 실제 시험처럼 한 번에 풀어 보세요. 시간이 모자랐다면 어느 지문에서 시간을 많이 썼는지 적어 두세요.',
    '채점한 뒤에는 틀린 문항뿐 아니라 맞힌 문항의 해설도 읽고, 정답의 근거를 지문에서 다시 찾아 표시해 보세요.',
    '문법은 회차마다 서로 다른 단원(음운, 단어, 어휘, 문장, 담화, 어문 규범, 사전 활용)에서 3문항을 골랐습니다.',
]
FS, PITCH = 10.2, 19.0
def wrap(s, width, first_w):
    words = s.split(' '); lines = []; cur = ''
    for wd in words:
        t = wd if not cur else cur + ' ' + wd
        lim = first_w if not lines else width
        if F_GT.text_length(t, FS) <= lim: cur = t
        else: lines.append(cur); cur = wd
    lines.append(cur); return lines
NT = T; y = NT + 26
mark = '※ '; mw = F_GT.text_length(mark, FS)
inner = R1 - R0 - 28
for n in NOTES:
    ls = wrap(n, inner - mw, inner - mw)
    for i, l in enumerate(ls):
        if i == 0: text(R0 + 14, y, mark, F_GTB, FS, NAVY)
        text(R0 + 14 + mw, y, l, F_GT, FS)
        y += PITCH
    y += 8
NB = y + 4
p.draw_rect(fitz.Rect(R0, NT, R1, NB), color=BEIGE, width=1.0)
boxtitle(R0, R1, NT, '<안  내>')
# ----- 오른쪽: 학습 기록표 -----
KT = NB + 28
p.draw_rect(fitz.Rect(R0, KT, R1, B), color=BEIGE, width=1.0)
boxtitle(R0, R1, KT, '<학습 기록표>')
tx0, tx1 = R0 + 14, R1 - 14; ty = KT + 20
cols = [('회차', 58), ('학습일', 84), ('풀이 시간', 74), ('맞힌 개수', 85)]
sc = (tx1 - tx0) / sum(w for _, w in cols)
cw = [w * sc for _, w in cols]
rh2 = (B - 14 - ty) / (len(Q) + 1)
x = tx0
for (lab, _), w in zip(cols, cw):
    p.draw_rect(fitz.Rect(x, ty, x + w, ty + rh2), color=BEIGE, fill=BEIGE_L, width=0.6)
    text(x + w / 2, ty + rh2 / 2 + 3.6, lab, F_SQEB, 9.8, NAVY, center=True); x += w
for i, h in enumerate(Q):
    yy = ty + (i + 1) * rh2; x = tx0
    nq = len(h['items'])
    vals = [f"{h['no']}회차", '월      일', '분', f'/ {nq}']
    for j, (v, w) in enumerate(zip(vals, cw)):
        p.draw_rect(fitz.Rect(x, yy, x + w, yy + rh2), color=BEIGE, fill=BEIGE_L if j == 0 else None, width=0.6)
        if j == 0: text(x + w / 2, yy + rh2 / 2 + 3.4, v, F_SQ, 9.5, NAVY, center=True)
        else: text(x + w - 12, yy + rh2 / 2 + 3.4, v, F_SQ, 9.2, GREY, right=True)
        x += w
d.save(M + 'out/q2.pdf', garbage=3, deflate=True)
print('toc ok')
