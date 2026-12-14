#!/usr/bin/env python3
"""Server uji lokal untuk versi online (meniru Vercel: file statis + /api/*, SQLite sebagai pengganti Supabase).

    python dev_server.py            -> http://localhost:3000   (PIN admin uji: 123456)

Hanya untuk pengembangan. Produksi memakai Vercel + Supabase (lihat README.md).
"""
import argparse
import mimetypes
import os
import sys
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
PUBLIC = os.path.join(HERE, "public")
os.environ.setdefault("ADMIN_PIN", "123456")
os.environ.setdefault("PYLAB_SQLITE", os.path.join(HERE, ".dev", "pylab-dev.db"))
if os.environ["PYLAB_SQLITE"] != ":memory:":
    os.makedirs(os.path.dirname(os.environ["PYLAB_SQLITE"]), exist_ok=True)
sys.path.insert(0, os.path.join(HERE, "api", "_lib"))
import app as pylab  # noqa: E402

mimetypes.add_type("application/wasm", ".wasm")
mimetypes.add_type("text/javascript", ".mjs")
mimetypes.add_type("text/javascript", ".js")


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def _headers(self, extra=None):
        for k, v in {"Cross-Origin-Opener-Policy": "same-origin", "Cross-Origin-Embedder-Policy": "require-corp",
                     "X-Content-Type-Options": "nosniff", **(extra or {})}.items():
            self.send_header(k, v)

    def _serve(self):
        parsed = urllib.parse.urlsplit(self.path)
        if parsed.path.startswith("/api/"):
            query = {k: v[-1] for k, v in urllib.parse.parse_qs(parsed.query, keep_blank_values=True).items()}
            n = int(self.headers.get("Content-Length") or 0)
            body = self.rfile.read(n) if n else b""
            req = pylab.Request(self.command, parsed.path, query, dict(self.headers.items()), body, self.client_address[0])
            status, headers, out = pylab.handle(req)
            self.send_response(status)
            self._headers(headers)
            self.send_header("Content-Length", str(len(out)))
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(out)
            return
        rel = os.path.normpath(urllib.parse.unquote(parsed.path).lstrip("/")) or "index.html"
        full = os.path.join(PUBLIC, rel)
        if not os.path.abspath(full).startswith(os.path.abspath(PUBLIC)) or not os.path.isfile(full):
            full = os.path.join(PUBLIC, "index.html")
        ctype = mimetypes.guess_type(full)[0] or "application/octet-stream"
        if ctype.startswith("text/") or ctype in ("application/javascript", "image/svg+xml"):
            ctype += "; charset=utf-8"
        with open(full, "rb") as f:
            data = f.read()
        self.send_response(200)
        self._headers({"Content-Type": ctype, "Cache-Control": "no-cache"})
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    do_GET = do_POST = do_DELETE = do_HEAD = _serve


class Server(ThreadingHTTPServer):
    daemon_threads = True


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=3000)
    args = ap.parse_args()
    print(f"PyLab online (uji lokal): http://localhost:{args.port}   PIN admin: {os.environ['ADMIN_PIN']}   DB: {os.environ['PYLAB_SQLITE']}")
    try:
        Server(("127.0.0.1", args.port), Handler).serve_forever()
    except KeyboardInterrupt:
        pass
