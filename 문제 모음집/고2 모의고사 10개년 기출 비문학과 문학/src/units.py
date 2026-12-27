"""시험지 → 세트(지문 조각, 문항 조각) 목록. units/<key>.json"""
import pymupdf as fitz, re, json, sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vgeom
from qext import src_of, RH, RQ
COLW = 321.8                    # 문제 은행 양식 단 너비(842 기준)
DPI = 144
def target(key, a):
    y = int(key[:4])
    if y <= 2025: return a >= 16
    return 11 <= a <= 23 or a >= 31          # 2026: 24~27(독서·작문 통합), 28~30(작문) 제외
def spans_lines(p, gut):
    W, H = p.rect.width, p.rect.height
    spans = []
    for b in p.get_text('dict')['blocks']:
        if b['type'] != 0: continue
        for l in b['lines']:
            for s in l['spans']:
                if not s['text'].strip(): continue
                x0, y0, x1, y1 = s['bbox']
                if y1 < 0.13 * H or y0 > 0.905 * H: continue
                if '━' in s['text'] or '─────' in s['text']: continue
                col = 0 if x0 < gut else 1
                spans.append([col, y0, y1, x0, x1, s['text'], s['size']])
    lines = []
    for col in (0, 1):
        ss = sorted([s for s in spans if s[0] == col], key=lambda s: ((s[1] + s[2]) / 2, s[3]))
        cur = []
        for s in ss:
            yc = (s[1] + s[2]) / 2
            if cur and abs(yc - cur[-1][0]) > 3.5:
                lines.append(mk(col, cur)); cur = []
            cur.append((yc, s))
        if cur: lines.append(mk(col, cur))
    return lines
def mk(col, cur):
    ss = sorted([s for _, s in cur], key=lambda s: s[3])
    t = ''
    for i, s in enumerate(ss):
        if i and s[3] - ss[i - 1][4] > s[6] * 0.25 and not t.endswith(' '): t += ' '
        t += s[5]
    return dict(col=col, y0=min(s[1] for s in ss), y1=max(s[2] for s in ss), x0=min(s[3] for s in ss), x1=max(s[4] for s in ss), t=t.strip(), sz=max(s[6] for s in ss))
class Ink:
    def __init__(self, d): self.d = d; self.c = {}
    def rows(self, pn, x0, x1):
        if pn not in self.c:
            pix = self.d[pn].get_pixmap(dpi=DPI, colorspace=fitz.csGRAY)
            self.c[pn] = np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w)
        a = self.c[pn]; k = DPI / 72
        return (a[:, int(x0 * k):int(x1 * k)] < 160).any(1), k
    def hdr(self, pn, H):
        """머리 가로줄 아래 y, 꼬리 가로줄 위 y(없으면 기본값)"""
        self.rows(pn, 0, 1); a = self.c[pn] < 160; k = DPI / 72
        frac = a.mean(1)
        d4 = int(4 * k)
        W_ = a.shape[1]
        def longrun(i):
            r = a[i]; best = cur = 0
            for v in r[::2]:
                cur = cur + 1 if v else 0; best = max(best, cur)
            return best * 2 / W_
        def rule(i):      # 쪽 너비 60% 이상 이어진 가는 가로선(위아래 4pt는 성김). 글자 줄, 단 안 상자 선과 구별
            return frac[i] > 0.45 and frac[max(0, i - d4)] < 0.3 and frac[min(len(frac) - 1, i + d4)] < 0.3 and longrun(i) > 0.6
        top = 0.13 * H; bot = 0.905 * H
        last = None
        for i in range(int(0.08 * H * k), int(0.17 * H * k)):
            if rule(i):
                if last is not None and i - last > 8 * k: break     # 머리 선 묶음(첫 묶음)만
                top = max(top, (i + 1) / k + 1.5); last = i
        for i in range(int(0.97 * H * k), int(0.86 * H * k), -1):
            if rule(i): bot = min(bot, i / k - 1.5)
        return top, bot
    def bbox_y(self, pn, x0, x1, ya, yb):
        r, k = self.rows(pn, x0, x1)
        i0, i1 = max(0, int(ya * k)), min(len(r), int(yb * k))
        idx = np.where(r[i0:i1])[0]
        if len(idx) == 0: return None
        return (i0 + idx[0]) / k, (i0 + idx[-1] + 1) / k
