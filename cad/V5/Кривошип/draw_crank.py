# Чертежи узла «Кривошип» (A3): вал 20, корпус стопора 21, звёздочка 23 (доработка), кулачок 24, кривошип 25, (стойка 26 исключена).
# Размеры из crank_params.json и gen_crank.py.  py -3.12 -I -X utf8 draw_crank.py  -> Чертёж_кривошип.pdf/.png, DXF/
import os, json, math
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon
import cadquery as cq
D = os.path.dirname(os.path.abspath(__file__)); P = json.load(open(os.path.join(D, "crank_params.json"), encoding="utf-8"))
Z0 = P["SHAFT_Z"][0]

def dim(ax, p1, p2, off, txt, vert=False, fs=7.5):
    (x1, y1), (x2, y2) = p1, p2
    if vert:
        xo = x1 + off; ax.plot([x1, xo], [y1, y1], "k-", lw=.35); ax.plot([x2, xo], [y2, y2], "k-", lw=.35)
        ax.annotate("", (xo, y1), (xo, y2), arrowprops=dict(arrowstyle="<->", lw=.5)); ax.text(xo + 1.5, (y1 + y2) / 2, txt, fontsize=fs, va="center", rotation=90)
    else:
        yo = y1 + off; ax.plot([x1, x1], [y1, yo], "k-", lw=.35); ax.plot([x2, x2], [y2, yo], "k-", lw=.35)
        ax.annotate("", (x1, yo), (x2, yo), arrowprops=dict(arrowstyle="<->", lw=.5)); ax.text((x1 + x2) / 2, yo + 1.2, txt, fontsize=fs, ha="center")

fig = plt.figure(figsize=(16.5, 11.7))
fig.text(0.015, 0.965, "Узел «Кривошип» V5 — детали из металла", fontsize=15, weight="bold")
fig.text(0.015, 0.943, "Материал: вал — сталь 45 (С45), остальное Ст3. Плоские детали режутся по прямым и сверлятся, 20, 21 и доработка 23 — токарные. "
         "Размеры в мм, неуказанные допуски ±0,5, фаски 1×45°.", fontsize=9)
# --- 20 вал (горизонтально, слева — нижний конец)
ax = fig.add_axes([0.015, 0.66, 0.97, 0.26]); ax.set_title("20 — Вал главный, сталь 45 (токарная). Ось вертикальная: слева — низ (под основанием), справа — верх (кривошип)", fontsize=9.5)
L1 = P["SHOULDER_Z"] - Z0; L = P["SHAFT_Z"][1] - Z0
ax.add_patch(Rectangle((0, -7.5), L1, 15, fc="#d8dce6", ec="k")); ax.add_patch(Rectangle((L1, -10), L - L1, 20, fc="#c9d3e3", ec="k"))
for zz, d_, t in ((31, 5, "Ø5 — штифт диска"), (302, 6, "Ø6 — штифт кривошипа")):
    x = zz - Z0; ax.add_patch(Circle((x, 0), d_ / 2, fc="w", ec="k")); ax.text(x, 13, t, fontsize=7.5, ha="center")
dim(ax, (0, -7.5), (L, -10), -33.5, f"{L:.0f}"); dim(ax, (0, -7.5), (L1, -7.5), -21, f"{L1:.0f}")
dim(ax, (0, 0), (31 - Z0, 0), 22, f"{31 - Z0:.0f}"); dim(ax, (0, 0), (302 - Z0, 0), 30, f"{302 - Z0:.0f}")
for a, b, t in ((2, 35, "FY 15 TF нижний (YET 203/15)"), (211 - Z0, 244 - Z0, "FY 15 TF верхний"), (252 - Z0, 266 - Z0, "CSK20 (k6)"),
                (268.4 - Z0, 280.4 - Z0, "6004 (k6)"), (292 - Z0, 312 - Z0, "кривошип")):
    ax.add_patch(Rectangle((a, -13), b - a, 3, fc="#f0c070", ec="none", alpha=.8)); ax.text((a + b) / 2, -18.5, t, fontsize=6.5, ha="center")
