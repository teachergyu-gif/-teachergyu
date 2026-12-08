"""정답표 ↔ 해설 본문 대조: 해설에 나오지 않은 원문자(①~⑤)가 하나뿐이면 그것이 정답과 같아야 한다."""
import json, glob, fitz, re
CIRC = '①②③④⑤'
alt = dict(zip('檾檿櫀櫁櫂', CIRC))
bad = []
for f in sorted(glob.glob('src/hunits/*.json')):
    e = f[-12:-5]
    d = json.load(open(f)); doc = fitz.open(d['src'])
    for u in d['units']:
        if u['kind'] != 'q': continue
        t = ''
        for s in u['strips']:
            t += doc[s['p']].get_text(clip=fitz.Rect(s['cx'][0], s['y0'], s['cx'][1], s['y1']))
        t = ''.join(alt.get(c, c) for c in t)
        seen = {c for c in CIRC if c in t}
        miss = [CIRC.index(c) + 1 for c in CIRC if c not in seen]
        a = d['ans'][str(u['no'])]
        if len(miss) == 1 and miss[0] != a:
            bad.append((e, u['no'], 'ans', a, 'missing', miss))
        if len(miss) == 0:
            # 정답 번호가 맨 앞 '정답' 표기로 나오는 형식일 수 있음 → 첫 원문자 확인
            pass
print(len(bad)); [print(b) for b in bad]
