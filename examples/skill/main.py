"""skill"""

import re

from runtime import HERE, Sandbox, connection, instance, main, need, require

TTL = 1800


DEFAULT_MODEL = "qwen3.8-max"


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


def provider(cfg):
    model = model_id(cfg)
    return {
        "ANTHROPIC_AUTH_TOKEN": cfg["DASHSCOPE_API_KEY"],
        "ANTHROPIC_BASE_URL": "https://" + bailian_host(cfg) + "/apps/anthropic",
        "ANTHROPIC_MODEL": model,
        "ANTHROPIC_DEFAULT_HAIKU_MODEL": model,
        "ANTHROPIC_DEFAULT_SONNET_MODEL": model,
        "ANTHROPIC_DEFAULT_OPUS_MODEL": model,
        "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
    }


ROOT = HERE / "my-skills" / "summarize-changes"
MOUNTS = ("/home/user/.claude/skills", "/home/user/.openclaw/skills")


def entries():
    return [
        {
            "path": mount + "/" + ROOT.name + "/" + p.relative_to(ROOT).as_posix(),
            "data": p.read_bytes(),
        }
        for mount in MOUNTS
        for p in sorted(ROOT.rglob("*"))
        if p.is_file()
        and not p.is_symlink()
        and not any(x.startswith(".") for x in p.relative_to(ROOT).parts)
    ]


def check():
    require(
        (ROOT / "SKILL.md").is_file() and len(entries()) >= 4,
        "Missing bundled Skill files",
    )


def run(cfg):
    with instance(
        cfg,
        template_id(cfg),
        TTL,
        Sandbox,
        internet=True,
        allowed_host=bailian_host(cfg),
        envs=provider(cfg),
    ) as box:
        box.files.write("/home/user/.claude.json", "{}")
        root = MOUNTS[0] + "/summarize-changes"
        box.files.write(root + "/SKILL.md", (ROOT / "SKILL.md").read_text())
        paths = entries()
        box.files.write_files(paths)
        for file in paths:
            require(
                bytes(box.files.read(file["path"], format="bytes")) == file["data"],
                "Upload mismatch",
            )
        folder = "/home/user/skill-review"
        box.commands.run(
            f"mkdir {folder} && cd {folder} && git init -q && echo origin > note && git add note && git -c user.name=Demo -c user.email=demo@example.invalid commit -qm initial && echo updated > note"
        )
        for version in ("v1", "v2"):
            if version == "v2":
                box.files.write(
                    root + "/references/review.md",
                    "Include the review label REVIEW_V2.",
                )
            result = box.commands.run(
                "claude --dangerously-skip-permissions -p '/summarize-changes' </dev/null",
                cwd=folder,
                timeout=180,
            )
            require(
                "REVIEW_" + version.upper() in result.stdout,
                "Skill not loaded or stale",
            )
            print(version, result.stdout.strip())


if __name__ == "__main__":
    main(run, validate, check)
