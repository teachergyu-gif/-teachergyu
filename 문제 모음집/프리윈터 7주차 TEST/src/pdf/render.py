"""국제고 1학년 기말 모의고사 PDF판: 1쪽 시험지 머리(제1교시) → 문항(객관식·서답형) → 맨 뒤 정답 및 해설.
사용: python3 render.py data/exam.json 출력.html"""
import json, html, re, sys, os
D = os.path.dirname(os.path.abspath(__file__))
J = os.path.dirname(D)
sys.path.insert(0, J)
import fixes
from layout_overrides import Q_BREAK, SET_BREAK, ANSWER_LINES, CLOSE
try:
    from layout_overrides import SPLIT_CH
except ImportError:
    SPLIT_CH = set()
try:
    from layout_overrides import KEEP_Q
except ImportError:
    KEEP_Q = set()

CIRC = '①②③④⑤'
HEAD = os.environ.get('HEAD', '프리윈터 7주차 TEST')
MODE = os.environ.get('MODE', '')   # q: 문제지, a: 해설지(맨 끝에 빠른 정답), 빈칸: 합본
# (묶음 이름, '작가, 「작품」 단계', 데이터 폴더) — 난이도별 20문항(select.py가 만든 L1~L3), 탄궁가(TG, 해설 없음)
WORKS = [('흰 바람벽 기본', '백석, ｢흰 바람벽이 있어｣ 기본', ['L1']),
         ('흰 바람벽 실전', '백석, ｢흰 바람벽이 있어｣ 실전', ['L2']),
         ('흰 바람벽 고난도', '백석, ｢흰 바람벽이 있어｣ 고난도', ['L3']),
         ('탄궁가', '정훈, ｢탄궁가｣', ['TG'])]


def esc(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'&lt;box&gt;.*?&lt;/box&gt;', lambda m: m.group(0).replace('(', '&#40;'), s)   # 네모 칸 안의 한자 괄호 앞에서는 줄을 끊지 않음(네모가 둘로 갈라지지 않게)
    s = re.sub(r'&lt;(?!/?(?:u|b|box)&gt;)[^&\s]{1,8}&gt;[가-힣]{0,3}', lambda m: '<span class=nw>' + m.group(0) + '</span>', s)   # ‘<조건>에’가 ‘<’ 뒤에서 끊기지 않게
    for t in ('u', 'b'):
        s = s.replace(f'&lt;{t}&gt;', f'<{t}>').replace(f'&lt;/{t}&gt;', f'</{t}>')
    s = re.sub(r'([\u3400-\u9fff\uf900-\ufaff]+)', lambda m: '<span class="hj">' + m.group(1) + '</span>', s)
    # 한자 묶음 앞뒤에서 줄이 바뀌지 않게(괄호·조사와 붙임): 단어 결합자 U+2060
    def nb(m):
        t = m.group(0)
        # 한자어 앞 한글이 4음절 이상이면(산화공덕 등) 가운데에서 끊길 수 있게(줄 간격이 지나치게 벌어지는 것 방지)
        k = re.search(r'([가-힣]{4,})\(?<span class="hj">', t)
        if k:
            h = k.group(1); cut = k.start(1) + len(h) // 2
            return '<span class="nb">' + t[:cut] + '</span><wbr><span class="nb">' + t[cut:] + '</span>'
        return '<span class="nb">' + t + '</span>'
    s = re.sub(r'[^\s<>\u200b]*(?:<span class="hj">[^<]*</span>[^\s<>\u200b]*)+', nb, s)   # \u200b(줄 바꿀 수 있는 자리)에서는 묶지 않음
    s = re.sub(r'&lt;보기 ?\d?&gt;', lambda m: '<span class="nb">' + m.group(0) + '</span>', s)   # ‘<보기2>’가 줄 끝에서 갈라지지 않게
    s = re.sub(r'(?<=\S)\*', '\u2060*', s)   # 주석 표시 *가 앞말과 떨어져 줄 첫머리로 가지 않게
    return s.replace('&lt;box&gt;', '<span class="bx">').replace('&lt;/box&gt;', '</span>')


