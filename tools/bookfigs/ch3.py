"""第 3 章 几何表示与变换。Lab 1、2、4–11 已演示图 3.1、3.2、3.4、3.7、3.8、3.11、3.15–3.17、3.19、3.20、3.23、3.25–3.28。
本章颜色沿用页面约定：绿 = 障碍 O，红 = 机器人 A（连杆），蓝 = 坐标系。"""
import math
from bf import Fig, Map, link_rect, capsule, polar


def frame_axis(f, o, deg, length, label, cls="bf-ln bf-blue", dash=False):
    tip = polar(o, length, deg)
    f.arrow(o, tip, ("bf-dash bf-blue" if dash else cls), 8, "bf-fblue")
    f.text(polar(o, length + 14, deg), label, "bf-t bf-it")


def fig_3_10():
    f = Fig(620, 300)
    J1, J2 = (190, 175), (360, 175)
    tht = 48
    A_i_end = polar(J2, 170, tht)
    A_im2 = polar(J1, 130, 215)
    for p, q in [(A_im2, J1), (J1, J2), (J2, A_i_end)]:
        f.poly(link_rect(p, q, 22, 16), "bf-sred")
    f.text(polar(A_im2, 22, 35), "A_{i−2}", "bf-t bf-it")
    f.text(((J1[0] + J2[0]) / 2, J1[1] - 2), "A_{i−1}", "bf-t bf-it")
    f.text(polar(J2, 105, tht + 9), "A_i", "bf-t bf-it")
    for j in (J1, J2):
        f.dot(j, 4.2)
    # 坐标系 i−1：原点在 J1，x 沿 A_{i−1}
    frame_axis(f, J1, 0, 390, "x_{i−1}")
    frame_axis(f, J1, 90, 120, "y_{i−1}")
    # 坐标系 i：原点在 J2，x 沿 A_i
    frame_axis(f, J2, tht, 215, "x_i", dash=True)
    frame_axis(f, J2, tht + 90, 140, "y_i", dash=True)
    f.arc(J2, 62, 0, tht, "bf-ln")
    f.head(polar(J2, 62, tht), polar(J2, 62, tht - 8), 7)
    f.text(polar(J2, 78, tht / 2), "θ_i", "bf-t bf-it")
    # a_{i−1}：两个关节之间的距离
    y = 230
    f.line((J1[0], 188), (J1[0], y + 8), "bf-thin"); f.line((J2[0], 188), (J2[0], y + 8), "bf-thin")
    f.arrow(((J1[0] + J2[0]) / 2, y), (J1[0], y), "bf-ln", 7)
    f.arrow(((J1[0] + J2[0]) / 2, y), (J2[0], y), "bf-ln", 7)
    f.text(((J1[0] + J2[0]) / 2, y + 16), "a_{i−1}", "bf-t bf-it")
    return f.svg("链中连杆的体坐标系：原点放在与前一根连杆相连的关节上，x 轴穿过本连杆的两个关节")


