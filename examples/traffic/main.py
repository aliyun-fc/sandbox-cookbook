"""traffic"""

import json
import time
from collections import Counter

import httpx
from runtime import Invalid, Sandbox, connection, instance, main, require

TTL = 600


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
    box.files.write(path + "/index.html", "backend=" + name)
    return box.commands.run(
        f"python3 -m http.server {port} --bind {bind}",
        cwd=path,
        background=True,
        timeout=600,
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


def routes(w1=100, w2=0):
    routers = {
        "default": {"rule": "PathPrefix(`/`)", "priority": 1, "service": "split"}
    }
    services = {
        "split": {
            "weighted": {
                "services": [{"name": "v1", "weight": w1}, {"name": "v2", "weight": w2}]
            }
        }
    }
    for name, port in [("v1", 9000), ("v2", 9001)]:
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
    return cfg.get("BASE_TEMPLATE", "base")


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
        jobs = []

        def start(name, port):
            jobs.append(serve(box, name, port, "127.0.0.1"))
            box.commands.run(
                f"curl --retry 10 --retry-connrefused --retry-delay 1 -fsS http://127.0.0.1:{port}/ | grep -Fx backend={name}",
                timeout=25,
            )

        def weights(first):
            box.files.write("/tmp/routes.yml", json.dumps(routes(first, 100 - first)))

        try:
            start("v1", 9000)
            box.files.write("/tmp/install.py", INSTALL)
            box.commands.run("python3 /tmp/install.py", timeout=110)
            weights(100)
            jobs.append(
                box.commands.run(
                    "/tmp/traefik --entrypoints.web.address=:8080 --providers.file.filename=/tmp/routes.yml --providers.file.watch=true --global.checknewversion=false",
                    background=True,
                    timeout=600,
                )
            )
            require(get(box, 8080) == "backend=v1", "Entry not ready")
            token = box.traffic_access_token
            with httpx.Client(
                headers={"e2b-traffic-access-token": token}, timeout=8
            ) as client:

                def sample(version=None):
                    hits = Counter()
                    url = "https://" + box.get_host(8080) + "/"
                    for _ in range(100):
                        response = client.get(
                            url, headers={"X-Version": version} if version else {}
                        )
                        response.raise_for_status()
                        hits[response.text.strip().removeprefix("backend=")] += 1
                    require(hits["v1"] + hits["v2"] == 100, "Unexpected backend")
                    print(version or "weighted", dict(hits))
                    return hits

                require(sample()["v1"] == 100, "Baseline mismatch")
                start("v2", 9001)
                for first in (100, 70, 30):
                    weights(first)
                    time.sleep(3)
                    require(abs(sample()["v1"] - first) <= 12, "Weight mismatch")
                for name in ("v1", "v2"):
                    require(sample(name)[name] == 100, "Header routing failed")
        finally:
            for job in reversed(jobs):
                box.commands.kill(job.pid)


if __name__ == "__main__":
    main(run, validate, check)
