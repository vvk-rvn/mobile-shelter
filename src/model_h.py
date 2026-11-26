# -*- coding: utf-8 -*-
"""
Мобільне укриття, варіант Г (ред. 5): усі болтові з'єднання — наскрізні Ø11.
 - Каркас — труба 60x40x3 (60 поперек стіни), торці та отвори ріже лазер.
 - Болт М10 проходить крізь обидві стінки кожної труби на своїй осі (і крізь лист обшивки, якщо пакет у нього впирається):
   жодних технологічних отворів Ø24, заклепкових гайок і шестигранних отворів.
 - Головка — зовні на листі, гайка — всередині; де головка/гайка потрапляє в заповнювач, пінофол або профнастил — виріз Ø30.
 - Рами кутових фасок: кутики 50x50x5 з торцем, зрізаним під площину рами (35,3°), приварені до рами фаски
   (входять до зварного елемента CORNER_Tk) і наскрізним болтом кріпляться до діагоналі стіни/даху крізь лист обшивки.
 - Лист підлоги приварений до рам панелей підлоги (знизу немає виступаючих болтів).
 - Двері та люк: петлі з «млинців», запори з обох боків, ручки; 2 лавки.
Запуск:  HATCH_SIDE=LT|RT  OUT=<тека> python model_h.py
"""
import math, csv, json, os, collections
import cadquery as cq

HATCH_SIDE = os.environ.get("HATCH_SIDE", "LT")
OUT = os.environ.get("OUT", "out_" + HATCH_SIDE)
os.makedirs(OUT, exist_ok=True)

P = dict(W=2000, D=2300, H=2150, c=400, tb=40, th=60, tt=3, tp=5, infill=50, foam=5,
         pn_pitch=120, pn_h=20, pn_t=0.45, col=80, col_t=4, gb=60, gh=100, gt=4, bp=200, bp_t=10,
         door_h=1900, hatch_h=600, hatch_sill=452, hole=11, hole_step=400)
W, D, H, c = P["W"], P["D"], P["H"], P["c"]
tb, th, tt, tp = P["tb"], P["th"], P["tt"], P["tp"]
hb = tb / 2; R2 = math.sqrt(2); FD = tp + th; HT = H - tp
COSA = 1 / math.sqrt(3); SINA = math.sqrt(2 / 3)
XD = FD * (1 - COSA) / SINA          # 33.65 — де внутрішні грані діагоналі та рами фаски сходяться
OFF = (XD + hb) * R2                  # зміщення осі діагоналі від лінії ребра (в одиницях a·u+b·v)
BAND = hb * R2

V = lambda *a: cq.Vector(*a)
parts = []      # готові тіла: name, shape, cat, desc, face, group
TUBES = []      # труби-заготовки (будуються в кінці, після розставлення отворів)
BOXES = []      # прогони
FACE = {}

def add(name, shape, cat, desc, face=None, group=None, extra=""):
    parts.append(dict(name=name, shape=shape, cat=cat, desc=desc, face=face, group=group or name, extra=extra))

class Face:
    def __init__(s, code, O, U, Vv, title, L, Hf):
        s.code = code; s.O = V(*O); s.U = V(*U).normalized(); s.V = V(*Vv).normalized(); s.n = s.U.cross(s.V).normalized()
        FACE[code] = dict(title=title, L=L, H=Hf, members=[], pieces=[], holes=[], panels=[], outline=None, extra=[], hole_rects=[])
    def pt(s, u, v, d=0): return s.O + s.U * u + s.V * v - s.n * d
    def uv(s, P3):
        r = P3 - s.O; return (r.dot(s.U), r.dot(s.V))
    def loc(s): return cq.Location(cq.Plane(origin=s.O.toTuple(), xDir=s.U.toTuple(), normal=s.n.toTuple()))

def prism(face, pts, d0, d1):
    w = cq.Workplane("XY").polyline(pts).close().extrude(d1 - d0).val()
    return w.moved(face.loc()).translate(face.n * (-d1))

def clip(poly, a, b, k):
    out = []; n = len(poly)
    for i in range(n):
        P1 = poly[i]; P2 = poly[(i + 1) % n]
        f1 = a * P1[0] + b * P1[1] - k; f2 = a * P2[0] + b * P2[1] - k
        if f1 >= -1e-9: out.append(P1)
        if (f1 >= -1e-9) != (f2 >= -1e-9):
            t = f1 / (f1 - f2); out.append((P1[0] + t * (P2[0] - P1[0]), P1[1] + t * (P2[1] - P1[1])))
    return out

def area(poly):
    return abs(sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))) / 2

def band(cen, ax, s0, s1, half):
    du, dv = ax; nu, nv = -dv, du
    return [(cen[0] + du * s0 + nu * half, cen[1] + dv * s0 + nv * half), (cen[0] + du * s1 + nu * half, cen[1] + dv * s1 + nv * half),
            (cen[0] + du * s1 - nu * half, cen[1] + dv * s1 - nv * half), (cen[0] + du * s0 - nu * half, cen[1] + dv * s0 - nv * half)]

def end_angle(poly, cen, ax, which):
    """кут торця відносно прямого різу, град"""
    du, dv = ax; nu, nv = -dv, du
    vals = {}
    for side in (hb - 0.01, -hb + 0.01):
        ss = []
        n = len(poly)
        for i in range(n):
            (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
            o1 = (x1 - cen[0]) * nu + (y1 - cen[1]) * nv - side; o2 = (x2 - cen[0]) * nu + (y2 - cen[1]) * nv - side
            if (o1 >= 0) != (o2 >= 0):
                t = o1 / (o1 - o2); x = x1 + t * (x2 - x1); y = y1 + t * (y2 - y1)
                ss.append((x - cen[0]) * du + (y - cen[1]) * dv)
        if len(ss) >= 2: vals[side] = (min(ss), max(ss))
    if len(vals) < 2: return 0.0
    a, b = list(vals.values())
    ds = (a[0] - b[0]) if which == 0 else (a[1] - b[1])
    return round(math.degrees(math.atan2(abs(ds), tb)), 1)

def tube(face, tag, poly, ax, cen, group, desc="труба 60x40x3", half=hb, t=tt, d0=tp, h=th, kind="frame"):
    if len(poly) < 3 or area(poly) < 30 * tb: return None
    du, dv = ax
    ss = [(x - cen[0]) * du + (y - cen[1]) * dv for x, y in poly]
    s0, s1 = min(ss), max(ss)
    p1 = (cen[0] + du * s0, cen[1] + dv * s0); p2 = (cen[0] + du * s1, cen[1] + dv * s1)
    spec = dict(tag=tag, face=face, poly=poly, ax=ax, cen=cen, s0=s0, s1=s1, p1=p1, p2=p2, L=round(s1 - s0, 1),
                half=half, t=t, d0=d0, h=h, group=group, desc=desc, holes=[], kind=kind,
                a0=end_angle(poly, cen, ax, 0), a1=end_angle(poly, cen, ax, 1))
    a3 = face.U * du + face.V * dv
    spec["ax3"] = a3
    pts3 = [face.pt(x, y, d) for x, y in poly for d in (d0, d0 + h)]
    spec["bb"] = ([min(p.x for p in pts3), min(p.y for p in pts3), min(p.z for p in pts3)],
                  [max(p.x for p in pts3), max(p.y for p in pts3), max(p.z for p in pts3)])
    TUBES.append(spec)
    FACE[face.code]["members"].append(dict(tag=tag, p1=p1, p2=p2, L=spec["L"], poly=poly, panel=group, a0=spec["a0"], a1=spec["a1"]))
    return spec

def hole(spec, P3, dir3, D, note):
    """отвір у стінці: P3 — точка на зовнішній поверхні стінки, dir3 — всередину труби"""
    for q in spec["holes"]:
        if (q[0] - P3).Length < 30 and abs(q[1].dot(dir3)) > 0.99: return False
    spec["holes"].append((P3, dir3.normalized(), D, note)); return True

def rect(u0, u1, v0, v1): return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]

# ======================= ПАНЕЛЬ =======================
def panel(face, tag, u0, u1, v0, v1, long_axis, long_pos, short_pos, cuts=(), skip_cell=None):
    FACE[face.code]["panels"].append(dict(u0=u0, u1=u1, v0=v0, v1=v1, name=tag, cuts=[list(x) for x in cuts]))
    keep = [(a, b, k + OFF + BAND) for a, b, k in cuts]          # грань діагоналі, до якої примикають решта труб
    sw = long_axis == "v"
    def uvp(p, q): return (q, p) if sw else (p, q)
    def rect_pq(pa, pb, qa, qb):
        return [uvp(pa, qa), uvp(pb, qa), uvp(pb, qb), uvp(pa, qb)]
    def clipk(poly, extra=0.0):
        for a, b, k in keep: poly = clip(poly, a, b, k + extra)
        return poly
    def inside(pt):
        return all(a * pt[0] + b * pt[1] >= k - 1e-6 for a, b, k in keep)
    p0, p1, q0, q1 = (v0, v1, u0, u1) if sw else (u0, u1, v0, v1)
    axL = (0, 1) if sw else (1, 0); axS = (1, 0) if sw else (0, 1)
    longs = []
    for i, q in enumerate(long_pos):
        poly = clipk(rect_pq(p0, p1, q - hb, q + hb))
        sp = tube(face, f"{tag}_L{i+1}", poly, axL, uvp(p0, q), tag, "довгий елемент панелі") if poly else None
        longs.append((q, sp))
    k = 0
    for pc in short_pos:
        cov = [q for q, sp in longs if sp and any(inside(uvp(pc + dp, q + dq)) for dp in (-hb, 0, hb) for dq in (-hb, 0, hb))]
        segs = []
        for a_, b_ in zip(cov[:-1], cov[1:]): segs.append((a_ + hb, b_ - hb))
        if cuts and cov:
            segs.append((q0, cov[0] - hb)); segs.append((cov[-1] + hb, q1))
        elif cuts and not cov:
            segs.append((q0, q1))
        for lo, hi in segs:
            if hi - lo < 30: continue
            poly = clipk(rect_pq(pc - hb, pc + hb, lo, hi))
            if not poly or area(poly) < 30 * tb: continue
            k += 1; ed = "E" if pc in (short_pos[0], short_pos[-1]) else ""
            tube(face, f"{tag}_S{ed}{k}", poly, axS, uvp(pc, lo), tag, "стійка/поперечка панелі")
    # діагоналі фасок — наскрізні, торці по краях панелі
    for n_, (a, b, kk) in enumerate(cuts):
        g = kk + OFF
        nrm = (a / R2, b / R2); d = (b / R2, -a / R2)
        cen0 = (a * g / 2, b * g / 2)
        poly = band(cen0, d, -5000, 5000, hb)
        for A_, B_, K_ in ((1, 0, u0), (-1, 0, -u1), (0, 1, v0), (0, -1, -v1)): poly = clip(poly, A_, B_, K_)
        if poly and area(poly) > 3000:
            tube(face, f"{tag}_DIAG{n_+1}", poly, d, cen0, tag, "діагональ фаски (торці 45°)")
    m = 0
    for j in range(len(long_pos) - 1):
        for i in range(len(short_pos) - 1):
            pa, pb = short_pos[i] + hb + 3, short_pos[i + 1] - hb - 3; qa, qb = long_pos[j] + hb + 3, long_pos[j + 1] - hb - 3
            poly = clipk(rect_pq(pa, pb, qa, qb), 3)
            if len(poly) < 3 or area(poly) < 4000: continue
            if skip_cell and skip_cell(poly): continue
            m += 1; d0 = tp + (th - P["infill"]) / 2
            add(f"{tag}_infill{m}", prism(face, poly, d0, d0 + P["infill"]), "infill", "заповнювач 50 мм", face.code, f"INFILL_{tag}")

