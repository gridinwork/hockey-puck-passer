# Часть «Работа» V5 (рецепт «Светлячок», справочник 16): медленный разбор цикла + 3 цикла в реальном времени, шайбы 1–4 из магазина.
# blender -b --factory-startup --python anim_work.py -- <out_dir> [preview]   -> <out>/work/####.png + frames.json, сцена blender/Работа_V5.blend (с ключами)
import bpy, os, sys, math, json
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
A = sys.argv[sys.argv.index("--") + 1:]; OUT = A[0]
PREVIEW = len(A) > 1 and A[1] == "preview"
D = os.path.dirname(os.path.abspath(__file__)); C = os.path.dirname(D)
TP = json.load(open(os.path.join(C, "Трек", "track_params.json"), encoding="utf-8"))
CP = json.load(open(os.path.join(C, "Кривошип", "crank_params.json"), encoding="utf-8"))
TR = json.load(open(os.path.join(C, "Трек", "traj_r38.json"), encoding="utf-8")); rows, info = TR["rows"], TR["info"]
DP = json.load(open(os.path.join(C, "Привод", "drive_params.json"), encoding="utf-8"))
CH = json.load(open(os.path.join(C, "Привод", "chain_path.json"), encoding="utf-8"))
sys.path.insert(0, os.path.join(C, "Привод")); from chain_path import cumul, at as path_at
S = 0.001; FPS = 24
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def mat(n, c):
    m = bpy.data.materials.new(n); m.diffuse_color = c; return m
def imp(path, name, col, parent=None):
    bpy.ops.wm.stl_import(filepath=path); o = bpy.context.selected_objects[0]; o.name = name; o.scale = (S,) * 3
    o.data.materials.append(mat(name, col)); o.parent = parent; return o
def empty(n):
    e = bpy.data.objects.new(n, None); sc.collection.objects.link(e); return e
STEEL, PRINT, BUY = (0.30, 0.33, 0.40, 1), (0.95, 0.50, 0.10, 0.5), (0.20, 0.40, 0.75, 1)
rotor = empty("Ротор"); crank_g = empty("Кривошип_группа"); crank_g.parent = rotor
crank_g.rotation_euler = (0, 0, math.radians(CP["PIN_OFFSET"]))          # палец = коготь − 17°
spr_g = empty("Звёздочка_группа")
MD, MT, MK = os.path.join(C, "Диск", "blender", "meshes"), os.path.join(C, "Трек", "blender", "meshes"), os.path.join(C, "Кривошип", "blender", "meshes")
imp(os.path.join(MD, "vis_диск.stl"), "Диск", PRINT, rotor); imp(os.path.join(MD, "vis_крестовина.stl"), "Крестовина", STEEL, rotor)
imp(os.path.join(MD, "vis_штифт.stl"), "Штифт_диска", (0.1, 0.1, 0.1, 1), rotor)
imp(os.path.join(MK, "20_Вал_главный_сталь45.stl"), "Вал", (0.75, 0.75, 0.78, 1), rotor)
for n, c in (("25_Кривошип_сварной", STEEL), ("Палец_ISO7379_12x40", (0.8, 0.8, 0.82, 1)), ("Гайка_M10", (0.8, 0.8, 0.82, 1))):
    imp(os.path.join(MK, n + ".stl"), n, c, crank_g)
for n, c in (("23_Звёздочка_35B30_доработка", (0.55, 0.57, 0.62, 1)), ("24_Кулачок_звёздочки_сталь", (0.85, 0.15, 0.15, 1)), ("6004_2RS", BUY)):
    imp(os.path.join(MK, n + ".stl"), n, c, spr_g)
for n, c in (("21_Корпус_стопора_сталь", (0.1, 0.55, 0.3, 1)), ("CSK20", (0.1, 0.7, 0.35, 1)), ("22_Втулка_распорная", STEEL),
             ("FY15TF_верхний", BUY), ("FY15TF_нижний", BUY)):
    imp(os.path.join(MK, n + ".stl"), n, c)
