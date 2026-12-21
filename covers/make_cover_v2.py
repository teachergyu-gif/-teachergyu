"""New concept cover (white page, soft teal + apricot line illustration) → one-page A4 PDF.
Usage: python3 make_cover_v2.py out.pdf "<제목>" "<학교 학년>" "<과목>"
Layout: big serif title top-left, logo + slogan top-right, isometric reading nook on a
round stage (arched window, bookshelf, desk, lamp) with books spiralling up from the
desk in the middle, subject + rule bottom-right."""
import glob, html, os, subprocess, sys
from math import cos, sin, radians, pi

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NM = os.environ.get("COVER_NM") or next(iter(sorted(glob.glob("/tmp/claude-0/*/*/scratchpad/node_modules/@kfonts"),
                                                    key=os.path.getmtime, reverse=True)), "/@kfonts").rsplit("/@kfonts", 1)[0]
INK = "#2F4A50"                                   # deep teal ink: lines and text
SAGE = "#86AE9F"                                  # muted sage green
APRI, APRI_T = "#E8B48C", "#F9EADD"               # warm apricot accent and its tint
T1, T2, T3 = "#F3F8F6", "#E2EEE9", "#CADFD6"      # teal tints (light → dark)
SW = 0.55                                         # stroke width (svg units)

# ---------- isometric helpers ----------
CX, CY, S = 300, 250, 2.15
C30, S30 = cos(radians(30)), sin(radians(30))

def P(x, y, z):
    return (CX + (x - y) * C30 * S, CY + (x + y) * S30 * S - z * S)

def poly(pts, fill, sw=SW, extra=""):
    d = " ".join(f"{a:.1f},{b:.1f}" for a, b in pts)
    return f'<polygon points="{d}" fill="{fill}" stroke="{INK}" stroke-width="{sw}" stroke-linejoin="round" {extra}/>'

def line(a, b, sw=SW, extra=""):
    return f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{INK}" stroke-width="{sw}" stroke-linecap="round" {extra}/>'

def box(x0, y0, z0, dx, dy, dz, top="#fff", left=T1, right=T2, sw=SW):
    x1, y1, z1 = x0 + dx, y0 + dy, z0 + dz
    return "".join([
        poly([P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1)], right, sw),
        poly([P(x0, y1, z0), P(x1, y1, z0), P(x1, y1, z1), P(x0, y1, z1)], left, sw),
        poly([P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)], top, sw),
    ])

def ellipse_top(x, y, z, r, fill, n=36, sw=SW, extra=""):
    return poly([P(x + r * cos(2 * pi * i / n), y + r * sin(2 * pi * i / n), z) for i in range(n)], fill, sw, extra)

def cylinder(x, y, z0, r, h, fill_side, fill_top, sw=SW):
    side = [P(x + r * cos(radians(a)), y + r * sin(radians(a)), z0) for a in range(-45, 136, 5)]
    side += [P(x + r * cos(radians(a)), y + r * sin(radians(a)), z0 + h) for a in range(135, -46, -5)]
    return poly(side, fill_side, sw) + ellipse_top(x, y, z0 + h, r, fill_top, sw=sw)

def open_book(cx, cy, w, tilt, left="#fff", right="#fff"):
    """Open book in flight (2D): two pages meeting at a spine."""
    t = radians(tilt)
    def rot(px, py):
        return (cx + px * cos(t) - py * sin(t), cy + px * sin(t) + py * cos(t))
    h = w * 0.62
    s = poly([rot(0, 0), rot(-w, -h * 0.5), rot(-w * 0.9, h * 0.5), rot(0, h * 0.95)], left, 0.5)
    s += poly([rot(0, 0), rot(w, -h * 0.5), rot(w * 0.9, h * 0.5), rot(0, h * 0.95)], right, 0.5)
    for k in (0.25, 0.5):
        s += line(rot(-w * 0.15, h * k), rot(-w * 0.72, -h * 0.32 + h * k), 0.3, 'opacity=".5"')
        s += line(rot(w * 0.15, h * k), rot(w * 0.72, -h * 0.32 + h * k), 0.3, 'opacity=".5"')
    return s

def plane(cx, cy, w, tilt):
    """Small paper plane."""
    t = radians(tilt)
    def rot(px, py):
        return (cx + px * cos(t) - py * sin(t), cy + px * sin(t) + py * cos(t))
    return (poly([rot(w, 0), rot(-w, -w * .45), rot(-w * .45, 0)], "#fff", 0.45) +
            poly([rot(w, 0), rot(-w * .45, 0), rot(-w * .7, w * .38)], T2, 0.45))