def hbr(h):
    """지문: 한글 말 뒤 (漢字) 앞에서도 줄이 바뀔 수 있게(차운/(次韻), 이화춘풍/(李花春風)) — 글 간격이 크게 벌어지는 것 방지"""
    return re.sub(r'([가-힣])\((<span class="hj">)', r'\1</span><wbr><span class="nb">(\2', h)


def passage(s, rng=''):
    out = []
    for wi, w in enumerate(s['works']):
        if wi:
            out.append('<div class="ln sp"></div>')
        if w.get('label'):
            out.append(f'<div class="ln tag">{esc(w["label"])}</div>')
        group = None
        # 산문(설명문·수필 등, 한 문단이 아주 긴 글): 문단 첫 줄 들여쓰기(시처럼 내어쓰지 않음)
        pr = ' pr' if (max(len(re.sub(r'<[^>]+>', '', x)) for x in w['lines'].split('\n')) > 100 or '나의 꿈' in (w.get('author') or '')) else ''   # 「나의 꿈」: 산문시
        for l in re.sub(r'(?<=\S)\s+([<(]중략[>)])\s*(?=\n|$)', r'\n\1', w['lines']).split('\n'):   # 줄 끝에 붙은 <중략>은 따로 한 줄
            mi = re.match(r'^@I (\S+)(?: (.*))?$', l)   # 지문 속 그림(img/ 파일), 뒤에 캡션
            if mi:
                cap = f'<div class="figcap">{esc(mi.group(2))}</div>' if mi.group(2) else ''
                out.append(f'<div class="ln fig"><img src="file://{J}/img/{mi.group(1)}">{cap}</div>'); continue
            m = re.match(r'^\{([^{}/]+)\}', l)
            if m:
                group = [m.group(1), []]; l = l[m.end():]
            end = re.search(r'\{/[^{}]+\}$', l)
            if end:
                l = l[:end.start()]
            l = re.sub(r'([㉠-㉭㉮-㉻ⓐ-ⓩⒶ-Ⓩ]) (?=\S)', '\\1\u00a0', l)   # 기호와 뒤 말이 줄 끝에서 떨어지지 않게
            mt = re.match(r'^\s*(\([가-사]\))\s*(.*)$', l) if not w.get('label') else None
            if mt:   # 글 안의 (가)·(나)·(다) 표지: 앞 글과 한 칸 띄우고 굵게 따로 한 줄, 이어지는 글은 다음 줄부터
                if out and 'ln sp' not in out[-1] and 'ln tag' not in out[-1]:
                    out.append('<div class="ln sp"></div>')
                out.append(f'<div class="ln tag">{esc(mt.group(1))}</div>')
                if not mt.group(2):
                    continue
                l = mt.group(2)
            fi = ' fi' if ('흰 바람벽이 있어' in (w.get('author') or '') or '좁다란 방의 흰 바람' in re.sub(r'<[^>]+>|[㉠-㉭ⓐ-ⓩ]\s?', '', w['lines'])) else ''   # 「흰 바람벽이 있어」: 행 첫머리를 들여 써서 새 행과 이어지는 줄을 구별
            ex = ''
            if l.startswith('@Q '): l, ex = l[3:], ' qt'      # 글 속 인용 단락(건우의 글 등): 왼쪽을 들여 씀
            elif l.startswith('@0 '): l, ex = l[3:], ' cont'  # 첫 줄 들여쓰기 없는 단락([중간 줄거리] 등)
            body = hbr(esc(l))
            if ' || ' in l:   # 한시: 번역은 왼쪽, 원문은 오른쪽
                a, b = l.split(' || ', 1)
                body = f'<span class="hk">{hbr(esc(a))}</span><span class="hh">{esc(b)}</span>'; ex += ' hs'
            cell = '<div class="ln sp"></div>' if l.strip() == '' else f'<div class="ln{pr if l.strip() != "(중략)" else " pr nd"}{fi}{ex}">{body}</div>'
            if re.fullmatch(r'\s*[.…·]*\s*[<〈(（\[]\s*중\s*략\s*[>〉)）\]]\s*[.…·]*\s*', l):   # (중략)·<중략>: 가운데 정렬
                cell = f'<div class="ln mid">{esc(l.strip())}</div>'
            if re.fullmatch(r'\s*[<〈(（]\s*제?\s*\d+\s*(?:수|장|연|곡)\s*[>〉)）]\s*', l):   # <1수>, <제19수> 같은 수 표시: 오른쪽 정렬
                cell = f'<div class="ln au">{esc(l.strip())}</div>'
            if group:
                group[1].append(cell)
                if end:
                    out.append(f'<div class="ln brk"><div class="bx2"><span class="lab2">{group[0] if re.match(r"^[㉠-㉻ⓐ-ⓩⒶ-Ⓩ]$", group[0]) else "[" + group[0] + "]"}</span><span class="br2"></span><div>{"".join(group[1])}</div></div></div>')
                    group = None
            else:
                out.append(cell)
        if w.get('author'):
            out.append(f'<div class="ln au">{esc(w["author"])}</div>')
        for n in w.get('notes') or []:   # 작품별 주석
            out.append(f'<div class="ln note">{esc(n)}</div>')
    for n in s.get('notes') or []:
        out.append(f'<div class="ln note">{esc(n)}</div>')
    return f'<div class="u set"><div class="sethd">【{rng}】 {s.get("head") or "다음 글을 읽고 물음에 답하시오."}</div><div class="box">{"".join(out)}</div></div>'


