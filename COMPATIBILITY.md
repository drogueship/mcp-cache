# Compatibility & Download Matrix (3D Engines & Host Plugins)

This document is designed for both humans and coding agents to download the right host binaries (UPBGE, Blender, Armory3D SDK) and install the matching bundled MCP helper plugin from each server's `dist/` directory.

---

## One-Command Auto-Installer (Zero Dependencies)

Run [`scripts/install_blender_plugins.py`](scripts/install_blender_plugins.py) with standard Python 3 (no `pip install` needed). It auto-detects your installed Blender & UPBGE binaries, verifies SHA-256 checksums against `build_report.json`, picks the right `dist/` zip (legacy `< 4.2` vs modern `4.2+`), and installs + enables it headlessly:

```bash
# Preview what will be installed into all detected Blender / UPBGE installs (no changes):
python3 scripts/install_blender_plugins.py --dry-run

# Auto-detect all local Blender & UPBGE installs and install the matching MCP helper plugins:
python3 scripts/install_blender_plugins.py

# Target specific binaries (e.g. Blender 4.3.2 + Armory2612 SDK, and/or UPBGE 0.36.1):
python3 scripts/install_blender_plugins.py --blender /path/to/blender-4.3.2/blender --download-armory-sdk
python3 scripts/install_blender_plugins.py --download-upbge-036

# Machine-readable JSON output (for coding agents):
python3 scripts/install_blender_plugins.py --dry-run --json
```

---

## Quick Compatibility Matrix

