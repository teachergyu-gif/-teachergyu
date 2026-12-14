"""v2 시안 A·B·C HTML 생성.  python3 build.py  →  시안A.html 시안B.html 시안C.html
같은 내용(content.py)을 세 가지 디자인으로 조판한다. 인쇄는 render.js."""
import os, re
from content import *

HERE = os.path.dirname(os.path.abspath(__file__))
BOOK = "문학 작품 분석 · 현대시"

FONTS = """
@font-face{font-family:Pre;font-weight:400;src:url(fonts/Pretendard-Regular.woff2)}
@font-face{font-family:Pre;font-weight:500;src:url(fonts/Pretendard-Medium.woff2)}
@font-face{font-family:Pre;font-weight:600;src:url(fonts/Pretendard-SemiBold.woff2)}
@font-face{font-family:Pre;font-weight:700;src:url(fonts/Pretendard-Bold.woff2)}
@font-face{font-family:Pre;font-weight:800;src:url(fonts/Pretendard-ExtraBold.woff2)}
@font-face{font-family:Pre;font-weight:900;src:url(fonts/Pretendard-Black.woff2)}
@font-face{font-family:Bod;font-weight:400;src:url(fonts/bodoni-moda-latin-400-normal.woff2)}
@font-face{font-family:Bod;font-weight:700;src:url(fonts/bodoni-moda-latin-700-normal.woff2)}
@font-face{font-family:Bod;font-weight:400;font-style:italic;src:url(fonts/bodoni-moda-latin-400-italic.woff2)}
"""

BASE = """
:root{--navy:#29334A;--navy2:#3E4A66;--beige:#BDA895;--gold:#9A8470;--bl:#E6DCCF;--bxl:#F6F2EC;
--ink:#222631;--muted:#7A7F8C;--line:#D9DCE2}
@page{size:A4;margin:0}
*{box-sizing:border-box}
html,body{margin:0;padding:0}
body{font-family:Pre,"Noto Sans CJK KR",sans-serif;color:var(--ink);font-size:9.4pt;line-height:1.6;
 word-break:keep-all;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.page{width:210mm;height:297mm;position:relative;overflow:hidden;page-break-after:always;background:#fff}
.serif{font-family:"Noto Serif CJK KR",serif}
b{font-weight:700}
u{text-underline-offset:2px}
.strike{text-decoration:line-through;text-decoration-color:#B4473F;text-decoration-thickness:1.3px}
.memo{color:#B4473F;font-size:7.6pt;font-weight:600;margin-left:3px;white-space:nowrap}
.poem .l{display:flex;align-items:baseline;position:relative}
.poem .ln{flex:0 0 auto}
.poem .t{flex:0 0 auto}
.poem .ann{flex:1 1 auto;text-align:right;white-space:nowrap}
.choices{list-style:none;margin:1.6mm 0 0;padding:0}
.choices li{margin:.9mm 0}
.choices li,.wrong li,.why .ch{display:flex;align-items:baseline;padding-left:0!important;text-indent:0!important}
.cnum{flex:0 0 1.5em}
.ctx{flex:1 1 auto;min-width:0}
.ctx,.why p,.trap p,.evid,.bogi,.stem,.kt,.vd,.sum-grid .d,.feat li,.model,.concept,.notes .who,.pt{text-align:justify}
.v .vt{white-space:nowrap}
.bogi .bl{text-align:left}
.cn{font-family:"Noto Sans CJK KR",sans-serif;font-weight:400}
.nw{white-space:nowrap}
.alines{margin-top:2mm}
.alines div{border-bottom:1px solid var(--line);height:7.5mm;padding-top:2.5mm;font-size:8pt;color:var(--muted)}
.model{font-family:"Noto Serif CJK KR",serif}
.pts li:before{content:"· "}
"""

# --- 원문 행 표시용 데이터: 어휘 낱말 / 행 주석 ---
ANN = {2: "이별의 가정", 3: "경어체 · 체념", 5: "사랑과 헌신", 9: "희생적 사랑",
       10: "1연 반복 · 수미상관", 12: "반어 · 슬픔의 인내"}
VW = [w for w, _ in VOCAB]


def mark_vocab(text, cls="vw"):
    for i, w in enumerate(VW):
        text = text.replace(w, f'<span class="{cls}" data-n="{i+1}">{w}</span>')
    return text


def poem_html(numbers=True, ann=True, vocab=True):
    out, n = ['<div class="poem">'], 0
    for si, st in enumerate(STANZAS):
        out.append('<div class="st">')
        for line in st:
            n += 1
            t = mark_vocab(line) if vocab else line
            ln = f'<span class="ln">{n}</span>' if numbers else ''
            a = f'<span class="ann">{ANN[n]}</span>' if (ann and n in ANN) else '<span class="ann"></span>'
            out.append(f'<div class="l">{ln}<span class="t">{t}</span>{a}</div>')
        out.append('</div>')
    out.append(f'<div class="by">— {AUTHOR}, 「{TITLE}」 —</div></div>')
    return "\n".join(out)


def gloss_poem_html():
    """시안 A 작품 정리용: 밑줄 + 바로 밑 주석(어휘=파랑, 표현=벽돌색)."""
    from content import GLOSS
    out, n = ['<div class="poem gpoem">'], 0
    for st in STANZAS:
        out.append('<div class="st">')
        for line in st:
            n += 1
            t = line
            for w, kind, note in GLOSS.get(n, []):
                t = t.replace(w, f'<span class="gl g{kind}"><span class="gw">{w}</span><span class="gn">{note}</span></span>', 1)
            out.append(f'<div class="l"><span class="ln">{n}</span><span class="t">{t}</span></div>')
        out.append('</div>')
    out.append(f'<div class="by">— {AUTHOR}, 「{TITLE}」 —</div></div>')
    return "\n".join(out)


def vocab_html():
    return "".join(f'<div class="v"><span class="vn">{i+1}</span><b class="vt">{w}</b><span class="vd">{d}</span></div>'
                   for i, (w, d) in enumerate(VOCAB))


def summary_html():
    rows = "".join(f'<div class="k">{k}</div><div class="d">{d}</div>' for k, d in SUMMARY)
    feats = "".join(f'<li>{f}</li>' for f in FEATURES)
    return f'<div class="sum-grid">{rows}<div class="k">특징</div><div class="d"><ol class="feat">{feats}</ol></div></div>'


def flow_html():
    cells = []
    for i, (a, b, c) in enumerate(FLOW):
        cells.append(f'<div class="fc"><div class="fa">{a}</div><div class="fb">{b}</div><div class="fx">{c}</div></div>')
        if i < len(FLOW) - 1:
            cells.append('<div class="arr">→</div>')
    return '<div class="flow">' + "".join(cells) + '</div>'


def question_html(q, num_cls="qn"):
    bogi = ''
    if q.get("bogi"):
        bogi = f'<div class="bogi"><span class="bogi-t">보기</span>{q["bogi"]}</div>'
    ch = "".join(f'<li><span class="cnum">{CIRC[i]}</span><span class="ctx">{c}</span></li>' for i, c in enumerate(q["choices"]))
    return (f'<div class="q"><div class="qh"><span class="{num_cls}">{q["no"]}</span>'
            f'<span class="qtag">{q["type"]}</span><span class="qsrc">{q["src"]}</span></div>'
            f'<div class="stem">{q["stem"]}</div>{bogi}<ul class="choices">{ch}</ul></div>')


def essay_html(e=None):
    e = e or ESSAY
    lines = "".join(f'<div>{t}</div>' for t in e.get("lines", ["시행 :", "효과 :"]))
    return (f'<div class="q essay"><div class="qh"><span class="qn">{e["no"]}</span>'
            f'<span class="qtag">{e["type"]}</span><span class="qsrc">{e["src"]}</span></div>'
            f'<div class="stem">{e["stem"]}</div><div class="alines">{lines}</div></div>')


