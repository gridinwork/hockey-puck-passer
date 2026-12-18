# Склейка PNG-последовательностей в mp4 через видеоредактор Blender (ffmpeg в системе нет).
# blender -b --factory-startup --python encode_mp4.py -- <out.mp4> <папка1> [<папка2> ...]   (кадры ####.png, 24 к/с)
import bpy, os, sys
a = sys.argv[sys.argv.index("--") + 1:]; out, dirs = a[0], a[1:]
sc = bpy.context.scene; sc.sequence_editor_create(); se = sc.sequence_editor
fr = 1
for ch, dr in enumerate(dirs):
    fs = sorted(f for f in os.listdir(dr) if f.endswith(".png"))
    st = se.strips.new_image(name=f"s{ch}", filepath=os.path.join(dr, fs[0]), channel=1, frame_start=fr) if hasattr(se, "strips") else \
         se.sequences.new_image(name=f"s{ch}", filepath=os.path.join(dr, fs[0]), channel=1, frame_start=fr)
    for f in fs[1:]: st.elements.append(f)
    fr += len(fs)
sc.frame_start, sc.frame_end = 1, fr - 1
sc.render.fps = int(os.environ.get("FPS", "24")); sc.render.resolution_x, sc.render.resolution_y = 1280, 720; sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = "FFMPEG"; sc.render.ffmpeg.format = "MPEG4"; sc.render.ffmpeg.codec = "H264"
sc.render.ffmpeg.constant_rate_factor = "HIGH"; sc.render.filepath = out
bpy.ops.render.render(animation=True)
print("MP4", out, fr - 1, "кадров")