def fig_3_12():
    f = Fig(640, 360)
    cells = [(110, 90), (320, 90), (530, 90), (110, 250), (320, 250), (530, 250)]
    names = [("转动关节 revolute", 1), ("移动关节 prismatic", 1), ("螺旋关节 screw", 1),
             ("圆柱关节 cylindrical", 2), ("球关节 spherical", 3), ("平面关节 planar", 3)]
    # 转动：圆盘里嵌一个圆柱，只能绕轴转
    c = cells[0]
    f.circle(c, 48, "bf-sblue"); f.circle(c, 20, "bf-samb")
    f.arc(c, 31, 120, 30, "bf-ln"); f.head(polar(c, 31, 30), polar(c, 31, 42), 7)
    # 移动：方块沿着方孔滑
    c = cells[1]
    f.rect(c[0] - 34, c[1] - 40, 68, 80, "bf-sblue", 4)
    f.rect(c[0] - 70, c[1] - 11, 140, 22, "bf-samb", 3)
    f.arrow((c[0] + 8, c[1] - 55), (c[0] + 60, c[1] - 55), "bf-ln", 7, both=True)
    # 螺旋：带螺纹的杆穿过螺母，转动和平移绑在一起
    c = cells[2]
    f.rect(c[0] - 72, c[1] - 12, 144, 24, "bf-samb", 3)
    for k in range(7):
        x = c[0] - 60 + k * 20
        f.line((x, c[1] + 12), (x + 10, c[1] - 12), "bf-ln")
    f.rect(c[0] - 22, c[1] - 34, 44, 68, "bf-sblue", 4)
    f.arrow((c[0] - 60, c[1] - 52), (c[0] + 60, c[1] - 52), "bf-ln", 7)
    f.text((c[0], c[1] - 64), "转一圈前进固定的距离", "bf-tm")
    # 圆柱：杆在套筒里既能转又能滑
    c = cells[3]
    f.rect(c[0] - 34, c[1] - 30, 68, 60, "bf-sblue", 6)
    f.rect(c[0] - 76, c[1] - 14, 152, 28, "bf-samb", 12)
    f.arrow((c[0] + 10, c[1] - 46), (c[0] + 66, c[1] - 46), "bf-ln", 7, both=True)
    f.arc((c[0] - 56, c[1]), 22, 140, 220, "bf-ln"); f.head(polar((c[0] - 56, c[1]), 22, 220), polar((c[0] - 56, c[1]), 22, 208), 7)
    # 球：球放在半球窝里，三个方向都能转
    c = cells[4]
    f.path(f"M{c[0] - 56},{c[1] + 2} A56,56 0 0 0 {c[0] + 56},{c[1] + 2} Z", "bf-sblue")
    f.circle((c[0], c[1] - 6), 38, "bf-samb")
    # 平面：块贴在平面上，能平移两个方向并绕法线转
    c = cells[5]
    f.poly([(c[0] - 78, c[1] + 24), (c[0] + 40, c[1] + 24), (c[0] + 78, c[1] - 14), (c[0] - 40, c[1] - 14)], "bf-sblue")
    f.poly([(c[0] - 30, c[1] + 8), (c[0] + 14, c[1] + 8), (c[0] + 30, c[1] - 8), (c[0] - 14, c[1] - 8)], "bf-samb")
    f.arrow((c[0] - 4, c[1] - 26), (c[0] + 48, c[1] - 26), "bf-ln", 6, both=True)
    f.arrow((c[0] - 66, c[1] - 2), (c[0] - 50, c[1] - 26), "bf-ln", 6, both=True)
    for (x, y), (name, dof) in zip(cells, names):
        f.text((x, y + 66), name, "bf-t", weight=600)
        f.text((x, y + 84), f"{dof} 个自由度", "bf-tm")
    return f.svg("两个物体以二维面接触形成的六种三维关节及其自由度")


def fig_3_14():
    f = Fig(520, 330)
    # 三条转动轴（异面直线的投影）：z_{i−1}、z_i、z_{i+1}
    L0 = ((120, 300), (95, 30)); L1 = ((230, 290), (300, 40)); L2 = ((440, 310), (360, 55))
    for (p, q), name in [(L0, "z_{i−1}"), (L1, "z_i"), (L2, "z_{i+1}")]:
        f.arrow(p, q, "bf-ln bf-blue", 9, "bf-fblue")
        f.text((q[0] + 18, q[1] + 4), name, "bf-t bf-it")
    def at(L, t):
        (x0, y0), (x1, y1) = L
        return (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)
    # 公垂线 x_{i−1}（z_{i−1} 与 z_i 之间）和 x_i（z_i 与 z_{i+1} 之间）
    a, b = at(L0, 0.22), at(L1, 0.28)
    f.arrow(a, b, "bf-ln bf-red", 8, "bf-fred"); f.text(((a[0] + b[0]) / 2 - 6, (a[1] + b[1]) / 2 - 14), "x_{i−1}", "bf-t bf-it")
    c, d = at(L1, 0.72), at(L2, 0.68)
    f.arrow(c, d, "bf-ln bf-red", 8, "bf-fred"); f.text(((c[0] + d[0]) / 2, (c[1] + d[1]) / 2 - 12), "x_i", "bf-t bf-it")
    for p in (a, b, c, d):
        f.rect(p[0] - 4, p[1] - 4, 8, 8, "bf-thin")
    f.text((260, 322), "小方块表示公垂线和转轴垂直", "bf-tm")
    return f.svg("一般连杆的转动轴是三维空间里的异面直线，相邻两轴之间的公垂线就是 x 轴")


