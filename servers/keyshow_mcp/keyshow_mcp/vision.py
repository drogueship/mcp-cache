"""Screen & Webcam Capture + Visual Change Watcher for KeyShow MCP.

Zero-dependency Windows vision engine with automatic acceleration when optional
packages (Pillow, OpenCV, ffmpeg) or OBS Studio are available:
  - Screen Capture: Win32 GDI BitBlt + GetDIBits + fast pure-Python PNG encoder
    (supports full monitor, multi-monitor enumeration, custom regions, or specific windows)
  - Webcam Capture:
      1. OBS Studio source capture (`GetSourceScreenshot`) — works even while OBS holds
         exclusive DirectShow access to your webcam!
      2. OpenCV (`cv2.VideoCapture`) if installed
      3. `ffmpeg` DirectShow capture if on PATH
      4. Pure Win32 VFW (`avicap32.dll`) DIB capture fallback
  - VisualWatcher: background polling thread with frame-diff motion/scene-change detection
"""

from __future__ import annotations

import base64
from collections import deque
import ctypes
from ctypes import wintypes
from dataclasses import dataclass
from io import BytesIO
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import tempfile
import threading
import time
from typing import Any, Callable
import zlib

user32 = ctypes.WinDLL("user32", use_last_error=True)
gdi32 = ctypes.WinDLL("gdi32", use_last_error=True)

# Enable Per-Monitor-V2 DPI awareness so screen capture coordinates match real pixels
try:
    user32.SetProcessDpiAwarenessContext.argtypes = [ctypes.c_void_p]
    user32.SetProcessDpiAwarenessContext.restype = wintypes.BOOL
    user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
except Exception:
    try:
        user32.SetProcessDPIAware()
    except Exception:
        pass

SM_XVIRTUALSCREEN = 76
SM_YVIRTUALSCREEN = 77
SM_CXVIRTUALSCREEN = 78
SM_CYVIRTUALSCREEN = 79
SM_CXSCREEN = 0
SM_CYSCREEN = 1

SRCCOPY = 0x00CC0020
CAPTUREBLT = 0x40000000
DIB_RGB_COLORS = 0
BI_RGB = 0


class RECT(ctypes.Structure):
    _fields_ = [
        ("left", wintypes.LONG),
        ("top", wintypes.LONG),
        ("right", wintypes.LONG),
        ("bottom", wintypes.LONG),
    ]


class MONITORINFOEXW(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.DWORD),
        ("rcMonitor", RECT),
        ("rcWork", RECT),
        ("dwFlags", wintypes.DWORD),
        ("szDevice", wintypes.WCHAR * 32),
    ]


class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [
        ("biSize", wintypes.DWORD),
        ("biWidth", wintypes.LONG),
        ("biHeight", wintypes.LONG),
        ("biPlanes", wintypes.WORD),
        ("biBitCount", wintypes.WORD),
        ("biCompression", wintypes.DWORD),
        ("biSizeImage", wintypes.DWORD),
        ("biXPelsPerMeter", wintypes.LONG),
        ("biYPelsPerMeter", wintypes.LONG),
        ("biClrUsed", wintypes.DWORD),
        ("biClrImportant", wintypes.DWORD),
    ]


class BITMAPINFO(ctypes.Structure):
    _fields_ = [
        ("bmiHeader", BITMAPINFOHEADER),
        ("bmiColors", wintypes.DWORD * 3),
    ]


MONITORENUMPROC = ctypes.WINFUNCTYPE(
    wintypes.BOOL, wintypes.HMONITOR, wintypes.HDC, ctypes.POINTER(RECT), wintypes.LPARAM
)
WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

user32.GetDC.argtypes = [wintypes.HWND]
user32.GetDC.restype = wintypes.HDC
user32.ReleaseDC.argtypes = [wintypes.HWND, wintypes.HDC]
user32.ReleaseDC.restype = ctypes.c_int
user32.GetSystemMetrics.argtypes = [ctypes.c_int]
user32.GetSystemMetrics.restype = ctypes.c_int
user32.EnumDisplayMonitors.argtypes = [wintypes.HDC, ctypes.c_void_p, MONITORENUMPROC, wintypes.LPARAM]
user32.EnumDisplayMonitors.restype = wintypes.BOOL
user32.GetMonitorInfoW.argtypes = [wintypes.HMONITOR, ctypes.POINTER(MONITORINFOEXW)]
user32.GetMonitorInfoW.restype = wintypes.BOOL
user32.EnumWindows.argtypes = [WNDENUMPROC, wintypes.LPARAM]
user32.EnumWindows.restype = wintypes.BOOL
user32.IsWindowVisible.argtypes = [wintypes.HWND]
user32.IsWindowVisible.restype = wintypes.BOOL
user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
user32.GetWindowTextLengthW.restype = ctypes.c_int
user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
user32.GetWindowTextW.restype = ctypes.c_int
user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(RECT)]
user32.GetWindowRect.restype = wintypes.BOOL

