"""
Tmux Session & Terminal Multiplexer MCP Client + Clean Output & Gemini CLI Driver.
Reference: https://github.com/tmux/tmux/wiki · https://man.openbsd.org/tmux
"""

import re
import shlex
import shutil
import subprocess
from typing import Any, Callable, Dict, List, Optional

# ANSI CSI, OSC, DCS, single-char escapes, and backspace/CR overwrites
_ANSI_OSC_RE = re.compile(r"\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)")
_ANSI_CSI_RE = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
_ANSI_ESC_RE = re.compile(r"\x1b[@-Z\\-_]")
# `watch` top header line: e.g. "Every 2.0s: df -h   myhost: Thu Dec 10 12:55:01 2026"
_WATCH_HEADER_RE = re.compile(r"^Every\s+\d+(?:\.\d+)?s:\s+.*$", re.IGNORECASE)
# Braille / ASCII spinner-only lines common in CLI TUIs (like gemini-cli / npm)
_SPINNER_ONLY_RE = re.compile(r"^[\s⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏◐◓◑◒|/\\-]+$")


def clean_terminal_output(
    raw: str,
    strip_ansi: bool = True,
    strip_watch_header: bool = True,
    collapse_blanks: bool = True,
) -> str:
    """Strips ANSI escape sequences, `watch` headers, carriage-return junk, and blank noise."""
    text = raw or ""
    if strip_ansi:
        text = _ANSI_OSC_RE.sub("", text)
        text = _ANSI_CSI_RE.sub("", text)
        text = _ANSI_ESC_RE.sub("", text)
        # Resolve carriage-return line overwrites (progress bars)
        cleaned_lines: List[str] = []
        for line in text.replace("\r\n", "\n").split("\n"):
            if "\r" in line:
                line = line.split("\r")[-1]
            cleaned_lines.append(line.rstrip())
        text = "\n".join(cleaned_lines)

    lines = text.splitlines()
    if strip_watch_header and lines:
        idx = 0
        while idx < len(lines) and lines[idx].strip() == "":
            idx += 1
        if idx < len(lines) and _WATCH_HEADER_RE.match(lines[idx].strip()):
            lines.pop(idx)
            # Drop optional blank line immediately after watch header
            if idx < len(lines) and lines[idx].strip() == "":
                lines.pop(idx)

    if collapse_blanks:
        out: List[str] = []
        prev_blank = False
        for line in lines:
            if strip_ansi and line.strip() and _SPINNER_ONLY_RE.match(line):
                continue
            is_blank = (line.strip() == "")
            if is_blank and prev_blank:
                continue
            out.append(line)
            prev_blank = is_blank
        lines = out

    return "\n".join(lines).strip()


GEMINI_CLI_GUIDE = """# Gemini CLI + Tmux Playbook

## 1. Install & Authenticate
- Run without global install: `npx @google/gemini-cli`
- Or install globally: `npm install -g @google/gemini-cli`
- Login: run `gemini` once (Google OAuth) or set `GEMINI_API_KEY`.

## 2. Connect Gemini CLI to This Santa MCP Proxy
Add Santa MCP Proxy over Streamable HTTP so `gemini-cli` gets all 80+ tools:
```bash
gemini mcp add --transport http santa-mcp http://127.0.0.1:8080
```
Or add to `~/.gemini/settings.json`:
```json
{
  "mcpServers": {
    "santa-mcp": {
      "httpUrl": "http://127.0.0.1:8080"
    }
  }
}
```

## 3. Headless / Scriptable Mode (Best for Automation & Tmux Pipelines)
- One-shot prompt: `NO_COLOR=1 gemini -p "Summarize git status and suggest next commit"`
- Structured JSON output: `NO_COLOR=1 gemini -p "List open TODOs" --output-format json`
- Pipe context via stdin: `git diff | NO_COLOR=1 gemini -p "Review this diff for bugs"`
- Select model: `gemini -m gemini-2.5-pro -p "..."`
- Auto-approve safe tools (careful!): `gemini -p "..." --approval-mode auto_edit`

## 4. Driving Gemini CLI Inside Tmux ("Over the Shoulder")
1. Launch cleanly with ANSI colors disabled:
   `tmux_gemini_cli(action="launch", target="santa_workshop:gemini")`
   *(runs `NO_COLOR=1 gemini` in a dedicated tmux window/pane)*
2. Send a prompt to the pane:
   `tmux_gemini_cli(action="prompt", target="santa_workshop:gemini", prompt="Audit nginx.conf")`
   *(or pass `headless=true` to run `NO_COLOR=1 gemini -p ...` directly in any shell pane)*
3. Read clean output (ANSI codes, spinners, and `watch` headers stripped automatically):
   `tmux_gemini_cli(action="peek", target="santa_workshop:gemini", lines=80)`
4. Stop cleanly:
   `tmux_gemini_cli(action="stop", target="santa_workshop:gemini")`
"""


