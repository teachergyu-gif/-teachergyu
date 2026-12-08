"""주간지 문제집 조판: 원본 시험지의 줄 띠를 벡터 그대로 A4 2단에 배치, 회별 번호 새로 매김.
사용: python3 compose.py issues.json 출력.pdf [시작회 끝회]"""
import sys, json, os, fitz

H0 = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(H0)
NF = '/usr/share/fonts/truetype/nanum/'
FONT = {k: fitz.Font(fontfile=NF + f) for k, f in dict(
    sq='NanumSquareR.ttf', sqb='NanumSquareB.ttf', sqeb='NanumSquareEB.ttf',
    mj='NanumMyeongjo.ttf', mjb='NanumMyeongjoBold.ttf', mjeb='NanumMyeongjoExtraBold.ttf').items()}
NAVY = (0x29 / 255, 0x33 / 255, 0x4a / 255)
BEIGE = (0xBD / 255, 0xA8 / 255, 0x95 / 255)
GRAY = (.42, .42, .45)
PW, PH = 595.28, 841.89
ML = 28.0; GAP = 17.0
CW = (PW - 2 * ML - GAP) / 2
TOP1, TOP = 112.0, 64.0          # 회 첫 쪽 / 다른 쪽 본문 시작
BOT = 792.0                     # 본문 끝
CIRC = '①②③④⑤'
EXNAME = lambda e: f"{e[:4]}학년도 {int(e[5:])}월 고2 학력평가"

SRC = {}
UNITS = {}


def src(e):
    if e not in SRC:
        SRC[e] = fitz.open(f'{ROOT}/raw/{e}.pdf')
        UNITS[e] = json.load(open(f'{H0}/units/{e}.json'))
    return SRC[e], UNITS[e]


def text(page, x, y, s, f='sq', size=9, color=(0, 0, 0), align='l', spacing=0):
    F = FONT[f]
    w = F.text_length(s, size) + spacing * max(0, len(s) - 1)
    if align == 'c': x -= w / 2
    elif align == 'r': x -= w
    tw = fitz.TextWriter(page.rect, color=color)
    if spacing:
        for ch in s:
            tw.append((x, y), ch, font=F, fontsize=size); x += F.text_length(ch, size) + spacing
    else:
        tw.append((x, y), s, font=F, fontsize=size)
    tw.write_text(page)
    return w


class Strip:
    """원본 띠 하나 → 배치 블록"""
    def __init__(self, e, s, numbox=None, newno=None, gapbefore=0):
        d, u = src(e)
        mid = s['mid']; c = s['c']
        l0 = u['colL']['0'] - 3
        sw = mid - 1.2 - l0
        cx0 = l0 if c == 0 else u['colL']['1'] - 3
        self.e, self.p = e, s['p']
        self.clip = fitz.Rect(cx0, s['y0'], cx0 + sw, s['y1'])
        self.k = CW / sw
        self.h = (s['y1'] - s['y0']) * self.k
        self.numbox, self.newno = numbox, newno
        self.gap = gapbefore
        self.link = s.get('link')
        self.fr = s.get('fr')
        self.refs = s.get('refs') or []
        self.renum = {}

    def xs(self, x):
        return [x + (sx - self.clip.x0) * self.k for sx in (self.fr or [])]

    def draw(self, page, x, y):
        d, _ = src(self.e)
        r = fitz.Rect(x, y, x + CW, y + self.h)
        page.show_pdf_page(r, d, self.p, clip=self.clip)
        for n, a, b_, c_, d_ in self.refs:
            if n in self.renum:
                k = self.k
                rx0 = x + (a - self.clip.x0) * k; ry0 = y + (b_ - self.clip.y0) * k
                rx1 = x + (c_ - self.clip.x0) * k; ry1 = y + (d_ - self.clip.y0) * k
                page.draw_rect(fitz.Rect(rx0 - .3, ry0 - .2, rx1 + .3, ry1 + .2), color=None, fill=(1, 1, 1))
                fs = (ry1 - ry0)
                s = str(self.renum[n]); w = FONT['sqb'].text_length(s, fs * .95)
                text(page, rx1 - w, ry1 - fs * .16, s, 'sqb', fs * .95)
        if self.numbox:
            b = self.numbox; k = self.k
            bx0 = x + (b[0] - self.clip.x0) * k; by0 = y + (b[1] - self.clip.y0) * k
            bx1 = x + (b[2] - self.clip.x0) * k; by1 = y + (b[3] - self.clip.y0) * k
            page.draw_rect(fitz.Rect(bx0 - .6, by0 - .4, bx1 + .8, by1 + .4), color=None, fill=(1, 1, 1))
            fs = (by1 - by0) * 1.0
            text(page, bx0, by1 - fs * .17, f'{self.newno}.', 'mjeb', fs)


