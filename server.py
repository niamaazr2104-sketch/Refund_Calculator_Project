import json
import os
import re
import subprocess
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

HOST = "0.0.0.0"
PORT = 8000
IMAGE = "refund:1.1"

stats = {
    "ok_count": 0,
    "error_count": 0,
    "seconds_total": 0.0
}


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
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(answer).encode())

    def show_page(self):
        try:
            with open("index.html", "rb") as file:
                page = file.read()

            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(page)

        except FileNotFoundError:
            self.send_error(404, "index.html not found")

    def get_value(self, query, *names):
        for name in names:
            if name in query:
                return query[name][0]
        return ""

    def calculate(self, query, path):
        start = time.time()

        try:
            price_text = self.get_value(
                query, "originalPrice", "original_price", "price"
            )
            percentage_text = self.get_value(
                query, "refundPercentage", "refund_percentage", "percentage"
            )
            fees_text = self.get_value(query, "fees")

            price = float(price_text)
            percentage = float(percentage_text)
            fees = float(fees_text)

            if not all(map(lambda x: x >= 0 and x < float("inf"),
                           [price, percentage, fees])):
                raise ValueError("Invalid input")

            if not 0 <= percentage <= 100:
                raise ValueError("Invalid input")

            # Run the C program inside the Docker container.
            run = subprocess.run(
                [
                    "docker", "run", "--rm",
                    IMAGE,
                    price_text,
                    percentage_text,
                    fees_text
                ],
                capture_output=True,
                text=True,
                timeout=20
            )

            if run.returncode != 0:
                stats["error_count"] += 1
                output = run.stderr.strip() or "C application failed"
                answer = {"ok": False, "output": output}

            else:
                c_output = run.stdout.strip()

                # For: calculate, return the formula expected by the web test
                if path == "/calculate":
                    match = re.search(
                        r"Refund Amount:\s*([0-9]+(?:\.[0-9]+)?)",
                        c_output
                    )

                    if not match:
                        raise ValueError("Could not read result from C program")

                    refund = float(match.group(1))
                    output = (
                        f"({price:g} * {percentage:g} / 100) "
                        f"- {fees:g} = {refund:g}"
                    )
                else:
                    # For: refund, return the actual C program output
                    output = c_output

                stats["ok_count"] += 1
                answer = {"ok": True, "output": output}

        except (ValueError, TypeError, IndexError):
            stats["error_count"] += 1
            answer = {"ok": False, "output": "Invalid input"}

        except subprocess.TimeoutExpired:
            stats["error_count"] += 1
            answer = {"ok": False, "output": "Docker calculation timed out"}

        except FileNotFoundError:
            stats["error_count"] += 1
            answer = {"ok": False, "output": "Docker was not found"}

        except Exception as error:
            stats["error_count"] += 1
            answer = {"ok": False, "output": str(error)}

        finally:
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