"""특강 표지: 노을/낮하늘 그라데이션 + 빛망울 + 별, 아래는 흰 언덕과 큰 제목 (A4 앞표지).
Usage: python3 covers/lecture/make_lecture.py out.pdf <sky|sunset> "<제목>" "<위 작은 줄>" "<부제>" "<아래 강조 줄>"
예) python3 covers/lecture/make_lecture.py out.pdf sky "비문학 특강" "ALL AROUND KOREAN 윈터스쿨" "이재규T의 ..." "국제고 1학년"
"""
import html, json, os, random, subprocess, sys
from math import cos, sin, pi

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "v3"))
from make_v3 import NM, R, fit  # noqa: E402

LOGO = f"file://{R}/brand/logo_navy.png"
e = html.escape

THEMES = {
    # sky stops (top→bottom), title gradient, accent, eyebrow, bokeh tints
    "sky": dict(sky=["#1C7FEA", "#3E9EF2", "#7CC4F6", "#BFE4FA", "#FFFFFF"], t1="#0F4FA8", t2="#2D8BE6", acc="#1D63C4",
                eye="#2D8BE6", bokeh=["#FFFFFF", "#E6F6FF", "#FFF6D8", "#CDEBFF", "#B8F0F0"], rule=("#3E9EF2", "#BFE4FA")),
    "leaf": dict(sky=["#5E9E2A", "#79AC38", "#A9C75A", "#DDEBB4", "#FFFFFF"], t1="#3F6E18", t2="#79AC38", acc="#4A7420",
                 eye="#6E9E2E", bokeh=["#FFFFFF", "#F4FAE0", "#FFF6C8", "#E2F0B8", "#FFFBEA"], rule=("#79AC38", "#DDEBB4")),
    "mint": dict(sky=["#0F9E92", "#2BB8A8", "#7FD8C8", "#CFF1EA", "#FFFFFF"], t1="#0B6F67", t2="#1FAE9E", acc="#0E8277",
                 eye="#1FAE9E", bokeh=["#FFFFFF", "#E4FBF6", "#FFF6D8", "#C8F2E8", "#F0FFFB"], rule=("#2BB8A8", "#CFF1EA")),
    "violet": dict(sky=["#5B3FC4", "#7B5FE0", "#A894F0", "#DCD3FA", "#FFFFFF"], t1="#4B32A8", t2="#8A6FE8", acc="#5A3FC0",
                   eye="#7B5FE0", bokeh=["#FFFFFF", "#EEE8FF", "#FFF2DC", "#E0D6FF", "#FFF8FF"], rule=("#7B5FE0", "#DCD3FA")),
    "pink": dict(sky=["#E8508C", "#F27BA6", "#F8AFC8", "#FCE0EA", "#FFFFFF"], t1="#C23270", t2="#EE6A9A", acc="#D23F7C",
                 eye="#EE6A9A", bokeh=["#FFFFFF", "#FFEAF2", "#FFF4DC", "#FFD6E5", "#FFF8FB"], rule=("#F27BA6", "#FCE0EA")),
    "navy": dict(sky=["#0E1D4A", "#22397A", "#5B79C4", "#C5D2EE", "#FFFFFF"], t1="#1B2F6B", t2="#4A6CC0", acc="#22397A",
                 eye="#4A6CC0", bokeh=["#FFFFFF", "#E3EAFF", "#FFF1C8", "#C9D6FF", "#F5F8FF"], rule=("#22397A", "#C5D2EE")),
    "gold": dict(sky=["#E89B00", "#F5B82A", "#F9D372", "#FDEFC4", "#FFFFFF"], t1="#A86E00", t2="#E2A000", acc="#B87A00",
                 eye="#D99400", bokeh=["#FFFFFF", "#FFF7DD", "#FFFBEA", "#FFE9A8", "#FFFDF5"], rule=("#F5B82A", "#FDEFC4")),
    "rust": dict(sky=["#B04A1C", "#D2662C", "#F1A075", "#FFE5CD", "#FFFFFF"], t1="#9A3F16", t2="#D2662C", acc="#B04A1C",
                 eye="#C55620", bokeh=["#FFFFFF", "#FFEBD6", "#FEE8BF", "#F7B585", "#FFF6EC"], rule=("#C55620", "#FFE5CD")),
    "deepblue": dict(sky=["#12305E", "#1D5796", "#2673BA", "#C9E4FA", "#FFFFFF"], t1="#12305E", t2="#2673BA", acc="#1D5796",
                     eye="#2673BA", bokeh=["#FFFFFF", "#E3F0FC", "#FFF4D6", "#C9E4FA", "#F4F9FF"], rule=("#1D5796", "#C9E4FA")),
    "mintlight": dict(sky=["#5CC7BB", "#7DD4C9", "#B0E7DE", "#E2F6F2", "#FFFFFF"], t1="#0B6F67", t2="#1FAE9E", acc="#0E8277",
                      eye="#1FAE9E", bokeh=["#FFFFFF", "#EAFBF8", "#FFF8E2", "#D6F4EE", "#F4FFFC"], rule=("#5CC7BB", "#E2F6F2")),
    "deepbluelight": dict(sky=["#3E64A3", "#4F82C4", "#7FA9DD", "#D6E8F8", "#FFFFFF"], t1="#12305E", t2="#2673BA", acc="#1D5796",
                          eye="#2673BA", bokeh=["#FFFFFF", "#E8F2FC", "#FFF6DE", "#D3E6F8", "#F6FAFF"], rule=("#4F82C4", "#D6E8F8")),
    "bluepale": dict(sky=["#6A8DC4", "#7EA3D6", "#A6C4E8", "#E2EEFA", "#FFFFFF"], t1="#12305E", t2="#2673BA", acc="#1D5796",
                     eye="#2673BA", bokeh=["#FFFFFF", "#EEF5FD", "#FFF8E6", "#DCEBFA", "#F8FBFF"], rule=("#6A8DC4", "#E2EEFA")),
    "sunset": dict(sky=["#FF6427", "#FF8A3A", "#FFB45C", "#FFE1B0", "#FFFFFF"], t1="#D9480F", t2="#F2751F", acc="#E2560F",
                   eye="#F2751F", bokeh=["#FFFFFF", "#FFF3D6", "#FFE3A3", "#FFD08A", "#FFF9EC"], rule=("#F2751F", "#FFE1B0")),
}


