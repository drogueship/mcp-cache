"""
Database connector and abstraction layer for Hinged Firewall.
Supports MySQL with graceful local SQLite fallback so it works out of the box.
"""
import sqlite3
import datetime
from typing import List, Dict, Any, Optional
from . import config

try:
    import pymysql
    import pymysql.cursors
    PYMYSQL_AVAILABLE = True
except ImportError:
    PYMYSQL_AVAILABLE = False


class HingedDB:
    def __init__(self, db_path: Optional[str] = None, use_mysql: Optional[bool] = None):
        self.db_path = db_path or config.SQLITE_DB_PATH
        self.use_mysql = (config.USE_MYSQL if use_mysql is None else bool(use_mysql)) and PYMYSQL_AVAILABLE
        self._init_tables()

    def _get_connection(self):
        if self.use_mysql:
            return pymysql.connect(
                host=config.MYSQL_HOST,
                port=config.MYSQL_PORT,
                user=config.MYSQL_USER,
                password=config.MYSQL_PASSWORD,
                database=config.MYSQL_DB,
                cursorclass=pymysql.cursors.DictCursor,
                autocommit=True
            )
        else:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            return conn

    def _init_tables(self):
        """Initializes tables in SQLite or verifies in MySQL."""
        if not self.use_mysql:
            conn = self._get_connection()
            cur = conn.cursor()
            cur.execute("""
            CREATE TABLE IF NOT EXISTS hinged_list (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ip_or_host TEXT NOT NULL,
                list_type TEXT NOT NULL CHECK(list_type IN ('deny', 'allow')),
                reason TEXT NOT NULL,
                status TEXT DEFAULT 'pending' CHECK(status IN ('pending', 'approved', 'rejected')),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                approved_at TIMESTAMP NULL,
                approved_by TEXT NULL,
                notes TEXT NULL
            )
            """)
            cur.execute("""
            CREATE TABLE IF NOT EXISTS security_audit_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_type TEXT NOT NULL,
                ip_or_host TEXT NOT NULL,
                reason TEXT NOT NULL,
                details TEXT NULL,
                logged_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """)
            cur.execute("""
            CREATE TABLE IF NOT EXISTS nft_ruleset_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                table_name TEXT NOT NULL DEFAULT 'hinged_filter',
                chain_name TEXT NOT NULL DEFAULT 'hinged_jail',
                rule_syntax TEXT NOT NULL,
                action TEXT DEFAULT 'simulate_add',
                logged_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """)
            conn.commit()
            conn.close()

    def log_event(self, event_type: str, ip_or_host: str, reason: str, details: str = ""):
        """Paper trail logging for all security events."""
        conn = self._get_connection()
        cur = conn.cursor()
        query = """
        INSERT INTO security_audit_log (event_type, ip_or_host, reason, details, logged_at)
        VALUES (%s, %s, %s, %s, %s)
        """ if self.use_mysql else """
        INSERT INTO security_audit_log (event_type, ip_or_host, reason, details, logged_at)
        VALUES (?, ?, ?, ?, ?)
        """
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cur.execute(query, (event_type, ip_or_host, reason, details, now))
        if not self.use_mysql:
            conn.commit()
        conn.close()

    def add_entry(self, ip_or_host: str, list_type: str, reason: str, status: str = "pending", notes: str = "") -> int:
        """Adds a candidate to the Allow or Deny list."""
        conn = self._get_connection()
        cur = conn.cursor()
        query = """
        INSERT INTO hinged_list (ip_or_host, list_type, reason, status, notes)
        VALUES (%s, %s, %s, %s, %s)
        """ if self.use_mysql else """
        INSERT INTO hinged_list (ip_or_host, list_type, reason, status, notes)
        VALUES (?, ?, ?, ?, ?)
        """
        cur.execute(query, (ip_or_host, list_type.lower(), reason, status, notes))
        last_id = cur.lastrowid
        if not self.use_mysql:
            conn.commit()
        conn.close()

        # Create paper trail audit entry
        self.log_event(
            event_type=f"propose_{list_type}",
            ip_or_host=ip_or_host,
            reason=reason,
            details=f"Entry #{last_id} marked as {status}"
        )
        return last_id

    def get_entries(self, list_type: Optional[str] = None, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """Retrieves entries with optional filters."""
        conn = self._get_connection()
        cur = conn.cursor()
        sql = "SELECT * FROM hinged_list WHERE 1=1"
        params = []

        if list_type:
            sql += " AND list_type = %s" if self.use_mysql else " AND list_type = ?"
            params.append(list_type)
        if status:
            sql += " AND status = %s" if self.use_mysql else " AND status = ?"
            params.append(status)

        sql += " ORDER BY id DESC"
        cur.execute(sql, tuple(params))
        rows = cur.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def authorize_entry(self, entry_id: int, status: str = "approved", approved_by: str = "admin") -> bool:
        """Manual authorization of a pending allow/deny entry."""
        conn = self._get_connection()
        cur = conn.cursor()
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        query = """
        UPDATE hinged_list
        SET status = %s, approved_at = %s, approved_by = %s
        WHERE id = %s
        """ if self.use_mysql else """
        UPDATE hinged_list
        SET status = ?, approved_at = ?, approved_by = ?
        WHERE id = ?
        """
        cur.execute(query, (status, now, approved_by, entry_id))
        affected = cur.rowcount
        if not self.use_mysql:
            conn.commit()
        conn.close()

        if affected > 0:
            self.log_event(
                event_type=f"authorize_{status}",
                ip_or_host=f"Entry #{entry_id}",
                reason=f"Manual decision by {approved_by}",
                details=f"Status set to {status}"
            )
        return affected > 0

    def log_nft_rule(self, table_name: str, chain_name: str, rule_syntax: str, action: str = "simulate_add"):
        """Logs simulated nftables rules for paper-trail documentation."""
        conn = self._get_connection()
        cur = conn.cursor()
        query = """
        INSERT INTO nft_ruleset_log (table_name, chain_name, rule_syntax, action)
        VALUES (%s, %s, %s, %s)
        """ if self.use_mysql else """
        INSERT INTO nft_ruleset_log (table_name, chain_name, rule_syntax, action)
        VALUES (?, ?, ?, ?)
        """
        cur.execute(query, (table_name, chain_name, rule_syntax, action))
        if not self.use_mysql:
            conn.commit()
        conn.close()

    def get_audit_trail(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Fetch the recent audit paper trail."""
        conn = self._get_connection()
        cur = conn.cursor()
        sql = f"SELECT * FROM security_audit_log ORDER BY id DESC LIMIT {int(limit)}"
        cur.execute(sql)
        rows = cur.fetchall()
        conn.close()
        return [dict(r) for r in rows]
