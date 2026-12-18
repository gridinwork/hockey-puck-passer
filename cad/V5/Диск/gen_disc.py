# Узел «Диск-метатель» V5: печатный диск + стальная сварная крестовина из полосы и квадрата.
# Система координат узла: Z вверх — ось главного вала, начало — пол трека (по нему скользит шайба), XY — плоскость пола.
# Вращение против часовой (вид сверху). Коготь — грань y = 0 при x > 0: толкает шайбу в сторону +Y.
# Запуск: py -3.12 -I -X utf8 gen_disc.py   -> STEP/, STL/, disc_params.json, disc_mass.txt
import os, json, math
import cadquery as cq
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.gp import gp_Ax1, gp_Pnt, gp_Dir

D = os.path.dirname(os.path.abspath(__file__))
for sub in ("STEP", "STL"): os.makedirs(os.path.join(D, sub), exist_ok=True)

# ---------- размеры (мм) ----------
SHAFT_D = 15.0
PUCK_D, PUCK_H = 76.2, 25.4
DISC_R = 143.0            # Ø286: печать одним куском на A2L (стол ~300×290)
PLATE_Z0, PLATE_T = 17.0, 5.0   # пластина диска z 17..22: верх ниже второй шайбы стопки (25,4) на 3,4 мм
RIB_H, RIB_T = 8.0, 3.0         # рёбра снизу диска z 9..17
SLOT_X0, SLOT_W = 52.0, 84.0    # паз под шайбу: от x 52 наружу, ширина 84 (шайба 76,2 + 7,8)
HUB_A, HUB_Z = 30.0, (2.0, 40.0)      # ступица: квадрат 30×30, длина 38
PIN_D, PIN_Z = 5.0, 31.0              # штифт ISO 8752 5×30 поперёк ступицы и вала (над диском)
BAR_W, BAR_T = 30.0, 5.0              # полоса 30×5 (Ст3) — спицы
BAR_Z = (PLATE_Z0 - BAR_T, PLATE_Z0)  # спицы лежат плашмя под пластиной: z 12..17
CLAW_X = (60.0, 138.0); CLAW_Z = (2.0, BAR_Z[0])   # пластина когтя 78×10×5 под кромкой спицы
CLAW_LEN = 138.0
BOLT = dict(d=4.0, hole=4.5, head_d=8.0)    # винт ISO 10642 M4 (потай) + гайка M4 с нейлоном (DIN 985)
RHO_STEEL, RHO_PETG, FILL = 7.85e-3, 1.27e-3, 0.55   # г/мм³; печать 3 стенки + 25 % гироид ≈ 55 % плотности
MAG_C = (SLOT_X0 + 3 + PUCK_D / 2, 3.9 + PUCK_D / 2)  # где стоит шайба в пазу (зазор 3 мм до дна паза, касается когтя через 0..3,9)
R_MAG = math.hypot(*MAG_C)

def bar(x0, x1, w, t, z0, ang_deg=0.0, y_off=0.0):
    """полоса вдоль оси под углом ang, от x0 до x1 по радиусу, ширина w (поперёк), толщина t от z0"""
    b = cq.Workplane("XY").box(x1 - x0, w, t, centered=False).translate((x0, -w / 2 + y_off, z0))
    return b.rotate((0, 0, 0), (0, 0, 1), ang_deg)

def bolt_holes(wp, pts, d):
    for (x, y) in pts:
        wp = wp.cut(cq.Workplane("XY").circle(d / 2).extrude(200).translate((x, y, -50)))
    return wp

# ---------- стальная крестовина (свариваемые детали) ----------
hub = (cq.Workplane("XY").rect(HUB_A, HUB_A).extrude(HUB_Z[1] - HUB_Z[0]).translate((0, 0, HUB_Z[0]))
       .faces(">Z").workplane().hole(SHAFT_D))
hub = hub.cut(cq.Workplane("XZ").center(0, PIN_Z).circle(PIN_D / 2).extrude(50, both=True))
CLAW_W = (30.0, 18.0)   # спица когтя — трапеция из листа 5 мм: 30 у ступицы, 18 на конце (легче на конце = меньше инерция)
H2 = HUB_A / 2   # спица обнимает угол ступицы: шов 15 мм по грани +X и 30 мм по грани -Y (все резы прямые)
claw_bar = (cq.Workplane("XY").polyline([(H2, 0), (CLAW_LEN, 0), (CLAW_LEN, -6), (CLAW_LEN - 8, -CLAW_W[1]), (-H2, -CLAW_W[0]), (-H2, -H2), (H2, -H2)]).close()
            .extrude(BAR_T).translate((0, 0, BAR_Z[0])))      # кромка y = 0 — продолжение грани когтя
