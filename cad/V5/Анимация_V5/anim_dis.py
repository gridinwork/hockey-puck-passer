# Ролики разборки/сборки узлов V5 (финишная проверка): 1 Привод и цепь, 2 Кривошип, 3 Диск, 4 Трек.
# blender -b --factory-startup --python anim_dis.py -- <out_dir> [части=1,2,3,4] [шаг_кадров=1] [preview]
# Кадры: <out>/raw/#####.png + frames.json; сцена с ключами: blender/Разборка_V5.blend
# Глобальная система V5: начало — ось главного вала, z 0 — пол трека, X вправо, Y назад, выход шайбы −Y.
import bpy, bmesh, os, sys, math, json
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
A = sys.argv[sys.argv.index("--") + 1:]; OUT = A[0]
PARTS = [int(x) for x in (A[1].split(",") if len(A) > 1 else "1,2,3,4".split(","))]
STEP = int(A[2]) if len(A) > 2 else 1; PREVIEW = len(A) > 3 and A[3] == "preview"
D = os.path.dirname(os.path.abspath(__file__)); C = os.path.dirname(D)
J = lambda *p: json.load(open(os.path.join(C, *p), encoding="utf-8"))
TP, CP, DP, DSP = J("Трек", "track_params.json"), J("Кривошип", "crank_params.json"), J("Привод", "drive_params.json"), J("Диск", "disc_params.json")
CH = J("Привод", "chain_path.json")
sys.path.insert(0, os.path.join(C, "Привод")); from chain_path import cumul, at as path_at
S = 0.001; FPS = 12; ROT = 325.0                       # ротор в покое: коготь на 325°
MOVE, HOLD, AMOVE, AHOLD, INTRO, SERV, END = 24, 10, 16, 6, 30, 36, 24
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
OBJ = {}

def mat(n, c):
    m = bpy.data.materials.new(n); m.diffuse_color = c
    if c[3] < 1: m.surface_render_method = "BLENDED"
    return m
def imp(path, key, col, rz=0.0, name=None):
    bpy.ops.wm.stl_import(filepath=path); o = bpy.context.selected_objects[0]; o.name = name or key
    o.scale = (S,) * 3; o.rotation_euler = (0, 0, math.radians(rz)); o.data.materials.append(mat(key, col)); OBJ[key] = o; return o
def bm_obj(key, bm, col):
    me = bpy.data.meshes.new(key); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(key, me); sc.collection.objects.link(o)
    o.data.materials.append(mat(key, col)); OBJ[key] = o; return o
def cyl_into(bm, p, axis, r, z0, z1, seg=16, r2=None):
    """цилиндр/конус вдоль axis (мм): от p+axis*z0 до p+axis*z1"""
    R = Vector(axis).normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
    M = Matrix.Translation(Vector(p) * S) @ R @ Matrix.Translation((0, 0, (z0 + z1) / 2 * S))
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r * S, radius2=(r if r2 is None else r2) * S, depth=(z1 - z0) * S, matrix=M)
def box_into(bm, c, size, rz=0.0):
    M = Matrix.Translation(Vector(c) * S) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Diagonal((size[0] * S, size[1] * S, size[2] * S, 1))
    bmesh.ops.create_cube(bm, size=1.0, matrix=M)
FAST = (0.05, 0.75, 0.95, 1)   # крепёж — голубой (заметен)
def bolt(key, p, axis, d, L, head="hex"):
    """винт: головка у p, стержень вглубь по axis на L"""
    bm = bmesh.new(); r = d / 2
    if head == "hex": cyl_into(bm, p, axis, d * 0.9, -0.64 * d, 0, 6)
    elif head == "sock": cyl_into(bm, p, axis, d * 0.8, -d, 0, 20)
    elif head == "csk": cyl_into(bm, p, axis, d, 0, d * 0.55, 20, r2=r)
    cyl_into(bm, p, axis, r, 0, L, 12); return bm_obj(key, bm, FAST)
def nut(key, p, axis, d, h=None):
    bm = bmesh.new(); cyl_into(bm, p, axis, d * 0.95, 0, h or 0.8 * d, 6); return bm_obj(key, bm, FAST)
def ang(a, r, x0=0.0, y0=0.0): return (x0 + r * math.cos(math.radians(a)), y0 + r * math.sin(math.radians(a)))

# ---------------- сцена ----------------
STEEL, PRINT, BUY, LIGHT = (0.32, 0.35, 0.42, 1), (0.95, 0.52, 0.12, 1), (0.20, 0.40, 0.75, 1), (0.80, 0.80, 0.83, 1)
MD, MT, MK, MP = (os.path.join(C, n, "blender", "meshes") for n in ("Диск", "Трек", "Кривошип", "Привод"))
# рама (контекст)
imp(os.path.join(MP, "30_Основание_сталь3.stl"), "base", (0.55, 0.57, 0.60, 1), name="Основание 30")
imp(os.path.join(MP, "30a_Подкладка_FY_сталь6.stl"), "pad", (0.45, 0.47, 0.52, 1), name="Подкладка 30a")
for n, k in (("31_Стенка_левая_сталь3", "wL"), ("32_Стенка_задняя_сталь3", "wB"), ("33_Стенка_передняя_сталь3", "wF")):
    imp(os.path.join(MP, n + ".stl"), k, (0.55, 0.58, 0.64, 0.14), name=n)
