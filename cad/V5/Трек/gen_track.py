# Узел «Трек» V5: пол под шайбой + удерживающая стенка + выходной канал. Всё печатается (PETG) и крепится к стальному основанию.
# Система координат = узел «Диск»: Z вверх по оси вала, z 0 — верх пола (по нему скользит шайба), X вправо, Y назад (выход шайбы в −Y).
# Углы — от +X против часовой (вид сверху). Ротор вращается против часовой.
# Запуск: py -3.12 -I -X utf8 gen_track.py  ->  STEP/, STL/, track_params.json
import os, json, math
import cadquery as cq

D = os.path.dirname(os.path.abspath(__file__))
for sub in ("STEP", "STL", os.path.join("blender", "meshes")): os.makedirs(os.path.join(D, sub), exist_ok=True)
DP = json.load(open(os.path.join(D, "..", "Диск", "disc_params.json"), encoding="utf-8"))

PUCK_R = 76.2 / 2
FLOOR_T = 4.0                 # плитки пола 4 мм, лежат на стали (верх стали z −4)
R_IN = 25.0                   # отверстие под ступицу (её угол на r 21,2)
R_FLOOR = 165.0
WALL_R, WALL_T, WALL_H = 141.5, 6.0, 15.0     # стенка под диском (низ пластины диска z 17); коготь до r 138,1 -> зазор 3,4
WALL_A = (20.0, 186.0)        # стенка от 20° до 186°: держит шайбу от магазина (55°) до 100° разгона
CH_X = (-150.0, -45.0)        # канал: стенки по x, выход вперёд (−Y); центр шайбы при сходе x −97
CH_Y0, CH_T, CH_H = -215.0, 5.0, 30.0
CH_R_MIN = 147.0              # правая стенка канала начинается за пределами диска (R 143)
ANG = dict(fire_start=62.0, wall_end_claw=162.0, release_claw=212.0, magazine=55.0, rest_claw=325.0)
MAG_R = WALL_R - PUCK_R       # центр шайбы, прижатой к стенке = ось магазина
CSK = dict(d=3.4, head=6.6)   # винт M3 с потайной головкой (ISO 10642 M3×10) + гайка снизу основания

