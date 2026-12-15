import {
	installPadFonts,
	SLOTS,
	FONT_FAMILIES,
	glyphChar,
	KEYBOARD_FONT_FAMILY,
	kbGlyphChar,
	COMMON_FONT_FAMILY,
	COMMON_SLOTS,
	commonGlyphChar,
	MOUSE_FONT_FAMILY,
	MOUSE_SLOTS,
	mouseGlyphChar,
	type FontId,
} from '../src/index';

installPadFonts();

const app = document.getElementById('app')!;
const sizeInput = document.getElementById('size') as HTMLInputElement;

// Physical keyboard rows (KeyboardEvent.code). Rendering each row as one string in the
// keyboard font makes the variable advance widths do the layout.
const KB_ROWS: string[][] = [
	['Escape', 'F1', 'F2', 'F3', 'F4', 'F5', 'F6', 'F7', 'F8', 'F9', 'F10', 'F11', 'F12', 'PrintScreen', 'ScrollLock', 'Pause'],
	['Backquote', 'Digit1', 'Digit2', 'Digit3', 'Digit4', 'Digit5', 'Digit6', 'Digit7', 'Digit8', 'Digit9', 'Digit0', 'Minus', 'Equal', 'Backspace'],
	['Tab', 'KeyQ', 'KeyW', 'KeyE', 'KeyR', 'KeyT', 'KeyY', 'KeyU', 'KeyI', 'KeyO', 'KeyP', 'BracketLeft', 'BracketRight', 'Backslash'],
	['CapsLock', 'KeyA', 'KeyS', 'KeyD', 'KeyF', 'KeyG', 'KeyH', 'KeyJ', 'KeyK', 'KeyL', 'Semicolon', 'Quote', 'Enter'],
	['ShiftLeft', 'KeyZ', 'KeyX', 'KeyC', 'KeyV', 'KeyB', 'KeyN', 'KeyM', 'Comma', 'Period', 'Slash', 'ShiftRight'],
	['ControlLeft', 'MetaLeft', 'AltLeft', 'Space', 'AltRight', 'MetaRight', 'ContextMenu', 'ControlRight'],
	['Insert', 'Delete', 'Home', 'End', 'PageUp', 'PageDown', 'ArrowLeft', 'ArrowUp', 'ArrowDown', 'ArrowRight'],
	['NumLock', 'NumpadDivide', 'NumpadMultiply', 'NumpadSubtract', 'NumpadAdd', 'NumpadEnter', 'Numpad0', 'NumpadDecimal', 'Numpad1', 'Numpad2', 'Numpad3', 'Numpad4', 'Numpad5', 'Numpad6', 'Numpad7', 'Numpad8', 'Numpad9'],
];

const padSheets = (Object.keys(FONT_FAMILIES) as FontId[])
	.map((id) => {
		const fam = FONT_FAMILIES[id];
		const cells = SLOTS.map(
			(slot) =>
				`<div class="cell">
					<span class="pad-glyph" style="font-family:'${fam}'">${glyphChar(slot)}</span>
					<small>${slot}</small>
				</div>`
		).join('');
		return `<section class="sheet"><h2>${id} · ${fam}</h2><div class="grid">${cells}</div></section>`;
	})
	.join('');

const MAC_ROW = ['ControlLeft', 'AltLeft', 'MetaLeft', 'Space', 'MetaRight', 'AltRight', 'ControlRight'];

const kbRow = (row: string[], apple: boolean) => {
	const glyphs = row
		.map((code) => kbGlyphChar(code, apple) ?? '')
		.join(' '); // hair space between caps
	return `<div class="kb-row"><span class="pad-glyph" style="font-family:'${KEYBOARD_FONT_FAMILY}'">${glyphs}</span></div>`;
};
const kbRows = KB_ROWS.map((row) => kbRow(row, false)).join('') + kbRow(MAC_ROW, true);

const kbSheet = `<section class="sheet"><h2>keyboard · ${KEYBOARD_FONT_FAMILY} · variable-width caps</h2><div class="kb">${kbRows}</div></section>`;

const commonCells = COMMON_SLOTS.map(
	(slot) =>
		`<div class="cell wide">
			<span class="pad-glyph" style="font-family:'${COMMON_FONT_FAMILY}'">${commonGlyphChar(slot)}</span>
			<small>${slot}</small>
		</div>`
).join('');
const commonSheet = `<section class="sheet"><h2>common · ${COMMON_FONT_FAMILY} · d-pad &amp; analog directions</h2><div class="grid">${commonCells}</div></section>`;

const mouseCells = MOUSE_SLOTS.map(
	(slot) =>
		`<div class="cell">
			<span class="pad-glyph" style="font-family:'${MOUSE_FONT_FAMILY}'">${mouseGlyphChar(slot)}</span>
			<small>${slot}</small>
		</div>`
).join('');
const mouseSheet = `<section class="sheet"><h2>mouse · ${MOUSE_FONT_FAMILY} · buttons &amp; wheel</h2><div class="grid">${mouseCells}</div></section>`;

app.innerHTML = commonSheet + mouseSheet + kbSheet + padSheets;

function applySize() {
	document.documentElement.style.setProperty('--glyph-size', `${sizeInput.value}px`);
	document.querySelectorAll<HTMLElement>('.pad-glyph').forEach((el) => {
		el.style.fontSize = `${sizeInput.value}px`;
	});
}
sizeInput.addEventListener('input', applySize);
applySize();
