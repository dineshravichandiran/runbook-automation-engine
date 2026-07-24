"""A real, tiny HTTP service — genuinely listening on a port, so the
health check is a real socket connection, not a simulated flag."""
import http.server
import os

pid_file = os.path.join(os.path.dirname(__file__), "toy_service.pid")
with open(pid_file, "w") as f:
    f.write(str(os.getpid()))


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ok\n")

    def log_message(self, format, *args):
        pass


http.server.HTTPServer(("127.0.0.1", 8099), Handler).serve_forever()
