"""문제 은행 양식 쪽 틀(842 기준): 머리말, 가운데 줄, 꼬리말, 쪽 상자, 회차 제목 상자, MEMO"""
import pymupdf as fitz, os
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PW, PH = 841.89, 1190.55
LX, RX, COLW = 87.8, 432.0, 321.8
TOP, BOT = 142.0, 1100.0
NAVY = (0x29 / 255, 0x33 / 255, 0x4A / 255)
PEACH = (0.9686, 0.7882, 0.6627)
F = {}
CHARS = set()          # OTF 글꼴은 미리 이 글자들만 남긴 사본을 씀(PDF 안에서 줄여지지 않으므로)
def _subset(path, k):
    from fontTools import subset
    import hashlib
    ch = set(CHARS) | set(chr(c) for c in range(32, 127)) | set('｢｣·|~～–—()[]【】「」『』‘’“”…○●◎■□')
    h = hashlib.md5(''.join(sorted(ch)).encode()).hexdigest()[:8]
    outp = G + f'/fonts/sub_{k}_{h}.otf'
    if not os.path.exists(outp):
        opt = subset.Options(); opt.layout_features = ['*']; opt.name_IDs = ['*']; opt.notdef_outline = True
        f = subset.load_font(path, opt); sb = subset.Subsetter(opt); sb.populate(text=''.join(ch)); sb.subset(f)
        subset.save_font(f, outp, opt)
    outt = outp[:-4] + '.ttf'
    if not os.path.exists(outt):
        import sys; sys.path.insert(0, G + '/tools'); import otf2ttf; otf2ttf.conv(outp, outt)
    return outt
def font(k):
    if k not in F:
        path = dict(serifb='/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf',
                    sansb=G + '/fonts/NotoSansKR-Bold.otf', sans=G + '/fonts/NotoSansKR-Regular.otf',
                    black=G + '/fonts/NotoSansKR-Black.otf', round='/usr/share/fonts/truetype/nanum/NanumSquareRoundR.ttf',
                    sqeb='/usr/share/fonts/truetype/nanum/NanumSquareEB.ttf', sqb='/usr/share/fonts/truetype/nanum/NanumSquareB.ttf',
                    gt='/usr/share/fonts/truetype/nanum/NanumGothic.ttf', gtb='/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf',
                    lsr='/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf',
                    my='/usr/share/fonts/truetype/nanum/NanumMyeongjo.ttf', myb='/usr/share/fonts/truetype/nanum/NanumMyeongjoBold.ttf',
                    myy='/usr/share/fonts/truetype/nanum/NanumMyeongjo-YetHangul.ttf',
                    serif=G + '/fonts/NotoSerifKR-Regular.otf', serifbk=G + '/fonts/NotoSerifKR-Bold.otf')[k]
        if path.endswith('.otf'):
            path = _subset(path, k)
        F[k] = fitz.Font(fontfile=path)
    return F[k]
def text(page, x, y, s, k, size, color=(0, 0, 0), align='l', spacing=0.0):
    f = font(k)
    w = f.text_length(s, size) + spacing * size * max(0, len(s) - 1)
    if align == 'c': x -= w / 2
    elif align == 'r': x -= w
    tw = fitz.TextWriter(page.rect, color=color)
    if spacing:
        cx = x
        for ch in s:
            tw.append((cx, y), ch, font=f, fontsize=size); cx += f.text_length(ch, size) + spacing * size
    else:
        tw.append((x, y), s, font=f, fontsize=size)
    tw.write_text(page)
    return w
def header(page, pno, hinfo):
    even = pno % 2 == 0
    page.draw_line((87.8, 124.85), (753.8, 124.85), color=(0.4667,) * 3, width=0.75)
    text(page, PW / 2, 110.5, 'RICH ACADEMY', 'round', 26, (0x55 / 255,) * 3, 'c', spacing=0.06)
    def kt(x0):
        w = font('black').text_length('이재규T', 17)
        r = fitz.Rect(x0, 97.0, x0 + w + 9, 119.5)
        page.draw_rect(r, color=(0.2667,) * 3, width=1.2, radius=0.18)
        text(page, x0 + 4.5, 114.6, '이재규T', 'black', 17, (0.2,) * 3)
        return r
    if even:
        w = text(page, 87.9, 115.5, str(pno), 'serifb', 34, (0.2,) * 3)
        text(page, 87.9 + w + 11, 115.2, hinfo, 'sansb', 10, NAVY)
        w2 = font('black').text_length('이재규T', 17) + 9
        kt(753.8 - w2)
    else:
        kt(89.5)
        w = font('serifb').text_length(str(pno), 34)
        text(page, 754.0, 115.5, str(pno), 'serifb', 34, (0.2,) * 3, 'r')
        text(page, 754.0 - w - 11, 115.2, hinfo, 'sansb', 10, NAVY, 'r')
