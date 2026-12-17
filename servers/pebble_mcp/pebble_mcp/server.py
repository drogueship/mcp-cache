"""Standalone FastMCP server for pebble_mcp."""

from __future__ import annotations

import json
from typing import Any, Dict, Optional
from mcp.server.fastmcp import Context, FastMCP

from pebble_mcp.client import DOCS_PATH, GUIDES_DIR, README_PATH, PebbleManager

mcp = FastMCP(
    "PebbleMCP",
    instructions=(
        "Pebble SDK build, virtual watch (QEMU emulator) control, and bundled offline Markdown guides. "
        "On Windows, commands automatically bridge through WSL2 (configure PEBBLE_WSL_DISTRO / PEBBLE_USE_WSL if needed). "
        "Call `pebble_health` to check SDK readiness or read `pebble://setup` for setup requirements."
    ),
)


@mcp.resource("pebble://setup")
def pebble_setup_resource() -> str:
    """Complete pebble_mcp setup guide, OS/WSL prerequisites, and LLM workflow instructions."""
    if not README_PATH.exists():
        return "Setup guide not found. See pebble_mcp/README.md."
    return README_PATH.read_text(encoding="utf-8", errors="replace")


@mcp.resource("pebble://docs/llms-full")
def pebble_full_docs() -> str:
    """Complete bundled Pebble Developer Documentation (pebble-llms-full.txt)."""
    return DOCS_PATH.read_text(encoding="utf-8", errors="replace")


@mcp.resource("pebble://guides/{slug}")
def pebble_guide_resource(slug: str) -> str:
    """Read a curated Pebble Markdown guide by slug (e.g. index, ui_and_graphics, sdk_and_cli)."""
    safe_slug = slug.removesuffix(".md")
    return (GUIDES_DIR / f"{safe_slug}.md").read_text(encoding="utf-8", errors="replace")


@mcp.tool()
def pebble_health(ctx: Context) -> str:
    """Check `pebble` CLI availability, version, WSL bridge mode, and installed Pebble SDKs."""
    return json.dumps(PebbleManager().health(), indent=2)


@mcp.tool()
def pebble_setup_guide(ctx: Context) -> str:
    """Read the pebble_mcp setup and prerequisites guide (WSL2, Linux/macOS deps, uv, SDK, LLM workflow)."""
    return json.dumps(PebbleManager.get_setup_guide(), indent=2)


@mcp.tool()
def pebble_sdk(
    ctx: Context,
    action: str = "list",
    version: Optional[str] = None,
    channel: Optional[str] = None,
    platform: Optional[str] = None,
    keep_data: bool = False,
) -> str:
    """Manage Pebble SDK versions (`list`, `install`, `activate`, `uninstall`, `set-channel`, `include-path`)."""
    return json.dumps(
        PebbleManager().sdk(
            action=action,
            version=version,
            channel=channel,
            platform=platform,
            keep_data=keep_data,
        ),
        indent=2,
    )


@mcp.tool()
def pebble_doctor(ctx: Context, project_dir: Optional[str] = None) -> str:
    """Run `pebble doctor` in a project directory to check C code portability across displays/platforms."""
    return json.dumps(PebbleManager().doctor(project_dir=project_dir), indent=2)


@mcp.tool()
def pebble_new_project(
    ctx: Context,
    name: str,
    template: str = "simple",
    project_type: str = "watchface",
    cwd: Optional[str] = None,
    javascript: bool = False,
    worker: bool = False,
    ai: bool = False,
    sdk: Optional[str] = None,
) -> str:
    """Scaffold a new Pebble project (`simple`, `c`, `alloy`, `rocky`, `plugin`) and set `watchapp.watchface` in package.json."""
    return json.dumps(
        PebbleManager().new_project(
            name=name,
            template=template,
            project_type=project_type,
            cwd=cwd,
            javascript=javascript,
            worker=worker,
            ai=ai,
            sdk=sdk,
        ),
        indent=2,
    )


@mcp.tool()
def pebble_build(ctx: Context, project_dir: Optional[str] = None, debug: bool = False) -> str:
    """Build a Pebble project into a `.pbw` bundle with `pebble build`."""
    return json.dumps(PebbleManager().build(project_dir=project_dir, debug=debug), indent=2)


@mcp.tool()
def pebble_clean(ctx: Context, project_dir: Optional[str] = None) -> str:
    """Delete `./build` artifacts with `pebble clean`."""
    return json.dumps(PebbleManager().clean(project_dir=project_dir), indent=2)


