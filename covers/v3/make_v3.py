"""Ten cover directions on a white page → one PDF per design + a contact sheet.
Usage: python3 covers/v3/make_v3.py "<제목>" "<학교 학년>" "<과목>" [out_dir] [designs, e.g. 1,4,7]
Each design is a function returning (css, body); shared fonts/logo/texts come from T."""
import glob, html, json, os, subprocess, sys
from math import cos, sin, pi, hypot

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NM = os.environ.get("COVER_NM") or next(iter(sorted(glob.glob("/tmp/claude-0/*/*/scratchpad/node_modules/@fontsource"),
                                                    key=os.path.getmtime, reverse=True)), "/@fontsource").rsplit("/@fontsource", 1)[0]
LOGO = f"file://{R}/brand/logo_navy.png"
FONTS = {"black-han-sans": [400], "do-hyeon": [400], "nanum-myeongjo": [400, 800], "noto-serif-kr": [300, 700, 900],
         "noto-sans-kr": [100, 200, 300, 500, 700, 900], "gothic-a1": [300, 800], "song-myung": [400], "hahmlet": [300, 700],
         "anton": [400], "bebas-neue": [400], "dm-serif-display": [400], "archivo-black": [400], "space-grotesk": [400, 700],
         "gowun-dodum": [400], "gowun-batang": [400, 700]}
SLOGAN = "특별한 학생을 위한 특별한 교육"
TEACHER = "이재규T"
SERIES = "ALL AROUND KOREAN"
e = html.escape


def split_title(t):
    """'흥보전 교재' → ('흥보전', '교재'); single word → (t, '')."""
    w = t.split()
    return (" ".join(w[:-1]), w[-1]) if len(w) > 1 else (t, "")


def fit(t, base, n):
    """Font size that keeps a title of len(t) characters near the size a title of n characters gets at base."""
    return round(base * max(0.58, min(1, n / max(len(t), 1)) ** 0.5), 1)


def first_syllable(t):
    for ch in t:
        if "가" <= ch <= "힣":
            return ch
    return "국"