def bogi(b):
    if not b:
        return ''
    if isinstance(b, list):   # <보기 1>·<보기 2>처럼 상자가 여럿
        return ''.join(bogi(x) for x in b)
    if b.get('html') and b.get('title') == '':   # 테두리 없는 표(자음 체계표 등): 그대로
        return f'<div class="qtbl">{b["html"]}</div>'
    if b.get('html'):   # 도식(관계도 등): 미리 짠 html
        return f'<div class="bogi"><div class="bt"><span>{esc(b.get("title") or "<보기>")}</span></div>{b["html"].replace('src="img/', f'src="file://{J}/img/')}</div>'
    if b.get('grid'):   # 인물 관계 도식: 칸마다 가운데 정렬
        t = f'<div class="bt"><span>{esc(b.get("title") or "<보기>")}</span></div>'
        cells = ''.join(f'<div class="gc">{esc(c)}</div>' for r in b['grid'] for c in r)
        return f'<div class="bogi">{t}<div class="dgrid" style="grid-template-columns:repeat({len(b["grid"][0])},auto)">{cells}</div></div>'
    if b.get('table'):
        rows = [list(r) for r in b['table']]
        trs = []
        for r, row in enumerate(rows):
            tds = []
            for c, v in enumerate(row):
                if v == '' and r and c < 2:
                    continue
                rs = 1
                if r + 1 < len(rows) and rows[r + 1][c] == '' and c < 2 and v:
                    rs = 2
                lab = c == 0 and len(re.sub(r'<[^>]+>', '', v)) <= 5   # [A] 같은 짧은 표지 칸: 가운데 정렬
                cell = ''.join(f'<div class="ci{" hi" if re.match(r"^[ㄱ-ㅎ]\.|^[㉠-㉭ⓐ-ⓩ①-⑤]", x) else ""}">{esc(x)}</div>' for x in v.split(chr(10))) if not lab else esc(v)   # ㄱ. ㄴ. 항목은 줄마다 내어쓰기
                tds.append(f'<td rowspan="{rs}"{" class=lab" if lab else ""}>{cell}</td>')
            trs.append('<tr>' + ''.join(tds) + '</tr>')
        if max(len(r) for r in rows) == 2:   # 번역·원문 두 칸 표: 첫 줄도 머리 줄이 아님
            t = (f'<div class="bt"><span>{esc(b.get("title") or "")}</span></div>' if b.get('title') else '')
            short = all(len(re.sub(r'<[^>]+>', '', r[0])) <= 5 for r in rows)
            body = f'<table class="ctab grid two"><colgroup><col style="width:{"15%" if short else "62%"}"><col></colgroup>' + ''.join(trs) + '</table>'
            return f'<div class="bogi tbl">{t}{body}</div>' if t else body
        return '<table class="ctab grid"><colgroup><col class="a"><col class="b"><col></colgroup>' + ''.join(trs) + '</table>'
    title = '<보기>' if b.get('title') is None else b['title']
    if '조건' in (title or ''):   # <조건>: 항목을 (1), (2)…로 다시 매기고 줄마다 내어쓰기
        items = []
        for x in b['text'].split('\n'):
            m = re.match(r'^\s*(?:[-•·]|\d+\s*[.)]|\(\d+\)|[①-⑩])\s*(.*)$', x)
            if m or not items:
                items.append((m.group(1) if m else x).strip())
            elif x.strip():
                items[-1] += ' ' + x.strip()
        items = [re.sub(r'것$', '것.', t) for t in items if t]
        keep = lambda h: re.sub(r'\(\s*[\u3000 ]+\s*\)', lambda m: '<span class="nb">' + m.group(0) + '</span>', h)   # 빈칸 ( )이 줄 끝에서 갈라지지 않게
        body = ''.join(f'<div class="bl bi cj"><span class="no">({k})</span> {keep(hbr(esc(t)))}</div>' for k, t in enumerate(items, 1))
        return f'<div class="bogi cond"><div class="bt"><span>{esc(title)}</span></div>{body}</div>'
    ITEM = re.compile(r'^([ㄱ-ㅎ]\.|[가-하]\. |[㉠-㉭]|[ⓐ-ⓩ]|\(\S\))')
    def kind(x):
        if re.match(r'^[—―]\s', x): return ' bau'   # ‘— 훈민정음 제자해’ 같은 출전 줄: 오른쪽 맞춤
        if re.match(r'^[-―—]\s*\S', x) and re.search(r'[「『｢<]|, ', x): return ' bau'     # 작가 줄(‘- 백석, 「…」’): 오른쪽 맞춤
        if re.match(r'^[-―—]\s*\S', x): return ' bi'      # ‘- …할 것.’ 같은 조건 항목: 왼쪽 맞춤·내어쓰기
        if re.match(r'^\*', x): return ' bnote'       # 주석: 작은 글씨
        if x.startswith('\u3000'): return ' bpi'      # 여러 문단 <보기>: 문단 첫 줄 들여쓰기
        return ' bi' if ITEM.match(x) else ''
    def line(x):
        if not x.strip():
            return '<div class="bl">&nbsp;</div>'
        if x.strip() == '@G':   # 장면 사이 빈 줄
            return '<div class="bl bgap"></div>'
        if x.startswith('@S '):   # 왼쪽을 들여 쓴 줄(‘A : 60℃에서의 …’)
            return '<div class="bl bs">' + hbr(esc(x[3:])) + '</div>'
        m = re.match(r'^([가-힣](?: ?[가-힣]){0,5}(?:\([가-힣 ]+\))?) ?:\s*(.*)$', x)   # ‘학 생: …’, ‘교사 : …’ 같은 대사: 이름 뒤로 내어쓰기
        if m:
            body, lab = m.group(2), ''
            k = re.match(r'^(.*?)\s*[…‥.·]+\s*([ㄱ-ㅎ])$', body)   # 끝의 ‘……… ㄱ’ 표지: 점선은 빼고 오른쪽 끝에 따로
            if k:
                body, lab = k.group(1), f'<span class="slab">{k.group(2)}</span>'
            return f'<div class="bl bsp"><span class="spk">{esc(m.group(1))} :</span><span class="spt">{hbr(esc(body))}</span>{lab}</div>'
        return '<div class="bl' + kind(x) + '">' + hbr(esc(x.lstrip('\u3000'))) + '</div>'
    body = ''.join(line(x) for x in b['text'].split('\n'))
    t = f'<div class="bt"><span>{esc(title)}</span></div>' if title else ''
    return f'<div class="bogi">{t}{body}</div>'


