"""Standalone HTTP service for the infrastructure demonstration."""

import json
import os
import subprocess
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit


HOME = """<!doctype html>
<html lang="en">
<meta charset="utf-8">
<title>Cloud Infrastructure Demo</title>
<h1>Cloud Infrastructure Demo</h1>
<p>Standalone HTTP service for the ENIAD cloud project.</p>
<ul><li><a href="/healthz">Service health</a></li>
<li><a href="/readyz">Database readiness</a></li></ul>
</html>
""".encode()


def database_ready():
    env = {
        **os.environ,
        "PGCONNECT_TIMEOUT": "2",
        "PGOPTIONS": "-c default_transaction_read_only=on -c statement_timeout=2000",
    }
    try:
        result = subprocess.run(
            ["psql", "-X", "-w", "-A", "-t", "-v", "ON_ERROR_STOP=1", "-c", "SELECT 1"],
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            timeout=4,
        )
    except (OSError, subprocess.TimeoutExpired):
        return False
    return result.returncode == 0 and result.stdout.strip() == b"1"


def json_response(http_status, **data):
    return http_status, "application/json", json.dumps(data).encode()


def route(path):
    if path == "/":
        return 200, "text/html; charset=utf-8", HOME
    if path == "/healthz":
        return json_response(200, status="ok")
    if path == "/readyz":
        if not os.environ.get("PGHOST"):
            return json_response(200, status="ok", database="disabled")
        if database_ready():
            return json_response(200, status="ok", database="available")
        return json_response(503, status="unavailable", database="unavailable")
    return json_response(404, status="not_found")


class DemoHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.respond(include_body=True)

    def do_HEAD(self):
        self.respond(include_body=False)

    def respond(self, include_body):
        status, content_type, body = route(urlsplit(self.path).path)
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if include_body:
            self.wfile.write(body)

    def log_message(self, format, *args):
        # Keep request targets and query parameters out of the demo logs.
        pass


if __name__ == "__main__":
    with ThreadingHTTPServer(("0.0.0.0", 8080), DemoHandler) as server:
        server.serve_forever()
