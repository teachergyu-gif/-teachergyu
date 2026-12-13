"""레벨테스트 PDF 교정: 줄 안 띄어쓰기 고치기(양쪽 맞춤 다시), 글자 바꾸기·넣기(같은 문서의 같은 글꼴 글자를 잘라 옮김),
8번 <보기> 그림 넣기(7·8번을 올려 자리 마련)."""
import sys, statistics
import fitz

SRC, OUT = sys.argv[1], sys.argv[2]
S = fitz.open(SRC)
D = fitz.open()
D.insert_pdf(S)

# 옮겨 쓸 글자(쪽 번호 1부터, 글자 상자)
GL = {
    '*': (5, fitz.Rect(141.8, 257.6, 145.8, 267.4)),
    '”': (6, fitz.Rect(201.9, 491.6, 205.3, 501.4)),
    '빛': (5, fitz.Rect(163.6, 659.4, 171.3, 669.2)),
}


import re

ORIG = {i: D[i].get_contents()[0] for i in range(len(D))}       # 원래 내용 스트림(한 쪽에 하나)
CMX, CMY = 0.119935, 0.119869


def kill(pg, rect):
    """원래 내용 스트림에서 글자 시작점이 rect 안에 있는 TJ만 비운다(나머지는 그대로 둠)"""
    x = ORIG[pg - 1]
    s = D.xref_stream(x).decode('latin1')
    n = 0

    def f(m):
        nonlocal n
        t = re.search(r'([-\d.]+) ([-\d.]+) Tm', m.group(0))
        px, py = float(t.group(1)) * CMX, float(t.group(2)) * CMY
        if rect.x0 <= px <= rect.x1 and rect.y0 <= py <= rect.y1:
            n += 1
            return re.sub(r'\[[^\]]*\]TJ', '[]TJ', m.group(0))
        return m.group(0)
    s = re.sub(r'BT\n.*?ET', f, s, flags=re.S)
    D.update_stream(x, s.encode('latin1'))
    return n


VEC = {}


def vec(pg):
    """글자를 선으로 바꾼 쪽(텍스트 없음): 새로 넣는 글자에 쓰고, 텍스트는 따로 투명하게 넣는다"""
    if pg not in VEC:
        svg = S[pg - 1].get_svg_image(text_as_path=True)
        VEC[pg] = fitz.open('pdf', fitz.open('svg', svg.encode()).convert_to_pdf())
    return VEC[pg]


def ghost(page, x, base, t, w=None):
    """찾기·복사용 투명 글자(w: 이 폭에 맞춰 크기 조절)"""
    fs = 7.9
    if w:
        fs = max(4.0, min(12.0, 7.9 * w / fitz.get_text_length(t, fontname='korea', fontsize=7.9)))
    page.insert_text((x, base), t, fontname='korea', fontsize=fs, render_mode=3)


def restroke(pg, old, new):
    """원래 내용 스트림의 선 하나(문자열 그대로)를 바꾼다"""
    x = ORIG[pg - 1]
    s = D.xref_stream(x).decode('latin1')
    assert s.count(old) == 1, old
    D.update_stream(x, s.replace(old, new).encode('latin1'))


def chars_of(pg, y0, xhint=None):
    p = S[pg - 1]
    for b in p.get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            if abs(l['bbox'][1] - y0) < 1.0 and (xhint is None or l['bbox'][0] <= xhint <= l['bbox'][2]):
                cs = [dict(c=c['c'], r=fitz.Rect(c['bbox']), o=c['origin']) for s in l['spans'] for c in s['chars']]
                lb = fitz.Rect(l['bbox'])
                lb.base = cs[0]['o'][1]
                return cs, lb
    raise SystemExit(f'line not found {pg} {y0}')


def show(page, spg, clip, x, y, v=False):
    """원본 쪽 spg의 clip 부분을 (x, y) 왼위에 같은 크기로(v: 선으로 바꾼 쪽에서)"""
    page.show_pdf_page(fitz.Rect(x, y, x + clip.width, y + clip.height), vec(spg) if v else S, 0 if v else spg - 1, clip=clip)