def question(n, q, key=None):
    ex = q.get('extra')
    extra = ''
    if isinstance(ex, dict):
        extra = bogi({'title': ex.get('title') or '', 'text': ex.get('text') or ''})
    elif ex:
        m = re.match(r'^\s*(<[^<>\n]{1,8}>)\s*\n', ex)   # 첫 줄이 ‘<조건>’ 같은 제목이면 <보기>처럼 테두리 가운데 제목으로
        extra = bogi({'title': m.group(1), 'text': ex[m.end():]}) if m else bogi({'title': '', 'text': ex})
    def chtext(t):
        # 선지가 인용 시 + 작가 줄(‘\n- 작가, 「제목」’)이면 작가 줄은 따로 오른쪽 맞춤
        m = re.match(r'^(.*?)\s*\n\s*(-\s*[^\n]+)$', t, re.S)
        if not m:
            return f'<span class="t">{esc(t)}</span>'
        au = re.sub(r'^-\s*', '- ', m.group(2)).replace('<', '「').replace('>', '」')
        return f'<span class="t"><span class="ct">{esc(m.group(1))}</span><span class="cau">{esc(au)}</span></span>'
    def one(i, t):
        hd = ''
        m = re.match(r'^⟦(.*?)⟧', t)   # 선지 묶음 제목(‘(가)와 관련하여,’ 등)
        if m:
            hd = f'<div class="chh">{esc(m.group(1))}</div>'; t = t[m.end():]
        return hd + f'<div class="ch"><span class="c">{CIRC[i]}</span>{chtext(t)}</div>'
    ch = q['ctab'] if q.get('ctab') else ''.join(one(i, t) for i, t in enumerate(q.get('choices') or []))
    if not q.get('ctab') and q.get('choices') and max(len(re.sub(r'<[^>]+>', '', t)) for t in q['choices']) <= 12 and not any(re.search(r'[\u3400-\u9fff]', t) for t in q['choices']):
        ch = f'<div class="chg3">{ch}</div>'   # 짧은 선지(‘ⓐ: 늘어난다는’ 등): 한 줄에 셋씩
    ans = '' if q.get('choices') else f'<div class="ans" style="height:{ANSWER_LINES * 1.75 * 11.2}pt"></div>'
    close = ' data-close="1"' if key in CLOSE else ''
    if key: close += f' data-key="{key[0]}|{key[1]}"'
    num = f'<span class="n sd">[{n}]</span>' if str(n).startswith('서답형') else f'<span class="n">{n}.</span>'
    pts = f' <span class="pt">[{q["points"]}점]</span>' if q.get('points') else ''
    return (f'<div class="u q{" sdq" if str(n).startswith("서답형") else ""}"{close}><div class="qh">{num}<span class="s">{esc(q["stem"])}{pts}</span></div>'
            f'{bogi(q.get("bogi"))}{extra}{ch}{ans}</div>')


