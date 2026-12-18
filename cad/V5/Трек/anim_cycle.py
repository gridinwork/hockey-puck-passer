# Ролик «путь шайбы»: захват из магазина -> взвод -> выстрел (замедление ×40) -> сход в канал -> упор.
# blender -b blender/Трек_и_диск_v1.blend --python anim_cycle.py -- <out_dir> [top|persp|both] [шаг_кадров]
# Кадры: <out>/<камера>/####.png + <out>/frames.json (состояние и экранные точки для подписей; подписи рисует anim_overlay.py)
import bpy, os, sys, math, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
a = sys.argv[sys.argv.index("--") + 1:]; OUT = a[0]; CAMS = ["top", "persp"] if (len(a) < 2 or a[1] == "both") else [a[1]]
STEP = int(a[2]) if len(a) > 2 else 1
D = os.path.dirname(os.path.abspath(bpy.data.filepath)); D = os.path.dirname(D)
TP = json.load(open(os.path.join(D, "track_params.json"), encoding="utf-8"))
TR = json.load(open(os.path.join(D, "traj_r40.json"), encoding="utf-8")); rows, info = TR["rows"], TR["info"]
sc = bpy.context.scene; S = 0.001; FPS = 24
OB = {o.name: o for o in sc.objects}
rotor = OB["Ротор"]; OB["Стопка"].hide_render = True; OB["Шайба"].hide_render = True

def mat(n, c):
    m = bpy.data.materials.new(n); m.diffuse_color = c; return m
for o in rotor.children:
    if o.name.startswith("vis_диск"): o.data.materials[0].diffuse_color = (0.95, 0.5, 0.1, 0.5)   # полупрозрачный: видно сталь когтя
def cyl(name, r, h, col):
    bpy.ops.mesh.primitive_cylinder_add(radius=r * S, depth=h * S, vertices=48); o = bpy.context.object; o.name = name
    o.data.materials.append(mat(name, col)); return o
PR, PH = 38.1, 25.4
p1 = cyl("Шайба_1", PR, PH, (0.02, 0.02, 0.025, 1))
stack = [cyl(f"Шайба_{i}", PR, PH - 0.4, (0.12, 0.12, 0.14, 0.85)) for i in range(2, 6)]
MX, MY = TP["MAG_C"]; MR = TP["MAG_R"]; MAG = TP["ANG"]["magazine"]
for k in range(4):   # прутки магазина (эскиз: 4 прутка Ø8 под 45° к радиусу)
    ang = math.radians(MAG + 45 + 90 * k); rr = 41.5
    o = cyl(f"Пруток_{k}", 4, 190, (0.6, 0.62, 0.66, 0.5)); o.location = ((MX + rr * math.cos(ang)) * S, (MY + rr * math.sin(ang)) * S, (30 + 95) * S)
# подсветка: стенка (красная дуга), коготь (жёлтая полоса на роторе), конец стенки (метка)
def arc(name, r0, r1, a0, a1, z0, z1, col, n=96):
    if a1 < a0: a1 += 360
    vs, fs = [], []
    for i in range(n + 1):
        t = math.radians(a0 + (a1 - a0) * i / n)
        for rr in (r0, r1):
            for zz in (z0, z1): vs.append((rr * math.cos(t) * S, rr * math.sin(t) * S, zz * S))
    for i in range(n):
        b = 4 * i; q = b + 4
        fs += [(b, b + 2, q + 2, q), (b + 1, q + 1, q + 3, b + 3), (b, q, q + 1, b + 1), (b + 2, b + 3, q + 3, q + 2)]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    o.data.materials.append(mat(name, col)); return o
WR = TP["WALL"][0]; WA0, WA1 = TP["WALL_A"]
wall_hl = arc("Подсветка_стенки", WR - 1.5, WR + 0.2, WA0, WA1, 0.5, 16.5, (1, 0.1, 0.1, 1))
bpy.ops.mesh.primitive_cube_add(size=1); claw_hl = bpy.context.object; claw_hl.name = "Подсветка_когтя"
claw_hl.scale = (78 * S, 1.2 * S, 15 * S); claw_hl.location = (99 * S, 0.6 * S, 9.5 * S); claw_hl.parent = rotor
claw_hl.data.materials.append(mat("коготь", (1, 0.85, 0, 1)))
endm = cyl("Метка_конец_стенки", 3, 30, (1, 0.45, 0, 1)); e = math.radians(WA1); endm.location = ((WR + 3) * math.cos(e) * S, (WR + 3) * math.sin(e) * S, 15 * S)
# стрелка скорости (вдоль +X, длина 1 м до масштаба)
bpy.ops.mesh.primitive_cylinder_add(radius=0.03, depth=0.8, location=(0.4, 0, 0), rotation=(0, math.pi / 2, 0)); sh_ = bpy.context.object
bpy.ops.mesh.primitive_cone_add(radius1=0.09, depth=0.2, location=(0.9, 0, 0), rotation=(0, math.pi / 2, 0)); hd = bpy.context.object
bpy.ops.object.select_all(action="DESELECT"); sh_.select_set(True); hd.select_set(True); bpy.context.view_layer.objects.active = sh_; bpy.ops.object.join()
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
arrow = sh_; arrow.name = "Стрелка_скорости"; arrow.data.materials.append(mat("стрелка", (0.1, 0.75, 0.2, 1)))
trail = [cyl(f"След_{i}", 2.2, 1.0, (0.9, 0.1, 0.5, 1)) for i in range(90)]

