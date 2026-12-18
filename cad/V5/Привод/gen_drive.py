# Узел «Привод и рама» V5: мотор-редуктор -> муфта L090 -> ведущий вал 1/2" на 2×UCFL201-8 -> 35B12 -> цепь #35 (56 зв.)
# с подпружиненным натяжителем; рама из плоских листов: основание, стенки, настил, коробка мотора, плита пружины в углу.
# Координаты = остальные узлы: ось главного вала, z 0 — пол трека, X вправо, Y назад (выход шайбы в −Y).
# Запуск: py -3.12 -I -X utf8 gen_drive.py  -> STEP/, blender/meshes/, drive_params.json, drive_calc.txt
import os, sys, json, math
import cadquery as cq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chain_path import path, cumul

D = os.path.dirname(os.path.abspath(__file__))
for s in ("STEP", "DXF", os.path.join("blender", "meshes")): os.makedirs(os.path.join(D, s), exist_ok=True)
CP = json.load(open(os.path.join(D, "..", "Кривошип", "crank_params.json"), encoding="utf-8"))
TP = json.load(open(os.path.join(D, "..", "Трек", "track_params.json"), encoding="utf-8"))
SRC = os.path.join(D, "..", "..", "..", "3D-дизайн", "STEP", "детали")

DECK = CP["DECK"]; CHAIN_Z = CP["CHAIN_Z"]; SPR_TOP = CP["SPROCKET_TOP"]
DRV = (-162.0, 0.0)                  # ось ведущего вала: межосевое 162 (цепь 56 зв. + натяжитель)
P, R30, R12, RI = 9.525, 91.15 / 2, 36.80 / 2, 45.81 / 2
IDLER = (-81.0, -38.0)               # звёздочка натяжителя 15T: рабочая точка новой цепи (ход до y −20 на износ)
FRAME = (-235.0, 235.0, -230.0, 230.0)
BASE_Z = (-7.0, -4.0); WALL_T = 3.0;   # облегчение 04.12.2026: основание и стенки — лист 3 мм (было 4)
WALL_TOP = DECK[0]; COL_TOP = 375.0
WIN_R = 10.0                         # радиус углов окон: сверлить Ø20 в углах, затем рез по прямым (или лазер)
GB_FACE = 147.0                      # нижняя плоскость плиты мотора = торец редуктора
MPLATE = (147.0, 153.0)
CPL = (GB_FACE + 11.4, GB_FACE + 11.4 + 53.8)    # муфта L090: Ø53,8 × 53,8 (ПРОВЕРИТЬ по Lovejoy)
UCFL = dict(L=113.0, W=60.0, J=90.0, T=11.5, A=25.5, boss=44.0)   # UCFL201-8 (ПРОВЕРИТЬ по NTN/SKF)
DSHAFT = (CPL[1] - 20.6, SPR_TOP + 16)          # ведущий вал Ø12,7

def cyl(r, z0, z1, x=0.0, y=0.0): return cq.Workplane("XY").circle(r).extrude(z1 - z0).translate((x, y, z0))
def box(x0, x1, y0, y1, z0, z1): return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))
def plate(pts, z0, z1): return cq.Workplane("XY").polyline(pts).close().extrude(z1 - z0).translate((0, 0, z0))
def holes(w, pts, d, z0=-50, z1=500):
    for (x, y) in pts: w = w.cut(cyl(d / 2, z0, z1, x, y))
    return w

# ---------- мотор-редуктор (STEP STEPPERONLINE): локальный X (выход) -> Z, Y -> X, Z (корпус) -> Y ----------
mot = cq.importers.importStep(os.path.join(SRC, "F4D60-12GN-30S_4GN100RT.step")).val()
T = (DRV[0], DRV[1] + 77.5, GB_FACE - 83.0)
mot = mot.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 1, 1), -120).translate(cq.Vector(*T))   # x->z, y->x, z->y
mot_bb = mot.BoundingBox()
GB_HOLES = [(DRV[0] + sx * 34.3, DRV[1] + sy * 34.3) for sx in (-1, 1) for sy in (-1, 1)]   # 4 отв. M6 в торце (68,6 кв., ПРОВЕРИТЬ)
# ---------- муфта, вал, подшипники, звёздочка 12T ----------
cpl = cyl(26.9, CPL[0], CPL[0] + 20.6, *DRV).union(cyl(22, CPL[0] + 20.6, CPL[1] - 20.6, *DRV)).union(cyl(26.9, CPL[1] - 20.6, CPL[1], *DRV))
dshaft = cyl(6.35, DSHAFT[0], DSHAFT[1], *DRV)
def ucfl(z_face, up):
    fl = cq.Workplane("XY").slot2D(UCFL["L"], UCFL["W"]).extrude(UCFL["T"])
    fl = fl.translate((0, 0, 0 if up else -UCFL["T"])).union(cyl(UCFL["boss"] / 2, 0, UCFL["A"]) if up else cyl(UCFL["boss"] / 2, -UCFL["A"], 0))
    for sx in (-1, 1): fl = fl.cut(cyl(6, -60, 60, sx * UCFL["J"] / 2, 0))
    return fl.cut(cyl(6.5, -60, 60)).translate((DRV[0], DRV[1], z_face))
