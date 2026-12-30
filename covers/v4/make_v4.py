"""Hybrid cover directions: each one joins the strong points of two or three v3 designs.
Usage: python3 covers/v4/make_v4.py "<제목>" "<학교 학년>" "<과목>" [out_dir] [designs, e.g. 1,4,7]"""
import json, os, subprocess, sys
from math import sin, pi

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "v3"))
from make_v3 import NM, LOGO, R, SERIES, SLOGAN, TEACHER, e, fit, first_syllable, jamo, page, split_title  # noqa: E402

SUNSET = ["#FFE07A", "#FFC857", "#FFA94D", "#FF8A4C", "#F96A4F", "#EE4E5A", "#D9416F", "#B53C84", "#8A3D97", "#5E3E9E"]
OCEAN = ["#1F2A6B", "#25409A", "#2B5FC2", "#2F86D6", "#2BAAD6", "#3CC3C9", "#6BD3B3", "#A6E19B", "#D9EA86"]
BLOOM = ["#5A2D82", "#8A3D97", "#C04B8E", "#EE6A7B", "#F99A7A", "#FCC58A", "#FDE3A0"]


def waves(x0, y0, w, h, pal, phase=0.0, amp=1.0, shadow="ds"):
    """Paper-cut wavy bands filling the box (x0, y0, w, h), first colour at the top."""
    n = len(pal)
    out = [f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="{pal[0]}"/>']
    for i in range(1, n):
        yb = y0 + h * i / n
        pts = [f"M{x0 - 5},{y0 + h + 30}"]
        for k in range(61):
            x = x0 - 5 + (w + 10) * k / 60
            y = yb + amp * (4.5 * sin(k / 60 * 2 * pi * 1.25 + phase + i * .55) + 2.4 * sin(k / 60 * 2 * pi * 2.9 + i * 1.1))
            pts.append(f"L{x:.1f},{y:.1f}")
        pts.append(f"L{x0 + w + 5},{y0 + h + 30} Z")
        out.append(f'<path d="{" ".join(pts)}" fill="{pal[i]}" filter="url(#{shadow})"/>')
    return "".join(out)


SHADOW_DEF = ('<filter id="ds" x="-5%" y="-10%" width="110%" height="130%"><feDropShadow dx="0" dy="-.8" stdDeviation=".8" '
              'flood-color="#000" flood-opacity=".26"/></filter>'
              '<filter id="lift" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="1.2" dy="2" stdDeviation="1.6" '
              'flood-color="#1B1B3A" flood-opacity=".28"/></filter>')


def subj2(s):
    s = s.replace(" ", "")
    return s[:2] if len(s) >= 2 else (s * 2)[:2]


def cube(x, y, s, ch, ids=("ct", "cl", "cr"), font="Black Han Sans", ink="#fff"):
    """Isometric cube whose top-left vertex of the top face is (x, y); ch is written on the left face."""
    top = f"{x},{y} {x+s*.87},{y-s*.5} {x+s*1.74},{y} {x+s*.87},{y+s*.5}"
    lf = f"{x},{y} {x+s*.87},{y+s*.5} {x+s*.87},{y+s*1.5} {x},{y+s}"
    rt = f"{x+s*.87},{y+s*.5} {x+s*1.74},{y} {x+s*1.74},{y+s} {x+s*.87},{y+s*1.5}"
    fs, X0 = s * .62, x + s * .435
    a, b, tp, bt = (k * fs / 100 for k in JM.get(ch, (15, 85, -62, -10))) if ch else (0, 0, 0, 0)
    t = (f'<text x="{X0 - (a + b) / 2:.2f}" y="{y + s * .75 - (tp + bt) / 2:.2f}" font-size="{fs:.2f}" fill="{ink}" font-family="{font}" '
         f'transform="skewY(30) translate(0,{-X0*0.577:.2f})">{e(ch)}</text>') if ch else ""
    return (f'<polygon points="{top}" fill="url(#{ids[0]})"/><polygon points="{lf}" fill="url(#{ids[1]})"/>'
            f'<polygon points="{rt}" fill="url(#{ids[2]})"/>{t}')


def grads(prefix, top, left, right):
    g = lambda i, a, b, x2="0", y2="1": (f'<linearGradient id="{i}" x1="0" y1="0" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{a}"/>'
                                         f'<stop offset="1" stop-color="{b}"/></linearGradient>')
    return g(prefix + "t", *top, "1", "1") + g(prefix + "l", *left) + g(prefix + "r", *right)


# ------------------------------------------------------------------ 1. 물결 자모  (물결 창 + 자모 콜라주)
JM = {"ㄱ":(17,80,-60,-11),"ㄲ":(13,84,-60,-11),"ㄳ":(11,88,-55,-15),"ㄴ":(20,82,-60,-12),"ㄵ":(15,88,-55,-14),"ㄶ":(18,84,-56,-13),"ㄷ":(18,79,-60,-12),"ㄸ":(14,89,-60,-12),"ㄹ":(20,81,-60,-12),"ㄺ":(14,85,-55,-15),"ㄻ":(14,86,-55,-15),"ㄼ":(14,85,-55,-15),"ㄽ":(11,88,-55,-15),"ㄾ":(15,85,-55,-15),"ㄿ":(14,86,-55,-15),"ㅀ":(15,84,-56,-13),"ㅁ":(19,79,-60,-12),"ㅂ":(20,80,-60,-12),"ㅃ":(15,86,-60,-11),"ㅄ":(12,89,-55,-14),"ㅅ":(14,84,-62,-11),"ㅆ":(8,92,-62,-10),"ㅇ":(21,79,-61,-10),"ㅈ":(13,87,-60,-11),"ㅉ":(8,92,-60,-10),"ㅊ":(12,88,-66,-10),"ㅋ":(17,80,-60,-12),"ㅌ":(19,81,-60,-12),"ㅍ":(16,84,-60,-12),"ㅎ":(16,84,-65,-6),"ㅏ":(44,68,-78,8),"ㅐ":(37,64,-78,8),"ㅑ":(44,67,-78,8),"ㅒ":(37,64,-78,8),"ㅓ":(33,58,-78,8),"ㅔ":(30,69,-78,7),"ㅕ":(33,58,-78,8),"ㅖ":(30,69,-79,7),"ㅗ":(10,90,-28,-2),"ㅘ":(7,94,-78,8),"ㅙ":(9,88,-80,7),"ㅚ":(11,86,-78,8),"ㅛ":(10,90,-28,-2),"ㅜ":(11,90,-34,8),"ㅝ":(8,85,-78,8),"ㅞ":(9,86,-80,7),"ㅟ":(6,83,-78,8),"ㅠ":(10,90,-34,8),"ㅡ":(10,90,-12,-5),"ㅢ":(11,86,-78,8),"ㅣ":(46,54,-78,8)}  # Black Han Sans ink box per 100 units: left, right, top, bottom (baseline 0)

# where the jamo of the first syllable go: (centre x, centre y, size) for initial, vowel, final
JAMO_LAYOUT = {
    "v": ([(74, 104, 150), (160, 120, 178), (100, 186, 118)], [(80, 128, 172), (160, 130, 190)]),
    "h": ([(100, 86, 150), (108, 146, 186), (112, 190, 112)], [(102, 102, 170), (108, 178, 190)]),
    "c": ([(78, 90, 128), (124, 126, 170), (104, 188, 100)], [(80, 112, 150), (128, 140, 186)]),
}


def h1(T):
    l, v, f = jamo(first_syllable(T["title"]))
    kind = "v" if v in "ㅏㅐㅑㅒㅓㅔㅕㅖㅣ" else "h" if v in "ㅗㅛㅜㅠㅡ" else "c"
    spots = JAMO_LAYOUT[kind][0 if f else 1]
    pals = [(SUNSET, .3), (OCEAN, 1.7), (BLOOM[::-1], 3.1)]
    g = []
    for i, (ch, (cx, cy, s), (pal, ph)) in enumerate(zip([c for c in (l, v, f) if c], spots, pals)):
        a, b, t, d = (k * s / 100 for k in JM[ch])
        x, y = cx - (a + b) / 2, cy - (t + d) / 2
        g.append(f'<clipPath id="j{i}"><text x="{x:.1f}" y="{y:.1f}" font-family="Black Han Sans" font-size="{s}">{e(ch)}</text></clipPath>'
                 f'<g filter="url(#lift)"><g clip-path="url(#j{i})">{waves(x + a - 6, y + t - 6, b - a + 12, d - t + 12, pal, ph, 1.2)}</g></g>')
    svg = f'<svg class="full" viewBox="0 0 210 297"><defs>{SHADOW_DEF}</defs>{"".join(g)}</svg>'
    a, b = split_title(T["title"])
    css = f"""
.cv{{background:#fff}} .full{{position:absolute;inset:0;width:210mm;height:297mm}}
.sc{{position:absolute;left:20mm;top:18mm;font:400 11pt 'Bebas Neue';letter-spacing:.28em;color:#1F2A55}}
.tl{{position:absolute;right:20mm;top:16mm;text-align:right;font:300 11pt/1.5 'Noto Sans KR';color:#1F2A55}} .tl b{{font-weight:700}}
.ti{{position:absolute;left:20mm;right:20mm;top:232mm;font:400 {fit(T['title'], 46, 7)}pt/1.14 'Do Hyeon';color:#1F2A55;word-break:keep-all}}
.ti em{{font-style:normal;background:linear-gradient(transparent 52%,#FFD25A 52%);padding:0 1.5mm}}
.by{{position:absolute;left:20mm;bottom:15mm;font:500 9pt 'Noto Sans KR';color:#1F2A55}}
.lg{{position:absolute;right:20mm;bottom:13mm;width:19mm}}"""
    body = f"""{svg}<div class="sc">{SERIES}</div><div class="tl">{e(T['school'])}<br><b>{e(T['subject'])}</b> 핵심 개념서</div>
<div class="ti">{e(a or b)} {f'<em>{e(b)}</em>' if a else ''}</div><div class="by">{TEACHER} · {SLOGAN}</div><img class="lg" src="{LOGO}">"""
    return css, body


# ------------------------------------------------------------------ 2. 망점 과목  (거대 글자 + 망점 + 스위스 정보줄)
def h2(T):
    s = subj2(T["subject"])
    dots = []
    for j in range(0, 96):
        y = 44 + j * 2.5
        r = .55 + .8 * (j / 95) ** 1.2
        for i in range(0, 86):
            x = 2 + i * 2.5 + (j % 2) * 1.25
            dots.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}"/>')
    svg = f"""<svg class="full" viewBox="0 0 210 297"><defs>
<linearGradient id="hg" x1="0" y1="44" x2="0" y2="284" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#FFB547"/>
<stop offset=".35" stop-color="#FF6A3D"/><stop offset=".65" stop-color="#E8336B"/><stop offset="1" stop-color="#6A3CF0"/></linearGradient>
<clipPath id="sj"><text x="105" y="160" text-anchor="middle" font-family="Black Han Sans" font-size="140">{e(s[0])}</text>
<text x="105" y="278" text-anchor="middle" font-family="Black Han Sans" font-size="140">{e(s[1])}</text></clipPath></defs>
<g clip-path="url(#sj)" fill="url(#hg)">{"".join(dots)}</g></svg>"""
    css = f"""
.cv{{background:#fff}} .full{{position:absolute;inset:0;width:210mm;height:297mm}}
.r{{position:absolute;left:14mm;right:14mm;border-top:.35mm solid #1D1B2B}}
.c{{position:absolute;top:17mm;font:500 8pt/1.55 'Noto Sans KR';color:#1D1B2B}} .c b{{display:block;font:700 7pt 'Space Grotesk';letter-spacing:.14em}}
.tag{{position:absolute;left:14mm;top:178mm;max-width:150mm;background:#fff;padding:4mm 7mm;border:.5mm solid #1D1B2B;
 font:400 {fit(T['title'], 26, 8)}pt/1.22 'Black Han Sans';color:#1D1B2B;word-break:keep-all;box-shadow:2.4mm 2.4mm 0 #1D1B2B}}
.lg{{position:absolute;right:14mm;bottom:12mm;width:19mm;background:#fff;padding:1.5mm}}"""
    cols = [("SERIES", SERIES), ("SCHOOL", e(T["school"])), ("SUBJECT", e(T["subject"])), ("BY", TEACHER)]
    body = svg + '<div class="r" style="top:13mm"></div><div class="r" style="top:33mm"></div>' + "".join(
        f'<div class="c" style="left:{14 + i * 45.5}mm"><b>{k}</b>{v}</div>' for i, (k, v) in enumerate(cols)) + \
        f'<div class="tag">{e(T["title"])}</div><img class="lg" src="{LOGO}">'
    return css, body


