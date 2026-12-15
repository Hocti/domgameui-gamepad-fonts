"""The drawings: every glyph as a list of (fill, Shape) layers, painted back to front.

All art sits on a 100-unit em. A raised part is three layers — a mid-grey wall, a light bevel
on top of it nudged up by `lip`, and the dark face inset into the bevel — which is what gives a
button or key cap its height. Labels are set in a real font (artlib.text).
"""

import math

import artlib
import spec
from artlib import Shape, chevron, circle, ellipse, hull, ring, rpoly, rrect, stroke, text, union

Layers = list[tuple[str, Shape]]

CY = 46.0           # the middle of a raised part's top face; the wall hangs below it
STRIP = 40.0        # width of the `>>` double-tap column


def _scaled(shape_layers: Layers, k: float, cx: float, cy: float) -> Layers:
    return [(c, s.scaled(k, cx, cy)) for c, s in shape_layers]


def _shift(layers: Layers, dx: float) -> Layers:
    return [(c, s.moved(dx, 0)) for c, s in layers]


def _slab(x: float, y: float, w: float, h: float, r, border: float, lip: float, face: str,
          rim: str = spec.RIM) -> Layers:
    """A raised rounded part: its top face is (x, y, w, h); the wall shows `lip` below it."""
    radii = (r, r, r, r) if isinstance(r, (int, float)) else r
    inner = tuple(max(c - border, 2.0) for c in radii)
    return [
        (spec.WALL, rrect(x, y + lip, w, h, radii)),
        (rim, rrect(x, y, w, h, radii)),
        (face, rrect(x + border, y + border, w - 2 * border, h - 2 * border, inner)),
    ]


def _disc(cx: float, cy: float, r: float, border: float, lip: float, face: str,
          rim: str = spec.RIM) -> Layers:
    return [
        (spec.WALL, circle(cx, cy + lip, r)),
        (rim, circle(cx, cy, r)),
        (face, circle(cx, cy, r - border)),
    ]


# ---------------------------------------------------------------- pad buttons

def _poly_ring(points, thickness: float, r: float) -> Shape:
    """An outlined regular polygon: the inner outline is the outer one pulled in by `thickness`."""
    cx = sum(p[0] for p in points) / len(points)
    cy = sum(p[1] for p in points) / len(points)
    n = len(points)
    circum = math.hypot(points[0][0] - cx, points[0][1] - cy)
    inradius = circum * math.cos(math.pi / n)
    k = (inradius - thickness) / inradius
    inner = [(cx + (x - cx) * k, cy + (y - cy) * k) for x, y in points]
    return ring(rpoly(points, r), rpoly(inner, max(r - thickness / 2, 0.5)))


def _symbol(name: str, cx: float, cy: float) -> Shape:
    if name == "cross":
        return stroke([(cx - 15, cy - 15), (cx + 15, cy + 15)], 8.5) + stroke([(cx + 15, cy - 15), (cx - 15, cy + 15)], 8.5)
    if name == "circle":
        return ring(circle(cx, cy, 19), circle(cx, cy, 10.5))
    if name == "square":
        return ring(rrect(cx - 17, cy - 17, 34, 34, 4), rrect(cx - 9, cy - 9, 18, 18, 1.5))
    tri = [(cx + 25 * math.cos(math.radians(a)), cy + 25 * math.sin(math.radians(a)) + 4)
           for a in (-90, 30, 150)]
    return _poly_ring(tri, 6.5, 3.0)


def _bars(cx: float, cy: float, n: int, w: float, thick: float, gap: float) -> Shape:
    top = cy - (n - 1) * gap / 2
    return union(*(rrect(cx - w / 2, top + i * gap - thick / 2, w, thick, thick / 2) for i in range(n)))


def _icon(name: str, cx: float, cy: float) -> Shape:
    if name == "menu":
        return _bars(cx, cy, 3, 28, 5.5, 10)
    if name == "minus":
        return _bars(cx, cy, 1, 28, 6.5, 0)
    if name == "plus":
        return _bars(cx, cy, 1, 28, 6.5, 0) + rrect(cx - 3.25, cy - 14, 6.5, 28, 3.25)
    if name == "view":
        front = ring(rrect(cx - 4, cy - 14, 22, 18, 3), rrect(cx - 0.5, cy - 10.5, 15, 11, 1))
        back = stroke([(cx - 7, cy - 4), (cx - 17, cy - 4), (cx - 17, cy + 14), (cx + 5, cy + 14), (cx + 5, cy + 7)], 3.6)
        return front + back
    if name == "xbox":
        return ring(circle(cx, cy, 21), circle(cx, cy, 16.5)) + text("X", cx, cy, 20, center="cap")
    if name == "ps":
        return text("PS", cx, cy, 24, 46)
    if name == "home":
        pts = [(cx, cy - 19), (cx + 20, cy - 1), (cx + 14, cy - 1), (cx + 14, cy + 16), (cx + 5, cy + 16),
               (cx + 5, cy + 5), (cx - 5, cy + 5), (cx - 5, cy + 16), (cx - 14, cy + 16), (cx - 14, cy - 1),
               (cx - 20, cy - 1)]
        return rpoly(pts, 2.2)
    if name == "share":
        return ring(rrect(cx - 18, cy - 13, 36, 26, 7), rrect(cx - 13.5, cy - 8.5, 27, 17, 4)) + circle(cx, cy, 6.5)
    if name == "touch":
        return ring(rrect(cx - 20, cy - 13, 40, 26, 7), rrect(cx - 15.5, cy - 8.5, 31, 17, 4)) + rrect(cx - 7, cy + 3, 14, 4, 2)
    raise ValueError(f"unknown icon: {name}")


