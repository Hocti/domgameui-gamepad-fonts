import {
	FONT_FAMILIES,
	PAD_FONT_FACE_CSS,
	PAD_GLYPH,
	UNITS_PER_EM,
	KEYBOARD_FONT_FAMILY,
	KEYBOARD_FONT_FACE_CSS,
	KB_GLYPH,
	KB_MAC_GLYPH,
	COMMON_FONT_FAMILY,
	COMMON_FONT_FACE_CSS,
	COMMON_GLYPH,
	MOUSE_FONT_FAMILY,
	MOUSE_FONT_FACE_CSS,
	MOUSE_GLYPH,
	type FontId,
} from './fonts.generated';

export {
	FONT_FAMILIES,
	PAD_FONT_FACE_CSS,
	UNITS_PER_EM,
	KEYBOARD_FONT_FAMILY,
	KB_GLYPH,
	KB_MAC_GLYPH,
	COMMON_FONT_FAMILY,
	COMMON_GLYPH,
	MOUSE_FONT_FAMILY,
	MOUSE_GLYPH,
};
export type { FontId };

/** Every keyboard key the font covers, addressed by `KeyboardEvent.code`. */
export const KB_CODES = Object.keys(KB_GLYPH);

/** Whether this machine's keyboard has control / option / command keys (a Mac, or an iPad's keyboard). */
export function isAppleKeyboard(): boolean {
	return /^(Mac|iP)/.test(navigator.platform);
}

/**
 * The Private-Use character rendering `code`'s key cap, or undefined if unmapped. On an Apple
 * machine Ctrl / Alt / Win are drawn as control / option / command; pass `apple` to choose.
 */
export function kbGlyphChar(code: string, apple: boolean = isAppleKeyboard()): string | undefined {
	return (apple ? KB_MAC_GLYPH[code] : undefined) ?? KB_GLYPH[code];
}

/**
 * The common sheet: direction art that looks the same whatever the controller —
 * the d-pad and both analog sticks, each neutral / 8-way / cardinal double-tap,
 * plus the L3 & R3 stick presses. One family, so no vendor lookup is involved.
 */
export type CommonSlot = keyof typeof COMMON_GLYPH;

export const COMMON_SLOTS = Object.keys(COMMON_GLYPH) as CommonSlot[];

export function commonGlyphChar(slot: CommonSlot): string {
	return COMMON_GLYPH[slot];
}

/** Which of the three direction inputs a common glyph describes. */
export type DirectionSource = 'dpad' | 'lstick' | 'rstick';

export type Direction8 =
	| 'up'
	| 'upright'
	| 'right'
	| 'downright'
	| 'down'
	| 'downleft'
	| 'left'
	| 'upleft';

/**
 * The four d-pad buttons of a standard gamepad. They have no vendor art: a direction looks the
 * same on every controller, so they are drawn from the common sheet (`directionGlyphChar('dpad', …)`).
 */
export type DpadButton = Extract<Direction8, 'up' | 'down' | 'left' | 'right'>;

export function isDpadButton(name: string): name is DpadButton {
	return name === 'up' || name === 'down' || name === 'left' || name === 'right';
}

/**
 * A set of directions treated as one glyph: "moves left/right", "moves on both axes".
 * A different statement from a single direction — a volume row is adjusted with `lr`, it is
 * not "press left" — and it has to read as one token in a hint, not two arrows side by side.
 */
export type DirectionCombo = 'lr' | 'ud' | 'all';

export const DIRECTION_COMBOS: DirectionCombo[] = ['lr', 'ud', 'all'];

export function isDirectionCombo(word: string): word is DirectionCombo {
	return (DIRECTION_COMBOS as string[]).includes(word);
}

/** Numpad notation (1-9, as `DirectionWrap.numpad` uses) -> direction, 5 being centred. */
const NUMPAD_DIRECTION: Record<number, Direction8 | null> = {
	1: 'downleft',
	2: 'down',
	3: 'downright',
	4: 'left',
	5: null,
	6: 'right',
	7: 'upleft',
	8: 'up',
	9: 'upright',
};

export function numpadDirection(numpad: number): Direction8 | null {
	return NUMPAD_DIRECTION[numpad] ?? null;
}

/**
 * The common-sheet character for a direction, e.g. `directionGlyphChar('lstick', 'up')`.
 * `double` draws the double-tap `>>` marker and only exists for the four cardinals,
 * so a diagonal — or a {@link DirectionCombo}, which is never a single press — silently
 * falls back to its plain glyph.
 */
export function directionGlyphChar(
	source: DirectionSource,
	direction: Direction8 | DirectionCombo | null,
	double = false
): string {
	if (!direction) return COMMON_GLYPH[source];
	const isCardinal = direction === 'up' || direction === 'down' || direction === 'left' || direction === 'right';
	const slot = `${source}_${direction}${double && isCardinal ? '2' : ''}` as CommonSlot;
	return COMMON_GLYPH[slot];
}

/** The L3 / R3 stick-press character. */
export function stickPressGlyphChar(source: 'lstick' | 'rstick'): string {
	return COMMON_GLYPH[`${source}_press`];
}

/**
 * Mouse buttons & scroll wheel: left/right/middle click, the two side thumb
 * buttons (`prev`/`next`, matching `MouseMaster`'s `MOUSE_BUTTON_NAME`), and
 * the four wheel-scroll directions (vertical + horizontal tilt).
 */
export type MouseSlot = keyof typeof MOUSE_GLYPH;

export const MOUSE_SLOTS = Object.keys(MOUSE_GLYPH) as MouseSlot[];

export function mouseGlyphChar(slot: MouseSlot): string {
	return MOUSE_GLYPH[slot];
}

/** Neutral controller-button slot names (shared across every font). */
export type PadSlot = keyof typeof PAD_GLYPH;

/** Slot names in a stable, display-friendly order. */
export const SLOTS = Object.keys(PAD_GLYPH) as PadSlot[];

/** slot -> the single Private-Use character that every font maps that slot to. */
export const GLYPH_CHAR: Record<PadSlot, string> = PAD_GLYPH;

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
 * Inject every `@font-face` rule — pad, keyboard and common (self-contained
 * base64 woff2) — once. Safe to call repeatedly; pass a ShadowRoot to install
 * inside a shadow DOM.
 */
export function installPadFonts(root: Document | ShadowRoot = document): void {
	// duck-typed, not `instanceof Document`: under a test DOM (happy-dom) or an iframe the
	// document belongs to another realm, so instanceof is false and `ownerDocument` is null.
	const isDoc = typeof (root as Document).createElement === 'function';
	const doc = isDoc ? (root as Document) : (root as ShadowRoot).ownerDocument;
	if (root.querySelector(`#${STYLE_ID}`)) return;
	const style = doc.createElement('style');
	style.id = STYLE_ID;
	style.textContent =
		PAD_FONT_FACE_CSS + KEYBOARD_FONT_FACE_CSS + COMMON_FONT_FACE_CSS + MOUSE_FONT_FACE_CSS;
	const parent = isDoc ? (root as Document).head : root;
	parent.appendChild(style);
}

/** Convenience: an inline-styled `<span>` string rendering `slot` in `font`. */
export function padGlyphHTML(slot: PadSlot, font: FontId): string {
	return `<span class="pad-glyph" style="font-family:'${FONT_FAMILIES[font]}'">${glyphChar(slot)}</span>`;
}
