import pymupdf as fitz, sys
from PIL import Image
f, outp, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); dpi = int(sys.argv[5]) if len(sys.argv) > 5 else 30
d = fitz.open(f); ims = []
for i in range(a, min(b, len(d) - 1) + 1):
    pix = d[i].get_pixmap(dpi=dpi); ims.append(Image.frombytes('RGB', (pix.w, pix.h), pix.samples))
W = sum(i.width for i in ims) + 6 * len(ims); H = max(i.height for i in ims)
S = Image.new('RGB', (W, H), (128, 128, 128)); x = 0
for i in ims: S.paste(i, (x, 0)); x += i.width + 6
S.save(outp)