def arc_ring(r0, r1, a0, a1, h, z0=0.0, n=64):
    """кольцевой сектор от угла a0 до a1 (против часовой), радиусы r0..r1, высота h"""
    if a1 <= a0: a1 += 360
    pts_o = [(r1 * math.cos(math.radians(a0 + (a1 - a0) * i / n)), r1 * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    pts_i = [(r0 * math.cos(math.radians(a1 - (a1 - a0) * i / n)), r0 * math.sin(math.radians(a1 - (a1 - a0) * i / n))) for i in range(n + 1)]
    return cq.Workplane("XY").polyline(pts_o + pts_i).close().extrude(h).translate((0, 0, z0))

def quadrant(q):
    """область плитки: четверть плоскости q = 0..3 (0: x≥0,y≥0, далее против часовой)"""
    sx, sy = [(1, 1), (-1, 1), (-1, -1), (1, -1)][q]
    return cq.Workplane("XY").box(400, 400, 200, centered=False).translate((0 if sx > 0 else -400, 0 if sy > 0 else -400, -100))

floor_all = cq.Workplane("XY").circle(R_FLOOR).circle(R_IN).extrude(FLOOR_T).translate((0, 0, -FLOOR_T))
channel_floor = cq.Workplane("XY").box(CH_X[1] - CH_X[0] + 2 * CH_T + 10, -CH_Y0, FLOOR_T, centered=False).translate((CH_X[0] - CH_T - 5, CH_Y0, -FLOOR_T))
floor_all = floor_all.union(channel_floor)
wall = arc_ring(WALL_R, WALL_R + WALL_T, WALL_A[0], WALL_A[1], WALL_H)
# конец стенки на 186°: скос по толщине, чтобы шайба уходила плавно
cut_end = arc_ring(WALL_R - 1, WALL_R + WALL_T + 1, WALL_A[1] - 6, WALL_A[1], WALL_H + 1)
wedge = (cq.Workplane("XY").polyline([(0, 0), (300, 0), (300, 300 * math.tan(math.radians(6)))]).close().extrude(WALL_H + 2)
         .rotate((0, 0, 0), (0, 0, 1), WALL_A[1] - 6).translate((0, 0, -1)))
wall = wall.cut(cut_end.cut(wedge.union(cq.Workplane("XY").circle(WALL_R + WALL_T / 2).extrude(WALL_H + 2).translate((0, 0, -1)))))
# левая стенка канала — продолжение наружу, правая — за пределами диска
y_r = -math.sqrt(CH_R_MIN ** 2 - CH_X[1] ** 2)
ch_left = cq.Workplane("XY").box(CH_T, -CH_Y0 - 15, CH_H, centered=False).translate((CH_X[0] - CH_T, CH_Y0, 0))
ch_right = cq.Workplane("XY").box(CH_T, y_r - CH_Y0, CH_H, centered=False).translate((CH_X[1], CH_Y0, 0))
walls_all = wall.union(ch_left).union(ch_right)

holes = []
for q in range(4):
    for r, da in ((45, 45), (115, 25), (115, 65), (157, 45)):
        a = math.radians(90 * q + da); holes.append((r * math.cos(a), r * math.sin(a)))
holes += [(CH_X[0] - CH_T - 0, -200), (CH_X[1] + CH_T + 0, -200), (-97, -200), (CH_X[0] + 8, -150), (CH_X[1] - 8, -175)]
holes = [(x, y) for (x, y) in holes if not (WALL_R - 6 < math.hypot(x, y) < WALL_R + WALL_T + 6)]

def tile(q):
    t = floor_all.union(walls_all).intersect(quadrant(q))
    for (x, y) in holes:
        if (x >= 0) == (q in (0, 3)) and (y >= 0) == (q in (0, 1)):
            t = t.cut(cq.Workplane("XY").circle(CSK["d"] / 2).extrude(20).translate((x, y, -10)))
            t = t.cut(cq.Workplane("XY").circle(CSK["d"] / 2).workplane(offset=(CSK["head"] - CSK["d"]) / 2).circle(CSK["head"] / 2 + 0.1).loft()
                      .translate((x, y, -(CSK["head"] - CSK["d"]) / 2 + 0.001)))
    return t

names = {0: "T1_Пол_сзади_справа", 1: "T2_Пол_сзади_слева", 2: "T3_Пол_спереди_слева_с_каналом", 3: "T4_Пол_спереди_справа"}
tiles = {}
for q, n in names.items():
    tiles[n] = tile(q)
    cq.exporters.export(tiles[n], os.path.join(D, "STEP", n + ".step"))
    cq.exporters.export(tiles[n], os.path.join(D, "STL", n + ".stl"), tolerance=0.05, angularTolerance=0.1)
    cq.exporters.export(tiles[n], os.path.join(D, "blender", "meshes", n + ".stl"), tolerance=0.05, angularTolerance=0.1)
    bb = tiles[n].val().BoundingBox(); print(f"{n}: {bb.xlen:.0f}×{bb.ylen:.0f}×{bb.zlen:.0f} мм, объём {tiles[n].val().Volume()/1000:.0f} см³")
assy = cq.Assembly(name="track_V5")
for n, t in tiles.items(): assy.add(t, name=n.split("_")[0], color=cq.Color(0.55, 0.75, 0.95))
assy.export(os.path.join(D, "STEP", "Трек_сборка.step"))

# проверка зазоров с ротором: самая дальняя точка ротора ниже z 17 и пластина диска
rotor = cq.importers.importStep(os.path.join(D, "..", "Диск", "STEP", "10_Крестовина_сварная_сборка.step"))
disc = cq.importers.importStep(os.path.join(D, "..", "Диск", "STEP", "05_Диск_печать_PETG.step"))
def rmax(shape):
    vs = [v.toTuple() for v in shape.vertices().vals()]
    return max(math.hypot(x, y) for x, y, z in vs)
r_rot = rmax(rotor); r_disc = DP["DISC_R"]
print(f"ротор (сталь) до r {r_rot:.1f} — стенка с r {WALL_R}: зазор {WALL_R - r_rot:.1f} мм; диск R {r_disc} над стенкой (верх стенки {WALL_H}, низ диска {DP['PLATE_Z'][0]}): зазор {DP['PLATE_Z'][0]-WALL_H:.1f} мм по высоте")
print(f"правая стенка канала с r {CH_R_MIN} (диск R {r_disc}): зазор {CH_R_MIN - r_disc:.1f} мм")
mag = (MAG_R * math.cos(math.radians(ANG['magazine'])), MAG_R * math.sin(math.radians(ANG['magazine'])))
print(f"ось магазина: угол {ANG['magazine']}°, r {MAG_R:.1f} -> ({mag[0]:.1f}, {mag[1]:.1f})")
json.dump(dict(FLOOR_T=FLOOR_T, WALL=[WALL_R, WALL_T, WALL_H], WALL_A=WALL_A, CH_X=CH_X, CH_Y0=CH_Y0, ANG=ANG, MAG_R=round(MAG_R, 1),
               MAG_C=[round(v, 1) for v in mag], crank_pin_offset_from_claw_deg=-17, spring_anchor_deg=225.0, holes=[[round(x, 1), round(y, 1)] for x, y in holes]),
          open(os.path.join(D, "track_params.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
