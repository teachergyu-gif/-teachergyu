"""국제고 2학년 윈터스쿨 1월 교재, 1단원(CDS 프리미엄) 시험판: 학원 자료 양식 v1.0 Word."""
import json, sys, copy
from docx import Document
from docx.shared import Pt, Mm, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import fixes

U = json.load(open('unit1.json'))
SP = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else {}   # 여백 나누기 값(2차)
OUT = sys.argv[1] if len(sys.argv) > 1 else 'out.docx'

NAVY = '243B5E'; GRAY = '656263'
HCR = '함초롬돋움'; NB = '나눔바른고딕'
BOOK = '국제고 2학년 윈터스쿨 1월 교재'
FOOT_R = '국제고 2학년 국어'
COLW = (186 - 5.4) / 2      # 단 폭 mm


def tw(mm): return int(round(mm * 56.6929))


def el(tag, **attrs):
    e = OxmlElement(tag)
    for k, v in attrs.items():
        e.set(qn(k), str(v))
    return e


def set_font(run, font, size, bold=None, color=None, spacing=None):
    rpr = run._r.get_or_add_rPr()
    rf = rpr.find(qn('w:rFonts'))
    if rf is None:
        rf = el('w:rFonts'); rpr.insert(0, rf)
    for a in ('w:ascii', 'w:hAnsi', 'w:eastAsia', 'w:cs'):
        rf.set(qn(a), font)
    run.font.size = Pt(size)
    if bold is not None: run.font.bold = bold
    if color: run.font.color.rgb = RGBColor.from_string(color)
    if spacing is not None:
        s = el('w:spacing', **{'w:val': int(round(spacing * 20))}); rpr.append(s)


def pfmt(p, align='j', before=0, after=0, line=1.0, left=0, hang=0, first=0, keep_next=False, keep_lines=True, right=0):
    pf = p.paragraph_format
    p.alignment = {'j': WD_ALIGN_PARAGRAPH.JUSTIFY, 'l': WD_ALIGN_PARAGRAPH.LEFT, 'c': WD_ALIGN_PARAGRAPH.CENTER,
                   'r': WD_ALIGN_PARAGRAPH.RIGHT}[align]
    pf.space_before = Pt(before); pf.space_after = Pt(after)
    pf.line_spacing = line
    if left or hang: pf.left_indent = Mm(left + hang)
    if hang: pf.first_line_indent = Mm(-hang)
    if first: pf.first_line_indent = Mm(first)
    if right: pf.right_indent = Mm(right)
    pf.keep_with_next = keep_next
    pf.keep_together = keep_lines
    pf.widow_control = True
    # 한글과 영문, 숫자 사이 자동 간격 끔(원문 띄어쓰기 그대로)
    ppr = p._p.get_or_add_pPr()
    ppr.append(el('w:wordWrap', **{'w:val': '0'}))   # 한글 어절 단위 줄 나눔(Word '한글 단어 잘림 허용' 끔)
    ppr.append(el('w:autoSpaceDE', **{'w:val': '0'})); ppr.append(el('w:autoSpaceDN', **{'w:val': '0'}))
    return p


def add_runs(p, runs, font, size, bold=False, spacing=None, ubold=False):
    for t, f in runs:
        if not t: continue
        r = p.add_run(t)
        b = bold or 'b' in f
        sz = size
        if 'num' in f:
            b = True
            r.font.superscript = True
        set_font(r, font, sz, bold=b, spacing=spacing)
        if 'u' in f:
            r.font.underline = True
            if ubold: r.font.bold = True
        if 'sub' in f: r.font.subscript = True
        if 'box' in f:
            rpr = r._r.get_or_add_rPr()
            rpr.append(el('w:bdr', **{'w:val': 'single', 'w:sz': 4, 'w:space': 0, 'w:color': '000000'}))
    return p


def txt(p, s, font, size, bold=False, color=None, spacing=None):
    r = p.add_run(s); set_font(r, font, size, bold=bold, color=color, spacing=spacing); return r


