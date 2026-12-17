"""Global keyboard & mouse input hook engine for KeyShow MCP (Win32 ctypes).

Forked from KeyShow (GPL-3.0) and upgraded into a full input-hook telemetry & trigger engine:
  - Non-blocking Win32 Raw Input (WM_INPUT + RIDEV_INPUTSINK) capturing global keyboard & mouse
    events even over borderless games or locked-cursor 3D viewports
  - Zero-latency GetAsyncKeyState / GetKeyState state queries (100% compatible with KeyShow overlay)
  - Thread-safe event ring buffer (key down/up, mouse button down/up, scroll wheel, raw delta bursts)
  - Live streaming telemetry: KPM/APM, click counters, mouse travel distance, idle time
  - Foreground window title, HWND, PID, and bounds inspection
  - Hotkey / combo trigger subscriptions (e.g. CTRL+SHIFT+F13 -> OBS scene switch or panic kill-switch)
"""

from __future__ import annotations

from collections import deque
import ctypes
from ctypes import wintypes
from dataclasses import asdict, dataclass
import math
import threading
import time
from typing import Any, Callable

from .layouts import VK_MAP, parse_combo, vk_from_raw_keyboard

user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

LRESULT = ctypes.c_ssize_t
WPARAM = ctypes.c_size_t
LPARAM = ctypes.c_ssize_t
HCURSOR = wintypes.HANDLE
HICON = wintypes.HANDLE
HBRUSH = wintypes.HANDLE

WM_INPUT = 0x00FF
WM_DESTROY = 0x0002
WM_CLOSE = 0x0010

HWND_MESSAGE = wintypes.HWND(-3)

RID_INPUT = 0x10000003
RIDEV_INPUTSINK = 0x00000100
RIM_TYPEMOUSE = 0
RIM_TYPEKEYBOARD = 1

# Raw mouse button bitmasks
RI_MOUSE_LEFT_BUTTON_DOWN = 0x0001
RI_MOUSE_LEFT_BUTTON_UP = 0x0002
RI_MOUSE_RIGHT_BUTTON_DOWN = 0x0004
RI_MOUSE_RIGHT_BUTTON_UP = 0x0008
RI_MOUSE_MIDDLE_BUTTON_DOWN = 0x0010
RI_MOUSE_MIDDLE_BUTTON_UP = 0x0020
RI_MOUSE_BUTTON_4_DOWN = 0x0040
RI_MOUSE_BUTTON_4_UP = 0x0080
RI_MOUSE_BUTTON_5_DOWN = 0x0100
RI_MOUSE_BUTTON_5_UP = 0x0200
RI_MOUSE_WHEEL = 0x0400
RI_MOUSE_HWHEEL = 0x0800

RI_KEY_BREAK = 0x01
RI_KEY_E0 = 0x02

_RAW_MOUSE_BUTTON_EVENTS: tuple[tuple[int, str, str], ...] = (
    (RI_MOUSE_LEFT_BUTTON_DOWN, "LMB", "mouse_down"),
    (RI_MOUSE_LEFT_BUTTON_UP, "LMB", "mouse_up"),
    (RI_MOUSE_RIGHT_BUTTON_DOWN, "RMB", "mouse_down"),
    (RI_MOUSE_RIGHT_BUTTON_UP, "RMB", "mouse_up"),
    (RI_MOUSE_MIDDLE_BUTTON_DOWN, "MMB", "mouse_down"),
    (RI_MOUSE_MIDDLE_BUTTON_UP, "MMB", "mouse_up"),
    (RI_MOUSE_BUTTON_4_DOWN, "X1", "mouse_down"),
    (RI_MOUSE_BUTTON_4_UP, "X1", "mouse_up"),
    (RI_MOUSE_BUTTON_5_DOWN, "X2", "mouse_down"),
    (RI_MOUSE_BUTTON_5_UP, "X2", "mouse_up"),
)

WNDPROC = ctypes.WINFUNCTYPE(LRESULT, wintypes.HWND, wintypes.UINT, WPARAM, LPARAM)


class POINT(ctypes.Structure):
    _fields_ = [("x", wintypes.LONG), ("y", wintypes.LONG)]