| Stack | Host Version | Recommended Download | Bundled MCP Helper (`dist/`) | Port |
| --- | --- | --- | --- | --- |
| **UPBGE 0.36.1** *(Blender 3.6 LTS)* | UPBGE `0.36.1` | GitHub Release [`v0.36.1`](https://github.com/UPBGE/upbge/releases/tag/v0.36.1) *(preferred over MEGA)* | `servers/upbge_mcp/upbge_mcp/dist/upbge_mcp_legacy-1.3.0.zip` | `9879` |
| **UPBGE 0.4x / 0.5x** *(Blender 4.2+)* | UPBGE `0.4x+` | [UPBGE GitHub Releases](https://github.com/UPBGE/upbge/releases) | `servers/upbge_mcp/upbge_mcp/dist/upbge_mcp-1.3.0.zip` | `9879` |
| **Blender 4.2 LTS / 4.3.2 / 4.5 LTS + Armory3D** | Blender `4.2+` | [`Armory2612.zip`](https://github.com/armory3d/armory_legacy/releases/download/26.12/Armory2612.zip) (`armory3d/armory_legacy` tag `26.12`) | `servers/armory_mcp/armory_mcp/dist/armory_mcp-1.3.0.zip` | `9877` |
| **Blender 3.6 LTS + Armory3D** | Blender `3.6 LTS` | [`armory3d/armory_legacy`](https://github.com/armory3d/armory_legacy) (or Blender 3.6 add-on store) | `servers/armory_mcp/armory_mcp/dist/armory_mcp_legacy-1.3.0.zip` | `9877` |

> **Port Co-existence:** `armory_mcp` (`9877`), `upbge_mcp` (`9879`), and community `blender-mcp` (`9876`) run side-by-side without port conflicts.

---

## Bundled Plugin Archives & SHA-256 Checksums

Recorded from `build_report.json` in each server's `dist/` directory:

| Archive Path | Target | SHA-256 |
| --- | --- | --- |
| `servers/upbge_mcp/upbge_mcp/dist/upbge_mcp_legacy-1.3.0.zip` | UPBGE 0.36 / Blender 3.6 LTS (legacy add-on) | `191cd3973f79525659a7474c1441021edcd223eb48a7a99542d50c25fc1e6407` |
| `servers/upbge_mcp/upbge_mcp/dist/upbge_mcp-1.3.0.zip` | UPBGE 0.4x / 0.5x (Blender 4.2+ Extension) | `4e84440175b6be8942311b44f2042397c207f25f3b341e76e3e3d738edfbe6fe` |
| `servers/armory_mcp/armory_mcp/dist/armory_mcp_legacy-1.3.0.zip` | Blender 2.80–3.6 LTS (legacy add-on) | `d2b762d4a4955f7f4cd7ae2d924fb86a4ff5389dd4acd39059110ca9ec11ee12` |
| `servers/armory_mcp/armory_mcp/dist/armory_mcp-1.3.0.zip` | Blender 4.2+ / 4.3.2 / 4.5 LTS (Extension) | `806d948d07bae550ee32e33ccb3f68d35d7b287e32f9faf352e67e3db048b99c` |

---

## 1. UPBGE `0.36.1` (Blender 3.6 LTS) — Download & Plugin Setup

Prefer the **GitHub Release `v0.36.1`** over MEGA.nz mirrors (no bandwidth quota, scriptable via `curl`/`wget`).

### Direct GitHub Release Downloads
- **Linux x86_64:**
  ```bash
  mkdir -p ~/apps/upbge-0.36.1
  curl -fL "https://github.com/UPBGE/upbge/releases/download/v0.36.1/upbge-0.36.1-linux-x86_64.tar.xz" \
    -o /tmp/upbge-0.36.1-linux-x86_64.tar.xz
  tar -xf /tmp/upbge-0.36.1-linux-x86_64.tar.xz -C ~/apps/upbge-0.36.1 --strip-components=1
  ```
- **Windows x86_64:**
  ```powershell
  curl.exe -fL "https://github.com/UPBGE/upbge/releases/download/v0.36.1/upbge-0.36.1-windows-x86_64.7z" -o upbge-0.36.1-windows-x86_64.7z
  # Extract with 7z: 7z x upbge-0.36.1-windows-x86_64.7z -oC:\Apps\upbge-0.36.1
  ```

### Install the `upbge_mcp` Legacy Helper Add-on
- **UI method (Blender 3.6 / UPBGE 0.36.1):**
  1. Open UPBGE → **Edit → Preferences → Add-ons → Install...**
  2. Select `servers/upbge_mcp/upbge_mcp/dist/upbge_mcp_legacy-1.3.0.zip`.
  3. Enable **UPBGE MCP** and save preferences (opens loopback port `9879`).
- **Headless CLI method (for agents):**
  ```bash
  ~/apps/upbge-0.36.1/blender --background --python-expr \
    "import bpy; bpy.ops.preferences.addon_install(filepath='/ABS/PATH/to/servers/upbge_mcp/upbge_mcp/dist/upbge_mcp_legacy-1.3.0.zip', overwrite=True); bpy.ops.preferences.addon_enable(module='upbge_mcp'); bpy.ops.wm.save_userpref()"
  ```

### Optional MEGA.nz Fallback (Older Archived UPBGE Builds Only)
If you specifically need an experimental UPBGE build hosted only on `mega.nz`, **`megatools` (`1.11.5+`)** is available in Debian Trixie `main` with zero background daemon:
```bash
sudo apt update && sudo apt install -y megatools
megatools dl 'https://mega.nz/file/...'   # wrap URL in single quotes
```

---

## 2. Blender `4.2+` / `4.3.2` + Armory3D (`Armory2612.zip`) — Download & Plugin Setup

> **Version notes:**
> - `armory_legacy` is in Blender 3.6's add-on store, **not** in Blender 4.3.2's built-in Extensions store — on Blender `4.2+` / `4.3.2`, download `Armory2612.zip` from GitHub Releases and install from disk.
> - Armory primarily targets Blender **LTS** versions (`3.6 LTS`, `4.2 LTS`, `4.5 LTS`). `Armory2612.zip` can be installed into **4.3.2**, but if 4.3.2 triggers a Blender Python/shader API mismatch, fall back to **Blender 4.2 LTS** (or **3.6 LTS** with `armory_mcp_legacy-1.3.0.zip`).
> - **Critical:** `Armory2612.zip` is the **full SDK archive** — **unzip it first** and install `armory.py` inside Blender, do **not** pass `Armory2612.zip` directly to Blender's zip installer.

### Step 1 — Download & Extract Armory3D SDK (`26.12`)
- **Linux:**
  ```bash
  mkdir -p ~/ArmorySDK
  curl -fL "https://github.com/armory3d/armory_legacy/releases/download/26.12/Armory2612.zip" \
    -o /tmp/Armory2612.zip
  unzip -q /tmp/Armory2612.zip -d ~/ArmorySDK
  # Find armory.py inside the extracted SDK:
  find ~/ArmorySDK -maxdepth 4 -name "armory.py"
  ```
- **Windows (PowerShell):**
  ```powershell
  New-Item -ItemType Directory -Force -Path C:\ArmorySDK | Out-Null
  curl.exe -fL "https://github.com/armory3d/armory_legacy/releases/download/26.12/Armory2612.zip" -o C:\ArmorySDK\Armory2612.zip
  Expand-Archive -Path C:\ArmorySDK\Armory2612.zip -DestinationPath C:\ArmorySDK -Force
  ```

### Step 2 — Install `armory.py` Inside Blender
1. Open Blender → **Edit → Preferences → Add-ons → (▾ menu) → Install from Disk...**
2. Select the extracted `armory.py` (typically under `~/ArmorySDK/armsdk/armory.py` or `~/ArmorySDK/armsdk/armory/blender/addon/armory.py`).
3. Enable **Armory**, verify **SDK Path** points to your extracted `armsdk` folder (or set `ARMORY_SDK_PATH`), and save preferences.

### Step 3 — Install the `armory_mcp` Helper Extension (Port `9877`)
You must also install our MCP helper zip so Blender exposes the `127.0.0.1:9877` bridge:

- **For Blender 4.2+ / 4.3.2 (Modern Extension):**
  - **UI:** **Edit → Preferences → Get Extensions → (▾ menu) → Install from Disk...** → select `servers/armory_mcp/armory_mcp/dist/armory_mcp-1.3.0.zip`.
  - **Headless CLI (Blender 4.2+):**
    ```bash
    blender --command extension install-file -r user_default -e \
      /ABS/PATH/to/servers/armory_mcp/armory_mcp/dist/armory_mcp-1.3.0.zip
    ```
- **For Blender 3.6 LTS (Legacy Add-on):**
  - **UI:** **Edit → Preferences → Add-ons → Install...** → select `servers/armory_mcp/armory_mcp/dist/armory_mcp_legacy-1.3.0.zip` and enable **Armory MCP**.
  - **Headless CLI (Blender 3.6):**
    ```bash
    blender --background --python-expr \
      "import bpy; bpy.ops.preferences.addon_install(filepath='/ABS/PATH/to/servers/armory_mcp/armory_mcp/dist/armory_mcp_legacy-1.3.0.zip', overwrite=True); bpy.ops.preferences.addon_enable(module='armory_mcp'); bpy.ops.wm.save_userpref()"
    ```

---

## 3. Pebble SDK, `pebble-tool` & QEMU Emulator — Auto-Installer (Zero Dependencies)

Run [`scripts/install_pebble_sdk.py`](scripts/install_pebble_sdk.py) with standard Python 3 (no `pip install` needed). It checks host OS, Linux distro (`libglib2.0-0t64` on Debian 13 `trixie`+ vs `libglib2.0-0` on older apt distros, `dnf` on Fedora, `brew` on macOS), **glibc `>= 2.38`**, Node.js, `uv`, `pebble-tool` (pinned to **Python 3.13** to avoid Python 3.14 breakage), and active Pebble SDKs — automatically bridging through WSL2 on Windows:

```bash
# Preflight check & preview planned steps (no changes):
python3 scripts/install_pebble_sdk.py --dry-run

# Full install (system QEMU/SDL2/sndio libs + uv + pebble-tool Python 3.13 + latest SDK):
python3 scripts/install_pebble_sdk.py

# Skip apt/dnf/brew (non-root user who already has system libs):
python3 scripts/install_pebble_sdk.py --skip-system-deps

# Windows targeting a specific WSL2 distro, with machine-readable JSON for agents:
python scripts/install_pebble_sdk.py --wsl-distro Debian --dry-run --json
```

| Requirement | Supported / Checked By Installer |
| --- | --- |
| **Linux / WSL2 glibc** | `>= 2.38` (Debian 13 `trixie`+, Ubuntu 24.04+; warns if older like Ubuntu 22.04) |
| **`pebble-tool` Python** | Pinned to `--python 3.13` via `uv` (`3.10–3.13` supported; avoids `3.14+` errors) |
| **Windows** | Runs automatically inside WSL2 (`wsl -u root` for `apt-get`, normal WSL user for `uv` / `pebble-tool` / `pebble sdk install`) |
| **macOS** | Native Homebrew (`node`, `libpng`) + `uv` + `pebble-tool` + SDK |

---

## 4. Agent Verification Checklist

After launching Blender, UPBGE, or Pebble SDK:
- **Armory MCP (`9877`):** call `get_target_info()` and `armory_status()` to confirm Blender version, `armory` add-on readiness, and SDK path.
- **UPBGE MCP (`9879`):** call `get_target_info()` and `get_addon_status()` to confirm `target_family` (`upbge_0_36`, `upbge_0_4x`, `upbge_0_5x`) and `runtime_mode` (`upbge_bpy` vs `upbge_bge`).
- **Pebble MCP:** call `pebble_health()` to confirm native vs. WSL2 bridge mode, `pebble --version`, and active SDK (`pebble sdk list`).
