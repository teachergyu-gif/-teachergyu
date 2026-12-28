"""고2 모의고사 10개년 기출 비문학과 문학 (1권 2017~2021, 2권 2022~2026) 만들기
사용: python3 build.py 1|2 출력.pdf"""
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
def build(vol, outp):
    ks = keys_of(vol)
    yr = yr_of(ks)
    book = f'고2 모의고사 10개년 기출 비문학과 문학 {vol}권'
    title = f'{book} ({yr})'
    frame.CHARS |= ecomp.need_chars() | set(title + HINFO + '이재규T RICH ACADEMY PART 비문학과 문학 기출 문제 해설 정답및 전국연합학력평가 년월 고2 p.0123456789 MEMO ~')
    body = fitz.open()
    tocpg = body.new_page(width=PW, height=PH)              # 2쪽
    Q = qcomp.QBook(body, 3)
    qstart = {}
    for k in ks:
        y, m = k.split('_')
        qstart[k] = Q.round(k, f'{y}년 {int(m)}월 고2 전국연합학력평가')
    Q.flush(Q.col, qcomp.CAPLAST)
    if (3 + len(Q.pages)) % 2 == 1: Q.pages.append(dict(kind='memo'))   # 해설은 짝수 쪽에서 시작
    Q.render()
    E = ecomp.EBook(body, 3 + len(Q.pages))
    estart = {}
    for k in ks:
        y, m = k.split('_')
        estart[k] = E.round(k, f'{y}년 {int(m)}월 고2 정답 및 해설', ecomp.nums_of(k))
    if (E.first_no + len(E.pages) - 1) % 2 == 0: E.pages.append(dict(kind='memo'))   # 마지막 쪽이 짝수면 MEMO
    E.render()
    total = 1 + len(body)
    kinds = ['toc'] + [P['kind'] for P in Q.pages] + [P['kind'] for P in E.pages]
    rows = []
    for k in ks:
        y, m = k.split('_')
        rows.append((f'{y}년 {int(m)}월 고2 전국연합학력평가', 3 + qstart[k], E.first_no + estart[k]))
    toc(body[0], title, rows)
    for i, pg in enumerate(body):
        n = i + 2
        if kinds[i] == 'memo': continue
        if kinds[i] != 'toc': header(pg, n, HINFO)
        footer(pg, n, total, book)
    body.subset_fonts()
    # A4로 줄여 표지와 합치기
    fin = cover(book)
    A4 = fin[0].rect
    for i in range(len(body)):
        p = fin.new_page(width=A4.width, height=A4.height)
        p.show_pdf_page(p.rect, body, i)
    fin.set_metadata(dict(title=title, author='이재규T', creator='RICH ACADEMY'))
    fin.subset_fonts()
    fin.save(outp, garbage=4, deflate=True, deflate_fonts=True)
    print('vol', vol, 'pages', len(fin), 'q', len(Q.pages), 'e', len(E.pages), os.path.getsize(outp) // 1024, 'KB')
    json.dump(dict(rows=rows, total=total), open(G + f'/out/toc{vol}.json', 'w'), ensure_ascii=False)
if __name__ == '__main__':
    build(int(sys.argv[1]), sys.argv[2])
