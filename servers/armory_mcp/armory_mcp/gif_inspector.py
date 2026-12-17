"""
GIF Inspector & Keyframe Extractor for Will Blend.
Parses GIF87a/GIF89a frame counts and timings in pure Python (no external deps),
and optionally extracts evenly spaced PNG keyframes when Pillow is installed.
"""

from pathlib import Path
import struct
from typing import Any, Dict, List, Union


def inspect_gif(source: Union[str, Path, bytes]) -> Dict[str, Any]:
    """
    Inspects a GIF87a/GIF89a file or byte buffer.
    Returns width, height, frame_count, delays_ms, and total_duration_ms.
    """
    if isinstance(source, (str, Path)):
        data = Path(source).read_bytes()
    else:
        data = source

    if len(data) < 13 or data[:6] not in (b"GIF87a", b"GIF89a"):
        raise ValueError("Not a valid GIF87a/GIF89a stream")

    width, height, packed, _bg, _aspect = struct.unpack("<HHBBB", data[6:13])
    pos = 13
    if packed & 0x80:
        gct_size = 3 * (1 << ((packed & 0x07) + 1))
        pos += gct_size

    delays_ms: List[int] = []
    pending_delay_ms = 100
    frame_count = 0

    def _skip_subblocks(idx: int) -> int:
        while idx < len(data):
            block_size = data[idx]
            idx += 1
            if block_size == 0:
                break
            idx += block_size
        return idx

    while pos < len(data):
        marker = data[pos]
        if marker == 0x3B:  # Trailer
            break
        elif marker == 0x21:  # Extension block
            if pos + 1 >= len(data):
                break
            label = data[pos + 1]
            pos += 2
            if label == 0xF9 and pos + 5 < len(data):  # Graphic Control Extension
                block_size = data[pos]
                if block_size == 4:
                    delay_cs = struct.unpack("<H", data[pos + 2 : pos + 4])[0]
                    pending_delay_ms = max(delay_cs * 10, 10) if delay_cs > 0 else 100
                pos += 1 + block_size + 1  # size + payload + terminator
            else:
                pos = _skip_subblocks(pos)
        elif marker == 0x2C:  # Image Descriptor
            if pos + 10 > len(data):
                break
            img_packed = data[pos + 9]
            pos += 10
            if img_packed & 0x80:
                lct_size = 3 * (1 << ((img_packed & 0x07) + 1))
                pos += lct_size
            pos += 1  # LZW minimum code size
            pos = _skip_subblocks(pos)
            frame_count += 1
            delays_ms.append(pending_delay_ms)
            pending_delay_ms = 100
        else:
            break

    return {
        "format": data[:6].decode("ascii"),
        "width": width,
        "height": height,
        "frame_count": frame_count,
        "delays_ms": delays_ms,
        "total_duration_ms": sum(delays_ms),
    }


def extract_gif_keyframes(
    gif_path: Union[str, Path],
    output_dir: Union[str, Path],
    num_frames: int = 6,
) -> Dict[str, Any]:
    """
    Extracts up to `num_frames` evenly spaced PNG frames using Pillow if installed.
    Falls back to returning GIF metadata when Pillow is unavailable.
    """
    meta = inspect_gif(gif_path)
    try:
        from PIL import Image, ImageSequence
    except ImportError:
        return {**meta, "extracted_frames": [], "note": "Install Pillow to extract PNG keyframes."}

    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    saved: List[str] = []
    with Image.open(gif_path) as im:
        frames = [frame.copy().convert("RGBA") for frame in ImageSequence.Iterator(im)]
        total = len(frames)
        if total == 0:
            return {**meta, "extracted_frames": []}
        step = max(1, total // max(1, num_frames))
        indices = list(range(0, total, step))[:num_frames]
        for idx in indices:
            dest = out / f"frame_{idx:03d}.png"
            frames[idx].save(dest, format="PNG")
            saved.append(str(dest))
    return {**meta, "extracted_frames": saved}
