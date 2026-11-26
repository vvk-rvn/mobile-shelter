# -*- coding: utf-8 -*-
import os, csv, json, math, collections, sys
import cadquery as cq
import model_h as M
OUT=M.OUT; PD=os.path.join(OUT,"parts"); LZ=os.path.join(OUT,"laser_tubes"); os.makedirs(PD,exist_ok=True); os.makedirs(LZ,exist_ok=True)
# 1) загальне складання
assy=cq.Assembly(name="UKRYTIE_G")
for p in M.parts: assy.add(p["shape"],name=p["name"],color=cq.Color(*M.CAT_COL[p["cat"]]))
assy.export(os.path.join(OUT,"assembly.step"))
# 2) елементи складання
def gname(p):
    g=p["group"]; c=p["cat"]
    if c in ("tube",) and not g.startswith(("CORNER_","DOOR","HATCH")): return "FRAME_"+g
    return g
TYPES={"FRAME_":"Зварний елемент","CORNER_":"Зварний елемент","DOOR_LEAF":"Зварний елемент","HATCH_COVER":"Зварний елемент","COLUMN":"Зварний елемент",
       "GIRDER":"Деталь (труба 100x60x4)","SEAT":"Деталь (лазер + гнуття)","BRACKET":"Деталь (лазер + гнуття)","SHEET":"Лист (лазер)",
       "HINGE_":"Петля (половина, лазер + зварювання)","PIN_":"Деталь (пруток)","LATCH_":"Запор (зварний вузол)","BENCH_":"Лавка (зварна)","BENCH_L_SLATS":"Лавка: дошки","BENCH_R_SLATS":"Лавка: дошки","INFILL":"Заповнювач","DOOR_LEAF_INFILL":"Заповнювач","HATCH_COVER_INFILL":"Заповнювач","FOAM":"Облицювання","PROF":"Облицювання","VENT":"Умовний об'єм"}
def gtype(g):
    for k in sorted(TYPES,key=len,reverse=True):
        if g.startswith(k): return TYPES[k]
    return "Деталь"
DESC={"Зварний елемент":"зварна конструкція (кожна труба — окреме тіло)"}
groups=collections.OrderedDict()
for p in M.parts: groups.setdefault(gname(p),[]).append(p)
COL={"Зварний елемент":"0.16,0.42,0.80","Лист (лазер)":"0.24,0.26,0.30","Деталь (труба 100x60x4)":"0.88,0.30,0.10","Деталь (лазер + гнуття)":"0.90,0.55,0.10",
     "Заповнювач":"0.96,0.78,0.25","Облицювання":"0.93,0.93,0.90","Умовний об'єм":"0.55,0.55,0.60","Петля (половина, лазер + зварювання)":"0.18,0.18,0.20","Деталь (пруток)":"0.18,0.18,0.20","Запор (зварний вузол)":"0.18,0.18,0.20","Лавка (зварна)":"0.40,0.44,0.50","Лавка: дошки":"0.82,0.64,0.40"}
rows=[]; sig=collections.defaultdict(list)
for g,ps in groups.items():
    comp=cq.Compound.makeCompound([p["shape"] for p in ps]); fn=g+".step"; comp.exportStep(os.path.join(PD,fn))
    t=gtype(g); mass=sum(p["shape"].Volume()*M.DENS[p["cat"]] for p in ps)
    bb=comp.BoundingBox(); dims=sorted([round(bb.xlen),round(bb.ylen),round(bb.zlen)],reverse=True)
    key=(t,round(comp.Volume()/1000),tuple(dims),len(ps)); sig[key].append(g)
    d=ps[0]["desc"] if len(ps)==1 else (DESC.get(t,"")+"; "+ps[0]["desc"])
    rows.append([fn,g,t,d,ps[0]["face"] or "",len(ps),round(mass,1),"×".join(map(str,dims)),key])
tid={}
for n,(k,gs) in enumerate(sig.items()):
    for g in gs: tid[g]=(f"E{n+1:03d}",len(gs))
