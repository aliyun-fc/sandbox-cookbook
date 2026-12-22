"""swe"""

import difflib
import re
import shlex

import httpx
from runtime import HERE, Sandbox, artifact, connection, instance, main, need, require

TTL = 150
ORIGINAL = "def add(a, b):\n    return a - b\n"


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


def chat(cfg, messages, **options):
    response = httpx.post(
        f"https://{bailian_host(cfg)}/compatible-mode/v1/chat/completions",
        headers={"Authorization": "Bearer " + cfg["DASHSCOPE_API_KEY"]},
        json={
            "model": options.pop("model", model_id(cfg)),
            "messages": messages,
            "enable_thinking": False,
            **options,
        },
        timeout=60,
        follow_redirects=False,
    )
    response.raise_for_status()
    return response.json()["choices"][0]["message"]


def template_id(cfg):
    return cfg.get("BASE_TEMPLATE", "code-interpreter-v1")


def validate(cfg):
    connection(cfg)
    require(template_id(cfg), "Set BASE_TEMPLATE")
    require(not (HERE / "output/fix.patch").exists(), "Move old patch first")
    if cfg.get("USE_MODEL") == "1":
        validate_bailian(cfg)


def check():
    require(0 < TTL <= 600, "Invalid lifetime")


def run(cfg):
    with instance(cfg, template_id(cfg), TTL, Sandbox, internet=False) as box:
        box.files.write("/tmp/calc.py", ORIGINAL)
        red = box.commands.run(
            "cd /tmp && python3 -I -c \"exec(open('calc.py').read()); print(add(3,2))\"",
            timeout=10,
        )
        require(red.stdout.strip() == "1", "Unexpected starting point")
        print("red")
        fixed = "def add(a, b):\n    return a + b\n"
        if cfg.get("USE_MODEL") == "1":
            response = chat(
                cfg,
                [
                    {
                        "role": "user",
                        "content": f"Fix this function: {ORIGINAL} add(3,2) returned 1 instead of 5. Return raw Python only.",
                    }
                ],
            )
            fixed = (
                response["content"]
                .strip()
                .removeprefix("```python")
                .removesuffix("```")
                .strip()
                + "\n"
            )
            require(len(fixed) < 2048, "Patch too long")
        diff = "".join(
            difflib.unified_diff(
                ORIGINAL.splitlines(True),
                fixed.splitlines(True),
                "a/calc.py",
                "b/calc.py",
            )
        )
        require(diff, "Empty patch")
        box.files.write("/tmp/calc.py", fixed)
        for a, b in [(2, 5), (-4, 3), (0, 0)]:
            test = f"exec(open('/tmp/calc.py').read()); print(add({a},{b}))"
            value = box.commands.run(
                "python3 -I -c " + shlex.quote(test), timeout=5
            ).stdout
            require(value.strip() == str(a + b), "Grader rejected patch")
        artifact("fix.patch", diff.encode())
        print("3 tests passed")


if __name__ == "__main__":
    main(run, validate, check)
