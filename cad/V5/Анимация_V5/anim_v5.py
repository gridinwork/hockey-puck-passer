# Ролик V5 «путь шайбы + кривошип + стопор»: сцена собирается из STL узлов Диск/Трек/Кривошип.
# blender -b --factory-startup --python anim_v5.py -- <out_dir> [cams=over,top,crank] [шаг]
# Кадры: <out>/<камера>/####.png + frames.json; сцена: blender/Сборка_V5.blend (поза «мёртвая точка»)
import bpy, os, sys, math, json
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
A = sys.argv[sys.argv.index("--") + 1:]; OUT = A[0]
CAMS = (A[1].split(",") if len(A) > 1 else ["over", "top", "crank"]); STEP = int(A[2]) if len(A) > 2 else 1
D = os.path.dirname(os.path.abspath(__file__)); C = os.path.dirname(D)
TP = json.load(open(os.path.join(C, "Трек", "track_params.json"), encoding="utf-8"))
CP = json.load(open(os.path.join(C, "Кривошип", "crank_params.json"), encoding="utf-8"))
TR = json.load(open(os.path.join(C, "Трек", "traj_r38.json"), encoding="utf-8")); rows, info = TR["rows"], TR["info"]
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
deck = imp(os.path.join(MK, "vis_настил.stl"), "Настил", (0.6, 0.62, 0.66, 0.22))
for f in sorted(os.listdir(MT)): imp(os.path.join(MT, f), f[:-4], (0.55, 0.75, 0.95, 1))
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.0075, -0.006)); b = bpy.context.object; b.name = "Основание"
b.scale = (0.45, 0.445, 0.004); b.data.materials.append(mat("основание", (0.45, 0.46, 0.48, 1)))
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

# ---------- сценарий ----------
OFF = math.degrees(math.asin(PR / MR)); Z0 = PH / 2 + 0.3
def slot_pos(claw, s=None):
    if s is None: s = math.sqrt(MR ** 2 - PR ** 2)
    c, p = math.radians(claw), math.radians(claw + 90)
    return (s * math.cos(c) + PR * math.cos(p), s * math.sin(c) + PR * math.sin(p))
FIRE = TP["ANG"]["fire_start"]; STOP = info["claw_stop"]; REST = STOP - 360       # покой после прошлого выстрела
LAG0 = (STOP - FIRE) - 72.0 * info["t_end"]   # отставание звёздочки после выстрела: ротор ушёл на ~264°, звёздочка — на ~11°
F = []
def add(n, **st):
    for i in range(n): F.append(dict(st, i=i, n=n))
add(36, seg="intro", claw=REST, lag=LAG0)
n_catch = int(round(LAG0 / 72.0 / 2.0 * FPS))                     # догон: показ ×2
for i in range(n_catch): F.append(dict(seg="catch", claw=REST, lag=LAG0 * (1 - (i + 1) / n_catch), i=i, n=n_catch))
n_cock = int(round((FIRE - REST) / 72.0 / 0.5 * FPS))              # взвод: показ ×0,5
for i in range(n_cock): F.append(dict(seg="cock", claw=REST + (FIRE - REST) * i / n_cock, lag=0.0, i=i, n=n_cock))
add(24, seg="dead", claw=FIRE, lag=0.0)
SLOWMO = 40.0; n_fire = int(round(info["t_end"] * SLOWMO * FPS))
for i in range(n_fire + 1): F.append(dict(seg="fire", t=info["t_end"] * i / n_fire, i=i, n=n_fire))
add(60, seg="end", t=info["t_end"])
rel_row = next(r for r in rows if r[5] == 1); r0s = math.sqrt(MR ** 2 - PR ** 2)
def row_at(t): return rows[min(int(t / 5e-4), len(rows) - 1)]
def p_fire(t):
    tt, psi, w, r, rd, rel = row_at(min(t, rows[-1][0])); claw = FIRE - 3 + math.degrees(psi)
    if t < info["t_rel"]:
        s = r0s + (r - 0.1034) * 1000; x, y = slot_pos(claw, s); c = math.radians(claw); vt, vr = w * r, rd
        return claw, (x, y), (vt * -math.sin(c) + vr * math.cos(c), vt * math.cos(c) + vr * math.sin(c)), False, w
    cr = FIRE - 3 + math.degrees(info["psi_rel"]); c = math.radians(cr); xr, yr = slot_pos(cr, r0s + (0.138 - 0.1034) * 1000)
    vx = info["vt"] * -math.sin(c) + info["vr"] * math.cos(c); vy = info["vt"] * math.cos(c) + info["vr"] * math.sin(c)
    d_ = t - info["t_rel"]; return claw, (xr + vx * d_ * 1000, yr + vy * d_ * 1000), (vx, vy), True, w