imp(os.path.join(MP, "34_Плита_пружины_сталь8.stl"), "p34", STEEL, name="Плита пружины 34")
imp(os.path.join(MP, "35_Настил_сталь6.stl"), "deck", (0.55, 0.58, 0.64, 0.28), name="Настил 35")
for n, k in (("36_Плита_мотора_сталь6", "mplate"), ("37_Боковина_мотора_сталь6_A", "sideA"), ("37_Боковина_мотора_сталь6_B", "sideB")):
    imp(os.path.join(MP, n + ".stl"), k, (0.32, 0.35, 0.42, 0.45 if k != "mplate" else 1), name=n)
# привод
imp(os.path.join(MP, "F4D60_мотор-редуктор.stl"), "motor", (0.18, 0.28, 0.6, 1), name="Мотор-редуктор")
imp(os.path.join(MP, "L090_муфта.stl"), "cpl", (0.9, 0.55, 0.1, 1), name="Муфта L090")
for n, k, c in (("38_Вал_ведущий_1-2дюйма", "dshaft", LIGHT), ("35B12", "s12", (0.55, 0.57, 0.62, 1)), ("Втулка_12T", "s12hub", STEEL),
                ("UCFL201-8_верх", "ucU", BUY), ("UCFL201-8_низ", "ucD", BUY), ("39a_Рычаг_натяжителя_30x8", "arm", (0.6, 0.2, 0.7, 1)),
                ("Звёздочка_натяжителя_35B15", "idler", (0.55, 0.57, 0.62, 1)), ("Ось_натяжителя", "iaxle", STEEL),
                ("39b_Опора_рычага", "piv", STEEL), ("39c_Упор_пружины", "istop", STEEL), ("Ось_рычага", "pax", STEEL),
                ("Пружина_натяжителя", "ispr", (0.95, 0.8, 0.1, 1)), ("Винт_M6_ослабления", "iscrew", FAST)):
    imp(os.path.join(MP, n + ".stl"), k, c, name=n)
# кривошип и вал
PINA = ROT + CP["PIN_OFFSET"]
imp(os.path.join(MK, "20_Вал_главный_сталь45.stl"), "shaft", LIGHT, ROT, "Вал главный 20")
for n, k, c in (("25_Кривошип_сварной", "crank", STEEL), ("Палец_ISO7379_12x40", "cpin", LIGHT), ("Гайка_M10", "cnut", FAST)):
    imp(os.path.join(MK, n + ".stl"), k, c, PINA, n)
for n, k, c in (("23_Звёздочка_35B30_доработка", "s30", (0.55, 0.57, 0.62, 1)), ("24_Кулачок_звёздочки_сталь", "sdog", (0.85, 0.15, 0.15, 1)),
                ("6004_2RS", "b6004", BUY), ("22_Втулка_распорная", "spacer", STEEL), ("21_Корпус_стопора_сталь", "bsh", (0.1, 0.55, 0.3, 1)),
                ("CSK20", "csk", (0.1, 0.75, 0.35, 1)), ("FY15TF_верхний", "fyU", BUY), ("FY15TF_нижний", "fyD", BUY)):
    imp(os.path.join(MK, n + ".stl"), k, c, 0, n)
bm = bmesh.new(); a55 = ROT + 90; cyl_into(bm, (0, 0, 302), (math.cos(math.radians(a55)), math.sin(math.radians(a55)), 0), 3, -17.5, 17.5, 12)
bm_obj("xpin", bm, FAST).name = "Штифт кривошипа 6×35"
# диск
imp(os.path.join(MD, "vis_диск.stl"), "disc", PRINT, ROT, "Диск печатный 05")
imp(os.path.join(MD, "vis_крестовина.stl"), "cross", STEEL, ROT, "Крестовина сварная 10")
imp(os.path.join(MD, "vis_штифт.stl"), "dpin", (0.1, 0.1, 0.1, 1), ROT, "Штифт диска Ø5")
DB = []
for i, (x, y) in enumerate(DSP["bolts"]):
    a = math.radians(ROT); xx, yy = x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)
    zn = 12.0 if i < 3 else 7.0
    bolt(f"db{i}", (xx, yy, 22.0), (0, 0, -1), 4, 22.0 - zn + 4.2, "csk"); nut(f"dn{i}", (xx, yy, zn), (0, 0, -1), 4, 3.2); DB.append(i)
# трек
TILES = sorted(f[:-4] for f in os.listdir(MT) if f.endswith(".stl"))
for i, n in enumerate(TILES): imp(os.path.join(MT, n + ".stl"), f"T{i+1}", (0.97, 0.62, 0.25, 1), name=n)
PAD = 55.0; TH = [tuple(h) for h in TP["holes"]]; TIN = [h for h in TH if abs(h[0]) < PAD - 5 and abs(h[1]) < PAD - 5]
TB, TN = [], []
for i, (x, y) in enumerate(TH):
    inside = (x, y) in TIN
    bolt(f"tb{i}", (x, y, 0.0), (0, 0, -1), 3, 13.0 if inside else 11.0, "csk"); TB.append(f"tb{i}")
    if not inside: nut(f"tn{i}", (x, y, -7.0), (0, 0, -1), 3, 2.4); TN.append(f"tn{i}")
