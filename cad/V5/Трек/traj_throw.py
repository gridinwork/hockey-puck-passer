# Траектория выстрела по времени для анимации (та же модель, что sim_throw.py).
# Пишет traj_r<кривошип>.json: список [t, psi(рад), w, r_шайбы, rd, отпущена(0/1)], шаг 0,5 мс; после схода — ротор без шайбы до упора.
# Запуск: py -3.12 -I -X utf8 traj_throw.py [радиус_кривошипа_мм=40] [m=0.17]
import math, sys, json, os
k, F0, L0, D_ = 2.645e3, 42.258, 0.1905, 0.284     # стойка: ушко в 284 мм от вала (узел «Кривошип»)
rc = float(sys.argv[1]) / 1000 if len(sys.argv) > 1 else 0.038
m = float(sys.argv[2]) if len(sys.argv) > 2 else 0.17
I0 = 0.00358 + 0.0002
r0, r_tip = 0.1034, 0.138
mu_c, mu_w, mu_f, g = 0.30, 0.30, 0.30, 9.81
PSI_W = math.radians(100)
FR_BEAR = 0.15                              # трение подшипников и сальников, Н·м
# после схода пружина растягивается обратно и тормозит ротор; при ω = 0 стопор (CSK20) не даёт откатиться

def torque(psi):
    th = math.pi - psi
    L = math.sqrt(D_ ** 2 + rc ** 2 - 2 * D_ * rc * math.cos(th))
    return (F0 + k * (L - L0)) * D_ * rc * math.sin(th) / L

psi, w, r, rd, t, rel = math.radians(3), 0.0, r0, 0.0, 0.0, 0
dt, rec, nxt, out, info = 2e-6, 5e-4, 0.0, [], {}
while True:
    M = torque(psi) - FR_BEAR
    if not rel:
        a = (M - m * r * 2 * w * rd - (mu_f * m * g * r if w > 0 else 0)) / (I0 + m * r * r)
        if w <= 0 and a < 0: a = 0.0
        N = max(m * (a * r + 2 * w * rd) + mu_f * m * g, 0.0)
        if psi < PSI_W:
            rd = 0.0; rdd = 0.0; a -= mu_w * m * w * w * r * r / (I0 + m * r * r)
        else:
            drive, fr = w * w * r, mu_c * N / m
            rdd = drive - fr if (rd > 0 or drive > fr) else 0.0
            if rd <= 0 and rdd <= 0: rd = 0.0; rdd = 0.0
    else:
        a = M / I0; rdd = 0.0
    w += a * dt; psi += w * dt; rd += rdd * dt; r += rd * dt; t += dt
    if not rel and r >= r_tip:
        rel = 1; vt, vr = w * r, rd
        info.update(t_rel=t, psi_rel=psi, v=math.hypot(vt, vr), vt=vt, vr=vr, w_rel=w)
    if t >= nxt:
        out.append([round(t, 5), round(psi, 5), round(w, 3), round(r, 5), round(rd, 4), rel]); nxt += rec
    if rel and w <= 0: break
info.update(t_end=t, psi_end=psi, claw_stop=62 - 3 + math.degrees(psi), E_rel_rotor=0.5 * I0 * info['w_rel'] ** 2)
fn = os.path.join(os.path.dirname(os.path.abspath(__file__)), f"traj_r{int(rc*1000)}.json")
json.dump(dict(rc_mm=rc * 1000, m=m, info=info, rows=out), open(fn, "w", encoding="utf-8"))
print({k_: round(v, 4) for k_, v in info.items()}, "кадров", len(out), "->", fn)