PLATES = []
def plates(face, tag, poly, pieces, hole_rects=(), cat="plate", desc="лист 5 мм", grp=None):
    """лист будується в кінці (build_plates), коли відомі всі отвори болтів"""
    FACE[face.code]["outline"] = poly; FACE[face.code]["hole_rects"] += [list(x) for x in hole_rects]
    FACE[face.code].setdefault("cutouts", [])
    PLATES.append(dict(face=face, tag=tag, poly=poly, pieces=pieces, hole_rects=list(hole_rects), cat=cat, desc=desc, grp=grp))

def build_plates():
    for pl in PLATES:
        face = pl["face"]; fd = FACE[face.code]
        shp = prism(face, pl["poly"], 0, tp)
        for u0, u1, v0, v1 in pl["hole_rects"]: shp = shp.cut(prism(face, rect(u0, u1, v0, v1), -1, tp + 1))
        cyl = [cq.Solid.makeCylinder(P["hole"] / 2, tp + 2, face.pt(u, v, -1), -face.n) for u, v in fd["holes"]]
        cyl += [cq.Solid.makeCylinder(Dm / 2, tp + 2, face.pt(u, v, -1), -face.n) for u, v, Dm in fd["cutouts"]]
        if cyl: shp = shp.cut(cq.Compound.makeCompound(cyl))
        for k, pc in enumerate(pl["pieces"]):
            piece = shp.intersect(prism(face, pc, -1, tp + 1))
            if piece.Volume() < 1000: continue
            grp = pl["grp"](k) if pl["grp"] else f"SHEET_{pl['tag']}_L{k+1}"
            add(f"{pl['tag']}_plate{k+1}", piece, pl["cat"], pl["desc"], face.code, grp)
            fd["pieces"].append(dict(name=f"{pl['tag']}_plate{k+1}", poly=pc))

def corr_liner(face, tag, poly, pieces, cutboxes=()):
    d0 = FD + P["foam"]; us = [p[0] for p in poly]; vs = [p[1] for p in poly]
    umin, umax, vmin, vmax = min(us) - 1, max(us) + 1, min(vs) - 1, max(vs) + 1
    pitch, hw, t = P["pn_pitch"], P["pn_h"], P["pn_t"]
    prof = []; u = umin
    while u < umax + pitch:
        prof += [(u, -d0), (u + 50, -d0), (u + 60, -d0 - hw), (u + 110, -d0 - hw), (u + 120, -d0)]; u += pitch
    prof = [(min(max(a, umin), umax), b) for a, b in prof]
    pr = [prof[0]]
    for p in prof[1:]:
        if abs(p[0] - pr[-1][0]) > 1e-6 or abs(p[1] - pr[-1][1]) > 1e-6: pr.append(p)
    poly2 = pr + [(a, b - t) for a, b in reversed(pr)]
    pl = cq.Plane(origin=(0, vmin, 0), xDir=(1, 0, 0), normal=(0, 1, 0))
    slab = cq.Workplane(pl).polyline([(a, -b) for a, b in poly2]).close().extrude(vmax - vmin).val().moved(face.loc())
    sh = slab.intersect(prism(face, poly, d0 - 1, d0 + hw + 2))
    fm = prism(face, poly, FD, FD + P["foam"])
    for bx in cutboxes: sh = sh.cut(bx); fm = fm.cut(bx)
    add(f"{tag}_foam", fm, "foam", "пінофол із фольгою 5 мм", face.code, f"FOAM_{tag}")
    for k, pc in enumerate(pieces):
        piece = sh.intersect(prism(face, pc, d0 - 2, d0 + hw + 3))
        if piece.Volume() < 1000: continue
        add(f"{tag}_profnastil{k+1}", piece, "liner", "профнастил С20 0,45 (крок 120, хвиля 20)", face.code, f"PROF_{tag}_{k+1}")

def gbox(x0, x1, y0, y1, z0, z1): return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0)).val()

# ======================= ГРАНІ =======================
F = {}
F["FR"] = Face("FR", (0, 0, 0), (1, 0, 0), (0, 0, 1), "Передня стіна (з дверима)", W, H)
F["BK"] = Face("BK", (W, D, 0), (-1, 0, 0), (0, 0, 1), "Задня стіна", W, H)
F["LT"] = Face("LT", (0, D, 0), (0, -1, 0), (0, 0, 1), "Ліва бічна стіна", D, H)
F["RT"] = Face("RT", (W, 0, 0), (0, 1, 0), (0, 0, 1), "Права бічна стіна", D, H)
F["RF"] = Face("RF", (0, 0, H), (1, 0, 0), (0, 1, 0), "Дах (восьмикутник)", W, D)
F["FL"] = Face("FL", (0, D, 0), (1, 0, 0), (0, -1, 0), "Підлога", W, D)
rails = [hb, 1072, HT - hb]
def wall_cuts(L): return [(1, -1, c - H), (-1, -1, c - H - L)]
def divide(a, b, smax):
    n = max(1, math.ceil((b - a - tb) / smax)); return [a + hb + i * (b - a - tb) / n for i in range(n + 1)]
posts = lambda a, b: divide(a, b, 560)
WALL_SEL = lambda t: ("_L" in t[-4:] or "_SE" in t or "DIAG" in t or "_JAMB" in t or "_HDR" in t)

# --- передня стіна ---
fr = F["FR"]; cl, cr = wall_cuts(W)
panel(fr, "FR_P1", 65, 600, 0, HT, "u", rails, posts(65, 600), [cl])
d_u0, d_u1 = 600, 1400; jl, jr = d_u0 + hb, d_u1 - hb; dV1 = tb + P["door_h"]; hdr = dV1 + hb
FACE["FR"]["panels"].append(dict(u0=d_u0, u1=d_u1, v0=0, v1=HT, name="FR_P2", cuts=[]))
tube(fr, "FR_P2_L1", rect(d_u0, d_u1, 0, tb), (1, 0), (d_u0, hb), "FR_P2", "поріг дверної панелі")
tube(fr, "FR_P2_L2", rect(d_u0, d_u1, HT - tb, HT), (1, 0), (d_u0, HT - hb), "FR_P2", "верхній ригель")
tube(fr, "FR_P2_JAMB1", rect(jl - hb, jl + hb, tb, HT - tb), (0, 1), (jl, tb), "FR_P2", "стійка дверного прорізу")
tube(fr, "FR_P2_JAMB2", rect(jr - hb, jr + hb, tb, HT - tb), (0, 1), (jr, tb), "FR_P2", "стійка дверного прорізу")
tube(fr, "FR_P2_HDR", rect(jl + hb, jr - hb, hdr - hb, hdr + hb), (1, 0), (jl + hb, hdr), "FR_P2", "перемичка дверей")
for i, x in enumerate((800, 1000, 1200)):
    tube(fr, f"FR_P2_S{3+i}", rect(x - hb, x + hb, hdr + hb, HT - tb), (0, 1), (x, hdr + hb), "FR_P2", "стійка перемички")
panel(fr, "FR_P3", 1400, 1935, 0, HT, "u", rails, posts(1400, 1935), [cr])
dU0, dU1 = jl + hb, jr - hb
door_rect = (dU0 - 23, dU1 + 23, -1, dV1 + 13)
fpoly = [(5, 0), (W - 5, 0), (W - 5, H - c - 4), (W - c - 4, HT), (c + 4, HT), (5, H - c - 4)]
plates(fr, "FR", fpoly, [rect(5, 617, -1, HT + 1), rect(617, 1383, -1, HT + 1), rect(1383, W - 5, -1, HT + 1)], [door_rect])
# полотно дверей — зварне: рама + лист
add("DOOR_plate", prism(fr, rect(dU0 - 20, dU1 + 20, 3, dV1 + 10), 0, tp), "door", "полотно дверей, лист 5 мм", "FR", "DOOR_LEAF")
g3 = 3; gs = 15; a0, a1, b0, b1 = dU0 + gs, dU1 - gs, tb + g3, dV1 - g3; bm = (b0 + b1) / 2   # зазор 15 з боків — під головки болтів стійок прорізу
for nm, pl_, ax_, cn_ in [("DOOR_T1", rect(a0, a0 + tb, b0, b1), (0, 1), (a0 + hb, b0)), ("DOOR_T2", rect(a1 - tb, a1, b0, b1), (0, 1), (a1 - hb, b0)),
                          ("DOOR_T3", rect(a0 + tb, a1 - tb, b0, b0 + tb), (1, 0), (a0 + tb, b0 + hb)), ("DOOR_T4", rect(a0 + tb, a1 - tb, bm - hb, bm + hb), (1, 0), (a0 + tb, bm)),
                          ("DOOR_T5", rect(a0 + tb, a1 - tb, b1 - tb, b1), (1, 0), (a0 + tb, b1 - hb))]:
    tube(fr, nm, pl_, ax_, cn_, "DOOR_LEAF", "рама полотна дверей", kind="door")
