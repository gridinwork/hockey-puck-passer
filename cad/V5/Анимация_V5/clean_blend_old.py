# Показной .blend: убрать из окна камеры, пустышки и прочие линии (оверлеи), заливка как в ролике, вид из камеры.
# blender -b <file.blend> --python clean_blend.py -- [имя_камеры]
import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
sc = bpy.context.scene
cams = [o for o in sc.objects if o.type == "CAMERA"]
if a and a[0] in sc.objects: sc.camera = sc.objects[a[0]]
elif cams and not sc.camera: sc.camera = cams[0]
for o in sc.objects:
    if o.type in ("CAMERA", "EMPTY", "LIGHT"):
        o.hide_set(True)                       # в окне не видно; в рендере камера работает
for scr in bpy.data.screens:
    for area in scr.areas:
        if area.type != "VIEW_3D": continue
        sp = area.spaces.active
        sp.overlay.show_overlays = False
        sh = sp.shading; sh.type = "SOLID"; sh.color_type = "MATERIAL"; sh.light = "STUDIO"
        sh.show_cavity = True; sh.show_object_outline = True; sh.background_type = "VIEWPORT"; sh.background_color = (0.93, 0.94, 0.96)
        sp.region_3d.view_perspective = "CAMERA"; sp.camera = sc.camera; sp.lock_camera = False
bpy.ops.wm.save_mainfile(compress=True)
print("CLEAN", bpy.data.filepath, "камера:", sc.camera.name if sc.camera else None)