def jamo(ch):
    """Hangul syllable → (initial, medial, final) compatibility jamo."""
    L = "ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ"
    V = "ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ"
    F = ["", "ㄱ", "ㄲ", "ㄳ", "ㄴ", "ㄵ", "ㄶ", "ㄷ", "ㄹ", "ㄺ", "ㄻ", "ㄼ", "ㄽ", "ㄾ", "ㄿ", "ㅀ", "ㅁ", "ㅂ", "ㅄ", "ㅅ",
         "ㅆ", "ㅇ", "ㅈ", "ㅊ", "ㅋ", "ㅌ", "ㅍ", "ㅎ"]
    c = ord(ch) - 0xAC00
    return L[c // 588], V[(c % 588) // 28], F[c % 28]


# ------------------------------------------------------------------ 1. 그림자
def d1(T):
    teal, char, grey = "#1E9BAA", "#2E3540", "#8C8F95"
    cubes = []
    def cube(x, y, s, ch):
        top = f"{x},{y} {x+s*.87},{y-s*.5} {x+s*1.74},{y} {x+s*.87},{y+s*.5}"
        lf = f"{x},{y} {x+s*.87},{y+s*.5} {x+s*.87},{y+s*1.5} {x},{y+s}"
        rt = f"{x+s*.87},{y+s*.5} {x+s*1.74},{y} {x+s*1.74},{y+s} {x+s*.87},{y+s*1.5}"
        return (f'<polygon points="{top}" fill="url(#ct)"/><polygon points="{lf}" fill="url(#cl)"/>'
                f'<polygon points="{rt}" fill="url(#cr)"/>'
                f'<text x="{x+s*.43}" y="{y+s*.95}" font-size="{s*.62}" fill="#fff" font-family="Black Han Sans" '
                f'text-anchor="middle" transform="skewY(30) translate(0,{-(x+s*.43)*0.577:.2f})">{ch}</text>')
    pos = [(30, 252, "ㄱ"), (41, 246, "ㄴ"), (52, 252, "ㄷ"), (24, 262, "ㄹ"), (36, 258, "ㅁ"), (47, 263, "ㅂ"),
           (58, 260, "ㅅ"), (32, 271, "ㅇ"), (44, 272, "ㅈ")]
    for x, y, ch in sorted(pos, key=lambda p: p[1]):
        cubes.append(cube(x, y, 7.2, ch))
    svg = f"""<svg class="full" viewBox="0 0 210 297">
<defs>
 <linearGradient id="fl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#EEF0F2"/><stop offset="1" stop-color="#fff"/></linearGradient>
 <linearGradient id="sh" x1="0.2" y1="1" x2="0.7" y2="0"><stop offset="0" stop-color="#4A5058" stop-opacity=".75"/><stop offset="1" stop-color="#8E949A" stop-opacity=".38"/></linearGradient>
 <linearGradient id="ct" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8FD9E0"/><stop offset="1" stop-color="#4DB7C2"/></linearGradient>
 <linearGradient id="cl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2A9DA9"/><stop offset="1" stop-color="#16707A"/></linearGradient>
 <linearGradient id="cr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1B828D"/><stop offset="1" stop-color="#0F5961"/></linearGradient>
 <filter id="bl"><feGaussianBlur stdDeviation="1.6"/></filter>
</defs>
<polygon points="0,232 210,196 210,297 0,297" fill="url(#fl)"/>
<g filter="url(#bl)" fill="url(#sh)">
 <path d="M30,262 L66,256 L114,214 L96,212 Z"/>
 <g transform="translate(0,20)">
 <path d="M105,198 L58,178 C52,150 54,118 56,98 C74,104 92,112 105,124 Z"/>
 <path d="M105,198 L152,178 C158,150 156,118 154,98 C136,104 118,112 105,124 Z"/>
 <path d="M105,124 C96,104 80,86 62,78 C80,80 96,92 105,112 C114,92 130,80 148,78 C130,86 114,104 105,124 Z" opacity=".8"/>
 </g>
</g>
{''.join(cubes)}
</svg>"""
    css = f"""
.cv{{background:#fff}} .full{{position:absolute;inset:0;width:210mm;height:297mm}}
.hd{{position:absolute;right:20mm;top:22mm;text-align:right;width:170mm}}
.hd .sc{{font:500 13pt 'Noto Sans KR';color:{char};letter-spacing:.02em}}
.hd .sc b{{color:{teal};font-weight:700}}
.hd .a{{font:400 62pt/0.92 'Archivo Black';color:{teal};letter-spacing:-.01em;margin-top:3mm}}
.hd .k{{font:400 62pt/0.92 'Archivo Black';color:{char};letter-spacing:-.01em}}
.hd .t{{font:400 40pt/1.12 'Black Han Sans';color:{grey};margin-top:3mm;word-break:keep-all}}
.vl{{position:absolute;right:20mm;top:132mm;bottom:52mm;border-left:.3mm solid #C9CCD0}}
.by{{position:absolute;right:24mm;bottom:56mm;font:500 9pt 'Noto Sans KR';color:{char}}}
.lg{{position:absolute;right:18mm;bottom:15mm;width:20mm}}
.sj{{position:absolute;left:18mm;top:22mm;font:700 11pt 'Noto Sans KR';color:{teal};letter-spacing:.3em;writing-mode:vertical-rl}}"""
    a, b = SERIES.split(" ", 1)[1].split(" ")
    body = f"""{svg}<div class="sj">{e(T['subject'])} · {SERIES}</div>
<div class="hd"><div class="sc"><b>■</b> {e(T['school'])}</div><div class="a">ALL {a}</div><div class="k">{b}</div>
<div class="t">{e(T['title'])}</div></div><div class="vl"></div><div class="by">{TEACHER} 편저</div><img class="lg" src="{LOGO}">"""
    return css, body


# ------------------------------------------------------------------ 2. 거대 글자 그라데이션
def d2(T):
    s = T["subject"]
    css = f"""
.cv{{background:#fff}}
.big{{position:absolute;left:-6mm;top:4mm;width:222mm;text-align:center;font:400 168mm/0.86 'Black Han Sans';
 letter-spacing:-.04em;background:linear-gradient(170deg,#FFB547 0%,#FF6A3D 30%,#E8336B 58%,#7A3CF0 100%);
 -webkit-background-clip:text;color:transparent;transform:scaleY(1.14);transform-origin:top}}
.ol{{position:absolute;left:-30mm;top:120mm;font:400 62mm/1 'Anton';color:transparent;-webkit-text-stroke:.5mm #2E2A40;
 transform:rotate(-90deg);transform-origin:left top;letter-spacing:.02em;opacity:.9;white-space:nowrap;top:300mm}}
.tag{{position:absolute;left:50%;top:200mm;transform:translateX(-50%);background:#fff;padding:4.5mm 9mm;border:.5mm solid #1D1B2B;
 font:400 25pt/1.2 'Black Han Sans';color:#1D1B2B;white-space:nowrap;box-shadow:2.5mm 2.5mm 0 #1D1B2B}}
.top{{position:absolute;left:16mm;right:16mm;top:12mm;display:flex;justify-content:space-between;font:700 8pt 'Space Grotesk';color:#1D1B2B;letter-spacing:.2em}}
.bt{{position:absolute;left:16mm;right:16mm;bottom:14mm;display:flex;justify-content:space-between;align-items:flex-end}}
.bt div{{font:500 10pt/1.6 'Noto Sans KR';color:#1D1B2B}} .bt b{{font-weight:900}}
.bt img{{width:20mm}}"""
    body = f"""<div class="big">{e(s[:1])}<br>{e(s[1:2] or s[:1])}</div><div class="ol">KOREAN</div>
<div class="top"><span>{SERIES}</span><span>{e(T['school'])}</span></div>
<div class="tag">{e(T['title'])}</div>
<div class="bt"><div><b>{e(T['subject'])}</b> · {e(T['school'])}<br>{TEACHER}</div><img src="{LOGO}"></div>"""
    return css, body


# ------------------------------------------------------------------ 3. 물결 창
def d3(T):
    pal = ["#2E3192", "#3A57C8", "#2F86D6", "#2BB0D9", "#45C7C1", "#7FD6A6", "#C6E07A", "#F6E05E",
           "#F9B54C", "#F58A4B", "#EF5D60", "#D94C8A", "#9B4FC2"]
    def bands(x0, y0, w, h, n, phase, rev=False):
        out = []
        for i in range(n):
            c = pal[(i if not rev else n - 1 - i) % len(pal)]
            yb = y0 + h * (i + 1) / n
            pts = [f"M{x0-5},{y0+h+40}"]
            for k in range(0, 61):
                x = x0 - 5 + (w + 10) * k / 60
                y = yb - 9 + 5.5 * sin(k / 60 * 2 * pi * 1.3 + phase + i * .45) + 3 * sin(k / 60 * 2 * pi * 3.1 + i * .9)
                pts.append(f"L{x:.1f},{y:.1f}")
            pts.append(f"L{x0+w+5},{y0+h+40} Z")
            out.append(f'<path d="{" ".join(pts)}" fill="{c}" filter="url(#ds)"/>')
        return "".join(out)
    svg = f"""<svg class="full" viewBox="0 0 210 297"><defs>
<filter id="ds" x="-5%" y="-5%" width="110%" height="120%"><feDropShadow dx="0" dy="-.9" stdDeviation=".9" flood-color="#000" flood-opacity=".28"/></filter>
<clipPath id="g1"><path d="M28,58 L182,58 L182,196 C182,196 150,196 140,196 L140,98 L28,98 Z"/></clipPath>
<clipPath id="g2"><path d="M28,118 L118,118 C118,170 84,206 28,212 Z"/></clipPath></defs>
<g clip-path="url(#g1)"><rect x="20" y="50" width="170" height="160" fill="{pal[0]}"/>{bands(20, 40, 170, 170, 13, .2)}</g>
<g clip-path="url(#g2)"><rect x="20" y="110" width="110" height="110" fill="{pal[12]}"/>{bands(20, 104, 110, 116, 9, 2.1, True)}</g>
</svg>"""
    a, b = split_title(T["title"])
    css = """
.cv{background:#fff} .full{position:absolute;inset:0;width:210mm;height:297mm}
.tl{position:absolute;right:28mm;top:26mm;text-align:right;font:300 12pt/1.45 'Noto Sans KR';color:#1D2A55}
.ti{position:absolute;left:26mm;right:26mm;top:220mm;font:400 44pt/1.12 'Do Hyeon';color:#1D2A55;word-break:keep-all}
.ti em{font-style:normal;background:#F6E05E;padding:0 2.5mm;margin-left:2mm;color:#1D2A55}
.sc{position:absolute;left:26mm;top:26mm;font:400 11pt 'Bebas Neue';letter-spacing:.25em;color:#1D2A55}
.lg{position:absolute;right:26mm;bottom:16mm;width:20mm}
.by{position:absolute;left:26mm;bottom:18mm;font:500 9pt 'Noto Sans KR';color:#1D2A55}"""
    body = f"""{svg}<div class="sc">{SERIES}</div><div class="tl">{e(T['school'])}<br><b>{e(T['subject'])}</b> 핵심 개념서</div>
<div class="ti">{e(a or b)}{f'<em>{e(b)}</em>' if a else ''}</div><div class="by">{TEACHER} · {SLOGAN}</div><img class="lg" src="{LOGO}">"""
    return css, body


# ------------------------------------------------------------------ 4. 도형 조각
def d4(T):
    C = dict(teal="#21B3AE", mint="#9FDCD3", coral="#F2705F", peach="#F8B793", pink="#F187B6", sky="#6CC3EC",
             lime="#A9CF45", violet="#7C86CC", mustard="#F3B640")
    def sh(tag, fill, op=.85, **a):
        attrs = " ".join(f'{k.replace("_", "-")}="{v}"' for k, v in a.items())
        return f'<{tag} {attrs} fill="{C[fill]}" fill-opacity="{op}" style="mix-blend-mode:multiply"/>'
    g = []
    # A
    g += [sh("polygon", "lime", points="16,150 46,22 76,150"), sh("polygon", "mustard", .7, points="16,150 46,86 46,150"),
          sh("rect", "coral", .75, x=30, y=104, width=32, height=14)]
    g.append('<polygon points="38,150 46,122 54,150" fill="#fff"/>')
    # A (two halves)
    g += [sh("polygon", "sky", points="76,150 106,22 106,150"), sh("polygon", "violet", .8, points="106,22 136,150 106,150"),
          sh("circle", "pink", .6, cx=106, cy=58, r=22)]
    g.append('<polygon points="98,150 106,122 114,150" fill="#fff"/>')
    # K
    g += [sh("rect", "teal", x=138, y=22, width=20, height=128), sh("polygon", "mint", .9, points="158,84 180,22 198,22 170,92"),
          sh("polygon", "peach", .9, points="158,80 198,150 178,150 158,112"), sh("circle", "pink", .55, cx=186, cy=52, r=16)]
    # 국어 jamo strip
    y = 168
    g += [sh("rect", "teal", x=16, y=y, width=34, height=9), sh("rect", "teal", .9, x=41, y=y, width=9, height=24),
          sh("rect", "peach", x=56, y=y + 6, width=40, height=9), sh("rect", "peach", .9, x=71.5, y=y + 15, width=9, height=18),
          sh("rect", "sky", x=100, y=y, width=30, height=9), sh("rect", "sky", .9, x=121, y=y, width=9, height=33),
          sh("circle", "pink", .85, cx=152, cy=y + 16, r=16), sh("rect", "violet", x=183, y=y - 6, width=11, height=44),
          sh("rect", "violet", .9, x=170, y=y + 12, width=14, height=8)]
    svg = f'<svg class="full" viewBox="0 0 210 297">{"".join(g)}</svg>'
    css = """
.cv{background:#fff} .full{position:absolute;left:0;top:10mm;width:210mm;height:297mm}
.ds{position:absolute;right:16mm;top:226mm;text-align:right;font:500 9pt/1.6 'Noto Sans KR';color:#333}
.ti{position:absolute;left:16mm;top:240mm;font:400 26pt/1.15 'Do Hyeon';color:#F187B6;letter-spacing:.02em}
.sc{position:absolute;left:16mm;top:256mm;font:300 18pt 'Noto Sans KR';color:#333;letter-spacing:.55em}
.lg{position:absolute;right:16mm;bottom:14mm;width:19mm}"""
    body = f"""{svg}<div class="ds">{SERIES}<br>{e(T['subject'])} · {TEACHER}</div>
<div class="ti">{e(T['title'])}</div><div class="sc">{e(T['school'])}</div><img class="lg" src="{LOGO}">"""
    return css, body


# ------------------------------------------------------------------ 5. 연보라 리본
def d5(T):
    lav, yel = "#A795D6", "#F3E27A"
    a, b = split_title(T["title"])
    css = f"""
.cv{{background:#fff}}
.strip{{position:absolute;right:16mm;top:0;bottom:0;width:11mm;background:{lav}}}
.knot{{position:absolute;right:12.5mm;top:104mm;width:18mm}}
.vt{{position:absolute;right:18mm;top:132mm;writing-mode:vertical-rl;font:500 8pt/1.9 'Noto Sans KR';color:#fff;letter-spacing:.08em}}
.vt b{{background:{yel};color:#4A3F73;padding:1.2mm .6mm;font-weight:700}}
.cap{{position:absolute;left:22mm;top:22mm;font:700 9pt 'Noto Sans KR';color:#6B5BA8}} .cap span{{font-weight:300}}
.tb{{position:absolute;left:22mm;top:32mm;width:150mm;font:100 {fit(T['title'], 58, 6)}pt/1.12 'Noto Sans KR';color:{lav};letter-spacing:-.02em;word-break:keep-all}}
.tb div+div{{padding-left:24mm}}
.badge{{display:inline-block;vertical-align:middle;margin-left:4mm;width:12mm;height:12mm;border-radius:50%;background:{yel};
 font:700 7.5pt/12mm 'Noto Sans KR';text-align:center;color:#4A3F73;letter-spacing:0}}
.sub{{margin:5mm 0 0 24mm;font:300 15pt 'Noto Sans KR';color:#6B5BA8;letter-spacing:0}}
.bt{{position:absolute;left:22mm;bottom:16mm;display:flex;align-items:center;gap:30mm;font:500 8.5pt 'Noto Sans KR';color:#6B5BA8}}
.bt img{{width:16mm}}"""
    knot = f"""<svg class="knot" viewBox="0 0 46 30"><path d="M4,24 C10,4 20,4 23,15 C26,26 36,26 42,6" fill="none" stroke="#7E6BB8" stroke-width="1.6" stroke-linecap="round"/>
<path d="M4,6 C10,26 20,26 23,15 C26,4 36,4 42,24" fill="none" stroke="#7E6BB8" stroke-width="1.6" stroke-linecap="round"/></svg>"""
    body = f"""<div class="strip"></div>{knot}<div class="vt"><b>{e(T['school'])}</b>　{e(T['subject'])} 핵심 개념 · {SLOGAN}</div>
<div class="cap">{e(T['subject'])}<span>, 생각의 힘을 키우다</span></div>
<div class="tb"><div>{e(a or b)}</div>{f'<div>{e(b)}<span class="badge">{e(T["subject"])}</span></div>' if a else f'<div><span class="badge">{e(T["subject"])}</span></div>'}<div class="sub">{e(T['school'])}</div></div><div class="bt"><img src="{LOGO}"><span>{TEACHER} 지음</span></div>"""
    return css, body


# ------------------------------------------------------------------ 6. 세리프 모노그램
def d6(T):
    pink, ink = "#E8508C", "#2B2B2E"
    a, b = split_title(T["title"])
    svg = f"""<svg class="mono" viewBox="0 0 160 150">
<text x="80" y="122" text-anchor="middle" font-family="DM Serif Display" font-size="138" fill="{ink}">A</text>
<path d="M8,34 C40,12 100,6 156,22 C150,24 146,22 140,20 C100,12 52,16 8,34 Z" fill="{ink}"/><circle cx="8" cy="34" r="1.6" fill="{ink}"/>
<text x="104" y="132" text-anchor="middle" font-family="DM Serif Display" font-size="124" fill="none" stroke="{pink}" stroke-width="1.6">K</text>
<path d="M30,130 L150,130" stroke="{ink}" stroke-width=".5"/></svg>"""
    css = f"""
.cv{{background:#fff}}
.tt{{position:absolute;left:18mm;top:20mm;width:140mm;word-break:keep-all}}
.t1{{font:400 {fit(a or b, 34, 4)}pt/1.1 'Black Han Sans';color:{pink}}}
.t2{{font:700 {fit(b, 24, 4)}pt/1.2 'Noto Sans KR';color:{ink};margin-top:1mm}}
.nm{{position:absolute;right:18mm;top:22mm;font:700 9pt 'Space Grotesk';color:{pink};letter-spacing:.12em}}
.mono{{position:absolute;left:25mm;top:70mm;width:160mm}}
.cap{{position:absolute;left:0;right:0;top:226mm;text-align:center;font:700 10pt 'Space Grotesk';color:{ink};letter-spacing:.32em}}
.sj{{position:absolute;left:18mm;bottom:17mm;font:500 13pt 'Noto Sans KR';color:{ink}}}
.lg{{position:absolute;right:18mm;bottom:14mm;width:19mm}}"""
    body = f"""<div class="tt"><div class="t1">{e(a or b)}</div><div class="t2">{e(b) if a else ''}</div></div><div class="nm">{e(T['school'])}</div>
{svg}<div class="cap">{SERIES}　·　{TEACHER}</div><div class="sj">{e(T['subject'])}</div><img class="lg" src="{LOGO}">"""
    return css, body


# ------------------------------------------------------------------ 7. 스위스 그리드
def d7(T):
    red = "#E8452C"
    css = f"""
.cv{{background:#fff}}
.g{{position:absolute;top:0;bottom:0;border-left:.2mm solid #D9D9D9}}
.r{{position:absolute;left:14mm;right:14mm;border-top:.35mm solid #111}}
.big{{position:absolute;left:-12mm;bottom:22mm;font:900 150mm/0.82 'Noto Sans KR';color:{red};letter-spacing:-.06em;white-space:nowrap}}
.c{{position:absolute;font:500 8pt/1.55 'Noto Sans KR';color:#111}} .c b{{font-weight:900;display:block;font-size:8pt;letter-spacing:.06em}}
.ti{{position:absolute;left:14mm;right:60mm;top:44mm;font:700 31pt/1.15 'Noto Sans KR';color:#111;letter-spacing:-.03em;word-break:keep-all}}
.no{{position:absolute;right:14mm;top:44mm;font:400 44pt/1 'Anton';color:{red}}}
.lg{{position:absolute;right:14mm;bottom:14mm;width:18mm}}"""
    grid = "".join(f'<div class="g" style="left:{14 + i * 45.5}mm"></div>' for i in range(5))
    body = f"""{grid}<div class="r" style="top:14mm"></div><div class="r" style="top:38mm"></div>
<div class="c" style="left:14mm;top:18mm"><b>SERIES</b>{SERIES}</div>
<div class="c" style="left:59.5mm;top:18mm"><b>SCHOOL</b>{e(T['school'])}</div>
<div class="c" style="left:105mm;top:18mm"><b>SUBJECT</b>{e(T['subject'])}</div>
<div class="c" style="left:150.5mm;top:18mm"><b>BY</b>{TEACHER}</div>
<div class="ti">{e(T['title'])}</div><div class="no">K.</div>
<div class="c" style="left:14mm;top:92mm;width:40mm">{SLOGAN}.<br>핵심 개념부터 실전 적용까지.</div>
<div class="big">{e(T['subject'])}</div><img class="lg" src="{LOGO}">"""
    return css, body


# ------------------------------------------------------------------ 8. 자모 해체 콜라주
def d8(T):
    l, v, f = jamo(first_syllable(T["title"]))
    css = """
.cv{background:#fff}
.j{position:absolute;font:400 1px/1 'Black Han Sans';mix-blend-mode:multiply}
.ti{position:absolute;left:16mm;right:16mm;bottom:40mm;font:900 34pt/1.12 'Noto Sans KR';color:#141414;letter-spacing:-.03em;word-break:keep-all}
.sb{position:absolute;left:16mm;bottom:22mm;font:500 11pt 'Noto Sans KR';color:#141414}
.sb b{background:#141414;color:#fff;padding:.6mm 2.4mm;margin-right:2.5mm;font-weight:700}
.top{position:absolute;left:16mm;top:14mm;font:700 8pt 'Space Grotesk';letter-spacing:.3em;color:#141414}
.lg{position:absolute;right:16mm;bottom:17mm;width:19mm}"""
    pieces = [(l, "#FF6B4A", -14, 28, 160), (v, "#3D5AFE", 86, 58, 140), (f or "ㅇ", "#FFC23C", 62, 104, 140)]
    body = "".join(f'<div class="j" style="left:{x}mm;top:{y}mm;font-size:{s}mm;color:{c}">{e(ch)}</div>' for ch, c, x, y, s in pieces)
    body += f"""<div class="top">{SERIES}</div><div class="ti">{e(T['title'])}</div>
<div class="sb"><b>{e(T['subject'])}</b>{e(T['school'])} · {TEACHER}</div><img class="lg" src="{LOGO}">"""
    return css, body


# ------------------------------------------------------------------ 9. 망점 해 + 세로쓰기
def d9(T):
    red, ink = "#D2402F", "#1F1F1F"
    dots = []
    cx, cy, R0 = 92, 104, 62
    for i in range(-34, 35):
        for j in range(-34, 35):
            x, y = cx + i * 1.9 + (j % 2) * .95, cy + j * 1.9
            d = hypot(x - cx, y - cy)
            if d < R0:
                r = .95 * (0.25 + 0.75 * (1 - (y - (cy - R0)) / (2 * R0)) ** 0.8)
                dots.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}"/>')
    lines = "".join(f'<line x1="14" x2="196" y1="{170 + k * k * .55 + k * 2:.1f}" y2="{170 + k * k * .55 + k * 2:.1f}" '
                    f'stroke="{ink}" stroke-width="{.25 + k * .05:.2f}"/>' for k in range(0, 12))
    svg = f'<svg class="full" viewBox="0 0 210 297"><g fill="{red}">{"".join(dots)}</g><rect x="0" y="168" width="210" height="60" fill="#fff"/>{lines}</svg>'
    css = f"""
.cv{{background:#fff}} .full{{position:absolute;inset:0;width:210mm;height:297mm}}
.vt{{position:absolute;right:22mm;top:24mm;writing-mode:vertical-rl;font:400 {fit(T['title'], 40, 6)}pt/1.25 'Song Myung';color:{ink};letter-spacing:.08em;max-height:140mm}}
.vs{{position:absolute;left:18mm;top:26mm;font:400 11pt 'Nanum Myeongjo';color:{ink};letter-spacing:.3em}}
.seal{{position:absolute;right:22mm;top:146mm;width:15mm;height:15mm;background:{red};color:#fff;font:400 12pt/1 'Song Myung';
 display:flex;align-items:center;justify-content:center;writing-mode:vertical-rl;letter-spacing:.1em}}
.ft{{position:absolute;left:18mm;right:18mm;bottom:16mm;display:flex;justify-content:space-between;align-items:flex-end;font:400 9pt/1.7 'Nanum Myeongjo';color:{ink}}}
.ft img{{width:18mm}} .sr{{position:absolute;left:18mm;top:20mm;font:400 8pt 'Nanum Myeongjo';letter-spacing:.4em;color:{ink}}}"""
    body = f"""{svg}<div class="sr">{SERIES}</div><div class="vt">{e(T['title'])}</div><div class="vs">{e(T['school'])}</div>
<div class="seal">{e(T['subject'][:2])}</div>
<div class="ft"><span>{SLOGAN}<br>{TEACHER} 엮음</span><img src="{LOGO}"></div>"""
    return css, body