def scene():
    s = []
    # round two-tier stage
    s.append(cylinder(50, 50, -15, 62, 6, T3, T2))
    s.append(cylinder(50, 50, -9, 58, 9, T1, "#fff"))
    s.append(ellipse_top(50, 50, 0.1, 50, "none", sw=0.35, extra=f'stroke="{SAGE}" stroke-dasharray="1.5 3"'))
    # back wall with an arched window
    s.append(box(6, 2, 0, 58, 4, 60, top="#fff", left="#fff", right=T2))
    wy = 6
    arch = [P(20, wy, 20), P(48, wy, 20), P(48, wy, 40)]
    arch += [P(34 + 14 * cos(radians(a)), wy, 40 + 14 * sin(radians(a))) for a in range(0, 181, 10)]
    arch += [P(20, wy, 40)]
    s.append(poly(arch, T1, 0.6))
    sun = P(40, wy, 44)
    s.append(f'<circle cx="{sun[0]:.1f}" cy="{sun[1]:.1f}" r="7" fill="{APRI_T}" stroke="{APRI}" stroke-width=".6"/>')
    s.append(line(P(34, wy, 20), P(34, wy, 54), 0.5))
    s.append(line(P(20, wy, 36), P(48, wy, 36), 0.5))
    s.append(box(18, 6, 19, 32, 3, 1.2, top="#fff", left=T1, right=T2))      # sill
    # bookshelf on the left, open side facing +x
    x0, y0, d, w, h = 4, 16, 10, 40, 46
    s.append(box(x0, y0, 0, d, w, h, top="#fff", left=T2, right="#fff"))
    for k, z in enumerate([0, 12, 24, 36]):
        s.append(line(P(x0 + d, y0, z + 1.5), P(x0 + d, y0 + w, z + 1.5), 0.45))
        ys = y0 + 3
        for j in range(10):
            bw = [2.2, 3, 2.4, 2.8, 2][(j + k) % 5]
            bh = [8.5, 9.5, 7.5, 9, 7][(j * 2 + k) % 5]
            fill = [INK, SAGE, "#fff", APRI, T3][(j + 2 * k) % 5]
            if ys + bw > y0 + w - 3:
                break
            s.append(poly([P(x0 + d, ys, z + 1.5), P(x0 + d, ys + bw, z + 1.5),
                           P(x0 + d, ys + bw, z + 1.5 + bh), P(x0 + d, ys, z + 1.5 + bh)], fill, 0.35))
            ys += bw + (0.6 if j % 3 else 1.6)
    # small vase on the shelf
    s.append(cylinder(9, 22, h, 2.4, 5, APRI_T, "#fff"))
    a = P(9, 22, h + 5)
    for dx, ang in [(-3, -25), (3, 20), (0, 0)]:
        s.append(f'<ellipse cx="{a[0] + dx:.1f}" cy="{a[1] - 7:.1f}" rx="2.4" ry="6.5" transform="rotate({ang} {a[0] + dx:.1f} {a[1] - 2:.1f})" '
                 f'fill="{T2}" stroke="{INK}" stroke-width="0.45"/>')
    # round rug
    s.append(ellipse_top(56, 60, 0.2, 21, APRI_T, sw=0.45))
    s.append(ellipse_top(56, 60, 0.3, 16, "none", sw=0.35, extra=f'stroke="{APRI}" stroke-dasharray="1 2.5"'))
    # desk under the window
    s.append(box(26, 12, 0, 2, 12, 19, top="#fff"))
    s.append(box(56, 12, 0, 2, 12, 19, top="#fff"))
    s.append(box(24, 10, 19, 36, 16, 2.2, top="#fff", left=T1, right=T2))
    s.append(box(30, 13, 21.2, 9, 7, 1.2, top=SAGE, left=SAGE, right=SAGE))
    s.append(box(31, 13.5, 22.4, 7, 6, 1.2, top="#fff"))
    s.append(poly([P(43, 16, 21.4), P(52, 14, 21.4), P(53, 21, 21.4), P(44, 23, 21.4)], "#fff", 0.45))
    s.append(line(P(48, 15, 21.6), P(48.5, 22, 21.6), 0.4))
    s.append(cylinder(56, 20, 21.2, 1.8, 4, APRI, APRI_T, 0.45))                # mug
    # chair (back toward the viewer)
    for px, py in [(36, 30), (45, 30), (36, 39), (45, 39)]:
        s.append(box(px, py, 0, 1.5, 1.5, 11, top=T2))
    s.append(box(35, 29, 11, 12, 12, 2, top="#fff", left=T1, right=T2))
    s.append(box(35, 39, 13, 12, 2, 13, top="#fff", left=SAGE, right=SAGE))
    # floor lamp on the right
    s.append(cylinder(80, 26, 0, 4, 1, T2, "#fff"))
    s.append(line(P(80, 26, 1), P(80, 26, 42), 0.7))
    s.append(poly([P(76, 26, 42), P(84, 26, 42), P(81.5, 26, 49), P(78.5, 26, 49)], APRI, 0.5))
    # floor cushion + low stack of books
    s.append(cylinder(26, 70, 0, 8, 4, SAGE, T2))
    for i, (dx, f) in enumerate([(0, INK), (1.2, "#fff"), (0.3, APRI)]):
        s.append(box(66 + dx, 74 - dx, i * 2.6, 12, 8, 2.6, top=f, left=T1 if f == "#fff" else f, right=T2 if f == "#fff" else f))
    # potted plant at the front right
    s.append(cylinder(86, 56, 0, 4.5, 8, "#fff", T2))
    a = P(86, 56, 8)
    for dx, ang, ry in [(-5, -30, 10), (5, 28, 11), (0, 0, 13)]:
        s.append(f'<ellipse cx="{a[0] + dx:.1f}" cy="{a[1] - ry:.1f}" rx="3.6" ry="{ry:.1f}" '
                 f'transform="rotate({ang} {a[0] + dx:.1f} {a[1] - ry * 0.2:.1f})" fill="{T2}" stroke="{INK}" stroke-width="0.5"/>')
    # books spiralling up from the desk along a dotted trail
    start = P(48, 18, 24)
    trail = (f"M{start[0]:.1f},{start[1]:.1f} C{start[0] + 40:.1f},{start[1] - 40:.1f} 420,200 380,140 "
             f"C350,96 250,120 236,82 C224,50 300,34 352,40")
    s.append(f'<path d="{trail}" fill="none" stroke="{SAGE}" stroke-width=".7" stroke-dasharray="1.2 3.2" stroke-linecap="round"/>')
    for cx, cy, w, t, l, r in [(338, 176, 15, -10, "#fff", APRI_T), (398, 150, 18, 8, "#fff", "#fff"),
                               (360, 104, 20, -6, T2, "#fff"), (290, 100, 17, 10, "#fff", APRI_T),
                               (238, 72, 15, -12, "#fff", "#fff"), (296, 40, 13, 4, "#fff", T2)]:
        s.append(open_book(cx, cy, w, t, l, r))
    s.append(plane(186, 128, 9, -18))
    s.append(plane(442, 92, 8, -30))
    for x, y, r in [(330, 140, 1.4), (262, 120, 1.2), (420, 196, 1.2), (214, 104, 1.6), (380, 66, 1.3), (176, 170, 1)]:
        s.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{APRI}"/>')
    return "".join(s)

