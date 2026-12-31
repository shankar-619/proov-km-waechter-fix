# pitwall.py
# Pit Wall: a one-page fleet dashboard served from your own computer.
# Run:  python pitwall.py     then open http://127.0.0.1:8000
# Uses only the standard library plus the repo's own code (no installs).

import json
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pitwall_data

PAGE = Path(__file__).parent / "pitwall.html"
HOST, PORT = "127.0.0.1", 8000


class PitWallHandler(BaseHTTPRequestHandler):
    """Serves the page, the fleet data, and a live 'judge this car' endpoint."""

    def _send(self, status: int, body: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _json(self, status: int, payload: dict) -> None:
        self._send(status, json.dumps(payload).encode("utf-8"), "application/json")

    def do_GET(self) -> None:
        url = urlparse(self.path)
        if url.path == "/":
            if PAGE.exists():
                self._send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
            else:
                self._send(200, b"Pit Wall server is running. Data: /api/dashboard", "text/plain")
        elif url.path == "/api/dashboard":
            self._json(200, pitwall_data.build_dashboard())
        elif url.path == "/api/evaluate":
            self._evaluate(parse_qs(url.query))
        else:
            self._json(404, {"error": "not found"})

    def _evaluate(self, query: dict) -> None:
        """Judge one car with the real rules: ?odometer=14900&last_service_km=0 (omit last for 'no reading')."""
        try:
            car = {"id": "live", "odometer": int(query["odometer"][0])}
            if "last_service_km" in query:
                car["last_service_km"] = int(query["last_service_km"][0])
        except (KeyError, ValueError):
            self._json(400, {"error": "odometer (and optional last_service_km) must be whole numbers"})
            return
        self._json(200, pitwall_data.car_status(car))

    def log_message(self, format: str, *args) -> None:
        """Keep the console quiet."""


def main() -> None:
    """Start the server and open the browser."""
    port = int(sys.argv[1]) if len(sys.argv) > 1 else PORT
    server = ThreadingHTTPServer((HOST, port), PitWallHandler)
    url = f"http://{HOST}:{port}"
    print(f"Pit Wall running at {url}  (Ctrl+C to stop)")
    webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
