#!/usr/bin/env python3
"""Build COLR/CPAL colour webfonts from the svg/ source folder.

This is *the* svg -> webfont step. For every font id it reads svg/<id>/<slot>.svg,
turns the `data-layer="bg"` and `data-layer="fg"` paths into two outline glyphs,
stacks them as a COLRv0 base glyph, and dedupes the fills into a CPAL palette.

Outputs:
  dist-fonts/<id>.woff2      one colour font per sheet
  src/fonts.generated.ts     base64 @font-face CSS + family map (self-contained)

COLR/CPAL is used (not OpenType-SVG) because the target is Chromium (Electron /
Steam / web shells), which renders COLR but not SVG-in-OpenType.
"""

import base64
import json
import os
import xml.etree.ElementTree as ET

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import parse_path

import spec

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SVG_DIR = os.path.join(ROOT, "svg")
DIST = os.path.join(ROOT, "dist-fonts")
SRC = os.path.join(ROOT, "src")

with open(os.path.join(ROOT, "glyphmap.json")) as fh:
    GLYPHMAP = json.load(fh)
UPM = GLYPHMAP["unitsPerEm"]
SLOT_CP = {slot: int(cp, 16) for slot, cp in GLYPHMAP["slots"].items()}

# SVG (0..100, y down)  ->  font em (0..UPM, y up)
SCALE = UPM / 100.0
FLIP = (SCALE, 0, 0, -SCALE, 0, UPM)

SVG_NS = "{http://www.w3.org/2000/svg}"


def _hex_to_rgba(h: str) -> tuple[float, float, float, float]:
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, 1.0)


def _outline_charstring(path_d: str):
    pen = T2CharStringPen(UPM, None)
    parse_path(path_d, TransformPen(pen, FLIP))
    return pen.getCharString()


def _empty_charstring():
    return T2CharStringPen(UPM, None).getCharString()


def _read_layers(svg_path: str):
    """-> (bg_d, bg_fill, fg_d, fg_fill)."""
    root = ET.parse(svg_path).getroot()
    layers = {}
    for p in root.iter(f"{SVG_NS}path"):
        layers[p.get("data-layer")] = (p.get("d"), p.get("fill"))
    return layers["bg"], layers["fg"]


def build_font(font: dict) -> str:
    glyph_order = [".notdef"]
    char_strings = {".notdef": _empty_charstring()}
    cmap: dict[int, str] = {}
    colr: dict[str, list[tuple[str, int]]] = {}
    palette: list[tuple[float, float, float, float]] = []
    color_index: dict[str, int] = {}

    def pal(hex_color: str) -> int:
        if hex_color not in color_index:
            color_index[hex_color] = len(palette)
            palette.append(_hex_to_rgba(hex_color))
        return color_index[hex_color]

    for slot in spec.SLOTS:
        svg_path = os.path.join(SVG_DIR, font["id"], f"{slot}.svg")
        (bg_d, bg_fill), (fg_d, fg_fill) = _read_layers(svg_path)

        base = slot
        bg_name = f"{slot}.bg"
        fg_name = f"{slot}.fg"
        glyph_order += [base, bg_name, fg_name]
        char_strings[base] = _empty_charstring()
        char_strings[bg_name] = _outline_charstring(bg_d)
        char_strings[fg_name] = _outline_charstring(fg_d)
        cmap[SLOT_CP[slot]] = base
        colr[base] = [(bg_name, pal(bg_fill)), (fg_name, pal(fg_fill))]

    metrics = {name: (UPM, 0) for name in glyph_order}

    fb = FontBuilder(UPM, isTTF=False)
    fb.setupGlyphOrder(glyph_order)
    fb.setupCharacterMap(cmap)
    fb.setupCFF(font["family"], {"FullName": font["family"]}, char_strings, {})
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=UPM, descent=0)
    fb.setupNameTable({"familyName": font["family"], "styleName": "Regular"})
    fb.setupOS2(sTypoAscender=UPM, sTypoDescender=0, usWinAscent=UPM, usWinDescent=0)
    fb.setupPost()
    fb.setupCOLR(colr)
    fb.setupCPAL([palette])

    os.makedirs(DIST, exist_ok=True)
    out = os.path.join(DIST, f"{font['id']}.woff2")
    fb.font.flavor = "woff2"
    fb.save(out)
    return out