def essay_expl_html(e=None):
    e = e or ESSAY
    pts = "".join(f'<li>{p}</li>' for p in e["points"])
    return (f'<div class="ex"><div class="exh"><span class="exn">{e["no"]}</span><span class="ext">{e["type"]}</span>'
            f'<span class="exa">예시 답안</span></div><div class="why"><p class="model">{e["model"]}</p></div>'
            f'<div class="wrong"><span class="tag t-no">채점 요소</span><ul class="pts">{pts}</ul></div></div>')


def answers_html(qs=None, essay=None):
    qs, essay = qs or QUESTIONS, essay or ESSAY
    return ("".join(f'<span class="ans"><b>{q["no"]}</b> {CIRC[q["answer"]-1]}</span>' for q in qs)
            + f'<span class="ans"><b>{essay["no"]}</b> 서술형</span>')


def expl_html(i, qs=None, ex=None):
    q, e = (qs or QUESTIONS)[i], (ex or EXPL)[i]
    ans = q["answer"]
    choice = q["choices"][ans - 1]
    if e.get("strike"):
        s = e["strike"][0]
        choice = choice.replace(s, f'<span class="strike">{s}</span>')
        choice += f'<span class="memo">{e["memo"]}</span>'
    h = [f'<div class="ex"><div class="exh"><span class="exn">{q["no"]}</span>'
         f'<span class="ext">{q["type"]}</span><span class="exa">정답 {CIRC[ans-1]}</span></div>']
    h.append(f'<div class="why"><span class="tag t-ok">왜 정답?</span>'
             f'<div class="ch"><span class="cnum">{CIRC[ans-1]}</span><span class="ctx">{choice}</span></div><p>{e["why"]}</p>')
    if e.get("evid"):
        h.append(f'<div class="evid"><span class="el">근거</span>{e["evid"]}</div>')
    h.append('</div><div class="wrong"><span class="tag t-no">왜 오답?</span><ul>')
    h += [f'<li><span class="cnum">{CIRC[n-1]}</span><span class="ctx">{t}</span></li>' for n, t in e["wrong"]]
    h.append('</ul></div>')
    if e.get("trap"):
        n, t = e["trap"]
        h.append(f'<div class="trap"><div class="trap-h">매력 오답 {CIRC[n-1]}</div><p>{t}</p></div>')
    h.append('</div>')
    return "".join(h)


def logo(kind="navy"):
    return f'<img class="logo" src="../../logo_{kind}.png" alt="RICH ACADEMY">'


