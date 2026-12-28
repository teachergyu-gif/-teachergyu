"""고2 모의고사 10개년 기출 비문학과 문학 (4권, 권마다 10회) 만들기: 미니모의고사(국제고 2학년 1월 과제장) 양식
사용: python3 build.py 1~4 출력.pdf"""
import pymupdf as fitz, sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frame
from frame import *
import qcomp, ecomp
G = frame.G
COVER_SRC = '/home/user/-teachergyu/covers/월간지/부산외고 1학년 비문학 월간지 표지.pdf'
HINFO = '리치아카데미 | 고2'
def keys_of(vol):
    ks = sorted(os.path.basename(f)[:-5] for f in os.listdir(G + '/units') if f.endswith('.json'))
    return ks[(vol - 1) * 10:vol * 10]          # 40회를 10회씩 4권
def yr_of(ks):
    (y0, m0), (y1, m1) = ks[0].split('_'), ks[-1].split('_')
    return f'{y0}년 {int(m0)}월~{y1}년 {int(m1)}월'
def cover(title):
    d = fitz.open(COVER_SRC); p = d[0]
    r = p.search_for('부산외고 1학년 비문학 월간지')[0]
    p.add_redact_annot(fitz.Rect(r.x0 - 2, r.y0 - 1, r.x1 + 2, r.y1 + 1), fill=False)
    p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=0)
    F = fitz.Font(fontfile='/usr/share/fonts/truetype/nanum/NanumSquareEB.ttf')
    w = F.text_length(title, 20)
    tw = fitz.TextWriter(p.rect, color=NAVY)
    tw.append((555.6 - w, 714.6), title, font=F, fontsize=20)
    tw.write_text(p)
    return d
def toc(pg, title, rows):
    """춘향전 문제 은행 목차 쪽 모양: RICH ACADEMY · 이재규T, 큰 제목, 남색 줄, 회차별 문제/해설 쪽"""
    text(pg, LX, 100, 'RICH ACADEMY', 'sqeb', 15, (0.35, 0.39, 0.47), spacing=0.45)
    # 이재규T 상자
    w = font('black').text_length('이재규T', 14)
    r = fitz.Rect(754 - w - 16, 82, 754, 106)
    pg.draw_rect(r, color=(0.0667,) * 3, width=1.2, radius=0.3)
    text(pg, r.x0 + 8, 99.5, '이재규T', 'black', 14, (0.0667,) * 3)
    tsz = min(25.0, 25.0 * (754 - LX) / font('sansb').text_length(title, 25))
    text(pg, LX, 190, title, 'sansb', tsz, (0.0667,) * 3)
    pg.draw_line((LX, 222), (754, 222), color=NAVY, width=3.2)
    y = 285
    text(pg, LX, y, 'PART 01', 'sqeb', 15, (0.85, 0.5, 0.18), spacing=0.12)
    text(pg, LX + 92, y + 1, '비문학과 문학 기출 문제', 'sansb', 21, (0.0667,) * 3)
    text(pg, 754, y, '문제      해설', 'sansb', 13, (0.4,) * 3, 'r')
    y += 52
    step = min(38.0, (1080 - y) / max(1, len(rows)))
    for name, qp, ep in rows:
        text(pg, LX + 4, y, name, 'sans', 15, (0.0667,) * 3)
        x1 = LX + 4 + font('sans').text_length(name, 15) + 10
        qs = f'p. {qp}'; es = f'p. {ep}'
        text(pg, 754, y, es, 'sansb', 15, (0.0667,) * 3, 'r')
        text(pg, 754 - 74, y, qs, 'sansb', 15, (0.0667,) * 3, 'r')
        x2 = 754 - 74 - font('sansb').text_length(qs, 15) - 10
        pg.draw_line((x1, y - 3), (x2, y - 3), color=(0.75,) * 3, width=0.6, dashes='[1 2] 0')
        y += step
