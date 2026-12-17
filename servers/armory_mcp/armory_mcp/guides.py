"""On-demand workflow guides for Armory MCP (Blender bpy + Armory3D + Multi-Format Exporting)."""

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Dict

GUIDES_DIR = Path(__file__).resolve().parent / "guides"


@dataclass(frozen=True)
class Guide:
    topic: str
    title: str
    summary: str
    body: str


def _parse(topic: str, text: str) -> Guide:
    meta: Dict[str, str] = {}
    body = text
    if text.startswith("---\n") or text.startswith("---\r\n"):
        normalized = text.replace("\r\n", "\n")
        header, _, body = normalized[4:].partition("\n---\n")
        for line in header.splitlines():
            key, _, value = line.partition(":")
            meta[key.strip()] = value.strip()
    return Guide(
        topic=topic,
        title=meta.get("title", topic),
        summary=meta.get("summary", f"Armory MCP reference guide for {topic}"),
        body=body.lstrip(),
    )


@lru_cache(maxsize=1)
def all_guides() -> Dict[str, Guide]:
    guides: Dict[str, Guide] = {}
    if not GUIDES_DIR.is_dir():
        return guides
    for entry in sorted(GUIDES_DIR.iterdir(), key=lambda p: p.name):
        if entry.is_file() and entry.name.endswith(".md"):
            topic = entry.name[:-3]
            guides[topic] = _parse(topic, entry.read_text(encoding="utf-8"))
    return guides


def list_topics() -> list[str]:
    return sorted(all_guides().keys())


def index() -> str:
    return "\n".join(f"- {g.topic}: {g.summary}" for g in all_guides().values())


def get(topic: str) -> str:
    guides = all_guides()
    key = (topic or "").strip().lower()
    if not key or key == "list":
        return "Available Armory MCP guides:\n" + index()
    guide = guides.get(key)
    if guide is None:
        return f"No guide called {topic!r}. Available guides:\n{index()}"
    return guide.body
