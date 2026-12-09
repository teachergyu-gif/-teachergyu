"""문제 발문 줄바꿈 다듬기.
원본 발문에서 낱말(어간·어미)이 줄 끝에서 갈라진 곳을 찾아, 원본 글자 모양은 그대로 둔 채
낱말 조각(벡터)을 옮긴다.
- 올리기: 아랫줄 첫 조각(예: '로')을 윗줄 끝에 붙이고 윗줄 띄어쓰기 폭을 줄인다
- 내리기: 윗줄 끝 조각(예: '내')을 아랫줄 앞에 붙이고 윗줄 띄어쓰기 폭을 넓힌다
둘 중 띄어쓰기 폭이 덜 바뀌는 쪽을 쓴다. 줄 끝(오른끝)은 원본과 같게 맞춘다."""
import math

H = lambda c: '가' <= c <= '힣' or c in '㉠㉡㉢㉣㉤㉥ⓐⓑⓒⓓⓔⓕ'


def line_chars(d, p, clip):
    rd = d[p].get_text('rawdict', clip=clip)
    cs = []
    for b in rd['blocks']:
        for l in b.get('lines', []):
            for sp in l['spans']:
                for c in sp['chars']:
                    x0, y0, x1, y1 = c['bbox']
                    if clip.x0 - 1 <= (x0 + x1) / 2 <= clip.x1 + 1:
                        cs.append(dict(c=c['c'], x0=x0, x1=x1, o=c['origin'][0], oy=c['origin'][1]))
    cs.sort(key=lambda c: c['o'])
    return cs


def hspans(d, p, y0, y1):
    """y0~y1 사이 가로 그림(밑줄·낱말 상자)의 x 범위: 이 범위 안의 띄어쓰기는 벌리거나 좁히지 않는다"""
    out = []
    for dr in d[p].get_drawings():
        r = dr['rect']
        if r.y1 < y0 or r.y0 > y1 or r.width < 2:
            continue
        for it in dr['items']:
            if it[0] == 'l' and abs(it[1].y - it[2].y) < .3 and abs(it[1].x - it[2].x) > 2:
                out.append((min(it[1].x, it[2].x), max(it[1].x, it[2].x)))
            elif it[0] in ('re', 'qu') and r.height < 25:
                out.append((r.x0, r.x1))
    return out


def words(cs, spans=()):
    ws, cur = [], []
    for c in cs:
        if c['c'] in ' 　\xa0' and any(a < (c['x0'] + c['x1']) / 2 < b for a, b in spans):
            if cur:
                cur.append(c)      # 밑줄·상자 안 띄어쓰기는 낱말 안으로
            continue
        if c['c'] in ' 　\xa0':
            if cur:
                ws.append(cur); cur = []
        else:
            cur.append(c)
    if cur:
        ws.append(cur)
    out = [dict(x0=min(c['o'] for c in w), x1=max(c['x1'] for c in w), t=''.join(c['c'] for c in w)) for w in ws]
    # 낱말을 감싼 상자·밑줄이 낱말보다 조금 넓으면(상자 옆선) 낱말 범위를 그만큼 넓힌다 — 옮길 때 옆선이 잘리지 않게
    for w in out:
        for a, b in spans:
            if a < w['x1'] and b > w['x0'] and (b - a) < (w['x1'] - w['x0']) + 8:
                w['x0'] = min(w['x0'], a - .3); w['x1'] = max(w['x1'], b + .3)
    return out


def _place(ws, left, right, fixed_k0, extra=None):
    """낱말 ws(원본 위치)를 left~right에 양쪽 맞춤으로 다시 놓는다 → 새 x0 목록, 새 칸 폭 비율"""
    wid = [w['x1'] - w['x0'] for w in ws]
    gaps = [ws[j + 1]['x0'] - ws[j]['x1'] for j in range(len(ws) - 1)]
    k0 = 1 if fixed_k0 and gaps else 0
    nadj = len(gaps) - k0
    if nadj <= 0:
        return None, None
    tot = sum(wid) + (extra or 0) + (gaps[0] if k0 else 0)
    s_new = (right - left - tot) / nadj
    s_old = sum(gaps[k0:]) / nadj
    xs, x = [], left
    for j, w in enumerate(ws):
        xs.append(x)
        x += wid[j]
        if j < len(gaps):
            x += gaps[j] if (j == 0 and k0) else s_new
    return xs, (s_new / s_old if s_old > 0 else None), s_new, gaps


