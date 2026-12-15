"""Vector primitives for the glyph art, in a 0..100 box (y down).

Every solid is wound clockwise and every hole counter-clockwise, so shapes that share a
layer union under non-zero fill. Labels are real font outlines, not hand-built strokes.
"""

import math
import os

from fontTools.pens.basePen import BasePen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

K = 0.5522847498307936  # quarter-circle bezier handle length / radius

LABEL_FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "LiberationSans-Bold.ttf")


def _f(n: float) -> str:
    return f"{n:.2f}".rstrip("0").rstrip(".")


def _pt(p) -> str:
    return f"{_f(p[0])} {_f(p[1])}"


class Shape:
    """Closed contours. A contour is (start, segments); a segment is (p,) for a line or (c1, c2, p) for a cubic."""

    def __init__(self, contours=None):
        self.contours = contours or []

    def __add__(self, other: "Shape") -> "Shape":
        return Shape(self.contours + other.contours)

    def __bool__(self) -> bool:
        return bool(self.contours)

    def d(self) -> str:
        parts = []
        for start, segs in self.contours:
            parts.append(f"M{_pt(start)}")
            for seg in segs:
                if len(seg) == 1:
                    parts.append(f"L{_pt(seg[0])}")
                else:
                    parts.append(f"C{_pt(seg[0])} {_pt(seg[1])} {_pt(seg[2])}")
            parts.append("Z")
        return " ".join(parts)

    def transformed(self, m) -> "Shape":
        a, b, c, d, e, f = m

        def ap(p):
            return (a * p[0] + c * p[1] + e, b * p[0] + d * p[1] + f)

        return Shape([(ap(s), [tuple(ap(p) for p in seg) for seg in segs]) for s, segs in self.contours])

    def moved(self, dx: float, dy: float) -> "Shape":
        return self.transformed((1, 0, 0, 1, dx, dy))

    def scaled(self, k: float, cx: float = 50.0, cy: float = 50.0) -> "Shape":
        return self.transformed((k, 0, 0, k, cx * (1 - k), cy * (1 - k)))

    def rotated(self, degrees: float, cx: float = 50.0, cy: float = 50.0) -> "Shape":
        t = math.radians(degrees)
        c, s = math.cos(t), math.sin(t)
        return self.transformed((c, s, -s, c, cx - c * cx + s * cy, cy - s * cx - c * cy))

    def reversed(self) -> "Shape":
        out = []
        for start, segs in self.contours:
            nodes = [start] + [seg[-1] for seg in segs]
            back = []
            for i in range(len(segs) - 1, -1, -1):
                seg = segs[i]
                back.append((nodes[i],) if len(seg) == 1 else (seg[1], seg[0], nodes[i]))
            out.append((nodes[-1], back))
        return Shape(out)

    def bounds(self):
        pts = [s for s, _ in self.contours] + [p for _, segs in self.contours for seg in segs for p in seg]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        return min(xs), min(ys), max(xs), max(ys)


def ring(outer: Shape, inner: Shape) -> Shape:
    return outer + inner.reversed()


def union(*shapes: Shape) -> Shape:
    out = Shape()
    for s in shapes:
        out = out + s
    return out


# ---------------------------------------------------------------- primitives

def ellipse(cx: float, cy: float, rx: float, ry: float) -> Shape:
    kx, ky = K * rx, K * ry
    return Shape([((cx + rx, cy), [
        ((cx + rx, cy + ky), (cx + kx, cy + ry), (cx, cy + ry)),
        ((cx - kx, cy + ry), (cx - rx, cy + ky), (cx - rx, cy)),
        ((cx - rx, cy - ky), (cx - kx, cy - ry), (cx, cy - ry)),
        ((cx + kx, cy - ry), (cx + rx, cy - ky), (cx + rx, cy)),
    ])])


def circle(cx: float, cy: float, r: float) -> Shape:
    return ellipse(cx, cy, r, r)


