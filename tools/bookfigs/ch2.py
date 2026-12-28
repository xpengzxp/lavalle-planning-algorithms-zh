"""第 2 章 离散规划。图 2.3–2.5、2.7–2.9、2.12、2.14–2.21 已由互动图或页面里的算法框演示。"""
from bf import Fig

STATES = "abcde"
# 图 2.8 的五状态例子：(起点, 终点, 代价)
LABEL_T = {("b", "d"): 0.62, ("c", "a"): 0.62}   # 长边的标签放远一点，免得和短边挤在一起


def edge_label(f, p, q, w, t=0.3, off=8, cls="bf-tm"):
    import math
    ang = math.atan2(q[1] - p[1], q[0] - p[0])
    x, y = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
    f.text((x + off * math.sin(ang), y - off * math.cos(ang)), str(w), cls)


EDGES = [("a", "a", 2), ("a", "b", 2), ("b", "c", 1), ("b", "d", 4),
         ("c", "a", 1), ("c", "d", 1), ("d", "c", 1), ("d", "e", 1)]


def fig_2_2():
    # 自己设计的一个迷宫：# 是涂黑的格子（障碍），. 是可以走的格子
    rows = [
        "###############",
        "#.....#.......#",
        "#.###.#.#####.#",
        "#.#...#.#...#.#",
        "#.#.###.#.#.#.#",
        "#.#.....#.#...#",
        "#.#######.###.#",
        "#.....#...#...#",
        "#####.#.###.###",
        "#.....#.......#",
        "###############",
    ]
    c = 22
    f = Fig(len(rows[0]) * c + 20, len(rows) * c + 20)
    for r, row in enumerate(rows):
        for q, ch in enumerate(row):
            f.rect(10 + q * c, 10 + r * c, c, c, "bf-obs" if ch == "#" else "bf-free")
    f.circle((10 + 1.5 * c, 10 + 1.5 * c), 6, "bf-fblue")
    f.circle((10 + 13.5 * c, 10 + 9.5 * c), 6, "bf-fpink")
    return f.svg("用涂黑的格子拼出的迷宫：涂黑的格子对应的顶点和边从状态转移图里删掉")


def pseudo_2_6():
    L = [
        ("Q.Insert(x<sub>G</sub>) and mark x<sub>G</sub> as visited", 0),
        ('<span class="kw">while</span> Q not empty <span class="kw">do</span>', 0),
        ("x′ ← Q.GetFirst()", 1),
        ('<span class="kw">if</span> x′ = x<sub>I</sub>', 1),
        ('<span class="kw">return</span> SUCCESS', 2),
        ('<span class="kw">forall</span> u<sup>−1</sup> ∈ U<sup>−1</sup>(x′)', 1),
        ("x ← f<sup>−1</sup>(x′, u<sup>−1</sup>)", 2),
        ('<span class="kw">if</span> x not visited', 2),
        ("Mark x as visited", 3),
        ("Q.Insert(x)", 3),
        ('<span class="kw">else</span>', 2),
        ("Resolve duplicate x", 3),
        ('<span class="kw">return</span> FAILURE', 0),
    ]
    lines = "\n".join(f'<span class="ln">{"    " * ind}{s}</span>' for s, ind in L)
    return ('<div class="box algo"><div class="box-title">BACKWARD SEARCH（通用反向搜索模板）</div>'
            f'<div class="pseudo">\n{lines}\n</div></div>')


def fig_2_10():
    f = Fig(600, 250)
    xs = {s: 70 + i * 115 for i, s in enumerate(STATES)}
    top, bot = 42, 205
    for s in STATES:
        f.node((xs[s], top), s, 14)
        f.node((xs[s], bot), s, 14)
    f.text((590, top - 26), "第 k+1 阶段", "bf-tm", "end")
    f.text((590, bot + 27), "第 k 阶段", "bf-tm", "end")
    for a, b, w in EDGES:
        p, q = (xs[a], bot), (xs[b], top)
        f.edge(p, q, 14, "bf-ln", head=7)
        # 代价写在靠近起点的一段上，避免交叉处看不清
        edge_label(f, p, q, w, LABEL_T.get((a, b), 0.28), 9, "bf-t")
    return f.svg("把五状态例子的状态复制两份：下面一行是当前阶段，上面一行是下一阶段，边上标的是代价")