def relayout(pg, y0, ops, justify, xhint=None, ul=None):
    """ops: [('delsp', i) 글자 i 앞 띄어쓰기 지움, ('addsp', i) 넣음, ('ins', i, 글자) 글자 i 앞(끝이면 len)에 넣음]
    i는 공백을 뺀 글자 순번"""
    cs, lb = chars_of(pg, y0, xhint)
    items, sp = [], False
    for k, c in enumerate(cs):
        if c['c'] == ' ':
            sp = True
            continue
        if items and c['r'].x0 - items[-1]['r'].x1 > 1.0:
            sp = True
        items.append(dict(c=c['c'], r=c['r'], sp=sp, src=pg))
        sp = False
    ls = statistics.median([b['r'].x0 - a['r'].x1 for a, b in zip(items, items[1:]) if not b['sp']])
    gaps0 = [b['r'].x0 - a['r'].x1 for a, b in zip(items, items[1:]) if b['sp']]
    gnat = statistics.median(gaps0) if gaps0 else 3.0
    for op in sorted(ops, key=lambda o: -o[1]):
        if op[0] == 'delsp':
            items[op[1]]['sp'] = False
        elif op[0] == 'addsp':
            items[op[1]]['sp'] = True
        elif op[0] == 'ins':
            g = GL[op[2]]
            items.insert(op[1], dict(c=op[2], r=g[1], sp=False, src=g[0], new=True))
    # 낱말 묶기
    words = []
    for it in items:
        if it['sp'] or not words:
            words.append([it])
        else:
            words[-1].append(it)
    # 낱말 안 배치(원본 자리 상대값 유지, 넣은 글자는 앞 글자 끝 + 자간)
    W = []
    for w in words:
        xs, x = [], 0.0
        for j, it in enumerate(w):
            if j == 0:
                x = 0.0
            else:
                pv = w[j - 1]
                if not pv.get('new') and not it.get('new') and pv['src'] == it['src'] and it['r'].x0 - pv['r'].x1 <= 1.0:
                    x = xs[-1] + (it['r'].x0 - pv['r'].x0)
                else:
                    x = xs[-1] + pv['r'].width + ls
            xs.append(x)
        W.append((w, xs, xs[-1] + w[-1]['r'].width))
    L = items[0]['r'].x0 if not items[0].get('new') else lb.x0
    R = max(c['r'].x1 for c in cs if c['c'] != ' ')
    tot = sum(wd for _, _, wd in W)
    if justify and len(W) > 1:
        g = (R - L - tot) / (len(W) - 1)
        gaps = [g] * (len(W) - 1)
    else:
        # 원본 칸 그대로(지운 칸은 없애고, 새 칸은 보통 칸)
        gaps = []
        for w, _, _ in W[1:]:
            f = w[0]
            pv = items[items.index(f) - 1]
            if not f.get('new') and not pv.get('new') and f['r'].x0 - pv['r'].x1 > 1.0:
                gaps.append(f['r'].x0 - pv['r'].x1)
            else:
                gaps.append(gnat)
    print(f'  p{pg} y{y0:.0f}: 낱말 {len(W)}, 칸 {min(gaps) if gaps else 0:.2f}~{max(gaps) if gaps else 0:.2f} (원래 보통 {gnat:.2f})')
    page = D[pg - 1]
    kill(pg, fitz.Rect(lb.x0 - 1, lb.y0, lb.x1, lb.y1))
    x = L
    for k, (w, xs, wd) in enumerate(W):
        # 원본에서 이어진 글자 묶음(run)은 한 번에 옮긴다
        runs = []
        for it, ox in zip(w, xs):
            if runs and not it.get('new') and not runs[-1][-1][0].get('new') and runs[-1][-1][0]['src'] == it['src'] \
                    and items.index(it) == items.index(runs[-1][-1][0]) + 1 \
                    and it['r'].x0 - runs[-1][-1][0]['r'].x1 <= 1.0:
                runs[-1].append((it, ox))
            else:
                runs.append([(it, ox)])
        for run in runs:
            f, fx = run[0]; l_, lx = run[-1]
            if f.get('new'):
                g = f['r']
                clip = fitz.Rect(g.x0 + .15, g.y0, g.x1 - .35, g.y1)
                show(page, f['src'], clip, x + fx + .15, lb.y0, True)
                continue
            a = f['r'].x0
            ia, iz = items.index(f), items.index(l_)
            z = l_['r'].x1
            # 원본에서 바로 붙은 이웃 글자 획이 잘려 들어오지 않게
            nb = [c['r'] for c in cs if c['c'] != ' ']
            jz = nb.index(l_['r'])
            if jz + 1 < len(nb) and nb[jz + 1].x0 < z:
                z = nb[jz + 1].x0 - .02
            ja = nb.index(f['r'])
            if ja > 0 and nb[ja - 1].x1 > a:
                a = nb[ja - 1].x1 + .02
            clip = fitz.Rect(a, lb.y0 - 1.2, z, lb.y1 + 1.2)
            show(page, pg, clip, x + fx + (a - f['r'].x0), lb.y0 - 1.2, True)
        for it, ox in zip(w, xs):
            it['nx'] = x + ox
        x += wd + (gaps[k] if k < len(gaps) else 0)
    txt = ' '.join(''.join(it['c'] for it in w) for w, _, _ in W)
    ghost(page, L, lb.base, txt, x - L)
    if ul:          # 밑줄: (스트림 속 원래 선, 첫 글자 순번, 끝 글자 순번) → 새 자리로
        old, i0, i1 = ul
        a, b = items[i0], items[i1]
        x0 = a['nx']
        x1 = b['nx'] + b['r'].width
        y = old.split()[1]
        restroke(pg, old, f'{x0:.6f} {y} m {x1:.6f} {y} l')
        print(f'    밑줄 {x0:.1f}~{x1:.1f}')


