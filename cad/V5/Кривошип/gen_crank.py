# Узел «Кривошип» V5: верх главного вала над настилом.
# Состав: стопор обратного хода (обгонная муфта CSK20 в корпусе на настиле) -> звёздочка 35B30 на подшипнике 6004
# с кулачком -> кривошип (кулачок, палец пружины) -> пружина LE 177N -> стойка пружины с винтом натяжения.
# Энергию после выстрела забирает сама пружина (ротор останавливается на ~325° по когтю), стопор не даёт откатиться.
# Система координат = узлы «Диск»/«Трек»: Z вверх по оси вала, z 0 — пол трека. Углы от +X против часовой.
# Запуск: py -3.12 -I -X utf8 gen_crank.py  -> STEP/, crank_params.json, проверки в консоль
import os, json, math
import cadquery as cq

D = os.path.dirname(os.path.abspath(__file__))
for s in ("STEP", "DXF", os.path.join("blender", "meshes")): os.makedirs(os.path.join(D, s), exist_ok=True)
TP = json.load(open(os.path.join(D, "..", "Трек", "track_params.json"), encoding="utf-8"))
STEP_SRC = os.path.join(D, "..", "..", "..", "3D-дизайн", "STEP", "детали")

# ---------- высоты (мм) ----------
DECK = (244.0, 250.0)          # настил 6 мм (сталь), FY 15 TF висит под ним
SHOULDER_Z = 246.0             # вал: Ø15 ниже, Ø20 выше; уступ ложится на внутреннее кольцо верхнего FY
SHAFT_Z = (-48.0, 322.0)       # низ: нижний FY опущен на 6 (подкладка 30a под основанием, 04.12.2026)
BS_Z = (250.0, 266.0)          # корпус стопора (CSK20 в нём z 252..266)
SPROCKET_TOP = 290.2           # верх зубчатого диска 35B30 (ступица вниз до z 268,4); плоскость цепи ≈ z 288
DOG_R = (29.0, 43.0)           # кулачки на радиусе 29..43
SDOG_Z = (SPROCKET_TOP, 303.5) # кулачок звёздочки
CHUB_Z = (292.0, 312.0)        # ступица кривошипа (квадрат 35)
CDOG_Z = (293.0, 311.0)        # кулачок кривошипа (под пластиной)
CPLATE_Z = (312.0, 322.0)      # пластина кривошипа 10 мм
SPRING_Z = 352.0               # ось пружины (низ витков на 7,8 мм выше верха вала)
PIN_R = (30.0, 38.0, 46.0)     # отверстия под палец: регулировка силы броска (r 46 макс.: палец не ближе 9 мм к стопке)
ANCHOR_DEG, ANCHOR_D = TP["spring_anchor_deg"], 290.0
PIN_OFFSET = TP["crank_pin_offset_from_claw_deg"]   # палец кривошипа = коготь − 17°
K, F0, L0 = 2.645, 42.258, 190.5                     # LE 177N 06 M (Н/мм, Н, мм)

def cyl(r, z0, z1, x=0, y=0):
    return cq.Workplane("XY").circle(r).extrude(z1 - z0).translate((x, y, z0))
def ring(r0, r1, z0, z1):
    return cq.Workplane("XY").circle(r1).circle(r0).extrude(z1 - z0).translate((0, 0, z0))
def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))
def hole_y(r, z):   # поперечное отверстие вдоль Y через ось
    return cq.Workplane("XZ").center(0, z).circle(r).extrude(60, both=True)

# ---------- вал (токарка, сталь 45) ----------
shaft = cyl(7.5, SHAFT_Z[0], SHOULDER_Z).union(cyl(10.0, SHOULDER_Z, SHAFT_Z[1]))
shaft = shaft.cut(hole_y(2.5, 31.0)).cut(hole_y(3.0, 302.0))
# ---------- покупное (упрощённые модели, размеры ПРОВЕРИТЬ по каталогу SKF/Stieber) ----------
def fy15(top_z, hang_down=True):
    """SKF FY 15 TF: фланец 86×86×11, отв. 4×Ø11,5 на 63,5; корпус Ø56; вкладыш YET 203/15"""
    s = 1 if hang_down else -1
    fl = cq.Workplane("XY").rect(86, 86).extrude(11).edges("|Z").fillet(8).translate((0, 0, top_z - 11 if hang_down else top_z))
    for x in (-31.75, 31.75):
        for y in (-31.75, 31.75): fl = fl.cut(cyl(5.75, -500, 500, x, y))
    body = cyl(28, top_z - 33, top_z - 11) if hang_down else cyl(28, top_z + 11, top_z + 33)
    # фланец повёрнут на 45°: отверстия на осях X/Y (r 44,9) — как в настиле и основании; между ними — винты стопора на 45°
    return fl.union(body).cut(cyl(7.6, -500, 500)).rotate((0, 0, 0), (0, 0, 1), 45)
