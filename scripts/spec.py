"""Design data: which art + colours each font uses for each slot.

Art and accent colour are shared between the two Xbox fonts; only the *style*
(how accent maps onto face vs. glyph) differs:

  * xbox-360 : coloured face, white glyph   (B = red button, white "B")
  * xbox-one : dark face, coloured glyph    (B = dark button, red "B")  <- default

Directions are not a pad slot: the d-pad and the sticks live on the common sheet.
"""

# one palette for every family: a dark face, a light bevel, a mid-grey wall under it
FACE = "#2B303B"
FACE_DEEP = "#1D2028"
RIM = "#D5D9E0"
WALL = "#7B8393"
WHITE = "#F4F5F7"
INK = "#262A33"
IDLE = "#656D7D"
MARK = "#A7AEBB"
CAP = "#F2F4F7"
CAP_DISH = "#CDD1D9"

XB_GREEN = "#7CB828"
XB_RED = "#E04A3F"
XB_BLUE = "#4E93D6"
XB_YELLOW = "#F0C020"
CHIP_360 = "#4A4E57"

PS_BLUE = "#5B9BD5"
PS_RED = "#E0685E"
PS_MAGENTA = "#C77BD6"
PS_GREEN = "#57B96F"

FACES = {"a", "b", "x", "y"}

# order also drives the demo / glyph sheet
SLOTS = [
    "a", "b", "x", "y",
    "lb", "rb", "lt", "rt",
    "back", "start", "ls", "rs",
    "guide",
    "touch", "share", "l4", "r4", "l5", "r5",
]

_COMMON = {
    "ls": ("stick", "L"), "rs": ("stick", "R"),
    "touch": ("icon", "touch"), "share": ("icon", "share"),
    "l4": ("text", "L4"), "r4": ("text", "R4"),
    "l5": ("text", "L5"), "r5": ("text", "R5"),
}

XBOX_ART = {
    "a": ("text", "A"), "b": ("text", "B"), "x": ("text", "X"), "y": ("text", "Y"),
    "lb": ("bumper", "LB"), "rb": ("bumper", "RB"), "lt": ("trigger", "LT"), "rt": ("trigger", "RT"),
    "back": ("icon", "view"), "start": ("icon", "menu"),
    "guide": ("icon", "xbox"),
    **_COMMON,
}
XBOX_ACCENT = {"a": XB_GREEN, "b": XB_RED, "x": XB_BLUE, "y": XB_YELLOW}

PS_ART = {
    "a": ("sym", "cross"), "b": ("sym", "circle"),
    "x": ("sym", "square"), "y": ("sym", "triangle"),
    "lb": ("bumper", "L1"), "rb": ("bumper", "R1"), "lt": ("trigger", "L2"), "rt": ("trigger", "R2"),
    "back": ("icon", "view"), "start": ("icon", "menu"),
    "guide": ("icon", "ps"),
    **_COMMON,
}
PS_ACCENT = {"a": PS_BLUE, "b": PS_RED, "x": PS_MAGENTA, "y": PS_GREEN}

SWITCH_ART = {
    # Nintendo swaps the physical face layout: standard index 0 (bottom) is "B".
    "a": ("text", "B"), "b": ("text", "A"), "x": ("text", "Y"), "y": ("text", "X"),
    "lb": ("bumper", "L"), "rb": ("bumper", "R"), "lt": ("trigger", "ZL"), "rt": ("trigger", "ZR"),
    "back": ("icon", "minus"), "start": ("icon", "plus"),
    "guide": ("icon", "home"),
    **_COMMON,
}
SWITCH_ACCENT: dict[str, str] = {}


def _style_360(accent: str, is_face: bool):
    return (accent if is_face else CHIP_360, WHITE)


def _style_one(accent: str, is_face: bool):
    return (FACE, accent)


def _style_ps(accent: str, is_face: bool):
    return (FACE, accent)


def _style_sw(accent: str, is_face: bool):
    return (FACE, WHITE)


FONTS = [
    {"id": "xbox-one", "family": "PadXboxOne",
     "art": XBOX_ART, "accent": XBOX_ACCENT, "style": _style_one},
    {"id": "xbox-360", "family": "PadXbox360",
     "art": XBOX_ART, "accent": XBOX_ACCENT, "style": _style_360},
    {"id": "playstation", "family": "PadPlayStation",
     "art": PS_ART, "accent": PS_ACCENT, "style": _style_ps},
    {"id": "switch", "family": "PadSwitch",
     "art": SWITCH_ART, "accent": SWITCH_ACCENT, "style": _style_sw},
]


def resolve(font: dict, slot: str):
    """-> (bg_hex, fg_hex, art_kind, art_arg)."""
    kind, arg = font["art"][slot]
    accent = font["accent"].get(slot, WHITE)
    bg, fg = font["style"](accent, slot in FACES)
    return bg, fg, kind, arg


