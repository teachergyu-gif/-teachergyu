"""문법 N제 해설 추출: 회 r의 해설 쪽(0부터 3+4(r-1), 4+4(r-1))에서 035~039 해설.
형식: '0NN 답 ⓧ' / '이게 정답!' 정답 풀이 / '왜 답이 아니지?' ①…
줄마다 앞쪽 고딕 머리('035 답 ③', '이게 정답!', '왜 답이 아니지?')와 본문을 나눔(한 줄로 묶여 나오는 경우가 있어서).
줄 잇기: 앞 줄 끝이 공백이면 띄어 씀, 아니면 붙임(낱말 가운데 줄 바뀜).
한컴 PUA 옛한글(U+E000~F8FF)이 든 해설은 pua 개수를 적어 둠(조판 때 원본 잘라 붙이기)."""
import fitz, json, re, sys
d = fitz.open(sys.argv[1])
out = {}
START = re.compile(r'^(?:[①-⑤]\s|[ㄱ-ㅎ]\.\s)')
G = ('YoonGothic', 'YGodic')
for r in range(1, 25):
    L = []
    for p in (3 + 4 * (r - 1), 4 + 4 * (r - 1)):
        for b in d[p].get_text('dict')['blocks']:
            for l in b.get('lines', []):
                sp = [s for s in l['spans'] if s['text']]
                if not sp: continue
                y0 = l['bbox'][1]
                if y0 < 92 or y0 > 745: continue
                k = 0
                while k < len(sp) and (any(g in sp[k]['font'] for g in G) or (k and not sp[k]['text'].strip(' \x01'))): k += 1
                h = ''.join(s['text'] for s in sp[:k]).replace('\x01', ' ').strip()
                rest = sp[k:]
                t = ''.join(s['text'] for s in rest).replace('\x01', ' ')
                x0 = rest[0]['bbox'][0] if rest else l['bbox'][0]
                col = 0 if l['bbox'][0] < 283 else 1
                L.append((p, col, round(l['bbox'][1], 1), l['bbox'][0], h, t, x0, l['bbox'][3]))
    L.sort(key=lambda x: (x[0], x[1], x[2], x[3]))
    cur = None
    for p, col, y, lx0, h, t, x, yb in L:
        if h:
            m = re.match(r'^0(\d\d)\s*답\s*([①-⑤])', h)
            if m:
                cur = out.setdefault(f'{r}-{int(m.group(1))}', dict(ans=m.group(2), paras=[], pg=p + 1, pua=0, box=[[p, col, y]]))
                cur['new'] = True
            elif cur and '정답' in h: cur['new'] = True
            elif cur and '아니지' in h: cur['paras'].append('[오답풀이]'); cur['new'] = True
        if cur is None or not t.strip(): continue
        cur['pua'] += len(re.findall('[\ue000-\uf8ff]', t))
        cur['box'].append([p, col, yb])
        lx = 47.8 if col == 0 else 291.1
        if cur['new'] or (abs(x - lx) < 1.5 and START.match(t)) or cur['paras'][-1] == '[오답풀이]':
            cur['paras'].append(t); cur['new'] = False
        else:
            if re.search(r'[.,?!:;]$', cur['paras'][-1]) and not t.startswith(' '): cur['paras'][-1] += ' '
            cur['paras'][-1] += t
for k, v in out.items():
    v['text'] = [re.sub(r'\s+', ' ', x).strip() for x in v['paras'] if x.strip()]
    del v['paras'], v['new']
json.dump(out, open(sys.argv[2], 'w'), ensure_ascii=False, indent=0)
print(len(out), 'pua:', sorted([k for k in out if out[k]['pua']]))
