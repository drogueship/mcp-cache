"""Safe Win32 SendInput keyboard & mouse interaction engine for KeyShow MCP.

Zero external dependencies — built directly on Win32 `SendInput`, `MapVirtualKeyW`,
and `SetForegroundWindow` via `ctypes` with 64-bit-safe struct alignment.
Includes an armed/safe-mode safety gate, held-key tracking, and an instant panic stop.
"""

from __future__ import annotations

import ctypes
from ctypes import wintypes
import os
import threading
import time
from typing import Any, Callable

from .layouts import EXTENDED_VK_NAMES, MOUSE_VK_NAMES, VK_MAP, parse_combo, resolve_vk_name
from .vision import list_windows

user32 = ctypes.WinDLL("user32", use_last_error=True)

INPUT_MOUSE = 0
INPUT_KEYBOARD = 1
INPUT_HARDWARE = 2

KEYEVENTF_EXTENDEDKEY = 0x0001
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_UNICODE = 0x0004
KEYEVENTF_SCANCODE = 0x0008

MOUSEEVENTF_MOVE = 0x0001
MOUSEEVENTF_LEFTDOWN = 0x0002
MOUSEEVENTF_LEFTUP = 0x0004
MOUSEEVENTF_RIGHTDOWN = 0x0008
MOUSEEVENTF_RIGHTUP = 0x0010
MOUSEEVENTF_MIDDLEDOWN = 0x0020
MOUSEEVENTF_MIDDLEUP = 0x0040
MOUSEEVENTF_XDOWN = 0x0080
MOUSEEVENTF_XUP = 0x0100
MOUSEEVENTF_WHEEL = 0x0800
MOUSEEVENTF_HWHEEL = 0x1000
MOUSEEVENTF_VIRTUALDESK = 0x4000
MOUSEEVENTF_ABSOLUTE = 0x8000

XBUTTON1 = 0x0001
XBUTTON2 = 0x0002

SM_XVIRTUALSCREEN = 76
SM_YVIRTUALSCREEN = 77
SM_CXVIRTUALSCREEN = 78
SM_CYVIRTUALSCREEN = 79

SW_RESTORE = 9
ULONG_PTR = ctypes.c_size_t


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", wintypes.LONG),
        ("dy", wintypes.LONG),
        ("mouseData", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ULONG_PTR),
    ]


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", wintypes.WORD),
        ("wScan", wintypes.WORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ULONG_PTR),
    ]


class HARDWAREINPUT(ctypes.Structure):
    _fields_ = [
        ("uMsg", wintypes.DWORD),
        ("wParamL", wintypes.WORD),
        ("wParamH", wintypes.WORD),
    ]


class _INPUT_UNION(ctypes.Union):
    _fields_ = [
        ("mi", MOUSEINPUT),
        ("ki", KEYBDINPUT),
        ("hi", HARDWAREINPUT),
    ]


class INPUT(ctypes.Structure):
    _anonymous_ = ("u",)
    _fields_ = [
        ("type", wintypes.DWORD),
        ("u", _INPUT_UNION),
    ]


user32.SendInput.argtypes = [wintypes.UINT, ctypes.POINTER(INPUT), ctypes.c_int]
user32.SendInput.restype = wintypes.UINT
user32.MapVirtualKeyW.argtypes = [wintypes.UINT, wintypes.UINT]
user32.MapVirtualKeyW.restype = wintypes.UINT
user32.GetSystemMetrics.argtypes = [ctypes.c_int]
user32.GetSystemMetrics.restype = ctypes.c_int
user32.SetForegroundWindow.argtypes = [wintypes.HWND]
user32.SetForegroundWindow.restype = wintypes.BOOL
user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
user32.ShowWindow.restype = wintypes.BOOL
user32.IsIconic.argtypes = [wintypes.HWND]
user32.IsIconic.restype = wintypes.BOOL


class InputSafetyError(PermissionError):
    """Raised when input injection is attempted while disarmed / safe mode is active."""


def _send_inputs(items: list[INPUT]) -> int:
    if not items:
        return 0
    arr = (INPUT * len(items))(*items)
    sent = user32.SendInput(len(items), arr, ctypes.sizeof(INPUT))
    return int(sent)