MP = os.path.join(C, "Привод", "blender", "meshes")
deck = imp(os.path.join(MP, "35_Настил_сталь6.stl"), "Настил", (0.55, 0.58, 0.64, 0.25))
frame_objs = [imp(os.path.join(MP, n + ".stl"), n, (0.55, 0.58, 0.64, a)) for n, a in (("30_Основание_сталь3", 1), ("31_Стенка_левая_сталь3", 0.18),
              ("32_Стенка_задняя_сталь3", 0.18), ("33_Стенка_передняя_сталь3", 0.18), ("34_Плита_пружины_сталь8", 1))]
for n, c in (("F4D60_мотор-редуктор", (0.2, 0.3, 0.6, 1)), ("UCFL201-8_верх", BUY), ("UCFL201-8_низ", BUY), ("36_Плита_мотора_сталь6", STEEL),
             ("37_Боковина_мотора_сталь6_A", (0.3, 0.33, 0.4, 0.35)), ("37_Боковина_мотора_сталь6_B", (0.3, 0.33, 0.4, 0.35)),
             ("39a_Рычаг_натяжителя_30x8", (0.6, 0.2, 0.7, 1)), ("39b_Опора_рычага", STEEL), ("39c_Упор_пружины", STEEL), ("Ось_натяжителя", STEEL),
             ("Ось_рычага", STEEL), ("Пружина_натяжителя", (0.95, 0.8, 0.1, 1)), ("Винт_M6_ослабления", (0.8, 0.8, 0.82, 1))):
    imp(os.path.join(MP, n + ".stl"), n, c)
drv_g = empty("Ведущий_группа"); drv_g.location = (DP["DRV"][0] * S, DP["DRV"][1] * S, 0)
for n, c in (("35B12", (0.55, 0.57, 0.62, 1)), ("38_Вал_ведущий_1-2дюйма", (0.75, 0.75, 0.78, 1)), ("L090_муфта", (0.85, 0.5, 0.1, 1)), ("Втулка_12T", STEEL)):
    o = imp(os.path.join(MP, n + ".stl"), n, c, drv_g); o.location = (-DP["DRV"][0] * S, -DP["DRV"][1] * S, 0)
bpy.ops.mesh.primitive_cube_add(size=1); mk = bpy.context.object; mk.name = "Метка_муфты"; mk.scale = (0.008, 0.012, 0.03)
mk.location = (0.027, 0, (DP["CPL"][0] + DP["CPL"][1]) / 2 * S); mk.parent = drv_g; mk.data.materials.append(mat("метка", (1, 1, 1, 1)))
idl_g = empty("Натяжитель_группа"); idl_g.location = (DP["IDLER"][0] * S, DP["IDLER"][1] * S, 0)
o = imp(os.path.join(MP, "Звёздочка_натяжителя_35B15.stl"), "Звёздочка_натяжителя", (0.55, 0.57, 0.62, 1), idl_g); o.location = (-DP["IDLER"][0] * S, -DP["IDLER"][1] * S, 0)
bpy.ops.mesh.primitive_cube_add(size=1); mk2 = bpy.context.object; mk2.scale = (0.012, 0.004, 0.006); mk2.location = (0.012, 0, DP["CHAIN_Z"] * S + 0.004)
mk2.parent = idl_g; mk2.data.materials.append(mat("метка2", (1, 1, 1, 1)))
# цепь: 56 звеньев (ролик + пластины), движется по пути chain_path.json
CPTS = [tuple(p) for p in CH["pts"]]; CCUM = cumul(CPTS); NLINK = 56; PITCH = CCUM[-1] / NLINK
links = []
for i in range(NLINK):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.0026, depth=0.0095, vertices=12); r_ = bpy.context.object; r_.name = f"Ролик_{i}"
    r_.data.materials.append(mat("ролик", (0.25, 0.25, 0.28, 1)))
    bpy.ops.mesh.primitive_cube_add(size=1); pl = bpy.context.object; pl.name = f"Пластины_{i}"; pl.scale = (PITCH * S + 0.004, 0.0098, 0.0075)
    pl.data.materials.append(mat("пластина", (0.35, 0.35, 0.4, 1) if i % 2 else (0.5, 0.5, 0.55, 1))); links.append((r_, pl))