def rrect(x: float, y: float, w: float, h: float, r) -> Shape:
    """Rounded rectangle; `r` is one radius or (top-left, top-right, bottom-right, bottom-left)."""
    tl, tr, br, bl = (r, r, r, r) if isinstance(r, (int, float)) else r
    k = K
    segs = [
        ((x + w - tr, y),),
        ((x + w - tr + k * tr, y), (x + w, y + tr - k * tr), (x + w, y + tr)),
        ((x + w, y + h - br),),
        ((x + w, y + h - br + k * br), (x + w - br + k * br, y + h), (x + w - br, y + h)),
        ((x + bl, y + h),),
        ((x + bl - k * bl, y + h), (x, y + h - bl + k * bl), (x, y + h - bl)),
        ((x, y + tl),),
        ((x, y + tl - k * tl), (x + tl - k * tl, y), (x + tl, y)),
    ]
    return Shape([((x + tl, y), segs)])


def _signed_area(points) -> float:
    return sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1])) / 2.0


def _toward(p, q, r: float):
    dx, dy = q[0] - p[0], q[1] - p[1]
    length = math.hypot(dx, dy)
    t = min(r, length / 2.0) / length
    return (p[0] + dx * t, p[1] + dy * t)


def rpoly(points, r: float) -> Shape:
    """Polygon with every corner rounded by `r`, wound clockwise whatever order it was given in."""
    pts = list(points)
    if _signed_area(pts) < 0:
        pts.reverse()
    n = len(pts)
    ins = [_toward(p, pts[i - 1], r) for i, p in enumerate(pts)]
    outs = [_toward(p, pts[(i + 1) % n], r) for i, p in enumerate(pts)]

    def corner(i):
        a, p, b = ins[i], pts[i], outs[i]
        c1 = (a[0] + 2 / 3 * (p[0] - a[0]), a[1] + 2 / 3 * (p[1] - a[1]))
        c2 = (b[0] + 2 / 3 * (p[0] - b[0]), b[1] + 2 / 3 * (p[1] - b[1]))
        return (c1, c2, b)

    segs = []
    for i in range(1, n):
        segs.append((ins[i],))
        segs.append(corner(i))
    segs.append((ins[0],))
    segs.append(corner(0))
    return Shape([(outs[0], segs)])


def _arc(c, r, a, b):
    """Quarter circle about `c` from c + r*a to c + r*b, where a and b are perpendicular unit vectors."""
    return (
        (c[0] + r * a[0] + K * r * b[0], c[1] + r * a[1] + K * r * b[1]),
        (c[0] + r * b[0] + K * r * a[0], c[1] + r * b[1] + K * r * a[1]),
        (c[0] + r * b[0], c[1] + r * b[1]),
    )


def capsule(p0, p1, r: float) -> Shape:
    length = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    if length < 1e-6:
        return circle(p0[0], p0[1], r)
    ux, uy = (p1[0] - p0[0]) / length, (p1[1] - p0[1]) / length
    n, u = (uy, -ux), (ux, uy)
    neg_n, neg_u = (-n[0], -n[1]), (-u[0], -u[1])
    start = (p0[0] + r * n[0], p0[1] + r * n[1])
    segs = [
        ((p1[0] + r * n[0], p1[1] + r * n[1]),),
        _arc(p1, r, n, u),
        _arc(p1, r, u, neg_n),
        ((p0[0] + r * neg_n[0], p0[1] + r * neg_n[1]),),
        _arc(p0, r, neg_n, neg_u),
        _arc(p0, r, neg_u, n),
    ]
    return Shape([(start, segs)])


def stroke(points, w: float, close: bool = False) -> Shape:
    """A polyline drawn with a round pen of width `w` — a union of capsules."""
    pts = list(points)
    if close:
        pts.append(pts[0])
    return union(*(capsule(a, b, w / 2.0) for a, b in zip(pts, pts[1:])))