# =====================================================================
# 시안 A — 에디토리얼(명조 · 가는 선 · 여백)
# =====================================================================
CSS_A = """
.serifs,h1,.wh-t,.cv-title,.qn,.exn,.sec-t{font-family:"Noto Serif CJK KR",serif}
.run{position:absolute;left:20mm;right:20mm;top:11mm;display:flex;justify-content:space-between;align-items:flex-end;
 font-size:7.6pt;color:var(--muted);border-bottom:.5px solid var(--navy);padding-bottom:1.6mm}
.run .rl{font-family:"Noto Serif CJK KR",serif;color:var(--navy)}
.run .rr{letter-spacing:.22em;color:var(--navy);font-weight:600}
.run .rr i{font-style:normal;letter-spacing:0;border:.6px solid var(--navy);padding:0 4px;margin-left:8px;font-weight:600}
.foot{position:absolute;left:20mm;right:20mm;bottom:10mm;display:flex;justify-content:space-between;font-size:7.4pt;color:var(--muted)}
.foot .pn{font-family:Bod;font-size:12pt;color:var(--navy);line-height:1}
.body{position:absolute;left:20mm;right:20mm;top:21mm;bottom:20mm}
/* 작품 머리 */
.wh{display:flex;align-items:flex-end;gap:5mm;padding-bottom:3mm;border-bottom:.5px solid var(--line)}
.wh-no{font-family:Bod;font-size:44pt;line-height:.8;color:var(--beige)}
.wh-t{font-size:25pt;font-weight:700;color:var(--navy);line-height:1}
.wh-a{font-size:10pt;color:var(--navy2);margin-left:2mm}
.wh-src{margin-left:auto;font-size:7.4pt;color:var(--muted);text-align:right;line-height:1.5}
.key{margin:3.5mm 0 3.5mm;padding:2.4mm 0;border-top:1.6px solid var(--navy);border-bottom:.5px solid var(--navy);
 font-family:"Noto Serif CJK KR",serif;font-size:10.6pt;color:var(--navy);display:flex;gap:5mm;align-items:baseline}
.key .lab{font-family:Pre;font-size:7.4pt;letter-spacing:.2em;color:var(--gold);font-weight:700;white-space:nowrap}
.pw{display:grid;grid-template-columns:1fr 56mm;gap:8mm}
.poem{font-family:"Noto Serif CJK KR",serif;font-size:10.4pt;line-height:1.82;color:var(--ink)}
.poem .st{margin-bottom:1.8mm}
.poem .ln{width:7mm;font-family:Bod;font-size:7.6pt;color:var(--beige)}
.poem .ann{font-family:Pre;font-size:7.4pt;color:var(--gold);font-weight:600}
.poem .ann:not(:empty):before{content:"— ";color:var(--beige)}
.poem .vw{border-bottom:1px dotted var(--gold)}
.poem .by{text-align:right;font-size:8.2pt;color:var(--muted);margin-top:1mm}
/* 밑줄 + 바로 밑 주석 */
:root{--gv:#3F6B98;--ge:#A9533C}
.gpoem{line-height:1.5;font-size:10.8pt}
.gpoem .l{padding-bottom:5.8mm}
.gpoem .st{margin-bottom:2.4mm}
.gpoem .by{margin-top:0}
.gpoem .ln{align-self:flex-start;padding-top:1mm;width:10mm}
.gl{position:relative;display:inline-block}
.gl .gw{padding-bottom:.3mm}
.gv .gw{border-bottom:1px solid var(--gv)}
.ge .gw{border-bottom:1px solid var(--ge)}
.gl .gn{position:absolute;left:50%;top:100%;transform:translateX(-50%);margin-top:.8mm;text-align:center;white-space:nowrap;
 font-family:Pre;font-size:7.4pt;line-height:1.2;font-weight:600;letter-spacing:-.02em}
.gv .gn{color:var(--gv)}.ge .gn{color:var(--ge)}
.glegend{display:flex;gap:4mm;justify-content:flex-end;font-size:7pt;font-weight:600;margin:-1mm 0 1.5mm}
.glegend span:before{content:"";display:inline-block;width:4mm;border-bottom:1.2px solid;vertical-align:middle;margin-right:1.2mm}
.glegend .lv{color:var(--gv)}.glegend .le{color:var(--ge)}
.gpw{grid-template-columns:1fr 66mm;gap:7mm;margin-top:1mm}
.gpw .notes .sec-t em{font-family:Bod;font-style:italic;font-weight:400;color:var(--beige);font-size:9pt;margin-left:1.5mm}
.gpw .sum-grid{grid-template-columns:11mm 1fr;font-size:8.4pt;line-height:1.55}
.gpw .sum-grid .k,.gpw .sum-grid .d{padding:1.2mm 0}
.gpw .sum-grid .k{font-size:7.8pt}
.gpw .feat{padding-left:3.8mm}
.gpw .feat li{margin:.6mm 0}
.gpw .notes .who{margin-top:6mm}
.notes .sec-t{font-size:10pt;font-weight:700;color:var(--navy);border-bottom:.5px solid var(--navy);padding-bottom:1mm;margin-bottom:2mm}
.notes .v{font-size:8.2pt;line-height:1.55;padding:1.3mm 0;border-bottom:.5px dotted var(--line);display:grid;grid-template-columns:14mm 1fr;column-gap:1.5mm}
.notes .vn{display:none}
.notes .v b{color:var(--navy)}
.notes .who{margin-top:5mm;font-size:8.2pt;line-height:1.6}
.notes .who b{display:block;font-family:"Noto Serif CJK KR",serif;font-size:10pt;color:var(--navy);border-bottom:.5px solid var(--navy);padding-bottom:1mm;margin-bottom:1.5mm}
.block{margin-top:4.5mm}
.block>.sec-t{font-size:11.5pt;font-weight:700;color:var(--navy);display:flex;align-items:baseline;gap:3mm;margin-bottom:2.5mm}
.block>.sec-t em{font-family:Bod;font-style:italic;font-weight:400;color:var(--beige);font-size:10pt}
.sum-grid{display:grid;grid-template-columns:20mm 1fr;border-top:1px solid var(--navy)}
.sum-grid .k,.sum-grid .d{padding:1.1mm 0;border-bottom:.5px solid var(--line)}
.sum-grid .k{color:var(--gold);font-weight:700;font-size:8.4pt}
.feat{margin:0;padding-left:4.5mm}
.feat li{margin:.4mm 0}
.flow{display:flex;position:relative;padding-top:3.5mm;border-bottom:.5px solid var(--line);padding-bottom:2.5mm}
.flow:before{content:"";position:absolute;left:1.4mm;right:0;top:4.9mm;border-top:.8px solid var(--beige)}
.fc{flex:1;position:relative;padding:3.6mm 3mm 0 0;display:flex;flex-direction:column}
.fc:before{content:"";position:absolute;left:0;top:-.1mm;width:2.8mm;height:2.8mm;border-radius:50%;background:var(--navy);box-shadow:0 0 0 1.2px #fff}
.fa{font-family:Bod;font-style:italic;color:var(--gold);font-size:9.6pt;line-height:1.2}
.fb{font-size:8.4pt;line-height:1.45;margin:.6mm 0 1.4mm}
.fx{font-family:"Noto Serif CJK KR",serif;font-weight:700;color:var(--navy);font-size:9.2pt;margin-top:auto}
.arr{display:none}
.link{margin-top:3.5mm;font-size:8.4pt;color:var(--navy2);display:flex;gap:3mm}
.link b{color:var(--gold);white-space:nowrap}
/* 문제 쪽 */
.qpage .cols{display:block}
.intro{font-weight:700;font-size:9.6pt;margin-bottom:2.5mm}
.exam-poem{border:.6px solid var(--navy);padding:4mm 7mm 3mm;margin-bottom:6mm}
.exam-poem .poem{font-size:9.8pt;line-height:1.85;column-count:2;column-gap:12mm}
.exam-poem .poem .st{break-inside:avoid}
.exam-poem .poem .by{column-span:all}
.q{margin-bottom:7mm}
.qh{display:flex;align-items:baseline;gap:2.5mm;margin-bottom:1mm}
.qn{font-size:17pt;font-weight:700;color:var(--navy);line-height:1}
.qtag{font-size:7.4pt;color:var(--gold);font-weight:700;letter-spacing:.06em}
.qtag:before{content:"[ "}.qtag:after{content:" ]"}
.qsrc{margin-left:auto;font-size:7pt;color:var(--muted)}
.stem{font-weight:700;font-size:9.6pt}
.bogi{border:.6px solid var(--navy);border-top:2px solid var(--navy);padding:4.5mm 4mm 3mm;margin:2.5mm 0 1mm;position:relative;font-size:8.8pt;line-height:1.7}
.bogi-t{position:absolute;top:-2.6mm;left:50%;transform:translateX(-50%);background:#fff;padding:0 3mm;font-family:"Noto Serif CJK KR",serif;font-weight:700;color:var(--navy);font-size:8.6pt}
.choices{font-size:9pt}
.concept{border-top:1px solid var(--navy);border-bottom:.5px solid var(--navy);padding:2.5mm 0;font-size:8.2pt;color:var(--navy2);margin-top:2mm}
.concept b{color:var(--gold);margin-right:2mm}
.tolink{font-size:7.4pt;color:var(--muted);text-align:right;margin-bottom:2mm}
.qpage .cols>.tolink{float:right;margin:.6mm 0 0}
.qpage .q{margin-bottom:4.4mm}
.qpage .choices li{margin:.15mm 0}
.qpage .exam-poem{padding:3mm 7mm 2.5mm;margin-bottom:5mm}
.qpage .exam-poem .poem{line-height:1.58}
/* 해설 한 단: '왜 정답?·왜 오답?'을 왼쪽 여백 칸에 */
.xpage .body{font-size:8.9pt;line-height:1.56}
.xpage .why,.xpage .wrong{display:grid;grid-template-columns:16mm 1fr;column-gap:3mm;align-items:start}
.xpage .why>*,.xpage .wrong>*{grid-column:2}
.xpage .why>.tag,.xpage .wrong>.tag{grid-column:1;grid-row:1 / span 8;margin:.3mm 0 0}
.xpage .why .model{grid-column:1 / -1}
.xpage .why>.ch{margin-top:0}
.xpage .wrong{margin-top:2.2mm}
.xpage .trap{margin-left:19mm}
.xpage .wrong li{margin:.4mm 0}
.xpage .ex{margin-bottom:4.6mm}
.xpage .ans-box{margin-bottom:5mm}
/* 해설 쪽 */
.xpage .cols{display:block}
.xpage .ex{break-inside:avoid}
.ans-box{display:flex;align-items:center;gap:6mm;border-top:1.6px solid var(--navy);border-bottom:.5px solid var(--navy);padding:2.5mm 0;margin-bottom:6mm}
.ans-box .al{font-family:"Noto Serif CJK KR",serif;font-weight:700;color:var(--navy);font-size:11pt}
.ans{font-size:10pt}.ans b{font-family:Bod;color:var(--gold);font-size:11pt;margin-right:1mm}
.ans-box .ap{margin-left:auto;font-size:7.4pt;color:var(--muted)}
.ex{margin-bottom:6mm}
.exh{display:flex;align-items:baseline;gap:3mm;border-bottom:.5px solid var(--navy);padding-bottom:1.2mm;margin-bottom:2mm}
.exn{font-size:15pt;font-weight:700;color:var(--navy);line-height:1}
.ext{font-weight:700;color:var(--navy)}
.exa{margin-left:auto;font-family:"Noto Serif CJK KR",serif;font-weight:700;color:var(--gold)}
.tag{display:inline-block;font-size:7.4pt;font-weight:700;letter-spacing:.04em;margin-bottom:1mm}
.t-ok{color:var(--navy)}.t-no{color:var(--gold)}
.tag:before{content:"■ "}
.why .ch{font-weight:500;color:var(--navy)}
.why p{margin:.8mm 0 0}
.evid{margin:1.5mm 0 0 0;padding:1.5mm 3mm;border-left:2px solid var(--beige);font-family:"Noto Serif CJK KR",serif;font-size:8.6pt;color:var(--navy2)}
.evid .el{font-family:Pre;font-size:7.2pt;color:var(--gold);font-weight:700;margin-right:2mm}
.wrong{margin-top:2mm}
.wrong ul{list-style:none;margin:0;padding:0}
.wrong li{margin:.5mm 0;padding-left:4.5mm;text-indent:-4.5mm;font-size:8.8pt}
.trap{margin-top:2.5mm;border:.6px solid var(--gold);padding:2mm 3.5mm}
.trap-h{font-weight:700;color:var(--gold);font-size:8.4pt}
.trap p{margin:.5mm 0 0;font-size:8.6pt}
"""


def page_a(kind, body, pn, rl, book=BOOK):
    return (f'<section class="page {kind}"><div class="run"><span class="rl">{rl}</span>'
            f'<span class="rr">RICH ACADEMY<i>이재규T</i></span></div>'
            f'<div class="body">{body}</div>'
            f'<div class="foot"><span>{book}</span><span class="pn">{pn}</span></div></section>')


