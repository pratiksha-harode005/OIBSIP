"""Entry point: starts Flask on 127.0.0.1:5000 (debug off) and opens Chrome."""

import os
import subprocess
import threading
import webbrowser
from pathlib import Path

from app import create_app


URL = "http://127.0.0.1:5000"


def open_chrome(url: str = URL) -> None:
    """Open the local app URL in Google Chrome (with default-browser fallback)."""
    chrome_paths = [
        Path(os.environ.get("PROGRAMFILES", "")) / "Google/Chrome/Application/chrome.exe",
        Path(os.environ.get("PROGRAMFILES(X86)", "")) / "Google/Chrome/Application/chrome.exe",
        Path(os.environ.get("LOCALAPPDATA", "")) / "Google/Chrome/Application/chrome.exe",
    ]
    for path in chrome_paths:
        if path.is_file():
            subprocess.Popen([str(path), url])
            return
    webbrowser.open(url)


def main() -> None:
    app = create_app()
    threading.Timer(0.8, open_chrome, args=(URL,)).start()
    app.run(host="127.0.0.1", port=5000, debug=False, use_reloader=False)


if __name__ == "__main__":
    main()