def replace_glyph(pg, y0, ch_old, xhint, maker):
    cs, lb = chars_of(pg, y0, xhint)
    t = [c for c in cs if c['c'] == ch_old][0]['r']
    page = D[pg - 1]
    nb = [c['r'] for c in cs if c['c'] != ' ']
    k = nb.index(t)
    kill(pg, fitz.Rect(lb.x0 - 1, lb.y0, lb.x1, lb.y1))
    # 바꿀 글자 앞뒤는 원래 자리에 그대로(이웃 글자 상자에 닿지 않게 잘라서)
    a = fitz.Rect(lb.x0 - 1, lb.y0 - 1.2, t.x0 - .02, lb.y1 + 1.2)
    b = fitz.Rect(t.x1 + .02, lb.y0 - 1.2, lb.x1 + 1, lb.y1 + 1.2)
    for c in (a, b):
        show(page, pg, c, c.x0, c.y0, True)
    print(f'  p{pg}: {ch_old} 바꿈')
    maker(page, t)
    new = maker.__doc__.strip()[0]
    txt, px = '', None
    for c in cs:
        if c['c'] == ' ':
            continue
        if px is not None and c['r'].x0 - px > 1.0:
            txt += ' '
        txt += new if c['r'] == t else c['c']
        px = c['r'].x1
    ghost(page, lb.x0, lb.base, txt, lb.width)


def glyph_bit(page, t):
    """빛"""
    spg, g = GL['빛']
    show(page, spg, fitz.Rect(g.x0 + .25, g.y0, g.x0 + 7.35, g.y1), t.x0 + .25, t.y0, True)


def glyph_bak(page, t):
    """박 = 막(받침 ㄱ·ㅏ) + 반의 첫소리 ㅂ"""
    mak = fitz.Rect(177.8636, 503.2101, 185.6114, 512.9913)      # 3쪽 '막'
    ban = fitz.Rect(473.1436, 694.5210, 480.8914, 704.3022)      # 6쪽 '반'
    show(page, 3, fitz.Rect(mak.x0 + .25, mak.y0, mak.x0 + 7.35, mak.y1), t.x0 + .25, t.y0, True)
    page.draw_rect(fitz.Rect(t.x0 + .2, t.y0, t.x0 + 4.3, t.y0 + 6.1), color=None, fill=(1, 1, 1))
    show(page, 6, fitz.Rect(ban.x0 + .2, ban.y0, ban.x0 + 4.3, ban.y0 + 6.1), t.x0 + .2, t.y0, True)


