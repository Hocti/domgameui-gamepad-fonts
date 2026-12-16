# gamepad_fonts

[![npm version](https://img.shields.io/npm/v/gamepad_fonts.svg?logo=npm)](https://www.npmjs.com/package/gamepad_fonts)

Colour webfonts of controller button glyphs (Xbox / PlayStation / Switch), built
from dead-simple SVGs. Solves the "hardcoded `left Stick` / `🔼`" problem in
[`gamepad_standardizer`](https://github.com/Hocti/gamepad_standardizer): a button is just a **character**
in the right font.

See [`GLYPHS.md`](GLYPHS.md) for the full list of key/button names across every
family (pad, common directions, keyboard, mouse).

## Why COLR/CPAL (not SVG-in-OpenType)

Multi-colour glyphs can be done two ways. **OpenType-SVG** embeds real SVG but
**Chromium does not render it** — and the shells here (Electron / Steam / web) are
all Chromium. So these fonts use **COLR/CPAL**: each glyph is layered shapes
(raised button + letter/symbol) painted from a colour palette. Chromium,
Firefox and Safari all render it.

## The idea: one codepoint, swap the family

Every font maps the **same** Private-Use codepoint to its own artwork. Slot `b`
is `U+E001` in all four fonts:

| font | `U+E001` renders as |
| --- | --- |
| `PadXboxOne` | dark button, **red "B"** (Xbox One default) |
| `PadXbox360` | **red button**, white "B" (Xbox 360 style) |
| `PadPlayStation` | red **○** |
| `PadSwitch` | "A" (Nintendo's A/B are physically swapped) |

So picking a system = picking a `font-family`; picking the Xbox look = picking
`PadXboxOne` vs `PadXbox360`.

### Slots

`a b x y · lb rb lt rt · back start ls rs · guide`, plus `touch share` and the
generic back paddles `l4 r4 l5 r5`. Directions are not here — the d-pad and the sticks live
on the common sheet below, the same on every controller.

Shapes tell the shoulder inputs apart: `lb`/`rb` are a wide, low bumper, `lt`/`rt` a tall
trigger. `ls`/`rs` are the stick *pressed* (L3 / R3). Every raised part — button, bumper,
trigger, key cap — is a light bevel over a mid-grey wall, so it has a visible height.

## Art

Every glyph is drawn by `scripts/glyph_art.py` from the primitives in `scripts/artlib.py`.
Letters are outlines of **Liberation Sans Bold** (SIL OFL, vendored in `scripts/fonts/`,
metric-compatible with Arial), baked into the SVG paths at build time — nothing depends on a
font being installed where the glyph is shown. To change the face, point `LABEL_FONT` in
`artlib.py` at another TTF.

## The common sheet — directions

A direction looks the same whatever the controller, so the d-pad and the two
analog sticks get **one** family (`PadCommon`) instead of one per system:

| | |
| --- | --- |
| `dpad` `lstick` `rstick` | centred / neutral |
| `dpad_up` … `dpad_upleft` | the 8 directions (a diagonal lights both arms) |
| `dpad_up2` `dpad_down2` `dpad_left2` `dpad_right2` | double-tap (dash), marked with `>>` |
| `lstick_press` `rstick_press` | L3 / R3 |

The d-pad is one solid cross with the pressed arm lit white (a diagonal lights both arms). A stick
is a cap on a stem inside its round gate, tilted toward the direction; the pressed `lstick_press` /
`rstick_press` sink the cap and light the gate. The double-tap glyphs are **wider than they are tall**
(1.4 em advance) to fit the chevrons, so don't assume a square box when laying them out.

```ts
import { directionGlyphChar, numpadDirection, COMMON_FONT_FAMILY } from 'gamepad_fonts';

el.style.fontFamily = COMMON_FONT_FAMILY;
el.textContent = directionGlyphChar('lstick', numpadDirection(input.numpad));
```

## Mouse buttons & wheel

A 9-glyph family for pointer input: `left right middle prev next` (matching
`MouseMaster`'s `MOUSE_BUTTON_NAME`, `prev`/`next` being the two side thumb
buttons) plus `wheelUp wheelDown wheelLeft wheelRight` for scroll direction
(the horizontal pair is the tilt-wheel / shift-scroll gesture). Click glyphs
draw a mouse silhouette with the pressed region lit white; wheel glyphs draw
a scroll-wheel pill with a directional chevron.

```ts
import { installPadFonts, MOUSE_FONT_FAMILY, mouseGlyphChar } from 'gamepad_fonts';

installPadFonts();
el.style.fontFamily = MOUSE_FONT_FAMILY;
el.textContent = mouseGlyphChar('wheelUp');
```

## Usage

```ts
import { installPadFonts, glyphChar, fontFamily } from 'gamepad_fonts';

installPadFonts(); // inject every @font-face rule (base64, self-contained)

el.style.fontFamily = fontFamily('xbox-360');
el.textContent = glyphChar('b'); // red button with white "B"
```

## Building the fonts

Fonts are generated from SVG by a Python script (needs `fonttools`, no runtime
dependency — only `.woff2` bytes ship, embedded in `src/fonts.generated.ts`).

```bash
pnpm gen:svg      # spec.py + glyph_art.py -> svg/<font>/<slot>.svg
pnpm build:fonts  # svg/** -> dist-fonts/*.woff2 + src/fonts.generated.ts
pnpm fonts        # both, in order
```

Tweak colours in `scripts/spec.py` and shapes in `scripts/glyph_art.py`, then `pnpm fonts`. `svg/` is regenerated wholesale, so edit the scripts, not the SVGs.
