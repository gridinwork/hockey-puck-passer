# Чистый вид показного .blend (убирает лишние линии и артефакты вьюпорта).
# Вызывать в каждом скрипте сцены прямо перед save_as_mainfile:
#   import sys; sys.path.insert(0, <папка CAD>); import blender_tidy; blender_tidy.tidy("имя_камеры")
# Для готового файла: blender -b f.blend --python blender_tidy.py -- [имя_камеры]
import bpy, sys


def tidy(cam_name=None, bg=(0.93, 0.94, 0.96)):
    sc = bpy.context.scene
    if cam_name and cam_name in sc.objects: sc.camera = sc.objects[cam_name]
    elif not sc.camera:
        cams = [o for o in sc.objects if o.type == "CAMERA"]
        if cams: sc.camera = cams[0]
    for o in sc.objects:
        if o.type == "CAMERA": o.data.display_size = 0.03      # сцена в мм/м — значок 1 м больше модели
        if o.type in ("CAMERA", "EMPTY", "LIGHT"): o.hide_set(True)   # в окне не видно, рендер не меняется
    for scr in bpy.data.screens:
        for area in scr.areas:
            if area.type != "VIEW_3D": continue
            sp = area.spaces.active
            sp.overlay.show_overlays = False
            sh = sp.shading; sh.type = "SOLID"; sh.color_type = "MATERIAL"; sh.light = "STUDIO"
            sh.show_cavity = True; sh.show_object_outline = True
            sh.background_type = "VIEWPORT"; sh.background_color = bg
            if sc.camera:
                sp.camera = sc.camera; sp.region_3d.view_perspective = "CAMERA"; sp.lock_camera = False
    bpy.context.preferences.filepaths.save_version = 0           # без .blend1
    return sc.camera.name if sc.camera else None


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    cam = tidy(a[0] if a else None)
    bpy.ops.wm.save_mainfile(compress=True)
    print("CLEAN", bpy.data.filepath, "камера:", cam)