# ---------- сценарий по кадрам ----------
OFF = math.degrees(math.asin(PR / MR)); Z0 = PH / 2 + 0.3
def slot_pos(claw, s=None):
    if s is None: s = math.sqrt(MR ** 2 - PR ** 2)
    c, p = math.radians(claw), math.radians(claw + 90)
    return (s * math.cos(c) + PR * math.cos(p), s * math.sin(c) + PR * math.sin(p))
F = []
def add(n, **st):
    for i in range(n): F.append(dict(st, i=i, n=n))
REST = 250.0; FIRE = TP["ANG"]["fire_start"]; DROP_CLAW = MAG - OFF
add(36, seg="intro", claw=REST)
w_real = 72.0; SLOW = 0.5                                      # 12 об/мин = 72°/с; показ ×0,5
n1 = int(round((FIRE + 360 - REST) / w_real / SLOW * FPS))
for i in range(n1):
    F.append(dict(seg="cock", claw=REST + (FIRE + 360 - REST) * i / n1, i=i, n=n1))
add(24, seg="dead", claw=FIRE + 360)
SLOWMO = 40.0; t_show = info["t_rel"] + 0.022; n3 = int(round(t_show * SLOWMO * FPS))
for i in range(n3): F.append(dict(seg="fire", t=t_show * i / n3, i=i, n=n3))
add(54, seg="end", t=t_show)

def row_at(t):
    lo = min(int(t / 5e-4), len(rows) - 1); return rows[lo]
rel_row = next(r for r in rows if r[5] == 1)
r0s = math.sqrt(MR ** 2 - PR ** 2)
def p_fire(t):
    """claw, (x,y) шайбы, скорость (vx,vy) м/с, отпущена ли"""
    tt, psi, w, r, rd, rel = row_at(min(t, rows[-1][0]))
    claw = FIRE - 3 + math.degrees(psi)
    if t < info["t_rel"]:
        s = r0s + (r - 0.1034) * 1000; x, y = slot_pos(claw, s)
        c = math.radians(claw); vt, vr = w * r, rd
        return claw, (x, y), (vt * -math.sin(c) + vr * math.cos(c), vt * math.cos(c) + vr * math.sin(c)), False, w
    cr = FIRE - 3 + math.degrees(info["psi_rel"]); c = math.radians(cr)
    xr, yr = slot_pos(cr, r0s + (0.138 - 0.1034) * 1000)
    vx = info["vt"] * -math.sin(c) + info["vr"] * math.cos(c); vy = info["vt"] * math.cos(c) + info["vr"] * math.sin(c)
    dtt = t - info["t_rel"]; return claw, (xr + vx * dtt * 1000, yr + vy * dtt * 1000), (vx, vy), True, w

state = []
trail_pts = []; dropped = False; drop_f = None
for fi, st in enumerate(F):
    s = dict(seg=st["seg"], f=fi)
    if st["seg"] in ("intro", "cock", "dead"):
        claw = st["claw"]; s["claw"] = claw
        cl = claw % 360
        if st["seg"] == "cock" and (dropped or (cl >= DROP_CLAW and claw < 360 + FIRE and claw - 360 < DROP_CLAW)):
            if not dropped: dropped, drop_f = True, fi
        if not dropped:
            s["p1"] = (MX, MY, 22 + Z0); s["stack0"] = 22 + PH
        else:
            k = fi - drop_f; fall = min(1.0, k / 3)
            x, y = slot_pos(claw); ang_sep = (claw + OFF - MAG) % 360
            s["p1"] = (x if k > 0 else MX, y if k > 0 else MY, 22 * (1 - fall) + Z0)
            s["stack0"] = (22 * (1 - fall) + PH) if ang_sep < 43 else 22.0
            s["wall"] = True; s["claw_hl"] = k > 2
            c = math.radians(claw); v = math.radians(w_real) * MR / 1000
            s["vel"] = (-v * math.sin(c + math.radians(OFF)), v * math.cos(c + math.radians(OFF)))
        s["scale"] = "реальное время ×0,5" if st["seg"] == "cock" else ""
    else:
        t = st["t"]; claw, (x, y), (vx, vy), rel, w = p_fire(t)
        s.update(claw=claw, p1=(x, y, Z0), stack0=22.0, vel=(vx, vy), rel=rel, t_ms=round(t * 1000, 1), w=w)
        psi = math.radians(claw - FIRE + 3)
        s["wall"] = psi < math.radians(100); s["claw_hl"] = not rel
        s["stop"] = claw >= 250 - 0.5
        s["scale"] = f"ЗАМЕДЛЕНИЕ ×{SLOWMO:.0f}" if st["seg"] == "fire" else ""
        s["kmh"] = round(math.hypot(vx, vy) * 3.6, 1)
        if st["seg"] == "fire" and fi % 2 == 0: trail_pts.append((x, y))
    s["trail"] = list(trail_pts)
    state.append(s)