with open(os.path.join(PD,"assembly_list.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f,delimiter=";"); w.writerow(["Файл STEP","Елемент","Тип","Опис","Грань","Тіл у файлі","Маса, кг","Габарит, мм","Код типу","К-сть однакових","Колір RGB"])
    for r in rows: w.writerow(r[:8]+[tid[r[1]][0],tid[r[1]][1],COL.get(r[2],"0.7,0.7,0.7")])
# 3) труби для лазерного труборізу: локальна система, унікальні типи
tsig=collections.OrderedDict(); trows=[]
for s in M.TUBE_ROWS:
    pl=cq.Plane(origin=s["face"].pt(*s["p1"],s["d0"]).toTuple(),xDir=s["ax3"].toTuple(),normal=(-s["face"].n).toTuple())
    hs=collections.Counter(int(h[2]) for h in s["holes"])
    hl=tuple(sorted((round(q.x),round(q.y),round(q.z),int(h[2])) for h in s["holes"] for q in [pl.toLocalCoords(h[0])]))
    key=(round(s["L"]),s["a0"],s["a1"],round(s["shape"].Volume()/100),sum(hs.values()),hs.get(24,0),hs.get(13,0),hl)
    tsig.setdefault(key,[]).append(s)
    s["plane"]=pl
n=0
with open(os.path.join(LZ,"cut_list.csv"),"w",newline="",encoding="utf-8-sig") as f, open(os.path.join(LZ,"holes_table.csv"),"w",newline="",encoding="utf-8-sig") as fh:
    w=csv.writer(f,delimiter=";"); wh=csv.writer(fh,delimiter=";")
    w.writerow(["Тип","Файл STEP (локальні коорд.)","Довжина по осі, мм","Торець 1, ° від прямого","Торець 2, ° від прямого","Отворів (Ø11 наскрізні; у полотна дверей/люка ще Ø21 під вісь запору)","К-сть","Де стоять (елементи)"])
    wh.writerow(["Тип","Отвір №","X уздовж осі, мм","Y поперек (±20), мм","Z по висоті (0 — сторона листа, 60 — внутр.), мм","Ø, мм","Призначення"])
    for key,ss in sorted(tsig.items(),key=lambda kv:-kv[0][0]):
        n+=1; tcode=f"TR{n:03d}"; s=ss[0]; fn=f"{tcode}_L{key[0]}.step"
        loc=cq.Location(s["plane"]); s["shape"].moved(loc.inverse).exportStep(os.path.join(LZ,fn))
        w.writerow([tcode,fn,round(s["L"],1),s["a0"],s["a1"],key[4],len(ss),", ".join(x["tag"] for x in ss)])
        for i,(P3,d3,Dm,note) in enumerate(sorted(s["holes"],key=lambda h:s["plane"].toLocalCoords(h[0]).x)):
            q=s["plane"].toLocalCoords(P3); wh.writerow([tcode,i+1,round(q.x,1),round(q.y,1),round(q.z,1),Dm,note])
        for x in ss: x["tcode"]=tcode
# 4) дані для креслень і розрахунку
for code,f_ in M.FACE.items():
    for m in f_["members"]:
        sp=[s for s in M.TUBES if s["tag"]==m["tag"]][0]; m["tcode"]=sp.get("tcode","")
json.dump(M.FACE,open(os.path.join(OUT,"face_data.json"),"w"),ensure_ascii=False,default=str)
with open(os.path.join(OUT,"bom.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f,delimiter=";"); w.writerow(["Ім'я деталі","Опис","Категорія","Довжина/розмір, мм","Елемент складання","Об'єм, см3","Маса, кг"])
    for p in M.parts:
        v=p["shape"].Volume(); w.writerow([p["name"],p["desc"],p["cat"],p["extra"],gname(p),round(v/1000,1),round(v*M.DENS[p["cat"]],2)])
holes=collections.Counter(int(h[2]) for s in M.TUBES+M.BOXES for h in s["holes"])
Q=dict(tubes=len(M.TUBES),tube_types=n,tubeL=round(sum(s["L"] for s in M.TUBES)/1000,2),bolts_joint=len(M.BOLTS),
       plate_holes=sum(len(f["holes"]) for f in M.FACE.values()),tube_holes=dict(holes),
       welds=sum(2 for s in M.TUBES if s["kind"]!="box" and ("_S" in s["tag"] or "DIAG" in s["tag"] or "JAMB" in s["tag"] or "HDR" in s["tag"] or s["tag"].startswith(("DOOR_T","HATCH_T")) and s["tag"][-1] in "345") or 0)+sum(1 for s in M.TUBES if s["kind"]=="tri")*1,
       brackets=len(M.ANGLES),elements=len(groups),hw=dict(M.HW_COUNT),bolts_total=len(M.BOLTS),
       bolts_by_kind=dict(collections.Counter(b["kind"] for b in M.BOLTS)),bolts_by_len=dict(sorted(collections.Counter(b["L"] for b in M.BOLTS).items())),
       plate_cutouts=sum(len(f.get("cutouts",[])) for f in M.FACE.values()),soft_cutouts=dict(M.CUTOUTS))
json.dump(Q,open(os.path.join(OUT,"quant_h.json"),"w"),ensure_ascii=False,indent=1)
print(json.dumps(Q,ensure_ascii=False))

# 5) болти: відомість і спрощені 3D-болти (для перевірки та візуалізації)
def hexp(origin,d,r,h):
    d=d.normalized(); x=d.cross(cq.Vector(0,0,1)) if abs(d.z)<0.9 else d.cross(cq.Vector(1,0,0)); x=x.normalized(); y=d.cross(x)
    pts=[origin+x*(r*math.cos(math.radians(60*q)))+y*(r*math.sin(math.radians(60*q))) for q in range(6)]
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(cq.Wire.makePolygon(pts,close=True)),d*h)
def bolt_solid(b):
    Ph=b["head"]; d=b["dir"].normalized(); wh=b["wh"]; g=b["grip"]; L=b["L"]
    parts_=[cq.Solid.makeCylinder(5,L,Ph-d*wh,d), hexp(Ph-d*(wh+HK),d,9.2,HK)]
    if wh: parts_.append(cq.Solid.makeCylinder(10,wh,Ph-d*wh,d))
    Pn=Ph+d*g; parts_+= [cq.Solid.makeCylinder(10,2,Pn,d), hexp(Pn+d*2,d,9.2,10)]
    return parts_
HK=6.4
bsol=[]
with open(os.path.join(OUT,"bolts_list.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f,delimiter=";"); w.writerow(["Болт","Вузол","Вісь","X","Y","Z","Пакет (товщина), мм","Болт","Головка","Що стягує"])
    for b in M.BOLTS:
        w.writerow([b["id"],b["kind"],b["axis"],*[round(v,1) for v in b["p"]],b["grip"],f"M10x{b['L']} 8.8 + гайка DIN 985 + шайби",b["head_on"],", ".join(b["members"])])
        bsol.append((b,bolt_solid(b)))
with open(os.path.join(OUT,"bolts_summary.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f,delimiter=";"); w.writerow(["Болт","К-сть","Де"])
    for L,n in sorted(collections.Counter(b["L"] for b in M.BOLTS).items()):
        kinds=collections.Counter(b["kind"] for b in M.BOLTS if b["L"]==L)
        w.writerow([f"M10x{L} 8.8 ISO 4017/4014",n,"; ".join(f"{k} — {v}" for k,v in kinds.items())])
cq.Compound.makeCompound([s for _,ss in bsol for s in ss]).exportStep(os.path.join(OUT,"bolts_ref.step"))
# перевірка: болти не перетинають сталь/заповнювач/облицювання (крім отворів) і одне одного
pbb=[(p,p["shape"].BoundingBox()) for p in M.parts]
bad=[]
for b,ss in bsol:
    for s in ss:
        sb=s.BoundingBox()
        for p,pb in pbb:
            if pb.xmin>sb.xmax or pb.xmax<sb.xmin or pb.ymin>sb.ymax or pb.ymax<sb.ymin or pb.zmin>sb.zmax or pb.zmax<sb.zmin: continue
            v=s.intersect(p["shape"]).Volume()
            if v>2: bad.append((b["id"],b["kind"],p["name"],round(v,1)))
bb2=[(b,cq.Compound.makeCompound(ss)) for b,ss in bsol]
bcl=[]
for x in range(len(bb2)):
    for y in range(x+1,len(bb2)):
        a,b=bb2[x][1].BoundingBox(),bb2[y][1].BoundingBox()
        if a.xmin>b.xmax or a.xmax<b.xmin or a.ymin>b.ymax or a.ymax<b.ymin or a.zmin>b.zmax or a.zmax<b.zmin: continue
        v=bb2[x][1].intersect(bb2[y][1]).Volume()
        if v>2: bcl.append((bb2[x][0]["id"],bb2[y][0]["id"],round(v,1)))
json.dump(dict(bolt_part=bad,bolt_bolt=bcl),open(os.path.join(OUT,"check_bolts.json"),"w"),ensure_ascii=False,indent=1)
print("болт×деталь:",len(bad),bad[:25]); print("болт×болт:",len(bcl),bcl[:10])
