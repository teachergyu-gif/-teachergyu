"""래스터로 단 가로 범위(보이는 대로)를 잰다"""
import pymupdf as fitz, numpy as np, sys
def vcols(d, pages=None, dpi=72):
    W, H = d[0].rect.width, d[0].rect.height
    acc = None
    for pn in (pages or range(1, len(d))):
        if d[pn].rect != d[0].rect: continue
        pix = d[pn].get_pixmap(dpi=dpi, colorspace=fitz.csGRAY)
        a = np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w)
        y0, y1 = int(0.14 * pix.h), int(0.9 * pix.h)
        ink = (a[y0:y1] < 128).sum(0).astype(float)
        acc = ink if acc is None else acc + ink
    sc = W / len(acc)
    mid = len(acc) // 2
    thr = acc.max() * 0.02
    on = acc > thr
    # 가운데 근처의 가장 넓은 빈 띠(세로줄 스파이크는 무시: 폭 2px 이하 켜짐은 끔)
    on2 = on.copy()
    i = 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and on[j]: j += 1
            if j - i <= 2: on2[i:j] = False
            i = j
        else: i += 1
    xs = np.where(on2)[0]
    L0 = xs.min(); R1 = xs.max()
    best = None; i = int(len(on) * 0.35)
    while i < int(len(on) * 0.65):
        if not on2[i]:
            j = i
            while j < len(on) and not on2[j]: j += 1
            if best is None or j - i > best[1] - best[0]: best = (i, j)
            i = j
        else: i += 1
    return (L0 * sc, best[0] * sc), (best[1] * sc, (R1 + 1) * sc)
if __name__ == '__main__':
    import glob, re
    sys.path.insert(0, 'tools'); import qext
    for f in sorted(glob.glob('zip/*.pdf')):
        d = fitz.open(f); g = vcols(d)
        print(f[4:16], [tuple(round(v) for v in c) for c in g])
