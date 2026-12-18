# STEP-сборка узла из STEP деталей (детали уже стоят в общей системе V5). py -3.12 -I -X utf8 make_node_assy.py <Узел>
import os, sys, re, cadquery as cq
D = os.path.dirname(os.path.abspath(__file__)); node = sys.argv[1]; sd = os.path.join(D, node, "STEP")
STEEL, BUY, PRINT = cq.Color(0.62, 0.66, 0.72), cq.Color(0.35, 0.40, 0.48), cq.Color(0.95, 0.55, 0.15)
TR = str.maketrans("абвгдеёжзийклмнопрстуфхцчшщъыьэюяАБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ",
                   "abvgdeejzijklmnoprstufhccss_y_euaABVGDEEJZIJKLMNOPRSTUFHCCSS_Y_EUA")
assy = cq.Assembly(name=node.translate(TR))
for fn in sorted(os.listdir(sd)):
    if not fn.endswith(".step") or "сборка" in fn: continue
    sh = cq.importers.importStep(os.path.join(sd, fn))
    nm = re.sub(r"[^A-Za-z0-9_]", "_", fn[:-5].translate(TR))
    col = PRINT if "печать" in fn.lower() else (STEEL if re.match(r"^\d", fn) else BUY)
    assy.add(sh, name=nm, color=col); print(" +", fn, flush=True)
out = os.path.join(sd, f"{node}_сборка.step"); assy.export(out); print("STEP:", out)