for i, (va, vb) in enumerate([(b0 + tb + 3, bm - hb - 3), (bm + hb + 3, b1 - tb - 3)]):
    add(f"DOOR_infill{i+1}", prism(fr, rect(a0 + tb + 3, a1 - tb - 3, va, vb), tp + 5, tp + 55), "infill", "заповнювач дверей", "FR", "DOOR_LEAF_INFILL")

# --- задня стіна ---
bk = F["BK"]; cl, cr = wall_cuts(W)
vent_cell = lambda poly: (min(p[0] for p in poly) > 995 and max(p[0] for p in poly) < 1312 and min(p[1] for p in poly) > 1050)
panel(bk, "BK_P1", 65, 688.3, 0, HT, "u", rails, posts(65, 688.3), [cl])
panel(bk, "BK_P2", 688.3, 1311.7, 0, HT, "u", rails, divide(688.3, 1311.7, 330), [], skip_cell=vent_cell)
panel(bk, "BK_P3", 1311.7, 1935, 0, HT, "u", rails, posts(1311.7, 1935), [cr])
plates(bk, "BK", fpoly, [rect(5, 688.3, -1, HT + 1), rect(688.3, 1311.7, -1, HT + 1), rect(1311.7, W - 5, -1, HT + 1)])
add("VENT_hood", prism(bk, rect(900, 1100, 1850, 2000), -150, 0), "vent", "козирок вентканалу (умовно)", "BK")
add("VENT_labyrinth", prism(bk, rect(1025, 1265, 1150, 2080), tp + 5, tp + 55), "vent", "лабіринт вентиляції — умовний об'єм", "BK")

# --- бічні стіни (однакові), люк у панелі біля прогону: зліва P2, справа P3 ---
bnd = [5, 570, 1150, 1730, 2295]; HATCH_POS = {"LT": 1, "RT": 2}
for code in ("LT", "RT"):
    f = F[code]; cl, cr = wall_cuts(D); hrects = []
    for i in range(4):
        cuts = [cl] if i == 0 else ([cr] if i == 3 else [])
        u0, u1 = bnd[i], bnd[i + 1]
        if code == HATCH_SIDE and i == HATCH_POS[code]:
            hu0, hu1 = u0 + tb, u1 - tb; hv0 = P["hatch_sill"]; hv1 = hv0 + P["hatch_h"]
            rr = [hb, hv0 - hb, hv1 + hb, HT - hb]
            skip = lambda poly, a=hu0, b=hu1, c_=hv0, d=hv1: a - 1 <= sum(p[0] for p in poly) / len(poly) <= b + 1 and c_ - 1 <= sum(p[1] for p in poly) / len(poly) <= d + 1
            panel(f, f"{code}_P{i+1}H", u0, u1, 0, HT, "u", rr, posts(u0, u1), cuts, skip_cell=skip)
            FACE[code]["hatch"] = dict(u0=hu0, u1=hu1, v0=hv0, v1=hv1)
            cu0, cu1, cv0, cv1 = hu0 - 20, hu1 + 20, hv0 - 20, hv1 + 20
            add("HATCH_plate", prism(f, rect(cu0, cu1, cv0, cv1), 0, tp), "door", "кришка люка, лист 5 мм", code, "HATCH_COVER")
            a0_, a1_, b0_, b1_ = hu0 + 15, hu1 - 15, hv0 + 3, hv1 - 3   # зазор 15 з боків — під головки болтів
            for nm, pl_, ax_, cn_ in [("HATCH_T1", rect(a0_, a0_ + tb, b0_, b1_), (0, 1), (a0_ + hb, b0_)), ("HATCH_T2", rect(a1_ - tb, a1_, b0_, b1_), (0, 1), (a1_ - hb, b0_)),
                                      ("HATCH_T3", rect(a0_ + tb, a1_ - tb, b0_, b0_ + tb), (1, 0), (a0_ + tb, b0_ + hb)), ("HATCH_T4", rect(a0_ + tb, a1_ - tb, b1_ - tb, b1_), (1, 0), (a0_ + tb, b1_ - hb))]:
                tube(f, nm, pl_, ax_, cn_, "HATCH_COVER", "рама кришки люка", kind="door")
            add("HATCH_infill", prism(f, rect(a0_ + tb + 3, a1_ - tb - 3, b0_ + tb + 3, b1_ - tb - 3), tp + 5, tp + 55), "infill", "заповнювач кришки люка", code, "HATCH_COVER_INFILL")
            hrects.append((cu0 - 3, cu1 + 3, cv0 - 3, cv1 + 3))
        else:
            panel(f, f"{code}_P{i+1}", u0, u1, 0, HT, "u", rails, posts(u0, u1), cuts)
    spoly = [(0, 0), (D, 0), (D, H - c - 9), (D - c - 4, HT), (c + 4, HT), (0, H - c - 9)]
    pcs = [rect(bnd[j] if j else -1, bnd[j + 1] if j < 3 else D + 1, -1, HT + 1) for j in range(4)]
    plates(f, code, spoly, pcs, hrects)

# --- дах ---
rf = F["RF"]; ustr = [65, 688.3, 1311.7, 1935]
rc = {(0, 0): (1, 1, c), (0, 1): (1, -1, c - D), (1, 0): (-1, 1, c - W), (1, 1): (-1, -1, c - W - D)}
for i in range(3):
    for j, (va, vb) in enumerate([(65, 1150), (1150, 2235)]):
        cuts = []
        if i == 0: cuts.append(rc[(0, j)])
        if i == 2: cuts.append(rc[(1, j)])
        panel(rf, f"RF_P{i+1}{'AB'[j]}", ustr[i], ustr[i + 1], va, vb, "v", [ustr[i] + hb, (ustr[i] + ustr[i + 1]) / 2, ustr[i + 1] - hb], divide(va, vb, 450), cuts)
rpoly = [(c + 9, 0), (W - c - 9, 0), (W, c + 9), (W, D - c - 9), (W - c - 9, D), (c + 9, D), (0, D - c - 9), (0, c + 9)]
rpieces = [rect(a, b, e, f_) for a, b in [(-1, 688.3), (688.3, 1311.7), (1311.7, W + 1)] for e, f_ in [(-1, 1150), (1150, D + 1)]]
plates(rf, "RF", rpoly, rpieces)
# --- підлога ---
fl = F["FL"]
for i in range(3):
    for j, (va, vb) in enumerate([(65, 1100), (1200, 2235)]):
        panel(fl, f"FL_P{i+1}{'AB'[j]}", ustr[i], ustr[i + 1], va, vb, "v", [ustr[i] + hb, ustr[i + 1] - hb], divide(va, vb, 520))
fpieces = [rect(a, b, e, f_) for a, b in [(64, 688.3), (688.3, 1311.7), (1311.7, 1936)] for e, f_ in [(64, 1150), (1150, 2236)]]
plates(fl, "FL", rect(65, W - 65, 65, D - 65), fpieces, desc="лист підлоги 5 мм (приварений до рами панелі підлоги)",
       grp=lambda k: f"FRAME_FL_P{k // 2 + 1}{'AB'[k % 2]}")

# --- рами кутових фасок вершин (зварні, на вус 60°) ---
Ltri = c * R2; htri = Ltri * math.sqrt(3) / 2; rin = Ltri / (2 * math.sqrt(3))
TRI = {}
for k, (px, py, ex, ey) in enumerate([(0, 0, (1, 0, 0), (0, 1, 0)), (W, 0, (-1, 0, 0), (0, 1, 0)), (W, D, (-1, 0, 0), (0, -1, 0)), (0, D, (1, 0, 0), (0, -1, 0))]):
    Pv = V(px, py, H); ex_ = V(*ex); ey_ = V(*ey)
    A = Pv + ex_ * c; B = Pv + ey_ * c; Cc = Pv - V(0, 0, c)
    n = (-ex_ - ey_ + V(0, 0, 1)).normalized(); U = (B - A).normalized(); Vv = n.cross(U)
    if Vv.z > 0: A, B = B, A; U = (B - A).normalized(); Vv = n.cross(U)
    code = f"T{k+1}"
    tf = Face(code, A.toTuple(), U.toTuple(), Vv.toTuple(), f"Кутова фаска {k+1}", Ltri, htri)
    I = (Ltri / 2, rin); verts = [(0, 0), (Ltri, 0), (Ltri / 2, htri)]
    sc = lambda s_: [(I[0] + (x - I[0]) * s_, I[1] + (y - I[1]) * s_) for x, y in verts]
    outer = sc((rin - XD) / rin); inner = sc((rin - XD - tb) / rin); mid = sc((rin - XD - hb) / rin)
    specs = []
    for m in range(3):
        poly = [outer[m], outer[(m + 1) % 3], inner[(m + 1) % 3], inner[m]]
        ax = ((mid[(m + 1) % 3][0] - mid[m][0]), (mid[(m + 1) % 3][1] - mid[m][1])); L_ = math.hypot(*ax); ax = (ax[0] / L_, ax[1] / L_)
        specs.append(tube(tf, f"{code}_T{m+1}", poly, ax, mid[m], f"CORNER_{code}", "рама кутової фаски (вус 60°)", kind="tri"))
    ii = (rin - XD - tb - 3) / rin
    add(f"{code}_infill", prism(tf, sc(ii), tp + 5, tp + 55), "infill", "заповнювач 50 мм", code, f"INFILL_{code}")
    e3 = 3; tri = [(e3 * math.sqrt(3), e3), (Ltri - e3 * math.sqrt(3), e3), (Ltri / 2, htri - 2 * e3)]
    TRI[code] = dict(face=tf, A=A, B=B, C=Cc, specs=specs)
    TRI[code]["tri"] = tri
    plates(tf, code, tri, [tri])

# ======================= ДВЕРІ ТА ЛЮК: ПЕТЛІ, РУЧКИ, ЗАПОРИ; ЛАВКИ (ред. 5) =======================
# Петля — дві зварні половини: опорна пластина 5 мм на зовнішньому листі + «млинці» 5 мм
# (лазер) навколо осі Ø16; млинці половин чергуються, зазор 1 мм. Половина на стіні — болтами крізь лист і стійку,
# половина на полотні — крізь лист полотна й трубу рами полотна. Полотно відчиняється назовні.
# Запор: вісь Ø20 крізь лист і трубу полотна; зовні та всередині — ручка-важіль і захисна пластина 70×70×5
# (закриває отвір, щілин немає); всередині — язик 30×8, заходить за відповідну планку на стійці прорізу.
SOLIDS = {}
HW_OBS = []            # (ім'я, форма, bb) — перешкоди для болтів
HW_PARTS = []          # (ім'я, форма, cat, desc, face, group)
HW_HINGE_BOLTS = []    # (face, u, v, half_name, door_side, cover_name)
LINER_EXTRA = collections.defaultdict(list)
SHEET_CUTS = collections.defaultdict(list)   # ім'я листа полотна -> [(u, v, D)]
TUBE_EXTRA_HOLES = []  # (spec, P3, dir3, D, note)
HW_COUNT = collections.Counter()
PL_T, PIN_R, PIN_HOLE, KN_R = 5.0, 8.0, 8.25, 16.0

