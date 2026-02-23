import http.server
import socketserver
import json
import threading
import tomllib
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import requests
from bs4 import BeautifulSoup
from logger import logger

CONFIG_FILE = Path("config.toml")

with open(CONFIG_FILE, "rb") as f:
    config = tomllib.load(f)

PORT = config["server"]["port"]
MODS_DIR = Path(config["downloads"]["mods_dir"])
HISTORY_FILE = Path(config["downloads"]["history_file"])
MAX_WORKERS = config["downloads"]["max_workers"]


def load_history() -> set:
    if HISTORY_FILE.exists():
        return set(json.loads(HISTORY_FILE.read_text()))
    return set()


def save_history(history: set):
    HISTORY_FILE.write_text(json.dumps(sorted(history), indent=2))


downloaded = load_history()
download_lock = threading.Lock()


class Handler(http.server.BaseHTTPRequestHandler):

    def _send_cors_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def do_OPTIONS(self):
        self.send_response(204)
        self._send_cors_headers()
        self.end_headers()

    def do_POST(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)

        try:
            data = json.loads(post_data)
            urls = data.get("urls", [])

            logger.info(f"Received {len(urls)} URLs from extension")

            # Respond immediately, process downloads in background
            self.send_response(200)
            self._send_cors_headers()
            self.end_headers()
            self.wfile.write(b"OK")

            thread = threading.Thread(target=process_urls, args=(urls,), daemon=True)
            thread.start()

        except Exception as e:
            logger.error(f"Server error: {e}")
            self.send_response(500)
            self._send_cors_headers()
            self.end_headers()


def process_urls(urls):
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        futures = {pool.submit(process_mod_page, url): url for url in urls}
        for future in as_completed(futures):
            url = futures[future]
            try:
                future.result()
            except Exception as e:
                logger.error(f"Error processing {url}: {e}")
    logger.info(f"Finished processing {len(urls)} URLs")


def process_mod_page(url):
    logger.info(f"Processing: {url}")

    headers = {
        "User-Agent": "Mozilla/5.0",
        "Referer": "https://www.farming-simulator.com/"
    }

    try:
        page = requests.get(url, headers=headers)
        page.raise_for_status()

        soup = BeautifulSoup(page.content, "html.parser")

        for link in soup.find_all("a", href=True):
            href = link["href"]
            if "giants-software.com" in href and href.endswith(".zip"):
                logger.info(f"Found download link: {href}")
                download_file(href, headers)

    except Exception as e:
        logger.error(f"Failed processing {url}: {e}")


def download_file(url, headers):
    with download_lock:
        if url in downloaded:
            logger.info(f"Skipping (already downloaded): {url}")
            return

    try:
        r = requests.get(url, headers=headers)
        r.raise_for_status()

        filename = url.split("/")[-1]
        filepath = MODS_DIR / filename

        with open(filepath, "wb") as f:
            f.write(r.content)

        with download_lock:
            downloaded.add(url)
            save_history(downloaded)

        logger.info(f"Downloaded: {filepath}")

    except Exception as e:
        logger.error(f"Download failed: {e}")


if __name__ == "__main__":
    logger.info(f"Server running on port {PORT}")
    with socketserver.TCPServer(("", PORT), Handler) as httpd:
        httpd.serve_forever()