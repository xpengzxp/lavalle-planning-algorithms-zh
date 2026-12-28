"""第 7 章 基本运动规划的扩展。其余图由本章 25 个互动图演示。
颜色沿用本章：灰 = 障碍，绿 = 解路径；机器人 A¹ 蓝、A² 粉。"""
import math
from bf import Fig, Map, link_rect, polar


def fig_7_6():
    f = Fig(540, 300)
    plane = [(70, 200), (300, 200), (400, 280), (170, 280)]
    f.poly(plane, "bf-free")
    f.text((100, 270), "X^j", "bf-t bf-it"); f.text((300, 292), "X^i", "bf-t bf-it")
    c, rx, ry = (230, 232), 62, 16
    f.ellipse(c, rx, ry, "bf-sblue")
    f.text((228, 232), "X^{ij}_{obs}", "bf-t bf-it", size=12)
    f.line((c[0] - rx, c[1]), (c[0] - rx, 50), "bf-ln"); f.line((c[0] + rx, c[1]), (c[0] + rx, 50), "bf-ln")
    f.ellipse((c[0], 50), rx, ry, "bf-ln")
    f.path(f"M{c[0] - rx},{c[1]} A{rx},{ry} 0 0 1 {c[0] + rx},{c[1]}", "bf-dash")
    f.text((110, 110), "X", "bf-t bf-it")
    f.text((330, 120), "其余机器人的坐标随便取，", "bf-tm", "start")
    f.text((330, 138), "都还在 X_{obs} 里", "bf-tm", "start")
    return f.svg("X^{ij}_obs 只依赖机器人 i 和 j，所以在整个 X 里它是一个柱体")


def fig_7_19():
    f = Fig(460, 300)
    f.rect(10, 10, 440, 280, "bf-obs", 4)
    f.rect(24, 24, 412, 252, "bf-free")
    f.poly([(150, 24), (240, 24), (240, 42), (195, 42), (200, 80), (170, 50)], "bf-obs")
    f.rect(275, 54, 140, 26, "bf-obs"); f.rect(24, 92, 100, 50, "bf-obs"); f.rect(200, 170, 60, 106, "bf-obs")
    # 两只机械臂（转动关节 = 黑点）一起抓住绿色的物体
    left = [(150, 262), (120, 210), (175, 210), (150, 140), (190, 120)]
    right = [(320, 262), (335, 210), (300, 150), (250, 110), (215, 118)]
    for arm in (left, right):
        for p, q in zip(arm, arm[1:]):
            f.poly(link_rect(p, q, 13, 7), "bf-samb")
        for p in arm[:-1]:
            f.dot(p, 4)
    f.rect(132, 252, 34, 24, "bf-samb"); f.rect(304, 252, 34, 24, "bf-samb")
    o = (200, 118)
    f.poly(link_rect(polar(o, 34, 30), polar(o, 34, 210), 12, 0), "bf-sgrn")
    f.poly(link_rect(polar(o, 30, 120), polar(o, 30, 300), 12, 0), "bf-sgrn")
    return f.svg("两只机械臂一起操作同一个物体，形成闭合运动链；黑点是转动关节")


def fig_7_20():
    f = Fig(460, 320)
    # 底座 6 个关节、平台 6 个关节（斜二测投影），6 根可伸缩的腿
    proj = lambda x, y, z: (230 + x * 1.0 - y * 0.55, 230 - z * 1.0 + y * 0.32)
    base = [proj(130 * math.cos(math.radians(a)), 130 * math.sin(math.radians(a)), 0) for a in (-10, 10, 110, 130, 230, 250)]
    plat = [proj(60 * math.cos(math.radians(a)), 60 * math.sin(math.radians(a)), 170) for a in (50, 70, 170, 190, 290, 310)]
    f.poly([proj(150 * math.cos(math.radians(a)), 150 * math.sin(math.radians(a)), 0) for a in range(0, 360, 30)], "bf-free")
    pairs = [(0, 5), (1, 0), (2, 1), (3, 2), (4, 3), (5, 4)]
    for k, (b, p) in enumerate(pairs):
        f.line(base[b], plat[p], "bf-ln bf-amb bf-w3")
        m = ((base[b][0] + plat[p][0]) / 2, (base[b][1] + plat[p][1]) / 2)
        f.text((m[0] + 12, m[1]), f"A_{k + 1}", "bf-t bf-it", size=11)
    f.poly(plat, "bf-sblue")
    for p in plat:
        f.dot(p, 5, "bf-fblue")
    for b in base:
        f.dot(b, 5, "bf-fpink")
    f.text(proj(0, 0, 182), "A_7（平台）", "bf-t bf-it", size=12)
    return f.svg("Stewart–Gough 平台：六根可独立伸缩的腿 A1…A6 用球关节连到地面和平台 A7")


