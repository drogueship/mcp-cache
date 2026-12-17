# `santas_helper/` — Santa's Little Helper (Ninite for Linux & Elves)

Standalone Ninite-style Linux provisioning UI, PHP backend, and Python MCP engine.

## Files
- [santas_helper.php](santas_helper.php) — Web UI for selecting packages, offline `.deb` directories, and custom installer URLs, with script preview, download, and Tmux staging.
- [santas_helper_backend.php](santas_helper_backend.php) — Standalone PHP package catalog and bash provisioning script generator.
- [santas_helper.py](santas_helper.py) — Python `SantasHelper` class used by [server.py](../server.py), [santa_cli.py](../santa_cli.py), and [mcp_proxy/proxy.php](../mcp_proxy/proxy.php).

## Run Standalone Web UI
```powershell
php -S 127.0.0.1:8080 santas_helper/santas_helper.php
```
