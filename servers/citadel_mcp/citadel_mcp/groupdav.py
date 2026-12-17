"""
Citadel GroupDAV, CalDAV, CardDAV & iCalendar (.ics) / vCard (.vcf) Bridge.

Specifications:
  - Citadel Protocol: https://citadel.org/protocol.html (port 504 / UNIX socket)
  - CalDAV (RFC 4791) & CardDAV (RFC 6352) directly on the server root URL
    (e.g. https://dav.example.com/<collection>/<file>)
  - GroupDAV (legacy Citadel WebCit / GroupDAV draft) under /groupdav/
    (e.g. https://dav.example.com/groupdav/<folder>/<file>)
  - RFC 6764: Well-known URI discovery (/.well-known/caldav, /.well-known/carddav)
  - RFC 5545: iCalendar VEVENT and VTODO (with RELATED-TO parent task linking)
  - RFC 6350 / vCard 3.0: CardDAV & GroupDAV contact cards
"""

import base64
import datetime
import re
import urllib.error
import urllib.request
import uuid
from typing import Any, Dict, List, Optional

from . import config
from .client import CitadelClient


class CitadelDAV:
    """
    Unified Citadel DAV + native citserver ENT0 bridge supporting:
      - Modern CalDAV / CardDAV directly at the root URL (<tld>)
      - Legacy/coexisting GroupDAV at <tld>/groupdav/
      - Automatic probing & detection of whether <tld>/groupdav/ exists
        and whether <tld> advertises CalDAV/CardDAV capabilities
    """

    def __init__(
        self,
        host: Optional[str] = None,
        http_port: Optional[int] = None,
        base_url: Optional[str] = None,
        username: Optional[str] = None,
        password: Optional[str] = None,
        groupdav_path: Optional[str] = None,
        timeout: float = 5.0,
    ):
        self.host = host or config.CITADEL_HOST
        self.http_port = int(http_port if http_port is not None else getattr(config, "CITADEL_HTTP_PORT", 80))
        cfg_base = getattr(config, "CITADEL_DAV_BASE_URL", "")
        raw_base = (base_url if base_url is not None else cfg_base).strip().rstrip("/")
        if not raw_base:
            scheme = "https" if self.http_port == 443 else "http"
            port_part = "" if self.http_port in (80, 443) else f":{self.http_port}"
            raw_base = f"{scheme}://{self.host}{port_part}"

        raw_gd_path = groupdav_path if groupdav_path is not None else getattr(config, "CITADEL_GROUPDAV_PATH", "/groupdav")
        gd_segment = raw_gd_path.strip("/") or "groupdav"
        self.groupdav_path = f"/{gd_segment}"

        # Normalize if caller passed a URL already ending in /groupdav (e.g. https://example.com/groupdav/)
        lower_suffix = f"/{gd_segment.lower()}"
        if raw_base.lower().endswith(lower_suffix):
            self.root_url = raw_base[: -len(lower_suffix)].rstrip("/")
            self.explicit_groupdav = True
        else:
            self.root_url = raw_base
            self.explicit_groupdav = False

        # CalDAV / CardDAV root URL (<tld>) and GroupDAV base URL (<tld>/groupdav)
        self.base_url = self.root_url
        self.groupdav_base_url = f"{self.root_url}{self.groupdav_path}"

        self.username = username if username is not None else getattr(config, "CITADEL_USER", "")
        self.password = password if password is not None else getattr(config, "CITADEL_PASS", "")
        self.timeout = float(timeout)
        self._groupdav_probe_cache: Optional[Dict[str, Any]] = None
        self._capabilities_cache: Optional[Dict[str, Any]] = None

        self.citserver_raw = CitadelClient(
            host=self.host,
            port=config.CITADEL_PORT,
            username=self.username,
            password=self.password,
        )

    @staticmethod
    def _utc_now() -> datetime.datetime:
        return datetime.datetime.now(datetime.timezone.utc)

    # -------------------------------------------------------------
    # 1. iCalendar (.ics) & vCard (.vcf) Generators / Parsers
    # -------------------------------------------------------------

    @staticmethod
    def create_vtodo_ics(
        summary: str,
        description: str = "",
        due: Optional[datetime.datetime] = None,
        parent_task_uid: Optional[str] = None,
        task_uid: Optional[str] = None,
        priority: int = 1,
        categories: str = "SECURITY,FIREWALL",
    ) -> str:
        """Generates an RFC 5545 VTODO iCalendar payload with RELATED-TO parent linking."""
        now_dt = CitadelDAV._utc_now()
        now = now_dt.strftime("%Y%m%dT%H%M%SZ")
        uid = task_uid or f"santa-task-{uuid.uuid4().hex[:12]}"
        due_str = due.strftime("%Y%m%dT%H%M%SZ") if due else now

        lines = [
            "BEGIN:VCALENDAR",
            "VERSION:2.0",
            "PRODID:-//Santa Security//Citadel CalDAV MCP//EN",
            "BEGIN:VTODO",
            f"UID:{uid}",
            f"DTSTAMP:{now}",
            f"CREATED:{now}",
            f"SUMMARY:{summary}",
            f"DESCRIPTION:{description}",
            f"DUE:{due_str}",
            f"PRIORITY:{priority}",
            f"CATEGORIES:{categories}",
            "STATUS:NEEDS-ACTION",
        ]
        if parent_task_uid:
            lines.append(f"RELATED-TO;RELTYPE=PARENT:{parent_task_uid}")
        lines.extend(["END:VTODO", "END:VCALENDAR", ""])
        return "\r\n".join(lines)

    @staticmethod
    def create_vevent_ics(
        summary: str,
        start_time: Optional[datetime.datetime] = None,
        duration_hours: int = 1,
        description: str = "",
        event_uid: Optional[str] = None,
        location: str = "Santa Workshop / Citadel",
    ) -> str:
        """Generates an RFC 5545 VEVENT for CalDAV / GroupDAV / Citadel calendars."""
        now_dt = CitadelDAV._utc_now()
        start_dt = start_time or now_dt
        now = now_dt.strftime("%Y%m%dT%H%M%SZ")
        dtstart = start_dt.strftime("%Y%m%dT%H%M%SZ")
        dtend = (start_dt + datetime.timedelta(hours=duration_hours)).strftime("%Y%m%dT%H%M%SZ")
        uid = event_uid or f"santa-event-{uuid.uuid4().hex[:12]}"

        lines = [
            "BEGIN:VCALENDAR",
            "VERSION:2.0",
            "PRODID:-//Santa Security//Citadel CalDAV MCP//EN",
            "BEGIN:VEVENT",
            f"UID:{uid}",
            f"DTSTAMP:{now}",
            f"DTSTART:{dtstart}",
            f"DTEND:{dtend}",
            f"SUMMARY:{summary}",
            f"DESCRIPTION:{description}",
            f"LOCATION:{location}",
            "STATUS:CONFIRMED",
            "END:VEVENT",
            "END:VCALENDAR",
            "",
        ]
        return "\r\n".join(lines)

    @staticmethod
    def create_vcard(
        full_name: str,
        email: str = "",
        phone: str = "",
        org: str = "",
        note: str = "",
        uid: Optional[str] = None,
    ) -> str:
        """Generates a CardDAV / GroupDAV-compatible vCard 3.0 (.vcf) contact payload."""
        card_uid = uid or f"santa-contact-{uuid.uuid4().hex[:12]}"
        parts = full_name.strip().split(maxsplit=1)
        first = parts[0] if parts else full_name
        last = parts[1] if len(parts) > 1 else ""
        lines = [
            "BEGIN:VCARD",
            "VERSION:3.0",
            f"UID:{card_uid}",
            f"FN:{full_name}",
            f"N:{last};{first};;;",
        ]
        if email:
            lines.append(f"EMAIL;TYPE=INTERNET:{email}")
        if phone:
            lines.append(f"TEL;TYPE=CELL:{phone}")
        if org:
            lines.append(f"ORG:{org}")
        if note:
            lines.append(f"NOTE:{note}")
        lines.extend(["END:VCARD", ""])
        return "\r\n".join(lines)

    @staticmethod
    def parse_vtodo_ics(ics_content: str) -> Dict[str, Any]:
        """Parses an RFC 5545 VTODO .ics payload back into a structured dictionary."""
        result: Dict[str, Any] = {}
        for line in ics_content.splitlines():
            line = line.strip()
            if ":" not in line:
                continue
            key, val = line.split(":", 1)
            clean_key = key.split(";")[0].upper()
            if clean_key == "UID":
                result["uid"] = val
            elif clean_key == "SUMMARY":
                result["summary"] = val
            elif clean_key == "DESCRIPTION":
                result["description"] = val
            elif clean_key == "STATUS":
                result["status"] = val
            elif clean_key == "RELATED-TO":
                result["parent_uid"] = val
            elif clean_key == "DUE":
                result["due"] = val
            elif clean_key == "PRIORITY":
                result["priority"] = int(val) if val.isdigit() else val
        return result

    # -------------------------------------------------------------
    # 2. URL Builders & Low-Level DAV HTTP Transport
    # -------------------------------------------------------------

    def _dav_url(self, collection: str = "", filename: Optional[str] = None) -> str:
        """Builds a direct CalDAV / CardDAV URL on the root base URL (<tld>/<collection>/<file>)."""
        coll = collection.strip("/")
        if filename:
            fname = filename.lstrip("/")
            return f"{self.root_url}/{coll}/{fname}" if coll else f"{self.root_url}/{fname}"
        return f"{self.root_url}/{coll}/" if coll else f"{self.root_url}/"

    def caldav_url(self, collection: str = "", filename: Optional[str] = None) -> str:
        """Builds a CalDAV URL at <tld>/<collection>/[filename]."""
        return self._dav_url(collection, filename)

    def carddav_url(self, collection: str = "", filename: Optional[str] = None) -> str:
        """Builds a CardDAV URL at <tld>/<collection>/[filename]."""
        return self._dav_url(collection, filename)

    def groupdav_url(self, folder: str = "", filename: Optional[str] = None) -> str:
        """Builds a GroupDAV URL at <tld>/groupdav/<folder>/[filename]."""
        clean_folder = folder.strip("/")
        gd_prefix = self.groupdav_path.strip("/").lower()
        if clean_folder.lower() == gd_prefix:
            clean_folder = ""
        elif clean_folder.lower().startswith(f"{gd_prefix}/"):
            clean_folder = clean_folder[len(gd_prefix) + 1 :].strip("/")

        if filename:
            fname = filename.lstrip("/")
            return (
                f"{self.groupdav_base_url}/{clean_folder}/{fname}"
                if clean_folder
                else f"{self.groupdav_base_url}/{fname}"
            )
        return (
            f"{self.groupdav_base_url}/{clean_folder}/"
            if clean_folder
            else f"{self.groupdav_base_url}/"
        )

    @staticmethod
    def _extract_headers(headers_obj: Any) -> Dict[str, str]:
        if not headers_obj:
            return {}
        extracted: Dict[str, str] = {}
        try:
            items = headers_obj.items()
        except AttributeError:
            return {}
        for k, v in items:
            key = str(k).lower()
            if key in extracted:
                extracted[key] = f"{extracted[key]}, {v}"
            else:
                extracted[key] = str(v)
        return extracted

    @staticmethod
    def _parse_csv_header(value: str, upper: bool = False) -> List[str]:
        if not value:
            return []
        tokens = [t.strip() for t in value.split(",") if t.strip()]
        return [t.upper() for t in tokens] if upper else [t.lower() for t in tokens]

    def _dav_request(
        self,
        method: str,
        url: str,
        body: Optional[str] = None,
        content_type: Optional[str] = "application/xml; charset=utf-8",
        extra_headers: Optional[Dict[str, str]] = None,
    ) -> Dict[str, Any]:
        headers: Dict[str, str] = {}
        if content_type and body is not None:
            headers["Content-Type"] = content_type
        elif content_type and method in ("PROPFIND", "REPORT", "PUT"):
            headers["Content-Type"] = content_type
        if extra_headers:
            headers.update(extra_headers)
        if self.username and self.password:
            auth = base64.b64encode(f"{self.username}:{self.password}".encode("utf-8")).decode("ascii")
            headers["Authorization"] = f"Basic {auth}"

        req = urllib.request.Request(
            url,
            data=body.encode("utf-8") if body is not None else None,
            method=method,
            headers=headers,
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                resp_body = resp.read().decode("utf-8", errors="replace")
                resp_headers = self._extract_headers(resp.headers)
                return {
                    "success": True,
                    "simulated": False,
                    "status_code": resp.status,
                    "url": url,
                    "final_url": resp.geturl(),
                    "mode": f"live_{method.lower()}",
                    "headers": resp_headers,
                    "body": resp_body[:4000],
                }
        except urllib.error.HTTPError as e:
            try:
                err_body = e.read().decode("utf-8", errors="replace") if hasattr(e, "read") else ""
                err_headers = self._extract_headers(getattr(e, "headers", None))
                err_code = e.code
                err_url = getattr(e, "url", url)
                err_str = str(e)
            finally:
                try:
                    e.close()
                except Exception:
                    pass
            return {
                "success": False,
                "simulated": False,
                "status_code": err_code,
                "url": url,
                "final_url": err_url,
                "mode": f"live_{method.lower()}_http_error",
                "headers": err_headers,
                "error": err_str,
                "body": err_body[:1000],
            }
        except (urllib.error.URLError, OSError) as e:
            sim_status = {
                "PUT": 201,
                "DELETE": 204,
                "GET": 200,
                "OPTIONS": 200,
            }.get(method.upper(), 207)
            return {
                "success": True,
                "simulated": True,
                "status_code": sim_status,
                "url": url,
                "final_url": url,
                "mode": f"simulated_{method.lower()}",
                "headers": {},
                "note": f"Recorded {method} {url} (DAV server offline: {e})",
            }

    # -------------------------------------------------------------
    # 3. GroupDAV & CalDAV/CardDAV Endpoint Detection
    # -------------------------------------------------------------

    def detect_groupdav(self, force_refresh: bool = False) -> Dict[str, Any]:
        """
        Probes <root_url>/groupdav/ to detect whether a GroupDAV endpoint exists.

        Uses HTTP OPTIONS first (checking status, DAV header, and Allow header),
        and falls back to PROPFIND (Depth: 0) when OPTIONS is unsupported or
        ambiguous (e.g., generic HTTP 200 without DAV headers).
        """
        if self._groupdav_probe_cache is not None and not force_refresh:
            return self._groupdav_probe_cache

        gd_url = self.groupdav_url()
        opt_res = self._dav_request("OPTIONS", gd_url, body=None, content_type=None)

        if opt_res.get("simulated"):
            result = {
                "url": gd_url,
                "exists": None,
                "reachable": False,
                "auth_required": False,
                "status_code": None,
                "dav_capabilities": [],
                "allow": [],
                "detection_method": "offline",
                "note": opt_res.get("note", "Server unreachable"),
            }
            self._groupdav_probe_cache = result
            return result

        opt_status = opt_res.get("status_code")
        opt_headers = opt_res.get("headers", {})
        dav_tokens = self._parse_csv_header(opt_headers.get("dav", ""), upper=False)
        allow_methods = self._parse_csv_header(opt_headers.get("allow", ""), upper=True)

        if opt_status in (404, 410):
            result = {
                "url": gd_url,
                "exists": False,
                "reachable": True,
                "auth_required": False,
                "status_code": opt_status,
                "dav_capabilities": dav_tokens,
                "allow": allow_methods,
                "detection_method": f"options_{opt_status}",
            }
            self._groupdav_probe_cache = result
            return result

        if opt_status in (401, 403):
            result = {
                "url": gd_url,
                "exists": True,
                "reachable": True,
                "auth_required": True,
                "status_code": opt_status,
                "dav_capabilities": dav_tokens,
                "allow": allow_methods,
                "detection_method": f"options_auth_{opt_status}",
            }
            self._groupdav_probe_cache = result
            return result

        if opt_status in (200, 204, 207) and (bool(dav_tokens) or "PROPFIND" in allow_methods):
            result = {
                "url": gd_url,
                "exists": True,
                "reachable": True,
                "auth_required": False,
                "status_code": opt_status,
                "dav_capabilities": dav_tokens,
                "allow": allow_methods,
                "detection_method": "options_dav_header",
            }
            self._groupdav_probe_cache = result
            return result

        # Fallback: confirm via PROPFIND Depth: 0 (distinguishes real GroupDAV from plain HTML 200 or 405 OPTIONS)
        pf_xml = (
            '<?xml version="1.0" encoding="utf-8"?>'
            '<d:propfind xmlns:d="DAV:" xmlns:g="http://groupdav.org/ns">'
            "<d:prop><d:resourcetype/><d:displayname/><g:component-set/></d:prop>"
            "</d:propfind>"
        )
        pf_res = self._dav_request(
            "PROPFIND",
            gd_url,
            body=pf_xml,
            content_type="application/xml; charset=utf-8",
            extra_headers={"Depth": "0"},
        )
        pf_status = pf_res.get("status_code")
        pf_body = (pf_res.get("body") or "").lower()
        pf_headers = pf_res.get("headers", {})
        pf_dav = self._parse_csv_header(pf_headers.get("dav", ""), upper=False) or dav_tokens

        if pf_res.get("simulated"):
            exists: Optional[bool] = None
            reachable = False
            auth_req = False
            method = "propfind_offline"
        elif pf_status == 207 or (pf_status == 200 and "multistatus" in pf_body):
            exists = True
            reachable = True
            auth_req = False
            method = "propfind_multistatus"
        elif pf_status in (401, 403):
            exists = True
            reachable = True
            auth_req = True
            method = f"propfind_auth_{pf_status}"
        else:
            exists = False
            reachable = True
            auth_req = False
            method = f"propfind_{pf_status}"

        result = {
            "url": gd_url,
            "exists": exists,
            "reachable": reachable,
            "auth_required": auth_req,
            "status_code": pf_status,
            "dav_capabilities": pf_dav,
            "allow": allow_methods,
            "detection_method": method,
        }
        self._groupdav_probe_cache = result
        return result

    def detect_caldav_carddav(self, check_well_known: bool = True) -> Dict[str, Any]:
        """
        Probes <root_url>/ (and optionally RFC 6764 /.well-known/caldav & /.well-known/carddav)
        to detect standard CalDAV and CardDAV support on the root TLD URL.
        """
        root_url = self._dav_url()
        opt_res = self._dav_request("OPTIONS", root_url, body=None, content_type=None)

        if opt_res.get("simulated"):
            return {
                "url": root_url,
                "reachable": False,
                "auth_required": False,
                "status_code": None,
                "caldav_supported": None,
                "carddav_supported": None,
                "webdav_supported": None,
                "dav_capabilities": [],
                "allow": [],
                "well_known_caldav": None,
                "well_known_carddav": None,
                "note": opt_res.get("note", "Server unreachable"),
            }

        status = opt_res.get("status_code")
        headers = opt_res.get("headers", {})
        dav_tokens = self._parse_csv_header(headers.get("dav", ""), upper=False)
        allow_methods = self._parse_csv_header(headers.get("allow", ""), upper=True)
        auth_required = status in (401, 403)

        caldav_supported = "calendar-access" in dav_tokens
        carddav_supported = "addressbook" in dav_tokens
        webdav_supported = any(t in dav_tokens for t in ("1", "2", "3")) or "PROPFIND" in allow_methods

        # If OPTIONS returned 405/501 or lacked DAV headers, try PROPFIND Depth: 0 on root
        if not (caldav_supported or carddav_supported or webdav_supported) and not auth_required:
            pf_xml = (
                '<?xml version="1.0" encoding="utf-8"?>'
                '<d:propfind xmlns:d="DAV:" xmlns:c="urn:ietf:params:xml:ns:caldav" '
                'xmlns:card="urn:ietf:params:xml:ns:carddav">'
                "<d:prop><d:current-user-principal/><d:resourcetype/></d:prop>"
                "</d:propfind>"
            )
            pf_res = self._dav_request(
                "PROPFIND",
                root_url,
                body=pf_xml,
                content_type="application/xml; charset=utf-8",
                extra_headers={"Depth": "0"},
            )
            if not pf_res.get("simulated"):
                pf_status = pf_res.get("status_code")
                pf_body = (pf_res.get("body") or "").lower()
                if pf_status == 207 or (pf_status == 200 and "multistatus" in pf_body):
                    webdav_supported = True
                    if "caldav" in pf_body or "calendar" in pf_body:
                        caldav_supported = True
                    if "carddav" in pf_body or "addressbook" in pf_body:
                        carddav_supported = True
                elif pf_status in (401, 403):
                    auth_required = True

        well_known_caldav: Optional[Dict[str, Any]] = None
        well_known_carddav: Optional[Dict[str, Any]] = None
        if check_well_known:
            for kind, wk_path in (("caldav", "/.well-known/caldav"), ("carddav", "/.well-known/carddav")):
                wk_url = f"{self.root_url}{wk_path}"
                wk_res = self._dav_request("OPTIONS", wk_url, body=None, content_type=None)
                if wk_res.get("simulated"):
                    continue
                wk_status = wk_res.get("status_code")
                wk_dav = self._parse_csv_header(wk_res.get("headers", {}).get("dav", ""), upper=False)
                wk_exists = wk_status in (200, 204, 207, 401, 403)
                info = {
                    "url": wk_url,
                    "final_url": wk_res.get("final_url", wk_url),
                    "exists": wk_exists,
                    "status_code": wk_status,
                    "dav_capabilities": wk_dav,
                }
                if kind == "caldav":
                    well_known_caldav = info
                    if wk_exists and (not wk_dav or "calendar-access" in wk_dav or "1" in wk_dav):
                        caldav_supported = True
                else:
                    well_known_carddav = info
                    if wk_exists and (not wk_dav or "addressbook" in wk_dav or "1" in wk_dav):
                        carddav_supported = True

        return {
            "url": root_url,
            "reachable": True,
            "auth_required": auth_required,
            "status_code": status,
            "caldav_supported": caldav_supported,
            "carddav_supported": carddav_supported,
            "webdav_supported": webdav_supported,
            "dav_capabilities": dav_tokens,
            "allow": allow_methods,
            "well_known_caldav": well_known_caldav,
            "well_known_carddav": well_known_carddav,
        }

    def detect_dav_capabilities(
        self,
        force_refresh: bool = False,
        check_well_known: bool = True,
    ) -> Dict[str, Any]:
        """
        Probes both <tld>/groupdav/ (GroupDAV) and <tld> (CalDAV/CardDAV) and returns
        a unified capability summary with a recommended protocol.
        """
        if self._capabilities_cache is not None and not force_refresh:
            return self._capabilities_cache

        groupdav_info = self.detect_groupdav(force_refresh=force_refresh)
        root_info = self.detect_caldav_carddav(
            check_well_known=check_well_known and bool(groupdav_info.get("reachable", True))
        )
        reachable = bool(groupdav_info.get("reachable") or root_info.get("reachable"))

        gd_exists = groupdav_info.get("exists")
        cal_ok = bool(root_info.get("caldav_supported"))
        card_ok = bool(root_info.get("carddav_supported"))
        webdav_ok = bool(root_info.get("webdav_supported"))

        if self.explicit_groupdav and gd_exists is True:
            recommended = "groupdav"
        elif cal_ok or card_ok:
            recommended = "caldav_carddav"
        elif gd_exists is True:
            recommended = "groupdav"
        elif webdav_ok:
            recommended = "caldav_carddav"
        else:
            recommended = "citserver_ent0"

        summary = {
            "root_url": self.root_url,
            "groupdav_url": f"{self.groupdav_base_url}/",
            "reachable": reachable,
            "groupdav_exists": gd_exists,
            "caldav_supported": root_info.get("caldav_supported"),
            "carddav_supported": root_info.get("carddav_supported"),
            "recommended_protocol": recommended,
            "groupdav": groupdav_info,
            "caldav_carddav": root_info,
        }
        self._capabilities_cache = summary
        return summary

    def _resolve_use_groupdav(self, protocol: str = "auto") -> bool:
        """Resolves whether a DAV operation should route to <tld>/groupdav/ or <tld>."""
        proto = (protocol or "auto").strip().lower()
        if proto == "groupdav":
            return True
        if proto in ("caldav", "carddav", "dav", "root"):
            return False
        # Auto-detect: prefer root CalDAV/CardDAV when advertised, or GroupDAV if /groupdav/ exists
        if self.explicit_groupdav:
            gd = self.detect_groupdav()
            return gd.get("exists") is not False
        caps = self.detect_dav_capabilities()
        return caps.get("recommended_protocol") == "groupdav"

    # -------------------------------------------------------------
    # 4. CalDAV / CardDAV Featureset (Direct Root URL: <tld>)
    # -------------------------------------------------------------

    def caldav_put(
        self,
        collection: str = "Tasks",
        filename: Optional[str] = None,
        ics_content: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Submits a VTODO or VEVENT .ics resource via CalDAV HTTP PUT (<root_url>/<collection>/<file>.ics)."""
        fname = filename or f"item_{uuid.uuid4().hex[:8]}.ics"
        if not fname.endswith(".ics"):
            fname += ".ics"
        url = self.caldav_url(collection, fname)
        payload = ics_content or self.create_vtodo_ics("Default Santa Task")
        res = self._dav_request("PUT", url, body=payload, content_type="text/calendar; charset=utf-8")
        res["protocol"] = "caldav"
        return res

    def caldav_get(self, collection: str, filename: str) -> Dict[str, Any]:
        """Retrieves an .ics resource via CalDAV HTTP GET (<root_url>/<collection>/<file>)."""
        url = self.caldav_url(collection, filename)
        res = self._dav_request("GET", url, body=None, content_type=None)
        res["protocol"] = "caldav"
        return res

    def caldav_delete(self, collection: str, filename: str) -> Dict[str, Any]:
        """Deletes an .ics resource via CalDAV HTTP DELETE (<root_url>/<collection>/<file>)."""
        url = self.caldav_url(collection, filename)
        res = self._dav_request("DELETE", url, body=None, content_type=None)
        res["protocol"] = "caldav"
        return res

    def caldav_propfind(self, collection: str = "", depth: str = "1") -> Dict[str, Any]:
        """Sends a CalDAV PROPFIND against <root_url>/<collection>/."""
        url = self.caldav_url(collection)
        propfind_xml = (
            '<?xml version="1.0" encoding="utf-8"?>'
            '<d:propfind xmlns:d="DAV:" xmlns:c="urn:ietf:params:xml:ns:caldav">'
            "<d:prop><d:displayname/><d:resourcetype/><d:getcontenttype/><d:getetag/>"
            "<c:supported-calendar-component-set/></d:prop>"
            "</d:propfind>"
        )
        res = self._dav_request(
            "PROPFIND",
            url,
            body=propfind_xml,
            content_type="application/xml; charset=utf-8",
            extra_headers={"Depth": str(depth)},
        )
        res["protocol"] = "caldav"
        return res

    def caldav_report(
        self,
        collection: str = "Calendar",
        component: str = "VEVENT",
        start_utc: Optional[str] = None,
        end_utc: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Sends a CalDAV RFC 4791 REPORT calendar-query against <root_url>/<collection>/."""
        url = self.caldav_url(collection)
        comp = re.sub(r"[^A-Za-z0-9_-]", "", component.upper()) or "VEVENT"
        time_range = ""
        if start_utc or end_utc:
            attrs = []
            if start_utc:
                attrs.append(f'start="{start_utc}"')
            if end_utc:
                attrs.append(f'end="{end_utc}"')
            time_range = f'<c:time-range {" ".join(attrs)}/>'
        report_xml = (
            '<?xml version="1.0" encoding="utf-8"?>'
            '<c:calendar-query xmlns:d="DAV:" xmlns:c="urn:ietf:params:xml:ns:caldav">'
            "<d:prop><d:getetag/><c:calendar-data/></d:prop>"
            "<c:filter>"
            '<c:comp-filter name="VCALENDAR">'
            f'<c:comp-filter name="{comp}">{time_range}</c:comp-filter>'
            "</c:comp-filter>"
            "</c:filter>"
            "</c:calendar-query>"
        )
        res = self._dav_request(
            "REPORT",
            url,
            body=report_xml,
            content_type="application/xml; charset=utf-8",
            extra_headers={"Depth": "1"},
        )
        res["protocol"] = "caldav"
        return res

    def carddav_put(
        self,
        full_name: str,
        collection: str = "Contacts",
        email: str = "",
        phone: str = "",
        org: str = "",
        note: str = "",
        filename: Optional[str] = None,
        vcard_content: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Creates and uploads a vCard (.vcf) contact via CardDAV HTTP PUT (<root_url>/<collection>/<file>.vcf)."""
        vcard = vcard_content or self.create_vcard(full_name=full_name, email=email, phone=phone, org=org, note=note)
        slug = "".join(c if c.isalnum() else "_" for c in full_name.lower()).strip("_") or "contact"
        fname = filename or f"{slug}_{uuid.uuid4().hex[:6]}.vcf"
        if not fname.endswith(".vcf"):
            fname += ".vcf"
        url = self.carddav_url(collection, fname)
        res = self._dav_request("PUT", url, body=vcard, content_type="text/vcard; charset=utf-8")
        res["protocol"] = "carddav"
        res["vcard_preview"] = vcard
        return res

    def carddav_get(self, collection: str, filename: str) -> Dict[str, Any]:
        """Retrieves a vCard (.vcf) resource via CardDAV HTTP GET (<root_url>/<collection>/<file>)."""
        url = self.carddav_url(collection, filename)
        res = self._dav_request("GET", url, body=None, content_type=None)
        res["protocol"] = "carddav"
        return res

    def carddav_delete(self, collection: str, filename: str) -> Dict[str, Any]:
        """Deletes a vCard (.vcf) resource via CardDAV HTTP DELETE (<root_url>/<collection>/<file>)."""
        url = self.carddav_url(collection, filename)
        res = self._dav_request("DELETE", url, body=None, content_type=None)
        res["protocol"] = "carddav"
        return res

    def carddav_propfind(self, collection: str = "Contacts", depth: str = "1") -> Dict[str, Any]:
        """Sends a CardDAV PROPFIND against <root_url>/<collection>/."""
        url = self.carddav_url(collection)
        propfind_xml = (
            '<?xml version="1.0" encoding="utf-8"?>'
            '<d:propfind xmlns:d="DAV:" xmlns:card="urn:ietf:params:xml:ns:carddav">'
            "<d:prop><d:displayname/><d:resourcetype/><d:getcontenttype/><d:getetag/>"
            "<card:addressbook-description/></d:prop>"
            "</d:propfind>"
        )
        res = self._dav_request(
            "PROPFIND",
            url,
            body=propfind_xml,
            content_type="application/xml; charset=utf-8",
            extra_headers={"Depth": str(depth)},
        )
        res["protocol"] = "carddav"
        return res

    def carddav_report(self, collection: str = "Contacts", query: str = "") -> Dict[str, Any]:
        """Sends a CardDAV RFC 6352 REPORT addressbook-query against <root_url>/<collection>/."""
        url = self.carddav_url(collection)
        safe_q = (
            query.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
        )
        if safe_q:
            filter_xml = (
                "<card:filter>"
                '<card:prop-filter name="FN">'
                f'<card:text-match collation="i;unicode-casemap" match-type="contains">{safe_q}</card:text-match>'
                "</card:prop-filter>"
                "</card:filter>"
            )
        else:
            filter_xml = "<card:filter/>"
        report_xml = (
            '<?xml version="1.0" encoding="utf-8"?>'
            '<card:addressbook-query xmlns:d="DAV:" xmlns:card="urn:ietf:params:xml:ns:carddav">'
            "<d:prop><d:getetag/><card:address-data/></d:prop>"
            f"{filter_xml}"
            "</card:addressbook-query>"
        )
        res = self._dav_request(
            "REPORT",
            url,
            body=report_xml,
            content_type="application/xml; charset=utf-8",
            extra_headers={"Depth": "1"},
        )
        res["protocol"] = "carddav"
        return res

    # -------------------------------------------------------------
    # 5. GroupDAV Featureset (<tld>/groupdav/)
    # -------------------------------------------------------------

    def groupdav_propfind(self, folder: str = "", depth: str = "1") -> Dict[str, Any]:
        """Sends a GroupDAV PROPFIND against <root_url>/groupdav/<folder>/."""
        url = self.groupdav_url(folder)
        propfind_xml = (
            '<?xml version="1.0" encoding="utf-8"?>'
            '<d:propfind xmlns:d="DAV:" xmlns:g="http://groupdav.org/ns">'
            "<d:prop><d:displayname/><d:resourcetype/><d:getcontenttype/><d:getetag/>"
            "<g:component-set/></d:prop>"
            "</d:propfind>"
        )
        res = self._dav_request(
            "PROPFIND",
            url,
            body=propfind_xml,
            content_type="application/xml; charset=utf-8",
            extra_headers={"Depth": str(depth)},
        )
        res["protocol"] = "groupdav"
        return res

    def groupdav_put(
        self,
        folder: str = "Tasks",
        filename: Optional[str] = None,
        content: Optional[str] = None,
        content_type: str = "text/calendar; charset=utf-8",
    ) -> Dict[str, Any]:
        """Uploads an .ics or .vcf item via GroupDAV HTTP PUT (<root_url>/groupdav/<folder>/<file>)."""
        ext = ".vcf" if "vcard" in content_type.lower() else ".ics"
        fname = filename or f"item_{uuid.uuid4().hex[:8]}{ext}"
        if not fname.endswith(ext):
            fname += ext
        url = self.groupdav_url(folder, fname)
        payload = content if content is not None else self.create_vtodo_ics("Default Santa Task")
        res = self._dav_request("PUT", url, body=payload, content_type=content_type)
        res["protocol"] = "groupdav"
        return res

    def groupdav_get(self, folder: str, filename: str) -> Dict[str, Any]:
        """Retrieves an item via GroupDAV HTTP GET (<root_url>/groupdav/<folder>/<file>)."""
        url = self.groupdav_url(folder, filename)
        res = self._dav_request("GET", url, body=None, content_type=None)
        res["protocol"] = "groupdav"
        return res

    def groupdav_delete(self, folder: str, filename: str) -> Dict[str, Any]:
        """Deletes an item via GroupDAV HTTP DELETE (<root_url>/groupdav/<folder>/<file>)."""
        url = self.groupdav_url(folder, filename)
        res = self._dav_request("DELETE", url, body=None, content_type=None)
        res["protocol"] = "groupdav"
        return res

    def drop_ics_groupdav(
        self,
        ics_content: str,
        folder: str = "Tasks",
        filename: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Submits an iCalendar (.ics) payload to Citadel GroupDAV (<root_url>/groupdav/<folder>/<file>.ics)."""
        return self.groupdav_put(
            folder=folder,
            filename=filename,
            content=ics_content,
            content_type="text/calendar; charset=utf-8",
        )

    def drop_vcard_groupdav(
        self,
        full_name: str,
        folder: str = "Contacts",
        email: str = "",
        phone: str = "",
        org: str = "",
        note: str = "",
        filename: Optional[str] = None,
        vcard_content: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Creates and uploads a vCard (.vcf) contact to Citadel GroupDAV (<root_url>/groupdav/<folder>/<file>.vcf)."""
        vcard = vcard_content or self.create_vcard(full_name=full_name, email=email, phone=phone, org=org, note=note)
        slug = "".join(c if c.isalnum() else "_" for c in full_name.lower()).strip("_") or "contact"
        fname = filename or f"{slug}_{uuid.uuid4().hex[:6]}.vcf"
        res = self.groupdav_put(
            folder=folder,
            filename=fname,
            content=vcard,
            content_type="text/vcard; charset=utf-8",
        )
        res["vcard_preview"] = vcard
        return res

    def drop_task_via_groupdav_http(
        self,
        folder: str = "Tasks",
        filename: Optional[str] = None,
        ics_content: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Submits an .ics task via GroupDAV HTTP PUT (<root_url>/groupdav/<folder>/<file>.ics)."""
        return self.groupdav_put(
            folder=folder,
            filename=filename,
            content=ics_content,
            content_type="text/calendar; charset=utf-8",
        )

    # -------------------------------------------------------------
    # 6. Protocol-Aware Unified DAV Helpers (caldav | groupdav | auto)
    # -------------------------------------------------------------

    def dav_propfind(
        self,
        collection: str = "",
        depth: str = "1",
        protocol: str = "caldav",
    ) -> Dict[str, Any]:
        """
        Sends a PROPFIND to list collections, calendars, address books, or items.
        protocol: 'caldav'/'carddav' (<root_url>), 'groupdav' (<root_url>/groupdav/), or 'auto'.
        """
        if self._resolve_use_groupdav(protocol):
            return self.groupdav_propfind(folder=collection, depth=depth)

        url = self._dav_url(collection)
        propfind_xml = (
            '<?xml version="1.0" encoding="utf-8"?>'
            '<d:propfind xmlns:d="DAV:" xmlns:c="urn:ietf:params:xml:ns:caldav" '
            'xmlns:card="urn:ietf:params:xml:ns:carddav">'
            "<d:prop><d:displayname/><d:resourcetype/><d:getcontenttype/><d:getetag/></d:prop>"
            "</d:propfind>"
        )
        res = self._dav_request(
            "PROPFIND",
            url,
            body=propfind_xml,
            content_type="application/xml; charset=utf-8",
            extra_headers={"Depth": str(depth)},
        )
        res["protocol"] = "caldav_carddav"
        return res

    def dav_get(self, collection: str, filename: str, protocol: str = "auto") -> Dict[str, Any]:
        """Retrieves an item via CalDAV/CardDAV (<root_url>) or GroupDAV (<root_url>/groupdav/)."""
        if self._resolve_use_groupdav(protocol):
            return self.groupdav_get(folder=collection, filename=filename)
        if filename.lower().endswith(".vcf"):
            return self.carddav_get(collection=collection, filename=filename)
        return self.caldav_get(collection=collection, filename=filename)

    def dav_delete(self, collection: str, filename: str, protocol: str = "auto") -> Dict[str, Any]:
        """Deletes an item via CalDAV/CardDAV (<root_url>) or GroupDAV (<root_url>/groupdav/)."""
        if self._resolve_use_groupdav(protocol):
            return self.groupdav_delete(folder=collection, filename=filename)
        if filename.lower().endswith(".vcf"):
            return self.carddav_delete(collection=collection, filename=filename)
        return self.caldav_delete(collection=collection, filename=filename)

    # -------------------------------------------------------------
    # 7. Native citserver ENT0 & Unified Task/Event Helpers
    # -------------------------------------------------------------

    def drop_task_via_citserver(
        self,
        room: str = "Tasks",
        summary: str = "Firewall Maintenance Task",
        description: str = "",
        parent_task_uid: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Submits an .ics VTODO directly into Citadel using native line-protocol ENT0 stream."""
        ics_payload = self.create_vtodo_ics(
            summary=summary,
            description=description,
            parent_task_uid=parent_task_uid,
        )
        dispatch = self.citserver_raw.post_ent0_stream(
            subject=summary,
            content_type="text/calendar",
            payload_body=ics_payload,
            room=room,
        )
        parsed = self.parse_vtodo_ics(ics_payload)
        return {
            "method": "citserver_ent0_protocol",
            "room": room,
            "task_uid": parsed.get("uid"),
            "parent_task_uid": parsed.get("parent_uid"),
            "dispatch": dispatch,
            "ics_snippet": ics_payload[:250] + "...",
        }

    def drop_event_via_citserver(
        self,
        room: str = "Calendar",
        summary: str = "Santa Checkpoint",
        start_iso: Optional[str] = None,
        duration_hours: int = 1,
        description: str = "",
        location: str = "Santa Workshop / Citadel",
        via_caldav: bool = False,
        protocol: str = "caldav",
    ) -> Dict[str, Any]:
        """Creates an RFC 5545 VEVENT and submits it via native ENT0, CalDAV (<tld>), or GroupDAV (<tld>/groupdav/)."""
        start_dt = self._utc_now()
        if start_iso:
            try:
                start_dt = datetime.datetime.fromisoformat(start_iso.replace("Z", "+00:00"))
            except ValueError:
                pass
        ics_payload = self.create_vevent_ics(
            summary=summary,
            start_time=start_dt,
            duration_hours=int(duration_hours),
            description=description,
            location=location,
        )
        if via_caldav or protocol in ("groupdav", "auto"):
            use_gd = self._resolve_use_groupdav(protocol)
            if use_gd:
                dispatch = self.drop_ics_groupdav(ics_payload, folder=room)
                method = "groupdav_http_put"
            else:
                dispatch = self.caldav_put(collection=room, ics_content=ics_payload)
                method = "caldav_http_put"
        else:
            dispatch = self.citserver_raw.post_ent0_stream(
                subject=summary,
                content_type="text/calendar",
                payload_body=ics_payload,
                room=room,
            )
            method = "citserver_ent0_protocol"
        return {
            "method": method,
            "room": room,
            "summary": summary,
            "start": start_dt.strftime("%Y%m%dT%H%M%SZ"),
            "duration_hours": int(duration_hours),
            "dispatch": dispatch,
            "ics_snippet": ics_payload[:250] + "...",
        }


# Backwards-compatible class alias
CitadelGroupDAV = CitadelDAV
