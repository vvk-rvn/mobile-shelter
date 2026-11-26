# -*- coding: utf-8 -*-
import json, math, collections, sys
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Polygon, Circle, Rectangle
import ezdxf
import os
OD=sys.argv[1] if len(sys.argv)>1 else "out_LT"
FD=json.load(open(OD+"/face_data.json"))
W,D,H,c=2000,2300,2150,400
A3=(16.535,11.693)
TB="Мобільне укриття, варіант Г (ред. 5, наскрізні болти Ø11, петлі, запори, лавки) · фаски вершин + колона · 2000×2300×2150 (зовн.)"
doc=ezdxf.new("R2010",setup=True); msp=doc.modelspace()
for nm,col in [("KONTUR",7),("KARKAS",5),("LYST",8),("OTVORY",1),("ROZMIRY",3),("TEKST",7),("DVERI",3)]: doc.layers.add(nm,color=col)
DX=[0]  # зміщення розкладки в DXF

def mrect(p1,p2,w=40):
    (x1,y1),(x2,y2)=p1,p2; L=math.hypot(x2-x1,y2-y1); nx,ny=-(y2-y1)/L*w/2,(x2-x1)/L*w/2
    return [(x1+nx,y1+ny),(x2+nx,y2+ny),(x2-nx,y2-ny),(x1-nx,y1-ny)]

def dim(ax,p1,p2,off,txt=None,ang="h",fs=6.5,col="#1a1a1a"):
    (x1,y1),(x2,y2)=p1,p2
    if ang=="h":
        y=off; ax.plot([x1,x1],[y1,y],lw=.3,c=col); ax.plot([x2,x2],[y2,y],lw=.3,c=col)
        ax.annotate("",(x1,y),(x2,y),arrowprops=dict(arrowstyle="<->",lw=.4,color=col,shrinkA=0,shrinkB=0))
        ax.text((x1+x2)/2,y+12,txt or f"{abs(x2-x1):.0f}",ha="center",va="bottom",fontsize=fs,color=col)
    else:
        x=off; ax.plot([x1,x],[y1,y1],lw=.3,c=col); ax.plot([x2,x],[y2,y2],lw=.3,c=col)
        ax.annotate("",(x,y1),(x,y2),arrowprops=dict(arrowstyle="<->",lw=.4,color=col,shrinkA=0,shrinkB=0))
        ax.text(x-12,(y1+y2)/2,txt or f"{abs(y2-y1):.0f}",ha="right",va="center",fontsize=fs,rotation=90,color=col)

def frame(fig,sheet,title,scale):
    fig.text(0.015,0.985,TB,fontsize=9,va="top",weight="bold")
    fig.text(0.015,0.962,title,fontsize=12,va="top")
    fig.text(0.985,0.015,f"Лист {sheet} · масштаб {scale} (формат А3) · розміри в мм · ескіз для КД",fontsize=8,ha="right")
    fig.add_artist(Rectangle((0.008,0.008),0.984,0.984,transform=fig.transFigure,fill=False,lw=1))

