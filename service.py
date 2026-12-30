import os
from http.server import BaseHTTPRequestHandler, HTTPServer


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/ready":
            self.send_error(404)
            return
        self.server.count += 1
        fail = self.server.fault and self.server.count % 5 == 0
        self.send_response(503 if fail else 200)
        self.end_headers()
        self.wfile.write(b"busy" if fail else b"ready")


def server(host, port, fault=False):
    app = HTTPServer((host, port), Handler)
    app.count = 0
    app.fault = fault
    return app


if __name__ == "__main__":
    server("0.0.0.0", 8080, os.getenv("FAULT") == "1").serve_forever()