@mcp.tool()
def pebble_analyze_size(
    ctx: Context,
    project_dir: Optional[str] = None,
    elf_path: Optional[str] = None,
    summary: bool = False,
    verbose: bool = False,
) -> str:
    """Analyze binary/resource memory usage of a built Pebble app."""
    return json.dumps(
        PebbleManager().analyze_size(
            project_dir=project_dir, elf_path=elf_path, summary=summary, verbose=verbose
        ),
        indent=2,
    )


@mcp.tool()
def pebble_package_install(ctx: Context, package_name: str, project_dir: Optional[str] = None) -> str:
    """Install a Pebble npm package into a project (e.g. `@rebble/clay`)."""
    return json.dumps(
        PebbleManager().package_install(package_name=package_name, project_dir=project_dir),
        indent=2,
    )


@mcp.tool()
def pebble_install(
    ctx: Context,
    project_dir: Optional[str] = None,
    emulator: Optional[str] = None,
    phone_ip: Optional[str] = None,
    cloudpebble: bool = False,
    pbw_path: Optional[str] = None,
    vnc: Optional[bool] = None,
    sunlight: bool = False,
    force: bool = False,
    throttle: Optional[float] = None,
    sdk: Optional[str] = None,
) -> str:
    """Install a built Pebble app onto a virtual watch emulator (auto-boots QEMU + pypkjs) or physical watch."""
    return json.dumps(
        PebbleManager().install(
            project_dir=project_dir,
            emulator=emulator,
            phone_ip=phone_ip,
            cloudpebble=cloudpebble,
            pbw_path=pbw_path,
            vnc=vnc,
            sunlight=sunlight,
            force=force,
            throttle=throttle,
            sdk=sdk,
        ),
        indent=2,
    )


@mcp.tool()
def pebble_kill(ctx: Context, force: bool = False) -> str:
    """Stop running Pebble emulator (QEMU) and phone simulator (pypkjs) processes."""
    return json.dumps(PebbleManager().kill(force=force), indent=2)


@mcp.tool()
def pebble_wipe(ctx: Context, everything: bool = False) -> str:
    """Reset stored emulator flash data (call `pebble_kill` first if an emulator is running)."""
    return json.dumps(PebbleManager().wipe(everything=everything), indent=2)


@mcp.tool()
def pebble_ping(
    ctx: Context,
    emulator: Optional[str] = None,
    phone_ip: Optional[str] = None,
    cloudpebble: bool = False,
    vnc: Optional[bool] = None,
) -> str:
    """Ping a running Pebble emulator or connected physical watch."""
    return json.dumps(
        PebbleManager().ping(emulator=emulator, phone_ip=phone_ip, cloudpebble=cloudpebble, vnc=vnc),
        indent=2,
    )


@mcp.tool()
def pebble_screenshot(
    ctx: Context,
    output_path: Optional[str] = None,
    emulator: Optional[str] = None,
    phone_ip: Optional[str] = None,
    no_open: bool = True,
    no_correction: bool = False,
    all_platforms: bool = False,
    gif_all_platforms: bool = False,
    gif_fps: Optional[int] = None,
    vnc: Optional[bool] = None,
    project_dir: Optional[str] = None,
) -> str:
    """Capture a screenshot from the running Pebble emulator or watch (defaults to `--no-open`)."""
    return json.dumps(
        PebbleManager().screenshot(
            output_path=output_path,
            emulator=emulator,
            phone_ip=phone_ip,
            no_open=no_open,
            no_correction=no_correction,
            all_platforms=all_platforms,
            gif_all_platforms=gif_all_platforms,
            gif_fps=gif_fps,
            vnc=vnc,
            project_dir=project_dir,
        ),
        indent=2,
    )


@mcp.tool()
def pebble_logs(
    ctx: Context,
    emulator: Optional[str] = None,
    phone_ip: Optional[str] = None,
    timeout_seconds: float = 5.0,
    color: bool = False,
    vnc: Optional[bool] = None,
) -> str:
    """Capture `APP_LOG()` output from the running emulator or watch for `timeout_seconds`."""
    return json.dumps(
        PebbleManager().logs(
            emulator=emulator,
            phone_ip=phone_ip,
            timeout_seconds=timeout_seconds,
            color=color,
            vnc=vnc,
        ),
        indent=2,
    )


@mcp.tool()
def pebble_emu_battery(
    ctx: Context,
    percent: int = 80,
    charging: bool = False,
    emulator: Optional[str] = None,
    vnc: Optional[bool] = None,
) -> str:
    """Set simulated battery percentage (0-100) and optional charging state on the Pebble emulator."""
    return json.dumps(
        PebbleManager().emu_battery(percent=percent, charging=charging, emulator=emulator, vnc=vnc),
        indent=2,
    )


