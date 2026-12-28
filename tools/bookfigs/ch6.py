"""第 6 章 组合运动规划。其余图由本章 23 个互动图或页面里已有的重画演示。
颜色沿用本章：深灰 = 障碍 / Cobs，绿 = 解路径，蓝 = 单元 / 路线图 / 临界曲线，橙 = 扫描线，红 = 线段机器人。"""
import math, random
from bf import Fig, Map, polar


def fig_6_21():
    f = Fig(460, 285)
    frame = [(40, 30), (230, 40), (420, 22), (430, 235), (40, 245)]
    f.poly(frame, "bf-ln bf-w3")
    f.poly([(90, 80), (130, 60), (165, 95), (140, 135), (165, 175), (230, 180), (230, 205), (140, 210), (100, 160), (125, 120)], "bf-obs")
    f.poly([(250, 75), (330, 70), (345, 120), (395, 185), (370, 200), (300, 120), (260, 120)], "bf-obs")
    a, b = (185, 165), (232, 122)
    f.line(a, b, "bf-ln bf-red bf-w3"); f.dot(a, 3.6, "bf-fred")
    f.arc((185, 165), 70, 43, 80, "bf-ln"); f.head(polar((185, 165), 70, 80), polar((185, 165), 70, 72), 7)
    f.text((235, 270), "线段机器人：可以平移和转动，C ≅ ℝ² × S¹", "bf-tm")
    return f.svg("一根可以在二维世界里平移和转动的线段机器人")


def fig_6_27():
    f = Fig(470, 270)
    x0, x1, x2, x3 = 70, 165, 255, 345
    top, bot = 25, 220
    f.arrow((x0, bot + 10), (x0, top - 8), "bf-ln", 7); f.text((x0 - 14, top - 4), "θ", "bf-t bf-it")
    f.arrow((x0, bot + 10), (x3 + 40, bot + 10), "bf-ln", 7); f.text((x3 + 44, bot + 10), "xy 平面", "bf-tm", "start")
    for x in (x1, x2, x3):
        f.line((x, top), (x, bot + 10), "bf-ln")
    # 两个柱体上方 θ 方向的障碍带（深灰），R 和 R′ 共享中间那条临界曲线
    bands = [((x0, x3), 30, 48), ((x0, x3), 196, 214)]
    for (a, b), y0, y1 in bands:
        f.rect(a, y0, b - a, y1 - y0, "bf-obs")
    f.poly([(x0, 92), (x0 + 120, 100), (x0 + 210, 98), (x3, 96), (x3, 128), (x0 + 210, 124), (x0 + 120, 116), (x0, 125)], "bf-obs")
    f.path(f"M{x0},70 Q{x0 + 150},78 {x0 + 110},82 Q{x0 + 50},86 {x0},88 Z", "bf-obs")
    for (yl, yr) in [(64, 60), (150, 158), (178, 174)]:
        f.arrow((x1 + 22, yl), (x2 + 30, yr), "bf-ln bf-blue", 7, "bf-fblue")
    f.text(((x1 + x2) / 2, bot + 26), "R", "bf-t bf-it"); f.text(((x2 + x3) / 2, bot + 26), "R′", "bf-t bf-it")
    return f.svg("R 和 R′ 上方的柱体被沿 θ 分成若干 3-cell；相邻柱体里共享边界的 3-cell 之间连边")


