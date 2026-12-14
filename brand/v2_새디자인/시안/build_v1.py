"""기존 디자인(v1)으로 같은 내용을 조판 → 기존v1_문학.html, 기존v1_비문학.html
v1 기준: brand/v1_기존디자인/README.md (요약 자료 HTML 틀 + 문제 은행 한글 양식 2단 + 개념 표지)"""
import os
import build as L
import content as C
import content_nonlit as N
import build_nonlit as NB

CIRC = "①②③④⑤"
LOGO = "../../"

CSS = """
@font-face{font-family:Pre;font-weight:400;src:url(fonts/Pretendard-Regular.woff2)}
@font-face{font-family:Pre;font-weight:600;src:url(fonts/Pretendard-SemiBold.woff2)}
@font-face{font-family:Pre;font-weight:700;src:url(fonts/Pretendard-Bold.woff2)}
:root{--navy:#29334A;--beige:#BDA895;--gold:#9A8470;--gl:#E6DCCF;--gxl:#F6F2EC;--ink:#222631;--muted:#7A7F8C;--line:#E1E3E8}
@page{size:A4;margin:0}*{box-sizing:border-box}html,body{margin:0}
body{font-family:Pre,"Noto Sans CJK KR",sans-serif;color:var(--ink);font-size:9.6pt;line-height:1.62;word-break:keep-all;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.page{width:210mm;height:297mm;position:relative;overflow:hidden;page-break-after:always;background:#fff}
.cn{font-family:"Noto Sans CJK KR",sans-serif}
.nw{white-space:nowrap}
.bogi .bl{display:inline-block;margin-right:4mm}
.serif{font-family:"Noto Serif CJK KR",serif}
/* ---- 표지(개념 표지) ---- */
.cv{background:#fff url(../../cover_all_around_korean_navy.jpg) no-repeat;background-size:210mm 297mm}
.cv .l{position:absolute;right:14mm;bottom:21mm;text-align:right;font-family:"NanumSquare","나눔스퀘어",sans-serif;font-weight:800;color:var(--navy)}
.cv .l1{font-size:19pt;margin-bottom:5.5mm}.cv .l2{font-size:21pt}
.cv .t{position:absolute;left:15mm;bottom:18.5mm;font-family:"NanumSquare","나눔스퀘어",sans-serif;font-weight:800;font-size:31pt;color:var(--navy)}
/* ---- 요약 자료 틀 ---- */
.sum{padding:15mm 16mm 0}
.p-meta{display:flex;align-items:center;gap:2.5mm}
.p-idx{font-family:"Noto Serif CJK KR",serif;font-weight:900;font-size:15pt;color:var(--gold);line-height:1}
.tag{background:var(--navy);color:#fff;font-size:8pt;font-weight:600;padding:.6mm 2.4mm;border-radius:2px}
.p-exam{font-size:8.6pt;color:var(--navy);font-weight:600}
.p-title{font-family:"Noto Serif CJK KR",serif;font-weight:700;font-size:21pt;color:var(--navy);margin:2.5mm 0 3.5mm;line-height:1.3}
.p-core{background:var(--gxl);border-left:3px solid var(--beige);padding:3mm 4mm;font-size:10pt;font-weight:600;color:var(--navy)}
.p-core .lab{display:block;font-size:7.4pt;letter-spacing:.25em;color:var(--gold);margin-bottom:.8mm}
.rule{border-top:2px solid var(--navy);margin:4mm 0 3mm}
.sec-h{font-family:"Noto Serif CJK KR",serif;font-weight:700;font-size:13pt;color:var(--navy);padding-bottom:2mm;border-bottom:1px solid var(--line);margin-bottom:3.5mm}
.card{border:1px solid var(--line);border-radius:3px;padding:3mm 4.5mm;margin-bottom:2.6mm}
.g{border-left:3px solid var(--beige);padding-left:2.5mm;font-weight:700;color:var(--navy);font-size:10.4pt;margin-bottom:2mm}
.card ul{margin:0;padding-left:0;list-style:none}
.card li{position:relative;padding-left:4.5mm;margin:.5mm 0}
.card li:before{content:"";position:absolute;left:.8mm;top:2.2mm;width:1.5mm;height:1.5mm;border-radius:50%;background:var(--beige)}
.hl{font-weight:700;background:linear-gradient(transparent 62%,var(--gl) 62%)}
.exb{background:#F4F5F8;border-radius:3px;padding:2.6mm 4mm;margin-top:2.5mm;display:flex;gap:4mm}
.exb .el{color:var(--gold);font-weight:700;font-size:8.6pt;white-space:nowrap}
.poem2{font-family:"Noto Serif CJK KR",serif;columns:2;column-gap:10mm;line-height:1.7;font-size:9.6pt}
.poem2 .st{break-inside:avoid;margin-bottom:2mm}
.tbl{width:100%;border-collapse:collapse;font-size:9pt;text-align:center}
.tbl th{background:#EEF0F3;color:var(--navy);font-weight:700;padding:1.8mm;border:1px solid var(--line)}
.tbl td{border:1px solid var(--line);padding:1.8mm}
.foot{position:absolute;left:16mm;right:16mm;bottom:10mm;display:flex;justify-content:space-between;font-size:7.6pt;color:var(--muted)}
/* ---- 문제 은행 한글 양식 ---- */
.hwp{font-family:"Noto Serif CJK KR",serif;font-size:9.2pt;line-height:1.66;color:#111}
.h1top{position:absolute;left:18mm;right:18mm;top:15mm;border-top:2px solid #222}
.h1title{position:absolute;left:18mm;right:18mm;top:26mm;text-align:center;font-family:"NanumSquare","나눔스퀘어",sans-serif;font-weight:800;font-size:22pt;color:var(--navy)}
.h1no{position:absolute;right:18mm;top:19mm;font-family:"Noto Serif CJK KR",serif;font-weight:900;font-size:17pt}
.h1logo{position:absolute;left:18mm;top:44mm;width:52mm}
.h1bot{position:absolute;left:18mm;right:18mm;top:55mm;border-top:2px solid #222}
.hh{position:absolute;left:18mm;right:18mm;top:13mm;height:12mm;display:flex;align-items:flex-end;border-bottom:1px solid #999;padding-bottom:1.4mm}
.hh .who{border:1.2px solid #222;border-radius:2.5mm;font-family:"NanumSquare",sans-serif;font-weight:800;font-size:10.5pt;padding:.2mm 2mm}
.hh .ra{flex:1;text-align:center;font-family:"Noto Sans CJK KR",sans-serif;font-weight:300;font-size:20pt;letter-spacing:.06em;line-height:1;color:#333}
.hh .sc{font-family:"NanumSquare",sans-serif;font-weight:800;font-size:8.4pt;color:var(--navy);margin-right:2.5mm}
.hh .pn{font-family:"Noto Serif CJK KR",serif;font-weight:900;font-size:21pt;line-height:.9}
.hcols{position:absolute;left:18mm;right:18mm;bottom:22mm;display:grid;grid-template-columns:1fr 1fr;column-gap:8mm}
.hcols:before{content:"";position:absolute;left:50%;top:0;bottom:0;border-left:1px solid #555}
.hcols.first{top:59mm}.hcols.rest{top:30mm}
.intro{font-weight:700;margin-bottom:1.5mm}
.pbox{border:1px solid #333;padding:2.5mm 3.5mm;margin-bottom:4mm}
.pbox .st{margin-bottom:1.8mm}
.pbox p{margin:0;text-indent:2.5mm}
.qq{margin-bottom:4mm}
.qq .stem{font-weight:700;padding-left:4.5mm;text-indent:-4.5mm}
.qq ol{list-style:none;margin:1mm 0 0;padding:0}
.qq li{padding-left:5mm;text-indent:-5mm;margin:.3mm 0}
.bogi{border:1px solid #333;padding:3.5mm 3.5mm 2mm;margin:2.5mm 0 1.5mm;position:relative}
.bogi:before{content:"< 보 기 >";position:absolute;top:-2.4mm;left:50%;transform:translateX(-50%);background:#fff;padding:0 2mm;font-size:8.6pt;font-weight:700}
.al{border-bottom:1px solid #999;height:7mm}
.xa{font-weight:400;margin:0 0 1mm}
.xp{padding-left:5mm;text-indent:-5mm;margin:0 0 1.2mm;text-align:justify}
.ox{font-weight:700;margin:1.2mm 0 .5mm}
.xx{margin-bottom:6mm}
.slash{position:absolute;left:50%;transform:translateX(-50%);bottom:9mm;width:14mm;height:9mm;border:1px solid #333;
 background:linear-gradient(to bottom right,transparent calc(50% - .5px),#333 calc(50% - .5px),#333 calc(50% + .5px),transparent calc(50% + .5px));font-family:"Noto Serif CJK KR",serif;font-size:8.6pt;font-weight:700}
.slash b{position:absolute;left:1.4mm;top:-.6mm}.slash i{position:absolute;right:1.2mm;bottom:-.6mm;font-style:normal}
.bk{position:absolute;right:18mm;bottom:9.5mm;font-size:7.6pt;color:#777;font-family:Pre}
"""