# ------------------------------------------------------------------ 3. 입체 글자  (그림자 + 거대 글자)
def h3(T):
    s = subj2(T["subject"])
    teal, deep, char = "#1E9BAA", "#0F5961", "#2E3540"
    ext = ",".join(f"{i*.32:.2f}mm {i*.32:.2f}mm 0 {c}" for i, c in
                   enumerate(["#1B8E9C"] * 4 + ["#178290"] * 4 + ["#137480"] * 4 + ["#0F6670"] * 4 + [deep] * 4, 1))
    cubes = []
    pos = [(150, 246, "ㄱ"), (161, 240, "ㅜ"), (172, 246, "ㄱ"), (156, 256, "ㅇ"), (167, 257, "ㅓ")]
    for x, y, ch in sorted(pos, key=lambda p: p[1]):
        cubes.append(cube(x, y, 7, ch))
    svg = f"""<svg class="full" viewBox="0 0 210 297"><defs>
<linearGradient id="fl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#EDF1F2"/><stop offset="1" stop-color="#fff"/></linearGradient>
{grads("c", ("#8FD9E0", "#4DB7C2"), ("#2A9DA9", "#16707A"), ("#1B828D", "#0F5961"))}</defs>
<polygon points="0,236 210,206 210,297 0,297" fill="url(#fl)"/>{"".join(cubes)}</svg>"""
    a, b = SERIES.split(" ", 1)[1].split(" ")
    css = f"""
.cv{{background:#fff}} .full{{position:absolute;inset:0;width:210mm;height:297mm}}
.hd{{position:absolute;right:18mm;top:20mm;text-align:right;width:174mm}}
.hd .sc{{font:500 12pt 'Noto Sans KR';color:{char}}} .hd .sc b{{color:{teal}}}
.hd .a{{font:400 50pt/0.92 'Archivo Black';color:{teal};margin-top:3mm}} .hd .k{{font:400 50pt/0.92 'Archivo Black';color:{char}}}
.hd .t{{font:400 {fit(T['title'], 36, 7)}pt/1.14 'Black Han Sans';color:#8C8F95;margin-top:4mm;word-break:keep-all}}
.big{{position:absolute;left:12mm;top:128mm;font:400 98mm/1 'Black Han Sans';color:#5CC3CD;letter-spacing:-.02em;text-shadow:{ext};white-space:nowrap}}
.sh{{position:absolute;left:12mm;top:128mm;font:400 98mm/1 'Black Han Sans';color:rgba(40,50,60,.3);filter:blur(2.2mm);white-space:nowrap;
 letter-spacing:-.02em;transform-origin:0 86%;transform:translate(9mm,0) skewX(-48deg) scaleY(.32)}}
.sj{{position:absolute;left:16mm;top:20mm;font:700 10pt 'Noto Sans KR';color:{teal};letter-spacing:.3em;writing-mode:vertical-rl}}
.by{{position:absolute;left:16mm;bottom:16mm;font:500 9pt 'Noto Sans KR';color:{char}}}
.lg{{position:absolute;right:18mm;bottom:14mm;width:19mm}}"""
    body = f"""{svg}<div class="sh">{e(s)}</div><div class="big">{e(s)}</div><div class="sj">{e(T['subject'])} · {SERIES}</div>
<div class="hd"><div class="sc"><b>■</b> {e(T['school'])}</div><div class="a">ALL {a}</div><div class="k">{b}</div><div class="t">{e(T['title'])}</div></div>
<div class="by">{TEACHER} 편저 · {SLOGAN}</div><img class="lg" src="{LOGO}">"""
    return css, body


