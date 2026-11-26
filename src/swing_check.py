import sys, os, csv, glob, cadquery as cq, math
OD=sys.argv[1]; side=sys.argv[2]; PD=os.path.join(OD,"parts"); W,D=2000,2300
L={os.path.basename(f)[:-5]:cq.importers.importStep(f).val() for f in glob.glob(PD+"/*.step") if "bolts_ref" not in f}
def run(tag,moving,axis_pt,latches,nrm,cens):
    mov={k:L[k] for k in moving}
    for k in latches:   # відкрити запор: поворот на 90° навколо осі запору
        sp=L[k+"_OUT"]; bb=sp.BoundingBox()
        c=sp.Center() if False else None
    out=[]
    for k in latches:
        o=L[k+"_OUT"]; bb=o.BoundingBox()
        # вісь запору = вісь циліндра Ø20: центр габариту зовнішньої пластини 70x70
        cen=cens[k]
        best=None
        for sgn in (1,-1):
            i_=L[k+"_IN"].rotate(cen,cen+nrm,90*sgn)
            if best is None or i_.BoundingBox().zmax>best[0]: best=(i_.BoundingBox().zmax,sgn,i_)
        mov[k+"_IN"]=best[2]; mov[k+"_OUT"]=o.rotate(cen,cen+nrm,90*best[1])
    fixed={k:v for k,v in L.items() if k not in mov}
    fb={k:v.BoundingBox() for k,v in fixed.items()}
    res=[]
    for ang in range(0,101,10):
        hits=[]
        for mk,ms in mov.items():
            r=ms.rotate(axis_pt,axis_pt+cq.Vector(0,0,1),-ang); rb=r.BoundingBox()
            for fk,fs in fixed.items():
                b=fb[fk]
                if rb.xmin>b.xmax or rb.xmax<b.xmin or rb.ymin>b.ymax or rb.ymax<b.ymin or rb.zmin>b.zmax or rb.zmax<b.zmin: continue
                v=r.intersect(fs).Volume()
                if v>1: hits.append((mk,fk,round(v)))
        res.append((ang,hits)); print(tag,ang,hits[:6],flush=True)
    return res
door=["DOOR_LEAF","DOOR_LEAF_INFILL"]+[k for k in L if k.startswith("HINGE_D") and k.endswith("_L")]
run("DOOR",door,cq.Vector(618.5,-21,0),["LATCH_D1","LATCH_D2"],cq.Vector(0,1,0),{"LATCH_D1":cq.Vector(1325,0,500),"LATCH_D2":cq.Vector(1325,0,1500)})
hat=["HATCH_COVER","HATCH_COVER_INFILL"]+[k for k in L if k.startswith("HINGE_H") and k.endswith("_L")]
ax=cq.Vector(-21,D-588.5,0) if side=="LT" else cq.Vector(W+21,1168.5,0)
run("HATCH",hat,ax,["LATCH_H1"],cq.Vector(1,0,0),{"LATCH_H1":cq.Vector(0,(D-1075) if side=="LT" else 1655,752)})