def circ(s):
    return L.fix_text(s)


def cover():
    return ('<section class="page cv"><div class="l"><div class="l1">현대시 편</div><div class="l2">문학 작품 분석서</div></div>'
            '<div class="t">문학</div></section>')


def foot(book, pn, tot):
    return f'<div class="foot"><span>{book}</span><span>{pn} / {tot}</span></div>'


def lit_summary():
    poem = "".join('<div class="st">' + "<br>".join(st) + '</div>' for st in C.STANZAS)
    vocab = " / ".join(f'{w}: {d.rstrip(".")}' for w, d in C.VOCAB)
    summ = "".join(f'<li><span class="hl">{k}</span>: {d}</li>' for k, d in C.SUMMARY)
    feats = "".join(f'<li>{f}</li>' for f in C.FEATURES)
    flow = "".join(f'<li><span class="hl">{a}</span>: {b} → {c}</li>' for a, b, c in C.FLOW)
    return f"""<section class="page"><div class="sum">
<div class="p-meta"><span class="p-idx">01</span><span class="tag">현대시</span><span class="p-exam">김소월</span></div>
<div class="p-title">진달래꽃</div>
<div class="p-core"><span class="lab">핵심 한 줄</span>{C.KEY_LINE}</div>
<div class="rule"></div>
<div class="sec-h">작품 분석</div>
<div class="card"><div class="g">작품 원문</div><div class="poem2">{poem}</div>
<div class="exb"><span class="el">어휘</span><span>{vocab}</span></div></div>
<div class="card"><div class="g">작품 정리</div><ul>{summ}</ul></div>
<div class="card"><div class="g">표현상 특징</div><ul>{feats}</ul></div>
<div class="card"><div class="g">시상의 흐름</div><ul>{flow}<li><span class="hl">연계</span>: {C.LINK}</li></ul></div>
</div>{foot("현대시 문학 작품 분석 자료", 12, 40)}</section>"""


