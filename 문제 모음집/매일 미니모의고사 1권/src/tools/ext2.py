import pymupdf as fitz, re, sys, json
FL=fitz.TEXTFLAGS_RAWDICT & ~fitz.TEXT_MEDIABOX_CLIP
TOK=re.compile(rb'/[^\s/\[\]()<>]+|[-+]?\d*\.\d+|[-+]?\d+|[A-Za-z*\'"]+')
def parse_dos(c):
    st=[]; ctm=(1,0,0,1,0,0); clip=None; path=[]; nums=[]; out=[]
    for m in TOK.finditer(c):
        t=m.group()
        if t[:1]==b'/' : nums.append(t[1:].decode('latin1')); continue
        try: nums.append(float(t)); continue
        except: pass
        op=t.decode()
        if op=='q': st.append((ctm,clip))
        elif op=='Q': ctm,clip=st.pop() if st else ((1,0,0,1,0,0),None)
        elif op=='cm':
            a,b,cc,dd,e,f=nums[-6:]
            A,B,C,D,E,F=ctm
            ctm=(a*A+b*C, a*B+b*D, cc*A+dd*C, cc*B+dd*D, e*A+f*C+E, e*B+f*D+F)
        elif op=='re':
            x,y,w,h=nums[-4:]; path.append((x,y,w,h,ctm))
        elif op=='W': pending=True
        elif op=='n':
            if path: clip=list(path)
            path=[]
        elif op in ('f','S','B','b','s','F','f*'): path=[]
        elif op=='Do': out.append((nums[-1],ctm,clip))
        nums=[] if op not in ('W',) else nums
    return out
def form_chars(doc2, pno, name, cache):
    key=(pno,name)
    p=doc2[pno]
    xr=p.get_contents()
    doc2.update_stream(xr[0], f'q /{name} Do Q'.encode())
    for x in xr[1:]: doc2.update_stream(x,b'')
    p=doc2[pno]
    rd=p.get_text('rawdict',flags=FL)
    ch=[]
    for b in rd['blocks']:
        for l in b.get('lines',[]):
            for s in l['spans']:
                for c in s['chars']:
                    ch.append(dict(bb=list(c['bbox']),c=c['c'],sz=s['size'],font=s['font'],fl=s['flags'],col=s['color'],dir=l['dir'],org=list(c['origin'])))
    return ch
