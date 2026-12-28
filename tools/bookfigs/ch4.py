"""第 4 章 配置空间。其余图由本章的 15 个互动图演示（见 widgets.json）。
颜色沿用第 3 章：绿 = 障碍（C-space 里用深灰 Cobs），红 = 机器人，蓝 = 坐标 / 路径。"""
import math
from bf import Fig, Map, link_rect, capsule, polar


# ---------------- 图 4.3：互不同胚的拓扑图 ----------------
def fig_4_3():
    f = Fig(600, 260)
    cx = [100, 300, 500]; cy = [70, 190]
    # 1 线段
    a, b = (cx[0] - 55, cy[0] - 18), (cx[0] + 55, cy[0] + 18)
    f.line(a, b); f.dot(a); f.dot(b)
    # 2 圆上一个顶点
    f.circle((cx[1], cy[0]), 38); f.dot((cx[1] - 38, cy[0]))
    # 3 Y 形：一个三度顶点
    c = (cx[2] - 10, cy[0])
    for p in [(cx[2] - 62, cy[0] - 32), (cx[2] - 62, cy[0] + 32), (cx[2] + 62, cy[0])]:
        f.line(c, p); f.dot(p)
    f.dot(c)
    # 4 八条边的星形
    c = (cx[0], cy[1])
    for k in range(8):
        p = polar(c, 44, k * 45); f.line(c, p); f.dot(p)
    f.dot(c)
    # 5 两个顶点之间三条弧（θ 字形）
    a, b = (cx[1] - 50, cy[1]), (cx[1] + 50, cy[1])
    f.path(f"M{a[0]},{a[1]} Q{cx[1]},{cy[1] - 70} {b[0]},{b[1]}", "bf-ln")
    f.path(f"M{a[0]},{a[1]} Q{cx[1]},{cy[1] + 70} {b[0]},{b[1]}", "bf-ln")
    f.path(f"M{a[0]},{a[1]} Q{cx[1]},{cy[1] - 18} {b[0]},{b[1]}", "bf-ln")
    f.dot(a); f.dot(b)
    # 6 圆上一点连到圆心
    c = (cx[2], cy[1]); f.circle(c, 40); f.line((c[0] - 40, c[1]), c); f.dot((c[0] - 40, c[1])); f.dot(c)
    return f.svg("六个映射到平面子集的拓扑图，它们两两互不同胚")


# ---------------- 图 4.7：π1(RP²) = Z2 ----------------
def rp2_square(f, x, y, s, label):
    f.rect(x, y, s, s, "bf-box")
    # 边的粘合方向：上「≫」向右、下「≪」向左；左边向上、右边向下（对边反向粘合）
    def chev(p, ang, n):
        for k in range(n):
            q = polar(p, 6 * k, ang)
            f.polyline([polar(q, 7, ang + 140), q, polar(q, 7, ang - 140)], "bf-ln")
    chev((x + s / 2 + 6, y), 0, 2); chev((x + s / 2 - 6, y + s), 180, 2)
    chev((x, y + s / 2 - 6), 90, 1); chev((x + s, y + s / 2 + 6), -90, 1)
    f.text((x + s / 2, y + s + 22), label, "bf-tm")


def fig_4_7():
    f = Fig(600, 240)
    s, y = 150, 30
    xs = [30, 225, 420]
    for x, lab in zip(xs, ["(a)", "(b)", "(c)"]):
        rp2_square(f, x, y, s, lab)
    # (a) 一条从右边穿出、在左边对径点穿入的路径（不能缩成一点），旁边一个可缩的小圈
    x = xs[0]
    f.curve([(x + 20, y + 110), (x + 60, y + 90), (x + 110, y + 70), (x + s, y + 55)], "bf-ln bf-blue bf-w2")
    f.curve([(x, y + s - 55), (x + 20, y + 110)], "bf-ln bf-blue bf-w2")
    f.text((x + s + 8, y + 52), "1", "bf-tm"); f.text((x - 8, y + s - 52), "1", "bf-tm")
    f.circle((x + 60, y + 40), 14, "bf-ln bf-red")
    # (b) 绕两次：经过边界两次，标 1、2
    x = xs[1]
    f.curve([(x, y + 105), (x + 50, y + 80), (x + s, y + 40)], "bf-ln bf-blue bf-w2")
    f.curve([(x, y + s - 40), (x + 80, y + 128), (x + s, y + 45)], "bf-ln bf-blue bf-w2")
    f.curve([(x, y + s - 45), (x + 40, y + 125), (x + s, y + 105)], "bf-ln bf-blue bf-w2")
    for p, t in [((x + s + 8, y + 40), "1"), ((x - 8, y + s - 40), "1"), ((x + s + 8, y + 105), "2"), ((x - 8, y + 105), "2")]:
        f.text(p, t, "bf-tm")
    # (c) 绕两次的路径被拉过边界，最后缩成一个小圈
    x = xs[2]
    for k, cls in enumerate(["bf-dash", "bf-dash", "bf-ln bf-blue bf-w2"]):
        r = 52 - k * 20
        f.ellipse((x + s / 2, y + s / 2), r, r * 0.6, cls)
    f.text((x + s / 2, y + s - 14), "逐步收缩", "bf-tm")
    return f.svg("π1(RP²) = Z2：正方形对边反向粘合；绕奇数次的环不能缩成一点，绕两次的可以")


