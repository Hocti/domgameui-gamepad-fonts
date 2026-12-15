import { describe, expect, it } from 'vitest';
import {
	SLOTS,
	GLYPH_CHAR,
	FONT_FAMILIES,
	PAD_FONT_FACE_CSS,
	glyphChar,
	fontFamily,
	COMMON_SLOTS,
	commonGlyphChar,
	DIRECTION_COMBOS,
	isDirectionCombo,
	directionGlyphChar,
	numpadDirection,
	stickPressGlyphChar,
	MOUSE_SLOTS,
	mouseGlyphChar,
	MOUSE_FONT_FAMILY,
	isDpadButton,
	KB_CODES,
	KB_MAC_GLYPH,
	kbGlyphChar,
} from '../src/index';

describe('gamepad_fonts', () => {
	it('exposes every slot as a single Private-Use character', () => {
		expect(SLOTS).toHaveLength(19);
		for (const slot of SLOTS) {
			const ch = glyphChar(slot);
			expect(ch).toHaveLength(1);
			expect(ch.codePointAt(0)!).toBeGreaterThanOrEqual(0xe000);
			expect(GLYPH_CHAR[slot]).toBe(ch);
		}
	});

	it('has no direction slots: the d-pad and sticks live on the common sheet', () => {
		for (const name of ['up', 'down', 'left', 'right', 'upleft', 'upright', 'downleft', 'downright']) {
			expect(SLOTS as string[]).not.toContain(name);
		}
		expect(isDpadButton('up')).toBe(true);
		expect(isDpadButton('a')).toBe(false);
	});

	it('has the four expected font families', () => {
		expect(Object.keys(FONT_FAMILIES).sort()).toEqual(['playstation', 'switch', 'xbox-360', 'xbox-one']);
		expect(fontFamily('xbox-one')).toBe('PadXboxOne');
		expect(fontFamily('xbox-360')).toBe('PadXbox360');
	});

	it('embeds four self-contained woff2 @font-face rules', () => {
		expect(PAD_FONT_FACE_CSS.match(/@font-face/g)).toHaveLength(4);
		expect(PAD_FONT_FACE_CSS).toContain('data:font/woff2;base64,');
	});
});

describe('common direction sheet', () => {
	it('covers 3 sources x (neutral + 8 directions + 4 double-taps + 3 axes), plus L3/R3', () => {
		expect(COMMON_SLOTS).toHaveLength(3 * (1 + 8 + 4 + 3) + 2);
		const chars = COMMON_SLOTS.map(commonGlyphChar);
		expect(new Set(chars).size).toBe(COMMON_SLOTS.length);
		for (const ch of chars) expect(ch).toHaveLength(1);
	});

	it('has a combined glyph per source per axis — one token, not two arrows', () => {
		for (const source of ['dpad', 'lstick', 'rstick'] as const) {
			for (const combo of DIRECTION_COMBOS) {
				expect(directionGlyphChar(source, combo)).toBe(commonGlyphChar(`${source}_${combo}`));
			}
		}
		expect(isDirectionCombo('lr')).toBe(true);
		expect(isDirectionCombo('up')).toBe(false);
	});

	it('keeps the codepoints the existing glyphs already had', () => {
		// They are assigned by position, so a slot inserted rather than appended would repoint
		// every character baked into fonts.generated.ts — and every glyph already on screen.
		const cp = (slot: Parameters<typeof commonGlyphChar>[0]) => commonGlyphChar(slot).codePointAt(0);
		expect(cp('dpad')).toBe(0xe200);
		expect(cp('lstick_press')).toBe(0xe227);
		expect(cp('rstick_press')).toBe(0xe228);
		expect(cp('dpad_lr')).toBe(0xe229); // the first of the appended nine
		expect(cp('rstick_all')).toBe(0xe231); // the last
	});

	it('maps numpad notation onto the direction glyphs', () => {
		expect(numpadDirection(5)).toBeNull();
		expect(numpadDirection(8)).toBe('up');
		expect(numpadDirection(1)).toBe('downleft');
		expect(directionGlyphChar('dpad', numpadDirection(5))).toBe(commonGlyphChar('dpad'));
		expect(directionGlyphChar('rstick', 'upleft')).toBe(commonGlyphChar('rstick_upleft'));
	});

	it('only has a double-tap variant for the four cardinals', () => {
		expect(directionGlyphChar('lstick', 'left', true)).toBe(commonGlyphChar('lstick_left2'));
		//a diagonal has no `2` glyph, so it falls back to the plain one
		expect(directionGlyphChar('lstick', 'upright', true)).toBe(commonGlyphChar('lstick_upright'));
	});

	it('has a press glyph per stick', () => {
		expect(stickPressGlyphChar('lstick')).toBe(commonGlyphChar('lstick_press'));
		expect(stickPressGlyphChar('rstick')).toBe(commonGlyphChar('rstick_press'));
	});
});

describe('keyboard sheet', () => {
	it('draws control / option / command as their own caps on an Apple machine only', () => {
		const modifiers = ['ControlLeft', 'ControlRight', 'AltLeft', 'AltRight', 'MetaLeft', 'MetaRight'];
		expect(Object.keys(KB_MAC_GLYPH).sort()).toEqual([...modifiers].sort());
		for (const code of KB_CODES) {
			const same = kbGlyphChar(code, true) === kbGlyphChar(code, false);
			expect(same, code).toBe(!modifiers.includes(code));
		}
	});

	it('keeps the codepoints the existing keys already had', () => {
		const cp = (code: string, apple: boolean) => kbGlyphChar(code, apple)!.codePointAt(0);
		expect(cp('Escape', false)).toBe(0xe100);
		expect(cp('NumpadEnter', false)).toBe(0xe167);
		expect(cp('ControlLeft', true)).toBe(0xe168);
	});
});

describe('mouse sheet', () => {
	it('covers left/right/middle click, the two side buttons, and the four wheel directions', () => {
		expect(MOUSE_SLOTS.sort()).toEqual(
			['left', 'right', 'middle', 'prev', 'next', 'wheelUp', 'wheelDown', 'wheelLeft', 'wheelRight'].sort()
		);
		const chars = MOUSE_SLOTS.map(mouseGlyphChar);
		expect(new Set(chars).size).toBe(MOUSE_SLOTS.length);
		for (const ch of chars) {
			expect(ch).toHaveLength(1);
			expect(ch.codePointAt(0)!).toBeGreaterThanOrEqual(0xe000);
		}
	});

	it('has its own font family', () => {
		expect(MOUSE_FONT_FAMILY).toBe('PadMouse');
	});
});
