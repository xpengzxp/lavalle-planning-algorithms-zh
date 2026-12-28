"""第 13 章 微分模型。其余图由本章 23 种互动图或页面里已有的重画演示。
颜色沿用 Part IV：蓝 = 系统本体，橙 = 动作 / 外力。"""
import math
from bf import Fig, polar


def dim(f, a, b, off, s, cls="bf-t bf-it", side=1):
    """尺寸线：在 a→b 的法向偏移 off 处画双向箭头，两端画延长虚线，中点标 s。"""
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy); nx, ny = -dy / n * off, dx / n * off
    a2, b2 = (a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny)
    f.line(a, (a2[0] + nx * .25, a2[1] + ny * .25), "bf-thin"); f.line(b, (b2[0] + nx * .25, b2[1] + ny * .25), "bf-thin")
    f.arrow(a2, b2, "bf-ln", 7, both=True)
    m = ((a2[0] + b2[0]) / 2 + nx * .45 * side, (a2[1] + b2[1]) / 2 + ny * .45 * side)
    f.text(m, s, cls, dy=4)


def angle_arc(f, c, r, a0, a1, s, lr=None):
    """数学方向（y 朝上）的角 a0→a1 的圆弧，末端带箭头，并在中间标 s。"""
    p0, p1 = polar(c, r, a0), polar(c, r, a1)
    sweep = 0 if a1 > a0 else 1
    f.path(f"M{p0[0]:.1f},{p0[1]:.1f} A{r},{r} 0 0 {sweep} {p1[0]:.1f},{p1[1]:.1f}", "bf-ln")
    f.head(p1, polar(c, r, a1 - (6 if a1 > a0 else -6)), 7)
    f.text(polar(c, lr or r + 12, (a0 + a1) / 2), s, "bf-t bf-it", dy=4)


def fig_13_2():
    f = Fig(300, 250)
    o = (150, 130)
    f.poly([(118, 68), (178, 68), (178, 192), (118, 192), (88, 155), (88, 105)], "bf-sblue")
    for y in (52, 200):
        f.rect(120, y, 60, 8, "bf-fblue")
    f.rect(146, 60, 8, 8, "bf-box"); f.rect(146, 192, 8, 8, "bf-box")
    f.arrow(o, (262, 130), "bf-ln", 8); f.text((272, 134), "x", "bf-t bf-it")
    f.arrow((150, 205), (150, 18), "bf-ln", 8); f.text((162, 20), "y", "bf-t bf-it")
    f.dot(o, 3)
    f.line((182, 56), (232, 56), "bf-dash"); f.line((182, 204), (232, 204), "bf-dash")
    f.arrow((225, 56), (225, 204), "bf-ln", 7, both=True); f.text((236, 100), "L", "bf-t bf-it")
    f.line((150, 210), (150, 236), "bf-dash"); f.line((180, 210), (180, 236), "bf-dash")
    f.arrow((150, 232), (180, 232), "bf-ln", 6, both=True); f.text((165, 248), "r", "bf-t bf-it")
    return f.svg("差速驱动机器人的参数：两轮间距 L、轮半径 r，坐标原点在两轮轴的中点")


def fig_13_5():
    f = Fig(300, 230)
    o = (120, 140)
    f.arrow(o, (275, 140), "bf-ln", 8); f.text((285, 144), "x", "bf-t bf-it")
    f.arrow(o, (120, 14), "bf-ln", 8); f.text((132, 16), "y", "bf-t bf-it")
    th = 60
    a, b = polar(o, 75, th), polar(o, 75, th + 180)
    f.polyline([a, b], "bf-ln bf-blue", 'style="stroke-width:8;stroke-linecap:butt"')
    f.line(a, polar(o, 108, th), "bf-dash")
    angle_arc(f, o, 42, 0, th, "θ", 56)
    # r：从轮心到轮缘，画在轮子左上方
    dim(f, o, a, -20, "r")
    return f.svg("俯视的独轮车：动作 u_ω 改变轮子的朝向 θ")


def fig_13_9():
    f = Fig(260, 250)
    piv = (90, 30)
    th = 25
    L = 175
    m = (piv[0] + L * math.sin(math.radians(th)), piv[1] + L * math.cos(math.radians(th)))
    f.line(piv, (piv[0], 235), "bf-dash")
    f.line(piv, m, "bf-ln")
    # θ 从竖直方向量到摆绳（数学方向角：竖直向下 = -90°）
    angle_arc(f, piv, 105, -90, -90 + th, "θ", 118)
    dim(f, piv, m, -22, "L")
    f.circle(m, 9, "bf-fblue")
    f.arrow((m[0], m[1] + 9), (m[0], m[1] + 34), "bf-ln", 7)
    f.text((m[0] + 10, m[1] + 30), "mg", "bf-t bf-it", "start")
    return f.svg("单摆：长 L 的轻绳挂着质量 m 的质点，θ 是偏离竖直方向的角度")


