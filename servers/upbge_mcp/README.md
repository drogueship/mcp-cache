# `upbge_mcp`

Standalone zero-API UPBGE (`bpy` + 60 FPS `bge` live game loop) MCP bridge on port `9879`.

## Install
```bash
pip install -e .
```

## Run
```bash
# stdio (default — for MCP clients & mcp-proxy)
upbge-mcp
# or: python -m upbge_mcp.server

# Streamable HTTP
python -m upbge_mcp.server --transport streamable-http --port 8091
```

## UPBGE Extension / Add-on
- **Auto-install (zero dependencies):** `python3 ../../scripts/install_blender_plugins.py` (or `--download-upbge-036` to fetch UPBGE `v0.36.1` from GitHub Releases and install `upbge_mcp_legacy-1.3.0.zip` automatically).
- **Manual:**
  - **UPBGE `0.36.1` (Blender 3.6 LTS):** Download from [GitHub Release `v0.36.1`](https://github.com/UPBGE/upbge/releases/tag/v0.36.1) and install `upbge_mcp/dist/upbge_mcp_legacy-1.3.0.zip`.
  - **UPBGE `0.4x / 0.5x` (Blender 4.2+):** Install `upbge_mcp/dist/upbge_mcp-1.3.0.zip`.

See [`upbge_mcp/extension/README.md`](upbge_mcp/extension/README.md) and the root [`COMPATIBILITY.md`](../../COMPATIBILITY.md) for direct download links, SHA-256 checksums, and headless CLI install commands.

## Credits & License

This project is a fork/derivative work based on [mcp-for-blender](https://github.com/ahujasid/mcp-for-blender), adapted to support UPBGE workflows.

* **License:** Distributed under the **GPL-3.0-or-later** license. See the [LICENSE](LICENSE) file for details.
* **Modifications:** Modified from the original upstream project (December 2026) to add UPBGE support and custom tooling. All original copyright notices have been retained.
