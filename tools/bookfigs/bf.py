"""原书图重绘的小工具：生成内联 SVG，颜色只用 CSS 类（见 assets/style.css 的「原书图重绘」一节），深色模式自动生效。

坐标默认是 SVG 坐标（y 向下）。数学坐标（y 向上）用 Map 换算。
文字里可以写 q_I、C_{obs}、x^2、x_{k+1}^* 这样的下标 / 上标，会转成 <tspan>。
"""
import math
from html import escape

__all__ = ["Fig", "Map", "fmt"]


def fmt(v):
    """坐标保留一位小数，去掉多余的 0。"""
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


def _rich(s):
    """把 a_b、a_{bc}、a^b、a^{bc} 转成带 tspan 的 SVG 文本。"""
    out, i, n = [], 0, len(s)
    while i < n:
        c = s[i]
        if c in "_^" and i + 1 < n:
            if s[i + 1] == "{":
                j = s.index("}", i + 2)
                body = s[i + 2:j]
                i = j + 1
            else:
                body = s[i + 1]
                i += 2
            shift = "sub" if c == "_" else "super"
            out.append(f'<tspan baseline-shift="{shift}" font-size="72%">{escape(body)}</tspan>')
        else:
            out.append(escape(c))
            i += 1
    return "".join(out)


class Map:
    """把数学坐标 [x0,x1]×[y0,y1]（y 向上）映射到 SVG 的 [left, left+w]×[top, top+h]。"""

    def __init__(self, x0, x1, y0, y1, left, top, w, h):
        self.x0, self.x1, self.y0, self.y1 = x0, x1, y0, y1
        self.left, self.top, self.w, self.h = left, top, w, h

    def __call__(self, x, y=None):
        if y is None:
            x, y = x
        return (self.left + (x - self.x0) / (self.x1 - self.x0) * self.w,
                self.top + (self.y1 - y) / (self.y1 - self.y0) * self.h)

    def pts(self, ps):
        return [self(p) for p in ps]

    def sx(self, d):
        return d / (self.x1 - self.x0) * self.w

    def sy(self, d):
        return d / (self.y1 - self.y0) * self.h


