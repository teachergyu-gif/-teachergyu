"""48회 배정표 만들기 → issues.json
- 홀수 회: 현대시 + 고전시가 / 짝수 회: 현대소설 + 고전소설 (2021_03 백석+정훈 혼합 세트는 같은 시험의 희곡 「전하」와 한 회)
- 비문학: 사회 → 과학·기술 → 인문 순환(각 16)
- 문법 2문항: 홀수 회 = 시험지의 2문항 세트, 짝수 회 = 단독 2문항(단어·문장 우선, 음운·중세국어 보충)
- 한 회 안에서 같은 시험지가 겹치지 않게, 같은 작품(수남방옹가·전가팔곡)은 멀리 떨어뜨림"""
import json, random

inv = json.load(open('inventory.json'))
EX = sorted(inv)
U = {e: json.load(open(f'units/{e}.json')) for e in EX}
rng_of = lambda s: [int(x) for x in s['rng'].replace('～', '~').split('~')]

# 문학
M, G, NM, NG = [], [], [], []
special = None
for e in EX:
    for s in inv[e]['sets']:
        if s['type'] != '문학':
            continue
        gs = s['genres']; it = dict(exam=e, kind='set', rng=rng_of(s), genres=gs,
                                    works=[f"{w['author']}, 「{w['title']}」" for w in s['works']])
        if '현대시' in gs and '고전시가' in gs:
            special = it; continue
        if '현대시' in gs: M.append(it)
        elif '고전시가' in gs: G.append(it)
        elif '현대소설' in gs: NM.append(it)
        elif '고전소설' in gs: NG.append(it)
        elif any(x.startswith('극') for x in gs): drama = it
assert len(M) == len(G) == 23 and len(NM) == len(NG) == 24, (len(M), len(G), len(NM), len(NG))

# 비문학
pool = {'사회': [], '과기': [], '인문': []}
for e in EX:
    for s in inv[e]['sets']:
        if s['type'] != '독서':
            continue
        f = s['field']
        k = '사회' if f == '사회' else '과기' if f in ('과학', '기술') or f.startswith('주제통합') else '인문' if f == '인문' else None
        if k:
            pool[k].append(dict(exam=e, kind='set', rng=rng_of(s), field=f, topic=s['topic']))
def even_pick(xs, n):
    if len(xs) <= n: return xs
    return [xs[round(i * (len(xs) - 1) / (n - 1))] for i in range(n)]
for k in pool:
    pool[k] = even_pick(pool[k], 16)

# 문법
gsets, gsolo = [], {'단어': [], '문장': [], '음운': [], '중세국어': []}
for e in EX:
    gs = [u['set'] for u in U[e]['units'] if u['kind'] == 'sethead' and u['set'][0] < 16][0]
    cats = {g['no']: g for g in inv[e]['grammar']}
    gsets.append(dict(exam=e, kind='set', rng=gs, cats=[cats[n]['cat'] for n in range(gs[0], gs[1] + 1)],
                      topics=[cats[n]['topic'] for n in range(gs[0], gs[1] + 1)]))
    for n, g in cats.items():
        if gs[0] <= n <= gs[1] or g['cat'] not in gsolo:
            continue
        gsolo[g['cat']].append(dict(exam=e, kind='q', no=n, cat=g['cat'], topic=g['topic']))
ph = even_pick(gsolo['음운'], 6) + even_pick(gsolo['중세국어'], 5)


def build(seed):
    r = random.Random(seed)
    m, g, nm, ng = M[:], G[:], NM[:], NG[:]
    for x in (m, g, nm, ng): r.shuffle(x)
    poems = [[a, b] for a, b in zip(m, g)] + [[special, drama]]
    r.shuffle(poems)
    novels = [[a, b] for a, b in zip(nm, ng)]
    bi = {k: v[:] for k, v in pool.items()}
    for v in bi.values(): r.shuffle(v)
    gs = gsets[:]; r.shuffle(gs)
    w, s_, o = gsolo['단어'][:], gsolo['문장'][:], ph[:]
    for x in (w, s_, o): r.shuffle(x)
    pairs = [[s_.pop(), o.pop()] for _ in range(11)] + [[w.pop(), s_.pop()] for _ in range(12)] + [[w.pop(), w.pop()]]
    r.shuffle(pairs)
    issues = []
    for i in range(48):
        n = i + 1
        gram = [gs[i // 2]] if n % 2 else pairs[i // 2]
        bk = ['사회', '과기', '인문'][i % 3]
        lit = poems[i // 2] if n % 2 else novels[i // 2]
        issues.append(dict(no=n, grammar=gram, reading=bi[bk][i // 3], lit=lit))
    return issues


def ok(issues):
    for it in issues:
        ex = [x['exam'] for x in it['grammar']] + [it['reading']['exam']] + [x['exam'] for x in it['lit']]
        lit_ex = [x['exam'] for x in it['lit']]
        if it['lit'][0] is special:
            lit_ex = []
        if len(set(lit_ex)) < len(lit_ex): return False
        if it['reading']['exam'] in [x['exam'] for x in it['lit']]: return False
        if len(set(x['exam'] for x in it['grammar'])) < len(it['grammar']) and it['grammar'][0]['kind'] == 'q': return False
    def where(pred):
        return [it['no'] for it in issues for x in it['lit'] if pred(x)]
    for key in ('수남방옹가', '전가팔곡'):
        w = where(lambda x: any(key in t for t in x['works']))
        if len(w) == 2 and abs(w[0] - w[1]) < 12: return False
    return True


for seed in range(10000):
    iss = build(seed)
    if ok(iss):
        break
print('seed', seed)
json.dump(iss, open('issues.json', 'w'), ensure_ascii=False, indent=1)
for it in iss:
    g = ' + '.join(f"{x['exam']}:{x['rng'] if x['kind']=='set' else x['no']}" for x in it['grammar'])
    rd = it['reading']
    print(it['no'], '|', g, '|', rd['exam'], rd['field'], rd['topic'][:12], '|', ' / '.join(x['exam'] + ' ' + ','.join(w.split(', ')[1] for w in x['works']) for x in it['lit']))