def build(out, title, school, subject):
    fs = f"file://{NM}/@fontsource"
    svg = f'<svg viewBox="70 15 460 480" xmlns="http://www.w3.org/2000/svg">{scene()}</svg>'
    page_html = f"""<!doctype html><html lang="ko"><head><meta charset="utf-8">
<link rel="stylesheet" href="{fs}/gowun-batang/400.css"><link rel="stylesheet" href="{fs}/gowun-batang/700.css">
<link rel="stylesheet" href="{fs}/gowun-dodum/400.css">
<style>
@page{{size:A4;margin:0}} body{{margin:0}}
.cv{{position:relative;width:210mm;height:297mm;background:#fff;overflow:hidden;color:{INK};font-family:'Gowun Dodum',sans-serif}}
.vl{{position:absolute;left:16mm;top:0;height:18mm;border-left:.25mm solid {SAGE}}}
.series{{position:absolute;left:19mm;top:14.5mm;font-size:7.5pt;letter-spacing:.34em;color:{SAGE}}}
.title{{position:absolute;left:16mm;top:20.5mm;width:130mm;font-family:'Gowun Batang',serif;font-weight:400;font-size:36pt;line-height:1.22;letter-spacing:-.02em;word-break:keep-all}}
.title .sc{{font-family:'Gowun Dodum';font-size:13pt;letter-spacing:.02em;color:{APRI};margin-left:2.5mm;white-space:nowrap}}
.tr{{position:absolute;right:15mm;top:16mm;text-align:right}}
.tr img{{width:21mm}}
.tr p{{margin:3.5mm 0 0;font-size:7.3pt;line-height:1.7;color:{INK}}}
.art{{position:absolute;left:6mm;right:6mm;top:60mm;height:184mm}}
.art svg{{width:100%;height:100%}}
.subj{{position:absolute;left:16mm;right:15mm;bottom:31mm;display:flex;align-items:center;gap:4mm}}
.subj i{{flex:1;border-top:.25mm solid {SAGE}}}
.subj b{{font-family:'Gowun Batang',serif;font-size:22pt;font-weight:700}}
.desc{{position:absolute;left:16mm;right:15mm;bottom:15mm;font-size:7.3pt;line-height:1.7;color:#6d8086;display:flex;justify-content:space-between}}
.desc span:last-child{{color:{INK}}}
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
