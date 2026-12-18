# Подписи на кадрах ролика (PIL): фаза, масштаб времени, скорость, легенда, выноски к препятствиям.
# py -3.12 -I -X utf8 anim_overlay.py <папка_кадров>   ->  <папка>/<камера>_txt/####.png
import os, sys, json
from PIL import Image, ImageDraw, ImageFont
R = sys.argv[1]; J = json.load(open(os.path.join(R, "frames.json"), encoding="utf-8"))
F = lambda s, b=False: ImageFont.truetype("C:/Windows/Fonts/" + ("arialbd.ttf" if b else "arial.ttf"), s)
st_all, drop_f, info = J["state"], J["drop_f"], J["info"]
KMH = round(info["v"] * 3.6)

def caption(s):
    seg = s["seg"]
    if seg == "intro": return ("Исходное положение", "Ротор стоит на упоре, паз диска пустой. Стопка шайб лежит на диске (пластина под магазином).")
    if seg == "cock":
        if drop_f is None or s["f"] < drop_f: return ("Взвод (мотор, 12 об/мин)", "Мотор через цепь медленно крутит диск и растягивает пружину. Паз подходит под магазин.")
        if s["f"] < drop_f + 14: return ("Захват шайбы", "Паз под магазином: нижняя шайба падает на пол трека (22 мм). Стопка опускается на неё.")
        return ("Шайба в пазу", "Жёлтый коготь (сталь) толкает шайбу по кругу, красная стенка держит её снаружи. Следующая шайба ложится на диск.")
    if seg == "dead": return ("Мёртвая точка пружины — ВЫСТРЕЛ", "Свободный ход отпускает вал: дальше диск крутит только пружина.")
    if s.get("stop"): return ("Упор (коготь на 250°)", f"Ротор останавливает упор с демпфером: гасит ~{info['E_hit']:.0f} Дж. Паз не доходит до магазина.")
    if seg == "end": return ("Итог", f"Шайба ушла вперёд, ~{KMH} км/ч (кривошип 40 мм, расчёт без потерь). Следующий цикл — через 5 с.")
    if s.get("wall"): return ("Разгон", "Пружина разгоняет диск. Стенка держит шайбу снаружи, коготь толкает её по кругу.")
    if not s.get("rel"): return ("Праща", "Стенка кончилась (оранжевая метка): шайба скользит по стальному когтю наружу.")
    return ("Сход шайбы", f"Шайба сошла с конца когтя и летит прямо вперёд в канал: {s.get('kmh', 0):.0f} км/ч.")

def leader(d, xy, txt, at, col):
    if at is None: return
    at = (min(max(at[0], 5), 1275), max(at[1], 95))          # точка за кадром — прижать к краю под шапкой
    f = F(19, True); w = d.textlength(txt, font=f); x, y = xy
    d.line([at, (x + w / 2, y + 12)], fill=col, width=2); d.ellipse([at[0] - 4, at[1] - 4, at[0] + 4, at[1] + 4], fill=col)
    d.rounded_rectangle([x - 6, y - 3, x + w + 6, y + 27], 6, fill=(255, 255, 255), outline=col, width=2); d.text((x, y), txt, font=f, fill=col)

POS = {"top": dict(mag=(1000, 210), wall_end=(70, 330), channel=(560, 612), puck=None),
       "persp": dict(mag=(930, 110), wall_end=(60, 250), channel=(1000, 560), puck=None)}
for cam in ("top", "persp"):
    src = os.path.join(R, cam)
    if not os.path.isdir(src): continue
    dst = os.path.join(R, cam + "_txt"); os.makedirs(dst, exist_ok=True)
    for s in st_all:
        fn = os.path.join(src, f"{s['f']:04d}.png")
        if not os.path.exists(fn): continue
        im = Image.open(fn).convert("RGB"); d = ImageDraw.Draw(im, "RGBA")
        t1, t2 = caption(s)
        d.rectangle([0, 0, 1280, 74], fill=(255, 255, 255, 225))
        d.text((16, 8), t1, font=F(28, True), fill=(15, 20, 40)); d.text((16, 44), t2, font=F(20), fill=(30, 30, 40))
        px = s["px"][cam]
        leader(d, POS[cam]["mag"], "Магазин", tuple(px["mag"]), (90, 90, 100))
        leader(d, POS[cam]["wall_end"], "Конец стенки 186°", tuple(px["wall_end"]), (220, 110, 0))
        leader(d, POS[cam]["channel"], "Канал выхода (вперёд)", tuple(px["channel"]), (30, 90, 170))
        # нижний блок: масштаб времени, время выстрела, скорость
        lines = []
        if s.get("scale"): lines.append((s["scale"], (200, 20, 20) if "ЗАМЕДЛ" in s["scale"] else (40, 40, 40)))
        if "t_ms" in s: lines.append((f"t = {s['t_ms']:.0f} мс от выстрела", (40, 40, 40)))
        if s.get("kmh") and s["seg"] in ("fire", "end"): lines.append((f"скорость шайбы {s['kmh']:.0f} км/ч", (20, 120, 40)))
        if lines:
            h = 12 + 30 * len(lines); d.rectangle([0, 720 - h, 420, 720], fill=(255, 255, 255, 220))
            for i, (tx, c) in enumerate(lines): d.text((14, 720 - h + 6 + 30 * i), tx, font=F(22, True), fill=c)
        # легенда
        lg = [((220, 30, 30), "стенка держит шайбу"), ((240, 200, 0), "коготь (сталь) толкает"), ((30, 170, 60), "скорость шайбы"), ((220, 30, 120), "след шайбы")]
        x0, y0 = 1010, 720 - 30 * len(lg) - 10
        d.rectangle([x0 - 10, y0 - 6, 1280, 720], fill=(255, 255, 255, 220))
        for i, (c, tx) in enumerate(lg):
            d.rectangle([x0, y0 + 30 * i + 4, x0 + 22, y0 + 30 * i + 20], fill=c); d.text((x0 + 30, y0 + 30 * i), tx, font=F(18), fill=(30, 30, 30))
        im.save(os.path.join(dst, f"{s['f']:04d}.png"))
    print(cam, "OK")
