import pymupdf as fitz, glob, re, json, sys
R = re.compile(r'^\[\s*(\d+)\s*[~～∼〜\-–]\s*(\d+)\s*\]')
out = {}
for f in sorted(glob.glob('zip/*.pdf')):
    m = re.search(r'(\d{4})년 (\d+)월', f); key = f'{m.group(1)}_{int(m.group(2)):02d}'
    d = fitz.open(f); hs = []
    for pn, p in enumerate(d):
        for b in p.get_text('dict')['blocks']:
            for l in b.get('lines', []):
                t = ''.join(s['text'] for s in l['spans']).strip()
                mm = R.match(t)
                if mm: hs.append((int(mm.group(1)), int(mm.group(2)), pn, round(l['bbox'][0]), round(l['bbox'][1]), t[:40]))
    out[key] = hs
    print(key, round(d[0].rect.width), [(a, b, pn) for a, b, pn, *_ in hs])
json.dump(out, open('heads.json', 'w'), ensure_ascii=False)
