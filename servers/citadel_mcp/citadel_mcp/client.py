"""
Citadel Groupware Client & Stateful Protocol Bridge.
Specification: https://citadel.org/protocol.html (references/citadel_protocol_ref.md)

Communicates via TCP (default port 504) or UNIX domain socket with citserver.
Supports:
  - Stateful single-socket sessions (USER/PASS -> GOTO -> MSGS/MSG0/MSG4/SLRP/ENT0)
  - Proper multi-line stream reading (1xx ... 000 sentinel)
  - Full core verbs: NOOP, USER, PASS, ROOM, GOTO, LRMS, LKRN, VIEW, MSGP, MSGS,
    MSG0, MSG4, ENT0, SLRP, RWHO, TERM, QUIT, plus arbitrary raw protocol commands
  - High-fidelity dry-run simulation fallback when citserver is offline
"""

import socket
from typing import Any, Dict, List, Optional
from . import config


class CitadelClient:
    def __init__(
        self,
        host: Optional[str] = None,
        port: Optional[int] = None,
        socket_path: Optional[str] = None,
        username: Optional[str] = None,
        password: Optional[str] = None,
    ):
        self.host = host or config.CITADEL_HOST
        self.port = int(port or config.CITADEL_PORT)
        self.socket_path = socket_path or config.CITADEL_SOCKET
        self.username = username if username is not None else getattr(config, "CITADEL_USER", "")
        self.password = password if password is not None else getattr(config, "CITADEL_PASS", "")
        self.current_room = "Lobby"
        self.authenticated_user: Optional[str] = None
        self._sock: Optional[socket.socket] = None
        self._banner: str = ""

    def __enter__(self) -> "CitadelClient":
        self.connect()
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()

    def _open_socket(self) -> socket.socket:
        """Establishes a raw connection to citserver via UNIX socket or TCP."""
        if hasattr(socket, "AF_UNIX") and self.socket_path and self.socket_path.startswith("/"):
            try:
                s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
                s.settimeout(4.0)
                s.connect(self.socket_path)
                return s
            except Exception:
                pass

        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(3.0)
        try:
            s.connect((self.host, self.port))
            return s
        except Exception:
            s.close()
            raise

    @staticmethod
    def _recv_line(sock: socket.socket) -> str:
        buf = bytearray()
        while True:
            ch = sock.recv(1)
            if not ch:
                break
            buf.extend(ch)
            if ch == b"\n":
                break
        return buf.decode("utf-8", errors="replace").rstrip("\r\n")

    def _read_protocol_response(self, sock: socket.socket) -> Dict[str, Any]:
        """Reads a single-line or 1xx...000 multi-line Citadel protocol response."""
        first_line = self._recv_line(sock)
        lines = [first_line] if first_line else []
        code = int(first_line[:3]) if len(first_line) >= 3 and first_line[:3].isdigit() else 0

        # 1xx responses stream lines until sentinel "000"
        if 100 <= code < 200:
            while True:
                line = self._recv_line(sock)
                if not line:
                    break
                lines.append(line)
                if line.strip() == "000":
                    break

        return {
            "success": (100 <= code < 400),
            "code": code,
            "simulated": False,
            "server_banner": self._banner,
            "response_raw": "\n".join(lines),
            "lines": lines,
        }

    def connect(self) -> bool:
        """Opens a persistent session socket and reads the server banner."""
        if self._sock is not None:
            return True
        try:
            s = self._open_socket()
            self._banner = self._recv_line(s)
            self._sock = s
            return True
        except (ConnectionRefusedError, socket.timeout, OSError):
            self._sock = None
            return False

    def close(self) -> None:
        if self._sock is not None:
            try:
                self._sock.sendall(b"QUIT\n")
            except Exception:
                pass
            try:
                self._sock.close()
            except Exception:
                pass
            self._sock = None

    def _exec_on_socket(self, sock: socket.socket, command: str) -> Dict[str, Any]:
        sock.sendall(f"{command.strip()}\n".encode("utf-8"))
        return self._read_protocol_response(sock)

    def _exec_ent0_on_socket(self, sock: socket.socket, header_cmd: str, payload_body: str) -> Dict[str, Any]:
        """Sends ENT0 header, awaits 4xx/SEND_LISTING (400) or streams payload terminated with 000."""
        sock.sendall(f"{header_cmd}\n".encode("utf-8"))
        prompt = self._read_protocol_response(sock)
        # Citadel returns 400 (SEND_LISTING) when ready to receive the 000-terminated body
        if prompt["code"] in (400, 300, 200):
            body = payload_body.replace("\r\n", "\n").strip()
            sock.sendall(f"{body}\n000\n".encode("utf-8"))
            if prompt["code"] == 400:
                return self._read_protocol_response(sock)
        return prompt

    def _simulate_response(self, command: str) -> Dict[str, Any]:
        """Simulates authentic Citadel Protocol responses when citserver is offline."""
        parts = command.strip().split(maxsplit=1)
        verb = parts[0].upper() if parts else ""
        arg = parts[1] if len(parts) > 1 else ""

        if verb == "NOOP":
            code = 200
            lines = ["200 Citadel protocol server ready (Simulated)"]
        elif verb == "USER":
            self.authenticated_user = arg
            code = 300
            lines = [f"300 Send password for user {arg}"]
        elif verb == "PASS":
            code = 200
            lines = [f"200 OK: Logged in as {self.authenticated_user or 'admin'}"]
        elif verb == "GOTO":
            self.current_room = arg or "Lobby"
            code = 200
            lines = [f"200 {self.current_room}|0|2|0|0|0|0|0|0|0|0|0|0|0"]
        elif verb == "ROOM":
            code = 200
            lines = [f"200 Room: {self.current_room}|0|2|0|0"]
        elif verb == "VIEW":
            code = 200
            lines = [f"200 View for {self.current_room} set to {arg or '0'}"]
        elif verb == "LRMS":
            code = 100
            lines = [
                "100 Rooms follow",
                "Lobby|0|0|0",
                "Tasks|4|1|0",
                "Calendar|3|1|0",
                "Firewall_Alerts|1|0|0",
                "Mail|2|1|0",
                "000",
            ]
        elif verb == "LKRN":
            code = 100
            lines = [
                "100 Known rooms with new messages follow",
                "Tasks|4|1|0",
                "Firewall_Alerts|1|0|0",
                "000",
            ]
        elif verb == "MSGS":
            code = 100
            lines = [
                "100 Message numbers follow",
                "101",
                "102",
                "000",
            ]
        elif verb in ("MSG0", "MSG4"):
            msg_id = arg.split("|")[0].strip() if arg else "101"
            code = 100
            lines = [
                f"100 Message {msg_id} follows ({verb})",
                f"nhdr=Message {msg_id}",
                f"room={self.current_room}",
                "from=admin",
                "subj=Simulated Citadel Message",
                "text",
                f"Simulated body for message {msg_id} in room {self.current_room}.",
                "000",
            ]
        elif verb == "SLRP":
            code = 200
            lines = [f"200 Last-read pointer in {self.current_room} set to {arg or 'highest'}"]
        elif verb == "RWHO":
            code = 100
            lines = [
                "100 Connected users follow",
                "1|admin|Lobby|127.0.0.1",
                "000",
            ]
        elif verb == "TERM":
            code = 200
            lines = [f"200 Terminated session {arg}"]
        elif verb == "MSGP":
            code = 200
            lines = [f"200 Client preferred MIME set to: {arg}"]
        elif verb.startswith("ENT0"):
            code = 200
            lines = [f"200 Message saved in {self.current_room} (Assigned UID santa-ent0-9901)"]
        elif verb == "QUIT":
            code = 200
            lines = ["200 Goodbye"]
        else:
            code = 200
            lines = [f"200 Simulated response for: {command.strip()}"]

        return {
            "success": (100 <= code < 400),
            "code": code,
            "simulated": True,
            "server_banner": "Citadel Protocol Server (Dry-run Simulation)",
            "response_raw": "\n".join(lines),
            "lines": lines,
        }

    def send_command(self, command: str) -> Dict[str, Any]:
        """Sends a command over the active session socket (or a short-lived one) with simulation fallback."""
        if self._sock is not None:
            try:
                return self._exec_on_socket(self._sock, command)
            except (ConnectionRefusedError, socket.timeout, OSError):
                self.close()
                return self._simulate_response(command)

        try:
            with self._open_socket() as s:
                self._banner = self._recv_line(s)
                res = self._exec_on_socket(s, command)
                try:
                    s.sendall(b"QUIT\n")
                except Exception:
                    pass
                return res
        except (ConnectionRefusedError, socket.timeout, OSError):
            return self._simulate_response(command)
        except Exception as e:
            return {"success": False, "code": 0, "error": str(e)}

    def _run_stateful(
        self,
        commands: List[str],
        room: Optional[str] = None,
        username: Optional[str] = None,
        password: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Executes auth + optional GOTO + commands on a single TCP/Unix socket session."""
        user = username if username is not None else self.username
        pw = password if password is not None else self.password

        preamble: List[str] = []
        if user:
            preamble.append(f"USER {user}")
            if pw:
                preamble.append(f"PASS {pw}")
        if room:
            preamble.append(f"GOTO {room}")

        all_cmds = preamble + commands

        if self._sock is not None:
            last: Dict[str, Any] = {}
            for cmd in all_cmds:
                last = self.send_command(cmd)
            return last

        try:
            with self._open_socket() as s:
                self._banner = self._recv_line(s)
                last = {}
                for cmd in all_cmds:
                    last = self._exec_on_socket(s, cmd)
                    if cmd.upper().startswith("GOTO ") and last.get("success"):
                        self.current_room = cmd.split(maxsplit=1)[1].strip()
                try:
                    s.sendall(b"QUIT\n")
                except Exception:
                    pass
                return last
        except (ConnectionRefusedError, socket.timeout, OSError):
            last = {}
            for cmd in all_cmds:
                last = self._simulate_response(cmd)
            return last
        except Exception as e:
            return {"success": False, "code": 0, "error": str(e)}

    # -------------------------------------------------------------
    # High-Level Protocol Verbs (citadel.org/protocol.html)
    # -------------------------------------------------------------

    def ping(self) -> Dict[str, Any]:
        """Sends NOOP to test Citadel connection (Expects 200)."""
        return self.send_command("NOOP")

    def authenticate(self, username: str, password: str = "") -> Dict[str, Any]:
        """Performs two-step Citadel USER/PASS handshake on a single session."""
        cmds = [f"USER {username}"]
        if password:
            cmds.append(f"PASS {password}")
        res = self._run_stateful(cmds, username="", password="")
        if res.get("success"):
            self.username = username
            self.password = password
            self.authenticated_user = username
        return res

    def goto_room(self, room_name: str) -> Dict[str, Any]:
        """Switches active room context via GOTO."""
        res = self._run_stateful([f"GOTO {room_name}"])
        if res.get("success"):
            self.current_room = room_name
        return res

    def room_info(self, room: Optional[str] = None) -> Dict[str, Any]:
        """Returns metadata and settings of the current (or target) room via ROOM."""
        return self._run_stateful(["ROOM"], room=room)

    def set_room_view(self, view_type: str, room: Optional[str] = None) -> Dict[str, Any]:
        """Sets the room layout view via VIEW (e.g. BBS, Calendar, Tasks)."""
        return self._run_stateful([f"VIEW {view_type}"], room=room)

    def list_rooms(self) -> Dict[str, Any]:
        """Lists all accessible rooms using LRMS (List Rooms Stream)."""
        res = self._run_stateful(["LRMS"])
        res["parsed_items"] = self.parse_listing_stream(res.get("lines", []))
        return res

    def list_unread_rooms(self) -> Dict[str, Any]:
        """Lists known rooms containing unread/new messages via LKRN."""
        res = self._run_stateful(["LKRN"])
        res["parsed_items"] = self.parse_listing_stream(res.get("lines", []))
        return res

    def list_messages(self, mode: str = "ALL", arg: str = "", room: Optional[str] = None) -> Dict[str, Any]:
        """Lists or searches message IDs in a room via MSGS."""
        cmd = f"MSGS {mode}|{arg}".strip("| ")
        res = self._run_stateful([cmd], room=room)
        res["parsed_items"] = self.parse_listing_stream(res.get("lines", []))
        return res

    def read_message(
        self,
        message_id: int,
        room: Optional[str] = None,
        preferred_mime: Optional[str] = None,
        rfc822: bool = False,
    ) -> Dict[str, Any]:
        """Reads a message using MSG0 (native) or MSG4 (RFC822/preferred MIME) in one session."""
        cmds: List[str] = []
        if preferred_mime:
            cmds.append(f"MSGP {preferred_mime}")
        verb = "MSG4" if rfc822 else "MSG0"
        cmds.append(f"{verb} {int(message_id)}")
        return self._run_stateful(cmds, room=room)

    def set_last_read(self, message_id: int, room: Optional[str] = None) -> Dict[str, Any]:
        """Sets Last-message-Read Pointer in a room via SLRP."""
        return self._run_stateful([f"SLRP {int(message_id)}"], room=room)

    def who_is_online(self) -> Dict[str, Any]:
        """Lists connected sessions via RWHO."""
        res = self._run_stateful(["RWHO"])
        res["parsed_items"] = self.parse_listing_stream(res.get("lines", []))
        return res

    def terminate_session(self, session_id: int) -> Dict[str, Any]:
        """Admin-only: terminates another connected user session via TERM."""
        return self._run_stateful([f"TERM {int(session_id)}"])

    @staticmethod
    def parse_listing_stream(lines: List[str]) -> List[List[str]]:
        """Parses a Citadel 100/LISTING_FOLLOWS ... 000 multi-line stream into pipe-split rows."""
        items: List[List[str]] = []
        for idx, line in enumerate(lines):
            stripped = line.strip()
            if idx == 0 and (stripped.startswith("100") or "LISTING_FOLLOWS" in stripped):
                continue
            if stripped == "000":
                break
            if stripped:
                items.append(stripped.split("|"))
        return items

    def set_preferred_mime(self, mime_types: str = "text/calendar|text/plain") -> Dict[str, Any]:
        """Sets client preferred MIME formats via MSGP."""
        return self._run_stateful([f"MSGP {mime_types}"])

    def post_ent0_stream(
        self,
        subject: str,
        content_type: str,
        payload_body: str,
        recipient: str = "",
        mode: int = 1,
        room: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Posts a message or .ics payload into Citadel via ENT0 over a single live session:
          [USER/PASS] -> [GOTO <room>] -> ENT0 <mode>|<recipient>|<subject>|<content_type> -> body -> 000
        """
        header_cmd = f"ENT0 {mode}|{recipient}|{subject}|{content_type}"
        try:
            with self._open_socket() as s:
                self._banner = self._recv_line(s)
                if self.username:
                    u = self._exec_on_socket(s, f"USER {self.username}")
                    if u.get("code") == 300 and self.password:
                        self._exec_on_socket(s, f"PASS {self.password}")
                if room:
                    g = self._exec_on_socket(s, f"GOTO {room}")
                    if g.get("success"):
                        self.current_room = room
                res = self._exec_ent0_on_socket(s, header_cmd, payload_body)
                try:
                    s.sendall(b"QUIT\n")
                except Exception:
                    pass
                res["stream_sent"] = True
                res["payload_size"] = len(payload_body)
                res["sentinel"] = "000"
                return res
        except (ConnectionRefusedError, socket.timeout, OSError):
            if room:
                self.current_room = room
            sim = self._simulate_response(header_cmd)
            sim["stream_sent"] = True
            sim["payload_size"] = len(payload_body)
            sim["sentinel"] = "000"
            return sim

    def post_message(
        self,
        room: str,
        subject: str,
        body: str,
        recipient: str = "",
        content_type: str = "text/plain",
    ) -> Dict[str, Any]:
        """Posts a general text/HTML/MIME message into any Citadel room (or Mail) via ENT0."""
        return self.post_ent0_stream(
            subject=subject,
            content_type=content_type,
            payload_body=body,
            recipient=recipient,
            room=room,
        )

    def raw_query(self, cmd_string: str, room: Optional[str] = None) -> Dict[str, Any]:
        """Executes any arbitrary Citadel protocol command line (optionally after GOTO <room>)."""
        res = self._run_stateful([cmd_string], room=room)
        if 100 <= int(res.get("code", 0)) < 200:
            res["parsed_items"] = self.parse_listing_stream(res.get("lines", []))
        return res
