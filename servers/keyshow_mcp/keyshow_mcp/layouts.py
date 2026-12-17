"""Keyboard layouts, Windows Virtual-Key mappings, and alias resolution for KeyShow MCP.

Forked from KeyShow (GPL-3.0) and extended with F13-F24 streaming hotkeys, media keys,
reverse VK lookups, extended-key flags for SendInput, and human-friendly key aliases.
"""

from __future__ import annotations

from dataclasses import dataclass


# Virtual-Key codes for global polling via GetAsyncKeyState / Raw Input / SendInput
VK_MAP: dict[str, int] = {
    # Mouse
    "LMB": 0x01,
    "RMB": 0x02,
    "MMB": 0x04,
    "X1": 0x05,
    "X2": 0x06,
    # Function row (including F13-F24 commonly used for OBS / Stream Deck hotkeys)
    "ESC": 0x1B,
    "F1": 0x70, "F2": 0x71, "F3": 0x72, "F4": 0x73,
    "F5": 0x74, "F6": 0x75, "F7": 0x76, "F8": 0x77,
    "F9": 0x78, "F10": 0x79, "F11": 0x7A, "F12": 0x7B,
    "F13": 0x7C, "F14": 0x7D, "F15": 0x7E, "F16": 0x7F,
    "F17": 0x80, "F18": 0x81, "F19": 0x82, "F20": 0x83,
    "F21": 0x84, "F22": 0x85, "F23": 0x86, "F24": 0x87,
    # Number row
    "GRAVE": 0xC0,
    "1": 0x31, "2": 0x32, "3": 0x33, "4": 0x34, "5": 0x35,
    "6": 0x36, "7": 0x37, "8": 0x38, "9": 0x39, "0": 0x30,
    "MINUS": 0xBD, "EQUAL": 0xBB, "BACK": 0x08,
    # QWERTY
    "TAB": 0x09,
    "Q": 0x51, "W": 0x57, "E": 0x45, "R": 0x52, "T": 0x54,
    "Y": 0x59, "U": 0x55, "I": 0x49, "O": 0x4F, "P": 0x50,
    "LBRACKET": 0xDB, "RBRACKET": 0xDD, "BACKSLASH": 0xDC,
    # Home row
    "CAPS": 0x14,
    "A": 0x41, "S": 0x53, "D": 0x44, "F": 0x46, "G": 0x47,
    "H": 0x48, "J": 0x4A, "K": 0x4B, "L": 0x4C,
    "SEMICOLON": 0xBA, "QUOTE": 0xDE, "ENTER": 0x0D,
    # Bottom alpha row
    "LSHIFT": 0xA0, "RSHIFT": 0xA1,
    "Z": 0x5A, "X": 0x58, "C": 0x43, "V": 0x56, "B": 0x42,
    "N": 0x4E, "M": 0x4D,
    "COMMA": 0xBC, "PERIOD": 0xBE, "SLASH": 0xBF,
    # Modifiers & space
    "LCTRL": 0xA2, "RCTRL": 0xA3,
    "LWIN": 0x5B, "RWIN": 0x5C, "MENU": 0x5D,
    "LALT": 0xA4, "RALT": 0xA5,
    "SPACE": 0x20,
    # System & navigation cluster
    "PRTSC": 0x2C, "SCROLL": 0x91, "PAUSE": 0x13,
    "INS": 0x2D, "HOME": 0x24, "PGUP": 0x21,
    "DEL": 0x2E, "END": 0x23, "PGDN": 0x22,
    "UP": 0x26, "DOWN": 0x28, "LEFT": 0x25, "RIGHT": 0x27,
    # Numpad
    "NUMLOCK": 0x90,
    "NUM_DIV": 0x6F, "NUM_MUL": 0x6A, "NUM_SUB": 0x6D, "NUM_ADD": 0x6B,
    "NUM_0": 0x60, "NUM_1": 0x61, "NUM_2": 0x62, "NUM_3": 0x63,
    "NUM_4": 0x64, "NUM_5": 0x65, "NUM_6": 0x66, "NUM_7": 0x67,
    "NUM_8": 0x68, "NUM_9": 0x69,
    "NUM_DEC": 0x6E,
    "NUM_ENTER": 0x0D,  # Distinguished from ENTER via Raw Input E0 flag
    # Media & volume keys (handy for streaming audio control)
    "VOL_MUTE": 0xAD,
    "VOL_DOWN": 0xAE,
    "VOL_UP": 0xAF,
    "MEDIA_NEXT": 0xB0,
    "MEDIA_PREV": 0xB1,
    "MEDIA_STOP": 0xB2,
    "MEDIA_PLAY": 0xB3,
}

