# KeyShow MCP — Windows Input Hook, Vision, Interaction & OBS Studio MCP Server

> Forked from KeyShow and upgraded into a full **Model Context Protocol (MCP)** server + live streaming overlay for **OBS Studio**, **screen & webcam watching**, **safe desktop interaction**, and **AI co-hosting**.

## What It Does

1. **Global Input Hook & Telemetry (KeyShow Base)**
   - Non-blocking Win32 Raw Input (`WM_INPUT` + `RIDEV_INPUTSINK`) + `GetAsyncKeyState` engine forked directly from KeyShow.
   - Real-time event ring buffer (`key_down`, `key_up`, `mouse_down`, `mouse_up`, `wheel`), live pressed keys, cursor position, lock LEDs, active foreground window, idle time, and **KPM / CPM / APM** streaming metrics.
2. **Watch Screen & Webcam (Multimodal MCP Vision)**
   - **Screen capture**: Pure Win32 GDI (`BitBlt` + `GetDIBits` + pure-Python PNG encoder, auto-accelerated by Pillow if installed). Supports primary monitor, all monitors, specific windows, or pixel regions.
   - **Webcam capture**: Automatically grabs live frames from your **OBS Studio webcam source** (`GetSourceScreenshot`) when OBS is connected — avoiding Windows exclusive DirectShow camera locks! Falls back to OpenCV (`cv2`), `ffmpeg` DirectShow, or pure Win32 VFW (`avicap32.dll`).
   - **Continuous Visual Watcher**: Background polling thread watching your screen, webcam, or any OBS source with frame-diff motion & scene-change detection.
3. **Safe Input Interaction (`Win32 SendInput`)**
   - Send key taps, hotkeys (`CTRL+SHIFT+M`, `F13`), Unicode text typing, smooth mouse moves, clicks, drag-and-drop, scrolling, and window focusing.
   - **Built-in Safety**: Arm/disarm via `input_safety` or `--safe-mode`, automatic held-key tracking, and an instant global **Panic Kill-Switch hotkey (`CTRL + ALT + PAUSE`)** that immediately disarms injection and releases all held keys.
4. **OBS Studio WebSocket v5 Control (Zero External Deps)**
   - Pure-Python RFC 6455 WebSocket + OBS WebSocket v5 client (works out of the box with OBS Studio 28+ on `ws://127.0.0.1:4455`).
   - Control scenes & Studio Mode, show/hide/transform sources, update **Text (GDI+/FreeType) sources live** (AI captions, shoutouts, dynamic counters), refresh Browser sources, mute/adjust audio inputs, start/stop stream/record/replay/virtual-cam, trigger OBS hotkeys, and **grab screenshots of any OBS scene or source**.
5. **Upgraded KeyShow Streaming Overlay & Stream Director**
   - Retains all KeyShow 3D mechanical keycaps, themes (`Cyber`, `Ember`, `Sakura`, `Arctic`), layouts (`Full + Numpad`, `Compact 65%`, `Gaming FPS`), and mouse radar.
   - Adds **`F6` OBS Chroma Key modes** (`Transparent`, `Chroma Green`, `Chroma Magenta`, `Chroma Blue`) for crisp OBS Window Capture compositing.
   - **Live AI/Stream Banner** strip and **Coached Key Highlighting** controlled in real time via MCP (`overlay_control`).
   - **Input-to-OBS Triggers (`stream_trigger`)**: Bind any global hotkey (e.g., `F13` or `CTRL+ALT+R`) to switch OBS scenes, save replay clips with an overlay toast, toggle mic mute, or drop an AI co-host cue.
   - **OBS Scene -> Overlay Sync (`stream_scene_sync`)**: Automatically switch KeyShow between `gaming` and `full` layouts (and themes) whenever you switch OBS scenes.

---

## Quick Start

### 1. Enable OBS Studio WebSocket Server
In OBS Studio 28+: **Tools → WebSocket Server Settings → Enable WebSocket Server** (default port `4455`). Set `OBS_WS_PASSWORD` if you configured a password.

### 2. Run the MCP Server
```bash
# Standard stdio MCP (uses FastMCP if `mcp` is installed, or built-in zero-dep JSON-RPC 2.0 stdio fallback!)
python -m keyshow_mcp serve

# Streamable HTTP MCP (for web/proxy clients)
python -m keyshow_mcp serve --transport streamable-http --port 8095

# Start with input injection disarmed until explicitly armed
python -m keyshow_mcp serve --safe-mode
```

### 3. Run the Live Streaming Overlay (Optional / Alongside MCP)
```bash
# Transparent desktop overlay + live MCP bridge on 127.0.0.1:9881
python -m keyshow_mcp overlay

# Start directly in OBS Chroma Green mode for clean Window Capture
python -m keyshow_mcp overlay --chroma chroma_green
```

Overlay hotkeys:
- **`F6`** — Cycle OBS background (`Transparent` → `Chroma Green` → `Chroma Magenta` → `Chroma Blue`)
- **`F7`** — Cycle theme (`Cyber` → `Ember` → `Sakura` → `Arctic`)
- **`F8`** — Toggle Click-Through Lock
- **`F9`** — Cycle layout (`Full + Numpad` → `Compact 65%` → `Gaming FPS`)
- **`F10`** — Save config & quit
- **`CTRL + ALT + PAUSE`** — Global MCP Panic Kill-Switch (disarms input injection & releases held keys)

---

## MCP Client Configuration Example

```json
{
  "mcpServers": {
    "keyshow": {
      "command": "python",
      "args": ["-m", "keyshow_mcp", "serve"],
      "cwd": "/path/to/keyshow_mcp",
      "env": {
        "OBS_WS_HOST": "127.0.0.1",
        "OBS_WS_PORT": "4455",
        "OBS_WS_PASSWORD": ""
      }
    }
  }
}
```

## MCP Tools Overview (23 Tools)

| Category | Tools |
|---|---|
| **Input Hook** | `input_state`, `input_events`, `input_metrics` |
| **Interaction** | `input_safety`, `input_key`, `input_type`, `input_mouse`, `focus_window` |
| **Vision & Watch** | `list_displays_and_webcams`, `watch_screen`, `watch_webcam`, `watch_obs_source`, `watcher_control` |
| **OBS Studio** | `obs_connect`, `obs_scenes`, `obs_sources`, `obs_audio`, `obs_stream_control`, `obs_events`, `obs_raw_request` |
| **Streaming & Overlay** | `overlay_control`, `stream_trigger`, `stream_scene_sync` |

## Streaming Ideas
- **AI Co-Host that sees your game + face cam**: Call `watch_obs_source` / `watch_webcam` + `input_metrics` to react to high-APM moments and post live commentary onto an OBS Text source (`obs_sources(action="set_text", ...)`) or KeyShow banner (`overlay_control(action="banner", ...)`).
- **Interactive Tutorial Stream**: Call `overlay_control(action="highlight_keys", keys=["LCTRL", "LSHIFT", "P"], duration_s=6)` to illuminate shortcuts in gold right on the mechanical keyboard overlay.
- **Auto-Adapting Overlay**: Map `"Gameplay"` → `gaming` + `ember` and `"Coding"` → `full` + `cyber` with `stream_scene_sync`.

## License & Attribution
Licensed under the [GNU General Public License v3.0](LICENSE). Forked from KeyShow.
