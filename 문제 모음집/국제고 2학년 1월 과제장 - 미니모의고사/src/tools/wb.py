"""줄 끝 낱말 경계 판단: 줄 끝 토큰 A와 다음 줄 첫 토큰 B가 한 어절(줄 바꿈이 어절 가운데)인지"""
import json, re, math
from collections import Counter
M = '/tmp/claude-0/s/210105667323/scratchpad/mg/'
P = '‘’“”\'"()[]〈〉<>「」『』,.?!…·:;～~-―—'
def norm(t): return t.strip(P)
TOK = Counter(); END = Counter(); START = Counter(); SYL = Counter()
for bk in ('B', 'M'):
    J = json.load(open(M + f'{bk}.json'))
    for pg, v in J.items():
        for l in v['lines']:
            ts = l['t'].split()
            for t in ts[1:-1]:
                n = norm(t)
                if not n or not re.search('[가-힣]', n): continue
                TOK[n] += 1
                END[n[-1]] += 1; START[n[0]] += 1
                for ch in n: SYL[ch] += 1
def pend(c): return (END[c] + 0.5) / (SYL[c] + 1)
def pstart(c): return (START[c] + 0.5) / (SYL[c] + 1)
def join_score(a, b):
    """>0 이면 한 어절로 이어 붙임(줄 바꿈이 어절 가운데). 근거 문자열도 돌려줌"""
    na, nb = norm(a), norm(b)
    if not na or not nb: return -5, 'punct'
    if a[-1] in '.,?!’”)」』>〉' or b[0] in '‘“(「『<〈': return -5, 'punct'
    if not re.search('[가-힣]$', na) or not re.match('[가-힣]', nb): return -2, 'nonhangul'
    s = math.log(1 - pend(na[-1]) + 1e-3) - math.log(pend(na[-1]) + 1e-3) + math.log(1 - pstart(nb[0]) + 1e-3) - math.log(pstart(nb[0]) + 1e-3)
    why = f'syl {s:.1f}'
    j = TOK[na + nb]; ka = TOK[na]; kb = TOK[nb]
    if j: s += 2 + math.log(j + 1); why += f' J{j}'
    if kb >= 2: s -= 1 + math.log(kb); why += f' B{kb}'
    if ka >= 2: s -= 0.5 + 0.5 * math.log(ka); why += f' A{ka}'
    PART = set('가이은는을를의에도만와과로면서고며다요지게여야나랑께며')
    if nb in PART or (len(nb) == 2 and nb in ('에서','으로','에게','하고','까지','부터','처럼','보다','마다','이다','이나','이며','이고','라고','하여','하는','하지','했다','한다','된다','되어','되는','에는','에도','와의','과의','로서','로써','이라','라는','이란','들이','들은','들을','들의')):
        s += 6; why += ' part'
    elif re.match('(하|했|되|된|될|됨|함|한다|해)', nb) and len(nb) <= 5: s += 2.5; why += ' verb'
    if len(na) == 1 and na not in '그이저수것등및또더잘못안한두세네각전후간때온새옛각왜': s += 4; why += ' 1syl'
    return s, why
