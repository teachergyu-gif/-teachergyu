"""해설 원본(EBS, 3단) → 해설 단위별 글자 줄(다시 조판용).
글자는 texttrace(그려진 글리프 전부: 글자 코드·글리프 번호·기준점·크기·채움/획)로 읽는다.
- 굵은 글씨: 같은 자리에 획(stroke) 글리프가 겹친 글자
- 원본 글자 코드가 깨진 글꼴(2021_11)은 글리프 번호로 바로잡는다(GIDMAP)
- 코드로 옮길 수 없는 글자(네모 숫자 등 \\uf000)는 원본 글리프 모양을 그대로 옮겨 붙인다(patch)"""
import json, re, fitz

FIX = {'\u3000': ' ', '\xa0': ' ', '\u2002': ' ', '\u2003': ' ', '｢': '「', '｣': '」', '․': '·', '‧': '·', '・': '·', '\xad': '-', 'ℎ': 'h', '‒': '-'}
PATCH = {'', '�'}
# 2021_11: 한컴바탕 글꼴의 글자 코드가 한자 등으로 잘못 들어 있음 → 글리프 번호로 바로잡음(htext 점검표로 확인)
GIDMAP = {'2021_11': {57255: '‘', 57256: '’', 59838: '①', 59839: '②', 59840: '③', 59841: '④', 59842: '⑤', 62270: '㉠', 62271: '㉡', 62272: '㉢', 62273: '㉣', 62274: '㉤', 62275: '㉥', 62276: '㉦', 62277: '㉧', 62278: '㉨', 62279: '㉩', 59121: '「', 59122: '」', 59950: 'ⓐ', 59951: 'ⓑ', 59952: 'ⓒ', 59953: 'ⓓ', 59954: 'ⓔ', 57743: ')', 59117: '～', 62284: '㉮', 62285: '㉯', 62286: '㉰', 61983: 'ㅁ', 62017: 'ㅣ', 57265: '•', 43155: '\uf000', 43159: '\uf000'}}
# 한컴바탕 『 』(\uf000으로 들어 있음) — 원본 모양으로 확인
for _e, (_o, _c) in {'2021_03': (556, 558), '2022_09': (391, 393), '2023_09': (450, 452), '2024_09': (432, 434),
                     '2025_03': (459, 460), '2025_09': (410, 412)}.items():
    GIDMAP.setdefault(_e, {}).update({_o: '『', _c: '』'})
CMAP = {'2021_11': {'悧': '‘', '您': '’', '檾': '①', '檿': '②', '櫀': '③', '櫁': '④', '櫂': '⑤',
                    '柭': '～', '瑌': '㉮', '瑍': '㉯', '瑎': '㉰',
                    '琾': '㉠', '琿': '㉡', '瑀': '㉢', '瑁': '㉣', '瑂': '㉤', '瑃': '㉥', '瑄': '㉦',
                    '瑅': '㉧', '瑆': '㉨', '瑇': '㉩',
                    '欮': 'ⓐ', '欯': 'ⓑ', '欰': 'ⓒ', '欱': 'ⓓ', '欲': 'ⓔ',
                    '柱': '「', '柲': '」', '獁': 'ㅣ'}}


def glyphs(page, e=None):
    """쪽의 글리프 목록: dict(c, x, y(기준선), sz, adv, b(굵게), gid, patch)"""
    fill, strk = [], []
    for s in page.get_texttrace():
        if s.get('opacity', 1) == 0:
            continue
        sz = s['size']
        for ch in s['chars']:
            u, gid, org, bb = ch
            g = dict(p=page.number, u=u, gid=gid, x=org[0], y=org[1], sz=sz, adv=bb[2] - bb[0], font=s['font'], bb=bb)
            (strk if s['type'] == 1 else fill).append(g)
    # 획만 있고 채움이 없는 글리프도 글자(굵게 그린 글자)
    key = lambda g: (round(g['x'] * 2), round(g['y'] * 2), g['gid'])
    sk = {key(g) for g in strk}
    fk = {key(g) for g in fill}
    out = []
    for g in fill + [g for g in strk if key(g) not in fk]:
        g['b'] = key(g) in sk
        c = chr(g['u']) if g['u'] > 0 else '�'
        if c in ('\ufffd', '\uf000') and g['gid'] in GIDMAP.get(e, {}):
            c = GIDMAP[e][g['gid']]
        c = CMAP.get(e, {}).get(c, c)
        c = FIX.get(c, c)
        g['c'] = c
        g['patch'] = c in PATCH
        out.append(g)
    return out