def run(key):
    d = fitz.open(src_of(key))
    pages = [i for i in range(len(d)) if d[i].rect == d[0].rect]
    W, H = d[0].rect.width, d[0].rect.height
    (l0, l1), (r0, r1) = vgeom.vcols(d)
    gut = (l1 + r0) / 2
    cols = [(l0 - 3, gut - 2), (max(r0 - 3, gut + 2), min(r1 + 12, W - 8))]   # 단 오른쪽 끝은 넉넉히(줄 끝이 조금 긴 줄이 잘리지 않게)
    vw = max(l1 - l0 + 7, r1 - r0 + 7)          # 배율은 글 너비로(잘라 낼 범위는 위처럼 넉넉히)
    scale = COLW / vw
    ink = Ink(d)
    # 단 줄 흐름
    stream = []
    for pn in pages:
        ls = spans_lines(d[pn], gut)
        # 줄 왼쪽 끝(문항 번호 자리) = 그 단의 줄 x0 최솟값 근처
        for c in (0, 1):
            cl = sorted([l for l in ls if l['col'] == c], key=lambda l: l['y0'])
            for l in cl:
                l['pn'] = pn; stream.append(l)
    # 단 왼쪽 끝(글자층 기준)
    lx = {}
    for c in (0, 1):
        xs = sorted(l['x0'] for l in stream if l['col'] == c and len(l['t']) > 12)
        lx[c] = next(x for i, x in enumerate(xs) if i + 3 < len(xs) and xs[i + 3] - x < 2.5)
    for l in stream:
        t = l['t']; l['kind'] = 'txt'; l['num'] = None
        m = RH.match(t)
        if m: l['kind'] = 'set'; l['num'] = (int(m.group(1)), int(m.group(2)))
        else:
            m = RQ.match(t)
            if m and l['x0'] < lx[l['col']] + 8 and 1 <= int(m.group(1)) <= 45: l['kind'] = 'q'; l['num'] = int(m.group(1))
        if t.startswith('※') or t.startswith('*'):
            if '확인 사항' in t.replace(' ', ' ') or '확인사항' in t: l['kind'] = 'end'; l['y0'] -= 14
            elif t.startswith('※') and l['x0'] < lx[l['col']] + 8: l['kind'] = 'pre'
    # 단위 만들기
    sets = []; cur = None; unit = None; on = False; nexpect = None
    def close_unit():
        nonlocal unit
        unit = None
    for i, l in enumerate(stream):
        k = l['kind']
        if k == 'set':
            a, b = l['num']
            if sets and on and a <= sets[-1]['b'] and a > sets[-1]['a']:
                k = 'pre'                                   # 세트 안의 작은 머리([27~28] <보기>는 …)
            else:
                on = target(key, a)
                if on:
                    cur = dict(a=a, b=b, passage=[], qs=[]); sets.append(cur)
                    unit = dict(kind='p', lines=[]); cur['passage'] = unit['lines']
                    unit['lines'].append(l); continue
                unit = None; continue
        if not on: continue
        if k == 'end': on = False; unit = None; continue
        if k == 'pre':
            unit = dict(kind='q', n=None, lines=[l]); cur['qs'].append(unit); continue
        if k == 'q':
            if l['num'] > cur['b'] or l['num'] < cur['a']:
                on = False; unit = None; continue
            if unit and unit['kind'] == 'q' and unit['n'] is None:
                unit['n'] = l['num']; unit['lines'].append(l); continue
            unit = dict(kind='q', n=l['num'], lines=[l]); cur['qs'].append(unit); continue
        if unit is not None: unit['lines'].append(l)
    # 조각(세그먼트): 같은 (쪽, 단) 줄들을 묶고, 다음 단위 시작 전까지를 잉크로 조임
    allstarts = {}
    order = [(l['pn'], l['col'], l['y0']) for l in stream]
    def starts_after(pn, col, y):
        ys = [s['y0'] for s in stream if s['pn'] == pn and s['col'] == col and s['y0'] > y + 1 and s['kind'] in ('set', 'q', 'pre', 'end')]
        return min(ys) if ys else 0.905 * H
    def segs(lines, passage=False):
        out = []
        groups = []
        for l in lines:
            if groups and groups[-1][0] == (l['pn'], l['col']): groups[-1][1].append(l)
            else: groups.append(((l['pn'], l['col']), [l]))
        for (pn, col), ls in groups:
            x0, x1 = cols[col]
            ya = ls[0]['y0'] - 4
            if ls is groups[0][1] and ls[0]['kind'] == 'txt': ya = max(0.13 * H, ls[0]['y0'] - 12)   # 단 첫머리로 이어진 조각
            yb = starts_after(pn, col, ls[-1]['y0'])
            ht, hb = ink.hdr(pn, H)
            bb = ink.bbox_y(pn, x0, x1, max(ya, ht), min(yb - 2, hb))
            if bb is None: continue
            if not passage:                                  # 맨 아래 따로 떨어진 가는 가로줄(확인 사항 상자 윗선 등)은 뺌
                r_, k_ = ink.rows(pn, x0, x1)
                i1 = int(bb[1] * k_) - 1; j = i1
                while j > 0 and r_[j]: j -= 1
                if (i1 - j) / k_ <= 2.5:
                    g = j
                    while g > 0 and not r_[g]: g -= 1
                    if (j - g) / k_ >= 8 and g / k_ > bb[0] + 5: bb = (bb[0], (g + 1) / k_)
            y0, y1 = bb[0] - 2, bb[1] + 2
            seg = dict(pn=pn, col=col, y0=round(y0, 2), y1=round(y1, 2))
            if passage:
                ink.rows(pn, x0, x1); kk = DPI / 72
                A = ink.c[pn][int(y0 * kk):int(y1 * kk), int(x0 * kk):int(x1 * kk)] < 160
                vert = A.mean(0) > 0.5                       # 조각 전체를 지나는 세로선(지문 상자 테두리)은 무시
                rr = np.zeros(ink.c[pn].shape[0], bool)
                rr[int(y0 * kk):int(y0 * kk) + A.shape[0]] = A[:, ~vert].any(1)
                br = []
                lsy = sorted(ls, key=lambda l: l['y0'])
                for a_, b_ in zip(lsy, lsy[1:]):
                    if b_['y0'] < a_['y0'] + 0.5 * a_['sz']: continue
                    ca, cb = (a_['y0'] + a_['y1']) / 2, (b_['y0'] + b_['y1']) / 2
                    band = rr[int(ca * kk):int(cb * kk)]
                    best = None; j = 0                       # 두 줄 사이에서 잉크가 전혀 없는 가장 긴 빈 줄 띠(상자 테두리·괄호선이 지나가면 없음)
                    while j < len(band):
                        if not band[j]:
                            k2 = j
                            while k2 < len(band) and not band[k2]: k2 += 1
                            if best is None or k2 - j > best[1] - best[0]: best = (j, k2)
                            j = k2
                        else: j += 1
                    if best is None or best[1] - best[0] < 2: continue
                    ym = (int(ca * kk) + (best[0] + best[1]) / 2) / kk
                    if y0 + 8 < ym < y1 - 8: br.append(round(ym, 2))
                seg['br'] = br
            out.append(seg)
        return out
    res = dict(key=key, W=W, H=H, cols=cols, scale=round(scale, 4), sets=[])
    for s in sets:
        S = dict(a=s['a'], b=s['b'], passage=segs(s['passage'], True), qs=[])
        for q in s['qs']:
            S['qs'].append(dict(n=q['n'], segs=segs(q['lines'])))
        res['sets'].append(S)
    return res
if __name__ == '__main__':
    import glob
    keys = sys.argv[1:] or sorted(f'{re.search(r"(\d{4})년 (\d+)월", f).group(1)}_{int(re.search(r"(\d{4})년 (\d+)월", f).group(2)):02d}' for f in glob.glob('zip/*.pdf'))
    os.makedirs('units', exist_ok=True)
    for k in keys:
        r = run(k)
        json.dump(r, open(f'units/{k}.json', 'w'), ensure_ascii=False)
        qn = [q['n'] for s in r['sets'] for q in s['qs']]
        print(k, r['scale'], [(s['a'], s['b'], len(s['passage']), len(s['qs'])) for s in r['sets']], 'qs', len(qn), [n for n in qn if n is None])
