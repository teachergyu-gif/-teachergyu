"""교육청 문제지 PDF → 문항 단위(세트 머리·지문·문항) 줄 띠(strip) 목록.
사용: python3 ext_q.py raw/2023_06.pdf units/2023_06.json
띠 = 원본 페이지의 한 단(column) 안에서 잉크(글자·선·그림)가 이어진 세로 구간. 띠끼리는 잘라 옮겨도 글자가 잘리지 않는다."""
import sys, re, json, fitz

COLS = None   # 쪽마다 단 구분선으로 정함: [(0, mid), (mid, W)]
PAD = 3.0
VS = {}       # 쪽·단별 세로 선분(상자 옆선·괄호선): (y0, y1, x, 굵기)
NUM_RE = re.compile(r'^\s*(\d{1,2})\s*\.')
SET_RE = re.compile(r'^\s*\[\s*(\d{1,2})\s*[～~∼\-–]\s*(\d{1,2})\s*\]')


def content_box(p):
    """단 구분 세로선(가운데 세로선)의 위·아래 = 본문 영역, x = 가운데."""
    W, H = p.rect.width, p.rect.height
    best = None
    for dr in p.get_drawings():
        r = dr['rect']
        if r.width < 2 and r.height > H * .4 and abs(r.x0 - W / 2) < W * .06:
            if best is None or r.height > best.height:
                best = r
    if best is None:
        return None
    return best.y0, best.y1, best.x0


def page_lines(p):
    """단별로 (y0,y1,x0,text,spans) 줄 목록 + 그림 구간."""
    global COLS
    cb = content_box(p)
    if cb is None:
        return None
    y0c, y1c, mid = cb
    COLS = [(2.0, mid - 1.2), (mid + 1.2, p.rect.width - 2)]
    fl = fitz.TEXTFLAGS_RAWDICT | fitz.TEXT_COLLECT_STYLES
    out = {0: [], 1: []}
    for b in p.get_text('rawdict', flags=fl)['blocks']:
        if b['type'] == 1:
            r = fitz.Rect(b['bbox'])
            for ci, (a, z) in enumerate(COLS):
                if r.x0 >= a - 2 and r.x1 <= z + 2 and y0c - 2 <= (r.y0 + r.y1) / 2 <= y1c + 2:
                    out[ci].append(dict(y0=r.y0, y1=r.y1, x0=r.x0, t='', img=1))
            continue
        for l in b.get('lines', []):
            chars = [dict(c, b=bool(s.get('char_flags', 0) & 32)) for s in l['spans'] for c in s['chars']]
            if not chars:
                continue
            for ci, (a, z) in enumerate(COLS):
                cs = [c for c in chars if a <= (c['bbox'][0] + c['bbox'][2]) / 2 <= z]
                if not cs:
                    continue
                ys0 = min(c['bbox'][1] for c in cs); ys1 = max(c['bbox'][3] for c in cs)
                # 단 구분선 위·아래 끝에 조금 걸친 첫·끝 줄도 넣는다(가운데 높이로 판단)
                if not y0c - 1 <= (ys0 + ys1) / 2 <= y1c + 1:
                    continue
                out[ci].append(dict(y0=ys0, y1=ys1, x0=min(c['bbox'][0] for c in cs),
                                    t=''.join(c['c'] for c in cs), chars=[(c['c'], c['bbox'], c['b']) for c in cs]))
    # 선·도형
    drw = {0: [], 1: []}
    VS.clear(); VS.update({0: [], 1: []})
    for dr in p.get_drawings():
        r = dr['rect']
        if r.width < 2 and r.height > p.rect.height * .4:
            continue                      # 단 구분선
        if r.y1 < y0c - 1 or r.y0 > y1c + 1:
            continue
        soft = len(dr['items']) == 1 and dr['items'][0][0] == 'l' and r.width < 1.5 and r.height > 4
        col = dr.get('color')
        dark = col is not None and min(col) < .8 and (dr.get('stroke_opacity') or 1) > .5
        for ci, (a, z) in enumerate(COLS):
            if r.x0 >= a - 3 and r.x1 <= z + 3:
                drw[ci].append((max(r.y0, y0c), min(r.y1, y1c), r.x0, soft))
                if soft and dark:
                    # 원본 단 맨 위·아래(구분선 끝)에서 시작·끝나는 옆선 = 앞·뒤 단으로 이어지는 상자 → 띠 끝까지 닿은 것으로 둔다
                    VS[ci].append((-1e9 if r.y0 <= y0c + 1.5 else r.y0, 1e9 if r.y1 >= y1c - 1.5 else r.y1, (r.x0 + r.x1) / 2, dr.get('width') or .3, tuple(round(v, 3) for v in col)))
    return out, drw, (y0c, y1c, mid)


