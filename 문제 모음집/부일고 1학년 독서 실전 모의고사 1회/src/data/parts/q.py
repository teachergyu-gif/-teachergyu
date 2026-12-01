# 부일고 1학년 독서 실전 모의고사: data/raw.txt(문항·해설, 이재규T 작성) + data/passages.json(분석서 강의용 지문, 쓰지 않는 기호는 지움) → QS, EX
PS = json.load(open(os.path.join(D, 'passages.json'), encoding='utf8'))
RAW = open(os.path.join(D, 'raw.txt'), encoding='utf8').read()
qpart, epart = RAW.split('==해설==')
N0 = len(QS)
OFF = sum(1 for x in QS if x['choices'])   # 앞 세트(최척전) 객관식 수만큼 번호를 민다


def curly(s):
    """곧은 큰따옴표 쌍 → “ ”"""
    out, open_ = [], True
    for ch in s:
        if ch == '"':
            out.append('“' if open_ else '”'); open_ = not open_
        else:
            out.append(ch)
    return ''.join(out)


def esc_lt(s):
    return s.replace('<', '&lt;').replace('>', '&gt;')


def stem_fmt(s):
    s = esc_lt(curly(s))
    return re.sub(r'(않은|않는|없는)(?= 것은)', r'<u>\1</u>', s)


cur_set = None
lines = [l for l in qpart.split('\n') if l.strip()]
i = 0
while i < len(lines):
    l = lines[i]
    m = re.match(r'^\[(\d+)~(\d+)\] (\w+)$', l)
    if m:
        a, b, key = m.groups()
        cur_set = {'count': int(b) - int(a) + 1, 'rng': f'{int(a) + OFF}～{int(b) + OFF}', 'lines': PS[key]}
        first = True; i += 1; continue
    m = re.match(r'^(\d+)\. (.*)$', l)
    assert m, l
    no, stem = m.groups(); i += 1
    no = str(int(no) + OFF)
    blocks = []
    if i < len(lines) and lines[i] == '<보기>':
        i += 1; body = []
        while not lines[i].startswith('①'):
            t = esc_lt(curly(lines[i]))
            body.append(ln(t, 'hang') if t[:1] in '·[' else ln(t, 'r' if t.startswith('(단,') else ''))
            i += 1
        blocks.append(bogi(''.join(body)))
    ch = []
    for k in range(5):
        assert lines[i].startswith(CIRC[k]), lines[i]
        ch.append(esc_lt(curly(lines[i][1:].strip()))); i += 1
    kw = {'label': no}
    if first:
        kw['set'] = cur_set; first = False
    QS.append(q(f'{no}번', stem_fmt(stem), blocks, ch, **kw))

ents = re.split(r'\n(?=\d+\. [①-⑤]\n)', '\n' + epart.strip())
ents = [e.strip() for e in ents if e.strip()]
assert len(ents) == len(QS) - N0, (len(ents), len(QS) - N0)
for e, x in zip(ents, QS[N0:]):
    head, body = e.split('\n', 1)
    no, ans = head.split('. ')
    assert str(int(no) + OFF) == x['label'], (no, x['label'])
    EX.append((ans.strip(), curly(body.strip())))
