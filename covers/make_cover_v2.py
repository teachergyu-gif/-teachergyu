"""New concept cover (white page, navy + beige line illustration) → one-page A4 PDF.
Usage: python3 make_cover_v2.py out.pdf "<제목>" "<학교 학년>" "<과목>"
Layout: big light title top-left, logo + slogan top-right, isometric study-room
illustration with flying books in the middle, subject + rule bottom-right."""
import glob, html, os, subprocess, sys
from math import cos, sin, radians

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NM = os.environ.get("COVER_NM") or next(iter(sorted(glob.glob("/tmp/claude-0/*/*/scratchpad/node_modules/@kfonts"),
                                                    key=os.path.getmtime, reverse=True)), "/@kfonts").rsplit("/@kfonts", 1)[0]
NAVY, BEIGE = "#29334A", "#BDA895"
B1, B2, B3 = "#F7F4EF", "#EDE6DC", "#DDD2C3"      # beige tints (light → dark)
SW = 0.55                                         # stroke width (svg units)

# ---------- isometric helpers ----------
CX, CY, S = 300, 262, 2.05
C30, S30 = cos(radians(30)), sin(radians(30))

def P(x, y, z):
    return (CX + (x - y) * C30 * S, CY + (x + y) * S30 * S - z * S)

def poly(pts, fill, sw=SW, extra=""):
    d = " ".join(f"{a:.1f},{b:.1f}" for a, b in pts)
    return f'<polygon points="{d}" fill="{fill}" stroke="{NAVY}" stroke-width="{sw}" stroke-linejoin="round" {extra}/>'

def line(a, b, sw=SW, extra=""):
    return f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{NAVY}" stroke-width="{sw}" stroke-linecap="round" {extra}/>'

def box(x0, y0, z0, dx, dy, dz, top="#fff", left=B1, right=B2, sw=SW):
    x1, y1, z1 = x0 + dx, y0 + dy, z0 + dz
    return "".join([
        poly([P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1)], right, sw),
        poly([P(x0, y1, z0), P(x1, y1, z0), P(x1, y1, z1), P(x0, y1, z1)], left, sw),
        poly([P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)], top, sw),
    ])

def ellipse_top(x, y, z, r, fill, n=28):
    return poly([P(x + r * cos(radians(i * 360 / n)), y + r * sin(radians(i * 360 / n)), z) for i in range(n)], fill)

def cylinder(x, y, z0, r, h, fill_side, fill_top):
    n = 28
    side = [P(x + r * cos(radians(a)), y + r * sin(radians(a)), z0) for a in range(-45, 136, 6)]
    side += [P(x + r * cos(radians(a)), y + r * sin(radians(a)), z0 + h) for a in range(135, -46, -6)]
    return poly(side, fill_side) + ellipse_top(x, y, z0 + h, r, fill_top, n)

def open_book(cx, cy, w, tilt, fill="#fff", spine=None):
    """Flying open book seen in 2D: two pages meeting at a spine, wings slightly raised."""
    t = radians(tilt)
    def rot(px, py):
        return (cx + px * cos(t) - py * sin(t), cy + px * sin(t) + py * cos(t))
    h = w * 0.62
    L = [rot(0, 0), rot(-w, -h * 0.62), rot(-w * 0.86, h * 0.42), rot(0, h * 0.9)]
    Rr = [rot(0, 0), rot(w, -h * 0.62), rot(w * 0.86, h * 0.42), rot(0, h * 0.9)]
    s = poly(L, fill, 0.5) + poly(Rr, fill if spine is None else spine, 0.5)
    for k in (0.3, 0.55):                               # a couple of text lines per page
        s += line(rot(-w * 0.15, h * k * 0.6), rot(-w * 0.75, -h * 0.35 + h * k * 0.6), 0.3, 'opacity=".55"')
        s += line(rot(w * 0.15, h * k * 0.6), rot(w * 0.75, -h * 0.35 + h * k * 0.6), 0.3, 'opacity=".55"')
    return s

