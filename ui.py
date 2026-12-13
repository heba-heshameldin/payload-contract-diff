"""Local-only interactive viewer. Run from the repository with python ui.py."""
import csv
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import secrets
from tempfile import TemporaryDirectory
import webbrowser

from payload_diff import diff, load

TOKEN = secrets.token_hex(24)
PAGE = Path(__file__).with_name("index.html").read_text(encoding="utf8").replace("TOKEN", TOKEN)


def evaluate(values):
    a, b, keys, fields, tolerance = values
    with TemporaryDirectory() as folder:
        paths = [Path(folder) / name for name in ("source", "target")]
        for path, data in zip(paths, (a, b)):
            path.write_text(data, encoding="utf8")
        return diff(load(paths[0]), load(paths[1]))


class Viewer(BaseHTTPRequestHandler):
    def reply(self, status, data, kind="application/json"):
        self.send_response(status)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(data.encode())

    def do_GET(self):
        if self.path != "/" or self.headers.get("Host") != self.server.address:
            return self.reply(404, "{}")
        self.reply(200, PAGE, "text/html")

    def do_POST(self):
        if (self.path != "/compare" or self.headers.get("Host") != self.server.address
                or self.headers.get("X-Session") != TOKEN):
            return self.reply(403, "{}")
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 24000000:
                raise ValueError("Request too large or empty")
            report = evaluate(json.loads(self.rfile.read(size)))
            self.reply(200, json.dumps(report))
        except (OSError, ValueError, TypeError, AttributeError, RecursionError, csv.Error) as exc:
            self.reply(400, json.dumps({"error": str(exc)}))


if __name__ == "__main__":
    with HTTPServer(("127.0.0.1", 0), Viewer) as server:
        server.address = "127.0.0.1:" + str(server.server_port)
        url = "http://" + server.address + "/"
        print(url, flush=True)
        webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
