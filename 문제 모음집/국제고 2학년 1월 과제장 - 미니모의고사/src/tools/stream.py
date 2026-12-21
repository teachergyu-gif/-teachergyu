import json,re
def stream(R, p0, p1, H=1117):
    out=[]
    for pg in range(p0,p1+1):
        v=R[str(pg)]
        for l in v['lines']:
            if l['y0']<88 or l['y0']>1045: continue
            if l['sz']>16: continue
            if l['t'] in ('RICH ACADEMY','이재규T','R CH ACADEMY'): continue
            l=dict(l); l['pg']=pg; out.append(l)
    return out
def hdr(t):
    t2=t.replace(' ','')
    if t.startswith('[') and '다' in t2 and ('답하' in t2 or '물음' in t2):
        pre=t2.split('다')[0]
        nums=re.sub(r'[^\d～]','',pre)
        m=re.match(r'(\d+)～(\d+)',nums)
        if m: return int(m.group(1)),int(m.group(2))
    return None
