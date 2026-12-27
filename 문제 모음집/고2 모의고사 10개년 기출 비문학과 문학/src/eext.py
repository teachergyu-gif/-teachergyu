"""해설 PDF 글자층 → 문항별 해설 (정답, 본문, 오답풀이)"""
import pymupdf as fitz, re, json, sys, os, numpy as np, statistics
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
def col_gaps(p):
    pix = p.get_pixmap(dpi=72, colorspace=fitz.csGRAY)
    a = np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w) < 160
    H, W = a.shape
    sub = a[int(0.06 * H):int(0.96 * H)]
    frac = sub.mean(0)
    on = frac > 0.012
    # 2px 이하 켜짐(세로줄)은 끔
    i = 0; on2 = on.copy()
    while i < W:
        if on[i]:
            j = i
            while j < W and on[j]: j += 1
            if j - i <= 2: on2[i:j] = False
            i = j
        else: i += 1
    xs = np.where(on2)[0]
    if len(xs) == 0: return []
    L, R = xs.min(), xs.max()
    cols = []; i = L
    while i <= R:
        if on2[i]:
            j = i
            while j <= R and not all(not on2[k] for k in range(j, min(j + 6, R + 1))): j += 1
            cols.append((i * p.rect.width / W, j * p.rect.width / W)); i = j
        else: i += 1
    return [c for c in cols if c[1] - c[0] > 60]
def page_lines(p):
    W, H = p.rect.width, p.rect.height
    chars = []
    for b in p.get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                for c in s['chars']:
                    x0, y0, x1, y1 = c['bbox']
                    chars.append(dict(c=c['c'], x0=x0, y0=y0, x1=x1, y1=y1, sz=s['size'], font=s['font'], cx=(x0 + x1) / 2, cy=(y0 + y1) / 2, org=c['origin']))
    if not chars: return [], []
    med = statistics.median(c['sz'] for c in chars if c['c'].strip())
    cov = np.zeros(int(W) + 2)
    for c in chars:
        if not ('\uac00' <= c['c'] <= '\ud7a3') or not (0.75 * med <= c['sz'] <= 1.3 * med): continue
        if c['cy'] < 0.06 * H or c['cy'] > 0.965 * H: continue
        cov[int(c['x0']):int(c['x1']) + 1] += 1
    on = cov > 0
    cols = []; i = 0
    while i < len(on):
        if on[i]:
            j = i; gap = 0
            while j < len(on):
                if on[j]: gap = 0
                else:
                    gap += 1
                    if gap >= 7: break
                j += 1
            cols.append((float(i), float(j - gap + 1))); i = j
        else: i += 1
    cols = [c for c in cols if c[1] - c[0] > 60]
    out = []
    for ci, (cx0, cx1) in enumerate(cols):
        def own(c):
            d_ = [max(0, a_ - c['cx'], c['cx'] - b_) for a_, b_ in cols]
            return min(range(len(cols)), key=lambda i: d_[i]) == ci and d_[ci] < 14
        cc = [c for c in chars if own(c)]
        cc.sort(key=lambda c: (round(c['org'][1], 0), c['x0']))
        lines = []
        for c in sorted(cc, key=lambda c: c['org'][1]):
            if lines and abs(c['org'][1] - lines[-1]['by']) < max(2.0, 0.35 * c['sz']):
                lines[-1]['ch'].append(c)
            else:
                lines.append(dict(by=c['org'][1], ch=[c]))
        for l in lines:
            l['ch'].sort(key=lambda c: c['x0'])
            l['t'] = ''.join(c['c'] for c in l['ch'])
            l['x0'] = min(c['x0'] for c in l['ch'] if c['c'].strip()) if l['t'].strip() else l['ch'][0]['x0']
            l['col'] = ci; l['cx0'] = cx0; l['cx1'] = cx1
            l['sz'] = statistics.median(c['sz'] for c in l['ch'])
            out.append(l)
    return out, cols
