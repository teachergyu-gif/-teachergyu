"""비교본·전체쪽 PDF 만들기.  python3 compare.py
- v2_시안_비교본.pdf : 안내 1쪽 + 쪽 종류별 나란히 비교(기존 v1 · A · B · C)
- v2_시안_전체쪽.pdf : 디자인별 실제 크기 쪽 전체(책갈피 포함)"""
import os
import fitz

H = os.path.dirname(os.path.abspath(__file__))
os.chdir(H)
EB = "/usr/share/fonts/truetype/nanum/NanumSquareEB.ttf"
RG = "/usr/share/fonts/truetype/nanum/NanumSquareR.ttf"
NAVY, BEIGE, MUTED = (0x29/255, 0x33/255, 0x4A/255), (0xBD/255, 0xA8/255, 0x95/255), (.48, .5, .55)
MM = 72 / 25.4

D = {"v1L": "기존v1_문학.pdf", "v1N": "기존v1_비문학.pdf",
     "AL": "시안A_에디토리얼.pdf", "BL": "시안B_네이비블록.pdf", "CL": "시안C_베이지노트.pdf",
     "AN": "비문학_시안A_에디토리얼.pdf", "BN": "비문학_시안B_네이비블록.pdf", "CN": "비문학_시안C_베이지노트.pdf"}
docs = {k: fitz.open(v) for k, v in D.items()}
LABELS = ["기존 디자인 (v1)", "시안 A · 에디토리얼", "시안 B · 네이비 블록", "시안 C · 베이지 노트"]

SHEETS = [
    ("표지", "개념 교재 표지", [("v1L", 0), ("AL", 0), ("BL", 0), ("CL", 0)], ""),
    ("문학 ① 작품 정리", "김소월 「진달래꽃」", [("v1L", 1), ("AL", 1), ("BL", 1), ("CL", 1)], ""),
    ("문학 ② 실전 문제", "김소월 「진달래꽃」", [("v1L", 2), ("AL", 2), ("BL", 2), ("CL", 2)], ""),
    ("문학 ③ 정답과 해설", "김소월 「진달래꽃」", [("v1L", 3), ("AL", 3), ("BL", 3), ("CL", 3)], ""),
    ("비문학 ① 지문 분석", "자체 제작 지문 「공공재와 무임승차」", [("v1N", 0), ("AN", 0), ("BN", 0), ("CN", 0)], "v1 요약 자료는 지문 전문 없이 요약·개념만 싣는 틀"),
    ("비문학 ② 실전 문제", "자체 제작 지문 「공공재와 무임승차」", [("v1N", 1), ("AN", 1), ("BN", 1), ("CN", 1)], "A는 한 단 배치, C는 날개 때문에 본문이 좁아 각각 2쪽에 걸침(여기는 첫 쪽)"),
    ("비문학 ③ 정답과 해설", "자체 제작 지문 「공공재와 무임승차」", [("v1N", 2), ("AN", 3), ("BN", 2), ("CN", 3)], ""),
]

PW, PH = 97 * MM, 97 * MM * 297 / 210      # 축소 쪽 크기
GAP, MX, TOP = 6 * MM, 10 * MM, 22 * MM
SW = 2 * MX + 4 * PW + 3 * GAP
SH = TOP + PH + 14 * MM


def text(pg, x, y, s, size, font, color):
    pg.insert_text((x, y), s, fontsize=size, fontname=font, color=color)


out = fitz.open()
out.insert_pdf(fitz.open("안내.pdf"))
for n, (title, sub, picks, note) in enumerate(SHEETS):
    pg = out.new_page(width=SW, height=SH)
    pg.insert_font(fontname="eb", fontfile=EB)
    pg.insert_font(fontname="rg", fontfile=RG)
    pg.draw_rect(fitz.Rect(0, 0, SW, SH), color=None, fill=(0.965, 0.95, 0.925))
    text(pg, MX, 12 * MM, f"{n+1:02d}", 15, "eb", BEIGE)
    text(pg, MX + 11 * MM, 12 * MM, title, 15, "eb", NAVY)
    text(pg, MX + 11 * MM, 17.2 * MM, sub + ("   ·   " + note if note else ""), 8.5, "rg", MUTED)
    text(pg, SW - MX - 52 * MM, 12 * MM, "RICH ACADEMY  |  이재규T", 9, "eb", NAVY)
    for i, (k, p) in enumerate(picks):
        x = MX + i * (PW + GAP)
        r = fitz.Rect(x, TOP, x + PW, TOP + PH)
        pg.draw_rect(r + (-0.6, -0.6, 0.6, 0.6), color=(.8, .8, .82), width=0.6)
        pg.show_pdf_page(r, docs[k], p)
        lab = LABELS[i]
        if i == 0:
            pg.draw_rect(fitz.Rect(x, TOP + PH + 3 * MM, x + 3 * MM, TOP + PH + 6 * MM), color=None, fill=MUTED)
        else:
            pg.draw_rect(fitz.Rect(x, TOP + PH + 3 * MM, x + 3 * MM, TOP + PH + 6 * MM), color=None, fill=NAVY)
        text(pg, x + 5 * MM, TOP + PH + 5.9 * MM, lab, 10, "eb", NAVY if i else MUTED)
out.save("v2_시안_비교본.pdf", garbage=4, deflate=True)

full = fitz.open()
toc = [[1, "안내", 1]]
full.insert_pdf(fitz.open("안내.pdf"))
for name, keys in [("기존 디자인 (v1)", ["v1L", "v1N"]), ("시안 A · 에디토리얼", ["AL", "AN"]),
                   ("시안 B · 네이비 블록", ["BL", "BN"]), ("시안 C · 베이지 노트", ["CL", "CN"])]:
    toc.append([1, name, len(full) + 1])
    for k in keys:
        toc.append([2, "문학" if k.endswith("L") else "비문학", len(full) + 1])
        full.insert_pdf(docs[k])
full.set_toc(toc)
full.save("v2_시안_전체쪽.pdf", garbage=4, deflate=True)
print(len(out), "sheets+guide /", len(full), "full pages")