def build_keyboard_font() -> tuple[str, dict[str, str]]:
    """Build the keyboard font (variable advance widths). -> (woff2_path, {code: char})."""
    glyph_order = [".notdef"]
    char_strings = {".notdef": _empty_charstring()}
    cmap: dict[int, str] = {}
    colr: dict[str, list[tuple[str, int]]] = {}
    palette: list[tuple[float, float, float, float]] = []
    color_index: dict[str, int] = {}
    metrics: dict[str, tuple[int, int]] = {".notdef": (UPM, 0)}
    code_to_char: dict[str, str] = {}

    def pal(hex_color: str) -> int:
        if hex_color not in color_index:
            color_index[hex_color] = len(palette)
            palette.append(_hex_to_rgba(hex_color))
        return color_index[hex_color]

    for code, _label, w, cp, _arrow in spec.keyboard_glyphs():
        (bg_d, bg_fill), (fg_d, fg_fill) = _read_layers(
            os.path.join(SVG_DIR, "keyboard", f"{code}.svg")
        )
        bg_name, fg_name = f"{code}.bg", f"{code}.fg"
        glyph_order += [code, bg_name, fg_name]
        char_strings[code] = _empty_charstring()
        char_strings[bg_name] = _outline_charstring(bg_d)
        char_strings[fg_name] = _outline_charstring(fg_d)
        # variable advance width — this is what makes keys different lengths
        adv = round(w * UPM)
        metrics[code] = (adv, 0)
        metrics[bg_name] = (adv, 0)
        metrics[fg_name] = (adv, 0)
        cmap[cp] = code
        colr[code] = [(bg_name, pal(bg_fill)), (fg_name, pal(fg_fill))]
        code_to_char[code] = chr(cp)

    fb = FontBuilder(UPM, isTTF=False)
    fb.setupGlyphOrder(glyph_order)
    fb.setupCharacterMap(cmap)
    fb.setupCFF(spec.KB_FAMILY, {"FullName": spec.KB_FAMILY}, char_strings, {})
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=UPM, descent=0)
    fb.setupNameTable({"familyName": spec.KB_FAMILY, "styleName": "Regular"})
    fb.setupOS2(sTypoAscender=UPM, sTypoDescender=0, usWinAscent=UPM, usWinDescent=0)
    fb.setupPost()
    fb.setupCOLR(colr)
    fb.setupCPAL([palette])

    os.makedirs(DIST, exist_ok=True)
    out = os.path.join(DIST, "keyboard.woff2")
    fb.font.flavor = "woff2"
    fb.save(out)
    return out, code_to_char


def _face_css(family: str, path: str) -> str:
    with open(path, "rb") as fh:
        b64 = base64.b64encode(fh.read()).decode("ascii")
    return (
        f"@font-face{{font-family:'{family}';font-display:block;"
        f"src:url(data:font/woff2;base64,{b64}) format('woff2');}}"
    )


def write_generated_ts(
    built: list[tuple[str, str, str]],
    kb: tuple[str, str, dict[str, str]],
) -> None:
    """built: list of (id, family, woff2_path). kb: (family, woff2_path, {code: char})."""
    families = {}
    css = "".join(_face_css(family, path) for _fid, family, path in built)
    for fid, family, _path in built:
        families[fid] = family

    kb_family, kb_path, kb_map = kb
    kb_css = _face_css(kb_family, kb_path)

    ts = (
        "// AUTO-GENERATED by scripts/build_fonts.py — do not edit.\n"
        "/* eslint-disable */\n"
        f"export const UNITS_PER_EM = {UPM};\n\n"
        "export const FONT_FAMILIES = "
        + json.dumps(families, indent=2)
        + " as const;\n\n"
        "export type FontId = keyof typeof FONT_FAMILIES;\n\n"
        "export const PAD_FONT_FACE_CSS = " + json.dumps(css) + ";\n\n"
        f"export const KEYBOARD_FONT_FAMILY = {json.dumps(kb_family)};\n\n"
        "export const KEYBOARD_FONT_FACE_CSS = " + json.dumps(kb_css) + ";\n\n"
        "/** KeyboardEvent.code -> the Private-Use character that renders that key cap. */\n"
        "export const KB_GLYPH: Record<string, string> = "
        + json.dumps(kb_map, indent=2)
        + ";\n"
    )
    os.makedirs(SRC, exist_ok=True)
    with open(os.path.join(SRC, "fonts.generated.ts"), "w") as fh:
        fh.write(ts)


def main() -> None:
    built = []
    for font in spec.FONTS:
        out = build_font(font)
        size = os.path.getsize(out)
        print(f"  {font['id']:14s} -> {os.path.relpath(out, ROOT)}  ({size:,} bytes)")
        built.append((font["id"], font["family"], out))
    kb_out, kb_map = build_keyboard_font()
    print(f"  {'keyboard':14s} -> {os.path.relpath(kb_out, ROOT)}  "
          f"({os.path.getsize(kb_out):,} bytes, {len(kb_map)} keys)")
    write_generated_ts(built, (spec.KB_FAMILY, kb_out, kb_map))
    print(f"wrote src/fonts.generated.ts ({len(built)} pad families + keyboard)")


if __name__ == "__main__":
    main()
