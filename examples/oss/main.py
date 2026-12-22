"""oss"""

import hashlib
import re
import uuid
from pathlib import Path

import oss2
from runtime import Sandbox, connection, instance, main, need, region, require

TTL = 300
FETCH = """import hashlib, os, urllib.request
digest = hashlib.sha256()
with urllib.request.urlopen(os.environ['SIGNED'], timeout=60) as response, open('/tmp/file', 'wb') as file:
    while block := response.read(1024*1024):
        digest.update(block)
        file.write(block)
print(digest.hexdigest())
"""


def template_id(cfg):
    return cfg.get("BASE_TEMPLATE", "code-interpreter-v1")


def validate(cfg):
    connection(cfg)
    require(template_id(cfg), "Set BASE_TEMPLATE")
    need(
        cfg,
        "OSS_BUCKET",
        "LOCAL_FILE",
        "ALIBABA_CLOUD_ACCESS_KEY_ID",
        "ALIBABA_CLOUD_ACCESS_KEY_SECRET",
        "ALIBABA_CLOUD_SECURITY_TOKEN",
    )
    require(
        re.fullmatch(r"[a-z0-9][a-z0-9-]{1,61}[a-z0-9]", cfg["OSS_BUCKET"]),
        "Check OSS_BUCKET",
    )
    require(Path(cfg["LOCAL_FILE"]).is_file(), "Check LOCAL_FILE")


def check():
    compile(FETCH, "fetch", "exec")


def run(cfg):
    host = f"{cfg['OSS_BUCKET']}.oss-{region(cfg)}.aliyuncs.com"
    with instance(
        cfg, template_id(cfg), TTL, Sandbox, internet=True, allowed_host=host
    ) as box:
        auth = oss2.StsAuth(
            cfg["ALIBABA_CLOUD_ACCESS_KEY_ID"],
            cfg["ALIBABA_CLOUD_ACCESS_KEY_SECRET"],
            cfg["ALIBABA_CLOUD_SECURITY_TOKEN"],
        )
        name = cfg["OSS_BUCKET"]
        bucket = oss2.Bucket(auth, "https://oss-" + region(cfg) + ".aliyuncs.com", name)
        key = "cookbook/" + uuid.uuid4().hex
        path = Path(cfg["LOCAL_FILE"])
        digest = hashlib.sha256()
        with path.open("rb") as source:
            while block := source.read(1024 * 1024):
                digest.update(block)
        bucket.put_object_from_file(
            key, str(path), headers={"x-oss-forbid-overwrite": "true"}
        )
        try:
            url = bucket.sign_url("GET", key, 180)
            box.files.write("/tmp/fetch.py", FETCH)
            got = box.commands.run(
                "python3 /tmp/fetch.py", envs={"SIGNED": url}, timeout=130
            )
            require(got.stdout.strip() == digest.hexdigest(), "Digest mismatch")
            print("digest matched")
        finally:
            bucket.delete_object(key)
            print("object deleted")


if __name__ == "__main__":
    main(run, validate, check)
