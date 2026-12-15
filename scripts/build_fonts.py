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
assert set(SLOT_CP) == set(spec.SLOTS), "glyphmap.json and spec.SLOTS list different slots"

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


def _read_svg(svg_path: str) -> tuple[float, list[tuple[str, str]]]:
    """-> (viewBox width, [(path_d, fill), ...] for every data-layer path, in paint order)."""
    root = ET.parse(svg_path).getroot()
    return float(root.get("viewBox").split()[2]), [
        (p.get("d"), p.get("fill"))
        for p in root.iter(f"{SVG_NS}path")
        if p.get("data-layer") is not None
    ]


def build_colr_font(family: str, out_name: str, entries) -> str:
    """entries: [(glyph_name, svg_path, codepoint), ...]; the advance is the SVG's own width."""
    glyph_order = [".notdef"]
    char_strings = {".notdef": _empty_charstring()}
    metrics: dict[str, tuple[int, int]] = {".notdef": (UPM, 0)}
    cmap: dict[int, str] = {}
    colr: dict[str, list[tuple[str, int]]] = {}
    palette: list[tuple[float, float, float, float]] = []
    color_index: dict[str, int] = {}

    def pal(hex_color: str) -> int:
        if hex_color not in color_index:
            color_index[hex_color] = len(palette)
            palette.append(_hex_to_rgba(hex_color))
        return color_index[hex_color]

    for name, svg_path, cp in entries:
        width, layers = _read_svg(svg_path)
        adv = round(width * SCALE)
        glyph_order.append(name)
        char_strings[name] = _empty_charstring()
        metrics[name] = (adv, 0)

        stack = []
        for i, (path_d, fill) in enumerate(layers):
            layer_name = f"{name}.l{i}"
            glyph_order.append(layer_name)
            char_strings[layer_name] = _outline_charstring(path_d)
            metrics[layer_name] = (adv, 0)
            stack.append((layer_name, pal(fill)))

        cmap[cp] = name
        colr[name] = stack

    fb = FontBuilder(UPM, isTTF=False)
    fb.setupGlyphOrder(glyph_order)
    fb.setupCharacterMap(cmap)
    fb.setupCFF(family, {"FullName": family}, char_strings, {})
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=UPM, descent=0)
    fb.setupNameTable({"familyName": family, "styleName": "Regular"})
    fb.setupOS2(sTypoAscender=UPM, sTypoDescender=0, usWinAscent=UPM, usWinDescent=0)
    fb.setupPost()
    fb.setupCOLR(colr)
    fb.setupCPAL([palette])

    os.makedirs(DIST, exist_ok=True)
    out = os.path.join(DIST, f"{out_name}.woff2")
    fb.font.flavor = "woff2"
    fb.save(out)
    return out


def build_font(font: dict) -> str:
    return build_colr_font(
        font["family"],
        font["id"],
        [
            (slot, os.path.join(SVG_DIR, font["id"], f"{slot}.svg"), SLOT_CP[slot])
            for slot in spec.SLOTS
        ],
    )


def build_keyboard_font() -> tuple[str, dict[str, str], dict[str, str]]:
    """-> (woff2_path, {KeyboardEvent.code: char}, the same for the caps a Mac prints differently)."""
    keys = {code: cp for code, *_rest, cp in spec.keyboard_glyphs()}
    mac = {code: cp for code, *_rest, cp in spec.keyboard_mac_glyphs()}
    named = [*keys.items(), *((f"{code}.mac", cp) for code, cp in mac.items())]
    out = build_colr_font(
        spec.KB_FAMILY,
        "keyboard",
        [(name, os.path.join(SVG_DIR, "keyboard", f"{name}.svg"), cp) for name, cp in named],
    )
    return out, {c: chr(cp) for c, cp in keys.items()}, {c: chr(cp) for c, cp in mac.items()}


def build_common_font() -> tuple[str, dict[str, str]]:
    """-> (woff2_path, {common slot name: char})."""
    glyphs = spec.common_glyphs()
    out = build_colr_font(
        spec.COMMON_FAMILY,
        "common",
        [
            (name, os.path.join(SVG_DIR, "common", f"{name}.svg"), cp)
            for name, *_rest, cp in glyphs
        ],
    )
    return out, {name: chr(cp) for name, *_rest, cp in glyphs}


def build_mouse_font() -> tuple[str, dict[str, str]]:
    """-> (woff2_path, {mouse slot: char})."""
    glyphs = spec.mouse_glyphs()
    out = build_colr_font(
        spec.MOUSE_FAMILY,
        "mouse",
        [
            (slot, os.path.join(SVG_DIR, "mouse", f"{slot}.svg"), cp)
            for slot, cp in glyphs
        ],
    )
    return out, {slot: chr(cp) for slot, cp in glyphs}