def cover_a():
    return f"""<section class="page cvA">
<style>
.cvA .band{{position:absolute;right:0;top:0;bottom:0;width:62mm;background:var(--navy)}}
.cvA .vt{{position:absolute;right:16mm;top:24mm;writing-mode:vertical-rl;font-family:Bod;font-size:46pt;color:var(--beige);letter-spacing:.06em;line-height:1}}
.cvA .vt i{{font-style:italic;font-weight:400}}
.cvA .band .logo{{position:absolute;bottom:18mm;right:11mm;width:40mm}}
.cvA .top{{position:absolute;left:20mm;top:20mm;font-size:7.6pt;letter-spacing:.3em;color:var(--navy);font-weight:600}}
.cvA .top:after{{content:"";display:block;width:14mm;border-top:2px solid var(--navy);margin-top:2.5mm}}
.cvA .mid{{position:absolute;left:20mm;top:92mm;width:118mm}}
.cvA .kick{{font-size:9pt;color:var(--gold);font-weight:700;letter-spacing:.14em}}
.cvA .cv-title{{font-size:40pt;font-weight:900;color:var(--navy);line-height:1.2;margin:4mm 0 5mm;letter-spacing:-.02em}}
.cvA .cv-sub{{font-family:"Noto Serif CJK KR",serif;font-size:13pt;color:var(--navy2);border-top:.6px solid var(--navy);padding-top:4mm}}
.cvA .steps{{position:absolute;left:20mm;bottom:28mm;width:118mm;display:grid;grid-template-columns:repeat(3,1fr);border-top:.6px solid var(--navy)}}
.cvA .steps div{{padding:3mm 0;font-size:8pt;color:var(--muted)}}
.cvA .steps b{{display:block;font-family:Bod;font-style:italic;color:var(--beige);font-size:13pt;font-weight:400}}
.cvA .steps span{{color:var(--navy);font-weight:700;font-size:9.4pt}}
.cvA .who{{position:absolute;left:20mm;bottom:16mm;font-size:8.6pt;color:var(--navy)}}
.cvA .who i{{font-style:normal;border:.6px solid var(--navy);padding:.4mm 2mm;margin-left:2mm;font-weight:700}}
</style>
<div class="top">RICH ACADEMY · KOREAN</div>
<div class="mid"><div class="kick">고등 국어 · 문학</div>
<div class="cv-title">문학 작품<br>분석서</div>
<div class="cv-sub">현대시 편 — 작품 정리부터 근거 해설까지</div></div>
<div class="steps"><div><b>i.</b><span>작품 정리</span><br>원문 첨삭 · 흐름도</div>
<div><b>ii.</b><span>실전 문제</span><br>유형별 기출 변형</div>
<div><b>iii.</b><span>근거 해설</span><br>왜 정답 · 왜 오답</div></div>
<div class="who">제작<i>이재규T</i></div>
<div class="band"><div class="vt">Literature <i>& Reading</i></div>{logo('beige')}</div>
</section>"""


def build_a():
    work = f"""
<div class="wh"><span class="wh-no">01</span><span class="wh-t">{TITLE}</span><span class="wh-a">{AUTHOR}</span>
<span class="wh-src">{SOURCE}</span></div>
<div class="key"><span class="lab">핵심 한 줄</span><span class="kt">{KEY_LINE}</span></div>
<div class="pw gpw"><div><div class="glegend"><span class="lv">어휘 풀이</span><span class="le">표현 · 의미</span></div>{gloss_poem_html()}</div>
<aside class="notes"><div class="sec-t">작품 정리 <em>Summary</em></div>{summary_html()}
<div class="who"><b>화자와 상황</b>떠나려는 임을 보내야 하는 화자. 이별은 아직 일어나지 않았고, 화자는 '그때'를 가정하여 말한다.</div></aside></div>
<div class="block"><div class="sec-t">시상의 흐름 <em>Flow</em></div>{flow_html()}</div>
<div class="link"><b>함께 읽기</b>{LINK}</div>"""
    qs = QUESTIONS
    prob = f"""<div class="cols"><div class="tolink">정답과 해설 4쪽</div>
<div class="intro">{Q_INTRO}</div><div class="exam-poem">{poem_html(False, False, False)}</div>
{question_html(qs[0])}{question_html(qs[1])}{question_html(qs[2])}{essay_html()}</div>"""
    expl = (f'<div class="ans-box"><span class="al">빠른 정답</span>{answers_html()}<span class="ap">본책 13쪽</span></div>'
            f'<div class="cols">' + "".join(expl_html(i) for i in range(3)) + essay_expl_html() + '</div>')
    pages = [cover_a(), page_a("wpage", work, 12, "현대시 · 01 진달래꽃"),
             page_a("qpage", prob, 13, "현대시 · 01 진달래꽃 — 실전 문제"),
             page_a("xpage", expl, 4, "정답과 해설 · 현대시 01")]
    return CSS_A, pages