FYAX = [ang(a, 44.9) for a in (0, 90, 180, 270)]
for i, (x, y) in enumerate(FYAX):   # верхний FY: болт сверху через настил, гайка под фланцем
    bolt(f"fub{i}", (x, y, 252.0), (0, 0, -1), 10, 30.0, "hex"); cyl_into(bm := bmesh.new(), (x, y, 250.0), (0, 0, 1), 10, 0, 2, 24); bm_obj(f"fuw{i}", bm, FAST)
    nut(f"fun{i}", (x, y, 233.0), (0, 0, -1), 10, 8)
    bolt(f"fdb{i}", (x, y, -24.0), (0, 0, 1), 10, 20.0, "hex")      # нижний FY: снизу, резьба в основании+подкладке
# цепь
CPTS = [tuple(p) for p in CH["pts"]]; CCUM = cumul(CPTS); PITCH = CCUM[-1] / 56; bm = bmesh.new()
for i in range(56):
    (x, y), a = path_at(CPTS, CCUM, i * PITCH)
    cyl_into(bm, (x, y, CH["z"] - 4.75), (0, 0, 1), 2.6, 0, 9.5, 10); box_into(bm, (x + PITCH / 2 * math.cos(a), y + PITCH / 2 * math.sin(a), CH["z"]), (PITCH + 4, 9.8, 7.5), a)
bm_obj("chain", bm, (0.3, 0.3, 0.34, 1)).name = "Цепь #35"
# пружина LE 177N + рым-болт
def helix_bm(n_coils=26, R=20.0, wire=2.25, seg=10, per=20):
    bm = bmesh.new(); N = n_coils * per; rows = []
    for i in range(N + 1):
        t = i / N; a = 2 * math.pi * n_coils * t
        c = Vector((t, R * S * math.cos(a), R * S * math.sin(a))); nrm = Vector((0, math.cos(a), math.sin(a)))
        tg = Vector((1.0 / N, -R * S * math.sin(a) * 2 * math.pi * n_coils / N, R * S * math.cos(a) * 2 * math.pi * n_coils / N)).normalized(); bn = tg.cross(nrm)
        rows.append([bm.verts.new(c + (nrm * math.cos(2 * math.pi * j / seg) + bn * math.sin(2 * math.pi * j / seg)) * wire * S) for j in range(seg)])
    for i in range(N):
        for j in range(seg): bm.faces.new((rows[i][j], rows[i][(j + 1) % seg], rows[i + 1][(j + 1) % seg], rows[i + 1][j]))
    return bm
pin = Vector((*ang(PINA, CP["PIN_R"][1]), CP["SPRING_Z"])) * S; EYE = Vector(CP["EYE"]) * S
u = (EYE - pin).normalized(); L = (EYE - pin).length; HOOK = 35.0; rz = math.atan2(u.y, u.x)
coil = bm_obj("spr", helix_bm(), (0.95, 0.8, 0.1, 1)); coil.name = "Пружина LE 177N"
coil.location = pin + u * HOOK * S; coil.rotation_euler = (0, 0, rz); coil.scale = (L - 2 * HOOK * S, 1, 1)
for i, p in enumerate((pin + u * 0.017, EYE - u * 0.017)):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.017, minor_radius=0.00225, major_segments=32, minor_segments=8, location=p, rotation=(0, 0, rz))
    h = bpy.context.object; h.name = f"Крючок пружины {i+1}"; h.data.materials.append(mat("hook", (0.95, 0.8, 0.1, 1))); OBJ[f"hook{i}"] = h
aa = Vector((math.cos(math.radians(CP["ANCHOR_DEG"])), math.sin(math.radians(CP["ANCHOR_DEG"])), 0))
bpy.ops.mesh.primitive_torus_add(major_radius=0.008, minor_radius=0.0025, location=EYE, rotation=(math.pi / 2, 0, math.radians(CP["ANCHOR_DEG"]) + math.pi / 2))
OBJ["eye"] = bpy.context.object; OBJ["eye"].name = "Рым-болт M12"; OBJ["eye"].data.materials.append(mat("eye", LIGHT))
e_mm = Vector(CP["EYE"]); bm = bmesh.new(); cyl_into(bm, e_mm + aa * 8, aa, 6, 0, 34, 12); bm_obj("eyesh", bm, LIGHT).name = "Стержень рым-болта"
nut("eyenut", e_mm + aa * 16, aa, 12, 10).name = "Гайка рым-болта M12"
# магазин: прутки и стопка шайб
MX, MY = TP["MAG_C"]
for k in range(4):
    bm = bmesh.new(); x, y = ang(TP["ANG"]["magazine"] + 45 + 90 * k, 43.5, MX, MY); cyl_into(bm, (x, y, 25), (0, 0, 1), 4, 0, 400, 16)
    bm_obj(f"rod{k}", bm, (0.6, 0.62, 0.66, 1)).name = f"Пруток магазина {k+1}"