def tabs(p, stops):
    pf = p.paragraph_format
    for pos, al in stops:
        pf.tab_stops.add_tab_stop(Mm(pos), {'l': WD_TAB_ALIGNMENT.LEFT, 'c': WD_TAB_ALIGNMENT.CENTER,
                                            'r': WD_TAB_ALIGNMENT.RIGHT}[al])


def borders(target, sides, sz=6, color='000000', val='single'):
    """target: tcPr or tblPr or pPr element; sides: dict side->(on)."""
    tag = {'w:tcPr': 'w:tcBorders', 'w:tblPr': 'w:tblBorders', 'w:pPr': 'w:pBdr'}[target.tag.replace(
        '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}', 'w:')]
    b = target.find(qn(tag))
    if b is None:
        b = el(tag); target.append(b)
    for s in sides:
        e = b.find(qn('w:' + s))
        if e is None:
            e = el('w:' + s); b.append(e)
        e.set(qn('w:val'), val); e.set(qn('w:sz'), str(sz)); e.set(qn('w:space'), '0'); e.set(qn('w:color'), color)
    return b


def no_borders(tbl):
    tblPr = tbl._tbl.tblPr
    borders(tblPr, ['top', 'left', 'bottom', 'right', 'insideH', 'insideV'], sz=0, val='nil')


def cell_margins(tbl, top=0.7, bottom=0.7, left=1.8, right=1.8):
    tblPr = tbl._tbl.tblPr
    m = el('w:tblCellMar')
    for s, v in (('top', top), ('left', left), ('bottom', bottom), ('right', right)):
        m.append(el('w:' + s, **{'w:w': tw(v), 'w:type': 'dxa'}))
    tblPr.append(m)


def fixed(tbl, widths_mm, indent=0):
    tbl.autofit = False
    tblPr = tbl._tbl.tblPr
    tblPr.append(el('w:tblLayout', **{'w:type': 'fixed'}))
    tblW = tblPr.find(qn('w:tblW'))
    if tblW is None:
        tblW = el('w:tblW'); tblPr.append(tblW)
    tblW.set(qn('w:w'), str(tw(sum(widths_mm)))); tblW.set(qn('w:type'), 'dxa')
    if indent:
        tblPr.append(el('w:tblInd', **{'w:w': tw(indent), 'w:type': 'dxa'}))
    grid = tbl._tbl.tblGrid
    for gc, w in zip(grid.findall(qn('w:gridCol')), widths_mm):
        gc.set(qn('w:w'), str(tw(w)))
    for row in tbl.rows:
        trPr = row._tr.get_or_add_trPr()
        trPr.append(el('w:cantSplit'))
        for c, w in zip(row.cells, widths_mm):
            c.width = Mm(w)


def first_par(cell):
    return cell.paragraphs[0]


def box(container, width, inner, title=None, font=HCR, size=8.5, spacing=None, after=4, indent=0, sz=6):
    """1×1 상자(테두리 0.75pt). inner(cell) 로 내용 채움."""
    t = container.add_table(rows=1, cols=1)
    fixed(t, [width], indent)
    borders(t._tbl.tblPr, ['top', 'left', 'bottom', 'right'], sz=sz)
    cell_margins(t)
    c = t.rows[0].cells[0]
    p = first_par(c)
    if title:
        pfmt(p, 'c', after=1, keep_next=True)
        txt(p, title, font, size, bold=True, spacing=spacing)
        p = None
    inner(c, p)
    gap = container.add_paragraph(); pfmt(gap, 'l', after=0, line=1.0)
    set_font(gap.add_run(''), font, max(1, after))
    gap.paragraph_format.space_after = Pt(0)
    return t, gap


def cell_par(cell, p=None):
    return p if p is not None else cell.add_paragraph()


