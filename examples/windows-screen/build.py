"""Find a ready Windows Base template or create a separate Team template."""

import re
import time

from alibabacloud_sandbox20260820 import models
from alibabacloud_sandbox20260820.client import Client
from alibabacloud_tea_openapi.models import Config
from runtime import Invalid, main, need, region, require

REPOSITORY = "fc-e2b-windows"
HANGZHOU_IMAGE = "fc-e2b-registry.cn-hangzhou.cr.aliyuncs.com/runtime-v2/fc-e2b-windows:winserver2025-spike-master-alignment-20260923-f87c466957e4d6c12688a29d"
NAME = "SANDBOX_WINDOWS_TEMPLATE"
IMAGE = "SANDBOX_WINDOWS_IMAGE"
SETTING = "WINDOWS_TEMPLATE="
OS_TYPE = "windows-osworld"


def image(cfg):
    site = region(cfg)
    value = cfg.get(IMAGE) or (HANGZHOU_IMAGE if site == "cn-hangzhou" else "")
    prefix = f"fc-e2b-registry.{site}.cr.aliyuncs.com/runtime-v2/{REPOSITORY}:"
    require(
        value.startswith(prefix)
        and re.fullmatch(r"[\w][\w.-]{0,127}", value[len(prefix) :], re.ASCII),
        f"Check {IMAGE} against the official image and tag in this region",
    )
    return value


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
        generation=2, os_type=OS_TYPE, image=image(cfg)
    )
    runtime = models.CreateTemplateRuntimeConfig(
        cpu=16, memory_size=16384, disk_size=61440, sandbox_config=sandbox
    )
    body = models.CreateTemplateInput(
        name=cfg[NAME], team_id=cfg["SANDBOX_TEAM_ID"], runtime_config=runtime
    )
    return models.CreateTemplateRequest(body=body)


def validate(cfg):
    need(
        cfg,
        "SANDBOX_TEAM_ID",
        "ALIBABA_CLOUD_ACCESS_KEY_ID",
        "ALIBABA_CLOUD_ACCESS_KEY_SECRET",
    )
    image(cfg)
    if cfg.get(NAME):
        require(
            re.fullmatch(r"[a-z][a-z0-9-]{0,61}[a-z0-9]", cfg[NAME]),
            f"Use a short lowercase name such as cookbook-demo for {NAME}",
        )
        build_request(cfg).validate()


def check():
    req = build_request(
        {"SANDBOX_REGION": "cn-hangzhou", "SANDBOX_TEAM_ID": "test", NAME: "test"}
    )
    req.validate()
    require(
        req.body.runtime_config.sandbox_config.image == HANGZHOU_IMAGE, "Image mismatch"
    )


def lookup(api, cfg):
    token = None
    target = image(cfg)
    while True:
        page = api.list_templates(
            models.ListTemplatesRequest(
                team_id=cfg["SANDBOX_TEAM_ID"], max_results=100, next_token=token
            )
        ).body
        require(page is not None, "No template list returned")
        for template in page.templates or []:
            named = cfg.get(NAME)
            if named and template.name != named:
                continue
            runtime = template.runtime_config
            spec = runtime and runtime.sandbox_config
            if (
                spec
                and spec.image == target
                and spec.generation == 2
                and spec.os_type == OS_TYPE
                and template.status
                and template.status.state == "ready"
            ):
                yield template.template_id
            elif named:
                raise Invalid(
                    "Name already used. Check image, generation, OS and status."
                )
        token = page.next_token
        if not token:
            break


def run(cfg):
    api = client(cfg)
    matches = list(lookup(api, cfg))
    if matches:
        for template in matches:
            print(SETTING + template)
        return
    require(
        cfg.get(NAME),
        f"No ready match. Copy from the marketplace or set {NAME} to create one.",
    )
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
            print(SETTING + template)
            return
        require(
            state not in {"error", "failed", "updateFailed"}, "Template build failed"
        )
        time.sleep(10)
    raise Invalid("Build timeout. Query the existing ID before retrying.")


if __name__ == "__main__":
    main(run, validate, check)