def face_ax(ax,code,mode,dx=0,dy=0,dxf=True):
    f=FD[code]; ol=f["outline"]
    ax.add_patch(Polygon(ol,closed=True,fill=False,lw=1.1,ec="k"))
    if dxf: msp.add_lwpolyline([(x+dx,y+dy) for x,y in ol],close=True,dxfattribs={"layer":"KONTUR"})
    if mode=="frame":
        for p in f["panels"]:
            ax.add_patch(Rectangle((p["u0"],p["v0"]),p["u1"]-p["u0"],p["v1"]-p["v0"],fill=False,lw=.4,ls=(0,(6,3)),ec="#888"))
            ax.text((p["u0"]+p["u1"])/2,p["v0"]+(p["v1"]-p["v0"])*0.55,p["name"],ha="center",fontsize=6,color="#777",rotation=90 if p["u1"]-p["u0"]<700 and p["v1"]-p["v0"]>900 else 0)
        for m in f["members"]:
            r=m.get("poly") or mrect(m["p1"],m["p2"])
            ax.add_patch(Polygon(r,closed=True,fc="#cfdcf3",ec="#1f4f9f",lw=.5))
            if dxf: msp.add_lwpolyline([(x+dx,y+dy) for x,y in r],close=True,dxfattribs={"layer":"KARKAS"})
            if m.get("tcode") and m["L"]>250:
                cx=sum(p[0] for p in r)/len(r); cy=sum(p[1] for p in r)/len(r); vert=abs(m["p2"][1]-m["p1"][1])>abs(m["p2"][0]-m["p1"][0])
                ax.text(cx,cy,m["tcode"],fontsize=3.6,color="#1f4f9f",ha="center",va="center",rotation=90 if vert else 0)
        if f.get("hatch"):
            hz=f["hatch"]; ax.text((hz["u0"]+hz["u1"])/2,(hz["v0"]+hz["v1"])/2,"ЛЮК\n500×600",ha="center",fontsize=6.5,color="#1f7f4f")
        for e in []:
            r=mrect(e["p1"],e["p2"]); ax.add_patch(Polygon(r,closed=True,fc="#cfeedd",ec="#1f7f4f",lw=.5))
            if e.get("kind")=="hatch_member" and f.get("hatch"):
                hz=f["hatch"]; ax.text((hz["u0"]+hz["u1"])/2,(hz["v0"]+hz["v1"])/2,"ЛЮК\n500×600\n(чистий)",ha="center",fontsize=6.5,color="#1f7f4f")
            if dxf: msp.add_lwpolyline([(x+dx,y+dy) for x,y in r],close=True,dxfattribs={"layer":"DVERI"})
    else:
        for pc in f["pieces"]:
            poly=pc["poly"]; xs=[max(min(x,max(p[0] for p in ol)),min(p[0] for p in ol)) for x,_ in poly]; ys=[max(min(y,max(p[1] for p in ol)),min(p[1] for p in ol)) for _,y in poly]
            ax.add_patch(Polygon(list(zip(xs,ys)),closed=True,fill=False,lw=.7,ls="-.",ec="#b04e16"))
            if dxf: msp.add_lwpolyline([(x+dx,y+dy) for x,y in zip(xs,ys)],close=True,dxfattribs={"layer":"LYST"})
        for a,b,cc,dd in f.get("hole_rects",[]):
            c0=max(cc,0); ax.add_patch(Rectangle((a,c0),b-a,dd-c0,fill=False,ec="#1f7f4f",lw=.8))
            if dxf: msp.add_lwpolyline([(a+dx,c0+dy),(b+dx,c0+dy),(b+dx,dd+dy),(a+dx,dd+dy)],close=True,dxfattribs={"layer":"DVERI"})
            if code=="FR":
                ax.add_patch(Rectangle((a+3,3),b-a-6,dd-13,fill=False,ec="#1f7f4f",lw=.5,ls="--"))
                ax.text((a+b)/2,dd/2,"проріз у листі\n"+f"{b-a:.0f}×{dd:.0f}\nполотно дверей\n{b-a-6:.0f}×{dd-13:.0f} (пунктир)",ha="center",fontsize=6.5,color="#1f7f4f")
            else:
                ax.add_patch(Rectangle((a+3,cc+3),b-a-6,dd-cc-6,fill=False,ec="#1f7f4f",lw=.5,ls="--"))
                ax.text((a+b)/2,dd+40,f"люк: проріз у листі {b-a:.0f}×{dd-cc:.0f},\nкришка {b-a-6:.0f}×{dd-cc-6:.0f}",ha="center",fontsize=6.5,color="#1f7f4f")
        for u,v in f["holes"]:
            ax.add_patch(Circle((u,v),11,fill=False,lw=.4,ec="#c00"))
            if dxf: msp.add_circle((u+dx,v+dy),5.5,dxfattribs={"layer":"OTVORY"})
        for u,v,Dm in f.get("cutouts",[]):
            ax.add_patch(Circle((u,v),Dm,fill=False,lw=.6,ec="#06c"))
            if dxf: msp.add_circle((u+dx,v+dy),Dm/2,dxfattribs={"layer":"OTVORY"})
    ax.set_aspect("equal"); ax.axis("off")

def cutlist(code_prefix=None):
    cnt=collections.Counter(); info={}
    for code,f in FD.items():
        if code_prefix and not code.startswith(code_prefix): continue
        for m in f["members"]:
            k=m.get("tcode") or str(m["L"]); cnt[k]+=1; info[k]=(m["L"],m.get("a0",0),m.get("a1",0))
    return sorted(((k,cnt[k],info[k]) for k in cnt),key=lambda z:-z[2][0])
