"""
Admin Visible Clipboard & Recipe Scratchpad.
Features:
  - Repetitive install recipes (MySQL grant, OpenLDAP slapd base DN, config.php.default hunting)
  - Markdown/GitHub README scraper that extracts bash/sql code blocks
  - Persistent scratchpad to review commands before sending them to tmux tabs
"""
import re
import os
import json
from typing import Dict, Any, List

RECIPES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "admin_recipes.json")

# Preloaded essential boilerplate recipes
DEFAULT_RECIPES = {
    "mysql_create_user_db": {
        "title": "MySQL / MariaDB Create DB & User (Bob's DB Recipe)",
        "category": "database",
        "description": "Standard boilerplate for provisioning database and dedicated credentials.",
        "snippet": (
            "CREATE DATABASE IF NOT EXISTS bobsdb;\n"
            "GRANT ALL ON bobsdb.* TO 'bob'@'localhost' IDENTIFIED BY '<CHANGE_ME_STRONG_PASSWORD>';\n"
            "FLUSH PRIVILEGES;"
        )
    },
    "openldap_slapd_setup": {
        "title": "OpenLDAP slapd Install & Base OU Discovery",
        "category": "directory",
        "description": "Debian/Ubuntu slapd install and automated extraction of root DIT / naming contexts.",
        "snippet": (
            "sudo apt-get update && sudo apt-get install -y slapd ldap-utils\n"
            "# Discover your brand new base OU / suffix naming context:\n"
            "ldapsearch -x -H ldap://localhost -s base -b '' '(objectClass=*)' namingContexts"
        )
    },
    "find_config_template": {
        "title": "Hunt and Provision config.php.default",
        "category": "web",
        "description": "Finds config.php.default or config.sample.php and copies it in-place.",
        "snippet": (
            "CONFIG_FILE=$(find . -maxdepth 3 -name 'config.php.default' -o -name 'config.sample.php' | head -n 1)\n"
            "if [ -n \"$CONFIG_FILE\" ]; then\n"
            "    TARGET_DIR=$(dirname \"$CONFIG_FILE\")\n"
            "    cp -v \"$CONFIG_FILE\" \"$TARGET_DIR/config.php\"\n"
            "    echo \"Created $TARGET_DIR/config.php from template.\"\n"
            "else\n"
            "    echo \"No config template found!\"\n"
            "fi"
        )
    },
    "gemini_cli_cheatsheet": {
        "title": "Gemini CLI Install, Headless (-p) & JSON Automation",
        "category": "ai-cli",
        "description": "Install @google/gemini-cli and run clean ANSI-free headless or piped commands.",
        "snippet": (
            "# Install or run via npx:\n"
            "npm install -g @google/gemini-cli\n"
            "# Headless one-shot prompt (NO_COLOR=1 keeps tmux captures clean):\n"
            "NO_COLOR=1 gemini -p \"Summarize this repo and list open TODOs\"\n"
            "# Structured JSON output for scripts:\n"
            "NO_COLOR=1 gemini -p \"Audit config\" --output-format json\n"
            "# Pipe diff or logs into gemini-cli:\n"
            "git diff | NO_COLOR=1 gemini -p \"Review this diff for regressions\""
        )
    },
    "gemini_cli_mcp_connect": {
        "title": "Connect Gemini CLI to Santa MCP Proxy (Streamable HTTP)",
        "category": "ai-cli",
        "description": "Registers Santa's PHP MCP Proxy (http://127.0.0.1:8080) inside gemini-cli.",
        "snippet": (
            "# Register Santa MCP Proxy with gemini-cli over Streamable HTTP:\n"
            "gemini mcp add --transport http santa-mcp http://127.0.0.1:8080\n"
            "# Verify registered MCP servers:\n"
            "gemini mcp list"
        )
    },
    "gemini_cli_tmux_driver": {
        "title": "Run Gemini CLI Cleanly Inside a Tmux Pane (Zero ANSI Noise)",
        "category": "ai-cli",
        "description": "Spawns a detached tmux window running NO_COLOR=1 gemini for over-the-shoulder AI sessions.",
        "snippet": (
            "tmux new-session -d -s santa_workshop -n gemini\n"
            "tmux send-keys -t santa_workshop:gemini 'NO_COLOR=1 gemini' C-m\n"
            "# Peek cleanly (our tmux_peek strips ANSI escapes & watch headers automatically):\n"
            "tmux capture-pane -p -J -t santa_workshop:gemini -S -80"
        )
    }
}


class AdminClipboard:
    def __init__(self, filepath: str = RECIPES_FILE):
        self.filepath = filepath
        self.recipes = self._load()

    def _load(self) -> Dict[str, Any]:
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                if isinstance(loaded, dict):
                    # Ensure newly added built-in recipes are merged without overwriting custom edits
                    changed = False
                    for k, v in DEFAULT_RECIPES.items():
                        if k not in loaded:
                            loaded[k] = v
                            changed = True
                    if changed:
                        self._save(loaded)
                    return loaded
            except Exception:
                pass
        # Initialize with defaults
        data = DEFAULT_RECIPES.copy()
        self._save(data)
        return data

    def _save(self, data: Dict[str, Any]):
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def list_recipes(self) -> List[Dict[str, Any]]:
        """Lists all stored recipes."""
        return [{"key": k, "title": v["title"], "category": v.get("category", "general")} for k, v in self.recipes.items()]

    def get_recipe(self, key: str) -> Dict[str, Any]:
        """Gets the exact snippet and metadata for a recipe."""
        return self.recipes.get(key, {})

    def add_recipe(self, key: str, title: str, snippet: str, category: str = "custom") -> bool:
        """Saves a new snippet to the admin clipboard."""
        self.recipes[key] = {
            "title": title,
            "category": category,
            "snippet": snippet
        }
        self._save(self.recipes)
        return True

    def scrape_markdown_code_blocks(self, markdown_text: str, source_label: str = "README") -> List[Dict[str, str]]:
        """
        Scrapes bash, sh, and sql fenced code blocks from markdown (e.g. GitHub README.md).
        Turns README installation steps into ready-to-run recipe candidates.
        """
        pattern = re.compile(r"```(?P<lang>bash|sh|shell|sql|apache)?\n(?P<code>.*?)```", re.DOTALL | re.IGNORECASE)
        results = []
        for i, match in enumerate(pattern.finditer(markdown_text), start=1):
            lang = match.group("lang") or "shell"
            code = match.group("code").strip()
            if code:
                recipe_key = f"scraped_{source_label.lower()}_step_{i}"
                results.append({
                    "step": i,
                    "key": recipe_key,
                    "lang": lang,
                    "code": code
                })
        return results
