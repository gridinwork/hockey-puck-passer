# Подписи части «Работа» V5 (рецепт «Светлячок»). py -3.12 -I -X utf8 overlay_work.py <папка_кадров>
import os, sys, json
from PIL import Image, ImageDraw, ImageFont
R = sys.argv[1]; J = json.load(open(os.path.join(R, "frames.json"), encoding="utf-8"))
F = lambda s, b=False: ImageFont.truetype("C:/Windows/Fonts/" + ("arialbd.ttf" if b else "arial.ttf"), s)
st_all, info = J["state"], J["info"]; drop_f = {int(k): v for k, v in J["drop_f"].items()}
KMH = round(info["v"] * 3.6); N = len(st_all); RPMMAX = max(s.get("rpm_rot", 0) for s in st_all) or 1
NREAL = max(s["cyc"] for s in st_all)

def caption(s):
    g = s["seg"]; gap = s.get("gap", 0); c = s["cyc"]; k = c + 1
    if g == "intro": return ("Часть 5. Как работает машина",
                             "Мотор крутится всегда. Цепь крутит звёздочку 30T, а вал с диском двигает только её кулачок. Стенки и настил показаны прозрачными.")
    if g == "catch": return ("1. Звёздочка догоняет кривошип",
                             "Вал стоит — его держит стопор (зелёная подсветка). Красный кулачок звёздочки подходит к кулачку кривошипа.")
    if g == "cock":
        if s["f"] < drop_f[c]: return ("2. Взвод: кулачок толкает кривошип",
                                       "Мотор через цепь медленно поворачивает вал, пружина растягивается. Нагрузка на редуктор растёт плавно.")
        if s["f"] < drop_f[c] + 14: return ("3. Шайба падает из магазина", "Паз диска проходит под магазином — нижняя шайба падает на пол трека, остальные опускаются.")
        return ("4. Коготь ведёт шайбу вдоль стенки", "Красная подсветка — стенка держит шайбу снаружи, жёлтая — коготь толкает её. Пружина подходит к мёртвой точке.")
    if g == "dead": return ("5. Мёртвая точка → выстрел",
                            "Пружина перешла через ось вала и сама тянет кривошип вперёд — он уходит от кулачка звёздочки. Мотору ничего не передаётся.")
    if g == "fire":
        if s.get("brake"): return ("7. Торможение пружиной и стопор",
                                   f"Пружина тормозит вал, назад его держит стопор CSK20, а не редуктор. Кулачки разошлись на {gap:.0f}°.")
        if s.get("rel"): return (f"6. Сход шайбы — {s.get('kmh', 0):.0f} км/ч", "Шайба уходит в канал выхода вперёд. Вал быстрый, звёздочка и мотор — всё те же 12 / 3000 об/мин.")
        return ("6. Выстрел: пружина разгоняет вал и диск", f"Вал {s.get('rpm_rot', 0):.0f} об/мин, коготь разгоняет шайбу по стенке.")
    if g == "end": return ("Цикл закончен", "Вал снова стоит на стопоре, звёздочка отстала и начинает догонять. Дальше — то же в реальном времени.")
    if g == "final": return ("Итог: цикл 5 с — 12 шайб в минуту",
                             f"Шайбы {', '.join(str(i + 1) for i in range(NREAL + 1))} вылетели по очереди, в магазине осталось {5 - NREAL}. Подсветка: стенка, коготь, стопор.")
    sub = {"rhead": "вал на стопоре", "rcatch": "звёздочка догоняет", "rcock": "взвод" if s["f"] < drop_f.get(c, 10**9) else "шайба на треке, взвод",
           "rfire": "выстрел"}[g]
    return (f"Реальное время: шайба № {k} — {sub}", "Догон ≈ 1 с, взвод ≈ 4 с, выстрел 0,15 с. Шайба: магазин → пол трека → вдоль стенки → канал → выход вперёд.")

