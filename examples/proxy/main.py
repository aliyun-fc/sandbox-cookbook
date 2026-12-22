"""proxy"""

import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread

import httpx
from runtime import Invalid, Sandbox, connection, instance, main, require

TTL = 90


def get(box, port, headers=None):
    url = "https://" + box.get_host(port) + "/"
    require(box.traffic_access_token, "Missing traffic token")
    auth = {"e2b-traffic-access-token": box.traffic_access_token}
    for attempt in range(15):
        try:
            response = httpx.get(url, headers={**(headers or {}), **auth}, timeout=3)
            if response.status_code == 200:
                return response.text.strip()
        except httpx.TransportError:
            pass
        time.sleep(0.4)
    raise Invalid("Backend not ready")


def serve(box, name, port, bind):
    path = "/tmp/" + name
    box.files.make_dir(path)
    box.files.write(path + "/index.html", name)
    return box.commands.run(
        f"python3 -m http.server {port} --bind {bind}",
        cwd=path,
        background=True,
        timeout=120,
    )


def template_id(cfg):
    return cfg.get("BASE_TEMPLATE", "code-interpreter-v1")


def validate(cfg):
    connection(cfg)
    require(template_id(cfg), "Set BASE_TEMPLATE")


def check():
    require(0 < TTL <= 600, "Invalid lifetime")


def run(cfg):
    with instance(cfg, template_id(cfg), TTL, Sandbox, internet=False) as box:
        job = serve(box, "preview", 8080, "0.0.0.0")

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                if self.headers.get("Host") != "demo.local" or self.path != "/":
                    self.send_error(403)
                    return
                data = get(box, 8080).encode()
                self.send_response(200)
                self.end_headers()
                self.wfile.write(data)

            def log_message(self, *args):
                pass

        try:
            with HTTPServer(("127.0.0.1", 0), Handler) as server:
                thread = Thread(target=server.serve_forever, daemon=True)
                thread.start()
                try:
                    url = f"http://127.0.0.1:{server.server_port}/"
                    with httpx.Client(trust_env=False, timeout=60) as local:
                        require(local.get(url).status_code == 403, "Host guard failed")
                        require(
                            local.get(url, headers={"Host": "demo.local"}).text
                            == "preview",
                            "Proxy failed",
                        )
                        print("preview")
                finally:
                    server.shutdown()
                    thread.join()
        finally:
            box.commands.kill(job.pid)


if __name__ == "__main__":
    main(run, validate, check)