def lines_in(gl, rect, body=None):
    """rect 안(글자 가운데·기준선)의 글리프 → (본문 크기 줄 [[base, [글리프…]]], 작은 글자 목록)"""
    sel = [g for g in gl if rect.x0 <= g['x'] + g['adv'] / 2 <= rect.x1 and rect.y0 <= g['y'] - g['sz'] * .3 <= rect.y1]
    small = [g for g in sel if body and g['sz'] < body * .8]
    main = [g for g in sel if not (body and g['sz'] < body * .8)]
    main.sort(key=lambda g: (g['y'], g['x']))
    res = []
    for g in main:
        if res and abs(g['y'] - res[-1][0]) < max(1.5, g['sz'] * .3):
            res[-1][1].append(g)
        else:
            res.append([g['y'], [g]])
    return res, small


def attach_small(lines, small, body):
    """위·아래 첨자(본문보다 작은 글자)를 가까운 본문 줄에 붙이고 기준선 차이(dy)를 적는다. lines: [[base, gs, 쪽]]"""
    for g in small:
        cand = [r for r in lines if r[2] == g['p'] and -body * .8 <= g['y'] - r[0] <= body * .45
                and len(r) > 3 and r[3]['c'] == g['_c']]
        if cand:
            r = min(cand, key=lambda r: abs(g['y'] - r[0]))
            g['dy'] = g['y'] - r[0]
            r[1].append(g)
        else:
            near = min((r for r in lines if r[2] == g['p']), key=lambda r: abs(g['y'] - r[0]), default=None)
            print('    작은 글자', repr(g['c']), round(g['x'], 1), round(g['y'], 1), near and (round(near[0], 1), round(near[1][0]['x'], 1), round(near[1][-1]['x'], 1)))
            lines.append([g['y'], [g], g['p']])


def images(page):
    return [fitz.Rect(b['bbox']) for b in page.get_text('dict')['blocks'] if b['type'] == 1]


def unit_text(e, doc, h):
    """hunits 단위마다 'seq': [('line', 줄) | ('fig', 띠)] (읽는 순서)"""
    from collections import Counter
    G = {}; IM = {}
    for p in range(len(doc)):
        G[p] = glyphs(doc[p], e); IM[p] = images(doc[p])
    body = Counter(round(g['sz'], 1) for p in G for g in G[p] if g['c'] != ' ').most_common(1)[0][0]
    for u in h['units']:
        seq = []; small = []; allines = []
        for s in u['strips']:
            p = s['p']
            R = fitz.Rect(s['cx'][0], s['y0'], s['cx'][1], s['y1'])
            if any(R.intersects(r) and r.width > 8 and r.height > 8 for r in IM[p]):
                seq.append(('fig', s)); continue
            ls, sm = lines_in(G[p], R, body)
            small += [dict(g, _c=s['c']) for g in sm]
            for base, gs in ls:
                ln = [base, gs, p, s]
                allines.append(ln); seq.append(('line', ln))
        attach_small(allines, small, body)
        out = []
        for k, x in seq:
            if k == 'fig':
                out.append((k, x)); continue
            base, gs, p, s = x if len(x) == 4 else (x[0], x[1], x[2], None)
            gs.sort(key=lambda g: g['x'])
            out.append(('line', dict(p=p, base=base, gs=gs, x0=gs[0]['x'], x1=gs[-1]['x'] + gs[-1]['adv'],
                                     sz=max(g['sz'] for g in gs), c=s['c'] if s else 0, gap=s.get('gap') if s else None)))
        # 붙일 데 없던 작은 글자 줄(드묾)은 기준선 순서로
        for ln in allines:
            if len(ln) == 3:
                print('  ?? 떨어진 작은 글자', e, u.get('no'), ''.join(g['c'] for g in ln[1]))
        u['seq'] = out
    return h['units']