# ======================================================================
# Keyboard font — a separate 5th family, NOT part of the neutral pad model.
#
# One glyph per physical key, keyed by KeyboardEvent.code. Caps are sized to be read inline,
# not to real keyboard proportions:
#
#   KEY   the square cap
#   WIDE  as wide as its label needs, and always visibly wider than KEY
#   TALL  twice as tall as it is wide, within the same line height
#
# Each entry: (code, label, shape), or (code, label, shape, caption) for a small line above the
# label that tells the key from its twin ("Right" Shift, "num" 7). The Arrow* codes and
# NumpadEnter are drawn as art. Codepoints are assigned sequentially from KB_CP_START in list
# order, then KEYBOARD_MAC_KEYS — keep the order stable so the baked codepoints don't shift.
# ======================================================================

KB_FAMILY = "KeyboardKeys"
KB_CP_START = 0xE100

KEY, WIDE, TALL = "key", "wide", "tall"
RIGHT, NUM = "Right", "num"

KEYBOARD_KEYS: list[tuple[str, ...]] = [
    # function row
    ("Escape", "Esc", KEY),
    ("F1", "F1", KEY), ("F2", "F2", KEY), ("F3", "F3", KEY), ("F4", "F4", KEY),
    ("F5", "F5", KEY), ("F6", "F6", KEY), ("F7", "F7", KEY), ("F8", "F8", KEY),
    ("F9", "F9", KEY), ("F10", "F10", KEY), ("F11", "F11", KEY), ("F12", "F12", KEY),
    ("PrintScreen", "PrtSc", KEY), ("ScrollLock", "Scrl", KEY), ("Pause", "Pause", KEY),
    # number row
    ("Backquote", "`", KEY),
    ("Digit1", "1", KEY), ("Digit2", "2", KEY), ("Digit3", "3", KEY), ("Digit4", "4", KEY),
    ("Digit5", "5", KEY), ("Digit6", "6", KEY), ("Digit7", "7", KEY), ("Digit8", "8", KEY),
    ("Digit9", "9", KEY), ("Digit0", "0", KEY),
    ("Minus", "-", KEY), ("Equal", "=", KEY), ("Backspace", "Back", WIDE),
    # tab row
    ("Tab", "Tab", WIDE),
    ("KeyQ", "Q", KEY), ("KeyW", "W", KEY), ("KeyE", "E", KEY), ("KeyR", "R", KEY),
    ("KeyT", "T", KEY), ("KeyY", "Y", KEY), ("KeyU", "U", KEY), ("KeyI", "I", KEY),
    ("KeyO", "O", KEY), ("KeyP", "P", KEY),
    ("BracketLeft", "[", KEY), ("BracketRight", "]", KEY), ("Backslash", "\\", KEY),
    # caps row
    ("CapsLock", "Caps", WIDE),
    ("KeyA", "A", KEY), ("KeyS", "S", KEY), ("KeyD", "D", KEY), ("KeyF", "F", KEY),
    ("KeyG", "G", KEY), ("KeyH", "H", KEY), ("KeyJ", "J", KEY), ("KeyK", "K", KEY),
    ("KeyL", "L", KEY),
    ("Semicolon", ";", KEY), ("Quote", "'", KEY), ("Enter", "Enter", WIDE),
    # shift row
    ("ShiftLeft", "Shift", WIDE),
    ("KeyZ", "Z", KEY), ("KeyX", "X", KEY), ("KeyC", "C", KEY), ("KeyV", "V", KEY),
    ("KeyB", "B", KEY), ("KeyN", "N", KEY), ("KeyM", "M", KEY),
    ("Comma", ",", KEY), ("Period", ".", KEY), ("Slash", "/", KEY),
    ("ShiftRight", "Shift", WIDE, RIGHT),
    # bottom row
    ("ControlLeft", "Ctrl", WIDE), ("MetaLeft", "Win", WIDE), ("AltLeft", "Alt", WIDE),
    ("Space", "Space", WIDE),
    ("AltRight", "Alt", WIDE, RIGHT), ("MetaRight", "Win", WIDE, RIGHT), ("ContextMenu", "Menu", WIDE),
    ("ControlRight", "Ctrl", WIDE, RIGHT),
    # nav cluster
    ("Insert", "Ins", KEY), ("Delete", "Del", KEY), ("Home", "Home", KEY),
    ("End", "End", KEY), ("PageUp", "PgUp", KEY), ("PageDown", "PgDn", KEY),
    # arrows
    ("ArrowUp", "", KEY), ("ArrowLeft", "", KEY), ("ArrowDown", "", KEY), ("ArrowRight", "", KEY),
    # numpad
    ("NumLock", "Num", KEY), ("NumpadDivide", "/", KEY, NUM), ("NumpadMultiply", "*", KEY, NUM),
    ("NumpadSubtract", "-", KEY, NUM),
    ("Numpad7", "7", KEY, NUM), ("Numpad8", "8", KEY, NUM), ("Numpad9", "9", KEY, NUM), ("NumpadAdd", "+", TALL, NUM),
    ("Numpad4", "4", KEY, NUM), ("Numpad5", "5", KEY, NUM), ("Numpad6", "6", KEY, NUM),
    ("Numpad1", "1", KEY, NUM), ("Numpad2", "2", KEY, NUM), ("Numpad3", "3", KEY, NUM),
    ("Numpad0", "0", WIDE, NUM), ("NumpadDecimal", ".", KEY, NUM), ("NumpadEnter", "", TALL, NUM),
]