# ------------------------------------------------------------------ 4. 물결 모노그램  (세리프 모노그램 + 물결 창)
def h4(T):
    pink, ink = "#E8508C", "#2B2B2E"
    a, b = split_title(T["title"])
    pal = ["#24306E", "#2D4FA6", "#2F86D6", "#3CC3C9", "#8ED9B5", "#F6E27A", "#F9B067", "#F27E7A", "#E8508C"]
    svg = f"""<svg class="mono" viewBox="0 0 160 150"><defs>{SHADOW_DEF}
<clipPath id="ca"><text x="80" y="122" text-anchor="middle" font-family="DM Serif Display" font-size="138">A</text></clipPath></defs>
<g filter="url(#lift)"><g clip-path="url(#ca)">{waves(20, 20, 120, 104, pal, .8, .9)}</g></g>
<path d="M8,34 C40,12 100,6 156,22 C150,24 146,22 140,20 C100,12 52,16 8,34 Z" fill="{ink}"/><circle cx="8" cy="34" r="1.6" fill="{ink}"/>
<text x="104" y="132" text-anchor="middle" font-family="DM Serif Display" font-size="124" fill="none" stroke="{ink}" stroke-width="1.3">K</text>
<path d="M30,130 L150,130" stroke="{ink}" stroke-width=".5"/></svg>"""
    css = f"""
.cv{{background:#fff}}
.tt{{position:absolute;left:18mm;top:20mm;width:140mm;word-break:keep-all}}
.t1{{font:400 {fit(a or b, 34, 4)}pt/1.1 'Black Han Sans';color:{ink}}}
.t2{{font:700 {fit(b, 22, 4)}pt/1.2 'Noto Sans KR';color:{pink};margin-top:1mm}}
.nm{{position:absolute;right:18mm;top:22mm;text-align:right;font:500 10pt/1.6 'Noto Sans KR';color:{ink}}} .nm b{{color:{pink}}}
.mono{{position:absolute;left:25mm;top:70mm;width:160mm}}
.cap{{position:absolute;left:0;right:0;top:226mm;text-align:center;font:700 10pt 'Space Grotesk';color:{ink};letter-spacing:.32em}}
.sl{{position:absolute;left:0;right:0;top:234mm;text-align:center;font:400 9pt 'Gowun Batang';color:#77777C}}
.sj{{position:absolute;left:18mm;bottom:17mm;font:700 13pt 'Noto Sans KR';color:{ink}}}
.lg{{position:absolute;right:18mm;bottom:14mm;width:19mm}}"""
    body = f"""<div class="tt"><div class="t1">{e(a or b)}</div><div class="t2">{e(b) if a else ''}</div></div>
<div class="nm">{e(T['school'])}<br><b>{e(T['subject'])}</b></div>{svg}<div class="cap">{SERIES}　·　{TEACHER}</div>
<div class="sl">{SLOGAN}</div><div class="sj">{e(T['subject'])}</div><img class="lg" src="{LOGO}">"""
    return css, body