class TmuxManager:
    """Manages tmux sessions, windows, panes, layouts, clean ANSI-free I/O, and Gemini CLI panes."""

    def __init__(
        self,
        default_session: str = "santa_workshop",
        socket_name: Optional[str] = None,
        socket_path: Optional[str] = None,
        runner: Optional[Callable[[List[str]], Dict[str, Any]]] = None,
    ):
        self.default_session = default_session
        self.socket_name = socket_name
        self.socket_path = socket_path
        self.tmux_bin = shutil.which("tmux") or shutil.which("psmux") or "tmux"
        self._runner = runner

    def _is_available(self) -> bool:
        return shutil.which(self.tmux_bin) is not None

    def build_cmd(self, args: List[str]) -> List[str]:
        """Builds full tmux command including optional -L / -S socket flags."""
        cmd = [self.tmux_bin]
        if self.socket_name:
            cmd.extend(["-L", self.socket_name])
        if self.socket_path:
            cmd.extend(["-S", self.socket_path])
        cmd.extend(args)
        return cmd

    def _run_tmux(self, args: List[str]) -> Dict[str, Any]:
        cmd = self.build_cmd(args)
        if self._runner is not None:
            return self._runner(cmd)
        if not self._is_available():
            return {
                "success": False,
                "error": (
                    "tmux/psmux binary not found in PATH. "
                    "Install on Windows (PowerShell): winget install psmux | "
                    "Linux: sudo apt install tmux"
                ),
            }
        try:
            res = subprocess.run(cmd, capture_output=True, text=True)
            return {
                "success": res.returncode == 0,
                "stdout": res.stdout.strip(),
                "stderr": res.stderr.strip(),
                "returncode": res.returncode,
            }
        except Exception as exc:
            return {"success": False, "error": str(exc)}

    def list_sessions(self) -> List[str]:
        res = self._run_tmux(["list-sessions", "-F", "#{session_name}"])
        if not res.get("success") or not res.get("stdout"):
            return []
        return res["stdout"].splitlines()

    def create_session(self, session_name: Optional[str] = None, window_name: str = "main") -> Dict[str, Any]:
        session = session_name or self.default_session
        res = self._run_tmux(["new-session", "-d", "-s", session, "-n", window_name])
        return {
            "success": res["success"],
            "session": session,
            "window": window_name,
            "error": res.get("stderr") if not res["success"] else None,
        }

    def kill_session(self, session_name: Optional[str] = None) -> Dict[str, Any]:
        session = session_name or self.default_session
        res = self._run_tmux(["kill-session", "-t", session])
        return {"success": res["success"], "session": session, "error": res.get("stderr") if not res["success"] else None}

    def new_window(self, window_name: str, session: Optional[str] = None) -> Dict[str, Any]:
        sess = session or self.default_session
        res = self._run_tmux(["new-window", "-t", sess, "-n", window_name])
        return {"success": res["success"], "session": sess, "window": window_name}

    def list_windows(self, session: Optional[str] = None) -> List[Dict[str, Any]]:
        sess = session or self.default_session
        res = self._run_tmux(["list-windows", "-t", sess, "-F", "#{window_index}|#{window_name}|#{window_active}"])
        if not res.get("success") or not res.get("stdout"):
            return []
        windows = []
        for line in res["stdout"].splitlines():
            parts = line.split("|")
            if len(parts) >= 3:
                windows.append({"index": parts[0], "name": parts[1], "active": parts[2] == "1"})
        return windows

    def split_pane(self, target: str, vertical: bool = True) -> Dict[str, Any]:
        flag = "-v" if vertical else "-h"
        res = self._run_tmux(["split-window", flag, "-t", target])
        return {"success": res["success"], "target": target, "orientation": "vertical" if vertical else "horizontal"}

    def list_panes(self, target: str) -> List[Dict[str, Any]]:
        res = self._run_tmux([
            "list-panes",
            "-t",
            target,
            "-F",
            "#{pane_index}|#{pane_id}|#{pane_current_command}|#{pane_active}",
        ])
        if not res.get("success") or not res.get("stdout"):
            return []
        panes = []
        for line in res["stdout"].splitlines():
            parts = line.split("|")
            if len(parts) >= 4:
                panes.append({
                    "index": parts[0],
                    "id": parts[1],
                    "command": parts[2],
                    "active": parts[3] == "1",
                })
        return panes

    def set_synchronize_panes(self, target: str, enabled: bool = True) -> Dict[str, Any]:
        state = "on" if enabled else "off"
        res = self._run_tmux(["set-window-option", "-t", target, "synchronize-panes", state])
        return {"success": res["success"], "target": target, "synchronize_panes": state}

    def select_layout(self, target: str, layout: str = "tiled") -> Dict[str, Any]:
        res = self._run_tmux(["select-layout", "-t", target, layout])
        return {"success": res["success"], "target": target, "layout": layout}

    def send_keys(
        self,
        target: str,
        command: str = "",
        press_enter: bool = True,
        literal: bool = False,
        control_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        if control_key:
            res = self._run_tmux(["send-keys", "-t", target, control_key])
            return {
                "success": res["success"],
                "target": target,
                "control_key": control_key,
                "error": res.get("stderr") if not res["success"] else None,
            }
        if literal:
            res = self._run_tmux(["send-keys", "-t", target, "-l", command])
            if res.get("success") and press_enter:
                res = self._run_tmux(["send-keys", "-t", target, "Enter"])
        else:
            args = ["send-keys", "-t", target, command]
            if press_enter:
                args.append("Enter")
            res = self._run_tmux(args)
        return {
            "success": res["success"],
            "target": target,
            "command": command,
            "press_enter": press_enter,
            "error": res.get("stderr") if not res["success"] else None,
        }

    def capture_pane(
        self,
        target: str,
        lines: int = 50,
        strip_ansi: bool = True,
        strip_watch_header: bool = True,
        join_wrapped: bool = True,
    ) -> Dict[str, Any]:
        """Captures pane scrollback and strips ANSI escapes + `watch` headers by default."""
        args = ["capture-pane", "-p"]
        if join_wrapped:
            args.append("-J")
        args.extend(["-t", target, "-S", f"-{int(lines)}"])
        res = self._run_tmux(args)
        raw_text = res["stdout"] if res.get("success") else ""
        cleaned = (
            clean_terminal_output(
                raw_text,
                strip_ansi=strip_ansi,
                strip_watch_header=strip_watch_header,
            )
            if (strip_ansi or strip_watch_header)
            else raw_text
        )
        return {
            "success": res["success"],
            "target": target,
            "lines": int(lines),
            "strip_ansi": strip_ansi,
            "strip_watch_header": strip_watch_header,
            "screen_text": cleaned,
            "error": res.get("stderr") if not res["success"] else None,
        }

    def display_message(self, target: str, fmt: str = "#{session_name}:#{window_index}.#{pane_index}") -> Dict[str, Any]:
        res = self._run_tmux(["display-message", "-p", "-t", target, fmt])
        return {"success": res["success"], "target": target, "output": res.get("stdout", "")}

    # -------------------------------------------------------------
    # Gemini CLI Tmux Driver ("Over-the-Shoulder" Agent Control)
    # -------------------------------------------------------------

    def gemini_launch(
        self,
        target: Optional[str] = None,
        cwd: Optional[str] = None,
        model: Optional[str] = None,
        extra_args: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Starts an interactive `NO_COLOR=1 gemini` session inside a tmux pane."""
        tgt = target or f"{self.default_session}:0.0"
        parts = ["NO_COLOR=1", "gemini"]
        if model:
            parts.extend(["-m", shlex.quote(model)])
        if extra_args:
            parts.append(extra_args.strip())
        launch_cmd = " ".join(parts)
        if cwd:
            launch_cmd = f"cd {shlex.quote(cwd)} && {launch_cmd}"
        res = self.send_keys(tgt, launch_cmd, press_enter=True)
        res["mode"] = "gemini_cli_interactive"
        res["launched_command"] = launch_cmd
        return res

    def gemini_prompt(
        self,
        prompt: str,
        target: Optional[str] = None,
        headless: bool = False,
        output_format: str = "text",
        model: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Sends a prompt to a running gemini-cli pane or executes headless `NO_COLOR=1 gemini -p`."""
        tgt = target or f"{self.default_session}:0.0"
        if headless:
            parts = ["NO_COLOR=1", "gemini", "-p", shlex.quote(prompt)]
            if model:
                parts.extend(["-m", shlex.quote(model)])
            if output_format and output_format != "text":
                parts.extend(["--output-format", shlex.quote(output_format)])
            cmd = " ".join(parts)
            res = self.send_keys(tgt, cmd, press_enter=True)
            res["mode"] = "gemini_cli_headless"
            return res
        res = self.send_keys(tgt, prompt, press_enter=True, literal=True)
        res["mode"] = "gemini_cli_interactive_prompt"
        return res

    def gemini_peek(self, target: Optional[str] = None, lines: int = 80) -> Dict[str, Any]:
        """Captures clean, ANSI-stripped, watch-stripped output from a gemini-cli tmux pane."""
        tgt = target or f"{self.default_session}:0.0"
        return self.capture_pane(tgt, lines=lines, strip_ansi=True, strip_watch_header=True)

    def gemini_stop(self, target: Optional[str] = None) -> Dict[str, Any]:
        """Sends Ctrl+C cleanly to stop an active gemini-cli pane."""
        tgt = target or f"{self.default_session}:0.0"
        return self.send_keys(tgt, control_key="C-c")


def dispatch_tmux_tool(tool_name: str, args: Dict[str, Any], manager: Optional[TmuxManager] = None) -> Any:
    """Unified dispatcher for Tmux, Gemini CLI, and Admin Clipboard MCP tools."""
    tm = manager or TmuxManager(
        socket_name=args.get("socket_name") or None,
        socket_path=args.get("socket_path") or None,
    )

    if tool_name == "tmux_sessions":
        action = str(args.get("action") or "list").lower()
        sess = args.get("session") or None
        target = str(args.get("target") or f"{tm.default_session}:0.0")
        if action == "list":
            return {"sessions": tm.list_sessions()}
        if action == "create":
            return tm.create_session(session_name=sess, window_name=str(args.get("window_name") or "main"))
        if action == "kill":
            return tm.kill_session(session_name=sess)
        if action == "new_window":
            return tm.new_window(window_name=str(args.get("window_name") or "work"), session=sess)
        if action == "list_windows":
            return {"windows": tm.list_windows(session=sess)}
        if action == "list_panes":
            return {"panes": tm.list_panes(target=target)}
        if action == "split_pane":
            return tm.split_pane(target=target, vertical=bool(args.get("vertical", True)))
        if action == "select_layout":
            return tm.select_layout(target=target, layout=str(args.get("layout") or "tiled"))
        if action == "sync_panes":
            return tm.set_synchronize_panes(target=target, enabled=bool(args.get("enabled", True)))
        if action == "display_message":
            return tm.display_message(target=target, fmt=str(args.get("fmt") or "#{session_name}:#{window_index}.#{pane_index}"))
        raise ValueError(f"Unknown tmux_sessions action: {action}")

    if tool_name == "tmux_send":
        return tm.send_keys(
            target=str(args.get("target") or f"{tm.default_session}:0.0"),
            command=str(args.get("command") or ""),
            press_enter=bool(args.get("press_enter", True)),
            literal=bool(args.get("literal", False)),
            control_key=args.get("control_key") or None,
        )

    if tool_name == "tmux_peek":
        return tm.capture_pane(
            target=str(args.get("target") or f"{tm.default_session}:0.0"),
            lines=int(args.get("lines", 50)),
            strip_ansi=bool(args.get("strip_ansi", True)),
            strip_watch_header=bool(args.get("strip_watch_header", True)),
        )

    if tool_name == "tmux_gemini_cli":
        action = str(args.get("action") or "guide").lower()
        target = args.get("target") or None
        if action == "guide":
            return {"guide": GEMINI_CLI_GUIDE}
        if action == "launch":
            return tm.gemini_launch(
                target=target,
                cwd=args.get("cwd") or None,
                model=args.get("model") or None,
                extra_args=args.get("extra_args") or None,
            )
        if action == "prompt":
            return tm.gemini_prompt(
                prompt=str(args.get("prompt") or ""),
                target=target,
                headless=bool(args.get("headless", False)),
                output_format=str(args.get("output_format") or "text"),
                model=args.get("model") or None,
            )
        if action == "peek":
            return tm.gemini_peek(target=target, lines=int(args.get("lines", 80)))
        if action == "stop":
            return tm.gemini_stop(target=target)
        raise ValueError(f"Unknown tmux_gemini_cli action: {action}")

    raise ValueError(f"Unknown Tmux tool: {tool_name}")