gdi32.CreateCompatibleDC.argtypes = [wintypes.HDC]
gdi32.CreateCompatibleDC.restype = wintypes.HDC
gdi32.CreateCompatibleBitmap.argtypes = [wintypes.HDC, ctypes.c_int, ctypes.c_int]
gdi32.CreateCompatibleBitmap.restype = wintypes.HBITMAP
gdi32.SelectObject.argtypes = [wintypes.HDC, wintypes.HGDIOBJ]
gdi32.SelectObject.restype = wintypes.HGDIOBJ
gdi32.BitBlt.argtypes = [
    wintypes.HDC, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
    wintypes.HDC, ctypes.c_int, ctypes.c_int, wintypes.DWORD,
]
gdi32.BitBlt.restype = wintypes.BOOL
gdi32.GetDIBits.argtypes = [
    wintypes.HDC, wintypes.HBITMAP, wintypes.UINT, wintypes.UINT,
    ctypes.c_void_p, ctypes.POINTER(BITMAPINFO), wintypes.UINT,
]
gdi32.GetDIBits.restype = ctypes.c_int
gdi32.DeleteObject.argtypes = [wintypes.HGDIOBJ]
gdi32.DeleteObject.restype = wintypes.BOOL
gdi32.DeleteDC.argtypes = [wintypes.HDC]
gdi32.DeleteDC.restype = wintypes.BOOL


# ----------------------------------------------------------------------
# Pure-Python Image Encoding, Resizing, BMP Parsing & Frame Diffing
# ----------------------------------------------------------------------

def _png_chunk(chunk_type: bytes, data: bytes) -> bytes:
    crc = zlib.crc32(chunk_type + data) & 0xFFFFFFFF
    return struct.pack("!I", len(data)) + chunk_type + data + struct.pack("!I", crc)


def encode_rgb_to_png(rgb: bytes, width: int, height: int, compress_level: int = 1) -> bytes:
    """Encode raw 24-bit RGB bytes into a standard PNG image with zero external deps."""
    if width <= 0 or height <= 0:
        raise ValueError("Image dimensions must be positive.")
    expected = width * height * 3
    if len(rgb) != expected:
        raise ValueError(f"Expected {expected} RGB bytes for {width}x{height}, got {len(rgb)}.")

    stride = width * 3
    raw = bytearray((stride + 1) * height)
    mv = memoryview(rgb)
    for y in range(height):
        dst = y * (stride + 1)
        raw[dst] = 0  # Filter type 0 (None)
        raw[dst + 1 : dst + 1 + stride] = mv[y * stride : (y + 1) * stride]

    ihdr = struct.pack("!IIBBBBB", width, height, 8, 2, 0, 0, 0)  # 8-bit Truecolor RGB
    idat = zlib.compress(bytes(raw), level=compress_level)
    return (
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", ihdr)
        + _png_chunk(b"IDAT", idat)
        + _png_chunk(b"IEND", b"")
    )


def bgra_to_rgb(bgra: bytes, width: int, height: int) -> bytes:
    """Convert tightly packed 32-bit BGRA buffer into 24-bit RGB using fast slice assignment."""
    n_px = width * height
    rgb = bytearray(n_px * 3)
    rgb[0::3] = bgra[2::4]
    rgb[1::3] = bgra[1::4]
    rgb[2::3] = bgra[0::4]
    return bytes(rgb)


def resize_rgb_nearest(
    rgb: bytes,
    width: int,
    height: int,
    new_w: int,
    new_h: int,
) -> bytes:
    """Fast pure-Python nearest-neighbor resize on 24-bit RGB buffer."""
    if new_w == width and new_h == height:
        return rgb
    out = bytearray(new_w * new_h * 3)
    x_map = [int(x * width / new_w) * 3 for x in range(new_w)]
    src_stride = width * 3
    dst_stride = new_w * 3
    for y in range(new_h):
        sy = int(y * height / new_h)
        row_off = sy * src_stride
        dst_off = y * dst_stride
        for i, sx3 in enumerate(x_map):
            s = row_off + sx3
            d = dst_off + i * 3
            out[d : d + 3] = rgb[s : s + 3]
    return bytes(out)


