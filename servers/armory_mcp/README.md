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

## Blender Extension
Install `armory_mcp/dist/armory_mcp-1.3.0.zip` (Blender 4.2+) or `armory_mcp/dist/armory_mcp_legacy-1.3.0.zip` (legacy) inside Blender. See `armory_mcp/extension/README.md` for details.
