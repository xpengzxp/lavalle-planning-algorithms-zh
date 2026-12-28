"""第 10 章 序贯决策论。其余图由本章 18 个互动图或页面里已有的重画演示。"""
from bf import Fig


def fig_10_9():
    f = Fig(480, 250)
    x = (70, 70)
    # 原来的 S（实线围起来的区域）和加入 x_s 之后的 S（虚线）
    f.path("M190,240 Q200,120 330,80 Q400,62 450,70", "bf-ln")
    f.path("M250,170 Q280,40 340,30 Q400,24 440,70", "bf-dash")
    f.text((365, 150), "原来的 S", "bf-t")
    f.text((330, 18), "扩展后的 S", "bf-tm")
    xs = (300, 52)
    targets = [xs, (350, 95), (300, 125), (250, 175), (240, 230)]
    for t in targets:
        f.edge(x, t, 8, "bf-ln", head=7)
        f.circle(t, 8, "bf-node")
    f.circle(x, 8, "bf-node"); f.label(x, "x", "w", 10, "bf-t bf-it")
    f.label(xs, "x_s", "e", 11, "bf-t bf-it")
    f.text((95, 32), "u 下的一步前向投影", "bf-tm")
    return f.svg("x 在动作 u 下的一步前向投影落在扩展后的 S 里，并且其中一个状态是 x_s")


FIGS = [
    dict(num="10.9", svg=fig_10_9(),
         caption="非确定性 Dijkstra 的前沿（frontier）：对状态 x，如果存在动作 u ∈ U(x)，使它的一步前向投影整个落在更新后的 S 里，并且其中一个状态正是刚加入的 x<sub>s</sub>，就按 (10.64) 计算 x 的最坏情况代价到目标。"),
]