# ------------------------------------------------------------------ 10. 반복 타이포 패턴
def d10(T):
    em = "#0E9F6E"
    rows = []
    for i in range(11):
        cls = "on" if i == 6 else ""
        rows.append(f'<div class="row {cls}" style="margin-left:{-((i * 37) % 90)}mm">' + (e(T["title"]) + "　") * 6 + "</div>")
    css = f"""
.cv{{background:#fff}}
.pat{{position:absolute;left:0;top:8mm;width:210mm;overflow:hidden}}
.row{{font:400 19mm/1.18 'Black Han Sans';white-space:nowrap;color:transparent;-webkit-text-stroke:.22mm #C9CFCC}}
.row.on{{color:{em};-webkit-text-stroke:0}}
.box{{position:absolute;left:16mm;right:16mm;bottom:14mm;height:46mm;background:#fff;border-top:.6mm solid #111;display:flex;justify-content:space-between;padding-top:6mm}}
.box .l{{font:700 9pt/1.7 'Noto Sans KR';color:#111}} .box .l b{{display:block;font:900 22pt/1.2 'Noto Sans KR'}}
.box .l span{{color:{em}}} .box img{{width:20mm;align-self:flex-start}}"""
    body = f"""<div class="pat">{''.join(rows)}</div>
<div class="box"><div class="l"><b>{e(T['title'])}</b><span>{e(T['subject'])}</span> · {e(T['school'])} · {TEACHER}<br>{SERIES}</div><img src="{LOGO}"></div>"""
    return css, body


