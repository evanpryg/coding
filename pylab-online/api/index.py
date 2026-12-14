"""Pintu masuk fungsi serverless Vercel. Semua /api/* diarahkan ke sini oleh vercel.json
(jalur asli dikirim lewat parameter ?p=...)."""
import os
import sys
import urllib.parse
from http.server import BaseHTTPRequestHandler

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_lib"))
import app as pylab  # noqa: E402


class handler(BaseHTTPRequestHandler):
    def _serve(self):
        parsed = urllib.parse.urlsplit(self.path)
        query = {k: v[-1] for k, v in urllib.parse.parse_qs(parsed.query, keep_blank_values=True).items()}
        p = query.pop("p", None)
        path = "/api/" + p.strip("/") if p is not None else parsed.path
        n = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(n) if n else b""
        fwd = (self.headers.get("x-forwarded-for") or "").split(",")[0].strip()
        ip = self.headers.get("x-real-ip") or fwd or self.client_address[0]
        req = pylab.Request(self.command, path, query, dict(self.headers.items()), body, ip)
        status, headers, out = pylab.handle(req)
        self.send_response(status)
        for k, v in headers.items():
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(out)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(out)

    do_GET = do_POST = do_DELETE = do_HEAD = _serve

    def log_message(self, *a):
        pass