def sparkle(x, y, r, op=1):
    """Four-point glinting star with a soft glow."""
    p = f"M{x},{y-r} Q{x+r*.12},{y-r*.12} {x+r},{y} Q{x+r*.12},{y+r*.12} {x},{y+r} Q{x-r*.12},{y+r*.12} {x-r},{y} Q{x-r*.12},{y-r*.12} {x},{y-r} Z"
    return f'<circle cx="{x}" cy="{y}" r="{r*.9:.2f}" fill="url(#glow)" opacity="{op*.8:.2f}"/><path d="{p}" fill="#fff" opacity="{op}"/>'


def scene(theme, kind):
    th = THEMES[theme]
    rnd = random.Random(7)
    stops = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in zip([0, .28, .48, .6, .7], th["sky"]))
    g = [f'<rect width="210" height="297" fill="url(#sky)"/>']
    # fine star dust in the upper sky
    for _ in range(260):
        x, y = rnd.uniform(0, 210), rnd.uniform(0, 120) ** 1.0
        if rnd.random() < y / 160:
            continue
        g.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rnd.uniform(.12, .42):.2f}" fill="#fff" opacity="{rnd.uniform(.35, .95):.2f}"/>')
    for x, y, r in [(46, 40, 4.2), (150, 22, 3.2), (178, 58, 4.8), (108, 70, 2.6), (20, 112, 2.8), (122, 108, 2.4), (196, 128, 2.2)]:
        g.append(sparkle(x, y, r))
    # top-right motif
    if kind not in ("sunset", "rust", "violet", "navy"):   # constellation shaped like a magnifying glass (reading closely)
        cx, cy, rr = 160, 84, 15
        pts = [(cx + rr * cos(a), cy + rr * sin(a)) for a in [i * 2 * pi / 7 - pi / 2 for i in range(7)]]
        h1 = (cx + rr * .72, cy + rr * .72)
        h2 = (cx + rr * 1.9, cy + rr * 1.9)
        line = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts + [pts[0]])
        g.append(f'<polyline points="{line}" fill="none" stroke="#fff" stroke-width=".35" opacity=".85"/>'
                 f'<line x1="{h1[0]:.1f}" y1="{h1[1]:.1f}" x2="{h2[0]:.1f}" y2="{h2[1]:.1f}" stroke="#fff" stroke-width=".35" opacity=".85"/>')
        for x, y in pts + [h2]:
            g.append(sparkle(round(x, 1), round(y, 1), 1.7))
        g.append(sparkle(cx, cy, 1.1, .7))
    else:               # crescent moon
        g.append('<circle cx="166" cy="82" r="26" fill="url(#glow)" opacity=".75"/>'
                 '<path d="M172,64 A18,18 0 1 0 184,94 A15,15 0 1 1 172,64 Z" fill="#FFFDF5"/>')
    # bokeh band
    for i in range(230):
        x = rnd.uniform(-6, 216)
        y = 140 - 10 * sin(x / 34 + .6) + rnd.gauss(0, 10)
        r = rnd.choice([rnd.uniform(1.2, 3.2)] * 3 + [rnd.uniform(3.5, 7.5)])
        c = rnd.choice(th["bokeh"])
        op = rnd.uniform(.35, .85) if r < 3.4 else rnd.uniform(.2, .45)
        blur = ' filter="url(#soft)"' if r > 5 and rnd.random() < .5 else ""
        g.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="{c}" fill-opacity="{op:.2f}" stroke="#fff" stroke-opacity="{op*.7:.2f}" stroke-width=".25"{blur}/>')
    # misty hills down to white
    g.append('<path d="M0,150 C40,132 90,128 130,138 C160,146 190,140 210,128 L210,297 L0,297 Z" fill="url(#mist1)"/>'
             '<path d="M0,176 C50,158 110,154 150,162 C178,168 196,166 210,158 L210,297 L0,297 Z" fill="url(#mist2)"/>'
             '<path d="M0,196 C60,180 130,176 210,186 L210,297 L0,297 Z" fill="#fff"/>')
    defs = f"""<defs><linearGradient id="sky" x1="0" y1="0" x2=".25" y2="1">{stops}</linearGradient>
<radialGradient id="glow"><stop offset="0" stop-color="#fff" stop-opacity=".95"/><stop offset=".35" stop-color="#fff" stop-opacity=".35"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
<linearGradient id="mist1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".45"/><stop offset=".35" stop-color="#fff" stop-opacity=".85"/><stop offset="1" stop-color="#fff"/></linearGradient>
<linearGradient id="mist2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".7"/><stop offset=".3" stop-color="#fff"/></linearGradient>
<filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation=".9"/></filter></defs>"""
    return f'<svg class="bg" viewBox="0 0 210 297" preserveAspectRatio="none">{defs}{"".join(g)}</svg>'


