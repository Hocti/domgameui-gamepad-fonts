import {
	installPadFonts,
	SLOTS,
	FONT_FAMILIES,
	glyphChar,
	KEYBOARD_FONT_FAMILY,
	kbGlyphChar,
	type FontId,
} from '../src/index';

installPadFonts();

const app = document.getElementById('app')!;
const sizeInput = document.getElementById('size') as HTMLInputElement;

// Physical keyboard rows (KeyboardEvent.code). Rendering each row as one string in the
// keyboard font makes the variable advance widths do the layout — Enter / Space / Shift /
// Backspace visibly longer.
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

const kbRows = KB_ROWS.map((row) => {
	const glyphs = row
		.map((code) => kbGlyphChar(code) ?? '')
		.join(' '); // hair space between caps
	return `<div class="kb-row"><span class="pad-glyph" style="font-family:'${KEYBOARD_FONT_FAMILY}'">${glyphs}</span></div>`;
}).join('');

const kbSheet = `<section class="sheet"><h2>keyboard · ${KEYBOARD_FONT_FAMILY} · variable-width caps</h2><div class="kb">${kbRows}</div></section>`;

app.innerHTML = kbSheet + padSheets;

function applySize() {
	document.documentElement.style.setProperty('--glyph-size', `${sizeInput.value}px`);
	document.querySelectorAll<HTMLElement>('.pad-glyph').forEach((el) => {
		el.style.fontSize = `${sizeInput.value}px`;
	});
}
sizeInput.addEventListener('input', applySize);
applySize();
