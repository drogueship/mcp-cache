"""Tmux multiplexer, clean ANSI/watch-stripped capture, Gemini CLI driver & Admin Clipboard package."""

from .client import GEMINI_CLI_GUIDE, TmuxManager, clean_terminal_output, dispatch_tmux_tool
from .clipboard import AdminClipboard

__all__ = [
    "TmuxManager",
    "AdminClipboard",
    "clean_terminal_output",
    "dispatch_tmux_tool",
    "GEMINI_CLI_GUIDE",
]