def page(theme, title, eyebrow, sub, foot):
    th = THEMES[theme]
    fonts = "".join(f'<link rel="stylesheet" href="file://{NM}/{u}">' for u in
                    ["@fontsource/noto-sans-kr/400.css", "@fontsource/noto-sans-kr/500.css", "@fontsource/noto-sans-kr/700.css",
                     "@fontsource/noto-sans-kr/900.css", "@kfonts/nanum-square-round/index.css"])
    lines = [l.strip() for l in title.split("|")]  # "|" = 줄바꿈
    size = fit(max(lines, key=len), 64, 5)
    w = lines[-1].split()
    last = (e(" ".join(w[:-1])) + " <em>" + e(w[-1]) + "</em>") if len(w) > 1 else e(lines[-1])
    title_html = "<br>".join([e(l) for l in lines[:-1]] + [last])
    return f"""<!doctype html><html lang="ko"><head><meta charset="utf-8">{fonts}<style>
@page{{size:A4;margin:0}} body{{margin:0}} *{{box-sizing:border-box}}
.cv{{position:relative;width:210mm;height:297mm;overflow:hidden;background:#fff}}
.bg{{position:absolute;inset:0;width:210mm;height:297mm}}
.tx{{position:absolute;left:22mm;right:22mm;top:206mm}}
.eye{{font:700 12.5pt 'Noto Sans KR';color:{th['eye']};letter-spacing:.01em}}
.ti{{margin-top:2mm;font:900 {size}pt/1.08 'Noto Sans KR';letter-spacing:-.045em;word-break:keep-all;
 color:{th['t1']}}} .ti em{{font-style:normal;color:{th['t2']}}}
.sub{{margin-top:4mm;font:500 14pt 'Noto Sans KR';color:#5B5F66;letter-spacing:-.01em}}
.rule{{margin-top:6mm;height:.45mm;background:linear-gradient(90deg,{th['rule'][0]},{th['rule'][1]})}}
.ft{{margin-top:5mm;font:700 13pt 'Noto Sans KR';color:{th['acc']}}}
.lg{{position:absolute;right:22mm;bottom:14mm;width:18mm}}
.by{{position:absolute;left:22mm;bottom:16mm;font:700 9pt '나눔스퀘어라운드';color:#7A7F87}}
</style></head><body><div class="cv">{scene(theme, theme)}
<div class="tx"><div class="eye">{e(eyebrow)}</div><div class="ti">{title_html}</div>{f'<div class="sub">{e(sub)}</div>' if sub else ''}
<div class="rule"></div><div class="ft">{e(foot)}</div></div>
<div class="by">이재규T 지음</div><img class="lg" src="{LOGO}"></div></body></html>"""


def main():
    out, theme, title, eyebrow, sub, foot = sys.argv[1:7]
    out = os.path.abspath(out)
    src = out + ".html"
    open(src, "w", encoding="utf-8").write(page(theme, title, eyebrow, sub, foot))
    js = """const { chromium } = require('playwright-core');
(async () => { const b = await chromium.launch({executablePath:'/opt/pw-browsers/chromium', args:['--allow-file-access-from-files']});
 const p = await b.newPage(); await p.goto('file://' + process.argv[1]); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(250);
 await p.pdf({path: process.argv[2], format:'A4', printBackground:true, preferCSSPageSize:true}); await b.close(); })();"""
    subprocess.run(["node", "-e", js, src, out], check=True, env=dict(os.environ, NODE_PATH=NM))
    os.remove(src)
    print("wrote", out)


if __name__ == "__main__":
    main()