def toc_mg(pg, book, rng, rows, quick_p, nq, notes):
    """미니모의고사 양식 1쪽: 굵은 줄, 책 제목, 큰 '국어 영역', 이재규T, 쪽 번호 1 / 목차 상자 / 안내 / 학습 기록표"""
    X0, X1 = LX, 753.8
    pg.draw_rect(fitz.Rect(X0, 26.0, X1, 28.6), color=None, fill=(0, 0, 0))
    text(pg, PW / 2, 69.0, f'{book} ({rng})', 'serif', 17.5, (0, 0, 0), 'c')
    text(pg, X1, 81.0, '1', 'serifb', 35.2, (0, 0, 0), 'r')
    title_img(pg, PW / 2, 141.0, 194.0)
    w = font('black').text_length('이재규T', 17)
    r = fitz.Rect(X1 - w - 10, 103.5, X1, 128.5)
    pg.draw_rect(r, color=(0.2667,) * 3, width=1.2, radius=0.18)
    text(pg, r.x0 + 5, r.y1 - 6.0, '이재규T', 'black', 17, (0.2,) * 3)
    pg.draw_rect(fitz.Rect(X0, 177.6, X1, 180.3), color=None, fill=(0, 0, 0))
    pg.draw_line((421.15, 192.0), (421.15, 1118.0), color=(0, 0, 0), width=1.02)
    def boxtitle(x0, x1, y, s):
        w = font('sqeb').text_length(s, 13.6); cx = (x0 + x1) / 2
        pg.draw_rect(fitz.Rect(cx - w / 2 - 11, y - 10, cx + w / 2 + 11, y + 10), color=None, fill=(1, 1, 1))
        text(pg, cx, y + 4.9, s, 'sqeb', 13.6, NAVY, 'c')
    def leader(x0, x1, y):
        x = x0
        while x < x1: pg.draw_circle((x, y), 0.5, color=None, fill=GREY); x += 3.5
    L0, L1, T, B = LX, LX + COLW, 225.0, 1118.0
    pg.draw_rect(fitz.Rect(L0, T, L1, B), color=BEIGE, width=1.1)
    boxtitle(L0, L1, T, '<목  차>')
    n = len(rows) + 1; rh = (B - T - 30) / n; y = T + 24
    xs1 = L1 - 13 - max(font('sqb').text_length(f'해설 p. {e}', 10) for _, _, _, e in rows) - 15
    for no, name, qp, ep in rows:
        bl = y + rh / 2 + 1
        text(pg, L0 + 13, bl, f'[{no}회차]', 'sqeb', 12.6, NAVY)
        gx = L0 + 13 + font('sqeb').text_length('[10회차]', 12.6) + 8
        s1 = f'p. {qp}'
        room = xs1 - font('lsr').text_length(s1, 12) - 5 - 16 - gx       # 점선 자리를 남기고
        nsz = min(9.4, 9.4 * room / font('sqb').text_length(name, 9.4))
        gw = text(pg, gx, bl - 0.2, name, 'sqb', nsz, GREY)
        text(pg, L1 - 13, bl, f'해설 p. {ep}', 'sqb', 10, NAVY, 'r')
        text(pg, xs1, bl, s1, 'lsr', 12, INK, 'r')
        leader(gx + gw + 6, xs1 - font('lsr').text_length(s1, 12) - 5, bl - 3.3)
        y += rh
    bl = y + rh / 2 + 1
    text(pg, L0 + 13, bl, '[빠른 정답]', 'sqeb', 12.6, NAVY)
    s1 = f'p. {quick_p}'; text(pg, xs1, bl, s1, 'lsr', 12, INK, 'r')
    leader(L0 + 13 + font('sqeb').text_length('[빠른 정답]', 12.6) + 8, xs1 - font('lsr').text_length(s1, 12) - 5, bl - 3.3)
    R0, R1 = RX, RX + COLW
    FS, PIT = 11.1, 20.7
    mark = '※ '; mw = font('gt').text_length(mark, FS); inner = R1 - R0 - 30
    y = T + 28
    for nt in notes:
        words = nt.split(' '); lines = []; cur = ''
        for wd in words:
            t = wd if not cur else cur + ' ' + wd
            if font('gt').text_length(t, FS) <= inner - mw: cur = t
            else: lines.append(cur); cur = wd
        lines.append(cur)
        for j, l in enumerate(lines):
            if j == 0: text(pg, R0 + 15, y, mark, 'gtb', FS, NAVY)
            text(pg, R0 + 15 + mw, y, l, 'gt', FS, INK); y += PIT
        y += 9
    NB = y + 4
    pg.draw_rect(fitz.Rect(R0, T, R1, NB), color=BEIGE, width=1.1)
    boxtitle(R0, R1, T, '<안  내>')
    KT = NB + 30
    pg.draw_rect(fitz.Rect(R0, KT, R1, B), color=BEIGE, width=1.1)
    boxtitle(R0, R1, KT, '<학습 기록표>')
    tx0, tx1 = R0 + 15, R1 - 15; ty = KT + 22
    cols = [('회차', 58), ('학습일', 84), ('풀이 시간', 74), ('맞힌 개수', 85)]
    sc = (tx1 - tx0) / sum(w for _, w in cols); cws = [w * sc for _, w in cols]
    rh2 = min(48.0, (B - 15 - ty) / (len(rows) + 1))
    x = tx0
    for (lab, _), w in zip(cols, cws):
        pg.draw_rect(fitz.Rect(x, ty, x + w, ty + rh2), color=BEIGE, fill=BEIGE_L, width=0.65)
        text(pg, x + w / 2, ty + rh2 / 2 + 3.9, lab, 'sqeb', 10.7, NAVY, 'c'); x += w
    for i, (no, name, qp, ep) in enumerate(rows):
        yy = ty + (i + 1) * rh2; x = tx0
        vals = [f'{no}회차', '월      일', '분', f'/ {nq[i]}']
        for j, (v, w) in enumerate(zip(vals, cws)):
            pg.draw_rect(fitz.Rect(x, yy, x + w, yy + rh2), color=BEIGE, fill=BEIGE_L if j == 0 else None, width=0.65)
            if j == 0: text(pg, x + w / 2, yy + rh2 / 2 + 3.7, v, 'sqb', 10.4, NAVY, 'c')
            else: text(pg, x + w - 13, yy + rh2 / 2 + 3.7, v, 'sqb', 10, GREY, 'r')
            x += w
