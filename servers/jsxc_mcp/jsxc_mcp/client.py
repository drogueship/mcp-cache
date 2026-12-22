"""
BOSH (XEP-0124 / XEP-0206) and XMPP client for JSXC MCP.

Covers the JSXC 4.x API surface (https://jsxc.org/ / https://github.com/jsxc/jsxc) plus WebRTC/Jingle calls:
- BOSH server reachability testing (JSXC.testBOSHServer)
- Pre-bind / session start & pause (jsxc.start, jsxc.startAndPause, jsxc.disconnect)
- In-band account registration (JSXC.register / XEP-0077)
- Roster / contacts (get_roster, add_contact, remove_contact) & presence status
- Messaging & stanza polling (messages, presences, and incoming Jingle/WebRTC call events)
- WebRTC / Jingle Calls:
  - XEP-0353 Jingle Message Initiation (propose, ringing, proceed/accept, reject, retract)
  - XEP-0166 Jingle Session Terminate (hang up active call)
  - XEP-0215 External Service Discovery (STUN/TURN -> RTCPeerConfig.iceServers)
  - XEP-0030 Service Discovery (disco#info / disco#items for Jingle & MUC capabilities)
- Multi-User Chat / MUC (join, leave, destroy, room config)
- JSXC frontend options & WebRTC call-ready snippet generation (new JSXC(options))
"""

import base64
from dataclasses import dataclass, field
import itertools
import json
import os
import secrets
import time
from typing import Any, Callable, Dict, List, Optional, Tuple
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

NS_BOSH = "http://jabber.org/protocol/httpbind"
NS_XBOSH = "urn:xmpp:xbosh"
NS_STREAM = "http://etherx.jabber.org/streams"
NS_SASL = "urn:ietf:params:xml:ns:xmpp-sasl"
NS_BIND = "urn:ietf:params:xml:ns:xmpp-bind"
NS_SESSION = "urn:ietf:params:xml:ns:xmpp-session"
NS_CLIENT = "jabber:client"
NS_ROSTER = "jabber:iq:roster"
NS_REGISTER = "jabber:iq:register"
NS_MUC = "http://jabber.org/protocol/muc"
NS_MUC_OWNER = "http://jabber.org/protocol/muc#owner"
NS_DATA = "jabber:x:data"
NS_JINGLE = "urn:xmpp:jingle:1"
NS_JINGLE_MSG = "urn:xmpp:jingle-message:0"
NS_JINGLE_RTP = "urn:xmpp:jingle:apps:rtp:1"
NS_EXTDISCO = "urn:xmpp:extdisco:2"
NS_DISCO_INFO = "http://jabber.org/protocol/disco#info"
NS_DISCO_ITEMS = "http://jabber.org/protocol/disco#items"

JINGLE_MSG_ACTIONS = ("propose", "ringing", "proceed", "reject", "retract")
VALID_PRESENCE_SHOW = ("chat", "away", "xa", "dnd")
VALID_JINGLE_REASONS = (
    "alternative-session",
    "busy",
    "cancel",
    "connectivity-error",
    "decline",
    "expired",
    "failed-application",
    "failed-transport",
    "general-error",
    "gone",
    "incompatible-parameters",
    "media-error",
    "security-error",
    "success",
    "timeout",
    "unsupported-applications",
    "unsupported-transports",
)

TransportFn = Callable[[str, Dict[str, str], str], str]


def _local_name(tag: str) -> str:
    """Strip XML namespace from an ElementTree tag."""
    return tag.split("}", 1)[1] if "}" in tag else tag


def _split_jid(jid: str) -> Tuple[str, str, Optional[str]]:
    """Split a JID into (node, domain, resource)."""
    bare, resource = (jid.split("/", 1) + [None])[:2]
    if "@" in bare:
        node, domain = bare.split("@", 1)
    else:
        node, domain = "", bare
    return node, domain, resource


def _bare_jid(jid: str) -> str:
    return jid.split("/", 1)[0]


@dataclass
class BOSHSession:
    """Active BOSH session state (mirrors JSXC's boshUrl, jid, sid, rid)."""

    bosh_url: str
    jid: str
    sid: str
    rid: int
    domain: str = ""
    inactivity: int = 30
    updated_at: float = field(default_factory=time.time)

    def __post_init__(self) -> None:
        if not self.domain:
            _, self.domain, _ = _split_jid(self.jid)

    @property
    def bare_jid(self) -> str:
        return _bare_jid(self.jid)

    def next_rid(self) -> int:
        self.rid += 1
        return self.rid

    def is_expired(self, now: Optional[float] = None) -> bool:
        t = time.time() if now is None else now
        grace = max(5, int(self.inactivity or 30) - 2)
        return (t - float(self.updated_at or 0.0)) >= grace

    def to_dict(self) -> Dict[str, Any]:
        return {
            "bosh_url": self.bosh_url,
            "jid": self.jid,
            "bare_jid": self.bare_jid,
            "domain": self.domain,
            "sid": self.sid,
            "rid": self.rid,
        }

    def to_storage_dict(self) -> Dict[str, Any]:
        return {
            "bosh_url": self.bosh_url,
            "jid": self.jid,
            "domain": self.domain,
            "sid": self.sid,
            "rid": self.rid,
            "inactivity": self.inactivity,
            "updated_at": self.updated_at,
        }