class RECT(ctypes.Structure):
    _fields_ = [
        ("left", wintypes.LONG),
        ("top", wintypes.LONG),
        ("right", wintypes.LONG),
        ("bottom", wintypes.LONG),
    ]


class WNDCLASSEXW(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.UINT),
        ("style", wintypes.UINT),
        ("lpfnWndProc", WNDPROC),
        ("cbClsExtra", ctypes.c_int),
        ("cbWndExtra", ctypes.c_int),
        ("hInstance", wintypes.HINSTANCE),
        ("hIcon", HICON),
        ("hCursor", HCURSOR),
        ("hbrBackground", HBRUSH),
        ("lpszMenuName", wintypes.LPCWSTR),
        ("lpszClassName", wintypes.LPCWSTR),
        ("hIconSm", HICON),
    ]


class RAWINPUTDEVICE(ctypes.Structure):
    _fields_ = [
        ("usUsagePage", wintypes.USHORT),
        ("usUsage", wintypes.USHORT),
        ("dwFlags", wintypes.DWORD),
        ("hwndTarget", wintypes.HWND),
    ]


class RAWINPUTHEADER(ctypes.Structure):
    _fields_ = [
        ("dwType", wintypes.DWORD),
        ("dwSize", wintypes.DWORD),
        ("hDevice", wintypes.HANDLE),
        ("wParam", WPARAM),
    ]


class _RAWMOUSE_BUTTONS(ctypes.Structure):
    _fields_ = [
        ("usButtonFlags", wintypes.USHORT),
        ("usButtonData", wintypes.USHORT),
    ]


class _RAWMOUSE_UNION(ctypes.Union):
    _fields_ = [
        ("ulButtons", wintypes.ULONG),
        ("buttons", _RAWMOUSE_BUTTONS),
    ]


class RAWMOUSE(ctypes.Structure):
    _anonymous_ = ("u",)
    _fields_ = [
        ("usFlags", wintypes.USHORT),
        ("u", _RAWMOUSE_UNION),
        ("ulRawButtons", wintypes.ULONG),
        ("lLastX", wintypes.LONG),
        ("lLastY", wintypes.LONG),
        ("ulExtraInformation", wintypes.ULONG),
    ]


class RAWKEYBOARD(ctypes.Structure):
    _fields_ = [
        ("MakeCode", wintypes.USHORT),
        ("Flags", wintypes.USHORT),
        ("Reserved", wintypes.USHORT),
        ("VKey", wintypes.USHORT),
        ("Message", wintypes.UINT),
        ("ExtraInformation", wintypes.ULONG),
    ]


class _RAWINPUT_DATA(ctypes.Union):
    _fields_ = [
        ("mouse", RAWMOUSE),
        ("keyboard", RAWKEYBOARD),
    ]


class RAWINPUT(ctypes.Structure):
    _fields_ = [
        ("header", RAWINPUTHEADER),
        ("data", _RAWINPUT_DATA),
    ]


# Explicit Win32 signatures for 64-bit safety
kernel32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
kernel32.GetModuleHandleW.restype = wintypes.HMODULE

user32.DefWindowProcW.argtypes = [wintypes.HWND, wintypes.UINT, WPARAM, LPARAM]
user32.DefWindowProcW.restype = LRESULT

user32.RegisterClassExW.argtypes = [ctypes.POINTER(WNDCLASSEXW)]
user32.RegisterClassExW.restype = wintypes.ATOM

user32.CreateWindowExW.argtypes = [
    wintypes.DWORD, wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.DWORD,
    ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
    wintypes.HWND, wintypes.HMENU, wintypes.HINSTANCE, wintypes.LPVOID,
]
user32.CreateWindowExW.restype = wintypes.HWND

user32.DestroyWindow.argtypes = [wintypes.HWND]
user32.DestroyWindow.restype = wintypes.BOOL

user32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, WPARAM, LPARAM]
user32.PostMessageW.restype = wintypes.BOOL

user32.GetMessageW.argtypes = [ctypes.POINTER(wintypes.MSG), wintypes.HWND, wintypes.UINT, wintypes.UINT]
user32.GetMessageW.restype = wintypes.BOOL

