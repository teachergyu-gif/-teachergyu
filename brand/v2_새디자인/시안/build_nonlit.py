"""비문학(독서) 시안 A·B·C → 비문학_시안A.html …  (문학 시안과 같은 틀, 내용만 content_nonlit)"""
import os
import build as L
import content_nonlit as N

BOOK = "독서 지문 분석 · 사회"
QS, EX, ES = N.QUESTIONS, N.EXPL, N.ESSAY


def passage_html(numbers=True, summaries=True, keywords=True):
    marked = set()
    out = ['<div class="passage">']
    for i, (t, s) in enumerate(N.PARAS):
        if keywords:
            for k in N.KEYWORDS:
                if k not in marked and k in t:
                    t = t.replace(k, f'<span class="kw">{k}</span>', 1)
                    marked.add(k)
        no = f'<span class="pno">{i+1}</span>' if numbers else ''
        ps = f'<div class="ps">{s}</div>' if summaries else ''
        out.append(f'<div class="para">{no}<p class="pt">{t}</p>{ps}</div>')
    out.append('</div>')
    return "".join(out)


def matrix_html():
    m = N.MATRIX
    def cell(r, c):
        name, ex = m[(r, c)]
        hl = ' class="hl"' if name == "공공재" else ''
        return f'<td{hl}><b>{name}</b><span>{ex}</span></td>'
    return ('<table class="mx"><tr><th></th><th>배제성 있음</th><th>배제성 없음</th></tr>'
            f'<tr><th>경합성 있음</th>{cell("경합","배제")}{cell("경합","비배제")}</tr>'
            f'<tr><th>경합성 없음</th>{cell("비경합","배제")}{cell("비경합","비배제")}</tr></table>')


def concepts_html():
    return "".join(f'<div class="v"><span class="vn">{i+1}</span><b class="vt">{w}</b><span class="vd">{d}</span></div>'
                   for i, (w, d) in enumerate(N.CONCEPTS))


def questions_html():
    return "".join(L.question_html(q) for q in QS)


def expl_all():
    return "".join(L.expl_html(i, QS, EX) for i in range(3)) + L.essay_expl_html(ES)


ANS = lambda: L.answers_html(QS, ES)

# ---- 공통 추가 CSS(지문·구조표) ----
EXTRA = """
.passage .para{display:grid;grid-template-columns:6mm 1fr 34mm;column-gap:3mm;margin-bottom:0}
.passage .pt{padding-bottom:1.6mm}
.passage .pt{margin:0;text-indent:2.5mm;text-align:justify}
.passage .ps{font-size:7.4pt;line-height:1.45;padding-top:.6mm}
.mx{width:100%;border-collapse:collapse;font-size:8.4pt;text-align:center}
.mx th,.mx td{padding:1.8mm 1mm}
.mx td b{display:block}.mx td span{font-size:7.6pt;color:var(--muted)}
.two{display:grid;grid-template-columns:1.25fr 1fr;gap:6mm;margin-top:4mm}
.exam-passage .para{display:block;margin:0}
.qpage .q{margin-bottom:4.2mm}
.qpage .choices li{margin:.45mm 0}
.exam-passage .pt{margin:0;text-indent:2.5mm;text-align:justify;font-family:"Noto Serif CJK KR",serif;font-size:8.9pt;line-height:1.72}
"""

CSS_A = EXTRA + """
.passage{font-family:"Noto Serif CJK KR",serif;font-size:9.3pt;line-height:1.75}
.passage .pno{font-family:Bod;color:var(--beige);font-size:11pt;line-height:1.3}
.passage .ps{font-family:Pre;color:var(--gold);font-weight:600;border-left:.5px solid var(--beige);padding-left:2mm}
.passage .kw{border-bottom:1px solid var(--navy);font-weight:600;color:var(--navy)}
.mx{border-top:1px solid var(--navy);border-bottom:1px solid var(--navy)}
.mx th{color:var(--gold);font-weight:700;font-size:7.8pt;border-bottom:.5px solid var(--line)}
.mx td{border-bottom:.5px solid var(--line);border-left:.5px solid var(--line)}
.mx td b{font-family:"Noto Serif CJK KR",serif;color:var(--navy)}
.mx td.hl{background:var(--bxl)}
.cbox .v{font-size:8.2pt;padding:1.2mm 0;border-bottom:.5px dotted var(--line);display:grid;grid-template-columns:14mm 1fr;column-gap:1.5mm}
.cbox .vn{display:none}.cbox .v b{color:var(--navy)}
.exam-passage{border:.6px solid var(--navy);padding:3.5mm 4mm;margin-bottom:4mm}
.qpage .q{margin-bottom:7mm}
.qpage .choices li{margin:.5mm 0}
.qpage .bogi{padding:3.6mm 4mm 2mm}
.qpage .exam-passage{padding:4mm 6mm;margin-bottom:6mm}
.xpage .ex{margin-bottom:4mm}
.xpage .evid{margin-top:1mm;padding:1mm 3mm}
.xpage .trap{margin-top:2mm}
"""

