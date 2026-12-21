"""회별 해설 데이터: out/q.pdf.json의 문항(원본 출처) → 정답·해설 문단. 출력 ex.json"""
import json, re
meta = json.load(open('out/q.pdf.json'))
EB, EM, EG = json.load(open('E_B.json')), json.load(open('E_M.json')), json.load(open('E_G.json'))
QB, QM = json.load(open('Q_B.json')), json.load(open('Q_M.json'))
out = []
for h in meta:
    items = []
    for it in h['items']:
        if it['src'] in 'BM':
            E = EB if it['src'] == 'B' else EM
            Q = QB if it['src'] == 'B' else QM
            e = E[str(it['sq'])]
            paras = [' '.join(x.strip() for x in p) for p in e['paras']]
            qa = Q.get(str(it['sq']))
            items.append(dict(no=it['no'], src=f"{it['src']}{it['sq']}", ans=e['ans'], quick=qa, paras=paras, gen=it['gen']))
        else:
            e = EG[it['sq']]
            items.append(dict(no=it['no'], src=f"G{it['sq']}", ans=e['ans'], quick=None, paras=e['text'], gen=it['gen'], pua=e['pua']))
    out.append(dict(no=h['no'], items=items))
json.dump(out, open('ex.json', 'w'), ensure_ascii=False, indent=1)
bad = [(h['no'], i['no'], i['src'], i['ans'], i['quick']) for h in out for i in h['items'] if i['quick'] and i['quick'] != i['ans']]
print('mismatch', bad)
for h in out:
    for i in h['items']:
        s = ' '.join(i['paras'])
        for m in re.finditer(r'.{12}(?:\d+번|RICH|ACADEMY|이재규|정답 및)(?!\s*답).{6}', s):
            print(h['no'], i['no'], i['src'], m.group(0))
        if not i['paras'] or i['paras'][0].startswith('[오답'): print('EMPTY', h['no'], i['no'], i['src'])
        # 정답 풀이 첫 문단이 정답 번호로 시작하는지
        if i['src'][0] in 'BM' and not i['paras'][0].startswith(i['ans']): print('first', h['no'], i['no'], i['src'], i['paras'][0][:30])