def chunks_for(ws, newx, gaps, s_new, clip, k0):
    """낱말마다 자를 범위(원본)와 옮길 거리. 경계는 칸 가운데(칸이 줄면 줄어든 칸의 반)"""
    out = []
    for j, w in enumerate(ws):
        if j == 0:
            a = clip.x0
        else:
            g = gaps[j - 1]; gn = g if (j == 1 and k0) else s_new
            a = w['x0'] - min(g, max(gn, 0)) / 2
        if j == len(ws) - 1:
            b = clip.x1
        else:
            g = gaps[j]; gn = g if (j == 0 and k0) else s_new
            b = w['x1'] + min(g, max(gn, 0)) / 2
        out.append((a, b, newx[j] - w['x0']))
    return out


def plan(d, strips, isnum, tail=None):
    """strips: 발문 줄 Strip 목록 → 고친 줄 수. Strip.chunks에 [(쪽, 원본 자름 상자, 놓을 x, 기준선 맞춤 dy, 출처 띠)]
    tail: 발문 바로 밑의 글자 없는 얇은 띠(마지막 줄 밑줄이 걸림) — 마지막 줄과 똑같이 옮긴다"""
    import fitz
    L = [line_chars(d, s.p, s.clip) for s in strips]
    W = []
    for j, (s, cs) in enumerate(zip(strips, L)):
        y1 = tail.clip.y1 if (tail is not None and j == len(strips) - 1) else s.clip.y1
        W.append(words(cs, hspans(d, s.p, s.clip.y0, y1)))
    fixed = 0
    i = 0
    while i < len(strips) - 1:
        a, b = L[i], L[i + 1]
        if not a or not b or a[-1]['c'] in ' 　' or not H(a[-1]['c']) or not H(b[0]['c']) or len(W[i]) < 3 or not W[i + 1]:
            i += 1; continue
        wa, wb = W[i], W[i + 1]
        last = i + 1 == len(strips) - 1
        k0 = isnum and i == 0 and wa[0]['t'].rstrip('.').isdigit()
        R = wa[-1]['x1']; La = wa[0]['x0']
        R2 = wb[-1]['x1']; Lb = wb[0]['x0']
        base_a = a[-1]['oy']; base_b = b[0]['oy']
        cand = []
        # 올리기
        frag = wb[0]; fw = frag['x1'] - frag['x0']
        wa_up = wa[:-1] + [dict(x0=wa[-1]['x0'], x1=wa[-1]['x1'] + fw, t=wa[-1]['t'] + frag['t'])]
        r = _place(wa, La, R, k0, extra=fw)
        # 다음 줄도 끝에서 낱말이 갈라졌고 그다음이 마지막 줄이면 두 곳을 함께 고친다:
        #  'down2' = 다음 줄 끝 조각을 마지막 줄로 내림 / 'up2' = 마지막 줄 첫 조각을 다음 줄 끝으로 올림
        chain = bool(not last and i + 2 == len(strips) - 1 and L[i + 2] and len(wb) >= 3 and
                     b[-1]['c'] not in ' 　' and H(b[-1]['c']) and H(L[i + 2][0]['c']) and W[i + 2])
        if r[0] and len(wb) >= 2 and r[1] > 0:
            c1 = abs(math.log(r[1]))
            if not chain:
                rest = wb[1:]
                if last:
                    sh = Lb - rest[0]['x0']
                    rb = ([w['x0'] + sh for w in rest], 1.0, None, None)
                else:
                    rb = _place(rest, Lb, R2, False)
                if rb[0]:
                    cand.append((c1 + (abs(math.log(rb[1])) if rb[1] else 0), 'up', r, rb))
            else:
                wc = W[i + 2]
                piece2 = wb[-1]; pw2 = piece2['x1'] - piece2['x0']
                rb = _place(wb[1:-1], Lb, R2, False)
                if rb[0] and rb[1] and rb[1] > 0 and wc[-1]['x1'] + pw2 <= R2 + .5:
                    cand.append((c1 + abs(math.log(rb[1])), 'down2', r, rb))
                frag3 = wc[0]; f3w = frag3['x1'] - frag3['x0']
                rb = _place(wb[1:], Lb, R2, False, extra=f3w)
                if rb[0] and rb[1] and rb[1] > 0 and len(wc) >= 2:
                    cand.append((c1 + abs(math.log(rb[1])), 'up2', r, rb))
        # 내리기
        piece = wa[-1]; pw = piece['x1'] - piece['x0']
        if len(wa) >= 3:
            r2 = _place(wa[:-1], La, R, k0)
            if r2[0] and last and R2 + pw <= R + .5:
                cand.append((abs(math.log(r2[1])) if r2[1] and r2[1] > 0 else 9, 'down', r2, None))
        # 세 줄 발문: 윗줄 끝 조각을 다음 줄로 내리고, 다음 줄 끝 낱말 하나를 마지막 줄 앞으로 민다(다음 줄 끝은 온전한 낱말)
        if len(wa) >= 3 and not last and i + 2 == len(strips) - 1 and L[i + 2] and W[i + 2] and len(wb) >= 3 \
                and not (b[-1]['c'] not in ' 　' and H(b[-1]['c']) and H(L[i + 2][0]['c'])):
            r2 = _place(wa[:-1], La, R, k0)
            mid = wb[:-1]
            gb = [mid[j + 1]['x0'] - mid[j]['x1'] for j in range(len(mid) - 1)]
            s_old = sum(gb) / len(gb) if gb else 0
            wid = (piece_w := wa[-1]['x1'] - wa[-1]['x0']) + sum(w['x1'] - w['x0'] for w in mid)
            s_new = (R2 - Lb - wid) / (len(mid) - 1) if len(mid) > 1 else 0   # 내린 조각은 첫 낱말에 붙음
            wc = W[i + 2]; mv = wb[-1]; mvw = mv['x1'] - mv['x0']
            gc = [wc[j + 1]['x0'] - wc[j]['x1'] for j in range(len(wc) - 1)]
            s_c = sum(gc) / len(gc) if gc else s_old
            if r2[0] and r2[1] and r2[1] > 0 and s_old > 0 and s_new > 0 and wc[-1]['x1'] + mvw + s_c <= R2 + .5:
                cand.append((abs(math.log(r2[1])) + abs(math.log(s_new / s_old)), 'down3', r2, (mid, s_new, mv, mvw, s_c)))
        if not cand:
            i += 1; continue
        cand.sort(key=lambda c: c[0])
        score, kind, r, rb = cand[0]
        two = kind in ('up2', 'down2', 'down3') or (kind == 'up' and not last)
        if score > (1.7 if two else 1.2):   # 칸 폭이 너무 바뀌면(한 줄 약 2.7배 이상·0.37배 이하) 손대지 않음
            i += 1; continue
        sa, sb = strips[i], strips[i + 1]
        if kind in ('up', 'up2', 'down2'):
            xs, _, s_new, gaps = r
            ch = [(sa.p, fitz.Rect(c0, sa.clip.y0, c1, sa.clip.y1), c0 + dx, 0, sa) for c0, c1, dx in chunks_for(wa, xs, gaps, s_new, sa.clip, k0)]
            # 붙일 조각: 윗줄 마지막 낱말 바로 뒤
            fx = xs[-1] + (wa[-1]['x1'] - wa[-1]['x0'])
            fa = frag['x0'] - .4; fb = frag['x1'] + min(.4, (wb[1]['x0'] - frag['x1']) / 2)
            ch.append((sb.p, fitz.Rect(fa, sb.clip.y0, fb, sb.clip.y1), fx - (frag['x0'] - fa), (base_a - sa.clip.y0) - (base_b - sb.clip.y0), sb))
            sa.chunks = ch
            rest = wb[1:-1] if kind == 'down2' else wb[1:]
            nx, _, s2, g2 = rb
            if s2 is None:
                g2 = [rest[j + 1]['x0'] - rest[j]['x1'] for j in range(len(rest) - 1)]
                s2 = None
            cb = []
            for j, w in enumerate(rest):
                c0 = (w['x0'] - .4) if j == 0 else (w['x0'] - (min(g2[j - 1], s2) if s2 is not None else g2[j - 1]) / 2)
                c1 = sb.clip.x1 if j == len(rest) - 1 else w['x1'] + (min(g2[j], s2) if s2 is not None else g2[j]) / 2
                if kind != 'up' and j == len(rest) - 1:
                    c1 = w['x1'] + .4          # 옮긴 조각이 다시 보이지 않게
                cb.append((sb.p, fitz.Rect(c0, sb.clip.y0, c1, sb.clip.y1), c0 + nx[j] - w['x0'], 0, sb))
            sb.chunks = cb
            if kind != 'up':
                sc = strips[i + 2]
                Lc = wc[0]['x0']; base_c = L[i + 2][0]['oy']; base_b2 = b[-1]['oy']
                if kind == 'down2':
                    sc.chunks = [(sb.p, fitz.Rect(piece2['x0'] - .4, sb.clip.y0, piece2['x1'], sb.clip.y1), Lc - .4,
                                  (base_c - sc.clip.y0) - (base_b2 - sb.clip.y0), sb),
                                 (sc.p, fitz.Rect(Lc - .4, sc.clip.y0, sc.clip.x1, sc.clip.y1), Lc - .4 + pw2, 0, sc)]
                else:
                    fx3 = nx[-1] + (rest[-1]['x1'] - rest[-1]['x0'])
                    f3a = frag3['x0'] - .4; f3b = frag3['x1'] + min(.4, (wc[1]['x0'] - frag3['x1']) / 2)
                    sb.chunks.append((sc.p, fitz.Rect(f3a, sc.clip.y0, f3b, sc.clip.y1), fx3 - (frag3['x0'] - f3a),
                                      (base_b2 - sb.clip.y0) - (base_c - sc.clip.y0), sc))
                    r3 = wc[1]['x0']
                    sc.chunks = [(sc.p, fitz.Rect(r3 - .4, sc.clip.y0, sc.clip.x1, sc.clip.y1), Lc - .4, 0, sc)]
        elif kind == 'down3':
            xs, _, s_new, gaps = r
            keep = wa[:-1]
            ch = [(sa.p, fitz.Rect(c0, sa.clip.y0, c1, sa.clip.y1), c0 + dx, 0, sa) for c0, c1, dx in chunks_for(keep, xs, gaps, s_new, sa.clip, k0)]
            p0, rc, dx0, dy0, src = ch[-1]
            ch[-1] = (p0, fitz.Rect(rc.x0, rc.y0, keep[-1]['x1'] + .4, rc.y1), dx0, dy0, src)
            sa.chunks = ch
            mid, s2, mv, mvw, s_c = rb
            piece = wa[-1]; pw = piece['x1'] - piece['x0']
            cb = [(sa.p, fitz.Rect(piece['x0'] - .4, sa.clip.y0, piece['x1'] + .4, sa.clip.y1), Lb - .4,
                   (base_b - sb.clip.y0) - (base_a - sa.clip.y0), sa)]
            x = Lb + pw
            for j, w in enumerate(mid):
                gl = (mid[j]['x0'] - mid[j - 1]['x1']) if j else .8   # 첫 낱말은 붙인 조각 바로 뒤
                gr = (mid[j + 1]['x0'] - w['x1']) if j + 1 < len(mid) else .8
                c0 = w['x0'] - min(gl, s2) / 2
                c1 = w['x1'] + min(gr, s2) / 2
                cb.append((sb.p, fitz.Rect(c0, sb.clip.y0, c1, sb.clip.y1), c0 + (x - w['x0']), 0, sb))
                x += (w['x1'] - w['x0']) + s2
            sb.chunks = cb
            sc = strips[i + 2]
            Lc = W[i + 2][0]['x0']; base_c = L[i + 2][0]['oy']
            sc.chunks = [(sb.p, fitz.Rect(mv['x0'] - .4, sb.clip.y0, mv['x1'] + .4, sb.clip.y1), Lc - .4,
                          (base_c - sc.clip.y0) - (b[-1 if b[-1]['c'].strip() else -2]['oy'] - sb.clip.y0), sb),
                         (sc.p, fitz.Rect(Lc - .4, sc.clip.y0, sc.clip.x1, sc.clip.y1), Lc - .4 + mvw + s_c, 0, sc)]
        else:
            xs, _, s_new, gaps = r
            keep = wa[:-1]
            ch = [(sa.p, fitz.Rect(c0, sa.clip.y0, c1, sa.clip.y1), c0 + dx, 0, sa) for c0, c1, dx in chunks_for(keep, xs, gaps, s_new, sa.clip, k0)]
            # 마지막 칸 오른쪽 자름은 남은 낱말 끝까지만(옮긴 조각이 다시 보이지 않게)
            p0, rc, dx0, dy0, src = ch[-1]
            ch[-1] = (p0, fitz.Rect(rc.x0, rc.y0, keep[-1]['x1'] + .4, rc.y1), dx0, dy0, src)
            sa.chunks = ch
            pa = piece['x0'] - .4; pb = piece['x1']
            cb = [(sa.p, fitz.Rect(pa, sa.clip.y0, pb, sa.clip.y1), Lb - .4, (base_b - sb.clip.y0) - (base_a - sa.clip.y0), sa),
                  (sb.p, fitz.Rect(Lb - .4, sb.clip.y0, sb.clip.x1, sb.clip.y1), Lb - .4 + pw, 0, sb)]
            sb.chunks = cb
        ch2 = kind in ('up2', 'down2', 'down3')
        sl = strips[i + 2] if ch2 else sb          # 마지막 줄
        if tail is not None and (last or ch2):
            # 밑줄 띠: 마지막 줄에서 온 조각은 같은 x로, 윗줄로 올린 조각은 윗줄 밑으로
            for owner in ((sb, sl) if ch2 else (sa, sb)):
                add = []
                for p0, rc, dest, dy, src in owner.chunks:
                    if src is sl:
                        add.append((tail.p, fitz.Rect(rc.x0, tail.clip.y0, rc.x1, tail.clip.y1), dest,
                                    dy + (tail.clip.y0 - sl.clip.y0), tail))
                owner.chunks = owner.chunks + add
            tail.chunks = []      # 밑줄 띠 자체는 그리지 않음(위에서 옮겨 그림)
        fixed += 1 + ch2
        if ch2:
            L[i + 2] = None
            i += 3; continue
        L[i + 1] = None  # 다음 줄은 이미 고쳤으니 그 줄 끝은 보지 않음
        i += 2
    return fixed
