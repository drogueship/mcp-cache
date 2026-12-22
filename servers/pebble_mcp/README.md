# `pebble_mcp` — Pebble SDK, Virtual Watch (Emulator) & Offline Docs MCP Server

FastMCP server and Python client wrapping the official Pebble SDK (`pebble-tool` 5.x + SDK 4.44), the QEMU + `pypkjs` virtual watch emulator, and bundled offline developer documentation (`data/pebble-llms-full.txt` and `guides/*.md`).

This guide documents **all prerequisites, installation steps, environment gotchas, and tool workflows** so either a new human developer or a new LLM agent can build Pebble watchfaces/watchapps and run a virtual watch from scratch.

---

## 1. Requirements & Prerequisites (Read First)

| Requirement | Details |
| --- | --- |
| **Host OS** | **Linux** and **macOS** run the Pebble SDK natively. **Windows does NOT run the Pebble SDK natively** — **WSL2** with a modern Linux distro is required (`pebble_mcp` automatically bridges Windows calls into WSL2). |
| **Linux / WSL2 glibc** | **glibc >= 2.38** is required by the QEMU watch emulator. Use **Debian 13 (`trixie`)+** or **Ubuntu 24.04+**. (Ubuntu 22.04 ships glibc 2.35 and will fail to launch the emulator.) |
| **Python for `pebble-tool`** | **Python 3.10 – 3.13** inside Linux/WSL (Python 3.14+ is not supported by `pebble-tool`). Installing via `uv tool install pebble-tool --python 3.13` handles this automatically. |
| **Python for `pebble_mcp`** | **Python >= 3.10** on the host running the MCP server, plus `mcp>=1.26.0,<2`. |
| **Node.js & npm** | Required inside Linux/WSL for SDK JS dependencies, Alloy builds, and PebbleKit JS. |
| **Virtual Watch Display** | **GUI window on Windows:** WSLg (`DISPLAY=:0`, included with Windows 11 and updated Windows 10 WSL2). **Headless / CI / containers:** pass `vnc=True` (or set `PEBBLE_VNC=1`) to run `--vnc`. |
| **Shared Project Path (Windows)** | Keep Pebble project directories on the Windows filesystem (e.g. `C:\Users\<you>\Documents\code\my_watch`). WSL accesses it at `/mnt/c/Users/...`, and `pebble_mcp` translates Windows paths automatically so both Windows IDEs/LLMs and WSL `pebble` operate on the same files. |

### Critical Notes for New LLMs / Agents

1. **Check readiness first:** Call `pebble_health` (or run `PebbleManager().health()`). It verifies host OS, native vs. WSL bridge mode, `pebble --version`, and active SDKs (`pebble sdk list`).
2. **Windows sandbox restriction (`Wsl/E_ACCESSDENIED`):** Invoking `wsl.exe` from inside a restricted Windows AppContainer sandbox fails with `Wsl/E_ACCESSDENIED`. If you are an AI coding agent executing shell commands on Windows, WSL commands must run outside the sandbox (or run `pebble_mcp` itself inside WSL).
3. **Do not shadow PyPI `mcp`:** Because the parent folder in this repo is named `code/mcp/`, launching Python with `code/` as the working directory causes `import mcp` to resolve to `code/mcp/` instead of the installed `mcp` SDK. Always start `pebble_mcp.server` from `code/mcp/`, or install it editable (`pip install -e ./pebble_mcp`) and run `pebble-mcp`.
4. **How the virtual watch starts:** There is no separate `pebble start` command. Running `pebble_install(project_dir=..., emulator="emery")` automatically boots the QEMU watch emulator and `pypkjs` phone simulator in the background and installs the compiled `.pbw`.
5. **Non-interactive WSL `PATH`:** `uv` installs `pebble` into `~/.local/bin/pebble`, which is not on default `PATH` in non-interactive WSL shells. `pebble_mcp` automatically uses `wsl --exec sh -c 'export PATH="$HOME/.local/bin:$PATH"; ...'` (not `wsl -- ...`, which passes args through an outer shell).