for k in range(6):
    bm = bmesh.new(); cyl_into(bm, (MX, MY, 22.2 + 25.6 * k), (0, 0, 1), 38.1, 0, 25.2, 48); bm_obj(f"puck{k}", bm, (0.05, 0.05, 0.06, 1)).name = f"Шайба {k+1}"
# винты UCFL и мотора
for i, sx in enumerate((-45, 45)):
    x = DP["DRV"][0] + sx; bolt(f"ub{i}", (x, 0, 261.5), (0, 0, -1), 10, 41.0, "hex"); nut(f"un{i}", (x, 0, 232.5), (0, 0, -1), 10, 8)
MS = [(DP["DRV"][0] + sx * 34.3, DP["DRV"][1] + sy * 34.3) for sx in (-1, 1) for sy in (-1, 1)]
for i, (x, y) in enumerate(MS): bolt(f"ms{i}", (x, y, 153.0), (0, 0, -1), 6, 14.0, "sock")

# ---------------- сценарий ----------------
G = lambda keys, *moves, rot=None: dict(keys=keys, moves=[Vector(m) for m in moves], rot=rot)
SPRING = ["spr", "hook0", "hook1"]; FYUB = [f"fub{i}" for i in range(4)] + [f"fuw{i}" for i in range(4)]
CRANK = ["crank", "cpin", "cnut", "xpin"]; SPRG = ["s30", "sdog", "b6004"]; BSH = ["bsh", "csk"]
DISCG = ["disc", "cross"] + [f"db{i}" for i in DB] + [f"dn{i}" for i in DB]
TENS = ["arm", "idler", "iaxle", "ispr", "iscrew"]
d283 = Vector((math.cos(math.radians(283)), math.sin(math.radians(283)), 0))
PART = [
 dict(key="drive", title="Привод и цепь", cam=(-0.80, 0.45, 0.90), lens=32,
      pre=[], pre_t="Машина собрана. Начинаем с пружины и цепи — без них снимается всё остальное.",
      steps=[
       dict(t="Ослабить гайку рым-болта", b="Гайку M12 за плитой 34 откручиваем на 15 мм — пружина ослабнет.", l="Гайка рым-болта", g=[G(["eyenut"], aa * 15)]),
       dict(t="Снять пружину", b="Рым-болт подаётся к валу, крючки снимаются с пальца и с рым-болта.", l="Пружина LE 177N",
            g=[G(["eye", "eyesh"], -aa * 12), G(SPRING, -aa * 12, (0, 0, 140))], hide=SPRING),
       dict(t="Ослабить натяжитель", b="Винтом M6 сжимаем пружину натяжителя — рычаг со звёздочкой 15T отходит от цепи.", l="Натяжитель",
            g=[G(TENS, rot=(-12, DP["PIV"]))]),
       dict(t="Снять цепь", b="Цепь #35 (56 звеньев) снимается вверх со звёздочек 30T и 12T.", l="Цепь #35", g=[G(["chain"], (0, 0, 90))], hide=["chain"]),
       dict(t="4 винта M6 мотора", b="Винты держат редуктор торцом под плитой 36 (доступ сбоку коробки).", l="Винты M6", g=[G([f"ms{i}" for i in range(4)], (0, 0, 30))], hide=[f"ms{i}" for i in range(4)]),
       dict(t="Вынуть мотор-редуктор", b="Вниз на 20 мм (вал выходит из муфты), вправо и вперёд через открытую сторону рамы.", l="Мотор-редуктор",
            g=[G(["motor"], (0, 0, -20), (80, 0, 0), (0, -330, 0))], hide=["motor"]),
       dict(t="Снять муфту L090", b="Полумуфта ведущего вала с крестовиной — вниз и тем же путём.", l="Муфта L090",
            g=[G(["cpl"], (0, 0, -60), (80, 0, 0), (0, -330, 0))], hide=["cpl"]),
       dict(t="Вынуть ведущий вал с 12T", b="Ослабить стопорные винты вкладышей UCFL, вал со звёздочкой 12T — вверх.", l="Ведущий вал + 12T",
            g=[G(["dshaft", "s12", "s12hub"], (0, 0, 170))], hide=["dshaft", "s12", "s12hub"]),
       dict(t="2 болта M10 подшипников UCFL", b="Общие болты: верхний UCFL — над настилом, нижний — под ним.", l="Болты M10",
            g=[G(["ub0", "ub1"], (0, 0, 60)), G(["un0", "un1"], (0, 0, -40))], hide=["ub0", "ub1", "un0", "un1"]),
       dict(t="Снять подшипники UCFL", b="Верхний — вверх, нижний — вниз.", l="UCFL201-8", g=[G(["ucU"], (0, 0, 60)), G(["ucD"], (0, 0, -60))]),
      ],
      serv=("Обслуживание привода", "Цепь: смазка, вытяжка (натяжитель выбирает до 20 мм). UCFL: люфт. Мотор-редуктор: шум, нагрев."),
      asm={0: "Затянуть гайку рым-болта: натяжение пружины ±10 мм", 2: "Отпустить винт M6: пружина прижмёт звёздочку к цепи",
           9: "Поставить UCFL сверху и снизу настила", 8: "2 болта M10 с гайками", 7: "Вал с 12T сверху через оба UCFL, затянуть винты вкладышей",
           6: "Муфта на вал снизу", 5: "Мотор: вал в муфту, торец к плите 36", 4: "4 винта M6", 3: "Цепь на звёздочки", 1: "Пружина: крючки на палец и рым-болт"}),
 dict(key="crank", title="Кривошип и стопор", cam=(-0.55, -0.80, 0.85), lens=35,
      pre=SPRING + ["chain"], pre_t="Пружина и цепь уже сняты (часть 1). Мотор и ведущий вал остаются на месте.",
      steps=[
       dict(t="Гайка M10 пальца пружины", b="Гайка с нейлоновым кольцом снизу пластины кривошипа.", l="Гайка M10", g=[G(["cnut"], (0, 0, -45))], hide=["cnut"]),
       dict(t="Палец пружины ISO 7379", b="Винт с буртом Ø12 вынимается вверх. Отверстия r 30 / 38 / 46 — сила броска.", l="Палец пружины", g=[G(["cpin"], (0, 0, 90))], hide=["cpin"]),
       dict(t="Выбить штифт кривошипа 6×35", b="Пружинный штифт поперёк ступицы и вала — выбить бородком.", l="Штифт 6×35",
            g=[G(["xpin"], (60 * math.cos(math.radians(a55)), 60 * math.sin(math.radians(a55)), 0))], hide=["xpin"]),
       dict(t="Снять кривошип 25", b="Сварной кривошип (пластина 10 + ступица + кулачок) — вверх с вала Ø20.", l="Кривошип 25",
            g=[G(["crank"], (0, 0, 110), (210, 70, 0))]),
       dict(t="Снять звёздочку 30T", b="Звёздочка 35B30 с подшипником 6004 и красным кулачком 24 — свободно на валу.", l="Звёздочка 30T + 6004",
            g=[G(SPRG, (0, 0, 110), (210, -30, 0))]),
       dict(t="Распорная втулка 22", b="Тонкая втулка между CSK20 и подшипником 6004.", l="Втулка 22", g=[G(["spacer"], (0, 0, 120), (210, -110, 0))]),
       dict(t="4 винта M6 корпуса стопора", b="Винты на 45°. Между ними — выборки во фланце под головки болтов верхнего FY.", l="Винты M6",
            g=[G([f"bsw{i}" for i in range(4)], (0, 0, 40))], hide=[f"bsw{i}" for i in range(4)]),
       dict(t="Корпус стопора 21 с CSK20", b="Обгонная муфта CSK20 запрессована в корпус и на вал (k6) — снять съёмником.", l="Стопор CSK20",
            g=[G(BSH, (0, 0, 110), (210, -180, 0))]),
      ],
      serv=("Обслуживание", "CSK20: смазка, вал назад не проворачивается. 6004: люфт. Кулачки: износ, резиновая накладка 3 мм на кулачке 24."),
      asm={7: "Корпус с CSK20 на вал (направление!), к настилу", 6: "4 винта M6", 5: "Втулка 22", 4: "Звёздочка 30T с 6004",
           3: "Кривошип на вал Ø20", 2: "Штифт 6×35 через ступицу и вал", 1: "Палец в нужное отверстие (r 38 — норма)", 0: "Гайка M10"}),
 dict(key="disc", title="Диск", cam=(0.85, -0.50, 0.60), lens=32, nofit=[f"rod{k}" for k in range(4)] + [f"puck{k}" for k in range(6)],
      pre=SPRING + ["chain"] + CRANK + SPRG + ["spacer"] + BSH + [f"bsw{i}" for i in range(4)],
      pre_t="Сняты пружина, цепь и весь пакет кривошипа (части 1–2). Диск снимается вместе с главным валом.",
      steps=[
       dict(t="Вынуть шайбы", b="Стопку шайб — вверх из магазина.", l="Шайбы", g=[G([f"puck{k}" for k in range(6)], (0, 0, 260))], hide=[f"puck{k}" for k in range(6)]),
       dict(t="Вынуть 4 прутка магазина", b="Прутки стоят над диском — их вынимают вверх через кольца.", l="Прутки магазина",
            g=[G([f"rod{k}" for k in range(4)], (0, 0, 300))], hide=[f"rod{k}" for k in range(4)]),
       dict(t="Ослабить винты вкладышей FY", b="По 2 стопорных винта у верхнего и нижнего FY 15 TF.", l="FY 15 TF", g=[], anchor="fyU"),
       dict(t="Выбить штифт диска Ø5", b="Штифт поперёк ступицы крестовины и вала.", l="Штифт Ø5",
            g=[G(["dpin"], (60 * math.cos(math.radians(a55)), 60 * math.sin(math.radians(a55)), 0))], hide=["dpin"]),
       dict(t="Вынуть главный вал вверх", b="Вал Ø15/Ø20 выходит вверх через верхний FY. Ступица диска остаётся свободной.", l="Главный вал 20",
            g=[G(["shaft"], (0, 0, 420))], hide=["shaft"]),
       dict(t="Вынуть диск вперёд", b="Приподнять на 10 мм (противовес над стенкой канала) и вывести через открытую переднюю сторону.", l="Диск с крестовиной",
            g=[G(DISCG, (0, 0, 10), tuple(d283 * 320))]),
       dict(t="5 винтов M4 с потайной головкой", b="Винты сверху диска, гайки M4 с нейлоном — под крестовиной.", l="Винты M4",
            g=[G([f"db{i}" for i in DB], (0, 0, 30)), G([f"dn{i}" for i in DB], (0, 0, -25))], hide=[f"db{i}" for i in DB] + [f"dn{i}" for i in DB]),
       dict(t="Снять печатный диск 05", b="Пластиковый диск поднимается со стальной крестовины.", l="Диск PETG 05", g=[G(["disc"], (0, 0, 70))]),
      ],
      serv=("Осмотр диска", "Трещины у паза и у винтов. Сломался — печатаем новый 05_Диск_печать_PETG.stl, крестовина та же."),
      asm={7: "Диск на крестовину", 6: "5 винтов M4 + гайки", 5: "Диск на место, ступица по оси", 4: "Вал сверху через FY и ступицу",
           3: "Штифт Ø5 через ступицу и вал", 2: "Выставить диск по высоте, затянуть винты вкладышей", 1: "Прутки магазина", 0: "Шайбы в магазин"}),
 dict(key="track", title="Трек и нижний подшипник", cam=(0.30, -0.75, 0.95), lens=32,
      pre=SPRING + ["chain"] + CRANK + SPRG + ["spacer"] + BSH + [f"bsw{i}" for i in range(4)] + DISCG + ["dpin", "shaft"] + [f"rod{k}" for k in range(4)] + [f"puck{k}" for k in range(6)],
      pre_t="Диск и вал уже сняты (часть 3). Трек — 4 печатные плитки на основании.",
      steps=[
       dict(t="Винты M3 плиток", b="Потайные M3: снаружи — с гайкой снизу, над подкладкой 30a — в резьбу без гаек.", l="Винты M3",
            g=[G(TB, (0, 0, 25)), G(TN, (0, 0, -25))], hide=TB + TN),
       dict(t="Снять плитки T1–T4", b="Каждая плитка ≤ 290 мм — печать на A2L. Меняются по одной.", l="Плитки трека",
            g=[G([f"T{i+1}"], (0, 0, 40), (110, 0, 0)) for i in range(len(TILES))]),
       dict(t="4 болта M10 нижнего FY", b="Снизу, в резьбу основания с подкладкой 30a — сверху ровно, плиткам ничего не мешает.", l="Болты M10 FY",
            g=[G([f"fdb{i}" for i in range(4)], (0, 0, -50))], hide=[f"fdb{i}" for i in range(4)]),
       dict(t="Снять нижний FY 15 TF", b="Подшипник — вниз.", l="FY 15 TF нижний", g=[G(["fyD"], (0, 0, -60))]),
      ],
      serv=("Осмотр трека", "Плитки — износ пола в зоне когтя. Основание сверху ровное: под плитками нет головок и гаек."),
      asm={3: "Нижний FY снизу", 2: "4 болта M10", 1: "Плитки на место (по отверстиям)", 0: "Винты M3"}),
]
for i, (x, y) in enumerate(ang(a, 35) for a in (45, 135, 225, 315)): bolt(f"bsw{i}", (x, y, 256.0), (0, 0, -1), 6, 14.0, "sock")
# плитки: определить квадрант по центру сетки, направление разноса — от оси
for i in range(len(TILES)):
    o = OBJ[f"T{i+1}"]; cs = [o.matrix_world @ Vector(c) for c in o.bound_box]; cx = sum(c.x for c in cs) / 8; cy = sum(c.y for c in cs) / 8
    PART[3]["steps"][1]["g"][i]["moves"][1] = Vector((cx, cy, 0)).normalized() * 110 / S   # мм (cx, cy — в метрах, нужен только курс)
    PART[3]["steps"][1]["g"][i]["moves"][1] *= S

