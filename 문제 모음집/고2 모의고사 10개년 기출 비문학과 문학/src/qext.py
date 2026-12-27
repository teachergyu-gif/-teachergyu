"""시험지에서 독서·문학 세트(지문 조각, 문항 조각) 영역을 뽑는다 → units/<key>.json"""
import pymupdf as fitz, glob, re, json, sys, os, statistics
os.makedirs('units', exist_ok=True)
RH = re.compile(r'^\[\s*(\d+)\s*[~～∼〜\-–]\s*(\d+)\s*\]')
RQ = re.compile(r'^(\d{1,2})\s*\.')
def src_of(key):
    y, m = key.split('_'); return f'zip/{y}년 {int(m)}월 모의고사 국어.pdf'
def page_lines(p):
    """span을 y로 묶어 줄을 만든다(단별). 반환: [(col, y0, y1, x0, x1, text, size)]"""
    W, H = p.rect.width, p.rect.height; mid = W / 2
    spans = []
    for b in p.get_text('dict')['blocks']:
        if b['type'] != 0: continue
        for l in b['lines']:
            for s in l['spans']:
                if not s['text'].strip(): continue
                x0, y0, x1, y1 = s['bbox']
                if y1 < 0.13 * H or y0 > 0.905 * H: continue      # 머리, 꼬리
                if '━' in s['text'] or '─────' in s['text']: continue
                col = 0 if (x0 + x1) / 2 < mid else 1
                spans.append([col, y0, y1, x0, x1, s['text'], s['size']])
    lines = []
    for col in (0, 1):
        ss = sorted([s for s in spans if s[0] == col], key=lambda s: ((s[1] + s[2]) / 2, s[3]))
        cur = []
        for s in ss:
            yc = (s[1] + s[2]) / 2
            if cur and abs(yc - cur[-1][0]) > 3.5:
                lines.append(mk(col, cur)); cur = []
            cur.append((yc, s))
        if cur: lines.append(mk(col, cur))
    return lines
def mk(col, cur):
    ss = sorted([s for _, s in cur], key=lambda s: s[3])
    t = ''
    for i, s in enumerate(ss):
        if i and s[3] - ss[i - 1][4] > s[6] * 0.25 and not t.endswith(' '): t += ' '
        t += s[5]
    return (col, min(s[1] for s in ss), max(s[2] for s in ss), min(s[3] for s in ss), max(s[4] for s in ss), t.strip(), max(s[6] for s in ss))
def colgeom(d):
    L = [[], []]
    for p in list(d)[1:]:
        for l in page_lines(p):
            if len(l[5]) > 12: L[l[0]].append(l)
    g = []
    for c in (0, 1):
        xs = sorted(l[3] for l in L[c])
        x0 = next(x for i, x in enumerate(xs) if i + 3 < len(xs) and xs[i + 3] - x < 2.5)
        x1 = sorted(l[4] for l in L[c])[int(len(L[c]) * 0.98)]
        g.append((x0, x1))
    return g
def drawings(p):
    R = []
    for dr in p.get_drawings():
        r = dr['rect']
        if r.width > 0.3 * p.rect.width * 0.95 and r.height > 0.8 * p.rect.height: continue
        R.append(r)
    for im in p.get_image_info():
        R.append(fitz.Rect(im['bbox']))
    return R
def run(key):
    d = fitz.open(src_of(key)); W, H = d[0].rect.width, d[0].rect.height
    g = colgeom(d)
    wcol = max(g[0][1] - g[0][0], g[1][1] - g[1][0])
    # 단 조각 흐름: (pn, col) 순서
    stream = []
    for pn in range(len(d)):
        ls = page_lines(d[pn])
        for c in (0, 1):
            cl = sorted([l for l in ls if l[0] == c], key=lambda l: l[1])
            for l in cl:
                kind = 'txt'; num = None
                t = l[5]
                m = RH.match(t)
                if m: kind = 'set'; num = (int(m.group(1)), int(m.group(2)))
                else:
                    m = RQ.match(t)
                    if m and l[3] < g[c][0] + 8 and 1 <= int(m.group(1)) <= 45: kind = 'q'; num = int(m.group(1))
                if t.startswith('※') and ('확인' in t or '확인 사항' in t): kind = 'end'
                stream.append(dict(pn=pn, col=c, y0=l[1], y1=l[2], x0=l[3], x1=l[4], t=t, kind=kind, num=num, sz=l[6]))
    return d, g, wcol, stream
if __name__ == '__main__':
    key = sys.argv[1]
    d, g, wcol, st = run(key)
    print(key, 'cols', [tuple(round(v, 1) for v in x) for x in g], 'w', round(wcol, 1))
    for s in st:
        if s['kind'] != 'txt': print(s['pn'], s['col'], round(s['y0']), s['kind'], s['num'], s['t'][:40])
