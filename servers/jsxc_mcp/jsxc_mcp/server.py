"""
JSXC MCP Server (FastMCP) — BOSH/XMPP & JSXC 4.x integration.

Reference: https://jsxc.org/ · https://github.com/jsxc/jsxc/wiki
"""

import argparse
import json
import os
from typing import Any, Dict, List, Optional

from mcp.server.fastmcp import Context, FastMCP

from jsxc_mcp.client import get_jsxc_client


def _run(fn: Any, *args: Any, **kwargs: Any) -> str:
    try:
        return json.dumps(fn(*args, **kwargs), indent=2)
    except Exception as exc:
        return f"Error: {exc}"


mcp = FastMCP(
    "JSXCMCP",
    instructions=(
        "Manage JSXC (JavaScript XMPP Client) BOSH sessions, pre-binding (sid/rid), "
        "WebRTC/Jingle audio & video call signaling (XEP-0353/XEP-0166), STUN/TURN ICE discovery (XEP-0215), "
        "XEP-0030 capability discovery, in-band registration, XMPP roster/presence/messaging, "
        "Multi-User Chat (MUC), and call-ready JSXC frontend options."
    ),
)


# --- Services & Discovery ---


@mcp.tool()
def jsxc_test_bosh_server(ctx: Context, domain: str, bosh_url: Optional[str] = None) -> str:
    """Test if a BOSH server is reachable and serving the given XMPP domain (JSXC.testBOSHServer)."""
    return _run(get_jsxc_client().test_bosh_server, bosh_url=bosh_url, domain=domain)


@mcp.tool()
def jsxc_register_account(
    ctx: Context,
    domain: str,
    username: str,
    password: str,
    bosh_url: Optional[str] = None,
    email: Optional[str] = None,
) -> str:
    """Register a new XMPP user via In-Band Registration XEP-0077 (JSXC.register)."""
    return _run(
        get_jsxc_client().register_account,
        bosh_url=bosh_url,
        domain=domain,
        username=username,
        password=password,
        email=email,
    )


# --- Session Lifecycle ---


@mcp.tool()
def jsxc_start_session(
    ctx: Context,
    jid: Optional[str] = None,
    password: Optional[str] = None,
    bosh_url: Optional[str] = None,
    pause: bool = False,
) -> str:
    """
    Start a BOSH XMPP session (jsxc.start) or pre-bind and pause (jsxc.startAndPause when pause=True).
    Returns {bosh_url, jid, sid, rid} which can also be passed to JSXC's jsxc.start(boshUrl, jid, sid, rid).
    """
    resolved_jid = jid or os.getenv("JSXC_JID", "")
    resolved_pw = password or os.getenv("JSXC_PASSWORD", "")
    if not resolved_jid or not resolved_pw:
        return "Error: jid and password are required (or set JSXC_JID and JSXC_PASSWORD)."
    return _run(
        get_jsxc_client().start_session,
        bosh_url=bosh_url,
        jid=resolved_jid,
        password=resolved_pw,
        pause=pause,
    )


@mcp.tool()
def jsxc_attach_session(ctx: Context, bosh_url: str, jid: str, sid: str, rid: int) -> str:
    """Attach an existing pre-bound BOSH session using (boshUrl, jid, sid, rid)."""
    return _run(get_jsxc_client().attach_session, bosh_url=bosh_url, jid=jid, sid=sid, rid=rid)


@mcp.tool()
def jsxc_list_sessions(ctx: Context) -> str:
    """List cached/active BOSH sessions (jsxc.numberOfCachedAccounts)."""
    return _run(get_jsxc_client().list_sessions)


@mcp.tool()
def jsxc_disconnect(ctx: Context, account_jid: Optional[str] = None) -> str:
    """Disconnect one account by JID, or all active BOSH sessions (jsxc.disconnect)."""
    return _run(get_jsxc_client().disconnect, account_jid=account_jid)


# --- Roster & Messaging ---


@mcp.tool()
def jsxc_get_roster(ctx: Context, account_jid: Optional[str] = None) -> str:
    """Get XMPP roster contacts for the active account."""
    return _run(get_jsxc_client().get_roster, account_jid=account_jid)


@mcp.tool()
def jsxc_add_contact(
    ctx: Context,
    contact_jid: str,
    name: Optional[str] = None,
    groups: Optional[List[str]] = None,
    subscribe: bool = True,
    account_jid: Optional[str] = None,
) -> str:
    """Add a contact to the XMPP roster and optionally request presence subscription (contact.addToContactList)."""
    return _run(
        get_jsxc_client().add_contact,
        contact_jid=contact_jid,
        name=name,
        groups=groups,
        subscribe=subscribe,
        account_jid=account_jid,
    )