def set_cols(section, n, space=5.4, sep=True):
    sectPr = section._sectPr
    cols = sectPr.find(qn('w:cols'))
    if cols is None:
        cols = el('w:cols'); sectPr.append(cols)
    cols.set(qn('w:num'), str(n)); cols.set(qn('w:space'), str(tw(space)))
    if n > 1 and sep: cols.set(qn('w:sep'), '1')


def page_setup(s):
    s.page_width = Mm(210); s.page_height = Mm(297)
    s.top_margin = Mm(15); s.bottom_margin = Mm(15); s.left_margin = Mm(12); s.right_margin = Mm(12)
    s.header_distance = Mm(8); s.footer_distance = Mm(8)


def col_break(p):
    p.add_run().add_break(WD_BREAK.COLUMN)


# ---------------------------------------------------------------- 문서
doc = Document()
st = doc.styles['Normal']
st.font.size = Pt(8.5)
rpr = st.element.get_or_add_rPr()
rf = el('w:rFonts', **{'w:ascii': HCR, 'w:hAnsi': HCR, 'w:eastAsia': HCR, 'w:cs': HCR}); rpr.insert(0, rf)
st.paragraph_format.space_after = Pt(0)
# 문서 기본: 한국어, 금칙 처리
settings = doc.settings.element
lang = el('w:lang', **{'w:val': 'en-US', 'w:eastAsia': 'ko-KR'}); rpr.append(lang)

dd = doc.styles.element.find(qn('w:docDefaults'))
ppd = dd.find(qn('w:pPrDefault'))
if ppd is None:
    ppd = el('w:pPrDefault'); dd.append(ppd)
if ppd.find(qn('w:pPr')) is None: ppd.append(el('w:pPr'))
ppd.find(qn('w:pPr')).append(el('w:autoSpaceDE', **{'w:val': '0'})); ppd.find(qn('w:pPr')).append(el('w:autoSpaceDN', **{'w:val': '0'}))
ppr_d = st.element.get_or_add_pPr()
ppr_d.append(el('w:autoSpaceDE', **{'w:val': '0'})); ppr_d.append(el('w:autoSpaceDN', **{'w:val': '0'}))
for sn in ('Header', 'Footer'):
    try:
        sty = doc.styles[sn]; tb = sty.element.find(qn('w:pPr'))
        if tb is not None and tb.find(qn('w:tabs')) is not None: tb.remove(tb.find(qn('w:tabs')))
    except KeyError:
        pass
s0 = doc.sections[0]; page_setup(s0)

# 머리말(머리띠): 남색 세로 막대 | 제목 11pt 굵게 남색 | 로고 자리
hdr = s0.header
ht = hdr.add_table(rows=1, cols=3, width=Mm(186))
fixed(ht, [1.4, 186 - 1.4 - 36, 36])
no_borders(ht)
borders(ht._tbl.tblPr, ['bottom'], sz=6, color=NAVY)
cell_margins(ht, 0.3, 1.0, 0, 0)
c0, c1, c2 = ht.rows[0].cells
shd = el('w:shd', **{'w:val': 'clear', 'w:color': 'auto', 'w:fill': NAVY}); c0._tc.get_or_add_tcPr().append(shd)
pfmt(first_par(c0), 'l'); txt(first_par(c0), '', NB, 11)
p = first_par(c1); pfmt(p, 'l', left=2.5); txt(p, BOOK, NB, 11, bold=True, color=NAVY)
p = first_par(c2); pfmt(p, 'r'); txt(p, 'RICH ACADEMY', NB, 11, bold=True, color=NAVY)
for c in (c0, c1, c2):
    c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
hp = hdr.paragraphs[0]; pfmt(hp, 'l'); set_font(hp.add_run(''), NB, 2)
hdr._element.remove(hp._p); hdr._element.append(hp._p)

