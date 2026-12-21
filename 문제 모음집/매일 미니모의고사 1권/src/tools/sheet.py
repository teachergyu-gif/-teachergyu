import sys, pymupdf as fitz
from PIL import Image
f, out, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
dpi = int(sys.argv[5]) if len(sys.argv) > 5 else 32
d = fitz.open(f); ims = []
for i in range(a - 1, min(b, len(d))):
    pm = d[i].get_pixmap(dpi=dpi); ims.append(Image.frombytes('RGB', (pm.width, pm.height), pm.samples))
cols = 6; w, h = ims[0].size
c = Image.new('RGB', (cols * (w + 8), ((len(ims) + cols - 1) // cols) * (h + 8)), (120, 120, 120))
for i, im in enumerate(ims): c.paste(im, ((i % cols) * (w + 8), (i // cols) * (h + 8)))
c.save(out)
