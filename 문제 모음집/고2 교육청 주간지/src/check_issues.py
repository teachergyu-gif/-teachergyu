"""회별 문항 수(문제지 기준) = 해설 문항 수 확인 + 회별 정답 분포"""
import json
from collections import Counter
iss = json.load(open('issues.json'))
tot = Counter(); bad = 0
for it in iss:
    nq = nh = 0; ans = []
    for x in it['grammar'] + [it['reading']] + it['lit']:
        u = json.load(open(f"units/{x['exam']}.json")); h = json.load(open(f"hunits/{x['exam']}.json"))
        r = range(x['rng'][0], x['rng'][1] + 1) if x['kind'] == 'set' else [x['no']]
        nq += sum(1 for v in u['units'] if v['kind'] == 'q' and v['no'] in r)
        nh += sum(1 for v in h['units'] if v['kind'] == 'q' and v['no'] in r)
        ans += [h['ans'][str(n)] for n in r]
    c = Counter(ans); tot.update(c)
    if nq != nh or nq != len(ans):
        bad += 1; print('불일치', it['no'], nq, nh, len(ans))
    print(it['no'], nq, '문항', ''.join(map(str, ans)), dict(sorted(c.items())))
print('합계', sum(tot.values()), dict(sorted(tot.items())), '불일치', bad)
