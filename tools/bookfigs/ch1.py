"""第 1 章 引言：需要配图的原书图。图 1.16、1.18–1.20 已由 plan-use 互动图演示。"""
from bf import Fig


def fig_1_1():
    f = Fig(560, 230)
    # (a) 魔方：等轴测，三个可见面各 3×3
    import math
    ox, oy, s = 150, 16, 28          # 顶点（最上面的角）、格子边长
    ux, uy = s * math.cos(math.radians(30)), s * math.sin(math.radians(30))
    top = lambda i, j: (ox + (i - j) * ux, oy + (i + j) * uy)
    for i in range(3):
        for j in range(3):
            f.poly([top(i, j), top(i + 1, j), top(i + 1, j + 1), top(i, j + 1)], "bf-famb bf-cell")
    # 左前面（红）：从左角 top(0,3) 向下
    L0 = top(0, 3)
    left = lambda i, k: (L0[0] + i * ux, L0[1] + i * uy + k * s)
    for i in range(3):
        for k in range(3):
            f.poly([left(i, k), left(i + 1, k), left(i + 1, k + 1), left(i, k + 1)], "bf-fred bf-cell")
    # 右面（蓝）：从前角 top(3,3) 向右上
    R0 = top(3, 3)
    right = lambda i, k: (R0[0] + i * ux, R0[1] - i * uy + k * s)
    for i in range(3):
        for k in range(3):
            f.poly([right(i, k), right(i + 1, k), right(i + 1, k + 1), right(i, k + 1)], "bf-fblue bf-cell")
    f.text((150, 212), "(a) 魔方", "bf-tm")
    # (b) 15 数码
    x0, y0, c = 330, 22, 44
    f.rect(x0 - 3, y0 - 3, 4 * c + 6, 4 * c + 6, "bf-box bf-w2")
    for r in range(4):
        for q in range(4):
            n = r * 4 + q + 1
            if n == 16:
                continue
            f.rect(x0 + q * c + 2, y0 + r * c + 2, c - 4, c - 4, "bf-sblue", 4)
            f.text((x0 + q * c + c / 2, y0 + r * c + c / 2 + 1), str(n), "bf-t", size=17)
    f.text((x0 + 2 * c, 212), "(b) 15 数码滑块拼图", "bf-tm")
    return f.svg("魔方与 15 数码滑块拼图")


def fig_1_15():
    f = Fig(520, 150)
    f.rect(40, 18, 96, 44, "bf-box")
    f.text((88, 40), "状态机", "bf-t")
    f.polyline([(136, 40), (190, 40)], "bf-ln")
    f.arrow((190, 40), (190, 92), "bf-ln", 8)
    f.text((300, 82), "无限长的纸带", "bf-tm")
    bits = "10110101"
    x0, y = 160, 96
    for i, b in enumerate(bits):
        f.rect(x0 + i * 30, y, 30, 28, "bf-box")
        f.text((x0 + i * 30 + 15, y + 15), b, "bf-t")
    for k in range(3):
        f.dot((x0 + 8 * 30 + 18 + k * 13, y + 14), 2.8)
    f.text((260, 140), "读写头每次读、写一格，并左右移动一格", "bf-tm")
    return f.svg("图灵机：一个有限状态机加一条无限长的纸带")


def fig_1_17():
    f = Fig(540, 190)
    # 机器人：方块身体 + 两个轮子 + 伸出的手臂和夹爪
    f.rect(40, 26, 92, 50, "bf-box")
    f.text((86, 44), "图灵", "bf-t")
    f.text((86, 62), "机器人", "bf-t")
    f.circle((56, 84), 8, "bf-node"); f.circle((116, 84), 8, "bf-node")
    f.polyline([(132, 40), (186, 40), (186, 92)], "bf-ln bf-w2")
    f.polyline([(176, 92), (176, 108), (196, 108), (196, 92)], "bf-ln")
    # 一排开关
    x0, y, w = 150, 118, 38
    for i in range(9):
        f.rect(x0 + i * w, y, w, 30, "bf-box")
        xl, xr = x0 + i * w + 12, x0 + i * w + 26
        if i in (0, 2, 3, 6, 8):   # 开关拨向右上：/
            f.line((xl, y + 24), (xr, y + 6), "bf-ln bf-w2"); f.dot((xl, y + 24), 3.4)
        else:                       # 拨向右下：\
            f.line((xl, y + 6), (xr, y + 24), "bf-ln bf-w2"); f.dot((xr, y + 24), 3.4)
    for k in range(3):
        f.dot((x0 + 9 * w + 16 + k * 13, y + 15), 2.8)
    f.text((x0 + 4.5 * w, 172), "无限长的一排开关（开关的朝向就是纸带上的 0 / 1）", "bf-tm")
    return f.svg("用一个机器人和一排无限长的开关来模拟图灵机")


