"""docx -> PDF (LibreOffice). 배포용 docx는 그대로 두고, 출력용 사본에서만
1) 한글-영문 자동 간격 끔(odt 스타일 수정), 2) 어절 중간 줄바꿈이 생긴 곳 앞에 줄바꿈을 넣어 다시 출력(최대 6회)."""
import sys, os, re, json, zipfile, subprocess, tempfile, shutil, warnings
warnings.filterwarnings('ignore')
from lxml import etree
import fitz
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
name=sys.argv[1]
src=name+'.docx'
T=tempfile.mkdtemp()
PARTS=r'word/(document|header\d*|footer\d*)\.xml'

def words_of_docx(path):
    z=zipfile.ZipFile(path); ws=set()
    for n in z.namelist():
        if re.match(PARTS,n):
            root=etree.fromstring(z.read(n))
            for p in root.iter(W+'p'):
                t=''.join(x.text or '' for x in p.iter(W+'t'))
                ws|=set(t.split())
    return ws

def apply_breaks(inp,out,breaks):
    """breaks: list of (key, pos) : key = paragraph text, pos = char index where line must start."""
    zin=zipfile.ZipFile(inp); zout=zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED)
    todo={}
    for k,pos in breaks: todo.setdefault(k,set()).add(pos)
    for item in zin.infolist():
        data=zin.read(item.filename)
        if re.match(PARTS,item.filename):
            root=etree.fromstring(data)
            for e in list(root.iter(W+'wordWrap')): e.getparent().remove(e)
            for p in root.iter(W+'p'):
                ts=list(p.iter(W+'t'))
                full=''.join(x.text or '' for x in ts)
                if full not in todo: continue
                for pos in sorted(todo[full],reverse=True):
                    # pos 위치의 w:t 찾기
                    acc=0
                    for t in ts:
                        L=len(t.text or '')
                        if acc<=pos<=acc+L and (pos<acc+L or t is ts[-1]):
                            off=pos-acc; s=t.text
                            before=s[:off].rstrip(' ') if off>0 else ''
                            after=s[off:]
                            r=t.getparent()
                            t.text=before
                            t.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
                            br=etree.SubElement(r,W+'br'); r.remove(br)
                            idx=list(r).index(t)
                            r.insert(idx+1,br)
                            t2=etree.Element(W+'t'); t2.text=after; t2.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
                            r.insert(idx+2,t2)
                            if off==0:
                                # 앞 w:t 끝 공백 제거
                                k=ts.index(t)
                                if k>0 and ts[k-1].text: ts[k-1].text=ts[k-1].text.rstrip(' ')
                            break
                        acc+=L
            data=etree.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True)
        zout.writestr(item,data)
    zout.close()

def para_texts(path):
    z=zipfile.ZipFile(path); res=[]
    for n in z.namelist():
        if re.match(PARTS,n):
            root=etree.fromstring(z.read(n))
            for p in root.iter(W+'p'):
                res.append(''.join(x.text or '' for x in p.iter(W+'t')))
    return res

def lo_pdf(docx, outpdf):
    subprocess.run(['timeout','180','soffice','--headless','--convert-to','odt','--outdir',T,docx],capture_output=True)
    odt=os.path.join(T,os.path.basename(docx)[:-5]+'.odt')
    o=os.path.join(T,'o'); shutil.rmtree(o,ignore_errors=True); os.makedirs(o)
    with zipfile.ZipFile(odt) as z: z.extractall(o)
    for f in ('styles.xml','content.xml'):
        pth=os.path.join(o,f); s=open(pth,encoding='utf-8').read()
        open(pth,'w',encoding='utf-8').write(s.replace('text-autospace="ideograph-alpha"','text-autospace="none"'))
    fx=os.path.join(T,'fix.odt')
    with zipfile.ZipFile(fx,'w') as z:
        z.write(os.path.join(o,'mimetype'),'mimetype',compress_type=zipfile.ZIP_STORED)
        for root_,_,files in os.walk(o):
            for f in files:
                full=os.path.join(root_,f); rel=os.path.relpath(full,o)
                if rel!='mimetype': z.write(full,rel,compress_type=zipfile.ZIP_DEFLATED)
    subprocess.run(['timeout','180','soffice','--headless','--convert-to','pdf','--outdir',T,fx],capture_output=True)
    shutil.copy(os.path.join(T,'fix.pdf'),outpdf)

