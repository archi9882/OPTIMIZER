"""畫面積木：每一格是一串簡單圖元（圓、線、字、方塊、箭頭、橢圓），座標已換算成 520×400 的畫布。

網站的 world-tree.js 只負責把圖元畫成 SVG，並讓 key 相同的圖元在兩格之間平滑移動。
顏色用語意名稱（acc、blue、green…），對應 figs.js 的 FIG.C。
"""
import math

import numpy as np

W, H = 520, 400
r1 = lambda v: round(float(v), 1)


def C(k, x, y, r=6, fill="acc", stroke="#fff"):
    return ["c", k, r1(x), r1(y), r, fill, stroke]


def P(k, pts, stroke="blue", w=2.5, fill="", dash="", op=1):
    return ["p", k, [r1(v) for p in pts for v in p], stroke, w, fill, dash, op]


def T(k, x, y, s, size=13, color="ink", anchor="middle", bold=0):
    return ["t", k, r1(x), r1(y), str(s), size, color, anchor, bold]


def R(k, x, y, w, h, fill="#fff", stroke="", op=1, rx=4):
    return ["r", k, r1(x), r1(y), r1(w), r1(h), fill, stroke, op, rx]


def A(k, x1, y1, x2, y2, color="acc", w=2.5):
    return ["a", k, r1(x1), r1(y1), r1(x2), r1(y2), color, w]


def E(k, x, y, rx, ry, rot=0, stroke="acc", fill="acc"):
    return ["e", k, r1(x), r1(y), r1(rx), r1(ry), r1(rot), stroke, fill]


class Plane:
    """有座標軸的平面，可加等高線。"""

    def __init__(self, xr, yr, f=None, levels=None, xl="x", yl="y", ticks=5, L=40, B=34, Tm=16, Rm=14):
        self.xr, self.yr = xr, yr
        self.L, self.R, self.T, self.B = L, W - Rm, Tm, H - B
        self.base = []
        if f is not None:
            self._contour(f, levels)
        for v in self._ticks(xr, ticks):
            self.base += [P("", [(self.X(v), self.B), (self.X(v), self.B + 4)], "muted", 1), T("", self.X(v), self.B + 17, f"{v:g}", 11, "muted")]
        for v in self._ticks(yr, ticks):
            self.base += [P("", [(self.L - 4, self.Y(v)), (self.L, self.Y(v))], "muted", 1), T("", self.L - 8, self.Y(v) + 4, f"{v:g}", 11, "muted", "end")]
        self.base += [P("", [(self.L, self.T), (self.L, self.B), (self.R, self.B)], "muted", 1.2),
                      T("", self.R, self.B + 30, xl, 12, "muted", "end"), T("", self.L + 6, self.T + 8, yl, 12, "muted", "start")]

    @staticmethod
    def _ticks(rg, n):
        raw = (rg[1] - rg[0]) / n
        mag = 10 ** math.floor(math.log10(raw))
        step = min((m * mag for m in (1, 2, 5, 10)), key=lambda s: abs(s - raw))
        k = math.ceil(rg[0] / step - 1e-9)
        out = []
        while k * step <= rg[1] + 1e-9:
            out.append(round(k * step, 10))
            k += 1
        return out

    def X(self, x):
        return self.L + (min(max(x, self.xr[0] - 9), self.xr[1] + 9) - self.xr[0]) / (self.xr[1] - self.xr[0]) * (self.R - self.L)

    def Y(self, y):
        return self.B - (y - self.yr[0]) / (self.yr[1] - self.yr[0]) * (self.B - self.T)

    def pt(self, p):
        return self.X(p[0]), self.Y(p[1])

    def pts(self, ps):
        return [self.pt(p) for p in ps]

    def _contour(self, f, levels):
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        gx, gy = np.linspace(*self.xr, 90), np.linspace(*self.yr, 70)
        Z = np.array([[float(f(x, y)) for x in gx] for y in gy])
        if levels is None:
            levels = Z.min() + (Z.max() - Z.min()) * np.linspace(0.02, 0.95, 11) ** 2.2
        cs = plt.contour(gx, gy, Z, levels=levels)
        for i, segs in enumerate(cs.allsegs):
            shade = .75 - .5 * i / max(1, len(cs.allsegs) - 1)
            for s in segs:
                if len(s) > 3:
                    s = np.vstack([s[::2], s[-1:]])
                    self.base.append(P("", self.pts(s), "blue", 1.1, "", "", round(shade, 2)))
        plt.close("all")


def clip_poly(A_, b_, box):
    """半平面 A x ≤ b 與方框的交集（依序裁切），回傳頂點。"""
    x0, x1, y0, y1 = box
    poly = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for a, b in zip(A_, b_):
        out = []
        for i, p in enumerate(poly):
            q = poly[(i + 1) % len(poly)]
            dp, dq = b - (a[0] * p[0] + a[1] * p[1]), b - (a[0] * q[0] + a[1] * q[1])
            if dp >= -1e-12:
                out.append(p)
            if (dp > 1e-12 and dq < -1e-12) or (dp < -1e-12 and dq > 1e-12):
                t = dp / (dp - dq)
                out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
        poly = out
    return poly


def graph(pos, edges, node, edge, directed=True):
    """pos: {點: (x, y)}；node(n) -> (填色, 下方文字)；edge(u, v) -> (顏色, 粗細, 標籤)。"""
    out, tags = [], []
    for u, v in edges:
        (x1, y1), (x2, y2) = pos[u], pos[v]
        d = math.hypot(x2 - x1, y2 - y1)
        ux, uy = (x2 - x1) / d, (y2 - y1) / d
        col, w, lab = edge(u, v)
        a = (x1 + ux * 22, y1 + uy * 22, x2 - ux * 24, y2 - uy * 24)
        out.append(A(f"e{u}{v}", *a, col, w) if directed else P(f"e{u}{v}", [a[:2], a[2:]], col, w))
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        s = str(lab)
        tags += [R(f"b{u}{v}", mx - 5 - 4 * len(s), my - 10, 10 + 8 * len(s), 20, "scene", "", 1, 6), T(f"l{u}{v}", mx, my + 5, s, 13, col if col != "line" else "muted", "middle", 1)]
    out += tags
    for n, (x, y) in pos.items():
        fill, sub = node(n)
        dark = fill not in ("#fff", "soft", "cream")
        out += [C(f"n{n}", x, y, 20, fill, "ink"), T(f"t{n}", x, y + 5, n, 15, "#fff" if dark else "ink", "middle", 1)]
        if sub != "":
            out.append(T(f"s{n}", x, y + 37 if y >= 200 else y - 27, sub, 13, "ink", "middle", 1))
    return out