# ---------------- матрицы состояний и ключи ----------------
def gT(g, frac=1.0):
    """матрица перемещения группы (мм) — полная или на долю пути по точкам"""
    pts = [Vector((0, 0, 0))]
    for m in g["moves"]: pts.append(pts[-1] + m)
    return pts
def tmat(g, k):
    """матрица после k-й точки пути"""
    pts = gT(g); M = Matrix.Translation(pts[k] * S)
    if g["rot"] and k > 0:
        a, p = g["rot"]; P = Vector((p[0], p[1], 0)) * S; M = Matrix.Translation(P) @ Matrix.Rotation(math.radians(a) * k / max(1, len(g["moves"]) or 1), 4, "Z") @ Matrix.Translation(-P)
    return M
for p in PART:
    for s in p["steps"]:
        for g in s["g"]:
            if g["rot"] and not g["moves"]: g["moves"] = [Vector((0, 0, 0))]
M0 = {k: o.matrix_world.copy() for k, o in OBJ.items()}
f = 0; KEYS = {}; VIS = []; FR = []      # KEYS[key] = [(frame, matrix)], VIS = (key, f_from, f_to) скрыт, FR = описание кадров
def key(k, fr, M): KEYS.setdefault(k, []).append((fr, M.copy()))
for pi, p in enumerate(PART):
    if pi + 1 not in PARTS: continue
    p["f0"] = f; n = len(p["steps"]); state = {k: M0[k] for k in OBJ}; hist = [dict(state)]
    for k in p["pre"]: VIS.append((k, f, None))     # конец — в конце части
    FR += [dict(f=f + i, part=pi, ph="intro", k=0, n=n) for i in range(INTRO)]; f += INTRO
    seg = []
    for si, s in enumerate(p["steps"]):           # разборка
        for g in s["g"]:
            npt = len(g["moves"])
            for k in g["keys"]:
                key(k, f, state[k])
                for j in range(1, npt + 1): key(k, f + round(MOVE * j / npt), tmat(g, j) @ state[k])
        for g in s["g"]:
            for k in g["keys"]: state[k] = tmat(g, len(g["moves"])) @ state[k]
        hist.append(dict(state)); s["fd"] = (f, f + MOVE)
        FR += [dict(f=f + i, part=pi, ph="dis", k=si, n=n) for i in range(MOVE + HOLD)]; f += MOVE + HOLD
    FR += [dict(f=f + i, part=pi, ph="serv", k=n - 1, n=n) for i in range(SERV)]; f += SERV
    for si in range(n - 1, -1, -1):              # сборка
        s = p["steps"][si]
        for g in s["g"]:
            npt = len(g["moves"])
            for k in g["keys"]:
                key(k, f, hist[si + 1][k])
                for j in range(1, npt + 1):
                    jj = npt - j; key(k, f + round(AMOVE * j / npt), tmat(g, jj) @ hist[si][k])
        s["fa"] = (f, f + AMOVE)
        FR += [dict(f=f + i, part=pi, ph="asm", k=si, n=n) for i in range(AMOVE + AHOLD)]; f += AMOVE + AHOLD
        for k in s.get("hide", []): VIS.append((k, s["fd"][1], s["fa"][0]))
    FR += [dict(f=f + i, part=pi, ph="end", k=0, n=n) for i in range(END)]; f += END
    VIS[:] = [(k, a, b if b is not None else f) for k, a, b in VIS]
    p["f1"] = f
    p["hist"] = hist