def norm(x): return re.sub(r'[\s\u2060\ufeff]','',x)
def normmap(x):
    out=[];mp=[]
    for i,c in enumerate(x):
        if not re.match(r'[\s\u2060\ufeff]',c): out.append(c); mp.append(i)
    return ''.join(out),mp
def bad_breaks(pdf, words, paras):
    d=fitz.open(pdf); found=[]
    for pn,p in enumerate(d):
        ptxt=norm(p.get_text())
        lines=[]
        for b in p.get_text('dict')['blocks']:
            for l in b.get('lines',[]):
                t=''.join(s['text'] for s in l['spans'])
                if t.strip(): lines.append((l['bbox'],t))
        for k in range(len(lines)-1):
            (ba,a),(bb,b)=lines[k],lines[k+1]
            if not (0<bb[1]-ba[1]<22 and abs(bb[0]-ba[0])<60): continue
            if not a.split() or not b.split(): continue
            la=a.split()[-1]; fb=b.split()[0]
            if a.endswith(' ') or b.startswith(' '): continue
            na=norm(a); nb=norm(b)[:8]; key=na+nb
            prev=None
            if k>0:
                (bp,pa)=lines[k-1]
                if 0<ba[1]-bp[1]<22 and abs(ba[0]-bp[0])<60: prev=norm(pa)
            cands=[]
            for pt in paras:
                npt,mp=normmap(pt)
                if prev is not None:
                    j=npt.find(prev+key)
                    if j>=0: cands.append((pt,npt,mp,j+len(prev))); continue
                if npt.startswith(key): cands.append((pt,npt,mp,0))
            strict=[c for c in cands if c[1] in ptxt] or [c for c in cands if c[1][:60] in ptxt]
            for pt,npt,mp,i in (strict or cands):
                endi=mp[i+len(na)-1]              # 줄 끝 글자의 원문 위치
                if endi+1<len(pt) and not pt[endi+1].isspace():   # 원문에서 띄어쓰기가 아닌 곳에서 줄이 나뉨
                    pos=mp[i+len(na)-len(norm(la))]
                    found.append((pt,pos,pn+1,la,fb))
    return found

words=words_of_docx(src); paras=para_texts(src)
breaks=[]; cur=src
for it in range(14):
    work=os.path.join(T,f'w{it}.docx')
    apply_breaks(src,work,[(k,p) for k,p in breaks])
    lo_pdf(work, name+'.pdf')
    bad=bad_breaks(name+'.pdf',words,para_texts(src))
    unres=[b for b in bad if b[0] is None]
    # 문단마다 가장 앞의 것 하나만(뒤쪽은 앞 줄바꿈으로 배치가 바뀌므로 다음 회차에 다시 잼)
    first={}
    for b in bad:
        if b[0] is None or (b[0],b[1]) in breaks: continue
        if b[0] not in first or b[1]<first[b[0]]: first[b[0]]=b[1]
    new=list(first.items())
    print(f'pass {it}: {len(bad)} mid-word breaks ({len(unres)} unresolved)', [(b[2],b[3],b[4]) for b in bad][:8])
    if not new: break
    breaks+=new
json.dump({'remaining':[(b[2],b[3],b[4]) for b in bad],'applied':[(k[max(0,p-25):p]+'|'+k[p:p+10]) for k,p in breaks]},open(name+'_breaks.json','w'),ensure_ascii=False,indent=0)
shutil.rmtree(T)