def leader(d, xy, txt, at, col):
    if at is None or xy is None: return
    at = (min(max(at[0], 5), 1275), max(at[1], 95))
    f = F(17, True); w = d.textlength(txt, font=f); x, y = xy
    d.line([at, (x + w / 2, y + 12)], fill=col, width=2); d.ellipse([at[0] - 4, at[1] - 4, at[0] + 4, at[1] + 4], fill=col)
    d.rounded_rectangle([x - 6, y - 3, x + w + 6, y + 25], 6, fill=(255, 255, 255), outline=col, width=2); d.text((x, y), txt, font=f, fill=col)

POS = {"drive": dict(motor=(20, 640), coupling=(20, 560), s12=(20, 300), chain=(20, 220), idler=(440, 100), dogs=(250, 100), bs=(20, 380), spring=(660, 100)),
       "over6": dict(motor=(560, 640), coupling=(380, 600), s12=(790, 335), chain=(20, 220), idler=(700, 170), dogs=(250, 100), bs=(20, 300), mag=(20, 420), spring=(500, 100))}
NAMES = dict(motor="Мотор-редуктор", coupling="Муфта L090", s12="Звёздочка 12T", chain="Цепь #35", idler="Натяжитель (пружина)",
             dogs="Кулачки", bs="Стопор вала", spring="Пружина", mag="Магазин")
COL = dict(motor=(40, 70, 160), coupling=(200, 110, 20), s12=(90, 90, 100), chain=(60, 60, 70), idler=(140, 40, 160), dogs=(200, 30, 30),
           bs=(20, 140, 60), spring=(170, 130, 0), mag=(90, 90, 100))

def panel(d, s):
    x0, y0, w = 930, 82, 345
    d.rounded_rectangle([x0, y0, x0 + w, y0 + 372], 10, fill=(255, 255, 255, 235), outline=(150, 150, 160), width=2)
    rows = [("Мотор", "3000 об/мин", (40, 70, 160)), ("Звёздочка 30T (цепь)", "12 об/мин", (90, 90, 100)),
            ("Вал + кривошип + диск", f"{s.get('rpm_rot', 0):.0f} об/мин", (200, 90, 0) if s.get("rpm_rot", 0) > 13 else (60, 60, 60))]
    for i, (a, b, c) in enumerate(rows):
        d.text((x0 + 12, y0 + 10 + 34 * i), a, font=F(17), fill=(40, 40, 50)); d.text((x0 + w - 12 - d.textlength(b, font=F(19, True)), y0 + 8 + 34 * i), b, font=F(19, True), fill=c)
    M = s.get("M_gb", 0); yb = y0 + 118
    d.text((x0 + 12, yb), "Момент на выходе редуктора", font=F(17), fill=(40, 40, 50))
    d.rectangle([x0 + 12, yb + 26, x0 + w - 12, yb + 46], outline=(120, 120, 130), width=1)
    frac = min(1.0, M / 8.0); col = (40, 160, 70) if frac < 0.8 else (230, 140, 0)
    d.rectangle([x0 + 13, yb + 27, x0 + 13 + (w - 26) * frac, yb + 45], fill=col)
    d.text((x0 + 12, yb + 50), f"{M:.1f} Н·м  (номинал 8)", font=F(17, True), fill=col)
    gap = s.get("gap", 0); yg = yb + 82
    if s["seg"] in ("fire", "end"): d.text((x0 + 12, yg), f"Кулачки: расходятся, {max(gap, 0):.0f}°", font=F(17, True), fill=(220, 110, 0))
    elif gap < 0.5: d.text((x0 + 12, yg), "Кулачки: ПРИЖАТЫ — мотор ведёт вал", font=F(17, True), fill=(40, 150, 60))
    else: d.text((x0 + 12, yg), f"Кулачки: разошлись на {gap:.0f}°", font=F(17, True), fill=(220, 110, 0))
    # мини-график: обороты вала и звёздочки по всему ролику
    gx0, gy0, gw, gh = x0 + 12, yg + 32, w - 24, 112
    d.rectangle([gx0, gy0, gx0 + gw, gy0 + gh], outline=(160, 160, 170))
    d.text((gx0 + 4, gy0 + 2), "об/мин: вал (оранж.) и звёздочка (серая)", font=F(13), fill=(70, 70, 80))
    pts_r = [(gx0 + gw * i / (N - 1), gy0 + gh - 4 - (gh - 22) * st_all[i].get("rpm_rot", 0) / RPMMAX) for i in range(N)]
    pts_s = [(gx0 + gw * i / (N - 1), gy0 + gh - 4 - (gh - 22) * 12 / RPMMAX) for i in range(N)]
    d.line(pts_s, fill=(120, 120, 130), width=2); d.line(pts_r, fill=(230, 120, 0), width=2)
    cx = gx0 + gw * st_all.index(s) / (N - 1); d.line([(cx, gy0), (cx, gy0 + gh)], fill=(200, 30, 30), width=2)