# 꼬리말: 남색 가는 선 / 왼쪽 워드마크 자리(파일 받기 전 비움) / 가운데 쪽 번호 / 오른쪽 학교 학년 과목
ftr = s0.footer
fp = ftr.paragraphs[0]; pfmt(fp, 'l', before=0)
borders(fp._p.get_or_add_pPr(), ['top'], sz=4, color=NAVY)
fp._p.pPr.find(qn('w:pBdr')).find(qn('w:top')).set(qn('w:space'), '4')
tabs(fp, [(93, 'c'), (185.8, 'r')])
txt(fp, '\t', NB, 9, bold=True, color=NAVY)
r = fp.add_run(); set_font(r, NB, 9, bold=True, color=NAVY)
fc = el('w:fldSimple', **{'w:instr': 'PAGE'}); fr = el('w:r'); fr.append(copy.deepcopy(r._r.rPr)); t_ = el('w:t'); t_.text = '1'; fr.append(t_); fc.append(fr)
fp._p.append(fc)
r2 = fp.add_run('\t' + FOOT_R); set_font(r2, NB, 9.5, bold=True, color=NAVY)

# ---- 1단: 단원 제목
body = doc
p = doc.paragraphs[0] if doc.paragraphs else doc.add_paragraph()
pfmt(p, 'l', before=0, after=2, keep_next=True)
txt(p, U['title'], NB, 13, bold=True, color=NAVY)

# ---- 2단: 지문과 문항
s1 = doc.add_section(WD_SECTION.CONTINUOUS); page_setup(s1); set_cols(s1, 2)
FS = 8.5; SPC = -0.4
p = doc.add_paragraph(); pfmt(p, 'l', after=3, keep_next=True)
txt(p, U['lead'], HCR, FS, bold=True, spacing=SPC)

for k, para in enumerate(U['passage']):
    if k == U['bracketA']:
        t = doc.add_table(rows=1, cols=2)
        fixed(t, [COLW - 6, 6]); no_borders(t); cell_margins(t, 0, 0, 0, 1.2)
        a, b = t.rows[0].cells
        borders(a._tc.get_or_add_tcPr(), ['right'], sz=6)
        pa = first_par(a); pfmt(pa, 'j', after=0, keep_lines=False); add_runs(pa, para, HCR, FS, spacing=SPC)
        b.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        pb = first_par(b); pfmt(pb, 'c'); txt(pb, '[A]', HCR, FS, bold=True)
        g = doc.add_paragraph(); pfmt(g, 'l', after=SP.get('pgap', 0)); set_font(g.add_run(''), HCR, 4)
        continue
    p = doc.add_paragraph(); pfmt(p, 'j', after=4 + SP.get('pgap', 0), keep_lines=False)
    add_runs(p, para, HCR, FS, spacing=SPC)

CH = '①②③④⑤'