@mcp.tool()
def jsxc_remove_contact(
    ctx: Context,
    contact_jid: str,
    account_jid: Optional[str] = None,
) -> str:
    """Remove a contact from the XMPP roster (subscription='remove')."""
    return _run(get_jsxc_client().remove_contact, contact_jid=contact_jid, account_jid=account_jid)


@mcp.tool()
def jsxc_set_presence(
    ctx: Context,
    show: Optional[str] = None,
    status: Optional[str] = None,
    presence_type: Optional[str] = None,
    priority: Optional[int] = None,
    account_jid: Optional[str] = None,
) -> str:
    """Set XMPP presence (show: chat|away|xa|dnd, optional status text & priority)."""
    return _run(
        get_jsxc_client().set_presence,
        show=show,
        status=status,
        presence_type=presence_type,
        priority=priority,
        account_jid=account_jid,
    )


@mcp.tool()
def jsxc_send_message(
    ctx: Context,
    to_jid: str,
    body: str,
    msg_type: str = "chat",
    account_jid: Optional[str] = None,
) -> str:
    """Send an XMPP 'chat' or 'groupchat' message over BOSH."""
    return _run(
        get_jsxc_client().send_message,
        to_jid=to_jid,
        body_text=body,
        msg_type=msg_type,
        account_jid=account_jid,
    )


@mcp.tool()
def jsxc_poll_stanzas(ctx: Context, account_jid: Optional[str] = None) -> str:
    """Poll the BOSH connection for pending incoming messages, presences, and WebRTC/Jingle call events."""
    return _run(get_jsxc_client().poll_stanzas, account_jid=account_jid)


# --- WebRTC / Jingle Call Signaling (XEP-0353, XEP-0166, XEP-0215) ---


@mcp.tool()
def jsxc_propose_call(
    ctx: Context,
    to_jid: str,
    audio: bool = True,
    video: bool = False,
    call_id: Optional[str] = None,
    account_jid: Optional[str] = None,
) -> str:
    """Initiate a JSXC WebRTC audio/video call via XEP-0353 Jingle Message Initiation (<propose>)."""
    return _run(
        get_jsxc_client().propose_call,
        to_jid=to_jid,
        audio=audio,
        video=video,
        call_id=call_id,
        account_jid=account_jid,
    )


@mcp.tool()
def jsxc_ring_call(ctx: Context, to_jid: str, call_id: str, account_jid: Optional[str] = None) -> str:
    """Send XEP-0353 <ringing> to notify caller that an incoming call is ringing."""
    return _run(get_jsxc_client().ring_call, to_jid=to_jid, call_id=call_id, account_jid=account_jid)


@mcp.tool()
def jsxc_accept_call(ctx: Context, to_jid: str, call_id: str, account_jid: Optional[str] = None) -> str:
    """Accept an incoming call via XEP-0353 <proceed> to begin Jingle/WebRTC negotiation."""
    return _run(get_jsxc_client().accept_call, to_jid=to_jid, call_id=call_id, account_jid=account_jid)


@mcp.tool()
def jsxc_reject_call(
    ctx: Context,
    to_jid: str,
    call_id: str,
    reason: str = "decline",
    account_jid: Optional[str] = None,
) -> str:
    """Reject an incoming call via XEP-0353 <reject> (e.g. reason='decline' or 'busy')."""
    return _run(
        get_jsxc_client().reject_call,
        to_jid=to_jid,
        call_id=call_id,
        reason=reason,
        account_jid=account_jid,
    )


@mcp.tool()
def jsxc_retract_call(
    ctx: Context,
    to_jid: str,
    call_id: str,
    reason: str = "cancel",
    account_jid: Optional[str] = None,
) -> str:
    """Cancel an outgoing ringing call before answer via XEP-0353 <retract>."""
    return _run(
        get_jsxc_client().retract_call,
        to_jid=to_jid,
        call_id=call_id,
        reason=reason,
        account_jid=account_jid,
    )


@mcp.tool()
def jsxc_terminate_call(
    ctx: Context,
    to_jid: str,
    call_id: str,
    reason: str = "success",
    text: Optional[str] = None,
    account_jid: Optional[str] = None,
) -> str:
    """Hang up an active call via XEP-0166 Jingle session-terminate IQ."""
    return _run(
        get_jsxc_client().terminate_call,
        to_jid=to_jid,
        call_id=call_id,
        reason=reason,
        text=text,
        account_jid=account_jid,
    )


@mcp.tool()
def jsxc_discover_ice_servers(
    ctx: Context,
    domain: Optional[str] = None,
    account_jid: Optional[str] = None,
) -> str:
    """Discover STUN/TURN servers via XEP-0215 External Service Discovery formatted for JSXC RTCPeerConfig."""
    return _run(get_jsxc_client().discover_ice_servers, domain=domain, account_jid=account_jid)


