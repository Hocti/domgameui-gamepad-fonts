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
    print(f"wrote {count} pad svg files + {kb} keyboard svg files under {SVG_DIR}")


if __name__ == "__main__":
    main()