def question(n, q, brk=False):
    stem = fixes.repl(q['stem'], f'{n}번 발문')
    stem = [[t.replace(' [3점]', '').replace('[3점]', ''), f] for t, f in stem]
    if any('[3점]' in t for t, f in q['stem']):
        fixes.LOG.append((f'{n}번 발문', '[3점] 삭제(교재에는 배점을 적지 않음)'))
    p = doc.add_paragraph()
    if brk: col_break(p)
    pfmt(p, 'j', before=SP.get(f'q{n}', 0), after=2, hang=3.6, keep_next=True)
    txt(p, f'{n}.\t', HCR, FS, bold=True, spacing=SPC)
    tabs(p, [(3.6, 'l')])
    add_runs(p, stem, HCR, FS, bold=True, spacing=SPC, ubold=True)
    if q.get('bogi'):
        bg = q['bogi']

        def inner(cell, p0):
            for para in bg['text']:
                pp = cell_par(cell, p0); p0 = None
                pfmt(pp, 'j', after=1.5, keep_next=True, keep_lines=True); add_runs(pp, para, HCR, FS, spacing=SPC)
            if bg.get('table'):
                rows = bg['table']
                it = cell.add_table(rows=len(rows), cols=3)
                fixed(it, [17, 29, 33], indent=(COLW - 3.6 - 79) / 2)
                borders(it._tbl.tblPr, ['top', 'left', 'bottom', 'right', 'insideH', 'insideV'], sz=4)
                cell_margins(it, 0.4, 0.4, 0.8, 0.8)
                for ri, row in enumerate(rows):
                    for ci, v in enumerate(row):
                        cc = it.rows[ri].cells[ci]; cc.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                        pp = first_par(cc); pfmt(pp, 'c', keep_next=True); txt(pp, v, HCR, FS, spacing=SPC)
            if bg.get('note'):
                pp = cell.add_paragraph(); pfmt(pp, 'r', before=1); txt(pp, bg['note'], HCR, 7.5, spacing=SPC)
        box(doc, COLW - 3.6, inner, title='< 보 기 >', after=3, indent=3.6, size=FS, spacing=SPC)
    if q.get('short'):
        p = doc.add_paragraph(); pfmt(p, 'l', left=3.6)
        tabs(p, [(3.6 + 17 * i, 'l') for i in range(1, 5)])
        txt(p, '\t'.join(f'{CH[i]} {v}' for i, v in enumerate(q['short'])), HCR, FS, spacing=SPC)
        return p
    last = None
    for i, c in enumerate(q['choices']):
        runs = [[t, f] for t, f in c]
        runs[0][0] = runs[0][0][1:].lstrip()          # 번호 떼기
        p = doc.add_paragraph(); pfmt(p, 'j', hang=4.5, left=3.6, keep_next=(i < 4))
        tabs(p, [(3.6 + 4.5, 'l')])
        txt(p, CH[i] + '\t', HCR, FS, spacing=SPC)
        add_runs(p, runs, HCR, FS, spacing=SPC)
        last = p
    return last


BRK = SP.get('breaks', {'2': True})
for i, q in enumerate(U['questions']):
    question(i + 1, q, brk=BRK.get(str(i + 1), False))

# ---- 1단: 어휘 확인 + 사고구술 (나눔바른고딕)
s2 = doc.add_section(WD_SECTION.NEW_PAGE); page_setup(s2); set_cols(s2, 1)
BS = 9.5


def title(s, before=0):
    p = doc.add_paragraph(); pfmt(p, 'l', before=before, after=4, keep_next=True)
    txt(p, s, NB, 12, bold=True, color=NAVY)