# ---------------- 图 4.11：基本运动规划问题 ----------------
def fig_4_11():
    f = Fig(600, 300)
    outer = [(60, 150), (90, 70), (200, 30), (360, 25), (500, 50), (560, 130), (540, 230), (430, 280), (260, 285), (110, 255)]
    inner = [(110, 150), (130, 95), (220, 65), (360, 60), (470, 80), (515, 140), (500, 210), (420, 245), (330, 250), (290, 200), (240, 240), (150, 225)]
    f.curve(outer, "bf-obs", close=True)
    f.curve(inner, "bf-free", close=True)
    f.curve([(215, 112), (232, 100), (250, 112), (240, 126), (222, 124)], "bf-obs", close=True)
    f.curve([(410, 90), (440, 85), (455, 105), (430, 120), (408, 108)], "bf-obs", close=True)
    f.curve([(300, 150), (360, 135), (420, 160), (410, 200), (350, 210), (320, 185)], "bf-obs", close=True)
    path = [(258, 232), (230, 205), (205, 165), (215, 140), (265, 132), (330, 118), (395, 112), (455, 128)]
    f.curve(path, "bf-path")
    f.dot(path[0], 5, "bf-fblue"); f.label(path[0], "q_I", "s", 9, "bf-t bf-it")
    f.dot(path[-1], 5, "bf-fpink"); f.label(path[-1], "q_G", "e", 9, "bf-t bf-it")
    f.text((180, 110), "C_{free}", "bf-t bf-it")
    f.text((360, 172), "C_{obs}", "bf-t bf-it", size=12)
    return f.svg("基本运动规划问题：在 Cfree 里找一条从 qI 到 qG 的路径；整个区域是 C = Cfree ∪ Cobs")


# ---------------- 图 4.14：三角形机器人绕矩形滑一圈 ----------------
def hull(pts):
    pts = sorted(set(pts))
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi) >= 2 and cross(hi[-2], hi[-1], p) <= 0:
            hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]


A_TRI = [(0, 0), (1.5, 0.45), (1.15, -0.45)]           # 机器人（体坐标系，原点在左顶点）
O_RECT = [(0, 0), (3, 0), (3, 1.6), (0, 1.6)]           # 障碍


def fig_4_14():
    cobs = hull([(o[0] - a[0], o[1] - a[1]) for o in O_RECT for a in A_TRI])   # Cobs = O ⊖ A(0)
    f = Fig(640, 250)
    for k, (dx, lab) in enumerate([(0, "(a)"), (330, "(b)")]):
        m = Map(-2.0, 3.6, -0.9, 2.5, 20 + dx, 15, 290, 176)
        f.poly(m.pts(O_RECT), "bf-obs-l")
        f.text(m(1.5, 0.8), "O", "bf-t bf-it")
        if k == 0:   # 让机器人贴着障碍滑一圈：原点放在 Cobs 的各个顶点上
            for v in cobs:
                f.poly(m.pts([(v[0] + a[0], v[1] + a[1]) for a in A_TRI]), "bf-dash bf-red")
                f.dot(m(v), 2.6, "bf-fred")
        else:
            f.poly(m.pts(cobs), "bf-ln bf-w2")
            f.text(m(-1.75, 2.3), "C_{obs}", "bf-t bf-it")
        f.text((dx + 165, 225), lab, "bf-tm")
    return f.svg("三角形机器人贴着矩形障碍滑一圈，原点扫出的轨迹就是 Cobs 的边界")


