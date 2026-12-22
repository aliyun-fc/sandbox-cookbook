"""chunks"""

import hashlib
import shlex
import uuid
from pathlib import Path

from runtime import Sandbox, connection, instance, main, need, require

TTL = 600
CHUNK = 25 * 1024 * 1024


def template_id(cfg):
    return cfg.get("BASE_TEMPLATE", "code-interpreter-v1")


def validate(cfg):
    connection(cfg)
    require(template_id(cfg), "Set BASE_TEMPLATE")
    need(cfg, "LOCAL_FILE")
    require(Path(cfg["LOCAL_FILE"]).expanduser().is_file(), "Check LOCAL_FILE")


def check():
    require(0 < TTL <= 600, "Invalid lifetime")


def run(cfg):
    path = Path(cfg["LOCAL_FILE"]).expanduser()
    folder = "/tmp/upload-" + uuid.uuid4().hex
    target = "/tmp/" + path.name
    with instance(cfg, template_id(cfg), TTL, Sandbox) as box:
        box.files.make_dir(folder)
        digest = hashlib.sha256()
        count = 0
        with path.open("rb") as stream:
            while block := stream.read(CHUNK):
                box.files.write(
                    f"{folder}/chunk_{count:06d}",
                    block,
                    use_octet_stream=True,
                    request_timeout=300,
                )
                digest.update(block)
                count += 1
        quoted = shlex.quote(target)
        if count:
            box.commands.run(f"cat {folder}/chunk_* > {quoted}", timeout=300)
        else:
            box.files.write(target, b"")
        remote = box.commands.run(f"sha256sum < {quoted}", timeout=300).stdout.split()[
            0
        ]
        require(remote == digest.hexdigest(), "Digest mismatch")
        box.commands.run(f"rm -rf -- {folder}", timeout=30)
        print("uploaded", target, "chunks", count, "sha256", remote)


if __name__ == "__main__":
    main(run, validate, check)