# Friendly aliases accepted by MCP tools, triggers, and hotkeys
VK_ALIASES: dict[str, str] = {
    "CTRL": "LCTRL",
    "CONTROL": "LCTRL",
    "RCONTROL": "RCTRL",
    "SHIFT": "LSHIFT",
    "ALT": "LALT",
    "OPTION": "LALT",
    "WIN": "LWIN",
    "SUPER": "LWIN",
    "META": "LWIN",
    "CMD": "LWIN",
    "ESCAPE": "ESC",
    "RETURN": "ENTER",
    "CR": "ENTER",
    "BKSP": "BACK",
    "BACKSPACE": "BACK",
    "DELETE": "DEL",
    "INSERT": "INS",
    "PAGEUP": "PGUP",
    "PAGE_UP": "PGUP",
    "PAGEDOWN": "PGDN",
    "PAGE_DOWN": "PGDN",
    "CAPSLOCK": "CAPS",
    "CAPS_LOCK": "CAPS",
    "SCROLLLOCK": "SCROLL",
    "SCROLL_LOCK": "SCROLL",
    "PRINTSCREEN": "PRTSC",
    "PRINT_SCREEN": "PRTSC",
    "SPACEBAR": "SPACE",
    "LEFT_CLICK": "LMB",
    "LEFT_MOUSE": "LMB",
    "MOUSE_LEFT": "LMB",
    "RIGHT_CLICK": "RMB",
    "RIGHT_MOUSE": "RMB",
    "MOUSE_RIGHT": "RMB",
    "MIDDLE_CLICK": "MMB",
    "MIDDLE_MOUSE": "MMB",
    "MOUSE_MIDDLE": "MMB",
    "MOUSE4": "X1",
    "MOUSE5": "X2",
    "TILDE": "GRAVE",
    "`": "GRAVE",
    "-": "MINUS",
    "=": "EQUAL",
    "[": "LBRACKET",
    "]": "RBRACKET",
    "\\": "BACKSLASH",
    ";": "SEMICOLON",
    "'": "QUOTE",
    ",": "COMMA",
    ".": "PERIOD",
    "/": "SLASH",
    "UP_ARROW": "UP",
    "DOWN_ARROW": "DOWN",
    "LEFT_ARROW": "LEFT",
    "RIGHT_ARROW": "RIGHT",
    "MUTE": "VOL_MUTE",
    "PLAY": "MEDIA_PLAY",
    "PLAY_PAUSE": "MEDIA_PLAY",
}

# Reverse lookup (preferring canonical keyboard names over NUM_ENTER)
VK_TO_NAME: dict[int, str] = {}
for _name, _vk in VK_MAP.items():
    if _vk not in VK_TO_NAME:
        VK_TO_NAME[_vk] = _name

# Generic Windows modifier VKs emitted by Raw Input when MakeCode/E0 distinguishes left/right
GENERIC_MOD_VKS = {
    0x10: ("LSHIFT", "RSHIFT"),
    0x11: ("LCTRL", "RCTRL"),
    0x12: ("LALT", "RALT"),
}

