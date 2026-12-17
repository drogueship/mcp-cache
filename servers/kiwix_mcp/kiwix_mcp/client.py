"""
Kiwix & Zimit Offline Knowledge Base MCP.
Provides local, zero-internet search and reading from .zim archives:
  - Search offline Wikipedia, ArchWiki, StackExchange, or custom .zim docs via kiwix-serve API
  - Read cached articles directly without internet connection or link-rot risk
  - Zimit snapshot trigger: Crawls & packages web documentation into standalone .zim files
"""
import urllib.request
import urllib.parse
import urllib.error
import html as html_lib
import json
import re
import os
import shutil
import subprocess
import xml.etree.ElementTree as ET
from typing import Dict, Any, List, Optional

KIWIX_BASE_URL = os.getenv("KIWIX_BASE_URL", "http://127.0.0.1:8080").rstrip("/")
KIWIX_HOST = os.getenv("KIWIX_HOST", "127.0.0.1")
KIWIX_PORT = int(os.getenv("KIWIX_PORT", "8080"))
USER_AGENT = "Santa-Kiwix-MCP/1.0"


class KiwixKnowledgeBase:
    def __init__(
        self,
        host: Optional[str] = None,
        port: Optional[int] = None,
        base_url: Optional[str] = None,
    ):
        if base_url:
            resolved = base_url.strip().rstrip("/")
        elif host is not None or port is not None:
            h = host if host is not None else KIWIX_HOST
            p = port if port is not None else KIWIX_PORT
            resolved = f"http://{h}:{p}"
        else:
            env_base = os.getenv("KIWIX_BASE_URL", "").strip()
            if env_base:
                resolved = env_base.rstrip("/")
            elif os.getenv("KIWIX_HOST") or os.getenv("KIWIX_PORT"):
                resolved = f"http://{os.getenv('KIWIX_HOST', KIWIX_HOST)}:{os.getenv('KIWIX_PORT', str(KIWIX_PORT))}"
            else:
                resolved = KIWIX_BASE_URL

        self.base_url = resolved
        parsed = urllib.parse.urlparse(self.base_url)
        self.host = parsed.hostname or KIWIX_HOST
        self.port = parsed.port or (443 if parsed.scheme == "https" else 80)
        self.base_path = parsed.path.rstrip("/")
        self.origin = f"{parsed.scheme}://{parsed.netloc}" if parsed.scheme and parsed.netloc else self.base_url

    def _resolve_url(self, path_or_url: str) -> str:
        """Resolves a Kiwix article/API path without duplicating subpath prefixes like /kiwix."""
        target = path_or_url.strip()
        if target.startswith(("http://", "https://")):
            if target == self.base_url or target.startswith(self.base_url + "/"):
                return target
            raise ValueError(f"URL must be under configured Kiwix base_url ({self.base_url})")
        if not target.startswith("/"):
            target = "/" + target
        if self.base_path and (target == self.base_path or target.startswith(self.base_path + "/")):
            return f"{self.origin}{target}"
        return f"{self.base_url}{target}"

    def _request(self, url: str, headers: Optional[Dict[str, str]] = None) -> urllib.request.Request:
        req_headers = {"User-Agent": USER_AGENT}
        if headers:
            req_headers.update(headers)
        return urllib.request.Request(url, headers=req_headers)

    def is_kiwix_alive(self) -> bool:
        """Checks if kiwix-serve instance is reachable via /catalog/v2/entries."""
        try:
            req = self._request(f"{self.base_url}/catalog/v2/entries?count=1")
            with urllib.request.urlopen(req, timeout=4) as resp:
                return resp.status == 200
        except Exception:
            return False

    @staticmethod
    def parse_opds_entries(xml_text: str) -> List[Dict[str, Any]]:
        """Parses an OPDS Atom XML feed from /catalog/v2/entries into book dictionaries."""
        root = ET.fromstring(xml_text)
        ns = {
            "atom": "http://www.w3.org/2005/Atom",
            "dc": "http://purl.org/dc/terms/",
        }
        books: List[Dict[str, Any]] = []
        for entry in root.findall("atom:entry", ns):
            eid = entry.findtext("atom:id", default="", namespaces=ns)
            title = entry.findtext("atom:title", default="", namespaces=ns)
            summary = entry.findtext("atom:summary", default="", namespaces=ns)
            lang = entry.findtext("dc:language", default="", namespaces=ns) or entry.findtext(
                "atom:language", default="", namespaces=ns
            )
            name = entry.findtext("atom:name", default="", namespaces=ns)
            content_path = ""
            for link in entry.findall("atom:link", ns):
                ltype = link.attrib.get("type", "")
                href = link.attrib.get("href", "")
                if ltype == "text/html" and href:
                    content_path = href
                    break
            book_slug = ""
            if content_path:
                parts = [p for p in content_path.strip("/").split("/") if p]
                if "content" in parts:
                    idx = parts.index("content")
                    if idx + 1 < len(parts):
                        book_slug = parts[idx + 1]
                elif parts:
                    book_slug = parts[-1]
            if not book_slug:
                book_slug = name or eid
            book: Dict[str, Any] = {
                "id": eid,
                "name": book_slug,
                "meta_name": name or book_slug,
                "title": title,
                "description": summary,
                "language": lang,
            }
            if content_path:
                book["path"] = content_path
            books.append(book)
        return books

    def list_books(
        self,
        lang: Optional[str] = None,
        category: Optional[str] = None,
        query: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Lists available .zim books from /catalog/v2/entries (OPDS Atom XML, count=-1)."""
        params = {"count": "-1"}
        if lang:
            params["lang"] = lang
        if category:
            params["category"] = category
        url = f"{self.base_url}/catalog/v2/entries?{urllib.parse.urlencode(params)}"
        try:
            with urllib.request.urlopen(self._request(url), timeout=12) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
                if raw.lstrip().startswith("<"):
                    books = self.parse_opds_entries(raw)
                else:
                    data = json.loads(raw)
                    books = [
                        {
                            "id": entry.get("id"),
                            "name": entry.get("name") or entry.get("id"),
                            "title": entry.get("title"),
                            "description": entry.get("summary"),
                            "size_mb": round(entry.get("size", 0) / (1024 * 1024), 2),
                            "language": entry.get("language"),
                        }
                        for entry in data.get("entry", [])
                    ]
                if query:
                    q = query.lower().strip()
                    books = [
                        b for b in books
                        if q in str(b.get("name", "")).lower()
                        or q in str(b.get("title", "")).lower()
                        or q in str(b.get("description", "")).lower()
                    ]
                return books
        except Exception as exc:
            return [
                {
                    "error": f"Could not list books from {url}: {exc}",
                    "base_url": self.base_url,
                }
            ]

    def suggest_titles(self, zim_book: str, term: str, count: int = 10, start: int = 0) -> Dict[str, Any]:
        """Queries /suggest?content=...&term=... (JSON title autocomplete)."""
        limit = max(1, min(int(count), 50))
        terms_to_try = [term]
        if term and term[0].islower():
            terms_to_try.append(term.capitalize())

        last_suggestions: List[Any] = []
        try:
            for candidate in terms_to_try:
                query = urllib.parse.urlencode({"content": zim_book, "term": candidate, "count": limit, "start": start})
                url = f"{self.base_url}/suggest?{query}"
                with urllib.request.urlopen(self._request(url), timeout=8) as resp:
                    suggestions = json.loads(resp.read().decode("utf-8"))
                path_hits = [s for s in suggestions if isinstance(s, dict) and s.get("kind") == "path"]
                last_suggestions = suggestions
                if path_hits:
                    break

            trimmed = last_suggestions[:limit]
            for item in trimmed:
                if isinstance(item, dict) and item.get("kind") == "path" and item.get("path"):
                    rel = str(item["path"]).lstrip("/")
                    item["article_path"] = f"{self.base_path}/content/{zim_book}/{rel}" if self.base_path else f"/content/{zim_book}/{rel}"
                    item["url"] = self._resolve_url(item["article_path"])

            return {
                "success": True,
                "base_url": self.base_url,
                "zim_book": zim_book,
                "term": term,
                "count": len(trimmed),
                "suggestions": trimmed,
            }
        except Exception as exc:
            return {
                "success": False,
                "base_url": self.base_url,
                "zim_book": zim_book,
                "term": term,
                "error": str(exc),
            }

    def get_zim_metadata(self, zim_book: str, metadata_id: str = "Title") -> Dict[str, Any]:
        """Fetches raw ZIM metadata via /raw/{ZIMNAME}/meta/{METADATAID}."""
        url = f"{self.base_url}/raw/{urllib.parse.quote(zim_book)}/meta/{urllib.parse.quote(metadata_id)}"
        try:
            with urllib.request.urlopen(self._request(url), timeout=8) as resp:
                val = resp.read().decode("utf-8", errors="replace").strip()
                return {"success": True, "zim_book": zim_book, "metadata_id": metadata_id, "value": val}
        except Exception as exc:
            return {"success": False, "zim_book": zim_book, "metadata_id": metadata_id, "error": str(exc)}

    def random_article_url(self, zim_book: str) -> str:
        """Returns the /random?content={ZIMNAME} endpoint URL for a random article."""
        return f"{self.base_url}/random?content={urllib.parse.quote(zim_book)}"

    def fetch_raw_asset(self, zim_book: str, asset_path: str) -> bytes:
        """Fetches raw bytes (e.g. .gif or .svg) via /raw/{ZIMNAME}/content/{PATH}."""
        clean_path = asset_path.lstrip("/")
        url = f"{self.base_url}/raw/{urllib.parse.quote(zim_book)}/content/{urllib.parse.quote(clean_path)}"
        with urllib.request.urlopen(self._request(url), timeout=10) as resp:
            return resp.read()

    def _parse_search_html(self, raw_html: str, max_results: int) -> List[Dict[str, str]]:
        matches = re.findall(r'<a\b[^>]*href="([^"]+)"[^>]*>(.*?)</a>', raw_html, flags=re.DOTALL | re.IGNORECASE)
        results: List[Dict[str, str]] = []
        seen = set()
        skip_prefixes = ("http://", "https://", "#", "javascript:", "mailto:")
        skip_markers = ("/search?", "/catalog", "/skin/", "/catch/", "/random?")
        for link, raw_title in matches:
            if link.startswith(skip_prefixes):
                continue
            if any(m in link for m in skip_markers):
                continue
            if link.rstrip("/") in ("", self.base_path):
                continue
            clean_title = html_lib.unescape(re.sub(r"<[^>]+>", "", raw_title))
            clean_title = re.sub(r"\s+", " ", clean_title).strip()
            if not clean_title:
                continue
            resolved_url = self._resolve_url(link)
            if resolved_url in seen:
                continue
            seen.add(resolved_url)
            results.append({
                "title": clean_title,
                "path": link,
                "url": resolved_url,
            })
            if len(results) >= max_results:
                break
        return results

    def search_offline(self, query: str, zim_book: Optional[str] = None, max_results: int = 8) -> Dict[str, Any]:
        """
        Searches articles across loaded .zim archives via kiwix-serve /search API.
        Automatically discovers available books and scopes by single language to avoid
        kiwix-serve's HTTP 400 ('Confusion of Tongues' / missing books.name) errors.
        """
        books_searched: List[str] = []
        available_books: List[str] = []

        if zim_book:
            books_searched = [zim_book]
        else:
            catalog = self.list_books()
            valid_books = [b for b in catalog if isinstance(b, dict) and b.get("name") and not b.get("error")]
            available_books = [str(b["name"]) for b in valid_books]
            if valid_books:
                # Avoid searching 100+ ZIMs at once (timeouts & multi-language 400s).
                # Pick a sensible single default book (Wikipedia EN preferred), or let caller pass zim_book.
                wiki_en = [b["name"] for b in valid_books if str(b["name"]).startswith("wikipedia_en")]
                eng_books = [
                    b["name"] for b in valid_books
                    if (b.get("language") or "").split(",")[0].strip().lower() == "eng"
                ]
                if wiki_en:
                    books_searched = [str(wiki_en[0])]
                elif eng_books:
                    books_searched = [str(eng_books[0])]
                else:
                    books_searched = [str(valid_books[0]["name"])]

        candidate_queries: List[List[tuple]] = []
        if books_searched:
            params_v3: List[tuple] = [("pattern", query), ("pageLength", max(max_results, 10))]
            for bname in books_searched:
                params_v3.append(("books.name", bname))
            candidate_queries.append(params_v3)
            if len(books_searched) == 1:
                candidate_queries.append([
                    ("pattern", query),
                    ("content", books_searched[0]),
                    ("pageLength", max(max_results, 10)),
                ])
        else:
            candidate_queries.append([("pattern", query), ("pageLength", max(max_results, 10))])

        last_error: Optional[str] = None
        for q_params in candidate_queries:
            search_url = f"{self.base_url}/search?{urllib.parse.urlencode(q_params)}"
            try:
                req = self._request(search_url, headers={"Accept": "text/html, application/xhtml+xml, */*"})
                with urllib.request.urlopen(req, timeout=15) as resp:
                    raw_html = resp.read().decode("utf-8", errors="replace")
                    results = self._parse_search_html(raw_html, max_results)
                    out: Dict[str, Any] = {
                        "success": True,
                        "base_url": self.base_url,
                        "query": query,
                        "books_searched": books_searched,
                        "count": len(results),
                        "results": results,
                    }
                    if available_books and len(available_books) > 1:
                        out["total_books_available"] = len(available_books)
                        out["tip"] = "Pass zim_book (discoverable via kiwix_list_books) to search a specific archive."
                    return out
            except urllib.error.HTTPError as e:
                body_snippet = ""
                try:
                    body_snippet = e.read().decode("utf-8", errors="replace")[:200].strip()
                except Exception:
                    pass
                last_error = f"HTTP {e.code} {e.reason} ({search_url})" + (f": {body_snippet}" if body_snippet else "")
                continue
            except Exception as e:
                last_error = f"{e} ({search_url})"
                break

        return {
            "success": False,
            "base_url": self.base_url,
            "query": query,
            "books_searched": books_searched,
            "available_books": available_books,
            "error": f"Could not search kiwix-serve at {self.base_url}: {last_error}",
            "tip": "Call kiwix_list_books first and pass a single zim_book, or verify KIWIX_BASE_URL.",
        }

    def read_article(self, article_path: str, max_chars: int = 8000) -> Dict[str, Any]:
        """
        Fetches and extracts readable plain text of an article from kiwix-serve.
        Accepts a full URL, a root-relative path (/kiwix/content/...), or a Kiwix-relative path (/content/...).
        """
        url = self._resolve_url(article_path)
        try:
            with urllib.request.urlopen(self._request(url), timeout=10) as resp:
                raw_html = resp.read().decode("utf-8", errors="replace")
                title_match = re.search(r"<title[^>]*>(.*?)</title>", raw_html, flags=re.DOTALL | re.IGNORECASE)
                page_title = (
                    html_lib.unescape(re.sub(r"\s+", " ", title_match.group(1)).strip())
                    if title_match
                    else urllib.parse.unquote(article_path.rstrip("/").split("/")[-1])
                )
                # Strip non-content tags for clean AI/CLI readability
                text_content = re.sub(r"<style\b[^>]*>.*?</style>", " ", raw_html, flags=re.DOTALL | re.IGNORECASE)
                text_content = re.sub(r"<script\b[^>]*>.*?</script>", " ", text_content, flags=re.DOTALL | re.IGNORECASE)
                text_content = re.sub(r"<noscript\b[^>]*>.*?</noscript>", " ", text_content, flags=re.DOTALL | re.IGNORECASE)
                text_content = re.sub(r"<[^>]+>", " ", text_content)
                text_content = html_lib.unescape(text_content)
                text_content = re.sub(r"\s+", " ", text_content).strip()

                limit = max(500, min(int(max_chars), 30000))
                return {
                    "success": True,
                    "url": url,
                    "title": page_title,
                    "content": text_content[:limit],
                    "truncated": len(text_content) > limit,
                    "full_length": len(text_content),
                }
        except Exception as e:
            return {"success": False, "url": url, "error": str(e)}

    def zimit_snapshot_command(self, target_url: str, output_name: str = "custom_site.zim") -> Dict[str, Any]:
        """
        Generates the exact command to crawl and archive an entire web resource into a .zim file
        using Zimit (openZIM docker or CLI).
        """
        slug = re.sub(r"[^a-zA-Z0-9_\-]", "_", output_name.replace(".zim", ""))
        zim_filename = f"{slug}.zim"

        # 1. Zimit Docker command
        docker_cmd = (
            f"docker run -v $(pwd)/zims:/output ghcr.io/openzim/zimit "
            f"zimit --url {target_url} --name {slug} --output /output/{zim_filename}"
        )

        # 2. Wget offline mirror fallback (creates offline WARC/HTML folder)
        wget_fallback = f"wget --mirror --convert-links --adjust-extension --page-requisites --no-parent {target_url}"

        return {
            "target_url": target_url,
            "zim_filename": zim_filename,
            "zimit_docker_command": docker_cmd,
            "wget_mirror_fallback": wget_fallback,
            "instructions": (
                "Run the zimit command to freeze this website into a single .zim file. "
                "Once created, point kiwix-serve to it: `kiwix-serve --port=8080 zims/{zim_filename}`."
            )
        }