def page(cx, cy, w, tilt, fill="#fff"):
    t = radians(tilt)
    pts = [(-w / 2, -w * .35), (w / 2, -w * .45), (w / 2, w * .35), (-w / 2, w * .45)]
    return poly([(cx + a * cos(t) - b * sin(t), cy + a * sin(t) + b * cos(t)) for a, b in pts], fill, 0.45)

def scene():
    s = []
    # guide lines rising from the platform (thin, like a blueprint)
    for x, y in [(0, 0), (100, 0), (0, 100)]:
        a = P(x, y, 0)
        s.append(line(a, (a[0], 25), 0.3, 'opacity=".35" stroke-dasharray="1.5 2.5"'))
    # two-layer platform
    s.append(box(-4, -4, -14, 108, 108, 6, top=B2, left=B2, right=B3))
    s.append(box(0, 0, -8, 100, 100, 8, top="#fff", left=B1, right=B2))
    # floor grid on platform top
    for k in range(20, 100, 20):
        s.append(line(P(k, 0, 0), P(k, 100, 0), 0.25, f'stroke="{BEIGE}" opacity=".7"'))
        s.append(line(P(0, k, 0), P(100, k, 0), 0.25, f'stroke="{BEIGE}" opacity=".7"'))
    # rug
    s.append(poly([P(30, 52, 0.2), P(78, 52, 0.2), P(78, 88, 0.2), P(30, 88, 0.2)], B1, 0.4))
    # bookshelf at the back (open side faces +y)
    x0, y0, w, d, h = 34, 4, 50, 12, 52
    s.append(box(x0, y0, 0, w, d, h, top="#fff", left="#fff", right=B2))
    for k, z in enumerate([0, 13, 26, 39]):
        s.append(line(P(x0, y0 + d, z + 1.5), P(x0 + w, y0 + d, z + 1.5), 0.45))
        xs = x0 + 3
        for j in range(9 if k % 2 == 0 else 7):
            bw = [2.2, 3, 2.4, 2.8, 2][(j + k) % 5]
            bh = [9, 10.5, 8, 10, 7.5][(j * 2 + k) % 5]
            fill = [NAVY, BEIGE, "#fff", B3, BEIGE][(j + 2 * k) % 5]
            if xs + bw > x0 + w - 3:
                break
            s.append(poly([P(xs, y0 + d, z + 1.5), P(xs + bw, y0 + d, z + 1.5),
                           P(xs + bw, y0 + d, z + 1.5 + bh), P(xs, y0 + d, z + 1.5 + bh)], fill, 0.35))
            xs += bw + (0.6 if j % 3 else 1.6)
    # plant on the shelf top
    s.append(cylinder(78, 10, h, 3, 4, B2, B1))
    for dx, dz, ang in [(-5, 9, -30), (4, 10, 25), (0, 12, 0)]:
        a = P(78, 10, h + 4)
        s.append(f'<ellipse cx="{a[0] + dx * 1.4:.1f}" cy="{a[1] - dz * 1.4:.1f}" rx="3.2" ry="8" '
                 f'transform="rotate({ang} {a[0] + dx * 1.4:.1f} {a[1] - dz * 1.4:.1f})" fill="#fff" stroke="{NAVY}" stroke-width="0.45"/>')
    # desk
    s.append(box(44, 24, 0, 2, 16, 20, top="#fff", left=B1, right=B2))
    s.append(box(82, 24, 0, 2, 16, 20, top="#fff", left=B1, right=B2))
    s.append(box(42, 22, 20, 44, 20, 2.2, top="#fff", left=B1, right=B2))
    # things on the desk: lamp, open book, stack
    s.append(box(48, 26, 22.2, 10, 7, 1.2, top=BEIGE, left=B3, right=B3))
    s.append(box(49, 26.5, 23.4, 8, 6, 1.2, top="#fff"))
    s.append(poly([P(62, 30, 22.4), P(72, 28, 22.4), P(73, 36, 22.4), P(63, 38, 22.4)], "#fff", 0.45))
    s.append(line(P(67.5, 29, 22.6), P(68, 37, 22.6), 0.4))
    s.append(cylinder(80, 27, 22.2, 2.2, 1, B2, "#fff"))
    s.append(line(P(80, 27, 23.2), P(80, 27, 36), 0.6))
    s.append(line(P(80, 27, 36), P(76, 31, 38), 0.6))
    s.append(poly([P(73, 33, 34), P(78, 30, 40), P(76, 35, 41)], BEIGE, 0.45))
    # chair
    s.append(box(56, 46, 0, 1.6, 1.6, 12, top=B2)); s.append(box(66, 46, 0, 1.6, 1.6, 12, top=B2))
    s.append(box(56, 56, 0, 1.6, 1.6, 12, top=B2)); s.append(box(66, 56, 0, 1.6, 1.6, 12, top=B2))
    s.append(box(55, 45, 12, 13, 13, 2, top="#fff", left=B1, right=B2))
    s.append(box(55, 56, 14, 13, 2, 14, top="#fff", left=B1, right=B2))
    # lounge chair + side table on the left
    s.append(box(6, 44, 0, 18, 20, 7, top=B1, left=B2, right=B3))
    s.append(box(6, 44, 7, 4, 20, 11, top="#fff", left=B1, right=B2))
    s.append(box(10, 44, 7, 14, 3.5, 6, top="#fff", left=B1, right=B2))
    s.append(cylinder(15, 76, 0, 1, 10, B2, B2))
    s.append(ellipse_top(15, 76, 10, 6, "#fff"))
    s.append(box(12, 73, 10.2, 7, 5, 1.2, top=NAVY, left=NAVY, right=NAVY))
    # plant pot on the floor
    s.append(cylinder(10, 22, 0, 5, 9, B2, B1))
    a = P(10, 22, 9)
    for dx, ang, ry in [(-6, -35, 11), (6, 30, 12), (-1, -5, 14), (3, 12, 9)]:
        s.append(f'<ellipse cx="{a[0] + dx:.1f}" cy="{a[1] - ry:.1f}" rx="4" ry="{ry:.1f}" '
                 f'transform="rotate({ang} {a[0] + dx:.1f} {a[1] - ry * 0.2:.1f})" fill="#fff" stroke="{NAVY}" stroke-width="0.5"/>')
    # book stack on the floor, front right
    for i, (dx, f) in enumerate([(0, NAVY), (1.5, "#fff"), (0.5, BEIGE), (2, "#fff")]):
        s.append(box(80 + dx, 72 - dx, i * 3, 14, 10, 3, top=f, left=B1 if f == "#fff" else f, right=B2 if f == "#fff" else f))
    # open book lying on the rug
    s.append(poly([P(36, 68, 0.6), P(46, 66, 0.6), P(47, 74, 0.6), P(37, 76, 0.6)], "#fff", 0.45))
    s.append(poly([P(46, 66, 0.6), P(56, 66, 0.6), P(57, 74, 0.6), P(47, 74, 0.6)], "#fff", 0.45))
    # flying books, getting smaller toward the upper right
    flock = [(262, 196, 30, -8, BEIGE), (345, 168, 25, 7, "#fff"), (200, 150, 21, 10, "#fff"),
             (412, 128, 21, -5, "#fff"), (290, 118, 19, -6, BEIGE), (370, 86, 16, 5, "#fff"),
             (225, 80, 14, 8, "#fff"), (455, 68, 13, -10, BEIGE), (310, 58, 12, -4, "#fff"),
             (160, 100, 11, -12, "#fff"), (400, 40, 10, 6, "#fff"), (255, 34, 9, 3, "#fff")]
    for cx, cy, w, t, f in flock:
        s.append(open_book(cx, cy, w, t, "#fff", None if f == "#fff" else f))
    for cx, cy, w, t in [(305, 160, 8, 20), (238, 178, 7, 35), (378, 128, 7, -15), (330, 92, 6, 30),
                         (180, 125, 6, -20), (445, 105, 6, 10), (275, 50, 5, -25), (430, 30, 5, 15)]:
        s.append(page(cx, cy, w, t))
    return "".join(s)

def build(out, title, school, subject):
    nm = f"file://{NM}/@kfonts/nanum-square"
    svg = f'<svg viewBox="50 15 500 490" xmlns="http://www.w3.org/2000/svg">{scene()}</svg>'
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