# =====================================================================
# 시안 B — 네이비 블록(고딕 · 남색 띠 · 꼬리표)
# =====================================================================
CSS_B = """
.band{position:absolute;left:0;right:0;top:0;height:13mm;background:var(--navy);display:flex;align-items:center;padding:0 16mm;color:#fff;gap:3mm}
.band .bu{background:var(--beige);color:var(--navy);font-weight:800;font-size:8pt;padding:.6mm 2.4mm}
.band .bt{font-weight:700;font-size:9.4pt}
.band .bw{margin-left:auto;display:flex;align-items:center;gap:3mm;font-size:7.4pt;letter-spacing:.2em;color:var(--beige)}
.band .bw i{font-style:normal;letter-spacing:0;border:1px solid var(--beige);color:#fff;font-weight:700;padding:0 2mm;font-size:8pt}
.tab{position:absolute;right:0;top:40mm;width:8mm;height:46mm;background:var(--beige);color:var(--navy);writing-mode:vertical-rl;
 display:flex;align-items:center;justify-content:center;font-weight:800;font-size:9pt;letter-spacing:.3em}
.foot{position:absolute;left:16mm;right:16mm;bottom:9mm;display:flex;align-items:center;gap:3mm;font-size:7.4pt;color:var(--muted)}
.foot .pn{background:var(--navy);color:#fff;font-weight:800;font-size:8.6pt;min-width:8mm;text-align:center;padding:.6mm 1.5mm}
.foot .fl{flex:1;border-top:1px solid var(--line)}
.body{position:absolute;left:16mm;right:18mm;top:20mm;bottom:19mm}
.wh{display:flex;align-items:center;gap:3.5mm}
.wh-no{background:var(--navy);color:#fff;font-weight:900;font-size:17pt;width:13mm;height:13mm;display:flex;align-items:center;justify-content:center}
.wh-t{font-size:23pt;font-weight:900;color:var(--navy);letter-spacing:-.02em}
.wh-a{font-size:10pt;color:var(--navy2);font-weight:600;padding-left:3mm;border-left:2px solid var(--beige)}
.wh-src{margin-top:2.5mm;display:flex;gap:1.5mm}
.chip{font-size:7.2pt;background:#EEF0F4;color:var(--navy2);padding:.5mm 2.2mm;font-weight:600}
.key{margin:3.5mm 0;background:var(--navy);color:#fff;padding:3mm 4mm;font-size:9.8pt;font-weight:600;display:flex;gap:4mm;align-items:baseline}
.key .lab{color:var(--navy);background:var(--beige);font-size:7.4pt;font-weight:800;padding:.4mm 2mm;white-space:nowrap}
.pw{display:grid;grid-template-columns:1fr 58mm;gap:5mm}
.poembox{border-left:4px solid var(--navy);background:#F5F6F8;padding:3.5mm 5mm}
.poem{font-family:"Noto Serif CJK KR",serif;font-size:10.2pt;line-height:1.85}
.poem .st{margin-bottom:1.6mm}
.poem .ln{width:7mm;font-family:Pre;font-size:7pt;color:#fff;background:var(--navy2);height:3.6mm;line-height:3.6mm;text-align:center;border-radius:1px;margin-right:3mm;width:4.6mm;align-self:center}
.poem .ann{font-family:Pre;font-size:7.2pt;color:var(--navy);font-weight:700}
.poem .ann:not(:empty){flex:0 0 auto;margin-left:auto;background:var(--bl);padding:0 1.8mm;line-height:1.7}
.poem .vw{font-weight:700;color:var(--navy)}
.poem .vw:after{content:attr(data-n);font-family:Pre;font-size:6pt;color:#fff;background:var(--gold);border-radius:50%;width:3mm;height:3mm;display:inline-flex;align-items:center;justify-content:center;vertical-align:super;margin-left:.4mm}
.poem .by{text-align:right;font-size:8pt;color:var(--muted)}
.notes{display:flex;flex-direction:column;gap:3mm}
.nbox{border:1px solid var(--navy)}
.nbox .sec-t{background:var(--navy);color:#fff;font-weight:800;font-size:8.6pt;padding:1.2mm 3mm}
.nbox .in{padding:2mm 3mm;font-size:8pt;line-height:1.55}
.v{margin:.8mm 0;display:grid;grid-template-columns:4.6mm 12.5mm 1fr;column-gap:.6mm;align-items:start}
.v .vn{margin-top:.5mm}
.vn{display:inline-flex;width:3.4mm;height:3.4mm;border-radius:50%;background:var(--gold);color:#fff;font-size:6.2pt;align-items:center;justify-content:center;margin-right:1.2mm;vertical-align:1px}
.v b{color:var(--navy)}
.block{margin-top:4.5mm}
.block .sec-t{display:flex;align-items:center;gap:2mm;font-weight:800;color:var(--navy);font-size:11pt;margin-bottom:2mm}
.block .sec-t:before{content:"";width:3mm;height:3mm;background:var(--beige)}
.sum-grid{display:grid;grid-template-columns:17mm 1fr;gap:.8mm}
.sum-grid .k{background:var(--navy);color:#fff;font-weight:700;font-size:8.2pt;display:flex;align-items:center;justify-content:center;padding:1.2mm 0}
.sum-grid .d{background:#F5F6F8;padding:1.2mm 3mm}
.feat{margin:0;padding-left:4.5mm}
.flow{display:flex;gap:0}
.fc{flex:1;background:var(--navy);color:#fff;padding:2.2mm 3mm 2.2mm 5mm;clip-path:polygon(0 0,calc(100% - 4mm) 0,100% 50%,calc(100% - 4mm) 100%,0 100%,4mm 50%)}
.fc:first-child{clip-path:polygon(0 0,calc(100% - 4mm) 0,100% 50%,calc(100% - 4mm) 100%,0 100%);padding-left:3mm}
.fc:nth-child(3){background:var(--navy2)}.fc:nth-child(5){background:#56617C}.fc:nth-child(7){background:var(--gold)}
.fa{font-size:7.4pt;color:var(--beige);font-weight:800}
.fc:nth-child(7) .fa{color:var(--navy)}
.fb{font-size:7.8pt;line-height:1.35;margin:.5mm 0;min-height:7mm}
.fx{font-weight:800;font-size:8.6pt}
.arr{display:none}
.link{margin-top:4mm;font-size:8.2pt;display:flex;gap:2.5mm;align-items:baseline}
.link b{background:var(--bl);color:var(--navy);font-size:7.4pt;padding:.4mm 2mm;white-space:nowrap}
/* 문제 */
.qpage .cols{display:grid;grid-template-columns:1fr 1fr;column-gap:7mm;position:relative}
.qpage .cols:before{content:"";position:absolute;left:50%;top:0;bottom:-10mm;border-left:1px solid var(--line)}
.intro{font-weight:800;color:var(--navy);font-size:9.6pt;margin-bottom:2mm;padding-bottom:1.5mm;border-bottom:2px solid var(--navy)}
.exam-poem{padding:2mm 1mm 4mm;margin-bottom:4mm;border-bottom:1px solid var(--line)}
.exam-poem .poem{font-size:9.8pt;line-height:1.9}
.q{margin-bottom:6.5mm}
.qh{display:flex;align-items:center;gap:2mm;margin-bottom:1.4mm}
.qn{background:var(--navy);color:#fff;font-weight:900;font-size:11pt;width:7mm;height:7mm;display:flex;align-items:center;justify-content:center}
.qtag{font-size:7.2pt;background:var(--bl);color:var(--navy);font-weight:700;padding:.4mm 2mm}
.qsrc{margin-left:auto;font-size:7pt;color:var(--muted)}
.stem{font-weight:700;font-size:9.5pt}
.bogi{border:1px solid var(--navy);margin:2.5mm 0 1mm;font-size:8.7pt;line-height:1.65;padding:2.5mm 3.5mm}
.bogi-t{display:inline-block;background:var(--navy);color:#fff;font-weight:800;font-size:7.6pt;padding:.2mm 2.5mm;margin:-2.5mm 0 1.5mm -3.5mm}
.bogi-t{display:block;width:max-content}
.choices{font-size:9pt}
.concept{background:#F5F6F8;border-left:4px solid var(--beige);padding:2.2mm 3mm;font-size:8.2pt}
.concept b{color:var(--navy);margin-right:2mm}
.tolink{font-size:7.4pt;color:var(--navy);font-weight:700;text-align:right;margin-bottom:2mm}
.tolink:before{content:"▶ "}
/* 해설 */
.xpage .cols{column-count:2;column-gap:7mm;column-rule:1px solid var(--line)}
.ans-box{display:flex;align-items:center;gap:5mm;background:var(--navy);color:#fff;padding:2.5mm 4mm;margin-bottom:5mm}
.ans-box .al{background:var(--beige);color:var(--navy);font-weight:800;font-size:8pt;padding:.4mm 2mm}
.ans b{color:var(--beige);margin-right:1mm}
.ans-box .ap{margin-left:auto;font-size:7.4pt;color:var(--bl)}
.ex{break-inside:avoid-column;margin-bottom:5mm}
.exh{display:flex;align-items:center;gap:2mm;border-bottom:2px solid var(--navy);padding-bottom:1.2mm;margin-bottom:2mm}
.exn{background:var(--navy);color:#fff;font-weight:900;width:6.5mm;height:6.5mm;display:flex;align-items:center;justify-content:center}
.ext{font-weight:800;color:var(--navy)}
.exa{margin-left:auto;background:var(--beige);color:var(--navy);font-weight:800;font-size:8pt;padding:.3mm 2mm}
.tag{display:inline-block;font-size:7.2pt;font-weight:800;padding:.2mm 1.8mm;margin-bottom:1mm}
.t-ok{background:var(--navy);color:#fff}.t-no{background:#E3E5EA;color:var(--navy)}
.why .ch{font-weight:600}
.why p{margin:.8mm 0 0;font-size:8.8pt}
.evid{margin-top:1.5mm;background:#F5F6F8;padding:1.5mm 2.5mm;font-family:"Noto Serif CJK KR",serif;font-size:8.4pt}
.evid .el{font-family:Pre;font-weight:800;color:var(--gold);margin-right:2mm;font-size:7.2pt}
.wrong{margin-top:2.2mm}
.wrong ul{list-style:none;margin:0;padding:0}
.wrong li{margin:.5mm 0;padding-left:4.5mm;text-indent:-4.5mm;font-size:8.6pt}
.trap{margin-top:2.5mm;border:1.4px solid var(--gold)}
.trap-h{background:var(--gold);color:#fff;font-weight:800;font-size:8pt;padding:.6mm 2.5mm}
.trap p{margin:0;padding:1.5mm 2.5mm;font-size:8.5pt}
"""


def page_b(kind, body, pn, unit, title, tab="현대시", book=BOOK):
    return (f'<section class="page {kind}"><div class="band"><span class="bu">{unit}</span><span class="bt">{title}</span>'
            f'<span class="bw">RICH ACADEMY<i>이재규T</i></span></div>'
            f'<div class="tab">{tab}</div><div class="body">{body}</div>'
            f'<div class="foot"><span class="pn">{pn}</span><span>{book}</span><span class="fl"></span></div></section>')


