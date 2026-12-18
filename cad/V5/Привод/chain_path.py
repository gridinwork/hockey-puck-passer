# Путь роликовой цепи вокруг звёздочек и натяжной звёздочки (по делительным окружностям), обход против часовой.
# Окружность = (cx, cy, s): s > 0 — звёздочка внутри петли (цепь огибает против часовой), s < 0 — натяжитель снаружи петли.
import math

def tangent(c1, c2):
    """касательная от окружности c1 к c2 по ходу цепи: (p1, p2)"""
    (x1, y1, s1), (x2, y2, s2) = c1, c2
    dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L
    ca = (s1 - s2) / L; sa = math.sqrt(max(0.0, 1 - ca * ca))
    for sg in (1, -1):
        nx, ny = ux * ca - uy * sa * sg, uy * ca + ux * sa * sg          # единичная нормаль: n·d = s1 − s2
        p1 = (x1 + s1 * nx, y1 + s1 * ny); p2 = (x2 + s2 * nx, y2 + s2 * ny)
        tx, ty = p2[0] - p1[0], p2[1] - p1[1]
        if tx * ny - ty * nx < 0: return p1, p2                          # нормаль справа от хода цепи
    raise ValueError("нет касательной")

def path(circles, step=0.5):
    """circles — по ходу цепи. Возвращает (точки [(x, y)], длина)"""
    n = len(circles); tans = [tangent(circles[i], circles[(i + 1) % n]) for i in range(n)]
    pts = []; total = 0.0
    for i in range(n):
        p_in = tans[i - 1][1]; p_out = tans[i][0]; cx, cy, s = circles[i]; r = abs(s)
        a0 = math.atan2(p_in[1] - cy, p_in[0] - cx); a1 = math.atan2(p_out[1] - cy, p_out[0] - cx)
        if s > 0:
            while a1 <= a0: a1 += 2 * math.pi
        else:
            while a1 >= a0: a1 -= 2 * math.pi
        m = max(2, int(abs(a1 - a0) * r / step))
        for k in range(m):
            a = a0 + (a1 - a0) * k / m; pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        total += abs(a1 - a0) * r
        q0, q1 = tans[i]; seg = math.hypot(q1[0] - q0[0], q1[1] - q0[1]); m = max(2, int(seg / step))
        for k in range(m): pts.append((q0[0] + (q1[0] - q0[0]) * k / m, q0[1] + (q1[1] - q0[1]) * k / m))
        total += seg
    return pts, total

def at(pts, cum, s):
    """точка и угол касательной на расстоянии s вдоль пути (по замкнутому кругу)"""
    L = cum[-1]; s %= L
    lo, hi = 0, len(cum) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if cum[mid] <= s: lo = mid
        else: hi = mid
    a, b = pts[lo], pts[(lo + 1) % len(pts)]; seg = cum[lo + 1] - cum[lo] if lo + 1 < len(cum) else 1e-9
    t = (s - cum[lo]) / max(seg, 1e-9)
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), math.atan2(b[1] - a[1], b[0] - a[0])

def cumul(pts):
    c = [0.0]
    for i in range(1, len(pts) + 1):
        a, b = pts[i - 1], pts[i % len(pts)]; c.append(c[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    return c