for f in sorted(os.listdir(MT)): imp(os.path.join(MT, f), f[:-4], (0.55, 0.75, 0.95, 1))
# кулачок кривошипа подсветить: он в составе сварного кривошипа, поэтому отдельная жёлтая метка на его грани
# ---------- пружина LE 177N: витки (единичная длина по X) + 2 крючка ----------
def helix_mesh(name, n_coils=26, R=20.0, wire=2.25, seg=12, per=24):
    vs, fs = [], []
    N = n_coils * per
    for i in range(N + 1):
        t = i / N; a = 2 * math.pi * n_coils * t
        cx, cy, cz = t, R * math.cos(a) * S, R * math.sin(a) * S
        tang = Vector((1.0 / N, -R * S * math.sin(a) * 2 * math.pi * n_coils / N, R * S * math.cos(a) * 2 * math.pi * n_coils / N)).normalized()
        nrm = Vector((0, math.cos(a), math.sin(a))); bn = tang.cross(nrm)
        for j in range(seg):
            b_ = 2 * math.pi * j / seg; off = (nrm * math.cos(b_) + bn * math.sin(b_)) * wire * S
            vs.append((cx + off.x, cy + off.y, cz + off.z))
    for i in range(N):
        for j in range(seg):
            a0 = i * seg + j; a1 = i * seg + (j + 1) % seg; b0 = a0 + seg; b1 = a1 + seg
            fs.append((a0, a1, b1, b0))
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    o.data.materials.append(mat(name, (0.95, 0.8, 0.1, 1))); return o
coil = helix_mesh("Пружина_витки")
hooks = []
for i in range(2):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.017, minor_radius=0.00225, major_segments=32, minor_segments=8)
    h = bpy.context.object; h.name = f"Пружина_крючок_{i}"; h.data.materials.append(mat("крючок", (0.95, 0.8, 0.1, 1))); hooks.append(h)
HOOK = 35.0
EYE = Vector(CP["EYE"]) * S
bpy.ops.mesh.primitive_torus_add(major_radius=0.008, minor_radius=0.0025, location=EYE, rotation=(math.pi / 2, 0, math.radians(CP["ANCHOR_DEG"]) + math.pi / 2))
eye = bpy.context.object; eye.name = "Рым_болт"; eye.data.materials.append(mat("рым", (0.8, 0.8, 0.82, 1)))
# ---------- шайбы, магазин, подсветки, стрелка, след (как в ролике трека) ----------
def cyl(name, r, h, col):
    bpy.ops.mesh.primitive_cylinder_add(radius=r * S, depth=h * S, vertices=48); o = bpy.context.object; o.name = name
    o.data.materials.append(mat(name, col)); return o
PR, PH = 38.1, 25.4
p1 = cyl("Шайба_1", PR, PH, (0.02, 0.02, 0.025, 1)); stack = [cyl(f"Шайба_{i}", PR, PH - 0.4, (0.12, 0.12, 0.14, 0.85)) for i in range(2, 7)]
MX, MY = TP["MAG_C"]; MR = TP["MAG_R"]; MAG = TP["ANG"]["magazine"]
for k in range(4):
    a = math.radians(MAG + 45 + 90 * k); o = cyl(f"Пруток_{k}", 4, 400, (0.6, 0.62, 0.66, 0.45))
    o.location = ((MX + 43.5 * math.cos(a)) * S, (MY + 43.5 * math.sin(a)) * S, 225 * S)
