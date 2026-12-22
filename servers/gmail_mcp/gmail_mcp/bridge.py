"""
Gmail & Google Workspace Bridge MCP (The 5th MCP).
Mirrors Citadel Groupware features (Email, Calendar reminders, and Linked Tasks):
  - Send / Draft emails (with dry-run safety simulation and Santa paper trail)
  - Read & Search Inbox (IMAP / Gmail API compatible query parsing)
  - Calendar Events (mirrors Citadel VEVENT)
  - Linked Tasks (mirrors Citadel VTODO with parent/child hierarchies)
"""
import os
import smtplib
import imaplib
import email
from email.header import decode_header
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import shlex
import sqlite3
import datetime
import uuid
from typing import Dict, Any, List, Optional


class _LocalAuditLog:
    """Self-contained SQLite paper-trail logger (used when no external audit DB is supplied)."""

    def __init__(self, db_path: Optional[str] = None):
        default_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gmail_audit.db")
        self.db_path = db_path or os.getenv("GMAIL_AUDIT_DB", default_path)
        self._init_table()

    def _init_table(self) -> None:
        conn = sqlite3.connect(self.db_path)
        try:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS gmail_audit_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_type TEXT NOT NULL,
                    ip_or_host TEXT NOT NULL,
                    reason TEXT NOT NULL,
                    details TEXT NULL,
                    logged_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            conn.commit()
        finally:
            conn.close()

    def log_event(self, event_type: str, ip_or_host: str, reason: str, details: str = "") -> None:
        conn = sqlite3.connect(self.db_path)
        try:
            now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            conn.execute(
                "INSERT INTO gmail_audit_log (event_type, ip_or_host, reason, details, logged_at) VALUES (?, ?, ?, ?, ?)",
                (event_type, ip_or_host, reason, details, now),
            )
            conn.commit()
        finally:
            conn.close()


def _resolve_dry_run() -> bool:
    raw = os.getenv("GMAIL_DRY_RUN", os.getenv("HINGED_DRY_RUN", "True"))
    return raw.lower() in ("true", "1", "yes")


