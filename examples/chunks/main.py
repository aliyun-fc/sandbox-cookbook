"""chunks"""

import hashlib
import io
from pathlib import Path

from runtime import Sandbox, connection, instance, main, require

TTL = 240
CHUNK = 1024 * 1024


def template_id(cfg):
    return cfg.get("BASE_TEMPLATE", "code-interpreter-v1")


def validate(cfg):
    connection(cfg)
    require(template_id(cfg), "Set BASE_TEMPLATE")
    if cfg.get("LOCAL_FILE"):
        require(Path(cfg["LOCAL_FILE"]).is_file(), "Check LOCAL_FILE")


def check():
    require(0 < TTL <= 600, "Invalid lifetime")


def run(cfg):
    with instance(cfg, template_id(cfg), TTL, Sandbox, internet=False) as box:
        digest = hashlib.sha256()
        box.files.make_dir("/tmp/chunks")
        n = 0
        with (
            Path(cfg["LOCAL_FILE"]).open("rb")
            if cfg.get("LOCAL_FILE")
            else io.BytesIO(b"a" * (2 * CHUNK + 1))
        ) as source:
            while block := source.read(CHUNK):
                digest.update(block)
                box.files.write(
                    f"/tmp/chunks/part{n:09d}", block, use_octet_stream=True
                )
                n += 1
        if n:
            box.commands.run("cat /tmp/chunks/part* > /tmp/merged", timeout=45)
        else:
            box.commands.run("touch /tmp/merged", timeout=10)
        remote = box.commands.run("sha256sum /tmp/merged", timeout=45).stdout.split()[0]
        require(remote == digest.hexdigest(), "Digest mismatch")
        print("chunks", n, "digest matched")


if __name__ == "__main__":
    main(run, validate, check)