ax.text(L1 - 25, 9, "Ø15 h6", fontsize=8); ax.text(L1 + 5, 12, "Ø20 k6", fontsize=8); ax.text(L1 + 40, -30, "галтель R1 (уступ ложится\nна кольцо верхнего FY)", fontsize=7)
ax.set_xlim(-10, L + 15); ax.set_ylim(-48, 40); ax.set_aspect("equal"); ax.axis("off")

# --- 25 кривошип (сварной): вид сверху
bx = fig.add_axes([0.015, 0.25, 0.36, 0.38]); bx.set_title("25 — Кривошип сварной: пластина 10 + ступица (квадрат 35) + кулачок", fontsize=9.5)
pts = [(-22, 14), (62, 14), (62, -14), (14, -14), (14, -46), (-14, -46), (-14, -14), (-22, -14)]
bx.add_patch(Polygon(pts, closed=True, fc="#c9d3e3", ec="k")); bx.add_patch(Rectangle((-17.5, -17.5), 35, 35, fc="none", ec="k", ls="--"))
bx.add_patch(Rectangle((-5, -43), 10, 14, fc="#e06060", ec="k", alpha=.8)); bx.text(8, -40, "кулачок 10×14×18\n(снизу)", fontsize=7)
bx.add_patch(Circle((0, 0), 10, fc="w", ec="k"))
for r in P["PIN_R"]: bx.add_patch(Circle((r, 0), 5.25, fc="w", ec="k"))
dim(bx, (-22, 14), (62, 14), 8, "84"); dim(bx, (62, 14), (62, -14), 6, "28", vert=True); dim(bx, (-14, -46), (14, -46), -8, "28")
dim(bx, (-22, -14), (-22, -46), -8, "32", vert=True)
bx.text(18, -30, f"Ø10,5 ×3 на r {P['PIN_R'][0]:.0f} / {P['PIN_R'][1]:.0f} / {P['PIN_R'][2]:.0f} — палец пружины\n(регулировка силы броска)", fontsize=7)
bx.text(-30, -62, "Ступица: квадрат 35×35×20, Ø20 H7 насквозь, Ø6 поперёк (с валом).\nПластина сверху ступицы, отверстие Ø20 соосно; кулачок — под пластиной на r 29…43.", fontsize=7.5)
bx.set_xlim(-45, 85); bx.set_ylim(-75, 45); bx.set_aspect("equal"); bx.axis("off")

# --- 21 корпус стопора и 23 доработка звёздочки
cx = fig.add_axes([0.39, 0.25, 0.30, 0.38]); cx.set_title("21 — Корпус стопора (токарная), разрез", fontsize=9.5)
cx.add_patch(Rectangle((-42, 0), 84, 6, fc="#c9d3e3", ec="k")); cx.add_patch(Rectangle((-30, 6), 60, 10, fc="#c9d3e3", ec="k"))
cx.add_patch(Rectangle((-23.5, 2), 47, 14, fc="w", ec="k")); cx.add_patch(Rectangle((-15, 0), 30, 2, fc="w", ec="k"))
dim(cx, (-42, 0), (42, 0), -6, "Ø84"); dim(cx, (-30, 16), (30, 16), 5, "Ø60"); dim(cx, (-23.5, 9), (23.5, 9), 0, "Ø47 N6 (CSK20)")
dim(cx, (42, 0), (42, 16), 4, "16", vert=True); dim(cx, (-42, 0), (-42, 6), -6, "6", vert=True)
cx.text(-42, -18, "4 отв. Ø6,6 на Ø70 (на 45°) — к настилу винтами M6.\n4 выборки R11 на r 44,9 по осям X/Y — под головки M10 верхнего FY.\nCSK20 запрессовать (k6 вал / N6 корпус),\nнаправление: блокирует вращение вала ПО часовой\n(вид сверху), против — свободно.", fontsize=7.5)
cx.text(-42, -42, "23 — Звёздочка 35B30 Tsubaki, доработка:\n• расточить ступицу Ø42 H7 на глубину 12 (под 6004-2RS);\n• остальное отверстие Ø34 насквозь;\n• 2 отв. Ø5,5 в диске на r 32 и r 40 (по одной линии) — кулачок 24.", fontsize=7.5)
cx.set_xlim(-50, 55); cx.set_ylim(-60, 25); cx.set_aspect("equal"); cx.axis("off")

