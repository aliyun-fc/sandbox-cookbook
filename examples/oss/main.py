"""oss"""

import hashlib
import re
import shlex
from pathlib import Path

import oss2
from runtime import Sandbox, connection, instance, main, need, region, require

TTL = 600
PART = 10 * 1024 * 1024


def template_id(cfg):
    return cfg.get("BASE_TEMPLATE", "code-interpreter-v1")


def validate(cfg):
    connection(cfg)
    require(template_id(cfg), "Set BASE_TEMPLATE")
    need(
        cfg,
        "OSS_BUCKET",
        "TRANSFER_ID",
        "LOCAL_FILE",
        "ALIBABA_CLOUD_ACCESS_KEY_ID",
        "ALIBABA_CLOUD_ACCESS_KEY_SECRET",
    )
    require(
        re.fullmatch(r"[a-z0-9][a-z0-9-]{1,61}[a-z0-9]", cfg["OSS_BUCKET"]),
        "Check OSS_BUCKET",
    )
    require(
        re.fullmatch("[a-zA-Z0-9_-]{1,80}", cfg["TRANSFER_ID"]),
        "Use a unique transfer identifier",
    )
    require(Path(cfg["LOCAL_FILE"]).expanduser().is_file(), "Check LOCAL_FILE")


def check():
    require(callable(oss2.resumable_upload), "Missing multipart support")


def credentials(cfg):
    key = cfg["ALIBABA_CLOUD_ACCESS_KEY_ID"]
    secret = cfg["ALIBABA_CLOUD_ACCESS_KEY_SECRET"]
    token = cfg.get("ALIBABA_CLOUD_SECURITY_TOKEN")
    if token:
        return oss2.StsAuth(key, secret, token, auth_version=oss2.AUTH_VERSION_4)
    return oss2.AuthV4(key, secret)


def run(cfg):
    auth = credentials(cfg)
    name = cfg["OSS_BUCKET"]
    site = region(cfg)
    host = f"oss-{site}-internal.aliyuncs.com"
    public = oss2.Bucket(auth, f"https://oss-{site}.aliyuncs.com", name, region=site)
    internal = oss2.Bucket(auth, "https://" + host, name, region=site)
    path = Path(cfg["LOCAL_FILE"]).expanduser()
    prefix = "sandbox-transfer/" + cfg["TRANSFER_ID"]
    source = f"{prefix}/input/{path.name}"
    result = f"{prefix}/result/{path.name}.sha256"
    require(
        not public.object_exists(result) and not public.object_exists(source),
        "Choose a fresh TRANSFER_ID for completed objects",
    )
    oss2.resumable_upload(
        public,
        source,
        str(path),
        multipart_threshold=PART,
        part_size=PART,
        num_threads=4,
    )
    try:
        urls = {
            "DOWNLOAD": internal.sign_url("GET", source, 3600, slash_safe=True),
            "UPLOAD": internal.sign_url("PUT", result, 3600, slash_safe=True),
        }
        with instance(
            cfg,
            template_id(cfg),
            TTL,
            Sandbox,
            internet=True,
            allowed_host=name + "." + host,
        ) as box:
            target = shlex.quote("/tmp/" + path.name)
            box.commands.run(
                f'curl -fsS "$DOWNLOAD" -o {target}',
                envs={"DOWNLOAD": urls["DOWNLOAD"]},
                timeout=300,
            )
            box.commands.run(f"sha256sum < {target} > {target}.sha256", timeout=300)
            box.commands.run(
                f'curl -fsS -X PUT -T {target}.sha256 "$UPLOAD"',
                envs={"UPLOAD": urls["UPLOAD"]},
                timeout=300,
            )
        remote = public.get_object(result).read().decode().split()[0]
        with path.open("rb") as stream:
            local = hashlib.file_digest(stream, "sha256").hexdigest()
        require(remote == local, "Result digest mismatch")
        print("result verified", remote)
    finally:
        try:
            public.delete_object(result)
        finally:
            public.delete_object(source)
        print("transfer objects deleted")


if __name__ == "__main__":
    main(run, validate, check)