def _bb(s):
    b = s.BoundingBox(); return ([b.xmin, b.ymin, b.zmin], [b.xmax, b.ymax, b.zmax])
def hw(name, shape, cat, desc, face, group, obstacle=True):
    HW_PARTS.append((name, shape, cat, desc, face, group))
    if obstacle: HW_OBS.append((name, shape, _bb(shape)))
def hplane(face, v0):
    return cq.Plane(origin=face.pt(0, v0, 0).toTuple(), xDir=face.U.toTuple(), normal=face.V.toTuple())   # x = u, y = d
def pancake(face, v0, ua, da, u0, u1):
    pl = hplane(face, v0); Wp = lambda: cq.Workplane(pl)
    s = Wp().moveTo(ua, da).circle(KN_R).extrude(PL_T).union(Wp().polyline([(u0, da - KN_R), (u1, da - KN_R), (u1, -PL_T), (u0, -PL_T)]).close().extrude(PL_T))
    return s.cut(Wp().moveTo(ua, da).circle(PIN_HOLE).extrude(PL_T)).val()
def cyl(face, u, v, d, vec, L, r):
    return cq.Solid.makeCylinder(r, L, face.pt(u, v, d), vec)

def hinge(face, tag, ua, vc, n_pl, wall_u, door_u, hb_h, bolt_dv, wall_bolt_u, door_bolt_u, door_group, door_sheet):
    """ua — вісь (між краєм листа стіни та краєм полотна), da — вісь над листом; n_pl — кількість млинців"""
    da = -(PL_T + KN_R)
    Hs = n_pl * PL_T + (n_pl - 1) * 1.0; v0 = vc - Hs / 2
    wbase = prism(face, rect(wall_u[0], wall_u[1], vc - hb_h / 2, vc + hb_h / 2), -PL_T, 0)
    dbase = prism(face, rect(door_u[0], door_u[1], vc - hb_h / 2, vc + hb_h / 2), -PL_T, 0)
    W_, D_ = wbase, dbase
    for k in range(n_pl):
        vk = v0 + k * (PL_T + 1.0)
        if k % 2 == 0: W_ = W_.fuse(pancake(face, vk, ua, da, ua - 50, ua))
        else: D_ = D_.fuse(pancake(face, vk, ua, da, ua, ua + 50))
    W_ = W_.clean(); D_ = D_.clean()
    pin = cyl(face, ua, v0 - 6, da, face.V, Hs + 12, PIN_R).fuse(cyl(face, ua, v0 + Hs + 1, da, face.V, 5, 13)).clean()
    SOLIDS[f"HINGE_{tag}_W"] = W_; SOLIDS[f"HINGE_{tag}_L"] = D_
    HW_OBS.append((f"HINGE_{tag}_W", W_, _bb(W_))); HW_OBS.append((f"HINGE_{tag}_L", D_, _bb(D_)))
    hw(f"PIN_{tag}", pin, "hardware", f"вісь петлі Ø16, L={Hs + 17:.0f} (з головкою Ø26), шплінт знизу", face.code, f"PIN_{tag}")
    for dv in (-bolt_dv, bolt_dv):
        HW_HINGE_BOLTS.append((face, wall_bolt_u, vc + dv, f"HINGE_{tag}_W", False, None))
        HW_HINGE_BOLTS.append((face, door_bolt_u, vc + dv, f"HINGE_{tag}_L", True, door_sheet))
    HW_COUNT["млинців"] += n_pl; HW_COUNT["петель"] += 1

def bar_handle(face, name, uc, v, L, d_base, outward, group, desc):
    dv = face.n if outward else -face.n; s = 1 if outward else -1
    legs = [cyl(face, u, v, d_base, dv, 60, 10) for u in (uc - L / 2, uc + L / 2)]
    grip = cyl(face, uc - L / 2 - 10, v, d_base - s * 50, face.U, L + 20, 10)
    shp = legs[0].fuse(legs[1]).fuse(grip).clean()
    hw(name, shp, "hardware", desc, face.code, group); HW_COUNT["ручок"] += 1

def latch(face, tag, us, vs, tube_spec, sheet_name, keeper_u, keeper_group, Lt=70):
    sp = cyl(face, us, vs, -13, -face.n, 113, 10)
    cross = cyl(face, us, vs - 25, 88, face.V, 50, 4.25)
    outer = sp.fuse(prism(face, rect(us - 35, us + 35, vs - 35, vs + 35), -5, 0)).fuse(prism(face, rect(us - 100, us + 12, vs - 12.5, vs + 12.5), -13, -5)).clean().cut(cross)
    inner = prism(face, rect(us - 35, us + 35, vs - 35, vs + 35), 65, 70).fuse(prism(face, rect(us - 15, us + Lt, vs - 15, vs + 15), 70, 78))
    inner = inner.fuse(cyl(face, us, vs, 78, -face.n, 20, 18)).fuse(prism(face, rect(us - 100, us, vs - 12.5, vs + 12.5), 90, 98)).clean()
    inner = inner.cut(cyl(face, us, vs, 60, -face.n, 45, 10.25)).cut(cross)
    hw(f"LATCH_{tag}_OUT", outer, "hardware", "запор: вісь Ø20 + зовнішня ручка-важіль 112×25×8 + захисна пластина 70×70×5 (зварн.)", face.code, f"LATCH_{tag}_OUT")
    hw(f"LATCH_{tag}_IN", inner, "hardware", "запор: внутр. захисна пластина 70×70×5 + язик 85×30×8 + втулка Ø36 + важіль (зварн.), штифт/болт М8 крізь вісь", face.code, f"LATCH_{tag}_IN")
    keeper = prism(face, rect(keeper_u[0], keeper_u[1], vs - 40, vs + 40), 65, 70)
    hw(f"KEEPER_{tag}", keeper, "hardware", "відповідна планка запору 80×38×5 (приварена до стійки прорізу)", face.code, keeper_group)
    SHEET_CUTS[sheet_name].append((us, vs, 21))
    TUBE_EXTRA_HOLES.append((tube_spec, face.pt(us, vs, tp), -face.n, 21, f"вісь запору {tag}"))
    TUBE_EXTRA_HOLES.append((tube_spec, face.pt(us, vs, FD), face.n, 21, f"вісь запору {tag}"))
    HW_COUNT["запорів"] += 1

spec_of = {s["tag"]: s for s in TUBES}
# --- двері: петлі зліва (вісь між краєм листа стіни 617 і краєм полотна 620), запори справа ---
uaD = (door_rect[0] + dU0 - 20) / 2
for k, vc in enumerate((260, 975, 1690)):
    hinge(fr, f"D{k+1}", uaD, vc, 8, (525, uaD - 3.5), (uaD + 3, uaD + 95), 140, 45, 580, a0 + hb, "DOOR_LEAF", "DOOR_plate")
for k, vs in enumerate((500, 1500)):
    latch(fr, f"D{k+1}", a1 - hb, vs, spec_of["DOOR_T2"], "DOOR_plate", (jr - hb + 2, jr + hb), "FRAME_FR_P2")
bar_handle(fr, "HANDLE_D_OUT", 1100, 1000, 300, 0, True, "DOOR_LEAF", "ручка дверей зовнішня Ø20, 300 мм (приварена до листа)")
bar_handle(fr, "HANDLE_D_IN", 1100, bm, 300, FD, False, "DOOR_LEAF", "ручка дверей внутрішня Ø20, 300 мм (приварена до труби рами)")
# --- люк ---
hz = FACE[HATCH_SIDE]["hatch"]; fh = F[HATCH_SIDE]
hpanel = f"{HATCH_SIDE}_P{HATCH_POS[HATCH_SIDE] + 1}H"
cu0_ = hz["u0"] - 20; hole_u0 = cu0_ - 3
uaH = (hole_u0 + cu0_) / 2
p_end = [s for s in TUBES if s["face"] is fh and s["tag"].startswith(f"{HATCH_SIDE}_P{HATCH_POS[HATCH_SIDE]}_") and "_SE" in s["tag"]]
pe_u = max(((s["p1"][0] + s["p2"][0]) / 2 for s in p_end), key=lambda x: x)       # крайня стійка сусідньої панелі
for k, vc in enumerate((hz["v0"] + 68, (hz["v0"] + hz["v1"]) / 2, hz["v1"] - 68)):
    hinge(fh, f"H{k+1}", uaH, vc, 6, (uaH - 93, uaH - 3.5), (uaH + 3, uaH + 93), 110, 35, pe_u, hz["u0"] + 15 + hb, "HATCH_COVER", "HATCH_plate")
vsH = (hz["v0"] + hz["v1"]) / 2
latch(fh, "H1", hz["u1"] - 15 - hb, vsH, spec_of["HATCH_T2"], "HATCH_plate", (hz["u1"] + 2, hz["u1"] + tb), f"FRAME_{hpanel}")
LINER_EXTRA[HATCH_SIDE].append(rect(hz["u1"] - 10, hz["u1"] + 55, vsH - 70, vsH + 70))
uc_h = (hz["u0"] + hz["u1"]) / 2 - 40
bar_handle(fh, "HANDLE_H_OUT", uc_h, vsH, 200, 0, True, "HATCH_COVER", "ручка люка зовнішня Ø20, 200 мм")
bar_handle(fh, "HANDLE_H_IN", uc_h, hz["v1"] - 3 - hb, 200, FD, False, "HATCH_COVER", "ручка люка внутрішня Ø20, 200 мм")

# --- лавки 2 шт.: зварний каркас із труби 40×40×2 + 4 дошки 80×28 ---
def sqt(face, u0, u1, v0, v1, d0, d1, ax, t=2.0):
    o = prism(face, rect(u0, u1, v0, v1), d0, d1)
    if ax == "u": i_ = prism(face, rect(u0 - 1, u1 + 1, v0 + t, v1 - t), d0 + t, d1 - t)
    elif ax == "v": i_ = prism(face, rect(u0 + t, u1 - t, v0 - 1, v1 + 1), d0 + t, d1 - t)
    else: i_ = prism(face, rect(u0 + t, u1 - t, v0 + t, v1 - t), d0 - 1, d1 + 1)
    return o.cut(i_)
