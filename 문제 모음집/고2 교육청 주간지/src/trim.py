"""띠 잘라 옮기기용 원본 쪽 다듬기.
show_pdf_page는 원본 쪽 전체 내용을 띠마다 다시 그리게 하므로(보이는 것만 잘릴 뿐) 띠가 많은 쪽은 화면이 매우 느려진다.
띠마다 원본 쪽 사본에서 띠 바깥 내용(글자·그림·선)을 지워 두고 그 사본을 붙인다.
- 띠 경계를 가로지르는 세로 선분(상자 옆선)은 남지만 원본에서 잘려 안 보이던 것도 있으므로 조판 쪽에서 다시 그린다.
- MuPDF 내용 거르개는 BT 안의 선 굵기(w, M)를 버린다 → 굵게(획) 쓴 글자가 두꺼워짐.
  원본에서 글줄(Tm)마다 그때의 선 굵기를 적어 두었다가 거른 내용의 같은 Tm 뒤에 다시 넣는다."""
import re
import fitz

VER = 6          # 다듬는 방식이 바뀌면 올림 → 저장해 둔 사본을 다시 만든다
M = 4.0          # 띠 바깥 여유(이 안의 내용은 남겨 두고 자르기만)
_T = {}          # 원본 문서 id → (다듬은 사본 문서, {띠 키: 사본 쪽})

TOK = re.compile(rb'<<|>>|<[0-9A-Fa-f\s]*>|\((?:\\.|[^\\)])*\)|\[|\]|/[^\s/\[\]()<>{}%]+'
                 rb'|[-+]?(?:\d+\.?\d*|\.\d+)|[A-Za-z\'"*]+|%[^\r\n]*')
NUMRE = re.compile(rb'[-+]?(?:\d+\.?\d*|\.\d+)$')
SHOWS = {b'Tj', b'TJ', b"'", b'"'}


def _ops(c):
    """(연산자, 피연산자 목록, 피연산자 시작 위치, 연산자 끝 위치)"""
    args, a0 = [], None
    for m in TOK.finditer(c):
        t = m.group()
        if t[:1] in b'<([]/%' or NUMRE.match(t) or t in (b'<<', b'>>'):
            if t[:1] != b'%':
                if a0 is None:
                    a0 = m.start()
                args.append(t)
            continue
        yield t, args, (m.start() if a0 is None else a0), m.end()
        args, a0 = [], None


class _Text:
    """글줄 행렬(Tlm) 따라가기"""
    def __init__(self):
        self.lm = [1, 0, 0, 1, 0, 0]; self.tl = 0

    def op(self, op, args):
        try:
            v = [float(a) for a in args if NUMRE.match(a)]
        except ValueError:
            return
        if op == b'BT':
            self.lm = [1, 0, 0, 1, 0, 0]
        elif op == b'Tm' and len(v) >= 6:
            self.lm = v[-6:]
        elif op in (b'Td', b'TD') and len(v) >= 2:
            tx, ty = v[-2:]
            a, b, c, d, e, f = self.lm
            self.lm = [a, b, c, d, tx * a + ty * c + e, tx * b + ty * d + f]
            if op == b'TD':
                self.tl = -ty
        elif op == b'TL' and v:
            self.tl = v[-1]
        elif op in (b'T*', b"'", b'"'):
            self.op(b'Td', [b'0', b'%g' % -self.tl])

    def key(self):
        return tuple(round(x, 1) for x in self.lm)


def _widths(c):
    """원본 내용: 글줄 위치 → 그 글줄을 쓸 때의 (w, M)"""
    st = [[1.0, 10.0]]
    tx, res = _Text(), {}
    for op, args, _, _ in _ops(c):
        if op == b'q':
            st.append(list(st[-1]))
        elif op == b'Q':
            if len(st) > 1:
                st.pop()
        elif op == b'w' and args:
            st[-1][0] = float(args[-1])
        elif op == b'M' and args:
            st[-1][1] = float(args[-1])
        else:
            tx.op(op, args)
            if op in SHOWS:
                res.setdefault(tx.key(), tuple(st[-1]))
    return res


def _fix(c, wmap):
    """거른 내용: 글자 쓰기 앞에 원본 선 굵기를 넣고, ET 뒤에 거르개가 알던 굵기로 되돌린다."""
    st = [[1.0, 10.0]]
    tx, ins = _Text(), []
    dirty = False
    for op, args, a0, end in _ops(c):
        if op == b'q':
            st.append(list(st[-1]))
        elif op == b'Q':
            if len(st) > 1:
                st.pop()
        elif op == b'w' and args:
            st[-1][0] = float(args[-1])
        elif op == b'M' and args:
            st[-1][1] = float(args[-1])
        elif op == b'ET' and dirty:
            ins.append((end, b' %g w %g M ' % tuple(st[-1])))
            dirty = False
        else:
            if op in (b"'", b'"'):
                tx.op(b'T*', [])
                op2 = None
            else:
                tx.op(op, args); op2 = op
            if op in SHOWS:
                k = tx.key()
                if k in wmap:
                    ins.append((a0, b' %g w %g M ' % wmap[k]))
                    dirty = True
    if not ins:
        return c
    out, pos = [], 0
    for p, s in sorted(ins):
        out.append(c[pos:p]); out.append(s); pos = p
    out.append(c[pos:])
    return b''.join(out)