def _virtual_screen_metrics() -> tuple[int, int, int, int]:
    vx = int(user32.GetSystemMetrics(SM_XVIRTUALSCREEN))
    vy = int(user32.GetSystemMetrics(SM_YVIRTUALSCREEN))
    vw = int(user32.GetSystemMetrics(SM_CXVIRTUALSCREEN)) or 1920
    vh = int(user32.GetSystemMetrics(SM_CYVIRTUALSCREEN)) or 1080
    return vx, vy, vw, vh


def screen_to_absolute_mouse(x: int, y: int) -> tuple[int, int]:
    """Convert virtual desktop pixel coordinates to Win32 0..65535 absolute mouse space."""
    vx, vy, vw, vh = _virtual_screen_metrics()
    norm_x = int(round((x - vx) * 65535.0 / max(1, vw - 1)))
    norm_y = int(round((y - vy) * 65535.0 / max(1, vh - 1)))
    return max(0, min(65535, norm_x)), max(0, min(65535, norm_y))


def _make_key_input(vk_name: str, key_up: bool = False) -> INPUT:
    vk = VK_MAP[vk_name]
    scan = int(user32.MapVirtualKeyW(vk, 0))
    flags = 0
    if vk_name in EXTENDED_VK_NAMES:
        flags |= KEYEVENTF_EXTENDEDKEY
    if key_up:
        flags |= KEYEVENTF_KEYUP
    inp = INPUT(type=INPUT_KEYBOARD)
    inp.ki = KEYBDINPUT(wVk=vk, wScan=scan, dwFlags=flags, time=0, dwExtraInfo=0)
    return inp


_CHAR_VK_MAP: dict[str, list[str]] = {
    " ": ["SPACE"],
    "\n": ["ENTER"],
    "\r": ["ENTER"],
    "\t": ["TAB"],
    "`": ["GRAVE"],
    "~": ["LSHIFT", "GRAVE"],
    "!": ["LSHIFT", "1"],
    "@": ["LSHIFT", "2"],
    "#": ["LSHIFT", "3"],
    "$": ["LSHIFT", "4"],
    "%": ["LSHIFT", "5"],
    "^": ["LSHIFT", "6"],
    "&": ["LSHIFT", "7"],
    "*": ["LSHIFT", "8"],
    "(": ["LSHIFT", "9"],
    ")": ["LSHIFT", "0"],
    "-": ["MINUS"],
    "_": ["LSHIFT", "MINUS"],
    "=": ["EQUAL"],
    "+": ["LSHIFT", "EQUAL"],
    "[": ["LBRACKET"],
    "{": ["LSHIFT", "LBRACKET"],
    "]": ["RBRACKET"],
    "}": ["LSHIFT", "RBRACKET"],
    "\\": ["BACKSLASH"],
    "|": ["LSHIFT", "BACKSLASH"],
    ";": ["SEMICOLON"],
    ":": ["LSHIFT", "SEMICOLON"],
    "'": ["QUOTE"],
    '"': ["LSHIFT", "QUOTE"],
    ",": ["COMMA"],
    "<": ["LSHIFT", "COMMA"],
    ".": ["PERIOD"],
    ">": ["LSHIFT", "PERIOD"],
    "/": ["SLASH"],
    "?": ["LSHIFT", "SLASH"],
}


def char_to_vk_keys(ch: str) -> list[str]:
    """Map a typed character to its US-QWERTY KeyShow overlay keycap names."""
    if not ch:
        return []
    if ch in _CHAR_VK_MAP:
        return list(_CHAR_VK_MAP[ch])
    if "a" <= ch <= "z":
        return [ch.upper()]
    if "A" <= ch <= "Z":
        return ["LSHIFT", ch]
    if "0" <= ch <= "9":
        return [ch]
    return []


def _make_unicode_inputs(ch: str) -> list[INPUT]:
    code = ord(ch)
    if code == 0x0A:  # newline -> Enter
        return [_make_key_input("ENTER", False), _make_key_input("ENTER", True)]
    if code == 0x09:  # tab
        return [_make_key_input("TAB", False), _make_key_input("TAB", True)]
    down = INPUT(type=INPUT_KEYBOARD)
    down.ki = KEYBDINPUT(wVk=0, wScan=code, dwFlags=KEYEVENTF_UNICODE, time=0, dwExtraInfo=0)
    up = INPUT(type=INPUT_KEYBOARD)
    up.ki = KEYBDINPUT(wVk=0, wScan=code, dwFlags=KEYEVENTF_UNICODE | KEYEVENTF_KEYUP, time=0, dwExtraInfo=0)
    return [down, up]


