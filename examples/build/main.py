"""build"""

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
        image=f"fc-e2b-registry.{region(cfg)}.cr.aliyuncs.com/runtime-v2/base:v0.1.5",
        steps=[
            models.CreateTemplateStep(type="USER", args=["user"]),
            models.CreateTemplateStep(
                type="RUN", args=["printf baked > /home/user/baked-marker"]
            ),
        ],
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


def check():
    request = build_request(
        {
            "SANDBOX_REGION": "cn-hangzhou",
            "SANDBOX_TEAM_ID": "test",
        }
    )
    request.validate()
    require(
        request.body.runtime_config.sandbox_config.generation == 2,
        "Expected generation 2",
    )


def run(cfg):
    api = client(cfg)
    team = cfg["SANDBOX_TEAM_ID"]
    request = build_request(cfg)
    template = api.create_template(request).body.template_id
    require(template, "No template ID")
    print("template", template, flush=True)
    deadline = time.monotonic() + 1200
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
    with instance(cfg, template, 60) as box:
        value = box.commands.run(
            "cat /home/user/baked-marker", timeout=10
        ).stdout.strip()
        require(value == "baked", "Template smoke test failed")
        print(value)


if __name__ == "__main__":
    main(run, validate, check)
