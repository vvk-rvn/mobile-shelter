# -*- coding: utf-8 -*-
import sys, os, csv, vtk, numpy as np, cadquery as cq
OD=sys.argv[1]; PD=os.path.join(OD,"parts")
rows=list(csv.reader(open(os.path.join(PD,"assembly_list.csv"),encoding="utf-8-sig"),delimiter=";"))[1:]
SH={}
for r in rows:
    SH[r[1]]=(cq.importers.importStep(os.path.join(PD,r[0])).val(),r[2])
if os.path.exists(os.path.join(OD,"bolts_ref.step")):
    SH["BOLTS"]=(cq.importers.importStep(os.path.join(OD,"bolts_ref.step")).val(),"Кріплення")
BL=list(csv.reader(open(os.path.join(OD,"bolts_list.csv"),encoding="utf-8-sig"),delimiter=";"))[1:] if os.path.exists(os.path.join(OD,"bolts_list.csv")) else []
def poly_of(shape,tol=0.6):
    v,t=shape.tessellate(tol,0.25)
    pts=vtk.vtkPoints(); [pts.InsertNextPoint(*p.toTuple()) for p in v]
    cells=vtk.vtkCellArray()
    for a,b,c in t:
        tri=vtk.vtkTriangle(); tri.GetPointIds().SetId(0,a); tri.GetPointIds().SetId(1,b); tri.GetPointIds().SetId(2,c); cells.InsertNextCell(tri)
    pd=vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(cells)
    cl=vtk.vtkCleanPolyData(); cl.SetInputData(pd); cl.Update()
    nm=vtk.vtkPolyDataNormals(); nm.SetInputConnection(cl.GetOutputPort()); nm.SetFeatureAngle(30); nm.SplittingOn(); nm.Update()
    return nm.GetOutput()
CACHE={}
def render(fn,style,cam,focal,up=(0,0,1),clip=None,size=(1600,1200),edges=True,view_angle=30,sel=None):
    rw=vtk.vtkRenderWindow(); rw.SetOffScreenRendering(1); rw.SetSize(*size); rw.SetMultiSamples(8)
    ren=vtk.vtkRenderer(); ren.SetBackground(0.953,0.949,0.933); rw.AddRenderer(ren)
    planes=None
    if clip:
        planes=vtk.vtkPlaneCollection()
        x0,x1,y0,y1,z0,z1=clip
        for o,n in (((x0,0,0),(1,0,0)),((x1,0,0),(-1,0,0)),((0,y0,0),(0,1,0)),((0,y1,0),(0,-1,0)),((0,0,z0),(0,0,1)),((0,0,z1),(0,0,-1))):
            p=vtk.vtkPlane(); p.SetOrigin(*o); p.SetNormal(*n); planes.AddItem(p)
    for name,(shape,typ) in SH.items():
        st=style.get(typ)
        if st and name in ("DOOR_LEAF","HATCH_COVER") and style.get("_door"): st=style["_door"]
        if st is None or (sel and not sel(name)): continue
        if clip:
            b=shape.BoundingBox()
            if b.xmax<clip[0] or b.xmin>clip[1] or b.ymax<clip[2] or b.ymin>clip[3] or b.zmax<clip[4] or b.zmin>clip[5]: continue
        key=(name,)
        if key not in CACHE: CACHE[key]=poly_of(shape)
        pd=CACHE[key]
        m=vtk.vtkPolyDataMapper(); m.SetInputData(pd)
        if planes: m.SetClippingPlanes(planes)
        a=vtk.vtkActor(); a.SetMapper(m); col,op=st
        a.GetProperty().SetColor(*col); a.GetProperty().SetOpacity(op); a.GetProperty().SetSpecular(0.25); a.GetProperty().SetSpecularPower(20); a.GetProperty().SetAmbient(0.28); a.GetProperty().SetDiffuse(0.85)
        ren.AddActor(a)
        if edges and op>0.5:
            fe=vtk.vtkFeatureEdges(); fe.SetInputData(pd); fe.BoundaryEdgesOn(); fe.FeatureEdgesOn(); fe.SetFeatureAngle(40); fe.ManifoldEdgesOff(); fe.NonManifoldEdgesOff()
            em=vtk.vtkPolyDataMapper(); em.SetInputConnection(fe.GetOutputPort()); em.ScalarVisibilityOff()
            if planes: em.SetClippingPlanes(planes)
            ea=vtk.vtkActor(); ea.SetMapper(em); ea.GetProperty().SetColor(0.08,0.10,0.14); ea.GetProperty().SetLineWidth(1.2); ren.AddActor(ea)
    c=ren.GetActiveCamera(); c.SetPosition(*cam); c.SetFocalPoint(*focal); c.SetViewUp(*up); c.SetViewAngle(view_angle)
    ren.ResetCameraClippingRange()
    l=vtk.vtkLight(); l.SetLightTypeToCameraLight(); l.SetIntensity(0.55); ren.AddLight(l)
    if fn.endswith("_fit.png"): ren.ResetCamera(); c.Zoom(1.7)
    rw.Render(); w=vtk.vtkWindowToImageFilter(); w.SetInput(rw); w.Update()
    p=vtk.vtkPNGWriter(); p.SetFileName(fn); p.SetInputConnection(w.GetOutputPort()); p.Write()
    from PIL import Image, ImageChops
    im=Image.open(fn).convert("RGB"); bb=ImageChops.difference(im,Image.new("RGB",im.size,im.getpixel((2,2)))).getbbox()
    if bb: im.crop((max(0,bb[0]-25),max(0,bb[1]-25),min(im.width,bb[2]+25),min(im.height,bb[3]+25))).save(fn)
