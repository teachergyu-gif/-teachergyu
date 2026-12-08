"""EBS 해설 PDF(3단) → 정답 + 문항별 해설 띠 목록.
사용: python3 ext_h.py 해설원본/2023_06.pdf hunits/2023_06.json"""
import sys, re, json, fitz
import ext_q

NUM_RE = re.compile(r'^\s*(\d{1,2})\s*\.?\s*\[\s*출제\s*의도')
SET_RE = re.compile(r'^\s*\[\s*(\d{1,2})\s*[^\d\]]{1,3}\s*(\d{1,2})\s*\]')
DROP_RE = re.compile(r'^\s*(\*\*.*\*\*|\[[^\]\d]{2,24}\])\s*$')
CIRC = '①②③④⑤'


def dividers(p):
    H = p.rect.height
    vs = [dr['rect'] for dr in p.get_drawings() if dr['rect'].width < 2 and dr['rect'].height > H * .4]
    xs = sorted({round(r.x0, 1) for r in vs})
    if len(xs) < 2:
        return None
    y0 = min(r.y0 for r in vs); y1 = max(r.y1 for r in vs)
    return xs[:2], y0, y1


def answers(d):
    p = d[0]
    dv = dividers(p)
    xmax = dv[0][0] if dv else p.rect.width / 3
    ws = [w for w in p.get_text('words') if w[2] < xmax]
    alt = dict(zip('檾檿櫀櫁櫂', CIRC))     # 2021_11: 원문자가 한자 코드로 들어 있음
    ans = {}
    nums = [w for w in ws if re.fullmatch(r'\d{1,2}', w[4])]
    for w in ws:
        c = alt.get(w[4], w[4])
        if c not in CIRC:
            continue
        cand = [n for n in nums if abs((n[1] + n[3]) / 2 - (w[1] + w[3]) / 2) < 4 and n[2] <= w[0] + 1 and w[0] - n[2] < 30]
        if cand:
            n = max(cand, key=lambda n: n[2])
            ans[int(n[4])] = CIRC.index(c) + 1
    return ans