def pad_layers(face: str, glyph: str, kind: str, arg: str) -> Layers:
    """One vendor-sheet glyph: `face` is the button colour, `glyph` the colour drawn on it."""
    if kind == "bumper":
        return _slab(6, 24, 88, 46, 18, 6, 8, face) + [(glyph, text(arg, 50, 47, 24, 66))]
    if kind == "trigger":
        return _slab(15, 4, 70, 78, (32, 32, 10, 10), 6, 10, face) + [(glyph, text(arg, 50, 43, 25, 50))]
    if kind == "stick":
        return stick_layers(arg, pressed=True)
    layers = _disc(50, CY, 44, 8, 6, face)
    if kind == "text":
        art = text(arg, 50, CY, 38 if len(arg) == 1 else 25, 48)
    elif kind == "sym":
        art = _symbol(arg, 50, CY)
    else:
        art = _icon(arg, 50, CY)
    return layers + [(glyph, art)]


# ---------------------------------------------------------------- sticks and the d-pad

_STICK_WELL = (50.0, 48.0)
_CAP_R = 23.0
_CAP_REST = (50.0, 42.0)
_CAP_HEIGHT = 9.0
_TILT = 10.0

_DIR_VEC = {
    "up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0),
    "upleft": (-1, -1), "upright": (1, -1), "downleft": (-1, 1), "downright": (1, 1),
}


def stick_layers(label: str, direction: str | None = None, pressed: bool = False) -> Layers:
    wx, wy = _STICK_WELL
    well_rim = spec.WHITE if pressed else spec.RIM
    layers: Layers = [(well_rim, circle(wx, wy, 44)), (spec.FACE, circle(wx, wy, 38))]
    if pressed:
        cx, cy, r = wx, wy + 2, _CAP_R - 2
        layers.append((spec.FACE_DEEP, circle(wx, wy, 31)))
    else:
        cx, cy, r = _CAP_REST[0], _CAP_REST[1], _CAP_R
        if direction:
            ux, uy = _DIR_VEC[direction]
            n = math.hypot(ux, uy)
            cx, cy = cx + ux / n * _TILT, cy + uy / n * _TILT
        base = (cx, cy + _CAP_HEIGHT)
        layers.append((spec.WALL, hull((wx, wy), 14.0, base, r)))
    layers += [
        (spec.CAP, circle(cx, cy, r)),
        (spec.CAP_DISH, circle(cx, cy, r - 5.5)),
        (spec.INK, text(label, cx, cy, 15, 2 * (r - 8))),
    ]
    return layers


def _cross(cx: float, cy: float, half: float, ext: float, r: float) -> Shape:
    return rpoly([
        (cx - half, cy - ext), (cx + half, cy - ext), (cx + half, cy - half), (cx + ext, cy - half),
        (cx + ext, cy + half), (cx + half, cy + half), (cx + half, cy + ext), (cx - half, cy + ext),
        (cx - half, cy + half), (cx - ext, cy + half), (cx - ext, cy - half), (cx - half, cy - half),
    ], r)


_ARM_ANGLE = {"up": 0, "right": 90, "down": 180, "left": 270}
_ARM_TRI = [(50.0, CY - 35), (50.0 + 7.5, CY - 22), (50.0 - 7.5, CY - 22)]

DIR_ARMS = {
    "up": ("up",), "down": ("down",), "left": ("left",), "right": ("right",),
    "upleft": ("up", "left"), "upright": ("up", "right"),
    "downleft": ("down", "left"), "downright": ("down", "right"),
}


def _arm_triangles(arms) -> Shape:
    return union(*(rpoly(_ARM_TRI, 1.6).rotated(_ARM_ANGLE[a], 50, CY) for a in arms))


