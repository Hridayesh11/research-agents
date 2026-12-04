import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from google.genai import errors

from main import generate_report


class ResearchHandler(BaseHTTPRequestHandler):
    def send_content(self, status, content_type, content):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(content)

    def send_json(self, status, data):
        self.send_content(status, "application/json; charset=utf-8", json.dumps(data).encode())

    def do_GET(self):
        if self.path != "/":
            self.send_error(404)
            return
        page = Path(__file__).with_name("research.html").read_bytes()
        self.send_content(200, "text/html; charset=utf-8", page)

    def do_POST(self):
        if self.path != "/api/report":
            self.send_error(404)
            return
        if self.headers.get_content_type() != "application/json":
            self.send_json(415, {"error": "Expected a JSON request."})
            return

        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 8192:
                raise ValueError
            data = json.loads(self.rfile.read(size))
        except ValueError:
            self.send_json(400, {"error": "The request is missing or invalid."})
            return

        topic = data.get("topic") if isinstance(data, dict) else None
        if not isinstance(topic, str) or not 1 <= len(topic.strip()) <= 300:
            self.send_json(400, {"error": "Enter a research topic between 1 and 300 characters."})
            return

        try:
            report, approved = generate_report(topic.strip())
        except ValueError as error:
            self.send_json(500, {"error": str(error)})
        except errors.APIError as error:
            self.send_json(502, {"error": f"Gemini request failed ({error.code}). Please try again."})
        except Exception as error:
            self.log_error("Report generation failed: %s", type(error).__name__)
            self.send_json(500, {"error": "Could not generate the report. Check the connection and try again."})
        else:
            self.send_json(200, {"report": report, "approved": approved})


if __name__ == "__main__":
    configured_port = os.environ.get("PORT")
    address = ("0.0.0.0", int(configured_port)) if configured_port else ("127.0.0.1", 8765)
    with ThreadingHTTPServer(address, ResearchHandler) as server:
        host, port = server.server_address
        print(f"Research and Report Assistant is listening at http://{host}:{port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