def main(src, dst):
    d = fitz.open(src)
    ans = answers(d)
    seq = []
    for pi, p in enumerate(d):
        dv = dividers(p)
        if not dv:
            continue
        (a, b), y0c, y1c = dv
        cols = [(2.0, a - 1.2), (a + 1.2, b - 1.2), (b + 1.2, p.rect.width - 2)]
        fl = fitz.TEXTFLAGS_RAWDICT | fitz.TEXT_COLLECT_STYLES
        L = {i: [] for i in range(3)}; D = {i: [] for i in range(3)}
        for blk in p.get_text('rawdict', flags=fl)['blocks']:
            if blk['type'] == 1:
                continue
            for l in blk.get('lines', []):
                chars = [dict(c, b=bool(s.get('char_flags', 0) & 32)) for s in l['spans'] for c in s['chars']]
                for ci, (x0, x1) in enumerate(cols):
                    cs = [c for c in chars if x0 <= (c['bbox'][0] + c['bbox'][2]) / 2 <= x1]
                    if not cs:
                        continue
                    sz = max(s['size'] for s in l['spans'])
                    bs = sorted(c['origin'][1] for c in cs)
                    ys0 = min(c['origin'][1] for c in cs) - sz * .9; ys1 = max(c['origin'][1] for c in cs) + sz * .25
                    if bs[len(bs) // 2] < y0c + 2 or bs[len(bs) // 2] > y1c + 1:
                        continue
                    L[ci].append(dict(y0=ys0, y1=ys1, base=bs[len(bs) // 2], sz=sz, x0=min(c['bbox'][0] for c in cs),
                                      t=''.join(c['c'] for c in cs), chars=[(c['c'], c['bbox'], c['b']) for c in cs]))
        for dr in p.get_drawings():
            r = dr['rect']
            if r.width < 2 and r.height > p.rect.height * .4:
                continue
            if r.y1 < y0c - 1 or r.y0 > y1c + 1:
                continue
            soft = len(dr['items']) == 1 and dr['items'][0][0] == 'l' and r.width < 1.5 and r.height > 4
            for ci, (x0, x1) in enumerate(cols):
                if r.x0 >= x0 - 3 and r.x1 <= x1 + 3:
                    D[ci].append((max(r.y0, y0c), min(r.y1, y1c), r.x0, soft))
        for ci in range(3):
            ls = ext_q.merge_lines(L[ci])
            ss = ext_q.strips_of(ls, D[ci])
            for k, (ya, yb, sl, fr, link) in enumerate(ss):
                ga = ya - ss[k - 1][1] if k else None
                gb = ss[k + 1][0] - yb if k + 1 < len(ss) else 99
                sl.sort(key=lambda l: l['y0'])
                seq.append(dict(p=pi, c=ci, cx=list(cols[ci]), y0=ya - min(2.5, (ga or 5) / 2), y1=yb + min(2.5, gb / 2),
                                gap=ga, link=link, fr=fr, lines=sl, t=' / '.join(l['t'] for l in sl)[:120]))
    units = []; cur = None
    colL = {}
    for s in seq:
        for l in s['lines']:
            colL.setdefault(s['c'], []).append(l['x0'])
    colL = {c: sorted(v)[max(0, len(v) // 50)] for c, v in colL.items()}
    colR = {}
    for s in seq:
        for l in s['lines']:
            if l.get('chars'):
                colR.setdefault(s['c'], []).append(max(ch[1][2] for ch in l['chars']))
    colR = {c: sorted(v)[-max(1, len(v) // 50)] for c, v in colR.items()}
    wmax = max(colR[c] - colL[c] for c in colL) + 6
    for s in seq:          # 단마다 글자 범위로 좁혀 자름(쪽 가장자리 여백 제외), 폭은 세 단 같게
        x0 = colL[s['c']] - 3
        s['cx'] = [x0, min(x0 + wmax, s['cx'][1] + 2)]
    for s in seq:
        first = s['lines'][0] if s['lines'] else None
        ft = first['t'] if first else ''
        if DROP_RE.match(ft) and len(s['lines']) == 1:
            if ft.strip().startswith('**'):      # ** 사회 ** : 다음 세트 머리(출전) 시작
                cur = dict(kind='intro', strips=[]); units.append(cur)
            continue
        mq = NUM_RE.match(ft); ms = SET_RE.match(ft)
        if re.match(r'^\s*(□\s*출\s*전|<\s*출전\s*>)', ft) and not (cur and cur['kind'] == 'intro' and len(cur['strips']) <= 1):
            cur = dict(kind='intro', strips=[s]); units.append(cur); continue
        if mq and int(mq.group(1)) >= 11:
            n = int(mq.group(1))
            nb = [c[1] for c in first['chars'][:len(re.match(r'^\s*\d{1,2}\s*\.?', ft).group(0))] if c[0].strip()]
            box = [min(b[0] for b in nb), first['base'] - first['sz'] * .9, max(b[2] for b in nb), first['base'] + first['sz'] * .22]
            cur = dict(kind='q', no=n, numbox=box, strips=[s]); units.append(cur); continue
        if ms and int(ms.group(1)) >= 11:
            nb = [c[1] for c in first['chars'][:len(ms.group(0))] if c[0].strip()]
            box = [min(b[0] for b in nb), first['base'] - first['sz'] * .9, max(b[2] for b in nb), first['base'] + first['sz'] * .22]
            if cur and cur['kind'] == 'intro' and not cur['strips']:
                cur.update(set=[int(ms.group(1)), int(ms.group(2))], numbox=box, strips=[s])
            else:
                cur = dict(kind='intro', set=[int(ms.group(1)), int(ms.group(2))], numbox=box, strips=[s]); units.append(cur)
            continue
        if cur is None:
            continue
        cur['strips'].append(s)
    units = [u for u in units if u['strips']]
    for i, u in enumerate(units):     # 머리(intro)는 바로 다음 문항 번호로 세트를 정함
        if u['kind'] == 'intro':
            u['next'] = units[i + 1]['no'] if i + 1 < len(units) and units[i + 1]['kind'] == 'q' else None
        for s in u['strips']:
            s.pop('lines', None)
    json.dump(dict(src=src, W=d[0].rect.width, ans=ans, colL=colL, units=units), open(dst, 'w'), ensure_ascii=False, indent=0)
    qs = [u['no'] for u in units if u['kind'] == 'q']
    print(src[-11:], 'ans', len(ans), 'q', len(qs), 'missing', sorted(set(range(11, 46)) - set(qs)),
          'intro', [(u.get('set'), u['next']) for u in units if u['kind'] == 'intro'])


if __name__ == '__main__':
    main(*sys.argv[1:3])