NF = f
for k, lst in KEYS.items():
    o = OBJ[k]; lst.sort(key=lambda t: t[0])
    for fr, M in lst:
        o.matrix_world = M; o.keyframe_insert("location", frame=fr + 1); o.keyframe_insert("rotation_euler", frame=fr + 1)
for k, o in OBJ.items():
    hid = [False] * (NF + 2)
    for kk, a, b in VIS:
        if kk == k:
            for x in range(a, b): hid[x] = True
    if not any(hid): continue
    prev = None
    for x in range(NF + 1):
        if hid[x] != prev:
            o.hide_render = o.hide_viewport = hid[x]; o.keyframe_insert("hide_render", frame=x + 1); o.keyframe_insert("hide_viewport", frame=x + 1); prev = hid[x]
    for fc in o.animation_data.action.fcurves if o.animation_data and o.animation_data.action else []:
        if fc.data_path.startswith("hide"):
            for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
    o.hide_render = o.hide_viewport = False
# ---------------- камеры: по кадру на часть, подгон по габаритам узла во всех состояниях ----------------
def corners(o, M): return [M @ Vector(c) for c in o.bound_box]
sc.frame_start, sc.frame_end = 1, NF; sc.render.fps = FPS
for pi, p in enumerate(PART):
    if pi + 1 not in PARTS: continue
    keys = {k for s in p["steps"] for g in s["g"] for k in g["keys"]} | ({s.get("anchor") for s in p["steps"]} - {None})
    hidden_after = {}
    for si, s in enumerate(p["steps"]):
        for k in s.get("hide", []): hidden_after[k] = si
    pts = []; owner = []
    for k in keys - set(p.get("nofit", [])):
        for si, st in enumerate(p["hist"]):
            if k in hidden_after and si > hidden_after[k]: continue
            pts += corners(OBJ[k], st[k]); owner += [k] * 8
    lo = Vector((min(v.x for v in pts), min(v.y for v in pts), min(v.z for v in pts))); hi = Vector((max(v.x for v in pts), max(v.y for v in pts), max(v.z for v in pts)))
    c = (lo + hi) / 2; back = Vector(p["cam"]).normalized(); fwd = -back; right = fwd.cross(Vector((0, 0, 1))).normalized(); up = right.cross(fwd)
    th = 18 / p["lens"] * 0.90; tv = th * 9 / 16 * 0.78
    d = max(max(abs((v - c).dot(right)) / th, abs((v - c).dot(up)) / tv) + (v - c).dot(back) for v in pts) * 1.04
    cd = bpy.data.cameras.new(p["key"]); cd.lens = p["lens"]; cd.clip_start = 0.01; cd.clip_end = 20
    cam = bpy.data.objects.new("Камера_" + p["title"], cd); sc.collection.objects.link(cam)
    cam.location = c + back * d; cam.rotation_euler = fwd.to_track_quat("-Z", "Y").to_euler(); p["cam_o"] = cam
    # подгон по реальной проекции: узел в рамке x 0,04…0,96, y 0,10…0,85 (сверху плашка подписи, снизу метки)
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    TX, TY = (0.04, 0.96), (0.10, 0.85)
    for it in range(8):
        bpy.context.view_layer.update()
        vs = [world_to_camera_view(sc, cam, v) for v in pts]
        x0, x1 = min(v.x for v in vs), max(v.x for v in vs); y0, y1 = min(v.y for v in vs), max(v.y for v in vs)
        dist = (cam.location - c).dot(back); W = 2 * dist * 18 / p["lens"]; H = W * 9 / 16
        cam.location += right * ((x0 + x1) / 2 - sum(TX) / 2) * W + up * ((y0 + y1) / 2 - sum(TY) / 2) * H
        s = max((x1 - x0) / (TX[1] - TX[0]), (y1 - y0) / (TY[1] - TY[0]))
        cam.location += back * dist * (s - 1) * 0.9
    ex = [owner[i] for i in (min(range(len(vs)), key=lambda i: vs[i].y), max(range(len(vs)), key=lambda i: vs[i].y), min(range(len(vs)), key=lambda i: vs[i].x), max(range(len(vs)), key=lambda i: vs[i].x))]
    print("CAM", p["title"], "крайние низ/верх/лево/право:", ex)
    print("CAM", p["title"], [round(x, 3) for x in cam.location], "рамка", round(x0, 2), round(x1, 2), round(y0, 2), round(y1, 2), flush=True)
    mk = sc.timeline_markers.new(p["title"], frame=p["f0"] + 1); mk.camera = cam