# ---------------- 图 4.16 / 4.17 / 4.21：接触类型 ----------------
def fig_4_16():
    f = Fig(600, 250)
    # Type EV：A 的一条边碰到 O 的一个顶点
    e0, e1 = (150, 70), (150, 190)
    f.polyline([(70, 30), e0, e1, (90, 220)], "bf-ln bf-red bf-w2")
    v = (150, 140)
    f.polyline([(250, 60), v, (240, 220)], "bf-ln bf-w2")
    f.text((105, 150), "A", "bf-t bf-it"); f.text((215, 145), "O", "bf-t bf-it")
    f.arrow((150, 100), (115, 100), "bf-ln bf-red", 7, "bf-fred")          # A 这条边的内法向
    f.arrow((205, 101), (225, 75), "bf-ln", 7)                              # O 两条边的外法向
    f.arrow((198, 178), (175, 205), "bf-ln", 7)
    f.dot(v, 4)
    f.text((150, 238), "Type EV：A 的边碰 O 的顶点", "bf-tm")
    # Type VE：A 的一个顶点碰到 O 的一条边
    w0, w1 = (450, 70), (450, 200)
    f.polyline([(520, 40), w0, w1, (530, 225)], "bf-ln bf-w2")
    p = (450, 140)
    f.polyline([(355, 70), p, (360, 215)], "bf-ln bf-red bf-w2")
    f.text((400, 150), "A", "bf-t bf-it"); f.text((495, 150), "O", "bf-t bf-it")
    f.arrow((450, 105), (415, 105), "bf-ln", 7)                             # O 这条边的外法向
    f.arrow((395, 103), (420, 80), "bf-ln bf-red", 7, "bf-fred")            # A 两条边的内法向
    f.arrow((402, 180), (428, 196), "bf-ln bf-red", 7, "bf-fred")
    f.dot(p, 4)
    f.text((450, 238), "Type VE：A 的顶点碰 O 的边", "bf-tm")
    return f.svg("两种接触：A 的边碰 O 的顶点（EV），A 的顶点碰 O 的边（VE），各自生成一种 Cobs 的边")


def contact_core(f, with_edges):
    p = (210, 205)                         # A 的顶点（这条边的下端）
    top = (210, 85)
    f.polyline([(130, 30), top, p, (130, 235)], "bf-ln bf-red bf-w2")
    f.dot(p, 4.5, "bf-fred"); f.label(p, "p", "s", 9, "bf-t bf-it")
    f.text((150, 160), "A", "bf-t bf-it")
    vtx = (250, 120)                       # O 的顶点
    f.polyline([(330, 50), vtx, (330, 210)], "bf-ln bf-w2")
    f.text((330, 135), "O", "bf-t bf-it")
    f.arrow((210, 100), (250, 100), "bf-ln bf-red", 7, "bf-fred"); f.text((232, 88), "n", "bf-t bf-it")
    f.arrow(p, vtx, "bf-ln bf-blue", 7, "bf-fblue"); f.text((242, 172), "v", "bf-t bf-it")
    if with_edges:
        f.arrow(vtx, (318, 62), "bf-ln", 7); f.text((322, 52), "v_1", "bf-t bf-it")
        f.arrow(vtx, (318, 196), "bf-ln", 7); f.text((324, 206), "v_2", "bf-t bf-it")


def fig_4_17():
    f = Fig(420, 250)
    contact_core(f, False)
    f.text((210, 242), "n · v = 0 时恰好接触", "bf-tm")
    return f.svg("A 的边法向量 n 与从 p 指向 O 顶点的向量 v 垂直时，二者恰好接触")


def fig_4_21():
    f = Fig(420, 250)
    contact_core(f, True)
    f.text((210, 242), "允许转动时：v₁、v₂ 是 O 在接触顶点处的两条边", "bf-tm")
    return f.svg("允许转动时构造 Cobs：A 的边法向 n、从 p 到接触顶点的 v，以及 O 的两条边 v1、v2")