fy_up = fy15(DECK[0]); fy_low = fy15(-13.0)                   # верхний под настилом; нижний под подкладкой 30a (основание 3 мм z −7…−4, подкладка −13…−7)
csk = ring(10, 23.5, 252.0, 266.0)                            # CSK20: 20×47×14
bs_house = (cyl(42, 250, 256).union(cyl(30, 256, 266)).cut(cyl(23.5, 252, 300)).cut(cyl(15, 200, 300)))
for a in (45, 135, 225, 315):
    bs_house = bs_house.cut(cyl(3.3, 240, 260, 35 * math.cos(math.radians(a)), 35 * math.sin(math.radians(a))))
for a in (0, 90, 180, 270):   # выборки R11 во фланце под головки M10 + шайбы Ø20 верхнего FY (r 44,9 по осям)
    bs_house = bs_house.cut(cyl(11, 240, 260, 44.9 * math.cos(math.radians(a)), 44.9 * math.sin(math.radians(a))))
spacer = ring(10.1, 13, 266.0, 268.4)
brg6004 = ring(10, 21, 268.4, 280.4)
# звёздочка 35B30 из STEP Tsubaki: ось X -> вниз, плоскость диска в x 0..4,3, ступица x до 21,8
spr = cq.importers.importStep(os.path.join(STEP_SRC, "35B30-U.S.TsubakiInc.-3D-11-14-2026.step"))
spr = spr.rotate((0, 0, 0), (0, 1, 0), 90).translate((0, 0, SPROCKET_TOP))
spr = spr.cut(cyl(21.0, 268.0, 280.5)).cut(cyl(17.0, 260, 300))                  # доработка: Ø42 H7 под 6004, Ø34 насквозь
SD_ANG = -90.0   # где кулачки в момент толкания (в системе кривошипа); звёздочка толкает по часовой стороне кулачка кривошипа
def dog(z0, z1, ang, side):
    """кулачок 10 мм по касательной, r 29..43; side=+1 — передняя грань на угле ang (для кулачка звёздочки)"""
    b = box(DOG_R[0], DOG_R[1], -5, 5, z0, z1)
    a_half = math.degrees(5 / 36)
    return b.rotate((0, 0, 0), (0, 0, 1), ang - side * a_half)
# ---------- кривошип (сварной: ступица + пластина + кулачок) ----------
chub = box(-17.5, 17.5, -17.5, 17.5, *CHUB_Z)
cplate_pts = [(-22, 14), (62, 14), (62, -14), (14, -14), (14, -46), (-14, -46), (-14, -14), (-22, -14)]
cplate = cq.Workplane("XY").polyline(cplate_pts).close().extrude(CPLATE_Z[1] - CPLATE_Z[0]).translate((0, 0, CPLATE_Z[0]))
for r in PIN_R: cplate = cplate.cut(cyl(5.25, 300, 330, r, 0))                  # Ø10,5 под резьбу M10 болта-пальца
cdog = dog(*CDOG_Z, SD_ANG, -1)
crank = chub.union(cplate).union(cdog).cut(cyl(10.0, 280, 330)).cut(hole_y(3.0, 302.0))
pin_bolt = cyl(6, CPLATE_Z[1], CPLATE_Z[1] + 40, PIN_R[1], 0).union(cyl(5, CPLATE_Z[0] - 9, CPLATE_Z[1], PIN_R[1], 0)).union(
    cyl(9, CPLATE_Z[1] + 40, CPLATE_Z[1] + 50, PIN_R[1], 0))     # ISO 7379 Ø12×40 M10 (головка сверху) + гайка снизу
