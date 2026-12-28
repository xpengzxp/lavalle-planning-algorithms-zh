"""第 12 章 感知不确定下的规划。其余图由本章 18 个互动图演示。
颜色沿用 Part III / 第 12 章：深灰 = 障碍，黄 = 当前可见区域 V(x)，蓝 = 机器人与轨迹。"""
import math
from bf import Fig, polar

FREE = 'style="stroke:none"'


def corridor(f, pts, w=8):
    """在深色障碍上画一条宽 w 的自由走廊（用背景色的粗线）。"""
    f.polyline(pts, "bf-ln", f'style="stroke:var(--surface-2);stroke-width:{w};stroke-linecap:square"')


def vis_poly(P, p, n=720):
    """简单多边形 P 内点 p 的可见多边形（射线法：均匀射线 + 每个顶点两侧各一条）。"""
    edges = list(zip(P, P[1:] + P[:1]))
    angs = [2 * math.pi * k / n for k in range(n)]
    for v in P:
        a = math.atan2(v[1] - p[1], v[0] - p[0])
        angs += [a - 1e-4, a + 1e-4]
    out = []
    for a in sorted(x % (2 * math.pi) for x in angs):
        d = (math.cos(a), math.sin(a)); best = 1e9
        for (ax, ay), (bx, by) in edges:
            ex, ey = bx - ax, by - ay
            den = d[0] * ey - d[1] * ex
            if abs(den) < 1e-12:
                continue
            t = ((ax - p[0]) * ey - (ay - p[1]) * ex) / den
            s = ((ax - p[0]) * d[1] - (ay - p[1]) * d[0]) / den
            if t > 1e-9 and -1e-9 <= s <= 1 + 1e-9:
                best = min(best, t)
        out.append((p[0] + best * d[0], p[1] + best * d[1]))
    return out


def fig_12_5():
    f = Fig(560, 210)
    # 左：三角形的尖与箭头形障碍的凹顶点互相可见，射线只能朝三角形那边向外延伸
    tip, notch = (110, 150), (232, 150)
    f.poly([(68, 82), (150, 82), tip])
    f.poly([(212, 70), (244, 70), (270, 150), (244, 200), (216, 200), notch])
    f.line(tip, notch, "bf-dash")
    f.arrow(tip, (40, 150), "bf-ln", 7)
    # 右：双切线，两头都向外延伸
    a, b = (380, 118), (470, 118)
    f.poly([(340, 50), (420, 50), a])
    f.poly([b, (430, 190), (515, 190)])
    f.line(a, b, "bf-dash")
    f.arrow(a, (318, 118), "bf-ln", 7); f.arrow(b, (540, 118), "bf-ln", 7)
    return f.svg("从一对互相可见的顶点向外延伸射线；右边是双切线的情形")


def fig_12_6():
    f = Fig(300, 170)
    apex, l, r = (150, 75), (88, 150), (212, 150)
    f.poly([apex, l, r])
    for base in (l, r):
        dx, dy = apex[0] - base[0], apex[1] - base[1]
        k = 62 / math.hypot(dx, dy)
        f.arrow(apex, (apex[0] + dx * k, apex[1] + dy * k), "bf-ln", 7)
    f.dot(apex, 3.6)
    return f.svg("反射顶点：从两条相邻边向外延伸两条射线")


def fig_12_24():
    f = Fig(470, 270)
    f.poly([(85, 12), (128, 25), (110, 58), (160, 95), (152, 142), (252, 168), (252, 195), (130, 200), (18, 162), (58, 103), (42, 35)])
    f.poly([(262, 58), (305, 58), (405, 158), (360, 250), (250, 252), (248, 232), (328, 210), (335, 130), (275, 82)])
    xi, xg = (8, 104), (402, 104)
    path = [xi, (56, 104), (38, 33), (84, 6), (305, 53), xg]
    f.polyline(path, "bf-path bf-blue")
    for a, b in zip(path[2:], path[3:]):
        f.head(b, a, 9)
    f.dot(xi, 3.6); f.dot(xg, 3.6)
    f.label(xi, "x_I", "n", 8, "bf-t bf-it"); f.label(xg, "x_G", "ne", 6, "bf-t bf-it")
    return f.svg("VisBug：机器人沿边界走一小段，之后直接朝可见的顶点和目标走")