# ------------------------------------------------------------------ 5. 반복 위 그라데이션  (반복 타이포 + 거대 글자)
def h5(T):
    s = subj2(T["subject"])
    rows = "".join(f'<div class="row" style="margin-left:{-((i * 41) % 95)}mm">' + (e(T["title"]) + "　") * 7 + "</div>" for i in range(13))
    css = f"""
.cv{{background:#fff}}
.pat{{position:absolute;left:0;top:6mm;width:210mm;overflow:hidden}}
.row{{font:400 16mm/1.2 'Black Han Sans';white-space:nowrap;color:transparent;-webkit-text-stroke:.2mm #D3D6DE}}
.big{{position:absolute;left:0;right:0;top:14mm;text-align:center;font:400 150mm/1.15 'Black Han Sans';letter-spacing:-.04em;
 background:linear-gradient(165deg,#FFB547 0%,#FF6A3D 30%,#E8336B 60%,#7A3CF0 100%);-webkit-background-clip:text;color:transparent}}
.tag{{position:absolute;left:50%;top:186mm;transform:translateX(-50%);max-width:170mm;text-align:center;background:#fff;padding:4mm 8mm;
 border:.5mm solid #1D1B2B;font:400 {fit(T['title'], 26, 8)}pt/1.22 'Black Han Sans';color:#1D1B2B;word-break:keep-all;
 box-shadow:2.4mm 2.4mm 0 #1D1B2B;white-space:nowrap}}
.box{{position:absolute;left:16mm;right:16mm;bottom:12mm;height:34mm;background:#fff;border-top:.6mm solid #1D1B2B;display:flex;
 justify-content:space-between;padding-top:5mm}}
.box .l{{font:500 9pt/1.7 'Noto Sans KR';color:#1D1B2B}} .box .l b{{display:block;font:900 15pt/1.3 'Noto Sans KR'}}
.box .l span{{color:#E8336B;font-weight:700}} .box img{{width:19mm;align-self:flex-start}}"""
    body = f"""<div class="pat">{rows}</div><div class="big">{e(s[0])}</div><div class="tag">{e(T['title'])}</div>
<div class="box"><div class="l"><b>{e(T['school'])}</b><span>{e(T['subject'])}</span> · {TEACHER} · {SERIES}</div><img src="{LOGO}"></div>"""
    return css, body