def _trim_page(src, td, base, wm, p, clip):
    if p not in base:
        td.insert_pdf(src, from_page=p, to_page=p)
        base[p] = len(td) - 1
        wm[p] = _widths(b'\n'.join(src.xref_stream(x) for x in src[p].get_contents()))
    td.fullcopy_page(base[p])
    tp = td[-1]
    W, H = tp.rect.width, tp.rect.height
    for r in [(0, 0, W, clip.y0 - M), (0, clip.y1 + M, W, H), (0, 0, clip.x0 - M, H), (clip.x1 + M, 0, W, H)]:
        r = fitz.Rect(r)
        if not r.is_empty:
            tp.add_redact_annot(r)
    tp.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,
                        graphics=fitz.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED,
                        text=fitz.PDF_REDACT_TEXT_REMOVE)
    xs = tp.get_contents()
    c = b'\n'.join(td.xref_stream(x) for x in xs)
    c2 = _normw(_clean(_fix(c, wm[p])))
    if c2 != c:
        td.update_stream(xs[0], c2)
        for x in xs[1:]:
            td.update_stream(x, b'')
    return len(td) - 1


LW = .55         # 원본 단위 곧은 선(상자·표·밑줄) 굵기: 원본은 .24~.6으로 제각각이라 한 굵기로 맞춘다
LWMAX = .9       # 이보다 굵은 선(쪽 머리 장식 등)은 그대로


def _normw(c):
    """가로·세로 곧은 선만으로 된 획(S)의 굵기를 LW로 바꾼다(cm 배율 따라 맞춤). 굽은 선·그림은 그대로."""
    st = [[1.0, 1.0]]                      # (선 굵기, cm 배율)
    ins, segs, nseg = [], [], 0
    start, ok, cur, first = None, True, None, None
    intext = False
    for op, args, a0, end in _ops(c):
        try:
            v = [float(a) for a in args if NUMRE.match(a)]
        except ValueError:
            v = []
        if op == b'q':
            st.append(list(st[-1]))
        elif op == b'Q':
            if len(st) > 1:
                st.pop()
        elif op == b'cm' and len(v) >= 6:
            a, b, cc, d = v[-6:-2]
            st[-1][1] *= abs(a * d - b * cc) ** .5 or 1.0
        elif op == b'w' and v:
            st[-1][0] = v[-1]
        elif op == b'BT':
            intext = True
        elif op == b'ET':
            intext = False
        elif intext:
            continue
        elif op == b'm' and len(v) >= 2:
            if start is None:
                start, ok, nseg = a0, True, 0
            cur = first = (v[-2], v[-1])
        elif op == b'l' and len(v) >= 2:
            nseg += 1
            if cur is None or not (abs(v[-2] - cur[0]) < 1e-3 or abs(v[-1] - cur[1]) < 1e-3):
                ok = False
            cur = (v[-2], v[-1])
        elif op == b're':
            if start is None:
                start, ok, nseg = a0, True, 0
            nseg += 2
        elif op in (b'c', b'v', b'y'):
            ok = False
        elif op == b'h':
            pass
        elif op in (b'S', b's'):
            w, sc = st[-1]
            if start is not None and ok and nseg == 1 and abs(sc - 1) < 1e-6 and first is not None:
                segs.append((start, end, first, cur))
            if start is not None and ok and 0 < w * sc <= LWMAX:
                ins.append((start, b' %g w ' % (LW / sc)))
                ins.append((end, b' %g w ' % w))
            start = cur = None
        elif op in PAINT or op in (b'n', b'W', b'W*', b'f', b'F', b'f*', b'B', b'B*', b'b', b'b*'):
            if op not in (b'W', b'W*'):
                start = cur = None
    # 겹선(같은 길이 곧은 선 두 개가 1.6 안쪽으로 나란함, 표 머리 밑 이중선 등) → 하나만 남김
    dels, moves, moved = set(), [], set()
    for i, (s1, e1, a1, b1) in enumerate(segs):
        for s2, e2, a2, b2 in segs[i + 1:]:
            if (s2, e2) in dels or (s1, e1) in dels:
                continue
            h1, h2 = abs(a1[1] - b1[1]) < 1e-3, abs(a2[1] - b2[1]) < 1e-3
            if h1 and h2:
                L1, L2 = sorted((a1[0], b1[0])), sorted((a2[0], b2[0]))
                gap = abs(a1[1] - a2[1])
            elif not h1 and not h2 and abs(a1[0] - b1[0]) < 1e-3 and abs(a2[0] - b2[0]) < 1e-3:
                L1, L2 = sorted((a1[1], b1[1])), sorted((a2[1], b2[1]))
                gap = abs(a1[0] - a2[0])
            else:
                continue
            if .3 < gap <= 1.6 and L1[1] - L1[0] > 30 and abs(L1[0] - L2[0]) < .6 and abs(L1[1] - L2[1]) < .6:
                dels.add((s2, e2))
                # 남는 선은 두 선 가운데로 옮긴다(표 머리 칠이 한 선 밖으로 비죽 남지 않게)
                dx, dy = (0, (a2[1] - a1[1]) / 2) if h1 else ((a2[0] - a1[0]) / 2, 0)
                if s1 not in moved:
                    moved.add(s1)
                    moves.append((s1, b' q 1 0 0 1 %.3f %.3f cm ' % (dx, dy)))
                    moves.append((e1, b' Q '))
    if not ins and not dels:
        return c
    ev = [(p, 0, s_) for p, s_ in moves + ins] + [(a, 1, b) for a, b in dels]
    out, pos = [], 0
    for p, kind, x in sorted(ev, key=lambda t: (t[0], t[1])):
        if p < pos:
            continue
        out.append(c[pos:p])
        if kind == 0:
            out.append(x); pos = p
        else:
            out.append(b' '); pos = x
    out.append(c[pos:])
    return b''.join(out)


