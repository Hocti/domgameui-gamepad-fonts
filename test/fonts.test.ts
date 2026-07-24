import { describe, expect, it } from 'vitest';
import { SLOTS, GLYPH_CHAR, FONT_FAMILIES, PAD_FONT_FACE_CSS, glyphChar, fontFamily } from '../src/index';

describe('gamepad_fonts', () => {
	it('exposes every slot as a single Private-Use character', () => {
		expect(SLOTS.length).toBeGreaterThanOrEqual(26);
		for (const slot of SLOTS) {
			const ch = glyphChar(slot);
			expect(ch).toHaveLength(1);
			expect(ch.codePointAt(0)!).toBeGreaterThanOrEqual(0xe000);
			expect(GLYPH_CHAR[slot]).toBe(ch);
		}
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
