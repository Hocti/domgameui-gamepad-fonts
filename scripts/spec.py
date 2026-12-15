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
# One glyph per physical key, keyed by KeyboardEvent.code. Key widths vary
# (Enter / Space / Shift / Backspace visibly longer) through a per-key advance
# width `w` (in cell units, 1 = a standard key).
#
# Each entry: (code, label, width). `label` is set in the label font, except
# the four Arrow* codes which render as arrow art. Codepoints are assigned
# sequentially from KB_CP_START in list order — keep the order stable so the
# baked codepoints don't shift under existing consumers.
# ======================================================================

KB_FAMILY = "KeyboardKeys"
KB_CP_START = 0xE100

# (code, label, width-in-cells). label "" + an Arrow* code => arrow art.
KEYBOARD_KEYS: list[tuple[str, str, float]] = [
    # function row
    ("Escape", "Esc", 1.0),
    ("F1", "F1", 1.0), ("F2", "F2", 1.0), ("F3", "F3", 1.0), ("F4", "F4", 1.0),
    ("F5", "F5", 1.0), ("F6", "F6", 1.0), ("F7", "F7", 1.0), ("F8", "F8", 1.0),
    ("F9", "F9", 1.0), ("F10", "F10", 1.0), ("F11", "F11", 1.0), ("F12", "F12", 1.0),
    ("PrintScreen", "PrtSc", 1.0), ("ScrollLock", "Scrl", 1.0), ("Pause", "Pause", 1.0),
    # number row
    ("Backquote", "`", 1.0),
    ("Digit1", "1", 1.0), ("Digit2", "2", 1.0), ("Digit3", "3", 1.0), ("Digit4", "4", 1.0),
    ("Digit5", "5", 1.0), ("Digit6", "6", 1.0), ("Digit7", "7", 1.0), ("Digit8", "8", 1.0),
    ("Digit9", "9", 1.0), ("Digit0", "0", 1.0),
    ("Minus", "-", 1.0), ("Equal", "=", 1.0), ("Backspace", "Back", 2.0),
    # tab row
    ("Tab", "Tab", 1.5),
    ("KeyQ", "Q", 1.0), ("KeyW", "W", 1.0), ("KeyE", "E", 1.0), ("KeyR", "R", 1.0),
    ("KeyT", "T", 1.0), ("KeyY", "Y", 1.0), ("KeyU", "U", 1.0), ("KeyI", "I", 1.0),
    ("KeyO", "O", 1.0), ("KeyP", "P", 1.0),
    ("BracketLeft", "[", 1.0), ("BracketRight", "]", 1.0), ("Backslash", "\\", 1.5),
    # caps row
    ("CapsLock", "Caps", 1.75),
    ("KeyA", "A", 1.0), ("KeyS", "S", 1.0), ("KeyD", "D", 1.0), ("KeyF", "F", 1.0),
    ("KeyG", "G", 1.0), ("KeyH", "H", 1.0), ("KeyJ", "J", 1.0), ("KeyK", "K", 1.0),
    ("KeyL", "L", 1.0),
    ("Semicolon", ";", 1.0), ("Quote", "'", 1.0), ("Enter", "Enter", 2.25),
    # shift row
    ("ShiftLeft", "Shift", 2.25),
    ("KeyZ", "Z", 1.0), ("KeyX", "X", 1.0), ("KeyC", "C", 1.0), ("KeyV", "V", 1.0),
    ("KeyB", "B", 1.0), ("KeyN", "N", 1.0), ("KeyM", "M", 1.0),
    ("Comma", ",", 1.0), ("Period", ".", 1.0), ("Slash", "/", 1.0),
    ("ShiftRight", "Shift", 2.75),
    # bottom row
    ("ControlLeft", "Ctrl", 1.25), ("MetaLeft", "Win", 1.25), ("AltLeft", "Alt", 1.25),
    ("Space", "Space", 6.25),
    ("AltRight", "Alt", 1.25), ("MetaRight", "Win", 1.25), ("ContextMenu", "Menu", 1.25),
    ("ControlRight", "Ctrl", 1.25),
    # nav cluster
    ("Insert", "Ins", 1.0), ("Delete", "Del", 1.0), ("Home", "Home", 1.0),
    ("End", "End", 1.0), ("PageUp", "PgUp", 1.0), ("PageDown", "PgDn", 1.0),
    # arrows (rendered as arrow art, not text)
    ("ArrowUp", "", 1.0), ("ArrowLeft", "", 1.0), ("ArrowDown", "", 1.0), ("ArrowRight", "", 1.0),
    # numpad
    ("NumLock", "Num", 1.0), ("NumpadDivide", "/", 1.0), ("NumpadMultiply", "*", 1.0),
    ("NumpadSubtract", "-", 1.0),
    ("Numpad7", "7", 1.0), ("Numpad8", "8", 1.0), ("Numpad9", "9", 1.0), ("NumpadAdd", "+", 1.0),
    ("Numpad4", "4", 1.0), ("Numpad5", "5", 1.0), ("Numpad6", "6", 1.0),
    ("Numpad1", "1", 1.0), ("Numpad2", "2", 1.0), ("Numpad3", "3", 1.0),
    ("Numpad0", "0", 2.0), ("NumpadDecimal", ".", 1.0), ("NumpadEnter", "Ent", 1.0),
]

_ARROW_CODE = {
    "ArrowUp": "up", "ArrowDown": "down", "ArrowLeft": "left", "ArrowRight": "right",
}


def keyboard_glyphs():
    """-> list of (code, label, width, codepoint, arrow_dir|None) in stable order."""
    out = []
    for i, (code, label, w) in enumerate(KEYBOARD_KEYS):
        out.append((code, label, w, KB_CP_START + i, _ARROW_CODE.get(code)))
    return out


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

# a double-tap glyph is one icon box plus one chevron strip
_WIDE = (100.0 + 40.0) / 100.0


def common_glyphs():
    """-> list of (name, kind, label, direction|None, double, width, codepoint).

    `kind` is "dpad", "stick" or "press"; `direction` is None for the neutral
    (centred) glyph, one of DIR8, or one of DIR_COMBO; `double` marks the
    double-tap variant.
    """
    rows: list[tuple[str, str, str | None, str | None, bool, float]] = []
    for prefix, kind, label in COMMON_SOURCES:
        rows.append((prefix, kind, label, None, False, 1.0))
        for d in DIR8:
            rows.append((f"{prefix}_{d}", kind, label, d, False, 1.0))
        for d in DIR4:
            rows.append((f"{prefix}_{d}2", kind, label, d, True, _WIDE))
    rows.append(("lstick_press", "press", "L", None, False, 1.0))
    rows.append(("rstick_press", "press", "R", None, False, 1.0))
    # Appended last, on purpose: codepoints are handed out by position below, so a row
    # inserted anywhere above would shift every glyph after it and silently repoint every
    # character already baked into fonts.generated.ts.
    for prefix, kind, label in COMMON_SOURCES:
        for combo in DIR_COMBO:
            rows.append((f"{prefix}_{combo}", kind, label, combo, False, 1.0))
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