def fig_12_37():
    f = Fig(600, 150)
    ibeam = [(0, 0), (100, 0), (100, 22), (62, 22), (62, 58), (100, 58), (100, 80), (0, 80), (0, 58), (38, 58), (38, 22), (0, 22)]
    def place(ps, ox, oy, sx=1, sy=1, skew=0):
        return [(ox + x * sx + skew * y, oy + y * sy) for x, y in ps]
    f.poly(place(ibeam, 20, 30), "bf-free")
    f.poly(place(ibeam, 170, 40, 1.25, 0.8, 0.35), "bf-free")
    f.curve(place(ibeam, 340, 30, 0.9, 1.05), "bf-free", close=True)
    # 卷曲的那个：竖杆换成来回弯折的走廊，但间隙事件发生的方式不变
    f.curve(place(ibeam, 470, 28, 1.15, 1.1, -0.25), "bf-free", close=True)
    for x, s in [(70, "多边形"), (235, "拉伸、斜切"), (385, "曲线边界"), (530, "曲线 + 变形")]:
        f.text((x, 140), s, "bf-tm")
    return f.svg("几个产生相同间隙导航树的环境")


def env_tree(k):
    """例 12.8 的递归走廊：返回 (线段列表, 宽, 高)，入口在 (宽/2, 0)。"""
    if k == 1:
        segs = [[(8, 0), (8, 40)], [(8, 10), (16, 10)], [(8, 22), (0, 22)], [(8, 34), (16, 34)]]
        return segs, 16, 40
    cs, cw, ch = env_tree(k - 1)
    gap = 6 * k
    W = 3 * cw + 2 * gap
    segs = [[(W / 2, 0), (W / 2, 10)], [(cw / 2, 10), (W - cw / 2, 10)]]
    for i in range(3):
        ox = i * (cw + gap)
        segs.append([(ox + cw / 2, 10), (ox + cw / 2, 20)])
        segs += [[(ox + x, 20 + y) for x, y in s] for s in cs]
    return segs, W, ch + 20


def fig_12_40():
    f = Fig(520, 150)
    x = 16
    for k in (1, 2, 3):
        segs, w, h = env_tree(k)
        oy = 20
        for s in segs:
            f.polyline([(x + a, oy + b) for a, b in s], "bf-ln bf-w2")
        f.text((x + w / 2, 140), f"k = {k}", "bf-tm")
        x += w
        if k < 3:
            f.arrow((x + 14, 60), (x + 44, 60), "bf-ln", 7)
            x += 60
    return f.svg("一列困难的追逃问题，每个比前一个多需要一个追捕者")


ENV41 = [(110, 20), (170, 20), (170, 40), (270, 40), (270, 65), (170, 65), (170, 140), (260, 140), (260, 200), (230, 200), (230, 165),
         (170, 165), (170, 200), (110, 200), (110, 165), (50, 165), (50, 200), (20, 200), (20, 140), (110, 140)]


def fig_12_41():
    f = Fig(300, 225)
    p = (140, 100)
    f.rect(8, 8, 284, 205, "bf-obs")
    f.poly(ENV41, "bf-free")
    f.poly(vis_poly(ENV41, p), "bf-samb")
    f.dot(p, 3.6); f.label(p, "p", "e", 7, "bf-t bf-it")
    for q in [(248, 53), (245, 190), (35, 190)]:
        f.text(q, "e?", "bf-t", dy=4, size=12)
    return f.svg("黄色是 p 处的可见区域；每个间隙后面的阴影部分可能藏着逃逸者")


def fig_12_43():
    f = Fig(600, 130)
    c = (60, 60)
    f.circle(c, 40, "bf-sblue")
    for a in range(0, 360, 45):
        f.arrow(polar(c, 40, a), polar(c, 54, a), "bf-ln", 6)
    f.dot(c, 3)
    # (b) 视角有限、距离无限
    o = (140, 100)
    f.poly([o, polar(o, 85, 40), polar(o, 85, 0)], "bf-sblue")
    for a in (34, 24, 14, 4):
        f.arrow(polar(o, 72, a), polar(o, 92, a), "bf-ln", 6)
    f.dot(o, 3.4)
    # (c) 一条能转动的射线
    o = (270, 100)
    f.arrow(o, (360, 100), "bf-ln", 7); f.dot(o, 3.4)
    # (d) 有限距离 + 转动的视锥（类似相机）
    o = (390, 100)
    f.path(f"M{o[0]},{o[1]} L{polar(o, 80, 45)[0]:.1f},{polar(o, 80, 45)[1]:.1f} A80,80 0 0 1 {o[0] + 80},{o[1]} Z", "bf-sblue")
    f.dot(o, 3.4)
    # (e) 三条能转动的射线
    o = (520, 80)
    for a in (115, 8, -14):
        f.arrow(o, polar(o, 55, a), "bf-ln", 7)
    f.dot(o, 3.4)
    for x, s in [(60, "(a)"), (175, "(b)"), (315, "(c)"), (430, "(d)"), (545, "(e)")]:
        f.text((x, 126), s, "bf-tm")
    return f.svg("几种逃逸者检测模型")


def hook(f, base, d, L=34, h=12):
    """从主体边界 base 朝方向 d（单位向量）伸出的一条细走廊，末端拐一个小钩。"""
    e = (base[0] + d[0] * L, base[1] + d[1] * L)
    n = (-d[1], d[0])
    corridor(f, [base, e, (e[0] + n[0] * h, e[1] + n[1] * h)], 7)
    return e


