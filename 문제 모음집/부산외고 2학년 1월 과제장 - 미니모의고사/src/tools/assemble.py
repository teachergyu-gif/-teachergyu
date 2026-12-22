"""표지 + 문제(out/q.pdf) + 정답 및 해설(out/a.pdf) → 쪽 상자(n/N, 원본 월간지 양식) → A4로 맞춤"""
import sys, subprocess, pymupdf as fitz
M = '/tmp/claude-0/s/210105667323/scratchpad/mg/'
OUT = sys.argv[1]
import os
TITLE = os.environ.get('MG_TITLE', '부산외고 2학년 1월 과제장 - 미니모의고사')     # 학교별 판: MG_TITLE로 바꿈
subprocess.run(['python3', '-I', '/home/user/-teachergyu/문제 모음집/고2 교육청 주간지/src/cover.py', M + 'out/cover.pdf', TITLE], check=True)
F = fitz.Font(fontfile='/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf')
body = fitz.open(M + 'out/q2.pdf'); body.insert_pdf(fitz.open(M + 'out/a.pdf'))
if 'MG_TITLE' in os.environ:      # 목차 쪽 위 제목을 이 판 제목으로 다시 씀(compose.new_page(first)와 같은 자리·글꼴)
    _FT = fitz.Font(fontfile='/usr/share/fonts/truetype/nanum/NanumMyeongjoBold.ttf')
    _p = body[0]; _p.draw_rect(fitz.Rect(150, 36, 621, 66), color=None, fill=(1, 1, 1))     # 원래 제목(부산외고판) 폭 전체를 덮음
    _tw = fitz.TextWriter(_p.rect); _w = _FT.text_length(TITLE, 15.6); _tw.append(((771 - _w) / 2, 58.5), TITLE, font=_FT, fontsize=15.6); _tw.write_text(_p)
if len(body) % 2 == 0:     # 마지막 쪽이 짝수 쪽이면 MEMO 쪽을 하나 더(사용자 요청)
    mi = next(i for i, p in enumerate(body) if p.get_text().strip() == 'MEMO')
    _m = fitz.open(); _m.insert_pdf(body, from_page=mi, to_page=mi); body.insert_pdf(_m)
N = len(body)      # 첫 장(목차)이 1쪽
for i, p in enumerate(body):
    n = i + 1
    if p.get_text().strip() == 'MEMO': continue     # MEMO 쪽은 쪽 상자 없음(원래 양식)
    p.draw_rect(fitz.Rect(361, 1056, 410, 1079), color=(0, 0, 0), width=0.6)
    p.draw_line((361, 1079), (410, 1056), color=(0, 0, 0), width=0.6)
    tw = fitz.TextWriter(p.rect)
    s = str(n); tw.append((381.75 - F.text_length(s, 11.5), 1067.24), s, font=F, fontsize=11.5)
    tw.append((389.25, 1074.14), str(N), font=F, fontsize=11.5)
    tw.write_text(p)
body.save(M + 'out/body.pdf', garbage=3, deflate=True)
body = fitz.open(M + 'out/body.pdf')
A4 = fitz.paper_rect('a4')
out = fitz.open()
cov = fitz.open(M + 'out/cover.pdf')
# out.insert_pdf(cov)   # 표지는 넣지 않음(사용자 요청). 쪽 번호는 표지를 1쪽으로 센 그대로(목차 2쪽)
k = A4.height / 1116.84; w = 771 * k; x0 = (A4.width - w) / 2
for i in range(len(body)):
    p = out.new_page(width=A4.width, height=A4.height)
    p.show_pdf_page(fitz.Rect(x0, 0, x0 + w, A4.height), body, i)
out.subset_fonts()   # 넣은 글꼴은 쓴 글자만 남김(파일이 가볍고 화면에서 빨리 그려짐)
out.set_metadata({'title': TITLE, 'author': '이재규T', 'creator': 'RICH ACADEMY'})
out.save(OUT, garbage=4, deflate=True, use_objstms=1)
print('ok', OUT, len(out), 'pages')
