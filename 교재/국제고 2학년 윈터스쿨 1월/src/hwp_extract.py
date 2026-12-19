import olefile, zlib, struct, sys, json
o=olefile.OleFileIO('원본/국제고_2학년_윈터스쿨_1월_교재.hwp')
def recs(d):
    i=0
    while i<len(d):
        h,=struct.unpack_from('<I',d,i); i+=4
        tag,lvl,size=h&0x3FF,(h>>10)&0x3FF,(h>>20)&0xFFF
        if size==0xFFF: size,=struct.unpack_from('<I',d,i); i+=4
        yield tag,lvl,d[i:i+size]; i+=size
di=zlib.decompress(o.openstream('DocInfo').read(),-15)
cs=[]; faces=[]
for tag,lvl,p in recs(di):
    if tag==19: # FACE_NAME
        n,=struct.unpack_from('<H',p,1); faces.append(p[3:3+2*n].decode('utf-16le'))
    if tag==21:
        face=struct.unpack_from('<7H',p,0); base,=struct.unpack_from('<i',p,42); attr,=struct.unpack_from('<I',p,46)
        col,=struct.unpack_from('<I',p,52)
        cs.append(dict(b=bool(attr&2),i=bool(attr&1),u=(attr>>2)&3,ush=(attr>>4)&15,sup=(attr>>16)&1 or None,sp=bool(attr&(1<<15)),size=base/100,face=face[0],col=col,attr=attr))
# para shapes not needed now
def units(b):
    # list of (pos, str)
    out=[];i=0
    while i<len(b):
        c,=struct.unpack_from('<H',b,i); pos=i//2
        if c<32:
            if c in (0,10,13,24,25,26,27,28,29,30,31):
                out.append((pos,{10:'\n',30:' ',31:' ',13:''}.get(c,''))); i+=2
            elif c==9: out.append((pos,'\t')); i+=16
            else: out.append((pos,'{%d}'%c)); i+=16
        elif 0xD800<=c<0xDC00 and i+2<len(b):
            c2,=struct.unpack_from('<H',b,i+2); out.append((pos,chr(0x10000+((c-0xD800)<<10)+(c2-0xDC00)))); i+=4
        else: out.append((pos,chr(c))); i+=2
    return out
sec=sys.argv[1] if len(sys.argv)>1 else 'Section0'
d=zlib.decompress(o.openstream('BodyText/'+sec).read(),-15)
paras=[]; cur=None
for tag,lvl,p in recs(d):
    if tag==66: cur={'lvl':lvl,'text':[],'cs':[]}; paras.append(cur)
    elif tag==67: cur['text']=units(p)
    elif tag==68: cur['cs']=[struct.unpack_from('<II',p,k) for k in range(0,len(p),8)]
    elif tag==71: # CTRL_HEADER
        cid=p[:4][::-1].decode('latin1')
        paras.append({'lvl':lvl,'ctrl':cid})
def runs(pp):
    res=[]; marks=pp['cs'] or [(0,0)]
    for pos,ch in pp['text']:
        sid=[s for (q,s) in marks if q<=pos][-1]
        c=cs[sid]; key=(c['b'],c['u']>0,c['sup'],c['size'],c['col'])
        if res and res[-1][0]==key: res[-1][1]+=ch
        else: res.append([key,ch])
    return res
out=[]
for pp in paras:
    if 'ctrl' in pp: out.append({'lvl':pp['lvl'],'ctrl':pp['ctrl']}); continue
    r=runs(pp)
    out.append({'lvl':pp['lvl'],'runs':[[k[0],k[1],k[2],k[3],k[4],t] for k,t in r]})
json.dump(out,open(sec+'.json','w'),ensure_ascii=False)
print(len(out), 'faces', faces[:12])
