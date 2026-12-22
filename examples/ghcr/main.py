"""ghcr"""

import re
import time
import uuid

from alibabacloud_sandbox20260820 import models
from alibabacloud_sandbox20260820.client import Client
from alibabacloud_tea_openapi.models import Config
from runtime import Invalid, connection, instance, main, need, region, require


def client(cfg):
    site = region(cfg)
    return Client(
        Config(
            access_key_id=cfg["ALIBABA_CLOUD_ACCESS_KEY_ID"],
            access_key_secret=cfg["ALIBABA_CLOUD_ACCESS_KEY_SECRET"],
            security_token=cfg.get("ALIBABA_CLOUD_SECURITY_TOKEN"),
            region_id=site,
            endpoint=f"sandbox.{site}.aliyuncs.com",
            connect_timeout=10000,
            read_timeout=30000,
        )
    )


def build_request(cfg):
    sandbox = models.CreateTemplateSandboxConfig(
        generation=2,
        image=cfg["SOURCE_IMAGE"],
        registry_config=models.CreateTemplateRegistryConfig(
            auth_config=models.CreateTemplateRegistryAuthConfig(
                user_name=cfg["GHCR_USERNAME"],
                password=cfg["GHCR_PASSWORD"],
            ),
        ),
    )

    return models.CreateTemplateRequest(
        body=models.CreateTemplateInput(
            name="cookbook-" + uuid.uuid4().hex[:12],
            team_id=cfg["SANDBOX_TEAM_ID"],
            runtime_config=models.CreateTemplateRuntimeConfig(
                cpu=2, memory_size=2048, disk_size=15360, sandbox_config=sandbox
            ),
        )
    )


def validate(cfg):
    need(
        cfg,
        "ALIBABA_CLOUD_ACCESS_KEY_ID",
        "ALIBABA_CLOUD_ACCESS_KEY_SECRET",
        "SANDBOX_TEAM_ID",
    )
    region(cfg)
    connection(cfg)
    need(cfg, "SOURCE_IMAGE", "GHCR_USERNAME", "GHCR_PASSWORD")
    check_image(cfg["SOURCE_IMAGE"])


def check_image(image):
    require(
        re.fullmatch(
            r"ghcr\.io/[a-z0-9][a-z0-9-]*/"
            r"(?:[a-z0-9]+(?:[._-]+[a-z0-9]+)*/)*"
            r"[a-z0-9]+(?:[._-]+[a-z0-9]+)*:[A-Za-z0-9_][A-Za-z0-9_.-]{0,127}",
            image,
        ),
        "Use ghcr.io/owner/image:tag with a lowercase path and explicit tag",
    )


def check():
    cfg = {
        "SANDBOX_TEAM_ID": "test",
        "SOURCE_IMAGE": "ghcr.io/example/app:v1",
        "GHCR_USERNAME": "example",
        "GHCR_PASSWORD": "offline",
    }
    check_image(cfg["SOURCE_IMAGE"])
    request = build_request(cfg)
    request.validate()
    sandbox = request.body.runtime_config.sandbox_config
    registry = sandbox.registry_config
    require(
        registry.auth_config.user_name == cfg["GHCR_USERNAME"]
        and registry.auth_config.password == cfg["GHCR_PASSWORD"]
        and registry.network_config is None,
        "Expected GHCR authentication",
    )
    require(
        sandbox.generation == 2 and sandbox.image == cfg["SOURCE_IMAGE"],
        "Expected generation 2 and the requested image",
    )


def run(cfg):
    api = client(cfg)
    team = cfg["SANDBOX_TEAM_ID"]
    request = build_request(cfg)
    template = api.create_template(request).body.template_id
    require(template, "No template ID")
    print("template", template, flush=True)
    deadline = time.monotonic() + 900
    while time.monotonic() < deadline:
        state = api.get_template(
            template, models.GetTemplateRequest(team_id=team)
        ).body.status.state
        print(state, flush=True)
        if state == "ready":
            break
        require(
            state not in ("error", "failed", "updateFailed"), "Template build failed"
        )
        time.sleep(10)
    else:
        raise Invalid("Build still pending. Inspect this template before retrying.")
    with instance(cfg, template, 900) as box:
        deadline = time.monotonic() + 90
        while (remaining := deadline - time.monotonic()) > 0:
            try:
                result = box.commands.run("echo sandbox-ok", timeout=min(60, remaining))
            except Exception:  # noqa: BLE001 - retry only the idempotent readiness probe
                time.sleep(min(3, max(0, deadline - time.monotonic())))
                continue
            require(
                result.exit_code == 0 and result.stdout.strip() == "sandbox-ok",
                "Marker mismatch",
            )
            print(result.stdout.strip())
            return
        raise Invalid("Data plane unavailable after 90 seconds")


if __name__ == "__main__":
    main(run, validate, check)
