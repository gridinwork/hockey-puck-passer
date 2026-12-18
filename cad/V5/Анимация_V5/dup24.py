# Кадры 12 к/с -> 24 к/с жёсткими ссылками (каждый кадр дважды). py -3.12 -I dup24.py <выход> <папка1> [<папка2> ...]
import os, sys
out = sys.argv[1]; os.makedirs(out, exist_ok=True); k = 0
for d in sys.argv[2:]:
    for f in sorted(x for x in os.listdir(d) if x.endswith(".png")):
        for _ in range(2):
            k += 1; dst = os.path.join(out, f"{k:05d}.png")
            if not os.path.exists(dst): os.link(os.path.join(d, f), dst)
print("OK", k)
