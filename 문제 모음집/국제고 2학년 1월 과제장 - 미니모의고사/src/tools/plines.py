"""지문 조각의 보이는 줄(B.json/M.json, 같은 높이 조각 합침)"""
import json
M = '/tmp/claude-0/s/210105667323/scratchpad/mg/'
L = {'B': json.load(open(M + 'B.json')), 'M': json.load(open(M + 'M.json'))}
def lines(bk, s):
    x0, x1 = (40, 384) if s['col'] == 0 else (388, 735)
    ls = [l for l in L[bk][str(s['pg'])]['lines'] if x0 <= l['x0'] < x1 and s['y0'] - 1 <= l['y0'] and l['y1'] <= s['y1'] + 1]
    ls.sort(key=lambda l: (round((l['y0'] + l['y1']) / 2), l['x0']))
    out = []
    for l in ls:
        if out and abs((l['y0'] + l['y1']) / 2 - (out[-1]['y0'] + out[-1]['y1']) / 2) < 3:
            o = out[-1]
            o['t'] = o['t'] + ' ' + l['t'] if l['x0'] > o['x1'] + 2 else o['t'] + l['t']
            o['x1'] = max(o['x1'], l['x1']); o['y0'] = min(o['y0'], l['y0']); o['y1'] = max(o['y1'], l['y1'])
        else: out.append(dict(l))
    return out