def build(vol, outp):
    ks = keys_of(vol)
    off = (vol - 1) * 10                     # 회차는 권을 이어서(2권 11회차부터)
    rng = yr_of(ks)
    book = f'고2 모의고사 10개년 기출 비문학과 문학 {vol}권'
    title = f'{book} ({rng})'
    frame.CHARS |= ecomp.need_chars() | set(title + '이재규T RICH ACADEMY 비문학과 문학 기출 문제 해설 정답및 전국연합학력평가 년월 고2 p.0123456789 MEMO ~ 회차 빠른 목 안내 학습 기록표 풀이 시간 맞힌 개수 일 분 []<>/')
    body = fitz.open()
    body.new_page(width=PW, height=PH)                       # 1쪽: 목차
    Q = qcomp.QBook(body, 2)
    qstart = {}; nqs = []
    for i, k in enumerate(ks):
        y, m = k.split('_')
        nq = len(ecomp.nums_of(k)); nqs.append(nq)
        qstart[k] = Q.round(k, dict(no=off + i + 1, tag=f'{y}년 {int(m)}월', nq=nq))
    Q.flush(Q.col, qcomp.CAPLAST)
    if (2 + len(Q.pages)) % 2 == 0: Q.pages.append(dict(kind='memo'))   # 빠른 정답은 홀수 쪽, 해설은 짝수 쪽에서
    Q.render()
    quick_p = 2 + len(Q.pages)
    body.new_page(width=PW, height=PH)                       # 빠른 정답 쪽
    E = ecomp.EBook(body, quick_p + 1)
    estart = {}; rounds = []
    for i, k in enumerate(ks):
        y, m = k.split('_')
        estart[k] = E.round(k, dict(title=f'{off + i + 1}회차 정답 및 해설', sub=f'{y}년 {int(m)}월 고2 전국연합학력평가'), ecomp.nums_of(k))
        A = ecomp.R[k]['ans']
        rounds.append((off + i + 1, {ecomp.newno(k, n): A[str(n)] for n in ecomp.nums_of(k)}))
    if (E.first_no + len(E.pages) - 1) % 2 == 0: E.pages.append(dict(kind='memo'))   # 마지막 쪽이 짝수면 MEMO
    E.render()
    quick_all(body[quick_p - 1], rounds, f'{book}  {off + 1}회차 ~ {off + len(ks)}회차')
    total = len(body)
    kinds = ['toc'] + [P['kind'] for P in Q.pages] + ['quick'] + [P['kind'] for P in E.pages]
    rows = []
    for i, k in enumerate(ks):
        y, m = k.split('_')
        rows.append((off + i + 1, f'{y}년 {int(m)}월 고2 전국연합학력평가', 2 + qstart[k], E.first_no + estart[k]))
    orig = '16~45번' + ('(2026년은 11~23번, 31~45번)' if any(k.startswith('2026') for k in ks) else '')
    notes = [f'이 책은 고2 전국연합학력평가 10회분({rng})에서 비문학(독서)과 문학 문항만 모은 기출 문제집입니다.',
             f'문항 번호는 회차마다 1번부터 새로 매겼습니다. 원래 시험의 {orig}입니다.',
             '회차마다 시간을 재고 실제 시험처럼 한 번에 풀어 보세요. 시간이 모자랐다면 어느 지문에서 시간을 많이 썼는지 적어 두세요.',
             '채점한 뒤에는 틀린 문항뿐 아니라 맞힌 문항의 해설도 읽고, 정답의 근거를 지문에서 다시 찾아 표시해 보세요.']
    toc_mg(body[0], book, rng, rows, quick_p, nqs, notes)
    for i, pg in enumerate(body):
        n = i + 1
        if kinds[i] == 'memo': continue
        if kinds[i] == 'q': header_q(pg, n)
        elif kinds[i] in ('e', 'quick'): header(pg, n, '')
        footer_box(pg, n, total)
    body.subset_fonts()
    fin = fitz.open()
    A4 = fitz.paper_rect('a4')
    for i in range(len(body)):
        p = fin.new_page(width=A4.width, height=A4.height)
        p.show_pdf_page(p.rect, body, i)
    fin.set_metadata(dict(title=title, author='이재규T', creator='RICH ACADEMY'))
    fin.subset_fonts()
    fin.save(outp, garbage=4, deflate=True, deflate_fonts=True)
    print('vol', vol, 'pages', len(fin), 'q', len(Q.pages), 'e', len(E.pages), os.path.getsize(outp) // 1024, 'KB')
    json.dump(dict(rows=rows, total=total, quick=quick_p), open(G + f'/out/toc{vol}.json', 'w'), ensure_ascii=False)
if __name__ == '__main__':
    build(int(sys.argv[1]), sys.argv[2])
