"""회차마다 문항 번호를 1번부터 새로: 원본 번호 자리(문항 번호, [a~b] 안내, 'N번과 M번' 지시문)를 찾아 patches/<회차>.json
patch: {pn, rect(원본 좌표, 지울 자리), text, base(기준선 y), x(쓸 x), size, font}"""
import pymupdf as fitz, json, sys, os, re, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qext import src_of
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def newno(key, n):
    if int(key[:4]) <= 2025: return n - 15
    return n - 10 if n <= 23 else n - 17
def page_lines(p, x0, x1):
    """단(x0~x1) 안 글자들을 기준선으로 묶은 줄 [(글자들)]"""
    ch = []
    for b in p.get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                for c in s['chars']:
                    cx = (c['bbox'][0] + c['bbox'][2]) / 2
                    if x0 - 8 <= cx <= x1 + 2:
                        ch.append(dict(c=c['c'], bb=c['bbox'], oy=c['origin'][1], sz=s['size'], font=s['font']))
    ch.sort(key=lambda c: (c['oy'], c['bb'][0]))
    lines = []
    for c in ch:
        if lines and abs(c['oy'] - lines[-1][0]['oy']) < 2.0: lines[-1].append(c)
        else: lines.append([c])
    for l in lines: l.sort(key=lambda c: c['bb'][0])
    return lines
def gothic(f): return any(k in f for k in ('Gulim', 'Dotum', 'Gothic', 'TTA', 'Gul', 'Dot'))
def patch_of(cs, text, key, bold, align='l', minw=None):
    x0 = min(c['bb'][0] for c in cs); x1 = max(c['bb'][2] for c in cs)
    y0 = min(c['bb'][1] for c in cs); y1 = max(c['bb'][3] for c in cs)
    sz = max(c['sz'] for c in cs); f = cs[0]['font']
    fk = ('sansb' if bold else 'sans') if gothic(f) else ('serifbk' if bold else 'serif')
    return dict(rect=(x0 - 0.6, y0 + 0.2, x1 + 1.6, y1), text=text, base=cs[0]['oy'], x=x0, x1=x1, size=sz, font=fk, align=align)
def run(key):
    U = json.load(open(G + f'/units/{key}.json')); d = fitz.open(src_of(key))
    cols = U['cols']; P = []; cache = {}
    def lines(pn, col):
        if (pn, col) not in cache: cache[(pn, col)] = page_lines(d[pn], *cols[col])
        return cache[(pn, col)]
    nums = {q['n'] for S in U['sets'] for q in S['qs']}
    for S in U['sets']:
        segs = S['passage'] + [g for q in S['qs'] for g in q['segs']]
        # 안내 [a ~ b] (묶음 첫 줄, 묶음 안 작은 안내 포함)
        for g in segs:
            for l in lines(g['pn'], g['col']):
                if not (g['y0'] - 1 <= l[0]['oy'] <= g['y1'] + 1): continue
                t = ''.join(c['c'] for c in l)
                m = re.match(r'^(\s*\[\s*)(\d{1,2})(\s*[~～∼〜\-–]\s*)(\d{1,2})(\s*\])', t)
                if m and int(m.group(2)) in nums and int(m.group(4)) in nums:
                    a, b = newno(key, int(m.group(2))), newno(key, int(m.group(4)))
                    st = len(m.group(1)) - len(m.group(1).lstrip())
                    cs = [c for c in l[st:] if c['c'].strip() or True]
                    rest = re.sub(r'\s+', ' ', t[m.end(5):]).rstrip()
                    p = patch_of(cs, f'[{a} ~ {b}]' + rest, key, True); p['pn'] = g['pn']; p['font'] = 'sansb'; p['fit'] = True; P.append(p)
                # 'N번과 M번', 'N, M번' 지시문
                for m2 in re.finditer(r'(\d{1,2})(번과\s*|\s*,\s*)(\d{1,2})번', t):
                    a, b = int(m2.group(1)), int(m2.group(3))
                    if a in nums and b in nums and ('물음' in t or '답하' in t):
                        for gi, v in ((1, a), (3, b)):
                            cs = l[m2.start(gi):m2.end(gi)]
                            p = patch_of(cs, str(newno(key, v)), key, cs[0]['font'] and False, 'c'); p['pn'] = g['pn']; P.append(p)
        # 문항 번호
        for q in S['qs']:
            n = q['n']; found = False
            for g in q['segs']:
                for l in lines(g['pn'], g['col']):
                    if not (g['y0'] - 1 <= l[0]['oy'] <= g['y1'] + 1): continue
                    t = ''.join(c['c'] for c in l)
                    m = re.match(r'^(\s*)(\d{1,2})(\s*\.)', t)
                    if m and int(m.group(2)) == n and l[0]['bb'][0] < cols[g['col']][0] + 14:
                        cs = l[m.start(2):m.end(3)]
                        p = patch_of(cs, f'{newno(key, n)}.', key, True); p['pn'] = g['pn']; P.append(p); found = True; break
                if found: break
            if not found: print('!! 번호 못 찾음', key, n)
    json.dump(P, open(G + f'/patches/{key}.json', 'w'), ensure_ascii=False)
    return P
if __name__ == '__main__':
    os.makedirs(G + '/patches', exist_ok=True)
    ks = sys.argv[1:] or sorted(os.path.basename(f)[:-5] for f in glob.glob(G + '/units/*.json'))
    for k in ks:
        P = run(k)
        print(k, len(P), sum(1 for p in P if p['text'].startswith('[')), sum(1 for p in P if p['text'].endswith('.')))