PAINT = {b'S', b's', b'f', b'F', b'f*', b'B', b'B*', b'b', b'b*', b'sh', b'Do', b'EI'} | SHOWS


def _clean(c):
    """그리는 연산이 하나도 없는 q…Q 묶음(지워진 내용의 잘림 경로·색 설정만 남은 것)을 통째로 뺀다. 화면은 같다."""
    if re.search(rb'(?<![A-Za-z])BI(?![A-Za-z])', c):
        return c
    stack, dels = [], []
    for op, args, a0, end in _ops(c):
        if op == b'q':
            stack.append([a0, False])
        elif op == b'Q':
            if not stack:
                return c
            st, paint = stack.pop()
            if paint:
                if stack:
                    stack[-1][1] = True
            else:
                dels.append((st, end))
        elif op in PAINT and stack:
            stack[-1][1] = True
    if stack:
        return c
    dels.sort()
    out, pos = [], 0
    for a, b in dels:
        if a < pos:
            continue
        out.append(c[pos:a]); pos = b
    out.append(c[pos:])
    return b' '.join(out)


def ckey(p, clip):
    return '%d:%.2f,%.2f,%.2f,%.2f' % (p, clip.x0, clip.y0, clip.x1, clip.y1)


def prepare(path, src, clips):
    """원본 하나의 모든 띠를 미리 다듬어 path(PDF)+path.json에 저장(이미 있고 띠가 같으면 다시 씀).
    조판 중에 사본 문서를 키우면 show_pdf_page의 객체 대응표가 어긋나므로 반드시 미리 만든다."""
    import json, os
    keys = sorted({ckey(p, c): (p, c) for p, c in clips}.items())
    want = [k for k, _ in keys]
    if not keys:
        _T[id(src)] = (None, {})
        return
    if os.path.exists(path) and os.path.exists(path + '.json'):
        idx = json.load(open(path + '.json'))
        if idx.pop('_v', None) == VER and sorted(idx) == want:
            _T[id(src)] = (fitz.open(path), idx)
            return
    td, base, wm, idx = fitz.open(), {}, {}, {}
    for k, (p, c) in keys:
        idx[k] = _trim_page(src, td, base, wm, p, c)
    # 바탕 쪽(원본 전체 사본)은 지우고 번호 다시 매김
    keep = sorted(idx.values())
    newno = {o: i for i, o in enumerate(keep)}
    td.select(keep)
    idx = {k: newno[v] for k, v in idx.items()}
    td.save(path, garbage=3, deflate=True)
    json.dump(dict(idx, _v=VER), open(path + '.json', 'w'))
    _T[id(src)] = (fitz.open(path), idx)


def trimmed(src, p, clip):
    """미리 다듬은 사본 쪽 → (사본 문서, 쪽 번호). 없으면 원본 그대로."""
    t = _T.get(id(src))
    k = ckey(p, clip)
    if t is None or k not in t[1]:
        print('  ?? 다듬은 띠 없음', p, k)
        return src, p
    return t[0], t[1][k]
