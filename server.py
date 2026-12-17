import json
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

PORT = 8000
HOST = "0.0.0.0"

stats = {"ok_count": 0, "error_count": 0, "seconds_total": 0.0}


class Handler(BaseHTTPRequestHandler):

    def do_GET(self):
        url = urlparse(self.path)

        if url.path == "/":
            self.show_page()
        elif url.path in ("/calculate", "/refund"):
            self.calculate(parse_qs(url.query), url.path)
        elif url.path == "/metrics":
            self.show_metrics()
        else:
            self.send_error(404)

    def send_json(self, answer):
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(answer).encode())

    def show_page(self):
        try:
            with open("index.html", "rb") as f:
                page = f.read()

            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(page)
        except FileNotFoundError:
            self.send_error(404, "index.html not found")

    def calculate(self, query, path):
        start = time.time()

        try:
            price = float(
                query.get("originalPrice",
                query.get("original_price",
                query.get("price", [""])))[0]
            )

            percentage = float(
                query.get("refundPercentage",
                query.get("refund_percentage",
                query.get("percentage", [""])))[0]
            )

            fees = float(query.get("fees", [""])[0])

            if price < 0 or fees < 0 or not 0 <= percentage <= 100:
                raise ValueError("Invalid input")

            if not all(map(lambda x: x < float("inf"), [price, percentage, fees])):
                raise ValueError("Invalid input")

            gross_refund = price * percentage / 100
            refund = max(0, gross_refund - fees)

            if path == "/calculate":
                output = (
                    f"({price:g} * {percentage:g} / 100) - {fees:g} = {refund:g}"
                )
            else:
                output = f"Refund Amount: {refund:.2f} EUR"

            stats["ok_count"] += 1
            answer = {"ok": True, "output": output}

        except (ValueError, TypeError, IndexError):
            stats["error_count"] += 1
            answer = {"ok": False, "output": "Invalid input"}

        stats["seconds_total"] += time.time() - start
        self.send_json(answer)

    def show_metrics(self):
        data = (
            f"refund_ok_count {stats['ok_count']}\n"
            f"refund_error_count {stats['error_count']}\n"
            f"refund_seconds_total {stats['seconds_total']}\n"
        )

        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(data.encode())


print(f"Open http://localhost:{PORT} in your browser (Ctrl+C to stop)")
HTTPServer((HOST, PORT), Handler).serve_forever()
