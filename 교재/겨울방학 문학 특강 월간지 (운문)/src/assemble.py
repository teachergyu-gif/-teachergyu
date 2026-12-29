import pymupdf as fitz
F = fitz.Font(fontfile='/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf')
body = fitz.open('out/q_fix.pdf'); body.insert_pdf(fitz.open('out/a.pdf'))
assert len(body) % 2 == 1, len(body)
N = len(body)
for i, p in enumerate(body):
    n = i + 1
    p.draw_rect(fitz.Rect(361, 1056, 410, 1079), color=(0, 0, 0), width=0.6)
    p.draw_line((361, 1079), (410, 1056), color=(0, 0, 0), width=0.6)
    tw = fitz.TextWriter(p.rect)
    s = str(n); tw.append((381.75 - F.text_length(s, 11.5), 1067.24), s, font=F, fontsize=11.5)
    tw.append((389.25, 1074.14), str(N), font=F, fontsize=11.5)
    tw.write_text(p)
body.subset_fonts()
body.set_metadata({'title': '겨울방학 문학 특강 월간지 교재 (운문)', 'author': '이재규T', 'creator': 'RICH ACADEMY'})
body.save('out/final.pdf', garbage=4, deflate=True, use_objstms=1)
print(N)
