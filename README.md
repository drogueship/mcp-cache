# MCP Cache — Installable MCP Server Collection

A standalone cache of self-contained Model Context Protocol (MCP) servers packaged for one-click installation via [`mcp-proxy`](https://github.com/drogueship/mcp-proxy) or direct `pip install`.

Each server under `servers/<id>/` is an independent Python package with its own `pyproject.toml`, console entrypoint, and zero dependency on any monolith repo.

## Included Servers (`catalog.json`)

| ID | Category | Default Behavior / Notes | Install Path |
| --- | --- | --- | --- |
| [`hinged_firewall`](servers/hinged_firewall/README.md) | Security | **Admin config file generator by default (`--no-root` ON)**; generates `nftables`, `fail2ban`, `syslog-ng`, and Apache RewriteMap configs, with opt-in live execution | `servers/hinged_firewall` |
| [`hinged_helper`](servers/hinged_helper/README.md) | Sysadmin | Ninite-style Linux provisioning script generator + optional PHP UI | `servers/hinged_helper` |
| [`armory_mcp`](servers/armory_mcp/README.md) | 3D | Blender (`bpy`) + Armory3D SDK/exporters/traits bridge (port `9877`) | `servers/armory_mcp` |
| [`upbge_mcp`](servers/upbge_mcp/README.md) | 3D | UPBGE native `bpy` + 60 FPS `bge` live game-loop bridge (port `9879`) | `servers/upbge_mcp` |
| [`citadel_mcp`](servers/citadel_mcp/README.md) | Groupware | Citadel `citserver` (port `504`), CalDAV, CardDAV, GroupDAV | `servers/citadel_mcp` |
| [`gmail_mcp`](servers/gmail_mcp/README.md) | Groupware | IMAP/SMTP Gmail bridge (`GMAIL_DRY_RUN=True` by default) | `servers/gmail_mcp` |
| [`jsxc_mcp`](servers/jsxc_mcp/README.md) | Comms | JSXC 4.x / XMPP BOSH & WebRTC Jingle signaling | `servers/jsxc_mcp` |
| [`kanboard_mcp`](servers/kanboard_mcp/README.md) | Productivity | Kanboard v1 JSON-RPC 2.0 full board & task suite | `servers/kanboard_mcp` |
| [`keyshow_mcp`](servers/keyshow_mcp/README.md) | Streaming | Windows Raw Input hook, guarded Win32 `SendInput`, vision & overlay | `servers/keyshow_mcp` |
| [`kiwix_mcp`](servers/kiwix_mcp/README.md) | Docs | `kiwix-serve` offline `.zim` search, suggest, article reader & Zimit | `servers/kiwix_mcp` |
| [`obs_mcp`](servers/obs_mcp/README.md) | Streaming | Pure-Python OBS Studio WebSocket v5 controller (port `4455`) | `servers/obs_mcp` |
| [`pebble_mcp`](servers/pebble_mcp/README.md) | Embedded | Pebble SDK CLI, QEMU emulator, WSL2 bridge & bundled docs | `servers/pebble_mcp` |
| [`tmux_mcp`](servers/tmux_mcp/README.md) | Sysadmin | `tmux` / `psmux` session control, clean capture & admin recipes | `servers/tmux_mcp` |

## Use with `mcp-proxy`

In the `mcp-proxy` dashboard, open the **📦 MCP Cache Catalog** tab and paste this repository's Git URL (or a local path to a clone of this repo). The proxy reads `catalog.json` and lets you install, set up `.venv`, and toggle individual MCP servers on demand.

## Install a Single Server Directly via `pip`

```bash
# From GitHub:
pip install "git+https://github.com/drogueship/mcp-cache.git#subdirectory=servers/hinged_firewall"

# Or from a local clone:
pip install -e ./servers/hinged_firewall
hinged-firewall-mcp
```

## Compatibility & Zero-Dependency Auto-Installers

See [COMPATIBILITY.md](COMPATIBILITY.md) for the UPBGE (`v0.36.1` / `0.4x+`), Blender (`3.6 LTS` / `4.2+` / `4.3.2`) + Armory3D (`Armory2612.zip`), and Pebble SDK (`pebble-tool` + QEMU) matrix, or run the zero-dependency auto-installers directly:

```bash
# Blender & UPBGE MCP plugins:
python3 scripts/install_blender_plugins.py --dry-run   # preview detected Blender/UPBGE installs
python3 scripts/install_blender_plugins.py             # install matching dist/ plugins automatically

# Pebble SDK, pebble-tool (Python 3.13) & QEMU emulator:
python3 scripts/install_pebble_sdk.py --dry-run        # preflight glibc/OS/tools & preview steps
python3 scripts/install_pebble_sdk.py                  # install system libs, uv, pebble-tool & SDK
```

## Validate the Cache

```bash
python scripts/validate_cache.py
```

## License

Licensed under the [GNU General Public License v3.0 (GPL-3.0-or-later)](LICENSE).
