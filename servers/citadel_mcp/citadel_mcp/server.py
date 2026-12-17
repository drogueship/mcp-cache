"""Standalone FastMCP server for Citadel Groupware, GroupDAV, CalDAV & CardDAV (citadel_mcp)."""

import argparse
import json

from mcp.server.fastmcp import Context, FastMCP

from citadel_mcp.client import CitadelClient
from citadel_mcp.groupdav import CitadelDAV

mcp = FastMCP(
    "CitadelMCP",
    instructions=(
        "Full Citadel protocol (port 504), CalDAV/CardDAV (<tld>), GroupDAV (<tld>/groupdav/), "
        "and automatic DAV endpoint detection."
    ),
)


@mcp.tool()
def citadel_ping(ctx: Context) -> str:
    """Ping citserver via NOOP."""
    return json.dumps(CitadelClient().ping(), indent=2)


@mcp.tool()
def citadel_list_rooms(ctx: Context, unread_only: bool = False) -> str:
    """List accessible Citadel rooms via LRMS, or only unread rooms via LKRN."""
    c = CitadelClient()
    res = c.list_unread_rooms() if unread_only else c.list_rooms()
    return json.dumps(res, indent=2)


@mcp.tool()
def citadel_room_info(ctx: Context, room: str = "Lobby", set_view: str = "") -> str:
    """Inspect room metadata via GOTO + ROOM (optionally change room layout via VIEW)."""
    c = CitadelClient()
    if set_view:
        return json.dumps(c.set_room_view(set_view, room=room), indent=2)
    return json.dumps(c.room_info(room=room), indent=2)


@mcp.tool()
def citadel_who_online(ctx: Context) -> str:
    """List connected Citadel sessions via RWHO."""
    return json.dumps(CitadelClient().who_is_online(), indent=2)


@mcp.tool()
def citadel_list_messages(ctx: Context, room: str = "Lobby", mode: str = "ALL", arg: str = "") -> str:
    """List or search message IDs in a Citadel room via GOTO + MSGS."""
    return json.dumps(CitadelClient().list_messages(mode=mode, arg=arg, room=room), indent=2)


@mcp.tool()
def citadel_read_message(
    ctx: Context,
    message_id: int,
    room: str = "Lobby",
    preferred_mime: str = "",
    rfc822: bool = False,
) -> str:
    """Read a Citadel message by ID via MSG0 or MSG4 (with optional MSGP MIME preference)."""
    return json.dumps(
        CitadelClient().read_message(
            message_id=message_id,
            room=room,
            preferred_mime=preferred_mime or None,
            rfc822=rfc822,
        ),
        indent=2,
    )


@mcp.tool()
def citadel_post_message(
    ctx: Context,
    room: str,
    subject: str,
    body: str,
    recipient: str = "",
    content_type: str = "text/plain",
) -> str:
    """Post a plain-text, HTML, or MIME message into any Citadel room or Mail via ENT0."""
    return json.dumps(
        CitadelClient().post_message(room=room, subject=subject, body=body, recipient=recipient, content_type=content_type),
        indent=2,
    )


@mcp.tool()
def citadel_set_last_read(ctx: Context, message_id: int, room: str = "Lobby") -> str:
    """Set the Last-message-Read Pointer (SLRP) in a Citadel room."""
    return json.dumps(CitadelClient().set_last_read(message_id=message_id, room=room), indent=2)


@mcp.tool()
def citadel_dav_detect(ctx: Context, base_url: str = "", check_well_known: bool = True) -> str:
    """Probe <tld>/groupdav/ (GroupDAV) and <tld> (CalDAV/CardDAV) to detect which DAV endpoints exist."""
    dav = CitadelDAV(base_url=base_url or None)
    return json.dumps(dav.detect_dav_capabilities(force_refresh=True, check_well_known=check_well_known), indent=2)


@mcp.tool()
def citadel_drop_task(
    ctx: Context,
    summary: str,
    description: str = "",
    room: str = "Tasks",
    parent_uid: str = "",
    via_caldav: bool = False,
    protocol: str = "caldav",
    base_url: str = "",
) -> str:
    """Create a linked RFC 5545 VTODO task and submit via ENT0, CalDAV (<tld>), GroupDAV (<tld>/groupdav/), or auto."""
    dav = CitadelDAV(base_url=base_url or None)
    if via_caldav or protocol in ("groupdav", "auto"):
        ics = dav.create_vtodo_ics(summary=summary, description=description, parent_task_uid=parent_uid or None)
        if dav._resolve_use_groupdav(protocol):
            return json.dumps(dav.drop_ics_groupdav(ics_content=ics, folder=room), indent=2)
        return json.dumps(dav.caldav_put(collection=room, ics_content=ics), indent=2)
    return json.dumps(
        dav.drop_task_via_citserver(room=room, summary=summary, description=description, parent_task_uid=parent_uid or None),
        indent=2,
    )


