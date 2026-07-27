import glyphmap from '../glyphmap.json';
import {
	FONT_FAMILIES,
	PAD_FONT_FACE_CSS,
	UNITS_PER_EM,
	KEYBOARD_FONT_FAMILY,
	KEYBOARD_FONT_FACE_CSS,
	KB_GLYPH,
	type FontId,
} from './fonts.generated';

export { FONT_FAMILIES, PAD_FONT_FACE_CSS, UNITS_PER_EM, KEYBOARD_FONT_FAMILY, KB_GLYPH };
export type { FontId };

/** Every keyboard key the font covers, addressed by `KeyboardEvent.code`. */
export const KB_CODES = Object.keys(KB_GLYPH);

/** The Private-Use character rendering `code`'s key cap, or undefined if unmapped. */
export function kbGlyphChar(code: string): string | undefined {
	return KB_GLYPH[code];
}

/** Neutral controller-button slot names (shared across every font). */
export type PadSlot = keyof typeof glyphmap.slots;

/** Slot names in a stable, display-friendly order. */
export const SLOTS = Object.keys(glyphmap.slots) as PadSlot[];

/** slot -> the single Private-Use character that every font maps that slot to. */
export const GLYPH_CHAR = Object.fromEntries(
	Object.entries(glyphmap.slots).map(([slot, cp]) => [slot, String.fromCodePoint(parseInt(cp, 16))])
) as Record<PadSlot, string>;

/** The character (same in all four fonts) for a slot. */
export function glyphChar(slot: PadSlot): string {
	return GLYPH_CHAR[slot];
}

/** CSS font-family value for a font id, e.g. `fontFamily('xbox-360')`. */
export function fontFamily(id: FontId): string {
	return FONT_FAMILIES[id];
}

const STYLE_ID = 'gamepad-fonts-face';

/**
 * Inject the four `@font-face` rules (self-contained base64 woff2) once.
 * Safe to call repeatedly; pass a ShadowRoot to install inside a shadow DOM.
 */
export function installPadFonts(root: Document | ShadowRoot = document): void {
	// duck-typed, not `instanceof Document`: under a test DOM (happy-dom) or an iframe the
	// document belongs to another realm, so instanceof is false and `ownerDocument` is null.
	const isDoc = typeof (root as Document).createElement === 'function';
	const doc = isDoc ? (root as Document) : (root as ShadowRoot).ownerDocument;
	if (root.querySelector(`#${STYLE_ID}`)) return;
	const style = doc.createElement('style');
	style.id = STYLE_ID;
	style.textContent = PAD_FONT_FACE_CSS + KEYBOARD_FONT_FACE_CSS;
	const parent = isDoc ? (root as Document).head : root;
	parent.appendChild(style);
}

/** Convenience: an inline-styled `<span>` string rendering `slot` in `font`. */
export function padGlyphHTML(slot: PadSlot, font: FontId): string {
	return `<span class="pad-glyph" style="font-family:'${FONT_FAMILIES[font]}'">${glyphChar(slot)}</span>`;
}
