"""第 5 章 基于采样的运动规划。其余图由本章互动图或页面里已有的重画演示。
颜色沿用本章：灰 = Cobs，绿 = 解路径，蓝 = qI 树。"""
import math, random
from bf import Fig, Map, polar


def fig_5_6():
    f = Fig(600, 260)
    # (a) 把正方体每个面上的 Sukharev 网格「提升」到球面上（正投影，只画朝向读者的半球）
    c, R = (140, 125), 100
    f.circle(c, R, "bf-samb")
    k = 9
    ax, ay = math.radians(28), math.radians(-22)     # 视角
    def rot(p):
        x, y, z = p
        x, z = x * math.cos(ax) + z * math.sin(ax), -x * math.sin(ax) + z * math.cos(ax)
        y, z = y * math.cos(ay) - z * math.sin(ay), y * math.sin(ay) + z * math.cos(ay)
        return x, y, z
    for axis in range(3):
        for s in (-1, 1):
            for i in range(k):
                for j in range(k):
                    u, v = -1 + (2 * i + 1) / k, -1 + (2 * j + 1) / k
                    p = [u, v]; p.insert(axis, s)
                    n = math.sqrt(sum(t * t for t in p))
                    x, y, z = rot([t / n for t in p])
                    if z > 0:
                        f.dot((c[0] + R * x, c[1] - R * y), 1.6, "bf-fblue")
    f.text((140, 248), "(a) 正方体面上的网格提升到球面", "bf-tm")
    # (b) 非正交生成元的格点
    o = (345, 190)
    g1, g2 = (22, -30), (34, 0)
    for a in range(-1, 6):
        for b in range(-1, 7):
            x, y = o[0] + a * g1[0] + b * g2[0], o[1] + a * g1[1] + b * g2[1]
            if 315 <= x <= 590 and 30 <= y <= 205:
                f.dot((x, y), 3)
    f.arrow(o, (o[0] + g1[0], o[1] + g1[1]), "bf-ln bf-red bf-w2", 8, "bf-fred")
    f.arrow(o, (o[0] + g2[0], o[1] + g2[1]), "bf-ln bf-red bf-w2", 8, "bf-fred")
    f.text((o[0] + 2, o[1] - 26), "g_1", "bf-t bf-it"); f.text((o[0] + 20, o[1] + 14), "g_2", "bf-t bf-it")
    f.text((450, 248), "(b) 生成元不必正交的格点 x = Σ k_j g_j", "bf-tm")
    return f.svg("(a) 把正方体面上的网格提升到球面上；(b) 生成元不正交的格点")


def fig_5_7():
    f = Fig(320, 280)
    rng = random.Random(57)
    x0, y0, s = 30, 15, 250
    f.rect(x0, y0, s, s, "bf-box")
    R = (x0 + 70, y0 + 80, 85, 65)
    f.rect(*R, "bf-samb")
    f.text((R[0] + 10, R[1] + R[3] - 10), "R", "bf-t bf-it")
    inside = 0
    for _ in range(32):
        p = (x0 + 8 + rng.random() * (s - 16), y0 + 8 + rng.random() * (s - 16))
        inside += R[0] <= p[0] <= R[0] + R[2] and R[1] <= p[1] <= R[1] + R[3]
        f.dot(p, 2.6)
    frac_area = R[2] * R[3] / s / s
    f.text((x0 + s / 2, y0 + s + 6), "", "bf-tm")
    return f.svg("差异度量：看落在盒子 R 里的点数是否和 R 的面积成比例"), inside, frac_area


