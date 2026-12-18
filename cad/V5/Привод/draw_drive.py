# Чертежи узла «Привод и рама» (A3) + DXF плоских деталей. py -3.12 -I -X utf8 draw_drive.py
import os, json, math
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle, Rectangle
import cadquery as cq
D = os.path.dirname(os.path.abspath(__file__)); P = json.load(open(os.path.join(D, "drive_params.json"), encoding="utf-8"))
x0, x1, y0, y1 = P["FRAME"]; DRV = P["DRV"]; PIV = P["PIV"]
deck = [tuple(p) for p in P["deck_pts"]]
fy_h = [(44.9 * math.cos(math.radians(a)), 44.9 * math.sin(math.radians(a))) for a in (0, 90, 180, 270)]   # FY повёрнут на 45°: отверстия фланца на осях
bs_h = [(35 * math.cos(math.radians(a)), 35 * math.sin(math.radians(a))) for a in (45, 135, 225, 315)]
uc_h = [(DRV[0] - 45, DRV[1]), (DRV[0] + 45, DRV[1])]
HOLES = [((0, 0), 32, "вал"), (DRV, 20, "ведущий вал")] + [(p, 11.5, "FY M10") for p in fy_h] + [(p, 6.6, "стопор M6") for p in bs_h] + \
        [(p, 12, "UCFL M10") for p in uc_h] + [(PIV, 10.2, "ось натяжителя")]

fig = plt.figure(figsize=(16.5, 11.7))
fig.text(0.015, 0.965, "Узел «Привод и рама» V5 — плоские стальные детали (лист, рез по прямым, сверловка, сварка)", fontsize=14, weight="bold")
fig.text(0.015, 0.943, "Ст3. Начало координат — ось главного вала (вид сверху), X вправо, Y назад. Размеры в мм, ±0,5. Отверстия настила сверлить по координатам из таблицы.", fontsize=9)
ax = fig.add_axes([0.01, 0.30, 0.50, 0.62]); ax.set_title("35 — Настил, лист 6 мм (вид сверху), z 244…250", fontsize=10)
ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec="#999", ls="--")); ax.text(x0 + 3, y0 + 3, "контур основания 470×460", fontsize=7, color="#777")
ax.add_patch(Polygon(deck, closed=True, fc="#d6dbe5", ec="k"))
for (x, y), d, t in HOLES: ax.add_patch(Circle((x, y), d / 2, fc="w", ec="k", lw=.8))
from matplotlib.patches import FancyBboxPatch
WR = P["WIN_R"]
for a, b, c, d_ in P["WIN_D"]:
    ax.add_patch(FancyBboxPatch((a + WR, c + WR), b - a - 2 * WR, d_ - c - 2 * WR, boxstyle=f"round,pad={WR}", fc="w", ec="k", lw=.8))
    ax.text((a + b) / 2, (c + d_) / 2, f"окно {b-a:.0f}×{d_-c:.0f}\nR{WR:g}\nx {a:.0f}…{b:.0f}\ny {c:.0f}…{d_:.0f}", fontsize=6.5, ha="center", va="center", color="#333")
