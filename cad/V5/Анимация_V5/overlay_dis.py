# Подписи роликов разборки/сборки V5. py -3.12 -I -X utf8 overlay_dis.py <папка_кадров>
# raw/#####.png + frames.json -> p1/, p2/, ... (кадры по частям, нумерация с 0001)
import os, sys, json
from PIL import Image, ImageDraw, ImageFont
R = sys.argv[1]; J = json.load(open(os.path.join(R, "frames.json"), encoding="utf-8"))
F = lambda s, b=False: ImageFont.truetype("C:/Windows/Fonts/" + ("arialbd.ttf" if b else "arial.ttf"), s)
PH = dict(intro=("ВНАЧАЛЕ", (90, 90, 100)), dis=("РАЗБОРКА", (200, 40, 30)), serv=("ОБСЛУЖИВАНИЕ", (30, 90, 190)),
          asm=("СБОРКА", (30, 140, 60)), end=("ГОТОВО", (30, 140, 60)))
LEG = [("печать PETG", (242, 133, 31)), ("сталь", (82, 89, 107)), ("покупное", (51, 102, 191)), ("крепёж", (13, 191, 242))]
fixed = {}
def label_pos(key, at):
    if key not in fixed:   # подпись ставится рядом с деталью в начале шага и дальше не прыгает
        x = at[0] + 70 if at[0] < 900 else at[0] - 330; y = at[1] - 90
        fixed[key] = (min(max(x, 10), 950), min(max(y, 100), 600))
    return fixed[key]
cnt = {}
for fr in J["frames"]:
    src = os.path.join(R, "raw", f"{fr['f']:05d}.png")
    if not os.path.exists(src): continue
    im = Image.open(src).convert("RGB"); d = ImageDraw.Draw(im, "RGBA")
    d.rectangle([0, 0, 1280, 80], fill=(255, 255, 255, 235))
    d.text((16, 6), fr["t1"], font=F(28, True), fill=(15, 20, 40)); d.text((16, 46), fr["t2"], font=F(18), fill=(35, 35, 45))
    # часть / фаза / шаг
    ph, col = PH[fr["ph"]]
    badge = f"Часть {fr['part'] + 1}/{fr['nparts']}: {fr['ptitle']}"
    w = d.textlength(badge, font=F(18, True)); d.rounded_rectangle([1270 - w - 20, 92, 1270, 124], 8, fill=(255, 255, 255, 230), outline=(150, 150, 160), width=2)
    d.text((1270 - w - 10, 97), badge, font=F(18, True), fill=(40, 40, 50))
    st = ph + (f"  шаг {fr['k'] + 1} из {fr['n']}" if fr["ph"] in ("dis", "asm") else "")
    w = d.textlength(st, font=F(22, True)); d.rounded_rectangle([12, 672, 12 + w + 24, 710], 10, fill=col); d.text((24, 677), st, font=F(22, True), fill=(255, 255, 255))
    x = 1270
    for t, c in reversed(LEG):
        tw = d.textlength(t, font=F(15)); x -= tw + 30; d.rectangle([x, 686, x + 14, 700], fill=c); d.text((x + 19, 684), t, font=F(15), fill=(40, 40, 50))
    if fr.get("lab"):
        txt, at = fr["lab"]; at = (min(max(at[0], 5), 1275), min(max(at[1], 85), 715))
        x, y = label_pos((fr["part"], fr["ph"], fr["k"]), at); f = F(19, True); tw = d.textlength(txt, font=f)
        d.line([at, (x + tw / 2, y + 26)], fill=col, width=3); d.ellipse([at[0] - 5, at[1] - 5, at[0] + 5, at[1] + 5], fill=col)
        d.rounded_rectangle([x - 8, y - 4, x + tw + 8, y + 28], 7, fill=(255, 255, 255, 240), outline=col, width=3); d.text((x, y), txt, font=f, fill=col)
    p = fr["part"] + 1; od = os.path.join(R, f"p{p}"); os.makedirs(od, exist_ok=True); cnt[p] = cnt.get(p, 0) + 1
    im.save(os.path.join(od, f"{cnt[p]:04d}.png"))
print("OK", cnt)
