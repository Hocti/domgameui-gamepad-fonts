"""Procedural SVG-path art for controller glyphs, in a 0..100 viewBox (y down).

Everything a foreground layer needs is emitted as one flat SVG path `d` string
(possibly many sub-paths). Colour is applied by the caller, not here.
"""

import math

import strokefont

# ---------------------------------------------------------------- primitives


def _fmt(n: float) -> str:
    return f"{n:.2f}".rstrip("0").rstrip(".")


def _poly(points, close=True) -> str:
    d = "M" + " L".join(f"{_fmt(x)} {_fmt(y)}" for x, y in points)
    return d + (" Z" if close else "")


def stroke(points, w: float, close: bool = False) -> str:
    """Expand a polyline into a filled outline of thickness `w`.

    Each segment becomes a rectangle and each vertex a small square, so joints
    stay connected. Ugly but robust under non-zero winding."""
    pts = list(points)
    if close and pts[0] != pts[-1]:
        pts = pts + [pts[0]]
    subs: list[str] = []
    half = w / 2.0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy)
        if length < 1e-6:
            continue
        nx, ny = -dy / length * half, dx / length * half
        subs.append(
            _poly(
                [
                    (x0 + nx, y0 + ny),
                    (x1 + nx, y1 + ny),
                    (x1 - nx, y1 - ny),
                    (x0 - nx, y0 - ny),
                ]
            )
        )
    for x, y in pts:  # square caps / joins
        subs.append(_poly([(x - half, y - half), (x + half, y - half),
                           (x + half, y + half), (x - half, y + half)]))
    return " ".join(subs)


def disc(cx: float, cy: float, r: float, n: int = 28) -> list[tuple[float, float]]:
    return [(cx + r * math.cos(t), cy + r * math.sin(t))
            for t in (2 * math.pi * i / n for i in range(n))]


def filled_disc(cx: float, cy: float, r: float) -> str:
    return _poly(disc(cx, cy, r))


def ellipse(cx: float, cy: float, rx: float, ry: float, n: int = 36) -> list[tuple[float, float]]:
    return [(cx + rx * math.cos(t), cy + ry * math.sin(t))
            for t in (2 * math.pi * i / n for i in range(n))]


def filled_ellipse(cx: float, cy: float, rx: float, ry: float) -> str:
    return _poly(ellipse(cx, cy, rx, ry))