def face_sheet(pdf,sheet,code,scale_lbl,extra_dims):
    f=FD[code]; L,Hf=f["L"],f["H"]
    fig=plt.figure(figsize=A3); frame(fig,sheet,f["title"],scale_lbl)
    for k,(mode,ttl) in enumerate([("frame","Каркас: труба 60×40×3 (60 — поперек стіни), панелі за пунктиром"),("plate","Обшивка 5 мм: розкрій листів (штрихпунктир), отвори Ø11 під М10")]):
        ax=fig.add_axes([0.03+k*0.48,0.20,0.46,0.70])
        face_ax(ax,code,mode,dx=DX[0]+k*(L+800),dy=0)
        ax.set_title(ttl,fontsize=8.5)
        pad=330; ax.set_xlim(-pad,L+120); ax.set_ylim(-pad,Hf+130)
        dim(ax,(0,0),(L,0),-260)
        dim(ax,(0,0),(0,Hf),-260,ang="v")
        if mode=="frame":
            xs=sorted(set([p["u0"] for p in f["panels"]]+[p["u1"] for p in f["panels"]]))
            for a,b in zip(xs[:-1],xs[1:]): dim(ax,(a,0),(b,0),-130,f"{b-a:.0f}",fs=6)
            extra_dims(ax)
        else:
            ws=[]
            for pc in f["pieces"]:
                xs_=[p[0] for p in pc["poly"]]; ys_=[p[1] for p in pc["poly"]]
                ax.text((max(min(xs_),0)+min(max(xs_),L))/2,(max(min(ys_),0)+min(max(ys_),Hf))/2,pc["name"].split("_")[-1],ha="center",fontsize=6.5,color="#b04e16")
            ax.text(L/2,-150,f"отворів: {len(f['holes'])}",ha="center",fontsize=7,color="#c00")
    # таблиця відрізків
    cl=cutlist(code)
    axt=fig.add_axes([0.03,0.03,0.94,0.14]); axt.axis("off")
    def ang(a): return "" if not a else f"∠{a:g}°"
    txt="Труби 60×40×3 цієї грані (тип: довжина по осі, торці × шт; отвори й торці — у models/laser_tubes_*): "+"   ".join(f"{k}: {inf[0]:g}{ang(inf[1])}{ang(inf[2])}×{n}" for k,n,inf in cl)
    tot=sum(inf[0]*n for k,n,inf in cl)/1000
    import textwrap
    axt.text(0,0.9,"\n".join(textwrap.wrap(txt,190)),fontsize=7.5,va="top",family="DejaVu Sans")
    axt.text(0,0.12,f"Разом по грані: {sum(n for _,n,_ in cl)} труб, {tot:.1f} м. Усі різи й отвори — лазерний труборіз; стики всередині панелі — зварювання встик по торцю, між елементами — болти М10.",fontsize=7.5)
    pdf.savefig(fig); plt.close(fig); DX[0]+=2*(L+800)+800

def wall_dims(ax):
    ax.annotate("",(0,H-c),(c,H),arrowprops=dict(arrowstyle="-",lw=0))
    dim(ax,(0,H-c),(0,H),-130,f"{c}",ang="v",fs=6)
    dim(ax,(0,H),(c,H),H+60,f"{c}",fs=6)
    for v in (20,1072,2125): ax.text(-40,v,f"{v}",fontsize=5.5,ha="right",va="center",color="#1f4f9f")

def door_dims(ax):
    wall_dims(ax); dim(ax,(640,40),(1360,40),180,"проріз 720",fs=6.5,col="#1f7f4f"); dim(ax,(1450,40),(1450,1940),1520,"1900",ang="v",fs=6.5,col="#1f7f4f")

def roof_dims(ax):
    dim(ax,(0,0),(c,0),-130,f"{c}",fs=6); dim(ax,(0,0),(0,c),-130,f"{c}",ang="v",fs=6)
    ax.add_patch(Rectangle((65,D/2-30),W-130,60,fill=False,ec="#d04a10",lw=.8,ls="--")); ax.text(W/2,D/2+60,"прогон даху 100×60×4 (під каркасом)",fontsize=6,ha="center",color="#d04a10")
    ax.add_patch(Rectangle((W/2-40,D/2-40),80,80,fc="#d04a10")); ax.text(W/2+60,D/2-120,"колона 80×80×4",fontsize=6,color="#d04a10")

def floor_dims(ax):
    ax.add_patch(Rectangle((65,D/2-50),W-130,100,fill=False,ec="#d04a10",lw=.8,ls="--")); ax.text(W/2,D/2+80,"прогон підлоги 100×60×4 (лежачи)",fontsize=6,ha="center",color="#d04a10")

