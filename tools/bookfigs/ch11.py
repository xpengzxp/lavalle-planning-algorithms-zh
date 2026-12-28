"""第 11 章 传感器与信息空间。其余图由本章 17 个互动图或页面里已有的重画演示。
颜色沿用 Part III：蓝 = 机器人知道的不确定 I-state，橙 = 观测与原像。"""
import random
from bf import Fig, polar


def blob(f, c, s, cls, rot=0):
    pts = [polar(c, s * r, a + rot) for a, r in zip(range(0, 360, 40), [1, .8, .95, .7, 1.05, .85, .9, .75, 1])]
    f.curve(pts, cls, close=True)


def fig_11_5():
    f = Fig(600, 210)
    # 左：从已知的 x_k 出发，F(x_k, u_k) 是一块区域
    xk = (50, 120)
    blob(f, (175, 95), 42, "bf-sblue", 10)
    f.arrow(xk, (160, 92), "bf-ln", 7); f.dot(xk, 3.4)
    f.label(xk, "x_k", "s", 10, "bf-t bf-it"); f.text((175, 175), "F(x_k, u_k)", "bf-t bf-it")
    # 中：x_k 不知道，只知道在 X_k(η_k) 里
    c = (345, 100)
    f.circle(c, 48, "bf-ln")
    rng = random.Random(115)
    pts = [polar(c, rng.uniform(5, 38), rng.uniform(0, 360)) for _ in range(6)]
    for p in pts:
        f.dot(p, 3)
    f.text((345, 175), "X_k(η_k)", "bf-t bf-it")
    f.text((420, 100), "⇒", "bf-t", size=22)
    # 右：每个可能的 x_k 都贡献一块 F，并起来就是 X_{k+1}(η_k, u_k)
    for k, p in enumerate(pts):
        blob(f, (510 + (p[0] - c[0]) * 0.8, 100 + (p[1] - c[1]) * 0.8), 34, "bf-sblue", k * 23)
    f.text((510, 190), "X_{k+1}(η_k, u_k)", "bf-t bf-it")
    return f.svg("计算非确定 I-state 的第一步：对 Xk(ηk) 里所有可能的 xk 取 F(xk, uk) 的并")


def fig_11_22():
    f = Fig(460, 250)
    f.rect(40, 20, 380, 180, "bf-obs")
    free = [(110, 50), (250, 60), (230, 95), (330, 120), (300, 40), (400, 55), (385, 180), (130, 190), (80, 140), (150, 120), (200, 140), (290, 165), (250, 120), (180, 90)]
    f.poly(free, "bf-free")
    x = (262, 165)
    f.line((x[0], 12), (x[0], 225), "bf-dash")
    f.dot(x, 3.4); f.label(x, "x", "e", 8, "bf-t bf-it")
    f.text((150, 70), "X", "bf-t bf-it")
    f.arrow((420, 225), (40, 225), "bf-ln", 7); f.text((30, 225), "Y", "bf-t bf-it", "end")
    f.dot((x[0], 225), 3.2); f.label((x[0], 225), "h(x)", "s", 10, "bf-t bf-it")
    return f.svg("点在平面多边形区域里移动，传感器只报告横坐标 h(x)")


def fig_11_33():
    f = Fig(600, 230)
    # (a) 拓扑图：椭圆上压着一个圆，两个顶点上下对齐，右边伸出一段；下方是观测到的 Y
    f.ellipse((150, 110), 115, 34, "bf-ln")
    f.circle((150, 72), 34, "bf-ln")
    for p in [(116, 76), (184, 76), (35, 110), (265, 110)]:
        f.dot(p, 3.2)
    f.line((265, 110), (300, 110), "bf-ln"); f.dot((300, 110), 3.2)
    f.text((20, 85), "X", "bf-t bf-it")
    f.line((35, 180), (300, 180), "bf-ln"); f.text((20, 180), "Y", "bf-t bf-it")
    f.text((165, 215), "(a)", "bf-tm")
    # (b) 例 11.17 的一个变体：竖直走廊加三条向右、两条向左的分支
    c = 16
    cells = [(8, r) for r in range(0, 11)]
    cells += [(q, 0) for q in range(3, 8)] + [(q, 4) for q in range(3, 8)] + [(q, 8) for q in range(3, 8)]
    cells += [(q, 6) for q in range(9, 14)]
    ox, oy = 360, 20
    for q, r in cells:
        f.rect(ox + q * c, oy + r * c, c, c, "bf-box")
        f.dot((ox + q * c + c / 2, oy + r * c + c / 2), 2)
    f.arrow((ox + 3 * c - 4, oy + 3 * c), (ox + 3 * c + c / 2, oy + c / 2 + 3), "bf-ln", 6)
    f.text((ox + 3 * c - 8, oy + 3 * c + 10), "x_G", "bf-t bf-it", size=12)
    f.text((ox + 140, 215), "(b)", "bf-tm")
    return f.svg("(a) 一个点在上面移动的拓扑图；(b) 例 11.17 的一个变体")


FIGS = [
    dict(num="11.5", svg=fig_11_5(), caption="计算非确定 I-state 的第一步：x<sub>k</sub> 本身不知道，只知道它在 X<sub>k</sub>(η<sub>k</sub>) 里，于是对其中每个可能的 x<sub>k</sub> 取 F(x<sub>k</sub>, u<sub>k</sub>)，把它们全部并起来，就得到 X<sub>k+1</sub>(η<sub>k</sub>, u<sub>k</sub>)，见 (11.30)。"),
    dict(num="11.22", svg=fig_11_22(), caption="图上的点那个例子可以推广到一块平面区域：点在 X 里移动，传感器只报告它的横坐标 h(x)。这时非确定 I-space 里同样会出现一层一层的结构。"),
    dict(num="11.33", svg=fig_11_33(), caption="习题用图：(a) 一个点在上面移动的拓扑图（注意有两个顶点上下对齐），观测是它在 Y 上的投影；(b) 例 11.17 的一个变体：带分支的走廊，目标是 x<sub>G</sub>。"),
]
