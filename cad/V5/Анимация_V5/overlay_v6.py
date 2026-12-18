# Подписи и счётчики ролика V6 «как работает привод и спуск». py -3.12 -I -X utf8 overlay_v6.py <папка_кадров>
import os, sys, json
from PIL import Image, ImageDraw, ImageFont
R = sys.argv[1]; J = json.load(open(os.path.join(R, "frames.json"), encoding="utf-8"))
F = lambda s, b=False: ImageFont.truetype("C:/Windows/Fonts/" + ("arialbd.ttf" if b else "arial.ttf"), s)
st_all, drop_f, info = J["state"], J["drop_f"], J["info"]
KMH = round(info["v"] * 3.6); STOP = round(info["claw_stop"])
N = len(st_all); RPMMAX = max(s.get("rpm_rot", 0) for s in st_all)

def caption(s):
    g = s["seg"]; gap = s.get("gap", 0)
    if g == "intro": return ("Мотор крутится всегда, с одной скоростью",
                             "Мотор → редуктор 100:1 → муфта → звёздочка 12T → цепь → звёздочка 30T. Звёздочка 30T сидит на валу на подшипнике — вал толкает только её кулачок.")
    if g == "catch": return ("Звёздочка догоняет кривошип",
                             "Цепь крутит звёздочку 30T (12 об/мин), вал стоит — его держит стопор. Красный кулачок звёздочки подходит к кулачку кривошипа.")
    if g == "cock":
        if s["f"] < drop_f: return ("Взвод: кулачок толкает кривошип",
                                    "Мотор через цепь и кулачок медленно крутит вал, пружина растягивается. Нагрузка на редуктор растёт плавно.")
        if s["f"] < drop_f + 14: return ("Захват шайбы", "Паз диска проходит под магазином — нижняя шайба падает на пол трека.")
        return ("Взвод продолжается", "Коготь ведёт шайбу по кругу, стенка держит снаружи. Пружина подходит к мёртвой точке, момент на редукторе — максимальный.")
    if g == "dead": return ("Мёртвая точка → ВЫСТРЕЛ",
                            "Пружина перешла через ось вала и сама тянет кривошип вперёд — он УХОДИТ от кулачка звёздочки. Мотору и редуктору ничего не передаётся.")
    if g == "end": return ("Итог",
                           "Мотор всё время крутится ровно. Редуктор нагружен только плавным взводом (≤ 6 Н·м из 8). Рывок пружины получают только вал и диск.")
    if s.get("brake"): return ("Торможение пружиной",
                               f"Пружина растягивается обратно и тормозит вал. Назад его держит стопор на валу, а не редуктор. Кулачки разошлись на {gap:.0f}°.")
    if s.get("rel"): return (f"Сход шайбы — {s.get('kmh', 0):.0f} км/ч",
                             f"Вал {s.get('rpm_rot', 0):.0f} об/мин, а звёздочка и мотор — всё те же 12 / 3000 об/мин. Кулачки разошлись на {gap:.0f}°.")
    return ("Выстрел: вал разгоняет пружина",
            f"Вал и диск — {s.get('rpm_rot', 0):.0f} об/мин; звёздочка 30T и мотор — как были, 12 / 3000 об/мин. Кулачки разошлись на {gap:.0f}°.")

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

for s in st_all:
    if s["seg"] == "dead": s["rpm_rot"] = 12.0
    s["gap"] = max(0.0, s.get("gap", 0))
for cam in ("drive", "over6"):
    src = os.path.join(R, cam)
    if not os.path.isdir(src): continue
    dst = os.path.join(R, cam + "_txt"); os.makedirs(dst, exist_ok=True)
    for s in st_all:
        fn = os.path.join(src, f"{s['f']:04d}.png")
        if not os.path.exists(fn): continue
        im = Image.open(fn).convert("RGB"); d = ImageDraw.Draw(im, "RGBA")
        t1, t2 = caption(s)
        d.rectangle([0, 0, 1280, 76], fill=(255, 255, 255, 232))
        d.text((16, 6), t1, font=F(27, True), fill=(15, 20, 40)); d.text((16, 44), t2, font=F(17), fill=(30, 30, 40))
        px = s["px"][cam]
        for k, xy in POS[cam].items():
            if k in px: leader(d, xy, NAMES[k], tuple(px[k]), COL[k])
        panel(d, s)
        lines = []
        if s.get("scale"): lines.append((s["scale"], (200, 20, 20) if "ЗАМЕДЛ" in s["scale"] else (40, 40, 40)))
        if "t_ms" in s: lines.append((f"t = {s['t_ms']:.0f} мс от выстрела", (40, 40, 40)))
        if s.get("kmh") and s["seg"] in ("fire", "end"): lines.append((f"шайба {s['kmh']:.0f} км/ч", (20, 120, 40)))
        if lines:
            h = 12 + 30 * len(lines); d.rectangle([1280 - 330, 720 - h, 1280, 720], fill=(255, 255, 255, 225))
            for i, (tx, c) in enumerate(lines): d.text((1280 - 318, 720 - h + 6 + 30 * i), tx, font=F(21, True), fill=c)
        im.save(os.path.join(dst, f"{s['f']:04d}.png"))
    print(cam, "OK")