def arc(name, r0, r1, a0, a1, z0, z1, col, n=96):
    if a1 < a0: a1 += 360
    vs, fs = [], []
    for i in range(n + 1):
        t = math.radians(a0 + (a1 - a0) * i / n)
        for rr in (r0, r1):
            for zz in (z0, z1): vs.append((rr * math.cos(t) * S, rr * math.sin(t) * S, zz * S))
    for i in range(n):
        b0 = 4 * i; q = b0 + 4; fs += [(b0, b0 + 2, q + 2, q), (b0 + 1, q + 1, q + 3, b0 + 3), (b0, q, q + 1, b0 + 1), (b0 + 2, b0 + 3, q + 3, q + 2)]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    o.data.materials.append(mat(name, col)); return o
WR = TP["WALL"][0]; WA0, WA1 = TP["WALL_A"]
wall_hl = arc("Подсветка_стенки", WR - 1.5, WR + 0.2, WA0, WA1, 0.5, 16.5, (1, 0.1, 0.1, 1))
bpy.ops.mesh.primitive_cube_add(size=1); claw_hl = bpy.context.object; claw_hl.name = "Подсветка_когтя"
claw_hl.scale = (78 * S, 1.2 * S, 15 * S); claw_hl.location = (99 * S, 0.6 * S, 9.5 * S); claw_hl.parent = rotor
claw_hl.data.materials.append(mat("коготь", (1, 0.85, 0, 1)))
bs_hl = arc("Подсветка_стопора", 30.5, 31.5, 0, 359, 250, 267, (0.1, 1, 0.3, 1))      # кольцо вокруг корпуса стопора: «держит»
endm = cyl("Метка_конец_стенки", 3, 30, (1, 0.45, 0, 1)); e = math.radians(WA1); endm.location = ((WR + 3) * math.cos(e) * S, (WR + 3) * math.sin(e) * S, 15 * S)
bpy.ops.mesh.primitive_cylinder_add(radius=0.03, depth=0.8, location=(0.4, 0, 0), rotation=(0, math.pi / 2, 0)); sh_ = bpy.context.object
bpy.ops.mesh.primitive_cone_add(radius1=0.09, depth=0.2, location=(0.9, 0, 0), rotation=(0, math.pi / 2, 0)); hd = bpy.context.object
bpy.ops.object.select_all(action="DESELECT"); sh_.select_set(True); hd.select_set(True); bpy.context.view_layer.objects.active = sh_; bpy.ops.object.join()
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
arrow = sh_; arrow.name = "Стрелка_скорости"; arrow.data.materials.append(mat("стрелка", (0.1, 0.75, 0.2, 1)))
trail = [cyl(f"След_{i}", 2.2, 1.0, (0.9, 0.1, 0.5, 1)) for i in range(100)]

pucks = [p1] + stack                                   # шайба № k = pucks[k-1]; магазин — 6 шт.

# ---------- сценарий: цикл 0 медленно (с пояснениями), циклы 1–3 в реальном времени ----------
OFF = math.degrees(math.asin(PR / MR)); Z0 = PH / 2 + 0.3
def slot_pos(claw, s=None):
    if s is None: s = math.sqrt(MR ** 2 - PR ** 2)
    c, p = math.radians(claw), math.radians(claw + 90)
    return (s * math.cos(c) + PR * math.cos(p), s * math.sin(c) + PR * math.sin(p))
FIRE = TP["ANG"]["fire_start"]; STOP = info["claw_stop"]; REST = STOP - 360
LAG0 = (STOP - FIRE) - 72.0 * info["t_end"]
rows_t = rows; r0s = math.sqrt(MR ** 2 - PR ** 2)
def row_at(t): return rows_t[min(int(t / 5e-4), len(rows_t) - 1)]
def p_fire(t):
    tt, psi, w, r, rd, rel = row_at(min(t, rows_t[-1][0])); claw = FIRE - 3 + math.degrees(psi)
    if t < info["t_rel"]:
        s = r0s + (r - 0.1034) * 1000; x, y = slot_pos(claw, s); c = math.radians(claw); vt, vr = w * r, rd
        return claw, (x, y), (vt * -math.sin(c) + vr * math.cos(c), vt * math.cos(c) + vr * math.sin(c)), False, w
    cr = FIRE - 3 + math.degrees(info["psi_rel"]); c = math.radians(cr); xr, yr = slot_pos(cr, r0s + (0.138 - 0.1034) * 1000)
    vx = info["vt"] * -math.sin(c) + info["vr"] * math.cos(c); vy = info["vt"] * math.cos(c) + info["vr"] * math.sin(c)
    d_ = t - info["t_rel"]; return claw, (xr + vx * d_ * 1000, yr + vy * d_ * 1000), (vx, vy), True, w