# --- 24 кулачок звёздочки (стойка 26 исключена: пружину держит плита 34 узла «Привод»)
dx = fig.add_axes([0.71, 0.25, 0.28, 0.38]); dx.set_title("24 — Кулачок звёздочки", fontsize=9.5)
dx.add_patch(Rectangle((-7, 20), 14, 13.3, fc="#e06060", ec="k")); dx.text(-55, 0, "24: 14×10×13,3 (полоса 14×10),\n2 резьбы M5 снизу на r 32 и r 40", fontsize=7.5)
dim(dx, (-7, 20), (7, 20), -6, "14"); dim(dx, (7, 20), (7, 33.3), 6, "13,3", vert=True)
dx.text(-55, -40, "Поз. 26 (стойка пружины) исключена.\nПружину держит плита 34 узла «Привод»\n(лист 8, вварена в передний левый угол рамы),\nрым-болт M12 + гайка, натяжение ±10 мм.", fontsize=7.5, color="#a03000")
dx.set_xlim(-60, 70); dx.set_ylim(-70, 60); dx.set_aspect("equal"); dx.axis("off")

# --- покупное и сборка
fig.text(0.015, 0.20, "Покупное и сборка (снизу вверх):", fontsize=10, weight="bold")
fig.text(0.015, 0.19,
         "1. FY 15 TF ×2 (SKF): нижний — под основание, верхний — под настил (фланец к настилу снизу, 4×M10). Вал вставляется сверху: Ø15 проходит верхний подшипник,\n"
         "   ступицу диска (штифт Ø5×30) и нижний подшипник; уступ Ø20 ложится на внутреннее кольцо верхнего FY. Стопорные винты вкладышей — после выставки диска по высоте.\n"
         "2. 21 корпус стопора с CSK20 (Stieber CSK 20-P, 20×47×14) — на настил 4×M6. 22 втулка 20,1/26×2,4. 23 звёздочка с подшипником 6004-2RS (20×42×12) — свободно на валу.\n"
         "3. 25 кривошип на вал Ø20, штифт пружинный ISO 8752 6×35. Палец пружины — винт с буртом ISO 7379 Ø12×40 (резьба M10) + гайка M10 DIN 985 снизу.\n"
         "4. Пружина Lee LE 177N 06 M: крючок на палец, второй — на рым-болт M12 (DIN 580) в плите 34 узла «Привод».\n"
         "5. На заднюю грань кулачка 24 — резиновая/полиуретановая накладка 3 мм (холостой выстрел: кулачок кривошипа может легко коснуться её сзади).",
         fontsize=8.6, va="top", linespacing=1.55)
fig.text(0.015, 0.02, "Устройство подачи шайб, V5, узел «Кривошип». 2026.", fontsize=8, color="grey")
for ext in ("pdf", "png"): fig.savefig(os.path.join(D, f"Чертёж_кривошип.{ext}"), dpi=130)
# DXF плоских деталей
os.makedirs(os.path.join(D, "DXF"), exist_ok=True)
w = cq.Workplane("XY").polyline(pts).close().extrude(1).cut(cq.Workplane("XY").circle(10).extrude(1))
for r in P["PIN_R"]: w = w.cut(cq.Workplane("XY").center(r, 0).circle(5.25).extrude(1))
cq.exporters.export(w.section(0.5), os.path.join(D, "DXF", "25_Пластина_кривошипа_10.dxf"))
print("OK")
