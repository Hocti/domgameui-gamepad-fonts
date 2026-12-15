# gamepad_fonts

Colour webfonts of controller button glyphs (Xbox / PlayStation / Switch), built
from dead-simple SVGs. Solves the "hardcoded `left Stick` / `🔼`" problem in
[`gamepad_standardizer`](https://github.com/Hocti/domgameui-gamepad-standardizer): a button is just a **character**
in the right font.

See [`GLYPHS.md`](GLYPHS.md) for the full list of key/button names across every
family (pad, common directions, keyboard, mouse).

## Why COLR/CPAL (not SVG-in-OpenType)

Multi-colour glyphs can be done two ways. **OpenType-SVG** embeds real SVG but
**Chromium does not render it** — and the shells here (Electron / Steam / web) are
all Chromium. So these fonts use **COLR/CPAL**: each glyph is layered shapes
(background chip + letter/symbol) painted from a colour palette. Chromium,
Firefox and Safari all render it.

## The idea: one codepoint, swap the family

Every font maps the **same** Private-Use codepoint to its own artwork. Slot `b`
is `U+E001` in all four fonts:

| font | `U+E001` renders as |
| --- | --- |
| `PadXboxOne` | grey chip, **red "B"** (Xbox One default) |
| `PadXbox360` | **red chip**, white "B" (Xbox 360 style) |
| `PadPlayStation` | red **○** |
| `PadSwitch` | "A" (Nintendo's A/B are physically swapped) |

So picking a system = picking a `font-family`; picking the Xbox look = picking
`PadXboxOne` vs `PadXbox360`.

### Slots

`a b x y · lb rb lt rt · back start ls rs · up down left right · guide` plus
back-up slots: 4 diagonals `upleft upright downleft downright`, PlayStation
`touch`, and generic `l4 r4 l5 r5`.

## The common sheet — directions

A direction looks the same whatever the controller, so the d-pad and the two
analog sticks get **one** family (`PadCommon`) instead of one per system:

| | |
| --- | --- |
| `dpad` `lstick` `rstick` | centred / neutral |
| `dpad_up` … `dpad_upleft` | the 8 directions (a diagonal lights both arms) |
| `dpad_up2` `dpad_down2` `dpad_left2` `dpad_right2` | double-tap (dash), marked with `>>` |
| `lstick_press` `rstick_press` | L3 / R3 |

3 × (1 + 8 + 4) + 2 = **41 glyphs**. The d-pad is a rounded grey cross with only
the pressed arm turned white; a stick is drawn at an angle — a small head, with
its `L`/`R` on it, sliding over the big ellipse that is its travel range. The
double-tap glyphs are **wider than they are tall** (1.4 em advance) to fit the
chevrons, so don't assume a square box when laying them out.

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
el.textContent = glyphChar('b'); // red chip with white "B"
```

## Building the fonts

Fonts are generated from SVG by a Python script (needs `fonttools`, no runtime
dependency — only `.woff2` bytes ship, embedded in `src/fonts.generated.ts`).

```bash
pnpm gen:svg      # spec.py + artlib.py -> svg/<font>/<slot>.svg  (editable source)
pnpm build:fonts  # svg/** -> dist-fonts/*.woff2 + src/fonts.generated.ts
pnpm fonts        # both, in order
```

Tweak colours/art in `scripts/spec.py`, or hand-edit an individual
`svg/<font>/<slot>.svg`, then re-run `pnpm build:fonts`.