def fig_5_12():
    m = Map(-2.5, 2.9, -0.6, 2.5, 30, 20, 500, 290)
    f = Fig(560, 330)
    f.axes(m, "x", "y")
    # 机器人 A：矩形，体坐标原点在左下角附近
    A = [(-0.15, -0.35), (2.2, -0.35), (2.2, 0.15), (-0.15, 0.15)]
    f.poly(m.pts(A), "bf-sred")
    f.text(m(1.0, -0.12), "A", "bf-t bf-it")
    ar = (2.2, 0.15)
    r = math.hypot(*ar)
    f.dot(m(ar), 4, "bf-fred"); f.label(m(ar), "a_r", "ne", 8, "bf-t bf-it")
    # 转动时 a_r 走过的圆弧（半径 r）
    th0 = math.degrees(math.atan2(ar[1], ar[0]))
    pts = [m(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in range(int(th0), 172, 2)]
    f.polyline(pts, "bf-dash")
    f.head(pts[-1], pts[-3], 8)
    q = (r * math.cos(math.radians(110)), r * math.sin(math.radians(110)))
    f.line(m(0, 0), m(q), "bf-dash bf-blue"); f.dot(m(q), 3.4, "bf-fblue")
    f.text(m(q[0] * 0.45 - 0.18, q[1] * 0.45), "r", "bf-t bf-it")
    f.dot(m(0, 0), 3)
    return f.svg("A 上离原点最远的点 a_r 在转动时走得最快，最多移动 2πr")


def fig_5_20():
    f = Fig(520, 210)
    q0 = (140, 110)
    nodes = {"a": (75, 60), "b": (70, 150), "qn": (230, 40)}
    for p in nodes.values():
        f.line(q0, p, "bf-ln bf-blue bf-w2"); f.dot(p, 4.5, "bf-fblue")
    f.dot(q0, 4.5, "bf-fblue"); f.label(q0, "q_0", "s", 10, "bf-t bf-it")
    f.label(nodes["qn"], "q_n", "n", 9, "bf-t bf-it")
    # 障碍
    obs = [(330, 40), (430, 25), (500, 70), (490, 150), (420, 185), (350, 160), (320, 100)]
    f.curve(obs, "bf-obs", close=True)
    f.text((440, 150), "C_{obs}", "bf-tinv bf-it")
    alpha = (460, 95)
    qs = (325, 58)       # 沿 qn→α(i) 走到障碍边界就停
    f.line(nodes["qn"], qs, "bf-ln bf-grn bf-w3")
    f.line(qs, alpha, "bf-dash")
    f.circle(qs, 5, "bf-node"); f.label(qs, "q_s", "nw", 10, "bf-t bf-it")
    f.dot(alpha, 3.6, "bf-tinv"); f.label(alpha, "α(i)", "s", 10, "bf-tinv bf-it")
    return f.svg("有障碍时，新边从 qn 朝 α(i) 延伸，只走到障碍边界前的 qs 为止")


svg57, inside57, area57 = fig_5_7()

FIGS = [
    dict(num="5.6", svg=fig_5_6(),
         caption="(a) 像 SO(3) 这样的复杂空间没有通常意义的网格，但可以在内接正方体的每个面上放网格，再「提升」到球面上，得到一个略有变形的网格；(b) 格点可以看成生成元不必正交的网格：x = Σ k<sub>j</sub> g<sub>j</sub>。"),
    dict(num="5.7", svg=svg57,
         caption=f"差异（discrepancy）衡量的是：落进盒子 R 的点数是否和 R 的体积成比例。这里 R 占面积的 {area57:.0%}，32 个点里落进去 {inside57} 个（理想是约 {32 * area57:.1f} 个）。差异取所有轴对齐盒子上最坏的那个误差。"),
    dict(num="5.12", svg=fig_5_12(),
         caption="A 转动时，离原点最远的点 a<sub>r</sub> 走得最快。x<sub>t</sub>、y<sub>t</sub> 固定时，它最多移动 2πr，其中 r 是 a<sub>r</sub> 到原点的距离。"),
    dict(num="5.20", svg=fig_5_20(),
         caption="有障碍时，从最近点 q<sub>n</sub> 朝 α(i) 伸出的边只走到碰撞检测允许的地方，也就是障碍边界前的 q<sub>s</sub>（绿色）；虚线那段不加进树里。"),
]