# Keys that require KEYEVENTF_EXTENDEDKEY when injected via Win32 SendInput
EXTENDED_VK_NAMES: frozenset[str] = frozenset({
    "RCTRL", "RALT", "LWIN", "RWIN", "MENU",
    "INS", "DEL", "HOME", "END", "PGUP", "PGDN",
    "UP", "DOWN", "LEFT", "RIGHT",
    "NUMLOCK", "NUM_DIV", "NUM_ENTER", "PRTSC",
})

MOUSE_VK_NAMES: frozenset[str] = frozenset({"LMB", "RMB", "MMB", "X1", "X2"})


def resolve_vk_name(key: str) -> str:
    """Normalize a user-supplied key name or alias into a canonical VK_MAP key."""
    cleaned = key.strip().upper().replace(" ", "_")
    if cleaned in VK_MAP:
        return cleaned
    if cleaned in VK_ALIASES:
        return VK_ALIASES[cleaned]
    # Also accept single punctuation characters directly
    raw = key.strip()
    if raw in VK_ALIASES:
        return VK_ALIASES[raw]
    raise ValueError(f"Unknown key name: {key!r}")


def parse_combo(combo: str | list[str]) -> list[str]:
    """Parse a hotkey string like 'CTRL+SHIFT+F13' or list ['LCTRL', 'C'] into canonical names."""
    if isinstance(combo, str):
        parts = [p for p in combo.replace("-", "+").split("+") if p.strip()]
    else:
        parts = [str(p) for p in combo if str(p).strip()]
    if not parts:
        raise ValueError("Hotkey combo cannot be empty.")
    return [resolve_vk_name(p) for p in parts]


def vk_from_raw_keyboard(vkey: int, make_code: int, flags: int) -> str | None:
    """Resolve a Win32 RAWKEYBOARD packet into a canonical KeyShow VK name."""
    is_e0 = bool(flags & 0x02)  # RI_KEY_E0
    if vkey == 0x0D:
        return "NUM_ENTER" if is_e0 else "ENTER"
    if vkey == 0x10:  # VK_SHIFT
        return "RSHIFT" if make_code == 0x36 else "LSHIFT"
    if vkey == 0x11:  # VK_CONTROL
        return "RCTRL" if is_e0 else "LCTRL"
    if vkey == 0x12:  # VK_MENU (Alt)
        return "RALT" if is_e0 else "LALT"
    return VK_TO_NAME.get(vkey)


@dataclass(frozen=True)
class KeySpec:
    x: float
    y: float
    w: float
    h: float
    label: str
    vk_name: str
    role: str = "alpha"  # "alpha" | "mod" | "accent"


@dataclass(frozen=True)
class LayoutSpec:
    name: str
    label: str
    default_unit: int
    keys: tuple[KeySpec, ...]
    width_units: float
    height_units: float
    show_leds: bool = False
    led_origin: tuple[float, float] = (0.0, 0.0)
    mouse_width_units: float = 3.2


def _row(
    y: float,
    items: list[tuple[str | None, str | None, float, str] | tuple[str | None, str | None, float]],
    start_x: float = 0.0,
) -> list[KeySpec]:
    result: list[KeySpec] = []
    x = start_x
    for item in items:
        if len(item) == 3:
            label, vk_name, w = item
            role = "alpha"
        else:
            label, vk_name, w, role = item
        if vk_name is not None and label is not None:
            result.append(KeySpec(x=x, y=y, w=w, h=1.0, label=label, vk_name=vk_name, role=role))
        x += w
    return result