claw_plate = cq.Workplane("XY").box(CLAW_X[1] - CLAW_X[0], BAR_T, CLAW_Z[1] - CLAW_Z[0], centered=False).translate((CLAW_X[0], -BAR_T, CLAW_Z[0]))
claw_bolts = [(40, -13), (85, -11), (128, -9)]

def volz(shape, rho):
    """масса г, центр масс, момент инерции вокруг оси Z (кг·м²)"""
    p = GProp_GProps(); BRepGProp.VolumeProperties_s(shape.val().wrapped if hasattr(shape, "val") else shape.wrapped, p)
    m = p.Mass() * rho; c = p.CentreOfMass()
    Iz = p.MomentOfInertia(gp_Ax1(gp_Pnt(0, 0, 0), gp_Dir(0, 0, 1))) * rho * 1e-9
    return m, (c.X(), c.Y()), Iz

# ---------- печатный диск ----------
plate = cq.Workplane("XY").circle(DISC_R).extrude(PLATE_T).translate((0, 0, PLATE_Z0))
slot = (cq.Workplane("XY").moveTo(SLOT_X0, -1.0).lineTo(DISC_R + 20, -1.0).lineTo(DISC_R + 20, SLOT_W)
        .lineTo(SLOT_X0 + 20, SLOT_W).threePointArc((SLOT_X0 + 20 - 20 * math.sin(math.pi / 4), SLOT_W - 20 + 20 * math.cos(math.pi / 4)), (SLOT_X0, SLOT_W - 20))
        .close().extrude(100).translate((0, 0, -10)))
CW_W, CW_T = 40.0, 10.0   # противовес — полоса 40×10 у ступицы (груз близко к оси: баланс есть, инерции мало)
def place_counter(L, y_off):
    """противовес прижат к грани -X ступицы, вдоль -X на длину L, сдвиг вбок y_off"""
    return cq.Workplane("XY").box(L, CW_W, CW_T, centered=False).translate((-HUB_A / 2 - L, y_off - CW_W / 2, PLATE_Z0 - CW_T))

# балансировка: сначала всё без противовеса
def disc_body(counter_ang):
    d = plate
    for a in (70, 110, 150, 210, 250, 290):
        if abs((a + 180) % 360 - 180) < 28: continue            # у спицы когтя рёбер нет
        r0 = 38.0 if abs((a - counter_ang + 180) % 360 - 180) > 40 else HUB_A / 2 + 62 + 5   # у противовеса ребро начинается за его концом
        r = cq.Workplane("XY").box(DISC_R - 6 - r0, RIB_T, RIB_H, centered=False).translate((r0, -RIB_T / 2, PLATE_Z0 - RIB_H)).rotate((0, 0, 0), (0, 0, 1), a)
        d = d.union(r)
    d = d.cut(slot)
    d = d.cut(cq.Workplane("XY").rect(HUB_A + 0.6, HUB_A + 0.6).extrude(100).translate((0, 0, -10)))   # квадрат на ступице — передаёт момент формой
    return d

base_parts = [(hub, RHO_STEEL), (claw_bar, RHO_STEEL), (claw_plate, RHO_STEEL)]
d0 = disc_body(200)
Mx = My = 0.0
for s, rho in base_parts + [(d0, RHO_PETG * FILL)]:
    m, (cx, cy), _ = volz(s, rho); Mx += m * cx; My += m * cy
gpmm = CW_W * CW_T * RHO_STEEL               # г на мм длины
# m·(H + L/2) = Mx  ->  gpmm·L·(H + L/2) = Mx ; m·y_off = -My
H = HUB_A / 2
L_c = round(-H + math.sqrt(H * H + 2 * Mx / gpmm), 0)
y_off = round(-My / (gpmm * L_c), 1)
ang_c = 180.0
counter = place_counter(L_c, y_off)
disc = disc_body(ang_c)
counter_bolts = [(-H - 12, y_off), (-H - L_c + 12, y_off)]
all_bolts = claw_bolts + counter_bolts
claw_bar = bolt_holes(claw_bar, claw_bolts, BOLT["hole"])
counter = bolt_holes(counter, counter_bolts, BOLT["hole"])
disc = bolt_holes(disc, all_bolts, BOLT["hole"])
for (x, y) in all_bolts:   # потай под головку: верх диска заподлицо, шайбы скользят
    disc = disc.cut(cq.Workplane("XY").circle(BOLT["head_d"] / 2 + 0.2).workplane(offset=-(BOLT["head_d"] / 2 - BOLT["hole"] / 2))
                    .circle(BOLT["hole"] / 2).loft().translate((x, y, PLATE_Z0 + PLATE_T - (BOLT["head_d"] / 2 - BOLT["hole"] / 2) + 0.001)))