uc_up, uc_dn = ucfl(DECK[1], True), ucfl(DECK[0], False)
s12 = cq.importers.importStep(os.path.join(SRC, "35B12-U.S.TsubakiInc.-3D-11-14-2026.step"))
s12 = s12.rotate((0, 0, 0), (0, 1, 0), -90).translate((DRV[0], DRV[1], SPR_TOP - 4.3))   # диск внизу (z 285,9–290,2), ступица вверх
spacer12 = cq.Workplane("XY").circle(9).circle(6.4).extrude(SPR_TOP - 4.3 - (DECK[1] + UCFL["A"])).translate((DRV[0], DRV[1], DECK[1] + UCFL["A"]))

# ---------- цепь и натяжитель ----------
circles = [(0.0, 0.0, R30), (DRV[0], DRV[1], R12), (IDLER[0], IDLER[1], -RI)]
cpts, Lc = path(circles, 0.5)
idler = cyl(RI + 3.5, CHAIN_Z - 2.2, CHAIN_Z + 2.2, *IDLER).union(cyl(11, CHAIN_Z - 6, CHAIN_Z + 6, *IDLER)).cut(cyl(5, 0, 400, *IDLER))
PIV = (-120.0, -70.0)                       # ось рычага натяжителя
ax_, ay_ = IDLER[0] - PIV[0], IDLER[1] - PIV[1]; La = math.hypot(ax_, ay_); ux, uy = ax_ / La, ay_ / La
mvx, mvy = -uy, ux                          # куда уходит звёздочка при повороте рычага (к цепи)
ARM_Z = (DECK[1] + 12, DECK[1] + 20)        # рычаг 30×8 над настилом
arm = (box(-10, La + 12, -15, 15, *ARM_Z).rotate((0, 0, 0), (0, 0, 1), math.degrees(math.atan2(uy, ux))).translate((PIV[0], PIV[1], 0)))
arm = holes(arm, [PIV, IDLER], 10.2)
stud = cyl(5, ARM_Z[0], CHAIN_Z + 7, *IDLER)                      # винт с буртом Ø10 — ось звёздочки
piv_blk = box(-15, 15, -15, 15, DECK[1], ARM_Z[0]).translate((PIV[0], PIV[1], 0)).cut(cyl(5, 0, 400, *PIV))
pin_piv = cyl(5, DECK[1], ARM_Z[1] + 6, *PIV)
MID = (PIV[0] + ux * La * 0.6, PIV[1] + uy * La * 0.6)            # пружина давит на рычаг в 60 % длины
LUG = (MID[0] - mvx * 40, MID[1] - mvy * 40)                      # упор пружины на настиле
lug = box(-12, 12, -5, 5, DECK[1], ARM_Z[1] + 4).rotate((0, 0, 0), (0, 0, 1), math.degrees(math.atan2(mvy, mvx)) + 90).translate((LUG[0], LUG[1], 0))
spr_t = cq.Workplane("XY").circle(5).circle(4).extrude(34).rotate((0, 0, 0), (0, 1, 0), 90).rotate((0, 0, 0), (0, 0, 1), math.degrees(math.atan2(mvy, mvx))).translate((LUG[0] + mvx * 5, LUG[1] + mvy * 5, (ARM_Z[0] + ARM_Z[1]) / 2))
bolt_t = cq.Workplane("XY").circle(3).extrude(58).rotate((0, 0, 0), (0, 1, 0), 90).rotate((0, 0, 0), (0, 0, 1), math.degrees(math.atan2(mvy, mvx))).translate((LUG[0] - mvx * 14, LUG[1] - mvy * 14, (ARM_Z[0] + ARM_Z[1]) / 2))