print("кадров", len(state), "падение на кадре", drop_f, flush=True)

# ---------- камеры ----------
def make_cam(kind):
    cd = bpy.data.cameras.new(kind); cam = bpy.data.objects.new(kind, cd); sc.collection.objects.link(cam)
    if kind == "top":
        cd.type = "ORTHO"; cd.ortho_scale = 0.74; cam.location = (-0.01, -0.035, 1.2); cam.rotation_euler = (0, 0, 0)
    else:
        cd.lens = 30; cam.location = (-0.50, -0.30, 0.36)
        cam.rotation_euler = (Vector((-0.03, -0.06, 0.0)) - Vector(cam.location)).to_track_quat("-Z", "Y").to_euler()
    cd.clip_end = 10; return cam
sc.render.engine = "BLENDER_WORKBENCH"; sh = sc.display.shading
sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_cavity = True; sh.show_object_outline = True; sh.show_shadows = False
sc.render.resolution_x, sc.render.resolution_y = 1280, 720; sc.render.image_settings.file_format = "PNG"

def apply(s):
    rotor.rotation_euler = (0, 0, math.radians(s["claw"]))
    x, y, z = s["p1"]; p1.location = (x * S, y * S, z * S)
    b = s["stack0"]
    for j, o in enumerate(stack): o.location = (MX * S, MY * S, (b + j * PH + PH / 2) * S)
    wall_hl.hide_render = not s.get("wall", False); claw_hl.hide_render = not s.get("claw_hl", False)
    v = s.get("vel")
    if v and math.hypot(*v) > 0.05:
        L = 0.012 + 0.006 * math.hypot(*v); arrow.hide_render = False
        arrow.location = (x * S, y * S, (PH + 3) * S); arrow.rotation_euler = (0, 0, math.atan2(v[1], v[0])); arrow.scale = (L, L * 0.9, L * 0.9)
    else: arrow.hide_render = True
    tp = s["trail"][-len(trail):]
    for j, o in enumerate(trail):
        if j < len(tp): o.hide_render = False; o.location = (tp[j][0] * S, tp[j][1] * S, (PH + 1) * S)
        else: o.hide_render = True
LBL = {"puck": None, "wall_end": ((WR + 3) * math.cos(e), (WR + 3) * math.sin(e), 30), "mag": (MX, MY, 210),
       "channel": (-97, -205, 32), "claw_tip": None}
for kind in CAMS:
    cam = make_cam(kind); sc.camera = cam; od = os.path.join(OUT, kind); os.makedirs(od, exist_ok=True)
    for s in state[::STEP]:
        apply(s); bpy.context.view_layer.update()
        pts = {}
        for k_, p in LBL.items():
            if k_ == "puck": p = (s["p1"][0], s["p1"][1], PH + 2)
            if k_ == "claw_tip":
                c = math.radians(s["claw"]); p = (130 * math.cos(c), 130 * math.sin(c), 10)
            v = world_to_camera_view(sc, cam, Vector((p[0] * S, p[1] * S, p[2] * S)))
            pts[k_] = (round(v.x * 1280), round((1 - v.y) * 720))
        s.setdefault("px", {})[kind] = pts
        sc.render.filepath = os.path.join(od, f"{s['f']:04d}.png"); bpy.ops.render.render(write_still=True)
        if s["f"] % 20 == 0: print(kind, "кадр", s["f"], "/", len(state), flush=True)
json.dump(dict(fps=FPS, state=state[::STEP], info=info, drop_f=drop_f), open(os.path.join(OUT, "frames.json"), "w", encoding="utf-8"), ensure_ascii=False)
print("DONE", flush=True)
