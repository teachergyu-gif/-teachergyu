"""해설 쪽 다시 추출: 바탕 글자(RICH ACADEMY 18.4pt, Type3 '이재규T'·'정답 및 해설')를 줄 묶기 전에 뺌 → E_B.json, E_M.json"""
import sys, json, fitz
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ext2 import page_chars, to_lines
from expl import parse, quick
for name, f, p0, p1 in (('B', 'in/bimun.pdf', 126, 268), ('M', 'in/munhak.pdf', 197, 407)):
    doc = fitz.open(f); doc2 = fitz.open(f)
    R = {}
    for i in range(p0 - 1, p1):
        ch, n = page_chars(doc, doc2, i)
        ch = [c for c in ch if c['sz'] < 15 and 'Type3' not in c['font']]
        R[str(i + 1)] = dict(lines=to_lines(ch))
    json.dump(R, open(f'R{name}.json', 'w'), ensure_ascii=False)
    E = parse(R, p0, p1)
    json.dump(E, open(f'E_{name}.json', 'w'), ensure_ascii=False)
    print(name, len(E))
