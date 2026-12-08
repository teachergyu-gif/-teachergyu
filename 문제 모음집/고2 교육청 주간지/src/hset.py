"""해설 다시 조판: 원본 글줄(htext) → 문단 → 새 글줄(양쪽 맞춤, 글자 단위 줄바꿈).
- 정답 해설: 보통 문단
- 오답 풀이: [오답풀이] 표시 줄 + 번호(①~⑤)마다 새 줄·내어쓰기
- 문단 끝 줄에 한두 글자만 남으면 그 문단 자간을 조금 줄이거나(우선) 늘려 없앤다"""
import re, statistics, fitz

NF = '/usr/share/fonts/truetype/nanum/'
F = {'mj': fitz.Font(fontfile=NF + 'NanumMyeongjo.ttf'),
     'mjb': fitz.Font(fontfile=NF + 'NanumMyeongjoBold.ttf'),
     'yet': fitz.Font(fontfile=NF + 'NanumMyeongjo-YetHangul.ttf'),
     'cjk': fitz.Font('cjk')}
FS = 9.3            # 본문 글자 크기
LH = FS * 1.62      # 줄 간격
CIRC = '①②③④⑤'
NO_START = set('.,)]}’”·:;!?」』>%～~∼-')
NO_END = set('(‘“「『[<')
ALNUM = re.compile(r'[0-9A-Za-z]')
PARTICLE = ('은', '는', '이', '가', '을', '를', '의', '에', '와', '과', '로', '으로', '도', '만', '라', '고', '처럼', '보다',
            '까지', '부터', '께', '한테', '이다', '인', '이나', '나', '란', '야', '요', '다')
UNIT = ('문단', '연', '행', '번', '개', '차', '년', '월', '일', '쪽', '장', '절', '점', '회', '명', '수', '음보', '단계', '세기', '대')
HANGUL = re.compile(r'[가-힣ㄱ-ㆎ-]')


def fontkey(c, b):
    if b and F['mjb'].has_glyph(ord(c)):
        return 'mjb'
    for k in ('mj', 'yet', 'cjk'):
        if F[k].has_glyph(ord(c)):
            return k
    return None


# ── 원본 줄 → 문단 ──────────────────────────────────────────────

def col_stats(units):
    """(쪽, 단)마다 본문 왼쪽 끝(가장 흔한 줄 시작)과 오른쪽 끝(줄 끝 상위값)"""
    xs, rs = {}, {}
    for u in units:
        for k, x in u['seq']:
            if k == 'line':
                key = (x['p'], x['c'])
                xs.setdefault(key, []).append(round(x['x0'] * 2) / 2)
                gs = [g for g in x['gs'] if g['c'] != ' ']
                if gs:
                    rs.setdefault(key, []).append(gs[-1]['x'] + gs[-1]['adv'])
    L = {k: statistics.mode(v) for k, v in xs.items()}
    R = {k: sorted(v)[int(len(v) * .9)] for k, v in rs.items()}
    return L, R


def _join(a, b):
    """줄 끝 a(앞 줄 마지막 글자) + 다음 줄 첫 글자들 b: 띄어 쓸지"""
    p = a[-1]['c']; t = ''.join(g['c'] for g in b[:4]); q = t[:1]
    if p == ' ' or q == ' ':
        return False            # 이미 빈칸 있음
    hp, hq = bool(HANGUL.match(p)), bool(HANGUL.match(q))
    if hp and hq:
        return False            # 낱말 중간에서 줄바꿈
    if p in '-~∼～(‘“「『[<' or q in NO_START:
        return False
    if p in '.,;:?!':
        return True
    if p in CIRC:
        return True
    if hp and q in '‘“「『<':
        return True
    if hp and q in '([':
        return False
    if ALNUM.match(p) and p.isdigit() and t.startswith(UNIT):
        return False
    if hq and t.startswith(PARTICLE):
        return False
    return True


def paragraphs(u, L, R):
    """해설 단위 → [('fig', 띠) | ('par', 글자 목록, 굵은 머리 여부)]"""
    out = []; cur = None; prev = None
    for k, x in u['seq']:
        if k == 'fig':
            out.append(('fig', x)); cur = None; prev = None; continue
        key = (x['p'], x['c'])
        gs = x['gs']
        lead = 0
        while lead < len(gs) and gs[lead]['c'] == ' ':
            lead += 1
        sz = x['sz']
        bl = L.get(key, x['x0'])
        new = cur is None
        if not new:
            vis = [g for g in prev['gs'] if g['c'] != ' ']
            pr = (vis[-1]['x'] + vis[-1]['adv']) if vis else prev['x0']
            short = pr < R.get((prev['p'], prev['c']), pr) - 1.2 * sz
            indent = x['x0'] > bl + .5 * sz or lead > 0
            outdent = x['x0'] < bl - .4 * sz
            blank = (prev['p'], prev['c']) == key and x['base'] - prev['base'] > 2.05 * sz
            allb = lambda l: all(g['b'] for g in l if g['c'] != ' ')
            boldchg = allb(prev['gs']) != allb(x['gs'])
            new = short or indent or outdent or blank or boldchg
        gs = gs[lead:]
        if not gs:
            continue
        if new:
            cur = list(gs); out.append(('par', cur))
        else:
            if _join(cur, gs):
                cur.append(dict(gs[0], c=' ', patch=False, b=False, adv=sz * .3))
            while cur and cur[-1]['c'] == ' ' and gs and gs[0]['c'] == ' ':
                gs = gs[1:]
            cur.extend(gs)
        prev = x
    for o in out:
        if o[0] == 'par':
            while o[1] and o[1][-1]['c'] == ' ':
                o[1].pop()
    return [o for o in out if o[0] == 'fig' or o[1]]


