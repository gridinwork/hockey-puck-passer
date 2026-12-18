# Лист чертежей стальной крестовины диска (A3): детали 01–04 + сварка. Размеры из disc_params.json.
# Запуск: py -3.12 -I -X utf8 draw_steel.py  ->  Чертёж_крестовина_диска.pdf / .png, DXF/*.dxf
import os, json
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, Circle
import cadquery as cq

D = os.path.dirname(os.path.abspath(__file__)); P = json.load(open(os.path.join(D, "disc_params.json"), encoding="utf-8"))
H = P["HUB"][0] / 2; T = P["BAR"][1]; Lc = P["counter_L"]; yc = P["counter_y"]
CLAW = [(H, 0), (138, 0), (138, -6), (130, -18), (-H, -30), (-H, -H), (H, -H)]
CH = [(40, -13), (85, -11), (128, -9)]
CW = [(-H - 12, yc), (-H - Lc + 12, yc)]

def dim(ax, p1, p2, off, txt, vert=False, fs=8):
    (x1, y1), (x2, y2) = p1, p2
    if vert:
        xo = x1 + off; ax.plot([x1, xo], [y1, y1], "k-", lw=.4); ax.plot([x2, xo], [y2, y2], "k-", lw=.4)
        ax.annotate("", (xo, y1), (xo, y2), arrowprops=dict(arrowstyle="<->", lw=.6)); ax.text(xo + 1.5, (y1 + y2) / 2, txt, fontsize=fs, va="center", rotation=90)
    else:
        yo = y1 + off; ax.plot([x1, x1], [y1, yo], "k-", lw=.4); ax.plot([x2, x2], [y2, yo], "k-", lw=.4)
        ax.annotate("", (x1, yo), (x2, yo), arrowprops=dict(arrowstyle="<->", lw=.6)); ax.text((x1 + x2) / 2, yo + 1.5, txt, fontsize=fs, ha="center")

fig = plt.figure(figsize=(16.5, 11.7))
fig.text(0.02, 0.965, "Диск-метатель V5 — стальная сварная крестовина (поз. 10 = 01 + 02 + 03 + 04)", fontsize=15, weight="bold")
fig.text(0.02, 0.94, "Материал 02–04: Ст3 (S235). 01: квадрат 30 Ст3 или сталь 45. Все детали режутся по прямым (болгарка/ленточная пила), отверстия — сверлом. "
         "Кромки притупить. После сварки — покраска.", fontsize=9.5)

# --- вид сверху сварной сборки
ax = fig.add_axes([0.02, 0.40, 0.56, 0.52]); ax.set_title("10 — сварная крестовина, вид сверху (начало координат = ось вала)", fontsize=10)
ax.add_patch(Polygon(CLAW, closed=True, fc="#c9d3e3", ec="k", lw=1))
ax.add_patch(Rectangle((60, -T), 78, T, fc="#8fa3c4", ec="k", hatch="////", lw=.8))
ax.add_patch(Rectangle((-H - Lc, yc - 20), Lc, 40, fc="#c9d3e3", ec="k", lw=1))
ax.add_patch(Rectangle((-H, -H), 2 * H, 2 * H, fc="#9aa5b8", ec="k", lw=1.2)); ax.add_patch(Circle((0, 0), 7.5, fc="w", ec="k"))
for (x, y) in CH + CW: ax.add_patch(Circle((x, y), 2.25, fc="w", ec="k", lw=.8))
ax.plot([-90, 150], [0, 0], "k-.", lw=.5); ax.plot([0, 0], [-45, 45], "k-.", lw=.5)
ax.text(70, 3, "грань когтя (y = 0) — по ней шайба; продолжение проходит через ось вала", fontsize=8)
ax.text(95, -10.5, "03 снизу", fontsize=7.5, color="#203050")
dim(ax, (-H, -30), (138, -18), -26, "153"); dim(ax, (H, 0), (138, 0), 30, "123 (от грани ступицы)")
dim(ax, (138, 0), (138, -18), 8, "18", vert=True); dim(ax, (-H, -H), (-H, -30), -10, "15", vert=True)
dim(ax, (-H - Lc, yc + 20), (-H, yc + 20), 8, f"{Lc:.0f}"); dim(ax, (-H - Lc, yc - 20), (-H - Lc, yc + 20), -12, "40", vert=True)
dim(ax, (-H - Lc, 0), (-H - Lc, yc), -24, f"{yc:.1f}", vert=True)
for (x, y), t in zip(CH, ("Ø4,5\n(×3)", "", "")):
    ax.text(x - 4, y - 10, f"{x:.0f}; {y:.0f}", fontsize=7)
ax.text(-H - Lc, yc - 30, f"Ø4,5 ×2: x −{H+12:.0f} и −{H+Lc-12:.0f}, y +{yc:.1f}", fontsize=7.5)
ax.text(-95, -68, "Координаты отверстий Ø4,5 (3 шт. в 02, 2 шт. в 04) — от оси вала, мм", fontsize=8)
ax.set_xlim(-100, 155); ax.set_ylim(-75, 55); ax.set_aspect("equal"); ax.axis("off")