BU0, BU1, BD0, BD1, BV0, BVT = 250, 2050, 95, 445, tp + th, 445
for code in ("LT", "RT"):
    f = F[code]; side = code[0]; mem = []
    for d0 in (BD0, BD1 - 40):
        mem.append(sqt(f, BU0, BU1, BV0, BV0 + 40, d0, d0 + 40, "u")); mem.append(sqt(f, BU0, BU1, BVT - 40, BVT, d0, d0 + 40, "u"))
    for u_ in (BU0, (BU0 + BU1) / 2 - 20, BU1 - 40):
        for d0 in (BD0, BD1 - 40): mem.append(sqt(f, u_, u_ + 40, BV0 + 40, BVT - 40, d0, d0 + 40, "v"))
        for v0 in (BV0, BVT - 40): mem.append(sqt(f, u_, u_ + 40, v0, v0 + 40, BD0 + 40, BD1 - 40, "d"))
    fr_ = mem[0]
    for m in mem[1:]: fr_ = fr_.fuse(m)
    hw(f"BENCH_{side}", fr_.clean(), "bench", "каркас лавки, труба 40×40×2 (зварний), 1800×350, висота 473", code, f"BENCH_{side}")
    sl = [prism(f, rect(BU0 - 20, BU1 + 20, BVT, BVT + 28), BD0 + k * 90, BD0 + k * 90 + 80) for k in range(4)]
    s_ = sl[0]
    for x in sl[1:]: s_ = s_.fuse(x)
    hw(f"BENCH_{side}_SLATS", s_, "wood", "сидіння лавки: 4 дошки 80×28×1840 (сосна, шліфовані), саморізи до каркаса", code, f"BENCH_{side}_SLATS")
    HW_COUNT["лавок"] += 1

for sp_, P3_, d3_, D_, n_ in TUBE_EXTRA_HOLES: sp_["holes"].append((P3_, d3_, D_, n_))

# ======================= БОЛТИ: УСІ НАСКРІЗНІ Ø11 (ред. 4) =======================
# Болт проходить крізь ОБИДВІ стінки кожної труби на своїй осі (і лист, якщо впирається в обшивку).
# Головка — зовні на листі (або у вільній комірці), гайка — з іншого боку пакета.
# Зони головки/гайки перевіряються на зіткнення зі сталлю; у заповнювачі, пінофолі та профнастилі — вирізи.
E = [V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)]
MG = 12.0            # мін. відстань осі болта від ребра труби (отвір цілком на плоскій стінці)
CL_R = 14.0          # радіус зони під головку/гайку/ключ
CUT_R = 15.0         # радіус вирізу в заповнювачі/облицюванні
HEAD_K = 6.4; WASH = 2.0; NUT_M = 10.0
BOLT_STD = [30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 90, 100, 110, 120, 130, 140, 150, 160, 180, 200, 220, 240, 260]
PLATE_SURF = [(0, tp, -1, "LT"), (0, W - tp, 1, "RT"), (1, tp, -1, "FR"), (1, D - tp, 1, "BK"), (2, HT, 1, "RF"), (2, tp, -1, "FL")]
BOLTS = []; ZONES = []; HOLES_X = collections.defaultdict(list)

def comp(v, i): return (v.x, v.y, v.z)[i]
def P3(i, s, j, pj, k, pk):
    a = [0, 0, 0]; a[i] = s; a[j] = pj; a[k] = pk; return V(*a)
def aligned(sp):
    if sp["kind"] == "box": return True
    if sp["kind"] in ("door", "tri") or "DIAG" in sp["tag"]: return False
    a = sp["ax3"]; return max(abs(a.x), abs(a.y), abs(a.z)) > 0.999 and max(abs(sp["face"].n.x), abs(sp["face"].n.y), abs(sp["face"].n.z)) > 0.999
def axis_of(sp):
    if sp["kind"] == "box": return sp["axis"]
    a = sp["ax3"]; return max(range(3), key=lambda i: abs([a.x, a.y, a.z][i]))
def pip(poly, u, v):
    ins = False; n = len(poly)
    for a in range(n):
        (x1, y1), (x2, y2) = poly[a], poly[(a + 1) % n]
        if (y1 > v) != (y2 > v) and u < x1 + (v - y1) * (x2 - x1) / (y2 - y1): ins = not ins
    return ins
def dseg(u, v, p, q):
    dx, dy = q[0] - p[0], q[1] - p[1]; L2 = dx * dx + dy * dy
    t = 0 if L2 == 0 else max(0, min(1, ((u - p[0]) * dx + (v - p[1]) * dy) / L2))
    return math.hypot(u - p[0] - t * dx, v - p[1] - t * dy)
def inside_m(poly, u, v, m):
    return pip(poly, u, v) and min(dseg(u, v, poly[a], poly[(a + 1) % len(poly)]) for a in range(len(poly))) >= m
def bb_ov(a, b, tol=0.3): return all(a[0][x] < b[1][x] - tol and b[0][x] < a[1][x] - tol for x in range(3))
def shp_bb(s):
    b = s.BoundingBox(); return ([b.xmin, b.ymin, b.zmin], [b.xmax, b.ymax, b.zmax])

# --- перешкоди ---
ALN = [s for s in TUBES if s["kind"] == "door" or aligned(s)]
OSH = []      # (ім'я, форма, bb) — не осьові: діагоналі, рами фасок, листи фасок, кутики
for s in TUBES:
    if s["kind"] != "door" and not aligned(s):
        s["solid0"] = prism(s["face"], s["poly"], s["d0"], s["d0"] + s["h"]); OSH.append((s["tag"], s["solid0"], shp_bb(s["solid0"])))
for code, T in TRI.items():
    sh_ = prism(T["face"], T["tri"], 0, tp); OSH.append((f"PL_{code}", sh_, shp_bb(sh_)))
OSH += HW_OBS
OBX = []      # (bb, ім'я) — осьові габарити: колона, кутики прогону, двері/люк, листи обшивки
OBX += [(([0, 0, 0], [tp, D, H]), "PL_LT"), (([W - tp, 0, 0], [W, D, H]), "PL_RT"), (([0, 0, 0], [W, tp, H]), "PL_FR"),
        (([0, D - tp, 0], [W, D, H]), "PL_BK"), (([0, 0, HT], [W, D, H]), "PL_RF"), (([0, 0, 0], [W, D, tp]), "PL_FL")]
for p in parts:
    if p["name"] in ("DOOR_plate", "HATCH_plate"): OBX.append((shp_bb(p["shape"]), p["name"]))

def line_items(i, pj, pk, extra, allow_door=False):
    j, k = [x for x in range(3) if x != i]; items = []
    for s in TUBES + BOXES:
        lo, hi = s["bb"]
        if not (lo[j] < pj < hi[j] and lo[k] < pk < hi[k]): continue
        if s["kind"] == "box" or s["kind"] == "door" or aligned(s):
            ok = (s["kind"] != "door" or allow_door) and lo[j] + MG <= pj <= hi[j] - MG and lo[k] + MG <= pk <= hi[k] - MG and axis_of(s) != i
            items.append((lo[i], hi[i], s, ok))
        else:
            f = s["face"]
            if abs(comp(f.n, i)) < 0.999:
                items.append((lo[i], hi[i], s, "?"))         # похила труба на шляху — перевіримо формою
                continue
            u, v = f.uv(P3(i, 0, j, pj, k, pk))
            if pip(s["poly"], u, v):
                a = comp(f.pt(u, v, s["d0"]), i); b = comp(f.pt(u, v, s["d0"] + s["h"]), i)
                items.append((min(a, b), max(a, b), s, inside_m(s["poly"], u, v, MG)))
    for lo_, hi_, nm in extra: items.append((lo_, hi_, nm, True))
    return items

def walk(items, s0, sgn):
    chain = []; cur = s0
    while True:
        nxt = [it for it in items if it[3] != "?" and abs((it[0] if sgn > 0 else it[1]) - cur) < 0.1]
        if not nxt: return chain, cur, True
        it = nxt[0]
        if it[3] is not True: return chain, cur, False
        chain.append(it); cur = it[1] if sgn > 0 else it[0]

def zone_free(z, excl):
    for s in ALN + BOXES:
        if s["tag"] not in excl and bb_ov(z, s["bb"]): return False
    for bb_, nm in OBX:
        if nm not in excl and bb_ov(z, bb_): return False
    zb = None
    for nm, shp, sbb in OSH:
        if nm in excl or not bb_ov(z, sbb): continue
        if zb is None: zb = gbox(z[0][0], z[1][0], z[0][1], z[1][1], z[0][2], z[1][2])
        if zb.intersect(shp).Volume() > 0.5: return False
    for zz in ZONES:
        if bb_ov(z, zz["bb"]): return False
    return True

def pick_len(need):
    for L in BOLT_STD:
        if L >= need: return L
    return int(math.ceil(need / 20) * 20)

FAILS = collections.Counter(); LASTF = [0]
def fail(n):
    FAILS[n] += 1; LASTF[0] = n; return None
