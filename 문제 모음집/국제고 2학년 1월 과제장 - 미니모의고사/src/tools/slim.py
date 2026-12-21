"""show_pdf_page(clip=...)로 원본 쪽을 잘라 붙일 때, 원본 쪽 전체 대신 잘라 낸 부분 밖의 글자/그림을 지운
가벼운 한 쪽 사본을 붙이도록 바꿈(보기 화면에서 쪽을 그리는 부담을 줄임). import 하면 적용됨."""
import pymupdf as fitz
fitz.TOOLS.mupdf_display_errors(False)   # HWP 글꼴 ToUnicode 경고 숨김
_orig = fitz.Page.show_pdf_page
_cache = {}
M = 2.0
_flatc = {}
def _flat(src, pno):
    """원본 쪽을 MuPDF로 한 겹으로 다시 써서(Form XObject 풀기) 선/글자를 영역 단위로 지울 수 있게 함.
    Type3 글꼴(해설 쪽 워터마크)이 있어 안 되면 그대로 복사"""
    k = (id(src), pno)
    if k not in _flatc:
        try:
            _flatc[k] = fitz.open('pdf', src.convert_to_pdf(pno, pno))
        except Exception:
            d = fitz.open(); d.insert_pdf(src, from_page=pno, to_page=pno); _flatc[k] = d
    s = fitz.open(); s.insert_pdf(_flatc[k]); return s
def _slim(src, pno, clip, erase=()):
    key = (id(src), pno, round(clip.x0, 1), round(clip.y0, 1), round(clip.x1, 1), round(clip.y1, 1), tuple(tuple(round(v, 2) for v in e) for e in erase))
    if key in _cache: return _cache[key]
    d = _flat(src, pno); p = d[0]
    if erase:   # 글자만 지움(문항 번호 바꿀 때): 선/그림은 그대로
        for e in erase: p.add_redact_annot(fitz.Rect(e), fill=False)
        p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=fitz.PDF_REDACT_LINE_ART_NONE, text=fitz.PDF_REDACT_TEXT_REMOVE)
    W, H = p.rect.width, p.rect.height
    c = fitz.Rect(clip.x0 - M, clip.y0 - M, clip.x1 + M, clip.y1 + M) & p.rect
    for r in (fitz.Rect(0, 0, W, c.y0), fitz.Rect(0, c.y1, W, H), fitz.Rect(0, c.y0, c.x0, c.y1), fitz.Rect(c.x1, c.y0, W, c.y1)):
        if r.is_empty or r.width < 0.5 or r.height < 0.5: continue
        p.add_redact_annot(r, fill=False)
    p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=fitz.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED, text=fitz.PDF_REDACT_TEXT_REMOVE)
    _cache[key] = d
    return d
def show_pdf_page(self, rect, src, pno=0, *a, clip=None, erase=(), **k):
    if clip is not None and src.page_count > 1:
        return _orig(self, rect, _slim(src, pno, fitz.Rect(clip), erase), 0, *a, clip=clip, **k)
    return _orig(self, rect, src, pno, *a, clip=clip, **k)
fitz.Page.show_pdf_page = show_pdf_page