# ---------- рама ----------
x0, x1, y0, y1 = FRAME
base = box(x0, x1, y0, y1, *BASE_Z)
FY_AX = [(44.9 * math.cos(math.radians(a)), 44.9 * math.sin(math.radians(a))) for a in (0, 90, 180, 270)]
PAD = 55.0; PAD_Z = (-13.0, -7.0)   # 30a подкладка нижнего FY 110×110×6 под основанием: резьба M10 в основании+подкладке (9 мм)
TILE_H = [tuple(h) for h in TP['holes']]
TILE_IN = [h for h in TILE_H if abs(h[0]) < PAD - 5 and abs(h[1]) < PAD - 5]     # над подкладкой: резьба M3, без гаек
TILE_OUT = [h for h in TILE_H if h not in TILE_IN]                                # Ø3,4 насквозь, гайка M3 снизу
base = holes(base, FY_AX, 8.5).cut(cyl(16, -20, 10))
base = holes(base, TILE_OUT, 3.4); base = holes(base, TILE_IN, 2.5)
pad = holes(holes(box(-PAD, PAD, -PAD, PAD, *PAD_Z), FY_AX, 8.5), TILE_IN, 2.5).cut(cyl(16, -20, 10))
for fx in (x0 + 25, x1 - 25):
    for fy in (y0 + 25, y1 - 25): base = base.cut(cyl(4.25, -20, 10, fx, fy))           # опоры M8
wall_L = box(x0, x0 + WALL_T, y0, y1, BASE_Z[1], WALL_TOP).union(box(x0, x0 + WALL_T, y0, y0 + 60, WALL_TOP, COL_TOP))
wall_B = box(x0, x1, y1 - WALL_T, y1, BASE_Z[1], WALL_TOP)
# окна в стенках: поля 40 мм у основания и настила, рёбра 40 мм; у переднего угла (стойка плиты пружины) стенка сплошная до y −130
WZ = (BASE_Z[1] + 40, WALL_TOP - 40)
WIN_L = [(-130.0, 10.0), (50.0, y1 - 40)]                         # по Y
wb = (x1 - 40) - (x0 + 40); wbw = (wb - 2 * 40) / 3
WIN_B = [(round(x0 + 40 + i * (wbw + 40)), round(x0 + 40 + i * (wbw + 40) + wbw)) for i in range(3)]   # по X
for a, b in WIN_L: wall_L = wall_L.cut(box(x0 - 1, x0 + WALL_T + 1, a, b, *WZ).edges("|X").fillet(WIN_R))
for a, b in WIN_B: wall_B = wall_B.cut(box(a, b, y1 - WALL_T - 1, y1 + 1, *WZ).edges("|Y").fillet(WIN_R))
wall_F = box(x0 + WALL_T, -160.0, y0, y0 + WALL_T, BASE_Z[1], COL_TOP)
# плита пружины в углу: перпендикулярно оси 225°, внешняя грань на r 290, 8 мм, между стенками
aa = math.radians(CP["ANCHOR_DEG"]); nx, ny = math.cos(aa), math.sin(aa)
c_line = 290.0
pa = ((x0 + WALL_T), (c_line * 1.41421356 * -1) - (x0 + WALL_T))       # x + y = −410,1 на внутренней грани левой стенки
pb = ((c_line * 1.41421356 * -1) - (y0 + WALL_T), (y0 + WALL_T))
spr_plate = (cq.Workplane("XY").polyline([pa, pb, (pb[0] + nx * 8, pb[1] + ny * 8), (pa[0] + nx * 8, pa[1] + ny * 8)]).close()
             .extrude(COL_TOP - DECK[1]).translate((0, 0, DECK[1])))
spr_plate = spr_plate.cut(cq.Workplane("XY").circle(6.5).extrude(40).translate((0, 0, -20)).rotate((0, 0, 0), (1, 1, 0), 90)
                          .translate((290 * nx, 290 * ny, CP["SPRING_Z"])))