def nonlit_summary():
    paras = "".join(f'<li><span class="hl">{i+1}문단</span>: {s}</li>' for i, (_, s) in enumerate(N.PARAS))
    cons = "".join(f'<li><span class="hl">{w}</span>: {d}</li>' for w, d in N.CONCEPTS)
    m = N.MATRIX
    tbl = ('<table class="tbl"><tr><th></th><th>배제성 있음</th><th>배제성 없음</th></tr>'
           f'<tr><th>경합성 있음</th><td>{m[("경합","배제")][0]} ({m[("경합","배제")][1]})</td><td>{m[("경합","비배제")][0]} ({m[("경합","비배제")][1]})</td></tr>'
           f'<tr><th>경합성 없음</th><td>{m[("비경합","배제")][0]} ({m[("비경합","배제")][1]})</td><td>{m[("비경합","비배제")][0]} ({m[("비경합","비배제")][1]})</td></tr></table>')
    return f"""<section class="page"><div class="sum">
<div class="p-meta"><span class="p-idx">01</span><span class="tag">사회</span><span class="p-exam">{N.SOURCE}</span></div>
<div class="p-title">{N.TITLE}</div>
<div class="p-core"><span class="lab">핵심 한 줄</span>{N.KEY_LINE}</div>
<div class="rule"></div>
<div class="sec-h">지문 요약</div>
<div class="card"><div class="g">문단별 요약</div><ul>{paras}</ul></div>
<div class="sec-h" style="margin-top:5mm">핵심 개념 정리</div>
<div class="card"><div class="g">재화를 나누는 기준</div><ul>{cons}</ul>
<div class="exb"><span class="el">예시</span><span>가로등 불빛은 한 사람이 쬔다고 다른 사람의 밝기가 줄지 않고(비경합성), 요금을 내지 않은 사람만 막을 수도 없다(비배제성).</span></div></div>
<div class="card"><div class="g">한눈에 비교</div>{tbl}</div>
</div>{foot("독서 지문 분석 자료", 22, 40)}</section>"""


def q_hwp(q):
    bogi = f'<div class="bogi">{q["bogi"]}</div>' if q.get("bogi") else ''
    ch = "".join(f'<li>{CIRC[i]} {c}</li>' for i, c in enumerate(q["choices"]))
    return f'<div class="qq"><div class="stem">{q["no"]}. {q["stem"]}</div>{bogi}<ol>{ch}</ol></div>'


