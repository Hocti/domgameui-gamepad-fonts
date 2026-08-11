#!/usr/bin/env python3
"""Generate the source SVGs from spec.py.

Writes svg/<font-id>/<slot>.svg, each a 2-layer chip:
    <path data-layer="bg" fill="#..." d="..."/>   background chip
    <path data-layer="fg" fill="#..." d="..."/>   letter / symbol / icon

These SVGs are the editable source of truth. Re-run after editing spec.py or
the art library; hand-tweak an individual SVG and build_fonts.py will pick it up.
"""

import os

import artlib
import spec

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SVG_DIR = os.path.join(ROOT, "svg")

BG_PATH = artlib.rounded_rect(6, 6, 88, 88, 18)

TEMPLATE = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">\n'
    '  <path data-layer="bg" fill="{bg}" d="{bgd}"/>\n'
    '  <path data-layer="fg" fill="{fg}" d="{fgd}"/>\n'
    "</svg>\n"
)

# viewBox width scales with the key width so a wide key (Space/Enter/Shift) is a
# wide chip; the height stays 100 (one em cell tall).
KB_TEMPLATE = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {vw} 100">\n'
    '  <path data-layer="bg" fill="{bg}" d="{bgd}"/>\n'
    '  <path data-layer="fg" fill="{fg}" d="{fgd}"/>\n'
    "</svg>\n"
)


def _kb_label_art(label: str, cell_w: float, arrow_dir):
    """Foreground path for a key: an arrow, or the label centred in the cap."""
    if arrow_dir:
        # arrow() draws centred in a 0..100 box; keys with arrows are 1 cell wide.
        return artlib.arrow(arrow_dir)
    n = max(len(label), 1)
    inner = cell_w - 16
    # cap the label width so short labels on a wide cap aren't grossly stretched
    target = min(inner, n * 42 + 12)
    x0 = (cell_w - target) / 2.0
    stroke = {1: 7.0, 2: 5.5, 3: 4.5}.get(n, 4.0)
    return artlib.text(label, box=(x0, 28, x0 + target, 72), w=stroke)


def _layers_svg(vw: float, layers) -> str:
    """N-layer SVG; layers is a list of (fill, path_d), painted back to front."""
    body = "".join(
        f'  <path data-layer="l{i}" fill="{fill}" d="{d}"/>\n'
        for i, (fill, d) in enumerate(layers)
        if d
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {round(vw)} 100">\n'
        f"{body}</svg>\n"
    )


def _common_layers(kind: str, label, direction, double: bool):
    """-> (viewBox width, [(fill, path_d), ...]) for one common-sheet glyph."""
    # a left double-tap puts its chevrons before the icon, so the icon shifts right
    left_strip = double and direction == "left"
    dx = artlib.CHEVRON_STRIP if left_strip else 0.0
    vw = 100.0 + (artlib.CHEVRON_STRIP if double else 0.0)
    chevrons = (
        artlib.double_chevron(direction, 0.0 if left_strip else 100.0) if double else ""
    )

    # `lr` / `ud` / `all` light several arms at once and leave the input itself at rest
    combo = spec.DIR_COMBO_ARMS.get(direction) if direction else None

    if kind == "dpad":
        arms = combo or (artlib.DIR_ARMS[direction] if direction else None)
        active = artlib.dpad_triangles(arms, dx) if arms else ""
        return vw, [
            (spec.COMMON_BODY, artlib.dpad_cross(dx)),
            (spec.COMMON_IDLE, artlib.dpad_triangles(spec.DIR4, dx)),
            (spec.COMMON_HI, " ".join(p for p in (active, chevrons) if p)),
        ]

    pressed = kind == "press"
    # A combined glyph keeps the head centred and puts arrows around it. Simply overlaying
    # the direction art on the ordinary stick drawing is enough to read at hint-bar size,
    # which is all these have to do.
    tilt = None if combo else direction
    head = artlib.stick_top(tilt, dx, pressed)
    if pressed:
        head += " " + artlib.press_arrow(dx)
    if combo:
        head += " " + artlib.combo_chevrons(combo, dx)
    return vw, [
        (spec.COMMON_BODY, artlib.stick_range(dx)),
        (spec.COMMON_HI, " ".join(p for p in (head, chevrons) if p)),
        (spec.COMMON_LABEL, artlib.stick_label(label, tilt, dx, pressed)),
    ]


def gen_common() -> int:
    out = os.path.join(SVG_DIR, "common")
    os.makedirs(out, exist_ok=True)
    for name, kind, label, direction, double, _w, _cp in spec.common_glyphs():
        vw, layers = _common_layers(kind, label, direction, double)
        with open(os.path.join(out, f"{name}.svg"), "w") as fh:
            fh.write(_layers_svg(vw, layers))
    return len(spec.common_glyphs())


