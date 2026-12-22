"""KeyShow MCP Overlay — Tactile Keyboard & Mouse Overlay for Windows & OBS Studio.

Forked from KeyShow (GPL-3.0) and upgraded for OBS Studio & AI streaming workflows:
  - 3D mechanical keycap skins (Cyber, Ember, Sakura, Arctic) & color-shifted fade-out
  - Full 100%, Compact 65%, and Gaming FPS layouts + sculpted mouse & live movement radar
  - OBS Studio Chroma Key background modes (`F6`: Transparent / Green / Magenta / Blue)
  - Live AI / Stream Banner strip for captions, alerts, and OBS scene badges
  - Coached key highlight pulse (MCP can highlight target keys on-screen for viewers!)
  - Embedded localhost OverlayBridge IPC server so MCP tools can control the overlay live
"""

from __future__ import annotations

import argparse
import ctypes
import json
import math
from pathlib import Path
import queue
import time
import tkinter as tk
from typing import Any

from .input_tracker import InputTracker, is_vk_pressed
from .layouts import LAYOUT_ORDER, LAYOUTS, VK_MAP, KeySpec, LayoutSpec, resolve_vk_name
from .overlay_bridge import DEFAULT_BRIDGE_HOST, DEFAULT_BRIDGE_PORT, OverlayBridgeServer
from .themes import CHROMA_MODES, CHROMA_ORDER, THEME_ORDER, THEMES, KeyColors, compute_fade_colors, lerp_hex

user32 = ctypes.WinDLL("user32", use_last_error=True)

GWL_EXSTYLE = -20
WS_EX_LAYERED = 0x00080000
WS_EX_TRANSPARENT = 0x00000020
WS_EX_TOPMOST = 0x00000008
WS_EX_NOACTIVATE = 0x08000000

HWND_TOPMOST = -1
SWP_NOMOVE = 0x0002
SWP_NOSIZE = 0x0001
SWP_NOACTIVATE = 0x0010
SWP_FRAMECHANGED = 0x0020

TRANSPARENT_KEY = "#010203"
CONFIG_PATH = Path(__file__).with_name("config.json")