def decode_bmp_to_rgb(bmp_bytes: bytes) -> tuple[bytes, int, int]:
    """Decode uncompressed 24-bit or 32-bit Windows BMP/DIB bytes into top-down RGB."""
    if len(bmp_bytes) < 54 or bmp_bytes[:2] != b"BM":
        raise ValueError("Invalid BMP header.")
    pixel_offset = struct.unpack_from("<I", bmp_bytes, 10)[0]
    width, raw_height = struct.unpack_from("<ii", bmp_bytes, 18)
    bpp = struct.unpack_from("<H", bmp_bytes, 28)[0]
    height = abs(raw_height)
    top_down = raw_height < 0
    if bpp not in (24, 32):
        raise ValueError(f"Unsupported BMP bit depth: {bpp}")

    bytes_per_px = bpp // 8
    row_stride = ((width * bytes_per_px + 3) // 4) * 4
    rgb = bytearray(width * height * 3)
    for y in range(height):
        src_y = y if top_down else (height - 1 - y)
        row_start = pixel_offset + src_y * row_stride
        row = bmp_bytes[row_start : row_start + width * bytes_per_px]
        dst = y * width * 3
        if bpp == 24:
            rgb[dst : dst + width * 3 : 3] = row[2::3]
            rgb[dst + 1 : dst + width * 3 : 3] = row[1::3]
            rgb[dst + 2 : dst + width * 3 : 3] = row[0::3]
        else:
            rgb[dst : dst + width * 3 : 3] = row[2::4]
            rgb[dst + 1 : dst + width * 3 : 3] = row[1::4]
            rgb[dst + 2 : dst + width * 3 : 3] = row[0::4]
    return bytes(rgb), width, height


def encode_rgb_best(
    rgb: bytes,
    width: int,
    height: int,
    max_dim: int | None = 1280,
    image_format: str = "png",
    quality: int = 85,
) -> tuple[bytes, int, int, str]:
    """Resize if needed and encode RGB into PNG or JPEG (uses Pillow if installed)."""
    fmt = image_format.lower()
    if fmt == "jpg":
        fmt = "jpeg"

    target_w, target_h = width, height
    if max_dim and max(width, height) > max_dim:
        scale = max_dim / float(max(width, height))
        target_w = max(1, int(round(width * scale)))
        target_h = max(1, int(round(height * scale)))

    try:
        from PIL import Image as PILImage  # type: ignore

        img = PILImage.frombytes("RGB", (width, height), rgb)
        if (target_w, target_h) != (width, height):
            img = img.resize((target_w, target_h), PILImage.Resampling.LANCZOS)
        bio = BytesIO()
        if fmt == "jpeg":
            img.save(bio, format="JPEG", quality=int(quality))
            return bio.getvalue(), target_w, target_h, "image/jpeg"
        img.save(bio, format="PNG", optimize=False)
        return bio.getvalue(), target_w, target_h, "image/png"
    except ImportError:
        resized = resize_rgb_nearest(rgb, width, height, target_w, target_h)
        png = encode_rgb_to_png(resized, target_w, target_h)
        return png, target_w, target_h, "image/png"


def make_fingerprint_rgb(rgb: bytes, width: int, height: int, thumb_w: int = 64, thumb_h: int = 36) -> bytes:
    """Create a tiny RGB thumbnail for fast O(1) visual change / motion scoring."""
    return resize_rgb_nearest(rgb, width, height, thumb_w, thumb_h)


def compute_frame_diff(fp_a: bytes, fp_b: bytes, pixel_threshold: int = 18) -> dict[str, float]:
    """Compute normalized mean absolute difference and changed-pixel fraction between two RGB thumbnails."""
    if not fp_a or len(fp_a) != len(fp_b):
        return {"score": 1.0, "changed_ratio": 1.0}
    total_diff = 0
    changed_px = 0
    n_px = len(fp_a) // 3
    for i in range(0, len(fp_a), 3):
        dr = abs(fp_a[i] - fp_b[i])
        dg = abs(fp_a[i + 1] - fp_b[i + 1])
        db = abs(fp_a[i + 2] - fp_b[i + 2])
        px_diff = (dr + dg + db) / 3.0
        total_diff += px_diff
        if px_diff >= pixel_threshold:
            changed_px += 1
    mean_norm = (total_diff / max(1, n_px)) / 255.0
    return {
        "score": round(mean_norm, 4),
        "changed_ratio": round(changed_px / max(1, n_px), 4),
    }


# ----------------------------------------------------------------------
# Monitors & Windows Enumeration
# ----------------------------------------------------------------------

def list_monitors() -> list[dict[str, Any]]:
    """Enumerate all connected Windows monitors with physical pixel bounds."""
    monitors: list[dict[str, Any]] = []

    def _cb(hmon, _hdc, _lprc, _data) -> bool:
        info = MONITORINFOEXW()
        info.cbSize = ctypes.sizeof(MONITORINFOEXW)
        if user32.GetMonitorInfoW(hmon, ctypes.byref(info)):
            r = info.rcMonitor
            monitors.append(
                {
                    "index": len(monitors),
                    "device": info.szDevice,
                    "primary": bool(info.dwFlags & 1),
                    "x": int(r.left),
                    "y": int(r.top),
                    "width": int(r.right - r.left),
                    "height": int(r.bottom - r.top),
                }
            )
        return True

    cb_ref = MONITORENUMPROC(_cb)
    user32.EnumDisplayMonitors(None, None, cb_ref, 0)
    if not monitors:
        monitors.append(
            {
                "index": 0,
                "device": "PRIMARY",
                "primary": True,
                "x": 0,
                "y": 0,
                "width": int(user32.GetSystemMetrics(SM_CXSCREEN) or 1920),
                "height": int(user32.GetSystemMetrics(SM_CYSCREEN) or 1080),
            }
        )
    return monitors


def list_windows(filter_text: str = "", limit: int = 60) -> list[dict[str, Any]]:
    """List visible top-level windows with titles and screen rectangles."""
    needle = filter_text.strip().lower()
    results: list[dict[str, Any]] = []

    def _cb(hwnd, _lparam) -> bool:
        if not user32.IsWindowVisible(hwnd):
            return True
        length = user32.GetWindowTextLengthW(hwnd)
        if length <= 0:
            return True
        buf = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buf, length + 1)
        title = buf.value.strip()
        if not title:
            return True
        if needle and needle not in title.lower():
            return True
        rc = RECT()
        rect = None
        if user32.GetWindowRect(hwnd, ctypes.byref(rc)):
            w = int(rc.right - rc.left)
            h = int(rc.bottom - rc.top)
            if w <= 0 or h <= 0:
                return True
            rect = {"x": int(rc.left), "y": int(rc.top), "width": w, "height": h}
        results.append({"hwnd": int(hwnd), "title": title, "rect": rect})
        return len(results) < limit

    cb_ref = WNDENUMPROC(_cb)
    user32.EnumWindows(cb_ref, 0)
    return results