plate_w = math.hypot(pa[0] - pb[0], pa[1] - pb[1])
# настил
deck_pts = [(x0 + WALL_T, y0 + WALL_T), (-120, y0 + WALL_T), (66, -60), (66, 0), (10, 56), (-30, y1 - WALL_T), (x0 + WALL_T, y1 - WALL_T)]   # кромка x+y=66: до отв. FY 8 мм, до магазина 55
deck = plate(deck_pts, *DECK)
fy_h = [(44.9 * math.cos(math.radians(a)), 44.9 * math.sin(math.radians(a))) for a in (0, 90, 180, 270)]
bs_h = [(35 * math.cos(math.radians(a)), 35 * math.sin(math.radians(a))) for a in (45, 135, 225, 315)]
uc_h = [(DRV[0] - 45, DRV[1]), (DRV[0] + 45, DRV[1])]
deck = holes(deck, fy_h, 11.5); deck = holes(deck, bs_h, 6.6); deck = holes(deck, uc_h, 12.0)
deck = holes(deck, [(0, 0)], 32); deck = holes(deck, [DRV], 20); deck = holes(deck, [PIV], 10.2)
# окна настила: сзади слева (над мотором, вне коробки мотора и FY) и спереди (между плитой пружины и натяжителем)
WIN_D = [(-191.0, -60.0, 100.0, y1 - WALL_T - 40), (-160.0, -110.0, -175.0, -110.0)]
for a, b, c, d_ in WIN_D: deck = deck.cut(box(a, b, c, d_, DECK[0] - 1, DECK[1] + 1).edges("|Z").fillet(WIN_R))
# коробка мотора: плита (торец редуктора снизу) + 2 боковины к настилу
mplate = box(DRV[0] - 50, DRV[0] + 50, DRV[1] - 60, DRV[1] + 60, *MPLATE)
mplate = holes(holes(mplate, [DRV], 40), GB_HOLES, 6.6)
side_a = box(DRV[0] - 50, DRV[0] + 50, DRV[1] - 60, DRV[1] - 54, MPLATE[1], DECK[0])
side_b = box(DRV[0] - 50, DRV[0] + 50, DRV[1] + 54, DRV[1] + 60, MPLATE[1], DECK[0])

parts = {"30_Основание_сталь3": base, "31_Стенка_левая_сталь3": wall_L, "32_Стенка_задняя_сталь3": wall_B, "33_Стенка_передняя_сталь3": wall_F,
         "34_Плита_пружины_сталь8": spr_plate, "30a_Подкладка_FY_сталь6": pad, "35_Настил_сталь6": deck, "36_Плита_мотора_сталь6": mplate,
         "37_Боковина_мотора_сталь6_A": side_a, "37_Боковина_мотора_сталь6_B": side_b, "38_Вал_ведущий_1-2дюйма": dshaft,
         "39a_Рычаг_натяжителя_30x8": arm, "39b_Опора_рычага": piv_blk, "39c_Упор_пружины": lug}
buy = {"F4D60_мотор-редуктор": cq.Workplane().add(mot), "L090_муфта": cpl, "UCFL201-8_верх": uc_up, "UCFL201-8_низ": uc_dn,
       "35B12": s12, "Втулка_12T": spacer12, "Звёздочка_натяжителя_35B15": idler, "Ось_натяжителя": stud, "Ось_рычага": pin_piv,
       "Пружина_натяжителя": spr_t, "Винт_M6_ослабления": bolt_t}
for n, s in {**parts, **buy}.items():
    cq.exporters.export(s, os.path.join(D, "STEP", n + ".step"))
    cq.exporters.export(s, os.path.join(D, "blender", "meshes", n + ".stl"), tolerance=0.08, angularTolerance=0.2)
json.dump(dict(pts=[[round(x, 2), round(y, 2)] for x, y in cpts], L=Lc, z=CHAIN_Z), open(os.path.join(D, "chain_path.json"), "w"))

# ---------- проверки и расчёт ----------
out = []
out.append(f"Цепь: межосевое {math.hypot(*DRV):.1f}, путь с натяжителем {Lc:.1f} мм = {Lc/P:.2f} шага (56 зв. = {56*P:.1f})")
out.append(f"Мотор: габарит x {mot_bb.xmin:.0f}…{mot_bb.xmax:.0f}, y {mot_bb.ymin:.0f}…{mot_bb.ymax:.0f}, z {mot_bb.zmin:.0f}…{mot_bb.zmax:.0f}")
out.append(f"  до левой стенки {mot_bb.xmin - (x0 + WALL_T):.1f} мм; низ мотора над верхом ступицы диска (z 40): {mot_bb.zmin - 40:.0f} мм; "
           f"до задней стенки {(y1 - WALL_T) - mot_bb.ymax:.0f} мм")