def fig_3_21():
    f = Fig(640, 280)
    # (a) 树：从根出发分叉，没有环
    pts = {"r": (150, 230), "a": (110, 180), "b": (70, 210), "c": (150, 150), "d": (110, 100), "e": (150, 55),
           "f": (205, 120), "g": (250, 160), "h": (240, 70), "i": (60, 120), "j": (285, 110)}
    edges = [("r", "a"), ("a", "b"), ("r", "c"), ("c", "d"), ("d", "e"), ("c", "f"), ("f", "g"), ("f", "h"), ("d", "i"), ("g", "j")]
    for u, v in edges:
        capsule(f, pts[u], pts[v], 8, "bf-sred")
    for p in pts.values():
        f.dot(p, 3)
    f.text((170, 268), "(a) 树：没有环", "bf-tm")
    # (b) 带环：几根连杆首尾相接围成一圈
    ring = [(400, 210), (450, 230), (510, 220), (540, 170), (520, 115), (470, 95), (420, 120), (395, 165)]
    for k in range(len(ring)):
        capsule(f, ring[k], ring[(k + 1) % len(ring)], 8, "bf-sred")
    extra = [((470, 95), (480, 45)), ((480, 45), (430, 30)), ((540, 170), (595, 160)), ((400, 210), (370, 250))]
    for p, q in extra:
        capsule(f, p, q, 8, "bf-sred")
    for p in ring + [q for _, q in extra]:
        f.dot(p, 3)
    f.text((470, 268), "(b) 带环：参数必须让环闭合", "bf-tm")
    return f.svg("一般连杆：(a) 刚体组成的树；(b) 有环时，参数必须让环保持闭合")


def tree_figure(split):
    f = Fig(620, 240)
    J56, J67 = (150, 140), (250, 125)          # A5–A6、A6–A7 的关节（后者是 A7 的左顶点）
    Ju, Jl = (330, 75), (330, 175)              # A7 的另外两个关节：通往上链和下链
    J1213, J89 = (420, 50), (420, 200)
    def lk(p, q, name, w=20, ext=12):
        f.poly(link_rect(p, q, w, ext), "bf-sred")
        m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        f.text(m, name, "bf-t bf-it", size=12)
    lk(polar(J56, 75, 215), J56, "A_5")
    lk(J56, J67, "A_6")
    if split:
        lk(J67, Ju, "A_{7u}", 16)
        lk(J67, Jl, "A_{7l}", 16)
    else:   # A7 是一个三角形刚体，上面有三个关节
        f.poly([(J67[0] - 8, J67[1]), (Ju[0] + 8, Ju[1] - 8), (Jl[0] + 8, Jl[1] + 8)], "bf-sred")
        f.text((298, 125), "A_7", "bf-t bf-it")
    lk(Ju, J1213, "A_{12}")
    lk(J1213, polar(J1213, 90, -8), "A_{13}")
    lk(Jl, J89, "A_8")
    lk(J89, polar(J89, 90, -12), "A_9")
    for j in (J56, J67, Ju, Jl, J1213, J89):
        f.dot(j, 4)
    if split:
        f.text((300, 228), "两个独立的 θ₇ 相当于把刚体 A₇ 劈成了两根各自转动的连杆", "bf-tm")
    else:
        f.text((300, 228), "A₇ 上有三个关节：它是一个分叉点（junction）", "bf-tm")
    return f


def fig_3_22():
    return tree_figure(False).svg("一根连杆上可以有两个以上的关节，例如 A7，这样的连杆叫分叉点")


def fig_3_24():
    return tree_figure(True).svg("如果上链和下链各自独立选取 θ7，相当于把刚体 A7 劈成两根独立转动的连杆 A7u 和 A7l")