def hull(c0, r0: float, c1, r1: float) -> Shape:
    """Two circles and the solid joining them (the sausage a tilted stick sweeps)."""
    dx, dy = c1[0] - c0[0], c1[1] - c0[1]
    d = math.hypot(dx, dy)
    both = circle(c0[0], c0[1], r0) + circle(c1[0], c1[1], r1)
    if d <= abs(r0 - r1) + 1e-6:
        return both
    ux, uy = dx / d, dy / d
    cos_t = (r0 - r1) / d
    sin_t = math.sqrt(1 - cos_t * cos_t)
    m_a = (cos_t * ux - sin_t * uy, cos_t * uy + sin_t * ux)
    m_b = (cos_t * ux + sin_t * uy, cos_t * uy - sin_t * ux)
    quad = [
        (c0[0] + r0 * m_a[0], c0[1] + r0 * m_a[1]),
        (c1[0] + r1 * m_a[0], c1[1] + r1 * m_a[1]),
        (c1[0] + r1 * m_b[0], c1[1] + r1 * m_b[1]),
        (c0[0] + r0 * m_b[0], c0[1] + r0 * m_b[1]),
    ]
    return both + rpoly(quad, 0.0)


def chevron(cx: float, cy: float, size: float, direction: str, w: float) -> Shape:
    t = math.radians({"right": 0, "down": 90, "left": 180, "up": 270}[direction])
    c, s = math.cos(t), math.sin(t)
    raw = [(-size * 0.5, -size), (size * 0.5, 0.0), (-size * 0.5, size)]
    return stroke([(cx + x * c - y * s, cy + x * s + y * c) for x, y in raw], w)


# ---------------------------------------------------------------- label text

_font_cache: dict = {}


def _font():
    if not _font_cache:
        font = TTFont(LABEL_FONT)
        _font_cache.update(
            font=font,
            glyphs=font.getGlyphSet(),
            cmap=font.getBestCmap(),
            upm=font["head"].unitsPerEm,
            cap=font["OS/2"].sCapHeight,
        )
    return _font_cache


class _ShapePen(BasePen):
    def __init__(self, glyphs):
        super().__init__(glyphs)
        self.contours = []
        self._start = self._segs = None

    def _moveTo(self, pt):
        self._start, self._segs = pt, []

    def _lineTo(self, pt):
        self._segs.append((pt,))

    def _curveToOne(self, c1, c2, pt):
        self._segs.append((c1, c2, pt))

    def _closePath(self):
        last = self._segs[-1][-1] if self._segs else self._start
        if last != self._start:
            self._segs.append((self._start,))
        self.contours.append((self._start, self._segs))

    def _endPath(self):
        self._closePath()


def text(label: str, cx: float, cy: float, cap_h: float, max_w: float | None = None,
         center: str = "cap") -> Shape:
    """`label` in the label font, centred on (cx, cy); `cap_h` is the capital height in box units.

    The size shrinks to fit `max_w` but never grows. `center="cap"` centres on the capital-height
    band, so `.` and `,` sit on the baseline; `"ink"` centres on what is actually drawn."""
    ft = _font()
    shape = Shape()
    pen_x = 0
    for ch in label:
        name = ft["cmap"][ord(ch)]
        pen = _ShapePen(ft["glyphs"])
        ft["glyphs"][name].draw(TransformPen(pen, (1, 0, 0, -1, pen_x, 0)))
        shape = shape + Shape(pen.contours)
        pen_x += ft["font"]["hmtx"][name][0]
    x0, y0, x1, y1 = shape.bounds()
    scale = cap_h / ft["cap"]
    if max_w is not None and (x1 - x0) * scale > max_w:
        scale = max_w / (x1 - x0)
    mid_y = (y0 + y1) / 2 if center == "ink" else -ft["cap"] / 2
    return shape.transformed((scale, 0, 0, scale, cx - (x0 + x1) / 2 * scale, cy - mid_y * scale))