def _build_full_layout() -> LayoutSpec:
    """Standard 100% ANSI full-size keyboard with function row, nav cluster, and numpad."""
    keys: list[KeySpec] = []

    keys += _row(
        0.0,
        [
            ("ESC", "ESC", 1.0, "accent"),
            (None, None, 1.0),
            ("F1", "F1", 1.0, "alpha"),
            ("F2", "F2", 1.0, "alpha"),
            ("F3", "F3", 1.0, "alpha"),
            ("F4", "F4", 1.0, "alpha"),
            (None, None, 0.5),
            ("F5", "F5", 1.0, "mod"),
            ("F6", "F6", 1.0, "mod"),
            ("F7", "F7", 1.0, "mod"),
            ("F8", "F8", 1.0, "mod"),
            (None, None, 0.5),
            ("F9", "F9", 1.0, "alpha"),
            ("F10", "F10", 1.0, "alpha"),
            ("F11", "F11", 1.0, "alpha"),
            ("F12", "F12", 1.0, "alpha"),
        ],
    )

    y1 = 1.32
    keys += _row(
        y1,
        [
            ("`", "GRAVE", 1.0, "mod"),
            ("1", "1", 1.0), ("2", "2", 1.0), ("3", "3", 1.0), ("4", "4", 1.0), ("5", "5", 1.0),
            ("6", "6", 1.0), ("7", "7", 1.0), ("8", "8", 1.0), ("9", "9", 1.0), ("0", "0", 1.0),
            ("-", "MINUS", 1.0), ("=", "EQUAL", 1.0),
            ("BKSP", "BACK", 2.0, "mod"),
        ],
    )

    keys += _row(
        y1 + 1.0,
        [
            ("TAB", "TAB", 1.5, "mod"),
            ("Q", "Q", 1.0), ("W", "W", 1.0), ("E", "E", 1.0), ("R", "R", 1.0), ("T", "T", 1.0),
            ("Y", "Y", 1.0), ("U", "U", 1.0), ("I", "I", 1.0), ("O", "O", 1.0), ("P", "P", 1.0),
            ("[", "LBRACKET", 1.0), ("]", "RBRACKET", 1.0),
            ("\\", "BACKSLASH", 1.5, "mod"),
        ],
    )

    keys += _row(
        y1 + 2.0,
        [
            ("CAPS", "CAPS", 1.75, "mod"),
            ("A", "A", 1.0), ("S", "S", 1.0), ("D", "D", 1.0), ("F", "F", 1.0), ("G", "G", 1.0),
            ("H", "H", 1.0), ("J", "J", 1.0), ("K", "K", 1.0), ("L", "L", 1.0),
            (";", "SEMICOLON", 1.0), ("'", "QUOTE", 1.0),
            ("ENTER", "ENTER", 2.25, "accent"),
        ],
    )

    keys += _row(
        y1 + 3.0,
        [
            ("SHIFT", "LSHIFT", 2.25, "mod"),
            ("Z", "Z", 1.0), ("X", "X", 1.0), ("C", "C", 1.0), ("V", "V", 1.0), ("B", "B", 1.0),
            ("N", "N", 1.0), ("M", "M", 1.0),
            (",", "COMMA", 1.0), (".", "PERIOD", 1.0), ("/", "SLASH", 1.0),
            ("SHIFT", "RSHIFT", 2.75, "mod"),
        ],
    )

    keys += _row(
        y1 + 4.0,
        [
            ("CTRL", "LCTRL", 1.25, "mod"),
            ("WIN", "LWIN", 1.25, "mod"),
            ("ALT", "LALT", 1.25, "mod"),
            ("SPACE", "SPACE", 6.25, "alpha"),
            ("ALT", "RALT", 1.25, "mod"),
            ("WIN", "RWIN", 1.25, "mod"),
            ("FN", "MENU", 1.25, "mod"),
            ("CTRL", "RCTRL", 1.25, "mod"),
        ],
    )

    nav_x = 15.45
    keys += _row(0.0, [("PRT", "PRTSC", 1.0, "mod"), ("SCR", "SCROLL", 1.0, "mod"), ("PAU", "PAUSE", 1.0, "mod")], nav_x)
    keys += _row(y1, [("INS", "INS", 1.0, "mod"), ("HOM", "HOME", 1.0, "mod"), ("PGU", "PGUP", 1.0, "mod")], nav_x)
    keys += _row(y1 + 1.0, [("DEL", "DEL", 1.0, "mod"), ("END", "END", 1.0, "mod"), ("PGD", "PGDN", 1.0, "mod")], nav_x)
    keys.append(KeySpec(x=nav_x + 1.0, y=y1 + 3.0, w=1.0, h=1.0, label="▲", vk_name="UP", role="mod"))
    keys += _row(
        y1 + 4.0,
        [("◄", "LEFT", 1.0, "mod"), ("▼", "DOWN", 1.0, "mod"), ("►", "RIGHT", 1.0, "mod")],
        nav_x,
    )

    num_x = 18.90
    keys += _row(
        y1,
        [
            ("NUM", "NUMLOCK", 1.0, "mod"),
            ("/", "NUM_DIV", 1.0, "mod"),
            ("*", "NUM_MUL", 1.0, "mod"),
            ("-", "NUM_SUB", 1.0, "mod"),
        ],
        num_x,
    )
    keys += _row(y1 + 1.0, [("7", "NUM_7", 1.0), ("8", "NUM_8", 1.0), ("9", "NUM_9", 1.0)], num_x)
    keys.append(KeySpec(x=num_x + 3.0, y=y1 + 1.0, w=1.0, h=2.0, label="+", vk_name="NUM_ADD", role="mod"))
    keys += _row(y1 + 2.0, [("4", "NUM_4", 1.0), ("5", "NUM_5", 1.0), ("6", "NUM_6", 1.0)], num_x)
    keys += _row(y1 + 3.0, [("1", "NUM_1", 1.0), ("2", "NUM_2", 1.0), ("3", "NUM_3", 1.0)], num_x)
    keys.append(KeySpec(x=num_x + 3.0, y=y1 + 3.0, w=1.0, h=2.0, label="ENT", vk_name="NUM_ENTER", role="accent"))
    keys += _row(y1 + 4.0, [("0", "NUM_0", 2.0), (".", "NUM_DEC", 1.0)], num_x)

    return LayoutSpec(
        name="full",
        label="Full + Numpad",
        default_unit=38,
        keys=tuple(keys),
        width_units=22.90,
        height_units=y1 + 5.0,
        show_leds=True,
        led_origin=(num_x, 0.15),
        mouse_width_units=3.6,
    )


