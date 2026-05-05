"""ResourcePool desktop launcher — boots Flask in a thread, opens pywebview window."""
from __future__ import annotations

import socket
import sys
import threading
import time
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_TOOLS = _HERE.parent
if str(_TOOLS) not in sys.path:
    sys.path.insert(0, str(_TOOLS))

import webview

from app import server


def _find_free_port(preferred: int = 5555) -> int:
    """Use the preferred port if free, else fall back to OS-assigned."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind(("127.0.0.1", preferred))
            return preferred
        except OSError:
            pass
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main():
    port = _find_free_port()

    flask_thread = threading.Thread(
        target=server.run,
        kwargs={"host": "127.0.0.1", "port": port, "debug": False},
        daemon=True,
    )
    flask_thread.start()

    # Wait for the server to be reachable
    deadline = time.time() + 10
    while time.time() < deadline:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.5):
                break
        except OSError:
            time.sleep(0.1)
    else:
        sys.stderr.write(f"Flask server failed to start on port {port}\n")
        sys.exit(1)

    webview.create_window(
        title="ResourcePool",
        url=f"http://127.0.0.1:{port}",
        width=1200,
        height=800,
        min_size=(800, 600),
        resizable=True,
    )
    webview.start()


if __name__ == "__main__":
    main()