# 图 6.28：图 6.26 例子里各非临界区域上方的 3-cell（坐标取自原书比例，缩放 0.5）
def fig_6_28():
    s = 0.5
    S = lambda p: (p[0] * s, p[1] * s)
    f = Fig(640, 420)
    f.poly([S(p) for p in [(137, 52), (1205, 630), (1205, 688), (1143, 686), (137, 140)]], "bf-obs")
    f.poly([S(p) for p in [(137, 285), (652, 571), (137, 571)]], "bf-obs")
    f.rect(*S((137, 688)), (1205 - 137) * s, (775 - 688) * s, "bf-obs")
    f.line(S((137, 571)), S((652, 571)), "bf-ln")
    for d in ["M342,571 Q335,630 360,688", "M500,688 Q480,590 652,571", "M652,571 Q700,620 718,688", "M652,571 L890,688",
              "M652,571 L930,571", "M652,571 Q735,530 762,478", "M652,571 Q500,470 585,383", "M467,320 Q410,365 380,418",
              "M865,535 Q815,620 830,688", "M972,595 Q965,640 952,688"]:
        pts = [float(v) * s for v in d.replace("M", "").replace("Q", " ").replace("L", " ").replace(",", " ").split()]
        cmd = "Q" if "Q" in d else "L"
        dd = f"M{pts[0]},{pts[1]} {cmd}" + " ".join(f"{pts[i]},{pts[i+1]}" for i in range(2, len(pts), 2))
        f.path(dd, "bf-ln bf-blue")
    for name, p in [("e_4", (150, 160)), ("e_2", (150, 268)), ("e_1", (148, 592)), ("e_3", (148, 668))]:
        f.text(S(p), name, "bf-t bf-it", size=12)
    labels = {"R_{13}": (262, 268), "R_{12}": (462, 378), "R_{11}": (592, 460), "R_{10}": (766, 534), "R_1": (285, 632),
              "R_2": (452, 627), "R_3": (617, 635), "R_4": (750, 655), "R_9": (808, 617), "R_6": (930, 627), "R_7": (1017, 662)}
    for t, p in labels.items():
        f.text(S(p), t, "bf-t bf-it", size=12)
    # R5、R8 太窄，像原书一样用箭头标出
    f.arrow(S((845, 790)), S((845, 690)), "bf-ln", 7); f.text(S((842, 812)), "R_5", "bf-t bf-it", size=12)
    f.arrow(S((950, 462)), S((880, 543)), "bf-ln", 7); f.text(S((978, 450)), "R_8", "bf-t bf-it", size=12)
    f.dot(S((652, 571)), 4); f.text(S((648, 600)), "x_1", "bf-t bf-it", size=12)
    f.dot(S((1143, 686)), 4); f.text(S((1125, 812)), "x_2", "bf-t bf-it", size=12)
    f.arrow(S((1130, 790)), S((1140, 700)), "bf-ln", 7)
    # 每个 3-cell 的杆的示意朝向（缩短的杆，点是杆的原点）
    rods = [(370, 311, 150), (370, 351, 180), (514, 425, 150), (514, 451, 180), (656, 491, 150), (656, 519, 180),
            (790, 515, 150), (735, 562, 180), (830, 562, 180), (760, 590, 180), (778, 606, 180), (735, 626, 180),
            (782, 648, 150), (810, 678, 180), (900, 564, 150), (880, 608, 150), (895, 646, 180), (1012, 637, 180),
            (245, 617, 180), (245, 657, 180), (410, 617, 180), (410, 655, 180), (566, 623, 180), (566, 660, 180)]
    for x, y, a in rods:
        p = S((x, y)); q = polar(p, 11, a)
        f.line(p, q, "bf-ln"); f.dot(p, 2.2)
    return f.svg("图 6.26 例子中各个非临界区域上方的 3-cell，以及每个 cell 里杆的示意朝向")


