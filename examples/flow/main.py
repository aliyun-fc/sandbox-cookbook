"""flow"""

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
            network_config=models.CreateTemplateRegistryNetworkConfig(
                vpc_id=cfg["ACR_VPC_ID"],
                v_switch_id=cfg["ACR_VSWITCH_ID"],
                security_group_id=cfg["ACR_SECURITY_GROUP_ID"],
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
    need(cfg, "SOURCE_IMAGE", "ACR_VPC_ID", "ACR_VSWITCH_ID", "ACR_SECURITY_GROUP_ID")
    check_image(cfg, cfg["SOURCE_IMAGE"])


def check_image(cfg, image):
    location = re.escape(region(cfg))
    require(
        re.fullmatch(
            rf"[a-z0-9-]+-registry-vpc\.{location}\.cr\.aliyuncs\.com/"
            r"[a-z0-9._-]+/[a-z0-9._-]+:[\w.-]+",
            image,
        ),
        "Use a same-region ACR Enterprise VPC image with an explicit tag",
    )


def check():
    cfg = {
        "SANDBOX_REGION": "cn-hangzhou",
        "SANDBOX_TEAM_ID": "test",
        "SOURCE_IMAGE": "example-registry-vpc.cn-hangzhou.cr.aliyuncs.com/team/app:v1",
        "ACR_VPC_ID": "vpc-example",
        "ACR_VSWITCH_ID": "vsw-example",
        "ACR_SECURITY_GROUP_ID": "sg-example",
    }
    check_image(cfg, cfg["SOURCE_IMAGE"])
    request = build_request(cfg)
    request.validate()
    registry = request.body.runtime_config.sandbox_config.registry_config
    require(
        registry.network_config.vpc_id == cfg["ACR_VPC_ID"]
        and registry.auth_config is None,
        "Expected VPC access",
    )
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
        value = box.commands.run("cat /etc/cookbook-release", timeout=10).stdout.strip()
        require(value == "published", "Template smoke test failed")
        print(value)


if __name__ == "__main__":
    main(run, validate, check)
