"""원본 수정 (fixlog). runs 단위 텍스트 치환."""
import re
LOG=[]
def _sub_runs(runs, fn):
    out=[]
    for t,f in runs:
        if 'num' in f or 'sub' in f: out.append([t,f]); continue
        out.extend(fn(t,f))
    return out
def bx(runs, where):
    def fn(t,f):
        if 'Bx' not in t: return [[t,f]]
        LOG.append((where,'Bx → B 아래첨자 X (문제의 표기와 같게)'))
        parts=t.split('Bx'); res=[]
        for k,p in enumerate(parts):
            if k: res+= [['B',f],['X',sorted(set(f)|{'sub'})]]
            if p: res.append([p,f])
        return res
    return _sub_runs(runs, fn)
RATING=re.compile(r'(?<![A-Za-z0-9])(AAA|AA|A|BBB|BB|B)([+\-])(?![0-9])')
def ratings(runs, where):
    def fn(t,f):
        n=RATING.sub(lambda m:m.group(1)+('＋' if m.group(2)=='+' else '－'),t)
        if n!=t: LOG.append((where,'신용 등급 기호 +, - → ＋, －(지문, <보기>의 표기와 같게)'))
        return [[n,f]]
    return _sub_runs(runs, fn)
REPL=[('100bp','100 bp','단위 띄어쓰기(선지 표기와 같게)'),('㉮~㉲','㉮～㉲','물결표(발문 표기와 같게)'),
      ('시점 때보다','시점보다','<보기> 문장 그대로'),('오래 됐지만','오래됐지만','띄어쓰기'),
      ('신용 등급이 ㉯보다 크므로','신용 등급이 ㉯보다 높으므로','등급은 높다/낮다')]
def repl(runs, where):
    def fn(t,f):
        for a,b,why in REPL:
            if a in t: t=t.replace(a,b); LOG.append((where,f'{a} → {b} ({why})'))
        return [[t,f]]
    return _sub_runs(runs, fn)
def all_fix(runs, where):
    return repl(ratings(bx(runs,where),where),where)