@mcp.tool()
def jsxc_discover_services(
    ctx: Context,
    target_jid: Optional[str] = None,
    account_jid: Optional[str] = None,
) -> str:
    """Inspect server or peer XEP-0030 disco#info & disco#items (Jingle, WebRTC audio/video, MUC, TURN)."""
    return _run(get_jsxc_client().discover_services, target_jid=target_jid, account_jid=account_jid)


# --- Multi-User Chat (MUC) ---


@mcp.tool()
def jsxc_join_room(
    ctx: Context,
    room_jid: str,
    nickname: str,
    password: Optional[str] = None,
    account_jid: Optional[str] = None,
) -> str:
    """Join or create an XMPP MUC room (account.createMultiUserContact + multiUserContact.join)."""
    return _run(
        get_jsxc_client().join_room,
        room_jid=room_jid,
        nickname=nickname,
        password=password,
        account_jid=account_jid,
    )


@mcp.tool()
def jsxc_leave_room(
    ctx: Context,
    room_jid: str,
    nickname: str,
    account_jid: Optional[str] = None,
) -> str:
    """Leave an XMPP MUC room (multiUserContact.leave)."""
    return _run(
        get_jsxc_client().leave_room,
        room_jid=room_jid,
        nickname=nickname,
        account_jid=account_jid,
    )


@mcp.tool()
def jsxc_destroy_room(
    ctx: Context,
    room_jid: str,
    reason: Optional[str] = None,
    alternate_jid: Optional[str] = None,
    account_jid: Optional[str] = None,
) -> str:
    """Destroy an XMPP MUC room (multiUserContact.destroy)."""
    return _run(
        get_jsxc_client().destroy_room,
        room_jid=room_jid,
        reason=reason,
        alternate_jid=alternate_jid,
        account_jid=account_jid,
    )


@mcp.tool()
def jsxc_get_room_config(ctx: Context, room_jid: str, account_jid: Optional[str] = None) -> str:
    """Retrieve the MUC room configuration form as JSON (multiUserContact.getRoomConfigurationForm)."""
    return _run(get_jsxc_client().get_room_config, room_jid=room_jid, account_jid=account_jid)


@mcp.tool()
def jsxc_submit_room_config(
    ctx: Context,
    room_jid: str,
    fields: Dict[str, Any],
    account_jid: Optional[str] = None,
) -> str:
    """Submit a MUC room configuration form (multiUserContact.submitRoomConfigurationForm)."""
    return _run(
        get_jsxc_client().submit_room_config,
        room_jid=room_jid,
        fields=fields,
        account_jid=account_jid,
    )


# --- JSXC Frontend Config ---


@mcp.tool()
def jsxc_build_config(
    ctx: Context,
    app_name: str = "web applications",
    lang: str = "en",
    auto_lang: bool = True,
    roster_append: str = "body",
    roster_visibility: str = "shown",
    hide_offline_contacts: bool = False,
    stun_url: Optional[str] = None,
    turn_url: Optional[str] = None,
    turn_username: Optional[str] = None,
    turn_credential: Optional[str] = None,
    rtc_ttl: int = 3600,
    storage: str = "localStorage",
    disabled_plugins: Optional[List[str]] = None,
) -> str:
    """Generate a validated JSXC(options) config object (with WebRTC STUN/TURN RTCPeerConfig) and JS snippet."""
    return _run(
        get_jsxc_client().build_jsxc_config,
        app_name=app_name,
        lang=lang,
        auto_lang=auto_lang,
        roster_append=roster_append,
        roster_visibility=roster_visibility,
        hide_offline_contacts=hide_offline_contacts,
        stun_url=stun_url,
        turn_url=turn_url,
        turn_username=turn_username,
        turn_credential=turn_credential,
        rtc_ttl=rtc_ttl,
        storage=storage,
        disabled_plugins=disabled_plugins,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="JSXC / XMPP BOSH & WebRTC Call MCP Server")
    parser.add_argument(
        "--transport",
        choices=["stdio", "streamable-http", "sse"],
        default=os.getenv("JSXC_MCP_TRANSPORT", "stdio"),
    )
    parser.add_argument("--host", default=os.getenv("JSXC_MCP_HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=int(os.getenv("JSXC_MCP_PORT", "8095")))
    args = parser.parse_args()

    if args.transport == "stdio":
        mcp.run(transport="stdio")
    else:
        mcp.settings.host = args.host
        mcp.settings.port = args.port
        mcp.run(transport=args.transport)


if __name__ == "__main__":
    main()