pin_nut = cq.Workplane("XY").polygon(6, 19.6).extrude(8).translate((PIN_R[1], 0, CPLATE_Z[0] - 8)).cut(cyl(5, 290, 320, PIN_R[1], 0))
# кулачок звёздочки (крепится 2 винтами M5 снизу через диск звёздочки)
sdog = dog(*SDOG_Z, SD_ANG - math.degrees(10 / 36), +1)
# ---------- стойка пружины (сварная, на настиле) ----------
aa = math.radians(ANCHOR_DEG); ax, ay = ANCHOR_D * math.cos(aa), ANCHOR_D * math.sin(aa)
post_h = SPRING_Z + 22 - DECK[1]
post = (box(-35, 35, -5, 5, DECK[1] + 10, DECK[1] + post_h)            # стойка 70×10, плоскость поперёк пружины
        .union(box(-50, 50, -35, 35, DECK[1], DECK[1] + 10))           # основание 100×70×10, 4 болта M8 в настил
        .union(cq.Workplane("YZ").polyline([(5, DECK[1] + 10), (33, DECK[1] + 10), (5, DECK[1] + 10 + post_h * 0.6)]).close()
               .extrude(10).translate((-25, 0, 0)))
        .union(cq.Workplane("YZ").polyline([(5, DECK[1] + 10), (33, DECK[1] + 10), (5, DECK[1] + 10 + post_h * 0.6)]).close()
               .extrude(10).translate((15, 0, 0))))
post = post.cut(cq.Workplane("XZ").center(0, SPRING_Z).circle(6.5).extrude(20, both=True))   # Ø13 под рым-болт M12
for x in (-40, 40):
    for y in (-25, 25): post = post.cut(cyl(4.5, DECK[1] - 1, DECK[1] + 11, x, y))
# локальная Y стойки направлена от вала (вдоль оси пружины), развернуть: Y -> направление на якорь
post = post.rotate((0, 0, 0), (0, 0, 1), ANCHOR_DEG - 90).translate((ax, ay, 0))
eye_pt = (ax - 6 * math.cos(aa), ay - 6 * math.sin(aa), SPRING_Z)   # точка зацепа: ушко рым-болта в 6 мм перед стойкой (регулировка ±10)

# ---------- настил (призрак, только для проверки зазоров) ----------
mag = TP["MAG_C"]
deck = (cq.Workplane("XY").polyline([(-225, -215), (60, -215), (60, -40), (40, 20), (-20, 120), (-225, 120)]).close()
        .extrude(DECK[1] - DECK[0]).translate((0, 0, DECK[0])).cut(cyl(16, 200, 300)))

parts = {"20_Вал_главный_сталь45": shaft, "21_Корпус_стопора_сталь": bs_house, "22_Втулка_распорная": spacer,
         "23_Звёздочка_35B30_доработка": spr, "24_Кулачок_звёздочки_сталь": sdog, "25_Кривошип_сварной": crank}  # 26 (стойка) исключена 04.12.2026 — пружину держит плита 34 узла «Привод»
buy = {"FY15TF_верхний": fy_up, "FY15TF_нижний": fy_low, "CSK20": csk, "6004_2RS": brg6004, "Палец_ISO7379_12x40": pin_bolt, "Гайка_M10": pin_nut}
for n, s in {**parts, **buy}.items():
    cq.exporters.export(s, os.path.join(D, "STEP", n + ".step"))
    cq.exporters.export(s, os.path.join(D, "blender", "meshes", n + ".stl"), tolerance=0.05, angularTolerance=0.15)
cq.exporters.export(deck, os.path.join(D, "blender", "meshes", "vis_настил.stl"), tolerance=0.1)

# ---------- расчёт и проверки ----------
out = []
def L_of(pin_ang, r):
    px, py = r * math.cos(math.radians(pin_ang)), r * math.sin(math.radians(pin_ang))
    return math.hypot(eye_pt[0] - px, eye_pt[1] - py), (px, py)
D_eff = math.hypot(eye_pt[0], eye_pt[1])
out.append(f"Стойка пружины: угол {ANCHOR_DEG}°, ось ушка в {D_eff:.1f} мм от вала, z {SPRING_Z}")
for r in PIN_R:
    Lmin, Lmax = D_eff - r, D_eff + r
    E = (F0 * (Lmax - Lmin) + K / 2 * ((Lmax - L0) ** 2 - (Lmin - L0) ** 2)) / 1000
    best = max(((F0 + K * (math.sqrt(D_eff**2 + r*r - 2*D_eff*r*math.cos(math.radians(t))) - L0)) * D_eff * r * math.sin(math.radians(t))
                / math.sqrt(D_eff**2 + r*r - 2*D_eff*r*math.cos(math.radians(t))) / 1000, t) for t in range(0, 181))
    # стоп после выстрела: ~80° за L_min (по расчёту 323–326° когтя при L_min 242°)
    t = 82; Lh = math.sqrt(D_eff**2 + r*r - 2*D_eff*r*math.cos(math.radians(t)))
    Mh = (F0 + K * (Lh - L0)) * D_eff * r * math.sin(math.radians(t)) / Lh / 1000
    out.append(f"r {r:.0f}: длина пружины {Lmin:.1f}…{Lmax:.1f} (кат. макс 351,99), энергия {E:.1f} Дж, пик момента взвода {best[0]:.1f} Н·м на {best[1]}°, "
               f"стопор держит {Mh:.1f} Н·м (CSK20 — 50 Н·м)")