def fig_13_10():
    f = Fig(320, 210)
    blob = [(150, 18), (205, 40), (215, 95), (190, 170), (140, 195), (82, 165), (55, 100), (80, 45)]
    f.curve(blob, "bf-sblue", close=True)
    p, q = (120, 125), (198, 46)
    f.dot(p, 3.4); f.label(p, "p", "e", 7, "bf-t bf-it")
    f.arrow(p, q, "bf-ln", 7); f.text((150, 78), "r", "bf-t bf-it", dx=-8)
    f.arrow((270, 82), q, "bf-ln bf-org bf-w2", 9, "bf-forg"); f.text((280, 90), "f", "bf-t bf-it")
    f.dot(q, 3)
    f.text((92, 82), "𝒜", "bf-t", size=16)
    return f.svg("作用在 A 上 r 处的力 f 对 p 产生的力矩是 r × f")


def fig_13_11():
    f = Fig(300, 260)
    o = (95, 175)
    X, Y, Z = (270, 175), (30, 245), (95, 20)
    f.arrow(o, X, "bf-ln", 8); f.text((282, 179), "x", "bf-t bf-it")
    f.arrow(o, Z, "bf-ln", 8); f.text((107, 24), "z", "bf-t bf-it")
    f.arrow(o, Y, "bf-ln", 8); f.text((24, 236), "y", "bf-t bf-it")
    v = (200, 112)
    f.arrow(o, v, "bf-ln bf-pur bf-w2", 9, "bf-fpur"); f.text((210, 120), "v", "bf-t bf-it")
    # 绕 v 的转动：在 v 上画一小段椭圆弧
    f.path("M158,124 A10,18 -30 1 1 168,148", "bf-ln")
    f.head((168, 148), (162, 142), 7)
    f.text((150, 112), "θ", "bf-t bf-it")
    # 转动后的坐标系（虚线）
    for tip in [(75, 32), (262, 150), (52, 250)]:
        f.line(o, tip, "bf-dash"); f.head(tip, o, 7, "bf-head")
    f.path("M92,90 A90,90 0 0 0 80,92", "bf-thin")
    f.path("M232,175 A140,140 0 0 0 231,162", "bf-thin")
    return f.svg("角速度定义为坐标系绕某个轴转动的速率")


def fig_13_14():
    f = Fig(280, 330)
    piv = (90, 30)
    t1, t2 = 25, -25
    L1, L2 = 150, 140
    m1 = (piv[0] + L1 * math.sin(math.radians(t1)), piv[1] + L1 * math.cos(math.radians(t1)))
    m2 = (m1[0] + L2 * math.sin(math.radians(t2)), m1[1] + L2 * math.cos(math.radians(t2)))
    f.line(piv, (piv[0], 155), "bf-dash"); f.line(m1, (m1[0], 300), "bf-dash")
    f.line(piv, m1, "bf-ln"); f.line(m1, m2, "bf-ln")
    angle_arc(f, piv, 80, -90, -90 + t1, "θ₁", 94)
    angle_arc(f, m1, 75, -90, -90 + t2, "θ₂", 90)
    dim(f, piv, m1, -22, "L₁")
    dim(f, m1, m2, 22, "L₂")
    for m, s in [(m1, "m₁g"), (m2, "m₂g")]:
        f.circle(m, 8, "bf-fblue")
        f.arrow((m[0], m[1] + 8), (m[0], m[1] + 30), "bf-ln", 7)
        f.text((m[0] + 12, m[1] + 22), s, "bf-t bf-it", "start")
    return f.svg("双摆")


PDF = "https://lavalle.pl/planning/ch13.pdf#page=8"
FIGS = [
    dict(num="13.2", svg=fig_13_2(), caption=f"(b) 一般差速驱动机器人的参数：两个主轮的间距 L、轮半径 r；坐标原点放在两轮轴的中点。原书的 (a) 是 Pioneer 3-DX8 机器人的照片（<a href=\"{PDF}\" target=\"_blank\" rel=\"noopener\">在原书 PDF 第 8 页看</a>）：除了两个驱动轮，后部中间还有一个万向轮（像办公椅底下的那种），防止机器人翻倒。"),
    dict(num="13.5", svg=fig_13_5(), caption="从上往下看独轮车：动作 u<sub>ω</sub> 改变轮子的朝向 θ，r 是轮半径。"),
    dict(num="13.9", svg=fig_13_9(), caption="单摆是非线性系统的一个简单而重要的例子：质量 m 的质点挂在长 L 的轻绳上，θ 是偏离竖直方向的角度，重力 mg 竖直向下。"),
    dict(num="13.10", svg=fig_13_10(), caption="作用在 𝒜 上、作用点在 r 的力 f，对质心 p 产生的力矩是 r × f。"),
    dict(num="13.11", svg=fig_13_11(), caption="角速度定义为坐标系绕一根轴 v 转动的速率；虚线是绕 v 转过 θ 之后的坐标轴。"),
    dict(num="13.14", svg=fig_13_14(), caption="双摆：两根轻绳 L<sub>1</sub>、L<sub>2</sub>，角度 θ<sub>1</sub>、θ<sub>2</sub> 都从竖直方向量起，两个质点各受重力 m<sub>1</sub>g、m<sub>2</sub>g。"),
]