B=(0.17,0.40,0.78); O=(0.95,0.55,0.12); R=(0.85,0.30,0.12)
K=(0.20,0.20,0.22)
HWS={"Петля (половина, лазер + зварювання)":((0.22,0.22,0.25),1.0),"Деталь (пруток)":((0.55,0.55,0.58),1.0),"Запор (зварний вузол)":((0.80,0.15,0.12),1.0),
     "Лавка (зварна)":((0.40,0.44,0.50),1.0),"Лавка: дошки":((0.85,0.66,0.42),1.0)}
FRAME={**HWS,"Кріплення":(K,1.0),"Зварний елемент":(B,1.0),"Деталь (труба 100x60x4)":(R,1.0),"Деталь (лазер + гнуття)":(O,1.0)}
XR={**HWS,"Кріплення":(K,1.0),"_door":((0.15,0.55,0.35),0.35),"Зварний елемент":(B,1.0),"Деталь (труба 100x60x4)":(R,1.0),"Деталь (лазер + гнуття)":(O,1.0),"Лист (лазер)":((0.35,0.37,0.42),0.10),"Заповнювач":((0.96,0.78,0.25),0.18)}
EXT={**HWS,"Кріплення":(K,1.0),"Лист (лазер)":((0.22,0.24,0.28),1.0),"Зварний елемент":((0.22,0.24,0.28),1.0),"Умовний об'єм":((0.4,0.4,0.45),1.0)}
W,D,H=2000,2300,2150
render(os.path.join(OD,"iso_xray.png"),XR,(-3600,-3300,3300),(1000,1150,950),view_angle=30,edges=False)
render(os.path.join(OD,"iso_ext.png"),EXT,(5200,-3200,3000),(1000,1150,1000),view_angle=30,sel=lambda n: n.startswith(("SHEET","DOOR","HATCH","VENT","HINGE","PIN","LATCH")))
ALL={**EXT,"Зварний елемент":((0.17,0.40,0.78),1.0),"Облицювання":((0.86,0.86,0.83),1.0),"Заповнювач":((0.96,0.78,0.25),1.0)}
render(os.path.join(OD,"node_hinge.png"),ALL,(330,-520,1230),(640,0,975),clip=(380,900,-120,140,760,1200),view_angle=36)
render(os.path.join(OD,"door_outside.png"),{**EXT,"Зварний елемент":((0.22,0.24,0.28),1.0)},(1500,-2500,1300),(1000,0,1000),clip=(300,1700,-150,80,-5,2160),view_angle=40)
render(os.path.join(OD,"node_latch_in.png"),ALL,(1060,520,760),(1360,70,500),clip=(1100,1600,-120,330,300,720),view_angle=40)
render(os.path.join(OD,"interior.png"),{**HWS,"Зварний елемент":((0.17,0.40,0.78),1.0),"Деталь (труба 100x60x4)":((0.85,0.30,0.12),1.0),"Облицювання":((0.90,0.90,0.87),1.0),"Кріплення":(K,1.0)},
       (1000,-1500,1500),(1000,1400,600),clip=(-5,2005,95,2305,-5,2160),view_angle=50,sel=lambda n: not n.startswith(("PROF_FR","FOAM_FR","DOOR","SHEET","INFILL","LATCH_D","HANDLE")))