Fmax = F0 + K * (D_eff + PIN_R[-1] - L0)
out.append(f"Макс. сила пружины {Fmax:.0f} Н (r {PIN_R[-1]:.0f}, L {D_eff+PIN_R[-1]:.1f}); кулачки: {16.1/0.036:.0f} Н при 16,1 Н·м на r 36")
# изгиб вала у уступа: подшипник (центр корпуса FY) ~ z {DECK[0]-16}
zb = DECK[0] - 16; Mb = 344 * (SPRING_Z - zb) / 1000 + 351 * (288 - zb) / 1000
out.append(f"Изгиб вала Ø20 у уступа: M ≈ {Mb:.0f} Н·м -> {32*Mb*1000/(math.pi*20**3):.0f} МПа номинально (знакопеременно, раз за оборот); С45 + галтель R1 — запас ~1,5")
out.append(f"Пластина кривошипа у ступицы (28×10, сила {Fmax:.0f} Н на r 46): {Fmax*46/(10*28**2/6):.0f} МПа")
out.append("Стойка 26 исключена: пружину держит плита 34 узла «Привод» (проверка — в drive_calc.txt)")
# зазоры: пружина (цилиндр R22,2 от пальца до ушка) против стопки магазина, верха вала и кулачков
def seg_dist(p, a, b):
    ax_, ay_ = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((p[0] - a[0]) * ax_ + (p[1] - a[1]) * ay_) / (ax_ * ax_ + ay_ * ay_)))
    return math.hypot(p[0] - a[0] - t * ax_, p[1] - a[1] - t * ay_)
worst = 1e9
for r in PIN_R:
    for ang in range(0, 360, 2):
        _, pp = L_of(ang, r)
        d = seg_dist(mag, (pp[0] + 35 * (eye_pt[0] - pp[0]) / math.hypot(eye_pt[0] - pp[0], eye_pt[1] - pp[1]), pp[1] + 35 * (eye_pt[1] - pp[1]) / math.hypot(eye_pt[0] - pp[0], eye_pt[1] - pp[1])), eye_pt) - 22.2 - 38.1 - 1.4   # витки начинаются в 35 мм от пальца
        hook = math.hypot(mag[0] - pp[0], mag[1] - pp[1]) - 38.1 - 9 - 1.4   # головка пальца Ø18; люфт шайбы в прутках 1,4
        worst = min(worst, d, hook)
out.append(f"Мин. зазор пружина/крючок — стопка магазина (в плане): {worst:.1f} мм")
out.append(f"Низ пружины z {SPRING_Z-22.2:.1f} над верхом вала/кривошипа z {CPLATE_Z[1]}: {SPRING_Z-22.2-CPLATE_Z[1]:.1f} мм")
out.append(f"Магазин: край стопки r {math.hypot(*mag)-38.1:.1f}; дальше всех от оси на уровне кривошипа — палец r 50 + 6 + гайка/крючок ≤ r 61")
print("\n".join(out))
open(os.path.join(D, "crank_calc.txt"), "w", encoding="utf-8").write("\n".join(out) + "\n")
json.dump(dict(DECK=DECK, SHOULDER_Z=SHOULDER_Z, SHAFT_Z=SHAFT_Z, SPROCKET_TOP=SPROCKET_TOP, CHAIN_Z=288.0, CPLATE_Z=CPLATE_Z,
               SPRING_Z=SPRING_Z, PIN_R=PIN_R, PIN_OFFSET=PIN_OFFSET, ANCHOR_DEG=ANCHOR_DEG, EYE=[round(v, 1) for v in eye_pt],
               D_eff=round(D_eff, 1), SD_ANG=SD_ANG, DOG_R=DOG_R),
          open(os.path.join(D, "crank_params.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
