#!/usr/bin/env python3
"""Generate the source SVGs from spec.py and glyph_art.py.

Writes svg/<family>/<name>.svg, one `<path data-layer="lN" fill=…>` per layer, painted back to
front. The SVGs are what build_fonts.py reads; every run replaces the whole svg/ tree, so a
glyph dropped from spec.py disappears here too.
"""

import os
import shutil

import glyph_art
import spec

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SVG_DIR = os.path.join(ROOT, "svg")


def _svg(vw: float, layers) -> str:
    body = "".join(
        f'  <path data-layer="l{i}" fill="{fill}" d="{shape.d()}"/>\n'
        for i, (fill, shape) in enumerate(layers)
        if shape
    )
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {round(vw)} 100">\n{body}</svg>\n'


def _write(family: str, name: str, vw: float, layers) -> None:
    with open(os.path.join(SVG_DIR, family, f"{name}.svg"), "w") as fh:
        fh.write(_svg(vw, layers))


def main() -> None:
    shutil.rmtree(SVG_DIR, ignore_errors=True)
    for family in [f["id"] for f in spec.FONTS] + ["keyboard", "common", "mouse"]:
        os.makedirs(os.path.join(SVG_DIR, family))

    count = 0
    for font in spec.FONTS:
        for slot in spec.SLOTS:
            face, glyph, kind, arg = spec.resolve(font, slot)
            _write(font["id"], slot, 100.0, glyph_art.pad_layers(face, glyph, kind, arg))
            count += 1

    for code, label, shape, caption, art, _cp in spec.keyboard_glyphs():
        _write("keyboard", code, *glyph_art.keyboard_layers(label, shape, caption, art))
    for code, label, icon, caption, _cp in spec.keyboard_mac_glyphs():
        _write("keyboard", f"{code}.mac", *glyph_art.keyboard_mac_layers(label, icon, caption))

    for name, kind, label, direction, double, _cp in spec.common_glyphs():
        combo = spec.DIR_COMBO_ARMS.get(direction) if direction else None
        vw, layers = glyph_art.common_layers(kind, label, direction, double, combo)
        _write("common", name, vw, layers)

    for slot, _cp in spec.mouse_glyphs():
        _write("mouse", slot, 100.0, glyph_art.mouse_layers(slot))

    print(
        f"wrote {count} pad + {len(spec.KEYBOARD_KEYS) + len(spec.KEYBOARD_MAC_KEYS)} keyboard + {len(spec.common_glyphs())} common "
        f"+ {len(spec.MOUSE_SLOTS)} mouse svg files under {SVG_DIR}"
    )


if __name__ == "__main__":
    main()