def divider(page, top=141.8):
    page.draw_line((421.15, top), (421.15, 1105.5), color=(0.0667,) * 3, width=0.7)
def footer(page, pno, total, book):
    even = pno % 2 == 0
    r = fitz.Rect(397.5, 1133.2, 444.0, 1162.5)
    page.draw_rect(r, color=(0.0667,) * 3, width=0.75)
    page.draw_line((r.x0, r.y1), (r.x1, r.y0), color=(0.0667,) * 3, width=0.6)
    text(page, 402.1, 1146.2, str(pno), 'serifb', 12, (0.0667,) * 3)
    text(page, 440.9, 1159.0, str(total), 'serifb', 12, (0.0667,) * 3, 'r')
    if even: text(page, 87.9, 1158.0, book, 'sans', 8.5, (0x77 / 255,) * 3)
    else: text(page, 754.0, 1158.0, book, 'sans', 8.5, (0x77 / 255,) * 3, 'r')
def label(page, x, y, s, size=15.0):
    """회차 제목 상자(춘향전 문제 은행의 '｢작품｣ 기본 문제 은행' 상자 모양)"""
    w = font('sansb').text_length(s, size)
    r = fitz.Rect(x, y, x + w + 34, y + 33)
    page.draw_rect(r, color=None, fill=PEACH, radius=0.22)
    text(page, x + 17, y + 22.2, s, 'sansb', size, (0.0667,) * 3)
    return r
def memo(page):
    r = fitz.Rect(87.8, 100, 753.8, 1105.5)
    page.draw_rect(r, color=(0.0667,) * 3, width=3)
    text(page, PW / 2, 100 + 42, 'MEMO', 'sans', 25, (0.0667,) * 3, 'c', spacing=0.1)

# ---------------- 미니모의고사 양식(국제고 2학년 1월 과제장) ----------------
BEIGE = (0xBD / 255, 0xA8 / 255, 0x95 / 255); BEIGE_L = (0xF3 / 255, 0xEE / 255, 0xE9 / 255)
INK = (0.0667,) * 3; GREY = (0.35,) * 3
TITLE_PNG = G + '/fonts/title_kor.png'          # '국어 영역'(미니모의고사 문제 쪽 머리 글자를 1200dpi로 뜬 것)
_TX = {}
def title_img(page, cx, ybot, w):
    import PIL.Image as I
    if 'wh' not in _TX: _TX['wh'] = I.open(TITLE_PNG).size; _TX['buf'] = open(TITLE_PNG, 'rb').read()
    iw, ih = _TX['wh']; h = w * ih / iw
    r = fitz.Rect(cx - w / 2, ybot - h, cx + w / 2, ybot)
    page.insert_image(r, stream=_TX['buf'])
HRULE = 124.85
def header_q(page, pno):
    """문제 쪽 머리: 가운데 '국어 영역', 바깥쪽 큰 쪽 번호, 검은 가로줄(미니모의고사 문제 쪽)"""
    page.draw_line((LX, HRULE), (753.8, HRULE), color=(0, 0, 0), width=1.02)
    title_img(page, PW / 2, HRULE - 9.5, 111.7)
    if pno % 2 == 0: text(page, LX - 1.4, HRULE - 12.0, str(pno), 'serifb', 35.2, (0, 0, 0))
    else: text(page, 753.8, HRULE - 12.0, str(pno), 'serifb', 35.2, (0, 0, 0), 'r')
def divider_q(page):
    page.draw_line((421.15, HRULE), (421.15, 1111.0), color=(0, 0, 0), width=1.02)
def footer_box(page, pno, total):
    r = fitz.Rect(397.5, 1133.2, 444.0, 1162.5)
    page.draw_rect(r, color=INK, width=0.75)
    page.draw_line((r.x0, r.y1), (r.x1, r.y0), color=INK, width=0.6)
    text(page, 402.1, 1146.2, str(pno), 'serifb', 12, INK)
    text(page, 440.9, 1159.0, str(total), 'serifb', 12, INK, 'r')
