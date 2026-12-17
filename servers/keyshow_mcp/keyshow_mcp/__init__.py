"""KeyShow MCP — Fork of KeyShow for Windows Input Hooking, Vision, Interaction & OBS Studio.

Combines KeyShow's zero-dependency Win32 Raw Input hook and 3D mechanical streaming overlay
with:
  - Pure-Python OBS Studio WebSocket v5 client (scenes, sources, audio, streaming, replay, source capture)
  - Screen & webcam watching with motion/change detection
  - Safe Win32 SendInput keyboard & mouse interaction with panic kill-switch
  - Input-to-OBS trigger engine & live overlay IPC bridge for streaming workflows
"""

__version__ = "0.2.0"
__all__ = ["__version__"]