for i, (x, y) in enumerate(deck): ax.plot(x, y, "ro", ms=3); ax.text(x + 3, y + 3, f"{i+1}", fontsize=8, color="r")
mx, my = 59.3, 84.7; ax.add_patch(Circle((mx, my), 47.5, fill=False, ec="#888", ls=":")); ax.text(mx - 20, my, "магазин", fontsize=7, color="#666")
ax.set_xlim(x0 - 10, x1 + 10); ax.set_ylim(y0 - 10, y1 + 10); ax.set_aspect("equal"); ax.grid(alpha=.25)
# таблица вершин и отверстий
bx = fig.add_axes([0.52, 0.55, 0.47, 0.37]); bx.axis("off")
rows = [["Вершина", "X", "Y"]] + [[str(i + 1), f"{x:.1f}", f"{y:.1f}"] for i, (x, y) in enumerate(deck)]
t1 = bx.table(cellText=rows, loc="upper left", colWidths=[.12, .12, .12]); t1.auto_set_font_size(False); t1.set_fontsize(8); t1.scale(1, 1.3)
rows2 = [["Отверстие", "Ø", "X", "Y"]] + [[t, f"{d:g}", f"{x+0:.1f}".replace("-0.0", "0.0"), f"{y+0:.1f}".replace("-0.0", "0.0")] for (x, y), d, t in HOLES]
t2 = bx.table(cellText=rows2, loc="upper right", colWidths=[.22, .08, .1, .1]); t2.auto_set_font_size(False); t2.set_fontsize(8); t2.scale(1, 1.3)
# прочие детали
cx = fig.add_axes([0.52, 0.22, 0.47, 0.33]); cx.axis("off")
pw = P["plate_w"]
WT = P["WALL_T"]; WZ = P["WZ"]; wh = WZ[1] - WZ[0]
rows3 = [["Поз.", "Деталь", "Лист", "Размер", "Обработка"],
         ["30", "Основание", f"{WT:g}", "470×460", "Ø32; M10 нижнего FY и Ø3,4/M3 плиток — по DXF"],
         ["30a", "Подкладка нижнего FY", "6", "110×110", "снизу по центру; резьбы M10, M3 — вместе с 30"],
         ["31", "Стенка левая", f"{WT:g}", "460×248 + стойка 60×131", f"2 окна {wh:.0f} выс., R{P['WIN_R']:g} — по DXF; стойка сплошная"],
         ["32", "Стенка задняя", f"{WT:g}", "470×248", f"3 окна {P['WIN_B'][0][1]-P['WIN_B'][0][0]:.0f}×{wh:.0f}, R{P['WIN_R']:g} — по DXF"],
         ["33", "Стенка передняя", f"{WT:g}", f"{-160 - (P['FRAME'][0] + WT):.0f}×379", "у угла, левее канала выхода; сплошная"],
         ["34", "Плита пружины", "8", f"{pw:.0f}×125", "Ø13 в 102 от настила; в угол наискось"],
         ["36", "Плита мотора", "6", "100×120", "Ø40 центр, 4×Ø6,6 квадрат 68,6 (по редуктору!)"],
         ["37", "Боковины мотора ×2", "6", "100×91", "к плите мотора и настилу (сварка)"],
         ["39a", "Рычаг натяжителя", "8", f"полоса 30, длина {math.hypot(P['IDLER'][0]-PIV[0], P['IDLER'][1]-PIV[1])+22:.0f}", "2 отв. Ø10,2 через 50"],
         ["39b", "Опора рычага", "кв. 30", "30×30×12", "Ø10 под ось, приварить к настилу"],
         ["39c", "Упор пружины", "10", "24×24", "резьба M6 по оси пружины, приварить"],
         ["38", "Вал ведущий 1/2\"", "пруток", f"Ø12,7 × {P['DSHAFT'][1]-P['DSHAFT'][0]:.0f}", "токарная; 2 поперечных Ø3 (12T, муфта)"]]
t3 = cx.table(cellText=rows3, loc="upper left", colWidths=[.06, .2, .07, .24, .43], cellLoc="left"); t3.auto_set_font_size(False); t3.set_fontsize(8); t3.scale(1, 1.55)
fig.text(0.015, 0.20, "Покупное:", fontsize=10, weight="bold")
fig.text(0.015, 0.19,
         "Мотор-редуктор STEPPERONLINE F4D60-12GN-30S/4GN100RT — торцом редуктора под плиту 36, 4 винта M6 (шаг и резьбу проверить по даташиту).\n"
         "Муфта Lovejoy L090: полумуфта 12 мм со шпонкой 4 (редуктор) + полумуфта 1/2\" (ведущий вал, штифт Ø3 насквозь), звёздочка-вставка SOX/NBR.\n"
         "Подшипники UCFL201-8 ×2 — сверху и снизу настила на общих 2 болтах M10. Звёздочка 35B12 (Tsubaki) — штифт Ø3 через ступицу и вал.\n"
         "Цепь ANSI #35-1, 56 звеньев + соединительное звено. Натяжитель: звёздочка #35 15T с подшипником (idler), винт с буртом Ø10,\n"
         "пружина сжатия Ø10×1,2×40 (≈2 Н/мм), винт M6×60 — им пружину сжимают и отводят натяжитель (ослабить цепь для снятия).\n"
         "Опоры резиновые M8 ×4 высотой ≥ 55 мм (под основанием подкладка 30a и нижний FY, до z −46).\n"
         f"Окна: в углах сверлить Ø{2*P['WIN_R']:g}, затем резать по прямым (или лазер по DXF). Поля у сварных кромок 40 мм. Масса стальной рамы {P['mass']} кг.",
         fontsize=8.6, va="top", linespacing=1.55)