def _face_css(family: str, path: str) -> str:
    with open(path, "rb") as fh:
        b64 = base64.b64encode(fh.read()).decode("ascii")
    return (
        f"@font-face{{font-family:'{family}';font-display:block;"
        f"src:url(data:font/woff2;base64,{b64}) format('woff2');}}"
    )


def write_generated_ts(
    built: list[tuple[str, str, str]],
    kb: tuple[str, str, dict[str, str], dict[str, str]],
    common: tuple[str, str, dict[str, str]],
    mouse: tuple[str, str, dict[str, str]],
) -> None:
    """built: list of (id, family, woff2_path). common/mouse: (family, woff2_path, {name: char}); kb adds the Mac map."""
    families = {}
    css = "".join(_face_css(family, path) for _fid, family, path in built)
    for fid, family, _path in built:
        families[fid] = family

    kb_family, kb_path, kb_map, kb_mac_map = kb
    kb_css = _face_css(kb_family, kb_path)
    common_family, common_path, common_map = common
    common_css = _face_css(common_family, common_path)
    mouse_family, mouse_path, mouse_map = mouse
    mouse_css = _face_css(mouse_family, mouse_path)

    ts = (
        "// AUTO-GENERATED by scripts/build_fonts.py — do not edit.\n"
        "/* eslint-disable */\n"
        f"export const UNITS_PER_EM = {UPM};\n\n"
        "export const FONT_FAMILIES = "
        + json.dumps(families, indent=2)
        + " as const;\n\n"
        "export type FontId = keyof typeof FONT_FAMILIES;\n\n"
        "/** Neutral pad slot -> the Private-Use character every vendor font draws it at. */\n"
        "export const PAD_GLYPH = "
        + json.dumps({slot: chr(cp) for slot, cp in SLOT_CP.items()}, indent=2)
        + " as const;\n\n"
        "export const PAD_FONT_FACE_CSS = " + json.dumps(css) + ";\n\n"
        f"export const KEYBOARD_FONT_FAMILY = {json.dumps(kb_family)};\n\n"
        "export const KEYBOARD_FONT_FACE_CSS = " + json.dumps(kb_css) + ";\n\n"
        "/** KeyboardEvent.code -> the Private-Use character that renders that key cap. */\n"
        "export const KB_GLYPH: Record<string, string> = "
        + json.dumps(kb_map, indent=2)
        + ";\n\n"
        "/** The same, for the modifier caps a Mac prints differently. */\n"
        "export const KB_MAC_GLYPH: Record<string, string> = "
        + json.dumps(kb_mac_map, indent=2)
        + ";\n\n"
        f"export const COMMON_FONT_FAMILY = {json.dumps(common_family)};\n\n"
        "export const COMMON_FONT_FACE_CSS = " + json.dumps(common_css) + ";\n\n"
        "/** Controller-agnostic direction slot -> its Private-Use character. */\n"
        "export const COMMON_GLYPH = "
        + json.dumps(common_map, indent=2)
        + " as const;\n\n"
        f"export const MOUSE_FONT_FAMILY = {json.dumps(mouse_family)};\n\n"
        "export const MOUSE_FONT_FACE_CSS = " + json.dumps(mouse_css) + ";\n\n"
        "/** Mouse button/wheel slot -> its Private-Use character. */\n"
        "export const MOUSE_GLYPH = "
        + json.dumps(mouse_map, indent=2)
        + " as const;\n"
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
    kb_out, kb_map, kb_mac_map = build_keyboard_font()
    print(f"  {'keyboard':14s} -> {os.path.relpath(kb_out, ROOT)}  "
          f"({os.path.getsize(kb_out):,} bytes, {len(kb_map)} keys + {len(kb_mac_map)} mac)")
    common_out, common_map = build_common_font()
    print(f"  {'common':14s} -> {os.path.relpath(common_out, ROOT)}  "
          f"({os.path.getsize(common_out):,} bytes, {len(common_map)} glyphs)")
    mouse_out, mouse_map = build_mouse_font()
    print(f"  {'mouse':14s} -> {os.path.relpath(mouse_out, ROOT)}  "
          f"({os.path.getsize(mouse_out):,} bytes, {len(mouse_map)} glyphs)")
    write_generated_ts(
        built,
        (spec.KB_FAMILY, kb_out, kb_map, kb_mac_map),
        (spec.COMMON_FAMILY, common_out, common_map),
        (spec.MOUSE_FAMILY, mouse_out, mouse_map),
    )
    print(f"wrote src/fonts.generated.ts ({len(built)} pad families + keyboard + common + mouse)")


if __name__ == "__main__":
    main()