for s in st_all: s["gap"] = max(0.0, s.get("gap", 0))
POSW = {"A": dict(motor=(560, 640), coupling=(380, 600), s12=(790, 335), chain=(20, 220), idler=(700, 170), dogs=(250, 100), bs=(20, 300), mag=(20, 420), spring=(500, 100)),
        "B": dict(motor=(20, 640), coupling=(20, 560), s12=(20, 300), chain=(20, 220), idler=(440, 100), dogs=(250, 100), bs=(20, 380), spring=(660, 100)),
        "C": dict(mag=(20, 300), dogs=(250, 100), bs=(20, 200), spring=(560, 100), channel=(20, 560), puck=(400, 620)),
        "D": dict(mag=(700, 120), channel=(20, 560), puck=(400, 640))}
NAMES.update(channel="Канал выхода", puck="Шайба")
COL.update(channel=(30, 100, 60), puck=(20, 20, 25))
src = os.path.join(R, "work"); dst = os.path.join(R, "work_txt"); os.makedirs(dst, exist_ok=True)
for s in st_all:
    fn = os.path.join(src, f"{s['f']:04d}.png")
    if not os.path.exists(fn): continue
    im = Image.open(fn).convert("RGB"); d = ImageDraw.Draw(im, "RGBA")
    t1, t2 = caption(s)
    d.rectangle([0, 0, 1280, 76], fill=(255, 255, 255, 232))
    d.text((16, 6), t1, font=F(27, True), fill=(15, 20, 40)); d.text((16, 44), t2, font=F(17), fill=(30, 30, 40))
    if not s.get("cam_moving"):
        px = s.get("px", {})
        for k, xy in POSW[s["cam"]].items():
            if k == "puck" and (not s.get("dropped") or s.get("pm_hide") or s["seg"] in ("intro", "rhead", "catch", "rcatch")): continue
            if k in px: leader(d, xy, NAMES[k], tuple(px[k]), COL[k])
    panel(d, s)
    lines = []
    if s.get("scale"): lines.append((s["scale"], (200, 20, 20) if "ЗАМЕДЛ" in s["scale"] else (40, 40, 40)))
    if "t_ms" in s and s["seg"] == "fire": lines.append((f"t = {s['t_ms']:.0f} мс от выстрела", (40, 40, 40)))
    if s.get("kmh") and s["seg"] in ("fire", "end", "rfire"): lines.append((f"шайба {s['kmh']:.0f} км/ч", (20, 120, 40)))
    lines.append((f"шайба № {s['cyc'] + 1} из 6 в магазине", (60, 60, 70)))
    h = 12 + 30 * len(lines); d.rectangle([1280 - 340, 720 - h, 1280, 720], fill=(255, 255, 255, 225))
    for i, (tx, c) in enumerate(lines): d.text((1280 - 328, 720 - h + 6 + 30 * i), tx, font=F(21, True), fill=c)
    ph = "ВЫСТРЕЛ" if s["seg"] in ("fire", "rfire", "dead") else "РАБОТА"
    w = d.textlength(ph, font=F(22, True)); d.rounded_rectangle([12, 672, 12 + w + 24, 710], 10, fill=(200, 90, 0) if ph == "ВЫСТРЕЛ" else (30, 90, 190))
    d.text((24, 677), ph, font=F(22, True), fill=(255, 255, 255))
    im.save(os.path.join(dst, f"{s['f']:04d}.png"))
print("OK", len(st_all))