def explanation(n, e):
    a = e['answer']
    short = len(a) < 12
    lab = f'[{n}]' if str(n).startswith('서답형') else f'{n}.'
    out = [f'<div class="eh"><span>{lab} {esc(a) if short else ""}</span></div>']
    if not short:
        out.append(f'<div class="ep"><b>[{e.get("tag", "모범 답안")}]</b> {esc(a)}</div>')
    ITEM = r'[ㄱ-ㅎ]\s?[:.]\s'
    def items(body):
        parts = [x.strip() for x in re.split(r'\s+(?=' + ITEM + ')', body) if x.strip()]
        return ''.join(f'<div class="ep gi{" hi" if re.match(ITEM, x) else ""}">{esc(x)}</div>' for x in parts)
    def hang(t):
        m = re.match(r'^((?:[①②③④⑤][\s,·]*)+)(.*)$', t, re.S)
        if m and re.match(ITEM, m.group(2).strip()):   # ㄱ~ㄹ 항목 해설: 선지 번호는 빼고 항목만 줄마다(내어쓰기)
            return items(m.group(2).strip())
        if m and len(re.findall(r'[①②③④⑤]', m.group(1))) > 1:   # 여러 선지를 묶은 해설: ‘②, ③, ④, ⑤ …’ 한 문단, 둘째 줄부터 들여쓰기
            lab = ', '.join(re.findall(r'[①②③④⑤]', m.group(1)))
            return f'<div class="ep gp">{lab} {esc(m.group(2).strip())}</div>'
        m = re.match(r'^([①②③④⑤])\s*(.*)$', t, re.S)
        if m:
            return f'<div class="ep hang"><span class="c">{m.group(1)}</span><span>{esc(m.group(2))}</span></div>'
        if re.match(ITEM, t.strip()):
            return items(t.strip())
        return f'<div class="ep">{esc(t)}</div>'
    if e.get('plain'):
        def pl(p):
            p = p.strip()
            if p in ('[오답풀이]', '[채점 기준]', '[모범 답안]', '[예시 답안]', '[채점 요소]'):
                return f'<div class="ep wr">{p}</div>'
            if re.match(r'^(?:[①-⑤]|[ㄱ-ㅎ]\.)', p):
                return hang(p)
            if p.startswith('*'):   # 채점 항목: 글머리 •
                return f'<div class="ep gc">{esc(p[1:].strip())}</div>'
            if p.startswith('※'):
                return f'<div class="ep gn">{esc(p)}</div>'
            return f'<div class="ep">{esc(p)}</div>'
        out += [pl(p) for p in e['plain'].split('\n') if p.strip()]
    else:
        if e.get('correct'):
            c = a[:1] if a[:1] in CIRC else ''
            out.append(hang((c + ' ' if c else '') + e['correct']))
        if e.get('wrong'):
            out.append('<div class="ep wr">[오답풀이]</div>')
            out += [hang(f'{k} {t}'.strip()) for k, t in e['wrong']]
    return '<div class="u ex">' + ''.join(out) + '</div>'