DROP = MAG - OFF
state = []; trail_pts = []; dropped = False; drop_f = None
for fi, st in enumerate(F):
    s = dict(seg=st["seg"], f=fi)
    if st["seg"] != "fire" and st["seg"] != "end":
        claw = st["claw"]; s.update(claw=claw, lag=st["lag"], bs=st["seg"] in ("intro", "catch"))
        if st["seg"] == "cock" and claw >= DROP and not dropped: dropped, drop_f = True, fi
        if not dropped: s["p1"] = (MX, MY, 22 + Z0); s["stack0"] = 22 + PH
        else:
            k = fi - drop_f; fall = min(1.0, k / 3); x, y = slot_pos(claw); sep = (claw + OFF - MAG) % 360
            s["p1"] = (x if k > 0 else MX, y if k > 0 else MY, 22 * (1 - fall) + Z0)
            s["stack0"] = (22 * (1 - fall) + PH) if sep < 43 else 22.0
            s["wall"] = True; s["claw_hl"] = k > 2
            c = math.radians(claw + OFF); v = math.radians(72) * MR / 1000; s["vel"] = (-v * math.sin(c), v * math.cos(c))
        s["scale"] = {"catch": "ускорено ×2", "cock": "реальное время ×0,5"}.get(st["seg"], "")
    else:
        t = st["t"]; claw, (x, y), (vx, vy), rel, w = p_fire(t)
        s.update(claw=claw, lag=(claw - FIRE) - 72 * t, p1=(x, y, Z0), stack0=22.0, vel=(vx, vy) if (rel and y > -330) or not rel else None,
                 rel=rel, t_ms=round(t * 1000, 1), w=w, rpm=round(w * 30 / math.pi))
        s["wall"] = (claw - FIRE) < 100; s["claw_hl"] = not rel; s["bs"] = st["seg"] == "end" or (rel and w < 0.5)
        s["brake"] = rel and claw > 242
        s["scale"] = f"ЗАМЕДЛЕНИЕ ×{SLOWMO:.0f}" if st["seg"] == "fire" else ""
        s["kmh"] = round(info["v"] * 3.6 if rel else math.hypot(vx, vy) * 3.6, 1)
        if st["seg"] == "fire" and fi % 2 == 0 and y > -400: trail_pts.append((x, y))
    s["trail"] = list(trail_pts); state.append(s)
print("кадров", len(state), "падение", drop_f, "догон кадров", n_catch, flush=True)

# ---------- камеры ----------
def make_cam(kind):
    cd = bpy.data.cameras.new(kind); cam = bpy.data.objects.new(kind, cd); sc.collection.objects.link(cam); cd.clip_end = 10
    if kind == "top":
        cd.type = "ORTHO"; cd.ortho_scale = 0.80; cam.location = (-0.02, -0.03, 1.5); cam.rotation_euler = (0, 0, 0)
    elif kind == "over":
        cd.lens = 28; cam.location = (0.42, -0.62, 0.62); tgt = Vector((-0.04, -0.03, 0.14))
        cam.rotation_euler = (tgt - Vector(cam.location)).to_track_quat("-Z", "Y").to_euler()
    else:
        cd.lens = 35; cam.location = (0.24, -0.30, 0.50); tgt = Vector((-0.03, -0.02, 0.30))
        cam.rotation_euler = (tgt - Vector(cam.location)).to_track_quat("-Z", "Y").to_euler()
    return cam
