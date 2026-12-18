# Окно владельца: вид из камеры, материалы, анимация сразу проигрывается (Пробел — пауза). По образцу a12_open.py («Светлячок»).
import bpy
def setup():
    sc = bpy.context.scene; sc.frame_set(sc.frame_start)
    for w in bpy.context.window_manager.windows:
        for a in w.screen.areas:
            if a.type == "VIEW_3D":
                sp = a.spaces.active; sp.shading.type = "SOLID"; sp.shading.color_type = "MATERIAL"; sp.overlay.show_overlays = False
                sp.region_3d.view_perspective = "CAMERA"
                for r in a.regions:
                    if r.type == "WINDOW":
                        with bpy.context.temp_override(window=w, area=a, region=r): bpy.ops.view3d.view_center_camera(); bpy.ops.screen.animation_play()
                return None
    return None
bpy.app.timers.register(setup, first_interval=1.5)
