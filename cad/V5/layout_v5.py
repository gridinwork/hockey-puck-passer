# Компоновка V5 (эскиз): вид сверху и разрез по высоте. Все размеры в мм, начало — ось главного вала, X вправо, Y назад, Z вверх.
# Запуск: py -3.12 -I -X utf8 layout_v5.py  ->  layout_v5.png + layout_v5.json (стыковочные размеры для генераторов узлов)
import math, json, os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, Polygon, FancyArrowPatch

D = os.path.dirname(os.path.abspath(__file__))
P = dict(
    base=(-225, 225, -215, 230),                # контур основания x0,x1,y0,y1
    disc_R=180, puck_D=76.2, puck_H=25.4,
    mag=(85, 85), mag_rods_R=41.5,              # центр магазина, радиус прутков (зазор к шайбе ~3 мм)
    drive=(-164.4, 0.0),                        # ось ведущего вала (цепь #35, 56 звеньев)
    spring_D=290.0, spring_dir_deg=135.0, crank_r=(30, 40, 50),
    motor_len=235, motor_w=80, motor_out_back=40, # мотор: выход в 40 мм от заднего торца корпуса, корпус уходит на +195 по +Y
    elec=(-215, -60, -210, -95),                # блок электроники (над диском, z 60..170)
    z=dict(base_top=4, disc=(6, 44), motor_bot=50, motor_face=133, coupling=(133, 190), plate_mid=195,
           deck=250, chain=268, crank=288, spring=325, cover_top=360, mag_top=420),
    exit_dir_deg=-90,
)
s_ang = math.radians(P["spring_dir_deg"])
anchor = (P["spring_D"] * math.cos(s_ang), P["spring_D"] * math.sin(s_ang)); P["anchor"] = [round(v, 1) for v in anchor]
json.dump(P, open(os.path.join(D, "layout_v5.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

fig, (ax, bx) = plt.subplots(1, 2, figsize=(19, 9.5), gridspec_kw=dict(width_ratios=[1.1, 1]))
x0, x1, y0, y1 = P["base"]
ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="#eeeeee", ec="k", lw=2))
ax.text(x0 + 5, y1 - 14, f"Основание-рама, сталь 4 мм: {x1-x0}×{y1-y0}", fontsize=9)
ax.add_patch(Circle((0, 0), P["disc_R"], fc="#f7c58a", ec="#c06000", lw=1.5, alpha=.6))
ax.text(40, -150, f"Диск-рычаг Ø{2*P['disc_R']} (печать:\nступица + 4 сегмента ≤ 262 мм)", fontsize=9, color="#a04000")
# магазин
mx, my = P["mag"]
ax.add_patch(Circle((mx, my), P["puck_D"] / 2, fc="#333", ec="k"))
for k in range(4):
    a = math.radians(45 + 90 * k + 0)
    ax.add_patch(Circle((mx + P["mag_rods_R"] * math.cos(a), my + P["mag_rods_R"] * math.sin(a)), 4, fc="#888", ec="k"))
ax.text(mx + 45, my + 40, "Магазин: 4 прутка Ø8\n+ кольца (сталь)", fontsize=9)
# валы
ax.add_patch(Circle((0, 0), 7.5, fc="k")); ax.text(8, 8, "Главный вал Ø15\nFY 15 TF ×2", fontsize=8)
dx, dy = P["drive"]
ax.add_patch(Circle((dx, dy), 6.35, fc="k")); ax.text(dx - 70, dy + 18, "Ведущий вал 12,7\nUCFL201-8 ×2\n+ муфта L090", fontsize=8)
# цепь: звёздочки
r1, r2 = 36.8 / 2, 91.15 / 2
ax.add_patch(Circle((0, 0), r2, fill=False, ec="b", lw=1.5)); ax.add_patch(Circle((dx, dy), r1, fill=False, ec="b", lw=1.5))
for sgn in (1, -1):
    ax.plot([dx, 0], [dy + sgn * r1, sgn * r2], "b-", lw=1.2)
ax.text(dx / 2 - 10, 60, "цепь #35, 56 зв.,\nмежосевое 164,4", fontsize=8, color="b")
ax.add_patch(Circle((-80, -52), 12, fill=False, ec="purple", lw=1.5)); ax.text(-160, -95, "натяжитель с пружиной\n(свободная нижняя ветвь)", fontsize=8, color="purple")
# мотор под настилом
ax.add_patch(Rectangle((dx - P["motor_w"] / 2, dy - P["motor_out_back"]), P["motor_w"], P["motor_len"], fill=False, ec="#2040a0", ls="--", lw=1.5))
ax.text(dx - 36, 120, "Мотор-редуктор\n(под настилом)", fontsize=8, color="#2040a0", rotation=90)
# пружина
ax.add_patch(Circle((0, 0), 50, fill=False, ec="g", ls=":")); ax.add_patch(Circle(anchor, 9, fc="r"))
ax.plot([anchor[0], 0], [anchor[1], 0], color="#d4b000", lw=8, alpha=.7)
ax.text(anchor[0] + 12, anchor[1] - 22, f"Стойка пружины\nD = {P['spring_D']:.0f} от вала", fontsize=8, color="r")
ax.text(-45, -68, "кривошип r 30/40/50", fontsize=8, color="g")
# настил
deck = [(x0 + 5, y1 - 5), (x0 + 5, -80), (-60, -80), (45, -20), (45, 40), (0, y1 - 5)]
ax.add_patch(Polygon(deck, closed=True, fill=False, ec="#555", lw=2, ls="-."))
ax.text(-120, 175, "Настил механизма, сталь 5 мм\n(z = 250), рёбра снизу", fontsize=8, color="#555")
# электроника
e = P["elec"]; ax.add_patch(Rectangle((e[0], e[2]), e[1] - e[0], e[3] - e[2], fc="#bfe3bf", ec="g", alpha=.8))
ax.text(e[0] + 5, e[2] + 30, "Блок электроники\nLRS-150 + плата + кнопки\n(печать, над диском)", fontsize=8)
# выход шайбы
ax.add_patch(FancyArrowPatch((-20, -150), (-20, -265), arrowstyle="-|>", mutation_scale=25, color="k"))
ax.text(-15, -255, "выход шайбы", fontsize=9)
ax.set_xlim(-260, 260); ax.set_ylim(-280, 260); ax.set_aspect("equal"); ax.grid(alpha=.3)
ax.set_title("V5 — вид сверху (эскиз компоновки), мм")

# разрез по высоте (вдоль линии ведущий вал — главный вал)
z = P["z"]
def bar(xa, xb, za, zb, c, t, **k):
    bx.add_patch(Rectangle((xa, za), xb - xa, zb - za, fc=c, ec="k", **k)); bx.text(xb + 3, (za + zb) / 2, t, fontsize=8, va="center")
bar(-230, 230, 0, z["base_top"], "#999", "основание 4")
bar(-180, 180, *z["disc"], "#f7c58a", "")
bx.text(60, 25, "диск 6…44, шайба на полу трека", fontsize=8)
bar(-175, -6, z["deck"], z["deck"] + 5, "#777", "")
bx.text(-170, z["deck"] + 10, "настил z 250", fontsize=8)
bar(dx - 40, dx + 40, z["motor_bot"], z["motor_face"], "#9fb0e0", "")
bx.text(dx - 38, 90, "мотор-\nредуктор", fontsize=8)
bar(dx - 27, dx + 27, *z["coupling"], "#ffd27f", "")
bx.text(dx + 30, 160, "муфта L090", fontsize=8)
bar(dx - 45, dx + 45, z["plate_mid"], z["plate_mid"] + 4, "#777", "")
bx.text(dx + 48, z["plate_mid"], "плита мотора\n+ UCFL нижний", fontsize=8)
bar(dx - 7, dx + 7, z["motor_face"], z["chain"] + 10, "#333", "")
bar(-7.5, 7.5, -35, z["crank"] + 10, "#333", "")
bar(-30, 30, -35, -2, "#5577aa", "FY 15 TF (под основанием)")
bar(-30, 30, z["deck"] + 5, z["deck"] + 30, "#5577aa", "")
bar(dx - 20, dx + 20, z["chain"] - 4, z["chain"] + 4, "b", ""); bar(-46, 46, z["chain"] - 4, z["chain"] + 4, "b", "30T + свободный ход")
bar(-50, 5, z["crank"], z["crank"] + 5, "g", "кривошип"); bar(-50, -42, z["crank"], z["spring"] + 5, "g", "палец пружины")
bx.plot([-50, -230], [z["spring"], z["spring"]], color="#d4b000", lw=8, alpha=.7); bx.text(-200, z["spring"] + 8, "пружина", fontsize=8)
bar(-230, -215, z["deck"], z["spring"] + 25, "r", "")
bx.axhline(z["cover_top"], color="grey", ls="--"); bx.text(-225, z["cover_top"] + 5, "верх кожуха ≈ 360", fontsize=8)
bar(70, 76, z["disc"][1], z["mag_top"], "#888", ""); bx.text(80, 380, "магазин\nдо z 420", fontsize=8)
bx.set_xlim(-260, 260); bx.set_ylim(-50, 440); bx.set_aspect("equal"); bx.grid(alpha=.3)
bx.set_title("Разрез по высоте (схематично)")
plt.tight_layout(); out = os.path.join(D, "layout_v5.png"); plt.savefig(out, dpi=110); print(out, "anchor", P["anchor"])