def cover_b():
    return f"""<section class="page cvB">
<style>
.cvB{{background:var(--navy);color:#fff}}
.cvB .logo{{position:absolute;left:20mm;top:20mm;width:34mm}}
.cvB .tr{{position:absolute;right:20mm;top:23mm;text-align:right;font-size:8pt;color:var(--beige);letter-spacing:.2em;line-height:1.8}}
.cvB .tl{{position:absolute;left:20mm;top:96mm}}
.cvB .k{{display:inline-block;background:var(--beige);color:var(--navy);font-weight:800;font-size:9.4pt;padding:1mm 3mm}}
.cvB .t{{font-weight:900;font-size:52pt;line-height:1.1;letter-spacing:-.03em;margin:6mm 0 0}}
.cvB .t em{{font-style:normal;color:var(--beige)}}
.cvB .bar{{width:30mm;height:2.4mm;background:var(--beige);margin:8mm 0 5mm}}
.cvB .s{{font-size:12pt;color:#D9DCE3;font-weight:500}}
.cvB .cards{{position:absolute;left:20mm;right:20mm;bottom:32mm;display:grid;grid-template-columns:repeat(3,1fr);gap:4mm}}
.cvB .cards div{{border:1px solid rgba(189,168,149,.65);padding:4mm;font-size:8.2pt;color:#C9CDD6;line-height:1.5}}
.cvB .cards b{{display:block;font-size:20pt;font-weight:900;color:var(--beige);line-height:1}}
.cvB .cards span{{display:block;font-size:10.4pt;font-weight:800;color:#fff;margin:2mm 0 1mm}}
.cvB .who{{position:absolute;right:20mm;bottom:16mm;font-size:9pt;color:var(--beige)}}
.cvB .who i{{font-style:normal;border:1px solid var(--beige);color:#fff;padding:.5mm 2.5mm;margin-left:2mm;font-weight:800}}
.cvB .sub{{position:absolute;left:20mm;bottom:16mm;font-size:8pt;color:#9DA3B1;letter-spacing:.06em}}
</style>
{logo('beige')}
<div class="tr">KOREAN LITERATURE<br>SERIES 01</div>
<div class="tl"><span class="k">고등 국어 · 문학</span>
<div class="t">문학 작품<br><em>분석서</em></div><div class="bar"></div>
<div class="s">현대시 편 — 작품 정리부터 근거 해설까지</div></div>
<div class="cards"><div><b>01</b><span>작품 정리</span>원문 첨삭 · 작품 정리 · 흐름도</div>
<div><b>02</b><span>실전 문제</span>유형별 기출 변형 문항</div>
<div><b>03</b><span>근거 해설</span>왜 정답 · 왜 오답 · 매력 오답</div></div>
<div class="sub">특별한 학생을 위한 특별한 교육</div>
<div class="who">제작<i>이재규T</i></div>
</section>"""


def build_b():
    work = f"""
<div class="wh"><span class="wh-no">01</span><span class="wh-t">{TITLE}</span><span class="wh-a">{AUTHOR}</span></div>
<div class="wh-src"><span class="chip">『개벽』 1922 발표</span><span class="chip">시집 『진달래꽃』 1925</span></div>
<div class="key"><span class="lab">핵심 한 줄</span><span class="kt">{KEY_LINE}</span></div>
<div class="pw"><div class="poembox">{poem_html()}</div>
<aside class="notes"><div class="nbox"><div class="sec-t">어휘 풀이</div><div class="in">{vocab_html()}</div></div>
<div class="nbox"><div class="sec-t">화자와 상황</div><div class="in">떠나려는 임을 보내야 하는 화자. 이별은 아직 일어나지 않았고, 화자는 '그때'를 가정하여 말한다.</div></div></aside></div>
<div class="block"><div class="sec-t">작품 정리</div>{summary_html()}</div>
<div class="block"><div class="sec-t">시상의 흐름</div>{flow_html()}</div>
<div class="link"><b>함께 읽기</b>{LINK}</div>"""
    qs = QUESTIONS
    prob = f"""<div class="cols"><div>
<div class="intro">{Q_INTRO}</div><div class="exam-poem">{poem_html(False, False, False)}</div>
{question_html(qs[0])}
<div class="concept"><b>개념 | 반어</b>겉으로 하는 말과 속뜻을 반대로 하여 의미를 강조하는 표현.</div></div>
<div><div class="tolink">정답과 해설 4쪽</div>{question_html(qs[1])}{question_html(qs[2])}{essay_html()}</div></div>"""
    expl = (f'<div class="ans-box"><span class="al">빠른 정답</span>{answers_html()}<span class="ap">본책 13쪽</span></div>'
            f'<div class="cols">' + "".join(expl_html(i) for i in range(3)) + essay_expl_html() + '</div>')
    pages = [cover_b(), page_b("wpage", work, 12, "현대시", "01 진달래꽃 · 김소월"),
             page_b("qpage", prob, 13, "현대시", "01 진달래꽃 · 실전 문제"),
             page_b("xpage", expl, 4, "해설", "현대시 01 진달래꽃", tab="정답과 해설")]
    return CSS_B, pages