---

## 2. Step-by-Step Installation (Step 1)

> **One-Command Auto-Installer (Zero Dependencies):** From the `mcp-cache` repo root, run `python3 scripts/install_pebble_sdk.py --dry-run` (to preflight glibc `>= 2.38`, distro `t64` libs, `uv`, `pebble-tool`, and SDKs) and `python3 scripts/install_pebble_sdk.py` to install automatically on Linux, macOS, or Windows (via WSL2). See [`COMPATIBILITY.md`](../../COMPATIBILITY.md) for flags.

### A. Windows via WSL2 (Recommended on Windows)

#### 1. Ensure WSL2 is installed (skip if you already have Debian 13+ or Ubuntu 24.04+)
From an elevated PowerShell prompt:
```powershell
wsl --install -d Debian
# Verify distro is WSL 2 and running:
wsl --list --verbose
```

#### 2. Install Linux build & QEMU emulator libraries inside WSL
Check glibc version (`>= 2.38`):
```bash
ldd --version | head -n 1
```

- **Debian 13 (`trixie`)+** *(note: `libglib2.0-0` was renamed to `libglib2.0-0t64` on Debian 13)*:
  ```bash
  sudo apt-get update
  sudo apt-get install -y build-essential nodejs npm libsdl2-2.0-0 libglib2.0-0t64 libpixman-1-0 zlib1g libsndio7.0 curl git
  ```
- **Ubuntu 24.04+**:
  ```bash
  sudo apt-get update
  sudo apt-get install -y build-essential nodejs npm libsdl2-2.0-0 libglib2.0-0 libpixman-1-0 zlib1g libsndio7.0 curl git
  ```

*(Tip from Windows PowerShell without a sudo prompt: `wsl -d Debian -u root -- apt-get update` and `wsl -d Debian -u root -- apt-get install -y ...`.)*

#### 3. Install `uv` and `pebble-tool` (as your normal WSL user, not root)
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
~/.local/bin/uv tool install pebble-tool --python 3.13
~/.local/bin/uv tool update-shell
```

#### 4. Install the latest Pebble SDK
```bash
~/.local/bin/pebble sdk install latest
```
This downloads the active SDK (e.g. `4.44`), Python venv, JS dependencies, and ARM cross-compiler toolchain.

#### 5. Verify the installation
Inside WSL:
```bash
~/.local/bin/pebble --version
~/.local/bin/pebble sdk list
```
Expected output: `Pebble Tool v5.x (active SDK: v4.44)` and `4.44 (active)`.

From Windows PowerShell (verifying the `pebble_mcp` automatic WSL bridge):
```powershell
Set-Location C:\Users\<you>\Documents\code\mcp
python -c "import json; from pebble_mcp import PebbleManager; print(json.dumps(PebbleManager().health(), indent=2))"
```
Expected: `"success": true`, `"execution_mode": "wsl"`, `"pebble_version": "Pebble Tool v5.x (active SDK: v4.44)"`.

---

### B. macOS (Native)
```bash
brew install node libpng
curl -LsSf https://astral.sh/uv/install.sh | sh
uv tool install pebble-tool --python 3.13
uv tool update-shell
pebble sdk install latest
```

### C. Fedora Linux (Native)
```bash
sudo dnf install -y nodejs SDL2 glib2 pixman zlib sndio gcc gcc-c++ make curl git
curl -LsSf https://astral.sh/uv/install.sh | sh
uv tool install pebble-tool --python 3.13
uv tool update-shell
pebble sdk install latest
```

### D. Install `pebble_mcp` Python Package
From `code/mcp/`:
```powershell
pip install -e ./pebble_mcp
```
Or install only its runtime dependency:
```powershell
pip install "mcp>=1.26.0,<2"
```

---

## 3. Configuration (Environment Variables)

All settings are optional; defaults work automatically on Windows (WSL2) and native Linux/macOS:

| Variable | Default | Description |
| --- | --- | --- |
| `PEBBLE_DEFAULT_EMULATOR` | `emery` | Default virtual watch platform when `emulator` is omitted. |
| `PEBBLE_USE_WSL` | `auto` | `auto` uses WSL on Windows when native `pebble` is absent. Set `1`/`true` to force WSL or `0`/`false` to disable. |
| `PEBBLE_WSL_DISTRO` | *(default WSL distro)* | Target a specific WSL distro (e.g. `Debian` or `Ubuntu`). |
| `PEBBLE_BIN` | `pebble` | Custom path/binary name for the `pebble` CLI. |
| `PEBBLE_VNC` | `0` | Set to `1`/`true` to append `--vnc` to emulator commands by default (headless/CI mode). |

---

## 4. Running the MCP Server

### Stdio transport (default — for Claude Desktop, Cursor, Antigravity, etc.)
```powershell
# If installed with `pip install -e ./pebble_mcp`:
pebble-mcp