DESIGNS = [(1, "그림자", d1), (2, "거대 글자", d2), (3, "물결 창", d3), (4, "도형 조각", d4), (5, "연보라 리본", d5),
           (6, "세리프 모노그램", d6), (7, "스위스 그리드", d7), (8, "자모 콜라주", d8), (9, "망점 해와 세로쓰기", d9),
           (10, "반복 타이포", d10)]


def page(css, body):
    links = "".join(f'<link rel="stylesheet" href="file://{NM}/@fontsource/{f}/{w}.css">' for f, ws in FONTS.items() for w in ws)
    return f"""<!doctype html><html lang="ko"><head><meta charset="utf-8">{links}<style>
@page{{size:A4;margin:0}} body{{margin:0}} *{{box-sizing:border-box}}
.cv{{position:relative;width:210mm;height:297mm;overflow:hidden}}{css}</style></head>
<body><div class="cv">{body}</div></body></html>"""


def main():
    title, school, subject = sys.argv[1:4]
    out = sys.argv[4] if len(sys.argv) > 4 else os.path.join(R, "covers", "_시안", "v3")
    pick = {int(x) for x in sys.argv[5].split(",")} if len(sys.argv) > 5 else None
    os.makedirs(out, exist_ok=True)
    T = dict(title=title, school=school, subject=subject)
    jobs = []
    for n, name, fn in DESIGNS:
        if pick and n not in pick:
            continue
        src = os.path.join(out, f".v3_{n}.html")
        open(src, "w", encoding="utf-8").write(page(*fn(T)))
        jobs.append([src, os.path.join(out, f"{n:02d} {name}.pdf")])
    js = """const { chromium } = require('playwright-core');
(async () => { const b = await chromium.launch({executablePath:'/opt/pw-browsers/chromium', args:['--allow-file-access-from-files']});
 const p = await b.newPage(); for (const [s, o] of JSON.parse(process.argv[1])) {
 await p.goto('file://' + s); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(150);
 await p.pdf({path: o, format:'A4', printBackground:true, preferCSSPageSize:true}); } await b.close(); })();"""
    subprocess.run(["node", "-e", js, json.dumps(jobs)], check=True, env=dict(os.environ, NODE_PATH=NM + "/node_modules" if not NM.endswith("node_modules") else NM))
    for s, o in jobs:
        os.remove(s)
        print("wrote", o)


if __name__ == "__main__":
    main()