# ---------------- 图 4.20：三维的三种接触 ----------------
def fig_4_20():
    f = Fig(620, 220)
    def box(x, y, cls):    # 斜二测的长方体
        w, h, d = 60, 80, 26
        f.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], cls)
        f.poly([(x, y), (x + d, y - d * .7), (x + w + d, y - d * .7), (x + w, y)], cls)
        f.poly([(x + w, y), (x + w + d, y - d * .7), (x + w + d, y + h - d * .7), (x + w, y + h)], cls)
    def pyramid(apex, base_y, cls, flip=False):
        ax, ay = apex
        s = -1 if flip else 1
        b1, b2, b3 = (ax - 40, base_y), (ax + 35, base_y + 8 * s), (ax + 10, base_y - 18 * s)
        f.poly([apex, b1, b2], cls); f.poly([apex, b2, b3], cls)
    # FV：A 的面碰 O 的顶点
    box(40, 70, "bf-sred"); pyramid((100, 120), 120, "bf-obs-l")
    f.poly([(100, 120), (165, 95), (175, 150)], "bf-obs-l")
    f.dot((100, 120), 3.5)
    f.text((110, 200), "Type FV：A 的面碰 O 的顶点", "bf-tm")
    # VF：A 的顶点碰 O 的面
    box(255, 70, "bf-obs-l")
    f.poly([(255, 120), (190, 95), (195, 150)], "bf-sred")
    f.dot((255, 120), 3.5)
    f.text((300, 200), "Type VF：A 的顶点碰 O 的面", "bf-tm")
    # EE：A 的边碰 O 的边
    f.poly([(450, 60), (520, 70), (510, 160), (440, 150)], "bf-sred")
    f.poly([(530, 50), (600, 90), (540, 150), (470, 95)], "bf-obs-l")
    f.dot((486, 107), 3.5)
    f.text((520, 200), "Type EE：A 的边碰 O 的边", "bf-tm")
    return f.svg("三维多面体的三种接触：面碰顶点、顶点碰面、边碰边，各自生成 Cobs 的一种面")


# ---------------- 图 4.27 / 4.28：29 根连杆的复杂机构 ----------------
POS = {25: (280, 125), 24: (373, 153), 26: (198, 188), 27: (145, 247), 28: (131, 313), 29: (127, 381),
       23: (353, 238), 19: (427, 231), 18: (516, 205), 17: (592, 196), 16: (631, 250), 22: (255, 332),
       21: (352, 373), 20: (467, 382), 14: (597, 318), 13: (665, 328), 12: (696, 388), 11: (685, 470),
       15: (573, 443), 10: (610, 529), 1: (157, 450), 2: (210, 534), 3: (255, 596), 4: (314, 564),
       5: (290, 509), 6: (257, 448), 7: (392, 540), 8: (466, 567), 9: (552, 575)}
