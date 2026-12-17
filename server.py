import json
import os
import subprocess
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

IMAGE = "refund:1.1"  
PORT = 8000

HOST = "localhost"

stats = {"ok_count": 0, "error_count": 0, "seconds_total": 0.0}


class Handler(BaseHTTPRequestHandler):

    def do_GET(self):
        url = urlparse(self.path)

        if url.path == "/":
            self.show_page()
        elif url.path == "/calculate":
            self.calculate(parse_qs(url.query))
        elif url.path == "/metrics":
            self.show_metrics()
        else:
            self.send_error(404)

    def show_page(self):
        with open("index.html", "rb") as f:
            page = f.read()
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        self.wfile.write(page)

    # Run: docker run --rm expo:1.0 <base> <exponent>
    def calculate(self, query):
        original_price = query.get("original_price", [""])[0]
        refund_percentage = query.get("refund_percentage", [""])[0]
        fees = query.get("fees", [""])[0]

        start = time.time()
        run = subprocess.run(
            ["docker", "run", "--rm", IMAGE, original_price, refund_percentage, fees],
            capture_output=True, text=True, timeout=20
        )
        stats["seconds_total"] += time.time() - start

        if run.returncode == 0:
            stats["ok_count"] += 1
            answer = {"ok": True, "output": run.stdout.strip()}
        else:
            stats["error_count"] += 1
            answer = {"ok": False, "output": run.stderr.strip() or "Something went wrong."}

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(answer).encode())

print("Open http://localhost:%d in your browser (Ctrl+C to stop)" % PORT)
HTTPServer((HOST, PORT), Handler).serve_forever()