def make_bolt(i, pj, pk, s0, extra=(), kind="стик", excl=(), allow_door=False, head_end=None):
    j, k = [x for x in range(3) if x != i]
    items = line_items(i, pj, pk, extra, allow_door)
    if any(it[3] != "?" and it[0] < s0 - 0.1 and it[1] > s0 + 0.1 for it in items): return fail(1)
    cm, em, okm = walk(items, s0, -1); cp, ep, okp = walk(items, s0, 1)
    if not (okm and okp): return fail(2)
    chain = cm[::-1] + cp
    if not chain: return fail(3)
    ends = []
    for e_, sg in ((em, -1), (ep, 1)):
        pl = [ps for ps in PLATE_SURF if ps[0] == i and abs(ps[1] - e_) < 0.1 and ps[2] == sg]
        if pl:
            code = pl[0][3]; u, v = F[code].uv(P3(i, e_, j, pj, k, pk))
            if FACE[code]["outline"] is None or not inside_m(FACE[code]["outline"], u, v, 15): return fail(4)
            if any(r[0] - 15 < u < r[1] + 15 and r[2] - 15 < v < r[3] + 15 for r in FACE[code]["hole_rects"]): return fail(5)
            ends.append(("cut" if code == "FL" else "plate", e_, sg, code, (u, v)))
        else: ends.append(("free", e_, sg, None, None))
    if ends[0][0] != "free" and ends[1][0] != "free": return fail(6)
    for en in ends:
        if en[0] == "plate":
            zb_ = [[0, 0, 0], [0, 0, 0]]; o1 = en[1] + en[2] * tp; o2 = o1 + en[2] * (WASH + HEAD_K + 1)
            zb_[0][i], zb_[1][i] = min(o1, o2), max(o1, o2); zb_[0][j], zb_[1][j], zb_[0][k], zb_[1][k] = pj - CL_R, pj + CL_R, pk - CL_R, pk + CL_R
            if not zone_free(zb_, set()): return fail(12)
    names = {it[2] if isinstance(it[2], str) else it[2]["tag"] for it in chain} | set(excl)
    # похилі труби на шляху стрижня
    shank = [[0, 0, 0], [0, 0, 0]]; shank[0][i] = em; shank[1][i] = ep
    shank[0][j], shank[1][j], shank[0][k], shank[1][k] = pj - 6, pj + 6, pk - 6, pk + 6
    if not zone_free(shank, names | {"PL_LT", "PL_RT", "PL_FR", "PL_BK", "PL_RF", "PL_FL"} | ({"DOOR_plate", "HATCH_plate"} if allow_door else set())): return fail(7)
    grip = (ep - em) + sum(tp for e in ends if e[0] == "plate")
    head = 0 if ends[0][0] != "free" else (1 if ends[1][0] != "free" else 0)
    if head_end is not None and ends[head_end][0] == "free": head = head_end
    choice = None
    for h in ([head] if (ends[head][0] != "free" or head_end is not None) else [0, 1]):
        n_ = 1 - h
        wh = 0 if ends[h][0] == "cut" else WASH
        L = pick_len(grip + wh + WASH + NUT_M + 2)
        zs = []
        def zone(en, ln):
            _, e_, sg, _, _ = en; a = [0, 0, 0]; b = [0, 0, 0]
            a[i], b[i] = min(e_, e_ + sg * ln), max(e_, e_ + sg * ln)
            a[j], b[j], a[k], b[k] = pj - CL_R, pj + CL_R, pk - CL_R, pk + CL_R
            return (a, b)
        if ends[h][0] == "free": zs.append(("head", zone(ends[h], wh + HEAD_K + 1)))
        zs.append(("nut", zone(ends[n_], L - grip - wh + 1)))
        if all(zone_free(z, names) for _, z in zs): choice = (h, L, wh, zs); break
    if choice is None: return fail(8)
    h, L, wh, zs = choice
    # отвори в трубах і перевірка конфліктів
    newh = []
    for lo_, hi_, s, ok in chain:
        if isinstance(s, str): continue
        for P_, d_ in ((P3(i, lo_, j, pj, k, pk), E[i]), (P3(i, hi_, j, pj, k, pk), -E[i])):
            for q in s["holes"]:
                if (q[0] - P_).Length < 25 and abs(q[1].dot(d_)) > 0.99: return fail(9)
            newh.append((s, P_, d_))
        for ax2, c2 in s.get("shanks", []):
            if ax2 != i:
                m = 3 - i - ax2; c1 = [0, 0, 0]; c1[j] = pj; c1[k] = pk
                if abs(c2[m] - c1[m]) < 14: return fail(10)
            elif math.hypot(c2[j] - pj, c2[k] - pk) < 25: return fail(11)
    # фіксація
    bid = len(BOLTS) + 1
    for s, P_, d_ in newh: s["holes"].append((P_, d_, P["hole"], f"болт B{bid:03d} ({kind})"))
    for lo_, hi_, s, ok in chain:
        if isinstance(s, str): HOLES_X[s].append((P3(i, lo_ - 2, j, pj, k, pk), E[i], hi_ - lo_ + 4))
        else:
            cv = [0, 0, 0]; cv[j] = pj; cv[k] = pk; s.setdefault("shanks", []).append((i, cv))
    for en in ends:
        if en[0] == "plate": FACE[en[3]]["holes"].append((round(en[4][0], 1), round(en[4][1], 1)))
        if en[0] == "cut": FACE[en[3]]["cutouts"].append((round(en[4][0], 1), round(en[4][1], 1), 26))
    for kind_z, z in zs: ZONES.append(dict(bb=z, kind=kind_z, bolt=bid, axis=i, c=(pj, pk), r=CUT_R))
    eh, en_ = ends[h], ends[1 - h]
    sh_ = eh[1] + eh[2] * (tp if eh[0] == "plate" else 0)            # опорна площина головки
    sn_ = en_[1]
    dirv = E[i] * (-eh[2])
    BOLTS.append(dict(id=f"B{bid:03d}", kind=kind, axis="XYZ"[i], p=P3(i, (em + ep) / 2, j, pj, k, pk).toTuple(),
                      head=P3(i, sh_, j, pj, k, pk), dir=dirv, grip=round(grip, 1), L=L, wh=wh,
                      members=[it[2] if isinstance(it[2], str) else it[2]["tag"] for it in chain],
                      head_on={"plate": "на листі зовні", "cut": "у вирізі листа підлоги", "free": "всередині"}[eh[0]],
                      nut_on=("у комірці / під облицюванням" if en_[0] == "free" else "")))
    return BOLTS[-1]

# --- прогони та колона (геометрія), опорні кутики ---
yc = D / 2; zf = tp + P["gb"]; zg1 = HT - th; zg0 = zg1 - P["gh"]
def boxspec(name, x0, x1, y0, y1, z0, z1, t, axis, desc):
    s = dict(tag=name, bb=([x0, y0, z0], [x1, y1, z1]), t=t, axis=axis, holes=[], group=name, desc=desc, kind="box"); BOXES.append(s); return s
GF = boxspec("GIRDER_floor", 65, W - 65, yc - 50, yc + 50, tp, tp + 60, P["gt"], 0, "прогон підлоги 100x60x4 (лежачи)")
GR = boxspec("GIRDER_roof", 65, W - 65, yc - 30, yc + 30, zg0, zg1, P["gt"], 0, "прогон даху 100x60x4")
t8 = 8
for side, xw, sgn in (("L", 65, 1), ("R", W - 65, -1)):
    y0_, y1_ = yc - 40, yc + 40
    vx0, vx1 = (xw, xw + t8) if sgn > 0 else (xw - t8, xw)
    hx0, hx1 = (xw, xw + 80) if sgn > 0 else (xw - 80, xw)
    SOLIDS[f"SEAT_{side}"] = gbox(vx0, vx1, y0_, y1_, zg0 - 80, zg0).fuse(gbox(hx0, hx1, y0_, y1_, zg0 - t8, zg0)).clean()
    OBX.append((([vx0, y0_, zg0 - 80], [vx1, y1_, zg0]), f"SEAT_{side}")); OBX.append((([hx0, y0_, zg0 - t8], [hx1, y1_, zg0]), f"SEAT_{side}"))
cx0, cx1 = W / 2 - P["bp"] / 2, W / 2 + P["bp"] / 2; cy0, cy1 = yc - P["bp"] / 2, yc + P["bp"] / 2
SOLIDS["COLUMN_base"] = gbox(cx0, cx1, cy0, cy1, zf, zf + P["bp_t"]); SOLIDS["COLUMN_top"] = gbox(cx0, cx1, cy0, cy1, zg0 - P["bp_t"], zg0)
SOLIDS["COLUMN_tube"] = gbox(W / 2 - 40, W / 2 + 40, yc - 40, yc + 40, zf + P["bp_t"], zg0 - P["bp_t"]).cut(gbox(W / 2 - 36, W / 2 + 36, yc - 36, yc + 36, zf, zg0))
OBX += [(([cx0, cy0, zf], [cx1, cy1, zf + P["bp_t"]]), "COLUMN_base"), (([cx0, cy0, zg0 - P["bp_t"]], [cx1, cy1, zg0]), "COLUMN_top"),
        (([W / 2 - 40, yc - 40, zf], [W / 2 + 40, yc + 40, zg0]), "COLUMN_tube")]

# --- 1. кутики рам фасок: кутик 50×50×5 зі зрізом торця, приварений до рами фаски, до діагоналі стіни/даху — болт ---
def find_diag(face_code, edge_dir, near):
    best = None
    for s in TUBES:
        if s["face"].code != face_code or "DIAG" not in s["tag"]: continue
        if abs(s["ax3"].dot(edge_dir)) < 0.999: continue
        f = s["face"]; c3 = f.pt((s["p1"][0] + s["p2"][0]) / 2, (s["p1"][1] + s["p2"][1]) / 2, 35)
        d = (c3 - near).Length
        if best is None or d < best[0]: best = (d, s)
    return best[1] if best else None
def wall_of(Pa, Pb):
    if abs(Pa.z - H) < 1 and abs(Pb.z - H) < 1: return "RF"
    if abs(Pa.y) < 1 and abs(Pb.y) < 1: return "FR"
    if abs(Pa.y - D) < 1 and abs(Pb.y - D) < 1: return "BK"
    if abs(Pa.x) < 1 and abs(Pb.x) < 1: return "LT"
    if abs(Pa.x - W) < 1 and abs(Pb.x - W) < 1: return "RT"
