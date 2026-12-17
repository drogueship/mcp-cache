"""Standalone FastMCP server for tmux_mcp (Tmux + ANSI/watch stripping + Gemini CLI)."""

import argparse
import json
from typing import Optional
from mcp.server.fastmcp import Context, FastMCP

from tmux_mcp.client import GEMINI_CLI_GUIDE, TmuxManager, dispatch_tmux_tool

mcp = FastMCP(
    "TmuxMCP",
    instructions="Tmux session, window, pane, layout, clean ANSI/watch-stripped I/O, and Gemini CLI over-the-shoulder driver.",
)


@mcp.tool()
def tmux_list_sessions(ctx: Context) -> str:
    """List active tmux sessions."""
    return json.dumps(TmuxManager().list_sessions(), indent=2)


@mcp.tool()
def tmux_create_session(ctx: Context, session_name: Optional[str] = None, window_name: str = "main") -> str:
    """Create a detached tmux session."""
    return json.dumps(TmuxManager().create_session(session_name=session_name, window_name=window_name), indent=2)


@mcp.tool()
def tmux_list_windows(ctx: Context, session: Optional[str] = None) -> str:
    """List windows in a tmux session."""
    return json.dumps(TmuxManager().list_windows(session=session), indent=2)


@mcp.tool()
def tmux_split_pane(ctx: Context, target: str, vertical: bool = True) -> str:
    """Split a tmux pane vertically or horizontally."""
    return json.dumps(TmuxManager().split_pane(target=target, vertical=vertical), indent=2)


@mcp.tool()
def tmux_list_panes(ctx: Context, target: str) -> str:
    """List panes for a tmux window/session target."""
    return json.dumps(TmuxManager().list_panes(target=target), indent=2)


@mcp.tool()
def tmux_send_keys(
    ctx: Context,
    target: str,
    command: str = "",
    press_enter: bool = True,
    literal: bool = False,
    control_key: Optional[str] = None,
) -> str:
    """Send keystrokes, commands, or control keys (C-c, C-d, Escape) to a tmux pane."""
    return json.dumps(
        TmuxManager().send_keys(
            target=target,
            command=command,
            press_enter=press_enter,
            literal=literal,
            control_key=control_key,
        ),
        indent=2,
    )


@mcp.tool()
def tmux_capture_pane(
    ctx: Context,
    target: str,
    lines: int = 50,
    strip_ansi: bool = True,
    strip_watch_header: bool = True,
) -> str:
    """Capture scrollback from a tmux pane with ANSI escapes and `watch` headers stripped cleanly by default."""
    return json.dumps(
        TmuxManager().capture_pane(
            target=target,
            lines=lines,
            strip_ansi=strip_ansi,
            strip_watch_header=strip_watch_header,
        ),
        indent=2,
    )


@mcp.tool()
def tmux_gemini_cli(
    ctx: Context,
    action: str = "guide",
    target: Optional[str] = None,
    prompt: str = "",
    headless: bool = False,
    model: Optional[str] = None,
    cwd: Optional[str] = None,
    lines: int = 80,
) -> str:
    """Launch, prompt, peek (ANSI-free), stop, or read the Gemini CLI + Tmux playbook."""
    return json.dumps(
        dispatch_tmux_tool(
            "tmux_gemini_cli",
            {
                "action": action,
                "target": target,
                "prompt": prompt,
                "headless": headless,
                "model": model,
                "cwd": cwd,
                "lines": lines,
            },
        ),
        indent=2,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Tmux + Gemini CLI MCP Server")
    parser.add_argument("--transport", choices=["stdio", "streamable-http"], default="stdio")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8094)
    args = parser.parse_args()
    if args.transport == "streamable-http":
        mcp.settings.host = args.host
        mcp.settings.port = args.port
        mcp.run(transport="streamable-http")
    else:
        mcp.run()


if __name__ == "__main__":
    main()