def fig_6_29():
    sc = 0.36
    top = {"A": ("R_1, [e_1, e_3]", 102, 97), "B": ("R_2, [e_1, e_3]", 332, 97), "C": ("R_3, [e_1, e_3]", 560, 97),
           "D": ("R_4, [e_1, e_3]", 797, 99), "E": ("R_9, [e_1, e_3]", 1025, 99), "F": ("R_{10}, [v_1, e_3]", 1253, 99),
           "G": ("R_5, [e_1, e_3]", 905, 206), "H": ("R_6, [e_1, e_3]", 1025, 327), "I": ("R_8, [v_1, e_3]", 1253, 327),
           "J": ("R_5, [e_4, v_1]", 323, 327), "K": ("R_6, [e_4, e_2]", 551, 327), "L": ("R_7, [e_4, e_3]", 798, 327),
           "M": ("R_8, [e_4, e_2]", 672, 448), "N": ("R_4, [e_4, v_1]", 323, 556), "O": ("R_9, [e_4, e_2]", 551, 556),
           "P": ("R_{10}, [e_4, e_2]", 779, 556), "Q": ("R_{11}, [e_4, e_2]", 1013, 554), "S": ("R_{12}, [e_4, e_2]", 1254, 554),
           "T": ("R_{13}, [e_4, e_2]", 1476, 552)}
    E1 = ["AB", "BC", "CD", "DE", "EF", "DG", "GH", "EH", "FI", "HI", "LH", "KL", "JK", "JN", "KO", "KM", "MP", "NO", "OP", "PQ", "QS", "ST"]
    bot = {"a": ("R_{13}, [e_2, e_4]", 240, 767), "b": ("R_{12}, [v_1, e_4]", 470, 767), "c": ("R_{11}, [e_3, e_4]", 698, 767),
           "d": ("R_{10}, [e_3, e_4]", 935, 769), "e": ("R_9, [e_3, e_4]", 1164, 864), "f": ("R_1, [e_3, e_1]", 238, 962),
           "g": ("R_2, [e_3, v_1]", 468, 962), "h": ("R_3, [e_3, e_4]", 696, 962), "i": ("R_4, [e_3, e_4]", 934, 960)}
    E2 = ["ab", "bc", "cd", "de", "ei", "ih", "hg", "gf"]
    f = Fig(600, 375)
    allp = {**top, **bot}
    P = {k: (x * sc + 20, y * sc - 5) for k, (_, x, y) in allp.items()}
    for e in E1 + E2:
        f.line(P[e[0]], P[e[1]], "bf-ln bf-blue")
    below = set("HIJNOPQST")   # 标签写在点下面的
    for k, (t, _, _) in allp.items():
        f.dot(P[k], 3.2)
        dy = 13 if k in below else -11
        if k in ("G", "M", "e"):
            f.text((P[k][0] + (-8 if k == "G" else 8), P[k][1]), "{" + t + "}", "bf-tm", "end" if k == "G" else "start", size=10)
        else:
            f.text((P[k][0], P[k][1] + dy), "{" + t + "}", "bf-tm", size=10)
    return f.svg("图 6.26 例子对应的路线图：每个顶点是 Cfree 里的一个 3-cell，每条边表示相邻 3-cell 之间穿过一个 2-cell")


def fig_6_34():
    f = Fig(360, 330)
    xl, xr = 90, 270
    f.arrow((xl, 300), (xl, 22), "bf-ln", 8, both=True)
    f.arrow((xr, 300), (xr, 22), "bf-ln", 8, both=True)
    def wave(y, amp, ph):
        pts = [(x, y + amp * math.sin((x - xl) / 40 + ph)) for x in range(60, 302, 6)]
        f.curve(pts, "bf-ln")
    for y, amp, ph, lab in [(255, 7, 0.5, "f_1"), (150, 9, 2.0, "f_j"), (110, 6, 1.0, "f_{j+1}"), (55, 8, 3.0, "f_ℓ")]:
        wave(y, amp, ph); f.text((236, y - 16), lab, "bf-t bf-it", size=12)
    for y0 in (210, 74):
        for k in range(3):
            f.dot((140, y0 + k * 9), 2.2)
    f.line((xl, 185), (xr, 185), "bf-ln bf-blue bf-w3")
    f.text((236, 173), "C_{i−1}", "bf-t bf-it", size=12)
    return f.svg("在每个 k-cell C_{i−1} 上方形成一个柱体，多项式 f1, …, fℓ 把它切成 k 维的截面和 k+1 维的扇区")