HK = 1.1   # 해설 원본 확대 비율(원본 8.6pt → 약 9.5pt)


class HStrip(Strip):
    """해설 원본(3단) 띠"""
    def __init__(self, hd, e, s, numbox=None, newtxt=None, gapbefore=0, font='mjeb'):
        self.e, self.p = e, s['p']
        self.doc = hd
        self.clip = fitz.Rect(s['cx'][0], s['y0'], s['cx'][1], s['y1'])
        self.k = min(HK * 841 / hd[0].rect.width, CW / self.clip.width)
        self.h = (s['y1'] - s['y0']) * self.k
        self.numbox, self.newtxt, self.font = numbox, newtxt, font
        self.gap = gapbefore
        self.link = s.get('link'); self.fr = s.get('fr')

    def draw(self, page, x, y):
        w = self.clip.width * self.k
        page.show_pdf_page(fitz.Rect(x, y, x + w, y + self.h), self.doc, self.p, clip=self.clip)
        if self.numbox:
            b = self.numbox; k = self.k
            bx0 = x + (b[0] - self.clip.x0) * k; by0 = y + (b[1] - self.clip.y0) * k
            bx1 = x + (b[2] - self.clip.x0) * k; by1 = y + (b[3] - self.clip.y0) * k
            page.draw_rect(fitz.Rect(bx0 - .6, by0 - .4, bx1 + .8, by1 + .4), color=None, fill=(1, 1, 1))
            fs = (by1 - by0) * .95
            text(page, bx0, by1 - fs * .2, self.newtxt, self.font, fs)


# 원본 해설에서 빠진 오답 풀이 보충(이재규T 자료 검토)
SUPP = {
    ('2021_09', 28): "③ ㉡('A는 A이다')에 의거한 주장은 과거의 A를 기억하고 있어야 가능하다. 즉 ㉠이 있어야 ㉡에 의거한 주장이 성립하는 것이지, ㉡이 성립해야만 ㉠이 성립하는 것은 아니다.",
    ('2021_09', 30): "② '건강한 삶을 살아갈 수 없듯이'의 '살아가다'는 '삶을 꾸려 나가다'의 의미로 쓰였으므로 '영위(營爲)할'과 바꿔 쓸 수 있다.",
}


def wrap(s, w, f, size):
    out, cur = [], ''
    for tok in s.split(' '):
        t = (cur + ' ' + tok).strip()
        if FONT[f].text_length(t, size) <= w:
            cur = t
        else:
            out.append(cur); cur = tok
    out.append(cur)
    return out


def supp_block(s, fs):
    size = fs * .92; lh = size * 1.6
    lines = wrap(s, CW - 40, 'mj', size)
    h = lh * len(lines) + 8

    def fn(p, x, y):
        p.draw_rect(fitz.Rect(x, y + 2, x + CW, y + h - 1), color=None, fill=(.95, .95, .97))
        p.draw_line((x, y + 2), (x, y + h - 1), color=NAVY, width=1.6)
        text(p, x + 5, y + 4 + size * 1.05, '보충', 'sqb', size * .9, NAVY)
        for i, l in enumerate(lines):
            text(p, x + 30, y + 4 + size * 1.05 + i * lh, l, 'mj', size)
    return Gen(h, fn, 3)