@mcp.tool()
def citadel_drop_event(
    ctx: Context,
    summary: str,
    room: str = "Calendar",
    start_iso: str = "",
    duration_hours: int = 1,
    description: str = "",
    via_caldav: bool = False,
    protocol: str = "caldav",
    base_url: str = "",
) -> str:
    """Create an RFC 5545 VEVENT calendar event and submit via ENT0, CalDAV (<tld>), GroupDAV (<tld>/groupdav/), or auto."""
    dav = CitadelDAV(base_url=base_url or None)
    return json.dumps(
        dav.drop_event_via_citserver(
            room=room,
            summary=summary,
            start_iso=start_iso or None,
            duration_hours=duration_hours,
            description=description,
            via_caldav=via_caldav,
            protocol=protocol,
        ),
        indent=2,
    )


@mcp.tool()
def citadel_carddav_contact(
    ctx: Context,
    full_name: str,
    email: str = "",
    phone: str = "",
    org: str = "",
    note: str = "",
    collection: str = "Contacts",
    protocol: str = "carddav",
    base_url: str = "",
) -> str:
    """Create and upload a vCard 3.0 contact via CardDAV (<tld>/Contacts/...), GroupDAV (<tld>/groupdav/Contacts/...), or auto."""
    dav = CitadelDAV(base_url=base_url or None)
    if dav._resolve_use_groupdav(protocol):
        return json.dumps(
            dav.drop_vcard_groupdav(
                full_name=full_name,
                folder=collection,
                email=email,
                phone=phone,
                org=org,
                note=note,
            ),
            indent=2,
        )
    return json.dumps(
        dav.carddav_put(full_name=full_name, collection=collection, email=email, phone=phone, org=org, note=note),
        indent=2,
    )


@mcp.tool()
def citadel_dav_propfind(
    ctx: Context,
    collection: str = "",
    depth: str = "1",
    protocol: str = "caldav",
    base_url: str = "",
) -> str:
    """Run PROPFIND against CalDAV/CardDAV (<tld>), GroupDAV (<tld>/groupdav/), or auto-detected endpoint."""
    dav = CitadelDAV(base_url=base_url or None)
    return json.dumps(dav.dav_propfind(collection=collection, depth=depth, protocol=protocol), indent=2)


@mcp.tool()
def citadel_dav_get(
    ctx: Context,
    collection: str,
    filename: str,
    protocol: str = "auto",
    base_url: str = "",
) -> str:
    """Fetch an .ics or .vcf item via CalDAV/CardDAV (<tld>), GroupDAV (<tld>/groupdav/), or auto."""
    dav = CitadelDAV(base_url=base_url or None)
    return json.dumps(dav.dav_get(collection=collection, filename=filename, protocol=protocol), indent=2)


@mcp.tool()
def citadel_dav_delete(
    ctx: Context,
    collection: str,
    filename: str,
    protocol: str = "auto",
    base_url: str = "",
) -> str:
    """Delete an .ics or .vcf item via CalDAV/CardDAV (<tld>), GroupDAV (<tld>/groupdav/), or auto."""
    dav = CitadelDAV(base_url=base_url or None)
    return json.dumps(dav.dav_delete(collection=collection, filename=filename, protocol=protocol), indent=2)


@mcp.tool()
def citadel_caldav_query(
    ctx: Context,
    collection: str = "Calendar",
    component: str = "VEVENT",
    start_utc: str = "",
    end_utc: str = "",
    base_url: str = "",
) -> str:
    """Run a CalDAV RFC 4791 REPORT calendar-query against <tld>/<collection>/."""
    dav = CitadelDAV(base_url=base_url or None)
    return json.dumps(
        dav.caldav_report(
            collection=collection,
            component=component,
            start_utc=start_utc or None,
            end_utc=end_utc or None,
        ),
        indent=2,
    )


@mcp.tool()
def citadel_carddav_query(
    ctx: Context,
    collection: str = "Contacts",
    query: str = "",
    base_url: str = "",
) -> str:
    """Run a CardDAV RFC 6352 REPORT addressbook-query against <tld>/<collection>/."""
    dav = CitadelDAV(base_url=base_url or None)
    return json.dumps(dav.carddav_report(collection=collection, query=query), indent=2)


@mcp.tool()
def citadel_raw_command(ctx: Context, command: str, room: str = "") -> str:
    """Execute any raw Citadel protocol command (e.g. INFO, TIME, LFLR, VIEW, TERM, wiki/floor/file verbs)."""
    return json.dumps(CitadelClient().raw_query(command, room=room or None), indent=2)


def main() -> None:
    parser = argparse.ArgumentParser(description="Citadel Groupware, GroupDAV, CalDAV & CardDAV MCP Server")
    parser.add_argument("--transport", choices=["stdio", "streamable-http"], default="stdio")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8091)
    args = parser.parse_args()
    if args.transport == "streamable-http":
        mcp.settings.host = args.host
        mcp.settings.port = args.port
        mcp.run(transport="streamable-http")
    else:
        mcp.run()


if __name__ == "__main__":
    main()