def item_starts(gs):
    """문단 안 오답 번호(①~⑤) 시작 자리: 문단 처음이거나 문장 끝(.) 뒤, 바로 뒤가 조사·'번' 아님"""
    res = []
    t = ''.join(g['c'] for g in gs)
    for i, c in enumerate(t):
        if c not in CIRC:
            continue
        j = i - 1
        while j >= 0 and t[j] == ' ':
            j -= 1
        if j >= 0 and t[j] not in '.':
            continue
        nx = t[i + 1:i + 3]
        if re.match(r',\s*[①-⑤]', t[i + 1:i + 4]):
            res.append(i); continue
        if nx[:1] in ('번', ',', '·', '～', '~', '∼', '-', ')'):
            continue
        if nx[:1] in ('과', '와', '의', '은', '는', '을', '를', '이', '가', '에', '도', '만') and (len(nx) < 2 or nx[1] in ' ,.'):
            continue
        res.append(i)
    return res


LABEL = re.compile(r'\[\s*오답\s*풀이\s*\]\s*')


def split_label(gs):
    """문단 안 [오답풀이] 표시에서 자름 → [(글자, 표시 뒤인지)]"""
    t = ''.join(g['c'] for g in gs)
    out = []; pos = 0
    for m in LABEL.finditer(t):
        if m.start() > pos:
            out.append((gs[pos:m.start()], False))
        pos = m.end()
        out.append((None, True))
    out.append((gs[pos:], False))
    res = []; flag = False
    for part, lab in out:
        if lab:
            flag = True; continue
        if part:
            res.append((part, flag)); flag = False
    return res


def structure(u, L, R, ans=None):
    """q 단위 → dict(head=글자, body=[('text'|'item'|'cont'|'fig', 글자|띠, 번호)])"""
    ps = paragraphs(u, L, R)
    head = None
    if u['kind'] == 'q' and ps and ps[0][0] == 'par':
        head = ps.pop(0)[1]
        # 머리(출제의도) 줄이 두 줄이면 다음 줄도 굵은 글씨 → 머리에 붙임
        while ps and ps[0][0] == 'par' and all(g['b'] for g in ps[0][1] if g['c'] != ' ') and len(ps[0][1]) < 30:
            head = head + [dict(ps[0][1][0], c=' ', b=True, patch=False)] + ps.pop(0)[1]
    segs = []
    for o in ps:
        if o[0] == 'fig':
            segs.append(('fig', o[1], None)); continue
        for gs, had in split_label(o[1]):
            segs += _segs(gs, had)
    return _finish(head, segs)


def _segs(gs, had):
    segs = []
    if True:
        st = item_starts(gs)
        if had and (not st or st[0] != 0):
            st = [0] + st
        cuts = sorted(set(st))
        if not cuts or cuts[0] != 0:
            cuts = [0] + cuts
            first_is_item = False
        else:
            first_is_item = True
        for a, (s, e) in enumerate(zip(cuts, cuts[1:] + [len(gs)])):
            part = gs[s:e]
            while part and part[0]['c'] == ' ':
                part = part[1:]
            while part and part[-1]['c'] == ' ':
                part = part[:-1]
            if not part:
                continue
            isitem = (a > 0 or first_is_item) and part[0]['c'] in CIRC
            segs.append(('item' if isitem else 'text', part, CIRC.index(part[0]['c']) + 1 if isitem else None))
    return segs


def _finish(head, segs):
    # 첫 번호 줄 앞의 글은 정답 해설, 번호 줄 뒤에 이어지는 번호 없는 문단은 그 번호의 이어지는 문단
    body = []; seen_item = False
    for kind, part, n in segs:
        if kind == 'item':
            seen_item = True
        elif kind == 'text' and seen_item:
            kind = 'cont'
        body.append((kind, part, n))
    return dict(head=head, body=body)


# ── 글자 → 조판 원자 ───────────────────────────────────────────

