# gamepad_fonts

Colour webfonts of controller button glyphs (Xbox / PlayStation / Switch), built
from dead-simple SVGs. Solves the "hardcoded `left Stick` / `🔼`" problem in
[`gamepad_standardizer`](../gamepad_standardizer): a button is just a **character**
in the right font.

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

## Usage

```ts
import { installPadFonts, glyphChar, fontFamily } from 'gamepad_fonts';

installPadFonts(); // inject the four @font-face rules (base64, self-contained)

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
