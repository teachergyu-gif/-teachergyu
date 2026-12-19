"""빌드 → 출력 → 단 아래 여백 재기 → 여백 절반을 항목 사이에 나눠 다시 빌드."""
import subprocess, json, warnings, sys
warnings.filterwarnings('ignore')
import fitz
name=sys.argv[1] if len(sys.argv)>1 else 'unit1'
BOTTOM=797.0
def run(sp):
    json.dump(sp,open('sp.json','w'))
    subprocess.run(['python3','build_docx.py',name+'.docx','sp.json'],check=True,capture_output=True)
    r=subprocess.run(['python3','topdf.py',name],capture_output=True,text=True); print(r.stdout.strip().splitlines()[-1])
def cols(page):
    d=fitz.open(name+'.pdf'); p=d[page]; L=[];R=[]
    for b in p.get_text('dict')['blocks']:
        for l in b.get('lines',[]):
            if not ''.join(s['text'] for s in l['spans']).strip(): continue
            y=l['bbox'][3]
            if y>BOTTOM+5 or y<60: continue
            (L if l['bbox'][0]<297 else R).append(y)
    return max(L),max(R)
sp={'breaks':{'2':True}}
run(sp)
l,r=cols(0); print('page1 left/right bottom',round(l),round(r))
lgap=(BOTTOM-l)/2; rgap=(BOTTOM-r)/2
sp['pgap']=round(lgap/6,1)      # 지문 문단 사이 4곳 + [A] 뒤 + 1번 앞
sp['q1']=round(lgap/6,1)
sp['q3']=sp['q4']=round(rgap/2,1)
run(sp)
l,r=cols(0); print('after: page1 left/right bottom',round(l),round(r), sp)
