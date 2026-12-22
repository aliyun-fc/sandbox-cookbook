"""claude"""

import json
import re
import shlex

from runtime import HERE, Sandbox, artifact, connection, instance, main, need, require

TTL = 1800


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

    need(cfg, "GITHUB_REPOSITORY")
    require(
        re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+", cfg["GITHUB_REPOSITORY"]),
        "Use owner/repository",
    )
    if cfg.get("GITHUB_SUBDIR"):
        require(
            re.fullmatch(
                r"[A-Za-z0-9_][A-Za-z0-9_.-]*(?:/[A-Za-z0-9_][A-Za-z0-9_.-]*)*",
                cfg["GITHUB_SUBDIR"],
            ),
            "Use a relative GitHub subdirectory",
        )
    if cfg.get("HTTP_MCP_HOST"):
        require(
            re.fullmatch(
                r"[a-z0-9-]+(?:\.[a-z0-9-]+)*\.aliyuncs\.com", cfg["HTTP_MCP_HOST"]
            ),
            "Use a trusted Alibaba Cloud MCP host",
        )
    require(not (HERE / "output/changes.patch").exists(), "Move earlier diff")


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


SUMMARY_SKILL = """---
name: summarize-changes
description: Review local changes and flag risks before a commit.
user-invocable: true
---

Inspect `git diff HEAD`. Give two or three concise observations, including any security or error-handling risks. When the diff is empty, say so.
"""


def check():
    require("summarize-changes" in SUMMARY_SKILL, "Missing review skill")


MCP_EXEC = (
    "npx --yes --ignore-scripts --registry=https://registry.npmmirror.com "
    "@modelcontextprotocol/server-filesystem@1.0.0 /home/user"
)


def run(cfg):
    hosts = [
        bailian_host(cfg),
        "github.com",
        "registry.npmmirror.com",
        "cdn.npmmirror.com",
    ]
    if cfg.get("HTTP_MCP_HOST"):
        hosts.append(cfg["HTTP_MCP_HOST"])
    repo = "/home/user/repo"
    with instance(
        cfg,
        template_id(cfg),
        TTL,
        Sandbox,
        internet=True,
        allowed_host=hosts,
        envs=provider(cfg),
    ) as box:
        box.files.write("/home/user/.claude.json", "{}")
        token = cfg.get("GITHUB_TOKEN")
        auth = {"username": "x-access-token", "password": token} if token else {}
        box.git.clone(
            "https://github.com/"
            + cfg["GITHUB_REPOSITORY"].removesuffix(".git")
            + ".git",
            path=repo,
            depth=1,
            timeout=90,
            **auth,
        )

        if cfg.get("GITHUB_SUBDIR"):
            directory = shlex.quote(cfg["GITHUB_SUBDIR"])
            box.commands.run(
                "git sparse-checkout set --cone -- "
                + directory
                + " && test -d "
                + directory,
                cwd=repo,
                timeout=30,
            )
            repo += "/" + cfg["GITHUB_SUBDIR"]

        def command(cmd, **opts):
            return box.commands.run(cmd, cwd=repo, timeout=240, **opts).stdout

        def ask(prompt, options="", **opts):
            if cfg.get("GITHUB_SUBDIR") and not prompt.startswith("/"):
                prompt += " Scope this task to the current subdirectory. Do not install dependencies or start services."
            result = command(
                f"claude --dangerously-skip-permissions {options} -p {shlex.quote(prompt)} </dev/null",
                **opts,
            )
            require(result.strip(), "Empty Claude result")
            return result

        def structured(prompt):
            lines = ask(prompt, "--output-format json").splitlines()
            obj = next(
                (
                    json.loads(line)
                    for line in reversed(lines)
                    if line.lstrip().startswith("{")
                ),
                {},
            )
            require(obj.get("result") and not obj.get("is_error"), "Failed JSON result")
            return obj

        command(
            MCP_EXEC + " </dev/null",
            envs={
                "npm_config_audit": "false",
                "npm_config_fetch_retries": "1",
                "npm_config_fetch_timeout": "20000",
            },
        )
        ask("Improve error handling for every API endpoint in this repository.")
        patch = command("git diff HEAD")
        require(patch.strip(), "Expected edits to tracked endpoints")
        artifact("changes.patch", patch.encode())
        print(structured("List the files here and explain what each does.")["result"])
        events = []

        def event(data):
            events.append(data)

        result = ask(
            "Locate and resolve TODO comments.",
            "--verbose --output-format stream-json",
            on_stdout=event,
        )
        stream = "".join(events) or result
        done = False
        for line in stream.splitlines():
            if line.startswith("{"):
                item = json.loads(line)
                if item.get("type") == "assistant":
                    print(
                        "tokens", item["message"].get("usage", {}).get("output_tokens")
                    )
                if item.get("type") == "result":
                    done = not item.get("is_error")
                    print("duration_ms", item.get("duration_ms"))
        require(done, "Stream did not finish")
        plan = structured("Analyze this repository and plan a refactoring.")
        print(
            ask(
                "Carry out the first step in your plan.",
                "--resume " + shlex.quote(plan["session_id"]),
            )
        )
        box.files.write(
            repo + "/CLAUDE.md",
            "Use slog in this Go service. Follow the error patterns under pkg/errors.",
        )
        print(ask("Implement a /healthz route."))
        command("claude mcp add --transport stdio fs -- " + MCP_EXEC)
        require(
            any(
                "fs:" in line and "Connected" in line
                for line in command("claude mcp list").splitlines()
            ),
            "Filesystem MCP not connected",
        )
        print(ask("Use the fs MCP tool to summarize entries in /home/user."))
        if cfg.get("HTTP_MCP_HOST"):
            command(
                "claude mcp add --transport http remote https://"
                + cfg["HTTP_MCP_HOST"]
                + "/mcp"
            )
            print(ask("List the available tools of the remote MCP server."))
        box.files.write(
            "/home/user/.claude/skills/summarize-changes/SKILL.md", SUMMARY_SKILL
        )
        print(ask("/summarize-changes"))
        box.files.write(
            repo + "/.claude/skills/api-conventions/SKILL.md",
            """---
name: api-conventions
description: Apply local endpoint design conventions.
---

Use REST style names. Validate requests and keep errors consistent.
""",
        )
        print(ask("/api-conventions Implement or review /healthz"))
        root = HERE / "my-skills/echo-marker"
        box.files.write_files(
            [
                {
                    "path": "/home/user/.claude/skills/echo-marker/" + file,
                    "data": (root / file).read_bytes(),
                }
                for file in ("SKILL.md", "scripts/marker.txt")
            ]
        )
        require(
            (root / "scripts/marker.txt").read_text().strip() in ask("/echo-marker"),
            "Uploaded Skill not loaded",
        )


if __name__ == "__main__":
    main(run, validate, check)
