import pymupdf as fitz, sys, json, re
def page_lines(p, thr=2.5):
    rd=p.get_text('rawdict')
    out=[]
    for b in rd['blocks']:
        for l in b.get('lines',[]):
            chars=[]
            for s in l['spans']:
                for c in s['chars']:
                    chars.append((c['bbox'],c['c'],s['size'],s['font'],s['flags']))
            if not chars: continue
            txt=''; prev=None
            for bb,c,sz,fn,fl in chars:
                if prev is not None and c!=' ' and prev[1]!=' ':
                    gap=bb[0]-prev[0][2]
                    if gap>thr*sz/11.2: txt+=' '
                txt+=c; prev=(bb,c)
            x0=min(c[0][0] for c in chars); y0=min(c[0][1] for c in chars)
            x1=max(c[0][2] for c in chars); y1=max(c[0][3] for c in chars)
            out.append(dict(x0=x0,y0=y0,x1=x1,y1=y1,t=txt,sz=chars[0][2],font=chars[0][3]))
    return out
if __name__=='__main__':
    d=fitz.open(sys.argv[1]); res=[]
    for i,p in enumerate(d):
        res.append(page_lines(p))
    json.dump(res,open(sys.argv[2],'w'),ensure_ascii=False)