def essay_hwp(e):
    return f'<div class="qq"><div class="stem">{e["no"]}. [서술형] {e["stem"]}</div><div class="al"></div><div class="al"></div></div>'


def x_hwp(q, e):
    a = q["answer"]
    wrong = "".join(f'<p class="xp">{CIRC[n-1]} {t}</p>' for n, t in e["wrong"])
    return (f'<div class="xx"><p class="xa">{q["no"]}. {CIRC[a-1]}</p><p class="xp">{CIRC[a-1]} {e["why"]}</p>'
            f'<p class="ox">[오답풀이]</p>{wrong}</div>')


def xe_hwp(e):
    return (f'<div class="xx"><p class="xa">{e["no"]}. [서술형] 예시 답안</p><p class="xp" style="padding-left:0;text-indent:0">{e["model"]}</p>'
            f'<p class="ox">[채점 요소]</p>' + "".join(f'<p class="xp">· {p}</p>' for p in e["points"]) + '</div>')


def slash(pn, tot, book):
    return f'<div class="slash"><b>{pn}</b><i>{tot}</i></div><div class="bk">{book}</div>'


def head(sc, pn):
    return (f'<div class="hh"><span class="who">이재규T</span><span class="ra">RICH ACADEMY</span>'
            f'<span class="sc">리치아카데미 | {sc}</span><span class="pn">{pn}</span></div>')


def lit_problem():
    poem = "".join('<div class="st">' + "<br>".join(st) + '</div>' for st in C.STANZAS)
    left = (f'<div><div class="intro">【1~4】 다음 시를 읽고 물음에 답하시오.</div><div class="pbox">{poem}'
            f'<div style="text-align:right">- 김소월, 「진달래꽃」</div></div>{q_hwp(C.QUESTIONS[0])}</div>')
    right = f'<div>{q_hwp(C.QUESTIONS[1])}{q_hwp(C.QUESTIONS[2])}{essay_hwp(C.ESSAY)}</div>'
    return (f'<section class="page hwp"><div class="h1top"></div><div class="h1no">1</div>'
            f'<div class="h1title">진달래꽃 실전 문제</div><img class="h1logo" src="{LOGO}logo_slogan_navy.png">'
            f'<div class="h1bot"></div><div class="hcols first">{left}{right}</div>{slash(1, 4, "진달래꽃 실전 문제")}</section>')


def lit_expl():
    xs = "".join(x_hwp(C.QUESTIONS[i], C.EXPL[i]) for i in range(3)) + xe_hwp(C.ESSAY)
    return (f'<section class="page hwp">{head("현대시", 4)}<div class="hcols rest" style="display:block;column-count:2;column-gap:8mm;column-rule:1px solid #555">'
            f'{xs}</div>{slash(4, 4, "진달래꽃 실전 문제")}</section>').replace('class="hcols rest" style="display:block', 'class="hcols rest nb" style="display:block')


def nonlit_problem():
    ps = "".join(f'<p>{t}</p>' for t, _ in N.PARAS)
    left = f'<div><div class="intro">【1~4】 다음 글을 읽고 물음에 답하시오.</div><div class="pbox">{ps}</div></div>'
    right = f'<div>{q_hwp(N.QUESTIONS[0])}{q_hwp(N.QUESTIONS[1])}{q_hwp(N.QUESTIONS[2])}{essay_hwp(N.ESSAY)}</div>'
    return (f'<section class="page hwp">{head("독서", 2)}<div class="hcols rest">{left}{right}</div>'
            f'{slash(2, 4, "독서 실전 문제")}</section>')


def nonlit_expl():
    xs = "".join(x_hwp(N.QUESTIONS[i], N.EXPL[i]) for i in range(3)) + xe_hwp(N.ESSAY)
    return (f'<section class="page hwp">{head("독서", 4)}<div class="hcols rest nb" style="display:block;column-count:2;column-gap:8mm;column-rule:1px solid #555">'
            f'{xs}</div>{slash(4, 4, "독서 실전 문제")}</section>')


def write(name, pages):
    html = (f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>{name}</title><style>{CSS}'
            '.nb:before{display:none}</style></head><body>' + "\n".join(circ(p) for p in pages) + '</body></html>')
    open(os.path.join(L.HERE, name + ".html"), "w", encoding="utf-8").write(html)


if __name__ == "__main__":
    write("기존v1_문학", [cover(), lit_summary(), lit_problem(), lit_expl()])
    write("기존v1_비문학", [nonlit_summary(), nonlit_problem(), nonlit_expl()])
    print("ok")