if __name__ == '__main__' and sys.argv[1] != 'all':
    d = fitz.open(sys.argv[1]); pn = int(sys.argv[2])
    ls, cols = page_lines(d[pn])
    print(cols)
    for l in ls[:int(sys.argv[3]) if len(sys.argv) > 3 else 60]: print(l['col'], round(l['by']), round(l['x0']), round(l['sz'], 1), repr(l['t'][:70]))
CIR = '①②③④⑤'
RHEAD = re.compile(r'^\s*(\d{1,2})\s*(?:\.|(?=\s*\[출제))\s*(.*)$')
def doc_lines(d):
    allL = []; special = {}
    for pn in range(len(d)):
        p = d[pn]; H = p.rect.height
        ls, cols = page_lines(p)
        if not ls: continue
        med = statistics.median(l['sz'] for l in ls)
        for l in ls:
            if l['by'] < 0.075 * H or l['by'] > 0.965 * H: continue
            if l['sz'] > med * 1.35: continue
            l['pn'] = pn
            for c in l['ch']:
                o = ord(c['c'])
                if 0xE000 <= o <= 0xF8FF and c['c'] not in special: special[c['c']] = (pn, (c['x0'], c['y0'], c['x1'], c['y1']), c['sz'])
            allL.append(l)
    return allL, special
def target(key, n):
    y = int(key[:4])
    if y <= 2025: return 16 <= n <= 45
    return 11 <= n <= 23 or 31 <= n <= 45
FIXC = {'\u3000': ' ', '\xa0': ' ', '\u2002': ' ', '\u2003': ' ', '｢': '「', '｣': '」', '․': '·', '‧': '·', '・': '·', '\xad': '-', 'ℎ': 'h'}
CMAP2111 = {'悧': '‘', '您': '’', '檾': '①', '檿': '②', '櫀': '③', '櫁': '④', '櫂': '⑤', '柭': '～', '瑌': '㉮', '瑍': '㉯', '瑎': '㉰',
            '琾': '㉠', '琿': '㉡', '瑀': '㉢', '瑁': '㉣', '瑂': '㉤', '瑃': '㉥', '瑄': '㉦', '瑅': '㉧', '瑆': '㉨', '瑇': '㉩',
            '欮': 'ⓐ', '欯': 'ⓑ', '欰': 'ⓒ', '欱': 'ⓓ', '欲': 'ⓔ', '柱': '「', '柲': '」', '獁': 'ㅣ', '抏': ' '}
OCC = []
ANS = {}      # 옮겨 붙일 글리프(PUA): (key, pn, bbox, sz)
def clean_line(key, l):
    out = []
    for c in l['ch']:
        ch = c['c']
        if key == '2021_11': ch = CMAP2111.get(ch, ch)
        ch = FIXC.get(ch, ch)
        if 0xE000 <= ord(ch) <= 0xF8FF:
            OCC.append((key, l['pn'], (c['x0'], c['y0'], c['x1'], c['y1']), c['sz'], c['org'][1])); ch = chr(0xF0000 + len(OCC) - 1)
        out.append(ch)
    return ''.join(out)
CUT = re.compile(r'\*\*|□\s*출전|<\s*출전\s*>|\[\s*\d+\s*[~～∼〜]\s*\d+\s*\]|\[(?:독서|문학|화법|작문|언어|매체|화법과 작문|언어와 매체|독서·문학)[^\]]*\]\s*$')
RUN = re.compile(r'\d{4}\s*학년도\s*\d+\s*월\s*(?:고\s*2\s*)?전국연합학력평가|정답\s*및\s*해설')
ENDI = re.compile(r'(?:한다|하기|이해|파악|다)\.?\s*$')
def joinlines(ts):
    t = RUN.sub('', ''.join(ts))
    t = re.sub(r' +', ' ', t).strip()
    return t
