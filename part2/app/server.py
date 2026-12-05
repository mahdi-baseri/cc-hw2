import json
import os
import socket
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from app.queue import join, take


class QueueServer(ThreadingHTTPServer):
    request_queue_size = 256
    daemon_threads = True


def serve(host: str, port: int, data_dir: str) -> None:
    queue_path = Path(data_dir) / "queue.txt"

    class Handler(BaseHTTPRequestHandler):
        def reply(self, status: int, text: str) -> None:
            body = text.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("X-Replica", socket.gethostname())
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            if self.path == "/health":
                self.reply(200, "ok")
            else:
                self.reply(404, "not found")

        def do_POST(self) -> None:
            try:
                if self.path == "/join":
                    length = int(self.headers.get("Content-Length", "0"))
                    if length <= 0 or length > 65536:
                        raise ValueError("invalid body")
                    payload = json.loads(self.rfile.read(length))
                    if not isinstance(payload, dict):
                        raise ValueError("invalid body")
                    ticket = join(queue_path, payload.get("name"))
                    self.reply(200, str(ticket))
                elif self.path == "/next":
                    self.reply(200, take(queue_path))
                else:
                    self.reply(404, "not found")
            except (ValueError, UnicodeError):
                self.reply(400, "invalid name")
            except LookupError:
                self.reply(404, "empty")
            except OSError:
                self.reply(500, "storage error")

    with QueueServer((host, port), Handler) as server:
        server.serve_forever()


def main() -> None:
    port = int(os.environ.get("PORT", "8000"))
    data_dir = os.environ.get("DATA_DIR", "/data")
    serve("0.0.0.0", port, data_dir)


if __name__ == "__main__":
    main()
