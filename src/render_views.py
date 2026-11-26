# -*- coding: utf-8 -*-
"""Рендери укриття в різних ракурсах із теки елементів (STEP + assembly_list.csv).
python render_views.py ../models/elements_hatch_left ../renders
"""
import sys, os, csv, vtk, cadquery as cq
from PIL import Image, ImageChops

PD, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
W, D, H = 2000, 2300, 2150
rows = list(csv.reader(open(os.path.join(PD, "assembly_list.csv"), encoding="utf-8-sig"), delimiter=";"))[1:]
SH = {r[1]: (cq.importers.importStep(os.path.join(PD, r[0])).val(), r[2]) for r in rows}
if os.path.exists(os.path.join(PD, "bolts_ref.step")):
    SH["BOLTS"] = (cq.importers.importStep(os.path.join(PD, "bolts_ref.step")).val(), "Кріплення")

def poly_of(shape, tol=0.6):
    v, t = shape.tessellate(tol, 0.25)
    pts = vtk.vtkPoints(); [pts.InsertNextPoint(*p.toTuple()) for p in v]
    cells = vtk.vtkCellArray()
    for a, b, c in t:
        tri = vtk.vtkTriangle(); [tri.GetPointIds().SetId(i, x) for i, x in enumerate((a, b, c))]; cells.InsertNextCell(tri)
    pd = vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(cells)
    cl = vtk.vtkCleanPolyData(); cl.SetInputData(pd); cl.Update()
    nm = vtk.vtkPolyDataNormals(); nm.SetInputConnection(cl.GetOutputPort()); nm.SetFeatureAngle(30); nm.SplittingOn(); nm.Update()
    return nm.GetOutput()

CACHE = {}
def render(fn, style, cam, focal, up=(0, 0, 1), clip=None, size=(1800, 1350), view_angle=30, sel=None, edges=True, bg=(0.953, 0.949, 0.933)):
    rw = vtk.vtkRenderWindow(); rw.SetOffScreenRendering(1); rw.SetSize(*size); rw.SetMultiSamples(8)
    ren = vtk.vtkRenderer(); ren.SetBackground(*bg); rw.AddRenderer(ren)
    planes = None
    if clip:
        planes = vtk.vtkPlaneCollection(); x0, x1, y0, y1, z0, z1 = clip
        for o, n in (((x0, 0, 0), (1, 0, 0)), ((x1, 0, 0), (-1, 0, 0)), ((0, y0, 0), (0, 1, 0)), ((0, y1, 0), (0, -1, 0)), ((0, 0, z0), (0, 0, 1)), ((0, 0, z1), (0, 0, -1))):
            p = vtk.vtkPlane(); p.SetOrigin(*o); p.SetNormal(*n); planes.AddItem(p)
    for name, (shape, typ) in SH.items():
        st = style.get(name) or style.get(typ)
        if st is None or (sel and not sel(name)): continue
        if name not in CACHE: CACHE[name] = poly_of(shape)
        pd = CACHE[name]
        m = vtk.vtkPolyDataMapper(); m.SetInputData(pd)
        if planes: m.SetClippingPlanes(planes)
        a = vtk.vtkActor(); a.SetMapper(m); col, op = st
        pr = a.GetProperty(); pr.SetColor(*col); pr.SetOpacity(op); pr.SetSpecular(0.25); pr.SetSpecularPower(20); pr.SetAmbient(0.28); pr.SetDiffuse(0.85)
        ren.AddActor(a)
        if edges and op > 0.5:
            fe = vtk.vtkFeatureEdges(); fe.SetInputData(pd); fe.BoundaryEdgesOn(); fe.FeatureEdgesOn(); fe.SetFeatureAngle(40); fe.ManifoldEdgesOff(); fe.NonManifoldEdgesOff()
            em = vtk.vtkPolyDataMapper(); em.SetInputConnection(fe.GetOutputPort()); em.ScalarVisibilityOff()
            if planes: em.SetClippingPlanes(planes)
            ea = vtk.vtkActor(); ea.SetMapper(em); ea.GetProperty().SetColor(0.08, 0.10, 0.14); ea.GetProperty().SetLineWidth(1.0); ren.AddActor(ea)
    c = ren.GetActiveCamera(); c.SetPosition(*cam); c.SetFocalPoint(*focal); c.SetViewUp(*up); c.SetViewAngle(view_angle)
    ren.ResetCameraClippingRange()
    l = vtk.vtkLight(); l.SetLightTypeToCameraLight(); l.SetIntensity(0.55); ren.AddLight(l)
    rw.Render(); w = vtk.vtkWindowToImageFilter(); w.SetInput(rw); w.Update()
    p = vtk.vtkPNGWriter(); p.SetFileName(fn); p.SetInputConnection(w.GetOutputPort()); p.Write()
    im = Image.open(fn).convert("RGB"); bb = ImageChops.difference(im, Image.new("RGB", im.size, im.getpixel((2, 2)))).getbbox()
    if bb: im.crop((max(0, bb[0] - 30), max(0, bb[1] - 30), min(im.width, bb[2] + 30), min(im.height, bb[3] + 30))).save(fn)
    print("ok", os.path.basename(fn), flush=True)