# ---------------- рендер ----------------
sc.render.engine = "BLENDER_WORKBENCH"; sh = sc.display.shading
sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_cavity = True; sh.cavity_type = "BOTH"; sh.show_object_outline = True
sh.show_backface_culling = True
sc.render.resolution_x, sc.render.resolution_y = 1280, 720; sc.render.resolution_percentage = 100
sc.world = bpy.data.worlds.new("w"); sc.world.color = (1, 1, 1); sc.view_settings.view_transform = "Standard"
RD = os.path.join(OUT, "raw"); os.makedirs(RD, exist_ok=True)
NAMES = {}
for pi, p in enumerate(PART):
    for si, s in enumerate(p["steps"]): NAMES[(pi, si)] = s
todo = FR[::STEP]
if PREVIEW:      # ключевые кадры: конец каждого шага разборки, обслуживание, середина сборки
    want = set()
    for pi, p in enumerate(PART):
        if pi + 1 not in PARTS: continue
        want.add(p["f0"] + 2); want |= {s["fd"][1] for s in p["steps"]}; want.add(p["steps"][len(p["steps"]) // 2]["fa"][0] + AMOVE // 2)
    todo = [r for r in FR if r["f"] in want]
info = []
for r in todo:
    fr = r["f"]; sc.frame_set(fr + 1); p = PART[r["part"]]; sc.camera = p["cam_o"]
    s = p["steps"][r["k"]]; lab = None
    if r["ph"] in ("dis", "asm"):
        ak = s.get("anchor") or (s["g"][0]["keys"][0] if s["g"] else None)
        if ak:
            o = OBJ[ak]; dg = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(dg)
            cs = [oe.matrix_world @ Vector(c) for c in o.bound_box]; cc = sum(cs, Vector()) / 8
            v = world_to_camera_view(sc, sc.camera, cc); lab = [s["l"], [round(v.x * 1280), round((1 - v.y) * 720)]]
    if r["ph"] == "intro": t1, t2 = f"Часть {r['part']+1}. {p['title']} — разборка и сборка", p["pre_t"]
    elif r["ph"] == "dis": t1, t2 = s["t"], s["b"]
    elif r["ph"] == "serv": t1, t2 = p["serv"]
    elif r["ph"] == "asm": t1, t2 = "Сборка: " + p["asm"].get(r["k"], s["t"].lower()), "Обратно шагу разборки «" + s["t"] + "»."
    else: t1, t2 = f"{p['title']} собран", "Узел в рабочем положении."
    info.append(dict(f=fr, part=r["part"], ptitle=p["title"], nparts=len(PART), ph=r["ph"], k=r["k"], n=r["n"], t1=t1, t2=t2, lab=lab))
    sc.render.filepath = os.path.join(RD, f"{fr:05d}.png"); bpy.ops.render.render(write_still=True)
    if len(info) % 25 == 0: print("RENDER", len(info), "/", len(todo), flush=True)
json.dump(dict(fps=FPS, frames=info, parts=[dict(title=p["title"], f0=p.get("f0"), f1=p.get("f1")) for p in PART]),
          open(os.path.join(OUT, "frames.json"), "w", encoding="utf-8"), ensure_ascii=False)
if not PREVIEW:
    sc.frame_set(1); sc.camera = PART[PARTS[0] - 1]["cam_o"]
    sys.path.insert(0, C); import blender_tidy; blender_tidy.tidy(sc.camera.name)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D, "blender", "Разборка_V5.blend"), compress=True)
print("DONE", len(info), "кадров", flush=True)