def _toward(p, q, r: float):
    """A point `r` along p->q, never past the midpoint."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    length = math.hypot(dx, dy)
    t = min(r, length / 2.0) / length
    return (p[0] + dx * t, p[1] + dy * t)


def rounded_poly(points, r: float) -> str:
    """Polygon with every corner (convex or concave) rounded by radius `r`."""
    n = len(points)
    parts: list[str] = []
    for i, p in enumerate(points):
        a = _toward(p, points[i - 1], r)
        b = _toward(p, points[(i + 1) % n], r)
        parts.append(f"{'M' if i == 0 else 'L'}{_fmt(a[0])} {_fmt(a[1])}")
        parts.append(f"Q{_fmt(p[0])} {_fmt(p[1])} {_fmt(b[0])} {_fmt(b[1])}")
    return " ".join(parts) + " Z"


# ---------------------------------------------------------------- text

def text(label: str, box=None, w: float | None = None) -> str:
    """Lay `label` out inside box (x0,y0,x1,y1), auto-sizing by length."""
    if box is None or w is None:
        if len(label) <= 1:
            box, w = (30, 24, 70, 76), 8.0
        else:  # two chars: wider + shorter + thinner so they don't collide
            box, w = (12, 33, 88, 67), 6.0
    x0, y0, x1, y1 = box
    widths = [strokefont.WIDTHS.get(c.upper(), 0.72) for c in label]
    gap = 0.28
    total = sum(widths) + gap * (len(label) - 1)
    scale_x = (x1 - x0) / total
    scale_y = (y1 - y0)
    subs: list[str] = []
    cursor = x0
    for c, cw in zip(label, widths):
        cell = cw * scale_x
        for poly in strokefont.glyph_polylines(c):
            pts = [(cursor + px * cell, y0 + py * scale_y) for px, py in poly]
            subs.append(stroke(pts, w))
        cursor += cell + gap * scale_x
    return " ".join(subs)


# ---------------------------------------------------------------- symbols (PS)

def sym_cross() -> str:
    return stroke([(30, 30), (70, 70)], 11) + " " + stroke([(70, 30), (30, 70)], 11)


def sym_circle() -> str:
    return stroke(disc(50, 50, 22), 10, close=True)


def sym_square() -> str:
    return stroke([(31, 31), (69, 31), (69, 69), (31, 69)], 10, close=True)


def sym_triangle() -> str:
    return stroke([(50, 27), (72, 71), (28, 71)], 10, close=True)


# ---------------------------------------------------------------- arrows

_ARROW = {
    "up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0),
    "upleft": (-1, -1), "upright": (1, -1), "downleft": (-1, 1), "downright": (1, 1),
}


def arrow(direction: str) -> str:
    dx, dy = _ARROW[direction]
    ln = math.hypot(dx, dy)
    ux, uy = dx / ln, dy / ln
    px, py = -uy, ux  # perpendicular
    cx, cy, tip, half = 50.0, 50.0, 26.0, 20.0
    apex = (cx + ux * tip, cy + uy * tip)
    base = (cx - ux * tip * 0.65, cy - uy * tip * 0.65)
    b1 = (base[0] + px * half, base[1] + py * half)
    b2 = (base[0] - px * half, base[1] - py * half)
    return _poly([apex, b1, b2])


# ---------------------------------------------------------------- stick / bumpers

def stick(label: str | None = None) -> str:
    ring = stroke(disc(50, 50, 20), 8, close=True)
    if label:  # L / R inside the ring so L3 vs R3 are distinguishable
        return ring + " " + text(label, box=(39, 39, 61, 61), w=5.5)
    return ring + " " + filled_disc(50, 50, 8)


def bumper() -> str:
    # a wide rounded pill sitting up top
    return stroke([(30, 40), (70, 40)], 20, close=False)


def trigger() -> str:
    # a taller rounded lozenge
    return stroke([(50, 32), (50, 60)], 26, close=False)


# ---------------------------------------------------------------- menu icons

def icon_menu() -> str:  # three bars ≡ (start / options)
    return " ".join(stroke([(32, y), (68, y)], 7) for y in (38, 50, 62))


def icon_view() -> str:  # two overlapping windows (xbox back / view)
    return (stroke([(30, 40), (55, 40), (55, 62), (30, 62)], 6, close=True) + " "
            + stroke([(45, 34), (70, 34), (70, 56), (45, 56)], 6, close=True))


def icon_minus() -> str:
    return stroke([(32, 50), (68, 50)], 9)


def icon_plus() -> str:
    return stroke([(32, 50), (68, 50)], 9) + " " + stroke([(50, 32), (50, 68)], 9)


def icon_share() -> str:  # square with a circle in the middle (Switch capture / share)
    return stroke([(32, 34), (68, 34), (68, 66), (32, 66)], 7, close=True) + " " + filled_disc(50, 50, 9)


def icon_touch() -> str:  # PS touchpad: wide rounded outline
    return stroke([(26, 34), (74, 34), (74, 66), (26, 66)], 7, close=True)


def icon_home() -> str:  # a little house (used for every "home" button)
    return _poly([(50, 26), (74, 48), (66, 48), (66, 72), (34, 72), (34, 48), (26, 48)])


def icon_ps() -> str:  # "PS" wordmark
    return text("PS", box=(16, 34, 84, 66), w=6.0)


# ---------------------------------------------------------------- common sheet
#
# Controller-agnostic direction art: a rounded grey cross (d-pad) and an oblique
# stick-in-its-range (analog). Both live in a 100x100 icon box; `dx` shifts that
# box right when a double-tap chevron strip is prepended on the left.

# a plus/cross outline, clockwise from the top-left of the upper arm
_CROSS = [
    (32, 8), (68, 8), (68, 32), (92, 32), (92, 68), (68, 68),
    (68, 92), (32, 92), (32, 68), (8, 68), (8, 32), (32, 32),
]

_DPAD_TRI = {
    "up": [(50, 14), (63, 32), (37, 32)],
    "down": [(50, 86), (37, 68), (63, 68)],
    "left": [(14, 50), (32, 63), (32, 37)],
    "right": [(86, 50), (68, 37), (68, 63)],
}

# a diagonal lights up both of the arms it lies between
DIR_ARMS = {
    "up": ("up",), "down": ("down",), "left": ("left",), "right": ("right",),
    "upleft": ("up", "left"), "upright": ("up", "right"),
    "downleft": ("down", "left"), "downright": ("down", "right"),
}


def dpad_cross(dx: float = 0.0) -> str:
    return rounded_poly([(x + dx, y) for x, y in _CROSS], 7)


def dpad_triangles(directions, dx: float = 0.0) -> str:
    return " ".join(
        _poly([(x + dx, y) for x, y in _DPAD_TRI[d]]) for d in directions
    )


_STICK_RANGE = (50.0, 62.0, 42.0, 26.0)   # cx, cy, rx, ry — the flattened "seen at an angle" base
_STICK_TOP = (24.0, 15.0)                 # rx, ry of the stick head
_STICK_REST = (50.0, 50.0)
_STICK_TRAVEL = (20.0, 12.0)              # how far the head slides at full tilt


def _stick_center(direction: str | None, dx: float, pressed: bool):
    cx, cy = _STICK_REST
    if direction:
        ux, uy = _ARROW[direction]
        ln = math.hypot(ux, uy)
        cx += ux / ln * _STICK_TRAVEL[0]
        cy += uy / ln * _STICK_TRAVEL[1]
    if pressed:
        cy += 6
    return cx + dx, cy


def stick_range(dx: float = 0.0) -> str:
    cx, cy, rx, ry = _STICK_RANGE
    return filled_ellipse(cx + dx, cy, rx, ry)


def stick_top(direction: str | None = None, dx: float = 0.0, pressed: bool = False) -> str:
    cx, cy = _stick_center(direction, dx, pressed)
    rx, ry = _STICK_TOP
    return filled_ellipse(cx, cy, rx, ry * (0.85 if pressed else 1.0))


def stick_label(label: str, direction: str | None = None, dx: float = 0.0,
                pressed: bool = False) -> str:
    """The L / R on the stick head, so left and right sticks are tellable apart."""
    cx, cy = _stick_center(direction, dx, pressed)
    return text(label, box=(cx - 10, cy - 10, cx + 10, cy + 10), w=2.4)


def press_arrow(dx: float = 0.0) -> str:
    """Arrow pointing down at the stick head — L3 / R3."""
    return _poly([(50 + dx, 33), (40 + dx, 13), (60 + dx, 13)])


def chevron(cx: float, cy: float, size: float, direction: str, w: float = 6.0) -> str:
    t = math.radians({"right": 0, "down": 90, "left": 180, "up": 270}[direction])
    cos_t, sin_t = math.cos(t), math.sin(t)
    raw = [(-size * 0.5, -size), (size * 0.5, 0.0), (-size * 0.5, size)]
    return stroke([(cx + x * cos_t - y * sin_t, cy + x * sin_t + y * cos_t) for x, y in raw], w)


# Where a combined-direction arrow sits: far enough out to clear the stick head, which
# stays at rest in these glyphs (the head says "a stick", the arrows say "on these axes").
_COMBO_SPOT = {
    "left": (14.0, 50.0),
    "right": (86.0, 50.0),
    "up": (50.0, 14.0),
    "down": (50.0, 88.0),
}


def combo_chevrons(directions, dx: float = 0.0) -> str:
    """Arrows around a stick head — the `lr` / `ud` / `all` combined-direction glyphs."""
    return " ".join(
        chevron(_COMBO_SPOT[d][0] + dx, _COMBO_SPOT[d][1], 13.0, d) for d in directions
    )


CHEVRON_STRIP = 40.0


def double_chevron(direction: str, x0: float) -> str:
    """The `>>` double-tap marker, inside a CHEVRON_STRIP-wide column at x0."""
    cx, size, gap = x0 + CHEVRON_STRIP / 2, 13.0, 17.0
    if direction in ("left", "right"):
        sign = 1 if direction == "right" else -1
        spots = [(cx - sign * gap / 2, 50.0), (cx + sign * gap / 2, 50.0)]
    else:
        sign = 1 if direction == "down" else -1
        spots = [(cx, 50 - sign * gap), (cx, 50 + sign * gap)]
    return " ".join(chevron(x, y, size, direction) for x, y in spots)


# ---------------------------------------------------------------- dispatch

def art(kind: str, arg: str | None = None) -> str:
    if kind == "text":
        return text(arg or "")
    if kind == "sym":
        return {"cross": sym_cross, "circle": sym_circle,
                "square": sym_square, "triangle": sym_triangle}[arg]()
    if kind == "arrow":
        return arrow(arg or "up")
    if kind == "stick":
        return stick(arg)
    if kind == "bumper":
        return bumper()
    if kind == "trigger":
        return trigger()
    if kind == "icon":
        return {
            "menu": icon_menu, "view": icon_view, "minus": icon_minus,
            "plus": icon_plus, "share": icon_share, "touch": icon_touch,
            "home": icon_home, "ps": icon_ps,
        }[arg]()
    raise ValueError(f"unknown art kind: {kind}/{arg}")


def rounded_rect(x: float, y: float, w: float, h: float, r: float) -> str:
    """Background chip path."""
    return (
        f"M{_fmt(x + r)} {_fmt(y)} "
        f"H{_fmt(x + w - r)} Q{_fmt(x + w)} {_fmt(y)} {_fmt(x + w)} {_fmt(y + r)} "
        f"V{_fmt(y + h - r)} Q{_fmt(x + w)} {_fmt(y + h)} {_fmt(x + w - r)} {_fmt(y + h)} "
        f"H{_fmt(x + r)} Q{_fmt(x)} {_fmt(y + h)} {_fmt(x)} {_fmt(y + h - r)} "
        f"V{_fmt(y + r)} Q{_fmt(x)} {_fmt(y)} {_fmt(x + r)} {_fmt(y)} Z"
    )