def _mouse_button_flags(button: str, down: bool) -> tuple[int, int]:
    btn = resolve_vk_name(button)
    if btn == "LMB":
        return (MOUSEEVENTF_LEFTDOWN if down else MOUSEEVENTF_LEFTUP), 0
    if btn == "RMB":
        return (MOUSEEVENTF_RIGHTDOWN if down else MOUSEEVENTF_RIGHTUP), 0
    if btn == "MMB":
        return (MOUSEEVENTF_MIDDLEDOWN if down else MOUSEEVENTF_MIDDLEUP), 0
    if btn == "X1":
        return (MOUSEEVENTF_XDOWN if down else MOUSEEVENTF_XUP), XBUTTON1
    if btn == "X2":
        return (MOUSEEVENTF_XDOWN if down else MOUSEEVENTF_XUP), XBUTTON2
    raise ValueError(f"Not a mouse button: {button!r}")


class InputController:
    """Thread-safe input injector with armed/safe mode, held-key tracking, and panic stop."""

    def __init__(
        self,
        armed: bool | None = None,
        dry_run: bool = False,
        on_key_visual: Callable[[str, list[str], float], None] | None = None,
    ) -> None:
        if armed is None:
            env_val = os.environ.get("KEYSHOW_MCP_ALLOW_INPUT", "1").strip().lower()
            armed = env_val not in ("0", "false", "no", "off")
        self._lock = threading.Lock()
        self._armed = bool(armed)
        self._dry_run = bool(dry_run)
        self._on_key_visual = on_key_visual
        self._panic_triggered = False
        self._held_keys: set[str] = set()
        self._action_count = 0

    def _notify_visual(self, event: str, keys: list[str], duration_s: float = 0.09) -> None:
        cb = self._on_key_visual
        if cb is None or not keys or self._dry_run:
            return
        try:
            cb(event, keys, duration_s)
        except Exception:
            pass

    def status(self) -> dict[str, Any]:
        with self._lock:
            return {
                "armed": self._armed,
                "dry_run": self._dry_run,
                "panic_triggered": self._panic_triggered,
                "held_keys": sorted(self._held_keys),
                "actions_executed": self._action_count,
            }

    def set_armed(self, armed: bool, clear_panic: bool = True) -> dict[str, Any]:
        with self._lock:
            self._armed = bool(armed)
            if clear_panic and armed:
                self._panic_triggered = False
        if not armed:
            self.release_all_keys()
        return self.status()

    def panic_stop(self, reason: str = "panic_hotkey") -> dict[str, Any]:
        """Immediately disarm all input injection and release every held key."""
        with self._lock:
            self._armed = False
            self._panic_triggered = True
        released = self.release_all_keys()
        return {"ok": True, "reason": reason, "released_keys": released, **self.status()}

    def _require_armed(self) -> None:
        with self._lock:
            if not self._armed:
                if self._panic_triggered:
                    raise InputSafetyError(
                        "Input injection blocked by panic stop. Call input_safety(armed=True) to re-arm."
                    )
                raise InputSafetyError(
                    "Input injection is currently disarmed (safe mode). Call input_safety(armed=True) to enable."
                )

    def _dispatch(self, items: list[INPUT]) -> int:
        with self._lock:
            self._action_count += 1
            dry = self._dry_run
        if dry:
            return len(items)
        return _send_inputs(items)

    # ------------------------------------------------------------------
    # Keyboard Actions
    # ------------------------------------------------------------------
    def key_down(self, key: str) -> dict[str, Any]:
        self._require_armed()
        vk_name = resolve_vk_name(key)
        if vk_name in MOUSE_VK_NAMES:
            flags, mdata = _mouse_button_flags(vk_name, down=True)
            inp = INPUT(type=INPUT_MOUSE)
            inp.mi = MOUSEINPUT(dx=0, dy=0, mouseData=mdata, dwFlags=flags, time=0, dwExtraInfo=0)
            self._dispatch([inp])
        else:
            self._dispatch([_make_key_input(vk_name, key_up=False)])
        with self._lock:
            self._held_keys.add(vk_name)
        self._notify_visual("down", [vk_name], 0.0)
        return {"ok": True, "action": "key_down", "key": vk_name}

    def key_up(self, key: str) -> dict[str, Any]:
        vk_name = resolve_vk_name(key)
        if vk_name in MOUSE_VK_NAMES:
            flags, mdata = _mouse_button_flags(vk_name, down=False)
            inp = INPUT(type=INPUT_MOUSE)
            inp.mi = MOUSEINPUT(dx=0, dy=0, mouseData=mdata, dwFlags=flags, time=0, dwExtraInfo=0)
            self._dispatch([inp])
        else:
            self._dispatch([_make_key_input(vk_name, key_up=True)])
        with self._lock:
            self._held_keys.discard(vk_name)
        self._notify_visual("up", [vk_name], 0.0)
        return {"ok": True, "action": "key_up", "key": vk_name}

    def press_key(self, key: str, hold_ms: int = 35, count: int = 1, gap_ms: int = 40) -> dict[str, Any]:
        self._require_armed()
        vk_name = resolve_vk_name(key)
        hold_s = max(0.0, min(5.0, hold_ms / 1000.0))
        gap_s = max(0.0, min(2.0, gap_ms / 1000.0))
        n = max(1, min(50, int(count)))
        for i in range(n):
            self.key_down(vk_name)
            if hold_s > 0:
                time.sleep(hold_s)
            self.key_up(vk_name)
            if i + 1 < n and gap_s > 0:
                time.sleep(gap_s)
        return {"ok": True, "action": "press_key", "key": vk_name, "count": n}

    def hotkey(self, combo: str | list[str], hold_ms: int = 45) -> dict[str, Any]:
        self._require_armed()
        keys = parse_combo(combo)
        hold_s = max(0.0, min(5.0, hold_ms / 1000.0))
        pressed: list[str] = []
        try:
            for k in keys:
                self.key_down(k)
                pressed.append(k)
                time.sleep(0.012)
            if hold_s > 0:
                time.sleep(hold_s)
        finally:
            for k in reversed(pressed):
                self.key_up(k)
                time.sleep(0.008)
        return {"ok": True, "action": "hotkey", "keys": keys}

    def type_text(self, text: str, interval_ms: int = 10) -> dict[str, Any]:
        self._require_armed()
        delay = max(0.0, min(0.5, interval_ms / 1000.0))
        if delay <= 0:
            batch: list[INPUT] = []
            seen_vks: list[str] = []
            for ch in text:
                batch.extend(_make_unicode_inputs(ch))
                for vk in char_to_vk_keys(ch):
                    if vk not in seen_vks:
                        seen_vks.append(vk)
            self._dispatch(batch)
            if seen_vks:
                self._notify_visual("pulse", seen_vks, 0.12)
        else:
            pulse_s = max(0.05, min(0.16, delay * 0.85))
            for ch in text:
                self._require_armed()
                vks = char_to_vk_keys(ch)
                if vks:
                    self._notify_visual("pulse", vks, pulse_s)
                self._dispatch(_make_unicode_inputs(ch))
                time.sleep(delay)
        return {"ok": True, "action": "type_text", "length": len(text)}

    def release_all_keys(self) -> list[str]:
        with self._lock:
            keys = list(self._held_keys)
            self._held_keys.clear()
        for k in keys:
            try:
                self.key_up(k)
            except Exception:
                pass
        return keys

    # ------------------------------------------------------------------
    # Mouse Actions
    # ------------------------------------------------------------------
    def move_mouse(
        self,
        x: int,
        y: int,
        relative: bool = False,
        smooth_steps: int = 1,
        duration_ms: int = 0,
    ) -> dict[str, Any]:
        self._require_armed()
        steps = max(1, min(120, int(smooth_steps)))
        dur_s = max(0.0, min(3.0, duration_ms / 1000.0))

        if relative:
            rem_x, rem_y = float(x), float(y)
            acc_x, acc_y = 0.0, 0.0
            for i in range(steps):
                step_x = rem_x / steps
                step_y = rem_y / steps
                acc_x += step_x
                acc_y += step_y
                ix, iy = int(round(acc_x)), int(round(acc_y))
                acc_x -= ix
                acc_y -= iy
                inp = INPUT(type=INPUT_MOUSE)
                inp.mi = MOUSEINPUT(dx=ix, dy=iy, mouseData=0, dwFlags=MOUSEEVENTF_MOVE, time=0, dwExtraInfo=0)
                self._dispatch([inp])
                if dur_s > 0 and i + 1 < steps:
                    time.sleep(dur_s / steps)
            return {"ok": True, "action": "move_mouse", "relative": True, "dx": x, "dy": y}

        if steps > 1:
            from .input_tracker import get_cursor_pos

            sx, sy = get_cursor_pos()
            for i in range(1, steps + 1):
                t = i / steps
                cx = int(round(sx + (x - sx) * t))
                cy = int(round(sy + (y - sy) * t))
                ax, ay = screen_to_absolute_mouse(cx, cy)
                inp = INPUT(type=INPUT_MOUSE)
                inp.mi = MOUSEINPUT(
                    dx=ax,
                    dy=ay,
                    mouseData=0,
                    dwFlags=MOUSEEVENTF_MOVE | MOUSEEVENTF_ABSOLUTE | MOUSEEVENTF_VIRTUALDESK,
                    time=0,
                    dwExtraInfo=0,
                )
                self._dispatch([inp])
                if dur_s > 0 and i < steps:
                    time.sleep(dur_s / steps)
        else:
            ax, ay = screen_to_absolute_mouse(x, y)
            inp = INPUT(type=INPUT_MOUSE)
            inp.mi = MOUSEINPUT(
                dx=ax,
                dy=ay,
                mouseData=0,
                dwFlags=MOUSEEVENTF_MOVE | MOUSEEVENTF_ABSOLUTE | MOUSEEVENTF_VIRTUALDESK,
                time=0,
                dwExtraInfo=0,
            )
            self._dispatch([inp])
        return {"ok": True, "action": "move_mouse", "relative": False, "x": x, "y": y}

    def mouse_click(
        self,
        button: str = "LMB",
        x: int | None = None,
        y: int | None = None,
        clicks: int = 1,
        hold_ms: int = 25,
    ) -> dict[str, Any]:
        self._require_armed()
        btn = resolve_vk_name(button)
        if btn not in MOUSE_VK_NAMES:
            raise ValueError(f"Expected mouse button (LMB/RMB/MMB/X1/X2), got {button!r}")
        if x is not None and y is not None:
            self.move_mouse(int(x), int(y), relative=False)
            time.sleep(0.015)
        n = max(1, min(10, int(clicks)))
        hold_s = max(0.0, min(2.0, hold_ms / 1000.0))
        for i in range(n):
            self.key_down(btn)
            if hold_s > 0:
                time.sleep(hold_s)
            self.key_up(btn)
            if i + 1 < n:
                time.sleep(0.05)
        return {"ok": True, "action": "mouse_click", "button": btn, "x": x, "y": y, "clicks": n}

    def mouse_drag(
        self,
        start_x: int,
        start_y: int,
        end_x: int,
        end_y: int,
        button: str = "LMB",
        duration_ms: int = 250,
    ) -> dict[str, Any]:
        self._require_armed()
        btn = resolve_vk_name(button)
        self.move_mouse(int(start_x), int(start_y), relative=False)
        time.sleep(0.02)
        self.key_down(btn)
        try:
            self.move_mouse(int(end_x), int(end_y), relative=False, smooth_steps=20, duration_ms=duration_ms)
            time.sleep(0.02)
        finally:
            self.key_up(btn)
        return {
            "ok": True,
            "action": "mouse_drag",
            "button": btn,
            "start": [start_x, start_y],
            "end": [end_x, end_y],
        }

    def mouse_scroll(self, clicks: int, horizontal: bool = False) -> dict[str, Any]:
        self._require_armed()
        delta = int(clicks) * 120
        flag = MOUSEEVENTF_HWHEEL if horizontal else MOUSEEVENTF_WHEEL
        inp = INPUT(type=INPUT_MOUSE)
        inp.mi = MOUSEINPUT(
            dx=0,
            dy=0,
            mouseData=ctypes.c_uint32(delta).value,
            dwFlags=flag,
            time=0,
            dwExtraInfo=0,
        )
        self._dispatch([inp])
        return {"ok": True, "action": "mouse_scroll", "clicks": clicks, "horizontal": horizontal}

    # ------------------------------------------------------------------
    # Window Focus Helper
    # ------------------------------------------------------------------
    def focus_window(self, title_substring: str) -> dict[str, Any]:
        self._require_armed()
        matches = list_windows(filter_text=title_substring, limit=5)
        if not matches:
            return {"ok": False, "error": f"No visible window matching {title_substring!r}."}
        win = matches[0]
        hwnd = int(win["hwnd"])
        if not self._dry_run:
            if user32.IsIconic(hwnd):
                user32.ShowWindow(hwnd, SW_RESTORE)
            user32.SetForegroundWindow(hwnd)
        return {"ok": True, "focused": win}