# Or directly from `code/mcp/`:
Set-Location C:\Users\<you>\Documents\code\mcp
python -m pebble_mcp.server
```

### Streamable HTTP transport
```powershell
pebble-mcp --transport streamable-http --host 127.0.0.1 --port 8093
```

### Example MCP client configuration
```json
{
  "mcpServers": {
    "pebble": {
      "command": "python",
      "args": ["-m", "pebble_mcp.server"],
      "cwd": "C:/Users/<you>/Documents/code/mcp",
      "env": {
        "PEBBLE_WSL_DISTRO": "Debian",
        "PEBBLE_DEFAULT_EMULATOR": "emery"
      }
    }
  }
}
```

---

## 5. Target Platforms & Language Rules

| Platform | Watch Model | Resolution | Display | C SDK | Alloy (JS on Watch) |
| --- | --- | --- | --- | --- | --- |
| `aplite` | Pebble, Pebble Steel | 144 × 168 | B/W Rect | Yes | No |
| `basalt` | Pebble Time, Time Steel | 144 × 168 | 64-Color Rect | Yes | No |
| `chalk` | Pebble Time Round | 180 × 180 | 64-Color Round | Yes | No |
| `diorite` | Pebble 2 | 144 × 168 | B/W Rect | Yes | No |
| `flint` | Pebble 2 Duo | 144 × 168 | B/W Rect | Yes | No |
| `emery` | Pebble Time 2 | 200 × 228 | 64-Color Rect + Touch | Yes | **Yes** |
| `gabbro` | Pebble Round 2 | 260 × 260 | 64-Color Round + Touch | Yes | **Yes** |

- **Watchface vs. Watchapp:** Controlled by `pebble.watchapp.watchface` (`true`/`false`) in `package.json`. Watchfaces cannot receive button or touch events (Up/Down open the Timeline).
- **Alloy vs. C:** Use `template="alloy"` only when targeting `emery` and/or `gabbro`. Use `template="simple"` or `template="c"` for full multi-platform support.

---

## 6. Recommended LLM Workflow (Create → Build → Virtual Watch → Verify)

1. **Check environment:** Call `pebble_health`. If `success` is `false`, call `pebble_setup_guide` (or read `pebble://setup`).
2. **Consult offline docs before writing code:** Use `pebble_list_guides`, `pebble_get_guide`, `pebble_search_guides`, `pebble_search_docs`, or `pebble_read_doc_section` (bundled SDK 4.44 docs).
3. **Scaffold the project:**
   - Minimal C watchface: `pebble_new_project(name="my_face", template="simple", project_type="watchface", cwd="C:/path/to/parent")`
   - C watchapp with PebbleKit JS: `pebble_new_project(name="my_app", template="c", project_type="watchapp", javascript=True, cwd="...")`
   - Alloy JS watchface (`emery`/`gabbro`): `pebble_new_project(name="my_alloy_face", template="alloy", project_type="watchface", cwd="...")`
   - *(Automatically updates `package.json` `pebble.watchapp.watchface`.)*