def slab3(pts, vec):
    w = cq.Wire.makePolygon([cq.Vector(*p.toTuple()) for p in pts], close=True)
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), cq.Vector(*vec.toTuple()))
AL, AT, AH, AW = 40.0, 5.0, 50.0, 50.0       # довжина полиці вздовж діагоналі, товщина, висота вертикальної полиці, ширина полиці
TANC = math.tan(math.radians(90 - 54.7356))  # 0.7071: зріз торця по площині рами фаски
ANGLES = []
for code, T in TRI.items():
    tf = T["face"]; A, B, Cc = T["A"], T["B"], T["C"]; cent = (A + B + Cc) * (1 / 3)
    for m, (Pa, Pb) in enumerate([(A, B), (B, Cc), (Cc, A)]):
        fc = wall_of(Pa, Pb); Fc = F[fc]
        e = (Pb - Pa).normalized(); Lr = (Pb - Pa).Length
        nF = -Fc.n; nT = -tf.n
        wF = nF.cross(e)
        if fc == "RF": wF = wF if (V(W / 2, D / 2, H) - Pa).dot(wF) > 0 else -wF
        else: wF = wF if wF.z < 0 else -wF
        wT = nT.cross(e); wT = wT if (cent - Pa).dot(wT) > 0 else -wT
        assert abs(wT.dot(wF) + COSA) < 1e-3 and abs(wT.dot(nF) - SINA) < 1e-3, "геометрія фаски"
        tsp = [s for s in T["specs"] if abs(s["ax3"].dot(e)) > 0.999][0]
        dsp = find_diag(fc, e, Pa + e * (Lr / 2))
        def proj(s):
            f = s["face"]; a_ = f.pt(*s["p1"]); b_ = f.pt(*s["p2"]); return sorted([(a_ - Pa).dot(e), (b_ - Pa).dot(e)])
        it, idg = proj(tsp), proj(dsp)
        lo, hi = max(it[0], idg[0]) + 70, min(it[1], idg[1]) - 70
        i_ax = max(range(3), key=lambda q: abs(comp(nF, q))); j_, k_ = [x for x in range(3) if x != i_ax]
        for q_ in (0, 1):
            done = False
            for shift in (0, 25, -25, 50, -50, 75, -75):
                sb = lo + (hi - lo) * (0.25 if q_ == 0 else 0.75) + shift
                O0 = Pa + e * sb + wF * XD + nF * FD
                assert (O0 - (Pa + e * sb + wT * XD + nT * FD)).Length < 0.5
                e_lo = -30 if q_ == 0 else -20
                X = lambda x, y, z: O0 + wF * x + nF * y + e * z
                legA = slab3([X(0, 0, e_lo), X(AL, 0, e_lo), X(AL, AT, e_lo), X(-AT * TANC, AT, e_lo)], e * AW)
                eb = e_lo if q_ == 0 else e_lo + AW - AT
                legB = slab3([X(0, 0, eb), X(AL, 0, eb), X(AL, AH, eb), X(-AH * TANC, AH, eb)], e * AT)
                ang = legA.fuse(legB).clean()
                nm = f"{code}_ANG{m+1}{'ab'[q_]}"
                Pb_ = O0 + wF * 20                       # вісь болта: по осі діагоналі
                pj, pk = comp(Pb_, j_), comp(Pb_, k_)
                s_in = comp(Pb_, i_ax); s_out = comp(Pb_ + nF * AT, i_ax)
                b = make_bolt(i_ax, pj, pk, s_in, extra=[(min(s_in, s_out), max(s_in, s_out), nm)], kind="кутик рами фаски")
                if b:
                    SOLIDS[nm] = ang; OSH.append((nm, ang, shp_bb(ang)))
                    ANGLES.append(dict(name=nm, code=code, face=fc, diag=dsp["tag"], tri=tsp["tag"], bolt=b["id"]))
                    done = True; break
            if not done: print("!! кутик не встановлено", code, m, q_, "причина", LASTF[0])

# --- 1б. петлі дверей і люка: болти крізь опорну пластину петлі, лист і трубу ---
for face_, u_, v_, half_, door_side_, sheet_ in HW_HINGE_BOLTS:
    i_ = max(range(3), key=lambda q: abs(comp(face_.n, q))); j_, k_ = [x for x in range(3) if x != i_]
    ok_ = False
    for dv_ in (0, 8, -8, 16, -16):
        p_ = face_.pt(u_, v_ + dv_, 0); a_ = comp(face_.pt(u_, v_ + dv_, -PL_T), i_); s_ = comp(face_.pt(u_, v_ + dv_, tp), i_)
        he_ = 0 if a_ < comp(face_.pt(u_, v_ + dv_, FD), i_) else 1
        b_ = make_bolt(i_, comp(p_, j_), comp(p_, k_), s_, extra=[(min(a_, s_), max(a_, s_), half_)], kind="петля", allow_door=door_side_, head_end=he_)
        if b_:
            b_["head_on"] = "на пластині петлі зовні"
            if door_side_: SHEET_CUTS[sheet_].append((u_, v_ + dv_, P["hole"]))
            else: FACE[face_.code]["holes"].append((round(u_, 1), round(v_ + dv_, 1)))
            ok_ = True; break
    if not ok_: print("!! болт петлі", half_, u_, v_, LASTF[0])

# --- 2. опорні кутики прогону: до стійок бічної стіни та до прогону ---
for side, xw, sgn in (("L", 65, 1), ("R", W - 65, -1)):
    nm = f"SEAT_{side}"; wallc = "LT" if side == "L" else "RT"
    wsp = [s for s in TUBES if s["face"].code == wallc and "_SE" in s["tag"] and s["bb"][0][2] < zg0 - 40 < s["bb"][1][2]
           and abs(((s["bb"][0][1] + s["bb"][1][1]) / 2) - yc) < 45]
    for s in wsp:
        yy = (s["bb"][0][1] + s["bb"][1][1]) / 2
        for zz in (zg0 - 40, zg0 - 30, zg0 - 50):
            ext = [(min(xw, xw + sgn * t8), max(xw, xw + sgn * t8), nm)]
            if make_bolt(0, yy, zz, xw, extra=ext, kind="опорний кутик — стіна"): break
        else: print("!! болт кутика до стіни", side, s["tag"])
    for yy in (yc - 15, yc + 15):
        ok = False
        for xx in (xw + sgn * 55, xw + sgn * 45, xw + sgn * 62):
            if make_bolt(2, xx, yy, zg0, extra=[(zg0 - t8, zg0, nm)], kind="опорний кутик — прогон"): ok = True; break
        if not ok: print("!! болт кутика до прогону", side, yy, LASTF[0])

# --- 3. колона: пластини до прогонів наскрізними болтами ---
for xx in (W / 2 - 65, W / 2 + 65):
    for yy in (yc - 15, yc + 15):
        if not make_bolt(2, xx, yy, zg0, extra=[(zg0 - P["bp_t"], zg0, "COLUMN_top")], kind="колона — прогон даху"): print("!! колона верх", xx, yy, LASTF[0])
    for yy in (yc - 25, yc + 25):
        if not make_bolt(2, xx, yy, zf, extra=[(zf, zf + P["bp_t"], "COLUMN_base")], kind="колона — прогон підлоги"): print("!! колона низ", xx, yy)

# --- 4. стики зварних елементів між собою (за контактом граней) ---
cand = [s for s in TUBES + BOXES if aligned(s)]
for ia in range(len(cand)):
    A_ = cand[ia]
    for ib in range(ia + 1, len(cand)):
        B_ = cand[ib]
        if A_["group"] == B_["group"]: continue
        (alo, ahi), (blo, bhi) = A_["bb"], B_["bb"]
        for i in range(3):
            if abs(ahi[i] - blo[i]) < 0.05: cc = ahi[i]
            elif abs(bhi[i] - alo[i]) < 0.05: cc = alo[i]
            else: continue
            j, k = [x for x in range(3) if x != i]
            oj = (max(alo[j], blo[j]), min(ahi[j], bhi[j])); ok_ = (max(alo[k], blo[k]), min(ahi[k], bhi[k]))
            if oj[1] - oj[0] <= 0 or ok_[1] - ok_[0] <= 0: continue
            if axis_of(A_) == i or axis_of(B_) == i: continue
            Lj, Lk = oj[1] - oj[0], ok_[1] - ok_[0]
            jj, kk = j, k
            if Lj < Lk: jj, kk, oj, ok_, Lj, Lk = k, j, ok_, oj, Lk, Lj
            if Lk < 2 * MG: continue
            pk = (ok_[0] + ok_[1]) / 2
            a_, b_ = oj[0] + 60, oj[1] - 60
            if b_ - a_ < 0:
                if Lj >= 2 * MG + 10: pos = [(oj[0] + oj[1]) / 2]
                else: continue
            else:
                n = max(1, math.floor((b_ - a_) / P["hole_step"]) + 1)
                pos = [(a_ + b_) / 2] if n == 1 else [a_ + q * (b_ - a_) / (n - 1) for q in range(n)]
            for pj in pos:
                # якщо лінія вже прошита болтом (довгий пакет) — пропуск
                for sh in (0, 30, -30, 60, -60, 90, -90, 120, -120):
                    if not (oj[0] + MG <= pj + sh <= oj[1] - MG): continue
                    cv = [0, 0, 0]; cv[jj] = pj + sh; cv[kk] = pk
                    if make_bolt(i, cv[j], cv[k], cc, kind="стик елементів"): break
            break

# --- 5. кріплення листів обшивки: наскрізний болт лист + труба (+ усе, що далі на осі) ---
PB_FACES = {"FR": (1, tp), "BK": (1, D - tp), "LT": (0, tp), "RT": (0, W - tp), "RF": (2, HT)}
for code, (i, s0) in PB_FACES.items():
    f = F[code]; j, k = [x for x in range(3) if x != i]
    for sp in [s for s in TUBES if s["face"] is f and WALL_SEL(s["tag"])]:
        (u0, v0), (u1, v1) = sp["p1"], sp["p2"]; L = math.hypot(u1 - u0, v1 - v0)
        if L < 60: continue
        margin = 50
        if L < 2 * margin: ts = [0.5]
        else:
            n = max(1, math.ceil((L - 2 * margin) / P["hole_step"])); ts = [(margin + q * (L - 2 * margin) / n) / L for q in range(n + 1)]
        du, dv = (u1 - u0) / L, (v1 - v0) / L
        for t_ in ts:
            u = u0 + (u1 - u0) * t_; v = v0 + (v1 - v0) * t_
            if any(math.hypot(u - a, v - b) < 70 for a, b in FACE[code]["holes"]): continue   # поруч уже є болт крізь лист
            for sh in (0, 30, -30, 60, -60, 90, -90):
                if not (margin * 0.4 <= t_ * L + sh <= L - margin * 0.4): continue
                p3 = f.pt(u + du * sh, v + dv * sh, 0)
                if make_bolt(i, comp(p3, j), comp(p3, k), s0, kind="лист обшивки"): break