# ------------------------------------------------------------------ 6. 도형 국어  (도형 조각 + 스위스 그리드)
def h6(T):
    C = dict(teal="#21B3AE", mint="#9FDCD3", coral="#F2705F", peach="#F8B793", pink="#F187B6", sky="#6CC3EC",
             lime="#A9CF45", violet="#7C86CC", mustard="#F3B640")
    def sh(tag, fill, op=.88, **a):
        attrs = " ".join(f'{k.replace("_", "-")}="{v}"' for k, v in a.items())
        return f'<{tag} {attrs} fill="{C[fill]}" fill-opacity="{op}" style="mix-blend-mode:multiply"/>'
    y0 = 82
    g = [  # 국
        sh("rect", "teal", x=14, y=y0, width=86, height=18), sh("rect", "mint", x=82, y=y0, width=18, height=52),
        sh("rect", "coral", x=14, y=y0 + 62, width=86, height=16), sh("rect", "peach", x=48, y=y0 + 78, width=18, height=26),
        sh("rect", "sky", x=14, y=y0 + 112, width=86, height=18), sh("rect", "violet", .85, x=82, y=y0 + 112, width=18, height=50),
        # 어
        sh("circle", "pink", .85, cx=137, cy=y0 + 82, r=29), sh("circle", "mustard", .55, cx=137, cy=y0 + 82, r=13),
        sh("rect", "lime", x=176, y=y0, width=20, height=162), sh("rect", "teal", .8, x=164, y=y0 + 72, width=32, height=16),
        # accents
        sh("polygon", "mustard", .8, points=f"105,{y0} 150,{y0} 105,{y0 + 45}"), sh("circle", "sky", .7, cx=59.5, cy=y0 + 150, r=12)]
    svg = f'<svg class="full" viewBox="0 0 210 297">{"".join(g)}</svg>'
    grid = "".join(f'<div class="g" style="left:{14 + i * 45.5}mm"></div>' for i in range(5))
    cols = [("SERIES", SERIES), ("SCHOOL", e(T["school"])), ("SUBJECT", e(T["subject"])), ("BY", TEACHER)]
    css = f"""
.cv{{background:#fff}} .full{{position:absolute;inset:0;width:210mm;height:297mm}}
.g{{position:absolute;top:0;bottom:0;border-left:.2mm solid #E3E3E3}}
.r{{position:absolute;left:14mm;right:14mm;border-top:.35mm solid #222}}
.c{{position:absolute;top:17mm;font:500 8pt/1.55 'Noto Sans KR';color:#222}} .c b{{display:block;font:700 7pt 'Space Grotesk';letter-spacing:.14em}}
.ti{{position:absolute;left:14mm;right:14mm;top:42mm;font:400 {fit(T["title"], 34, 12)}pt/1.15 'Do Hyeon';color:#222;word-break:keep-all}}
.ti em{{font-style:normal;color:#F2705F}}
.sc{{position:absolute;left:14mm;top:258mm;font:300 16pt 'Noto Sans KR';color:#222;letter-spacing:.5em}}
.sl{{position:absolute;left:14mm;top:269mm;font:500 8.5pt 'Noto Sans KR';color:#777}}
.lg{{position:absolute;right:14mm;bottom:14mm;width:19mm}}"""
    a, b = split_title(T["title"])
    body = svg + grid + '<div class="r" style="top:13mm"></div><div class="r" style="top:33mm"></div>' + "".join(
        f'<div class="c" style="left:{14 + i * 45.5}mm"><b>{k}</b>{v}</div>' for i, (k, v) in enumerate(cols)) + \
        f'<div class="ti">{e(a or b)} {f"<em>{e(b)}</em>" if a else ""}</div><div class="sc">{e(T["school"])}</div>' \
        f'<div class="sl">{SLOGAN}</div><img class="lg" src="{LOGO}">'
    return css, body


# ------------------------------------------------------------------ 7. 물결 해와 세로쓰기  (망점 해 + 물결 창)
def h7(T):
    red, ink = "#D2402F", "#1F1F1F"
    cx, cy, R0 = 92, 104, 60
    lines = "".join(f'<line x1="14" x2="196" y1="{172 + k * k * .55 + k * 2:.1f}" y2="{172 + k * k * .55 + k * 2:.1f}" '
                    f'stroke="{ink}" stroke-width="{.25 + k * .05:.2f}"/>' for k in range(12))
    svg = f"""<svg class="full" viewBox="0 0 210 297"><defs>{SHADOW_DEF}<clipPath id="sun"><circle cx="{cx}" cy="{cy}" r="{R0}"/></clipPath></defs>
<g filter="url(#lift)"><g clip-path="url(#sun)">{waves(cx - R0, cy - R0, 2 * R0, 2 * R0, SUNSET, .4, 1.1)}</g></g>
<rect x="0" y="166" width="210" height="70" fill="#fff"/>{lines}</svg>"""
    css = f"""
.cv{{background:#fff}} .full{{position:absolute;inset:0;width:210mm;height:297mm}}
.vt{{position:absolute;right:22mm;top:24mm;writing-mode:vertical-rl;font:400 {fit(T['title'], 40, 6)}pt/1.25 'Song Myung';color:{ink};letter-spacing:.08em;max-height:136mm}}
.vs{{position:absolute;left:18mm;top:26mm;font:400 11pt 'Nanum Myeongjo';color:{ink};letter-spacing:.3em}}
.seal{{position:absolute;right:22mm;top:146mm;width:15mm;height:15mm;background:{red};color:#fff;font:400 12pt/1 'Song Myung';
 display:flex;align-items:center;justify-content:center;writing-mode:vertical-rl;letter-spacing:.1em}}
.ft{{position:absolute;left:18mm;right:18mm;bottom:16mm;display:flex;justify-content:space-between;align-items:flex-end;font:400 9pt/1.7 'Nanum Myeongjo';color:{ink}}}
.ft img{{width:18mm}} .sr{{position:absolute;left:18mm;top:20mm;font:400 8pt 'Nanum Myeongjo';letter-spacing:.4em;color:{ink}}}"""
    body = f"""{svg}<div class="sr">{SERIES}</div><div class="vt">{e(T['title'])}</div><div class="vs">{e(T['school'])}</div>
<div class="seal">{e(T['subject'][:2])}</div><div class="ft"><span>{SLOGAN}<br>{TEACHER} 엮음</span><img src="{LOGO}"></div>"""
    return css, body


