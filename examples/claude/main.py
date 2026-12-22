"""claude"""

import re

from runtime import Sandbox, connection, instance, main, need, require

TTL = 240


DEFAULT_MODEL = "qwen3.6-flash"


def bailian_host(cfg):
    workspace = cfg.get("BAILIAN_WORKSPACE_ID", "")
    if not workspace:
        return "dashscope.aliyuncs.com"
    require(
        re.fullmatch(r"[a-z0-9][a-z0-9-]{0,61}[a-z0-9]", workspace)
        and workspace not in {"token-plan", "trial"},
        "Expected a Beijing Bailian workspace ID, not a URL",
    )
    return f"{workspace}.cn-beijing.maas.aliyuncs.com"


def model_id(cfg, field="BAILIAN_MODEL"):
    model = cfg.get(field) or cfg.get("BAILIAN_MODEL") or DEFAULT_MODEL
    require(re.fullmatch(r"qwen[a-z0-9.-]+", model), "Expected a Qwen model ID")
    return model


def validate_bailian(cfg):
    need(cfg, "DASHSCOPE_API_KEY")
    bailian_host(cfg)
    model_id(cfg)


def template_id(cfg):
    return cfg.get("CLAUDE_TEMPLATE", "")


def validate(cfg):
    connection(cfg)
    require(template_id(cfg), "Set CLAUDE_TEMPLATE")
    validate_bailian(cfg)


def check():
    require(0 < TTL <= 600, "Invalid lifetime")


def run(cfg):
    host = bailian_host(cfg)
    with instance(
        cfg, template_id(cfg), TTL, Sandbox, internet=True, allowed_host=host
    ) as box:
        model = model_id(cfg)
        env = {
            "ANTHROPIC_AUTH_TOKEN": cfg["DASHSCOPE_API_KEY"],
            "ANTHROPIC_BASE_URL": f"https://{host}/apps/anthropic",
            "ANTHROPIC_MODEL": model,
            "ANTHROPIC_DEFAULT_HAIKU_MODEL": model,
            "ANTHROPIC_DEFAULT_SONNET_MODEL": model,
            "ANTHROPIC_DEFAULT_OPUS_MODEL": model,
            "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
        }
        box.commands.run(
            "claude -p 'Return only COOKBOOK_OK' --output-format text > /tmp/answer.txt",
            envs=env,
            timeout=100,
        )
        answer = box.files.read("/tmp/answer.txt")
        require("COOKBOOK_OK" in answer, "Missing marker")
        print("marker verified")


if __name__ == "__main__":
    main(run, validate, check)