def fig_7_32():
    f = Fig(460, 300)
    root = (300, 262)
    f.circle(root, 6, "bf-node"); f.text((root[0] - 40, root[1] + 2), "(0,0,0)", "bf-tm")
    f.arrow(root, (350, 262), "bf-ln", 7); f.arrow(root, (300, 215), "bf-ln", 7)
    T = {"r": root, "a": (250, 220), "b": (340, 215), "c": (205, 180), "d": (230, 140), "e": (180, 100), "f": (150, 70),
         "g": (300, 160), "h": (330, 110), "i": (310, 55), "j": (380, 160), "k": (400, 110), "l": (390, 60), "m": (120, 140)}
    E = [("r", "a"), ("r", "b"), ("a", "c"), ("c", "d"), ("d", "e"), ("e", "f"), ("a", "g"), ("g", "h"), ("h", "i"),
         ("b", "j"), ("j", "k"), ("k", "l"), ("c", "m")]
    for u, v in E:
        f.line(T[u], T[v], "bf-ln")
    for k in ("c", "g", "j", "e", "h", "k"):     # 树枝上的小侧枝
        p = T[k]; f.line(p, (p[0] + 18, p[1] - 6), "bf-thin"); f.line(p, (p[0] - 16, p[1] - 10), "bf-thin")
    fixed = {"f": "(x_3, y_3, z_3)", "i": "(x_2, y_2, z_2)", "l": "(x_1, y_1, z_1)"}
    for k, lab in fixed.items():
        f.circle(T[k], 7, "bf-sblue"); f.label(T[k], lab, "n", 12, "bf-t bf-it")
    return f.svg("药效团：三个原子相对于任意指定的根原子体坐标系必须固定在给定位置")


def fig_7_39():
    f = Fig(480, 190)
    # 三棱柱障碍：前三角形、后三角形、顶棱；最短路径翻过顶棱的内部，而不是经过顶点
    A, B, C = (140, 160), (260, 160), (200, 70)          # 前面的三角形
    d = (150, -32)
    A2, B2, C2 = [(p[0] + d[0], p[1] + d[1]) for p in (A, B, C)]
    f.poly([A, C, C2, A2], "bf-obs")                    # 左侧面
    f.poly([C, B, B2, C2], "bf-obs-l")                  # 右侧面
    f.poly([A, B, C], "bf-obs")                          # 前面
    f.line(C, C2, "bf-ln")
    s, g = (40, 88), (450, 120)
    t = 0.5
    r = (C[0] + (C2[0] - C[0]) * t, C[1] + (C2[1] - C[1]) * t)   # 顶棱的中点
    f.polyline([s, r], "bf-path"); f.polyline([r, g], "bf-path")
    f.dot(s, 4); f.dot(g, 4); f.dot(r, 4, "bf-fred")
    f.text((240, 182), "路径翻过顶棱的内部（红点），没有经过任何顶点", "bf-tm")
    return f.svg("多面体环境中的最短路径不一定经过顶点，可以穿过棱的内部")


FIGS = [
    dict(num="7.6", svg=fig_7_6(), caption="机器人 i 与 j 碰撞的集合 X<sup>ij</sup><sub>obs</sub> 只依赖这两个机器人的位形，所以在整个状态空间 X 里它是一个「柱体」：其余 m − 2 个机器人随便怎么放，都还在 X<sub>obs</sub> 里。"),
    dict(num="7.17", photo=("ch7.pdf", 14), desc="原书这张图是九幅三维渲染：一只黄色的机械臂把一根蓝色长杆从一处搬到另一处。杆太长，中途必须多次放下、换个地方重新抓起，才能绕开周围的障碍。", caption="用操作规划框架加可见性路线图规划器解出的例子；难点是同一个零件要在很多地方重新抓取。"),
    dict(num="7.18", photo=("ch7.pdf", 15), desc="原书这张图是一层办公楼的俯视平面图，里面有桌椅、沙发、柜子等 90 件可移动的家具。两个圆形机器人各有一条长长的轨迹，路上要把挡路的家具拖开。", caption="这个操作规划例子涉及 90 件可移动家具，有些必须先拖开才能通过；图中画了两个不同查询的路径。"),
    dict(num="7.19", svg=fig_7_19(), caption="两只（或更多）机械臂一起操作同一个物体，就形成了闭合运动链。每个黑点是一个转动关节；地面本身也可以看成一根连杆。"),
    dict(num="7.20", svg=fig_7_20(), caption="Stewart–Gough 平台：六根腿 A<sub>1</sub>, …, A<sub>6</sub> 的长度可以独立变化（每根腿可看成两节由移动关节相连的连杆），两端用球关节连到地面和平台 A<sub>7</sub>，使平台获得完整的 6 个自由度。"),
    dict(num="7.27", photo=("ch7.pdf", 20), desc="原书这张图是三维渲染：Logabex LX4 机器人由好几层并联平台叠起来，像一根可以弯曲的粗柱子。右图里它弯着身子，从一个蓝色拱形框架的横杆之间钻过去。", caption="Logabex LX4 机器人的规划：用基于 RDT 的主动–被动分解规划器，不到一分钟算出解；C 的维数是 97，C<sub>clo</sub> 的维数是 25。"),
    dict(num="7.32", svg=fig_7_32(), caption="药效团（pharmacophore）是化学家用来简化配体（候选药物分子）与蛋白质相互作用的模型：要求分子的某些特征在 ℝ³ 中固定。这个例子里，三个原子的位置必须相对于任意指定的根原子的体坐标系保持固定。"),
    dict(num="7.34", photo=("ch7.pdf", 23), desc="原书这张图是四幅分子渲染，从左到右是一条多肽链的折叠过程：一开始几乎是一条直线，逐渐弯曲、缠绕，最后团成紧凑的折叠构象。", caption="用基于采样的路线图规划算法计算出的多肽折叠路径。"),
    dict(num="7.39", svg=fig_7_39(), caption="对多面体环境，最短路径不必经过顶点，可以从一条棱的内部穿过。所以 6.2.4 节的最短路路线图方法推广不到三维。"),
]