# --- 6. листи рам фасок: лист + труба рами, гайка всередині ---
def tri_bolt(code, sp, u, v):
    tf = TRI[code]["face"]
    pt0 = tf.pt(u, v, 0); dirv = -tf.n
    zsh = prism(tf, rect(u - CL_R, u + CL_R, v - CL_R, v + CL_R), FD, FD + 18)
    zb = shp_bb(zsh)
    for s in ALN + BOXES:
        if bb_ov(zb, s["bb"]) and zsh.intersect(gbox(s["bb"][0][0], s["bb"][1][0], s["bb"][0][1], s["bb"][1][1], s["bb"][0][2], s["bb"][1][2])).Volume() > 0.5: return None
    for nm, shp, sbb in OSH:
        if nm in (sp["tag"], f"PL_{code}") or not bb_ov(zb, sbb): continue
        if zsh.intersect(shp).Volume() > 0.5: return None
    for zz in ZONES:
        if not bb_ov(zb, zz["bb"]): continue
        oth = zz.get("shape") or gbox(zz["bb"][0][0], zz["bb"][1][0], zz["bb"][0][1], zz["bb"][1][1], zz["bb"][0][2], zz["bb"][1][2])
        if zsh.intersect(oth).Volume() > 0.5: return None
    P_out = tf.pt(u, v, tp); P_in = tf.pt(u, v, FD)
    for q in sp["holes"]:
        if (q[0] - P_out).Length < 32: return None
    bid = len(BOLTS) + 1
    sp["holes"] += [(P_out, -tf.n, P["hole"], f"болт B{bid:03d} (лист фаски)"), (P_in, tf.n, P["hole"], f"болт B{bid:03d} (лист фаски)")]
    FACE[code]["holes"].append((round(u, 1), round(v, 1)))
    grip = FD; L = pick_len(grip + 2 * WASH + NUT_M + 2)
    ZONES.append(dict(bb=zb, kind="nut", bolt=bid, shape=zsh))
    BOLTS.append(dict(id=f"B{bid:03d}", kind="лист рами фаски", axis="n", p=tf.pt(u, v, FD / 2).toTuple(), head=pt0, dir=dirv, grip=grip, L=L, wh=WASH,
                      members=[f"PL_{code}", sp["tag"]], head_on="на листі зовні", nut_on="всередині"))
    return True
for code, T in TRI.items():
    for sp in T["specs"]:
        (u0, v0), (u1, v1) = sp["p1"], sp["p2"]; L = math.hypot(u1 - u0, v1 - v0); du, dv = (u1 - u0) / L, (v1 - v0) / L
        for t_ in (0.12, 0.5, 0.88):
            for sh in (0, 20, -20, 40, -40, 60, -60):
                s_ = t_ * L + sh
                if not (35 <= s_ <= L - 35): continue
                if tri_bolt(code, sp, u0 + du * s_, v0 + dv * s_): break
            else: print("!! болт листа фаски", sp["tag"], t_)

# ======================= ПОБУДОВА ТРУБ З ОТВОРАМИ =======================
def cut_holes(shp, holes):
    cyls = [cq.Solid.makeCylinder(Dm / 2, 8, cq.Vector(*(P3_ - d3 * 2).toTuple()), cq.Vector(*d3.toTuple())) for P3_, d3, Dm, note in holes]
    if cyls: shp = shp.cut(cq.Compound.makeCompound(cyls))
    return shp
TUBE_ROWS = []
for s in TUBES:
    f = s["face"]
    outer = prism(f, s["poly"], s["d0"], s["d0"] + s["h"])
    hollow = prism(f, band(s["cen"], s["ax"], s["s0"] - 60, s["s1"] + 60, s["half"] - s["t"]), s["d0"] + s["t"], s["d0"] + s["h"] - s["t"])
    shp = cut_holes(outer.cut(hollow), s["holes"])
    cat = "door" if s["kind"] == "door" else "tube"
    add(s["tag"], shp, cat, s["desc"], f.code, s["group"], s["L"])
    p1 = f.pt(*s["p1"], s["d0"]); xd = s["ax3"]; zd = -f.n
    s["loc"] = cq.Location(cq.Plane(origin=p1.toTuple(), xDir=xd.toTuple(), normal=zd.toTuple())); s["shape"] = shp
    TUBE_ROWS.append(s)
for s in BOXES:
    (x0, y0, z0), (x1, y1, z1) = s["bb"]; t = s["t"]
    o = gbox(x0, x1, y0, y1, z0, z1); i_ = gbox(x0 - 1, x1 + 1, y0 + t, y1 - t, z0 + t, z1 - t)
    add(s["tag"], cut_holes(o.cut(i_), s["holes"]), "steel", s["desc"], None, s["tag"], round(x1 - x0))
def drill(nm):
    shp = SOLIDS[nm]; cyl = [cq.Solid.makeCylinder(P["hole"] / 2, L_, cq.Vector(*p.toTuple()), cq.Vector(*d.toTuple())) for p, d, L_ in HOLES_X[nm]]
    return shp.cut(cq.Compound.makeCompound(cyl)) if cyl else shp
for side in ("L", "R"):
    add(f"SEAT_{side}", drill(f"SEAT_{side}"), "bracket", "опорний кутик прогону 80x80x8 (гнуття 90°)", "LT" if side == "L" else "RT", f"SEAT_{side}")
add("COLUMN", SOLIDS["COLUMN_tube"].fuse(drill("COLUMN_base")).fuse(drill("COLUMN_top")).clean(), "steel", "колона 80x80x4 + пластини 200x200x10 (зварна)", None, "COLUMN")
for a in ANGLES:
    add(a["name"], drill(a["name"]), "bracket", "кутик 50×50×5, торець зрізаний під раму фаски (35,3°); приварений до рами фаски, до діагоналі — болт М10",
        a["face"], f"CORNER_{a['code']}")
build_plates()
for nm_ in [k for k in SOLIDS if k.startswith("HINGE_")]:
    lab = "половина петлі на стіні" if nm_.endswith("_W") else "половина петлі на полотні"
    add(nm_, drill(nm_), "hardware", f"{lab}: пластина 5 мм + млинці 5 мм (лазер, зварювання), вісь Ø16", None, nm_)
for nm_, shp_, cat_, desc_, face_, grp_ in HW_PARTS: add(nm_, shp_, cat_, desc_, face_, grp_)
for p in parts:
    if p["name"] in SHEET_CUTS:
        fc_ = F[p["face"]]
        cyl_ = [cq.Solid.makeCylinder(D_ / 2, tp + 2, fc_.pt(u_, v_, -1), -fc_.n) for u_, v_, D_ in SHEET_CUTS[p["name"]]]
        p["shape"] = p["shape"].cut(cq.Compound.makeCompound(cyl_))

# ======================= ОБЛИЦЮВАННЯ =======================
cutb = [gbox(60, W - 60, yc - 38, yc + 38, zg0 - 20, HT), gbox(55, 160, yc - 50, yc + 50, zg0 - 95, HT), gbox(W - 160, W - 55, yc - 50, yc + 50, zg0 - 95, HT)]
e_ = 95; K = 140
def wall_liner(f, L, code, door=False):
    hz = FACE[code].get("hatch")
    pl = rect(e_, L - e_, e_, H - e_); pl = clip(pl, 1, -1, c - H + K); pl = clip(pl, -1, -1, c - H + K - L)
    cb = list(cutb)
    if door: cb.append(prism(f, rect(595, 1405, -10, dV1 + 60), FD - 1, FD + 40))
    if hz: cb.append(prism(f, rect(hz["u0"] - 5, hz["u1"] + 5, hz["v0"] - 5, hz["v1"] + 5), FD - 1, FD + 40))
    for r_ in LINER_EXTRA.get(code, []): cb.append(prism(f, r_, FD - 1, FD + 40))
    corr_liner(f, code, pl, [rect(e_ - 1, L / 2, -1, H), rect(L / 2, L, -1, H)], cb)
wall_liner(F["FR"], W, "FR", door=True); wall_liner(F["BK"], W, "BK"); wall_liner(F["LT"], D, "LT"); wall_liner(F["RT"], D, "RT")
rl = rect(e_, W - e_, e_, D - e_)
for a, b, k in rc.values(): rl = clip(rl, a, b, k + K)
corr_liner(F["RF"], "RF", rl, [rect(0, W / 2, 0, D), rect(W / 2, W, 0, D)], cutb)


# ======================= ВИРІЗИ під головки та гайки: заповнювач, пінофол, профнастил =======================
def zone_shape(z):
    if z.get("shape") is not None: return z["shape"]
    i = z["axis"]; j, k = [x for x in range(3) if x != i]; lo, hi = z["bb"]
    p0 = P3(i, lo[i], j, z["c"][0], k, z["c"][1])
    return cq.Solid.makeCylinder(CUT_R, hi[i] - lo[i], cq.Vector(*p0.toTuple()), cq.Vector(*E[i].toTuple()))
ZSH = [(zone_shape(z), z) for z in ZONES]
for z_, z in ZSH: z["sbb"] = shp_bb(z_)
CUTOUTS = collections.Counter()
for p in parts:
    if p["cat"] not in ("infill", "foam", "liner", "vent"): continue
    pb = shp_bb(p["shape"]); hit = []
    for z_, z in ZSH:
        if bb_ov(pb, z["sbb"], 0.0) and p["shape"].intersect(z_).Volume() > 1: hit.append(z_)
    if hit:
        p["shape"] = p["shape"].cut(cq.Compound.makeCompound(hit)); CUTOUTS[p["cat"]] += len(hit)
        p["extra"] = (str(p["extra"]) + " " if p["extra"] else "") + f"вирізів Ø{int(2 * CUT_R)}: {len(hit)}"

CAT_COL = {"tube": (0.16, 0.42, 0.80), "plate": (0.24, 0.26, 0.30), "infill": (0.96, 0.78, 0.25), "foam": (0.75, 0.75, 0.78),
           "liner": (0.93, 0.93, 0.90), "steel": (0.88, 0.30, 0.10), "door": (0.15, 0.55, 0.35), "vent": (0.5, 0.5, 0.55), "bracket": (0.90, 0.55, 0.10),
           "hardware": (0.18, 0.18, 0.20), "bench": (0.40, 0.44, 0.50), "wood": (0.82, 0.64, 0.40)}
DENS = {"tube": 7.85e-6, "plate": 7.85e-6, "steel": 7.85e-6, "door": 7.85e-6, "liner": 7.85e-6, "bracket": 7.85e-6, "infill": 1.1e-7, "foam": 3.0e-8, "vent": 0, "hardware": 7.85e-6, "bench": 7.85e-6, "wood": 5.0e-7}

if __name__ == "__main__":
    print("деталей:", len(parts), "труб:", len(TUBES), "болтів:", len(BOLTS), collections.Counter(b["kind"] for b in BOLTS), "вирізів:", dict(CUTOUTS))