# --- вид сбоку
bx = fig.add_axes([0.60, 0.62, 0.38, 0.28]); bx.set_title("10 — вид спереди (по высоте)", fontsize=10)
bx.add_patch(Rectangle((-H, 2), 2 * H, 38, fc="#9aa5b8", ec="k")); bx.add_patch(Rectangle((-7.5, -15), 15, 70, fc="none", ec="k", ls="--", lw=.6))
bx.add_patch(Rectangle((H, 12), 123, 5, fc="#c9d3e3", ec="k")); bx.add_patch(Rectangle((60, 2), 78, 10, fc="#8fa3c4", ec="k", hatch="////"))
bx.add_patch(Rectangle((-H - Lc, 7), Lc, 10, fc="#c9d3e3", ec="k")); bx.add_patch(Circle((0, 31), 2.5, fc="w", ec="k"))
bx.plot([-100, 150], [0, 0], "k-", lw=1.5); bx.text(80, -7, "пол трека (z 0)", fontsize=8)
dim(bx, (H, 40), (H, 2), 10, "38", vert=True); dim(bx, (138, 17), (138, 2), 6, "15", vert=True)
dim(bx, (-H - Lc, 17), (-H - Lc, 7), -9, "10", vert=True); bx.text(-12, 44, "Ø5 штифт, z 31", fontsize=8)
bx.text(-100, 50, "Верх 02 и 04 в одной плоскости (z 17): на них ложится диск", fontsize=8)
bx.set_xlim(-105, 155); bx.set_ylim(-20, 58); bx.set_aspect("equal"); bx.axis("off")

# --- таблица деталей
cx = fig.add_axes([0.60, 0.38, 0.37, 0.22]); cx.axis("off")
rows = [["Поз.", "Деталь", "Заготовка", "Размер", "Обработка"],
        ["01", "Ступица", "квадрат 30", "30×30×38", "Ø15H7 насквозь (сверло 14,8\n+ развёртка); Ø5 поперёк —\nсверлить вместе с валом"],
        ["02", "Спица когтя", "лист 5", "153×30 (трапеция)", "7 прямых резов (угол 8×12 срезан), 3 отв. Ø4,5"],
        ["03", "Пластина когтя", "полоса 10×5", "78×10×5", "отрезать"],
        ["04", "Противовес", "полоса 40×10", f"{Lc:.0f}×40×10", "2 отв. Ø4,5"]]
tb = cx.table(cellText=rows, loc="upper left", cellLoc="left", colWidths=[.06, .16, .15, .19, .44]); tb.auto_set_font_size(False); tb.set_fontsize(8); tb.scale(1, 2.6)

# --- сварка и крепёж
fig.text(0.02, 0.34, "Сварка (катет 4 мм, с двух сторон):", fontsize=10, weight="bold")
fig.text(0.02, 0.325,
         "1. Положить ступицу 01 на ровную плиту. Под 02 подложить пластину 10 мм, под 04 — 5 мм: верх 02 и 04 получится на 15 мм выше низа ступицы.\n"
         "2. 02 обнимает угол ступицы: шов по грани +X (15 мм) и по грани −Y (30 мм). Грань когтя 02 (y = 0) должна проходить через ось отверстия Ø15.\n"
         f"3. 04 — к грани −X ступицы, со сдвигом {yc:+.1f} мм вбок (см. вид сверху): это балансировка.\n"
         "4. 03 — снизу к кромке 02 заподлицо с гранью когтя, шов с тыльной стороны (лицо когтя чистое, без наплыва).\n"
         "5. После сварки проверить: верх 02 и 04 в одной плоскости (±0,3), биение не важно — диск ложится на плоскость.\n"
         "Крепёж к диску: винты M4 с потайной головкой ISO 10642 — 3 шт. M4×16 (через 02), 2 шт. M4×20 (через 04), гайки M4 с нейлоном DIN 985.\n"
         "Вал: штифт пружинный ISO 8752 5×30 через ступицу и вал (держит момент и по высоте).",
         fontsize=9.2, va="top", linespacing=1.6)
fig.text(0.02, 0.03, "Устройство подачи шайб, V5. Узел «Диск». 2026. Размеры в мм. Неуказанные допуски ±0,5.", fontsize=8, color="grey")
for ext in ("pdf", "png"):
    fig.savefig(os.path.join(D, f"Чертёж_крестовина_диска.{ext}"), dpi=130)

# --- DXF плоских деталей (в натуральную величину, мм)
os.makedirs(os.path.join(D, "DXF"), exist_ok=True)
def dxf(name, outline, holes):
    w = cq.Workplane("XY").polyline(outline).close().extrude(1)
    for (x, y) in holes: w = w.cut(cq.Workplane("XY").center(x, y).circle(2.25).extrude(1))
    cq.exporters.export(w.section(0.5), os.path.join(D, "DXF", name + ".dxf"))
dxf("02_Спица_когтя_лист5", CLAW, CH)
dxf("03_Пластина_когтя_5", [(0, 0), (78, 0), (78, 10), (0, 10)], [])
dxf("04_Противовес_40x10", [(0, 0), (Lc, 0), (Lc, 40), (0, 40)], [(12, 20), (Lc - 12, 20)])
print("OK")
