# Рендеры узла «Диск»: blender -b --factory-startup --python render_disc.py
# Берёт blender/meshes/*.stl (их пишет gen_disc.py), сохраняет blender/Диск_v1.blend и renders/*.png
import bpy, os, math
from mathutils import Vector
D = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(D, "blender", "meshes"); R = os.path.join(D, "renders")
os.makedirs(R, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
COL = {"vis_диск": (0.95, 0.48, 0.08, 1), "vis_крестовина": (0.30, 0.34, 0.42, 1), "vis_вал": (0.75, 0.75, 0.78, 1),
       "vis_штифт": (0.1, 0.1, 0.1, 1), "vis_шайба": (0.05, 0.05, 0.06, 1), "vis_стопка": (0.12, 0.12, 0.14, 0.35)}
obs = {}
for n, c in COL.items():
    bpy.ops.wm.stl_import(filepath=os.path.join(M, n + ".stl"))
    o = bpy.context.selected_objects[0]; o.name = n; o.scale = (0.001,) * 3
    m = bpy.data.materials.new(n); m.diffuse_color = c; o.data.materials.append(m); obs[n] = o
bpy.ops.object.select_all(action="DESELECT")
# пол трека для ориентира
bpy.ops.mesh.primitive_plane_add(size=0.34, location=(0, 0, -0.0005)); fl = bpy.context.object; fl.name = "пол_трека"
mf = bpy.data.materials.new("пол"); mf.diffuse_color = (0.85, 0.87, 0.9, 1); fl.data.materials.append(mf)
sc.render.engine = "BLENDER_WORKBENCH"; sh = sc.display.shading
sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_cavity = True; sh.show_object_outline = True
sh.show_xray = False
sc.world = bpy.data.worlds.new("w"); sc.world.color = (1, 1, 1)
sc.render.resolution_x, sc.render.resolution_y = 1500, 1100
cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.type = "ORTHO"; cd.clip_end = 10
def shot(name, d, scale, ctr=(0, 0, 0.02), hide=()):
    for n, o in obs.items(): o.hide_render = n in hide
    fl.hide_render = "пол" in hide
    dv = Vector(d).normalized(); cam.location = Vector(ctr) + dv * 1.5
    cam.rotation_euler = (0, 0, 0) if d == (0, 0, 1) else (-dv).to_track_quat("-Z", "Y").to_euler()
    cd.ortho_scale = scale; sc.render.filepath = os.path.join(R, name + ".png"); bpy.ops.render.render(write_still=True)
shot("01_сборка_изометрия", (1, -1.2, 0.9), 0.40)
shot("02_вид_сверху", (0, 0, 1), 0.33)
shot("03_снизу_крестовина_под_диском", (0.8, -1, -0.9), 0.40, hide=("vis_стопка", "пол", "vis_шайба"))
shot("04_крестовина_отдельно", (1, -1.2, 0.9), 0.30, hide=("vis_диск", "vis_стопка", "vis_шайба", "пол"))
# разнесённый вид: диск вверх
obs["vis_диск"].location.z = 0.06; obs["vis_штифт"].location.z = 0.09
shot("05_разнесённый", (1, -1.2, 0.7), 0.45, ctr=(0, 0, 0.05), hide=("vis_стопка", "vis_шайба", "пол"))
obs["vis_диск"].location.z = 0; obs["vis_штифт"].location.z = 0
import sys as _s; import os as _o; _s.path.insert(0, _o.path.dirname(_o.path.dirname(_o.path.abspath(__file__)))); import blender_tidy; blender_tidy.tidy(None)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D, "blender", "Диск_v1.blend"), compress=True)
print("DONE")
