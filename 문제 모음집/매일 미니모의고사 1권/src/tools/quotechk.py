"""해설 속 ‘…’ 인용이 그 세트(지문·문항) 글에 있는지 대조"""
import json, re, sys
U = json.load(open('units.json')); X = json.load(open('ex.json'))
R = {'B': json.load(open('B.json')), 'M': json.load(open('M.json'))}
def settext(key):
    b = key[0]; t = []
    for u in U[key]:
        for s in u['strips']:
            for l in R[b][str(s['pg'])]['lines']:
                if l['col'] == s['col'] and s['y0'] - 1 <= l['y0'] <= s['y1']: t.append(l['t'])
    return ' '.join(t)
norm = lambda s: re.sub(r'[\s\u200b]', '', s)
setkey = {}
for k in U:
    pass
from importlib import util
sys.path.insert(0, '.')
from sel import plan
P = plan()
out = []
for h, pl in zip(X, P):
    keys = [f"{pl['bi'][0]}{pl['bi'][1][0]}", f"{pl['po'][0]}{pl['po'][1][0]}", f"{pl['pr'][0]}{pl['pr'][1][0]}"]
    txt = {k: norm(settext(k)) for k in keys}
    for it in h['items']:
        if it['src'][0] == 'G': continue
        sq = int(it['src'][1:])
        k = next(k for k, (a, b) in zip(keys, [pl['bi'][1], pl['po'][1], pl['pr'][1]]) if a <= sq <= b)
        s = ' '.join(it['paras'])
        for m in re.finditer(r'‘([^‘’]{3,60})’', s):
            q = norm(m.group(1))
            if q not in txt[k]:
                out.append((h['no'], it['no'], it['src'], m.group(1), q, txt[k]))
print(len(out))

# 거의 같은데 다른 인용(오탈자 후보)만: 지문 안 같은 길이 구간과 비교
from difflib import SequenceMatcher
print('==== near misses')
def best(q, T):
    n = len(q); bestr = 0; bs = ''
    if n < 4: return 0, ''
    # 첫 두 글자 또는 끝 두 글자가 맞는 자리 후보
    cands = set(m.start() for m in re.finditer(re.escape(q[:2]), T)) | set(max(0, m.end() - n) for m in re.finditer(re.escape(q[-2:]), T))
    for i in cands:
        for L in (n - 1, n, n + 1):
            seg = T[i:i + L]
            r = SequenceMatcher(None, q, seg).ratio()
            if r > bestr: bestr, bs = r, seg
    return bestr, bs
for hn, qn, src, raw, q, T in out:
    if '~' in q or '…' in q: continue
    q2 = re.sub(r'\([^)]*\)|\[[^]]*\]', '', q)
    if q2 and q2 in T: continue
    r, seg = best(q, T)
    if 0.75 <= r < 1: print(f'{hn}회 {qn}번({src}) {r:.2f} 해설‘{raw}’ ↔ 지문/문항 [{seg}]')
