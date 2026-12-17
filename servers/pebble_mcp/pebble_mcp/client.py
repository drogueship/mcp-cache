"""
Pebble SDK, Emulator & Local Docs Client.
Reference: https://developer.repebble.com/llms-full.txt (bundled in pebble_mcp/data/pebble-llms-full.txt)
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from typing import Any, Callable, Dict, List, Optional, Sequence, Union

PEBBLE_PLATFORMS = ("aplite", "basalt", "chalk", "diorite", "emery", "flint", "gabbro")
ALLOY_PLATFORMS = ("emery", "gabbro")
VALID_BUTTONS = ("back", "up", "select", "down")
VALID_BUTTON_ACTIONS = ("click", "push", "release")
VALID_TAP_DIRECTIONS = ("x+", "x-", "y+", "y-", "z+", "z-")
VALID_ACCEL_DIRECTIONS = (
    "tilt-left",
    "tilt-right",
    "tilt-forward",
    "tilt-back",
    "gravity+x",
    "gravity-x",
    "gravity+y",
    "gravity-y",
    "gravity+z",
    "gravity-z",
    "none",
    "custom",
)

PACKAGE_DIR = Path(__file__).resolve().parent
GUIDES_DIR = PACKAGE_DIR / "guides"
BUNDLED_DOCS_PATH = PACKAGE_DIR / "data" / "pebble-llms-full.txt"
DOCS_PATH = BUNDLED_DOCS_PATH
README_PATH = PACKAGE_DIR / "README.md"

_WIN_DRIVE_RE = re.compile(r"^([A-Za-z]):[\\/](.*)$")
_WSL_UNC_RE = re.compile(r"^\\\\(?:wsl\$|wsl\.localhost)\\[^\\]+\\(.*)$", re.IGNORECASE)


def to_wsl_path(path: Union[str, Path]) -> str:
    """Convert a Windows drive or WSL UNC path to a POSIX path inside WSL.

    Leaves already-POSIX or relative paths unchanged (normalizing backslashes).
    """
    raw = str(path).strip()
    if not raw or raw == "-":
        return raw
    unc_match = _WSL_UNC_RE.match(raw)
    if unc_match:
        return "/" + unc_match.group(1).replace("\\", "/")
    drive_match = _WIN_DRIVE_RE.match(raw)
    if drive_match:
        drive = drive_match.group(1).lower()
        rest = drive_match.group(2).replace("\\", "/").lstrip("/")
        return f"/mnt/{drive}/{rest}" if rest else f"/mnt/{drive}"
    if raw.startswith("/"):
        return raw
    return raw.replace("\\", "/")


def _parse_bool_env(name: str, default: Optional[bool] = None) -> Optional[bool]:
    raw = os.environ.get(name)
    if raw is None or raw.strip() == "":
        return default
    val = raw.strip().lower()
    if val in ("1", "true", "yes", "on"):
        return True
    if val in ("0", "false", "no", "off"):
        return False
    return default


def _normalize_tap_direction(direction: Union[str, int], axis: Optional[str] = None) -> str:
    if isinstance(direction, str) and direction.lower() in VALID_TAP_DIRECTIONS:
        return direction.lower()
    if axis:
        ax = axis.strip().lower()
        sign = "-" if str(direction).strip().startswith("-") or direction == -1 else "+"
        candidate = f"{ax}{sign}"
        if candidate in VALID_TAP_DIRECTIONS:
            return candidate
    raise ValueError(f"Invalid tap direction '{direction}' (expected one of {', '.join(VALID_TAP_DIRECTIONS)})")


def _normalize_buttons(button: Union[str, Sequence[str]]) -> List[str]:
    if isinstance(button, str):
        tokens = [tok.strip().lower() for tok in re.split(r"[\s,]+", button.strip()) if tok.strip()]
    else:
        tokens = [str(tok).strip().lower() for tok in button if str(tok).strip()]
    if not tokens:
        raise ValueError("At least one button is required (back, up, select, down).")
    invalid = [tok for tok in tokens if tok not in VALID_BUTTONS]
    if invalid:
        raise ValueError(f"Invalid button(s): {', '.join(invalid)}. Expected: {', '.join(VALID_BUTTONS)}.")
    return tokens


class PebbleManager:
    """Wraps the `pebble` SDK CLI, emulator controls, WSL bridge, and local docs."""

    def __init__(
        self,
        default_emulator: Optional[str] = None,
        runner: Optional[Callable[[List[str], Optional[str]], Dict[str, Any]]] = None,
        use_wsl: Optional[bool] = None,
        wsl_distro: Optional[str] = None,
        pebble_bin: Optional[str] = None,
        default_vnc: Optional[bool] = None,
    ):
        self.default_emulator = default_emulator or os.environ.get("PEBBLE_DEFAULT_EMULATOR") or "emery"
        self.pebble_bin = pebble_bin or os.environ.get("PEBBLE_BIN") or (shutil.which("pebble") or "pebble")
        self.wsl_distro = wsl_distro if wsl_distro is not None else (os.environ.get("PEBBLE_WSL_DISTRO") or None)
        env_wsl = _parse_bool_env("PEBBLE_USE_WSL", default=None)
        self._use_wsl_setting = use_wsl if use_wsl is not None else env_wsl
        env_vnc = _parse_bool_env("PEBBLE_VNC", default=False)
        self.default_vnc = default_vnc if default_vnc is not None else bool(env_vnc)
        self._runner = runner

    def _should_use_wsl(self) -> bool:
        if self._use_wsl_setting is not None:
            return self._use_wsl_setting
        if sys.platform != "win32":
            return False
        if shutil.which(self.pebble_bin) is not None:
            return False
        return shutil.which("wsl") is not None

    def _is_available(self) -> bool:
        if self._should_use_wsl():
            return shutil.which("wsl") is not None
        return shutil.which(self.pebble_bin) is not None

    def _translate_path(self, path: Optional[str]) -> Optional[str]:
        if path is None:
            return None
        return to_wsl_path(path) if self._should_use_wsl() else path

    def _build_wsl_command(self, args: List[str], cwd: Optional[str] = None) -> List[str]:
        wsl_bin = shutil.which("wsl") or "wsl"
        cmd: List[str] = [wsl_bin]
        if self.wsl_distro:
            cmd.extend(["-d", self.wsl_distro])
        cmd.append("--exec")
        if cwd:
            wsl_cwd = to_wsl_path(cwd)
            script = 'export PATH="$HOME/.local/bin:$PATH"; cd "$1" && shift && exec "$@"'
            cmd.extend(["sh", "-c", script, "_", wsl_cwd, self.pebble_bin, *args])
        else:
            script = 'export PATH="$HOME/.local/bin:$PATH"; exec "$@"'
            cmd.extend(["sh", "-c", script, "_", self.pebble_bin, *args])
        return cmd

    def _run(
        self,
        args: List[str],
        cwd: Optional[str] = None,
        timeout: Optional[float] = None,
        stdin_text: Optional[str] = None,
    ) -> Dict[str, Any]:
        logical_cmd = [self.pebble_bin] + args
        if self._runner is not None:
            return self._runner(logical_cmd, cwd)

        use_wsl = self._should_use_wsl()
        if not self._is_available():
            return {
                "success": False,
                "error": (
                    "pebble CLI not found in PATH (and WSL not available). "
                    "See pebble_mcp/README.md for WSL2 + uv + pebble-tool setup instructions."
                ),
                "command": logical_cmd,
            }

        exec_cmd = self._build_wsl_command(args, cwd=cwd) if use_wsl else logical_cmd
        exec_cwd = None if use_wsl else cwd
        try:
            res = subprocess.run(
                exec_cmd,
                cwd=exec_cwd,
                input=stdin_text,
                capture_output=True,
                text=True,
                timeout=timeout,
            )
            return {
                "success": res.returncode == 0,
                "stdout": res.stdout.strip(),
                "stderr": res.stderr.strip(),
                "returncode": res.returncode,
                "via_wsl": use_wsl,
            }
        except subprocess.TimeoutExpired as exc:
            stdout = exc.stdout.decode("utf-8", errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
            stderr = exc.stderr.decode("utf-8", errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
            return {
                "success": True,
                "timed_out": True,
                "timeout_seconds": timeout,
                "stdout": stdout.strip(),
                "stderr": stderr.strip(),
                "returncode": None,
                "via_wsl": use_wsl,
            }
        except Exception as exc:
            return {"success": False, "error": str(exc), "via_wsl": use_wsl}

    def _target_flags(
        self,
        emulator: Optional[str] = None,
        phone_ip: Optional[str] = None,
        cloudpebble: bool = False,
        vnc: Optional[bool] = None,
        sunlight: bool = False,
        sdk: Optional[str] = None,
    ) -> List[str]:
        if cloudpebble:
            return ["--cloudpebble"]
        if phone_ip:
            return ["--phone", phone_ip]
        flags = ["--emulator", emulator or self.default_emulator]
        if sdk:
            flags.extend(["--sdk", sdk])
        use_vnc = self.default_vnc if vnc is None else vnc
        if use_vnc:
            flags.append("--vnc")
        if sunlight:
            flags.append("--sunlight")
        return flags

    # ------------------------------------------------------------------
    # Health, SDK & Project Lifecycle
    # ------------------------------------------------------------------

    def health(self) -> Dict[str, Any]:
        """Check `pebble` CLI availability, version, installed SDKs, and WSL mode."""
        use_wsl = self._should_use_wsl()
        ver = self._run(["--version"], timeout=15)
        sdks = self._run(["sdk", "list"], timeout=15) if ver.get("success") else None
        return {
            "success": bool(ver.get("success")),
            "host_platform": sys.platform,
            "execution_mode": "wsl" if use_wsl else "native",
            "wsl_distro": self.wsl_distro or ("<default>" if use_wsl else None),
            "default_emulator": self.default_emulator,
            "supported_platforms": list(PEBBLE_PLATFORMS),
            "alloy_platforms": list(ALLOY_PLATFORMS),
            "pebble_version": ver.get("stdout") or ver.get("stderr") or ver.get("error"),
            "sdk_list": (sdks.get("stdout") if sdks else None),
            "sdk_list_error": (None if (sdks and sdks.get("success")) else (sdks.get("stderr") or sdks.get("error") if sdks else None)),
        }

    def doctor(self, project_dir: Optional[str] = None) -> Dict[str, Any]:
        """Run `pebble doctor` in a project directory to check flexible-binary C portability."""
        return self._run(["doctor"], cwd=project_dir)

    def sdk(
        self,
        action: str = "list",
        version: Optional[str] = None,
        channel: Optional[str] = None,
        platform: Optional[str] = None,
        keep_data: bool = False,
    ) -> Dict[str, Any]:
        """Manage installed Pebble SDKs (`list`, `install`, `activate`, `uninstall`, `set-channel`, `include-path`)."""
        act = action.strip().lower()
        if act == "list":
            return self._run(["sdk", "list"])
        if act == "install":
            return self._run(["sdk", "install", version or "latest"])
        if act == "activate":
            if not version:
                return {"success": False, "error": "version is required for `pebble sdk activate`"}
            return self._run(["sdk", "activate", version])
        if act == "uninstall":
            if not version:
                return {"success": False, "error": "version is required for `pebble sdk uninstall`"}
            args = ["sdk", "uninstall"]
            if keep_data:
                args.append("--keep-data")
            args.append(version)
            return self._run(args)
        if act == "set-channel":
            if not channel:
                return {"success": False, "error": "channel is required for `pebble sdk set-channel`"}
            return self._run(["sdk", "set-channel", channel])
        if act == "include-path":
            if not platform:
                return {"success": False, "error": "platform is required for `pebble sdk include-path`"}
            args = ["sdk", "include-path", platform]
            if version:
                args.extend(["--sdk", version])
            return self._run(args)
        raise ValueError(f"Unknown sdk action: {action}")

    def new_project(
        self,
        name: str,
        template: str = "simple",
        project_type: str = "watchface",
        simple: Optional[bool] = None,
        javascript: bool = False,
        worker: bool = False,
        ai: bool = False,
        sdk: Optional[str] = None,
        cwd: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Scaffold a new Pebble project and configure `watchapp.watchface` in package.json.

        `template`: "simple" (minimal C), "c" (default C), "alloy" (Moddable JS on emery/gabbro),
        "rocky", or "plugin".
        `project_type`: "watchface" or "watchapp" (written into package.json after creation).
        """
        tmpl = (template or "simple").strip().lower()
        args = ["new-project"]
        if sdk:
            args.extend(["--sdk", sdk])

        if tmpl == "alloy":
            args.append("--alloy")
        elif tmpl == "rocky":
            args.append("--rocky")
        elif tmpl == "plugin":
            args.append("--plugin")
        elif tmpl == "simple":
            args.append("--simple")
        elif tmpl == "c":
            args.append("--c")
            if simple:
                args.append("--simple")
        else:
            raise ValueError(f"Unknown template '{template}'. Expected: simple, c, alloy, rocky, plugin.")

        if tmpl in ("c", "simple"):
            if simple and "--simple" not in args:
                args.append("--simple")
            if javascript:
                args.append("--javascript")
            if worker:
                args.append("--worker")
            if ai:
                args.append("--ai")
        elif tmpl == "alloy" and ai:
            args.append("--ai")

        args.append(name)
        res = self._run(args, cwd=cwd)

        ptype = (project_type or "watchface").strip().lower()
        if res.get("success") and self._runner is None and tmpl != "plugin" and ptype in ("watchface", "watchapp"):
            base_dir = Path(cwd) if cwd else Path.cwd()
            project_dir = base_dir / name
            pkg_path = project_dir / "package.json"
            res["project_path"] = str(project_dir)
            if pkg_path.exists():
                try:
                    pkg = json.loads(pkg_path.read_text(encoding="utf-8"))
                    pebble_cfg = pkg.setdefault("pebble", {})
                    watchapp_cfg = pebble_cfg.setdefault("watchapp", {})
                    watchapp_cfg["watchface"] = ptype == "watchface"
                    pkg_path.write_text(json.dumps(pkg, indent=2) + "\n", encoding="utf-8")
                    res["watchface_configured"] = watchapp_cfg["watchface"]
                except Exception as exc:
                    res["package_json_warning"] = f"Project created, but failed to update package.json: {exc}"
        return res

    def build(self, project_dir: Optional[str] = None, debug: bool = False) -> Dict[str, Any]:
        args = ["build"]
        if debug:
            args.append("--debug")
        return self._run(args, cwd=project_dir)

    def clean(self, project_dir: Optional[str] = None) -> Dict[str, Any]:
        return self._run(["clean"], cwd=project_dir)

    def analyze_size(
        self,
        project_dir: Optional[str] = None,
        elf_path: Optional[str] = None,
        summary: bool = False,
        verbose: bool = False,
    ) -> Dict[str, Any]:
        args = ["analyze-size"]
        if elf_path:
            args.append(self._translate_path(elf_path) or elf_path)
        if summary:
            args.append("--summary")
        if verbose:
            args.append("--verbose")
        return self._run(args, cwd=project_dir)

    def package_install(self, package_name: str, project_dir: Optional[str] = None) -> Dict[str, Any]:
        return self._run(["package", "install", package_name], cwd=project_dir)

    def install(
        self,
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
    ) -> Dict[str, Any]:
        args = ["install"]
        args.extend(
            self._target_flags(
                emulator=emulator,
                phone_ip=phone_ip,
                cloudpebble=cloudpebble,
                vnc=vnc,
                sunlight=sunlight,
                sdk=sdk,
            )
        )
        if force:
            args.append("--force")
        if throttle is not None:
            args.extend(["--throttle", str(throttle)])
        if pbw_path:
            args.append(self._translate_path(pbw_path) or pbw_path)
        return self._run(args, cwd=project_dir)

    # ------------------------------------------------------------------
    # Virtual Watch Lifecycle & Inspection
    # ------------------------------------------------------------------

    def kill(self, force: bool = False) -> Dict[str, Any]:
        """Stop running Pebble emulator and phone simulator processes."""
        args = ["kill"]
        if force:
            args.append("--force")
        return self._run(args)

    def wipe(self, everything: bool = False) -> Dict[str, Any]:
        """Reset stored emulator flash data (call `kill` first if emulator is running)."""
        args = ["wipe"]
        if everything:
            args.append("--everything")
        return self._run(args)

    def ping(
        self,
        emulator: Optional[str] = None,
        phone_ip: Optional[str] = None,
        cloudpebble: bool = False,
        vnc: Optional[bool] = None,
    ) -> Dict[str, Any]:
        args = ["ping"] + self._target_flags(
            emulator=emulator, phone_ip=phone_ip, cloudpebble=cloudpebble, vnc=vnc
        )
        return self._run(args)

    def screenshot(
        self,
        output_path: Optional[str] = None,
        emulator: Optional[str] = None,
        phone_ip: Optional[str] = None,
        cloudpebble: bool = False,
        no_open: bool = True,
        no_correction: bool = False,
        all_platforms: bool = False,
        gif_all_platforms: bool = False,
        gif_fps: Optional[int] = None,
        vnc: Optional[bool] = None,
        project_dir: Optional[str] = None,
    ) -> Dict[str, Any]:
        args = ["screenshot"]
        if all_platforms:
            args.append("--all-platforms")
            if self.default_vnc if vnc is None else vnc:
                args.append("--vnc")
            return self._run(args, cwd=project_dir)
        if gif_all_platforms:
            args.append("--gif-all-platforms")
            if gif_fps is not None:
                args.extend(["--gif-fps", str(gif_fps)])
            if self.default_vnc if vnc is None else vnc:
                args.append("--vnc")
            return self._run(args, cwd=project_dir)

        args.extend(
            self._target_flags(emulator=emulator, phone_ip=phone_ip, cloudpebble=cloudpebble, vnc=vnc)
        )
        if no_open:
            args.append("--no-open")
        if no_correction:
            args.append("--no-correction")
        if output_path:
            if self._runner is None:
                parent = Path(output_path).parent
                if str(parent) not in ("", ".") and not str(output_path).startswith("/"):
                    parent.mkdir(parents=True, exist_ok=True)
            args.append(self._translate_path(output_path) or output_path)
        return self._run(args, cwd=project_dir)

    def logs(
        self,
        emulator: Optional[str] = None,
        phone_ip: Optional[str] = None,
        cloudpebble: bool = False,
        timeout_seconds: float = 5.0,
        color: bool = False,
        vnc: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """Capture `APP_LOG()` output for `timeout_seconds` (bounded because `pebble logs` streams indefinitely)."""
        args = ["logs"]
        args.extend(
            self._target_flags(emulator=emulator, phone_ip=phone_ip, cloudpebble=cloudpebble, vnc=vnc)
        )
        args.append("--color" if color else "--no-color")
        return self._run(args, timeout=max(1.0, float(timeout_seconds)))

    # ------------------------------------------------------------------
    # Emulator Sensor, Button, UI & Communication Controls
    # ------------------------------------------------------------------

    def emu_battery(
        self,
        percent: int = 80,
        charging: bool = False,
        emulator: Optional[str] = None,
        vnc: Optional[bool] = None,
    ) -> Dict[str, Any]:
        args = ["emu-battery"] + self._target_flags(emulator=emulator, vnc=vnc) + ["--percent", str(percent)]
        if charging:
            args.append("--charging")
        return self._run(args)

    def emu_bt_connection(
        self,
        connected: bool = True,
        emulator: Optional[str] = None,
        vnc: Optional[bool] = None,
    ) -> Dict[str, Any]:
        state = "yes" if connected else "no"
        args = ["emu-bt-connection"] + self._target_flags(emulator=emulator, vnc=vnc) + ["--connected", state]
        return self._run(args)

    def emu_button(
        self,
        button: Union[str, Sequence[str]],
        action: str = "click",
        emulator: Optional[str] = None,
        duration: Optional[int] = None,
        repeat: Optional[int] = None,
        interval: Optional[int] = None,
        vnc: Optional[bool] = None,
    ) -> Dict[str, Any]:
        act = action.strip().lower()
        if act not in VALID_BUTTON_ACTIONS:
            raise ValueError(f"Invalid button action '{action}'. Expected: {', '.join(VALID_BUTTON_ACTIONS)}.")
        buttons = _normalize_buttons(button)
        args = ["emu-button"] + self._target_flags(emulator=emulator, vnc=vnc)
        if duration is not None:
            args.extend(["--duration", str(duration)])
        if repeat is not None:
            args.extend(["--repeat", str(repeat)])
        if interval is not None:
            args.extend(["--interval", str(interval)])
        args.append(act)
        args.extend(buttons)
        return self._run(args)

    def emu_accel(
        self,
        direction: str = "none",
        file_path: Optional[str] = None,
        emulator: Optional[str] = None,
        vnc: Optional[bool] = None,
    ) -> Dict[str, Any]:
        d = direction.strip().lower()
        if d not in VALID_ACCEL_DIRECTIONS:
            raise ValueError(f"Invalid accel direction '{direction}'. Expected: {', '.join(VALID_ACCEL_DIRECTIONS)}.")
        args = ["emu-accel"] + self._target_flags(emulator=emulator, vnc=vnc) + [d]
        if file_path:
            args.append(self._translate_path(file_path) or file_path)
        return self._run(args)

    def emu_tap(
        self,
        direction: Union[str, int] = "z+",
        axis: Optional[str] = None,
        emulator: Optional[str] = None,
        vnc: Optional[bool] = None,
    ) -> Dict[str, Any]:
        norm_dir = _normalize_tap_direction(direction=direction, axis=axis)
        args = ["emu-tap"] + self._target_flags(emulator=emulator, vnc=vnc) + ["--direction", norm_dir]
        return self._run(args)

    def emu_compass(
        self,
        heading: int,
        calibration: Optional[str] = None,
        emulator: Optional[str] = None,
        vnc: Optional[bool] = None,
    ) -> Dict[str, Any]:
        args = ["emu-compass"] + self._target_flags(emulator=emulator, vnc=vnc) + ["--heading", str(heading)]
        if calibration:
            cal = calibration.strip().lower()
            if cal not in ("uncalibrated", "calibrating", "calibrated"):
                raise ValueError("calibration must be 'uncalibrated', 'calibrating', or 'calibrated'")
            args.append(f"--{cal}")
        return self._run(args)

    def emu_time_format(
        self,
        time_format: str = "24h",
        emulator: Optional[str] = None,
        vnc: Optional[bool] = None,
    ) -> Dict[str, Any]:
        fmt = time_format.strip().lower()
        if fmt not in ("12h", "24h"):
            raise ValueError("time_format must be '12h' or '24h'")
        args = ["emu-time-format"] + self._target_flags(emulator=emulator, vnc=vnc) + ["--format", fmt]
        return self._run(args)

    def emu_set_time(
        self,
        timestamp: str,
        utc: bool = False,
        emulator: Optional[str] = None,
        vnc: Optional[bool] = None,
    ) -> Dict[str, Any]:
        args = ["emu-set-time"] + self._target_flags(emulator=emulator, vnc=vnc)
        if utc:
            args.append("--utc")
        args.append(str(timestamp))
        return self._run(args)

    def emu_set_timeline_quick_view(
        self,
        enabled: bool = True,
        emulator: Optional[str] = None,
        vnc: Optional[bool] = None,
    ) -> Dict[str, Any]:
        state = "on" if enabled else "off"
        args = ["emu-set-timeline-quick-view"] + self._target_flags(emulator=emulator, vnc=vnc) + [state]
        return self._run(args)

    def emu_set_content_size(
        self,
        size: str = "medium",
        emulator: Optional[str] = None,
        vnc: Optional[bool] = None,
    ) -> Dict[str, Any]:
        sz = size.strip().lower()
        if sz not in ("small", "medium", "large", "x-large"):
            raise ValueError("size must be one of: small, medium, large, x-large")
        args = ["emu-set-content-size"] + self._target_flags(emulator=emulator, vnc=vnc) + [sz]
        return self._run(args)

    def emu_app_config(
        self,
        file_path: Optional[str] = None,
        emulator: Optional[str] = None,
        vnc: Optional[bool] = None,
    ) -> Dict[str, Any]:
        args = ["emu-app-config"] + self._target_flags(emulator=emulator, vnc=vnc)
        if file_path:
            args.extend(["--file", self._translate_path(file_path) or file_path])
        return self._run(args)

    def emu_permission(
        self,
        permission: str,
        grant: bool = True,
        emulator: Optional[str] = None,
        vnc: Optional[bool] = None,
    ) -> Dict[str, Any]:
        args = (
            ["emu-permission"]
            + self._target_flags(emulator=emulator, vnc=vnc)
            + [permission, "--grant" if grant else "--deny"]
        )
        return self._run(args)

    def send_app_message(
        self,
        int_fields: Optional[Dict[str, int]] = None,
        uint_fields: Optional[Dict[str, int]] = None,
        string_fields: Optional[Dict[str, str]] = None,
        bytes_fields: Optional[Dict[str, str]] = None,
        app_uuid: Optional[str] = None,
        emulator: Optional[str] = None,
        phone_ip: Optional[str] = None,
        vnc: Optional[bool] = None,
    ) -> Dict[str, Any]:
        args = ["send-app-message"] + self._target_flags(emulator=emulator, phone_ip=phone_ip, vnc=vnc)
        if int_fields:
            args.append("--int")
            args.extend(f"{k}={v}" for k, v in int_fields.items())
        if uint_fields:
            args.append("--uint")
            args.extend(f"{k}={v}" for k, v in uint_fields.items())
        if string_fields:
            args.append("--string")
            args.extend(f"{k}={v}" for k, v in string_fields.items())
        if bytes_fields:
            args.append("--bytes")
            args.extend(f"{k}={v}" for k, v in bytes_fields.items())
        if app_uuid:
            args.extend(["--app-uuid", app_uuid])
        return self._run(args)

    def insert_pin(
        self,
        file_path: Optional[str] = None,
        pin_json: Optional[Union[str, Dict[str, Any]]] = None,
        pin_id: Optional[str] = None,
        app_uuid: Optional[str] = None,
        emulator: Optional[str] = None,
        vnc: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """Insert a timeline pin from a JSON file path or inline `pin_json` (piped via `-`)."""
        stdin_text: Optional[str] = None
        if file_path:
            target = self._translate_path(file_path) or file_path
        elif pin_json is not None:
            target = "-"
            stdin_text = pin_json if isinstance(pin_json, str) else json.dumps(pin_json)
        else:
            raise ValueError("Either file_path or pin_json is required for insert_pin.")

        args = ["insert-pin"] + self._target_flags(emulator=emulator, vnc=vnc) + [target]
        if pin_id:
            args.extend(["--id", pin_id])
        if app_uuid:
            args.extend(["--app-uuid", app_uuid])
        return self._run(args, stdin_text=stdin_text)

    def delete_pin(
        self,
        pin_id: str,
        emulator: Optional[str] = None,
        vnc: Optional[bool] = None,
    ) -> Dict[str, Any]:
        args = ["delete-pin"] + self._target_flags(emulator=emulator, vnc=vnc) + ["--id", pin_id]
        return self._run(args)

    # ------------------------------------------------------------------
    # Bundled Offline Documentation & Setup Guide
    # ------------------------------------------------------------------

    @staticmethod
    def get_setup_guide(readme_path: Optional[Path] = None) -> Dict[str, Any]:
        """Read the pebble_mcp setup and prerequisites guide (README.md) for users and LLMs."""
        target = readme_path or README_PATH
        if not target.exists():
            return {"success": False, "error": f"Setup guide not found at {target}"}
        return {
            "success": True,
            "path": str(target),
            "content": target.read_text(encoding="utf-8", errors="replace"),
        }

    @staticmethod
    def search_local_docs(
        query: str,
        max_matches: int = 5,
        docs_path: Optional[Path] = None,
    ) -> Dict[str, Any]:
        """Searches pebble_mcp/data/pebble-llms-full.txt for matching sections/snippets."""
        path = docs_path or DOCS_PATH
        if not path.exists():
            return {"success": False, "error": f"Local Pebble docs not found at {path}"}
        q_low = query.strip().lower()
        matches: List[Dict[str, Any]] = []
        current_heading = "Pebble Developer Documentation"

        with path.open("r", encoding="utf-8", errors="replace") as fh:
            for lineno, line in enumerate(fh, start=1):
                if line.startswith("#"):
                    current_heading = line.strip("# \r\n")
                if q_low in line.lower():
                    matches.append({
                        "line": lineno,
                        "heading": current_heading,
                        "snippet": line.strip()[:220],
                    })
                    if len(matches) >= max_matches:
                        break
        return {"success": True, "query": query, "count": len(matches), "matches": matches}

    @staticmethod
    def read_doc_section(
        heading_query: str,
        max_lines: int = 80,
        docs_path: Optional[Path] = None,
    ) -> Dict[str, Any]:
        """Reads up to `max_lines` from the first section heading matching `heading_query`."""
        path = docs_path or DOCS_PATH
        if not path.exists():
            return {"success": False, "error": f"Local Pebble docs not found at {path}"}
        q_low = heading_query.strip().lower()
        collected: List[str] = []
        capturing = False
        matched_heading = None

        with path.open("r", encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if not capturing and line.startswith("#") and q_low in line.lower():
                    capturing = True
                    matched_heading = line.strip("# \r\n")
                if capturing:
                    collected.append(line.rstrip("\r\n"))
                    if len(collected) >= max_lines:
                        break
        if not capturing:
            return {"success": False, "query": heading_query, "error": "Heading not found"}
        return {
            "success": True,
            "heading": matched_heading,
            "line_count": len(collected),
            "content": "\n".join(collected),
        }

    @staticmethod
    def list_guides(guides_dir: Optional[Path] = None) -> List[Dict[str, Any]]:
        """Lists curated Markdown guides in pebble_mcp/guides/."""
        gdir = guides_dir or GUIDES_DIR
        if not gdir.exists():
            return []
        return [
            {"slug": p.stem, "file": p.name, "bytes": p.stat().st_size}
            for p in sorted(gdir.glob("*.md"))
        ]

    @staticmethod
    def get_guide(slug: str, max_lines: int = 200, guides_dir: Optional[Path] = None) -> Dict[str, Any]:
        """Reads a curated Markdown guide by slug (e.g. 'index', 'ui_and_graphics')."""
        gdir = guides_dir or GUIDES_DIR
        safe_slug = Path(slug).name.removesuffix(".md")
        target = gdir / f"{safe_slug}.md"
        if not target.exists():
            return {"success": False, "error": f"Guide '{safe_slug}' not found"}
        lines = target.read_text(encoding="utf-8", errors="replace").splitlines()
        excerpt = lines[:max_lines] if max_lines > 0 else lines
        return {
            "success": True,
            "slug": safe_slug,
            "total_lines": len(lines),
            "truncated": len(lines) > len(excerpt),
            "content": "\n".join(excerpt),
        }

    @staticmethod
    def search_guides(query: str, max_matches: int = 10, guides_dir: Optional[Path] = None) -> Dict[str, Any]:
        """Searches across all curated Markdown guides in pebble_mcp/guides/."""
        gdir = guides_dir or GUIDES_DIR
        q_low = query.strip().lower()
        matches: List[Dict[str, Any]] = []
        for md_file in sorted(gdir.glob("*.md")):
            if md_file.stem == "index":
                continue
            current_heading = md_file.stem
            with md_file.open("r", encoding="utf-8", errors="replace") as fh:
                for lineno, line in enumerate(fh, start=1):
                    if line.startswith("#"):
                        current_heading = line.strip("# \r\n")
                    if q_low in line.lower():
                        matches.append({
                            "guide": md_file.stem,
                            "line": lineno,
                            "heading": current_heading,
                            "snippet": line.strip()[:220],
                        })
                        if len(matches) >= max_matches:
                            return {"success": True, "query": query, "count": len(matches), "matches": matches}
        return {"success": True, "query": query, "count": len(matches), "matches": matches}


def dispatch_pebble_tool(tool_name: str, args: Dict[str, Any], manager: Optional[PebbleManager] = None) -> Any:
    """Unified dispatcher for all Pebble SDK, emulator, timeline, and local guide tools."""
    pm = manager or PebbleManager()

    if tool_name == "pebble_health":
        return pm.health()

    if tool_name == "pebble_setup_guide":
        return PebbleManager.get_setup_guide()

    if tool_name == "pebble_doctor":
        res = pm.doctor(project_dir=args.get("project_dir") or None)
        res["supported_platforms"] = list(PEBBLE_PLATFORMS)
        return res

    if tool_name == "pebble_sdk":
        return pm.sdk(
            action=str(args.get("action") or "list"),
            version=args.get("version") or None,
            channel=args.get("channel") or None,
            platform=args.get("platform") or None,
            keep_data=bool(args.get("keep_data", False)),
        )

    if tool_name == "pebble_new_project":
        return pm.new_project(
            name=str(args.get("name") or "my_pebble_app"),
            template=str(args.get("template") or "simple"),
            project_type=str(args.get("project_type") or "watchface"),
            simple=args.get("simple"),
            javascript=bool(args.get("javascript", False)),
            worker=bool(args.get("worker", False)),
            ai=bool(args.get("ai", False)),
            sdk=args.get("sdk") or None,
            cwd=args.get("cwd") or None,
        )

    if tool_name == "pebble_build":
        action = str(args.get("action") or "build").lower()
        pdir = args.get("project_dir") or "."
        if action == "clean":
            return pm.clean(project_dir=pdir)
        if action == "analyze_size":
            return pm.analyze_size(
                project_dir=pdir,
                elf_path=args.get("elf_path") or None,
                summary=bool(args.get("summary", False)),
                verbose=bool(args.get("verbose", False)),
            )
        return pm.build(project_dir=pdir, debug=bool(args.get("debug", False)))

    if tool_name == "pebble_package_install":
        return pm.package_install(
            package_name=str(args.get("package_name") or "@rebble/clay"),
            project_dir=args.get("project_dir") or ".",
        )

    if tool_name == "pebble_install":
        return pm.install(
            project_dir=args.get("project_dir") or ".",
            emulator=args.get("emulator") or None,
            phone_ip=args.get("phone_ip") or None,
            cloudpebble=bool(args.get("cloudpebble", False)),
            pbw_path=args.get("pbw_path") or None,
            vnc=args.get("vnc"),
            sunlight=bool(args.get("sunlight", False)),
            force=bool(args.get("force", False)),
            throttle=args.get("throttle"),
            sdk=args.get("sdk") or None,
        )

    if tool_name == "pebble_kill":
        return pm.kill(force=bool(args.get("force", False)))

    if tool_name == "pebble_wipe":
        return pm.wipe(everything=bool(args.get("everything", False)))

    if tool_name == "pebble_ping":
        return pm.ping(
            emulator=args.get("emulator") or None,
            phone_ip=args.get("phone_ip") or None,
            cloudpebble=bool(args.get("cloudpebble", False)),
            vnc=args.get("vnc"),
        )

    if tool_name == "pebble_screenshot":
        return pm.screenshot(
            output_path=args.get("output_path") or None,
            emulator=args.get("emulator") or None,
            phone_ip=args.get("phone_ip") or None,
            cloudpebble=bool(args.get("cloudpebble", False)),
            no_open=bool(args.get("no_open", True)),
            no_correction=bool(args.get("no_correction", False)),
            all_platforms=bool(args.get("all_platforms", False)),
            gif_all_platforms=bool(args.get("gif_all_platforms", False)),
            gif_fps=args.get("gif_fps"),
            vnc=args.get("vnc"),
            project_dir=args.get("project_dir") or None,
        )

    if tool_name == "pebble_logs":
        return pm.logs(
            emulator=args.get("emulator") or None,
            phone_ip=args.get("phone_ip") or None,
            cloudpebble=bool(args.get("cloudpebble", False)),
            timeout_seconds=float(args.get("timeout_seconds", 5.0)),
            color=bool(args.get("color", False)),
            vnc=args.get("vnc"),
        )

    if tool_name == "pebble_emulator":
        action = str(args.get("action") or "battery").lower()
        emu = args.get("emulator") or None
        vnc = args.get("vnc")
        if action == "battery":
            return pm.emu_battery(
                percent=int(args.get("percent", 80)),
                charging=bool(args.get("charging", False)),
                emulator=emu,
                vnc=vnc,
            )
        if action == "bt_connection":
            return pm.emu_bt_connection(connected=bool(args.get("connected", True)), emulator=emu, vnc=vnc)
        if action == "button":
            return pm.emu_button(
                button=args.get("button") or "select",
                action=str(args.get("button_action") or "click"),
                emulator=emu,
                duration=args.get("duration"),
                repeat=args.get("repeat"),
                interval=args.get("interval"),
                vnc=vnc,
            )
        if action == "accel":
            return pm.emu_accel(
                direction=str(args.get("direction") or "none"),
                file_path=args.get("file_path") or None,
                emulator=emu,
                vnc=vnc,
            )
        if action == "tap":
            return pm.emu_tap(
                direction=args.get("direction", "z+"),
                axis=args.get("axis") or None,
                emulator=emu,
                vnc=vnc,
            )
        if action == "compass":
            return pm.emu_compass(
                heading=int(args.get("heading", 0)),
                calibration=args.get("calibration") or None,
                emulator=emu,
                vnc=vnc,
            )
        if action == "time_format":
            return pm.emu_time_format(time_format=str(args.get("time_format") or "24h"), emulator=emu, vnc=vnc)
        if action == "set_time":
            return pm.emu_set_time(
                timestamp=str(args.get("timestamp") or "12:00:00"),
                utc=bool(args.get("utc", False)),
                emulator=emu,
                vnc=vnc,
            )
        if action == "timeline_quick_view":
            return pm.emu_set_timeline_quick_view(enabled=bool(args.get("enabled", True)), emulator=emu, vnc=vnc)
        if action == "content_size":
            return pm.emu_set_content_size(size=str(args.get("size") or "medium"), emulator=emu, vnc=vnc)
        if action == "app_config":
            return pm.emu_app_config(file_path=args.get("file_path") or None, emulator=emu, vnc=vnc)
        if action == "permission":
            return pm.emu_permission(
                permission=str(args.get("permission") or "WatchMicrophone"),
                grant=bool(args.get("grant", True)),
                emulator=emu,
                vnc=vnc,
            )
        if action == "kill":
            return pm.kill(force=bool(args.get("force", False)))
        if action == "wipe":
            return pm.wipe(everything=bool(args.get("everything", False)))
        raise ValueError(f"Unknown pebble_emulator action: {action}")

    if tool_name == "pebble_send_app_message":
        return pm.send_app_message(
            int_fields=args.get("int_fields") or None,
            uint_fields=args.get("uint_fields") or None,
            string_fields=args.get("string_fields") or None,
            bytes_fields=args.get("bytes_fields") or None,
            app_uuid=args.get("app_uuid") or None,
            emulator=args.get("emulator") or None,
            phone_ip=args.get("phone_ip") or None,
            vnc=args.get("vnc"),
        )

    if tool_name == "pebble_timeline_pin":
        action = str(args.get("action") or "insert").lower()
        emu = args.get("emulator") or None
        vnc = args.get("vnc")
        pin_id = str(args.get("pin_id") or "pebble-pin-1")
        if action == "delete":
            return pm.delete_pin(pin_id=pin_id, emulator=emu, vnc=vnc)
        pin_json = args.get("pin_json")
        file_path = args.get("file_path") or None
        if pin_json is None and not file_path:
            pin_json = {
                "id": pin_id,
                "time": str(args.get("time") or "2026-12-14T12:00:00Z"),
                "layout": {"type": "genericPin", "title": str(args.get("title") or "Pebble Pin")},
            }
        return pm.insert_pin(
            file_path=file_path,
            pin_json=pin_json,
            pin_id=pin_id,
            app_uuid=args.get("app_uuid") or None,
            emulator=emu,
            vnc=vnc,
        )

    if tool_name == "pebble_search_docs":
        return PebbleManager.search_local_docs(
            query=str(args.get("query") or "AppMessage"),
            max_matches=int(args.get("max_matches", 5)),
        )

    if tool_name == "pebble_read_doc_section":
        return PebbleManager.read_doc_section(
            heading_query=str(args.get("heading_query") or "AppMessage"),
            max_lines=int(args.get("max_lines", 80)),
        )

    if tool_name == "pebble_guides":
        action = str(args.get("action") or "list").lower()
        if action == "get":
            return PebbleManager.get_guide(
                slug=str(args.get("slug") or "index"),
                max_lines=int(args.get("max_lines", 200)),
            )
        if action == "search":
            return PebbleManager.search_guides(
                query=str(args.get("query") or "AppMessage"),
                max_matches=int(args.get("max_matches", 10)),
            )
        return {"guides": PebbleManager.list_guides(), "supported_platforms": list(PEBBLE_PLATFORMS)}

    raise ValueError(f"Unknown Pebble tool: {tool_name}")