def rounded_rect_points(
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    r_tl: float,
    r_tr: float | None = None,
    r_br: float | None = None,
    r_bl: float | None = None,
    steps: int = 5,
) -> list[float]:
    if r_tr is None:
        r_tr = r_tl
    if r_br is None:
        r_br = r_tl
    if r_bl is None:
        r_bl = r_tl

    w = max(0.0, x2 - x1)
    h = max(0.0, y2 - y1)
    max_r = min(w * 0.5, h * 0.5)
    r_tl = max(0.0, min(r_tl, max_r))
    r_tr = max(0.0, min(r_tr, max_r))
    r_br = max(0.0, min(r_br, max_r))
    r_bl = max(0.0, min(r_bl, max_r))

    corners = [
        (x2 - r_tr, y1 + r_tr, r_tr, -math.pi / 2, 0.0),
        (x2 - r_br, y2 - r_br, r_br, 0.0, math.pi / 2),
        (x1 + r_bl, y2 - r_bl, r_bl, math.pi / 2, math.pi),
        (x1 + r_tl, y1 + r_tl, r_tl, math.pi, 3 * math.pi / 2),
    ]
    pts: list[float] = []
    for cx, cy, r, a0, a1 in corners:
        if r <= 0.5:
            pts.extend((cx, cy))
        else:
            for i in range(steps + 1):
                ang = a0 + (a1 - a0) * (i / steps)
                pts.extend((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


def _font_size_for_label(label: str, unit: float) -> int:
    n = len(label)
    if n == 1:
        base = unit * 0.30
    elif n == 2:
        base = unit * 0.25
    elif n == 3:
        base = unit * 0.22
    else:
        base = unit * 0.20
    return max(7, min(14, int(round(base))))


class KeyboardOverlay:
    def __init__(
        self,
        bridge_host: str = DEFAULT_BRIDGE_HOST,
        bridge_port: int = DEFAULT_BRIDGE_PORT,
        enable_bridge: bool = True,
        chroma_mode: str | None = None,
    ) -> None:
        self.config = self._load_config()

        self.layout_name = self.config.get("layout", "full")
        if self.layout_name not in LAYOUTS:
            self.layout_name = "full"

        self.theme_name = self.config.get("theme", "cyber")
        if self.theme_name not in THEMES:
            self.theme_name = "cyber"

        self.chroma_mode = chroma_mode or self.config.get("chroma_mode", "transparent")
        if self.chroma_mode not in CHROMA_MODES:
            self.chroma_mode = "transparent"

        self.scale = max(0.65, min(1.50, float(self.config.get("scale", 1.0))))
        self.fade_duration = max(0.15, min(2.0, float(self.config.get("fade_duration", 0.55))))

        self.locked = False
        self.header_h = 26
        self.header_gap = 6
        self.banner_h = 24
        self.deck_pad = 12

        # Live MCP / OBS streaming overlay state
        self._banner_text: str = ""
        self._banner_until: float = 0.0
        self._obs_badge: str = ""
        self._coached_keys: dict[str, float] = {}  # vk_name -> expire_mono
        self._injected_keys: dict[str, float] = {}  # vk_name -> expire_mono (inf while held)

        self.tracker = InputTracker()
        self.bridge: OverlayBridgeServer | None = None
        if enable_bridge:
            try:
                self.bridge = OverlayBridgeServer(
                    host=bridge_host,
                    port=bridge_port,
                    state_provider=self.get_state,
                )
                self.bridge.start()
            except OSError:
                self.bridge = None

        prev_hwnd = user32.GetForegroundWindow()
        self.root = tk.Tk()
        self.root.title("KeyShow MCP Overlay")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", 0.94)

        x = int(self.config.get("x", 40))
        y = int(self.config.get("y", 40))
        self.root.geometry(f"+{x}+{y}")

        self.canvas = tk.Canvas(self.root, bg=self._bg_color(), highlightthickness=0, bd=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.key_widgets: list[dict] = []
        self.mouse_buttons: list[dict] = []
        self.scroll_widgets: dict[str, dict] = {}
        self.led_widgets: list[tuple[int, bool | None]] = []
        self.mouse_radar: dict | None = None
        self._banner_ids: tuple[int, int] | None = None

        self._pill_callbacks: dict[str, tuple[callable, int]] = {}
        self._dragging = False
        self._drag_offset = (0, 0)

        self.prev_hotkey_state = {hk: False for hk in ("F6", "F7", "F8", "F9", "F10")}

        self._radar_vx = 0.0
        self._radar_vy = 0.0
        self._radar_last_move = 0.0
        self._last_poll_ts = time.perf_counter()

        self.canvas.bind("<ButtonPress-1>", self._on_mouse_down)
        self.canvas.bind("<B1-Motion>", self._on_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_mouse_up)

        self._apply_chroma_background()
        self._build_ui()
        self.root.update_idletasks()
        self._apply_window_styles()
        if prev_hwnd:
            try:
                user32.SetForegroundWindow(prev_hwnd)
            except Exception:
                pass
        self.root.after(10, self._poll)

    # ------------------------------------------------------------------
    # State & Config
    # ------------------------------------------------------------------
    def get_state(self) -> dict[str, Any]:
        return {
            "layout": self.layout_name,
            "theme": self.theme_name,
            "chroma_mode": self.chroma_mode,
            "scale": round(self.scale, 2),
            "fade_duration": round(self.fade_duration, 2),
            "locked": self.locked,
            "banner": self._banner_text,
            "obs_badge": self._obs_badge,
            "coached_keys": sorted(self._coached_keys.keys()),
            "bridge_port": self.bridge.bound_port if self.bridge else None,
        }

    def _bg_color(self) -> str:
        return CHROMA_MODES.get(self.chroma_mode) or TRANSPARENT_KEY

    def _apply_chroma_background(self) -> None:
        bg = self._bg_color()
        self.root.configure(bg=bg)
        self.canvas.configure(bg=bg)
        if self.chroma_mode == "transparent":
            self.root.attributes("-transparentcolor", TRANSPARENT_KEY)
            self.root.attributes("-alpha", 0.94)
        else:
            # Solid chroma background for crisp OBS Window Capture + Chroma Key filter
            self.root.attributes("-transparentcolor", "")
            self.root.attributes("-alpha", 1.0)

    def _load_config(self) -> dict:
        if CONFIG_PATH.exists():
            try:
                return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                return {}
        return {}

    def _save_config(self) -> None:
        data = {
            "x": self.root.winfo_x(),
            "y": self.root.winfo_y(),
            "layout": self.layout_name,
            "theme": self.theme_name,
            "chroma_mode": self.chroma_mode,
            "scale": round(self.scale, 2),
            "fade_duration": round(self.fade_duration, 2),
        }
        try:
            CONFIG_PATH.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        except OSError:
            pass

    def _apply_window_styles(self) -> None:
        hwnd = user32.GetParent(self.root.winfo_id()) or self.root.winfo_id()
        style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        style |= WS_EX_LAYERED | WS_EX_TOPMOST | WS_EX_NOACTIVATE
        if self.locked:
            style |= WS_EX_TRANSPARENT
        else:
            style &= ~WS_EX_TRANSPARENT
        user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style)
        user32.SetWindowPos(
            hwnd,
            HWND_TOPMOST,
            0, 0, 0, 0,
            SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE | SWP_FRAMECHANGED,
        )

    # ------------------------------------------------------------------
    # UI Construction
    # ------------------------------------------------------------------
    def _create_rounded_poly(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        r_tl: float,
        r_tr: float | None = None,
        r_br: float | None = None,
        r_bl: float | None = None,
        steps: int = 5,
        **kwargs,
    ) -> int:
        pts = rounded_rect_points(x1, y1, x2, y2, r_tl, r_tr, r_br, r_bl, steps=steps)
        return self.canvas.create_polygon(pts, **kwargs)

    def _build_ui(self) -> None:
        self.canvas.delete("all")
        self.key_widgets.clear()
        self.mouse_buttons.clear()
        self.scroll_widgets.clear()
        self.led_widgets.clear()
        self._pill_callbacks.clear()
        self.mouse_radar = None
        self._banner_ids = None

        layout: LayoutSpec = LAYOUTS[self.layout_name]
        theme = THEMES[self.theme_name]

        unit = layout.default_unit * self.scale
        gap = max(2.5, unit * 0.105)
        plate_pad = max(6.0, unit * 0.20)
        bay_gap = max(8.0, unit * 0.28)
        deck_pad = max(8.0, self.deck_pad * self.scale)

        kb_w = layout.width_units * unit
        kb_h = layout.height_units * unit
        mouse_bay_w = layout.mouse_width_units * unit

        plate_w = kb_w + plate_pad * 2
        plate_h = kb_h + plate_pad * 2

        deck_y = self.header_h + self.header_gap
        deck_w = deck_pad * 2 + plate_w + bay_gap + mouse_bay_w + plate_pad * 2
        deck_h = deck_pad * 2 + plate_h

        total_w = int(math.ceil(deck_w)) + 2
        total_h = int(math.ceil(deck_y + deck_h + self.banner_h + 6)) + 2

        self.canvas.config(width=total_w, height=total_h, bg=self._bg_color())
        self.root.geometry(f"{total_w}x{total_h}")

        # 1. Floating Header Bar
        self._build_header(total_w, theme, layout)

        # 2. Outer Mechanical Deck Chassis
        deck_bot = deck_y + deck_h
        self._create_rounded_poly(
            1, deck_y, total_w - 1, deck_bot,
            r_tl=14,
            fill=theme["chassis_fill"],
            outline=theme["chassis_border"],
            width=1.5,
        )

        # 3. Keyboard Recessed Plate
        kb_plate_x1 = 1 + deck_pad
        kb_plate_y1 = deck_y + deck_pad
        kb_plate_x2 = kb_plate_x1 + plate_w
        kb_plate_y2 = kb_plate_y1 + plate_h
        self._create_rounded_poly(
            kb_plate_x1, kb_plate_y1, kb_plate_x2, kb_plate_y2,
            r_tl=9,
            fill=theme["chassis_plate"],
            outline=theme["chassis_border"],
            width=1,
        )

        # 4. Keys
        origin_x = kb_plate_x1 + plate_pad
        origin_y = kb_plate_y1 + plate_pad
        for spec in layout.keys:
            self._build_keycap(spec, origin_x, origin_y, unit, gap, theme)

        # 5. Lock LEDs
        if layout.show_leds:
            self._build_status_leds(layout, origin_x, origin_y, unit, theme)

        # 6. Mouse Bay & Indicator
        m_plate_x1 = kb_plate_x2 + bay_gap
        m_plate_y1 = kb_plate_y1
        m_plate_x2 = m_plate_x1 + mouse_bay_w + plate_pad * 2
        m_plate_y2 = kb_plate_y2
        self._create_rounded_poly(
            m_plate_x1, m_plate_y1, m_plate_x2, m_plate_y2,
            r_tl=9,
            fill=theme["chassis_plate"],
            outline=theme["chassis_border"],
            width=1,
        )
        self._build_mouse_indicator(
            m_plate_x1 + plate_pad,
            m_plate_y1 + plate_pad,
            mouse_bay_w,
            kb_h,
            unit,
            theme,
        )

        # 7. Bottom MCP / OBS Banner Strip (auto-hidden when empty)
        by1 = deck_bot + 5
        by2 = by1 + self.banner_h
        bg_id = self._create_rounded_poly(
            1, by1, total_w - 1, by2,
            r_tl=8,
            fill=theme["banner_fill"],
            outline=theme["banner_border"],
            width=1.2,
            tags=("banner",),
        )
        txt_id = self.canvas.create_text(
            total_w / 2, (by1 + by2) / 2,
            text="",
            fill=theme["banner_text"],
            font=("Segoe UI", 8, "bold"),
            tags=("banner",),
        )
        self._banner_ids = (bg_id, txt_id)
        self._refresh_banner(time.perf_counter())

        self._update_header_visibility()

    def _build_header(self, total_w: int, theme: dict, layout: LayoutSpec) -> None:
        h = self.header_h
        self._create_rounded_poly(
            1, 1, total_w - 1, h,
            r_tl=9,
            fill=theme["header_fill"],
            outline=theme["header_border"],
            width=1,
            tags=("header", "drag_area"),
        )

        self.canvas.create_oval(
            10, h / 2 - 3.5, 17, h / 2 + 3.5,
            fill=theme["header_accent"],
            outline="",
            tags=("header", "drag_area"),
        )
        title = "KEYSHOW MCP" + (f" • {self._obs_badge}" if self._obs_badge else "")
        self.canvas.create_text(
            23, h / 2,
            text=title,
            anchor="w",
            fill=theme["header_pill_text"],
            font=("Segoe UI", 8, "bold"),
            tags=("header", "drag_area"),
        )

        chroma_lbl = "OBS BG" if self.chroma_mode == "transparent" else self.chroma_mode.replace("chroma_", "").upper()
        pills = [
            ("×", "pill_quit", self._action_quit, 24),
            ("Lock F8", "pill_lock", self._action_toggle_lock, 52),
            ("+", "pill_scale_up", lambda: self._action_scale(0.1), 22),
            ("−", "pill_scale_dn", lambda: self._action_scale(-0.1), 22),
            (f"{chroma_lbl} (F6)", "pill_chroma", self._action_cycle_chroma, 86),
            (f"{layout.label} (F9)", "pill_layout", self._action_cycle_layout, 102),
            (f"{theme['label']} (F7)", "pill_theme", self._action_cycle_theme, 78),
        ]

        cursor_x = total_w - 7
        pill_h = h - 7
        y1 = (h - pill_h) / 2 + 0.5
        y2 = y1 + pill_h

        for text, tag, cb, width in pills:
            x2 = cursor_x
            x1 = x2 - width
            if x1 < 120:
                break
            bg = self._create_rounded_poly(
                x1, y1, x2, y2,
                r_tl=5,
                fill=theme["header_pill_fill"],
                outline=theme["header_border"],
                width=1,
                tags=("header", "pill", tag),
            )
            self.canvas.create_text(
                (x1 + x2) / 2, (y1 + y2) / 2,
                text=text,
                fill=theme["header_pill_text"],
                font=("Segoe UI", 7, "bold"),
                tags=("header", "pill", tag),
            )
            self._pill_callbacks[tag] = (cb, bg)
            self.canvas.tag_bind(tag, "<Enter>", lambda _e, b=bg, c=theme["header_pill_hover"]: self.canvas.itemconfigure(b, fill=c))
            self.canvas.tag_bind(tag, "<Leave>", lambda _e, b=bg, c=theme["header_pill_fill"]: self.canvas.itemconfigure(b, fill=c))
            cursor_x = x1 - 5

    def _build_keycap(
        self,
        spec: KeySpec,
        origin_x: float,
        origin_y: float,
        unit: float,
        gap: float,
        theme: dict,
    ) -> None:
        x1 = origin_x + spec.x * unit + gap * 0.5
        y1 = origin_y + spec.y * unit + gap * 0.5
        x2 = origin_x + (spec.x + spec.w) * unit - gap * 0.5
        y2 = origin_y + (spec.y + spec.h) * unit - gap * 0.5

        idle: KeyColors = theme["idle"].get(spec.role, theme["idle"]["alpha"])

        r_outer = max(4.0, unit * 0.16)
        r_inner = max(3.0, unit * 0.12)
        inset_x = max(1.5, unit * 0.065)
        skirt_bottom = max(2.8, unit * 0.105)
        travel = max(1.5, min(2.5, unit * 0.055))

        base_id = self._create_rounded_poly(
            x1, y1, x2, y2,
            r_tl=r_outer,
            fill=idle.base,
            outline=idle.border,
            width=1,
        )
        top_id = self._create_rounded_poly(
            x1 + inset_x,
            y1 + 1.0,
            x2 - inset_x,
            y2 - skirt_bottom,
            r_tl=r_inner,
            fill=idle.top,
            outline="",
        )
        font_sz = _font_size_for_label(spec.label, unit)
        text_id = self.canvas.create_text(
            (x1 + x2) / 2,
            (y1 + 1.0 + y2 - skirt_bottom) / 2,
            text=spec.label,
            fill=idle.text,
            font=("Segoe UI", font_sz, "bold"),
        )

        self.key_widgets.append(
            {
                "vk_name": spec.vk_name,
                "role": spec.role,
                "base": base_id,
                "top": top_id,
                "text": text_id,
                "travel": travel,
                "active": False,
                "depressed": False,
                "release_time": None,
                "was_coached": False,
            }
        )

    def _build_status_leds(
        self,
        layout: LayoutSpec,
        origin_x: float,
        origin_y: float,
        unit: float,
        theme: dict,
    ) -> None:
        lx0 = origin_x + layout.led_origin[0] * unit
        ly0 = origin_y + layout.led_origin[1] * unit
        total_w = 4.0 * unit
        slot_w = total_w / 3.0
        dot_r = max(2.5, unit * 0.085)

        for idx, name in enumerate(("NUM", "CAPS", "SCRL")):
            cx = lx0 + slot_w * (idx + 0.5)
            cy = ly0 + unit * 0.28
            dot = self.canvas.create_oval(
                cx - dot_r, cy - dot_r, cx + dot_r, cy + dot_r,
                fill=theme["led_off"],
                outline=theme["chassis_border"],
                width=1,
            )
            self.canvas.create_text(
                cx, cy + dot_r + max(7.0, unit * 0.22),
                text=name,
                fill=theme["led_text"],
                font=("Segoe UI", max(6, int(round(unit * 0.17))), "bold"),
            )
            self.led_widgets.append((dot, None))

    def _build_mouse_indicator(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        unit: float,
        theme: dict,
    ) -> None:
        mtheme = theme["mouse"]
        idle_alpha: KeyColors = theme["idle"]["alpha"]
        idle_mod: KeyColors = theme["idle"]["mod"]

        side_btn_w = max(7.0, w * 0.105)
        body_w = min(w - side_btn_w - 6.0, h * 0.62)
        body_h = min(h - 6.0, body_w * 1.72)

        mx1 = x + (w - body_w + side_btn_w * 0.5) * 0.5
        my1 = y + (h - body_h) * 0.5
        mx2 = mx1 + body_w
        my2 = my1 + body_h
        mcx = (mx1 + mx2) * 0.5

        top_r = body_w * 0.44
        bot_r = body_w * 0.47
        split_y = my1 + body_h * 0.43

        self._create_rounded_poly(
            mx1, my1, mx2, my2,
            r_tl=top_r, r_tr=top_r, r_br=bot_r, r_bl=bot_r,
            steps=8,
            fill=mtheme["body_fill"],
            outline=mtheme["body_border"],
            width=1.5,
        )

        pad = 3.0
        center_gap = 2.5
        btn_top = my1 + pad
        btn_bot = split_y - 2.0
        btn_r = max(8.0, top_r - pad)

        lmb_id = self._create_rounded_poly(
            mx1 + pad, btn_top, mcx - center_gap, btn_bot,
            r_tl=btn_r, r_tr=4, r_br=4, r_bl=6,
            steps=7,
            fill=idle_alpha.top,
            outline=idle_alpha.border,
            width=1,
        )
        lmb_txt = self.canvas.create_text(
            mx1 + pad + (mcx - center_gap - (mx1 + pad)) * 0.44,
            (btn_top + btn_bot) * 0.55,
            text="L",
            fill=idle_alpha.text,
            font=("Segoe UI", max(7, int(round(unit * 0.24))), "bold"),
        )
        self.mouse_buttons.append(
            {"vk_name": "LMB", "role": "alpha", "shape": lmb_id, "text": lmb_txt, "active": False, "release_time": None}
        )

        rmb_id = self._create_rounded_poly(
            mcx + center_gap, btn_top, mx2 - pad, btn_bot,
            r_tl=4, r_tr=btn_r, r_br=6, r_bl=4,
            steps=7,
            fill=idle_alpha.top,
            outline=idle_alpha.border,
            width=1,
        )
        rmb_txt = self.canvas.create_text(
            mcx + center_gap + (mx2 - pad - (mcx + center_gap)) * 0.56,
            (btn_top + btn_bot) * 0.55,
            text="R",
            fill=idle_alpha.text,
            font=("Segoe UI", max(7, int(round(unit * 0.24))), "bold"),
        )
        self.mouse_buttons.append(
            {"vk_name": "RMB", "role": "alpha", "shape": rmb_id, "text": rmb_txt, "active": False, "release_time": None}
        )

        wheel_w = max(10.0, body_w * 0.18)
        wheel_h = max(18.0, (btn_bot - btn_top) * 0.50)
        wy1 = btn_top + (btn_bot - btn_top - wheel_h) * 0.48
        wy2 = wy1 + wheel_h

        self._create_rounded_poly(
            mcx - wheel_w * 0.68, wy1 - 3, mcx + wheel_w * 0.68, wy2 + 3,
            r_tl=wheel_w * 0.6,
            fill=mtheme["wheel_slot"],
            outline=mtheme["body_border"],
            width=1,
        )
        mmb_id = self._create_rounded_poly(
            mcx - wheel_w * 0.48, wy1, mcx + wheel_w * 0.48, wy2,
            r_tl=wheel_w * 0.45,
            fill=idle_mod.top,
            outline=idle_mod.border,
            width=1,
        )
        self.mouse_buttons.append(
            {"vk_name": "MMB", "role": "mod", "shape": mmb_id, "text": None, "active": False, "release_time": None}
        )

        arrow_sz = max(3.2, min(5.5, wheel_w * 0.25))
        chevron_offset = 4.5 + arrow_sz * 0.9
        up_cy = wy1 - chevron_offset
        dn_cy = wy2 + chevron_offset
        up_id = self.canvas.create_polygon(
            mcx, up_cy - arrow_sz * 0.85,
            mcx - arrow_sz, up_cy + arrow_sz * 0.5,
            mcx + arrow_sz, up_cy + arrow_sz * 0.5,
            fill=mtheme["dot_idle"],
            outline="",
        )
        dn_id = self.canvas.create_polygon(
            mcx, dn_cy + arrow_sz * 0.85,
            mcx - arrow_sz, dn_cy - arrow_sz * 0.5,
            mcx + arrow_sz, dn_cy - arrow_sz * 0.5,
            fill=mtheme["dot_idle"],
            outline="",
        )
        for frac in (0.30, 0.50, 0.70):
            ty = wy1 + (wy2 - wy1) * frac
            self.canvas.create_line(
                mcx - wheel_w * 0.26, ty, mcx + wheel_w * 0.26, ty,
                fill=mtheme["wheel_slot"],
                width=1,
            )
        self.scroll_widgets["up"] = {"shape": up_id, "last_ts": 0.0, "animating": False}
        self.scroll_widgets["down"] = {"shape": dn_id, "last_ts": 0.0, "animating": False}

        sb_h = max(14.0, body_h * 0.135)
        sb_x1 = mx1 - side_btn_w * 0.72
        sb_x2 = mx1 + side_btn_w * 0.28
        sb_top_y = split_y + body_h * 0.01
        sb_gap = 4.0

        for idx, vk_name in enumerate(("X2", "X1")):
            sy1 = sb_top_y + idx * (sb_h + sb_gap)
            sy2 = sy1 + sb_h
            sb_id = self._create_rounded_poly(
                sb_x1, sy1, sb_x2, sy2,
                r_tl=3.5,
                fill=idle_mod.top,
                outline=idle_mod.border,
                width=1,
            )
            self.mouse_buttons.append(
                {"vk_name": vk_name, "role": "mod", "shape": sb_id, "text": None, "active": False, "release_time": None}
            )

        palm_top = split_y + 6.0
        palm_bot = my2 - 8.0
        radar_r = max(14.0, min((body_w - 18.0) * 0.44, (palm_bot - palm_top) * 0.44))
        rcx = mcx
        rcy = (palm_top + palm_bot) * 0.5

        ring_outer = self.canvas.create_oval(
            rcx - radar_r, rcy - radar_r, rcx + radar_r, rcy + radar_r,
            fill=mtheme["radar_bg"],
            outline=mtheme["radar_ring"],
            width=1.5,
        )
        inner_r = radar_r * 0.52
        self.canvas.create_oval(
            rcx - inner_r, rcy - inner_r, rcx + inner_r, rcy + inner_r,
            fill="",
            outline=mtheme["radar_cross"],
            width=1,
        )
        self.canvas.create_line(rcx - radar_r + 3, rcy, rcx + radar_r - 3, rcy, fill=mtheme["radar_cross"], width=1)
        self.canvas.create_line(rcx, rcy - radar_r + 3, rcx, rcy + radar_r - 3, fill=mtheme["radar_cross"], width=1)

        vec_id = self.canvas.create_line(rcx, rcy, rcx, rcy, fill=mtheme["dot_idle"], width=2, capstyle=tk.ROUND)
        dot_r = max(3.5, radar_r * 0.19)
        puck_id = self.canvas.create_oval(
            rcx - dot_r, rcy - dot_r, rcx + dot_r, rcy + dot_r,
            fill=mtheme["dot_idle"],
            outline="",
        )
        self.mouse_radar = {
            "cx": rcx,
            "cy": rcy,
            "max_r": radar_r - dot_r - 2.0,
            "dot_r": dot_r,
            "ring": ring_outer,
            "vec": vec_id,
            "puck": puck_id,
            "last_idle": True,
        }

    # ------------------------------------------------------------------
    # Actions & MCP Bridge Commands
    # ------------------------------------------------------------------
    def _update_header_visibility(self) -> None:
        state = "hidden" if self.locked else "normal"
        self.canvas.itemconfigure("header", state=state)

    def _refresh_banner(self, now: float) -> None:
        if not self._banner_ids:
            return
        _bg, txt_id = self._banner_ids
        if self._banner_text and (self._banner_until <= 0 or now < self._banner_until):
            self.canvas.itemconfigure(txt_id, text=self._banner_text)
            self.canvas.itemconfigure("banner", state="normal")
        else:
            self._banner_text = ""
            self.canvas.itemconfigure("banner", state="hidden")

    def _process_bridge_commands(self, now: float) -> None:
        if self.bridge is None:
            return
        while True:
            try:
                cmd = self.bridge.command_queue.get_nowait()
            except queue.Empty:
                break
            op = str(cmd.get("cmd") or "").lower()
            if op == "set_theme" and cmd.get("theme") in THEMES:
                self.theme_name = cmd["theme"]
                self._build_ui()
                self._save_config()
            elif op == "set_layout" and cmd.get("layout") in LAYOUTS:
                self.layout_name = cmd["layout"]
                self._build_ui()
                self._save_config()
            elif op == "set_chroma" and cmd.get("mode") in CHROMA_MODES:
                self.chroma_mode = cmd["mode"]
                self._apply_chroma_background()
                self._build_ui()
                self._save_config()
            elif op == "set_scale" and cmd.get("scale") is not None:
                self.scale = round(max(0.65, min(1.50, float(cmd["scale"]))), 2)
                self._build_ui()
                self._save_config()
            elif op == "set_locked" and cmd.get("locked") is not None:
                self.locked = bool(cmd["locked"])
                self._update_header_visibility()
                self._apply_window_styles()
            elif op == "banner":
                text = str(cmd.get("text") or "")
                ttl = float(cmd.get("duration_s", 5.0))
                self._banner_text = text
                self._banner_until = (now + ttl) if (text and ttl > 0) else 0.0
                self._refresh_banner(now)
            elif op == "obs_badge":
                self._obs_badge = str(cmd.get("badge") or "")
                self._build_ui()
            elif op == "highlight_keys":
                keys = cmd.get("keys") or []
                ttl = max(0.5, float(cmd.get("duration_s", 4.0)))
                self._coached_keys.clear()
                for k in keys:
                    try:
                        self._coached_keys[resolve_vk_name(str(k))] = now + ttl
                    except ValueError:
                        pass
            elif op == "pulse_keys":
                keys = cmd.get("keys") or []
                ttl = max(0.04, min(2.0, float(cmd.get("duration_s", 0.09))))
                for k in keys:
                    try:
                        self._injected_keys[resolve_vk_name(str(k))] = now + ttl
                    except ValueError:
                        pass
            elif op == "key_state":
                raw_key = cmd.get("key")
                if raw_key:
                    try:
                        vk = resolve_vk_name(str(raw_key))
                        if cmd.get("pressed"):
                            self._injected_keys[vk] = float("inf")
                        else:
                            self._injected_keys.pop(vk, None)
                    except ValueError:
                        pass
            elif op == "quit":
                self._action_quit()
                return

    def _action_toggle_lock(self) -> None:
        self.locked = not self.locked
        self._update_header_visibility()
        self._apply_window_styles()

    def _action_cycle_layout(self) -> None:
        idx = (LAYOUT_ORDER.index(self.layout_name) + 1) % len(LAYOUT_ORDER)
        self.layout_name = LAYOUT_ORDER[idx]
        self._build_ui()
        self._save_config()

    def _action_cycle_theme(self) -> None:
        idx = (THEME_ORDER.index(self.theme_name) + 1) % len(THEME_ORDER)
        self.theme_name = THEME_ORDER[idx]
        self._build_ui()
        self._save_config()

    def _action_cycle_chroma(self) -> None:
        idx = (CHROMA_ORDER.index(self.chroma_mode) + 1) % len(CHROMA_ORDER)
        self.chroma_mode = CHROMA_ORDER[idx]
        self._apply_chroma_background()
        self._build_ui()
        self._save_config()

    def _action_scale(self, delta: float) -> None:
        new_scale = round(max(0.65, min(1.50, self.scale + delta)), 2)
        if new_scale != self.scale:
            self.scale = new_scale
            self._build_ui()
            self._save_config()

    def _action_quit(self) -> None:
        self._save_config()
        if self.bridge is not None:
            self.bridge.stop()
        self.tracker.stop()
        self.root.destroy()

    def _on_mouse_down(self, event: tk.Event) -> None:
        if self.locked:
            return
        clicked = self.canvas.find_overlapping(event.x - 1, event.y - 1, event.x + 1, event.y + 1)
        for item_id in reversed(clicked):
            for tag in self.canvas.gettags(item_id):
                if tag in self._pill_callbacks:
                    cb, _ = self._pill_callbacks[tag]
                    cb()
                    return
        self._dragging = True
        self._drag_offset = (event.x_root - self.root.winfo_x(), event.y_root - self.root.winfo_y())

    def _on_mouse_drag(self, event: tk.Event) -> None:
        if self.locked or not self._dragging:
            return
        self.root.geometry(f"+{event.x_root - self._drag_offset[0]}+{event.y_root - self._drag_offset[1]}")

    def _on_mouse_up(self, _event: tk.Event) -> None:
        if self._dragging:
            self._dragging = False
            if not self.locked:
                self._save_config()

    # ------------------------------------------------------------------
    # Real-Time Polling & Fade Engine
    # ------------------------------------------------------------------
    def _check_hotkeys(self) -> None:
        for hk in ("F6", "F7", "F8", "F9", "F10"):
            pressed = is_vk_pressed(VK_MAP[hk])
            was_pressed = self.prev_hotkey_state[hk]
            self.prev_hotkey_state[hk] = pressed
            if pressed and not was_pressed:
                if hk == "F6":
                    self._action_cycle_chroma()
                    return
                if hk == "F7":
                    self._action_cycle_theme()
                    return
                if hk == "F8":
                    self._action_toggle_lock()
                    return
                if hk == "F9":
                    self._action_cycle_layout()
                    return
                if hk == "F10":
                    self._action_quit()
                    return

    def _apply_keycap_colors(self, item: dict, colors: KeyColors) -> None:
        self.canvas.itemconfigure(item["base"], fill=colors.base, outline=colors.border)
        self.canvas.itemconfigure(item["top"], fill=colors.top)
        self.canvas.itemconfigure(item["text"], fill=colors.text)

    def _apply_mouse_btn_colors(self, item: dict, colors: KeyColors) -> None:
        self.canvas.itemconfigure(item["shape"], fill=colors.top, outline=colors.border)
        if item["text"] is not None:
            self.canvas.itemconfigure(item["text"], fill=colors.text)

    def _update_keys(self, now: float, theme: dict) -> None:
        active_colors: KeyColors = theme["active"]
        coach_colors: KeyColors = theme["coach"]
        fade_dur = self.fade_duration

        expired = [k for k, until in self._coached_keys.items() if now >= until]
        for k in expired:
            del self._coached_keys[k]

        expired_inj = [k for k, until in self._injected_keys.items() if now >= until]
        for k in expired_inj:
            del self._injected_keys[k]

        for item in self.key_widgets:
            vk_name = item["vk_name"]
            pressed = self.tracker.is_key_pressed(vk_name) or (vk_name in self._injected_keys)
            coached = vk_name in self._coached_keys
            if pressed:
                if not item["active"]:
                    item["active"] = True
                    item["release_time"] = None
                    if not item["depressed"]:
                        dy = item["travel"]
                        self.canvas.move(item["top"], 0, dy)
                        self.canvas.move(item["text"], 0, dy)
                        item["depressed"] = True
                    self._apply_keycap_colors(item, active_colors)
            else:
                if item["active"]:
                    item["active"] = False
                    item["release_time"] = now
                    if item["depressed"]:
                        dy = -item["travel"]
                        self.canvas.move(item["top"], 0, dy)
                        self.canvas.move(item["text"], 0, dy)
                        item["depressed"] = False
                    self._apply_keycap_colors(item, compute_fade_colors(theme, item["role"], 0.0))
                elif item["release_time"] is not None:
                    progress = (now - item["release_time"]) / fade_dur
                    if progress >= 1.0:
                        item["release_time"] = None
                        idle = coach_colors if coached else theme["idle"].get(item["role"], theme["idle"]["alpha"])
                        self._apply_keycap_colors(item, idle)
                    else:
                        self._apply_keycap_colors(item, compute_fade_colors(theme, item["role"], progress))
                elif coached:
                    self._apply_keycap_colors(item, coach_colors)
                    item["was_coached"] = True
                elif item.get("was_coached"):
                    idle = theme["idle"].get(item["role"], theme["idle"]["alpha"])
                    self._apply_keycap_colors(item, idle)
                    item["was_coached"] = False

    def _update_mouse_buttons(self, now: float, theme: dict) -> None:
        active_colors: KeyColors = theme["active"]
        fade_dur = self.fade_duration

        for item in self.mouse_buttons:
            vk_name = item["vk_name"]
            pressed = self.tracker.is_key_pressed(vk_name) or (vk_name in self._injected_keys)
            if pressed:
                if not item["active"]:
                    item["active"] = True
                    item["release_time"] = None
                    self._apply_mouse_btn_colors(item, active_colors)
            else:
                if item["active"]:
                    item["active"] = False
                    item["release_time"] = now
                    self._apply_mouse_btn_colors(item, compute_fade_colors(theme, item["role"], 0.0))
                elif item["release_time"] is not None:
                    progress = (now - item["release_time"]) / fade_dur
                    if progress >= 1.0:
                        item["release_time"] = None
                        idle = theme["idle"].get(item["role"], theme["idle"]["alpha"])
                        self._apply_mouse_btn_colors(item, idle)
                    else:
                        self._apply_mouse_btn_colors(item, compute_fade_colors(theme, item["role"], progress))

        up_ts, dn_ts = self.tracker.get_scroll_timestamps()
        mtheme = theme["mouse"]
        scroll_fade = max(0.32, self.fade_duration * 0.85)
        for key, ts in (("up", up_ts), ("down", dn_ts)):
            sw = self.scroll_widgets.get(key)
            if not sw:
                continue
            if ts > sw["last_ts"]:
                sw["last_ts"] = ts
                sw["animating"] = True
            if sw["animating"]:
                age = now - sw["last_ts"]
                if age < 0.07:
                    color = mtheme["dot_active"]
                elif age < scroll_fade:
                    t = (age - 0.07) / (scroll_fade - 0.07)
                    color = lerp_hex(mtheme["dot_fade"], mtheme["dot_idle"], t)
                else:
                    color = mtheme["dot_idle"]
                    sw["animating"] = False
                self.canvas.itemconfigure(sw["shape"], fill=color)

    def _update_mouse_radar(self, now: float, dt: float, theme: dict) -> None:
        radar = self.mouse_radar
        if not radar:
            return
        dx, dy = self.tracker.consume_mouse_delta()
        moved = (dx != 0.0 or dy != 0.0)
        if moved:
            self._radar_vx = self._radar_vx * 0.55 + dx * 0.65
            self._radar_vy = self._radar_vy * 0.55 + dy * 0.65
            self._radar_last_move = now
        else:
            decay = math.exp(-dt * 11.0)
            self._radar_vx *= decay
            self._radar_vy *= decay
            if abs(self._radar_vx) < 0.15:
                self._radar_vx = 0.0
            if abs(self._radar_vy) < 0.15:
                self._radar_vy = 0.0

        age = now - self._radar_last_move
        fade_win = max(0.35, self.fade_duration)
        if not moved and self._radar_vx == 0.0 and self._radar_vy == 0.0 and age >= fade_win:
            if not radar["last_idle"]:
                mtheme = theme["mouse"]
                cx, cy, dr = radar["cx"], radar["cy"], radar["dot_r"]
                self.canvas.coords(radar["vec"], cx, cy, cx, cy)
                self.canvas.coords(radar["puck"], cx - dr, cy - dr, cx + dr, cy + dr)
                self.canvas.itemconfigure(radar["puck"], fill=mtheme["dot_idle"])
                self.canvas.itemconfigure(radar["vec"], fill=mtheme["dot_idle"])
                self.canvas.itemconfigure(radar["ring"], outline=mtheme["radar_ring"])
                radar["last_idle"] = True
            return

        radar["last_idle"] = False
        mag = math.hypot(self._radar_vx, self._radar_vy)
        max_r = radar["max_r"]
        if mag > 0.01:
            norm = (mag / (mag + 22.0)) * max_r
            ox = (self._radar_vx / mag) * norm
            oy = (self._radar_vy / mag) * norm
        else:
            ox = oy = 0.0

        cx, cy, dr = radar["cx"], radar["cy"], radar["dot_r"]
        px, py = cx + ox, cy + oy
        self.canvas.coords(radar["vec"], cx, cy, px, py)
        self.canvas.coords(radar["puck"], px - dr, py - dr, px + dr, py + dr)

        mtheme = theme["mouse"]
        if age < 0.06:
            puck_col = mtheme["dot_active"]
            vec_col = mtheme["vector_active"]
            ring_col = mtheme["dot_active"]
        else:
            t = min(1.0, (age - 0.06) / max(0.05, fade_win - 0.06))
            puck_col = lerp_hex(mtheme["dot_fade"], mtheme["dot_idle"], t)
            vec_col = lerp_hex(mtheme["vector_fade"], mtheme["dot_idle"], t)
            ring_col = lerp_hex(mtheme["dot_fade"], mtheme["radar_ring"], t)

        self.canvas.itemconfigure(radar["puck"], fill=puck_col)
        self.canvas.itemconfigure(radar["vec"], fill=vec_col)
        self.canvas.itemconfigure(radar["ring"], outline=ring_col)

    def _update_leds(self, theme: dict) -> None:
        if not self.led_widgets:
            return
        states = self.tracker.get_lock_leds()
        for idx, is_on in enumerate(states):
            dot_id, prev = self.led_widgets[idx]
            if prev != is_on:
                self.canvas.itemconfigure(dot_id, fill=theme["led_on"] if is_on else theme["led_off"])
                self.led_widgets[idx] = (dot_id, is_on)

    def _poll(self) -> None:
        if not self.root.winfo_exists():
            return
        now = time.perf_counter()
        dt = max(0.001, min(0.1, now - self._last_poll_ts))
        self._last_poll_ts = now

        self._process_bridge_commands(now)
        if not self.root.winfo_exists():
            return

        self._check_hotkeys()
        if not self.root.winfo_exists():
            return

        if self._banner_text and self._banner_until > 0 and now >= self._banner_until:
            self._refresh_banner(now)

        theme = THEMES[self.theme_name]
        self._update_keys(now, theme)
        self._update_mouse_buttons(now, theme)
        self._update_mouse_radar(now, dt, theme)
        self._update_leds(theme)

        self.root.after(10, self._poll)

    def run(self) -> None:
        try:
            self.root.mainloop()
        finally:
            if self.bridge is not None:
                self.bridge.stop()
            self.tracker.stop()


def main() -> None:
    parser = argparse.ArgumentParser(description="KeyShow MCP Live Streaming Overlay")
    parser.add_argument("--bridge-host", default=DEFAULT_BRIDGE_HOST)
    parser.add_argument("--bridge-port", type=int, default=DEFAULT_BRIDGE_PORT)
    parser.add_argument("--no-bridge", action="store_true", help="Disable local MCP control bridge")
    parser.add_argument("--chroma", choices=CHROMA_ORDER, default=None, help="OBS background mode")
    args = parser.parse_args()

    KeyboardOverlay(
        bridge_host=args.bridge_host,
        bridge_port=args.bridge_port,
        enable_bridge=not args.no_bridge,
        chroma_mode=args.chroma,
    ).run()


if __name__ == "__main__":
    main()