DROP = MAG - OFF; SLOWMO = 40.0; NREAL = 3
RAW = []
def add(seg, c, n, **kw):
    for i in range(n): RAW.append(dict(seg=seg, c=c, i=i, n=n, **{k: (v(i, n) if callable(v) else v) for k, v in kw.items()}))
for c in range(NREAL + 1):
    slow = c == 0; pre = "" if slow else "r"
    if slow: add("intro", c, 48, cl=REST, lag=LAG0)
    else: add("rhead", c, 18 if c == 1 else 6, cl=REST, lag=LAG0)
    nc = int(round(LAG0 / 72.0 / (2.0 if slow else 1.0) * FPS))
    add(pre + "catch", c, nc, cl=REST, lag=lambda i, n: LAG0 * (1 - (i + 1) / n))
    nk = int(round((FIRE - REST) / 72.0 / (0.5 if slow else 1.0) * FPS))
    add(pre + "cock", c, nk, cl=lambda i, n: REST + (FIRE - REST) * i / n, lag=0.0)
    if slow: add("dead", c, 30, cl=FIRE, lag=0.0)
    nf = int(round(info["t_end"] * SLOWMO * FPS)) if slow else int(math.ceil(info["t_end"] * FPS))
    add(pre + "fire", c, nf + 1, t=lambda i, n: info["t_end"] * i / (n - 1))
    if slow: add("end", c, 54, t=info["t_end"])
add("final", NREAL, 60, t=info["t_end"])

state = []; trail_pts = []; dropped = False; drop_f = {}; cur = -1
for fi, st in enumerate(RAW):
    c = st["c"]; seg = st["seg"]; s = dict(seg=seg, f=fi, cyc=c, mov=c, real=c > 0)
    if c != cur: cur = c; dropped = False; trail_pts = []
    rot0 = 360.0 * c
    if "cl" in st:
        cl = st["cl"]; s.update(claw=cl + rot0, lag=st["lag"], bs=seg in ("intro", "catch", "rhead", "rcatch"))
        if seg in ("cock", "rcock") and cl >= DROP and not dropped: dropped = True; drop_f[c] = fi
        if not dropped: s["pm"] = (MX, MY, 22 + Z0); s["stack0"] = 22 + PH
        else:
            k = fi - drop_f[c]; fall = min(1.0, k / 3); x, y = slot_pos(cl); sep = (cl + OFF - MAG) % 360
            s["pm"] = (x if k > 0 else MX, y if k > 0 else MY, 22 * (1 - fall) + Z0)
            s["stack0"] = (22 * (1 - fall) + PH) if sep < 43 else 22.0
            s["wall"] = True; s["claw_hl"] = k > 2
            cc = math.radians(cl + OFF); v = math.radians(72) * MR / 1000; s["vel"] = (-v * math.sin(cc), v * math.cos(cc))
        s["dropped"] = dropped
        s["scale"] = {"catch": "ускорено ×2", "cock": "медленнее ×2"}.get(seg, "реальное время" if c > 0 else "")
    else:
        t = st["t"]; cl, (x, y), (vx, vy), rel, w = p_fire(t)
        s.update(claw=cl + rot0, lag=(cl - FIRE) - 72 * t, pm=(x, y, Z0), stack0=22.0, rel=rel, t_ms=round(t * 1000, 1), w=w, rpm=round(w * 30 / math.pi),
                 dropped=True)
        s["vel"] = (vx, vy) if (not rel or y > -330) else None
        s["wall"] = (cl - FIRE) < 100; s["claw_hl"] = not rel; s["bs"] = seg in ("end", "final") or (rel and w < 0.5)
        s["brake"] = rel and cl > 242
        s["scale"] = f"ЗАМЕДЛЕНИЕ ×{SLOWMO:.0f}" if seg == "fire" else ("" if seg in ("end", "final") else "реальное время")
        s["kmh"] = round(info["v"] * 3.6 if rel else math.hypot(vx, vy) * 3.6, 1)
        if seg == "fire" and fi % 2 == 0 and y > -400: trail_pts.append((x, y))
        if seg == "rfire":                               # реальное время: 1 кадр = 42 мс, след рисуем по промежуточным точкам
            for q in range(1, 9):
                tq = max(0.0, t - (1.0 / FPS) * (1 - q / 8)); _, (xq, yq), _, _, _ = p_fire(tq)
                if yq > -400: trail_pts.append((xq, yq))
        if y < -420 or seg in ("final",) and c == NREAL and st["i"] > 6: s["pm_hide"] = True
    s["trail"] = list(trail_pts[-100:]); state.append(s)
