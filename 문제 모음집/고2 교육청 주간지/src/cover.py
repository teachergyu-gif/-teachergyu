"""월간지 표지(문제집 표지) 양식에서 제목 줄만 바꿔 표지 PDF 만들기.
사용: python3 cover.py 출력.pdf "제목" """
import sys, fitz
SRC = '/home/user/-teachergyu/covers/월간지/부산외고 1학년 비문학 월간지 표지.pdf'
out, title = sys.argv[1], sys.argv[2]
d = fitz.open(SRC); p = d[0]
r = p.search_for('부산외고 1학년 비문학 월간지')[0]
p.add_redact_annot(fitz.Rect(r.x0 - 2, r.y0 - 1, r.x1 + 2, r.y1 + 1), fill=False)
p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=0)
F = fitz.Font(fontfile='/usr/share/fonts/truetype/nanum/NanumSquareEB.ttf')
w = F.text_length(title, 20)
tw = fitz.TextWriter(p.rect, color=(0x29 / 255, 0x33 / 255, 0x4a / 255))
tw.append((555.6 - w, 714.6), title, font=F, fontsize=20)
tw.write_text(p)
d.subset_fonts(); d.save(out, garbage=3, deflate=True)
print('ok', out)
