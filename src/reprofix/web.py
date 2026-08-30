from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

from reprofix.patch import apply_patch, try_patch
from reprofix.runner import run_claim
from reprofix.serialize import result_to_dict
from reprofix.store import default_claim, repo_root

HOST = "127.0.0.1"
PORT = 8787


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:
        __import__("sys").stderr.write("%s - %s\n" % (self.address_string(), format % args))

    def _send(self, code: int, body: bytes, content_type: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, code: int, payload: dict) -> None:
        self._send(code, json.dumps(payload).encode(), "application/json")

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path in {"/", "/index.html"}:
            ui = repo_root() / "ui" / "index.html"
            self._send(200, ui.read_bytes(), "text/html; charset=utf-8")
            return
        if path == "/api/run":
            self._json(200, result_to_dict(run_claim(default_claim())))
            return
        self._json(404, {"error": "not found"})

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b"{}"
        try:
            body = json.loads(raw.decode() or "{}")
        except json.JSONDecodeError:
            self._json(400, {"error": "invalid json"})
            return
        try:
            claim = default_claim()
            diff = str(body.get("diff") or "")
            if path == "/api/try-patch":
                self._json(200, result_to_dict(try_patch(claim, diff)))
                return
            if path == "/api/apply-patch":
                self._json(200, result_to_dict(apply_patch(claim, diff)))
                return
        except ValueError as exc:
            self._json(400, {"error": str(exc)})
            return
        self._json(404, {"error": "not found"})


def serve(host: str = HOST, port: int = PORT) -> None:
    print(f"ReproFix UI http://{host}:{port}  repo={repo_root()}", flush=True)
    ThreadingHTTPServer((host, port), Handler).serve_forever()