def _build_compact60_layout() -> LayoutSpec:
    """Compact 65% mechanical keyboard with punctuation and arrow cluster."""
    keys: list[KeySpec] = []
    keys += _row(
        0.0,
        [
            ("ESC", "ESC", 1.0, "accent"),
            ("1", "1", 1.0), ("2", "2", 1.0), ("3", "3", 1.0), ("4", "4", 1.0), ("5", "5", 1.0),
            ("6", "6", 1.0), ("7", "7", 1.0), ("8", "8", 1.0), ("9", "9", 1.0), ("0", "0", 1.0),
            ("-", "MINUS", 1.0), ("=", "EQUAL", 1.0),
            ("BKSP", "BACK", 2.0, "mod"),
        ],
    )
    keys += _row(
        1.0,
        [
            ("TAB", "TAB", 1.5, "mod"),
            ("Q", "Q", 1.0), ("W", "W", 1.0), ("E", "E", 1.0), ("R", "R", 1.0), ("T", "T", 1.0),
            ("Y", "Y", 1.0), ("U", "U", 1.0), ("I", "I", 1.0), ("O", "O", 1.0), ("P", "P", 1.0),
            ("[", "LBRACKET", 1.0), ("]", "RBRACKET", 1.0),
            ("\\", "BACKSLASH", 1.5, "mod"),
        ],
    )
    keys += _row(
        2.0,
        [
            ("CAPS", "CAPS", 1.75, "mod"),
            ("A", "A", 1.0), ("S", "S", 1.0), ("D", "D", 1.0), ("F", "F", 1.0), ("G", "G", 1.0),
            ("H", "H", 1.0), ("J", "J", 1.0), ("K", "K", 1.0), ("L", "L", 1.0),
            (";", "SEMICOLON", 1.0), ("'", "QUOTE", 1.0),
            ("ENTER", "ENTER", 2.25, "accent"),
        ],
    )
    keys += _row(
        3.0,
        [
            ("SHIFT", "LSHIFT", 2.25, "mod"),
            ("Z", "Z", 1.0), ("X", "X", 1.0), ("C", "C", 1.0), ("V", "V", 1.0), ("B", "B", 1.0),
            ("N", "N", 1.0), ("M", "M", 1.0),
            (",", "COMMA", 1.0), (".", "PERIOD", 1.0), ("/", "SLASH", 1.0),
            ("SHIFT", "RSHIFT", 1.75, "mod"),
            ("▲", "UP", 1.0, "mod"),
        ],
    )
    keys += _row(
        4.0,
        [
            ("CTRL", "LCTRL", 1.25, "mod"),
            ("WIN", "LWIN", 1.25, "mod"),
            ("ALT", "LALT", 1.25, "mod"),
            ("SPACE", "SPACE", 6.25, "alpha"),
            ("ALT", "RALT", 1.0, "mod"),
            ("CTRL", "RCTRL", 1.0, "mod"),
            ("◄", "LEFT", 1.0, "mod"),
            ("▼", "DOWN", 1.0, "mod"),
            ("►", "RIGHT", 1.0, "mod"),
        ],
    )
    return LayoutSpec(
        name="compact60",
        label="Compact 65%",
        default_unit=42,
        keys=tuple(keys),
        width_units=15.0,
        height_units=5.0,
        mouse_width_units=3.3,
    )


