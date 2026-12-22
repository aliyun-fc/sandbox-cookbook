"""openclaw"""

import json
import re
import secrets
import shlex
import time
import webbrowser
from uuid import uuid4

from runtime import HERE, Sandbox, connection, instance, main, need, require

TTL = 3600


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
    return cfg.get("OPENCLAW_TEMPLATE", "")


def validate(cfg):
    connection(cfg)
    require(template_id(cfg), "Set OPENCLAW_TEMPLATE")
    validate_bailian(cfg)

    if cfg.get("CONTROL_DOMAIN"):
        require(
            re.fullmatch(r"[a-z0-9-]+(?:\.[a-z0-9-]+)+", cfg["CONTROL_DOMAIN"]),
            "Use a verified custom domain",
        )


def check():
    require((HERE / "my-skills/echo-marker/SKILL.md").is_file(), "Missing echo skill")


def run(cfg):
    model = model_id(cfg)
    domain = cfg.get("CONTROL_DOMAIN")
    host = bailian_host(cfg)
    auth = {
        "ANTHROPIC_BASE_URL": "https://" + host + "/apps/anthropic",
        "ANTHROPIC_MODEL": model,
        "ANTHROPIC_AUTH_TOKEN": cfg["DASHSCOPE_API_KEY"],
    }
    token = secrets.token_urlsafe(32)

    class Gateway:
        @staticmethod
        def create(**opts):
            if domain:
                opts.update(domain=domain, api_url="https://api." + domain)
            return Sandbox.create(**opts)

    with instance(
        cfg,
        template_id(cfg),
        TTL,
        Gateway,
        internet=True,
        allowed_host=host,
        envs=auth,
        public_port=bool(domain),
    ) as box:

        def cli(cmd, **opts):
            return box.commands.run(
                "openclaw " + cmd, timeout=180, **opts
            ).stdout.strip()

        secret = {"OPENCLAW_GATEWAY_TOKEN": token}
        cli(
            "onboard --non-interactive --accept-risk --skip-health --auth-choice custom-api-key "
            '--custom-api-key "$ANTHROPIC_AUTH_TOKEN" --custom-base-url "$ANTHROPIC_BASE_URL" '
            '--custom-compatibility anthropic --custom-model-id "$ANTHROPIC_MODEL" --custom-provider-id bailian '
            '--gateway-auth token --gateway-token "$OPENCLAW_GATEWAY_TOKEN"',
            envs=secret,
        )
        cli("config set agents.defaults.model.primary bailian/" + model)
        origin = "https://" + box.get_host(18789)
        cli(
            "config set gateway.controlUi.allowedOrigins "
            + shlex.quote(json.dumps([origin]))
        )
        ui = json.loads(cli("config get gateway.controlUi --json"))
        require(
            not ui.get("allowInsecureAuth")
            and not ui.get("dangerouslyDisableDeviceAuth")
            and ui.get("allowedOrigins") == [origin],
            "Check Gateway origin and device authentication",
        )

        def start():
            job = box.commands.run(
                'exec openclaw gateway --allow-unconfigured --bind lan --auth token --token "$OPENCLAW_GATEWAY_TOKEN" --port 18789',
                envs=secret,
                background=True,
                timeout=TTL,
            )
            for _ in range(45):
                if (
                    "ready"
                    in box.commands.run(
                        "ss -ltn | grep -q ':18789 ' && echo ready || echo waiting"
                    ).stdout
                ):
                    return job
                time.sleep(1)
            raise RuntimeError("Gateway unavailable")

        job = start()

        def ask(message):
            answer = cli(
                f"agent --agent main --model bailian/{model} --session-id {uuid4()} --message "
                + shlex.quote(message),
                envs=secret,
            )
            require(answer, "Empty CLI answer")
            print(answer)
            return answer

        require(
            re.search(r"\b4\b", ask("Return only the numeric sum of 2 and 2.")),
            "Unexpected arithmetic response",
        )
        if domain:
            require(webbrowser.open(origin + "/?token=" + token), "Browser unavailable")
            opts = ' --url ws://127.0.0.1:18789 --token "$OPENCLAW_GATEWAY_TOKEN"'
            for _ in range(30):
                pending = json.loads(
                    cli("devices list --json" + opts, envs=secret)
                ).get("pending", [])
                if pending:
                    require(len(pending) == 1, "Review competing device requests")
                    rid = pending[0]["requestId"]
                    if (
                        input(
                            "Check your browser pairing ID "
                            + rid
                            + " and type it to approve: "
                        )
                        != rid
                    ):
                        raise RuntimeError("Pairing cancelled")
                    cli("devices approve " + shlex.quote(rid) + opts, envs=secret)
                    break
                time.sleep(2)
            else:
                raise RuntimeError("Device pairing timeout")
            input("Verify the Control UI and press Enter to restart the Gateway. ")
        box.commands.kill(job.pid)
        for _ in range(20):
            if (
                "free"
                in box.commands.run(
                    "ss -ltn | grep -q ':18789 ' && echo busy || echo free"
                ).stdout
            ):
                break
            time.sleep(0.5)
        else:
            raise RuntimeError("Old Gateway still listening")
        job = start()
        base = "/home/user/.openclaw/"
        box.files.write(
            base + "skills/summarize-changes/SKILL.md",
            """---
name: summarize-changes
description: Review local changes and flag risks before a commit.
user-invocable: true
---

Inspect `git diff HEAD`. Give two or three concise observations, including any security or error-handling risks. When the diff is empty, say so.
""",
        )
        require("summarize-changes" in cli("skills list"), "Missing managed skill")
        ask("/summarize-changes")
        box.files.write(
            base + "workspace/skills/api-conventions/SKILL.md",
            """---
name: api-conventions
description: Apply endpoint conventions when implementing health checks.
user-invocable: true
---

Use a JSON response with a status field. Include a test.
""",
        )
        ask("/api-conventions Implement /healthz")
        root = HERE / "my-skills/echo-marker"
        box.files.write_files(
            [
                {
                    "path": base + "skills/echo-marker/" + file,
                    "data": (root / file).read_bytes(),
                }
                for file in ("SKILL.md", "scripts/marker.txt")
            ]
        )
        require("echo-marker" in cli("skills list"), "Missing uploaded skill")
        require(
            (root / "scripts/marker.txt").read_text().strip() in ask("/echo-marker"),
            "Marker not loaded",
        )
        box.commands.kill(job.pid)


if __name__ == "__main__":
    main(run, validate, check)
