"""Color skins (themes), OBS chroma-key presets, and fast RGB fade interpolation for KeyShow MCP.

Forked from KeyShow (GPL-3.0) and extended with AI-coach highlight colors and
OBS-friendly chroma key background presets for crisp Window Capture compositing.
"""

from __future__ import annotations

from dataclasses import dataclass


def hex_to_rgb(color: str) -> tuple[int, int, int]:
    c = color.lstrip("#")
    return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)


def rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"


def lerp_rgb(
    a: tuple[int, int, int],
    b: tuple[int, int, int],
    t: float,
) -> tuple[int, int, int]:
    t = 0.0 if t < 0.0 else (1.0 if t > 1.0 else t)
    return (
        int(a[0] + (b[0] - a[0]) * t + 0.5),
        int(a[1] + (b[1] - a[1]) * t + 0.5),
        int(a[2] + (b[2] - a[2]) * t + 0.5),
    )


def lerp_hex(color_a: str, color_b: str, t: float) -> str:
    return rgb_to_hex(lerp_rgb(hex_to_rgb(color_a), hex_to_rgb(color_b), t))


@dataclass(frozen=True)
class KeyColors:
    top: str
    base: str
    border: str
    text: str

    @property
    def rgb(self) -> tuple[tuple[int, int, int], ...]:
        return (
            hex_to_rgb(self.top),
            hex_to_rgb(self.base),
            hex_to_rgb(self.border),
            hex_to_rgb(self.text),
        )


def blend_key_colors(a: KeyColors, b: KeyColors, t: float) -> KeyColors:
    return KeyColors(
        top=lerp_hex(a.top, b.top, t),
        base=lerp_hex(a.base, b.base, t),
        border=lerp_hex(a.border, b.border, t),
        text=lerp_hex(a.text, b.text, t),
    )


# OBS Window Capture chroma-key modes
CHROMA_MODES: dict[str, str | None] = {
    "transparent": None,        # Native Win32 transparentcolor (#010203)
    "chroma_green": "#00ff00",  # Classic OBS Chroma Key green
    "chroma_magenta": "#ff00ff",  # Magenta chroma key (when playing green-heavy games)
    "chroma_blue": "#0000ff",   # Blue chroma key
}

CHROMA_ORDER = ["transparent", "chroma_green", "chroma_magenta", "chroma_blue"]