# ----------------------------------------------------------------------
# Screen Capture (Win32 GDI)
# ----------------------------------------------------------------------

def capture_screen_rgb(
    x: int,
    y: int,
    width: int,
    height: int,
) -> bytes:
    """Capture a screen rectangle via Win32 GDI BitBlt and return 24-bit RGB bytes."""
    if width <= 0 or height <= 0:
        raise ValueError(f"Invalid capture dimensions: {width}x{height}")

    hdc_screen = user32.GetDC(None)
    if not hdc_screen:
        raise RuntimeError("Win32 GetDC(NULL) failed.")

    hdc_mem = None
    hbmp = None
    old_obj = None
    try:
        hdc_mem = gdi32.CreateCompatibleDC(hdc_screen)
        if not hdc_mem:
            raise RuntimeError("CreateCompatibleDC failed.")
        hbmp = gdi32.CreateCompatibleBitmap(hdc_screen, width, height)
        if not hbmp:
            raise RuntimeError("CreateCompatibleBitmap failed.")
        old_obj = gdi32.SelectObject(hdc_mem, hbmp)

        ok = gdi32.BitBlt(hdc_mem, 0, 0, width, height, hdc_screen, x, y, SRCCOPY | CAPTUREBLT)
        if not ok:
            ok = gdi32.BitBlt(hdc_mem, 0, 0, width, height, hdc_screen, x, y, SRCCOPY)
        if not ok:
            raise RuntimeError("Win32 BitBlt screen capture failed.")

        bmi = BITMAPINFO()
        bmi.bmiHeader.biSize = ctypes.sizeof(BITMAPINFOHEADER)
        bmi.bmiHeader.biWidth = width
        bmi.bmiHeader.biHeight = -height  # top-down DIB
        bmi.bmiHeader.biPlanes = 1
        bmi.bmiHeader.biBitCount = 32
        bmi.bmiHeader.biCompression = BI_RGB

        buf_size = width * height * 4
        bgra_buf = (ctypes.c_ubyte * buf_size)()
        lines = gdi32.GetDIBits(hdc_mem, hbmp, 0, height, bgra_buf, ctypes.byref(bmi), DIB_RGB_COLORS)
        if lines == 0:
            raise RuntimeError("Win32 GetDIBits failed.")

        return bgra_to_rgb(bytes(bgra_buf), width, height)
    finally:
        if old_obj and hdc_mem:
            gdi32.SelectObject(hdc_mem, old_obj)
        if hbmp:
            gdi32.DeleteObject(hbmp)
        if hdc_mem:
            gdi32.DeleteDC(hdc_mem)
        user32.ReleaseDC(None, hdc_screen)


# ----------------------------------------------------------------------
# Webcam Capture (OBS / OpenCV / ffmpeg / Win32 VFW)
# ----------------------------------------------------------------------

def _list_vfw_webcams() -> list[dict[str, Any]]:
    devices: list[dict[str, Any]] = []
    try:
        avicap32 = ctypes.WinDLL("avicap32")
        avicap32.capGetDriverDescriptionW.argtypes = [
            wintypes.UINT, wintypes.LPWSTR, ctypes.c_int, wintypes.LPWSTR, ctypes.c_int,
        ]
        avicap32.capGetDriverDescriptionW.restype = wintypes.BOOL
        for idx in range(10):
            name_buf = ctypes.create_unicode_buffer(128)
            ver_buf = ctypes.create_unicode_buffer(128)
            if avicap32.capGetDriverDescriptionW(idx, name_buf, 128, ver_buf, 128):
                devices.append({"index": idx, "name": name_buf.value, "version": ver_buf.value, "backend": "vfw"})
    except Exception:
        pass
    return devices