# ── 3쪽 지문: 띄어쓰기 지우기(양쪽 맞춤 줄)
relayout(3, 555.1, [('delsp', 23)], True, 100)           # 놀라 운 → 놀라운
relayout(3, 645.9, [('delsp', 13)], True, 100)           # 사막 개미는(먹이를 찾을 때까지)
relayout(3, 684.7, [('delsp', 22)], True, 100)           # 이 기준을 정하기 위해 사막 개미는
# ── 4쪽
relayout(4, 633.4, [('addsp', 24)], True, 100)           # 여러가/지를 → 여러 가/지를
relayout(4, 479.6, [('delsp', 6)], False, 400)           # [물음] 평면 거울 → 평면거울
# ── 5쪽
relayout(5, 141.0, [('addsp', 5)], False, 100)           # 겨울지나 → 겨울 지나
relayout(5, 270.5, [('ins', 10, '*')], False, 100)       # 한중진미(閒中眞味)*를
replace_glyph(5, 516.8, '빋', 150, glyph_bit)           # 봄빋 → 봄빛
replace_glyph(5, 672.3, '바', 120, glyph_bak)           # 소바하고 → 소박하고
# ── 6쪽
relayout(6, 673.7, [('ins', 26, '”')], False, 100)       # 위급하다 하더이다.”
relayout(6, 608.8, [('delsp', 22)], True, 100)           # 불문 곡직 → 불문곡직
relayout(6, 214.3, [('delsp', 27)], True, 450)           # 내 어 → 내어
relayout(6, 552.0, [('ins', 11, '*')], True, 450)        # 환자(宦者)*로
relayout(6, 707.5, [('ins', 2, '*')], True, 450)         # 반수기앙(反受其殃)* 하옵고
# ── 7쪽
relayout(7, 223.8, [('delsp', 7)], True, 400)            # 결과로 도 → 결과로도
# ── 목록 밖 원본 오류(띄어쓰기)
relayout(6, 538.9, [('delsp', 10)], True, 400)           # 태산 같이 믿으시나 → 태산같이(조사)
relayout(7, 350.5, [('delsp', 22)], True, 400)           # 영웅 소설 → 영웅소설(<보기>와 같게)
relayout(8, 701.0, [('delsp', 9), ('delsp', 10)], False, 100,
         ul=('152.198000 129.578000 m 183.261000 129.578000 l', 9, 11))   # ㉤ 몇 만 년 → ㉤몇만 년


# ── 3쪽 8번: 7번을 25pt, 8번을 38pt 올리고 <보기> 상자 안 글 아래에 그림(높이 FH)
def fig8():
    page = D[2]
    U7, U8, FH = 25.0, 38.0, 46.0
    X0, X1 = 300.0, 545.0
    print('  3쪽 오른단 글 조각', kill(3, fitz.Rect(X0, 280, X1, 752)))
    page.draw_rect(fitz.Rect(X0 + .5, 280, X1, 752), color=None, fill=(1, 1, 1))
    show(page, 3, fitz.Rect(X0, 280, X1, 412), X0, 280 - U7)                 # 7번
    show(page, 3, fitz.Rect(X0, 468, X1, 613.5), X0, 468 - U8)              # 8번 발문 ~ <보기> 글
    show(page, 3, fitz.Rect(X0, 613.5, X1, 745), X0, 613.5 - U8 + FH)       # <보기> 밑변 ~ 선지
    ya, yb = 613.5 - U8, 613.5 - U8 + FH
    for xv in (313.152, 529.395):                                            # 상자 옆선 잇기
        page.draw_line((xv, ya - .2), (xv, yb + .2), color=(0, 0, 0), width=.24)
    # 직사각형 상자: 모서리 A(왼위) B(오른위) C(오른아래) D(왼아래) → A와 C가 대각선
    cx, w, h = (313.152 + 529.395) / 2, 96.0, 30.0
    top = ya + 7.0
    r = fitz.Rect(cx - w / 2, top, cx + w / 2, top + h)
    page.draw_rect(r, color=(0, 0, 0), width=.6)
    # 글자 A·B·C·D: 8번 <보기> 글 'A, B, C, D'(549.8 줄)의 글자를 옮겨 씀
    cs, lb = chars_of(3, 549.8, 400)
    pos = {}
    for c in cs:
        if c['c'] in 'ABCD' and c['c'] not in pos and c['r'].x0 > 380:
            pos[c['c']] = c['r']
    for ch, (px, py, ha) in {'A': (r.x0, r.y0, 'l'), 'B': (r.x1, r.y0, 'r'), 'C': (r.x1, r.y1, 'r'), 'D': (r.x0, r.y1, 'l')}.items():
        g = pos[ch]
        clip = fitz.Rect(g.x0 + .1, g.y0, g.x1 - .35, g.y1)
        gw = clip.width
        gx = px - gw - 2.2 if ha == 'l' else px + 2.2
        gy = py - (g.y1 - g.y0) / 2 - .6
        show(page, 3, clip, gx, gy, True)
        ghost(page, gx, gy + (lb.base - lb.y0), ch)
    return r


fr = fig8()
print('  8번 그림', fr)
D.save(OUT, garbage=4, deflate=True)
print('ok', OUT)