CSS_B = EXTRA + """
.passage{font-family:"Noto Serif CJK KR",serif;font-size:9.2pt;line-height:1.72}
.pbox{border-left:4px solid var(--navy);background:#F5F6F8;padding:3mm 3.5mm}
.passage .pno{background:var(--navy);color:#fff;font-family:Pre;font-weight:800;font-size:7.6pt;height:4.4mm;width:4.6mm;display:flex;align-items:center;justify-content:center;margin-top:.8mm}
.passage .ps{font-family:Pre;color:var(--navy);font-weight:700}
.passage .ps:before{content:"";display:block;width:6mm;border-top:2px solid var(--beige);margin-bottom:1mm}
.passage .kw{font-weight:700;color:var(--navy);background:var(--bl)}
.mx th{background:var(--navy);color:#fff;font-size:7.8pt;border:1px solid #fff}
.mx td{background:#F5F6F8;border:1px solid #fff}
.mx td b{color:var(--navy)}
.mx td.hl{background:var(--beige)}
.mx td.hl span{color:var(--navy)}
.exam-passage{padding:1mm 0 3mm;margin-bottom:4mm;border-bottom:1px solid var(--line)}
"""

CSS_C = EXTRA + """
.passage .para{grid-template-columns:6mm 1fr;}
.passage{font-family:"Noto Serif CJK KR",serif;font-size:9.3pt;line-height:1.75}
.passage .pno{font-family:Bod;font-weight:700;color:var(--gold);font-size:11pt;line-height:1.3;grid-row:1 / span 2}
.passage .ps{grid-column:2;grid-row:1;font-family:Pre;font-weight:800;color:var(--navy);font-size:7.4pt;padding:0;margin-bottom:.6mm}
.passage .ps:before{content:"";display:inline-block;width:2mm;height:2mm;border-radius:50%;background:var(--beige);margin-right:1.4mm}
.passage .pt{grid-column:2;grid-row:2}
.passage .kw{background:linear-gradient(transparent 70%,var(--bl) 70%);font-weight:600}
.mx th{color:var(--gold);font-size:7.8pt}
.mx td{background:var(--bxl);border:2px solid #fff;border-radius:3mm}
.mx td b{color:var(--navy)}
.mx td.hl{background:var(--navy)}.mx td.hl b,.mx td.hl span{color:#fff}
.exam-passage{border:1px solid var(--line);border-radius:3mm;padding:2.5mm 4mm;margin-bottom:2.5mm}
.exam-passage .pt{font-size:8.9pt;line-height:1.7}
.qpage .q{margin-bottom:4mm}
.qpage .choices li{margin:.4mm 0}
.qpage .bogi{padding:1.8mm 4mm;margin:1.2mm 0 .6mm}
.qpage .alines div{height:6.5mm}
.xpage .wrong li{font-size:8.4pt}
"""


def build_a():
    work = f"""
<div class="wh"><span class="wh-no">01</span><span class="wh-t">{N.TITLE}</span><span class="wh-a">{N.FIELD}</span>
<span class="wh-src">{N.SOURCE}</span></div>
<div class="key"><span class="lab">핵심 한 줄</span><span class="kt">{N.KEY_LINE}</span></div>
{passage_html()}
<div class="two"><div class="block" style="margin-top:0"><div class="sec-t">지문 구조도 <em>Structure</em></div>{matrix_html()}</div>
<div class="block cbox" style="margin-top:0"><div class="sec-t">핵심 개념 <em>Concepts</em></div>{concepts_html()}</div></div>"""
    prob1 = f"""<div class="cols"><div class="tolink">정답과 해설 8쪽</div>
<div class="intro">{N.Q_INTRO}</div><div class="exam-passage">{passage_html(False, False, False)}</div>
{L.question_html(QS[0])}{L.question_html(QS[1])}</div>"""
    prob2 = f'<div class="cols">{L.question_html(QS[2])}{L.essay_html(dict(ES, lines=["답 :", "", "", ""]))}</div>'
    expl = (f'<div class="ans-box"><span class="al">빠른 정답</span>{ANS()}<span class="ap">본책 23쪽</span></div>'
            f'<div class="cols">{expl_all()}</div>')
    return CSS_A, [L.page_a("wpage", work, 22, "사회 · 01 공공재와 무임승차", BOOK),
                   L.page_a("qpage", prob1, 23, "사회 · 01 공공재와 무임승차 — 실전 문제", BOOK),
                   L.page_a("qpage", prob2, 24, "사회 · 01 공공재와 무임승차 — 실전 문제", BOOK),
                   L.page_a("xpage", expl, 8, "정답과 해설 · 사회 01", BOOK)]