@mcp.tool()
def pebble_emu_bt_connection(
    ctx: Context,
    connected: bool = True,
    emulator: Optional[str] = None,
    vnc: Optional[bool] = None,
) -> str:
    """Toggle simulated Bluetooth connection (`yes`/`no`) on the Pebble emulator."""
    return json.dumps(
        PebbleManager().emu_bt_connection(connected=connected, emulator=emulator, vnc=vnc),
        indent=2,
    )


@mcp.tool()
def pebble_emu_button(
    ctx: Context,
    button: str,
    action: str = "click",
    emulator: Optional[str] = None,
    duration: Optional[int] = None,
    repeat: Optional[int] = None,
    interval: Optional[int] = None,
    vnc: Optional[bool] = None,
) -> str:
    """Simulate Pebble button action (`click`, `push`, `release`) on `back`, `up`, `select`, or `down`."""
    return json.dumps(
        PebbleManager().emu_button(
            button=button,
            action=action,
            emulator=emulator,
            duration=duration,
            repeat=repeat,
            interval=interval,
            vnc=vnc,
        ),
        indent=2,
    )


@mcp.tool()
def pebble_emu_accel(
    ctx: Context,
    direction: str = "none",
    file_path: Optional[str] = None,
    emulator: Optional[str] = None,
    vnc: Optional[bool] = None,
) -> str:
    """Send accelerometer events (`tilt-left`, `tilt-right`, `gravity+z`, `none`, `custom`, etc.) to the emulator."""
    return json.dumps(
        PebbleManager().emu_accel(direction=direction, file_path=file_path, emulator=emulator, vnc=vnc),
        indent=2,
    )


@mcp.tool()
def pebble_emu_tap(
    ctx: Context,
    direction: str = "z+",
    emulator: Optional[str] = None,
    vnc: Optional[bool] = None,
) -> str:
    """Send an accelerometer tap event (`x+`, `x-`, `y+`, `y-`, `z+`, `z-`) to the emulator."""
    return json.dumps(
        PebbleManager().emu_tap(direction=direction, emulator=emulator, vnc=vnc),
        indent=2,
    )


@mcp.tool()
def pebble_emu_compass(
    ctx: Context,
    heading: int,
    calibration: Optional[str] = None,
    emulator: Optional[str] = None,
    vnc: Optional[bool] = None,
) -> str:
    """Set emulated compass heading (0-359) and optional calibration (`uncalibrated`, `calibrating`, `calibrated`)."""
    return json.dumps(
        PebbleManager().emu_compass(heading=heading, calibration=calibration, emulator=emulator, vnc=vnc),
        indent=2,
    )


@mcp.tool()
def pebble_emu_time_format(
    ctx: Context,
    time_format: str = "24h",
    emulator: Optional[str] = None,
    vnc: Optional[bool] = None,
) -> str:
    """Set emulated watch time format (`12h` or `24h`)."""
    return json.dumps(
        PebbleManager().emu_time_format(time_format=time_format, emulator=emulator, vnc=vnc),
        indent=2,
    )


@mcp.tool()
def pebble_emu_set_time(
    ctx: Context,
    timestamp: str,
    utc: bool = False,
    emulator: Optional[str] = None,
    vnc: Optional[bool] = None,
) -> str:
    """Set the emulator clock (`HH:MM:SS` or Unix timestamp in seconds)."""
    return json.dumps(
        PebbleManager().emu_set_time(timestamp=timestamp, utc=utc, emulator=emulator, vnc=vnc),
        indent=2,
    )


@mcp.tool()
def pebble_emu_timeline_quick_view(
    ctx: Context,
    enabled: bool = True,
    emulator: Optional[str] = None,
    vnc: Optional[bool] = None,
) -> str:
    """Show (`True`) or hide (`False`) the Timeline Quick View system overlay on the emulator."""
    return json.dumps(
        PebbleManager().emu_set_timeline_quick_view(enabled=enabled, emulator=emulator, vnc=vnc),
        indent=2,
    )


@mcp.tool()
def pebble_emu_content_size(
    ctx: Context,
    size: str = "medium",
    emulator: Optional[str] = None,
    vnc: Optional[bool] = None,
) -> str:
    """Set system content size on the emulator (`small`, `medium`, `large`, `x-large`)."""
    return json.dumps(
        PebbleManager().emu_set_content_size(size=size, emulator=emulator, vnc=vnc),
        indent=2,
    )


