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


def words(cs):
    ws, cur = [], []
    for c in cs:
        if c['c'] in ' 　\xa0':
            if cur:
                ws.append(cur); cur = []
        else:
            cur.append(c)
    if cur:
        ws.append(cur)
    return [dict(x0=min(c['o'] for c in w), x1=max(c['x1'] for c in w), t=''.join(c['c'] for c in w)) for w in ws]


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


def plan(d, strips, isnum):
    """strips: 발문 줄 Strip 목록 → 고친 줄 수. Strip.chunks에 [(쪽, 원본 자름 상자, 놓을 x, 기준선 맞춤 dy, 출처 띠)]"""
    import fitz
    L = [line_chars(d, s.p, s.clip) for s in strips]
    W = [words(cs) for cs in L]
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
        if r[0] and len(wb) >= 2:
            rest = wb[1:]
            if last:
                sh = Lb - rest[0]['x0']
                rb = ([w['x0'] + sh for w in rest], 1.0, None, None)
            else:
                rb = _place(rest, Lb, R2, False)
            if rb[0] and r[1] > 0:
                cand.append((abs(math.log(r[1])) + (abs(math.log(rb[1])) if rb[1] else 0), 'up', r, rb))
        # 내리기
        piece = wa[-1]; pw = piece['x1'] - piece['x0']
        if len(wa) >= 3:
            r2 = _place(wa[:-1], La, R, k0)
            if r2[0] and last and R2 + pw <= R + .5:
                cand.append((abs(math.log(r2[1])) if r2[1] and r2[1] > 0 else 9, 'down', r2, None))
        if not cand:
            i += 1; continue
        cand.sort(key=lambda c: c[0])
        score, kind, r, rb = cand[0]
        if score > 1.0:          # 칸 폭이 너무 바뀌면(약 2.7배 이상·0.37배 이하) 손대지 않음
            i += 1; continue
        sa, sb = strips[i], strips[i + 1]
        if kind == 'up':
            xs, _, s_new, gaps = r
            ch = [(sa.p, fitz.Rect(c0, sa.clip.y0, c1, sa.clip.y1), c0 + dx, 0, sa) for c0, c1, dx in chunks_for(wa, xs, gaps, s_new, sa.clip, k0)]
            # 붙일 조각: 윗줄 마지막 낱말 바로 뒤
            fx = xs[-1] + (wa[-1]['x1'] - wa[-1]['x0'])
            fa = frag['x0'] - .4; fb = frag['x1'] + min(.4, (wb[1]['x0'] - frag['x1']) / 2)
            ch.append((sb.p, fitz.Rect(fa, sb.clip.y0, fb, sb.clip.y1), fx - (frag['x0'] - fa), (base_a - sa.clip.y0) - (base_b - sb.clip.y0), sb))
            sa.chunks = ch
            rest = wb[1:]
            nx, _, s2, g2 = rb
            if s2 is None:
                g2 = [rest[j + 1]['x0'] - rest[j]['x1'] for j in range(len(rest) - 1)]
                s2 = None
            cb = []
            for j, w in enumerate(rest):
                c0 = (w['x0'] - .4) if j == 0 else (w['x0'] - (min(g2[j - 1], s2) if s2 is not None else g2[j - 1]) / 2)
                c1 = sb.clip.x1 if j == len(rest) - 1 else w['x1'] + (min(g2[j], s2) if s2 is not None else g2[j]) / 2
                cb.append((sb.p, fitz.Rect(c0, sb.clip.y0, c1, sb.clip.y1), c0 + nx[j] - w['x0'], 0, sb))
            sb.chunks = cb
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
        fixed += 1
        L[i + 1] = None  # 다음 줄은 이미 고쳤으니 그 줄 끝은 보지 않음
        i += 2
    return fixed
