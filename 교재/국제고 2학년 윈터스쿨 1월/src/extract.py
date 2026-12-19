"""Section0.json -> unit 1 content model (unit1.json). Runs: [text, flags] flags in 'b','u','sub','box','num'."""
import json, re, sys
D=json.load(open('Section0.json'))
def P(i): return D[i]
def raw(i): return ''.join(r[5] for r in D[i].get('runs',[]))
def conv(i, drop_bold=False, base=None):
    out=[]
    runs=D[i]['runs']
    sizes=[r[3] for r in runs if r[5].strip()]
    if base is None and sizes:
        from collections import Counter
        c=Counter()
        for r in runs: c[r[3]]+=len(r[5])
        base=c.most_common(1)[0][0]
    for b,u,sup,size,col,t in runs:
        f=set()
        if b and not drop_bold: f.add('b')
        if u: f.add('u')
        if sup: f.add('sub')
        if size!=base and re.fullmatch(r'\d+',t.strip() or 'x') and not sup: f.add('num'); t=t.strip()
        out.append([t,sorted(f)])
    return out
def clean(runs, box_term=None):
    # replace {11} with boxed term, collapse spaces, merge
    res=[]
    for t,f in runs:
        if '{11}' in t:
            parts=t.split('{11}')
            for k,pt in enumerate(parts):
                if k>0 and box_term: res.append([box_term,sorted(set(f)|{'box'})])
                if pt: res.append([pt,f])
            continue
        res.append([t,f])
    m=[]
    for t,f in res:
        t=re.sub(r'(?<=\S) {2,}(?=\S)',' ',t)
        if m and m[-1][1]==f: m[-1][0]+=t
        else: m.append([t,f])
    # strip ends
    if m: m[0][0]=m[0][0].lstrip(); m[-1][0]=m[-1][0].rstrip()
    return [x for x in m if x[0]]
U={}
BT='CDS 프리미엄'
U['title']='[2019-9평] ‘CDS 프리미엄’'
U['lead']='[1～4] 다음 글을 읽고 물음에 답하시오.'
U['passage']=[clean(conv(83),BT),clean(conv(86)),clean(conv(87)),clean(conv(88)),clean(conv(95))]
U['bracketA']=3   # 4문단 index
def q(stem, choices, **kw):
    return dict(stem=stem, choices=choices, **kw)
U['questions']=[
 q(clean(conv(97)), [clean(conv(i)) for i in range(98,103)]),
 q(clean(conv(110)), [clean(conv(i)) for i in range(111,116)]),
 q(clean(conv(123),BT), None, short=['㉮','㉯','㉰','㉱','㉲'],
   bogi=dict(text=[clean(conv(134))], table=[[raw(137)+' '+raw(138), raw(139)+' '+raw(140), raw(141).strip()+' '+raw(142)]]+[[raw(143+3*k),raw(144+3*k),raw(145+3*k)] for k in range(5)])),
 q(clean(conv(159)), [clean(conv(i)) for i in range(172,177)], bogi=dict(text=[clean(conv(168))], note='* bp : 1 bp는 0.01%와 같음.')),
]
# vocab
U['vocab']=[raw(i).replace('•','').strip() for i in (182,190,198,206,214,223,231)]
# think-aloud 242..402
ta=[]
i=242
while i<=402:
    p=D[i]
    if 'ctrl' in p or not p.get('runs') or not raw(i).strip() or (p['lvl']>0): i+=1; continue
    t=raw(i).strip()
    if re.fullmatch(r'<\d문단>',t): ta.append(dict(k='para',t=t))
    elif t.startswith('※'): ta.append(dict(k='tip',runs=clean(conv(i,drop_bold=True))))
    elif t=='{11}' and i==262: ta.append(dict(k='tipbox',runs=clean(conv(264,drop_bold=True))))
    elif D[i]['runs'][0][0] and ('“' in t):
        ta.append(dict(k='quote',runs=clean(conv(i,drop_bold=True))))
    else:
        r=conv(i)
        ta.append(dict(k='sent',runs=clean(r,BT)))
    i+=1
U['think']=ta
# explanations
def rate(start):
    vals=[raw(start+7+k) for k in range(5)]
    return vals
def blk(rows):
    out=[]
    for i in rows:
        t=raw(i).strip()
        if t.startswith('[지문') or t.startswith('[<보기>'):
            m=re.match(r'\[(지문|<보기>)\s+근거(<[^>]*>)?\]\s*',t)
            r=conv(i); 
            # drop label text from runs
            lab=m.group(0); acc=0; rr=[]
            for tt,f in r:
                if acc<len(lab):
                    take=min(len(tt),len(lab)-acc); acc+=take; tt=tt[take:]
                    if not tt: continue
                rr.append([tt,f])
            out.append(dict(k='ground',label='[%s 근거%s]'%(m.group(1),m.group(2) or ''),runs=clean(rr)))
        elif t.startswith('[해설]'):
            out.append(dict(k='exp',runs=clean([[x[0].replace('[해설]','',1) if j==0 else x[0],x[1]] for j,x in enumerate(conv(i))])))
        elif t.startswith('※'):
            out.append(dict(k='note',runs=clean(conv(i))))
        elif re.match(r'[①-⑤]',t):
            out.append(dict(k='choice',runs=clean(conv(i))))
        else:
            out.append(dict(k='line',runs=clean(conv(i))))
    return out
E=[]
E.append(dict(n=1,ans='②',rate=[raw(421+k) for k in range(5)],blocks=[blk([429,430,431]),blk([434,435,436]),blk([439,440,441]),blk([444,445,446]),blk([449,450,451])]))
E.append(dict(n=2,ans='④',rate=[raw(468+k) for k in range(5)],blocks=[blk([476,477,478,479,480]),blk([483,484,485]),blk([488,489,490])]))
E.append(dict(n=3,ans='②',rate=[raw(500+k) for k in range(5)],bogi=3,blocks=[blk([540,541,542])]))
E.append(dict(n=4,ans='③',rate=[raw(561+k) for k in range(5)],bogi=4,check=blk(range(579,587)),blocks=[blk([590,591,592,593]),blk([596,597,598,599]),blk([602,603,604,605]),blk([608,609,610,611]),blk([614,615,616,617,618])]))
U['exp']=E
U['bogi4_numbered']=clean(conv(574))
json.dump(U,open('unit1.json','w'),ensure_ascii=False,indent=1)
print('ok')
