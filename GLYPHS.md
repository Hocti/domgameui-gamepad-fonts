# Glyph reference

Every key/button name across every `gamepad_fonts` family, in one place. This
is a reference doc, not source — the authoritative list always lives in
[`scripts/spec.py`](scripts/spec.py) (+ [`glyphmap.json`](glyphmap.json) for
the neutral pad slots). Regenerate this file's tables by hand if those change.

7 families total: 4 neutral-pad vendor skins sharing one slot list, plus 3
independent families (common directions, keyboard, mouse).

## Pad slots — `xbox-one` / `xbox-360` / `playstation` / `switch`

One shared slot list (`glyphmap.json`); each font id below paints its own art
for the same codepoints. `fontFamily(id)` gives the CSS family name.

| font id       | CSS family        |
| ------------- | ------------------ |
| `xbox-one`    | `PadXboxOne` (default) |
| `xbox-360`    | `PadXbox360` |
| `playstation` | `PadPlayStation` |
| `switch`      | `PadSwitch` |

27 slots (`glyphChar(slot)`):

```
a b x y
lb rb lt rt
back start ls rs
up down left right
guide
upleft upright downleft downright
touch share l4 r4 l5 r5
```

## Common directions — `PadCommon`

41 slots (`commonGlyphChar(slot)`) — the d-pad and both analog sticks, each
neutral / 8-way / cardinal double-tap, plus the two stick presses. Prefer
`directionGlyphChar(source, direction, double)` / `stickPressGlyphChar(source)`
over indexing the raw names.

```
dpad
dpad_up dpad_upright dpad_right dpad_downright dpad_down dpad_downleft dpad_left dpad_upleft
dpad_up2 dpad_down2 dpad_left2 dpad_right2
lstick
lstick_up lstick_upright lstick_right lstick_downright lstick_down lstick_downleft lstick_left lstick_upleft
lstick_up2 lstick_down2 lstick_left2 lstick_right2
rstick
rstick_up rstick_upright rstick_right rstick_downright rstick_down rstick_downleft rstick_left rstick_upleft
rstick_up2 rstick_down2 rstick_left2 rstick_right2
lstick_press rstick_press
```

## Keyboard — `KeyboardKeys`

104 keys (`kbGlyphChar(code)`), addressed by `KeyboardEvent.code`. Variable
advance width per key (Space/Enter/Shift/Backspace are wider glyphs).

```
Escape F1 F2 F3 F4 F5 F6 F7 F8 F9 F10 F11 F12 PrintScreen ScrollLock Pause
Backquote Digit1 Digit2 Digit3 Digit4 Digit5 Digit6 Digit7 Digit8 Digit9 Digit0 Minus Equal Backspace
Tab KeyQ KeyW KeyE KeyR KeyT KeyY KeyU KeyI KeyO KeyP BracketLeft BracketRight Backslash
CapsLock KeyA KeyS KeyD KeyF KeyG KeyH KeyJ KeyK KeyL Semicolon Quote Enter
ShiftLeft KeyZ KeyX KeyC KeyV KeyB KeyN KeyM Comma Period Slash ShiftRight
ControlLeft MetaLeft AltLeft Space AltRight MetaRight ContextMenu ControlRight
Insert Delete Home End PageUp PageDown ArrowUp ArrowLeft ArrowDown ArrowRight
NumLock NumpadDivide NumpadMultiply NumpadSubtract Numpad7 Numpad8 Numpad9 NumpadAdd
Numpad4 Numpad5 Numpad6 Numpad1 Numpad2 Numpad3 Numpad0 NumpadDecimal NumpadEnter
```

## Mouse — `PadMouse`

9 slots (`mouseGlyphChar(slot)`): 5 buttons drawn as a mouse silhouette with
the pressed region lit, plus 4 wheel-scroll directions (a wheel pill + arrow).
Button names match `MOUSE_BUTTON_NAME` in `controlwrap`'s `MouseMaster.ts`
(`prev`/`next` are the side thumb buttons: back / forward).

```
left right middle prev next
wheelUp wheelDown wheelLeft wheelRight
```