kk, F0_, L0_, D_, rc_ = 2.645, 42.258, 190.5, CP["D_eff"], CP["PIN_R"][1]
def Mspring(claw):
    th = math.radians(claw - 242.0); L = math.sqrt(D_**2 + rc_**2 - 2*D_*rc_*math.cos(th)); return (F0_ + kk*(L - L0_)) * D_ * rc_ * math.sin(th) / L / 1000
for s in state:
    g = s["seg"].lstrip("r") if s["seg"] not in ("rhead",) else "intro"; s["rpm_spr"] = 12.0; cl = s["claw"] % 360
    if g == "intro": s["rpm_rot"], s["M_gb"] = 0.0, 0.0
    elif g == "catch": s["rpm_rot"], s["M_gb"] = 0.0, 0.05
    elif g == "cock": s["rpm_rot"], s["M_gb"] = 12.0, max(0.0, Mspring(cl if cl > 200 else cl + 360)) / 2.5 / 0.95
    elif g == "dead": s["rpm_rot"], s["M_gb"] = 12.0, 0.0
    else: s["rpm_rot"], s["M_gb"] = abs(s.get("rpm", 0)), 0.05
    s["gap"] = round(max(0.0, s["lag"]), 1)
print("кадров", len(state), "падения", drop_f, flush=True)

# ---------- камера: точки (кадр, план), между ними плавный переход ----------
PRE = {"A": ((-0.42, 0.40, 0.66), (-0.08, -0.02, 0.21)),       # общий сзади слева: привод, цепь, пружина, магазин
       "B": ((-0.55, 0.12, 0.55), (-0.08, -0.02, 0.20)),       # привод крупно
       "C": ((0.42, -0.62, 0.62), (-0.04, -0.03, 0.14)),       # спереди справа: магазин, коготь, стенка, канал
       "D": ((0.10, -0.55, 0.85), (-0.04, -0.06, 0.06))}       # сверху спереди: весь путь шайбы до выхода
def first(seg, c=None): return next(s["f"] for s in state if s["seg"] == seg and (c is None or s["cyc"] == c))
f_drop0 = drop_f[0]
KEYS = [(0, "A"), (30, "A"), (46, "B"), (first("cock") + 4, "B"), (f_drop0 - 8, "C"), (first("end") + 6, "C"), (first("end") + 40, "D"),
        (first("final") + 10, "D"), (len(state) - 1, "D")]
def smooth(u): return u * u * (3 - 2 * u)
def cam_at(f):
    for (fa, pa), (fb, pb) in zip(KEYS, KEYS[1:]):
        if fa <= f <= fb:
            u = 0.0 if fb == fa else smooth((f - fa) / (fb - fa)); A_, B_ = PRE[pa], PRE[pb]
            loc = Vector(A_[0]).lerp(Vector(B_[0]), u); tgt = Vector(A_[1]).lerp(Vector(B_[1]), u)
            return loc, tgt, (pa if u < 0.5 else pb), (pa != pb and 0.0 < u < 1.0)
    return Vector(PRE["A"][0]), Vector(PRE["A"][1]), "A", False