def _list_ffmpeg_dshow_webcams() -> list[dict[str, Any]]:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return []
    try:
        proc = subprocess.run(
            [ffmpeg, "-hide_banner", "-list_devices", "true", "-f", "dshow", "-i", "dummy"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        out = proc.stderr or ""
        devices: list[dict[str, Any]] = []
        in_video = False
        for line in out.splitlines():
            if "DirectShow video devices" in line:
                in_video = True
                continue
            if "DirectShow audio devices" in line:
                in_video = False
                continue
            m = re.search(r'"([^"]+)"\s*\(video\)', line)
            if m:
                devices.append({"index": len(devices), "name": m.group(1), "backend": "ffmpeg"})
            elif in_video:
                m2 = re.search(r'"([^"]+)"', line)
                if m2 and "Alternative name" not in line:
                    devices.append({"index": len(devices), "name": m2.group(1), "backend": "ffmpeg"})
        return devices
    except Exception:
        return []


def _capture_webcam_cv2(device_index: int) -> tuple[bytes, int, int]:
    import cv2  # type: ignore

    cap = cv2.VideoCapture(int(device_index), cv2.CAP_DSHOW)
    if not cap.isOpened():
        cap = cv2.VideoCapture(int(device_index))
    if not cap.isOpened():
        raise RuntimeError(f"OpenCV could not open webcam index {device_index}.")
    try:
        # Warm up 2 frames for auto-exposure
        frame = None
        for _ in range(3):
            ok, f = cap.read()
            if ok and f is not None:
                frame = f
        if frame is None:
            raise RuntimeError("OpenCV failed to read a frame from webcam.")
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w = rgb_frame.shape[:2]
        return rgb_frame.tobytes(), int(w), int(h)
    finally:
        cap.release()


def _capture_webcam_ffmpeg(device_name: str) -> bytes:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg is not on PATH.")
    proc = subprocess.run(
        [
            ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
            "-f", "dshow", "-i", f"video={device_name}",
            "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-",
        ],
        capture_output=True,
        timeout=10,
    )
    if proc.returncode != 0 or not proc.stdout:
        raise RuntimeError(f"ffmpeg webcam capture failed: {proc.stderr.decode('utf-8', errors='replace').strip()}")
    return proc.stdout


def _capture_webcam_vfw(device_index: int = 0) -> tuple[bytes, int, int]:
    """Pure Win32 avicap32 VFW single-frame DIB grab fallback."""
    WM_CAP_DRIVER_CONNECT = 0x040A
    WM_CAP_DRIVER_DISCONNECT = 0x040B
    WM_CAP_SAVEDIBW = 0x0419
    WM_CAP_GRAB_FRAME = 0x043C

    avicap32 = ctypes.WinDLL("avicap32", use_last_error=True)
    avicap32.capCreateCaptureWindowW.argtypes = [
        wintypes.LPCWSTR, wintypes.DWORD,
        ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
        wintypes.HWND, ctypes.c_int,
    ]
    avicap32.capCreateCaptureWindowW.restype = wintypes.HWND
    user32.SendMessageW.argtypes = [wintypes.HWND, wintypes.UINT, ctypes.c_size_t, ctypes.c_ssize_t]
    user32.SendMessageW.restype = ctypes.c_ssize_t

    hwnd = avicap32.capCreateCaptureWindowW("KeyShowCamCap", 0, 0, 0, 640, 480, None, 0)
    if not hwnd:
        raise RuntimeError("Win32 capCreateCaptureWindowW failed.")

    tmp_bmp = Path(tempfile.gettempdir()) / f"keyshow_vfw_{os.getpid()}_{int(time.time() * 1000)}.bmp"
    try:
        if not user32.SendMessageW(hwnd, WM_CAP_DRIVER_CONNECT, int(device_index), 0):
            raise RuntimeError(
                f"Win32 VFW could not connect to webcam {device_index}. "
                "If OBS Studio is open and using your webcam, capture it via OBS source instead!"
            )
        time.sleep(0.15)
        user32.SendMessageW(hwnd, WM_CAP_GRAB_FRAME, 0, 0)
        path_buf = ctypes.create_unicode_buffer(str(tmp_bmp))
        ok = user32.SendMessageW(hwnd, WM_CAP_SAVEDIBW, 0, ctypes.addressof(path_buf))
        if not ok or not tmp_bmp.exists():
            raise RuntimeError("Win32 VFW failed to save webcam DIB frame.")
        return decode_bmp_to_rgb(tmp_bmp.read_bytes())
    finally:
        try:
            user32.SendMessageW(hwnd, WM_CAP_DRIVER_DISCONNECT, 0, 0)
        except Exception:
            pass
        try:
            user32.DestroyWindow(hwnd)
        except Exception:
            pass
        try:
            if tmp_bmp.exists():
                tmp_bmp.unlink()
        except Exception:
            pass


# ----------------------------------------------------------------------
# Unified Vision Engine & Continuous Visual Watcher
# ----------------------------------------------------------------------

@dataclass
class CaptureResult:
    source: str
    backend: str
    width: int
    height: int
    mime_type: str
    image_bytes: bytes
    filepath: str | None
    timestamp: float
    fingerprint: bytes | None = None

    def to_metadata(self, include_base64: bool = False) -> dict[str, Any]:
        meta: dict[str, Any] = {
            "source": self.source,
            "backend": self.backend,
            "width": self.width,
            "height": self.height,
            "mime_type": self.mime_type,
            "size_bytes": len(self.image_bytes),
            "filepath": self.filepath,
            "timestamp": round(self.timestamp, 3),
        }
        if include_base64:
            meta["base64"] = base64.b64encode(self.image_bytes).decode("ascii")
        return meta


class VisionEngine:
    """Handles screen capture, webcam capture, and OBS source capture."""

    def __init__(self, captures_dir: Path | None = None) -> None:
        self.captures_dir = captures_dir or (Path(__file__).resolve().parent / "captures")
        self.captures_dir.mkdir(parents=True, exist_ok=True)

    def _save_image(self, data: bytes, prefix: str, mime_type: str, save_path: str | None = None) -> str:
        ext = "jpg" if "jpeg" in mime_type else "png"
        if save_path:
            out = Path(save_path)
            out.parent.mkdir(parents=True, exist_ok=True)
        else:
            ts = time.strftime("%Y%m%d_%H%M%S")
            ms = int((time.time() % 1) * 1000)
            out = self.captures_dir / f"{prefix}_{ts}_{ms:03d}.{ext}"
        out.write_bytes(data)
        return str(out)

    def capture_screen(
        self,
        monitor: int = 0,
        region: dict[str, int] | None = None,
        window_title: str | None = None,
        max_dim: int = 1280,
        image_format: str = "png",
        save: bool = True,
        save_path: str | None = None,
    ) -> CaptureResult:
        """Capture a monitor, screen region, or specific window."""
        label = f"monitor:{monitor}"
        if window_title:
            wins = list_windows(filter_text=window_title, limit=5)
            if not wins or not wins[0].get("rect"):
                raise ValueError(f"No visible window matching {window_title!r}.")
            r = wins[0]["rect"]
            x, y, w, h = r["x"], r["y"], r["width"], r["height"]
            label = f"window:{wins[0]['title']}"
        elif region:
            x = int(region["x"])
            y = int(region["y"])
            w = int(region["width"])
            h = int(region["height"])
            label = f"region:{x},{y},{w}x{h}"
        elif monitor == -1:
            x = int(user32.GetSystemMetrics(SM_XVIRTUALSCREEN))
            y = int(user32.GetSystemMetrics(SM_YVIRTUALSCREEN))
            w = int(user32.GetSystemMetrics(SM_CXVIRTUALSCREEN))
            h = int(user32.GetSystemMetrics(SM_CYVIRTUALSCREEN))
            label = "all_monitors"
        else:
            mons = list_monitors()
            idx = max(0, min(int(monitor), len(mons) - 1))
            m = mons[idx]
            x, y, w, h = m["x"], m["y"], m["width"], m["height"]
            label = f"monitor:{idx}"

        rgb = capture_screen_rgb(x, y, w, h)
        fp = make_fingerprint_rgb(rgb, w, h)
        encoded, out_w, out_h, mime = encode_rgb_best(rgb, w, h, max_dim=max_dim, image_format=image_format)
        path = self._save_image(encoded, "screen", mime, save_path) if (save or save_path) else None
        return CaptureResult(
            source=label,
            backend="win32_gdi",
            width=out_w,
            height=out_h,
            mime_type=mime,
            image_bytes=encoded,
            filepath=path,
            timestamp=time.time(),
            fingerprint=fp,
        )

    def list_webcams(self, obs_client: Any = None) -> dict[str, Any]:
        """Discover webcams across OBS sources, ffmpeg DirectShow, and Win32 VFW."""
        obs_cams: list[dict[str, Any]] = []
        if obs_client is not None and getattr(obs_client, "connected", False):
            try:
                obs_cams = obs_client.list_video_capture_sources()
            except Exception:
                obs_cams = []

        ffmpeg_cams = _list_ffmpeg_dshow_webcams()
        vfw_cams = _list_vfw_webcams()
        has_cv2 = False
        try:
            import cv2  # type: ignore # noqa: F401
            has_cv2 = True
        except ImportError:
            pass

        return {
            "obs_video_sources": obs_cams,
            "ffmpeg_dshow_devices": ffmpeg_cams,
            "vfw_devices": vfw_cams,
            "backends_available": {
                "obs": bool(obs_client is not None and getattr(obs_client, "connected", False)),
                "opencv": has_cv2,
                "ffmpeg": bool(shutil.which("ffmpeg")),
                "win32_vfw": True,
            },
        }

    def capture_webcam(
        self,
        device: int | str = 0,
        obs_source: str | None = None,
        obs_client: Any = None,
        backend: str = "auto",
        max_dim: int = 1280,
        image_format: str = "png",
        save: bool = True,
        save_path: str | None = None,
    ) -> CaptureResult:
        """Capture a live frame from a webcam via OBS source, OpenCV, ffmpeg, or Win32 VFW."""
        chosen = backend.lower()

        # 1. OBS Source screenshot (best when OBS is open because OBS locks the DirectShow camera!)
        if chosen in ("auto", "obs") and obs_client is not None and getattr(obs_client, "connected", False):
            src = obs_source
            if not src:
                cams = obs_client.list_video_capture_sources()
                if cams:
                    src = cams[0].get("inputName")
            if src:
                shot = obs_client.get_source_screenshot(
                    source_name=src,
                    image_format="png" if image_format.lower() == "png" else "jpg",
                    width=max_dim,
                )
                path = self._save_image(shot["bytes"], "webcam_obs", shot["mime_type"], save_path) if (save or save_path) else None
                return CaptureResult(
                    source=f"obs:{src}",
                    backend="obs_websocket",
                    width=max_dim,
                    height=0,
                    mime_type=shot["mime_type"],
                    image_bytes=shot["bytes"],
                    filepath=path,
                    timestamp=time.time(),
                    fingerprint=shot["bytes"][:4096],
                )
            elif chosen == "obs":
                raise RuntimeError("No OBS webcam/video capture source found; pass obs_source='YourCamSourceName'.")

        # 2. OpenCV DirectShow
        if chosen in ("auto", "opencv", "cv2"):
            try:
                dev_idx = int(device) if str(device).isdigit() else 0
                rgb, w, h = _capture_webcam_cv2(dev_idx)
                fp = make_fingerprint_rgb(rgb, w, h)
                encoded, out_w, out_h, mime = encode_rgb_best(rgb, w, h, max_dim=max_dim, image_format=image_format)
                path = self._save_image(encoded, "webcam", mime, save_path) if (save or save_path) else None
                return CaptureResult(
                    source=f"webcam:{dev_idx}",
                    backend="opencv",
                    width=out_w,
                    height=out_h,
                    mime_type=mime,
                    image_bytes=encoded,
                    filepath=path,
                    timestamp=time.time(),
                    fingerprint=fp,
                )
            except ImportError:
                if chosen in ("opencv", "cv2"):
                    raise RuntimeError("opencv-python is not installed.")
            except Exception:
                if chosen in ("opencv", "cv2"):
                    raise

        # 3. ffmpeg DirectShow
        if chosen in ("auto", "ffmpeg") and shutil.which("ffmpeg"):
            dev_name = str(device)
            if dev_name.isdigit():
                cams = _list_ffmpeg_dshow_webcams()
                idx = int(dev_name)
                if cams and idx < len(cams):
                    dev_name = cams[idx]["name"]
                elif chosen == "ffmpeg":
                    raise RuntimeError(f"No ffmpeg DirectShow video device at index {idx}.")
                else:
                    dev_name = ""
            if dev_name:
                png_bytes = _capture_webcam_ffmpeg(dev_name)
                path = self._save_image(png_bytes, "webcam", "image/png", save_path) if (save or save_path) else None
                return CaptureResult(
                    source=f"webcam:{dev_name}",
                    backend="ffmpeg_dshow",
                    width=0,
                    height=0,
                    mime_type="image/png",
                    image_bytes=png_bytes,
                    filepath=path,
                    timestamp=time.time(),
                    fingerprint=png_bytes[:4096],
                )

        # 4. Pure Win32 VFW fallback
        dev_idx = int(device) if str(device).isdigit() else 0
        rgb, w, h = _capture_webcam_vfw(dev_idx)
        fp = make_fingerprint_rgb(rgb, w, h)
        encoded, out_w, out_h, mime = encode_rgb_best(rgb, w, h, max_dim=max_dim, image_format=image_format)
        path = self._save_image(encoded, "webcam", mime, save_path) if (save or save_path) else None
        return CaptureResult(
            source=f"webcam:{dev_idx}",
            backend="win32_vfw",
            width=out_w,
            height=out_h,
            mime_type=mime,
            image_bytes=encoded,
            filepath=path,
            timestamp=time.time(),
            fingerprint=fp,
        )


class VisualWatcher:
    """Background continuous watcher for screen, webcam, or OBS source with change detection."""

    def __init__(
        self,
        vision: VisionEngine,
        obs_client: Any = None,
        max_events: int = 200,
    ) -> None:
        self.vision = vision
        self.obs_client = obs_client
        self._lock = threading.Lock()
        self._stop_ev = threading.Event()
        self._thread: threading.Thread | None = None
        self._running = False
        self._config: dict[str, Any] = {}
        self._latest: CaptureResult | None = None
        self._prev_fp: bytes | None = None
        self._frame_count = 0
        self._change_events: deque[dict[str, Any]] = deque(maxlen=max_events)
        self._last_error: str | None = None
        self._on_change_callbacks: list[Callable[[dict[str, Any], CaptureResult], None]] = []

    def add_change_listener(self, callback: Callable[[dict[str, Any], CaptureResult], None]) -> None:
        self._on_change_callbacks.append(callback)

    def start(
        self,
        target: str = "screen",  # "screen" | "webcam" | "obs_source"
        interval_s: float = 1.5,
        change_threshold: float = 0.04,
        monitor: int = 0,
        region: dict[str, int] | None = None,
        window_title: str | None = None,
        obs_source: str | None = None,
        webcam_device: int | str = 0,
        max_dim: int = 960,
        save_on_change: bool = False,
    ) -> dict[str, Any]:
        self.stop()
        cfg = {
            "target": target,
            "interval_s": max(0.25, float(interval_s)),
            "change_threshold": max(0.001, float(change_threshold)),
            "monitor": monitor,
            "region": region,
            "window_title": window_title,
            "obs_source": obs_source,
            "webcam_device": webcam_device,
            "max_dim": int(max_dim),
            "save_on_change": bool(save_on_change),
        }
        with self._lock:
            self._config = cfg
            self._stop_ev.clear()
            self._running = True
            self._frame_count = 0
            self._prev_fp = None
            self._last_error = None

        self._thread = threading.Thread(target=self._loop, name="KeyShowVisualWatcher", daemon=True)
        self._thread.start()
        return {"ok": True, "running": True, "config": cfg}

    def stop(self) -> dict[str, Any]:
        self._stop_ev.set()
        t = self._thread
        if t is not None and t.is_alive():
            t.join(timeout=2.0)
        with self._lock:
            self._running = False
            self._thread = None
        return {"ok": True, "running": False}

    def _grab_once(self, cfg: dict[str, Any]) -> CaptureResult:
        target = cfg["target"]
        if target == "screen":
            return self.vision.capture_screen(
                monitor=cfg["monitor"],
                region=cfg["region"],
                window_title=cfg["window_title"],
                max_dim=cfg["max_dim"],
                save=False,
            )
        if target == "webcam":
            return self.vision.capture_webcam(
                device=cfg["webcam_device"],
                obs_source=cfg["obs_source"],
                obs_client=self.obs_client,
                max_dim=cfg["max_dim"],
                save=False,
            )
        if target == "obs_source":
            if self.obs_client is None or not self.obs_client.connected:
                raise RuntimeError("OBS is not connected for obs_source watching.")
            shot = self.obs_client.get_source_screenshot(
                source_name=cfg["obs_source"],
                image_format="png",
                width=cfg["max_dim"],
            )
            return CaptureResult(
                source=f"obs:{shot['source']}",
                backend="obs_websocket",
                width=cfg["max_dim"],
                height=0,
                mime_type=shot["mime_type"],
                image_bytes=shot["bytes"],
                filepath=None,
                timestamp=time.time(),
                fingerprint=shot["bytes"][:4096],
            )
        raise ValueError(f"Unknown watcher target: {target!r}")

    def _loop(self) -> None:
        while not self._stop_ev.is_set():
            with self._lock:
                cfg = dict(self._config)
            try:
                cap = self._grab_once(cfg)
                diff = {"score": 0.0, "changed_ratio": 0.0}
                changed = False
                event_entry = None
                with self._lock:
                    self._frame_count += 1
                    self._latest = cap
                    self._last_error = None
                    if self._prev_fp is not None and cap.fingerprint is not None:
                        if len(self._prev_fp) == len(cap.fingerprint):
                            diff = compute_frame_diff(self._prev_fp, cap.fingerprint)
                        else:
                            diff = {"score": 1.0, "changed_ratio": 1.0}
                        if diff["score"] >= cfg["change_threshold"]:
                            changed = True
                    self._prev_fp = cap.fingerprint

                    if changed:
                        saved_path = None
                        if cfg["save_on_change"]:
                            saved_path = self.vision._save_image(cap.image_bytes, f"watch_{cfg['target']}", cap.mime_type)
                            cap.filepath = saved_path
                        event_entry = {
                            "timestamp": round(cap.timestamp, 3),
                            "frame": self._frame_count,
                            "source": cap.source,
                            "diff_score": diff["score"],
                            "changed_ratio": diff["changed_ratio"],
                            "filepath": saved_path,
                        }
                        self._change_events.append(event_entry)

                if changed and event_entry is not None:
                    for cb in list(self._on_change_callbacks):
                        try:
                            cb(event_entry, cap)
                        except Exception:
                            pass
            except Exception as exc:
                with self._lock:
                    self._last_error = str(exc)

            self._stop_ev.wait(cfg["interval_s"])

    def status(self, event_limit: int = 20) -> dict[str, Any]:
        with self._lock:
            return {
                "running": self._running,
                "config": dict(self._config),
                "frames_captured": self._frame_count,
                "changes_detected": len(self._change_events),
                "recent_changes": list(self._change_events)[-event_limit:],
                "has_latest_frame": self._latest is not None,
                "latest_meta": self._latest.to_metadata() if self._latest else None,
                "last_error": self._last_error,
            }

    def get_latest_frame(self) -> CaptureResult | None:
        with self._lock:
            return self._latest