with PdfPages(OD+"/drawings_A3.pdf") as pdf:
    # лист 1: загальний вигляд
    fig=plt.figure(figsize=A3); frame(fig,1,"Загальний вигляд: фасад, бік, план; ізометрія","1:30")
    def outline_front(L):
        return [(0,0),(L,0),(L,H-c),(L-c,H),(c,H),(0,H-c)]
    ax=fig.add_axes([0.03,0.50,0.30,0.42]); P_=outline_front(W); ax.add_patch(Polygon(P_,fill=False,lw=1.2))
    ax.add_patch(Rectangle((640,40),720,1900,fill=False,ec="#1f7f4f",lw=1)); ax.text(1000,1000,"двері\n720×1900\n(чистий проріз)",ha="center",fontsize=7,color="#1f7f4f")
    ax.plot([0,c],[H-c,H-c],lw=.4,c="#888",ls=":"); ax.plot([c,c],[H-c,H],lw=.4,c="#888",ls=":")
    dim(ax,(0,0),(W,0),-200); dim(ax,(0,0),(0,H),-200,ang="v"); dim(ax,(W-c,H),(W,H),H+120,f"{c}"); dim(ax,(W,H-c),(W,H),W+200,f"{c}",ang="v")
    ax.set_xlim(-400,W+400); ax.set_ylim(-400,H+350); ax.set_aspect("equal"); ax.axis("off"); ax.set_title("Фасад (передня стіна)",fontsize=9)
    ax=fig.add_axes([0.35,0.50,0.32,0.42]); ax.add_patch(Polygon(outline_front(D),fill=False,lw=1.2))
    dim(ax,(0,0),(D,0),-200); dim(ax,(0,0),(0,H),-200,ang="v"); ax.set_xlim(-400,D+300); ax.set_ylim(-400,H+350); ax.set_aspect("equal"); ax.axis("off"); ax.set_title("Вигляд збоку",fontsize=9)
    ax=fig.add_axes([0.68,0.50,0.30,0.42]); oc=[(c,0),(W-c,0),(W,c),(W,D-c),(W-c,D),(c,D),(0,D-c),(0,c)]
    ax.add_patch(Rectangle((0,0),W,D,fill=False,lw=.5,ls=":")); ax.add_patch(Polygon(oc,fill=False,lw=1.2))
    for a,b in [((0,c),(c,0)),((W-c,0),(W,c)),((W,D-c),(W-c,D)),((c,D),(0,D-c))]: pass
    ax.text(W/2,D/2,"дах —\nвосьмикутник\n1200 / 1500 / 566",ha="center",fontsize=7)
    dim(ax,(0,0),(W,0),-200); dim(ax,(0,0),(0,D),-200,ang="v"); dim(ax,(c,D),(W-c,D),D+150,f"{W-2*c}"); dim(ax,(W,c),(W,D-c),W+200,f"{D-2*c}",ang="v")
    ax.set_xlim(-400,W+400); ax.set_ylim(-400,D+350); ax.set_aspect("equal"); ax.axis("off"); ax.set_title("План (вигляд зверху)",fontsize=9)
    try:
        img=plt.imread(OD+"/iso_xray.png"); ax=fig.add_axes([0.02,0.05,0.40,0.42]); ax.imshow(img); ax.axis("off"); ax.set_title("Ізометрія (напівпрозоро)",fontsize=9)
        img=plt.imread(OD+"/iso_ext.png"); ax=fig.add_axes([0.40,0.05,0.28,0.42]); ax.imshow(img); ax.axis("off"); ax.set_title("Зовні",fontsize=9)
    except Exception as e: print("no iso",e)
    spec=open(OD+"/spec.txt").read() if os.path.exists(OD+"/spec.txt") else ""
    fig.text(0.70,0.44,spec,fontsize=7.5,va="top",family="DejaVu Sans")
    pdf.savefig(fig); plt.close(fig)
    face_sheet(pdf,2,"FR","1:20",door_dims)
    face_sheet(pdf,3,"BK","1:20",wall_dims)
    def side_dims(ax):
        wall_dims(ax); hz=FD["LT"].get("hatch")
        if hz:
            dim(ax,(hz["u0"],hz["v0"]),(hz["u1"],hz["v0"]),hz["v0"]-90,"500",fs=6.5,col="#1f7f4f")
            dim(ax,(hz["u1"],hz["v0"]),(hz["u1"],hz["v1"]),hz["u1"]+90,"600",ang="v",fs=6.5,col="#1f7f4f")
            dim(ax,(hz["u1"],0),(hz["u1"],hz["v0"]),hz["u1"]+170,f"{hz['v0']:.0f}",ang="v",fs=6.5,col="#1f7f4f")
            ax.text(hz["u0"],hz["v1"]+260,"Люк у панелі біля прогону: зліва — P2H, справа — та сама панель у позиції P3.\nПанелі P2/P3 (580 мм) взаємозамінні: глуха ↔ з люком.",fontsize=6.5,color="#1f7f4f")
    face_sheet(pdf,4,"LT","1:22 (права — дзеркально, люк переставляється)",side_dims)
    face_sheet(pdf,5,"RF","1:22",roof_dims)
    face_sheet(pdf,6,"FL","1:22",floor_dims)
    # лист 7: кутова фаска і вузли
    fig=plt.figure(figsize=A3); frame(fig,7,"Кутова фаска вершини (4 шт.), стіна в зоні фаски, колона","1:8 / 1:20")
    for k,mode in enumerate(("frame","plate")):
        ax=fig.add_axes([0.03+k*0.25,0.45,0.23,0.45]); face_ax(ax,"T1",mode,dx=DX[0]+k*900)
        f=FD["T1"]; Lt=f["L"]; ht=f["H"]
        dim(ax,(0,0),(Lt,0),-90); ax.set_xlim(-120,Lt+60); ax.set_ylim(-160,ht+60)
        ax.set_title("Каркас фаски" if k==0 else "Лист фаски 5 мм",fontsize=8.5)
    fig.text(0.03,0.42,f"Фаска — рівносторонній трикутник: сторона {c*math.sqrt(2):.0f} мм, висота {c*math.sqrt(6)/2:.0f} мм;\n"
             f"катети вздовж ребер паралелепіпеда {c} мм. Нормаль (−1,−1,1)/√3, нахил до горизонту 54,7°.\n"
             "Рама — три труби 60×40×3 на вус 60° (різ під 30° до осі труби), відступ 33,6 мм від ребер:\n"
             "внутрішні грані труби рами та діагоналі стіни/даху сходяться в одну лінію.\n"
             "Кріплення до діагоналей — кутики 50×50×5 зі зрізом торця 35,3° (6 шт. на фаску): приварені до рами фаски,\n"
             "до діагоналі стіни/даху — наскрізний болт М10×90 крізь лист обшивки (головка зовні).\n"
             "Краї листів стін і даху біля фаски підрізані на 9 мм: V-канавка під шов або герметик.",fontsize=8,va="top")
    ax=fig.add_axes([0.53,0.45,0.45,0.45]); face_ax(ax,"FR","frame",dxf=False); ax.set_xlim(0,900); ax.set_ylim(1300,2200); ax.set_title("Фрагмент: лівий верхній кут передньої стіни (діагональ фаски)",fontsize=8.5)
    ax.plot([0,c],[H-c,H],c="k",lw=1); ax.text(80,H-c+190,"лінія фаски",fontsize=7,rotation=45)
    ax=fig.add_axes([0.53,0.05,0.45,0.35]); ax.set_title("Колона та прогони (розріз по осі колони, уздовж ширини)",fontsize=8.5)
    ax.add_patch(Polygon([(0,0),(W,0),(W,H-c),(W-c,H),(c,H),(0,H-c)],fill=False,lw=.8))
    ax.add_patch(Rectangle((65,5),W-130,60,fc="#f3c9b5",ec="#d04a10")); ax.add_patch(Rectangle((65,1985),W-130,100,fc="#f3c9b5",ec="#d04a10"))
    ax.add_patch(Rectangle((W/2-40,75),80,1900,fc="#f3c9b5",ec="#d04a10")); ax.add_patch(Rectangle((W/2-100,65),200,10,fc="#d04a10")); ax.add_patch(Rectangle((W/2-100,1975),200,10,fc="#d04a10"))
    for x in (65,W-125): ax.add_patch(Rectangle((x,1977),60,8,fc="#333"))
    ax.text(W/2+70,900,"колона 80×80×4\nL = 1900",fontsize=7); ax.text(150,2110,"прогон даху 100×60×4, L = 1870",fontsize=7); ax.text(150,90,"прогон підлоги 100×60×4 (лежачи), L = 1870",fontsize=7)
    ax.text(80,1880,"опорний кутик 80×80×8",fontsize=6.5)
    dim(ax,(0,0),(W,0),-150); dim(ax,(0,0),(0,H),-150,ang="v"); ax.set_xlim(-300,W+100); ax.set_ylim(-300,H+100); ax.set_aspect("equal"); ax.axis("off")
    ax=fig.add_axes([0.03,0.05,0.45,0.33]); ax.axis("off"); ax.set_title("Профнастил внутрішнього облицювання (переріз, 2:1)",fontsize=8.5)
    xs=[];ys=[]
    for i in range(4):
        b=i*120; xs+= [b,b+50,b+60,b+110,b+120]; ys+=[0,0,20,20,0]
    ax.plot(xs,ys,c="k",lw=1.4); ax.set_xlim(-30,500); ax.set_ylim(-60,90); ax.set_aspect("equal")
    dim(ax,(0,0),(120,0),-30,"крок 120",fs=7); dim(ax,(480,0),(480,20),500,"20",ang="v",fs=7)
    ax.text(0,60,"Лист 0,45 мм, ребра вертикально на стінах; на стелі — уздовж довжини.\nКріплення саморізами до каркаса крізь пінофол 5 мм.",fontsize=7.5)
    pdf.savefig(fig); plt.close(fig)
    # лист 8: вузли
    fig=plt.figure(figsize=A3); frame(fig,8,"Вузли: стики під зварювання, болтові з'єднання, кутики фасок","—")
    for k,(fn,tt) in enumerate([("node_corner_inside.png","Кут фасад / ліва стіна / дах — вигляд зсередини (без листів), болти"),("node_angle.png","Кутик рами фаски: полиця на діагоналі (болт), зріз — на рамі фаски (зварювання)"),("node_cutouts.png","Стіна зсередини: гайки болтів листа у вирізах Ø30 профнастилу та пінофолу")]):
        try:
            img=plt.imread(os.path.join(OD,fn)); ax=fig.add_axes([0.02+k*0.325,0.40,0.31,0.52]); ax.imshow(img); ax.axis("off"); ax.set_title(tt,fontsize=8)
        except Exception as e: print("no",fn,e)
    fig.text(0.03,0.36,
        "ЗВАРНІ СТИКИ (всередині зварного елемента)\n"
        "• Довгі елементи панелі (ригелі, балки) — суцільні; стійки/поперечки впираються в їхню бічну стінку прямим торцем.\n"
        "• Діагональ фаски — суцільна, торці зрізані по краях панелі (45°); ригель і стійки впираються в неї торцем 45°.\n"
        "• Рама кутової фаски — три труби на вус 60° + 6 кутиків 50×50×5 зі зрізом 35,3° (приварені швом по зрізу).\n"
        "• Лист підлоги приварений до рами панелі підлоги (переривчастий шов) — знизу укриття немає головок болтів.\n"
        "БОЛТОВІ СТИКИ: ЛИШЕ НАСКРІЗНІ Ø11, М10 8.8 + гайка DIN 985 + 2 шайби\n"
        "• Болт проходить крізь обидві стінки кожної труби на своїй осі; технологічних Ø24, заклепкових гайок і шестигранних отворів немає.\n"
        "• Якщо пакет впирається в обшивку — болт іде й крізь лист: головка зовні, гайка всередині (дах, стіни, кути).\n"
        "• Лист 5 мм до каркаса: лист + труба (обидві стінки), М10×90. Гайки всередині — у вирізах Ø30 пінофолу та профнастилу.\n"
        "• Де головка/гайка потрапляє в заповнювач — виріз Ø30 у плиті заповнювача. Сталь ніде не підрізається.\n"
        "• Двері та люк: полотно вужче за проріз на 15 мм з кожного боку — місце під головки болтів стійок прорізу.\n"
        "• Колона: 4 болти крізь верхню пластину, прогон і балку даху (головка на даху); 4 — крізь нижню пластину та прогон підлоги\n"
        "  (головка у вирізі Ø26 листа підлоги). Прогон даху — на кутиках 80×80×8: 2 болти в стійки стіни + 2 крізь прогон і дах.\n"
        "Відомість болтів за довжинами — лист 10 і models/bolts/bolts_summary.csv; кожен болт із координатами — models/bolts/bolts_list_*.csv.",fontsize=7.6,va="top")
    try:
        img=plt.imread(os.path.join(OD,"laser_examples_fit.png")); ax=fig.add_axes([0.63,0.05,0.35,0.30]); ax.imshow(img); ax.axis("off")
        ax.set_title("Типові труби після лазера: "+open(os.path.join(OD,"laser_examples.txt")).read(),fontsize=6.5,wrap=True)
    except Exception as e: print("no laser img",e)
    pdf.savefig(fig); plt.close(fig)
    # лист 9: специфікація
    fig=plt.figure(figsize=A3); frame(fig,9,"Зведена відомість труб 60×40×3 (тип · довжина по осі · торці · к-сть)","—")
    cl=cutlist(); rows=[f"{k}  {inf[0]:>7.1f}  {inf[1]:>4g}°/{inf[2]:<4g}° ×{n:>3}" for k,n,inf in cl]
    ncol=4; per=math.ceil(len(rows)/ncol)
    for k in range(ncol):
        fig.text(0.03+k*0.24,0.92,"\n".join(rows[k*per:(k+1)*per]),fontsize=7.2,va="top",family="DejaVu Sans Mono")
    tot=sum(inf[0]*n for k,n,inf in cl)/1000
    fig.text(0.03,0.08,f"Усього труб 60×40×3: {sum(n for _,n,_ in cl)} шт, {tot:.1f} м (без колони та прогонів). Повний перелік елементів із масами — models/elements_*/assembly_list.csv.",fontsize=9)
    pdf.savefig(fig); plt.close(fig)
    # лист 10: кутик фаски (переріз) і відомість болтів
    fig=plt.figure(figsize=A3); frame(fig,10,"Кутик рами фаски (переріз поперек ребра) · відомість болтів","2:1 / —")
    ax=fig.add_axes([0.03,0.30,0.50,0.62]); ax.set_aspect("equal"); ax.axis("off")
    XDv=33.65; wT=(-1/math.sqrt(3),math.sqrt(2/3)); nT=(math.sqrt(2/3),1/math.sqrt(3))
    R=lambda x,y:(x*wT[0]+y*nT[0],x*wT[1]+y*nT[1])
    def poly(pts,**kw): ax.add_patch(Polygon(pts,closed=True,**kw))
    poly([(-XDv,-65),(140,-65),(140,-60),(-XDv,-60)],fc="#9aa0a8",ec="k",lw=.8)             # лист стіни
    poly([(0,-60),(40,-60),(40,0),(0,0)],fc="none",ec="#1f4fa0",lw=1.6); poly([(3,-57),(37,-57),(37,-3),(3,-3)],fc="none",ec="#1f4fa0",lw=.8)
    poly([R(-XDv,-65),R(140,-65),R(140,-60),R(-XDv,-60)],fc="#9aa0a8",ec="k",lw=.8)          # лист фаски
    poly([R(0,-60),R(40,-60),R(40,0),R(0,0)],fc="none",ec="#1f4fa0",lw=1.6); poly([R(3,-57),R(37,-57),R(37,-3),R(3,-3)],fc="none",ec="#1f4fa0",lw=.8)
    poly([(0,0),(40,0),(40,5),(-5*0.7071,5)],fc="#f0a040",ec="k",lw=1)                       # полиця A
    ax.plot([0,40,40,-50*0.7071,0],[0,0,50,50,0],c="#c06010",lw=1.2,ls="--")                  # полиця B (за площиною)
    ax.plot([20,20],[-65-6.4,5+12],c="k",lw=2.2); ax.add_patch(Rectangle((11,-65-6.4),18,6.4,fc="#333")); ax.add_patch(Rectangle((11,7),18,10,fc="#333"))
    ax.plot([0,R(0,0)[0]],[0,R(0,0)[1]],"k.",ms=6)
    for (x,y),t in [((60,-75),"лист стіни / даху 5 мм"),((48,-30),"діагональ 60×40×3"),((R(70,-30)[0]-40,R(70,-30)[1]),"рама фаски 60×40×3"),
                    ((45,8),"полиця A 50×5 — на діагоналі, болт"),((45,40),"полиця B — торець зрізаний 35,3°,\nшов по зрізу до рами фаски (2×40 мм, k=4)"),
                    ((24,-90),"М10×90 8.8: головка зовні, гайка DIN 985 на полиці")]:
        ax.text(x,y,t,fontsize=7.5)
    ax.text(-120,-130,"Кутик 50×50×5 (Ст3/S235), заготовка: довжина по полиці A 40 мм, по верху полиці B 75 мм.\n"
            "Ребро кутика лежить на лінії, де сходяться внутрішні грані діагоналі та рами фаски (відступ 33,6 мм від ребра паралелепіпеда).\n"
            "6 кутиків на фаску (по 2 на сторону), полиця B — до зовнішнього кінця сторони. Кутик — частина зварного елемента CORNER_Tk.",fontsize=7.5)
    ax.set_xlim(-130,190); ax.set_ylim(-150,75)
    import csv as _csv
    try:
        rows=list(_csv.reader(open(os.path.join(OD,"bolts_summary.csv"),encoding="utf-8-sig"),delimiter=";"))
        txt="\n".join(f"{r[0]:<30} {r[1]:>4} шт.\n"+"\n".join("      · "+x.strip() for x in r[2].split(";")) for r in rows[1:])
        fig.text(0.55,0.92,"ВІДОМІСТЬ БОЛТІВ (усі наскрізні, отвори Ø11)\n\n"+txt,fontsize=7.2,va="top",family="DejaVu Sans Mono",wrap=True)
        fig.text(0.55,0.60,"Комплект: болт ISO 4017/4014 М10 8.8 + самоконтровна гайка DIN 985 + 2 шайби ISO 7089 (у вирізі листа підлоги — без шайби під головкою).\n"
                 "Довжина = пакет + 2 шайби + гайка + 2 мм. Затягування ~45 Н·м (стики — щільне затягування, не попереднє напруження).\n"
                 "Головки на зовнішніх листах виступають на 6,4 мм; за бажання — болти з напівкруглою головкою ISO 7380 (5,5 мм).",fontsize=7.5,va="top",wrap=True)
    except Exception as e: print("no bolts summary",e)
    try:
        img=plt.imread(os.path.join(OD,"node_girder_seat.png")); ax=fig.add_axes([0.56,0.05,0.42,0.45]); ax.imshow(img); ax.axis("off")
        ax.set_title("Прогон даху на опорному кутику: болти крізь стійки стіни та крізь прогон + балку даху",fontsize=8)
    except Exception as e: print("no seat img",e)
    pdf.savefig(fig); plt.close(fig)
    # лист 11: двері та люк — петлі, запори, ручки; лавки
    fig=plt.figure(figsize=A3); frame(fig,11,"Двері та люк: петлі з «млинців», запори з обох боків, ручки · лавки","1:1 / —")
    for k,(fn,tt,box) in enumerate([("door_outside.png","Двері зовні: 3 петлі, ручка, 2 запори",[0.02,0.50,0.22,0.43]),
                                    ("node_hinge.png","Петля: 8 «млинців» 5 мм, вісь Ø16, пластини на болтах",[0.25,0.50,0.24,0.43]),
                                    ("node_latch_in.png","Запор зсередини: важіль, язик за відповідною планкою, захисна пластина",[0.50,0.50,0.24,0.43]),
                                    ("interior.png","Інтер'єр: 2 лавки вздовж бічних стін",[0.75,0.50,0.23,0.43])]):
        try:
            img=plt.imread(os.path.join(OD,fn)); ax=fig.add_axes(box); ax.imshow(img); ax.axis("off"); ax.set_title(tt,fontsize=7.5)
        except Exception as e: print("no",fn,e)
    ax=fig.add_axes([0.03,0.06,0.30,0.38]); ax.set_aspect("equal"); ax.axis("off"); ax.set_title("«Млинець» петлі (лазер, лист 5 мм) — 42 шт.: 6 петель × 6–8",fontsize=8)
    th_=np.linspace(-math.pi/2,math.pi/2,40); prof=[(-50,-16),(0,-16)]+[(16*math.cos(t),16*math.sin(t)) for t in th_]+[(0,16),(-50,16)]
    ax.add_patch(Polygon(prof,closed=True,fill=False,lw=1.4)); ax.add_patch(Circle((0,0),8.25,fill=False,lw=1.2))
    dim(ax,(-50,-16),(16,-16),-30,"66",fs=7); dim(ax,(-50,-16),(-50,16),-62,"32",ang="v",fs=7); ax.text(-6,22,"R16",fontsize=7); ax.text(-8,-6,"Ø16,5",fontsize=6.5)
    ax.text(-62,-60,"Половина петлі = опорна пластина 5 мм (140×90 двері, 110×90 люк, 2 отв. Ø11)\n+ 4 (3) млинці, приварені торцем до пластини через один.\nМлинці двох половин чергуються, зазор 1 мм (шайба 1 мм), вісь — пруток Ø16\nз головкою Ø26, знизу шплінт. Двері — 8 млинців, люк — 6.",fontsize=7,va="top")
    ax.set_xlim(-70,40); ax.set_ylim(-110,40)
    for k_,(dx_,dy_) in enumerate(((0,-300),(120,-300))):
        pts=[(x+dx_,y+dy_) for x,y in (prof if k_==0 else [(-x,y) for x,y in prof])]
        msp.add_lwpolyline(pts,close=True,dxfattribs={"layer":"PETLI"}); msp.add_circle((dx_,dy_),8.25,dxfattribs={"layer":"PETLI"})
    fig.text(0.36,0.44,
        "ДВЕРІ (відчиняються назовні: при ударній хвилі полотно притискається до стійок прорізу)\n"
        "• 3 петлі зліва (центри на 260 / 975 / 1690 мм від низу). Вісь петлі — зовні, 21 мм від листа, між краєм листа стіни та полотна.\n"
        "• Половина петлі на стіні — 2 болти М10×90 крізь пластину, лист і крайню стійку панелі FR_P1;\n"
        "  на полотні — 2 болти М10×90 крізь пластину, лист полотна й трубу рами полотна (гайки всередині).\n"
        "• 2 запори справа (500 і 1500 мм): вісь Ø20 крізь лист і трубу рами полотна (отв. Ø21).\n"
        "  Зовні — важіль 112×25×8 і захисна пластина 70×70×5, всередині — захисна пластина 70×70×5, язик 85×30×8,\n"
        "  втулка Ø36 і важіль; внутрішній вузол кріпиться до осі болтом/штифтом М8. Пластини закривають отвір з обох\n"
        "  боків — наскрізної щілини немає. Язик заходить за відповідну планку 80×38×5 на стійці прорізу (поворот на 90° — відчинено).\n"
        "• Ручки горизонтальні Ø20, 300 мм: зовні на листі полотна, всередині на середній трубі рами.\n"
        "ЛЮК 500×600 — так само: 3 петлі по 6 млинців, 1 запор, ручки 200 мм з обох боків; переставляється зліва/справа разом із панеллю.\n"
        "ЛАВКИ 2 шт. — уздовж бічних стін: каркас труба 40×40×2 (зварний, 1800×350, 3 рами), сидіння 4 дошки 80×28,\n"
        "висота 473 мм; стоять на підлозі вільно, проходять у двері. Під люком лавка слугує сходинкою.",fontsize=7.6,va="top")
    pdf.savefig(fig); plt.close(fig)
doc.saveas(OD+"/frame_and_cutting.dxf"); print("ok")