@mcp.tool()
def pebble_emu_app_config(
    ctx: Context,
    file_path: Optional[str] = None,
    emulator: Optional[str] = None,
    vnc: Optional[bool] = None,
) -> str:
    """Open the app configuration page associated with the running app in the emulator."""
    return json.dumps(
        PebbleManager().emu_app_config(file_path=file_path, emulator=emulator, vnc=vnc),
        indent=2,
    )


@mcp.tool()
def pebble_emu_permission(
    ctx: Context,
    permission: str,
    grant: bool = True,
    emulator: Optional[str] = None,
    vnc: Optional[bool] = None,
) -> str:
    """Grant or deny an app permission in the emulator (e.g. `WatchMicrophone`)."""
    return json.dumps(
        PebbleManager().emu_permission(permission=permission, grant=grant, emulator=emulator, vnc=vnc),
        indent=2,
    )


@mcp.tool()
def pebble_send_app_message(
    ctx: Context,
    int_fields: Optional[Dict[str, int]] = None,
    uint_fields: Optional[Dict[str, int]] = None,
    string_fields: Optional[Dict[str, str]] = None,
    bytes_fields: Optional[Dict[str, str]] = None,
    app_uuid: Optional[str] = None,
    emulator: Optional[str] = None,
    phone_ip: Optional[str] = None,
    vnc: Optional[bool] = None,
) -> str:
    """Send an AppMessage key-value dictionary to the running watchapp."""
    return json.dumps(
        PebbleManager().send_app_message(
            int_fields=int_fields,
            uint_fields=uint_fields,
            string_fields=string_fields,
            bytes_fields=bytes_fields,
            app_uuid=app_uuid,
            emulator=emulator,
            phone_ip=phone_ip,
            vnc=vnc,
        ),
        indent=2,
    )


@mcp.tool()
def pebble_insert_pin(
    ctx: Context,
    file_path: Optional[str] = None,
    pin_json: Optional[Dict[str, Any]] = None,
    pin_id: Optional[str] = None,
    app_uuid: Optional[str] = None,
    emulator: Optional[str] = None,
    vnc: Optional[bool] = None,
) -> str:
    """Insert a timeline pin from a JSON file path or inline `pin_json` dict."""
    return json.dumps(
        PebbleManager().insert_pin(
            file_path=file_path,
            pin_json=pin_json,
            pin_id=pin_id,
            app_uuid=app_uuid,
            emulator=emulator,
            vnc=vnc,
        ),
        indent=2,
    )


@mcp.tool()
def pebble_delete_pin(
    ctx: Context,
    pin_id: str,
    emulator: Optional[str] = None,
    vnc: Optional[bool] = None,
) -> str:
    """Delete a timeline pin previously inserted into the emulator."""
    return json.dumps(
        PebbleManager().delete_pin(pin_id=pin_id, emulator=emulator, vnc=vnc),
        indent=2,
    )


@mcp.tool()
def pebble_search_docs(ctx: Context, query: str, max_matches: int = 5) -> str:
    """Search bundled pebble-llms-full.txt for Pebble SDK/API documentation."""
    return json.dumps(PebbleManager.search_local_docs(query=query, max_matches=max_matches), indent=2)


@mcp.tool()
def pebble_read_doc_section(ctx: Context, heading_query: str, max_lines: int = 80) -> str:
    """Read a full documentation section from bundled pebble-llms-full.txt by heading."""
    return json.dumps(PebbleManager.read_doc_section(heading_query=heading_query, max_lines=max_lines), indent=2)


@mcp.tool()
def pebble_list_guides(ctx: Context) -> str:
    """List all curated Pebble Markdown guides in pebble_mcp/guides/."""
    return json.dumps(PebbleManager.list_guides(), indent=2)


@mcp.tool()
def pebble_get_guide(ctx: Context, slug: str = "index", max_lines: int = 200) -> str:
    """Read a curated Pebble Markdown guide by slug (e.g. 'index', 'ui_and_graphics')."""
    return json.dumps(PebbleManager.get_guide(slug=slug, max_lines=max_lines), indent=2)


@mcp.tool()
def pebble_search_guides(ctx: Context, query: str, max_matches: int = 10) -> str:
    """Search across all curated Pebble Markdown guides in pebble_mcp/guides/."""
    return json.dumps(PebbleManager.search_guides(query=query, max_matches=max_matches), indent=2)


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Pebble SDK, Emulator & Local Guides MCP Server")
    parser.add_argument("--transport", choices=["stdio", "streamable-http"], default="stdio")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8093)
    args = parser.parse_args()
    if args.transport == "streamable-http":
        mcp.settings.host = args.host
        mcp.settings.port = args.port
        mcp.run(transport="streamable-http")
    else:
        mcp.run()


if __name__ == "__main__":
    main()
