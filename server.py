# Author: Student 2
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

import file_handler
from analyzer import TextAnalyzer

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
TEMPLATE = os.path.join(BASE_DIR, "templates", "index.html")
MAX_BODY = 6 * 1024 * 1024
CONTENT_TYPES = {
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".ico": "image/x-icon",
}
EXPORTS = {
    "txt": ("text/plain; charset=utf-8", "txt"),
    "csv": ("text/csv; charset=utf-8", "csv"),
    "json": ("application/json; charset=utf-8", "json"),
}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def send_bytes(self, status, content_type, body, extra=None):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        if extra:
            for key in extra:
                self.send_header(key, extra[key])
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_bytes(status, "application/json; charset=utf-8", body)

    def read_body(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            raise file_handler.TextAnalyzerError("Bad Content-Length header.")
        if length > MAX_BODY:
            raise file_handler.TextAnalyzerError("Request is too large (limit is 5 MB).")
        return self.rfile.read(length)

    def read_json(self):
        raw = self.read_body()
        try:
            data = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise file_handler.TextAnalyzerError("Request body is not valid JSON.")
        if not isinstance(data, dict):
            raise file_handler.TextAnalyzerError("Request body must be a JSON object.")
        return data

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/" or path == "/index.html":
            self.serve_file(TEMPLATE, ".html")
        elif path == "/api/health":
            self.send_json(200, {"status": "ok"})
        elif path.startswith("/static/"):
            relative = path[len("/static/"):]
            full = os.path.normpath(os.path.join(STATIC_DIR, relative))
            if not full.startswith(STATIC_DIR + os.sep):
                self.send_json(403, {"error": "Forbidden."})
                return
            self.serve_file(full, os.path.splitext(full)[1])
        else:
            self.send_json(404, {"error": "Not found."})

    def serve_file(self, full, extension):
        try:
            with open(full, "rb") as file:
                body = file.read()
        except OSError:
            self.send_json(404, {"error": "Not found."})
            return
        content_type = CONTENT_TYPES.get(extension, "text/html; charset=utf-8")
        self.send_bytes(200, content_type, body)

    def do_POST(self):
        path = urlparse(self.path).path
        try:
            if path == "/api/analyze":
                data = self.read_json()
                analyzer = TextAnalyzer(data.get("text", ""), data.get("language", "auto"))
                self.send_json(200, analyzer.analyze().to_dict())
            elif path == "/api/search":
                data = self.read_json()
                analyzer = TextAnalyzer(data.get("text", ""), data.get("language", "auto"))
                analyzer.validate()
                self.send_json(200, analyzer.search_word(str(data.get("word", ""))))
            elif path == "/api/export":
                data = self.read_json()
                kind = str(data.get("format", "txt")).lower()
                if kind not in EXPORTS:
                    raise file_handler.TextAnalyzerError("Unknown export format.")
                analyzer = TextAnalyzer(data.get("text", ""), data.get("language", "auto"))
                report = analyzer.analyze()
                if kind == "json":
                    content = report.to_json()
                elif kind == "csv":
                    content = report.to_csv()
                else:
                    content = report.to_text()
                content_type, extension = EXPORTS[kind]
                body = content.encode("utf-8")
                if kind == "csv":
                    body = b"\xef\xbb\xbf" + body
                headers = {"Content-Disposition": "attachment; filename=text_analyzer_report." + extension}
                self.send_bytes(200, content_type, body, headers)
            elif path == "/api/upload":
                raw = self.read_body()
                self.send_json(200, {"text": file_handler.decode_bytes(raw)})
            else:
                self.send_json(404, {"error": "Not found."})
        except file_handler.TextAnalyzerError as error:
            self.send_json(400, {"error": str(error)})
        except RecursionError:
            self.send_json(400, {"error": "Text is too complex to analyze."})
        except Exception:
            self.send_json(500, {"error": "Internal server error."})


def create_server(host, port):
    return ThreadingHTTPServer((host, port), Handler)


def run(host="127.0.0.1", port=8000):
    try:
        server = create_server(host, port)
    except OSError as error:
        print("Cannot start the server on port " + str(port) + ": " + str(error))
        return
    print("TEXT ANALYZER is running: http://" + host + ":" + str(port))
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        server.server_close()
