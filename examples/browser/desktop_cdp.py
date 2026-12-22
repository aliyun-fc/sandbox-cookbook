"""Relay the browser connection from the authenticated Sandbox port to local Chrome."""

import re
import select
import socket
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path


class DevTools(BaseHTTPRequestHandler):
    # Leave the first WebSocket frame in the socket, not in a buffered reader.
    rbufsize = 0

    def do_GET(self):
        if (
            self.path != target
            or self.headers.get("Upgrade", "").lower() != "websocket"
        ):
            self.send_error(404)
            return
        with socket.create_connection(("127.0.0.1", 9222), timeout=10) as chrome:
            # Chrome requires a local Host. Forward only the WebSocket handshake.
            headers = [
                f"GET {target} HTTP/1.1",
                "Host: 127.0.0.1:9222",
                "Connection: Upgrade",
                "Upgrade: websocket",
                "Sec-WebSocket-Version: 13",
                "Sec-WebSocket-Key: " + self.headers["Sec-WebSocket-Key"],
            ]
            chrome.sendall(("\r\n".join(headers) + "\r\n\r\n").encode("ascii"))
            streams = [chrome, self.connection]
            while True:
                ready, _, _ = select.select(streams, [], [], 25)
                if not ready:
                    return
                for src in ready:
                    data = src.recv(65536)
                    if not data:
                        return
                    (self.connection if src is chrome else chrome).sendall(data)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    target = sys.argv[1]
    if not re.fullmatch(r"/devtools/browser/[a-f0-9-]{36}", target):
        raise ValueError("Invalid Chrome debugger path")
    with HTTPServer(("127.0.0.1", 3000), DevTools) as server:
        Path("/tmp/cookbook-cdp-ready").touch()
        server.serve_forever()