def atoms_of(gs, base_sz, size=FS, bold=None):
    out = []
    for g in gs:
        r = g['sz'] / base_sz if base_sz else 1
        r = 1 if .9 < r < 1.12 else r
        sz = size * r
        dy = g.get('dy', 0) * size / base_sz if base_sz else 0
        b = g['b'] if bold is None else bold
        if g['patch']:
            sc = sz / g['sz']
            out.append(dict(c=g['c'], f=None, sz=sz, w=g['adv'] * sc, patch=g, b=b, dy=dy))
            continue
        c = g['c']
        f = fontkey(c, b)
        if f is None:          # 글꼴에 없는 글자 → 원본 모양
            sc = sz / g['sz']
            out.append(dict(c=c, f=None, sz=sz, w=g['adv'] * sc, patch=g, b=b, dy=dy)); continue
        w = F[f].text_length(c, sz) if c != ' ' else sz * .3
        out.append(dict(c=c, f=f, sz=sz, w=w, b=b, dy=dy))
    return out


def text_atoms(s, f='mj', size=FS):
    return [dict(c=c, f=fontkey(c, f == 'mjb') or f, sz=size, w=(F[fontkey(c, f == 'mjb') or f].text_length(c, size) if c != ' ' else size * .3), b=f == 'mjb') for c in s]


def _can_break(a, i):
    """a[i] 앞에서 줄을 바꿀 수 있나"""
    if i <= 0 or i >= len(a):
        return False
    c0, c1 = a[i - 1]['c'], a[i]['c']
    if c1 == ' ' or c0 == ' ':
        return True
    if c1 in NO_START or c0 in NO_END:
        return False
    if ALNUM.match(c0) and ALNUM.match(c1):
        return False
    if c0 in '.,' and ALNUM.match(c1):
        return False
    return True


def wrap(a, w1, w2, track=0.0):
    """글자 단위 줄바꿈 → [(시작, 끝)] (빈칸으로 시작·끝나는 것 제외)"""
    lines = []; i = 0; n = len(a); first = True
    while i < n:
        while i < n and a[i]['c'] == ' ':
            i += 1
        if i >= n:
            break
        W = w1 if first else w2
        x = 0; j = i
        while j < n and x + a[j]['w'] + track <= W + .01:
            x += a[j]['w'] + track; j += 1
        if j >= n:
            lines.append((i, n)); break
        k = j
        while k > i and not _can_break(a, k):
            k -= 1
        if k <= i:
            k = j if j > i else i + 1
        e = k
        while e > i and a[e - 1]['c'] == ' ':
            e -= 1
        lines.append((i, e)); i = k; first = False
    return lines


def _orphan(a, lines):
    if len(lines) < 2:
        return False
    s, e = lines[-1]
    vis = [x for x in a[s:e] if x['c'] not in '.,’”)」』!?' and x['c'] != ' ']
    return len(vis) <= 2


def layout_par(a, w1, w2):
    """줄 나눔 + 끝 줄 외톨이 글자 없애기 → (줄 목록, 자간 보정값)"""
    best = wrap(a, w1, w2)
    if not _orphan(a, best):
        return best, 0.0
    n0 = len(best)
    for t in (-.01, -.02, -.03, -.04, -.05):
        ls = wrap(a, w1, w2, t * FS)
        if len(ls) < n0 and not _orphan(a, ls):
            return ls, t * FS
    for t in (.01, .02, .03, .04, .05):
        ls = wrap(a, w1, w2, t * FS)
        if len(ls) == n0 and not _orphan(a, ls):
            return ls, t * FS
    return best, 0.0


def set_lines(a, w1, w2, x1off, x2off):
    """문단 → 줄마다 [(원자, x)]: 마지막 줄 말고는 양쪽 맞춤"""
    ls, tr = layout_par(a, w1, w2)
    out = []
    for k, (s, e) in enumerate(ls):
        seg = a[s:e]
        W = w1 if k == 0 else w2
        xo = x1off if k == 0 else x2off
        nat = sum(x['w'] for x in seg) + tr * max(0, len(seg) - 1)
        last = k == len(ls) - 1
        extra = 0 if last else max(0, W - nat)
        sp = [i for i, x in enumerate(seg) if x['c'] == ' ' and not x.get('fix')]
        gaps = max(1, len(seg) - 1)
        per_sp = min(extra / len(sp), FS * .35) if sp else 0
        rest = (extra - per_sp * len(sp)) / gaps if not last else 0
        x = xo; row = []
        for i, at in enumerate(seg):
            row.append((at, x))
            x += at['w'] + tr + rest + (per_sp if at['c'] == ' ' and not at.get('fix') else 0)
        out.append(row)
    return out


def draw_row(page, x, y, row, color=(0, 0, 0), patcher=None):
    """y = 줄 위끝. 기준선 = y + FS*1.12"""
    by = y + FS * 1.13
    tws = {}
    for at, dx in row:
        if at['c'] == ' ':
            continue
        if at.get('patch'):
            if patcher:
                patcher(page, x + dx, by, at)
            continue
        tw = tws.setdefault(tuple(color), fitz.TextWriter(page.rect, color=color))
        tw.append((x + dx, by + at.get('dy', 0)), at['c'], font=F[at['f']], fontsize=at['sz'])
    for col, tw in tws.items():
        tw.write_text(page, color=col)