JOINTS = [(25, 26), (26, 27), (27, 28), (28, 29), (29, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (4, 7),
          (7, 8), (8, 9), (9, 10), (10, 11), (11, 12), (12, 13), (13, 16), (16, 17), (17, 18), (18, 19),
          (19, 23), (23, 24), (24, 25), (23, 22), (22, 29), (22, 21), (21, 20), (20, 15), (15, 10), (15, 14), (14, 13)]
REMOVED = {(23, 24), (19, 23), (22, 21), (15, 14)}       # 图 4.28b 生成树删掉的边


def fig_4_27():
    sc, ox, oy = 0.62, -60, -60
    P = {k: (ox + x * sc + 30, oy + y * sc + 20) for k, (x, y) in POS.items()}
    f = Fig(430, 360)
    jp = {}
    for a, b in JOINTS:
        jp[(a, b)] = ((P[a][0] + P[b][0]) / 2, (P[a][1] + P[b][1]) / 2)
    for k, c in P.items():
        js = [jp[e] for e in JOINTS if k in e]
        if len(js) >= 3:          # 一个刚体上有三个以上关节：画成多边形
            f.poly(hull(js), "bf-sred")
        elif len(js) == 2:
            f.poly(link_rect(js[0], js[1], 11, 7), "bf-sred")
        else:                     # 只有一个关节的连杆（6 号）
            q = js[0]; d = (c[0] - q[0], c[1] - q[1])
            f.poly(link_rect(q, (c[0] + d[0] * .6, c[1] + d[1] * .6), 11, 7), "bf-sred")
    for p in jp.values():
        f.dot(p, 2.6)
    for k, c in P.items():
        f.text(c, str(k), "bf-t", size=10.5)
    return f.svg("一个有 29 根连杆、好几个环的复杂机构；有的连杆上有三个以上的关节")


def fig_4_28():
    sc = 0.36
    f = Fig(640, 260)
    for k, dx in enumerate([0, 320]):
        P = {n: (dx + x * sc - 15, y * sc - 30) for n, (x, y) in POS.items()}
        for a, b in JOINTS:
            dashed = k == 1 and ((a, b) in REMOVED or (b, a) in REMOVED)
            f.line(P[a], P[b], "bf-dash bf-red" if dashed else "bf-thin")
        for n, p in P.items():
            f.dot(p, 2.4); f.text((p[0] + 8, p[1] + 7), str(n), "bf-tm", "start", size=9.5)
        f.text((dx + 150, 250), "(a) 连杆图" if k == 0 else "(b) 生成树（虚线是删掉的边）", "bf-tm")
    return f.svg("图 4.27 机构的连杆图：每根连杆一个顶点，每个关节一条边；删掉虚线就得到一棵生成树")


FIGS = [
    dict(num="4.3", svg=fig_4_3(), caption="这几个拓扑图都映射到 ℝ² 的子集，而且两两互不同胚。（去掉二度顶点不改变拓扑，所以「数度数大于 2 的顶点和它们怎么连」就能区分它们。）"),
    dict(num="4.7", svg=fig_4_7(),
         caption="为什么 π<sub>1</sub>(ℝP²) = ℤ<sub>2</sub>。正方形的对边按箭头反向粘合，路径走到边界时从对面标同样数字的点继续。(a) 两条不等价的路径：红色小圈能缩成一点，蓝色穿过一次边界的不能；(b) 绕两次的路径；(c) 它和一条完全不绕的环同伦：下面那段被拉过上边界，最后缩成一个任意小的圈。"),
    dict(num="4.11", svg=fig_4_11(), caption="基本运动规划问题在 C-space 里的样子：在 C<sub>free</sub> 里找一条从 q<sub>I</sub> 到 q<sub>G</sub> 的路径。整块区域是 C = C<sub>free</sub> ∪ C<sub>obs</sub>。"),
    dict(num="4.14", svg=fig_4_14(),
         caption="(a) 让三角形机器人贴着矩形障碍滑一圈，始终保持接触（虚线是几个接触位置，红点是机器人原点）；(b) 原点扫出的折线就是 C<sub>obs</sub> 的边界，一共 3 + 4 = 7 条边。这里的 C<sub>obs</sub> 是按 (4.37) 的 Minkowski 差 O ⊖ A(0) 实际算出来的。"),
    dict(num="4.16", svg=fig_4_16(), caption="两种接触各生成一种 C<sub>obs</sub> 的边。Type EV：A 的内法向（红）落在 O 接触顶点两条边的外法向之间；Type VE 反过来。"),
    dict(num="4.17", svg=fig_4_17(), caption="Type EV 接触的条件：A 的边法向 n 与从 p 指向 O 接触顶点的向量 v 垂直，即 n · v = 0。v 依赖平移 (x<sub>t</sub>, y<sub>t</sub>)，所以这是 C 里的一条直线。"),
    dict(num="4.20", svg=fig_4_20(), caption="三维凸多面体的三种接触：FV（A 的面碰 O 的顶点）、VF（A 的顶点碰 O 的面）、EE（边碰边），每种生成 C<sub>obs</sub> 的一种面。"),
    dict(num="4.21", svg=fig_4_21(), caption="允许转动时构造 C<sub>obs</sub>：除了 n 和 v，还要用 O 在接触顶点处的两条边 v<sub>1</sub>、v<sub>2</sub> 来判断接触是否成立。"),
    dict(num="4.27", svg=fig_4_27(), caption="一个复杂的机构：29 根连杆，好几个环，有的连杆上有三个以上的关节（画成多边形的那几个）。数字 i 标的是连杆 A<sub>i</sub>。（据原书的连杆关系重画，形状是示意。）"),
    dict(num="4.28", svg=fig_4_28(), caption="(a) 图 4.27 机构的连杆图：每根连杆一个顶点，每个关节一条边。(b) 删掉虚线的四条边（14–15、21–22、23–24、19–23）得到一棵生成树；这四对连杆之间需要额外的闭合约束。"),
]