def merge_lines(ls):
    """같은 기준선의 조각(한 줄이 여러 블록으로 나뉜 경우)을 한 줄로."""
    mid = lambda l: l.get('base', (l['y0'] + l['y1']) / 2)
    ls = sorted(ls, key=lambda l: (round(mid(l)), l['x0']))
    res = []
    for l in ls:
        if res and not l.get('img') and not res[-1].get('img') and abs(mid(l) - mid(res[-1])) < 3:
            m = res[-1]
            m['t'] = ''.join(c[0] for c in sorted(m['chars'] + l['chars'], key=lambda c: c[1][0]))
            m['chars'] = sorted(m['chars'] + l['chars'], key=lambda c: c[1][0])
            m['y0'] = min(m['y0'], l['y0']); m['y1'] = max(m['y1'], l['y1']); m['x0'] = min(m['x0'], l['x0'])
        else:
            res.append(dict(l))
    return res


def strips_of(lines, drws):
    """잉크 구간 병합 → 띠. 각 띠는 포함한 줄 목록을 가진다.
    세로 선분 하나짜리(상자 옆선·괄호선)는 띠를 묶지 않고, 이어진 띠 사이의 '연결'로만 기록한다."""
    iv = [[l['y0'], l['y1'], [l]] for l in lines] + [[a, b, []] for a, b, x, soft in drws if not soft]
    iv.sort(key=lambda x: x[0])
    res = []
    for a, b, ls in iv:
        if res and a <= res[-1][1] + 0.6:
            res[-1][1] = max(res[-1][1], b); res[-1][2] += ls
        else:
            res.append([a, b, list(ls)])
    softs = [(a, b, x) for a, b, x, soft in drws if soft]
    for k in range(len(res)):
        fr = sorted({round(x, 1) for a, b, x in softs if a <= res[k][0] + 1.5 and b >= res[k][1] - 1.5})
        res[k].append(fr or None)
        res[k].append(None)
        if k:
            xs = sorted({round(x, 1) for a, b, x in softs if a <= res[k - 1][1] + .5 and b >= res[k][0] - .5})
            if xs:
                res[k][4] = xs
    return res