def page_chars(doc, doc2, pno):
    p=doc[pno]; H=p.rect.height
    c=b''.join(doc.xref_stream(x) for x in p.get_contents())
    dos=parse_dos(c)
    allc=[]
    own=re.sub(rb'/[^\s/]+\s+Do',b'',c)
    if b'BT' in own:
        p2=doc2[pno]; xr=p2.get_contents()
        doc2.update_stream(xr[0],own)
        for x in xr[1:]: doc2.update_stream(x,b'')
        rd=doc2[pno].get_text('rawdict',flags=FL)
        for b in rd['blocks']:
            for l in b.get('lines',[]):
                for s in l['spans']:
                    for cc in s['chars']:
                        allc.append(dict(bb=list(cc['bbox']),c=cc['c'],sz=s['size'],font=s['font'],fl=s['flags'],col=s['color'],dir=l['dir'],org=list(cc['origin']),layer=(999,len(allc))))
    for k,(name,ctm,clip) in enumerate(dos):
        chs=form_chars(doc2,pno,name,None)
        a,b,cc,dd,e,f=ctm
        rects=None
        if clip:
            rects=[]
            for (x,y,w,h,cm) in clip:
                # rect in coords of cm at time; assume cm == ctm when drawn (translation only)
                # convert to form space: subtract ctm translation if cm==ctm
                ox,oy=cm[4]-e, cm[5]-f
                X0,Y0=x+ox, y+oy
                rects.append((X0, H-(Y0+h), X0+w, H-Y0))
        for ch in chs:
            x0,y0,x1,y1=ch['bb']; cx,cy=(x0+x1)/2,(y0+y1)/2
            if rects is not None and not any(r[0]<=cx<=r[2] and r[1]<=cy<=r[3] for r in rects): continue
            nb=[x0+e, y0-f, x1+e, y1-f]  # translation only (a=d=1)
            ch=dict(ch); ch['bb']=nb; ch['org']=[ch['org'][0]+e, ch['org'][1]-f]; ch['layer']=(k,len(allc)); allc.append(ch)
    # hide chars overlapped by later layers
    keep=[]
    from collections import defaultdict
    g=defaultdict(list)
    for i,ch in enumerate(allc): g[(int(ch['bb'][0]//15),int(ch['bb'][1]//15))].append(i)
    for i,ch in enumerate(allc):
        if ch['c'].strip()=='' : keep.append(ch); continue
        x0,y0,x1,y1=ch['bb']; hid=False
        gx,gy=int(x0//15),int(y0//15)
        for dx in (-1,0,1):
            for dy in (-1,0,1):
                for j in g.get((gx+dx,gy+dy),()):
                    o=allc[j]
                    if o['layer']<=ch['layer'] or o['c'].strip()=='': continue
                    ix=min(x1,o['bb'][2])-max(x0,o['bb'][0]); iy=min(y1,o['bb'][3])-max(y0,o['bb'][1])
                    if ix>0.5 and iy>0.5 and ix*iy>0.45*max((x1-x0)*(y1-y0),(o['bb'][2]-o['bb'][0])*(o['bb'][3]-o['bb'][1])): hid=True;break
                if hid:break
            if hid:break
        if not hid: keep.append(ch)
    return keep, len(dos)
def to_lines(chars, thr=2.5):
    # group by baseline: sort by (round y center), x
    chars=[c for c in chars]
    chars.sort(key=lambda c:( c['bb'][1], c['bb'][0]))
    lines=[]
    for ch in chars:
        cy=(ch['bb'][1]+ch['bb'][3])/2
        placed=False
        col=0 if (ch['bb'][0]+ch['bb'][2])/2<386 else 1
        if ch['bb'][2]<0 or ch['bb'][0]>771: continue
        for L in lines[-60:]:
            if L['col']==col and abs(L['cy']-cy)<max(2.5,ch['sz']*0.3) and L['x0']-60<ch['bb'][0]<L['x1']+60:
                L['ch'].append(ch); L['x1']=max(L['x1'],ch['bb'][2]); L['x0']=min(L['x0'],ch['bb'][0]); placed=True; break
        if not placed: lines.append(dict(col=col,cy=cy,x0=ch['bb'][0],x1=ch['bb'][2],ch=[ch]))
    out=[]
    for L in lines:
        cs=sorted(L['ch'],key=lambda c:c['bb'][0])
        t='';prev=None
        for c in cs:
            if c['c']==' ': 
                if t and not t.endswith(' '): t+=' '
                prev=c; continue
            if prev is not None and prev['c']!=' ':
                gap=c['bb'][0]-prev['bb'][2]
                if gap>thr*c['sz']/11.2: t+=' '
                elif gap<-2: pass
            t+=c['c']; prev=c
        t=t.strip()
        if t: out.append(dict(pre=[(c['c'],[round(v,2) for v in c['bb']],round(c['sz'],2),c['font'],round(c['org'][1],2)) for c in cs[:14]],col=L['col'],x0=round(L['x0'],1),y0=round(min(c['bb'][1] for c in cs),1),y1=round(max(c['bb'][3] for c in cs),1),x1=round(L['x1'],1),t=t,sz=round(cs[0]['sz'],1),font=cs[0]['font'],fl=cs[0]['fl']))
    out.sort(key=lambda l:(l['col'], l['y0'], l['x0']))
    return out
if __name__=='__main__':
    f=sys.argv[1]; doc=fitz.open(f); doc2=fitz.open(f)
    rng=range(len(doc)) if len(sys.argv)<4 else [int(x)-1 for x in sys.argv[3].split(',')]
    res={}
    for i in rng:
        ch,n=page_chars(doc,doc2,i)
        res[i+1]=dict(ndo=n,lines=to_lines(ch))
    json.dump(res,open(sys.argv[2],'w'),ensure_ascii=False)
