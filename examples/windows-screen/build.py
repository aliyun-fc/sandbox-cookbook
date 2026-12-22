"""Optional Windows Base build from an official regional image."""

import time

from alibabacloud_sandbox20260820 import models
from alibabacloud_sandbox20260820.client import Client
from alibabacloud_tea_openapi.models import Config
from runtime import Invalid, main, need, region, require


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
    windows = models.CreateTemplateSandboxConfig(
        generation=2, os_type="windows-osworld", image=cfg["SANDBOX_WINDOWS_IMAGE"]
    )
    runtime = models.CreateTemplateRuntimeConfig(
        cpu=16, memory_size=16384, disk_size=61440, sandbox_config=windows
    )
    body = models.CreateTemplateInput(
        name=cfg["SANDBOX_WINDOWS_TEMPLATE"],
        team_id=cfg["SANDBOX_TEAM_ID"],
        runtime_config=runtime,
    )
    return models.CreateTemplateRequest(body=body)


def validate(cfg):
    region(cfg)
    need(
        cfg,
        "SANDBOX_TEAM_ID",
        "SANDBOX_WINDOWS_IMAGE",
        "SANDBOX_WINDOWS_TEMPLATE",
        "ALIBABA_CLOUD_ACCESS_KEY_ID",
        "ALIBABA_CLOUD_ACCESS_KEY_SECRET",
    )
    build_request(cfg).validate()


def check():
    req = build_request(
        {
            "SANDBOX_TEAM_ID": "test",
            "SANDBOX_WINDOWS_TEMPLATE": "test",
            "SANDBOX_WINDOWS_IMAGE": "fixture",
        }
    )
    req.validate()
    spec = req.body.runtime_config
    require(
        spec.sandbox_config.os_type == "windows-osworld" and spec.disk_size == 61440,
        "Windows spec mismatch",
    )


def run(cfg):
    api = client(cfg)
    response = api.create_template(build_request(cfg)).body
    require(response and response.template_id, "No template ID returned")
    template = response.template_id
    print("template", template, flush=True)
    query = models.GetTemplateRequest(team_id=cfg["SANDBOX_TEAM_ID"])
    deadline = time.monotonic() + 1200
    while time.monotonic() < deadline:
        data = api.get_template(template, query).body
        require(data and data.status, "Missing template status")
        state = data.status.state
        print("state", state, flush=True)
        if state == "ready":
            print("WINDOWS_TEMPLATE=" + template)
            return
        require(
            state not in {"error", "failed", "updateFailed"}, "Template build failed"
        )
        time.sleep(10)
    raise Invalid("Build timeout. Query the existing ID before retrying.")


if __name__ == "__main__":
    main(run, validate, check)