class Fig:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.items = []

    # ---------- 基本图元 ----------
    def raw(self, s):
        self.items.append(s)
        return self

    def poly(self, pts, cls="bf-obs", close=True, extra=""):
        tag = "polygon" if close else "polyline"
        p = " ".join(f"{fmt(x)},{fmt(y)}" for x, y in pts)
        self.items.append(f'<{tag} class="{cls}" points="{p}"{extra}/>')
        return self

    def polyline(self, pts, cls="bf-ln", extra=""):
        return self.poly(pts, cls, close=False, extra=extra)

    def line(self, a, b, cls="bf-ln"):
        self.items.append(f'<line class="{cls}" x1="{fmt(a[0])}" y1="{fmt(a[1])}" x2="{fmt(b[0])}" y2="{fmt(b[1])}"/>')
        return self

    def rect(self, x, y, w, h, cls="bf-obs", rx=0):
        r = f' rx="{fmt(rx)}"' if rx else ""
        self.items.append(f'<rect class="{cls}" x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}"{r}/>')
        return self

    def circle(self, c, r, cls="bf-ln"):
        self.items.append(f'<circle class="{cls}" cx="{fmt(c[0])}" cy="{fmt(c[1])}" r="{fmt(r)}"/>')
        return self

    def ellipse(self, c, rx, ry, cls="bf-ln", rot=0):
        t = f' transform="rotate({fmt(rot)} {fmt(c[0])} {fmt(c[1])})"' if rot else ""
        self.items.append(f'<ellipse class="{cls}" cx="{fmt(c[0])}" cy="{fmt(c[1])}" rx="{fmt(rx)}" ry="{fmt(ry)}"{t}/>')
        return self

    def dot(self, p, r=3.2, cls="bf-pt"):
        return self.circle(p, r, cls)

    def path(self, d, cls="bf-ln"):
        self.items.append(f'<path class="{cls}" d="{d}"/>')
        return self

    def curve(self, pts, cls="bf-ln", close=False):
        """经过一串点的光滑曲线（Catmull-Rom 转三次 Bézier）。"""
        P = list(pts)
        if close:
            P = P + P[:3]
        d = [f"M{fmt(P[0][0])},{fmt(P[0][1])}"]
        rng = range(1, len(P) - 2) if close else range(len(P) - 1)
        for i in rng:
            p0 = P[i - 1] if i > 0 else P[i]
            p1, p2 = P[i], P[i + 1]
            p3 = P[i + 2] if i + 2 < len(P) else P[i + 1]
            c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
            c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
            if close and i == 1:
                d = [f"M{fmt(p1[0])},{fmt(p1[1])}"]
            d.append(f"C{fmt(c1[0])},{fmt(c1[1])} {fmt(c2[0])},{fmt(c2[1])} {fmt(p2[0])},{fmt(p2[1])}")
        if close:
            d.append("Z")
        return self.path(" ".join(d), cls)

    def arc(self, c, r, a0, a1, cls="bf-ln"):
        """圆弧，角度用度，数学方向（逆时针为正，y 向上）。"""
        x0, y0 = c[0] + r * math.cos(math.radians(a0)), c[1] - r * math.sin(math.radians(a0))
        x1, y1 = c[0] + r * math.cos(math.radians(a1)), c[1] - r * math.sin(math.radians(a1))
        large = 1 if abs(a1 - a0) % 360 > 180 else 0
        sweep = 0 if a1 > a0 else 1
        return self.path(f"M{fmt(x0)},{fmt(y0)} A{fmt(r)},{fmt(r)} 0 {large} {sweep} {fmt(x1)},{fmt(y1)}", cls)

    def head(self, tip, frm, size=8, cls="bf-head"):
        """在 tip 处画一个指向 tip（来自 frm 方向）的实心箭头。"""
        ang = math.atan2(tip[1] - frm[1], tip[0] - frm[0])
        a1, a2 = ang + math.radians(150), ang - math.radians(150)
        p1 = (tip[0] + size * math.cos(a1), tip[1] + size * math.sin(a1))
        p2 = (tip[0] + size * math.cos(a2), tip[1] + size * math.sin(a2))
        return self.poly([tip, p1, p2], cls)

    def arrow(self, a, b, cls="bf-ln", head=8, head_cls="bf-head", both=False):
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        bb = (b[0] - 0.6 * head * math.cos(ang), b[1] - 0.6 * head * math.sin(ang))
        aa = (a[0] + 0.6 * head * math.cos(ang), a[1] + 0.6 * head * math.sin(ang)) if both else a
        self.line(aa, bb, cls)
        self.head(b, a, head, head_cls)
        if both:
            self.head(a, b, head, head_cls)
        return self

    def text(self, p, s, cls="bf-t", anchor="middle", dx=0, dy=0, size=None, weight=None, rot=0):
        st = []
        if size:
            st.append(f"font-size:{size}px")
        if weight:
            st.append(f"font-weight:{weight}")
        style = f' style="{";".join(st)}"' if st else ""
        tr = f' transform="rotate({fmt(rot)} {fmt(p[0] + dx)} {fmt(p[1] + dy)})"' if rot else ""
        self.items.append(f'<text class="{cls}" x="{fmt(p[0] + dx)}" y="{fmt(p[1] + dy)}" text-anchor="{anchor}"'
                          f' dominant-baseline="middle"{style}{tr}>{_rich(s)}</text>')
        return self

    def label(self, p, s, where="ne", gap=7, cls="bf-t", size=None):
        """在点 p 旁边写字：where 取 n/s/e/w/ne/nw/se/sw/c。"""
        dx = {"e": gap, "w": -gap, "ne": gap * .75, "se": gap * .75, "nw": -gap * .75, "sw": -gap * .75}.get(where, 0)
        dy = {"n": -gap - 2, "s": gap + 2, "ne": -gap * .9, "nw": -gap * .9, "se": gap * .9, "sw": gap * .9}.get(where, 0)
        anchor = "start" if "e" in where else ("end" if "w" in where else "middle")
        if where == "c":
            anchor = "middle"
        return self.text(p, s, cls, anchor, dx, dy, size)

    def group(self, inner, transform=""):
        t = f' transform="{transform}"' if transform else ""
        self.items.append(f"<g{t}>{''.join(inner.items)}</g>")
        return self

    # ---------- 组合图元 ----------
    def axes(self, m, xlabel="", ylabel="", xticks=(), yticks=(), origin=None, cls="bf-axis", tick_fmt=None):
        """画坐标轴（Map m），默认画在数学原点；超出范围时画在边上。"""
        ox, oy = origin if origin else (min(max(0, m.x0), m.x1), min(max(0, m.y0), m.y1))
        a, b = m(m.x0, oy), m(m.x1, oy)
        self.arrow(a, (b[0] + 8, b[1]), cls, 7)
        c, d = m(ox, m.y0), m(ox, m.y1)
        self.arrow(c, (d[0], d[1] - 8), cls, 7)
        if xlabel:
            self.text((b[0] + 12, b[1]), xlabel, "bf-t bf-it", "start")
        if ylabel:
            self.text((d[0], d[1] - 16), ylabel, "bf-t bf-it", "middle")
        tf = tick_fmt or (lambda v: (f"{v:g}"))
        for v in xticks:
            p = m(v, oy)
            self.line((p[0], p[1] - 3), (p[0], p[1] + 3), cls)
            self.text((p[0], p[1] + 13), tf(v), "bf-tm", "middle")
        for v in yticks:
            p = m(ox, v)
            self.line((p[0] - 3, p[1]), (p[0] + 3, p[1]), cls)
            self.text((p[0] - 7, p[1]), tf(v), "bf-tm", "end")
        return self

    def plot(self, m, f, x0, x1, n=160, cls="bf-ln"):
        pts = []
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            try:
                y = f(x)
            except (ValueError, ZeroDivisionError):
                continue
            if y is None or not (m.y0 - 10 * (m.y1 - m.y0) < y < m.y1 + 10 * (m.y1 - m.y0)):
                continue
            pts.append(m(x, y))
        return self.polyline(pts, cls)

    def grid(self, x, y, nx, ny, step, cls="bf-grid"):
        for i in range(nx + 1):
            self.line((x + i * step, y), (x + i * step, y + ny * step), cls)
        for j in range(ny + 1):
            self.line((x, y + j * step), (x + nx * step, y + j * step), cls)
        return self

    def node(self, p, s, r=13, cls="bf-node", tcls="bf-t", size=None):
        """图论里的一个节点：圆圈加中间的字。"""
        self.circle(p, r, cls)
        return self.text(p, s, tcls, "middle", size=size)

    def edge(self, a, b, r=13, cls="bf-ln", directed=True, label=None, bend=0, lcls="bf-tm", head=7):
        """两个节点（半径 r）之间的边；bend≠0 画成弧线。"""
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        if bend:
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            nx, ny = -math.sin(ang), math.cos(ang)
            c = (mx + nx * bend, my + ny * bend)
            a1 = math.atan2(c[1] - a[1], c[0] - a[0]); b1 = math.atan2(c[1] - b[1], c[0] - b[0])
            pa = (a[0] + r * math.cos(a1), a[1] + r * math.sin(a1))
            pb = (b[0] + r * math.cos(b1), b[1] + r * math.sin(b1))
            self.path(f"M{fmt(pa[0])},{fmt(pa[1])} Q{fmt(c[0])},{fmt(c[1])} {fmt(pb[0])},{fmt(pb[1])}", cls)
            if directed:
                self.head(pb, c, head)
            if label is not None:
                self.text((mx + nx * bend * 0.62, my + ny * bend * 0.62), label, lcls)
            return self
        pa = (a[0] + r * math.cos(ang), a[1] + r * math.sin(ang))
        pb = (b[0] - r * math.cos(ang), b[1] - r * math.sin(ang))
        if directed:
            self.arrow(pa, pb, cls, head)
        else:
            self.line(pa, pb, cls)
        if label is not None:
            mx, my = (pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2
            self.text((mx + 9 * math.sin(ang), my - 9 * math.cos(ang)), label, lcls)
        return self

    def loop(self, p, s=None, r=13, ang=-90, cls="bf-ln", lcls="bf-tm"):
        """节点上的自环（ang：环朝向，度，SVG 方向）。"""
        a = math.radians(ang)
        cx, cy = p[0] + (r + 9) * math.cos(a), p[1] + (r + 9) * math.sin(a)
        self.circle((cx, cy), 10, cls + " bf-nofill")
        tip = (p[0] + r * math.cos(a + 0.5), p[1] + r * math.sin(a + 0.5))
        self.head(tip, (cx + 10 * math.cos(a + 1.6), cy + 10 * math.sin(a + 1.6)), 6)
        if s is not None:
            self.text((p[0] + (r + 28) * math.cos(a), p[1] + (r + 28) * math.sin(a)), s, lcls)
        return self

    # ---------- 输出 ----------
    def svg(self, label):
        body = "".join(self.items)
        return (f'<svg viewBox="0 0 {fmt(self.w)} {fmt(self.h)}" role="img" aria-label="{escape(label, quote=True)}"'
                f' xmlns="http://www.w3.org/2000/svg">{body}</svg>')


def panel_label(fig, p, s):
    """子图标签 (a)(b)…"""
    return fig.text(p, s, "bf-t", "middle", weight=600)


def link_rect(p, q, w=20, ext=14):
    """连杆：以线段 pq 为中轴、宽 w、两端各伸出 ext 的矩形（返回四个角）。"""
    ang = math.atan2(q[1] - p[1], q[0] - p[0])
    ux, uy = math.cos(ang), math.sin(ang)
    nx, ny = -uy * w / 2, ux * w / 2
    a = (p[0] - ux * ext, p[1] - uy * ext)
    b = (q[0] + ux * ext, q[1] + uy * ext)
    return [(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)]


def capsule(fig, p, q, r=9, cls="bf-sred"):
    """两头圆的连杆（胶囊形）。"""
    ang = math.atan2(q[1] - p[1], q[0] - p[0])
    nx, ny = -math.sin(ang) * r, math.cos(ang) * r
    d = (f"M{fmt(p[0] + nx)},{fmt(p[1] + ny)} L{fmt(q[0] + nx)},{fmt(q[1] + ny)} "
         f"A{fmt(r)},{fmt(r)} 0 0 0 {fmt(q[0] - nx)},{fmt(q[1] - ny)} L{fmt(p[0] - nx)},{fmt(p[1] - ny)} "
         f"A{fmt(r)},{fmt(r)} 0 0 0 {fmt(p[0] + nx)},{fmt(p[1] + ny)} Z")
    return fig.path(d, cls)


def polar(p, r, deg):
    """从点 p 出发、长度 r、角度 deg（数学方向，y 向上）的终点（SVG 坐标）。"""
    return (p[0] + r * math.cos(math.radians(deg)), p[1] - r * math.sin(math.radians(deg)))
