"""문제 쪽: 세로선(상자 테두리, [A] 괄호)이 이음매에서 조금 끊긴 곳을 찾아 이어 그림.
끊긴 틈이 12pt 이하이고, 위아래 토막이 모두 15pt 이상이며, 틈 양 끝에 꺾인 모서리(가로선)가 없을 때만"""
import pymupdf as fitz, numpy as np, sys, json
Z = 4
def scan(page):
    pm = page.get_pixmap(matrix=fitz.Matrix(Z, Z), colorspace=fitz.csGRAY)
    a = np.frombuffer(pm.samples, np.uint8).reshape(pm.height, pm.width) < 170
    y0, y1 = int(88 * Z), int(1048 * Z)
    sub = a[y0:y1]
    out = []
    cs = sub.sum(axis=0)
    xs = [x for x in range(4, a.shape[1] - 4) if cs[x] > 20 * Z and cs[x] > 2.5 * max(min(cs[x - 3], cs[x - 4]), min(cs[x + 3], cs[x + 4])) and not (384 * Z < x < 388 * Z)]
    groups = []
    for x in xs:
        if groups and x - groups[-1][-1] <= 1: groups[-1].append(x)
        else: groups.append([x])
    for g in groups:
        if len(g) > 4: continue          # 굵은 것(글자 덩어리 등) 제외
        v = sub[:, g[0]:g[-1] + 1].any(axis=1)
        runs = []; i = 0; n = len(v)
        while i < n:
            if v[i]:
                j = i
                while j < n and v[j]: j += 1
                runs.append((i, j)); i = j
            else: i += 1
        runs = [r for r in runs if r[1] - r[0] >= 3 * Z]
        for (a0, a1), (b0, b1) in zip(runs, runs[1:]):
            gap = (b0 - a1) / Z
            edge_dn = b1 >= n - 2; edge_up = a0 <= 1
            xx = (g[0] + g[-1] + 1) / 2 / Z
            mn = 3 if any(abs(xx - bx) < 1.0 for bx in (52.4, 367.9, 403.0, 718.5)) else 15
            if not (0.2 <= gap <= 12 and ((a1 - a0) / Z >= mn or edge_up) and ((b1 - b0) / Z >= mn or edge_dn)): continue
            def tick(yy):   # yy 줄 근처에 이 선에서 가로로 5pt 넘게 뻗은 잉크가 있으면 모서리
                for dy in range(-3, 4):
                    row = sub[min(max(yy + dy, 0), n - 1)]
                    L = row[max(0, g[0] - 5 * Z):g[0]].all(); R = row[g[-1] + 1:g[-1] + 1 + 5 * Z].all()
                    if L or R: return True
                return False
            if tick(a1 - 1) or tick(b0): continue
            x = (g[0] + g[-1] + 1) / 2 / Z; w = len(g) / Z
            out.append((round(x, 2), round((y0 + a1) / Z, 2), round((y0 + b0) / Z, 2), round(w, 2)))
    return out
if __name__ == '__main__':
    d = fitz.open(sys.argv[1]); log = []
    for i, p in enumerate(d):
        fs = scan(p)
        for x, a, b, w in fs:
            # 600dpi로 끊긴 곳 바로 위(또는 아래) 선의 실제 중심과 굵기를 재서 똑같이 잇는다
            import numpy as np
            K = 600 / 72; best = None
            for yy in (a - 2.5, b + 2.5):
                pm = p.get_pixmap(dpi=600, clip=fitz.Rect(x - 1.5, yy - 0.2, x + 1.5, yy + 0.2), colorspace=fitz.csGRAY)
                row = 255 - np.frombuffer(pm.samples, np.uint8).reshape(pm.height, pm.width)[0].astype(float)
                if row.sum() < 50: continue
                cx = x - 1.5 + ((np.arange(len(row)) + 0.5) * row).sum() / row.sum() / K
                ww = row.sum() / 255 / K
                if best is None or ww < best[1]: best = (cx, ww)
            if best: x, w2 = best[0], min(max(best[1], 0.2), 0.9)
            else: w2 = min(max(w * 0.8, 0.3), 0.9)
            p.draw_line((x, a - 0.3), (x, b + 0.3), color=(0, 0, 0), width=w2)
            log.append((i + 1, x, a, b, w))
    for l in log: print(l)
    print(len(log))
    if len(sys.argv) > 2: d.save(sys.argv[2], garbage=3, deflate=True)