FIGS = [
    dict(num="1.1", svg=fig_1_1(),
         caption="魔方 (a)、滑块拼图 (b) 等智力玩具都是离散规划问题：状态有限，每一步的动作也有限。"),
    dict(num="1.2", photo=("par1.pdf", 3),
         desc="原书这张图是三维渲染：两根像拧在一起的回形针那样相互缠绕的金属弯管（Alpha 1.0 拼图），配一串分解动作，展示怎样一步步把两根管子分开。目标是让两根管子彻底分离，管子不能变形，只能整体平移和转动。",
         caption="Alpha 1.0 拼图：把缠在一起的两根弯管分开。它没有魔方那样规则的结构，必须在连续空间里规划；5.5 节的方法在普通 PC 上几分钟就能解出。"),
    dict(num="1.3", photo=("par1.pdf", 4),
         desc="原书这张图是一组六幅 CAD 渲染图：雨刮器电机（绿色）在汽车车身的空腔里一步步移进、移出，周围是灰色的车身钣金。规划软件算出的就是这条不碰车身的移动路线。",
         caption="汽车装配：把雨刮器电机装进（或取出）车身空腔，由 Kineo CAM 的运动规划软件解出。"),
    dict(num="1.5", photo=("par1.pdf", 5),
         desc="原书这张图是三维渲染：房间里三个带机械臂的移动机器人一起抬着一架三角钢琴，在家具之间移动；上方两幅是俯视图，下方是透视图。机器人、钢琴和地板构成闭合运动链，所以比单个机器人难得多。",
         caption="用三个移动机器人搬钢琴：这就是「钢琴搬运工问题」（Piano Mover’s Problem）名字的由来。"),
    dict(num="1.7", photo=("par1.pdf", 5),
         desc="原书这张图是六幅灰度地图，(a)→(f) 是同一次建图的不同阶段。白色是已经确认为空的区域，黑线是检测到的墙。机器人在 Intel 研究实验室里边走边用激光测距，地图从一小块逐渐扩展到整层楼，最后得到一张完整的平面图。",
         caption="移动机器人一边定位一边建图（Intel Research Lab），靠激光扫描和在信息空间上的贝叶斯计算完成。"),
    dict(num="1.12", photo=("par1.pdf", 8),
         desc="原书这张图有两幅：(a) 一张俯视的规划结果，方形场地里散落着障碍，一辆只能前进、而且只能左转的车走出一条由许多左转圆圈连起来的黄色路径，背景里是规划算法生长出的红、蓝搜索树；(b) 一张照片：为把空客 A380 的部件运过法国村镇而专门设计的超长卡车，有 20 根转向轴，旁边站着非完整规划的先驱 Jean-Paul Laumond。",
         caption="(a) 和微分约束玩一玩：一辆只能前进、只能左转的车也能绕开障碍到达目标，这对规划算法来说很容易；(b) Kineo CAM 为运送 A380 部件的巨型卡车开发了非完整规划软件，要满足 20 根转向轴带来的微分约束。"),
    dict(num="1.14", photo=("par1.pdf", 9),
         desc="原书这张图左边是几种常见药物分子的球棍模型（咖啡因、布洛芬、尼古丁、THC），右边是 AutoDock 软件里蛋白质与配体对接的三维模型：小分子要钻进蛋白质表面的空腔里。",
         caption="药物分子与分子对接（docking）：判断一个柔性分子能否在满足能量等约束的前提下钻进蛋白质的空腔，和图 1.3 的装配问题非常像。"),
    dict(num="1.15", svg=fig_1_15(),
         caption="Church–Turing 论题：「算法」这个概念等价于图灵机，也就是一个有限状态机加一条可以读写的无限长纸带。"),
    dict(num="1.17", svg=fig_1_17(),
         caption="用一个机器人和一排无限长的开关也能模拟图灵机。不过机器人和物理世界的交互还能产生很多超出图灵模型的行为。"),
]
