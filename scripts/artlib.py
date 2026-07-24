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
