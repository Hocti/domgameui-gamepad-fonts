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

19 slots (`glyphChar(slot)`). There are no direction slots: the d-pad and the sticks are on the
common sheet below, and the four d-pad buttons are `DpadButton` (`isDpadButton(name)`).

```
a b x y
lb rb lt rt
back start ls rs
guide
touch share l4 r4 l5 r5
```

## Common directions — `PadCommon`

50 slots (`commonGlyphChar(slot)`) — the d-pad and both analog sticks, each
neutral / 8-way / cardinal double-tap / combined-axis, plus the two stick
presses. Prefer `directionGlyphChar(source, direction, double)` /
`stickPressGlyphChar(source)` over indexing the raw names.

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
dpad_lr dpad_ud dpad_all
lstick_lr lstick_ud lstick_all
rstick_lr rstick_ud rstick_all
```

The `_lr` / `_ud` / `_all` trio says "this input moves along these axes" — what a
hint means by "left/right adjusts the volume" or "this moves the cursor". It is a
different statement from a single direction, and it has to read as **one** token
rather than two arrows side by side. On the d-pad several arms light at once; on a
stick the head stays at rest and arrows sit around it.

They are last in the list because codepoints are assigned by position: a new slot
inserted anywhere above would shift every glyph after it.

## Keyboard — `KeyboardKeys`

104 keys (`kbGlyphChar(code)`), addressed by `KeyboardEvent.code`. Caps are sized to be read
inline, not to real keyboard proportions, so the advance width varies:

- named keys (Space, Enter, Shift, Ctrl…) are as wide as their label plus padding;
- `NumpadAdd` / `NumpadEnter` are twice as tall as they are wide, inside the same line height;
- the right-hand Shift / Ctrl / Alt / Win say `Right`, and the keypad keys say `num`.

On an Apple machine `kbGlyphChar` returns six other caps (`KB_MAC_GLYPH`) for Control / Alt / Meta:
⌃ control, ⌥ option, ⌘ command. Pass its second argument to choose; their SVGs are
`svg/keyboard/<code>.mac.svg`.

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