def dpad_layers(arms) -> Layers:
    lit = _arm_triangles(arms) if arms else Shape()
    return [
        (spec.WALL, _cross(50, CY + 6, 17, 44, 8)),
        (spec.RIM, _cross(50, CY, 17, 44, 8)),
        (spec.FACE, _cross(50, CY, 12, 39, 5)),
        (spec.FACE_DEEP, circle(50, CY, 8)),
        (spec.IDLE, _arm_triangles(("up", "right", "down", "left"))),
        (spec.WHITE, lit),
    ]


def _double_chevrons(direction: str, x0: float) -> Shape:
    cx, size, gap = x0 + STRIP / 2, 13.0, 17.0
    if direction in ("left", "right"):
        sign = 1 if direction == "right" else -1
        spots = [(cx - sign * gap / 2, CY), (cx + sign * gap / 2, CY)]
    else:
        sign = 1 if direction == "down" else -1
        spots = [(cx, CY - sign * gap), (cx, CY + sign * gap)]
    return union(*(chevron(x, y, size, direction, 6.0) for x, y in spots))


_COMBO_SPOT = {"left": (11.0, CY + 2), "right": (89.0, CY + 2), "up": (50.0, 9.0), "down": (50.0, 91.0)}


def common_layers(kind: str, label: str | None, direction: str | None, double: bool,
                  combo: tuple[str, ...] | None) -> tuple[float, Layers]:
    """-> (viewBox width, layers) for one common-sheet glyph."""
    left_strip = double and direction == "left"
    vw = 100.0 + (STRIP if double else 0.0)

    if kind == "dpad":
        arms = combo or (DIR_ARMS[direction] if direction else None)
        layers = dpad_layers(arms)
    elif combo:
        layers = _scaled(stick_layers(label), 0.6, 50, CY + 2)
        layers.append((spec.MARK, union(*(chevron(*_COMBO_SPOT[d], 12.0, d, 6.0) for d in combo))))
    else:
        layers = stick_layers(label, direction, pressed=kind == "press")

    if double:
        if left_strip:
            layers = _shift(layers, STRIP)
        layers.append((spec.MARK, _double_chevrons(direction, 0.0 if left_strip else 100.0)))
    return vw, layers


# ---------------------------------------------------------------- keyboard

def keyboard_layers(label: str, width: float, arrow: str | None) -> Layers:
    vw = width * 100.0
    layers = _slab(4, 4, vw - 8, 82, 14, 5, 10, spec.FACE)
    cx, cy = vw / 2, 45.0
    if arrow:
        tri = rpoly([(cx, cy - 15), (cx + 15, cy + 11), (cx - 15, cy + 11)], 3.0)
        return layers + [(spec.WHITE, tri.rotated(_ARM_ANGLE[arrow], cx, cy))]
    n = len(label)
    cap = {1: 40.0, 2: 32.0, 3: 28.0}.get(n, 24.0)
    ink = not label.isalnum() and n == 1 and label not in ",.;'`"
    return layers + [(spec.WHITE, text(label, cx, cy, cap, vw - 26, "ink" if ink else "cap"))]


# ---------------------------------------------------------------- mouse

_CLICK_HI = {
    "left": rrect(29, 9, 20, 35, (19, 3, 3, 3)),
    "right": rrect(51, 9, 20, 35, (3, 19, 3, 3)),
    "middle": rrect(47, 16, 6, 14, 3),
    "prev": rrect(13.5, 30.5, 10, 13, 5),
    "next": rrect(13.5, 50.5, 10, 13, 5),
}


def mouse_layers(slot: str) -> Layers:
    if slot in _CLICK_HI:
        def paint(name: str, idle: str = spec.IDLE) -> str:
            return spec.WHITE if slot == name else idle

        return [
            (spec.FACE, rrect(11, 28, 15, 18, 7) + rrect(11, 48, 15, 18, 7)),
            (paint("prev"), _CLICK_HI["prev"]),
            (paint("next"), _CLICK_HI["next"]),
        ] + _slab(24, 4, 52, 84, 24, 5, 8, spec.FACE) + [
            (paint("left"), _CLICK_HI["left"]),
            (paint("right"), _CLICK_HI["right"]),
            (spec.FACE_DEEP, rrect(45, 13, 10, 20, 5)),
            (paint("middle", spec.MARK), _CLICK_HI["middle"]),
        ]
    vertical = slot in ("wheelUp", "wheelDown")
    if vertical:
        layers = _slab(34, 4, 32, 82, 16, 5, 10, spec.FACE)
        direction = "up" if slot == "wheelUp" else "down"
        spots = [(50, CY - 11), (50, CY + 11)]
    else:
        layers = _slab(4, 30, 92, 32, 16, 5, 10, spec.FACE)
        direction = "left" if slot == "wheelLeft" else "right"
        spots = [(50 - 11, 46), (50 + 11, 46)]
    return layers + [(spec.WHITE, union(*(chevron(x, y, 8.0, direction, 5.0) for x, y in spots)))]