# ------------------------------------------------------------------ 8. 자모 계단과 리본  (그림자 큐브 + 연보라 리본)
# title fonts for design 8: (light family, light weight, bold family, bold weight, body family)
H8_FONTS = {
    "noto": ("Noto Sans KR", 200, "Noto Sans KR", 700, "Noto Sans KR"),
    "round": ("나눔스퀘어라운드", 300, "나눔스퀘어라운드", 800, "나눔스퀘어라운드"),
    "plex": ("IBM Plex Sans KR", 200, "IBM Plex Sans KR", 700, "IBM Plex Sans KR"),
    "gowun": ("Gowun Dodum", 400, "Jua", 400, "Gowun Dodum"),
    "hahmlet": ("Hahmlet", 300, "Hahmlet", 700, "Noto Sans KR"),
    "sunflower": ("Sunflower", 300, "Sunflower", 700, "Sunflower"),
}
H8_LINKS = ["@kfonts/nanum-square-round/index.css", "@fontsource/ibm-plex-sans-kr/200.css", "@fontsource/ibm-plex-sans-kr/700.css",
            "@fontsource/jua/400.css", "@fontsource/sunflower/300.css", "@fontsource/sunflower/700.css"]


# design-8 colour sets: main, deep, label, label ink, floor, cube top / left / right gradients
H8_PALS = {
    "lav": ("#A795D6", "#5E4E9E", "#F3E27A", "#4A3F73", "#F2EFF9", ("#E4DDF6", "#C7BBEB"), ("#A795D6", "#7E6BB8"), ("#8B79C6", "#5E4E9E")),
    "mint": ("#6CC3B0", "#2C7A72", "#FFE08A", "#2C5F59", "#EAF6F3", ("#DDF3EE", "#B5E3D8"), ("#6CC3B0", "#45A595"), ("#52AE9D", "#2C7A72")),
    "leaf": ("#8DB548", "#4A7420", "#F4E67E", "#3E5E17", "#F2F7E8", ("#EEF5DC", "#D3E6AA"), ("#94BB4E", "#72A032"), ("#79AC38", "#4A7420")),
    "sky": ("#7EB6E8", "#2F5F95", "#FFE08A", "#2B4A72", "#EEF5FC", ("#E1EEFB", "#BCD8F3"), ("#7EB6E8", "#5A99D6"), ("#6AA6DE", "#2F5F95")),
    "peach": ("#F2A07B", "#B0583A", "#FFE6A3", "#7A3A24", "#FCF1EB", ("#FDE7DB", "#F9CFB8"), ("#F2A07B", "#DE8460"), ("#E28C68", "#B0583A")),
}