def build_b():
    work = f"""
<div class="wh"><span class="wh-no">01</span><span class="wh-t">{N.TITLE}</span><span class="wh-a">{N.FIELD}</span></div>
<div class="wh-src"><span class="chip">{N.SOURCE}</span><span class="chip">5문단</span><span class="chip">개념 분류형</span></div>
<div class="key"><span class="lab">핵심 한 줄</span><span class="kt">{N.KEY_LINE}</span></div>
<div class="pbox">{passage_html()}</div>
<div class="two"><div class="block" style="margin-top:0"><div class="sec-t">지문 구조도</div>{matrix_html()}</div>
<div class="nbox"><div class="sec-t">핵심 개념</div><div class="in">{concepts_html()}</div></div></div>"""
    prob = f"""<div class="cols"><div>
<div class="intro">{N.Q_INTRO}</div><div class="exam-passage">{passage_html(False, False, False)}</div></div>
<div><div class="tolink">정답과 해설 8쪽</div>{questions_html()}{L.essay_html(ES)}</div></div>"""
    expl = (f'<div class="ans-box"><span class="al">빠른 정답</span>{ANS()}<span class="ap">본책 23쪽</span></div>'
            f'<div class="cols">{expl_all()}</div>')
    return CSS_B, [L.page_b("wpage", work, 22, "독서", "01 공공재와 무임승차 · 사회", tab="독서", book=BOOK),
                   L.page_b("qpage", prob, 23, "독서", "01 공공재와 무임승차 · 실전 문제", tab="독서", book=BOOK),
                   L.page_b("xpage", expl, 8, "해설", "독서 01 공공재와 무임승차", tab="정답과 해설", book=BOOK)]


def build_c():
    work = f"""
<div class="wh"><span class="wh-no">01</span><div><div class="wh-t">{N.TITLE}</div></div><span class="wh-a">{N.FIELD}</span></div>
<div class="wh-src">{N.SOURCE}</div>
<div class="key"><span class="lab">핵심 한 줄</span><span class="kt">{N.KEY_LINE}</span></div>
{passage_html()}
<div class="sumcard"><div class="sec-t"><span>Structure</span>지문 구조도</div>{matrix_html()}</div>"""
    wing1 = (f'<div class="wing" style="top:62mm"><div class="wt">핵심 개념</div>{concepts_html()}</div>'
             '<div class="wing" style="top:128mm"><div class="wt">이렇게 읽기</div>'
             '① 기준(경합성·배제성)부터 잡는다.<br>② 네 칸 표를 그리며 읽는다.<br>③ 공공재의 문제 → 해결 → 한계 순서를 확인한다.</div>')
    prob1 = (f'<div class="intro">{N.Q_INTRO}</div><div class="exam-passage">{passage_html(False, False, False)}</div>'
             + L.question_html(QS[0]) + L.question_html(QS[1]))
    wing2 = ('<div class="wing" style="top:22mm;text-align:right;color:var(--gold);font-weight:800">정답과 해설 8쪽</div>'
             '<div class="wing" style="top:40mm"><div class="wt">개념 | 시장 실패</div>시장이 자원을 효율적으로 배분하지 못하는 상태.</div>'
)
    prob2 = L.question_html(QS[2]) + L.essay_html(ES)
    wing2b = ('<div class="wing" style="top:24mm"><div class="wt">개념 | 서술 방식</div>'
              '분류: 기준에 따라 대상을 나눔.<br>분석: 대상을 구성 요소로 나눔.<br>대조: 차이점을 견줌.</div>')
    expl = expl_all()
    wing3 = (f'<div class="wing answ" style="top:24mm"><div class="wt">빠른 정답</div>{ANS()}'
             '<div style="margin-top:2mm;color:var(--muted)">본책 23쪽</div></div>')
    return CSS_C, [L.page_c("wpage", work, wing1, 22, "Ⅱ. 독서(사회) · 01 공공재와 무임승차", BOOK),
                   L.page_c("qpage", prob1, wing2, 23, "Ⅱ. 독서(사회) · 01 공공재와 무임승차 — 실전 문제", BOOK),
                   L.page_c("qpage", prob2, wing2b, 24, "Ⅱ. 독서(사회) · 01 공공재와 무임승차 — 실전 문제", BOOK),
                   L.page_c("xpage", expl, wing3, 8, "정답과 해설 · 독서 01", BOOK)]


if __name__ == "__main__":
    for name, (base, extra) in {"비문학_시안A_에디토리얼": (L.CSS_A, build_a), "비문학_시안B_네이비블록": (L.CSS_B, build_b),
                                "비문학_시안C_베이지노트": (L.CSS_C, build_c)}.items():
        css, pages = extra()
        L.write(name, base + css, pages)
    print("ok")