sc.render.engine = "BLENDER_WORKBENCH"; sh = sc.display.shading
sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_cavity = True; sh.show_object_outline = True
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
sc.world = bpy.data.worlds.new("w"); sc.world.color = (1, 1, 1)
PIN = CP["PIN_R"][1]; ZS = CP["SPRING_Z"] * S
def apply(s, kind):
    rotor.rotation_euler = (0, 0, math.radians(s["claw"]))
    spr_g.rotation_euler = (0, 0, math.radians(s["claw"] + CP["PIN_OFFSET"] - s["lag"]))
    pa = math.radians(s["claw"] + CP["PIN_OFFSET"]); pin = Vector((PIN * math.cos(pa) * S, PIN * math.sin(pa) * S, ZS))
    d = EYE - pin; L = d.length; u = d.normalized(); rot = math.atan2(u.y, u.x)
    coil.location = pin + u * HOOK * S; coil.rotation_euler = (0, 0, rot); coil.scale = ((L - 2 * HOOK * S), 1, 1)
    hooks[0].location = pin + u * 0.017; hooks[0].rotation_euler = (0, 0, rot)
    hooks[1].location = EYE - u * 0.017; hooks[1].rotation_euler = (0, 0, rot)
    x, y, z = s["p1"]; p1.location = (x * S, y * S, z * S)
    for j, o in enumerate(stack): o.location = (MX * S, MY * S, (s["stack0"] + j * PH + PH / 2) * S)
    wall_hl.hide_render = not s.get("wall", False); claw_hl.hide_render = not s.get("claw_hl", False); bs_hl.hide_render = not s.get("bs", False)
    deck.hide_render = kind == "top"
    v = s.get("vel")
    if v and math.hypot(*v) > 0.05:
        Lr = 0.012 + 0.006 * math.hypot(*v); arrow.hide_render = False
        arrow.location = (x * S, y * S, (PH + 3) * S); arrow.rotation_euler = (0, 0, math.atan2(v[1], v[0])); arrow.scale = (Lr, Lr * 0.9, Lr * 0.9)
    else: arrow.hide_render = True
    tp = s["trail"][-len(trail):]
    for j, o in enumerate(trail):
        if j < len(tp): o.hide_render = False; o.location = (tp[j][0] * S, tp[j][1] * S, (PH + 1) * S)
        else: o.hide_render = True
    return L / S
LBL = {"mag": (MX, MY, 300), "wall_end": ((WR + 3) * math.cos(e), (WR + 3) * math.sin(e), 30), "channel": (-97, -205, 32),
       "eye": tuple(v / S for v in EYE), "bs": (0, 31, 262), "dogs": None, "spring": None}
for kind in CAMS:
    cam = make_cam(kind); sc.camera = cam; od = os.path.join(OUT, kind); os.makedirs(od, exist_ok=True)
    for s in state[::STEP]:
        Lsp = apply(s, kind); bpy.context.view_layer.update(); s["L_spring"] = round(Lsp, 1)
        pts = {}
        for k_, p in LBL.items():
            if k_ == "dogs":
                a = math.radians(s["claw"] + CP["PIN_OFFSET"] + CP["SD_ANG"]); p = (36 * math.cos(a), 36 * math.sin(a), 300)
            if k_ == "spring":
                pa = math.radians(s["claw"] + CP["PIN_OFFSET"]); px, py = PIN * math.cos(pa), PIN * math.sin(pa)
                p = ((px + CP["EYE"][0]) / 2, (py + CP["EYE"][1]) / 2, CP["SPRING_Z"])
            v = world_to_camera_view(sc, cam, Vector((p[0] * S, p[1] * S, p[2] * S))); pts[k_] = (round(v.x * 1280), round((1 - v.y) * 720))
        s.setdefault("px", {})[kind] = pts
        sc.render.filepath = os.path.join(od, f"{s['f']:04d}.png"); bpy.ops.render.render(write_still=True)
        if s["f"] % 25 == 0: print(kind, "кадр", s["f"], "/", len(state), flush=True)
json.dump(dict(fps=FPS, state=state[::STEP], info=info, drop_f=drop_f), open(os.path.join(OUT, "frames.json"), "w", encoding="utf-8"), ensure_ascii=False)
# сцена для просмотра: поза «мёртвая точка»
dead = next(s for s in state if s["seg"] == "dead"); apply(dead, "over"); deck.hide_render = False
os.makedirs(os.path.join(D, "blender"), exist_ok=True)
import sys as _s; import os as _o; _s.path.insert(0, _o.path.dirname(_o.path.dirname(_o.path.abspath(__file__)))); import blender_tidy; blender_tidy.tidy('over')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D, "blender", "Сборка_V5.blend"), compress=True)
print("DONE", flush=True)