def homework_desk(main, deep, label):
    """Open planner with a checklist and a pencil, lying on the floor (right of the staircase)."""
    O, a, b, t = (145, 205), 42, 34, 4
    M = lambda p, q, z=0: (O[0] + .87 * p - .87 * q, O[1] + .5 * p + .5 * q - z)
    pts = lambda *c: " ".join(f"{x:.2f},{y:.2f}" for x, y in c)
    g = [f'<polygon points="{pts(M(0, b), M(a, b), M(a, b, -t), M(0, b, -t))}" fill="{deep}" opacity=".85"/>',
         f'<polygon points="{pts(M(a, 0), M(a, b), M(a, b, -t), M(a, 0, -t))}" fill="{main}"/>',
         f'<polygon points="{pts(M(0, 0), M(a, 0), M(a, b), M(0, b))}" fill="#fff" stroke="{main}" stroke-width=".35"/>',
         f'<line x1="{M(a / 2, 0)[0]:.2f}" y1="{M(a / 2, 0)[1]:.2f}" x2="{M(a / 2, b)[0]:.2f}" y2="{M(a / 2, b)[1]:.2f}" stroke="{main}" stroke-width=".5"/>']
    for r in range(4):  # right page: checkbox rows
        q = 5 + r * 7
        p0 = a / 2 + 3.5
        g.append(f'<polygon points="{pts(M(p0, q), M(p0 + 3.8, q), M(p0 + 3.8, q + 3.8), M(p0, q + 3.8))}" fill="#fff" stroke="{deep}" stroke-width=".4"/>')
        x1, y1 = M(p0 + 6, q + 1.9); x2, y2 = M(a - 3, q + 1.9)
        g.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="#C9C3D6" stroke-width=".45" stroke-linecap="round"/>')
        if r < 3:
            cx, cy = M(p0 + 1.9, q + 1.9)
            g.append(f'<polyline points="{cx - 1.6:.2f},{cy - .4:.2f} {cx - .4:.2f},{cy + .9:.2f} {cx + 2.2:.2f},{cy - 2.4:.2f}" fill="none" '
                     f'stroke="{deep}" stroke-width=".75" stroke-linecap="round" stroke-linejoin="round"/>')
    for r in range(7):  # left page: writing lines
        q = 4.5 + r * 4.2
        x1, y1 = M(3, q); x2, y2 = M(a / 2 - 3 - (r % 3) * 2.5, q)
        g.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="#C9C3D6" stroke-width=".45" stroke-linecap="round"/>')
    # pencil lying across the left page
    z = 1.6
    g.append(f'<polygon points="{pts(M(7, 9, z), M(10.5, 9, z), M(10.5, 33, z), M(7, 33, z))}" fill="{label}"/>'
             f'<polygon points="{pts(M(7, 33, z), M(10.5, 33, z), M(8.75, 37.5, z))}" fill="#F3D9B8"/>'
             f'<polygon points="{pts(M(8.25, 36.2, z), M(9.25, 36.2, z), M(8.75, 37.5, z))}" fill="#444"/>'
             f'<polygon points="{pts(M(7, 6, z), M(10.5, 6, z), M(10.5, 9, z), M(7, 9, z))}" fill="{main}"/>')
    shadow = f'<polygon points="{pts(M(0, b), M(a, b), M(a + 6, b + 10), M(6, b + 10))}" fill="{deep}" opacity=".12" filter="url(#bl)"/>'
    return shadow + "".join(g)


def h8(T, kind=None, pal=None):
    kind = kind or os.environ.get("COVER_KIND", "book")
    lav, deep, yel, yel_ink, floor, ctop, cleft, cright = H8_PALS[pal or os.environ.get("COVER_PAL", "lav")]
    lf, lw, bf, bw, body_f = H8_FONTS[os.environ.get("COVER_TF", "round")]
    BADGES = {  # 과목 배지 모양
        "pill": f"background:#EEE9FA;color:{deep};font:800 14pt/1 '{body_f}';padding:2.6mm 5.5mm;border-radius:10mm",
        "outline": f"border:.45mm solid {lav};color:{deep};font:800 14pt/1 '{body_f}';padding:2.4mm 5.5mm;border-radius:10mm",
        "solid": f"background:{deep};color:#fff;font:800 14pt/1 '{body_f}';padding:2.6mm 5.5mm;border-radius:10mm",
        "yellow": f"background:{yel};color:{deep};font:800 14pt/1 '{body_f}';padding:2.6mm 5.5mm;border-radius:10mm",
    }
    s, x0, y0 = 14, 34, 238
    letters = list("ㄱㅜㄱㅇㅓ" if kind == "book" else "ㄱㅘㅈㅔ")
    n = len(letters)
    cols = []
    for k in range(len(letters) - 1, -1, -1):
        bx, by = x0 + .87 * s * k, y0 - .5 * s * k
        for j in range(k + 1):
            cols.append(cube(bx, by - s * j, s, letters[k] if j == k else "", ("ct", "cl", "cr")))
    tx, ty = x0 + .87 * s * (n - 1) + .87 * s, y0 - .5 * s * (n - 1) - s * (n - 1) - 2
    end_mark = (f'<path transform="translate({tx + 60},{ty - 54}) rotate(-28)" d="M0,0 L14,4 L0,8 L3,4 Z" fill="{lav}"/>' if kind == "book" else
                f'<circle cx="{tx + 66}" cy="{ty - 58}" r="9" fill="{lav}"/><polyline points="{tx + 61.5},{ty - 58} {tx + 65},{ty - 54.5} {tx + 71},{ty - 62}" '
                f'fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>')
    trail = " ".join(f"{tx + i * 7:.1f},{ty - i * 6 - 2.2 * sin(i * .9) * i:.1f}" for i in range(9))
    svg = f"""<svg class="full" viewBox="0 0 210 297"><defs>
<linearGradient id="fl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{floor}"/><stop offset="1" stop-color="#fff"/></linearGradient>
{grads("c", ctop, cleft, cright)}<filter id="bl"><feGaussianBlur stdDeviation="2"/></filter></defs>
<polygon points="0,232 186,204 186,297 0,297" fill="url(#fl)"/>
<polygon points="{x0},{y0 + s} {x0 - 40},{y0 + s + 22} {x0 + 30},{y0 + s + 36} {x0 + .87 * s * n + .87 * s},{y0 + s - .5 * s * (n - 1)}" fill="{deep}" opacity=".18" filter="url(#bl)"/>
{"".join(cols)}{homework_desk(lav, deep, yel) if kind == "hw" else ""}<polyline points="{trail}" fill="none" stroke="{deep}" stroke-width=".55" stroke-dasharray="1.2 2" stroke-linecap="round"/>
{end_mark}</svg>"""
    ONE = os.environ.get("COVER_ONELINE") == "1"  # 1이면 제목을 한 줄로 ("1월 과제장")
    a, b = split_title(T["title"]) if "|" not in T["title"] else [x.strip() for x in T["title"].split("|", 1)]  # "|" = 줄 나눌 자리
    ex = os.environ.get("COVER_EXTRA", "")  # e.g. "1권|2017년 3월 ~ 2019년 6월"
    extra = ""
    if ex:
        head, _, rest = ex.partition("|")
        extra = f'<div><div class="ex"><b>{e(head)}</b>{e(rest)}</div></div>' if rest else f'<div><div class="ex">{e(head)}</div></div>'
    css = f"""
.cv{{background:#fff}} .full{{position:absolute;inset:0;width:210mm;height:297mm}}
.strip{{position:absolute;right:14mm;top:0;bottom:0;width:10mm;background:{lav}}}
.vt{{position:absolute;right:14mm;width:10mm;top:112mm;writing-mode:vertical-rl;text-orientation:upright;font:700 8pt/10mm '{body_f}';color:#fff;letter-spacing:.08em}}
.vt b{{background:{yel};color:{yel_ink};padding:1.2mm .6mm;font-weight:700}}
.vt span{{letter-spacing:.32em;margin-top:8mm;display:inline-block}}
.cap{{position:absolute;left:20mm;top:22mm;font:700 9pt '{body_f}';color:{deep}}} .cap span{{font-weight:300}}
.tb{{position:absolute;left:20mm;top:32mm;width:160mm;font:{lw} {fit(a + ' ' + b if ONE else max(a, b, key=len), 54, 7)}pt/1.14 '{lf}';color:{deep};letter-spacing:-.02em;word-break:keep-all}}
.tb div+div{{padding-left:22mm}} .tb b{{font:{bw} 1em '{bf}';color:{lav}}}
.badge{{display:inline-block;vertical-align:middle;margin-left:5mm;letter-spacing:.02em;white-space:nowrap;{BADGES[os.environ.get('COVER_BADGE', 'solid')]}}}
.sub{{margin:5mm 0 0 22mm;font:400 14pt '{body_f}';color:{deep};letter-spacing:.06em}}
.ex{{margin:4mm 0 0 22mm;display:inline-flex;align-items:center;gap:3mm;font:400 12pt '{body_f}';color:{deep};letter-spacing:.02em}}
.ex b{{background:{deep};color:#fff;font:800 12pt/1 '{body_f}';padding:1.8mm 4mm;border-radius:10mm;letter-spacing:.04em}}
.bt{{position:absolute;left:20mm;bottom:15mm;display:flex;align-items:center;gap:8mm;font:700 8.5pt '{body_f}';color:{deep}}}
.bt img{{width:16mm}}"""
    body = "".join(f'<link rel="stylesheet" href="file://{NM}/{u}">' for u in H8_LINKS) + f"""{svg}<div class="strip"></div><div class="vt"><b>{e(T['school']).replace(' ', '<i style="display:inline-block;height:1.2mm"></i>')}</b><span>{SLOGAN}</span></div>
<div class="cap">{SERIES}<span>　{e(T['subject'])}, 생각의 힘을 키우다</span></div>
<div class="tb">{f'<div>{e(a)} <b>{e(b)}</b></div>' if (a and ONE) else (f"<div>{f'<b>{e(b)}</b>' if not a else e(a)}</div>" + (f'<div><b>{e(b)}</b></div>' if a else ''))}<div class="sub">{e(T['school'])}</div>{extra}</div>
<div class="bt"><img src="{LOGO}"><span>{TEACHER} 지음</span></div>"""
    return css, body