HSRC = {}


def hsrc(e):
    if e not in HSRC:
        h = json.load(open(f'{H0}/hunits/{e}.json'))
        HSRC[e] = (fitz.open(f'{ROOT}/해설원본/{e}.pdf'), h)
    return HSRC[e]


def hunit_blocks(e, kind, rng=None, no=None, num0=1):
    """해설: 세트(머리 + 문항별) 또는 단독 문항. 반환 [(kind, blocks)], 다음 번호, [(새 번호, 정답)]"""
    hd, h = hsrc(e)
    us = h['units']
    fs = 8.6 * HK
    tag = f"{EXNAME(e)}  {rng[0]}～{rng[1]}번" if kind == 'set' else f"{EXNAME(e)}  {no}번"
    out, ans = [], []
    n = num0

    def tagline():
        return Gen(fs * 1.3, lambda p, x, y: text(p, x + CW, y + fs * .95, tag, 'sq', fs * .74, GRAY, 'r'), 0)

    def qblocks(q, n):
        a = h['ans'][str(q['no'])]
        lab = Gen(fs * 1.45, lambda p, x, y, n=n, a=a: (
            p.draw_rect(fitz.Rect(x, y + .5, x + fs * 4.6, y + fs * 1.3), color=None, fill=NAVY, radius=.3),
            text(p, x + fs * 2.3, y + fs * 1.03, f'정답 {CIRC[a - 1]}', 'sqb', fs * .8, (1, 1, 1), 'c')), 0)
        bl = [lab]
        for i, s in enumerate(q['strips']):
            prv = q['strips'][i - 1] if i else None
            g = 0
            if prv and s.get('gap') is not None and (s['p'], s['c']) == (prv['p'], prv['c']):
                g = min((s['y0'] - prv['y1']) * HK, 8)
            st = HStrip(hd, e, s, q['numbox'] if i == 0 else None, f'{n}.' if i == 0 else None, max(0, g))
            if i == 0:
                st.link = None
            bl.append(st)
        if (e, q['no']) in SUPP:
            bl.append(supp_block(SUPP[(e, q['no'])], fs))
        ans.append((n, a))
        return bl

    if kind == 'set':
        a, b = rng
        qs = [x for x in us if x['kind'] == 'q' and a <= x['no'] <= b]
        new_a, new_b = n, n + len(qs) - 1
        intro = [x for x in us if x['kind'] == 'intro' and x.get('next') == a]
        blk = [tagline()]
        if intro and a >= 16:
            it = intro[-1]
            for i, s in enumerate(it['strips']):
                nb = it.get('numbox') if i == 0 else None
                blk.append(HStrip(hd, e, s, nb, f'[{new_a}∼{new_b}]' if nb else None, 1 if i else 0, 'mjb'))
        for i, q in enumerate(qs):
            out.append(('q', (blk if i == 0 else []) + qblocks(q, n))); n += 1
    else:
        q = [x for x in us if x['kind'] == 'q' and x['no'] == no][0]
        out.append(('q', [tagline()] + qblocks(q, n))); n += 1
    return out, n, ans


class Gen:
    """새로 쓰는 줄(세트 머리, 출처)"""
    link = None

    def __init__(self, h, fn, gap=0):
        self.h, self.fn, self.gap = h, fn, gap

    def draw(self, page, x, y):
        self.fn(page, x, y)


