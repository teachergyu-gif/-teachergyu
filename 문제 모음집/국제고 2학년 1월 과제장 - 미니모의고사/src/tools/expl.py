import json, re, sys
CIRC = '①②③④⑤'
def quick(R, p0, p1):
    ans = {}
    for pg in range(p0, p1 + 1):
        for l in R[str(pg)]['lines']:
            for m in re.finditer(r'(\d+) ([①-⑤])', l['t']):
                ans.setdefault(int(m.group(1)), m.group(2))
    return ans
def parse(R, p0, p1):
    L = []
    for pg in range(p0, p1 + 1):
        for l in R[str(pg)]['lines']:
            if l['y0'] < 120 or l['y0'] > 1045: continue
            if not (9.5 <= l['sz'] <= 11.2): continue
            if 'Type3' in l['font'] or 'NanumSquareRound' in l['font']: continue
            l = dict(l); l['pg'] = pg; L.append(l)
        # 열 순서
    L.sort(key=lambda l: (l['pg'], l['col'], l['y0']))
    out = {}; cur = None; para = None
    for l in L:
        lx = 80.0 if l['col'] == 0 else 396.0
        m = re.match(r'^(\d+)\.\s*([①-⑤])\s*$', l['t'])
        if m and abs(l['x0'] - lx) < 2:
            cur = dict(no=int(m.group(1)), ans=m.group(2), paras=[], pg=l['pg']); out[cur['no']] = cur; para = None; continue
        if cur is None: continue
        if abs(l['x0'] - lx) < 2 or para is None:
            para = [l['t']]; cur['paras'].append(para)
        else:
            para.append(l['t'])
    return out
if __name__ == '__main__':
    pass
