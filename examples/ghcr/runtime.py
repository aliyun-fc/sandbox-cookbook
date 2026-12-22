"""Local copy so this example can be extracted without installing the repository."""

import argparse
import os
import re
import sys
from contextlib import contextmanager
from pathlib import Path

from dotenv import dotenv_values
from e2b import Sandbox

HERE = Path(__file__).resolve().parent


class Invalid(Exception):
    """Safe, value-free configuration error."""


def require(condition, message):
    if not condition:
        raise Invalid(message)


def load():
    # Never discover an unrelated parent .env after copying a project.
    root = HERE.parent.parent
    paths = [HERE / ".env"]
    if (root / ".cookbook").is_file() and HERE.parent.name == "examples":
        paths.insert(0, root / ".env")
    cfg = {}
    for path in paths:
        if path.is_file():
            cfg.update(
                {k: v for k, v in dotenv_values(path, interpolate=False).items() if v}
            )
    cfg.update({k: v for k, v in os.environ.items() if v})
    return cfg


def need(cfg, *names):
    missing = [key for key in names if not cfg.get(key, "").strip()]
    require(not missing, "Missing " + ", ".join(missing))


def region(cfg):
    value = cfg.get("SANDBOX_REGION") or cfg.get("E2B_DOMAIN", "").split(".")[0]
    require(
        value == "cn-hongkong"
        or (
            re.fullmatch(r"cn-[a-z0-9-]+", value)
            and not value.startswith("cn-hongkong")
        ),
        "Use cn-hongkong or a supported mainland China SANDBOX_REGION",
    )
    return value


def connection(cfg):
    need(cfg, "E2B_API_KEY")
    domain = region(cfg) + ".sandbox.aliyuncs.com"
    url = "https://api." + domain
    require(cfg.get("E2B_DOMAIN", domain) == domain, "E2B_DOMAIN region mismatch")
    require(
        cfg.get("E2B_API_URL", url).rstrip("/") == url, "E2B_API_URL region mismatch"
    )
    require(
        not cfg.get("E2B_SANDBOX_URL")
        and cfg.get("E2B_DEBUG", "false").lower() == "false",
        "Disable E2B_SANDBOX_URL and E2B_DEBUG",
    )
    return {
        "api_key": cfg["E2B_API_KEY"],
        "api_url": url,
        "domain": domain,
        "request_timeout": 90,
        "retries": 0,
    }


@contextmanager
def instance(
    cfg,
    template,
    ttl,
    sdk=Sandbox,
    internet=False,
    allowed_host=None,
    *,
    envs=None,
    public_port=False,
    request_timeout=90,
):
    require(bool(template), "Set a ready template in this region and Team")
    network = {"allow_public_traffic": public_port}
    if allowed_host:
        hosts = [allowed_host] if isinstance(allowed_host, str) else list(allowed_host)
        network.update(allow_out=hosts, deny_out=["0.0.0.0/0"])
    opts = connection(cfg)
    opts["request_timeout"] = request_timeout
    box = sdk.create(
        template=template,
        timeout=ttl,
        envs=envs,
        secure=True,
        allow_internet_access=internet,
        network=network,
        **opts,
    )
    try:
        print("Created", box.sandbox_id, flush=True)
        yield box
    finally:
        print("Releasing", box.sandbox_id, flush=True)
        require(box.kill(), "Release unconfirmed. Check the console.")
        print("Released")


def execute(box, code):
    result = box.run_code(code, language="python", timeout=40)
    require(
        not result.error, "Interpreter failed. Check code and template dependencies."
    )
    return "".join(result.logs.stdout).strip()


def artifact(name, data):
    target = HERE / "output"
    target.mkdir(exist_ok=True)
    path = target / name
    with path.open("xb") as file:
        file.write(data)
    print("Saved", path.name, len(data), "bytes")


def main(run, validate, check):
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", action="store_true", help="Use cloud resources")
    parser.add_argument(
        "--preflight", action="store_true", help="Check configuration offline"
    )
    args = parser.parse_args()
    try:
        check()
        if args.run or args.preflight:
            cfg = load()
            validate(cfg)
            if args.run:
                run(cfg)
        print("PASS" if args.run else "CONFIG OK" if args.preflight else "OFFLINE OK")
    except Invalid as error:
        sys.exit(str(error))
    except Exception as error:  # noqa: BLE001 - sanitize at the CLI boundary
        # SDK errors can contain URLs, headers, command arguments or file contents.
        sys.exit(
            type(error).__name__
            + ": check prerequisites, permissions and resource state"
        )