def unit_blocks(e, kind, rng=None, no=None, num0=1):
    """세트 또는 단독 문항 → [(블록 목록, 통째로 둘지)] 와 새 번호 매김"""
    d, u = src(e)
    us = u['units']
    out = []
    n = num0
    k = CW / (u['colL']['0'] - 3 and (us[0]['strips'][0]['mid'] - 1.2 - (u['colL']['0'] - 3)))
    fs = 11.2 * k * (d[0].rect.width / 841)   # 원본 본문 크기 환산
    tag = f"{EXNAME(e)}  {rng[0]}～{rng[1]}번" if kind == 'set' else f"{EXNAME(e)}  {no}번"

    def tagline(gap):
        return Gen(fs * 1.25, lambda p, x, y: text(p, x + CW, y + fs * .95, tag, 'sq', fs * .78, GRAY, 'r'), gap)

    def strips(unit, first_gap):
        bl = []
        ss = unit['strips']
        pc = lambda s: (s['p'], s['c'])
        # 원본 단 경계에서 상자를 닫던 가로선(글자 없는 얇은 띠)은 버린다 — 이어 붙이면 지문 가운데 선이 생김
        keep = [s for i, s in enumerate(ss) if not (s.get('hl') and 0 < i < len(ss) - 1 and
                (pc(ss[i + 1]) != pc(s) or pc(ss[i - 1]) != pc(s)))]
        unit = dict(unit, strips=keep)
        for i, s in enumerate(unit['strips']):
            g = first_gap if i == 0 else (min((s['y0'] - unit['strips'][i - 1]['y1']) * CW / 330, 12) if s.get('gap') is not None and s['c'] == unit['strips'][i - 1]['c'] and s['p'] == unit['strips'][i - 1]['p'] else 0)
            st = Strip(e, s, gapbefore=max(0, g))
            if i == 0:
                st.link = None
            bl.append(st)
        return bl

    if kind == 'set':
        a, b = rng
        head = [x for x in us if x['kind'] == 'sethead' and x['set'] == [a, b]][0]
        psg = [x for x in us if x['kind'] == 'passage' and x['set'] == [a, b]][0]
        qs = [x for x in us if x['kind'] == 'q' and a <= x['no'] <= b]
        new_a, new_b = n, n + len(qs) - 1
        rmap = {q['no']: n + i for i, q in enumerate(qs)}
        rest = head['text'].split(']', 1)[1].strip()
        hs = f'[{new_a}∼{new_b}] {rest}'
        blk = [tagline(0), Gen(fs * 1.55, lambda p, x, y: text(p, x, y + fs * 1.05, hs, 'mj', fs), 0)]
        blk += strips(psg, 2)
        out.append(('passage', blk))
        for q in qs:
            sb = strips(q, 0)
            sb[0] = Strip(e, q['strips'][0], q['numbox'], n); sb[0].link = None
            out.append(('q', sb)); n += 1
        for _, bl in out:
            for b in bl:
                if isinstance(b, Strip):
                    b.renum = rmap
    else:
        q = [x for x in us if x['kind'] == 'q' and x['no'] == no][0]
        sb = strips(q, 0)
        sb[0] = Strip(e, q['strips'][0], q['numbox'], n); sb[0].link = None
        out.append(('q', [tagline(0)] + sb)); n += 1
    return out, n