fig.text(0.015, 0.02, "Устройство подачи шайб, V5, узел «Привод и рама». 2026.", fontsize=8, color="grey")
for ext in ("pdf", "png"): fig.savefig(os.path.join(D, f"Чертёж_привод_рама.{ext}"), dpi=130)
# DXF
os.makedirs(os.path.join(D, "DXF"), exist_ok=True)
w = cq.Workplane("XY").polyline(deck).close().extrude(1)
for (x, y), d, t in HOLES: w = w.cut(cq.Workplane("XY").center(x, y).circle(d / 2).extrude(1))
def win(w, a, b, c, d_):   # окно со скруглёнными углами в плоской заготовке (плоскость XY, толщина 1)
    return w.cut(cq.Workplane("XY").box(b - a, d_ - c, 3).edges("|Z").fillet(WR).translate(((a + b) / 2, (c + d_) / 2, 0.5)))
for a, b, c, d_ in P["WIN_D"]: w = win(w, a, b, c, d_)
cq.exporters.export(w.section(0.5), os.path.join(D, "DXF", "35_Настил_6мм.dxf"))
mp = cq.Workplane("XY").rect(100, 120).extrude(1).cut(cq.Workplane("XY").circle(20).extrude(1))
for sx in (-1, 1):
    for sy in (-1, 1): mp = mp.cut(cq.Workplane("XY").center(sx * 34.3, sy * 34.3).circle(3.3).extrude(1))
cq.exporters.export(mp.section(0.5), os.path.join(D, "DXF", "36_Плита_мотора_6мм.dxf"))
# DXF основания: вал, M10 нижнего FY, опоры M8, отверстия плиток трека
TPp = json.load(open(os.path.join(D, "..", "Трек", "track_params.json"), encoding="utf-8")); th = [tuple(h) for h in TPp["holes"]]
t_in = [h for h in th if abs(h[0]) < 50 and abs(h[1]) < 50]
bw = cq.Workplane("XY").rect(x1 - x0, y1 - y0).extrude(1).translate(((x0 + x1) / 2, (y0 + y1) / 2, 0)).cut(cq.Workplane("XY").circle(16).extrude(1))
for (x, y) in fy_h: bw = bw.cut(cq.Workplane("XY").center(x, y).circle(4.25).extrude(1))
for (x, y) in th: bw = bw.cut(cq.Workplane("XY").center(x, y).circle(1.25 if (x, y) in t_in else 1.7).extrude(1))
for fx in (x0 + 25, x1 - 25):
    for fy in (y0 + 25, y1 - 25): bw = bw.cut(cq.Workplane("XY").center(fx, fy).circle(4.25).extrude(1))
cq.exporters.export(bw.section(0.5), os.path.join(D, "DXF", f"30_Основание_{WT:g}мм.dxf"))
# DXF стенок с окнами (развёртка: по горизонтали — вдоль стенки, по вертикали — z от верха основания, 0 = низ стенки)
zb = P["BASE_Z"][1]; H = P["WALL_TOP"] - zb
wl = cq.Workplane("XY").rect(y1 - y0, H).extrude(1).translate(((y0 + y1) / 2, H / 2, 0))
wl = wl.union(cq.Workplane("XY").rect(60, P["COL_TOP"] - P["WALL_TOP"]).extrude(1).translate((y0 + 30, H + (P["COL_TOP"] - P["WALL_TOP"]) / 2, 0)))
for a, b in P["WIN_L"]: wl = win(wl, a, b, WZ[0] - zb, WZ[1] - zb)
cq.exporters.export(wl.section(0.5), os.path.join(D, "DXF", f"31_Стенка_левая_{WT:g}мм.dxf"))
wb_ = cq.Workplane("XY").rect(x1 - x0, H).extrude(1).translate(((x0 + x1) / 2, H / 2, 0))
for a, b in P["WIN_B"]: wb_ = win(wb_, a, b, WZ[0] - zb, WZ[1] - zb)
cq.exporters.export(wb_.section(0.5), os.path.join(D, "DXF", f"32_Стенка_задняя_{WT:g}мм.dxf"))
pw_ = cq.Workplane("XY").rect(110, 110).extrude(1).cut(cq.Workplane("XY").circle(16).extrude(1))
for (x, y) in fy_h + t_in: pw_ = pw_.cut(cq.Workplane("XY").center(x, y).circle(4.25 if (x, y) in fy_h else 1.25).extrude(1))
cq.exporters.export(pw_.section(0.5), os.path.join(D, "DXF", "30a_Подкладка_FY_6мм.dxf"))
print("OK")