def fig_6_36():
    f = Fig(420, 220)
    o = (60, 190)
    f.arrow(o, (310, 190), "bf-ln", 7); f.text((250, 205), "x_1", "bf-t bf-it")
    f.arrow(o, (60, 20), "bf-ln", 7); f.text((48, 26), "x_3", "bf-t bf-it")
    f.arrow(o, (100, 150), "bf-ln", 7); f.text((112, 146), "x_2", "bf-t bf-it")
    c = (250, 95)
    f.ellipse(c, 140, 52, "bf-sblue")
    f.path(f"M{c[0] - 90},{c[1] + 2} Q{c[0]},{c[1] + 34} {c[0] + 90},{c[1] + 2}", "bf-ln")
    f.path(f"M{c[0] - 72},{c[1] + 10} Q{c[0]},{c[1] - 16} {c[0] + 72},{c[1] + 10}", "bf-ln")
    return f.svg("ℝ³ 中的一个实心环面（半代数集）")


def fig_6_41():
    f = Fig(520, 300)
    f.rect(10, 10, 500, 280, "bf-obs", 4)
    f.rect(26, 26, 468, 248, "bf-free")
    rng = random.Random(641)
    placed = []
    tries = 0
    while len(placed) < 46 and tries < 4000:
        tries += 1
        w, h = rng.choice([(rng.randint(10, 60), rng.randint(6, 26)), (rng.randint(5, 14), rng.randint(18, 70))])
        x, y = rng.uniform(34, 486 - w), rng.uniform(34, 266 - h)
        if all(x + w + 6 < a or a + c + 6 < x or y + h + 6 < b or b + d + 6 < y for a, b, c, d in placed):
            placed.append((x, y, w, h))
    for r in placed:
        f.rect(*r, "bf-samb")
    return f.svg("仓库管理员问题：一个矩形箱子里许多只能平移的轴对齐矩形")


FIGS = [
    dict(num="6.21", svg=fig_6_21(), caption="线段机器人 A 在 𝒲 = ℝ² 里既能平移也能转动；A 一端的圆点表示它的原点（不是模型的一部分）。C 同胚于 ℝ² × S¹。"),
    dict(num="6.27", svg=fig_6_27(), caption="在相邻的非临界区域 R、R′ 上方的柱体之间连边：横轴代表 xy 平面，竖轴是 θ。两个 3-cell 如果有公共的 2-cell 边界（同一对特征），就在路线图里连起来；箭头示意几条这样的连接，其中一条处理两个区间合并成一个的情形。"),
    dict(num="6.28", svg=fig_6_28(), caption="图 6.26 例子中各个非临界区域上方的 3-cell。每个 3-cell 用一根缩短的杆示意其中杆的大致朝向；每个非临界区域上方有一到三个 3-cell。蓝线是临界曲线。"),
    dict(num="6.29", svg=fig_6_29(), caption="图 6.26 例子对应的路线图。每个顶点是 C<sub>free</sub> 里的一个 3-cell，写成 {非临界区域, [两个接触特征]}；每条边表示两个相邻 3-cell 之间隔着一个 2-cell。可以看到它分成两个连通分量。"),
    dict(num="6.34", svg=fig_6_34(), caption="在每个 k-cell C<sub>i−1</sub> 上方形成一个柱体。一串按高度排好的多项式 f<sub>1</sub>, …, f<sub>ℓ</sub> 把柱体切成 k 维的截面（section）和 k+1 维的扇区（sector）。"),
    dict(num="6.36", svg=fig_6_36(), caption="例 6.8：假设半代数集是 ℝ³ 中的一个实心环面。Canny 算法先把它投影到 x<sub>1</sub>x<sub>2</sub> 平面找轮廓和临界点。"),
    dict(num="6.41", svg=fig_6_41(), caption="仓库管理员问题：矩形箱子里一堆只能平移的轴对齐矩形。看起来很简单，但运动规划已经是 PSPACE-hard（因此也是 NP-hard）。（矩形的摆放是随机生成的示意。）"),
]