def _build_gaming_layout() -> LayoutSpec:
    """Compact left-hand gaming deck (WASD + numbers + modifiers + arrows) paired with mouse."""
    keys: list[KeySpec] = []
    keys += _row(
        0.0,
        [
            ("ESC", "ESC", 1.2, "accent"),
            ("1", "1", 1.0), ("2", "2", 1.0), ("3", "3", 1.0), ("4", "4", 1.0), ("5", "5", 1.0), ("6", "6", 1.0),
        ],
    )
    keys += _row(
        1.0,
        [
            ("TAB", "TAB", 1.5, "mod"),
            ("Q", "Q", 1.0), ("W", "W", 1.0, "accent"), ("E", "E", 1.0), ("R", "R", 1.0), ("T", "T", 1.0),
        ],
    )
    keys += _row(
        2.0,
        [
            ("CAPS", "CAPS", 1.75, "mod"),
            ("A", "A", 1.0, "accent"), ("S", "S", 1.0, "accent"), ("D", "D", 1.0, "accent"), ("F", "F", 1.0), ("G", "G", 1.0),
        ],
    )
    keys += _row(
        3.0,
        [
            ("SHIFT", "LSHIFT", 2.25, "mod"),
            ("Z", "Z", 1.0), ("X", "X", 1.0), ("C", "C", 1.0), ("V", "V", 1.0), ("B", "B", 1.0),
        ],
    )
    keys += _row(
        4.0,
        [
            ("CTRL", "LCTRL", 1.5, "mod"),
            ("ALT", "LALT", 1.25, "mod"),
            ("SPACE", "SPACE", 4.5, "alpha"),
        ],
    )
    ax = 7.65
    keys.append(KeySpec(x=ax + 1.0, y=3.0, w=1.0, h=1.0, label="▲", vk_name="UP", role="mod"))
    keys += _row(4.0, [("◄", "LEFT", 1.0, "mod"), ("▼", "DOWN", 1.0, "mod"), ("►", "RIGHT", 1.0, "mod")], ax)

    return LayoutSpec(
        name="gaming",
        label="Gaming FPS",
        default_unit=44,
        keys=tuple(keys),
        width_units=10.65,
        height_units=5.0,
        mouse_width_units=3.2,
    )


LAYOUTS: dict[str, LayoutSpec] = {
    "full": _build_full_layout(),
    "compact60": _build_compact60_layout(),
    "gaming": _build_gaming_layout(),
}

LAYOUT_ORDER = ["full", "compact60", "gaming"]