for s in state: _, _, s["cam"], s["cam_moving"] = cam_at(s["f"])

cd = bpy.data.cameras.new("work"); cam = bpy.data.objects.new("work", cd); sc.collection.objects.link(cam); cd.clip_end = 10; cd.lens = 30
sc.camera = cam
sc.render.engine = "BLENDER_WORKBENCH"; sh = sc.display.shading
sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_cavity = True; sh.show_object_outline = True
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
sc.world = bpy.data.worlds.new("w"); sc.world.color = (1, 1, 1)
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = len(state)
PIN = CP["PIN_R"][1]; ZS = CP["SPRING_Z"] * S
prev_eul = [None]
def apply(s):
    loc, tgt, _, _ = cam_at(s["f"]); cam.location = loc
    q = (tgt - loc).to_track_quat("-Z", "Y"); cam.rotation_euler = q.to_euler("XYZ", prev_eul[0]) if prev_eul[0] else q.to_euler("XYZ"); prev_eul[0] = cam.rotation_euler.copy()
    rotor.rotation_euler = (0, 0, math.radians(s["claw"]))
    a_sp = s["claw"] + CP["PIN_OFFSET"] - s["lag"]; spr_g.rotation_euler = (0, 0, math.radians(a_sp))
    drv_g.rotation_euler = (0, 0, math.radians(a_sp * 91.15 / 36.80))
    s0 = math.radians(a_sp) * 91.15 / 2; idl_g.rotation_euler = (0, 0, -s0 / (45.81 / 2))
    zc = DP["CHAIN_Z"] * S
    for i, (r_, pl) in enumerate(links):
        (x_, y_), th = path_at(CPTS, CCUM, s0 + i * PITCH); r_.location = (x_ * S, y_ * S, zc)
        (x2, y2), th2 = path_at(CPTS, CCUM, s0 + (i + 0.5) * PITCH); pl.location = (x2 * S, y2 * S, zc); pl.rotation_euler = (0, 0, th2)
    pa = math.radians(s["claw"] + CP["PIN_OFFSET"]); pin = Vector((PIN * math.cos(pa) * S, PIN * math.sin(pa) * S, ZS))
    d = EYE - pin; L = d.length; u = d.normalized(); rot = math.atan2(u.y, u.x)
    coil.location = pin + u * HOOK * S; coil.rotation_euler = (0, 0, rot); coil.scale = ((L - 2 * HOOK * S), 1, 1)
    hooks[0].location = pin + u * 0.017; hooks[0].rotation_euler = (0, 0, rot)
    hooks[1].location = EYE - u * 0.017; hooks[1].rotation_euler = (0, 0, rot)
    m = s["mov"]; x, y, z = s["pm"]
    for j, o in enumerate(pucks):
        if j < m: o.location = (0, -0.9, Z0 * S); o.hide_render = True                    # уже вылетели
        elif j == m: o.location = (x * S, y * S, z * S); o.hide_render = bool(s.get("pm_hide"))
        else: o.hide_render = False; o.location = (MX * S, MY * S, (s["stack0"] + (j - m - 1) * PH + PH / 2) * S)
    wall_hl.hide_render = not s.get("wall", False); claw_hl.hide_render = not s.get("claw_hl", False); bs_hl.hide_render = not s.get("bs", False)
    v = s.get("vel")
    if v and math.hypot(*v) > 0.05 and not s.get("pm_hide"):
        Lr = 0.012 + 0.006 * math.hypot(*v); arrow.hide_render = False
        arrow.location = (x * S, y * S, (PH + 3) * S); arrow.rotation_euler = (0, 0, math.atan2(v[1], v[0])); arrow.scale = (Lr, Lr * 0.9, Lr * 0.9)
    else: arrow.hide_render = True
    tp = s["trail"]
    for j, o in enumerate(trail):
        if j < len(tp): o.hide_render = False; o.location = (tp[j][0] * S, tp[j][1] * S, (PH + 1) * S)
        else: o.hide_render = True
    return L / S
