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
                    sqeb='/usr/share/fonts/truetype/nanum/NanumSquareEB.ttf',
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