def qband(page, x0, y0, no, tag, nq, x1=None, h=33.0):
    """회 첫머리 띠: 남색 'n회차' + 베이지 '[시험] 학습일 월 일 맞힌 개수 / nq'"""
    x1 = x1 or x0 + COLW; nw = 84.0
    page.draw_rect(fitz.Rect(x0, y0, x1, y0 + h), color=BEIGE, fill=BEIGE_L, width=0.85)
    page.draw_rect(fitz.Rect(x0, y0, x0 + nw, y0 + h), color=None, fill=NAVY)
    text(page, x0 + nw / 2, y0 + 23.0, f'{no}회차', 'sqeb', 17, (1, 1, 1), 'c')
    w1 = text(page, x0 + nw + 9, y0 + 21.0, f'[{tag}]', 'sqeb', 11.0, NAVY)
    parts = ['학습일', '월', '일', '맞힌 개수', f'/ {nq}']
    ws = [font('sqb').text_length(p, 9.6) for p in parts]
    room = (x1 - 10) - (x0 + nw + 9 + w1 + 14)
    g = min(17.0, (room - sum(ws)) / 4)
    x = x1 - 10 - sum(ws) - 4 * g
    gaps = [g * 0.9, g * 0.9, g * 1.3, g * 0.9]
    x = x1 - 10 - sum(ws) - sum(gaps)
    for p, w, gg in zip(parts, ws, gaps + [0]):
        text(page, x, y0 + 20.8, p, 'sqb', 9.6, NAVY); x += w + gg
def eband(page, x0, y0, s, sub='', x1=None, h=28.4):
    x1 = x1 or x0 + COLW
    page.draw_rect(fitz.Rect(x0, y0, x1, y0 + h), color=None, fill=NAVY)
    text(page, x0 + 11, y0 + 19.6, s, 'sqeb', 14.2, (1, 1, 1))
    if sub: text(page, x1 - 10, y0 + 18.6, sub, 'sqb', 9.5, BEIGE, 'r')
def etable5(page, x0, y, tab, x1=None, rh=19.7, nw=24.0):
    """회 빠른 정답(한 줄에 5문항): 번호 칸은 연한 베이지"""
    x1 = x1 or x0 + COLW; cw = (x1 - x0) / 5
    for i, (n, a) in enumerate(tab):
        r, c = divmod(i, 5)
        cx, cy = x0 + c * cw, y + r * rh
        page.draw_rect(fitz.Rect(cx, cy, cx + nw, cy + rh), color=BEIGE, fill=BEIGE_L, width=0.65)
        page.draw_rect(fitz.Rect(cx + nw, cy, cx + cw, cy + rh), color=BEIGE, width=0.65)
        text(page, cx + nw / 2, cy + 13.9, str(n), 'sqb', 10.4, NAVY, 'c')
        text(page, cx + nw + (cw - nw) / 2, cy + 14.5, a, 'gt', 12.0, INK, 'c')
    return y + ((len(tab) + 4) // 5) * rh
def quick_all(page, rounds, sub):
    """전체 빠른 정답 한 쪽: rounds = [(회차 번호, {번호: 답})]. 1~15번, 16~30번 두 표"""
    x0, x1 = LX, 753.8
    y = TOP + 8
    page.draw_rect(fitz.Rect(x0, y, x1, y + 32), color=None, fill=NAVY)
    text(page, x0 + 13, y + 22.6, '빠른 정답', 'sqeb', 16.4, (1, 1, 1))
    text(page, x1 - 13, y + 21.2, sub, 'sqb', 11.4, BEIGE, 'r')
    y += 50
    c0 = 66.0; cw = (x1 - x0 - c0) / 15; rh = 30.0
    for blk in (range(1, 16), range(16, 31)):
        page.draw_rect(fitz.Rect(x0, y, x1, y + 25), color=BEIGE, fill=BEIGE_L, width=0.75)
        text(page, x0 + c0 / 2, y + 16.8, '회차', 'sqb', 11.4, NAVY, 'c')
        for j, n in enumerate(blk):
            text(page, x0 + c0 + j * cw + cw / 2, y + 16.8, str(n), 'sqb', 11.4, NAVY, 'c')
        y += 25
        for no, A in rounds:
            page.draw_rect(fitz.Rect(x0, y, x1, y + rh), color=BEIGE, width=0.65)
            page.draw_rect(fitz.Rect(x0, y, x0 + c0, y + rh), color=BEIGE, fill=BEIGE_L, width=0.65)
            text(page, x0 + c0 / 2, y + 19.6, f'{no}회차', 'sqb', 11.4, NAVY, 'c')
            for j, n in enumerate(blk):
                cx = x0 + c0 + j * cw + cw / 2
                if n in A: text(page, cx, y + 20.3, A[n], 'gt', 14.2, INK, 'c')
                else: page.draw_line((cx - 5.5, y + rh / 2), (cx + 5.5, y + rh / 2), color=BEIGE, width=0.85)
            y += rh
        y += 36