# =====================================================================
# 시안 C — 베이지 노트 + 날개(바깥 여백에 어휘·개념·근거)
# =====================================================================
CSS_C = """
.page{background:#fff}
.wingbg{position:absolute;right:0;top:0;bottom:0;width:52mm;background:var(--bxl)}
.run{position:absolute;left:18mm;right:58mm;top:12mm;display:flex;align-items:center;gap:3mm;font-size:7.6pt;color:var(--gold);font-weight:700}
.run .rl{white-space:nowrap}
.run .rline{flex:1;border-top:1px solid var(--beige)}
.run .rr{position:absolute;right:-50mm;top:-1mm;width:42mm;text-align:right;color:var(--navy);font-weight:700}
.run .rr i{font-style:normal;background:var(--navy);color:#fff;padding:.4mm 2mm;margin-left:1.5mm;border-radius:2mm}
.foot{position:absolute;left:18mm;right:8mm;bottom:9mm;display:flex;align-items:baseline;gap:3mm;font-size:7.4pt;color:var(--muted)}
.foot .pn{font-family:Bod;font-weight:700;font-size:13pt;color:var(--navy);margin-left:auto}
.body{position:absolute;left:18mm;right:58mm;top:21mm;bottom:19mm}
.wing{position:absolute;right:8mm;width:40mm;font-size:7.8pt;line-height:1.55}
.wing .wt{font-weight:800;color:var(--navy);font-size:8.4pt;margin-bottom:1.5mm;display:flex;align-items:center;gap:1.5mm}
.wing .wt:before{content:"";width:2.4mm;height:2.4mm;border-radius:50%;background:var(--beige)}
.wing .v{margin:0 0 1.6mm;padding-left:3.4mm;text-indent:-3.4mm;text-align:justify}
.wing .v .vn{display:inline-block;width:3.4mm;text-indent:0;margin:0}
.wing .v .vd{margin-left:1mm}
.wing .vn{font-family:Bod;font-weight:700;color:var(--gold);margin-right:1mm}
.wing .v b{color:var(--navy)}
.wh{display:flex;align-items:flex-end;gap:4mm}
.wh-no{font-family:Bod;font-weight:700;font-size:54pt;line-height:.78;color:var(--navy)}
.wh-t{font-size:24pt;font-weight:800;color:var(--navy);letter-spacing:-.02em;line-height:1}
.wh-a{font-size:9.6pt;color:var(--gold);font-weight:700}
.wh-src{font-size:7.4pt;color:var(--muted);margin-top:2mm}
.key{margin:4mm 0 4.5mm;background:var(--bxl);border-radius:3mm;padding:3mm 4mm;font-size:9.8pt;color:var(--navy);font-weight:600;display:flex;gap:3mm;align-items:baseline}
.key .lab{background:var(--beige);color:#fff;font-size:7.2pt;font-weight:800;border-radius:3mm;padding:.3mm 2.2mm;white-space:nowrap}
.poem{font-family:"Noto Serif CJK KR",serif;font-size:10.6pt;line-height:2.02}
.poem .st{margin-bottom:2mm}
.poem .ln{width:7mm;font-family:Bod;font-size:8pt;color:var(--gold);font-weight:700}
.poem .ann{font-family:Pre;font-size:7.4pt;color:var(--navy);font-weight:700}
.poem .ann:not(:empty):before{content:"";display:inline-block;width:6mm;border-top:1px dashed var(--beige);vertical-align:middle;margin-right:1.5mm}
.poem .vw{background:linear-gradient(transparent 74%,var(--bl) 74%)}
.poem .vw:after{content:attr(data-n);font-family:Bod;font-weight:700;font-size:6.6pt;color:var(--gold);vertical-align:super;margin-left:.3mm}
.poem .by{text-align:right;font-size:8pt;color:var(--muted)}
.sumcard{margin-top:4mm;border:1.2px solid var(--beige);border-radius:3mm;padding:3mm 4mm}
.sumcard .sec-t,.block .sec-t{font-weight:800;color:var(--navy);font-size:10.6pt;margin-bottom:2mm}
.sumcard .sec-t span,.block .sec-t span{font-family:Bod;font-style:italic;font-weight:400;color:var(--gold);margin-right:2mm}
.sum-grid{display:grid;grid-template-columns:14mm 1fr;row-gap:1.2mm}
.sum-grid .k{color:var(--gold);font-weight:800;font-size:8.2pt}
.feat{margin:0;padding-left:4.5mm}
.block{margin-top:4.5mm}
.flow{display:flex;position:relative;padding-top:4mm}
.flow:before{content:"";position:absolute;left:4mm;right:4mm;top:5.6mm;border-top:1.4px solid var(--beige)}
.fc{flex:1;position:relative;padding:3.5mm 1.5mm 0}
.fc:before{content:"";position:absolute;left:1.6mm;top:-.6mm;width:3.2mm;height:3.2mm;border-radius:50%;background:var(--navy);border:1.4px solid #fff}
.fa{font-family:Pre;font-weight:800;color:var(--gold);font-size:7.6pt}
.fb{font-size:8.2pt;line-height:1.4;margin:.6mm 0;min-height:7mm}
.fx{font-weight:800;color:var(--navy);font-size:8.6pt}
.arr{display:none}
/* 문제 */
.intro{font-weight:800;color:var(--navy);font-size:9.6pt;margin-bottom:2.5mm}
.intro:before{content:"";display:inline-block;width:1.4mm;height:3.4mm;background:var(--beige);margin-right:2mm;vertical-align:-1px}
.qpage .cols{display:grid;grid-template-columns:1fr;row-gap:0}
.exam-poem{display:flex;gap:6mm;margin-bottom:2.6mm;border:1px solid var(--line);border-radius:3mm;padding:3mm 5mm}
.exam-poem .poem{font-size:9.6pt;line-height:1.72;column-count:2;column-gap:10mm;flex:1}
.exam-poem .poem .st{break-inside:avoid}
.q{margin-bottom:3.6mm}
.qh{display:flex;align-items:baseline;gap:2mm;margin-bottom:.6mm}
.qn{font-family:Bod;font-weight:700;font-size:19pt;color:var(--navy);line-height:1}
.qtag{font-size:7.2pt;color:var(--gold);font-weight:800;border:1px solid var(--beige);border-radius:3mm;padding:0 2mm}
.qsrc{margin-left:auto;font-size:7pt;color:var(--muted)}
.stem{font-weight:700;font-size:9.5pt}
.bogi{background:var(--bxl);border-radius:3mm;padding:3mm 4mm;margin:2mm 0 1mm;font-size:8.7pt;line-height:1.65}
.bogi-t{display:inline-block;font-weight:800;color:var(--gold);margin-right:2mm}
.bogi-t:before{content:"<";}.bogi-t:after{content:">"}
.choices{font-size:9pt}
.choices li{margin:.3mm 0}
.qpage .bogi{padding:2.4mm 4mm}
.xpage .body{line-height:1.5}
.xpage .ex{margin-bottom:3.6mm}
/* 해설 */
.ex{margin-bottom:5mm}
.exh{display:flex;align-items:baseline;gap:2.5mm;margin-bottom:1.5mm}
.exn{font-family:Bod;font-weight:700;font-size:17pt;color:var(--navy);line-height:1}
.ext{font-weight:800;color:var(--navy)}
.exa{margin-left:auto;background:var(--navy);color:#fff;font-weight:800;font-size:8pt;padding:.3mm 2.5mm;border-radius:3mm}
.tag{display:inline-block;font-size:7.2pt;font-weight:800;padding:0 2mm;border-radius:3mm;margin-bottom:1mm}
.t-ok{background:var(--navy);color:#fff}.t-no{background:var(--bl);color:var(--navy)}
.why .ch{font-weight:600}
.why p{margin:.8mm 0 0;font-size:8.8pt}
.evid{margin-top:1.5mm;font-family:"Noto Serif CJK KR",serif;font-size:8.4pt;color:var(--navy2);padding-left:3mm;border-left:2px dashed var(--beige)}
.evid .el{font-family:Pre;font-weight:800;color:var(--gold);margin-right:2mm;font-size:7.2pt}
.wrong{margin-top:2mm}
.wrong ul{list-style:none;margin:0;padding:0}
.wrong li{margin:.5mm 0;padding-left:4.5mm;text-indent:-4.5mm;font-size:8.6pt}
.trap{margin-top:2.5mm;background:var(--bxl);border-radius:3mm;padding:2.2mm 3.5mm}
.trap-h{font-weight:800;color:var(--gold);font-size:8.2pt}
.trap p{margin:.4mm 0 0;font-size:8.5pt}
.answ .ans{display:flex;justify-content:space-between;border-bottom:1px dashed var(--beige);padding:1mm 0;font-size:9pt}
.answ .ans b{font-family:Bod;color:var(--navy)}
"""


def page_c(kind, body, wing, pn, rl, book=BOOK):
    return (f'<section class="page {kind}"><div class="wingbg"></div><div class="run"><span class="rl">{rl}</span>'
            f'<span class="rline"></span><span class="rr">RICH ACADEMY<i>이재규T</i></span></div>'
            f'<div class="body">{body}</div>{wing}'
            f'<div class="foot"><span>{book}</span><span class="pn">{pn}</span></div></section>')


def cover_c():
    return f"""<section class="page cvC">
<style>
.cvC{{background:var(--bxl)}}
.cvC .card{{position:absolute;left:14mm;right:14mm;top:14mm;bottom:64mm;background:#fff;border-radius:6mm}}
.cvC .lab{{position:absolute;left:14mm;top:14mm;font-size:8pt;color:var(--gold);font-weight:800;letter-spacing:.18em}}
.cvC .no{{position:absolute;right:12mm;top:6mm;font-family:Bod;font-weight:700;font-size:120pt;line-height:1;color:#fff;-webkit-text-stroke:1.4px var(--beige)}}
.cvC .t{{position:absolute;left:14mm;top:74mm;font-weight:900;font-size:46pt;line-height:1.16;color:var(--navy);letter-spacing:-.03em}}
.cvC .t span{{background:linear-gradient(transparent 62%,var(--bl) 62%)}}
.cvC .s{{position:absolute;left:14mm;top:142mm;font-size:12pt;color:var(--navy2);font-weight:600}}
.cvC .list{{position:absolute;left:14mm;right:14mm;bottom:16mm;display:grid;grid-template-columns:repeat(3,1fr);gap:0;border-top:1.4px solid var(--beige)}}
.cvC .list div{{padding:3mm 0 0;font-size:8pt;color:var(--muted)}}
.cvC .list b{{display:block;color:var(--navy);font-size:10pt;font-weight:800}}
.cvC .list b:before{{content:"";display:inline-block;width:2.6mm;height:2.6mm;border-radius:50%;background:var(--beige);margin-right:1.5mm}}
.cvC .logo{{position:absolute;left:50%;transform:translateX(-50%);bottom:24mm;width:40mm}}
.cvC .who{{position:absolute;left:0;right:0;bottom:15mm;text-align:center;font-size:9pt;color:var(--navy);font-weight:700}}
.cvC .who i{{font-style:normal;background:var(--navy);color:#fff;border-radius:3mm;padding:.4mm 2.5mm;margin-left:1.5mm}}
</style>
<div class="card"><div class="lab">고등 국어 · 문학</div><div class="no">01</div>
<div class="t">문학 작품<br><span>분석서</span></div>
<div class="s">현대시 편 — 작품 정리부터 근거 해설까지</div>
<div class="list"><div><b>작품 정리</b>원문 첨삭 · 흐름도</div><div><b>실전 문제</b>유형별 기출 변형</div><div><b>근거 해설</b>왜 정답 · 왜 오답</div></div></div>
{logo('navy')}
<div class="who">제작<i>이재규T</i></div>
</section>"""