def fig_3_30():
    m = Map(-0.4, 4.6, -1.5, 1.5, 20, 20, 560, 336)
    f = Fig(600, 390)
    f.axes(m, "x", "y")
    # A_1：(0,0)–(1,0) 的杆，A_3：(3,0)–(4,0) 的杆，A_2：圆心 (2,0)、半径 1 的圆环
    f.poly(link_rect(m(0, 0), m(1, 0), m.sy(0.22), m.sx(0.08)), "bf-sred")
    f.poly(link_rect(m(3, 0), m(4, 0), m.sy(0.22), m.sx(0.08)), "bf-sred")
    c = m(2, 0)
    r_out, r_in = m.sx(1.12), m.sx(0.88)
    f.path(f"M{c[0] + r_out},{c[1]} A{r_out},{r_out} 0 1 0 {c[0] - r_out},{c[1]} A{r_out},{r_out} 0 1 0 {c[0] + r_out},{c[1]} Z "
           f"M{c[0] + r_in},{c[1]} A{r_in},{r_in} 0 1 1 {c[0] - r_in},{c[1]} A{r_in},{r_in} 0 1 1 {c[0] + r_in},{c[1]} Z", "bf-sred")
    for x in (0, 1, 3, 4):
        f.dot(m(x, 0), 4.2)
        f.label(m(x, 0), f"({x},0)", "n", 14)
    f.text(m(0.5, 0.25), "A_1", "bf-t bf-it")
    f.text(m(2, 1.28), "A_2", "bf-t bf-it")
    f.text(m(3.5, 0.25), "A_3", "bf-t bf-it")
    f.text(m(2, -0.32), "圆环：圆心 (2,0)，半径 1", "bf-tm")
    return f.svg("由杆 A1、圆环 A2、杆 A3 组成的链，A1 在原点处可以转动")


FIGS = [
    dict(num="3.10", svg=fig_3_10(),
         caption="链中每根连杆 A<sub>i</sub>（1 &lt; i &lt; m）的体坐标系由它和 A<sub>i−1</sub>、A<sub>i+1</sub> 相连的两个关节决定：原点放在与 A<sub>i−1</sub> 相连的关节上，x<sub>i</sub> 轴穿过本连杆的两个关节。θ<sub>i</sub> 是 x<sub>i−1</sub> 轴转到 x<sub>i</sub> 轴的角度，a<sub>i−1</sub> 是 A<sub>i−1</sub> 上两个关节之间的距离。"),
    dict(num="3.12", svg=fig_3_12(),
         caption="两个物体以二维面接触，可以形成六种三维关节。示意图里蓝色是固定的一方，黄色是相对它运动的一方，箭头是允许的运动。"),
    dict(num="3.14", svg=fig_3_14(),
         caption="一般连杆的转动轴是 ℝ³ 中的异面直线。相邻两条轴 z<sub>i−1</sub>、z<sub>i</sub> 之间最近的那对点连成的公垂线，就取作 x<sub>i−1</sub> 轴。"),
    dict(num="3.21", svg=fig_3_21(),
         caption="一般的连杆机构：(a) 不再是一条链，而是刚体组成的一棵树；(b) 如果有环，参数必须仔细选取，保证环始终闭合（推迟到 4.4 节）。"),
    dict(num="3.22", svg=fig_3_22(),
         caption="一根连杆上可以有两个以上的关节，比如 A<sub>7</sub>。这样的连杆叫分叉点（junction）。"),
    dict(num="3.24", svg=fig_3_24(),
         caption="如果沿上链和下链各自独立地选 θ<sub>7</sub>，得到的树就忽略了 A<sub>7</sub> 是一个刚体：它被劈成了两根独立转动的连杆 A<sub>7u</sub>、A<sub>7l</sub>。"),
    dict(num="3.30", svg=fig_3_30(),
         caption="习题 8 的三连杆链：A<sub>1</sub> 在 (0,0) 处与世界相连、可以转动；A<sub>2</sub> 是刚性圆环；A<sub>3</sub> 是一根杆。图中是零位形。"),
]