4. **Edit source files** (`src/c/main.c` for C, `src/embeddedjs/main.js` for Alloy, `package.json` for metadata/resources).
5. **Compile:** `pebble_build(project_dir="C:/path/to/parent/my_face")` (optionally check memory with `pebble_analyze_size`).
6. **Boot virtual watch & install:** `pebble_install(project_dir="...", emulator="emery")`.
   - On Windows with WSLg, the emulator window opens automatically.
   - In headless mode, pass `vnc=True`.
7. **Inspect & test visually/programmatically:**
   - Capture screenshot without launching a GUI viewer: `pebble_screenshot(output_path="C:/path/to/shots/emery.png", emulator="emery", no_open=True)` (parent directory is created automatically).
   - Capture bounded logs: `pebble_logs(emulator="emery", timeout_seconds=5)`.
   - Simulate hardware/UI state: `pebble_emu_button(button="select", action="click")`, `pebble_emu_battery(percent=20, charging=True)`, `pebble_emu_bt_connection(connected=False)`, `pebble_emu_set_time(timestamp="10:09:30")`, `pebble_emu_timeline_quick_view(enabled=True)`, `pebble_emu_tap(direction="z+")`, `pebble_emu_accel(direction="tilt-left")`.
8. **Recover or clean up virtual watch:** If the emulator hangs, times out, or shows stale apps, call `pebble_kill()` followed by `pebble_wipe()`, then `pebble_install(...)` again.

---

## 7. MCP Tools & Resources Summary

- **Resources:** `pebble://setup`, `pebble://docs/llms-full`, `pebble://guides/{slug}`
- **Setup & SDK:** `pebble_health`, `pebble_setup_guide`, `pebble_sdk`, `pebble_doctor`
- **Project & Build:** `pebble_new_project`, `pebble_build`, `pebble_clean`, `pebble_analyze_size`, `pebble_package_install`
- **Virtual Watch Lifecycle:** `pebble_install`, `pebble_kill`, `pebble_wipe`, `pebble_ping`, `pebble_screenshot`, `pebble_logs`
- **Virtual Watch Simulation:** `pebble_emu_battery`, `pebble_emu_bt_connection`, `pebble_emu_button`, `pebble_emu_accel`, `pebble_emu_tap`, `pebble_emu_compass`, `pebble_emu_time_format`, `pebble_emu_set_time`, `pebble_emu_timeline_quick_view`, `pebble_emu_content_size`, `pebble_emu_app_config`, `pebble_emu_permission`, `pebble_send_app_message`, `pebble_insert_pin`, `pebble_delete_pin`
- **Offline Docs:** `pebble_search_docs`, `pebble_read_doc_section`, `pebble_list_guides`, `pebble_get_guide`, `pebble_search_guides`

---

## 8. Running Unit Tests

From `code/mcp/`:
```powershell
$env:PYTHONPATH = "C:\Users\<you>\Documents\code\mcp"
python -m unittest discover -s pebble_mcp/tests -v
```

---

## 9. Troubleshooting

- **`pebble: not found` in WSL:** Ensure `uv tool install pebble-tool --python 3.13` was run as the default WSL user (not `root`) so `~/.local/bin/pebble` exists.
- **Emulator fails to boot or shows stale app:** Run `pebble_kill(force=True)` then `pebble_wipe()`, then `pebble_install(...)`.
- **`GLIBC_2.38 not found`:** Upgrade the WSL distro to Debian 13 (`trixie`) or Ubuntu 24.04+.
- **`libsndio.so.7` or `libSDL2` missing when launching QEMU:** Re-run the `apt-get install` step in Section 2A.
- **`ModuleNotFoundError: No module named 'mcp.server.fastmcp'`:** You launched Python from `code/` where the local `code/mcp/` folder shadows the PyPI `mcp` package. `cd` into `code/mcp/` or install with `pip install -e ./pebble_mcp`.

---

## License & Documentation Attribution

- `pebble_mcp` server code is licensed under the [GNU General Public License v3.0](LICENSE).
- Bundled offline developer documentation under `pebble_mcp/data/pebble-llms-full.txt` and `pebble_mcp/guides/` is sourced from [developer.repebble.com](https://developer.repebble.com/) and remains subject to its upstream documentation terms.
