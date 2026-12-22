"""traffic"""

import json
import time
from collections import Counter

import httpx
from runtime import Invalid, Sandbox, connection, instance, main, require

TTL = 270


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


INSTALL = """import hashlib, urllib.request, tarfile, shutil, os
url='https://images.devsapp.cn/e2b/traefik/v3.7.8/traefik_v3.7.8_linux_amd64.tar.gz'
digest=hashlib.sha256()
with urllib.request.urlopen(url,timeout=60) as response, open('/tmp/dist.tgz','wb') as f:
    while chunk:=response.read(1024*1024):
        f.write(chunk)
        digest.update(chunk)
if digest.hexdigest()!='dbd809b1de85d86d0718c80bedbaabd9aebaa3c6697f9e986ab5f387f4196cb7':
    raise ValueError("checksum")
with tarfile.open('/tmp/dist.tgz') as archive, open('/tmp/traefik','xb') as binary:
    shutil.copyfileobj(archive.extractfile('traefik'),binary)
os.chmod('/tmp/traefik',0o700)
"""


def routes():
    routers = {
        "default": {"rule": "PathPrefix(`/`)", "priority": 1, "service": "split"}
    }
    services = {
        "split": {
            "weighted": {
                "services": [{"name": "v1", "weight": 3}, {"name": "v2", "weight": 1}]
            }
        }
    }
    for name, port in [("v1", 8101), ("v2", 8102)]:
        routers[name] = {
            "rule": f"Header(`X-Version`, `{name}`)",
            "priority": 10,
            "service": name,
        }
        services[name] = {
            "loadBalancer": {"servers": [{"url": f"http://127.0.0.1:{port}"}]}
        }
    return {"http": {"routers": routers, "services": services}}


def template_id(cfg):
    return cfg.get("BASE_TEMPLATE", "code-interpreter-v1")


def validate(cfg):
    connection(cfg)
    require(template_id(cfg), "Set BASE_TEMPLATE")


def check():
    compile(INSTALL, "install", "exec")
    require(len(routes()["http"]["routers"]) == 3, "Invalid rules")


def run(cfg):
    with instance(
        cfg,
        template_id(cfg),
        TTL,
        Sandbox,
        internet=True,
        allowed_host="images.devsapp.cn",
    ) as box:
        box.files.write("/tmp/install.py", INSTALL)
        box.commands.run("python3 /tmp/install.py", timeout=110)
        # The file provider selects its parser by suffix. JSON is valid YAML.
        box.files.write("/tmp/routes.yml", json.dumps(routes()))
        jobs = [
            serve(box, "v1", 8101, "127.0.0.1"),
            serve(box, "v2", 8102, "127.0.0.1"),
        ]
        jobs.append(
            box.commands.run(
                "/tmp/traefik --entrypoints.web.address=:8080 --providers.file.filename=/tmp/routes.yml --global.checknewversion=false",
                background=True,
                timeout=120,
            )
        )
        try:
            for name in ("v1", "v2"):
                require(
                    get(box, 8080, {"X-Version": name}) == name, "Pinned route mismatch"
                )
                print("pinned", name)
            counts = Counter(get(box, 8080) for _ in range(12))
            require(set(counts) == {"v1", "v2"}, "Weighted routing failed")
            print(dict(counts))
        finally:
            for job in reversed(jobs):
                box.commands.kill(job.pid)


if __name__ == "__main__":
    main(run, validate, check)