render(os.path.join(OD,"iso_frame.png"),FRAME,(-3600,-3300,3300),(1000,1150,950),view_angle=30)
render(os.path.join(OD,"node_corner_inside.png"),FRAME,(1050,950,1200),(160,160,1880),clip=(-5,900,-5,900,1300,2160),view_angle=38)
render(os.path.join(OD,"node_corner_inside2.png"),FRAME,(700,330,1350),(130,130,1900),clip=(-5,900,-5,900,1300,2160),view_angle=40)
render(os.path.join(OD,"node_girder_seat.png"),FRAME,(W-900,D/2-650,1450),(W-60,D/2,1980),clip=(W-700,W+5,D/2-450,D/2+450,1600,2160),view_angle=38)
# вузол: кутик рами фаски (зварювання до рами фаски, болт до діагоналі)
ang=[b for b in BL if b[1]=="кутик рами фаски"]
if ang:
    x,y,z=[float(v) for v in ang[0][3:6]]
    cen=np.array([W/2,D/2,H/2]); p=np.array([x,y,z]); d=(cen-p)/np.linalg.norm(cen-p)
    render(os.path.join(OD,"node_angle.png"),FRAME,tuple(p+d*520+np.array([0,0,60])),(x,y,z),clip=(x-260,x+260,y-260,y+260,z-260,z+260),view_angle=34)
    ST2=dict(FRAME); ST2["Лист (лазер)"]=((0.35,0.37,0.42),1.0)
    render(os.path.join(OD,"node_angle_out.png"),ST2,tuple(p-d*260+np.array([0,0,520])),(x,y,z),clip=(x-300,x+300,y-300,y+300,z-300,z+300),view_angle=40)
# вузол: вирізи під гайки в пінофолі та профнастилі
pb=[b for b in BL if b[1]=="лист обшивки" and abs(float(b[4])-5)<40 and 250<float(b[3])<520 and 900<float(b[5])<1250]
if pb:
    x,y,z=[float(v) for v in pb[0][3:6]]
    ST3={"Кріплення":(K,1.0),"Облицювання":((0.86,0.86,0.83),1.0),"Зварний елемент":(B,1.0),"Заповнювач":((0.96,0.78,0.25),1.0)}
    render(os.path.join(OD,"node_cutouts.png"),ST3,(x+420,y+620,z+330),(x,y+40,z),clip=(x-330,x+330,-5,170,z-300,z+300),view_angle=36)
# типові лазерні труби (локальні координати)
import glob
LZ=os.path.join(OD,"laser_tubes"); lrows=list(csv.reader(open(os.path.join(LZ,"cut_list.csv"),encoding="utf-8-sig"),delimiter=";"))[1:]
pick=[]
for want in ("DIAG","_SE","T1_T1"):
    for r_ in lrows:
        if want in r_[7] and (want!="_SE" or float(r_[3])>0 or float(r_[4])>0) and r_ not in pick: pick.append(r_); break
SH.clear()
for k,r_ in enumerate(pick):
    s=cq.importers.importStep(os.path.join(LZ,r_[1])).val().translate((0,k*160,0)); SH[r_[0]]=(s,"Зварний елемент")
render(os.path.join(OD,"laser_examples_fit.png"),FRAME,(-500,-900,700),(400,160,30),view_angle=30)
open(os.path.join(OD,"laser_examples.txt"),"w").write("; ".join(f"{r_[0]} ({r_[7].split(',')[0]}): L={r_[2]}, торці {r_[3]}°/{r_[4]}°" for r_ in pick))
print("vtk ok")