# The modifiers a Mac prints differently: (code, label, icon, caption).
KEYBOARD_MAC_KEYS: list[tuple[str, str, str, str]] = [
    ("ControlLeft", "control", "control", ""), ("ControlRight", "control", "control", RIGHT),
    ("AltLeft", "option", "option", ""), ("AltRight", "option", "option", RIGHT),
    ("MetaLeft", "command", "command", ""), ("MetaRight", "command", "command", RIGHT),
]

_KEY_ART = {
    "ArrowUp": "up", "ArrowDown": "down", "ArrowLeft": "left", "ArrowRight": "right",
    "NumpadEnter": "return",
}


def keyboard_glyphs():
    """-> list of (code, label, shape, caption, art|None, codepoint) in stable order."""
    return [
        (code, label, shape, caption[0] if caption else "", _KEY_ART.get(code), KB_CP_START + i)
        for i, (code, label, shape, *caption) in enumerate(KEYBOARD_KEYS)
    ]


def keyboard_mac_glyphs():
    """-> list of (code, label, icon, caption, codepoint), following on from keyboard_glyphs()."""
    start = KB_CP_START + len(KEYBOARD_KEYS)
    return [(*row, start + i) for i, row in enumerate(KEYBOARD_MAC_KEYS)]


# ======================================================================
# Common font — a 6th family, also outside the neutral pad model.
#
# Direction art that is the *same* on every controller: the d-pad and the two
# analog sticks, each in a neutral state, 8 directions, and the 4 cardinal
# double-taps (a dash / dash-cancel), plus L3 / R3. Nothing here is vendor
# specific, so there is one sheet rather than one per system.
#
# Codepoints are assigned sequentially from COMMON_CP_START in the order
# `common_glyphs()` yields — keep that order stable.
# ======================================================================

COMMON_FAMILY = "PadCommon"
COMMON_CP_START = 0xE200
DIR8 = ["up", "upright", "right", "downright", "down", "downleft", "left", "upleft"]
DIR4 = ["up", "down", "left", "right"]

# (slot prefix, art kind, stick label)
COMMON_SOURCES = [("dpad", "dpad", None), ("lstick", "stick", "L"), ("rstick", "stick", "R")]

# Combined directions — "this input moves along these axes", which is a different
# statement from "press this direction". A volume row wants `dpad_lr` ("left/right
# adjusts"), not two separate arrow glyphs; a menu wants `lstick_all` ("this moves the
# cursor"). Both read as one token in a hint, which is the whole point.
DIR_COMBO_ARMS = {"lr": ("left", "right"), "ud": ("up", "down"), "all": tuple(DIR4)}
DIR_COMBO = list(DIR_COMBO_ARMS)


def common_glyphs():
    """-> list of (name, kind, label, direction|None, double, codepoint).

    `kind` is "dpad", "stick" or "press"; `direction` is None for the neutral
    (centred) glyph, one of DIR8, or one of DIR_COMBO; `double` marks the
    double-tap variant.
    """
    rows: list[tuple[str, str, str | None, str | None, bool]] = []
    for prefix, kind, label in COMMON_SOURCES:
        rows.append((prefix, kind, label, None, False))
        for d in DIR8:
            rows.append((f"{prefix}_{d}", kind, label, d, False))
        for d in DIR4:
            rows.append((f"{prefix}_{d}2", kind, label, d, True))
    rows.append(("lstick_press", "press", "L", None, False))
    rows.append(("rstick_press", "press", "R", None, False))
    # Appended last, on purpose: codepoints are handed out by position below, so a row
    # inserted anywhere above would shift every glyph after it and silently repoint every
    # character already baked into fonts.generated.ts.
    for prefix, kind, label in COMMON_SOURCES:
        for combo in DIR_COMBO:
            rows.append((f"{prefix}_{combo}", kind, label, combo, False))
    return [(*row, COMMON_CP_START + i) for i, row in enumerate(rows)]


# ======================================================================
# Mouse font — an 8th family, also outside the neutral pad model.
#
# Five click buttons (left / right / middle, plus the two side thumb buttons —
# "prev"/back is the front one, "next"/forward the one nearer the palm) drawn
# as a mouse silhouette with one region lit, and four wheel-scroll glyphs
# (vertical up/down, horizontal tilt left/right). Slot names match
# `MOUSE_BUTTON_NAME` in controlwrap's MouseMaster.ts.
#
# Codepoints are assigned sequentially from MOUSE_CP_START in MOUSE_SLOTS
# order — keep that order stable so baked codepoints don't shift.
# ======================================================================

MOUSE_FAMILY = "PadMouse"
MOUSE_CP_START = 0xE300

MOUSE_SLOTS = [
    "left", "right", "middle", "prev", "next",
    "wheelUp", "wheelDown", "wheelLeft", "wheelRight",
]


def mouse_glyphs():
    """-> list of (slot, codepoint) in stable order."""
    return [(slot, MOUSE_CP_START + i) for i, slot in enumerate(MOUSE_SLOTS)]