title('지문/문제 속 어휘 확인')
vt = doc.add_table(rows=(len(U['vocab']) + 1) // 2, cols=4)
fixed(vt, [30, 61, 30, 61 + 4]); no_borders(vt); cell_margins(vt, 0.5, 0.5, 0, 2)
for k, w in enumerate(U['vocab']):
    r_, c_ = divmod(k, 2)
    a = vt.rows[r_].cells[c_ * 2]; b = vt.rows[r_].cells[c_ * 2 + 1]
    pa = first_par(a); pfmt(pa, 'l', before=4); txt(pa, '• ' + w, NB, BS, bold=True)
    for j in range(2):
        pb = first_par(b) if j == 0 else b.add_paragraph()
        pfmt(pb, 'l', before=4 if j == 0 else 0, line=1.0)
        set_font(pb.add_run(' '), NB, BS + 2)
        borders(pb._p.get_or_add_pPr(), ['bottom'], sz=4, color='A6A6A6', val='dotted')
g = doc.add_paragraph(); pfmt(g, 'l'); set_font(g.add_run(''), NB, 6)

title('이재규T의 지문 독해 사고구술', before=10)
LS = 1.3
for it in U['think']:
    k = it['k']
    if k == 'para':
        p = doc.add_paragraph(); pfmt(p, 'l', before=7, after=1, keep_next=True, line=LS)
        txt(p, it['t'], NB, BS, bold=True)
    elif k == 'sent':
        p = doc.add_paragraph(); pfmt(p, 'j', before=3.5, after=0.5, keep_next=True, line=LS)
        add_runs(p, it['runs'], NB, BS)
    elif k == 'quote':
        runs = fixes.all_fix(it['runs'], '사고구술')
        t0 = runs[0][0]
        p = doc.add_paragraph()
        if t0[:1] in CH:
            runs[0][0] = t0[1:].lstrip()
            pfmt(p, 'j', left=5, hang=4.5, after=0.5, line=LS); tabs(p, [(9.5, 'l')])
            txt(p, t0[0] + '\t', NB, BS, bold=True)
        else:
            pfmt(p, 'j', left=5, after=0.5, line=LS)
        add_runs(p, runs, NB, BS, bold=True)
    elif k == 'tip':
        runs = fixes.all_fix(it['runs'], '사고구술 이Tip')
        t0 = runs[0][0]
        m = t0.find(')') + 1
        p = doc.add_paragraph(); pfmt(p, 'j', left=5, before=3, after=1.5, line=LS, keep_next=True)
        txt(p, t0[:m].replace('  ', ' '), NB, 9, bold=True)
        runs[0][0] = t0[m:]
        add_runs(p, runs, NB, 9)
    elif k == 'tipbox':
        def inner(cell, p0, runs=it['runs']):
            pp = cell_par(cell, p0); pfmt(pp, 'j', line=1.25); add_runs(pp, runs, NB, 8.5)
        box(doc, 186 - 5, inner, font=NB, indent=5, after=2)

# ---- 문제 해설: 제목 1단, 본문 2단
s3 = doc.add_section(WD_SECTION.NEW_PAGE); page_setup(s3); set_cols(s3, 1)
title('이재규T의 문제 해설')
s4 = doc.add_section(WD_SECTION.CONTINUOUS); page_setup(s4); set_cols(s4, 2)
ES = 8.5; EL = 1.2


def rate_table(e):
    t = doc.add_table(rows=2, cols=6)
    fixed(t, [12] + [10.5] * 5)
    borders(t._tbl.tblPr, ['top', 'left', 'bottom', 'right', 'insideH', 'insideV'], sz=4)
    cell_margins(t, 0.3, 0.3, 0.5, 0.5)
    hd = ['정답률'] + list(CH)
    for ci in range(6):
        for ri, v in enumerate([hd[ci], '' if ci == 0 else e['rate'][ci - 1]]):
            c = t.rows[ri].cells[ci]; c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            pp = first_par(c); pfmt(pp, 'c', keep_next=True)
            bold = ci > 0 and CH[ci - 1] == e['ans']
            txt(pp, v, NB, 7.5, bold=bold)
    a = t.rows[0].cells[0].merge(t.rows[1].cells[0])
    g = doc.add_paragraph(); pfmt(g, 'l'); set_font(g.add_run(''), NB, 3)


def bogi_box(n):
    q = U['questions'][n - 1]
    bg = q['bogi']

    def inner(cell, p0):
        if n == 4:
            paras = [U['bogi4_numbered']]
        else:
            paras = bg['text']
        for para in paras:
            pp = cell_par(cell, p0); p0 = None
            pfmt(pp, 'j', after=1.5, line=EL); add_runs(pp, para, NB, ES - 0.5)
        if bg.get('table'):
            rows = bg['table']
            it = cell.add_table(rows=len(rows), cols=3)
            fixed(it, [16, 27, 33], indent=(COLW - 3.6 - 76) / 2)
            borders(it._tbl.tblPr, ['top', 'left', 'bottom', 'right', 'insideH', 'insideV'], sz=4)
            cell_margins(it, 0.3, 0.3, 0.8, 0.8)
            for ri, row in enumerate(rows):
                for ci, v in enumerate(row):
                    cc = it.rows[ri].cells[ci]; cc.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                    pp = first_par(cc); pfmt(pp, 'c'); txt(pp, v, NB, ES - 1)
        if bg.get('note'):
            pp = cell.add_paragraph(); pfmt(pp, 'r', before=1); txt(pp, bg['note'], NB, 7)
    box(doc, COLW, inner, title='< 보 기 >', font=NB, size=ES - 0.5, after=3)


for e in U['exp']:
    n = e['n']
    p = doc.add_paragraph()
    if SP.get('ebreaks', {}).get(str(n)): col_break(p)
    pfmt(p, 'l', before=SP.get(f'e{n}', 0 if n == 1 else 8), after=2, keep_next=True)
    txt(p, f'{n}. 정답: {e["ans"]}', NB, 10, bold=True)
    rate_table(e)
    if e.get('bogi'): bogi_box(n)
    if e.get('check'):
        rows = [fixes.all_fix(x['runs'], f'{n}번 해설 확인 사항') for x in e['check']]

        def inner(cell, p0, rows=rows):
            for i_, runs in enumerate(rows):
                pp = cell_par(cell, p0); p0 = None
                t0 = runs[0][0]
                if i_ == 0:
                    pfmt(pp, 'l', after=1, line=EL); add_runs(pp, runs, NB, ES, bold=True); continue
                if t0.startswith('→'):
                    pfmt(pp, 'l', left=4.5, line=EL)
                elif t0[:2] in ('1)', '2)', '3)', '4)'):
                    runs[0][0] = t0[2:].lstrip(); pfmt(pp, 'l', hang=4.5, line=EL); tabs(pp, [(4.5, 'l')])
                    txt(pp, t0[:2] + '\t', NB, ES)
                else:
                    pfmt(pp, 'l', left=9, line=EL)
                add_runs(pp, runs, NB, ES)
        box(doc, COLW, inner, font=NB, after=3)
    for bi, b in enumerate(e['blocks']):
        for xi, x in enumerate(b):
            k = x['k']; runs = fixes.all_fix(x['runs'], f'{n}번 해설')
            p = doc.add_paragraph()
            if k == 'choice' and sum(ch in ''.join(t for t, f in runs) for ch in CH) > 2:
                items = [v for v in ''.join(t for t, f in runs).split() if v not in CH]
                pfmt(p, 'l', before=2, keep_next=True, line=EL)
                tabs(p, [(17 * i, 'l') for i in range(1, 5)])
                txt(p, '\t'.join(f'{CH[i]} {v}' for i, v in enumerate(items)), NB, ES, bold=True)
                continue
            if k == 'choice':
                first = xi == 0 or b[xi - 1]['k'] != 'choice'
                t0 = runs[0][0]; runs[0][0] = t0[1:].lstrip()
                pfmt(p, 'j', before=(SP.get(f'b{n}', 5) if (first and bi > 0) else (2 if first else 0)), hang=4.5,
                     keep_next=True, line=EL)
                tabs(p, [(4.5, 'l')])
                txt(p, t0[0] + '\t', NB, ES, bold=True)
                add_runs(p, runs, NB, ES, bold=True)
            elif k == 'ground':
                pfmt(p, 'j', before=1.5, line=EL, keep_next=True, keep_lines=False)
                txt(p, x['label'] + ' ', NB, ES - 0.5, bold=True)
                add_runs(p, runs, NB, ES - 0.5)
            elif k == 'exp':
                pfmt(p, 'j', before=1.5, line=EL, keep_lines=False)
                txt(p, '[해설] ', NB, ES, bold=True)
                add_runs(p, runs, NB, ES)
            elif k == 'note':
                pfmt(p, 'j', before=1.5, line=EL, keep_lines=False)
                add_runs(p, runs, NB, ES)

import ooxml_order
print('reordered', ooxml_order.fix_doc(doc))
doc.save(OUT)
json.dump(sorted(set(fixes.LOG)), open('fixlog.json', 'w'), ensure_ascii=False, indent=0)
print('saved', OUT, len(set(fixes.LOG)), 'fixes')