def main(src, dst):
    d = fitz.open(src)
    seq = []   # 읽는 순서의 띠
    for pi, p in enumerate(d):
        r = page_lines(p)
        if r is None:
            print('  (단 구분선 없는 쪽 건너뜀: %d쪽)' % (pi + 1)); continue
        L, D, (y0c, y1c, mid) = r
        for ci in (0, 1):
            ls = merge_lines(L[ci])
            ss = strips_of(ls, D[ci])
            for k, (a, b, sl, fr, link) in enumerate(ss):
                ga = a - ss[k - 1][1] if k else None
                gb = ss[k + 1][0] - b if k + 1 < len(ss) else 99
                sl.sort(key=lambda l: l['y0'])
                sy0, sy1 = a - min(PAD, (ga or 2 * PAD) / 2), b + min(PAD, gb / 2)
                # 이 띠 안을 지나는 세로 선분(띠 범위로 자름) → 조판 때 다시 그리고 띠 사이 틈을 잇는다
                vs = sorted({(round(x, 1), round(max(v0, sy0), 2), round(min(v1, sy1), 2), round(w, 2), col)
                             for v0, v1, x, w, col in VS[ci] if v0 < sy1 - .3 and v1 > sy0 + .3})
                seq.append(dict(p=pi, c=ci, mid=mid, y0=sy0, y1=sy1,
                                gap=ga, link=link, fr=fr, vs=[list(v) for v in vs] or None,
                                hl=not sl and b - a < 4, lines=sl, t=' / '.join(l['t'] for l in sl)[:120]))
    import statistics
    lx = {0: [], 1: []}
    for s in seq:
        for l in s['lines']:
            if l['t'].strip():
                lx[s['c']].append(l['x0'])
    colL = {c: sorted(v)[max(0, len(v) // 50)] for c, v in lx.items()}
    rx = {0: [], 1: []}
    for s in seq:
        for l in s['lines']:
            if l.get('chars'):
                rx[s['c']].append(max(ch[1][2] for ch in l['chars']))
    colR = {c: sorted(v)[-max(1, len(v) // 50)] for c, v in rx.items()}
    # 단위 나누기
    units = []; cur = None; started = False; curset = None
    def push(u):
        units.append(u); return u
    for s in seq:
        first = s['lines'][0] if s['lines'] else None
        ft = first['t'] if first else ''
        ms = SET_RE.match(ft); mq = NUM_RE.match(ft)
        colx = colL[s['c']]
        if ms and int(ms.group(1)) >= 11:
            started = True
            curset = [int(ms.group(1)), int(ms.group(2))]
            hd = push(dict(kind='sethead', set=curset, text=ft, strips=[s]))
            cur = push(dict(kind='passage', set=curset, strips=[]))
            if len(s['lines']) > 1:   # 머리 줄과 붙은 띠 → 머리 줄만 따로 잘라 냄
                l0 = s['lines'][0]
                hd['strips'] = [dict(s, y1=l0['y1'] + 1.5, lines=[l0])]
                cur['strips'].append(dict(s, y0=l0['y1'] + 1.5, gap=0, lines=s['lines'][1:]))
            continue
        if mq and first['x0'] < colx + 20 and all(c[2] for c in first['chars'][:len(mq.group(0).strip())] if c[0].strip()):
            n = int(mq.group(1))
            if n >= 11 and (not units or n > max([u.get('no', 0) for u in units] + [10])):
                started = True
                if curset and not (curset[0] <= n <= curset[1]):
                    curset = None
                # 번호 글자 상자(지우고 새 번호 쓰기)
                nb = [c[1] for c in first['chars'][:len(mq.group(0).rstrip())]]
                box = [min(b[0] for b in nb), min(b[1] for b in nb), max(b[2] for b in nb), max(b[3] for b in nb)]
                cur = push(dict(kind='q', no=n, set=curset, numbox=box, strips=[s]))
                continue
        if not started or cur is None:
            continue
        if '확인 사항' in s['t'] or '답안지의 해당란' in s['t']:
            cur['junk'] = True
        if cur.get('junk'):
            continue
        cur['strips'].append(s)
    for u in units:
        u.pop('junk', None)
        for s in u['strips']:
            # 본문 속 문항 번호 언급(예: '31번과 32번의 물음에') → 새 번호로 바꿀 자리
            refs = []
            for l in s.get('lines', []):
                for m in re.finditer(r'(\d{2})\s*번', l['t']):
                    n = int(m.group(1))
                    if 11 <= n <= 45 and len(l['chars']) == len(l['t']):
                        cs = l['chars'][m.start(1):m.end(1)]
                        refs.append([n, min(c[1][0] for c in cs), min(c[1][1] for c in cs), max(c[1][2] for c in cs), max(c[1][3] for c in cs)])
            if refs:
                s['refs'] = refs
            s.pop('lines', None)
    json.dump(dict(src=src, W=d[0].rect.width, colL=colL, colR=colR, units=units), open(dst, 'w'), ensure_ascii=False, indent=0)
    qs = [u['no'] for u in units if u['kind'] == 'q']
    print(src, 'q', len(qs), qs[0] if qs else None, qs[-1] if qs else None,
          'missing', sorted(set(range(11, 46)) - set(qs)), 'sets', [u['set'] for u in units if u['kind'] == 'sethead'])


if __name__ == '__main__':
    main(*sys.argv[1:3])