def build_c():
    work = f"""
<div class="wh"><span class="wh-no">01</span><div><div class="wh-t">{TITLE}</div></div><span class="wh-a">{AUTHOR}</span></div>
<div class="wh-src">{SOURCE}</div>
<div class="key"><span class="lab">핵심 한 줄</span><span class="kt">{KEY_LINE}</span></div>
{poem_html()}
<div class="sumcard"><div class="sec-t"><span>Summary</span>작품 정리</div>{summary_html()}</div>
<div class="block"><div class="sec-t"><span>Flow</span>시상의 흐름</div>{flow_html()}</div>"""
    wing1 = (f'<div class="wing" style="top:62mm"><div class="wt">어휘 풀이</div>{vocab_html()}</div>'
             f'<div class="wing" style="top:142mm"><div class="wt">화자와 상황</div>떠나려는 임을 보내야 하는 화자. 이별은 아직 일어나지 않았고, \'그때\'를 가정하여 말한다.</div>'
             f'<div class="wing" style="top:196mm"><div class="wt">함께 읽기</div>고려 가요 「가시리」, 「서경별곡」 — 이별의 정한이라는 전통적 정서를 잇는다.</div>')
    qs = QUESTIONS
    prob = (f'<div class="cols"><div class="intro">{Q_INTRO}</div>'
            f'<div class="exam-poem">{poem_html(False, False, False)}</div>'
            + "".join(question_html(q) for q in qs) + essay_html() + '</div>')
    wing2 = ('<div class="wing" style="top:22mm;text-align:right;color:var(--gold);font-weight:800">정답과 해설 4쪽</div>'
             '<div class="wing" style="top:86mm"><div class="wt">개념 | 반어</div>겉으로 하는 말과 속뜻을 반대로 하여 의미를 강조하는 표현. 예) \'죽어도 아니 눈물 흘리우리다\'</div>'
             '<div class="wing" style="top:110mm"><div class="wt">개념 | 수미상관</div>시의 처음과 끝에 같거나 비슷한 구절을 배치하는 방법. 구조적 안정감과 운율을 줌.</div>')
    expl = "".join(expl_html(i) for i in range(3)) + essay_expl_html()
    wing3 = (f'<div class="wing answ" style="top:24mm"><div class="wt">빠른 정답</div>{answers_html()}'
             f'<div style="margin-top:2mm;color:var(--muted)">본책 13쪽</div></div>'
             '<div class="wing" style="top:80mm"><div class="wt">이렇게 보세요</div><b>왜 정답?</b> 정답 선지의 틀린 곳(취소선)과 그 까닭.<br><b>왜 오답?</b> 나머지 선지가 맞는 근거.<br><b>매력 오답</b> 많이 헷갈리는 선지.</div>')
    pages = [cover_c(), page_c("wpage", work, wing1, 12, "Ⅰ. 현대시 · 01 진달래꽃"),
             page_c("qpage", prob, wing2, 13, "Ⅰ. 현대시 · 01 진달래꽃 — 실전 문제"),
             page_c("xpage", expl, wing3, 4, "정답과 해설 · 현대시 01")]
    return CSS_C, pages


JS = """
<script>
// 줄 끝 맞춤: 양쪽 맞춤 전에, 줄 끝이 많이 비는 문단은 자간을 조금(최대 -0.05em) 좁혀 다음 낱말을 끌어올린다.
window.__balance = () => {
  const SEL = '.ctx,.why p,.trap p,.evid,.bogi,.stem,.kt,.vd,.sum-grid .d,.feat li,.model,.concept,.notes .who,.pt,.wing .v';
  const lineEnds = el => {
    const r = document.createRange(); r.selectNodeContents(el);
    const fs = parseFloat(getComputedStyle(el).fontSize);
    const rs = [...r.getClientRects()].filter(x => x.width > 0.5 && x.height > fs * 0.6).sort((a, b) => a.top - b.top);
    const lines = [];
    for (const x of rs) {
      const L = lines[lines.length - 1];
      if (L && Math.abs((x.top + x.bottom) / 2 - L.mid) < fs * 0.55) L.right = Math.max(L.right, x.right);
      else lines.push({ mid: (x.top + x.bottom) / 2, right: x.right });
    }
    return lines.map(l => l.right);
  };
  const bad = (el, right) => { const e = lineEnds(el); return e.length < 2 ? [0, e.length] : [Math.max(...e.slice(0, -1).map(v => right - v)), e.length]; };
  let n = 0;
  for (const el of document.querySelectorAll(SEL)) {
    const cs = getComputedStyle(el), fs = parseFloat(cs.fontSize);
    const right = el.getBoundingClientRect().right - parseFloat(cs.paddingRight) - parseFloat(cs.borderRightWidth);
    const keepAlign = el.style.textAlign; el.style.textAlign = 'left';
    const [b0, l0] = bad(el, right);
    const lim = Math.min(fs * 1.1, (right - el.getBoundingClientRect().left) * 0.035);
    if (l0 >= 2 && b0 > lim) {
      // 1) 자간을 조금 좁혀 다음 낱말을 끌어올린다
      let best = null;
      for (const ls of [-0.01, -0.02, -0.03, -0.04, -0.05]) {
        el.style.letterSpacing = ls.toFixed(2) + 'em';
        const [b, l] = bad(el, right);
        if (l <= l0 && b <= lim) { best = ls; break; }
      }
      el.style.letterSpacing = best === null ? '' : best.toFixed(2) + 'em';
      // 2) 그래도 안 되면 남는 폭을 띄어쓰기 대신 글자 사이로 나눈다(= 그 줄의 자간을 넓힘)
      const spreadOK = l0 <= 3 && b0 <= fs * 3.2;
      if (best === null && spreadOK) el.style.textJustify = 'inter-character';
      if (best !== null || spreadOK) n++;
    }
    el.style.textAlign = keepAlign;
  }
  return n;
};
// 해설·문제 쪽: 아래 여백이 많이 남으면, 남는 여백의 절반까지 해설 사이 간격으로 나눠 쓴다
window.__spread = () => {
  const mm = 96 / 25.4, out = [];
  for (const pg of document.querySelectorAll('.xpage, .qpage')) {
    const body = pg.querySelector('.body'), exs = [...pg.querySelectorAll(pg.classList.contains('xpage') ? '.ex' : '.q')];
    if (!body || exs.length < 2) continue;
    const limit = body.getBoundingClientRect().bottom;
    const bottom = () => Math.max(...exs.map(e => e.getBoundingClientRect().bottom));
    const left = limit - bottom();
    if (left < 12 * mm) { out.push(0); continue; }
    const target = limit - left / 2;
    const base = exs.map(e => parseFloat(getComputedStyle(e).marginBottom));
    const set = x => exs.forEach((e, i) => { if (i < exs.length - 1) e.style.marginBottom = (base[i] + x) + 'px'; });
    let lo = 0, hi = left;
    for (let k = 0; k < 18; k++) { const m = (lo + hi) / 2; set(m); if (bottom() <= target) lo = m; else hi = m; }
    set(lo); out.push(Math.round(lo / mm * 10) / 10);
  }
  return out;
};
</script>"""


def fix_text(h):
    h = re.sub(r'([①-⑤㉠-㉻])', r'<span class="cn">\1</span>', h)
    return h.replace('&lt;보기&gt;', '<span class="nw">&lt;보기&gt;</span>')


def write(name, css, pages):
    pages = [fix_text(p) for p in pages]
    html = (f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>{name}</title>'
            f'<style>{FONTS}{BASE}{css}</style>{JS}</head><body>' + "\n".join(pages) + '</body></html>')
    with open(os.path.join(HERE, name + ".html"), "w", encoding="utf-8") as f:
        f.write(html)


if __name__ == "__main__":
    write("시안A_에디토리얼", *build_a())
    write("시안B_네이비블록", *build_b())
    write("시안C_베이지노트", *build_c())
    print("ok")