mag = TP["MAG_C"]
def ldist(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]; return abs(dy * (p[0] - a[0]) - dx * (p[1] - a[1])) / math.hypot(dx, dy)
out.append(f"Настил — магазин: кромки в {min(ldist(mag, deck_pts[3], deck_pts[4]), ldist(mag, deck_pts[4], deck_pts[5])):.1f} мм от оси (прутки на 47,5)")
out.append(f"Плита пружины: ширина {plate_w:.1f} мм, за ней до угла {math.hypot(x0, y0) - 290 - 8:.0f} мм под гайки M12")
# нагрузки
F_tight = 13.9 / (R30 / 1000); out.append(f"Цепь: ведущая ветвь до {F_tight:.0f} Н (14 Н·м на 30T); запас по рабочей нагрузке 2490 Н — {2490/F_tight:.1f}")
out.append(f"Редуктор при взводе: ≤ {13.9/2.5/0.95:.1f} Н·м (номинал 8); при выстреле — 0 (кулачки разошлись)")
M_uc = F_tight * (CHAIN_Z - (DECK[1] + DECK[0]) / 2) / 1000
out.append(f"Пара UCFL: момент от цепи {M_uc:.1f} Н·м на базе ~{UCFL['A']*2+6:.0f} мм -> {M_uc/((UCFL['A']+6)/1000):.0f} Н на подшипник (C ≈ 12,8 кН)")
vol = {n: s.val().Volume() if hasattr(s, "val") else s.Volume() for n, s in parts.items()}
mass_steel = sum(v for n, v in vol.items() if n[:2] in ("30", "31", "32", "33", "34", "35", "36", "37")) * 7.85e-6
Fsp = 411.0; Lw = 66.0; Bst = 40.0                                   # сила пружины макс. (crank_calc), пролёт между швами, полоса у отверстия
out.append(f"Плита пружины 34 (лист 8, обварена по двум вертикальным кромкам): {Fsp:.0f} Н посередине пролёта {Lw:.0f} мм, "
           f"полоса {Bst:.0f} мм — {Fsp*Lw/8/(Bst*8**2/6):.0f} МПа (Ст3 допуск ~160)")
# облегчённая рама: стойка у плиты пружины (полосы стенок 31/33 по 60/71 мм, лист 3) и стенка 32 с окнами как рама со стойками
Mcol = Fsp * (CP["SPRING_Z"] - DECK[1]) / 1000
s31 = Fsp * 0.707 * Mcol / Fsp / (WALL_T * 60 ** 2 / 6) * 1000; s33 = Fsp * 0.707 * Mcol / Fsp / (WALL_T * 71 ** 2 / 6) * 1000
out.append(f"Стойка у плиты пружины (лист {WALL_T:g}): момент у настила {Mcol:.0f} Н·м; полоса 31 (60 мм) {s31:.0f} МПа, полоса 33 (71 мм) {s33:.0f} МПа — "
           f"без учёта самой плиты 34 (вместе они замкнутый треугольник)")
Vh = Fsp + F_tight; post = Vh / 4; Mp = post * (WZ[1] - WZ[0]) / 2 / 1000; Ip = WALL_T * 40 ** 3 / 12
out.append(f"Стенка 32 с окнами (4 стойки 40×{WALL_T:g}, просвет {WZ[1]-WZ[0]:.0f}): сдвиг настила до {Vh:.0f} Н -> {post:.0f} Н на стойку, "
           f"{Mp*1000/(WALL_T*40**2/6):.0f} МПа, смещение верха {post*(WZ[1]-WZ[0])**3/(12*2.1e5*Ip):.2f} мм (без учёта стенки 31)")
Dp = 2.1e5 * WALL_T ** 3 / (12 * (1 - 0.09))
out.append(f"Основание {WALL_T:g} мм на 4 опорах: груз 60 Н в центре -> прогиб ≈ {0.02*60*(x1-x0-50)**2/Dp:.2f} мм (без учёта подкладки 30a, плиток и стенок)")
out.append(f"Масса рамы (основание, стенки, настил, коробка мотора, плита пружины): {mass_steel:.1f} кг")
for n in ("30_Основание_сталь3", "35_Настил_сталь6", "31_Стенка_левая_сталь3", "32_Стенка_задняя_сталь3", "33_Стенка_передняя_сталь3"):
    out.append(f"  {n}: {vol[n]*7.85e-6:.2f} кг")
print("\n".join(out)); open(os.path.join(D, "drive_calc.txt"), "w", encoding="utf-8").write("\n".join(out) + "\n")
json.dump(dict(DRV=DRV, IDLER=IDLER, PIV=PIV, FRAME=FRAME, DECK=DECK, CHAIN_Z=CHAIN_Z, GB_FACE=GB_FACE, CPL=CPL, DSHAFT=DSHAFT,
               chain_L=Lc, deck_pts=deck_pts, R30=R30, R12=R12, RI=RI, WALL_T=WALL_T, BASE_Z=BASE_Z, PAD_Z=PAD_Z, WIN_R=WIN_R,
               WZ=WZ, WIN_L=WIN_L, WIN_B=WIN_B, WIN_D=WIN_D, WALL_TOP=WALL_TOP, COL_TOP=COL_TOP, mass=round(mass_steel, 1), plate_w=round(plate_w, 1)),
          open(os.path.join(D, "drive_params.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
