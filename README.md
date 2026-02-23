# FSDL — Farming Simulator 2025 Mod Downloader

Firefox extension and local server for bulk-downloading mods from [farming-simulator.com](https://www.farming-simulator.com/) into your FS25 mods directory.

Open your mod pages in tabs, click the extension, review, send. The server scrapes each page for the CDN `.zip` link, downloads up to N mods in parallel, and tracks history to avoid re-downloading.

## Structure

```
main.py            Python server (HTTP on configurable port)
logger.py          Logging setup (console + rotating file)
config.toml        User configuration
downloaded.json    Auto-generated download history
logs/              Log output
firefoxext/        Firefox browser extension
```

## Prerequisites

- Python 3.13+
- Firefox
- WSL2 if running the server on Linux and saving to a Windows path

## Setup

```bash
# Install dependencies
uv sync
# or: pip install beautifulsoup4 requests
```

Copy `config.toml` and set your mods path:

```toml
[server]
port = 8765

[downloads]
mods_dir = "/mnt/c/Users/YourName/Documents/My Games/FarmingSimulator2025/mods"
max_workers = 3
history_file = "downloaded.json"
```

Load the extension in Firefox:
1. `about:debugging#/runtime/this-firefox` → **Load Temporary Add-on**
2. Select `firefoxext/manifest.json`

## Usage

```bash
uv run main.py
```

In Firefox: open mod pages → click extension → **Collect Mod Tabs** → review → **Send to Server**.

Progress is logged to stdout and `logs/server.log`.

## Resetting History

```bash
rm downloaded.json
```