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
        _inline(_flatc[k])
    s = fitz.open(); s.insert_pdf(_flatc[k]); return s
def _inline(d):
    """쪽 내용이 'Form 하나 그리기'뿐이면(투명 그룹) 그 Form 내용을 쪽 내용으로 풀어 넣음(지우기가 먹히게)"""
    import re
    p = d[0]; cx = p.get_contents()
    if len(cx) != 1: return
    c = d.xref_stream(cx[0])
    m = re.fullmatch(rb'\s*q 1 0 0 -1 0 ([\d.]+) cm\s*(?:/\w+ gs)?\s*/(\w+) Do\s*Q\s*', c)
    xs = p.get_xobjects()
    if not m or len(xs) != 1 or xs[0][1] != m.group(2).decode(): return
    fx = xs[0][0]
    mt = d.xref_get_key(fx, 'Matrix')
    if mt[0] != 'null' and mt[1].replace(' ', '') not in ('[1001.00]', '[100100]'): return
    res = d.xref_get_key(fx, 'Resources')
    if res[0] == 'null': return
    d.update_stream(cx[0], b'q 1 0 0 -1 0 ' + m.group(1) + b' cm ' + d.xref_stream(fx) + b' Q')
    d.xref_set_key(p.xref, 'Resources', res[1])
def _slim(src, pno, clip, erase=(), gerase=()):
    key = (id(src), pno, round(clip.x0, 1), round(clip.y0, 1), round(clip.x1, 1), round(clip.y1, 1), tuple(tuple(round(v, 2) for v in e) for e in erase), tuple(tuple(round(v, 2) for v in e) for e in gerase))
    if key in _cache: return _cache[key]
    d = _flat(src, pno); p = d[0]
    if erase:   # 글자만 지움(문항 번호 바꿀 때): 선/그림은 그대로
        for e in erase: p.add_redact_annot(fitz.Rect(e), fill=False)
        p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=fitz.PDF_REDACT_LINE_ART_NONE, text=fitz.PDF_REDACT_TEXT_REMOVE)
    if gerase:  # 선만 지움(덮인 선): 밑줄/상자를 새로 그릴 때
        for e in gerase: p.add_redact_annot(fitz.Rect(e), fill=False)
        p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=fitz.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED, text=fitz.PDF_REDACT_TEXT_NONE)
    W, H = p.rect.width, p.rect.height
    c = fitz.Rect(clip.x0 - M, clip.y0 - M, clip.x1 + M, clip.y1 + M) & p.rect
    for r in (fitz.Rect(0, 0, W, c.y0), fitz.Rect(0, c.y1, W, H), fitz.Rect(0, c.y0, c.x0, c.y1), fitz.Rect(c.x1, c.y0, W, c.y1)):
        if r.is_empty or r.width < 0.5 or r.height < 0.5: continue
        p.add_redact_annot(r, fill=False)
    p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=fitz.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED, text=fitz.PDF_REDACT_TEXT_REMOVE)
    _cache[key] = d
    return d
_acc = {}
_accc = {}
FALLBACK = []
def _ink(page, r):
    import numpy as np
    pm = page.get_pixmap(matrix=fitz.Matrix(2, 2), clip=r, colorspace=fitz.csGRAY)
    return int((np.frombuffer(pm.samples, np.uint8) < 128).sum())

def _slim_acc(src, pno, clip, gerase=()):
    """_slim과 같으나, 같은 원본 쪽에서 나온 줄 사본들을 한 문서의 여러 쪽으로 모음(글꼴을 함께 써서 가볍게)"""
    key = (id(src), pno, round(clip.x0, 1), round(clip.y0, 1), round(clip.x1, 1), round(clip.y1, 1), tuple(tuple(round(v, 2) for v in e) for e in gerase))
    if key in _accc: return _accc[key]
    k = (id(src), pno)
    if k not in _acc: _acc[k] = _flat(src, pno)
    A = _acc[k]
    A.fullcopy_page(0)
    n = A.page_count - 1; p = A[n]
    import tfilter     # 띠 밖 글자/선 빼기(깨진 글꼴은 지우기가 안 먹힘)
    cx = p.get_contents()
    c = b'\n'.join(A.xref_stream(x) for x in cx)
    A.update_stream(cx[0], tfilter.filter_y(c, p.rect.height, clip.y0 - 4, clip.y1 + 16))
    for x in cx[1:]: A.update_stream(x, b'')
    # 거르기가 띠 안 글자까지 지운 경우(글자 묶음이 앞 줄 자리에서 시작하는 등): 거르지 않은 사본으로
    if _ink(A[n], clip) < 0.97 * _ink(src[pno], clip):
        A.delete_page(n); A.fullcopy_page(0); n = A.page_count - 1; p = A[n]
        FALLBACK.append((pno, round(clip.y0, 1)))
    if gerase:
        for e in gerase: p.add_redact_annot(fitz.Rect(e), fill=False)
        p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=fitz.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED, text=fitz.PDF_REDACT_TEXT_NONE)
    W, H = p.rect.width, p.rect.height
    # 띠에서 멀리 떨어진 그림(글자 그림 등)은 통째로 지움: 낱말마다 다시 그리지 않게
    c = fitz.Rect(clip.x0 - 10, clip.y0 - 10, clip.x1 + 10, clip.y1 + 10) & p.rect
    for r in (fitz.Rect(0, 0, W, c.y0), fitz.Rect(0, c.y1, W, H), fitz.Rect(0, c.y0, c.x0, c.y1), fitz.Rect(c.x1, c.y0, W, c.y1)):
        if r.is_empty or r.width < 0.5 or r.height < 0.5: continue
        p.add_redact_annot(r, fill=False)
    p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_REMOVE, graphics=fitz.PDF_REDACT_LINE_ART_NONE, text=fitz.PDF_REDACT_TEXT_NONE)
    c = fitz.Rect(clip.x0 - M, clip.y0 - M, clip.x1 + M, clip.y1 + M) & p.rect
    for r in (fitz.Rect(0, 0, W, c.y0), fitz.Rect(0, c.y1, W, H), fitz.Rect(0, c.y0, c.x0, c.y1), fitz.Rect(c.x1, c.y0, W, c.y1)):
        if r.is_empty or r.width < 0.5 or r.height < 0.5: continue
        p.add_redact_annot(r, fill=False)
    p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=fitz.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED, text=fitz.PDF_REDACT_TEXT_REMOVE)
    _accc[key] = (A, n)
    return A, n
_gsz = {}
def show_acc(page, rect, A, n, clip):
    """_slim_acc 문서 쪽 붙이기: 문서가 늘어난 뒤면 graft map을 새로 만든다"""
    t = page.parent; k = (id(t), id(A)); sz = A.xref_length()
    if _gsz.get(k) not in (None, sz): t.Graftmaps.pop(A._graft_id, None)
    _gsz[k] = sz
    return _orig(page, rect, A, n, clip=clip, keep_proportion=False)
def show_pdf_page(self, rect, src, pno=0, *a, clip=None, erase=(), **k):
    if clip is not None and src.page_count > 1:
        return _orig(self, rect, _slim(src, pno, fitz.Rect(clip), erase), 0, *a, clip=clip, **k)
    return _orig(self, rect, src, pno, *a, clip=clip, **k)
fitz.Page.show_pdf_page = show_pdf_page
