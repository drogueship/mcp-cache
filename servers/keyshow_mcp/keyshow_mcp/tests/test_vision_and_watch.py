"""Tests for pure-Python PNG encoding, BMP decoding, frame diff, and VisualWatcher."""

from __future__ import annotations

import struct
import tempfile
import time
import unittest
import zlib
from pathlib import Path

from keyshow_mcp.vision import (
    CaptureResult,
    VisionEngine,
    VisualWatcher,
    bgra_to_rgb,
    compute_frame_diff,
    decode_bmp_to_rgb,
    encode_rgb_to_png,
    list_monitors,
    resize_rgb_nearest,
)


def _make_24bit_bmp(rgb: bytes, w: int, h: int) -> bytes:
    stride = ((w * 3 + 3) // 4) * 4
    pixel_data = bytearray(stride * h)
    for y in range(h):
        src_y = h - 1 - y  # bottom-up BMP
        for x in range(w):
            si = (src_y * w + x) * 3
            di = y * stride + x * 3
            pixel_data[di] = rgb[si + 2]      # B
            pixel_data[di + 1] = rgb[si + 1]  # G
            pixel_data[di + 2] = rgb[si]      # R
    file_size = 54 + len(pixel_data)
    fh = struct.pack("<2sIHHI", b"BM", file_size, 0, 0, 54)
    ih = struct.pack("<IiiHHIIiiII", 40, w, h, 1, 24, 0, len(pixel_data), 0, 0, 0, 0)
    return fh + ih + bytes(pixel_data)


class TestVisionEngine(unittest.TestCase):
    def test_pure_python_png_valid_structure(self) -> None:
        w, h = 8, 4
        rgb = bytes([255, 0, 128] * (w * h))
        png = encode_rgb_to_png(rgb, w, h)
        self.assertTrue(png.startswith(b"\x89PNG\r\n\x1a\n"))

        # Parse IHDR, IDAT, IEND and verify CRCs & decompressed scanlines
        pos = 8
        chunks: dict[bytes, bytes] = {}
        while pos < len(png):
            length = struct.unpack("!I", png[pos : pos + 4])[0]
            ctype = png[pos + 4 : pos + 8]
            cdata = png[pos + 8 : pos + 8 + length]
            crc_actual = struct.unpack("!I", png[pos + 8 + length : pos + 12 + length])[0]
            crc_expected = zlib.crc32(ctype + cdata) & 0xFFFFFFFF
            self.assertEqual(crc_actual, crc_expected)
            chunks[ctype] = cdata
            pos += 12 + length

        self.assertIn(b"IHDR", chunks)
        self.assertIn(b"IDAT", chunks)
        self.assertIn(b"IEND", chunks)
        iw, ih, depth, coltype = struct.unpack("!IIBB", chunks[b"IHDR"][:10])
        self.assertEqual((iw, ih, depth, coltype), (w, h, 8, 2))
        raw = zlib.decompress(chunks[b"IDAT"])
        self.assertEqual(len(raw), h * (1 + w * 3))

    def test_bgra_resize_and_bmp_roundtrip(self) -> None:
        bgra = bytes([10, 20, 30, 255, 40, 50, 60, 255])
        rgb = bgra_to_rgb(bgra, 2, 1)
        self.assertEqual(rgb, bytes([30, 20, 10, 60, 50, 40]))

        bmp = _make_24bit_bmp(rgb, 2, 1)
        dec_rgb, dw, dh = decode_bmp_to_rgb(bmp)
        self.assertEqual((dw, dh), (2, 1))
        self.assertEqual(dec_rgb, rgb)

        resized = resize_rgb_nearest(bytes([1, 2, 3] * 16), 4, 4, 2, 2)
        self.assertEqual(len(resized), 2 * 2 * 3)

    def test_frame_diff_and_visual_watcher(self) -> None:
        fp_dark = bytes([0, 0, 0] * 100)
        fp_bright = bytes([255, 255, 255] * 100)
        self.assertEqual(compute_frame_diff(fp_dark, fp_dark)["score"], 0.0)
        diff = compute_frame_diff(fp_dark, fp_bright)
        self.assertEqual(diff["score"], 1.0)
        self.assertEqual(diff["changed_ratio"], 1.0)

        with tempfile.TemporaryDirectory() as tmp:
            ve = VisionEngine(captures_dir=Path(tmp))
            watcher = VisualWatcher(ve)
            frames = [
                CaptureResult("mock", "mock", 4, 4, "image/png", b"png1", None, time.time(), fp_dark),
                CaptureResult("mock", "mock", 4, 4, "image/png", b"png2", None, time.time(), fp_bright),
            ]
            idx = {"n": 0}

            def _fake_grab(_cfg):
                f = frames[min(idx["n"], len(frames) - 1)]
                idx["n"] += 1
                return f

            watcher._grab_once = _fake_grab  # type: ignore[method-assign]
            detected = []
            watcher.add_change_listener(lambda ev, _cap: detected.append(ev))
            watcher.start(target="screen", interval_s=0.25, change_threshold=0.1)
            time.sleep(0.65)
            watcher.stop()

            st = watcher.status()
            self.assertGreaterEqual(st["frames_captured"], 2)
            self.assertGreaterEqual(st["changes_detected"], 1)
            self.assertGreaterEqual(len(detected), 1)

    def test_list_monitors_returns_valid_entry(self) -> None:
        mons = list_monitors()
        self.assertGreaterEqual(len(mons), 1)
        self.assertGreater(mons[0]["width"], 0)
        self.assertGreater(mons[0]["height"], 0)


if __name__ == "__main__":
    unittest.main()
