# `armory_mcp`

Standalone zero-API Blender (`bpy`) + Armory3D SDK/exporters/Haxe traits + multi-format 3D exporter MCP bridge on port `9877`.

## Install
```bash
pip install -e .
```

## Run
```bash
# stdio (default — for MCP clients & mcp-proxy)
armory-mcp
# or: python -m armory_mcp.server

# Streamable HTTP
python -m armory_mcp.server --transport streamable-http --port 8090
```

## Blender Extension & Armory3D SDK
- **Auto-install (zero dependencies):** `python3 ../../scripts/install_blender_plugins.py` (add `--download-armory-sdk` to fetch & unzip `Armory2612.zip`, install `armory.py`, and install the matching `armory_mcp` zip automatically).
- **Manual:**
  - **Blender `4.2+` / `4.3.2`:** Download [`Armory2612.zip`](https://github.com/armory3d/armory_legacy/releases/download/26.12/Armory2612.zip), **unzip it first**, install `armory.py` inside Blender, and install `armory_mcp/dist/armory_mcp-1.3.0.zip` via **Install from Disk**.
  - **Blender `3.6 LTS`:** Install Armory3D (`armory3d/armory_legacy`) and `armory_mcp/dist/armory_mcp_legacy-1.3.0.zip`.

See [`armory_mcp/extension/README.md`](armory_mcp/extension/README.md) and the root [`COMPATIBILITY.md`](../../COMPATIBILITY.md) for full compatibility notes, SHA-256 checksums, and headless CLI install commands.

## Credits & License

This project is a fork/derivative work based on [mcp-for-blender](https://github.com/ahujasid/mcp-for-blender), adapted to support Armory3D workflows.

* **License:** Distributed under the **GPL-3.0-or-later** license. See the [LICENSE](LICENSE) file for details.
* **Modifications:** Modified from the original upstream project (December 2026) to add Armory3D support and custom tooling. All original copyright notices have been retained.
