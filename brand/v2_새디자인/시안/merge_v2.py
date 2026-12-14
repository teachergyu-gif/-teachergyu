# 새 시안 A·B·C 문학·비문학 합본(간지 포함) 만들기
import fitz
EB="/usr/share/fonts/truetype/nanum/NanumSquareEB.ttf"; RG="/usr/share/fonts/truetype/nanum/NanumSquareR.ttf"
NAVY=(0x29/255,0x33/255,0x4A/255); BEIGE=(0xBD/255,0xA8/255,0x95/255); MUTED=(.48,.5,.55)
W,H=595.28,841.89
D=[("A","에디토리얼","명조 제목 · 가는 남색 선 · 넓은 여백","시안A_에디토리얼.pdf","비문학_시안A_에디토리얼.pdf"),
   ("B","네이비 블록","고딕 · 쪽 위 남색 띠 · 바깥 단원 꼬리표","시안B_네이비블록.pdf","비문학_시안B_네이비블록.pdf"),
   ("C","베이지 노트 + 날개","고딕 · 바깥 베이지 날개(어휘·개념·빠른 정답)","시안C_베이지노트.pdf","비문학_시안C_베이지노트.pdf")]
out=fitz.open(); toc=[]
for k,name,desc,lit,non in D:
    pg=out.new_page(width=W,height=H)
    pg.insert_font(fontname="eb",fontfile=EB); pg.insert_font(fontname="rg",fontfile=RG)
    pg.draw_rect(fitz.Rect(0,0,W,H),color=None,fill=(0.965,0.95,0.925))
    pg.draw_rect(fitz.Rect(56,300,56+70,370),color=None,fill=NAVY)
    pg.insert_text((56+22 if k!="C" else 56+21,350),k,fontsize=40,fontname="eb",color=(1,1,1))
    pg.insert_text((56,420),f"시안 {k} · {name}",fontsize=26,fontname="eb",color=NAVY)
    pg.insert_text((56,450),desc,fontsize=12,fontname="rg",color=MUTED)
    pg.draw_line((56,480),(W-56,480),color=BEIGE,width=1.2)
    n_lit=len(fitz.open(lit)); n_non=len(fitz.open(non))
    pg.insert_text((56,505),f"문학 「진달래꽃」 {n_lit}쪽 (표지 · 작품 정리 · 실전 문제 · 해설)",fontsize=11,fontname="rg",color=NAVY)
    pg.insert_text((56,525),f"비문학 「공공재와 무임승차」 {n_non}쪽 (지문 분석 · 실전 문제 · 해설)",fontsize=11,fontname="rg",color=NAVY)
    pg.insert_text((56,H-56),"RICH ACADEMY  |  이재규T  —  교재 디자인 v2 시안",fontsize=9,fontname="eb",color=MUTED)
    toc.append([1,f"시안 {k} · {name}",len(out)])
    toc.append([2,"문학",len(out)+1]); out.insert_pdf(fitz.open(lit))
    toc.append([2,"비문학",len(out)+1]); out.insert_pdf(fitz.open(non))
out.set_toc(toc); out.save("새디자인_시안A·B·C_문학·비문학.pdf",garbage=4,deflate=True)
print(len(out))