G = (0.27, 0.29, 0.32)        # графіт: лист і полотна зовні
HW = (0.12, 0.12, 0.14); RED = (0.80, 0.15, 0.12); BLUE = (0.17, 0.40, 0.78); ORG = (0.85, 0.35, 0.12)
EXT = {"Лист (лазер)": (G, 1.0), "Зварний елемент": (G, 1.0), "Петля (половина, лазер + зварювання)": (HW, 1.0), "Деталь (пруток)": ((0.55, 0.55, 0.58), 1.0),
       "Запор (зварний вузол)": (RED, 1.0), "Кріплення": (HW, 1.0), "Умовний об'єм": ((0.45, 0.47, 0.50), 1.0)}
INSIDE = {"Зварний елемент": (BLUE, 1.0), "Деталь (труба 100x60x4)": (ORG, 1.0), "Деталь (лазер + гнуття)": (ORG, 1.0), "Облицювання": ((0.88, 0.88, 0.85), 1.0),
          "Лавка (зварна)": ((0.40, 0.44, 0.50), 1.0), "Лавка: дошки": ((0.85, 0.66, 0.42), 1.0), "Запор (зварний вузол)": (RED, 1.0),
          "Петля (половина, лазер + зварювання)": (HW, 1.0), "Деталь (пруток)": ((0.55, 0.55, 0.58), 1.0), "Кріплення": (HW, 1.0), "Лист (лазер)": (G, 1.0)}
XRAY = {"Лист (лазер)": ((0.55, 0.62, 0.72), 0.16), "Зварний елемент": (BLUE, 1.0), "Деталь (труба 100x60x4)": (ORG, 1.0), "Деталь (лазер + гнуття)": (ORG, 1.0),
        "Лавка (зварна)": ((0.40, 0.44, 0.50), 1.0), "Лавка: дошки": ((0.85, 0.66, 0.42), 1.0), "Запор (зварний вузол)": (RED, 1.0),
        "Петля (половина, лазер + зварювання)": (HW, 1.0), "Деталь (пруток)": ((0.55, 0.55, 0.58), 1.0)}
FRAME = {k: v for k, v in XRAY.items() if k in ("Зварний елемент", "Деталь (труба 100x60x4)", "Деталь (лазер + гнуття)")}
C = (W / 2, D / 2, H / 2 - 100)
no_door = lambda n: not n.startswith(("DOOR", "HINGE_D", "PIN_D", "LATCH_D"))

render(f"{OUT}/01_outside_front_left.png", EXT, (-2700, -3600, 3200), C)
render(f"{OUT}/02_outside_front_right.png", EXT, (4700, -3600, 3000), C)
render(f"{OUT}/03_outside_rear_hatch.png", EXT, (-3300, 5600, 2800), C)
render(f"{OUT}/04_front_door.png", EXT, (W / 2, -8200, H / 2), (W / 2, D / 2, H / 2), view_angle=22)
render(f"{OUT}/05_side_hatch.png", EXT, (-8200, D / 2, H / 2), (W / 2, D / 2, H / 2), view_angle=22)
render(f"{OUT}/06_top.png", EXT, (W / 2, D / 2 - 1, 9000), (W / 2, D / 2, H / 2), up=(0, 1, 0), view_angle=22)
render(f"{OUT}/07_xray_frame_and_skin.png", XRAY, (-2700, -3600, 3200), C)
render(f"{OUT}/08_frame.png", FRAME, (4700, -3600, 3400), C)
render(f"{OUT}/09_frame_from_below.png", FRAME, (-2600, -3200, -1800), C)
render(f"{OUT}/10_inside_front_removed.png", INSIDE, (W / 2, -1600, 1450), (W / 2, 1400, 650), clip=(-5, W + 5, 95, D + 200, -5, H + 5), view_angle=50,
       sel=lambda n: not n.startswith(("PROF_FR", "FOAM_FR", "INFILL", "SHEET_FR")) and no_door(n))
render(f"{OUT}/11_inside_from_above.png", INSIDE, (-1500, -1700, 3600), (W / 2, D / 2, 400), clip=(-5, W + 5, -200, D + 200, -5, 1500), view_angle=40,
       sel=lambda n: not n.startswith("INFILL"))
