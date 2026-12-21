"""New concept cover (white page, navy + beige line illustration) → one-page A4 PDF.
Usage: python3 make_cover_v2.py out.pdf "<제목>" "<학교 학년>" "<과목>"
Layout: big light title top-left, logo + slogan top-right, an open book with a
landscape (mountains, moon, pavilion, pine) and Hangul letters rising from it in
the middle, subject + rule bottom-right."""
import glob, html, os, subprocess, sys
from math import cos, sin, radians

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NM = os.environ.get("COVER_NM") or next(iter(sorted(glob.glob("/tmp/claude-0/*/*/scratchpad/node_modules/@kfonts"),
                                                    key=os.path.getmtime, reverse=True)), "/@kfonts").rsplit("/@kfonts", 1)[0]
NAVY, BEIGE = "#29334A", "#BDA895"
B1, B2, B3 = "#F7F4EF", "#EDE6DC", "#DDD2C3"      # beige tints (light → dark)
SW = 0.8                                          # stroke width (svg units)

def path(d, fill="none", sw=SW, extra=""):
    return f'<path d="{d}" fill="{fill}" stroke="{NAVY}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'

def pine(x, y, s):
    """Korean pine: leaning trunk with flat layered needle clusters."""
    out = [path(f"M{x},{y} C{x+4*s},{y-25*s} {x-10*s},{y-45*s} {x+6*s},{y-70*s} C{x+14*s},{y-82*s} {x+24*s},{y-88*s} {x+34*s},{y-96*s}", sw=1.5*s + .4)]
    for cx, cy, rx in [(x - 6*s, y - 48*s, 20*s), (x + 18*s, y - 72*s, 22*s), (x + 40*s, y - 98*s, 17*s), (x - 2*s, y - 86*s, 14*s)]:
        out.append(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{rx*.32:.1f}" fill="{B2}" stroke="{NAVY}" stroke-width="{SW}"/>')
        out.append(path(f"M{cx-rx*.6:.1f},{cy:.1f} L{cx+rx*.6:.1f},{cy:.1f}", sw=.4, extra='opacity=".5"'))
    return "".join(out)

def pavilion(x, y, s):
    """Small 정자 on a stone base: four posts and an upturned tiled roof."""
    o = [path(f"M{x-26*s},{y} L{x+26*s},{y} L{x+22*s},{y-6*s} L{x-22*s},{y-6*s} Z", B2)]
    for px in (-18, -6, 6, 18):
        o.append(path(f"M{x+px*s},{y-6*s} L{x+px*s},{y-30*s}", sw=1.1))
    o.append(path(f"M{x-24*s},{y-20*s} L{x+24*s},{y-20*s}", sw=.6))
    o.append(path(f"M{x-40*s},{y-36*s} Q{x-30*s},{y-30*s} {x-20*s},{y-33*s} L{x+20*s},{y-33*s} Q{x+30*s},{y-30*s} {x+40*s},{y-36*s} "
                  f"Q{x+26*s},{y-46*s} {x+12*s},{y-54*s} L{x-12*s},{y-54*s} Q{x-26*s},{y-46*s} {x-40*s},{y-36*s} Z", NAVY))
    o.append(path(f"M{x-14*s},{y-54*s} Q{x},{y-60*s} {x+14*s},{y-54*s}", sw=1.2))
    return "".join(o)

def scene():
    s = []
    # moon behind everything
    s.append(f'<circle cx="318" cy="176" r="62" fill="{B1}" stroke="{BEIGE}" stroke-width="1"/>')
    s.append(f'<circle cx="318" cy="176" r="76" fill="none" stroke="{BEIGE}" stroke-width=".5" stroke-dasharray="2 4"/>')
    # distant range (filled tint) and near range (white, outlined)
    s.append(path("M118,372 L150,300 L176,322 L214,236 L246,284 L270,250 L300,300 L330,262 L364,318 L392,288 L420,372 Z", B2, .7))
    s.append(path("M214,236 L222,262 M330,262 L336,282 M150,300 L156,318", sw=.5, extra='opacity=".6"'))
    s.append(path("M96,384 C130,350 160,330 196,338 C224,344 240,322 262,328 C290,336 300,360 330,352 C356,346 380,322 404,330 C428,338 440,360 452,384 Z", "#fff", .9))
    # hill ridges (light strokes)
    for d in ["M140,362 C170,350 190,352 210,358", "M284,360 C300,352 316,356 330,364", "M372,350 C392,344 410,348 424,358"]:
        s.append(path(d, sw=.5, extra='opacity=".55"'))
    # river winding down into the book
    s.append(path("M258,330 C250,346 274,352 262,366 C252,378 236,382 250,398", sw=.9, extra=f'stroke="{BEIGE}"'))
    s.append(path("M270,330 C264,346 288,354 276,368 C266,380 256,386 268,400", sw=.6, extra=f'stroke="{BEIGE}"'))
    s.append(pine(150, 372, 1.0))
    s.append(pavilion(392, 336, .9))
    # birds near the moon
    for x, y, w in [(262, 150, 9), (280, 140, 6), (372, 122, 7)]:
        s.append(path(f"M{x-w},{y-2} Q{x-w/2},{y-w/2} {x},{y} Q{x+w/2},{y-w/2} {x+w},{y-2}", sw=.8))
    # open book
    s.append(path("M250,404 Q150,376 40,398 L30,462 Q140,446 250,474 Q360,446 470,462 L460,398 Q350,376 250,404 Z", BEIGE, .9))
    for k, f in [(10, B2), (6, B1), (0, "#fff")]:
        s.append(path(f"M250,{398-k*.2} Q150,{368-k} 50,{388-k} L44,{452-k*.6} Q146,{436-k*.6} 250,{466-k*.2} Z", f, .8))
        s.append(path(f"M250,{398-k*.2} Q350,{368-k} 450,{388-k} L456,{452-k*.6} Q354,{436-k*.6} 250,{466-k*.2} Z", f, .8))
    s.append(path("M250,398 L250,466", sw=.9))
    for i in range(5):
        y = 400 + i * 10
        s.append(path(f"M{72+i*1.5},{y} Q160,{y-12} 236,{y+8}", sw=.45, extra='opacity=".45"'))
        s.append(path(f"M{428-i*1.5},{y} Q340,{y-12} 264,{y+8}", sw=.45, extra='opacity=".45"'))
    # Hangul letters rising out of the book like scattered type
    glyphs = [("ㄱ", 120, 286, 26, -12, NAVY), ("ㅎ", 86, 236, 20, 8, BEIGE), ("ㄴ", 150, 196, 22, 10, NAVY),
              ("ㅅ", 112, 152, 17, -6, BEIGE), ("ㅁ", 186, 122, 18, 14, NAVY), ("ㅇ", 140, 96, 14, 0, BEIGE),
              ("가", 214, 172, 15, -10, NAVY), ("말", 78, 120, 13, 6, NAVY), ("ㄷ", 232, 86, 13, -14, BEIGE),
              ("ㅂ", 182, 58, 11, 10, NAVY), ("글", 112, 52, 12, -8, BEIGE), ("ㅈ", 250, 46, 10, 6, NAVY),
              ("ㄹ", 430, 230, 18, 10, BEIGE), ("ㅊ", 452, 178, 14, -8, NAVY), ("ㅍ", 420, 120, 12, 12, BEIGE)]
    for ch, x, y, sz, rot, col in glyphs:
        s.append(f'<text x="{x}" y="{y}" font-size="{sz*1.45:.1f}" font-weight="{800 if col == NAVY and sz >= 18 else 400}" fill="{col}" font-family="NSL,나눔스퀘어" '
                 f'transform="rotate({rot} {x} {y})" text-anchor="middle">{ch}</text>')
    # a few loose dots trailing from the book to the letters
    for x, y, r in [(176, 380, 1.4), (160, 350, 1.1), (138, 318, 1.6), (210, 300, 1), (196, 250, 1.3),
                    (162, 228, 1), (232, 214, 1.2), (124, 186, 1), (204, 152, 1.1), (98, 196, 1)]:
        s.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{BEIGE}"/>')
    return "".join(s)

def build(out, title, school, subject):
    nm = f"file://{NM}/@kfonts/nanum-square"
    svg = f'<svg viewBox="10 20 480 470" xmlns="http://www.w3.org/2000/svg">{scene()}</svg>'
    page_html = f"""<!doctype html><html lang="ko"><head><meta charset="utf-8">
<link rel="stylesheet" href="{nm}/index.css">
<style>
@font-face{{font-family:'NSL';src:url('{nm}/NanumSquareL.woff2') format('woff2');font-weight:300}}
@page{{size:A4;margin:0}} body{{margin:0}}
.cv{{position:relative;width:210mm;height:297mm;background:#fff;overflow:hidden;color:{NAVY};font-family:'나눔스퀘어',sans-serif}}
.vl{{position:absolute;left:16mm;top:0;height:19mm;border-left:.25mm solid {NAVY}}}
.series{{position:absolute;left:19mm;top:15mm;font-size:7.5pt;font-weight:800;letter-spacing:.32em;color:{BEIGE}}}
.title{{position:absolute;left:16mm;top:21mm;width:128mm;font-family:'NSL','나눔스퀘어';font-weight:300;font-size:37pt;line-height:1.16;letter-spacing:-.035em;word-break:keep-all}}
.title .sc{{font-size:15pt;letter-spacing:0;color:{BEIGE};font-weight:300;margin-left:2mm;white-space:nowrap}}
.tr{{position:absolute;right:15mm;top:16mm;text-align:right}}
.tr img{{width:21mm}}
.tr p{{margin:3.5mm 0 0;font-size:7pt;line-height:1.65;font-weight:700}}
.art{{position:absolute;left:4mm;right:4mm;top:58mm;height:182mm}}
.art svg{{width:100%;height:100%}}
.subj{{position:absolute;left:16mm;right:15mm;bottom:31mm;display:flex;align-items:center;gap:4mm}}
.subj i{{flex:1;border-top:.25mm solid {NAVY}}}
.subj b{{font-size:21pt;font-weight:800}}
.desc{{position:absolute;left:16mm;right:15mm;bottom:15mm;font-size:7pt;line-height:1.7;font-weight:400;color:#5b6273;display:flex;justify-content:space-between}}
.desc span:last-child{{font-weight:800;color:{NAVY}}}
</style></head><body><div class="cv">
<div class="vl"></div><div class="series">ALL AROUND KOREAN</div>
<div class="title">{html.escape(title)}<span class="sc">{html.escape(school)}</span></div>
<div class="tr"><img src="file://{R}/brand/logo_navy.png"><p>특별한 학생을 위한 특별한 교육<br>특목/자사고 전문 온라인 내신학원</p></div>
<div class="art">{svg}</div>
<div class="subj"><i></i><b>{html.escape(subject)}</b></div>
<div class="desc"><span>핵심 개념부터 실전 적용까지, 시험에 필요한 모든 것을 한 권에 담았습니다.</span><span>이재규T</span></div>
</div></body></html>"""
    src = os.path.join(os.path.dirname(os.path.abspath(out)), ".cover_v2_tmp.html")
    open(src, "w", encoding="utf-8").write(page_html)
    js = """const { chromium } = require('playwright-core');
(async () => { const b = await chromium.launch({executablePath:'/opt/pw-browsers/chromium', args:['--allow-file-access-from-files']});
 const p = await b.newPage(); await p.goto('file://' + process.argv[1]); await p.evaluate(() => document.fonts.ready);
 await p.pdf({path: process.argv[2], format:'A4', printBackground:true, preferCSSPageSize:true}); await b.close(); })();"""
    subprocess.run(["node", "-e", js, src, out], check=True, env=dict(os.environ, NODE_PATH=NM))
    os.remove(src)
    print("wrote", out)

if __name__ == "__main__":
    build(*sys.argv[1:5])
