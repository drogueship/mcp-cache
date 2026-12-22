# `hinged_helper/` — Hinged Helper (Ninite-Style Linux Provisioner)

Standalone Ninite-style Linux provisioning UI, PHP backend, and Python MCP engine.

## Files
- [hinged_helper.php](hinged_helper/hinged_helper.php) — Web UI for selecting packages, offline `.deb` directories, and custom installer URLs, with script preview, download, and Tmux staging.
- [hinged_helper_backend.php](hinged_helper/hinged_helper_backend.php) — Standalone PHP package catalog and bash provisioning script generator.
- [hinged_helper.py](hinged_helper/hinged_helper.py) — Python `HingedHelper` class used by [server.py](hinged_helper/server.py).

## Run Standalone Web UI
```bash
php -S 127.0.0.1:8080 hinged_helper/hinged_helper.php
```

## Install & Run as MCP Server
```bash
pip install -e .
hinged-helper-mcp
```