def qlabel(q, e):
    """빠른 정답 칸: 객관식은 원문자, 선지 없는 문항은 서술형/주관식"""
    a = e['answer'].strip()
    if q.get('choices'):
        return ' '.join(re.findall(r'[①②③④⑤]', a)) or a
    return '서술형'


def quick(exs, per=5):
    """<빠른 정답> 표: 한 줄에 다섯 문항(번호 칸 하늘색)"""
    cells = [(n, qlabel(q, e)) for n, q, e in exs]
    rows = []
    for i in range(0, len(cells), per):
        r = cells[i:i + per]
        r += [('', '')] * (per - len(r))
        rows.append('<tr>' + ''.join(f'<td class="qn">{n}</td><td class="qv{" sm" if len(v) > 1 and v[0] not in CIRC else ""}">{esc(v)}</td>' for n, v in r) + '</tr>')
    return f'<div class="u qa"><div class="qat">빠른 정답</div><table class="qat-t">{"".join(rows)}</table></div>'


def main(data_json, out_html):
    d = json.load(open(data_json))
    exm = {e['no']: e for e in d['ex']}
    body, exs = [], []
    for s in d['sets']:
        rng = s['rng']
        first = s['questions'][0]['no']
        if SET_BREAK.get(('모의', first)) == 'page': body.append('<div class="u brk"></div>')
        elif SET_BREAK.get(('모의', first)) == 'col': body.append('<div class="u colbrk"></div>')
        ps = passage(s, rng)
        if ('모의', first) in KEEP_Q:
            ps = ps.replace('<div class="u set"', '<div class="u set" data-keepq="1"', 1)
        sb = SET_BREAK.get(('모의', first))
        if isinstance(sb, str) and sb.startswith('here'):
            ps = ps.replace('<div class="u set">', f'<div class="u set" data-here="{sb[5:] or 70}">', 1)
        if s.get('works'):   # 지문 없는 단독 문항 묶음은 지문 상자 없음
            body.append(ps)
        for q in s['questions']:
            n = q['no']
            if Q_BREAK.get(('모의', n)) == 'col': body.append('<div class="u colbrk"></div>')
            elif Q_BREAK.get(('모의', n)) == 'page': body.append('<div class="u brk"></div>')
            body.append(question(n, q, ('모의', n)))
            exs.append((n, q, exm[n]))
    # 정답 및 해설: 'N. 정답' → 정답 풀이 → [오답풀이], 맨 끝에 빠른 정답(객관식만)
    qa = quick([x for x in exs if x[1].get('choices')])
    if MODE == 'q':
        pass
    elif MODE == 'a':
        body = ['<div class="u extitle"><span>정답 및 해설</span></div>'] + [explanation(k, e) for k, q, e in exs] + [qa]
    else:
        body += ['<div class="u brk"></div>', '<div class="u extitle"><span>정답 및 해설</span></div>', qa]
        body += [explanation(k, e) for k, q, e in exs]
    YH = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF]*[\u1100-\u11FF\u3165-\u318E][\uAC00-\uD7A3\u1100-\u11FF]*')
    body = [re.sub(r'(<[^>]*>)|([^<]+)', lambda m: m.group(1) or YH.sub(lambda k: '<span class="yh' + (' yi' if re.search('[\u114c\u11f0]', k.group(0)) else '') + '">' + k.group(0) + '</span>', m.group(2)), b) for b in body]   # 옛한글 낱말은 옛한글 글꼴로
    css = (open(f'{D}/exam.css').read() + open(f'{D}/mock.css').read()
           + f'@font-face{{font-family:"YetHangul";src:url("file://{D}/fonts/NanumMyeongjo-YetHangul.woff2") format("woff2")}}.yh{{font-family:"YetHangul","Noto Serif CJK KR",serif}}'
           + '.yh.yi{font-family:"Noto Sans CJK KR",sans-serif;font-weight:350}'   # 옛이응(ᅌ·ᇰ)이 든 낱말: 명조 글꼴은 ㅇ과 구별되지 않아 꼭지가 뚜렷한 고딕으로
           + '.qtbl{margin:1.5mm 4mm}.qtbl table{border-collapse:collapse;width:100%;font-size:9.5pt}.qtbl td,.qtbl th{border:.8px solid #111;padding:1mm 1.2mm;text-align:center;height:6mm}.qtbl th{background:#eee;font-weight:700}'
           + '.bogi table.in{border-collapse:collapse;width:100%;margin:1.2mm 0;font-size:9.3pt}.bogi table.in td,.bogi table.in th{border:.8px solid #111;padding:.8mm 1mm;text-align:center}.bogi table.in th{background:#eee}')
    js = open(f'{D}/paginate.js').read()
    doc = f'''<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body>
<div id="src">{"".join(body)}</div>
<script>window.P0=0;window.HEAD="{HEAD}";window.KYO="{"정답 및 해설" if MODE == "a" else "제1교시"}";window.SUB="";window.LOGO="file://{J}/logo2.jpg";</script>
<script>{js}</script></body></html>'''
    open(out_html, 'w').write(doc)
    print('문항', len(exs))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
