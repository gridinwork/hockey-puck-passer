# Трек + диск: фазы цикла (вид сверху) и изометрия. blender -b --factory-startup --python render_track.py
import bpy, os, math, json
from mathutils import Vector
D = os.path.dirname(os.path.abspath(__file__)); DM = os.path.join(D, "..", "Диск", "blender", "meshes"); TM = os.path.join(D, "blender", "meshes")
R = os.path.join(D, "renders"); os.makedirs(R, exist_ok=True)
TP = json.load(open(os.path.join(D, "track_params.json"), encoding="utf-8"))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def mat(n, c):
    m = bpy.data.materials.new(n); m.diffuse_color = c; return m
def imp(path, name, col, parent=None):
    bpy.ops.wm.stl_import(filepath=path); o = bpy.context.selected_objects[0]; o.name = name; o.scale = (0.001,) * 3
    o.data.materials.append(mat(name, col)); o.parent = parent; return o
rotor = bpy.data.objects.new("Ротор", None); sc.collection.objects.link(rotor)
for n, c in (("vis_диск", (0.95, 0.48, 0.08, 1)), ("vis_крестовина", (0.25, 0.28, 0.36, 1)), ("vis_вал", (0.75, 0.75, 0.78, 1))):
    imp(os.path.join(DM, n + ".stl"), n, c, rotor)
for f in sorted(os.listdir(TM)):
    imp(os.path.join(TM, f), f[:-4], (0.55, 0.75, 0.95, 1))
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.0075, -0.006)); b = bpy.context.object; b.name = "Основание_сталь"
b.scale = (0.45, 0.445, 0.004); b.data.materials.append(mat("сталь", (0.45, 0.46, 0.48, 1)))
bpy.ops.mesh.primitive_cylinder_add(radius=0.0381, depth=0.0254, location=(0, 0, 0.0132)); puck = bpy.context.object; puck.name = "Шайба"
puck.data.materials.append(mat("шайба", (0.03, 0.03, 0.035, 1)))
mx, my = TP["MAG_C"]
bpy.ops.mesh.primitive_cylinder_add(radius=0.0381, depth=0.1, location=(mx / 1000, my / 1000, 0.025 + 0.05)); st = bpy.context.object; st.name = "Стопка"
st.data.materials.append(mat("стопка", (0.1, 0.1, 0.12, 1)))
sc.render.engine = "BLENDER_WORKBENCH"; sh = sc.display.shading
sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_cavity = True; sh.show_object_outline = True
sc.world = bpy.data.worlds.new("w"); sc.world.color = (1, 1, 1)
sc.render.resolution_x, sc.render.resolution_y = 1100, 1100
cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam; cd.type = "ORTHO"; cd.clip_end = 10
r_slot = TP["MAG_R"]; off = math.degrees(math.asin(38.1 / r_slot))
def set_phase(claw_deg, puck_r=None, show_puck=True):
    rotor.rotation_euler = (0, 0, math.radians(claw_deg))
    if puck_r is None:
        a = math.radians(claw_deg + off); puck.location = (r_slot * math.cos(a) / 1000, r_slot * math.sin(a) / 1000, 0.0132)
    else:   # шайба скользит по когтю: центр на линии когтя на радиусе puck_r, сдвиг 38,1 вперёд
        c, p = math.radians(claw_deg), math.radians(claw_deg + 90)
        puck.location = ((puck_r * math.cos(c) + 38.1 * math.cos(p)) / 1000, (puck_r * math.sin(c) + 38.1 * math.sin(p)) / 1000, 0.0132)
    puck.hide_render = not show_puck
def shot(name, d=(0, 0, 1), scale=0.48, ctr=(0, -0.01, 0)):
    dv = Vector(d).normalized(); cam.location = Vector(ctr) + dv * 1.5
    cam.rotation_euler = (0, 0, 0) if d == (0, 0, 1) else (-dv).to_track_quat("-Z", "Y").to_euler()
    cd.ortho_scale = scale; sc.render.filepath = os.path.join(R, name + ".png"); bpy.ops.render.render(write_still=True)
A = TP["ANG"]
set_phase(A["magazine"] - off); shot("ф1_шайба_упала_в_паз")
set_phase(A["fire_start"]); shot("ф2_начало_выстрела")
set_phase(A["wall_end_claw"]); shot("ф3_стенка_кончилась")
set_phase(A["release_claw"], puck_r=138); shot("ф4_сход_шайбы")
set_phase(A["fire_start"]); sc.render.resolution_x = 1500; shot("изометрия", (0.9, -1.2, 0.9), 0.5)
st.hide_render = True; set_phase(A["release_claw"], puck_r=138); shot("изометрия_сход", (-0.4, -1.2, 0.7), 0.5)
import sys as _s; import os as _o; _s.path.insert(0, _o.path.dirname(_o.path.dirname(_o.path.abspath(__file__)))); import blender_tidy; blender_tidy.tidy(None)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D, "blender", "Трек_и_диск_v1.blend"), compress=True)
print("DONE")
