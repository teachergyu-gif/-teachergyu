# 마지막 세트: 부일고 1학년 고전시가·현대시 문제 은행(사용자 제공 HWP)에서 옮김 — data/lit.json(지문·문항·해설)
# 1회: 김기홍, 「농부사」 + 이덕무, 「농부의 집에 쓰다」 / 2회: 신석정, 「청산백운도」 + 오세영, 「등산」 + 이황, 「도산십이곡」
LT = json.load(open(os.path.join(D, 'lit.json'), encoding='utf8'))
LOFF = sum(1 for x in QS if x['choices'])


def lstem(s):
    s = s.replace('<', '&lt;').replace('>', '&gt;')
    return re.sub(r'(않은|않는|없는)(?= 것은)', r'<u>\1</u>', s)


n = len(LT['qs'])
LSET = {'count': n, 'rng': f'{LOFF + 1}～{LOFF + n}', 'lines': LT['lines']}
for i, (qq, e) in enumerate(zip(LT['qs'], LT['ex'])):
    blocks = [bogi(''.join(ln(t) for t in qq['bogi']))] if qq.get('bogi') else []
    kw = {'label': str(LOFF + i + 1)}
    if i == 0:
        kw['set'] = LSET
    QS.append(q(f'문학 {i + 1}번', lstem(qq['stem']), blocks, qq['ch'], **kw))
    EX.append((e['ans'], '\n'.join(e['lines'])))