class Layout:
    def __init__(self, doc):
        self.doc = doc
        self.pages = []

    def new_page(self, first=False, issue=None):
        p = self.doc.new_page(width=PW, height=PH)
        self.pages.append(p)
        self.page, self.col, self.first = p, 0, first
        self.y = TOP1 if first else TOP
        self.top = self.y
        header(p, len(self.doc), first, issue)
        return p

    def next_col(self):
        if self.col == 0:
            self.col = 1; self.y = self.top
        else:
            self.new_page(False, self.issue)

    @property
    def x(self):
        return ML + self.col * (CW + GAP)

    def room(self):
        return BOT - self.y

    def put(self, b, gap):
        if self.y > self.top + .1:
            self.y += gap
        if self.y + b.h > BOT + 2:
            print('  !! 넘침', self.issue, len(self.doc), round(self.y + b.h - BOT, 1), 'pt')
        b.draw(self.page, self.x, self.y)
        self.y += b.h

    def place_unit(self, kind, blocks, ugap):
        colh = BOT - TOP
        total = sum(b.h + b.gap for b in blocks) + ugap
        whole = kind == 'q' and total <= colh * .62
        if whole:
            need = total
        else:
            # 머리(출처·세트 머리)와 첫 묶음은 함께: 첫 띠 묶음이 작으면 통째로, 크면 띠 3개까지
            k0 = next((t for t, b in enumerate(blocks) if isinstance(b, Strip)), 0)
            j = k0 + 1
            while j < len(blocks) and blocks[j].link:
                j += 1
            gh = sum(b.h + b.gap for b in blocks[k0:j])
            upto = j if gh <= colh * .45 else k0 + 3
            if kind == 'q':
                upto = max(upto, k0 + 2)
            need = sum(b.h + b.gap for b in blocks[:upto]) + ugap
        if self.y > self.top + .1 and self.room() < need:
            self.next_col()
        # 묶음(세로선으로 이어진 띠들): 작으면 통째로 옮기고, 크면(상자 지문) 나누되 자른 곳에 상자 선을 닫는다
        i, n = 0, len(blocks)
        prev = None
        while i < n:
            j = i + 1
            while j < n and blocks[j].link:
                j += 1
            gh = sum(b.h + b.gap for b in blocks[i:j])
            g0 = ugap if i == 0 else blocks[i].gap
            if not whole and gh <= colh * .45 and self.y > self.top + .1 and self.room() < gh + g0:
                self.next_col()
            for t in range(i, j):
                b = blocks[t]
                g = ugap if t == 0 else b.gap
                if self.y > self.top + .1 and self.room() < b.h + g:
                    boxed = getattr(b, 'fr', None) and len(b.fr) >= 2 and prev is not None and getattr(prev, 'fr', None) and len(prev.fr) >= 2
                    if boxed:
                        xs = prev.xs(self.x)
                        self.page.draw_line((min(xs), self.y), (max(xs), self.y), color=(0, 0, 0), width=.36 * b.k)
                    self.next_col()
                    if boxed:   # 원본 쪽 흰 바탕이 덮지 않도록 띠를 그린 뒤에 윗선
                        xs = b.xs(self.x); y = self.y
                        self.put(b, g)
                        self.page.draw_line((min(xs), y + .2), (max(xs), y + .2), color=(0, 0, 0), width=.36 * b.k)
                        prev = b
                        continue
                self.put(b, g)
                prev = b
            i = j


MODE = 'q'


def short(x):
    if x['kind'] == 'q':
        return f"{x['exam'][2:4]}.{int(x['exam'][5:])}월 {x['no']}번"
    return f"{x['exam'][2:4]}.{int(x['exam'][5:])}월 {x['rng'][0]}～{x['rng'][1]}번"


def toc(front, issues):
    """차례: 회마다 문법·독서·문학 구성과 시작 쪽"""
    rows = []
    for it in issues:
        g = ' · '.join(x.get('cat') or '/'.join(dict.fromkeys(x['cats'])) for x in it['grammar'])
        rd = it['reading']
        fld = {'주제통합(과학+사회)': '주제 통합'}.get(rd['field'], rd['field'])
        lit = ' / '.join(x['works'][0].split(', ', 1)[1] + (' 외' if len(x['works']) > 1 else '') for x in it['lit'])
        rows.append((it['no'], g, f"{fld} – {rd['topic'].split('(')[0]}", lit, it['_start']))
    per = 48
    for k in range(0, len(rows), per):
        p = front.new_page(width=PW, height=PH)
        text(p, ML, 62, 'CONTENTS', 'sqeb', 22, NAVY, spacing=1.5)
        text(p, PW - ML, 62, '고2 교육청 기출 주간지' + (' · 정답 및 해설' if MODE == 'a' else ''), 'sqb', 10, NAVY, 'r')
        p.draw_line((ML, 72), (PW - ML, 72), color=NAVY, width=1.6)
        y = 92
        cols = [ML, ML + 40, ML + 128, ML + 300, PW - ML]
        for t, x in zip(['회', '문법', '독서', '문학', '쪽'], cols):
            text(p, x if t != '쪽' else x, y, t, 'sqb', 8.5, GRAY, 'r' if t == '쪽' else 'l')
        y += 6
        p.draw_line((ML, y), (PW - ML, y), color=(.6, .6, .65), width=.4)
        rh = (PH - 70 - y) / per
        for n, g, rd, lit, pg in rows[k:k + per]:
            y += rh
            text(p, cols[0], y - 4, f'제 {n}회', 'sqb', 8.4, NAVY)
            text(p, cols[1], y - 4, g, 'sq', 7.6)
            def fit(s, w, f, size):
                while FONT[f].text_length(s, size) > w and len(s) > 4:
                    s = s[:-2] + '…' if not s.endswith('…') else s[:-3] + '…'
                return s
            text(p, cols[2], y - 4, fit(rd, 166, 'sq', 7.6), 'sq', 7.6)
            text(p, cols[3], y - 4, fit(lit, 205, 'mj', 7.6), 'mj', 7.6)
            text(p, cols[4], y - 4, str(pg), 'sqb', 8.4, (0, 0, 0), 'r')
            p.draw_line((ML, y), (PW - ML, y), color=(.85, .85, .88), width=.3)