def trellis(ncol, terminate):
    """图 2.11（固定 K）与图 2.13（可变长度）：把两层图横过来复制若干次。"""
    f = Fig(700 if terminate else 620, 300)
    x00 = 80 if terminate else 50
    gap = 140 if terminate else 112
    cols = [x00 + k * gap for k in range(ncol)]
    ys = {s: 36 + i * 56 for i, s in enumerate(STATES)}
    for s in STATES:
        if terminate:
            f.text((28, ys[s]), "⋯", "bf-t", size=16)
        for x in cols:
            f.node((x, ys[s]), s, 11, size=12)
    for k in range(ncol - 1):
        x0, x1 = cols[k], cols[k + 1]
        if terminate:
            for s in STATES:   # 终止动作 u_T：代价 0 的虚线
                f.arrow((x0 + 11, ys[s]), (x1 - 11, ys[s]), "bf-dash", 6, "bf-head")
                f.text((x0 + 30, ys[s] - 7), "0", "bf-tm")
        for a, b, w in EDGES:
            if a == b:
                if terminate:   # 和虚线错开：画成上方的弧
                    f.edge((x0, ys[a]), (x1, ys[b]), 11, "bf-ln", bend=-26, label=str(w), lcls="bf-tm", head=6)
                else:
                    f.edge((x0, ys[a]), (x1, ys[b]), 11, "bf-ln", head=6)
                    f.text(((x0 + x1) / 2, ys[a] - 9), str(w), "bf-tm")
                continue
            p, q = (x0, ys[a]), (x1, ys[b])
            f.edge(p, q, 11, "bf-ln", head=6)
            edge_label(f, p, q, w, LABEL_T.get((a, b), 0.3))
    if terminate:
        f.text((350, 292), "← 阶段可以一直往左延伸（反向值迭代）", "bf-tm")
    else:
        f.text((310, 292), "从左往右是阶段 1, 2, …, 5；从左边任一状态沿边走到右边，就是一个 K = 4 步的计划", "bf-tm")
    label = ("可变长度计划：在每个阶段加上代价为 0 的终止动作（虚线），阶段无限向左延伸" if terminate
             else "把两层图横过来复制 K 次，得到从左到右的多阶段图")
    return f.svg(label)


FIGS = [
    dict(num="2.2", svg=fig_2_2(),
         caption="把一些格子涂黑当作障碍，就得到各种迷宫式的规划问题。涂黑格子对应的顶点和与它相连的边都从状态转移图里删掉；加一圈外墙，X 就变成有限集。蓝点、粉点是示意的起点和终点。"),
    dict(num="2.6", html=pseudo_2_6(),
         caption="通用反向搜索模板：从 x<sub>G</sub> 出发，沿反向转移 f<sup>−1</sup> 扩展，直到碰到 x<sub>I</sub>。它和图 2.4 的前向模板完全对称。"),
    dict(num="2.10", svg=fig_2_10(),
         caption="往前推进一个阶段的所有可能：把图 2.8 的状态复制两份，一份是当前阶段，一份是下一阶段。值迭代每一轮就是在这张两层图上取最小值。"),
    dict(num="2.11", svg=trellis(5, False),
         caption="把图 2.10 横过来复制 K = 4 次，就能一眼看出从初始状态出发、从左往右走到任一终态的所有方式。值迭代的计算会自动挑出最优路线。"),
    dict(num="2.13", svg=trellis(5, True),
         caption="可变长度计划的值迭代：和固定 K = 4 的情形相比，每个阶段多了终止动作 u<sub>T</sub>（虚线，代价 0），而且阶段可以无限向左延伸，于是所有有限长度的计划都被考虑进来。"),
]
