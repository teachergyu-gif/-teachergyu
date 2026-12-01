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

ORDER = ["ccj.py", "gram.py", "q.py", "lit.py"]
SWAP = {'문학 1번': '②④', '문법 2번': '①③', '16번': '④⑤', '18번': '①④'}   # 정답 쏠림 조정(최척전 1번 ②→①, 숙향전 ④ 3개)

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
# 구성 맞춤(객관식 20·서답형 4~5, 사용자 지정): parts/post.py 의 DROP(삭제)·CONV(서답형으로 돌림)·ADD(서답형 추가) → 번호·묶음 범위 다시 매김
DROP, CONV, ADD = set(), {}, []
_pp = os.path.join(D, 'parts', 'post.py')
if os.path.exists(_pp) and not args:
    exec(open(_pp, encoding='utf8').read())
_own, _cur, _left = [], None, 0
for x in QS:
    if x.get('set'):
        _cur, _left = x['set'], x['set']['count']
    _own.append(_cur if _left > 0 else None)
    _left -= 1
_out = []
for x, e, o in zip(QS, EX, _own):
    s = x['src']
    if s in DROP:
        continue
    if s in CONV:
        _st, _bl, _ex = CONV[s]
        x = dict(x, stem=_st, blocks=_bl, choices=[])
        x.pop('ctab', None)
        e = ('', _ex)
    _out.append((x, e, o))
    for _after, _xx, _ee in ADD:
        if _after == s:
            _out.append((_xx, ('', _ee), o))
assert all(s in [x['src'] for x in QS] for s in list(DROP) + list(CONV) + [a for a, _, _ in ADD]), 'post.py src 확인'
QS[:], EX[:] = [], []
_seen = set()
for x, e, o in _out:
    x = dict(x)
    x.pop('set', None)
    if o is not None and id(o) not in _seen:
        _seen.add(id(o))
        o['count'] = sum(1 for y in _out if y[2] is o)
        x['set'] = o
    QS.append(x)
    EX.append(e)
_k = _m = 0
for x in QS:
    if x['choices']:
        _k += 1
        x['label'] = str(_k)
    else:
        _m += 1
        x['label'] = f'[서답형 {_m}]'
for i, x in enumerate(QS):
    st = x.get('set')
    if st:
        grp = QS[i:i + st['count']]
        ob = [y['label'] for y in grp if not y['label'].startswith('[')]
        sv = [y['label'][1:-1] for y in grp if y['label'].startswith('[')]
        r = (f'{ob[0]}～{ob[-1]}' if len(ob) > 1 else ob[0]) if ob else ''
        st['rng'] = ', '.join(p for p in [r] + sv if p)
# 서답형 답 쓸 여백(사용자 지정: 상자 없이 빈 공간만): 두 문장 5줄, 세 문장 7줄, 그 밖 6줄
for x in QS:
    if not x['choices'] and not any(b.get('ansl') for b in x['blocks']):
        _s = x['stem'] + json.dumps(x['blocks'], ensure_ascii=False)
        _n = 7 if '세 문장' in _s else 5 if '두 문장' in _s else 6
        x['blocks'] = x['blocks'] + [{'type': 'html', 'ansl': 1, 'html': f'<div style="height:{_n * 10}mm"></div>'}]   # 상자·줄 없이 빈 여백만(사용자 지정)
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
