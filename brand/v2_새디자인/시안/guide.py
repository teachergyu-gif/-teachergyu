"""시안 안내 1쪽(샘플 공통점 + 세 시안 비교) → 안내.html"""
import os
from build import FONTS, BASE
H = os.path.dirname(os.path.abspath(__file__))
common = [
 ("작품·지문 머리", "큰 번호 + 제목 + 작가 + 출전·기출 이력 한 줄"),
 ("원문 첨삭", "행 번호, 행 옆 짧은 주석, 어휘 풀이(쪽 아래 또는 날개)"),
 ("작품 정리 순서 고정", "핵심 한 줄 → 갈래·성격·운율·주제·특징 → 시상(사건) 흐름도"),
 ("문항 머리", "번호 + 유형 꼬리표 + 출처, &lt;보기&gt; 상자, '정답과 해설 ○쪽' 연결"),
 ("해설 순서", "빠른 정답 → 왜 정답?(틀린 부분 취소선·짧은 메모) → 왜 오답? → 지문 근거 → 매력 오답"),
 ("여백 활용", "개념어 풀이·어휘·근거를 옆 여백(날개)에"),
 ("꼬리말", "쪽 번호 + 교재 이름 / 단원 위치"),
]
drafts = [
 ("v1", "기존 디자인", "요약 자료(HTML) + 문제 은행 한글 양식 2단 + ALL AROUND KOREAN 개념 표지.", "지금 쓰는 틀이라 바로 만들 수 있고, 문제지가 실제 시험지와 같은 모양.", "정리 쪽과 문제·해설 쪽의 틀이 달라 한 권으로 묶으면 통일감이 약함. 유형 꼬리표·근거 인용·매력 오답이 없음."),
 ("A", "에디토리얼", "명조 제목 · 가는 남색 선 · 넓은 여백. 문제·해설은 한 단, 빠른 정답은 해설 위 가로 띠. 시상의 흐름은 점·선 타임라인.", "책처럼 차분하고 고급스러움. v1 요약 자료의 느낌을 가장 많이 이어받음.", "강조가 약해 학생이 훑어볼 때 눈에 덜 띔."),
 ("B", "네이비 블록", "고딕 · 쪽 위 남색 띠 · 바깥 옆 베이지 단원 꼬리표 · 남색 번호 칸 · 남색 흐름 화살표.", "구획이 분명하고 찾기 쉬움. 학원 교재다운 힘 있는 인상.", "남색 면이 많아 인쇄 잉크가 많이 들고 다소 무거움."),
 ("C", "베이지 노트 + 날개", "고딕 · 바깥 52mm 베이지 날개(어휘·개념·빠른 정답) · 둥근 모서리 · 테두리 숫자.", "본문은 시원하고 보조 정보는 날개에 모임. 부드럽고 친근함.", "본문 폭이 좁아져 쪽 수가 늘 수 있음."),
]
rows = "".join(f"<tr><th>{a}</th><td>{b}</td></tr>" for a, b in common)
cards = "".join(f'<div class="dc"><div class="dh"><span>{k}</span>{n}</div><p>{d}</p><div class="pm"><b>좋은 점</b>{g}</div><div class="pm"><b>아쉬운 점</b>{w}</div></div>' for k, n, d, g, w in drafts)
css = """
.pg{padding:20mm}
.top{display:flex;justify-content:space-between;align-items:center;border-bottom:1.4px solid var(--navy);padding-bottom:3mm}
.top img{height:12mm}.top span{font-size:8pt;color:var(--navy);font-weight:700}
.top span i{font-style:normal;border:1px solid var(--navy);padding:0 2mm;margin-left:2mm}
h1{font-size:22pt;color:var(--navy);margin:8mm 0 1mm;font-weight:900;letter-spacing:-.02em}
.sub{color:var(--muted);font-size:9pt;margin-bottom:7mm}
h2{font-size:11.5pt;color:var(--navy);margin:0 0 2.5mm;display:flex;align-items:center;gap:2mm}
h2:before{content:"";width:3mm;height:3mm;background:var(--beige)}
table{width:100%;border-collapse:collapse;font-size:8.8pt;margin-bottom:3mm}
th{width:34mm;text-align:left;color:var(--gold);padding:1.6mm 0;border-bottom:.5px solid var(--line);vertical-align:top}
td{padding:1.6mm 0;border-bottom:.5px solid var(--line)}
.no{font-size:8.4pt;color:var(--muted);margin:0 0 7mm}
.no b{color:#B4473F}
.dcs{display:grid;grid-template-columns:repeat(4,1fr);gap:3mm}
.dc{border:1px solid var(--line);padding:3mm;font-size:8pt;line-height:1.5}
.dc:first-child{background:#F5F6F8}
.dh{font-weight:800;color:var(--navy);font-size:10.5pt;display:flex;align-items:center;gap:2mm;margin-bottom:1.5mm}
.dh span{background:var(--navy);color:#fff;min-width:6mm;padding:0 1mm;height:6mm;display:inline-flex;align-items:center;justify-content:center;font-size:9pt}
.dc p{margin:0 0 2mm;min-height:24mm}
.pm{margin-top:1.2mm}.pm b{display:block;color:var(--gold);font-size:7.6pt}
.how{margin-top:7mm;background:var(--bxl);padding:4mm 5mm;font-size:8.8pt}
.how b{color:var(--navy)}
"""
html = f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>v2 시안 안내</title><style>{FONTS}{BASE}{css}</style></head><body>
<section class="page"><div class="pg">
<div class="top"><img src="../../logo_navy.png"><span>교재 디자인 v2 시안<i>이재규T</i></span></div>
<h1>교재 디자인 비교 — 기존 v1 · 시안 A · B · C</h1>
<div class="sub">같은 내용을 네 가지 디자인으로 조판 — 문학: 김소월 「진달래꽃」(표지 · 작품 정리 · 실전 문제 · 해설) / 비문학: 자체 제작 지문 「공공재와 무임승차」(지문 분석 · 실전 문제 · 해설)</div>
<h2>참고 샘플 6종에서 뽑은 공통 구성</h2>
<table>{rows}</table>
<p class="no"><b>따르지 않은 점</b> 여러 색 섞기 · 캐릭터·둥근 장식 · 빽빽한 배치 · 근거 없는 정답률 표시. 색은 남색 #29334A + 베이지 #BDA895만 사용.</p>
<h2>네 디자인의 차이</h2>
<div class="dcs">{cards}</div>
<div class="how"><b>고르는 방법</b> — 마음에 드는 시안 하나를 고르거나, '표지는 B, 본문은 C'처럼 섞어서 말씀해 주세요. 다음 쪽부터 쪽 종류별 나란히 비교, 『전체쪽』 파일에 실제 크기 쪽이 있습니다. 확정 전까지 기본 디자인은 기존(v1)입니다.</div>
</div></section></body></html>"""
open(os.path.join(H, "안내.html"), "w", encoding="utf-8").write(html)
print("ok")