@dataclass
class JSXCClient:
    """BOSH/XMPP client and JSXC configuration helper."""

    default_bosh_url: str = "http://localhost:5280/http-bind"
    timeout: float = 15.0
    bosh_wait: int = 3
    transport: Optional[TransportFn] = None
    sessions: Dict[str, BOSHSession] = field(default_factory=dict)
    session_store_path: Optional[str] = None
    auto_connect: bool = False
    _iq_counter: itertools.count = field(default_factory=lambda: itertools.count(1), repr=False)

    def _load_sessions(self) -> None:
        """Load non-expired BOSH sessions from disk (no passwords stored)."""
        if not self.session_store_path or self.transport is not None:
            return
        if not os.path.isfile(self.session_store_path):
            return
        try:
            with open(self.session_store_path, "r", encoding="utf-8") as f:
                raw = json.load(f)
        except Exception:
            return
        if not isinstance(raw, dict):
            return
        now = time.time()
        for bare, item in raw.items():
            if not isinstance(item, dict):
                continue
            try:
                sess = BOSHSession(
                    bosh_url=str(item["bosh_url"]),
                    jid=str(item["jid"]),
                    sid=str(item["sid"]),
                    rid=int(item["rid"]),
                    domain=str(item.get("domain") or ""),
                    inactivity=int(item.get("inactivity") or 30),
                    updated_at=float(item.get("updated_at") or 0.0),
                )
            except Exception:
                continue
            if not sess.is_expired(now):
                self.sessions[sess.bare_jid] = sess

    def _save_sessions(self) -> None:
        """Atomically persist active BOSH sessions (sid/rid only) for stateless stdio bridges."""
        if not self.session_store_path or self.transport is not None:
            return
        payload = {bare: sess.to_storage_dict() for bare, sess in self.sessions.items()}
        tmp_path = f"{self.session_store_path}.tmp.{os.getpid()}"
        try:
            parent = os.path.dirname(os.path.abspath(self.session_store_path))
            if parent:
                os.makedirs(parent, exist_ok=True)
            with open(tmp_path, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2)
            os.replace(tmp_path, self.session_store_path)
        except Exception:
            try:
                if os.path.exists(tmp_path):
                    os.unlink(tmp_path)
            except Exception:
                pass

    @staticmethod
    def _is_stale_session_error(exc: Exception) -> bool:
        msg = str(exc).lower()
        if "bosh session terminated" in msg or "item-not-found" in msg:
            return True
        if "404" in msg and ("not found" in msg or "http" in msg or "client error" in msg):
            return True
        if isinstance(exc, urllib.error.HTTPError) and exc.code == 404:
            return True
        return False

    def _try_env_credentials(self, account_jid: Optional[str] = None) -> Optional[Tuple[str, str, str]]:
        env_jid = os.getenv("JSXC_JID", "").strip()
        env_pw = os.getenv("JSXC_PASSWORD", "")
        if not env_jid or not env_pw:
            return None
        if account_jid and _bare_jid(account_jid).lower() != _bare_jid(env_jid).lower():
            return None
        bosh_url = os.getenv("JSXC_BOSH_URL", "").strip() or self.default_bosh_url
        return bosh_url, env_jid, env_pw

    def _next_iq_id(self, prefix: str = "jsxc") -> str:
        return f"{prefix}-{next(self._iq_counter)}"

    def _post_xml(self, bosh_url: str, xml_body: str) -> ET.Element:
        """Send a BOSH XML body and parse the XML response."""
        headers = {"Content-Type": "text/xml; charset=utf-8"}
        if self.transport is not None:
            raw = self.transport(bosh_url, headers, xml_body)
        else:
            try:
                import httpx

                with httpx.Client(timeout=self.timeout) as client:
                    resp = client.post(bosh_url, headers=headers, content=xml_body.encode("utf-8"))
                    resp.raise_for_status()
                    raw = resp.text
            except ImportError:
                req = urllib.request.Request(
                    bosh_url,
                    data=xml_body.encode("utf-8"),
                    headers=headers,
                    method="POST",
                )
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    raw = resp.read().decode("utf-8")

        root = ET.fromstring(raw)
        if root.attrib.get("type") == "terminate":
            condition = root.attrib.get("condition", "unknown")
            raise RuntimeError(f"BOSH session terminated: {condition}")
        return root

    def _make_body(
        self,
        *,
        rid: int,
        sid: Optional[str] = None,
        to: Optional[str] = None,
        extra_attrs: Optional[Dict[str, str]] = None,
    ) -> ET.Element:
        """Build a BOSH <body> element."""
        attrs: Dict[str, str] = {
            "xmlns": NS_BOSH,
            "rid": str(rid),
        }
        if sid is not None:
            attrs["sid"] = sid
        if to is not None:
            attrs["to"] = to
        if extra_attrs:
            attrs.update(extra_attrs)
        return ET.Element("body", attrs)

    def _send_stanza(
        self,
        session: BOSHSession,
        stanza: Optional[ET.Element] = None,
        *,
        _allow_retry: bool = True,
    ) -> ET.Element:
        """Wrap an optional XMPP stanza in a BOSH <body> and send it (re-binding once if stale)."""
        body = self._make_body(rid=session.next_rid(), sid=session.sid)
        if stanza is not None:
            body.append(stanza)
        try:
            resp = self._post_xml(session.bosh_url, ET.tostring(body, encoding="unicode"))
            session.updated_at = time.time()
            self._save_sessions()
            return resp
        except Exception as exc:
            if _allow_retry and self.auto_connect and self._is_stale_session_error(exc):
                creds = self._try_env_credentials(session.bare_jid)
                if creds is not None:
                    bosh_url, env_jid, env_pw = creds
                    self.sessions.pop(session.bare_jid, None)
                    self._save_sessions()
                    self.start_session(bosh_url, env_jid, env_pw, pause=False)
                    fresh = self.sessions[_bare_jid(env_jid)]
                    session.sid = fresh.sid
                    session.rid = fresh.rid
                    session.jid = fresh.jid
                    session.inactivity = fresh.inactivity
                    session.updated_at = fresh.updated_at
                    return self._send_stanza(session, stanza, _allow_retry=False)
            raise

    def _resolve_session(self, account_jid: Optional[str] = None) -> BOSHSession:
        """Return an active BOSHSession by JID, auto-connecting from JSXC_JID/JSXC_PASSWORD if configured."""
        if self.session_store_path and not self.sessions:
            self._load_sessions()

        if self.auto_connect:
            now = time.time()
            expired = [k for k, s in self.sessions.items() if s.is_expired(now)]
            if expired:
                for k in expired:
                    self.sessions.pop(k, None)
                self._save_sessions()

        if account_jid:
            bare = _bare_jid(account_jid)
            if bare in self.sessions:
                return self.sessions[bare]
            if account_jid in self.sessions:
                return self.sessions[account_jid]
            if self.auto_connect:
                creds = self._try_env_credentials(account_jid)
                if creds is not None:
                    bosh_url, env_jid, env_pw = creds
                    self.start_session(bosh_url, env_jid, env_pw, pause=False)
                    return self.sessions[_bare_jid(env_jid)]
            raise ValueError(f"No active BOSH session for '{account_jid}'. Call jsxc_start or jsxc_attach_session first.")
        if len(self.sessions) == 1:
            return next(iter(self.sessions.values()))
        if not self.sessions:
            if self.auto_connect:
                creds = self._try_env_credentials()
                if creds is not None:
                    bosh_url, env_jid, env_pw = creds
                    self.start_session(bosh_url, env_jid, env_pw, pause=False)
                    return self.sessions[_bare_jid(env_jid)]
            raise ValueError("No active BOSH sessions. Call jsxc_start or jsxc_attach_session first.")
        raise ValueError(f"Multiple active sessions ({list(self.sessions.keys())}); specify account_jid.")

    def _open_bosh_session(
        self,
        bosh_url: str,
        domain: str,
        *,
        wait: Optional[int] = None,
    ) -> Tuple[str, int, ET.Element]:
        """Initiate a new BOSH session and return (sid, initial_rid, response_element)."""
        rid = secrets.randbelow(899_999_999) + 100_000_000
        req_wait = self.bosh_wait if wait is None else int(wait)
        body = self._make_body(
            rid=rid,
            to=domain,
            extra_attrs={
                "xml:lang": "en",
                "wait": str(max(1, req_wait)),
                "hold": "1",
                "content": "text/xml; charset=utf-8",
                "ver": "1.6",
                "xmpp:version": "1.0",
                "xmlns:xmpp": NS_XBOSH,
            },
        )
        root = self._post_xml(bosh_url, ET.tostring(body, encoding="unicode"))
        sid = root.attrib.get("sid")
        if not sid:
            raise RuntimeError("BOSH server did not return a session ID (sid).")
        return sid, rid, root

    # --- Services & Discovery ---

    def test_bosh_server(self, bosh_url: Optional[str], domain: str) -> Dict[str, Any]:
        """Test if a BOSH server is reachable and serving the given domain (JSXC.testBOSHServer)."""
        target_url = bosh_url or self.default_bosh_url
        sid, rid, root = self._open_bosh_session(target_url, domain, wait=60)

        mechanisms: List[str] = []
        supports_registration = False
        for elem in root.iter():
            name = _local_name(elem.tag)
            if name == "mechanism" and elem.text:
                mechanisms.append(elem.text.strip())
            elif name == "register":
                supports_registration = True

        # Cleanly terminate probe session
        try:
            term_body = self._make_body(
                rid=rid + 1,
                sid=sid,
                extra_attrs={"type": "terminate"},
            )
            self._post_xml(target_url, ET.tostring(term_body, encoding="unicode"))
        except Exception:
            pass

        return {
            "reachable": True,
            "bosh_url": target_url,
            "domain": domain,
            "sid": sid,
            "wait": root.attrib.get("wait"),
            "requests": root.attrib.get("requests"),
            "inactivity": root.attrib.get("inactivity"),
            "sasl_mechanisms": mechanisms,
            "supports_registration": supports_registration,
        }

    def register_account(
        self,
        bosh_url: Optional[str],
        domain: str,
        username: str,
        password: str,
        email: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Register a new XMPP user via In-Band Registration XEP-0077 (JSXC.register)."""
        target_url = bosh_url or self.default_bosh_url
        sid, rid, _ = self._open_bosh_session(target_url, domain)

        # Query registration fields first
        get_body = self._make_body(rid=rid + 1, sid=sid)
        iq_get = ET.SubElement(get_body, "iq", {"xmlns": NS_CLIENT, "type": "get", "id": self._next_iq_id("reg")})
        ET.SubElement(iq_get, "query", {"xmlns": NS_REGISTER})
        self._post_xml(target_url, ET.tostring(get_body, encoding="unicode"))

        # Submit registration
        set_body = self._make_body(rid=rid + 2, sid=sid)
        iq_set = ET.SubElement(set_body, "iq", {"xmlns": NS_CLIENT, "type": "set", "id": self._next_iq_id("reg")})
        query = ET.SubElement(iq_set, "query", {"xmlns": NS_REGISTER})
        ET.SubElement(query, "username").text = username
        ET.SubElement(query, "password").text = password
        if email:
            ET.SubElement(query, "email").text = email

        resp = self._post_xml(target_url, ET.tostring(set_body, encoding="unicode"))
        self._raise_if_stanza_error(resp, "Registration failed")

        # Terminate temporary registration session
        try:
            term = self._make_body(rid=rid + 3, sid=sid, extra_attrs={"type": "terminate"})
            self._post_xml(target_url, ET.tostring(term, encoding="unicode"))
        except Exception:
            pass

        return {
            "registered": True,
            "jid": f"{username}@{domain}",
            "bosh_url": target_url,
        }

    # --- Session Lifecycle ---

    def start_session(
        self,
        bosh_url: Optional[str],
        jid: str,
        password: str,
        pause: bool = False,
    ) -> Dict[str, Any]:
        """
        Authenticate via BOSH SASL PLAIN, bind resource, and establish XMPP session.

        Mirrors jsxc.start(boshUrl, jid, password) and jsxc.startAndPause(boshUrl, jid, password).
        """
        target_url = bosh_url or self.default_bosh_url
        node, domain, resource = _split_jid(jid)
        if not node or not domain:
            raise ValueError(f"Invalid JID '{jid}'; expected user@domain[/resource].")

        sid, rid, open_root = self._open_bosh_session(target_url, domain)
        try:
            inactivity = int(open_root.attrib.get("inactivity") or 30)
        except ValueError:
            inactivity = 30
        session = BOSHSession(
            bosh_url=target_url,
            jid=_bare_jid(jid),
            sid=sid,
            rid=rid,
            domain=domain,
            inactivity=inactivity,
        )

        # 1. SASL PLAIN auth
        auth_bytes = f"\x00{node}\x00{password}".encode("utf-8")
        auth_b64 = base64.b64encode(auth_bytes).decode("ascii")
        auth_body = self._make_body(rid=session.next_rid(), sid=session.sid)
        auth_el = ET.SubElement(auth_body, "auth", {"xmlns": NS_SASL, "mechanism": "PLAIN"})
        auth_el.text = auth_b64
        auth_resp = self._post_xml(target_url, ET.tostring(auth_body, encoding="unicode"))
        if any(_local_name(el.tag) == "failure" for el in auth_resp.iter()):
            raise RuntimeError("SASL PLAIN authentication failed.")

        # 2. BOSH stream restart
        restart_body = self._make_body(
            rid=session.next_rid(),
            sid=session.sid,
            to=domain,
            extra_attrs={"xmpp:restart": "true", "xmlns:xmpp": NS_XBOSH, "xml:lang": "en"},
        )
        self._post_xml(target_url, ET.tostring(restart_body, encoding="unicode"))

        # 3. Resource binding
        iq_bind = ET.Element("iq", {"xmlns": NS_CLIENT, "type": "set", "id": self._next_iq_id("bind")})
        bind_el = ET.SubElement(iq_bind, "bind", {"xmlns": NS_BIND})
        if resource:
            ET.SubElement(bind_el, "resource").text = resource
        bind_resp = self._send_stanza(session, iq_bind, _allow_retry=False)
        self._raise_if_stanza_error(bind_resp, "Resource bind failed")
        for el in bind_resp.iter():
            if _local_name(el.tag) == "jid" and el.text:
                session.jid = el.text.strip()
                break

        # 4. Session establishment (RFC 3921 / legacy XMPP servers)
        iq_sess = ET.Element("iq", {"xmlns": NS_CLIENT, "type": "set", "id": self._next_iq_id("sess")})
        ET.SubElement(iq_sess, "session", {"xmlns": NS_SESSION})
        sess_resp = self._send_stanza(session, iq_sess, _allow_retry=False)
        self._raise_if_stanza_error(sess_resp, "Session establishment failed")

        # 5. Send initial presence unless pausing for pre-bind
        if not pause:
            presence = ET.Element("presence", {"xmlns": NS_CLIENT})
            self._send_stanza(session, presence, _allow_retry=False)

        session.updated_at = time.time()
        self.sessions[session.bare_jid] = session
        self._save_sessions()
        result = session.to_dict()
        result["paused"] = pause
        return result

    def attach_session(self, bosh_url: str, jid: str, sid: str, rid: int) -> Dict[str, Any]:
        """Attach an existing pre-bound BOSH session (jsxc.start(boshUrl, jid, sid, rid))."""
        session = BOSHSession(bosh_url=bosh_url, jid=jid, sid=sid, rid=int(rid))
        self.sessions[session.bare_jid] = session
        self._save_sessions()
        return session.to_dict()

    def list_sessions(self) -> Dict[str, Any]:
        """Return cached/active BOSH sessions (mirrors jsxc.numberOfCachedAccounts)."""
        if self.session_store_path and not self.sessions:
            self._load_sessions()
        if self.auto_connect:
            now = time.time()
            expired = [k for k, s in self.sessions.items() if s.is_expired(now)]
            if expired:
                for k in expired:
                    self.sessions.pop(k, None)
                self._save_sessions()
        return {
            "number_of_cached_accounts": len(self.sessions),
            "accounts": [s.to_dict() for s in self.sessions.values()],
        }

    def disconnect(self, account_jid: Optional[str] = None) -> Dict[str, Any]:
        """Disconnect one or all BOSH sessions (jsxc.disconnect)."""
        if self.session_store_path and not self.sessions:
            self._load_sessions()
        targets = (
            [self._resolve_session(account_jid)]
            if account_jid
            else list(self.sessions.values())
        )
        disconnected: List[str] = []
        for session in targets:
            try:
                term_body = self._make_body(
                    rid=session.next_rid(),
                    sid=session.sid,
                    extra_attrs={"type": "terminate"},
                )
                ET.SubElement(term_body, "presence", {"xmlns": NS_CLIENT, "type": "unavailable"})
                self._post_xml(session.bosh_url, ET.tostring(term_body, encoding="unicode"))
            except Exception:
                pass
            self.sessions.pop(session.bare_jid, None)
            disconnected.append(session.jid)

        self._save_sessions()
        return {"disconnected": disconnected, "remaining": len(self.sessions)}

    # --- Roster & Messaging ---

    def get_roster(self, account_jid: Optional[str] = None) -> List[Dict[str, Any]]:
        """Fetch XMPP roster contacts (jabber:iq:roster)."""
        session = self._resolve_session(account_jid)
        iq = ET.Element("iq", {"xmlns": NS_CLIENT, "type": "get", "id": self._next_iq_id("roster")})
        ET.SubElement(iq, "query", {"xmlns": NS_ROSTER})
        resp = self._send_stanza(session, iq)
        self._raise_if_stanza_error(resp, "Roster fetch failed")

        contacts: List[Dict[str, Any]] = []
        for item in resp.iter():
            if _local_name(item.tag) == "item":
                groups = [g.text.strip() for g in item if _local_name(g.tag) == "group" and g.text]
                contacts.append(
                    {
                        "jid": item.attrib.get("jid", ""),
                        "name": item.attrib.get("name", ""),
                        "subscription": item.attrib.get("subscription", "none"),
                        "groups": groups,
                    }
                )
        return contacts

    def add_contact(
        self,
        contact_jid: str,
        name: Optional[str] = None,
        groups: Optional[List[str]] = None,
        subscribe: bool = True,
        account_jid: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Add a contact to the roster and optionally send subscription (contact.addToContactList)."""
        session = self._resolve_session(account_jid)
        iq = ET.Element("iq", {"xmlns": NS_CLIENT, "type": "set", "id": self._next_iq_id("roster-add")})
        query = ET.SubElement(iq, "query", {"xmlns": NS_ROSTER})
        item_attrs = {"jid": _bare_jid(contact_jid)}
        if name:
            item_attrs["name"] = name
        item = ET.SubElement(query, "item", item_attrs)
        for grp in groups or []:
            ET.SubElement(item, "group").text = grp

        resp = self._send_stanza(session, iq)
        self._raise_if_stanza_error(resp, "Add contact failed")

        if subscribe:
            pres = ET.Element("presence", {"xmlns": NS_CLIENT, "to": _bare_jid(contact_jid), "type": "subscribe"})
            self._send_stanza(session, pres)

        return {"added": _bare_jid(contact_jid), "name": name, "subscribed": subscribe}

    def remove_contact(self, contact_jid: str, account_jid: Optional[str] = None) -> Dict[str, Any]:
        """Remove a contact from the XMPP roster (subscription='remove')."""
        session = self._resolve_session(account_jid)
        bare = _bare_jid(contact_jid)
        iq = ET.Element("iq", {"xmlns": NS_CLIENT, "type": "set", "id": self._next_iq_id("roster-del")})
        query = ET.SubElement(iq, "query", {"xmlns": NS_ROSTER})
        ET.SubElement(query, "item", {"jid": bare, "subscription": "remove"})
        resp = self._send_stanza(session, iq)
        self._raise_if_stanza_error(resp, "Remove contact failed")
        return {"removed": bare, "account": session.jid}

    def set_presence(
        self,
        show: Optional[str] = None,
        status: Optional[str] = None,
        presence_type: Optional[str] = None,
        priority: Optional[int] = None,
        account_jid: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Publish XMPP presence (online/chat/away/xa/dnd + optional status message)."""
        session = self._resolve_session(account_jid)
        if show and show not in VALID_PRESENCE_SHOW:
            raise ValueError(f"Invalid presence show '{show}'; expected one of {VALID_PRESENCE_SHOW}.")
        attrs = {"xmlns": NS_CLIENT}
        if presence_type:
            attrs["type"] = presence_type
        pres = ET.Element("presence", attrs)
        if show:
            ET.SubElement(pres, "show").text = show
        if status is not None and status != "":
            ET.SubElement(pres, "status").text = status
        if priority is not None:
            ET.SubElement(pres, "priority").text = str(int(priority))
        self._send_stanza(session, pres)
        return {
            "account": session.jid,
            "type": presence_type or "available",
            "show": show or "available",
            "status": status or "",
            "priority": priority,
        }

    def send_message(
        self,
        to_jid: str,
        body_text: str,
        msg_type: str = "chat",
        account_jid: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Send an XMPP chat or groupchat message over BOSH."""
        session = self._resolve_session(account_jid)
        msg_id = self._next_iq_id("msg")
        msg = ET.Element(
            "message",
            {"xmlns": NS_CLIENT, "to": to_jid, "type": msg_type, "id": msg_id},
        )
        ET.SubElement(msg, "body").text = body_text
        self._send_stanza(session, msg)
        return {"sent": True, "id": msg_id, "to": to_jid, "type": msg_type, "from": session.jid}

    def poll_stanzas(self, account_jid: Optional[str] = None) -> Dict[str, Any]:
        """Poll BOSH for pending incoming messages, presences, and WebRTC/Jingle call events."""
        session = self._resolve_session(account_jid)
        resp = self._send_stanza(session, None)
        messages: List[Dict[str, Any]] = []
        presences: List[Dict[str, Any]] = []
        calls: List[Dict[str, Any]] = []

        for child in resp:
            tag = _local_name(child.tag)
            if tag == "message":
                body_el = next((c for c in child if _local_name(c.tag) == "body"), None)
                jingle_msg_el = next(
                    (
                        c
                        for c in child
                        if _local_name(c.tag) in JINGLE_MSG_ACTIONS
                        and (NS_JINGLE_MSG in c.tag or c.attrib.get("xmlns") == NS_JINGLE_MSG)
                    ),
                    None,
                )
                if jingle_msg_el is not None:
                    action = _local_name(jingle_msg_el.tag)
                    media = [
                        d.attrib.get("media", "")
                        for d in jingle_msg_el
                        if _local_name(d.tag) == "description" and d.attrib.get("media")
                    ]
                    reason_name = ""
                    for r in jingle_msg_el:
                        if _local_name(r.tag) == "reason":
                            reason_name = next((_local_name(rc.tag) for rc in r if _local_name(rc.tag) != "text"), "")
                            break
                    calls.append(
                        {
                            "protocol": "xep-0353",
                            "action": action,
                            "call_id": jingle_msg_el.attrib.get("id", ""),
                            "from": child.attrib.get("from", ""),
                            "to": child.attrib.get("to", ""),
                            "media": media,
                            "audio": "audio" in media,
                            "video": "video" in media,
                            "reason": reason_name,
                        }
                    )
                if body_el is not None or jingle_msg_el is None:
                    messages.append(
                        {
                            "from": child.attrib.get("from", ""),
                            "to": child.attrib.get("to", ""),
                            "type": child.attrib.get("type", "normal"),
                            "id": child.attrib.get("id", ""),
                            "body": body_el.text if body_el is not None and body_el.text else "",
                        }
                    )
            elif tag == "presence":
                show_el = next((c for c in child if _local_name(c.tag) == "show"), None)
                status_el = next((c for c in child if _local_name(c.tag) == "status"), None)
                presences.append(
                    {
                        "from": child.attrib.get("from", ""),
                        "type": child.attrib.get("type", "available"),
                        "show": show_el.text if show_el is not None and show_el.text else "",
                        "status": status_el.text if status_el is not None and status_el.text else "",
                    }
                )
            elif tag == "iq":
                jingle_el = next(
                    (
                        c
                        for c in child
                        if _local_name(c.tag) == "jingle"
                        and (NS_JINGLE in c.tag or c.attrib.get("xmlns") == NS_JINGLE)
                    ),
                    None,
                )
                if jingle_el is not None:
                    reason_name = ""
                    for r in jingle_el:
                        if _local_name(r.tag) == "reason":
                            reason_name = next((_local_name(rc.tag) for rc in r if _local_name(rc.tag) != "text"), "")
                            break
                    calls.append(
                        {
                            "protocol": "xep-0166",
                            "action": jingle_el.attrib.get("action", ""),
                            "call_id": jingle_el.attrib.get("sid", ""),
                            "iq_id": child.attrib.get("id", ""),
                            "from": child.attrib.get("from", ""),
                            "to": child.attrib.get("to", ""),
                            "initiator": jingle_el.attrib.get("initiator", ""),
                            "reason": reason_name,
                        }
                    )

        return {"account": session.jid, "messages": messages, "presences": presences, "calls": calls}

    # --- WebRTC / Jingle Call Signaling (XEP-0353, XEP-0166, XEP-0215) ---

    def propose_call(
        self,
        to_jid: str,
        audio: bool = True,
        video: bool = False,
        call_id: Optional[str] = None,
        account_jid: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Initiate an audio/video call via XEP-0353 Jingle Message Initiation (<propose>)."""
        if not audio and not video:
            raise ValueError("At least one of audio=True or video=True must be enabled.")
        session = self._resolve_session(account_jid)
        cid = call_id or f"call-{secrets.token_hex(8)}"
        msg_id = self._next_iq_id("call-propose")
        msg = ET.Element("message", {"xmlns": NS_CLIENT, "to": to_jid, "type": "chat", "id": msg_id})
        propose = ET.SubElement(msg, "propose", {"xmlns": NS_JINGLE_MSG, "id": cid})
        media: List[str] = []
        if audio:
            ET.SubElement(propose, "description", {"xmlns": NS_JINGLE_RTP, "media": "audio"})
            media.append("audio")
        if video:
            ET.SubElement(propose, "description", {"xmlns": NS_JINGLE_RTP, "media": "video"})
            media.append("video")
        self._send_stanza(session, msg)
        return {
            "action": "propose",
            "protocol": "xep-0353",
            "call_id": cid,
            "message_id": msg_id,
            "from": session.jid,
            "to": to_jid,
            "audio": audio,
            "video": video,
            "media": media,
            "status": "ringing_remote",
        }

    def ring_call(
        self,
        to_jid: str,
        call_id: str,
        account_jid: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Notify caller that an incoming call is ringing (XEP-0353 <ringing>)."""
        if not call_id:
            raise ValueError("call_id is required.")
        session = self._resolve_session(account_jid)
        msg_id = self._next_iq_id("call-ring")
        msg = ET.Element("message", {"xmlns": NS_CLIENT, "to": to_jid, "type": "chat", "id": msg_id})
        ET.SubElement(msg, "ringing", {"xmlns": NS_JINGLE_MSG, "id": call_id})
        self._send_stanza(session, msg)
        return {"action": "ringing", "protocol": "xep-0353", "call_id": call_id, "from": session.jid, "to": to_jid}

    def accept_call(
        self,
        to_jid: str,
        call_id: str,
        account_jid: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Accept an incoming call (XEP-0353 <proceed>), signaling the caller to start WebRTC/Jingle."""
        if not call_id:
            raise ValueError("call_id is required.")
        session = self._resolve_session(account_jid)
        msg_id = self._next_iq_id("call-accept")
        msg = ET.Element("message", {"xmlns": NS_CLIENT, "to": to_jid, "type": "chat", "id": msg_id})
        ET.SubElement(msg, "proceed", {"xmlns": NS_JINGLE_MSG, "id": call_id})
        self._send_stanza(session, msg)
        return {"action": "proceed", "protocol": "xep-0353", "call_id": call_id, "from": session.jid, "to": to_jid, "accepted": True}

    def reject_call(
        self,
        to_jid: str,
        call_id: str,
        reason: str = "decline",
        account_jid: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Reject an incoming call (XEP-0353 <reject>)."""
        if not call_id:
            raise ValueError("call_id is required.")
        if reason not in VALID_JINGLE_REASONS:
            raise ValueError(f"Invalid Jingle reason '{reason}'.")
        session = self._resolve_session(account_jid)
        msg_id = self._next_iq_id("call-reject")
        msg = ET.Element("message", {"xmlns": NS_CLIENT, "to": to_jid, "type": "chat", "id": msg_id})
        rej = ET.SubElement(msg, "reject", {"xmlns": NS_JINGLE_MSG, "id": call_id})
        reason_el = ET.SubElement(rej, "reason", {"xmlns": NS_JINGLE})
        ET.SubElement(reason_el, reason)
        self._send_stanza(session, msg)
        return {"action": "reject", "protocol": "xep-0353", "call_id": call_id, "reason": reason, "from": session.jid, "to": to_jid}

    def retract_call(
        self,
        to_jid: str,
        call_id: str,
        reason: str = "cancel",
        account_jid: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Cancel an outgoing ringing call before it is answered (XEP-0353 <retract>)."""
        if not call_id:
            raise ValueError("call_id is required.")
        if reason not in VALID_JINGLE_REASONS:
            raise ValueError(f"Invalid Jingle reason '{reason}'.")
        session = self._resolve_session(account_jid)
        msg_id = self._next_iq_id("call-retract")
        msg = ET.Element("message", {"xmlns": NS_CLIENT, "to": to_jid, "type": "chat", "id": msg_id})
        ret = ET.SubElement(msg, "retract", {"xmlns": NS_JINGLE_MSG, "id": call_id})
        reason_el = ET.SubElement(ret, "reason", {"xmlns": NS_JINGLE})
        ET.SubElement(reason_el, reason)
        self._send_stanza(session, msg)
        return {"action": "retract", "protocol": "xep-0353", "call_id": call_id, "reason": reason, "from": session.jid, "to": to_jid}

    def terminate_call(
        self,
        to_jid: str,
        call_id: str,
        reason: str = "success",
        text: Optional[str] = None,
        account_jid: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Hang up an active Jingle call (XEP-0166 session-terminate IQ)."""
        if not call_id:
            raise ValueError("call_id (Jingle sid) is required.")
        if reason not in VALID_JINGLE_REASONS:
            raise ValueError(f"Invalid Jingle reason '{reason}'.")
        session = self._resolve_session(account_jid)
        iq_id = self._next_iq_id("jingle-term")
        iq = ET.Element("iq", {"xmlns": NS_CLIENT, "type": "set", "to": to_jid, "id": iq_id})
        jingle = ET.SubElement(iq, "jingle", {"xmlns": NS_JINGLE, "action": "session-terminate", "sid": call_id})
        reason_el = ET.SubElement(jingle, "reason")
        ET.SubElement(reason_el, reason)
        if text:
            ET.SubElement(reason_el, "text").text = text
        resp = self._send_stanza(session, iq)
        self._raise_if_stanza_error(resp, "Jingle session-terminate failed")
        return {
            "action": "session-terminate",
            "protocol": "xep-0166",
            "call_id": call_id,
            "reason": reason,
            "text": text,
            "from": session.jid,
            "to": to_jid,
            "terminated": True,
        }

    def discover_ice_servers(
        self,
        domain: Optional[str] = None,
        account_jid: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Discover STUN/TURN servers via XEP-0215 External Service Discovery (urn:xmpp:extdisco:2)
        and return both raw services and WebRTC-ready JSXC RTCPeerConfig.iceServers.
        """
        session = self._resolve_session(account_jid)
        target_domain = domain or session.domain
        iq = ET.Element("iq", {"xmlns": NS_CLIENT, "type": "get", "to": target_domain, "id": self._next_iq_id("extdisco")})
        ET.SubElement(iq, "services", {"xmlns": NS_EXTDISCO})
        resp = self._send_stanza(session, iq)
        self._raise_if_stanza_error(resp, "External service discovery (XEP-0215) failed")

        services: List[Dict[str, Any]] = []
        ice_servers: List[Dict[str, Any]] = []
        for el in resp.iter():
            if _local_name(el.tag) != "service":
                continue
            svc_type = el.attrib.get("type", "").lower()
            host = el.attrib.get("host", "")
            port = el.attrib.get("port", "")
            transport = el.attrib.get("transport", "").lower()
            username = el.attrib.get("username", "")
            password = el.attrib.get("password", "")
            expires = el.attrib.get("expires", "")

            entry = {
                "type": svc_type,
                "host": host,
                "port": int(port) if port.isdigit() else port,
                "transport": transport,
                "username": username,
                "password": password,
                "expires": expires,
            }
            services.append(entry)

            if svc_type in ("stun", "stuns", "turn", "turns") and host:
                uri = f"{svc_type}:{host}"
                if port:
                    uri += f":{port}"
                if transport and svc_type in ("turn", "turns"):
                    uri += f"?transport={transport}"
                ice: Dict[str, Any] = {"urls": uri}
                if username:
                    ice["username"] = username
                if password:
                    ice["credential"] = password
                ice_servers.append(ice)

        return {
            "domain": target_domain,
            "services": services,
            "ice_servers": ice_servers,
            "RTCPeerConfig": {
                "ttl": 3600,
                "iceServers": ice_servers or [{"urls": "stun:stun.stunprotocol.org"}],
            },
            "has_turn": any(s["type"] in ("turn", "turns") for s in services),
            "has_stun": any(s["type"] in ("stun", "stuns") for s in services),
        }

    def discover_services(
        self,
        target_jid: Optional[str] = None,
        account_jid: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Query XEP-0030 disco#info and disco#items to inspect server/peer WebRTC, Jingle & MUC capabilities."""
        session = self._resolve_session(account_jid)
        target = target_jid or session.domain

        iq_info = ET.Element("iq", {"xmlns": NS_CLIENT, "type": "get", "to": target, "id": self._next_iq_id("disco-info")})
        ET.SubElement(iq_info, "query", {"xmlns": NS_DISCO_INFO})
        info_resp = self._send_stanza(session, iq_info)
        self._raise_if_stanza_error(info_resp, "disco#info failed")

        identities: List[Dict[str, str]] = []
        features: List[str] = []
        for el in info_resp.iter():
            name = _local_name(el.tag)
            if name == "identity":
                identities.append(
                    {
                        "category": el.attrib.get("category", ""),
                        "type": el.attrib.get("type", ""),
                        "name": el.attrib.get("name", ""),
                    }
                )
            elif name == "feature" and el.attrib.get("var"):
                features.append(el.attrib["var"])

        items: List[Dict[str, str]] = []
        try:
            iq_items = ET.Element("iq", {"xmlns": NS_CLIENT, "type": "get", "to": target, "id": self._next_iq_id("disco-items")})
            ET.SubElement(iq_items, "query", {"xmlns": NS_DISCO_ITEMS})
            items_resp = self._send_stanza(session, iq_items)
            for el in items_resp.iter():
                if _local_name(el.tag) == "item" and el.attrib.get("jid"):
                    items.append(
                        {
                            "jid": el.attrib.get("jid", ""),
                            "name": el.attrib.get("name", ""),
                            "node": el.attrib.get("node", ""),
                        }
                    )
        except Exception:
            pass

        feature_set = set(features)
        return {
            "target": target,
            "identities": identities,
            "features": features,
            "items": items,
            "capabilities": {
                "jingle": NS_JINGLE in feature_set,
                "jingle_message_initiation": NS_JINGLE_MSG in feature_set,
                "jingle_rtp_audio": "urn:xmpp:jingle:apps:rtp:audio" in feature_set or NS_JINGLE_RTP in feature_set,
                "jingle_rtp_video": "urn:xmpp:jingle:apps:rtp:video" in feature_set,
                "external_ice_discovery": NS_EXTDISCO in feature_set,
                "muc": NS_MUC in feature_set,
            },
        }

    # --- Multi-User Chat (MUC, XEP-0045) ---

    def join_room(
        self,
        room_jid: str,
        nickname: str,
        password: Optional[str] = None,
        account_jid: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Join or create a MUC room (account.createMultiUserContact + multiUserContact.join)."""
        session = self._resolve_session(account_jid)
        full_room_jid = f"{_bare_jid(room_jid)}/{nickname}"
        pres = ET.Element("presence", {"xmlns": NS_CLIENT, "to": full_room_jid})
        muc_x = ET.SubElement(pres, "x", {"xmlns": NS_MUC})
        if password:
            ET.SubElement(muc_x, "password").text = password
        resp = self._send_stanza(session, pres)
        self._raise_if_stanza_error(resp, "Join room failed")
        return {"joined": full_room_jid, "account": session.jid}

    def leave_room(
        self,
        room_jid: str,
        nickname: str,
        account_jid: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Leave a MUC room (multiUserContact.leave)."""
        session = self._resolve_session(account_jid)
        full_room_jid = f"{_bare_jid(room_jid)}/{nickname}"
        pres = ET.Element("presence", {"xmlns": NS_CLIENT, "to": full_room_jid, "type": "unavailable"})
        self._send_stanza(session, pres)
        return {"left": full_room_jid, "account": session.jid}

    def destroy_room(
        self,
        room_jid: str,
        reason: Optional[str] = None,
        alternate_jid: Optional[str] = None,
        account_jid: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Destroy a MUC room (multiUserContact.destroy)."""
        session = self._resolve_session(account_jid)
        iq = ET.Element("iq", {"xmlns": NS_CLIENT, "type": "set", "to": _bare_jid(room_jid), "id": self._next_iq_id("muc-destroy")})
        query = ET.SubElement(iq, "query", {"xmlns": NS_MUC_OWNER})
        destroy_attrs = {"jid": alternate_jid} if alternate_jid else {}
        destroy_el = ET.SubElement(query, "destroy", destroy_attrs)
        if reason:
            ET.SubElement(destroy_el, "reason").text = reason
        resp = self._send_stanza(session, iq)
        self._raise_if_stanza_error(resp, "Destroy room failed")
        return {"destroyed": _bare_jid(room_jid), "reason": reason}

    def get_room_config(self, room_jid: str, account_jid: Optional[str] = None) -> Dict[str, Any]:
        """Fetch MUC room configuration form as JSON (multiUserContact.getRoomConfigurationForm)."""
        session = self._resolve_session(account_jid)
        iq = ET.Element("iq", {"xmlns": NS_CLIENT, "type": "get", "to": _bare_jid(room_jid), "id": self._next_iq_id("muc-cfg")})
        ET.SubElement(iq, "query", {"xmlns": NS_MUC_OWNER})
        resp = self._send_stanza(session, iq)
        self._raise_if_stanza_error(resp, "Get room configuration failed")

        fields: List[Dict[str, Any]] = []
        for el in resp.iter():
            if _local_name(el.tag) == "field":
                values = [v.text or "" for v in el if _local_name(v.tag) == "value"]
                fields.append(
                    {
                        "var": el.attrib.get("var", ""),
                        "type": el.attrib.get("type", ""),
                        "label": el.attrib.get("label", ""),
                        "values": values,
                    }
                )
        return {"room_jid": _bare_jid(room_jid), "fields": fields}

    def submit_room_config(
        self,
        room_jid: str,
        fields: Dict[str, Any],
        account_jid: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Submit MUC room configuration form (multiUserContact.submitRoomConfigurationForm)."""
        session = self._resolve_session(account_jid)
        iq = ET.Element("iq", {"xmlns": NS_CLIENT, "type": "set", "to": _bare_jid(room_jid), "id": self._next_iq_id("muc-save")})
        query = ET.SubElement(iq, "query", {"xmlns": NS_MUC_OWNER})
        x_el = ET.SubElement(query, "x", {"xmlns": NS_DATA, "type": "submit"})

        form_type = ET.SubElement(x_el, "field", {"var": "FORM_TYPE", "type": "hidden"})
        ET.SubElement(form_type, "value").text = "http://jabber.org/protocol/muc#roomconfig"

        for var, val in fields.items():
            if var == "FORM_TYPE":
                continue
            field_el = ET.SubElement(x_el, "field", {"var": var})
            vals = val if isinstance(val, list) else [val]
            for item in vals:
                ET.SubElement(field_el, "value").text = (
                    "1" if item is True else "0" if item is False else str(item)
                )

        resp = self._send_stanza(session, iq)
        self._raise_if_stanza_error(resp, "Submit room configuration failed")
        return {"configured": _bare_jid(room_jid), "updated_fields": list(fields.keys())}

    # --- JSXC Options & Snippet Generator ---

    @staticmethod
    def build_jsxc_config(
        app_name: str = "web applications",
        lang: str = "en",
        auto_lang: bool = True,
        roster_append: str = "body",
        roster_visibility: str = "shown",
        hide_offline_contacts: bool = False,
        ice_servers: Optional[List[Dict[str, Any]]] = None,
        stun_url: Optional[str] = None,
        turn_url: Optional[str] = None,
        turn_username: Optional[str] = None,
        turn_credential: Optional[str] = None,
        rtc_ttl: int = 3600,
        storage: str = "localStorage",
        disabled_plugins: Optional[List[str]] = None,
        online_help: str = "http://www.jsxc.org/manual.html",
        include_call_snippet: bool = True,
    ) -> Dict[str, Any]:
        """Build a JSXC(options) configuration dictionary matching the JSXC 4.x API (https://jsxc.org/) with WebRTC call ICE support."""
        if roster_visibility not in ("shown", "hidden"):
            raise ValueError("roster_visibility must be 'shown' or 'hidden'")
        if storage not in ("localStorage", "sessionStorage"):
            raise ValueError("storage must be 'localStorage' or 'sessionStorage'")

        resolved_ice: List[Dict[str, Any]] = list(ice_servers) if ice_servers else []
        if stun_url:
            resolved_ice.append({"urls": stun_url})
        if turn_url:
            turn_entry: Dict[str, Any] = {"urls": turn_url}
            if turn_username:
                turn_entry["username"] = turn_username
            if turn_credential:
                turn_entry["credential"] = turn_credential
            resolved_ice.append(turn_entry)
        if not resolved_ice:
            resolved_ice = [{"urls": "stun:stun.stunprotocol.org"}]

        options: Dict[str, Any] = {
            "appName": app_name,
            "lang": lang,
            "autoLang": auto_lang,
            "rosterAppend": roster_append,
            "rosterVisibility": roster_visibility,
            "hideOfflineContacts": hide_offline_contacts,
            "RTCPeerConfig": {
                "ttl": int(rtc_ttl),
                "iceServers": resolved_ice,
            },
            "onlineHelp": online_help,
            "storage": storage,
            "disabledPlugins": disabled_plugins or [],
        }
        snippet_lines = [
            f"const jsxc = new JSXC({json.dumps(options, indent=2)});",
            "// Pre-bound login: jsxc.start(boshUrl, jid, sid, rid);",
        ]
        if include_call_snippet:
            snippet_lines.extend(
                [
                    "// Audio/Video calls use RTCPeerConfig.iceServers (STUN/TURN) + Jingle:",
                    "// const account = jsxc.getAccount(accountUid);",
                    "// const contact = account.getContact(peerJid);",
                    "// contact.startCall('audio' | 'video'); // or click call icon in JSXC chat window",
                ]
            )
        return {"options": options, "snippet": "\n".join(snippet_lines)}

    @staticmethod
    def _raise_if_stanza_error(root: ET.Element, prefix: str) -> None:
        for el in root.iter():
            if _local_name(el.tag) == "error":
                cond = next((_local_name(c.tag) for c in el), el.attrib.get("type", "error"))
                raise RuntimeError(f"{prefix}: {cond}")


_default_client: Optional[JSXCClient] = None


def get_jsxc_client() -> JSXCClient:
    """Return a shared JSXCClient configured from environment variables."""
    global _default_client
    if _default_client is None:
        bosh_url = os.getenv("JSXC_BOSH_URL", "http://localhost:5280/http-bind")
        timeout = float(os.getenv("JSXC_TIMEOUT", "15.0"))
        raw_wait = os.getenv("JSXC_BOSH_WAIT", "3")
        try:
            bosh_wait = max(1, min(int(raw_wait), max(1, int(timeout) - 2)))
        except ValueError:
            bosh_wait = 3
        env_store = os.getenv("JSXC_SESSION_FILE")
        if env_store is None:
            session_store: Optional[str] = os.path.join(
                os.path.dirname(os.path.abspath(__file__)),
                ".jsxc_sessions.json",
            )
        else:
            session_store = env_store.strip() or None
        _default_client = JSXCClient(
            default_bosh_url=bosh_url,
            timeout=timeout,
            bosh_wait=bosh_wait,
            session_store_path=session_store,
            auto_connect=True,
        )
        _default_client._load_sessions()
    return _default_client


def _ensure_session_from_args(client: JSXCClient, args: Dict[str, Any], *, pause: bool = False) -> BOSHSession:
    """Attach a pre-bound (sid, rid) session or start a fresh BOSH session from args/env."""
    bosh_url = (args.get("bosh_url") or os.getenv("JSXC_BOSH_URL") or client.default_bosh_url)
    jid = (args.get("jid") or args.get("account_jid") or os.getenv("JSXC_JID") or "").strip()
    sid = (args.get("sid") or "").strip()
    rid = args.get("rid")

    if sid and rid is not None and str(rid).strip() != "":
        if not jid:
            raise ValueError("jid is required when attaching with sid/rid.")
        client.attach_session(bosh_url, jid, sid, int(rid))
        return client._resolve_session(jid)

    if jid:
        bare = _bare_jid(jid)
        if bare in client.sessions:
            return client.sessions[bare]
    elif len(client.sessions) == 1:
        return next(iter(client.sessions.values()))

    password = (args.get("password") or os.getenv("JSXC_PASSWORD") or "")
    if not jid or not password:
        raise ValueError(
            "Provide either (jid + password), pre-bound (jid + sid + rid + bosh_url), "
            "or set JSXC_JID and JSXC_PASSWORD environment variables."
        )
    client.start_session(bosh_url, jid, password, pause=pause)
    return client._resolve_session(jid)


def dispatch_jsxc_tool(
    tool_name: str,
    args: Optional[Dict[str, Any]] = None,
    client: Optional[JSXCClient] = None,
) -> Dict[str, Any]:
    """Unified stateless/stateful dispatcher used by mcp_proxy/proxy.php and CLI helpers."""
    a = args or {}
    c = client or get_jsxc_client()

    if tool_name == "jsxc_test_bosh":
        domain = str(a.get("domain") or "localhost")
        bosh_url = a.get("bosh_url") or None
        return c.test_bosh_server(bosh_url, domain)

    if tool_name == "jsxc_build_config":
        return JSXCClient.build_jsxc_config(
            app_name=str(a.get("app_name") or "web applications"),
            lang=str(a.get("lang") or "en"),
            auto_lang=bool(a.get("auto_lang", True)),
            roster_append=str(a.get("roster_append") or "body"),
            roster_visibility=str(a.get("roster_visibility") or "shown"),
            hide_offline_contacts=bool(a.get("hide_offline_contacts", False)),
            ice_servers=a.get("ice_servers") if isinstance(a.get("ice_servers"), list) else None,
            stun_url=a.get("stun_url") or None,
            turn_url=a.get("turn_url") or None,
            turn_username=a.get("turn_username") or None,
            turn_credential=a.get("turn_credential") or None,
            rtc_ttl=int(a.get("rtc_ttl") or 3600),
            storage=str(a.get("storage") or "localStorage"),
            disabled_plugins=a.get("disabled_plugins") if isinstance(a.get("disabled_plugins"), list) else None,
            include_call_snippet=bool(a.get("include_call_snippet", True)),
        )

    if tool_name == "jsxc_register":
        domain = str(a.get("domain") or "")
        username = str(a.get("username") or "")
        password = str(a.get("password") or "")
        if not domain or not username or not password:
            raise ValueError("domain, username, and password are required for jsxc_register.")
        return c.register_account(
            bosh_url=a.get("bosh_url") or None,
            domain=domain,
            username=username,
            password=password,
            email=a.get("email") or None,
        )

    if tool_name == "jsxc_prebind":
        jid = str(a.get("jid") or os.getenv("JSXC_JID") or "")
        password = str(a.get("password") or os.getenv("JSXC_PASSWORD") or "")
        if not jid or not password:
            raise ValueError("jid and password are required (or set JSXC_JID and JSXC_PASSWORD).")
        pause = bool(a.get("pause", True))
        return c.start_session(a.get("bosh_url") or None, jid, password, pause=pause)

    # All remaining tools operate on an authenticated or attached BOSH session
    session = _ensure_session_from_args(c, a)
    acct = session.jid
    auto_disconnect = bool(a.get("auto_disconnect", False))

    try:
        if tool_name == "jsxc_send_message":
            to_jid = str(a.get("to_jid") or "")
            body = str(a.get("body") or "")
            if not to_jid or not body:
                raise ValueError("to_jid and body are required for jsxc_send_message.")
            result = c.send_message(to_jid, body, msg_type=str(a.get("msg_type") or "chat"), account_jid=acct)

        elif tool_name == "jsxc_call":
            action = str(a.get("action") or "propose").lower()
            to_jid = str(a.get("to_jid") or "")
            call_id = a.get("call_id") or None
            if not to_jid:
                raise ValueError("to_jid is required for jsxc_call.")
            if action == "propose":
                result = c.propose_call(
                    to_jid=to_jid,
                    audio=bool(a.get("audio", True)),
                    video=bool(a.get("video", False)),
                    call_id=call_id,
                    account_jid=acct,
                )
            elif action in ("ring", "ringing"):
                result = c.ring_call(to_jid=to_jid, call_id=str(call_id or ""), account_jid=acct)
            elif action in ("accept", "proceed"):
                result = c.accept_call(to_jid=to_jid, call_id=str(call_id or ""), account_jid=acct)
            elif action == "reject":
                result = c.reject_call(
                    to_jid=to_jid,
                    call_id=str(call_id or ""),
                    reason=str(a.get("reason") or "decline"),
                    account_jid=acct,
                )
            elif action == "retract":
                result = c.retract_call(
                    to_jid=to_jid,
                    call_id=str(call_id or ""),
                    reason=str(a.get("reason") or "cancel"),
                    account_jid=acct,
                )
            elif action in ("terminate", "hangup", "end"):
                result = c.terminate_call(
                    to_jid=to_jid,
                    call_id=str(call_id or ""),
                    reason=str(a.get("reason") or "success"),
                    text=a.get("text") or None,
                    account_jid=acct,
                )
            else:
                raise ValueError(
                    f"Unknown jsxc_call action '{action}'. Use: propose, ring, accept, reject, retract, terminate."
                )

        elif tool_name == "jsxc_ice_servers":
            result = c.discover_ice_servers(domain=a.get("domain") or None, account_jid=acct)

        elif tool_name == "jsxc_discover":
            result = c.discover_services(target_jid=a.get("target_jid") or None, account_jid=acct)

        elif tool_name == "jsxc_roster":
            action = str(a.get("action") or "list").lower()
            if action == "list":
                result = {"account": acct, "contacts": c.get_roster(account_jid=acct)}
            elif action == "add":
                contact_jid = str(a.get("contact_jid") or "")
                if not contact_jid:
                    raise ValueError("contact_jid is required for jsxc_roster action='add'.")
                groups = a.get("groups") if isinstance(a.get("groups"), list) else None
                result = c.add_contact(
                    contact_jid=contact_jid,
                    name=a.get("name") or None,
                    groups=groups,
                    subscribe=bool(a.get("subscribe", True)),
                    account_jid=acct,
                )
            elif action == "remove":
                contact_jid = str(a.get("contact_jid") or "")
                if not contact_jid:
                    raise ValueError("contact_jid is required for jsxc_roster action='remove'.")
                result = c.remove_contact(contact_jid=contact_jid, account_jid=acct)
            else:
                raise ValueError(f"Unknown jsxc_roster action '{action}'. Use: list, add, remove.")

        elif tool_name == "jsxc_presence":
            action = str(a.get("action") or "set").lower()
            if action == "set":
                result = c.set_presence(
                    show=a.get("show") or None,
                    status=a.get("status"),
                    presence_type=a.get("presence_type") or None,
                    priority=int(a["priority"]) if a.get("priority") is not None and str(a.get("priority")) != "" else None,
                    account_jid=acct,
                )
            elif action == "disconnect":
                auto_disconnect = False
                return c.disconnect(account_jid=acct)
            elif action == "sessions":
                result = c.list_sessions()
            else:
                raise ValueError(f"Unknown jsxc_presence action '{action}'. Use: set, disconnect, sessions.")

        elif tool_name == "jsxc_poll":
            result = c.poll_stanzas(account_jid=acct)

        elif tool_name == "jsxc_muc":
            action = str(a.get("action") or "join").lower()
            room_jid = str(a.get("room_jid") or "")
            if not room_jid:
                raise ValueError("room_jid is required for jsxc_muc.")
            if action == "join":
                nickname = str(a.get("nickname") or _split_jid(acct)[0] or "santa")
                result = c.join_room(
                    room_jid=room_jid,
                    nickname=nickname,
                    password=a.get("room_password") or None,
                    account_jid=acct,
                )
            elif action == "leave":
                nickname = str(a.get("nickname") or _split_jid(acct)[0] or "santa")
                result = c.leave_room(room_jid=room_jid, nickname=nickname, account_jid=acct)
            elif action == "destroy":
                result = c.destroy_room(
                    room_jid=room_jid,
                    reason=a.get("reason") or None,
                    alternate_jid=a.get("alternate_jid") or None,
                    account_jid=acct,
                )
            elif action == "get_config":
                result = c.get_room_config(room_jid=room_jid, account_jid=acct)
            elif action == "submit_config":
                fields = a.get("fields")
                if not isinstance(fields, dict):
                    raise ValueError("fields (object) is required for jsxc_muc action='submit_config'.")
                result = c.submit_room_config(room_jid=room_jid, fields=fields, account_jid=acct)
            else:
                raise ValueError(
                    f"Unknown jsxc_muc action '{action}'. Use: join, leave, destroy, get_config, submit_config."
                )

        else:
            raise ValueError(f"Unknown JSXC tool: {tool_name}")

        if isinstance(result, dict) and session.bare_jid in c.sessions:
            result["session"] = session.to_dict()
        return result
    finally:
        if auto_disconnect and session.bare_jid in c.sessions:
            c.disconnect(account_jid=acct)
