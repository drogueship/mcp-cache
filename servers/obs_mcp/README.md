# Vanilla OBS MCP — OBS Studio Streaming MCP Server

> Clean fork of [`code/keyshow_mcp`](../keyshow_mcp) focused on **OBS Studio WebSocket v5 streaming & production control**:
> - **No OS input hooks** (no Raw Input, no keyboard/mouse logging, no `SendInput`, no `ctypes`)
> - **Toggleable OBS source peeks (`obs_peek`)**: let the LLM see any OBS scene, game capture, or webcam source on stream — and flip peeks **ON/OFF** at any time (`obs_connect(action="set_peeks", allow_peeks=False)`, `--no-peeks`, or `OBS_MCP_ALLOW_PEEKS=0`)
> - **Zero external dependencies** (pure-Python RFC 6455 WebSocket + OBS WebSocket v5 auth, cross-platform on Windows, Linux, and macOS)

## Features (14 MCP Tools)

| Tool | Purpose |
|---|---|
| `obs_connect` | Connect, disconnect, inspect full OBS status (version, FPS, CPU, skipped frames, stream/record/replay/vcam, active scene, profile, scene collection), or toggle `allow_peeks` on/off |
| `obs_peek` | Grab a live image frame from any OBS scene, game capture, or webcam source (honors `allow_peeks` toggle) |
| `obs_scenes` | List, switch (program or preview), create, remove scenes; toggle Studio Mode & trigger transitions |
| `obs_transitions` | List scene transitions and set active transition or duration (ms) |
| `obs_sources` | List scene items/inputs, show/hide, lock/unlock, get/set transforms, update Text (GDI+/FreeType) overlays, update/refresh Browser sources |
| `obs_filters` | List and toggle OBS source/scene filters (blur, color grade, noise suppression, chroma key, etc.) |
| `obs_audio` | Full audio mixer overview, mute/unmute/toggle, volume (dB or multiplier), L/R balance, sync offset (ms), and monitoring mode |
| `obs_media` | Control media inputs (intros, stingers, music): status, play, pause, stop, restart, next, previous, seek |
| `obs_stream` | Start/stop/toggle streaming, recording (plus pause/resume/split), replay buffer (`save_replay`), virtual camera, and live CEA-608 `caption` text |
| `obs_profiles` | List and switch OBS profiles and scene collections |
| `obs_hotkeys` | List and trigger OBS hotkeys by name |
| `obs_macro` | Run multi-step streaming routines (scene switch + mute + text banner + filter + wait + replay) in one call |
| `obs_events` | Read recent live OBS WebSocket events |
| `obs_raw_request` | Escape hatch for any OBS WebSocket v5 RPC (screenshot RPCs honor `allow_peeks`) |

## Quick Start

1. In **OBS Studio 28+**: **Tools → WebSocket Server Settings → Enable WebSocket Server** (default port `4455`).
2. Run the MCP server:
   ```bash
   # Stdio MCP (uses FastMCP if `mcp` is installed, or built-in zero-dep JSON-RPC 2.0 fallback)
   python -m obs_mcp serve

   # Start with peeks disabled until you turn them on
   python -m obs_mcp serve --no-peeks

   # Streamable HTTP MCP
   python -m obs_mcp serve --transport streamable-http --port 8096

   # Quick connection & status check
   python -m obs_mcp status
   ```

## MCP Client Configuration Example

```json
{
  "mcpServers": {
    "obs": {
      "command": "python",
      "args": ["-m", "obs_mcp", "serve"],
      "cwd": "/path/to/obs_mcp",
      "env": {
        "OBS_WS_HOST": "127.0.0.1",
        "OBS_WS_PORT": "4455",
        "OBS_WS_PASSWORD": ""
      }
    }
  }
}
```

## Example Streaming Macro (`obs_macro`)

Switch to BRB, mute mic, update banner text, and send a live closed caption in one tool call:
```json
{
  "steps": [
    {"op": "scene", "scene_name": "BRB"},
    {"op": "mute", "input_name": "Mic/Aux", "muted": true},
    {"op": "text", "input_name": "StreamBanner", "text": "Be Right Back in 5!"},
    {"op": "caption", "text": "Taking a quick 5 minute break!"}
  ]
}
```

## License
Licensed under the [GNU General Public License v3.0](LICENSE).