DESIGNS = [(1, "물결 자모", h1), (2, "망점 과목", h2), (3, "입체 글자", h3), (4, "물결 모노그램", h4), (5, "반복 위 그라데이션", h5),
           (6, "도형 국어", h6), (7, "물결 해와 세로쓰기", h7), (8, "자모 계단과 리본", h8),
           (9, "과제장 보라", lambda T: h8(T, "hw", "lav")), (10, "과제장 민트", lambda T: h8(T, "hw", "mint")),
           (11, "과제장 살구", lambda T: h8(T, "hw", "peach")), (12, "과제장 하늘", lambda T: h8(T, "hw", "sky"))]


def main():
    title, school, subject = sys.argv[1:4]
    out = sys.argv[4] if len(sys.argv) > 4 else os.path.join(R, "covers", "_시안", "v4")
    pick = {int(x) for x in sys.argv[5].split(",")} if len(sys.argv) > 5 else None
    os.makedirs(out, exist_ok=True)
    T = dict(title=title, school=school, subject=subject)
    jobs = []
    for n, name, fn in DESIGNS:
        if pick and n not in pick:
            continue
        src = os.path.join(out, f".v4_{n}.html")
        open(src, "w", encoding="utf-8").write(page(*fn(T)))
        jobs.append([src, os.path.join(out, f"{n:02d} {name}.pdf")])
    js = """const { chromium } = require('playwright-core');
(async () => { const b = await chromium.launch({executablePath:'/opt/pw-browsers/chromium', args:['--allow-file-access-from-files']});
 const p = await b.newPage(); for (const [s, o] of JSON.parse(process.argv[1])) {
 await p.goto('file://' + s); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(250);
 await p.pdf({path: o, format:'A4', printBackground:true, preferCSSPageSize:true}); } await b.close(); })();"""
    subprocess.run(["node", "-e", js, json.dumps(jobs)], check=True, env=dict(os.environ, NODE_PATH=NM if NM.endswith("node_modules") else NM + "/node_modules"))
    for s, o in jobs:
        os.remove(s)
        print("wrote", o)


if __name__ == "__main__":
    main()