class GmailBridge:
    def __init__(self, db: Any = None, dry_run: Optional[bool] = None):
        self.db = db if db is not None else _LocalAuditLog()
        self.dry_run = _resolve_dry_run() if dry_run is None else bool(dry_run)
        self.user_email = os.getenv("GMAIL_USER", "santa@northpole.local")
        self.app_password = os.getenv("GMAIL_APP_PASSWORD", "")
        self.imap_host = os.getenv("GMAIL_IMAP_HOST", "imap.gmail.com")
        self.smtp_host = os.getenv("GMAIL_SMTP_HOST", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("GMAIL_SMTP_PORT", "587"))

    # -------------------------------------------------------------
    # Helpers: Header Decoding & Gmail-to-IMAP Query Translation
    # -------------------------------------------------------------
    @staticmethod
    def decode_mime_header(raw_value: Optional[str]) -> str:
        """Decodes RFC 2047 encoded email headers (e.g. =?UTF-8?B?...?=)."""
        if not raw_value:
            return ""
        parts = []
        for chunk, charset in decode_header(raw_value):
            if isinstance(chunk, bytes):
                parts.append(chunk.decode(charset or "utf-8", errors="replace"))
            else:
                parts.append(chunk)
        return "".join(parts)

    @staticmethod
    def build_imap_search_query(query: str) -> str:
        """Translates Gmail-style tokens (from:, to:, subject:, unread) into IMAP SEARCH syntax."""
        q = (query or "ALL").strip()
        if not q or q.upper() == "ALL":
            return "ALL"
        imap_terms: List[str] = []
        for token in shlex.split(q):
            low = token.lower()
            if low == "unread":
                imap_terms.append("UNSEEN")
            elif low == "read":
                imap_terms.append("SEEN")
            elif low.startswith("from:"):
                imap_terms.append(f'FROM "{token[5:]}"')
            elif low.startswith("to:"):
                imap_terms.append(f'TO "{token[3:]}"')
            elif low.startswith("subject:"):
                imap_terms.append(f'SUBJECT "{token[8:]}"')
            else:
                imap_terms.append(f'TEXT "{token}"')
        return " ".join(imap_terms) if imap_terms else "ALL"

    # -------------------------------------------------------------
    # 1. Email Operations (Send / Reply / Draft / Simulate)
    # -------------------------------------------------------------
    def send_email(
        self,
        to_addr: str,
        subject: str,
        body: str,
        is_html: bool = False,
        in_reply_to: Optional[str] = None,
        references: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Sends an email or records it to the paper trail in DRY_RUN mode.
        Supports threading via in_reply_to and references headers.
        """
        msg_id = f"gmail-sim-{uuid.uuid4()}"

        if self.dry_run or not self.app_password:
            self.db.log_event(
                event_type="gmail_simulated_send",
                ip_or_host=to_addr,
                reason=f"Subject: {subject}",
                details=f"Body snippet: {body[:150]}... | Reply-To: {in_reply_to or 'None'} | Mode: DRY_RUN"
            )
            return {
                "success": True,
                "mode": "DRY_RUN_SIMULATED",
                "message_id": msg_id,
                "to": to_addr,
                "subject": subject,
                "in_reply_to": in_reply_to,
                "note": "Email logged to Santa paper trail (no real email sent during testing phase)."
            }

        try:
            msg = MIMEMultipart("alternative")
            msg["From"] = self.user_email
            msg["To"] = to_addr
            msg["Subject"] = subject
            msg["Message-ID"] = f"<{msg_id}@{self.smtp_host}>"
            if in_reply_to:
                msg["In-Reply-To"] = in_reply_to
                msg["References"] = references or in_reply_to
            part = MIMEText(body, "html" if is_html else "plain", "utf-8")
            msg.attach(part)

            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                server.login(self.user_email, self.app_password)
                server.sendmail(self.user_email, to_addr, msg.as_string())

            self.db.log_event(
                event_type="gmail_live_send",
                ip_or_host=to_addr,
                reason=f"Subject: {subject}",
                details=f"Sent via SMTP {self.smtp_host}"
            )
            return {"success": True, "mode": "LIVE_SENT", "message_id": msg_id, "to": to_addr, "subject": subject}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def draft_email(self, to_addr: str, subject: str, body: str, is_html: bool = False) -> Dict[str, Any]:
        """Creates a draft in [Gmail]/Drafts (or logs a simulated draft in DRY_RUN)."""
        draft_id = f"gmail-draft-{uuid.uuid4()}"
        if self.dry_run or not self.app_password:
            self.db.log_event(
                event_type="gmail_draft_created",
                ip_or_host=to_addr,
                reason=f"Draft: {subject}",
                details=f"Body snippet: {body[:150]}... | Mode: DRY_RUN",
            )
            return {"success": True, "mode": "DRY_RUN_DRAFT", "draft_id": draft_id, "to": to_addr, "subject": subject}

        try:
            msg = MIMEText(body, "html" if is_html else "plain", "utf-8")
            msg["From"] = self.user_email
            msg["To"] = to_addr
            msg["Subject"] = subject
            with imaplib.IMAP4_SSL(self.imap_host) as imap:
                imap.login(self.user_email, self.app_password)
                imap.append("[Gmail]/Drafts", "", imaplib.Time2Internaldate(datetime.datetime.now().timestamp()), msg.as_bytes())
            return {"success": True, "mode": "LIVE_DRAFT", "draft_id": draft_id, "to": to_addr, "subject": subject}
        except Exception as e:
            return {"success": False, "error": str(e)}

    # -------------------------------------------------------------
    # 2. Reading & Searching Emails
    # -------------------------------------------------------------
    def search_inbox(self, query: str = "ALL", max_results: int = 5) -> Dict[str, Any]:
        """
        Searches inbox messages. In dry-run/offline, returns mock data or recent alerts.
        """
        if self.dry_run or not self.app_password:
            return {
                "success": True,
                "mode": "DRY_RUN",
                "count": 2,
                "messages": [
                    {
                        "id": "mock-001",
                        "from": "security@alert.local",
                        "subject": "[ALERT] Detected port scan on 203.0.113.45",
                        "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "snippet": "Hinged Firewall flagged 12 repeat 404 attempts from host mailserver-01."
                    },
                    {
                        "id": "mock-002",
                        "from": "citadel@groupware.local",
                        "subject": "[CALENDAR] Upcoming Citadel Task: Rotate SSH Keys",
                        "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "snippet": "Linked task santa-task-child-002 due tomorrow."
                    }
                ]
            }

        try:
            imap_query = self.build_imap_search_query(query)
            with imaplib.IMAP4_SSL(self.imap_host) as imap:
                imap.login(self.user_email, self.app_password)
                imap.select("INBOX")
                _, data = imap.search(None, imap_query)
                ids = data[0].split()
                latest_ids = ids[-max_results:] if ids else []

                results = []
                for mid in reversed(latest_ids):
                    _, msg_data = imap.fetch(mid, "(RFC822.HEADER)")
                    msg = email.message_from_bytes(msg_data[0][1])
                    results.append({
                        "id": mid.decode(),
                        "from": self.decode_mime_header(msg.get("From")),
                        "subject": self.decode_mime_header(msg.get("Subject")),
                        "date": msg.get("Date"),
                        "message_id": msg.get("Message-ID"),
                    })
                return {"success": True, "mode": "LIVE", "imap_query": imap_query, "count": len(results), "messages": results}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def read_message(self, message_id: str) -> Dict[str, Any]:
        """Reads a full email body and attachment list by IMAP UID/sequence ID (or mock in DRY_RUN)."""
        if self.dry_run or not self.app_password:
            return {
                "success": True,
                "mode": "DRY_RUN",
                "id": message_id,
                "from": "security@alert.local",
                "subject": "[ALERT] Detected port scan on 203.0.113.45",
                "body": "Hinged Firewall flagged 12 repeat 404 attempts from host mailserver-01.",
                "attachments": [],
            }

        try:
            with imaplib.IMAP4_SSL(self.imap_host) as imap:
                imap.login(self.user_email, self.app_password)
                imap.select("INBOX")
                _, msg_data = imap.fetch(message_id.encode(), "(RFC822)")
                msg = email.message_from_bytes(msg_data[0][1])
                body_parts: List[str] = []
                attachments: List[str] = []
                for part in msg.walk() if msg.is_multipart() else [msg]:
                    disp = str(part.get("Content-Disposition") or "")
                    if "attachment" in disp.lower():
                        attachments.append(part.get_filename() or "unnamed")
                    elif part.get_content_type() == "text/plain":
                        payload = part.get_payload(decode=True) or b""
                        body_parts.append(payload.decode(part.get_content_charset() or "utf-8", errors="replace"))
                return {
                    "success": True,
                    "mode": "LIVE",
                    "id": message_id,
                    "from": self.decode_mime_header(msg.get("From")),
                    "subject": self.decode_mime_header(msg.get("Subject")),
                    "message_id": msg.get("Message-ID"),
                    "body": "\n".join(body_parts),
                    "attachments": attachments,
                }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def list_mailboxes(self) -> Dict[str, Any]:
        """Lists Gmail IMAP folders/labels (or standard defaults in DRY_RUN)."""
        if self.dry_run or not self.app_password:
            return {
                "success": True,
                "mode": "DRY_RUN",
                "mailboxes": ["INBOX", "[Gmail]/Sent Mail", "[Gmail]/Drafts", "[Gmail]/Trash"],
            }
        try:
            with imaplib.IMAP4_SSL(self.imap_host) as imap:
                imap.login(self.user_email, self.app_password)
                _, boxes = imap.list()
                names = [b.decode("utf-8", errors="replace").split(' "/" ')[-1].strip('"') for b in (boxes or [])]
                return {"success": True, "mode": "LIVE", "mailboxes": names}
        except Exception as e:
            return {"success": False, "error": str(e)}

    # -------------------------------------------------------------
    # 3. Google Calendar & Google Tasks Mirror (Citadel Parallel)
    # -------------------------------------------------------------
    def create_calendar_event(
        self,
        summary: str,
        start_time: Optional[datetime.datetime] = None,
        duration_hours: int = 1,
        description: str = ""
    ) -> Dict[str, Any]:
        """Mirrors Citadel create_vevent_ics for Google Calendar."""
        start = start_time or (datetime.datetime.now() + datetime.timedelta(hours=1))
        end = start + datetime.timedelta(hours=duration_hours)
        event_id = f"gcal-{uuid.uuid4()}"

        event_payload = {
            "id": event_id,
            "summary": summary,
            "description": description,
            "start": start.isoformat(),
            "end": end.isoformat(),
            "status": "confirmed"
        }

        self.db.log_event(
            event_type="gmail_calendar_event_created",
            ip_or_host="Google Calendar",
            reason=f"Event: {summary}",
            details=f"Start: {event_payload['start']} | End: {event_payload['end']}"
        )
        return {"success": True, "event": event_payload}

    def create_linked_task(
        self,
        title: str,
        notes: str = "",
        due_date: Optional[datetime.datetime] = None,
        parent_task_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Mirrors Citadel create_vtodo_ics with parent task linking for Google Tasks."""
        task_id = f"gtask-{uuid.uuid4()}"
        due_str = due_date.isoformat() if due_date else datetime.datetime.now().isoformat()

        task_payload = {
            "id": task_id,
            "title": title,
            "notes": notes,
            "due": due_str,
            "parent_id": parent_task_id,  # Linked hierarchy!
            "status": "needsAction"
        }

        self.db.log_event(
            event_type="gmail_task_created",
            ip_or_host="Google Tasks",
            reason=f"Task: {title}",
            details=f"Linked to Parent: {parent_task_id or 'None'}"
        )
        return {"success": True, "task": task_payload}