def fig_12_56():
    f = Fig(560, 235)
    # (a) 主体 + 七条带钩的走廊 a–g
    f.rect(6, 6, 290, 200, "bf-obs")
    f.rect(80, 62, 120, 90, "bf-free", 0)
    labels = {}
    for s, base, d in [("a", (82, 85), (-1, 0)), ("g", (115, 64), (0, -1)), ("f", (170, 64), (0, -1)),
                       ("e", (198, 75), (1, 0)), ("d", (198, 132), (1, 0)), ("c", (165, 150), (0, 1)), ("b", (100, 150), (0, 1))]:
        e = hook(f, base, d, 40)
        labels[s] = e
        f.label(((base[0] + e[0]) / 2, (base[1] + e[1]) / 2), s, "w" if d[1] else "n", 9, "bf-tinv bf-it")
    f.rect(80, 62, 120, 90, "bf-free", 0)
    f.text((150, 225), "(a)", "bf-tm")
    # (b) 三角形，底边上可以有任意多对「脚」
    A, L, R = (430, 22), (320, 190), (545, 190)
    f.poly([A, L, R], "bf-free")
    for x0 in (334, 356, 380, 500, 522):
        f.polyline([(x0, 190), (x0 + 4, 198), (x0 + 14, 198), (x0 + 18, 190)], "bf-ln")
    f.text((450, 200), "…", "bf-t", size=16)
    f.text((432, 225), "(b)", "bf-tm")
    return f.svg("两个会出现再污染的追逃问题")


FIGS = [
    dict(num="12.5", svg=fig_12_5(), caption="只要可能，就从每一对互相可见的顶点向外延伸射线。右边那种情形就是图 6.10 的双切线；不过这里是朝外延伸，而可见性图要求的是朝里。"),
    dict(num="12.6", svg=fig_12_6(), caption="反射顶点（reflex vertex）：如果某个顶点处的内角大于 π，就从与它相邻的两条边各向外延伸一条射线。"),
    dict(num="12.17", photo=("ch12.pdf", 17), desc="原书这张图是一张照片：一辆六轮的越野无人车停在雪地树林里，车顶装着激光雷达等传感器。", caption="越野无人车 XUV 装有激光雷达等传感器，用 Stentz 算法（D*）导航（照片由 General Dynamics Robotic Systems 提供）。"),
    dict(num="12.24", svg=fig_12_24(), caption="半径不受限的 VisBug 策略：机器人先沿障碍边界走到能看见更远处的地方，然后直接朝看得见的顶点走，最后直奔 x<sub>G</sub>。"),
    dict(num="12.37", svg=fig_12_37(), caption="这几个环境产生相同的间隙导航树，所以在导出 I-space 的分辨率下它们是等价的。机器人不能测距离，也不在乎墙是直的还是弯的，这些对导航任务都不重要。尽管如此，它走出的路线按欧氏距离计算仍然是最优的。（补充：原书画了六个形状，这里只画四个示意，弯折的程度与原书不同。）"),
    dict(num="12.40", svg=fig_12_40(), caption="例 12.8：序列中每一组走廊都比前一组多需要一个追捕者，因为要多出一个追捕者守住汇合处。图中每条线代表一条细走廊；k 是需要的追捕者人数；原书画到第四层，这里只画前三层。"),
    dict(num="12.41", svg=fig_12_41(), caption="回顾图 11.15。每个间隙后面都是环境的一部分，那里可能有、也可能没有逃逸者。（补充：环境是我们自己搭的，黄色区域是用射线法算出来的可见多边形 V(p)；原书 (a)(b) 两个子图，这里合成了一个。）"),
    dict(num="12.43", svg=fig_12_43(), caption="几种逃逸者检测模型：(a) 全向、距离无限；(b) 视角有限；(c) 一条能转动的可见射线；(d) 距离有限、视锥能转动，和相机模型很接近；(e) 三条能转动的可见射线。"),
    dict(num="12.55", photo=("ch12.pdf", 40), kind="原书线图，未重绘",
         desc="原书这张图是图 12.42 那个弯弯曲曲的环境（左边一串向左凸的「手指」，右边一个大弯），上面画满了拐点射线和双切射线，还有一条虚线表示机器人走过的路线，终点在右下方。曲线太复杂，重画会失真，做习题时请对照原图。",
         caption="机器人在一开始未知的环境里走过的一条路线，终点在右下方。"),
    dict(num="12.56", svg=fig_12_56(), caption="两个涉及再污染的追逃问题：(a) 主体连着 a–g 七条带钩的细走廊；(b) 底边上可以挂任意多对「脚」的三角形。（补充：(a) 里走廊的位置按原图的大致布局摆放。）"),
]