# ключи для .blend: всё, что двигается, на каждом кадре; видимость — только при смене
MOVERS = [cam, rotor, spr_g, drv_g, idl_g, coil, hooks[0], hooks[1], arrow] + [o for pr in links for o in pr] + pucks + trail
VIS = [wall_hl, claw_hl, bs_hl, arrow] + pucks + trail
last_vis = {}
def keyall(f):
    for o in MOVERS:
        o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
    for o in (coil, arrow): o.keyframe_insert("scale", frame=f)
    for o in VIS:
        hv = o.hide_render
        if last_vis.get(o.name) != hv:
            o.hide_viewport = hv; o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f); last_vis[o.name] = hv
LBL = {"mag": (MX, MY, 300), "wall_end": ((WR + 3) * math.cos(e), (WR + 3) * math.sin(e), 30), "channel": (-97, -205, 32),
       "bs": (0, 31, 262), "dogs": None, "spring": None, "puck": None,
       "motor": (DP["DRV"][0], 90, 125), "coupling": (DP["DRV"][0], -27, (DP["CPL"][0] + DP["CPL"][1]) / 2),
       "chain": (-80, 33, DP["CHAIN_Z"]), "idler": (DP["IDLER"][0], DP["IDLER"][1] - 20, DP["CHAIN_Z"]), "s12": (DP["DRV"][0] - 15, 15, 300)}
od = os.path.join(OUT, "work"); os.makedirs(od, exist_ok=True)
if PREVIEW:
    want = {5, 40, first("catch") + 10, f_drop0 - 4, f_drop0 + 6, first("dead") + 10, first("fire") + 40, first("fire") + 120, first("end") + 30,
            drop_f[1] + 4, first("rfire", 2) + 2, len(state) - 20}
else: want = None
for s in state:
    Lsp = apply(s); bpy.context.view_layer.update(); s["L_spring"] = round(Lsp, 1); keyall(s["f"] + 1)
    if want is not None and s["f"] not in want: continue
    pts = {}
    for k_, p in LBL.items():
        if k_ == "dogs":
            a = math.radians(s["claw"] + CP["PIN_OFFSET"] + CP["SD_ANG"]); p = (36 * math.cos(a), 36 * math.sin(a), 300)
        if k_ == "spring":
            pa = math.radians(s["claw"] + CP["PIN_OFFSET"]); px, py = PIN * math.cos(pa), PIN * math.sin(pa)
            p = ((px + CP["EYE"][0]) / 2, (py + CP["EYE"][1]) / 2, CP["SPRING_Z"])
        if k_ == "puck": p = s["pm"]
        v = world_to_camera_view(sc, cam, Vector((p[0] * S, p[1] * S, p[2] * S)))
        if 0.0 < v.x < 1.0 and 0.0 < v.y < 1.0 and v.z > 0: pts[k_] = (round(v.x * 1280), round((1 - v.y) * 720))
    s["px"] = pts
    sc.frame_set(s["f"] + 1); sc.render.filepath = os.path.join(od, f"{s['f']:04d}.png"); bpy.ops.render.render(write_still=True)
    if s["f"] % 50 == 0: print("кадр", s["f"], "/", len(state), flush=True)
for o in MOVERS + VIS:
    ad = o.animation_data
    if ad and ad.action:
        for fc in getattr(ad.action, "fcurves", []):
            for kp in fc.keyframe_points: kp.interpolation = "CONSTANT" if fc.data_path.startswith("hide") else "LINEAR"
out_s = [s for s in state if (want is None or s["f"] in want)]
json.dump(dict(fps=FPS, state=out_s, info=info, drop_f=drop_f, n=len(state)), open(os.path.join(OUT, "frames.json"), "w", encoding="utf-8"), ensure_ascii=False)
sc.frame_set(1)
sys.path.insert(0, C); import blender_tidy; blender_tidy.tidy("work")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D, "blender", "Работа_V5.blend"), compress=True)
print("DONE", len(out_s), flush=True)
