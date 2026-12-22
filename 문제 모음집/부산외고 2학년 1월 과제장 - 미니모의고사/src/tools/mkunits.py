import sys,json; sys.path.insert(0,'/tmp/claude-0/s/210105667323/scratchpad/mg/tools'); sys.path.insert(0,'/tmp/claude-0/s/210105667323/scratchpad/mg')
import pymupdf as fitz
from seg import segment
from sel import plan
M='/tmp/claude-0/s/210105667323/scratchpad/mg/'
docs={'B':fitz.open(M+'in/bimun.pdf'),'M':fitz.open(M+'in/munhak.pdf')}
Rs={'B':json.load(open(M+'B.json')),'M':json.load(open(M+'M.json'))}
sets={'B':json.load(open(M+'bsets.json')),'M':json.load(open(M+'msets.json'))}
LAST={'B':125,'M':196}
ALL={}
for r in plan():
    for key in ('bi','po','pr'):
        bk,(a,b),gen=r[key]
        ss=sets[bk]; k=next(i for i,s in enumerate(ss) if (s['a'],s['b'])==(a,b))
        st=ss[k]['pg']; last=ss[k+1]['pg'] if k+1<len(ss) else LAST[bk]
        ALL[f'{bk}{a}']=segment(docs[bk],Rs[bk],st,a,b,last)
# 문항 조각 아래에 글자로 뽑히지 않은 그림·표(잉크)가 다음 조각 앞까지 있으면 포함(예: B103 학습지 표)
import numpy as np
from seg import rows, SC, COLX
occ={}
for k,us in ALL.items():
    for ui,u in enumerate(us):
        for si,s in enumerate(u['strips']): occ.setdefault((k[0],s['pg'],s['col']),[]).append((s['y0'],s['y1'],k,ui,si))
for (b,pg,col),L in occ.items():
    L.sort()
    r=rows(docs[b],pg,col,COLX[col][0]+3,COLX[col][1]-3)
    for i,(y0,y1,k,ui,si) in enumerate(L):
        nxt=L[i+1][0] if i+1<len(L) else 1044.0
        seg=r[int((y1+0.5)*SC):int((nxt-0.5)*SC)]
        if seg.sum()>3:
            ys=np.nonzero(seg)[0]
            ALL[k][ui]['strips'][si]['y1']=round(min(nxt-0.5, y1+ys[-1]/SC+2.5),1)
            print('extend',k,ui,y1,'->',ALL[k][ui]['strips'][si]['y1'])
json.dump(ALL,open(M+'units.json','w'),ensure_ascii=False)
print(len(ALL))