user32.TranslateMessage.argtypes = [ctypes.POINTER(wintypes.MSG)]
user32.TranslateMessage.restype = wintypes.BOOL

user32.DispatchMessageW.argtypes = [ctypes.POINTER(wintypes.MSG)]
user32.DispatchMessageW.restype = LRESULT

user32.RegisterRawInputDevices.argtypes = [ctypes.POINTER(RAWINPUTDEVICE), wintypes.UINT, wintypes.UINT]
user32.RegisterRawInputDevices.restype = wintypes.BOOL

user32.GetRawInputData.argtypes = [
    wintypes.HANDLE, wintypes.UINT, wintypes.LPVOID, ctypes.POINTER(wintypes.UINT), wintypes.UINT,
]
user32.GetRawInputData.restype = wintypes.UINT

user32.GetAsyncKeyState.argtypes = [ctypes.c_int]
user32.GetAsyncKeyState.restype = ctypes.c_short

user32.GetKeyState.argtypes = [ctypes.c_int]
user32.GetKeyState.restype = ctypes.c_short

user32.GetCursorPos.argtypes = [ctypes.POINTER(POINT)]
user32.GetCursorPos.restype = wintypes.BOOL

user32.GetForegroundWindow.argtypes = []
user32.GetForegroundWindow.restype = wintypes.HWND

user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
user32.GetWindowTextLengthW.restype = ctypes.c_int

user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
user32.GetWindowTextW.restype = ctypes.c_int

user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(RECT)]
user32.GetWindowRect.restype = wintypes.BOOL

user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
user32.GetWindowThreadProcessId.restype = wintypes.DWORD


def is_vk_pressed(vk: int) -> bool:
    return bool(user32.GetAsyncKeyState(vk) & 0x8000)


def is_vk_toggled(vk: int) -> bool:
    return bool(user32.GetKeyState(vk) & 0x0001)


def get_cursor_pos() -> tuple[int, int]:
    pt = POINT()
    if user32.GetCursorPos(ctypes.byref(pt)):
        return int(pt.x), int(pt.y)
    return 0, 0


def get_foreground_window_info() -> dict[str, Any]:
    """Return title, hwnd, pid, and screen bounding box of the active foreground window."""
    hwnd = user32.GetForegroundWindow()
    if not hwnd:
        return {"hwnd": 0, "title": "", "pid": 0, "rect": None}

    length = user32.GetWindowTextLengthW(hwnd)
    title = ""
    if length > 0:
        buf = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buf, length + 1)
        title = buf.value

    pid = wintypes.DWORD(0)
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))

    rect_dict = None
    rc = RECT()
    if user32.GetWindowRect(hwnd, ctypes.byref(rc)):
        rect_dict = {
            "x": int(rc.left),
            "y": int(rc.top),
            "width": int(rc.right - rc.left),
            "height": int(rc.bottom - rc.top),
        }

    return {
        "hwnd": int(hwnd),
        "title": title,
        "pid": int(pid.value),
        "rect": rect_dict,
    }


@dataclass(frozen=True)
class InputEvent:
    seq: int
    timestamp: float
    kind: str  # "key_down" | "key_up" | "mouse_down" | "mouse_up" | "wheel" | "hwheel"
    key: str | None = None
    delta: int = 0
    cursor_x: int = 0
    cursor_y: int = 0

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class HotkeyTrigger:
    trigger_id: str
    combo: tuple[str, ...]
    callback: Callable[[str, tuple[str, ...]], None]
    cooldown_s: float = 0.25
    last_fired: float = 0.0
    description: str = ""
    fire_count: int = 0