weld = hub.union(claw_bar).union(claw_plate).union(counter)
shaft = cq.Workplane("XY").circle(SHAFT_D / 2).extrude(80).translate((0, 0, -20)).cut(cq.Workplane("XZ").center(0, PIN_Z).circle(PIN_D / 2).extrude(50, both=True))
pin = cq.Workplane("XZ").center(0, PIN_Z).circle(PIN_D / 2).extrude(15, both=True)
puck = cq.Workplane("XY").circle(PUCK_D / 2).extrude(PUCK_H).translate((*MAG_C, 0.5))
stack = cq.Workplane("XY").circle(PUCK_D / 2).extrude(PUCK_H * 2).translate((*MAG_C, PUCK_H + 0.5))

parts = {"01_Ступица_сталь": hub, "02_Спица_когтя_сталь_30x5": claw_bar, "03_Пластина_когтя_сталь_5": claw_plate,
         "04_Противовес_сталь_40x10": counter, "05_Диск_печать_PETG": disc}
for n, s in parts.items():
    cq.exporters.export(s, os.path.join(D, "STEP", n + ".step"))
cq.exporters.export(weld, os.path.join(D, "STEP", "10_Крестовина_сварная_сборка.step"))
cq.exporters.export(disc, os.path.join(D, "STL", "05_Диск_печать_PETG.stl"), tolerance=0.05, angularTolerance=0.1)
show = {"vis_вал": shaft, "vis_штифт": pin, "vis_шайба": puck, "vis_стопка": stack, "vis_крестовина": weld, "vis_диск": disc}
os.makedirs(os.path.join(D, "blender", "meshes"), exist_ok=True)
for n, s in show.items():
    cq.exporters.export(s, os.path.join(D, "blender", "meshes", n + ".stl"), tolerance=0.05, angularTolerance=0.1)
assy = cq.Assembly(name="disc_V5")
for n, s, col in [("hub_weldment", weld, (0.35, 0.37, 0.4)), ("disc_PETG", disc, (0.95, 0.5, 0.1)), ("shaft", shaft, (0.7, 0.7, 0.72)), ("pin", pin, (0.2, 0.2, 0.2))]:
    assy.add(s, name=n, color=cq.Color(*col))
assy.export(os.path.join(D, "STEP", "Диск_сборка.step"))

# ---------- масса, инерция, баланс ----------
rep = []; It = 0; Mx = My = 0; mt = 0
for n, s, rho in [("ступица", hub, RHO_STEEL), ("спица когтя", claw_bar, RHO_STEEL), ("пластина когтя", claw_plate, RHO_STEEL),
                  ("противовес 40×10", counter, RHO_STEEL), (f"диск PETG (плотность печати {int(FILL*100)} %)", disc, RHO_PETG * FILL),
                  ("вал (часть) + штифт", shaft.union(pin), RHO_STEEL)]:
    m, (cx, cy), Iz = volz(s, rho); It += Iz; Mx += m * cx; My += m * cy; mt += m
    rep.append(f"{n:40s} {m:7.0f} г   Iz = {Iz*1e4:6.2f}·10⁻⁴ кг·м²")
rep.append(f"{'ИТОГО вращается':40s} {mt:7.0f} г   Iz = {It*1e4:6.2f}·10⁻⁴ кг·м²")
rep.append(f"Остаточный дисбаланс {math.hypot(Mx, My):.0f} г·мм; противовес 40×10 длиной {L_c:.0f} мм, сдвиг вбок {y_off:+.1f} мм")
v = 35 / 3.6
for r in (R_MAG / 1000, 0.12, 0.14):
    w = v / r
    rep.append(f"Шайба 35 км/ч с радиуса {r*1000:.0f} мм: ω {w:.0f} рад/с ({w*30/math.pi:.0f} об/мин), энергия диска {0.5*It*w*w:.1f} Дж + шайба {0.5*0.17*v*v:.1f} Дж")
rep.append(f"Центр шайбы в пазу: ({MAG_C[0]:.1f}, {MAG_C[1]:.1f}), радиус {R_MAG:.1f} мм — сюда ставится ось магазина")
open(os.path.join(D, "disc_mass.txt"), "w", encoding="utf-8").write("\n".join(rep) + "\n")
print("\n".join(rep))
json.dump(dict(DISC_R=DISC_R, PLATE_Z=[PLATE_Z0, PLATE_Z0 + PLATE_T], SLOT_X0=SLOT_X0, SLOT_W=SLOT_W, HUB=[HUB_A, *HUB_Z], PIN=[PIN_D, PIN_Z],
               BAR=[BAR_W, BAR_T, *BAR_Z], CLAW_X=CLAW_X, CLAW_Z=CLAW_Z, counter_L=round(L_c, 1), counter_y=y_off,
               bolts=[[round(x, 1), round(y, 1)] for x, y in all_bolts], puck_center=[round(v, 1) for v in MAG_C], R_MAG=round(R_MAG, 1),
               Iz_kgm2=round(It, 6), mass_g=round(mt)), open(os.path.join(D, "disc_params.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