# ---------------------------------------------------------------- mouse sheet
#
# A top-down mouse silhouette: two top click regions (left/right), a centre
# scroll-wheel slot (doubles as the "middle" click), and two side thumb-button
# nubs (prev/next), all sitting on one rounded body. Click glyphs relight the
# active region white over an idle-grey cluster of every region, mirroring how
# `_common_layers` lights one d-pad arm. The four wheel glyphs are a separate,
# simpler icon: a scroll-wheel pill with a directional chevron.

_MOUSE_BODY = artlib.rounded_rect(24, 40, 52, 52, 20)
_MOUSE_LEFT_BTN = artlib.rounded_rect(24, 8, 22, 32, 10)
_MOUSE_RIGHT_BTN = artlib.rounded_rect(54, 8, 22, 32, 10)
_MOUSE_WHEEL_SLOT = artlib.rounded_rect(46, 14, 8, 20, 4)
_MOUSE_PREV_NUB = artlib.rounded_rect(14, 44, 12, 14, 6)   # front-left thumb button (back)
_MOUSE_NEXT_NUB = artlib.rounded_rect(14, 62, 12, 14, 6)   # rear-left thumb button (forward)

_MOUSE_CLICK_ACTIVE = {
    "left": _MOUSE_LEFT_BTN,
    "right": _MOUSE_RIGHT_BTN,
    "middle": _MOUSE_WHEEL_SLOT,
    "prev": _MOUSE_PREV_NUB,
    "next": _MOUSE_NEXT_NUB,
}
_MOUSE_IDLE_CLUSTER = " ".join(
    (_MOUSE_LEFT_BTN, _MOUSE_RIGHT_BTN, _MOUSE_WHEEL_SLOT, _MOUSE_PREV_NUB, _MOUSE_NEXT_NUB)
)

# (pill path, chevron centre, chevron direction)
_MOUSE_WHEEL_ICON = {
    "wheelUp": (artlib.rounded_rect(42, 20, 16, 60, 8), (50, 33), "up"),
    "wheelDown": (artlib.rounded_rect(42, 20, 16, 60, 8), (50, 67), "down"),
    "wheelLeft": (artlib.rounded_rect(20, 42, 60, 16, 8), (33, 50), "left"),
    "wheelRight": (artlib.rounded_rect(20, 42, 60, 16, 8), (67, 50), "right"),
}


def _mouse_layers(slot: str):
    """-> [(fill, path_d), ...] for one mouse-font glyph."""
    if slot in _MOUSE_CLICK_ACTIVE:
        return [
            (spec.COMMON_BODY, _MOUSE_BODY),
            (spec.COMMON_IDLE, _MOUSE_IDLE_CLUSTER),
            (spec.COMMON_HI, _MOUSE_CLICK_ACTIVE[slot]),
        ]
    pill, (cx, cy), direction = _MOUSE_WHEEL_ICON[slot]
    return [
        (spec.COMMON_BODY, pill),
        (spec.COMMON_HI, artlib.chevron(cx, cy, 14, direction, 7)),
    ]


def gen_mouse() -> int:
    out = os.path.join(SVG_DIR, "mouse")
    os.makedirs(out, exist_ok=True)
    for slot, _cp in spec.mouse_glyphs():
        with open(os.path.join(out, f"{slot}.svg"), "w") as fh:
            fh.write(_layers_svg(100.0, _mouse_layers(slot)))
    return len(spec.MOUSE_SLOTS)


def gen_keyboard() -> int:
    out = os.path.join(SVG_DIR, "keyboard")
    os.makedirs(out, exist_ok=True)
    count = 0
    for code, label, w, _cp, arrow_dir in spec.keyboard_glyphs():
        vw = round(w * 100)
        bgd = artlib.rounded_rect(4, 6, vw - 8, 88, 16)
        fgd = _kb_label_art(label, vw, arrow_dir)
        svg = KB_TEMPLATE.format(vw=vw, bg=spec.KB_CHIP, fg=spec.KB_LABEL, bgd=bgd, fgd=fgd)
        with open(os.path.join(out, f"{code}.svg"), "w") as fh:
            fh.write(svg)
        count += 1
    return count


def main() -> None:
    count = 0
    for font in spec.FONTS:
        out = os.path.join(SVG_DIR, font["id"])
        os.makedirs(out, exist_ok=True)
        for slot in spec.SLOTS:
            bg, fg, kind, arg = spec.resolve(font, slot)
            fgd = artlib.art(kind, arg)
            svg = TEMPLATE.format(bg=bg, fg=fg, bgd=BG_PATH, fgd=fgd)
            with open(os.path.join(out, f"{slot}.svg"), "w") as fh:
                fh.write(svg)
            count += 1
    kb = gen_keyboard()
    common = gen_common()
    mouse = gen_mouse()
    print(f"wrote {count} pad + {kb} keyboard + {common} common + {mouse} mouse svg files under {SVG_DIR}")


if __name__ == "__main__":
    main()
