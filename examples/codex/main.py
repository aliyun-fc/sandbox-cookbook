"""codex"""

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
    return cfg.get("CODEX_TEMPLATE", "")


def validate(cfg):
    connection(cfg)
    require(template_id(cfg), "Set CODEX_TEMPLATE")
    validate_bailian(cfg)


def check():
    require(0 < TTL <= 600, "Invalid lifetime")


def run(cfg):
    host = bailian_host(cfg)
    with instance(
        cfg, template_id(cfg), TTL, Sandbox, internet=True, allowed_host=host
    ) as box:
        home = "/tmp/cookbook-codex"
        box.files.make_dir(home)
        box.files.write(
            home + "/config.toml",
            f'''model = "{model_id(cfg)}"
model_provider = "bailian"
check_for_update_on_startup = false
[model_providers.bailian]
name = "Bailian"
base_url = "https://{host}/compatible-mode/v1"
env_key = "DASHSCOPE_API_KEY"
wire_api = "responses"
''',
        )
        box.commands.run(
            "codex exec --skip-git-repo-check --sandbox read-only -o /tmp/answer.txt 'Return only COOKBOOK_OK'",
            envs={"CODEX_HOME": home, "DASHSCOPE_API_KEY": cfg["DASHSCOPE_API_KEY"]},
            timeout=120,
        )
        answer = box.files.read("/tmp/answer.txt")
        require("COOKBOOK_OK" in answer, "Missing marker")
        print("marker verified")


if __name__ == "__main__":
    main(run, validate, check)
