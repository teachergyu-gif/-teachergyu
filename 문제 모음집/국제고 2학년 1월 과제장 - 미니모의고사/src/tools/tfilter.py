"""쪽 내용(content stream)에서 지정한 세로 범위 밖의 글자 그리기(TJ/Tj/'/\")를 빼는 간단한 거르개.
글꼴 정보가 깨져 MuPDF 지우기(redaction)가 글자를 못 지우는 원본 쪽에 씀."""
import re

DELIM = b'()<>[]{}/%'
WS = b' \t\r\n\x0c\x00'

def tokens(c):
    i, n = 0, len(c)
    while i < n:
        ch = c[i:i + 1]
        if ch in (b' ', b'\t', b'\r', b'\n', b'\x0c', b'\x00'):
            i += 1; continue
        if ch == b'%':
            j = c.find(b'\n', i); j = n if j < 0 else j; i = j; continue
        if ch == b'(':
            depth = 0; j = i
            while j < n:
                b = c[j:j + 1]
                if b == b'\\': j += 2; continue
                if b == b'(': depth += 1
                elif b == b')':
                    depth -= 1
                    if depth == 0: break
                j += 1
            yield ('str', c[i:j + 1]); i = j + 1; continue
        if ch == b'<':
            if c[i + 1:i + 2] == b'<': yield ('op', b'<<'); i += 2; continue
            j = c.find(b'>', i); yield ('str', c[i:j + 1]); i = j + 1; continue
        if ch == b'>' and c[i + 1:i + 2] == b'>': yield ('op', b'>>'); i += 2; continue
        if ch in (b'[', b']', b'{', b'}'): yield ('op', ch); i += 1; continue
        j = i + 1
        if ch == b'/':
            while j < n and c[j:j + 1] not in (b' ', b'\t', b'\r', b'\n', b'\x0c', b'\x00') and c[j] not in DELIM: j += 1
            yield ('name', c[i:j]); i = j; continue
        while j < n and c[j:j + 1] not in (b' ', b'\t', b'\r', b'\n', b'\x0c', b'\x00') and c[j] not in DELIM: j += 1
        t = c[i:j]
        if re.fullmatch(rb'[+-]?(\d+\.?\d*|\.\d+)', t): yield ('num', t)
        else: yield ('op', t)
        i = j

def mul(a, b):
    return (a[0] * b[0] + a[1] * b[2], a[0] * b[1] + a[1] * b[3],
            a[2] * b[0] + a[3] * b[2], a[2] * b[1] + a[3] * b[3],
            a[4] * b[0] + a[5] * b[2] + b[4], a[4] * b[1] + a[5] * b[3] + b[5])

I = (1, 0, 0, 1, 0, 0)
TSTATE = {b'Tf', b'Tc', b'Tw', b'Tz', b'TL', b'Ts', b'Tr', b'gs', b'rg', b'RG', b'g', b'G', b'k', b'K', b'cs', b'CS', b'sc', b'SC', b'scn', b'SCN', b'w'}
PATH = {b'm', b'l', b'c', b'v', b'y', b'h', b're'}
PAINT = {b'S', b's', b'f', b'F', b'f*', b'B', b'B*', b'b', b'b*', b'n'}

def filter_y(c, H, y0, y1):
    """c: 내용 바이트, H: 쪽 높이, y0~y1: 남길 범위(위에서 잰 쪽 좌표). → 새 내용 바이트"""
    out = []; ops = []          # 연산자 하나의 피연산자 토큰들(원문)
    ctm = I; stack = []
    tlm = I; tl = 0.0
    arr = 0
    tbuf = None; drew = False
    clip = (-1e9, 1e9)
    pbuf = []; pmin = [1e9, -1e9]; pclip = [False]
    for kind, t in tokens(c):
        if kind == 'op' and t in (b'[',):
            arr += 1; ops.append(t); continue
        if kind == 'op' and t == b']':
            arr -= 1; ops.append(t); continue
        if arr or kind != 'op' or t in (b'<<', b'>>'):
            ops.append(t); continue
        nums = []
        for o in ops:
            try: nums.append(float(o))
            except Exception: pass
        keep = True
        if t in PATH:
            pbuf.append(b' '.join(ops + [t]))
            pts = nums[-6:] if t in (b'c',) else nums[-4:] if t in (b'v', b'y') else nums[-2:] if t in (b'm', b'l') else []
            if t == b're' and len(nums) >= 4:
                x, yy, w, h = nums[-4:]; pts = [x, yy, x + w, yy + h]
            for k in range(0, len(pts) - 1, 2):
                py = H - (pts[k] * ctm[1] + pts[k + 1] * ctm[3] + ctm[5])
                pmin[0] = min(pmin[0], py); pmin[1] = max(pmin[1], py)
            ops = []; continue
        if t in (b'W', b'W*'):
            pclip[0] = True; pbuf.append(t); ops = []; continue
        if t in PAINT and pbuf:
            if pclip[0]:
                clip = (max(clip[0], pmin[0]), min(clip[1], pmin[1]))
            if pclip[0] or not (pmin[1] < y0 or pmin[0] > y1):
                out.extend(pbuf); out.append(t)
            pbuf.clear(); pmin[0], pmin[1] = 1e9, -1e9; pclip[0] = False
            ops = []; continue
        if t == b'q': stack.append((ctm, clip))
        elif t == b'Q': ctm, clip = stack.pop() if stack else (I, (-1e9, 1e9))
        elif t == b'Do' and (clip[1] < y0 or clip[0] > y1 or clip[0] > clip[1]):
            keep = False
        elif t == b'cm' and len(nums) >= 6: ctm = mul(tuple(nums[-6:]), ctm)
        elif t == b'BT': tlm = I
        elif t == b'Tm' and len(nums) >= 6: tlm = tuple(nums[-6:])
        elif t in (b'Td', b'TD') and len(nums) >= 2:
            tlm = mul((1, 0, 0, 1, nums[-2], nums[-1]), tlm)
            if t == b'TD': tl = -nums[-1]
        elif t == b'TL' and nums: tl = nums[-1]
        elif t in (b'T*', b"'", b'"'):
            tlm = mul((1, 0, 0, 1, 0, -tl), tlm)
        if t in (b'TJ', b'Tj', b"'", b'"'):
            m = mul(tlm, ctm)
            y = H - m[5]
            if not (y0 <= y <= y1):
                keep = False
                if t in (b"'", b'"'):   # 줄 옮김은 남김
                    out.append(b'T*'); ops = []; continue
        line = b' '.join(ops + [t])
        if t == b'BT':
            tbuf = [line]; drew = False
        elif tbuf is not None:
            if keep: tbuf.append(line)
            if keep and t in (b'TJ', b'Tj', b"'", b'"'): drew = True
            if t == b'ET':
                if drew: out.extend(tbuf)
                else: out.extend(x for x in tbuf if x.rsplit(b' ', 1)[-1] in TSTATE)
                tbuf = None
        elif keep:
            out.append(line)
        ops = []
    if ops: out.append(b' '.join(ops))
    return b'\n'.join(out)
