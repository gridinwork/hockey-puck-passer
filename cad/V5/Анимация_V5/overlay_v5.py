# Подписи на кадрах ролика V5. py -3.12 -I -X utf8 overlay_v5.py <папка_кадров>  ->  <папка>/<камера>_txt/####.png
import os, sys, json
from PIL import Image, ImageDraw, ImageFont
R = sys.argv[1]; J = json.load(open(os.path.join(R, "frames.json"), encoding="utf-8"))
F = lambda s, b=False: ImageFont.truetype("C:/Windows/Fonts/" + ("arialbd.ttf" if b else "arial.ttf"), s)
st_all, drop_f, info = J["state"], J["drop_f"], J["info"]
KMH = round(info["v"] * 3.6); STOP = round(info["claw_stop"])

def caption(s):
    g = s["seg"]
    if g == "intro": return ("Покой после прошлого выстрела", f"Ротор стоит на {STOP}° — его держит стопор (зелёный, обгонная муфта CSK20). В пружине осталось ~8 Дж от прошлого выстрела.")
    if g == "catch": return ("Звёздочка догоняет кривошип", "Мотор крутит звёздочку 12 об/мин. Её красный кулачок подходит к кулачку кривошипа сзади.")
    if g == "cock":
        if s["f"] < drop_f: return ("Взвод", "Кулачок звёздочки толкает кривошип, пружина растягивается. Паз диска подходит под магазин.")
        if s["f"] < drop_f + 14: return ("Захват шайбы", "Паз под магазином (55°): нижняя шайба падает на пол трека, стопка опускается на неё.")
        return ("Шайба в пазу, взвод продолжается", "Жёлтый коготь толкает шайбу, красная стенка держит её снаружи. Пружина подходит к мёртвой точке.")
    if g == "dead": return ("Мёртвая точка — ВЫСТРЕЛ", "Пружина перешла через ось вала: кривошип уходит вперёд от кулачка звёздочки. Цепь и мотор дальше не участвуют.")
    if g == "end": return (f"Стоп на {STOP}°", f"Ротор остановлен пружиной, стопор держит его. Шайба ушла вперёд, ~{KMH} км/ч (кривошип 38 мм, без потерь). Цикл 5 с.")
    if s.get("brake"): return ("Торможение пружиной", f"Пружина растягивается обратно и тормозит ротор ({abs(s.get('rpm', 0)):.0f} об/мин). Энергия не теряется — остаётся в пружине.")
    if s.get("rel"): return ("Сход шайбы", f"Шайба сошла с конца когтя и летит прямо вперёд в канал: {s.get('kmh', 0):.0f} км/ч.")
    if s.get("wall"): return ("Разгон", f"Пружина крутит вал и диск ({s.get('rpm', 0):.0f} об/мин). Стенка держит шайбу, коготь толкает. Звёздочка осталась позади.")
    return ("Праща", "Стенка кончилась (оранжевая метка): шайба скользит по стальному когтю наружу.")

def leader(d, xy, txt, at, col):
    if at is None or xy is None: return
    at = (min(max(at[0], 5), 1275), max(at[1], 95))
    f = F(18, True); w = d.textlength(txt, font=f); x, y = xy
    d.line([at, (x + w / 2, y + 12)], fill=col, width=2); d.ellipse([at[0] - 4, at[1] - 4, at[0] + 4, at[1] + 4], fill=col)
    d.rounded_rectangle([x - 6, y - 3, x + w + 6, y + 26], 6, fill=(255, 255, 255), outline=col, width=2); d.text((x, y), txt, font=f, fill=col)

POS = {"over": dict(mag=(1040, 110), wall_end=(40, 520), channel=(40, 600), eye=(40, 170), bs=(860, 300), dogs=(860, 170), spring=(380, 110)),
       "top": dict(mag=(1010, 110), wall_end=(40, 330), channel=(500, 640), eye=(40, 520), bs=(1010, 260), dogs=(1010, 190), spring=(40, 430)),
       "crank": dict(mag=None, wall_end=None, channel=None, eye=None, bs=(560, 610), dogs=(700, 120), spring=(300, 110))}
NAMES = dict(mag="Магазин", wall_end="Конец стенки 186°", channel="Канал выхода", eye="Стойка пружины (винт натяжения)",
             bs="Стопор: не даёт откатиться", dogs="Кулачки: звёздочка толкает кривошип", spring="Пружина LE 177N")
COL = dict(mag=(90, 90, 100), wall_end=(220, 110, 0), channel=(30, 90, 170), eye=(90, 90, 100), bs=(20, 140, 60), dogs=(200, 30, 30), spring=(170, 130, 0))
for cam in ("over", "top", "crank"):
    src = os.path.join(R, cam)
    if not os.path.isdir(src): continue
    dst = os.path.join(R, cam + "_txt"); os.makedirs(dst, exist_ok=True)
    for s in st_all:
        fn = os.path.join(src, f"{s['f']:04d}.png")
        if not os.path.exists(fn): continue
        im = Image.open(fn).convert("RGB"); d = ImageDraw.Draw(im, "RGBA")
        t1, t2 = caption(s)
        d.rectangle([0, 0, 1280, 74], fill=(255, 255, 255, 228))
        d.text((16, 8), t1, font=F(28, True), fill=(15, 20, 40)); d.text((16, 45), t2, font=F(19), fill=(30, 30, 40))
        px = s["px"][cam]
        for k, xy in POS[cam].items(): leader(d, xy, NAMES[k], tuple(px[k]) if xy else None, COL[k])
        lines = []
        if s.get("scale"): lines.append((s["scale"], (200, 20, 20) if "ЗАМЕДЛ" in s["scale"] else (40, 40, 40)))
        if "t_ms" in s: lines.append((f"t = {s['t_ms']:.0f} мс от выстрела", (40, 40, 40)))
        if s.get("kmh") and s["seg"] in ("fire", "end"): lines.append((f"шайба {s['kmh']:.0f} км/ч", (20, 120, 40)))
        lines.append((f"пружина {s.get('L_spring', 0):.0f} мм", (150, 110, 0)))
        h = 12 + 30 * len(lines); d.rectangle([0, 720 - h, 400, 720], fill=(255, 255, 255, 222))
        for i, (tx, c) in enumerate(lines): d.text((14, 720 - h + 6 + 30 * i), tx, font=F(21, True), fill=c)
        lg = [((220, 30, 30), "стенка держит шайбу"), ((240, 200, 0), "коготь толкает"), ((30, 200, 80), "стопор держит"),
              ((210, 40, 40), "кулачок звёздочки"), ((30, 170, 60), "скорость шайбы"), ((220, 30, 120), "след шайбы")]
        x0, y0 = 1040, 720 - 27 * len(lg) - 10
        d.rectangle([x0 - 10, y0 - 6, 1280, 720], fill=(255, 255, 255, 222))
        for i, (c, tx) in enumerate(lg):
            d.rectangle([x0, y0 + 27 * i + 4, x0 + 20, y0 + 27 * i + 19], fill=c); d.text((x0 + 28, y0 + 27 * i), tx, font=F(17), fill=(30, 30, 30))
        im.save(os.path.join(dst, f"{s['f']:04d}.png"))
    print(cam, "OK")
