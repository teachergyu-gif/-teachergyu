"""청운고 2학년 기말고사 모의고사 N회: parts/*.py(문항·해설 조각) → qb.json, ex/ex.json
원본: ../../청운고 2학년 기말고사 모의고사 2회/src/raw 의 대성 고3 모의수능 문제지·해설지(사용자 제공).
옛한글은 조합형 자모(아래아 U+119E 등)로 적는다.
사용: python3 build.py                       → 정식(ORDER 순서)
      python3 build.py --out 폴더 조각.py …  → 미리보기(그 조각만)"""
import json, os, re, sys
D = os.path.dirname(os.path.abspath(__file__))
P = os.path.basename(os.path.dirname(os.path.dirname(D)))
CIRC = '①②③④⑤'
DS = '대성 {} 고3 모의수능 '   # 출처 머리: DS.format('2022 4월') + '35번'


def ln(s, cls=''):
    return f'<div class="ln{(" " + cls) if cls else ""}">{s}</div>'


def bogi(html, title='<보기>'):
    return {'type': 'bogi', 'title': title, 'html': html}


def q(src, stem, blocks, choices, **kw):
    d = {'part': P, 'src': src, 'stem': stem, 'blocks': blocks, 'choices': choices}
    d.update(kw)
    return d


def ctab(head, rows):
    C = 'style="text-align:center;padding:.5mm 6mm"'
    return ('<table class="ht chtab"><tr><td></td>' + ''.join(f'<td {C}>{h}</td>' for h in head) + '</tr>'
            + ''.join(f'<tr><td>{CIRC[i]}</td>' + ''.join(f'<td {C}>{w}</td>' for w in r) + '</tr>' for i, r in enumerate(rows)) + '</table>')


def pairs(items):
    """[(기호, 문장1, 문장2)] → 선지마다 기호 + 두 문장 괄호 묶음"""
    return [f'<span class="lab">{lab}</span><span class="dlg brc">{a}<br>{b}</span>' for lab, a, b in items]


IMG = lambda f: {'type': 'html', 'html': f'<img class="qimg" src="IMG/{f}">'}
ANS = {'type': 'html', 'html': ''}
A = 'ᆞ'            # 아래아
QS, EX = [], []

ORDER = ['p.py', 'w.py', 'om.py', 's.py', 'd.py', 'm.py', 'hj.py', 'sv.py']   # 정식 순서: 음운→단어→문장→담화→중세→화작→서술형
SWAP = {DS.format('2023 11월') + '39번': '①④', DS.format('2022 5월') + '36번': '②⑤', DS.format('2023 9월') + '37번': '①⑤',
        DS.format('2023 4월') + '화법과 작문 37번': '①④', DS.format('2023 4월') + '화법과 작문 43번': '②⑤'}   # 정답 쏠림 조정: {문항 src: 맞바꿀 두 선지}

args = sys.argv[1:]
out_dir = D
if args[:1] == ['--out']:
    out_dir, args = args[1], args[2:]
for f in (args or [os.path.join(D, 'parts', x) for x in ORDER]):
    n0 = len(QS)
    exec(open(f, encoding='utf8').read())
    assert len(QS) == len(EX), (f, len(QS), len(EX))
    for x, (a, p) in zip(QS[n0:], EX[n0:]):   # 기본 점검: 정답 번호·오답풀이 번호
        if x['choices']:
            assert len(x['choices']) == 5 and a in CIRC and p.startswith(a), (f, x['src'])
            if '[오답풀이]' in p:
                labs = [l[0] for l in p.split('[오답풀이]')[1].split('\n') if l and l[0] in CIRC]
                assert sorted(labs + [a]) == list(CIRC), (f, x['src'], labs)


def _swap(x, e, ab):
    """선지 두 개 자리 맞바꿈(정답 쏠림 조정): 선지·해설 번호 함께"""
    a, p = e
    i, j = CIRC.index(ab[0]), CIRC.index(ab[1])
    assert not x.get('ctab'), x['src']
    x['choices'][i], x['choices'][j] = x['choices'][j], x['choices'][i]
    sw = {ab[0]: ab[1], ab[1]: ab[0]}
    a = sw.get(a, a)
    lines = [(sw[l[0]] + l[1:]) if l[:1] in sw else l for l in p.split('\n')]
    k = lines.index('[오답풀이]')
    wrong = sorted(lines[k + 1:], key=lambda l: CIRC.find(l[0]) if l[:1] in CIRC else 9)
    return a, '\n'.join(lines[:k + 1] + wrong)


for i, x in enumerate(QS):
    if x['src'] in SWAP:
        EX[i] = _swap(x, EX[i], SWAP[x['src']])
# 지문 묶음: 묶음 첫 문항에 set={'count': n, ...}
sid, left = None, 0
for x in QS:
    if x.get('set'):
        sid, left = x['set'], x['set']['count']
    x['_set'] = sid if left > 0 else None
    left -= 1
qs = [dict(x) for x in QS]
seen = set()
for i, x in enumerate(qs, 1):
    x['no'] = i
    st = x.pop('_set'); x.pop('set', None)
    if st is not None and id(st) not in seen:
        seen.add(id(st))
        x['set'] = dict(st, first=i, count=sum(1 for y in qs if y.get('_set') is st) + 1)
for x in qs:
    x.pop('_set', None)
os.makedirs(f'{out_dir}/ex', exist_ok=True)
json.dump({'parts': [P], 'questions': qs}, open(f'{out_dir}/qb.json', 'w'), ensure_ascii=False, indent=1)
json.dump([{'no': i, 'answer': a, 'plain': p} for i, (a, p) in enumerate(EX, 1)], open(f'{out_dir}/ex/ex.json', 'w'), ensure_ascii=False, indent=1)
print(P, len(qs), ''.join(a or '_' for a, _ in EX))