class InputTracker:
    """Thread-safe global input hook combining Win32 Raw Input, GetAsyncKeyState, telemetry & triggers."""

    def __init__(self, max_events: int = 2000, start_hook: bool = True) -> None:
        self._lock = threading.Lock()
        self._raw_dx = 0
        self._raw_dy = 0
        self._raw_active = False
        self._scroll_up_ts = 0.0
        self._scroll_down_ts = 0.0
        self._main_enter_down = False
        self._num_enter_down = False

        # Event ring buffer & streaming metrics
        self._events: deque[InputEvent] = deque(maxlen=max_events)
        self._event_seq = 0
        self._pressed_keys: set[str] = set()
        self._key_down_times: deque[float] = deque(maxlen=4096)
        self._mouse_click_times: deque[float] = deque(maxlen=4096)
        self._total_key_presses = 0
        self._total_mouse_clicks = 0
        self._total_scroll_ticks = 0
        self._total_mouse_distance = 0.0
        self._started_at = time.time()
        self._last_activity_wall = self._started_at

        # Hotkey triggers & global event listeners
        self._triggers: dict[str, HotkeyTrigger] = {}
        self._event_listeners: list[Callable[[InputEvent], None]] = []

        self._last_cursor = get_cursor_pos()
        self._hwnd: wintypes.HWND | None = None
        self._wndproc_ref = WNDPROC(self._wnd_proc)
        self._thread: threading.Thread | None = None
        if start_hook:
            self._thread = threading.Thread(
                target=self._run_raw_loop,
                name="KeyShowMCPRawInput",
                daemon=True,
            )
            self._thread.start()

    # ------------------------------------------------------------------
    # Win32 Raw Input Message Loop
    # ------------------------------------------------------------------
    def _wnd_proc(self, hwnd: int, msg: int, wparam: int, lparam: int) -> int:
        if msg == WM_INPUT:
            self._handle_raw_input(lparam)
            return 0
        if msg == WM_CLOSE:
            user32.DestroyWindow(hwnd)
            return 0
        if msg == WM_DESTROY:
            user32.PostQuitMessage(0)
            return 0
        return user32.DefWindowProcW(hwnd, msg, wparam, lparam)

    def _record_event_locked(
        self,
        kind: str,
        key: str | None = None,
        delta: int = 0,
        cursor: tuple[int, int] | None = None,
    ) -> InputEvent:
        now_wall = time.time()
        self._event_seq += 1
        self._last_activity_wall = now_wall
        cx, cy = cursor if cursor is not None else get_cursor_pos()
        ev = InputEvent(
            seq=self._event_seq,
            timestamp=round(now_wall, 4),
            kind=kind,
            key=key,
            delta=delta,
            cursor_x=cx,
            cursor_y=cy,
        )
        self._events.append(ev)
        if kind == "key_down":
            self._total_key_presses += 1
            self._key_down_times.append(now_wall)
        elif kind == "mouse_down":
            self._total_mouse_clicks += 1
            self._mouse_click_times.append(now_wall)
        elif kind in ("wheel", "hwheel"):
            self._total_scroll_ticks += 1
        return ev

    def _dispatch_callbacks(
        self,
        events: list[InputEvent],
        fired_triggers: list[tuple[HotkeyTrigger, tuple[str, ...]]],
    ) -> None:
        listeners = list(self._event_listeners)
        for ev in events:
            for cb in listeners:
                try:
                    cb(ev)
                except Exception:
                    pass
        for trig, combo in fired_triggers:
            try:
                trig.callback(trig.trigger_id, combo)
            except Exception:
                pass

    def _check_triggers_locked(self, newly_pressed_key: str, now_mono: float) -> list[tuple[HotkeyTrigger, tuple[str, ...]]]:
        fired: list[tuple[HotkeyTrigger, tuple[str, ...]]] = []
        for trig in self._triggers.values():
            if newly_pressed_key not in trig.combo:
                continue
            if now_mono - trig.last_fired < trig.cooldown_s:
                continue
            if all(k in self._pressed_keys for k in trig.combo):
                trig.last_fired = now_mono
                trig.fire_count += 1
                fired.append((trig, trig.combo))
        return fired

    def inject_synthetic_event(self, kind: str, key: str | None = None, delta: int = 0) -> InputEvent:
        """Record an input event programmatically (useful for testing & virtual triggers)."""
        now_mono = time.perf_counter()
        fired: list[tuple[HotkeyTrigger, tuple[str, ...]]] = []
        with self._lock:
            if kind in ("key_down", "mouse_down") and key:
                already_down = key in self._pressed_keys
                self._pressed_keys.add(key)
                ev = self._record_event_locked(kind, key=key, delta=delta)
                if not already_down:
                    fired = self._check_triggers_locked(key, now_mono)
            elif kind in ("key_up", "mouse_up") and key:
                self._pressed_keys.discard(key)
                ev = self._record_event_locked(kind, key=key, delta=delta)
            else:
                ev = self._record_event_locked(kind, key=key, delta=delta)
        self._dispatch_callbacks([ev], fired)
        return ev

    def _handle_raw_input(self, lparam: int) -> None:
        hraw = ctypes.c_void_p(lparam & 0xFFFFFFFFFFFFFFFF)
        size = wintypes.UINT(0)
        hdr_size = ctypes.sizeof(RAWINPUTHEADER)
        if user32.GetRawInputData(hraw, RID_INPUT, None, ctypes.byref(size), hdr_size) != 0:
            return
        if size.value == 0 or size.value > 1024:
            return

        buf = (ctypes.c_ubyte * size.value)()
        if user32.GetRawInputData(hraw, RID_INPUT, buf, ctypes.byref(size), hdr_size) != size.value:
            return

        raw = ctypes.cast(buf, ctypes.POINTER(RAWINPUT)).contents
        emitted: list[InputEvent] = []
        fired: list[tuple[HotkeyTrigger, tuple[str, ...]]] = []
        now_mono = time.perf_counter()

        if raw.header.dwType == RIM_TYPEMOUSE:
            m = raw.data.mouse
            dx = int(m.lLastX)
            dy = int(m.lLastY)
            bflags = int(m.buttons.usButtonFlags)
            wheel_delta = 0
            hwheel_delta = 0
            if bflags & RI_MOUSE_WHEEL:
                wheel_delta = ctypes.c_short(m.buttons.usButtonData).value
            if bflags & RI_MOUSE_HWHEEL:
                hwheel_delta = ctypes.c_short(m.buttons.usButtonData).value

            cursor = get_cursor_pos() if bflags else None
            with self._lock:
                self._raw_active = True
                if dx or dy:
                    self._raw_dx += dx
                    self._raw_dy += dy
                    self._total_mouse_distance += math.hypot(dx, dy)
                    self._last_activity_wall = time.time()

                for mask, btn_name, ev_kind in _RAW_MOUSE_BUTTON_EVENTS:
                    if bflags & mask:
                        if ev_kind == "mouse_down":
                            was_down = btn_name in self._pressed_keys
                            self._pressed_keys.add(btn_name)
                            emitted.append(self._record_event_locked("mouse_down", key=btn_name, cursor=cursor))
                            if not was_down:
                                fired.extend(self._check_triggers_locked(btn_name, now_mono))
                        else:
                            self._pressed_keys.discard(btn_name)
                            emitted.append(self._record_event_locked("mouse_up", key=btn_name, cursor=cursor))

                if wheel_delta > 0:
                    self._scroll_up_ts = now_mono
                    emitted.append(self._record_event_locked("wheel", key="SCROLL_UP", delta=wheel_delta, cursor=cursor))
                elif wheel_delta < 0:
                    self._scroll_down_ts = now_mono
                    emitted.append(self._record_event_locked("wheel", key="SCROLL_DOWN", delta=wheel_delta, cursor=cursor))
                if hwheel_delta != 0:
                    emitted.append(self._record_event_locked("hwheel", key="HSCROLL", delta=hwheel_delta, cursor=cursor))

        elif raw.header.dwType == RIM_TYPEKEYBOARD:
            kb = raw.data.keyboard
            is_up = bool(kb.Flags & RI_KEY_BREAK)
            is_e0 = bool(kb.Flags & RI_KEY_E0)
            vk_name = vk_from_raw_keyboard(int(kb.VKey), int(kb.MakeCode), int(kb.Flags))

            with self._lock:
                self._raw_active = True
                if kb.VKey == 0x0D:  # VK_RETURN
                    if is_e0:
                        self._num_enter_down = not is_up
                    else:
                        self._main_enter_down = not is_up

                if vk_name is not None:
                    if is_up:
                        if vk_name in self._pressed_keys:
                            self._pressed_keys.discard(vk_name)
                            emitted.append(self._record_event_locked("key_up", key=vk_name))
                    else:
                        is_repeat = vk_name in self._pressed_keys
                        self._pressed_keys.add(vk_name)
                        if not is_repeat:
                            emitted.append(self._record_event_locked("key_down", key=vk_name))
                            fired.extend(self._check_triggers_locked(vk_name, now_mono))

        if emitted or fired:
            self._dispatch_callbacks(emitted, fired)

    def _run_raw_loop(self) -> None:
        try:
            hinst = kernel32.GetModuleHandleW(None)
            cls_name = f"KeyShowMCPRawInputWnd_{id(self)}"
            wc = WNDCLASSEXW()
            wc.cbSize = ctypes.sizeof(WNDCLASSEXW)
            wc.lpfnWndProc = self._wndproc_ref
            wc.hInstance = hinst
            wc.lpszClassName = cls_name

            if not user32.RegisterClassExW(ctypes.byref(wc)):
                return

            hwnd = user32.CreateWindowExW(
                0, cls_name, "KeyShowMCPRawInput", 0,
                0, 0, 0, 0,
                HWND_MESSAGE, None, hinst, None,
            )
            if not hwnd:
                return
            self._hwnd = hwnd

            devices = (RAWINPUTDEVICE * 2)(
                RAWINPUTDEVICE(0x01, 0x02, RIDEV_INPUTSINK, hwnd),  # Mouse
                RAWINPUTDEVICE(0x01, 0x06, RIDEV_INPUTSINK, hwnd),  # Keyboard
            )
            if not user32.RegisterRawInputDevices(devices, 2, ctypes.sizeof(RAWINPUTDEVICE)):
                user32.DestroyWindow(hwnd)
                self._hwnd = None
                return

            msg = wintypes.MSG()
            while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
                user32.TranslateMessage(ctypes.byref(msg))
                user32.DispatchMessageW(ctypes.byref(msg))
        except Exception:
            return

    def stop(self) -> None:
        hwnd = self._hwnd
        self._hwnd = None
        if hwnd:
            try:
                user32.PostMessageW(hwnd, WM_CLOSE, 0, 0)
            except Exception:
                pass

    # ------------------------------------------------------------------
    # KeyShow Overlay Compatibility API
    # ------------------------------------------------------------------
    def is_key_pressed(self, vk_name: str) -> bool:
        vk = VK_MAP[vk_name]
        pressed = is_vk_pressed(vk)
        if vk_name in ("ENTER", "NUM_ENTER"):
            if not pressed:
                with self._lock:
                    self._main_enter_down = False
                    self._num_enter_down = False
                return False
            with self._lock:
                if self._raw_active and (self._main_enter_down or self._num_enter_down):
                    return self._num_enter_down if vk_name == "NUM_ENTER" else self._main_enter_down
            return vk_name == "ENTER"
        return pressed

    def consume_mouse_delta(self) -> tuple[float, float]:
        """Return accumulated mouse movement (dx, dy) since last poll."""
        cur = get_cursor_pos()
        cursor_dx = cur[0] - self._last_cursor[0]
        cursor_dy = cur[1] - self._last_cursor[1]
        self._last_cursor = cur

        with self._lock:
            raw_dx = self._raw_dx
            raw_dy = self._raw_dy
            self._raw_dx = 0
            self._raw_dy = 0
            raw_active = self._raw_active

        if raw_active and (raw_dx != 0 or raw_dy != 0):
            return float(raw_dx), float(raw_dy)
        return float(cursor_dx), float(cursor_dy)

    def get_scroll_timestamps(self) -> tuple[float, float]:
        with self._lock:
            return self._scroll_up_ts, self._scroll_down_ts

    def get_lock_leds(self) -> tuple[bool, bool, bool]:
        return (
            is_vk_toggled(VK_MAP["NUMLOCK"]),
            is_vk_toggled(VK_MAP["CAPS"]),
            is_vk_toggled(VK_MAP["SCROLL"]),
        )

    # ------------------------------------------------------------------
    # MCP Telemetry, Event Buffer & Trigger API
    # ------------------------------------------------------------------
    def add_event_listener(self, callback: Callable[[InputEvent], None]) -> None:
        self._event_listeners.append(callback)

    def register_trigger(
        self,
        trigger_id: str,
        combo: str | list[str],
        callback: Callable[[str, tuple[str, ...]], None],
        cooldown_s: float = 0.25,
        description: str = "",
    ) -> dict[str, Any]:
        parsed = tuple(parse_combo(combo))
        trig = HotkeyTrigger(
            trigger_id=trigger_id,
            combo=parsed,
            callback=callback,
            cooldown_s=max(0.0, float(cooldown_s)),
            description=description,
        )
        with self._lock:
            self._triggers[trigger_id] = trig
        return {
            "trigger_id": trigger_id,
            "combo": list(parsed),
            "cooldown_s": trig.cooldown_s,
            "description": description,
        }

    def unregister_trigger(self, trigger_id: str) -> bool:
        with self._lock:
            return self._triggers.pop(trigger_id, None) is not None

    def list_triggers(self) -> list[dict[str, Any]]:
        with self._lock:
            return [
                {
                    "trigger_id": t.trigger_id,
                    "combo": list(t.combo),
                    "cooldown_s": t.cooldown_s,
                    "description": t.description,
                    "fire_count": t.fire_count,
                }
                for t in self._triggers.values()
            ]

    def get_pressed_keys(self) -> list[str]:
        """Return currently held keys/mouse buttons using live GetAsyncKeyState + Raw Input."""
        pressed: list[str] = []
        for name in VK_MAP:
            if name == "NUM_ENTER":
                if self.is_key_pressed("NUM_ENTER"):
                    pressed.append("NUM_ENTER")
            elif name == "ENTER":
                if self.is_key_pressed("ENTER"):
                    pressed.append("ENTER")
            elif is_vk_pressed(VK_MAP[name]):
                pressed.append(name)
        return pressed

    def get_live_state(self) -> dict[str, Any]:
        """Full live input snapshot for MCP tools."""
        cx, cy = get_cursor_pos()
        num, caps, scrl = self.get_lock_leds()
        with self._lock:
            raw_active = self._raw_active
            idle_s = round(max(0.0, time.time() - self._last_activity_wall), 2)
            event_seq = self._event_seq
        return {
            "raw_input_active": raw_active,
            "pressed_keys": self.get_pressed_keys(),
            "cursor": {"x": cx, "y": cy},
            "lock_leds": {"num_lock": num, "caps_lock": caps, "scroll_lock": scrl},
            "idle_seconds": idle_s,
            "last_event_seq": event_seq,
            "foreground_window": get_foreground_window_info(),
        }

    def get_recent_events(
        self,
        limit: int = 50,
        since_seq: int = 0,
        kinds: list[str] | None = None,
    ) -> list[dict[str, Any]]:
        """Read recent input events from the ring buffer."""
        kind_set = set(kinds) if kinds else None
        with self._lock:
            items = [
                ev.to_dict()
                for ev in self._events
                if ev.seq > since_seq and (kind_set is None or ev.kind in kind_set)
            ]
        if limit > 0:
            items = items[-limit:]
        return items

    def get_metrics(self, window_seconds: float = 60.0) -> dict[str, Any]:
        """Compute live streaming input stats (KPM, APM, clicks, mouse distance, idle time)."""
        now = time.time()
        window = max(1.0, float(window_seconds))
        cutoff = now - window
        with self._lock:
            recent_keys = sum(1 for ts in self._key_down_times if ts >= cutoff)
            recent_clicks = sum(1 for ts in self._mouse_click_times if ts >= cutoff)
            scale = 60.0 / window
            kpm = round(recent_keys * scale, 1)
            cpm = round(recent_clicks * scale, 1)
            apm = round((recent_keys + recent_clicks) * scale, 1)
            uptime_s = round(max(0.0, now - self._started_at), 1)
            idle_s = round(max(0.0, now - self._last_activity_wall), 2)
            return {
                "window_seconds": window,
                "kpm": kpm,
                "cpm": cpm,
                "apm": apm,
                "total_key_presses": self._total_key_presses,
                "total_mouse_clicks": self._total_mouse_clicks,
                "total_scroll_ticks": self._total_scroll_ticks,
                "total_mouse_distance_px": round(self._total_mouse_distance, 1),
                "idle_seconds": idle_s,
                "uptime_seconds": uptime_s,
                "buffered_events": len(self._events),
                "raw_input_active": self._raw_active,
            }
