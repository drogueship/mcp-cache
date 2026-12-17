"""Standalone MCP server for Santa's Little Helper (with zero-dependency stdio fallback)."""

from __future__ import annotations

import argparse
import inspect
import json
import sys
from typing import Any, Callable, Dict, List, Optional, Tuple

from .santas_helper import SantasHelper

SERVER_INSTRUCTIONS = (
    "Santa's Little Helper: Ninite-style unattended Linux provisioning script generator "
    "with package catalog lookup, offline .deb support, URL auditing, and optional tmux staging."
)


def _tool_input_schema(fn: Callable[..., Any]) -> Dict[str, Any]:
    sig = inspect.signature(fn)
    props: Dict[str, Any] = {}
    required: List[str] = []
    for name, param in sig.parameters.items():
        ann = str(param.annotation)
        jtype = "boolean" if "bool" in ann else ("integer" if "int" in ann else "string")
        props[name] = {"type": jtype}
        if param.default is inspect.Parameter.empty:
            required.append(name)
    schema: Dict[str, Any] = {"type": "object", "properties": props}
    if required:
        schema["required"] = required
    return schema


def build_tool_registry() -> List[Tuple[str, str, Callable[..., str]]]:
    helper = SantasHelper()

    def santas_helper_catalog() -> str:
        """List the full Ninite-style Linux package & utility catalog grouped by category."""
        return json.dumps(helper.get_catalog(), indent=2)

    def santas_helper_generate_script(
        packages: str = "curl,git,tmux,ohmybash",
        offline_deb_dir: str = "",
        custom_installer_urls: str = "",
        audit_urls: bool = False,
        stage_tmux: str = "",
    ) -> str:
        """Compile selected packages into a portable bash provisioning script (and optionally stage in tmux)."""
        pkg_list: List[str] = [p.strip() for p in packages.split(",") if p.strip()]
        url_list: List[str] = [u.strip() for u in custom_installer_urls.split(",") if u.strip()]
        script = helper.generate_provisioning_script(
            selected_keys=pkg_list,
            offline_deb_dir=offline_deb_dir or None,
            custom_installer_urls=url_list or None,
            audit_urls=audit_urls,
        )
        tmux_res = helper.stage_to_tmux(script, target_pane=stage_tmux) if stage_tmux else None
        return json.dumps(
            {
                "packages": pkg_list,
                "bytes": len(script.encode("utf-8")),
                "tmux": tmux_res,
                "script": script,
            },
            indent=2,
        )

    def santas_helper_audit_url(url: str) -> str:
        """Fetch and run a static risk scan on a custom installer URL before including it in a provisioning script."""
        return json.dumps(helper.audit_custom_url(url), indent=2)

    fns = [santas_helper_catalog, santas_helper_generate_script, santas_helper_audit_url]
    return [(fn.__name__, (fn.__doc__ or "").strip(), fn) for fn in fns]


class StdioMCPFallbackServer:
    """Pure-stdlib JSON-RPC 2.0 stdio MCP server."""

    def __init__(self, registry: List[Tuple[str, str, Callable[..., str]]]) -> None:
        self._tools = {name: (doc, fn) for name, doc, fn in registry}

    def handle_request(self, msg: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        method = msg.get("method")
        req_id = msg.get("id")
        params = msg.get("params") or {}
        if method == "notifications/initialized" or (str(method or "").startswith("notifications/") and req_id is None):
            return None
        if method == "ping":
            return {"jsonrpc": "2.0", "id": req_id, "result": {}}
        if method == "initialize":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": "2025-03-26",
                    "capabilities": {"tools": {"listChanged": False}},
                    "serverInfo": {"name": "SantasHelperMCP", "version": "0.2.0"},
                    "instructions": SERVER_INSTRUCTIONS,
                },
            }
        if method == "tools/list":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "tools": [
                        {"name": name, "description": doc, "inputSchema": _tool_input_schema(fn)}
                        for name, (doc, fn) in self._tools.items()
                    ]
                },
            }
        if method == "tools/call":
            tname = params.get("name")
            args = params.get("arguments") or {}
            if tname not in self._tools:
                return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Unknown tool: {tname}"}}
            _doc, fn = self._tools[tname]
            try:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {"content": [{"type": "text", "text": str(fn(**args))}], "isError": False},
                }
            except Exception as exc:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {"content": [{"type": "text", "text": json.dumps({"ok": False, "error": str(exc)})}], "isError": True},
                }
        return None if req_id is None else {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}

    def run_stdio(self) -> None:
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
            except json.JSONDecodeError as exc:
                sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}}) + "\n")
                sys.stdout.flush()
                continue
            resp = self.handle_request(msg)
            if resp is not None:
                sys.stdout.write(json.dumps(resp) + "\n")
                sys.stdout.flush()


def create_server():
    from mcp.server.fastmcp import FastMCP

    mcp = FastMCP("SantasHelperMCP", instructions=SERVER_INSTRUCTIONS)
    for _name, _doc, fn in build_tool_registry():
        mcp.tool()(fn)
    return mcp


def main(argv: Optional[List[str]] = None) -> None:
    parser = argparse.ArgumentParser(description="Santa's Little Helper standalone MCP server")
    parser.add_argument("--transport", choices=["stdio", "streamable-http"], default="stdio")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8094)
    parser.add_argument("--fallback-stdio", action="store_true")
    args = parser.parse_args(argv)

    if args.fallback_stdio:
        StdioMCPFallbackServer(build_tool_registry()).run_stdio()
        return

    try:
        mcp = create_server()
    except ImportError:
        if args.transport == "streamable-http":
            raise RuntimeError("`mcp` package is required for streamable-http transport (pip install mcp).")
        StdioMCPFallbackServer(build_tool_registry()).run_stdio()
        return

    if args.transport == "streamable-http":
        mcp.settings.host = args.host
        mcp.settings.port = args.port
        mcp.run(transport="streamable-http")
    else:
        mcp.run()


if __name__ == "__main__":
    main()