THEMES: dict[str, dict] = {
    "cyber": {
        "label": "Cyber",
        "chassis_fill": "#0b0f19",
        "chassis_border": "#23304d",
        "chassis_plate": "#070a12",
        "header_fill": "#101626",
        "header_border": "#263452",
        "header_text": "#9fb3d4",
        "header_pill_fill": "#182238",
        "header_pill_hover": "#233252",
        "header_pill_text": "#e2ecff",
        "header_accent": "#22d3ee",
        "banner_fill": "#111b30",
        "banner_border": "#22d3ee",
        "banner_text": "#e2f7ff",
        "idle": {
            "alpha": KeyColors(top="#1a2234", base="#101522", border="#2d3b59", text="#e2e8f0"),
            "mod": KeyColors(top="#131928", base="#0c101b", border="#24304a", text="#94a3b8"),
            "accent": KeyColors(top="#211b36", base="#151124", border="#3f3366", text="#d8b4fe"),
        },
        "active": KeyColors(top="#22d3ee", base="#0e7490", border="#a5f3fc", text="#041824"),
        "coach": KeyColors(top="#facc15", base="#a16207", border="#fef08a", text="#1f1402"),
        "fade_start": KeyColors(top="#ec4899", base="#9d174d", border="#fbcfe8", text="#ffffff"),
        "fade_mid": KeyColors(top="#7c3aed", base="#4c1d95", border="#c4b5fd", text="#f5f3ff"),
        "led_on": "#22d3ee",
        "led_off": "#1e293b",
        "led_text": "#64748b",
        "mouse": {
            "body_fill": "#121826",
            "body_border": "#2a3856",
            "divider": "#090d16",
            "wheel_slot": "#070a12",
            "radar_bg": "#0b101b",
            "radar_ring": "#22304d",
            "radar_cross": "#172035",
            "dot_idle": "#475569",
            "dot_active": "#22d3ee",
            "dot_fade": "#ec4899",
            "vector_active": "#67e8f9",
            "vector_fade": "#a855f7",
        },
    },
    "ember": {
        "label": "Ember",
        "chassis_fill": "#140f0e",
        "chassis_border": "#3b2722",
        "chassis_plate": "#0c0908",
        "header_fill": "#1c1412",
        "header_border": "#422c26",
        "header_text": "#c9a89d",
        "header_pill_fill": "#291c18",
        "header_pill_hover": "#3d2923",
        "header_pill_text": "#f7e8e3",
        "header_accent": "#fbbf24",
        "banner_fill": "#241612",
        "banner_border": "#fbbf24",
        "banner_text": "#fff3d6",
        "idle": {
            "alpha": KeyColors(top="#231b19", base="#16100f", border="#3d2d29", text="#f3e8e2"),
            "mod": KeyColors(top="#1a1312", base="#100c0b", border="#30221f", text="#b09289"),
            "accent": KeyColors(top="#2f1c16", base="#1e110d", border="#573124", text="#fdba74"),
        },
        "active": KeyColors(top="#fbbf24", base="#b45309", border="#fef08a", text="#261103"),
        "coach": KeyColors(top="#38bdf8", base="#0369a1", border="#bae6fd", text="#041926"),
        "fade_start": KeyColors(top="#ef4444", base="#991b1b", border="#fca5a5", text="#ffffff"),
        "fade_mid": KeyColors(top="#b91c1c", base="#6b1212", border="#f87171", text="#fee2e2"),
        "led_on": "#fbbf24",
        "led_off": "#2d201d",
        "led_text": "#856b63",
        "mouse": {
            "body_fill": "#1a1312",
            "body_border": "#3d2c27",
            "divider": "#0d0908",
            "wheel_slot": "#0b0707",
            "radar_bg": "#120d0c",
            "radar_ring": "#382621",
            "radar_cross": "#241815",
            "dot_idle": "#6e564f",
            "dot_active": "#fbbf24",
            "dot_fade": "#ef4444",
            "vector_active": "#fde68a",
            "vector_fade": "#dc2626",
        },
    },
    "sakura": {
        "label": "Sakura",
        "chassis_fill": "#130f1a",
        "chassis_border": "#36274a",
        "chassis_plate": "#0b0810",
        "header_fill": "#1b1526",
        "header_border": "#3e2d54",
        "header_text": "#bda8d6",
        "header_pill_fill": "#271e36",
        "header_pill_hover": "#372a4d",
        "header_pill_text": "#f5ebff",
        "header_accent": "#f472b6",
        "banner_fill": "#231730",
        "banner_border": "#f472b6",
        "banner_text": "#ffe8f5",
        "idle": {
            "alpha": KeyColors(top="#231b30", base="#161020", border="#3e3054", text="#f3e8ff"),
            "mod": KeyColors(top="#1a1424", base="#100c17", border="#302442", text="#a994c4"),
            "accent": KeyColors(top="#301a2d", base="#1f101d", border="#592e53", text="#fbcfe8"),
        },
        "active": KeyColors(top="#f472b6", base="#be185d", border="#fbcfe8", text="#260616"),
        "coach": KeyColors(top="#fde047", base="#a16207", border="#fef9c3", text="#241a02"),
        "fade_start": KeyColors(top="#34d399", base="#047857", border="#a7f3d0", text="#04261c"),
        "fade_mid": KeyColors(top="#0d9488", base="#115e59", border="#5eead4", text="#ecfdf5"),
        "led_on": "#34d399",
        "led_off": "#281f36",
        "led_text": "#816d9c",
        "mouse": {
            "body_fill": "#1a1424",
            "body_border": "#3b2c52",
            "divider": "#0d0912",
            "wheel_slot": "#09060d",
            "radar_bg": "#120d1a",
            "radar_ring": "#35274a",
            "radar_cross": "#221830",
            "dot_idle": "#695782",
            "dot_active": "#f472b6",
            "dot_fade": "#34d399",
            "vector_active": "#f9a8d4",
            "vector_fade": "#14b8a6",
        },
    },
    "arctic": {
        "label": "Arctic",
        "chassis_fill": "#0f141d",
        "chassis_border": "#2a374f",
        "chassis_plate": "#090c12",
        "header_fill": "#151c29",
        "header_border": "#2f3d57",
        "header_text": "#9db0cc",
        "header_pill_fill": "#1e283b",
        "header_pill_hover": "#2a3852",
        "header_pill_text": "#f1f5f9",
        "header_accent": "#e2e8f0",
        "banner_fill": "#172233",
        "banner_border": "#60a5fa",
        "banner_text": "#f1f5f9",
        "idle": {
            "alpha": KeyColors(top="#1d2536", base="#121824", border="#33415c", text="#e2e8f0"),
            "mod": KeyColors(top="#151c29", base="#0e121c", border="#27334a", text="#94a3b8"),
            "accent": KeyColors(top="#1e2d45", base="#131d2e", border="#36527d", text="#bae6fd"),
        },
        "active": KeyColors(top="#f8fafc", base="#94a3b8", border="#ffffff", text="#0f172a"),
        "coach": KeyColors(top="#38bdf8", base="#0284c7", border="#bae6fd", text="#061926"),
        "fade_start": KeyColors(top="#3b82f6", base="#1d4ed8", border="#93c5fd", text="#ffffff"),
        "fade_mid": KeyColors(top="#4f46e5", base="#312e81", border="#a5b4fc", text="#eef2ff"),
        "led_on": "#60a5fa",
        "led_off": "#1e293b",
        "led_text": "#64748b",
        "mouse": {
            "body_fill": "#151c29",
            "body_border": "#2f3d57",
            "divider": "#090d14",
            "wheel_slot": "#070a10",
            "radar_bg": "#0d121c",
            "radar_ring": "#293750",
            "radar_cross": "#1a2336",
            "dot_idle": "#52637d",
            "dot_active": "#f8fafc",
            "dot_fade": "#3b82f6",
            "vector_active": "#cbd5e1",
            "vector_fade": "#6366f1",
        },
    },
}

THEME_ORDER = ["cyber", "ember", "sakura", "arctic"]


def compute_fade_colors(
    theme: dict,
    role: str,
    progress: float,
) -> KeyColors:
    """Compute interpolated KeyColors at normalized fade progress in [0.0, 1.0]."""
    idle: KeyColors = theme["idle"].get(role, theme["idle"]["alpha"])
    fade_start: KeyColors = theme["fade_start"]
    fade_mid: KeyColors = theme["fade_mid"]

    p = max(0.0, min(1.0, progress))
    split = 0.38
    if p <= split:
        local_t = p / split
        return blend_key_colors(fade_start, fade_mid, local_t)
    local_t = (p - split) / (1.0 - split)
    eased = 1.0 - (1.0 - local_t) * (1.0 - local_t)
    return blend_key_colors(fade_mid, idle, eased)
