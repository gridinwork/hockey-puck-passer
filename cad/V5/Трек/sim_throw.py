# Модель броска: пружина через кривошип разгоняет ротор (диск + крестовина), шайба лежит в пазу у когтя.
# Стенка трека держит шайбу на радиусе r0, пока угол ротора < psi_w; дальше стенка уходит, шайба скользит по когтю наружу
# (центробежная сила) и сходит с конца когтя. Ищем psi_w, при котором скорость схода максимальна, и угол/направление схода.
# Запуск: py -3.12 -I -X utf8 sim_throw.py [m_шайбы] [радиус_кривошипа]
import math, sys, json, os
k, F0, L0 = 2.645e3, 42.258, 0.1905          # Lee LE 177N 06 M (Н/м, Н, м)
D_ = 0.284
m = float(sys.argv[1]) if len(sys.argv) > 1 else 0.17
rc = float(sys.argv[2]) / 1000 if len(sys.argv) > 2 else 0.050
I0 = 0.00367 + 0.0002                         # ротор: диск+крестовина (gen_disc) + кривошип, вал, свободный ход
r0, r_tip = 0.1035, 0.138                     # центр шайбы у стенки; конец стального когтя
mu_c, mu_w, mu_f, g = 0.30, 0.30, 0.30, 9.81  # трение шайбы: коготь (сталь), стенка (PETG), пол

def torque(psi):
    th = math.pi - psi                         # угол кривошипа от положения L_min
    L = math.sqrt(D_ ** 2 + rc ** 2 - 2 * D_ * rc * math.cos(th))
    F = F0 + k * (L - L0)
    return F * D_ * rc * math.sin(th) / L      # момент разгона ротора

def run(psi_w, dt=2e-6):
    psi, w, r, rd, t = math.radians(3), 0.0, r0, 0.0, 0.0   # старт чуть за мёртвой точкой
    E_loss = 0.0
    while psi < math.radians(260):
        M = torque(psi) if psi < math.pi else torque(psi)   # после L_min пружина тормозит (знак sin меняется)
        wall = psi < psi_w
        # шайба: тангенциальная сила когтя N = m(α r + 2 ω ṙ) + трение о пол
        # ротор: (I) α = M - N r  ->  с N = m(α r + 2ωṙ) + mu_f m g
        a = (M - m * r * (2 * w * rd) - (mu_f * m * g * r if w > 0 else 0)) / (I0 + m * r * r)
        if w <= 0 and a < 0: a = 0.0
        N = max(m * (a * r + 2 * w * rd) + mu_f * m * g, 0.0)
        if wall:
            Nw = m * w * w * r                 # стенка держит центробежную
            rdd = 0.0; rd = 0.0
            # трение о стенку тормозит шайбу по касательной -> добавочный момент на ротор
            a -= mu_w * Nw * r / (I0 + m * r * r)
            E_loss += mu_w * Nw * w * r * dt
        else:
            drive, fr = w * w * r, mu_c * N / m        # трение только мешает скольжению, само шайбу не двигает
            rdd = drive - fr if (rd > 0 or drive > fr) else 0.0
            if rd <= 0 and rdd <= 0: rd = 0.0; rdd = 0.0
        w += a * dt; psi += w * dt; rd += rdd * dt; r += rd * dt; t += dt
        if not (psi == psi) or w < 0: return None
        if r >= r_tip:
            vt, vr = w * r, rd
            v = math.hypot(vt, vr); ang = math.degrees(math.atan2(vr, vt))
            return dict(psi_w=round(math.degrees(psi_w)), psi_exit=round(math.degrees(psi), 1), v=round(v, 2), kmh=round(v * 3.6, 1),
                        vt=round(vt, 2), vr=round(vr, 2), dev_deg=round(ang, 1), w=round(w, 1), rpm=round(w * 30 / math.pi),
                        E_rotor=round(0.5 * I0 * w * w, 1), E_puck=round(0.5 * m * v * v, 1), E_wall=round(E_loss, 1), t_ms=round(t * 1000, 1))
    return None

best = None
for pw in range(0, 200, 10):
    res = run(math.radians(pw))
    if res:
        print(res)
        if best is None or res["v"] > best["v"]: best = res
print("ЛУЧШЕЕ:", best)
json.dump(dict(m=m, rc_mm=rc * 1000, best=best), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"sim_m{int(m*1000)}_r{int(rc*1000)}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