def parse(key, d):
    L, special = doc_lines(d)
    for l in L: l['tt'] = clean_line(key, l)
    heads = []; last = 0
    for i, l in enumerate(L):
        m = RHEAD.match(l['tt'])
        if not m: continue
        n = int(m.group(1))
        if l['x0'] > l['cx0'] + 6: continue
        rest = m.group(2).strip()
        if not (rest.startswith('[출제') or rest in ('', '[') or '출제의도' in rest[:12]): continue
        if n <= last or n > 45: continue
        heads.append((i, n)); last = n
    ex = {}
    for k, (i, n) in enumerate(heads):
        j = heads[k + 1][0] if k + 1 < len(heads) else len(L)
        if not target(key, n): continue
        hl = L[i]; body = L[i + 1:j]
        rest = RHEAD.match(hl['tt']).group(2).strip()
        intent = rest
        if rest in ('', '[') and body:
            intent = body[0]['tt']; body = body[1:]
        x1 = max(c['x1'] for c in hl['ch'])
        if body and x1 > hl['cx1'] - 15:
            nt = body[0]['tt'].strip()
            if len(nt) <= 24 and ENDI.search(nt) and max(c['x1'] for c in body[0]['ch']) < body[0]['cx1'] - 30:
                intent += nt; body = body[1:]
        ts = []
        for l in body:
            t = RUN.sub('', l['tt'])
            if re.fullmatch(r'\s*\d{1,2}\s*', t): continue
            m = CUT.search(t)
            if m:
                ts.append(t[:m.start()]); break
            ts.append(t)
        # 문단: [오답풀이] 앞에서, 줄 머리 ①~⑤ 앞에서 나눔
        paras = []; cur = []
        for t in ts:
            s0 = t.lstrip()
            if cur and (s0[:1] in CIR or s0.startswith('[오답')):
                paras.append(cur); cur = []
            cur.append(t)
        if cur: paras.append(cur)
        P = [joinlines(p) for p in paras]
        out = []
        for t in P:
            t = re.sub(r'^\[오답\s*풀이\]\s*', '', t)
            if not t: continue
            parts = re.split(r'(?<=[.)』」’”다])\s+(?=[①②③④⑤]\s?(?:\S))', t)
            out.extend(x.strip() for x in parts if x.strip())
        A = ANS.get(key, {}).get(n)
        out = [re.sub(r'[━─]+', '', t).strip() for t in out]
        out = [re.sub(r'(?<=[.다)’”])\s*\d{2,3}$', '', t) for t in out if t]
        main = []; items = []
        for t in out:
            if t[:1] == A and main and not items and t[1:2] != ' ' and re.match(r'.[은는이가을를의에]', t):
                main[-1] += ' ' + t; continue
            if t[:1] in CIR and (items or main): items.append(t)
            elif items: items[-1] += ' ' + t
            else: main.append(t)
        ex[n] = dict(intent=intent, main=main, items=items)
    return ex, special, [n for _, n in heads]
FIX2111 = str.maketrans({'檾': '①', '檿': '②', '櫀': '③', '櫁': '④', '櫂': '⑤'})
def answers(d):
    words = [list(w) for w in d[0].get_text('words')]
    for w in words: w[4] = w[4].translate(FIX2111)
    nums = [w for w in words if re.fullmatch(r'\d{1,2}', w[4])]
    cir = [w for w in words if w[4] in CIR]
    A = {}
    for a in nums:
        cand = [b for b in cir if abs((a[1] + a[3]) / 2 - (b[1] + b[3]) / 2) < 4 and 0 < b[0] - a[2] < 40]
        if not cand: continue
        b = min(cand, key=lambda b: b[0] - a[2])
        n = int(a[4])
        if n not in A: A[n] = b[4]
    return A
if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'all':
    import glob
    R = {}
    for f in sorted(glob.glob('hs/*.pdf')):
        key = os.path.basename(f)[:-4]
        d = fitz.open(f)
        A = answers(d); ANS[key] = A
        ex, special, heads = parse(key, d)
        R[key] = dict(ans=A, ex=ex)
        want = [n for n in range(1, 46) if target(key, n)]
        print(key, 'ex', len(ex), 'miss', [n for n in want if n not in ex], 'ans', len(A), 'missA', [n for n in want if n not in A], 'sp', len(special))
    json.dump(R, open('ex.json', 'w'), ensure_ascii=False, indent=0); json.dump(OCC, open('occ.json', 'w'))