def quick_table(allans):
    """빠른 정답: 한 줄에 5문항씩 표"""
    rows = [allans[i:i + 5] for i in range(0, len(allans), 5)]
    rh, th = 15.0, 16.0
    h = th + rh * len(rows) + 4

    def fn(p, x, y):
        p.draw_rect(fitz.Rect(x, y, x + CW, y + th), color=None, fill=NAVY)
        text(p, x + 8, y + 11.3, '빠른 정답', 'sqb', 9, (1, 1, 1))
        cw = CW / 5
        for r, row in enumerate(rows):
            yy = y + th + r * rh
            for j, (n, a) in enumerate(row):
                xx = x + j * cw
                p.draw_rect(fitz.Rect(xx, yy, xx + cw * .42, yy + rh), color=(.55, .55, .6), fill=(.93, .94, .96), width=.4)
                p.draw_rect(fitz.Rect(xx + cw * .42, yy, xx + cw, yy + rh), color=(.55, .55, .6), width=.4)
                text(p, xx + cw * .21, yy + 10.6, str(n), 'sqb', 8.6, (0, 0, 0), 'c')
                text(p, xx + cw * .71, yy + 10.8, CIRC[a - 1], 'mj', 9.6, (0, 0, 0), 'c')
    return Gen(h, fn, 0)


def header(p, pno, first, issue):
    if first:
        text(p, PW / 2, 44, f'고2 교육청 기출 주간지', 'sqb', 12.5, NAVY, 'c')
        text(p, PW / 2, 76, '국어 영역' if MODE == 'q' else '정답 및 해설', 'sqeb', 25, (0, 0, 0), 'c')
        # 회차 표시(남색 상자, 베이지 글씨)
        r = fitz.Rect(ML, 46, ML + 66, 76)
        p.draw_rect(r, color=None, fill=NAVY)
        text(p, r.x0 + 33, 59, 'WEEKLY', 'sqb', 6.5, BEIGE, 'c', 1.2)
        text(p, r.x0 + 33, 72.5, f'제 {issue}회', 'sqeb', 12, (1, 1, 1), 'c')
        bx = fitz.Rect(PW - ML - 50, 60, PW - ML, 77)
        p.draw_rect(bx, color=(0, 0, 0), width=1.1, radius=.18)
        text(p, bx.x0 + 25, 72.6, '이재규T', 'sqeb', 10.5, (0, 0, 0), 'c')
        text(p, PW - ML, 40, str(pno), 'mjeb', 22, (0, 0, 0), 'r')
        p.draw_line((ML, 88), (PW - ML, 88), color=(0, 0, 0), width=1.9)
        p.draw_line((ML, 91), (PW - ML, 91), color=(0, 0, 0), width=.55)
    else:
        if pno % 2 == 0:
            text(p, ML, 44, str(pno), 'mjeb', 22, (0, 0, 0), 'l')
        else:
            text(p, PW - ML, 44, str(pno), 'mjeb', 22, (0, 0, 0), 'r')
        text(p, PW / 2, 41, 'RICH ACADEMY', 'sq', 12, NAVY, 'c', 2.2)
        bx = fitz.Rect(PW - ML - 50, 28, PW - ML, 44) if pno % 2 == 0 else fitz.Rect(ML, 28, ML + 50, 44)
        p.draw_rect(bx, color=(0, 0, 0), width=1.1, radius=.18)
        text(p, bx.x0 + 25, 40, '이재규T', 'sqeb', 10, (0, 0, 0), 'c')
        p.draw_line((ML, 51), (PW - ML, 51), color=(0, 0, 0), width=1.2)
    # 단 구분선
    top = (TOP1 if first else TOP) - 4
    p.draw_line((PW / 2, top), (PW / 2, BOT + 2), color=(0, 0, 0), width=.45)


def footer(doc):
    total = len(doc)
    for i, p in enumerate(doc):
        if p.number == 0 and getattr(doc, '_cover', False):
            continue
        bw, bh = 36.5, 16.0
        x0, y0 = PW / 2 - bw / 2, 806
        p.draw_rect(fitz.Rect(x0, y0, x0 + bw, y0 + bh), color=(0, 0, 0), width=.6)
        p.draw_line((x0, y0 + bh), (x0 + bw, y0), color=(0, 0, 0), width=.4)
        text(p, x0 + 3.2, y0 + 7.6, str(i + 1), 'mj', 8.4)
        text(p, x0 + bw - 3.2, y0 + bh - 2.2, str(total), 'mj', 8.4, align='r')


def build(issues, out, lo=1, hi=48):
    doc = fitz.open()
    L = Layout(doc)
    for it in issues:
        if not lo <= it['no'] <= hi:
            continue
        L.issue = it['no']
        L.new_page(True, it['no'])
        it['_start'] = len(doc)
        n = 1
        if MODE == 'a':
            allans = []; plan = []
            for sec in [it['grammar'], [it['reading']], it['lit']]:
                for x in sec:
                    us, n, an = hunit_blocks(x['exam'], x['kind'], rng=x.get('rng'), no=x.get('no'), num0=n)
                    allans += an; plan.append(us)
            qt = quick_table(allans)
            L.place_unit('q', [qt], 0)
            for us in plan:
                for j, (kind, bl) in enumerate(us):
                    L.place_unit(kind, bl, 14 if j == 0 else 9)
            it['_pages'] = len(doc)
            continue
        for sec in [it['grammar'], [it['reading']], it['lit']]:
            for x in sec:
                if x['kind'] == 'set':
                    us, n = unit_blocks(x['exam'], 'set', rng=x['rng'], num0=n)
                else:
                    us, n = unit_blocks(x['exam'], 'q', no=x['no'], num0=n)
                for j, (kind, bl) in enumerate(us):
                    ug = 16 if j == 0 else (14 if kind == 'q' and us[j - 1][0] == 'passage' else 13)
                    L.place_unit(kind, bl, ug)
        it['_pages'] = len(doc)
    footer(doc)
    front = fitz.open()
    cv = fitz.open(os.environ['COVER']) if os.environ.get('COVER') else None
    if cv:
        front.insert_pdf(cv)
    toc(front, [it for it in issues if lo <= it['no'] <= hi])
    doc.insert_pdf(front, start_at=0)
    doc.subset_fonts()
    doc.save(out, garbage=3, deflate=True)
    print('ok', out, len(doc), 'pages', os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__':
    if os.environ.get('MODE') == 'a':
        MODE = 'a'
    iss = json.load(open(sys.argv[1]))
    a = sys.argv[3:5]
    build(iss, sys.argv[2], *(int(x) for x in a))
